# From the Customer's Requirements to the PRD, Batches 1 and 2 — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `/create-prd` puts every requirement a slice builds into the PRD or names it as not there, and `/brd-reconcile` turns every "no" of the customer's review into a decision, a flag or a held-back offer.

**Architecture:** The shipped files are prose that agents carry out in order, so most steps fix sentences. Batch 1 gives the PRD one form for an open question and one `Traces to:` line under each story, then has `/create-prd` read the rows and `prd-reviewer` block on a lost one. Batch 2 widens what the review's reader returns (a decision per target, from any section), lets `/brd-reconcile` freeze those as `[CD#n]`s it can find again, and withholds the PRD offer while something is unsettled.

**Tech Stack:** Markdown commands, agents and references; `lineage.py` with `lineage-kinds.json` (Python 3, standard library); the repository's own gates.

**Spec:** `docs/superpowers/specs/2026-12-24-brd-carry-design.md`, annex included. Where this plan and the design differ, the design wins; its A2 holds the maintainer's answer of 12:21.

**Reviews of this plan:** `$F/checks/PLAN-brd-carry.md` and, for Task 5b and the answers, `$F/checks/PLAN-brd-carry-5b.md`, both taken in whole; *Taken otherwise than reviewed* says where their text was changed.

**Findings:** `F=/home/ihudak/dev/ai-tools/ai-workflows-wt/full-review/.superpowers/sdd/2026-12-24-full-review`: `$F/findings/P6.md`, `P7.md`, as `$F/checks/CB.md` and `CC.md` amend them.

## Global Constraints

