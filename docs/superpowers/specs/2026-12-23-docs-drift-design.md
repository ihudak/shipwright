# `/docs-workflows:docs-drift` — which published pages to look at again

Date: 2026-12-23. Status: design, awaiting approval. Nothing is built.

## In short

The command is worth building, but smaller than the family design of 2026-08-29, section 12.4 (no longer in the tree) has it, and in three batches. `reviews/2026-10-26-feature-gaps-review.md`, *DOC-D-G2*, holds a summary of that section.

- **Batch 1** compares each verified or published page's sources with today's, has one reader say whether a change reaches the page, and prints the list. It writes nothing. It is useful alone.
- **Batch 2** records the answer: it marks pages `stale` in the backlog, and `/docs-verify` takes them back to `verified`. It should wait for a trial of batch 1 on a real project.
- **Batch 3** brings a *What's new* page level with its release-notes drafts.

One thing in the family design does not work in today's tree. It compares from the commit the backlog records for each repository, and every `/docs-audit --refresh` overwrites that commit. This design compares from the commit each **page** records instead.

Seven questions at the end need your answer.

## Terms

- **Unit** — one page's entry in the backlog, `.dev-workflows/docs-backlog.yml`.
- **Evidence** — the `evidence:` list in a page's frontmatter: the files the page rests on, each with the commit it was read at (`evidence-contract.md` §2).
- **Recorded commit** — that commit. **Today's commit** — the tip of the source repository's default branch, as this run fetched it.

## Intent

A page goes wrong silently when the code or decision under it changes. Today the only defence is the page's `review_by` date, which a person has to sort and read by hand (`docs/docs-workflow.md`, step 8). `/docs-drift` tells a person which finished pages a change has reached, and shows the sentence and the change side by side.

**Goals**

1. Name each finished page a source change reaches, with the sentence and the change.
2. Say plainly what could not be compared. Never let it pass for "nothing changed".
3. Give a marked page a way back that does not start with rewriting it by hand.
4. Close the open lifecycle entries that wait for this command.

**Non-goals**

- Finding what the product gained. That is `/docs-audit --refresh`.
- Proving a page right. That is `/docs-verify`.
- Rewriting pages, running unattended, or watching `/document`'s pages, which record no evidence.

**It has failed, even if it works, when**

- it lists so many pages that nobody reads the list;
- people learn to answer "mark none", because the marks are usually wrong;
- `stale` becomes a pile nothing takes pages out of;
- it reports a quiet tree when it could not read one.

## What there is to read

**No backlog with real pages exists to measure.** The repository holds none, and `docs/superpowers/to-test-on-real-project.md` lists the live checks of `/docs-write`, `/docs-verify` and `/docs-capture` as not run. What follows comes from the formats, from the commands that write them, and from scratch repositories I built and ran.

### Which finished pages can be compared

| How the page came to be | Evidence on the page | Comparable |
|---|---|---|
| `/docs-write`, from code | one entry per code path of its surface, with a full commit id | yes |
| the same, one repository skipped | no entry for that repository | in part |
| `/docs-write`, a tutorial | the entries of every surface on its journey | yes |
| `/docs-write`, a decision page | the `ard.md`, with the specs commit | yes |
| `/docs-write`, a *What's new* page | each `release-notes.md`, with the specs commit | yes, batch 3 |
| `/docs-write`, a unit with no surface and hand-given evidence | that evidence | yes |
| written by hand, then tagged with its unit | what the person wrote, often nothing | often no |

Two limits follow. A page can rest on a file its scan found but its evidence does not name; that file is not watched. And a `walkthrough` entry has nothing to compare.

### Why the backlog's own commit cannot be used

- `backlog-format.md` §2 calls `sources[].ref` "what makes drift computable at all". §1 of the same file has every refresh re-derive `sources[]`. `docs-audit.md` Phase 0 step 8 does not even keep the old one.
- In a scratch backlog refreshed after the code changed, that commit reported no change. The pages' own commits found a changed file, a changed folder and two files that had gone.
- It is one commit for a whole repository. Pages are drafted on different days.
- `/docs-write` records on the page the commit its scan read, "never the backlog's `sources[].ref`" (`unit-brief.md` §2).

