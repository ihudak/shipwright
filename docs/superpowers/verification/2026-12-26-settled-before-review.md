# Verification record: what a review used to find is settled while a document is written

**Releases:** `workflows-core` 1.188.0, `product-workflows` 3.128.0, `dev-workflows` 4.90.0. **What:** how `/specify`, `/update-spec`, `/update-prd`, `/design`, `/promote-decisions`, `/apply-decisions` and `/create-ard` work, in their commands, agents and references; and the hook of `/workflows-core:answer-recommended`, which leaves the team's decisions to a person. **Branch:** `release/settled-before-review`, one commit. Written on 2026-12-26, after the last check.

## 1. The tree

- **V1.** On `main` at `5a57d96d5`, without the release files and this one: 37 files, 371 lines added and 281 removed; no file is new and none was removed.
- **V2. What changed.** Two programs, `promotion-signals.py` and `answer-recommended.py`; all else is text that a run follows. A self-test cannot say whether a run follows it.
- **V3. Two disks.** `/tmp` on this machine is a file system in memory (tmpfs), which lists a folder in an order of its own. Everything below ran in `/tmp`; the row *On btrfs* names what ran there as well.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all ten pass, with the release files in; no warning |
| Every other step of the workflow, but those of the rows below | all pass on Python 3.11, 69 jobs with the gates among them; the self-tests of `check-docs.sh`, `after-merge.py` and `session-branch.py` too |
| `specs-git.py --selftest`, by group | the four that read a file changed here pass: `end` 732 checks, `ask` 325 checks, `skill` 201 checks, `answers` 52 checks. `ask` and `skill` open command and reference files; `end` and `answers` run `answer-recommended.py` |
| The two programs that changed, on Python 3.9, 3.11 and 3.15 | all pass: `promotion-signals.py`, which gives no count, and `answer-recommended.py`, 146 of 146 |
| **On btrfs** | the self-tests of these two programs pass, and leave nothing behind |
| Not run | the other groups of `specs-git.py`, whose script and what it loads are `main`'s; the mermaid gate, since the diagrams are `main`'s block for block. GitHub runs all of it on this pull request |

## 3. Read, not run

- Each part was reviewed by an agent that had not built it, and read again after the changes that followed.
- After the four parts were joined, the sentences that one part could have made false for another were searched for: how the architecture document's Rules reach a reviewer, what `--reconsider` takes up, how a dropped threat is recorded, when the other Epics' designs are looked at. One sentence was mended, in `.claude/rules/workflows-core-epic-report.md`.

## 4. Not verified

- No live run: CASES-FIRST, REMOVED-USERS, REACHED-ITEM, REVISE-SMALL, REVISE-INTERFACE, LATE-SIBLING, COVERED-IN-PART and TEAM-DECIDES in `docs/superpowers/to-test-on-real-project.md`.
- Whether the reviewers block more often or less, and how a run draws the line between a choice and a sensible answer, shows only in use.
- No Mac.
