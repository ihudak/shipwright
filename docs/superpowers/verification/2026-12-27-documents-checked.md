# Verification record: a check program for documents, and Epics that ask each other in their own

**Releases:** `workflows-core` 1.193.0, `product-workflows` 3.131.0, `dev-workflows` 4.93.0, `security-workflows` 0.16.2, `docs-workflows` 1.74.1. **What:** the commands, agents, references and scripts named in the changelogs, as one commit. Written on 2026-12-27, after the last check.

## 1. The tree

- **V1.** On `main` at `c75aa3e96`, with the release files and without this one: 107 files, 5738 lines added and 428 removed; 3 files are new, none was removed.
- **V2. When each test ran.** For each test the files it read were noted with their git object ids, and a test whose files changed after it was run again. So each result below holds for this tree: 227 results, 216 of them from an earlier copy.
- **V3. Where.** On Linux, with the temporary files under `/var/tmp`, on btrfs.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all twelve pass, with the release files in; no warning |
| Every other step of the workflow, on Python 3.11 | all 63 pass, and so does `run-shipped.py --check` |
| `specs-git.py --selftest`, by group, on 3.11 and 3.9 | all 49 pass on both, 15,200 checks on 3.11 and 15,200 on 3.9 |
| **All that ships, on Python 3.9** | the self-tests of the 51 other scripts and hooks pass, with `python3` itself being 3.9 |
| On Python 3.15 | the self-tests of `backlog-lines.py`, `git-read.py`, `run-folder.py`, `run-state.py` pass |
| The mermaid gate, by its own pinned version | its self-test passes, and all 58 diagrams parse |

## 3. Read, not run

- Each part was reviewed by an agent that had not built it, and read again after the changes that followed.
- The texts of the commands: no session was started with them.

## 4. Not verified

- No live run: OLD-CITATIONS, LOST-ITEM, MOVED-LINES, ASKED-OF, TOOK-OVER, WHOSE-FINDING, CODE-MOVED, WHAT-RUNS-IT, ANSWERS-HELD and GROUND-ELSEWHERE in `docs/superpowers/to-test-on-real-project.md`.
- How often the program is wrong on real documents, and how often a request is taken for met wrongly, shows only in use.
- `sibling-reader` and the reviewers' second reading were tried by themselves on made-up documents, and their texts changed a little after that.
- No Mac on this machine. The pull request's own job runs on one.
