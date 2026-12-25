# docs-workflows documentation

| I want to… | Go to |
|---|---|
| install this and set it up | [Getting started](getting-started.md) |
| see how the eleven commands fit together | [Workflow overview](workflow.md) |
| know which role runs each command, and what each cost phase means | [Roles and phases](roles-and-phases.md) |
| go from no documentation at all to a populated portal | [The documentation route](docs-workflow.md) |
| start documenting a project that has no docs | [`/docs-init`](commands/docs-init.md) |
| work out what documentation the product is missing | [`/docs-audit`](commands/docs-audit.md) |
| know what to do with the backlog `/docs-audit` wrote | [The documentation route](docs-workflow.md) |
| record a how-to or tutorial as you perform it, in the session or from a folder of screenshots, before its page is drafted | [`/docs-capture`](commands/docs-capture.md) |
| draft the page for a backlog unit, and commit it with the unit's move | [`/docs-write`](commands/docs-write.md) |
| put a release version's *What's new* page together again once its drafts have changed | [`/docs-write`](commands/docs-write.md), its unit marked `stale` |
| verify the claims of a page that was drafted, or that you marked out of date — walk a user page, or read an engineering page's in the code — and commit it with the unit's move | [`/docs-verify`](commands/docs-verify.md) |
| prepare a user page's walk for somebody to take outside the session, then take their answers | [`/docs-verify`](commands/docs-verify.md) — `--prepare`, then without it |
| find which pages a change in the code, a decision record or a release's notes may have made wrong | [`/docs-drift`](commands/docs-drift.md) |
| correct a page that has gone wrong | [The documentation route, step 8](docs-workflow.md#8-docs-drift--look-again-at-finished-pages) |
| document a feature from its PRD and its shipped diffs | [`/document`](commands/document.md) |
| make a one-off prose edit in a docs repo | [`/document`](commands/document.md) — direct mode |
| teach this plugin what a docs repository looks like | [`/docs-profile`](commands/docs-profile.md) |
| pick up a logo and brand colours from the product's own code | [`/docs-brand`](commands/docs-brand.md) |
| serve the docs and get a URL to open in a browser | [`/docs-serve`](commands/docs-serve.md) |
| draft the note that announces a change | [`/release-notes`](commands/release-notes.md) |
| keep internal pages out of a published documentation site | [Documentation visibility](reference/docs-visibility.md) |
| understand what a run cost | [Session cost](reference/session-cost.md) |
| know where a run's session feedback lands, or what `--skip-feedback` keeps | [Session feedback](reference/session-feedback.md) |
| pick a run back up in a new session | [Resume and checkpoints](reference/resume-and-checkpoints.md) |
| know which model a step runs on, or pin one with `--enforce-model` | [Model routing](reference/model-routing.md) |

Four pages orient you before you touch a command: [Getting started](getting-started.md) installs the plugin and sets the environment variables it reads, [Workflow overview](workflow.md) shows the eleven commands as one diagram, including the two modes of `/document`, [The documentation route](docs-workflow.md) is the ordered procedure from an empty repository to a populated portal — the command each step runs and, written out in full, what it leaves for you to do by hand — and [Roles and phases](roles-and-phases.md) says which role runs each command and what each cost phase means. Every other page below documents one command, one shared subsystem, or one whole inventory.

## Commands

- [`/docs-init`](commands/docs-init.md) — scaffold a documentation repository for a project that has none: a product-shaped page skeleton with a stub in every section, two builds over one content root, Vale, a CI workflow with the visibility gates, and the profile `/document`, `/docs-serve`, `/docs-brand`, `/docs-audit`, `/docs-write`, `/docs-capture`, `/docs-verify` and `/docs-drift` read.
- [`/docs-profile`](commands/docs-profile.md) — scan a documentation repository and write or refresh the machine-readable profile `/document` consumes, as a reviewable pull request.
- [`/docs-brand`](commands/docs-brand.md) — extract a logo and a rough primary/accent colour pair from a product's own code and apply them to the docs site, standalone or `--inline` from `/docs-init`.
- [`/docs-serve`](commands/docs-serve.md) — start, stop, or check a profiled repo's dev server, and report a URL that actually opens from the host.
- [`/docs-audit`](commands/docs-audit.md) — enumerate what documentation the product is missing, from its own code and the specs tree, into a coverage grid and a prioritised backlog you keep in the repository.
- [`/docs-write`](commands/docs-write.md) — draft one page per backlog unit from that unit's evidence, then build it, review it — save a release version's *What's new* page, which a program writes from its drafts and no review reads — and commit it with its navigation and the unit's move to `drafted`, on a branch, offering one push; or put a *What's new* page you marked `stale` together again.
- [`/docs-capture`](commands/docs-capture.md) — capture a missing how-to or tutorial unit as you perform it — in the session, one question per step derived from the code, each answer kept in the unit's record and the capture resumable after a stop, or from a folder of screenshots, with a `capture.md` of numbered steps, or numbered in order with a `notes.md` you write or approve from a draft — and commit its walkthrough, its images kept in the repository and the unit's move to `captured`, on a branch, offering one push.
- [`/docs-verify`](commands/docs-verify.md) — on a page that was drafted, or that you marked `stale`: walk a user page with you, step by step, from a walkthrough it composes or extends — or, with `--prepare`, commit that walkthrough with a checklist for a walk outside the session, whose answers a later run takes — or read an engineering page's claims in the code at today's commit; apply your answers or the readings you take, then build it, review it and commit it with the unit's move to `verified`, on a branch, offering one push.
- [`/docs-drift`](commands/docs-drift.md) — list the finished pages whose recorded sources have changed since each was read against them, with the sentences a change may have made wrong, each beside that change, each release version's *What's new* page whose drafts have changed, and every page it could not compare, and why; it changes no page and moves no unit.
- [`/document`](commands/document.md) — write or update product documentation: a one-shot direct edit, or the full keyed feature-documentation workflow.
- [`/release-notes`](commands/release-notes.md) — draft a release-notes Summary for a resolved PRD, shaped by the destination it resolves to.

## Reference

- [Agents](reference/agents.md) — the subagent inventory: what each of the sixteen agents does and which command dispatches it.
- [References](reference/references.md) — the reference-doc inventory under `references/`, grouped by concern.
- [Skills](reference/references.md#skills) — the one bundled skills entry, `docs-frontmatter`: what it is for, and whether it is user-invocable.
- [Environment](reference/environment.md) — each environment variable you can set, what it configures, and where the run flags' own defaults are documented.
- [Hooks](reference/hooks.md) — the two bundled hooks and what each one does.
- [Documentation visibility](reference/docs-visibility.md) — the two-build public/internal model a scaffolded portal uses, the two traps that make the obvious checks useless, and the CI gates that assert on built output instead.
- [Coverage model](reference/docs-coverage-model.md) — what counts as a documentation surface and how the seven kinds are found — five in code, two in the specs tree — how a surface differs from a backlog unit, which page types a surface earns, and what decides the order they get written in.
- [Documentation backlog](reference/docs-backlog.md) — the file an audit writes and you keep: where it lives, what each block holds, the states a page moves through and which of them anything automates yet, and what the coverage fraction actually counts.
- [Evidence and walkthroughs](reference/docs-evidence.md) — what a page's claims are allowed to rest on for each audience, the three kinds of evidence, what an unverified claim looks like on the page, how a walkthrough is captured with `/docs-capture`, and how one is walked, with `/docs-verify` or by hand.
- [Session cost](reference/session-cost.md) — which commands here emit a cost entry, what they charge to, and where the file lands.
- [Session feedback](reference/session-feedback.md) — which commands here emit automatic feedback, where the file lands, what is redacted, and what `--skip-feedback` keeps.
- [Resume and checkpoints](reference/resume-and-checkpoints.md) — the resume pointer keyed `/document` and `/release-notes` write, the context suggestion beside it, the state `/docs-serve` keeps between runs, and the files a walk or an interactive capture is taken up again from.
- [Model routing](reference/model-routing.md) — how each command classifies, which steps run on Opus, the agents pinned by frontmatter, and `--enforce-model`.

## Where the rest lives

This plugin is the documentation half of a family. Four sibling plugins matter to it — two it declares as dependencies, and two whose output it reads without depending on either:

- **`workflows-core`** — the shared reference corpus every command here loads through the `reference` skill (addressing, the specs-repo git and phase-handoff entry points, model routing, escalation and finding triage, cost/feedback/follow-up emission, docs grounding, doc-structure conventions, the PRD format), plus the `doc-fixer` and `impl-maintenance` agents these commands dispatch. It is a declared dependency, so installing this plugin installs it.
- **`prose-style`** — the complementary semantic prose pass `docs-style-checker` runs alongside the repo's own linter, and the fallback linter when a repo configures none. Also a declared dependency.
- **`product-workflows`** — the product-definition half of the pipeline, which produces the idea, the PRD, the ARD, the specification and the Epics that `/document` and `/release-notes` read.
- **`dev-workflows`** — the build half, which produces the design and the implementation: the record of what was built, and the commits whose diffs a keyed run summarises.

Neither pipeline plugin is a dependency in either direction; this plugin installs and runs without either of them, against a specs tree someone else filled in.

## Status

This plugin ships 11 slash commands, 16 agents, 29 reference files and 2 hooks — and it ships one bundled skills entry, `docs-frontmatter`. `prose-style` is a declared dependency, so no style check here skips or degrades for want of it. `dev-workflows` and `product-workflows` each ship a `preload-context` hook of their own, covering their own commands; [Hooks](reference/hooks.md) says how the three plugins' hooks share a prompt.
