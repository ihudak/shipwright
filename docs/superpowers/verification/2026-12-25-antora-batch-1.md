# Verification record: AsciiDoc pages on an Antora site, batch 1, and four walks of `/document`

**Releases:** `docs-workflows` 1.68.0, `workflows-core` 1.166.0, `prose-style` 0.10.6, `dev-workflows` 4.85.2. **What:** batch 1 of `docs/superpowers/specs/2026-12-24-antora-asciidoc-design.md`, by `docs/superpowers/plans/2026-12-25-antora-batch-1.md`: `/document` writes AsciiDoc pages on an Antora site; and what four walks of the command found, for every site. **Branch:** `release/antora`, one commit. Written on 2026-12-25, after the last check. `main` moved twice while this was joined, and one script was mended last, so not every check of section 2 ran on the last tree. *Last tree* is this commit's without this file. *Joined tree* is `main` at `79c2c6579` and the whole of this work but for the last mend of `adoc-page.py`; from there to the last tree only that script, `/epic-report` of `workflows-core` 1.165.1 and the release files change. A row says where another tree was meant.

## 1. The tree

- **V1.** On `main` at `9f54cd1ca`, without the release files and this one: 104 files, 13,372 insertions, 319 deletions. 43 files are new: `page-formats.md` in `workflows-core`; `adoc-page.py`, `asciidoc-page.md`, `component-build.md` and `component-profile.md` in `docs-workflows`; the sample site under `scripts/antora/`; the design, its plan and `.claude/rules/antora.md`. None was removed.
- **V2.** Programs that are new or changed: `adoc-page.py`, new, `key-discovery.py` and the hook `changelog-owners-reminder.py` in `docs-workflows`; in this repository `scripts/antora/check-sample.py`, new, `scripts/validate-catalog.py` and `scripts/selftests/hook_isolation_selftest.py`. No other script of a plugin changed.
- **V3.** Two parts: what the walks found on every site, and the Antora part on top of it. They were joined on `feat/docs-asciidoc`, with eight places in conflict in four files, and `main` came in several times. While this release was joined, one step of the workflow file was red: *Every plugin's copied scripts are the same* took a line of the one redaction rule, which `adoc-page.py` holds byte for byte, for a call of `run-folder.py`. The step passes over that one line now. Four planted faults were each still found: a script that names `run-folder.py`, a missing `git-read.py`, a missing `run-folder.py`, a copy that differs.
- **V4.** What a run on a Markdown site reads more, in characters, against `main`: `document.md` 9,123 beside 514,103; `doc-planner` 5,165 beside 37,929; `doc-writer` 2,988 beside 40,453; `doc-reviewer` 2,241 beside 30,422; `docs-style-checker` 1,550 beside 32,177; `doc-location-finder` 1,292 beside 13,551; `diff-summarizer` 970 beside 36,140; `followup-emission.md` 2,807 beside 22,792; `source-truth.md` 1,741 beside 53,073; `gate-ledger.md`, `finish-and-handoff.md`, `toolchain-preflight.md` and `render-verification.md` 2,797 together. Some 7,000 of the first file, and up to 1,300 in each of five agents, are the Antora part, each paragraph opening with its condition. `markdown-unchanged.py`, the plan's program, held the Antora part to the walks' part: against `e30eaac86`, with 125 pairs, it names three places, and all three are one paragraph: the sentence on a tool's own words in `phase-handoff.md` §2.7, approved by the maintainer on 25 December, its generated copy, and that copy's count of lines. That sentence is meant for every site. Before it came in, the program ended with 0. It takes a new paragraph only where that opens with its condition, and names every other change that no pair allows; each pair is a change made on purpose, for every site.

## 2. The self-tests and the gates

On Python 3.11.17, as GitHub's run has it, by the workflow file's own lines, `.github/workflows/validate-catalog.yml`, three at a time. In every shell in which npm could run, it was offline, its notifier off and its registry a dead address.