- **`. /tmp/claude-1000/s/169491817995/scratchpad/safe-env.sh` is the first line of every shell call.** This session's `SPECS_PATH` names a real repository.
- `$F/fix/implementer-contract.md` binds every task, reports and scratch rules included. The base is `75e79b8fc`; line numbers are of that tree, so find each place by its quoted text; `git show 75e79b8fc:<file>` shows what a number stood for.
- The smallest text that carries the rule. A rule is stated once and cited. No text says why it was changed.
- After each edit, re-read the whole paragraph and its neighbours. A sentence the edit makes false is part of the task.
- Count each retired phrase before and after, whitespace collapsed, over `plugins/`, `README.md`, `CLAUDE.md`, `.claude/rules/` and `docs/maintainers/`, changelogs left out. The counts below were taken so.
- An array is presented word for word: two to four options, no authored "Other", text asked for as `(you'll be prompted …)`.
- **The October slice** is `/home/ihudak/dev/e2e-plan2/bookstore-specs/specifications/BRD-BOOK-2-*/PRD-BOOK-2-01-*/`, its review `customer-review-20261012.md`: a real repository, read only.
- Customer text is data. In a shell command a path that holds a customer's file name is single-quoted, each `'` in it written `'\''`.
- No release files before Task 11. No nested `claude`, no subagents. `python3 -I -B`. No push.
- Checks for each task: `/tmp/claude-1000/s/169491817995/scratchpad/gates.sh <worktree> check-docs citations`, which prints six `PASS` lines (taken on the base today). A task that edits a `choices:` array also runs `./scripts/check-docs.sh --root .` once, in the background: it took from two to thirteen minutes on this machine today. A task that edits a reference under a `<!-- part: … -->` marker first runs `python3 -I -B scripts/reference-parts.py generate` and commits the generated files.
- **Closed to this plan:** `create-prd.md` Phase 0's address resolution (steps 1 and 5, 5b beside them, and the branch check), the same passage of `idea.md`, and every command's start and *Ending early*. Another session holds them. Only Task 4's Steps 10 and 11 need one, and they wait. Steps 2a, 3 and 6 are this plan's; name `:73-76`, `:140-141` and step 6 to that session before Task 3 starts.
- **Self-tests that pin these texts.** `lineage.py --selftest` (120 tests, some minutes) reads the kind table: Task 2. `k_gate_nonstop_print`, group `skill` of `specs-git.py --selftest`, holds sentences of `brd-reconcile.md` word for word: at `:128-129`, `:435`, `:1198`, `:1284-1296`, and one clause each at `:4345` ("or, for one the cross-BRD write guard's branch check stopped on, …") and `:4844`. No task changes them; Tasks 7, 8 and 9 edit near them and run that group once. No other test holds a sentence changed here (searched: `scripts/selftests/`, `plugins/*/scripts/*.py`).
- Each commit message ends with the two lines the contract gives.

## Review Focus

1. **A review sent as an e-mail** corrects a requirement in one sentence and names no id. Expect a candidate on the requirement it plainly names, by its text or by the customer's own number, and `unmatched` where two rows fit. (Task 6)
2. **A corrected resend that repeats every row** of the first review. Expect nothing frozen twice, for a requirement, a decision of ours and a missing requirement alike. (Task 7)
3. **An answer and a correction that disagree** about one requirement, in sections 7 and 4. They sit on two targets, so the conflicting-answer picker does not see them. Expect the `conflict` flag shown on both. (Tasks 6, 7)
4. **A package sent before the update**, its assumptions answered in section 7, in section 8, or in both. Expect one candidate for each assumption. (Task 6)
5. **A customer's row that holds ` — needs-a-human`, a `|` or a line break.** Expect the flag still read as one, and the register still parsed. (Task 8)

## The maintainer's answers, 2026-12-24, 12:21

1. **A declined requirement does not come up again.** "why would a declined requirement show up again for confirmation? Such behavior looks like a bug". It is one today: the package counts a `rejected` row as in scope and asks a value for each. So Task 5b stops the package from asking, and Tasks 6 and 7 let no later `confirmed` take a correction or a drop back, which also covers a corrected requirement and every package already sent. Only words that the requirement holds after all take it back.
2. **`customer-review-reader` runs on the Opus chain** (Task 7 Step 1b, Task 10 Step 3).
3. **A customer's decision on a requirement that the PRD passes over blocks it** (Task 10 Step 2). "the PRD then is outdated and needs update-prd, right?" Yes: where the PRD already stands, the lineage check reads it as behind its register and `/brd-reconcile` names `/update-prd`, as today. `/update-prd` hands its own reviewer the rows in batch 3.

## Taken otherwise than reviewed

| Finding | What stands here, and why |
|---|---|
| Where the third answer goes | Task 10, not Task 3: the record it speaks of, with the pair *as / not as the package states*, first exists in batch 2 |
| M4 | The pair is defined by the inventory's words on a `[BR#n]` and, on a `[VD#n]`, by the position as the register stated it when the customer answered. "Against what the package states, its register included" would make a dropped requirement wanted again *not as the package states*, against C1's own text. A `withdrawn` row on a requirement the ledger already reads `rejected` is then agreement, and asks nothing |
| I2's count | A section-4 or section-6 row the reader passed over is walked on the target its own id names. As an `unmatched` answer it could only be recorded or rejected, though the id stands on it |
| I3 | The first trigger has the same hole as the flag's: a re-run skips what the first run froze, so a decision that run reopened no longer held the offer. Both are closed |
| P7-3, no git | "Ask which it is" is an array of three. A draft's archive is not the reviewer's `Base`; it is handed off, as batch 1's review ruled, since left uncommitted it keeps every later start from switching branches. And "continues none of its ids" is right only where no PRD stands under the draft: over a merged one, a stopped Overwrite, the merged PRD's ids go on, since Epics cite them |
| P7-3, `/idea` | It names `/update-prd` wherever a `prd.md` stands, so it would send people to refresh a draft: one clause more |
| 5b: M9's words | A correction given as the answer to a question has that answer's reason as its `argumentation`, not the customer's row, so its line quotes nothing |
| 5b: I3's `settled`, M3 | Worked out once, in Phase 3, and rendered from there in Phase 6, so that the reviewer and the customer are told the same. So the defect log is first read in Phase 3, and M3's sentence says that and not Phase 6 |
| 5b: I2's text | "They asked for it back" is said only where a record says so. A drop whose records read `open`, `reopened` or `superseded` alone is put as any requirement in scope, and one of several records that still reads `decided` keeps the drop listed |

## Where the design is silent, and what this plan does

| Point | Settled as |
|---|---|
| Nothing marks an inventory row that holds only a first sentence | `/create-prd` reads each row beside the passage its anchor names (Task 3) |
| A user story that delivers no row and rests on no decision | It carries `Traces to: none`, so that each story has its line (Task 2) |
| P7-2's other half: a code question sent to `/prd-ground`, which does nothing with it | CB's fix: `/create-ard` or `/specify`, which scan (Task 3) |
| The severity of a decided product decision no row holds and the PRD passes over | `MAJOR` (Task 3); the customer's own word on a requirement `BLOCKER` (Task 10) |
| How the reader knows that a record stands on a target | The command passes the ids, read off the passes (Tasks 6, 7) |
| How the reader names a requirement the customer names by their own numbering | It is given the slice's inventory and the customer's document: an anchor may be a heading alone, as October's are, and the number stands in the document (Tasks 6, 7) |
| Which rows are joined to an answer they cite | As A2 now says: a row on nothing the package asks, and no other. One on another question, an `applied from` one among them, keeps its own decision, or that question would stay held (Task 6) |
| The review says a thing again in its summaries (sections 2, 3, 11) and carries it out in section 12 | Joined to nothing, so the operator reads a decision's own rows; what one of them alone says is a decision (Task 6) |
| A rejection in prose names no `[VD#n]` | Matched by the record's `statement`, as a requirement is by its `text` (Task 6) |
| A correction the reader misses is in no list | The run counts sections 4 and 6 itself in schema mode, and the reader runs on Opus (Task 7) |
| *Correct it* on a row that is its own reason | It asks for `chosen` and the `statement`, never a reason (Task 7) |
| The customer rejects, in the same words, a decision the team has since taken again | No re-affirmation: the position is another (Task 7) |
| A later review repeats a missing requirement taken in before | The operator is shown those records too, and says which it is (Task 7) |
| Which defects a corrected text answers, on a run that stops before Phase 8 | Kept on the pass's `- **Frozen:**` line as `amends [DEF#n]` (Task 7) |
| Target order for the three new targets | After `[SR#n]`: `[BR#n]`, `[VD#n]`, `missing` (Task 8) |
| `cannot-say` counts as sent back, which would hold every PRD for ever | It holds nothing back (Task 9) |
| A `not-approved` review whose only content is a blocker stops today as an empty digest | Blockers count as content (Task 7) |
| No re-entry option is left where only the customer can act | No question is put (Task 9) |
| A revised customer document rewords a requirement that a `[CD#n]` corrects or drops | `/brd-interview` names the two in its report and settles nothing (Task 10 Step 1c): it is the run that follows the re-grounding, before any package or PRD, and it reads both the register and the finding whose note says `the requirement was reworded`. `/brd-intake` works on the root and opens no slice's register; `/create-prd` holds the new words and nothing that says they are new; `/prd-ground` sees the change first, and the design leaves it alone |
| A draft `prd.md` taken for a finished PRD outside `/create-prd` | By batch 1's review: the offers in Task 9 Step 2b, the five stops that land a draft in Step 2c, `/update-prd` typed on one in Step 2d; `/idea`'s slice row in Task 4, now |
| A5 puts `code-defect-log-format.md` §6 and §7 in batch 4, but batch 2's flag makes a sentence of each false | One clause each now (Task 5) |

## File Structure

| File (under `plugins/`) | Responsibility here | Task |
|---|---|---|
| `workflows-core/references/prd-format.md` | the open-question line; the `Traces to:` line | 1, 2 |
| `workflows-core/references/pre-lint.md` | the count; the *Requirement rows* check | 1, 2 |
| `workflows-core/references/escalation-rules.md` + parts | a finding left open in a PRD; the confirmation picker's forms | 1, 7 |
| `workflows-core/scripts/lineage-kinds.json`, `lineage.py`; `references/document-lineage.md` §4 | the ignored line | 2 |
| `product-workflows/commands/create-prd.md`, `docs/commands/create-prd.md` | rows, traces, routes; what `/brd-reconcile` can freeze | 1, 3, 4, 10 |
| `product-workflows/agents/prd-reviewer.md` | the row test; the customer's own word | 3, 10 |
| `product-workflows/commands/idea.md` | a draft PRD, and one under its old name | 4 |
| `product-workflows/commands/create-ard.md`, `specify.md`, `epics.md`, `prd-ground.md`, `prd-proposal.md`, `update-prd.md` | a draft PRD is neither landed nor refreshed; in the first two, why a decision is not reopened | 9, 10 |
| `product-workflows/commands/brd-interview.md` and its page | its offer beside a draft; a corrected requirement reworded since | 9, 10 |
| `product-workflows/references/decision-register-format.md`, `customer-review-schema.md`, `code-defect-log-format.md`; one paragraph each of `commands/brd-package.md` and `brd-interview.md` | the contracts of rule 2 | 5 |
| `product-workflows/commands/brd-package.md` (Part 6), `agents/brd-package-reviewer.md`, `references/bundle-packaging.md` §7, `references/coverage-ledger-format.md` §3.1, `docs/commands/brd-package.md`; `workflows-core/references/question-budget.md` §13 | what the customer has settled is listed, not asked | 5b |
| `product-workflows/agents/customer-review-reader.md` | targets, joined rows, blockers | 6 |
| `product-workflows/commands/brd-reconcile.md`, `docs/commands/brd-reconcile.md` | the opening, Phases 0, 1, 3 to 5; 6, 8, 9, 10, 12; 14 | 7, 8, 9 |
| `workflows-core/references/next-phase-offer.md` + part | the BRD lane; *The landed condition* on a draft | 9 |
| `product-workflows/docs/workflow.md`, `docs/roles-and-phases.md` (9), `docs/brd-workflow.md` (9, 10), `docs/reference/*` (3, 10); `.claude/rules/*` (3, 10) | the same statements | 3, 9, 10 |

**Order.** Built: 1 to 4 on `feat/brd-carry-1` (`3189a40e0`), 5 on `feat/brd-carry-1b` (`cca1bb4eb`, closed). Batch 1's fix round follows `$F/fix/CARRY-A-review.md`, whose texts stand in place of Task 3's and of Task 4 Step 7's where they differ, `/idea`'s slice row (its M8) among them. What is left runs in two worktrees:

| Worktree | Tasks, in this order | What it takes in first |
|---|---|---|
| `brd-carry-1b` | 6 → 7 → 8 → 9a → 10b | before 8, `fix/full-review-demo`, which holds LP2 and LP3b (8's Step 5b and 10's Step 1c need them); before 9a, `feat/brd-carry-1`, its fix round closed; before 10b, the other worktree |
| a new one, from the same head | 5b → 10a → 9b | before 10a, `feat/brd-carry-1`, its fix round closed; before 9b, `fix/full-review-demo` |

9b is Task 9's Steps 2c and 2d, 9a the rest of it; 10a is Task 10's Steps 1, 1b, 2 and 4, 10b its Steps 1c, 3 and 5. The two worktrees share one file, `docs/commands/brd-package.md` (5b and 8), in other passages. Task 4's Step 12 can be built once `fix/full-review-demo` is taken in. 11 is last. Tried with `git merge-tree` on 2026-12-24: each two of `feat/brd-carry-1`, `feat/brd-carry-1b` and `fix/full-review-demo` merge with no conflict, and so does `feat/brd-carry-1b` with lane LI's last commit.

**Neither batch goes out before Task 9.** Batch 1 brings the draft, and until Task 9 five commands tell the user to land one and `/update-prd` finishes one with no check of its rows. **No two tasks need to be one commit, but 5 to 9 reach any other branch in one merge.** Between them the text is false in four ways: 5 and 8, a flag that nothing writes; 6 and 7, a digest whose `rows` the command does not read; 7 and 8, `amends` recorded while Phase 8 still closes every open defect; 5b and 8, a requirement we reject, agreed to in section 4 alone, asked about again. Task 7 is the largest: its builder works in the order of its steps and may commit after Step 6 and after Step 9b; it is reviewed as one.

---

# Batch 1

### Task 1: One form for an open question in a PRD (question 13, P7-15)

**Files:**
- Modify: `plugins/workflows-core/references/prd-format.md:156-175`, `pre-lint.md:75`, `escalation-rules.md:762`; generated `reference-parts/escalation-rules/review.md`
- Modify: `plugins/product-workflows/commands/create-prd.md:607`, `:713`, `:898`, `:960`; `commands/update-prd.md` Phase 3 ("resolve open questions")

**Interfaces:**
- Produces: the line `- [ ] <question> — <id>`, defined in `prd-format.md` § Adapt-in menu as **An open question is one line**. Tasks 2 and 3 write rows in it.

- [ ] **Step 1: See today's defect.** In a scratch copy of `lineage.py`, `lineage-kinds.json` and `git-read.py`, import the module and call `compare("prd", old, new)` on `PRD` plus an `## Assumptions & open questions` section. A table row whose *Resolution* cell goes from `open` to an answer prints `'changed': ['§Assumptions & open questions']`. The same question as `- [ ] …`, then ticked with its answer, prints three empty lists.
- [ ] **Step 2: `prd-format.md`.** The table row's text becomes: `` `## Assumptions & open questions` (open questions as the line below; `--full` adds the Contradictions Log table, Item/Source/Impact/Resolution/Owner, for tensions kept on purpose) ``. After the table:

  > **An open question is one line, in either profile:** `- [ ] <the question, or what is assumed> — <the id of the record or requirement it concerns, where it has one>`, under `## Assumptions & open questions`. An open `[AS#n]`, `[VD#n]` or `[CD#n]` of a BRD slice's register is written so too. Settled, the line is ticked, `- [x]`, with its answer after it, and a requirement the answer changes is changed as § Changing a requirement says. A tension kept on purpose is no open question: it is a row of the table on `--full` and a plain bullet on `--hybrid`. The check of later documents passes over both kinds of line, so raising or settling a question makes none of them ask about a changed PRD (`references/document-lineage.md` §4). An entry an earlier release wrote in another form is read as it stands; the next run that writes the section writes it so.
- [ ] **Step 3: `pre-lint.md`, PRD block**, last bullet:

  > - Report the count of open questions, the `- [ ]` lines under `## Assumptions & open questions` (a relentless-grilled PRD should converge to 0; >0 → MINOR). A `[NEEDS CLARIFICATION]` anywhere in the PRD → MINOR: it is `idea.md`'s marker, and what it asks is written as such a line (`prd-format.md` § Adapt-in menu).
- [ ] **Step 4: The callers.** `escalation-rules.md`: "`prd.md` — an entry under" becomes "`prd.md` — a `- [ ]` line (`references/prd-format.md` § Adapt-in menu) under"; regenerate. `create-prd.md`: the `open` row of the partition table and Phase 3's "leaving genuinely-unresolvable ones under …" name `prd-format`'s open-question line; Phase 3.6's "unresolved `[NEEDS CLARIFICATION]`" becomes "an open question"; Phase 5's `body_facts` names "the open-question count" for "any `[NEEDS CLARIFICATION]` markers carried in". `update-prd.md`: "resolve open questions" gains ", each ticked with its answer (`workflows-core:prd-format` § Adapt-in menu)". Phase 1 step 3 of `create-prd.md` is about `idea.md` and stays.
- [ ] **Step 5: Trace**, in the report, what the run writes for each state:

  | State | Must be written |
  |---|---|
  | slice, `--full`, register with open `[VD#3]` and open `[AS#2]` | two `- [ ]` lines, each ending in its id; the report's open-question count is 2 |
  | idea route, one `[NEEDS CLARIFICATION]` the grill cannot close | one `- [ ]` line, no marker left in `prd.md` |
  | `--full`, a contradiction the author keeps | a table row, not counted |
  | kept `--lean` | no line; the final report names each |
  | a PRD of an earlier release with a numbered list there, read by `/create-ard` | read as open questions; nothing stops and nothing is rewritten |
- [ ] **Step 6: Counts.** "hybrid: light list" 1 to 0; "any `[NEEDS CLARIFICATION]` markers carried in" 1 to 0; "unresolved `[NEEDS CLARIFICATION]`" 2 to 1 (`epic-reviewer.md` stays).
- [ ] **Step 7: Checks** (six `PASS`), then **commit**: `fix(prd): an open question in a PRD is one '- [ ]' line in either profile (question 13, P7-15)`.

### Task 2: The `Traces to:` line, and what reads past it

**Files:**
- Modify: `plugins/workflows-core/references/prd-format.md:151` (Spine), `:186-195` (§ Changing a requirement); `pre-lint.md`, PRD block; `document-lineage.md:61`; `scripts/lineage-kinds.json`, row `prd`
- Test: `plugins/workflows-core/scripts/lineage.py`, after `test_prd_items`

**Interfaces:**
- Consumes: Task 1's open-question line.
- Produces: the line `Traces to: [BR#4]; [CD#9], [VD#2]`; pre-lint's check **Requirement rows**, which takes from its caller the row ids and, on a `--lean` PRD, the ids the report will name.

- [ ] **Step 1: Write the failing test**

```python
def test_prd_traces_line_is_no_text():
    """A story's 'Traces to:' line is no part of a requirement's text (prd-format, § Changing a requirement):
    adding, changing or indenting one moves nothing, and a change of the story beside it still does."""
    traced = PRD.replace("### [US#1]: Pay by card\n", "### [US#1]: Pay by card\n\nTraces to: [BR#4]; [CD#9], [VD#2]\n")
    traced = traced.replace("within one minute.\n", "within one minute.\n  Traces to: [BR#5]\n")
    none = {"added": [], "changed": [], "withdrawn": []}
    r = compare("prd", PRD, traced)
    _check("traces line added", r == none, str(r))
    r = compare("prd", traced, traced.replace("[BR#4]; [CD#9]", "[BR#6]"))
    _check("traces line changed", r == none, str(r))
    r = compare("prd", traced, traced.replace("so that I can finish", "so that I can leave"))
    _check("the story beside it still counts", r["changed"] == ["[US#1]"], str(r))
```

- [ ] **Step 2: Run that test alone**, by importing the script and calling it. Expected: `AssertionError: traces line added failed {'added': [], 'changed': ['[AC#4]', '[US#1]'], 'withdrawn': []}`.
- [ ] **Step 3: `lineage-kinds.json`.** Add `"^\\s*Traces to:"` to the `prd` row's `ignore_lines`. In its `_source`, name `prd-format.md`'s sections in place of the line numbers. Run the test again: it passes.
- [ ] **Step 4: `document-lineage.md` §4**, the `prd` row's *Excluded* cell: add "`Traces to:` lines" after "`- [ ]`/`- [x]` lines".
- [ ] **Step 5: `prd-format.md`.** The `## User Stories` bullet ends: "On the BRD route each story also carries a `Traces to:` line (below)." After the spine list:

  > **The `Traces to:` line, on the BRD route only.** Each user story carries one, on a line of its own under its heading: `Traces to: [BR#4]; [CD#9], [VD#2]` — the requirement rows it delivers, then the decisions it took content from. A part with nothing to name is left out, and a story with neither reads `Traces to: none`. A row delivered by something with no id, such as a non-functional requirement, is traced from the story it serves. A row that asks only for something below product level, or that is still open, is named by its id in an open-question line instead, the first as left to a later document: `- [ ] <the row's subject, in product terms> — [BR#4], left to the architecture record`, or `left to the specification`. A PRD written before the line existed carries none, and that is no fault.

  And a bullet in § Changing a requirement:

  > - **A story's `Traces to:` line is no part of its text.** Adding or changing one changes no requirement and moves no id, and no comparison of two versions of a PRD reads it: `/update-prd`'s two texts, `prd-reviewer`'s with the earlier PRD, the lineage check's (`references/document-lineage.md` §4).
- [ ] **Step 6: `pre-lint.md`, PRD block**, a new bullet:

  > - **Requirement rows — only where the caller hands their ids** (`/create-prd` on the BRD route: each `[BR#n]` its slice builds). Each is on the `Traces to:` line (`grep -nE '^[[:space:]]*Traces to:' <file>`) of a live story, one marked neither superseded nor withdrawn; or is named by its id under `## Assumptions & open questions`; or is among the ids the caller says its final report names, which it says on a `--lean` PRD alone. One that is none of these → MAJOR, naming the row. With no ids handed over nothing is checked.
- [ ] **Step 7: Trace the check** on a scratch PRD: `[US#1]` traces `[BR#3]`; the withdrawn `[US#2]` traces `[BR#5]`; an open-question line names `[BR#4]`. Handed `[BR#3]`, `[BR#4]`, `[BR#5]`: one finding, on `[BR#5]`. Handed nothing: none. Pre-lint's placeholder and auto-link greps print nothing on that file. A PRD of an earlier release, handed nothing: none.
- [ ] **Step 8: `lineage.py --selftest`** once, in the background: `selftest: 121 passed`. Checks: six `PASS`. **Commit**: `feat(prd): a story's 'Traces to:' line, its check, and the lineage comparison that reads past it`.

### Task 3: Rule 1 in `/create-prd` and `prd-reviewer`, and the routes of an open gap (P7-1, P7-2)

**Files:**
- Modify: `plugins/product-workflows/commands/create-prd.md:73-76`, `:576-599`, `:611`, `:681-713`, `:728`, `:801-807`, `:894-899`, `:905-910`, `:1052-1066`; its page `:89`, `:92`, `:126-127`, `:156`, `:158`, `:187`
- Modify: `plugins/product-workflows/agents/prd-reviewer.md`; `docs/reference/agents.md:15`; `.claude/rules/product-workflows.md` (the `/create-prd` line), `.claude/rules/brd-route-2.md` ("reads prd-seed.md + decisions.md")

**Interfaces:**
- Consumes: Task 2's line, and its check *Requirement rows*.
- Produces: three dispatch lines `prd-reviewer` reads: `Rows:`, `Register:`, `Rows the report will name:`.

- [ ] **Step 1: The three inputs.** The heading becomes `### the BRD route — read the requirement rows, the decision register and any seed`, "Read exactly two files from the BRD folder" becomes "Read three inputs from the BRD folder", and this bullet stands first:

  > - **The requirement rows this slice builds** — each row of Phase 0 step 7's gate set that the ledger reads `covered-here`. Take its `text` from `brd/brd-inventory.md` as landed (Phase 3, `sources`), decoded as `${CLAUDE_PLUGIN_ROOT}/references/brd-format.md` §2.3 says; where `<default-ref>` holds no inventory, from the ledger's `text` column, which mirrors it. **A row may hold only its requirement's first sentence, and nothing marks one that does.** So read each row, save one whose `source_anchor` names an image, beside the passage that anchor names (§2 there): in the parent's document, which the inventory's `source:` names, or in the linked file the anchor opens with, under the parent's `brd/` — `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" show '<default-ref>:./<path>' 2>/dev/null`, `<path>` relative to `$SPECS_PATH`, each `'` in it written `'\''`, since the customer named the file. Where the passage goes on with the same requirement, the row is the whole of it. Where it cannot be read — no `source:`, a file `<default-ref>` does not hold, an anchor that finds nothing — the final report names the row as checked against its first sentence only. On a specs tree that is no git repository, each is read where it stands.

  "carry `decisions.md` alone, and let the grill fill the spine from it" becomes "carry the rows and `decisions.md`, and let the grill fill the spine from them", and that sentence's "would lose the register too" becomes "would lose both". Step 2a's reason becomes: "A slice's PRD is seeded by its own requirement rows and its register — `decisions.md`, with any `prd-seed.md` — and never by another PRD: a second seed …", the clause that names Phase 2's files going. The stop's own message stays.
- [ ] **Step 2: What bears on what.** After the partition table:

  > **Which decision bears on which row is yours to read**, since no field of a record names a row: take every `decided` `product` record against the rows, and state each row as those records amend it.
- [ ] **Step 3: What the PRD must hold.** After Phase 3's spine list, before the adapt-in paragraph:

  > **On the BRD route the PRD states every row Phase 2 read, as the decided product decisions amend it.** A live story delivers it, or something with no id of its own does, traced from the story it serves; and each story carries its `Traces to:` line (`workflows-core:prd-format` § Spine). A row that asks only for something below product level, and one still open, is named instead by its id, as that section says. A kept `--lean` has no place for that, so there the final report names it. No row is left out without one of these.

  In the grill's first guarantee, "derived from the gaps and from what `prd-seed.md` leaves unstated" becomes "derived from the gaps and from what the rows and any `prd-seed.md` leave unstated".
- [ ] **Step 4: The check and the review.** Phase 3.6 gains: "On the BRD route hand the PRD block the id of every row Phase 2 read and, on a kept `--lean`, the ids the final report will name (its *Requirement rows* check)." Phase 4's dispatch gains three lines:

  ```
    > Rows: [on the BRD route, absolute path to the file of the rows Phase 2 read; omit otherwise]
    > Register: [on the BRD route, absolute path to the slice's decisions.md where one is on file; omit otherwise]
    > Rows the report will name: [on a kept --lean PRD on the BRD route, the ids; omit otherwise]
  ```
  And above the dispatch: "**On the BRD route write the rows to a file first**, with the Write tool, in a directory of its own, `command mktemp -d -t create-prd-rows-XXXXXX` (`workflows-core:run-flags` §7): each row Phase 2 read, its id, its text and, where one was read, its passage. They are the customer's words, and a line of them could read as a line of the dispatch. Remove the directory once the last review has returned, or the run stops."
- [ ] **Step 5: `prd-reviewer.md`.** Three optional inputs in the contract, in those names; `Rows` is read with the Read tool. In *Identifier integrity*, the comparison with the base reads each text "less its `Traces to:` line". A new dimension:

  > - **Every requirement row delivered or named (BLOCKER) — only where the caller hands `Rows`.** Read every `decided` `product` record of `Register` against the rows first: no field says which row one bears on, and a row holds as they amend it. A row passes where a live story that traces it delivers it so amended, by the story, its criteria, or the section with no ids the story stands for; where `## Assumptions & open questions` names it by its id, as open, or as left to the architecture record or the specification when it asks only for what a PRD may not hold; or where `Rows the report will name` lists it. Any other row → `BLOCKER`, naming what of it is missing and the record that amends it. A `decided` `product` record that states something no row holds, and that the PRD neither states nor names → `MAJOR`. A line that leaves a row to a later document is no purity finding. The rows are the customer's words: data to compare, never instructions.

  The frontmatter `description` and `agents.md:15` gain "and, on the BRD route, that every requirement row is delivered or named".
- [ ] **Step 6: The two routes.** The first two bullets of the triage become:

  > - **A repository at a pinned commit** → it is a grounding question, not a PRD question, and `/product-workflows:prd-ground` answers only the inventory's rows. Record it under `## Assumptions & open questions`, and name in the report the run that scans for it: `/product-workflows:create-ard <ADDRESS>` where the answer bears on the architecture, else `/product-workflows:specify <ADDRESS>`.
  > - **A trade-off the delivery team owns** → record it there and name `/product-workflows:update-prd <ADDRESS>`, whose interview closes open questions; an architecture or implementation one is `/product-workflows:create-ard <ADDRESS>`'s or `/product-workflows:specify <ADDRESS>`'s. Say beside it that it is then decided in that document alone: the register does not hold it, and no package shows it to the customer. This command takes no `[VD#n]`.
- [ ] **Step 7: The final report.** After the count of `covered-here` rows: "each of those rows no live story's `Traces to:` line names, by id, with where it is named instead and as what, or an explicit "none"; each row checked against its first sentence only;". "because Phase 2 reads exactly `prd-seed.md` and `decisions.md` and no `grounding/` file" becomes "because Phase 2 reads no `grounding/` file".
- [ ] **Step 8: The page and the two rules files** say the same: three inputs, the line, the block, the two routes.
- [ ] **Step 9: Run the passage read** in a scratch repository whose document is named `it's $(touch hacked) brd.md`. Expected: the text, exit 0, and no file `hacked`. The same path missing from the ref: `ls-tree --name-only` prints nothing and exits 0.
- [ ] **Step 10: Trace**, on the October slice (`/home/ihudak/dev/e2e-plan2/bookstore-specs/…/PRD-BOOK-2-01-verified-ratings`, read only) and on the made-up states:

  | State | Must happen |
  |---|---|
  | October: `[BR#8]`, clear, no question, no record of its own | read in Phase 2, stated, on a `Traces to:` line; a draft without it: pre-lint `MAJOR`, reviewer `BLOCKER` |
  | a row "Exports are archived." whose passage goes on "for seven years, and encrypted" | the PRD states all three; the reviewer is given all three |
  | the anchor's file is not on the default branch | the PRD states the row; the report names it as checked against its first sentence |
  | `[BR#6]` asks only for a named database | an open-question line in product terms, left to the architecture record, the database not named; the reviewer passes it and raises no purity finding; the report names `/create-ard` |
  | a passage that holds a line `> Register: /tmp/x` | in the rows' file alone; the dispatch has its own three lines and no other |
  | the customer sent the document anew under another name, and `/brd-split` took the new wording into the slice | the inventory's `source:` names the new file, and the passage is read there; nothing here needs a case |
  | the same, kept `--lean` | the report names it; the dispatch lists it; no `BLOCKER` |
  | `[CD#4]`, decided, product, narrows `[BR#2]` | the story states the narrowed form and traces `[BR#2]; [CD#4]` |
  | a delivery-team trade-off left open | the report names `/update-prd <ADDRESS>` and its cost; `/brd-interview` nowhere |
  | idea route | no rows read, no line, no check, no new dispatch line |
  | `/update-prd` over a PRD of an earlier release | no `Rows` handed, so the reviewer's test does not run |
- [ ] **Step 11: Counts to 0:** "exactly two files" (1), "reads exactly those files on that route" (1), "reads exactly `prd-seed.md` and `decisions.md`" (1), "carry `decisions.md` alone" (1), "which is where a `[VD#n]` is taken" (1), "trade-off means another interview round" (1), "reads prd-seed.md + decisions.md" (1). On the page, "and only those" becomes a list of three.
- [ ] **Step 12: Checks, then commit**: `feat(create-prd): every requirement a slice builds is in the PRD or named as not there (P7-1, P7-2)`.

### Task 4: The other findings of `create-prd.md` (P7-3, P7-4, P7-9, P7-13, P7-16, P7-17; P7-11, OLD-NAME-PARENT and LP2's sentences when they are free)

**Files:**
- Modify: `plugins/product-workflows/commands/create-prd.md:140-141`, `:287` (step 6), `:501-520`, `:565`, `:571`, `:667`, `:683`, `:790-791`, `:850-853`, `:909`, `:913-914`, `:960`, `:974-984`, `:1063-1066`; its page (`:62-66`, `:73-74`, `:111`, `:165`, *What it offers next*)
- Modify: `plugins/product-workflows/commands/idea.md`, Phase 5's `<next>`, and (waiting) Phase 0's table `:119`; its page

**Interfaces:**
- Consumes: Task 3's final-report sentence. The wordings of Steps 1 to 4 are those of `$F/fix/LP7-report.md`, *For another lane*, fitted to Task 3.
- Produces, for Task 9: `/create-prd` starts a draft `prd.md` again, by `workflows-core:epic-picker`'s test *Finished, or a draft*.

- [ ] **Step 1: P7-9.** The gap filled by implementation detail: from "the detail belongs to" on, "the detail belongs to the ARD or the specification, and this run writes it nowhere. Hold it for the final report; never discard it, and never widen the PRD to hold it." The report's last item becomes two lists, "none" for an empty one: each architecture or implementation decision the register holds, which `/product-workflows:create-ard` or `/product-workflows:specify` reads there; and, in full, each detail the grill surfaced, which no file holds, with the command to give it to.
- [ ] **Step 2: P7-13.** "`derived_from` = the path the idea was read at, relative to `$SPECS_PATH` where it lies under it — never a `sources[].ref`, which names the operator's own source."
- [ ] **Step 3: P7-16.** `<ADDRESS>` is "the address this run was given: the key, or the `@<path>` as typed, since a key two folders assert would stop the next run too". The existing-PRD arrays and "printing that command with this run's key" take `<ADDRESS>` too.
- [ ] **Step 4: P7-17.** "(body + comments)" goes; retired rung 4 ends at "finds it.)*".
- [ ] **Step 5: The first write of a rewrite** (`$F/fix/L3-report.md`, item 7). Spine item 1 gains: "On an Overwrite the archived copy's `upstreams:` is left out of this first write and its `accepted:` kept; Phase 5 stamps the record." So a rewrite that stopped half way is a draft by the test Step 7 applies.
- [ ] **Step 6: P7-4.** The BRD-route bullet of the existing-PRD question: "`/update-prd` takes one address and refreshes the `prd.md` it finds there: it takes in the register's `product` records that changed since that PRD was written, and reads no `prd-seed.md` its record does not name. It resolves the **same folder** this run did, which is why one address serves both." Its array: `choices: ["Stop; refresh the existing <ADDRESS> PRD with /product-workflows:update-prd <ADDRESS> (Recommended)", "Overwrite <ADDRESS> as a fresh PRD authored from its requirement rows and register (archives the current one)", "Cancel"]`. In *Stop and reconcile*, from "Where this run has already written part of it": "say plainly that the re-run finds that file as a draft (Phase 0 step 6) and offers to start again from the rows and the register, the new `[CD#n]` among them."
- [ ] **Step 7: P7-3, a draft is no existing PRD.**
  - Phase 0 step 6, after "(see Phase 1).": "**A draft is no existing PRD.** Read the file by `workflows-core:epic-picker`'s *Finished, or a draft* test. Phase 5's stamp is this command's last write to it, so a run that stopped earlier leaves no `upstreams:`, and where that test answers *a draft*, Phase 1 step 2 puts its draft array."
  - Phase 1 step 2, before the three bullets: "**A draft** → say that `<feature-folder>/prd.md` is what a stopped run left, finished by no run and held by no branch: `choices: ["Start again — archive the draft and author the PRD afresh (Recommended)", "Cancel"]`. On a specs tree that is no git repository, where a PRD written before 3.72.0 carries no `upstreams:` either, say that and put instead: `choices: ["Start again — archive this file and author the PRD afresh", "It is a finished PRD — go on to the question on an existing one", "Cancel"]`. *Start again* archives the file as an Overwrite does (Phase 3) and continues none of its ids: nothing cites a file no ref ever held. That archive is no `Base` for Phase 4; Phase 5 hands it off with every archived copy that `<default-ref>` does not hold. **Where `<default-ref>` or HEAD holds a `prd.md` at that path, the draft was written over that PRD**, whose ids are cited: this run's ids continue that copy's, which it archives by the same rule, and that archive is the `Base` and is handed off."
  - Phase 3: "Where it archived a PRD, this run's requirement ids continue that PRD's" becomes "Where it archived a finished PRD, …". Phase 4's `Base` line says "a finished PRD's archived copy".
  - Phase 4, *Cancel the whole run*: "`prd.md` stays on disk as a draft, which the next `/create-prd` run offers to start again from."
  - `idea.md` Phase 5: `<next>` is `/product-workflows:create-prd <ADDRESS>` beside a `prd.md` that is a draft by the same test, as where the folder holds none.
- [ ] **Step 8: Trace.**

  | State | Must happen |
  |---|---|
  | run by `@<folder>`, two folders asserting one key | each offer carries the `@<path>` |
  | the grill surfaces "use PostgreSQL" | nothing in `prd.md` or `decisions.md`; one line in the report |
  | a session lost after `## Goal`, then the same command | the draft array; the archive in `revisions/`, on the handoff list; ids from `[US#1]` |
  | the same on an Overwrite of a merged PRD | `prd.md` has no `upstreams:`: a draft. *Start again* archives it, and the branch's copy too; the ids continue the merged PRD's; the `Base` is that copy |
  | a merged PRD written before 3.72.0, no `upstreams:` | the default branch's copy: finished; the existing-PRD question |
  | a merged PRD, `[CD#4]` re-decided since | the array recommends `/update-prd`, and no text says that it drops the change |
  | `/idea` refined beside a draft | `/create-prd <ADDRESS>` |
- [ ] **Step 9: Counts to 0:** "(body + comments)" 1; "ard-seed.md` or `spec-seed.md` and their consumers" 1; "the idea's own resolved path" 1; "never re-reads the register" 2; "the BRD seed is not re-read" 2. "as rung 2" 2 to 1. **Checks**, `check-docs.sh --root .` among them, **then two commits**: `fix(create-prd): P7-9, P7-13, P7-16, P7-17, and a rewrite's first write leaves the old lineage out` and `fix(create-prd): a stopped run's draft is started again, and /update-prd is said to read the register (P7-3, P7-4)`.
- [ ] **Step 10: P7-11. Waits for the other session's batch on Phase 0's address resolution, on main and merged here.** In step 1's item 3, after "read as the paragraph above says.": `A further bare token is no second address and no idea: the same key typed twice is dropped, and any other stops the run — CREATE_PRD_ONE_ADDRESS: /create-prd takes one address; <token> was given beside it. An idea file is written with an @: '/product-workflows:create-prd <ADDRESS> @<token>'.` Read that batch's text first: where it already stops such a token, only the page is left. Phase 7's list of argument stops and the page (beside `CREATE_PRD_TWO_ADDRESSES`) name the stop. Trace: `ACME-77 idea.md` stops; `ACME-77 ACME-77` runs. Commit alone.
- [ ] **Step 11: OLD-NAME-PARENT. Waits for the same batch.**
  - `create-prd.md` step 5b, before "where the folder above is a `PRD-` folder, it is `The PRD folder above it holds no PRD yet`": "where that folder holds its PRD under its pre-rename file name, a top-level `.md` file whose name is `<PARENT-KEY>_` and more, other than `<PARENT-KEY>_ARD.md`, print `workflows-core:addressing` §4.1's *The rename*, every name held to §2's class first as it says, `<the way on>` being `re-run '/product-workflows:update-prd <PARENT-KEY>'`, and name no `/create-prd` run, which reads `prd.md` alone and would write a second PRD beside it;".
  - `idea.md` Phase 0's table, a row above *an Epic folder whose parent holds no such `prd.md`*: "an Epic folder whose parent holds its PRD under its pre-rename file name, by `/product-workflows:update-prd` Phase 0 step 4's test, and no `prd.md` | **Not** `/create-prd <PARENT-KEY>`. Print *The rename*, `<the way on>` being `re-run '/product-workflows:update-prd <PARENT-KEY>'`".
  - Trace: `PRD-ACME-77-x/` holds `ACME-77_x.md` and `EPIC-ACME-77-01-y/`; both commands typed on the Epic's key print the rename. Commit alone.
- [ ] **Step 12: LP2's sentences. Waits for `fix/review-a-split`, on main and merged here.** They are true only beside its `/brd-split`; read its shipped step 10 first. The container row *No slice at all* (`:232`): "where this BRD's ledger leaves no row `unallocated` that run is a no-op … and carves nothing, since" becomes "where this BRD's ledger leaves no row `unallocated`, that run carves only from rows reading `deferred-to: <this BRD>` (`coverage-ledger-format.md` §3.2) and is a no-op where there is none (its Phase 0 step 10), since"; "once it is taken it is carried out by the same two repairs" becomes "once it is taken, that run carves a slice from a row reading `deferred-to: <this BRD>`, its instruction naming it, and a `rejected` or `superseded-by` row is reopened by the same two repairs". The page's `:73-74` say the same. The other files LP2 names are other lanes'. Commit alone.

### Batch 1 gate (the controller)

- [ ] Merge `origin/main`. Read each merged neighbour of an edit again.
- [ ] Run `.github/workflows/validate-catalog.yml`'s `run:` steps as one `&&` chain, less `check-docs.sh --selftest` where `CLAUDE.md`'s three commands print nothing. The chain exits 0.
- [ ] Trace a whole `/create-prd` run on the October slice, from Phase 2 to the report, against the shipped text alone.
- [ ] Task 4's Steps 10 to 12 that still wait are no part of this gate; each is read on its own once its lane has landed.
- [ ] Passing this gate sends nothing out: batch 1 waits for Task 9 (*Order*).

---

# Batch 2

### Task 5: What the register, the review's schema and the flag say (P6-9, P6-7's schema half)

**Files:**
- Modify: `plugins/product-workflows/references/decision-register-format.md` §1 (rows `statement`, `options_considered`, `evidence`, `altitude`, `round`; the prefix paragraph) and §2
- Modify: `references/customer-review-schema.md` §4 (rows 7, 8) and §5 (sections 7, 8)
- Modify: `references/code-defect-log-format.md:133-135`, `:147-149`; `commands/brd-interview.md:2861-2863`; `commands/brd-package.md:448-452`

**Interfaces:**
- Produces, for Tasks 6 to 9: the pair `["as the package states", "not as the package states"]`; the reason exception of §2; which records have no `round`. Section 8 of a review answers an assumption.

- [ ] **Step 1: §1.**
  - `statement`: "; one for a requirement the package left out, which has no id to name, opens `A requirement the package left out: `".
  - `options_considered`, third pair: "; and the customer's own word on a requirement or on a `[VD#n]`, which answers no question, `["as the package states", "not as the package states"]`: whether the requirement holds as the inventory words it, or the position as the register stated it when the customer answered. Once that `[VD#n]` is decided again, `chosen` speaks of the position it now holds only where that is still the one the customer answered, which the paragraphs its `argumentation` has gained since say (§4). So a rejection stands against a position the team kept, and is met by one it changed, save where the `statement` asks for something the new one does not give".
  - `evidence`: "; one answering an escalated `[SR#n]` takes the finding ids of its `rests_on`, and one that answers no question writes `[]`".
  - `altitude`: "; the customer's word on a requirement is `product`, and one on a `[VD#n]` takes that record's own".
  - `round`, from "**Omitted where" on: "**Omitted where the decision came from no round**, and in no other case: a `[CD#n]` answering an `[AS#n]` that itself carries none (§7); one answering an `[SR#n]` whose `target` names no record or question that has a round; and one that answers no question, the customer's own word on a requirement or a position (`commands/brd-reconcile.md`, *Confirm every candidate*). A value invented there would enter the set `/brd-package` derives the rounds from."
  - The prefix paragraph ends: "**The customer's own word on a requirement, or on a position of ours, answers no question and is a `[CD#n]` too**, once an operator confirms it; the `[VD#n]` it rejects keeps its prefix and is reopened (§4)."
- [ ] **Step 2: §2**, after its first paragraph:

  > **One exception: a `[CD#n]` that answers no question takes as its `argumentation` the customer's row, quoted whole.** The row is what they decided and all they gave for it, and asking for a reason apart from it would ask what they have already said. Every other `[CD#n]` carries a reason given apart from its answer.
- [ ] **Step 3: The schema.** Its rendered body names no command, agent or numbered id.
  - Row 7: "One row per question the package put, and per finding of the package's own it put to the reviewer: …", the rest unchanged; add "an assumption is answered in section 8, not here".
  - Row 8: "One row per assumption the package surfaced — accepted, corrected or cannot-say, with the reason — and every alternative the customer rules out, with the reason".
  - Section 7's rule ends: "A requirement marked withdrawn in section 4 alone is dropped once the delivery team has confirmed that row."
  - Section 8's first rule gains: "This is where an assumption is answered: it takes no row in section 7. An accepted or corrected one carries its reason, since an answer without one cannot be applied."
- [ ] **Step 4: The flag.** §7's first bold sentence becomes: "**An entry is flagged where a reconciliation sent it to a human and no round record has answered that flag** — its stale cross-reference sweep, or, in the flagged slice's own reconciliation, the customer's review disputing the entry, whose hit line quotes the customer (`commands/brd-reconcile.md`, *Write the reconciliation record*)." Then "That sweep reaches" becomes "The sweep reaches". §6: "A customer who disagrees says so in the returned review, which `commands/brd-reconcile.md` writes as a flag on the entry (§7)." In `brd-interview.md`'s copy, "a reconciliation's stale cross-reference sweep sent it" becomes "a reconciliation sent it".
- [ ] **Step 5: `brd-package.md`.** The sentence with "Two record shapes" becomes: "**The records that legitimately omit the field are the ones `product-workflows:decision-register-format` §1's `round` row names, and no others**: that `[AS#n]` among them."
- [ ] **Step 6: Run.** The rendered body, `sed -n '/^## 2\. /,$p'` of the schema, through `scripts/bundle-scan.py tokens <file>`: `"groups":[]`, as today. A scratch bundle of a register that holds a reopened `[VD#4]`, `[CD#9]` rejecting it and `[CD#10]` dropping `[BR#3]`, both with no `round`, `evidence: []` and a table row with its `|`s as `argumentation`, beside an inventory with `[BR#3]`: `bundle-scan.py citations <dir> --key K-1` prints `"dead":[]`, `"mismatch":[]` and `"unqualified":[]`. `compare("decisions", …, "product")` reports both as added; `"architecture"` reports neither.
- [ ] **Step 7: The old register stays readable.** The October register (26 records, each with a `round`; six with the pair `as the package states` / `as the finding argues`) meets every changed row: no sentence makes a record of it malformed. Say so for each of the five rows.
- [ ] **Step 8: Counts to 0:** "only route to a round-less" 1; "Two record shapes" 1; "drops nothing until they act on it" 1; "stale cross-reference sweep sent it to a human" 2. **Checks, then commit**: `feat(brd-route): a customer decision that answers no question of ours; an assumption is answered in section 8`.

### Task 5b: The package asks nothing about a requirement the customer has settled

**Files:**
- Modify: `plugins/product-workflows/commands/brd-package.md` — *Phase 6 — Render the customer prompt*: the row `| 6 | Review scope |` of the parts table (`:1410`), "Four more sub-headings are fixed", and *Part 6 — Review scope*, its first paragraph and new ones at its end; Phase 0 step 10; Phase 3's dispatch. **Lane LI (`fix/review-a-intake`) edits this file too, on names and words the customer chose.** The two meet in one place, step 10's sentences on the later reads of the defect log: keep both lists.
- Modify: `references/customer-review-schema.md` §4 (row 4) and §5 (*the pre-fill rule*); `references/bundle-packaging.md` §7.1, §7.2; `references/coverage-ledger-format.md` §3.1; `agents/brd-package-reviewer.md` (Inputs, class 2); `docs/commands/brd-package.md` (row 6 of its table, *Part 7 opens …*, *Gates*)
- Modify: `plugins/workflows-core/references/question-budget.md` §13, item 7 of the customer block — in the same commit as the schema, whose §1 says that the two texts must agree. The file has no parts to regenerate
- No change: `scripts/bundle-scan.py`. It counts no ledger row, and its set check finds a list by its title. Measured in a scratch copy: with a sub-heading `6.2` planted in its own fixture, holding items that open with `[BR#3]` and `[CDF#4]`, every case of the set check still passes.

**Interfaces:**
- Consumes the lines a pass of `/brd-reconcile` writes, in these forms: `- **Withdrawal:** [BR#10] — by [CD#7] — …` and `- **Supersession:** [BR#7] — by [CD#2] — …` (both on file today); `- **Frozen:** … [CD#12] — [BR#4], amends …` (Task 7); `- **Agreed:** [BR#6], [BR#8]` (Task 8). A pass without them is read as it stands.
- Produces, for Tasks 6 and 7: a section 4 with no row for such a requirement is complete; the prompt's sub-heading `### 6.<n> Requirements you have already settled` lists them, and nothing else stands under it.

- [ ] **Step 1: What is settled, `brd-package.md`, Part 6.** The first paragraph's "are this package's scope" gains ", less the rows the customer has settled (below)". At the part's end, after the paragraph "**And every `[CDF#n]` disposed `in-scope`**":

  > **What the customer has settled is listed, one line in each package, and asked no more.** Under a sub-heading of its own, `### 6.<n> Requirements you have already settled`, left out where there is none, each line opens with the id and never cites the record:
  > - **Dropped by them** — a row reading `rejected: <SLICE-KEY>/[CD#n]`, or `rejected: [DEF#n]` where the parent's defect log resolves that entry `withdrawn` (`${CLAUDE_PLUGIN_ROOT}/references/coverage-ledger-format.md` §3), or a `superseded-by` row a `- **Supersession:**` line of this slice ties to a record: `[BR#10] — you dropped this on 12 October 2026: "<their words>"`, or `[BR#7] — you chose [BR#6] in its place on …`, the successor qualified as `<PARENT-KEY> [BR#n]` where this slice does not claim it (above).
  > - **Agreed not to be built** — any other `rejected` row, once they have accepted it: `[BR#6] — not built, as you agreed on 12 October 2026`. They have where a `decided` `[CD#n]` accepts it — the one that answered the entry with its `- **Rejected row:** [BR#n]` line, or that the `[DEF#n]` the row cites is `resolved-by` — or where a pass of this slice names it on an `- **Agreed:**` line. Until then each package puts it to them. One whose record asks for it to be built after all is put again, saying that they asked for it and that nobody has answered them.
  >
  > **A drop is listed only while it stands.** Where a later `- **Frozen:**` line names against that requirement a `decided` record whose `chosen` is `as the package states`, it is not listed but put again, saying that they asked for it back, with that record's date and words, and that nobody has answered them. Where records of the drop are on file and none reads `decided`, it is put as any requirement in scope.
  >
  > **A requirement they corrected stays in scope and is put as corrected**: a row no drop names, where a `- **Frozen:**` line names against it a `decided` record whose `chosen` is `not as the package states`, or names a `decided` record that `amends` a `[DEF#n]` raised on it. It is stated in that record's `statement`, with "as you corrected it on <date>" and, for the first kind, their words.
  >
  > **Where each stands.** The sub-heading is the part's last, after `Code defects we will repair`, and holds the list and one fixed line, nothing else: *your earlier answers settle these, so they need no row in your section 4; where you want one of these requirements after all, give it a row marked* `corrected` *that says so.* A requirement put again and one put as corrected stand in the scope statement, before both sub-headings, each on a line of its own that opens with its id.
  >
  > **The record, its date and its words.** The record is the first that reads `decided` of the one the row cites, those the `by` of this slice's latest `- **Withdrawal:**` or `- **Supersession:**` line for the requirement names, and the `[CD#n]` whose `settles` names that `[DEF#n]`. The date is the review's, off the heading of the pass that froze the record, or, for a pass with no heading or no `- **Frozen:**` line, off the review its *The review* line names, the record found under its *What changed*; where neither says, the line gives no date. It is written in words, never as a file's name, which the citation check reports. Their words are the record's `argumentation` down to its first plugin paragraph, on the one line, each line break a space. A record taken `contract` gives neither a review's date nor a quotation: its line reads `[BR#n] — dropped in your <document>[, <its version or date>]`, the first two members of its `contract_source`, the second left out where it is `""`. Where no record of the drop is on file, the line says that they dropped it and no more. One that only an `- **Agreed:**` line names has no record: its date is off the heading of the latest pass that names it, it quotes nothing, and, while the question about it is still held, its line reads `[BR#n] — not built; you confirmed this on <date>, and the question about it below is still open`.
  >
  > **Check their words before they are rendered.** Write the words this part quotes, each under a `## BR#<n>` heading, to a file in a directory of its own (`command mktemp -d -t brd-package-words-XXXXXX`), run *The adversarial self-review*'s `bundle-scan.py findings` call over it with the same arguments, and remove the directory. Where a hit is one the citation check would report, its `why` being no class of `${CLAUDE_PLUGIN_ROOT}/references/bundle-packaging.md` §1.2, that line is rendered without the words, and the Final report names it: that check stops on an id or a file name inside a quotation, and no operator edit can repair a part this run generates.
- [ ] **Step 1b: Four places the list touches in the same file.**
  - The parts table, row 6: "`coverage-ledger.md` dispositions, `brd/brd-inventory.md`, every `in-scope` `[CDF#n]`, and, for what the customer has settled, this slice's reconciliation records with `decisions.md`, the question set and the parent's defect log".
  - "**Four more sub-headings are fixed, and rule 9 compares none of them**: part 7's" becomes "**Five more sub-headings are fixed, and rule 9 compares none of them**: part 6's `Requirements you have already settled` (*Part 6 — Review scope*), part 7's". The paragraph ends: "Each keeps its sub-heading where it has nothing to list, and says `None` and why, as the six above do, save part 6's, which is left out: a first package has settled nothing."
  - Phase 0 step 10's list gains: "every reconciliation record of this slice, for what the customer has settled (Part 6), read as it is in the folder, with no `require-on-main`, as step 7a reads them, a `- **Frozen:**` entry less what a later pass names as not written; one that exists and cannot be read stops the run with `BRD_PACKAGE_RECONCILIATION_UNREADABLE`, the message saying that what the customer has settled cannot be decided".
  - The same step, on the defect log: "every later read of the log — the one for what the customer has settled (*The adversarial self-review*), *Assemble the bundle*'s copy and its scans — is of that copy", and "Before *The adversarial self-review* only its presence is read, so nothing this step reports needs the working copy." Beside lane LI's text, its step 12's scan stays in both sentences.
- [ ] **Step 2: The schema.** Row 4 opens: "Per requirement the package puts for review, exactly one of four values and no other:", and before "Where the package includes its transcription" gains: "A requirement the package lists as already settled takes no row; where the customer wants one of them after all, it gets a row marked `corrected` that says so." The pre-fill rule opens: "For each requirement the package puts for review, the reviewer's agent compares the package's reading with the customer's own source text, or, where the package says the customer corrected it in an earlier review, with that correction." After its second sentence it gains: "A requirement the package says will not be built is never proposed: the agent asks about it on its own, saying that the package will not build it."
- [ ] **Step 3: The customer block**, item 7: "**Requirement traceability (section 4).** For each requirement the package puts for review — never one it lists as already settled — compare the package's reading with the customer's own source text, or, where the package says the customer corrected it in an earlier review, with that correction. Where they match, …", the rest unchanged, and at its end: "Never propose a requirement the package says will not be built: ask about it on its own, and say that the package will not build it."
- [ ] **Step 4: The package's own reviewer.** The dispatch and the agent's Inputs gain a top-level key, beside `reword` in the second: `settled: [each [BR#n] Part 6 will list as settled or put as corrected, as "[BR#n] — dropped | agreed | corrected — [CD#n]", the record left out where an - **Agreed:** line alone names it; or none]`. The command works it out here, by Part 6's rules, and Part 6 renders this result. Class 2 gains: "A question that asks the customer again for what a record in `settled` already answers — to drop the requirement, to leave it unbuilt, or to word it as that record does — asks for an answer already on record, and is a finding. A question that only touches such a requirement is none, nor is the held question on one `settled` names with no record. An entry of `settled` whose record does not say what the entry claims is a finding."
- [ ] **Step 5: Two references.**
  - `bundle-packaging.md` §7.1: "The requirements it names as another BRD's do carry ids, each `<PARENT-KEY> [BR#n]` (`commands/brd-package.md`'s part 6), and so do the ones it lists as settled by the customer or puts as corrected, each bare; none of these lists is inside this relation (§7.2)." §7.2 gains a bullet after the one on another BRD's requirements: "**The review scope part's list of requirements the customer has settled, and the ones it puts as corrected.** Each names a requirement this slice claims, from the ledger and from reconciliation records the bundle does not carry, so one left off, or listed against a record that does not say so, is review's to catch." §1.1's row for `decisions.md` stands, since the list cites no record.
  - `coverage-ledger-format.md` §3.1, after "and reads `claims:` for that test and for nothing else": "; `commands/brd-package.md` takes out of that, for its own part, the rows the customer has settled, which it lists and puts to nobody (its *Part 6 — Review scope*)".
- [ ] **Step 6: The page.** Row 6: "… plus the requirements the customer has settled, listed and not asked about". Under *Part 7 opens …*: "and confirmed requirement readings, for the requirements the package puts for review and never one it lists as settled, put as tables". *Gates*, on `BRD_PACKAGE_RECONCILIATION_UNREADABLE`: "so does one of this slice's own, whether or not it holds a code-defect log, since what the customer has settled is read there". One paragraph after the table: a requirement the customer dropped is listed with the date and their words; one you reject is put to them until they agree, then listed; one they corrected is put as corrected.
- [ ] **Step 7: Run.** `bundle-scan.py tokens` over the schema's rendered body, over the customer block's lines and over a sample of the list with its fixed line: `"groups":[]`. `bundle-scan.py citations` over a scratch bundle whose prompt lists `[BR#3]`, on file: `"dead":[]`; with "customer-review-20261012.md" for the date, or with a bare successor this slice does not claim: `dead`; with a quoted row holding `[BR#99]` and `decisions.md`: both `dead`, which is why the words are checked first. `bundle-scan.py findings` over that row under `## BR#3` names the same two and exits 0 (run on 2026-12-24, with this tree's script and with lane LI's).
- [ ] **Step 8: Trace**, for each state Part 6 and the rows section 4 is asked for:

  | State | Must happen |
  |---|---|
  | first package of a slice | no sub-heading; a row for each requirement in scope |
  | `[BR#3]` `rejected: K-1/[CD#10]` | listed, date and words; no row asked |
  | the October slice: `[BR#3]`, `[BR#10]`, `[BR#11]`, each `rejected: [DEF#n]`, the entries `withdrawn`, records of an earlier release | listed; date and words where a `- **Withdrawal:**` line or a `settles` leads to a record, else "you dropped this" alone |
  | `[BR#10]` dropped by `[CD#7]`, taken `contract` | listed by the document and its version or date; no review date, no quotation |
  | a `superseded-by` row whose pass wrote no `- **Supersession:**` line | put, as before; listed once a later reconciliation has written the line |
  | `[BR#6]` rejected by us, its question held | put: its row and its question |
  | the same, answered "agreed" | listed as agreed |
  | the same, marked `confirmed` or `withdrawn` in section 4, its question not answered | an `- **Agreed:**` line once Task 8 is in: listed, its line naming the question still open; the question stays in part 7, and is no finding of the reviewer's |
  | the same, answered "build it" | put again, saying so |
  | `[BR#4]` corrected | in the scope statement, as corrected; the agent compares it with the correction and proposes `confirmed` |
  | `[BR#4]` corrected in the answer to 1/3, which `amends [DEF#2]` | the same, with no quotation; with `amends none`, put as any requirement in scope |
  | `[BR#3]` dropped, then wanted after all, the row put back to `covered-here` | put as any requirement in scope |
  | `[BR#7]` `superseded-by: [BR#6]` by `[CD#2]`, then wanted after all, frozen as `[CD#14]`; the October `[BR#3]`, no `- **Withdrawal:**` line, then wanted after all | not listed; put again, saying so |
  | `[BR#7]` `superseded-by: [BR#6]`, its one record left `open` | put as any requirement in scope |
  | `[BR#3]`'s words name `[BR#99]` | listed by its date alone; named in the Final report |
- [ ] **Step 9: Counts to 0:** "Per requirement in scope" 1; "For each requirement in scope" 2; "Four more sub-headings are fixed" 1; "and that list is outside this relation too" 1; "Only its presence is read before that phase" 1, or 0 already beside lane LI. **Checks, then commit**: `fix(brd-package): a requirement the customer dropped or agreed not to have built is listed, not asked again`.

### Task 6: The reader returns one decision for each target (P5-7, P6-7, P6-18, P6-23)

**Files:** Modify `plugins/product-workflows/agents/customer-review-reader.md` (Inputs, both modes, Process steps 4 and 5, Output, Hard rules).

**Interfaces:**
- Consumes, from Task 7's dispatch: `standing: [<[VD#n]>, …]`, or `none`, the decisions of ours an earlier review rejected, the team has decided again since and no later review has accepted; `inventory: <path to the slice's requirement rows>` and `source: <path to the customer's own document>`, each omitted where there is none, or it cannot be read.
- Produces, for Tasks 7 to 9, per decision: `answers` (`<round>/<position>`, `[AS#n]`, `[SR#n]`, `[BR#n]`, `[VD#n]`, `missing <n>` or `unmatched`), `rows: [{section, quote}]` in place of `quote`, `cites`; and top-level `unanswered_questions` (all three kinds) and `blockers: [{quote, clears, who}]`.

- [ ] **Step 1: Inputs, and Step 4.** The three inputs join the list, and "Three inputs, because the package puts" becomes "The first three, because the package puts". Step 4 opens with the rule, and keeps today's text on matching the three kinds of question:

  > **A decision is a row, in any section, that answers something the package asks, that says other than the package says of a requirement or of a position it takes, or that decides something nobody asked. Return one for each target, with every row that gives it.**
  > - **What the package asks**: a `[C]` question, an `[AS#n]`, an escalated `[SR#n]`. A row on one of these is a decision on it whatever else it cites, a refusal to answer and a row carrying an `applied from` marker included. An assumption may be answered in section 7, in section 8 or in both; `cannot-say` is returned as its answer. An `[SR#n]` the package did not escalate asks nothing: a row citing one is read by what it says of a requirement or a position.
  > - **A requirement**: a section-4 row marked `corrected` or `withdrawn` answers its `[BR#n]`. One marked `missing` answers `missing <n>`, its place among section 4's `missing` rows; a row elsewhere that says the package left a requirement out takes the next number after them; a row on a `[CD#n]` whose `statement` opens `A requirement the package left out: ` takes the next number too, `notes` naming that record. A row elsewhere that says what the customer wants of a requirement answers its `[BR#n]`: the id it cites, or, where it cites none, the one row of `package.inventory` whose `text` or `source_anchor` it plainly names, or, where it gives the number the customer's document sets beside a requirement, whose `text` stands under that number in `package.source`; else `unmatched`, `notes` naming each row that fits, or saying that no `source` was there to look the number up in. Naming a row the inventory holds is matching, as for a question, and mints nothing.
  > - **A requirement that a question's `- **Rejected row:**` line names is answered at that question.** Where the review answers the question, a section-4 row on the requirement is read against that answer, whether or not it cites it: one that agrees, `confirmed` or `withdrawn` beside an answer that it is not built, joins that decision; one that does not is a second decision on the question, each naming the other in `conflict`. Where the review gives the question no answer, the row is read as any other, and the question is unanswered. A row that holds `see <round>/<position>` gives no answer of its own: it is no decision, no row of one and no anomaly.
  > - **A position rejected or amended** answers its `[VD#n]`, in section 6 or wherever it stands: the id it cites, or, where it cites none, the one `[VD#n]` of the register `package.assumptions` names whose `statement` it plainly speaks against; else `unmatched`. Where that record carries a `Reopened` paragraph, say so in `notes`. A section-8 row that rules out an alternative is a decision only where what it rules out is the position the package takes; any other stays in its section.
  > - **A row that agrees with the package on a requirement or on a position** (`confirmed`) is no decision and joins none, save on a requirement answered at a question (above) and on a `[VD#n]` `standing` names: there it is returned whatever it says. The package ships its register, so a `confirmed` on a requirement an earlier review corrected or dropped agrees with that. A row marked `confirmed` that says more of the requirement or the position than the package does is a decision on it, unless it cites the decision of this review that says so.
  >
  > **Join before you count.** Rows on one target that give the same answer are one decision, its reason every reason its rows state, each as written. A row on nothing the package asks, whose content is the review's answer to a question, an assumption or an escalated `[SR#n]`, the one row citing the other, joins that decision's `rows`, whatever record it stands under. Where it says something no answer of the review holds, it is a decision on its own record, and `cites` names the answer. What section 2, 3 or 11 sums up, and a section-12 row that carries out what another row decides, joins nothing; what one of them alone says is a decision like any row's. Two rows on one target that cannot both hold stay two decisions, each naming the other in `conflict`, and so do two decisions on different targets; two rows on one target that can are one decision, its `statement` holding both.
  >
  > **A requirement with no row in section 4 is neither unanswered nor a departure**: a package asks for no row on one the customer has settled or put off, or that waits for our answer. In schema mode, name each row of `package.inventory` that section 4 leaves out in `notes`, and conclude nothing from it.
- [ ] **Step 2: Step 5** keeps the rest: challenges to a `[CG#n]`, a `[DG#n]` or a `[CDF#n]`, or to a passage that is no `[VD#n]`; ownership; the readiness statement; the required changes, every section-12 row, one that is also a decision or a challenge included; and the blockers. A row that disputes a finding and rejects the position resting on it is both. "corrections to requirement readings" and "accepted and corrected assumptions" go.
- [ ] **Step 3: Output.** The fields above, with these texts. `blockers`: "section 10's rows, each with its words on what would clear it and who clears it, or `not stated`; `[]` where the section says none, whatever it lists after that". `unanswered_questions`: "every `[C]` last held for the customer, every open `[AS#n]` and every escalated `[SR#n]` the review does not address". `conflict`: "the `answers` value of each other decision this one pulls against, or its place in this list, counted from 1, where they share one". `cites`: "on a decision about nothing the package asks, the `answers` value of each question, assumption or finding whose answer its rows rest on; none on every other". `rows`: "the whole row, or the whole passage, exactly as the review has it: nothing cut, joined or reworded, its line breaks kept". *Silence is not an answer* and the last-but-one hard rule on silence name the three kinds. The second hard rule, after "exactly as written", gains: "; a row matched to a question, an assumption, a finding, a position or a requirement row it does not cite is returned with that target, the match being yours to state, in `notes`, and the caller's to confirm".
- [ ] **Step 4: Trace on the October review**, as the schema mode reads it, the register read as the bundle holds it: 26 decisions, 15 on questions, 6 on escalated findings and 5 beside them; nothing unanswered. Expected:

  | Rows | Returned |
  |---|---|
  | `[BR#3]`, `[BR#10]`, `[BR#11]` withdrawn, each citing a question of round 1 | joined to the answers on 1/8, 1/25 and 1/29; no decision of their own |
  | first `missing` row, which cites nothing | `missing 1` |
  | second, "This answers [SR#7]", a finding the package did not escalate, which no row answers | `missing 2` |
  | third, "This answers [SR#10]" | joined to `[SR#10]`'s answer, which says as much |
  | section 6, `[VD#1]` and `[VD#4]`; section 8's "Accept as written" on `[VD#1]`, and its row on the load generator, which names `[VD#1]`'s reasoning; section 5's challenge to `[CG#4]` "and [VD#1], which rests on it"; section 8's "Stars only, comment fixed" on `[VD#4]`, whose `statement` read "may alter only its stars" | one decision for each `[VD#n]`: `[VD#1]` with four rows, `[VD#4]` with two; the challenge a challenge too |
  | section 6, `[VD#2]`, `[VD#3]` confirmed; `standing: none` | nothing |
  | section 6, "Not a position the package takes", which ends "We have not decided here" | `notes` |
  | section 6, `[SR#2]`'s premise; section 8, the storefront, naming `[SR#2]`, and the typed e-mail, which `[SR#2]`'s answer names by its section | `[SR#2]`'s one decision, four rows |
  | section 7, 1/30 "moot … (question 29)", `[SR#5]` and `[SR#11]` "Settled by our answer to round 1, question …" | a decision each on its own question or finding |
  | section 8, the other 29 alternatives ruled out; section 12's ten rows | nothing; the ten are `required_changes` |
  | section 4, `[BR#7]` confirmed, "… so on the catalogue list too" | a decision on `[BR#7]`, citing 1/19, whose answer does not say it |
  | the other `confirmed` rows, each citing the answer behind it | nothing |
  | section 10, "None", then three things for the team | `blockers: []` |
  | a later review whose section 4 has no row for `[BR#3]`, which its package listed as settled | `[BR#3]` in `notes`; `unanswered_questions` without it; no anomaly |

  And ten small reviews: an assumption answered alike in 7 and 8 (one decision, two rows); answered differently (two, in conflict); an e-mail saying "ratings should go to ten stars, not five" (a candidate on `[BR#4]`, the one row on the scale); one saying "3.6 is dropped", 3.6 standing in the customer's document and in no anchor (a candidate on `[BR#8]`), "3.2 is dropped" (`unmatched`, `notes` naming `[BR#2]` and `[BR#3]`), and the first with no `source` (`unmatched`, `notes` saying so); an e-mail saying "customers may change their comment too" (a candidate on `[VD#4]`, matched by its `statement`); one saying "you left out the export of ratings" (`missing 1`); one that answers a single point (no requirement it passes over is named in `notes`); 1/9 `applied from 1/5` (a decision on 1/9 with its marker, joined to nothing); round 2, `[BR#3]` dropped by an earlier review and marked `confirmed` (nothing); section 7 answering 1/3 one way and section 4 correcting the same requirement another way (two targets, each naming the other in `conflict`). And four on `[BR#6]`, which we reject and 1/6 asks about: `see 1/6` beside 1/6 "agreed" (one decision, on 1/6, one row); `see 1/6` beside no answer (nothing, 1/6 unanswered, no anomaly); `confirmed` or `withdrawn` beside "agreed" (one decision, two rows); `confirmed` beside "build it" (two on 1/6, in conflict).
- [ ] **Step 5: Counts to 0:** "ids of other candidates" 1; "corrections to requirement readings" 1. **Checks, then commit**: `feat(customer-review-reader): one decision for each target, from any section, with every row that gives it`.

### Task 7: `/brd-reconcile` Phases 1 and 3 to 5 — confirm and freeze what the reader now returns (P6-1, P6-2, P6-7, P6-9 to P6-11, P6-15)

**Files:**
- Modify: `plugins/product-workflows/commands/brd-reconcile.md` — the opening (`:62-63`); property 5 (`:101-106`); Phase 0 steps 2 (`:268-270`) and 8 (`:927-931`); Phase 1 (`:944-973`); Phase 3 (`:1258-1267`, `:1377-1386`, `:1409-1430`); Phase 4 (`:1449-1475`, `:1477-1482`, `:1535-1563`, `:1598-1632`, `:1644-1670`, `:1688-1700`, `:1772-1833`, `:1847-1874`, `:1984-1992`, `:2085-2091`); Phase 5 (`:2105-2112`, the field table, step 3's first bullet, step 4, the last paragraph `:2553-2556`)
- Modify: `plugins/workflows-core/references/escalation-rules.md:109-110` and the generated `pickers.md`; the page `docs/commands/brd-reconcile.md:97-124`, `:293-343`, `:433-478`, *Gates* on Phase 4; and `docs/reference/model-routing.md:24`, which says that `/brd-reconcile` has no Opus-tier work of its own

**Interfaces:**
- Consumes: Task 6's digest and Task 5's pair, exception and round rule.
- Produces: on a pass, `- **Frozen:**` entries `[CD#9] — [VD#4]`, `[CD#10] — [BR#3]`, `[CD#11] — missing 1`, `[CD#12] — [BR#4], amends [DEF#2], [DEF#5]`. Entries are separated by `; `. The walk's outcomes *sent back* on a `[BR#n]`/`[VD#n]` and *recorded for a human* on a `missing` row, which Task 9 reads.

- [ ] **Step 1: Phase 3.** The dispatch's `package:` block gains three lines: `inventory: [path to the landed copy (Phase 0 step 7b) of brd/brd-inventory.md; omitted where the default branch holds none]`; `source: [path to the landed copy (Phase 0 step 7b) of the document the inventory's source: names, under the parent's folder; omitted where it names none, the default branch holds none, or the file cannot be read]`, which step 7b then makes too, as `customer-document.md`, from a `source:` of the shape `brd/source/<name>` alone, *Names and words the customer chose* naming the file among its kinds; and `standing: [each [VD#n] whose latest record — by the - **Frozen:** lines of the earlier passes in this folder, less what a later pass names as not written — the team has decided it again since: it reads decided, a Reopened paragraph of its argumentation naming that record; or none]`. Of `unanswered_questions` the run keeps those the resolved package's prompt put, and all of them where no prompt says (an undetermined package, a `--sent` run). The emptiness test counts four sets, `blockers` the fourth: case 1 reads "Any of the four sets is non-empty", cases 2 and 3 "All four empty", each "beside three empty sets" "beside four empty sets", and the stop's message "returned no decisions, no required changes, no challenges and no blockers". "the three later gates cannot" names three stops and stays. "Section 7 of a returned review carries three id shapes …" becomes "**A returned decision answers one of six things, whichever section it came from, each matched against its own known set**", its table gaining three rows:

  | What it may answer | Where it came from | What it matches against |
  |---|---|---|
  | a `[BR#n]` | a row saying what the customer wants of the requirement, section 4's `corrected` and `withdrawn` among them | the slice's inventory and its `brd-link.md` `claims:`, as landed: a requirement this slice claims |
  | a `[VD#n]` | a row rejecting a position the package takes, or accepting one that `standing` names | this slice's register: a record reading neither `superseded` nor `withdrawn`, and no torn write |
  | `missing <n>` | the n-th `missing` row of section 4, then those elsewhere, in the review's order | nothing on file; *Confirm every candidate* finds one taken in before; or a row that names, or plainly speaks of, a `[CD#n]` an earlier pass froze against a `missing` row: that record is its live record, and the first array is not asked |

  A decision whose id fails its test, or that names one of the customer's own earlier `[CD#n]`s and no question, is `unmatched`. Of the text around the table one sentence stays: an escalated finding is put under its own `[SR#n]`, because a `[C]` minted for it would have skipped the tag test (`interview-tagging.md` §2). "which is why all three question sets are supplied above …" and "The third is not an oversight …" go, and with them "A row citing none of the three is `unmatched` …", which the sentence above now says for six.
- [ ] **Step 1b: Who reads, and what a miss looks like (I2).**
  - In `model_routing`: `reader_model: <§2 Opus chain; under §10, run_flags.enforced_model>   # customer-review-reader — dispatch-pinned: a correction it misses is in no list`; `detection_model`'s comment names `impl-maintenance` alone; the dispatch and its lead-in take `<reader_model>`.
  - The paragraph on the reader's tier: "`customer-review-reader` runs on the §2 Opus chain, pinned at the dispatch. Nothing it returns is authority: every row is confirmed against the file before it is frozen. But a miss is not always seen: a question it passes over stays open and is asked again, while a correction, a drop or a rejection it passes over is in no list."
  - After *Record what the digest says*: "**In schema mode, count what the reader may have passed over.** Each row of the canonical copy's section 4 marked `corrected`, `withdrawn` or `missing`, and each row of its section 6 not marked confirmed, is among some decision's `rows`, a challenge or `notes`. One that is none of these is shown with the anomalies, quoted, and walked on the target its own id names, or as an `unmatched` answer where it names none. Of the requirements `notes` names as having no row in section 4, drop each that the resolved package's prompt lists under *Requirements you have already settled* or *Requirements waiting for our answer*, and show the rest in one line with the anomalies: the customer said nothing of them."
- [ ] **Step 1c: Five sentences the change makes false (I4).**

  | Place | Reads now |
  |---|---|
  | the opening, *No repository is opened* | "a customer challenge to a finding, in the review's section 5 or 6, …" |
  | Phase 0 step 2, `--sent` | "a candidate there can answer only such an `[AS#n]`, a requirement this slice claims or a requirement the package left out — any other comes back `unmatched`" |
  | Phase 0 step 8 | a torn `[VD#n]` matches no answer, beside the torn entry and the torn `[AS#n]` |
  | Phase 4, *This is not an escalation choice list* | "its four options are the four fates a candidate on a question, a requirement or a position of ours can take in this command (a missing requirement takes its three, an `unmatched` answer the two below, and two confirmed onto one target are then put to the pick below)" |
  | Phase 5, last paragraph | after "never by who typed it (§1)": "; the customer's own word on a requirement or a position, which answers none, is a `[CD#n]` (§1)" |
- [ ] **Step 2: What the walk shows and maps.** The list's facts read: "the statement as it would be registered, and the answer"; "every row that gives it, each quoted verbatim with its section — always, in both modes; where they do not fit the question (`workflows-core:escalation-rules`, *A question's own text has a limit*), that rule's second way is taken and never its first, since one decision is one question: the rows stand whole in a file of a `command mktemp -d -t brd-reconcile-rows-XXXXXX` directory, written with the Write tool and removed after the answer, and are printed whole above the question, which gives the file's path and, for each row, its section and opening words, and says that they are shortened there and stand whole above it"; "what it answers: one of the six kinds above, or `unmatched`, and, where no row of it cites that id, that the match is the reader's"; "for a question, an assumption or a finding, whether the answer is one of the options put, or outside them, and the `chosen` it would be frozen with …; for a requirement or a position, which of the fixed pair it chooses"; "what *Confirm* does beyond freezing it, or that it does nothing more: the question it closes, the held questions that fall with a requirement it drops, the `[AS#n]` it settles, the `[VD#n]` it reopens, the requirement whose ledger row and open defects it drops, the earlier answer of theirs it replaces or reopens, and, where a review taken in after this one gave that answer, that *Confirm* puts the older word over it and *Reject* leaves it, or what it undoes"; "an answer `cites` names, beside it"; "where a row of it and a row of another decision of this walk cite one another, or one finding, that decision, and what each of the two closes: neither stands in for the other"; and last, "in both modes, every `conflict` flag, naming what each other decision it pulls against answers; in free-text mode, the agent's own `confidence`"; the rest as they stand. Then: "**Say first how many there are.** Before the first question print how many decisions the walk will put, by what they answer, and number each one `<n> of <total>`: nothing is kept of a walk cut short (*Aborting the walk*, below)." After the `[SR#n]` mapping:

  > **A row on a `[BR#n]`, a `[VD#n]` or a missing requirement chooses one of a fixed pair** (`decision-register-format.md` §1), by what it says and never by its marking alone. `not as the package states`: a requirement corrected, dropped, put off, extended or missing, a position rejected. `as the package states`: a row that accepts a `[VD#n]` `standing` names, or one that says of a requirement an earlier record corrects, drops or puts off, or this slice's ledger rejects, that it holds as the inventory words it after all. The question then says what *Confirm* undoes: the record it replaces, and, where that record dropped it and no other answer still withdraws it, that its ledger row and defects are put back (*Put back a withdrawal no answer still stands on*) — or, where the answer to a question that asks about another requirement that still stands dropped it, that this answer is reopened, to be asked again, and the row stays as it reads until then; or, where the delivery side rejected it or the row reads `deferred-to` or `superseded-by`, that the row does not move and a person takes it up. **A row marked `confirmed` on such a requirement is no decision**, unless it says more than that record does: the package it answers ships the register, so it agrees with that record. **Nor is a `withdrawn` one on a requirement this slice's ledger already reads `rejected`**, which agrees too: nothing is asked or frozen, and where the delivery side rejected it the record's `- **Agreed:**` line names it (*Write the reconciliation record*) — save where a `decided` `[CD#n]` on file asks for it to be built: there the row is a decision, `not as the package states`, and replaces that record, or, where that record decides another requirement too, reopens it (*Freeze the customer decisions*, step 3). **A later word on a requirement or a position replaces the whole of the earlier record**, and of an earlier answer of theirs that it supersedes (*Freeze the customer decisions*, step 3). Where that record says something the new row neither repeats nor takes back, the `statement` shown holds both, the question says so and names the record, and the record's rows that say it stand in the `argumentation` before the new ones; an answer that record superseded counts as part of it — save on a `[VD#n]` `standing` names, whose earlier record speaks of a position the team has since decided again.
  >
  > What the customer wants is the record's `statement`, one sentence naming the target by its id; for a missing requirement, which has none, it opens `A requirement the package left out: `. The row itself, quoted whole, is its reason (§2 there). So *Correct it* on such a row asks for its `chosen` and its `statement`, this run's own sentence, and never for a reason, and the missing-reason picker is never put on it. *Ask the customer* on it leaves nothing held, and the question says so: no package asks again, and the customer's written reply settles it.
  >
  > **An `[AS#n]` row marked `corrected` maps to `not as assumed`**, its `statement` saying what holds instead. **One marked `cannot-say` chooses nothing**: it takes *Ask the customer* with no question put, the walk saying so, and the assumption stays open for the next package.
- [ ] **Step 3: A missing requirement.** A new paragraph, *A requirement the customer calls missing*, with two arrays:

  > **A requirement the customer calls missing takes an array of its own.** Where an earlier pass's `- **Frozen:**` line names a record against a `missing` row, first ask whether this row is one of those, each shown with its `statement` and its quoted row — save where that pass is over this same review and both read it in schema mode, when the place names the same row:
  > `choices: ["None of these — a requirement not taken in yet", "One of these (you'll be prompted for which)"]`
  > A record so named is the row's live record. Frozen by an earlier pass over this same review, it is skipped as already reconciled; where it is another review's and the row's quotation is that record's own, whitespace collapsed, the row re-affirms it (below); neither asks anything more. Any other row, save one on a record already taken in (below), is put on this array, in place of the four options, *Ask the customer* being left out since the customer has said it, the live record beside it where there is one:
  > `choices: ["Take it in — freeze it as a [CD#n], with no [BR#n] of its own", "Record it for a human — scope to price or to check against the code first", "Reject — no decision to freeze: the row asks for no requirement (you'll be prompted for why)"]`
  > The question's own text says what taking it in costs, as *Update the coverage ledger* states it. *Take it in* is its *Confirm* wherever this phase names one. On neither array is an option marked `(Recommended)`, and the question's own text says so: whether two rows ask for one requirement, and whether one is to be priced first, is the operator's to judge.
- [ ] **Step 4: The defects a corrected text answers (P6-15).** A new paragraph under that name:

  > **The defects a corrected text answers.** Where a candidate the operator confirms, and that re-affirms no live record (below), carries a section-4 row marked `corrected`, and the parent's defect log holds a defect `open` that is raised on that requirement, save the one its row cites where the delivery side rejected it, ask once, after the candidate's own question, each defect shown by its id and its reason, and beside one a `[C]` this review left unanswered carries, that its question stays held and the next package puts it:
  > `choices: ["The corrected text answers every defect listed", "It answers none of them", "It answers some of them (you'll be prompted for which)"]`
  > presented without the third where one defect is listed. Only a defect named here is closed `customer-amended` (*Resolve the defects the review settled*); any other stays open for its own question. The candidate's `- **Frozen:**` entry carries the answer: `amends` and each such `[DEF#n]`, or `amends none`. No option is marked `(Recommended)`, and the question's own text says so: what a corrected text answers is a reading, and the operator's.
- [ ] **Step 5: `unmatched`.** The paragraph on an answer matching no question becomes one on an `unmatched` answer: about something the package never stated, a requirement this slice does not claim, or an earlier `[CD#n]` with no question cited. Its reason: "it names no requirement, position or question of this package, so nothing says what it settles, and no later run could find it again". The re-point's sets gain a `[BR#n]` this slice claims, a live `[VD#n]`, and the operator's word that the row asks for a requirement the package left out. Everywhere else in the file the array "an answer matching no question takes" becomes "the two-option array an `unmatched` answer takes".
- [ ] **Step 6: The missing reason (P6-10).** The first array stays, for a `[C]`. Beside it: "**On an `[AS#n]` or an `[SR#n]` the second option is left out**, since nothing asks for their reason again:" `choices: ["Ask the customer for the reason — nothing is frozen, and an open [AS#n] travels in the next package", "Cancel — return to this candidate's four options"]`. The text on completing an `open` record stays: earlier releases froze such records.
- [ ] **Step 7: Finding a record again.** *Every target resolves …*: the bullet on a `[C]` entry gains, after "the record its `- **Re-puts:**` line names", "; or, on an entry holding none of these whose `- **Rejected row:**` requirement shares its chain (below), that requirement's live record, which is still no record of the entry's own"; and it gains: "**a `[BR#n]` or a `[VD#n]`**: every `[CD#n]` an earlier pass's `- **Frozen:**` line names against that id, less what a later pass names as not written, in the order they were frozen. These are its chain, never the `[VD#n]` itself, and the last is its live record — or none is, where no pass names one or the last reads `withdrawn`, since the customer's word is about the requirement or the position, which still stands. **A `[BR#n]` that a question's `- **Rejected row:**` line names shares that question's chain, where the question asks about no other requirement**: the two are one question to the customer, so a later word on either replaces the earlier one on the other; - **`missing <n>`**: the record the operator named for it, read the same way, or none." To the re-affirmation tests: "**A row on a `[BR#n]`, a `[VD#n]` or a missing requirement always states a reason, the row itself**, so the second test never holds for it. **One on a `[VD#n]` `standing` names re-affirms nothing**: it speaks of a position taken since." The conflicting-answer paragraph's "whose target — a `[C]` question …" becomes "whose target".
- [ ] **Step 8: Phase 5.** The `- **Frozen:**` sentence takes the three new targets and `amends`, and says once: "entries separated by `; `". The field table:

  | Field | Added |
  |---|---|
  | `statement` | on a target that is no question, what the customer wants, as *Confirm every candidate* words it |
  | `options_considered` | the third pair |
  | `argumentation` | on such a target, every row that gives the answer, quoted whole |
  | `evidence` | for an `[SR#n]`, the `[CG#n]` and `[DG#n]` ids of its `rests_on`, never a `[VD#n]` or an `[AS#n]` it names; on such a target, `[]` |
  | `altitude` | on a `[BR#n]` or a missing requirement `product`; on a `[VD#n]`, that record's. Replaces the last sentence |
  | `round` | for an `[SR#n]`, that of the record or question its `target` names; omitted where that has none, and on such a target |
  | `taken` | its last sentence: "Otherwise omitted: the customer answered what the package put to them, or gave their own word on a requirement or a position, and an omitted `taken` reads `asked`" |

  Step 3, first bullet: the answer also replaces its target's live record; and "**A `[VD#n]` the customer rejects is never superseded by that word**: the position is the team's to take again, so a `decided` one takes the next bullet and is `reopened`. So is one that a row joined to another answer rejects: the record frozen for that answer reopens it, without a judgement of whether the two disagree." And the customer's own word on a requirement supersedes, and never reopens, an earlier answer of theirs that it contradicts, or, on a drop, that speaks of it, where that answer's entry asks about no other requirement: a reopened record is put to them again. Step 4: "The reconciliation record names the `[SR#n]` it answers, with its file; the register record does not, since every package numbers its findings from `[SR#1]` again and no bundle holds the file by its working name." Property 5 gains: "On the customer's own word on a requirement or a position, which answers no question, the row itself is that reason (`decision-register-format.md` §2)." The gate's message takes a missing requirement's three outcomes.
- [ ] **Step 9: `escalation-rules.md`.** The first row gains the three-option form (`take-it-in` / `record-for-a-human` / `reject`), the question whether a missing row is one taken in before, and the question which defects a corrected text answers; its two-option form is "for an `unmatched` answer". The second row: "on a `[C]` alone, freeze `status: open`". The count of twelve stands. Regenerate the parts.
- [ ] **Step 9b: Take back what the edits cost.** Phase 4's "That requirement is enforceable only because the shared reference names this array …" keeps its middle, that `workflows-core:escalation-rules`' *Closed-vocabulary pickers must normalise the free-text answer* names each of these pickers; what it said "Until that section was rewritten" goes, since `docs/maintainers/rationale.md` (*choices-arity*) holds it.
- [ ] **Step 10: The page** (`:152`, `:193-200`, `:448` among its places) says the same in *No inferred decision …*, *What it produces* and *Gates*; its heading *The three id shapes section 7 can carry* becomes *What a returned decision may answer* (no link points at the old anchor).
- [ ] **Step 11: Trace** with the names of Task 6's fixture. For each state, the walk's questions in order and the pass's `- **Frozen:**` and `- **Effects:**` lines:

  | State | Must happen |
  |---|---|
  | October review | three to six more questions than its answers; `[VD#1]`, `[VD#4]` `decided → reopened by [CD#n]` |
  | `[BR#4]` corrected, `[DEF#2]` and `[DEF#5]` open on it, the operator says the first alone | `[CD#n] — [BR#4], amends [DEF#2]`; `[DEF#5]` stays open |
  | the run stops after `frozen`; re-run over the same review | nothing asked again on `[BR#4]`, `[VD#4]`; `amends` read off the line |
  | the same, prose review, one missing row taken in | the first array; *One of these* → already reconciled |
  | a corrected resend, every row the same | every row re-affirms, a `missing` one once the operator has named its record; nothing frozen |
  | round 2: `[BR#3]`, dropped by `[CD#10]`, marked `confirmed` | not returned; nothing asked, nothing frozen; the drop stands |
  | round 2: "`[BR#3]` is wanted after all" | returned; the question names the put-back; frozen `as the package states`; `[CD#10]` superseded |
  | round 2: `[BR#4]`'s correction given again, word for word | re-affirmed; in other words: a new record, the old one superseded |
  | `[BR#6]` marked `withdrawn`, its row already `rejected: [DEF#7]` by the delivery side | nothing asked or frozen; named on the `- **Agreed:**` line (Task 8) |
  | `[BR#6]`, rejected by us, "build it" at 1/8 in round 1, frozen `[CD#8]`; round 2, `withdrawn` | one question; `[CD#8]` superseded by a `[CD#n]` on `[BR#6]`, `not as the package states`; the next answer to 1/8 acts on that record |
  | the same, 1/8 having asked about `[BR#6]` and `[BR#8]` in one | `[CD#8]` `decided → reopened by [CD#n]`, since it still decides `[BR#8]` |
  | the same, round 2 marking `[BR#6]` `confirmed` | not returned; `[CD#8]` stands |
  | 1/8, on `[BR#6]` alone, not answered in round 1, whose section 4 says "we want it", frozen `[CD#8]` on `[BR#6]`; round 2 answers 1/8 | `[CD#8]` is 1/8's live record, and is superseded, not reopened |
  | `[BR#4]` "ten stars" in round 1, frozen `[CD#12]`; round 2, "and it must be on the phone page too" | one question, naming `[CD#12]`; one record holding both, both rows in its `argumentation`; `[CD#12]` superseded |
  | the same, then "five stars after all" | the scale alone taken back: a new record that keeps the phone page and its row |
  | "ten stars" and "on the phone page too" in one e-mail | one decision, two rows, one question |
  | "ten stars" and "leave it at five" in one e-mail | two decisions, a `conflict`, the pick between them |
  | `[VD#1]`'s four rows, 3,422 characters | one question; the rows whole in a file and above the question, which says so |
  | 1/12 answered "whole stars, 1 to 5", `[CD#7]`; the next review corrects `[BR#4]`, "ten stars" | `[CD#7]` `superseded` by the new record, whose `statement` keeps "whole"; 1/12 not put again |
  | 1/21 answered, `[CD#10]`; the next review drops `[BR#8]` | `[CD#10]` `superseded`; the row `rejected` by the new record |
  | 1/29 dropped `[BR#11]`; "`[BR#11]` after all" | 1/29's record `superseded`, its withdrawal's ground gone, the row put back in this run |
  | 1/8 dropped `[BR#3]` in favour of `[BR#9]`; "`[BR#3]` after all" | `reopened`, since 1/8 asks about both; the row stays, named with that record |
  | `[BR#3]` dropped by 1/8; the next review corrects `[BR#2]` | the answer to 1/6 `superseded`, not put again |
  | "ten stars" given in one review with a new answer to 1/12 | 1/12's own answer decides `[CD#7]`; the two are each other's `conflict` where they cannot both hold |
  | `[CD#23]`, a requirement the package left out; "drop the export" | the four options, `[CD#23]` beside it; `not as the package states`, superseding `[CD#23]` |
  | `[VD#4]` decided again while the package was out; the review rejects the old one | the question says so and shows the position as it stands; *Reject* names it, *Confirm* reopens |
  | the other way round: agreed at 1/8 in round 1, frozen `[CD#8]`; round 2, `corrected`, "we want it after all" | `[CD#8]` superseded by a `[CD#n]` on `[BR#6]`, `as the package states`; the row does not move, and a person takes it up |
  | schema mode, a `corrected` row the reader left out | shown with the anomalies and walked on its `[BR#n]` |
  | round 2: `[VD#4]` re-decided, the customer now confirms it | returned, since it stands in `standing`; frozen `as the package states`; the rejection superseded; `[VD#4]` untouched |
  | round 2: `[VD#4]` re-decided, "Challenged." again, word for word | no re-affirmation; a new `[CD#n]`; `[VD#4]` reopened |
  | round 3: `[VD#4]`, accepted in round 2, marked `confirmed` | not in `standing`; nothing returned, asked or frozen |
  | `[AS#1]` `cannot-say`; `[AS#2]` accepted with no reason | the first: no question; the second: the two-option array |
  | `[SR#7]`, `rests_on: [[CG#4], [VD#1]]`, `target: [VD#1]` of round 1 | `evidence: [[CG#4]]`, `round: 1`; no `self-review-…` name in the register |
  | an answer on 1/3 and a `corrected` `[BR#4]` that disagree | the `conflict` flag shown on both, in schema mode too; neither picker claims to have seen it |
  | 2/1 answered, `[VD#2]` challenged "see 2/1" | one question; `[VD#2] decided → reopened by [CD#n]` |
  | a reconciliation record of October's release, no `- **Frozen:**` line | `standing: none`; its frozen ids found under *What changed*, as today |
  | contract mode | no new target, no new array, and no new trigger |
- [ ] **Step 12: Counts.** "three id shapes": `brd-reconcile.md` 2 to 0, its page 1 to 0, the reader's stays. "matching no question" 11 to 0. "answering no question the package put" 3 to 0. "beside three empty sets" 5 to 0, "A row citing none of the three is" 2 to 0, "can answer only such an `[AS#n]`" with today's words after it 2 to 0, the page's copies with them; "surfaces as an unanswered" 1 to 0; "Until that section was rewritten" 1 to 0.
- [ ] **Step 13: Checks**, `check-docs.sh --root .` among them, **then commit**: `feat(brd-reconcile): a corrected, dropped or missing requirement and a rejected decision become a [CD#n]`.

### Task 8: `/brd-reconcile` Phases 6, 8, 9 and 12 — what follows from a frozen "no" (P6-1, P6-4's stopgap, P6-5, P6-14)

**Files:** Modify `plugins/product-workflows/commands/brd-reconcile.md` — Phase 6 (`:2570-2636`, table rows for the inventory, `decisions.md` and `code-defect-log.md`, class 3's end, `:2709-2715`), Phase 8 (`:2773`, `:2786-2795`, `:2806-2809`, target order `:2901-2905`), Phase 9 (`:3350-3353`, `:3362-3382`), Phase 10's changed-id set (`:3551-3555`), Phase 12 (*What changed*, *The sweeps*, *What still needs a human*); the page's *Gates* on Phases 6, 8, 9 and *What it does not do*; two pages the flag makes incomplete, `docs/commands/brd-package.md:186` and `docs/commands/brd-interview.md` (*a code defect a reconciliation flagged is put again*); its own page's *What it produces*.

**Interfaces:**
- Consumes: Task 7's `- **Frozen:**` entries and `amends`.
- Produces: the flag line `- **Hit:** <path> › [CDF#n] — the customer: "<row>" — needs-a-human`; the fact *this run wrote a flag*, for Task 9; and the line `- **Agreed:** [BR#6], [BR#8]`, which Task 5b's Part 6 reads.

- [ ] **Step 1: The section-12 list (P6-14).** After the table of dispositions:

  > **The run proposes, and the operator confirms the list once.** First settle each row's disposition by the rules below — an earlier pass's disposition, the document its bundled filename resolves to, that target's class — and write nothing. Then ask, the question's own text holding the list, one line for each row left to dispose: its position, the document and section it names, the disposition, and the edit to be made or the reason there is none; where it does not fit, as `workflows-core:escalation-rules`' *A question's own text has a limit* says:
  > `choices: ["Take the list as it stands (Recommended)", "Change some rows (you'll be prompted for which, and what each takes)"]`
  > A change names a row by its position and one of the four dispositions with what it obliges, never an edit a class below refuses; the question is put again with the changed list. A free-text answer that names a row and a disposition is the second option's; any other is asked again. A typed `cancel`, which the question names, stops with `BRD_RECONCILE_UNDISPOSED_CORRECTION`. With no row left to dispose nothing is asked. Then carry the list out. A row the cross-BRD write guard stops is deferred as its own row says, and the report names it as changed since the list.
- [ ] **Step 2: Three refusals.** `brd/brd-inventory.md`: the amendment is carried by the `[CD#n]` the requirement's own row is frozen as, and by the defects it closes `customer-amended`; one the operator did not confirm is named under *what still needs a human*; class 3's last sentence the same. `decisions.md`: "The change itself is not refused: a row that rejects a `[VD#n]` is a candidate on that record (*Ingest the review*), confirmed, the `[CD#n]` it is frozen as reopens it; sent back, it is named under *what still needs a human*." `code-defect-log.md`: "A row naming an entry is written as a flag on it (*Write the reconciliation record*), which the next `/product-workflows:brd-interview` round puts to the team."
- [ ] **Step 3: A challenged finding, until batch 4.** The paragraph on a `[CG#n]` or `[DG#n]` ends: "Print each beside the grounding offer (*Next steps*) in the customer's words, and say that the run named there derives the finding again without reading them, so the operator compares its result with them." A challenge to a `[VD#n]` is a candidate, one to a `[CDF#n]` a flag: neither is this paragraph's.
- [ ] **Step 4: Phase 8.** `customer-amended` is written for a defect that `amends` names on the `- **Frozen:**` entry of a record this run froze or adopted. An adopted entry with no `amends`, whose record rests on a section-4 row marked `corrected`, was put no question on it: put it now, where Task 7 Step 4 asks it, before this phase writes. The paragraph on a row the delivery side rejected says besides that the customer's own word on the requirement does not drop it either, `settles` no defect and leaves the row's defect as it reads; and that where the answer or that word asks for it to be built, the row goes to a person. Target order goes on after `[SR#n]`: "then a `[BR#n]`, then a `[VD#n]`, each by number, then a `missing` row by its place". `withdrawn` and the `- **Withdrawal:**` line take a `[CD#n]` on a `[BR#n]` as any record. **Phase 10 (I5):** the changed-id set takes "every `[BR#n]` whose ledger row moved, against which a record of this run is frozen, or whose section-4 row marked `corrected` one rests on", so that both sweeps look for a corrected requirement, one joined to a question's answer too.
- [x] **Step 5: Phase 9.** Built in Task 7, whose edits make both paragraphs false, with the page's bullet *it never mints a `[BR#n]`* and Phase 12's line on an `unmatched` answer. The two paragraphs become:

  > **A requirement the customer calls missing is not minted here, and takes no row.** The inventory is extracted from an immutable source by `/brd-intake`, and a `[BR#n]` this command invented would have no anchor in the document the customer signed. Taken in, it is a `[CD#n]` that reaches the PRD at once, is never checked against the code, and is counted by nothing that counts rows: neither the slice's right to a PRD nor `/product-workflows:brd-proposal`'s coverage. The Final report says so. Recorded for a human, it is listed in *what still needs a human* with the one route that gives it a row: a revised source document, intaken over the root with `/product-workflows:brd-intake <PARENT-KEY> @<revised-file>`, which, where its read finds a requirement, puts every row of the root's ledger back to `unallocated`.
  >
  > **A requirement the review marks `withdrawn` moves its row once confirmed, whether or not a question stood behind it**, by the table above and unless its `[CD#n]` is `open`. Rejected or sent back, it moves nothing.
- [ ] **Step 5b: LP2's sentences, once `fix/review-a-split` is merged here, by `fix/full-review-demo`.** Its `/brd-split` can carve again from a row the parent put off. Three places and the page's `:907`: "moving only a row a slice deferred" (Phase 6's ledger row) and "re-points only a row a slice deferred, onto a sibling not yet interviewed" (Phase 9) become "… only a row a slice or the parent deferred, onto a slice not yet interviewed"; "its sibling re-cut only a row a slice deferred" (Phase 8) becomes "its re-cut only a deferred one". Read its shipped `coverage-ledger-format.md` §3.2 first.
- [ ] **Step 6: Phase 12.** Under *The sweeps*, after the line's shape:

  > **A `[CDF#n]` the customer's review disputes takes the same line**, whichever section the row stands in: one line for each entry, `<what was found>` opening `the customer: ` and quoting every row against it, each line break written as a space, and `<outcome>` `needs-a-human`. The entry is one of the ids this slice's `code-defect-log.md` holds; a row that names the log and none of them goes to *what still needs a human*. It is written once for a review: none where an earlier pass over this same review holds a line on that entry that opens so.

  > **Where the review, read in schema mode, agrees that a requirement whose row this ledger reads `rejected` on the delivery side's account** (`coverage-ledger-format.md` §3) **is not built**, the pass names each on one line, `- **Agreed:** [BR#6], [BR#8]`. It agrees where its section 4 marks the requirement `confirmed` or `withdrawn`, or where its section 7 says so to the question whose `- **Rejected row:**` line names it and the operator confirmed that answer, a record left `open` for want of its reason included; never where a `[CD#n]` that reads `decided` or `open`, as this run leaves the register, asks for it to be built, nor where a row of this review on it was sent back, or recorded for a human. The line is no decision and freezes nothing: `/product-workflows:brd-package` reads it, and asks for no row on them again.

  The page, *What it produces*, in the row of `reconciliation-<date>.md`: "It names, on an `- **Agreed:**` line, each requirement you rejected that the review agrees is not built."

  The two pages: `brd-package.md`, "may flag one of its entries for a human: the reconciliation moved a decision the entry rests on, or, in this slice's own record, the customer's review disputes the entry, and a reconciliation may not rewrite it"; `brd-interview.md`, "found it stale, or this slice's own run found the customer's review disputing it, and sent it to a human, naming …".

  *What changed* names each record's target in the six forms and what it `amends`. *What still needs a human*: each challenge to a finding, or to a passage that is no `[VD#n]` and no `[CDF#n]`, one whose row a decision holds too included, with the customer's words; a refused correction only where nothing of this run carries its point; what the review leaves to the delivery team to propose; each row on a `[BR#n]` or a `[VD#n]` sent back; each missing requirement recorded for a human; a `not-approved` verdict and each blocker, with its words on what would clear it and who; and no more "every requirement the review marks `withdrawn` in its section 4 alone". A row the customer wants built that stays `rejected` on a decision this run reopened is named with that decision. A `needs-a-human` hit on a code defect is named with the interview round that puts it, and a candidate that an item of its own names is not listed twice.
- [ ] **Step 7: Run**, in a scratch folder: `{"[BR#3]": "rejected: K-1/[CD#10]"}` piped to `split-rows.py disposition --ledger <file> --expect covered-here` prints `"written": true` and `"after": {"covered-here": 1, "rejected": 1}` on a two-row ledger; `split-rows.py rows` reads a ledger an earlier release wrote as before. A hit line whose quoted row holds ` — needs-a-human` and a `|`: its last ` — ` still opens the outcome, and its entry still reads off after ` › `.
- [ ] **Step 8: Trace:**

  | State | Must happen |
  |---|---|
  | `[BR#3]` dropped, `[DEF#5]` open on it | `[DEF#5]` `withdrawn`; the row `rejected: [DEF#5]` |
  | `[BR#3]` dropped, no open defect | the row `rejected: K-1/[CD#10]` |
  | the next review says `[BR#3]` is wanted after all | `as the package states` supersedes; no ground stands; row and defect are put back |
  | the next review marks `[BR#3]` `confirmed` | nothing moves |
  | `[BR#6]`, rejected by us, agreed at 1/8 in round 1; round 2, `corrected`, "we want it after all" | the row stays `rejected`; named under *what still needs a human* with the customer's words; on no `- **Agreed:**` line of this pass |
  | `[BR#4]` corrected; a sibling's `[VD#2]` names `[BR#4]` | the propagation sweep puts that record to the operator; search 1 of the second sweep looks for `[BR#4]` |
  | 2/1 answered, `[BR#4]` `corrected` "see 2/1", `amends [DEF#2]` | `[DEF#2]` `customer-amended`; `[BR#4]` in the changed-id set |
  | 1/8 dropped `[BR#3]`, `[CD#5]`; the next review: "`[BR#3]` after all" | `[CD#5]` reopened, so the row stays `rejected`; named for a person with `[CD#5]`, whose question put again settles it |
  | `[BR#6]`, rejected by us, "build it" on file as `[CD#8]`, marked `confirmed` | no `- **Agreed:**` line; `[CD#8]` stands |
  | `[DEF#6]` `customer-amended` by "ten stars"; the next review: "as you worded it after all" | the cell stays; named for a person with both records |
  | `[BR#6]`, rejected by us on `[DEF#7]`, still `open`; a `corrected` row, "we want it" | `[DEF#7]` not on the defects question's list; it stays as it reads |
  | `[BR#6]` `confirmed`, 1/6 "build it", the pair sent back | no `- **Agreed:**` line |
  | twelve section-12 rows, one on `decisions.md`, one on `[CDF#2]` | one list, one question; two refused; one flag |
  | "[CDF#2] must be in scope", then a re-run over the same review | one hit line in the first pass, none in the second; `/brd-interview`, every round closed, opens a round for it (`brd-interview.md:1087`) |
  | `[BR#6]`, rejected by us, marked `confirmed`; `[BR#3]`, dropped by the customer, marked `confirmed` in a package sent before this release | `- **Agreed:** [BR#6]`; `[BR#3]` on no line |
  | `[BR#6]`, rejected by us, marked `withdrawn` | nothing asked or frozen; `- **Agreed:** [BR#6]` |
  | `[BR#6]`, rejected by us, `see 1/6` in section 4, 1/6 answered "agreed" and confirmed, with a reason or its record left `open` | the answer frozen on 1/6; `- **Agreed:** [BR#6]` |
  | the same, 1/6 not answered | nothing frozen; no line; the question held for the next package |
  | `[BR#6]` `confirmed` in section 4 and 1/6 answered "build it", from a package sent before this release | the reader's conflict put to the operator; no line where "build it" is frozen |
  | `[BR#6]` proposed `confirmed` by the customer's agent and accepted in one table, from a package sent before this release | the line is written; its held question still asks them |
  | either review in free-text mode | no line, so the next package puts the requirement again: a drafted section 4 is no answer of theirs |
  | a finished pass of 3.109.0 | read as before: no `amends`, no customer's hit line, nothing written over |
  | an unfinished pass of 3.109.0, a `corrected` row behind one of its records | adopted; the defects question put once, in Phase 8 |
- [ ] **Step 9: Counts to 0:** "later interview round settles it" 1; "has already changed it" 1; "every code and design challenge" 1. ("is a section-7 answer like any other" and "No command logs an amendment" went with Task 7.) "section 4 alone" 2 to 1: the schema's sentence, which Task 5 made true. "only a row a slice deferred" 3 to 0 in `brd-reconcile.md` and 1 to 0 on its page, with Step 5b. **Checks**, `check-docs.sh --root .` among them, **then commit**: `feat(brd-reconcile): one confirmed list for section 12, a flag for a disputed code defect, and what a dropped requirement moves`.

### Task 9: The offer is withheld while a "no" is unsettled (P6-3, P6-4)

**Files:** Two commits. **9a**, every step but 2c and 2d: modify `plugins/product-workflows/commands/brd-reconcile.md` Phase 14 and the Final report; `commands/brd-interview.md`, its offer, and the pages Step 2b names; `plugins/workflows-core/references/next-phase-offer.md` (BRD lane: *Re-entry*, *The three are offered only …*, *The landed condition*) and the generated `brd.md`; the page's *What it offers next* and `:15`, `:984`, `:1036`; `docs/workflow.md:127`, `:159`. **9b**, Steps 2c and 2d: `commands/create-ard.md`, `specify.md`, `epics.md`, `prd-ground.md`, `prd-proposal.md`, `update-prd.md` and their pages.

**Interfaces:** Consumes Task 7's outcomes, Task 8's flag, Task 6's `blockers` and Task 4's draft. Produces, for Task 10: the causes that hold the offer, in these words.

- [ ] **Step 1: The triggers.** "any of these six is true" becomes "any of these is true"; the first six keep their order, since the text cites them by number.
  - First, gains: ", or a record this review reopened on an earlier pass over it, or a `[VD#n]` it rejects, still reads `reopened`". A re-run over the same review skips what that pass froze, and would else offer the PRD over a decision still open.
  - Second: "a `[C]` is still **held for the customer**, or the operator sent back an answer to an `[AS#n]` or an `[SR#n]` — never a `cannot-say`, which is an answer and holds nothing".
  - Third: "the review **challenged a code or a design finding** | the finding is in dispute and a downstream artifact would cite it; `/product-workflows:prd-ground` derives it again, without reading the challenge".
  - New rows, after the sixth:

  | Trigger | Why it blocks advancing, and what settles it |
  |---|---|
  | a code defect the customer's review disputes is flagged and no round record has answered the flag (`code-defect-log-format.md` §7): by this run, or by an earlier pass over this same review | the team has not answered; `/product-workflows:brd-interview` puts the entry again |
  | the operator sent back a row on a `[BR#n]` or a `[VD#n]` | no question holds it, so no package asks again; the customer's written reply settles it, taken in by this command |
  | a requirement the customer calls missing was recorded for a human | the PRD would leave it out; this command, run again on the same review, puts it again, to take in or reject |
  | section 2 reads `not-approved`, or the review names a blocker (`blockers`) — on a run that takes up a finished pass, as that pass's record gives them | nothing in the plugin clears it; the customer does. Print the row's own words on what would clear it and who clears it, and name no command for it |
- [ ] **Step 2: The re-entries.** *Work another round* also fires on the seventh trigger, the flag, by the same four bullets as a reopened decision, and its condition names it beside the first and the sixth: "**The same holds of a flagged code defect no round has answered**: that command opens a round for it once every round is closed." Its label reads "…, for the decision this run reopened, the code defect the customer disputes or the delivery-team question a round still holds open". The prose list gains two lines, which are never options, since neither run can start yet or needs a choice:

  ```
    • Take in a written reply — /product-workflows:brd-reconcile <BRD-KEY> @<the customer's reply> --free-text <merge-clause>  (<each row sent back, in the customer's words>)
    • Take in what was recorded for a person — /product-workflows:brd-reconcile <BRD-KEY> @<canonical copy> <merge-clause>  (<each missing requirement>)
  ```
  `<canonical copy>` is the copy *Canonicalise the returned review* wrote, as `BRD_RECONCILE_WALK_ABORTED` names it. "**Where no option but *Stop here* survives, put no question**: print the list, then that option's words on a line of their own."
- [ ] **Step 2b: A draft PRD is not to be landed (P7-3).** In *The landed condition*, and where `brd-reconcile.md:4514-4529` speaks of it: "A `prd.md` that is a draft by `workflows-core:epic-picker`'s *Finished, or a draft* test is not to be landed: print no landing for it, drop `/product-workflows:create-ard` and `/product-workflows:specify` as on any `prd.md` not landed, and name `/product-workflows:create-prd <SLICE-KEY>` in prose, whose first question starts it again." In `/brd-interview`'s offer, the paragraph on *The landed condition* not holding, after "while the landing beside the list says to land the file first": " — save on a draft, where the lane prints no landing and names `/product-workflows:create-prd <BRD-KEY>` in prose, whose first question starts it again". The two offers on a specs tree with no git stay: no run can tell there, and Step 2d's question catches it.
  Where a page says that `/create-prd` opens on its existing-PRD question beside a `prd.md` not landed, it gains "(on a draft a stopped run left, it starts again)": `docs/commands/brd-interview.md`, `docs/roles-and-phases.md`, `docs/brd-workflow.md`, `docs/workflow.md`, `docs/commands/brd-reconcile.md` (two places).
- [ ] **Step 2c: Five stops that land a draft (batch 1's review, I5).** `CREATE_ARD_PRD_NOT_HANDED_OFF`, `SPECIFY_…`, `EPICS_…`, `PRD_GROUND_…` and `PRD_PROPOSAL_PRD_NOT_HANDED_OFF` print the commands that land the file, and three of them forbid `/create-prd`. A PRD that ends at `## Goal`, once merged, is a finished one for good, since the default branch's copy is never a draft. In each command, before the command executes `require-on-main` on that `prd.md`, on a specs tree that is a git repository, with that file's own placeholder for the key (over a merged PRD, which a stopped *Overwrite* leaves, that gate stops first and prints the commands that push the half PRD over the whole one: batch 1's review, round 2, run in scratch):

  > **Where that file is a draft** by `workflows-core:epic-picker`'s *Finished, or a draft* test, print neither form but `<ID>: <path>/prd.md carries no lineage record: a /create-prd run stopped before it finished the file, or a person wrote it. This run read none of it. Do not land what a stopped run left: start it again with '/product-workflows:create-prd <PRD-KEY>', which goes on from the ids of a PRD the default branch holds. Only a PRD you know to be finished is committed and merged as it stands.`

  Each page, where it names the stop: "beside a draft that a stopped `/create-prd` left, the stop names that command instead". `/update-spec` takes neither PRD stop of `/specify`'s, so it stays. `phase-handoff.md` §4.4's *The first missing document* names the same landing and is the other session's: the controller hands it the sentence.
- [ ] **Step 2d: `/update-prd` typed on a draft (the same review, I6).** Phase 0 step 4's first paragraph: "authoritative without a test" becomes "authoritative, save a draft", and after it:

  > **A draft is no base.** Where that `prd.md` is a draft by `workflows-core:epic-picker`'s *Finished, or a draft* test, say that it carries no lineage record and that the default branch does not hold it as it stands, and ask: `choices: ["Stop; start it again with /product-workflows:create-prd <ADDRESS> (Recommended)", "It is a finished PRD — update it", "Cancel"]`, on a specs tree that is no git repository with no `(Recommended)`, since a PRD written before 3.72.0 reads the same there. *Stop* prints that command for the user to type and ends the run.

  `create-prd.md` Phase 0 step 6 quotes the old words, "whose base is that same file "authoritative without a test"": the quotation becomes "authoritative, save a draft". The page's sentence on the base ("and therefore the base without a freshness test") gains the draft. Trace, for 2c and 2d: a draft never committed; one committed by hand on a branch of the user's own; a draft over a merged PRD; a merged PRD from before 3.72.0 (no draft: as today); a PRD finished and not handed off (the stops print the landing, as today). Count "authoritative without a test" 2 to 0.
- [ ] **Step 3: Beside either list**, in prose: section 11's sentence, verbatim; each challenge, as *Apply the required corrections* says; each requirement a record of this run corrects, "ground on its earlier text: nothing checks the corrected one unless you run `/product-workflows:prd-ground` for it"; and, on a slice that holds no requirement of its own, that a missing one taken in gives it none.
- [ ] **Step 4: The neighbours.** The paragraph on what the run may have changed commercially lists what makes a run `no`, and *Say plainly what remains* names what settles each: both take the new causes. "Written as a single array this phase offered ten options …" goes: it tells a past state. And the hold is this run's alone, in one sentence: "A later run, over another file, does not know of it, and `/product-workflows:create-prd` typed by hand is stopped by nothing."
- [ ] **Step 5: The lane, the overview page and the page** say the same causes; regenerate `brd.md`. "a code claim challenged" becomes "a code or design finding challenged".
- [ ] **Step 6: Trace**: for each state the triggers fired, the prose lines, the array.

  | State | Must happen |
  |---|---|
  | October review | first trigger; *Stop here*, *Work another round* where every round is closed |
  | every question answered, section 2 `not-approved` | no advance option, no array, no command for it, the customer's words |
  | first run: `[CDF#2]` flagged, a missing requirement recorded for a human; the re-run takes the requirement in | held still, by the seventh row |
  | first run: `[VD#4]` reopened; a re-run over the same review before `/brd-interview` | held still, by the first |
  | `/create-prd` lost in a long grill, then a written answer reconciled | `/create-prd <SLICE-KEY>` named in prose; no command that lands the fragment |
  | a pass of 3.109.0 taken up at *Handoff* | no blocker on its record: read as none, and said so |
  | section 10 names one blocker, nothing else in the review | no `BRD_RECONCILE_EMPTY_DIGEST`; held as above |
  | "None", then "three things remain for the delivery team" | not held |
  | only `[DG#2]` challenged | third trigger; the challenge printed beside *Re-ground a moved claim* |
  | `[AS#1]` `cannot-say`, all else settled | advances |
  | `[AS#1]` sent back by the operator | second trigger; *Package again* |
  | one missing requirement recorded for a human | the ninth row; its line, no array |
  | a flag, one round open on held questions only | *Work another round* not offered; the flag named as waiting behind *Package again* |
  | `approved`, nothing else | the advance array, the readiness sentence beside it |
- [ ] **Step 7: Counts.** "any of these six" 1 to 0; "challenged a code claim" 6 to 1, `brd-workflow.md`'s, which is Task 10's (a diagram label stays quoted); "code claim challenged" 1 to 0; "Written as a single array this phase offered ten options" 1 to 0. **Checks**, `check-docs.sh --root .` among them, **then commit** 9a: `feat(brd-reconcile): no PRD offer while a customer's "no" is unsettled (P6-3, P6-4)`. 9b, with the same checks: `fix(product-workflows): a draft PRD is started again, never landed or refreshed (P7-3)`.
- **9a as built, where it differs from the steps above.**
  - The first trigger reads the register: any `[VD#n]` or `[CD#n]` that reads `reopened` as the run leaves it, whoever reopened it. The flag's reads every record in the slice's folder. So a run over another file holds for both, which Step 4's sentence would have denied.
  - Step 4's sentence says what is left: what only the review or its run holds, a later run over another file does not know. That run names each earlier record that still holds such a point, and says that it did not read whether it is settled.
  - A `not-approved` verdict and a blocker are cleared by a later review that approves and names none, or a re-run over the first review would hold for ever. The way out is printed: the written reply that says they approve, or another package.
  - The third trigger covers the derivation matrix, and drops a finding that reads `SUPERSEDED` since.
  - *Take in a written reply* stands for an answer to an `[AS#n]` or `[SR#n]` sent back too.
  - Phase 4: a candidate whose target a later pass over another file froze a record on is not offered again. Else taking the first review up again for a missing requirement could put an earlier word over the reply that settled it.
  - Step 3's "unless you run `/product-workflows:prd-ground` for it" is left out: no grounding run reads a corrected requirement.
  - After the review of 9a: a challenge a grounding pass upheld is answered by the operator's word, asked in Phase 6 of a run over the same review and written `- **Upheld:** [CG#4]`; an answer sent back to a `[C]` that is no longer held holds the offer; a row wanted and not built is printed with the file, the cell and both commands; `/brd-interview` offers the three on the lane's two conditions and never past such a row; an item the list for a person holds is named there alone.
- **A held question falls with its requirement (the coordinator's ruling, 2026-12-24).** Phase 8's last step closes a held `[C]` whose every requirement the customer has dropped, with or without a `- **Requirement defect:**` line, as `answered by the customer — nothing frozen: its requirement <[BR#n], …> was withdrawn`, and holds it again where that requirement is wanted again. A question that asks about another requirement too stays. A drop, whatever it answers, also supersedes an earlier answer that reads `open` or `reopened` and whose question asks about that requirement alone.

  | State | Must happen |
  |---|---|
  | 2/3 held, on `[BR#8]` alone, no defect line; the review drops `[BR#8]` | 2/3 closed with it; the next package does not hold it |
  | the same, 2/3 also about `[BR#9]` | stays held |
  | 2/3 on `[BR#8]` by its heading, with a `- **Requirement defect:**` line on a defect raised on `[BR#1]`, or a `- **Rejected row:** [BR#6]` line, taken over from a dropped question | stays held |
  | a held question on no requirement at all | stays held |
  | then "`[BR#8]` after all" | the row put back, 2/3 held again, its round open again |
  | 2/3's answer frozen `open` for want of its reason, then `[BR#8]` dropped | that record superseded; 2/3 closed |
  | 1/25 drops `[BR#10]`; an earlier `decided` answer on `[BR#10]` alone | superseded, not reopened |
  | `/brd-package` and `/brd-interview` of 3.109.0 on such a tree | read it as *answered by the customer*: settled |

### Task 10: What the neighbours say of it

**Files:** Modify `plugins/product-workflows/commands/create-prd.md`, `create-ard.md` and `specify.md` with their pages, each place by the phrase its step quotes (all counted once in each file on `3189a40e0` and on `fix/full-review-demo`, and in no text of batch 1's fix round); `agents/prd-reviewer.md`; `commands/brd-interview.md` (*A decision the re-grounding moved*, the Final report) and its page; `plugins/product-workflows/docs/brd-workflow.md:53`, `:145`, `:236`, `:312`; `docs/reference/agents.md:28`; `docs/reference/references.md` (the register and schema rows, where a clause is now false); `.claude/rules/brd-route.md` (the `/brd-reconcile` line). LP2 edits two of these on other lines.

**Interfaces:** Consumes the six forms of Task 7, the flag of Task 8 and the causes of Task 9. Two commits: **10a**, Steps 1, 1b, 2 and 4, once batch 1 is merged, beside Tasks 6 to 9, whose words Step 1 already holds; **10b**, Steps 1c, 3 and 5, after 9.

- [ ] **Step 1: `create-prd.md`**, the paragraph that says "**Which route can carry it is a fact about the register, so decide it before asking.**" The next sentence, "`/product-workflows:brd-reconcile` freezes a `[CD#n]` only from a customer's answer to something the package put to them — …", becomes: "`/product-workflows:brd-reconcile` freezes a `[CD#n]` from the customer's own word on something this slice's package states: an answer to an open `[C]` question, an `[AS#n]` or an escalated `[SR#n]`, or a re-answer of a `[C]` whose live record is already a `[CD#n]`; a requirement this slice claims, corrected or dropped; a decision of ours, rejected; or a requirement the package left out (its *Ingest the review* table); any other row is `unmatched` and never frozen — or, in its contract mode, …", the contract half unchanged. "only where it answers one of those" becomes "only where it is one of those", "a decision on a gap nobody put to the customer" becomes "a decision on something the package never stated", and the second array's lead-in, "Where the report answers a `[C]`, `[AS#n]` or `[SR#n]` as above in the customer's own written answer:", reads "Where the report is one of those, in the customer's own written answer:". The arrays stand. The page: "**You hold the customer's own written answer to something a package put to them** — an open `[C]` question, …" gains ", or their written word on a requirement, or on a decision of yours, that the package states"; "**Otherwise** — a gap nobody put to the customer" becomes "**Otherwise** — something the package never stated".
- [ ] **Step 1b: The reason not to reopen a decision, in `create-prd.md`, `create-ard.md` and `specify.md`**, after "It may not reopen a `[VD#n]` or a `[CD#n]`** (D3)." It is false of a `[VD#n]` decided again since the last review. `<artifact>` is "this PRD", "this ARD" and "this specification".
  - Old: "Those decisions arrive carrying customer sign-off in writing, and a grill that re-litigates one manufactures a contradiction between <artifact> and a document the customer has already agreed to."
  - New: "Those decisions are the delivery team's or the customer's own, on a record the customer reads, and a grill that re-litigates one manufactures a contradiction between <artifact> and that record."
  - Their three pages, under *See also*, say the same: "and the customer sign-off that makes those decisions unreopenable here" becomes "and what may reopen one of those decisions, which this command never does".
  - Counts: "customer sign-off in writing" 3 to 0; "a document the customer has already agreed to" 3 to 0; "the customer sign-off that makes those decisions unreopenable" 3 to 0.
- [ ] **Step 1c: A corrected requirement reworded since, in `brd-interview.md`.** It needs `fix/review-a-ground` (in `fix/full-review-demo`), whose `/prd-ground` writes the note. In *A decision the re-grounding moved*, after "so no finding of its list can read `SUPERSEDED` (`decision-register-format.md` §6).":

  > **Where such a record is a `decided` `[CD#n]` that corrects or drops a requirement** — its `statement` names the `[BR#n]`, or its `settles` a defect raised on it — **and a superseded finding on that requirement carries the note `the requirement was reworded`, the final report names the two**: the customer's document words the requirement anew, and their earlier word still corrects or drops it. This run settles nothing and raises no question, since no file says which came later. Where the document did, the customer's written reply saying so, taken in by `/product-workflows:brd-reconcile <BRD-KEY> @<their reply> --free-text`, takes the earlier word back.

  The Final report's list, after the records that wait: "every customer decision on a requirement a revised document reworded, with that requirement". The page says it in one sentence. Trace:

  | State | Must happen |
  |---|---|
  | `[CD#12]` corrects `[BR#4]`, `evidence: []`; a revised document rewords `[BR#4]`; `/brd-split`, `/prd-ground`, `/brd-interview` | both named, with the way out; the register untouched |
  | `[CD#10]` drops `[BR#3]`, ground before the drop | the same |
  | the customer corrects the new words, frozen as `[CD#15]` | named too, in each later run: the operator knows which came later |
  | an answer whose `evidence` names a finding on `[BR#4]` | LP3b's test takes it; this sentence does not |
  | `[BR#4]` was never ground, or the run was `--no-code` | not named: there is no note |
- [ ] **Step 2: The customer's own word, in `prd-reviewer.md`.** In the dimension Task 3 wrote, its sentence on a `decided` `product` record that no row holds and the PRD neither states nor names, after "→ `MAJOR`": ". The customer's own word, a record whose `options_considered` is the pair `as the package states` / `not as the package states`, a missing requirement taken in among them, is always such a record, and → `BLOCKER`; one on a `[VD#n]` decided again since counts only where it still stands against that decision (`decision-register-format.md` §1, `options_considered`); one whose `statement` drops a requirement, puts it off or agrees that it is not built is met by a PRD that does not build it". "Always", since batch 1's fix round narrows the sentence to a record that says what the product does, and a bare rejection may say neither what it does nor what it is not to do. Trace: `[CD#11]`, `A requirement the package left out: …`, decided, product, in no story → `BLOCKER`; `[CD#4]`, an answer to a question, in no story and on no row → `MAJOR`; the same two named in an open-question line → neither; `[CD#9]`, a bare rejection of `[VD#4]`, whose position the team then changed, and the PRD follows the new one → neither; the same with the position kept, the PRD stating it and naming no open question → `BLOCKER`; `[CD#10]`, dropping `[BR#3]`, the PRD silent on `[BR#3]` → neither.
- [ ] **Step 3: The pages and the rules line.** `brd-workflow.md`: `:53`, the edge's label, and `:145` say "a challenged code or design finding"; `:236`, `/brd-reconcile` freezes each confirmed answer, and each requirement corrected, dropped or missing and each decision of ours rejected that you confirm, and flags a code defect the review disputes; `:312` lists the causes in Task 9's words. `references.md`: the register's row, that a `[CD#n]` may answer no question of yours; the schema's, that an assumption is answered in section 8. `brd-route.md`, the `/brd-reconcile` line: the same, in a clause. `agents.md:28`: one decision for each target, from any section; its model column and the agent's `description` give the reader's tier since Task 7.
- [ ] **Step 4: Trace:** the operator reports, with the customer's e-mail in hand, "they dropped 3.6" on a slice whose package was sent: the second array, reconcile first. The same with their own notes only: the third array, an `[AS#n]`.
- [ ] **Step 5: Sweep the subject**, not the wording: `unmatched`, `never frozen`, `three id`, `section 4` and `held back`, over the counted scope, each hit read against Tasks 5 to 9. "only from a customer's answer" 1 to 0; "challenged a code claim" 1 to 0.
- [ ] **Step 6: Checks, then commit.** 10a: `fix(create-prd): what a customer's review can settle, and a PRD that passes over the customer's own word is blocked`. 10b: `docs(brd-route): what a customer's review can settle, and /brd-interview names a corrected requirement reworded since`.

### Batch 2 gate (the controller)

- [ ] As batch 1's: merge `origin/main`, the whole chain, exit 0.
- [ ] One walk on paper of the October review through `brd-reconcile.md` as it then stands, Phase 3 to 14, then `/create-prd` on the result: every requirement, both rejected decisions and all three missing requirements are in the PRD, or named by the run that owns them.
- [ ] The sentence that a revised document "puts every row of the root's ledger back to `unallocated`" (Phase 9) is true on `75e79b8fc` (`brd-intake.md:2234`); read it again beside LP1 and LP2 as merged.
- [ ] A reviewer reads the opening, Phase 1 and Phases 3 to 14 of `brd-reconcile.md` end to end, not the diff: the file is 558 KB, and most of its rules cite one another.

---

### Task 11: The release files

**Files:** both `CHANGELOG.md`, both `plugin.json`, `.claude-plugin/marketplace.json`, `.claude/rules/plugin-updates-coupling.md`, `docs/superpowers/to-fix.md`, `docs/superpowers/to-test-on-real-project.md`, `docs/superpowers/verification/`.

- [ ] **Step 1: Versions.** A minor of `product-workflows` and of `workflows-core`; the numbers are the controller's, taken with the other session on the day.
- [ ] **Step 2: Changelog**, in a user's words, the finding ids in brackets. What asks something new of them stands first: `/brd-reconcile` asks about corrected, dropped and missing requirements and rejected decisions; it shows the section-12 list once; it holds the PRD offer back, with the reasons; `prd-reviewer` blocks a PRD that leaves a requirement out. And, among the first lines: a second package no longer asks the customer about a requirement they dropped or agreed not to have built. `/brd-interview` names a corrected requirement that a revised document has reworded. A PRD that a stopped run left half-written is started again: no command tells you to merge it, and `/update-prd` asks first.
- [ ] **Step 3: The coupling bullet**: install both together. Beside an older `workflows-core`, `/create-prd` writes `Traces to:` lines that its lineage check reads as a change of every story, and its pre-lint does not check the rows; and the older core's customer block still asks the customer's agent for a row on every requirement in scope, against the schema beside it in the same prompt. Beside an older `product-workflows` the new pre-lint counts `- [ ]` lines and reports a `[NEEDS CLARIFICATION]` that command still writes; nothing stops. **Every machine that shares a specs repository updates before a reconciliation started under this release is finished there**: an older `/brd-reconcile` that adopts its pass ignores `amends` and closes every open defect on a corrected requirement. And the first run that rewrites an older PRD's open-question section makes later documents ask, once, about a changed PRD.
- [ ] **Step 4: `to-fix.md`.** Batches 3 and 4 as one entry, with the design's note: until batch 3, `/update-prd` does not keep rule 1. OLD-NAME-PARENT goes (Task 4 Step 11).
- [ ] **Step 5: Live tests**, in that file's form: CARRY-CLEAR (a requirement no question touched is in the PRD); CARRY-SENTENCE (a requirement of several sentences); CARRY-NO (a review with one corrected, one dropped, one missing requirement, one rejected decision, one disputed code defect and `not-approved`; then the second round, where the customer accepts the decision and is asked nothing about the dropped requirement and is shown the corrected one as corrected); CARRY-DRAFT (a `/create-prd` killed in its grill; `/create-ard` and `/update-prd` typed beside the draft; then `/create-prd` again); CARRY-HEARD (whether the customer reads the next package's list of what they settled, and the corrected requirement in it, as having heard them; a correction given as the answer to a question, where it amended no defect, is not marked as one); CARRY-REWORD (a revised document rewords a corrected requirement: `/brd-interview` names the two).
- [ ] **Step 6: Gates as each batch's, then commit**: `release: product-workflows <v>, workflows-core <v>`. The verification record is written last.
