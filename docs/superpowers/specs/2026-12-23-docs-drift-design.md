# `/docs-workflows:docs-drift` — which finished pages to look at again

Date: 2026-12-23, revision 3. Status: **approved by the maintainer 2026-12-23, all seven recommendations**, the edits to other tracks' files in question 7 by name. Batches 1, 2 and 3 are built now; batch 4 is decided after the demo.

## In short

Documentation goes wrong silently when the code under it changes. `/docs-drift` names the finished pages a change has touched, and shows the sentence beside the change. It is worth building, in four batches:

1. **The report.** It changes nothing in the documentation repository.
2. **The way back.** `/docs-verify` takes a page marked `stale`.
3. ***What's new* pages**, one for each release, assembled from the release-note drafts in the specs repository. `/docs-write` assembles one again when its drafts have changed.
4. **The marks.** `/docs-drift` marks pages `stale` itself, once the agent that judges the changes has passed a test.

Batches 2 and 3 do not depend on how good that agent is. Batch 4 does.

**Until batch 4 the report records nothing, so it repeats itself**: each run reads the same changed pages again.

This is smaller than the 2026-08-29 plan for all the documentation commands (its section 12.4, no longer in the tree), and it starts from another place. That plan compared from the commit the backlog keeps for each repository. Every `/docs-audit --refresh` overwrites that commit. This one compares from the commits each page records.

Seven questions at the end need your answer.

## Words used

- **Unit** — one page's entry in the backlog, `.dev-workflows/docs-backlog.yml`.
- **Status** — where a unit stands: `drafted` is written and unchecked, `verified` is checked, `published` is shipped, and `stale` is known to be out of date.
- **Finished page** — a page whose unit is `verified` or `published`.
- **User page** — for people who use the product, checked by a person who walks through it (**the walk**). **Engineering page** — for engineers, checked by an agent that reads the code.
- **The unchecked line** — the first line `/docs-write` puts on a page nobody has checked.
- **Surface** — the thing in the product a page is about. Several pages can share one.
- **Evidence** — the `evidence:` list in a page's frontmatter: the files the page rests on.
- **Recorded commit** — an evidence entry's `ref`: the commit its file was read at. **Today's commit** — the tip of that repository's default branch.
- **The reader** — the new agent that judges whether a change touches a page.

## Intent

Today the only defence is each page's `review_by` date, which a person sorts and reads by hand (`plugins/docs-workflows/docs/docs-workflow.md`, step 8, *the route* below).

**Goals**

1. Name each finished page a source change touches, with the sentence and the change.
2. Say what could not be compared. Never let it pass for "nothing changed".
3. Give a stale page a way back that does not start with rewriting it by hand.
4. Close the four entries of `docs/superpowers/to-fix.md` listed below.

**Non-goals.** Finding what the product gained: that is `/docs-audit --refresh`. Proving a page right: that is `/docs-verify`. Rewriting pages. Running unattended. Watching pages `/document` wrote, which record no evidence.

**It has failed, even if it works, when**

- it lists so many pages that nobody reads the list;
- its marks are so often wrong that people learn to refuse them;
- pages pile up in `stale` and nothing takes them out;
- it reports a quiet tree when it could not read one.

## What can be compared

No backlog with finished pages exists to measure. The repository holds none, and the live checks of the commands that make them are recorded as not run (`docs/superpowers/to-test-on-real-project.md`). This section comes from the formats, the commands, and scratch repositories.

| How the page came to be | Its evidence | Comparable |
|---|---|---|
| `/docs-write`, from code | one entry per code path, each with a commit | yes |
| the same, one repository skipped | nothing for that repository | in part |
| `/docs-write`, a page about an architecture decision | its `ard.md`, with a commit | yes |
| `/docs-write`, a *What's new* page | its `release-notes.md` files, with a commit | from batch 3 |
| written by hand | what the person wrote, often nothing | often no |

A page with no surface but its own evidence is covered too. The earlier plan left those out.

**Limits.** A page can rest on a file its evidence does not name; that file is not watched. A user page is compared from its drafting, not from its later walk, so its first run reads changes the walk already covered.

**The test.** For each evidence entry, git gives the id of the content at that path, at the recorded commit and at today's. Equal ids mean equal content, for a file or a whole folder. No history between the two is needed, so a squash merge does no harm.

