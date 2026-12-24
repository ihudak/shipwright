# The BRD price proposal: totals that add up and promises that hold

Date: 2026-12-24, revision 3, after two looks by a design reviewer. Status: **approved by the maintainer on 2026-12-24, its three questions as recommended; built in `product-workflows` 3.113.0.** Where the two differ, `proposal-format.md` stands. The first half is for the decision; the annex holds the exact rules for the builders.

## In short

`/prd-proposal` prices one slice of a BRD. `/brd-proposal` puts the slices' prices together into one proposal for the whole programme, the **umbrella**. The full review of the plugins found that the umbrella can tell a customer two untrue things:

1. **A total that is too high.** It adds one release campaign for the whole programme on top of the one each slice has priced already. The check that should find work two slices share compares numbers that mean something else in each slice, so it finds none of it and flags unrelated work instead. In a worked example of three slices, today's text gives 556 hours. The rules below give about 500.
2. **A promise that is not kept.** It counts every requirement a slice took on as priced, also where that slice later dropped it. On the bookstore BRD of October, where one of the two slices is priced, it would say that 11 of 19 requirements are priced. The truth is 8: the customer had withdrawn three. The reviewer's own check would reject the true sentence.

The umbrella's rules are written anew, in six short rules, and a small script adds up the tables. For that, a slice's proposal gains tables with fixed columns. `/prd-proposal`'s other defects are patched outside this design.

Three questions at the end need your answer. "Yes to all" is enough.

## Words used

- **Slice** — one part of a BRD, built as one PRD, with a price proposal of its own.
- **Included slice** — one whose proposal the umbrella counts. The operator decides this at the start of the run.
- **Package** — a `[WP#n]`, a piece of work with its hours. **Driver** — an `[ED#n]`, a reason why a package costs what it does, with its evidence.
- **Grade** — High, Medium or Low, for each package. It decides how wide the range round its hours is.
- **Tier** — how far a slice is worked out, from 1 (requirements only) to 4 (specified).
- **Ledger** — `coverage-ledger.md`, one row for each requirement, saying what became of it. The BRD has one, and so has each slice.

## The six rules

1. **A slice's line is what the script reads from that slice's proposal**: its hours, its range, its hours by grade, its tier. The umbrella computes none of them again. A proposal the script cannot read is named while the operator chooses the slices, and priced again by `/prd-proposal`.
2. **The statement of what is covered follows each requirement into its slice.** The BRD's ledger says which slice took it; that slice's ledger says what the slice did with it. The proposal then prints seven counts: priced; not priced; withdrawn or rejected; deferred; in a slice left out; not yet placed; not readable. Each requirement that is not priced is listed with its words, not only its number. The count is of the requirements in the customer's document as we last took it in. One the customer added in a review is priced in its slice and is in no count, and the statement says so.
3. **The umbrella prices only work that no slice holds**: running the programme, the design across slices, joining them, testing them together, and one release across them. Each slice's own discovery, test and release hours stay in its line, and the proposal says that they do. Every package states what it rests on, such as "three included slices, two of them dependent". The umbrella carries no drivers of its own; it shows each slice's largest driver instead.
4. **Shared work is found by reading, not by comparing numbers.** The run reads the slices' packages side by side, proposes the rows that seem to build the same thing, quotes them, and the operator decides: two pieces of work, one, or partly the same. Where it is the same work, it is counted once, and what comes off is a line of its own. The two packages every slice has, discovery and design, and test and release, are not proposed: rule 3 keeps them. The proposal says that work which no slice names cannot be found this way.
5. **The total is the slices' lines, plus rule 3, less rule 4**, added up by the script.
6. **A programme with no included slice has no proposal.** The run stops and says so.

In the example: 487 hours, plus the test and release work across the slices. That is 502 if this work is 15 hours. Today's text gives 556.

## The script

`proposal-record.py`, which already keeps the record of what a proposal was priced from, learns one more command, `figures`. It reads the tables of a proposal and adds up the rows, the columns, the ranges, and the hours by role and by grade. It prints the totals and every figure that does not agree. The proposal commands run it before the review, and again after the last edit; a run does not hand off while a figure disagrees. Today nothing but a reader checks the sums, and an edit after the review is checked by nobody.

A trial on the real proposal of October read the five tables the format fixes and found every sum right. It had to be told how a total row is marked and how some cells are written, so the format fixes both.

## Batches

| Batch | What |
|---|---|
| 1 | The fixed tables, the rounding rule and `figures`, in `/prd-proposal`, the format and the reviewer |
| 2 | The six rules, in `/brd-proposal`, the format and the reviewer |

