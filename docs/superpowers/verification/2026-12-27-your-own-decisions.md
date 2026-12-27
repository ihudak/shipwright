# Verification record: no recommendation against what the person decided

**Releases:** `workflows-core` 1.195.2, `dev-workflows` 4.94.2, `product-workflows` 3.132.2. **What:** the texts named in the changelogs; no script changed. **Branch:** `release/your-own-decisions`, one commit. Written on 2026-12-27, after the last check.

## 1. The tree

- **V1.** On `main` at `13c775189`, with the release files and without this one: 33 files, 157 lines added and 56 removed; no file is new, none was removed.
- **V2. What was run.** For each test of the workflow the files it read are known from its last run. Each one that reads a file this release changes was run on this tree: 16 results. No other test reads one of them.
- **V3. Where.** On Linux with git 2.56.1, with the temporary files under `/var/tmp`, on btrfs.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all twelve pass, with the release files in; no warning |
| The other steps of the workflow that read a changed file, on Python 3.11 | all 6 pass, and so does `run-shipped.py --check` |
| The groups of `specs-git.py` that read one, on Python 3.11 | all 10 pass, 1,795 checks |
| The mermaid gate, by its own pinned version | its self-test passes, and all 58 diagrams parse |

## 3. Read, or played before the join

- The change was reviewed in two rounds by an agent that had not built it, and what the second asked for was read once more.
- **With recommended answers taken automatically**, the script behind `/answer-recommended` was given the question on a Rule in both forms: with the mark it takes *Keep the Rule*, without it nothing, so the question reaches the person.
- **The one new shell command**, which reads another run's session file off a copy, was played on made-up files: the originals unchanged, a read-only one among them, no credential in a copy, and no copy left of a link or of a file that is not there.

## 4. Not verified

- No live run: OWN-DECISION-KEPT and PROPOSAL-DECLINED in `docs/superpowers/to-test-on-real-project.md`. No command was run with these texts.
- **A decision a run did not write down** is not found. For one taken on the first day of the automatic answers nothing tells the hook's from the person's; it counts as the person's, and costs one question.
- Whether a call sent ahead of a question in the same message goes through was not tried; the text rules it out.
- The new shell command was not run on a Mac.
