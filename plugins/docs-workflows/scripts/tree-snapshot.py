#!/usr/bin/env python3
"""Tree snapshot: read what a git work tree holds uncommitted, before and after a step, and compare.

Usage:
  tree-snapshot.py snapshot --dir <dir> [--path <path relative to dir>] [--tracked]
  tree-snapshot.py compare <before.json> <after.json>
  tree-snapshot.py --selftest

snapshot prints one JSON object: {"dir", "top", "prefix", "records": [{"xy", "paths"}],
"fingerprints": {path: sha|"-"}, "inside": {path: id}, "in_head": {path: bool}, "notes": {path: text}, "noted":
{path from the top level: what git-read.py's noted() says of one in doubt}, "untracked": "all"|"no"}. The records
are those of `git status --porcelain -z --untracked-files=all`, or, with --tracked, for a step that may make new files,
of --untracked-files=no, limited to --path, or to <dir> itself, and every path is
relative to <dir>. A rename record whose other path lies outside <dir> keeps it, written with "../". A fingerprint is
`hash-object --no-filters` of the file, the hash of the link text for a symlink, and "-" for anything else, a
submodule among them; inside has one id for all a submodule's own status lists in it (git-read.py's inside()), so that a
further change inside one that had a record before shows. in_head says whether HEAD holds the path.

Every read is git-read.py's inert read (workflows-core:read-only-repos section 9; the copy beside this script): it runs
no program the repository's configuration names, fetches nothing and leaves the index as it is. So a file a filter
driver applies to, as git-lfs's does, is compared without the filter: one written since git last looked at it has a
record even where its content is what it was. notes says so for each such path, and for a submodule whose changes are
all of that kind.

compare prints {"paths": [{"path", "before_xy", "after_xy", "before_fp", "after_fp", "in_head",
"changed", "clean_before", "created"}]}, one entry per path in either snapshot, sorted by path.
before_xy is null where the path had no record before; clean_before is "no record before and HEAD holds
it"; created is "no record before, HEAD does not hold it, a record after"; changed is "the record, the
fingerprint or, for a submodule, the id inside gives differs". A path with no record on either side is not
listed. A path in doubt in the first snapshot had no change in the work tree where the second has none and git-read.py's
settled() names it: a git that runs the filter has looked at it since, as somebody's `git status` does, and found nothing,
and nothing else became of it. compare looks at the file itself then, below the second snapshot's <dir>. An entry of a
submodule holds "submodule", true, too; and one of a path either snapshot has a note for, or of a submodule changed
further that holds a file in doubt, holds it as "note". One snapshot with --tracked and one without are not compared.
With --tracked a snapshot holds "head" too, [the commit HEAD names, the branch it stands on], each "" where there is none, and
where the two differ in it compare prints {"head": {"before", "after"}} beside the paths: a clean tree tells nothing of that.

Path bytes are decoded with surrogateescape and printed as UTF-8, a lone surrogate as a \\udcXX escape.
Exit codes: 0 done; 2 cannot run (not a git work tree, bad arguments, an unreadable or malformed
snapshot file, no git-read.py beside this script, a read it cannot make, any other failure).
Standard library only; every pathspec is a :(literal) one.
"""

import argparse
import importlib.util
import io
import json
import os
import posixpath
import shutil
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


# Beside a submodule that reads as changed further where one of its files is in doubt.
IN_DOUBT = "a filter driver applies to a file in it and was not run, so it can read as changed though its content did not change"


class CannotRun(Exception):
    pass


def load_git_read():
    """git-read.py, the copy beside this script, as a module."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "git-read.py")
    spec = importlib.util.spec_from_file_location("git_read", path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as e:
        raise CannotRun("%s, which this script reads git through, cannot be loaded: %s" % (path, e))
    return module


def text(raw):
    return raw.decode("utf-8", errors="surrogateescape")


def emit(obj):
    out = json.dumps(obj, ensure_ascii=False, indent=1) + "\n"
    sys.stdout.flush()
    sys.stdout.buffer.write(out.encode("utf-8", errors="backslashreplace"))
    sys.stdout.buffer.flush()


def fingerprint(git, directory, path):
    full = os.path.join(directory, path)
    if os.path.islink(full):
        try:
            target = os.readlink(full)
        except OSError:
            # The link vanished or changed kind between the test and the read.
            return "-"
        r = git("hash-object", "--stdin", input=os.fsencode(target))
    elif os.path.isfile(full):
        r = git("hash-object", "--no-filters", "--", path)
    else:
        return "-"
    return text(r.stdout).strip() if r.returncode == 0 and r.stdout.strip() else "-"


def fingerprints(git, directory, paths):
    """{path: its fingerprint}, the regular files' by one hash-object for them all, however many there are."""
    out, files = dict.fromkeys(paths), []
    for p in paths:
        full = os.path.join(directory, p)
        # A name is a line there, its carriage return taken for the line's end, so one that is no such line goes alone.
        if os.path.isfile(full) and not os.path.islink(full) and "\n" not in full and not full.endswith("\r"):
            files.append(p)
        else:
            out[p] = fingerprint(git, directory, p)
    while files:
        # Whole, since git takes such a name from the work tree's top level, whatever folder it is started in.
        names = b"".join(os.fsencode(os.path.join(directory, p)) + b"\n" for p in files)
        ids = text(git("hash-object", "--no-filters", "--stdin-paths", input=names).stdout).split("\n")[:-1]
        out.update(zip(files, ids))
        files = files[len(ids):]
        if files:  # git stops at a file it cannot read, one gone since say: that one goes alone, and the rest are asked again
            p = files.pop(0)
            out[p] = fingerprint(git, directory, p)
    return out