Batch 2 needs batch 1 and nothing else. "Priced" is true of a requirement only where the slice's PRD holds it, which the first batch of the design *From the customer's requirements to the PRD* checks. Until that has landed, the statement says "taken on by a priced slice". I recommend leaving `/brd-proposal` out of the demo until both batches have landed (question 17 of the review).

## What this leaves alone

- Hours only, no money.
- The hours stay the model's own estimate.
- Who decides which slices are included, and the record of what a proposal was priced from.

## Risks

- **Every umbrella written before reads as out of date once.** That is true of it: its coverage was counted by the old rule. The release notes say so.
- **Slices may share work that none of them describes.** The reading misses it, as today's check did. The proposal says so to the customer.
- **A slice priced before batch 1 may have to be priced again**, where the script cannot read its tables. The October one would need one total row marked, its drivers', and nothing else.

## Questions

1. **Is shared work found by reading the slices' packages, with the operator deciding on each?** Recommended: yes. The comparison of numbers has never been able to work. The other choice is no check at all, and a sentence that says so.
2. **Do the slices' own test and release hours stay in the total, with the umbrella adding only what goes across slices?** Recommended: yes (about 500 hours in the example). A programme that is in fact released only once is then priced above its work, by some 65 hours in the example (about 500 against 435), and the proposal says that each slice's line holds its own release. The other way takes those hours out of the slices' prices.
3. **Does the umbrella have no cost drivers of its own, and show each slice's largest one instead?** Recommended: yes. Its own packages rest on the shape of the programme, not on a finding in the code. The other way loads each slice's findings into the umbrella's run, megabytes of them on a large programme.

---

# Annex: the exact rules

