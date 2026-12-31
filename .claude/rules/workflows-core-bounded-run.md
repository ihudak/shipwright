---
paths:
  - "plugins/*/scripts/bounded.py"
  - "plugins/*/scripts/tree-snapshot.py"
  - "plugins/*/scripts/run-folder.py"
  - "plugins/*/scripts/git-read.py"
  - "plugins/*/scripts/published_text.py"
  - "plugins/*/scripts/secret-scan.py"
  - "plugins/*/scripts/fixed_lines.py"
  - "plugins/*/commands/*.md"
  - "plugins/*/agents/*.md"
  - "plugins/*/references/**"
  - ".github/workflows/validate-catalog.yml"
---

# workflows-core — the bounded-run authority

Loaded when any plugin's copy of `scripts/bounded.py`, `scripts/tree-snapshot.py`, `scripts/run-folder.py`, `scripts/git-read.py`, `scripts/published_text.py`, `scripts/secret-scan.py` or `scripts/fixed_lines.py`, any command, agent or reference file, or `.github/workflows/validate-catalog.yml` is read: a capped call can be written in any of those files, and CI holds the copies equal. Split out of `.claude/rules/workflows-core.md` to keep that file under 20,000 characters; repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

## Authority

`plugins/workflows-core/references/bounded-run.md` is the **single source of truth** for capping a call's run time: *The call*, its exit codes (124 a timeout), and the five plugins that each ship `scripts/bounded.py`. `workflows-core`, `dev-workflows`, `docs-workflows` and `product-workflows` also ship the same `scripts/tree-snapshot.py`, which reads a git work tree's uncommitted state (records, content fingerprints, whether `HEAD` holds each path) and compares two such reads, so a caller can tell what a step changed from what was already there. `workflows-core`, `dev-workflows`, `security-workflows` and `product-workflows` also ship the same `scripts/run-folder.py`, which keeps a command's run folder (`.claude/rules/workflows-core-run-folder.md`); a change to `workflows-core`'s copy is copied into every other in the same commit. All five ship the same `scripts/git-read.py`, the inert read that `workflows-core:read-only-repos` §9 states: `tree-snapshot.py`, `run-folder.py`, `secret-scan.py`, `dev-workflows`' `review-diff.py`, `security-workflows`' `register.py` and `product-workflows`' `proposal-record.py`, `evidence-check.py` and `architecture-harvest.py`, whose reads its other three architecture scripts use, and `docs-workflows`' `backlog-lines.py`, whose git `drift-compare.py` uses, and `key-discovery.py` load the copy beside them, and `dev-workflows`' `preload-context.sh` and `docs-workflows`' `changelog-owners-reminder.py` load their plugin's, so a change to it is copied into the other four in the same commit too. `workflows-core`, `dev-workflows`, `docs-workflows` and `product-workflows` ship the same `scripts/published_text.py`, which takes what looks like a password or a token out of a commit message, a pull request's title or text, or a comment, right before it is handed over, asks nothing and says so in one line: `code-handoff.md` §2.7, `finish-and-handoff.md` §5 and `workflows-core:architecture-promotion` §11.1 call it, as `phase-handoff` §2.7 has a handoff made by hand do, `workflows-core`'s `forge.py`, `specs-git.py` and `session-branch.py` and every copy of `secret-scan.py` load the copy beside them, the last for its rules, which stand there alone. The same four ship the same `scripts/secret-scan.py`, which looks through the lines a commit adds, prints the question a person is asked and, after a *Stop*, takes what holds a find out of the index: `code-handoff.md` §2.2, `finish-and-handoff.md` §7 and `workflows-core:architecture-promotion` §11.1 step 4 call it, and `workflows-core`'s own `specs_git_handoff.py` loads its copy for the documents of a specs handoff (`phase-handoff` §2.4). For each of these six scripts, CI fails a copy that differs from `workflows-core`'s, and a plugin that ships none while its commands, agents, references or skills call it, or while a file under its `scripts/` or `hooks/`, other than the script itself, names it. A command, agent or reference never writes a bare `timeout <N>s …`: macOS ships no `timeout` binary, and a call that fails there with `command not found` reads as "skip". `product-workflows` also ships the same `scripts/fixed_lines.py`, the nine lines in which two Epics speak about a request or a need, for its `spec-items.py`, which leaves the IDs in such a line alone (`.claude/rules/epic-requests.md`).
