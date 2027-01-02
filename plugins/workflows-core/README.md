# workflows-core

Shared foundation for the workflow plugin family — `product-workflows`, `dev-workflows`, `docs-workflows` and `security-workflows`: the addressing grammar and specs-repo git entry points, phase handoff, model routing, escalation and finding-triage rules, cost/feedback/follow-up emission, and the grounding and grilling conventions every authoring command applies. It also carries 12 slash commands — the family-meta utilities, `/epic-report`, which shows where the Epics of a PRD stand, whose they are and what each needs next, `/answer-recommended`, which has a session take the recommended answers by itself, `/frames`, the design-frame-set indexer, `/after-merge`, which tidies up once you have merged a run's pull requests, `/watchbill`, which sets up the command that connects this machine to a Watchbill server, `/project`, which gives a specs repository the name that server shows, and `/diagnose-session`, which reads a session's transcripts to say why a run went wrong — plus the agents any plugin in the family may dispatch.

> Part of the `shipwright` marketplace — see [Getting started](docs/getting-started.md) for marketplace install + prerequisites.

## What it does

Most of this plugin is not a command at all. It is the corpus a sibling plugin reads: 51 files under `references/`, reached through the `reference` loader skill, the `address` skill that finds the folder an address names, the `model-routing` skill that resolves the classification rules, the `specs-git` skill that runs a command's specs-repository start, gates, handoff and end, the `weakness-classes` skill that hands a command the weakness classes the security findings registers hold, the `sibling-epics` skill that finds what a PRD's other Epics say about one of them, and what can be done about work that this one left to another and that the other has refused or does not hold, the `epic-requests` skill that tells what those Epics have asked each other and what became of it, the `epic-needs` skill that works out what each Epic of a PRD needs next, for which others it waits and what of this is not decided, the `waiting-versions` skill that says where a newer version of a document waits on a branch, the `threat-reply` skill that holds an agent's proposals on threats against what the agent was sent, the `forge` skill that opens a merge request on GitLab by the push itself, the `agent-file` skill that names one of its agents' files for a sibling's run folder, the `origin-url` skill that prints a repository's `origin` URL with every credential stripped for a sibling's command that records or prints it, and writes a docs profile's recorded origins over so before a sibling reads the profile, the `opened-pr` skill that records a pushed branch for `/after-merge`, and seventeen agents dispatched by name. The twelve commands it does ship are the ones that belong to no single pipeline — they act on the plugin family itself, on the specs tree rather than on a phase of it, or on the repositories once a phase's pull requests have merged.

| Group | Commands | What it does |
|-------|----------|--------------|
| Plugin feedback | [`/feedback`](docs/commands/feedback.md), [`/prompt`](docs/commands/prompt.md), [`/prompt-brainstorm`](docs/commands/prompt-brainstorm.md), [`/prompt-grill-me`](docs/commands/prompt-grill-me.md) | Log friction about the plugin itself, or capture a correction you just made and act on it. |
| Epics at a glance | [`/epic-report`](docs/commands/epic-report.md) | Show where the Epics of a PRD stand, whose they are, what can start now, what has to wait and for what, and the next step for each. |
| Fewer questions | [`/answer-recommended`](docs/commands/answer-recommended.md) | In this session, or by a variable in every session of a project or a container, answer each question with its recommended option, save those that need you. |
| Session diagnosis | [`/diagnose-session`](docs/commands/diagnose-session.md) | Read a session's transcripts and report, with evidence, what happened in a run that went wrong. |
| Setup | [`/statusline`](docs/commands/statusline.md) | Install the plugin family's multi-line status line into your Claude Code settings. |
| After a merge | [`/after-merge`](docs/commands/after-merge.md) | Check that the pull requests a run opened are merged, bring each repository back to its default branch, delete the merged branches, and name the next command. |
| Sessions on a wall | [`/watchbill`](docs/commands/watchbill.md) | Set up the terminal command that connects this machine to a Watchbill server, which shows which sessions run here. |
| A project's name | [`/project`](docs/commands/project.md) | Give a specs repository the name it has on a Watchbill server, or change it, as a pull request of its own. |
| Specs-tree repair | [`/frames`](docs/commands/frames.md) | (Re)build the index every exported design frame set must carry before anything can read it. |

`/statusline` and `/feedback` each collide with a Claude Code built-in of the same name, so type the qualified `/workflows-core:statusline` and `/workflows-core:feedback`.

## Documentation

| Page | What's there |
|------|--------------|
| [Documentation index](docs/README.md) | The command list and the reference inventories. |
| [Getting started](docs/getting-started.md) | Install, environment variables, and what this plugin is for. |
| [Workflow overview](docs/workflow.md) | Where these twelve commands sit relative to the pipeline they serve. |
| [Family map](docs/family-map.md) | The whole plugin family on one diagram: every command of the five plugins, by role. |
| [Requests between Epics](docs/requests-between-epics.md) | How one Epic asks another for something and gets an answer, and what to do after a refusal: each line with an example, for people who write them by hand too. |
| [Roles and phases](docs/roles-and-phases.md) | The cost-attribution phases these commands reach, and how. |
| [Agents](docs/reference/agents.md) | The seventeen agents this plugin bundles and who dispatches them. |
| [References](docs/reference/references.md) | The reference corpus under `references/`. |
| [Environment](docs/reference/environment.md) | Every environment variable this plugin reads, and the three run flags. |
| [Grounding sources](docs/reference/grounding.md) | What each authoring command grounds on, and how to turn a source off. |
| [Hooks](docs/reference/hooks.md) | The eight hooks this plugin bundles, and why they live here. |
| [Watchbill](docs/reference/watchbill.md) | What the Watchbill reporter keeps on your machine, and when it runs. |
| [Session cost](docs/reference/session-cost.md) | How a run's dollar cost is computed, attributed, and persisted. |
| [Session feedback](docs/reference/session-feedback.md) | What `/feedback` and `/prompt*` record, and where it lands. |
| [What an Epic needs](docs/reference/what-an-epic-needs.md) | When an Epic needs a command, is ready to be built, waits for another one or is out of date; how to write down for whom it waits; and what is not decided. |

## License

MIT — see [LICENSE](LICENSE).