| The recorded commit | What the test gives |
|---|---|
| on the default branch, or on a branch since squash-merged, in the same clone | the right answer |
| on a merged branch, in a fresh clone or once git has pruned it | the commit is not there |
| on a default branch since force-pushed | right in a clone that saw it, not there in a new one |
| older than a shallow clone reaches | not there |
| in a clone made without file contents | right; showing the change needs a fetch |
| in a clone made without folders | nothing for either side, which a careless test takes for equal |

## The run

`/docs-drift [<docs-repo-path>] [<unit-id> …]`. With no unit it looks at every finished page.

1. **Resolve** the documentation repository, the backlog as the checkout holds it, and each source clone. Each clone's default branch is found by `workflows-core:read-only-repos` §3. The run asks one question, and only where a clone lies outside `$REPOS_PATH`.
2. **Fetch** each clone's `origin`, once, capped at 60 seconds. No checkout moves. A read-only clone is not fetched; the report gives the date of what it holds.
3. **Compare** each evidence entry by a script. A change in line endings, trailing spaces or blank lines alone counts as none. A change of indentation counts, since in some languages it changes meaning.
4. **Read** each changed page, one reader a page, four at a time, in the backlog's priority order, at most 20 pages a run. Until batch 4 the same 20 come first each time; naming units reads others.
5. **Report.** Batches 1 to 3 end here.
6. **Ask and record**, in batch 4.

A `drafted` page is not looked at: `/docs-verify` will check it against today's product anyway. Pages already `stale` are counted in one line.

### The reader

`drift-reader` runs on the Opus chain, as `claim-reader` does. It holds Read, Grep and Glob, over copies the run makes for it: the page, both versions of each changed file, and the difference. It reaches no repository. It gives one of three answers:

- **Touched**, quoting **each** sentence on the page the change makes false or incomplete, with its changed line.
- **Not touched**, with a one-line reason.
- **Cannot tell.**

These rules bind it:

- **No quote, no finding.** A program checks that every quote stands where the reader says. An answer that fails is asked for once more, then counts as *cannot tell*.
- **Every "not touched" is listed with its reason.** The quotes guard against false alarms only. Nothing but a person can catch a missed change, so the list must show them.
- **An addition touches a page only where a sentence lists or bounds the thing added to**, such as "there are three settings". Anything else new is `/docs-audit --refresh`'s to find.
- **An image's alt text counts as a sentence.** A screenshot no sentence describes is not checked. The page's line says how many images it holds.
- **It never says a user page is right.** Only a person's walk can (`evidence-contract.md` §6). It says whether this change touches it.

**Caps for one page:** 10 changed files, 400 changed lines and 60,000 characters of difference. Past any of them the page is listed as *changed, too large to read*. In this repository's history, 90% of three-day changes to a command file fit (377 of 417). The character cap is there because one line can hold thousands. Ten files is a starting value.

**Cost, estimated and not measured.** About 15,000 tokens for an ordinary page, 50,000 at the caps. A full run of 20 pages is about 300,000, and 1 million at the caps. A run with no changed page calls no agent.

### What the person sees

```
Documentation drift — 24 finished pages, backlog as on branch main
  example-webapp  main, 2026-12-22, fetched now
  example-api     main, 2026-11-30, NOT FETCHED: compared as of that date

  1 needs a look · 2 read, the change does not touch the page · 1 not compared
  13 unchanged · 5 unchanged as last fetched · 2 with no evidence

Needs a look — a list to look at, not a verdict
  U-014  docs/guides/place-an-order.md   priority 1, published
    page, line 22:  Click **Add item** to open the item panel.
    changed:        label "Add item" is now "Add a line"
                    example-webapp  src/orders/new.tsx  3f6c2a7..9b1d0e4

Read, the change does not touch the page
  U-008  docs/reference/orders-api.md    validation moved to a helper; same rules and messages
  U-011  docs/guides/cancel-an-order.md  a log line added; 3 images not checked

Not compared — this does not mean unchanged
  U-021  docs/reference/refunds-api.md   example-api: the recorded commit is not in this clone

Past its review date
  U-003  docs/explanation/pricing.md     review_by 2026-11-30
```

