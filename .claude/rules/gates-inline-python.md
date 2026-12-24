---
paths:
  - "scripts/**"
  - ".github/**"
---

# Gates — the inline-Python gate

Loaded with `.claude/rules/gates.md`, whose `paths:` it shares and whose opening rule binds every gate.

## Inline-Python gate (`scripts/check-inline-python.py`)

Every Python program a plugin's text runs from its command line or from stdin opens `python3 -I -X utf8`: without `-I` it imports from the folder the session works in, so a cloned repository's `json.py` runs; without `-X utf8` it decodes an argument by the locale's codec. The gate reads each plugin's text, hooks included, but `scripts/` and `CHANGELOG.md`; what counts as such a program, what is passed over and what it cannot see are in its docstring, and each form with its answer in its `ROWS`. It runs on every push after its `--selftest`. It is no check of `scripts/check-docs.sh`, whose body the other editions share, and it leaves `docs-workflows`' own lint, `case_inline_programs_utf8` in `plugins/docs-workflows/scripts/backlog-lines-selftest.py`, as it is: that one has the same lead and refuses more, a `-m` run and `--version` among them.

**Measured on 2026-12-23, before it was armed**: over the tree at `cd4ae3ebc` it named 65 of 136 programs, each one without the lead and none wrongly; the 11 `python -m` runs, of `pytest` and `pip`, the one `python3 --version` and the runs of a script by its path are the forms it passes over. A name in prose counts: a sentence that has a run write a program by the form is copied as it stands.

**A program it finds is run, filled in, before and after its flags change**: `-I` also leaves out the `PYTHON*` variables and the user's own site-packages, so a program that needs a module from there, as PyYAML can be, stops with `ModuleNotFoundError`.
