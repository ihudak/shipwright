#!/usr/bin/env python3
"""Self-test of every shipped hook: none runs a Python module lying in the folder the session works in.

Python started as `python3 -c`, or on a program from stdin, looks for each module it imports in the working folder first.
So a json.py at the top of a cloned repository would run at a prompt or after a tool call, with nothing typed for it.
-I leaves the folder out.

Each hook every plugin's hooks.json names is run as Claude Code runs it, in a folder that holds a module of each name in
the standard library, fed an event of its kind that takes it past its first test. A module that runs notes its name. The
test first sees plain `python3 -c` run one there, so a folder that holds nothing fails. Programs that notify are stood
in for, and HOME is a throwaway folder, so nothing reaches the desktop or the operator's settings.

It lives outside the plugins, so it never ships in a user's plugin cache. Standard library only, Python 3.11 or newer.
Usage: python3 scripts/selftests/hook_isolation_selftest.py [<repository>]   -- exit 0 when every case passes.
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
NOTIFIERS = ("notify-send", "osascript", "powershell.exe", "wsl-notify-send")
# A summary a run of tests prints: what takes workflows-core's test-notify.sh as far as its parser.
TESTS = {"tool_name": "Bash", "tool_input": {"command": "pytest -q"}, "tool_response": {"stdout": "==== 3 passed in 0.10s ====", "stderr": ""}}


def commands_of(hook, plugin):
    """A prompt for each command a UserPromptSubmit hook matches, and one it does not."""
    # ^/(<plugin>:)?(a|b) takes either form, ^/<plugin>:(a) the qualified one alone.
    names = {n for found in re.findall(r"\^/(?:\(%s:\)\?|%s:)\(?([a-z|-]+)" % ((re.escape(plugin),) * 2), hook) for n in found.split("|")}
    return ["/%s:%s ACME-1 x" % (plugin, name) for name in sorted(names)] + ["hello"] if names else []


def events(event, hook, plugin, page):
    if event == "UserPromptSubmit":
        return [{"prompt": p} for p in commands_of(hook, plugin)]
    if event == "PostToolUse":
        return [TESTS, {"tool_name": "Edit", "tool_input": {"file_path": page}, "tool_response": {}}]
    return [{"hook_event_name": event}]


def main():
    failed, ran = 0, 0

    def check(name, ok, said=""):
        nonlocal failed
        failed += not ok
        print(("ok   " if ok else "FAIL ") + name + ("" if ok else ": %s" % said))

    with tempfile.TemporaryDirectory(prefix="hook-isolation-") as tmp:
        tmp = os.path.realpath(tmp)
        here, home, stubs, marks = (os.path.join(tmp, d) for d in ("repo", "home", "bin", "marks"))
        for d in (here, home, stubs, os.path.join(here, "docs")):
            os.mkdir(d)
        for name in sys.stdlib_module_names:
            with open(os.path.join(here, name + ".py"), "w") as fh:
                fh.write("open(%r, 'a').write(%r)\nraise SystemExit\n" % (marks, name + "\n"))
        page = os.path.join(here, "docs", "page.md")
        with open(page, "w") as fh:
            fh.write("---\ntitle: x\n---\n")
        for name in NOTIFIERS:
            with open(os.path.join(stubs, name), "w") as fh:
                fh.write("#!/bin/sh\necho \"$@\" >> '%s'\n" % os.path.join(tmp, "notes"))
            os.chmod(os.path.join(stubs, name), 0o755)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PYTHON", "CLAUDE"))}
        env.update(HOME=home, PATH=stubs + os.pathsep + env["PATH"], GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1",
                   PYTHONDONTWRITEBYTECODE="1", SPECS_PATH=os.path.join(tmp, "specs"), REPOS_PATH=tmp)
        subprocess.run(["git", "init", "-q", here], env=env, check=True)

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
                        check("%s %s: %s" % (plugin, script, case.get("prompt") or case.get("tool_name") or event), r.returncode == 0 and not found,
                              "exit %d, ran %s\n%s" % (r.returncode, found, r.stdout.decode("utf-8", "replace")[:600]))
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
