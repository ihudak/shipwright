# Verification record: which recommended answers are left to a person

**Releases:** `workflows-core` 1.187.0. **What:** the hook of `/workflows-core:answer-recommended` leaves eight more recommended options to a person, and *Accept the risk*; and the rule in `escalation-rules.md`, part `core`, that a question a run words itself marks its recommended answer. **Branch:** `release/answers-left-to-you`, one commit. Written on 2026-12-26, after the last check.

## 1. The tree

- **V1.** On `main` at `6e316fcf7`, without the release files and this one: 11 files, 158 lines added and 11 removed; no file is new and none was removed.
- **V2. What ran.** One program changed, `answer-recommended.py`, and one reference with the seven files generated from it. So the program's self-test ran, the steps of the workflow that read `escalation-rules`, the commands' question lists, the rules or a hook, and four groups of `specs-git.py`'s self-test: those that open a command file or `escalation-rules`, the one on the lists of automatic answers, and the one on the self-test itself. The other steps read nothing that changed.
- **V3. Two disks.** `/tmp` on this machine is a file system in memory (tmpfs), which lists a folder in an order of its own. Everything below ran in `/tmp`; the row *On btrfs* names what ran there as well.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all ten pass, with the release files in; no warning |
| `answer-recommended.py --selftest`, on Python 3.9, 3.11 and 3.15 | 136 of 136 pass on each |
| **On btrfs** | the same self-test, 136 of 136, and it leaves nothing behind |
| The steps of the workflow named above | all pass on Python 3.11, 25 jobs with the gates among them |
| `specs-git.py --selftest`, by group | all pass: `ask` 325 checks, `skill` 201 checks, `answers` 52 checks, `selftest` 12 checks |
| Not run | the other steps and groups, and the mermaid gate, since the diagrams are `main`'s block for block. GitHub runs all of it on this pull request |

## 3. The older hook beside this one

Both were given the same questions, each with one recommended option: the hook of 1.186.0 took all eight options that the changelog lists, this one takes none of them. The command in the changelog was run over the notes and over a list that the older hook wrote: it found all eight in both.

## 4. Not verified

- No live run: LEFT-TO-YOU and MARKED-GRILL in `docs/superpowers/to-test-on-real-project.md`. Whether a run marks its own questions as the rule says shows only there.
- The self-test reads the marked options that stand in the family's commands, references, skills and scripts. It does not see one that a run words itself, nor a new one of these kinds in words it does not know.
- No Mac.