Each page is counted once. Text from pages and code is shown escaped, as data. *Past its review date* repeats pages counted above; it is the only signal for a page with no evidence.

### What to do with a page that needs a look

- **After batch 1:** what step 8 of the route says today. Correct the page by hand, and set the entry's `ref` to the commit you read it at, which the report prints. Setting it also stops a page that was right from coming back.
- **After batch 2:** set the unit to `stale` with a reason, commit, and run `/docs-verify <unit-id>`. The report prints the two lines to paste, the reason in double quotes, since a reason typed without them can put the whole backlog out of shape. On a user page set the entries' `ref` too, or every run reads it again.
- **After batch 4:** say yes to the question, then run `/docs-verify`.

## Recording what was read (batch 4)

One question follows the list:

- *Mark the N pages stale, and remember what was read (Recommended)*
- *Choose which to mark* — the pages left out come back on the next run
- *Mark none: these pages are right. Remember that*
- *Change nothing*

Then come the branch and push questions of `finish-and-handoff.md` §6. The commit holds the backlog alone, one commit for the run, and its message lists every page read with its answer and reason. §6.3 asks for one commit per unit, so it gains this form.

**The page's recorded commit never moves on a drift read.** It keeps its meaning: the commit the file was read at. The unit keeps the rest, on one line:

```yaml
evidence_read: [{ repo: example-webapp, path: src/orders/new.tsx, from: <recorded commit>, to: <today's commit> }]
```

- **One row for each evidence entry**, `repo` left out for a decision's `ard.md`, whose entry has none. One row for a whole repository would hide an entry a person adds later.
- **The next run compares from `to`** only while the page still records `from` for that path, the clone holds `to`, and the unit does not carry a `stale_reason` without being `stale`. Otherwise it compares from the page's own commit. The last condition is for a merge: where one branch marks a page and another publishes it, git conflicts on the status line alone, and a person who keeps `published` would otherwise lose the mark and keep the record that silences it.
- **It is written for a page marked stale too.** `/docs-verify` advances the recorded commits of an engineering page and not of a user page (`unit-brief.md` §2.1). In my test, a user page marked, walked and verified was raised again for the same change unless its record had been kept.
- **It is written only for an entry the reader judged.** After *cannot tell*, *too large* or *not compared*, nothing is recorded.
- **Losing it is safe.** The page is read again, and no change is missed.
- **One limit.** A sentence that reaches the page after the read, as when an older branch is merged, is not compared with changes before `to`.

It adds about 150 bytes for each entry, and `backlog-lines.py` accepts and keeps the line in every verb. Writing it needs a new verb, since `edit` only changes lines that exist. Two runs that record different units merge cleanly. Two that record the same unit conflict, and either side may be kept.

## The lifecycle

| Edge | Who writes it |
|---|---|
| `published → stale` | a person, as today; `/docs-drift` (batch 4) |
| `verified → stale`, new | a person (batch 2); `/docs-drift` (batch 4) |
| `stale → verified`, new | `/docs-verify`, and a person who checked the page by hand or undoes a wrong mark (batch 2) |
| `stale → drafted` | a person who rewrites the page, as today; `/docs-write` for a *What's new* page (batch 3) |
| `drafted → stale`, new, *What's new* pages only | a person (batch 3); `/docs-drift` (batch 4) |

`backlog-format.md` §3 names `/docs-drift` as the writer of `stale → drafted`. It will not write that edge.

**A mark carries its reason**, in a new key on the unit, `stale_reason`: the status it came from, the file, the two commits, and the sentence. A person writes a few words. `/docs-verify` shows it before it starts and sets it to `null` when it moves the unit. Where the unit was `published`, its report says so, and a person sets that again.

**A stale page does not get the unchecked line.** It is live, and most of it is right.

### What each command does with `stale`

| Command | Today | After |
|---|---|---|
| `/docs-verify` | refuses it | takes it, also when `--next` picks the page, save a *What's new* page |
| `/docs-write` | refuses it | takes a *What's new* page by its id (batch 3), and refuses any other |
| `/docs-capture` | refuses it | the same |
| `/docs-audit --refresh` | keeps the status | the same, and keeps the two new keys |

