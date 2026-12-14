---
paths:
  - "plugins/docs-workflows/**"
  - "plugins/product-workflows/commands/epics.md"
  - "plugins/product-workflows/agents/epic-*.md"
  - "plugins/product-workflows/docs/commands/epics.md"
---

# docs-workflows — workflow map, agent callers

Loaded with `.claude/rules/docs-workflows.md`, whose `paths:` it shares and which it continues: its workflow map and its agents' caller lines, split out to keep that file under 20,000 characters.

## Workflow map

The `docs-workflows` commands' lines of the family workflow map, and the caller lines of this plugin's agents that have one (`diff-summarizer`, `doc-writer` and `release-notes-writer` have no tree line); the plugin's other map lines are in the files `.claude/rules/docs-workflows.md`'s split paragraph itemises.

```
/document (direct)   → [docs-style-checker] → [doc-fixer] → impl-maintenance → commit-artifacts   (with no PRD folder — the ordinary case, this mode taking no address — its cost and feedback land under $SPECS_PATH/documentation/<docs-repo-slug>/ for the repository it edited, ahead of pending — D19; report-only if misrooted)
/docs-profile        → [resolve-docs-repo (signal-positive)] → scans docs repo → writes/refreshes .dev-workflows/docs-profile.yml + CLAUDE.md guidance → commit + PR draft → [standalone: push + gh pr create on Push]
/docs-init           → [resolve-scaffold-target — the *inverted* ladder: a $DOCS_PATH carrying a docs signal is a stop, not a match (D23)] → [source repos + toolchain preflight] → branch → scaffold the tree (a stub in every section; public + internal build over one content root; nav generated from frontmatter order) → Vale + seeded vocabulary → [/docs-brand --inline, unless --no-brand] → write .dev-workflows/docs-profile.yml → verify (public build, internal build, vale, the output-level visibility gate — a failure is reported and left unfixed) → [docs-scaffold-reviewer@Opus] → [triage: verify each finding; the orchestrator applies survivors — no fixer and no re-review (D25)] → commit + PR draft → [push + gh pr create on Push; never merges] → impl-maintenance → commit-artifacts   (its cost and feedback land under $SPECS_PATH/documentation/<docs-repo-slug>/, ahead of pending, because this run has no PRD and never will — D19; report-only if misrooted)
/docs-brand          → [resolve-docs-repo (signal-positive) + resolve the code repo to extract from] → extract colour by fixed precedence (Tailwind, CSS custom properties, MUI, web-app manifest, SCSS/LESS) → extract logo by fixed search order → print every value with its file and line → confirm (never applies silently) → [contrast check against the WCAG 2.2 SC 1.4.3 / 1.4.11 threshold pair — D24] → branch → apply → [docs-scaffold-reviewer@Opus] → [triage; orchestrator applies survivors] → commit + PR draft → [push + gh pr create on Push; never merges] → impl-maintenance → commit-artifacts   (--inline from /docs-init runs none of the branch/review/finish/emitter tail: its diff and its contrast finding go into that command's single review and single PR — and any stop or Cancel under --inline returns "no branding applied: <reason>", on which /docs-init continues as if --no-brand rather than aborting the scaffold; it validates the EFFECTIVE theme, following INHERIT, and writes theme/extra_css only into the config that inherits nothing)
/document (keyed)    → [document-lineage upstream-check per unit, Phase 0 — reported beside the discrepancies, never asks or records] → [no implementation.md block in scope (Phase 0 step 3a): the repositories question if needed, the commit scan and, none found, the nothing-built question — Stop recommended, no ledger row] → read the resolved PRD folder, and the `_conformance.md` records in scope from the working tree, as data (a malformed or unreadable one a ⚠ line, then absent) → [diff-summarizer×N (parallel)] → [doc-location-finder] → [doc-planner: each warning's `requirement`, VERIFIED ones included] → [discrepancy-escalation (Phase 5.8): step 0 takes, as source-truth §7.8 says, the decision an open conformance entry holds on a still-flagged warning it matches by exact identity, and counts each record's commits since (`git rev-list --count`), asking nothing; the rest asked] → writing → [scaffold-tree §4's regenerate where every builds[] config carries the generated block, before the commit] → [docs-style-checker, which always also runs prose-style-checker — complementary / FALLBACK / SOLE] → [doc-fixer] → [doc-reviewer] → [triage: verify each finding] → [doc-fixer] → impl-maintenance → [regenerate again where a fixer edited a page] → commit-artifacts   (Phase 0 hint: prefers ${DOCS_PATH:-/workspace/docs} as a docs-repo discovery hint — write-target only, no docs-grounder consumption)
                      └── doc-reviewer (docs-workflows)         (used by /document keyed mode, /docs-write and /docs-verify)
                      └── doc-location-finder (docs-workflows)  (used by /document keyed mode and /docs-write)
                      └── doc-planner (docs-workflows)          (used by /document keyed mode)
                      └── docs-style-checker (docs-workflows)   (used by /document, both modes, /docs-write and /docs-verify)
                      └── docs-scaffold-reviewer (docs-workflows) (used by /docs-init, and by /docs-brand on its standalone path — an --inline /docs-brand contributes to its caller's review instead of running a second one)
```
