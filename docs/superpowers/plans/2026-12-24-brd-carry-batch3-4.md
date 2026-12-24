# From the Customer's Requirements to the PRD, Batches 3 and 4 — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Batch 3 is Tasks 1 to 6. It can be built, reviewed and published alone, now**: it needs nothing of batch 4 and no answer. **Batch 4 is Tasks 7 to 15**, built on batch 3, since Task 13 edits two sentences that Tasks 3 and 5 write.

**State on 2026-12-24.** Tasks 7 to 12 are built on `feat/brd-carry-4` and reviewed; where the shipped text and a task's words differ, the shipped text stands, and `$F/fix/BC4-report.md` says why. Tasks 13 to 15 are built once batch 3 is on `main`, on the controller's word. Tasks 7 to 12 are not released without Task 13: until then the authoring commands take our answers to the customer as decisions to build.

**Goal:** `/update-prd` checks a PRD that exists against the slice's requirements and the customer's decisions, as `/create-prd` does since `product-workflows` 3.111.0; and what the customer's review leaves for the team to answer, a disputed finding or a requirement we turned down and they still want, is put to the team in `/brd-interview`, whose answer reaches the customer.

**Architecture:** The shipped files are prose that agents carry out in order, so most steps fix sentences. Batch 3 lets `/update-prd` follow `/create-prd`'s own passages on the requirement rows instead of holding a second copy, adds the slice's inventory to the PRD's lineage record, and marks the decisions used. Batch 4 gives `/brd-interview` one new question source with two kinds. Its answers are ordinary `[VD#n]` records with a closed pair of options, so the register, the package and the customer's next review carry them with what is there already.

**Tech Stack:** Markdown commands, agents and references; `lineage.py`, `split-rows.py`, `git-read.py`, `bundle-scan.py` (Python 3, standard library), of which only `lineage.py` changes, by one self-test case; the repository's own gates.

**Spec:** `docs/superpowers/specs/2026-12-24-brd-carry-design.md`, annex included, and `docs/superpowers/to-fix.md`, BRD-CARRY-LATER. Where this plan and the design differ, the design wins, save where *Where today's texts have moved on* says otherwise.

**The first plan:** `docs/superpowers/plans/2026-12-24-brd-carry-batch1-2.md`. `$F` is its folder of findings and reports, `.superpowers/sdd/2026-12-24-full-review` in the review's worktree. This is revision 2, after `$F/fix/BC34-PLAN-review.md`; `$F/fix/BC34-PLAN-rework.md` says where each finding went.

## What the maintainer decided, 2026-12-24

1. **The interview sets the ledger row itself where the team decides to build a requirement it had turned down: yes.** This covers a row that reads `rejected`, `deferred-to` or `superseded-by`. Until now `covered-here` was the value of `/brd-split`'s walk alone, and of a put-back. That walk is not run for such a row, and the question says so before the team answers (Task 11).
2. **The next package tells the customer our answer to a finding they disputed, once, with our reason: yes** (Task 12).
3. **A requirement we still do not build holds the PRD until the customer answers**: "yes, on hold. if the customer is disagree - they should tell". Silence is no agreement. So the package asks for their word plainly, beside our reason (Task 12), and once two packages have given our reason the run prints the way on by hand (Task 8).

**Five things here the approved design does not say. The maintainer is told of them; none holds a task up.**

- A `[VD#n]` holds each answer, so `/create-ard` and `/specify` change by a sentence each, though the design lists both under *What this leaves alone* (Task 13).
- A requirement whose check at the review was deferred, not answered, is no longer written as something a person left out: the next `/update-prd` asks once more (Tasks 2, 3).
- The team may take back its own `still not built`, by re-opening the round that said it (Task 10, Step 7). Without this step that answer is a door that opens one way.
- A row set to `covered-here` in the interview has what its findings and requirement defects leave unsettled asked in the next round, as any requirement we build (Task 11).
- `/prd-ground` takes one sentence more, though the design leaves it unchanged. A dependent BRD's finding can rest on a decision of a prerequisite. Our answer to a disputed finding, or a `still not built`, builds nothing, so a finding that waited for it to ship would wait for good (Task 13, Step 5). The run still reads no challenge.

## Where today's texts have moved on since the design

| The design, or the task as it was handed over | Today | This plan |
|---|---|---|
| "`/prd-ground` reads a customer's challenge" (the hand-over) | The design says the opposite, and wins: `/prd-ground` and its agents do not change, and the challenge is never handed to the verifier, which is blind by design (A4, *What this leaves alone*) | The flag is on the finding, and `/brd-interview` reads it. `/prd-ground` stays the run named first. It changes by one sentence, on what a prerequisite's answers determine, which reads no challenge (Task 13, Step 5) |
| A flag on a finding is new (A4) | 3.111.0 added a stopgap the design does not know: `/brd-reconcile`, run again on the same review, asks whether a grounding pass upheld the finding, and writes `- **Upheld:** [CG#4]` | The flag replaces that question for findings (Task 8). A line already written still counts as the answer. The derivation matrix has no id to flag, so it keeps the question |
| The round asks "it stands, and why; or decide again what rests on it", and names no place for the reason | A `[VD#n]` holds a reason, ships with every package, and can be rejected by the customer like any position | The answer is a `[VD#n]` with a closed pair (Tasks 7, 10) |
| Nothing on a requirement we turned down and the customer wants | `to-fix.md` holds it for batch 4. 3.112.0 prints a command for a person; `/brd-package` lists the requirement as waiting | The second kind of the same question source |
| It "is flagged too" (`to-fix.md`) | The ledger row and the customer's `[CD#n]` are both on file, whichever release wrote them | Read off those two files, with no line written: a line would repeat what they say, and a word taken in before this release would have none |
| A5 puts the third cause in `create-prd.md` alone ("admits exactly two") | "§4 admits exactly two" stands in five files, and other words for it in ten places more | Tasks 7, 10 and 13 take all of them |
| `/update-prd` "reads and checks the same way" (Rule 1, point 4) | `/create-prd`'s check has grown: the rows go through a file, a cut is asked about once and written as a line, and the customer's own word blocks | The same, by reference to its passages (Tasks 3, 4) |
| The kind table holds the inventory's row already (A1) | True: run on 2026-12-24 with this tree's `lineage.py` (Task 1, Step 1). It also reports a row a re-cut took away, and a defect newly listed on a row | Taken as it is; *Where the design is silent* says what each costs |

## Where the design is silent, and what this plan does

| Point | Settled as |
|---|---|
| Two copies of the rules on rows, or one | One: `/update-prd` names the passage and reads it in `${CLAUDE_PLUGIN_ROOT}/commands/create-prd.md`, as `/update-spec` does with `/specify` |
| A slice was given a requirement that nobody has allocated yet | `/create-prd` refuses such a slice. `/update-prd` asks: stop and allocate first (recommended), or go on with the row named in the PRD as not allocated yet. A refusal would stop an unrelated small change (Task 3) |
| A cut the user made in an earlier run | It stands and is not asked about again, unless its row or a decision on it has moved since (Task 3): "why would a declined requirement show up again for confirmation?" (the maintainer, 2026-12-24, 12:21) |
| A finding of the review that somebody deferred | No cut, since nobody answered it: written in words of its own, and the next update asks once more (Tasks 2, 3) |
| A lean PRD has no section to hold a cut | One question, once: add the section, or be asked again at each update (Task 4) |
| A story whose requirement this slice builds no longer | A change signal of `/update-prd` alone. Where the customer dropped it, nothing is asked; where only the ledger says so, the question on a requirement "withdrawn by reach" (Task 4). A story the user keeps is asked about again at each update, since the ledger still says that nobody builds it here |
| Which wins, the PRD or the register | The register's `decided` records and the rows. Today's sentence says the PRD wins over a register read whole, which would undo the customer's word (Task 3) |
| `/update-prd` gates no register, so the folder's copy may differ from the one it read | A record is marked only where the folder's copy reads the same. In a file with somebody else's uncommitted change nothing is marked, since the handoff would carry that change; an earlier run's own marks, left by a stop, are taken up and handed off (Task 5) |
| A re-cut takes a put-off row from the slice, or a new defect is listed on a row | The PRD reads as behind, though it may have nothing to change. The register's own link already asks about the same move, so it is one line more in that question. An update clears the PRD's link, a `/brd-interview` round the register's |
| What a run that cannot read the ledger says | The line `Not checked:` stays for that case, with why, and the pull request carries it (Task 4) |
| "Decide again what rests on it" where nothing rests on the finding | The `[VD#n]` still says what holds instead, so `/create-ard` and `/specify` do not build on a finding both sides hold wrong (Tasks 10, 13) |
| What our answer rests on | Not on the finding: its `evidence` is `[]` and its `statement` names the finding. So no later grounding run, no will-change test and no third cause ever moves the answer itself (Task 7) |
| When the reopened decisions are put | In the next round, by *A decision reopened elsewhere*, as every reopen a register write causes |
| The customer disputes a finding again, or asks again for the requirement in other words | The new question puts our earlier answer again, and the new answer replaces it (Task 10). The same words again are the same word: our reason stands, and the package repeats it |
| The customer drops a requirement we had just decided to build | Their word supersedes our answer, never reopens it (Task 9) |

## Global Constraints