### What a recorded commit is worth

Run with git 2.56.1, on scratch repositories. The test compares the object id of the path at the two commits. It needs no history between them and no file's text.

| The recorded commit | The object ids say |
|---|---|
| on the default branch | right |
| on a branch, since squash-merged, same clone | right, though the commit is no ancestor of the default branch |
| the same, in a fresh clone, or once git has pruned it | nothing: the commit is not there |
| on a default branch since force-pushed | right in a clone that saw it, absent in a new one |
| older than a shallow clone reaches | nothing: the commit is not there |
| in a clone without file contents (`--filter=blob:none`) | right; showing the change needs a fetch |
| in a clone without folders (`--filter=tree:0`) | nothing, and a careless test reads **both** sides as empty, so as unchanged |
| in a read-only clone | right |
| of a file since renamed | gone; the same content is found at its new path |

A recorded commit can be on a branch where the person answered *Continue with current local state* when the scan could not refresh the clone, or wrote the entry by hand.

In a clone without file contents, `git diff` printed the token in origin's URL when origin refused it. The object-id test, told to fetch nothing, printed nothing.

### How long a plain list would be

This repository's own history is the only one here to measure, and a poor stand-in: it is unusually busy. Over seven 30-day windows, 72% of command files and 50% of scripts changed. So a list of "pages whose files changed" would soon name most pages.

How many of those pages would really be wrong is not known. Here, when a command file changed within a week, its page changed too 85% of the time (322 of 376). But these commands are prose that their pages restate; application code is not. The trial after batch 1 answers this.

## The run

`/docs-drift [<docs-repo-path>] [<unit-id> …]`. With no unit it looks at every finished page.

1. **Resolve.** The documentation repository, its backlog and the clones, as `/docs-verify` resolves them. It asks one question, and only where a clone lies outside `$REPOS_PATH`, since reading it needs consent. A clone it cannot find is reported, not asked about.
2. **Fetch.** Each clone's `origin`, once, capped at 60 seconds, all output discarded. No checkout is moved and no branch is switched. Where a fetch fails, the run goes on and the report says the refs are as last fetched.
3. **Compare.** A script compares each evidence entry of each `verified` or `published` page. Same object id: nothing happened, and no agent is called. A `drafted` page is not looked at, since `/docs-verify` will check it against today's product anyway. Pages already `stale` are counted in one line. *What's new* pages are listed as not compared until batch 3.
4. **Read.** Each page with a changed entry goes to its own reader, four at a time, in the backlog's priority order, at most 20 pages a run. The rest are listed as *changed, not read*.
5. **Report.** The list below. Batch 1 ends here.
6. **Ask, and record** (batch 2).

### Who judges, and how a harmless change is told apart

A new agent, `drift-reader`, on the Opus chain that `claim-reader` uses. It holds the Read tool only. It gets a copy of the page, the old and new text of each changed file, and the difference between them. It answers one of three:

- **Reached** — it must quote the sentence on the page **and** the changed line that makes it false or incomplete.
- **Not reached** — with one line saying why.
- **Cannot tell.**

**No quote, no mark.** A program checks that the sentence is on the page and the line is in the difference. An answer that fails is asked for once more, then counts as *cannot tell*. This is the main guard against a long list.

The reader never says a user page is right. `evidence-contract.md` §6 forbids settling a user page's claim from code, and that stays true. It says only whether this change touches what the page says.

One consequence: a change that adds something the page never mentions is not flagged. Finding that is `/docs-audit --refresh`'s job.

There is no filter for formatting or comment changes. The reader answers those, and a filter would need rules for each language.

### What the person sees

```
Documentation drift — 24 finished pages
  1 needs a look · 4 read, still right · 1 not compared · 16 unchanged · 2 with nothing to compare

Needs a look
  U-014  docs/guides/place-an-order.md   priority 1, published
    page, line 22:  Click **Add item** to open the item panel.
    changed:        label "Add item" is now "Add a line"
                    example-webapp  src/orders/new.tsx  3f6c2a7..9b1d0e4

Not compared — this does not mean unchanged
  U-021  docs/reference/orders-api.md   example-api: the commit the page was read at is not in this clone

Past its review date
  U-003  docs/explanation/pricing.md    review_by 2026-11-30
```

