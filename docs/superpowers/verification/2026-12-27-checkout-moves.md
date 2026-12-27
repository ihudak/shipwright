# Verification record: a run looks before it moves a checkout

**Releases:** `workflows-core` 1.193.1, `dev-workflows` 4.93.1, `docs-workflows` 1.74.2, `product-workflows` 3.131.1, `security-workflows` 0.16.3. **What:** `git-read.py`, which all five carry, the scripts that load it, and the texts named in the changelogs. **Branch:** `release/checkout-moves`, one commit. Written on 2026-12-27, after the last check.

## 1. The tree

- **V1.** On `main` at `c08c21160`, with the release files and without this one: 65 files, 4455 lines added and 334 removed; no file is new, none was removed.
- **V2. When each test ran.** For each test the files it read were noted with their git object ids, and a test whose files changed after it was run again. So each result below holds for this tree: 126 results, 27 of them from an earlier copy.
- **V3. Where.** On Linux with git 2.56.1, with the temporary files under `/var/tmp`, on btrfs.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all twelve pass, with the release files in; no warning |
| Every other step of the workflow, on Python 3.11 | all 63 pass, and so does `run-shipped.py --check` |
| `specs-git.py --selftest`, every group, on Python 3.11 | all 49 pass, 15,216 checks |
| What this release changes, on Python 3.9 and 3.15 | the self-tests of `git-read.py`, `session-branch.py`, `backlog-lines.py` and `run-state.py` pass on both, and so do the three groups of `specs-git.py` that reach the change, `own`, `start` and `hact` |
| The mermaid gate, by its own pinned version | its self-test passes, and all 58 diagrams parse |

Two rows of `backlog-lines.py`'s self-test hold the texts: one reads every command that moves a checkout and wants the look ahead of it or a stated reason, the other takes the bisection out of the text and plays it on a repository that ignores a `.env` which an older commit tracked.

## 3. Read, not run

- The change was reviewed by an agent that had not built it, and read again after each change that followed.
- **The removal of the bisection's temporary folder.** The test compares that line with the one that the scratch copy of a bug's test has carried for long, word for word, and plays the rest of the recipe.

## 4. Not verified

- **Known and open: a new file that is staged and not committed**, where the other branch has a file in the place of its folder. The look says nothing, and git removes the file without a word. Played on this tree with a switch, a detached switch and a fast-forward; an untracked file there git refuses to lose, and a stash made before keeps a staged one. It is STAGED-NOT-SEEN in `docs/superpowers/to-fix.md`.
- **On Python 3.9 and 3.15, the rest**: the other 46 groups of `specs-git.py`, and the other scripts that load a changed one. None of them was run there on this tree. On 3.9 all of them passed on the release before, without this change. On 3.15, 26 of these groups passed with this change, before the two came together; the remaining groups and those scripts were not run on 3.15.
- No live run: BISECT-APART, SUBMODULE-KEPT, SPARSE-KEPT and STASH-HONEST in `docs/superpowers/to-test-on-real-project.md`.
- No real slowdown, no Mac on this machine, and no other git than 2.56.1. The pull request's own jobs run on others.
