# Verification record: `/design` asks once about a line that rules several threats out

**Releases:** `workflows-core` 1.195.0, `dev-workflows` 4.94.0, `product-workflows` 3.132.0. **What:** the threat step of `/design` and of `/create-ard`, the agents `threat-checker`, `design-threat-modeler` and `threat-modeler`, the scripts `threat-reply.py` (new) and `sibling-epics.py`, and the texts named in the changelogs. **Branch:** `release/design-threats`, one commit. Written on 2026-12-27, after the last check.

## 1. The tree

- **V1.** On `main` at `87d1573ad`, with the release files and without this one: 36 files, 1144 lines added and 181 removed; 2 files are new, none was removed.
- **V2. What was run.** For each test of the workflow the files it read are known from its last run, with their git object ids. Each one that reads a file this release changes was run with those files as they stand here, and so was each new one: 80 results, 72 of them from an earlier run in which every file the test read was the same. The other 40 groups of `specs-git.py` read none of these files and were not run.
- **V3. Where.** On Linux with git 2.56.1, with the temporary files under `/var/tmp`, on btrfs.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all twelve pass, with the release files in; no warning |
| The other steps of the workflow, on Python 3.11 | all 64 pass, and so does `run-shipped.py --check` |
| The groups of `specs-git.py` that read a changed file, on Python 3.11 | all 10 pass, 1,390 checks |
| `threat-reply.py`, `sibling-epics.py`, and `epic-report.py`, which loads the second, on Python 3.9 and 3.15 | the three self-tests pass on both |
| The mermaid gate, by its own pinned version | its self-test passes, and all 58 diagrams parse |

## 3. Read, or tried by itself

- The change was reviewed in three rounds by an agent that had not built it, the second time as a whole, and what the last round asked for was read once more.
- **With recommended answers taken automatically**, the script behind `/answer-recommended` was given the new questions' options: it takes *None of them arises here*, *It does not arise here*, *Answer each in this design* and *Keep them as they stand* where they carry the mark, and asks for *Return them to the architect*.
- **Two agents were tried on made-up threats.** `threat-checker` held 13 threats against 6 lines: seven that the line rules out, and six that it does not, such as a page that is not shown while the request behind it stays. It judged all 13 as expected. `design-threat-modeler` answered in the new form, and the script read its reply at the first go. `threat-checker`'s text has not changed since; that of `design-threat-modeler` has a clause more, and the walk's questions were worded anew.

## 4. Known and left, and not verified

- **Whose a copy is.** A copy of another Epic's specification that carries no `key:` cannot be told from the Epic's own, and a design for a whole PRD takes a copy of an Epic's specification for a line of its own. In both the run itself writes the copy.
- No live run: LINE-RULES-OUT, LINE-TAKEN-FOR-YOU, WALK-GOES-ON and SAME-LINE-BACK in `docs/superpowers/to-test-on-real-project.md`. No command was run with these texts.
- No Mac on this machine, and no other git than 2.56.1. The pull request's own jobs run on others.
