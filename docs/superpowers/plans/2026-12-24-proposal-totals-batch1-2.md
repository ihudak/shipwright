# The Price Proposals: Totals That Add Up, Batches 1 and 2 — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A script adds up every table of a price proposal before a customer sees it, and the programme's proposal says of each requirement what became of it.

**Architecture:** `proposal-record.py` learns `figures`, which reads tables of a fixed form and prints their totals and every figure that disagrees. Batch 1 fixes the form and runs it in `/prd-proposal`, and closes that command's other findings with it. Batch 2 writes the six rules of the umbrella into `/brd-proposal`, whose lines come from what `figures` prints for each slice.

**Tech Stack:** Markdown commands, agents and references that agents carry out in order; `proposal-record.py` (Python 3, standard library); the repository's own gates.

**Spec:** `docs/superpowers/specs/2026-12-24-proposal-totals-design.md`, revision 3, annex included, approved 2026-12-24 with its three questions as recommended. With it questions 32, 33 and 34 of `$F/decisions.md`, as recommended. Where this plan and the design differ, the design wins, save the rows of *Where the design is silent, or the tree says otherwise*.

**Findings:** `F=/home/ihudak/dev/ai-tools/ai-workflows-wt/full-review/.superpowers/sdd/2026-12-24-full-review`: `$F/findings/P10.md` as `$F/checks/CE2.md` amends it (the check wins), and Minor 6 of `$F/fix/LP3b-review.md`.

**Review of this plan:** `$F/checks/PLAN-proposal-totals.md`, taken in whole; *Taken otherwise than reviewed* says where its text was changed.

**Where the builder starts.** From `main`, once the demo batch is on it, never from this branch, which is older. The old texts below were counted on `85cc443a8`. **Before its first edit each builder counts every old text of its task again**, whitespace collapsed, and where a count differs reads the passage and says so in its report. Pull request 311 is on `main`; it and the demo batch change texts near these: `epic-picker.md`'s *Finished, or a draft* test, `/prd-proposal`'s stop on a draft PRD, `branch-naming.md` §3, and the git commands of both proposal commands, which now name a branch in full and pass `--no-overwrite-ignore`. No step here edits those, and a git command this plan adds names its branch in full. On 2026-12-24 each old text that a step quotes and replaces had one count on all three of `85cc443a8`, `main` at `9a7786e01` and the demo branch at `51453b544`, which is not finished. **The script half is built and approved**: Tasks 1, 5a and 9, on `feat/proposal-figures` up to `adc4876d5`. The builder of the texts takes it in as *Order* says and changes nothing in it.

