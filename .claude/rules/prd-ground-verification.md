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

# `/prd-ground` — blind verification, and the evidence check before Phase 8 writes

Loaded with `.claude/rules/brd-route.md`, whose `paths:` it shares, and split out of it to keep that file under 20,000 characters. Repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

## Invariants

- **`/prd-ground`'s verification is blind by construction, batched, and never weakened per finding.** The derive dispatch carries a finding's premise and source and never its `verdict`, `evidence`, `control` or `cites` (`workflows-core:grounding-format` §8) — a `[DG#n]` batch's claim list, in the claim-list files its dispatches name (attached where the run folder is open), is premise: the requirements' ids and text, and no finding's answer; a batch's composition never depends on a finding's answer; and every finding in Phase 7's verification set gets its own Opus re-derivation on every run — no cheaper tier, no sample, no repository-scope finding standing in for the ones under it, and no outcome carried forward from an earlier run (what counts as one is *An earlier session of this run is not an earlier run*, below); an on-file finding this run could not verify keeps the outcome it had and is reported as not verified by this run — it is never reported as verified — and an own-run one stops the run. The cap of 25 findings a batch is set in Phase 7, *Batches*, and its copies change with it; the rationale lists them. Read the rationale before proposing any of those as a saving. ([why](../../docs/maintainers/rationale.md#verifier-blind-batched))
- **The comparison judges the blind result and never revises it** (`agents/grounding-verifier.md` steps 5 and 6; `commands/prd-ground.md` Phase 7, *Blind evidence the comparison found false*, *Which entries are disputable*, *The second opinion* and *Settling*). It returns `own_verdict`, `own_evidence` and `own_control` exactly as the derive dispatch gave them, and says what it doubts beside them, in `blind_disputed` and `blind_false_evidence`; what a doubt costs is Phase 7's. No step lets the comparison choose a verdict. A change that has compare drop, rewrite or add a blind evidence entry, or settle a dispute itself, undoes the blindness the invariant above builds. ([why](../../docs/maintainers/rationale.md#verifier-blind-batched))
- **An earlier session of this run is not an earlier run** (`docs/superpowers/specs/2026-11-24-run-folder-design.md`, D14). A run lasts from its first start until it finishes or the user chooses *Start over*, so a session that resumes a stopped `/prd-ground` from its run folder continues the same run, and reuses this run's own saved `mode: derive` and `mode: compare` results wherever their fingerprints still match (`commands/prd-ground.md` Phase 5, *Saved dispatches*). A saved verifier result whose agent file or model has changed since is redone, save one the user keeps by answering *Resume and keep them*, where its dispatch comes again with the same input (`workflows-core:run-folder`, `changed-agents`), and never kept where it was written below Opus (Phase 2, `This command's own rule withholds *keep*`). *Start over* deletes the run folder, and a run that finishes removes it, so no earlier run's outcome is ever reused. Where the run keeps a folder, every derive dispatch runs in its `blind` area, apart from every grounder's result, and `grounding-verifier` in derive mode reads nothing under the run folder but the claim-list files its dispatch attaches, and writes only its own `result_path` file and its temporary file; a compare dispatch alone is handed its input by path (`run-dispatch` step 3 gives none in `blind`). A change that reuses a verifier result across *Start over* or from another run, that puts a derive dispatch's input file or result where a grounder's lies, or that lets a derive dispatch read any other file under the run folder, breaks the first invariant here. ([why](../../docs/maintainers/rationale.md#verifier-blind-batched))
- **A cited place that is not there is left out of what Phase 8 writes, and never stops the run** (`commands/prd-ground.md` Phase 8, point 5; `scripts/evidence-check.py`; `workflows-core:grounding-format` §2, *A cited place that is not there is never written*). A change that writes a miss, writes a `contradict` or an `extend` on a block with no place it cites there, writes again a verdict a failed or missing control forced off, or makes a miss or a failed check stop the run, breaks this. ([why](../../docs/maintainers/rationale.md#evidence-check))
