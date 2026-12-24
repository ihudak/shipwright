# The Price Proposals: Totals That Add Up, Batches 1 and 2 — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A script adds up every table of a price proposal before a customer sees it, and the programme's proposal says of each requirement what became of it.

**Architecture:** `proposal-record.py` learns `figures`, which reads tables of a fixed form and prints their totals and every figure that disagrees. Batch 1 fixes the form and runs it in `/prd-proposal`, and closes that command's other findings with it. Batch 2 writes the six rules of the umbrella into `/brd-proposal`, whose lines come from what `figures` prints for each slice.

**Tech Stack:** Markdown commands, agents and references that agents carry out in order; `proposal-record.py` (Python 3, standard library); the repository's own gates.

**Spec:** `docs/superpowers/specs/2026-12-24-proposal-totals-design.md`, revision 3, annex included, approved 2026-12-24 with its three questions as recommended. With it questions 32, 33 and 34 of `$F/decisions.md`, as recommended. Where this plan and the design differ, the design wins, save the rows of *Where the design is silent, or the tree says otherwise*.

**Findings:** `F=/home/ihudak/dev/ai-tools/ai-workflows-wt/full-review/.superpowers/sdd/2026-12-24-full-review`: `$F/findings/P10.md` as `$F/checks/CE2.md` amends it (the check wins), and Minor 6 of `$F/fix/LP3b-review.md`.

## Global Constraints

- **`. /tmp/claude-1000/s/169491817995/scratchpad/safe-env.sh` is the first line of every shell call**, save a `git commit` or `git merge` in the worktree, which is a call of its own without it.
- `$F/fix/implementer-contract.md` binds every task, reports and scratch rules included. No push, no subagents, no nested `claude`. `python3 -I -B`.
- **The base** is `85cc443a8`: `feat/brd-carry-1c` (`c92dc5d14`) merged into `feat/proposal-totals`. More of the demo batch lands before this is built. Every old text here is quoted by phrase and was counted in that tree; a builder whose count differs reads the passage again and says so.
- The smallest text that carries the rule. A rule is stated once, in `proposal-format.md`, and cited. No text says why it was changed.
- After each edit, re-read the whole paragraph and its neighbours. A sentence the edit makes false is part of the task.
- Count each retired phrase before and after, whitespace collapsed, over `plugins/`, `README.md`, `CLAUDE.md`, `.claude/rules/` and `docs/maintainers/`, changelogs left out.
- An array is presented word for word: two to four options, no authored *Other*, text asked for as `(you'll be prompted …)`.
- **Hours only.** No rate, no currency sign, no sum of money in either document, in the profile or in an example.
- A table cell on a page under `docs/` holds at most 200 characters.
- **The October proposal** is `/home/ihudak/dev/e2e-plan2/bookstore-specs/specifications/BRD-BOOK-2-*/PRD-BOOK-2-01-*/proposal.md`, in a real repository: read by its literal path, copied to scratch, never written.
- **Closed to this plan:** each command's start and its *Ending early* paragraph. One clause of `/brd-proposal`'s is needed (Task 11 Step 9); it is named to the session that holds the paragraph before that task starts, and goes into the report where that session has not freed it.
- **Checks for each task:** `/tmp/claude-1000/s/169491817995/scratchpad/gates.sh <worktree> check-docs citations`. A task that edits a `choices:` array or a page under `docs/` also runs `./scripts/check-docs.sh --root .` once, in the background. One that edits a reference under a `<!-- part: … -->` or `<!-- entry: … -->` marker first runs `python3 -I -B scripts/reference-parts.py generate` and commits the generated files. One that edits the script runs its `--selftest` once at the end, and the one case it is writing while it works.
- No release files before Task 16. Each commit message ends with the two lines the contract gives.

## Review Focus

1. **A half.** 45 hours at −15 % is 38.25, printed 38.3; Python's `round()` gives 38.2. Expect `decimal`, halves up, everywhere a figure is made or tested. (Tasks 1, 3, 9)
2. **A column whose exact total rounds otherwise.** Three Low packages print lows of 7.2, 16.0 and 8.3: the total is 31.5, though 57 × 0.55 is 31.35. Expect 31.5 to pass and 31.4 to be named. (Task 1)
3. **A requirement the slice's PRD leaves out with a reason**, while its ledger still reads `covered-here`. Expect it not to be counted as priced. (Task 12)
4. **Two slices that built the same check.** Expect the operator asked once, the smaller row taken off once, and nothing asked about the two release packages. (Task 12)
5. **The proposal of October.** Expect one row named as unreadable, its drivers' total, and nothing else. (Tasks 1, 7)
6. **A proposal edited after the review.** Expect the script run again, and no handoff while a figure disagrees. (Tasks 3, 13)

## Where the design is silent, or the tree says otherwise

