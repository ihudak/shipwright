---
paths:
  - "plugins/product-workflows/**"
  - "plugins/dev-workflows/commands/design.md"
  - "plugins/dev-workflows/commands/ready.md"
  - "plugins/dev-workflows/commands/implement.md"
  - "plugins/docs-workflows/commands/release-notes.md"
  - "plugins/workflows-core/references/addressing.md"
  - "plugins/workflows-core/references/grilling-technique.md"
  - "plugins/workflows-core/references/prd-format.md"
---

# product-workflows — plugin facts, workflow map, agent callers

Loaded when a file under `plugins/product-workflows/` is read, or `/design`'s, `/ready`'s, `/implement`'s or `/release-notes`' command file, or `workflows-core:addressing`, `workflows-core:grilling-technique` or `workflows-core:prd-format` — the files outside the plugin that the PRD-creation flow's invariants bind. The map lines of `/create-ard`, `/harvest-decisions`, `/promote-decisions`, `/specify` and `/update-spec` are in `.claude/rules/product-workflows-2.md`. Repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

The BRD route's rules are in `.claude/rules/brd-route*.md` and `.claude/rules/prd-ground-verification.md`, the PRD-creation flow's invariants in `.claude/rules/product-workflows-prd-flow.md`, which shares this file's `paths:`; `CLAUDE.md`'s rules table says which file holds what.

## Plugin facts

The six-command BRD-to-PRD route (`/brd-intake` → `/brd-split` → `/prd-ground` → `/brd-split` → `/brd-interview` → `/brd-package` → `/brd-reconcile`, the second `/brd-split` running once per slice the first carved) grounds a customer's requirements document, settles it with them, and seeds the PRD, ARD and specification.

The two effort-proposal commands `/prd-proposal` and `/brd-proposal` price a graded requirement set in human hours — never money — and **gate nothing downstream**; which commands read a proposal, and its `priced-against` currency record, are `product-workflows:proposal-format`'s (its opening paragraphs, and §15).

**`brd-` names the route, not the folder kind, and `/prd-ground` is the only one of the six that leaves the route** — it also runs, optionally and ungated, on an idea-route PRD folder with no BRD anywhere in its ancestry, grounding that PRD's own `[AC#n]`/`[FR#n]` rows the same way it grounds a slice's `[BR#n]` rows on the BRD route. Four of the six route commands refuse a root outright (`/prd-ground`, `/brd-interview`, `/brd-package` and `/brd-reconcile`, each with its own `*_ROOT_LEVEL` stop), so "runs on a slice" is the wrong test for which one renames: `/brd-intake` and `/brd-split` are route commands that genuinely run at root, while interviewing, packaging and reconciling exist only because a customer handed over a BRD and will never run anywhere else — `/prd-ground` alone left the route, which is why it alone carries the `prd-` name.

`/epics`, `/create-prd`, and `/update-prd` all run `prose-style-checker` unconditionally as a non-gating quality pass, with no branch left for `prose-style` being absent.

## Docs tree

`product-workflows` carries 32 pages (`find plugins/product-workflows/docs -name '*.md' | wc -l`) — the four top-level pages `docs/README.md` (the index), `getting-started.md`, `workflow.md` and `roles-and-phases.md`, plus `brd-workflow.md`, 17 command pages under `docs/commands/` (`ls plugins/product-workflows/docs/commands | wc -l`) and 10 reference pages under `docs/reference/`, `glossary.md` among them.

## Workflow map

The `product-workflows` commands' lines of the family workflow map outside the BRD route, save those `.claude/rules/product-workflows-2.md` holds, and the caller lines of the agents `plugins/product-workflows/agents/` ships that the route does not own.

