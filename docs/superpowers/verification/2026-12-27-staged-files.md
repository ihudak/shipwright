# Verification record: a staged file is no longer removed without a word when a run moves a checkout

**Releases:** `workflows-core` 1.194.1, `dev-workflows` 4.93.2, `docs-workflows` 1.74.3, `product-workflows` 3.131.2, `security-workflows` 0.16.4. **What:** `git-read.py`, which all five carry, `backlog-lines.py`, `doc-check.py`, and the texts named in the changelogs. **Branch:** `release/staged-files`, one commit. Written on 2026-12-27, after the last check.

## 1. The tree

- **V1.** On `main` at `c04277ffc`, with the release files and without this one: 29 files, 2336 lines added and 184 removed; no file is new, none was removed.
- **V2. When each test ran.** For each test the files it read were noted with their git object ids, and a test whose files changed after it was run again. So each result below holds for this tree: 148 results, 22 of them from an earlier copy.
- **V3. Where.** On Linux with git 2.56.1, with the temporary files under `/var/tmp`, on btrfs.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all twelve pass, with the release files in; no warning |
| Every other step of the workflow, on Python 3.11 | all 63 pass, and so does `run-shipped.py --check` |
| `specs-git.py --selftest`, every group, on Python 3.11 | all 50 pass, 15,376 checks |
| The scripts this release changes, and `session-branch.py`, on Python 3.9 and 3.15 | the self-tests of `git-read.py`, `backlog-lines.py`, `doc-check.py` and `session-branch.py` pass on both, and so do the three groups of `specs-git.py` that reach the change, `own`, `start` and `hact` |
| The 20 groups of `specs-git.py` that had not run on Python 3.15 since `git-read.py` learned to look before a move | all pass, and so does `tail_finish`, which came with 1.194.0 |
| The mermaid gate, by its own pinned version | its self-test passes, and all 58 diagrams parse |

## 3. Read, or played before the join

- The change was reviewed by an agent that had not built it, and read again after each change that followed.
- **Random worlds**, played on the change by itself: 1,200 repositories, half of them sparse, a third each with a switch, a fast-forward and a merge. Plain git took a file in 49. The look named it in 48; the other is the first case below. It named nothing that git keeps at a switch or a fast-forward, and each of the 17 stashes it printed held everything.
- The way back: the printed command, the move, the way back to the first branch and `git stash pop` give a new file back, staged. On the other branch `pop` ends in a conflict and keeps the stash.

## 4. Known and left, and not verified

- **In a whole checkout**, a merge that a person makes and git refuses, with a file staged and then deleted, whose place a folder of untracked files has taken: what was staged goes from the index, and nothing names it. In a sparse checkout it is the other way round: what is staged stays in the index, and the folder of untracked files goes from the disk.
- **In a sparse checkout**, a merge that a person makes, whose conflict writes a second file outside the patterns, where a file git does not track bears that name.
- **The specs repository's own moves** do not look for a staged file: STAGED-NOT-SEEN in `docs/superpowers/to-fix.md`.
- **The other groups of `specs-git.py` were not run on this tree on 3.9 and 3.15.** On 3.9 that is 47: 46 passed last on `workflows-core` 1.193.0, and `tail_finish` was not run there here. On 3.15 it is 26, which passed last with the change of 1.193.1. Nor were the other scripts that load `git-read.py` run on either.
- No live run: STAGED-KEPT in `docs/superpowers/to-test-on-real-project.md`.
- **On a Mac** nothing of this ran before the pull request. On `workflows-core` 1.193.0, GitHub's Mac passed 48 of the 49 self-tests; the one was `doc-check.py`'s, for a message this release mends. On 1.193.1 a case of `backlog-lines.py` was red beside it, for a reason of the test's own: it looked for the bisection's temporary folder where macOS does not make it. Both are mended here. The run on 1.194.0 found no free machine and was cancelled before a test ran.
- No other git than 2.56.1 on this machine. The pull request's own jobs run on others.
