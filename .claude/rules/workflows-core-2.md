---
paths:
  - "plugins/workflows-core/**"
  - "plugins/*/commands/*.md"
  - "plugins/*/agents/*.md"
---

# workflows-core — workflow map

Loaded with `.claude/rules/workflows-core.md`, whose `paths:` it shares and which it continues: `workflows-core`'s workflow map — its commands' map lines, the logging commands' note and its agents' caller lines — split out to keep that file under 20,000 characters.

## Workflow map

The `workflows-core` command's line of the family workflow map, the logging commands' note, and the caller lines of the agents `plugins/workflows-core/agents/` ships. In the `## Workflow map` blocks of `.claude/rules/*.md`, agents marked `(workflows-core)`, `(docs-workflows)`, or `(product-workflows)` ship from a plugin other than `dev-workflows`, invoked as `subagent_type: "<plugin>:<agent>"`.

```
/diagnose-session (core) → [a .jsonl path naming no file, or a session id the store does not hold: stop] → [problem intake: one question at a time; nothing is read before the user answers] → locate the session's transcripts (`workflows-core:session-diagnosis` §2) → case.md → [session-analyst×1 per dimension (all seven, or those named), in parallel; repeated-work, stumbles, claims-and-evidence split past 20,000 lines, where run] → report.md, outside every repository → a ready-to-run /feedback line where the family was involved   (its only specs-repo write is its cost entry; no maintenance agent, never a fix)
/frames (core)       → [resolve-address on the specs tree — any kind: design/ is reserved in BRD, PRD and Epic folders] → list each design/<frame-set>/ → [frame-describer×1 per set, cap 40 frames per run] → rebuild each index.md per `workflows-core:grounding-format` §6.2 (preserve verbatim / append / drop / one of **two** placeholders — `_no description on record_` where the run never looked, which the next run retries, and `_could not be read: <reason>_` where the describer looked and failed, which it does not, because retrying a frame that cannot be read spends budget a reachable one would have used and never converges) → [handoff-to-main: each index.md, one literal path] → impl-maintenance → commit-artifacts   (indexing only: no design-grounder, no [DG#n], no verifier)
                      └── doc-fixer (workflows-core)            (used by /document, /docs-write, /docs-verify, /epics)
                      └── code-scanner (workflows-core)         (used by /epics, /implement multi-source fan-out, /create-ard, /specify, /update-spec, /design, /idea, /docs-audit, /docs-write, /docs-verify, /docs-capture)
                      └── frame-describer (workflows-core)      (used by /frames)
                      └── session-analyst (workflows-core)      (used by /diagnose-session)
                      └── docs-grounder (workflows-core)        (used by /idea, /create-prd, /update-prd, /create-ard, /specify, /update-spec, /epics, /release-notes, /brd-intake, /prd-ground)
                      └── architecture-grounder (workflows-core) (used by /create-ard, /specify, /update-spec, /design)
                      └── overlap-reader (workflows-core)       (used by /design, /specify, /update-spec — the whole-artifact read before the play-back that precedes the first review, and the read after the last review; and /specify's Stage 4 Rule read, scope: rules, before that stage's gate)
                      └── promotion-scout, adr-drafter (workflows-core) (used by /promote-decisions)
                      └── question-planner (workflows-core)     (used by /brd-intake in mode intake, and /brd-interview in modes merge, plan and strategic)
                      └── answer-applier (workflows-core)       (used by /brd-interview)
                      └── impl-maintenance (workflows-core)     (used by 33 of the 42 commands — `grep -l 'workflows-core:impl-maintenance' plugins/*/commands/*.md | wc -l` against `find plugins/dev-workflows/commands plugins/product-workflows/commands plugins/docs-workflows/commands plugins/workflows-core/commands plugins/security-workflows/commands -maxdepth 1 -name '*.md' | wc -l` — all but /docs-profile, /docs-serve, /harvest-decisions, /statusline, /feedback, /prompt, /prompt-brainstorm, /prompt-grill-me and /diagnose-session — replaced by defect-reporter under --skip-feedback)
                      └── defect-reporter (workflows-core)      (used under --skip-feedback by the same commands as impl-maintenance)
```

`/feedback`, `/prompt`, `/prompt-brainstorm`, and `/prompt-grill-me` run `specs-preflight` and `commit-artifacts` like every other command that writes into `$SPECS_PATH` (`CLAUDE.md` § Hard constraints), and have no line of their own in the workflow map because they are single-purpose logging commands rather than pipelines. All four emit a session-cost entry unless `--skip-costs` (`workflows-core:run-flags` §5), inheriting the phase and role of whatever they are correcting (`workflows-core:cost-emission` §7) — but `/prompt-brainstorm` and `/prompt-grill-me` cede the session before they could write one, so each records its labels and the next cost-emitting run in the session writes the entry on its behalf, splitting its own window at the transcript's record of where that run began (§13). In `/prompt-brainstorm` and `/prompt-grill-me` the terminal step runs immediately before their Phase 3, which cedes the session (`workflows-core:specs-repo-git` §4). `/diagnose-session` runs both for its cost entry alone, charged to `plugin-feedback`/`n/a` outright, and has a map line because it dispatches an agent.
