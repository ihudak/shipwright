---
paths:
  - "plugins/workflows-core/**"
  - "plugins/*/commands/*.md"
  - "plugins/*/agents/*.md"
  - "plugins/*/references/**"
---

# workflows-core — the implementation-format authority

Loaded with `.claude/rules/workflows-core.md`, whose `paths:` it shares, and with every reference file: commands, agents and references in other plugins cite the reference, `unit-branch`'s callers among them. Split out of `.claude/rules/workflows-core.md` to keep that file under 20,000 characters; repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

## Authority

`plugins/workflows-core/references/implementation-format.md` is the **single source of truth** for the append-only `implementation.md` record `/implement` and `/fix` write on a keyed run that committed — what a block holds and where it lives (§1–§2) — for the commit convention whose subject ends with `[<key>]` (§3), and for the two-source read `/document` and `/release-notes` perform over that record plus a `git log --grep` scan for the keys and `workitem_key`s the run already holds, never one extracted from a commit message (§4). **Every code-changing command commits into a code repository and writes a compliant subject** — `code-handoff.md` made the commit prompt-free — so the convention is *also* documented in `docs/reference/commit-convention.md` for the people whose commits the scan must find and who are not running the plugin at all. It also owns §5's `unit-branch`, the one rule by which `/implement` and `/fix` continue on, `/conformance` traces and `/security-workflows:scan` scans a unit's branch in one repository — its merged test and the branch states it reports are §5's. It reads local refs only, so each caller first fetches the block's branch by its explicit refspec, a single-branch clone's plain fetch never creating it; its callers are what `grep -l 'args: "implementation-format unit-branch' plugins/*/commands/*.md plugins/*/agents/*.md` lists.