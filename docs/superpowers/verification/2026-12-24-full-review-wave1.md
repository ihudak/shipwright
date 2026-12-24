# Verification record: the full review's first wave

**Releases:** `workflows-core` 1.136.0, `dev-workflows` 4.78.0, `product-workflows` 3.109.0, `docs-workflows` 1.61.2, `security-workflows` 0.13.34, `prose-style` 0.9.0, `acli` 0.1.7. **Findings:** `docs/superpowers/reviews/2026-12-24-full-review-wave1.md`. **Branch:** `fix/full-review-wave1`. Written on 2026-12-24. Sections 1 and 2 are the tree before the whole-branch review; section 6 is what came after it, up to the pull request.

## 1. The tree, at `d2fac10bc`

- **V1.** On `main` at `c26cf76bf`: 152 commits over it, 23 of them merges; 152 files, 5,384 insertions, 1,773 deletions. The release files came after, in one commit.
- **V2.** `plugin.json` and `marketplace.json` agree on the seven versions. `guideline-reviewers` has no change.
- **V3.** One new file, `plugins/dev-workflows/scripts/test-reports.py`. No command, agent, reference, hook, skill or page was added, removed or renamed.
- **V4.** The four copies of `run-folder.py` are equal byte for byte.
- **V5.** 392 findings: 195 fixed, 11 in part, 42 on two branches that wait for an answer, 142 that wait for an answer, a design or a later release, 2 in `to-fix.md`.
- **V6.** The skill listing takes 5,511 characters by the recipe of `docs/maintainers/rationale.md`, § skill-listing-figure.

## 2. The self-tests and the gates

| What | Result, at `d2fac10bc` |
|---|---|
| `bundle-scan.py --selftest` | 206 cases, 0 failed |
| `run-state.py --selftest` | 271 checks |
| `lineage.py --selftest` | 120 passed |
| `run-folder.py --selftest` | 76 passed |
| `question-registry.py --selftest` | 31 of 31 |
| `test-reports.py`, `architecture-harvest.py`, `architecture-apply.py`, `promotion-signals.py`, each with `--selftest` | pass; they print no count |
| The eight gates | 8 of 8 at `c59c78312`; with the release files, all but `check-docs` again |

The first full run of the gates, at `6aea5a551`, found seven documentation faults that the lanes' quick runs leave out: the lanes ran six gates of the eight. They were fixed in `c59c78312`. The complete CI list runs on the pull request.

## 3. How it was checked

- **The findings.** One reviewer for each of the 18 slices wrote down the state, the steps and the wrong result. A second one read or ran every BLOCKER and MAJOR, and many of the rest. None was refuted. Several proposed fixes were wrong as written and were replaced before anything was built.
- **The fixes.** Sixteen lanes, each with files of its own, each built by one agent and reviewed by another, in one to three rounds. Fourteen of them are on this branch.
- **The commands.** The lanes ran the command lines they changed in scratch repositories, with names that hold `$(…)`, a backtick, quotes, a leading dash and a line break. The prose around them was traced by reading.
- **The scripts.** New rules have a self-test case each. The lanes broke them once each to see the case fail.
- **The test baseline** was run with Gradle 8.14.4, Maven 3.9.9, Jest 29, Vitest 3, Turborepo 2 and Nx 21, in a scratch home.
- **`/brd-package`'s script** read a copy of the demo's bundle. It reported what it had reported before, and nothing false beside it.
- **By hand, for this record:** `git fetch` runs the program `core.fsmonitor` names, and `lineage.py` cuts a decision at a `# ` line in its code block. Both stand in `to-fix.md`.

## 4. What the reviews of the fixes found that the review had not

- A line of another author's text could end a here-document, wherever a run passes such a text to a script. The family used a fixed word there.
- A test run could be read as green on an earlier run's reports, or on a build cache.
- A run lost at its last question left part of its files behind, and the next run landed the rest without a word.
- `/brd-package` would have sent an editor's backup that stood in the bundle's folder.
- An answer undone at the end of a sitting left what it had settled on other questions.
- `/design`'s *Start fresh* would have written over a design without a copy.

Two rulings of the controller's were wrong and were taken back: that *Start fresh* may write over a design, and that nothing is asked where the specs repository has no `origin`.

## 5. Not verified

- **No live run.** No agent has followed the new texts. `docs/superpowers/to-test-on-real-project.md` holds the runs to make, the demo's route first.
- **Nothing ran on macOS, on Windows or in zsh.** CI runs the self-tests on macOS once the pull request is open. git was 2.56.1 throughout.
- **Tools that were not there:** git-lfs, Karma, Playwright, Mocha, SwiftPM, Vale and `acli`. What the texts say of them is from their documentation. GitLab's and Bitbucket Server's refs were imitated in a scratch repository.
- **The lanes' own figures** that are not in section 2 were read in their reports and not repeated.
- **Held back:** the fixes of `security-workflows` and `guideline-reviewers` wait for an answer each, and so does the one to `phase-handoff` §2.7. All three came in the next release: `docs/superpowers/verification/2026-12-24-full-review-scan-and-guidelines.md`.

## 6. After the whole-branch review

- **The review of the whole branch** read it at `6aea5a551`: no Critical finding, 3 Important, 4 Minor. The first two were a value an agent returned and a repository's file names, still unquoted in commands of `/design`, `/idea`, `/create-ard`, `/implement` and `/fix`. The third was a specification left half revised by a stopped `/update-spec`, which read as finished. All seven are fixed.
- **An independent check of those fixes** found more places of the first kind in `/implement` and `/design`, and one in the shared rule for saved scans: 2 Important, 6 Minor. A second look at their fixes found that the new quoting rule named no exception for what a command itself has to expand: 1 Important, 2 Minor. All are fixed. The last three edits were made from the reviewer's own wording and read by nobody else since.
- **Run for it:** the search `/fix` makes for its debug lines, over a file named `users.$userId.tsx`, printed nothing and exited 1 as it stood, and finds the line now; the other quoted forms ran on names that hold a space, a `$` and a `'`.
- **`main` was merged twice more**, at `9c6fcff19` and at `93478f4da`. `docs-workflows` and `security-workflows` were numbered again, since `main` had taken their numbers.
- **On `eb463a20a`**, the last merge: the eight gates pass, `check-inline-python.py` finds 138 programs and none without its flags, `mutants.py --check` 614 and none stale, `run-shipped.py --check` named one self-test, `bundle-scan.py`, and none after its fix. The ten self-tests of the scripts this branch changes pass, with the figures of section 2. `bundle-scan.py`'s then got one setting, `maintenance.auto=false`, and passed again with 206 cases.
- **Not in the figures of V5:** the points of this section, which are no findings of the list.
- **The pull request's first run on macOS** passed 32 of 33 self-tests. `promotion-signals.py`'s failed over its own test data: two file names that differ in case alone are one file there, and git keeps the first spelling. The names are apart now; the program is unchanged.
