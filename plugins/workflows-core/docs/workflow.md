# Workflow

`workflows-core` runs no pipeline of its own. It is the shared foundation the workflow plugin family draws on — the reference corpus, the `model-routing` and `specs-git` skills, and seventeen agents — plus twelve commands that sit beside a pipeline rather than inside one.

```mermaid
flowchart TD
    subgraph CORPUS["What every sibling plugin reads"]
        refs["references/ — addressing, git + phase handoff, escalation, triage, emission"]:::core
        parts["reference-parts/ — the generated parts of the references that load by part, and the entry-point files of require-on-main, branch-check and handoff-to-main"]:::core
        loader["skills/reference — the loader a sibling reads the corpus through"]:::core
        skill["skills/model-routing"]:::core
        specsgit["skills/specs-git — runs a run's specs-repository start, gates, handoff and end"]:::core
        agents["agents/ — adr-drafter · answer-applier · architecture-grounder · chapter-planner · chapter-reviewer · code-scanner · defect-reporter · doc-fixer · docs-grounder · frame-describer · impl-maintenance · overlap-reader · promotion-scout · question-planner · session-analyst · sibling-reader · threat-checker"]:::core
    end
    subgraph CROSS["Cross-cutting commands"]
        setup["/workflows-core:statusline — install the status line"]:::core
        repair["/frames — (re)build a design/ frame-set index"]:::core
        improve["/workflows-core:feedback · /prompt · /prompt-brainstorm · /prompt-grill-me"]:::core
        diagnose["/diagnose-session — why a run went wrong, with evidence"]:::core
        aftermerge["/workflows-core:after-merge — after you merge"]:::core
        epicreport["/epic-report — where every Epic of a PRD stands"]:::core
        answer["/answer-recommended — a session takes the recommended answers"]:::core
        wall["/watchbill — set up the command that connects this machine to a Watchbill server"]:::core
        projectname["/workflows-core:project — name a project for Watchbill"]:::core
    end
    pipeline["a sibling plugin's pipeline command"]:::other

    refs --> loader
    refs -->|generated| parts
    parts --> loader
    loader --> pipeline
    loader -->|"a start, end, gate or handoff request made through it"| specsgit
    skill --> pipeline
    specsgit --> pipeline
    agents --> pipeline
    pipeline -->|a bad result you corrected| improve
    pipeline -.->|its transcripts| diagnose
    diagnose -.->|a summary you choose to log| improve
    pipeline <-.->|"once you merge its pull requests — and back, with the next command"| aftermerge
    setup -.->|status-line cross-check| pipeline
    epicreport -.->|the next step for each Epic| pipeline
    answer -.->|answers its questions| pipeline
    repair -.->|"a readable frame-set index — design grounding in /product-workflows:prd-ground needs one"| pipeline

    classDef core fill:#ede9fe,stroke:#6d28d9,color:#4c1d95
    classDef other fill:#f3f4f6,stroke:#6b7280,color:#1f2937
```

The four solid edges into `a sibling plugin's pipeline command`, from the loader, the routing skill, the `specs-git` skill and the agents, are the whole point of this plugin: a command in `dev-workflows`, `product-workflows`, `docs-workflows` or `security-workflows` reads a reference here, loads the routing skill here, runs its specs-repository start, gates, handoff and end here, and dispatches an agent here, so the same rules bind every plugin in the family rather than being copied into each.

