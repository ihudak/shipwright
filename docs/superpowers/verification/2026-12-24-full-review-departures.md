# Verification record: the full review, departures from an architecture rule and `/fix`'s question

**Releases:** `product-workflows` 3.112.0, `dev-workflows` 4.80.0, `workflows-core` 1.145.0. **Findings:** D3-2, D2-8 and D1-6 of `docs/superpowers/reviews/2026-12-24-full-review-wave1.md`, which waited for questions 14, 18 and 19, and two faults of the BRD route found while the demonstration was prepared. **Branch:** `fix/review-a-dev`. Written on 2026-12-24. Section 1 is the tree at `b775ad7f1`, before the release files; the checks of section 2 ran with the release files in.

## 1. The tree, at `b775ad7f1`

- **V1.** On `main` at `418f4b0e8`: 11 commits, two of them merges: of `a35c1c68c`, which `main` took as #313, and of `main`; 40 files, 241 insertions, 129 deletions. No file was added, removed or renamed.
- **V2.** `phase-handoff.md` and `specs-repo-git.md` are as on `main`, and so are `security-workflows`, `docs-workflows`, `scripts/` and `.github/`. The one script changed is `architecture-harvest.py`. Two files are generated: `escalation-rules`' `pickers.md` and `review.md`.
- **V3.** The copies of `git-read.py` (5), `bounded.py` (5), `tree-snapshot.py` (4) and `run-folder.py` (4) are equal byte for byte, by their object ids.
- **V4.** Of the 392 findings of the first wave, 355 were fixed before this release and 358 are with it: `grep -cE '^- \*\*[A-Z][0-9]+-[0-9]+\*\* .*\*Fixed: [^*]*\*$'` over the record. The same pattern counts 1 with `Fixed in part: ` and 2 with ``In `to-fix.md` `` in place of `Fixed: `; the other 31 wait.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The eight gates | 8 of 8; `check-docs.sh` by its 27 parts, side by side |
| The eight gates again, with this record and the last reader's edits in the tree | 8 of 8 |
| `architecture-harvest.py --selftest`, plain and with names that differ only in case refused, as on macOS | pass, pass |
| `promotion-signals.py --selftest`, which loads it, the same two ways | pass, pass |
| `architecture-apply.py --selftest`, `architecture-init.py --selftest` | pass, pass |
| `run-shipped.py --check`, `mutants.py --check`, `check-inline-python.py` | 37 self-tests read; 752 mutants, 0 stale; 146 programs |
| The diagram gate, on a copy of the tree | 57 blocks |

The complete CI list, the self-tests no change touched among them, and the macOS run follow on the pull request.

## 3. How it was checked

- **The findings.** The maintainer answered questions 14, 18 and 19 on 2026-12-24. A second reader had checked each finding before its fix was built.
- **The fixes.** Built by two agents and reviewed by a third, in three rounds. The first found 2 Important, 7 Minor and 4 Nits; the second, over the fixes, 4 Minor and 2 Nits; the third, over the join and the two faults, 3 Minor and 3 Nits. No finding was Critical. All are in but one Nit, QUOTED-DEVIATION in `docs/superpowers/to-fix.md`.
- **The last read**, of the whole branch with its release files, at `46fcb8c98`: no Critical finding, no Important one, 2 Minor, 6 Nits. All are in.
- **The harvest of a departure**, in scratch repositories with the script of `main` and with this one: the plain line, the open checkbox item, one ticked as adopted, one ticked as declined or closed. The old script misses the checkbox item of a specification, and counts that of a design as an application of the decision; the new one lists both under *Deviated in*. Three single changes to the rule are caught by its self-test.
- **A line with a run of 160,000 characters** in a recorded departure: twelve kinds, each under 0.4 s. Before the fix two patterns took 6 s and 5 s for 16,000 dashes.
- **The command that puts a requirement back**, taken from the text and filled in, in a folder whose name holds a space, a quote and a `$(…)`: that one cell changes, for each of four values the row can hold; a second paste, or a row that has changed, is refused, and nothing in the folder's name ran.
- **The run on a customer's reply** after a review reconciled with `--sent`: the steps that read, copy and record the sent material, as a small bash script in a scratch repository, with names that hold spaces and a quote. A later run over the same review needs no flag, also where the first paths have gone. The reply's run stops without `--sent`, and with the first paths once they have gone. With the paths `/brd-reconcile` prints now it goes on and copies nothing; where the operator gives another date for the same material, a second folder holds an equal copy.
- **The archive's folder:** the next run's start, the next command and its handoff behave as with no archive, line for line, by `specs-git.py` in a scratch repository. In a shell that protects files the folder's `.gitignore` is written a second time as well.
- **`main` with batch K7** was merged at `418f4b0e8`. No text of this release cites a section of `phase-handoff` that it did not cite before, and none prints a switch or a pull.

## 4. What the reviews of the fixes found that the review had not

- `/design` could declare a departure by itself and hand it off.
- `/fix`'s fixer was told both to carry out a decision to add a guard and never to add one.
- A specification recorded a departure in a form that `/harvest-decisions` missed.
- The archive that `/brd-package` made for a customer held up every later run in that repository.
- `/brd-reconcile` told a person to edit the ledger by hand where its page and the changelog of 3.111.0 promised a command.

## 5. Not verified

- **No live run.** No agent has followed the new texts. `docs/superpowers/to-test-on-real-project.md` holds DESIGN-DEPARTS, FIX-ASKS and HARVEST-OLD-LINES, and PACKAGE-ARCHIVE and WANTED-AFTER-ALL as they now read.
- **No host, no macOS, no zsh.** The printed command uses `<<<`, which bash and zsh know and `sh` does not; the archive's uses `>|`, which both know.
- **The edits the last reader asked for** were made after that read, and no second reader has seen them as they landed.
- **Known limits** stand in `docs/superpowers/to-fix.md`, *From the full review of 2026-12-24, departures from an architecture rule*. `/epics` and `/implement` can still record a departure nobody chose; whether they ask is the maintainer's to decide. He answered yes the same day; the next release builds it.
