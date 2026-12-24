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

# workflows-core — the read-only-repos authority

Loaded with `.claude/rules/workflows-core-git.md`, whose `paths:` it shares. Split out of `.claude/rules/workflows-core-git.md` to keep that file under 20,000 characters; repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

## Authority

`plugins/workflows-core/references/read-only-repos.md` is the **single source of truth** for read-only repository mounts — detection (§1), what read-only mode skips (§2), write-free ref resolution and reading (§3–§4), which also serve a writable clone, `code-scanner`'s **read by ref** among them (**when** a scan reads by ref is `workflows-core:scan-refresh`'s to decide, never `read-only-repos`'), the default branch a caller switches onto or cuts a branch from and how a missing local copy of it is made (§3; `dev-workflows:code-handoff` §2.8 and `specs-repo-git.md` §3.2 keep their own ladders), §3's *Branch names* safe class, which `specs-repo-git` §3.2 holds the specs repository to as well, the escalation trigger (§5), the `prep` output contract (§6), and §0's **clone test**, with `code-scanner`'s and `diff-summarizer`'s `REPO_MISSING`. Its citers are what `grep -l 'read-only-repos[^ ]* §0' plugins/*/commands/*.md plugins/*/agents/*.md plugins/*/references/*.md plugins/*/references/*/*.md` lists; `/docs-audit` and `docs-workflows`' `references/docs-iteration/backlog-run.md` state the same test in their own words, written before §0 was. Consumed by `code-scanner` and `diff-summarizer`, which emit the `prep` block; `docs-grounder`, `code-grounder`, `grounding-verifier` and `docs-auditor` (which reads each repository at the `prep.scanned_ref` `code-scanner` returned) also consume it but return a digest or a finding rather than a `prep` block (`docs-grounder` reads §1–§4 only — read-only detection, what to skip, ref resolution, reading at the ref). `conformance-tracer` reads §3–§4 at the ref `/dev-workflows:conformance` hands it, and that command applies §1 and §5 to each clone it reads. `/dev-workflows:implement` tests §1 before it fetches the code repository it works in, and `/security-workflows:scan` before each fetch it makes there and in `$SPECS_PATH` and before a scan, which writes into the clone, resolving that repository's default ref by §3's chain. The twelve commands that dispatch the `prep`-emitting agents and name `prep.read_only` (`grep -l 'prep.read_only' plugins/*/commands/*.md`) act on it via `workflows-core:escalation-rules`, as `/update-spec` does through the `/specify` steps it scans code by; `/prd-ground` cites `read-only-repos.md` directly for the read-only posture its Phase 1 holds toward every repository it resolves, and `/document`, `/docs-profile`, `/docs-brand` and `/docs-init` cite §3 for the default branch each resolves before cutting a branch in a docs repository, `/docs-write`, `/docs-verify` and `/docs-capture` through `plugins/docs-workflows/references/docs-iteration/backlog-run.md`, whose branch class (§3) cites it, and whose base (§4) is §3's name while a read-only `ls-remote` says that `origin` has that branch, else, where it answered, the one `origin`'s HEAD names, `/docs-drift` tests each clone it compares in by §1 and takes its default branch by that §4's chain and question, asking with a name rung 1 gave alone, and `/document` cites §3's chain too for the default ref of each code clone Phase 4 resolved, by reads only, which Phase 5.8 step 0 counts a conformance record's commits against (`git rev-list --count <recorded commit>..<default-ref>`).

**The same file's §9 is the single source of truth for the inert read**, a git read that runs no program the repository's configuration names, in any repository but a bare one, whatever its mount: the call, exit 125, `changes`, the status a caller tests a clean tree with, what a caller acts on where the read answers otherwise than a plain one, what stays outside, and the recipe for its callers. `scripts/git-read.py` is the authority for what the read sets and, in its docstring, for every answer that differs. §9 binds a read only where that read's own text makes the call, so moving one onto it is an edit to that text, and its plugin then ships the script (`.claude/rules/workflows-core-bounded-run.md`).
