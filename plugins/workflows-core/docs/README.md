# workflows-core documentation

| I want to… | Go to |
|---|---|
| install this and set it up | [Getting started](getting-started.md) |
| see the whole plugin family on one diagram — roles, plugins, and what each command hands the next | [Family map](family-map.md) |
| see where these commands sit | [Workflow](workflow.md) |
| know which cost phase a run is charged to | [Roles and phases](roles-and-phases.md) |
| tell the plugin family it got something wrong | [`/feedback`](commands/feedback.md), [`/prompt`](commands/prompt.md) |
| turn a correction into a redesign or a grilling | [`/prompt-brainstorm`](commands/prompt-brainstorm.md), [`/prompt-grill-me`](commands/prompt-grill-me.md) |
| tidy up after merging a run's pull requests, and see what comes next | [`/after-merge`](commands/after-merge.md) |
| see where every Epic of a PRD stands, whose it is, and what comes next | [`/epic-report`](commands/epic-report.md) |
| know why an Epic needs a command, has to wait or is not decided, or write down what it waits for | [What an Epic needs](reference/what-an-epic-needs.md) |
| ask another Epic for something, answer such a request, or settle one that was refused, with a command or by hand | [Requests between Epics](requests-between-epics.md) |
| let a long command take its recommended answers by itself | [`/answer-recommended`](commands/answer-recommended.md) |
| find out, with evidence, why a run went wrong | [`/diagnose-session`](commands/diagnose-session.md) |
| skip cost or feedback, or pin one model for a run | [Run flags](reference/environment.md#run-flags) |
| see live cost and context while you work | [`/statusline`](commands/statusline.md) — **run this first** |
| make a folder of exported design frames readable | [`/frames`](commands/frames.md) |
| see what a command grounds on, and how to turn a source off | [Grounding sources](reference/grounding.md) |
| know why a run asks about a secret before it commits, or took something out of a file | [A question about what a commit adds](reference/environment.md#a-question-about-what-a-commit-adds) |
| see on one page which sessions run where and which one needs you | [`/watchbill`](commands/watchbill.md) |
| give a project the name that page shows, or change it | [`/project`](commands/project.md) |
| understand what a run cost | [Session cost](reference/session-cost.md) |

## Commands

- [`/after-merge`](commands/after-merge.md) — check that the pull requests a run opened are merged, bring each repository back to its default branch, delete the merged branches, and name the next command.
- [`/answer-recommended`](commands/answer-recommended.md) — have each question answered with its recommended option, save those that need you: in this session, or by a variable in every session of a project or a container.
- [`/diagnose-session`](commands/diagnose-session.md) — read a session's transcripts and report what happened in a run that went wrong, a `path:line` behind every finding.
- [`/epic-report`](commands/epic-report.md) — show where the Epics of a PRD stand, whose they are, what can start now, what has to wait and for what, and the next step for each.
- [`/feedback`](commands/feedback.md) — log a note about the plugin itself, for the maintainer to aggregate.
- [`/frames`](commands/frames.md) — (re)build the index every `design/<frame-set>/` of one resolved folder must carry before anything can read it.
- [`/project`](commands/project.md) — give a specs repository the name it has on a Watchbill server, or change it, as a pull request of its own.
- [`/prompt`](commands/prompt.md) — log a correction you just made to a command's output, then apply the fix directly.
- [`/prompt-brainstorm`](commands/prompt-brainstorm.md) — log a correction, then hand off to `superpowers:brainstorming` to redesign it together, where that skill is installed.
- [`/prompt-grill-me`](commands/prompt-grill-me.md) — log a correction, then grill the fix inline with a bounded interrogation.
- [`/statusline`](commands/statusline.md) — install the plugin family's multi-line status line into your Claude Code settings.
- [`/watchbill`](commands/watchbill.md) — set up the terminal command that connects this machine to a Watchbill server, which shows which sessions run here.

## Reference

- [Agents](reference/agents.md) — the seventeen agents this plugin bundles, and which commands dispatch them.
- [References](reference/references.md) — the reference corpus under `references/`, which the whole plugin family reads.
- [Skills](reference/references.md#skills) — the 15 bundled skills, `address`, `agent-file`, `epic-needs`, `epic-requests`, `forge`, `model-routing`, `opened-pr`, `origin-url`, `reference`, `run-end`, `sibling-epics`, `specs-git`, `threat-reply`, `waiting-versions` and `weakness-classes`: what each is for, and whether it is user-invocable.
- [Environment](reference/environment.md) — every environment variable this plugin reads, and what it configures, and the three run flags — `--skip-costs`, `--skip-feedback` and `--enforce-model` — whose defaults three of them set.
- [Grounding sources](reference/grounding.md) — every source the family's authoring commands ground on — shipped docs, the architecture repository and the team's decision records, mounted code, design frames — what turns each on, its status line and its off switch.
- [Hooks](reference/hooks.md) — the eight hooks this plugin bundles, and why they live here rather than in a pipeline plugin.
- [Watchbill](reference/watchbill.md) — the terminal command, the reporter, and what it keeps on your machine and for how long.
- [Session cost](reference/session-cost.md) — how a run's dollar cost is computed, attributed, and persisted.
- [Session feedback](reference/session-feedback.md) — what `/feedback` and the three `/prompt*` commands record, and where it lands.
- [What an Epic needs](reference/what-an-epic-needs.md) — the rules by which an Epic needs a command, is ready to be built, waits for another one or is out of date, the lines in an `epic.md` that say for whom it waits, and what is not decided.

## Status

This plugin ships 12 slash commands, 17 agents, and 51 reference files. Most of what it carries is not a command: it is the shared corpus and the agents the sibling plugins in this family — `dev-workflows`, `product-workflows`, `docs-workflows` and `security-workflows` — read and dispatch, kept here so more than one plugin can depend on one copy. All four declare it, which is what makes it shared rather than merely reused.
