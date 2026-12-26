# Verification record: a question before a commit that holds what looks like a password

**Releases:** `workflows-core` 1.184.0, `docs-workflows` 1.71.0, `product-workflows` 3.127.0, `dev-workflows` 4.89.1, `security-workflows` 0.15.14. **What:** the second part of PUBLISHED-TEXT-NET of `docs/superpowers/to-fix.md`: `secret-scan.py`, now in four equal copies, and its callers in the documentation and the architecture repository; the second look after *Not a secret*; the time of the look through a very long line; and `git-read.py` in five equal copies. **Branch:** `release/ask-before-commit`, one commit. Written on 2026-12-26, after the last check.

## 1. The tree

- **V1.** On `main` at `f3325b164`, without the release files and this one: 39 files, 5,521 lines added and 495 removed; three copies of `secret-scan.py` are new and no file was removed.
- **V2. Two disks.** `/tmp` on this machine is a file system in memory (tmpfs), which lists a folder in an order of its own. Everything below ran in `/tmp`; the row *On btrfs* names what ran there as well.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all ten pass, with the release files in; no warning |
| Every other step of the workflow, but those of the rows below | all pass on Python 3.11, 69 jobs with the gates among them; the self-tests of `check-docs.sh`, `after-merge.py` and `session-branch.py` too |
| `specs-git.py --selftest`, by group | all 41 groups pass, 8,563 checks |
| The scripts whose work changed, on Python 3.9, 3.11 and 3.15 | all pass: `published_text.py` 445 checks, `git-read.py` 146, and `secret-scan.py`, which gives no count |
| **On btrfs** | the self-tests of these three scripts pass, and leave nothing behind |
| Not run | the mermaid gate: the diagrams are `main`'s, block for block. GitHub runs it on this pull request |

## 3. What it finds and what it asks about

- **The same finds as before**: over 99,957 invented lines the scan and the look through a text differ in nothing from the versions on `main` before this release.
- **How often it asks**: of 8,439 documentation pages on one machine, each taken as newly added, it would have asked about 13. Only 203 of these pages show a value at all. Every find that was looked at was a sample or a line of syntax. These pages hold few database addresses and API keys, so a repository full of them is asked about more often.
- **One line of a megabyte**: 5.5 seconds for the worst kind that is looked through whole, against 95 before, and given up after about 20, which the run says.

## 4. Not verified

- No live run, and no run under `claude -p`: ASK-DOCS, ASK-TWICE, ASK-ARCHITECTURE, ASK-NOBODY and ASK-SAMPLE in `docs/superpowers/to-test-on-real-project.md`.
- No Mac.
- What a commit hook of the repository writes into the commit is not looked at, and the files of the specifications repository are not yet.
