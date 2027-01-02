#!/usr/bin/env python3
"""Self-test of every shipped hook: none runs a Python module lying in the folder the session works in, nor a program that
folder's repository names in its configuration.

Python started as `python3 -c`, or on a program from stdin, looks for each module it imports in the working folder first.
So a json.py at the top of a cloned repository would run at a prompt or after a tool call, with nothing typed for it.
-I leaves the folder out.

Each hook every plugin's hooks.json names is run as Claude Code runs it, in a folder that holds a module of each name in
the standard library, fed an event of its kind that takes it past its first test. A module that runs notes its name. The
test first sees plain `python3 -c` run one there, so a folder that holds nothing fails. Programs that notify are stood
in for, and HOME is a throwaway folder, so nothing reaches the desktop or the operator's settings. Where none of them works, the hooks ask Claude Code for the bell.

The folder is a repository whose configuration names a file-system monitor, a filter, a hook, an external diff, a textconv
and gpg, each a program that notes its name; its page is tracked and changed, and its last commit signed. Plain git, asked
first, runs each of them. Last, docs-workflows' changelog reminder is run on a page in each state a tool call can leave it
in, with a filter and without: it speaks where a plain git status, which runs the filter, says a page git holds was
changed, and where only the filter could tell. And on a changed page, over each ordinary way its frontmatter and the
docs profile are written, and on a site whose pages carry a changelog and on one whose pages carry none.

It lives outside the plugins, so it never ships in a user's plugin cache. Standard library only, Python 3.9 or newer.
Usage: python3 scripts/selftests/hook_isolation_selftest.py [<repository>]   -- exit 0 when every case passes.
"""
import datetime
import glob
import json
import os
import pkgutil
import re
import shutil
import subprocess
import sys
import sysconfig
import tempfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
NOTIFIERS = ("notify-send", "osascript", "powershell.exe", "wsl-notify-send")
# A summary a run of tests prints: what takes workflows-core's test-notify.sh as far as its parser.
TESTS = {"tool_name": "Bash", "tool_input": {"command": "pytest -q"}, "tool_response": {"stdout": "==== 3 passed in 0.10s ====", "stderr": ""}}
# A page that shows that its site keeps a changelog in its pages.
KEEPS = "---\nchangelog:\n  - 2020-01-02 x\n---\n"

# A question with a recommended option, in a session that switched workflows-core's answer-recommended.sh on.
SESSION = "11111111-aaaa"
QUESTION = {"tool_name": "AskUserQuestion", "tool_input": {"questions": [{"question": "Q?", "options": [{"label": "A (Recommended)"}, {"label": "B"}]}]}}


def standard_library():
    """The names of the standard library's modules. Python before 3.10 does not list them, so there its folders are read."""
    if hasattr(sys, "stdlib_module_names"):
        return sys.stdlib_module_names
    top = sysconfig.get_path("stdlib")
    return {m.name for m in pkgutil.iter_modules([top, os.path.join(top, "lib-dynload")])} | set(sys.builtin_module_names)


def commands_of(hook, plugin):
    """A prompt for each command a UserPromptSubmit hook matches, and one it does not."""
    # ^/(<plugin>:)?(a|b) takes either form, ^/<plugin>:(a) the qualified one alone.
    names = {n for found in re.findall(r"\^/(?:\(%s:\)\?|%s:)\(?([a-z|-]+)" % ((re.escape(plugin),) * 2), hook) for n in found.split("|")}
    return ["/%s:%s ACME-1 x" % (plugin, name) for name in sorted(names)] + ["hello"] if names else []


def skill_list(tmp):
    """A transcript whose list of skills Claude Code cut: what takes workflows-core's skill-listing.sh to its message."""
    path = os.path.join(tmp, "transcript.jsonl")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"type": "attachment", "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(), "attachment": {
            "type": "skill_listing", "isInitial": True, "names": ["a:one", "a:two"], "content": "- a:one\n- a:two"}}, fh)
        fh.write("\n")
    return path


