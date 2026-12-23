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

`plugins/workflows-core/references/phase-handoff.md` is the **single source of truth** for the phase-boundary git entry points — `handoff-to-main` (§2, producer, with §4.3's consent choice), `require-on-main` (§3, consumer: §3.3's twelve-state gate, its rows counted with ``awk '/^### 3.3/{f=1} /^### 3.4/{f=0} f' plugins/workflows-core/references/phase-handoff.md | grep -cE '^\| [A-Z]'``) and `branch-check` (§6) — plus the eleven-prefix branch authority (§1 rule 3), the repository pull-request template rule (§2.7.1, which names each caller that follows it), §3.4's row-F delegation table (an `absent` gated input falls back to the caller's own pre-existing behaviour, and the gate never makes it a new prerequisite; the consumers whose row stops instead, each with its reason, its stop codes and the recorded decision behind it, are §3.4's own — thirteen, counted with ``awk '/^### 3.4/{f=1} /^### 3.5/{f=0} f' plugins/workflows-core/references/phase-handoff.md | awk -F' \\| ' '/^\| `\// && $3 ~ /^\*\*stops/ {print $1}' | grep -o '`/[a-z:-]*`' | sort -u | wc -l`` ([why](../../docs/maintainers/rationale.md#ladder-order))), the §4.1 `Phase handoff:` outcome line, and the four hard rules it inherits from `specs-repo-git.md` and the three it diverges on (§1; the invariant below). **All three entry points run in `scripts/specs-git.py`, through the `specs-git` skill** — `handoff-to-main` as `specs_git_handoff.py`'s `handoff prepare`, `answer`, `act` and `pr` — to which the `reference` loader routes their requests (its paragraph on `phase-handoff`), the reference staying the rule the script follows and the text a run follows by hand where the script cannot start; that by-hand path reads the entry point's own generated file, `reference-parts/phase-handoff/require-on-main.md`, `branch-check.md` or `handoff-to-main.md`, `require-on-main`'s holding the gate and every rule its check applies, more than half the reference (``wc -c plugins/workflows-core/reference-parts/phase-handoff/require-on-main.md plugins/workflows-core/references/phase-handoff.md``); the handoff's also serves the line a `handoff pr` call that did not run owed, and `skills/specs-git/handoff.md` and `handoff-register.md` hold, beside the skill, the parts of §2.7, §2.9 and §4.0 a scripted handoff reads (`.claude/rules/gates-reference-parts.md`); what else those files serve is the loader's entry-point rules' (`skills/reference/entry-files.md`). The script's path work over the handoff's declared paths (`handoff-stage`, `handoff-commit`, `handoff-diff`) hands each path to git as a `:(literal)` pathspec in an argument list, never a shell word (§2.3). Its reads over the gates' paths (`require-on-main`'s `--path=`, `branch-check`'s `--folder=`, and `ignored`, §4.4's read for an ignored copy, beside `locate`, which is `workflows-core:addressing` §3's) take each path as data, never a shell word, in an argument list or NUL-terminated on stdin, in the form each git read takes it: a pathspec with `:(literal)`, an object name as `<ref>:./<path>`, and `check-ignore`'s name as `./<path>`, since `check-ignore` refuses `:(literal)`. Every remedy line a gate prints single-quotes a path, a pathspec's `:(literal)` inside its quotes (§4.4's *The exact commands, per stopping row*). Twenty-three producers call `handoff-to-main` (`grep -lE 'phase-handoff handoff-to-main' plugins/*/commands/*.md plugins/workflows-core/references/architecture-promotion.md | wc -l`, `/promote-decisions` reaching it through that reference's §11.2) — `/idea`, `/create-prd`, `/update-prd`, `/create-ard`, `/specify`, `/update-spec`, `/epics`, `/design`, `/implement`, `/ready`, `/frames`, `/brd-intake`, `/prd-ground`, `/brd-split`, `/brd-interview`, `/brd-package`, `/brd-reconcile`, `/prd-proposal`, `/brd-proposal`, `/harvest-decisions`, `/promote-decisions`, `/conformance`, `/release-notes`; sixteen consumers call `require-on-main` (`grep -l 'phase-handoff require-on-main' plugins/*/commands/*.md | wc -l`) — `/create-prd`, `/create-ard`, `/specify`, `/update-spec`, `/design`, `/implement`, `/epics`, `/ready`, `/prd-ground`, `/brd-split`, `/brd-interview`, `/brd-package`, `/brd-reconcile`, `/prd-proposal`, `/brd-proposal`, `/conformance` (`/update-prd` deliberately excluded — the PRD it updates is the artifact it resolves from the tree, not a prior phase's deliverable it waits on; `/brd-intake` also excluded — it is the route's first command and consumes no prior phase's deliverable); and twenty-five commands run `branch-check`, nineteen of them passing a prefix, as `python3 scripts/reference-parts.py check-branch-check --verbose` lists them.

**A GitLab origin is `phase-handoff` §2.6.2's**, which `scripts/forge.py` implements: the server says it is one, never its name, and the push opens the merge request, writing over nothing a person wrote on one. The scripted handoff loads that script itself; `dev-workflows:code-handoff` §2.6.1 and `architecture-promotion` §4 and §11.1 reach it through the `workflows-core:forge` skill, since neither runs where core's `scripts/` resolves. What the server prints, and what the script takes from it, change together in its `--selftest`'s stand-in.

## Invariants

Moved from `.claude/rules/workflows-core-git.md`'s *Specs-repo git* invariants, whose `paths:` this file shares, to keep that file under 20,000 characters.

- `workflows-core:phase-handoff` extends `workflows-core:specs-repo-git` for a phase's **deliverable** (as opposed to bookkeeping) commit: its §1 names the four hard rules it inherits — rule 4 deliberately **widened** — and the three it deliberately diverges on (rules 5–7), and neither the widening nor the divergence is redundancy to strip.
