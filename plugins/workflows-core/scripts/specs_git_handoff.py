"""specs_git_handoff.py — workflows-core:phase-handoff's entry points as code, for specs-git.py.

It will hold the entry points of that reference (`handoff-to-main`, `require-on-main` and `branch-check`) that
specs-git.py runs, added by later tasks, and be loaded only by the subcommands that run them, as specs_git_tail.py is
loaded only by tail and end --profile; no subcommand loads it yet, and it holds no code but VERSION. Every line it prints is a template of
specs_git_lines.PH_T, so no wording lives here. Python standard library only.
"""

VERSION = 1
