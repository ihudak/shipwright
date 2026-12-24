# Verification record: the full review, the scan and the guideline reviewers

**Releases:** `security-workflows` 0.14.0, `guideline-reviewers` 1.3.0, `workflows-core` 1.138.0. **Findings:** S1, CE1-1 and Q1-33 to Q1-70 in `docs/superpowers/reviews/2026-12-24-full-review-wave1.md`. **Branch:** `fix/review-answered-1`. Written on 2026-12-24. These are the three parts of the first wave that waited for the maintainer, who agreed to each on that day: questions 16, 23 and 35. `phase-handoff.md` §2.7 is a GIT-G1 file, and question 35 names it.

## 1. The tree, at `6a9b20802`

- **V1.** On `main` at `75e79b8fc`: 19 commits over it, 2 of them merges; 40 files, 2,495 insertions, 441 deletions, `register.py` +1,870 −127 and `check_guidelines.py` +259 −71 among them. No file was added, removed or renamed. After that commit came the release files, the three answers to question 23 and the fixes of the last review, one commit each; these figures leave them out.
- **V2.** `plugin.json` and `marketplace.json` agree on the three versions.
- **V3.** Of the review's 392 findings 244 are fixed now, 8 in part, 138 wait for a design, a later release or the work a question allows, and 2 are in `to-fix.md`.

## 2. The self-tests and the gates, run for this record

| What | Result |
|---|---|
| `register.py --selftest` | 168 of 168, after the last review's fixes |
| `check_guidelines.py --selftest` | 43 passed, 0 failed; a step of the CI list since this release |
| `specs-git.py --selftest`, the groups `skill`, `lines` and `hpr`, which hold the texts §2.7 and the skill share | 166, 159 and 62 checks passed |
| Seven gates of the eight, all but `check-docs`, and `run-shipped.py --check`, with the release files | pass |

`check-docs` and the complete CI list run on the pull request.

## 3. The register, as its lane and its reviews report it

One builder, one reviewer, and five rounds of fixes after the first build, the last from the reviewer's own patch; then a sixth, after another reviewer read the whole branch. The figures are theirs and were not repeated, save the self-test's.

- **Reports as Claude Security writes them.** Two forms: what 0.13.1's own renderer made of findings written by hand, and the older form with the mode `scan`. Two copies of one block, a listed place, a file name with a `%`: recorded, followed over three scans, and closed when fixed.
- **Could a judgement stand on code nobody judged?** The reviewer tried a replaced credential, a renamed function, a changed decorator, a guard taken out at any height, an evidence line removed in another file, a merge, a squash, a rebase, a split file and a renamed one. What stood wrongly in one round was fixed in the next, and nothing they tried stands wrongly after the last patch.
- **Random histories,** copies added, removed, moved and edited: 5,600 scans in the second round, 1,680 in the third, 840 in the fourth. After every one a judgement stood on the code judged. They hold no evidence line, and one file only.
- **Does it ask too often?** Measured on this repository's own history, on the lines of its scripts. After one more version of a file about 6 in 100 judgements are asked again, after five about 11, after twenty about 18. A closure is asked about, and not made by itself, in 9 of 100 cases after one version and in 22 after five.
- **Older registers.** Records that six earlier versions wrote load with the same findings, but for a file name with a `%`. Seven earlier versions stop on a new record with the message that names the update.
- **Hostile input.** A path that holds `$(…)` in a recorded decision ran before and does not now. A linked `security/`, slug, `runs/` or `scans/` folder stops the run, and a linked file is replaced, never written through. A report made by hand could run a command through its stamp's commit, carry shell text in a finding's id as far as the plan, whence a later command takes it, and have the file a link leads to copied. Each was reproduced, and is refused now before anything is copied. Tried on a report of 0.13.1's own renderer, as a scan's and imported from another folder, on seven doctored ones and on one of another repository.
- **Mutations.** Each round broke its new rules once each: 21, 25, 35, 23, 12 and 13. The few that no case caught got a case, or showed a branch that could go.
- **The diagrams** of the two pages parse, on a copy of the tree with the pinned packages, before the last commit, which changes none.

## 4. The guideline reviewers, as their lane and its reviews report it

One builder, one reviewer, two rounds.

- **The scanner** over 1,938 local TSX, JSX and Vue files: no critical violation lost against the old script, 16 found that it missed, 2 of 3,115 tags named as unread. Its hostile inputs, up to 320,000 characters, end in seconds; the old patterns had not ended after 300 seconds.
- **The ruleset** was read with an evaluator written for nine of its rules, old against new. The starter template gives no finding.
- **The guidance:** 185 links and anchors, none broken. Three cases, an `errorCode`, a public health probe and a scope on a parent resource, were followed through the reviewer's text, and none is reported.
- What the texts say of Spectral, ESLint and WCAG was read in their public sources on the day.

## 5. Not verified

- **No live scan.** Neither Claude Security nor an agent has run by the new `scan.md`. Whether the scan reads the folder it is handed (S1-11) only such a run can say. `docs/superpowers/to-test-on-real-project.md` holds the runs to make.
- **No agent run of either guideline reviewer,** and no run of Spectral or ESLint: neither is installed where this was built.
- **Nothing ran on macOS, on Windows or in zsh.** CI runs `register.py`'s self-test on macOS on the pull request; the scanner's runs on Linux alone.
- **Known limits.** Said on the page: a flagged line rewritten in another file while its function stayed can let a finding close, and a change inside a function the judged code calls asks nothing. Beside these, what a line stands in is read from its indentation, so code that is not indented has its three lines on either side alone.
- **Not in this release:** Q1-33, the repository's own lint script; S1-2 and S1-4, what a second scan and a second `/fix` do with a fix that did not hold.
