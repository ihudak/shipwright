# Verification record: a staged or changed file is kept where git ignores case

**Releases:** `workflows-core` 1.196.2, `dev-workflows` 4.95.1, `docs-workflows` 1.74.6, `product-workflows` 3.132.5, `security-workflows` 0.16.6. **What:** `git-read.py`, which all five carry, `session-branch.py`, `specs_git_lines.py` and `backlog-lines.py`, and what the references say of them. **Branch:** `release/staged-files-any-case`, one commit. Written on 2026-12-27, after the last check.

## 1. The tree

- **V1.** On `main` at `95881b0bf`, with the release files and without this one: 29 files, 1896 lines added and 293 removed; no file is new, none was removed.
- **V2. What was run.** For each test of the workflow the files it read are known, with their git object ids. Each one that reads a file this release changes was run with those files as they stand here: 98 results.
- **V3. Where.** On Linux with git 2.56.1, with the temporary files under `/var/tmp`, on btrfs.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all twelve pass, with the release files in; no warning |
| The steps of the workflow that read a changed file, on Python 3.11 | all 40 pass, and so does `run-shipped.py --check` |
| `specs-git.py --selftest`, every group, on Python 3.11 | all 50 pass, 15,614 checks |
| `git-read.py`, `session-branch.py`, `open-copies.py` and `backlog-lines.py`, on Python 3.9 and 3.15 | the four self-tests pass on both |
| **On a disk that folds case** | `git-read.py`'s self-test passes, 152 cases, and so do the groups `own`, `start`, `hact` and `rom_repair` of `specs-git.py` |
| The mermaid gate, by its own pinned version | its self-test passes, and all 58 diagrams parse |

## 3. Read, or played before the join

- The change was reviewed in several rounds by an agent that had not built it, and again after what the last round asked for.
- **Played with git's setting off and on, and on a disk that folds case:** a staged file `n` where the other branch holds `n/x`; a staged `Readme.md` where it holds `README.md`; and a change nobody staged in `n/s`, where it brings a file `N` beside that. With the setting off git refuses, or nothing is lost. The look of the release before said nothing of these; this one stops each move. The first was played with `session-branch.py`'s own switch and fast-forward too, as the specs repository's moves are made, and the last with its switch.
- **Random worlds**, on the change by itself before its last commits, 1,600 in all: 1,000 on a disk that folds case, 300 with the setting on where the disk keeps both names, and 300 with it off. Plain git took something in 50, and the look named it in 49. The other is a merge by hand that git refuses, the third point below.

## 4. Known and left, and not verified

- **Three rare cases on a disk that folds case**, FOLD-REST in `docs/superpowers/to-fix.md`: a change nobody staged in a clone made with `--filter=tree:0`; the same at a printed merge behind a printed switch; and a stash that a handoff's stop does not offer after a rename in case. The first two were read in the code and not played.
- **With the setting on, on a disk that keeps both names, in a whole checkout**: a file git does not track, beside a tracked one whose name differs in case alone, in a folder that the other commit makes a file. git takes it, and hides it from `git status` too.
- **A merge that a person makes and git refuses**, with a file staged and then gone from the disk; and, in a sparse checkout whose pattern names a folder alone, what is staged in the place of a file `HEAD` holds.
- **On macOS and Windows nothing of this ran** before the pull request. GitHub's Mac run of the release before had given no result when this was written.
- No live run: STAGED-KEPT-NO-CASE in `docs/superpowers/to-test-on-real-project.md`.
- No other git than 2.56.1 on this machine. The pull request's own jobs run on others.