- **A blocked page stays put.** `/docs-verify` refuses a unit with a `blocked_by` token, stale or not. The report names such a page.
- **The coverage figures wait for the next refresh**, as after every status set by hand today (`docs/reference/docs-backlog.md`). The report and the command's page say so.

### The four entries of `docs/superpowers/to-fix.md`

| Entry | Batch | How it closes |
|---|---|---|
| REFRESH-SKIP-REMOVES | 1 | A fix in `/docs-audit`. A refresh that could not read the specs tree keeps the decision and *What's new* surfaces, writes no `[surface-removed]`, and says so. |
| VERIFIED-NO-DRAFTED | 2 | A `verified` page past its date goes to `stale`, and `/docs-verify` takes it back. Nobody has to publish a page they know is wrong. |
| RELEASE-PAGE-STALE | 3 | `/docs-write` assembles the page again. |
| RELEASE-EVIDENCE-STALE | 3 | `/docs-write` reads every drafts file that holds the version. |

AUDIT-PARTIAL-CLONE and SPECS-READ-SHOWS-URL stay open. This command must not add to either.

### Two branches moving one unit

Before `/docs-verify` works a unit, `backlog-lines.py moved` asks whether the default branch has moved it since this branch left.

**Where the two branches share readable history**, it answers rightly for every single move with `stale` on either side. I ran eight.

**Where they do not**, as in a shallow clone, it needs a change, in batch 2. Today it cannot tell when this branch holds `stale` and the default branch holds `verified`, so `/docs-verify` would check the page a second time. The new rule: a default branch at `drafted`, `verified` or `published` over a `stale` here means the run assumes the default branch has moved the page on, and leaves it alone.

- Self-test rows: those three statuses count as a move; `missing` and `captured` stay "cannot tell".
- One pinned case changes: the last check of `case_moved_presumed_status_outside_five`, "drafted over stale". I made the change on a copy. That check alone failed, and the five related cases passed.
- The price: in a shallow clone, the branch that made the mark is left alone too, until the clone is deepened. The run already prints how.

**A round trip is not seen.** The default branch can take a page out of `stale` and put it back while this branch works on it. Its status then looks unmoved. I ran four such histories, and `moved` reported nothing in any. The merge catches it where both marks gave a reason: git stops on a conflict in the backlog. Where the later mark gave none, the merge is clean and that mark is lost. So the route tells a person always to write a reason.

In batch 4, `/docs-drift` marks nothing where `moved` cannot tell.

## *What's new* pages (batch 3)

No agent is needed. The page is assembled from drafts, so a program compares the version's drafts at the recorded commit with today's. Rewording another version in the same file does not count as a change. The report names a page whose drafts differ, or whose version now stands in another file too. Until then it lists these pages as not compared.

A person sets the unit to `stale` and runs `/docs-write <unit-id>`. It assembles the page again, marks it unchecked, and moves the unit to `drafted`. `--next` and `--batch` leave such a unit alone.

**It never overwrites a person's edits.** It replaces the page only where the body is, byte for byte, what the recorded commit assembles. Otherwise it names the changed files, for a person to add by hand.

## What it reuses and leaves out

It reuses the clone, specs and export rules of `backlog-run.md` (§2 to §5, §8, §13), its settling of quotes (§14), `finish-and-handoff.md` §6, `backlog-lines.py` and `/docs-verify`.

| Left out | Why |
|---|---|
| `diff-summarizer` | it takes branches, not files, and never sees the page |
| `docs-audit-reviewer` as a second check | its own rules forbid opening a page |
| comparing a surface and spreading the result to its pages | a surface has no commit of its own |
| a filter for comments and formatting | it needs rules for each language, and the reader answers it |

## Failure states