Every page is counted once, and the counts add up. Text from a page or from code is shown as data, escaped, and never followed. The last section costs nothing, since the script reads the frontmatter anyway. It is the only signal for a page with nothing to compare.

### Asking, and recording (batch 2)

One question, after the list:

- *Mark all N stale, and record the M read (Recommended)*
- *Choose which to mark*
- *Mark none — record all as still right*
- *Write nothing*

*Cannot tell* pages are never marked unless the person names them. Then the branch and push questions every backlog run asks (`finish-and-handoff.md` §6.2 and §6.5). On the branch, the run checks that each page and unit is still as it was read, and leaves out and names any that is not. One commit holds the pages' new recorded commits and the backlog. Page text is never changed, so no style check, build or page review runs.

### When a recorded commit moves

| The reader's answer | The page's recorded commit | The unit |
|---|---|---|
| not reached, or the person says "still right" | moves to today's | unchanged |
| reached, and the person agrees | moves to today's | `stale`, with a reason |
| cannot tell, not read, not compared | stays | unchanged |
| unchanged file | stays | unchanged |

Only the entries the reader was given move. The same change is therefore never raised twice. The commit stays on the page, where `/docs-verify` already reads it; a copy in the backlog would be a second record to keep in step.

The reason is a new optional key on the unit, `stale_reason`: the file, the two commits, and the page lines. The full sentences go in the commit message and the pull request. Whatever takes the unit out of `stale` sets the key to `null`. A person who marks a page by hand may leave it out.

The family design moved the commit only once the page was verified again, to keep the record of the problem. Here the status and the reason are that record. Leaving the commit behind has a cost: `/docs-verify` does not advance a **user** page's commits (`unit-brief.md` §2.1). A user page walked and found right would be flagged for the same change on every run.

### How a page returns

`/docs-verify` takes a `stale` unit as it takes a `drafted` one, with `--next` too. It re-reads an engineering page, or walks a user page, corrects what is wrong, and moves the unit to `verified`. A person then sets `published` when the page ships, as today.

The page carries no "not checked" marker on this route. It is live, and most of it is right.

## The lifecycle

| Edge | Writer | Batch |
|---|---|---|
| `published → stale` | `/docs-drift`; a person | 2 |
| `verified → stale` | `/docs-drift`; a person — **new** | 2 |
| `stale → verified` | `/docs-verify` — **new** | 2 |
| `drafted → stale`, a *What's new* page only | `/docs-drift` — **new** | 3 |
| `stale → drafted` | `/docs-write`, a *What's new* page; a person who rewrites a page by hand | 3 |

`backlog-format.md` §3 gives `stale → drafted` to this command. It no longer writes that edge.

### What each reader of the status does

| Reader | With `stale` today | After |
|---|---|---|
| `/docs-verify` | refuses | takes it, save a *What's new* page |
| `/docs-write` | refuses | refuses, save a *What's new* page |
| `/docs-capture` | refuses | the same |
| `/docs-audit --refresh` | keeps it | keeps it, and `stale_reason` |
| the `coverage` figures | not counted as published | the same, and recomputed in the marking commit |

**Coverage has to be recomputed.** This is the first command that takes a unit out of `published`. Left alone, the figures would claim done work that is not, until the next refresh.

### The four register entries

| Entry | Closed by | How |
|---|---|---|
| VERIFIED-NO-DRAFTED | batch 2 | `verified → drafted` is not added. A `verified` page found out of date goes to `stale`, and `/docs-verify` takes it back. Step 8 of the route no longer has a person publish a page they know is wrong. |
| RELEASE-PAGE-STALE | batch 3 | `/docs-drift` marks the page; `/docs-write` assembles it again. |
| RELEASE-EVIDENCE-STALE | batch 3 | `/docs-write` reads every drafts file that holds the version (question 6), so no file is left out. |
| REFRESH-SKIP-REMOVES | batch 1, a fix in `/docs-audit`, not by this command | A refresh that could not read the specs tree keeps the decision and release surfaces, writes no `[surface-removed]`, and says so. Left open, a wrong token would stop `/docs-write` redrafting a *What's new* page. |

