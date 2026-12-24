# Verification record: `/update-prd` checks a slice's PRD

**Releases:** `product-workflows` 3.115.0, `workflows-core` 1.151.0. **What:** batch 3 of the design that carries a customer's corrections and requirements into the PRD (`docs/superpowers/specs/2026-12-24-brd-carry-design.md`), Tasks 1 to 6 of `docs/superpowers/plans/2026-12-24-brd-carry-batch3-4.md`; finding P7-10 of the full review. **Branch:** `feat/brd-carry-34`. Written on 2026-12-24. Section 1 is the tree at `5d06896be`, the last join with `main`, with the release files in; the checks of section 2 ran on it with this record as it stands.

## 1. The tree, at `5d06896be`

- **V1.** On `main` at `be4b08395`: 16 commits, 4 of them merges; 43 files, 1,231 insertions, 126 deletions. The plan of batches 3 and 4, most of the insertions, and this record are the two files added. None was removed or renamed.
- **V2.** One script changed, `lineage.py`, by two test cases and no other line.
- **V3.** `specs-repo-git.md` and `phase-handoff.md` are as on `main`. No line this branch adds outside this record reads `origin`'s address: `git diff be4b08395 5d06896be -- ':!docs/superpowers/verification' | grep '^+' | grep -c 'get-url\|remote\.origin'` prints 0.
- **V4.** Twenty-one phrases that said what `/update-prd` does not read or check, or that the plan retires for another reason, stand nowhere over `plugins/`, `README.md`, `CLAUDE.md`, `.claude/rules/` and `docs/maintainers/`, whitespace collapsed, changelogs left out.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The eight gates | 8 of 8, `check-docs.sh` by its 27 parts, side by side |
| `lineage.py --selftest`, plain and with names that differ only in case refused, as on macOS | 126 of 126, both |
| The lines added since `main`, searched for names, addresses and home paths | nothing |
| `specs-git.py --selftest --group skill`, which holds sentences of `brd-reconcile.md` | 168 checks, pass |
| `run-shipped.py --check`, `mutants.py --check`, `check-inline-python.py`, `origin_url_selftest.py` | 39 self-tests read; 825 mutants, 0 stale; 146 programs and 45 scripts; 28 commands on 560 URLs |
| The diagram gate, on a copy of the tree | 57 blocks parse |

The complete CI list, the self-tests no change touched among them, and the macOS run follow on the pull request.

## 3. How it was checked

- **The plan was reviewed twice before anything was built**: nine Important points in the first round; in the second, batch 3 to be built as written, with one small addition.
- **Built by one agent and reviewed by another.** 3 Important, 9 Minor, 3 Nits; all are in. A second look by the same reviewer found four Minor points more. A last reader, who had seen none of it, followed the demonstration from the customer's review to the updated PRD and said publish, with seven Minor points and five Nits. What they found is in, but for half of one Minor point and two Nits, which stand in `docs/superpowers/to-fix.md` (UPDATE-OFFERED-BESIDE, UPDATE-PRD-SCREENS).
- **The review's story, walked on a scratch slice with the shipped scripts.** A second review drops one requirement, corrects one, adds one and rejects a decision; the PRD was written as the command's words say. The lineage check then names nothing stale, and `/brd-proposal`'s own reader finds each requirement where it should. The second run finds that nothing moved, the run's own marks included.
- **What a person cut stays cut.** With a neighbouring requirement given and a note renewed beside the cut one, git's diff prints the unchanged row and that note, and the comparison the command now reads names the new requirement alone.
- **Three more states on that slice:** the customer drops what a person had cut; a requirement not allocated yet is rejected; a typed change departs from the customer's word. After each, the next run finds that nothing moved.
- **The marks:** a mark alone, a mark beside a hand edit, and another run's uncommitted decision, each told apart by the two git reads the command makes.
- **The new comparison case, broken four ways** — another altitude counted, the marks counted, no rows read, the notes counted: it fails each time.
- **The joins with `main`.** #320 brought the inventory's notes, which the comparison leaves out, and batch K10 a rule on files that stand: `/update-prd` writes the register's copy by it, run twice in bash with `noclobber` set.

## 4. What the checks found that the plan had not

- The run marks decisions after it has read them, so its own marks came back as news at the next update, and would have reopened every cut beside one.
- git's diff prints unchanged lines around a change, so a neighbour's requirement reopened a cut too. No diff text decides any more.
- In a run that cannot read the allocation, every story read as one whose requirement is not built, and so as one to withdraw.
- A typed change against the customer's word had three instructions that disagreed: the change was written, blocked, and taken back with no word to the person.
- `/brd-reconcile` named `/update-prd` with no word on the merge it needs, and the price of the slice as if its PRD held the review already.
- Every PRD there is would have been said, at its first update, to be written without the inventory. The record did not name it; the PRD was written from it since 3.111.0.
- A line that names a decision as open had no way out once the customer accepted it.

## 5. Not verified

- **No live run, and no agent has followed the new texts.** What the run asks, and what the review blocks, was traced by reading. `docs/superpowers/to-test-on-real-project.md` holds fourteen items; UPDATE-BEFORE-MERGE and UPDATE-ROWS are the demonstration's.
- **No host, no macOS, no zsh.** Of `specs-git.py`'s self-test one group ran, not the whole.
- **How many questions the first update of an old PRD takes** is not known (UPDATE-OLD), nor how long a run is: the last reader guesses 20 to 40 minutes, and four screens at the least.
- **The edits that answer the last two readers** were read by nobody but their author.
- **Known limits.** `/update-prd` reads which decision bears on which requirement by judgement, as `/create-prd` does: no field says it. A run that cannot read the allocation checks no requirement, and says so. Where the customer goes on refusing a decision and the slice has a PRD, nothing says how to go on (REFUSED-WITH-PRD in `to-fix.md`). Batch 4 of the design is to come (BRD-CARRY-LATER).
