---
paths:
  - "plugins/dev-workflows/**"
---

# dev-workflows — the bug-diagnosis, install-time-code and code-handoff authorities

Loaded with `.claude/rules/dev-workflows.md`, whose `paths:` it shares. Split out of `.claude/rules/dev-workflows.md` to keep that file under 20,000 characters; the plugin's other rules are there; repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

## Authorities

`plugins/dev-workflows/references/bug-diagnosis.md` is the **single source of truth** for the bug-diagnosis discipline: its opening names its consumers (`/implement` Phase 2B, `risk-planner` on `task_shape: bug`, `code-writer` on `scratch_checkout: HEAD`, `/fix` Phases 1b and 7), and its *When a run may happen — the review gate* says which run falls on which side of the review gate and whose it is. It pairs with `/implement`'s spec/design-conformance ("converge") check — `code-review`'s conditional 10th dimension, tracing in-scope `[Uxx]`/`[ACxx]`/`[TCxx]` against shipped code.

`plugins/dev-workflows/references/install-time-code.md` is the **single source of truth** for how this plugin installs a dependency without its install-time code; check 21 holds the install references to it.

`plugins/dev-workflows/references/code-handoff.md` is the **single source of truth** for the **code** repo's own git finish, the `finish-code-branch` entry point (§2), whose move onto the base (§2.8.1) `/implement` (Phase 1.4 step 2), `/fix` (Phase 3), `/upgrade` (Phase 0.5) and `/vuln` (Step 1.5) each make first, so the base it offers to branch from is the base its pull request targets, and for how one unit's uncommitted edits are undone (§6); the rest of what it owns is its own headings. Its one structural divergence from `phase-handoff.md` is that **the commit is prompt-free** (§1 rule 5), only the push and the pull request sitting behind consent, and §2.2's secret scan, on a possible secret it cannot dismiss, the one prompt before a commit; and **it is the only git reference that stages at repository scope**, deliberately (§1, *Where this reference deliberately differs from its siblings*) — §1 gives the reason for each, lest a reader "correct" either. Its §2.3 subject follows the family's own convention (`workflows-core:implementation-format` §3), which is where it diverges from the edition it was ported from. Consumed by the four commands that branch a code repo and write into it: `/implement` (Phase 4.6), `/fix` (Phase 8), `/vuln` (Step 3.9, once per CVE), and `/upgrade` (step 6.5 commit per component + step 7.5 push/PR once per batch); `/vuln` and `/upgrade` also take §6.1's snapshot per unit and act on §6.3, and `vuln-fixer` and `upgrade-executor` run §6.2's revert; `/fix` takes §6.1's snapshot once, before its first edit (its Phase 4), and its orchestrator runs §6.2's revert on either of its *When a fix is not small* stops, dispatching no agent that runs it (§4 item 5, §6). It never touches `$SPECS_PATH` or a docs repo. The single typed opt-out is `--no-commit` on `/implement`, `/fix` and `/upgrade`; `/vuln` has none.