AUDIT-PARTIAL-CLONE and SPECS-READ-SHOWS-URL stay open. This command must not add to either.

### `moved` stays right

`backlog-lines.py moved` tells a run whether the default branch has moved a unit since this branch left it. I ran it with `stale` on either side.

- **Where the two branches share readable history**, all eight cases were right, the backward moves among them. It compares statuses and needs no order.
- **Where they do not** (a shallow clone, an orphan branch), a base at `stale` is taken as the base's own move, and the unit is left alone, which is safe. A branch at `stale` makes the base read as "cannot tell".
- **No code change is needed.** `stale` stays outside the order. The script's own check of the lifecycle table still passes with the new rows added. Its comments, which rest on units almost never moving back, must change.

`/docs-drift` holds one stricter rule: where `moved` cannot tell, for any reason, it prints its report and marks nothing.

## A *What's new* page (batch 3)

No agent is needed. The page is an assembly of drafts, so a program compares two assemblies: the version's drafts at the recorded commit, and today's. In a scratch specs repository, rewording another version in the same file changed the file and left the assembly identical. A new draft changed it.

- `/docs-drift` marks the unit `stale` where the two differ, or where another drafts file now holds the version.
- `/docs-write <unit-id>` then assembles the page again, puts the "not checked" marker back, and moves the unit to `drafted`. `--next` and `--batch` do not take such a unit.
- **It never overwrites a person's edits.** It replaces the page only where its body is, byte for byte, what the recorded commit assembles. Otherwise it names the drafts files that changed, for a person to add by hand.

## What it reuses, and what it leaves out

**Reuses:** the clone and specs rules of `backlog-run.md` §2 to §5 and §8; its bounded fetch; the branch, commit and push steps of `finish-and-handoff.md` §6; `backlog-lines.py`, which stays the only reader of the backlog and gains a comparing verb, a marking verb, and a replace mode for *What's new* pages; `release-drafts`; and `/docs-verify` for every correction.

| The family design has | Here | Why |
|---|---|---|
| `diff-summarizer` | not used | it takes branches, not paths, and never sees the page |
| `docs-audit-reviewer` as the gate | not used | its own rules forbid opening a page |
| comparing a surface, then spreading to its pages | each page by its own evidence | a surface has no commit of its own |
| the repository's commit moving on verification | not used | a refresh already overwrites it |
| re-queueing for a rewrite | re-verification | most of a stale page is right |

## Failure states

| What is wrong | What the run says | The page counts as |
|---|---|---|
| no backlog, or one out of shape | stops, naming the line | — |
| no clone for a repository | names it | not compared |
| the recorded commit is not in the clone | says so; in a shallow clone, names the command that deepens it | not compared |
| a folder the clone lacks | "this clone cannot read it", never "gone" | not compared |
| the clone's default branch is older than the recorded commit | asks for a fetch | not compared |
| the file is gone, its content now elsewhere | names the new path, to correct on the page | not compared |
| the file is gone, content and all | — | read, as a change |
| the change cannot be shown: contents missing, not text, above 1 MiB, or over 50 files | gives which | changed, not read |
| an evidence entry the script cannot read | names its position | not compared |
| no evidence at all | — | nothing to compare |
| the page is missing, uncommitted, or carries another unit | says which | not compared |
| the reader fails twice, or its quotes do not hold | — | cannot tell |
| every page not compared | the first line says nothing was compared | — |

A page with several entries takes its worst answer: needs a look, then changed but not read, cannot tell, not compared, still right, unchanged.

**No message of git's is ever printed.** Each call discards its error output and the run words the cause itself.

## Building it

| Batch | Holds | Release |
|---|---|---|
| 1 | the command as a report; `drift-reader`; the comparing verb; the REFRESH-SKIP-REMOVES fix; its page and inventory entries | `docs-workflows` minor, `workflows-core` patch for the command's name in shared lists |
| — | **the trial** | — |
| 2 | the question, the marking verb, coverage, `stale_reason`; `/docs-verify` taking `stale`; step 8 of the route rewritten | `docs-workflows` minor |
| 3 | *What's new* pages in `/docs-drift` and `/docs-write` | `docs-workflows` minor |

