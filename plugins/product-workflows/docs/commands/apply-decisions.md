# /apply-decisions

Carries accepted architecture decisions into the chapters of an architecture repository — its standards, patterns, principles, reference architectures, radar and glossary, and its templates, tests and contribution rules where a decision bears on them. You approve every edit before it is written, and the run opens one pull request.

## Who runs it

The product architect, once a decision is accepted: after an ADR from [`/promote-decisions`](promote-decisions.md) has been accepted and merged, after [`/harvest-decisions`](harvest-decisions.md) has recorded the decisions of a merged ARD, or when an ARD has left an architecture review open. Start it in a session whose project is the architecture repository.

## Synopsis

```
/product-workflows:apply-decisions [--list] [--skip-feedback] [--enforce-model=<model>]
```

- `--list` shows what is waiting and ends. No agent runs and nothing is written.
- Run flags: `--skip-feedback` and `--enforce-model`. The command emits no cost entry, so `--skip-costs` does not apply.

## How it runs

```mermaid
flowchart TD
    adrs["accepted ADRs"] --> collect
    records["team decisions — $SPECS_PATH/architecture/"] --> collect
    ards["ARD statements and open architecture reviews"] --> collect
    ledger["applied.yaml — what is already settled"] --> collect["Phase 0 — Guards, and what is waiting"]
    collect -->|"--list"| shown["the list, and the run ends"]
    collect --> gate["Phase 1 — Classify + model gate"]
    gate --> plan["Phase 2 — Plan: chapter-planner proposes the exact edits"]
    plan --> settle["Phase 3 — Conflicts and reviews: you decide each"]
    settle --> approve["Phase 4 — Approve: by number, then every edit in full"]
    approve -->|"Go ahead"| write["Phase 5 — Write and check: edits, applied.yaml, the repository's tests, chapter-reviewer"]
    approve -->|"left out"| later["comes back next run"]
    write --> handoff["Phase 6 — Hand off: one pull request"]
    handoff --> feedback["Phase 7 — Session maintenance & feedback"]
    handoff -.->|"merged"| ledger
```

1. **What is waiting.** A bundled script reads both repositories on their default branches and lists each accepted ADR, each live team decision and each statement of an ARD's rule-bearing sections — *Stack & invariants*, *Contracts*, *Cross-repo / component approach*, *Edge cases & risks* — that `applied.yaml` holds no outcome for. It adds the ARDs' open architecture reviews, every place a chapter still cites a decision that has been superseded, withdrawn or turned down — by its id, its number or a link to its file — and every entry of `applied.yaml` whose decision is gone. A decision its ARD has withdrawn, replaced or reworded since the last harvest is not offered: the run names it and suggests harvesting first. One that its ARD comments out or no longer holds is still offered, since its record stays live, and the run says so: give it **Withdrawn:** in the ARD and harvest again to retire it. It also names a heading in an ARD that it does not know, since nothing under such a heading is read, and an ADR that still says it is accepted though another has replaced it. A chapter whose file name holds a line break, a mark nobody sees or another sign that could mislead you is named by its folder and left out: rename it, or see to it by hand. An ADR with no `id:` whose file name holds a space goes by its number where no other file has it. Otherwise it is left out, and named, until you give it an `id:`. Then, save with `--list`, the repository's own tests run, before anything is planned: where one fails already, you are asked whether to go on.
2. **Plan.** `workflows-core:chapter-planner` (Opus, read-only) reads the whole repository and proposes, for each decision, the exact text to change and where, with its source — or says why nothing has to change. Where the code repositories are cloned under `$REPOS_PATH`, it also looks whether a rule is built yet, so that a chapter can say what is still missing. Decisions that concern one team alone are gathered in one row, which names each team decision in it. More than 60 decisions are planned in several steps, one after another.
3. **Conflicts and reviews.** Where a decision breaks a standard, or an ARD asks to depart from one, you decide: change the standard, add an exception with its reason and its end, or refuse. Against an accepted ADR, you can ask for one that supersedes it: the decision then waits, and comes back to you once that ADR is accepted, or once it is turned down; against the radar, you can move a technology to another ring, add it, or refuse it. Where the decision or its ARD gives the reason and the end, the question shows the wording drafted from them, for you to take or replace. A rule in the same decision that breaks nothing is still written where you refuse the rest. Decisions that break the same rule in the same way share one question; where they come from different PRDs, you can answer them one by one.
4. **Approve.** You answer the list by number: apply, change, not needed with a reason, or nothing at all, which leaves the row for the next run. Then you see every edit in full, with the text it takes out where it takes any, and the branch it will go on, before **Go ahead**.
5. **Write and check.** The run makes the edits, keeps the catalog in step, records each outcome, and runs the repository's whole test suite. `workflows-core:chapter-reviewer` (Opus, read-only) then holds the result to the decisions: no stronger and no weaker than what was decided, no exception lost, every rule sourced, no two chapters saying different things, nothing taken out that is still in force, nothing changed that you did not approve, nothing recorded as applied that no chapter says, and nothing recorded as one team's that binds others. Its corrections come to you in one list, to take as it stands or one by one.
6. **Hand off.** One pull request in the architecture repository.

**The first run on a repository you have kept by hand** finds no `applied.yaml`. It asks about every ADR and team decision the chapters already cite by its id: go through them one by one, which it recommends, since a chapter can cite a decision and leave out its main rule, or record them all as applied, their text not compared. An entry recorded so says it in its note; delete it from `applied.yaml`, and the next run compares that decision. ARD statements are never recorded that way: a chapter that cites an ARD's section does not say which statement it took, so each is read against the chapters.

