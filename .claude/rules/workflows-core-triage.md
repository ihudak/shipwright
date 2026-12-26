---
paths:
  - "plugins/workflows-core/**"
  - "plugins/*/commands/*.md"
  - "plugins/*/agents/*.md"
---

# workflows-core — the finding-triage authority

Loaded with `.claude/rules/workflows-core.md`, whose `paths:` it shares. Split out of `.claude/rules/workflows-core.md` to keep that file under 20,000 characters; repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

## Authority

`plugins/workflows-core/references/finding-triage.md` is the **single source of truth** for the step between a reviewer's findings and a fixer's edits — run by the **orchestrator**, never by the fixer, because a dismissal must not sit at a weaker station than the Opus reviewer that produced the finding. It owns the attachment rule (*When this runs*, whose table names every reviewer → fixer path, the callers whose orchestrator is the fixer, and the style-checker path it never covers), the step, the patch gate, the reporting contract, the disposition when triage empties the survivor set or leaves a `BLOCK` no survivor supports, and § On re-review, its *A capped review loop* among them. Consumed by `/implement`, `/fix`, `/vuln`, `/upgrade`, `/document` (keyed mode), `/epics`, `/docs-init`, `/docs-brand` (standalone — an `--inline` run's diff is triaged inside `/docs-init`'s), `/docs-audit`, `/docs-write`, `/docs-verify`, `/prd-proposal` and `/brd-proposal`, and by `review-fixer` and `doc-fixer` for the patch gate; `docs-scaffold-reviewer`, `docs-audit-reviewer` and `proposal-reviewer` say their caller triages what they return without citing it, since they apply none of it; and `/conformance` cites its verification step, which its Phase 3 re-check of each `partial`, `missing` and `contradicts` tracer verdict follows, as does its re-read of a `satisfied` that the record on file or a note speaks against, and of each threat mitigation it would take as satisfied, whatever its tracer returned — which confirms that the lines exist and reach the check, not that they run in production — with no fixer to attach to. Re-derive the set with `grep -lE 'workflows-core:finding-triage|args: "finding-triage|reference-parts/finding-triage' plugins/*/commands/*.md plugins/*/agents/*.md`, which returns exactly the commands and agents named here as consuming or citing it; the bare name matches every file carrying the load-by-part paragraph too, which lists it. ([why](../../docs/maintainers/rationale.md#recipe-returns-wrong-answer))

The live runs behind the review rules of `workflows-core:escalation-rules` and the overlap kinds of `workflows-core:grilling-technique` are kept out of both, which nearly every run loads ([why](../../docs/maintainers/rationale.md#question-and-review-rules)).