Tree: `771197c7f`. Findings covered: P10-1 to P10-6, P10-15 (the umbrella's half), P10-19, P10-22, P10-23, P10-25 and CE2-1 of the full review of 2026-12-24. Patched outside this design, in `/prd-proposal`: P10-7 to P10-14, P10-16 to P10-18, P10-20, P10-21, P10-24, P10-26 to P10-29. Two of those touch the tables fixed here: P10-14's rule for the week table, and P10-11's `Withdrawn` package, which the tables admit as a row with no hours.

## B1. Tables and sums (batch 1)

- **The columns**, the October run's word for word:
  - Drivers: `Driver | What it is | Evidence | Packages and hours | Hours`.
  - Baseline: `Requirement | Face-value reading | Hours`.
  - Hours: `Package | <one column for each role of the profile, by its `id` in capitals> | Expected | Low | High`.
  - Grades: `Package | Confidence | Band | Range (hours) | Reason`.
  - Weeks: the October run's table.
- **How they are read.** A table is found by its header row. A total row has `**Total**` in its first cell. A cell of *Packages and hours* is `[WP#n] <hours>`, joined by `, `. The format fixes the forms of a band, a range and a week's cell as the October run wrote them, and how a cell writes a `|`. A package marked `Withdrawn` has empty cells and is in no sum. The tier is the frontmatter's `readiness_tier`.
- **Rounding.** A total is the sum of the figures as printed. One decimal place, halves up, computed with `decimal`, never with binary floats.
- **A range** is tested on each side by itself, with a floor for High. No table and no check speaks of one grade for a whole slice.
- **`proposal-record.py figures <proposal.md>`** adds up rows, columns and ranges, and prints as JSON: `readable`, with each table that is missing or cannot be read; the totals; the hours by role and by grade; the baseline; the total of the drivers and the largest driver; the tier; and every mismatch by table and row. It keeps the script's contract: exit 0 whenever it ran, 2 where it could not. It writes nothing.
- **Who runs it:** `/prd-proposal`, in the pre-lint and again after the last edit; `/brd-proposal` from batch 2 on. A mismatch is put right in the total, never in a cell, and the script is run again. The run does not hand off while one stands. `proposal-reviewer` check 2 keeps the figures in prose and what a script cannot judge.
- **Texts:** `proposal-format.md` §4, §6, §8, §15.3; `/prd-proposal` Phases 5 to 7 and 9; `proposal-reviewer` check 2; `docs/commands/prd-proposal.md`; `docs/reference/proposal-format.md`; the script's docstring and self-test.

## B2. The umbrella (batch 2)

- **Rule 1.** The readiness walk (Phase 3) runs `figures` on each slice's proposal as the default branch holds it. One it cannot read, or in which a figure disagrees, has a row of its own there, recommended *Re-price it*, with the options Phase 6 step 1 has today. The line carries a note where the slice's inputs have moved since; where a requirement was withdrawn after it was priced, the note says that its hours are still in the line.
- **Rule 2.** Each row of the root ledger is counted once, and a slice's row is read only for the root row that names that slice, in that slice's `coverage-ledger.md` as the same commit holds it (§6.2 reads the working tree; a proposal prices what landed). The slice's word comes first:

  | The slice's row | Count |
  |---|---|
  | `rejected`, in any slice | withdrawn or rejected |
  | `deferred-to`, in any slice | deferred |
  | `covered-here`, included slice | priced |
  | `covered-here`, excluded slice | in a slice left out |
  | `unallocated`, in any slice | not yet placed |
  | `superseded-by` | none: its replacement is counted by its own row |
  | `covered-by`, no row for the requirement, or any other cause of `coverage-ledger-format.md` §6.2 | not readable; nothing is followed a second hop (§6.1) |

  A root row that reads `deferred-to` or `rejected` is counted as such; one that reads `unallocated` or `covered-here` is not yet placed; one that reads `superseded-by` is in no count. The statement opens "N requirements, and M more replaced by another". It says that the count is of the customer's document as we last took it in, and that a requirement added in a review is priced in its slice and is in no count. The first count is named *priced* where this batch is built after `/create-prd` checks that a slice's PRD holds each row it builds, and *taken on by a priced slice* where it is built before. A requirement's words are the root ledger's `text`. `proposal-record.py`'s `umbrella_inputs` and `_ref_umbrella` take each slice's `coverage-ledger.md` as an input, and §15.1's umbrella table with them.
- **Rule 3.** The package "one release and one acceptance campaign rather than one per slice" becomes testing the slices together and one release across them. The discovery and design package stays, as the one across slices. The umbrella mints no `[ED#n]`. Section 4 carries one line for each slice: its baseline, the total of its drivers and its largest driver as `<SLICE-KEY>/[ED#n]`, or "not known" for a tier-1 slice. The umbrella's baseline is their sum, and the brief's first section argues from those lines. The slices' grounding files are not landed.
- **Rule 4.** Proposed from the landed proposals' package and driver rows, each at the smallest row that names the work: one driver's hours in one package, else a package. A slice's two fixed packages (`proposal-format.md` §7) are never proposed as packages; a driver's hours in one of them are proposed like any other. Slices that hold the same work are proposed as one group, and all but the largest come off. A record two slices cite by its qualified form, `<BRD-KEY>/<id>`, is offered first. The array: `["Separate pieces of work — keep all", "One piece of work — count it once; the umbrella names what comes off", "Partly the same — you'll be prompted for the hours and the reason"]`. What comes off is one line for each package it comes from: its hours, with Low and High in the proportion that package's bear to its Expected, and the roles in that package's proportion, the largest role taking what the rounding leaves. Hours the operator gives for *Partly the same* come off the smallest row of the group, and are at most its hours. The umbrella lists every group the operator ruled on, kept or taken off. A re-run reads that list in the prior revision first, asks again only where one of its rows has changed, and names in the changelog each group the prior run did not propose.
- **Rule 5.** `figures` on the umbrella, whose three tables have fixed columns too: `Slice | <roles> | Expected | Low | High | Hours by grade | Tier`, the cell of *Hours by grade* written `High 60, Medium 100` and adding up to *Expected*; the hours table for its own packages; and `Deduction | From | <roles> | Expected | Low | High`.
- **Rule 6.** `BRD_PROPOSAL_NO_SLICE_INCLUDED`, after the walk, and again after an exclusion in Phase 6. `record` refuses an empty `--included`, and its help and error text no longer offer one.
- **`proposal-reviewer`:** check 9 derives rule 2's counts from the ledgers it is given; check 2 asks for no grade of a whole slice; checks 1 and 7 and its count of the places that read a check differently on an umbrella follow.
- **An inclusion against the walk's advice** is named in the run's report, not in the document (P10-25).
- **Texts:** `proposal-format.md` §4, §10, §13, §14, §15.1; `/brd-proposal` *Ending early*, Phases 0 to 3 and 5 to 11, Phase 13, the Final report and the frontmatter; `docs/commands/brd-proposal.md`; `docs/reference/proposal-format.md`; `docs/README.md`; the two map lines in `.claude/rules/product-workflows.md`; `coverage-ledger-format.md`'s list of readers; and `phase-handoff.md` §4.0's row for a slice's ledger, a GIT-G1 file, to be named in the pull request; the script's docstring and self-test.
