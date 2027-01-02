---
paths:
  - "plugins/workflows-core/**"
  - "plugins/*/commands/*.md"
  - "plugins/*/agents/*.md"
---

# workflows-core — the model-routing authority and its callers

Loaded with `.claude/rules/workflows-core.md`, whose `paths:` it shares: the callers below change when a command or agent in another plugin does. Split out of `.claude/rules/workflows-core.md` to keep that file under 20,000 characters; repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

## Model routing reference

`plugins/workflows-core/references/model-routing/classification.md` is the
**single source of truth** for:

- Task complexity classification (`SIMPLE` / `MODERATE` / `SIGNIFICANT` /
  `HIGH-RISK`)
- The model fallback chain (Opus 5.6 → 5.5 → 5 → 4.8 → 4.7 → 4.6 → Sonnet 5.6 → Sonnet 5.5 → Sonnet 5 → Sonnet 4.6 → Sonnet 4.5)
- The mandatory Opus code-review checklist
- The `model_routing` YAML handoff block shared between commands and agents
- §4's third coding-model clause, `/implement`'s `HIGH-RISK` Fable escalation — its conditions are §4's; it reads run-state `fable_escalation.choice`, and `run-flags` §8 is its setting. The record is `/implement`'s to write, in three places only: `## The Fable escalation guard`, before a `HIGH-RISK` `code-writer` or `review-fixer` dispatch while no choice is recorded; its fallback, the one retry on the unescalated model of an escalated dispatch that fails outright before any escalated step group came back readable; and its resume (*On a resume*, *After `init --resume`*) — `run-state.py`'s `init` and `load` put only the null default there, `load` in a file an earlier release wrote without the key. A security-finding run — a `[SEC#n]` in its task description or Phase 1 tasks, a non-empty `patches`, or a task description it cannot read — is never escalated, nor is a run Fable is unreachable from; `--enforce-model` (§10) overrides the clause, and a Fable or Mythos session codes on its own model
- The `phase: verify-resume` protocol for review-gated verification
- The large-input scan fan-out policy (§8): the input-shape trigger, the `resolved-folder read → parallel code-scanner (cap 4) → Opus synthesis` pattern, the SIGNIFICANT floor it imposes, and §8.5's opt-in seeded second round with its rule that an unresolved theme is named, never flattened into a gap ([why](../../docs/maintainers/rationale.md#model-routing-fan-out))
- `defect-reporter`'s tier under `--skip-feedback`: the §2.1 Sonnet chain (`defect_model`) ([why](../../docs/maintainers/rationale.md#defect-reporter-tier))
- §10, the enforced model (`run_flags.enforced_model`, `workflows-core:run-flags`)

## Model routing callers

Thirty-eight commands invoke the `workflows-core:model-routing` skill (`grep -l 'workflows-core:model-routing' plugins/*/commands/*.md | wc -l`) and must load and follow `plugins/workflows-core/references/model-routing/classification.md` at the start of every invocation — all seven of `dev-workflows`'s, nineteen of `product-workflows`'s twenty, ten of `docs-workflows`'s eleven, `workflows-core`'s own `/frames` and `security-workflows`' one, the recipe naming each. The remaining commands (`/docs-serve`, `/harvest-decisions`, `/feedback`, `/prompt`, `/prompt-brainstorm`, `/prompt-grill-me`, `/statusline`, `/diagnose-session`, `/after-merge`, `/epic-report`, `/answer-recommended`, `/watchbill`, `/project` — one of `docs-workflows`'s eleven, one of `product-workflows`'s twenty and eleven of `workflows-core`'s twelve) are exempt — `/docs-serve` starts a process and reports a URL, with no task to classify, `/harvest-decisions` runs a bundled script with no model judgement, `/after-merge`, `/epic-report`, `/answer-recommended`, `/watchbill` and `/project` run one and dispatch no agent, `/diagnose-session`'s `session-analyst` is pinned by its own frontmatter, and `/feedback` names `model-routing` only as one of its friction categories, which is not a load. An agent that reads a field of the `model_routing` block receives it in its prompt — its handoff file declares the input, and §4's list is the authority; every other agent is sent none and has its tier pinned by its own frontmatter or by the dispatch's `model:` argument. No agent re-reads it for routing; `code-review`, `code-writer` and `risk-planner` load it for its criteria, `code-writer` for §1.1's triggers alone (`grep -ln 'args: "model-routing' plugins/*/agents/*.md` returns the three).