def held_by_head(git, paths):
    """Those of the paths, spelled from the work tree's top level, that HEAD holds; none where it names no commit yet."""
    # Not cat-file -e, which wants the object itself: a partial clone may not have fetched a file's content, and a
    # submodule's commit is not in this repository.
    held = set()
    if git("rev-parse", "--verify", "-q", "HEAD").returncode != 0:
        return held
    for at in range(0, len(paths), 200):  # as many as an argument list takes anywhere, the longest names among them
        # -t, since ls-tree leaves out a folder it is asked about where it is also asked about a file in it.
        r = git("ls-tree", "-t", "-z", "--name-only", "--full-tree", "HEAD", "--", *(":(literal)" + p for p in paths[at:at + 200]))
        if r.returncode != 0:
            raise CannotRun("git ls-tree exited %d: what HEAD holds cannot be read" % r.returncode)
        held.update(os.fsdecode(name) for name in r.stdout.split(b"\0"))
    return held.intersection(paths)


def snapshot(directory, path=None, untracked="all"):
    gr = load_git_read()
    directory = os.path.abspath(directory)
    try:
        return read_tree(gr, gr.inert(directory), directory, path, untracked)
    except gr.NotRun as e:
        raise CannotRun(str(e))


def read_tree(gr, read, directory, path, untracked="all"):
    def git(*args, **kw):
        return gr.run(read, *args, capture_output=True, **kw)

    top = git("rev-parse", "--show-toplevel")
    if top.returncode != 0:
        raise CannotRun("not a git work tree: " + directory)
    prefix = text(git("rev-parse", "--show-prefix").stdout)
    prefix = prefix[:-1] if prefix.endswith("\n") else prefix
    spec = ":(literal)" + (path if path else ".")
    base = prefix.rstrip("/") or "."

    def relative(p):
        # Both sides absolute, so relpath never reads the process's working directory.
        return posixpath.relpath("/" + text(os.fsencode(p)), "/" + base)
    changes, doubt = gr.changes(read, spec, untracked=untracked)
    records = [{"xy": xy, "paths": [relative(p) for p in paths]} for xy, paths in changes]
    whole = {relative(p): p.rstrip("/") for _, paths in changes for p in paths}
    fps = fingerprints(git, directory, list(whole))
    head = held_by_head(git, list(whole.values()))
    in_head = {p: at in head for p, at in whole.items()}
    inside = {relative(p): v for p, v in gr.inside(read, [p for _, paths in changes for p in paths], untracked).items()}
    return {"dir": directory, "top": text(top.stdout).rstrip("\n"), "prefix": prefix,
            "records": records, "fingerprints": fps, "inside": inside, "in_head": in_head, "notes": {relative(p): gr.FILTERED for p in sorted(doubt)},
            "noted": gr.noted(read, doubt, untracked, content=lambda p: fps[relative(p)]) if doubt else {}, "untracked": untracked,
            **({"head": [text(git(*a).stdout).strip() for a in (("rev-parse", "-q", "--verify", "HEAD"), ("symbolic-ref", "-q", "HEAD"))]} if untracked == "no" else {})}


def xy_map(snap):
    # A rename record names two paths; each carries the record's code.
    out = {}
    for rec in snap["records"]:
        for p in rec["paths"]:
            out[p] = rec["xy"]
    return out


def in_truth(before, after):
    """The first snapshot's records, without what git has settled since: a path in doubt there that the second has no more as
    changed in the work tree was not changed there then either, where nothing else became of it (git-read.py's settled())."""
    was, later = {}, {tuple(rec["paths"]): rec["xy"] for rec in after["records"]}
    for rec in before["records"]:
        p = posixpath.normpath(posixpath.join(after["prefix"], *rec["paths"][:1])) if "prefix" in after else None
        if p in before.get("noted", {}) and rec["xy"][1:] == "M" and later.get(tuple(rec["paths"]), "  ") == rec["xy"][0] + " ":
            was[p] = before["noted"][p], rec["paths"][0]
    if not was:
        return before["records"]
    try:
        gr = load_git_read()
        read = gr.inert(after["dir"])
        now = fingerprints(lambda *a, **kw: gr.run(read, *a, capture_output=True, **kw), after["dir"], [at for _, at in was.values()])
        done = gr.settled(read, {p: noted for p, (noted, _) in was.items()}, before["untracked"], content=lambda p: now[was[p][1]])
    except Exception:  # what cannot be told counts as changed
        return before["records"]
    same = {at for p, (_, at) in was.items() if p in done}
    records = [dict(rec, xy=rec["xy"][0] + " ") if same.intersection(rec["paths"][:1]) else rec for rec in before["records"]]
    return [rec for rec in records if rec["xy"] != "  "]