| What | Result |
|---|---|
| The gates | nine now, *Every plugin's copied scripts are the same* among them: all pass, no warning. Last tree |
| Every other step of the workflow, but those of the rows below | 64 with the gates among them, none failed. Joined tree. Again on the last tree, each that reads what changed since: the self-test of `/epic-report` (57), the catalogue's own, the inline-Python gate, `run-shipped.py --check`, `skill-listing.py`, `mutants.py --check` (1,072, 0 stale), `origin_url_selftest.py` and `answer-recommended.py` (75) |
| The sample site, whole, with Antora 3.2.3 | 39 cases, all as recorded. Last tree |
| `adoc-page.py --selftest` | 65 cases, all pass on Python 3.9.25, 3.11.17 and 3.15.2. Last tree |
| `check-docs.sh --selftest`, `after-merge.py --selftest` and `session-branch.py --selftest`, whole | 484 cases, 1,570 checks in 42 groups, and pass. Before `main` came in: no script of theirs has changed since, nor a text they read |
| The diagram gate and its self-test, on a copy of the tree | 58 blocks in 1,676 files parse. Last tree |
| `specs-git.py --selftest`, by group | 11 of the 12 groups that read a text this changes, 1,325 checks, pass: `lines` 174, `replay` 119, `ask` 68, `rom` 77, `bcheck` 174, `hprep` 103, `hact` 128, `hpr` 141, `tail` 76, `tail_followups` 97, `skill` 168. Joined tree; `tail` and `tail_followups`, with `ask`, before `main` came in |

## 3. What a real Antora said

`scripts/antora/answers.json` holds 41 answers: 39 cases that are built in every run, and two looked at once by hand, `p6-npx` and `p7-worktree-3.1`. Each entry says beside its answer what the design had assumed: all hold but one, `f-log`, which does not and is kept as built.

- **How a product's text is escaped**: 196 builds, 19,590 texts, and 14,855 pairs of texts that meet. None was shown otherwise than given. The reviewer then found three where a sign the writer puts behind a text completes one in it. They are marked now, each with a row, and on the final script a part of the proof was built again: 40 kinds of the writer's markup around 74 texts, some 5,000 cell endings, and 83,480 places for a backslash before a brace.
- **Whether an error is older than the run** (`adoc-page.py faults`) was held to a second build, of the site as it was: random sites under random changes. 880 of them, about 6,400 errors called old, one wrongly; after the first mend 490 more, three wrongly; after the second mend 210 more, 1,694 errors, none. The last review found three rarer ways by hand, such as a page that loses its older name while the line still stands in the file; after their mend, 69 more sites were built before and after a change, none wrongly, and 15 of 18 ordinary runs on a site with old dead links were told that they are old. The other three edit the very page that holds the dead link, and open a draft. The usual runs are the sample's case `old-faults`.
- **The page check on pages of authors who know AsciiDoc**, Antora's own documentation: 30 false alarms in the first version, none now.

## 4. The walks

Four, by agents that had the texts of the command and its agents alone, on a scratch shop with two repositories, its specs repository and its documentation: twice on an Antora site and twice on a Markdown one, each with a real build, a review and a pull request's text at the end. The second pair followed the texts mended after the first. Each of the second pair put 15 questions to its person; by the texts as they stand now it would be 15 on the Markdown site and 14 on the Antora one. What they found is mended, or left by name in the reports.

**They stand in place of the live tests the plan asks for** (its Task 14, step 2). A program that runs the installed command was not allowed here.

## 5. Not verified

- **No run of the installed command.** `docs/superpowers/to-test-on-real-project.md` holds the runs to make; DOC-MARKDOWN and ANTORA-FIRST-RUN come first.
- **No real Antora site**, no playbook in another repository, no container as the build, no Antora 3.1 but for one look at a linked worktree.
- **No real Vale over `.adoc` pages.** Which linter counts there rests on its documentation.
- **What was mended after the second walks**, the rule on old faults among it, was read, and followed by no agent.
- **The other groups of `specs-git.py --selftest`**: the other 29 of 40, `status`, `branch_merged`, `settle`, `login`, `branch_key`, `push_scope`, `owner_repo`, `handoff`, `mode`, `state`, `gate`, `end`, `land`, `start`, `midrun`, `rom_stop`, `rom_repair`, `locate`, `links`, `ahead`, `tail_feedback`, `tail_cost`, `tail_resume`, `tail_end`, `inert`, `undo`, `leak`, `leak_table`, `selftest`, were not run here. No script of the specs repository's git changes against `main`. GitHub runs them. `end` is the twelfth that reads such a text, `phase-handoff.md`: on a busy machine it had not ended after eighteen minutes, with no failure.
- No macOS. On Python 3.9 one case of `key-discovery.py --selftest` fails, on `main` too: UTF8-RESTART-39 in `docs/superpowers/to-fix.md`.