| Point | Settled as, and why |
|---|---|
| **"Priced" is true where `/create-prd` has checked the row.** The check has landed on this branch, so the count is named *priced*. But that check lets a row stay out of the PRD: `- [ ] … — [BR#n], not in this PRD: <reason>`, while the ledger still reads `covered-here` | Such a row is counted as *not yet placed*, with its reason, and so is one that a PRD with `Traces to:` lines names nowhere. One that a story still carries in part is priced, with the part named. A PRD written before those lines was never checked: its rows count as priced, and the statement says of that slice that the word means *taken on by it* (Task 12). Without this the umbrella makes the false promise the design removes |
| **The programme's total has no table.** The design fixes three, and none holds the sum of the three | A fourth, `Programme`, of four rows; and a fifth for the slices' baselines and drivers, whose sum is the umbrella's baseline. They hold the two figures a customer compares, and otherwise no script reads either (Tasks 9, 10) |
| How `figures` knows an umbrella | By `--umbrella`, passed by the command. Told by its tables, an umbrella that lacks its first one would be read as a slice |
| A slice's own copy on the default branch | `figures` takes `--specs` and `--ref`, as `check` does, since Phase 3 lands no priced slice's proposal |
| Who works out a deduction's Low, High and roles | `figures --deduct '[WP#n]=<hours>'`, on that slice's proposal. It is five divisions and a remainder, and no reader checks them. It is an option of the one new command, not a second one |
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
| P10-29: the record's temporary file | It is written into the landed copies' directory, which every end of the run already removes, so no *Ending early* text changes |
| P10-2's qualified record, `<BRD-KEY>/<id>` | Offered first, as the design says; it is no longer the only thing found |

## Questions for the maintainer

No other task waits for either. Tasks 8 and 15 are built when the answer is there.

**A. What waits on an open branch (Task 8).** `phase-handoff.md` §3.7 lists the six commands that may read the branch gate's answer and go on where it says stop, and says that a caller that wants to adds itself there first. May `/brd-proposal` be added, to learn which slice proposals wait on an open pull request, and `/prd-proposal`, to find the shared profile on one? *Recommended: yes.* Otherwise both read only the `prd/` branches this clone already knows, so a proposal a colleague has pushed since the last fetch still counts as never written.

**B. The same question in `/brd-proposal` (Task 15).** Question 33 was answered for `/prd-proposal`. The programme's proposal has the same defect (P10-10 names both). May `/brd-proposal` ask too which version the customer has, where the file on disk is not the merged one? *Recommended: yes, and only then.* Until then it goes on taking the file on disk.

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
- The bridge: 14 (baseline) + 31 (drivers) + 75 (the rest) = 120.
- FTE: 7 ÷ 40 = 0.175, halves up 0.18; 21 ÷ 40 = 0.525, 0.53; 5 ÷ 40 = 0.125, 0.13. `round()` gives 0.17 and 0.12 for the first and the third.

**B, ACME-9-02 *Payment run*, tier 2.** Baseline 11. Drivers: [ED#1] *Copies of an invoice are paid twice today*, [WP#2] 14; [ED#2] *Two people approve*, [WP#3] 6, [WP#5] 2, 8 in all; [ED#3] `Withdrawn`; total 22.

| Package | Grade | TL | BE | QA | Expected | Low | High |
|---|---|---|---|---|---|---|---|
| [WP#1] Discovery and design | Medium | 8 | 4 | 3 | 15 | 12.0 | 21.0 |
| [WP#2] Payment run with the duplicate check | Medium | 5 | 27 | 6 | 38 | 30.4 | 53.2 |
| [WP#3] Approval | Medium | 2 | 14 | 5 | 21 | 16.8 | 29.4 |
| [WP#4] `Withdrawn` | | | | | | | |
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

"13 requirements, and 2 more replaced by another": 5 priced, 2 withdrawn or rejected, 2 deferred, 0 in a slice left out, 3 not yet placed, 1 not readable. 5 + 2 + 2 + 0 + 3 + 1 = 13. Read from the root alone, as today, eleven of the fifteen rows name an included slice and count as priced: the statement would say 11 of 15.

### The same programme with C left out

- Slices: TL 40, BE 121, QA 55, 216 hours, 98.3 + 76.8 = 175.1 to 169.5 + 134.4 = 303.9; High 45, Medium 171; tier 2.
- Own packages, estimated again for two slices, Medium at most: 14 (TL 14), 10 (TL 7, BE 3), 10 (TL 1, BE 7, QA 2), 11 (TL 2, BE 2, QA 7). TL 24, BE 12, QA 9, 45 hours. Low 11.2 + 8.0 + 8.0 + 8.8 = 36.0. High 19.6 + 14.0 + 14.0 + 15.4 = 63.0.
- Less the first group alone: 1.8, 10.0, 2.2, 14 hours, 11.2 to 19.6.
- **Total:** TL 62.2, BE 123.0, QA 61.8, **247 hours, 199.9 to 347.3.** Baseline 14 + 11 = 25.
- Coverage: 4 priced, 2 withdrawn or rejected, 2 deferred, 1 in a slice left out ([BR#9]), 3 not yet placed, 1 not readable: 13. [BR#10] stays *not yet placed*: the slice's word comes first.

### A band, each side by itself

| Grade, band | Expected answer |
|---|---|
| Medium, −10 % / +60 % | low side narrower than allowed (High's −15 %); high side wider, needs a reason |
| Medium, −15 % / +30 % | both sides allowed, both need a reason |
| Low, −20 % / +80 % | allowed, needs a reason; at −15 % it is not |
| High, −15 % / +25 % | high side below High's own floor: not allowed, unless the reason says the package is time-boxed |

## File Structure

| File (under `plugins/product-workflows/`, unless it opens with another plugin) | Task |
|---|---|
| `scripts/proposal-record.py` | 1, 5, 9 |
| `references/proposal-format.md` | 2, 4, 5, 6, 7, 10 |
| `agents/proposal-reviewer.md` | 2, 4, 5, 6, 13 |
| `commands/prd-proposal.md` | 3, 4, 5, 6, 7, 8 |
| `commands/brd-proposal.md` | 8, 11, 12, 13, 15 |
| `commands/specify.md` (one paragraph) | 5 |
| `references/coverage-ledger-format.md` §6 (one sentence) | 10 |
| `docs/commands/prd-proposal.md`; `docs/reference/proposal-format.md`; `docs/workflow.md`, `docs/brd-workflow.md` (edges, one sentence) | 2 to 6, 14 |
| `docs/commands/brd-proposal.md`, `docs/README.md`, `README.md`, `docs/reference/references.md`, `docs/commands/specify.md` | 5, 14 |
| `workflows-core`: `references/phase-handoff.md` and its generated files | 5, 8, 10 |
| `workflows-core`: `references/next-phase-offer.md` and its part | 4, 14 |
| `.claude/rules/product-workflows.md` (two map lines) | 3, 14 |

**Order.** Two worktrees can run side by side:

| Worktree | Tasks, in this order |
|---|---|
| S, the script | 1 → 5 → 9 |
| P, the prose | 2 → 3 (first merges 1) → 4 → 6 → 7 → then merges S → 10 → 11 → 12 → 13 → 14 |

1 and 2 share no file. 5 edits `prd-proposal.md` and `proposal-format.md` in passages that 4 and 6 do not touch (Phase 0 step 6's list, Phase 3, Phase 6 step 2; §5's table, §15.1's). 8a needs 4, 8b needs 11, and both the answer to A; 15 needs 12 and the answer to B; each is built then in worktree P. 16 is last.

**What goes out together.** Batch 1 (1 to 7, and 8a once A is answered) can go out without batch 2: today's `/brd-proposal` reads a proposal it writes. Both plugins go out with it, since Tasks 4 and 5 each change a sentence of `workflows-core`. Batch 2 needs batch 1. 9 to 14 reach another branch in one merge: between them the format says one thing and the command another. 13 without 12, or 12 without 13, has the reviewer block the true coverage statement.

---

# Batch 1

### Task 1: `figures`, for one slice (P10-3, 5, 19, 22, 23; P10-28)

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
| `mismatches` | `[{"table", "row", "what"}]`, `row` the `[WP#n]`, the `[ED#n]`, the week, or `Total` |
| `deviations` | `[{"row", "grade", "side": "low" or "high", "band", "default", "narrower_than_allowed"}]` |
| `tier` | 1 to 4, or null |
| `roles`, `expected`, `low`, `high`, `by_grade` | sums of the rows as printed; `by_grade` in the cell's form, `High 45, Medium 75` |
| `baseline`, `drivers`, `largest_driver` | the last `{"id", "hours"}`; `drivers` and `largest_driver` null at tier 1; of equal drivers the lowest number |
| `deductions` | only with `--deduct`: `[{"from", "roles", "expected", "low", "high"}]` |

Every figure is a string: one decimal at most, `.0` dropped, so nothing rounds it again. A field whose table could not be read is null.

- [ ] **Step 1: Write the cases first, and see them fail.** Fixtures are built in the test from the worked example's tables, with the frontmatter `readiness_tier: 3 · Architected`. One case each:

| Case | Expected |
|---|---|
| A as written, `--hours-per-week 40` | `readable` true, `unread` and `mismatches` empty; roles TL 21, BE 69, QA 30; 120, 98.3, 169.5; `High 45, Medium 75`; 14; 31; `[ED#1]`, 22; one deviation: `[WP#3]`, high, 60, default 40, not narrower |
| A with [WP#2]'s Low 38.2 in both tables | mismatches: `grades` `[WP#2]`, and `Total` in `hours` and `grades` |
| B, its `[WP#4]` and `[ED#3]` `Withdrawn` | clean; 96, 76.8, 134.4; `Medium 96`; 22 |
| C, tier 1, with no driver table | clean; 57, 31.5, 102.6; `drivers` null |
| C with a Low total of 31.4 in both tables | one mismatch in `hours`, one in `grades`, row `Total` |
| a role column whose total is wrong; a row whose roles do not add up; a driver whose parts do not; a driver's part on a `Withdrawn` package; drivers in one package above its Expected; a week whose roles do not add up; a week table whose total is not the hours table's; an FTE of 0.17 for 7 hours | one mismatch each, naming table and row |
| the drivers' total row as October wrote it, `\| \| **All drivers** \| \| \| **31** \|` | `readable` false, `unread` `drivers`, the line named |
| a table missing; two tables with one header; a row with a cell too many; a cell holding `12h` | `unread`, with the line or the count |
| only the week table unreadable | `readable` true, `unread` `weeks` |
| Low and High in whole hours (`30` for 30.4) | no mismatch |
| a hyphen for the minus of a band or the dash of a range | read as written with `−` and `–` |
| `\|` written `\\\|` inside an evidence cell; a table inside a code fence | the cell read whole; the fenced table passed over |
| the four bands of *A band, each side by itself* | as that table says |
| `--deduct '[WP#2]=14'` on B; `'[WP#2]=6'` on C | 1.8, 10, 2.2, 14, 11.2, 19.6; 0.6, 4.2, 1.2, 6, 3.3, 10.8 |
| `--deduct` on a withdrawn or unknown package, for 0 hours, for more than its Expected, or on a proposal whose hours or grades cannot be read | exit 2, the cause named |
| `--ref` on a commit that holds the file, with another on disk; on one that does not hold it | the commit's figures; `readable` false, `unread` `proposal`, exit 0 |
| a file that is not there, or not UTF-8 | exit 2 |

- [ ] **Step 2: Read the tables.** Load the cell split from `ledger-evidence.py` beside the script with `_load`, as `split-rows.py` does, so one rule splits a cell everywhere (`references/brd-format.md` §2.3). A table is a header line with a separator line under it, outside a code fence. Its cells are compared with bold marks and padding dropped. Headers, `R` one or more role columns:

  `Requirement, Face-value reading, Hours` · `Driver, What it is, Evidence, Packages and hours, Hours` · `Package, R, Expected, Low, High` · `Package, Confidence, Band, Range (hours), Reason` · `Week, Packages, R, Hours`

  A total row's first cell is `**Total**`. A figure is `\d+(\.\d)?`, bold or not. Every other form is `unread`, never a guess.
- [ ] **Step 3: Add up, with `decimal` alone.** `quantize(…, ROUND_HALF_UP)`; no `float` and no `round()` in the section. The checks:
  1. hours: each row's roles add to Expected; Low ≤ Expected ≤ High; each column adds to the total row.
  2. grades: the packages are the hours table's; Low is Expected × (1 − band), High × (1 + band), at the precision printed; each range is the hours table's; the total range too.
  3. bands: each side that departs from the grade's default is a deviation; it is narrower than allowed below 15 / 30 for High and Medium and below 20 / 40 for Low.
  4. drivers: parts add to Hours; the total; every part on a live package; no package given more than its Expected.
  5. baseline: the total.
  6. weeks: the hours table's role columns; rows; columns; the total row equal to the hours table's; with `--hours-per-week`, each FTE, two decimals.
- [ ] **Step 4: `--deduct`.** Each figure is `hours × the package's figure ÷ its Expected`, to one decimal; the role with the most hours in the package, the first of equals, takes `hours` less the sum of the roles.
- [ ] **Step 5: The copy it reads.** With `--specs` and `--ref`, the blob `_blob_at` returns, as `check` reads one; on a specs root that is no git work tree the file as it stands. `--ref` without `--specs` is refused.
- [ ] **Step 6: `stamp` writes whole or not at all (P10-28).** It writes to a temporary file in the proposal's own directory, copies its mode, and `os.replace`s it, following a symlink to its target, as `ledger-evidence.py`'s `_write_text` does. A case in which the write fails half-way finds the proposal byte for byte as it was, and no temporary file. `case_failures_exit_2_never_a_traceback` replaces the writer by name: keep it pointing at the one `stamp` calls.
- [ ] **Step 7: The docstring** gains the usage line, a paragraph on `figures` in the words of the table above, and "Exit 0: it ran" now covers a proposal whose figures disagree or cannot be read.
- [ ] **Step 8: Run it on a scratch copy of the October proposal**, `--hours-per-week 30`. Expected, from a trial of these rules on 2026-12-24: `readable` false, one `unread` entry, `drivers`, and no mismatch. With that one row written `| **Total** | | | | **125** |`: clean; 215, 173.8, 297.5; `High 35, Medium 180`; 20; 125; `[ED#1]`, 29.
- [ ] **Step 9: Mutations**, each seen to fail its case: `round()` for `quantize`; the total taken from the exact sum; the band tested on both sides together; `Withdrawn` counted as 0 hours of a live package. Then `--selftest` once, and commit: `feat(proposal-record): figures, which adds up a proposal's tables (P10-3, 5, 19, 22, 23)`.

### Task 2: The format fixes the tables, the rounding, the hours and the weeks (P10-3, 5, 14, 19, 22, 23; the rule of P10-13)

**Files:** Modify `references/proposal-format.md` §4 (a new §4.1), §6, §8, §15.3; `agents/proposal-reviewer.md` check 2, step 2 of its Process and its hard rule on totals; `docs/reference/proposal-format.md` *Reading the range*.

**Interfaces:** Takes Task 1's call and fields from this plan. Gives every later task §4.1, cited as such.

- [ ] **Step 1: §4, before the table of sections.** Insert:

  > `proposal.md` opens with frontmatter: `kind: proposal`, `key`, `title`, `date`, `readiness_tier: <n> · <name>`, `engagement_model`, and `revision_of`, `none` on a first revision. `proposal-brief.md` opens with the same, `kind: proposal-brief`.

  Row 3's note gains ", its table as §4.1 fixes it"; rows 4, 6, 7 and 11 too. Row 4 also gains "**and under the table the bridge (§8)**".
- [ ] **Step 2: §4.1, after §4's table and the paragraph on the record.** Insert:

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
  > - Each table ends with a total row, whose first cell is `**Total**`.
  > - A figure is digits with at most one decimal, no unit and no separator for thousands; Low and High always carry the decimal. A role with nothing in a package reads `0`.
  > - A row opens with its id: `[WP#n] <title>` in the hours table, `[WP#n]` in the grades, `[ED#n]` in the drivers.
  > - *Packages and hours* reads `[WP#2] 18, [WP#4] 4`. A band reads `−20 % / +40 %`, a range `30.4 – 53.2`, a role's cell of a week `20 (0.67 FTE)`.
  > - A cell is written by `references/brd-format.md` §2.3's encoding: a literal `|` as `\|`, a line break as `<br>`, one space on each side.
  > - **A package that is gone stays, marked**: its row reads `[WP#n] Withdrawn` in the hours table, its other cells empty, and `Withdrawn` as its *Confidence* with the cause as its *Reason*. A driver that is gone reads `[ED#n] Withdrawn` with the cause under *What it is*. Neither is in any sum.
  >
  > **A total is the sum of the figures as printed.** Every figure is rounded once, halves up, to one decimal (an FTE to two), and computed with `decimal`, never with binary floating point: 45 hours at −15 % is 38.25, printed 38.3. So three Low packages of 13, 29 and 15 hours print lows of 7.2, 16.0 and 8.3, and their total is 31.5, not the 31.4 that 57 hours would give.
- [ ] **Step 3: §6.** The bullet that opens "a band **narrower than the default of the grade one step above** is a **BLOCKER**" becomes:

  > - a band **narrower, on either side by itself, than the default of the grade one step above** is a **BLOCKER** — a Medium package priced tighter than any High package claims precision its own grade denies, and no reason rescues that. No grade stands above High, so its own default is its floor, on each side: narrower is a **BLOCKER** there too, unless the reason says that the package is time-boxed, its hours fixed beforehand.

  After "**Confidence is stated per package with a reason**, …" add: "No document gives one grade to a whole slice or a whole proposal: `figures` prints the hours behind each grade."
- [ ] **Step 4: §8, the hours.** The sentence "**Hours per package and role** are derived from the requirement count and kind inside the package, the drivers touching it, and the profile's productivity basis and hours-per-developer-day." becomes:

  > **A package's Expected hours are three parts**: its requirements at face value, which is its share of the naive baseline; what each driver adds to it, which the driver table says; and the rest, said in words. The rest is discovery and design, and what of test, UAT and release no baseline line and no driver accounts for; in any other package it is nothing, or says what it is, and at tier 1, where no driver is known, it reads *not evidenced*. The hours are the run's own estimate on the profile's productivity basis: no rate per requirement stands behind them. **Section 4 prints the bridge under the drivers**: the baseline, the drivers' total, the rest with what it is, and the Expected total. The three add up to it.
  >
  > **The operator may correct a package once, when the hours are shown and before anything is written** (`commands/prd-proposal.md` Phase 6). It is the one figure here that is not the run's own, so the bridge names it on a line of its own: `Set by <the vendor>: [WP#n] <+ or − hours> — <the reason>`. The package's Low and High follow from its band. A re-run carries the correction forward with the package until the operator takes it back.

  The QA sentence that follows stays, as a paragraph of its own.
- [ ] **Step 5: §8, the weeks (P10-14).** Before "**A package graded Low carries a declared re-estimate gate**" insert:

  > **The weeks follow from the hours.** In one week a role gives `count` × `share` × `calendar.hours_per_week` hours, `count` and `share` being 1 where the profile names none, save that a role marked `part_time` states its `share`. A package lasts as long as its slowest role: that role's hours in it ÷ what the role gives in a week. No week asks more of a role than it gives. The people in a week are, for each role with hours in it, those hours ÷ (`share` × `calendar.hours_per_week`), rounded up; **peak concurrency** is the largest such sum of any week. An FTE in the week table is the role's hours that week ÷ `calendar.hours_per_week`. A figure over several weeks is an average, and is called one.

  Trace: slice A, `tl` and `qa` at a `share` of 0.5, `be` with a `count` of 2. Week 2: TL 4 ÷ 20, BE 34 ÷ 40, QA 7 ÷ 20, one person each, three in all, and three is the peak. [WP#2] lasts 34 ÷ 80 = 0.43 of a week. October's week 1 asks 20 hours of a lead who works part-time: with a `share` of 0.5 of 30 hours it gives 15, so that package moves.
- [ ] **Step 6: §15.3.** "**One bundled script computes, writes and compares the record, and nothing else does**" becomes "**One bundled script computes, writes and compares the record and adds up the tables, and nothing else does**". Its table gains a row: `figures --proposal <proposal.md> [--specs <SPECS_PATH> --ref <ref>] [--hours-per-week <n>] [--deduct '[WP#n]=<hours>']` | reads §4.1's tables, of the file or of the copy the ref's commit holds, and prints what they add up to: `readable`, each table it could not read under `unread`, each figure that disagrees under `mismatches`, each band off its default under `deviations`, the totals, the hours by role and by grade, the baseline, the drivers' total, the largest driver and the tier; `--deduct` prints what those hours of a package are by role, Low and High | `/prd-proposal` Phases 4 and 9. "**Exit 0 whenever it ran**: a stale or recordless proposal is a result" gains ", and so is one whose figures disagree".
- [ ] **Step 7: Check 2 of the reviewer.** The two paragraphs above its list and the list become:

  > **Check 2 is the reason this agent exists.** The run adds up §4.1's tables with a script before you see them. The script reads nothing else: every figure in a sentence, in another table or in the brief is yours, and so is whether a figure is the right one. Re-add what you read; a figure that only *looks* consistent has not been checked.
  >
  > - The hours table, sampled: two rows and two columns of your choice add up as printed, and so do the totals of Expected, Low and High. There are no role cells for Low and High: add the package figures and compare them with the total. One that does not add up means the script was not run after the last edit: a **BLOCKER**, saying so.
  > - Every band off its grade's default has its reason in section 7 (§6): none is a **RECOMMENDATION**. One narrower on either side than §6 allows is a **BLOCKER**; the reason of a High one says that the package is time-boxed.
  > - **The bridge** (§8): baseline, drivers, the rest and any line the operator set add up to the Expected total, the rest says what it is, and a middle package whose hours exceed its share of the baseline and its drivers says why.
  > - **The weeks** (§8): no week asks more of a role than the profile gives, each package's weeks follow from its slowest role, and peak concurrency is the largest number of people in any one week. A figure called an average is the hours ÷ the weeks ÷ `calendar.hours_per_week`; test it to the rounding shown, and test as an average only what the text calls one.
  > - Every figure in prose is the table's: section 10's hours, section 18's levers with their ranges, a share given in per cent, a sum in developer-days.
  > - **Any section arguing in another unit** — section 22 in developer-days against an hours row — is multiplied out against the row it feeds.

  The umbrella bullet and "A mismatch in any of the above is a **BLOCKER** unless …" stay below it; Task 13 rewrites the first. "Add the columns. Add the rows. Multiply the units back." at the head of the file stays. The hard rule "NEVER re-add a total from the numbers the document asserts about itself" stays.
- [ ] **Step 8: The page**, *Reading the range*: the last sentence of the paragraph under the table becomes two: "A band that departs from its grade's default, in either direction, carries a reason. One narrower than the grade above allows, on either side by itself, is a defect the reviewer blocks, and so is a High band narrower than its own default, unless the package is time-boxed." Then: "**A script adds up the tables** before the review and again after the last edit, and the run hands nothing off while a figure disagrees. Each total is the sum of the figures as printed."
- [ ] **Step 9: Checks, then commit**: `docs(proposal-format): the tables a script adds up, how hours and weeks are reached, a band by its sides (P10-14, 19, 22, 23)`.

### Task 3: `/prd-proposal` adds up its tables, and shows the hours once (question 32; P10-13, 14, 27, 29)

**Files:** Modify `commands/prd-proposal.md` Phases 2, 5, 6, 7, 9, 10 and the Final report; `docs/commands/prd-proposal.md`; `.claude/rules/product-workflows.md`, the `/prd-proposal` line of the map.

**Interfaces:** Takes `figures` (Task 1) and §4.1, §6, §8 (Task 2). Gives Task 4 the place where a correction stands, and Task 13 the text of the pre-lint and the last run.

- [ ] **Step 1: Phase 2, the profile.** In the example the first role becomes `- { id: tl, title: "Tech Lead / Architect", count: 1, share: 0.5, part_time: true }`. Under *How the profile is obtained*, after the bullet on `--profile`, add:

  > **A part-time role states its `share`**, the part of a full week it works, a number above 0 and up to 1: the weeks cannot be worked out without it (§8). Where a profile on disk marks a role `part_time` and gives none, ask for it in plain text when the profile is shown back, and write it; that corrects the profile, with what the paragraph below says of a correction.
- [ ] **Step 2: Phase 2, the record's file (P10-29).** "`rec=$(command mktemp -t proposal-record-XXXXXX) && python3 …`" becomes `rec="<the landed copies' directory>/.proposal-record" && python3 …`, the rest of the line unchanged, and the sentence "It prints the record file's path — a temp file, never inside a repository." becomes "It prints the record file's path, inside the landed copies' directory, which goes with that directory. On a specs tree that is no git repository, where no such directory was made, `rec=$(command mktemp -t proposal-record-XXXXXX)`, and Phase 10 removes the file."
- [ ] **Step 3: Phase 5.** After "It renders as §4's section 3." add "Both this phase's tables take §4.1's form, and the bridge under the drivers takes §8's."
- [ ] **Step 4: Phase 6.** Step 1's first sentence, "**Hours per package and role** (§8) — derived from the requirement count and kind …", becomes "**Hours per package and role** (§8): the three parts, and the bridge they make." Its second, "The output is §4's section 6: a **`[WP#n]` × role grid …**", becomes "The output is §4's section 6 in §4.1's form, rendered even where a role contributes zero to a package." Step 3 gains "Compute each Low and High with `decimal`, halves up (§4.1), never by hand." After step 6 add:

  > 7. **Show the hours once, before anything is written** (§8). Print the hours table, each package's grade with its reason, and the bridge, as they will stand in the document. Then ask:
  >    `choices: ["Use these hours (Recommended)", "Correct a package (you'll be prompted for the package, its hours and the reason)"]`
  >    A correction names a live `[WP#n]`, its Expected hours and why, in plain text; without a reason it is asked for again. The hours split over the roles in the proportion the package has now, the role with the most taking what the rounding leaves, unless the operator says which role takes them. Low and High follow from the package's band. Show the rows that changed and ask again, until the hours are used. A typed answer is one of the two, or the question is put again. On a re-run a correction the prior revision carries is in the table already, and its line of the bridge says so.
- [ ] **Step 5: Phase 9 step 1**, after the paragraph on the `priced-against` record:

  > **The tables are added up here too** (§4.1):
  >
  > ```bash
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/proposal-record.py" figures --proposal "<the resolved folder's absolute path>/proposal.md" --hours-per-week "<the profile's calendar.hours_per_week>"
  > ```
  >
  > An entry of `unread` is a table that is not in §4.1's form: write it so. An entry of `mismatches` is put right in the total, never in a cell it adds up; a Low, a High, a range or an FTE that is not what its own hours give is worked out again. An entry of `deviations` has its reason in section 7, and one that is `narrower_than_allowed` is graded lower or widened, save a High package whose reason says that it is time-boxed. A figure put right is put right in every sentence of both artifacts that repeats it. Run it again until `unread` and `mismatches` are empty. This is no advisory finding: **the run does not go on to the review, nor hand off, while either holds an entry.** The call failing — any non-zero exit — stops the run with `PRD_PROPOSAL_RECORD_FAILED` (Phase 2).

  And in the paragraph that opens "**After the last inline edit to `proposal.md`**", after "`{"written": true}` there is reported beside the edit that caused it.": "**Then run step 1's `figures` once more, by the same rule**: a figure an edit left wrong is put right and named in the final report, and Phase 10 is not reached while one disagrees."
- [ ] **Step 6: Phase 7**, the bullet "**Section 11's indicative schedule carries peak concurrency, never a sum of FTEs** (§4)." gains "Its weeks follow from the hours (§8)." Phase 10's first paragraph gains ", and, on a specs tree that is no git repository, the record file Phase 2 made".
- [ ] **Step 7: The Final report**: after "which QA sizing basis was used (authored test-case count, or a stated ratio)" add "; every package the operator corrected, from what to what and why, or that the hours were used as shown; that `figures` found nothing in disagreement on its last run, and each figure it had put right before". Capture-at-block's list is unchanged: `figures` failing on a file the run wrote is the case it names already.
- [ ] **Step 8: The page.** *How it runs* gains two sentences: "Before it writes anything, the run shows you the hours by package and role once, and asks whether to use them or to correct a package; a correction needs a reason, which the document prints. For each package graded Low it also asks whether to promise that no implementation hours are spent before its re-estimate (P10-27)." without the finding's id. *Gates*, the pre-lint bullet: after "Advisory, never blocking." add "Its one binding part is the script that adds up the tables: it runs again after the last edit, and the run hands nothing off while a figure disagrees." The map line: after "hours by [WP#n] and role" add "→ (the hours shown once: use or correct)", and "[pre-lint, minus its auto-link collision check]" gains ", with proposal-record.py figures, run again after the last edit".
- [ ] **Step 9: Trace, by the letter, against the shipped text.**

  | State | Must happen |
  |---|---|
  | Slice A as in the worked example | hours shown once; *Use these hours*; `figures` clean; review; no second question on the hours |
  | the operator sets [WP#3] to 36, "the customer wants two languages" | [WP#3] TL 2.4, BE 25.2, QA 8.4, 36, 28.8 to 57.6; total 126, 103.1 to 179.1; the bridge 14 + 31 + 75 + 6 = 126, the last line with vendor and reason |
  | "make it cheaper" typed at the question | asked again; nothing changed |
  | a review finding leads to [WP#1] TL 12 for 10, Expected left at 20 | the last `figures` names `[WP#1]` and the TL column; totals and every sentence that repeats them put right; then the handoff |
  | a run on a tree that is no git repository | the record in a temporary file, removed at Phase 10; `figures` without `--ref` |
  | `python3` killed in the last `figures` | `PRD_PROPOSAL_RECORD_FAILED`, no handoff |

  28.8 = 36 × 0.8; 57.6 = 36 × 1.6; TL 36 × 2 ÷ 30 = 2.4, BE 25.2, QA 8.4. 126 = 120 + 6; 103.1 = 98.3 − 24.0 + 28.8; 179.1 = 169.5 − 48.0 + 57.6.
- [ ] **Step 10: Checks, then commit**: `feat(prd-proposal): the hours are shown once and may be corrected, and a script adds up the tables (P10-13, 14, 27, 29)`.

### Task 4: What a new revision starts from (question 33; P10-10, 11, 12, 26, and P10-8's line)

**Files:** Modify `commands/prd-proposal.md`: the opening's own-folder read, Phase 0's last note, the head of Phase 4, Phase 5, Phase 6 step 6, Phase 7's archive paragraph, Phase 8's, Phase 9's `Anchor revision` line, Phase 11, the Final report; `references/proposal-format.md` its opening paragraphs, §2, §3, §7, §8, §12; `agents/proposal-reviewer.md` *Inputs* and check 3; `docs/commands/prd-proposal.md`; `docs/reference/proposal-format.md`; `docs/workflow.md`, `docs/brd-workflow.md`; `workflows-core`'s `references/next-phase-offer.md`, one lane, and its part.

**Interfaces:** Takes `Withdrawn` (§4.1, Task 2). Gives Tasks 7, 8, 13 and 15 the terms *the anchor*, *settle what this run revises*, and `<RAISE>`.

- [ ] **Step 1: See today's defects** in a scratch repository: a merged `proposal.md`, then a hand edit on disk. `proposal-record.py check --ref main` prints `"working_copy": "current"` for the edited file, so nothing but `same` tells an unchanged copy from another; with no copy on the branch it prints no `working_copy` at all.
- [ ] **Step 2: Phase 0's last note.** The paragraph that opens "**Note whether this run is a revision**, last:" keeps its last sentence, on a brief without a `proposal.md`; the rest becomes:

  > **Settle what this run revises**, last. The file on disk may be what the customer has, an abandoned draft or a hand edit, and only the first is owed a changelog (§12). On a specs tree that is no git repository a `proposal.md` in the folder is the anchor. On a git tree run:
  >
  > ```bash
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/proposal-record.py" check --specs "$SPECS_PATH" --proposal "<the resolved folder's absolute path>/proposal.md" --ref "<default-ref>"
  > ```
  >
  > - `working_copy` reads `same`, or it reads anything and the folder holds no `proposal.md`: the default branch's copy is the anchor, and nothing is asked.
  > - `working_copy` reads anything else, the folder holding one: that branch holds one version and this checkout another. Ask which the customer has:
  >   `choices: ["The one on the default branch", "The one in this checkout", "Neither — none of them was sent"]`
  > - the result carries no `working_copy`, so the default branch holds none, and the folder holds one. Ask the same:
  >   `choices: ["The one in this checkout", "None — it was never sent"]`
  > - neither holds one: a first revision, and nothing is asked.
  >
  > The copy the answer names is **the anchor**: Phase 4 reads it before any id is given, Phase 7 archives it (§2), and §4's section 23 renders (§12). On *Neither* and on *None* there is no anchor: this run writes a first revision, archives no `proposal.md` and overwrites the file. A typed answer is one of these, or the question is put again. `--redo` changes none of this: it frees the figures (§8). Any non-zero exit stops the run with `PRD_PROPOSAL_RECORD_FAILED` (Phase 2).
- [ ] **Step 3: The head of Phase 4**, before "Execute … §7. Mint `[WP#n]` contiguously":

  > **Open the anchor first**, where Phase 0 settled one: from the folder, or, where it is the default branch's and the file on disk is another, with `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" show "<the commit Phase 0 step 6 printed>:./<path>/proposal.md" 2>/dev/null`, `<path>` the folder's path relative to `$SPECS_PATH`. **Keep its ids** (§3): a package or a driver that is still there keeps its own, a new one takes the next number after the highest the anchor holds, one marked `Withdrawn` counted, and one that is gone stays in its tables as `Withdrawn` with the cause (§4.1).
  >
  > **Then see what moved since it was priced.** Phase 0's `check` lists each input under `changed`, `added` or `removed`, for the copy the default branch holds; for a copy only this checkout holds, run it again with `--working-copy`. For a changed input, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" cat-file blob "<id>" 2>/dev/null` prints it as it was priced, `<id>` standing beside its path in the anchor's record: set it beside the landed copy. A figure moves only where one of these changes feeds it, and that change is its cause in the changelog (§8, §12). Where the anchor carries no record, or git no longer holds the blob, say so and judge by the landed copies alone.

  "Mint `[WP#n]` contiguously from the resolved folder's requirement set (§3)" becomes "Give each package its `[WP#n]` (§3) from the resolved folder's requirement set"; Phase 5's "Then mint `[ED#n]` contiguously." becomes "Then give each driver its `[ED#n]` (§3), an anchor's own ids kept as Phase 4 says.".
- [ ] **Step 4: Phase 6 step 6** becomes:

  > 6. **Apply §8's stability rule** on a revision: a figure nothing feeds a change into is the anchor's, and §12's changelog names the cause of each that moved. **`--redo` frees every figure and nothing else**: the ids, the archive and the changelog stand, and each figure that moved for no other cause is listed as worked out again at the operator's word. Say in the report that it was given.

  The Final report's "and whether `--redo` discarded the anchor" becomes ", which copy was the anchor and whether the operator named it, and whether `--redo` was given".
- [ ] **Step 5: Phase 7.** After "are all §2's, and Phase 10 hands off the paths it produced." add: "Where the anchor is the default branch's copy and the file on disk is another, or gone, the archive is that copy's bytes, written by Phase 4's `show` into the name §2 gives, and the file on disk is overwritten and archived nowhere; a `show` that fails stops the run with `PRD_PROPOSAL_RECORD_FAILED`, the name it opened removed. Where there is no anchor, nothing is archived." Phase 8's paragraph on the prior brief gains "**It comes from where the anchor came from** (Phase 0): the default branch's brief beside the default branch's proposal, and none where that branch holds none."
- [ ] **Step 6: The reviewer.** Phase 9's line: `Anchor revision: [absolute path to the archived prior revision, with ' — --redo' after it where that flag was given, or 'none — first revision']`. In the agent's *Inputs* block the same two forms. Check 3 becomes:

  > No figure in §4 sections 6, 7, 8 or 11 has moved from the anchor revision without a cause named in §4 section 23's changelog (§8's stability rule, §12's classification), and no `[WP#n]` or `[ED#n]` of the anchor is missing or names something else: one that is gone is marked `Withdrawn` (§4.1). Diff every package's Expected hours and grade against the anchor; a moved figure with no changelog row, or an id lost or used again, is a **BLOCKER**. Where the line reads `--redo`, *worked out again at the operator's word* is cause enough. On a first revision this check is `N/A`, said as such.

  The output block's `<... or "N/A — no anchor revision">` stays.
- [ ] **Step 7: The format.** §3: "Ids are contiguous, assigned once, and never renumbered within a revision chain." gains "One whose subject is gone is marked `Withdrawn` in place (§4.1) and still counts in the series." §7: "a discovery-and-design package first, and a test/UAT/release package last" gains "— first and last in the order the document prints them, not by number". §8's last sentence, "`--redo` discards the anchor deliberately, for when the prior estimate is known to be wrong.", becomes "`--redo` lifts this rule for one run, for when the prior estimate is known to be wrong: every figure may move, the ids stay, and the changelog lists each that did." §12's "generated by diffing against the anchor" gains ", under `--redo` too". §2 gains "**The predecessor is the copy the customer has**, which the run asks for where the file on disk is not the default branch's (`commands/prd-proposal.md` Phase 0); an abandoned draft is overwritten, never archived." The opening's "read in Phase 6 and archived only in the `proposal.md`-authoring phase that follows it" becomes "read in Phase 4 by `/prd-proposal` and in Phase 6 by `/brd-proposal`, and archived only in the `proposal.md`-authoring phase". The command's own opening, "(Phase 0's revision note, Phase 6 step 6)", becomes "(Phases 0, 4 and 6)".
- [ ] **Step 8: Phase 11, the arrays.** "**Three literal arrays, one per tier branch.**" becomes "**Two literal arrays.**" The first array's last option becomes `"Re-run it once the inputs move — /product-workflows:prd-proposal <KEY>"`, and so does the option added where fewer than two are left. The second and third arrays become one:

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

  The sentence on the slice's ledger tests stays, for the last two rows. "`<merge-clause>`, `<BRD-KEY>`, `<KEY>` and `<SIBLING-SLICE-KEY>` are substitutions" gains `<RAISE>`. And after the paragraph on a sibling's re-priced proposal (P10-8): "**Where this run wrote or corrected the profile and its handoff is not merged**, print beside the array: `The proposal profile is on <branch> alone until that is merged. Merge it before you price the next slice, so that both are priced under one profile.`"
- [ ] **Step 9: The pages.** `docs/commands/prd-proposal.md`: `--redo` reads "work every figure out again, for when the previous estimate is known to be wrong. The prior revision is still archived, and the changelog lists every figure that moved"; *The archived prior revision* gains "Where the file in your checkout is not the one on the default branch, the run first asks which version the customer has: that one is archived and what the changelog is written against, and a draft nobody was sent is simply overwritten."; *What it offers next*: the `--redo` bullet becomes "**Re-run it once the inputs move** → `/prd-proposal <KEY>` — at tier 4, at tier 1 on the idea route, and where dropping options would leave fewer than two", and *Raise the tier first* gains "at tier 1 on a BRD slice, `/prd-ground <KEY>` or `/brd-interview <KEY>`, whichever half of tier 2 is missing". `docs/reference/proposal-format.md`: "`--redo` discards the anchor deliberately, for when the previous estimate is known to be wrong." as the format says it. Both workflow pages gain two dashed edges, `tier 1 on a slice — ground it, then re-price` and `tier 1 on a slice — settle the register, then re-price`, from `prdproposal` to the node each page has for those commands, and `brd-workflow.md`'s "`/create-ard` at tier 2, `/specify` at tier 3" gains "`/prd-ground` or `/brd-interview` at tier 1,". The *PM — effort proposals* lane of `workflows-core`'s `next-phase-offer.md`: "`/product-workflows:create-ard <KEY>` at tier 2, `/product-workflows:specify <KEY>` at tier 3" gains, before it, "`/product-workflows:prd-ground <KEY>` or `/product-workflows:brd-interview <KEY>` at tier 1 on a slice,"; "Neither of those two carries a clause: both gate on `prd.md`, which a proposal run does not write" becomes "None of them carries a clause: none gates on what a proposal run writes". Regenerate the part.
- [ ] **Step 10: Trace.**

  | State | Must happen |
  |---|---|
  | revision 1 merged and on disk, the PRD gained a story | nothing asked; [WP#1] to [WP#4] kept; a new package is [WP#5], printed before *Test, UAT and release*; the changelog names `prd.md` |
  | the same, one Epic dropped | its package `Withdrawn` with the cause; the grid adds up; check 3 passes |
  | revision 1 merged; run 2 wrote a draft and was cancelled | *The one on the default branch*: revision 1 archived, the draft in no archive |
  | revision 1 sent from its open branch, never merged | *The one in this checkout* |
  | a first run stopped at a `BLOCK`; run 2 | *None*: no `revision_of:`, no section 23, no correction |
  | 80 hours changed to 120 by hand in the merged file's working copy; *default branch* | 80 is the anchor; 120 is in nothing unless this run reaches it |
  | the checkout lacks `proposal.md`, the default branch holds one | that one is the anchor; nothing asked |
  | `--redo` with an anchor | the question where it is due; every moved figure in the changelog; check 3 runs |
  | tier 1, idea route | the first array, with *Re-run it once the inputs move* |
  | tier 1, a slice ground, no round | `<RAISE>` is `/brd-interview <KEY>` |
- [ ] **Step 11: Counts.** `Re-derive it from scratch` 3 to 0 over the scope; `discards the anchor` 4 to 1 (`/brd-proposal`, Task 12); `discarded by --redo` 3 to 1 (`/brd-proposal`, Task 13). Checks, then commit: `fix(prd-proposal): a revision starts from what the customer has, keeps its ids, and --redo frees the figures alone (P10-8, 10, 11, 12, 26)`.

### Task 5: Every Epic specified is tier 4 (question 34; P10-16)

**Files:** Modify `scripts/proposal-record.py` (`slice_inputs`, `_ref_kind`, the self-test's `SLICE_EXPECTED`, `case_non_inputs_never_move_the_verdict`); `references/proposal-format.md` §5's first table and §15.1's first; `commands/prd-proposal.md` Phase 0 step 6's list, Phase 3 item 4 and *A tier input that has not landed*, Phase 6 step 2, Phase 11; `agents/proposal-reviewer.md` check 6; `commands/specify.md`, the commercial step; `docs/commands/specify.md`, `docs/commands/prd-proposal.md`, `docs/reference/proposal-format.md`; one clause of `workflows-core`'s `references/phase-handoff.md` §5 rule 2 (a GIT-G1 file, named in the pull request) and its generated file.

**Interfaces:** Takes nothing (it can run beside 4 and 6). Gives Task 10 the input set, and Task 16 a coupling: an older script reads the new line as `removed`.

- [ ] **Step 1: The case first.** An `EPIC-*/specification.md` is in the input set, on disk and at a commit, and its landing makes the proposal read `added`. `EPIC-1-01-orders/specification.md` leaves the list of non-inputs. Seen to fail.
- [ ] **Step 2: The script.** `specification.md` beside `epic.md` in both places that name an Epic's file, each a file of its own.
- [ ] **Step 3: The texts.** §5, row 4: "\+ `specification.md`, or one in every `EPIC-` folder whose `epic.md` the default branch holds, where there is such a folder"; the QA clause: "the authored test-case count, summed over them". §15.1: the row on `epic.md` becomes two, the second "`specification.md` in every immediate `EPIC-*` subfolder | tier 4 where every Epic has one; the authored count of live test cases". Phase 3 item 4: "**`specification.md` among the landed copies, or, where the copies hold any `EPIC-` folder's `epic.md`, a `specification.md` in each of those folders.** Tier **4 · Specified**. Print, where some have one and not all, `<n> of <m> Epics have a specification on the default branch`." Phase 6 step 2: "from the authored test cases, live ones only, in the landed `specification.md`, or in each Epic's, at tier 4". Phase 11, after the table of `<RAISE>`: "At tier 3 on a folder with Epics, print with it: `Tier 4 takes one specification of the whole PRD, or one for each of its <m> Epics; <n> have one.`" Check 6: "`specification.md` for tier 4" becomes "for tier 4 a `specification.md`, or one in every `EPIC-` folder that holds an `epic.md`".
- [ ] **Step 4: `/specify`.** "`proposal-format.md` §5 grades the PRD folder's own `specification.md`, so a per-Epic spec raises no tier — name `/product-workflows:prd-proposal <PRD>` there with no tier claim" becomes "`proposal-format.md` §5 grants tier 4 to the PRD folder's own `specification.md` or to one in every Epic's folder, so a per-Epic spec raises the tier only once the last Epic has one merged — name `/product-workflows:prd-proposal <PRD>` there, saying how many of the Epics have one, with no tier claim". `/create-ard`'s paragraph is about an ARD and stays. The page's bullet gains "a specification of one Epic raises the tier once every Epic has one". `phase-handoff.md` §5 rule 2, on `/product-workflows:prd-proposal`: "`specification.md` and each Epic's `epic.md`" gains "and `specification.md`"; regenerate.
- [ ] **Step 5: Trace.** Three Epics, two specified and merged: tier 3, `2 of 3`, `/specify <PRD>` offered, whose picker leads to the third. All three: tier 4, QA from the sum of their live test cases. Three specified, no `ard.md`: tier 2, since the ladder stops at the first condition not met. A PRD with no Epic: as today. A specification on an open branch: not counted, named in a `Landed copy:` line.
- [ ] **Step 6: Self-test, checks, commit**: `feat(prd-proposal): a PRD whose every Epic is specified counts as fully specified (P10-16)`.

### Task 6: Written for the customer (P10-9, 15's sentence, 18, 21, 24; Minor 6 of LP3b)

**Files:** Modify `references/proposal-format.md` §4 rows 1 and 21, §5's two bullets, §7 source 3, §8, §10, §11; `commands/prd-proposal.md` Phases 4, 5, 7, 9; `agents/proposal-reviewer.md` *Inputs*, checks 1, 8 and 10; `docs/reference/proposal-format.md` *Identifiers*, *What a cost driver is allowed to cite*; `docs/reference/references.md`, the row on this format.

**Interfaces:** Takes the pre-lint of Task 3 (its paragraph stands beside). Gives Tasks 10, 12 and 13 §11's rule and its commands.

- [ ] **Step 1: §11 is written anew**, titled "## 11. Written for the customer: plain words, and the form an id is cited in":

  > **A proposal is read by a customer who holds none of the plugin's records and gets no prompt that explains them.** So neither artifact names a command, a plugin, one of its reference files, an environment variable or a `§`, and neither speaks of the plugin's own steps in the plugin's words:
  >
  > | Not | But |
  > |---|---|
  > | the register is settled; it leaves nothing open | every decision is taken; none is open |
  > | grounding, a grounding finding | we checked the requirement against the code; what we found there |
  > | the defect sweep; there is no code-defect log | we looked for defects in the code, and found … |
  > | round 1, question 26 | the question in its words |
  > | this folder's route; the tier-1 ceiling | what is missing, and what it does to the range |
  >
  > The readiness tier stays by its name: the header says in one sentence what it means.
  >
  > **An id stands with its words.** Where a requirement, a decision or a finding is first cited, its words stand beside it; in a list of requirements every one has them. Section 21 opens with a key, one line for each kind of id the two artifacts cite: `[CG#n]` something we found in the code, which a second reader checked; `[VD#n]` a decision of ours; `[CD#n]` a decision of yours; `[AS#n]` an assumption; `[CDF#n]` a defect in the code; `[SR#n]` a point our own review raised; `[AD#n]` an architecture decision; `[WP#n]` a work package; `[ED#n]` a reason for its hours.
  >
  > **A requirement is cited in the form its source carries it.** The ids of a PRD, an ARD, a specification or a coverage ledger are the plugin's, in brackets. Where the customer's own document numbers the requirement, its number stands beside ours, as that document writes it. **A conversion in either direction is the defect** the reviewer looks for. `[WP#n]` and `[ED#n]` stay bracketed (§3).
  >
  > **The two artifacts sit outside `workflows-core:pre-lint`'s *Auto-link collision* check**, which is scoped to PRD, ARD, threat-model and Epic files: that check protects documents pasted into a tracker, and these go to a customer. Everything else `pre-lint` performs does run.
- [ ] **Step 2: The other sections.** §4 row 1: "who it is from and for (the profile's `vendor.name` and `client.name`), tier, date, …"; "**The profile's `footer_note` stands above the `priced-against` record**" goes into the paragraph on what comes after the last section. §4 row 21 gains "opens with §11's key". §10 gains, above its table: "Its header names the vendor and the client as the proposal's does, and it ends with the same footer note." §7, source 3: "in the packaged bundle, where one exists, naming a code defect" becomes "in a `self-review-<YYYYMMDD>.md` of the folder, where one exists, naming a code defect". §8, class 1: "carrying the verifier outcome without which `workflows-core:grounding-format` says it is not evidence" becomes "carrying a verifier outcome other than `unprovable`: without one `workflows-core:grounding-format` says that it is not evidence, and `unprovable` marks one the second check could not settle". Class 3 gains: "One from a self-review is cited by its `[SR#n]` and the code's own `file:line`, never by that file's name: `references/bundle-packaging.md` §1.1 keeps the file from the customer." §8, open items: "Open assumption records, unanswered customer questions from the interview round, and any code defect recorded as blocking" becomes "Open assumption records, each customer question whose last recorded state is *held for the customer*, and each `conditional` `[CDF#n]` with its `blocked_on`"; "Derived from the register, never authored" becomes "Derived from those records, never authored".
- [ ] **Step 3: §5's bullets** say what the trigger is and keep doing so. The first gains: "To the customer it reads `We estimate again once the code behind these requirements has been checked.`" The second: "`We estimate again once the open decisions are taken.`", and its "the document says plainly that nothing available on this folder's route settles a register, and that the tier-1 ceiling therefore stands" becomes "the document says in its own words that no step planned here records the decisions behind these requirements, so the estimate stays indicative".
- [ ] **Step 4: The command.** Phase 7: "section 8 says so in the terms Phase 3 printed — that nothing available on this folder's route settles a register, and that the tier-1 ceiling therefore stands" becomes "section 8 says so in §5's words for the customer". The bullet on section 21 becomes: "**Section 21 cites a requirement with its words, in the form its source carries** (§11), and opens with §11's key. **Every live `[SM#n]` and `[SMC#n]` in `prd.md` reaches it** (§4 section 21), mapped to the `[WP#n]` that delivers or measures it or named in section 20 as excluded." After the paragraph on attribution add "**Both artifacts are written for the customer** (§11): no command, no `§`, none of the plugin's own words for its steps." Phase 5: "any code defect recorded as blocking" as in §8, and the bullet on a dropped driver gains "a grounding finding whose outcome is `unprovable` is none". Phase 4 step 3 gains "A candidate whose outcome is `unprovable` is shown with that mark."
- [ ] **Step 5: Phase 9 step 1**, after the figures:

  > **What the customer must not meet is looked for here too** (§11):
  >
  > ```bash
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/bundle-scan.py" tokens "<the resolved folder's absolute path>/proposal.md"
  > ```
  >
  > with the brief's path after it where this run rendered one. Read the groups of six classes, `slash-command`, `section-sign`, `reference-citation`, `plugin-root-path`, `agent-or-skill` and `plugin-name`, whose `certain` is true, less those whose `lines` all lie in the `priced-against` record: reword each sentence. Leave the other classes: a dependency numbered D3 reads there as a decision row. It finds none of §11's words, so read both artifacts against that table as well. Advisory. Run it again after the last inline edit.
- [ ] **Step 6: The reviewer.** The `Glob` list gains `ard.md`, `specification.md`, each `EPIC-*/epic.md` and `EPIC-*/specification.md`, `interview/round-<N>.md`, `interview/customer-questions.md` and each `self-review-<YYYYMMDD>.md`. Check 1: "confirm it carries a verifier `outcome`" becomes "confirm it carries a verifier `outcome` other than `unprovable`"; the sentence "**Not its `verdict`**" stays. Check 8: "every `[C]` interview question the register still holds unanswered, and every code defect §7's sweep confirmed as blocking" becomes "every entry of `interview/customer-questions.md` whose question's last `- **State:**` line in its round record reads *held for the customer*, and every `conditional` `[CDF#n]` with its `blocked_on`"; "derived from the register rather than authored" becomes "derived from those records". Check 10 gains, before "**Every live success measure is traced**": "**The customer can read it** (§11): a command, a plugin's name, a `§` or a reference file's name in either artifact, outside the `priced-against` comment, is a **BLOCKER**; one of the words §11's table replaces, an id cited without its words where it first stands, or a key that leaves out a kind of id, is a **RECOMMENDATION**." The name of a self-review file is a **BLOCKER** there too. The eleven checks stay eleven.
- [ ] **Step 7: The pages.** *Identifiers, and which form they appear in*, from "**A requirement, though,**" to "makes the traceability section unusable to its only reader.": "**A requirement is cited with its words**, in the form its own source carries it, and with the customer's own number beside ours where their document has one. The customer gets no prompt that explains this plugin's records, so the documents name no command and none of its own terms, and the traceability section opens with a key to the kinds of id." The next sentence, on the auto-link check, follows. *What a cost driver is allowed to cite*, item 1: "carrying its verifier outcome" gains ", one the second check could not settle left out". `references.md`: "the rule that a requirement is cited in the form its source artifact carries it" gains "with its words".
- [ ] **Step 8: Counts.** "who wrote those identifiers" 4 to 1 (`/brd-proposal`, Task 12). "recorded as blocking" 2 to 0. "in the packaged bundle, where one exists" 1 to 0. Trace: the scan on a scratch copy of the October pair prints 15 groups, and by Step 5's rule none is acted on; a sentence "run `/prd-ground` first" and one with a `§` are; a driver citing a `[CG#n]` marked `unprovable` is dropped in Phase 5, and blocked at check 1 where it was not.
- [ ] **Step 9: Checks, then commit**: `fix(proposals): the documents speak the customer's words, and nothing unsettled is evidence (P10-9, 15, 18, 21, 24)`.

### Task 7: A proposal an earlier release wrote

**Files:** Modify `references/proposal-format.md` §4.1 (its last paragraph) and §12; `commands/prd-proposal.md` Phase 4 (after Task 4's paragraphs); `docs/reference/proposal-format.md` *Knowing when one is out of date*.

**Interfaces:** Takes `figures`, §4.1, *the anchor*. Gives Tasks 11 and 12 the rule they cite for the umbrella.

- [ ] **Step 1: §4.1 ends with:**

  > **A proposal written before these forms were fixed is read as it stands.** `figures` names under `unread` each table it cannot read, and with the line. No run rewrites such a file in place. Re-pricing the folder writes the tables anew; where only the form of a row is at fault, such as a total row not marked `**Total**`, a person may mark it by hand and merge that edit instead: no input moved, so its record stays current.
- [ ] **Step 2: Phase 4**, after "Where the anchor carries no record …":

  > **An anchor an earlier release wrote** (§4.1) has the same standing. Run `figures` on it — on the merged copy with `--specs "$SPECS_PATH" --ref "<default-ref>"` — and take from it what it reads; read any other figure from the page, by its words. Its ids and its Expected hours carry forward as any anchor's do. A total that changes only because the figures under it are now added as printed is a re-estimate whose cause is *rounding*. A proposal that carries no frontmatter gives its tier in its header.
- [ ] **Step 3: §12** gains, after the two classes: "- **a change of form alone**, no figure and no statement with it, is one row at the end, `The tables were brought into a fixed form; no figure changed by it`, and neither of the two."
- [ ] **Step 4: The page**: "A proposal written by an earlier release is still read. Where a table is in a form the script cannot read, the run names the table and the line; pricing the folder again writes it anew."
- [ ] **Step 5: Trace.**

  | An older proposal | `/prd-proposal`, run again | `/brd-proposal` (Task 11) |
  |---|---|---|
  | October's: the drivers' total row not marked, the profile without a `share` | the anchor; ten ids and 215 hours kept unless an input moved; `share` asked for once; the bridge rendered; section 21 with its key | *Re-price it*, naming `drivers` and the line |
  | the same with that row marked by hand and merged | as above | read; its line is 38, 82, 45, 50, 215, 173.8, 297.5, `High 35, Medium 180`, 3 |
  | ranges in whole hours | the new ones carry a decimal; the cause of a moved total is *rounding* | read, no mismatch |
  | a sum that is wrong | put right; a **correction** where the total the customer was told changes | *Re-price it*, naming the figure |
  | no `readiness_tier` in a frontmatter | taken from the header | *Re-price it*, naming `tier` |
  | an Epic of the folder has a merged specification | reads out of date once, `EPIC-…/specification.md` added | the same, by its record |
- [ ] **Step 6: Checks, then commit**: `feat(prd-proposal): a proposal an earlier release wrote is read, and priced again in the fixed form`.

### Task 8: What waits on an open branch (P10-8; P10-17's first half) — after question A

**Files, on a yes:** Modify `workflows-core`'s `references/phase-handoff.md` §3.7 and §4.0's row on the profile (GIT-G1 files, named in the pull request), the files `reference-parts.py generate` writes from it, and the one test that pins a phrase of §3.7, `scripts/selftests/specs_git_selftest.py` ("**Six callers read a stopping row without stopping, by design.**"); `commands/prd-proposal.md` Phase 2; `commands/brd-proposal.md` Phases 2 and 3; both pages. **On a no:** the two commands and their pages alone.

**Interfaces:** Two commits. **8a**, Steps 1 and 2, the profile: takes Task 4's line on it. **8b**, Step 3, the slices' proposals: takes Task 11's walk. Neither gives another task anything.

- [ ] **Step 1, on a yes: §3.7.** "**Six callers**" becomes "**Eight callers**", and "None of the six" "None of the eight", in the reference and the test. After `/dev-workflows:fix`'s sentences:

  > `/product-workflows:prd-proposal` is the seventh, at one site: where the working tree holds no proposal profile, its Phase 2 runs the gate on it only to learn whether an open branch carries one, which the run then reads from there, and takes any other row as no profile. `/product-workflows:brd-proposal` is the eighth, at two: its Phase 5, for the same reason, and its Phase 2, over each slice's `proposal.md` that `<default-ref>` does not hold, where a stopping row goes to its readiness walk, which says what it means for that slice; its Phase 4 gates the slices the walk included, and stops. Neither puts row C's repair offer at these sites.

  §4.0, the profile's row: "A decline leaves it uncommitted, so another clone holds none and grills its own." gains "One on an open branch is read from there (§3.7)."
- [ ] **Step 2: The profile, in both commands.** The bullet "**Absent** — grill it into existence" becomes "**Absent** — first look for one on an open branch (below); where there is none, grill it into existence". Below the three states:

  > **A profile on an open branch is the one to use.** The slice priced before this one wrote it, and a second grill writes a second file that conflicts with it. On a git tree run `require-on-main` (`Skill(skill: "workflows-core:reference", args: "phase-handoff require-on-main")`) on `.dev-workflows/proposal-profile.yml`, with no repair offer, for its row alone: no row stops this run (its §3.7). On row D or E write that branch's bytes to the file:
  >
  > ```bash
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" show "<ref>:./.dev-workflows/proposal-profile.yml" > "$SPECS_PATH/.dev-workflows/proposal-profile.yml"
  > ```
  >
  > `<ref>` being `origin/<branch>`, or `<branch>` where `origin` has none, and the directory made first where it is missing. Where the read fails, remove the file it left and grill. Say which branch it came from, and go on as for *Present*. Unless a field is corrected, both branches then add one file with one content, and merge.

  On a **no**, the first sentence of the call reads instead: "On a git tree list the branches this clone knows, `git -C "$SPECS_PATH" for-each-ref --format='%(refname:short)' refs/heads/prd refs/remotes/origin/prd refs/heads/brd refs/remotes/origin/brd`, and take the first for which `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" ls-tree --name-only "<ref>" -- "./.dev-workflows/proposal-profile.yml" 2>/dev/null` prints the path. A name outside `workflows-core:specs-repo-git` §3.2's safe class is passed over. Nothing is fetched, so a branch pushed since the last fetch is not seen, and the run says so."
- [ ] **Step 3: `/brd-proposal` Phase 2**, after the paragraph on what is recorded of each slice: on a yes the gate over each slice's `proposal.md` that `<default-ref>` does not hold, for its row alone; on a no the same listing over `prd/`. **The walk gains a state, above the three with no `proposal.md`**: "`proposal.md` on `<branch>`, open and not merged" | "**Land it.** Merge its pull request, or open one, then re-run the umbrella", with the array:

  ```
  choices: ["Land it first — merge the handoff of <SLICE-KEY>'s proposal, then re-run the umbrella", "Exclude it, and disclose the exclusion in the coverage statement"]
  ```

  There is no option to include it: the default branch holds no copy.
- [ ] **Step 4: Trace.** Slices 1 and 2 priced and handed off, neither merged, the checkout on slice 2's branch: both on the *Land it* row, each with its branch and pull request. The second slice priced before the first's merge: the profile read from `prd/<slice 1>`, shown back, the same blob on both branches, and `git merge` of both without a conflict (run it in scratch). With `--profile`: no look. Row F: the grill, as today. No network, on a yes: the gate says what it could not ask, and the run goes on.
- [ ] **Step 5: On a yes, run the group `skill` of `specs-git.py --selftest`** once. Checks, then commit: `fix(proposals): a proposal or a profile that waits on an open branch is found there (P10-8, 17)`.

### Batch 1 gate (the controller)

- [ ] Merge `origin/main`. Read each merged neighbour of an edit again.
- [ ] The whole chain of `.github/workflows/validate-catalog.yml`, exit 0.
- [ ] `figures` on the October copy prints what Task 1 Step 8 says. A walk on paper of a re-run over that proposal, Phase 0 to the report, by the shipped text alone.

---

# Batch 2

### Task 9: `figures` for the umbrella, and the slices' ledgers (rules 2, 5, 6; P10-1, 3, 6)

**Files:** Modify `scripts/proposal-record.py`: `figures`, `umbrella_inputs`, `_ref_umbrella`, `record`, `land`, `main`'s help and error text, the docstring, the self-test.

**Interfaces:** Takes Task 1's reader and Task 5's input set. Gives Tasks 10 to 13:
- `figures --umbrella`: `unread` and `mismatches` over the tables `slices`, `hours`, `grades`, `deductions`, `programme`, `baselines`; `tier`; `roles`, `expected`, `low`, `high`, the programme's; `baseline`. `readable` true where all but `deductions` were read, a missing deduction table meaning none.
- each slice's `coverage-ledger.md`, included or excluded, in the umbrella's record and among its landed copies;
- `record` and `land` refuse an empty `--included`.

- [ ] **Step 1: The cases first**, from the worked example:

| Case | Expected |
|---|---|
| the programme of three slices, frontmatter tier 1, with the grades of its four packages | clean; 79.6, 154.8, 80.6; 315, 226.2, 487.7; 34 |
| the same with a total of 335 (nothing taken off) | one mismatch, `programme`, `Total` |
| `Own packages` in the programme table unlike the hours table's total | one mismatch naming the row |
| a *Hours by grade* cell that adds to 119 on a line of 120 | one mismatch, `slices`, the slice |
| the total's tier 2, or the frontmatter's, where a line reads 1 | one mismatch, `slices`, `Total` |
| a deduction whose `From` names no slice of the first table, or whose roles do not add up | one mismatch each |
| no deduction table, `Less shared work` 0 | clean; with 20 in that row a mismatch |
| a slice in one of the two slice tables only | one mismatch, `baselines` |
| `not known` under *Drivers* and *Largest driver* | read; no figure is expected |
| `--umbrella` on A, and A's call on the umbrella | `readable` false, the missing tables named |
| two slices, C left out | 247, 199.9, 347.3; 25 |
| an umbrella's record at a commit, one slice excluded and unpriced | each slice's `coverage-ledger.md` in it; the disk and the commit agree |
| a slice's ledger changed since | `current` false, `changed` names it |
| an umbrella stamped before this change | `current` false, `added` names each slice's ledger |
| `record` and `land` with `--included ""` | exit 2, `no slice is included`; `slices` on a BRD with no slice still prints an empty list |

- [ ] **Step 2: The tables.** Headers: `Slice, R, Expected, Low, High, Hours by grade, Tier` · `Package, R, Expected, Low, High` · the grades' · `Deduction, From, R, Expected, Low, High` · `Programme, R, Expected, Low, High` · `Slice, Baseline, Drivers, Largest driver`. The programme's rows open `Slices`, `Own packages`, `Less shared work`, `**Total**`, in that order. One set of role columns in all of them. `From` is `<KEY>/[WP#n]`, the key the first word of a line of the first table.
- [ ] **Step 3: The sums.** Rows and columns as in Task 1; the programme's first three rows are the totals of the three tables; its total is the first plus the second less the third, column by column; the grades of the total are the sum of the lines'; its tier is the lowest and the frontmatter's; the baselines add up.
- [ ] **Step 4: The input sets.** One line each in `umbrella_inputs` and `_ref_umbrella`: a slice's `coverage-ledger.md` where it holds one.
- [ ] **Step 5: No empty set.** The refusal stands in `record` and `land`, where `included` is an empty list, not in `_settle`, which `slices` calls with what is on disk. `main`'s "`--included \"\" where it included none`" goes from the error text and the docstring; `case_cli` and its neighbours follow.
- [ ] **Step 6: Mutations**: the deduction added; the tier taken as the highest; an excluded slice's ledger left out. Self-test once. Commit: `feat(proposal-record): figures adds up an umbrella, and a slice's ledger is one of its inputs (P10-1, 6)`.

### Task 10: The six rules, in the format

**Files:** Modify `references/proposal-format.md` §3, §4 rows 3, 4, 6, 21, §10, §13, §14, §15.1's umbrella table, §15.3's table; `references/coverage-ledger-format.md` §6; `workflows-core`'s `references/phase-handoff.md` §4.0's row "`coverage-ledger.md` **(a slice)**" and §5 rule 2's sentence on `/brd-proposal` (a GIT-G1 file, named in the pull request), and the generated files.

**Interfaces:** Takes the forms of Task 9. Gives Tasks 11 to 14 §14's rules, cited by number.

- [ ] **Step 1: §14**, from its second paragraph to its end, becomes the text below. The paragraphs marked *stays* are today's, word for word.

  > **Rule 1 — a slice's line is read, never worked out.** `figures` (§15.3) reads it from that slice's landed `proposal.md`: its hours by role, Expected, Low and High, its hours by grade, its tier. The umbrella computes none of them again and restates neither the slice's drivers nor its packages. A proposal `figures` cannot read, or in which a figure disagrees, is priced again by `/prd-proposal`, never mended here. A line whose slice's inputs have moved since it was priced carries a note under the table naming them; where the customer has withdrawn a requirement since, the note says that its hours are still in the line. What the umbrella adds around the lines is its own: aggregated roles, one team, one schedule, the dependencies between slices, and the coverage statement.
  >
  > **Rule 2 — coverage follows each requirement into its slice.** Each row of the container's own `coverage-ledger.md` is counted once. A row `covered-by: <KEY>` is read on in that slice's `coverage-ledger.md`, as the same commit holds it (`references/coverage-ledger-format.md` §6.2 reads the working tree; a proposal prices what landed), and the slice's word comes first:
  >
  > | The slice's row | Count |
  > |---|---|
  > | `rejected`, in any slice | withdrawn or rejected |
  > | `deferred-to`, in any slice | deferred |
  > | `covered-here`, in an included slice whose PRD holds it | priced |
  > | `covered-here`, in an included slice whose PRD leaves it out | not yet placed |
  > | `covered-here`, in an excluded slice | in a slice left out |
  > | `unallocated`, in any slice | not yet placed |
  > | `superseded-by` | none: its replacement is counted by its own row |
  > | `covered-by`, no row for the requirement, no ledger, or no such slice | not readable; nothing is followed a second hop (§6.1 there) |
  >
  > A row of the container's own that reads `deferred-to` or `rejected` is counted as such; `unallocated` or `covered-here` is not yet placed; `superseded-by` is in no count. **A slice's PRD holds a row** where a live story's `Traces to:` line carries its `[BR#n]` or an open question names it (`workflows-core:prd-format`); a line that reads `not in this PRD` is no such question, and the statement gives its reason. Where a story carries the row and such a line leaves a part of it out, the row is priced and the statement names the part under it. A PRD with no `Traces to:` line was written before a run checked this: its rows count as priced, and the statement says of that slice that *priced* means *taken on by it*.
  >
  > **The statement** opens `<N> requirements, and <M> more replaced by another`, then gives the six counts in this order, each printed though it is zero: priced; withdrawn or rejected; deferred; in a slice left out; not yet placed; not readable. They add up to N. Then: `The count is of your document as we first took it in. A requirement you added in a review is priced in its slice and is in none of these counts.` Then every requirement that is not priced, under its count, with its id, its words, which are the container's ledger's `text`, and the reason on record. Where the container holds no landed ledger, the document claims no count and says so.
  >
  > **Rule 3 — the umbrella prices only work that no slice holds**: running the programme, the design across slices, joining them, testing them together, and one release across them. Each such package has its own `[WP#n]` in the umbrella's own series, its own grade, and a line in section 5 saying what it rests on, such as `three included slices, two of them dependent`. §7's two fixed packages are, here, the discovery and design across the slices, and testing them together with one release across them. **Each slice's own discovery, test and release hours stay in its line**, and section 6 says so: `Each slice's line holds that slice's own discovery, test and release, as if it were delivered alone.` The umbrella mints no `[ED#n]`: its packages rest on the shape of the programme. Section 3 is the sum of the slices' baselines, stated as summed. Section 4 is one line for each slice: its baseline, its drivers' total and its largest driver as `<SLICE-KEY>/[ED#n]`, or `not known` for a tier-1 slice.
  >
  > The defect sweep is not repeated: each confirmed defect of a slice is inside that slice's line, so the umbrella sweeps only what the container itself holds and reports what it found there. One it confirms takes a `[WP#n]` whose basis is that record.
  >
  > **Rule 4 — shared work is found by reading, and the operator decides.** The run sets the slices' packages and drivers side by side and proposes each piece of work that two or more of them seem to build, at the smallest row that names it: one driver's hours in one package, else a package. The two fixed packages of a slice are never proposed as packages; a driver's hours inside one are proposed like any other. Slices that hold the same work are one group. Counted once, all but the largest row of the group come off; partly the same, the hours the operator gives come off its smallest row, and are at most that row's. What comes off is one line for each package it comes from, with Low, High and the roles in that package's own proportion (`figures --deduct`), and never an edit to a slice's figures. **Section 6 lists every group the operator ruled on**, kept or taken off, in a table `Shared work | Rows | Ruling`, each row quoted with its slice, its id and its hours. A re-run takes a ruling from that list where every row of its group still reads so, asks about the others, and names in the changelog each group the prior revision did not list. **The document says** that work which no slice's proposal names cannot be found this way (section 15).
  >
  > **Rule 5 — the total is the slices' lines, plus rule 3, less rule 4**, added up by `figures --umbrella`. Section 6 holds five tables in §4.1's manner, the roles one set of columns in all of them, the profile's, then any a line still carries:
  >
  > | Table | Its columns |
  > |---|---|
  > | slices | `Slice`, the roles, `Expected`, `Low`, `High`, `Hours by grade`, `Tier` |
  > | own packages | §4.1's hours table; its grades stand in section 7 |
  > | deductions | `Deduction`, `From`, the roles, `Expected`, `Low`, `High` — left out where nothing comes off |
  > | programme | `Programme`, the roles, `Expected`, `Low`, `High`; the rows `Slices`, `Own packages`, `Less shared work`, `**Total**` |
  > | baselines (section 4) | `Slice`, `Baseline`, `Drivers`, `Largest driver` |
  >
  > *Hours by grade* reads `High 45, Medium 75`; `From` reads `<SLICE-KEY>/[WP#n]`; the tier of the total is the lowest of the lines'.
  >
  > **Rule 6 — a programme with no included slice has no proposal.** The run stops and says so.
  >
  > **Sequencing.** *(stays, less "**Sequencing.**" and the list's number)*
  >
  > *(stays: the paragraph on the umbrella's tier; "a slice's own gates are inside that slice's row" reads "line")*
  >
  > *(stays: the paragraph on summed ranges)*
  >
  > **Two sections read differently at this altitude, and neither is optional.** §4 section 15 additionally says what rule 4 cannot find, and every slice-level condition that would move the programme's band; *(the rest stays)*

  "The roll-up is not a sum, and each adjustment is named …" goes: rules 3 to 5 say it. The section's first paragraph loses "and mints from §3's same two namespaces".
- [ ] **Step 2: The other sections.** §3 gains "An umbrella mints `[WP#n]` alone (§14)." §4: row 4 "; an umbrella's is one line for each slice (§14)", row 21 "an umbrella traces its slices, and holds the coverage statement (§14)" where that row says "an umbrella traces its slices, whose proposals carry this". §10 row 1 gains "; an umbrella's, from the slices' lines of section 4". §13, the first limit: "Shared work between slices is found by reading their proposals side by side, so work that no proposal names is not found, and the umbrella overstates." §15.1's umbrella table gains "`<slice>/coverage-ledger.md`, for every slice holding one, included or excluded | what the slice did with a requirement (§14)", and *Not inputs* "in a slice — `brd-link.md` and `coverage-ledger.md`" becomes "in a slice's own set — …". §15.3: `figures` gains `[--umbrella]` and `/brd-proposal` Phases 3, 6 and 10 among its callers; `record`'s umbrella row "at least one slice included".
- [ ] **Step 3: `coverage-ledger-format.md` §6**: "reads a container's ledger only to compute the coverage statement inside the document it writes" becomes "reads a container's ledger and its slices' only to compute the coverage statement inside the document it writes, by its own counts (`references/proposal-format.md` §14)".
- [ ] **Step 4: `phase-handoff.md`.** §4.0, the slice's row, after `/brd-interview`'s clause: "`/brd-proposal` reads every slice's, and `product-workflows:proposal-reviewer`'s check 9 with it, only as `<default-ref>` holds it, from the run's landed copy (§5 rule 2);". §5 rule 2, on `/product-workflows:brd-proposal`: "the root `coverage-ledger.md`" gains "and every slice's". Regenerate; search `scripts/selftests/` for each sentence: none holds one on the base.
- [ ] **Step 5: Counts.** "De-duplication" and "de-duplication" in the format 3 to 0; "rather than one per slice" 1 to 0; "four classes" 1 to 0 there; "the customer's own — because" 1 to 0. Read §14 end to end against the worked example: every figure and every count of it follows from the text alone.
- [ ] **Step 6: Checks, then commit**: `docs(proposal-format): the umbrella in six rules (P10-1 to 6, 15, CE2-1)`.

### Task 11: `/brd-proposal`, from its start to the record (P10-6, 7, 17's second half, 20, 25)

**Files:** Modify `commands/brd-proposal.md`: the opening's list of inputs, *Ending early* (one clause), Phases 0 to 3 and 5.

**Interfaces:** Takes `figures` with `--ref` (Task 1), §14 (Task 10), §4.1's last paragraph (Task 7). Gives Task 12 the included set, never empty, and each line's figures.

- [ ] **Step 1: The opening**: "the slice proposals, the root ledger and the profile" becomes "the slice proposals, the coverage ledgers and the profile". Phase 1: "a de-duplication flag the operator resolved against the obvious reading" becomes "a group of shared work the operator ruled on against the obvious reading".
- [ ] **Step 2: Phase 2, what is present.** "whether `proposal.md` and `proposal-brief.md` are present" becomes "whether `<default-ref>` holds its `proposal.md` — `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" ls-tree --name-only "<default-ref>" -- "./<slice>/proposal.md" 2>/dev/null` prints it — or only the working tree does". A slice whose proposal a teammate merged and this checkout lacks is priced. In the paragraph on whether the umbrella is current, "its `proposal.md` changed is a slice re-priced since" gains ", its `coverage-ledger.md` changed is a requirement decided since, or added, an umbrella written before the ledgers were counted".
- [ ] **Step 3: Phase 3, before the table:**

  > **Read each slice's figures first.** For each slice holding a `proposal.md`:
  >
  > ```bash
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/proposal-record.py" figures --specs "$SPECS_PATH" --proposal "$SPECS_PATH/<slice>/proposal.md" --ref "<default-ref>"
  > ```
  >
  > Any non-zero exit stops the run with `BRD_PROPOSAL_RECORD_FAILED` (Phase 2). Where `unread` names `proposal`, the default branch holds none, and the slice is on the row for a time that cannot be ordered, below.

  "Six states — two with no `proposal.md` and four with one, so every slice is in exactly one — and the recommendation each one computes to:" becomes "A slice is in the first of these states that fits:". The table opens with three rows in place of today's first two, and one after them:

  | Slice state | Recommendation |
  |---|---|
  | no `proposal.md`, and `<default-ref>` holds no `prd.md` for it | **Exclude, and disclose.** It cannot be priced yet. Print what it needs first: the `<remedy>` for this folder, from the table that opens `\| The resolved folder \| <remedy> \|` in `${CLAUDE_PLUGIN_ROOT}/commands/prd-proposal.md`, read in that file and never from memory |
  | no `proposal.md`, and the slice grades tier ≥ 2 | *(stays)* |
  | no `proposal.md`, and the slice grades tier 1 | *(stays)* |
  | `proposal.md` present, and `readable` false or `mismatches` not empty, whatever its currency | **Re-price it.** Print each entry of `unread` and `mismatches`. Its line cannot be read, or would carry a wrong figure to the customer; where only the form of a row is at fault, a hand edit does too (§4.1) |

- [ ] **Step 4: Phase 3, the arrays.** For the *Re-price it* row:

  ```
  choices: ["Re-price it first — /product-workflows:prd-proposal <SLICE-KEY>, then re-run the umbrella", "Exclude it, and disclose the exclusion in the coverage statement"]
  ```

  For a slice with no `prd.md`:

  ```
  choices: ["End the run — <SLICE-KEY> needs the run named above first", "Exclude it, and disclose the exclusion in the coverage statement"]
  ```

  The array for a slice holding no `proposal.md` stays, for "the second and third rows". "**"Price the slice first", "Re-price it first" and "Land it first" all end the run**, on one path. They are the three answers in this walk that are not membership decisions" becomes "**Every answer that ends the run does so on one path**: *Price the slice first*, *Re-price it first*, *Land it first* and *End the run*. None is a membership decision"; the counts "the three run-ending answers" and *Ending early*'s list of them follow, the latter with Step 9.
- [ ] **Step 5: Phase 3, what is said where (P10-25).** "**every exclusion, and every inclusion taken against the walk's recommendation, is named in the final report and enumerated in the coverage statement** (Phase 7)" becomes "**every exclusion is named in the final report and in the coverage statement** (Phase 7); an inclusion taken against the walk's recommendation is named in the final report alone, and the document says beside that slice's line which of its inputs moved since it was priced (§14 rule 1)".
- [ ] **Step 6: Phase 3 ends with rule 6:**

  > **Where the walk leaves no slice included, stop** (§14 rule 6), the landed copies' directory removed first:
  >
  > ```
  > BRD_PROPOSAL_NO_SLICE_INCLUDED: every slice of <BRD-KEY> is left out, so there is no programme to price. This run wrote no umbrella.
  >   <SLICE-KEY> — <what it needs, as the walk printed it>
  > Re-run once a slice has a proposal on <default> that this command can read. Ignored, every /brd-proposal run on this BRD stops here.
  > ```
  >
  > One line for each slice. It is a user halt, so `emit-block` does not fire.
- [ ] **Step 7: Phase 5.** "and its `prd.md`'s `depends_on` (Phase 6 step 5), the container's own defect sources (Phase 6 step 3), the root ledger (Phase 7)" becomes "and its `prd.md` (Phase 6 step 5, Phase 7), the container's own defect sources (Phase 6 step 3), the root ledger and every slice's (Phase 7)". The line for `differs` gains, for a path of an excluded slice other than its `coverage-ledger.md`: "`Landed copy: <path> differs from the default branch's copy — that slice is left out, so neither is rolled up`". "`--included ""` where it included none — and" goes. The record's file goes into the landed copies' directory, as in `/prd-proposal` Phase 2 (Task 3 Step 2).
- [ ] **Step 8: P10-7.** After "Phase 8 stamps that file and Phase 10 re-stamps it." add: "**A slice left out whose `brd-link.md` `land` listed under `not_landed` has no line in the record**: it was carved here and never merged. Phases 8 and 10 leave it out of `stamp`'s `--excluded`, which refuses a name the record does not hold, and the final report names it."
- [ ] **Step 9: Phase 13's list of stops** gains `BRD_PROPOSAL_NO_SLICE_INCLUDED`. *Ending early* gains, after "Phase 5's `BRD_PROPOSAL_NEEDS_PROFILE`,": "Phase 3's and Phase 6's `BRD_PROPOSAL_NO_SLICE_INCLUDED`,", and its "Phase 3's "Price the slice first", "Re-price it first" and "Land it first"" the fourth answer. That paragraph is held by the other session: ask first.
- [ ] **Step 10: Trace** on the worked example's BRD in scratch, the script's part run and the rest by the text: all three current: no question at all, three lines as printed there. C's drivers' or tier's form unreadable: the *Re-price it* row, two options; excluded: A and B go on. C with no `prd.md`: what `/prd-proposal`'s table says, and *Price the slice first* nowhere. All three left out: the new stop, no directory left, nothing written. A fourth slice carved and not merged, left out: Phase 8 stamps, and the report names it. A slice priced and merged by a teammate, the checkout behind: its line is read.
- [ ] **Step 11: Checks, then commit**: `feat(brd-proposal): the walk reads each slice's figures, and a programme with no slice has no proposal (P10-6, 7, 17, 20, 25)`.

### Task 12: `/brd-proposal`, the roll-up and the two documents (rules 1 to 5; P10-1 to 5, 15, CE2-1)

**Files:** Modify `commands/brd-proposal.md` Phases 6 to 9, and three words of Phase 0 step 5.

**Interfaces:** Takes Tasks 9, 10, 11. Gives Task 13 the tables, the list of shared work and the counts to review and report.

- [ ] **Step 1: The title and the head** of Phase 6: "## Phase 6 — The roll-up", in the diagram of the page too; "the umbrella's row set, **how §7's two always-present packages …**, the three adjustments, the tier rule, the range rule and the de-duplication check with its disclosed limit. This phase performs all of them" becomes "the umbrella's six rules, its tables, the tier rule and the range rule. This phase performs them".
- [ ] **Step 2: Step 1** becomes:

  > 1. **The slices' lines** (§14 rule 1) — one for each included slice, copied from what `figures` prints for its landed `proposal.md`, never worked out or rounded again:
  >
  >    ```bash
  >    python3 "${CLAUDE_PLUGIN_ROOT}/scripts/proposal-record.py" figures --proposal "<the directory>/<slice-dir>/proposal.md"
  >    ```
  >
  >    `<the directory>` being the landed copies', or the BRD folder on a specs tree that is no git repository. The walk has read the same figures. Where `readable` is false or a figure disagrees here all the same, because the default branch moved since, put the two outcomes, quoting the entries:
  >    `choices: ["Exclude it, and disclose the exclusion in the coverage statement", "End the run — re-price it with /product-workflows:prd-proposal <SLICE-KEY>, then re-run the umbrella"]`
  >    *(the sentences on the two answers stay)* Where the first leaves no slice included, stop with `BRD_PROPOSAL_NO_SLICE_INCLUDED` (Phase 3).
  >    **Beside a line whose slice Phase 2 found stale, note which inputs moved.** Where `decisions.md` is one of them, read the register the proposal priced, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" cat-file blob "<id>" 2>/dev/null`, `<id>` from that proposal's record: a row its ledger now reads `rejected: <SLICE-KEY>/[CD#n]`, whose `[CD#n]` that older register does not hold, was withdrawn after it was priced, and the note says that its hours are still in the line.
- [ ] **Step 3: Steps 2 and 4.** Step 2: "§7's two always-present packages read at programme altitude (§14), and §14's first adjustment, the umbrella effort, beside them. §14 fixes which is which; this step mints all of their …" becomes "§14 rule 3's: running the programme, discovery and design across the slices, joining them, testing them together and one release across them, each saying what it rests on. Give each its `[WP#n]` in the umbrella's own series (§3), an anchor's own ids kept, and a grade with its reason (§6), and no `[ED#n]`. **None of them prices what a slice's line holds**: a slice's own discovery, test and release stay there." The sentence on a missing discovery-and-design package stays. Step 4 becomes:

  > 4. **Shared work** (§14 rule 4). Set the included slices' package rows and driver rows side by side, from their landed proposals, and find each piece of work that two or more of them seem to build, by what the rows say and never by their numbers: `[CG#3]` in two slices is two findings. A record two of them cite by its qualified form, `<BRD-KEY>/<id>`, comes first. On a revision take a ruling the prior one lists wherever every row of its group still reads so. For each group left, ask once, quoting its rows whole with their hours and saying what each answer takes off:
  >    `choices: ["Separate pieces of work — keep all", "One piece of work — count it once; the umbrella names what comes off", "Partly the same — you'll be prompted for the hours and the reason"]`
  >    Hours above the smallest row's are asked for again. For each row that comes off, take its line from
  >
  >    ```bash
  >    python3 "${CLAUDE_PLUGIN_ROOT}/scripts/proposal-record.py" figures --proposal "<the directory>/<slice-dir>/proposal.md" --deduct '[WP#n]=<hours>'
  >    ```
  >
  >    Of two rows with equal hours the first slice's stays. Where no group is found, the document says that the run looked and found none.
- [ ] **Step 5: Steps 8 and 9.** Step 8: "**Add it up** (§14 rule 5): the five tables, each total with `decimal`, halves up; the ranges are summed, and stated as summed." Step 9: as `/prd-proposal` Phase 6 step 6 (Task 4 Step 4), keeping "including a figure that moved only because a slice was re-priced beneath it"; and Phase 0 step 5 loses "unless `--redo` was given", since the anchor stands under it too. **A prior umbrella of an earlier release** (§4.1) needs one paragraph there: "It holds drivers of its own, a check of finding ids and a coverage proportion. Its `[WP#n]` go on. Its `[ED#n]` are gone with a row of the changelog that says the slices' largest drivers stand in their place. Where it called a requirement priced that this run counts otherwise, or priced one release campaign over the slices' own, that is a statement withdrawn: a **correction** (§12), in the customer's words."
- [ ] **Step 6: Phase 7**, titled "## Phase 7 — Coverage from the ledgers", its first paragraph and the second become:

  > Execute §14 rule 2 over the landed ledgers (Phase 5). Read the container's rows, then each named slice's:
  >
  > ```bash
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/split-rows.py" rows --brd "<the directory>" --ledger-only
  > python3 "${CLAUDE_PLUGIN_ROOT}/scripts/split-rows.py" rows --brd "<the directory>/<slice-dir>" --ledger-only
  > ```
  >
  > `<slice-dir>` is the slice whose `brd-link.md` asserts the key the row names (Phase 2); a key none asserts is *not readable*. An exit of 2 is a ledger the script cannot split: read that file as it stands (`${CLAUDE_PLUGIN_ROOT}/references/brd-format.md` §2.3), and count what cannot be read there as *not readable*. For each `covered-here` row of an included slice, see that its landed `prd.md` holds it, with `grep -nE '^[[:space:]]*Traces to:'` once for each PRD and `grep -nF '[BR#n]'` for each row, on `<the directory>/<slice-dir>/prd.md`.
  >
  > **Which slices are included is this run's own input to that**: the list as Phase 3 and Phase 6 step 1 left it. Check that the six counts add up to N before writing them. Report the counts beside the statement, and each row counted *not yet placed* though its slice's ledger reads `covered-here`, by id: the slice's PRD and its ledger disagree, and `/product-workflows:brd-split` or `/product-workflows:update-prd` on that slice settles it.

  The last paragraph, on a folder with no landed root ledger, stays: "the document claims no proportion" reads "no count".
- [ ] **Step 7: Phase 8.** "the row set, its own umbrella `[WP#n]`s and `[ED#n]`s" becomes "the slices' lines, its own `[WP#n]`s, what comes off, the list of shared work". The bullet on section 15: "the de-duplication limit (§14)" becomes "what §14 rule 4 cannot find". The bullet on section 21 becomes "**Section 21 holds the coverage statement** (Phase 7) and cites a requirement with its words, in the form its source carries (§11)." After it, "**Both artifacts are written for the customer** (§11)." `stamp`'s paragraph takes Task 11 Step 8's exception.
- [ ] **Step 8: Phase 9** gains: "Its first section argues from section 4's lines: what the slices take at face value, what their drivers add, and each slice's largest." 
- [ ] **Step 9: Trace the worked example by hand from the shipped text**, both walks: every table, 315 hours (226.2 to 487.7) and 247 (199.9 to 347.3), 13 requirements in both. Then:

  | State | Must happen |
  |---|---|
  | A and B both cite `[CG#3]`, about different things | no question about it |
  | the operator answers *Separate pieces* on the duplicate check | nothing comes off it; 329 hours; the group listed as kept |
  | a third slice holds the same check in 10 hours | one question; 14 and 10 come off, 18 stays |
  | 20 hours typed at *Partly the same*, the smaller row 14 | asked again |
  | a re-run, no row of either group changed | no question; the same total |
  | the same, B re-priced, its check now 16 hours | that group asked again; the other not |
  | [BR#4] named `not in this PRD`, no story carrying it | *not yet placed*, with the reason and its words; in the report too |
  | a story carries [BR#4], and such a line leaves a part of it out | priced, the part named under it |
  | [BR#4] on no line at all of a PRD with `Traces to:` lines | *not yet placed*, *its slice's PRD does not name it* |
  | the October BRD, slice 1 included, slice 2 without a PRD | 8 priced, each on a story's `Traces to:` line; 3 withdrawn or rejected; 0 deferred; 8 in a slice left out; 0 not yet placed; 0 not readable: 19 |

  329 = 315 + 14.
- [ ] **Step 10: Counts** in the command: "de-duplication" 7 to 4, Task 11 having taken one and Phase 13 and the Final report being Task 13's; "adjustment" re-read each; "who wrote those identifiers" 1 to 0; "four classes" 1 to 0. Checks, then commit: `feat(brd-proposal): a programme's total counts work once, and says of each requirement what became of it (P10-1 to 5, 15, CE2-1)`.

### Task 13: `/brd-proposal` from its review to the report, and the reviewer

**Files:** Modify `commands/brd-proposal.md` Phases 10 to 13, the Final report and the frontmatter's `description`; `agents/proposal-reviewer.md` checks 1, 2, 7, 9, the output's lines and the hard rule on check 9.

**Interfaces:** Takes Tasks 3 (the pre-lint's text), 4 (the anchor line), 6 (the scan), 12.

- [ ] **Step 1: Phase 10.** Step 1: "over the umbrella's own `[WP#n]` and `[ED#n]` series" becomes "over the umbrella's own `[WP#n]` series, a `<SLICE-KEY>/[ED#n]` being that slice's"; then the paragraph of Task 3 Step 5, `figures --umbrella --proposal "<the resolved folder's absolute path>/proposal.md"`, with "a line of the slices' table is never put right here: it is copied again from what `figures` prints for that slice", failing as `BRD_PROPOSAL_RECORD_FAILED`; then Task 6 Step 5's scan. The paragraph after the last edit takes `figures` too. Step 2's list of what differs on an umbrella follows Step 4 here; `Anchor revision:` takes Task 4 Step 6's two forms.
- [ ] **Step 2: Phase 11**, `body_facts`: "every named adjustment and what it came to; the coverage proportion and the count of requirements left unpriced" becomes "the slices' total, the programme's own hours and what came off, with each group of shared work; the six coverage counts". Phase 12: "no slice excluded" becomes "no slice left out that holds a `prd.md`", and after "Drop the second option where the readiness walk flagged nothing else": "A slice with no `prd.md` is none for this option: print beside the array what it needs first, as the walk did." Phase 13's key events: "de-duplication flags and how the operator resolved them" becomes "each group of shared work and its ruling"; its follow-ups: "every de-duplication flag the operator left as two pieces of work against the run's own reading" becomes "every row Phase 7 found taken on by a slice whose PRD leaves it out".
- [ ] **Step 3: The Final report.** From "the row set's totals" to "with the enumeration itself in §4's coverage statement" becomes: "the slices' lines and their total, the programme's own packages, what came off, and **the programme's expected hours with its summed low and high** (hours, never money); every group of shared work with its ruling, those taken over from the prior revision apart, or that none was found; peak concurrency; that `figures` found nothing in disagreement on its last run; every inclusion taken against the walk's recommendation, and every note a line carries; **what the container-level defect sweep found** — every candidate confirmed and every one rejected, or that it found nothing, which is the ordinary outcome; **the six coverage counts**, and each row whose slice's ledger and PRD disagree". A slice left out that has not landed is named with its split's merge as what it needs. "and whether `--redo` discarded the anchor" becomes "and whether `--redo` was given".
- [ ] **Step 4: The reviewer.** *Check 1* opens "On an umbrella (check 9's test) there is no `[ED#n]` to resolve: a `<SLICE-KEY>/[ED#n]` stands in that slice's `proposal.md` under `Sources:` with the hours the line gives, and an `[ED#n]` without a slice key is a **BLOCKER** (§14)." *Check 2*'s umbrella bullet becomes:

  > - *(Umbrella runs only — the same folder-kind test as check 9.)* Each line of the slices' table is the total row of that slice's landed proposal, figure for figure, with its hours by grade and its tier; no line carries one grade. The programme's own packages price no work a slice's line holds: a discovery, test or release package that says it stands for the slices' own is a **BLOCKER**. Each deduction names its slice and package, and is no more than that package's hours. Every group of shared work the list holds has a ruling, and section 15 says what this reading cannot find (§14).

  *Check 7*: "the naive baseline, the largest driver's stated share" gains "or, on an umbrella, the slices' lines of section 4". *Check 9*: from "Read the root ledger under `Sources:`" to its end becomes:

  > Read the root ledger and every slice's under `Sources:`, and count each row by `${CLAUDE_PLUGIN_ROOT}/references/proposal-format.md` §14 rule 2, the included slices' `prd.md` beside them, before you read the document's own counts. The six counts, N, the number replaced by another, each requirement listed under its count with its words and its reason, and the sentence on a requirement added in a review: each that differs from yours is a **BLOCKER**. A requirement a slice rejected, deferred or left out of its PRD and the document calls priced is the one this check exists for.

  The output's `9-Coverage` line stays. The hard rule on check 9: "three places in this file read a check differently on an umbrella" is counted again and names them: check 1's opening, check 2's last bullet, check 6's umbrella paragraph, check 7's clause and check 10's success-measure paragraph; write "these places" and no number.
- [ ] **Step 5: The `description`** of the command: "adds cross-slice effort no slice priced, flags work two slices priced from one finding, and takes peak concurrency from the schedule rather than summing FTE" becomes "adds the work across slices, asks about work two slices both priced, counts what became of every requirement, and lets a script add up the total".
- [ ] **Step 6: Trace.** The umbrella of the worked example with [BR#3] called priced: check 9 blocks. With B's line copied as 96 but 77.0 for 76.8: `figures` names the column, and check 2 the line. An `[ED#1]` without a key: check 1. An edit after the review that changes [WP#3] from 18 to 20: `figures` names the row and the totals above it, which follow to 317. A slice's own error met here: named, never mended, as today.
- [ ] **Step 7: Checks, then commit**: `feat(brd-proposal): the umbrella's review and report follow its six rules`.

### Task 14: What the neighbours say

**Files:** Modify `docs/commands/brd-proposal.md`; `docs/reference/proposal-format.md` *The programme umbrella*, *The risk the format cannot remove*, *Knowing when one is out of date*; `docs/README.md`, `README.md`, `docs/reference/references.md`, `docs/brd-workflow.md`, `docs/workflow.md`; `workflows-core`'s `references/next-phase-offer.md` (the *PM — effort proposals* lane) and its part; `.claude/rules/product-workflows.md`, the `/brd-proposal` line of the map.

- [ ] **Step 1: The command's page.** *What it needs*, the bullet on the walk: a slice with no PRD is recommended for leaving out, with what it needs first; one whose tables the script cannot read, or in which a figure disagrees, for pricing again; where every slice is left out the run stops with `BRD_PROPOSAL_NO_SLICE_INCLUDED`. *What it produces*: "one row per included slice with that slice's hours, range, tier and confidence" → "one line for each included slice, as the script reads it from that slice's proposal: hours, range, hours by grade, tier"; the paragraph "**The roll-up is not a sum**" becomes:

  > **The total is the slices' lines, plus the work no slice holds, less what two slices both priced.** The programme's own packages are running it, the design across slices, joining them, testing them together and one release across them; each slice's own discovery, test and release stay in its line, and the document says so. For shared work the run reads the slices' packages side by side, quotes what seems to be the same and asks you: separate pieces, one, or partly the same. What comes off is a line of its own. A re-run asks again only where a row has changed. **Work that no slice's proposal names is not found**, and the document says that too.

  *It never asserts coverage* becomes: each requirement is followed into the slice that took it, and counted as priced, withdrawn or rejected, deferred, in a slice left out, not yet placed or not readable; each that is not priced is listed with its words. *Gates*: what the reviewer reads differently, as Task 13 has it. *Synopsis*: `--redo` as Task 4 Step 9 words it, for the umbrella's figures. The example follows. One sentence on the question for each Low package (P10-27).
- [ ] **Step 2: *Effort proposals*.** *The programme umbrella*'s three bullets say the same three things: the total, the lines, the counts. The limit: "The umbrella finds shared work by reading the slices' proposals side by side, so work that none of them names is not found, and the total then overstates." *Out of date*: an umbrella records each slice's coverage ledger too, "so one written by an earlier release reads as out of date once: its coverage was counted by the old rule".
- [ ] **Step 3: The short ones.** `docs/README.md` and `README.md`: "one row per included slice, the cross-slice effort that exists in no slice, and coverage computed from the root ledger" → "one line for each included slice, the work across slices, work two slices share counted once, and what became of every requirement". `references.md` gains the tables a script adds up and the umbrella's six rules. The two workflow pages: "a slice stale or excluded — re-price it" → "a slice stale, unreadable or left out — price it", and the sentence in `brd-workflow.md` that says so in prose, with "one without a PRD is told what it needs first".
- [ ] **Step 4: The lane** in `next-phase-offer.md`: "for each slice its readiness walk found stale or excluded" → "for each slice its readiness walk found stale or unreadable, or left out though it holds a `prd.md`". Regenerate the part.
- [ ] **Step 5: The map line of `/brd-proposal`**: its pre-lint as Task 3 has `/prd-proposal`'s; "roll up (umbrella effort, de-duplication, peak concurrency) → coverage from the root ledger" becomes "the slices' lines by proposal-record.py figures → (shared work, one question for each group) → the total, added by figures → coverage from the root ledger and every slice's"; "the readiness walk" gains "(BRD_PROPOSAL_NO_SLICE_INCLUDED where none is left)".
- [ ] **Step 6: Sweep the subjects**, not the wording: shared work, coverage, the umbrella's drivers, the programme's total, `--redo`, over the counted scope, each hit read against §14. Over the whole scope, before Task 10 and after this one: `de-duplication`, in any case, 17 to 0; `three adjustments` 7 to 0; `one row per included slice` 8 to 0; `stale or excluded` 5 to 0.
- [ ] **Step 7: `./scripts/check-docs.sh --root .`** and the mermaid gate on an archive copy, then commit: `docs(proposals): the pages, the lane and the map follow the six rules (P10-20, 27)`.

### Task 15: Which version the customer has, in `/brd-proposal` (P10-10) — after question B

**Files:** Modify `commands/brd-proposal.md` Phase 0 step 5, Phase 2's **Current** branch, the head of Phase 6, Phase 8's archive paragraph, Phase 9's; its page.

- [ ] **Step 1, on a yes:** Phase 0 step 5 takes Task 4 Step 2's text, with `--brd-key <BRD-KEY>` on the `check`, the same two arrays and `BRD_PROPOSAL_RECORD_FAILED`; the head of Phase 6 takes the first of Task 4 Step 3's paragraphs, and Phases 8 and 9 its Step 5. The question comes after Phase 2's *Stop — the umbrella is current*, not before it: a run that stops there needs no answer. So Step 5 notes only that a file is there, and Phase 3's head asks.
- [ ] **On a no:** step 5 stays, and gains: "The file on disk is the anchor, whether or not it was merged or sent. Where the default branch holds another, or none, print that before the walk." The page says that the command takes the file in the checkout.
- [ ] **Step 2: Trace** Task 4's rows 3 to 7 on an umbrella; and an umbrella that is current on disk and unmerged: *Stop* ends the run with no such question.
- [ ] **Step 3: Checks, then commit**: `fix(brd-proposal): a new revision starts from what the customer has (P10-10)`.

### Batch 2 gate (the controller)

- [ ] As batch 1's: merge `origin/main`, the whole chain, exit 0.
- [ ] A reviewer walks the worked example through `brd-proposal.md`, Phase 2 to the report, as shipped, both ways, and `figures --umbrella` on what that gives.
- [ ] The same on the October BRD: 8 of 19 priced, three withdrawn.
- [ ] `brd-proposal.md` Phases 3 to 10 read end to end, not the diff.

---

### Task 16: The release files

**Files:** `CHANGELOG.md`, `plugin.json` of `product-workflows` and `workflows-core`, `.claude-plugin/marketplace.json`, `.claude/rules/plugin-updates-coupling.md`, `docs/superpowers/to-fix.md`, `docs/superpowers/to-test-on-real-project.md`, `docs/superpowers/verification/`.

- [ ] **Step 1: Versions.** A minor of `product-workflows`; of `workflows-core` a minor where 8a is in it, else a patch. The numbers are the controller's.
- [ ] **Step 2: Changelog**, in a user's words, first what asks something new of them: `/prd-proposal` shows you the hours once and lets you correct a package; it asks which version the customer has where your file is not the merged one; a part-time role in the profile needs its share. Then: a script adds up every table, and nothing is handed off while a figure disagrees; the programme's proposal no longer adds one release campaign over the slices' own, asks you about work two slices share, and says of each requirement what became of it. **Every programme proposal written before reads as out of date once: its coverage was counted by the old rule.** A slice proposal may have to be priced again where the script cannot read a table; the walk names the table. A proposal of a PRD whose Epics have specifications reads as out of date once.
- [ ] **Step 3: The coupling bullet.** `product-workflows` and `workflows-core` together: beside an older core, the *PM — effort proposals* lane names a re-pricing for a slice without a PRD; nothing stops. **Every machine that shares a specs repository updates before a proposal is priced there**: an older `proposal-record.py` finds in a new record a slice's `coverage-ledger.md` or an Epic's `specification.md`, no input to it, and reads every such proposal as stale (run it: an older script's `check` on a new record).
- [ ] **Step 4: `to-fix.md`**: what question A or B leaves open, and nothing else of P10.
- [ ] **Step 5: Live tests**: PROPOSAL-HOURS (a slice priced, one package corrected, then re-run); PROPOSAL-SENT (an abandoned draft beside a merged revision); PROPOSAL-TOTAL (a BRD of two slices that share a check: the question, the line that comes off, the total by hand); PROPOSAL-COVERAGE (a requirement withdrawn after the split, one left out of the PRD); PROPOSAL-OLD (October's proposal in the walk, then priced again).
- [ ] **Step 6: Gates as each batch's, then commit**: `release: product-workflows <v>, workflows-core <v>`. The verification record is written last.

## Where each finding is closed

| Finding | Task | Finding | Task |
|---|---|---|---|
| P10-1 | 9, 10, 12, 13 | P10-16, question 34 | 5 |
| P10-2 | 10, 12, 13 | P10-17 | 8 (an open branch), 11 (landed, not checked out) |
| P10-3 | 1, 2, 10, 12 | P10-18 | 6 |
| P10-4 | 10, 12, 13 | P10-19, 22, 23 | 1, 2 |
| P10-5 | 1, 10, 12 | P10-20 | 11, 13, 14 |
| P10-6 | 9, 11, 12 | P10-21, 24 | 6 |
| P10-7 | 11, 12 | P10-25 | 11 |
| P10-8 | 4 (the line), 8 | P10-26 | 4 |
| P10-9 | 6, 13 | P10-27 | 3, 14 |
| P10-10, question 33 | 4, 15 | P10-28 | 1 |
| P10-11, 12 | 4, 12 | P10-29 | 3, 11 |
| P10-13, question 32 | 2, 3 | CE2-1 | 10, 12, 13 |
| P10-14 | 2, 3 | Minor 6 of LP3b | 6 |
| P10-15 | 6, 10, 12 | | |