def compare(before, after):
    if before.get("untracked", "all") != after.get("untracked", "all"):  # an earlier release's has none, and counted them
        raise CannotRun("one snapshot was taken with --tracked and the other without")
    bx, ax = xy_map({"records": in_truth(before, after)}), xy_map(after)
    bf, af = before["fingerprints"], after["fingerprints"]
    bi, ai = before.get("inside", {}), after.get("inside", {})  # an earlier release's snapshot has neither this
    notes = {**before.get("notes", {}), **after.get("notes", {})}  # nor these
    paths = []
    for p in sorted(set(bx) | set(ax)):
        b_xy, a_xy = bx.get(p), ax.get(p)
        further = p in bi and p in ai and bi[p] != ai[p]
        if further and (bi[p] + ai[p]).count("?"):
            notes.setdefault(p, IN_DOUBT)
        head = before["in_head"].get(p, after["in_head"].get(p, False))
        paths.append({
            "path": p, "before_xy": b_xy, "after_xy": a_xy,
            "before_fp": bf.get(p), "after_fp": af.get(p), "in_head": head,
            "changed": b_xy != a_xy or bf.get(p) != af.get(p) or further,
            "clean_before": b_xy is None and head,
            "created": b_xy is None and not head and a_xy is not None,
            **({"submodule": True} if p in bi or p in ai else {}),
            **({"note": notes[p]} if p in notes else {}),
        })
    was, now = before.get("head"), after.get("head")
    return {"paths": paths, **({"head": {"before": was, "after": now}} if was != now else {})}


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            snap = json.load(fh)
    except (OSError, ValueError) as e:
        raise CannotRun("unreadable snapshot %s: %s" % (path, e))
    ok = (isinstance(snap, dict) and isinstance(snap.get("records"), list)
          and isinstance(snap.get("fingerprints"), dict) and isinstance(snap.get("in_head"), dict)
          and all(isinstance(r, dict) and isinstance(r.get("xy"), str) and isinstance(r.get("paths"), list)
                  and all(isinstance(p, str) for p in r["paths"]) for r in snap["records"]))
    if not ok:
        raise CannotRun("malformed snapshot %s: not the shape snapshot prints" % path)
    return snap


# ---------------------------------------------------------------- selftest

