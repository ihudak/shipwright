---
paths:
  - "plugins/*/.claude-plugin/plugin.json"
  - ".claude-plugin/marketplace.json"
  - "plugins/*/CHANGELOG.md"
---

# Plugin updates — which plugins to update together (continued, 1.109.10)

This file continues `.claude/rules/plugin-updates-coupling.md`, whose `paths:` it shares and whose rules bind it: the bullet for `workflows-core` 1.109.10 — with `product-workflows` 3.98.6 — moved here on 2026-12-11, when that file took the bullet for `workflows-core` 1.110.0, on its own: with it kept there that file would have been 20,479 characters, measured as `scripts/validate-catalog.py` measures a rules file, Python's `len` of its text. New bullets go to `plugin-updates-coupling.md`.

## Releases to update together

- **Update `workflows-core` 1.109.10 with `product-workflows` 3.98.6**: no run breaks in either direction. Beside 1.109.9, 3.98.6's `/brd-package`, `/brd-interview`, `/brd-reconcile`, `/brd-split`, `/prd-ground` and `/create-prd` read the BRD route's consumed deliverables as `<default-ref>` holds them, its `/brd-interview` and `/brd-reconcile` gate the grounding and its `/brd-split` the design findings where `design/` holds no frame set, and its `/brd-reconcile` gates the question set, the register, the round records and the ledger at its Phase 0 step 6d, while 1.109.9's `phase-handoff` §5 rule 2 names none of those reads, its §3.4 holds none of those gates' rows, and its §4.0 rows say review mode and every slice's `/brd-interview` read the question set, and `/brd-package` ships the parent's defect log, from the worktree — an omission and statements at odds, the commands' own text deciding what each run does: wording. Update `workflows-core`. The reverse states false reads: beside 3.98.5 or earlier, 1.109.10's §5 rule 2, §3.4 and §4.0 say those commands read only what landed, that `/brd-interview` and `/brd-reconcile` gate the grounding, `/brd-split` the design findings, and `/brd-reconcile` the four, while the older commands read the working tree and write ungated — the defect 3.98.6 fixes, no worse. Update both. Each carries every earlier release of its own line, so the earlier bullets apply to this pair too, the 1.109.9 bullet, now in `.claude/rules/plugin-updates-coupling-history-10.md`, among them. `dev-workflows`, `docs-workflows` and `security-workflows` need neither release, nor they it.
