# What an Epic needs

One program works out what each Epic of a PRD needs next, for which other Epics it waits, and what of this nobody can tell for certain. It goes by the documents in your specs repository, by their history and by the clones of your code. No model judges any of it. This page holds its rules, and [Which list goes by these rules](#which-list-goes-by-these-rules) says where you meet its answer.

In the examples, `ACME-7` is a PRD, and `ACME-7-01`, `ACME-7-02` and so on are its Epics. Some words mean the same on the whole page:

- A document is **merged** where the default branch of the specs repository holds it. What else can be there of a document is under [Documents that are not merged yet](#documents-that-are-not-merged-yet).
- An Epic is **built** where its implementation record, `implementation.md`, holds an entry. `/dev-workflows:implement` and `/dev-workflows:fix` write them.
- An Epic is **without code** where the head of its `epic.md` says `code: none`: it changes no code. Any other value, and no such line, says that it does.
- An Epic is **taken over** where the merged `epic.md` of another Epic names it in `took_over:`. Its key then stands for that other Epic, wherever a line names it.

## Which command an Epic needs

| Command | The Epic needs it where |
|---|---|
| `/product-workflows:epics` | Its `epic.md` is [behind](#when-a-document-or-code-is-behind) the PRD, the specification of the PRD or the ARD of the PRD. |
| `/product-workflows:specify` | It has no specification. |
| `/product-workflows:update-spec` | Its specification is merged, and is behind or has an open question. |
| `/dev-workflows:design` | Its specification is merged, and its design is missing or behind. |
| `/dev-workflows:implement` | It is [ready to be built](#when-an-epic-is-ready-to-be-built), or it is built and its design has changed since. |

- An Epic that was taken over needs none of them, and one without code needs `/product-workflows:epics` at most.
- A command is left out as long as a finished version of the document that it would write waits for its merge or its handoff. That comes first.
- `/product-workflows:epics` is left out, too, as long as an open branch holds an `epic.md` of the Epic that is not finished. That branch has to be merged or settled first.
- A requirement that no Epic covers makes no command needed: to which Epic it belongs is [not decided](#what-is-not-decided).

## When an Epic is ready to be built

An Epic is ready where all six of these hold, and where each of them is decided:

| Check | It holds where |
|---|---|
| Specification | It is merged and not behind, and no finished revision of it waits. |
| Design | It is merged and not behind, and no finished revision of it waits. |
| Open questions | The design has none. |
| Code to build | The Epic is not one without code. |
| Code | The Epic is not built. |
| What it depends on | The Epic [waits for the code](#what-a-design-and-what-building-waits-for) of no other one. |

Open questions of the specification are counted and hold nothing up. Neither does a version of a document that differs in notes alone, nor an unfinished `epic.md` on a branch.

## Which step comes next

The next step of an Epic is the first of these that applies and that can be made now:

1. **The handoff of a finished document that only your clone holds**, which means its branch, its push and its pull request, by the command that offers it. For an `epic.md` that is `/product-workflows:epics` with the key of the PRD, since a run on the key of the Epic plans it anew. For a specification it is `/product-workflows:specify`, also where `/product-workflows:update-spec` revised one that is merged, since that command starts nothing while such a change waits. An implementation record has no such command: a run commits and pushes it at its end, and where that did not get through, the step is to commit and push it yourself.
2. **The merge of the branch on which a finished document waits.** Of several such branches it is the one that was changed last.
3. **What brings a document up to date on which a needed command builds.** Where the document above that one is behind as well, that one comes first, and so on to the topmost.
4. **The first command that the Epic needs**, in the order of the table above. Where it would need `/product-workflows:epics`, or has no other `epic.md`, and an open branch holds an unfinished one, that branch takes the place of the command.
5. `/dev-workflows:design`, where the merged design of an Epic that is not built has an open question.
6. **What brings an ARD of the Epic itself up to date.**
7. **For an Epic that is built**, `/dev-workflows:conformance`, where the code was not checked since its last change, and otherwise the merge of the code.
8. `/product-workflows:update-spec`, where nothing but an open question of the specification calls for it and the Epic is ready to be built, or built.

Where the first two find several documents of an Epic, the topmost comes first: the `epic.md`, then its ARD, its specification, its design and its implementation record.

A command can run now where each document on which it builds is merged and not behind, where it waits for no other Epic, and where all of this is decided. A command that only hands a document off can always run. Where none of the eight can be made now, the Epic has to wait.

## For which Epics an Epic waits

The lines under `## Dependencies` of its `epic.md` say so, and nothing else does. What counts is the form of a line and never what its words mean:

<!-- For whoever changes this table: the first, the second and the last row are those of TABLE in scripts/dependency_lines.py, word for word. The third says the same as the row `fixed` there, in words for a reader of this page. -->

| Form | Says |
|---|---|
| `- [[KEY]], [[KEY]] and [[KEY]]: <text>` | The Epic waits for each of them |
| `- Not waited for: [[KEY]], [[KEY]] — <text>` | It names them and waits for none |
| one of the nine lines of [Requests between Epics](../requests-between-epics.md#the-nine-lines) | Nothing about waiting |
| `- [[KEY]] — <text>; this Epic does not wait for it` | The old form of the second line, also where the words stand in a sentence of their own. It is read and no longer written |

So an Epic that needs the code of two others, and that names a third one only because it bears on the same page, says:

```markdown
## Dependencies

- [[ACME-7-01]] and [[ACME-7-02]]: the order and the prices from which the alert is made
- Not waited for: [[ACME-7-06]] — it shows the same alerts in the app
```

- **A line is a list item with the lines that go on with it.** One that is set in beneath another is a line of its own. A box in front of it, ticked or not, says nothing.
- **What follows the keys changes nothing**, be it a colon, a dash or the rest of a sentence, save the words of the last form and [a wait that is denied in other words](#what-is-not-decided). The commands write the colon.
- **The keys stand in double brackets or bare**, joined by commas, by *and* or by both. *Not waited for:* counts in capital and in small letters.
- **One line that waits is enough**: an Epic for which one line has it wait is waited for, whatever another line says.
- **A line in a hidden comment or a code block says nothing**, and neither does the key of an Epic of another PRD.
- **An Epic can have a key that does not go on from the PRD's**, such as `SHOP-12` in the PRD `ACME-7`. A line that names it counts like any other. Where no Epic of this PRD has or had such a key, it is taken for one of another PRD, and the line says nothing.
- **An Epic that waits for no other one** says `- No other Epic of this PRD.`, or has no line that names one.
- **Every other line that names an Epic of the PRD leaves something open.** The table under [What is not decided](#what-is-not-decided) says what. Nobody guesses it: `/product-workflows:epics`, run on that Epic, asks you and writes your answer in one of the first two forms.

`/product-workflows:epics` writes these lines, and so can you. For an Epic that is merged, they count from the default branch alone. A change to them makes no document of the Epic out of date, save where a line names only Epics whose keys do not go on from the PRD's, or stands in the `epic.md` of such an Epic. [`/epic-report`](../commands/epic-report.md) shows which ones have changed since the specification or the design was built.

### What a design and what building waits for

An Epic depends on each Epic for which a line has it wait, on each one for which that one waits, and so on. It stops at an Epic that is built and whose code is merged in every repository: what lies behind that one counts no more.

- **A first design** waits for each of these that has no finished design, save one without code. A finished design on an open branch, or in your clone alone, is enough.
- **Building** waits for the code of each of these until it is merged, save for one without code. A finished design is not enough here.
- **Every other command waits for no Epic.**

An Epic without code is passed through: nobody waits for it, and what it waits for itself counts. Whether its work is done, no repository can tell, so `/dev-workflows:implement` asks you.

**The order** puts each Epic behind all on which it depends, and otherwise goes by the numbers in their keys. A higher number can come first.

**Epics that wait for the code of each other form a circle**, and none of them can be built first. The program names the lines that close it, and what opens it: the merge or the handoff of a new version of an `epic.md` that waits already, where that is enough, and otherwise `/product-workflows:epics` with the keys of these Epics, save those of which a new version stands on a branch or in your clone already.

## When a document or code is behind

**A document is behind** where something has changed, in a document from which it was built, that concerns it. Its head records from which versions it was built. A change in another document of the same Epic always concerns it. One further up that bears on other Epics alone does not, and one that you have accepted in an earlier run counts no more, once that answer is merged. An answer about a version that the default branch never came to counts for nothing, and the report names it. Which changes are left out of the comparison, the lines about waiting among them, is in the entry on `document-lineage.md` of [References](references.md#git-handoff-and-the-next-step).

**Code is behind** where the design has changed on the default branch since `/dev-workflows:implement` last recorded its work. What was merged together with that record is a part of the work and no change. Where a later `/dev-workflows:fix` has recorded its work, or where nothing shows which of the two came first, a check by `/dev-workflows:conformance` that followed decides: the code is not behind where it found nothing missing and nothing contradicted.

A document or code that is behind changes nothing about whether an Epic is [done](../commands/epic-report.md#where-an-epic-stands).

## When code counts as merged

The implementation record names, for each repository, the branch and the commit of the work. The latest entry for a repository counts, and one of these has to hold:

- The recorded commit is on the default branch of the code repository.
- The work is there, under any title, as after a squash. Git 2.38 or newer compares it.
- A later commit there has the key of the Epic in square brackets in its title, and the server has deleted the branch of the work since it was pushed. What is left of the work here does not matter then: it can stand behind what was merged. The same holds where no clone here has the recorded commit or its branch.

**The price of the third one:** where a pull request was closed without a merge, its branch deleted, and another commit names the key in its title, the code counts as merged. While the branch still stands, a commit that only mentions the key does not.

Code is not merged where git finds the work missing on the default branch, and the branch still stands, on the server or, where it was never pushed, here. What is neither is [not decided](#what-is-not-decided).

`/dev-workflows:conformance` goes by a test of its own, which differs in little: it takes a title in fewer cases, and in some in which git could compare nothing here.

Where a later commit takes the code back, it is [not decided](#what-is-not-decided) whether the code is merged. That is looked for by the recorded commit, its merge, and the commit by which the work counts: a revert of another commit of the same branch is not noticed. What was taken back on the Epic's own branch before its merge does not count for that, save where the branch was merged by a fast-forward: nothing shows then where the branch ended, so it stays not decided. In a repository that only the design names, there is no code yet.

Where several clones of one repository stand side by side, each Epic is looked for in the one that has the recorded commit on its own branch, else in one with that commit, else in one with a branch of that name. Where none of them has any of it, a clone comes before a worktree, and then their names decide.

## Documents that are not merged yet

Of a document that the default branch does not hold, a finished version counts as written, of several the one that was changed last. Where the default branch holds the document, that copy counts, and the others are shown beside it. A version counts only for what its branch, or your clone, has changed itself: a branch that still holds an older text, or one that was squashed and never deleted, is passed over.

| What stands there | What becomes of it |
|---|---|
| A finished document on an open branch | It waits for its merge, which is the next step. |
| A finished document in your clone alone | It waits for its handoff, which is the next step. |
| An unfinished one | It is what a run left behind, and counts as not written. The command that began it goes on with it. |
| Your own change to an `epic.md` | The report names no command for it, and says what you can do. |
| Notes alone | Review notes, open questions that were added, the lines of a request: no new version of the document. They hold nothing up, and the report names the branch that has to be merged. |

**An unfinished `epic.md` on an open branch** has to be merged or settled first, where its Epic needs `/product-workflows:epics` or has no other `epic.md`.

**Your own change to an `epic.md`** is one that your clone alone holds and that is not finished, or whose file the default branch has changed since, or of which an open branch holds another version. A run of `/product-workflows:epics` with the key of the PRD offers to hand such a file off all the same. Where the default branch has changed the file since, that would take the merged change out again, so leave the Epic out there by typing its key.

**What is finished.** An `epic.md` is finished where its head holds a line `finished:` that fits its text, where its text differs from the merged one by saved answers alone, and once it is merged, with that line or without. `/product-workflows:epics` writes the line right before it hands the file off. Never write or change it by hand: it is a fingerprint of the text, so that a later change shows. Notes, ticks and saved answers leave it fitting. Every other document is finished unless its head says `unfinished: true`. An `epic.md` that a release without this line wrote counts as unfinished until it is merged, or until `/product-workflows:epics` has worked on it again.

**Open branches** are all those of the server but the default one, whatever their names. Where the specs repository has no server, the branches of your clone take their place. That an `epic.md` has taken another Epic over, and which requirements it covers, counts for the others only once it is merged.

## What is not decided

Where the program cannot tell something for certain, it says so, with the cause and with what settles it. It never takes such a point for a yes or a no: an Epic whose readiness hangs on one does not count as ready, and the report says what is open. Where the answer would change nothing, as for an Epic that is not ready for another reason, the point holds nothing up.

| What is found | What is not decided | What settles it |
|---|---|---|
| A line under `## Dependencies` names another Epic of the PRD in another place than its opening | Whether the Epic waits for it | `/product-workflows:epics` with the key of the Epic |
| A line opens with a key that no Epic of the PRD has | What the Epic waits for by this key | The same |
| A line opens with keys and denies a wait in words of its own: one of its sentences has *wait*, *waits*, *waited* or *waiting* beside a word such as *not*, *no*, *nothing*, *never* or *without* | Whether the Epic waits for those Epics | The same |
| Two Epics say that they have taken over the same one, or such lines lead back to where they began | Which Epic takes its place | The same, with the keys of the Epics that say so |
| Something has changed above a document, and nothing written says whether that concerns the Epic | Whether the document is behind | The command that revises the document |
| A document does not say from what it was built | Whether it is behind | The command that revises the document |
| The design has changed, and nothing shows whether that was before or after the code was written | Whether the code is behind | To fetch the whole history of the specs repository, or, where only the day is known, `/dev-workflows:conformance` |
| The design has changed, a later `/dev-workflows:fix` has recorded its work, and no check has followed | Whether the code is behind | `/dev-workflows:conformance` |
| A line opens with the key of its own Epic | What the Epic waits for by this key | `/product-workflows:epics` with the key of the Epic |
| Epics name each other in a ring, and something else that is not decided leaves open whether each waits for the code of the others | Whether they form a circle | What settles that other point |
| The repository of the code has no clone here, or one that cannot be read | Whether the code is merged | To clone the repository |
| The history of its clone is cut short behind the work, or holds nothing of it | Whether the code is merged | To fetch the whole history |
| Its clone does not say which branch is the default one | Whether the code is merged | To have the clone ask its server for the default branch |
| Its clone holds neither the recorded commit nor its branch, and no title on the default branch names the key | Whether the code is merged | To look on the server whether this code was merged |
| Its clone holds the recorded commit without its branch, or a branch that the server has deleted since its push, and the default branch shows neither the work nor a title with the key | Whether the code is merged | To look on the server whether this code was merged |
| Git cannot compare the code with the default branch, as where the clone lacks a part of it | Whether the code is merged | To look on the server whether this code was merged |
| Git is older than 2.38 and cannot compare code | Whether the code is merged | To update Git |
| The repository of the code could not be fetched, and what was fetched last does not hold the code | Whether the code is merged | To fetch it |
| No merged `epic.md` covers a requirement of the PRD | To which Epic it belongs | `/product-workflows:epics` with the key of the Epic for which an earlier plan meant it, or the merge of a finished `epic.md` that covers it; without either, your decision |
| Something cannot be read: a document that is a symbolic link or in a submodule, larger than 4 MiB or no text in UTF-8, or a version that the clone lacks | What rests on it | For a version, to fetch the whole history of the specs repository |
| More than 1,000 open branches change the folder of the PRD, or Git cannot list what some of them hold there | What those hold that are not read. No Epic counts as ready | No command. Those named after an Epic of the PRD are read first, then the newest |
| A later commit on the default branch says that it takes the code of the Epic back, and nothing since has brought it in again | Whether the code is merged | To build the Epic again, or to take the revert back |

The first and the third case leave out a key that another line answers: one for which the Epic waits anyhow, directly or through others, and one that a line names as not waited for. A success metric that no Epic covers is no such case: it is measured over the whole product and belongs to no Epic.

One cause is told once, with all the Epics that it is about.

## Specs that are in no Git repository

What stands in the folder counts as merged there. There are no branches and no earlier versions, so nobody can tell what is behind. That is one open point for all Epics together: none of them is ready, and no command is named for one. The order, the circles, the lines that are not clear, and the code for which an Epic waits are worked out as everywhere else. `/product-workflows:epics` and `/dev-workflows:implement` go by this. `/epic-report` stops, since it needs the history. Where the `specifications` folder there is itself a symbolic link, nothing is read behind it, and the program gives no answer.

## Which list goes by these rules

| What you are shown | By what it goes |
|---|---|
| Every list of [`/epic-report`](../commands/epic-report.md) | These rules. |
| The question that `/dev-workflows:implement` asks about missing code before it changes anything | These rules. |
| What each Epic waits for, the order and the circles in the plan and in the review of `/product-workflows:epics` | These rules, with the `epic.md` files of your checkout taken as if they were merged. |
| The list from which `/product-workflows:specify`, `/dev-workflows:design`, `/dev-workflows:implement` and `/dev-workflows:fix` have you pick an Epic of a PRD | Which documents are there, by a rule of each command (below). |
| The Epics of which a run of `/product-workflows:epics` on a PRD says that they have to be worked on again | Whether they name a requirement or a decision that was replaced or withdrawn, by a rule of that command. |
| What a command checks before it starts on one Epic, and what `/dev-workflows:ready` finds | The rules of these commands. |
| The next step that `/dev-workflows:implement`, `/dev-workflows:conformance` and `/security-workflows:scan` print for the other Epics, and the one that `/workflows-core:after-merge` prints | Which Epics are built and not merged, which checks have run, the open resume pointers and the landing order in the ARD, by a rule of these commands. |

The list from which you pick an Epic holds, for `/product-workflows:specify`, every Epic; for `/dev-workflows:design`, those with a merged specification; for `/dev-workflows:implement`, those with a merged specification and design; and for `/dev-workflows:fix`, those with an implementation record. It does not look at what is behind, nor for whom an Epic waits, so it can offer one that is not ready.
