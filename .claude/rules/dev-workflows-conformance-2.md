---
paths:
  - "plugins/dev-workflows/**"
---

# dev-workflows — the readers of `/conformance`'s record, `/ready`'s optional rung, and `/implement`'s gate on its unit's documents

Loaded with `.claude/rules/dev-workflows-conformance.md`, whose `paths:` it shares and which it continues: the readers of `/conformance`'s record, `/ready`'s optional rung and `/implement`'s gate on its unit's specification and design, split out to keep that file under 20,000 characters.

## The record's readers

`dev-workflows:conformance-format` §6 names the readers of `_conformance.md` and what each reads — `/conformance`'s own later runs (§5), `/implement`'s and `/fix`'s follow-up read-back, `/ready`, `/product-workflows:create-ard` (`.claude/rules/threat-model-2.md` invariant 11), `/document`, `/release-notes` and `workflows-core:session-hygiene` §1's resume pointer — so a change to a field one reads, or to what a status or flag means (§4), is a change to that reader too.

## /ready and the optional rung

- `/ready` decides the PRD ladder's one optional rung, *Delivery verified (optional)* (`workflow-states.md`, *An optional rung*), from the PRD folder's `_conformance.md` and the PRD tree's `implementation.md` blocks, on a PRD- and an Epic-level run alike (Phase 1 step 2b): the record read from `<default-ref>` by `git show`, never the working tree, and gated by no `require-on-main`, so an unmerged or missing record is neither row D/E's finding nor row F's coverage gap. A record passing that step's seven conditions — the sixth, no block later than it, by instant if both carry one, else by date, a same-day block then not counted; the seventh, no open threat and no threats not traced on its `Threats:` line — lifts a PRD derived at *Implementation* to the rung; any other PRD passes it over — never a straddle, never a finding, never asked about — and keeps the phase the mandatory rungs give it, with its `Delivery:` line as a note (`not verified — <reason>` where the record does not settle the rung) that never caps or lowers the verdict. Where the PRD is at *Implementation* or later and delivery is not verified, the Next step adds `PE → /dev-workflows:conformance <PRD>`, whatever the verdict. `--claimed` names the rung with or without its `(optional)` suffix at PRD altitude; at Epic altitude, whose ladder has no such rung, either spelling is re-prompted
- **The seventh condition reads the record's `Threats:` line as data, and fails closed on one it cannot read.** Only the header's lines, before the record's first `## ` heading, are read, a line opening `- **Threats:**` matched whole against `conformance-format` §2's two patterns, `[0-9]` in each, its `not read:` tail never parsed. A record with no such line passes — the line stands only where the run had threat input, so its absence is the normal case, unlike the coverage lines', and a record written before threats were traced has none — save one holding a `## Threats` section with no `Threats:` line, since the run writes the section only beside the line. `not traced — update workflows-core` fails, as does an `open` count above zero; more than one such line, one matching neither pattern, or a `## Threats` section with no `Threats:` line fails with `threats line unreadable`. No other count holds the rung — `unanswered`, `review due` and `stale` are no delivery fact — and no text of the line reaches the `Delivery:` reason but its matched `open` count

## `/implement`'s gate on its unit's specification and design

- **A fresh keyed `/implement` stops where its unit has no `specification.md` or `design.md` on the default branch**, and `/implement <PRD>` lists only units with both (`/dev-workflows:implement`'s invariant *ALWAYS gate the unit's `specification.md` and then its `design.md`*; Phase 0, *Gate the unit's specification and design*, *The listing test*, *Each Epic left out is counted and named* and *Epic folders, and one unit left*; `phase-handoff` §3.4's `/implement` row, which records the decision). ([why](../../docs/maintainers/rationale.md#ladder-order))
