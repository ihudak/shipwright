# Verification record: the full review, the demo route

**Releases:** `product-workflows` 3.111.0, `workflows-core` 1.143.0, `dev-workflows` 4.79.0, `security-workflows` 0.15.0, `docs-workflows` 1.63.0, `prose-style` 0.10.0, `guideline-reviewers` 1.3.1. **Findings:** `docs/superpowers/reviews/2026-12-24-full-review-wave1.md`. **Design and plan:** `docs/superpowers/specs/2026-12-24-brd-carry-design.md`, `docs/superpowers/plans/2026-12-24-brd-carry-batch1-2.md`. **Branch:** `fix/demo-route-review`. Written on 2026-12-24. Sections 1 to 5 are the tree at `806e4990a`, before the architecture commands' branch came in; section 6 is what came after it.

## 1. The tree, at `806e4990a`

- **V1.** On `main` at `9a7786e01`: 156 commits over it, 28 of them merges; 158 files, 6,668 insertions, 2,336 deletions.
- **V2.** Two new files, the design and the plan. No command, agent, reference, hook, skill, script or page of a plugin was added, removed or renamed.
- **V3.** The copies of `git-read.py` (5), `bounded.py` (5), `tree-snapshot.py` (4) and `run-folder.py` (4) are equal byte for byte, by their object ids.
- **V4.** Of the 392 findings of the first wave, 246 were fixed before this release and 355 are with it. One more is fixed in part (P6-4). The other 36 are 1 BLOCKER (P10-1), 16 MAJOR, 16 MINOR and 3 NIT; counted from the record's own lines.
- **V5.** The skill listing takes 5,525 characters by the recipe of `docs/maintainers/rationale.md`, § skill-listing-figure, as on `main`.

## 2. The self-tests and the gates

| What | On the joined branch, `a2b235bf8` | On the last commit |
|---|---|---|
| `bundle-scan.py --selftest` | 223 cases; 224 at `d938f343e` | 224 cases |
| `split-rows.py --selftest` | 39 | 39 |
| `lineage.py --selftest` | 124 | 124 |
| `sibling-epics.py --selftest` | 324 checks | 324 checks |
| `register.py --selftest` | 179 | 179 |
| `review-diff.py --selftest` | 263 checks | 263 checks |
| `secret-scan.py --selftest` | pass | pass |
| The four architecture scripts and the scaffold | pass, on their own branch | pass |
| `specs-git.py --selftest`, the group `skill`, which reads three of the commands | 168 checks | 168 checks |
| `key-discovery.py --selftest`, `hook_isolation`, `preload_context` | 82; pass; 24 | 82; pass; 24 |
| `run-shipped.py --check`, `mutants --check`, `check-inline-python.py` | pass | pass |
| `check-docs.sh --selftest` | 442 of 442, in shards | not run again: the script has not changed since |
| The changed scripts' self-tests as on a file system that does not tell capitals apart | 11 scripts pass, on `df2953804` | 12 scripts pass, `key-discovery.py` among them; `bundle-scan.py` writes such a pair on purpose |
| The eight gates | 8 of 8 | 8 of 8 |
| The diagram gate | 57 blocks, on `9d9a5ab9e` | 57 blocks |

The complete CI list and the macOS run follow on the pull request.

## 3. How it was checked

- **The findings.** A second reader had checked every BLOCKER and MAJOR of the wave, and many of the rest, before a fix was built. The maintainer's answers to 35 questions and to the design came on 2026-12-24. The design was reviewed twice and its plan before it was built, and the plan's later part once more.
- **The fixes.** Eight lanes for the findings, three branches for the design and one for the confirmations of `/brd-reconcile`, each built by one agent and reviewed by another, in one to three rounds.
- **The join.** One builder put the pieces together with the texts each lane had worded for another, and walked one slice through the result. A reviewer then read them as one: no Critical finding, 6 Important, 5 Minor, 3 Nits. A builder mended them and read `/brd-interview` and `/prd-ground` from the first line to the last. The review of that round found 5 Important, 4 Minor and 3 Nits, and its second look 1 Important and 4 Minor. All are in the tree.
- **The install rule** (D5-1, D5-2, D5-22): npm 11.21.3, pip 26.2.2 and uv 0.13.5 against a registry on the local machine and git repositories in scratch, with a mark that shows whether a package's own code ran. An npm without the option was made and tried too.
- **`/brd-split`:** forty requirements through the real script, a second run for the one put off, a revised document, a removal, and the files an earlier release wrote. 18 single changes to the script and 18 more after its review: one lives, a guard on a name that git refuses by itself.
- **`/prd-ground`:** four runs over two repositories with a reworded requirement, by small programs that apply the edited rules. No finding was superseded twice, and none answered old words.
- **`/epics`:** the comparison by id on two PRDs of an earlier run, 207 requirement rows and eight Epics: nothing uncovered, as their coverage files say.
- **The customer's review:** an earlier review of the demo's customer, row by row on paper: 26 decisions, 21 before this release, each "no" with a place, none twice in the list for a person. Its walk takes 8 screens. The walk was cut off, taken up again, taken over by a second run and given changed records in between, with the shipped script.
- **What the next package asks:** one slice of 26 requirements, one for each state, over four packages, each scanned by the shipped script.
- **A half-written PRD:** 33 states of a specs repository, with the shipped scripts, before and after. The review of a PRD: 14 kinds of customer's decision against each way a PRD can treat it.
- **The follow-ups and the register** (D4-1, S1-2, S1-4): eleven new self-test cases, 46 single changes to the rules, each caught, and registers of seven earlier versions read by this one and the other way round.
- **The numbers of ADRs** (P11-6): 24 forms and mixtures of file names, two clones that propose at once, and an `origin` that never answers.
- **The kept answers, once more:** the last reader played the walk with the shipped script and the command's own program on an earlier register: a kept answer comes back to a second session, the first session's next write is refused, and a change in a record the question names brings the question back.
- **The lint commands** (Q1-33): 31 commands held against the table of programs by a small program; the real Prettier in two versions.

