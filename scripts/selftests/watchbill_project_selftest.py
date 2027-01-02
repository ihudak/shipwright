#!/usr/bin/env python3
"""Self-test of what plugins/workflows-core/scripts/watchbill_project.py writes: build, write and the call `write`.

`watchbill_project.py --selftest` holds look. This one is a file of its own, outside the plugin: it is long, and each of the
two is to end within 20 seconds. Both stand on the script's _lab: a home of their own, where
git's own clean-up is off (maintenance.auto=false), origins that are folders here, stand-ins for ssh, gh, glab, gpg and the
hosts' hooks, and no address that is asked anything.

Standard library only, Python 3.9 on. Usage: python3 scripts/selftests/watchbill_project_selftest.py
Exit 0 where every check passes.
"""
import contextlib
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "plugins", "workflows-core", "scripts", "watchbill_project.py")
_spec = importlib.util.spec_from_file_location("watchbill_project", SCRIPT)
m = sys.modules["watchbill_project"] = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

GH = r"""#!/bin/sh
# A stand-in for gh: signed in where GH_IS says so, and it opens what it is asked for, or says why not.
[ "$1" = auth ] && { [ "$GH_IS" != out ]; exit; }
while [ $# -gt 0 ]; do [ "$1" = --body-file ] && cat "$2" > "$GH_BODY"; shift; done
[ "$GH_IS" = failing ] && { echo "pull request create failed: see https://evil.example/login?x=1, or https://github.com/login." >&2; exit 1; }
[ "$GH_IS" = interrupted ] && { kill -INT $PPID; sleep 5; }
echo "https://${GH_HOST_SAID:-github.com}/ana/lantern-specs/pull/7"
"""
ENDS = """
import importlib.util, os, signal, sys
spec = importlib.util.spec_from_file_location("watchbill_project", sys.argv[1])
m = sys.modules["watchbill_project"] = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
last = []
def ends(name):  # the function is followed by a signal
    real = getattr(m, name)
    def then(*args, **how):
        got = real(*args, **how)
        os.kill(os.getpid(), signal.SIGTERM)
        return got
    setattr(m, name, then)
exec(sys.argv[2])
code = m.main(sys.argv[3:])
if last:
    os.kill(os.getpid(), signal.SIGTERM)
sys.exit(code)
"""
SAYS = "#!/bin/sh\nread old new ref\nb=${ref#refs/heads/}\n"  # how a hook on a host's side begins