## What it needs

- **A writable architecture repository**: the session's own project — one holding an ADR folder and a catalog or radar file — or `$ARCHITECTURE_REPO_PATH` where that clone is writable. Where both are architecture repositories, and different ones, the run asks which. Its checkout must be clean, on its default branch and level with origin. A completed run returns it to that branch.
- **`$SPECS_PATH`**, read on its default branch. With no team knowledge base there, the run works from the ADRs and from the ARDs' statements and reviews, and names the ARD decisions it leaves out.
- **`python3`** — what is waiting is found by the bundled script `scripts/architecture-apply.py`. `uv` is optional: it runs the repository's own tests, on your machine, once before anything is proposed and again after the edits; without it the run says they did not run.
- **A full clone** of both repositories. The bundled script fetches nothing and runs no program the repository's own git configuration names, so in a partial clone, made with `--filter`, it stops where a file or folder it needs was never fetched, and the run stops with it. The run's other git calls are plain ones.
- **`$REPOS_PATH`** (optional): code clones, to tell what is built from what is not.
- **`gh`** (optional): it opens the pull request. On GitLab the push opens the merge request itself; on another host `gh` does not serve, the branch is pushed and you open the request yourself; with no remote, the result stays a local branch, for you to merge.

## What it produces

- **The chapters**, edited on a branch, with a pull request that lists each decision, what it changed, what was refused and what was left out. No ADR is ever edited.
- **`applied.yaml`** at the repository's top level: one entry per decision settled — `applied` with the chapters that say it, `not-needed` or `refused` with the reason, or `needs-adr` with the ADR to supersede. You may correct it by hand; the next run says which line it cannot read rather than guessing.

**Teams that share an architecture repository**, each with a specs repository of its own, share the ledger too. Each entry names the specs repository it came from, and a run touches only its own; another team's entries are counted in the report and left as they are. If you rename a specs repository or move it to another owner, correct its name in `applied.yaml`, or its decisions are listed again. An ARD file or folder given another name has its decisions listed once more too, each with what you answered before.

It writes nothing in the specs repository but the session's own feedback.

What looks like a password or a token is taken out of the commit message and the pull request before they go out, `[left out: looks like a password]` in its place; [what that does not see](promote-decisions.md#what-is-taken-out-of-a-text-before-it-goes-out). What looks like a secret in the lines a commit adds is [asked about first](promote-decisions.md#a-question-about-what-a-commit-adds).

## Gates

Each of these stops the run before anything is written:
- `APPLY_NEEDS_ARCHITECTURE_REPO`, `APPLY_ARCHITECTURE_NOT_A_REPOSITORY`, `APPLY_ARCHITECTURE_READ_ONLY` — no architecture repository, which [`/init-architecture`](init-architecture.md) sets up, a folder of a larger repository or one git does not open, or one it cannot write; a dirty clone, or one off its default branch, ahead of origin or behind it, stops it too;
- `APPLY_NEEDS_SPECS_PATH` — `$SPECS_PATH` is unset;
- `APPLY_LEDGER_UNREADABLE` — a line of `applied.yaml` cannot be read;
- `APPLY_RUN_PENDING` — an earlier run's branch, here or on origin, is not merged: its outcomes are not on the default branch yet, so everything it settled would be proposed again;
- a session not on Opus, Fable or Mythos, unless you override.

**A test of the repository that fails already**, on the default branch, is named before you approve anything, and the run asks whether to go on. Stopping is recommended (`ARCHITECTURE_TESTS_FAILING`): such a test cannot check what the run writes. Where something this run has waiting would mend it, the question says so. Where you go on, the report and the pull request name it, and the tests that did not run. Tests that leave files in the clone stop the run too (`ARCHITECTURE_TESTS_WRITE`).

A test that fails only once the edits are in stops the run before the commit, on its branch: fix it, commit everything there with `applied.yaml` and merge the branch, or discard it and run again. The reviewer's `BLOCK` takes one round of fixes; whatever it still finds is shown before you are asked to push.

## Example

```
/product-workflows:apply-decisions --list
/product-workflows:apply-decisions
```

The first shows two accepted ADRs, three team decisions and one open review. In the second you apply both ADRs, keep two of the decisions with their team, leave the third for later, and grant the review an exception until the next release. The pull request changes two standards, a pattern and the glossary.

## What it offers next

It asks no next-step question. The report names what each settled review leads to: the next [`/create-ard`](create-ard.md) refine ticks one you allowed and puts one you refused back to its architect, and the next [`/promote-decisions`](promote-decisions.md) run offers to supersede each ADR you asked to, for a review or for any other decision. Before you run this command again, merge the pull request and run `/workflows-core:after-merge`, which the run names once it has pushed: it checks the merge, brings the clone back to an up-to-date default branch, where the next run starts, and deletes the merged branch.

## See also

- [`/harvest-decisions`](harvest-decisions.md) — keeps the team decisions this command reads.
- [`/promote-decisions`](promote-decisions.md) — proposes the ADRs it carries once they are accepted.
- [`/init-architecture`](init-architecture.md) — sets up the architecture repository, for a project that has none.
- [Workflow overview](../workflow.md#architecture-knowledge-base) — where the three stand.
