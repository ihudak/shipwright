---
paths:
  - "scripts/**"
  - ".github/**"
---

# Gates — `scripts/validate-catalog.py`

Loaded with `.claude/rules/gates.md`, whose `paths:` it shares and whose opening rule binds every gate.

## `scripts/validate-catalog.py`

Besides the catalog, it gates the instruction tiers. **Sizes**, as Python `len` of the decoded file, at `CLAUDE.md` § Running the gates' thresholds; a rules file past its warning is split with narrower `paths:` globs, continued in a `<name>-2.md` sharing its `paths:`, or its evidence moved to the rationale. **Paths**: every rules file, one in a subfolder too, must carry frontmatter with a top-level `paths:` block list (without one it loads every session), and every glob must match at least one *file* outside `.git`, worktrees, fixtures, `node_modules`, `.superpowers` and `.claude/rules/`. Globs are matched by pathlib, which has no brace expansion, so a `{a,b}` glob is reported dead: write each alternative as its own entry. **Descriptions**: a command, agent or skill `description` fails above 1,024 characters and warns above 600. ([why](../../docs/maintainers/rationale.md#entry-descriptions)) **Frontmatter**: each of those files has one a YAML parser reads, with a `description`, and an agent's has the `name` its file bears; an unquoted value holding `: `, a quoted one ended by a quote inside it, one that goes on after its closing bracket, and an unquoted description holding ` #` fail: a parser refuses the first three and cuts the fourth. The gate reads these shapes by hand, with no YAML parser. **Typed words**: `$1` or `$ARGUMENTS[1]` in a command or a `SKILL.md` fails, in quotes and in code too, since Claude Code puts the word typed at that place there, counted from 0, before the run reads the text (tried on 2.1.358). Write `"${1}"` for a shell's own parameter; `$ARGUMENTS` alone, `"$@"`, `$!` and `\$1` pass. A reference is not looked at: it is read as a file, and nothing is put into it. **Typed-only commands** (`.claude/rules/plugin-authoring.md`): it sees a call only as the Skill tool named before `skill: "<plugin>:<name>"`, or `Skill(skill: …)`, outside a fence; a run's call must say so. **Coding dispatches**: every command line dispatching `subagent_type: "<plugin>:code-writer"` or `"<plugin>:review-fixer"` must name `model:` right after it, as `, model:`, and `/implement`'s command must hold at least one such line, so the check is never vacuous; it holds the text, and `/implement`'s Phase 0 session-model gate holds the run.
