# Verification record: a repository named by its name and its origin

**Releases:** `docs-workflows` 1.69.0, `workflows-core` 1.181.0, `dev-workflows` 4.88.0, `product-workflows` 3.125.1, `security-workflows` 0.15.12, `guideline-reviewers` 1.3.6, `prose-style` 0.10.7. **What:** the documentation profile and the backlog name a repository by its name and its `origin`; and the lines under *Security*, *Changed* and *Fixed* in the changelogs. **Branch:** `release/names-and-origins`, one commit. Written on 2026-12-26, after the last check.

## 1. The tree

- **V1.** On `main` at `d77384267`, without the release files and this one: 106 files, 4,837 lines added and 386 removed; two of the files are new and none was removed.

- **V2. Two states.** The whole workflow ran on this release joined to `main` 0aa5b2997. Then `workflows-core` 1.180.0 came to `main`, which asks GitLab in `/workflows-core:after-merge`. It changes 13 files, and of these this release changes `to-fix.md` alone. What it can reach ran again on the last state; the rest stands on the state before, and the table says which.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all ten pass, on the last state, with the release files in; no warning |
| Every other step of the workflow, but those of the rows below | all pass on Python 3.11, 68 jobs with the gates among them; the self-tests of `check-docs.sh`, `after-merge.py` and `session-branch.py` too. On the state before `workflows-core` 1.180.0 came to `main`. Two self-tests had failed once, while the disk for temporary files was full, and passed when they ran again |
| The scripts whose work changed, on Python 3.9, 3.11 and 3.15 | all pass: `git-read.py` 146, `drift-compare.py` 119, `backlog-lines.py` 392, `bundle-scan.py` 286, `after-compaction.py` 485, `waiting-versions.py` 641 |
| `specs-git.py --selftest`, by group | ten groups pass, 1,348 checks: `ask` 325, `locate` 297, `lines` 223, `skill` 201, `tail_resume` 94, `undo` 74, `gate` 69, `names` 28, `handoff` 25, `selftest` 12 |
| The mermaid gate, by its own pinned version | its self-test passes, and all diagrams parse: 58 |
| **On the last state**, with 1.180.0 in: `after-merge.py`, `forge.py`, and the groups of `specs-git.py` that go through `forge.py` | all pass: 1,689 checks, 110 checks, and 3,706 checks in 11 groups: `end` 732, `leak` 505, `owner_repo` 478, `mode` 343, `inert` 330, `hpr` 309, `rom_stop` 307, `hprep` 304, `hact` 245, `login` 128, `handoff` 25 |
| Not run | the other groups of `specs-git.py`, whose scripts are `main`'s; and, on the last state, what the rows above name for the state before it. GitHub runs all of it on this pull request |

## 3. Not verified

- No live run, and no agent has followed the new texts. `docs/superpowers/to-test-on-real-project.md` holds TWO-MACHINES, LIKE-ADDRESS, NO-ORIGIN, PLAN-COMMANDS and DOCUMENT-REFRESH.
- No Mac.
