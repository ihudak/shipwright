# /epic-report

A PRD has many Epics, and several people work on them. This command shows in one report where each Epic stands, whose it is, what can start now, and what waits for what, with the next step for each. What it says of an Epic follows from fixed rules, which [What an Epic needs](../reference/what-an-epic-needs.md) explains: no model judges which Epic waits for which.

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

1. **How many Epics there are**, how many are done, and how many can start now. Ahead of it stands each repository that could not be fetched, with the time of its last fetch and, where several clones of it are read, the folder of the one that it is about. Below it stands what concerns the whole PRD, each thing once: the ARD or the specification of the PRD where it is out of date, or where an answer alone makes it count as up to date, with the document that holds the answer and who committed it, [as the commit states it](../reference/what-an-epic-needs.md#when-a-document-or-code-is-behind), and each answer about one of the two that counts for nothing, with the reason; one `/product-workflows:epics` command for all the Epics that need it now; and each circle of Epics that wait for each other, with the lines that close it and what opens it.
2. **What can start now**, with where the Epic stands, its repository, the commands it needs with the reason for each, and the next step.
3. **What has to wait**, for which design or code of which Epic, whether that has to be merged, and what brings it on.
4. **What is built and still needs something**: a missing check, open follow-ups, code that is not merged, a document or code that is out of date. Behind it come the Epics that need nothing because they are without code or another Epic took them over, and those with nothing to do of which something is to be said all the same, such as notes on a branch that nobody has merged.
5. **What one Epic asks of another and nobody has taken up**, with the command that finds the request. Requests to an Epic that is built come first, since nobody may look at it again.
6. **Epics without an owner**: for one person, those that fit their own work best.
7. **What is not decided**: each thing that nobody can tell from what is there, with its cause, the line or the file that it is about, and what settles it. Each requirement that no Epic covers is one of them, with the Epic for which an earlier plan meant it, where there is one. The success metrics that no Epic covers stand together and need no command.

An Epic can start now where its next step is a command for the Epic itself. The Epics of a list come in the order in which they build on each other, and otherwise by number. Beside an Epic stands what more there is to know of it: what is out of date and by which document above it, each version of a document that is not merged, with its branch and who committed last to it, an answer by which alone a document counts as up to date, with what it accepts or that the document does not name its sources, and each line on what the Epic waits for that has changed since its specification or design was built.

## Where an Epic stands

| Shown as | What it means |
|---|---|
| `not written` | It has no finished `epic.md` yet, only a draft or a change of somebody's own. |
| `drafted` | It has a finished `epic.md`, and no specification yet. |
| `specified`, `designed` | It has a finished specification, or design. |
| `code written, not checked` | `/dev-workflows:implement` or `/dev-workflows:fix` recorded work, and `/dev-workflows:conformance` has not run. |
| `code merged, not checked` | The same, and the code is merged in every repository that the record names. |
| `code changed after the check` | Work was recorded after the last conformance check. |
| `checked, code not merged` | The check has run, and the code still has to merge. |
| `checked, merge not known` | The check has run, and whether the code is merged is not decided. The report says why, such as a repository without a clone on this machine. |
| `done` | Checked after its last change, and merged in every repository that the record names. |
| `built` | Its `epic.md` says that it has no code, and an implementation record is there all the same. |

A document or code that is out of date does not change where an Epic stands: one that is done stays done, and the report names what is out of date with it. [When code counts as merged](../reference/what-an-epic-needs.md#when-code-counts-as-merged) says what `merged` means here.

**A finished document counts as soon as it is written.** Where it stands on an open branch, the next step is the merge of that branch. Where your clone alone holds it, the next step is the command that hands it off, or, for an implementation record, to commit and push it. One that is not finished, which a stopped run left, does not count: beside a finished one it changes nothing, and where there is none, the Epic still needs the command that goes on with it. Only an unfinished `epic.md` on an open branch does more: where the Epic would need `/product-workflows:epics`, or has no finished `epic.md`, that branch has to be merged or settled first, in the place of the command. [Documents that are not merged yet](../reference/what-an-epic-needs.md#documents-that-are-not-merged-yet) has all of these cases.

**A document that is out of date comes before what is built on it.** Where a specification changed after the design was made from it, say, the next step is the command that revises the design, and the step after it is named too. It is the same comparison every command makes before it builds, so what you accepted there counts here, once it is merged.

**Then come open questions**, of the document the next command builds on: a specification's before `/dev-workflows:design`, a design's before `/dev-workflows:implement`. Questions left in the specification of an Epic that is ready to be built are counted, and hold nothing up: `/dev-workflows:implement` goes on past them, and answering them now would make the design out of date.

[Which step comes next](../reference/what-an-epic-needs.md#which-step-comes-next) gives the whole order.

## What Epics ask of each other

A specification or a design that needs something of another Epic says so in a line of its own, `Asked of [[<KEY>]]: …`. That Epic's next `/product-workflows:specify`, `/product-workflows:update-spec`, `/product-workflows:epics` or `/dev-workflows:design` run finds it. The report compares each such line, and each open note in an `epic.md` that names another Epic, with what the asked Epic's documents say now. It lists those that nothing there meets; apart from them those the asked Epic has declined, and those whose key belongs to no folder. Of the requests that are met it gives the number. A request on a branch that is not merged is not in the list.

## Who owns an Epic

The first of these that names somebody:

1. **An `assignee:` line in the head of its `epic.md`**, such as `assignee: Ana Ruiz`. Write it by hand, use the name git knows the person by, and merge it like any other change. `/product-workflows:epics` keeps the line, and no document becomes out of date by it.
2. Whoever made the last commit of an open `design/`, `spec/`, `epics/` or `conformance/` branch that has changed the specification, the design, the implementation record or the conformance record of the Epic, finished or not. A branch that changes the `epic.md` alone names nobody.
3. Whoever committed most often to the Epic's merged documents.

The report says with each owner where the name comes from. Whose an Epic is changes nothing else in the report. A person who commits under several names counts once, where the names share an address. No address is shown.

## What it reads, and what it changes

It reads your specs repository, `$SPECS_PATH`: the default branch, the open branches, and what your clone alone holds, uncommitted files of your checkout among it. Of your code it reads the clones that it finds in `$REPOS_PATH` and beside the specs repository. It fetches them first, for two minutes at most, and works with what was fetched last where that fails, and says so for each clone. No document, local branch or checkout changes, no hook runs, and it leaves no cost entry and no feedback.

After four and a half minutes in all it gives up, says so in one line that opens with `EPIC_REPORT_NO_ANSWER`, and leaves nothing behind. It needs the history of the specs, so where `$SPECS_PATH` names a folder that is in no Git repository, it stops.

It needs no hosting service and no tracker. Where an Epic has a `workitem_key`, the report shows that ID beside it.

**What it cannot know:** work that stands on another computer and that nobody has pushed, and a dependency that the Epic's `## Dependencies` section does not name. The section says it [in lines of a fixed form](../reference/what-an-epic-needs.md#for-which-epics-an-epic-waits).

## Where to go next

Take the step the report names for your Epic: type the command, or merge the branch. For new requirements that no Epic covers, `/product-workflows:epics <EPIC-KEY>` takes one into an Epic that exists, and `/product-workflows:epics <PRD-KEY>` drafts new Epics.
