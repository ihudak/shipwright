# Verification record: a script writes the entries of a design's threat review

**Releases:** `dev-workflows` 4.95.0, `product-workflows` 3.132.4. **What:** `threat-entries.py` (new), the threat step of `/design`, the walk of `/create-ard`, and the texts named in the changelogs. **Branch:** `release/threat-entries`, one commit. Written on 2026-12-27, after the last check.

## 1. The tree

- **V1.** On `main` at `ce21612af`, with the release files and without this one: 17 files, 2640 lines added and 58 removed; one file is new, none was removed.
- **V2. What was run.** For each test of the workflow the files it read are known from its last run. Each one that reads a file this release changes was run with those files as they stand here, and so was the new one: 12 results.
- **V3. Where.** On Linux with git 2.56.1, with the temporary files under `/var/tmp`, on btrfs.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all twelve pass, with the release files in; no warning |
| The steps of the workflow that read a changed file, on Python 3.11 | all 8 pass, and so does `run-shipped.py --check` |
| The groups of `specs-git.py` that read one, on Python 3.11 | all 2 pass, 213 checks |
| `threat-entries.py`, on Python 3.9, 3.11 and 3.15 | its self-test passes on each, 461 checks |
| The mermaid gate, by its own pinned version | its self-test passes, and all 58 diagrams parse |

## 3. Read, played or measured before the join

- The change was reviewed in four rounds by an agent that had not built it, and what the last asked for was read once more.
- **Two calls at once, and a call killed at each step**: played with real processes and in the self-test; no entry was lost. On a system without the file lock the script uses, some calls are refused, and nothing is lost.
- **Two trials with agents on a made-up design**, each agent new to it, by the texts alone: both reached the end with the entries expected, the second in 19 calls with none refused. A few sentences were changed after the second, and no agent has read those.
- **What a run types, in characters.** On the long made-up walk of the self-test the entries in the design and in the session file have 78,600, which a run typed by hand; now it types some 4,700. In the second trial, with 14 entries, they have 14,900; now it is 6,900 where the script's path is a variable, and some 9,100 where it stands whole.

## 4. Known and left, and not verified

- **A line of the design that a run puts right by hand after an entry went**, where the design holds two lines that differ in their ids alone, can have its id moved twice.
- No live run: ENTRIES-BY-SCRIPT, ENTRY-TAKEN-BACK and CALLS-OF-THEIR-OWN in `docs/superpowers/to-test-on-real-project.md`.
- No Mac on this machine, and no other git than 2.56.1. The pull request's own jobs run on others.