| What is wrong | The page is listed as |
|---|---|
| no clone for a repository, or its default branch does not resolve | not compared |
| a clone that could not be fetched, or is read-only | compared, and where equal *unchanged as last fetched*; not compared where it lacks the `to` of an `evidence_read` row |
| the unit's surface names a repository the page has no evidence for, as when it was skipped at drafting | compared in part, naming it |
| a path that is there today and was not at the recorded commit | not compared |
| the recorded commit is not in the clone; for a shallow one, the report names the command that deepens it | not compared |
| the clone lacks a folder on the path: "cannot be read here", never "gone" | not compared |
| the clone's default branch is older than the recorded commit | not compared |
| a path that is there at neither commit, or lies in a submodule: "the entry names no file" | not compared |
| the file is renamed, its content unchanged: the report names the new path, on every run until the entry's path and `ref` are corrected together | not compared |
| the file is gone, content and all | read, as a change |
| a page about an architecture decision, and `$SPECS_PATH` is unset, misplaced, blocked or without a default branch | not compared |
| the change cannot be shown: contents missing, or not text | changed, not read |
| over a cap, or past the twentieth page | changed, not read, saying which |
| an evidence entry out of its form | not compared |
| the page is missing, uncommitted, or carries another unit's id | not compared |
| the reader fails twice, or its quotes do not hold | cannot tell |

A page with several entries takes the first that applies: needs a look; changed, not read; cannot tell; not compared; compared in part; read, not touched; unchanged as last fetched; unchanged. A run that compared nothing says so in its first line. No backlog, or one out of shape, stops the run.

**No message of git's is printed.** Git can show the token in `origin`'s URL when `origin` refuses it. I saw `git diff` do so. The run words each cause itself.

## The batches

| Batch | What it holds | Shared `workflows-core` files |
|---|---|---|
| 1 | the report, `drift-reader`, the comparing script, the REFRESH-SKIP-REMOVES fix, the command's page | question 7's; `next-phase-offer.md` with its generated part; `command-namespaces.json` |
| 2 | `/docs-verify` takes `stale`; `stale_reason`, which `backlog-lines.py edit` learns to clear; the `moved` change; step 8 rewritten | none |
| 3 | *What's new* pages in `/docs-write` and in the report | none |
| 4 | the question, the marks, `evidence_read`, and a `backlog-lines.py` verb that adds it and `stale_reason` | `branch-naming.md`, `read-only-repos.md`, `escalation-rules.md` with its generated parts |

Each is a minor release of `docs-workflows`. Batches 1 and 4 add a patch of `workflows-core`. Batch 3 follows batch 2. In `/docs-verify`, batch 2 touches the status test, the refusal of *What's new* pages, the tests for the unchecked line and its removal, the `--next` candidates, the re-check on the branch, and each backlog edit that moves a unit from `drafted`. An older `docs-workflows` would drop the new keys on a refresh, so batches 2 and 4 each carry a note to update every machine.

**Sentences each batch makes false.** A starting set, for a sweep by subject:

- **1:** every "when that command ships" note. `backlog-format.md` §3, where it names `/docs-drift` as a writer. The accounts of drift by surface: `backlog-format.md` §1 and §2, `coverage-model.md` §6, `docs-audit.md` Phase 2 step 3 and Phase 5 step 6 with the report's count of units "outside drift entirely", and `docs-audit-reviewer` dimension 4.
- **2:** `backlog-format.md` §1 and §3, step 8 of the route, each line saying `/docs-verify` takes a `drafted` unit only, and `moved`'s comments.
- **3:** the rule in `.claude/rules/docs-workflows-backlog.md` on what is read from the specs repository.
- **4:** `backlog-format.md` §1 and §3, and `finish-and-handoff.md` §6.3.

### The test before batch 4

It needs no customer project. This repository documents its own commands, one page beside each command file, and its history holds many changes to both.

- **The sample.** Take the 60 days to December 23 in three-day steps. A command file that has a page changed 417 times, 377 of them within the caps. Of the 377, the page changed too in 293 and did not in 84. The test takes 20 of each, the newest first, at most four from one step and no page twice in either 20: 40 cases, on 24 pages.
- **The run.** Each page as it stood at the older commit is given evidence at that commit. The later commit stands for today.
- **The answer.** Before the run, a person judges all 40 cases by the reader's own rules, each shown as page and change side by side. The history only picks the cases: of nine I looked at, a page had changed for another reason in two, and had only gained text in two more.
- **The bar.** The reader calls touched at most one in ten of the pages that were not, and finds at least nine in ten of those that were. On about twenty pages each, one case can decide it.
- **Missing the bar.** Batch 4 is not built. The report then never remembers what was read, and keeps saying it is a list to look at, not a verdict.