**`skills/reference` is why the corpus edge goes through a node instead of straight across**, and it is the mechanism the whole shared corpus turns on. `${CLAUDE_PLUGIN_ROOT}` resolves to the *reading* plugin, so a sibling cannot open a file in `references/` by path — its own plugin root names itself. It calls `Skill(skill: "workflows-core:reference", args: "<name>")` instead, and the skill resolves the path on the caller's behalf. `skills/model-routing` is the same trick applied to one specific reference, kept separate because the classification rules are loaded at one fixed point in every pipeline command and a named skill says so where an argument string does not. `skills/specs-git` is the same trick applied to a script: a command calls it for the specs repository's start or end, a gate or the handoff, or makes that request of the loader, which hands it on rather than reading the reference, and the skill runs `scripts/specs-git.py`, which does the git work and asks nothing. All three are listed in [References and skills](reference/references.md#skills).

## Requests between Epics

The Epics of a PRD are specified, designed and built in separate runs, and one of them often needs something that another has to build. It asks for that in a line of its own document, and the other Epic answers in a line of its own, so that no run writes in another Epic's folder. One script, which the `epic-requests` skill runs, reads these lines for the five commands below and works out where each request stands and what comes next. No agent decides that.

- **The runs that write an Epic's documents.** `/product-workflows:epics`, `/product-workflows:specify`, `/product-workflows:update-spec` and `/dev-workflows:design` ask you about each request that waits for the Epic they work on, and write the answer you choose. Where a requirement of that Epic holds the work already, they answer without a question and say so.
- **The same runs, on the Epic that asked.** They tick what has been accepted as asked or refused. A request that was accepted with a change gets no tick until that Epic has said whether the change is enough, unless a check has refused it meanwhile. Before any question about the content, they ask you whether a change is enough, what became of a request whose Epic no longer exists, and what is to become of work that was refused. For that, an agent holds the work against every other Epic of the PRD, and a script looks up what the agent quotes and puts the solutions in order. You choose one, and a refused request without a solution ends the run before it writes the document. The runs also look for work that the Epic leaves to another one that does not hold it. They ask you about it in the same way, and go on where you leave it open.
- **The check.** `/dev-workflows:conformance` looks in the code for everything that an answer has taken in. Before you accept there that some of it falls short, it says which request this refuses. Where it cannot read the requests, it stops before it looks at any code.

[Requests between Epics](requests-between-epics.md) shows each of these lines with an example, says what every state means, how to write an answer by hand, and what to do [after a refusal](requests-between-epics.md#after-a-refusal).

## What each Epic needs

Which command an Epic needs next, for which other Epics it waits, and what of this nobody can tell for certain, is worked out by one script, `scripts/epic-needs.py`. It goes by the lines about waiting in each `epic.md`, by the history of the specs and by the clones of your code. No agent judges any of it. Three commands show its answer, so all three go by the same rules:

- **The report.** [`/epic-report`](commands/epic-report.md) shows it for the Epics of a whole PRD.
- **The start of a build.** `/dev-workflows:implement`, on an Epic, runs the script before it changes anything. Where the code of an Epic on which this one depends is not merged, where that Epic is one without code, or where something of this is not decided, it asks you whether to stop or to go on. Where nobody can answer, it stops.
- **The plan and the review of Epics.** `/product-workflows:epics` takes from it in which order the Epics come and which of them wait for each other in a circle. For the Epics that it writes, it asks you about each circle, and about each line that does not say clearly for whom the Epic waits, before it hands an `epic.md` off.

[What an Epic needs](reference/what-an-epic-needs.md) holds the rules, and the form of the lines that say for whom an Epic waits.

## Cross-cutting commands

These run outside any role pipeline, at any time:

- **Plugin improvement.** [`/feedback`](commands/feedback.md) logs a note about the plugin itself — it collides with Claude Code's built-in `/feedback`, which sends feedback to Anthropic, so type the qualified `/workflows-core:feedback`; [`/prompt`](commands/prompt.md), [`/prompt-brainstorm`](commands/prompt-brainstorm.md), and [`/prompt-grill-me`](commands/prompt-grill-me.md) turn a correction you just made into logged feedback plus a fix — applied directly, redesigned with `superpowers:brainstorming`, or grilled inline.
- **Epics at a glance.** [`/epic-report`](commands/epic-report.md) shows where each Epic of a PRD stands, whose it is, which can start now and which wait for what, with the next step for each. It reads your specs repository, with what is not merged there yet, and the clones of your code, and changes no document, local branch or checkout.
- **Fewer questions.** [`/answer-recommended`](commands/answer-recommended.md) has one session take the recommended option of each question by itself, so that a long command runs with few interruptions. Threats are answered so too where you say `threats`, and a variable switches either on for a whole project or container. What needs you still reaches you, and every answer it took is listed in the specs repository.
- **Session diagnosis.** [`/diagnose-session`](commands/diagnose-session.md) reads a session's transcripts — this one, or a past one — and reports what happened in a run that went wrong, a `path:line` behind every finding. It says whether the family was involved and where, proposes no fix, and leaves you a ready-to-run `/workflows-core:feedback` line when it was.
- **After a merge.** [`/after-merge`](commands/after-merge.md) is for the moment after you merged the pull requests a run opened. It checks that each one really merged, brings each repository back to its default branch, deletes the merged branches on your machine, and names the next command, which is why its edge in the diagram points both ways. Every run that pushes a branch for you to merge reminds you of it.
- **Setup.** [`/statusline`](commands/statusline.md) installs the family's multi-line status line. It collides with a Claude Code built-in of the same name, so type the qualified `/workflows-core:statusline`.
- **Sessions on a wall.** [`/watchbill`](commands/watchbill.md) sets up the terminal command that connects this machine to a Watchbill server, which shows which sessions run on which machine and which one needs you. Its edge to the pipeline is none: the reporter only reads.
- **A project's name.** [`/project`](commands/project.md) gives a specs repository the name under which Watchbill shows its sessions, and changes it later. It writes one file, as a pull request of its own, and touches no checkout.
- **Specs-tree repair.** [`/frames`](commands/frames.md) (re)builds the frame-set index of any folder holding exported design frames — a BRD, PRD, or Epic folder alike — so a set somebody dropped in by hand becomes readable, and offers the indexes and their pictures in one pull request. `/prd-ground` alone reads them, on a slice's folder or an idea-route PRD's, never a BRD's own or an Epic's. It advances no phase and grounds nothing.

None of the twelve advances a pipeline phase. What six of them share with the pipeline is the cost ledger: five are charged to the phase of the command they are correcting or the folder they are acting on, `/diagnose-session` to `plugin-feedback`, while `/statusline`, `/after-merge`, `/epic-report`, `/answer-recommended`, `/watchbill` and `/project` emit no cost entry at all — see [Roles and phases](roles-and-phases.md).

For every command of the five plugins on one diagram — by role, coloured by plugin, with the deliverable each hands the next — see the [Family map](family-map.md).

See the [documentation index](README.md) for everything else.
