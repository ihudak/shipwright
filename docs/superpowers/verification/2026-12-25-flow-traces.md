# Verification record: the flow traces

**Releases:** `product-workflows` 3.118.0, `workflows-core` 1.156.0, `dev-workflows` 4.84.0, `docs-workflows` 1.66.4, `security-workflows` 0.15.8. **What:** what two traces found that followed one feature from a customer's BRD to its specification, and from the specification to its release notes; the load and the figures of the status line, and cost entries; and four entries of `docs/superpowers/to-fix.md`, SPEC-FORGETS-COVERS, ABSENT-BESIDE-BRANCH, PROPOSAL-REJECTED-DEFECT and IMPLEMENT-DEPARTURE-NOT-ON-FILE. **Branch:** `fix/decided-2512`. Written on 2026-12-25, after the last check, as a commit of its own. The checks of section 2 ran on `1d05becab`, the commit before it.

## 1. The tree, without the release files

- **V1.** On `main` at `fcd5d9f0a`: 149 files, 3,161 insertions, 753 deletions. Four files are new, all in `product-workflows`: `references/waiting-versions.md`, `references/branch-copies.md`, and the script of each. None was removed.
- **V2.** Other scripts of a plugin that changed: `after-merge.py`, `after_merge_report.py`, `resume_pointers.py`, `lineage.py`, `session-cost.py`, `skill-listing.py`, `statusline-command.sh` and three hooks, all in `workflows-core`. No copy of a shared script did.
- **V3.** Five parts, each built on a branch of its own, and `main` joined. Fourteen files conflicted, most where both sides had changed one line: quotes on one side, words on the other. Thirteen were merged word by word, `to-fix.md` by its entries.
- **V4.** Mended while they were joined:
  - `waiting-versions.py` ended with an error on a branch whose name holds a line separator, as `branch-copies.py` had. Neither was in any release.
  - The stop on a first document that another branch holds reads each branch the line above it names. With a finished document on one and an unfinished one on the other, it had invited the merge of either.
  - `/specify` looks for a newer version right after the branch check on a PRD's address, since the look for a first specification comes only later there.

## 2. The self-tests and the gates

Run by the workflow file's own lines, `.github/workflows/validate-catalog.yml`, at most four at a time.

| What | Result |
|---|---|
| The eight gates | 8 of 8, with one warning, on a rules file that `main` has longer than 20,000 characters too (`workflows-core.md`) |
| Every other step of the workflow, but those of the rows below | 40 steps, all pass |
| `check-docs.sh --selftest` | not repeated: it reads the script and `scripts/fixtures/docs` alone, neither changes against `main`, and the step is green there (GitHub, run 51721275805 on `fcd5d9f0a`). A run begun here was stopped after 159 cases, none failed |
| The diagram gate and its self-test, on a copy of the tree | 58 blocks parse |
| `waiting-versions.py`, `branch-copies.py`, `lineage.py`, `session-cost.py`, `skill-listing.py`, also with names that differ only in case refused, as on macOS | 65, 43, 129, pass, 50, the same both ways |
| The status line, its refresh hook, and the hooks' isolation | 239, 28, and 14 hook runs, the last also with such names refused |
| `after-merge.py --selftest`, whole, plain and with such names refused | 1,548 checks each, none failed, by its builder on `a6c1ff53d`. That script and every one it loads are byte for byte the same here |
| the three of its groups that read a text | 160, 7 and 15 checks here, pass |
| `mutants.py --check` | 908 mutants, 0 stale |
| `specs-git.py --selftest`, the groups that read a text | 17 groups, 2,101 checks, pass: `skill` 168, `lines` 160, `locate` 108, `gate` 69, `end` 303, `replay` 119, `ask` 68, `rom` 75, `bcheck` 174, `hprep` 74, `hact` 102, `hpr` 140, `tail` 76, `tail_feedback` 86, `tail_followups` 97, `tail_cost` 227, `tail_resume` 55 |

## 3. How it was checked

- **Two looks at other branches, with the real scripts** on scratch repositories with a local `origin`: 31 states of a newer version that waits, 17 of a first document that another branch holds, and 5 in which both could speak. In those five each state gave one stop or one question.
- **The route as git history**, by the last reader, on the joined commands before the status line and `/after-merge` came in: sixteen stages, from the first package to the Epic's refine after the third review. Fourteen runs with the step before merged, seven by squash and seven by merge commit, every branch kept: no question. Twelve with it not merged: from `main` one question each, naming the right branch.
- **Each part was reviewed by an agent that had not built it**, in one to three rounds. The last reader's 5 Minor findings and 4 Nits are in, one of them as an entry in `to-fix.md`.
- **New cases of the self-tests failed before their fix**, where a fix answers a fault. With the old way of splitting put back, the three cases on line separators and one beside them fail.
- **The status line**, on a made-up transcript of 300 MB: 21 to 22 seconds a render before, 0.46 to 0.67 after, on a loaded machine.
- **`/after-merge`**: about 64,000 random plans of one to five pull requests and up to three pointers: no error, one next step or the facts for it each time, and never a bare merge where a check or a fix was known to be owed.

## 4. Not verified

- **No live run, and no agent has followed the new texts.** `docs/superpowers/to-test-on-real-project.md` holds twelve items; WAITING-REVIEW, FORGOTTEN-REQUIREMENT and MERGE-LAST come first.
- **The two mended texts of V4 and the last reader's own words** were read by the agent that put them in. The first was played on scratch before the change, and not after it.
- No real hosting service was asked for a draft or for an earlier run's pull request. No `git` before 2.36 was run; a stand-in refused what such a one does not know.
- A bell in a terminal was not heard. No macOS and no zsh.
- **The rest of `specs-git.py --selftest`, and `session-branch.py --selftest`**, were not run here: neither the scripts nor a text these parts read changes against `main`. GitHub runs them.
