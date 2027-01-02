# Getting started

> **Do this first, once per machine: give Claude Code room to list your skills.** Claude picks a skill by its description. With many plugins installed, Claude Code cuts descriptions or leaves them out to save room, and Claude then misses the skill that fits. Put this top-level key in `~/.claude/settings.json`, then start a new session:
>
> ```json
> "skillListingBudgetFraction": 0.1
> ```
>
> **In a container, set a variable instead.** Where the environment variable `SLASH_COMMAND_TOOL_CHAR_BUDGET` is set, as [ai-containers](https://github.com/ihudak/ai-containers) always sets it, the key above does nothing. Put `export SLASH_COMMAND_TOOL_CHAR_BUDGET=80000` in your shell profile on the host, then start the container again from a new terminal.
>
> [Why, and how to check that it is enough](https://github.com/ihudak/shipwright#4-raise-claude-codes-skill-listing-budget).

Add the marketplace, then install this plugin:

```bash
claude plugin marketplace add ihudak/shipwright
claude plugin install workflows-core@shipwright
```

To pick up later changes:

```bash
claude plugin marketplace update shipwright
claude plugin update workflows-core@shipwright
```

**Both steps are needed, and the second is the one that changes what runs.** `marketplace update` refreshes the catalogue — what the marketplace advertises — while an already-installed plugin stays at the version you installed. `claude plugin update` upgrades it, and **requires restarting Claude Code to apply.** The interactive `/plugins` interface does the same with a picker. Running `marketplace update` alone is not enough, and the symptom is quiet — `claude plugins list` keeps reporting the old version while the catalogue advertises the new one.

## What this plugin is

`workflows-core` is the shared foundation of the workflow plugin family: `product-workflows`, `dev-workflows`, `docs-workflows` and `security-workflows`. Most of what it ships is not a command: it is the reference corpus the sibling plugins read — `dev-workflows`, `product-workflows`, `docs-workflows` and `security-workflows` all declare it as a dependency — the `model-routing` skill every pipeline command loads at its classification step, the `specs-git` skill that runs a command's specs-repository start, gates, handoff and end, and seventeen agents any of them may dispatch. If you have installed a plugin from that family, you want this one installed too.

It does ship twelve commands of its own, and one of them is worth running first — see below. Type them: each is typed-only (`disable-model-invocation: true`), which keeps it out of the list of skills the model picks from and that list inside Claude Code's budget, so asking in prose does not start one. The same holds for every command of `dev-workflows`, for those of `product-workflows` save `/prd-ground`, for those of `docs-workflows` save `/docs-profile` and `/docs-brand` — the three that other commands run for you — and for `security-workflows`' one command. The box at the top of every getting-started page says what to set so the list fits, and this plugin's `skill-listing` hook [tells you](reference/hooks.md) where it does not.

**What you also need, and it is not a plugin.** Claude Code itself — no other agent runs these plugins — with a session started on Opus 5.5 or later, on macOS, Linux or WSL2 rather than native Windows, and `git`, `bash` 5 and `python3` 3.11 on your `PATH`, plus `jq` for the status line and `/workflows-core:diagnose-session`; the repo-root [Prerequisites](https://github.com/ihudak/shipwright#prerequisites) give each one's minimum version and the reason for it.

## What you set on your machine

`workflows-core` documents fourteen environment variables: it reads ten on behalf of every plugin in the family, `/dev-workflows:implement` reads the eleventh, `WORKFLOWS_FABLE_ESCALATION`, itself, the twelfth, `XDG_STATE_HOME`, says where a command that keeps a run folder keeps it, the thirteenth, `WORKFLOWS_STATUSLINE_PLAN_USAGE`, turns on a part of the status line, and the fourteenth, `WORKFLOWS_ANSWER_RECOMMENDED`, has every session take the recommended answers. One is required for anything in the family to have somewhere to write (`SPECS_PATH`); the rest are optional. Most fall back to a documented default or are skipped silently, but three say so: an unset `ARCHITECTURE_REPO_PATH` turns architecture grounding off with a line naming the variable; where no entry of `REPOS_PATH`, or of its `/workspace` default, exists, a command that needs the code asks you to set it; and where `GIT_USER_INITIALS` is unset and neither `git config user.initials` nor the repository's existing branch names supply an identifier, a command creating a branch outside the specs repository asks you for a prefix or your initials before it creates the branch — where that repository's branch convention has a place for your name or initials, or it documents no convention at all — while a specs repository in session-branch mode commits nothing for the run, its `Specs repo:` line naming the variable to set. [Environment](reference/environment.md) has the exact defaults and failure behaviour.

### `SPECS_PATH`

The **shared, team-visible store for the AI-authored documents** and for every run's bookkeeping — cost entries, session feedback, follow-ups. It has no default: nothing is guessed, and with it unset those entries degrade to report-only rather than being written somewhere else. `/frames` is the exception among this plugin's commands — *"every path this command reads or writes is under it"* — so it stops before it reads its address rather than degrading. Set it to the root of a dedicated specs repository, the directory that holds `specifications/`, never to `specifications/` itself: a run that resolves an address against the latter stops and names the value to set instead ([Environment](reference/environment.md)).

### `REPOS_PATH`

Where your code clones live — one directory, or a colon-separated list of them. It has a sensible built-in default, so most readers never need to set it. The command resolves a repository under it and hands `code-scanner` the repository's absolute path — no agent reads `REPOS_PATH` itself. The clones there also show whether the code of an Epic is merged: [`/epic-report`](commands/epic-report.md) goes by them, and so does `/dev-workflows:implement` before it builds on the code of another Epic. Beside the specs repository they are found too, and `/dev-workflows:implement` and `/product-workflows:epics` also look in the folder that holds the repository the session stands in. Where a repository in which an Epic was built has no clone in any of these places, that stays [not decided](reference/what-an-epic-needs.md#what-is-not-decided).

### `DOCS_PATH`

A **read-only** clone of your shipped product documentation, used by `docs-grounder` to ground a draft against what is already published. Never written to as a grounding root — a `docs-workflows` command that resolves `$DOCS_PATH` as the documentation repository it edits writes into it, which is a different use of the same path; every grounding miss is a silent, non-blocking skip.

### `ARCHITECTURE_REPO_PATH`

A clone of your organisation's architecture repository — its technology radar, standards, principles, patterns and ADRs — used by `architecture-grounder` to ground an ARD, a specification or a design in what the organisation already requires. Grounding never writes it: it fetches it, and pulls it only where you say so. Only `/product-workflows:init-architecture`, which sets one up for a project that has none, `/product-workflows:promote-decisions` and `/product-workflows:apply-decisions` write an architecture repository, each on a branch of its own; unset, the architecture-repository grounding is off, while the team's harvested decisions under `$SPECS_PATH/architecture/` are still read where they exist.

### `GIT_USER_INITIALS`

Your branch identifier. Branch naming is repo-rule-first: where the target repo's own documented convention has a name-or-initials segment, this fills it; where that convention has none, the variable is unused for that repo; and where the repo documents no convention at all, this is the whole branch prefix.

### `DEV_WORKFLOWS_COST_PRICES`

An optional path to your own price table, overriding the bundled `references/cost-prices.yaml` that session-cost reporting prices tokens against. It is the variable of the thirteen the family itself defines that you are least likely ever to set — the bundled defaults are used until you do. It keeps its original name so a setting already exported on a working machine is not silently ignored.

### `WORKFLOWS_FABLE_ESCALATION`

Whether `/dev-workflows:implement` writes the code of a HIGH-RISK change on Fable rather than on the model it would otherwise use: `ask`, the default, asks you before the run's first HIGH-RISK coding step, stating how Fable's per-token price compares with that model's; `always` takes Fable and `never` keeps the other model, without asking. It does not apply to a run that fixes a security finding, or cannot rule one out, which is never escalated; to a run under `--enforce-model` or on a session already on Fable or Mythos, where the model is decided already; or where Fable is not reachable. It is no run flag and has no command-line form: for one run on Fable, `--enforce-model=fable` runs every subagent of that run on Fable, the planner, the reviewer and the scanners too. [Environment](reference/environment.md#workflows_fable_escalation) has the rest.

### `XDG_STATE_HOME`

Where a command that keeps a **run folder** keeps it: its working state for one run, so that a run stopped mid-way — a crash, a container restart, usage limits — continues when you run the same command again on the same machine. It is the XDG Base Directory specification's variable, not this family's own, and unset it is `~/.local/state`. In a container, keep that directory across restarts, or point this variable at one the container keeps. A run that cannot make or write its folder goes on without one, after a one-line note. [Environment](reference/environment.md#xdg_state_home) has the rest.

### `WORKFLOWS_STATUSLINE_PLAN_USAGE`

Set to `1`, it has the [status line](commands/statusline.md) also show the usage limits Claude Code does not pass to it: an Enterprise seat's monthly usage budget and the per-model weekly windows. It is off until you ask for it, because the status line then sends your Claude Code login token to Anthropic's usage endpoint. [Environment](reference/environment.md#workflows_statusline_plan_usage) has the rest.

### `WORKFLOWS_ANSWER_RECOMMENDED`

`on` or `threats`: every session answers a question with its recommended option by itself, `threats` also what becomes of a threat, as where another Epic has it or its risk is accepted, and that an Epic relies on another one that holds the work already. Approvals, and whatever throws work away, still reach you. [`/workflows-core:answer-recommended`](commands/answer-recommended.md) does the same for one session, and what you type there wins over the variable.

- **With [ai-containers](https://github.com/ihudak/ai-containers)**, put the line `WORKFLOWS_ANSWER_RECOMMENDED=threats` into `.ai-containers/container.env` in your project, and start the container anew. That file is committed as a rule, so the setting holds for everybody who works on the project.
- **For you alone, or without a container**, put `{"env": {"WORKFLOWS_ANSWER_RECOMMENDED": "threats"}}` into the project's `.claude/settings.local.json`, or only the `env` part where the file is there already, and restart the session.
- **Not in your shell's profile**: every session of the machine would take it, those in the background too.

[Environment](reference/environment.md#workflows_answer_recommended) has the rest.

### `WORKFLOWS_SKIP_COSTS`

Persistent default for the `--skip-costs` run flag every applicable command accepts — the command still advances the session-cost checkpoint, but never writes a cost entry. [Run flags](reference/environment.md#run-flags) lists the flags and the values each accepts.

### `WORKFLOWS_SKIP_FEEDBACK`

Persistent default for the `--skip-feedback` run flag — narrows an applicable command's maintenance phase to bug capture only, dropping the in-session Lessons Learned report. See [Run flags](reference/environment.md#run-flags).

### `WORKFLOWS_CHECKS_FIRST`

Persistent default for the `--checks-first` flag of `/dev-workflows:implement` and `/dev-workflows:fix`: their lint, build, type-check and tests run before the Opus review of a change instead of after it, and again after it only where the review changed a file. See [Run flags](reference/environment.md#run-flags).

### `WORKFLOWS_ENFORCE_MODEL`

Persistent default for the `--enforce-model` run flag — pins every subagent an applicable command dispatches to one model (an alias, a full model id, or `routing` for no enforcement), bypassing model-routing's own per-step selection. Where the agent tool selects models by family only, a version-specific value is honoured only for its family's newest model and runs as the family name; the harness picks the version. [Run flags](reference/environment.md#run-flags) lists every value it accepts.

## Several containers at once

Containers that mount the same folder share one checkout: when a run in one of them switches the branch, the files change under all the others. [ai-containers](https://github.com/ihudak/ai-containers) can give each container copies of its own instead. Put `SANDBOX_COPIES=on` into `sandbox.local.env`, in your project's `.ai-containers` folder. Each launch then gives its container a **set**: a copy of the project and one of your specs repository. For every other repository that runs write to, such as your documentation, put `:copy` behind its path in `EXTRA_MOUNTS`. [Container copies](https://github.com/ihudak/ai-containers/blob/main/docs/container-copies.md) has the rest.

- **You set nothing more here.** The project's folder has the number of its set in its name, such as `/workspace/bookstore-1`; every other copy stands at its usual place. The commands find a repository by its `origin`, whatever its folder is called, as long as the container has one clone of it.
- **What a run writes into a repository is in its set alone until it is pushed.** To go on with work that stopped, start a container with the same set, `./runme.sh --copy 1`. Its branches and uncommitted files are there, and `claude --continue` finds its conversation.
- **After a merge, run [`/workflows-core:after-merge`](commands/after-merge.md) in a container with the set the branch was pushed from.** It deletes the merged branches there. A set that still holds one counts as unfinished, so no other container gets it. Sets that share a `~/.claude` share the records of your pull requests too, so run the command again until it finds nothing more: a first run can [pass over a branch](commands/after-merge.md#limits-and-the-way-out-of-each). A second checkout that an agent made with `git worktree` stays, and can hold the set as well: [Second checkouts](https://github.com/ihudak/ai-containers/blob/main/docs/container-copies.md#second-checkouts) has the two commands for it.

## Install the status line

**Worth doing before your first real run.** Two things come out of it.

The visible half is a permanent multi-line status line at the bottom of your terminal — edition, machine, container, account, session identity, git state, context usage, running cost, tokens, and rate limits — so you can see a long command spending your budget while it spends it.

The half you don't see is the **status-line cross-check**: Claude Code's own reported cost, captured per render, which the cost phase differences into a per-invocation delta. Where that disagrees with the computed figure over a window with no compaction, the gap is the signal that the bundled price table has drifted; a compaction is billed but leaves no token usage in the transcript, so a window holding one — its entry says `compactions:` — runs Claude Code's figure ahead by what it cost. See [the status-line cross-check](reference/session-cost.md#status-line-cross-check).

```
/workflows-core:statusline
```

Claude Code ships its own built-in `/statusline` command, so typing the bare form reaches that instead of [this plugin's](commands/statusline.md) — always use the qualified form.

## The other eleven commands

Four of them are how you tell the plugin family it got something wrong: [`/feedback`](commands/feedback.md) logs a note in your own words — type it qualified, `/workflows-core:feedback`, since Claude Code's built-in `/feedback` takes the bare form — while [`/prompt`](commands/prompt.md), [`/prompt-brainstorm`](commands/prompt-brainstorm.md) and [`/prompt-grill-me`](commands/prompt-grill-me.md) capture a correction you just made and then act on it — directly, by redesigning it, or by grilling it. The fifth, [`/frames`](commands/frames.md), rebuilds the index an exported design frame set must carry before anything else can read it. The sixth, [`/diagnose-session`](commands/diagnose-session.md), reads a session's transcripts and reports, with evidence, what happened in a run that went wrong.

The seventh, [`/after-merge`](commands/after-merge.md), is for each time you have merged the pull requests a run opened. It checks that they really merged, brings each repository back to its default branch, deletes the merged branches on your machine, and names the next command. A run that pushes a branch for you to merge prints `After you merge, run /workflows-core:after-merge.` as a reminder.

The next two help with a PRD that has many Epics. [`/epic-report`](commands/epic-report.md) shows where each Epic stands, whose it is, what it waits for, and which step comes next, by the rules on [What an Epic needs](reference/what-an-epic-needs.md). [`/answer-recommended`](commands/answer-recommended.md) has the session take the recommended answers by itself, so that a long command such as `/specify` or `/design` interrupts you less. It is off until you type it, or set [`WORKFLOWS_ANSWER_RECOMMENDED`](#workflows_answer_recommended).

The last two are for [Watchbill](https://github.com/ihudak/shipwright-watchbill), a server that shows on one page which of your sessions run where and which one needs you. [`/watchbill`](commands/watchbill.md) sets up the command that connects this machine to it, and [`/project`](commands/project.md) gives a specs repository the name the page shows.

See the [documentation index](README.md) for everything else, including the [Workflow overview](workflow.md).
