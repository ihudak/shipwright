---
paths:
  - "plugins/docs-workflows/**"
  - "plugins/product-workflows/commands/epics.md"
  - "plugins/product-workflows/agents/epic-*.md"
  - "plugins/product-workflows/docs/commands/epics.md"
---

# docs-workflows — gate authorities

Loaded with `.claude/rules/docs-workflows.md`, whose `paths:` it shares. Split out of `.claude/rules/docs-workflows.md` to keep that file under 20,000 characters; the plugin's other rules are there and in `.claude/rules/docs-workflows-2.md`; repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

## Authorities

`plugins/docs-workflows/references/gate-ledger.md` is the **single source of truth** for verification-gate accounting — the six outcomes (`RAN` / `DEGRADED` / `FAILED` / `UNAVAILABLE` / `SKIPPED_BY_USER` / `NOT_APPLICABLE`), the rule that **no outcome is orchestrator-assignable to mean "I decided not to run this"**, the `/document` gate registry, `/docs-write`'s (§9) and `/docs-verify`'s (§10), the `UNAVAILABLE` conversion prompt, and the reviewer contract; its consumers are its own opening paragraph's.

`plugins/docs-workflows/references/repo-verification-gates.md` is the **single source of truth** for extracting a docs repo's own pre-PR checklist into the `repo_verification_gates` block — the heading patterns, what counts as checkable against the written files, and the augment-never-override rule; who applies it is its own opening paragraph's.

`plugins/docs-workflows/references/toolchain-preflight.md` is the **single source of truth** for the environment check a run makes before it writes its deliverables — the required tool set (§2, whose source 2 also defines how every Vale run in the plugin reads its configuration), the `toolchain` block with its tool→gate map (§4), the missing-tool prompt (§5: Cancel recommended, silence when everything resolves), and §3's choice of each tool's test by the shell and directory that will run it, which `/docs-serve`, `/document`'s render check and `docs-style-checker`'s third rung cite for their own tools. Its consumers, those that run no preflight among them, are its own opening paragraph's; `/docs-brand` runs none.

## The ledger-row invariant

Moved here from `.claude/rules/docs-workflows.md`'s *Key invariants for `/document` (keyed mode) and `/epics`*, where *docs flow* means keyed `/document`'s and *epics flow* `/epics`':

- (docs flow) Every gate in the `gate-ledger.md` registry appends its row **when the gate completes**; a missing row, an unconverted `UNAVAILABLE`, or an unattributed skip is a `doc-reviewer` BLOCKER