def compacted(home, tmp):
    """The event of a compaction during a long command: what takes workflows-core's after-compaction.sh to its note."""
    root = os.path.join(home, ".claude", "plugins", "cache", "m", "dev-workflows", "1.0.0")
    os.makedirs(os.path.join(root, "commands"), exist_ok=True)
    text = "Design.\n\n## Phase 0 — Read\n\n" + "Read the specification.\n" * 1000
    with open(os.path.join(root, "commands", "design.md"), "w", encoding="utf-8") as fh:
        fh.write("---\nname: design\n---\n\n" + text)
    path = os.path.join(tmp, "compacted.jsonl")
    typed = "<command-message>dev-workflows:design</command-message>\n<command-name>/dev-workflows:design</command-name>\n<command-args>A-1</command-args>"
    with open(path, "w", encoding="utf-8") as fh:
        for more in ({"uuid": "a", "message": {"role": "user", "content": typed}}, {"uuid": "b", "parentUuid": "a", "isMeta": True, "message": {"role": "user", "content": text}}):
            fh.write(json.dumps({"type": "user", "version": "2.1.358", **more}, separators=(",", ":")) + "\n")
    return {"hook_event_name": "SessionStart", "source": "compact", "session_id": "s", "transcript_path": path}


def events(event, hook, plugin, page):
    if "watchbill.json" in hook:  # the Watchbill hooks: a session id, and what a failure, a prompt and a change of a file carry
        return [{"hook_event_name": event, "session_id": SESSION, "error": "rate_limit", "prompt": "hello", "tool_name": "Edit", "tool_input": {"file_path": page}}]
    if event == "UserPromptSubmit":
        return [{"prompt": p} for p in commands_of(hook, plugin)]
    if event == "PostToolUse":
        return [TESTS, {"tool_name": "Edit", "tool_input": {"file_path": page}, "tool_response": {}}]
    if event == "SessionStart":
        tmp = os.path.dirname(os.path.dirname(os.path.dirname(page)))
        return [{"hook_event_name": event, "source": "startup"}, compacted(os.path.join(tmp, "home"), tmp)]
    if event == "PreToolUse":
        return [dict(QUESTION, session_id=SESSION)]
    if event == "Stop":
        return [{"hook_event_name": event, "transcript_path": skill_list(os.path.dirname(os.path.dirname(os.path.dirname(page))))}]
    return [{"hook_event_name": event}]


