# Verification record: a newer version that waits on a branch, and a command's text after a compaction

**Releases:** `workflows-core` 1.172.0, `product-workflows` 3.124.0, `dev-workflows` 4.86.0. **What:** the look for a newer version that waits (WAITING-ELSEWHERE, BRANCH-READERS-THREE and COPIES-PER-BRANCH of `docs/superpowers/to-fix.md`), and the hook `after-compaction`. **Branch:** `release/waiting-and-compaction`, one commit. Written on 2026-12-25, after the last check.

## 1. The tree

- **V1.** On `main` at `23fd45c1b`, without the release files and this one: 69 files, 4,752 lines added and 1,385 removed; 5 of the files are new and 3 were removed.
- **V2.** New programs: `waiting-versions.py` in `workflows-core`, in place of `product-workflows`' `waiting-versions.py` and `branch-copies.py`, and `after-compaction.py` with its hook.
- **V3.** Two parts, each on a branch of its own. They joined with one conflict, in the paragraph of `.claude/rules/workflows-core.md` that lists what the plugin holds. Both sides' words stand, compared by a program, and the list was brought up to the tree: ten commands, where it had said eight. `main` then brought `workflows-core` 1.170.0 and 1.171.0, with no conflict. Neither changes how a run's record is kept, which the hook reads to know whether a run is open.

## 2. The live run

Once, by the maintainer, on 2026-12-25, with Claude Code 2.1.358 and Opus 5.6 in permission mode `auto`, on a small made-up project, with a join of the two branches from before their last merge of `main`. `/dev-workflows:design` was started on the branch of a revised specification.

- **The look:** the question came once. *Go on without it* was taken, and the checkout was switched to the default branch.
- **The hook:** the conversation was compacted twice, once by itself before the interview and once by `/compact`. Each time the line came, Claude read `design.md` from the right lines on, and the rules again, and put the open question again, word for word.
- **What it does not show:** a handoff, a pull request, any other command, or a name typed without its plugin. Claude Code sent a bare `/design` to a command of its own.

## 3. The self-tests and the gates

On Python 3.11.17, as GitHub's run has it, by the workflow file's own lines, `.github/workflows/validate-catalog.yml`.

| What | Result |
|---|---|
| The gates | all nine pass, on the tree with the release files; no warning |
| Every other step of the workflow, but those of the rows below | all pass, 64 jobs with the gates among them, the sample Antora site too; and the self-test of `check-docs.sh`; on the tree before the release files |
| `waiting-versions.py` and `after-compaction.py`, on Python 3.9, 3.11 and 3.15 | all pass: 540 and 451 checks. On 3.11 on the last state; on 3.9 and 3.15 before the last merge of `main`, which changed neither program |
| `specs-git.py --selftest`, by group | nine groups pass, 798 checks, those that read a command's or a skill's text: `skill` 201, `lines` 174, `locate` 120, `undo` 74, `gate` 69, `ask` 68, `tail_resume` 55, `handoff` 25, `selftest` 12 |
| The mermaid gate, by its own pinned version | its self-test passes, and all 58 diagrams parse |
| Not run | the other groups of `specs-git.py`, and the self-tests of `after-merge.py` and `session-branch.py`: no script they load differs from `main`, where GitHub runs them, as it does on this pull request |

## 4. How it was checked

- **The look, played** through the real start, branch check and gates on scratch repositories: a day on which everything is merged, a forgotten merge at each step, a first architecture document in review, a crowd of branches, and a specification merged in three ways with this clone's copy behind, level and ahead. 55 random histories with 199 waiting versions gave the same answers as `open-copies.py`.
- **The note after a compaction** is built in the self-test for each of the 37 commands over 20,000 characters, and every line range in it is checked against the command's file. Its wording was tried on Claude Code 2.1.358 before the hook was written, with a note made by hand: 6 of 6 runs with it read the right part, and none of 2 without it.
- **Faults planted on purpose:** in the look, nine in its last changes, each found; in the hook's program, 62 by its builder, of which the three that stay unfound change nothing it says, and 21 by its reviewer, each found, with one more that changes nothing.
- **Each part was reviewed by an agent that had not built it**: the hook in two rounds, the look in several and once more as a whole. What they asked for is in.

## 5. Not verified

- **Ten of the eleven commands that make the look have not been run live with it.** `docs/superpowers/to-test-on-real-project.md` holds the runs to make; WAIT-STOP, WAIT-IMPLEMENT and LONG-RUN come first.
- Whether a run writes what it went on without into a real pull request.
- No macOS and no Windows.