**Commit messages** end with one line and nothing after it, in place of the two the contract gives: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`

## Global Constraints

- **`. /tmp/claude-1000/s/169491817995/scratchpad/safe-env.sh` is the first line of every shell call**, save a `git commit` or `git merge` in the worktree, which is a call of its own without it.
- `$F/fix/implementer-contract.md` binds every task, reports and scratch rules included. No push, no subagents, no nested `claude`. `python3 -I -B`.
- The smallest text that carries the rule. A rule is stated once, in `proposal-format.md`, and cited. No text says why it was changed.
- After each edit, re-read the whole paragraph and its neighbours. A sentence the edit makes false is part of the task.
- Count each retired phrase before and after, whitespace collapsed, over `plugins/`, `README.md`, `CLAUDE.md`, `.claude/rules/` and `docs/maintainers/`, changelogs left out.
- An array is presented word for word: two to four options, no authored *Other*, text asked for as `(you'll be prompted …)`.
- **Hours only.** No rate, no currency sign, no sum of money in either document, in the profile or in an example.
- A table cell on a page under `docs/` holds at most 200 characters.
- **The October proposal** is `/home/ihudak/dev/e2e-plan2/bookstore-specs/specifications/BRD-BOOK-2-*/PRD-BOOK-2-01-*/proposal.md`, in a real repository: read by its literal path, copied to scratch, never written.
- **Closed to this plan:** each command's start, which is its preflight step, and its *Ending early* paragraph; another session held them until it released *Ending early* and the end-of-run phases on 2026-12-24, and Task 19 writes them. Three edits stand in or near them, and are named to that session before their task starts: a clause of `/brd-proposal`'s *Ending early* (Task 11 Step 9), which goes into the report where it has not been freed, and one phrase of each command's opening, above *Ending early* (Task 4a Step 7, Task 11 Step 1).
- **Checks for each task:** `/tmp/claude-1000/s/169491817995/scratchpad/gates.sh <worktree> check-docs citations`. A task that edits a `choices:` array or a page under `docs/` also runs `./scripts/check-docs.sh --root .` once, in the background. One that edits a reference under a `<!-- part: … -->` or `<!-- entry: … -->` marker first runs `python3 -I -B scripts/reference-parts.py generate` and commits the generated files. One that edits the script runs its `--selftest` once at the end, and the one case it is writing while it works.
- No release files before Task 16.

## Review Focus

1. **A half.** 45 hours at −15 % is 38.25, printed 38.3; Python's `round()` gives 38.2. Expect `decimal`, halves up, everywhere a figure is made or tested. (Tasks 1, 3, 9)
2. **A column whose exact total rounds otherwise.** Three Low packages print lows of 7.2, 16.0 and 8.3: the total is 31.5, though 57 × 0.55 is 31.35. Expect 31.5 to pass and 31.4 to be named. (Task 1)
3. **A requirement the slice's PRD leaves out with a reason**, while its ledger still reads `covered-here`. Expect it not to be counted as priced. (Task 12)
4. **Two slices that built the same check.** Expect the operator asked once, the smaller row taken off once, and nothing asked about the two release packages. (Task 12)
5. **The proposal of October.** Expect one row named as unreadable, its drivers' total, and nothing else. (Tasks 1, 7)
6. **A proposal edited after the review.** Expect the script run again, and no handoff while a figure disagrees. (Tasks 3, 13)
7. **A requirement the customer withdrew after its slice was priced**, in either spelling of the ledger's cell. Expect it counted as withdrawn, and a note under the slice's line that its hours are still in the total. (Tasks 10, 12)
8. **Two groups of shared work that meet in one package.** Expect no more taken out of the package than it holds. (Tasks 1, 12)

## Where the design is silent, or the tree says otherwise

| Point | Settled as, and why |
|---|---|
| **"Priced" is true where `/create-prd` has checked the row.** The check has landed on this branch, so the count is named *priced*. But that check lets a row stay out of the PRD: `- [ ] … — [BR#n], not in this PRD: <reason>`, while the ledger still reads `covered-here` | Such a row is counted as *not yet placed*, with its reason, and so is one that a PRD with `Traces to:` lines names nowhere. One that a story still carries in part is priced, with the part named. A PRD written before those lines was never checked: its rows count as priced, and the statement says of that slice that the word means *taken on by it* (Task 12). Without this the umbrella makes the false promise the design removes |
| **The programme's total has no table.** The design fixes three, and none holds the sum of the three | A fourth, `Programme`, of four rows; and a fifth for the slices' baselines and drivers, whose sum is the umbrella's baseline. They hold the two figures a customer compares, and otherwise no script reads either (Tasks 9, 10) |
| A requirement the PRD of an included slice holds and that slice's proposal leaves unpriced, by its section 20 (§8) | A count of its own, *not priced*, so that there are seven, with that section's reason (Tasks 10, 12, 13). Settled by the coordinator on 2026-12-24, and again after the review of Tasks 6 and 7: priced where a package of its slice delivers it, a part left out named beside it; not priced where section 20 names it whole, or where only an open question of the PRD names it, since no hours stand for that. Which grounds leave a requirement unpriced stands in §8: something still open, or work that is not the vendor's; the count takes both, with the reason section 20 gives. Called priced, it would be the false promise the design removes; *not yet placed* would be false too, since a slice took it. Task 17 has the script count; until its texts are in, the reviewer's check 9 holds it |
| How `figures` knows an umbrella | By `--umbrella`, passed by the command. Told by its tables, an umbrella that lacks its first one would be read as a slice |
| A slice's own copy on the default branch | `figures` takes `--specs` and `--ref`, as `check` does, since Phase 3 lands no priced slice's proposal |
| Who works out a deduction's Low, High and roles | `figures --deduct '[WP#n]=<hours>'`, on that slice's proposal, once for each line that comes off it. It is five divisions and a remainder, and no reader checks them. It is an option of the one new command, not a second one |
| What holds the umbrella to its slices after the last edit | `figures --umbrella --slices <dir>`: the script reads the slices' landed proposals, and which of them count from the umbrella's record. No table gains a column. Only the run's own list of slices can say that the record is wrong (Tasks 9, 13) |
| `--hours-per-week` | An option of `figures`: the week table's FTEs are the one figure of the five tables that rests on the profile |
| Two groups that take more out of a package than it holds | The operator says which ruling stands; the other group is listed as giving way. `--deduct` refuses the two together, and `--slices` names them in the umbrella (Tasks 1, 9, 12) |
| An unreadable week table | It is named, and does not make a slice unreadable: the umbrella takes nothing from it, and re-pricing a slice for it would cost the customer a revision |
| Low and High printed in whole hours, as before the precision rule | Tested at the precision they are printed in. A new proposal prints one decimal |
| A band narrower than its grade allows | `figures` names it beside the mismatches, on each side by itself. It is mechanical and the reviewer has no way to run anything |
| The tier is "the frontmatter's `readiness_tier`", but no text gives a proposal a frontmatter | `proposal-format.md` §4 fixes it, as the October run wrote it (Task 2) |
| Where an operator's correction of a package stands (question 32) | On a line of its own in the bridge under the drivers, with who set it and why, so the customer sees it and a re-run finds it |
| "Neither" at the question of question 33 | The run writes a first revision: no changelog, nothing archived. Git holds the merged file |
| `--redo` | It frees the figures and nothing else: ids, archive and changelog stay (P10-12) |
| Which Epics count for tier 4 (question 34) | Each `EPIC-` folder whose `epic.md` the default branch holds. No Epic carries a mark that retires it |
| P10-7: an excluded slice that has not landed | The command leaves it out of `stamp`'s `--excluded`, as CE2 has it; the script is not changed |
| P10-9: which hits of `bundle-scan.py tokens` count | Six of its classes. On the October proposal it prints 15 groups: 14 are the dependencies D1 to D7 read as our decision rows, and one is `$SPECS_PATH` inside the `priced-against` record |
| P10-14: a part-time role | The profile gains `share`, a number up to 1; without it no week can be shown full |
| P10-29: the record's temporary file | It is written into the landed copies' directory, which every end of the run already removes, so no *Ending early* text changed for it. On a specs tree that is no git repository the head of the handoff removes it, or, since Task 19, the end of the run before that |
| The third answer on shared work | Written `(you'll be prompted for …)`, as `escalation-rules` §0 fixes that form; the design's annex has a dash |
| What a failed `figures` or `split-rows.py` says | `*_RECORD_FAILED`, whose sentence speaks of currency alone today; both are widened (Tasks 3, 11) |
| P10-2's qualified record, `<BRD-KEY>/<id>` | Offered first, as the design says; it is no longer the only thing found |

## Taken otherwise than reviewed

| Finding | What stands here, and why |
|---|---|
| I-1 | Its text finds the priced PRD by comparing an id, which `/brd-proposal` Phase 2 forbids a run to do; that phase's `check` already says whether `prd.md` moved, so the step reads its answer. And a withdrawal always freezes a `[CD#n]` in the slice's own register, an input, so the slice reads stale; the test missed it for the cell's spelling alone. A slice that still reads current is one whose ledger moved by itself, by hand (run: `check` prints `"current": true`). The text covers both |
| I-2 | A check of the deductions against the slice's line passes 27 hours out of a package of 21, since the line is 96, and an umbrella holds no package of its slices. So what comes off one slice is asked for in one `--deduct` call, which refuses it; the check against the line stays beside it. The two groups are put as a question with an array, the one that gives way is listed, and one driver's part of a package is held to the same rule. In the example C has no driver, so the second group meets its package |
| I-3 | The *Land it* row offers *Include it as it stands*, which no run can honour where the merged copy is unreadable or wrong. There its array has two options (Task 11 Step 4) |
| I-4 | With Task 5 split, S changes the script alone and generates nothing, so P needs no second `generate` after the merge |
| M-3 | The paragraph is written anew: what follows the replaced sentence counts in points. Two more places speak of the tolerance, `/prd-proposal` Phase 6 step 4 and the page |
| M-4 | `what` stays beside the new fields, for a disagreement no figure settles, such as a driver on a withdrawn package |
| M-7 | §15.4 reads "to a temporary file, never inside a repository", which is true of both commands and both kinds of tree, also between the two batches |

## Questions for the maintainer

All three were answered with yes on 2026-12-24. Tasks 8, 15 and 18 build them.

**A. What waits on an open branch (Task 8).** `phase-handoff.md` §3.7 lists the six commands that may read the branch gate's answer and go on where it says stop, and says that a caller that wants to adds itself there first. May `/brd-proposal` be added, to learn which slice proposals wait on an open pull request, and `/prd-proposal`, to find the shared profile on one? *Recommended: yes.* Its cost: on a first umbrella run the gate runs once for each slice without a merged proposal, and asks `origin` each time which branches it has. Otherwise both read only the `prd/` branches this clone already knows, so a proposal a colleague has pushed since the last fetch still counts as never written.

**B. The same question in `/brd-proposal` (Task 15).** Question 33 was answered for `/prd-proposal`. The programme's proposal has the same defect (P10-10 names both). May `/brd-proposal` ask too which version the customer has, where the file on disk is not the merged one? *Recommended: yes, and only then.* Until then it goes on taking the file on disk.

**C. Stopping where nothing has changed (Task 18).** A run of `/prd-proposal` over a proposal whose inputs are all as they were writes a new revision in which nothing moved. `/brd-proposal` offers to stop there. May `/prd-proposal` offer it too?

## The worked example

One invented BRD, ACME-9 *Invoice portal*, of three slices, each with a release of its own. Worked out by hand from the design's rules, before any script; the sums were then checked with a calculator that shares no code with it. Every task that tests a figure takes it from here. Hours; TL, BE and QA are the profile's `tl`, `be`, `qa`; `hours_per_week` is 40.

### The slices

**A, ACME-9-01 *Invoice intake*, tier 3.** The tables as a proposal holds them:

```markdown
| Requirement | Face-value reading | Hours |
|---|---|---|
| Refuse a second copy of an invoice | compare the number | 5 |
| Show why a copy was refused | one message | 3 |
| The intake screens | one form | 4 |
| Testing | try it once | 2 |
| **Total** | | **14** |

| Driver | What it is | Evidence | Packages and hours | Hours |
|---|---|---|---|---|
| [ED#1] | **Copies are not found today** | [CG#5] (`intake/check.py:40-52`) | [WP#2] 18, [WP#4] 4 | 22 |
| [ED#2] | **A reason on every refusal** | [CD#1] | [WP#3] 9 | 9 |
| **Total** | | | | **31** |

| Package | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|
| [WP#1] Discovery and design | 10 | 6 | 4 | 20 | 16.0 | 28.0 |
| [WP#2] Duplicate check and rules | 4 | 34 | 7 | 45 | 38.3 | 58.5 |
| [WP#3] Intake screens | 2 | 21 | 7 | 30 | 24.0 | 48.0 |
| [WP#4] Test, UAT and release | 5 | 8 | 12 | 25 | 20.0 | 35.0 |
| **Total** | **21** | **69** | **30** | **120** | **98.3** | **169.5** |

| Package | Confidence | Band | Range (hours) | Reason |
|---|---|---|---|---|
| [WP#1] | Medium | −20 % / +40 % | 16.0 – 28.0 | No decision covers it |
| [WP#2] | High | −15 % / +30 % | 38.3 – 58.5 | [AD#1] covers it |
| [WP#3] | Medium | −20 % / +60 % | 24.0 – 48.0 | Widened above: no design of the screens exists |
| [WP#4] | Medium | −20 % / +40 % | 20.0 – 35.0 | One environment is assumed |
| **Total** | | | **98.3 – 169.5** | Each total is the sum of its column |

| Week | Packages | TL | BE | QA | Hours |
|---|---|---|---|---|---|
| 1 | [WP#1] | 10 (0.25 FTE) | 6 (0.15 FTE) | 4 (0.10 FTE) | 20 |
| 2 | [WP#2] | 4 (0.10 FTE) | 34 (0.85 FTE) | 7 (0.18 FTE) | 45 |
| 3 | [WP#3] | 2 (0.05 FTE) | 21 (0.53 FTE) | 7 (0.18 FTE) | 30 |
| 4 | [WP#4] | 5 (0.13 FTE) | 8 (0.20 FTE) | 12 (0.30 FTE) | 25 |
| **Total** | | **21** | **69** | **30** | **120** |
```

- Low of [WP#2]: 45 × 0.85 = 38.25, halves up 38.3. High: 45 × 1.3 = 58.5. [WP#3] above: 30 × 1.6 = 48.
- Columns: TL 10 + 4 + 2 + 5 = 21. BE 6 + 34 + 21 + 8 = 69. QA 4 + 7 + 7 + 12 = 30. 21 + 69 + 30 = 120 = 20 + 45 + 30 + 25.
- Low 16.0 + 38.3 + 24.0 + 20.0 = 98.3. High 28.0 + 58.5 + 48.0 + 35.0 = 169.5.
- By grade: High 45; Medium 20 + 30 + 25 = 75.
- The bridge, in short: 14 (baseline) + 31 (drivers) + 75 (the rest) = 120. The rest is 20 in [WP#1], 19 in [WP#4], and 19 and 17 in the two middle packages, of which the document says what they are (§8).
- FTE: 7 ÷ 40 = 0.175, halves up 0.18; 21 ÷ 40 = 0.525, 0.53; 5 ÷ 40 = 0.125, 0.13. `round()` gives 0.17 and 0.12 for the first and the third.

**B and C are given in short**, and so are the slices of the second example. A fixture writes each as A is written: the five tables, `**Total**` rows, the grade, band and range in the grades table, the baseline as one row and its total, and `Withdrawn` as a plain word.

**B, ACME-9-02 *Payment run*, tier 2.** Baseline 11. Drivers: [ED#1] *Copies of an invoice are paid twice today*, [WP#2] 14; [ED#2] *Two people approve*, [WP#3] 6, [WP#5] 2, 8 in all; [ED#3] Withdrawn; total 22.

| Package | Grade | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|---|
| [WP#1] Discovery and design | Medium | 8 | 4 | 3 | 15 | 12.0 | 21.0 |
| [WP#2] Payment run with the duplicate check | Medium | 5 | 27 | 6 | 38 | 30.4 | 53.2 |
| [WP#3] Approval | Medium | 2 | 14 | 5 | 21 | 16.8 | 29.4 |
| [WP#4] Withdrawn | | | | | | | |
| [WP#5] Test, UAT and release | Medium | 4 | 7 | 11 | 22 | 17.6 | 30.8 |
| Total | | 19 | 52 | 25 | 96 | 76.8 | 134.4 |

**C, ACME-9-03 *Supplier report*, tier 1.** Baseline 9; the drivers are not known.

| Package | Grade | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|---|
| [WP#1] Discovery and design | Low | 6 | 5 | 2 | 13 | 7.2 | 23.4 |
| [WP#2] Report and export | Low | 3 | 20 | 6 | 29 | 16.0 | 52.2 |
| [WP#3] Test, UAT and release | Low | 3 | 4 | 8 | 15 | 8.3 | 27.0 |
| Total | | 12 | 29 | 16 | 57 | 31.5 | 102.6 |

- 13 × 0.55 = 7.15 → 7.2. 29 × 0.55 = 15.95 → 16.0. 15 × 0.55 = 8.25 → 8.3. The sum of the printed lows is 31.5; 57 × 0.55 = 31.35 would print 31.4, and is not the total.

### The programme, all three slices included

```markdown
| Slice | TL | BE | QA | Expected | Low | High | Hours by grade | Tier |
|---|---|---|---|---|---|---|---|---|
| ACME-9-01 Invoice intake | 21 | 69 | 30 | 120 | 98.3 | 169.5 | High 45, Medium 75 | 3 |
| ACME-9-02 Payment run | 19 | 52 | 25 | 96 | 76.8 | 134.4 | Medium 96 | 2 |
| ACME-9-03 Supplier report | 12 | 29 | 16 | 57 | 31.5 | 102.6 | Low 57 | 1 |
| **Total** | **52** | **150** | **71** | **273** | **206.6** | **406.5** | **High 45, Medium 171, Low 57** | **1** |

| Package | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|
| [WP#1] Running the programme | 18 | 0 | 0 | 18 | 9.9 | 32.4 |
| [WP#2] Discovery and design across the slices | 8 | 4 | 0 | 12 | 6.6 | 21.6 |
| [WP#3] Joining the slices | 2 | 12 | 4 | 18 | 9.9 | 32.4 |
| [WP#4] Testing the slices together, and one release across them | 2 | 3 | 9 | 14 | 7.7 | 25.2 |
| **Total** | **30** | **19** | **13** | **62** | **34.1** | **111.6** |

| Deduction | From | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|---|
| The duplicate check, built once | ACME-9-02/[WP#2] | 1.8 | 10.0 | 2.2 | 14 | 11.2 | 19.6 |
| The list screen, partly shared | ACME-9-03/[WP#2] | 0.6 | 4.2 | 1.2 | 6 | 3.3 | 10.8 |
| **Total** | | **2.4** | **14.2** | **3.4** | **20** | **14.5** | **30.4** |

| Programme | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|
| Slices | 52 | 150 | 71 | 273 | 206.6 | 406.5 |
| Own packages | 30 | 19 | 13 | 62 | 34.1 | 111.6 |
| Less shared work | 2.4 | 14.2 | 3.4 | 20 | 14.5 | 30.4 |
| **Total** | **79.6** | **154.8** | **80.6** | **315** | **226.2** | **487.7** |

| Slice | Baseline | Drivers | Largest driver |
|---|---|---|---|
| ACME-9-01 | 14 | 31 | ACME-9-01/[ED#1] 22 |
| ACME-9-02 | 11 | 22 | ACME-9-02/[ED#1] 14 |
| ACME-9-03 | 9 | not known | not known |
| **Total** | **34** | | |
```

- **The tier** is the lowest of 3, 2 and 1, so the programme's own packages are graded Low at most: 18 × 0.55 = 9.9 and 18 × 1.8 = 32.4; 12: 6.6 and 21.6; 14: 7.7 and 25.2.
- **Rule 4, the first group.** A's [ED#1] has 18 hours in [WP#2], B's [ED#1] 14 in its [WP#2]. The operator says one piece of work; the smaller comes off. B's [WP#2] is 38 hours, 30.4 to 53.2. Low 14 × 30.4 ÷ 38 = 11.2. High 14 × 53.2 ÷ 38 = 19.6. TL 14 × 5 ÷ 38 = 1.84 → 1.8. BE 14 × 27 ÷ 38 = 9.95 → 9.9. QA 14 × 6 ÷ 38 = 2.21 → 2.2. They add to 13.9, so BE, the largest, takes the 0.1: 10.0.
- **The second group.** A's *Intake screens* (30) and C's *Report and export* (29) share a list screen: partly the same, 6 hours, off the smaller row. Low 6 × 16.0 ÷ 29 = 3.31 → 3.3. High 6 × 52.2 ÷ 29 = 10.8. TL 0.62 → 0.6, BE 4.14 → 4.1, QA 1.24 → 1.2, together 5.9; BE takes the 0.1: 4.2.
- The slices' two fixed packages are never proposed, though each slice has a release.
- **The total.** TL 52 + 30 − 2.4 = 79.6. BE 150 + 19 − 14.2 = 154.8. QA 71 + 13 − 3.4 = 80.6. Together 315.0 = 273 + 62 − 20. Low 206.6 + 34.1 − 14.5 = 226.2. High 406.5 + 111.6 − 30.4 = 487.7.

**Coverage.** Fifteen rows in the root ledger:

| Row | The root's row | The slice's row, and its PRD | Count |
|---|---|---|---|
| [BR#1], [BR#2] | `covered-by: ACME-9-01` | `covered-here`; a story traces each | priced |
| [BR#3] | `covered-by: ACME-9-01` | `rejected: ACME-9-01/[CD#2]` | withdrawn or rejected |
| [BR#4] | `covered-by: ACME-9-01` | `covered-here`; the PRD reads `[BR#4], not in this PRD: the mail service is replaced next year` | not yet placed |
| [BR#5], [BR#8] | `covered-by: ACME-9-02` | `covered-here`; a story traces each | priced |
| [BR#6] | `covered-by: ACME-9-02` | `deferred-to: ACME-9-02` | deferred |
| [BR#7] | `covered-by: ACME-9-02` | `superseded-by: [BR#5]` | none |
| [BR#9] | `covered-by: ACME-9-03` | `covered-here`; the PRD has no `Traces to:` line at all | priced, with the sentence on that slice |
| [BR#10] | `covered-by: ACME-9-03` | `unallocated` | not yet placed |
| [BR#11] | `covered-by: ACME-9-03` | no row | not readable |
| [BR#12] | `deferred-to: ACME-9` | — | deferred |
| [BR#13] | `rejected: [DEF#4]` | — | withdrawn or rejected |
| [BR#14] | `unallocated` | — | not yet placed |
| [BR#15] | `superseded-by: [BR#2]` | — | none |

"13 requirements, and 2 more replaced by another": 5 priced, 0 not priced, 2 withdrawn or rejected, 2 deferred, 0 in a slice left out, 3 not yet placed, 1 not readable. 5 + 0 + 2 + 2 + 0 + 3 + 1 = 13. Read from the root alone, as today, eleven of the fifteen rows name an included slice and count as priced: the statement would say 11 of 15.

### The same programme with C left out

- Slices: TL 40, BE 121, QA 55, 216 hours, 98.3 + 76.8 = 175.1 to 169.5 + 134.4 = 303.9; High 45, Medium 171; tier 2.
- Own packages, estimated again for two slices, Medium at most: 14 (TL 14), 10 (TL 7, BE 3), 10 (TL 1, BE 7, QA 2), 11 (TL 2, BE 2, QA 7). TL 24, BE 12, QA 9, 45 hours. Low 11.2 + 8.0 + 8.0 + 8.8 = 36.0. High 19.6 + 14.0 + 14.0 + 15.4 = 63.0.
- Less the first group alone: 1.8, 10.0, 2.2, 14 hours, 11.2 to 19.6.
- **Total:** TL 62.2, BE 123.0, QA 61.8, **247 hours, 199.9 to 347.3.** Baseline 14 + 11 = 25.
- Coverage: 4 priced, 0 not priced, 2 withdrawn or rejected, 2 deferred, 1 in a slice left out ([BR#9]), 3 not yet placed, 1 not readable: 13. [BR#10] stays *not yet placed*: the slice's word comes first.

### Two groups over one package

The first example with other rulings. A's *Intake screens* (30) and B's *Approval*, [WP#3] (21), are one piece of work: 21 hours come off ACME-9-02/[WP#3]. B's [ED#2] has 6 hours in that same package, and C's *Report and export* (29) holds the same work: 6 more. **27 hours would leave a package of 21**, so one ruling gives way.

| What comes off ACME-9-02/[WP#3] | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|
| The approval screens | 2 | 14 | 5 | 21 | 16.8 | 29.4 |
| The approval list | 0.6 | 4.0 | 1.4 | 6 | 4.8 | 8.4 |

- 6 × 2 ÷ 21 = 0.57 → 0.6; 6 × 14 ÷ 21 = 4.0; 6 × 5 ÷ 21 = 1.43 → 1.4; together 6.0, nothing left over. Low 6 × 16.8 ÷ 21 = 4.8; High 6 × 29.4 ÷ 21 = 8.4.
- **The first stands:** TL 82 − 2 = 80, BE 169 − 14 = 155, QA 84 − 5 = 79; 335 − 21 = **314 hours**; 240.7 − 16.8 = 223.9 to 518.1 − 29.4 = 488.7.
- **The second stands:** 81.4, 165.0, 82.6; 335 − 6 = **329 hours**; 235.9 to 509.7.
- **Both, which must not happen:** 335 − 27 = 308 hours, 219.1 to 480.3: 6 hours below the work.

### A band, each side by itself

| Grade, band | Expected answer |
|---|---|
| Medium, −10 % / +60 % | low side narrower than allowed (High's −15 %); high side wider, needs a reason |
| Medium, −15 % / +30 % | both sides allowed, both need a reason |
| Low, −20 % / +80 % | allowed, needs a reason; at −15 % it is not |
| High, −15 % / +25 % | high side below High's own floor: not allowed, unless the reason says the package is time-boxed |

## The second worked example: what the first lacks

The reviewer's, with the split over the roles and the drivers filled in, so that a fixture can hold it. An invented BRD, ZETA-4 *Records service*, five slices, twelve requirements, `hours_per_week` 40. It has a time-boxed package, one of 0 hours, a tier-4 slice, a stale slice, one priced again and not merged, one never priced and one without a PRD.

**S1, ZETA-4-01 *List export*, tier 4, current.** Baseline 12. Drivers: [ED#1] *One export job*, [WP#2] 15; [ED#2] *Old lists are converted*, [WP#4] 4, [WP#5] 2, 6 in all; total 21. The rest: 53 − 12 − 21 = 20.

| Package | Grade | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|---|
| [WP#1] Discovery and design | Medium | 4 | 3 | 2 | 9 | 7.2 | 12.6 |
| [WP#2] Export job and lists | High | 2 | 18 | 5 | 25 | 21.3 | 32.5 |
| [WP#3] Withdrawn | | | | | | | |
| [WP#4] Conversion, time-boxed | High | 1 | 7 | 0 | 8 | 8.0 | 8.0 |
| [WP#6] Help text, which the customer writes | Medium | 0 | 0 | 0 | 0 | 0.0 | 0.0 |
| [WP#5] Test, UAT and release | Medium | 2 | 3 | 6 | 11 | 8.8 | 15.4 |
| Total | | 9 | 31 | 13 | 53 | 45.3 | 68.5 |

- 25 × 0.85 = 21.25 → 21.3. [WP#4]'s band reads `−0 % / +0 %`, its range `8.0 – 8.0`, and its reason says that its hours are fixed beforehand. [WP#6] was added last, so it has the highest number and stands before the release package.
- TL 4 + 2 + 1 + 0 + 2 = 9; BE 3 + 18 + 7 + 0 + 3 = 31; QA 2 + 5 + 0 + 0 + 6 = 13; 9 + 25 + 8 + 0 + 11 = 53. Low 7.2 + 21.3 + 8.0 + 0.0 + 8.8 = 45.3. High 12.6 + 32.5 + 8.0 + 0.0 + 15.4 = 68.5. By grade: High 25 + 8 = 33; Medium 9 + 0 + 11 = 20.

**S2, ZETA-4-02 *Archive export*, tier 2, stale:** a `specification.md` was merged after it was priced. Included as it stands. Baseline 16. Drivers: [ED#1] *The same export job*, [WP#2] 12; [ED#2] *Large archives*, [WP#3] 5; total 17.

| Package | Grade | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|---|
| [WP#1] Discovery and design | Medium | 4 | 3 | 3 | 10 | 8.0 | 14.0 |
| [WP#2] Export job and archives | Medium | 3 | 24 | 6 | 33 | 26.4 | 46.2 |
| [WP#3] Test, UAT and release | Medium | 4 | 8 | 10 | 22 | 17.6 | 30.8 |
| Total | | 11 | 35 | 19 | 65 | 52.0 | 91.0 |

- TL 4 + 3 + 4 = 11; BE 3 + 24 + 8 = 35; QA 3 + 6 + 10 = 19; 10 + 33 + 22 = 65. Low 8.0 + 26.4 + 17.6 = 52.0. High 14.0 + 46.2 + 30.8 = 91.0. The rest: 65 − 16 − 17 = 32.

**S3, ZETA-4-03 *Customer portal*, tier 2.** Revision 1 is on the default branch, and its register has moved since. Revision 2, with [WP#2] at 26 hours, stands in the checkout, not merged. Included as the default branch holds it. Baseline 10. One driver: [ED#1], [WP#2] 8.

| Package, revision 1 | Grade | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|---|
| [WP#1] Discovery and design | Medium | 3 | 2 | 2 | 7 | 5.6 | 9.8 |
| [WP#2] Portal screens | Medium | 2 | 16 | 2 | 20 | 16.0 | 28.0 |
| [WP#3] Test, UAT and release | Medium | 3 | 4 | 6 | 13 | 10.4 | 18.2 |
| Total | | 8 | 22 | 10 | 40 | 32.0 | 56.0 |

- TL 3 + 2 + 3 = 8; BE 2 + 16 + 4 = 22; QA 2 + 2 + 6 = 10; 7 + 20 + 13 = 40. Low 5.6 + 16.0 + 10.4 = 32.0. High 9.8 + 28.0 + 18.2 = 56.0. The rest: 40 − 10 − 8 = 22.

**S4, ZETA-4-04 *Search*,** tier 1, has no proposal, and **S5, ZETA-4-05 *Reminders*,** no `prd.md`. Both are left out.

### Its programme

```markdown
| Slice | TL | BE | QA | Expected | Low | High | Hours by grade | Tier |
|---|---|---|---|---|---|---|---|---|
| ZETA-4-01 List export | 9 | 31 | 13 | 53 | 45.3 | 68.5 | High 33, Medium 20 | 4 |
| ZETA-4-02 Archive export | 11 | 35 | 19 | 65 | 52.0 | 91.0 | Medium 65 | 2 |
| ZETA-4-03 Customer portal | 8 | 22 | 10 | 40 | 32.0 | 56.0 | Medium 40 | 2 |
| **Total** | **28** | **88** | **42** | **158** | **129.3** | **215.5** | **High 33, Medium 125** | **2** |

| Package | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|
| [WP#1] Running the programme | 12 | 0 | 0 | 12 | 9.6 | 16.8 |
| [WP#2] Discovery and design across the slices | 5 | 3 | 0 | 8 | 6.4 | 11.2 |
| [WP#3] Joining the slices | 1 | 7 | 2 | 10 | 8.0 | 14.0 |
| [WP#4] Testing the slices together, and one release across them | 2 | 1 | 6 | 9 | 7.2 | 12.6 |
| **Total** | **20** | **11** | **8** | **39** | **31.2** | **54.6** |

| Deduction | From | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|---|
| The export job, built once | ZETA-4-02/[WP#2] | 1.1 | 8.7 | 2.2 | 12 | 9.6 | 16.8 |
| **Total** | | **1.1** | **8.7** | **2.2** | **12** | **9.6** | **16.8** |

| Programme | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|
| Slices | 28 | 88 | 42 | 158 | 129.3 | 215.5 |
| Own packages | 20 | 11 | 8 | 39 | 31.2 | 54.6 |
| Less shared work | 1.1 | 8.7 | 2.2 | 12 | 9.6 | 16.8 |
| **Total** | **46.9** | **90.3** | **47.8** | **185** | **150.9** | **253.3** |

| Slice | Baseline | Drivers | Largest driver |
|---|---|---|---|
| ZETA-4-01 | 12 | 21 | ZETA-4-01/[ED#1] 15 |
| ZETA-4-02 | 16 | 17 | ZETA-4-02/[ED#1] 12 |
| ZETA-4-03 | 10 | 8 | ZETA-4-03/[ED#1] 8 |
| **Total** | **38** | | |
```

- Slices: 9 + 11 + 8 = 28; 31 + 35 + 22 = 88; 13 + 19 + 10 = 42; 53 + 65 + 40 = 158. Low 45.3 + 52.0 + 32.0 = 129.3. High 68.5 + 91.0 + 56.0 = 215.5. Medium 20 + 65 + 40 = 125. The lowest of the tiers 4, 2 and 2 is 2. The baselines: 12 + 16 + 10 = 38.
- The own packages are Medium at most: 12 is 9.6 to 16.8, 8 is 6.4 to 11.2, 10 is 8.0 to 14.0, 9 is 7.2 to 12.6. 12 + 8 + 10 + 9 = 39; low 9.6 + 6.4 + 8.0 + 7.2 = 31.2; high 16.8 + 11.2 + 14.0 + 12.6 = 54.6. TL 12 + 5 + 1 + 2 = 20; BE 0 + 3 + 7 + 1 = 11; QA 0 + 0 + 2 + 6 = 8.
- **The deduction.** S1 has 15 hours of the job, S2 12: the smaller comes off S2's [WP#2], 33 hours, 26.4 to 46.2. TL 12 × 3 ÷ 33 = 1.09 → 1.1; BE 12 × 24 ÷ 33 = 8.73 → 8.7; QA 12 × 6 ÷ 33 = 2.18 → 2.2; together 12.0, nothing left for the largest role. Low 12 × 26.4 ÷ 33 = 9.6; High 12 × 46.2 ÷ 33 = 16.8.
- **The total.** 28 + 20 − 1.1 = 46.9; 88 + 11 − 8.7 = 90.3; 42 + 8 − 2.2 = 47.8; together 185.0 = 158 + 39 − 12. Low 129.3 + 31.2 − 9.6 = 150.9. High 215.5 + 54.6 − 16.8 = 253.3.
- **Once S3's revision 2 is merged:** [WP#2] is TL 2, BE 22, QA 2, 26 hours, 20.8 to 36.4; S3 is 46, 36.8 to 64.4; the programme 46.9, 96.3, 47.8, **191 hours**, 155.7 to 261.7. The walk of the run above names that merge, and the run prices 40.

### Its coverage

| Row | The root's row | The slice's row, and its PRD | Count |
|---|---|---|---|
| [BR#1], [BR#6] | `covered-by: ZETA-4-01` | `covered-here`; a story traces each | priced |
| [BR#2] | `covered-by: ZETA-4-01` | `deferred-to: ZETA-4-01` | deferred |
| [BR#3] | `covered-by: ZETA-4-01` | `rejected: ZETA-4-01/[CD#4]`, before the slice was priced | withdrawn or rejected; no note |
| [BR#4] | `covered-by: ZETA-4-01` | `covered-here`; the PRD reads `[BR#4], not in this PRD: <the reason>` | not yet placed |
| [BR#5] | `covered-by: ZETA-4-02` | `covered-here`, traced; ZETA-4-03 holds an orphan row for it, `covered-here` too | priced, once: the root's row names the slice |
| [BR#7] | `covered-by: ZETA-4-04` | `covered-here` | in a slice left out |
| [BR#8] | `covered-by: ZETA-4-04` | `rejected: [DEF#2]` | withdrawn or rejected |
| [BR#9] | `covered-by: ZETA-4-05` | `unallocated` | not yet placed |
| [BR#10] | `superseded-by: [BR#1]` | — | none |
| [BR#11] | `unallocated` | — | not yet placed |
| [BR#12] | `covered-by: ZETA-4-03` | `superseded-by: [BR#5]` | none |

"10 requirements, and 2 more replaced by another": 3 priced, 0 not priced, 2 withdrawn or rejected, 1 deferred, 1 in a slice left out, 3 not yet placed, 0 not readable. 3 + 0 + 2 + 1 + 1 + 3 + 0 = 10.

### A requirement withdrawn after its slice was priced

The programme above, and then one thing happens. The total stays **185 hours, 150.9 to 253.3** in every row, since no slice was priced again.

| What happened | The slice's cell | The slice's `check` | The statement | The note |
|---|---|---|---|---|
| the customer drops [BR#6], on which [DEF#7] was open | `rejected: [DEF#7]` | stale: `decisions.md` changed | 2 priced, 3 withdrawn or rejected; still 10 | under ZETA-4-01: `decisions.md` moved; [BR#6], in its words, was withdrawn since, and its hours are still in this line |
| the customer drops [BR#5], on which no defect stood | `rejected: ZETA-4-02/[CD#9]` | stale: `specification.md` added, `decisions.md` changed | 2 priced, 3 withdrawn or rejected; still 10 | under ZETA-4-02: both files, and the same of [BR#5] |
| somebody edits ZETA-4-01's ledger by hand, and nothing else | `rejected: [DEF#7]` for [BR#6] | current | as in the first row | the same of [BR#6], though no input of the slice moved |
| [BR#3], rejected before the pricing | `rejected: ZETA-4-01/[CD#4]` | current | unchanged | none: no story of the priced PRD carries it |
| the first row, but the priced PRD has no `Traces to:` line | `rejected: [DEF#7]` | stale | as in the first row | whether its hours are in the line could not be told |

## File Structure

| File (under `plugins/product-workflows/`, unless it opens with another plugin) | Task |
|---|---|
| `scripts/proposal-record.py` | 1, 5a, 9, 17 |
| `references/proposal-format.md` | 2, 3, 4a, 5b, 6, 7, 10 |
| `agents/proposal-reviewer.md` | 2, 4a, 5b, 6, 13 |
| `commands/prd-proposal.md` | 3, 4a, 4b, 5b, 6, 7, 8 |
| `commands/brd-proposal.md` | 4a, 8, 11, 12, 13, 15 |
| `commands/specify.md` (one paragraph) | 5b |
| `references/coverage-ledger-format.md` §6 (one sentence) | 10 |
| `docs/commands/prd-proposal.md`; `docs/reference/proposal-format.md`; `docs/workflow.md`, `docs/brd-workflow.md` (edges, one sentence) | 2 to 6, 14 |
| `docs/commands/brd-proposal.md`, `docs/README.md`, `README.md`, `docs/reference/references.md`, `docs/commands/specify.md` | 4a, 5b, 6, 14 |
| `workflows-core`: `references/phase-handoff.md` and its generated files | 5b, 8, 10 |
| `workflows-core`: `references/specs-repo-git.md` §2.1, one sentence | 5b |
| `workflows-core`: `references/next-phase-offer.md` and its part | 4b, 14 |
| `.claude/rules/product-workflows.md` (two map lines) | 3, 14 |

**Order.** Two worktrees:

| Worktree | Tasks, in this order |
|---|---|
| S, the script | 1 → 5a → 9: **built** |
| P, the prose | 2 → 3 (first merges `5a76554d7`) → 4a → 4b → 5b → 6 → 7 → 10 (first merges `adc4876d5`) → 11 → 12 → 13 → 14 |

**Built on 2026-12-24**, on `feat/proposal-figures` from `9a7786e01`, each approved by its review:

| Task | Commits | Reports, in `$F/fix/` |
|---|---|---|
| 1 | `97c343757`, `2b12f4adc`, `5a76554d7` | `PT-1-report.md`, `PT-1-review.md` |
| 5a | `99883b3d0` | `PT-5a-report.md`, `PT-5a-review.md` |
| 9 | `272a6f802`, `adc4876d5` | `PT-9-report.md`, `PT-9-review.md` |

`feat/proposal-texts` holds the script as of `adc4876d5`, Task 9 among it. The tasks below speak of the script as it stands at `adc4876d5`. S touches `proposal-record.py` alone and P never does, so no merge meets a conflict and no generated file is written on both sides. P waits for the demo batch. 8a needs 4b, 8b needs 11, and both the answer to A; 15 needs 12 and the answer to B; each is built then in worktree P. 16 is last.

**What goes out together: both batches, or neither**, and both plugins with them, since Tasks 4b and 5b each change a sentence of `workflows-core`. The branch holds Task 9's script, so an umbrella already records its slices' ledgers and refuses an empty `--included`, which no text says before Tasks 10 and 11. S reaches another branch through P alone: 5a without 5b makes a proposal stale by a rule no text states, and 9 without 10 to 14 does the same for an umbrella: `commands/brd-proposal.md` Phase 5 still tells a run to pass `--included ""` where it included none, which now stops with exit 2, and Task 11 Step 7 takes that sentence out. 9 to 14 reach another branch in one merge: between them the format says one thing and the command another. 13 without 12, or 12 without 13, has the reviewer block the true coverage statement.

---

# Batch 1

### Task 1: `figures`, for one slice (P10-3, 5, 19, 22, 23; P10-28)

**Built:** `97c343757`, `2b12f4adc`, `5a76554d7`.

**Files:** Modify `scripts/proposal-record.py`: the docstring, a new section `# ---- figures ----`, `stamp`, `main`, new self-test cases.

**Interfaces:**
- Takes nothing from another task. The table forms are those of the worked example; Task 2 writes them into the format.
- Gives Tasks 3, 7, 9, 11 and 12 the call and its JSON:

```
proposal-record.py figures --proposal <proposal.md> [--specs <root> --ref <ref>] [--hours-per-week <n>] [--deduct '[WP#n]=<hours>']...
```

| Field | Value |
|---|---|
| `readable` | true where hours, grades, baseline, drivers and the tier were read; `weeks` alone does not count |
| `unread` | `[{"table", "why"}]`, `table` one of `proposal`, `tier`, `baseline`, `drivers`, `hours`, `grades`, `weeks` |
| `mismatches` | `[{"table", "row", "column", "printed", "computed", "what"}]`: `row` the `[WP#n]`, the `[ED#n]`, the week, or `Total`; `column` the header of the cell at fault; `printed` what stands there; `computed` the figure the script reached, or null where no figure settles it, and then `what` says what is wrong |
| `deviations` | `[{"row", "grade", "side": "low" or "high", "band", "default", "narrower_than_allowed"}]` |
| `tier` | 1 to 4, or null |
| `roles`, `expected`, `low`, `high`, `by_grade` | sums of the rows as printed; `by_grade` in the cell's form, `High 45, Medium 75`: a grade with no package is left out, and one whose packages come to 0 hours prints `0` |
| `baseline`, `drivers`, `largest_driver` | the last `{"id", "hours"}`; `drivers` and `largest_driver` null at tier 1; of equal drivers the lowest number; null too where no driver is live |
| `deductions` | only with `--deduct`: `[{"from", "roles", "expected", "low", "high"}]`, one for each option, in their order |

Every figure is a string: one decimal at most, `.0` dropped, so nothing rounds it again. `printed` is the text as it stands, and an FTE's `computed` has two decimals. A field whose table could not be read is null.

- [x] **Step 1: Write the cases first, and see them fail.** Fixtures are built in the test from the worked examples, each slice written out in the five tables, with its frontmatter, `readiness_tier: 3 · Architected` for A. One case each:

| Case | Expected |
|---|---|
| A as written, `--hours-per-week 40` | `readable` true, `unread` and `mismatches` empty; roles TL 21, BE 69, QA 30; 120, 98.3, 169.5; `High 45, Medium 75`; 14; 31; `[ED#1]`, 22; one deviation: `[WP#3]`, high, 60, default 40, not narrower |
| A with [WP#2]'s Low 38.2 in both tables | three mismatches: `grades`, `[WP#2]`, printed 38.2, computed 38.3; and the `Total` rows of `hours` and `grades`, printed 98.3, computed 98.2 |
| B, its [WP#4] and [ED#3] withdrawn | clean; 96, 76.8, 134.4; `Medium 96`; 22 |
| S1 of the second example | clean; 9, 31, 13; 53, 45.3, 68.5; `High 33, Medium 20`; 21; `[ED#1]`, 15; two deviations, `[WP#4]` low and high, band 0, both narrower than allowed |
| S2; S3, both revisions | clean; 65, 52, 91; 40, 32, 56; 46, 36.8, 64.4 |
| S1 with [WP#6] graded Low | `High 33, Medium 20, Low 0` |
| C, tier 1, with no driver table | clean; 57, 31.5, 102.6; `drivers` null |
| C with a Low total of 31.4 in both tables | one mismatch in `hours`, one in `grades`, row `Total` |
| a role column whose total is wrong; a row whose roles do not add up; a driver whose parts do not; a driver's part on a `Withdrawn` package; drivers in one package above its Expected; a week whose roles do not add up; a week table whose total is not the hours table's; an FTE of 0.17 for 7 hours | one mismatch each, with table, row, column, both figures, or `what` where none settles it; each fixture is wrong in that one place, and the totals above it follow |
| the drivers' total row as October wrote it, `\| \| **All drivers** \| \| \| **31** \|` | `readable` false, `unread` `drivers`, the line named |
| a table missing; two tables with one header; a row with a cell too many; a cell holding `12h` | `unread`, with the line or the count |
| only the week table unreadable | `readable` true, `unread` `weeks` |
| Low and High in whole hours (`30` for 30.4) | no mismatch |
| a hyphen for the minus of a band or the dash of a range | read as written with `−` and `–` |
| an evidence cell whose text is `a`, a bar and `b`, the bar written with one backslash before it; a table inside a code fence | the cell read whole; the fenced table passed over |
| the four bands of *A band, each side by itself* | as that table says |
| `--deduct '[WP#2]=14'` on B; `'[WP#2]=6'` on C; `'[WP#2]=12'` on S2 | 1.8, 10, 2.2, 14, 11.2, 19.6; 0.6, 4.2, 1.2, 6, 3.3, 10.8; 1.1, 8.7, 2.2, 12, 9.6, 16.8 |
| `--deduct '[WP#3]=21'` on B; `'[WP#3]=6'` | 2, 14, 5, 21, 16.8, 29.4; 0.6, 4, 1.4, 6, 4.8, 8.4 |
| both in one call | exit 2: `[WP#3]` holds 21 hours, and 27 would come off it |
| `--deduct '[WP#2]=14' --deduct '[WP#3]=6'` on B | two deductions |
| `--deduct` on a withdrawn or unknown package, for 0 hours, for more than its Expected, or on a proposal whose hours or grades cannot be read | exit 2, the cause named |
| `--ref` on a commit that holds the file, with another on disk, and with none on disk; on a commit that does not hold it | the commit's figures; `readable` false, `unread` `proposal`, exit 0 |
| a file that is not there, or not UTF-8 | exit 2 |

- [x] **Step 2: Read the tables.** Load the cell split from `ledger-evidence.py` beside the script with `_load`, as `split-rows.py` does, so one rule splits a cell everywhere (`references/brd-format.md` §2.3). A table is a header line with a separator line under it, outside a code fence. Its cells are compared with bold marks and padding dropped. Headers, `R` one or more role columns:

  `Requirement, Face-value reading, Hours` · `Driver, What it is, Evidence, Packages and hours, Hours` · `Package, R, Expected, Low, High` · `Package, Confidence, Band, Range (hours), Reason` · `Week, Packages, R, Hours`

  A total row's first cell is `**Total**`. A figure is `\d+(\.\d)?`, bold or not. Every other form is `unread`, never a guess.
- [x] **Step 3: Add up, with `decimal` alone.** `quantize(…, ROUND_HALF_UP)`; no `float` and no `round()` in the section. The checks:
  1. hours: each row's roles add to Expected; Low ≤ Expected ≤ High; each column adds to the total row.
  2. grades: the packages are the hours table's; Low is Expected × (1 − band), High × (1 + band), at the precision printed; each range is the hours table's; the total range too.
  3. bands: each side that departs from the grade's default is a deviation; it is narrower than allowed below 15 / 30 for High and Medium and below 20 / 40 for Low.
  4. drivers: parts add to Hours; the total; every part on a live package; no package given more than its Expected.
  5. baseline: the total.
  6. weeks: the hours table's role columns; rows; columns; the total row equal to the hours table's; with `--hours-per-week`, each FTE, two decimals.

  A row whose parts do not add up is one mismatch in its sum's column, `computed` being the sum. A range out of order, a driver on a package that is not live, drivers above their package, a package missing from a table and weeks that give a role other hours than the hours table have no `computed`. Neither have a `Withdrawn` that stands in one table alone and a table of drivers at tier 1.
- [x] **Step 4: `--deduct`.** Each figure is `hours × the package's figure ÷ its Expected`, to one decimal; the role with the most hours in the package, the first of equals, takes `hours` less the sum of the other roles. The options that name one package together take no more than its Expected.
- [x] **Step 5: The copy it reads.** With `--specs` and `--ref`, the blob `_blob_at` returns, as `check` reads one; on a specs root that is no git work tree the file as it stands. `--ref` without `--specs` is refused.
- [x] **Step 6: `stamp` writes whole or not at all (P10-28).** It writes to a temporary file in the proposal's own directory, copies its mode, and `os.replace`s it, following a symlink to its target, as `ledger-evidence.py`'s `_write_text` does. A case in which the write fails half-way finds the proposal byte for byte as it was, and no temporary file. `case_failures_exit_2_never_a_traceback` replaces the writer by name: keep it pointing at the one `stamp` calls. `figures` on a proposal the checkout lacks takes `check`'s way in `main`, which asks for the file only where there is no `--ref`.
- [x] **Step 7: The docstring** gains the usage line, a paragraph on `figures` in the words of the table above, and "Exit 0: it ran" now covers a proposal whose figures disagree or cannot be read.
- [x] **Step 8: Run it on a scratch copy of the October proposal**, `--hours-per-week 30`. Expected, from a trial of these rules on 2026-12-24: `readable` false, one `unread` entry, `drivers`, and no mismatch. With that one row written `| **Total** | | | | **125** |`: clean; 215, 173.8, 297.5; `High 35, Medium 180`; 20; 125; `[ED#1]`, 29.
- [x] **Step 9: Mutations**, each seen to fail its case: `round()` for `quantize`; the total taken from the exact sum; the band tested on both sides together; `Withdrawn` counted as 0 hours of a live package. Then `--selftest` once, and commit: `feat(proposal-record): figures, which adds up a proposal's tables (P10-3, 5, 19, 22, 23)`.

### Task 2: The format fixes the tables, the rounding, the hours and the weeks (P10-3, 5, 14, 19, 22, 23; the rule of P10-13)

**Files:** Modify `references/proposal-format.md` §4 (a new §4.1), §6, §8, §15.3; `agents/proposal-reviewer.md` check 2, step 2 of its Process and its hard rule on totals; `docs/reference/proposal-format.md` *Reading the range*.

**Interfaces:** Takes Task 1's call and fields from this plan. Gives every later task §4.1, cited as such.

- [x] **Step 1: §4, before the table of sections.** Insert:

  > `proposal.md` opens with frontmatter: `kind: proposal`, `key`, `title`, `date`, `readiness_tier: <n> · <name>`, `engagement_model`, and `revision_of`, `none` on a first revision. `proposal-brief.md` opens with the same, `kind: proposal-brief`.

  Row 3's note gains ", its table as §4.1 fixes it"; rows 4, 6, 7 and 11 too. Row 6 also gains "; and one sentence that the hours are <the vendor>'s own estimate, made package by package, with no fixed rate per requirement", row 8, after "with its trigger event", "; one, on a slice's proposal, for each requirement not priced that a gate will price (§8), naming the requirement". Row 5 gains ", each with its share of the naive baseline in hours (§8); the shares add up to it", row 20 "each live requirement this proposal does not price, with its reason (§8), among them", and row 21 reads "every live requirement, a story standing for its criteria, → its `[WP#n]`, or section 20 where this proposal does not price it". Row 4 also gains "**and under the table, or under that statement, the bridge (§8)**": at tier 1 the section has no table, and its bridge is the baseline, the rest, which reads *its reasons are not known*, and the total. §2's "**Both artifacts open with a header block" gains ", under their frontmatter (§4),".
- [x] **Step 2: §4.1, after §4's table and the paragraph on the record.** Insert:

  > ### 4.1 The tables a script adds up
  >
  > `figures` (§15.3) reads the tables below and adds them up, so their form is fixed: the header row to the letter, and one table of each in the document. Every other table is the run's own.
  >
  > | Table | Section | Its columns |
  > |---|---|---|
  > | baseline | 3 | `Requirement`, `Face-value reading`, `Hours` |
  > | drivers | 4 | `Driver`, `What it is`, `Evidence`, `Packages and hours`, `Hours` — not at tier 1, where no driver is known |
  > | hours | 6 | `Package`, one column for each role of the profile, by its `id` in capitals, `Expected`, `Low`, `High` |
  > | grades | 7 | `Package`, `Confidence`, `Band`, `Range (hours)`, `Reason` |
  > | weeks | 11 | `Week`, `Packages`, the same role columns, `Hours` |
  >
  > - Each table ends with a total row, whose first cell is `**Total**`. In it *Confidence*, *Band* and the drivers' *Packages and hours* stay empty. No empty line stands inside a table, and one stands under it.
  > - A figure is the digits 0 to 9, six at most before the point, written `5` and never `05` (`0` and `0.5` are right), with at most one decimal, no unit, no sign and no separator for thousands. Low and High always carry the decimal: `figures` prints a whole figure without it, so a Low, a High or an end of a range it prints as `30` is written `30.0`. A role with nothing in a package reads `0`.
  > - A row opens with its id: `[WP#n] <title>` in the hours table, `[WP#n]` in the grades, `[ED#n]` in the drivers.
  > - *Packages and hours* reads `[WP#2] 18, [WP#4] 4`. A band reads `−20 % / +40 %`, a range `30.4 – 53.2`, a role's cell of a week `20 (0.67 FTE)`. A role with no hours in a week reads `0` or `0 (0.00 FTE)`, and a week is its number alone. Every space in these forms is an ordinary one, the one before `%` too.
  > - A role's column is its `id` in capitals: letters, digits, spaces and `_ . & / + -`.
  > - A cell is written by `references/brd-format.md` §2.3's encoding: a literal `|` as `\|`, a line break as `<br>`, one space on each side.
  > - **A package that is gone stays, marked**: its row reads `[WP#n] Withdrawn` in the hours table, its other cells empty, and `Withdrawn` as its *Confidence* with the cause as its *Reason*. A driver that is gone reads `[ED#n] Withdrawn` with the cause under *What it is*. Neither is in any sum. At tier 1, where there is no such table, one sentence under section 4's statement names them, each with its words, `Withdrawn, since <the cause>: [ED#1] <its words>; [ED#2] <its words>; [ED#3] <its words>, withdrawn earlier since <its cause>`, and each later revision repeats it until there is a table again. They count in the series (§3), and there a driver whose subject is back takes its own number again.
  >
  > **A total is the sum of the figures as printed.** Every figure is rounded once, halves up, to one decimal (an FTE to two), and computed with `decimal`, never with binary floating point: 45 hours at −15 % is 38.25, printed 38.3. So three Low packages of 13, 29 and 15 hours print lows of 7.2, 16.0 and 8.3, and their total is 31.5, not the 31.4 that 57 hours would give.
- [x] **Step 3: §6.** The bullet that opens "a band **narrower than the default of the grade one step above** is a **BLOCKER**" becomes:

  > - a band **narrower, on either side by itself, than the default of the grade one step above** is a **BLOCKER** — a Medium package priced tighter than any High package claims precision its own grade denies, and no reason rescues that. No grade stands above High, so its own default is its floor, on each side: narrower is a **BLOCKER** there too, unless the reason says that the package is time-boxed, its hours fixed beforehand.

  The paragraph that opens "**Low and High are rendered to one decimal place of an hour**" becomes:

  > **Low and High are rendered to one decimal place of an hour.** `figures` (§15.3) compares the band a package prints with its grade's default, side by side as printed, and its Low and High with that band, worked out from the Expected figure as printed and rounded to the precision they are printed in. So a proposal written before this precision rule, an anchor revision among them, may carry whole hours: on a 38 h package a −20 % edge of 30.4 h printed as 30 h agrees with its band.

  After the sentence "**Confidence is stated per package with a reason, …**" add: "No document gives one grade to a whole slice or a whole proposal: `figures` prints the hours behind each grade."
- [x] **Step 4: §8, the hours.** After "without it the driver table has no subject." add: "A live requirement this proposal does not price has no row there, never one of 0 hours: section 20 names it with the reason, and section 8 the gate that will price it, where one will." The sentence "**Hours per package and role** are derived from the requirement count and kind inside the package, the drivers touching it, and the profile's productivity basis and hours-per-developer-day." becomes:

  Two paragraphs follow from the ruling of 2026-12-24 on requirements not priced (`$F/fix/PT-texts2-review.md`, round 2, section 4), the first under that one, the second under the operator's correction:

  > **Two grounds alone leave a live requirement unpriced.** Something not yet decided, or not yet described, settles whether or how it is built — an open question, a missing description, the interface of a third party; **or the work is not the vendor's**, since by the PRD's own words or a decision on record the customer or a third party does it. Section 20 names that thing, or who does the work and where that is recorded; section 13 names the work too where a package waits for it. That a requirement is small, unclear in size or new to the team is no ground: it has a package of its own, graded Low, or a place in another, which is then graded Low as a whole.
  >
  > **The operator may have a requirement left out on the first ground priced all the same**, at the same question. Its hours are a figure the vendor set, so a line of the bridge carries them whole: `Set by <the vendor>: [WP#n] +<hours> for <the requirement's id and words> — <the reason>`. It has no row in the baseline. It leaves section 20, section 21 maps it to that `[WP#n]`, the package is graded Low, and the package's gate names what is still open. The line is carried while that is open. **Once it is settled the run prices the requirement itself and the line goes**, never one on top of the other, and the changelog names what was settled as the cause. Taken back, or settled as the work of somebody else, the requirement stands in section 20 again, without the line; withdrawn, it takes its line with it; superseded while still open, it hands its line to the one in its place. In a package of its own a correction of the package changes that line, and no second one stands beside it.

  > **A package's Expected hours are three parts**: its requirements at face value, which is its share of the naive baseline; what each driver adds to it, which the driver table says; and the rest, said in words. The rest is discovery and design, and what of test, UAT and release no baseline line and no driver accounts for; in any other package it is nothing, or says what it is, and at tier 1, where no driver is known, it reads *its reasons are not known*. The hours are the run's own estimate on the profile's productivity basis: no rate per requirement stands behind them. **Section 4 prints the bridge under the drivers**: the baseline, the drivers' total, the rest with what it is, and the Expected total. The three add up to it.
  >
  > **The operator may correct a package's hours where they are shown, once in a run and before either document is written** (`commands/prd-proposal.md` Phase 6). A corrected figure is not the run's own, so the bridge names it on a line of its own, added to the three: `Set by <the vendor>: [WP#n] <+ or − hours> — <the reason>`, the role named after the hours, `+6 (<the role's title>)`, where they were put on one. The package's Low and High follow from its band. **What carries forward is the difference that line states**: a re-run, under `--redo` too, adds it to the run's own hours of the package, whether those moved or not, until the operator takes it back. It goes with a package that is withdrawn. One that stands only in a copy that is not the anchor is never added unasked: the run puts it to the operator.

  The QA sentence that follows stays, as a paragraph of its own.
- [x] **Step 5: §8, the weeks (P10-14).** Before the paragraph that opens "**A package graded Low carries a declared re-estimate gate naming its trigger event**" insert:

  > **The weeks follow from the hours.** In one week a role gives `count` × `share` × `calendar.hours_per_week` hours, `count` and `share` being 1 where the profile names none, save that a role marked `part_time` states its `share`. A package lasts as long as its slowest role: that role's hours in it ÷ what the role gives in a week. No week asks more of a role than it gives. The people in a week are, for each role with hours in it, those hours ÷ (`share` × `calendar.hours_per_week`), rounded up; **peak concurrency** is the largest such sum of any week. An FTE in the week table is the role's hours that week ÷ `calendar.hours_per_week`. A figure over several weeks is an average, and is called one.

  Trace: slice A, `tl` and `qa` at a `share` of 0.5, `be` with a `count` of 2. Week 2: TL 4 ÷ 20, BE 34 ÷ 40, QA 7 ÷ 20, one person each, three in all, and three is the peak. [WP#2] lasts 34 ÷ 80 = 0.43 of a week. October's week 1 asks 20 hours of a lead who works part-time: with a `share` of 0.5 of 30 hours it gives 15, so that package moves.
- [x] **Step 6: §15.3.** "**One bundled script computes, writes and compares the record, and nothing else does**" becomes "**One bundled script computes, writes and compares the record and adds up the tables, and nothing else does**". Its table gains a row: `figures --proposal <proposal.md> [--specs <SPECS_PATH> --ref <ref>] [--hours-per-week <n>] [--deduct '[WP#n]=<hours>']` | reads §4.1's tables, of the file or of the copy the ref's commit holds, and prints what they add up to: `readable`, each table it could not read under `unread`, each figure that disagrees under `mismatches`, each band off its default under `deviations`, the totals, the hours by role and by grade, the baseline, the drivers' total, the largest driver and the tier; `--deduct` prints what those hours of a package are by role, Low and High | `/prd-proposal` Phases 4 and 9. "**Exit 0 whenever it ran**: a stale or recordless proposal is a result" gains ", and so is one whose figures disagree".
- [x] **Step 7: Check 2 of the reviewer.** The two paragraphs above its list and the list become:

  > **Check 2 is the reason this agent exists.** The run adds up §4.1's tables with a script before you see them. The script reads nothing else: every figure in a sentence, in another table or in the brief is yours, and so is whether a figure is the right one. Re-add what you read; a figure that only *looks* consistent has not been checked. A second table of the same figures under another header, in a quotation or in a list is read by no script: two that differ are a **BLOCKER**.
  >
  > - The hours table, sampled: two rows and two columns of your choice add up as printed, and so do the totals of Expected, Low and High. There are no role cells for Low and High: add the package figures and compare them with the total. One that does not add up means the script was not run after the last edit: a **BLOCKER**, saying so.
  > - Every band off its grade's default has its reason in section 7 (§6): a missing one is a **RECOMMENDATION**. A band narrower on either side than §6 allows is a **BLOCKER**; the reason of a High one says that the package is time-boxed.
  > - **The bridge** (§8): baseline, drivers, the rest and any line the operator set add up to the Expected total, the rest says what it is, and a middle package whose hours exceed its share of the baseline and its drivers says why.
  > - **The weeks** (§8): no week asks more of a role than the profile gives, each package's weeks follow from its slowest role, and peak concurrency is the largest number of people in any one week. A figure called an average is the hours ÷ the weeks ÷ `calendar.hours_per_week`; test it to the rounding shown, and test as an average only what the text calls one.
  > - Every figure in prose is the table's: section 10's hours, section 18's levers with their ranges, a share given in per cent, a sum in developer-days.
  > - **Any section arguing in another unit** — section 22 in developer-days against an hours row — is multiplied out against the row it feeds.

  The umbrella bullet and "A mismatch in any of the above is a **BLOCKER** unless …" stay below it; Task 13 rewrites the first. "Add the columns. Add the rows. Multiply the units back." at the head of the file stays. The hard rule "NEVER re-add a total from the numbers the document asserts about itself" stays.
- [x] **Step 8: The page**, *Reading the range*: "Both are rendered to one decimal place of an hour, and the reviewer's comparison with the default band allows a point, or the rounding a figure carries where that is more." becomes "Both are rendered to one decimal place of an hour, and agree with the band at that precision." The last sentence of that paragraph becomes two: "A band that departs from its grade's default, in either direction, carries a reason. One narrower than the grade above allows, on either side by itself, is a defect the reviewer blocks, and so is a High band narrower than its own default, unless the package is time-boxed." Then: "**A script adds up the tables** before the review and again after the last edit, and the run hands nothing off while a figure disagrees. Each total is the sum of the figures as printed."
- [x] **Step 9: Checks, then commit**: `docs(proposal-format): the tables a script adds up, how hours and weeks are reached, a band by its sides (P10-14, 19, 22, 23)`.

### Task 3: `/prd-proposal` adds up its tables, and shows the hours once (question 32; P10-13, 14, 27, 29)

**Files:** Modify `commands/prd-proposal.md` Phases 2, 5, 6, 7, 9, 10 and the Final report; `docs/commands/prd-proposal.md`; `.claude/rules/product-workflows.md`, the `/prd-proposal` line of the map.

**Interfaces:** Takes `figures` (Task 1) and §4.1, §6, §8 (Task 2). Gives Task 4a the place where a correction stands, and Task 13 the text of the pre-lint and the last run.

- [x] **Step 1: Phase 2, the profile.** In the example the first role becomes `- { id: tl, title: "Tech Lead / Architect", count: 1, share: 0.5, part_time: true }`. Under *How the profile is obtained*, after the bullet on `--profile`, add:

  > **A part-time role states its `share`**, the part of a full week it works, a number above 0 and up to 1: the weeks cannot be worked out without it (§8). Where a profile on disk marks a role `part_time` and gives none, ask for it in plain text first, write it, and show the profile back with it; that corrects the profile, with what the paragraph below says of a correction. **An `id` heads a column of the tables**, so it holds only the characters §4.1 allows there; ask for another where it does not.
- [x] **Step 2: Phase 2, the record's file (P10-29).** "`rec=$(command mktemp -t proposal-record-XXXXXX) && python3 …`" becomes `rec="<the landed copies' directory>/.proposal-record" && python3 …`, the rest of the line unchanged, and the sentence "It prints the record file's path — a temp file, never inside a repository." becomes "It prints the record file's path, inside the landed copies' directory (Phase 0 step 6), which goes with that directory. On a specs tree that is no git repository, where no such directory was made, the line opens `rec=$(command mktemp -t proposal-record-XXXXXX)` instead, and Phase 10 removes the file." `proposal-format.md` §15.4: "`record` writes the block to a temp file (`command mktemp`, never inside a repository)" becomes "`record` writes the block to a temporary file, never inside a repository".

  The stop's sentence, since `figures` takes it too: "a proposal that cannot record what it priced can never be told current or stale" becomes "a proposal whose inputs cannot be recorded, or whose figures cannot be added up, is not handed off".
- [x] **Step 3: Phase 5.** After "It renders as §4's section 3." add "Both this phase's tables take §4.1's form, and the bridge under the drivers takes §8's."
- [x] **Step 4: Phase 6.** Step 1's first sentence, "**Hours per package and role** (§8) — derived from the requirement count and kind …", becomes "**Hours per package and role** (§8): the three parts, and the bridge they make." Its second, "The output is §4's section 6: a **`[WP#n]` × role grid …**", becomes "The output is §4's section 6 in §4.1's form, rendered even where a role contributes zero to a package." Step 3 gains "Each Low and High is its Expected by its band, halves up to one decimal (§4.1); Phase 9's `figures` prints the right figure for any that is off, and that one is copied, §4.1's decimal added." Step 4: "§6 owns the two severities, the precision the Low and High figures are rendered at, and the tolerance the reviewer applies to them" becomes "§6 owns the two severities and the precision the Low and High figures are rendered at". After step 6 add:

  > 7. **Show the hours once, before either document is written** (§8), in this order.
  >
  >    **First, the corrections of an earlier version**, under `--redo` too. On a revision, the difference the anchor states is added to the run's own hours again (§8), which for a package nothing moved are the anchor's less that difference. **Where Phase 0 found a copy that is not the anchor**, on *Neither* and on *None* every copy, each correction that copy states and the anchor does not is in no version the customer holds now. Match it to a package by what that package holds, its requirements and its drivers, never by its id or its title alone, since both may be new. It is never applied unasked. Ask once for each package, giving its title then and now, and each difference with its reason and the date of its copy:
  >    `choices: ["Add it to these hours", "Leave it out"]`
  >    Where two copies state different ones for it:
  >    `choices: ["Add <the difference> of <date>", "Add <the difference> of <the other date>", "Leave both out"]`
  >    Where no package fits, or more than one:
  >    `choices: ["Add it (you'll be prompted for the package)", "Leave it out"]`
  >    Added, it takes the place of any other correction of that package, never of a line that prices a requirement. Where the sum falls below what the drivers put into the package, or below 0, its hours are asked for anew **before `figures` is run**, the drivers staying as they are. A line that prices a requirement is matched by the requirement's id, or by the id of the one that has superseded it, which the question's own text then says; added from another copy, it takes the place of any other line for that requirement and stands where it stood there, in a package of its own or in the one that holds the same work. Where what was open is settled, the run's own hours stand in its place, and the question's own text gives both figures.
  >
  >    **Then add the hours up.** Write the baseline, the drivers, the hours and the grades in §4.1's form, under a frontmatter that holds `readiness_tier`, to `<the landed copies' directory>/.hours.md` — on a specs tree that is no git repository to a `command mktemp` file, removed when the hours are used — run Phase 9 step 1's `figures` on it, and put right what it names by that step's rule, `weeks` under `unread` left aside; after a correction, again.
  >
  >    **Then ask.** Print the hours table, each package's grade with its reason, and the bridge, as they will stand in the document, and each live requirement these hours leave out, with its reason (§8):
  >    `choices: ["Use these hours (Recommended)", "Correct a package (you'll be prompted for the package, its hours and the reason)", "Price a requirement left out (you'll be prompted for the requirement, its hours, its package and the reason)"]`
  >    The third stands only where these hours leave one out for something still open. It carries a `description` that names each such requirement and what is open, and says that the hours are the person's own, graded Low, and printed to the customer as set by <the vendor>. Where these hours hold a requirement priced so, *Correct a package* carries one that says that it is changed or taken back there, by its id.
  >    *Use these hours* carries a `description` naming each package with its Expected hours, and the total with its Low and High, and each requirement left out, so that they are in the dialog whether or not they were printed (`workflows-core:epic-picker` *The cap*). The question's own text names each package that carries a correction, and each requirement priced so, with the run's own hours, the difference and its reason, so that it can be kept, changed or taken back, which needs no reason. A typed answer is one of these, or the question is put again.
  >
  >    **A correction** names a live `[WP#n]`, its Expected hours as §4.1 writes a figure, and why, in plain text. Before it asks, the run says that the document prints the reason, in those words, to the customer. Without a reason, or with one that names a sum of money or anything §11 keeps out, it is asked for again, and so are hours below what the drivers put into that package, those drivers named. The hours split over the roles in the proportion the package has now, the role with the most taking what the rounding leaves, unless the operator says which role takes them, which is asked where the package has no hours now; a difference the line puts on one role (§8) is carried and taken back on that role. Low and High follow from the package's band. The bridge holds one line for each corrected package, its hours counted from what the package has without the correction, and none once they are that again, and one for each requirement priced so. Show the rows that changed, and the bridge's line as the customer will read it, and ask again, until the hours are used.
  >
  >    **Price a requirement left out** names one of those the hours leave out for something still open, its hours as §4.1 writes a figure and above 0, why, and where it goes: a package of its own, or a live `[WP#n]`. Before it asks, the run says that a package it joins is graded Low as a whole, its range widening with it, and that one of its own leaves the others as they are. The reason is held to what a correction's is. A package of its own takes the next `[WP#n]`, stands before the release package, and its roles are asked for; in another the hours split as a correction's do. Its gate names what is still open, beside what it names already, and step 5's question is asked of it. §8 says what follows in the bridge and in sections 20 and 21. Then show the rows that changed and the bridge's line, and ask again. Such a requirement's hours are changed, or it is taken back, under *Correct a package*, by its id. In a package of its own a correction of the package is such a change: the line takes the new figure and its reason, and there is no second one.
  Phase 4 runs before this step, so it says what a carried line keeps: the packages come from the live requirements "less each that §8's two grounds leave unpriced, save one still open that a line of the anchor's bridge prices, under its own id or that of the one it has superseded, whose package stands".
- [x] **Step 5: Phase 9 step 1**, after the paragraph on the `priced-against` record:

  > **The tables are added up here too** (§4.1):
  >
  > ```bash
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/proposal-record.py" figures --proposal "<the resolved folder's absolute path>/proposal.md" --hours-per-week "<the profile's calendar.hours_per_week>"
  > ```
  >
  > An entry of `unread` is a table that is not in §4.1's form: write it so. An entry of `mismatches` is put right in the total, never in a cell it adds up; a Low, a High, a range or an FTE that is not what its own hours give takes the `computed` figure. Put right the entries that name a row first and run it again; a `Total` entry is put right once no entry names a row of its table. **An entry whose `computed` is null gives no figure to copy**, and its `what` says which two things disagree. The weeks follow from the hours (§8): where they give a role other hours than the hours table, the weeks' cells are put right, with their FTEs and sums, never the hours table. A driver on a package that is withdrawn or not there moves to the package that holds its work, or is withdrawn. Drivers that put more into a package than it holds are estimated again, or the package is, save one whose hours the operator set. Where the roles of such a package do not add up to its Expected, the role with the most hours takes the difference and the Expected stays. A package, or a `Withdrawn`, that stands in one table alone goes into the other. At tier 1 the table of drivers is taken out, and §4.1's sentence names each of the anchor's. An entry of `deviations` needs its reason in section 7, and one that is `narrower_than_allowed` is graded lower or widened, save a High package whose reason says that it is time-boxed. A figure put right is put right wherever either artifact repeats it, the bridge (§8) among them. Run it again until `unread` and `mismatches` are empty. This is no advisory finding: **the run does not go on to the review, nor hand off, while either holds an entry.** The call failing — any non-zero exit — stops the run with `PRD_PROPOSAL_RECORD_FAILED` (Phase 2).

  And in the paragraph that opens "**After the last inline edit to `proposal.md` — a triage fix, or an edit a later prompt asked for —", after "`{"written": true}` there is reported beside the edit that caused it.": "**Before that stamp run step 1's `figures` once more, by the same rule**: a figure an edit left wrong is put right and named in the final report, and Phase 10 is not reached while one disagrees."
- [x] **Step 6: Phase 7**, the bullet "**Section 11's indicative schedule carries peak concurrency, never a sum of FTEs** (§4)." gains "Its weeks follow from the hours (§8)." Phase 10's first paragraph takes, for "step 6 made none.", "step 6 made none: there, remove the record file Phase 2 made, `command rm -f -- "<the path it printed>"`."
- [x] **Step 7: The Final report**: after "which QA sizing basis was used (authored test-case count, or a stated ratio)" add "; every package whose hours the operator set, in this run or an earlier one, from what to what and why, or that the hours were used as shown; that `figures` found nothing in disagreement on its last run, and each figure it had put right before". Capture-at-block's list is unchanged: `figures` failing on a file the run wrote is the case it names already.
- [x] **Step 8: The page.** *How it runs* gains two sentences: "Before it writes either document, the run shows you the hours by package and role once, and asks whether to use them or to correct a package; a correction needs a reason, which the document prints. For each package graded Low it also asks whether to promise that no implementation hours are spent before its re-estimate (P10-27)." without the finding's id. *Gates*, the pre-lint bullet: after "Advisory, never blocking." add "Its one binding part is the script that adds up the tables: it runs again after the last edit, and the run hands nothing off while a figure disagrees." The map line: after "hours by [WP#n] and role" add "→ (the hours shown once: use or correct)", and "[pre-lint, minus its auto-link collision check]" gains ", with proposal-record.py figures, run again after the last edit". The page also says, of `python3`, that the script adds up the tables, of the profile, that a part-time role states its share, and, in its first example, that the hours are shown.
- [x] **Step 9: Trace, by the letter, against the shipped text.**

  | State | Must happen |
  |---|---|
  | Slice A as in the worked example | hours shown once; *Use these hours*; `figures` clean; review; no second question on the hours |
  | the operator sets [WP#3] to 36, "the customer wants two languages" | [WP#3] TL 2.4, BE 25.2, QA 8.4, 36, 28.8 to 57.6; total 126, 103.1 to 179.1; the bridge 14 + 31 + 75 + 6 = 126, the last line with vendor and reason |
  | "make it cheaper" typed at the question | asked again; nothing changed |
  | a review finding leads to [WP#1] TL 12 for 10, Expected left at 20 | the last `figures` names `[WP#1]`, Expected, printed 20, computed 22; the TL column's total, printed 21, computed 23; and `weeks`, `Total`, `TL`, printed 21, `computed` null. The row first, then what each further run names, a table's rows before its totals: the range, the weeks, which follow, the package's Low and High, and the totals, which come to 122 hours, 99.9 to 172.3; then every sentence that repeats one; then the handoff |
  | a run on a tree that is no git repository | the record in a temporary file, removed at Phase 10; `figures` without `--ref` |
  | `python3` killed in the last `figures` | `PRD_PROPOSAL_RECORD_FAILED`, no handoff |
  | an offer of 98 hours, 74.9 to 142.8, that leaves [US#4] out because its page size is open; the third answer, 12 hours | a package of its own, Low: 110, 81.5 to 164.4; or a place in [WP#2], all of it Low then: 110, 72.5 to 178.8. Out of section 20, in section 21, no row in the baseline, one line in the bridge |
  | a later run, the page size decided | `check` names `decisions.md`; the run prices [US#4] itself and the line goes: at 12 hours, Medium, 110, 84.5 to 159.6. Left standing it makes 122, on which `figures` is clean: check 10 blocks |
  | a later run, the page size still open | 110 again: [WP#6] stands and its line with it. Withdrawn in Phase 4 it would leave 98, on which `figures` is clean |
  | the person makes [WP#6]'s 12 into 16, then the page size is decided at the run's own 10 | 114, one line of 16; then 108. A second line of +4 would outlive the first, 112, clean too |
  | [US#5], which the customer's staff write by a decision on record | section 20 names them and the decision, no third answer for it; a programme over it counts it as *not priced*, with that reason |

  28.8 = 36 × 0.8; 57.6 = 36 × 1.6; TL 36 × 2 ÷ 30 = 2.4, BE 25.2, QA 8.4. 126 = 120 + 6; 103.1 = 98.3 − 24.0 + 28.8; 179.1 = 169.5 − 48.0 + 57.6.
- [x] **Step 10: Checks, then commit**: `feat(prd-proposal): the hours are shown once and may be corrected, and a script adds up the tables (P10-13, 14, 27, 29)`.

### Task 4a: What a new revision starts from (question 33; P10-10, 11, 12)

**Files:** Modify `commands/prd-proposal.md`: the opening's own-folder read, Phase 0's last note, the head of Phase 4, Phase 5, Phase 6 step 6, Phase 7's archive paragraph, Phase 8's, Phase 9's `Anchor revision` line, the Final report; `commands/brd-proposal.md`: Phase 0 step 5, Phase 6 step 9, Phase 10's `Anchor revision` line, the Final report; `references/proposal-format.md` its opening paragraphs, §2, §3, §7, §8, §12; `agents/proposal-reviewer.md` *Inputs* and check 3; both commands' pages; `docs/reference/proposal-format.md`.

**Interfaces:** Takes `Withdrawn` (§4.1, Task 2). Gives Tasks 7, 12, 13 and 15 the terms *the anchor* and *settle what this run revises*, and the two forms of `Anchor revision:`.

- [x] **Step 1: See today's defects** in a scratch repository: a merged `proposal.md`, then a hand edit on disk. `proposal-record.py check --ref main` prints `"working_copy": "current"` for the edited file, so nothing but `same` tells an unchanged copy from another; with no copy on the branch it prints no `working_copy` at all.
- [x] **Step 2: Phase 0's last note.** The paragraph that opens "**Note whether this run is a revision**, last:" keeps its last sentence, on a brief, which opens "**A `proposal-brief.md` where neither holds a `proposal.md` makes no revision**", since the default branch may hold a proposal this checkout lacks; the rest becomes:

  > **Settle what this run revises**, last. The file on disk may be what the customer has, an abandoned draft or a hand edit, and only the first is owed a changelog (§12). On a specs tree that is no git repository a `proposal.md` in the folder is the anchor. On a git tree run:
  >
  > ```bash
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/proposal-record.py" check --specs "$SPECS_PATH" --proposal "<the resolved folder's absolute path>/proposal.md" --ref "<the commit step 6's land printed>"
  > ```
  >
  > - `working_copy` reads `same`, or it reads anything and the folder holds no `proposal.md`: the default branch's copy is the anchor, and nothing is asked.
  > - `working_copy` reads anything else, the folder holding one: that branch holds one version and this checkout another. Ask which the customer has:
  >   `choices: ["The one on the default branch", "The one in this checkout", "Neither — none of them was sent"]`
  > - the result carries no `working_copy`, so the default branch holds none, and the folder holds one. Ask the same:
  >   `choices: ["The one in this checkout", "None — it was never sent"]`
  > - neither holds one: a first revision, and nothing is asked.
  >
  > The question's own text gives, for each copy, its `date` and the expected hours it states, the default branch's read as Phase 4 reads it, so that they can be told apart, and says that this run overwrites the file in the checkout, which is archived only where the answer names it. It says, too, that a version counts as sent where a programme's proposal that was sent rolled it up. The copy the answer names is **the anchor**: Phase 4 reads it before any id is given, Phase 7 archives it (§2), and §4's section 23 renders (§12). On *Neither* and on *None* there is no anchor: this run writes a first revision, archives no `proposal.md` and overwrites the file. A typed answer is one of these, or the question is put again. A correction that stands only in a copy that is not the anchor is not lost with it: Phase 6 step 7 puts it to the person. `--redo` changes none of this: it frees the figures (§8). Any non-zero exit stops the run with `PRD_PROPOSAL_RECORD_FAILED` (Phase 2).
- [x] **Step 3: The head of Phase 4**, before "Execute … §7. Mint `[WP#n]` contiguously":

  > **Open the anchor first**, where Phase 0 settled one: from the folder, or, where it is the default branch's and the file on disk is another, or gone, with `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" show "<the commit Phase 0 step 6's land printed>:./<path>/proposal.md" 2>/dev/null`, `<path>` the folder's path relative to `$SPECS_PATH`. **Keep its ids** (§3): a package or a driver that is still there keeps its own, a new one takes the next number after the highest the anchor holds, one marked `Withdrawn`, or named so in section 4's sentence at tier 1, counted, and one that is gone stays in its tables as `Withdrawn` with the cause (§4.1).
  >
  > **Then see what moved since it was priced.** Phase 0's `check` lists each input under `changed`, `added` or `removed`, for the copy the default branch holds; where the anchor is the file on disk and not that copy, run it again with `--working-copy`, and on a specs tree that is no git repository with neither `--ref` nor that option. A profile this run corrected (Phase 2) is a change too. For a changed input, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" cat-file blob "<id>" 2>/dev/null` prints it as it was priced, `<id>` standing beside its path in the anchor's record: set it beside the landed copy. A figure moves only where one of these changes feeds it, and that change is its cause in the changelog (§8, §12). Where the anchor carries no record, or git no longer holds the blob, say so and judge by the landed copies alone.

  "Mint `[WP#n]` contiguously from the resolved folder's requirement set (§3)" becomes "Give each package its `[WP#n]` (§3) from the resolved folder's requirement set"; Phase 5's "Then mint `[ED#n]` contiguously." becomes "Then give each driver its `[ED#n]` (§3), an anchor's own ids kept as Phase 4 says.".
- [x] **Step 4: Phase 6 step 6** becomes:

  > 6. **Apply §8's stability rule** on a revision: a figure nothing feeds a change into is the anchor's, and §12's changelog names the cause of each that moved, one the operator corrects in step 7, or takes a correction back from, having that as its cause. **`--redo` frees every figure the run works out and nothing else**: the ids, the archive, the changelog and what the operator set (step 7) stand, and each figure that moved for no other cause is listed as `worked out again by <the vendor>, which held the earlier figure to be wrong`. Say in the report that it was given.

  The Final report's "and whether `--redo` discarded the anchor" becomes ", which copy was the anchor and whether the operator named it, and whether `--redo` was given".
- [x] **Step 5: Phase 7.** After "are all §2's, and Phase 10 hands off the paths it produced." add: "Where the anchor is the default branch's copy and the file on disk is another, or gone, the archive is that copy's bytes, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" show "<the commit Phase 0 step 6's land printed>:./<path>/proposal.md" 2>/dev/null > "<the resolved folder's absolute path>/revisions/<the name §2 gives>"`, `revisions/` made first where it is missing, and the file on disk is overwritten and archived nowhere. Where that `show` fails, remove the file it opened and stop with `PRD_PROPOSAL_RECORD_FAILED`. Where there is no anchor, nothing is archived." Phase 8's paragraph on the prior brief gains "**It comes from where the anchor came from** (Phase 0)": where that is the default branch's copy, the brief that branch holds, written by Phase 7's command, and none where an `ls-tree` finds none there; where an answer left no anchor, the brief on disk was never sent either, and is overwritten and archived nowhere. A brief left standing "describes an earlier proposal", here and in the Final report, since it may be a draft's. Phase 10's "an own-folder one off the working tree and stops nothing" loses "off the working tree".
- [x] **Step 6: The reviewer.** Phase 9's line: `Anchor revision: [absolute path to the archived prior revision, with ' — --redo' after it where that flag was given, or 'none — first revision']`. In the agent's *Inputs* block the same two forms. Check 3 becomes:

  > No figure in §4 sections 6, 7, 8 or 11 has moved from the anchor revision without a cause named in §4 section 23's changelog (§8's stability rule, §12's classification), and no `[WP#n]` or `[ED#n]` of the anchor is missing or names something else: one that is gone is marked `Withdrawn` (§4.1), or, a driver at tier 1, named as withdrawn in section 4's sentence. Diff every package's Expected hours and grade against the anchor; a moved figure with no changelog row, or an id lost or given to something else, is a **BLOCKER**. Where the line reads `--redo`, *worked out again by <the vendor>, which held the earlier figure to be wrong* is cause enough. On a first revision this check is `N/A`, said as such.

  The output block's `<... or "N/A — no anchor revision">` stays. A driver marked `Withdrawn` cites nothing: check 1 opens "Every `[ED#n]` row in §4 section 4, save one marked `Withdrawn` (§4.1), cites", §8's "**A driver citing nothing from that set does not render at all**" gains the same exception, and Phase 5's rule on a citation that does not resolve gains "— one of the anchor's stays as `Withdrawn` with the cause (Phase 4)".
- [x] **Step 7: The format.** §3: "Ids are contiguous, assigned once, and never renumbered within a revision chain." gains "One whose subject is gone is marked `Withdrawn` in place (§4.1) and still counts in the series." §7: "a discovery-and-design package first, and a test/UAT/release package last" gains "— first and last in the order the document prints them, not by number". §8's last sentence, "`--redo` discards the anchor deliberately, for when the prior estimate is known to be wrong.", becomes "`--redo` lifts this rule for one run, for when the prior estimate is known to be wrong: every figure may move, the ids stay, and the changelog lists each that did." §12's "generated by diffing against the anchor" gains ", under `--redo` too". §2 gains "**The predecessor is the copy the customer has.** `/prd-proposal` asks which that is where the file on disk is not the default branch's (`commands/prd-proposal.md` Phase 0), and a draft nobody was sent is overwritten, never archived; `/brd-proposal` takes the file in its checkout.", whose last clause Task 15 takes out on a yes. The opening, §1, §15.3's row of `check` and §15.5 name the reads of the record in Phases 0 and 4. The opening's "read in Phase 6 and archived only in the `proposal.md`-authoring phase that follows it" becomes "read in Phase 4 by `/prd-proposal` and in Phase 6 by `/brd-proposal`, and archived only in the `proposal.md`-authoring phase". The command's own opening, "(Phase 0's revision note, Phase 6 step 6)", becomes "(Phases 0, 4 and 6)".
- [x] **Step 8: `/brd-proposal` says the same of `--redo`.** Phase 0 step 5: "Phase 6 treats it as the anchor (§8) unless `--redo` was given," loses its "unless" clause. Phase 6 step 9: "**`--redo` discards the anchor** — say so in the report when it was given, because …" to the end of the step becomes Step 4's bold sentence and what follows it, "every figure" reading "every figure this phase works out": a slice's line is read. Phase 10's `Anchor revision:` takes Step 6's two forms. The Final report: "and whether `--redo` discarded the anchor" becomes "and whether `--redo` was given". It still takes the file on disk as its anchor and still gives its ids before it opens it: Task 12 and question B.
- [x] **Step 9: The pages.** `docs/commands/prd-proposal.md`: `--redo` reads "work every figure out again, for when the previous estimate is known to be wrong. The prior revision is still archived, and the changelog lists every figure that moved"; *The archived prior revision* gains "Where the file in your checkout is not the one on the default branch, the run first asks which version the customer has: that one is archived and what the changelog is written against, and a draft nobody was sent is simply overwritten." `docs/commands/brd-proposal.md`: `--redo` the same, of "every umbrella figure". `docs/reference/proposal-format.md`: "`--redo` discards the anchor deliberately, for when the previous estimate is known to be wrong." as the format says it, and then: "A package or a driver that is gone keeps its row, marked `Withdrawn` with the reason, and its number is never used again."
- [x] **Step 10: Trace.**

  | State | Must happen |
  |---|---|
  | revision 1 merged and on disk, the PRD gained a story | nothing asked; [WP#1] to [WP#4] kept; a new package is [WP#5], printed before *Test, UAT and release*; the changelog names `prd.md` |
  | the same, one Epic dropped | its package `Withdrawn` with the cause; the grid adds up; check 3 passes |
  | revision 1 merged; run 2 wrote a draft and was cancelled | *The one on the default branch*: revision 1 archived, the draft in no archive |
  | revision 1 sent from its open branch, never merged | *The one in this checkout* |
  | a first run stopped at a `BLOCK`; run 2 | *None*: no `revision_of:`, no section 23, no correction |
  | 80 hours changed to 120 by hand in the merged file's working copy; *default branch* | 80 is the anchor; 120 is in nothing unless this run reaches it |
  | the checkout lacks `proposal.md`, the default branch holds one | that one is the anchor; nothing asked; its bytes are the archive |
  | `--redo` with an anchor, in either command | every moved figure in the changelog; check 3 runs |
- [x] **Step 11: Counts**, over the scope: `discards the anchor` 4 to 0; `discarded by --redo` 3 to 0; "`--redo` discarded the anchor" 3 to 0. Checks, then commit: `fix(proposals): a revision starts from what the customer has, keeps its ids, and --redo frees the figures alone (P10-10, 11, 12)`.

### Task 4b: What the run offers next (P10-12's offer, P10-26, P10-8's line)

**Files:** Modify `commands/prd-proposal.md` Phase 11; `docs/commands/prd-proposal.md` *What it offers next*; `docs/workflow.md`, `docs/brd-workflow.md`; `workflows-core`'s `references/next-phase-offer.md`, one lane, and its part.

**Interfaces:** Takes nothing from 4a but its place in the order. Gives Tasks 5b and 8 the table of `<RAISE>` and the line on the profile.

- [x] **Step 1: Phase 11, the arrays.** "**Three literal arrays, one per tier branch.**" becomes "**Two literal arrays.**" The first array's last option becomes `"Re-run it once the inputs move — /product-workflows:prd-proposal <KEY>"`, and so does the option added where fewer than two are left. The second and third arrays become one:

  ```
  choices: ["Stop here — the proposal is written and, if you handed it off, committed", "Roll it into the programme umbrella — /product-workflows:brd-proposal <BRD-KEY> <merge-clause>", "Raise the tier first — <RAISE>, then re-run this command to narrow the range", "Price the next sibling slice — /product-workflows:prd-proposal <SIBLING-SLICE-KEY>"]
  ```

  The paragraph that says which array is presented when becomes:

  > The **second** is presented wherever a command can raise the tier, `<RAISE>` being that command; the **first** everywhere else: at tier 4, and at tier 1 on the idea route, where nothing settles a register.
  >
  > | This run | `<RAISE>` |
  > |---|---|
  > | tier 1 on a slice, Phase 3 having printed grounding as missing | `/product-workflows:prd-ground <KEY>` |
  > | tier 1 on a slice, ground, the register missing or a round unsettled | `/product-workflows:brd-interview <KEY>` |
  > | tier 2 | `/product-workflows:create-ard <KEY>` |
  > | tier 3 | `/product-workflows:specify <KEY>` |
  >
  > On the first row, where the register is missing too, print beside the array `Tier 2 takes both: ground the slice, then settle its decisions with /product-workflows:brd-interview <KEY>, and only then price it again.` **Where what is missing is in the folder and waits to be merged** — Phase 0 step 6 printed it as not on the default branch — no run is needed for it: drop this option and print `Merge <path>, then re-run this command: the tier it grades counts it.`

  In the sentence on the slice's ledger tests "where the second or third array is presented there" becomes "where `<RAISE>` is one of the table's last two rows there", and "names it on the tier alone" becomes "names it on what Phase 3 graded"; the rest of it stays. In the paragraph on `<merge-clause>` "which is why that one option carries the placeholder and the two tier-raising options do not: both of those gate on `prd.md`, which this run does not write" becomes "which is why that one option carries the placeholder and the tier-raising one does not: no command `<RAISE>` names gates on a file this run writes". "`<merge-clause>`, `<BRD-KEY>`, `<KEY>` and `<SIBLING-SLICE-KEY>` are substitutions" gains `<RAISE>`. And after the paragraph on a sibling's re-priced proposal (P10-8): "**Where this run wrote or corrected the profile and its handoff is not merged**, print beside the array: `The proposal profile is on <branch> alone until that is merged. Merge it before the next slice or PRD is priced, so that both are priced under one profile.`, or, where the handoff was declined or failed, `The proposal profile is not committed. Land it before the next slice or PRD is priced, so that both are priced under one profile.`", on a specs tree that is a git repository
- [x] **Step 2: The pages and the lane.** *What it offers next*: the `--redo` bullet becomes "**Re-run it once the inputs move** → `/prd-proposal <KEY>` — at tier 4, at tier 1 on the idea route, and where dropping options would leave fewer than two", and *Raise the tier first* gains "at tier 1 on a BRD slice, `/prd-ground <KEY>` or `/brd-interview <KEY>`, whichever half of tier 2 is missing". Both workflow pages gain two dashed edges, `tier 1 on a slice — ground it, then re-price` and `tier 1 on a slice — settle the register, then re-price`, from `prdproposal` to the node each page has for those commands, and `brd-workflow.md`'s "`/create-ard` at tier 2, `/specify` at tier 3" gains "`/prd-ground` or `/brd-interview` at tier 1,". The *PM — effort proposals* lane of `next-phase-offer.md`: "`/product-workflows:create-ard <KEY>` at tier 2, `/product-workflows:specify <KEY>` at tier 3" gains, before it, "`/product-workflows:prd-ground <KEY>` or `/product-workflows:brd-interview <KEY>` at tier 1 on a slice,"; "Neither of those two carries a clause: both gate on `prd.md`, which a proposal run does not write" becomes "None of them carries a clause: none gates on what a proposal run writes", "names it on the tier alone" "names it on the tier it graded", and "is followed, once, by" "is followed, once, at tiers 2 and 3, by". Regenerate the part.
- [x] **Step 3: Trace.** Tier 1 on the idea route: the first array, with *Re-run it once the inputs move*. Tier 1 on a slice, ground, no round: `<RAISE>` is `/brd-interview <KEY>`, and no line on the ledger tests. Tier 3 on a slice: `/specify <KEY>`, with that line. The profile written by this run, its handoff declined: the line on the profile names no branch and says that the file is not committed.
- [x] **Step 4: Counts.** `Re-derive it from scratch` 3 to 0 over the scope; "two tier-raising options" 1 to 0. The mermaid gate on an archive copy, `check-docs.sh` once, then commit: `fix(prd-proposal): the next step raises the tier where a command can, and a re-run keeps the anchor (P10-8, 12, 26)`.

### Task 5a: An Epic's specification is an input (question 34; P10-16) — worktree S

**Built:** `99883b3d0`.

**Files:** Modify `scripts/proposal-record.py`: `slice_inputs`, `_ref_kind`, the self-test's `SLICE_EXPECTED`, `case_non_inputs_never_move_the_verdict`. The docstring lists no set and stays.

**Interfaces:** Takes Task 1 (its commit stands before). Gives Task 5b and Task 9 the input set, and Task 16 a coupling: an older script reads the new line as `removed`.

- [x] **Step 1: The case first.** An `EPIC-*/specification.md` is in the input set, on disk and at a commit, and its landing makes the proposal read `added`. `EPIC-1-01-orders/specification.md` leaves the list of non-inputs. Seen to fail.
- [x] **Step 2: The script.** `specification.md` beside `epic.md` in both places that name an Epic's file, each a file of its own.
- [x] **Step 3: Self-test, commit**: `feat(proposal-record): an Epic's specification is an input (P10-16)`.

### Task 5b: Every Epic specified is tier 4 (question 34; P10-16) — worktree P

**Files:** Modify `references/proposal-format.md` §5's first table and §15.1's first; `commands/prd-proposal.md` Phase 0 step 6's list, Phase 3 item 4 and *A tier input that has not landed*, Phase 6 step 2, Phase 11; `agents/proposal-reviewer.md` check 6; `commands/specify.md`, the commercial step; `docs/commands/specify.md`, `docs/commands/prd-proposal.md`, `docs/reference/proposal-format.md`; one clause of `workflows-core`'s `references/phase-handoff.md` §5 rule 2 and its generated file, and one of its `references/specs-repo-git.md` §2.1 (two GIT-G1 files, named in the pull request).

**Interfaces:** Takes 5a, merged first, the table of `<RAISE>` (Task 4b) and Phase 6 as Task 3 left it. Gives Task 10 §15.1's rows.

- [x] **Step 1: The texts.** §5, row 4: "\+ `specification.md`, or one in every `EPIC-` folder whose `epic.md` the default branch holds, where there is such a folder"; the QA clause: "the authored test-case count, of the PRD's own specification where there is one, else summed over the Epics'". §15.1: the row on `epic.md` becomes two, the second "`specification.md` in every immediate `EPIC-*` subfolder | tier 4 where every Epic has one; the authored count of live test cases". Phase 0 step 6: "`ard.md`, `specification.md` and each Epic's `epic.md`" becomes "`ard.md`, `specification.md` and each Epic's `epic.md` and `specification.md`". *A tier input that has not landed*: "`ard.md` or `specification.md` the default branch does not hold counts here as missing" becomes "`ard.md` or a `specification.md`, the folder's own or an Epic's, that the default branch does not hold counts here as missing". Phase 3 item 4: "**`specification.md` among the landed copies, or, where the copies hold any `EPIC-` folder's `epic.md`, a `specification.md` in each of those folders.** Tier **4 · Specified**. An Epic folder whose name Phase 4 step 2 refuses counts as one without a specification. Print, where some have one and not all, `<n> of <m> Epics have a specification on the default branch`." §5's paragraph on what has not landed names an Epic's specification too. Phase 6 step 2: "from the authored test cases, live ones only, in the PRD folder's own `specification.md` where the landed copies hold one, else summed over the Epics', at tier 4". Phase 11, after the table of `<RAISE>`: "At tier 3 on a folder with Epics, print beside the array: `Tier 4 takes one specification of the whole PRD, or one for each of its <m> Epics; <n> have one.`" Check 6: "`specification.md` for tier 4" becomes "for tier 4 a `specification.md`, or one in every `EPIC-` folder that holds an `epic.md`".
- [x] **Step 2: The pages.** `docs/reference/proposal-format.md`: the tier table's row 4 "\+ a specification" gains ", of the PRD or of every one of its Epics"; the paragraph that opens "Raising the tier is what narrows the range" gains "A specification raises it to tier 4: one of the whole PRD, or one for every Epic the PRD has." Both pages' lists of what a record holds name the Epics' specifications. `docs/commands/prd-proposal.md`, *What it needs*: "and a `specification.md` to tier 4 · Specified" becomes "and a `specification.md`, of the whole PRD or of each of its Epics, to tier 4 · Specified"; *Raise the tier first*: "at tier 3, [`/specify <KEY>`](specify.md)" gains ", which on a PRD with Epics raises the tier once the last Epic has one".
- [x] **Step 3: `/specify`.** "`proposal-format.md` §5 grades the PRD folder's own `specification.md`, so a per-Epic spec raises no tier — name `/product-workflows:prd-proposal <PRD>` there with no tier claim" becomes "`proposal-format.md` §5 grants tier 4 to the PRD folder's own `specification.md` or to one in every Epic's folder, so a per-Epic spec raises the tier only once the last Epic has one merged — name `/product-workflows:prd-proposal <PRD>` there, saying how many of the Epics have one, with no tier claim". `/create-ard`'s paragraph is about an ARD and stays. The page's bullet reads "takes the folder to tier 4, and a specification of one Epic does once every Epic has one". `phase-handoff.md` §5 rule 2, on `/product-workflows:prd-proposal`: "`specification.md` and each Epic's `epic.md`" gains "and `specification.md`"; regenerate.

  **`specs-repo-git.md` §2.1 step 1, a truth edit**: "it is the temporary file `scripts/specs_git_tail.py` writes beside a file it creates or replaces" becomes "it is the temporary file `scripts/specs_git_tail.py`, or `product-workflows`' `scripts/proposal-record.py`, writes beside a file it creates or replaces". It is no question for the maintainer: the rule stands as it is, by the name's first characters, and `session-branch.py`'s pattern, which `specs-git.py` reads too, already passes over `.tmp-proposal-…`. Until Task 1 the sentence is true, since no other script leaves such a file in a specs repository (`run-folder.py`'s and `specs_git_state.py`'s stand in the user's state folder, `architecture-apply.py`'s in the architecture repository); with `stamp`'s new writer it is false. The step's other words, that a killed process leaves the file and that a person deletes it, hold for both. No script and no self-test repeats the sentence.
- [x] **Step 4: Trace.** Three Epics, two specified and merged: tier 3, `2 of 3`, `/specify <PRD>` offered, whose picker leads to the third. All three: tier 4, QA from the sum of their live test cases. Three specified, no `ard.md`: tier 2, since the ladder stops at the first condition not met. A PRD with its own specification and one in two of its three Epics: tier 4, QA from the PRD's own. A PRD with no Epic: as today. A specification on an open branch: not counted, named in a `Landed copy:` line.
- [x] **Step 5: Checks, commit**: `feat(prd-proposal): a PRD whose every Epic is specified counts as fully specified (P10-16)`.

### Task 6: Written for the customer (P10-9, 15's sentence, 18, 21, 24; Minor 6 of LP3b)

**Files:** Modify `references/proposal-format.md` §4 rows 1 and 21, §5's two bullets, §7 source 3, §8, §10, §11; `commands/prd-proposal.md` Phases 4, 5, 7, 9; `agents/proposal-reviewer.md` *Inputs*, checks 1, 8 and 10; `docs/reference/proposal-format.md` *Identifiers*, *What a cost driver is allowed to cite*; `docs/reference/references.md`, the row on this format.

**Interfaces:** Takes the pre-lint of Task 3 (its paragraph stands beside). Gives Tasks 10, 12 and 13 §11's rule and its commands.

- [x] **Step 1: §11 is written anew**, titled "## 11. Written for the customer: plain words, and the form an id is cited in":

  > **A proposal is read by a customer who holds none of the plugin's records and gets no prompt that explains them.** So neither artifact names a command, a plugin, one of its reference files, an environment variable or a `§`, the `priced-against` record aside, and neither speaks of the plugin's own steps in the plugin's words:
  >
  > | Not | But |
  > |---|---|
  > | the register is settled; it leaves nothing open | every decision is taken; none is open |
  > | grounding, a grounding finding | we checked the requirement against the code; what we found there |
  > | the defect sweep; there is no code-defect log | we looked for defects in the code, and found … |
  > | round 1, question 26 | the question in its words |
  > | this folder's route; the tier-1 ceiling | what is missing, and what it does to the range |
  > | the operator, for whoever runs this command | <the vendor> |
  >
  > The readiness tier stays by its name: the header says in one sentence what it means.
  >
  > **An id stands with its words.** Where a requirement, a decision or a finding is first cited, its words stand beside it; in a list of requirements every one has them. A link to a record is an extra: the sentence is complete without it, since the customer may not hold the file. Section 21 opens with a key, one line for each kind of id the two artifacts cite: `[BR#n]` a requirement of your document, as we numbered it; `[US#n]` a story of what a user does, `[AC#n]` a test it must pass, and the other kinds of the PRD and the specification as those name them; `[CG#n]` something we found in the code, and `[DG#n]` in the designs, which was checked a second time, independently; `[VD#n]` a decision of ours; `[CD#n]` a decision of yours; `[AS#n]` an assumption; `[CDF#n]` a defect in the code; `[SR#n]` a point our own review raised; `[AD#n]` an architecture decision; `[WP#n]` a work package; `[ED#n]` a reason for its hours.
  >
  > **A requirement is cited in the form its source carries it.** The ids of a PRD, an ARD, a specification or a coverage ledger are the plugin's, in brackets. Where the customer's own document numbers the requirement, its number stands beside ours, as that document writes it. **A conversion in either direction is the defect** the reviewer looks for. `[WP#n]` and `[ED#n]` stay bracketed (§3).
  >
  > **The two artifacts sit outside `workflows-core:pre-lint`'s *Auto-link collision* check**, which is scoped to PRD, ARD, threat-model and Epic files: that check protects documents pasted into a tracker, and these go to a customer. Everything else `pre-lint` performs — its universal checks, identifier integrity, required-section presence — does run. §3's "**Both stay in the bracketed form** even though the requirements they cite do not (§11)" loses its middle clause: the ids of a PRD are in brackets too.
- [x] **Step 2: The other sections.** §4 row 1: "who it is from and for (the profile's `vendor.name` and `client.name`), tier, date, …"; "**The profile's `footer_note` stands above the `priced-against` record**" goes into the paragraph on what comes after the last section. §4 row 21 gains "opens with §11's key". §10 gains, above its table: "Its header names the vendor and the client as the proposal's does, and it ends with the same footer note." Its row 1 is derived from "§8's bridge, every line of it — an umbrella's, the slices' lines of section 4 and the four rows of its table *Programme* — and the Expected total with its Low and High, called a credible range and no ceiling", row 4 reads "Each requirement or item not priced, with its reason, and the gate that will price it where there is one", from section 20 and §8's gates, and check 7 holds the brief to both. §7, source 3: "in the packaged bundle, where one exists, naming a code defect" becomes "in a `self-review-<YYYYMMDD>.md` of the folder, where one exists, naming a code defect". §8, class 1: "carrying the verifier outcome without which `workflows-core:grounding-format` says it is not evidence" becomes "carrying a verifier outcome other than `unprovable`: without one `workflows-core:grounding-format` says that it is not evidence, and `unprovable` marks one the second check could not settle". Class 3 gains: "One from a self-review is cited by its `[SR#n]` and the code's own `file:line`, never by that file's name: `references/bundle-packaging.md` §1.1 keeps the file from the customer." §8, open items: "Open assumption records, unanswered customer questions from the interview round, and any code defect recorded as blocking" becomes "Open assumption records, each customer question whose last recorded state is *held for the customer*, and each `conditional` `[CDF#n]` with its `blocked_on`"; "Derived from the register, never authored" becomes "Derived from those records, never authored".
- [x] **Step 3: §5's bullets** say what the trigger is and keep doing so. The first gains: "To the customer it reads `We estimate again once the code behind these requirements has been checked.`" The second: "`We estimate again once the open decisions are taken.`", and its "the document says plainly that nothing available on this folder's route settles a register, and that the tier-1 ceiling therefore stands" becomes "the document says in its own words that the decisions behind these requirements are not on record, so the estimate stays indicative".
- [x] **Step 4: The command.** Phase 7: "section 8 says so in the terms Phase 3 printed — that nothing available on this folder's route settles a register, and that the tier-1 ceiling therefore stands" becomes "section 8 says so in §5's words for the customer", and Phase 3's own copy of that sentence "the document says instead, in §5's words for the customer, that the estimate stays indicative". The bullet on section 21 becomes: "**Section 21 cites a requirement with its words, in the form its source carries** (§11), and opens with §11's key. **Every live `[SM#n]` and `[SMC#n]` in `prd.md` reaches it** (§4 section 21), mapped to the `[WP#n]` that delivers or measures it or named in section 20 as excluded." After the paragraph on attribution add "**Both artifacts are written for the customer** (§11): no command, no `§`, none of the plugin's own words for its steps." Phase 5: "any code defect recorded as blocking" as in §8, and the bullet on a dropped driver gains "a grounding finding whose outcome is `unprovable` is none". Phase 4 step 3 gains "A candidate whose outcome is `unprovable` is shown with that mark."
- [x] **Step 5: Phase 9 step 1**, after the figures:

  > **What the customer must not meet is looked for here too** (§11):
  >
  > ```bash
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/bundle-scan.py" tokens "<the resolved folder's absolute path>/proposal.md"
  > ```
  >
  > with the brief's path after it where this run rendered one. Read the groups of six classes, `slash-command`, `section-sign`, `reference-citation`, `plugin-root-path`, `agent-or-skill` and `plugin-name`, less those whose `lines` all lie in the `priced-against` record: reword each sentence, an uncertain one only where it does name a command or an agent of the plugin. Leave the other classes: a dependency numbered D3 reads there as a decision row. It finds none of §11's words, no reference file named without its folder and no self-review's file name, so read both artifacts for those as well. Advisory: where the call fails, say in the final report that the words were read and not scanned. Run it again after the last inline edit.
- [x] **Step 6: The reviewer.** The `Glob` list gains `ard.md`, `specification.md`, each `EPIC-*/epic.md` and `EPIC-*/specification.md`, `interview/round-<N>.md`, `interview/customer-questions.md` and each `self-review-<YYYYMMDD>.md`. Check 1: "confirm it carries a verifier `outcome`" becomes "confirm it carries a verifier `outcome` other than `unprovable`"; the sentence that opens "**Not its `verdict`:**" stays. Check 8: "every `[C]` interview question the register still holds unanswered, and every code defect §7's sweep confirmed as blocking" becomes "every entry of `interview/customer-questions.md` whose question's last `- **State:**` line in its round record reads *held for the customer*, and every `conditional` `[CDF#n]` with its `blocked_on`"; "derived from the register rather than authored" becomes "derived from those records"; at its end "So is the work section 20 gives to somebody else, where a package waits for it and section 13 does not name it." Check 10 gains, before "**Every live success measure is traced**": "**The customer can read it** (§11): a command, a plugin's name, an environment variable, a `§`, a reference file's name or the file name of a self-review in either artifact, outside the `priced-against` comment, is a **BLOCKER**; one of the words §11's table replaces, an id cited without its words where it first stands, or a key that leaves out a kind of id, is a **RECOMMENDATION**." and "**Every live requirement is priced or named as not priced** (§8): on a `PRD-` slice's proposal, one of `prd.md`, a story standing for its criteria, that section 21 maps to no package and section 20 does not name is a **BLOCKER**, and so is one the baseline shows at 0 hours because it is not priced. For a live requirement section 20's reason names something not yet decided or not yet described that settles whether or how the requirement is built, or who other than the vendor does the work and where the PRD or a decision says so. Any other reason for it, such as small, unclear in size or new to the team, is a **BLOCKER**, and so is a thing the records under `Sources:` settle already, or work they give to nobody else. A requirement a line of the bridge prices (§8) stands in section 21 under that line's package and not in section 20, and the package is graded Low with a gate naming what is still open; else a **BLOCKER**. So is one that such a line and the baseline or a driver both price." The eleven checks stay eleven.
- [x] **Step 7: The pages.** *Identifiers, and which form they appear in*, from "**A requirement, though, is cited in the form its own source document carries it.**" to "makes the traceability section unusable to its only reader.": "**A requirement is cited with its words**, in the form its own source carries it, and with the customer's own number beside ours where their document has one. The customer gets no prompt that explains this plugin's records, so the documents name no command and none of its own terms, and the traceability section opens with a key to the kinds of id." The next sentence, on the auto-link check, follows. *What a cost driver is allowed to cite*, item 1: "carrying its verifier outcome" gains ", one the second check could not settle left out". `references.md`: "the rule that a requirement is cited in the form its source artifact carries it" gains "with its words".
- [x] **Step 8: Counts.** "who wrote those identifiers" 4 to 1 (`/brd-proposal`, Task 12). "recorded as blocking" 2 to 0. "in the packaged bundle, where one exists" 1 to 0. Trace: the scan on a scratch copy of the October pair prints 15 groups, and by Step 5's rule none is acted on; a sentence "run `/prd-ground` first" and one with a `§` are; a driver citing a `[CG#n]` marked `unprovable` is dropped in Phase 5, and blocked at check 1 where it was not.
- [x] **Step 9: Checks, then commit**: `fix(proposals): the documents speak the customer's words, and nothing unsettled is evidence (P10-9, 15, 18, 21, 24)`.

### Task 7: A proposal an earlier release wrote

**Files:** Modify `references/proposal-format.md` §4.1 (its last paragraph), §7 and §12; `commands/prd-proposal.md` Phase 4 (after Task 4a's paragraphs); `docs/reference/proposal-format.md` *Knowing when one is out of date*.

**Interfaces:** Takes `figures`, §4.1, *the anchor*. Gives Tasks 11 and 12 the rule they cite for the umbrella.

- [x] **Step 1: §4.1 ends with:**

  > **A proposal written before these forms were fixed is read as it stands.** `figures` names under `unread` each table it cannot read, with the line. No run rewrites such a file in place. Re-pricing the folder writes the tables anew; where only the form is at fault, such as a total row not marked `**Total**` or a frontmatter without `readiness_tier`, a person may put it right by hand and merge that edit instead: no input moved, so its record stays current.
- [x] **Step 2: Phase 4**, after "Where the anchor carries no record …" (Task 4a):

  > **An anchor an earlier release wrote** (§4.1) has the same standing. Run `figures` on it, with `--specs "$SPECS_PATH" --ref "<the commit Phase 0 step 6's land printed>"` where it is the default branch's copy, and take from it what it reads; read any other figure from the page, by its words. A proposal that carries no frontmatter gives its tier in its header. Its ids and its Expected hours carry forward as any anchor's do. **What today's rules alone change is no change of an input**, and §12 says how the changelog names it: a Low, a High or a total that only rounds otherwise; a total that had been added wrong; a tier the same inputs no longer give, with the grades and ranges under it and, at tier 1, its drivers; a band they no longer allow, with its range; and a driver whose finding is `unprovable`, which is marked `Withdrawn`, its hours staying in its packages as part of the rest (§8).

  And §7, after "Epics are never required.", with one clause of the command's step 2 that points to it: "**On a revision the anchor's packages stand** (§8): an Epic written since is matched to the packages that hold its requirements, and seeds a new one only for what none of them holds." Without it a run over October's proposal takes the two Epics written since as a new clustering: eight packages withdrawn and new ones in their place, for the same work.
- [x] **Step 3: §12.** Its first sentence gains "save where a class below gathers them,", and after the two classes:

  > - **what the rules of this format alone changed**, the inputs being the same — a total that had been added wrong, a tier they no longer give, with the grades and ranges under it and, at tier 1, its drivers, a band they no longer allow, with its range, or a driver withdrawn because its evidence was never settled — is a **correction**: the previous revision told the customer otherwise;
  > - **a Low or a High that only rounds otherwise**, its package keeping its Expected hours, its grade and its band, and a total that moves by such alone, or because it was rounded from the exact sum and not added from the figures as printed, are one row together: a re-estimate whose cause is *rounding*, giving each figure before and after and saying that no hours changed;
  > - **a change of form or of wording alone**, no figure and no statement with it, is one row at the end, `The tables were brought into a fixed form and some sentences reworded; no figure and no statement changed by it.`, and neither of the two.
- [x] **Step 4: The page**: "A proposal written by an earlier release is still read. Where a table is in a form the script cannot read, the run names the table and the line; pricing the folder again writes it anew, and one row of the changelog says that only the form and some wording changed."
- [x] **Step 5: Trace.**

  | An older proposal | `/prd-proposal`, run again | `/brd-proposal` (Task 11) |
  |---|---|---|
  | October's: the drivers' total row not marked, the profile without a `share` | the anchor; ten ids and 215 hours kept unless an input moved; `share` asked for once, for each of its two part-time roles; the bridge rendered; section 21 with its key. The weeks move, with the profile's `share` as their cause; a week the prior revision called possible and this one does not is a **correction**. Its two Epics are matched to the ten packages; `decisions.md` and the grounding moved by their `consumed_by` stamps alone, which feed no figure | *Re-price it*, naming `drivers` and the line |
  | that, priced again and not merged | the question which version the customer has | *Land it*, without *Include it as it stands* |
  | the same with that row marked by hand and merged | as above | read; its line is 38, 82, 45, 50, 215, 173.8, 297.5, `High 35, Medium 180`, 3 |
  | ranges in whole hours (before 3.39.0) | the new ones carry a decimal; one row, *rounding*, names each Low, High and total that moved by it, and says that no hours changed | read, no mismatch |
  | a sum that is wrong | put right; a **correction** where the total the customer was told changes | *Re-price it*, naming the figure |
  | no `readiness_tier` in a frontmatter | taken from the header | *Re-price it*, naming `tier`; a hand edit that adds it and is merged does too |
  | no record and no fixed table at all (3.3.3 to 3.26) | read from the page: ids, hours, the tier in the header; the revision's tables read clean, and a second run moves nothing | the time rule, then *Re-price it* |
  | tier 2 given without an interview round (before 3.39.0) | tier 1: every package Low, the ranges wider, no brief; a **correction**, since no input moved | as its tables read |
  | an Epic of the folder has a merged specification | reads out of date once, `EPIC-…/specification.md` added | the same, by its record |
- [x] **Step 6: Checks, then commit**: `feat(prd-proposal): a proposal an earlier release wrote is read, and priced again in the fixed form`.

### Task 8: What waits on an open branch (P10-8; P10-17's first half) — question A answered yes on 2026-12-24

**Files:** `workflows-core`'s `references/phase-handoff.md` §3.7 and §4.0's row on the profile (GIT-G1 files, named in the pull request), the three files `reference-parts.py generate` writes from it; two texts that name §3.7's callers, `skills/specs-git/SKILL.md` and `dev-workflows`' `commands/ready.md`; the test that pins their phrases, `scripts/selftests/specs_git_selftest.py`; `commands/prd-proposal.md` Phases 0, 2 and 11; `commands/brd-proposal.md` Phases 2, 3, 5, 7 and 12; §14 of the format, one clause; both pages and *Roles and phases*.

**Interfaces:** Takes Task 4b's line on the profile and Task 11's walk. Gives Task 15 and the stop of question C a profile that stands in the checkout before the first `check`. One commit, not two: §3.7 names both uses in one passage.

- [x] **Step 1: §3.7.** Eight callers, `/product-workflows:prd-proposal` the seventh, at one site, and `/product-workflows:brd-proposal` the eighth, at two; "None of the eight". §4.0's row: "neither stops on it", and where the working tree holds none each first reads the one that `<default-ref>` or an open branch holds. The files hold the words.
- [x] **Step 2: The profile, in both commands**, one wording: *Bring in the proposal profile, where this checkout holds none*. The gate runs on the file for its row alone, with no repair offer. Row D or E names the branch; a row that finds it on the default branch reads it there, a case this plan did not have: a grill beside a merged profile writes the same second file. Its bytes are written to the checkout, so that both branches add one blob. **It stands before the first `check`, not in the profile phase**: Phase 0 step 7, and Phase 2 of the umbrella. `check` reads the profile where it stands, so without it a slice priced and merged by a colleague reads as stale (run). It is brought in under `--profile` too, for the same `check`, and then grilled again. An end before the handoff removes the file again. Phase 11's line on the profile says what is still true of it.
- [x] **Step 3: `/brd-proposal`, the slices' proposals**: the gate over each slice's `proposal.md` that `<default-ref>` does not hold, at the head of Phase 3 and not in Phase 2, so that a run that stops on a current umbrella asks `origin` nothing. A slice on row D or E is on a **Land it** row of its own, with the array of two options. Phase 12 names such a slice with its merge.
- [x] **Step 4: Trace**, in scratch with the shipped scripts: a branch the clone did not know; one blob on both branches, merged in both orders; a corrected field, which conflicts; a clone narrowed to one branch, where the read fails and the grill follows; no network, the branch known and not known; a checkout behind the default branch; a tag of the branch's name; four slices, one merged, one on a branch, one in the working tree alone, one never priced.
- [x] **Step 5: The group `skill` of `specs-git.py --selftest`** once. Checks, then commit: `fix(proposals): a proposal or a profile that waits on an open branch is found there (P10-8, 17)`.
- [x] **Step 6, after the review** (`$F/fix/PT-texts5-review.md`): a branch `origin` has no longer is none that waits, for a proposal and for the profile. Another branch with a different profile is named. A profile that was only brought in goes after a declined handoff too, since it would hold the checkout back. `/prd-proposal`'s next step does not offer a sibling whose proposal waits on a branch: its second site in §3.7. Where the default branch holds an older proposal the gate cannot see a newer one, so the walk has a look of its own, *Then look for a newer version on a branch*, which `/prd-proposal` cites. It cannot say beforehand whether the waiting version is current.

### Batch 1 gate (the controller)

- [ ] Merge `origin/main`. Read each merged neighbour of an edit again.
- [ ] The whole chain of `.github/workflows/validate-catalog.yml`, exit 0.
- [ ] `figures` on the October copy prints what Task 1 Step 8 says. A walk on paper of a re-run over that proposal, Phase 0 to the report, by the shipped text alone.

---

# Batch 2

### Task 9: `figures` for the umbrella, and the slices' ledgers (rules 2, 5, 6; P10-1, 3, 6)

**Built:** `272a6f802`, `adc4876d5`. The paragraph *What stands in the script* speaks of `99883b3d0`, the script Task 9 began from.

**Files:** Modify `scripts/proposal-record.py`: `figures`, `umbrella_inputs`, `_ref_umbrella`, `record`, `land`, `main`'s help and error text, the docstring, the self-test.

**Interfaces:** Takes Task 1's reader and Task 5a's input set. Gives Tasks 10 to 13:
- `figures --umbrella`: `unread` and `mismatches` over the tables `slices`, `hours`, `grades`, `deductions`, `programme`, `baselines`; `tier`; `roles`, `expected`, `low`, `high`, the programme's; `baseline`. `readable` true where all but `deductions` were read, a missing deduction table meaning none.
- each slice's `coverage-ledger.md`, included or excluded, in the umbrella's record and among its landed copies;
- `record` and `land` refuse an empty `--included`.
- `figures --umbrella --slices <dir>`: every line, baseline and deduction held to the slice's own `proposal.md` under `<dir>`, for the slices the umbrella's record includes and at the revision it names.

**What stands in the script** (`99883b3d0`), and is used as it is:
- `TABLES` maps a table's name to the columns it opens with and those it closes with, role columns standing between where the second is not empty; `_kind`, `_header`, `_tables` and `_Table` read that one dictionary, so the umbrella's is handed to them. `_Table` gives the rows, the total row and the faults, `settle` raises them as one `unread` entry with their lines, and `named` and `once` read an id and refuse one that stands twice.
- `_Check.off(table, row, column, printed, computed, what)` writes a mismatch, `_Check.total` one for a column whose total is not the sum above it, so a total row wrong in three columns is three entries. `_Check.hours`, `grades` and `ranges` serve the umbrella's own packages as they serve a slice's; `drivers`, `baseline` and `weeks` are a slice's.
- In the self-test `SLICE_A` to `SLICE_S3_AGAIN` with `_slice_text`, and `_figures`, `_swap`, `_disagree`, `_clean`, `_unread`. `case_figures_of_the_slices_make_the_two_worked_programmes` adds the programmes up in the test; the script now does, and the case hands it the umbrella's text.
- Each option of `--deduct` is rounded for itself, so two on one package can together pass its Low, its High or a role by some tenths, and never its Expected.

**An entry of `mismatches` on an umbrella**, in the six fields of Task 1:

| What disagrees | `table`, `row`, `column` | `computed` |
|---|---|---|
| a line's roles and its Expected; a column's total | `slices`, `deductions` or `hours`, as a slice's hours table | the sum |
| *Hours by grade* and Expected | `slices`, the slice's key, `Hours by grade` | null: which grade is wrong no figure says |
| the total's grades, told once every line's grades add up | `slices`, `Total`, `Hours by grade` | the sums of the lines' |
| the tier | `slices`, `Total`, `Tier`; or `tier`, `frontmatter`, `readiness_tier` | the lowest of the lines' |
| a cell of the programme's first three rows | `programme`, the row's first cell, the column | what the rows of that table add up to; null for *Less shared work* where there is no table of deductions |
| the programme's total | `programme`, `Total`, the column | the first row plus the second less the third, as printed; null where that is less than nothing |
| a deduction whose *From* names no slice of the first table | `deductions`, the words of its first cell, `From` | null |
| the Expected hours off one slice above its line | `deductions`, the slice's key, `Expected` | null |
| a slice in one of the two slice tables alone | `slices` or `baselines`, whichever lacks it, the key, `Slice` | null |
| the baselines | `baselines`, `Total`, `Baseline` | the sum |
| a Low above its Expected, or a High below it, in a line or a deduction | `slices` or `deductions`, the row, `Low` or `High` | null |
| a *Largest driver* that is another slice's or has more hours than *Drivers*, `none` beside hours, or `not known` in one of the two cells alone | `baselines`, the key, `Largest driver` | null |
| with `--slices`, a cell that is not what the slice's own proposal gives | `slices`, `baselines` or `deductions`, the row, the column | what that proposal gives; `printed` null for a role the table has no column for |
| with `--slices`, more hours off one package than it holds | `deductions`, `<KEY>/[WP#n]`, `Expected` | null |
| with `--slices`, a deduction off a package that is withdrawn or not there, or whose figures are another package's; one whose figures leave its hours open | `deductions`, the words of its first cell, `From`; or `Expected` | null |
| with `--slices`, a slice the record includes and a table lacks, one a table holds and the record does not include, or one no line can be held to | `slices` or `baselines`, the key, `Slice` | null |

A slice's row is named by its key, a deduction's by the words of its first cell; either standing twice is `unread`, as an id is. `by_grade`, `drivers` and `largest_driver` are null. `--umbrella` with `--deduct` or `--hours-per-week` cannot run. Neither can `--slices` without `--umbrella`, or on an umbrella whose record cannot be read.

- [x] **Step 1: The cases first**, from the worked examples:

| Case | Expected |
|---|---|
| the programme of three slices, frontmatter tier 1, with the grades of its four packages | clean; 79.6, 154.8, 80.6; 315, 226.2, 487.7; 34 |
| the second example's programme, tier 2 | clean; 46.9, 90.3, 47.8; 185, 150.9, 253.3; 38 |
| the same with S3 as its revision 2 has it | clean; 46.9, 96.3, 47.8; 191, 155.7, 261.7 |
| the first with its total row as if nothing came off, 82, 169, 84, 335, 240.7, 518.1 | six mismatches, one for each column of `programme`, `Total`; Expected printed 335, computed 315 |
| the first with the two lines of *Two groups over one package*, one at a time | clean; 314, 223.9, 488.7; 329, 235.9, 509.7 |
| deductions from one slice together above its line, 97 hours off the 96 of ACME-9-02 | one mismatch, `deductions`, `ACME-9-02`, `Expected`, printed 97, `computed` null |
| *Own packages* reading 63 hours for 62, the total following | one mismatch, `programme`, `Own packages`, `Expected`, printed 63, computed 62 |
| a *Hours by grade* cell that adds to 119 on a line of 120; one that ends `, Low 0` | one mismatch, `slices`, the slice, `Hours by grade`, `computed` null; clean |
| the total's tier 2, or the frontmatter's, where a line reads 1 | one mismatch, `slices`, `Total`, `Tier`, or `tier`, `frontmatter`, `readiness_tier`; printed 2, computed 1 |
| a deduction whose `From` names no slice of the first table, or whose roles do not add up | one mismatch each |
| no deduction table, `Less shared work` 0 in each column | clean; with 20 as its Expected, the total following, one mismatch, `computed` null |
| a slice in the first table only | one mismatch, `baselines`, the key, `Slice`, `computed` null |
| `not known` under *Drivers* and *Largest driver*; `0` and `none`; both empty in the total row | read; no figure is expected |
| an own package whose Low does not follow from its band | as on a slice: `grades` and `hours`, the `[WP#n]` |
| `--umbrella` with `--deduct`, or with `--hours-per-week` | exit 2 |
| `--umbrella` on A, and A's call on the umbrella | `readable` false, the missing tables named |
| two slices, C left out | 247, 199.9, 347.3; 25 |
| an umbrella's record at a commit, one slice excluded and unpriced | each slice's `coverage-ledger.md` in it; the disk and the commit agree |
| a slice's ledger changed after the pricing, a cell to `rejected: [DEF#7]`, and nothing else | the slice's `check`: `current` true. The umbrella's: `current` false, `changed` names that ledger, `stale_slices` empty |
| a cell to `rejected: <the slice's key>/[CD#9]`, and `[CD#9]` in its `decisions.md` | the slice's: `current` false, `changed` `decisions.md`. The umbrella's: `changed` names the ledger, `stale_slices` the slice |
| a slice priced again and not merged, its merged copy's drivers' total row unmarked | `check --ref`: `current` false, `working_copy` `current`; `figures --ref`: `readable` false; `figures` on the checkout's file: `readable` true |
| an umbrella stamped before this change | `current` false, `added` names each slice's ledger |
| `record` and `land` with `--included ""` | exit 2, `no slice is included`; `slices` on a BRD with no slice still prints an empty list |

- [x] **Step 2: The tables.** Headers: `Slice, R, Expected, Low, High, Hours by grade, Tier` · `Package, R, Expected, Low, High` · the grades' · `Deduction, From, R, Expected, Low, High` · `Programme, R, Expected, Low, High` · `Slice, Baseline, Drivers, Largest driver`. The programme's rows open `Slices`, `Own packages`, `Less shared work`, `**Total**`, in that order. One set of role columns in all of them. No week table is read: the programme's schedule is the run's own. `From` is `<KEY>/[WP#n]`, the key the first word of a line of the first table. *Largest driver* reads `none` where *Drivers* is 0.
- [x] **Step 3: The sums.** Rows and columns as in Task 1; the programme's first three rows are what the rows of the three tables add up to, not their printed totals; its total is the first plus the second less the third, column by column; the grades of the total are the sum of the lines'; its tier is the lowest and the frontmatter's; the **Expected** hours of the deductions from one slice are together no more than its line's; Low, High and the roles are each rounded for themselves, may pass it by some tenths, and are not tested; the baselines add up.
- [x] **Step 4: The input sets.** One line each in `umbrella_inputs` and `_ref_umbrella`: a slice's `coverage-ledger.md` where it holds one.
- [x] **Step 5: No empty set.** The refusal stands in `record` and `land`, where `included` is an empty list, not in `_settle`, which `slices` calls with what is on disk. `main`'s "`--included \"\" where it included none`" goes from the error text, and the docstring's paragraph on `record` says that an empty set cannot run; `case_cli` and its neighbours follow.
- [x] **Step 6: Mutations**: the deduction added; the tier taken as the highest; an excluded slice's ledger left out; each deduction held against the line by itself. Self-test once. Commit: `feat(proposal-record): figures adds up an umbrella, and a slice's ledger is one of its inputs (P10-1, 6)`.

### Task 10: The six rules, in the format

**Files:** Modify `references/proposal-format.md` §3, §4 rows 3, 4, 6, 21, §10, §13, §14, §15.1's umbrella table, §15.3's table; `references/coverage-ledger-format.md` §6; `workflows-core`'s `references/phase-handoff.md` §4.0's row "`coverage-ledger.md` **(a slice)**" and §5 rule 2's sentence on `/brd-proposal` (a GIT-G1 file, named in the pull request), and the generated files.

**Interfaces:** Takes the forms of Task 9. Gives Tasks 11 to 14 §14's rules, cited by number.

- [x] **Step 1: §14**, whole, becomes the text below. The paragraphs marked *stays* are today's, word for word.

  > Everything above governs both artifacts at both altitudes, save where this section says otherwise: `commands/brd-proposal.md` renders §4's same twenty-three-row section set, at programme altitude, by six rules.
  >
  > **Rule 1 — a slice's line is read, never worked out.** `figures` (§15.3) reads it from that slice's landed `proposal.md`: its hours by role, Expected, Low and High, its hours by grade, its tier. The umbrella computes none of them again, and restates neither the slice's drivers nor its packages, save the rows rules 3 and 4 quote. A proposal `figures` cannot read, or in which a figure disagrees, is priced again by `/prd-proposal`, never mended here. A line whose slice's inputs have moved since it was priced carries a note under the table naming them, in §11's words. Where the slice no longer builds a requirement as it was priced — the customer has withdrawn it since, it was deferred, replaced or given to another slice, or the slice's PRD has dropped it or put a new story in its place — the note names it and says that its hours are still in the line, whether or not anything else of the slice has moved. **It names a story by itself too**: one the slice's proposal prices (rule 2) that was live in the PRD it priced, and that the slice's PRD has withdrawn, replaced or dropped since, where its requirement still counts as priced through another story, or the story carries none. The note gives the story by id and words, and what replaced it where something did, and says the same of its hours. What the umbrella adds around the lines is its own: aggregated roles, one team, one schedule, the dependencies between slices, and the coverage statement.
  >
  > **Rule 2 — coverage follows each requirement into its slice.** Each row of the container's own `coverage-ledger.md` is counted once. A row `covered-by: <KEY>` is read on in that slice's `coverage-ledger.md`, as the same commit holds it (`references/coverage-ledger-format.md` §6.2 reads the working tree; a proposal prices what landed), and the slice's word comes first:
  >
  > | The slice's row | Count |
  > |---|---|
  > | `rejected`, in any slice | withdrawn or rejected |
  > | `deferred-to`, in any slice | deferred |
  > | `covered-here`, in an included slice whose PRD holds it and whose proposal prices it | priced |
  > | `covered-here`, in an included slice whose PRD holds it and whose proposal does not price it | not priced |
  > | `covered-here`, in an included slice whose PRD leaves it out | not yet placed |
  > | `covered-here`, in an excluded slice | in a slice left out |
  > | `unallocated`, in any slice | not yet placed |
  > | `superseded-by` | none: its replacement is counted by its own row |
  > | `covered-by`, any other word, no row for the requirement, no ledger, no such slice, or two of that key | not readable; nothing is followed a second hop (§6.1 there) |
  >
  > A row of the container's own that reads `deferred-to` or `rejected` is counted as such; `unallocated` or `covered-here` is not yet placed; `superseded-by` is in no count; any other word is not readable.
  >
  > - **A slice's PRD holds a row** where a live story's `Traces to:` line carries its `[BR#n]`, or an open question, its box not ticked, names it: a line `- [ ] …` under `## Assumptions & open questions` that names the id (`workflows-core:prd-format`). The ids such a line names stand at its end, or directly before `, not in this PRD:` or `, left to`, and these two count there alone. A line that reads `not in this PRD` is no such question, and the statement gives its reason. Where a story carries the row and such a line leaves a part of it out, the statement names that part under the row. Where an open question names a row that a story carries, the statement gives the question under the row too, save a line that reads `left to` a later document. A story is live where no line of its own under its `### [US#n]:` heading opens `**Withdrawn:**` or `**Superseded by:**`; a mark at the end of a criterion's line is the criterion's. A PRD with no `Traces to:` line was written before a run checked this: its rows count as priced, and the statement says of that slice that *priced* means *taken on by it*.
  > - **A slice's proposal prices a row** where section 21 of its landed `proposal.md` maps a live story that carries the row in its PRD to a `[WP#n]` (§4.1). Where it maps none of them the row is not priced, for the reason section 20 gives; where section 20 names none of them either, as a proposal written before §8 asked for it may leave it, the reason reads `its slice's proposal gives no hours for it`; where the PRD that proposal priced (rule 1) carries the row in a story it maps, the reason reads `its wording has changed since its slice was priced`. Where it maps some of them alone, or section 20 leaves out a criterion or another part of one it maps, the row is priced and the statement names that part under it. A row that only an open question names is not priced, and its reason is the question. In a PRD with no `Traces to:` line nothing says which story carries a row, and this test is not made. A range, two ids of one kind joined by a hyphen or a dash, with or without spaces, in a `Traces to:` line as well, names each id in it; a criterion names the story the PRD holds it under, which is the one its label line names, `**For [US#n] — …**`; and a package marked `Withdrawn` or of 0 hours prices nothing. A story that section 21 maps and section 20 names whole is not priced; in a proposal written before §4.1 fixed the form, a line there that names the story and no part of it names it whole.
  >
  > **The statement** opens `<N> requirements, and <M> more replaced by another`, then gives the seven counts in this order, each printed though it is zero: priced; not priced; withdrawn or rejected; deferred; in a slice left out; not yet placed; not readable. They add up to N. Then: `The count is of your document as we last took it in. A requirement you added in a review is in none of these counts: the proposal of its slice, where there is one, says whether it is priced.` Then every requirement outside the first count, under its own, with its id, its words, which are the container's ledger's `text`, and its reason, in these words, or as the last two rows say:
  >
  > | The row | The reason |
  > |---|---|
  > | `rejected: <KEY>/[CD#n]` | `you withdrew it, by your decision [CD#n] on <the slice's title>` |
  > | `rejected: [DEF#n]` | `withdrawn or rejected over a defect we raised on it, [DEF#n]` |
  > | `deferred-to` | `put off; nothing in this programme builds it` |
  > | `covered-here`, in a slice left out | `<the slice's title> is left out` |
  > | `unallocated`, or the container's `covered-here` | `it is not decided yet which part builds it` |
  > | not readable | `our own records on it do not agree yet` |
  > | the slice's PRD leaves it out | the reason of its `not in this PRD` line; where no line names it, `its slice's PRD does not hold it` |
  > | not priced | as this rule gives it above |
  >
  > Only the first of these is always the customer's own doing (`references/coverage-ledger-format.md` §3), so no other says `you`. A slice's title is its `prd.md`'s `title:`, among the copies the run landed (§15.3); where they hold no `prd.md` of it, its folder's name after the key, each dash read as a space.
  >
  > **It names each slice left out**, whether or not a requirement is counted there, and what that slice needs before it can be priced. Where the container holds no landed ledger, the document claims no count, never one made up from the slices' own ledgers, and says so.
  >
  > **Rule 3 — the umbrella prices only work that no slice holds**, in packages printed in this order: running the programme; the discovery and design across the slices; joining them; testing them together, with one release across them. The second and the last are §7's two fixed packages here. Each package has its own `[WP#n]` in the umbrella's own series, its own grade, and a line in section 5 saying what it rests on, such as `three included slices, two of them dependent`. **Each slice's own discovery, test and release hours stay in its line**, and section 6 says so: `Each slice's line holds that slice's own discovery, test and release, as if it were delivered alone.` So with one included slice there is nothing to design across, to join or to release together: such a package holds 0 hours and says so. The umbrella mints no `[ED#n]`: its packages rest on the shape of the programme. Section 3 is the sum of the slices' baselines, stated as summed. Section 4 is one line for each slice: its baseline, its drivers' total and its largest driver as `<SLICE-KEY>/[ED#n]`, or `not known` for a tier-1 slice.
  >
  > The defect sweep is not repeated: each confirmed defect of a slice is inside that slice's line, so the umbrella sweeps only what the container itself holds and reports what it found there. One it confirms takes a `[WP#n]` whose basis is that record, printed before the last package.
  >
  > **Rule 4 — shared work is found by reading, and the operator decides.** The run sets the slices' packages and drivers side by side and proposes each piece of work that two or more of them seem to build, at the smallest row that names it: one driver's hours in one package, else a package. The two fixed packages of a slice are never proposed as packages; a driver's hours inside one are proposed like any other. Slices that hold the same work are one group, and so are two that priced one requirement (rule 1). Counted once, all but the largest row of the group come off; partly the same, the hours the operator gives come off its smallest row, and are at most that row's. **No row gives up more than it holds**: where two groups together would take more off one package, or off one driver's part of it, than its hours, the operator says which ruling stands, and the other group takes nothing off that package. What comes off is one line for each package it comes from, with Low, High and the roles in that package's own proportion (`figures --deduct`), and never an edit to a slice's figures.
  >
  > **Section 6 lists every group the operator ruled on**, kept or taken off, in a table `Shared work | Rows | Ruling`, each row quoted as `<SLICE-KEY>/[WP#n]` or `<SLICE-KEY>/[ED#n]`, with its words and its hours, the ruling written `Separate pieces`, `One piece: <hours> off <SLICE-KEY>/[WP#n]`, or `Partly the same: <hours> off <SLICE-KEY>/[WP#n] — <the reason>`, with one `<hours> off …` for each line, joined by `, `, and `Gives way to <the other piece of work>` in place of what takes nothing off for that reason. A re-run takes a ruling from that list where the group it finds holds the same rows, each of a slice it includes and each still reading so, and one that gives way only where the ruling it names is taken too; under `--redo` it takes none. It asks about the others, naming the earlier ruling, and names in the changelog each group the prior revision did not list. **The document says** that work which no slice's proposal names cannot be found this way (section 15).
  >
  > **Rule 5 — the total is the slices' lines, plus rule 3, less rule 4**, added up by `figures --umbrella`, which with `--slices` also holds each line, each baseline and each deduction to the slice's own proposal. It reads five tables in §4.1's manner, beside section 7's grades of the umbrella's own packages. The roles are one set of columns in all of them, the profile's, then any a line still carries:
  >
  > | Table | Section | Its columns |
  > |---|---|---|
  > | slices | 6 | `Slice`, the roles, `Expected`, `Low`, `High`, `Hours by grade`, `Tier` |
  > | own packages | 6 | §4.1's hours table |
  > | deductions | 6 | `Deduction`, `From`, the roles, `Expected`, `Low`, `High` — left out where nothing comes off |
  > | programme | 6 | `Programme`, the roles, `Expected`, `Low`, `High`; the rows `Slices`, `Own packages`, `Less shared work`, `**Total**` |
  > | baselines | 4 | `Slice`, `Baseline`, `Drivers`, `Largest driver` |
  >
  > - A *Slice* cell opens with the slice's key, never its folder's name.
  > - *Hours by grade* reads `High 45, Medium 75`: a grade with no package is left out, and one whose packages come to 0 hours reads `0`. The tier of the total is the lowest of the lines'.
  > - Each deduction opens with words of its own, no two alike, and its `From` reads `<SLICE-KEY>/[WP#n]`. *Less shared work* is printed without a sign, `0` in each column where nothing comes off.
  > - *Largest driver* reads `<SLICE-KEY>/[ED#n] <hours>`, and `none` where *Drivers* is 0. In the total row of the baselines, *Drivers* and *Largest driver* stay empty.
  >
  > **Rule 6 — a programme with no included slice has no proposal.** The run stops and says so.
  >
  > **Sequencing.** Slices sharing a team do not add their FTE figures; peak concurrency is computed from the programme schedule, which is §4 section 11's rule applied across slices rather than within one. Slice order comes from `depends_on` in each slice's PRD frontmatter; a slice whose PRD records none contributes no edge, and the document says so rather than inferring one from folder order.
  >
  > **The umbrella's tier is the minimum of its included slices' tiers, and it prints the mix.** A programme cannot claim to be specified because three of its five slices are. §5's ceiling for that minimum tier then caps every package the umbrella mints of its own, and §5's brief floor is read against that same minimum — so one tier-1 slice withholds `proposal-brief.md` for the whole programme. **§5's tier-1 document-level gate reads here as the umbrella's own, and it names which slices**: its trigger is §5's own — whatever capped each of them — applied per included slice whose tier set the minimum and named by key, because the umbrella grades no folder of its own and an unqualified trigger would name nothing at this altitude. **§5's producerless case cannot arise here**: every included slice is a `PRD-` folder under a `BRD-` container, so a register-capped slice always has `commands/brd-interview.md` as its trigger's producer, and the gate is always writable. The per-package gates §6 makes mandatory at Low are declared for the `[WP#n]`s the umbrella mints of its own; a slice's own gates are inside that slice's line and are not restated at this altitude.
  >
  > **Ranges are summed, and stated as summed**, carrying §6's caveat that low and high are not simultaneous outcomes. A statistical roll-up would be narrower and unexplainable in the meeting this document exists to survive; that trade is refused here and recorded so it is not proposed later.
  >
  > **Two sections read differently at this altitude, and neither is optional.** §4 section 15 (what the range does not cover) additionally says what rule 4 cannot find, and every slice-level condition that would move the programme's band; §4 section 22 never renders, because `/brd-proposal` takes no `--baseline` — a prior estimate reconciles against the slice that was estimated, not against the umbrella over it.

  "The roll-up is not a sum, and each adjustment is named …" goes: rules 3 to 5 say it.

  The review of Tasks 10 to 14 (`$F/fix/PT-texts3-review.md`) is taken in here and in Tasks 11 to 14: the note and the reason for a story that changed since (I-1), when a ruling is taken over (I-2), the table of reasons (I-4), the open question beside a story (I-5), four cases made exact (M-2).

  **What the building added to the reviewed text:** the note of rule 1 covers a requirement deferred, replaced or given to another slice since, whose hours are in the line as a withdrawn one's are; two slices that priced one requirement are a group of rule 4; the statement names each slice left out, and says of a requirement added in a review only what is true of every slice; with one included slice, no hours for joining slices or for a release across them; the other group of two that meet in a package gives way in that package alone; a ruling that gave way is taken over only with the one it names; the packages' order; the form of *Largest driver* and of a row with nothing off.
- [x] **Step 2: The other sections.** §3 gains "An umbrella mints `[WP#n]` alone (§14)." §4: row 4 "; an umbrella's is one line for each slice, and no bridge (§14)", row 5 "; an umbrella's own packages have none, and each says what it rests on (§14)", row 20 "; an umbrella's stand in section 21's statement (§14)", row 21 "an umbrella traces its slices, and holds the coverage statement (§14)" where that row says "an umbrella traces its slices, whose proposals carry this". Rows 20 and 21 point to §4.1, which gains, before its paragraph on a total, the one form a script that counts will need (the script itself is Task 17): "**Sections 20 and 21 keep one form, since a programme's proposal reads there what became of each requirement** (§14 rule 2). Their headings are `## 20. Exclusions from scope` and `## 21. Traceability`. A row of section 21 that maps a requirement is one line of a table and holds the story's id, `[US#n]`, and each `[WP#n]` that delivers it: no range of ids, and never the criteria alone. A line of section 20 that leaves a story out whole opens, after its list's mark, with the id, `[US#n] <its words>: <the reason>`, its words being the story's title in the PRD, one line for each story; a line that leaves out a part opens with the part's words and names the id after them." §11's key gains "`[DEF#n]` a defect we found in your document;". §10 row 1 names an umbrella's source, the slices' lines of section 4 and the four rows of its table *Programme*, row 4 "; an umbrella's, each requirement section 21's statement counts as not priced, in a slice left out, not yet placed or not readable". §13, the first limit: "Shared work between slices is found by reading their proposals side by side, so work that no proposal names is not found, and the umbrella overstates." §15.1's umbrella table gains "`<slice>/coverage-ledger.md`, for every slice holding one, included or excluded | what the slice did with a requirement (§14)", and *Not inputs* "in a slice — `brd-link.md` and `coverage-ledger.md`" becomes "in a slice's own set — …". §15.2's example gains the two slices' ledgers. §15.3: `figures` gains `[--umbrella [--slices <dir>]]`, what the two do, and `/brd-proposal` Phases 3, 6 and 10 among its callers, with `/prd-proposal`'s Phase 6; `record`'s umbrella row "at least one slice included".
- [x] **Step 3: `coverage-ledger-format.md` §6**: "reads a container's ledger only to compute the coverage statement inside the document it writes" becomes "reads a container's ledger and its slices' only for the coverage statement and the notes under the slices' lines in the document it writes, by its own counts (`references/proposal-format.md` §14)".
- [x] **Step 4: `phase-handoff.md`.** §4.0, the slice's row, after `/brd-interview`'s clause: "`/brd-proposal` reads every slice's, and `product-workflows:proposal-reviewer`'s check 9 with it, only as `<default-ref>` holds it, from the run's landed copy (§5 rule 2);". §5 rule 2, on `/product-workflows:brd-proposal`: "the root `coverage-ledger.md`" gains "and every slice's". Regenerate; search `scripts/selftests/` for each sentence: none holds one on the base.
  §5 rule 2's next sentence, on `/brd-proposal`'s walk, gains ", the walk its figures too, and its Phase 6 the earlier `prd.md` that record names, by its id".
- [x] **Step 5: Counts.** "De-duplication" and "de-duplication" in the format 3 to 0; "rather than one per slice" 1 to 0; "four classes" 1 to 0 there; "the customer's own — because" 1 to 0. Read §14 end to end against both worked examples: every figure and every count of it follows from the text alone.
- [x] **Step 6: Checks, then commit**: `docs(proposal-format): the umbrella in six rules (P10-1 to 6, 15, CE2-1)`.

### Task 11: `/brd-proposal`, from its start to the record (P10-6, 7, 17's second half, 20, 25)

**Files:** Modify `commands/brd-proposal.md`: the opening's list of inputs, *Ending early* (one clause), Phases 0 to 3 and 5.

**Interfaces:** Takes `figures` with `--ref` (Task 1), §14 (Task 10), §4.1's last paragraph (Task 7). Gives Task 12 the included set, never empty, and each line's figures.

- [x] **Step 1: The opening**: "It prices nothing itself" becomes "It prices no slice itself"; "the slice proposals, the root ledger and the profile" becomes "the slice proposals, the coverage ledgers and the profile". Phase 1: "a de-duplication flag the operator resolved against the obvious reading" becomes "a group of shared work the operator ruled on against the obvious reading". The stop's sentence in Phase 2: "a proposal's currency cannot be decided without the record script" becomes "without the plugin's scripts this run can neither tell what is current nor add a figure up".
- [x] **Step 2: Phase 2, what is present.** "whether `proposal.md` and `proposal-brief.md` are present" becomes "whether `<default-ref>` holds its `proposal.md` — `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" ls-tree --name-only "<default-ref>" -- "./<slice>/proposal.md" 2>/dev/null` prints it — or only the working tree does". A slice whose proposal a teammate merged and this checkout lacks is priced. In the paragraph on whether the umbrella is current, "its `proposal.md` changed is a slice re-priced since" gains ", its `coverage-ledger.md` changed is a requirement decided since, or added, an umbrella written before the ledgers were counted".
- [x] **Step 3: Phase 3, before the table:**

  > **Read each slice's figures first.** For each slice holding a `proposal.md`:
  >
  > ```bash
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/proposal-record.py" figures --specs "$SPECS_PATH" --proposal "$SPECS_PATH/<slice>/proposal.md" --ref "<default-ref>"
  > ```
  >
  > Any non-zero exit stops the run with `BRD_PROPOSAL_RECORD_FAILED` (Phase 2). Where `unread` names `proposal`, the default branch holds none, and the slice is on the row for a time that cannot be ordered, below.

  "Six states — two with no `proposal.md` and four with one, so every slice is in exactly one — and the recommendation each one computes to:" becomes "A slice is in the first of these states that fits, *no `proposal.md`* meaning none on `<default-ref>` and none in the working tree; on a specs tree that is no git repository the files as they stand are what `<default-ref>` holds:". The table opens with three rows in place of today's first two, and one after them:

  | Slice state | Recommendation |
  |---|---|
  | no `proposal.md`, and `<default-ref>` holds no `prd.md` for it | **Exclude, and disclose.** It cannot be priced yet. Print what it needs first: where the working tree holds a `prd.md`, that it be finished and merged; else the `<remedy>` for this folder, from the table of remedies of `${CLAUDE_PLUGIN_ROOT}/commands/prd-proposal.md` Phase 0 step 5, whose first column is *The resolved folder*, read in that file and never from memory |
  | no `proposal.md`, and the slice grades tier ≥ 2 | *(stays)* |
  | no `proposal.md`, and the slice grades tier 1 | *(stays)* |
  | `proposal.md` present on `<default-ref>`, its `working_copy` anything but `current`, and `readable` false or `mismatches` not empty, whatever its currency | **Re-price it.** Print each entry of `unread` and `mismatches`. Its line cannot be read, or would carry a wrong figure to the customer; where only the form is at fault, a hand edit that is merged does too (§4.1) |

  The *Land it* row's first cell, "`proposal.md` present and stale at `<default-ref>`, and its `working_copy` `current` — re-priced, and not landed", becomes "`proposal.md` present and stale, unreadable or holding a figure that disagrees at `<default-ref>`, and its `working_copy` `current` — re-priced, or put right by hand, and not landed".

- [x] **Step 4: Phase 3, the arrays.** For the *Re-price it* row:

  ```
  choices: ["Re-price it first — /product-workflows:prd-proposal <SLICE-KEY>, then re-run the umbrella", "Exclude it, and disclose the exclusion in the coverage statement"]
  ```

  On the *Land it* row, where the merged copy is unreadable or holds a figure that disagrees, nothing can be included as it stands, so in place of that row's three options (no slice whose merged copy is missing reaches this row before Task 8, which gives it the same array):

  ```
  choices: ["Land it first — merge the handoff of <SLICE-KEY>'s proposal, then re-run the umbrella", "Exclude it, and disclose the exclusion in the coverage statement"]
  ```

  For a slice with no `prd.md`:

  ```
  choices: ["End the run — <SLICE-KEY> needs what is named above first", "Exclude it, and disclose the exclusion in the coverage statement"]
  ```

  The array for a slice holding no `proposal.md` stays, for "the second and third rows". "**"Price the slice first", "Re-price it first" and "Land it first" all end the run**, on one path. They are the three answers in this walk that are not membership decisions" becomes "**Every answer that ends the run does so on one path**: *Price the slice first*, *Re-price it first*, *Land it first* and *End the run*. None is a membership decision"; the sentence says too that the end names what each slice without a merged PRD needs first. The count "the three run-ending answers", the Final report's list of them and *Ending early*'s follow, the last with Step 9.
- [x] **Step 5: Phase 3, what is said where (P10-25).** "**every exclusion, and every inclusion taken against the walk's recommendation, is named in the final report and enumerated in the coverage statement** (Phase 7)" becomes "**every exclusion is named in the final report and in the coverage statement** (Phase 7); an inclusion taken against the walk's recommendation is named in the final report alone, and the document says beside that slice's line which of its inputs moved since it was priced (§14 rule 1)".
- [x] **Step 6: Phase 3 ends with rule 6:**

  > **Where the walk leaves no slice included, stop** (§14 rule 6), the landed copies' directory removed first. A walk that an answer ending the run has ended takes that end; this stop is for one whose every answer left a slice out:
  >
  > ```
  > BRD_PROPOSAL_NO_SLICE_INCLUDED: every slice of <BRD-KEY> is left out, so there is no programme to price. This run wrote no umbrella.
  >   <SLICE-KEY> — <what it needs, as the walk printed it>
  > Re-run once a slice has a proposal on <default> that this command can read. Ignored, every /brd-proposal run on this BRD stops here.
  > ```
  >
  > One line for each slice. It is a user halt, so `emit-block` does not fire.
- [x] **Step 7: Phase 5.** The list of reads becomes "each included slice's `proposal.md` and `prd.md` (Phases 6 and 7), the container's own defect sources (Phase 6 step 3), the root ledger and every slice's (Phases 6 and 7)", "save the earlier `prd.md` Phase 6 step 1 names". The line for `differs` gains, for a path of an excluded slice other than its `coverage-ledger.md`: "`Landed copy: <path> differs from the default branch's copy — that slice is left out, so neither is rolled up`". "`--included ""` where it included none — and" goes. The record's file goes into the landed copies' directory, as in `/prd-proposal` Phase 2 (Task 3 Step 2). The *Present* bullet of the profile gains: "A role marked `part_time` with no `share`, and an `id` the tables cannot hold, are asked for first, as `/product-workflows:prd-proposal` Phase 2 says." The paragraph on a correction gains: "**Any change to the profile**, a `share` added among them, makes every proposal priced under the old one read as stale (§15.1): say so, naming the field."
- [x] **Step 8: P10-7.** After "Phase 8 stamps that file and Phase 10 re-stamps it." add: "**A slice left out whose `brd-link.md` `land` listed under `not_landed` has no line in the record**: it was carved here and never merged. Phases 8 and 10 leave it out of `stamp`'s `--excluded`, which refuses a name the record does not hold, and the final report names it."
- [x] **Step 9, done in Task 19: for the holder of these two passages, with the words in `$F/fix/PT-texts3-report.md`: Phase 13's list of stops** gains `BRD_PROPOSAL_NO_SLICE_INCLUDED`. *Ending early* gains, after "Phase 5's `BRD_PROPOSAL_NEEDS_PROFILE`,": "Phase 3's and Phase 6's `BRD_PROPOSAL_NO_SLICE_INCLUDED`,", and its "Phase 3's "Price the slice first", "Re-price it first" and "Land it first"" the fourth answer. That paragraph is held by the other session: ask first.
- [x] **Step 10: Trace** on the worked example's BRD in scratch, the script's part run and the rest by the text: all three current: no question at all, three lines as printed there. C's drivers' or tier's form unreadable: the *Re-price it* row, two options; excluded: A and B go on. C with no `prd.md`: what `/prd-proposal`'s table says, and *Price the slice first* nowhere. All three left out: the new stop, no directory left, nothing written. A fourth slice carved and not merged, left out: Phase 8 stamps, and the report names it. A slice priced and merged by a teammate, the checkout behind: its line is read. The second example: S3 on the *Land it* row, with three options, and included it is 40 hours; S4 and S5 left out, the second with what it needs first. October's, priced again and not merged: *Land it*, with two options, and never *Re-price it*. A proposal only the checkout holds: the row for a time that cannot be ordered, as today. One slice answered *Price the slice first* and the others left out: that answer's end, not the stop.
- [x] **Step 11: Checks, then commit**: `feat(brd-proposal): the walk reads each slice's figures, and a programme with no slice has no proposal (P10-6, 7, 17, 20, 25)`.

### Task 12: `/brd-proposal`, the roll-up and the two documents (rules 1 to 5; P10-1 to 5, 15, CE2-1)

**Files:** Modify `commands/brd-proposal.md` Phases 6 to 9.

**Interfaces:** Takes Tasks 9, 10, 11. Gives Task 13 the tables, the list of shared work and the counts to review and report.

- [x] **Step 1: The title and the head** of Phase 6: "## Phase 6 — The roll-up", in the diagram of the page too; "the umbrella's row set, **how §7's two always-present packages …**, the three adjustments, the tier rule, the range rule and the de-duplication check with its disclosed limit. This phase performs all of them" becomes "the umbrella's six rules, its tables, the tier rule and the range rule. This phase performs them".

  The head of the phase then opens the anchor before any id is given (P10-11):

  > **Open the anchor first**, on a revision: the `proposal.md` Phase 0 step 5 noted, read from the folder. **Keep its ids** (§3): a package of the umbrella's own that is still there keeps its `[WP#n]`, a new one takes the next number after the highest the anchor holds, one marked `Withdrawn` counted, and one that is gone stays in its tables as `Withdrawn` with the cause (§4.1). What moved since is what Phase 2's `check` of the umbrella listed.
- [x] **Step 2: Step 1** becomes:

  > 1. **The slices' lines** (§14 rule 1) — one for each included slice, copied from what `figures` prints for its landed `proposal.md`, §4.1's decimal added, never worked out or rounded again:
  >
  > ```bash
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/proposal-record.py" figures --proposal "<the directory>/<slice-dir>/proposal.md"
  > ```
  >
  > `<the directory>` is the landed copies', or the BRD folder on a specs tree that is no git repository. The walk has read the same figures. Where `readable` is false or a figure disagrees here all the same, because the default branch moved since, **it is not this phase's to settle**: excluding the slice here would reverse the membership decision Phase 3 reserved to the operator and would reach the coverage statement Phase 7 computes, so put the two outcomes to them, quoting the entries:
  > `choices: ["Exclude it, and disclose the exclusion in the coverage statement", "End the run — re-price it with /product-workflows:prd-proposal <SLICE-KEY>, then re-run the umbrella"]`
  > The second answer ends the run on the same path Phase 3's run-ending answers take: finish nothing, write no artifact, name the slice in the report. The first is an exclusion like any other, and Phase 3's rule applies to it unchanged — it is named in the final report and in the coverage statement, together with the reason it was excluded here rather than in the walk. Where it leaves no slice included, stop with `BRD_PROPOSAL_NO_SLICE_INCLUDED` (Phase 3).
  >
  > **Beside a line whose slice Phase 2 found stale, note which inputs moved** (§14 rule 1). **Then see, whatever a slice's currency, whether its line still holds hours for a requirement that slice no longer builds as it was priced.** Take each row its landed `coverage-ledger.md` (read as Phase 7 reads it) reads `rejected`, in either spelling (`${CLAUDE_PLUGIN_ROOT}/references/coverage-ledger-format.md` §3), `deferred-to`, `superseded-by` or `covered-by`, and each it reads `covered-here` that the container's landed ledger does not give to that slice; and, where Phase 2's `check` of that slice lists `prd.md` under `changed` or `removed`, each other row it reads `covered-here` that §14 rule 2 does not count as priced. Read the `prd.md` its proposal priced: the landed copy, or, where Phase 2's `check` of that slice lists `prd.md` under `changed` or `removed`, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" cat-file blob "<id>" 2>/dev/null`, `<id>` standing beside `prd.md` in that proposal's record. Where a live story's `Traces to:` line there carries the row, and that slice's proposal prices that story (§14 rule 2), the requirement was priced before it went, and the note under the table names it, by id and words, says what became of it, and that its hours are still in the line. Where no story there carries it, there is nothing to note. **Where that `check` lists `prd.md` under `changed` or `removed`, see each story by itself too**: one live in the PRD the proposal priced, and marked `Withdrawn` or `Superseded by` in the landed one or no longer in it, that the proposal prices and that no note above covers. The note names it, by id and words, with the story that replaced it where one did, and says that its hours are still in the line. Where that ledger cannot be read, the PRD the proposal priced holds no `Traces to:` line, the proposal carries no record, or git no longer holds the blob, the note says of that slice, once, that this could not be told.
  >
  > Print each note. Where the container's ledger is landed and holds no row that reads `unallocated` while an included slice's reads `covered-here`, and an included slice has no requirement of the container's that counts as priced (§14 rule 2), ask:
  > `choices: ["Keep it — its hours stay in the total, with the notes", "Exclude it, and disclose the exclusion in the coverage statement"]`
  > The second is an exclusion as above.

- [x] **Step 3: Steps 2 and 4.** Step 2 becomes:

  > 2. **The umbrella's own work packages** — §14 rule 3's, in its order: running the programme, the discovery and design across the slices, joining them, and testing them together with one release across them, each saying what it rests on. Give each its `[WP#n]` in the umbrella's own contiguous series (§3), an anchor's own ids kept, and a grade with its reason (§6), and no `[ED#n]`. **None of them prices what a slice's line holds**: a slice's own discovery, test and release stay there. **A discovery-and-design package is present here as it is in every proposal** (§7), and rendering §4 section 6 without one is the defect this step exists to prevent.

  In step 3 "priced inside its row" reads "line", and in step 7 "inside that slice's row". Step 7 gains: "A package of 0 hours takes no question; its gate names what would give it hours, which with one included slice is the pricing of a second." Step 4 becomes:

  > 4. **Shared work** (§14 rule 4). Set the included slices' package rows and driver rows side by side, from their landed proposals, and find each piece of work that two or more of them seem to build, by what the rows say and never by their numbers: `[CG#3]` in two slices is two findings. A record two of them cite by its qualified form, `<BRD-KEY>/<id>`, comes first, and with it a requirement step 1 found priced in one slice that another included slice prices too. On a revision take a ruling the anchor lists wherever §14 rule 4 lets it stand, and print each one taken over, saying that `--redo` asks about it again. For each group left, ask once, quoting its rows whole with their hours, and saying what each answer takes off and what a ruling already given takes off the same package:
  > `choices: ["Separate pieces of work — keep all", "One piece of work — count it once; the umbrella names what comes off", "Partly the same (you'll be prompted for the hours and the reason)"]`
  > The hours are typed as §4.1 writes a figure; 0, and hours above the smallest row's, are asked for again. Of two rows with equal hours the first slice's stays.
  >
  > **No row gives up more than it holds**: where two groups together would take more off one package, or off one driver's part of it, than its hours, name the package, its hours and both groups, and ask which ruling stands, with one such option for each group that meets there:
  > `choices: ["<the first piece of work> comes off this package — the other group takes nothing off it", "<the second piece of work> comes off this package — the other group takes nothing off it"]`
  > What takes nothing off for that reason is listed as giving way (§14 rule 4).
  >
  > Then take the lines from the script, one call for each slice something comes off, with one `--deduct` for each line, and copy them, §4.1's decimal added:
  >
  > ```bash
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/proposal-record.py" figures --proposal "<the directory>/<slice-dir>/proposal.md" --deduct '[WP#n]=<hours>' [--deduct '[WP#n]=<hours>']...
  > ```
  >
  > Hours of a *Partly the same* that it calls too few to divide are asked for again; any other non-zero exit stops the run with `BRD_PROPOSAL_RECORD_FAILED` (Phase 2). Where no group is found, the document says that the run looked and found none.
- [x] **Step 4:** taken up in Step 3; step 5 opens "**Sequencing** (§14)." and reads the landed `prd.md`.
- [x] **Step 5: Steps 8 and 9.** Step 8: "**Add it up** (§14 rule 5): its five tables, each total the sum of the figures as printed (§4.1), worked out with `decimal`. The ranges are summed, and stated as summed." Step 9 stands as Task 4a left it, "against the prior revision Phase 0 noted" reading "against the anchor"; a figure that moved because a slice was re-priced has the class the slice's own changelog gives it; `--redo` frees the rulings on shared work as well; and its last clause "listed as `worked out again by <the vendor>, which held the earlier figure to be wrong`". **A prior umbrella of an earlier release** (§4.1) needs one paragraph there: "It holds drivers of its own, a check of finding ids and a coverage proportion. Its `[WP#n]` go on. Its `[ED#n]` are gone with a row of the changelog that says the slices' largest drivers stand in their place. Where it called a requirement priced that this run counts otherwise, or priced one release campaign over the slices' own, that is a statement withdrawn: a **correction** (§12), in the customer's words."
- [x] **Step 6: Phase 7**, titled "## Phase 7 — Coverage from the ledgers", its first paragraph and the second become:

  > Execute §14 rule 2 over the landed ledgers (Phase 5). Read the container's rows, then each named slice's:
  >
  > ```bash
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/split-rows.py" rows --brd "<the directory>" --ledger-only
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/split-rows.py" rows --brd "<the directory>/<slice-dir>" --ledger-only
  > ```
  >
  > `<the directory>` is Phase 6 step 1's, and `<slice-dir>` the slice whose `brd-link.md` asserts the key the row names (Phase 2); a key that none asserts, or two, is *not readable*. An exit of 2 is a ledger the script cannot split: read that file as it stands (`${CLAUDE_PLUGIN_ROOT}/references/brd-format.md` §2.3), and count what cannot be read there as *not readable*. Any other non-zero exit stops the run with `BRD_PROPOSAL_RECORD_FAILED` (Phase 2).
  >
  > For each `covered-here` row of an included slice, see that its landed `prd.md` holds it, with `grep -nE '^[[:space:]]*Traces to:'` once for each PRD and `grep -nF '[BR#n]'` for each row, on `<the directory>/<slice-dir>/prd.md`. A range on a `Traces to:` line names each row in it. These count for nothing: a line under a story that a line of its own marks `Withdrawn` or `Superseded by`; a question whose box is ticked; and an id in a question that stands elsewhere than where §14 rule 2 says. Where a story carries the row, see whether that slice's proposal prices it: `grep -nF` for the id of each story that carries the row, on `<the directory>/<slice-dir>/proposal.md`, each hit read in section 21 first, then in section 20 (§14 rule 2); where section 21 has none, it is read whole for a range or a criterion that names the story.
  >
  > **Which slices are included is this run's own input to that**: the list as Phase 3 and Phase 6 step 1 left it, the one `--excluded` passes to Phase 8's `stamp`. Check that the seven counts add up to N before writing them. Report the counts beside the statement, and each row counted *not yet placed* though its slice's ledger reads `covered-here`, by id: the slice's PRD and its ledger disagree. `/product-workflows:update-prd` on that slice brings the requirement into the PRD; the ledger's row moves only by a decision of the customer's that `/product-workflows:brd-reconcile` takes in.
  >
  > **Where the container's ledger holds `unallocated` rows that an included slice's reads `covered-here`**, say so in the report first, by id: `/product-workflows:brd-split <BRD-KEY>` places them, and until then the statement counts them as not yet placed.

  The remedy is not `/brd-split`, as the reviewed text had it: no walk of its moves a row that reads `covered-here`.

  The last paragraph, on a folder with no landed root ledger, stays: "the document claims no proportion" reads "no count".
- [x] **Step 7: Phase 8.** "the row set, its own umbrella `[WP#n]`s and `[ED#n]`s" becomes "the slices' lines with their notes, its own `[WP#n]`s, what comes off, the list of shared work". The bullet on section 15: "the de-duplication limit (§14)" becomes "what §14 rule 4 cannot find". The bullet on section 21 becomes "**Section 21 holds the coverage statement** (Phase 7) and cites a requirement with its words, in the form its source carries (§11)." After it, "**Both artifacts are written for the customer** (§11): no command, no `§`, none of the plugin's own words for its steps." `stamp`'s paragraph takes Task 11 Step 8's exception.
- [x] **Step 8: Phase 9** gains: "Its first section gives the four rows of the table *Programme* — the slices, the programme's own packages, what comes off and the total, that total with its Low and High, called a credible range and no ceiling — and then argues from section 4's lines: what the slices take at face value, what their drivers add, and each slice's largest."
- [x] **Step 9: Trace both worked examples by hand from the shipped text**: the first in both walks, every table, 315 hours (226.2 to 487.7) and 247 (199.9 to 347.3), 13 requirements in both; the second, 185 hours (150.9 to 253.3) and 10 requirements. Each row of *A requirement withdrawn after its slice was priced*: its note, its counts and the same 185. Then:

  | State | Must happen |
  |---|---|
  | A and B both cite `[CG#3]`, about different things | no question about it |
  | the operator answers *Separate pieces* on the duplicate check | nothing comes off it; 329 hours; the group listed as kept |
  | a third slice holds the same check in 10 hours | one question; 14 and 10 come off, 18 stays |
  | 20 hours typed at *Partly the same*, the smaller row 14 | asked again |
  | *Two groups over one package*: 21 and 6 hours off ACME-9-02/[WP#3], which holds 21 | one question more; 314 hours or 329, never 308; the other group listed, `Gives way to …` |
  | a ledger row reads `rejected: [DEF#7]` since, the priced PRD tracing it | counted as withdrawn; a note under the line, its hours still in the total |
  | the same with `rejected: ZETA-4-02/[CD#9]` | the same |
  | a slice priced again and not merged, included as it stands | the merged revision's line; the statement and the total of that revision |
  | a revision of an umbrella whose slices are the same | its [WP#1] to [WP#4] kept, whether question B is answered or not |
  | a re-run, no row of either group changed | no question; the same total |
  | the same, B re-priced, its check now 16 hours | that group asked again; the other not. A ruling of *partly the same* is taken over with its hours and its reason |
  | [BR#4] named `not in this PRD`, no story carrying it | *not yet placed*, with the reason and its words; in the report too |
  | a story carries [BR#4], and such a line leaves a part of it out | priced, the part named under it |
  | [BR#4] on no line at all of a PRD with `Traces to:` lines | *not yet placed*, *its slice's PRD does not hold it* |
  | [BR#4] named by an open question alone, no story carrying it | *not priced*, the question its reason: no hours stand for it |
  | [US#2] mapped to a package, and section 20 leaves out the paging of its list | priced, the part named under it |
  | [BR#6] of the second example `deferred-to: ZETA-4-01` since it was priced | deferred; the note says that its hours are still in the line |
  | ZETA-4-03's priced PRD traces [BR#5] too, which the container gives to ZETA-4-02 | priced, once; the note under ZETA-4-03, and the two rows proposed as one piece of work |
  | one slice included | the design across slices, the joining and the common release at 0 hours, saying so: its own release is in its line |
  | [BR#5] traced by [US#2] alone, which ACME-9-02's section 20 names: `the bank's interface is not described yet` | *not priced*, with its words and that reason; 4 priced, 1 not priced, still 13; the total stays 315, since no hours were in it |
  | [BR#8] carried by two stories, one of them in that section 20 | priced, the part named under it |
  | [BR#5], left unpriced so, and then withdrawn by the customer | withdrawn, and no note: none of its hours are in the line |
  | HARB-7 of the review, 197 hours, 159.1 to 272.8: [BR#5]'s story was put in another's place since its slice was priced | *not priced*, `its wording has changed since its slice was priced`; the note says that its hours are still in the line |
  | [BR#10]'s story withdrawn in the PRD alone | *not yet placed*, `its slice's PRD does not hold it`; the same note |
  | [BR#11] carried by a story, a question on it still open | priced, the question given under it |
  | the slice with the largest row of a group left out this time, a ruling of 9 hours on record | not taken over: 136 hours. Taken over it gives 127, on which `figures` is clean |
  | an edit leaves a line under the record | `figures` cannot run; after `stamp` it does, clean |
  | a slice none of whose requirements counts as priced, such as ZETA-4-03 | asked whether to keep it |
  | the October BRD, slice 1 included, slice 2 without a PRD | 8 priced, each on a story's `Traces to:` line and in its proposal's section 21; 0 not priced; 3 withdrawn or rejected; 0 deferred; 8 in a slice left out; 0 not yet placed; 0 not readable: 19 |

  329 = 315 + 14.
- [x] **Step 10: Counts** in the command: "de-duplication" 7 to 4, Task 11 having taken one and Phase 13 and the Final report being Task 13's; "adjustment" re-read each; "who wrote those identifiers" 1 to 0; "four classes" 1 to 0. Checks, then commit: `feat(brd-proposal): a programme's total counts work once, and says of each requirement what became of it (P10-1 to 5, 15, CE2-1)`.

### Task 13: `/brd-proposal` from its review to the report, and the reviewer

**Files:** Modify `commands/brd-proposal.md` Phases 10 to 13, the Final report and the frontmatter's `description`; `agents/proposal-reviewer.md` checks 1, 2, 3, 7, 9, the output's lines and the hard rule on check 9.

**Interfaces:** Takes Tasks 3 (the pre-lint's text), 4a (the anchor line), 6 (the scan), 12.

- [x] **Step 1: Phase 10.** Step 1: "over the umbrella's own `[WP#n]` and `[ED#n]` series" becomes "over the umbrella's own `[WP#n]` series, a `<SLICE-KEY>/[ED#n]` being that slice's"; then:

  > **The tables are added up here too** (§14 rule 5):
  >
  > ```bash
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/proposal-record.py" figures --umbrella --proposal "<the resolved folder's absolute path>/proposal.md" --slices "<the directory>"
  > ```
  >
  > `<the directory>` is Phase 6 step 1's. An entry of `unread` is a table that is not in its form: write it so. An entry of `mismatches` is put right in this order, and the script run again after each step, until both lists are empty:
  >
  > - **An entry in column *Slice*** is settled by the run's own list of slices, as Phase 3 and Phase 6 step 1 left it, and never by the record alone. A slice on the list gets the line a table lacks, one that is not loses its lines, and where the tables follow the list and the record does not, the record is stamped again with the right `--excluded` and no line is touched. Where the script says that no line can be held to a slice, see first that `<the directory>` is the one Phase 5 landed, and whole; where it is, this document is not at fault, and the slice takes the two outcomes of Phase 6 step 1, the entry quoted, an exclusion there taking the run back to that step; on *End the run* the `proposal.md` and the archived revision stay, uncommitted, and the report says so in place of its sentence that none was written.
  > - **A line of the slices' table, or of the baselines, is never put right here**: it is copied again from what `figures` prints for that slice, *Hours by grade*, *Drivers* and *Largest driver* with it. A role a slice carries and the tables have no column for gets its column in all of them.
  > - **A deduction** whose *From* names no slice or no live package, or whose hours its other figures do not bear out, takes what its ruling names, its figures from `--deduct` again. Deductions above a slice's line, or above what a package holds, are first held to the list of shared work: a line that is no ruling's own goes, and where two rulings meet there, the question is which stands (Phase 6 step 4). Where *Less shared work* takes hours off and no table of deductions was read, the table is written in its form, each line from `--deduct`, and the row is 0 only where no ruling takes anything off.
  > - **The umbrella's own packages and every total**: a figure is put right in the total, never in a cell it adds up; a Low, a High, a range or a tier that is not what the figures it rests on give takes the `computed` one, §4.1's decimal added; an entry that names a row comes before a `Total`, and the table *Programme* last. An entry whose `computed` is null gives no figure to copy, and its `what` says which two things disagree.
  >
  > An entry of `deviations` needs its reason in section 7, and one that is `narrower_than_allowed` is graded lower or widened, save a High package whose reason says that it is time-boxed. A figure put right is put right wherever either artifact repeats it. This is no advisory finding: **the run does not go on to the review, nor hand off, while either list holds an entry.** The call failing — any non-zero exit — stops the run with `BRD_PROPOSAL_RECORD_FAILED` (Phase 2).

  then Task 6 Step 5's scan, word for word. The paragraph after the last edit takes `figures` too, after the `stamp`, since it reads the record, and `stamp` again where it put a figure right. Step 2's list of what differs on an umbrella goes: "a check that reads an umbrella otherwise says so itself, and the agent's hard rule on check 9 names each such place (§14)". `Anchor revision:` stands as Task 4a left it.
- [x] **Step 2: Phase 11.** Its first paragraph ends "On a specs tree that is no git repository neither phase made one: there, remove the record file Phase 5 made, `command rm -f -- "<the path it printed>"`." `body_facts`: "every named adjustment and what it came to; the coverage proportion and the count of requirements left unpriced" becomes "the slices' total, the programme's own hours and what came off, with each group of shared work; the seven coverage counts". Phase 12: "no slice excluded, none stale but those to land" becomes "no slice left out that holds a merged `prd.md`, none stale or unreadable but those to land", and after it: "A slice without a merged `prd.md` is none for this option: print beside the array what it needs first, as the walk did." *Context hygiene* names the lines, the rulings and the counts. **Phase 13 is its holder's, with the words in `$F/fix/PT-texts3-report.md`:** its key events: "de-duplication flags and how the operator resolved them" becomes "each group of shared work and its ruling"; its follow-ups: "every de-duplication flag the operator left as two pieces of work against the run's own reading" becomes "every row Phase 7 found taken on by a slice whose PRD leaves it out".
- [x] **Step 3: The Final report.** From "the row set's totals" to "with the enumeration itself in §4's coverage statement" becomes: "the slices' lines and their total, the programme's own packages, what came off, and **the programme's expected hours with its summed low and high** (hours, never money); every group of shared work with its ruling, those taken over from the prior revision apart, or that none was found; peak concurrency; that `figures` found nothing in disagreement on its last run, and each figure it had put right before; every inclusion taken against the walk's recommendation, each slice kept though no requirement of it counts as priced, and every note a line carries; **what the container-level defect sweep found** — every candidate confirmed and every one rejected, or that it found nothing, which is the ordinary outcome; **the seven coverage counts**, each row counted *not priced* with its reason, and each row whose slice's ledger and PRD disagree". It ends: "every slice left out, with what it needs first — for one that has not landed, the merge of its split". "that no proportion is claimed" reads "no count".
- [x] **Step 4: The reviewer.** *Inputs*: `Sources:` holds, on an umbrella, each slice's `coverage-ledger.md`, `proposal.md` and `prd.md` too. *Check 1* opens "On an umbrella (check 9's test) there is no `[ED#n]` to resolve: a `<SLICE-KEY>/[ED#n]` stands in that slice's `proposal.md` under `Sources:` with the hours the line gives, and an `[ED#n]` without a slice key, outside the changelog and section 21's key, is a **BLOCKER** (§14)." *Check 2*'s umbrella bullet becomes:

  > - *(Umbrella runs only — the same folder-kind test as check 9.)* Each line of the slices' table is the total row of that slice's landed proposal, figure for figure, with its hours by grade and its tier; no line gives a slice one grade as a whole. The programme's own packages price no work a slice's line holds: a discovery, test or release package that says it stands for the slices' own is a **BLOCKER**. Each deduction names its slice and package, and the deductions from one package together are no more than its hours, nor those from one driver's part of it more than that part. The deductions and the list of shared work answer each other: each ruling that takes hours off has one line for each package it names, with its hours, and each line is one ruling's; else a **BLOCKER**. A requirement a slice no longer builds as it was priced, and that a story of its `prd.md` under `Sources:` still carries has its note under the table. So has each story that section 21 of a slice's proposal maps to a package and its `prd.md` under `Sources:` marks `Withdrawn` or `Superseded by`, where the note under that slice's line names the PRD as moved, unless that line has a note on a requirement the story carries; a note without such a story is no finding, since the run read the PRD as it was priced. Every group of shared work the list holds has a ruling, and section 15 says what this reading cannot find (§14). An umbrella has no bridge: its table *Programme* stands in that place.

  *Check 3* gains: "An umbrella has no `[ED#n]` of its own (§14): those of one an earlier release wrote are gone with one row of the changelog, and are no lost id." *Check 7*: "the naive baseline, the largest driver's stated share" gains "or, on an umbrella, the slices' lines of section 4 and the four rows of its table *Programme*". *Check 9*: from "Read the root ledger under `Sources:`" to its end becomes:

  > Read the root ledger and every slice's under `Sources:`, and count each row by `${CLAUDE_PLUGIN_ROOT}/references/proposal-format.md` §14 rule 2, the included slices' `prd.md` and `proposal.md`, its sections 20 and 21, beside them, before you read the document's own counts. No script reads a requirement, so nobody else holds these counts. The seven counts, N, the number replaced by another, each requirement listed under its count with its words and its reason, each part named as left out, each question still open on a priced row, each slice left out named with what it needs, and the sentence on a requirement added in a review: each that differs from yours is a **BLOCKER**. A requirement a slice rejected, deferred, left out of its PRD or does not price, and the document calls priced, is the one this check exists for.

  *Check 10*'s list of sources gains `coverage-ledger.md`: an umbrella cites a `[BR#n]` as the ledger has it, and without that the check reads it as converted. The output's `9-Coverage` line stays. The hard rule on check 9: "three places in this file read a check differently on an umbrella" is counted again and names them: check 1's opening, check 2's last bullet, check 3's sentence on drivers, check 6's umbrella paragraph, check 7's clause and check 10's two paragraphs on a slice's live requirements and success measures; write "these places" and no number.
- [x] **Step 5: The `description`** of the command: "adds cross-slice effort no slice priced, flags work two slices priced from one finding, and takes peak concurrency from the schedule rather than summing FTE" becomes "adds the work across slices, asks about work two slices both priced, counts what became of every requirement, and lets a script add up the total".
- [x] **Step 6: Trace.** The umbrella of the worked example with [BR#3] called priced: check 9 blocks; so does one with [BR#5] called priced though ACME-9-02's section 20 leaves its one story unpriced, while `figures` finds nothing, since no table holds a requirement. With B's line reading 77.0 for 76.8: `figures` names that cell, printed 77.0, computed 76.8, and nothing else. C left out in Phase 6 and the record stamped without its mark: `figures` names C in `slices` and `baselines`; it is not on the run's list, so the record is stamped again and no line is touched: 247 hours, never 315. One ruling written down as two lines, 14 and 14: check 2. An `[ED#1]` without a key: check 1. An edit after the review that gives [WP#3] 20 hours for 18, BE 14 for 12: `figures` names its range and each sum it stands in, which follow to 317, 227.3 to 491.3. A slice's own error met here: named, never mended, as today.
- [x] **Step 7: Checks, then commit**: `feat(brd-proposal): the umbrella's review and report follow its six rules`.

### Task 14: What the neighbours say

**Files:** Modify `docs/commands/brd-proposal.md`; `docs/reference/proposal-format.md` *The programme umbrella*, *The risk the format cannot remove*, *Knowing when one is out of date*; `docs/README.md`, `plugins/product-workflows/README.md`, `docs/reference/references.md`, `docs/brd-workflow.md`, `docs/workflow.md`; `workflows-core`'s `references/next-phase-offer.md` (the *PM — effort proposals* lane) and its part; `.claude/rules/product-workflows.md`, the `/brd-proposal` line of the map.

- [x] **Step 1: The command's page.** *What it needs*, the bullet on the walk: a slice with no PRD is recommended for leaving out, with what it needs first; one whose tables the script cannot read, or in which a figure disagrees, for pricing again; where every slice is left out the run stops with `BRD_PROPOSAL_NO_SLICE_INCLUDED`. *What it produces*: "one row per included slice with that slice's hours, range, tier and confidence" → "one line for each included slice, as the script reads it from that slice's proposal: hours, range, hours by grade, tier"; the paragraph "**The roll-up is not a sum**" becomes:

  > **The total is the slices' lines, plus the work no slice holds, less what two slices both priced.** The programme's own packages are running it, the design across slices, joining them, testing them together and one release across them; each slice's own discovery, test and release stay in its line, and the document says so. For shared work the run reads the slices' packages side by side, quotes what seems to be the same and asks you: separate pieces, one, or partly the same. What comes off is a line of its own, and no package gives up more than it holds. A re-run asks again where a row has changed or a slice has joined or left the group, and with `--redo` about all of them. Where a requirement was withdrawn, deferred or given to another slice since its slice was priced, or a story of that slice changed or dropped, a note says that its hours are still in that slice's line. **Work that no slice's proposal names is not found**, and the document says that too. Peak concurrency comes from the programme's schedule, never from adding the slices' FTE figures, and ranges are summed and stated as summed.

  *It never asserts coverage* becomes: each requirement is followed into the slice that took it, and counted as priced, not priced, withdrawn or rejected, deferred, in a slice left out, not yet placed or not readable; each outside the first count is listed with its words and its reason, each priced one with any part left out or still open, and each slice left out is named. *Gates*: what the reviewer reads differently, as Task 13 has it. The example follows. One sentence on the question for each Low package (P10-27). *What it does not do*: "Its inputs are the slice proposals, the root ledger and the profile." becomes "Its inputs are the slice proposals, the coverage ledgers and the profile."
- [x] **Step 2: *Effort proposals*.** *The programme umbrella*'s three bullets say the same three things: the total, the lines, the counts. The limit: "The umbrella finds shared work by reading the slices' proposals side by side, so work that none of them names is not found, and the total then overstates." *Out of date*: an umbrella records each slice's coverage ledger too, "so one written by an earlier release reads as out of date once: its coverage was counted by the old rule".
- [x] **Step 3: The short ones.** `docs/README.md`: "one row per included slice, the cross-slice effort that exists in no slice, and coverage computed from the root ledger", and `plugins/product-workflows/README.md`: "one row per included slice, the cross-slice effort no slice holds, and coverage from the root ledger. Not a sum.", each → "one line for each included slice, the work across slices, work two slices share counted once, and what became of every requirement." `references.md` gains the tables a script adds up and the umbrella's six rules. The two workflow pages: "a slice stale or excluded — re-price it" → "a slice stale, unreadable or left out — price it", and the sentence in `brd-workflow.md` that says so in prose, with "one without a PRD is told what it needs first".
- [x] **Step 4: The lane** in `next-phase-offer.md`: "for each slice its readiness walk found stale or excluded" → "for each slice its readiness walk found stale or unreadable, or left out though it holds a merged `prd.md`". Regenerate the part.
- [x] **Step 5: The map line of `/brd-proposal`**: its pre-lint as Task 3 has `/prd-proposal`'s; "roll up (umbrella effort, de-duplication, peak concurrency) → coverage from the root ledger" becomes "the slices' lines by proposal-record.py figures → (shared work, one question for each group) → the total → coverage from the root ledger and every slice's"; "the readiness walk" gains "(BRD_PROPOSAL_NO_SLICE_INCLUDED where none is left)".
- [x] **Step 6: Sweep the subjects**, not the wording: shared work, coverage, the umbrella's drivers, the programme's total, `--redo`, over the counted scope, each hit read against §14. Over the whole scope, before Task 10 and after this one: `de-duplication`, in any case, 17 to 2, both in Phase 13 of the command, whose words are in the report; `three adjustments` 7 to 0; `one row per included slice` 8 to 0; `stale or excluded` 5 to 0.
- [x] **Step 7: `./scripts/check-docs.sh --root .`** and the mermaid gate on an archive copy, then commit: `docs(proposals): the pages, the lane and the map follow the six rules (P10-20, 27)`.

### Task 15: Which version the customer has, in `/brd-proposal` (P10-10) — question B answered yes on 2026-12-24

**Files:** `references/proposal-format.md` its opening, §1, §2, §14 rule 4, §15.3 and §15.5; `commands/brd-proposal.md` Phase 0 step 5, the end of Phase 2, the head of Phase 6 and its step 4, Phases 8 and 9, the Final report; `commands/prd-proposal.md` Phase 0's *Settle what this run revises*; the umbrella's page and `docs/reference/proposal-format.md`.

- [x] **Step 1: One question, stated once.** §2 of the format holds it, both arrays and what each answer means, and both commands take it from there: Task 4a Step 2's text, moved. `/prd-proposal` keeps the call and what its phases do with the anchor.
- [x] **Step 2: `/brd-proposal` asks at the head of Phase 6**, where the anchor is first needed, and not at Phase 3's: an answer of the walk can end the run, and its question would have been asked for nothing. It goes by `check` at the commit Phase 5's `land` printed, opens the anchor there, and Phases 8 and 9 take Task 4a's Step 5. Phase 0 step 5 notes only that a file is there.
- [x] **Step 3: Where the umbrella stands in git** is read off `working_copy`, by the same call, in place of the chain of git reads Phase 2 had. Where the checkout holds no umbrella and the default branch does, that one is compared; where the one on disk is not current and the merged one is, the merged one is. *Current* says too that a run cut off before its review leaves such a file.
- [x] **Step 4: What a person settled in a copy that is not the anchor.** An umbrella holds no hours they set, but their rulings on shared work: one such ruling is taken over nowhere, and the question on its group names it (§14 rule 4, Phase 6 step 4).
- [x] **Step 5: Trace**, with the commands as the text prints them: merged and the same on disk; a run cut off after Phase 8, over a merged umbrella and over none; an input moved since; gone from the checkout; edited by hand; an older draft beside a merged and current one; no git repository. The archive of *The one on the default branch* holds the merged bytes.
- [x] **Step 6: Checks, then commit**: `fix(brd-proposal): a new revision starts from what the customer has (P10-10)`.

### Batch 2 gate (the controller)

- [ ] As batch 1's: merge `origin/main`, the whole chain, exit 0.
- [ ] A reviewer walks both worked examples through `brd-proposal.md`, Phase 2 to the report, as shipped, and `figures --umbrella --slices` on what that gives.
- [ ] The same on the October BRD: 8 of 19 priced, three withdrawn.
- [ ] `brd-proposal.md` Phases 3 to 10 read end to end, not the diff.

---

### Task 16: The release files

**Files:** `CHANGELOG.md`, `plugin.json` of `product-workflows` and `workflows-core`, `.claude-plugin/marketplace.json`, `.claude/rules/plugin-updates-coupling.md`, `docs/superpowers/to-fix.md`, `docs/superpowers/to-test-on-real-project.md`, `docs/superpowers/verification/`.

- [ ] **Step 1: Versions.** A minor of `product-workflows`; of `workflows-core` a minor where 8a is in it, else a patch. The numbers are the controller's.
- [ ] **Step 2: Changelog**, in a user's words, first what asks something new of them: `/prd-proposal` shows you the hours once and lets you correct a package; it asks which version the customer has where your file is not the merged one; a part-time role in the profile needs its share, which `/brd-proposal` asks for too, and since that changes the profile, every proposal of the repository reads as out of date once. Then: a script adds up every table, and nothing is handed off while a figure disagrees; the programme's proposal no longer adds one release campaign over the slices' own, asks you about work two slices share, and says of each requirement what became of it. **Every programme proposal written before reads as out of date once: its coverage was counted by the old rule.** A slice proposal may have to be priced again where the script cannot read a table; the walk names the table. A proposal of a PRD whose Epics have specifications reads as out of date once. The builders' own lines for the changelog stand at the end of their reports, `$F/fix/PT-*-report.md`. **Every machine that shares a specs repository is updated before a proposal is priced there**: an older one reads as out of date every new programme proposal, and every new proposal of a PRD whose Epics have a specification. It says that the specification was removed, though it is still there. Priced again there, the proposal is back in the old form, and one that was at tier 4 through its Epics falls to a lower tier; the newer one then reads it as out of date in its turn, and the customer gets a revision each time. Where you see "removed" for a file that is there, update that machine and do not price again.
- [ ] **Step 3: The coupling bullet.** `product-workflows` and `workflows-core` together: beside an older core, the *PM — effort proposals* lane names a re-pricing for a slice without a PRD; nothing stops. **Every machine that shares a specs repository updates before a proposal is priced there**: an older `proposal-record.py` finds in a new record a slice's `coverage-ledger.md` or an Epic's `specification.md`, no input to it, and reads every such proposal as stale, the file under `removed` though it is there (run on 2026-12-24 for an Epic's `specification.md`). Run with the script of `9a7786e01` on a new umbrella: `current` false, `removed` naming each slice's `coverage-ledger.md`. An umbrella recorded before, read by the new script: `added`, the same files.
- [ ] **Step 4: `to-fix.md`**: what question A or B leaves open, and nothing else of P10.
- [ ] **Step 5: Live tests**: PROPOSAL-HOURS (a slice priced, one package corrected, then re-run); PROPOSAL-SENT (an abandoned draft beside a merged revision); PROPOSAL-TOTAL (a BRD of two slices that share a check: the question, the line that comes off, the total by hand); PROPOSAL-COVERAGE (a requirement withdrawn after its slice was priced, one left out of the PRD); PROPOSAL-OLD (October's proposal in the walk, then priced again).
- [ ] **Step 6: Gates as each batch's, then commit**: `release: product-workflows <v>, workflows-core <v>`. The verification record is written last.

### Task 17: The script counts what became of each requirement

**Files:** Modify `scripts/proposal-record.py`: a new command `coverage`, its docstring, its self-test. The texts that call it, Phase 6 step 1's note, Phases 7 and 10 of `commands/brd-proposal.md`, checks 2 and 9 of `agents/proposal-reviewer.md`, §15.3 of the format, the command's page and the map line, went in with Step 4.

**Interfaces:** Takes what `land` wrote (Task 9), the forms of §4.1 and the rules 1 and 2 of §14. Reads that directory and, by the id a slice's record holds, the `prd.md` its proposal priced; never the working tree, and no ref.

```
proposal-record.py coverage --specs <SPECS_PATH> --landed <dir> --brd-key <KEY> [--excluded <slice-dir>,…]
```

`--landed` is the directory `land` wrote, or the BRD folder on a specs tree that is no git repository. `--excluded` names the slices the run left out, as it does for `stamp`; every other slice there is included. It prints one JSON object:

| Field | What it is |
|---|---|
| `ledger`, `why` | `read`; `none` where the container holds no `coverage-ledger.md`, and the document claims no count; `unread`, `why` the cause, where its table cannot be split. In the last two `n`, `replaced` and `counts` are null and `rows` is empty |
| `n`, `replaced`, `counts` | N, the number replaced by another, and the seven counts by the names of §14, which add up to N |
| `undecided` | the ids that are in no count, since a file is not in the form the rule reads; the run settles each and adds it to N |
| `rows` | one for each row of the container's ledger, in its order: `id`, `text`; `disposition`, the word that settles it, and `slice`, the key of the slice it was looked up in, or null; `count`, one of the seven, `replaced`, or null with `why`; `reason`, a row of §14's table filled in; `stories`, each live story that carries it with the packages that price it; `parts`, what of it is left out, `{story, title, text, whole}`; `questions`, those still open on it; `loose`, each open question that holds its id elsewhere than at the end, for the run to read; `taken_on_by`, where the container reads `unallocated`, each included slice that reads `covered-here` |
| `slices` | one for each slice: `key`, `folder`, `title`, `included`; `traced`, false where its PRD holds no `Traces to:` line, so that *priced* means *taken on by it*; `priced`, how many requirements count as priced in it; `notes`, for its line; `untold`, why some of them could not be told, else null |

A note is of a requirement, `{id, text, now, stories}`: `now` the word that took it away, the slice's or the container's, `covered-here` where the PRD alone changed; `stories` those whose hours are in the line. Or of a story by itself, `{story, text, replaced_by}`.

| It cannot run, exit 2 | It ran, exit 0, and says so |
|---|---|
| `--specs` or `--landed` is no directory | a ledger, a `prd.md` or a proposal cannot be read: `why` on each row that rests on it |
| `--landed` holds no slice of the key; `--excluded` names a folder that is none, or every one | git no longer holds the `prd.md` a proposal priced, or its record names none: `untold` |
| git does not read the repository | |

**Left to the run:** whether a line under `parts` with `whole` false leaves out a part alone, as an older proposal may name the story whole there (the review's place 7: the script counts such a row as priced and gives the line); each `undecided` row; the words for the customer; what a slice left out needs first; the question where `priced` is 0. A proposal without the two headings of §4.1, or whose section 21 gives a package work in a line that is no row naming a story, is named with that line, and a row that rests on it is `undecided`.

- [x] **Step 1: The cases first.** HARB-7, 12 rows; both worked examples, the first in both walks; the October shape, 19 rows; the ten places of the review's section 3, one each; a ledger that cannot be split, the container's and a slice's; a PRD without `Traces to:` lines, and a slice whose PRD is gone; the story by itself, one that shares its row and one that carries none; a proposal in an older form; names with spaces, quotes and letters outside ASCII; CRLF; a tree that is no git repository; the refusals.
- [x] **Step 2: The command**, `split-rows.py`'s `rows` read for each ledger, `_hidden_in` and the hours table of `figures` for the rest.
- [x] **Step 3: Mutations**, 24, each failing the case that holds its rule. The self-test once, and once on a file system that does not tell capitals apart. Commit: `feat(proposal-record): coverage counts what became of each requirement, and names the hours still in a line`.
- [x] **Step 4: The texts**, in one commit: Phase 6 step 1, Phases 7, 10 and 11 and the Final report of the command; the reviewer's *Inputs*, checks 2 and 9; §14 rules 1 and 2 and §15.3 of the format; the page; the map line. The files hold them, and where Tasks 10, 12 and 13 quote rule 1, rule 2, the notes, Phase 7 or checks 2 and 9, this step has replaced what they quote. What §14 left open and decides a count or a note stands there now, one clause each. HARB-7 traced from the shipped text, up to the statement.
- [x] **Step 5: The review** (`$F/fix/PT-coverage-review.md`): a line of section 20 leaves a story out whole by its id and title; a question or a `Traces to` line in another form is named; a requirement whose priced PRD is lost is counted, in words for the customer; the output stands on lines; the document's slices are held to the script's.

### Task 18: `/prd-proposal` offers to stop where nothing has changed — question C answered yes on 2026-12-24

**Files:** `commands/prd-proposal.md` Phase 0 and the Final report; `references/proposal-format.md` its opening, §15.3 and §15.5; both pages; the map lines.

- [x] **Step 1: The offer**, before the question on the customer's version, since a run that stops needs no answer to it: `check` says whether the copy in the checkout is current, else whether the merged one is. The same array as the umbrella's, with *the proposal*. `--redo` and `--profile` skip it there, and here `--baseline` does too, which asks for a section the last run did not write.
- [x] **Step 2: Only where its tables add up** (`figures`). The umbrella's walk sends a slice whose tables do not to this command, current or not, and a stop recommended there would send the person round in a circle.
- [x] **Step 3: The stop** takes the emitter tail, as the umbrella's does, and removes the landed copies and a profile the run brought in. It stands before Phase 1, so the person is not asked about the model for a run that ends.
- [x] **Step 4: Trace**, sixteen states with the shipped script, two of them by the bytes of the tree before and after the stop.
- [x] **Step 5: Checks, then commit**: `feat(prd-proposal): it offers to stop where nothing has changed since the last proposal (question C)`.

### Task 19: *Ending early* and the end-of-run phases of both commands

**Files:** `commands/prd-proposal.md` *Ending early*, Phases 4 and 12; `commands/brd-proposal.md` *Ending early*, Phase 13, the report of a run Phase 6 ended.

- [x] **Step 1: Every stop, and every end that keeps its own route, named once.** `*_RECORD_FAILED` by what brings it and not by a list of phases, which had gone false twice; `BRD_PROPOSAL_NO_SLICE_INCLUDED`; the walk's *End the run*; Phase 6's *End the run* that Phase 10 can put again; `/prd-proposal`'s one end, its *Stop*; the stop the *Git reads* paragraph words, which neither named.
- [x] **Step 2: What an end leaves and what it removes**: the documents of a stop from the authoring phase on, which a later run finds and asks about; the landed copies, a profile the run brought in, and on a specs tree that is no git repository the record file.
- [x] **Step 3: Phases 12 and 13**: the stop in the list, the key events, the follow-ups.
- [x] **Step 4: Both paragraphs read against every phase**, then commit: `docs(proposals): Ending early and the end-of-run phases say what both commands do now`.

## Where each finding is closed

| Finding | Task | Finding | Task |
|---|---|---|---|
| P10-1 | 9, 10, 12, 13 | P10-16, question 34 | 5a, 5b |
| P10-2 | 10, 12, 13 | P10-17 | 8 (an open branch), 11 (landed, not checked out) |
| P10-3 | 1, 2, 10, 12 | P10-18 | 6 |
| P10-4 | 10, 12, 13 | P10-19, 22, 23 | 1, 2 |
| P10-5 | 1, 10, 12 | P10-20 | 11, 13, 14 |
| P10-6 | 9, 11, 12 | P10-21, 24 | 6 |
| P10-7 | 11, 12 | P10-25 | 11 |
| P10-8 | 4b (the line), 8 | P10-26 | 4b |
| P10-9 | 6, 13 | P10-27 | 3, 14 |
| P10-10, question 33 | 4a, 15 | P10-28 | 1 |
| P10-11 | 4a, 12 | P10-29 | 3, 11, 13 |
| P10-12 | 4a, 4b | | |
| P10-13, question 32 | 2, 3 | CE2-1 | 10, 12, 13 |
| P10-14 | 2, 3 | Minor 6 of LP3b | 6 |
| P10-15 | 6, 10, 12 | | |