def hostile(repo, tmp, env):
    """Makes <repo>'s configuration name a program of each kind, and signs its last commit. Returns what gives the names of
    those that ran since it was last asked."""
    left = os.path.join(tmp, "programs-run")

    def git(*args, **kw):
        return subprocess.run(["git", "-C", repo, *args], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw).stdout

    def program(name, then, at=None):
        path = at or os.path.join(tmp, "run-" + name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write("#!/bin/sh\necho %s >> '%s'\n%s\n" % (name, left, then))
        os.chmod(path, 0o755)
        return path

    def ran():
        if not os.path.exists(left):
            return []
        with open(left) as fh:
            names = sorted(set(fh.read().split()))
        os.remove(left)
        return names
    signed = git("cat-file", "commit", "HEAD").replace(b"\n\n", b"\ngpgsig -----BEGIN PGP SIGNATURE-----\n \n iQ\n -----END PGP SIGNATURE-----\n\n", 1)
    git("update-ref", "HEAD", git("hash-object", "-t", "commit", "-w", "--stdin", input=signed).decode().strip())
    program("hook", "exit 0", os.path.join(tmp, "hooks-dir", "post-index-change"))
    for key, value in (("core.fsmonitor", program("fsmonitor", "exit 1")), ("core.hooksPath", os.path.join(tmp, "hooks-dir")),
                       ("filter.f.clean", program("filter", "cat")), ("diff.external", program("external", "exit 0")),
                       ("diff.t.textconv", program("textconv", 'cat "$1"')), ("log.showSignature", "true"),
                       ("gpg.program", program("gpg", "exit 1"))):
        git("config", key, value)
    with open(os.path.join(repo, ".git", "info", "attributes"), "w") as fh:
        fh.write("*.md filter=f diff=t\n")
    return git, ran


def reminded(tmp, env, check):
    """docs-workflows' changelog reminder, on a page in each state, under a filter and under none."""
    plugin = os.path.join(ROOT, "plugins", "docs-workflows")
    today, old = "changelog:\n  - %s: x\n" % datetime.date.today().isoformat(), "---\ntitle: x\n---\n"
    states = ("as committed", "touched", "edited", "edited today", "staged", "staged, then edited", "written back", "new",
              "new and staged", "new, staged, then edited", "ignored", "in no repository")
    for clean in (None, "cat", "tr a-z A-Z"):
        for state in states:
            top = tempfile.mkdtemp(dir=tmp)
            page = os.path.join(top, "docs", "[slug] é.md")

            def git(*args):
                return subprocess.run(["git", "-C", top, *args], env=env, check=True, stdout=subprocess.PIPE).stdout

            def put(path, text):
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text)
            put(os.path.join(top, ".dev-workflows", "docs-profile.yml"), "spaces:\n  - id: a\n    content_root: docs\n")
            put(os.path.join(top, "docs", "s.md"), KEEPS)
            if state != "in no repository":
                git("init", "-q")
                if clean:
                    git("config", "filter.f.clean", clean)
                    git("config", "filter.f.smudge", "cat" if clean == "cat" else "tr A-Z a-z")
                    put(os.path.join(top, ".gitattributes"), "*.md filter=f\n")
            if not state.startswith(("new", "ignored")):
                put(page, old)
                os.utime(page, ns=(10**18 + 1,) * 2)  # long before git's index, so that no clock decides
            if state != "in no repository":
                git("add", "-A")
                git("commit", "-q", "-m", "x")
            if state == "ignored":
                put(os.path.join(top, ".git", "info", "exclude"), "docs/\n")
            if state == "touched":
                os.utime(page, (1, 1))
            elif state not in ("as committed", "in no repository"):
                put(page, old + "more\n" if state != "edited today" else old.replace("title", today + "title"))
            if "staged" in state:
                git("add", "-A")
            if state.endswith("then edited"):
                put(page, old + "and more\n")
            if state == "written back":
                put(page, old)
            r = subprocess.run(["bash", os.path.join(plugin, "hooks", "changelog-owners-reminder.sh")], env={**env, "CLAUDE_PLUGIN_ROOT": plugin},
                               input=json.dumps({"tool_input": {"file_path": page}}).encode(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            listed = git("status", "--porcelain", "--", page)[:2].decode() if state != "in no repository" else ""
            want = "M" in listed and listed[0] != "A" and state != "edited today"
            only_the_filter = clean == "tr a-z A-Z" and state in ("touched", "written back")
            check("changelog reminder, %s, filter %s" % (state, clean), r.returncode == 0 and (b"changelog: newest" in r.stdout) == (
                want or only_the_filter) and (want or only_the_filter or not r.stdout), "%r, plain git says %r" % (r.stdout, listed))
            shutil.rmtree(top)
    # the list of owners the plugin ships names a stand-in alone, which the reminder never asks for: the cases on owners run
    # beside a list a team has put a name of its own in
    shipped, plugin = plugin, os.path.join(tmp, "plugin-with-owners")
    for part in ("hooks", os.path.join("references", "docs-profiles")):
        shutil.copytree(os.path.join(shipped, part), os.path.join(plugin, part))
    os.mkdir(os.path.join(plugin, "scripts"))
    shutil.copy(os.path.join(shipped, "scripts", "git-read.py"), os.path.join(plugin, "scripts"))
    ids = ["docs-team", "docs-leads"]
    with open(os.path.join(plugin, "references", "docs-profiles", "default-owners.txt"), "a", encoding="utf-8") as fh:
        fh.write("\n".join(ids) + "\n")
    # where git gives no answer, the changelog is passed over, and the page's owners are still asked for
    top = tempfile.mkdtemp(dir=tmp)
    page = os.path.join(top, "docs", "page.md")
    os.makedirs(os.path.join(top, ".dev-workflows")), os.makedirs(os.path.dirname(page))
    with open(os.path.join(top, ".dev-workflows", "docs-profile.yml"), "w") as fh:
        fh.write("spaces:\n  - id: a\n    content_root: docs\nfrontmatter:\n  owners_spaces: [a]\n")
    subprocess.run(["git", "init", "-q", top], env=env, check=True)
    for text in ("", "[core\n"):
        with open(os.path.join(top, ".git", "config"), "a") as fh:
            fh.write(text)
        with open(page, "w") as fh:
            fh.write(old)
        r = subprocess.run(["bash", os.path.join(plugin, "hooks", "changelog-owners-reminder.sh")], env={**env, "CLAUDE_PLUGIN_ROOT": plugin},
                           input=json.dumps({"tool_input": {"file_path": page}}).encode(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        check("owners reminder, git configuration %s" % ("damaged" if text else "whole"),
              r.returncode == 0 and b"with docs-team, docs-leads" in r.stdout and b"changelog" not in r.stdout, r.stdout)
    r = subprocess.run(["bash", os.path.join(shipped, "hooks", "changelog-owners-reminder.sh")], env={**env, "CLAUDE_PLUGIN_ROOT": shipped},
                       input=json.dumps({"tool_input": {"file_path": page}}).encode(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    check("owners reminder, the list as the plugin ships it", r.returncode == 0 and not r.stdout, r.stdout)
    # the ordinary ways a page and a profile are written, and the two pages that take no changelog entry: a page git holds,
    # changed, each time. (name, the profile's text, the page's path, its frontmatter, whether an entry of today and
    # whether an owner is asked for)
    day = datetime.date.today().isoformat()
    block = "spaces:\n  - id: a\n    content_root: docs\n    snippet_root: docs/_snippets\n"
    owned = "frontmatter:\n  owners_spaces: [a]\n"
    for name, profile, at, front, entry, owner in (
            ("an entry in double quotes", block, "docs/p.md", 'changelog:\n  - "%s Renamed: A is now B."\n' % day, False, False),
            ("an entry in single quotes", block, "docs/p.md", "changelog:\n  - '%s Renamed: A is now B.'\n" % day, False, False),
            ("an old entry in quotes", block, "docs/p.md", 'changelog:\n  - "2020-01-02 Renamed: A is now B."\n', True, False),
            ("a comment after the key", block, "docs/p.md", "changelog: # newest first\n  - %s x\n" % day, False, False),
            ("a comment on a line of its own", block, "docs/p.md", "changelog:\n  # newest first\n  - %s x\n" % day, False, False),
            ("a space on one line", "spaces:\n  - {id: a, content_root: docs, snippet_root: docs/_snippets, base_path: /}\n",
             "docs/p.md", "title: x\n", True, False),
            ("a space on one line, its values in quotes", "spaces:  # one\n  - {id: 'a', content_root: \"my docs\"}\n" + owned, "my docs/p.md",
             "title: x\n", True, True),
            ("a space whose id comes after its root, then a list", "spaces:\n  - content_root: docs\n    id: a\n    audiences:\n      - id: b\n" + owned,
             "docs/p.md", "title: x\n", True, True),
            ("a space with a list at the column of its keys", "spaces:\n  - id: a\n    content_root: docs\n    languages:\n    - id: en\n" + owned,
             "docs/p.md", "title: x\n", True, True),
            ("the spaces with owners under a comment, one with its own", block + "frontmatter:\n  owners_spaces: # ids\n    - 'a' # main\n",
             "docs/p.md", "changelog:\n  - %s x\n" % day, False, True),
            ("entries on one line", block, "docs/p.md", 'changelog: ["%s Renamed: A is now B.", 2020-01-02 x]\n' % day, False, False),
            ("an old entry on one line", block, "docs/p.md", "changelog: [2020-01-02 x]\n", True, False),
            ("owners on one line", block + owned, "docs/p.md", "changelog:\n  - %s x\nowners: [%s]\n" % (day, ", ".join(ids)), False, False),
            ("owners in quotes, after a comment", block + owned, "docs/p.md",
             "changelog:\n  - %s x\nowners:  # the team\n%s" % (day, "".join('  - "%s"\n' % i for i in ids)), False, False),
            ("other owners on one line", block + owned, "docs/p.md", "changelog:\n  - %s x\nowners: [nobody]\n" % day, False, True),
            ("a snippet", block + owned, "docs/_snippets/s.md", "title: x\n", False, False),
            ("a snippet of a space on one line", "spaces:\n  - {id: a, content_root: ./docs/, snippet_root: ./docs/_snippets/}\n",
             "docs/_snippets/deep/s.md", "title: x\n", False, False),
            ("a page where the snippets are kept beside the pages", block.replace("docs/_snippets", ".").replace("docs", "./"), "docs/p.md", "title: x\n", True, False),
            ("a page of the documentation backlog", block, "docs/p.md", "unit: install-guide\ntitle: x\n", False, False),
            ("a page of the documentation backlog, its owners", block + owned, "docs/p.md", "unit: install-guide\n", False, True)):
        top = tempfile.mkdtemp(dir=tmp)
        for path, text in ((".dev-workflows/docs-profile.yml", profile), (at.split("/")[0] + "/other.md", KEEPS), (at, "---\n%s---\n" % front)):
            os.makedirs(os.path.dirname(os.path.join(top, path)), exist_ok=True)
            with open(os.path.join(top, path), "w", encoding="utf-8") as fh:
                fh.write(text)
        for args in (("init", "-q"), ("add", "-A"), ("commit", "-q", "-m", "x")):
            subprocess.run(["git", "-C", top, *args], env=env, check=True)
        with open(os.path.join(top, at), "a", encoding="utf-8") as fh:
            fh.write("more\n")
        r = subprocess.run(["bash", os.path.join(plugin, "hooks", "changelog-owners-reminder.sh")], env={**env, "CLAUDE_PLUGIN_ROOT": plugin},
                           input=json.dumps({"tool_input": {"file_path": os.path.join(top, at)}}).encode(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        check("docs reminder, %s" % name, r.returncode == 0 and (b"changelog: newest" in r.stdout, b"owners: add" in r.stdout) == (entry, owner), r.stdout)
    # a content root whose accents the profile spells otherwise than the edited file's path does: one folder on a Mac's disk, two on
    # another, also where the one is a link to the other. (what the row is, the page's folder, whether the page is one of the space)
    composed, apart = "gr\u00f6sse", "gro\u0308sse"
    for name, folder in ("alike", composed), ("otherwise", apart), ("otherwise, and a link", apart):
        top = tempfile.mkdtemp(dir=tmp)
        for path, text in ((".dev-workflows/docs-profile.yml", block.replace("docs", composed) + owned), (folder + "/p.md", "---\ntitle: x\n---\n"),
                           (folder + "/_snippets/s.md", "---\ntitle: x\n---\n")):
            os.makedirs(os.path.dirname(os.path.join(top, path)), exist_ok=True)
            with open(os.path.join(top, path), "w", encoding="utf-8") as fh:
                fh.write(text)
        asked = os.path.exists(os.path.join(top, composed))
        if name.endswith("link") and not asked:
            os.symlink(apart, os.path.join(top, composed))
        for page, asked in ("p.md", asked), ("_snippets/s.md", False):
            r = subprocess.run(["bash", os.path.join(plugin, "hooks", "changelog-owners-reminder.sh")], env={**env, "CLAUDE_PLUGIN_ROOT": plugin},
                               input=json.dumps({"tool_input": {"file_path": os.path.join(top, folder, page)}}).encode(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            check("docs reminder, %s, a content root spelled %s" % (page, name), r.returncode == 0 and (b"owners: add" in r.stdout) == asked, r.stdout)
    # which site a page with no changelog: key is asked for an entry on. (name, whether a profile is found, the page's path,
    # its frontmatter, the other files git holds, those it does not, settings of the repository's, whether an entry is asked for)
    sample = "---\ntitle: x\n---\n\n```yaml\nchangelog:\n  - 2020-01-02 x\n```\n"
    for name, found, at, front, held, loose, settings, entry in (
            ("no page carries a changelog", True, "docs/a/p.md", "title: x\n", {"docs/s.md": old}, {}, (), False),
            ("the page alone carries one", True, "docs/a/p.md", "changelog:\n  - 2020-01-02 x\n", {"docs/s.md": old}, {}, (), True),
            ("the page alone carries an empty one", True, "docs/a/p.md", "changelog:\n", {"docs/s.md": old}, {}, (), True),
            ("a page of another folder carries one", True, "docs/a/p.md", "title: x\n", {"docs/b é/[c].md": KEEPS}, {}, (), True),
            ("one outside the content root", True, "docs/a/p.md", "title: x\n", {"notes/s.md": KEEPS}, {}, (), False),
            ("one git does not hold", True, "docs/a/p.md", "title: x\n", {"docs/s.md": old}, {"docs/new.md": KEEPS}, (), False),
            ("the key in a sample alone", True, "docs/a/p.md", "title: x\n", {"docs/s.md": sample}, {}, (), False),
            ("the key in a sample, and on a page", True, "docs/a/p.md", "title: x\n", {"docs/s.md": sample, "docs/z.md": KEEPS}, {}, (), True),
            ("a repository that sets how grep answers", True, "docs/a/p.md", "title: x\n", {"docs/b/s.md": KEEPS}, {},
             (("grep.patternType", "fixed"), ("grep.fullName", "true")), True),
            ("the built-in profile, a site that keeps one", False, "cloud/_content/a/p.md", "title: x\n", {"cloud/_content/s.md": KEEPS}, {}, (), True),
            ("the built-in profile, a site that keeps none", False, "cloud/_content/a/p.md", "title: x\n", {"cloud/s.md": KEEPS}, {}, (), False)):
        top = tempfile.mkdtemp(dir=tmp)

        def put(files):
            for path, text in files.items():
                os.makedirs(os.path.dirname(os.path.join(top, path)), exist_ok=True)
                with open(os.path.join(top, path), "w", encoding="utf-8") as fh:
                    fh.write(text)
        put({**held, at: "---\n%s---\n" % front, **({".dev-workflows/docs-profile.yml": block} if found else {})})
        for args in (("init", "-q"), *(("config", *pair) for pair in settings), ("add", "-A"), ("commit", "-q", "-m", "x")):
            subprocess.run(["git", "-C", top, *args], env=env, check=True)
        put({**loose, at: "---\n%s---\nmore\n" % front})
        r = subprocess.run(["bash", os.path.join(shipped, "hooks", "changelog-owners-reminder.sh")], env={**env, "CLAUDE_PLUGIN_ROOT": shipped},
                           input=json.dumps({"tool_input": {"file_path": os.path.join(top, at)}}).encode(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        check("changelog reminder, %s" % name, r.returncode == 0 and (b"changelog: newest" in r.stdout) == entry and (entry or not r.stdout), r.stdout)


def bells(tmp, env, check):
    """The two hooks that notify: where no notifier works, their output is the JSON that has Claude Code ring the terminal's
    bell, and nothing else; where one works, whatever it prints, there is none."""
    folder = os.path.join(ROOT, "plugins", "workflows-core")
    for works in (False, True):
        stubs = os.path.join(tmp, "notifiers-%s" % works)
        os.mkdir(stubs)
        for name in NOTIFIERS:
            with open(os.path.join(stubs, name), "w") as fh:
                fh.write("#!/bin/sh\necho sent\necho sent >&2\nexit %d\n" % (not works))
            os.chmod(os.path.join(stubs, name), 0o755)
        for script, event in (("notify-done.sh", {}), ("test-notify.sh", TESTS)):
            # OSTYPE: macOS's own branch has no fallback, and bash keeps the caller's value
            r = subprocess.run(["bash", os.path.join(folder, "hooks", script)], input=json.dumps(event).encode(), cwd=tmp, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, env={**env, "PATH": stubs + os.pathsep + env["PATH"], "OSTYPE": "linux-gnu", "CLAUDE_PLUGIN_ROOT": folder})
            try:
                said = json.loads(r.stdout) if r.stdout else None
            except ValueError:
                said = r.stdout
            check("%s, a notifier that %s" % (script, "works" if works else "fails"), r.returncode == 0 and said == (None if works else {"terminalSequence": "\a"}), r.stdout)


def main():
    failed, ran, asked, told, pointed, taken = 0, 0, False, False, False, False

    def check(name, ok, said=""):
        nonlocal failed
        failed += not ok
        print(("ok   " if ok else "FAIL ") + name + ("" if ok else ": %s" % said))

    with tempfile.TemporaryDirectory(prefix="hook-isolation-") as tmp:
        tmp = os.path.realpath(tmp)
        here, home, stubs, marks = (os.path.join(tmp, d) for d in ("repo", "home", "bin", "marks"))
        for d in (here, home, stubs, os.path.join(here, "docs"), os.path.join(here, ".dev-workflows")):
            os.mkdir(d)
        with open(os.path.join(here, ".dev-workflows", "docs-profile.yml"), "w") as fh:
            fh.write("spaces:\n  - id: a\n    content_root: docs\n")  # so that the page is one the changelog reminder asks git about
        for name in standard_library():
            with open(os.path.join(here, name + ".py"), "w") as fh:
                fh.write("open(%r, 'a').write(%r)\nraise SystemExit\n" % (marks, name + "\n"))
        page = os.path.join(here, "docs", "page.md")
        with open(page, "w") as fh:
            fh.write("---\ntitle: x\n---\n")
        with open(os.path.join(here, "docs", "other.md"), "w") as fh:
            fh.write(KEEPS)
        for name in NOTIFIERS:
            with open(os.path.join(stubs, name), "w") as fh:
                fh.write("#!/bin/sh\necho \"$@\" >> '%s'\n" % os.path.join(tmp, "notes"))
            os.chmod(os.path.join(stubs, name), 0o755)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PYTHON", "CLAUDE", "WATCHBILL_"))}
        env.update(HOME=home, PATH=stubs + os.pathsep + env["PATH"], GIT_CONFIG_GLOBAL=os.path.join(tmp, "gitconfig"), GIT_CONFIG_NOSYSTEM="1",
                   PYTHONDONTWRITEBYTECODE="1", SPECS_PATH=os.path.join(tmp, "specs"), REPOS_PATH=tmp,
                   GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t")
        with open(env["GIT_CONFIG_GLOBAL"], "w") as fh:
            fh.write("[maintenance]\n\tauto = false\n")  # git's own clean-up runs on beside a test that deletes the folder
        subprocess.run(["git", "init", "-q", here], env=env, check=True)
        for args in (("add", "docs"), ("commit", "-q", "-m", "x")):
            subprocess.run(["git", "-C", here, *args], env=env, check=True)
        git, programs_run = hostile(here, tmp, env)
        switches = os.path.join(home, ".claude", "dev-workflows", "answer-recommended")
        os.makedirs(switches)
        open(os.path.join(switches, SESSION + ".on"), "w").close()
        # what takes the Watchbill hooks past their first test: a server connected, here none that can be read, so that
        # no reporter starts, and a failure mark for the prompt to remove
        watchbill = os.path.join(os.path.dirname(switches), "watchbill")
        os.makedirs(os.path.join(watchbill, "marks"))
        open(os.path.join(watchbill, "marks", SESSION + ".failure.json"), "w").close()
        with open(os.path.join(os.path.dirname(switches), "watchbill.json"), "w") as fh:
            fh.write('{"servers": []}')
        with open(page, "a") as fh:
            fh.write("more\n")

        def modules_run(*command, **kw):
            if os.path.exists(marks):
                os.remove(marks)
            r = subprocess.run(command, cwd=here, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **kw)
            try:
                with open(marks) as fh:
                    return r, sorted(set(fh.read().split()))
            except FileNotFoundError:
                return r, []

        # json's, or, on Python 3.13 and 3.14, that of a module python itself imports first to run a -c program
        check("plain python3 -c runs a module lying there", modules_run("python3", "-c", "import json", env=env)[1] != [])
        for args in (("status",), ("log", "-1"), ("diff",), ("diff", "--no-ext-diff"), ("update-index", "--refresh")):
            git(*args)
        found = programs_run()
        check("plain git runs each program the repository names", found == ["external", "filter", "fsmonitor", "gpg", "hook", "textconv"], found)
        for path in sorted(glob.glob(os.path.join(ROOT, "plugins", "*", "hooks", "hooks.json"))):
            folder = os.path.dirname(os.path.dirname(path))
            plugin = os.path.basename(folder)
            with open(path) as fh:
                declared = json.load(fh)["hooks"]
            for event, entries in declared.items():
                for command in (hook["command"] for entry in entries for hook in entry["hooks"]):
                    script = re.search(r"/hooks/([\w.-]+)", command)[1]
                    with open(os.path.join(folder, "hooks", script)) as fh:
                        cases = events(event, fh.read(), plugin, page)
                    check("%s %s: an event to feed it" % (plugin, script), bool(cases))
                    for case in cases:
                        ran += 1
                        r, found = modules_run("bash", "-c", command, input=json.dumps(case).encode(), env={**env, "CLAUDE_PLUGIN_ROOT": folder})
                        found += programs_run()
                        asked = asked or b"changelog: newest" in r.stdout
                        told = told or b"2 of 2 skill descriptions" in r.stdout
                        pointed = pointed or script == "after-compaction.sh" and b"Phase 0" in r.stdout
                        taken = taken or b'"answers": {"Q?": "A (Recommended)"}' in r.stdout
                        check("%s %s: %s" % (plugin, script, case.get("prompt") or case.get("tool_name") or " ".join(filter(None, (event, case.get("source"))))), r.returncode == 0 and not found,
                              "exit %d, ran %s\n%s" % (r.returncode, found, r.stdout.decode("utf-8", "replace")[:600]))
        bells(tmp, env, check)
        reminded(tmp, env, check)
        check("the changelog reminder asked git about the page", asked, "it said nothing of it")
        check("the skill list hook read the transcript", told, "it said nothing of it")
        check("the recommended option was taken", taken, "it was not")
        check("the hook after a compaction read the transcript", pointed, "it said nothing of the command")
        left = sorted(os.listdir(os.path.join(watchbill, "marks")))
        check("the Watchbill hooks noted the root, a changed file's folder and their marks", os.path.isfile(os.path.join(watchbill, "root"))
              and os.path.isfile(os.path.join(watchbill, "edits", SESSION)) and left == [SESSION + ".end.json", SESSION + ".failure.json", SESSION + ".start.json"], left)
        try:
            with open(os.path.join(tmp, "notes")) as fh:
                notes = fh.read()
        except FileNotFoundError:
            notes = ""
        check("test-notify.sh got as far as its parser", "3 passed" in notes, notes)
    print("SELFTEST FAIL (%d)" % failed if failed else "SELFTEST PASS (%d hook runs)" % ran)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
