---
paths:
  - "**"
---

# Plugin authoring — the command, agent and skill taxonomy, the Karpathy notes, and adding a new plugin

Loaded when any file is read (`paths: "**"`); evidence is in `docs/maintainers/rationale.md`.

## Command, agent, and skill taxonomy

- **Commands** (`commands/`) are the user-facing slash commands: they own the end-to-end workflow, gather context, decide whether to branch, test, or review, and may dispatch helper agents via the `task` tool. Each is **typed-only** (`disable-model-invocation`) unless a file runs it as `skill: "<plugin>:<name>"` or a skill shares its name; `scripts/validate-catalog.py` checks ([why](../../docs/maintainers/rationale.md#typed-only-commands)).
- **Agents** (`agents/`) are Claude Code sub-agent system prompts, not user entry points: each does one bounded job — planning, research, review, fixing, test writing, grounding, or maintenance — and returns its result to the invoking command.
- **Skills** (`skills/`, optional) package durable instructions or domain knowledge that multiple commands or agents may consult; a skill is neither a command nor an agent. If a plugin has no `skills/`, keep shared runtime docs under `references/`.
- **Working rule:** keep the three roles separate so workflows stay predictable.
- **A shell command a message writes out for a person to run stands on a line of its own**, or whole in single quotes: a comma or a bracket copied with it names another file or ref. The commands whose messages hold many carry one paragraph for it, *A command in a message*, word for word the same in each (`grep -l '^\*\*A command in a message\.\*\*' plugins/*/commands/*.md`); elsewhere the message's own text lays its command out so. The lines `specs-git.py` prints have a rule of their own (`workflows-core:specs-repo-git` §5), and so have those of `/docs-write`, `/docs-verify`, `/docs-capture` and `/docs-drift` (`plugins/docs-workflows/references/docs-iteration/backlog-run.md` §2): the sentences first, then each command behind a `⏎`, which `backlog-lines.py`'s self-test holds.

## Behavioral guardrails (Karpathy) — marketplace-specific notes

These notes add to the user-scope Claude guidance only the marketplace-specific behaviors that are easy to forget during workflow edits.

- **Goal-Driven Execution** maps directly onto the existing `test-baseliner` → implementation → `test-writer` → re-run flow enforced by `dev-workflows`. Frame each command invocation as a verifiable goal up front so the test gates have a concrete target to check.
- **Surgical Changes** applies in both directions when you edit command docs, agent prompts, hook declarations, or `workflows-core:model-routing/classification`: if you remove a `model_routing` field, phase, or workflow edge, remove every cross-reference to it in the same change. Stale references between commands and agents silently break the workflow.

## Adding a new plugin

1. Create `plugins/<name>/` with `.claude-plugin/plugin.json`.
2. Add content directories (`commands/`, `agents/`, `hooks/`, etc.).
3. For hooks: create `hooks/hooks.json` using `${CLAUDE_PLUGIN_ROOT}` for all paths.
4. Register in `.claude-plugin/marketplace.json` with `"source": "./plugins/<name>"`, add the plugin to every list of the marketplace's plugins, and correct every count of them — among these: `.claude/rules/plugin-updates.md`'s update block and family list, in their "where installed" form; the repo-root `README.md`'s *Plugins* table, install list (*2. Install plugins*) and update block (*6. Update after new releases*); `CLAUDE.md`'s *Active plugins*; and `docs/maintainers/rationale.md`'s count of the marketplace's plugins, in its paragraph on `PLUGIN_RELS`. A list of every plugin names `guideline-reviewers`, so, run from the repository's top level, `git grep -l guideline-reviewers -- '*.md' ':!*CHANGELOG.md' ':!docs/superpowers/'` returns every markdown file that may hold one; read each hit. A plugin that names `workflows-core` in its `dependencies` also goes into every list of the plugins that do, and every count of them is corrected; such a list names the four that do today, so `git grep -l --all-match -e dev-workflows -e product-workflows -e docs-workflows -e security-workflows -- '*.md' ':!*CHANGELOG.md' ':!docs/superpowers/'`, run from the top level too, returns the files that may hold either; read each hit.
5. Commit and push to `main`. A machine that does not have the plugin yet gets it with `claude plugin marketplace update shipwright` (one without the marketplace runs `claude plugin marketplace add ihudak/shipwright` instead), then `claude plugin install <name>@shipwright`, and a restart; one that has it picks up later changes with `claude plugin update <plugin>@shipwright` for every family plugin installed there, this one included, and a restart — before writing any such command for someone to run, Read `.claude/rules/plugin-updates.md`.
