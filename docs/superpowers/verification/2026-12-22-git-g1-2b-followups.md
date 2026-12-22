# GIT-G1 Part 3 batch 2b's follow-ups — the three items the maintainer decided — `workflows-core` 1.118.2, `product-workflows` 3.99.19 — verification record

**Plan:** `docs/superpowers/plans/2026-12-22-git-g1-2b-followups.md`, seven tasks (a baseline, four for the three fixes, the release, this record), with rulings R1 to R9. **Spec:** the three entries the maintainer decided at batch 2b's landing (2026-12-22), filed in `docs/superpowers/to-fix.md`'s section *From GIT-G1 Part 3 batch 2b — any machine*: PREPARE-ASKS-BEFORE-CONSENT, option (b) — `handoff prepare` asks no moving question before the consent array, the move alone asks; LATER-DECLINE-STOP, option (a) — `specs-git.py end` prints the *Declined by the user* row for a `--later` decline no call printed; M4-ENDING-EARLY, option (a) — `/brd-package`'s *Ending early* names the handoff line its end prints, the other eight commands left to TAIL-G1's batch 2. **Release:** `workflows-core` 1.117.0 → **1.117.1** and `product-workflows` 3.99.16 → **3.99.17**, each section dated 2026-12-22; no other plugin's files change. **Branch:** `fix/git-g1-2b-followups`, cut from `origin/main` at `a92764081` (batch 2b landed); `origin/main` moved twice while it was open, and each move was merged in — `c504fcc04` at `104fb907a` and `18cca6a7e` at `553a48aca` — and the release was redone above the second (ledger line 92).

**Measured at `4fa79fe37`**, the head the re-release left once its review was in (ledger line 95), on a working tree that adds this record and changes nothing else. It was written after the final whole-branch review, its fix wave and that wave's re-review, and after the re-release and its review — written last, as `CLAUDE.md` asks of a verification record. Nothing here is copied from another record, the plan or a report: each figure was measured on the tree or the commit named beside it, by the command named, or is cited to the log or file that holds it, and says so.

**Updated after `origin/main` moved three more times.** The section *The third merge of `origin/main`, and the re-release above it* records the merge `f4ede75f4` of `365ae167d`, whose `product-workflows` 3.99.17 took this release's number, and the re-release `505f3e192` at `workflows-core` 1.118.1, `product-workflows` 3.99.18; it was measured on `505f3e192`. The section *The fourth and fifth merges of `origin/main`, and the re-release above them*, after it, records the clean merge `5f6e8209e` of `1c7c5ea47`, the landing's commit and review, the merge `3cc3721ac` of `bec34ebfd`, which published 1.118.1 and 3.99.18 itself, and the re-release `40efdb4d4` at **`workflows-core` 1.118.2, `product-workflows` 3.99.19**, the versions the title gives; it was measured on `40efdb4d4`. Each supersedes every figure above it that its merges or its re-release moved.

**No machine-local path.** This record names no home directory, user, host or temporary folder. `W` is the run's workspace, `.superpowers/sdd/2026-12-22-git-g1-2b-followups/`, git-ignored and kept until the worktree is removed (ledger line 98); it holds the task briefs, `constraints.md`, the census (`census.md`, `bytes-base.txt`, `groups-base.txt`), every task report and review, the final review (`final-review.md`), the fix wave's report and re-review, the re-release review and the controller's ledger, `progress.md`. A "ledger line *n*" is `progress.md`'s line *n*. `<scratch>` is the controller's scratch folder for this batch, outside the repository; each task's scratch is `<scratch>/t<n>/` (`t6b` for the re-release, `fw` for the fix wave), and this record's is `<scratch>/t7/`. `<scratch-2b>` is batch 2b's scratch folder, beside `<scratch>` and outside the repository too, from which section 5 reads one probe run. None of `W` and the two scratch folders is in the tree, so their files are cited by name. `.worktrees/2bfu-final`, which the closing section names, is a repository-relative folder: the detached snapshot worktree the controller made at `40efdb4d4` to run the final chain in, removed after it (`git worktree list` no longer names it). Short names: PH `plugins/workflows-core/references/phase-handoff.md`; SRG `plugins/workflows-core/references/specs-repo-git.md`; the script `plugins/workflows-core/scripts/specs-git.py`; the module `plugins/workflows-core/scripts/specs_git_handoff.py`; the skill `plugins/workflows-core/skills/specs-git/SKILL.md`; the selftest `scripts/selftests/specs_git_selftest.py`; the mutants file `scripts/selftests/specs-git-mutants.json`; TF `docs/superpowers/to-fix.md`; the to-test file `docs/superpowers/to-test-on-real-project.md`; `wcount` the controller's wrap-insensitive census, `<scratch>/wcount.py`.

**Where each figure comes from.** Sections 1 to 7 were measured on 2026-12-22 by the command beside each figure, save where a sentence names a run this record did not repeat: then it names the run, its log and the commit it ran on. Sections 8 and 9 state the rulings and the reviews as the ledger and `W`'s files hold them. Section 10 reads the gate chains' logs. A command that names `HEAD` or `origin/main` read them as they stood when its section was measured — `4fa79fe37` and `18cca6a7e` for sections 1 to 11, `505f3e192` and `365ae167d` for the third merge's section, `40efdb4d4` and `bec34ebfd` for the fourth and fifth merges' — and, re-run later, gives its figure with those commits in their place; each later section's V1 to V4 name theirs. The section on the third merge was measured on `505f3e192`, by the command beside each figure. The section on the fourth and fifth merges was measured on `40efdb4d4`, the same way. The full chain with the docs self-test is the controller's, on the commit that adds this record (last section); this record does not claim its result.

## Where and how it was measured

- **The machine.** 12 cores (`nproc`), Linux 6.18.67, git 2.56.1, Python 3.15.2 as `python3`, Node 26.14.0, GNU bash 5.3.20. The load average stood between 2 and 6.5 while this record's runs went on beside the controller's chain (`uptime`).
- **Where.** Every command ran from the worktree's top level. Counts at earlier commits were read from git's object store, by `git ls-tree` and `git cat-file --batch`, with no checkout and no archive (`<scratch>/t7/swc.py`, below). `TMPDIR` was a folder under `<scratch>/t7/` for every command. Nothing was pushed, merged or switched, and no stash was used. No file was written into the worktree while the controller's chain ran in it (section 10); this record was copied in after the chain's exit line.
- **The remote.** `git ls-remote origin refs/heads/main` prints `18cca6a7eabc8aa730e786a0c899b6aa7f7d0ae1`, which is the local `origin/main` (`git rev-parse origin/main`): `origin/main` has not moved since the second merge. No `git fetch` ran.
- **No agent was dispatched** and no `claude -p` ran.

## 1. The tree

