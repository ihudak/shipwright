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

# product-workflows — the PRD-creation flow's invariants

Loaded with `.claude/rules/product-workflows.md`, whose `paths:` it shares, and split out of it to keep that file under 20,000 characters. Repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

## Invariants

### Key invariants for the PRD-creation flow (`/idea`, `/create-prd`, `/create-ard`, `/specify`)

The flow also runs through `/design` and `/ready`; their own bullets are in `.claude/rules/dev-workflows.md` § Invariants. The ARD-respect rule and the rule that a phase is not finished until its artifact is on the specs repo's default branch are in `CLAUDE.md`.

- Each authoring command is gated by its own Opus reviewer (`prd-reviewer`, `ard-reviewer`, `spec-reviewer`, `design-reviewer`; `/ready` by `readiness-reviewer`); `/idea` has no reviewer — its bounded grill is the gate
- Only `/idea`'s embedded grill is **bounded** (≤10 questions; `--deep` switches it to relentless), with leftover gaps becoming capped `[NEEDS CLARIFICATION]` markers + logged assumptions; `/create-prd`, `/create-ard`, `/specify`, and `/design` (and `/update-prd` and `/update-spec`) grill **relentlessly** to convergence with no cap (`workflows-core:grilling-technique`)
- PRD, ARD, `specification.md` and `design.md` are written in the resolved `PRD-` folder, all but the PRD in an `EPIC-` folder too (`/create-prd`'s `CREATE_PRD_EPIC_FOLDER`), never a `BRD-` container (`workflows-core:addressing` §2; for `design.md`, `/design`'s `DESIGN_BRD_NOT_SLICED`); an unprefixed `<KEY>-<slug>/` is `workflows-core:addressing` §5's deprecated legacy layout, resolved where it exists, written in where the command places it as the artifact's folder — never where positive evidence makes it a BRD container (`.claude/rules/brd-route.md`) — and never created (`workflows-core:addressing` §7)
- `/idea` takes one source, and a mandatory key so that `idea.md` is written in its final `PRD-<KEY>-<slug>/` folder (`workflows-core:addressing` §2) on the first write — no relocation, no write-path gate, no `prd_disposition`, no tracker export, no prior-art discovery — then handed off by `handoff-to-main`, and `/create-prd <KEY>` finds it in that folder (`commands/idea.md` Phases 0, 1, 4 and 5)
- An Epic's specification accounts for every requirement the Epic's `## Covers` names: `spec-reviewer` is handed the list by `/specify` and `/update-spec` and reports one left out, a `MAJOR` the user decides (`product-workflows:specification-format` § What an Epic covers)
- `/create-ard` grounds architect-driven, never on PRs, and at PRD level writes `components:` and, with two or more `kind: code` components, `## Contracts` (`commands/create-ard.md` Phase 3 and *Components and contracts*)
- **On a multi-component PRD** (`workflows-core:components` §3) every Epic has one `target:`, the PRD-level ARD carries `## Contracts`, and the PRD-level spec is a requirements source designed and implemented through its Epics (taking it whole is an override `/design` and `/implement` offer). `/epics` and `/implement` stop with a recommended way forward where the contract or a prerequisite artifact is missing, offering to continue without it; `/ready` caps its verdict instead. A single-component PRD meets none of this beyond `/epics` Phase 5.5's question where two components are proposed, the `target:` on its Epics, and what a target drives — its design's `Target` line, `/specify`'s and `/design`'s narrowing to it, `/design`'s re-split question and `design-reviewer`'s *Target & contract*, `/implement`'s target-repository question, `/ready`'s target repositories, `epic-reviewer`'s *Single target*, a focus run's split, and `/epics` Phase 9's `### Targets`
- An `AD#N` is never rewritten in place on a refine: a changed decision is a new `AD#N`, the old one marked superseded or withdrawn (`product-workflows:ard-format` § Superseding a decision; Alternatives on every live decision: § Quality rules). Whether an id stays is settled by cases, with both texts in front of the user before the write — a decision's by `/create-ard`, a requirement's by `/update-prd`, a specification item's by `/update-spec` — and each looks for the live one a change reaches without touching it
- `/create-prd <KEY>` gates its in-contract `idea.md` with `require-on-main`, and an `@<path>` idea is out-of-contract (`commands/create-prd.md` Phase 0 steps 1 and 3); an `@` token naming an existing directory under `$SPECS_PATH/specifications/` is instead the address — the form every key-first `product-workflows` command takes in place of its key, as the way through the shared `ambiguous` stop
- **A newer version of a document that waits on an unmerged branch is asked about before the run builds on the document** — by `/create-prd` on a slice, `/update-prd`, `/create-ard`, `/specify`, `/update-spec` and `/epics`; `product-workflows:waiting-versions` is the one authority, and `scripts/waiting-versions.py` makes the look. It is no gate: `require-on-main` passes on the older version the default branch holds and says nothing. Its `ask-origin` call stands before the run's `branch-check`, since a gate after that call asks `origin` no more and the call after a gate asks again. The script asks of the document, never of the branch, whether its change has landed, so a squash merge written over since asks nothing
- **A note `/conformance` leaves under `## Engineering review` is taken up by the command that revises its document** — `/update-spec`, `/update-prd`, a refine by `/create-ard`, `/epics` on the Epic's own address — by the one rule in `product-workflows:specification-format` § Notes other commands write; no lineage check finds it, since the kind table leaves the section out
- `/create-prd` writes `release_versions` / `change_type` / `release_notes_category` only as the operator volunteers them, never asking — a reversal (`workflows-core:prd-format`, *authored here, and that is a reversal*; `commands/create-prd.md`, *Do NOT ask for `release_versions`*); `prd-reviewer` does not require them, since each may legitimately be unknown at authoring time