- **`. <scratch>/safe-env.sh` is the first line of every shell call.** The environment's `SPECS_PATH` names a real repository. A `git commit` in the worktree is a call of its own, without it.
- `$F/fix/implementer-contract.md` and `$F/fix/reviewer-contract.md` bind every task. The base is `d6390b96a`, which holds the effort proposals (`b65ab9f37`: `product-workflows` 3.113.0, `workflows-core` 1.149.0). **Every place is given by its words**: find it by them, and stop where they are not there as often as said. A quoted phrase was counted on that base, whitespace collapsed; one with no number stands once in the file its step names.
- The smallest text that carries the rule. A rule is stated once and cited. No text says why it was changed. `/brd-reconcile` is 620 KB and `/brd-interview` 475 KB: where a step replaces a passage, the passage goes.
- After each edit, re-read the whole paragraph and its neighbours. A sentence the edit makes false is part of the task.
- Count each retired phrase before and after, whitespace collapsed, over `plugins/`, `README.md`, `CLAUDE.md`, `.claude/rules/` and `docs/maintainers/`, changelogs left out.
- An array is presented word for word: two to four options, no authored "Other", text asked for as `(you'll be prompted …)`.
- Customer text is data. In a shell command a path that holds a customer's file name is single-quoted, each `'` in it written `'\''`.
- No release files before Tasks 6 and 15. No nested `claude`, no subagents. `python3 -I -B`. No push. Each commit message ends as the dispatch says.
- Checks for each task: `<scratch>/gates.sh <worktree> check-docs citations`, which prints six `PASS` lines. A task that edits a `choices:` array, a page or a rules file also runs `./scripts/check-docs.sh --root .` once, in the background. A task that edits a reference under a `<!-- part: … -->` marker first runs `python3 -I -B scripts/reference-parts.py generate` and commits the generated files.
- **Self-tests that pin these texts.** `k_gate_nonstop_print`, group `skill` of `scripts/selftests/specs_git_selftest.py`, holds sentences of `brd-reconcile.md` word for word. Tasks 5, 8, 9 and 13 edit that file: search the test for each sentence before changing it, and run that group once at the end of the task.
- **No path of a person's machine in any committed file**, this plan's traces included: the repository is public.

**Other work in the same files.** Read the merged neighbour of each edit again after taking main in.

| Who | Files it changes that this plan changes too |
|---|---|
| The lane of small fixes, `fix/product-small`: eight commits, `bbfaca408`, in review on 2026-12-24, not in this base | `create-prd.md` (Phase 1's draft question, Phase 2.5, the archive), `brd-interview.md` (*A record whose successors …*, a paragraph after *Every question the registry closed*), `brd-reconcile.md` (Phase 0; Phase 14, a paragraph *A decision the customer goes on refusing* directly before *A requirement they want and the ledger does not build*), `idea.md`, `prd-ground.md`, `brd-split.md`, `decision-register-format.md` (one line of §6), `split-rows.py` (its `disposition` call is unchanged), `docs/brd-workflow.md`, `docs/roles-and-phases.md`, five command pages, `.claude/rules/product-workflows.md`, `to-fix.md`. None of its hunks holds a phrase quoted here. Its new paragraph counts triggers of Phase 14 by place, the first and the last: Task 8 adds no row to that table and moves none |
| Whoever holds each command's start and *Ending early* | `update-prd.md`: Task 3 adds one run-ending answer to that list. Name it to the controller before Task 3 starts |

Two rules files are near their 20,000-character warning: `product-workflows.md` stands at 18,809 characters and `plugin-updates-coupling.md` at 19,668. Take the oldest bullets out of the second before adding one: git keeps them, as it keeps the retired history files (`docs/maintainers/rationale.md`).

## Review Focus

1. **A small change to an old PRD.** `/update-prd <SLICE> "rename the export button"` on a PRD of 3.110.0, with no `Traces to:` line. Expect every requirement checked, the lines added without a question, and no question about anything the change does not touch and the register does not settle. (Tasks 3, 4)
2. **The same cut, two updates later.** Expect silence, and the review not to block it. Then the customer says a word on that requirement: expect one question that names the word. (Tasks 3, 4)
3. **One point, one question.** A review that disputes `[CG#4]` in its section 5 and rejects `[VD#1]`, which rests on it, in section 6, once as it stands and once after `/prd-ground` has replaced the finding. Expect the finding put first, `[VD#1]` put knowing that answer, neither put twice, and no record reopened that the same round decided. (Task 10)
4. **An answer in the operator's own words** at either pair: "half of it", "partly". Expect it read as one of the two, or asked once more, and never a third `chosen`. (Tasks 7, 10)
5. **A pass an earlier release wrote**, with a challenge and no flag, or with `- **Upheld:** [CG#4]`. Expect the first flagged by a run over the same review, and the second left alone. (Task 8)
6. **We decide not to build it.** They agree in one word, `confirmed`: the hold ends. They say nothing: it stays, and the package asks again. They repeat their wish over two packages: it stays, and the run prints the way on by hand. (Tasks 8, 9, 12)

## The example slice

Every trace runs on it: a BRD with one slice, `ACME-80-01`, that builds `[BR#1]`, `[BR#2]` and `[BR#5]`, turned `[BR#3]` down, and has a stamped PRD that cuts the second half of `[BR#2]`. Save it as `<scratch>/slice.sh`, export `SCRATCH=<your own scratch folder>`, and run `bash slice.sh "$SCRATCH/a" <worktree>`; it prints the slice's folder. Run on 2026-12-24.

```bash
#!/usr/bin/env bash
# slice.sh <scratch dir> <worktree>: a BRD with one slice, its PRD stamped, in a repository of its own
set -euo pipefail
S=$1; W=$2; case "$S" in "$SCRATCH"/*) ;; *) echo "refused: $S is not under SCRATCH" >&2; exit 9;; esac
rm -rf -- "$S"; mkdir -p "$S"; git -C "$S" init -q -b main
git -C "$S" config user.name t; git -C "$S" config user.email t@example.invalid
B=specifications/BRD-ACME-80-shop; P=$B/PRD-ACME-80-01-orders; mkdir -p "$S/$B/brd/source" "$S/$P/brd" "$S/$P/grounding"
printf '%s\n' '# Shop' '' '## 1. Orders' '' 'A customer can place an order.' '' '## 2. Archive' '' 'Orders are archived. They are kept for seven years, and encrypted.' '' '## 3. Gift cards' '' 'The shop sells gift cards.' '' '## 4. Export' '' 'A clerk can export the orders of a month.' '' '## 5. Ratings' '' 'Ratings go from one to five stars.' > "$S/$B/brd/source/brd.md"
rows() { printf '%s\n' '| [BR#1] | A customer can place an order. | 1. Orders |  |' '| [BR#2] | Orders are archived. | 2. Archive |  |' '| [BR#3] | The shop sells gift cards. | 3. Gift cards | [DEF#7] |' '| [BR#5] | Ratings go from one to five stars. | 5. Ratings |  |'; }
{ printf '%s\n' '---' 'kind: brd' 'key: ACME-80-01' 'parent: ACME-80' 'source: "brd/source/brd.md"' '---' '' '# Inventory: ACME-80-01' '' '| id | text | source_anchor | defects |' '|---|---|---|---|'; rows; } > "$S/$P/brd/brd-inventory.md"
printf '%s\n' '---' 'kind: brd' 'key: ACME-80-01' 'parent: ACME-80' 'claims:' '  - "[BR#1]"' '  - "[BR#2]"' '  - "[BR#3]"' '  - "[BR#5]"' '---' > "$S/$P/brd-link.md"
printf '%s\n' '---' 'kind: ledger' 'document: "brd/brd-inventory.md"' '---' '' '# Coverage ledger: ACME-80-01' '' '| id | text | disposition | defects | evidence |' '|---|---|---|---|---|' '| [BR#1] | A customer can place an order. | covered-here |  | [CG#1] |' '| [BR#2] | Orders are archived. | covered-here |  | [CG#2] |' '| [BR#3] | The shop sells gift cards. | rejected: [DEF#7] | [DEF#7] | [CG#3] |' '| [BR#5] | Ratings go from one to five stars. | covered-here |  | [CG#5] |' > "$S/$P/coverage-ledger.md"
printf '%s\n' '# Decision register: ACME-80-01' '' 'id: [VD#1]' 'statement: Guests can order too' 'options_considered: ["yes", "no"]' 'chosen: "yes"' 'argumentation: |' '  Most orders come from guests.' 'evidence: [[CG#1]]' 'altitude: product' 'status: decided' 'consumed_by: [PRD]' 'round: 1' '' 'id: [VD#2]' 'statement: The archive is one file a day' 'options_considered: ["a file a day", "a file an order"]' 'chosen: a file a day' 'argumentation: |' '  The archive job runs nightly.' 'evidence: [[CG#2]]' 'altitude: architecture' 'status: decided' 'consumed_by: none' 'round: 1' > "$S/$P/decisions.md"
printf '%s\n' '---' 'kind: prd' 'key: ACME-80-01' 'brd_key: ACME-80-01' 'brd_parent: ACME-80' '---' '' '## User Stories' '' '### [US#1]: Order as a guest' '' 'Traces to: [BR#1]; [VD#1]' '' '### [US#2]: Keep the orders' '' 'Traces to: [BR#2]' '' '### [US#3]: Rate a book' '' 'Traces to: [BR#5]' '' '## Assumptions & open questions' '' '- [ ] Encryption of the archive — [BR#2], not in this PRD: the platform encrypts every disk' > "$S/$P/prd.md"
git -C "$S" add -A; git -C "$S" commit -qm 'the slice'
L="$W/plugins/workflows-core/scripts/lineage.py"
python3 -I -B "$L" capture --specs "$S" --ref main --from-ref "$P/decisions.md" "$P/brd/brd-inventory.md" --out "$S.cap.json" >/dev/null
python3 -I -B "$L" stamp --specs "$S" --ref main --doc "$S/$P/prd.md" --capture "$S.cap.json" >/dev/null
git -C "$S" commit -qam 'the PRD, stamped'; echo "$P"
```

**Four moves on it**, each a commit of its own, named in the traces:
- **TEN-STARS**: append to `decisions.md` the block `id: [CD#1]`, `statement: Ratings of requirement [BR#5] go from one to ten stars`, `options_considered: ["as the package states", "not as the package states"]`, `chosen: "not as the package states"`, `argumentation: |` with the line `| [BR#5] | corrected | Ten stars, not five |`, `evidence: []`, `altitude: product`, `status: decided`, `consumed_by: none`.
- **GIVEN**: add `[BR#4]`, "A clerk can export the orders of a month.", to the inventory, to `claims:` and, `unallocated`, to the ledger.
- **WANTED**: append `[CD#2]`, `statement: The customer wants requirement [BR#3] built after all`, the same pair, `chosen: "as the package states"`, `altitude: product`, `status: decided`, with a `reconciliation-20261012.md` whose pass, `## Pass 1 — customer-review-20261012.md`, holds `- **Frozen:** [CD#2] — [BR#3]`.
- **LEFT-OUT**: append `[CD#3]`, `statement: "A requirement the package left out: a shopper can keep a wish list"`, the same pair, `chosen: "not as the package states"`, `evidence: []`, `altitude: product`, `status: decided`, `consumed_by: none`; no `[BR#n]` names it anywhere.

After TEN-STARS and GIVEN, `lineage.py check … <P>/prd.md` prints two stale links, `prd.md ← decisions.md` with `added ["[CD#1]"]` and `prd.md ← brd-inventory.md` with `added ["[BR#4]"]`, and names `/product-workflows:update-prd <KEY>` (run).

## File Structure

| File (under `plugins/`) | Responsibility here | Task |
|---|---|---|
| `workflows-core/references/document-lineage.md`, `prd-format.md`, `pre-lint.md`, `escalation-rules.md` + part; `scripts/lineage.py` (one case) | what a slice's PRD is built from; who hands rows; what `/update-prd` writes | 1 |
| `product-workflows/commands/create-prd.md`, `docs/commands/create-prd.md` | the inventory in the record, a deferred finding's line (2); the existing-PRD question (5); the open-question line and the causes (13) | 2, 5, 13 |
| `product-workflows/commands/update-prd.md`, `docs/commands/update-prd.md` | the rows (3), the PRD and its review (4), the register's marks (5); our answers in its lists (13) | 3, 4, 5, 13 |
| `references/coverage-ledger-format.md` | what `/update-prd` reads (3); who may write `covered-here` (11); the causes (13) | 3, 11, 13 |
| `product-workflows/agents/prd-reviewer.md`, `docs/reference/agents.md` | the inputs `/update-prd` hands (5); our answers (13) | 5, 13 |
| `commands/idea.md`, `brd-interview.md`, `brd-reconcile.md`, their pages, `docs/getting-started.md`, `docs/workflow.md`, `docs/brd-workflow.md`; `workflows-core/references/next-phase-offer.md` + parts | the line that says what `/update-prd` does not check goes | 5 |
| `references/decision-register-format.md`, `code-defect-log-format.md` | the two pairs, the third cause, the flag on a finding | 7 |
| `commands/brd-reconcile.md`, `docs/commands/brd-reconcile.md` | the flag, what holds the PRD (8); a `confirmed` on what we will not build (9); the causes (13) | 8, 9, 13 |
| `agents/customer-review-reader.md` | `standing` names requirements too | 9 |
| `commands/brd-interview.md`, `docs/commands/brd-interview.md` | the question source (10); the ledger row (11) | 10, 11, 13 |
| `commands/brd-package.md`, `docs/commands/brd-package.md`, `agents/brd-package-reviewer.md` | the question before shipping, our answer in part 6 and the word it asks for, the disputed findings | 12 |
| `commands/create-ard.md`, `specify.md`, `brd-split.md` and its page | the causes; a finding that does not hold | 13 |
| `workflows-core/references/next-phase-offer.md`, `escalation-rules.md` + parts; `docs/brd-workflow.md`, `docs/workflow.md`, `docs/reference/references.md`; `.claude/rules/` | the same statements; the closed list of closed pickers | 5, 14 |

**Order.** Batch 3 is Tasks 1 to 6, batch 4 Tasks 7 to 15. 1 and 2 share no file and may be built side by side; 3, 4 and 5 follow both, in this order, in one worktree. 7 first in batch 4; then 8 → 9 (one file), 10 → 11 (one file) and 12 may run in three worktrees, each after 7, whose words they use; 13 and 14 follow them all. **8 to 12 reach any other branch in one merge**: between them the text is false in two ways: 8 and 10, a flag that nobody puts; 9 and 12, a `standing` read off a prompt line that no package writes.

---

# Batch 3

### Task 1: What a slice's PRD is built from (the contracts in `workflows-core`)

**Files:**
- Modify: `plugins/workflows-core/references/document-lineage.md`, its opening paragraph and §4; `prd-format.md`, the `upstreams:` comment, *`/update-prd` preserves all three*, *The `Traces to:` line*; `pre-lint.md`, *Requirement rows*; `escalation-rules.md`, the `prd.md` bullet of *A finding left open that needs a decision is recorded in the artifact*, and the generated `reference-parts/escalation-rules/review.md`
- Test: `plugins/workflows-core/scripts/lineage.py`, after `test_inventory_rows`

**Interfaces:**
- Produces, for Tasks 2 and 3: a slice's PRD records `brd/brd-inventory.md` beside `decisions.md`.

- [ ] **Step 1: The test.** The kind table needs no change, so the case passes as written; it pins what the design relies on.

  ```python
  def test_prd_behind_its_inventory():
      """A slice given another requirement leaves its PRD behind; a new source name does not (document-lineage §4)."""
      def body(r):
          inv = f"{r.dir}/brd/brd-inventory.md"
          os.makedirs(os.path.join(r.root, r.dir, "brd"))
          r.write(inv, INVENTORY)
          r.commit()
          r.write(r.prd, PRD)
          stamp(r.root, "main", os.path.join(r.root, r.prd), capture(r.root, "main", [inv], []))
          r.commit()
          r.write(inv, INVENTORY.replace("key: PRD-2\n", 'key: PRD-2\nsource: "brd/source/v2.md"\n'))
          r.commit()
          _check("source renamed is no move", check(r.root, "main", [r.prd])["stale"] == [])
          r.write(inv, INVENTORY + "| [BR#3] | The report can be exported. | 3. Export | |\n")
          r.commit()
          res = check(r.root, "main", [r.prd])
          _check("a requirement given later", [(s["upstream"], s["added"]) for s in res["stale"]] == [(inv, ["[BR#3]"])], json.dumps(res))
          _check("its reviser", res["highest"]["reviser"].startswith("/product-workflows:update-prd"), json.dumps(res))
      _with_repo(body)
  ```

  Run it alone, by importing the script and calling it. Then break it once: with `"items": []` on the `inventory` row, *a requirement given later* must fail (both run on 2026-12-24). Run `lineage.py --selftest` once, in the background, at the end.
- [ ] **Step 2: `document-lineage.md`.** "A PRD is built from its idea, or on the BRD route from its slice's decision register;" becomes "A PRD is built from its idea, or on the BRD route from its slice's decision register and requirement inventory;". In §4, after the sentence in brackets that ends "there the PRD is built from the register, which records the grounding itself.)", add: "**A slice's PRD records the inventory itself**, though the register's own chain reaches it too: a requirement that raised no question reaches the PRD through no decision, and once the register is stamped anew only this entry says that the PRD was written before the slice was given that requirement. A PRD stamped before its command recorded the inventory names none, which is no missing record (§3): its next update adds it."
- [ ] **Step 3: `prd-format.md`.** In the comment, "the slice's decision register (and the `prd-seed.md` it read) on the BRD route" becomes "the slice's decision register and requirement inventory (and the `prd-seed.md` it read) on the BRD route". "its Phase 0 opens a slice's `brd-link.md` and ledger only to word a stop's remedy, and its Phase 2 reads the slice's decision register for product decisions alone, never as a source for any of the three" becomes "it opens a slice's `brd-link.md`, ledger, inventory and decision register for the requirements and decisions the PRD has to state, and to word a stop, never as a source for any of the three". "A PRD written before the line existed carries none, and that is no fault." gains ": `/update-prd` adds the lines when it next writes it."
- [ ] **Step 4: `pre-lint.md`.** "(`/create-prd` on the BRD route: each `[BR#n]` its slice builds)" becomes "(`/create-prd` and `/update-prd` on a BRD slice: each `[BR#n]` it builds)".
- [ ] **Step 5: `escalation-rules.md`.** "`/update-prd` writes no decision register on either route, so it records the PRD entry alone;" becomes "`/update-prd` records no decision and no assumption, so it writes the PRD entry alone;". Generate the part.
- [ ] **Step 6: Counts to 0:** "or on the BRD route from its slice's decision register;" 1; "its Phase 2 reads the slice's decision register for product decisions alone" 1; "(`/create-prd` on the BRD route: each `[BR#n]` its slice builds)" 1; "`/update-prd` writes no decision register on either route" 2, one of them generated.
- [ ] **Step 7: Checks** (six `PASS`), then **commit**: `feat(workflows-core): a slice's PRD records the inventory it was built from`.

### Task 2: `/create-prd` records the inventory

**Files:** Modify `plugins/product-workflows/commands/create-prd.md`: Phase 2, *A BRD-route run checks the register here, and captures it in Phase 5*; Phase 4, *A finding left open*; Phase 5, *Then, on the BRD route, record and stamp*; the Final report. Its page, the paragraph "**`prd.md` records its lineage**" and the sentence on a BLOCKER.

**Interfaces:**
- Consumes: Task 1.
- Produces: a new PRD whose `upstreams:` names the inventory, which Task 3's diff reads; the line `- [ ] <subject>: put off at the review, <what is missing> — <id>`, which Task 3 takes for a difference.

- [ ] **Step 1: Phase 2.** At the end of that paragraph: "**The inventory is captured now**, since this run never writes it: execute the same §5 step 1 into a capture file of its own, `--from-ref` the slice's `brd/brd-inventory.md` where `<default-ref>` holds one, or `--from-disk` on a specs tree that is no git repository. A run that takes its rows from the ledger, the inventory missing there, captures none."
- [ ] **Step 2: Phase 5.** "then stamp `prd.md` with that capture as the paragraph above says" becomes "then stamp `prd.md` with that capture and Phase 2's as the paragraph above says", and "A run that read neither captures nothing and stamps the empty record." becomes "A run that read none of the three captures nothing and stamps the empty record."
- [ ] **Step 3: Final report and page.** "and the register and seed the record names" becomes "and the register, inventory and seed the record names". The page: "the slice's decision register, its requirement inventory and the `prd-seed.md` …", and one sentence: a slice given another requirement later makes its PRD read as out of date.
- [ ] **Step 4: A deferred finding is no cut.** In Phase 4's last sentence on *A finding left open*, "whose BLOCKER is deferred or accepted is written there whatever its fix, as `- [ ] <its subject> — <[BR#n] or [CD#n]>, not in this PRD: <the reason given>`, or, on a `--lean` PRD, named in the final report," becomes "whose BLOCKER is accepted or deferred is written there whatever its fix: accepted, as `- [ ] <its subject> — <[BR#n] or [CD#n]>, not in this PRD: <the reason given>`; deferred, which answers nothing, as `- [ ] <its subject>: put off at the review, <what the reviewer found missing> — <[BR#n] or [CD#n]>`, which the next `/product-workflows:update-prd` asks about; or, on a `--lean` PRD, either named in the final report,". The id stands last in the second form: `scripts/proposal-record.py` reads an open question's ids at the end of its line, and before `, not in this PRD` or `, left to` alone. The page: "whose BLOCKER you deferred or accepted is named the same way, as not in this PRD, with the reason you gave" becomes "whose BLOCKER you accepted is named the same way, as not in this PRD, with the reason you gave; one you deferred is named as put off, and the next `/update-prd` asks you once more".
- [ ] **Step 5: Run**, on a copy of the example slice: capture the register `--from-disk` and the inventory `--from-ref` into two files, and stamp with both `--capture` flags. Expected: exit 0, two entries under `upstreams:`, in that order. With no inventory on `main`, `ls-tree --name-only` prints nothing and exits 0, and the record holds one entry. `proposal-record.py`'s `ASKED_RE.fullmatch` on `Archive, kept seven years: put off at the review, the PRD states no time — [BR#2]` gives `[BR#2]` (run on 2026-12-24).
- [ ] **Step 6: Trace:** a run cut off in Phase 3 leaves a `prd.md` with no `upstreams:`, a draft, which the next run starts again from, as today: both files are captured anew, and nothing of the dead run's capture is read. A run whose user defers a `BLOCKER` on `[BR#2]` and accepts one on `[CD#1]`: two lines, one in each form.
- [ ] **Step 7: Counts to 0:** "A run that read neither captures nothing and stamps the empty record." 1; "and the register and seed the record names" 1; "whose BLOCKER is deferred or accepted is written there" 1; "whose BLOCKER you deferred or accepted" 1. **Checks, then two commits**: `feat(create-prd): the PRD's record names the slice's inventory` and `fix(create-prd): a requirement whose check was put off is not written as one left out`.

### Task 3: `/update-prd` reads the slice's requirements and the whole register

**Files:** Modify `plugins/product-workflows/commands/update-prd.md`: the frontmatter `description`; the opening; *Ending early* (one answer); Phase 0 step 4's last paragraph but one, step 5b, a new step 5c; Phase 1; Phase 2; Phase 6, one reason. `references/coverage-ledger-format.md` §5, one sentence. The page follows in Task 4.

**Interfaces:**
- Consumes: `/create-prd` Phase 2's bullet *The requirement rows this slice builds*, its file and its command that compares ids; its paragraph *Which decision bears on which row is yours to read*.
- Produces, for Task 4: the three sets of step 5c, **built**, **not allocated** and **not built**; the directory that holds the rows' file and the register as read; `<why>`, where no row could be checked; the list of **differences**; the list of **cuts that stand**.

- [ ] **Step 1: The opening.** After the usage line: "**On a BRD slice some steps are `/create-prd`'s.** Where a step names a passage of that command, read it in `${CLAUDE_PLUGIN_ROOT}/commands/create-prd.md`, found by the words the step quotes, and follow it for this run's folder. It is not restated here, so the two commands cannot drift." In the `description`, "gated by the Opus prd-reviewer" becomes "gated by the Opus prd-reviewer, which on a BRD slice also checks it against the slice's requirements and the customer's decisions".
- [ ] **Step 2: Step 5b.** After the sentence that opens "**On a folder carrying `brd-link.md`, always capture the slice's `decisions.md`**": "**Capture its `brd/brd-inventory.md` there too**, where `<default-ref>` holds one, whatever the base records, so that a slice given another requirement later makes this PRD read as out of date." And "and Phase 2 reads it whole as a secondary input where the base's record does not name it." becomes "and Phase 2 reads it whole (*On a BRD slice, read each built requirement and the whole register*)."
- [ ] **Step 3: Step 5c**, after step 5b:

  > 5c. **Which requirements this slice builds — only on a folder carrying `brd-link.md`.** Read its `claims:` and the slice's `coverage-ledger.md` as `<default-ref>` holds each, or where they stand on a specs tree that is no git repository, and sort the rows `claims:` names by what the ledger reads: **built**, `covered-here`; **not allocated**, `unallocated`; **not built**, any other value, kept with it. A ledger row `claims:` does not name is none of the three; a claimed id the ledger holds no row for counts as not allocated, and is reported so. This command refuses nothing for what they read. Where either file is not on `<default-ref>`, or cannot be read, nothing says which requirements the slice builds: carry `<why>` — `<path> is not on the default branch`, or `<path> could not be read` — to the Phase 1 confirmation, the final report and the pull request, and check no row in this run.

  In step 4, "**This table and the Final report's *Grounding consumption* are the two places `/update-prd` opens a coverage ledger.**" becomes "**Beyond this table, step 5c and Phase 2's check of the ids read the slice's ledger as `<default-ref>` holds it, and the Final report's *Grounding consumption* reads the working copy.**", and "No phase between them reads one." goes. In Phase 6, "since this command reads no slice's ledger for it" becomes "since it applies none of the slice's ledger tests"; Task 5 takes the same reason off the lane and the page.

  `coverage-ledger-format.md` §5, after "to name the remedy of its own Phase 0 stop for a folder holding no PRD (`commands/epics.md` Phase 0 step 1b, `commands/update-prd.md` Phase 0 step 4).": "`/update-prd` also reads a slice's claimed rows against its ledger (its Phase 0 step 5c), and asks before it goes on where one is `unallocated`."
- [ ] **Step 4: Phase 1.** Step 1's list gains "on a BRD slice, how many requirements it builds, and by id those not allocated and those not built, or `<why>`;". Before step 2's *Proceed* array:

  > **Where a claimed row is not allocated, ask about that first**, the question's own text naming each by its id and its words: `choices: ["Stop — allocate them first with /product-workflows:brd-split <ADDRESS> (Recommended)", "Go on — the PRD names each as not allocated yet"]`. *Stop* ends the run with nothing written, and says that that run in turn asks for `/product-workflows:prd-ground <ADDRESS>` where a finding carries no verdict yet. On *Go on* each is written `- [ ] <its subject>: not allocated yet — [BR#n]`, and the final report names this command as the one to run again once it is allocated: no other command will say so, since the PRD's record names the inventory this run read.

  *Ending early*: "Phase 1's *Cancel*" becomes "Phase 1's *Stop* and *Cancel*".
- [ ] **Step 5: Phase 2, what governs.** At the end of its first paragraph: "On a BRD slice the requirement rows and the register are no secondary artifacts: the PRD is built from them (below)." In *Read what moved above the base*, "read `<default-ref>`'s copy whole as a secondary input — of the register, its `decided` `product` records — and the base PRD still wins where they disagree." becomes "read `<default-ref>`'s copy whole: of the register, its `decided` `product` records, which win over the base where they disagree, as the base wins over the idea."
- [ ] **Step 6: Phase 2, the rows.** After *Read what moved above the base*:

  > **On a BRD slice, read each built requirement and the whole register.** Where step 5c found the rows, read each built one as `/create-prd` Phase 2 does under *The requirement rows this slice builds*, beside its passage, into a file made the same way, in a directory of its own, `command mktemp -d -t update-prd-rows-XXXXXX`, and compare its ids with the ledger's by the command that bullet gives. Into the same directory write the register as `<default-ref>` holds it: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" show '<default-ref>:./<path>' 2>/dev/null > '<the directory>/decisions.md'`, its exit code read as *Git reads* says; on a specs tree that is no git repository the slice's own file is read and handed over. Read it through `${CLAUDE_PLUGIN_ROOT}/references/decision-register-format.md` §8, a torn write as absent, and take every `decided` `product` record against the rows, as that phase says under *Which decision bears on which row is yours to read*. The register's diff (above) says what is new; this read says what holds. Remove the directory once the last review has returned, or the run stops.
  >
  > **Then compare the base with them.** Each of these is a difference, and goes into the gap list:
  > - a built row, or a thing it asks for as the decisions amend it, that no live story delivers and no line under `## Assumptions & open questions` names;
  > - a customer's word, or another `decided` `product` record that says what the product does, that the PRD neither states nor names;
  > - a live story whose `Traces to:` line names a row that is not built, or a decision that no longer reads `decided`, or, on a PRD without such lines, one that states what such a row asks for: with what the ledger or the register reads for it;
  > - a line that reads `: not allocated yet`, or names a row as not built, where the ledger reads otherwise now;
  > - a line that reads `: put off at the review`: nobody has answered it.
  >
  > **A cut a person made stands, and is not asked about again.** A line that reads `, not in this PRD: <reason>` was written on somebody's answer, so its row or decision is no difference, and the line is no open question, while nothing on it has moved since the base was written: the inventory's diff does not show its row, and the register's diff shows no `product` record that bears on it. Where one does, it is a difference, and is asked about again as Phase 3 says. Where the base's record names one of the two files not at all, or no diff of it could be made, that diff says nothing, and the cut stands; the final report names each cut that stands so, as one the run could not check.
- [ ] **Step 7: Run**, on the example slice after TEN-STARS and GIVEN. The bullet's command prints `[BR#1]`, `[BR#2]`, `[BR#5]`. The register written into the directory is byte for byte `git show`'s. `grep -nE '^- \[ \] .* — \[(BR|CD)#[0-9]+\].*, not in this PRD: '` over the PRD prints its one cut. (The first and the last were run on 2026-12-24.)
- [ ] **Step 8: Trace**, what the run holds at the end of Phase 2:

  | State | Must be held |
  |---|---|
  | the slice as made | three built, `[BR#3]` not built; "kept for seven years" of `[BR#2]` a difference, its encryption a cut that stands |
  | TEN-STARS | `[CD#1]` on `[BR#5]`, a difference: `[US#3]` states five stars |
  | GIVEN | the question first; on *Stop* nothing written; on *Go on* `[BR#4]` a line to write |
  | `[CD#7]`, "encrypt the archive yourselves", on `[BR#2]` | the cut is a difference again, with that word |
  | a PRD of 3.110.0, no `Traces to:` line, its record naming the register alone | every row compared; no cut on file; the inventory captured |
  | a PRD of 3.111.0, its record naming no inventory, one cut | the cut stands, named as one the run could not check |
  | `[BR#1]` re-cut to a sibling: withdrawn from `claims:`, its row `covered-by` | `[US#1]` a difference, since no row it traces is built |
  | the ledger is only on a `brd/` branch | `<why>`; no row read; the run goes on |
  | a PRD of a clone made with `--depth 1`, one cut | the recorded blob is not in the clone: both files read whole, the cut stands, and the report says that it could not be checked |
  | LEFT-OUT, alone | `[CD#3]` a difference by the second line: no row bears it, and the PRD neither states nor names it |
  | LEFT-OUT, TEN-STARS and `[BR#1]` dropped by `[CD#4]`, one review | three differences, each found by its own line; nothing else |
  | a correction taken back before any update: `[CD#1]` superseded by `[CD#5]`, "five after all" | no difference: `[US#3]` states five stars, and the superseded record is read for context |
  | taken back after an update took it in | `[US#4]`, which traces `[CD#1]`, a difference by the third line, with `[CD#5]` |
  | a claimed `[BR#8]` with no ledger row | not allocated, and reported; the question first |
  | a line `Archive, kept seven years: put off at the review, … — [BR#2]` | a difference, once in each update until somebody answers it |
  | the session dies in Phase 2 | nothing written; its directory stays in the system's temporary folder; the next run reads everything anew |
  | an idea-route PRD | step 5c, the new question and the new reads do not run |
- [ ] **Step 9: Counts to 0:** "are the two places `/update-prd` opens a coverage ledger" 1; "No phase between them reads one." 1; "and the base PRD still wins where they disagree" 1; "and Phase 2 reads it whole as a secondary input where the base's record does not name it" 1. **Checks**, `check-docs.sh --root .` among them, **then commit**: `feat(update-prd): on a BRD slice the run reads the requirements it builds and the whole register`.

### Task 4: The updated PRD states every requirement, and its review says so

**Files:** Modify `plugins/product-workflows/commands/update-prd.md` Phases 3, 3.6, 4 and 5 (`body_facts`) and the Final report; `docs/commands/update-prd.md` (*What it needs*, *What it produces*, *Gates*, *Example*).

**Interfaces:**
- Consumes: Task 3's sets, directory, differences and cuts; `/create-prd` Phase 3's paragraph that opens "On the BRD route the PRD states every row", with its question and its line; Phase 4's four dispatch lines and its last sentence on *A finding left open*.
- Produces, for Task 5: the live stories' `Traces to:` lines, from which the marks are taken.

- [ ] **Step 1: Phase 3, the interview.** In *What should change comes first*, after "What it states is the user's decision, to sharpen and never to ask again.": "On a BRD slice Phase 2's differences come next." "Where none was typed, no transcript or notes path was given, and Phase 2 found no upstream moved and read none whole" gains ", and, on a BRD slice, found no difference", and the list of questions the PRD still holds open is given "less each cut that stands".
- [ ] **Step 2: Phase 3, what the PRD holds.** A new paragraph after that one:

  > **On a BRD slice the PRD states every built row, each thing it asks for, as the decided product decisions amend it**, by the paragraph of `/create-prd` Phase 3 that opens *On the BRD route the PRD states every row*, its question on a row or a customer's word the user cuts and the line it writes for one included; on a cut that is asked about again, the question gives the reason written then and what has moved. What a row or a decision settles is not asked about: the grill settles the wording, and the gate shows it. **Each live story carries its `Traces to:` line** (`workflows-core:prd-format` § Spine). A PRD that has none gains them all in this run, asked about nowhere, since the line is no part of a requirement's text. A line never names a decision that was superseded: it names the one that replaced it, where the story takes content from that.
  >
  > **A lean PRD has no section to name what is left out.** Where this run has something to name there, ask once, the question's own text naming each: `choices: ["Add the section, so that no later update asks about these again (Recommended)", "Keep the PRD lean — the final report names them, and the next update asks again"]`.
- [ ] **Step 3: Whether an id stays.** In *Then the ids, by what the two texts decide*: "or it follows a settled `[VD#n]` or `[CD#n]` of the register" becomes "or it follows a settled `[VD#n]` or `[CD#n]` of the register, or a row this slice builds"; "one withdrawn by reach among them" gains ", and one whose row this slice builds no longer, where no `[CD#n]` drops it"; "never one that follows a settled `[VD#n]` or `[CD#n]`" gains "or a built row". So a story the customer dropped goes without a question, and one the ledger alone gave away is asked about by the array that stands there; kept, it is asked about again at the next update, since the ledger still says that nobody builds it here.
- [ ] **Step 4: The provenance paragraph.** "and this command reads none of their sources — its only reads of a slice's `brd-link.md` and `coverage-ledger.md` word Phase 0's stops (step 4's table, which step 3a also applies to the folder above an Epic) and carry nothing into the PRD, and its read of the slice's `decisions.md` (Phase 2) carries product decisions and no provenance" becomes "and this command takes none of the three from what it reads there: a slice's `brd-link.md`, ledger, inventory and register word Phase 0's stops and carry requirements and decisions into the PRD, and no provenance".
- [ ] **Step 5: Phase 3.6.** After the PRD block: "On a BRD slice hand that block the id of every row in Phase 2's file and, on a lean PRD, the ids the final report will name (its *Requirement rows* check)."
- [ ] **Step 6: Phase 4.** The dispatch gains four lines after `Profile`, and the paragraph after it one sentence:

  ```
    > Rows: [on a BRD slice, absolute path to the rows' file Phase 2 wrote; omit where it read none]
    > Register: [beside Rows, absolute path to the register as Phase 2 read it, where the slice has one, then the ids of the records it read as torn, which count as absent; omit otherwise]
    > Rows the report will name: [beside Rows, on a lean PRD, as /create-prd Phase 4 fills it; omit otherwise]
    > Rows the user left out: [beside Rows, each cut that stands and each this run asked about: its id, what of its row or decision, and the reason; omit otherwise]"
  ```

  "On a BRD slice a requirement row, or a customer's own word, whose BLOCKER is deferred or accepted is written as `/create-prd` Phase 4 writes one under *A finding left open*." And "this command writes no decision register on either route, so it mints no `[AS#n]`" becomes "this command records no decision and no assumption, so it mints no `[AS#n]`".
- [ ] **Step 7: `body_facts` and the Final report.** `body_facts` gains, on a BRD slice, "how many of the requirements it builds a live story delivers, each of the others with where it is named and as what, each cut with its reason, or, where Phase 0 step 5c gave a `<why>`, the line below;". In the Final report "and beside it, on a folder that carries `brd-link.md`, the line `Not checked: …`" becomes: "and, on a BRD slice, each requirement it builds, or part of one, that no live story delivers, by id, with where it is named instead and as what, or an explicit "none"; each cut that stood; each story changed because its row is built here no longer; each row checked against its first sentence only, and each whose passage has changed since, with the run `/create-prd` Phase 2 names; and, only where Phase 0 step 5c gave a `<why>`, `Not checked: the PRD against this slice's requirement rows — <why>.`"
- [ ] **Step 8: The page.** *What it needs* gains the inventory, the ledger and `brd-link.md`, with the question on a requirement nobody has allocated. *What it produces*: the reads that carry requirements and decisions, and the inventory in the record. In *Gates*, the paragraph "**On a BRD slice, `/update-prd` checks neither …**" is replaced by: "**On a BRD slice the PRD is checked against the slice's requirements and the customer's decisions**, as [`/create-prd`](create-prd.md) checks a new one: one the PRD neither delivers nor names blocks it. The first update of a PRD written before 3.111.0 adds the `Traces to:` lines and may find several. Something you chose to leave out is not asked about again until the customer or their document says something new about it. A finding of the review you put off is asked about once more at the next update; one that a release before this put off reads as something you left out, and is not." And the sentence on a story you keep though its requirement is built here no longer: it is asked about at each update.
- [ ] **Step 9: Trace** on the example slice, and on a lean copy of it (its last section removed):

  | State | Must happen |
  |---|---|
  | TEN-STARS, `/update-prd ACME-80-01` | `[US#3]` superseded by `[US#4]`, ten stars, with no question of meaning, tracing `[BR#5]; [CD#1]`; "seven years" stated under `[US#2]`'s criteria; the cut in the dispatch, no `BLOCKER` |
  | the same, `[CD#1]` passed over in the draft | the reviewer: `BLOCKER`, naming `[CD#1]` |
  | `/update-prd ACME-80-01 "guests are called visitors"`, nothing moved, nothing else missing | the wording question alone; every row checked; no other question |
  | the same again | the cut is asked about nowhere; the PRD goes to the reviewer with it |
  | then `[CD#7]`, "encrypt the archive yourselves" | one question, giving the reason written then and `[CD#7]`; kept in, the line goes and `[US#2]` gains a criterion |
  | the slice's PRD as 3.110.0 wrote it, no `Traces to:` line, no cut, and the same small change | the lines added, asked about nowhere; "seven years" and the encryption are differences, put as the grill puts any gap; nothing else asked |
  | `[BR#1]` dropped by `[CD#4]`, its row `rejected: ACME-80-01/[CD#4]` | `[US#1]` `Withdrawn`, no question; the gate shows it |
  | `[BR#1]` re-cut to a sibling | "It no longer applies — withdraw it (Recommended)", its text naming the ledger's value |
  | GIVEN, *Go on* | `- [ ] Export of a month's orders: not allocated yet — [BR#4]`; pre-lint and the reviewer are handed no `[BR#4]`; the report names the next run |
  | the lean copy, encryption still wanted out | one question on the section; with it added, the next run asks nothing |
  | the ledger on a `brd/` branch only | no `Rows` handed; the `Not checked:` line in the report and in the pull request |
  | an accepted `BLOCKER` on `[BR#2]` | the line `…, not in this PRD: <the reason>`, and the next run leaves it alone |
  | a deferred one | the line `…: put off at the review, … — [BR#2]`; the next run asks about it once, and *Leave it out* then writes a cut |
  | LEFT-OUT, TEN-STARS and `[CD#4]` in one update | a new `[US#n]`, `Traces to: [CD#3]`; `[US#3]` superseded; `[US#1]` withdrawn; one gate shows all three; no question of meaning |
  | a correction taken back, then made again: `[CD#1]` ten, `[CD#5]` five, `[CD#6]` ten, an update after each | `[US#3]` → `[US#4]` → `[US#5]` → `[US#6]`, each superseded by the next, no id used twice; each `Traces to:` line names the decision that then holds; nothing asked |
  | a story kept by *Keep it*, `[BR#1]` built by a sibling; the next update | the same question once more, naming the ledger's value |
  | the session dies while `prd.md` is half written | the next run takes the folder's file as its base, archives it beside the first archive, and finds what is missing by comparing every row; its lineage record still names the old copies, so what had moved is a signal again, and a cut answered in the dead session is asked about once more |
  | an idea-route PRD | no new question, line, check or dispatch line |
- [ ] **Step 10: Counts.** To 0: "its only reads of a slice's `brd-link.md` and `coverage-ledger.md` word Phase 0's stops" 2; "this command writes no decision register on either route" 1; "Not checked: the PRD against this slice's requirement rows and the customer's decisions." 2. **Checks**, `check-docs.sh --root .` among them, **then commit**: `feat(update-prd): an updated PRD states every requirement the slice builds, or names it as not there`.

### Task 5: The decisions used are marked, and the stopgap goes (P7-10)

**Files:**
- Modify: `update-prd.md` Phase 5 steps 3 and 4 and *Grounding consumption*; its page (*What it produces*)
- Modify: `commands/brd-reconcile.md`, its page and `references/decision-register-format.md`, who stamps the register; `commands/create-prd.md`, Phase 1's BRD-route bullet; `commands/idea.md`, the row *a BRD-route slice already holding a `prd.md`*; `commands/brd-reconcile.md` Phase 14 and `commands/brd-interview.md` Phase 11, the line after "PRD is already authored"; `agents/prd-reviewer.md` (Input contract); `docs/reference/agents.md`; seven pages; `plugins/workflows-core/references/next-phase-offer.md` and the generated `brd.md` and `pm.md`; `.claude/rules/product-workflows.md`, the map lines of `/create-prd` and `/update-prd`

**Interfaces:**
- Consumes: Task 4's `Traces to:` lines.
- Produces: `decisions.md` in this command's `deliverable_paths`.

- [ ] **Step 1: The marks.** At the end of Phase 5 step 3:

  > **On a BRD slice, the register too.** Add `PRD` to the `consumed_by` of each `decided` `product` record of the slice's `decisions.md` that the refreshed PRD takes content from, by the live stories' `Traces to:` lines and what stands under the sections with no ids, as `/create-prd` Phase 5 does, whichever run took it in: one marked already stays as it is, and one read for context stays unmarked. This run read the register as `<default-ref>` holds it, so a record is marked only where the folder's copy holds it with the same bytes, its `consumed_by` aside: compare with `<default-ref>`'s copy, read again as Phase 2 read it. And none is marked where `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" changes -- "./<path>" 2>/dev/null` prints a line for the file: what is uncommitted there is another run's or a person's, and this handoff would carry it. **Save an earlier run's own marks**: where `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" diff -U0 HEAD -- "./<path>" 2>/dev/null` shows no changed line but `consumed_by` values that gained `PRD`, a run stopped before its handoff: take them as made, mark what is left, and stage the file. The final report names each record left unmarked, with why; the next run of this command marks it. Nothing else on a record moves, and this run writes none.

  Step 4's `deliverable_paths` gain "and, where step 3 marked a record in it or found such marks, the slice's `decisions.md`", and `body_facts` "how many decisions were marked `consumed_by: PRD`". *Grounding consumption* gains: "**On a BRD slice**, add every `decided` `product` record still `consumed_by: none`, by id, with why where step 3 could not mark it, or an explicit "none"." In the `description`, "marks each grounding finding it used consumed_by: PRD" becomes "marks each finding and each register decision it used consumed_by: PRD".

  **Three texts say who stamps the register**, and each gains this command: `commands/brd-reconcile.md`, "the stamp `/product-workflows:create-prd`, `/product-workflows:create-ard` and `/product-workflows:specify` each write on a record they drew on" → "the stamp `/product-workflows:create-prd`, `/product-workflows:update-prd`, `/product-workflows:create-ard` and `/product-workflows:specify` each write …"; `docs/commands/brd-reconcile.md`, "its `consumed_by` through the stamp `/create-prd`, `/create-ard` or `/specify`" → the same; `references/decision-register-format.md`, opening, "read the register filtered on their own value and stamp `consumed_by` on what they drew on" gains ", `commands/update-prd.md` reads its `product` records and stamps them too".
- [ ] **Step 2: The stopgap goes.** Each place, and what is left of it:

  | Place | Change |
  |---|---|
  | `brd-reconcile.md`, `brd-interview.md` | "then, on a line of its own, `/product-workflows:update-prd checks no requirement row … which checks both.`," goes; "and present" follows the first line |
  | `idea.md` | the row keeps "Its PRD is already authored: revise it with '/product-workflows:update-prd <KEY>'." alone |
  | `create-prd.md` | from "Its reviewer is handed no requirement row and no register yet" to "whose review checks both." becomes "Its review checks the result against the requirement rows and the customer's decisions, as this command's does." The array stands |
  | `next-phase-offer.md` | "in prose, with the line its own text gives on what that run does not check yet:" becomes "in prose:"; "since `/product-workflows:update-prd` reads no slice's ledger for it" becomes "since `/product-workflows:update-prd` applies none of the slice's ledger tests"; generate |
  | `docs/commands/update-prd.md` | "since `/update-prd` reads no slice's ledger for it" becomes "since `/update-prd` applies none of the slice's ledger tests" |
  | the nine sentences of eight pages (`brd-workflow`, `getting-started`, `workflow`, and under `commands/` `brd-interview`, `brd-reconcile` twice, `create-prd`, `idea`; `update-prd`'s went with Task 4) | each sentence, or the clause of one, that holds "neither the slice's requirement rows nor the customer's decisions" goes, with the advice to read the PRD by hand |
- [ ] **Step 3: The reviewer.** `Register` in its Input contract: "absolute path to the slice's `decisions.md`, or to a copy of it as the default branch holds it". `agents.md`: "for `/create-prd` on a BRD slice, that every requirement row is delivered or named" becomes "on a BRD slice, that every requirement row is delivered or named".
- [ ] **Step 4: The map lines.** `/create-prd`'s lineage clause names the inventory. `/update-prd`: "[BRD slice: the covered-here rows, each beside its passage, and the whole register, compared with the PRD] …", "prd-reviewer@Opus, handed the rows and the register on a BRD slice", "[BRD slice: `consumed_by: PRD` on the decisions used]".
- [ ] **Step 5: Run**, on the example slice. After TEN-STARS committed, write `consumed_by: [PRD]` on `[CD#1]` and commit: `lineage.py check` on the PRD stamped from the unmarked copy prints no stale link to the register (run on 2026-12-24: a mark is no move). `changes` prints one line for a register with an uncommitted record and nothing once it is committed (run). A mark alone, uncommitted: `changes` prints its line, and `diff -U0 HEAD`, its headers left out, prints `-consumed_by: none` and `+consumed_by: [PRD]` and nothing else (run).
- [ ] **Step 6: Trace:**

  | State | Must happen |
  |---|---|
  | TEN-STARS taken in | `[CD#1]` marked; the register in the pull request; `[VD#2]`, architecture, untouched |
  | an update that takes in nothing new, `[CD#1]` unmarked by an update of 3.112.2 | marked now |
  | `/brd-interview` has re-decided `[VD#1]` on this branch, not merged | `[VD#1]` not marked, named; the PRD holds the merged one |
  | an uncommitted `[CD#9]` in the folder's register | nothing marked; `decisions.md` not in the handoff |
  | an update cancelled at the handoff, or a session that dies there, then run again | `diff -U0` shows `consumed_by` lines alone: taken as made; the register in the second pull request, though nothing else is marked |
  | the same, and a person has edited a `statement` since | nothing marked, nothing staged; the report names the records and that edit |
  | LEFT-OUT taken in | `[CD#3]` marked, by its story's `Traces to: [CD#3]` line |
  | `/brd-reconcile` after both, the slice's PRD on the default branch | one line, "PRD is already authored: revise it with …", and nothing on what is not checked |
- [ ] **Step 7: Counts to 0:** "checks no requirement row and no decision of the customer's against the PRD yet" 3; "neither the slice's requirement rows nor the customer's decisions" 9 (8 after Task 4); "Its reviewer is handed no requirement row and no register yet" 1; "with the line its own text gives on what that run does not check yet" 2, one generated; "for `/create-prd` on a BRD slice, that every requirement row" 1; "`/product-workflows:update-prd` reads no slice's ledger for it" 2, one generated. **Checks**, `check-docs.sh --root .` and `k_gate_nonstop_print` among them, **then two commits**: `feat(update-prd): the decisions a refreshed PRD uses are marked in the register (P7-10)` and `fix(product-workflows): /update-prd checks a slice's PRD, so no text says that it does not`.

### Batch 3 gate (the controller)

- [ ] Merge `origin/main`. Read each merged neighbour of an edit again.
- [ ] Run `.github/workflows/validate-catalog.yml`'s `run:` steps as one `&&` chain. It exits 0.
- [ ] A reviewer reads `update-prd.md` whole, not the diff, and walks it on the example slice after TEN-STARS and GIVEN, from Phase 0 to the report, against the shipped text alone.

### Task 6: The release files of batch 3

**Files:** both `CHANGELOG.md`, both `plugin.json`, `.claude-plugin/marketplace.json`, `.claude/rules/plugin-updates-coupling.md`, `docs/superpowers/to-fix.md`, `docs/superpowers/to-test-on-real-project.md`, `docs/superpowers/verification/`.

- [ ] **Step 1: Versions.** A minor of `product-workflows`, a patch of `workflows-core`; the numbers are the controller's.
- [ ] **Step 2: Changelog**, in a user's words, the finding ids in brackets, what asks something new of them first:
  - **`/update-prd` checks a slice's PRD against its requirements and the customer's decisions**, and blocks one that passes over any. The first update of an older PRD adds the `Traces to:` lines and may find several (design A, batch 3; P7-10).
  - It asks before it goes on where the slice holds a requirement nobody has allocated yet.
  - What you chose to leave out of a PRD is not asked about again until the customer or their document says something new about it. A finding of the review you put off is asked about once more at the next update.
  - A slice given another requirement makes its PRD read as out of date, for every PRD written or updated from this release on.
  - `/update-prd` marks in the decision register which decisions the PRD uses, so the list of unused ones is right after an update.
- [ ] **Step 3: The coupling bullet.** Nothing stops where one side lags. Beside an older `workflows-core`, whose `lineage.py` is the same, the lineage reference does not name the inventory. On a second machine with an older `product-workflows`, `/update-prd` keeps the inventory in the record, since it captures every path its base names, and checks nothing against it.
- [ ] **Step 4: `to-fix.md`.** BRD-CARRY-LATER loses its batch 3.
- [ ] **Step 5: Live tests**, in that file's form. UPDATE-ROWS: a second review corrects one requirement and drops one; `/update-prd <SLICE>`: expect the first restated under a new id, the second withdrawn without a question, both decisions marked. Remove a story by hand before the review: expect a block. UPDATE-OLD: a PRD written before 3.111.0 and one small typed change: expect the lines added, and look at how many questions it takes. UPDATE-CUT: cut a requirement, update twice: expect no question; let the customer correct it: expect one, with your earlier reason. UPDATE-DEFER: put off a blocker of `/create-prd`'s review: expect the PRD to say *put off at the review*, and the next update to ask about it once. UPDATE-GIVEN: give the slice another requirement by a re-cut: expect the next `/create-ard` to name the PRD as behind, and `/update-prd` to ask before it goes on. In WANTED-AFTER-ALL, the last sentence, on the line `/update-prd` needs, goes.
- [ ] **Step 6: Gates as the batch's, then commit**: `release: product-workflows <v>, workflows-core <v>`. The verification record is written last.

---

# Batch 4

### Task 7: What the register and the flag say

**Files:** Modify `plugins/product-workflows/references/decision-register-format.md`: its opening; §1 (rows `statement`, `options_considered`, `evidence`, `altitude`, `consumed_by`); §4; §7's last sentence but one on §4. `references/code-defect-log-format.md` §7.

**Interfaces:**
- Produces, for Tasks 8 to 14, in these words:
  - the closed pairs `["the finding stands", "the customer is right"]` and `["build it", "still not built"]`;
  - the round record's line `- **Answers the customer:** [CG#4] — <record> › <review file>`, or `- **Answers the customer:** [BR#6] — [CD#8]`;
  - the hit line `- **Hit:** <path of the grounding file> › [CG#4] — the customer: "<row>" — needs-a-human`;
  - `evidence: []` on every record of either pair.

- [ ] **Step 1: §1.**
  - `options_considered` gains: "**Two kinds of `[VD#n]` record a fixed pair too**, each our answer to something the customer said (`commands/brd-interview.md`, *What the customer left for us to answer*): `["the finding stands", "the customer is right"]` on a finding their review disputes, and `["build it", "still not built"]` on a requirement they ask for and this slice's ledger does not build. Neither pair is ever widened: no option an operator names joins it".
  - `statement`: "; one that answers the customer names the finding or the requirement by its id and says what holds: `Finding [CG#n] stands as written`, `Finding [CG#n] does not hold; <what holds instead>`, `Requirement [BR#n] is built in this slice after all` or `Requirement [BR#n] is still not built`". The angle-bracketed part is ours and takes no colon.
  - `evidence`: "; one that answers the customer writes `[]`: it is about a finding or a requirement, which its `statement` names, and rests on the reason alone". `altitude`: "; one on a disputed finding takes the finding's own, and one on a requirement is `product`".
  - `consumed_by`: "; a record whose `chosen` is `the finding stands` or `still not built` decides nothing to build, so nothing is drawn from it and no list of what is unconsumed names it; the PRD that builds the row draws on one that reads `build it`".
- [ ] **Step 2: §4, the third cause.** "**Only two things may reopen a decision:**" becomes "**Only three things may reopen a decision:**", with, after the second:

  > 3. **A customer's challenge of a finding, once the delivery team takes it**: a `[VD#n]` whose `chosen` is `the customer is right` reopens each other `decided` record whose `evidence` names that finding or one that replaced it, save one a question of the same round puts again. The challenge by itself reopens nothing.

  "settled until one of those two arrives" becomes "settled until one of those arrives"; "by one of the two causes above, or by this rule" becomes "by one of the causes above, or by this rule"; "Bounding reopening to two external causes" becomes "Bounding reopening to these causes"; "and neither cause above has arrived — no new grounding finding, and no incoming customer decision" becomes "and none of the causes above has arrived — no new grounding finding, no customer decision and no challenge taken". After the paragraph *The cause is written in the record's `argumentation`*: "One reopened by the third cause names the finding, the `[VD#n]` and the review's date in words, never the review's file, which no package holds under that name."

  Who supersedes what: "one the will-change rule held, or a reopened one a propagation sweep's reversion returned to `open` or `decided` while its question waited (*A decision the re-grounding moved*);" becomes "one the will-change rule held, a reopened one a propagation sweep's reversion returned to `open` or `decided` while its question waited (*A decision the re-grounding moved*), or our earlier answer to the customer (*What the customer left for us to answer*);". In §7, "is precisely one of the two causes that rule admits" becomes "is one of the causes that rule admits".
- [ ] **Step 3: The opening.** "and — on §4's first cause — reopens a `decided` `[VD#n]` or `[CD#n]` a `--rebaseline` pass moved the ground under," becomes "and reopens a `decided` `[VD#n]` or `[CD#n]` a `--rebaseline` pass moved the ground under (§4's first cause), or that rests on a finding the team says does not hold (its third),".
- [ ] **Step 4: The flag, `code-defect-log-format.md` §7**, at its end:

  > **A finding is flagged too, by the customer's review alone.** Where a review disputes a `[CG#n]` or `[DG#n]` of the slice it answers for, that slice's own reconciliation record holds one hit line for it, `<path>` the grounding file's, `<entry>` the finding's id, and `<what was found>` the customer's words. A sweep's hit in a grounding file names `none`, so no such line, whichever release wrote it, flags anything. The flag is **answered** once a counted round record of the slice holds a question whose `- **Answers the customer:**` line names the finding, that record and its review file, and whose last state is *decided*; or where a pass over that review names the finding on an `- **Upheld:**` line, which releases before this flag wrote. It stands on a finding superseded since as on any other: it is put beside the one that replaced it.
- [ ] **Step 5: Run.** The hit line with ` — needs-a-human` and a `|` inside the customer's row, split at the first ` › `, the next ` — ` and the last ` — `: path, `[CG#2]`, `the customer: …`, `needs-a-human` (run on 2026-12-24). `lineage.compare("decisions", …)` over a register that gains a `[VD#n]` on a finding of altitude `architecture` and one on a requirement: the first is reported at `architecture` alone, the second at `product` alone (run). `bundle-scan.py tokens` over a register holding the four statements, `evidence: []` and a `Reopened` paragraph of the third cause: `"groups":[]` (run for one statement and the paragraph).
- [ ] **Step 6: Trace**, reading the format alone:

  | State | Must follow |
  |---|---|
  | `[VD#3]` `the customer is right` on `[CG#2]`; `[VD#2]` rests on it | `[VD#2]` reopened; `[VD#3]` untouched, since its `evidence` is `[]` |
  | our earlier `[VD#3]`, `the finding stands`, and the new answer `[VD#4]`, `the customer is right` | `[VD#3]` superseded by `[VD#4]`, and reopened by nothing |
  | a disputed finding that carries `horizon: will-change`, *The finding stands* | `decided`: §6 never fires on `evidence: []` |
  | `[CG#2]` superseded by a later grounding run, `[VD#3]` `the finding stands` | `[VD#3]` stays: it names no finding in `evidence`; the records that rest on `[CG#2]` are put again on their own account |
- [ ] **Step 7: Counts to 0:** "Only two things may reopen a decision" 1; "until one of those two arrives" 1; "by one of the two causes above, or by this rule" 1; "Bounding reopening to two external causes" 1; "neither cause above has arrived" 1; "is precisely one of the two causes that rule admits" 1; "on §4's first cause — reopens" 1. **Checks, then commit**: `feat(brd-route): our answer to a disputed finding, or to a requirement they still want, is a decision with a closed pair`.

### Task 8: `/brd-reconcile` flags a disputed finding, and says who settles what is left

**Files:** Modify `plugins/product-workflows/commands/brd-reconcile.md`: Phase 4, *A row on a `[BR#n]`, a `[VD#n]` or a missing requirement chooses one of a fixed pair*, one clause; Phase 6, *A correction that would change a `[CG#n]` or a `[DG#n]` is not applied here*, *A challenge a grounding pass upheld is answered by the operator's word*, the row on `coverage-ledger.md` and *A refusal here is not a refusal of the customer's point*; Phase 8, two paragraphs on a row the delivery side rejected; Phase 9, *`covered-here` and `covered-by` are not*; Phase 12, *The sweeps* and *What still needs a human*; Phase 14, the triggers, *What a later run sees of these*, the re-entries, *A requirement they want and the ledger does not build*, *Say plainly what remains*; the Final report's clause on a challenge answered as upheld. Its page: *What it produces*, *It writes no finding*, *What it offers next*.

**Interfaces:**
- Consumes: Task 7's hit line.
- Produces: the flag Task 10 reads. The hold reads *no counted round record answers it*, for a finding by §7's test and for a requirement by its `- **Answers the customer:**` line.
- Reads `We will still not build it:`, which Task 12 writes into part 6 of the package's prompt.

- [ ] **Step 1: Phase 6.** From "Every such challenge is recorded verbatim" to the paragraph's end:

  > Every such challenge is recorded in the reviewer's own words as a flag on the finding it disputes (*Write the reconciliation record*), which the next `/product-workflows:brd-interview` round puts to the team beside the finding as it then reads. Print each beside the offer (*Next steps*) in the customer's words, with the two runs in their better order: `/product-workflows:prd-ground <BRD-KEY>` first, with `--rebaseline` where the repository has moved since the pin, which derives the finding again without reading them, then the interview. The second does not wait for the first. A challenge to a `[VD#n]` is a candidate, one to a `[CDF#n]` a flag on that entry, and one that names no finding on file is named under *what still needs a human*.

  The next paragraph keeps its question and its array for the derivation matrix alone: its first sentence becomes "**A challenge to the derivation matrix has no finding to flag, so a grounding pass that upheld it is answered by the operator's word.**", "for each challenged finding that still stands, and for the derivation matrix where the review challenges it, save one a pass over this review records as upheld" becomes "where the review challenges it and no pass over this review records it as upheld", "giving the customer's words and the finding as it now reads" becomes "giving the customer's words and the matrix as it now reads", and the line written is `- **Upheld:** the derivation matrix`.
- [ ] **Step 2: Phase 12.** `<entry>`'s sentence: "and `none` for a hit in any other file" becomes ", the `[CG#n]` or `[DG#n]` a customer's review disputes (below), and `none` for every other hit, a sweep's in a grounding file among them". After the paragraph on a `[CDF#n]` the review disputes:

  > **So does a `[CG#n]` or a `[DG#n]` it disputes**: one line for each finding, `<path>` its grounding file's and `<entry>` its id, taken from the reader's `challenges` and matched against the findings this slice's `grounding/` holds, whatever a finding reads now. None is written where a pass over this same review holds such a line on that finding, or names it on an `- **Upheld:**` line. So a run over a review that an earlier release reconciled writes the flags that release did not know.

  In *What still needs a human*: "each challenge to a finding, or to a passage that is no `[VD#n]` and no `[CDF#n]`, one whose row a decision holds too included, save one a pass over this review records as upheld, with the customer's words and, for one to a code or a design claim, `/prd-ground` as the run that derives it again" becomes "each challenge no flag carries: to the derivation matrix, save one a pass over this review records as upheld, or to a passage that is no `[VD#n]`, no `[CDF#n]` and no finding on file, with the customer's words"; "one on a code defect with the next `/product-workflows:brd-interview` round, which puts it" becomes "one on a code defect or a finding with …"; and of the rows they asked to be built "naming no command, because no run the record could name allocates it (*Update the coverage ledger*)" becomes "with `/product-workflows:brd-interview <BRD-KEY>`, which puts it to the team".

  **Six places more say that a person moves such a row**, and are false once the interview asks:

  | Where | Old | New |
  |---|---|---|
  | Phase 4 | "that the row does not move and a person takes it up" | "that the row does not move, and the team is asked in the next interview round" |
  | Phase 6, the row on `coverage-ledger.md` | from "**Name no command for a row that already carries a fate**" to "goes to *what still needs a human* with the customer's words (*Update the coverage ledger*)." | "**A row that already carries a fate is the team's to move**: the customer's wish, once confirmed as a decision on the requirement, is put to them in the next `/product-workflows:brd-interview` round (*Update the coverage ledger*)." |
  | Phase 6, *A refusal here …* | "for an allocation no command can make, a person named in *what still needs a human*" | "for a requirement we turned down, the team's answer in the next interview round" |
  | Phase 8, *A requirement this ledger already reads …* | from "**Where the answer or that word asks for it to be built after all, no command reverses" to "*Next steps* prints the command a person sets the row with." | "**Where the answer or that word asks for it to be built after all, this run leaves the row**: `/product-workflows:brd-interview` puts it to the team, and their *Build it* alone sets it (`coverage-ledger-format.md` §3). The row goes into the reconciliation record's *what still needs a human*, with the customer's words quoted and that command." |
  | Phase 8, *Where the two rules meet* | "still reading `rejected` until a person acts on the customer's words" | "still reading `rejected` until the team answers the customer's words" |
  | Phase 9 | from "with the customer's words — and no command is named for it where it already carries a fate**" to "which is why the record names the row for a human rather than a command." | "with the customer's words, and, where it already carries a fate, with `/product-workflows:brd-interview`, which asks the team whether to build it**: `/brd-split` on this slice walks only `unallocated` rows, and its re-cut, on the parent, only a deferred one (`coverage-ledger-format.md` §3.2)." |
- [ ] **Step 3: The triggers.**

  | Trigger, as it stands | Reads now |
  |---|---|
  | "the review **challenged a code or a design finding** that does not read `SUPERSEDED` since, or the derivation matrix, and that no pass over this review records as upheld" | "a `[CG#n]` or `[DG#n]` is **flagged** by a record in this folder and no round record has answered the flag (`code-defect-log-format.md` §7), or the review challenges the derivation matrix and no pass over this review records it as upheld" — "the finding is in dispute and a downstream artifact would cite it; `/product-workflows:prd-ground` derives it again, without reading the challenge, and `/product-workflows:brd-interview` then puts the customer's words to the team; for the matrix, this command, run again on the same review, asks whether that pass upheld it" |
  | "a requirement this slice claims whose row reads `rejected` …", its second cell | "the PRD is authored from the register, so it would build what the ledger says we do not, or what the customer dropped; the team answers it in `/product-workflows:brd-interview`, to build it or still not; where not, the next package gives the customer our reason and asks for their word, and only their agreement ends this, never their silence. A row the script refused a person sets by hand (*A requirement they want and the ledger does not build*, below), and lands" |

  *What a later run sees of these*: "whose record holds a challenged finding" becomes "whose record holds a challenge no flag carries", and "a challenge a pass over that review records as upheld" stands.
- [ ] **Step 4: The re-entries.**
  - "*Work another round*'s the first, the sixth or the seventh, *Package again*'s the second, the fifth or the last" becomes "*Work another round*'s the first, the third where a flag fired it, the sixth, the seventh, or the one on a requirement they want where no round has answered `still not built`, *Package again*'s the second, the fifth, the last, or the one on a requirement they want where a round has answered `still not built`".
  - "**The same holds of a flagged code defect no round has answered**" becomes "**The same holds of a flagged code defect or finding no round has answered, and of a requirement they want and our ledger does not build, save one a round has answered** `still not built`"; "the round for it opens once the package's answers close this one" stands.
  - The option's label: "for the reopened decision, the flagged code defect or finding, the requirement they still want, or the delivery-team question a round still holds open".
  - *A requirement they want and the ledger does not build*. From "Print for each `[BR#n]` their words and what the row reads, then these lines," to "and each `'` in either written `'\''`." goes: the block with the command, and the paragraph on its values. In its place:

    > Print for each `[BR#n]` their words and what the row reads, then one of these lines:
    > - no counted round record answers their latest word → `'/product-workflows:brd-interview <BRD-KEY>' puts it to the team: to build it, or still not.`
    > - one answers it `still not built` → `We answered this: still not built. The next package ('/product-workflows:brd-package <BRD-KEY>') gives them the reason and asks for their word. Their agreement, in its review or in a written reply, ends the hold; their silence does not.` and, where the round `<N>` that answered it is closed, `To build it after all: '/product-workflows:brd-interview <BRD-KEY> --round <N>'`.
    > - one answers it `build it`, and the row reads otherwise → `We decided to build it, and its row does not say so yet: '/product-workflows:brd-interview <BRD-KEY>' sets it, or prints the call that does.`
    >
    > **Two packages, and still no agreement.** Where two passes of this folder are over reviews of two packages whose prompts each say `We will still not build it:` of one requirement, no trigger fired but the one on such requirements, and this slice passes its ledger tests (above), print beside the list: `Two packages have given the customer our reason for not building <[BR#n], …>, and they have not agreed. To go on without their agreement, type /product-workflows:create-prd <SLICE-KEY> <merge-clause>: the PRD names the requirement, their word and our answer, and builds nothing of it.` — `/product-workflows:update-prd <SLICE-KEY>` in place of that command where the slice holds a finished `prd.md`.

    Then "For a row this run was to move and the script refused, no command is printed, since the script has just refused that write. Print in place of those lines:" becomes "For a row this run was to move and the script refused, print instead:"; "In contract mode both texts name" becomes "In contract mode that text names"; "and otherwise each such re-run ends with" becomes "and otherwise its re-run ends with"; and the last sentence of that paragraph, "The run on the customer's reply is over a file no pass names yet, so on a `--sent` run it ends with the `--sent` paths of *Take in a written reply*'s line (above) too.", goes. Where `fix/product-small` is in the tree by then, its paragraph *A decision the customer goes on refusing* stands beside this one, unchanged: it is about a `[VD#n]`.
  - *Say plainly what remains*: "a requirement the customer wants and the ledger does not build, by a person" becomes "a requirement the customer wants and the ledger does not build, by the team in an interview round, and, where it stays unbuilt, by the customer's agreement"; "a challenged finding is settled by a grounding pass that changes it, or, where the pass upholds it, by the operator's word to this command run again on the same review" becomes "a challenged finding by the team's answer in an interview round, best after a grounding pass has derived it again".
- [ ] **Step 5: The page.** *What it produces*: the entry is the `[CDF#n]`, or the finding, that the customer's review disputes. *It writes no finding*: the challenge is flagged, and the next interview round puts it to you. *What it offers next*: a disputed finding, and a requirement they want built, → another `/brd-interview` round, with `/prd-ground` named before the first; the bullet "→ you. To build it, run the command the run prints …" becomes one that names the interview round, then the package that asks for the customer's word, and, after two packages without it, the command the run prints to go on; the paragraph "A challenged finding that `/prd-ground` derived again and upheld is answered by you" keeps one sentence, for the derivation matrix.
- [ ] **Step 6: Trace:**

  | State | Must happen |
  |---|---|
  | the October review: section 5 disputes `[CG#4]` "and `[VD#1]`, which rests on it" | `[CD#n]` rejects `[VD#1]`, as today; one hit line on `[CG#4]`; both triggers fire; one *Work another round*, `/prd-ground` named first |
  | a re-run over that review | no second line; held by the flag until a round answers it |
  | the pass was written by 3.112.2, with the challenge and no flag; a re-run | the line is written now |
  | the same, with `- **Upheld:** [CG#4]` | no line, no hold |
  | a later run over another review | held still: the flag is read off the folder |
  | the review disputes "the export figures" and names no id | no line; *what still needs a human* |
  | the review disputes the derivation matrix, and a pass has upheld it | the question, the array, the line |
  | WANTED | the trigger; the interview named; no command printed |
  | WANTED, answered `still not built`, no package since | held; the package named and offered as *Package again*; the interview named with `--round` alone |
  | the same, one package answered, their review silent on it | held still, and said so; the package again; no way on printed |
  | the same, two packages, silence twice | held still; the way on printed, the PRD's command with its `<merge-clause>` |
  | the same, two packages, and `[VD#2]` reads `reopened` | no way on printed: another trigger fired |
  | the same, and the slice holds a finished `prd.md` | the way on names `/product-workflows:update-prd` |
  | the session dies between the freeze and Phase 12 | the pass reads `frozen` and holds no hit line; a run over the same review reads the review again, adopts the pass, and writes the lines there, once; until then `/brd-interview` puts the requirement, off the ledger and the register, and not the finding |
  | the review is reconciled by 3.112.2 on a second machine after this release flagged it | that release may ask whether a grounding pass upheld the finding and write `- **Upheld:** [CG#4]`: read as the answer; no second question |
  | WANTED, answered `build it`, the row not set | held; the interview named, which sees to the row |
  | a sweep's hit in `code-grounding.md` | `none`, as before |
  | contract mode | no line, no new trigger |
- [ ] **Step 7: Counts to 0:** "Every such challenge is recorded verbatim" 1; "A challenge a grounding pass upheld is answered by the operator's word." 1; "a person settles it: the row set to `covered-here`" 1; "To build it, run this in your shell." 1; "a requirement the customer wants and the ledger does not build, by a person" 1; "naming no command, because no run the record could name allocates it" 1; "The same holds of a flagged code defect no round has answered" 1; "that the row does not move and a person takes it up" 1; "*Next steps* prints the command a person sets the row with" 1; "until a person acts on the customer's words" 1; "no command is named for it where it already carries a fate" 1; "for an allocation no command can make" 1; "Name no command for a row that already carries a fate" 1. **Checks**, `check-docs.sh --root .` and `k_gate_nonstop_print` among them, **then commit**: `feat(brd-reconcile): a finding the customer disputes is flagged, and the interview settles it (P6-4)`.

### Task 9: A `confirmed` on what we will not build is their agreement

**Files:** Modify `plugins/product-workflows/agents/customer-review-reader.md` (Inputs; *Process* step 4, *A row that agrees with the package*); `commands/brd-reconcile.md` Phase 3 (the dispatch's `standing`, the table's `[VD#n]` row), Phase 4 (*A row on a `[BR#n]`, a `[VD#n]` or a missing requirement chooses one of a fixed pair*), Phase 5 step 3; its page, *What a returned decision may answer*.

**Interfaces:**
- Consumes: the words `We will still not build it:` in part 6 of the package's prompt, which Task 12 writes beside the line that asks for `confirmed` or `corrected`.
- Produces: a `[CD#n]`, `not as the package states`, whose `statement` says that the requirement is not built. Part 6 then lists it as agreed, as it does today.

- [ ] **Step 1: The reader.** `standing` in its Inputs: "the `[VD#n]`s an earlier review rejected, the team has decided again since and no later review has accepted, and the `[BR#n]`s the customer asked for and this package says we will still not build, or `none`; omitted reads `none`". "`standing` names the positions on which a `confirmed` is an answer" gains "and the requirements". In step 4: "save on a requirement answered at a question (above) and on a `[VD#n]` `standing` names: there it is returned whatever it says" becomes "save on a requirement answered at a question (above) and on a `[VD#n]` or a `[BR#n]` `standing` names: there it is returned whatever it says. On such a `[BR#n]`, `confirmed` and `withdrawn` alike say that it is not built".
- [ ] **Step 2: The dispatch.** Before "; or none]" in `standing`: "; and each [BR#n] that part 6 of the resolved package's prompt says we will still not build, none where the package is undetermined". The prompt is the one *Read what the package proposed* reads. In the table, "or accepting one that `standing` names" stands; the `[BR#n]` row gains ", or agreeing that one `standing` names is not built".
- [ ] **Step 3: The walk.** "save where a `decided` `[CD#n]` on file asks for it to be built: there the row is a decision, `not as the package states`, and replaces that record" becomes "save where a `decided` `[CD#n]` on file asks for it to be built: there the row, and one marked `confirmed` where `standing` names the requirement, is a decision, `not as the package states`, its `statement` saying that the requirement is not built, and replaces that record".
- [ ] **Step 4: Our answer is not reopened by their next word.** In Phase 5 step 3, after the paragraph *A `[VD#n]` the customer rejects is never superseded by that word*:

  > **Our answer to their word on a requirement is not reopened by a later word on it** — a `[VD#n]` of the pair `build it` / `still not built`, which answered the word a round record's `- **Answers the customer:**` line names. Where the later word drops what that record builds, the record is `superseded` by it. Any other leaves it as it stands: one that agrees needs nothing more of it, and one that asks again is a word no round has answered, which `/product-workflows:brd-interview` puts to the team with that record. A row that rejects such a record in the review's section 6 is a word on the requirement, and is frozen against the `[BR#n]`.
- [ ] **Step 5: Trace:**

  | State | Must happen |
  |---|---|
  | WANTED, `[VD#3]` `still not built`, the package says so; the review marks `[BR#3]` `confirmed` | returned, since `standing` names it; one question; `[CD#3]` on `[BR#3]`, "not built"; `[CD#2]` superseded; `[VD#3]` untouched; the hold ends |
  | the same, `withdrawn` | the same |
  | the same, `corrected`, "we need them for the launch" | `[CD#3]` asks to build it; `[VD#3]` stays `decided`; held, the interview named |
  | the same, no row at all | in `notes`; nothing frozen; held, since silence is no agreement |
  | the same, `corrected`, their earlier row word for word | re-affirms `[CD#2]`: nothing frozen, no new question; held, and the package repeats our reason |
  | the same, "[VD#3]: we do not accept this", in section 6 | frozen against `[BR#3]`, as asking for it; `[VD#3]` not reopened |
  | `[BR#3]` waiting for our answer, no answer yet, marked `confirmed` | not in `standing`; no decision, as today |
  | `[VD#3]` `build it`, the row `covered-here`; the review drops `[BR#3]` | the row `rejected`; `[VD#3]` `superseded` by that `[CD#n]` |
  | agreed, `[CD#3]`, then wanted again in the next review, `[CD#4]` | `[CD#4]` supersedes `[CD#3]`; `[VD#3]` untouched; no round has answered `[CD#4]`: held, the interview named |
  | an older package, whose prompt holds no such words | `standing` as today |
- [ ] **Step 6: Counts to 0:** "save on a requirement answered at a question (above) and on a `[VD#n]` `standing` names" 1; "there the row is a decision, `not as the package states`, and replaces that record" 1. **Checks**, `k_gate_nonstop_print` among them, **then commit**: `feat(brd-reconcile): a customer who agrees that we will not build it ends the matter with one word`.

### Task 10: `/brd-interview` puts what the customer left for the team to answer

**Files:** Modify `plugins/product-workflows/commands/brd-interview.md`, every place by the tables below: *How no `[G]` reaches a human*; Phase 0 step 9; Phase 2; Phase 3; Phase 4; Phase 6; Phases 9 to 11; the Final report. `references/decision-register-format.md` §9, one sentence. The page: the list of question sources, *Gates*, what a record on file may move by.

**Interfaces:**
- Consumes: Task 7's pairs, `evidence: []`, line and §7; `commands/brd-package.md` part 6's rule for the customer's latest word, their quoted words and their date.
- Produces: the round record's `- **Answers the customer:**` line and a `[VD#n]`, which Tasks 8, 9, 11 and 12 read.

The file was read whole for this task on the base. Tables give the old words and the new; "+" is text added directly after the old words.

- [ ] **Step 1: The source**, in Phase 3, after the block *A decision reopened elsewhere is put again*, which ends "since *A decision the re-grounding moved* takes only `open` and `decided` records.":

  > **What the customer left for us to answer is put to the delivery team.** One source, two kinds, one `[V]` question for each:
  > - **a finding their review disputes** — each `[CG#n]` or `[DG#n]` a reconciliation record of this slice flags and nothing has answered (`${CLAUDE_PLUGIN_ROOT}/references/code-defect-log-format.md` §7);
  > - **a requirement they want and we do not build** — each row this slice claims that its ledger reads `rejected`, `superseded-by` or `deferred-to`, where their latest word on whether it is built, read as the bullet on a `rejected` row reads it, asks for it, and no counted round record holds a question whose `- **Answers the customer:**` line names that word and whose last state is *decided*. Not one whose row stands `rejected` on a `[CD#n]` that reads `reopened`: that record's own question settles the row.
  >
  > One whose question has no terminal disposition is in flight, and nothing raises it again. Any other makes a new round askable, is raised in the round this run opens, and waits for one, reported, where this run works an open round, as a reopened decision does (above). A row taken here raises nothing under the bullets on a `rejected` and a `deferred-to` row. The question:
  > - **carries a line of its own in the round record**, `- **Answers the customer:** [CG#4] — <record> › <review file>`, the flag's own, or `- **Answers the customer:** [BR#6] — [CD#8]`, the word it answers;
  > - **puts our earlier answer again, where there is one**: where the last counted question whose line names the same requirement, or the same finding or one it replaced, left a `[VD#n]` that reads `decided` or `reopened`, its `- **Re-puts:**` line names that record;
  > - **shows the customer's words with their date**, read as `commands/brd-package.md`'s part 6 reads them. On a finding: the finding as it now reads, or each that replaced it (*A superseded finding's successors*), or that none on file does, with its evidence; and by id each `decided` record whose `evidence` names either, which *the customer is right* reopens, a `[CD#n]` among them being one the customer is then asked again — save a record a question of this round puts again, which is named as answered after this one and is not reopened by it. On a requirement: its text; what its row reads and what stands behind that; each finding on it with its verdict; and that *still not built* is told to the customer with its reason, and holds the PRD until they answer;
  > - **offers its pair and the deferral**, and says that no option is safe to recommend: whether a finding holds against the customer's word, and what we build, is the team's call alone. On a finding, then on a requirement:
  >
  > ```
  > choices: ["The finding stands (you'll be prompted for why)", "The customer is right — decide again what rests on it (you'll be prompted for what holds instead, and why)", "Defer this question (you'll be prompted for why it is not answerable yet)"]
  > ```
  >
  > ```
  > choices: ["Build it (you'll be prompted for why)", "Still not built (you'll be prompted for why, which the customer is told)", "Defer this question (you'll be prompted for why it is not answerable yet)"]
  > ```
  >
  > **The pair is closed**: a typed answer is read as one of the two, with its other words as the reason, as *Defer this question*, or as words to stop; read as none of them, it is asked once more in plain text, a second such answer is the deferral, its words the reason, and no option the operator names joins `options_considered`. A question another source raises to put a record of either pair again is shown, closed and answered so too.
  >
  > **The answer is a `[VD#n]`** as `decision-register-format.md` §1 words it for its kind, `chosen` the pair's own words and its reason asked for as any is; on `the customer is right` the same plain-text question asks first what holds instead, their words offered for it. **Where it reads `the customer is right`, first or on a re-decision, the same register write reopens each record the question named as one it reopens**, `status: reopened` and a closing `Reopened <YYYYMMDD>: the customer's review of <its date, in words> disputes [CG#4], and [VD#n] takes it: <what holds instead>.`, with what was applied from it (*Write the register and the round record*). Their questions come in the next round opened, by *A decision reopened elsewhere*.
- [ ] **Step 2: The other two sources beside it.**

  | Old words | New |
  |---|---|
  | "Three runs write `reopened`, and each can leave one:" | "These write `reopened`, and each can leave one:" |
  | "- a run of this command that wrote a reopen in its register write" | first a new bullet, "- a run of this command whose answer says that a finding the customer disputes does not hold (*What the customer left for us to answer*, below), or whose write moves the record this one is applied from: the question waits for the next round;", then the old one |
  | "takes **every `[VD#n]` and `[CD#n]` reading `status: reopened` that is not in flight**, whichever run reopened it." | "takes **every `[VD#n]` and `[CD#n]` reading `status: reopened` that is not in flight**, whichever run reopened it, save one *What the customer left for us to answer* (below) puts." |
  | "**No other source raises a question on a successor this source has read**" | "**No other source, save *What the customer left for us to answer* (below), raises a question on a successor this source has read**" |
  | "undid while its question waited, the reversion restoring its `status` with the rest of the position (`decision-register-format.md` §4) — is **superseded** by the answer" | "undid while its question waited, the reversion restoring its `status` with the rest of the position (`decision-register-format.md` §4), or our earlier answer to the customer (below) — is **superseded** by the answer" |
  | "where they asked for it after all, it waits for a person to settle its row, and is not put to them again." | "where they asked for it after all, it is put to the delivery team (*What the customer left for us to answer*, below), and not to them again." |
  | "*A decision reopened elsewhere*, one question per record it puts again; and each requirement defect the round-1 test" | "*A decision reopened elsewhere*, one question per record it puts again; *What the customer left for us to answer*, one question per finding and per requirement it takes; and each requirement defect the round-1 test" |
- [ ] **Step 3: Which round, Phase 2 and Phase 3's opening.**

  | Old words | New |
  |---|---|
  | "Run *Round 1 is generated from the grounding* (below), and *A decision reopened elsewhere* over any register already on file — one `/product-workflows:brd-reconcile --sent` can leave on a slice never interviewed — and branch on what they produced:" | "Run *Round 1 is generated from the grounding* (below), and *A decision reopened elsewhere* and *What the customer left for us to answer* over any register and reconciliation record already on file — `/product-workflows:brd-reconcile --sent` can leave both on a slice never interviewed — and branch on what they produced:" |
  | "and, where a register is already on file, no record *A decision reopened elsewhere* puts again." | "and, where a register is already on file, no record *A decision reopened elsewhere* puts again and nothing the customer left for us to answer." |
  | "the decision its `applied_from` names having been reopened, superseded or withdrawn — or, where this BRD holds a `code-defect-log.md`," | "the decision its `applied_from` names having been reopened, superseded or withdrawn — or a finding or a requirement *What the customer left for us to answer* takes, whenever their review was taken in — or, where this BRD holds a `code-defect-log.md`," |
  | "against one of the two causes that rule admits, and never merely because this round is open again." | "against one of the causes that rule admits, and never merely because this round is open again." |
  | "*Round 1 is generated from the grounding* and *A decision reopened elsewhere* to learn whether there is a round to open at all" | "*Round 1 is generated from the grounding*, *A decision reopened elsewhere* and *What the customer left for us to answer* to learn whether there is a round to open at all" |
- [ ] **Step 4: What Phase 0 step 9 reads, and its closed list of exceptions.** The list is spelled three times, here, in Phase 6 and in Phase 9, and all three change (Step 6).

  | Old words | New |
  |---|---|
  | "say which rejected requirement the customer has already answered for (*Round 1 is generated from the grounding*)." | "say which rejected requirement the customer has already answered for (*Round 1 is generated from the grounding*), and, with its `- **Hit:**` lines, what they left for us to answer (*What the customer left for us to answer*)." |
  | "against one of the two causes it admits" | "against one of the causes it admits" |
  | "(*A decision the re-grounding moved*, in *Generate the round's question set*): on a `[CD#n]` it writes that `status`" | "(*A decision the re-grounding moved*, in *Generate the round's question set*), and one on its third, against a `decided` record that rests on a finding the team says does not hold (*What the customer left for us to answer*, there): on a `[CD#n]` it writes that `status`" |
  | "undid while its re-put question waited — the *Write the register and the round record* phase moves its" | "undid while its re-put question waited, or our earlier answer to the customer, put again — the *Write the register and the round record* phase moves its" |
- [ ] **Step 5: Tagged once, closed no other way, asked first.** The question asks whether a finding holds, which §2's test could read as a `[G]`, and a `[G]` is never put to a person.

  | Where | Old words | New |
  |---|---|---|
  | Phase 4, on a question that arrives with its tag | "its tag never moves, which is what keeps its answer one the record can take." | + " **So does a question that answers the customer**, which arrives `[V]`: what the code does, the finding says; what is asked is whether the team holds to it, or to the row, against the customer's word (*What the customer left for us to answer*)." |
  | *The question registry*, the held round's layout | "its position, tag, text, rows, findings, `- **Re-puts:**` line, on a `[C]` each" | "its position, tag, text, rows, findings, `- **Re-puts:**` line, `- **Answers the customer:**` line, on a `[C]` each" |
  | *A question that puts a record again is put to the person who answers it* | "and a question merged or dropped would leave the record as it stands, to be put again in the next round opened." | + " **All of this holds of a question that carries an `- **Answers the customer:**` line too**, wherever this command says it of one putting a record again. **And on a finding it comes first**: until it is answered or deferred, no other question of the round that carries the finding is put, tabled, covered by a strategic question or applied, whatever the planner returned." |
  | the planner's `decisions` | "nor a `[CD#n]` that rejects it (below) — a record conditional" | "nor a `[CD#n]` that rejects it (below), nor a `[CD#n]` that asks for a requirement this slice's ledger does not build, nor our `still not built` to one — a record conditional" |
  | the same sentence | "and between the last two the customer has still to answer" | "between the two after them the customer has still to answer, and between the last two the customer or the team" |
  | Phase 6, the ranks | "the result's `ranks` less every qid no longer open or now carried (*Tag every question*, *A resumed run's carried check*), so that" | "the result's `ranks` less every qid no longer open or now carried (*Tag every question*, *A resumed run's carried check*), numbered again so that a question that answers the customer on a finding stands before each that carries it, so that" |
- [ ] **Step 6: Phase 6's picker and Phase 9's write.**

  | Where | Old words | New |
  |---|---|---|
  | *How no `[G]` reaches a human*, property 5 | "the `[V]` queue, with the "why" prompt that follows an answer carrying no reason and the plain-text question" | "the `[V]` queue, with the "why" prompt that follows an answer carrying no reason — on *the customer is right* it asks first what holds instead — and the plain-text question" |
  | Phase 6, the options | "generated per question rather than drawn from a fixed list, at most" | "generated per question rather than drawn from a fixed list, save on a question that answers the customer, whose source gives its array, at most" |
  | Phase 6, a typed answer | "a question whose typed answer was read is not put again." | + " **On a question that answers the customer nothing typed joins `options_considered`**: its source says how it is read." |
  | Phase 6, the carve-outs | "held by the will-change rule, or reopened and then reverted by a propagation sweep — superseded by the answer to the question that put it again" | "held by the will-change rule, reopened and then reverted by a propagation sweep, or our earlier answer to the customer — superseded by the answer to the question that put it again" |
  | Phase 6, what is no re-decision | "a new `[VD#n]`, and the record moved to `superseded` with that paragraph by the same phase." | + " So does one putting again our earlier answer to the customer that reads `decided`." |
  | Phase 6, applied forward | "which the next package puts back to them. Nothing is applied from any of the three, by its coverage or by the applier:" | "which the next package puts back to them, **and save our `still not built`**, which it puts to them. Nothing is applied from any of the four, by its coverage or by the applier:" |
  | the same sentence | "and one applied from the third would rest on a position the customer has not accepted." | "and one applied from the third or the fourth would rest on a position the customer has not accepted." |
  | Phase 9, the reopens | "on a `[CD#n]` the status and that paragraph are all this command writes. **And every reopen or supersession this write makes reaches what was applied from it**" | "on a `[CD#n]` the status and that paragraph are all this command writes. **So, too, the one the answer *the customer is right* takes on each record its question named as one it reopens**, in the words *What the customer left for us to answer* gives. **And every reopen or supersession this write makes reaches what was applied from it**" |
  | Phase 9, the third exception | "a propagation sweep's *Reverted* undid while the question waited — is answered by a new `[VD#n]`" | "a propagation sweep's *Reverted* undid while the question waited, or our earlier answer to the customer, put again — is answered by a new `[VD#n]`" |
  | the same paragraph | "Neither kind reads `reopened`, so" | "None of them reads `reopened`, so" |
  | the same paragraph | "a reverted one's reopen was undone with the rest of its position." | "a reverted one's reopen was undone with the rest of its position; and nothing reopened our earlier answer." |
  | Phase 9, a round 1 with no question | "*A decision reopened elsewhere* found no record to put again." | "*A decision reopened elsewhere* found no record to put again and the customer left nothing for us to answer." |
  | Phase 9, the lines on a question | "written by the write that first records its `[V]` tag (below), **on every `[V]` and `[C]` a line labelled" | "written by the write that first records its `[V]` tag (below), **on a question that answers the customer, what it answers on a line labelled exactly `- **Answers the customer:**`** (*What the customer left for us to answer*), **on every `[V]` and `[C]` a line labelled" |
  | Phase 9, which questions name a record | "the questions *A decision reopened elsewhere* puts, and the standing re-decision" | "the questions *A decision reopened elsewhere* puts, one that puts our earlier answer to the customer again, and the standing re-decision" |
  | Phase 10, `body_facts` | "and every reopened record *A decision reopened elsewhere* put again, with its question;" | + " each finding and requirement the customer left us, with our answer and each record it reopened;" |

  `decision-register-format.md` §9, after what it says of `- **Re-puts:**`: "A question that answers something the customer said carries an `- **Answers the customer:**` line beside it; `commands/brd-package.md` and `commands/brd-reconcile.md` read it to tell what has been answered."
- [ ] **Step 7: The team takes back its own `still not built`.** In *Resolve the round*, on a closed round `N`, after "and never merely because this round is open again.": "**One cause adds a question: that the team will build after all a requirement round `N` answered `still not built`**, while the customer's latest word still asks for it. The id is matched against the requirements that round answered so, and the question *What the customer left for us to answer* puts for one is added after the round's last, its `- **Re-puts:**` line naming that answer." In Phase 3, "are those the round-1 test and *One question per row* add (*Resolve the round*) and the strategic questions" becomes "are those *Resolve the round* adds, by the round-1 test, *One question per row* and the re-open that takes an answer back, and the strategic questions". No route takes back `the finding stands`: a later `/prd-ground --rebaseline` that finds otherwise reopens what rests on the finding, as it does today.
- [ ] **Step 8: Phase 11 and the Final report.**

  | Where | Old words | New |
  |---|---|---|
  | what is named beside the list | "every reopened record *A decision reopened elsewhere* left waiting on the round this run worked**, with the bare" | "every reopened record *A decision reopened elsewhere* left waiting on the round this run worked, every record this run reopened, and every finding or requirement the customer left us that waits so**, with the bare" |
  | both *Work another round now* labels (2) | "a reconciliation flagged a code defect, or another run reopened a decision — those last two once every round is closed" | "a reconciliation flagged a code defect, the customer left us something to answer, or a decision was reopened — those last three once every round is closed" |
  | `nothing-to-review`, what opens a round | "a code defect a reconciliation flagged, or a decision reopened;" | "a code defect a reconciliation flagged, something the customer left for us to answer, or a decision reopened;" |
  | the same state, its exception | "**The one exception is a reopened record named waiting beside the list (above)**, and it takes its own list below rather than this one. Such a record can only be a `[CD#n]`" | "**The one exception is what is named waiting beside the list (above)**, and it takes its own list below rather than this one. A reopened record there can only be a `[CD#n]`" |
  | the same | "Say that it holds a reopened decision, and never present" | "Say what waits, and never present" |
  | the authoring ladder's condition | "asks to have it built; what else that command holds an offer for" | "asks to have it built, or a finding their review disputes is unanswered; what else that command holds an offer for" |
  | that state's own list | "with a reopened record waiting — name each record, with what reopened it, and offer the round that puts it:" | "with a reopened record, or something the customer left us, waiting — name each, with why it waits, and offer the round that puts it:" |
  | its array | `"Stop here — the reopened decision named above waits for the next round"` and `(puts the reopened decision's question again)` | `"Stop here — what is named above waits for the next round"` and `(puts what is named above)` |
  | the Final report | "every reopened record *A decision reopened elsewhere* put again, with what reopened it and the question that puts it" | first "each finding and each requirement the customer left us, with their words and the answer taken or the deferral, and, on *the customer is right*, each record it reopened as waiting for the next round; each that waits on an open round instead, with that round; each flag on a finding this slice's `grounding/` does not hold, with its record; ", then the old words |
- [ ] **Step 9: The page** says the same: a source with two kinds, the two answers of each, that neither can be widened and none is recommended, what *the customer is right* reopens, how to take back a *still not built*; and, where it lists the three ways a record on file may move, our earlier answer beside the two kinds named there.
- [ ] **Step 10: Trace**, the round's questions in order, the register after it, and what the next run does:

  | State | Must happen |
  |---|---|
  | the October slice after Task 8's first row, every round closed | round 2: `[CG#4]` first, then `[VD#1]` put again; no third question |
  | `[CG#2]` flagged on the example slice, *The finding stands*, "the nightly job is the only writer" | `[VD#3]`, altitude the finding's, `evidence: []`; nothing reopened; no trigger left |
  | the same, *The customer is right*, "it runs hourly" | `[VD#3]`; `[VD#2]` `reopened`, its paragraph naming `[CG#2]`, `[VD#3]` and the date, no file; the PRD held by the first trigger; the next run puts `[VD#2]` |
  | nothing rests on the finding | the question says so; `[VD#3]` alone |
  | the flag, then `/prd-ground` replaces `[CG#2]` by `[CG#9]`, which reads otherwise: `[VD#2]` is put again by that pass too | one round: `[CG#9]` shown beside the words, `[VD#2]` named as answered after it; `[VD#2]` second, re-decided in place; **one** `Reopened` paragraph on it, the re-grounding's; nothing of either in the next round |
  | the same, and *The customer is right* | as above: `[VD#2]` was put again already, so this answer reopens nothing |
  | `/prd-ground` confirms `[CG#2]` as `[CG#9]`, and *The customer is right* | `[VD#2]`, which that pass left alone, reopened by this answer |
  | a typed "partly, it runs hourly on weekdays" | read as *The customer is right*, "it runs hourly on weekdays" what holds instead; `options_considered` the pair |
  | a typed "we need to think" twice | the deferral, those words its reason |
  | disputed again in the next review | a new question, `- **Re-puts:** [VD#3]`; a new `[VD#4]`, `[VD#3]` superseded by it and never reopened |
  | `[VD#3]` rejected in section 6 and `[CG#2]` disputed in section 5 of one review | one question, both lines; `[VD#3]` re-decided in place |
  | `[VD#3]` rejected in section 6 alone | *A decision reopened elsewhere* puts it, its pair closed as here; on *The customer is right* the records the question names are reopened |
  | WANTED, *Still not built*, "no till reads the cards" | `[VD#3]`, `product`; the row untouched |
  | WANTED, a re-run with nothing new | not raised: the line names `[CD#2]` |
  | agreed since (`[CD#3]`), then wanted again (`[CD#4]`) | raised once: `- **Answers the customer:** [BR#3] — [CD#4]`, `- **Re-puts:** [VD#3]`; the new answer supersedes `[VD#3]` |
  | `[BR#3]` reads `deferred-to: ACME-80-01`, its deferral explained nowhere, and they want it | one question, this one; none under the bullet on a `deferred-to` row |
  | the team takes back `still not built`: `--round 2`, cause "we build [BR#3] after all" | round 2 open again with one question more; *Build it* supersedes `[VD#3]`; the round closes |
  | the same cause while they have agreed, or naming `[BR#5]` | no question added; the run says why |
  | the row `rejected` on `[CD#5]`, which reads `reopened` | not raised here |
  | a round still open on held questions | reported as waiting; the package named |
  | deferred | the round open; no second question; the questions that carry the finding are then put; `/brd-package` refuses the round, as for any deferred `[V]` |
  | a slice never interviewed, reconciled with `--sent` | round 1 holds it |
  | more than one budget of questions, one on a disputed finding | no strategic question covers one that carries the finding, no table holds one, before it is answered |
  | a planner that proposes to merge, drop or apply it | not recorded; named |
  | the session dies between the register write and the round record, on *The customer is right*; the run is resumed | the write is completed, record included, and nothing asked again |
  | the same, started over or with no run folder | `[VD#3]` is a torn write and goes; `[VD#2]` stays `reopened`, as every reopen does; the flag is unanswered, so the finding is asked again, then `[VD#2]`, both in the round this run opens |
  | `[AS#n]` and code-defect flags | as before |
- [ ] **Step 11: Counts to 0:** "it waits for a person to settle its row, and is not put to them again" 1; "against one of the two causes" 2; "or another run reopened a decision — those last two once every round is closed" 2; "Three runs write `reopened`" 1; "Nothing is applied from any of the three" 1; "with a reopened record waiting — name each record" 1; "Neither kind reads `reopened`" 1. And "or our earlier answer to the customer" 0 to 4 in the command: *What the answer does*, and the third exception in each of its three spellings. **Checks**, `check-docs.sh --root .` among them, **then commit**: `feat(brd-interview): a disputed finding, and a requirement the customer still wants, are put to the team`.

### Task 11: *Build it* sets the ledger row

**Files:** Modify `commands/brd-interview.md`: Phase 9, one line of the record; Phase 10, a second step and what it hands off; Phase 2, *Every round is closed* and the no-new-round path; Phase 0 steps 6a and 9; Phase 3, the new source, the carrier's bullet and *A later round is generated from what changed*; Phase 11; the Final report. `references/coverage-ledger-format.md` §3. The page.

**Interfaces:** Consumes Task 10's record of a `build it`. Produces the record's line `- **Row:** [BR#6] <old> → covered-here` and the row, which `/create-prd`'s gate and Task 12 read.

The write stands in Phase 10 alone, before the handoff that lands it. Every completed run passes there, so one place makes it for this round and for a round whose run died first, and no other phase has a write to except.

- [ ] **Step 1: The line.** In Phase 9, at the end of the list *Every question the registry closed*: "- **on a requirement answered `build it`**, on the line after its state, `- **Row:** [BR#6] <old> → covered-here`, `<old>` the whole value its row read when the question was put."
- [ ] **Step 2: The write.** In Phase 10, between its first step, which many texts name so and which stays the first, and "Then invoke `Skill(skill: "workflows-core:reference", args: "phase-handoff handoff-to-main")` and **execute §4.3 in full rather than its array alone**":

  > **Second, set the row of each requirement the team decided to build**: one for each `- **Row:**` line of a counted round record whose `[VD#n]` reads `decided` and whose row `coverage-ledger.md` still reads as `<old>`. `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/split-rows.py" disposition --ledger '<BRD-dir>/coverage-ledger.md' --expect '<old>' <<< '{"[BR#6]": "covered-here"}'`, each `'` in a value written `'\''`. On a git tree make it only where the ledger holds no uncommitted change but rows such a line set: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" changes -- "./<path>" 2>/dev/null` prints nothing for it, or the same script's `diff -U0 HEAD -- "./<path>"` shows no other changed line. Where it holds one, or the call exits other than 0, nothing is written, and the final report prints the call, filled in, for a person to run and land: the PRD stays held until the row reads so.

  What it hands off:

  | Old words | New |
  |---|---|
  | "and *Handoff*'s first step wrote no defect resolution, and otherwise" (Phase 2) | "*Handoff*'s first step wrote no defect resolution and its second set no row, and otherwise" |
  | "and this phase's first step wrote no resolution, so it reports" | "this phase's first step wrote no resolution and its second set no row, so it reports" |
  | "and the parent's defect log where this phase's first step wrote into it. **The nothing-askable first run" | "the parent's defect log where this phase's first step wrote into it, and `coverage-ledger.md` where it holds an uncommitted row its second sets. **The nothing-askable first run" |
  | "stopped before its own handoff left it so) — and, outside `<BRD-dir>`," | "stopped before its own handoff left it so, and `coverage-ledger.md` where it holds an uncommitted row this phase's second step sets, whichever run set it) — and, outside `<BRD-dir>`," |
  | "`code-defect-log.md` where that test reports it changed (above), and the parent's" | "`code-defect-log.md` where that test reports it changed (above), `coverage-ledger.md` as above, and the parent's" |

  `body_facts` gains "each row set to `covered-here`, with what it read". Phase 0 step 9, before "**One more write lands outside those files and outside this BRD's folder**:": "**One lands in the slice's ledger**: *Handoff*'s second step sets the row of each requirement the team decided to build."
- [ ] **Step 3: What the question says before the answer.** In the new source, *On a requirement*, "each finding on it with its verdict;" becomes "each finding on it with its verdict, or that none is on file and `/product-workflows:prd-ground <BRD-KEY>` is the run to make before the PRD; that *Build it* sets its row to `covered-here` with this round, and that `/product-workflows:brd-split`'s walk, which allocates every other row, is not run for it: that walk also refuses a slice where a frame set has no design finding, and this run does not look;". The Final report's item on a row set says the same in one line, "`[BR#6]`: `<old>` → `covered-here`, set by this run without `/product-workflows:brd-split`'s walk", and, where the handoff committed nothing, that the ledger is edited and uncommitted, and that the next run of this command hands it off.
- [ ] **Step 4: What the row leaves unsettled is asked.** No finding raises a question on a row that reads `rejected` or `superseded-by`, and *A later round …* passes over a finding that has not changed since, so one that moved the premise of such a requirement would be asked about by nobody.

  | Where | Old words | New |
  |---|---|---|
  | *A later round is generated from what changed* | "or whose verdict or verifier outcome changed, since the last round was generated, whenever the change happened" | + ", and to each that no question on file carries, on a row a `- **Row:**` line of a counted round record sets" |
  | the same paragraph | "has not changed since raises nothing again: its question," | "has not changed since raises nothing again, save on such a row: its question," |
  | Phase 2, *Every round is closed* | "and one it lists that now reads `SUPERSEDED` was superseded, whenever the change happened." | + " A row a `- **Row:**` line sets is such a change too." |
  | the carrier's bullet | "A row a person puts back to `covered-here` is live," | "A row set to `covered-here` since is live," |

  Its requirement defects need nothing more: the row is live, so one that is open and that no question has asked is raised by the bullet on them.
- [ ] **Step 5: The sentences this makes false.**

  | Where | Old words | New |
  |---|---|---|
  | Phase 0 step 6a | "**Make the landed copies of what this run reads and never writes, before anything reads them.**" | "**Make the landed copies of two files other commands write, before anything reads them.**" |
  | the same | "writes neither, and step 6's gate covers neither." | "writes neither, save the rows *Handoff* sets, and step 6's gate covers neither." |
  | Phase 11, an unreadable ledger | "states no stop for a ledger it cannot read, and this run never writes the ledger, so" | "states no stop for a ledger it cannot read, and this run creates none, so" |
  | Phase 11, the clause on `/prd-ground` | "which this run never writes, so no handoff of this run's can hold it up and there is no wait to state." | "which this run writes only where it set a row, when that option carries `<merge-clause>`; on any other run no handoff of this run's can hold it up and there is no wait to state." |
  | Final report | "which this run never modifies, exactly per" | "so before any row this run set, which it names beside the line, exactly per" |
  | the same | "`/brd-interview` never changes a ledger disposition — the line simply reports where allocation stands." | "The line reports where allocation stood on the default branch; a row this run set counts once its handoff lands." |
  | `coverage-ledger-format.md` §3 | "save the `covered-here` `commands/brd-reconcile.md` puts back (below), a value that walk wrote:" | "save the `covered-here` `commands/brd-reconcile.md` puts back, a value that walk wrote, and the one `commands/brd-interview.md` sets (both below):" |
  | the same | "**A row a slice's ledger reads `rejected` is never rewritten, save by one put-back.** No command reverses a `rejected` disposition there:" | "**A row a slice's ledger reads `rejected` is never rewritten, save by a put-back and by the team's own answer.** No other command reverses a `rejected` disposition there:" |
  | the same | "whatever the answer. **The one exception** is" | "whatever the answer. **The first exception** is" |

  That paragraph of §3 then ends: "**The second is `commands/brd-interview.md`'s**: where the customer asks for a requirement whose row reads `rejected`, `superseded-by` or `deferred-to`, and the team decides to build it, that run's *Handoff* sets the row to `covered-here`. It allocates nothing anew, since the slice claims the row already." The page says what the question says, and that the row lands in one pull request with the decision.
- [ ] **Step 6: Run**, on the example slice after WANTED: the call with `--expect 'rejected: [DEF#7]'` prints `"after": {"covered-here": 4}` and exits 0, and `diff -U0 HEAD` shows that row's two lines and no other; again, exit 3 and `nothing was written` (run on 2026-12-24). `/create-prd`'s command for the built ids, after a commit, prints `[BR#3]` too.
- [ ] **Step 7: Trace:**

  | State | Must happen |
  |---|---|
  | WANTED, *Build it* | the record names `[VD#3]` and the row; the ledger reads `covered-here`; both in one pull request |
  | the next run after it | `[CG#3]`, an amendment no question carries, raises its question; `[DEF#7]` too, where it is open and nobody has asked it; one the customer's own answer settled is asked about no more |
  | the session dies after the record, before the row; run again, resumed or not | Phase 10 makes the write; the ledger is in that run's pull request |
  | it dies after the row, before the handoff | the next run finds the row set, writes nothing, and hands the ledger off |
  | the handoff is declined | the row stands uncommitted; `/brd-reconcile`'s own gate names the ledger; the next interview run hands it off |
  | the customer dropped it meanwhile, the row `rejected: ACME-80-01/[CD#3]` | `<old>` differs: nothing written; `[VD#3]` is superseded by that word (Task 9) |
  | somebody's uncommitted edit of another row | nothing written; the call printed |
  | `/brd-reconcile` moved another row on this branch and committed it, unmerged | written: `HEAD` holds that move already |
  | `superseded-by: [BR#1]`; `deferred-to: ACME-80-01` | set; `[BR#1]` untouched |
  | *Build it*, then taken back by a later *Still not built* | `[VD#3]` reads `superseded`: no later run sets the row from its line |
  | a specs tree that is no git repository | the call made, nothing tested, since no ref holds the file |
- [ ] **Step 8: Counts to 0:** "is never rewritten, save by one put-back" 1; "and this run never writes the ledger" 1; "`/brd-interview` never changes a ledger disposition" 1; "of what this run reads and never writes, before anything reads them" 1; "A row a person puts back to `covered-here` is live" 1. **Checks, then commit**: `feat(brd-interview): deciding to build a requirement after all sets its ledger row`.

### Task 12: The package gives the customer our answer

**Files:** Modify `plugins/product-workflows/commands/brd-package.md`: Phase 0 step 7a; Phase 3's `settled`; *Part 6 — Review scope*; *Part 7*, the table of parts and *Seven more sub-headings are fixed*; the Final report. `agents/brd-package-reviewer.md`, class 5. `references/bundle-packaging.md` §7.2. The page.

**Interfaces:**
- Consumes: the round records' `- **Answers the customer:**` lines, and their `[VD#n]`.
- Produces: `We will still not build it:` in part 6, which Tasks 8 and 9 read; the sub-heading `### 7.<n> Findings you disputed, and our answer`.

- [ ] **Step 1: Before shipping.** Step 7a's title becomes "**Ask before shipping what the team has still to answer.**" "Only where the folder holds `code-defect-log.md`." becomes "A flagged code defect, only where the folder holds `code-defect-log.md`; and two things this slice's own records and register say, whether it does or not: a finding the customer's review disputes and nothing has answered (`${CLAUDE_PLUGIN_ROOT}/references/code-defect-log-format.md` §7), and a requirement they want and we do not build whose latest word no counted round record answers (*Part 6 — Review scope*)." The printed list gains `[CG#n] — <record> › <their words>` and `[BR#n] — <their words>`. The array's first option reads "Stop — answer them first with /product-workflows:brd-interview <BRD-KEY> (Recommended)", and the message "`BRD_PACKAGE_FLAGGED_DEFECTS: <BRD-KEY> holds <n> point(s) that a reconciliation left for the team and no interview round has answered — run '/product-workflows:brd-interview <BRD-KEY>', which opens a round for them where every round is closed, merge its handoff, then re-run this command.`" The Final report's *Flagged code defects shipped* line becomes `Shipped unanswered: <each>`. In `BRD_PACKAGE_RECONCILIATION_UNREADABLE`, "<BRD-KEY>'s code-defect flags cannot be decided" becomes "what a reconciliation left for the team on <BRD-KEY> cannot be decided". `BRD_PACKAGE_ROUNDS_NOT_ON_MAIN` keeps its words, both times: a round that answers one of the new kinds writes a `[VD#n]`, so step 7 gates it, and only a round that answered code-defect flags alone reaches that message.
- [ ] **Step 2: Part 6.** In *A requirement they want and we do not build waits for our answer*, after "asks for it to be built, as the inventory words it or as they correct it": ", and no counted round record answers it". "**This command asks nobody for that answer.** Which row is built is a person's call, and `/product-workflows:brd-reconcile` names it as one (*what still needs a human*). Once the row reads `covered-here`, set by a person or put back, the requirement is in scope" becomes "**`/product-workflows:brd-interview` puts it to the team.** Once the row reads `covered-here` the requirement is in scope". Then:

  > **Once we have answered `still not built`, it is put to them with our reason, and they are asked for their word**, in the scope statement, each on a line of its own, as one this package will not build: `[BR#6] — you asked for this on 12 October 2026: "<their words>". We will still not build it: <our reason>`, and beneath it one fixed line: *This is what we have decided, and the requirements document (PRD) for this part waits for your word on it. In your section 4, write* `confirmed` *if you agree that it is not built, or* `corrected` *if you still want it, and why.* The answer is the `[VD#n]` of the last counted round-record question whose `- **Answers the customer:**` line names their latest word, and our reason is what its `argumentation` says. No question stands beside it. Each package says so until they have answered: their silence is no agreement. One answered `build it` whose row does not read `covered-here` yet still waits, and the Final report names the row.

  `customer-review-schema.md` needs no change: its pre-fill rule already has the reviewer's agent ask about a requirement the package will not build on its own, never as a `confirmed` in the table it proposes.
- [ ] **Step 3: `settled`, the Final report and the reviewer.** Each requirement put so is no entry of `settled`. The Final report's "to build it, a person sets its row in `coverage-ledger.md` to `covered-here` and lands it; where the team will not, they tell the customer, whose agreement in the next review settles it" becomes "`/product-workflows:brd-interview` puts it to the team". Class 5 of the reviewer gains: "The same holds of a `[VD#n]` that answers a requirement they asked for with `still not built`, and of one that reads `the finding stands`: that they asked, or disputed it, is no finding, and a reason that does not answer what they wrote is one."
- [ ] **Step 4: The page.** *No code-defect flag shipped unasked* takes the three kinds. *Part 6 asks nothing …*: from "Where you will build one, run the command that" to "names it as waiting until they agree." becomes: the next `/brd-interview` round asks you; built, it is in scope in the next package, as they asked; still not built, the next package gives them your reason and asks for their word in section 4.
- [ ] **Step 5: Disputed findings.** In part 7, after the list of decisions they did not accept:

  > **A finding they disputed, and we have answered, is told to them once**, under `### 7.<n> Findings you disputed, and our answer`, left out where there is none: each `[CG#n]` or `[DG#n]` an `- **Answers the customer:**` line of a counted round record names, whose question's `[VD#n]` reads `decided` and is not among those decisions, and that no pass of this slice's reconciliation records is over a review of a package whose prompt lists it there with that answer. One item each, opening with the finding's id: `[CG#4] — you disputed this on 12 October 2026: "<their words>". We hold to it: <our reason>`, or `… You are right: <what holds instead>.`, with `What rested on it is decided again.` where the answer reopened a record. The list closes on one fixed line: *Nothing is asked of you here. Where you still disagree, say so by its id, in your section 5, or 6 for a design finding.*

  Their words go through *Check their words before they are rendered*. "**Seven more sub-headings are fixed, and rule 9 compares none of them**" becomes "**Eight more sub-headings are fixed, and rule 9 compares none of them**", naming it; the table's row 7 and `bundle-packaging.md` §7.2's bullet on lists no relation checks name it; the page's row 7 says it in a clause.
- [ ] **Step 6: Run**, in a scratch bundle of the example slice: `bundle-scan.py tokens` over part 6's new lines, part 7's two items and the fixed lines: `"groups":[]` (run on 2026-12-24); `citations` over the register, the inventory and the prompt: nothing `dead`; `sets`: exit 0, the new sub-heading compared with nothing.
- [ ] **Step 7: Trace:**

  | State | Must happen |
  |---|---|
  | WANTED, unanswered | asked in Phase 0; *Ship anyway* → waiting for our answer, as today |
  | WANTED, `still not built` | the line with our reason; section 4 asked for a row; on neither list |
  | they agree in the review | *Requirements you have already settled*, "not built, as you agreed" |
  | they say nothing | the same two lines in the next package |
  | they answer `corrected`, "we need them for the launch" | the next round asks the team with that word; the package after it gives the answer then on file |
  | agreed, wanted again, `still not built` again | the line with their latest words and date, and the new reason |
  | `build it`, the row set | "in scope, as you asked on 12 October 2026" |
  | `build it`, the row still `rejected` | waiting; the row named in the report |
  | `[CG#2]` flagged, unanswered | asked in Phase 0; nothing of it in the prompt |
  | `[CG#2]` answered, the first package since; the second, after their review of the first | listed; not listed |
  | a bundle of the 12th built and never sent, a package on the 13th | the item in both: no pass is over a review of the first |
  | the session dies after the bundle is in place, before the handoff | as a bundle never sent: the next date's package holds the same lines |
  | `[CG#2]` answered *the customer is right*, nothing resting on it | the first sentence alone |
  | `[VD#3]`, `the finding stands`, rejected in section 6 and decided again | among the decisions they did not accept, as any, and not here too |
  | an answered flag whose round record is not on the default branch | stops at step 7: the register names that round |
- [ ] **Step 8: Counts to 0:** "This command asks nobody for that answer." 1; "holds <n> flag(s) a reconciliation raised that no interview round has answered" 1; "Flagged code defects shipped" 3; "Seven more sub-headings are fixed" 1; "code-defect flags cannot be decided" 1. **Checks**, `check-docs.sh --root .` among them, **then commit**: `feat(brd-package): the customer is given our answer to what they asked for or disputed`.

### Task 13: What the authoring commands make of these answers

**Files:** Modify `plugins/product-workflows/commands/create-prd.md`, `create-ard.md`, `specify.md` (rule 2 of the three guarantees; *What happens when the grill surfaces a genuine contradiction*; the register's partition); `commands/update-prd.md` (Phase 2, *Grounding consumption*); `commands/brd-interview.md` (the Final report's count); `agents/prd-reviewer.md`; `commands/brd-split.md` (*That report is advisory*) and its page; `references/coverage-ledger-format.md` §3.2 (*The receiver has not been interviewed*); `commands/brd-reconcile.md` (five places) and its page; `docs/reference/references.md`. And, for Step 5: `commands/prd-ground.md` Phase 6; `commands/update-spec.md` Phase 2, *Upstream*; `create-ard.md`'s size test; the pages `docs/commands/create-prd.md`, `create-ard.md` and `specify.md`; `plugins/workflows-core/references/phase-handoff.md` and its generated `reference-parts/phase-handoff/require-on-main.md`; `plugins/workflows-core/skills/specs-git/stops-missing.md`.

**Interfaces:** Consumes Task 7's pairs and third cause.

- [ ] **Step 1: The causes, without a number.**

  | Phrase (count) | Reads now |
  |---|---|
  | "This run cannot satisfy either cause that would license a reopening." (3) | "This run can satisfy no cause that would license a reopening." |
  | "§4 admits exactly two, and `/create-prd` produces neither" (`create-prd`) | "§4 names the causes, and `/create-prd` produces none of them", its reasons as they stand, and "it takes no challenge of a finding, which `/product-workflows:brd-interview` puts to the team"; "A grill answer is neither of the two" becomes "A grill answer is none of them" |
  | "§4 admits exactly two — a new grounding finding, or an incoming customer decision — and this command produces neither" (`create-ard`, `specify`) | "§4 names them — a new grounding finding, a customer decision, a customer's challenge the team has taken — and this command produces none" |
  | "are exactly … §4's two causes rather than a third …" (3) | "are §4's own causes and none invented here" |
  | "§4 admits exactly two causes for reopening a decision, a new grounding finding or an incoming customer decision, and … is neither" (`brd-split`, `coverage-ledger-format`) | "§4 names the only causes for reopening a decision, and … is none of them" |
  | "§4's two admitted causes — a new grounding finding, or a later incoming customer decision that contradicts or constrains it —" (1), "as one of its two causes" (1), "§4's two reopening causes" (2), "is exactly one of the two causes §4 admits" (1), in `brd-reconcile` | "§4's causes — a new grounding finding, a later incoming customer decision that contradicts or constrains it, or a customer's challenge the team has taken —", "as one of its causes", "§4's reopening causes", "is one of the causes §4 admits" |
  | "neither of the two causes that may reopen a decision", "(the two causes for reopening a decision, which is why" (`docs/commands/brd-split.md`); "the two causes that may reopen anything", "the two causes that may reopen a decision", "the two reopening causes" (`docs/commands/brd-reconcile.md`); "the two causes that may reopen a decision" (`docs/reference/references.md`) | "none of the causes that may reopen a decision", "(the causes for reopening a decision, which is why"; "the causes that may reopen anything", "the causes that may reopen a decision", "the reopening causes"; "the causes that may reopen a decision" |
- [ ] **Step 2: The partition**, in each of the three commands, after the rule on a `decided` record: "One whose `chosen` is `the finding stands` or `still not built` (`${CLAUDE_PLUGIN_ROOT}/references/decision-register-format.md` §1) decides nothing to build: it is read for context, and is no input, no `[AD#N]` and no entry in a list of what is unconsumed." In `create-ard.md` and `specify.md`, where the findings are read: "A finding that a `decided` `[VD#n]` of any altitude says does not hold, by a `statement` that opens `Finding [CG#n] does not hold`, is cited only with what that record says holds instead; so is the one that replaced it, while it reads the same."

  Two commands keep such lists of their own. `update-prd.md`: in *Grounding consumption*, "add every `decided` `product` record still `consumed_by: none`," (Task 5) becomes "add every `decided` `product` record still `consumed_by: none`, less each whose `chosen` is `still not built`,"; in Phase 2's second difference (Task 3), "that the PRD neither states nor names;" becomes "that the PRD neither states nor names, save our answer `still not built` to a requirement this slice does not build;". `brd-interview.md`: "the count of decisions and assumptions still `consumed_by: none` (`decision-register-format.md` §1);" becomes "the count of decisions and assumptions still `consumed_by: none` (`decision-register-format.md` §1), less each `[VD#n]` that reads `the finding stands` or `still not built`;".
- [ ] **Step 3: `/create-prd`'s line on a requirement it does not build.** "or else as open, because the ledger reads the row as not built and a person settles that" becomes "or else as open, because the ledger reads the row as not built: with the `[VD#n]` that answers them where the team has decided that it is still not, as waiting for its row where they have decided to build it and the row does not say so yet, else as waiting for the team".
- [ ] **Step 4: `prd-reviewer.md`.** After "It asks for nothing here, so a PRD silent on it passes: …": "Nor does our own answer to such a word, a `[VD#n]` whose `options_considered` is `build it` / `still not built` and which reads `still not built`, where the PRD does not build the requirement."
- [ ] **Step 5: What the review of Tasks 7 to 12 found besides** (`$F/fix/BC4-review.md`, *Task 13*; the first row by the builder). Every old phrase was counted on fdae6cbfe, whitespace collapsed, and stands once in each file named.

  | Where | Stands today | Reads then |
  |---|---|---|
  | `commands/create-prd.md`, Phase 0, the not-eligible stop | "so nothing in this plugin turns a `deferred-to` row into a `covered-here` one. Un-deferring a requirement is a decision the operator takes with the customer, not a command" | "so one command alone turns a settled row into a `covered-here` one, and only on the customer's word: `/product-workflows:brd-interview`, where their latest decision asks to have the requirement built and the team answers `build it`. Name it there. Un-deferring a requirement they have not asked for is a decision the operator takes with the customer, not a command" |
  | `docs/commands/create-prd.md` | "nothing in the plugin turns a deferred row into a covered one" | "only [`/brd-interview`](brd-interview.md) turns a deferred row into a covered one, where your customer's latest decision asks for the requirement and your team answers *build it*" |
  | the same page | "un-deferring one of these rows stays a decision taken with the customer, not a command" | "un-deferring one of these rows starts from the customer's word, never from a command" |
  | `commands/create-ard.md` and `commands/specify.md`, the message of the not-eligible stop | "No command is named, because none applies: nothing in this plugin moves a `deferred-to`, `rejected` or `superseded-by` row back to `unallocated`, and un-deferring a requirement is a decision taken with the customer, not a command." | "Nothing in this plugin moves a `deferred-to`, `rejected` or `superseded-by` row back to `unallocated`. Where the customer's latest decision asks to have one of these built, '/product-workflows:brd-interview <SLICE-KEY>' puts it to the team; where none does, no command applies, since un-deferring a requirement is a decision taken with the customer." |
  | `docs/commands/create-ard.md` and `docs/commands/specify.md` | "since no command moves a settled row back to `unallocated` and building a deferred requirement is a decision taken with the customer." | the same, then "Where their latest decision asks for it, [`/brd-interview`](brd-interview.md) puts it to your team." |
  | `phase-handoff.md` and `stops-missing.md`, in `workflows-core` | "and that none applies, since no command moves a slice's row back to `unallocated` and un-deferring a requirement is a decision taken with the customer;" | "and that none applies, since no command moves a slice's row back to `unallocated` and un-deferring a requirement is a decision taken with the customer, save where their latest decision asks to have it built, which `/product-workflows:brd-interview` on the slice puts to the team;" — then `reference-parts.py generate` |
  | `commands/prd-ground.md`, Phase 6, after "Each of the two is judged as any other." | | "**Nor does a `[VD#n]` that answers the customer on a finding, or with `still not built`** (`${CLAUDE_PLUGIN_ROOT}/references/decision-register-format.md` §1), **determine anything**: it decides nothing to build, so a finding that took `will-change` from it would wait for a shipping that never comes." **The maintainer is told: the design keeps this command unchanged.** Its page keeps the sentence that the run reads no challenge, which stays true |
  | `commands/update-spec.md`, Phase 2, *Upstream*, before "A record at another altitude in both copies is the PRD's or the ARD's to revise," | | "A register record that answers the customer with `the finding stands` (`${CLAUDE_PLUGIN_ROOT}/references/decision-register-format.md` §1) is carried nowhere where it is new, since it asks nothing of the specification, and is carried where the baseline's copy read `the customer is right`, which the specification may cite." |
  | `commands/create-ard.md`, the size test | "at most three architecture-altitude `decided` records;" and "the number of architecture-altitude `decided` records in `decisions.md`," | "at most three architecture-altitude `decided` records, one that reads `the finding stands` not counted;" and "the number of architecture-altitude `decided` records in `decisions.md`, counted so," |

  The same thought stands about a **root** in `create-prd.md`, `create-ard.md`, `specify.md` and `epics.md` ("no command decides otherwise, because un-deferring a requirement is a decision taken with the customer"). It stays: a root is never interviewed. So does `brd-reconcile.md`'s, which is reached only where the customer asks for nothing.
- [ ] **Step 6: Trace:**

  | State | Must happen |
  |---|---|
  | `[VD#3]` `the finding stands`, `architecture`; `/create-ard` | no `[AD#n]`; not listed as unconsumed |
  | `[VD#3]` `the customer is right`, "hourly"; `[VD#2]` decided again | the ARD cites `[CG#2]` with "hourly", and `[VD#2]` as it now reads |
  | `[VD#3]` `still not built`, the customer agreed (`[CD#3]`); `/create-prd` | the PRD silent on `[BR#3]`: no `MAJOR`, no `BLOCKER` |
  | the same, not agreed; `/create-prd` typed by hand | one open-question line, its ids `[BR#3]`, `[CD#2]`, `[VD#3]` last |
  | the same, not agreed; `/update-prd` on a PRD that is silent on `[BR#3]` | `[CD#2]` a difference, so the same open-question line, asked about nowhere; `[VD#3]` in no list of what is unconsumed |
  | agreed; `/update-prd` | no difference: `[CD#3]` asks for nothing, and `[VD#3]` is none |
  | `[VD#3]` `build it`, the call printed and not yet run; `/create-prd` | stopped by nothing; `[BR#3]` in an open-question line, as waiting for its row |
  | `[VD#3]` `build it`, the row set | `[BR#3]` among the rows, as any; `[VD#3]` marked by the PRD that builds it |
  | a prerequisite's register holds `Finding [CG#2] does not hold; the job runs hourly`; a dependent's finding rests on that job; `/prd-ground` on the dependent | the finding stays `current`; one an earlier pass set to `will-change` for that record moves back |
  | no row `covered-here`, `[CD#8]` asks to have the deferred `[BR#6]` built; `/create-prd`, `/create-ard` and `/specify` | each stops and names `/product-workflows:brd-interview <SLICE-KEY>`; without `[CD#8]`, each names no command |
  | a new `implementation` record reads `the finding stands`; `/update-spec` | carried nowhere; re-decided from *the customer is right*, carried |
  | four architecture-altitude records, one of them `the finding stands`; `/create-ard` | three count, so the item can still be small |
- [ ] **Step 7: Counts to 0:** the old phrases of Step 5's table that have a new reading; "§4 admits exactly two" 5; "§4's two causes" 3; "This run cannot satisfy either cause" 3; "§4's two admitted causes" 1; "as one of its two causes" 1; "two reopening causes" 3; "neither of the two causes that may reopen a decision" 1; "the two causes that may reopen anything" 1; "the two causes that may reopen a decision" 3, one of them inside "neither of …"; "the two causes for reopening a decision" 1; "is exactly one of the two causes §4 admits" 1. **Checks**, `check-docs.sh --root .` and `k_gate_nonstop_print` among them, **then commit**: `fix(product-workflows): the causes that reopen a decision, and what the PRD, the ARD and the specification take from our answers`.

### Task 14: The lane, the overview pages and the rules

**Files:** Modify `plugins/workflows-core/references/next-phase-offer.md` (BRD lane: `/brd-reconcile`'s *Re-entry* and *The three are offered only …*) and the generated `brd.md`; `plugins/workflows-core/references/escalation-rules.md`, *Closed-vocabulary pickers must normalise the free-text answer*, and the generated `pickers.md`; `docs/brd-workflow.md`, `docs/workflow.md`, `docs/reference/references.md` (the rows of the register and of the code-defect log, less the words Task 13 changed), `docs/reference/agents.md` (the reader, if its line names `standing`); `.claude/rules/brd-route.md` (the `/brd-interview`, `/brd-package` and `/brd-reconcile` lines), `.claude/rules/brd-route-interview.md`.

- [ ] **Step 1: The lane.** *Re-entry*: "where a decision reads `reopened`, or a code defect is flagged and no round has answered it" becomes "where a decision reads `reopened`, a code defect or a finding is flagged and no round has answered it, or the customer's latest decision asks for a requirement the ledger does not build and no round has answered that". "where the review challenged a code or a design finding" stays for `/prd-ground`, named as the run before that round. In the list of what holds the three, "the review challenged a code or a design finding" becomes "a finding their review disputes is unanswered", with the derivation matrix beside it.

  **The closed list of closed pickers** in `escalation-rules.md`. Task 10's pair is one, and that section says of itself "This list is closed". A thirteenth row: "| the two pairs that answer the customer | `the finding stands` / `the customer is right`, and `build it` / `still not built`, or the deferral every `[V]` offers; what holds instead and the reason are the answer's text, never a third value | `/product-workflows:brd-interview`, *What the customer left for us to answer* |". "on one of the twelve arrays below", "**The twelve:**" and "on these twelve, is normalised" become *thirteen*; "eight other rows falsify that weaker property" becomes "nine other rows …"; "Rows 1, 2, 4, 9 and 12 write into `decisions.md`" becomes "Rows 1, 2, 4, 9, 12 and 13 write into `decisions.md`".
- [ ] **Step 2: The pages.** `brd-workflow.md`: what `/brd-reconcile` flags, what the next round asks, what the next package says, and the causes that hold the PRD, in Task 8's words; "A decision of yours they rejected is taken again in `/brd-interview` …" gains one sentence on a disputed finding and on a requirement they still want. `workflow.md`: the paragraph on the three re-entry edges. The labels of the two diagrams stay true: the edge to `/prd-ground` is the first of the two runs.
- [ ] **Step 3: The rules.** The three map lines, a clause each. `brd-route-interview.md`: the new source is no difference between the round choice and the rounds gate, since its question is an ordinary `[V]` once raised.
- [ ] **Step 4: Sweep the subject**, not the wording, over the counted scope, each hit read against Tasks 7 to 13: `upheld`, `disput`, `challeng`, `flag answered`, `waiting for our answer`, `a person`, `still not`, `two causes`, `either cause`, `neither cause`, `covered-here`, `silence`. The page `docs/commands/prd-ground.md` stays as it is where it says that the run reads no challenge.
- [ ] **Step 5: Checks**, `check-docs.sh --root .` among them, **then commit**: `docs(brd-route): who answers a disputed finding and a requirement the customer still wants`.

### Batch 4 gate (the controller)

- [ ] As batch 3's: merge `origin/main`, the whole chain, exit 0.
- [ ] One walk on paper over three packages, on the example slice after WANTED with `[CG#2]` disputed: reconcile, interview, package, reconcile, `/create-prd`, against the shipped text alone; once with *still not built* and agreement, once with *build it*, once with *the customer is right*. Nothing is asked twice, nothing is held for ever that a named run settles, and each hold names that run.
- [ ] A reviewer reads Phases 2 to 4 and 9 of `brd-interview.md` and Phases 3 to 6, 12 and 14 of `brd-reconcile.md` whole, not the diff.

### Task 15: The release files of batch 4

**Files:** as Task 6.

- [ ] **Step 1: Versions.** A minor of `product-workflows`, a patch of `workflows-core`; the numbers are the controller's.
- [ ] **Step 2: Changelog**, in a user's words. `$F/fix/BC4-report.md`, *Review*, words these lines, and the live tests of Step 5, as they stand after the review; where the two differ, the report stands:
  - **`/brd-interview` puts to you each finding your customer disputes**, with their words: it stands, and why, or they are right, and every decision that rested on it is taken again (P6-4).
  - **It also puts to you each requirement you turned down and they still want**: build it, or still not, with your reason. Building it sets its row in the coverage ledger, without `/brd-split`'s walk, and the question says what that leaves unchecked. You can take a *still not* back with `--round <N>`.
  - The next `/brd-package` gives the customer your reason and asks for their word, and gives them once your answer on each finding they disputed. It asks you before it ships anything still unanswered.
  - **The PRD waits until the customer answers.** One word, `confirmed`, on a requirement your package says you will not build ends the matter; silence does not. After two packages without an answer the run prints the command to go on without it.
  - `/brd-reconcile` no longer asks you whether a grounding run upheld a disputed finding, and prints no ledger command: the interview does both.
- [ ] **Step 3: The coupling bullet.** Install both together, on every machine that shares a specs repository. It says what each of these does; read each off the older release's texts before writing it:

  | The older side, beside this release | What happens |
  |---|---|
  | `/brd-interview`, after a newer `/brd-reconcile` | it does not know the flag on a finding, nor the second kind: the PRD stays held until that machine is updated |
  | `/brd-reconcile`, over a slice where our answer reads `still not built` | prints the ledger command as before, and takes a `confirmed` for no decision; a person who pastes it builds what the team said it would not |
  | `/brd-reconcile`, run again over a review this release flagged | may ask whether a grounding pass upheld the finding; its `- **Upheld:**` line answers the flag |
  | `/brd-package` | goes on listing an answered requirement as waiting, and asks the customer for nothing |
  | `/create-ard`, `/specify` | can write a decision for `the finding stands`, and list it as unconsumed |
  | `/update-prd` of before batch 3 | keeps the inventory in the PRD's record, and checks nothing against it |
  | `workflows-core` | nothing stops: the lane and the list of closed pickers do not name the new question |
- [ ] **Step 4: `to-fix.md`.** BRD-CARRY-LATER goes, with what the reviews leave. One entry comes, found while this plan was written: REJECTION-STILL-ASKED — where the customer asked for a rejected requirement in section 4 and left the held question about its rejection unanswered, and the team then builds it, the next package still puts that question. A person who sets the row by hand meets the same today. Minor. DROPPED-ROW-GROUND and DELIVERY-DROP-KEEPS-MARK stay: neither is touched.
- [ ] **Step 5: Live tests.** DISPUTE-STANDS: a review that disputes a finding; ground again, answer that it stands: expect the customer's words beside the finding, no recommendation, the PRD offered after it, and the next package to say why. Do it once on a slice with a finished ARD: that document then reads as behind, by one decision that asks nothing of it; look at whether that misleads. Type half an answer once: expect it read as one of the two, or asked once more. DISPUTE-TAKEN: answer that they are right: expect the decision that rested on it asked in the next round, and the ARD to cite the finding with what holds instead. STILL-NOT: expect your reason in the package, and beneath it the line that asks for the customer's word. Say nothing in the first review: expect the PRD still held. Let the customer mark it `confirmed` in the second: expect the hold to end and package 3 to list it as agreed. On another slice say nothing twice: expect the command to go on by hand. Take one back with `--round`: expect the question again and the row set. BUILD-IT: expect one pull request with the decision and the row, and the requirement in the PRD. In WANTED-AFTER-ALL, "one filled-in command. Paste it, in zsh once: …" becomes the interview's question.
- [ ] **Step 6: Gates as the batch's, then commit**: `release: product-workflows <v>, workflows-core <v>`. The verification record is written last.

---

## Self-review

**The design, line by line.**

| Design | Where |
|---|---|
| Rule 1, point 4: the inventory in the record; `/update-prd` reads and checks the same way | 1, 2; 3, 4 |
| A1, an older PRD's lines come with its next update after batch 3 | 4 (Step 2), 6 (Step 5, UPDATE-OLD) |
| A1, lineage: the kind table holds the row | 1 (Step 1) |
| Question 8, the marks | 5 |
| A5, batch 3's row: `update-prd` and page; `create-prd` Phase 5; `document-lineage`, `prd-format` | 3 to 5; 2; 1 |
| A4, the flag on a finding; every other hit names none; once for a review | 7, 8 |
| A4, the round: the words beside the finding or the one that replaced it; the two answers; which records reopen; the third cause; the review by its date | 7, 10 |
| A4, `/prd-ground` first, no gate, blind | 8 (Step 1); `/prd-ground` reads no challenge, and takes one sentence on a prerequisite's answers (13, Step 5) |
| A5, batch 4's row, `create-prd`'s "admits exactly two" among it | 7, 8, 10, 12, 13 |
| `to-fix.md`, batch 3: the pull request; the accepted cuts | 4 (Steps 6, 7) |
| `to-fix.md`, batch 4: build it or still not, the reason, `/brd-package`, `/create-prd`, `standing` and `confirmed` | 10; 12; 13; 9 |
| The maintainer's three answers: the row; the finding told once; the hold and the word asked for | 11; 12 (Step 5); 8 (Step 4), 12 (Step 2) |
| A5's last row: pages, rules, coupling | 5, 6, 14, 15 |

**The scenarios that must have a trace.**

| Scenario | Where |
|---|---|
| A second review adds a missing requirement, alone and with a drop and a correction | 3, 4, 5 (LEFT-OUT) |
| A decision taken back twice | 3, 4 (a correction); 9, 10 (still not, agreed, wanted again) |
| The team takes back its own `still not built`, or its `build it` | 10 (Step 7 and its two rows); 11 |
| A cut-off run | `/create-prd` 2; `/update-prd` 3, 4, 5; `/brd-reconcile` 8; `/brd-interview` 10, 11; `/brd-package` 12 |
| Two machines on different releases | 8 (the review reconciled by 3.112.2 on a second machine), 15 (Step 3's table) |

**Steps that decide nothing.** None: each text step gives the old words and the new ones; the page steps give what the page must say, from the text of the same task. No step waits for an answer.

**Names.** The label `- **Answers the customer:**`, the source *What the customer left for us to answer*, the pairs, `- **Row:**`, `We will still not build it:`, `Findings you disputed, and our answer`, `: not allocated yet — ` and `: put off at the review, ` are written the same in each task that uses them. **built**, **not allocated**, **not built**, *difference* and *cut that stands* are Task 3's, and Task 4 uses no others. Every record of either pair holds `evidence: []`: Task 7 fixes it, and no trace or run of a later task says otherwise.

**What was run, and what was only read.** Every old phrase quoted here was counted by a script on `d6390b96a`, whitespace collapsed, and again on `bbfaca408`, the lane beside this one: each stands as often as said. Run in scratch on 2026-12-24, on this tree's scripts: the example slice; the lineage check after TEN-STARS and GIVEN, after a row was taken away, after a defect was listed on one, after the source's name changed and after a mark; the command for the built ids; the search for a cut; `changes` before and after a commit; `diff -U0` over a mark alone and over a row set alone; the split of a hit line; the ledger write and its refusal; the altitude filter on the two pairs; the two new open-question lines through `proposal-record.py`; the package's two new parts and the register's new texts through `bundle-scan.py tokens`. Task 1's test, which passes, and its break. No agent and no live run. `brd-interview.md`, `brd-reconcile.md` and `update-prd.md` were read whole for this revision; `create-prd.md`, `brd-package.md` and the references at the passages named and their neighbours. `prd-ground.md` was not read for this revision; the sentence Task 13 adds to its Phase 6 comes from the review of Tasks 7 to 12.
