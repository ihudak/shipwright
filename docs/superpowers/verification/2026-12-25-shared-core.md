# Verification record: the shared core, and a fourth release on symbolic links

**Releases:** `workflows-core` 1.159.0, `product-workflows` 3.119.0, `dev-workflows` 4.84.3, `docs-workflows` 1.66.6, `security-workflows` 0.15.9, `guideline-reviewers` 1.3.4, `prose-style` 0.10.5. **What:** more commands that follow no symbolic link somebody else made; and what the full review of 2026-12-24 found in the shared core: folder addresses, scans, the weakness classes, `/frames`, `/prompt`, `/after-merge`, and this repository's gates. **Branch:** `release/core-review`, one commit. Written on 2026-12-25, after the last check. The checks of section 2 ran on the same tree without this file.

## 1. The tree

- **V1.** On `main` at `5ea7b0960`, without the release files and this one: 184 files, 4,763 insertions, 985 deletions. Three files are new, all in `workflows-core`: `references/prompt-corrections.md`, `scripts/frame-pictures.py` and `scripts/open-copies.py`. None was removed.
- **V2.** Other scripts of a plugin that changed: `git-read.py`, `tree-snapshot.py` and `run-folder.py` with their copies, `weakness-classes.py`, `sibling-epics.py`, `after-merge.py`, `after_merge_report.py` and `specs-git.py` in `workflows-core`; `architecture-harvest.py`, `evidence-check.py`, `ledger-evidence.py` and `split-rows.py` in `product-workflows`; `check_guidelines.py` in `guideline-reviewers`. `session-branch.py` is `main`'s, and so are the other scripts of the specs repository's git.
- **V3.** Seven parts, each built on a branch of its own, and `main` joined twice. Twelve files conflicted, most in lines where one side had changed quotes and the other words. Every one was merged by meaning.
- **V4.** Eight places were mended while they were joined, where one part had made a sentence of another false or left a state open: `addressing.md` §3, `grilling-technique.md`, `prompt-corrections.md` §2 twice, `branch-copies.md` §1, `frames.md` Phase 3, and `branch-naming.md` §2.3 and §5.

## 2. The self-tests and the gates

Run by the workflow file's own lines, `.github/workflows/validate-catalog.yml`, three at a time.

| What | Result |
|---|---|
| The eight gates | 8 of 8, no warning |
| Every other step of the workflow, but those of the rows below | 50 steps, all pass |
| `check-docs.sh --selftest`, whole | 484 cases, pass, on the script and the fixtures as they are here; it reads nothing else |
| The diagram gate and its self-test, on a copy of the tree | 58 blocks in 1,611 files parse |
| `after-merge.py --selftest`, whole | 1,568 checks in 42 groups, pass, on the merge of `main` at `5ea7b0960`. It loads no file that has changed since |
| `session-branch.py --selftest`, whole | pass, on the same merge. Neither the script, which is `main`'s, nor the text it reads has changed since |
| `specs-git.py --selftest`, by group | 20 groups, 2,806 checks, pass: `skill` 168, `lines` 174, `locate` 116, which holds the program of `addressing.md` against the script on 26 folders, `gate` 69, `end` 318, `replay` 119, `ask` 68, `rom` 77, `bcheck` 174, `hprep` 81, `hact` 102, `hpr` 140, `tail` 76, `tail_feedback` 86, `tail_followups` 97, `tail_cost` 227, `tail_resume` 55, `owner_repo` 477, `links` 108, `undo` 74 |
| Nine scripts with names that differ only in case refused, as on macOS: `weakness-classes`, `sibling-epics`, `frame-pictures`, `open-copies`, `tree-snapshot`, `run-folder`, `git-read`, `evidence-check`, `architecture-harvest` | pass, on the scripts as they are here |
| `mutants.py --check` | 992 mutants, 0 stale; the two on the changed functions of `specs-git.py` were run, and both are caught |

## 3. How it was checked

- **The security part, from both sides**, on scratch repositories, honest and hostile: the test of a file's path on 19 cases by five routes each, and the test before an install on 31 layouts. The first forms of both refused honest repositories; the reviewer found it, and neither was in any release.
- **The program that turns a key into a folder**, old against new, on some thirty trees, with an old folder that names no key among them: the way on that the stop names was run, and resolves.
- **The frame sets through the real handoff, the corrections through the real start and end of a run**, on scratch repositories with a local `origin`.
- **Each part was reviewed by an agent that had not built it**, in one to four rounds. Two more agents, who had built none of it, then read the joined release, one of them the first phases of `/specify` and `/brd-reconcile` whole. They found nothing Critical. Their three Important findings, their Minor ones and their Nits are in.
- **New cases of the self-tests failed before their fix**, where a fix answers a fault.
- **The status line's self-test**: with a machine named as the runner on which the macOS run of #334 was red, the old file fails its case and the new one passes all 239.

## 4. Not verified

- **No live run, and no agent has followed the new texts.** `docs/superpowers/to-test-on-real-project.md` holds fourteen items; FRAMES-PICTURES, PROMPT-RIGHT-COPY and FETCH-ONLY come first.
- **The rule that a run tests a file it names itself** is an instruction. Its test was run; whether a run makes it was not seen.
- **The words put in after the two last readers** were read by the agent that put them in. Run on scratch repositories: what they say of a folder without a key; of a new page below a linked folder; of a switch that ends at the run's own gate, in five states of `/brd-package`, `/brd-interview` and `/brd-split`; and `/specify`'s look for a newer PRD-level specification.
- `qmd` was not run, nor git-lfs, for which a stand-in filter was used. The two weekly workflows were not run on GitHub. No real hosting service was asked for a repository whose default branch is a handoff's.
- **The other 18 groups of `specs-git.py --selftest`** were not run here: two functions of that script change against `main`, and the groups that reach them are in the table. GitHub runs them.
- No macOS and no zsh.