def selftest():
    failures = []

    def check(name, ok, detail=""):
        if not ok:
            failures.append(name + (": " + str(detail) if detail else ""))

    def sh(cwd, *args):
        r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
                            "-c", "commit.gpgsign=false", "-c", "maintenance.auto=false", "-C", cwd, *args],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if r.returncode != 0:
            raise RuntimeError("git %s: %s" % (args, r.stderr))
        return r.stdout

    def put(root, rel, content=b"x\n"):
        full = os.path.join(root, rel)
        os.makedirs(os.path.dirname(full) or ".", exist_ok=True)
        with open(full, "wb") as fh:
            fh.write(content)

    def sha(root, rel):
        return text(sh(root, "hash-object", "--no-filters", "--", rel)).strip()

    def byfile(snap):
        return {p: rec["xy"] for rec in snap["records"] for p in rec["paths"]}

    def cli(*args):
        r = subprocess.run([sys.executable, os.path.abspath(__file__), *args],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return r.returncode, r.stdout.decode("utf-8")

    with tempfile.TemporaryDirectory() as tmp:
        repo = os.path.join(tmp, "repo")
        os.makedirs(repo)
        sh(repo, "init", "-q")
        for f in ("tracked.txt", "dirty.txt", "gone.txt", "old.txt", "sub/in.txt", "sub/in2.txt"):
            put(repo, f, b"base " + f.encode() + b"\n")
        put(repo, ".gitignore", b"ignored.log\n")
        os.symlink("tracked.txt", os.path.join(repo, "link"))
        sh(repo, "add", "-A")
        sh(repo, "commit", "-q", "-m", "base")

        # Records and fingerprints.
        put(repo, "tracked.txt", b"changed\n")
        put(repo, "newdir/deep/n.txt", b"new\n")
        os.remove(os.path.join(repo, "gone.txt"))
        s = snapshot(repo)
        m = byfile(s)
        check("modified record", m.get("tracked.txt") == " M", m)
        check("untracked in untracked dir", m.get("newdir/deep/n.txt") == "??", m)
        check("deleted record", m.get("gone.txt") == " D", m)
        check("modified fp", s["fingerprints"]["tracked.txt"] == sha(repo, "tracked.txt"))
        check("untracked fp", s["fingerprints"]["newdir/deep/n.txt"] == sha(repo, "newdir/deep/n.txt"))
        check("deleted fp", s["fingerprints"]["gone.txt"] == "-")
        check("in_head", s["in_head"]["tracked.txt"] is True and s["in_head"]["newdir/deep/n.txt"] is False)
        check("prefix empty", s["prefix"] == "")
        sh(repo, "checkout", "-q", "--", "tracked.txt", "gone.txt")
        shutil.rmtree(os.path.join(repo, "newdir"))

        # Paths survive byte for byte, through the CLI and compare.
        names = ["with space.txt", 'quo"te.txt', "café.txt", "new\nline.txt", "bad\udcffbyte.txt"]
        try:  # APFS and other UTF-8-only filesystems refuse a non-UTF-8 name (EILSEQ): nothing to test there
            put(tmp, "bad\udcffbyte.txt")
            os.remove(os.path.join(tmp, "bad\udcffbyte.txt"))
            raw_names = True
        except OSError:
            names.remove("bad\udcffbyte.txt")
            raw_names = False
        before_file = os.path.join(tmp, "before.json")
        after_file = os.path.join(tmp, "after.json")
        rc, out = cli("snapshot", "--dir", repo)
        check("cli snapshot rc", rc == 0, rc)
        with open(before_file, "w", encoding="utf-8") as fh:
            fh.write(out)
        for n in names:
            put(repo, n, b"payload " + os.fsencode(n) + b"\n")
        rc, out = cli("snapshot", "--dir", repo)
        with open(after_file, "w", encoding="utf-8") as fh:
            fh.write(out)
        rc, out = cli("compare", before_file, after_file)
        check("cli compare rc", rc == 0, rc)
        got = {e["path"]: e for e in json.loads(out)["paths"]}
        for n in names:
            e = got.get(n)
            check("path survives " + ascii(n), e is not None, sorted(got))
            if e is not None:
                check("created " + ascii(n), e["created"] and e["changed"] and not e["clean_before"], e)
                check("fp " + ascii(n), e["after_fp"] == sha(repo, n), e)
        check("escape only for the non-UTF-8 byte", ("\\udcff" in out) == raw_names and "café" in out and "\\u00e9" not in out)
        for n in names:
            os.remove(os.path.join(repo, n))

        # Renames.
        sh(repo, "mv", "old.txt", "renamed.txt")
        s = snapshot(repo)
        recs = [r for r in s["records"] if "R" in r["xy"]]
        check("rename one record", len(recs) == 1 and sorted(recs[0]["paths"]) == ["old.txt", "renamed.txt"], s["records"])
        check("rename both fingerprinted", set(s["fingerprints"]) >= {"old.txt", "renamed.txt"}
              and s["fingerprints"]["renamed.txt"] != "-" and s["fingerprints"]["old.txt"] == "-", s["fingerprints"])
        sh(repo, "reset", "-q", "--hard")

        # Symlinks: the link text, not the target.
        os.remove(os.path.join(repo, "link"))
        os.symlink("dirty.txt", os.path.join(repo, "link"))
        s = snapshot(repo)
        want = text(subprocess.run(["git", "-C", repo, "hash-object", "--stdin"], input=b"dirty.txt",
                                   stdout=subprocess.PIPE).stdout).strip()
        check("symlink fp is link text", s["fingerprints"].get("link") == want, s["fingerprints"])
        check("symlink fp is not target", s["fingerprints"].get("link") != sha(repo, "dirty.txt"))
        sh(repo, "reset", "-q", "--hard")

        # A subdirectory --dir.
        put(repo, "sub/in.txt", b"edited\n")
        put(repo, "tracked.txt", b"outside edit\n")
        s = snapshot(os.path.join(repo, "sub"))
        check("sub prefix", s["prefix"] == "sub/", s["prefix"])
        check("sub paths stripped and outside unlisted", byfile(s) == {"in.txt": " M"}, byfile(s))
        s = snapshot(os.path.join(repo, "sub"), "in2.txt")
        check("sub --path narrows", byfile(s) == {}, byfile(s))
        sh(repo, "mv", "tracked.txt", "sub/moved.txt")
        s = snapshot(os.path.join(repo, "sub"), "..")
        rn = [r for r in s["records"] if "R" in r["xy"]]
        check("rename other path outside dir keeps ../", rn and sorted(rn[0]["paths"]) == ["../tracked.txt", "moved.txt"], s["records"])
        sh(repo, "reset", "-q", "--hard")

        # A vanished path.
        gr = load_git_read()

        def inert_git(*args, **kw):
            return gr.run(gr.inert(repo), *args, capture_output=True, **kw)
        check("vanished path fp", fingerprint(inert_git, repo, "never-was.txt") == "-")
        # One that goes as git reads the list of them: it alone has none, and the others keep theirs.
        for n in ("many/a", "many/b", "many/c", "many/d", "many/d\r", "many/e\nf"):
            put(repo, n, os.fsencode(n))

        def losing(*args, **kw):
            if "--stdin-paths" in args and os.path.exists(os.path.join(repo, "many/b")):
                os.remove(os.path.join(repo, "many/b"))
            return inert_git(*args, **kw)
        names = ["many/a", "many/b", "many/c", "many/d", "many/d\r", "many/e\nf", "many"]
        got_fps = fingerprints(losing, repo, names)
        check("a file gone as its list is read", got_fps == {**{n: sha(repo, n) for n in names if n not in ("many", "many/b")},
                                                            "many": "-", "many/b": "-"}, got_fps)
        shutil.rmtree(os.path.join(repo, "many"))
        # A folder HEAD holds, a file of that name in its place now: HEAD holds the path, whatever else is asked of it.
        shutil.rmtree(os.path.join(repo, "sub"))
        put(repo, "sub", b"now a file\n")
        got_head = snapshot(repo)["in_head"]
        check("a file where HEAD has a folder", got_head == {"sub": True, "sub/in.txt": True, "sub/in2.txt": True}, got_head)
        os.remove(os.path.join(repo, "sub"))
        sh(repo, "checkout", "-q", "--", "sub")
        # As many git processes for four hundred files as for one, but for what HEAD holds, asked by two hundred.
        started = []

        def counted(cmd, *a, **k):
            started.append(cmd)
            return real_run(cmd, *a, **k)
        real_run, counts = subprocess.run, []
        subprocess.run = counted
        try:
            for n in range(400):
                put(repo, "sub/many/%d.txt" % n, b"%d" % n)
                if n in (0, 399):
                    started.clear()
                    many = snapshot(os.path.join(repo, "sub"))
                    counts.append(len(started))
        finally:
            subprocess.run = real_run
        check("git is not started for each file", counts[1] == counts[0] + 1, counts)
        check("each file's own fingerprint", len(many["fingerprints"]) == 400 and not any(many["in_head"].values())
              and many["fingerprints"]["many/77.txt"] == sha(repo, "sub/many/77.txt"), len(many["fingerprints"]))
        shutil.rmtree(os.path.join(repo, "sub/many"))
        # A symlink that vanishes between the islink test and the readlink.
        real_readlink = os.readlink

        def gone(*a, **k):
            raise FileNotFoundError("vanished")
        os.readlink = gone
        try:
            got_fp = fingerprint(inert_git, repo, "link")
        except OSError as e:
            got_fp = e
        finally:
            os.readlink = real_readlink
        check("symlink vanished before readlink fp", got_fp == "-", got_fp)

        # git that cannot be started while fingerprinting is a failure (exit 2), never a "-".
        put(repo, "tracked.txt", b"dirty for the start failure\n")
        real_run, real_stdout, real_stderr = subprocess.run, sys.stdout, sys.stderr

        def no_git(cmd, *a, **k):
            if "hash-object" in cmd:
                raise OSError(11, "Resource temporarily unavailable")
            return real_run(cmd, *a, **k)
        subprocess.run = no_git
        sys.stdout, sys.stderr = io.TextIOWrapper(io.BytesIO(), encoding="utf-8"), io.StringIO()
        try:
            got_rc = main(["snapshot", "--dir", repo])
        except Exception as e:
            got_rc = e
        finally:
            subprocess.run, sys.stdout, sys.stderr = real_run, real_stdout, real_stderr
        check("git start failure while fingerprinting exits 2", got_rc == 2, got_rc)
        sh(repo, "checkout", "-q", "--", "tracked.txt")

        # A snapshot run from a deleted working directory.
        gone_cwd = os.path.join(tmp, "gone-cwd")
        os.makedirs(gone_cwd)
        put(repo, "sub/in.txt", b"edited from a deleted cwd\n")
        r = subprocess.run(["sh", "-c", 'cd "$1" && rmdir "$1" && exec "$2" "$3" snapshot --dir "$4"', "sh",
                            gone_cwd, sys.executable, os.path.abspath(__file__), os.path.join(repo, "sub")],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        check("deleted cwd rc", r.returncode == 0, (r.returncode, r.stderr[-300:]))
        try:
            got_recs = byfile(json.loads(r.stdout.decode("utf-8")))
        except ValueError as e:
            got_recs = e
        check("deleted cwd paths stripped", got_recs == {"in.txt": " M"}, got_recs)
        # Any other failure exits 2, never 1: a relative --dir cannot be resolved from a deleted cwd.
        os.makedirs(gone_cwd)
        r = subprocess.run(["sh", "-c", 'cd "$1" && rmdir "$1" && exec "$2" "$3" snapshot --dir sub', "sh",
                            gone_cwd, sys.executable, os.path.abspath(__file__)],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        check("any other failure exits 2", r.returncode == 2 and r.stdout == b"", (r.returncode, r.stderr[-300:]))
        sh(repo, "reset", "-q", "--hard")

        # Not a work tree and bad input.
        plain = os.path.join(tmp, "plain")
        os.makedirs(plain)
        rc, _ = cli("snapshot", "--dir", plain)
        check("not a work tree exits 2", rc == 2, rc)
        rc, _ = cli("compare", os.path.join(tmp, "nope.json"), before_file)
        check("unreadable snapshot exits 2", rc == 2, rc)
        rc, _ = cli("frobnicate")
        check("bad arguments exit 2", rc == 2, rc)
        for label, bad in (("record not an object", {"records": ["x"], "fingerprints": {}, "in_head": {}}),
                           ("paths not a list", {"records": [{"xy": " M", "paths": "ab"}], "fingerprints": {}, "in_head": {}}),
                           ("xy not a string", {"records": [{"xy": 1, "paths": ["a"]}], "fingerprints": {}, "in_head": {}}),
                           ("fingerprints not an object", {"records": [], "fingerprints": [], "in_head": {}}),
                           ("in_head not an object", {"records": [], "fingerprints": {}, "in_head": None}),
                           ("notes not an object", {"records": [], "fingerprints": {}, "in_head": {}, "notes": []})):
            bad_file = os.path.join(tmp, "bad.json")
            with open(bad_file, "w", encoding="utf-8") as fh:
                json.dump(bad, fh)
            rc, out = cli("compare", bad_file, before_file)
            check("malformed snapshot exits 2: " + label, rc == 2 and out == "", (rc, out[:200]))

        # compare classifies.
        put(repo, "dirty.txt", b"dirty before\n")
        put(repo, "stays.txt", b"untracked before\n")
        sh(repo, "add", "-N", "stays.txt")
        b = snapshot(repo)
        put(repo, "tracked.txt", b"agent edit\n")
        put(repo, "dirty.txt", b"dirty after\n")
        put(repo, "made.txt", b"made\n")
        put(repo, "ignored.log", b"noise\n")
        a = snapshot(repo)
        c = {e["path"]: e for e in compare(b, a)["paths"]}
        e = c["tracked.txt"]
        check("clean tracked edit", e["changed"] and e["clean_before"] and not e["created"], e)
        e = c["dirty.txt"]
        check("further edit of dirty", e["changed"] and not e["clean_before"] and not e["created"], e)
        e = c["stays.txt"]
        check("untouched dirty", not e["changed"] and not e["created"], e)
        e = c["made.txt"]
        check("created untracked", e["created"] and e["changed"] and not e["clean_before"], e)
        check("ignored file absent", "ignored.log" not in c, sorted(c))

        # The inert read: no program the configuration names runs, and each would under plain git.
        marks = os.path.join(tmp, "marks")

        def program(tag, then):
            put(tmp, "bin/" + tag, ("#!/bin/sh\necho %s >> '%s'\n%s\n" % (tag, marks, then)).encode())
            os.chmod(os.path.join(tmp, "bin", tag), 0o755)
            return "'%s'" % os.path.join(tmp, "bin", tag)
        evil = os.path.join(tmp, "evil")
        inner = os.path.join(evil, "sub")
        for root, tag in ((inner, "sub-clean"), (evil, "clean")):  # the inner one first, so that evil records it
            os.makedirs(root, exist_ok=True)
            sh(root, "init", "-q")
            for f in ("plain.txt", "big.bin"):
                put(root, f, b"base\n")
            sh(root, "add", "-A")
            sh(root, "commit", "-q", "-m", "base")
            put(root, ".git/info/attributes", b"*.bin filter=evil\n")
            sh(root, "config", "filter.evil.clean", program(tag, "cat"))
        sh(evil, "config", "core.fsmonitor", program("fsmonitor", "exit 1"))
        program("post-index-change", "exit 0")
        sh(evil, "config", "core.hooksPath", os.path.join(tmp, "bin"))

        def ran(read):
            """What read() returns, and the programs that ran, each index entry's times having changed."""
            for root in (inner, evil):
                os.utime(os.path.join(root, "big.bin"), (0, 0))
            open(marks, "w").close()
            got = read()
            with open(marks) as fh:
                return got, sorted(set(fh.read().split()))
        _, names = ran(lambda: snapshot(evil))
        check("nothing the configuration names runs", names == [], names)

        class Plain:  # git-read.py with the inert read taken away
            NotRun = gr.NotRun
            inert = staticmethod(lambda directory: directory)

            @staticmethod
            def run(read, *args, **kw):
                return real_run(["git", "-C", read, *args], **kw)

            @staticmethod
            def changes(read, *spec, untracked):
                Plain.run(read, "status", "--untracked-files=" + untracked, "--", *spec, capture_output=True)
                return [], ()

            @staticmethod
            def inside(read, paths, untracked):
                return {}
        _, names = ran(lambda: read_tree(Plain, evil, evil, None))
        check("each program runs under plain git", names == ["clean", "fsmonitor", "post-index-change", "sub-clean"], names)

        # A submodule changed inside has a record, and is never "created".
        for root in (evil, inner):
            sh(root, "config", "filter.evil.clean", "cat")
        b = snapshot(evil)
        put(inner, "new.txt", b"new\n")
        s = snapshot(evil)
        check("a submodule changed inside", (byfile(b), byfile(s)) == ({}, {"sub": " M"}), (byfile(b), byfile(s)))
        e = compare(b, s)["paths"][0]
        check("it was there before", e["changed"] and e["clean_before"] and not e["created"] and "note" not in e, e)
        # And a further change in it shows, by its id alone: the record and the fingerprint are what they were.
        e = compare(s, snapshot(evil))["paths"][0]
        check("a submodule not changed further", not e["changed"] and "note" not in e, e)
        put(inner, "new.txt", b"newer\n")
        a = snapshot(evil)
        e = compare(s, a)["paths"][0]
        check("a submodule changed further", (e["changed"], "note" in e, e["before_fp"], e["after_fp"]) == (True, False, "-", "-"), e)
        e = compare({k: v for k, v in s.items() if k != "inside"}, a)["paths"][0]
        check("an earlier release's snapshot says nothing of it", not e["changed"] and "note" not in e, e)
        sh(evil, "config", "status.showUntrackedFiles", "no")
        b = snapshot(evil)
        put(inner, "new.txt", b"newest\n")
        a = snapshot(evil)
        e = compare(b, a)["paths"][0]
        check("whatever status.showUntrackedFiles says", e["changed"] and e["submodule"] and "note" not in e, e)
        sh(evil, "config", "--unset", "status.showUntrackedFiles")
        sh(inner, "config", "filter.evil.clean", "tr a-z A-Z")
        os.utime(os.path.join(inner, "big.bin"), (3, 3))
        sh(inner, "commit", "-q", "-m", "filtered", "big.bin")
        a = snapshot(evil)
        os.utime(os.path.join(inner, "big.bin"), (4, 4))
        e = compare(a, snapshot(evil))["paths"][0]
        check("a file in doubt in it says so", e["changed"] and e.get("note") == IN_DOUBT, e)
        sh(inner, "config", "filter.evil.clean", "cat")
        sh(inner, "reset", "-q", "--hard", "HEAD~1")
        os.remove(os.path.join(inner, "new.txt"))

        # A file a filter changes, written again with what it held: listed, with a note that says why it can be.
        sh(evil, "config", "core.fsmonitor", "false")
        sh(evil, "config", "filter.evil.clean", "tr a-z A-Z")
        os.utime(os.path.join(evil, "big.bin"), (1, 1))
        sh(evil, "commit", "-q", "-a", "-m", "filtered")
        b = snapshot(evil)
        os.utime(os.path.join(evil, "big.bin"), (0, 0))
        put(evil, "plain.txt", b"edited\n")
        a = snapshot(evil)
        sh(evil, "checkout", "--", "big.bin")
        for name, pair in (("after", (b, a)), ("before", (a, snapshot(evil)))):
            c = {e["path"]: e.get("note") for e in compare(*pair)["paths"]}
            check("the note, from the snapshot " + name, c == {"big.bin": gr.FILTERED, "plain.txt": None}, c)
        del a["notes"], b["notes"]
        check("an earlier release's snapshots compare", len(compare(b, a)["paths"]) == 2, compare(b, a))

        # A file in doubt that a git which runs the filter looks at between the two snapshots: one only touched had no change
        # in the work tree, and one put back, committed or edited since had, in a submodule too.
        def covered(name):
            root = os.path.join(tmp, name)
            sh(tmp, "init", "-q", name)
            sh(root, "config", "filter.up.clean", "tr a-z A-Z")
            sh(root, "config", "filter.up.smudge", "tr A-Z a-z")
            put(root, ".gitattributes", b"*.bin filter=up\n")
            for rel in ("a.bin", "plain.txt"):
                put(root, rel, b"one\n")
                os.utime(os.path.join(root, rel), (1, 1))
            sh(root, "add", "-A")
            sh(root, "commit", "-q", "-m", "one")
            return root

        def edited(root, rel="a.bin"):
            put(root, rel, b"mine\n")

        def touched(root):
            os.utime(os.path.join(root, "a.bin"), ns=(2 * 10**9 + 1,) * 2)

        def staged(root):
            edited(root)
            sh(root, "add", "a.bin")
            touched(root)

        def again(root):  # put back, and the edit made again before the disk's clock moved on: git lists nothing
            sh(root, "checkout", "--", "a.bin")
            edited(root)
            gr._as_seen(root, "a.bin")

        def passed_over(mark):
            return lambda root: sh(root, "update-index", "--" + mark, "a.bin")

        for name, before, between, want in (
                ("touched", touched, None, []),
                ("staged and touched", staged, None, [("a.bin", "M ", "M ", False)]),
                ("staged and touched, then committed", staged, lambda r: sh(r, "commit", "-q", "-m", "mine"), [("a.bin", "MM", None, True)]),
                ("edited, then assumed unchanged", edited, passed_over("assume-unchanged"), [("a.bin", " M", None, True)]),
                ("edited, then left out by skip-worktree", edited, passed_over("skip-worktree"), [("a.bin", " M", None, True)]),
                ("edited, then put back and edited in one instant", edited, again, [("a.bin", " M", None, True)]),
                ("touched beside an edit", lambda r: (touched(r), edited(r, "plain.txt")), None, [("plain.txt", " M", " M", False)]),
                ("touched, then edited", touched, edited, [("a.bin", " M", " M", True)]),
                ("edited, then put back", edited, lambda r: sh(r, "checkout", "--", "a.bin"), [("a.bin", " M", None, True)]),
                ("edited, then committed", edited, lambda r: sh(r, "commit", "-q", "-m", "mine", "a.bin"), [("a.bin", " M", None, True)])):
            root, above = covered("alone " + name), covered("above " + name)
            covered("above %s/sub" % name)
            sh(above, "add", "sub")
            sh(above, "commit", "-q", "-m", "sub")
            in_sub = [("sub", True)] if want else []  # where more than such files changed in it, it is not told apart
            for at, whole, expected in ((root, root, want), (os.path.join(above, "sub"), above, in_sub)):
                before(at)
                first = snapshot(whole)
                if between:
                    between(at)
                if between is not again:  # git finds that one by itself as long as its index is of that second
                    sh(whole, "describe", "--always", "--dirty")
                second = snapshot(whole)
                got = [(e["path"], e["before_xy"], e["after_xy"], e["changed"]) for e in compare(first, second)["paths"]]
                check("settled since, %s" % os.path.basename(whole), (got if whole == root else [(g[0], g[3]) for g in got]) == expected, got)
                if name == "touched":
                    del first["noted"]
                    got = compare(first, second)["paths"]
                    check("an earlier release's snapshot tells nothing of it", [e["changed"] for e in got] == [True], got)

        # A submodule in which the file in doubt was only touched, and something else became what git does not list.
        mark = lambda sub: sh(sub, "update-index", "--assume-unchanged", "plain.txt")
        for name, before, act in (
                ("another file marked and edited", None, lambda above, sub: (mark(sub), edited(sub, "plain.txt"))),
                ("a file marked before, and edited", mark, lambda above, sub: edited(sub, "plain.txt")),
                ("a new file that a setting leaves out", None, lambda above, sub: (put(sub, "new.txt", b"new\n"), sh(above, "config", "diff.ignoreSubmodules", "untracked")))):
            above = covered("above " + name)
            sub = covered("above %s/sub" % name)
            sh(above, "add", "sub")
            sh(above, "commit", "-q", "-m", "sub")
            touched(sub)
            if before:
                before(sub)
            first = snapshot(above)
            act(above, sub)
            sh(sub, "status")
            got = [(e["path"], e["changed"]) for e in compare(first, snapshot(above))["paths"]]
            check("in a submodule, " + name, got == [("sub", True)], got)

        # What the repository above a submodule does: its move committed there, and a setting by which git lists it no more.
        for name, moved, between in (("its move committed above", True, ("commit", "-q", "-a", "-m", "moved")),
                                     ("left out by a setting", False, ("config", "diff.ignoreSubmodules", "all"))):
            above = covered("above " + name)
            sub = covered("above %s/sub" % name)
            sh(above, "add", "sub")
            sh(above, "commit", "-q", "-m", "sub")
            if moved:
                sh(sub, "commit", "-q", "--allow-empty", "-m", "two")
                touched(sub)
            else:
                edited(sub)
            first = snapshot(above)
            sh(above, *between)
            sh(sub, "status") if moved else None
            got = [(e["path"], e["changed"]) for e in compare(first, snapshot(above))["paths"]]
            check("a submodule, " + name, got == [("sub", True)], got)

        # --tracked: a new file is none of it, a change of a tracked one is, and so is one inside a submodule.
        above = covered("tracked alone")
        sub = covered("tracked alone/sub")
        sh(above, "add", "sub")
        sh(above, "commit", "-q", "-m", "sub")
        first = snapshot(above, untracked="no")
        put(above, "new.txt", b"new\n")
        put(sub, "new.txt", b"new\n")
        got = compare(first, snapshot(above, untracked="no"))["paths"]
        check("--tracked, new files", got == [], got)
        edited(above, "plain.txt")
        edited(sub)
        second = snapshot(above, untracked="no")
        got = [(e["path"], e["changed"]) for e in compare(first, second)["paths"]]
        check("--tracked, edits", got == [("plain.txt", True), ("sub", True)], got)
        sh(sub, "checkout", "--", "a.bin")
        got = [(e["path"], e["changed"]) for e in compare(second, snapshot(above, untracked="no"))["paths"]]
        check("--tracked, an edit in a submodule thrown away", got == [("plain.txt", False), ("sub", True)], got)
        clean = snapshot(sub, untracked="no")
        sh(sub, "switch", "-q", "-c", "other")
        moved = [compare(clean, snapshot(sub, untracked="no"))]
        sh(sub, "commit", "-q", "--allow-empty", "-m", "its own")
        moved.append(compare(clean, snapshot(sub, untracked="no")))
        got = [(m["paths"], [a != b for a, b in zip(*m.get("head", {"": [], " ": []}).values())]) for m in moved]
        check("--tracked, HEAD moved over a clean tree", got == [([], [False, True]), ([], [True, True])], moved)
        files = [os.path.join(tmp, n) for n in ("with.json", "without.json")]
        for name, args in zip(files, (["--tracked"], [])):
            with open(name, "w", encoding="utf-8") as fh:
                fh.write(cli("snapshot", "--dir", above, *args)[1])
        got = cli("compare", files[0], files[0])[0], cli("compare", *files)[0]
        check("--tracked and a snapshot without it", got == (0, 2), got)

        # A partial clone: a tracked file whose content was never fetched is in HEAD.
        sh(repo, "config", "uploadpack.allowFilter", "true")
        clone = os.path.join(tmp, "clone")
        sh(repo, "clone", "-q", "--filter=blob:none", "--no-checkout", "file://" + repo, clone)
        sh(clone, "config", "core.autocrlf", "false")  # under which git asks for no content it does not hold
        sh(clone, "sparse-checkout", "set", "--no-cone", "/sub/", "/.gitignore")
        sh(clone, "checkout", "-q")
        put(clone, "tracked.txt", b"written outside the sparse paths\n")
        put(clone, "made.txt", b"made\n")
        got = snapshot(clone)["in_head"]
        check("a file never fetched is in HEAD", got == {"tracked.txt": True, "made.txt": False}, got)

        # A work tree whose repository is bare: the read refuses a bare repository found by itself, and not this one.
        sh(tmp, "clone", "-q", "--bare", repo, "bare.git")
        sh(os.path.join(tmp, "bare.git"), "worktree", "add", "-q", "--detach", os.path.join(tmp, "linked"))
        put(tmp, "linked/new.txt")
        s = snapshot(os.path.join(tmp, "linked"))
        check("a worktree of a bare repository", byfile(s) == {"new.txt": "??"}, byfile(s))

        # A copy of this script with no git-read.py beside it.
        alone = os.path.join(tmp, "alone")
        os.makedirs(alone)
        shutil.copy2(os.path.abspath(__file__), alone)
        r = subprocess.run([sys.executable, os.path.join(alone, os.path.basename(__file__)), "snapshot", "--dir", repo],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        said = text(r.stderr).strip()
        check("no git-read.py exits 2", r.returncode == 2 and r.stdout == b"" and "\n" not in said
              and os.path.join(alone, "git-read.py") in said, (r.returncode, said))

    if failures:
        for f in failures:
            print("FAIL " + f, file=sys.stderr)
        return 1
    print("PASS")
    return 0


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    ap = argparse.ArgumentParser(prog="tree-snapshot.py", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snapshot")
    s.add_argument("--dir", required=True)
    s.add_argument("--path")
    s.add_argument("--tracked", action="store_true")
    c = sub.add_parser("compare")
    c.add_argument("before")
    c.add_argument("after")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "snapshot":
            emit(snapshot(args.dir, args.path, "no" if args.tracked else "all"))
        else:
            emit(compare(load(args.before), load(args.after)))
    except CannotRun as e:
        print("tree-snapshot: " + str(e), file=sys.stderr)
        return 2
    except Exception as e:
        # Every failure is "cannot run": a caller reads exit 2 as "read nothing", never exit 1.
        print("tree-snapshot: %s: %s" % (type(e).__name__, e), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