It costs about 1.2 million tokens, and a person's time for 40 cases. This is not a typical project: its pages are long, and its commands are prose, not application code. **Finished pages of a real project are the better sample** where there are any, and the demo that follows this work makes some.

## Risks and tests

| Risk | Answer |
|---|---|
| The reader misses a change | each *not touched* is listed with its reason; the bar counts misses |
| The reader raises false alarms, which weigh more the fewer pages are really touched | the bar holds them to one in ten of the pages that were not |
| A sweep over many files sends every page to the reader | 20 pages a run; from batch 4 each change is read once |
| Two runs open at once read and record the same units | merge one before running the next |
| A user page needs a whole walk for one changed label | accepted; a person may check it by hand |

**Tests.** A self-test case for each row of *Failure states* and of the recorded-commit table; the clone without folders must fail first. The `moved` cases and the round trips. The reader on planted pages: a renamed label, an option missing from a list, a refactor, a comment. A full run on a scratch project: marked, verified, merged, and quiet on the next run. The merge of a marked page with one that was published meanwhile. A clone whose `origin` refuses a token: no output holds it.

## Questions

1. **Which batches are built before the full review and the customer demo?** *Recommended: 1, 2 and 3 now, and batch 4 decided after the demo.* None of the four to-fix entries then stays open, and none needs batch 4. The demo gives finished pages of a real project to test the reader on. The other answers:
   - *Batch 4 as well, before the review.* It accepts the bar above, about 1.2 million tokens, and 40 cases for a person to judge first.
   - *1 and 2 only.* RELEASE-PAGE-STALE and RELEASE-EVIDENCE-STALE stay open.
   - *1 only.* VERIFIED-NO-DRAFTED stays open too.
2. **Compare from each page's own evidence, not from the backlog's commit for each repository?** *Recommended: yes.* It decides what today's code is compared with. The other answer needs `/docs-audit --refresh` to stop overwriting that commit, and a commit for each surface in the backlog.
3. **Where is it kept that a change was read?** *Recommended: in the backlog, the page untouched.* It decides whether a drift run edits published pages. It costs one more key for a refresh to keep. The other answers:
   - *Move the page's commit.* No new key, but published pages change on every run, `ref` no longer means "read at", and `/docs-verify` loses the old reading it compares an engineering page with.
   - *Move it only when a user page is marked.* No new key, but each page judged *not touched* is read and paid for again on every run.
4. **May `/docs-verify` take a `stale` page straight to `verified`?** *Recommended: yes.* It decides how a page comes back. It is a large edit: `docs-verify.md` says `drafted` 62 times and names the unchecked line 17 times. The other answer is much smaller. It is today's route for a published page: it adds one edge, `verified → stale`, leaves `/docs-verify` alone, and closes VERIFIED-NO-DRAFTED too. Its price is the unchecked line on a live page, and a rewrite by hand each time.
5. **Is one Opus reader enough, at most 20 pages a run and four at once?** *Recommended: yes.* It decides cost and trust. A second agent to review the marks adds an Opus call and an agent to maintain. A Sonnet reader costs less and judges the same hard cases; the test can run both.
6. **May `/docs-write` read every `release-notes.md` on the specs default branch that holds the version, not only those the last audit recorded?** *Recommended: yes.* It decides whether a late drafts file reaches the page by itself. It widens a set that `.claude/rules/docs-workflows-backlog.md` fixes on purpose, and that rule says widening it breaks the rule, so the rule changes with it. The other answer only names the missing file and sends the person to `/docs-audit --refresh`; it needs the same wider read.
7. **May batch 1 add the command's name to files two other tracks own?** *Recommended: yes, names and table rows only.* It decides whether the command records its cost and feedback.
   - TAIL-G1, the end-of-run steps: `cost-emission.md` (three places), `feedback-emission.md`, `followup-emission.md`, and the end-of-run phases copied from `/docs-verify`.
   - GIT-G1, the git rules for the specs repository: `specs-repo-git.md` (one list), `specs_git_tail.py` (two tables).

   The other answer makes `/docs-drift` a plain utility until batch 4, as `/docs-serve` is: no end-of-run steps, no edit to either track, and no record of what its Opus calls cost. Batch 4 would need the edits anyway.