```
/epics               → [require-on-main: prd.md (EPICS_PRD_NOT_HANDED_OFF: land it, never /create-prd)] → [resolve-docs-grounding] → [ARD resolved: landing-order inversions — report-only, remedy /create-ard refine] → [require-on-main: PRD-level specification.md; upstream-check] → [multi-component-prereqs] → read the resolved folder → [docs-grounder] → [code-scanner×N (parallel, optional)] → [contract omissions — report-only, remedy /create-ard refine] → [no ARD set: confirm components] → [estimate each planned Epic's size] → writing (one target per Epic) → [count each Epic] → [prose-style-checker] → [doc-fixer] → [epic-reviewer@Opus] → [triage: verify each finding] → [doc-fixer] → [count every Epic once more] → [documentation + instructions agents] → [handoff-to-main: each epic.md + _coverage.md, on epics/] → [knowledge-base agent] → impl-maintenance → commit-artifacts   (conditions: `commands/epics.md`'s `## Phase` headings and *Invariants*)
/idea                → [walk every link read-only (product-workflows:linked-sources); past two levels / 12 pages / 6 images, the operator decides] → [figure-reader@Opus ×N (parallel, ≤10 per dispatch, cap 4)] → idea-reader → [docs-grounder (when $DOCS_PATH valid)] → [code-scanner×N (--ground-code, cap 4, broad-then-narrow)] → (embedded grilling) → write idea.md in its final folder (no relocation, D7) → vendor the sources read (markdown → `attachments/`, images → `design/idea-sources/` + its index) and repoint idea.md's links onto the copies → [handoff-to-main: idea.md + every vendored path] → impl-maintenance → commit-artifacts
/create-prd           → [require-on-main: idea.md; on the BRD route, the slice's decisions.md] → [lineage: idea route, capture idea.md; BRD route, upstream-check on decisions.md] → [docs-grounder] → (embedded grilling; a prior prd.md in the folder is archived to revisions/ before the first write) → [prd-reviewer@Opus] → write PRD → [on the BRD route, triage each gap the grill could not close by whose authority settles it; a customer-authority one becomes a new [AS#n] in decisions.md, roundless, which /brd-package already carries to the customer] → stamp its lineage (BRD route: capture decisions.md after that write) → [handoff-to-main: PRD, plus decisions.md on the BRD route] → impl-maintenance → commit-artifacts
/update-prd           → [resolve-address on the specs tree] → [lineage capture, never a grounding file; diff each recorded upstream, of the register its product records only] → [docs-grounder] → (embedded grilling, diffs against base; archive the base to revisions/ before the first write) → [prd-reviewer@Opus] → write canonical + stamp its lineage → [handoff-to-main: PRD] → impl-maintenance → commit-artifacts
/prd-proposal        → [require-on-main: prd.md] → [land every priced input: proposal-record.py land] → [resolve or grill the proposal profile] → [record input versions] → grade the readiness tier (1–4) → work packages → [ED#n] drivers → hours by [WP#n] and role → write proposal.md + proposal-brief.md (tier ≥ 2) → [pre-lint, minus its auto-link collision check] → [proposal-reviewer@Opus] → [triage] → [handoff-to-main] → impl-maintenance → commit-artifacts   (gates nothing downstream, as this file's effort-proposal paragraph says; conditions: `commands/prd-proposal.md`'s `## Phase` headings)
/brd-proposal        → [resolve a BRD- container; a PRD- or EPIC- folder is refused] → enumerate slices (the brd-link.md parent test) → each slice's currency by its priced-against record → the readiness walk → [require-on-main: each included slice's proposal.md] → [land, then record, the input versions] → roll up (umbrella effort, de-duplication, peak concurrency) → coverage from the root ledger → write proposal.md + proposal-brief.md → [pre-lint, minus its auto-link collision check] → [proposal-reviewer@Opus] → [triage] → [handoff-to-main] → impl-maintenance → commit-artifacts   (the umbrella is the end of this branch, not a phase in the build ladder; conditions: `commands/brd-proposal.md`'s `## Phase` headings)
                      └── epic-reviewer (product-workflows)          (used by /epics)
                      └── epic-writer (product-workflows)            (used by /epics)
                      └── prd-reviewer (product-workflows)           (used by /create-prd, /update-prd)
                      └── ard-reviewer (product-workflows)           (used by /create-ard)
                      └── threat-modeler (product-workflows)         (used by /create-ard)
                      └── spec-reviewer (product-workflows)          (used by /specify, /update-spec)
                      └── idea-reader (product-workflows)            (used by /idea)
                      └── figure-reader (product-workflows)          (used by /brd-intake, /idea)
                      └── proposal-reviewer (product-workflows)      (used by /prd-proposal, /brd-proposal)
```
