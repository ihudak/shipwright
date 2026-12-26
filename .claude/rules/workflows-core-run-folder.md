---
paths:
  - "plugins/*/scripts/run-folder.py"
  - "plugins/*/commands/*.md"
  - "plugins/*/agents/*.md"
  - "plugins/*/references/**"
---

# workflows-core — the run-folder authority

Loaded when any plugin's copy of `scripts/run-folder.py`, or any command, agent or reference file, is read: a command that keeps a run folder can be written in any plugin, and an agent it dispatches can be handed the path to write its result to. Kept in a file of its own so that `.claude/rules/workflows-core.md` stays under 20,000 characters; repo-wide rules are in `CLAUDE.md`; the design is `docs/superpowers/specs/2026-11-24-run-folder-design.md`.

## Authority

`plugins/workflows-core/references/run-folder.md` is the **single source of truth** for a command's run folder, through its entry points `open-run`, `run-dispatch`, `run-writer`, `run-gate`, `run-effect`, `changed-agents`, `run-stop-line` and `close-run`: a command cites it and never restates it, and its scope, consumer recipe and script call are its opening and §1. Each plugin that calls `scripts/run-folder.py` ships a copy equal to `workflows-core`'s, which CI checks (the copied-scripts rule, `.claude/rules/workflows-core-bounded-run.md`). **`/dev-workflows:implement` is not a consumer**: it resumes by `dev-workflows`' `scripts/run-state.py`, never mixed with `run-folder.py`, and neither script is ever called by the other's name. **`/product-workflows:brd-split` makes the script's calls itself**, for the list of children *Ground now* still has to ground, and runs no entry point; what its `after-end` fact does is in `.claude/rules/workflows-core-after-compaction.md`. **`/dev-workflows:fix` keeps neither**: it resumes no stopped run (`.claude/rules/dev-workflows-fix.md`).

## Invariants

`run-folder.md` states each invariant a change must keep: a run never fails because of its folder (§2, exit 2 and every exit it does not name), exit 9 stops it writing nothing (§1 *The owner* and `.lock`, §2), a saved result is reused only under its recorded fingerprint and completion, read from the file its record names (`run-dispatch`; each dispatch names a result file of its own because a path fixed per id let an agent still running for an earlier dispatch overwrite the new owner's file, which `done` then recorded under the new fingerprint), a writer goes through `run-writer`, never `run-dispatch`, the run's own edits take `tree-note` and a revert redoes its unit whole (`run-writer`, §7), an agent's inline return is copied out of its own transcript or refused, never guessed (`run-dispatch` step 4; `last_return`, which passes over what an agent wrote after its report), generated content is `put` and read back (§5), a text's here-document ends on the session's own delimiter (§1, *A text in a here-document*; a fixed word let a line of another author's text end it, the shell running the rest), and an agent's file comes from its own plugin's root or the `agent-file` skill (`run-dispatch`, *the agent*). In review, look first for an input that does not name by version every external thing its agent reads (`run-dispatch`, *the input*): a missing version is the likeliest defect.
