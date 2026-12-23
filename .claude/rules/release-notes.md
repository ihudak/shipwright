---
paths:
  - "plugins/docs-workflows/commands/release-notes.md"
  - "plugins/docs-workflows/agents/release-notes-writer.md"
  - "plugins/docs-workflows/references/release-note-types.md"
  - "plugins/docs-workflows/docs/commands/release-notes.md"
---

# docs-workflows — `/release-notes`

Loaded when `/release-notes`' command file or docs page is read, `release-notes-writer`, or `docs-workflows:release-note-types`. Split out of `.claude/rules/docs-workflows.md` to keep that file under 20,000 characters; the plugin's other rules are there and in `.claude/rules/docs-workflows-2.md`.

## Authority

`plugins/docs-workflows/references/release-note-types.md` is the **single source of truth** for the release-note section map and scope comment (§1), the per-section draft shape and prose rules (§3, §4), the deprecation note (§5), the effective-version rule and the rule for a state the release starts from (§6), Change Type sourcing (§7) and the wording of a claim a `/dev-workflows:conformance` entry settled (§8, citing `workflows-core:source-truth` §7.8); its opening paragraph names its consumer, `release-notes-writer`, and how `/release-notes` cites it.

## Workflow map

```
/release-notes       → [document-lineage upstream-check per unit, Phase 0, shown before the diff-grounding question — reported, never asks or records] → [run_phase and the `_conformance.md` records in scope, Phase 0 — the stage picks the diff-grounding array, the diffs recommended on a dev run] → read the resolved PRD folder's `prd.md`, and on an Epic address that Epic's documents, as `<default-ref>` holds them (a `Landed copy:` line each the working tree holds that is not there or differs, never a stop) — save `prd.md` where HEAD is the PRD's own unmerged `prd/` branch (its name in the branch class first, then `workflows-core:specs-repo-git` §3.5's `branch-key` and `branch-merged`), read as HEAD's commit holds it, never the working copy: `workflows-core:phase-handoff` §5 rule 2's exception → [each record's open entries, diff grounding on or off — never asked, never re-checked as a discrepancy] → [diff-summarizer×N (parallel, optional)] → [docs-grounder] → [release-notes-writer: resolve destination + shape per destination + source the **Category:** label + detect deprecation + resolve a breaking note's later effective release] → [prose-style-checker → prose-fixer (optional), on a scratch copy, the checker handed the specs repository as the repo whose house-style rules apply] → append the draft to the PRD folder's release-notes.md, under its version and Change Type section, never rewriting an earlier section (destination-shaped Summary; yours to paste wherever release notes are published) → [handoff-to-main: the draft, `prd/` prefix] → impl-maintenance → commit-artifacts
```

## Invariants

### Key invariants for `/release-notes`

- **Zero direct API calls** — the command's *Invariants*, second bullet: its only `gh` calls are key discovery's and Phase 8's handoff's, and it has no forge URL to resolve, every resolution running against clones under `$REPOS_PATH` (Phases 3 and 4).
- The draft is the **authored body only** — no key, issue ID, PR link, `Change type:` line or `{{#internal-note}}` block (the command's *Invariants*; `release-note-types.md` §1, §3).
- The **Category:** label and the Change Type's sourcing and confirmation — the command's *Invariants*; `release-note-types.md` §7.
- Exactly ONE Summary, shaped per its destination, naming a release version only where the heading cannot, and never in a title — the command's *Invariants*; `release-note-types.md` §4 and §6; `release-notes-writer`.
- The run has **no worthiness gate**, and that is a retirement rather than an omission: `relevant_for_release_notes` is retired from `workflows-core:prd-format`, no command reads it, and a value left in an existing PRD is inert ([why](../../docs/maintainers/rationale.md#release-notes-worthiness)). The command refuses only on its address and on what that address needs — its Phase 0 step 1's stops, on the address and then on the folder it resolves to — and its *Invariants* say no content state makes it refuse to draft.
- A deprecation note and its `deprecation_eol` gap — the command's *Invariants*; `release-note-types.md` §5.
- NEVER writes into a docs repo; the draft is appended to `release-notes.md` in the resolved PRD folder — the command's *Invariants*.
- Light gate only — the command's *Invariants* (*Light gate only*, the one `prd/` deliverable branch, and what commits the draft) and Phase 7's closing paragraph (the style check skipped only on the user's own answer); the draft's handoff is advisory class (`workflows-core:phase-handoff` §4.0).
- Phase 8 writes the run's `run_phase` into the draft's scope comment as its second line, `stage: pm` or `stage: dev`, and after it `at: <started_at>`, the instant the run started, which Phase 0 takes right after `strip-run-flags` (`release-note-types.md` §1) — no `at:` line where the run no longer holds that value verbatim, never a new reading of the clock; neither bounds anything: the boundary rules read the first line and the `read:` lines alone. `/dev-workflows:ready` reads both — from the PRD folder's `release-notes.md` on `<default-ref>`, never the working tree — as one of *Release Preparation*'s two signals, counting only a draft whose comment says `stage: dev`, and holding where at least one such draft has no `implementation.md` block in the PRD's tree later than it: by instant where both carry one, else by the first line's date; a draft with no `stage:` line, every one appended before `docs-workflows` 1.37.0, counts for no stage, and one appended before 1.39.0 carries no `at:` unless a hand edit put one there. `dev-workflows` cannot load `release-note-types`, so `/ready` Phase 1 step 2c states the form it reads, and §1 names `/ready` among the comment's readers: a change to the `stage:` line, the `at:` line or the first line's date is a change to `/ready` too; and §1 names `/docs-workflows:docs-write` among the readers of the file's outline and of both comment openings, which `backlog-lines.py release-drafts` reads at the specs default branch for a `release` unit's page: a change to either is a change to that script too, whose `--selftest` reads them from §1
- Diff grounding is opt-in, recommended on a dev-stage run — Phase 0's `run_phase`, Phase 1's array, and Phase 2's plan and Phase 8's report, which say how a dev-stage run that declines it checked its claims.
- With diff grounding on or off, every `_conformance.md` in scope is read from the working tree — one `workflows-core:source-truth` §7.8's *The copy read* finds malformed set aside with a ⚠ line, as an unreadable one is — and its open entries, taken as §7.8 says, shape the draft per `release-note-types.md` §8, the decision a person recorded on each followed and never asked again. `docs-workflows` cannot load `dev-workflows:conformance-format`, so the command states the fields it reads, in Phase 0 and Phase 3, and that reference's §6 names it among its readers: a change to those fields is a change to `/release-notes` too
