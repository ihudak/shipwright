# /epic-report

A PRD has many Epics, and several people work on them. This command shows in one report where each Epic stands, whose it is, what can start now, and what waits for what, with the next command for each.

## Synopsis

```
/workflows-core:epic-report <PRD-KEY> [me|team|unassigned|<name>]
```

- **`me`**, or nothing: the Epics that are yours, by the name git knows you by in the specs repository.
- **`team`**: all of them, with their owners.
- **`unassigned`**: those that nobody owns.
- **A name**, or a part of it: the Epics of that person.

It takes the key of a PRD. For the key of an Epic it stops and names the PRD's. It takes no [run flag](../reference/environment.md#run-flags).

## Who runs it

Anybody, in any role, whenever the question comes up. It belongs to no phase of the pipeline; [Workflow overview](../workflow.md#cross-cutting-commands) lists it with the other commands that stand beside one. It is quick and does not judge: `/dev-workflows:ready` is the thorough check of whether a phase is really finished.

## What the report holds

1. How many Epics there are, how many are done, and how many can be worked on now.
2. **What can start now**, with where the Epic stands, its repository and the next command.
3. **What has to wait**, and for which work of which Epic.
4. **What is built and still needs something**: a missing check, open follow-ups, code that is not merged.
5. **What one Epic asks of another and nobody has taken up**, with the command that finds the request. Requests to an Epic that is built come first, since nobody may look at it again.
6. **Epics without an owner**: for one person, those that fit their own work best.
7. **Requirements that no Epic covers**, with the Epic that would fit.

## Where an Epic stands

| Shown as | What it means |
|---|---|
| `drafted` | Its `epic.md` is merged, and no specification yet. |
| `specified`, `designed` | Its specification, or its design, is merged. |
| `code written, not checked` | `/dev-workflows:implement` or `/dev-workflows:fix` recorded work, and `/dev-workflows:conformance` has not run. |
| `code merged, not checked` | The same, and the code is on its repository's default branch. |
| `code changed after the check` | Work was recorded after the last conformance check. |
| `checked, code not merged` | The check has run, and the code still has to merge. |
| `checked, merge not known` | No clone of the code repository was found on this machine. |
| `done` | Checked, and merged. |

Only what is on the default branch counts. Where a branch of the specs repository holds newer documents of an Epic that is not built yet, the next step is to merge that branch. One that holds nothing but unfinished documents, which a stopped run left and somebody pushed, is not named for merging: the next step is the command that goes on with the document. So it is where somebody has merged one.

**A document that is out of date comes first.** Where a specification changed after the design was made from it, say, the next command is the one that revises the design, and the one after it is named too. It is the same check every command makes before it builds, so what you accepted there counts here.

**Then come open questions**, of the document the next command builds on: a specification's before `/dev-workflows:design`, a design's before `/dev-workflows:implement`. Questions left in the specification of an Epic that is already designed are counted, and hold nothing up: `/dev-workflows:implement` goes on past them, and answering them now would make the design out of date.

## What Epics ask of each other

A specification or a design that needs something of another Epic says so in a line of its own, `Asked of [[<KEY>]]: …`. That Epic's next `/product-workflows:specify`, `/product-workflows:update-spec`, `/product-workflows:epics` or `/dev-workflows:design` run finds it. The report compares each such line, and each open note in an `epic.md` that names another Epic, with what the asked Epic's documents say now. It lists those that nothing there meets; apart from them those the asked Epic has declined, and those whose key belongs to no folder. Of the requests that are met it gives the number. A request on a branch that is not merged is not in the list.

## Who owns an Epic

The first of these that names somebody:

1. **An `assignee:` line in the head of its `epic.md`**, such as `assignee: Ana Ruiz`. Write it by hand, use the name git knows the person by, and merge it like any other change. `/product-workflows:epics` keeps the line, and no document becomes out of date by it.
2. Whoever made the last commit of an open branch with a specification, a design or a record of the Epic.
3. Whoever committed most often to the Epic's merged documents.

The report says where it had to go by who wrote the documents. A person who commits under several names counts once, where the names share an address. No address is shown.

## What it reads, and what it changes

It reads the default branch of your specs repository, `$SPECS_PATH`, and of the code clones it finds in `$REPOS_PATH` and beside the specs repository. It never reads your checkout. It runs `git fetch` for them first, and works with what was fetched last where that fails, and says so. No file, branch or checkout changes, and it leaves no cost entry and no feedback.

It needs no hosting service and no tracker. Where an Epic has a `workitem_key`, the report shows that ID beside it.

**What it cannot know:** work that nobody has pushed, and a dependency that the Epic's `## Dependencies` section does not name.

## Where to go next

Type the command the report names for your Epic. For new requirements that no Epic covers, `/product-workflows:epics <EPIC-KEY>` takes one into an Epic that exists, and `/product-workflows:epics <PRD-KEY>` drafts new Epics.
