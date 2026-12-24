# The BRD price proposal: totals that add up and promises that hold

Date: 2026-12-24, revision 1. Status: **draft, for the maintainer's approval.** The first half is for the decision; the annex holds the exact rules for the builders.

## In short

`/prd-proposal` prices one slice of a BRD. `/brd-proposal` puts the slices' prices together into one proposal for the whole programme, the **umbrella**. The full review of the plugins found that the umbrella can tell a customer two untrue things:

1. **A total that is too high.** It adds one release campaign on top of the one each slice has priced already. In a worked example of three slices it gives 556 hours where 435 is right. The check that should find work two slices share compares numbers that mean something else in each slice, so it finds none of it and flags unrelated work instead.
2. **A promise that is not kept.** It counts every requirement a slice took on as priced, also where the slice later deferred it, or the customer withdrew it. On the bookstore BRD of October it would say that 19 of 19 requirements are priced. The truth is 16, and the reviewer's own check would reject the true sentence.

`/prd-proposal` is sound and is only patched, outside this design. The umbrella's rules are written anew, in six short rules, and a small script adds up the figures, so that neither the author nor the reviewer has to do sums.

Four questions at the end need your answer. "Yes to all" is enough.

## Words used

- **Slice** — one part of a BRD, built as one PRD, with a price proposal of its own.
- **Included slice** — one whose proposal the umbrella counts. The operator decides this at the start of the run.
- **Package** — a `[WP#n]`, a piece of work with its hours. **Driver** — an `[ED#n]`, a reason why a package costs what it does, with its evidence.
- **Grade** — High, Medium or Low, for each package. It decides how wide the range round its hours is.
- **Ledger** — `coverage-ledger.md`, one row for each requirement, saying what became of it. The BRD has one, and so has each slice.

## The six rules

1. **A slice's line is what the script reads from that slice's proposal**: its hours, its range, its hours by grade, its tier. The umbrella computes none of them again. A proposal the script cannot read is named, and priced again by `/prd-proposal`.
2. **The statement of what is covered follows each requirement into its slice.** The BRD's ledger says which slice took it; that slice's ledger says what the slice did with it. The proposal then prints counts: priced; withdrawn or rejected; deferred; in a slice left out; not given to any slice; not readable. Each requirement that is not priced is listed with its words, not only its number.
3. **The umbrella prices only work that no slice holds**: running the programme, joining the slices, testing them together, and one release across them. Each slice's own test and release hours stay in its line. Every package states what it rests on, such as "three slices, two of them dependent". It carries no drivers of its own; the proposal shows each slice's largest driver instead.
4. **Shared work is found by reading, not by comparing numbers.** The run reads the slices' packages side by side, proposes the pairs that seem to build the same thing, quotes both, and the operator decides. Where it is the same work, the smaller of the two is taken off, as a line of its own. The proposal says that work which neither slice names cannot be found this way.
5. **The total is the slices' lines, plus rule 3, less rule 4**, added up by the script.
6. **A programme with no included slice has no proposal.** The run stops and says so.

In the example: 435 hours, where today's text gives 556.

## The script

`proposal-record.py`, which already keeps the record of what a proposal was priced from, learns one more command, `figures`. It reads the tables of a proposal and adds up the rows, the columns, the ranges, and the hours by role and by grade. It prints the totals and every figure that does not agree. Both proposal commands run it before the review, and again after the last edit. Today nothing but a reader checks the sums, and an edit after the review is checked by nobody.

For that, a slice's proposal needs tables with fixed columns. They are the ones the October run chose by itself. A proposal without them is priced again before an umbrella can include it.

## Batches

| Batch | What |
|---|---|
| 1 | The fixed tables, how a package's hours are reached, the rounding rule, and `figures`, in `/prd-proposal` and the format |
| 2 | The six rules, in `/brd-proposal`, the format and the reviewer |

`/brd-proposal` stays out of the demo until both have landed. Batch 2 comes after the design for the customer's requirements and corrections, since a withdrawn requirement reaches the slice's ledger more often then.

## What this leaves alone

- Hours only, no money, as decided.
- The hours stay the model's own estimate, as decided. What is new is that the document shows how each package's hours are made up.
- Who decides which slices are included, and the record of what a proposal was priced from.

## Risks

- **Every umbrella written before reads as out of date once.** That is true of it: its coverage was counted by the old rule. The release notes say so.
- **Two slices may share work that neither describes.** The reading misses it, as today's check did. The proposal says so to the customer.
- **A slice priced before batch 1 is priced again.** Its hours should not move by more than the rounding, and the next proposal's changelog names each that does.

## Questions

