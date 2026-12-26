# Verification record: a documentation repository names its code repositories by name and origin alone

**Releases:** `docs-workflows` 1.72.0. **What:** `/docs-init` and `/docs-audit` write entries that have no path into the documentation profile and the backlog; an entry that has one is still read. **Branch:** `release/docs-by-name-and-origin`, one commit. Written on 2026-12-26, after the last check.

## 1. The tree

- **V1.** On `main` at `3a96f6548`, without the release files and this one: 15 files, 100 lines added and 36 removed; no file is new and none was removed.
- **V2. What ran.** The change stands in the texts of `docs-workflows` and in one self-test; no program of a plugin is changed. So the steps of the workflow that read these texts or the rules ran, the self-tests of the plugin's own scripts, and those groups of `specs-git.py`'s self-test that open a command file. The other steps read nothing that changed.
- **V3. Two disks.** `/tmp` on this machine is a file system in memory (tmpfs), which lists a folder in an order of its own. Everything below ran in `/tmp`; the row *On btrfs* names what ran there as well.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all ten pass, with the release files in; no warning |
| The steps of the workflow that read `docs-workflows` or the rules | all pass on Python 3.11, 28 jobs with the gates among them |
| `backlog-lines.py` and `drift-compare.py`, on Python 3.9, 3.11 and 3.15 | all pass: 392 and 119 cases |
| **On btrfs** | the self-tests of these two scripts pass, and leave nothing behind |
| `specs-git.py --selftest`, the groups that open a command file | `ask` 325 checks and `skill` 201, all pass; so do `answers` 52, `end` 732 and `selftest` 12, which hold what 1.185.0 of `workflows-core` brought to `main` last |
| Not run | the other steps and groups, since they read nothing that changed, and the mermaid gate, since the diagrams are `main`'s block for block. GitHub runs all of it on this pull request |

## 3. Beside another version

The scripts and the tests that the texts name were run on files of each kind; who stops, and what a refresh writes, was read from the texts.

| Files of | read by 1.68.2 | by 1.69.0, 1.70.0 and 1.71.0 | by this release |
|---|---|---|---|
| an older release | as ever | as ever | as ever |
| this release | no repository is found: a page that rests on code is refused | each clone is found, or the run asks | the same |

- **912 readings**, 19 repositories in three forms of the files: no wrong clone, and the same questions in 1.69.0 to 1.71.0.
- **Two people on two machines**, six code repositories and the specs repository, releases in turn: with 1.69.0 and 1.71.0 nothing is lost in either direction, and each release writes what it wrote the last time.

## 4. Not verified

- No live run: TWO-MACHINES, NO-PATH and NO-ORIGIN in `docs/superpowers/to-test-on-real-project.md`.
- No Mac.
