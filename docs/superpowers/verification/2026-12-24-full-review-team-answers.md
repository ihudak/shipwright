# Verification record: what the customer disputes, or still wants, is answered by the team

**Releases:** `product-workflows` 3.116.0, `workflows-core` 1.153.0. **What:** batch 4 of the design that carries a customer's corrections and requirements into the PRD (`docs/superpowers/specs/2026-12-24-brd-carry-design.md`), Tasks 7 to 15 of `docs/superpowers/plans/2026-12-24-brd-carry-batch3-4.md`; finding P6-4 of the full review; and a fix of the status line. **Branch:** `feat/brd-carry-4`. Written on 2026-12-24. Section 1 is the tree at `5c6f92c55`, before the release files; the checks of section 2 ran with them and this record in.

## 1. The tree, at `5c6f92c55`

- **V1.** On `main` at `01a5130b8`: 24 commits, 5 of them merges; 47 files, 600 insertions, 586 deletions. No file was added, removed or renamed.
- **V2.** Two scripts of a plugin changed: `lineage.py`, with its table `lineage-kinds.json`, and `statusline-command.sh`. With them the status line's self-test.
- **V3.** `specs-repo-git.md` is as on `main`. `phase-handoff.md` and the copy of the same rule in `skills/specs-git/stops-missing.md` differ in one clause: a stop on a slice with nothing to build names `/brd-interview` where the customer asks for one of its requirements. No line this branch adds outside this record reads `origin`'s address: `git diff 01a5130b8 5c6f92c55 | grep '^+' | grep -c 'get-url\|remote\.origin'` prints 0.
- **V4.** The retired phrases of Tasks 8 to 13, such as `§4 admits exactly two` and `To build it, run this in your shell`, stand nowhere over `plugins/`, `README.md`, `CLAUDE.md`, `.claude/rules/` and `docs/maintainers/`, whitespace collapsed, changelogs left out.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The eight gates | 8 of 8, `check-docs.sh` by its 27 parts, side by side; one warning, on a rules file that is as on `main` (`workflows-core.md`, 82 characters over its 20,000) |
| `lineage.py --selftest`, plain and with names that differ only in case refused, as on macOS | 127 of 127, both |
| `statusline_selftest.sh` | 221 of 221 |
| The lines added since `main`, searched for names, addresses and home paths | nothing |
| `specs-git.py --selftest --group skill`, which holds sentences of `brd-reconcile.md` | 168 checks, pass |
| `run-shipped.py --check`, `mutants.py --check`, `check-inline-python.py`, `origin_url_selftest.py` | 40 self-tests read; 854 mutants, 0 stale; 146 programs and 46 scripts; 28 commands on 560 URLs |
| The diagram gate, on a copy of the tree | 58 blocks parse |

The complete CI list, the self-tests no change touched among them, and the macOS run follow on the pull request.

## 3. How it was checked

- **The plan was reviewed twice before anything was built**; the second look at batch 4 left five Minor edits, all in.
- **Built by one agent and reviewed by another, twice.** The first time seven Important findings, one more that arose with `main`, and ten Minor; the second time, with the authoring commands in, one Important and ten Minor. All are in.
- **A reader who had seen none of it read `/brd-interview` and `/brd-reconcile` whole**, 10,386 lines, and said publish, with five Minor points and two Nits; the same reader then read the last edits and said publish again, with two Minor points and three Nits. All are in.
- **Seven stories walked on a scratch slice**: a finding kept; a finding given up, and taken back; a requirement built after all; one still not built, met with silence, agreed to, and wanted again; an answer taken back with `--round`; a run cut off after the row was set; a handoff declined. The ledger writes, the git reads and the package's checks were run with the shipped scripts; what the runs ask and print was read.
- **The ledger row.** `split-rows.py` sets a rejected, a deferred and a replaced row, exit 0 each; the same call again refuses, exit 3. Beside a hand edit in the file the command holds the row back, by the two reads it makes.
- **The exception in the comparison**, for an answer that a finding stands: 19 checks, on which five changes to the rule and one to its table each fail. Run beside `main`'s script, the older one lists such an answer as news for the ARD and the specification, the newer one does not; both list the other three answers.
- **What an older release does beside this one** was read off `main`'s texts (`.claude/rules/plugin-updates-coupling.md`), the comparison run with both scripts.
- **The joins with `main`.** `/update-prd` was read from its first line to its last after the join with 3.115.0; the pages and the lane both sides touched, after each join.

## 4. What the checks found that the plan had not

- The customer writes `confirmed`, the word the package asks for, on a requirement that was put off and not rejected, and nothing took it as an answer: the PRD would have stayed on hold.
- Two reviews that dispute one finding asked the team twice, and one of the two flags stayed open for good.
- Where the new grounding run had agreed with the customer, *the finding stands* looked like the right answer, and the package would have told them the opposite.
- A section sign in the customer's own words stopped the package, and nobody could repair it.
- A ledger row could land without the decision behind it, after a run cut off or a handoff declined.
- The customer was to be told once, and the test compared words each run wrote anew: twice, in two forms.
- `/prd-ground` on another slice would have waited for an answer that builds nothing to ship.
- After the join with 3.115.0, one change typed against the ledger was asked about twice, and the PRD's line on a requirement the customer wants would have been taken out.
- `/update-prd` became the first step offered, while the page still said that nothing is recommended, and neither diagram drew it.

## 5. Not verified

- **No live run, and no agent has followed the new texts.** `docs/superpowers/to-test-on-real-project.md` holds eighteen items; DISPUTE-STANDS, DISPUTE-TAKEN, STILL-NOT and BUILD-IT are the demonstration's.
- **No customer has read the new parts of a package.**
- **No host, no macOS, no zsh.** Of `specs-git.py`'s self-test one group ran, not the whole.
- **The last edits**, those that answer the second look of the last reader and those of the two joins, were read by nobody but their author.
- **Known limits.** A question about a rejection that the customer left unanswered is put once more after the team has decided to build the requirement (REJECTION-STILL-ASKED in `docs/superpowers/to-fix.md`). A question set that an interrupted interview left uncommitted is handed off by no later run (INTERVIEW-LEFT-QUESTIONS).
