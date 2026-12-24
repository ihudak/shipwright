---
paths:
  - "plugins/product-workflows/**"
  - "plugins/dev-workflows/commands/design.md"
  - "plugins/dev-workflows/commands/ready.md"
  - "plugins/dev-workflows/commands/implement.md"
  - "plugins/dev-workflows/commands/conformance.md"
  - "plugins/dev-workflows/commands/fix.md"
  - "plugins/workflows-core/references/addressing.md"
  - "plugins/workflows-core/references/cost-emission.md"
  - "plugins/workflows-core/commands/frames.md"
  - "plugins/docs-workflows/commands/document.md"
  - "plugins/docs-workflows/commands/release-notes.md"
  - "plugins/security-workflows/commands/scan.md"
---

# BRD route — the re-cut

Loaded with `.claude/rules/brd-route.md`, whose `paths:` it shares, and split out of it to keep that file under 20,000 characters. Repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

## Invariants

- **The re-cut is the one place `/brd-split` re-allocates a row that already carries a fate by the owner's choice**: on a fully-allocated root carrying an `<instruction>`, a row the root's own ledger reads `deferred-to: <the root>`, or one it reads `covered-by: <A>` and A's own ledger `deferred-to: <A>`, may move to an uninterviewed slice, a new one included. (Phase 4.5's removal repair also rewrites fated rows — a removed child's `covered-by` — but that is the key repair a removal forces, not a re-allocation.) `product-workflows:coverage-ledger-format` §3.2 is the authority — the precondition, the receiver test and *What this does not relax* — and the rule is changed there. **Its readers are not a set a glob expresses, so no recipe stands here.** Sweep a §3.2 change from §3.2's own citations across `plugins/`, never from a command-name pattern. ([why](../../docs/maintainers/rationale.md#brd-recut-readers))
