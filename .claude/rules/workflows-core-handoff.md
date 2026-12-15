---
paths:
  - "plugins/workflows-core/references/specs-repo-git.md"
  - "plugins/workflows-core/references/phase-handoff.md"
  - "plugins/workflows-core/references/read-only-repos.md"
  - "plugins/workflows-core/references/grounding-format.md"
  - "plugins/dev-workflows/references/code-handoff.md"
  - "plugins/workflows-core/scripts/session-branch.py"
  - "plugins/workflows-core/scripts/specs-git.py"
  - "plugins/workflows-core/scripts/specs_git_state.py"
  - "plugins/workflows-core/scripts/specs_git_lines.py"
  - "plugins/workflows-core/scripts/specs_git_tail.py"
  - "plugins/workflows-core/scripts/specs_git_handoff.py"
  - "plugins/workflows-core/skills/specs-git/**"
  - "plugins/*/commands/*.md"
  - "plugins/*/references/**"
  - "plugins/*/agents/*.md"
---

# workflows-core — the `phase-handoff` authority

Loaded with `.claude/rules/workflows-core-git.md`, whose `paths:` it shares. Split out of that file to keep it under 20,000 characters; repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

## Authority

`plugins/workflows-core/references/phase-handoff.md` is the **single source of truth** for the phase-boundary git entry points — `handoff-to-main` (§2, producer, with §4.3's consent choice), `require-on-main` (§3, consumer: §3.3's twelve-state gate) and `branch-check` (§6), each read from its own generated file as the `reference` loader's entry-point rules say (`skills/reference/entry-files.md`), `require-on-main`'s holding the gate and every rule its check applies, about half the reference — plus the eleven-prefix branch authority (§1 rule 3), the repository pull-request template rule (§2.7.1, which names each caller that follows it), §3.4's row-F delegation table (an `absent` gated input falls back to the caller's own pre-existing behaviour, and the gate never makes it a new prerequisite; the consumers whose row stops instead, each with its reason, its stop codes and the recorded decision behind it, are §3.4's own — thirteen, counted with ``awk '/^### 3.4/{f=1} /^### 3.5/{f=0} f' plugins/workflows-core/references/phase-handoff.md | awk -F' \\| ' '/^\| `\// && $3 ~ /^\*\*stops/ {print $1}' | grep -o '`/[a-z:-]*`' | sort -u | wc -l`` ([why](../../docs/maintainers/rationale.md#ladder-order))), the §4.1 `Phase handoff:` outcome line, and the four hard rules it inherits from `specs-repo-git.md` and the three it diverges on (§1; the invariant below). Its path work runs in `scripts/specs-git.py` (`handoff-stage`, `handoff-commit`, `handoff-diff`), which hands each declared path to git as a `:(literal)` pathspec in an argument list, never a shell word (§2.3). Twenty-three producers call `handoff-to-main` — `/idea`, `/create-prd`, `/update-prd`, `/create-ard`, `/specify`, `/update-spec`, `/epics`, `/design`, `/implement`, `/ready`, `/frames`, `/brd-intake`, `/prd-ground`, `/brd-split`, `/brd-interview`, `/brd-package`, `/brd-reconcile`, `/prd-proposal`, `/brd-proposal`, `/harvest-decisions`, `/promote-decisions`, `/conformance`, `/release-notes`; sixteen consumers call `require-on-main` — `/create-prd`, `/create-ard`, `/specify`, `/update-spec`, `/design`, `/implement`, `/epics`, `/ready`, `/prd-ground`, `/brd-split`, `/brd-interview`, `/brd-package`, `/brd-reconcile`, `/prd-proposal`, `/brd-proposal`, `/conformance` (`/update-prd` deliberately excluded — the PRD it updates is the artifact it resolves from the tree, not a prior phase's deliverable it waits on; `/brd-intake` also excluded — it is the route's first command and consumes no prior phase's deliverable).

## Invariants

Moved from `.claude/rules/workflows-core-git.md`'s *Specs-repo git* invariants, whose `paths:` this file shares, to keep that file under 20,000 characters.

- `workflows-core:phase-handoff` extends `workflows-core:specs-repo-git` for a phase's **deliverable** (as opposed to bookkeeping) commit: its §1 names the four hard rules it inherits — rule 4 deliberately **widened** — and the three it deliberately diverges on (rules 5–7), and neither the widening nor the divergence is redundancy to strip.