- **V1. The branch and the head.** Commands: `git branch --show-current`, `git rev-parse HEAD`, `git status --short`. Result: `fix/git-g1-2b-followups`; `4fa79fe37dc3941f52c98112fc76834824448dd4`; a clean tree until this record was written.
- **V2. `main`.** Commands: `git merge-base HEAD origin/main`, `git rev-list --count origin/main..HEAD` and `HEAD..origin/main`, the same with `--merges` and `--no-merges`. Result: the merge base is `origin/main`, `18cca6a7e`; **`HEAD..origin/main` counts 0**, so no merge is owed; **`origin/main..HEAD` counts 14**, 12 commits and 2 merges (15 with this record's commit).
- **V3. The commits on top of `main`.** Command: `git log --reverse --format='%h %s' origin/main..HEAD`, read against the ledger. Result, by task (each review and fix round in section 9):
  - **The plan**: `8ab423a5c`, committed after the plan review (ledger line 9). **Task 1**, the baseline: no commit.
  - **Task 2**, `prepare` asks no moving question: `9e9e55fc7`, its review round `b81aa94d3`. **Task 3**, fix 1's sweep and PREPARE-ASKS-BEFORE-CONSENT closed: `136e09883`.
  - **Task 4**, LATER-DECLINE-STOP: `d6fb81211`, its review round `18f28acbf`. **Task 5**, `/brd-package`'s *Ending early*: `3009de737`.
  - **The first merge of `origin/main`** (`c504fcc04`: the status line's icon spacing, `workflows-core` 1.116.1, one coupling bullet): `104fb907a`, with no conflict (ledger line 63).
  - **Task 6**, the release: `a1ecf2cf5` (a repair of Task 5's clause, which `check-citations` failed; ruling at ledger line 70), `adb846900` (the release, then `workflows-core` 1.116.2 and `product-workflows` 3.99.15), its review round `c27c44c17`.
  - **The final review's fix wave**: `b5120ef2f`.
  - **The second merge of `origin/main`** (`18cca6a7e`: Opus 5.6 and Sonnet 5.6 routing and prices, the macOS self-tests; `workflows-core` 1.117.0, `product-workflows` 3.99.15 and 3.99.16 among its releases): `553a48aca`, with six files in conflict: the two `plugin.json`s and the catalog took `main`'s versions, which the re-release then bumped; the two CHANGELOGs and the coupling file kept both sides, `main`'s text word for word (`W/task-6-report.md`, *Re-release on 18cca6a7e*; `W/rerelease-review.md`). **The re-release**: `4fa79fe37`.

  1 + 2 + 1 + 2 + 1 + 1 + 3 + 1 + 1 + 1 = 14.
- **V4. The files.** Command: `git diff --stat origin/main HEAD | tail -1`, `--numstat` and `--name-status`, grouped by area. Result: **`23 files changed, 810 insertions(+), 376 deletions(-)`**, one added (the plan) and 22 modified:
  - `plugins/workflows-core/`, 11 files (`+215 −184`): the script `+68 −43`, the module `+44 −76`, `specs_git_state.py` `+16 −16`, `specs_git_lines.py` `+5 −4`; PH `+18 −14`, its generated `reference-parts/phase-handoff/handoff-to-main.md` `+19 −15`, SRG `+6 −6`; the skill `+7 −8`; `docs/reference/references.md` `+1 −1`; its `plugin.json` `+1 −1` and CHANGELOG `+30`.
  - `plugins/product-workflows/`, 4 files (`+30 −10`): `commands/brd-package.md` `+9 −8`, its docs page `+1 −1`, its `plugin.json` `+1 −1` and CHANGELOG `+19`.
  - `scripts/selftests/`, 2 files (`+332 −157`): the selftest `+275 −140`, the mutants file `+57 −17`.
  - 6 others (`+233 −25`): `.claude-plugin/marketplace.json` `+2 −2`, `.claude/rules/plugin-updates-coupling.md` `+1 −1`, `docs/maintainers/rationale.md` `+1 −1`, the plan `+207`, TF `+18 −18`, the to-test file `+4 −3`.

  11 + 4 + 2 + 6 = 23. Nothing under `plugins/dev-workflows/`, `plugins/docs-workflows/` or `plugins/security-workflows/`, and neither `CLAUDE.md` nor `.github/` (`git diff --name-only origin/main HEAD --` over each prints nothing). **`scripts/` changed**, so `CLAUDE.md` § *Running the gates*' local exception does not apply: the docs self-test is owed, and runs in the controller's full chain (last section).

## 2. The release

- **V5. The versions.** Command: a reader of every `plugin.json` and its `.claude-plugin/marketplace.json` entry, by `git show <ref>:<path>`, at HEAD, `origin/main` and the base. Result:

  | Plugin | HEAD `plugin.json` | HEAD catalog | `origin/main` `18cca6a7e` | base `a92764081` |
  |---|---|---|---|---|
  | `workflows-core` | **1.117.1** | 1.117.1 | 1.117.0 | 1.116.0 |
  | `product-workflows` | **3.99.17** | 3.99.17 | 3.99.16 | 3.99.14 |
  | `dev-workflows`, `docs-workflows`, `security-workflows` | 4.73.7, 1.56.4, 0.13.21 | the same | the same | 4.73.6, 1.56.2, 0.13.20 |
  | `prose-style`, `guideline-reviewers`, `acli` | 0.8.7, 1.2.14, 0.1.6 | the same | the same | 0.8.6, 1.2.13, 0.1.6 |

  `git diff origin/main HEAD -- .claude-plugin/marketplace.json` shows the two version lines and nothing else. Each is a patch bump from what `origin/main` holds, as ruling R8 asks; the base's 1.116.0 and 3.99.14 moved on `main` meanwhile, which is why the release was redone (ledger line 92; section 8).
- **V6. The CHANGELOG sections.** Commands: `grep -n -m3 '^## '` of each released plugin's CHANGELOG; `git grep -c '^## .*Unreleased' HEAD -- 'plugins/*/CHANGELOG.md' | wc -l`; `git diff origin/main HEAD --` over the two CHANGELOGs, its removed lines counted. Result: `## [1.117.1] — 2026-12-22` (`workflows-core`, line 8, 30 lines before 1.117.0's heading at 38) and `## [3.99.17] — 2026-12-22` (`product-workflows`, line 8, 19 lines before 3.99.16's at 27); **0 `Unreleased` headings**; the diff removes **0 lines** from either file, so no released section is touched. The sections are dated 2026-12-22, the UTC day of this record (`date -u +%F`); a landing on a later UTC day re-dates both headings (section 11). Nothing gates a stale date.
- **V7. Sizes and descriptions.** Command: each file's `len()` read as UTF-8, as `scripts/validate-catalog.py` measures it, at the three refs. Result:
  - `CLAUDE.md` **34,479** at the base, on `main` and at HEAD: unchanged.
  - `.claude/rules/plugin-updates-coupling.md`, the one rules file changed: 19,579 at the base, 19,889 on `main`, **19,975** at HEAD — the release's bullet added at the top, and the 3.97.0 bullet, the file's oldest by `git log -S` (ruling at ledger line 73), deleted. **All 48 rules files are under 20,000** (`git ls-tree -r --name-only HEAD .claude/rules`); the coupling file is the largest, 25 characters under the warning (parked: ledger line 96).
  - **Every plugin's description is unchanged** against `main`, in `plugin.json` and the catalog alike, and equal between the two (the V5 reader compares them).
  - `python3 scripts/validate-catalog.py`: `0 error(s), 0 warning(s) across 1 repo(s).` (section 10's chain, step 2; and the quick gates, last section).

## 3. The selftest

- **V8. The full selftest.** Its PASS line, each from a log that holds it:

  | Commit | Line | Log |
  |---|---|---|
  | base `a92764081` | `specs-git selftest: PASS (3019 checks)` | `<scratch>/t1/base-chain.log`, the base chain's step 40 |
  | `adb846900` (the first release) | `specs-git selftest: PASS (3028 checks)` | `<scratch>/t6/chain/gates-noself.log`, step 40; Task 6's own full run on `a1ecf2cf5` plus its release files, `<scratch>/t6/selftest-full.log`, printed the same |
  | `b5120ef2f` (the fix wave) | `specs-git selftest: PASS (3029 checks)` | `<scratch>/fw/chain/gates-noself.log`, step 40; the wave's own full run, `<scratch>/fw/full.log` |
  | `553a48aca` (the second merge) | `specs-git selftest: PASS (3029 checks)` | the re-release's own full run, `<scratch>/t6b/selftest-full.log` |
  | **`4fa79fe37`, HEAD** | `specs-git selftest: PASS (3029 checks)` | `<scratch>/t6b/chain/gates-noself.log`, step 40 (section 10) |

  None prints `partial:`. 3,019 → 3,029 is ten checks more.
- **V9. The groups the batch changed.** Commands: `python3 plugins/workflows-core/scripts/specs-git.py --selftest --group <g>`, one group at a time, at HEAD by this record (`<scratch>/t7/groups.log`), against Task 1's at `8ab423a5c` (`W/groups-base.txt`; the plan commit changes no file the selftest reads). Result:

  | Group | Base | HEAD | The checks the batch added or removed |
  |---|---|---|---|
  | `hprep` | 64 | **63** | Task 2 (64 → 62): −4, `hprep_other_open` (2), `hprep_later_not_asked` and `hprep_head_branch_not_asked`; −2, `hprep_recorded_branch` cut to its usage half (3 → 1); +3 `hprep_other_open_not_asked`; +1 `hprep_usage_later_ended`. Task 4 (→ 63): +1, `hdec_later`'s `later` field |
  | `hact` | 95 | **95** | none (the fix wave's `hact_hact_recorded_branch` is a mutant of an existing check) |
  | `end` | 268 | **278** | Task 4 (→ 276): `end_later_declined_line` (4: two checks, two classes), `end_later_reanswered_no_line`, `end_later_declined_labelled`, `end_later_declined_silent`, `end_later_declined_unrenderable`; its round (→ 277): the labelled twin; the fix wave (→ 278): `end_later_declined_old_record` |
  | `replay` | 107 | **108** | Task 4: `r_later_declined_once` |
  | `lines` | 158 | **158** | none |
  | `skill` | 166 | **166** | none; its checks of the skill's text and the parsers were amended in place (Task 2's report) |

  Each HEAD figure is its group's own line, `specs-git selftest: PASS (<n> checks; partial: <group>)`, exit 0, run from 15:20 to 15:26 UTC beside this record's mutant run (`<scratch>/t7/groups.log`, each run's time beside it: 38, 60, 205, 25, 2 and 8 seconds). −1 + 0 + 10 + 1 + 0 + 0 = 10, V8's difference; the per-task steps are each task's report's own group lines. A `partial:` line is evidence about its group alone.
- **V10. The Review Focus, each item's check.** The plan's six focus items name their checks; each is in the selftest's source (`grep -c '"<check>:' scripts/selftests/specs_git_selftest.py` prints the number shown), and every group holding one passes in the chain (section 10):

  | # | The case | Its checks |
  |---|---|---|
  | 1 | a `/brd-package` run declined at Phase 7, stopped in Phase 8: the *Declined by the user* line before `Specs repo:`, which carries the declined append | `end_later_declined_line` (2; run for `gated-stopping` with option 2 and `gated-fallback` with option 3) |
  | 2 | the same decline answered again at Phase 9, then a stop: no second line, each path once | `end_later_reanswered_no_line` (1) |
  | 3 | two handoffs, one a `--later` decline and one an answer 1 never acted on: one line each, labelled, in the record's order | `end_later_declined_labelled` (2: the decline first, and its twin with the answer 1 first, added in `18f28acbf`) |
  | 4 | the silent no-op end, and an end whose push origin refuses, then its replay | `end_later_declined_silent` (1), `r_later_declined_once` (1) |
  | 5 | a producer whose consent step meets another open run: the array asked alone, the other run's record byte-identical, option 2's line with no question, option 1's `act` asking before it moves | `hprep_other_open_not_asked` (3); with `hprep_usage_later_ended` (1) for `prepare`'s refused flags |
  | 6 | an entry `_owed_lines` cannot render, skipped and never raised before `end`'s `try`; **and** a record an earlier release wrote, whose entries hold no `later` field: nothing new printed | `end_later_declined_unrenderable` (1); `end_later_declined_old_record` (1), added by the fix wave |

  Item 6's second half was claimed by the plan but checked by nothing until the fix wave: the final review found every seeded entry held `"later": True` and a mutant reading an absent field as true survived (`W/final-review.md`, Minor 1). It is checked now, and that mutant is in the file (section 4). `hdec_later` (3) holds R3's field: `later: true` after `--later`, `false` after the label is answered again without it.

## 4. The mutants

- **V11. The file.** Command: `python3 scripts/selftests/mutants.py --check` (the chain's step 41). Result: **`mutants: 427 checked, 0 stale`**. Against `main`, by a reader of the mutants file at `a92764081`, `origin/main` and HEAD: **422 at the base and on `main`** (`main`'s two merges added none: its file equals the base's, id for id and text for text), **427 at HEAD** — 7 added, 2 retired and 1 rewritten in place:
  - **Added**: `end_end_later_declined_line`, `end_end_later_declined_append`, `end_end_later_reanswered`, `hprep_hdec_later_marked` (Task 4), `end_end_later_declined_unrenderable` (Task 4's review round), `end_end_later_declined_old_record` and `hact_hact_recorded_branch` (the fix wave, the final review's Minors 1 and 2).
  - **Retired** (ruling R6): `hprep_hprep_other_open`, whose `old` text was the removed question's call, and `hprep_hprep_recorded_branch`, whose `old` text was `prepare`'s removed `resolve_branch` call. The final review found that the second's retirement left `act`'s recorded-branch-first rule with no mutant; `hact_hact_recorded_branch` pins it now.
  - **Rewritten**: `replay_r_not_acted_once`, its `new` text calling `_owed_lines(lines, rec)[0]` (ruling R5). No mutant's `old` or `new` text names `_not_acted` (the same reader).
- **V12. Every `--only` run, and where it ran.** Each verdict is the run's own last line:

  | Run | Tree | Mutants | Outcome | Log |
  |---|---|---|---|---|
  | Task 2: every remaining `hprep_*` mutant on the module or the script, `hprep_hdec_labelled`, `end_end_not_acted_line` and the four `skill_*` | a copy of Task 2's tree before two last selftest edits that change no check (its report) | 23 | `mutants: 23 killed, 0 survived, 0 stale, 0 timed out, 0 on a red baseline, of 23` | `<scratch>/t2/mutants-run.txt` |
  | Task 4: its four new, the six the plan names (`end_end_not_acted_line`, `_silent`, `_no_preflight`, `_not_script`, `replay_r_not_acted_once`, `hprep_hdec_later`) and `end_end_acted_no_remote_no_line` | a copy taken before Task 4's last selftest addition | 11 | `mutants: 11 killed, 0 survived, …, of 11` | `<scratch>/t4/mutants.log` |
  | Task 4's review round: `end_end_later_declined_unrenderable` | the round's tree, before its commit `18f28acbf` | 1 | `mutants: 1 killed, …, of 1` | `<scratch>/t4/fr1-mutant.log` |
  | The fix wave: `end_end_later_declined_old_record`, `hact_hact_recorded_branch` | the wave's tree, before its commit `b5120ef2f` | 2 | `mutants: 2 killed, …, of 2` | `<scratch>/fw/mutants.log` |
  | **This record**: the batch's seven added and its one rewritten, by `--only` each | **HEAD, `4fa79fe37`**, 14:51:27Z to 15:30:28Z, beside the chain (`<scratch>/t7/mut8.start`); every one killed by a failure line of the check its `fails` names | 8 | **`mutants: 8 killed, 0 survived, 0 stale, 0 timed out, 0 on a red baseline, of 8`** | `<scratch>/t7/mut8.log` |

  Three ad-hoc mutants, run from a scratch file and never added to the mutants file, gave two absence-only checks their teeth before persisted mutants did: `adhoc_unrenderable_raises` and `adhoc_unrenderable_unguarded` (`<scratch>/t4/adhoc.log`: the second **survived** a first run, so a third unrenderable entry was seeded; `<scratch>/t4/adhoc2.log`: `2 killed … of 2`), and `adhoc_declines_first`, which a "declines first" order survives on the first labelled check and not on its twin (`<scratch>/t4/fr1-adhoc-order.log`: `1 killed … of 1`).

  **Not run by this batch**: of the 427, the runs above ran 35 distinct mutants (a reader of the five logs' `killed` lines), the eight of this record's run among them; the other 392 were not run, and `--check` finds each one's `old` text once — which shows the text is still there, never that a check still asserts as much (`mutants.py`'s docstring). After the tasks' runs, both merges of `main` changed files the runner copies (`git diff --name-only <first parent> <merge> -- plugins/workflows-core scripts/selftests`: 5 files and 17). The first, `104fb907a`, after Task 2's and Task 4's runs, changed the status line's script and its selftest, and `workflows-core`'s manifest, CHANGELOG and status-line page, which no specs-git group reads. The second, `553a48aca`, after every task's run, changed the selftest — `hact_hostile_bytes` skipped where a file system refuses a non-UTF-8 name (`git diff --numstat b5120ef2f 553a48aca -- scripts/selftests/specs_git_selftest.py`: `+12 −1`, an `import errno` among them), a branch Linux never takes — `scripts/selftests/run-shipped.py`, `session-cost.py`, which the selftest's cost cases run but no mutant names, and 14 more `workflows-core` files: its manifest and CHANGELOG, four agents, `/frames`, two docs pages and five references, the price table and the model-routing classification among them. This record's run of the eight is on that tree.
- **What no mutant pins**, by the review's triage (section 9): `hprep_recorded_branch`'s refusal on `prepare` and `hprep_usage_later_ended`'s (Task 2's Minor 3; the final review's deferred minor 1, left), and `hprep_other_open_not_asked`, which ruling R6 pins by what it asserts that existing code does.

## 5. Bytes read to hand off and to gate

Batch 2b's section-5 recipe, re-measured on HEAD. Commands: `wc -c` of each file at HEAD, and `git show <ref>:<path> | wc -c` at the base and `origin/main` (equal for every file here).

| File | base `a92764081` and `main` | **HEAD** |
|---|---|---|
| the loader, `skills/reference/SKILL.md` | 9,212 | **9,212** |
| `skills/reference/entry-files.md` | 5,376 | **5,376** |
| the skill, `skills/specs-git/SKILL.md` | 39,990 | **39,981** |
| `skills/specs-git/gates.md` | 16,288 | **16,288** |
| `skills/specs-git/handoff.md` | 14,058 | **14,058** |
| `skills/specs-git/handoff-register.md` | 36,309 | **36,309** |
| `skills/specs-git/stops.md`, `stops-missing.md` | 27,655, 27,882 | **27,655, 27,882** |
| `reference-parts/phase-handoff/handoff-to-main.md` | 156,746 | **157,756** |
| `reference-parts/phase-handoff/require-on-main.md` | 250,912 | **250,912** |
| `reference-parts/phase-handoff/branch-check.md` | 77,939 | **77,939** |
| PH, whole | 462,357 | **463,367** |
| SRG, whole | 324,401 | **325,213** |
| `read-only-repos.md` | 23,138 | **23,138** |

**The skill is 39,981 bytes**, 19 under one Read's 40,000, 9 fewer than at the base. Task 2 took it to 39,806 and Task 4 to 39,978, then 39,981 with its review round (their reports). The generated files `generate` writes under `skills/specs-git/` are unchanged byte for byte. `handoff-to-main.md` and PH grew by the same 1,010 bytes: PH's text in §2's opening, §2.2, §4.1 and §4.3, which the entry-point file mirrors. SRG's 812 are §3.5's, §6's and §7's sentences (Tasks 3 and 4).

**The JSON a run reads.** Batch 2b's probe, as Task 6 adapted it (`ROOT = os.getcwd()`), copied to `<scratch>/t7/ro/probe.py` and run from the top level as `python3 -I <scratch>/t7/ro/probe.py <scratch>/t7/ro/w`, `TMPDIR` under `<scratch>/t7/`. `act`'s JSON names the world folder's and the worktree's paths; `<scratch>/t7/ro/w` is as long as Task 6's `<scratch>/t6/ro/w` and the re-release's `<scratch>/t6b/row`, from the same worktree. Rows reached: `act` `pushed`, `pr` `pr-opened`, both gates `A`. Its output equals Task 6's and the re-release's line for line (`diff` with `<scratch>/t6/ro/probe.out` and `<scratch>/t6b/probe.out` prints nothing), `<scratch>/t7/ro/probe.out`:

| Call | `/create-prd` | `/specify` |
|---|---|---|
| `start` (not counted) | 625 | 622 |
| `branch-check` | — | 142 |
| `require-on-main` (PRD, row A), (Epic, row A) | — | 225, 225 |
| `handoff prepare` | 521 | 521 |
| `handoff answer` | 108 | 108 |
| `handoff act` (`pushed`) | 956 | 989 |
| `handoff pr` (`pr-opened`) | 286 | 317 |

`prepare`'s JSON lost one line, its `"branch"` field (ruling R1): `diff` of each `handoff-prepare.json` this probe wrote against batch 2b's own run of the probe (`<scratch-2b>/t12/ro/w/<command>/json/handoff-prepare.json`, on `835a2e96d`, whose scripts the 2b landing did not change: `git diff --stat 835a2e96d a92764081 -- plugins/workflows-core/scripts/` prints nothing) prints one removed line for each command, `"branch": …` naming the handoff's branch, and nothing else — 549 → 521 bytes for `/create-prd` and 553 → 521 for `/specify` (`wc -c` of the two runs' files). `act`'s 956 and 989 are four bytes more than that run's 952 and 985 (`wc -c` the same way) by path length alone (Task 6's report, *Path lengths*: this worktree's path is three characters longer and the world folder one).

**The sums**, by batch 2b's recipe — the loader once per `Skill` request call (two in each handoff), `entry-files.md` once, the skill once, `handoff.md` once, each call's JSON — each by one Python expression (`<scratch>/t7/sums.txt`):

- /create-prd's handoff: `2*9212 + 39981 + 5376 + 14058 + 521 + 108 + 956 + 286` = **79,710**
- the same, the loader once per handoff: `9212 + 39981 + 5376 + 14058 + 521 + 108 + 956 + 286` = **70,498**
- /specify's handoff: `2*9212 + 39981 + 5376 + 14058 + 521 + 108 + 989 + 317` = **79,774**
- the same, the loader once per handoff: `9212 + 39981 + 5376 + 14058 + 521 + 108 + 989 + 317` = **70,562**
- /specify's gates and handoff: `5*9212 + 39981 + 5376 + 16288 + 14058 + 142 + 225 + 225 + 521 + 108 + 989 + 317` = **124,290**
- gate path /vuln: `9212 + 39981 + 5376 + 142` = **54,711**
- gate path /create-prd from an idea: `2*9212 + 39981 + 5376 + 16288 + 142 + 225` = **80,436**
- gate path /specify: `3*9212 + 39981 + 5376 + 16288 + 142 + 225 + 225` = **89,873**

Every file on both ordinary paths is under one Read's 40,000 bytes: the skill 39,981, `gates.md` 16,288, `handoff.md` 14,058, the loader 9,212. RO-SIZE and LB18 stay open with these figures; TF carries them (section 7). The citations the settle recipe counts are the chain's step 9 (section 10): `require-on-main` 21 request sections and 336 citations, `branch-check` 29 and 392, `handoff-to-main` 26 and 157 — as TF's RO-SIZE carries them — against 334, 390 and 155 in the same sections at the base (`<scratch>/t1/base-chain.log`, step 9).

## 6. The claim sweep

Each task counted the claims it changed with `wcount` before and after its edit, over refinement 4's scope — `plugins/` with every `CHANGELOG.md`, the repo-root `README.md`, `CLAUDE.md`, `docs/maintainers/` and every file under `.claude/rules/` — and TF and the to-test file by the same collapsing (`<scratch>/t3/count_tf.py`, `<scratch>/t4/count_tf.py`). **Command, re-run here**: `<scratch>/t7/swc.py <commit> <phrase list>`, `wcount`'s scope and collapsing over each commit's tree read from the object store, for Task 3's phrase list (fix 1: 32 phrases and its two sentence-aware probes, `<scratch>/t3/count.sh`), Task 4's (fix 2: 23 phrases and four probes, `<scratch>/t4/count.sh`) and Task 5's two phrases, at twelve commits, `8ab423a5c` to HEAD (`<scratch>/t7/sw/`). **Every saved count reproduces**: Task 2's *before* at `8ab423a5c` and *after* at `9e9e55fc7`, Task 3's at `b81aa94d3` and `136e09883`, Task 4's at `136e09883` and `d6fb81211` — 151 counts, 0 mismatches against `<scratch>/t2/before.txt`, `after.txt`, `<scratch>/t3/before.txt`, `after.txt`, `<scratch>/t4/before.txt`, `after.txt` (`<scratch>/t7/cmp.py`); and the TF and to-test counts of Tasks 3 and 4 — every phrase and probe each saved file holds (Task 3's 18 phrases and its two probes, Task 4's 14 phrases), counted per file, whitespace collapsed, over `git show <commit>:<file>` at the commit the file was taken on, a probe as a regular expression and a phrase literally (`<scratch>/t7/cmp_tf.py`, output `<scratch>/t7/cmp_tf.out`) — 136 counts (40 at `b81aa94d3`, 40 and 28 at `136e09883`, 28 at `d6fb81211`), 0 mismatches against `<scratch>/t3/before-tf.txt`, `after-tf.txt`, `<scratch>/t4/before-tf.txt`, `after-tf.txt`.

**Fix 1** (Tasks 2 and 3; the census found 299 hits, 69 for Task 2, 5 for Task 3, 8 regenerated, 217 that stay: `W/task-1-report.md`, *Fix round 1*):

| String | Base `8ab423a5c` | Task 2 and its round `b81aa94d3` | Task 3 `136e09883` | HEAD |
|---|---|---|---|---|
| `Then, the question before the move` | 15 | 3 | 0 | 1 |
| `question before the move` | 19 | 5 | 2 | 3 |
| `moving question` | 41 | 37 | 37 | 39 |
| `Two steps of it run earlier` | 2 | 0 | 0 | 0 |
| `four steps above the array` | 3 | 0 | 0 | 0 |
| `before its array` | 5 | 2 | 0 | 0 |
| `asks at its consent` | 1 | 1 | 0 | 0 |
| `at its consent choice` | 1 | 1 | 0 | 1 |
| `--ended` | 75 | 70 | 70 | 72 |
| `handoff prepare` | 31 | 29 | 29 | 35 |
| `_hp_call` | 2 | 0 | 0 | 0 |
| `resolve_branch` | 10 | 8 | 8 | 9 |
| `The consent step asks no question about another open run` | 0 | 10 | 12 | 13 |
| `The move asks first` | 35 | 37 | 37 | 38 |
| probe P1, `consent`/`prepare` … `open run`/`another run`/`a run is open`/`moving` | 12 | 23 | 25 | 32 |
| probe P2, the same pair reversed | 14 | 18 | 18 | 23 |

**Fix 2** (Task 4; the census found 213 hits, 6 for Task 2, 47 for Task 4, 7 regenerated, 153 that stay):

| String | Before `136e09883` | Task 4 `d6fb81211` | its round `18f28acbf` | HEAD |
|---|---|---|---|---|
| `--later` | 25 | 58 | 58 | 73 |
| `not_acted` | 6 | 0 | 0 | 0 |
| `_owed_lines` | 0 | 9 | 9 | 10 |
| `Declined by the user` | 70 | 85 | 85 | 90 |
| `Stopped before the handoff ran` | 26 | 27 | 27 | 30 |
| `[M4]` | 15 | 14 | 14 | 18 |
| `skipped at your request` | 3 | 4 | 4 | 8 |
| `records no decline` | 2 | 3 | 3 | 4 |
| `` save with `--later` `` | 1 | 0 | 0 | 0 |
| `superseding that paragraph` | 1 | 0 | 0 | 0 |
| `LATER-DECLINE-STOP` | 0 | 1 | 1 | 4 |
| probe, `end` … `prints` … `Specs repo` | 20 | 25 | 25 | 28 |
| probe, `declin` … `later` | 40 | 71 | 70 | 77 |
| probe, `later` … `declin` | 28 | 44 | 44 | 55 |
| probe, `Stopped before the handoff ran` … `decline` | 1 | 5 | 5 | 7 |

**Fix 3** (Task 5; the census found 9 hits, 1 for Task 5, 8 that stay — the eight commands TAIL-G1 owns):

| String | Before `18f28acbf` | Task 5 `3009de737` | the repair `a1ecf2cf5` | HEAD |
|---|---|---|---|---|
| ``then the cost and `Specs repo:` lines, end the run`` | 9 | 8 | 8 | 8 |
| ``the one `Phase handoff:` line `specs-git.py end` prints for it`` | 0 | 1 | 1 | 1 |

**Every count that moved after its task moved by a later task, the release or the fix wave**; neither merge of `main` moved one (every count at `b5120ef2f` equals HEAD's, and from `3009de737` to `a1ecf2cf5`, across the first merge, only `brd-package.md`'s hits moved). `swc.py --detail` at each pair of consecutive commits, compared file by file (`<scratch>/t7/sw/*.detail`), puts each new hit in one of these:
- **Task 4**, on a fix-1 string: `prepare call` 14 → 15, the script's new docstring naming "the class its prepare call recorded" — true.
- **Task 5 and its repair**: Task 5's clause cited §4.1's two rows by name (`Declined by the user` and `Stopped before the handoff ran` +1 each in `brd-package.md`); `a1ecf2cf5` replaced the citation with the rows' opening words, which `check-citations` required (`skipped at your request` +1). Task 6's round (`c27c44c17`) lengthened option 1's opening there and in 3.99.15's CHANGELOG bullet (`stopped before its handoff ran` and `NOT handed off — the run stopped` +2 each).
- **The release** (`adb846900`): every other move from `a1ecf2cf5`, all in the two new CHANGELOG sections and the coupling bullet, which state what changed from (the retired *Then, the question before the move*, `prepare`'s `--later` and `--ended`, its `branch`, the consent step's question) and what was added (the end's decline line, `_owed_lines`, `later`, LATER-DECLINE-STOP). The re-release renumbered those sections and moved no count.
- **The fix wave** (`b5120ef2f`): `Stopped before the handoff ran` +1 and one probe hit, both in OWED-LINES-UNGUARDED's *Known limits* bullet of the CHANGELOG.

The hits that stand outside those, as each task's report classed them: fix 1's `question before the move` at PH:767 and its generated copy (`act`'s own question), `read without a move` in `resolve_branch`'s docstrings, `moving question` and `--ended` of `act`, the gates and the re-runs; fix 2's producers' own uses of the *Declined by the user* row; fix 3's eight commands, TAIL-G1's (section 11). The released CHANGELOG sentences the batch made false are history and are not edited; the new sections say what changed.

## 7. The `to-fix.md` entries

Command: `grep -c '^- \*\*' docs/superpowers/to-fix.md` at each commit (by `git show <ref>:docs/superpowers/to-fix.md`), and a reader of TF's entries — each `- **…**` bullet keyed by the identifier opening its bold span, with its indented lines — compared at each first-parent commit of `a92764081..HEAD` against its first parent. Result: **77 at the base, 78 on `origin/main`** (its `26944b01f` filed PRECOMPOSE-ARGS), **77 at HEAD**: 78 − 2 closed + 1 filed.

| Entry | What the batch did | By |
|---|---|---|
| PREPARE-ASKS-BEFORE-CONSENT | **closed** — the consent step asks no question about another open run; the move asks (PH §2.2's *The move asks first*, §4.3's *The consent step asks no question about another open run*); removed | `9e9e55fc7`, `b81aa94d3`, `136e09883` |
| LATER-DECLINE-STOP | **closed** — `end` prints the *Declined by the user* line for a `--later` decline no call printed, and records its paths as declined; removed | `d6fb81211`, `18f28acbf` |
| M4-ENDING-EARLY | **narrowed** to the eight other commands, TAIL-G1's batch 2, as the maintainer decided; its title, status, population and *What would fix it* rewritten | `3009de737`, `adb846900`, `c27c44c17`, `4fa79fe37` |
| OWED-LINES-UNGUARDED | **filed** by the fix wave (the final review's deferred minor 3), in a new section *From GIT-G1 Part 3 batch 2b's follow-ups — any machine* | `b5120ef2f` |
| MIDRUN-HANDOFF | one sentence of *The reverse order*: the handoff asks at its move alone | `136e09883` |
| RO-SIZE, LB18 | figures re-measured (section 5); RO-SIZE's version number renumbered | `adb846900`, `b5120ef2f`, `4fa79fe37` |

The opening of TF's section *From GIT-G1 Part 3 batch 2b — any machine* was rewritten by Tasks 3 and 4 to describe the entries left in it, and by the fix wave (the final review's nit b). No other entry changed.

## 8. The rulings

**R1 to R9, the plan's** (`W/plan-review.md`, *Rulings*; ledger line 9). The plan states a cost for R1 and R2 and none for the others.

| Ruling | What it settles | The plan reviewer | Cost if wrong |
|---|---|---|---|
| R1 | `prepare` drops its §2.2 read and its `branch` field, and keeps `--prefix`, `--folder=`/`--keyless` and `--recorded-branch` as checked only, so a call built wrong fails before the user is asked | **disagreed** with the first R1, which kept the read; revised on its verdict: nothing reads `prepare`'s `branch`, and PH would describe a script-only read (MJ6) | inputs a later reader may call unused; dropping them would pull `docs-workflows` into the release for no user-visible gain |
| R2 | `--ended` and `--later` leave `prepare` as usage errors; `--later` stays on `handoff answer`; `/brd-package` Phase 7's `prepare` call drops it | agreed | an older `/brd-package` beside a newer `workflows-core` meets a usage error at Phase 7, which the skill's rule has the run correct; the coupling bullet records the pair |
| R3 | `handoff answer` writes `later` into the entry on every option; `end` reads only that field, an absent one as false | agreed with the field, **disagreed with its reason** (`add_declined` never returns `[]`), which was corrected (mn1) | — |
| R4 | `end` records the decline as `--declined` does, through the declined list it hands `_end`, writing nothing into the entry | agreed, traced through `_view`, `_declined`, the hook sweep, `saved.update` and the replay | — |
| R5 | `_not_acted` becomes `_owed_lines(lines, rec)`: `[M4]`'s lines and the declines in the record's order, under `[M4]`'s gates, an unrenderable entry skipped; `replay_r_not_acted_once`'s `new` rewritten | agreed, with two consequences: the mutant's rewrite (MJ3) and the skip (mn2) | — |
| R6 | no mutant pins the absence of `prepare`'s question; two mutants retired | agreed | — |
| R7 | the design document is not edited; the plan, the CHANGELOG and the rationale record the supersession of its §4.4 *Where the question stands* | agreed | — |
| R8 | a patch bump of each plugin whose files change, from what `origin/main` holds at the release; `workflows-core`'s section says first that `prepare` refuses `--later` and `--ended` | agreed | — |
| R9 | no check re-tests `--no-preflight` for the decline line: one `_owed_lines` call under one `if not no_preflight`, which `end_not_acted_no_preflight` and its mutant pin | added from the reviewer's nt6 | — |

**Every ruling the controller took**, each line of the ledger holding `Ruling:`, in order, in substance with its reason and its cost if wrong:

1. **Ledger line 10.** R1 revised per the plan reviewer — nothing reads prepare's `branch`, and PH would document a script-only read with a population of zero — cost if wrong: `prepare` keeps three inputs it reads nothing with, which a later reader may call unused.
2. **Ledger line 25.** T2's report states the exact bold lead of the PH §4.3 paragraph that replaces *Then, the question before the move*, and T3's dispatch carries it — so the sweep cites one name — cost if wrong: citations under two names, caught by T3's count.
3. **Ledger line 34.** Task 2's Minors 1 (PH:59 pointer "It reads") and 2 (PH:113/759 "open at any time before the move" over-states) join fix round 1 — CLAUDE.md "Prose is executed": an ambiguous or false sentence in PH is a defect, and the implementer is being resumed for the Important anyway — cost if wrong: one more small diff in the round.
4. **Ledger line 45.** Task 3 Minor 1 (rationale.md:642 "superseding that paragraph" can point at the rationale's own paragraph) goes to Task 4, which edits the same paragraph — cost if wrong: none, a one-word pointer fix in a later commit.
5. **Ledger line 46.** Task 3 Minor 2 (to-test HANDOFF-MOVING says "a release later than 1.116.0") goes to Task 6, which knows the version — cost if wrong: none.
6. **Ledger line 53.** The two ⚠️ items are confirmed gaps against the brief and enter fix round 1; Minors 5 (record-order twin of end_later_declined_labelled) and 6 (persist the unrenderable mutant) join it because they strengthen checks this task added — cost if wrong: one more small diff in the round.
7. **Ledger line 64.** Merge origin/main before the release task rather than rebase — the branch's history stays as reviewed, and the merge touches only statusline files, workflows-core's release files and the coupling rules file, none this batch edited — cost if wrong: a merge commit in the branch's history.
8. **Ledger line 66.** Task 5's Minor goes to Task 6, which edits TF anyway — cost if wrong: none.
9. **Ledger line 70.** Accept the implementer's out-of-brief repair a1ecf2cf5 into Task 6 and have the Task 6 review cover it — the branch's gate chain fails without it, and the repair is one sentence of the clause Task 5 wrote — cost if wrong: the sentence is reviewed by Task 6's reviewer instead of Task 5's.
10. **Ledger line 73.** Fix the Important by restoring the 3.98.0 bullet and deleting the 3.97.0 one (19,939 chars) — the file's rule deletes the oldest bullets only until it is under 20,000, so deleting both would delete one more than the rule asks — cost if wrong: the file sits 61 characters under the warning, so the next bullet deletes again.
11. **Ledger line 74.** Task 6's Minors 1 and 2 join the fix round — TF's title/population mislead the next reader about what is open, and line 62's shared opening is ambiguous in executed prose; both are one-sentence edits — cost if wrong: one more small diff.
12. **Ledger line 75.** The fix round waits for the noself chain running on adb846900 to finish — never edit a worktree while a chain runs in it — cost if wrong: minutes.
13. **Ledger line 83.** The fix wave takes both Minors, all four nits and the TF entry for deferred minor 3, in one dispatch — each is small, and Minor 1 is the plan's own Review Focus 6 claim — cost if wrong: one more diff to re-review; PH:763's nit moves handoff-to-main.md and PH whole by a few bytes, so the wave re-measures the figures the 1.116.2 CHANGELOG and TF state.
14. **Ledger line 84.** The fix wave goes to Task 4's implementer (resumed), whose context holds the end checks and the mutants file — cost if wrong: none beyond a fresh agent's ramp-up.
15. **Ledger line 88.** Final review parked — `_owed_lines`' docstring overclaims ("skipped, never raised" holds for the decline branch only) — Ruling: parked for OWED-LINES-UNGUARDED's fix, which rewrites the same function; no second fix wave — cost if wrong: a docstring promising more than the [M4] branch does until that entry is fixed; no run reaches it while callers keep paths repo-relative.
16. **Ledger line 89.** Task 7 (the record) waits for the noself chain running on b5120ef2f — never edit a worktree while a chain runs — cost if wrong: minutes.
17. **Ledger line 92.** Merge origin/main (18cca6a7e) into the branch and re-version this batch's release above it — workflows-core 1.117.1, product-workflows 3.99.17 — renumbering its CHANGELOG sections and every copy of its version numbers; the release task (Task 6) is redone on the new base by its implementer, then reviewed, then the noself chain runs again before Task 7 — cost if wrong: the version pair differs from what the main controller would pick at landing; it re-derives at landing anyway.
18. **Ledger line 96.** Re-release: parked — the coupling file's 25-character headroom and the 3.98.0 bullet's orphaned "with 3.97.x" — Ruling: left; the file's own rule handles the next release's deletion, and the bullet is still true — cost if wrong: none for a run; one more deletion at the next release.
19. **Ledger line 98.** The plan's workspace (W) is kept, not deleted at the finish — the verification record cites its files by path, and the main controller lands the branch — cost if wrong: a git-ignored folder left in the worktree until the worktree is removed.
20. **Ledger line 99.** `superpowers:finishing-a-development-branch` is not run — the brief forbids push, merge and pull request; the main controller lands the branch — cost if wrong: none.

Ruling 16's wait moved to `4fa79fe37`'s chain once ruling 17 redid the release (ledger lines 93, 94, 97). Ruling 10 took the review's alternative fix; its recommended one deleted both bullets, to 18,052 characters (`W/task-6-review.md`, Important 1).

## 9. The reviews, and what became of each finding

Statements. Each verdict and finding is the review file named, in `W`, and the ledger line named; each fix commit is on the branch (V3).

| Review | Reviewer; verdict | Findings | What became of them |
|---|---|---|---|
| The plan | opus (`plan-review.md`); ledger 9 | 0 BLOCKER, 6 MAJOR, 9 MINOR, 6 NIT; R1 disagreed, R3's reason disagreed | every one but nt5 folded into the plan before its commit; R1 revised (ledger 10); R9 added from nt6; nt5 accepted (PH and SRG disagree between Task 2's and Task 3's commits, on the branch only) |
| Task 1, the census | sonnet (`task-1-review.md`); *Needs fixes* (ledger 28) | 7 misclassified rows, 1 statement missed | round 1 corrected all 8 in `census.md`, checked row by row by the controller; no diff to re-review (ledger 29) |
| Task 2 | opus (`task-2-review.md`); spec ❌, *Needs fixes* (ledger 33) | 1 Important (the script's exit paragraph still gave `prepare` an ended protection and a branch read), 3 Minor | the Important and Minors 1 and 2 (PH:59's pointer; PH:113 and :759's "at any time before the move") fixed in `b81aa94d3` (ruling, ledger 34); re-review (sonnet, `task-2-rereview-1.md`) clean, two cosmetic notes deferred (ledger 39); Minor 3, no mutant for `prepare`'s refusals, deferred (ledger 35), left by the final review |
| Task 3 | sonnet (`task-3-review.md`); *Approved* (ledger 44) | 2 Minor | the rationale's "superseding that paragraph" → Task 4 (ledger 45), fixed in `d6fb81211` and named exactly in `18f28acbf`; HANDOFF-MOVING's open version → Task 6 (ledger 46), fixed in `adb846900`, renumbered in `4fa79fe37` |
| Task 4 | opus (`task-4-review.md`); spec ✅ with two ⚠️, *Approved* (ledger 52) | 0 Critical, 0 Important, 6 Minor | the two ⚠️, which are its Minors 1 and 2 (the skill's *Declined* aside; the rationale's pointer), and Minors 5 (the record-order twin) and 6 (the unrenderable mutant) fixed in `18f28acbf` (ruling, ledger 53); re-review (sonnet, `task-4-rereview-1.md`) clean, one suggestion deferred (ledger 59); Minor 3 (`_owed_lines`' `[M4]` branch unguarded) deferred (ledger 54), then filed as OWED-LINES-UNGUARDED; Minor 4 (the decline line rendered in two places) deferred (ledger 55), left |
| Task 5 | sonnet (`task-5-review.md`); *Approved* (ledger 65) | 1 Minor (TF's "option (a) below" pointing at nothing) | → Task 6 (ledger 66), fixed in `adb846900` |
| Task 6 | opus (`task-6-review.md`); spec ❌, quality approved (ledger 72); it also reviewed `a1ecf2cf5` (ruling, ledger 70) | 1 Important (the coupling file deleted the 3.98.0 bullet, newer than the 3.97.0 bullet kept), 2 Minor | all three fixed in `c27c44c17` — 3.98.0 restored, 3.97.0 deleted (ruling, ledger 73), M4-ENDING-EARLY's title and population, line 62's longer opening (ledger 74); re-review (sonnet, `task-6-rereview-1.md`) clean (ledger 79) |
| Final | opus, over `c504fcc04..c27c44c17`, 11 commits (`final-review.md`); *With fixes* (ledger 82) | 0 Critical, 0 Important, 2 Minor (no check seeds an earlier release's entry; no mutant pins `act`'s recorded-branch-first rule), 4 nits; a triage of the deferred minors | the fix wave (rulings, ledger 83, 84), `b5120ef2f` (`fix-wave-report.md`): both Minors with a check and two mutants, all four nits, the deferred minor 3 filed as OWED-LINES-UNGUARDED; deferred minors 1, 2, 4 and 5 left |
| The fix wave | sonnet, scoped to `b5120ef2f` (`fix-wave-rereview.md`); ledger 87 | all five ADDRESSED; one out-of-scope note: `_owed_lines`' docstring says an unrenderable entry is "skipped, never raised", true of the decline branch only | parked for OWED-LINES-UNGUARDED's fix (ruling, ledger 88) |
| The re-release | sonnet, over the merge's conflict resolutions and `553a48aca..4fa79fe37` (`rerelease-review.md`); *Approved* (ledger 95) | 0 Critical, 0 Important, 2 Minor (the coupling file's 25 characters of headroom; the 3.98.0 bullet's "with 3.97.x" without its neighbour) | parked (ruling, ledger 96) |

**The final review declined to judge**: a Phase 9 re-answer whose record save fails between two saves that succeeded, after which the end would print a second line (option 1 has had the same shape since 1.116.0); `brd-package.md:62`'s "before Phase 9 acts on that answer or records it again" read as "before both", which no stop that *Ending early* lists falls between; what a live agent following 3.99.14's Phase 7 does on the usage error; the probe's JSON sizes (re-measured here, section 5); RO-SIZE's 336 / 392 / 157 citation counts (re-measured here from the HEAD chain's step 9, section 5); the chain on `c27c44c17` (section 10 has the chains on `b5120ef2f` and HEAD).

**Deferred, with no to-fix entry**: Task 2's Minor 3 and its re-review's two cosmetic notes, Task 4's Minor 4 and its re-review's suggestion, each left by the final review's triage (`final-review.md`, *Deferred minors* 1, 2, 4, 5); the fix wave's re-review's note and the re-release review's two Minors, parked by ruling. Every other finding is fixed in the commit named — the plan review's in the plan's own commit, `8ab423a5c` — or filed in TF, save three: Task 1's census review's eight findings, corrected in `W/census.md` with no commit; the plan review's nt5, accepted; and its nt6, settled as ruling R9.

## 10. The gate chains

Each chain is the controller's: `<scratch>/gates-noself.sh`, generated by the controller's `mkchain.py` from `.github/workflows/validate-catalog.yml`, every `run:` step in order as one `&&` chain, save the docs self-test — 41 of the workflow's 42 steps — run on a committed, clean tree, its log ending `CHAIN_EXIT=<n> SECONDS=<s> HEAD=<commit>`. Each log's last line, read by `tail -1`, with its count of `=== step` lines and its step 40 and 41:

| Commit | Last line | Steps | Step 40 | Step 41 | Log |
|---|---|---|---|---|---|
| base `a92764081` | `CHAIN_EXIT=0 SECONDS=1502 HEAD=a92764081` | 41 | `specs-git selftest: PASS (3019 checks)` | `mutants: 422 checked, 0 stale` | `<scratch>/t1/base-chain.log`, from 08:11:39Z (`base-chain.start`), in a detached worktree of the base since removed (ledger lines 6, 8) |
| `adb846900` | `CHAIN_EXIT=0 SECONDS=1581 HEAD=adb846900` | 41 | `PASS (3028 checks)` | `mutants: 425 checked, 0 stale` | `<scratch>/t6/chain/gates-noself.log` |
| `b5120ef2f` | `CHAIN_EXIT=0 SECONDS=1575 HEAD=b5120ef2f` | 41 | `PASS (3029 checks)` | `mutants: 427 checked, 0 stale` | `<scratch>/fw/chain/gates-noself.log` |
| **`4fa79fe37`, HEAD** | **`CHAIN_EXIT=0 SECONDS=1880 HEAD=4fa79fe37`** | 41 | `PASS (3029 checks)` | `mutants: 427 checked, 0 stale` | `<scratch>/t6b/chain/gates-noself.log`, from 2026-12-22T14:47:05Z (`….log.start`) |

**The chain on HEAD, step by step**, each step's last line as the log prints it (`<scratch>/t7/chaintable.py` over the log, each step named as `.github/workflows/validate-catalog.yml` names it — 42 `run:` steps there, 41 with the docs self-test left out; the log holds 41 `=== step` lines, 1,911 lines in all, and no line holding `FAIL` (`grep -c FAIL` prints 0)):

| # | Step | Its last line |
|---|---|---|
| 1 | Self-test the catalog validator | `SELFTEST PASS` |
| 2 | Validate manifests and catalog | `0 error(s), 0 warning(s) across 1 repo(s).` |
| 3 | Self-test the requirement-ID gate | `SELFTEST PASS` |
| 4 | Check requirement-ID grammar | `PASS: no dash-form requirement IDs under .` |
| 5 | Check the spec-ID census against its baseline | `PASS: the spec-ID census under . equals scripts/spec-id-baseline.txt` |
| 6 | Check docs against the plugin tree | `PASS: docs are consistent with the plugin(s) under plugins/dev-workflows plugins/guideline-reviewers plugins/workflows-core plugins/docs-workflows plugins/product-workflows plugins/security-workflows plugins/prose-style` |
| 7 | Self-test the reference-parts gate | `SELFTEST PASS` |
| 8 | Check the split references, the entry-point files and their generated files | `reference-parts check-parts: PASS -- 4 split reference(s), 3 entry file(s), 41 generated file(s) fresh` |
| 9 | Check the callers of the split references and the entry-point files | `reference-parts check-citations: PASS -- 4 split reference(s)` |
| 10 | Check every asking command loads the question rules first | `reference-parts check-questions: PASS -- 41 command(s) load the question rules before their first question` |
| 11 | Check every resolving command runs branch-check | `reference-parts check-branch-check: PASS -- 25 command(s) run branch-check` |
| 12 | Install the mermaid gate's pinned parser | `added 152 packages in 4s` |
| 13 | Self-test the mermaid gate | `SELFTEST PASS` |
| 14 | Check every mermaid diagram parses | `PASS: all 54 mermaid blocks in 1570 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)` |
| 15 | Self-test the session-cost window splitter | `SELFTEST PASS` |
| 16 | Self-test the secret scan | `secret-scan selftest: PASS` |
| 17 | Self-test the run-state file | `run-state selftest: PASS (270 checks)` |
| 18 | Self-test the design pieces reader | `pieces selftest: PASS (77 checks)` |
| 19 | Self-test the architecture harvest | `architecture-harvest selftest: PASS` |
| 20 | Self-test the promotion signals | `promotion-signals selftest: PASS` |
| 21 | Self-test the proposal record | `selftest: 64/64 passed` |
| 22 | Self-test the ledger evidence writer | `selftest: 24/24 passed` |
| 23 | Self-test the slice row writer | `selftest: 30/30 passed` |
| 24 | Self-test the evidence citation check | `selftest: 30/30 passed` |
| 25 | Self-test the question registry | `selftest: 28/28 passed` |
| 26 | Self-test the bundle scanner | `SELFTEST PASS (145 cases, 0 failed)` |
| 27 | Self-test the security register | `selftest: 121/121 passed` |
| 28 | Self-test the weakness classes reader | `selftest: 57/57 passed` |
| 29 | Self-test the key discovery | `selftest: 79/79 passed` |
| 30 | Self-test the backlog line reader | `selftest: 328 passed` |
| 31 | Self-test the bounded run | `SELFTEST PASS (23 cases, 0 failed)` |
| 32 | Self-test the document lineage script | `selftest: 71 passed` |
| 33 | Self-test the tree snapshot | `PASS` |
| 34 | Self-test the run folder | `PASS writer-redo` |
| 35 | Self-test the status line | `statusline selftest: 202 passed, 0 failed` |
| 36 | Self-test the status line refresh hook | `statusline refresh selftest: 17 passed, 0 failed` |
| 37 | Self-test the acli drift check | `check-acli-drift selftest: all cases pass` |
| 38 | Every plugin's copied scripts are the same | no output |
| 39 | Self-test the session branch | `session-branch selftest: PASS` |
| 40 | Self-test the specs-repo git primitives | `specs-git selftest: PASS (3029 checks)` |
| 41 | Check the specs-git mutants are not stale | `mutants: 427 checked, 0 stale` |

- **The other lines.** Step 2 also prints the worktree's path and `OK`; step 6 prints check 9's two *not applicable* notes (`guideline-reviewers`, `prose-style`); step 8 prints 252 advisory `FLAG` lines before its PASS (248 in the base chain); step 9 prints `routed entry point(s): phase-handoff require-on-main, phase-handoff branch-check, phase-handoff handoff-to-main` and, per entry-point file, the request sections and citations of section 5; step 10 `41 command(s) present a choice list, 41 load the rules first`; step 11 `25 command(s) resolve a folder, 25 run branch-check, 19 producer(s) pass a prefix`; step 39 one `NOTE` line, a signal inside the wait lock skipped. The chain ran no per-step clock.
- **The tree.** `4fa79fe37`, clean (`git status --short` printed nothing after the exit line): the chain ran before this record was written, so it says nothing about this file; the quick gates below read it.
- **When.** From 14:47:05Z for 1,880 seconds (31 minutes 20 seconds), beside this record's census and, from 14:51:27Z, its mutant run (section 4) — the load average up to 6.5 — against 1,502 s for the base chain and 1,575 s for the fix wave's.
- **Against the base chain.** Step 14 parses 54 blocks in 1,570 tracked markdown files, against 1,567 at the base: the plan, and the plan and design `main`'s `18cca6a7e` added (`2026-12-22-models-5-6-and-agent-search*.md`, under `docs/superpowers/plans/` and `docs/superpowers/specs/`); steps 40 and 41 print 3,029 and 427 where the base printed 3,019 and 422 (sections 3 and 4).

## 11. What the batch does not show, and the landing

- **No live run.** No command ran in a real specs repository through the changed handoff or end. The to-test file's two items in its section *GIT-G1 Part 3 batch 2b* are the live checks: **HANDOFF-MOVING** (line 688), rewritten for `workflows-core` 1.117.1 or later — the consent array first, with no question about the other run before it; on the first option the moving question before any switch or cut; on the second, its *Declined by the user* line and no question at any step — and **HANDOFF-DECLINED-STOPPED** (line 691), new — `/brd-package` declined at Phase 7 and stopped in Phase 8, its *Declined by the user* line before the `Specs repo:` line, which carries the declined append. Neither has been run. Every proof here is the selftest's, on throwaway repositories and a fake `gh`, and the probe's, on invented data.
- **The eight commands TAIL-G1 owns.** Their *Ending early* paragraphs still read "then the cost and `Specs repo:` lines, end the run" (section 6: 8 hits at HEAD), one line short where `[M4]`'s line prints; M4-ENDING-EARLY holds them for TAIL-G1's batch 2, as the maintainer decided. None of them takes its consent with `--later` (`grep -l -- '--later' plugins/*/commands/*.md` prints `brd-package.md` alone), so none can print the decline line.
- **OWED-LINES-UNGUARDED, filed, not fixed.** `_owed_lines`' `[M4]` branch is rendered unguarded before `end`'s `try`, as `_not_acted` was since 1.116.0: a `handoff_consent` that is no mapping, or an answer 1 whose four or more declared paths mix absolute and relative (`posixpath.commonpath`), stops `end` before its `Specs repo:` line. Its population is zero while callers keep PH §2.9's repo-relative paths and the script writes the record. Its docstring overclaims until then (ruling, ledger 88).
- **The parked findings**: the fix wave's re-review's docstring note (above); the re-release review's two Minors (the coupling file at 19,975 characters, so the next release deletes a bullet; the 3.98.0 bullet's "with 3.97.x"); the deferred minors of section 9; and the final review's *Declined to judge* items, among them a Phase 9 re-answer whose save fails.
- **A version-lag pair** (`.claude/rules/plugin-updates-coupling.md`'s new bullet): a `/brd-package` before 3.99.17 beside `workflows-core` 1.117.1 meets a usage error at Phase 7 (run, Task 6's report), and the rest of the pair is derived from the texts and scripts, not run.
- **392 mutants were not run by this batch** (section 4); `--check` finds each one's `old` text.
- **Linux only.** `main`'s `18cca6a7e` added `.github/workflows/macos.yml`, then two jobs, `run-shipped.py --only specs-git.py` and `--except specs-git.py`; since PR #282 (`1c7c5ea47`, merged here at `5f6e8209e`) it is one job, `self-tests`, running `python3 scripts/selftests/run-shipped.py` with no selection on macOS under Python 3.11 — every shipped script's self-test side by side, the specs-git selftest among them. None of it is in the local chains, and nothing here ran on macOS. The batch's four scripts and the selftest parse as Python 3.11 (`ast.parse(…, feature_version=(3, 11))` under `python3.11`, 3.11.17), which is not a run.
- **The skill is 19 bytes under one Read** (39,981 of 40,000).
- **This record was reviewed after its first commit, `4ac6c564c`** (`W/task-7-review.md`: approved, five Minors and four nits). Its fix round took the five Minors and two of the nits; the load-average and `<scratch>`-lifetime nits were left, as the controller ruled. The fix round was re-reviewed after its commit and found clean (`W/task-7-rereview-1.md`: all ADDRESSED, no new breakage).

**For the landing** (the main controller's; none is this record's to settle):
1. **The release dates.** Both sections read 2026-12-22 (V6). A landing on a later UTC day re-dates them; check 18 fires only on the push that publishes them.
2. **The versions.** 1.117.1 and 3.99.17 sit one patch above `origin/main` at `18cca6a7e` (V5). Where `main` moves again before the landing, the versions, both sections' cross-references and the coupling bullet re-derive (ruling, ledger 92).
3. **No `CLAUDE.md` change and no maintainer item.** `CLAUDE.md` is unchanged (V7); the three items the maintainer decided are the batch's spec.
4. **The full chain with the docs self-test** on the commit that adds this record (last section).

## After this record was written

The quick gates — the ones that read this file — ran on the final file before the commit, with `TMPDIR` under `<scratch>/t7/`, the file staged so that a gate that reads git's tracked files reads it as the commit holds it. Each exited 0 and printed (`<scratch>/t7/quick.log`):
- `python3 scripts/validate-catalog.py`: `0 error(s), 0 warning(s) across 1 repo(s).`
- `./scripts/check-id-grammar.sh --root .`: `PASS: no dash-form requirement IDs under .`; `--baseline`: `PASS: the spec-ID census under . equals scripts/spec-id-baseline.txt`
- `node scripts/mermaid/check-mermaid.mjs --root .`: `PASS: all 54 mermaid blocks in 1571 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)` — one file more than section 10's chain read, this one, which holds no mermaid block.
- `./scripts/check-docs.sh --root .`: `PASS: docs are consistent with the plugin(s) under plugins/dev-workflows plugins/guideline-reviewers plugins/workflows-core plugins/docs-workflows plugins/product-workflows plugins/security-workflows plugins/prose-style`

A first run, on this file before the mermaid line above was filled in, printed the same lines (`<scratch>/t7/quick-first.log`); the lines above were written from it and checked against a second run on the final file, which printed each of them, the file's SHA-256 the same before that run and immediately before the commit (`<scratch>/t7/final.sha`). After the review's fix round, the same five gates ran again on the changed file, staged, and printed the same lines (`<scratch>/t7/quick-fr1.log`); its SHA-256 was checked unchanged from before that run to immediately before the fix round's commit (`<scratch>/t7/final-fr1.sha`). After the update for the third merge, the five gates ran again on the updated file, staged, with `TMPDIR` under `<scratch>/t7/tmp`, each exiting 0 and printing the lines above save the mermaid gate's, `PASS: all 54 mermaid blocks in 1573 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)`, which counts `main`'s two new markdown files too (`<scratch>/t7/m3/quick.log`, a first run in `quick-first.log` beside it); the file's SHA-256 was checked unchanged from before that run to immediately before the update's commit (`<scratch>/t7/m3/final.sha`). After the update for the fourth and fifth merges, they ran again the same way and printed the same lines (`<scratch>/t7/m5/quick.log`, a first run in `quick-first.log` beside it), the file's SHA-256 checked unchanged from before that run to immediately before the update's commit (`<scratch>/t7/m5/final.sha`). After that update's review (`W/record-update2-review.md`: *Approved*, four Minors, each a command that did not reproduce its figure or a name left unexplained), its fix round ran them once more on the final file, which printed the same lines (`<scratch>/t7/m5/quick-fr1.log`), its SHA-256 checked unchanged from before that run to immediately before the round's commit (`<scratch>/t7/m5/final-fr1.sha`).

## The third merge of `origin/main`, and the re-release above it (2026-12-22)

This section was written after `origin/main` moved a third time, after the merge of that move and its review, the re-release above it and its review, and the noself chain on the re-release. **It supersedes every figure above it that the merge or the re-release moved**; a figure above that this section does not name was re-measured on `505f3e192` and did not move, or is history (a task's own before and after). Every figure here was measured on `505f3e192` by the command beside it, or is cited to the log or file that holds it and says so. `<scratch>/m3/` is the merge's and re-release's scratch, written by their implementer; this section's own is `<scratch>/t7/m3/`.

### What `main` brought

- **The move.** `git ls-remote origin refs/heads/main` and `git rev-parse origin/main` both print `365ae167d7f513b466b17a9016d54fab21835e97`: PR #281, *one resume pointer per run*, merged over `18cca6a7e`. `git log --format='%h %s' 18cca6a7e..365ae167d` lists 15 commits; `git diff --stat 18cca6a7e 365ae167d | tail -1` prints `76 files changed, 920 insertions(+), 362 deletions(-)`; `git diff --stat 18cca6a7e 365ae167d -- .github` prints nothing, so the chain's steps are the ones section 10 names.
- **Its releases**, by V5's reader at `365ae167d`: `workflows-core` 1.118.0, `product-workflows` **3.99.17** — the number this branch's re-release had used, published with other content — `dev-workflows` 4.73.8, `docs-workflows` 1.56.5, `security-workflows` 0.13.22; `prose-style`, `guideline-reviewers` and `acli` unchanged.
- **The full chain the controller had started on `443cdc94b`** was stopped at step 31 of 42, with no result (ledger line 111). No result of it is claimed anywhere in this record.

### The merge, `f4ede75f4`

`f4ede75f4`'s parents are `443cdc94b` and `365ae167d`; the merge base is `18cca6a7e`. `git show --remerge-diff f4ede75f4` prints a `remerge CONFLICT` line for eight files. Each was resolved as follows (`W/merge3-report.md`, section 1), each checked here against that diff and, for the two prose files, by `git diff --word-diff=plain 443cdc94b f4ede75f4`, which prints only `main`'s word changes:

| File | Resolution |
|---|---|
| `.claude-plugin/marketplace.json`, `plugins/workflows-core/.claude-plugin/plugin.json` | `main`'s `workflows-core` 1.118.0, which the re-release then bumped; `product-workflows` 3.99.17 merged without a conflict, both sides holding it |
| `plugins/workflows-core/CHANGELOG.md` | this batch's `[1.117.1]` section above `main`'s `[1.118.0]`, each word for word |
| `plugins/product-workflows/CHANGELOG.md` | both sides' `[3.99.17]` sections, this batch's first, each word for word, under two headings of one number until the re-release renumbered this batch's |
| `.claude/rules/plugin-updates-coupling.md` | this batch's bullet above `main`'s 1.118.0 bullet; `main`'s `db10d2633` had deleted the 3.97.0 and 3.98.0 bullets (`git log -S` over `18cca6a7e..365ae167d`), and its deletion of the 3.98.0 bullet, which this batch had kept, stands, so neither bullet does |
| PH §4.3 *What each option means* | this batch's `--later` clause, with `main`'s "the resume pointer" for `resume.md` in the emitter list |
| `plugins/product-workflows/commands/brd-package.md` *Ending early* | this batch's handoff-line clause, with `main`'s "no resume pointer" |
| `reference-parts/phase-handoff/handoff-to-main.md` (generated) | taken from `main`'s side by a path-level `git checkout --theirs`, which moved no branch or HEAD, then rewritten from the resolved PH by `python3 scripts/reference-parts.py generate` (ruling, ledger line 119) |

The files that merged without a conflict where both sides changed them — SRG, the script, `specs_git_lines.py`, the mutants file and the selftest — the merge review read for a clash of meaning and found none (`W/merge3-review.md`, *Auto-merged overlaps*). The merge moved no count of section 6's claim sweep (`<scratch>/t7/swc.py` over `f4ede75f4` against `4fa79fe37` for all three fixes' lists, compared file by file: 0 of 63 strings moved), so this batch's text came through it whole.

### The re-release, `505f3e192`

- **The versions.** `main`'s, read by `git show origin/main:plugins/<p>/.claude-plugin/plugin.json` — `workflows-core` 1.118.0, `product-workflows` 3.99.17 — each one patch up, as ruling R8 asks and the ruling at ledger line 112 named: **`workflows-core` 1.118.1, `product-workflows` 3.99.18**. V5's reader at `505f3e192`: those two in each `plugin.json` and its catalog entry, every other plugin equal to `main`'s, every description unchanged against `main` and equal between the two; `git diff origin/main HEAD -- .claude-plugin/marketplace.json` shows the two version lines and nothing else.
- **The sections.** `grep -n -m3 '^## '`: `## [1.118.1] — 2026-12-22` (line 8, 30 lines before 1.118.0's heading at 38) and `## [3.99.18] — 2026-12-22` (line 8, 19 lines before `main`'s 3.99.17 at 27); `git grep -c '^## .*Unreleased' HEAD -- 'plugins/*/CHANGELOG.md' | wc -l` prints 0; `git diff --numstat origin/main HEAD --` over the two CHANGELOGs prints `30 0` and `19 0`, so no released section is touched.
- **The copies renumbered**, and the ranges extended where `main`'s releases still behave as before (`W/merge3-report.md`, section 4): the coupling bullet; TF's RO-SIZE and M4-ENDING-EARLY; the to-test file's lead (line 686) and HANDOFF-MOVING (line 688), which now reads "1.118.1 or later: 1.116.0 to 1.118.0 asked this question at the consent step too"; and `product-workflows` 3.99.18's "unchanged from 3.99.14 to 3.99.17". `git grep -n -e '1\.117\.1' -e '3\.99\.17' HEAD --`, this record left out, finds four lines, each `main`'s own release or a range ending at it: the coupling file's line 17 (`main`'s 1.118.0 bullet), `product-workflows`' CHANGELOG lines 14 (the range) and 27 (`main`'s heading), and `workflows-core`'s line 40 (`main`'s 1.118.0 section).
- **The commit.** `git diff --stat f4ede75f4 505f3e192`: `8 files changed, 23 insertions(+), 23 deletions(-)` — the two manifests, the catalog, both CHANGELOGs, the coupling file, TF and the to-test file; nothing under `plugins/workflows-core/scripts/` or `scripts/selftests/` (the same command over those two prints nothing).

### Every figure that moved, re-measured on `505f3e192`

- **V1–V3.** The head measured, `505f3e192`, and `origin/main` then, `365ae167d`: `git rev-list --count 365ae167d..505f3e192`: **18**, 15 commits and 3 merges (`--no-merges`, `--merges`); `git rev-list --count 505f3e192..365ae167d`: 0. The four since section 1's fourteen: this record, `4ac6c564c`; its review round, `443cdc94b`; the merge, `f4ede75f4`; the re-release, `505f3e192`. The commit adding this section makes 19.
- **V4.** `git diff --stat 365ae167d 505f3e192 | tail -1`: **`24 files changed, 1207 insertions(+), 376 deletions(-)`**, two added (the plan and this record) and 22 modified. By `git diff --numstat` against `git diff --numstat 18cca6a7e 4fa79fe37`, file for file: every one of the 23 files of V4 carries the same delta save two — the coupling file, now `+1 −0` (`main` deleted the bullet this batch had deleted), and TF, `+19 −19` (LB18's first line, which the re-release re-dated) — and the 24th is this record, `+396` at `505f3e192`. `scripts/` still changed, so the docs self-test is still owed.
- **V5–V7.** The versions above. `len()` read as UTF-8: `CLAUDE.md` 34,479, unchanged; the coupling file **19,539** (`main`'s 18,353; 19,975 before the merge), so section 2's "25 characters under the warning" and the re-release review's parked Minors (ledger line 96) no longer hold — it is 461 characters under, and the 3.98.0 bullet they named is gone; all 48 rules files under 20,000, the coupling file the largest.
- **V8.** The noself chain's step 40 on `505f3e192`: **`specs-git selftest: PASS (3033 checks)`**; the implementer's own full runs printed the same on `f4ede75f4` and on `505f3e192` (`<scratch>/m3/selftest_merge.log`, `selftest_head.log`). 3,029 before the merge; the four more are `main`'s `tail_resume` checks: `--group tail_resume` prints `specs-git selftest: PASS (55 checks; partial: tail_resume)` at HEAD and `PASS (51 checks; partial: tail_resume)` at `4fa79fe37` (a `git archive` of it under `<scratch>/t7/`, `git init -q` in it; `<scratch>/t7/m3/tail_resume.log`). V9's six groups are as section 3 gives them; the merge review ran them on the merge and found the same counts (`W/merge3-review.md`, *What ran*: `hprep` 63, `hact` 95, `end` 278, `replay` 108, `lines` 158, `skill` 166).
- **V11.** `python3 scripts/selftests/mutants.py --check`, run here: **`mutants: 428 checked, 0 stale`**. A reader of the mutants file at `4fa79fe37`, `365ae167d` and HEAD: 427, 423, **428** — `main`'s `tail_resume_create_only` added, and its `tr_link` and `tr_link_print` rewritten, as against its own base `18cca6a7e`; none of this batch's removed or changed.
- **V12.** The merge implementer's `--only` runs, on scripts and a selftest that are the same at `f4ede75f4` and `505f3e192` (*The commit*, above), one run per group (`<scratch>/m3/mut_end.log`, `mut_hact.log`, `mut_hprep.log`, `mut_replay.log`, `mut_tr.log`, each last `mutants:` line): **11 killed of 11** — this batch's eight (`end` 5, `hact` 1, `hprep` 1, `replay` 1) and `main`'s three whose `old` the merge brought in (`tr_link`, `tr_link_print`, `tail_resume_create_only`). Not repeated here. With them, 38 distinct mutants have run in this batch (section 4's reader of `killed` lines over these five logs too) and the other 390 of the 428 were only `--check`ed, superseding section 4's 35 and 392.
- **Section 5.** `wc -c` at HEAD, against `4fa79fe37` and `365ae167d` (`<scratch>/t7/bytes-m3.txt`): the four files the merge moved —

  | File | `4fa79fe37` | `main` `365ae167d` | **HEAD** |
  |---|---|---|---|
  | `reference-parts/phase-handoff/handoff-to-main.md` | 157,756 | 156,753 | **157,763** |
  | `reference-parts/phase-handoff/require-on-main.md` | 250,912 | 251,102 | **251,102** |
  | `reference-parts/phase-handoff/branch-check.md` | 77,939 | 77,982 | **77,982** |
  | PH, whole | 463,367 | 462,562 | **463,572** |
  | SRG, whole | 325,213 | 324,528 | **325,340** |

  Each is `main`'s size plus this batch's delta (1,010 for `handoff-to-main.md` and PH, 812 for SRG, 0 for the other two). Every other file of section 5's table is unchanged, the skill **39,981** among them. The probe, re-run on HEAD as section 5 runs it, prints the same as on `4fa79fe37` (`diff` with `<scratch>/t7/ro/probe.out` prints nothing; `<scratch>/t7/m3/probe.out`), so **every sum stands**: 79,710, 70,498, 79,774, 70,562, 124,290 and 54,711, 80,436, 89,873 — no input of them moved. The chain's step 9 counts the same citations, 336, 392 and 157. TF's RO-SIZE and LB18 and the 1.118.1 CHANGELOG carry the new sizes (`W/rerelease3-review.md`, item 2).
- **Section 6.** The census over `505f3e192` equals `4fa79fe37`'s for every string of the three fixes' lists (`<scratch>/t7/sw/505f3e192.*`): neither the merge nor the re-release moved one.
- **Section 7.** `git show <ref>:docs/superpowers/to-fix.md | grep -c '^- \*\*'`: **78 at `365ae167d`, 77 at HEAD** — `main` filed and closed none since `18cca6a7e`. The entry reader finds the merge changed no entry and the re-release changed RO-SIZE, LB18 and M4-ENDING-EARLY (their figures and version numbers).
- **Section 10.** The noself chain on `505f3e192`: `<scratch>/m3/chain/gates-noself.log`, from 2026-12-22T17:28:56Z (`….log.start`), generated again from the merged workflow (ledger line 116), its last line **`CHAIN_EXIT=0 SECONDS=2013 HEAD=505f3e192`**; 41 `=== step` lines, 1,910 lines in all, no line holding `FAIL`. `<scratch>/t7/chaintable.py` over it, against section 10's table: every step's last line the same save three — step 14 `PASS: all 54 mermaid blocks in 1573 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)` (this record and `main`'s two new markdown files, `docs/superpowers/plans/` and `specs/` `2026-12-22-resume-pointer-per-run*.md`), step 40 `specs-git selftest: PASS (3033 checks)`, step 41 `mutants: 428 checked, 0 stale`.

### The reviews

| Review | Reviewer; verdict | Findings | What became of them |
|---|---|---|---|
| This record's fix round | `W/task-7-rereview-1.md`, scoped to `4ac6c564c..443cdc94b` | all five Minors and both nits ADDRESSED, no new breakage; two sentences of the record left stale or over-broad (section 11's "not reviewed"; section 9's plan row) | both fixed by this update (rulings, ledger lines 107, 109, which had left them for the landing) |
| The merge | opus, committed content only (`W/merge3-review.md`); *Approved* | 0 Critical; 3 Important, all for the re-release (the renumbering and the ranges; the byte figures the merge moved; the selftest and mutant counts); 1 Minor (RO-SIZE's "on this tree") | all closed in `505f3e192` |
| The re-release | sonnet (`W/rerelease3-review.md`); *Approved* | 0 Critical, 0 Important, 0 Minor | — |

### The rulings since section 8

Each line of the ledger holding `Ruling` after line 99, in order:

21. **Ledger line 103.** The record's Minors 1–5 and the nits on lines 115 and 293 are fixed before the full chain — a figure or citation wrong in a verification record is the defect the record exists to prevent, and each is a one-line edit to the record alone — cost if wrong: one more small commit before the full chain.
22. **Ledger line 104.** Task 7: parked — the nits on the load average with no saved log and on `<scratch>`'s lifetime — Ruling: left; neither is a figure a later reader acts on — cost if wrong: none.
23. **Ledger line 107.** The record's fix round gets its scoped re-review after the record's commit, though section 11 says that round was not reviewed — the fix loop ends every round with a re-review, and a further commit to the record would restart the 50-minute full chain; the stale sentence goes to the main controller as a landing condition, to be recorded in the landing's own section as 2b's was — cost if wrong: one sentence of the record is out of date until the landing appends the re-review's verdict.
24. **Ledger line 109.** Task 7: parked — record line 289's "folded into the plan" beside nt5's acceptance — Ruling: left for the landing's section with section 11's stale sentence; both are about the record's own process, not a figure — cost if wrong: one sentence over-broad until the landing.
25. **Ledger line 112.** Merge 365ae167d and re-release above it — workflows-core 1.118.1, product-workflows 3.99.18 — by one fresh implementer (opus) with the merge and the re-release as separate commits; then an opus review of the merge's resolutions and the auto-merged code overlaps, the noself chain, the full chain, and the record's update in a superseding section — cost if wrong: a resolution that drops one side's behaviour, which the review and both chains exist to catch.
26. **Ledger line 119.** Accept the path-level `git checkout --theirs` of a generated file inside the merge — it moved no branch or HEAD, and the file was then regenerated, which the merge review confirmed fresh — cost if wrong: none; noted for the main controller.

The third merge reopened the record, so the two sentences rulings 23 and 24 left for the landing are fixed in this update rather than at the landing: section 11 now gives the fix round's re-review, and section 9's plan row excepts nt5.

### What this update does not show, and the landing

- Everything section 11 lists still holds, save its version numbers: at `505f3e192` the live checks HANDOFF-MOVING and HANDOFF-DECLINED-STOPPED named `workflows-core` 1.118.1 and `product-workflows` 3.99.18 (the to-test file's lines 686 and 688), and the coupling bullet's pair was a `/brd-package` before 3.99.18 beside `workflows-core` 1.118.1 — 1.118.2 and 3.99.19 since the fifth merge (next section).
- **No mutant of this batch was run on `505f3e192` by this record**; the merge implementer's eleven are the evidence, on the same code.
- **This update was reviewed after its commit**, `660c1439c` (`W/record-update-review.md`: *Approved*; 0 Critical, 0 Important, three wording Minors — ledger line 112's ruling garbled, V12's clause on when its logs end, and the bullet on whether the update was reviewed, which said it was not — 20 figures re-derived and none wrong). The landing fixed all three.
- **For the landing**, superseding section 11's items 1, 2 and 4: both sections read 2026-12-22, re-dated if the landing falls on a later UTC day; 1.118.1 and 3.99.18 sit one patch above `origin/main` at `365ae167d`, and re-derive if `main` moves again; the full chain with the docs self-test runs on the commit that adds this update (*The full chain*, last). The next section's landing items supersede these: `main` moved twice more, and the versions re-derived.

## The fourth and fifth merges of `origin/main`, and the re-release above them (2026-12-22)

This section was written after `origin/main` moved a fourth and a fifth time, after the landing's commits and review, the merge of the fifth move and its review, and the re-release above it and its review. **It supersedes every figure above it that these merges or the re-release moved**, the third merge's section's included; a figure above that this section does not name was re-measured on `40efdb4d4` and did not move, or is history. Every figure here was measured on `40efdb4d4` by the command beside it, or is cited to the log or file that holds it and says so. `<scratch>/land/` is the landing's scratch, `<scratch>/m5/` the fifth merge's and re-release's, `<scratch>/final/` the final chain's, and this section's own is `<scratch>/t7/m5/`.

### The fourth move, merged at `5f6e8209e`

- **What it brought.** `origin/main` moved from `365ae167d` to `1c7c5ea47`, PR #282, *one macOS job*, while the controller's full chain on `660c1439c` ran (ledger line 127). `git log 365ae167d..1c7c5ea47` lists 2 commits; `git diff --stat 365ae167d 1c7c5ea47 | tail -1` prints `3 files changed, 8 insertions(+), 16 deletions(-)` — `.github/workflows/macos.yml`, `.claude/rules/gates.md` and `scripts/selftests/run-shipped.py`. No version moved: V5's reader gives the same eight versions at `365ae167d` and `1c7c5ea47`.
- **The merge.** The controller first left it to the landing (ruling, ledger line 128), then merged it there: `5f6e8209e`, parents `660c1439c` and `1c7c5ea47`. `git show --remerge-diff 5f6e8209e` prints no `remerge CONFLICT` line, and `git diff --name-only 660c1439c 5f6e8209e` names the three files alone, none of which this branch changes. It touched no file of section 5's table and added no markdown file.
- **macOS.** At `1c7c5ea47` and HEAD, `.github/workflows/macos.yml` is one job, `self-tests`, which runs `python3 scripts/selftests/run-shipped.py` with no selection under Python 3.11 — every shipped script's self-test side by side, the specs-git selftest among them — where `18cca6a7e` had two jobs, `--only specs-git.py` and `--except specs-git.py`. Section 11's *Linux only* bullet now says so (the landing review's Important, below).

### The landing's commit and review

- **`e43bf6d26`** fixed the record update review's three wording Minors (`W/record-update-review.md`; section 11's bullet on whether the third merge's update was reviewed) and added the full chain on `660c1439c` to *The full chain*, from its log.
- **The landing review** (sonnet, over `660c1439c..e43bf6d26`, `<scratch>/land/landing-review.md`): *Approved*; 0 Critical, 1 Important, 1 Minor, 1 Nit, every figure of the full chain's paragraph matching its log. This update fixes all three:
  - **Important** — section 11's *Linux only* bullet described `18cca6a7e`'s two-job workflow, and even then only half of it: rewritten for the one job.
  - **Minor** — *The full chain*'s paragraph on `660c1439c` did not say that run predates the merge of `1c7c5ea47`: it now does, and gives the chains run since.
  - **Nit** — the third merge's section's bullet on whether its update was reviewed called its own former text "this bullet, which said the update was not reviewed": now "the bullet on whether the update was reviewed, which said it was not".
- **The landing's chain**, on `e43bf6d26`, the merged tree: *The full chain*, last.

### The fifth move, merged at `3cc3721ac`

- **What it brought.** `git ls-remote origin refs/heads/main` and `git rev-parse origin/main` both print `bec34ebfd5cfce49bbc4941b0e0b59115ce7f67d`: PR #283, the resume-pointer follow-ups (*readable pointers alone supersede; create writes are atomic*). `git log 1c7c5ea47..bec34ebfd` lists 6 commits; `git diff --stat 1c7c5ea47 bec34ebfd | tail -1` prints `26 files changed, 404 insertions(+), 88 deletions(-)`, nothing under `.github/`. Its releases, by V5's reader: `workflows-core` **1.118.1** and `product-workflows` **3.99.18** — the two numbers this branch's re-release had used, published with other content — `dev-workflows` 4.73.9, `docs-workflows` 1.56.6, `security-workflows` 0.13.23.
- **The merge.** `3cc3721ac`, parents `e43bf6d26` and `bec34ebfd`, merge base `1c7c5ea47`. `git show --remerge-diff 3cc3721ac` prints `remerge CONFLICT` for three files, each resolved by keeping both sides word for word (`W/merge5-review.md`, *Conflicts*, checked there by script against each parent; the remerge diff shows the same):

  | File | Resolution |
  |---|---|
  | `.claude/rules/plugin-updates-coupling.md` | this batch's bullet above `main`'s new 1.118.1 bullet and its 1.118.0 bullet; `main`'s edit to the 1.118.0 bullet and its deletion of the `docs-workflows` 1.53.0 bullet kept |
  | `plugins/workflows-core/CHANGELOG.md` | this batch's section above `main`'s `[1.118.1]`, each verbatim, under two `[1.118.1]` headings until the re-release |
  | `plugins/product-workflows/CHANGELOG.md` | this batch's section above `main`'s `[3.99.18]`, each verbatim, under two `[3.99.18]` headings until the re-release |

  The files that merged without a conflict where both sides changed them — the script, `specs_git_lines.py`, SRG, the mutants file, the selftest, the catalog and the manifests — the merge review read for a clash of meaning and found none: the one place the two sides meet in behaviour, `_declined` over `main`'s `status()` skip of a `.tmp-` path, is consistent, since the end's owed decline paths are deliverable paths (`W/merge5-review.md`, *Auto-merged overlaps*). Nothing generated was stale there (`check-parts`; `generate` wrote nothing).
- **The census.** `<scratch>/t7/swc.py` over `5f6e8209e`, `3cc3721ac` and `40efdb4d4`, against `505f3e192`, for all three fixes' lists, compared file by file: 0 of 63 strings moved at any of the three.

### The re-release, `40efdb4d4`

- **The versions.** `main`'s, `workflows-core` 1.118.1 and `product-workflows` 3.99.18 (`git show origin/main:plugins/<p>/.claude-plugin/plugin.json`), each one patch up, as ruling R8 asks and the ruling at ledger line 131 named: **`workflows-core` 1.118.2, `product-workflows` 3.99.19**. V5's reader at `40efdb4d4`: those two in each `plugin.json` and its catalog entry, every other plugin equal to `main`'s (`dev-workflows` 4.73.9, `docs-workflows` 1.56.6, `security-workflows` 0.13.23, `prose-style` 0.8.7, `guideline-reviewers` 1.2.14, `acli` 0.1.6), every description unchanged against `main` and equal between the two; `git diff origin/main HEAD -- .claude-plugin/marketplace.json` shows the two version lines and nothing else.
- **The sections.** `grep -n -m3 '^## '`: `## [1.118.2] — 2026-12-22` (line 8, 30 lines before `main`'s 1.118.1 at 38) and `## [3.99.19] — 2026-12-22` (line 8, 19 lines before `main`'s 3.99.18 at 27); `git grep -c '^## .*Unreleased' HEAD -- 'plugins/*/CHANGELOG.md' | wc -l` prints 0; `git diff --numstat origin/main HEAD --` over the two CHANGELOGs prints `30 0` and `19 0`.
- **The copies renumbered, and the ranges extended** where `main`'s releases still behave as before: the coupling bullet ("`/brd-package` before 3.99.19"); TF's RO-SIZE, LB18 ("above `workflows-core` 1.118.1 it is 251,102") and M4-ENDING-EARLY; the to-test file's lead (line 686, "1.118.2 or later, with `product-workflows` 3.99.19 or later") and HANDOFF-MOVING (line 688, "1.118.2 or later: 1.116.0 to 1.118.1 asked this question at the consent step too"); and 3.99.19's "unchanged from 3.99.14 to 3.99.18" (`W/rerelease5-review.md`). `git grep -n -e '1\.118\.1' -e '3\.99\.18' HEAD --`, this record left out, finds 12 lines, each `main`'s own release or a range ending at it: the coupling file's line 17, `main`'s 1.118.1 bullet; LB18's range (TF line 249) and HANDOFF-MOVING's (to-test line 688); `product-workflows`' range (line 14) and `main`'s 3.99.18 heading and text (27, 29); `main`'s pages-only lines in the `dev-workflows`, `docs-workflows` and `security-workflows` CHANGELOGs (line 10 each); and `workflows-core`'s selftest bullet naming `main`'s 1.118.1 checks (line 27) and `main`'s 1.118.1 section (38, 40).
- **The coupling file.** `len()` read as UTF-8: 18,867 at `bec34ebfd`, **20,053** at the merge — past 20,000, where `validate-catalog.py` warns (`W/merge5-review.md`, Important 3) — and **19,402** at HEAD: the re-release deleted the file's oldest bullet, *Update `workflows-core` 1.114.1 with `dev-workflows` 4.73.1* (added in `3cbd3134c`, 2026-12-13, the earliest of the bullets at the merge by `git log -S` over each; 20,053 − 19,402 = 651 characters), as the file's rule asks. `main`'s `bec34ebfd` had itself deleted the `docs-workflows` 1.53.0 bullet (added in `538bc82a1`). Its first three bullets are now this batch's (1.118.2 with 3.99.19), `main`'s 1.118.1 and `main`'s 1.118.0, newest first.
- **The commit.** `git diff --stat 3cc3721ac 40efdb4d4`: `8 files changed, 20 insertions(+), 21 deletions(-)` — the two manifests, the catalog, both CHANGELOGs, the coupling file, TF and the to-test file; nothing under `plugins/workflows-core/scripts/` or `scripts/selftests/` (the same command over those two prints nothing).

### Every figure that moved, re-measured on `40efdb4d4`

- **V1–V3.** The head measured, `40efdb4d4`, and `origin/main` then, `bec34ebfd`: `git rev-list --count bec34ebfd..40efdb4d4`: **23**, 18 commits and 5 merges (`--no-merges`, `--merges`); `git rev-list --count 40efdb4d4..bec34ebfd`: 0; `git merge-base 40efdb4d4 bec34ebfd` is `bec34ebfd`. The five since the third merge's section: its update, `660c1439c`; the fourth merge, `5f6e8209e`; the landing's commit, `e43bf6d26`; the fifth merge, `3cc3721ac`; the re-release, `40efdb4d4`. The commit adding this section makes 24.
- **V4.** `git diff --stat bec34ebfd 40efdb4d4 | tail -1`: **`24 files changed, 1295 insertions(+), 377 deletions(-)`**, two added (the plan and this record) and 22 modified. Against the third merge's figures (`git diff --numstat 365ae167d 505f3e192`), file for file, two differ: the coupling file, now `+1 −1` (this batch's bullet, and the 1.114.1 bullet it deleted), and this record, `+484` at `40efdb4d4`. `scripts/` still changes, so the docs self-test stays owed.
- **V5–V7.** The versions above. `len()`: `CLAUDE.md` 34,479, unchanged; the coupling file 19,402, the largest of the 48 rules files, all under 20,000.
- **V8.** The implementer's full run on `40efdb4d4`: **`specs-git selftest: PASS (3039 checks)`**, exit 0 (`<scratch>/m5/selftest_head.log`); its run on the merge `3cc3721ac` and the merge review's printed the same (`<scratch>/m5/selftest_merge.log`; `W/merge5-review.md`, *What ran*), and so did the final full chain's step 41 on `40efdb4d4` (*The full chain*, last), which settles the re-release review's Minor. 3,033 before the merge; the six more are `main`'s 1.118.1 checks: `--group status --group tail --group tail_resume` printed `PASS (137 checks; partial: status, tail, tail_resume)` at `e43bf6d26` and `PASS (143 checks; …)` at `3cc3721ac` (`<scratch>/m5/groups_pre.txt`, `groups_merge.txt`; `W/merge5-report.md`, section 7). This batch's six groups of V9 are unchanged by the merge, `main`'s hunks lying in `status`, `tail` and `tail_resume` alone (`W/merge5-review.md`, *Auto-merged overlaps*).
- **V11.** `python3 scripts/selftests/mutants.py --check`, run here: **`mutants: 435 checked, 0 stale`**. A reader of the mutants file at `505f3e192`, `1c7c5ea47`, `bec34ebfd` and HEAD: 428, 423, 430, **435** — `main`'s seven added (`status_transient_passed_over`, `status_transient_session_paths`, `tl_seam_create_no_replace`, `tl_seam_create_tmp_removed`, `tl_seam_create_fallback_cut`, `tl_seam_create_exdev`, `tr_taken_line`) and its `tr_link_print` rewritten, as against its own base `1c7c5ea47`; none of this batch's removed or changed.
- **V12.** The implementer's `--only` runs on `40efdb4d4`, one invocation per group, every group's baseline passing (`<scratch>/m5/mut5/<group>.log`, each last `mutants:` line; `W/merge5-report.md`, section 9): **16 killed of 16** — this batch's eight (`end` 5 of 5, `hact` 1, `hprep` 1, `replay` 1) and the eight of `main`'s whose `old` the merge brought in or rewrote (`tail` 4 of 4, `status` 2 of 2, `tail_resume` 2 of 2: `tr_link_print`, `tr_taken_line`). Not repeated here. With them, 45 distinct mutants have run in this batch (the same reader of `killed` lines over all seventeen logs) and the other 390 of the 435 were only `--check`ed, superseding the third merge's section's 38 and 390.
- **Section 5.** `wc -c` at HEAD against `505f3e192` and `bec34ebfd` (`<scratch>/t7/m5/bytes.txt`): one file moved — **SRG, 325,340 → 325,686**, `main`'s 324,874 (its §2.1 step 1 paragraph on `.tmp-` names, 346 bytes more than `1c7c5ea47`'s 324,528) plus this batch's 812. Every other file of section 5's table is as the third merge's section gives it: `handoff-to-main.md` 157,763, `require-on-main.md` 251,102, `branch-check.md` 77,982, PH 463,572, the skill **39,981**. The probe, re-run on HEAD as section 5 runs it, prints the same as on `4fa79fe37` (`diff` with `<scratch>/t7/ro/probe.out` prints nothing; `<scratch>/t7/m5/probe.out`), so **every sum stands**: 79,710, 70,498, 79,774, 70,562, 124,290 and 54,711, 80,436, 89,873 — no input of them moved. TF's RO-SIZE carries 325,686 (`W/rerelease5-review.md`).
- **Section 6.** The census over `40efdb4d4` equals `505f3e192`'s, and so `4fa79fe37`'s, for every string of the three fixes' lists (above).
- **Section 7.** `git show <ref>:docs/superpowers/to-fix.md | grep -c '^- \*\*'`: **78 at `bec34ebfd`, 77 at HEAD**. The entry reader finds `main` changed no entry since `1c7c5ea47`, neither merge changed one, and the re-release changed RO-SIZE, LB18 and M4-ENDING-EARLY (their figures and version numbers).

### The reviews

| Review | Reviewer; verdict | Findings | What became of them |
|---|---|---|---|
| The landing | sonnet, over `660c1439c..e43bf6d26` (`<scratch>/land/landing-review.md`); *Approved* | 0 Critical; 1 Important (section 11's *Linux only* bullet stale), 1 Minor (*The full chain* predating the fourth merge), 1 Nit (the reviewed-update bullet's self-reference) | all three fixed in this update |
| The fifth merge | opus, committed content only (`W/merge5-review.md`); *Approved* | 0 Critical; 3 Important, all for the re-release — the numbering and the ranges, this record's among them; the figures the merge moved (SRG 325,686; 3,039 checks; 435 mutants); the coupling file at 20,053 characters — 0 Minor | the first two closed in `40efdb4d4`, save this record's lines, which this update covers; the third by the 1.114.1 bullet's deletion. Its line for the `--only` run of the 16 mutants either side added or changed holds an unfilled placeholder, so it reports no verdict for them; the implementer's runs (V12) are the evidence |
| The re-release | sonnet (`W/rerelease5-review.md`); *Approved* | 0 Critical; 1 Important (this record still names 1.118.1 / 3.99.18); 1 Minor (the 3,039 checks to be confirmed by a run) | the Important is this update; the Minor, V8 |

### The rulings since the third merge's section

Each line of the ledger holding `Ruling` after line 119, in order:

27. **Ledger line 125.** Record update: parked — the three wording Minors of record-update-review.md — Ruling: left for the landing's section, which records this review anyway — a further commit now would restart the 50-minute full chain for three wording points that state no figure — cost if wrong: three sentences imprecise until the landing.
28. **Ledger line 128.** Do not merge 1c7c5ea47 here — it merges cleanly, changes no file of this branch and no release, and a merge would restart the hour-long full chain; it goes to the main controller as a landing condition — cost if wrong: the landing makes one clean merge and re-runs its own chain, as it would for any later move of main.
29. **Ledger line 131.** Same discipline as the third merge — fresh opus implementer merges bec34ebfd (both sides kept, generated files regenerated) and re-releases at workflows-core 1.118.2 / product-workflows 3.99.19 in separate commits; opus merge review, sonnet re-release review; record superseding section for the fourth and fifth merges incl. the landing review's three findings, then its review; the full chain in a detached snapshot worktree on the final code head — cost if wrong: as for the third merge.
30. **Ledger line 135.** Start the full chain on 40efdb4d4 before the merge review and the implementer's own checks end — it runs in a snapshot worktree, so it blocks no edit, and it saves an hour before midnight UTC; if a review or check forces a code commit, the chain runs again on the new head — cost if wrong: one wasted chain run.

Ruling 27's three Minors were fixed at the landing, in `e43bf6d26`. Ruling 28 was overtaken at the landing, which merged `1c7c5ea47` at `5f6e8209e` and ran its chain on the merged tree (ledger line 130).

### What this update does not show, and the landing

- **No live run**, as section 11 says; the live checks HANDOFF-MOVING and HANDOFF-DECLINED-STOPPED now name `workflows-core` 1.118.2 and `product-workflows` 3.99.19 (the to-test file's lines 686 and 688), and the coupling bullet's pair is a `/brd-package` before 3.99.19 beside `workflows-core` 1.118.2.
- **The third merge's section's own version numbers** — its re-release's 1.118.1 and 3.99.18 (its *The re-release* bullets, its section-5 bullet, ruling 25's text, its landing bullet) — are what `505f3e192` shipped, history, and stand; this section supersedes them.
- **No mutant was run on `40efdb4d4` by this record**; the implementer's are the evidence (V12).
- **This update was not reviewed** before its commit.
- **For the landing**, superseding section 11's items and the third merge's section's: the two CHANGELOG sections read 2026-12-22 (V6), re-dated if the landing falls on a later UTC day; 1.118.2 and 3.99.19 sit one patch above `origin/main` at `bec34ebfd`, and re-derive if `main` moves again; the full chain with the docs self-test on the final head is in *The full chain*, last.

## The full chain, with the docs self-test (the controller's)

Each run is the controller's: a `gates-full.sh` generated from the workflow's `run:` steps, all 42 of them, the docs self-test (`./scripts/check-docs.sh --selftest`) among them, since `scripts/` changed (V4). The run it had started on `443cdc94b` was stopped with no result (ledger line 111).

The run on `660c1439c` (`<scratch>/full2/gates-full.log`, from 2026-12-22T18:28:35Z to 19:32:12Z by `….log.start` and `….log.end`): its last line **`CHAIN_EXIT=0 SECONDS=3817 HEAD=660c1439c`**; 42 `=== step` lines and no line holding `FAIL`. Step 6, the docs self-test, ends `SELFTEST PASS`; step 15 prints `PASS: all 54 mermaid blocks in 1573 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)`; step 41 `specs-git selftest: PASS (3033 checks)`; step 42 `mutants: 428 checked, 0 stale`. This paragraph was written at the landing, from the log. **This run predates the fourth and fifth merges**: it ran neither `1c7c5ea47`'s `gates.md`, `macos.yml` and `run-shipped.py` nor `bec34ebfd`'s code.

The landing's run, on `e43bf6d26`, the tree with `1c7c5ea47` merged (`<scratch>/land/gates-full.log`, from 2026-12-22T19:36:05Z to 20:26:35Z by `….log.start` and `….log.end`): its last line **`CHAIN_EXIT=0 SECONDS=3030 HEAD=e43bf6d26`**; 42 `=== step` lines, 2,347 lines in all, and no line holding `FAIL`. Step 6 ends `SELFTEST PASS`; step 15 prints `PASS: all 54 mermaid blocks in 1573 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)`; step 41 `specs-git selftest: PASS (3033 checks)`; step 42 `mutants: 428 checked, 0 stale`. It predates the fifth merge.

The final run, on `40efdb4d4`, the head the section on the fourth and fifth merges measures, started before the fifth merge's review and the implementer's checks had ended (ruling, ledger line 135), generated by `mkchain.py` from `40efdb4d4`'s `.github/workflows/validate-catalog.yml` (42 `run:` steps there: `git show 40efdb4d4:.github/workflows/validate-catalog.yml | grep -cE '^[[:space:]]*(- )?run:'` prints 42, where a bare `grep -c 'run:'` also counts two comment lines and prints 44; 42 in the chain), in the detached snapshot worktree `.worktrees/2bfu-final`, since removed (`<scratch>/final/gates-full.log`, from 2026-12-22T20:52:48Z to 21:58:33Z by `….log.start` and `….log.end`): its last line **`CHAIN_EXIT=0 SECONDS=3945 HEAD=40efdb4d4`**; 42 `=== step` lines, 2,347 lines in all, and no line holding `FAIL`. Step 6, the docs self-test, ends `SELFTEST PASS`; step 10 counts the entry-point files' citations as section 5 gives them, 336, 392 and 157; step 15 prints `PASS: all 54 mermaid blocks in 1573 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)`; step 41 `specs-git selftest: PASS (3039 checks)`; step 42 `mutants: 435 checked, 0 stale`. This paragraph was written from the log, after the run ended. This record's update for the fourth and fifth merges changes this file alone, under `docs/superpowers/`, which no selftest reads; the quick gates that read it ran on it (*After this record was written*).