## 4. What the reviews of the fixes found that the review had not

- A path of the operator's machine, the login name with it, could reach the customer inside a converted document. It was older than this release.
- `/implement` and `/fix` had the install fault of `/vuln` too, and no place that said what an install had skipped.
- A push could land on a branch of a colleague's that only `origin` had; one rule holds that for every command that names a branch, since `workflows-core` 1.142.0.
- A decision could count as confirmed by a finding the second check could not settle.
- A slice that had given a requirement up by a re-cut could never be packaged again.
- A rejection the team kept its position against was seen by nobody after the interview: `/create-ard` and `/specify` built on the team's side.
- A fix decided later never closed after its merge, and a new follow-up could equal a ticked one, so nobody took it up.
- Two of the architecture scripts' patterns could run without end on a file name, and names went out unfiltered.
- Fetches of `/conformance`, `/scan`, `/prose-review-pr`, `/design`, `/specify` and the architecture commands deleted branch references in the user's clone.
- `--no-prune` alone would have broken `/prose-review-pr`'s search for a pull request.
- A rule written on the way would have called a live answer of the customer's "nothing". The demo's own register held one.

## 5. Not verified

- **No live run.** No agent has followed the new texts. `docs/superpowers/to-test-on-real-project.md` holds the runs to make, the whole route first.
- **No host.** No pull request was opened, no workflow ran on a runner, and no `gh` or `glab` was asked.
- **Nothing but the scripts' self-tests runs on macOS**, on the pull request. zsh and Windows were not tried.
- **Tools that were not there:** pnpm, yarn, Composer, pipenv, Poetry, Maven, Gradle, .NET, Go and Cargo for the install rules; the linters other than Prettier; Claude Security for the scan.
- **What an agent makes of a reading:** whether two of the customer's decisions bear on one another, whether a new decision gives the customer all they asked, and which sentence drops a requirement, are read from the texts and held by no program.
- **The long commands** `/brd-intake`, `/brd-package`, `/brd-split`, `/create-ard`, `/specify` and `/epics` were read as one with the rest at the places the changes meet, not from the first line to the last.
- **The lanes' own figures** in section 3 were read in their reports and not repeated.
- **Known limits** stand in `docs/superpowers/to-fix.md`, *From the full review of 2026-12-24, the demo route* and at the end of *Accepted*.

## 6. After `806e4990a`

- **The architecture commands' branch**, `fix/review-a-arch` (P11-2, P11-6, P11-12, P11-18), came in with `0b778144e`, after four rounds of its own review; a fifth read the merge and found 2 Minors, which are in (`433b603c3`). The eight gates, the shipped scripts' check, the inline programs and the mutants passed on `0b778144e`.
- **`main` was merged** at `043d00109`, with `docs-workflows` 1.62.1: no text of this release meets it.
- **The last review of the whole**, by a reader who had built none of it. At `806e4990a`: ready with edits, no Critical finding, 2 Important, 5 Minor, 3 Nits. The architecture commands at `0b778144e` and the release's own texts: no Critical finding, no Important one, 4 Minor, 1 Nit. All are in but two Minors that no text can close: a machine on an earlier release undoes what the customer settled, and the package's scan does not see the path of a code clone outside a home folder. Both are under *Accepted* in `to-fix.md` (OLDER-MACHINE, HOME-PATH-UNSEEN).
- **The last edits**, `6f35f9584`: 22 files, 56 lines in and 38 out. The command that puts a requirement back was run in bash, in a folder whose name holds a space and a quote: one cell written, and a second run refused. `split-rows.py`'s 39 cases and the eight gates passed. No run of `uv` was made for the tests' packages.
- **The last commit:** `e18b81444`, before the release files.
