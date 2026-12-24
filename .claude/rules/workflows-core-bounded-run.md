---
paths:
  - "plugins/*/scripts/bounded.py"
  - "plugins/*/scripts/tree-snapshot.py"
  - "plugins/*/scripts/run-folder.py"
  - "plugins/*/scripts/git-read.py"
  - "plugins/*/commands/*.md"
  - "plugins/*/agents/*.md"
  - "plugins/*/references/**"
  - ".github/workflows/validate-catalog.yml"
---

# workflows-core — the bounded-run authority

Loaded when any plugin's copy of `scripts/bounded.py`, `scripts/tree-snapshot.py`, `scripts/run-folder.py` or `scripts/git-read.py`, any command, agent or reference file, or `.github/workflows/validate-catalog.yml` is read: a capped call can be written in any of those files, and CI holds the copies equal. Split out of `.claude/rules/workflows-core.md` to keep that file under 20,000 characters; repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

## Authority

`plugins/workflows-core/references/bounded-run.md` is the **single source of truth** for capping a call's run time: *The call*, its exit codes (124 a timeout), and the five plugins that each ship `scripts/bounded.py`. `workflows-core`, `dev-workflows`, `docs-workflows` and `product-workflows` also ship the same `scripts/tree-snapshot.py`, which reads a git work tree's uncommitted state (records, content fingerprints, whether `HEAD` holds each path) and compares two such reads, so a caller can tell what a step changed from what was already there. `workflows-core`, `dev-workflows`, `security-workflows` and `product-workflows` also ship the same `scripts/run-folder.py`, which keeps a command's run folder (`.claude/rules/workflows-core-run-folder.md`); a change to `workflows-core`'s copy is copied into every other in the same commit. All five ship the same `scripts/git-read.py`, the inert read that `workflows-core:read-only-repos` §9 states: `tree-snapshot.py`, `run-folder.py`, `dev-workflows`' `secret-scan.py` and `review-diff.py`, `security-workflows`' `register.py` and `product-workflows`' `proposal-record.py`, `evidence-check.py` and `architecture-harvest.py`, whose reads its other three architecture scripts use, and `docs-workflows`' `backlog-lines.py`, whose git `drift-compare.py` uses, and `key-discovery.py` load the copy beside them, and `dev-workflows`' `preload-context.sh` and `docs-workflows`' `changelog-owners-reminder.py` load their plugin's, so a change to it is copied into the other four in the same commit too. For each of these four scripts, CI fails a copy that differs from `workflows-core`'s, and a plugin that ships none while its commands, agents, references or skills call it, or while a file under its `scripts/` or `hooks/`, other than the script itself, names it. A command, agent or reference never writes a bare `timeout <N>s …`: macOS ships no `timeout` binary, and a call that fails there with `command not found` reads as "skip".