1. **Is shared work found by reading the slices' packages, with the operator deciding on each pair?** Recommended: yes. The comparison of numbers has never been able to work.
2. **Do the slices' own test and release hours stay in the total, with the umbrella adding only what goes across slices?** Recommended: yes. The other way, one campaign for the whole programme, means taking hours out of each slice's price.
3. **Does the umbrella have no cost drivers of its own, and show each slice's largest one instead?** Recommended: yes. Its own packages rest on the shape of the programme, not on a finding in the code.
4. **Does `/prd-proposal` show its hours once before it writes the document, and let the operator correct a package, with a reason?** Recommended: yes. It is one more question in each run, and the first time anybody but the reviewer sees the numbers.

---

# Annex: the exact rules

Tree: `771197c7f`. Findings covered: P10-1 to P10-6, P10-13, P10-15 (the umbrella's half), P10-19, P10-22, P10-23, P10-25 and CE2-1 of the full review of 2026-12-24. Patched outside this design: P10-7 to P10-12, P10-14, P10-16 to P10-18, P10-20, P10-21, P10-24, P10-26 to P10-29.

## B1. Tables and sums (batch 1)

- **Drivers:** `Driver | What it is | Evidence | Packages and hours | Hours`, the October run's columns word for word (`proposal-format.md` §8).
- **How a package's hours are reached.** The hours of its requirements at face value, plus the hours each driver adds to it; the two fixed packages carry the rest, stated. Printed as one line per package that adds up to its hours. At tier 1, where drivers are not known, the third part reads "not evidenced". No rate for each kind of requirement: the approved design keeps the hours the model's own.
- **The hours, the grades and the weeks** take fixed tables too; the week table is the October run's.
- **Rounding.** A total is the sum of the figures as printed. One decimal place, halves up, computed with `decimal`, never with binary floats.
- **A range** is tested on each side by itself, with a floor for High. The proposal states its hours by grade; no table, and no check, speaks of one grade for a whole slice.
- **`proposal-record.py figures <proposal.md>`** reads those tables, adds up rows, columns, ranges and the lines of the second point, and prints as JSON the totals, the hours by role, the hours by grade, the baseline, each package's largest driver, and every mismatch by table and row. Exit 0 with none, 1 with some, 2 where a table is missing or cannot be read. It writes nothing.
- **Who runs it:** both commands, in the pre-lint and again after the last edit. `proposal-reviewer` check 2 keeps what a script cannot judge.
- **The question** (question 4), before `/prd-proposal` Phase 7: `["Use these hours (Recommended)", "Correct a package — you'll be prompted for the package, the hours and the reason"]`. A correction is kept, with its reason, beside the package.

## B2. The umbrella (batch 2), `proposal-format.md` §14 and `/brd-proposal` Phases 6 and 7

- **Rule 1.** The row is `figures`' output for the slice's landed `proposal.md`, with a note where the slice's inputs have moved since.
- **Rule 2.** For **every** slice, included or not, the hop of `coverage-ledger-format.md` §6.1 is resolved in that slice's `coverage-ledger.md`, as the same commit holds it. `covered-here` in an included slice is priced. `deferred-to`, `rejected`, an excluded slice, `unallocated`, and a ledger that cannot be read are counted and listed apart. A row a sibling took over is followed to that sibling. A `superseded-by` row is in no count: its replacement is. A root row that reads `covered-here` counts as not given to any slice. `proposal-record.py`'s `umbrella_inputs` and `_ref_umbrella` take each slice's `coverage-ledger.md` as an input, and §15.1's umbrella table with them.
- **Rule 3.** The package that today reads "one release and one acceptance campaign rather than one per slice" becomes testing the slices together and one release across them. The umbrella mints no `[ED#n]`. Section 4 carries one line for each slice: its baseline, the total of its drivers, and its largest driver as `<SLICE-KEY>/[ED#n]`. The umbrella's baseline is their sum. The slices' grounding files are not landed: they run to megabytes, and the slice's own review has resolved each driver.
- **Rule 4.** The pairs are proposed from the landed proposals' package and driver rows. The two-option array of Phase 6 step 4 stays. A record both slices cite by its qualified form, `<BRD-KEY>/<id>`, is offered first. The deduction is the smaller row's hours, at the range of the package they stand in, split over the roles as that package is.
- **Rule 5.** `figures` on the umbrella: the rows, plus its own packages, less the named deductions.
- **Rule 6.** `BRD_PROPOSAL_NO_SLICE_INCLUDED`, after the walk of the slices and before anything is written. `--included ""` goes from the script's help and its error text.
- **`proposal-reviewer`** check 9 derives rule 2's counts from the ledgers it is given; check 2 asks for no grade of a whole slice.
- **Texts that say the same:** `proposal-format.md` §13, §14, §15.1; `/brd-proposal` Phases 5 to 7, the Final report and the frontmatter; `docs/commands/brd-proposal.md`; `docs/reference/proposal-format.md`; `coverage-ledger-format.md`'s list of readers and `phase-handoff.md` §4.0's row for a slice's ledger, that last one a GIT-G1 file, to be named in the pull request.
- **An inclusion against the walk's advice** is named in the run's report, not in the document (P10-25).
