# /docs-drift

Lists the finished documentation pages whose recorded sources have changed since each page was read against them, and shows the sentences a change may have made wrong, each beside that change. It also lists each release version's *What's new* page whose release-notes drafts have changed.

## Who runs it

`/docs-drift` is for whoever keeps a documentation portal true once its pages are finished. A **finished page** is one whose unit, its entry in the [documentation backlog](../reference/docs-backlog.md), stands at `verified` or `published`. Its frontmatter's `evidence:` list names each file the page rests on and the commit that file was read at. The command compares those files with what their repositories' default branches hold today, and names the pages somebody should look at again. A release version's *What's new* page is put together from that version's release-notes drafts, so the command compares it with those, and already while the page is `drafted`, since the drafts can change before anybody checks it. It is step 8 of [the documentation route](../docs-workflow.md), and [Workflow overview](../workflow.md) draws it beside the backlog's other commands. Run it on a cadence, or before a release.

**It is a list to look at, not a verdict.** The command never says that a page is right. It changes no page and moves no unit, so a page it lists comes back on every run until you bring its evidence up to date, or mark its unit `stale` ([below](#what-to-do-with-a-page-that-needs-a-look)).

It does not look for what the product gained since the backlog was written, which is [`/docs-audit --refresh`](docs-audit.md)'s to find. It looks at no other `drafted` page either, since [`/docs-verify`](docs-verify.md) checks that one against today's product anyway, and it only names the pages already marked `stale`, and reads none of them.

It classifies as **MODERATE**: each changed page is read once, on Opus unless `--enforce-model` names another model, and a program tests what the reader quotes.

## Synopsis

```
/docs-drift [<docs-repo-path>] [<unit-id> …] [--skip-costs] [--skip-feedback] [--enforce-model=<model>]
```

With no unit id, the run looks at every finished page, and at every *What's new* page that is `drafted`. With one or more, it looks at those pages alone, which is also how you reach the pages past the twenty a run reads.

**The first argument is a path where it could not be a unit id.** A unit id is 1 to 64 letters, digits, `.`, `_` or `-`, and opens with a letter or a digit, so `./docs` and `/workspace/docs` are paths, and `docs` is an id. Write a relative path with `./` in front, and a path that holds a space in quotes.

All three run flags apply. `--skip-costs` (or `WORKFLOWS_SKIP_COSTS`) skips Phase 8's cost entry; see [Session cost](../reference/session-cost.md). `--skip-feedback` (or `WORKFLOWS_SKIP_FEEDBACK`) narrows Phase 6 to real defects; see [Session feedback](../reference/session-feedback.md#bugs-only---skip-feedback). `--enforce-model=<model>` (or `WORKFLOWS_ENFORCE_MODEL`) pins every agent the run dispatches to one model.

## What it needs

- **A documentation repository with a backlog**, which [`/docs-audit`](docs-audit.md) writes. The repository is the path you give, else the working directory or `$DOCS_PATH` where either looks like a documentation repository, as by a `mkdocs.yml` or a docs profile, else one found a level under a folder of `$REPOS_PATH`, else the run asks. The run reads the backlog as your checkout holds it, on whatever branch it stands, and it need not be able to write there, save in the one case [Outputs](#outputs) gives.
- **Pages that record their evidence.** `/docs-write` records it on each page it drafts. A page that records none cannot be compared: the report counts it, and only its review date covers it.
- **A clone of each code repository those pages name.** The run looks at the path the backlog records, and where it records none or nothing stands there, for a clone under one of the folders of `$REPOS_PATH` whose `origin` is the one the docs profile or the backlog records, or, where neither records one, for the one clone there that has its name, no `origin` and the commit the backlog records. A clone it cannot find is a line in the report, never a question.
- **`$SPECS_PATH`**, for a page that rests on an architecture decision record, and for a *What's new* page: the record and the drafts are read as the specs repository's default branch holds them. Without `$SPECS_PATH` the run compares neither, nor a code repository it cannot then tell from the specs repository; it still compares the rest of each page's evidence, and says so on that page's line of the report. The run also files its cost and feedback there.

**Each clone is fetched, and nothing in it moves.** The run asks the clone's `origin` which branch to compare at, keeping the default branch the clone recorded while `origin` still has it. Then it fetches; where that fails because the clone follows a branch `origin` has no more, as a single-branch clone made before `origin` renamed its default does, it fetches the branch it compares at alone. Each call takes a minute at most, and none follows one that ran out. After that it reads committed files alone: no branch is switched, no file changes, and your uncommitted work is neither read nor touched. A clone it cannot fetch, or may not write to, is compared as it was last fetched, and the report gives the date of the newest commit it holds there. A clone with no `origin` is compared at its local `main`, or `master`.

**One question about the clones, at most.** Where a clone lies outside every folder of `$REPOS_PATH`, the run names it and asks whether to read it, leave it out or cancel. What rests on a clone left out is not compared, and the line of each page that names one says so.

## Phases

```mermaid
flowchart TD
    p0["Phase 0 — Resolve: the run flags, the arguments, the repository, the specs-repo preflight, model routing"]
    p0 -.->|"a flag or argument stop, Cancel at the repository question, or no git repository"| runend["Run ends — nothing recorded"]
    p0 --> p1["Phase 1 — Select: the finished pages and the drafted What's new pages, or the units you named"]
    p1 -.->|"no backlog, one it cannot read, or a unit that is not finished"| p5
    p1 --> p2["Phase 2 — Resolve the sources: find each clone, ask about one outside REPOS_PATH, fetch"]
    p2 -.->|"Cancel at the question"| p5
    p2 --> p3["Phase 3 — Compare: a program compares each evidence entry, and each What's new page with its drafts"]
    p3 -.->|"DOCS_DRIFT_COMPARE"| p5
    p3 -->|"no changed page to read"| p5
    p3 -->|"changed pages, 20 at most"| p4["Phase 4 — Read: one drift-reader @Opus a page, 4 at a time; every quote tested"]
    p4 --> p5["Phase 5 — Report"]
    p5 --> tail["Phases 6–8 — Maintenance & feedback, follow-ups, session cost, resume pointer, commit-artifacts"]
```

| Phase | What happens |
|---|---|
| 0 — Resolve | Strip the flags; tell a path from unit ids; resolve the repository and report how; run the specs-repo preflight; classify MODERATE. |
| 1 — Select | Read the backlog through a program and take its finished pages and its drafted *What's new* pages, or the units you named. |
| 2 — Resolve the sources | Find the clones those pages name, ask about any outside `$REPOS_PATH`, find each default branch, `origin` asked whether it still has it, and fetch. |
| 3 — Compare | Compare what each evidence path held at its recorded commit with what it holds today; for a *What's new* page, its version's drafts alone. |
| 4 — Read | Hand each changed page to a reader, with both versions of each changed file; test every quote; ask once more where one does not hold. |
| 5 — Report | Print the program's report, with the two lines that mark each page to correct, and the next step; then remove the run's temporary files. |
| 6–8 — Emitter tail | Session maintenance and feedback, follow-ups, then cost, the resume pointer and the terminal bookkeeping commit. |

**What counts as a change.** Two versions with the same content are equal, whatever happened between them, so a squash merge or a revert raises nothing. A file that differs only in line endings, trailing spaces or blank lines has not changed. One whose indentation differs has, since in some languages that changes its meaning. For a *What's new* page only the drafts of its own version count: one that was reworded, a drafts file that now holds some, or one that holds none any more. Another version's drafts in the same file are no change.

**What the reader says.** It gives one of three answers: the change **touches** the page, quoting the sentences the change makes false or incomplete, each with its changed line; it does **not touch** the page, with a reason; or it **cannot tell**. Something new in the code touches a page only where a sentence lists or bounds it, such as "there are three settings". A sentence that only follows from one it quotes is not quoted, and of more than twenty it gives the first twenty, naming the next line.

## Gates

**No quote, no finding.** A program checks that each sentence the reader quotes stands on the page where the reader says, and that each changed line stands in the change. An answer that fails is asked for once more, and after that the page is listed under *Cannot tell*.

**Every page the reader clears is listed with its reason.** The quotes guard against false alarms alone. Nothing but a person can catch a change the reader missed, so the list shows those pages too.

No review follows and no gate can block the run, because it publishes nothing.

## The report

```
Documentation drift — 13 finished pages, backlog as on branch main
  example-webapp  main, 2026-12-22, fetched now
  example-api     main, 2026-11-30, NOT FETCHED: compared as of that date
  specs           main, 2026-12-21, fetched now

  1 needs a look · 1 What's new page whose drafts changed · 1 read, the change does not touch the page · 1 not compared
  7 unchanged · 2 unchanged as last fetched
  2 more already stale, not looked at: U-005 and U-025 (What's new)

Needs a look — a list to look at, not a verdict
  U-014  docs/guides/place-an-order.md  priority 1, published, 3 images not checked
    page, line 22:  Click **Add item** to open the item panel.
    changed:        label "Add item" is now "Add a line"
                    + <Button onClick={add}>Add a line</Button>
                    example-webapp  src/orders/new.tsx  3f6c2a7..9b1d0e4
    to mark it, in place of its status: line:
    status: stale
    stale_reason: "published; src/orders/new.tsx 3f6c2a7..9b1d0e4; label \"Add item\" is now \"Add a line\""

What's new pages whose drafts changed
  U-030  docs/whats-new/v2/2.4.md  priority 3, published; specifications/PRD-7-orders/release-notes.md changed, specifications/PRD-9-panels/release-notes.md new
    to mark it, in place of its status: and stale_reason: lines:
    status: stale
    stale_reason: "published; specifications/PRD-7-orders/release-notes.md 5c47980..c70e50e; its drafts changed (and 1 more)"

Read, the change does not touch the page
  U-008  docs/reference/orders-api.md  validation moved to a helper; same rules and messages; changed: src/api/orders.ts in example-webapp

Not compared — this does not mean unchanged
  U-021  docs/reference/refunds-api.md  example-api: the recorded commit is not in this clone

Once a page is right, set the entry's ref to the commit it was read against, or it comes back on every run; where its path is gone, correct path and ref together, to the path that holds that code now and its commit, and take the entry out only where nothing took its place
  example-webapp  9b1d0e4f0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f
```

Each page is counted once, and a group with no page is left out. The last count is of the pages somebody has marked `stale` and no command has corrected yet, and names ten of them at most: run `/docs-workflows:docs-verify <unit-id>` for each, or `/docs-workflows:docs-write <unit-id>` where *(What's new)* follows the id. Where a page is blocked, that command says what to settle first. Under each page that needs a look, and each *What's new* page nobody has edited, stand the two lines that mark it, for you to paste into the backlog as they are. A page the reader cleared, or could not tell of, names its changed files, three at most. The last lines give today's full commit of each code repository in which a listed page has a change, read or not, or a file that moved, and of the specs repository where such a change is in an architecture decision record, or in the drafts of a *What's new* page somebody has edited. The groups the sample does not show:

- **Changed, not read** — a change is known and was not shown to the reader: it is too large, it is not text, this clone lacks the file's contents, or the page is past the twenty a run reads.
- **Cannot tell** — the reader could not say, or gave no answer that held.
- **Compared in part** — something the page may rest on could not be compared; the rest of it was. Either the backlog says the page is about something another repository holds, and the page records no evidence from there. Or, for a *What's new* page, a drafts file, one the page rests on among them, may hold a draft of its version and could not be used: its heading is not the version alone, as `# 2.4 — 2026-12-01`, it is not laid out as release notes, it is a symbolic link, it is too large, it stands at a path this command does not print, or your clone lacks it. The line says which, and what to do.
- **What's new pages whose title lacks the version their drafts were compared by** — pages counted above whose own `title:` does not give the version of their surface's title, as a page titled *What's new in 2.4* under a surface titled `2.3`. Each such page was compared with the drafts of the surface's version. Where that version is the page's, write it in the page's `title:`. Where it is not, somebody changed the surface's title: put it back in `surfaces` of `.dev-workflows/docs-backlog.yml`, and run the command again.
- **Past its review date** — pages counted above whose `review_by` has passed. For a page with no evidence it is the only signal.

**Unchanged as last fetched** means that nothing had changed when that clone was last fetched. A run that could compare no page in full says so in its first line.

## What to do with a page that needs a look

Read the sentence and the change side by side.

- **The page is still right.** Set the `ref` of every evidence entry the page has in the repository of the change to the full commit the report's last lines give for that repository. Where the path it names is gone, point the entry at the path that holds that code now, with that `ref`, and take it out only where nothing took its place. Then commit the page.
- **The page is wrong.** Mark it. In `.dev-workflows/docs-backlog.yml`, put the two lines the report prints under the page (where it prints none, `status: stale` and a `stale_reason:` of your own, in double quotes) in place of the lines of its unit that the report names. They paste as they are printed. On a user page, set that `ref` too, in the same commit, since [`/docs-verify`](docs-verify.md) walks such a page in the product and leaves its evidence as it is. On an engineering page, correct an entry whose path is gone, path and `ref` together, and leave the others: `/docs-verify` cannot settle a page whose entry names no file today, and blocks its unit. Commit on a new branch of your own, cut from the default branch, and run `/docs-workflows:docs-verify <unit-id>` from there: it checks the page against today's product and corrects it with you. The command asks whether to continue on that branch: do, so that its pull request carries the mark with the corrected page.
- **A *What's new* page whose drafts changed.** Mark it the same way, leave its evidence as it is, commit on a branch too, and run `/docs-workflows:docs-write <unit-id>` from there, which puts the page together again from the drafts. Where the page's line says *edited since it was assembled*, somebody, or a formatter, has changed its text, and no command overwrites that: the report prints no lines to paste, and you put the changes on the page by hand, with an entry for each new drafts file in its evidence. Where the line says that a file's heading differs from the version, and its drafts are that version's, correct that heading first, merge it, and run this command again: until then its drafts are left out.

[Step 8 of the documentation route](../docs-workflow.md#8-docs-drift--look-again-at-finished-pages) says each of these in full, and how to correct a page by hand instead. Until a page's evidence is up to date, or its unit is marked, every run lists the page, and pays for its reading.

**Where the page's line says *blocked***, no command takes its unit yet: settle what its `blocked_by` names, clear it, and go on as above.

**A page you marked no longer counts as published.** Set its unit to `published` again once the corrected page is live. The coverage figures in the backlog change, both times, only at the next [`/docs-audit --refresh`](docs-audit.md).

For a page that was not compared, or not read, the report says why. Where you can cure that, do, and run the command on that unit again: run the command the line gives, make the clone that was not found, correct the path or the entry, set `$SPECS_PATH`, or, for a specs repository that is misplaced or blocked, do what the run's notice says. Where you cannot, as with a change too large to read, read the page against its sources yourself, and set the `ref` to the commit you read them at; where the last lines give none for that repository, `git rev-parse refs/remotes/origin/<branch>` in its clone prints it, or, for a clone the report shows as `no origin: its local branch`, `git rev-parse refs/heads/<branch>`.

## Limits

- **A page can rest on a file its evidence does not name.** That file is not watched.
- **A user page is compared from its drafting, not from its later walk**, so its first run can show a change the walk already covered.
- **A *What's new* page is compared with its drafts alone**, never with the code. A page of any other kind whose evidence is a document other than an architecture decision record is not compared.
- **A drafts folder behind a link is not looked into.** Where a folder under `specifications/` is a symbolic link or a git submodule, the drafts in it are not seen, and no line says so: such a *What's new* page can read as unchanged.
- **A *What's new* page is compared by the version its surface's title gives today.** Where that title was changed to another version's after the page was drafted, the page can read as unchanged. The report then names it by its own `title:`, as above, but not where that was changed too, or where the page has none.
- **A *What's new* page can read as edited that nobody edited.** Prettier reformatted it before it had the lines `<!-- prettier-ignore-start -->` and `<!-- prettier-ignore-end -->` round its drafts, which [`/docs-write`](docs-write.md) puts there now, or another formatter did, which does not read them. Correct it by hand, as step 8 says, each draft as its file holds it, between the two lines; and name the `whats-new/` folder in another formatter's own ignore file.
- **A checkout with Windows line endings** (CRLF) makes every *What's new* page whose drafts changed read as edited by hand, since its text is then not, byte for byte, what its drafts gave. Clone the documentation repository with git's `core.autocrlf` set to `input`, and run again.
- **Images are not looked at.** A page's alt texts are read as sentences, and the page's line says how many images it holds.
- **A run reads at most 20 pages**, in the backlog's priority order, the same ones first each time. Name unit ids to read others.
- **A page is not read** where its change passes 10 files, 400 lines or 60,000 characters, where more than 200 files would have to be opened to tell, or where one file is above 1 MiB.
- **Where a repository took another default branch and kept the old one, a clone made before that is compared at the old one.** Where `origin` answers, the report says so under *Target*, with the command that brings the clone's record up to date.

## Outputs

- **The report**, printed. Nothing is kept of what a run read.
- **A session cost entry and any feedback**, filed under `$SPECS_PATH/documentation/<docs-repo-slug>/`, per documentation repository — unless the run found `$SPECS_PATH` misplaced or its environment changed since its preflight, when both stay in the run's output. See [Session cost](../reference/session-cost.md).

**It writes nothing in the documentation repository, with one exception**: where a clone is not at its recorded path, or none is recorded, the run reads the docs profile, and first takes any user part out of the `origin` URLs an earlier release recorded there, since one can be a credential. It prints one `Credential warning:` line, names the profile in its report, and leaves the change for you to commit. In each clone it reads, the documentation repository itself among them where the code lies beside the docs, it writes only what a fetch writes. No message of git's is shown, since one can hold a credential.

## Failure modes

A clone, a commit or a page that cannot be compared never stops a run: the report names it. These do:

- `DOCS_DRIFT_UNKNOWN_FLAG` — a token opening with `--` is no flag of this command.
- `DOCS_DRIFT_ARGUMENTS` — an argument after the first is no unit id. The repository's path goes first.
- `DOCS_DRIFT_NOT_A_REPOSITORY` — the directory lies in no git repository. Pages are compared as git holds them.
- `DOCS_DRIFT_SCRATCH` — the run could make no temporary directory, or the session's own is gone. The stop says how to make it again.
- `DOCS_DRIFT_NO_BACKLOG` — the repository has no `.dev-workflows/docs-backlog.yml`. [`/docs-audit`](docs-audit.md) writes one.
- `DOCS_DRIFT_BACKLOG_UNREADABLE` — the backlog could not be read, for the reason the stop gives.
- `DOCS_DRIFT_BACKLOG_SHAPE` — a line of the backlog is laid out as this plugin's commands do not read it, often because a formatter rewrote the file. The stop names the line and the cure, and a word [When you edit it by hand](../reference/docs-backlog.md#when-you-edit-it-by-hand) explains.
- `DOCS_DRIFT_UNKNOWN_SCHEMA` — the backlog declares a schema version this release does not read. Update this plugin where a later release wrote the file, or write `schema_version: 1` again where a hand edit changed that line.
- `DOCS_DRIFT_DUPLICATE_ID` — two units share an id. Give each its own.
- `DOCS_DRIFT_NO_UNIT` — no unit has the id you named. If you meant the repository's folder, put it first, written `./<folder>`.
- `DOCS_DRIFT_NOT_FINISHED` — a unit you named is not `verified` or `published`, and is no drafted *What's new* page's. The stop gives its status and what comes next: for one marked `stale`, the command that corrects its page.
- **A docs profile the run cannot clean**, with no code of its own — a clone is not at its recorded path, or none is recorded, so the run has to read the profile, and it cannot take out a user part an earlier release recorded there, as where it may not write to the repository. The stop names the profile: take the user part out by hand, then run again.
- `DOCS_DRIFT_COMPARE` — the comparing program could not run, or could not write the report. The stop gives its reason.

**A stop still finishes the run's bookkeeping**: its cost entry and any feedback are recorded, and the terminal commit into `$SPECS_PATH` still happens. The first three above record nothing, since no repository is resolved yet; nor do an `--enforce-model` value that names no usable model, a Cancel where the run asks for the repository, and a start where `python3` cannot run the specs-repository script.

## Example

```
/docs-workflows:docs-drift
```

Looks at every finished page, and every drafted *What's new* page, of the documentation repository it resolves, fetches the clones they rest on, reads the changed ones and prints the list.

```
/docs-workflows:docs-drift /workspace/docs U-014 U-021
```

Looks at those two pages alone.

## See also

- [The documentation route](../docs-workflow.md) — step 8, where this command stands and what becomes of a page that is wrong.
- [`/docs-verify`](docs-verify.md) — checks the claims of a `drafted` page, or of one you marked `stale`, and moves its unit to `verified`.
- [`/docs-audit`](docs-audit.md) — finds what the product gained that no page covers yet.
- [`/docs-write`](docs-write.md) — records, on each page it drafts, the evidence this command compares, and puts a *What's new* page you marked `stale` together again.
- [Documentation backlog](../reference/docs-backlog.md) — the units, their statuses and who moves each.
- [Evidence and walkthroughs](../reference/docs-evidence.md) — what a page's `evidence:` list holds.
- [Agents](../reference/agents.md) — the inventory `drift-reader` belongs to.
