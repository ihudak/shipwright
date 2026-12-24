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

# BRD route — the route's tail map line

Loaded with `.claude/rules/brd-route.md`, whose `paths:` it shares and which it continues: the BRD route's tail map line, from `/create-prd` on a slice down the build ladder, split out to keep that file under 20,000 characters.

## Workflow map

```
 BRD route (tail)     → /create-prd <SLICE-KEY> [<SLICE-KEY> is the key of a PRD- slice folder /brd-split carved, never the root BRD- key — all three of these commands refuse a resolved BRD- container; no idea ladder; reads the slice's covered-here requirement rows, decisions.md and any prd-seed.md, and every such row is in the PRD, each story carrying a `Traces to:` line, or named as not there: prd-reviewer blocks on one that is neither; --full by default; grill restricted to gaps, a [VD#n]/[CD#n] never reopened; Phase 0 refusals that include a resolved `BRD-` container (structural, taken before any ledger row is read: a BRD is never the folder a PRD is authored in), a resolved `EPIC-` folder (`CREATE_PRD_EPIC_FOLDER`, structural too), then, slice-only, a `brd-link.md` naming no `parent:` (`CREATE_PRD_BRD_LINK_NO_PARENT`), a claimed ledger row still `unallocated`, or no `covered-here` row at all] → [prd-reviewer@Opus] → /create-ard <SLICE-KEY> [first the no-`parent:` stop (`CREATE_ARD_BRD_LINK_NO_PARENT`), then the slice's ledger tests, /create-prd's two, in a Phase 0 section of its own, on the slice — an Epic-level run's slice above it — refine and landed prd.md included (CREATE_ARD_BRD_UNALLOCATED, CREATE_ARD_BRD_NOT_ELIGIBLE); ard-seed.md; the PRD gate runs, and its absent branch architects from the slice folder where a slice that passed them holds no prd.md, and stops where it holds one gated absent (CREATE_ARD_PRD_NOT_HANDED_OFF)] → /specify <SLICE-KEY> [the same stop and tests first (SPECIFY_BRD_LINK_NO_PARENT, SPECIFY_BRD_UNALLOCATED, SPECIFY_BRD_NOT_ELIGIBLE); spec-seed.md + its derivation matrix; the same PRD gate, the same absent branch (SPECIFY_PRD_NOT_HANDED_OFF)] → then /epics, /design and /ready, **each of which resolves the same folder and needs no key minted anywhere else**. Each of the three adds `PRD`, `ARD` or `specification` to the `consumed_by` list of what it drew on and reports, by id, what at its own altitude is still `consumed_by: none`. **The three altitude seeds are written by nothing on the route** — `prd-seed.md`, `ard-seed.md` and `spec-seed.md` have exactly one creator, `/brd-intake --sort-existing`, a migration path for a package authored by hand before the route existed — so a reconciled BRD normally holds none and each consumer says so rather than reporting a gap. What actually carries every altitude is `decisions.md`, which all three read and filter by the `altitude` field, plus the grounding files (and, for `/specify`, the derivation matrix appended to `code-grounding.md`). The design's altitude-router table (§7.2 of the BRD-to-PRD workflow design spec, removed from the tree 2026-09-23 — `git show 62e791e8:docs/superpowers/specs/2026-08-29-brd-to-prd-workflow-design.md`) names a seed file per altitude; treat that as the unbuilt half of §7.2, not as a description of what runs, and do not write "routed to its seed" into any command — a reader sent after that file finds nothing and concludes the content was lost. The PRD's `key` (written by `/create-prd` on both routes), its provenance fields `brd_key`, `brd_parent` and `depends_on` (read by no build-ladder command), and the reserved `workitem_key` are `workflows-core:prd-format`'s (its provenance paragraph, *`key` is written by `/create-prd`* and *`workitem_key` is reserved*).
```
