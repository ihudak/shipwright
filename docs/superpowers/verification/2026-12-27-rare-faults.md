# Verification record: rare faults, and a password without quotes is asked about

**Releases:** `workflows-core` 1.192.0, `dev-workflows` 4.92.0, `product-workflows` 3.130.0, `docs-workflows` 1.74.0, `security-workflows` 0.16.1. **What:** the scripts and texts named in the changelogs. **Branch:** `release/rare-faults`, one commit. Written on 2026-12-27, after the last check.

## 1. The tree

- **V1.** On `main` at `284276eff`, with the release files and without this one: 108 files, 6690 lines added and 1085 removed; one file is new, none was removed.
- **V2. When each test ran.** For each test the files it read were noted with their git object ids, and a test whose files changed after it was run again. So each result below holds for this tree: 212 results, 204 of them from an earlier copy.
- **V3. Where.** On Linux, with the temporary files under `/var/tmp`, on btrfs.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all twelve pass, with the release files in; no warning |
| Every other step of the workflow, on Python 3.11 | all 61 pass, and so does `run-shipped.py --check` |
| `specs-git.py --selftest`, by group, on 3.11 and 3.9 | all 49 pass on both, 15,200 checks on 3.11 and 15,200 on 3.9 |
| **All that ships, on Python 3.9** | the self-tests of the 49 other scripts and hooks pass, with `python3` itself being 3.9 |
| On Python 3.15 | the self-tests of `backlog-lines.py`, `git-read.py`, `run-folder.py`, `run-state.py` pass |
| The mermaid gate, by its own pinned version | its self-test passes, and all 58 diagrams parse |

## 3. Read, not run

- Each part was reviewed by an agent that had not built it, and read again after the changes that followed.
- The texts of the commands: no session was started with them.

## 4. Not verified

- No live run: PLAIN-PASSWORD, STOP-KEEPS-STAGED, LFS-LOOKED-AT, MAC-ACCENT and IGNORED-IN-THE-WAY in `docs/superpowers/to-test-on-real-project.md`.
- No Mac on this machine: how it spells accents was simulated. The pull request's own job runs on one.
- No real git-lfs and no git-crypt: filters of the same form stood in for them.
