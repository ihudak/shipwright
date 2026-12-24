# Verification record: the full review, the documentation commands

**Releases:** `docs-workflows` 1.62.0, `workflows-core` 1.142.0, `dev-workflows` 4.78.4, `product-workflows` 3.110.4. **Findings:** `docs/superpowers/reviews/2026-12-24-full-review-wave2-docs.md`. **Branch:** `fix/docs-workflows-review`. Written on 2026-12-24. Sections 1 to 5 are the tree the last review of the whole read, `a3ca9a3df`; section 6 is what came after it.

## 1. The tree, at `a3ca9a3df`

- **V1.** On `main` at `5b4226c74`: 137 commits over it, 18 of them merges; 106 files, 17,871 insertions, 15,853 deletions. Most of both is one move: the self-test of `backlog-lines.py` stands in a file of its own.
- **V2.** One new file, `plugins/docs-workflows/scripts/backlog-lines-selftest.py`. No command, agent, reference, hook, skill or page was added, removed or renamed. All eleven commands of the plugin change.
- **V3.** The copies of `git-read.py` (5), `bounded.py` (5), `tree-snapshot.py` (4) and `run-folder.py` (4) are equal byte for byte, by their object ids.
- **V4.** 217 findings, counted from the ten slices' reports: 215 fixed, 2 in part, none waiting. 70 were first a BLOCKER or a MAJOR.
- **V5.** The skill listing takes 5,525 characters by the recipe of `docs/maintainers/rationale.md`, § skill-listing-figure, as on `main`.
- **V6.** `git -C <…>` with a bare placeholder: 90 in seven commands of 1.61.2, 0 in the plugin's commands, agents, references and skills now.

## 2. The self-tests and the gates

| What | At `a3ca9a3df` | On the last commit |
|---|---|---|
| `backlog-lines.py --selftest` | 384 passed | 384 passed |
| `drift-compare.py --selftest` | 116 passed | 116 passed |
| `hook_isolation_selftest.py` | pass, 13 hook runs | pass, 13 hook runs |
| `run-shipped.py --check` | 37 self-tests read, none leaves git's clean-up on | 37 self-tests read, none leaves git's clean-up on |
| `check-inline-python.py` | 141 programs, none without its flags | 141 programs, none without its flags |
| `key-discovery.py --selftest` | 82 of 82, on its lane's branch | 82 of 82 |
| `specs-git.py --selftest`, the group `skill`, which reads three of the commands | 166 checks, on the join's branch | 168 checks |
| The eight gates | 8 of 8; `check-docs` in 27 parts | 8 of 8; `check-docs` in 27 parts |
| The diagram gate | 57 blocks, on the branch of `/docs-init` | 57 blocks |

The complete CI list and the macOS run follow on the pull request.

## 3. How it was checked

- **The findings.** One reviewer for each of ten slices. A second one read or ran 87 of the 217, every BLOCKER and MAJOR among them: none refuted, 13 narrowed, 7 of another severity. More than a dozen proposed fixes were wrong as written and were replaced before anything was built.
- **The fixes.** Eight lanes, each with files of its own, each built by one agent and reviewed by another, in one to three rounds. The maintainer's 16 answers came while they ran, and each answer was built and reviewed by itself.
- **The join.** A ninth builder put in what one lane had worded for another, and a reviewer read the eight together, twice: no Critical finding, 2 Important, 11 Minor, 7 Nits.
- **The commands.** Each changed command line was taken out of the finished text and run in scratch repositories, with names that hold a space, quotes, `$(…)`, a backtick and a leading dash. The prose around them was traced by reading.
- **Which code a claim is checked against** (E1-1, E6-1): a script followed the text's own steps over 48 states and 180 random histories, squash merges, lost keys, reverted work, partial clones and a refused export among them. It never took a tree for whole that lacked the work.
- **A new branch or the old one** (review of the join): 165 histories, each kind of landing by each kind of step. Where the cut is recommended, 100 of them, it merges; where *Continue* is, 33, it merges; the other 32 are asked with no answer marked, or stopped earlier.
- **`backlog-lines.py`.** Every one of 279 files an earlier version had written reads as before. 63,452 made-up lists in brackets that passed before: 22,019 are refused now, none of which PyYAML or libyaml reads. `reason-marks` was compared with PyYAML over 3,559 made-up backlogs. 21 single changes to the new rules each fail their case.
- **Its time** over 500 squash-merged branches, 100 of them on the backlog: 22.5 seconds of processor time, 4.9 before, the finished branches no longer named and the open one seen. With 2,000 such branches 84 seconds, and 185 on the clock of a busy machine. An ordinary call starts in 318 ms, 835 before.
- **Gate 2 of a scaffold** (E8-1) on a site built with Material for MkDocs 9.8.3, 34 forms: 22 links into `internal/` stopped, 8 forms passed that must pass, 4 rare ones wrong, which `visibility.md` §4 names. The old gate passed every link of that kind it was tried on.
- **A folder capture's path test** (E3-1) with the `grep` of two Alpine releases. No Mac was used.
- **Old files, new release.** A backlog, a walkthrough and a profile of 1.61.3 read as before, and that release's script reads and edits a backlog that holds the new `reason_mark` line.