def checks(lab):
    """Every program started in here, all it says and all that goes out is held against the keys it made."""
    check, git, put, repository, push, tmp, yml, ident, key = lab.check, lab.git, lab.put, lab.repository, lab.push, lab.tmp, lab.yml, lab.ident, lab.key
    team = "https://board.example"

    # build
    for name in ("Lantern", "Lantern: phase 2 #1", '"Orchard"', "Ana's shop", "B\u00fccherei \U0001f4da", " x ", "Ana's \"Orchard\"", "C:\\lantern #2",
                 "Ana's C:\\lantern #2", "'Ana' and \"Marko\"", "#1", "- x", "true", "'", '"', "a\" #b", "'a' #b", "x" * 300):
        for more in ({}, {"server": team}, {"approval": "admin"}, {"server": team, "approval": "admin"}):
            project = dict({"id": ident, "name": name, "key": key}, **more)
            got = m.read_.parse_project(m.build(project))
            check("build %r %s" % (name, sorted(more)), got == dict(project, name=name.strip()), (got, m.build(project)))
    for odd in ("a#b'c", "#x", "'", '"a"', "a:b"):
        project = {"id": odd, "name": "Lantern", "key": odd + "k"}
        check("an id and a key somebody else made: " + odd, m.read_.parse_project(m.build(project)) == project, m.build(project))
    for name, wanted in (("La\u00a0Lantern", "La Lantern"), ("\u2003Phase\u30002\u00a0", "Phase 2"), ("Lantern\nphase 2", "Lantern phase 2"), ("Lan\u200btern", "Lantern")):
        got = m.read_.parse_project(m.build({"id": ident, "name": name, "key": key}))["name"]
        check("a blank of another kind in %r" % name, got == wanted, got)
    for name in ("Ana's \"Orchard\" #1", "\"Ana's\"", "", "\u200b", "x" * 301):
        try:
            check("no file for %r" % name, False, m.build({"id": ident, "name": name, "key": key}))
        except ValueError as e:
            check("no file for %r" % name, key not in str(e) and ("wholly between quotes" in str(e) and "both kinds" in str(e)) is ("Ana" in name), e)

    # a change keeps what people wrote
    project = {"id": ident, "name": "Lantern", "key": key}
    lines = "id: %s\nname: Lantern\nkey: %s\n" % (ident, key)
    for what, text, change, wanted in (
            ("comments and unknown fields", "# ours, ask Ana\nowner: marko # since May\n\n" + lines + "# the end\n", {"name": "Orchard"},
             "# ours, ask Ana\nowner: marko # since May\n\n" + lines.replace("Lantern", '"Orchard"') + "# the end\n"),
            ("another order", "key: %s # do not touch\nname: 'Lantern'\nid: %s\n" % (key, ident), {"name": "Orchard"},
             'key: %s # do not touch\nname: "Orchard"\nid: %s\n' % (key, ident)),
            ("a field that is added, behind the last one", lines + "# the end\n", {"server": team}, lines + "server: %s\n# the end\n" % team),
            ("a server that does not count", "server: ask Marko\n" + lines, {"name": "Orchard"}, "server: ask Marko\n" + lines.replace("Lantern", '"Orchard"')),
            ("a server that now counts", "server: ask Marko\n" + lines, {"server": team}, "server: %s\n" % team + lines),
            ("a doubled key that changes", "key: old\n" + lines, {"key": "wbp_new"}, lines.replace(key, "wbp_new")),
            ("a doubled key that stays", "key: old\n" + lines, {"name": "Orchard"}, "key: old\n" + lines.replace("Lantern", '"Orchard"')),
            ("the line ends of Windows", lines.replace("\n", "\r\n"), {"name": "Orchard", "server": team},
             lines.replace("Lantern", '"Orchard"').replace("\n", "\r\n") + "server: %s\r\n" % team),
            ("no line end at the end", lines[:-1], {"server": team}, lines + "server: " + team),
            ("nor one of Windows", lines[:-1].replace("\n", "\r\n"), {"server": team}, lines.replace("\n", "\r\n") + "server: " + team),
            ("a byte order mark", "\ufeff" + lines, {"id": "other"}, "\ufeff" + lines.replace(ident, "other")),
            ("bytes that are no UTF-8", "# caf\udce9\n" + lines, {"name": "Orchard"}, "# caf\udce9\n" + lines.replace("Lantern", '"Orchard"')),
            ("a field of the same name further in", lines + "other:\n  name: x\n", {"name": "Orchard"}, lines.replace("Lantern", '"Orchard"') + "other:\n  name: x\n")):
        before = m.read_.parse_project(text)
        got = m._rewritten(text, before, dict(before, **change))
        check("kept: " + what, got == wanted, got)
    full = lines + "#" + "\u00e9" * ((m.read_.MOST_PROJECT_BYTES - len(lines) - 10) // 2) + "\n"  # by its characters it is half as long
    try:
        check("no change that makes the file too large", False, len(m._rewritten(full, project, dict(project, server=team))))
    except ValueError as e:
        check("no change that makes the file too large", "too large" in str(e), e)

    # the links that are shown
    other = "(a link of another host)"
    for text, wanted in (("see https://h.example/a?b#c, or http://H.example:8443.", None), ("https://h.example", None), ("no link, h.example", None),
                         ("https://h.example.evil.example/", other), ("https://h.example@evil.example/", other), ("https://h.example\\@evil.example/", other),
                         ("https://ana:x@h.example/", other), ("https://h.example/,https://evil.example/", "https://h.example/," + other), ("<https://evil.example/>.", "<" + other + ">."),
                         ("HTTP://evil.example", other), ("https://", other)):
        got = m._unlinked(text, "https://h.example/ana/lantern-specs")
        check("shown of %r" % text, got == (wanted or text), got)
    check("no page, no link", m._unlinked("https://h.example/", None) == other)

    # a push that goes elsewhere
    work, _ = repository("elsewhere")
    web, ssh_ = "https://github.com/ana/lantern-specs", "git@github.com:ana/lantern-specs.git"
    for url, pushes, wanted in ((web, [ssh_], False), (ssh_, [web + ".git/"], False), ("git@work:ana/lantern-specs.git", [web], False), (web, ["ssh://git@ssh.github.com:443/Ana/lantern-specs.git"], False),
                                (web, [web, ssh_], False), ("https://h.example:8443/a/b", ["ssh://git@h.example:2222/a/b.git"], False),
                                (web, ["git@github.com:ana/other.git"], True), (web, [web, "git@gitlab.com:ana/lantern-specs.git"], True), ("https://h.example:8443/a/b", ["https://h.example/a/b"], True),
                                ("ssh://git@h.example:2222/a/b.git", ["git@h.example:a/b.git"], True), (web, ["/srv/lantern-specs.git"], True), ("../lantern-specs.git", ["../lantern-specs.git/"], False),
                                ("ssh://git@[::1]/a/b.git", ["ssh://git@[::2]/a/b.git"], True)):
        git(work, "remote", "set-url", "origin", url)
        subprocess.run(["git", "-C", work, "config", "--unset-all", "remote.origin.pushurl"])  # none at first
        for push_url in pushes:
            git(work, "config", "--add", "remote.origin.pushurl", push_url)
        got = m._elsewhere(work)
        check("pushed from %s to %s" % (url, pushes), got is wanted, got)

    tools, body, traced, aside = (os.path.join(tmp, x) for x in ("tools", "gh-body", "git-trace", "aside"))
    os.makedirs(aside)
    put(os.path.join(tools, "gh"), GH, 0o755)
    put(os.path.join(tools, "glab"), "#!/bin/sh\nexit 1\n", 0o755)
    held, temp, recorded, probe = dict(os.environ), tempfile.tempdir, m._record, m._probe
    started, said, on = [], [], [True]
    sys.addaudithook(lambda event, args: started.append((list(map(str, args[1])), args[3])) if event == "subprocess.Popen" and on[0] else None)

    def wrote(work, **how):
        got = m.write(work, **dict({"not_public": True}, **how))  # of an origin in a folder here nobody can tell who reads it
        said.append(json.dumps(got, ensure_ascii=False))
        return got

    def started_with(*words):
        return [args for args, _ in started if [os.path.basename(args[0])] + args[1:len(words)] == list(words)]

    def branches(bare):
        return git(bare, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()

    def file_at(repo, ref, folder=""):
        return m.read_.parse_project(git(repo, "show", "%s:%s.dev-workflows/project.yml" % (ref, folder)))

    def standing(work):
        """All of the checkout that write must leave as it is, byte for byte, and the default branch of origin."""
        with open(os.path.join(work, ".git", "index"), "rb") as fh:
            index = fh.read()
        files = {}
        for top, folders, names in os.walk(work):
            if ".git" in folders:
                folders.remove(".git")
            for name in names:
                with open(os.path.join(top, name), "rb") as fh:
                    files[os.path.join(top, name)] = fh.read()
        kept = {}
        for name in ("HEAD", "config", "MERGE_HEAD", "MERGE_MSG", "ORIG_HEAD"):
            if os.path.exists(os.path.join(work, ".git", name)):
                with open(os.path.join(work, ".git", name), "rb") as fh:
                    kept[name] = fh.read()
        return (index, files, kept, sorted(set(os.listdir(os.path.join(work, ".git"))) - {"FETCH_HEAD"}), git(work, "--no-optional-locks", "status", "--porcelain=v2", "--branch"),
                git(work, "for-each-ref", "refs/heads", "refs/stash", "refs/tags"), git(work, "stash", "list"), git(work, "ls-remote", "origin", "refs/heads/main"))

    def hosted(name, url, hook=None):
        """A clone whose origin is named by the url, while git goes to the bare repository beside it, which answers a push by the hook."""
        work, bare = repository(name)
        git(work, "remote", "set-url", "origin", url)
        git(work, "config", "url.%s.insteadOf" % bare, url)
        git(bare, "config", "receive.advertisePushOptions", "true")
        if hook:
            put(os.path.join(bare, "hooks", "post-receive"), hook, 0o755)
        return work, bare

    try:
        tempfile.tempdir = aside
        os.environ.update(PATH=tools + os.pathsep + os.environ["PATH"], GH_BODY=body, GIT_TRACE=traced, TMPDIR=aside)

        # a checkout in the middle of a merge, on another branch, with something staged, something untracked and a stash
        work, bare = repository("busy")
        for name, text in (("a.txt", "a\n"), ("b.txt", "b\n")):
            put(os.path.join(work, name), text)
        git(work, "add", "-A")
        git(work, "commit", "-q", "-m", "files")
        git(work, "push", "-q", "origin", "HEAD:main")
        put(os.path.join(work, "b.txt"), "stashed\n")
        git(work, "stash", "push", "-q", "-m", "kept")
        for branch, text in (("theirs", "theirs\n"), ("mine", "mine\n")):
            git(work, "switch", "-q", "-c", branch, "origin/main")
            put(os.path.join(work, "a.txt"), text)
            git(work, "commit", "-q", "-a", "-m", branch)
        subprocess.run(["git", "-C", work, "merge", "theirs"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        put(os.path.join(work, "staged.txt"), "staged\n")
        git(work, "add", "staged.txt")
        put(os.path.join(work, "untracked.txt"), "untracked\n")
        put(os.path.join(work, ".dev-workflows", "project.yml"), "somebody's draft\n")
        before = standing(work)
        check("the checkout is in a merge", "MERGE_HEAD" in before[2] and "u UU" in before[4] and "? untracked.txt" in before[4] and before[6], before[4])
        got = wrote(work, name="Lantern: phase 2 #1")
        check("the first file", got["done"] and got["why"] is None and re.fullmatch("watchbill/project-[0-9a-f]{8}", got["branch"] or "") and
              (got["url"], got["opened"], got["new_key"]) == (None, False, False), got)
        check("the checkout is as it was", standing(work) == before, standing(work))
        check("one branch more", branches(bare) == ["main", got["branch"]], branches(bare))
        check("whose one difference is the file", git(bare, "diff-tree", "-r", "--name-status", "main", got["branch"]) == "A\t.dev-workflows/project.yml")
        made = git(bare, "log", "-1", "--format=%H|%P|%an <%ae>|%cn|%B", got["branch"]).split("|")
        check("one commit on the default branch, in the person's name", made[0].startswith(got["branch"][-8:]) and made[1:] == [
            git(bare, "rev-parse", "main"), "Ana <ana@example.com>", "Ana", "chore: give this project its name for Watchbill"], made)
        project = file_at(bare, got["branch"])
        check("its fields", sorted(project) == ["id", "key", "name"] and project["name"] == "Lantern: phase 2 #1" and
              re.fullmatch("[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}", project["id"]) and
              re.fullmatch("wbp_[A-Za-z0-9_-]{43}", project["key"]), sorted(project))
        check("no temporary file", os.listdir(aside) == [], os.listdir(aside))
        check("it waits from now on", m.state_of(work)["request"] == {"branch": got["branch"], "url": None}, m.state_of(work))
        records = os.path.join(tmp, ".claude", "dev-workflows", "opened-prs")
        with open(os.path.join(records, os.listdir(records)[0]), encoding="utf-8") as fh:
            record = json.load(fh)
        check("after-merge.py knows the branch", len(os.listdir(records)) == 1 and [record[x] for x in ("repo_path", "branch", "kind", "command", "head", "pr", "url")] ==
              [work, got["branch"], "specs", "/workflows-core:project", made[0], None, None], record)

        shutil.rmtree(records)
        put(records, "no folder\n")
        git(bare, "branch", "-q", "-D", got["branch"])
        unrecorded = wrote(work, name="Lantern")
        check("a branch that could not be recorded is there all the same", unrecorded["done"] and "not recorded" in unrecorded["why"] and
              "\n" not in unrecorded["why"] and branches(bare) == ["main", unrecorded["branch"]], unrecorded)
        os.unlink(records)
        got = unrecorded
        m._record = lambda *args: None  # a Python start each time; the real one runs again below

        # a second one while it waits
        pushes = len(started_with("git")), branches(bare)
        again = wrote(work, name="Orchard")
        check("a second one while the first waits", not again["done"] and again["branch"] == got["branch"] and got["branch"] in again["why"] and "is not merged yet" in again["why"] and
              branches(bare) == pushes[1] and not [a for a in started_with("git")[pushes[0]:] if "push" in a or "commit-tree" in a], again)

        # changes of a file that is there
        work, bare = repository("there to change")
        push(work, "main", yml + "server: %s\n" % team)
        m.store.save_servers([{"address": team, "key": "wbk_teamkeyteamkey", "receives": "work"},
                            {"address": "https://two.example", "key": "wbk_twokeytwokey", "receives": "work"},
                            {"address": "https://mine.example", "key": "wbk_ownkeyownkey", "receives": "everything"}])
        old = {"id": ident, "name": "Lantern", "key": key, "server": team}
        git(work, "fetch", "-q")  # else the status says anew how far origin's branch is
        for how, wanted, fresh in (
                ({"name": "  Orchard "}, {"name": "Orchard"}, False), ({"new_key": True}, {}, True), ({"approval": True}, {"approval": "admin"}, True),
                ({"server": "https://Two.example/"}, {"server": "https://two.example"}, False), ({"no_server": True}, {"server": None}, False),
                ({"name": "Orchard", "server": "https://two.example", "approval": True}, {"name": "Orchard", "server": "https://two.example", "approval": "admin"}, True)):
            before = standing(work)
            got = wrote(work, **how)
            check("done: %s" % how, got["done"] and got["new_key"] is fresh and standing(work) == before, got)
            project = file_at(bare, got["branch"])
            check("changed by %s" % how, {k: v for k, v in dict(old, **wanted).items() if v and k != "key"} == {k: v for k, v in project.items() if k != "key"}
                  and (project["key"] != key) is fresh, how)
            check("the message of a change", git(bare, "log", "-1", "--format=%s", got["branch"]) == "chore: change this project's Watchbill settings")
            git(bare, "branch", "-q", "-D", got["branch"])
        for how, word in (({}, "Nothing"), ({"name": "Lantern"}, "Nothing"), ({"server": "HTTPS://board.example/"}, "Nothing"),
                          ({"server": "https://else.example"}, "server"), ({"server": "https://mine.example"}, "server"), ({"server": "x"}, "server"),
                          ({"name": " \n\t"}, "empty"), ({"name": "x" * 301}, "300"), ({"name": "Ana's \"Orchard\" #1"}, "quotes")):
            got = wrote(work, **how)
            check("refused: %s" % how, not got["done"] and word in got["why"] and got["branch"] is got["url"] is None and not got["new_key"]
                  and ".example" not in got["why"] and branches(bare) == ["main"], got)
        with open(os.path.join(push(work, "main", yml), ".dev-workflows", "project.yml"), encoding="utf-8") as fh:
            check("the file to change", fh.read() == yml)
        odd = "\ufeff# ours\r\n" + yml.replace("\n", "\r\n") + "owner: marko\r\n"
        push(work, "main", odd)
        got = wrote(work, name="Orchard")
        text = subprocess.run(["git", "-C", bare, "show", got["branch"] + ":.dev-workflows/project.yml"], stdout=subprocess.PIPE).stdout if got["branch"] else b""
        check("a change keeps every other byte", text == odd.replace("Lantern", '"Orchard"').encode("utf-8"), got)
        git(bare, "branch", "-q", "-D", got["branch"])
        push(work, "main", yml + "approval: admin\n")
        got = wrote(work, approval=True)
        check("approval is there already", not got["done"] and "admin" in got["why"] and branches(bare) == ["main"], got)
        got = wrote(work, approval=True, name="Orchard")
        check("and makes no new key beside another change", got["done"] and not got["new_key"] and
              file_at(bare, got["branch"]) == {"id": ident, "name": "Orchard", "key": key, "approval": "admin"}, got)

        # a file that does not count is made anew; approval goes with a new file too
        work, bare = repository("invalid to write")
        push(work, "main", "name: Lantern\nkey: %s\n" % key)
        got = wrote(work, name="Lantern", server=team, approval=True)
        project = file_at(bare, got["branch"])
        check("in place of one that does not count", got["done"] and not got["new_key"] and project["key"] != key and project["id"] != ident and
              (project["server"], project["approval"]) == (team, "admin"), got)

        # what is refused before anything is made
        plain, lonely, empty = (os.path.join(tmp, x) for x in ("write-plain", "write-lonely", "write-empty"))
        for folder in (plain, lonely, empty):
            os.makedirs(folder)
        git(empty, "init", "-q")
        git(lonely, "init", "-q")
        git(lonely, "commit", "-q", "--allow-empty", "-m", "x")
        gone, _ = repository("write-offline")
        git(gone, "remote", "set-url", "origin", os.path.join(tmp, "gone", "lantern-specs.git"))
        for folder, word in ((plain, "repository"), (empty, "commit"), (lonely, "origin"), (gone, "reached"), (repository("write-none", commit=False)[0], "commit")):
            count = len(started_with("git"))
            got = wrote(folder, name="Lantern")
            check("refused in " + os.path.basename(folder), not got["done"] and word in got["why"] and not [a for a in started_with("git")[count:] if "hash-object" in a], got)

        # the specs in a folder of a larger repository, and something else in the folder's place
        work, bare = repository("write-larger", "shop.git")
        put(os.path.join(work, "docs", "specs", "x.md"), "x\n")
        git(work, "add", "-A")
        git(work, "commit", "-q", "-m", "specs")
        git(work, "push", "-q", "origin", "HEAD:main")
        git(work, "config", "remote.origin.fetch", "+refs/heads/main:refs/remotes/origin/main")  # as git clone --single-branch leaves it
        got = wrote(os.path.join(work, "docs", "specs"))
        check("it waits in a clone of one branch too", m.state_of(os.path.join(work, "docs", "specs"))["request"] == {"branch": got["branch"], "url": None}, got)
        check("in a folder, under the name that is offered", got["done"] and git(bare, "diff-tree", "-r", "--name-status", "main", got["branch"]) ==
              "A\tdocs/specs/.dev-workflows/project.yml" and file_at(bare, got["branch"], "docs/specs/")["name"] == "shop", got)
        work, bare = repository("write-link")
        os.symlink("elsewhere", os.path.join(work, ".dev-workflows"))
        git(work, "add", "-A")
        git(work, "commit", "-q", "-m", "a link")
        git(work, "push", "-q", "origin", "HEAD:main")
        got = wrote(work, name="Lantern")
        check("a link in the folder's place stays", not got["done"] and got["why"] and branches(bare) == ["main"], got)

        # a server that refuses, one that shows the file it refuses, a commit that cannot be made, and a signed one
        work, bare = repository("refusing")
        for hook, line in (("echo 'No branch of that name here'\necho 'error: ask Marko'\nexit 1\n", "No branch of that name here"),
                           ("echo 'Sign in at (https://evil.example/login), HTTPS://evil.example or https://h.example\\@evil.example/x.'\nexit 1\n",
                            "Sign in at ((a link of another host)), (a link of another host) or (a link of another host)."),
                           ("read old new ref\necho; echo '====='\ngit show $new:.dev-workflows/project.yml | grep key:\nexit 1\n", "key:")):
            put(os.path.join(bare, "hooks", "pre-receive"), "#!/bin/sh\n" + hook, 0o755)
            before = standing(work)
            got = wrote(work, name="Lantern")
            check("refused by a hook: " + line, not got["done"] and line in got["why"] and "\n" not in got["why"] and got["branch"] is None and
                  branches(bare) == ["main"] and standing(work) == before and os.listdir(aside) == [] and m.state_of(work)["state"] == "none", got)
        older = "an-older-key-of-another-form"
        put(os.path.join(bare, "hooks", "pre-receive"), "#!/bin/sh\nread old new ref\necho $(git show main:.dev-workflows/project.yml) wbk_somebodys\nexit 1\n", 0o755)
        other, there = repository("refusing a change")
        push(other, "main", yml.replace(key, older))
        shutil.copy2(os.path.join(bare, "hooks", "pre-receive"), os.path.join(there, "hooks", "pre-receive"))
        got = wrote(other, new_key=True)
        check("nor is a key of another form shown, or one of somebody else's", not got["done"] and "name: Lantern" in got["why"] and older not in got["why"]
              and "somebodys" not in got["why"], got)
        os.unlink(os.path.join(bare, "hooks", "pre-receive"))
        put(os.path.join(work, ".git", "hooks", "pre-push"), "#!/bin/sh\necho 'not today' >&2\nexit 1\n", 0o755)
        got = wrote(work, name="Lantern")
        check("the person's pre-push hook is asked", not got["done"] and got["why"] and branches(bare) == ["main"], got)
        os.unlink(os.path.join(work, ".git", "hooks", "pre-push"))
        git(work, "config", "commit.gpgsign", "true")
        git(work, "config", "gpg.program", "false")
        got = wrote(work, name="Lantern")
        check("a signature that fails", not got["done"] and "sign" in got["why"] and "\n" not in got["why"] and branches(bare) == ["main"], got)
        put(os.path.join(tools, "gpg"), "#!/bin/sh\ncat > /dev/null\necho '[GNUPG:] SIG_CREATED D 1 8 00 1 F' >&2\n"
            "printf -- '-----BEGIN PGP SIGNATURE-----\\n\\nx\\n-----END PGP SIGNATURE-----\\n'\n", 0o755)
        git(work, "config", "gpg.program", os.path.join(tools, "gpg"))
        git(work, "config", "push.followTags", "true")
        git(work, "config", "push.pushOption", "merge_request.merge_when_pipeline_succeeds")
        git(bare, "config", "receive.advertisePushOptions", "true")
        put(os.path.join(bare, "hooks", "post-receive"), "#!/bin/sh\necho $GIT_PUSH_OPTION_COUNT > %s\n" % shlex.quote(os.path.join(tmp, "options")), 0o755)
        git(work, "tag", "-a", "-m", "mine", "v1", "origin/main")
        got = wrote(work, name="Lantern")
        check("signed where the person signs", got["done"] and "\ngpgsig " in git(bare, "cat-file", "commit", got["branch"]), got)
        check("no tag goes along", git(bare, "tag", "--list") == "", git(bare, "tag", "--list"))
        with open(os.path.join(tmp, "options"), encoding="utf-8") as fh:
            options = fh.read().strip()
        check("nor an option of the person's settings", options in ("", "0"), options)
        git(bare, "branch", "-q", "-D", got["branch"])
        git(work, "config", "commit.gpgsign", "false")
        git(work, "config", "user.name", "")
        got = wrote(work, name="Lantern")
        check("no name for the commit", not got["done"] and "'git config user.name" in got["why"] and "'git config user.email" in got["why"] and branches(bare) == ["main"], got)
        git(work, "config", "--unset", "user.name")
        os.environ["GIT_CONFIG_GLOBAL"] = os.devnull
        git(work, "config", "user.useConfigOnly", "true")
        got = wrote(work, name="Lantern")
        check("nor an address", not got["done"] and "'git config user.email" in got["why"] and branches(bare) == ["main"], got)
        os.environ["GIT_CONFIG_GLOBAL"] = held["GIT_CONFIG_GLOBAL"]

        # a push that goes to another repository
        work, bare = repository("pushed elsewhere")
        other = repository("the other one")[1]
        git(work, "config", "remote.origin.pushurl", other)
        got = wrote(work, name="Lantern")
        check("a push that goes elsewhere is not made", not got["done"] and "pushurl" in got["why"] and "as far as the addresses tell" in got["why"] and "the same address" in got["why"] and branches(bare) == branches(other) == ["main"], got)

        # a clone that left out the files, and the command that the refusal names
        work, bare = repository("without files")
        git(bare, "config", "uploadpack.allowFilter", "true")
        git(bare, "config", "uploadpack.allowAnySHA1InWant", "true")
        part = os.path.join(tmp, "without files", "part")
        git(tmp, "clone", "-q", "--filter=blob:none", "file://" + bare, part)
        push(work, "main", yml)
        try:
            got = wrote(part, name="Orchard")
        except m.git_read.NotRun as e:
            got = {"done": None, "why": str(e)}
        named = re.search("'git (cat-file -e [0-9a-f]+:[./a-z-]+)'", got["why"] or "")
        check("a clone without the file says what brings it", got["done"] is False and named, got)
        if named:
            git(part, *named.group(1).split())
            got = wrote(part, name="Orchard")
            check("and then it works", got["done"] and file_at(bare, got["branch"]) == {"id": ident, "name": "Orchard", "key": key}, got)

        # the hosts
        links = {"bitbucket": "https://bitbucket.org/ana/lantern-specs/pull-requests/new?source=$b&t=1", "else": "https://evil.example/ana/lantern-specs?b=$b",
                 "own": "https://h.example/ana/lantern-specs/compare/main...$b", "trick": "https://evil.example\\\\@h.example/$b",
                 "terms": "https://bitbucket.org/product/terms", "list": "https://bitbucket.org/ana/lantern-specs/pull-requests/"}
        answers = {name: SAYS + "echo; echo \"Create pull request for $b:\"\n" + "".join("echo \"  %s\"\n" % links[x] for x in lines) for name, lines in (
            ("bitbucket", ("bitbucket",)), ("else", ("else", "trick")), ("both", ("else", "own")), ("none", ()), ("terms", ("terms",)), ("list", ("terms", "list")))}
        new = "https://bitbucket.org/ana/lantern-specs/pull-requests/new?source=watchbill%%2F%s&dest=main"
        for origin, hook, wanted in (
                ("git@bitbucket.org:ana/lantern-specs.git", "bitbucket", "https://bitbucket.org/ana/lantern-specs/pull-requests/new?source=watchbill/%s&t=1"),
                ("git@bitbucket.org:ana/lantern-specs.git", "else", new), ("git@bitbucket.org:ana/lantern-specs.git", "none", new),
                ("git@bitbucket.org:ana/lantern-specs.git", "terms", new), ("git@bitbucket.org:ana/lantern-specs.git", "list", links["list"] + "%.0s"),
                ("git@h.example:ana/lantern-specs.git", "both", "https://h.example/ana/lantern-specs/compare/main...watchbill/%s"),
                ("git@h.example:ana/lantern-specs.git", "else", None), ("git@h.example:ana/lantern-specs.git", "none", None)):
            work, bare = hosted("%s says %s" % (re.search("@(.*):", origin).group(1), hook), origin, answers[hook])
            got = wrote(work, name="Lantern")
            check("the link at %s, where its answer has %s" % (origin, hook), got["done"] and not got["opened"] and got["why"] is None and
                  got["url"] == (wanted and wanted % got["branch"].split("/")[1]), got)

        pull, compare = "https://github.com/ana/lantern-specs/pull/7", "https://github.com/ana/lantern-specs/compare/main...%s?expand=1"
        for how, wanted, opened in (("in", pull, True), ("out", compare, False), ("failing", compare, False), ("elsewhere", compare, False), ("absent", compare, False)):
            work, bare = hosted("gh " + how, "git@github.com:ana/lantern-specs.git")
            os.environ.update(GH_IS=how, GH_HOST_SAID="evil.example" if how == "elsewhere" else "")
            if how == "absent":
                os.environ["PATH"] = os.path.join(tmp, "no-gh")
                put(os.path.join(tmp, "no-gh", "git"), '#!/bin/sh\nexec %s "$@"\n' % shlex.quote(shutil.which("git", path=held["PATH"])), 0o755)
            before = len(started)
            m._record = recorded if how == "in" else lambda *args: None
            got = wrote(work, name="Lantern")
            os.environ["PATH"] = tools + os.pathsep + held["PATH"]
            asked = [args for args, _ in started[before:] if os.path.basename(args[0]) == "gh"]
            check("gh %s" % how, got["done"] and got["opened"] is opened and got["url"] == (wanted if opened else wanted % got["branch"]), got)
            check("why gh %s opened none" % how, (got["why"] is None) is (how in ("in", "out", "absent")) and "\n" not in (got["why"] or "") and "evil" not in (got["why"] or ""), got)
            if how == "in":
                check("what gh is asked", asked[0][1:] == ["auth", "status", "--hostname", "github.com"] and len(asked) == 2 and asked[1][1:-1] == [
                    "pr", "create", "-R", "github.com/ana/lantern-specs", "--base", "main", "--head", got["branch"], "--title",
                    "chore: give this project its name for Watchbill", "--body-file"], asked)
                with open(body, encoding="utf-8") as fh:
                    text = fh.read()
                check("the request's text", text.count(". ") + text.count(".\n") == 4 and "secret scanner" in text and "merged" in text and "key" in text and "\n" not in text.strip(), text)
                said.append(text)
                with open(max((os.path.join(records, x) for x in os.listdir(records)), key=os.path.getmtime), encoding="utf-8") as fh:
                    record = json.load(fh)
                check("its number and address are recorded", (record["pr"], record["url"], record["branch"]) == (7, pull, got["branch"]), record)
            elif how == "failing":
                check("gh's links", got["why"] == "gh could not open the pull request: pull request create failed: see (a link of another host), or https://github.com/login.", got)
            elif how == "out":
                check("gh is asked for nothing where it is not signed in", len(asked) == 1, asked)
        work, bare = hosted("too long", "git@github.com:ana/%s.git" % ("x" * 400))
        got = wrote(work, name="Lantern")
        check("an address too long for a page", got["done"] and (got["url"], got["opened"], got["why"]) == (None, False, None), got)
        work, _ = hosted("gh waits", "git@github.com:ana/lantern-specs.git")
        push_name = wrote(work, name="Lantern")["branch"]
        got = wrote(work, name="Lantern")
        check("the page of the one that waits", (got["done"], got["branch"], got["url"]) == (False, push_name, compare % push_name), got)

        # a signal during the push, and one once the branch is there
        work, bare = repository("push interrupted")
        put(os.path.join(work, ".git", "hooks", "pre-push"), "#!/bin/sh\nkill -INT %d\nsleep 5\n" % os.getpid(), 0o755)
        with contextlib.redirect_stderr(io.StringIO()) as told:
            code = m.main(["write", "--specs", work, "--name", "Lantern", "--not-public"])
        said.append(told.getvalue())
        check("an interrupted push names the branch too", code == 2 and re.search("interrupted: the branch watchbill/project-[0-9a-f]{8} was being pushed, and look says", told.getvalue())
              and branches(bare) == ["main"], told.getvalue())
        work, bare = hosted("gh interrupted", "git@github.com:ana/lantern-specs.git")
        shutil.rmtree(records)
        os.environ["GH_IS"], m._record = "interrupted", recorded
        with contextlib.redirect_stderr(io.StringIO()) as told:
            code = m.main(["write", "--specs", work, "--name", "Lantern"])
        m._record, os.environ["GH_IS"] = lambda *args: None, "in"
        said.append(told.getvalue())
        check("an interrupted request names the branch", code == 2 and told.getvalue().count("\n") == 1 and branches(bare)[1:] == re.findall("watchbill/project-[0-9a-f]{8}", told.getvalue()), told.getvalue())
        check("which is recorded", len(os.listdir(records) if os.path.isdir(records) else []) == 1 and os.listdir(aside) == [], os.listdir(aside))

        for how in ("options", "no options", "not open", "another host"):
            work, bare = hosted("gitlab " + how, "git@git.example.com:acme/shop.git", m.forge.HOOK if how != "not open" else m.forge.HOOK.replace(
                'if not g("rev-parse", "--verify", "--quiet", "refs/heads/" + t):', "if True:").replace("does not exist", "see https://evil.example/a or https://git.example.com/help"))
            git(bare, "config", "receive.advertisePushOptions", "false" if how == "no options" else "true")
            if how == "another host":
                put(os.path.join(bare, "hooks", "post-receive"), m.forge.HOOK.replace("https://git.example.com/", "https://web.example/"), 0o755)
            before = standing(work)
            got = wrote(work, name="Lantern")
            check("the checkout at a GitLab, " + how, got["done"] and standing(work) == before and branches(bare) == ["main", got["branch"]], got)
            if how == "options":
                check("the push opens the merge request", (got["url"], got["opened"], got["why"]) == ("https://git.example.com/acme/shop/-/merge_requests/1", True, None), got)
                with open(os.path.join(bare, "requests", "1"), encoding="utf-8") as fh:
                    asked = fh.read()
                said.append(asked)
                check("what it asks for", asked.split("\n", 3) == [got["branch"] + " open", "main", "chore: give this project its name for Watchbill", text.strip()], asked)
            elif how == "another host":
                check("a request that GitLab names by another host has origin's", (got["url"], got["opened"], got["why"]) == ("https://git.example.com/acme/shop/-/merge_requests/1", True, None), got)
            else:
                check("the page that opens one, " + how, not got["opened"] and got["url"].startswith("https://git.example.com/acme/shop/-/merge_requests/new?") and
                      got["branch"].replace("/", "%2F") in got["url"] and got["why"], got)
                check("a GitLab's links, " + how, "evil" not in got["why"] and ("see (a link of another host) or https://git.example.com/help" in got["why"]) is (how == "not open"), got)

        # who can read the key
        public = [None]
        m._probe = lambda url: public[0]
        both = [hosted("read by " + x, "https://h.example/ana/lantern-specs.git") for x in ("none", "there", "admin")]
        for (work, _), text in zip(both[1:], (yml, yml + "approval: admin\n")):
            push(work, "main", text)
            git(work, "fetch", "-q")

        def objects(repo):
            return git(repo, "cat-file", "--batch-all-objects", "--batch-check")
        none, there, admin = both
        for seen, (work, bare), how, needs, done, word in (
                (True, none, {}, "approval", False, "has to let people in"), (True, none, {"not_public": True}, "approval", False, "has to let people in"), (True, none, {"approval": True}, None, True, None),
                (True, there, {"new_key": True}, "approval", False, "has to let people in"), (True, there, {"new_key": True, "approval": True}, None, True, None),
                (True, admin, {"new_key": True}, None, True, None), (True, there, {"name": "Orchard"}, None, True, "merge this first, then run /workflows-core:project again and choose Who joins needs the admin"), (True, admin, {"name": "Orchard"}, None, True, None),
                (True, admin, {"name": "Orchard", "not_public": True}, None, True, None), (True, there, {"server": team, "not_public": True}, None, True, "merge this first"),
                (None, none, {}, "visibility", False, "cannot be told"), (None, none, {"not_public": True}, None, True, None), (None, none, {"approval": True}, None, True, None),
                (None, there, {"new_key": True}, "visibility", False, "cannot be told"), (None, there, {"new_key": True, "not_public": True}, None, True, None),
                (None, admin, {"new_key": True}, None, True, None), (None, there, {"name": "Orchard"}, None, True, None),
                (False, none, {}, None, True, None), (False, there, {"new_key": True}, None, True, None), (False, there, {"name": "Orchard"}, None, True, None)):
            public[0] = seen
            before = None if done else (objects(bare), objects(work))
            got = wrote(work, **dict({"name": "Lantern", "not_public": False} if work == none[0] else {"not_public": False}, **how))
            row = "public %s, %s, %s: " % (seen, os.path.basename(os.path.dirname(work)), how)
            check(row + "done and needs", (got["done"], got["needs"]) == (done, needs), got)
            check(row + "why", word in (got["why"] or "") if word else got["why"] is None, got)
            check(row + "no flag for the person to read", "--" not in (got["why"] or ""), got)
            check(row + "what comes first is said where something was pushed alone", done or "merge" not in got["why"] and "again" not in got["why"], got)
            if not done:
                check(row + "nothing left this machine, or was made on it", (objects(bare), objects(work)) == before and branches(bare) == ["main"], branches(bare))
            if got["done"]:
                check(row + "admin", ("approval" in file_at(bare, got["branch"])) is ("approval" in how or work == admin[0]), got)
                git(bare, "branch", "-q", "-D", got["branch"])

        # two at the same moment: a hook holds each push until both are there
        work, bare = repository("two at once")
        both = os.path.join(tmp, "both")
        os.makedirs(both)
        put(os.path.join(work, ".git", "hooks", "pre-push"), '#!/bin/sh\n: > %s/$$\nn=0\nuntil [ "$(ls %s | wc -l)" -ge 2 ] || [ $n -gt 200 ]; do sleep 0.05; n=$((n + 1)); done\n' % (
            (shlex.quote(both),) * 2), 0o755)
        before = standing(work)
        calls = [subprocess.Popen([sys.executable, "-I", SCRIPT, "write", "--specs", work, "--name", name, "--server", team, "--approval"],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE) for name in ("Lantern", "Orchard")]
        ends = [call.communicate() for call in calls]
        said += [(out + err).decode("utf-8", "replace") for out, err in ends]
        got = [json.loads(out) for out, _ in ends]
        check("two at once", [call.returncode for call in calls] == [0, 0] and all(x["done"] for x in got) and [err for _, err in ends] == [b"", b""], ends)
        check("each has its branch", branches(bare) == sorted(["main"] + [x["branch"] for x in got]) and standing(work) == before and
              [file_at(bare, x["branch"])["name"] for x in got] == ["Lantern", "Orchard"] and os.listdir(aside) == [], branches(bare))

        # the command
        for args, code in ((("--name", "Lantern"), 2), (("--specs", work, "--server", team, "--no-server"), 2), (("--specs", plain), 0), (("--specs", work), 0)):
            done = subprocess.run([sys.executable, "-I", SCRIPT, "write", *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            said.append((done.stdout + done.stderr).decode("utf-8", "replace"))
            check("the command with %s" % (args,), done.returncode == code and (done.stderr.count(b"\n") == 1 and not done.stdout if code else
                  sorted(json.loads(done.stdout)) == ["branch", "done", "needs", "new_key", "opened", "url", "why"] and not done.stderr), done)

        on[0], stray = False, "wbk_" + "typedinthewrongplace"  # no program of the script's is given it
        for args in (("look", "--specs", work, stray), ("write", "--specs", work, "wbp_" + stray[4:]), (stray,)):
            done = subprocess.run([sys.executable, "-I", SCRIPT, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            check("a key in the wrong place of %s" % args[0][:5], done.returncode == 2 and not done.stdout and done.stderr.count(b"\n") == 1 and b"wrongplace" not in done.stderr, done)
        on[0] = True
        # a signal while the commit is made: the stand-in for git sends it to the script, which started it
        work, bare = repository("ended")
        real = shutil.which("git", path=held["PATH"])
        for name in ("TERM", "HUP"):
            put(os.path.join(tools, "git"), '#!/bin/sh\ncase " $* " in *" write-tree "*) kill -%s $PPID; sleep 2;; esac\nexec %s "$@"\n' % (name, shlex.quote(real)), 0o755)
            before = standing(work)
            done = subprocess.run([sys.executable, "-I", SCRIPT, "write", "--specs", work, "--not-public"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            said.append((done.stdout + done.stderr).decode("utf-8", "replace"))
            check("ended by SIG%s" % name, done.returncode == 2 and not done.stdout and done.stderr == b"watchbill_project.py: interrupted\n" and branches(bare) == ["main"], done)
            check("and nothing is left behind by SIG%s" % name, standing(work) == before and os.listdir(aside) == [], (sorted(os.listdir(os.path.join(work, ".git"))), os.listdir(aside)))
        os.unlink(os.path.join(tools, "git"))
        # a signal once the branch is there: before write is back, before the result is printed, and right after that
        for when, patch in (("as write ends", "ends('_sent')"), ("before the result is printed", "ends('write')"), ("after it", "last.append(1)")):
            work, bare = repository("ended " + when)
            done = subprocess.run([sys.executable, "-I", "-c", ENDS, SCRIPT, patch, "write", "--specs", work, "--not-public"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            told = (done.stdout + done.stderr).decode("utf-8", "replace")
            said.append(told)
            branch = (branches(bare)[1:] or ["none"])[0]
            if when == "after it":
                check("a signal " + when, done.returncode == -signal.SIGTERM and not done.stderr and json.loads(done.stdout or b"{}").get("branch") == branch, done)
            else:
                check("a signal " + when, done.returncode == 2 and not done.stdout and told == "watchbill_project.py: interrupted: the branch %s is on origin already, "
                      "and its request may still have to be opened\n" % branch, done)

        # no key anywhere but in the commits
        on[0] = False
        with open(traced, encoding="utf-8", errors="replace") as fh:
            trace = fh.read()
        keys = set()
        for folder in sorted(os.listdir(tmp)):
            for name in os.listdir(os.path.join(tmp, folder)) if os.path.isdir(os.path.join(tmp, folder)) else ():
                at = os.path.join(tmp, folder, name)
                if os.path.isdir(os.path.join(at, "objects")) or os.path.isdir(os.path.join(at, ".git", "objects")):
                    held_ = subprocess.run(["git", "-C", at, "cat-file", "--batch-all-objects", "--batch"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
                    keys |= {x.decode() for x in re.findall(rb"^key: (wbp_\S+)", held_, re.MULTILINE)}
        for name, text in (("what it says", "\n".join(said)), ("the programs it starts", "\n".join(map(str, started))), ("those that git starts", trace)):
            check("no key in " + name, len(keys) > 20 and not [k for k in keys if k in text] and not re.search(r"wb[pk]_\w{4}", text), name)
        check("and both lists are whole", started_with("gh", "pr", "create") and "commit-tree" in trace and "pre-receive" in trace and len(said) > 40, len(said))
    finally:
        on[0] = False
        tempfile.tempdir, m._record, m._probe = temp, recorded, probe
        m.store.save_servers([])
        os.environ.clear()
        os.environ.update(held)


if __name__ == "__main__":
    with m._lab() as ground:
        checks(ground)
    sys.exit(m._told(ground))