**The trial.** One real project with at least ten finished pages. The bookstore demo the live checks use is the candidate, and its pages have to be drafted and verified first. A person judges every page listed as needing a look, and ten listed as still right. Batch 2 goes ahead where at least three in four of the first are agreed, and none of the ten was wrong.

**In `/docs-verify`, batch 2 touches** the status test, the refusal of *What's new* pages, the page-marker test, the `--next` candidates, the re-check on the branch, the marker's removal, and each backlog edit that names `drafted` as the status it moves from.

**Sentences that become false:** `backlog-format.md` §1 (hand-given evidence buys no drift coverage), §2 and §3; `coverage-model.md` §6; `docs-audit.md` Phase 2 step 3, which says a refresh measures drift from `sources[].ref`; and the pages and rules files that repeat them.

### Risks

| Risk | Answer |
|---|---|
| The reader marks too much, or misses a change | the quote rule; the person's answer; the trial before anything is written |
| A formatting sweep sends every page to the reader | 20 pages a run, by priority, and each page read once in batch 2 |
| Batch 1 records nothing, so a second run reads the same pages again | name units on the command line; batch 2 ends it |
| A user page needs a whole walk for one changed label | accepted; a person may fix and verify it by hand, as today |
| Two runs open at once edit the same lines | `moved` passes over units the other marked; merge one before running the next |
| A live page's coverage falls on a false mark | nothing is marked without the person's answer |

### Tests

- The script's self-test, a case for every row of *Failure states* and of *What a recorded commit is worth*. The clone without folders is the one that must fail first.
- `moved`, the cases above, kept as self-test cases.
- The reader, on twelve planted pages: six reached, six not, with a renamed label, a new option missing from a list, a refactor and a comment change among them.
- A full run on a scratch project: marked, merged, taken by `/docs-verify`, and unflagged on the next run.
- A partial clone whose origin refuses a token: no output holds the token.

## Questions

1. **Build batch 1, then decide on batch 2 after a trial?** *Recommended: yes.* It decides whether pages are marked before anyone has seen how good the list is. Building both at once saves a release, and risks changing the lifecycle and `/docs-verify` for a list people ignore. Batch 3 follows batch 2 either way.
2. **Compare from each page's own evidence, not from the backlog's commit per repository?** *Recommended: yes.* It decides what today's sources are compared with. The other answer needs `/docs-audit --refresh` to stop overwriting that commit, and a commit per surface in the backlog's format.
3. **Move a page's recorded commit as soon as it has been read, whatever the answer?** *Recommended: yes, with the reason kept in the backlog.* It decides whether the same change can be raised twice. The other answer keeps the old commit until the page is verified; `/docs-verify` would then have to find and read the code for user pages, which it does not do today.
4. **Let `/docs-verify` take a `stale` page directly to `verified`?** *Recommended: yes.* It decides how a page comes back. The other answer sends it through `drafted`, leaves `/docs-verify` alone, and puts the "not checked" marker on a live page.
5. **Is one Opus reader, plus your own answer to the list, enough of a gate?** *Recommended: yes.* It decides whether a second agent reviews the marks. A second costs one more Opus call a run and another new agent, since the existing reviewer may not open pages.
6. **May `/docs-write` read every `release-notes.md` on the specs default branch that holds the version, not only those the last audit recorded?** *Recommended: yes.* It decides whether a late drafts file reaches the page by itself. The other answer only names the missing file and sends the person to run `/docs-audit --refresh` first. Either way `.claude/rules/docs-workflows-backlog.md`'s rule on what a backlog run reads from the specs repository is reworded.
7. **May batch 1 add this command's name to files other tracks own?** *Recommended: yes, names and table rows only.* It decides whether the command's cost and feedback are filed.
   - TAIL-G1: `cost-emission.md` (one table row, two lists), `feedback-emission.md` and `followup-emission.md` (one list each); and the end-of-run phases, copied from `/docs-verify` as they stand.
   - GIT-G1: `specs-repo-git.md` (one list) and `specs_git_tail.py` (two tables).

   Without them the command's cost and feedback have no place in the specs repository, and the shared end-of-run script refuses the command by name.