## 4. What the reviews of the fixes found that the review had not

- After a squash merge the documentation commands recommended going on on the old branch, and the next pull request could not be merged. A discarded capture could be lost there without a word.
- The rule first written for the code check took an old commit after a squash merge, or called the right one incomplete.
- A stash offered by one unit's run took the answers of another unit's unfinished walk.
- A last click that ended in an error could still pass a page, by the answer `differs`.
- A one-off edit let a major style finding pass without a question.
- `/docs-audit` would have kept one of two `status:` lines without a word, and one of two blocks.
- `/docs-init` could write its scaffold's branch without a base on the host, where *Skip* was answered.
- Three forms of a link got past the first version of the new gate.
- The branch for the documentation was cut from wherever the clone stood by then, so another branch's files could slip into the pull request.

## 5. Not verified

- **No live run.** No agent has followed the new texts. `docs/superpowers/to-test-on-real-project.md` holds the runs to make, the demo's route first.
- **No host.** No pull request was opened, no workflow ran on a runner, and `gh` was not asked for one.
- **Nothing but the scripts' self-tests runs on macOS**, on the pull request. zsh and Windows were not tried. git was 2.56.1 throughout.
- **Tools that were not there:** Vale, markdownlint, Docusaurus and VitePress. The new pages of a scaffold were not linted.
- **The lanes' own figures** in section 3 were read in their reports and not repeated.
- **How often a second audit passes a surface over** (E7-22) is not known; AUDIT-TWICE in the list of live runs measures it.
- **Known limits** stand in `docs/superpowers/to-fix.md`: LANDED-UNIT-READ, LANDED-BRANCH-READ, AUDIT-READS-PAGES, and SELF-GROUND-DV-DC, which changes with this release.

## 6. After the last review of the whole

- **The review of the whole**, at `a3ca9a3df`, by a reader who had built none of it: ready with edits, no Critical finding, 3 Important, 5 Minor, 4 Nits. Two of the Important ones and four of the Minors were in the release's own texts, and are mended there. The third Important one was the order of two releases: three commands cited a loop that `workflows-core` holds since 1.141.0 alone. Each of the three writes the loop out now, so no order matters.
- **The rest of that review** is in the tree: Minor 3 and Nit 1 in `finish-and-handoff.md` §6.2, Nit 2 in `release-notes.md`, Nit 3 in `workflows-core`'s rule for a stash, and Nit 4 in the release's texts.
- **`main` was merged** at `f9ac20e58`, with the known defects' batches K3 and K6. Ten places in five files were settled by hand, and the passages both sides had changed in twenty files were compared. The stop on a PRD that is not in its folder was run again over 14 states, its commands taken from both files by program. This branch had dropped three things `main` did there; they are back.
- **Two losses of a person's text were found on the way** and mended: with git's `merge.autoStash` set, a pull left conflict markers in a file and the run went on; and `/docs-init`, bringing an empty clone up to its `origin`, wrote over a file the repository ignores. The second had never been released.
- **The same reader read the merge** and the two commits after it: no Critical finding, 1 Important, 1 Minor, 2 Nits. The Important one had come with the merge: `/document` recorded its base branch as a full ref, and would have opened no pull request. It is mended in the last commit, and the squash was run beside a tag of the branch's name.
- **Not checked of the merge:** no agent, no host, no macOS, no zsh; and the twenty files away from what either side had changed.
- **The last commit:** `0a62c570a`, before the release files, over `main` at `f9ac20e58`, 106 files changed, 17915 insertions(+), 15876 deletions(-).
