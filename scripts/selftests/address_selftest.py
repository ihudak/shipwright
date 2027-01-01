#!/usr/bin/env python3
"""The self-test of plugins/workflows-core/scripts/address.py, which address.py --selftest runs.

  address_selftest.py [--only <case>[,<case>...]] [--no-mutants]

Each case_ function makes a specs tree of its own and asks the script about it, in this process save where the command line is
what is tested. MUTANTS then breaks the script's text one line at a time, runs the case each names, and fails where that case
still passes: a check that cannot fail tests nothing. It lives outside the plugin, so that it is not shipped.
"""
import contextlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import types

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CORE = os.path.join(ROOT, "plugins", "workflows-core")
SCRIPT = os.path.join(CORE, "scripts", "address.py")
SAID, FAILED, SKIPPED = [0], [], []
GIT = ["git", "-c", "maintenance.auto=false", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
AS_ROOT = hasattr(os, "geteuid") and os.geteuid() == 0


def load(text=None):
    """address.py as a module, or <text> in its place, a mutant's."""
    if text is None:
        with open(SCRIPT, encoding="utf-8") as fh:
            text = fh.read()
    m = types.ModuleType("address_under_test")
    m.__file__ = SCRIPT
    exec(compile(text, SCRIPT, "exec"), m.__dict__)
    return m


def check(ok, what, seen=None):
    SAID[0] += 1
    if not ok:
        FAILED.append("%s%s" % (what, "" if seen is None else ": %r" % (seen,)))


def same(got, want, what):
    check(got == want, what, {"got": got, "want": want})


class Tree:
    """A specs repository in a folder whose name holds a blank."""

    def __init__(self, m, tmp, name="my specs", git=True):
        self.m, self.specs = m, os.path.join(tmp, name)
        os.makedirs(self.specs)
        if git:
            self.git("init", "-q", "-b", "main")

    def git(self, *words):
        r = subprocess.run(GIT + ["-C", self.specs, *words], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        assert r.returncode == 0, r.stderr.decode()
        return r.stdout.decode().strip()

    def at(self, rel=""):
        return os.path.join(self.specs, "specifications", rel) if rel else os.path.join(self.specs, "specifications")

    def doc(self, rel, kind=None, key=None, more="", raw=None):
        path = self.at(rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(raw if raw is not None else ("---\n%s%s%s---\n# x\n" % ("kind: %s\n" % kind if kind else "", "key: %s\n" % key if key else "", more)).encode())
        return os.path.dirname(path)

    def commit(self, message="x"):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def ask(self, arg, *flags, mode="resolve", command="/design", specs=None):
        call = self.m.call_of([mode, "--specs", self.specs if specs is None else specs, "--command", command, "--arg=" + arg, *flags])
        return self.m.answer(call)

    def children(self, under, *flags):
        return self.m.children(self.m.call_of(["children", "--specs", self.specs, "--under=" + under, *flags]))


@contextlib.contextmanager
def closed(path, mode=0):
    """<path> with its mode bits taken away for a while."""
    was = stat.S_IMODE(os.stat(path).st_mode)
    os.chmod(path, mode)
    try:
        yield
    finally:
        os.chmod(path, was)


def ordinary(m, tmp):
    t = Tree(m, tmp)
    t.doc("PRD-ACME-1-shop/prd.md", "prd", "ACME-1")
    t.doc("PRD-ACME-1-shop/EPIC-ACME-1-01-cart/epic.md", "epic", "ACME-1-01")
    t.doc("PRD-ACME-10-other/prd.md", "prd", "ACME-10")
    t.doc("BRD-ACME-90-billing/brd/brd-inventory.md", "brd", "ACME-90")
    t.doc("BRD-ACME-90-billing/coverage-ledger.md", "coverage-ledger", "ACME-90")
    t.doc("BRD-ACME-90-billing/PRD-ACME-90-01-invoicing/brd-link.md", "brd", "ACME-90-01", "parent: ACME-90\n")
    t.doc("BRD-ACME-90-billing/PRD-ACME-90-01-invoicing/EPIC-ACME-90-01-01-mail/epic.md", "epic", "ACME-90-01-01")
    return t


def case_found(m, tmp):
    t = ordinary(m, tmp)
    got = t.ask("ACME-1")
    same(got, {"status": "found", "stop": None, "print": [], "form": "key", "key": "ACME-1", "prefix": "none", "token": "ACME-1", "again": None,
               "path": t.at("PRD-ACME-1-shop"), "kind": "prd", "legacy": False, "level": "prd", "parent": None, "address": "ACME-1"}, "found: the whole answer")
    got = t.ask("ACME-1-01")
    same((got["path"], got["level"], got["parent"]), (t.at("PRD-ACME-1-shop/EPIC-ACME-1-01-cart"), "epic", {
        "path": t.at("PRD-ACME-1-shop"), "kind": "prd", "key": "ACME-1", "level": "prd"}), "found: an Epic below its PRD folder, which it names")
    got = t.ask("ACME-90-01")
    same((got["kind"], got["level"], got["parent"]["key"], got["parent"]["level"]), ("brd", "prd", "ACME-90", "container"),
         "found: a slice's document says brd, and its place is a PRD folder's")
    same([t.ask(k)["level"] for k in ("ACME-90", "ACME-90-01-01")], ["container", "epic"], "found: a root is a container, an Epic three levels down is one")
    same([t.ask("ACME-90-01", "--kind=" + k)["status"] for k in ("brd", "prd")], ["found", "absent"], "found: a kind given narrows the search")
    same((t.ask("ACME-1", specs=t.specs + "/")["path"], t.ask("ACME-1", specs=t.specs + "/")["status"]), (t.at("PRD-ACME-1-shop"), "found"), "found: SPECS_PATH with a slash behind it")
    t.doc("PRD-ACME-2-x/prd.md", raw=b"\xef\xbb\xbf---\r\ntracker:\r\n  key: PROJ-1\r\nkind: 'prd'  # the kind\r\nkey: ACME-9\r\nkey: \"ACME-2\" # its key\r\n---\r\n")
    same(t.ask("ACME-2")["path"], t.at("PRD-ACME-2-x"), "found: quotes, a comment, a mark, CRLF, a nested key: and a field written twice")


def case_absent(m, tmp):
    t = ordinary(m, tmp)
    for key in ("ACME-99", "ACME-9", "ACME-1-02", "ACME-90-02"):
        got = t.ask(key)
        same((got["status"], got["stop"], got["key"]), ("absent", None, key), "absent: %s" % key)
    t.doc("PRD-ACME-20-x/EPIC-ACME-20-01-y/epic.md", "epic", "ACME-20-01")
    same(t.ask("ACME-20")["status"], "absent", "absent: a child alone is never taken for its parent")
    t.doc("design/PRD-ACME-30-x/prd.md", "prd", "ACME-30")
    t.doc("bundle-copy/PRD-ACME-31-x/prd.md", "prd", "ACME-31")
    t.doc(".hidden/PRD-ACME-32-x/prd.md", "prd", "ACME-32")
    t.doc("a/b/c/PRD-ACME-33-x/prd.md", "prd", "ACME-33")
    same([t.ask("ACME-%d" % n)["status"] for n in (30, 31, 32, 33)], ["absent"] * 4, "absent: nothing under a reserved, a package's or a hidden folder, nor four levels down")
    fresh = Tree(m, tmp, "fresh")
    same((fresh.ask("ACME-1")["status"], fresh.ask("ACME-1")["stop"]), ("absent", None), "absent: a specs repository nothing was written into yet")


def case_legacy(m, tmp):
    t = ordinary(m, tmp)
    t.doc("ACME-40-ledger/prd.md", "prd", "ACME-40")
    t.doc("ACME-41_ideas/idea.md")
    t.doc("ACME-41_ideas/attachments/a.md")
    t.doc("ACME-42-brd/coverage-ledger.md", "coverage-ledger", "ACME-42")
    t.doc("ACME-42-brd/ACME-42-01-slice/brd-link.md", more="parent: ACME-42\n")
    t.doc("EPIC-008-01-orders/epic.md", "epic", "EPIC-008-01")
    got = t.ask("ACME-40")
    same((got["legacy"], got["level"], got["print"]), (True, "prd", ["%s bears no kind prefix: the layout from before the prefixes, deprecated and still read." % t.at("ACME-40-ledger")]),
         "legacy: found, placed by what it holds, and said once")
    got = t.ask("ACME-41")
    same((got["status"], got["key"], got["kind"], got["level"], got["carries"]), ("found", "ACME-41", "", None, ["idea.md", "attachments/"]),
         "legacy: a folder no document places is found by its name, and says what it holds")
    same([t.ask(k)["level"] for k in ("ACME-42", "ACME-42-01", "EPIC-008-01")], ["container", "prd", "epic"], "legacy: a container, a slice and an Epic by positive evidence")
    t.doc("a/b/ACME-44_deep/prd.md", "prd", "ACME-44")
    got = t.ask("ACME-44_deep")
    same((t.ask("ACME-44")["status"], got["status"], got["path"], got["legacy"]), ("absent", "found", t.at("a/b/ACME-44_deep"), True), "legacy: a whole name finds its folder where the key alone does not")
    t.doc("PRD-ACME-40-new/prd.md", "prd", "ACME-40")
    got = t.ask("ACME-40")
    same((got["path"], got["legacy"]), (t.at("PRD-ACME-40-new"), False), "legacy: tried only where no prefixed folder has the key")
    got = t.ask("ACME-40-ledger")
    same((got["status"], got["matches"]), ("ambiguous", [t.at("ACME-40-ledger"), t.at("PRD-ACME-40-new")]), "legacy: named by its whole name, it is never another folder of its key")
    t.doc("ACME-43-01-child/idea.md")
    got = t.ask("ACME-43")
    same((got["status"], got["matches"]), ("ambiguous", [t.at("ACME-43-01-child")]), "legacy: a name that may be a longer key's is not taken")
    check("holds no document that asserts a key, and its name reads as ACME-43's and as a longer key's" in got["stop"] and "@" not in got["stop"], "legacy: that stop asks for a carrier", got["stop"])
    same(t.ask("ACME-43-01")["path"], t.at("ACME-43-01-child"), "legacy: the longer key finds it")
    t.doc("PRD-ACME-1-shop/ACME-43-real/idea.md")
    same(t.ask("ACME-43")["path"], t.at("PRD-ACME-1-shop/ACME-43-real"), "legacy: one level inside, where the top level kept none free of doubt")


def case_two(m, tmp):
    t = ordinary(m, tmp)
    a, b = t.doc("PRD-ACME-55-refunds/prd.md", "prd", "ACME-55"), t.doc("PRD-ACME-55-returns/prd.md", "prd", "ACME-55")
    got = t.ask("ACME-55")
    same((got["status"], got["matches"], got["stop"]), ("ambiguous", [a, b],
         "ADDRESS_AMBIGUOUS: %s, %s each assert the key ACME-55, and a key is one folder's, so this run stops rather than pick one. Correct the key: of the one "
         "that is not ACME-55's — or give this run the path of the one you mean in the key's place, '@\"%s\"' or '@\"%s\"' — then re-run." % (a, b, a, b)), "two: every match, and the way through")
    got = t.ask("@" + b)
    same((got["status"], got["path"], got["key"], got["address"]), ("found", b, "ACME-55", '@"%s"' % b), "two: the path is that way, and a printed command keeps it")
    x, y = t.doc("one/PRD-ACME-56-twin/prd.md", "prd", "ACME-56"), t.doc("two/PRD-ACME-56-twin/prd.md", "prd", "ACME-57")
    got = t.ask("PRD-ACME-56-twin")
    same((got["status"], got["matches"], "each bear the name PRD-ACME-56-twin" in got["stop"]), ("ambiguous", [x, y], True), "two: folders of one whole name")
    same(t.ask("ACME-57")["status"], "absent", "two: a key a folder's name does not hold is not that folder's")


def case_tokens(m, tmp):
    t = ordinary(m, tmp)
    got = t.ask("PRD-ACME-1-shop")
    same((got["key"], got["prefix"], got["print"]), ("ACME-1", "PRD", ["Read 'PRD-ACME-1-shop' as the key ACME-1 — the name of its folder, PRD-ACME-1-shop."]), "tokens: a whole name")
    got = t.ask("EPIC-ACME-90-01-01", mode="read-key")
    same((got["status"], got["key"], got["prefix"], got["print"], got["stop"]), ("key", "ACME-90-01-01", "EPIC",
         ["Read 'EPIC-ACME-90-01-01' as the key ACME-90-01-01 — EPIC- is a folder kind prefix, not part of a key."], None), "tokens: a key behind its prefix, read alone")
    # a colon behind it, as where a sentence opens with the key; two, and one behind what is no key, stay as they are
    off = "Read '%s:' as '%s' — the colon behind it is no part of a key."
    for mode in ("read-key", "resolve"):
        got = t.ask("ACME-1:", mode=mode)
        same((got["key"], got["print"], got["stop"]), ("ACME-1", [off % (("ACME-1",) * 2)], None), "tokens: a key and a colon, %s" % mode)
    got = t.ask("PRD-ACME-1-shop:")
    same((got["status"], got["key"], got["print"]), ("found", "ACME-1", [off % (("PRD-ACME-1-shop",) * 2),
         "Read 'PRD-ACME-1-shop' as the key ACME-1 — the name of its folder, PRD-ACME-1-shop."]), "tokens: a whole name and a colon")
    for token in ("ACME-1::", "nothing-here:", ":", "fix:"):
        same((t.ask(token)["status"], t.ask(token)["print"], t.ask(token, specs="")["status"]), ("invalid", [], "needs-tree"), "tokens: %r is no address" % token)
    same((t.ask("ACME-1:", specs="")["status"], t.ask("ACME-1:", specs="")["key"]), ("needs-tree", "ACME-1"), "tokens: a key and a colon, no tree to look in")
    t.doc("EPIC-ACME-8-x/epic.md", "epic", "EPIC-008")
    same(t.ask("EPIC-008", mode="read-key")["key"], "EPIC-008", "tokens: a key that opens as a prefix does stays a key")
    t.doc("PRD-ACME-1-2024/prd.md", "prd", "ACME-1")
    same(t.ask("PRD-ACME-1-2024", mode="read-key")["key"], "ACME-1", "tokens: a slug of digits is read as its folder, never as a key")
    for token in ("acme-1", "ACME", "it's", "$(touch PWN)", "-x", "--kind=brd", "a b", "", "PRD-", "nothing-here", "ACME-1\n"):
        got = t.ask(token)
        same((got["status"], got["stop"], got["key"]), ("invalid", None, None), "tokens: %r is no address" % token)
    same(t.ask("a\u202eb\x07")["token"], "a\\u202eb\\u0007", "tokens: a control character is shown with escapes")
    t.doc("ACME-41_ideas/prd.md", "prd", "ACME-41")
    same(t.ask("ACME-41_ideas")["key"], "ACME-41", "tokens: an old folder's whole name, an underscore behind its key")
    odd = t.doc("PRD-ACME-9-odd/prd.md", "prd", "ACME-3")
    got = t.ask("PRD-ACME-9-odd")
    same((got["status"], got["stop"]), ("key-disagrees", "ADDRESS_KEY_DISAGREES: %s asserts the key ACME-3, and its name does not begin with it, so this run cannot tell which of the two "
                                        "is right and stops. Correct the key: in the folder's document, or rename the folder, then re-run." % odd), "tokens: a name that disagrees with its key")
    for specs, says in (("", []), (os.path.join(tmp, "none"), ["SPECS_PATH is %s, which is no directory, so no folder can be looked up in it." % os.path.join(tmp, "none")])):
        got = [t.ask(a, specs=specs) for a in ("ACME-1", "some-idea", "PRD-ACME-1")]
        same([(g["status"], g["key"], g["print"]) for g in got], [("needs-tree", "ACME-1", says), ("needs-tree", None, says), (
            "needs-tree", "ACME-1", says + ["Read 'PRD-ACME-1' as the key ACME-1 — PRD- is a folder kind prefix, not part of a key."])], "tokens: no tree to look in is no absence")


def case_again(m, tmp):
    t = ordinary(m, tmp)
    t.git("commit", "-q", "--allow-empty", "-m", "first")
    t.git("switch", "-q", "-c", "prd/ACME-1-shop")
    t.commit()
    def shell(line):  # the call as a run's shell takes its words apart, made in this process
        words = subprocess.run(["bash", "-c", "printf '%s\\0' " + line], stdout=subprocess.PIPE, env=dict(os.environ, SPECS_PATH=t.specs)).stdout.decode().split("\0")[:-1]
        check(words[:2] == ["python3", SCRIPT], "again: the script, by its path", words[:2])
        return m.answer(m.call_of(words[2:]))
    whole, path, plain, file = t.ask("PRD-ACME-1-shop"), t.ask("@" + t.at("PRD-ACME-1-shop")), t.ask("ACME-1"), t.ask("@" + t.at("PRD-ACME-1-shop/prd.md"))
    same(plain["again"], None, "again: a bare key names no folder, so it needs none")
    same((shell(whole["again"])["path"], shell(whole["again"])["print"]), (t.at("PRD-ACME-1-shop"), []), "again: the folder is still there, and nothing is said twice")
    t.git("switch", "-q", "main")
    want = "ADDRESS_FOLDER_GONE: '%s' named a folder when this run read it, on the branch prd/ACME-1-shop, and this checkout now stands on the branch main, where that folder is not. " \
           "Nothing was created. Merge the branch it was read on, then re-run; do not create the folder a second time."
    for first, typed in ((whole, "PRD-ACME-1-shop"), (path, "@" + t.at("PRD-ACME-1-shop"))):
        got = shell(first["again"])
        same((got["status"], got["stop"]), ("absent", want % typed), "again: the folder went with the branch, whatever the command")
    t.doc("PRD-ACME-1-shop/idea.md", "prd", "ACME-1")
    got = shell(file["again"])
    same((got["status"], got["path"], got["address"], got["again"]), ("found", t.at("PRD-ACME-1-shop"), '@"%s"' % t.at("PRD-ACME-1-shop/prd.md"), None), "again: a file that went with the branch, its folder still there")
    shutil.rmtree(t.at("PRD-ACME-1-shop"))
    t.git("switch", "-q", "--detach", "prd/ACME-1-shop")
    first = t.ask("PRD-ACME-1-shop")
    t.git("switch", "-q", "--detach", "main")
    check("on a detached HEAD, and HEAD, detached now, where" in shell(first["again"])["stop"], "again: a detached HEAD on either side", shell(first["again"])["stop"])
    for command, token, stop in (("/idea", "EPIC-ACME-7", "PRD"), ("/create-prd", "BRD-ACME-7", "PRD"), ("/brd-intake", "PRD-ACME-7", "BRD"), ("/idea", "PRD-ACME-7", None), ("/brd-intake", "BRD-ACME-7", None), ("/brd-build", "PRD-ACME-7", "BRD"), ("/brd-build", "BRD-ACME-7", None),
                                 ("/design", "BRD-ACME-7", None)):
        again = t.ask(token, command=command, mode="read-key")["again"]
        same(again is None, stop is None, "again: %s keeps the prefix of %s where it matters" % (command, token))
        for got in (t.ask(token, command=command), shell(again) if again else {}):
            want = stop and "'%s' names a %s- folder, and this command creates a %s- folder — re-run it with the bare key ACME-7." % (token, token.split("-")[0], stop)
            same(got.get("stop"), want, "again: %s creates a folder only behind its own prefix (%s)" % (command, token))
    bare = Tree(m, tmp, "no git", git=False)
    bare.doc("PRD-ACME-1-shop/prd.md", "prd", "ACME-1")
    same((bare.ask("PRD-ACME-1-shop")["status"], bare.ask("PRD-ACME-1-shop")["again"]), ("found", None), "again: none where no start can move the checkout")


def case_misrooted(m, tmp):
    t = ordinary(m, tmp)
    for arg in ("ACME-1", "@" + t.at("PRD-ACME-1-shop"), "PRD-ACME-1-shop"):
        got = t.ask(arg, specs=t.at())
        check(got["status"] == got.get("specs_git") == "misrooted" and got["stop"].startswith("SPECS_PATH_INSIDE_TREE: SPECS_PATH is %s, which is itself a specifications/ directory" % t.at())
              and "Set SPECS_PATH to %s where it is set" % t.specs in got["stop"], "misrooted: %s" % arg, got)
    same([t.ask(w, mode="read-key", command="/fix", specs=t.at())["status"] for w in ("the", "ACME-1")], ["invalid", "key"], "misrooted: read-key stops no run whose first word is no address")
    loose = os.path.join(t.specs, "PRD-ACME-60-loose")
    os.makedirs(loose)
    with open(os.path.join(loose, "prd.md"), "w") as fh:
        fh.write("---\nkind: prd\nkey: ACME-60\n---\n")
    check("holds the specs folder(s) PRD-ACME-60-loose outside" in (t.ask("ACME-60")["stop"] or ""), "misrooted: a folder beside specifications/ is never said to be absent")
    os.makedirs(t.at("specifications/PRD-ACME-61-x\u202ey\nz"))
    os.rename(loose, loose + "\u202e\nz")
    for specs in (t.at(), t.specs):
        stop = t.ask("ACME-1", specs=specs)["stop"]
        check(stop.startswith("SPECS_PATH_INSIDE_TREE") and "\u202e" not in stop and "\nz" not in stop and "\\u202e" in stop, "misrooted: a name is shown with escapes", stop)


CLASS = "is named outside workflows-core:addressing §2's class of a folder's name (letters, digits and combining marks of any script and . _ @ + -, first a letter, a digit or _, no ..), so this run reads nothing under it and stops. " \
        "Rename that folder into the class, or move it out of %s, then re-run."


def case_refused(m, tmp):
    t = ordinary(m, tmp)
    for n, name in enumerate(("a b", "it's", "x$(id)", "x\u202ey", "a\nb", ".." + "x", b"x\xffy"), 1):
        full = os.path.join(os.fsencode(t.at()), b"PRD-NAME-%d-" % n + os.fsencode(name))
        try:
            os.makedirs(full)
        except OSError:
            SKIPPED.append("refused: this file system takes no name such as %r" % (name,))
            continue
        with open(os.path.join(full, b"prd.md"), "w") as fh:
            fh.write("---\nkind: prd\nkey: NAME-%d\n---\n" % n)
        place = sorted(e for e in os.listdir(os.fsencode(t.at())) if os.path.isdir(os.path.join(os.fsencode(t.at()), e))).index(os.path.basename(full)) + 1
        want = "ADDRESS_FOLDER_NAME: %s — entry %d of the checkout's listing of specifications's folders, at depth 2 below SPECS_PATH (%s) — " + CLASS % "specifications"
        for arg, subject in (("NAME-%d" % n, "A folder the search for NAME-%d matched" % n), ("@" + os.fsdecode(full), "The folder the address names")):
            got = t.ask(arg)
            same((got["status"], got["stop"]), ("misnamed", want % (subject, place, t.specs)), "refused: %r, by its place and never by its name" % (name,))
            check(os.fsdecode(name if isinstance(name, bytes) else name.encode()) not in json.dumps({k: v for k, v in got.items() if k != "token"}, ensure_ascii=False), "refused: %r is printed nowhere" % (name,), got)
    t.doc("PRD-ACME-1-shop/a b/EPIC-ACME-1-05-x/epic.md", "epic", "ACME-1-05")
    check("A folder above one the search for ACME-1-05 matched — entry 2 of the checkout's listing of specifications/PRD-ACME-1-shop's folders, at depth 3" in t.ask("ACME-1-05")["stop"], "refused: the first on the way that is outside", t.ask("ACME-1-05"))
    away = os.path.join(tmp, "away")
    os.makedirs(away)
    with open(os.path.join(away, "prd.md"), "w") as fh:
        fh.write("---\nkind: prd\nkey: LINK-1\n---\n")
    os.symlink(away, t.at("PRD-LINK-1-x"))
    way = "ADDRESS_FOLDER_NAME: %s is reached through a symbolic link: %s, below SPECS_PATH (%s), is one."
    for arg, subject in (("LINK-1", "A folder the search for LINK-1 matched"), ("PRD-LINK-1-x", "The folder whose whole name was typed"), ("@" + t.at("PRD-LINK-1-x"), "The folder the address names")):
        got = t.ask(arg)
        check(got["status"] == "misnamed" and got["stop"].startswith(way % (subject, "specifications/PRD-LINK-1-x", t.specs)), "refused: a link in the folder's place, by %s" % arg, got)
    same(t.ask("LINK-1-01")["status"], "absent", "refused: a link of a shorter key is another folder's")
    os.makedirs(t.at("PRD-LINK-2-x"))
    os.symlink(os.path.join(away, "prd.md"), t.at("PRD-LINK-2-x/prd.md"))
    os.makedirs(t.at("BRD-LINK-3-x"))
    os.symlink(away, t.at("BRD-LINK-3-x/brd"))
    for key, link in (("LINK-2", "PRD-LINK-2-x/prd.md"), ("LINK-3", "BRD-LINK-3-x/brd")):
        got = t.ask(key)
        check(got["status"] == "misnamed" and got["stop"].startswith(way % ("The document of a folder the search for %s matched" % key, "specifications/" + link, t.specs)), "refused: a link where the document that asserts %s would stand" % key, got)
    if AS_ROOT:
        return SKIPPED.append("refused: a folder that cannot be read, since root reads every one")
    t.doc("PRD-SHUT-1-x/prd.md", "prd", "SHUT-1")
    t.doc("PRD-SHUT-2-x/prd.md", "prd", "SHUT-2")
    unread = "could not be read, so this run cannot tell what it holds and stops before reading anything under it. Make it readable, or move it out of %s, then re-run."
    for shut, args in (("PRD-SHUT-1-x", ("SHUT-1", "@" + t.at("PRD-SHUT-1-x"))), ("PRD-SHUT-2-x/prd.md", ("SHUT-2", "@" + t.at("PRD-SHUT-2-x"), "PRD-SHUT-2-x"))):
        with closed(t.at(shut)):
            for arg in args:
                got = t.ask(arg)
                check(got["status"] == "misnamed" and unread % "specifications" in got["stop"], "refused: %s cannot be read, and is not absent" % arg, got)
    with closed(t.at("PRD-SHUT-1-x")):
        got = t.ask("ACME-99")
        check(got["status"] == "misnamed" and "A folder the search for ACME-99 had to look inside" in got["stop"], "refused: a folder that may hide the key is never an absence", got)
        same(t.ask("ACME-1")["status"], "found", "refused: a key found elsewhere is found all the same")
        same(t.ask("@" + t.at("PRD-SHUT-1-x/EPIC-1-x"))["status"], "misnamed", "refused: nor is a path below it")
    for path in (t.at(), t.specs):
        with closed(path):
            same(t.ask("ACME-1")["status"], "misnamed", "refused: a tree that cannot be looked into (%s) is never empty" % os.path.basename(path))
    os.makedirs(os.path.join(tmp, "shut", "specs"))
    with closed(os.path.join(tmp, "shut")):
        got = [t.ask(*w, specs=os.path.join(tmp, "shut", "specs")) for w in (("ACME-1",), ("@" + t.at("PRD-ACME-1-shop"),))]
        same([(g["status"], g["stop"]) for g in got], [("misnamed", "ADDRESS_FOLDER_NAME: The tree the address is looked up in could not be read, so this run cannot tell what it holds and stops before reading anything under it. "
                                                        "Make it readable, then re-run.")] * 2, "refused: a SPECS_PATH nobody may look at is not one that is no directory")
    os.symlink(tmp, os.path.join(t.doc("PRD-ACME-1-shop/holder/x.md"), "PRD-SHUT-4-z"))
    os.makedirs(t.at("a/b/SHUT-5-foo"))
    with closed(t.at("PRD-ACME-1-shop/holder"), 0o400), closed(t.at("a/b/SHUT-5-foo")):
        same([t.ask(k)["status"] for k in ("SHUT-4", "SHUT-5")], ["misnamed", "absent"], "refused: a link nothing may look at; and a folder too deep for a key to find it by its name alone")
    odd = Tree(m, tmp, "a\nb")
    odd.doc("PRD-ACME-1-x/prd.md", "prd", "ACME-1")
    got = odd.ask("ACME-1")
    check(got["status"] == "misnamed" and "its path holds a line feed" in got["stop"] and "\n" not in json.dumps(got, ensure_ascii=False).replace("\\n", ""), "refused: a SPECS_PATH no line can hold", got)
    os.symlink(t.at(), os.path.join(tmp, "elsewhere"))
    hop = os.path.join(tmp, "linked specs")
    os.makedirs(hop)
    os.symlink(t.at(), os.path.join(hop, "specifications"))
    check("The tree the search for ACME-1 reads is reached through a symbolic link: specifications" in t.ask("ACME-1", specs=hop)["stop"], "refused: specifications/ itself a link")


def case_path(m, tmp):
    t = ordinary(m, tmp)
    epic = t.at("PRD-ACME-1-shop/EPIC-ACME-1-01-cart")
    for arg, directory in (("@" + epic, True), ("@" + epic + "/", True), ("@" + epic + "/epic.md", False), ("@" + epic + "/../EPIC-ACME-1-01-cart", True)):
        got = t.ask(arg)
        same((got["path"], got["key"], got["level"], got["form"], got["directory"], got["tree"], got["address"]), (epic, "ACME-1-01", "epic", "path", directory, True, '@"%s"' % arg[1:]), "path: %s" % arg)
    here = os.getcwd()
    try:
        os.chdir(t.at())
        got = t.ask("@PRD-ACME-1-shop")
        same((got["path"], got["address"]), (t.at("PRD-ACME-1-shop"), "@PRD-ACME-1-shop"), "path: relative to the working folder, and printed as typed")
        same(t.ask("@.")["level"], None, "path: specifications/ itself is no unit")
    finally:
        os.chdir(here)
    same((t.ask("@" + t.at("none"))["status"], t.ask("@" + t.at("none"))["stop"]), ("absent", None), "path: nothing there")
    got = t.ask("@" + epic, "--kind=prd")
    same((got["status"], got["stop"]), ("kind-mismatch", "ADDRESS_KIND: %s asserts kind: epic, and this run takes a folder of kind: prd, so it stops." % epic), "path: a kind that is not the folder's")
    bare = t.doc("PRD-ACME-70-bare/notes.md")
    got = t.ask("@" + bare)
    same((got["status"], got["key"], got["kind"], got["level"], got["carries"]), ("found", "", "", None, ["notes.md"]), "path: a folder whose documents assert no key")
    got = t.ask("@" + t.doc("PRD-ACME-1-shop/design/flow/index.md", "prd", "ACME-1"))
    same((got["key"], got["level"]), ("ACME-1", None), "path: a frame set carries its PRD's key and is no PRD folder")
    out = Tree(m, tmp, "outside", git=False)
    unit = out.doc("PRD-OUT-1-x/EPIC-OUT-1-01-y/epic.md", "epic", "OUT-1-01")
    out.doc("PRD-OUT-1-x/prd.md", "prd", "OUT-1")
    got = t.ask("@" + unit)
    same((got["path"], got["tree"], got["again"], got["level"], got["parent"]["key"]), (unit, False, None, "epic", "OUT-1"), "path: outside SPECS_PATH")
    same(t.ask("@" + unit, specs="")["path"], unit, "path: with no SPECS_PATH")
    own = os.path.join(tmp, "own")
    os.symlink(t.specs, own)
    os.symlink(epic, os.path.join(tmp, "cart"))
    got = t.ask("@" + os.path.join(tmp, "cart"))
    same((got["path"], got["tree"], got["parent"]["key"]), (epic, True, "ACME-1"), "path: a link of one's own from outside, to a folder of the tree")
    got = t.ask("@" + t.at("PRD-ACME-1-shop/design/flow"))["parent"]
    same((got["path"], got["key"], got["level"]), (t.at("PRD-ACME-1-shop"), "ACME-1", "prd"), "path: the unit a frame set belongs to")
    try:
        os.chdir(tmp)
        same(t.ask("ACME-1", specs="my specs")["path"], t.at("PRD-ACME-1-shop"), "path: absolute, whatever SPECS_PATH is")
        os.makedirs(os.path.join(tmp, "x", "y"))
        os.makedirs(os.path.join(tmp, "z"))
        os.symlink(os.path.join(tmp, "x", "y"), os.path.join(tmp, "z", "link"))
        os.symlink(t.specs, os.path.join(tmp, "x", "specs"))
        for specs in ("z/link/../specs", os.path.join(tmp, "z/link/../specs")):  # what .. leaves behind a link is no text's to say
            got = [t.ask(a, specs=specs) for a in ("ACME-1", "@" + t.at("PRD-ACME-1-shop"))]
            same([g["path"] for g in got], [os.path.join(tmp, "z/link/../specs/specifications/PRD-ACME-1-shop")] * 2, "path: by SPECS_PATH as it is set, .. behind a link in it (%s)" % specs[:1])
            same(t.ask("@" + t.doc("PRD-ACME-71-a b/prd.md", "prd", "ACME-71"), specs=specs)["status"], "misnamed", "path: and a name is held to the class there too")
        shutil.rmtree(t.at("PRD-ACME-71-a b"))
    finally:
        os.chdir(here)
    if not AS_ROOT:
        with closed(t.at("PRD-ACME-1-shop/prd.md")):
            got = t.ask("ACME-1-01")
            same((got["status"], got["parent"].get("unread")), ("found", True), "path: an Epic whose PRD cannot be read is found, and says so")
    same((t.ask("@" + epic, specs=own)["path"], t.ask("@" + own + epic[len(t.specs):])["path"]), (own + epic[len(t.specs):], epic), "path: spelled below SPECS_PATH as it is set, whatever route was typed")
    was = m.same
    m.same = lambda a, b: a.lower() == b.lower()  # a file system that takes two cases for one
    try:
        same(m.below(t.specs, t.specs.upper() + "/specifications/prd-acme-1-SHOP"), "specifications/PRD-ACME-1-shop", "path: another case is spelled as the tree holds it")
    finally:
        m.same = was


def case_lost(m, tmp):
    t = ordinary(m, tmp)
    said = lambda key: [(rel and rel.split("/", 1)[1], own, fits) for rel, _, own, fits in m.lost(t.specs, key)]
    hand = lambda rel: t.doc(rel, raw=b"# by hand\n")
    same([said(k) for k in ("ACME-1", "ACME-1-01", "ACME-90-01", "ACME-99", "ACME-9")], [[]] * 5, "lost: a folder a key finds is not lost, and a longer key's is not this one's")
    hand("PRD-ACME-20-x/prd.md")
    hand("PRD-ACME-21/idea.md")
    t.doc("PRD-ACME-22/prd.md", "prd", "ACME-22")
    t.doc("PRD-ACME-23-copy/prd.md", "prd", "ACME-230")
    t.doc("a/PRD-shop/prd.md", "prd", "ACME-24")
    t.doc("PRD-ACME-25-x/EPIC-ACME-25-01-y/epic.md", "epic", "ACME-25-01")
    t.doc("PRD-ACME-26-x/ard.md", "ard", "ACME-26")
    t.doc("ACME-27-x/prd.md", "prd", "ACME-270")
    t.doc("a/b/ACME-28-x/prd.md", "prd", "ACME-28")
    hand("a/b/ACME-29-x/prd.md")
    same([said("ACME-%d" % n) for n in range(20, 30)], [
        [("PRD-ACME-20-x", None, True)], [("PRD-ACME-21", None, False)], [("PRD-ACME-22", "ACME-22", False)], [("PRD-ACME-23-copy", "ACME-230", True)],
        [("a/PRD-shop", "ACME-24", False)], [("PRD-ACME-25-x", None, True)], [("PRD-ACME-26-x", None, True)], [("ACME-27-x", "ACME-270", False)],
        [("a/b/ACME-28-x", "ACME-28", False)], [("a/b/ACME-29-x", None, False)]],
        "lost: no key in it, a name that ends at the key, a copy with another key, a key under another name, an Epic's folder alone in it, a document of another kind, and the old layout with another key or too deep")
    same([t.ask("ACME-%d" % n)["status"] for n in range(20, 30)], ["absent"] * 10, "lost: and no key finds one of them")
    same(said("ACME-230"), [("PRD-ACME-23-copy", "ACME-230", False)], "lost: the copy, by the key it asserts")
    for n, (name, fits) in enumerate((("FEATURE-ACME-%d-x", True), ("prd-acme-%d-x", False), ("PRD-ACME-%d_shop", False), ("PRD-ACME-%d.old", False), ("PRD-ACME-%d-2nd", True)), 30):
        hand(name % n + "/prd.md")
        same(said("ACME-%d" % n), [(name % n, None, fits)], "lost: the key written another way, %s" % name)
    t.doc("PRD-ACME-35-2024/prd.md", "prd", "ACME-35")
    same(said("ACME-35-2024"), [], "lost: a slug of digits behind the folder's own key is no key of another")
    for name in ("PRD-ACME-36-01-x", "PRD-ACME-360-x", "PRD-MY_ACME-36-x"):
        hand(name + "/prd.md")
    same([said("ACME-36"), said("ACME-36-01")], [[], [("PRD-ACME-36-01-x", None, True)]], "lost: a name that goes on with a number, and one that begins earlier, is another key's")
    hand("ACME-37_old/idea.md")
    same((t.ask("ACME-37")["status"], said("ACME-37")), ("found", []), "lost: the old layout's folder needs no key in it, and a key finds it")
    for rel in ("dev-workflows/cost.md", ".env", "design/.DS_Store", "EPIC-ACME-38-01-y/dev-workflows/cost.md"):
        t.doc("PRD-ACME-38-x/" + rel, raw=b"x\n")
    os.makedirs(t.at("PRD-ACME-38-x/brd"))
    same(said("ACME-38"), [], "lost: session files, hidden ones and empty folders, at any depth, are no work of anybody's")
    t.doc("PRD-ACME-38-x/design/list/frame.png", raw=b"x\n")
    same(said("ACME-38"), [("PRD-ACME-38-x", None, True)], "lost: frames put there before the document are")
    hand("PRD-ACME-39-copy of ACME-39/prd.md")
    (rel, line, own, fits), = m.lost(t.specs, "ACME-39")
    check((rel, own, fits) == (None, None, False) and "copy" not in line and line.startswith("A folder that may be ACME-39's — entry "), "lost: a name outside the class is told by its place", line)
    if AS_ROOT:
        SKIPPED.append("lost: root reads a file whatever its mode")
    else:
        for name in ("PRD-ACME-40", "PRD-other"):
            hand(name + "/prd.md")
        with closed(t.at("PRD-ACME-40/prd.md")), closed(t.at("PRD-other/prd.md")):
            same((t.ask("ACME-40")["status"], said("ACME-40")), ("absent", [("PRD-ACME-40", False, False)]), "lost: a document nobody may read is told, in a folder that bears the key")
        os.makedirs(t.at("PRD-ACME-41-x/design/sub"))
        with closed(t.at("PRD-ACME-41-x/design/sub")):
            same(said("ACME-41"), [("PRD-ACME-41-x", None, True)], "lost: a folder that cannot be listed is not taken for an empty one")
    away = Tree(m, tmp, "linked", git=False)
    os.symlink(t.at(), away.at())
    same(m.lost(away.specs, "ACME-20"), [], "lost: nothing is read through a specifications/ that is a link")


def case_accent(m, tmp):
    t = ordinary(m, tmp)
    a, b = t.doc("PRD-ACME-6-\u00fcber/prd.md", "prd", "ACME-6"), t.doc("PRD-ACME-7-u\u0308ber/prd.md", "prd", "ACME-7")
    same([t.ask(k)["path"] for k in ("ACME-6", "ACME-7")], [a, b], "accent: composed and decomposed, by key")
    for typed in ("PRD-ACME-6-\u00fcber", "PRD-ACME-6-u\u0308ber"):
        same([t.ask(x)["path"] for x in (typed, "@" + t.at(typed), "@" + t.at(typed) + "/prd.md")], [a] * 3, "accent: typed either way (%s)" % ascii(typed))
    same(t.ask("PRD-ACME-7-\u00fcber")["path"], b, "accent: a folder saved decomposed, its name typed composed")
    same(t.ask("PRD-ACME-7-uber")["status"], "invalid", "accent: without its accent it is another name")


def case_children(m, tmp):
    t = ordinary(m, tmp)
    prd = "specifications/PRD-ACME-1-shop"
    t.doc("PRD-ACME-1-shop/EPIC-ACME-1-02-a b/epic.md", "epic", "ACME-1-02")
    t.doc("PRD-ACME-1-shop/no unit/x.md")
    t.doc("PRD-ACME-1-shop/design/flow/index.md", "prd", "ACME-1")
    t.git("commit", "-q", "--allow-empty", "-m", "first")
    t.git("switch", "-q", "-c", "epics")
    t.doc("PRD-ACME-1-shop/EPIC-ACME-1-03-tax/epic.md", "epic", "ACME-1-03")
    t.commit()
    shutil.rmtree(t.at("PRD-ACME-1-shop/EPIC-ACME-1-03-tax"))
    got = t.children(prd)
    cart = {"name": "EPIC-ACME-1-01-cart", "path": prd + "/EPIC-ACME-1-01-cart", "on": ["checkout"], "kind": "epic", "key": "ACME-1-01", "level": "epic"}
    remedy = "rename it into workflows-core:addressing §2's class — letters, digits and combining marks of any script and . _ @ + -, first a letter, a digit or _, no .. — or move it out of " + prd
    same(got, {"under": prd, "there": True, "folders": [cart], "links": [], "unread": [], "print": [], "refused": [
        {"position": "entry 2 of the checkout's listing of %s's folders" % prd, "remedy": remedy, "may_be_epic": True, "may_be_slice": False},
        {"position": "entry 4 of the checkout's listing of %s's folders" % prd, "remedy": remedy, "may_be_epic": False, "may_be_slice": False}]}, "children: each folder with its key and place, the others by their position")
    got = t.children(t.at("PRD-ACME-1-shop"), "--ref=epics")
    same([(f["name"], f["on"], f["key"], f["level"]) for f in got["folders"]], [("EPIC-ACME-1-01-cart", ["checkout", "ref"], "ACME-1-01", "epic"), ("EPIC-ACME-1-03-tax", ["ref"], "ACME-1-03", "epic")],
         "children: with a ref, what it alone holds too")
    same([r["position"].split(" listing")[0] for r in got["refused"]], ["entry 2 of the checkout's", "entry 4 of the checkout's"], "children: one that both hold is refused once")
    os.rename(t.at("PRD-ACME-1-shop/EPIC-ACME-1-02-a b"), t.at("PRD-ACME-1-shop/EPIC-ACME-1-02-tax"))
    got = t.children(prd, "--ref=epics")
    same([(r["position"], r["may_be_epic"]) for r in got["refused"]], [("entry 4 of the checkout's listing of %s's folders" % prd, False), (
        "entry 2 of the default branch's listing of %s's folders" % prd, True)], "children: a refused one of the ref's alone, by its place there")
    os.rename(t.at("PRD-ACME-1-shop/EPIC-ACME-1-02-tax"), t.at("PRD-ACME-1-shop/EPIC-ACME-1-02-a b"))
    os.makedirs(t.at("PRD-ACME-10-other/design/flow"))
    for name, to in (("linked", tmp), ("gone", "/nonexistent"), ("a b", tmp), ("a.png", t.at("PRD-ACME-10-other/prd.md"))):
        os.symlink(to, t.at("PRD-ACME-10-other/design/" + name))
    got = [t.children("specifications/PRD-ACME-10-other/design", *more) for more in ((), ("--files",))]
    same([(got[0]["folders"][0]["name"], got[0]["links"]), (got[1]["files"], got[1]["links"])], [("flow", ["<a name outside the class>", "gone", "linked"]), ([], ["a.png", "gone"])], "children: a link is named, and is no folder")
    got = t.children("specifications/BRD-ACME-90-billing/design")
    same((got["there"], got["folders"], got["unread"]), (False, [], []), "children: a folder that is not there, as design/ is not in most, is no failure")
    far = Tree(m, tmp, "far", git=False)
    far.doc("PRD-FAR-1-x/EPIC-FAR-1-01-y/epic.md", "epic", "FAR-1-01")
    os.makedirs(far.at("PRD-FAR-1-x/a b"))
    got = t.children(far.at("PRD-FAR-1-x"))
    same(([(f["path"], f["key"], f["level"]) for f in got["folders"]], got["refused"][0]["position"]), ([(far.at("PRD-FAR-1-x/EPIC-FAR-1-01-y"), "FAR-1-01", "epic")], "entry 2 of the checkout's listing of %s's folders" % far.at("PRD-FAR-1-x")), "children: of a folder outside SPECS_PATH")
    got = t.children("specifications/BRD-ACME-90-billing")
    same([(f["name"], f["kind"], f["level"]) for f in got["folders"]], [("PRD-ACME-90-01-invoicing", "brd", "prd")], "children: a container's slices, its brd/ passed over")
    t.doc("PRD-ACME-1-shop/ard-two words.md")
    got = t.children(prd, "--files")
    same(([f["name"] for f in got["files"]], [r["position"] for r in got["refused"]]), (["prd.md"], ["entry 1 of the checkout's listing of %s's files" % prd]), "children: files")
    got = t.children(prd, "--ref=no-such")
    same((got["unread"], got["print"]), (["no-such"], ["%s, on no-such, could not be listed, so which folders it holds there is not known: it is never read as holding none." % prd]), "children: a ref that cannot be read is no empty one")
    for under, more in (("specifications/PRD-ACME-1-shop/no unit", ()), ("..", ()), (far.at("PRD-FAR-1-x"), ("--ref=epics",)), ("specifications/PRD-ACME-10-other/design/linked", ())):
        try:
            got = t.children(under, *more)
        except m.NotRun:
            got = None
        same(got, None, "children: no answer about %r" % under)
    if not AS_ROOT:
        with closed(t.at("PRD-ACME-1-shop/EPIC-ACME-1-01-cart")):
            same([f.get("unread") for f in t.children(prd)["folders"]], [True], "children: a folder that cannot be read says so")
        with closed(t.at("PRD-ACME-1-shop"), 0o100):
            got = t.children(prd)
            same((got["folders"], got["unread"], got["print"]), ([], ["checkout"], ["%s, in this checkout, could not be listed, so which folders it holds is not known: it is never read as holding none." % prd]), "children: nor is a folder that cannot be listed")


def case_level(m, tmp):
    t = ordinary(m, tmp)
    t.doc("ACME-80-x/brd-link.md", "brd", "ACME-80", "parent: ACME-7\n")
    t.doc("ACME-80-x/coverage-ledger.md", "coverage-ledger", "ACME-80")
    t.doc("ACME-81-x/a.md", "brd", "ACME-81")
    t.doc("ACME-81-x/coverage-ledger.md")
    t.doc("ACME-81-x/brd-link.md", more="parent:\n")
    same([t.ask(k)["level"] for k in ("ACME-80", "ACME-81")], ["prd", "container"], "level: a parent: named makes an old folder a slice, an empty one does not")
    t.doc("PRD-ACME-82-x/prd.md", "prd", "ACME-82")
    os.rename(t.at("PRD-ACME-82-x"), t.at("EPIC-ACME-99-ACME-82-x"))
    same(t.ask("ACME-82")["level"], "prd", "level: a prefix counts only before the key the folder asserts")
    if AS_ROOT:
        return SKIPPED.append("level: a brd-link.md that cannot be read, since root reads every file")
    t.doc("ACME-83-x/a.md", "brd", "ACME-83")
    t.doc("ACME-83-x/coverage-ledger.md")
    t.doc("ACME-83-x/brd-link.md", more="parent: ACME-7\n")
    with closed(t.at("ACME-83-x/brd-link.md")):
        same(t.ask("ACME-83")["status"], "misnamed", "level: a document that would tell a slice from a container and cannot be read is no guess")


def case_names(m, tmp):
    for name, inside in (("PRD-A-1-x", 1), ("_x", 1), ("zahlungsausl\u00f6sung", 1), ("u\u0308", 1), ("\u0939\u093f\u0928", 1), ("a.b@c+d-e", 1), ("", 0), (".x", 0), ("-x", 0), ("a..b", 0), ("a b", 0), ("a'b", 0), ("a\nb", 0),
                         ("\u0308a", 0), ("a\u200db", 0), ("a\u202eb", 0), ("a/b", 0), (b"a\xff".decode("utf-8", "surrogateescape"), 0)):
        same(m.in_class(name), bool(inside), "names: %s" % ascii(name))
    for title, slug in (("Acme reporting \u2014 business requirements", "acme-reporting-business-requirements"), ("Zahlungsausl\u00f6sung \u2014 Anforderungen", "zahlungsausl\u00f6sung-anforderungen"), ("1\ufe0f\u20e3 Orders", "1-orders"),
                        ("O\u0308l", "\u00f6l"), ("\u00f6" * 41, "\u00f6" * 40), ("a" * 79 + " b", "a" * 79), ("The " + "word " * 15 + "longer", "the" + "-word" * 15), ("a " + "b" * 78 + " c", "a-" + "b" * 78), ("a " + "b" * 79, "a-" + "b" * 78), ("API " + "\u6ce8" * 30, "api-" + "\u6ce8" * 25), ("a" * 40 + " " + "b" * 50, "a" * 40), ("\u3164 \u2026", ""), ("--x--", "x"), ("../it's $(id)", "it-s-id")):
        same(m.slug(title), slug, "names: the slug of %s" % ascii(title))
        check(not slug or m.in_class(slug), "names: a slug is in the class", slug)
    reserved = "brd grounding interview dev-workflows design attachments revisions bundle-20261225 customer-sent-20261225 bundle-copy".split() + ["Doc screenshots"]
    same([n for n in reserved + ["brd2", "PRD-A-1-x", "designs"] if m.reserved(n)], reserved, "names: the reserved ones")


def case_key_summary(m, tmp):
    t = ordinary(m, tmp)
    t.doc("PRD-ZED-3-x/prd.md", "prd", "ZED-3")
    t.doc("PRD-ACME-200-x/prd.md", "prd", "ACME-200")
    same(m.key_summary(t.specs), ["Keys already in this specs tree, by prefix — this checkout as it stands; another branch may hold more:", "  ACME — highest ACME-200 (4 top-level, 3 nested)", "  ZED — highest ZED-3 (1 top-level, 0 nested)"],
         "key-summary: the highest by its numbers, nested ones apart")
    for n in range(12):
        t.doc("PRD-K%s-1-x/prd.md" % chr(65 + n), "prd", "K%s-1" % chr(65 + n))
    same((len(m.key_summary(t.specs)), m.key_summary(t.specs)[-1]), (12, "  …and 4 more prefixes"), "key-summary: ten prefixes at most")
    same(m.key_summary(""), ["No specs tree to list keys from — $SPECS_PATH is unset or holds no specifications/."], "key-summary: no tree")
    empty = Tree(m, tmp, "empty")
    os.makedirs(empty.at())
    same(m.key_summary(empty.specs), ["No key is in this specs tree yet."], "key-summary: no key")


def run(*words, env=None, cwd=None, python=(sys.executable,)):
    r = subprocess.run([*python, SCRIPT, *words], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=dict(os.environ, **(env or {})), cwd=cwd)
    return r.returncode, r.stdout.decode("utf-8", "surrogateescape"), r.stderr.decode("utf-8", "replace")


def case_command_line(m, tmp):
    t = ordinary(m, tmp)
    t.doc("PRD-ACME-6-\u00fcber/prd.md", "prd", "ACME-6")
    t.commit()
    for env in ({}, {"LC_ALL": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}):
        code, out, err = run("resolve", "--specs", t.specs, "--command", "/design", "--arg=PRD-ACME-6-\u00fcber", env=env)
        same((code, err, json.loads(out)["path"] if out else out), (0, "", t.at("PRD-ACME-6-\u00fcber")), "command line: an accent under %s" % (env.get("LC_ALL") or "the user's locale"))
    for words in (("resolve", "--specs", t.specs, "--arg=ACME-1"), ("resolve", "--specs", t.specs, "--command", "design", "--arg=ACME-1"), ("nothing",), (), ("read-key", "--specs", t.specs, "--command", "/idea", "--arg=@/x"),
                  ("resolve", "--specs", t.specs, "--command", "/design", "--arg=A-1", "--kind", "ard")):
        code, out, err = run(*words)
        check(code == 2 and out == "" and err.startswith("address: not run (usage: ") and err.count("\n") == 1, "command line: a wrong call is one line (%s)" % (words[:1],), (code, out, err))
    same([run("slug", "\u2026", "-n Orders")[:2], run("slug", "\u2026")[:2], run("class", "a", "b c")[:2], run("class", "a")[:2], run("class")[:2], run("class", "--", "-x")[:2]],
         [(0, "n-orders\n"), (1, ""), (1, "2\n"), (0, ""), (2, ""), (1, "1\n")], "command line: slug and class")
    same(m.call_of(["read-key", "--specs", "", "--command", "/product-workflows:idea", "--arg=A-1"]).command, "/idea", "command line: a command's plugin before its name is left out")
    code, out, err = run("key-summary", "--specs", "")
    same((code, out), (0, "No specs tree to list keys from — $SPECS_PATH is unset or holds no specifications/.\n"), "command line: key-summary prints lines")

    def state():
        return sorted((os.path.join(d, n), os.lstat(os.path.join(d, n)).st_mtime_ns) for d, _, names in os.walk(t.specs) for n in [*names, "."])
    before = state()
    with contextlib.ExitStack() as shut:
        if not AS_ROOT:
            for d, _, _ in list(os.walk(t.specs)):
                shut.enter_context(closed(d, 0o500))
        for arg in ("ACME-1", "PRD-ACME-1-shop", "@" + t.at("PRD-ACME-1-shop"), "ACME-99"):
            code, out, err = run("resolve", "--specs", t.specs, "--command", "/design", "--arg=" + arg)
            same((code, err, json.loads(out)["status"]), (0, "", "absent" if arg == "ACME-99" else "found"), "command line: a specs tree nothing can be written to (%s)" % arg)
    same(state(), before, "command line: the tree is as it was")


def case_one_place(m, tmp):
    """The rules stand in this script alone; the lines are the reference's; the skill knows every answer."""
    sg = m.specs_git()
    check(sg.KEY_RE is sg.adr.KEY and sg.carrier_fields is sg.adr.fields and sg._in_class is sg.adr.in_class and sg._handoff_host().survivors is sg.adr.survivors, "one place: specs-git.py takes these rules from address.py")
    with open(os.path.join(CORE, "references", "addressing.md"), encoding="utf-8") as fh:
        reference = fh.read()
    with open(os.path.join(CORE, "skills", "address", "SKILL.md"), encoding="utf-8") as fh:
        skill = fh.read()
    same([w for w in ("def ok(", "def linked(", "def carrier", "UNSEEN", "os.scandir", "KEY = re.compile") if w in reference], [], "one place: the reference holds no program of it")
    lines = m.lines()
    same([f for f in lines.pins("", reference, "") if f.startswith("addr.")], [], "one place: each line is the reference's, word for word")
    with open(SCRIPT, encoding="utf-8") as fh:
        text = fh.read()
    used = set(re.findall(r'"(addr\.[a-z.-]+)"', text)) | {"addr.link." + w for w in ("root", "search", "path")} | {"addr." + w for w in ("name", "unreadable")}
    same(sorted(used - {"addr.link.", "addr."}), sorted(t for t in lines.T if t.startswith("addr.")), "one place: and each is printed")
    for word in ("found", "key", "absent", "invalid", "needs-tree", "misrooted", "stop", "print", "again", "level", "parent", "carries", "address", "legacy", "directory", "tree", "path", "refused", "unread",
                 "position", "remedy", "may_be_epic", "may_be_slice", "folders", "files", "token", "status", "kind"):
        check("`%s`" % word in skill or "`%s: " % word in skill or "`specs_git: %s`" % word in skill, "one place: the skill says what `%s` is" % word)
    same(re.search(r"`(\^\[A-Z\][^`]*\$)`", skill).group(1), "^%s$" % m.KEY.pattern, "one place: the skill's grammar is the script's")


ACCENT = "a path's accent"  # caught only where the file system keeps the two ways to write an accent apart
MUTANTS = (  # a name; the case that must catch it; the text, found once; what stands in its place
    ("a slug cut in the middle of a word", "names", 'whole if len(whole.encode()) >= 40 else cut', 'cut'),
    ("a longer key taken", "absent", 'elif c and c[1] == key and (not kind or c[0] == kind):', 'elif c and (not kind or c[0] == kind):'),
    ("the kind left out", "found", 'elif c and c[1] == key and (not kind or c[0] == kind):', 'elif c and c[1] == key:'),
    ("the old layout tried first", "legacy", '        if kept or unread:\n            return kept, doubtful, level == 2', '        if unread:\n            return kept, doubtful, level == 2'),
    ("no doubt about a longer name", "legacy", '(doubtful if re.match(re.escape(key) + "-[0-9]+([-_]|$)", name) else kept)', '(kept)'),
    ("the level off the asserted kind", "found", '    prefix = prefix_of(os.path.basename(path), key)\n    if prefix:', '    prefix = KINDS.get(kind)\n    if prefix:'),
    ("a first match picked", "two", '    if len(kept) == 1:', '    if kept:'),
    ("a folder that hides the key", "refused", '    if blind:\n        return misnamed(specs, blind[0], ("A folder the search for %s had', '    if False:\n        return misnamed(specs, blind[0], ("A folder the search for %s had'),
    ("an unreadable document passed over", "refused", '            unread.append(rel)\n            return False', '            return False'),
    ("a tree that cannot be looked into", "refused", '    except OSError:\n        blind.append(TREE)', '    except OSError:\n        pass'),
    ("a link read through", "refused", '    record = linked(specs, TREE, ("The tree the search for %s reads" % key,) * 2)', '    record = None'),
    ("a link never named", "refused", '    hop = next((rel for rel, name in links if its_name.match(name)), None)', '    hop = None'),
    ("a document's link never named", "refused", 'for name in links_in(os.path.join(specs, rel))), None)', 'for name in ()), None)'),
    ("a name outside the class", "refused", '    if bad:\n        return misnamed(specs, bad, named, "name")', '    if False:\n        return misnamed(specs, bad, named, "name")'),
    ("the root check left out", "misrooted", '        root = specs_git().specs_root_check(specs)["lines"]', '        root = []'),
    ("no tree is an absence", "tokens", '        if not specs:\n            return dict(out, status="needs-tree")', '        if not specs:\n            return dict(out, status="absent")'),
    ("a key read out of a name", "tokens", '            if not prefix and not re.match(re.escape(key) + "[-_]", name):', '            if False:'),
    ("a first word stops a run", "misrooted", '    if specs and not call.only_key:\n', '    if specs:\n'),
    ("the key's folder for the one named", "legacy", '    if record["status"] == "found" and record["path"] != named["path"]:', '    if False:'),
    ("a named folder said to be absent", "legacy", '    if record["status"] == "absent":\n        return dict(named', '    if False:\n        return dict(named'),
    ("SPECS_PATH read as text", "path", '    real = os.path.realpath(specs) if specs else ""', '    real = os.path.realpath(base) if specs else ""'),
    ("a file for its folder", "again", '"@" + record["path"], token)', 'token, token)'),
    ("a link left out", "children", '                link(name)\n    except OSError:', '                pass\n    except OSError:'),
    ("refused twice", "children", '                refused.add(name)', '                pass'),
    ("a folder gone is an absence", "again", '        if gone:', '        if False:'),
    ("any prefix creates", "again", '        elif prefix != "none" and CREATES.get(call.command, prefix) != prefix:', '        elif False:'),
    ("the path as typed", "path", '    record = found(specs, rel, c, "") if rel else', '    record = dict(found(specs, rel, c, ""), path=folder) if rel else'),
    ("a frame set placed", "path", '    if any(reserved(c) for c in (rel or "").split("/")[1:]):', '    if False:'),
    ("a found folder said to be lost", "lost", ' or finds(c[1]) or old(c[1]):', ' or old(c[1]):'),
    ("the old layout said to be lost", "lost", 'c is None and (old(key) or not worked(folder))', 'c is None and not worked(folder)'),
    ("the old layout at any depth", "lost", 'old = lambda k: depth < 3 and ', 'old = lambda k: '),
    ("the old layout by the key asked for", "lost", ' or finds(c[1]) or old(c[1]):', ' or finds(c[1]) or old(key):'),
    ("a copy's other key passed over", "lost", '            if not bearing and c[1] != key or', '            if c[1] != key or'),
    ("a key under another name passed over", "lost", '            if not bearing and c[1] != key or', '            if not bearing or'),
    ("session files taken for work", "lost", ' and d != "dev-workflows"]', ']'),
    ("a hidden file taken for work", "lost", 'if any(not f.startswith(".") for f in files)', 'if files'),
    ("an unlisted folder taken for empty", "lost", '    return bool(blind)', '    return False'),
    ("an unread document unsaid", "lost", '            c = False\n', '            continue\n'),
    ("the key in capitals alone", "lost", ' % re.escape(key), re.I)', ' % re.escape(key))'),
    ("a longer key's folder", "lost", '(?!-[0-9]+(?![^\\W_]))" % re.escape(key), re.I)', '" % re.escape(key), re.I)'),
    ("a name said to fit", "lost", 'c and c[1], finds(key) and in_class(name)))', 'c and c[1], True))'),
    ("a link for the tree", "lost", ' if not os.path.islink(os.path.join(specs, TREE)) else []:', ':'),
    ("one accent alone", "accent", 'or [rel for rel, name, _ in walk if composed(name) == composed(token)]', 'or []'),
    (ACCENT, "accent", 'or [n for n in names if composed(n) == composed(name)]', 'or []'),
    ("a slice by its parent: field", "level", '    if not parent and any(there(', '    if any(there('),
    ("a refused folder named", "children", '            if not in_class(name):', '            if False:'),
    ("a mark first in a name", "names", '(n[0] == "_" or n[0].isalnum())', '(n[0] != "-")'),
    ("a sign nobody sees kept", "names", 'UNSEEN.sub("", title.lower())', 'title.lower()'),
    ("the highest by its text", "key_summary", 'numbers > best[token][0]', 'c[1] > best[token][1]'),
    ("a token printed raw", "tokens", '    return lines().shown_path(value) if isinstance(value, str) and not printable(value) else value', '    return value'),
)


def folds():
    """Whether this file system finds a name by the other way to write its accent, as macOS does: the script's own look for it
    is then never needed."""
    with tempfile.TemporaryDirectory() as tmp:
        os.mkdir(os.path.join(tmp, "\u00fc"))
        return os.path.exists(os.path.join(tmp, "u\u0308"))


def main(argv):
    only = next((argv[i + 1].split(",") for i, w in enumerate(argv) if w == "--only"), None)
    cases = {n[5:]: f for n, f in globals().items() if n.startswith("case_") and (only is None or n[5:] in only)}
    with open(SCRIPT, encoding="utf-8") as fh:
        text = fh.read()
    os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

    def play(m, name):
        with tempfile.TemporaryDirectory(dir=os.path.realpath(tempfile.gettempdir())) as tmp:
            try:
                cases[name](m, tmp)
            except Exception as e:  # a case that breaks off is a failure of it
                FAILED.append("%s broke off: %s: %s" % (name, type(e).__name__, e))
    m = load()
    for name in cases:
        play(m, name)
    said = SAID[0]
    for line in dict.fromkeys(SKIPPED):
        print("skipped, " + line)
    if FAILED:
        print("address selftest: FAIL\n  " + "\n  ".join(FAILED))
        return 1
    killed, lived = 0, []
    for what, name, old, new in () if "--no-mutants" in argv else MUTANTS:
        if name not in cases:
            continue
        if what == ACCENT and folds():
            print("skipped, the mutant %s: this file system finds a name by either way to write an accent" % what)
            continue
        if text.count(old) != 1:
            lived.append("%s: its text stands %d times in the script" % (what, text.count(old)))
            continue
        play(load(text.replace(old, new)), name)
        if FAILED:
            killed += 1
        else:
            lived.append("%s: case %s passes all the same" % (what, name))
        FAILED.clear()
    if lived:
        print("address selftest: FAIL\n  " + "\n  ".join(lived))
        return 1
    print("address selftest: PASS (%d checks in %d cases; %d mutants caught)" % (said, len(cases), killed))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
