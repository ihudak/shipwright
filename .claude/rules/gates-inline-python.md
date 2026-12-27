---
paths:
  - "scripts/**"
  - ".github/**"
---

# Gates — the inline-Python gate

Loaded with `.claude/rules/gates.md`, whose `paths:` it shares and whose opening rule binds every gate.

## Inline-Python gate (`scripts/check-inline-python.py`)

**The programs.** Every Python program a plugin's text runs from its command line or from stdin opens `python3 -I -X utf8`: without `-I` it imports from the folder the session works in, so a cloned repository's `json.py` runs; without `-X utf8` it decodes an argument by the locale's codec. The gate reads each plugin's text, hooks included, but `scripts/` and `CHANGELOG.md`; what counts as such a program, what is passed over and what it cannot see are in its docstring, and each form with its answer in its `ROWS`. It runs on every push after its `--selftest`. It is no check of `scripts/check-docs.sh`, whose body the other editions share, and it leaves `docs-workflows`' own lint, `case_inline_programs_utf8` in `plugins/docs-workflows/scripts/backlog-lines-selftest.py`, as it is: that one has the same lead and refuses more, a `-m` run and `--version` among them.

**Measured on 2026-12-23, before it was armed**: over the tree at `cd4ae3ebc` it named 65 of 136 programs, each one without the lead and none wrongly; the 11 `python -m` runs, of `pytest` and `pip`, the one `python3 --version` and the runs of a script by its path are the forms it passes over. A name in prose counts: a sentence that has a run write a program by the form is copied as it stands.

**It gates the scripts too.** A script is run by its path with neither flag, from over nine hundred places in the text, so the script itself starts again under `-X utf8` where the codec is not UTF-8: each `.py` file in a plugin's `scripts/` or `references/` folder that opens with a `#!` line or has an `if __name__ == "__main__":` holds the gate's `START` block, character for character, right after its imports, and a new script copies it from any other. Why the block reads `/proc/self/cmdline`, and neither decodes `sys.argv` again nor takes its words from `sys.orig_argv`, is in the gate's docstring; its `--selftest` runs the block under every codec the machine has a locale for (29 on 2026-12-24, on Python 3.11, 3.13 and 3.15), and again without `sys.orig_argv`, as on Python 3.9, where the gate itself does not run.

**It holds the copies of one program alike.** The path test of `workflows-core:read-only-repos` §10 stands at each command's own call, since no run loads that section: each quoted program that prints `stopped at %r`, or opens as it does with `o.realpath(sys.argv[1])`, is the section's, character for character. So a change to it is made in the section and by a program in every copy, and run at each site's own form of the call; one that worked at one site's form has failed at another's (2026-12-25: a top reached through a link, the file by the real route).

**It holds `below(p, top)` alike in each program that has it**, less the blanks it is set in by: which folder on the way down a path is `top` is asked of the disk, never read off the text, since a Mac finds one folder under either spelling of its accents. So a program in a text that asks where a path lies takes that function, or the path test, and no `startswith` of two whole paths. `scripts/selftests/text_paths_selftest.py` runs each of these programs and the path test in both spellings: a new one gets its question there.

**It holds one rule's functions alike in each script that has it**: `_one`, `_alike`, `_spellings` and `_forms`, by which a script takes another spelling of a name's accents for the same file only where the disk says so, at each folder on the way. Each plugin carries its own scripts, so the text stands in several; a change to it is made in every one that holds an `_alike`, and each has a row in its own self-test. `adoc-page.py` has the rule in another form, `Tree.spelled`, and is not compared.

**It holds that no markdown of a plugin shows a path or a search word in a command between double quotes**, where a shell runs what a name somebody else chose holds: `'<path>'`, `"$SPECS_PATH"/'<path>'`, never `"$SPECS_PATH/<path>"` (`workflows-core:run-flags` §9; an agent's rule is `untrusted-content`'s block). It knows one by the last word of its placeholder; what is passed over, `OURS` among it, is in its docstring, and each form with its answer in its `PATHS`, each word of the list in its `WORDS`. Measured on 2026-12-25, before it was armed: 962 places over the tree at `56cd08ef0`, none after the fix and none wrongly.

**A program it finds is run, filled in, before and after its flags change**: `-I` also leaves out the `PYTHON*` variables and the user's own site-packages, so a program that needs a module from there, as PyYAML can be, stops with `ModuleNotFoundError`.
