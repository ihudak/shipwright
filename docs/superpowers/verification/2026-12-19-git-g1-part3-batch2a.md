# GIT-G1 Part 3 batch 2a — the scripted gates and the start's question — `workflows-core` 1.115.0, `product-workflows` 3.99.13, `dev-workflows` 4.73.5, `security-workflows` 0.13.20 — verification record

**Plan:** `docs/superpowers/plans/2026-12-11-git-g1-part3-batch2-scripted-handoff-and-gates.md`, seventeen tasks, with its census `docs/superpowers/plans/2026-12-11-git-g1-p3b2a-census.md`. **Design:** `docs/superpowers/specs/2026-11-13-git-g1-part3-design.md`, its parent `docs/superpowers/specs/2026-11-08-git-g1-shared-specs-git-design.md`, and the questions with the maintainer's answers M1 to M7 (all A, 2026-12-11), `docs/superpowers/specs/2026-12-11-git-g1-part3-batch2-design-questions.md`. **Release:** `workflows-core` 1.114.6 → **1.115.0**, `product-workflows` 3.99.12 → **3.99.13**, `dev-workflows` 4.73.4 → **4.73.5**, `security-workflows` 0.13.19 → **0.13.20**, each section dated 2026-12-19; `docs-workflows` stays 1.56.0, its files untouched. **Branch:** `feat/git-g1-p3-batch2a`, cut from `origin/main` at `2c2de5b4f`; it merged `origin/main` at `43d95e635` before Task 14 (`3d00a36a5`). **Beside this file:** its rulings, `2026-12-19-git-g1-part3-batch2a-rulings.md` — every `Ruling` line of the controller's ledger, word for word — and its ledger, `2026-12-19-git-g1-part3-batch2a-ledger.md` — the controller's `progress.md`, copied whole save four lines' machine-local paths, with ruling R-O's commit-id map after it.

**Measured at `f6c91ccaf`**, the head once the final re-review's five residuals were filed (ruling R-BD), on a working tree that adds this record, its rulings, its ledger and five lines to two files under `docs/superpowers/` (section 7), against the branch's merge base with `origin/main`, `43d95e635`. It was written after the final whole-branch review, its one fix wave and that wave's re-review, after ruling R-O's rewrite of the branch's commit messages and after the residuals' filing — written last, as `CLAUDE.md` asks of a verification record. Its review found two counts and four claims that did not reproduce; its one fix round, after `3181a5617`, corrected each and re-derived it on that tree (section 9's anchor counts, V9's citations, section 7's translated ids, the rulings and ledger headers, *After this record was written*), filed P20's gaps (V13) and fixed the timing recipe (V10).

**Commit ids.** Ruling R-O rewrote the messages of 46 of the branch's 52 commits once the fix wave's re-review was in (`git filter-branch --msg-filter`, every tree unchanged), so every id this record gives is the rewritten one. The ledger, the task reports and the reviews in the workspace give the old ids; the map at the end of the ledger file translates each, and this record cites none of the old, save as part of two of `W`'s file names (`mut-33fc/`, `mutants-33fc-summary.txt`, named for the old id of Task 14's commit, now `f3ad3f1dd`).

`W` below is the run's workspace, `.superpowers/sdd/2026-12-11-git-g1-part3-batch2-scripted-handoff-and-gates/`, git-ignored, which holds the plan's task briefs, every report, review and re-review, the final review and its fix report, and `carry/` (the mutant run's logs, the generated gate chains, the commit-id map). `<scratch>` is the controller's scratch folder for this batch, a `gitg1/` folder under the session's scratchpad, and `S` is this record's own folder in it, `<scratch>/t17/`. Neither is in the tree, so their files are cited by name. A "ledger line *n*" is `progress.md`'s line *n*, as the to-fix entries and the reviews cite it — line *n* + 13 of the ledger file. Short names: PH `plugins/workflows-core/references/phase-handoff.md`; SRG `plugins/workflows-core/references/specs-repo-git.md`; the script `plugins/workflows-core/scripts/specs-git.py`; the module `plugins/workflows-core/scripts/specs_git_handoff.py`; the lines module `plugins/workflows-core/scripts/specs_git_lines.py`; the skill `plugins/workflows-core/skills/specs-git/SKILL.md`; the loader `plugins/workflows-core/skills/reference/SKILL.md`; the selftest `scripts/selftests/specs_git_selftest.py`; the mutants file `scripts/selftests/specs-git-mutants.json`; TF `docs/superpowers/to-fix.md`; the census the plan's census above.

**Where each figure comes from.** Sections 1 to 9 were measured on this tree on 2026-12-19, each by the command beside it, save where a sentence names a run this record did not repeat: then it names the run, its log and the commit it ran on, and says so. Section 10 states the reviews in `W` and the ledger, each cited by file or ledger line. Section 11 is this record's run of the full CI list.

## Where and how it was measured

- **The machine.** 12 cores (`nproc`), Linux 6.18.67, git 2.56.1, Python 3.15.2 as `python3`, Node 26.14.0, GNU bash 5.3.20. The load average stood near 1 during the group runs (`uptime`: 1.00 to 1.24) and rose with the gate chain.
- **Where.** Every command ran from the worktree's top level unless it says otherwise. The base's selftest and the sweep's earlier counts read `git archive`s of their commits under `S` (`S/base/` at `43d95e635`, `S/b14/` at `4dfa418ea`, `S/c14/` at `f3ad3f1dd`, `S/a14/` at `b132ddbcb`), each with `git init -q` run in it; nothing they ran touched the worktree. `TMPDIR` was a folder under `<scratch>` for every command. Nothing was pushed, merged or switched, and no stash was used.
- **The remote.** `git fetch origin` ran once, before section 1's figures: `origin/main` is `43d95e635bb90f43ea6700b898fd90e058a4f426`, unmoved since the merge.
- **No agent was dispatched** and no `claude -p` ran.

## 1. The tree

- **V1. The branch and the head.** Commands: `git branch --show-current`, `git rev-parse HEAD`, `git status --short`. Result: `feat/git-g1-p3-batch2a`; `f6c91ccaf5187b7477265f58d5cb207643677e19`; nothing but the files this record adds and the two it edits (section 7).
- **V2. `main`.** Commands: `git rev-parse origin/main`, `git merge-base HEAD origin/main`, `git rev-list --count HEAD..origin/main` and `origin/main..HEAD`. Result: `origin/main` and the merge base are both `43d95e635`; **`HEAD..origin/main` counts 0**, so no merge is owed; `origin/main..HEAD` counts **53**: the branch's 52 commits and the residuals' filing, `f6c91ccaf`.
- **V3. The commits on top of `main`.** Command: `git log --reverse --format='%h %s' origin/main..HEAD`, read against the ledger. Result, by task (the review and each fix round in section 10):
  - **The plan**, 5: `8fd168327`, `e0d3cc0ed`, `204578e13`, `45f1075d9` and their merge, `8585d8752`.
  - **Task 1**, the census: `cbaf6cb16`. **Task 2**, the module's place: `ca7f1ba89`, `71b4fc15d`. **Task 3**, the start's question: `ae0e7543f`. **Task 4**, a re-run asks before it moves: `0317968cf`, `05bad580d`, `386174a2c`. **Task 5**, `require-on-main` in the script: `8bb234e91`, `5c68c72d8`. **Task 6**, its stops: `11f45e212`, `637f251ef` (ruling R-V's literal pathspecs), `c734656f7`. **Task 7**, the stops under an open run and the ignored-copy read: `fd267420f`, `6d66b20d2`. **Task 8**, row C's repair: `33a856512`, `878fb7595`, `31ee7eb3e`. **Task 9**, `branch-check`: `121e54de8`, `7d6da2d40`, `d20d8ea23`. **Task 10**, `locate`: `36f9e607f`, `2be2f3306`, `6264fc570`, `900b73048`. **Task 11**, the generated skill files: `451145ff2`, `cfb3a5d2f`. **Task 12**, the loader's routing: `4c406968f`, `d3c543a80`. **Task 13**, the served citations: `807dbfe48`, `b81d48f64`, `a34910edb`, `31db9d737`, `a01bc97dc`, `4b13a26ad`, `59b84a868`, `e18ba2462`, `1d1352be9`.
  - **The merge of `origin/main`** (ruling R-AS): `3d00a36a5`, whose second parent is `43d95e635`, and the census re-derived on it, `4dfa418ea`.
  - **Task 14**, the claim sweep: `f3ad3f1dd`, `b132ddbcb`. **Task 15**, RO-SIZE: `094d43881`, `3c5443588`. **Task 16**, the release: `79f101d9b`, `abf7ca610`. **The final fix wave**: `b1306fc53`, `3f1d2e97b`. **Task 17**: `f6c91ccaf`, the five residuals filed.

  5 + 1 + 2 + 1 + 3 + 2 + 3 + 2 + 3 + 3 + 4 + 2 + 2 + 9 + 2 + 2 + 2 + 2 + 2 + 1 = 53, two of them merges (`git rev-list --count --merges origin/main..HEAD` prints 2).
- **V4. The files.** Command: `git diff --stat 43d95e635 HEAD | tail -1`, `--name-status` and `--numstat`, grouped by area. Result: **`281 files changed, 16490 insertions(+), 733 deletions(-)`**, 173 added and 108 modified:
  - `plugins/workflows-core/`, 26 files (`+3,294 −211`): the module `+1,870` (new), the script `+496 −44`, the lines module `+312 −6`, `specs_git_state.py` `+35 −12`; PH `+153 −50` and SRG `+58 −17`, `addressing.md` `+21`; the skill `+83 −11` and its three new generated files `gates.md`, `stops.md` and `stops-missing.md`; the generated `require-on-main.md` `+81 −35`, `branch-check.md` `+33 −16`, `handoff-to-main.md` `+1 −1`; its CHANGELOG `+57`.
  - `plugins/product-workflows/` 25 files (`+105 −73`), `plugins/dev-workflows/` 13 (`+35 −17`), `plugins/security-workflows/` 3 (`+19 −4`); nothing under `plugins/docs-workflows/` (`git diff --name-only 43d95e635 HEAD -- plugins/docs-workflows` prints nothing).
  - `scripts/`: the selftest and the mutants file with `mutants.py`, 3 files (`+6,735 −284`); `scripts/reference-parts.py` (`+444 −66`); 192 fixture files (`+3,762 −27`) — 165 added, in 15 new cases (`routed_*`, `skillfile_*`), and 27 modified, each a case's loader `SKILL.md`.
  - 9 rules files (`+20 −10`), `CLAUDE.md` (`+2 −2`), `docs/maintainers/rationale.md` (`+4 −2`), `.claude-plugin/marketplace.json` (`+4 −4`), and 6 files under `docs/superpowers/` (`+2,066 −33`: the questions, the plan, batch 2b's plan, the census, TF and `to-test-on-real-project.md`).

  26 + 25 + 13 + 3 + 3 + 1 + 192 + 9 + 1 + 1 + 1 + 6 = 281. **`scripts/` changed**, so the local exception of `CLAUDE.md` § *Running the gates* does not apply, and the docs self-test runs in the chain (section 11).

## 2. The release

- **V5. The versions.** Command: a reader of every `plugin.json` and its `.claude-plugin/marketplace.json` entry at each ref, by `git show`. Result:

  | Plugin | HEAD `plugin.json` | HEAD catalog | `main` `43d95e635` |
  |---|---|---|---|
  | `workflows-core` | **1.115.0** | 1.115.0 | 1.114.6 |
  | `product-workflows` | **3.99.13** | 3.99.13 | 3.99.12 |
  | `dev-workflows` | **4.73.5** | 4.73.5 | 4.73.4 |
  | `security-workflows` | **0.13.20** | 0.13.20 | 0.13.19 |
  | `docs-workflows` | 1.56.0 | 1.56.0 | 1.56.0 |
  | `prose-style`, `guideline-reviewers`, `acli` | 0.8.6, 1.2.13, 0.1.6 | the same | the same |

  `git diff 43d95e635 HEAD -- .claude-plugin/marketplace.json` shows the four version lines and nothing else. `workflows-core` takes a minor version for its four new subcommands (`require-on-main`, `branch-check`, `ignored`, `locate`), the other three a patch (Task 16's report, Step 2).
- **V6. The CHANGELOG sections.** Commands: `grep -n -m3 '^## '` of each released plugin's CHANGELOG; `git grep -c '^## .*Unreleased' HEAD -- 'plugins/*/CHANGELOG.md' | wc -l`. Result: `## [1.115.0] — 2026-12-19` (`workflows-core`, line 8, 57 lines before 1.114.6's heading at 65), `## [3.99.13] — 2026-12-19` (line 8), `## [4.73.5] — 2026-12-19` (line 8), `## [0.13.20] — 2026-12-19` (line 8); **0 `Unreleased` headings**. Nothing gates a stale date if the landing slips past 2026-12-19 (UTC).
- **V7. The sizes and the descriptions.** Command: each file measured as `scripts/validate-catalog.py` measures it, `len()` of the text read as UTF-8. Result:
  - `CLAUDE.md` 34,345 on `main`, **34,460** at HEAD, under the batch's cap of 35,926 and the warning at 36,000.
  - The nine rules files the batch changed, `main` → HEAD: `gates-reference-parts.md` 6,261 → 8,746; `plugin-updates-coupling.md` 15,119 → 18,162; `product-workflows.md` 12,922 → 13,121; `specs-git-selftest.md` 11,707 → 11,789; `workflows-core.md` 14,223 → 14,735; `workflows-core-git.md` 12,257 → 12,453; `workflows-core-handoff.md` 4,017 → 5,965; `workflows-core-read-only.md` 3,975 → 4,033; `workflows-core-tail.md` 6,314 → 6,440. **All 48 rules files are under 20,000**; the largest is `docs-workflows-backlog.md`, 18,917, unchanged.
  - **Every plugin's description is unchanged** against `main`, in `plugin.json` and the catalog alike.

## 3. The selftest

- **V8. At the base.** Command: `git archive 43d95e635 | tar -x -C S/base`, `git init -q` there, then `GITHUB_ACTIONS= python3 plugins/workflows-core/scripts/specs-git.py --selftest` from it, timed. Result: **`specs-git selftest: PASS (2265 checks)`**, exit 0, from 10:48:51 to 10:57:58 UTC, 547 s (`S/base-selftest.log`). It agrees with the docs-workflows to-fix release's record, `2026-12-18-docs-workflows-to-fix-2026-12.md`, step 41, measured at `60f6985d6`, whose `plugins/workflows-core/scripts` and `scripts/selftests` trees are `43d95e635`'s (`git rev-parse <c>:<path>` prints `42eb0f1e7` and `5d65db1b1` at both).
- **V9. At the tip.** The full chain's step 41 (section 11), on this tree: **`specs-git selftest: PASS (2714 checks)`**, with no `partial:`. 2,265 → 2,714 is 449 checks more: 345 in the six new groups (V10) and 104 added to the groups the base had. The merge's, Task 14's and Task 15's runs printed 2,701 (ledger lines 347, 352 and 370), and so did Task 16's chain (`<scratch>/gates-T16.log`, line 1824), and the selftest has changed since only in the final fix wave's `b1306fc53` (`git log --format=%h 4dfa418ea..HEAD -- scripts/selftests/specs_git_selftest.py` prints it alone), so the other 13 are its.
- **V10. The groups the batch added, each alone.** Commands: `python3 plugins/workflows-core/scripts/specs-git.py --selftest --group '?'`, with `GITHUB_ACTIONS` empty, at the base's archive and at HEAD, its group list compared; then, for each group only HEAD lists, the loop of `.claude/rules/specs-git-selftest.md` § *How long it takes* with `TIMEFORMAT='<group> %3R s'`, each run's last line kept, from 11:03:52 to 11:06:28 UTC (`S/groups-new3.log`). Result: **23 groups at the base, 29 at HEAD**, the six new ones listed after `midrun` and before `tail`, none of the base's gone:

  | Group | Its line | Time |
  |---|---|---|
  | `ask` | `specs-git selftest: PASS (45 checks; partial: ask)` | 34.3 s |
  | `rom` | `PASS (46 checks; partial: rom)` | 14.9 s |
  | `rom_stop` | `PASS (113 checks; partial: rom_stop)` | 33.3 s |
  | `rom_repair` | `PASS (25 checks; partial: rom_repair)` | 20.5 s |
  | `bcheck` | `PASS (64 checks; partial: bcheck)` | 38.0 s |
  | `locate` | `PASS (52 checks; partial: locate)` | 14.9 s |

  345 checks in the six. A `partial:` line is evidence about its group alone. **The rules file's own loop prints a garbled time** here: its `TIMEFORMAT="$g %1R s"` printed `rom 14.: s` and `bcheck 37.: s` in a first timed pass (`S/groups-new2.log`), and `bash -c "TIMEFORMAT='%1R'; time sleep 0.96"` prints `0.:` under bash 5.3.20 — the tenths digit rounding past 9 — so this record took `%3R`. Task 15's report met the same (`17.:`, its *Step 3*). `%2R` garbles the same way (`TIMEFORMAT='%2R'` over `sleep 0.996` prints `0.:0`), and `%3R` does not. **This record's fix round changed the recipe to `%3R`**, the one change to `.claude/rules/specs-git-selftest.md` (its line 48), and ran the fixed loop on two groups: `status 1.861 s`, `rom 19.930 s` (`S/recipe-fixed.log`).

## 4. The mutants

- **V11. The file.** Command: `python3 scripts/selftests/mutants.py --check`. Result: **`mutants: 252 checked, 0 stale`**. Against `main`, by a reader of the mutants file at `43d95e635` and at HEAD: **195 on `main`, 252 at HEAD**, 57 new, none removed, and none of `main`'s 195 changed. The 57 by group: `ask` 9, `rom` 6, `rom_stop` 13, `rom_repair` 9, `bcheck` 14, `locate` 5, `skill` 1.
- **V12. Every mutant's outcome, and where it was last run.**

  | Run | Commit | Mutants | Outcome | Evidence |
  |---|---|---|---|---|
  | Every mutant the file then held, in four shards, by the controller (ruling R-AV) | an archive of `f3ad3f1dd` (Task 14) | 242 — the four shards' ids are the 242 of `git show f3ad3f1dd:scripts/selftests/specs-git-mutants.json`, `diff` printing nothing | **239 killed, 3 survived**, 0 stale, 0 timed out, 0 on a red baseline: shards 61/61, 61/61, 57/60, 60/60, each 4,787 to 5,482 s | `W/carry/mut-33fc/log.0`–`log.3`, `W/carry/mutants-33fc-summary.txt`; **not repeated here** |
  | Every `lines` and `skill` mutant, by Task 15, once Task 14's fix round had changed the prose those groups read | `b132ddbcb` | 14 | **14 killed** | `<scratch>/t15-mut.log`; not repeated here |
  | Every mutant of the eleven groups the final fix wave changed — `state`, `lines`, `start`, `midrun`, `ask`, `rom`, `rom_stop`, `rom_repair`, `bcheck`, `locate`, `skill` — 10 of them new | the wave's working tree, before its commit `b1306fc53` | 79 | 78 killed and 1 stale — `rom_repair_rr_other_open_after`, whose line the wave moved, run from a copy taken before its `old` text was rewritten; that one, rewritten, then run alone: killed (`W/final-fix-report.md`, *Tests run*) | `<scratch>/mut-touched.log`; the lone run has no log |
  | The 11 mutants the wave added or rewrote, by this record: `python3 scripts/selftests/mutants.py` with one `--only` for each | this tree (`f6c91ccaf`), 11:06:51 to 11:17:55 UTC, 664 s | 11 | **`mutants: 11 killed, 0 survived, 0 stale, 0 timed out, 0 on a red baseline, of 11`**, `rom_repair_rr_other_open_after` among them | `S/mut11.log` |

  So of the 252: the 79 in the wave's eleven groups were killed on the wave's tree, and the 11 among them the wave added or rewrote were killed again here, among them the rewritten one, whose lone kill the wave logged nowhere; the other 173, in the 18 groups it did not change, were last run on `f3ad3f1dd`, 170 killed and 3 surviving. **Between `f3ad3f1dd` and HEAD, only `b1306fc53` changed a script under `plugins/workflows-core/scripts/`** (`git log --format=%h f3ad3f1dd..HEAD -- plugins/workflows-core/scripts/` prints it alone): `specs-git.py` `+36 −24`, the module `+39 −18` and the lines module `+3 −1` (`git show --numstat b1306fc53`). The 173 were not re-run on it; `--check` finds each one's `old` text still there.
- **The three survivors** are TAIL-G1's: `tu_link_refused` (group `tail_followups`), `tc_link_refused` (`tail_cost`) and `tr_link` (`tail_resume`), each a link-refusal line of `plugins/workflows-core/scripts/specs_git_tail.py`, which the batch never touched (`git diff --stat 43d95e635 HEAD -- plugins/workflows-core/scripts/specs_git_tail.py` prints nothing). Each also survives on an archive of `origin/main` `43d95e635` (ledger lines 368, 371, 378). Filed as TF's TU-LINK (ruling R-AW).
- **V13. The new mutants, against the check families of the questions' P20.** P20 asks for one mutant per new scenario group and one for each check family the design's §9 names for batch 2. Command: a reader of the mutants file listing each new mutant's `group` and `fails`, and `grep -oE '"<label>: '` of the selftest for each family's checks, with the labels the selftest builds at run time from its move, row and order loops (`ask_rerun_<move>_<order>`, `rom_midrun_<row>_<order>`, `bc_behind_midrun_<order>`, `rr_other_open_<order>`, `bc_switch_other_open_<order>`) — the third column counted check by check in this record's fix round, where it first named some of them as a class. A check counts as having a mutant where a mutant's `fails` begins its label and colon. Result:

  | P20's family | The new mutants whose `fails` begins one of its checks | Its checks with no mutant |
  |---|---|---|
  | One per new group | every group has one or more: `ask` 9, `rom` 6, `rom_stop` 13, `rom_repair` 9, `bcheck` 14, `locate` 5 | — |
  | Each answer of the question | `ask_ask_finished` and `ask_midrun_ending_kept` (*Finished or abandoned*: `ask_finished`); `ask_end_protection_late` (`ask_end_after_reads`: the answer's write after every read); `ask_ask_in_progress_end_same_command` (*Still in progress*, the same command's end) | `ask_in_progress` (the second option's stop line and flag), `ask_in_progress_end` |
  | Several open runs | `ask_ask_new_open_between` (a run opened after the question, the answer carrying both) | `ask_several` (one question naming both, oldest first) |
  | A re-run and a continuation not asked | none | `ask_rerun_not_asked`, `ask_resume_not_asked` |
  | A remade first start asked | none | `ask_remade_first_start` |
  | A logging command unchanged | `ask_ask_logging_unchanged` | — |
  | Each moving call, for each answer and start order | `ask_rerun_catchup_after`, `ask_rerun_switch_back_before`, `ask_rerun_replay_before` (the re-run's moves); `rom_repair_rr_other_open_after` (row C's repair); `bcheck_bc_switch_other_open_after` (§6.2's switch) | `ask_rerun_switch_back_after`, `ask_rerun_catchup_before`, `ask_rerun_merged_leave_before`, `ask_rerun_merged_leave_after`, `ask_rerun_replay_after`, `ask_rerun_b2_before`, `ask_rerun_b2_after`, `ask_rerun_b4_before`, `ask_rerun_b4_after`, `rr_other_open_before`, `bc_switch_other_open_before`; the answers' `ask_rerun_finished`, `rr_ended`, `bc_switch_ended` |
  | Each remedy's mid-run form | `rom_stop_rom_midrun_c_after`, `rom_stop_rom_midrun_nested`; `bcheck_bc_behind_midrun_after`; `locate_runs_after_ancestry`, `locate_unread_midrun`, `locate_removed_found`; `rr_ignored_asks_first` (row C's stop in its mid-run form) | `rom_midrun_bprime_before`, `rom_midrun_bprime_after`, `rom_midrun_cprime_before`, `rom_midrun_cprime_after`, `rom_midrun_c_before`, `rom_midrun_other_branch`, `rom_midrun_two_runs`, `bc_behind_midrun_before`, `loc_default_midrun` |
  | D15's read on each row that uses it | `rom_stop_ignored_cli`, `rom_stop_ignored_cli_colon` (the read itself); `rom_stop_rom_stop_cprime_ignored` (C′); `rom_stop_rom_ignored_gone_worktree` (row D's other worktree); `rom_repair_rr_ignored`, `rr_ignored_asks_first`, `rr_ignored_answer_dropped` (row C's repair); `bcheck_bc_ignored_stop` (§6.1's merge) | `rom_ignored_class`, `rom_ignored_cdoubleprime` (C″), `rom_ignored_d`, `rom_ignored_d_worktree`, `rom_ignored_e`, `rom_ignored_read_only`, `bc_ignored_switch` (§6.2's switch), `loc_default_ignored`, `loc_after_fetch_ignored`, `loc_ignored_many` (`locate`) |
  | ROWB-G1's widening | `rom_rom_b_g1_merged_not_widened` | `rom_b_g1_widened`, `rom_bprime_g1_widened`, `rom_b_g1_other_prefix` |

  **P20 is met for every new group, and for seven of its nine families, each holding one new mutant or more; two families — a re-run or a continuation not asked, and a remade first start asked — have none.** Within the seven, the checks in the third column have no mutant of their own. No review named the gap; TF's P20-MUTANT-GAPS files it, for batch 2b (ruling R-BG). A check with no mutant can assert too little and pass in every run (`.claude/rules/specs-git-selftest.md`, *What none of this can see*). The table's second column names 26 mutants (`rr_ignored_asks_first` in two families); the 31 new mutants outside these families hold the batch's other checks: the printed forms' quoting and literal pathspecs (`rom_stop_rom_paste_quoting_bprime_plain`, `rom_stop_rom_paste_quoting_cprime_glob`, `bcheck_bc_paste_quoting_switch_calls`), the rows' own cases (`rom_rom_bprime_first`, `rom_rom_nested_tree`, `rom_rom_c_misrooted_carried`, `rom_rom_d_remote_preferred`, `rom_rom_partial_clone_tree`, `rom_stop_rom_stop_d_other_worktree`, `rom_stop_rom_stop_g_partial_carrier`, `rom_stop_rom_stop_g_no_commit_staged`, `rom_stop_deepen_complete`, `rom_stop_shallow_never`), the repair's (`rom_repair_rr_repair_other_path`, `rom_repair_rr_pull_on_default`, `rom_repair_rr_failed_pull`, `rom_repair_rr_default_diverged`, `rom_repair_rr_moved_line`), `branch-check`'s (`bcheck_bc_behind_not_builds_sibling`, `bcheck_bc_behind_no_fork_point`, `bcheck_bc_behind_stack_off_chain`, `bcheck_bc_behind_stack_off_chain_legacy`, `bcheck_bc_switch_refused_copies`, `bcheck_bc_switch_refused_copies_bytes`, `bcheck_bc_switch_unread`, `bcheck_bc_state`, `bcheck_bc_state_remedy`, `bcheck_deepen_complete`), `locate`'s (`locate_loc_carrier_other_key`, `locate_loc_default`) and the skill's (`skill_k_gate_sections`).

## 5. Bytes read for the gates

RO-SIZE, as TF holds it after the final fix wave re-measured it (`3f1d2e97b`), each figure checked here. Command: `wc -c` of each file at HEAD, and `git show <ref>:<path> | wc -c` at `2c2de5b4f` (the census's base) and `43d95e635`.

| File | `2c2de5b4f` | `43d95e635` | **HEAD** |
|---|---|---|---|
| the loader, `skills/reference/SKILL.md` | 6,922 | 6,922 | **8,517** |
| `skills/reference/entry-files.md` | 4,179 | 4,179 | **5,490** |
| the skill, `skills/specs-git/SKILL.md` | 11,383 | 11,383 | **29,462** |
| `skills/specs-git/gates.md` | — | — | **13,836** |
| `skills/specs-git/stops.md` | — | — | **27,008** |
| `skills/specs-git/stops-missing.md` | — | — | **27,882** |
| `reference-parts/phase-handoff/branch-check.md` | 39,194 | 39,194 | **54,759** |
| `reference-parts/phase-handoff/require-on-main.md` | 191,863 | 193,138 | **234,980** |
| `reference-parts/phase-handoff/handoff-to-main.md` | 119,370 | 119,325 | **119,385** |
| PH, whole | 343,157 | 344,759 | **401,235** |
| SRG, whole | 305,204 | 305,204 | **320,558** |
| `read-only-repos.md` | 23,138 | 23,138 | **23,138** |

**What a run reads for its gates** — the census's §4 *before*, re-derived here from the `2c2de5b4f` column by its own recipe (the loader for each request, `entry-files.md` once, each entry file once, SRG and `read-only-repos` whole); the *after* as TF holds it, re-derived from the HEAD column (the loader for each request, the skill once, `entry-files.md` once, `gates.md` once where a `require-on-main` ran, and the calls' JSON):

| Run | Requests | Before | After, at most |
|---|---|---|---|
| `/specify` on an Epic address, idea route, no ARD | 3 | **584,344** = 3 × 6,922 + 4,179 + 39,194 + 191,863 + 305,204 + 23,138 | **74,931** = 3 × 8,517 + 29,462 + 5,490 + 13,836 + 142 + 225 + 225 |
| `/create-prd` from an idea | 2 | **577,422** = 2 × 6,922 + 4,179 + 39,194 + 191,863 + 305,204 + 23,138 | **66,189** = 2 × 8,517 + 29,462 + 5,490 + 13,836 + 142 + 225 |
| `/vuln` | 1 | **355,499** = 6,922 + 4,179 + 39,194 + 305,204 | **43,611** = 8,517 + 29,462 + 5,490 + 142 |

- **The JSON** — `branch-check` 142 bytes, `require-on-main` row A 225, row F 227 — is Task 15's `wc -c` of each call's stdout on a scratch world at `b132ddbcb` (its report, *Step 1*), **not re-measured here**; the fix wave kept it (`W/final-fix-report.md`, *The census recipe*). The *before* is the census's base, `2c2de5b4f`: at the merge base, `require-on-main.md` was 1,275 bytes longer (193,138), making `/specify`'s and `/create-prd`'s *before* 585,619 and 578,697.
- **"At most"**, since `entry-files.md` is counted on every run, as the census's *before* counts it.
- **Every file on the gate path is under one Read's 40,000 bytes** (the skill 29,462, `gates.md` 13,836, the loader 8,517), and so are `stops.md` and `stops-missing.md`, which the loader serves a citation from; SRG and `read-only-repos` are read by no gate.
- **The verdict: RO-SIZE narrowed, not closed.** A lookup of a citation the skill does not serve still reads a file over one Read: `require-on-main.md` (234,980), read by 14 of the 21 `require-on-main` request sections and 12 of the 29 `branch-check` ones; `branch-check.md` (54,759), by 5 and 8; `handoff-to-main.md` (119,385), batch 2b's; and PH whole (401,235), loaded by a command's own sentence at 3 `require-on-main` citations and 8 `branch-check` ones. **The census's own check of those counts passes on this tree**: §9.6's recipe, extracted from the census and run from the top level, prints `check-citations exit 0; sections/citations: {'require-on-main': (21, 335), 'branch-check': (29, 389), 'handoff-to-main': (25, 149)}`, `listed 390, counted 390; marked rom 335, bc 389` and **`t13 list check: PASS`**. LB18 closes with RO-SIZE's residue, its row-A pass now 43,611 to 74,931 bytes; PR10's remainder is closed for the gates.

## 6. The claim sweep

Task 14 swept its subjects over refinement 4's scope and `docs/superpowers/to-test-on-real-project.md` with its counter (`<scratch>/t14/count14.py`: whitespace collapsed across each file and the string, each hit mapped back to its line), counting all files and source files, the latter leaving out what `scripts/reference-parts.py` generates. Command, re-run here: that counter over the archive of each commit and over this tree, for Task 14's 22 strings and its fix round's 6. Result, all/source (`S/count-before.txt`, `count-33fc.txt`, `count-1c91.txt`, `count-head.txt`):

| String | Before (`4dfa418ea`) | Task 14 (`f3ad3f1dd`) | Its fix round (`b132ddbcb`) | HEAD |
|---|---|---|---|---|
| `typed mid-run` | 83/79 | 91/87 | 91/87 | 93/89 |
| `run typed mid-run` | 64/60 | 68/65 | 68/65 | 69/66 |
| `own handoff` | 50/47 | 44/41 | 44/41 | 44/41 |
| `whose HEAD moved`, `HEAD moved` | 5/5 | 7/7 | 7/7 | 7/7 |
| `still open on` | 39/36 | 51/48 | 53/50 | 61/58 |
| `typing <command> again` | 17/14 | 17/14 | 17/14 | 17/14 |
| `midrun` | 144/142 | 142/141 | 142/141 | 144/143 |
| `read their own file` | 1/1 | 1/1 | 1/1 | 1/1 |
| `reads its own file` | 2/2 | 2/2 | 2/2 | 2/2 |
| `own generated file` | 2/2 | 3/3 | 3/3 | 3/3 |
| `entry-point file` | 11/11 | 13/13 | 13/13 | 16/16 |
| `unwarned` | 4/3 | 4/3 | 4/3 | 4/3 |
| `would be overwritten` | 4/3 | 4/3 | 4/3 | 4/3 |
| `until Part 3` | 1/1 | 0 | 0 | 0 |
| `owns a branch` | 2/1 | 0 | 0 | 0 |
| `this run itself created or reused` | 2/1 | 2/1 | 2/1 | 2/1 |
| `batch 2b` | 0 | 0 | 0 | 1/1 |
| `while that run stays open` | 16/16 | 15/15 | 13/13 | 15/15 |
| `typed while another command` | 4/4 | 3/3 | 1/1 | 1/1 |
| `otherwise commits them there` | 4/4 | 3/3 | 1/1 | 1/1 |
| `does not push them while` | 3/3 | 2/2 | 0 | 1/1 |
| `while that run stands` | 6/6 | 6/6 | 6/6 | 6/6 |
| `not pushed while` | 14/14 | 14/14 | 14/14 | 15/15 |

`read their own generated file`, `one routing exception`, `three modules` and `Only row B′ says so` count 0 at all four. **The *Before* and *Task 14* columns are Task 14's report's figures, each re-derived** (its *Step 1 and Step 3* table, where every after-count equals its intended value); the fix round's six strings are its report's *Fix round 1* table, whose *before* is `f3ad3f1dd`'s column, its *after* `b132ddbcb`'s. **Every count that moved after `b132ddbcb` moved by the release's four new CHANGELOG sections** (`--detail` over each, CHANGELOG lines: `typed mid-run` at `workflows-core`'s 20 and 45, `run typed mid-run` at its 20; `midrun` at its 23 and 30; `entry-point file` at its 13, 13 and 26; `batch 2b` at its 49; `still open on` at `dev-workflows`' 10 and 15, `product-workflows`' 10, `security-workflows`' 10 and `workflows-core`'s 12, 12 and 21; `while that run stays open` at `dev-workflows`' 15 and `workflows-core`'s 44, `does not push them while` at `dev-workflows`' 15, `not pushed while` at `workflows-core`'s 44) — **save one**: `still open on` also gained the module's docstring line 558, from the final fix wave, which states the repair's mid-run form. Each CHANGELOG hit was read: it quotes a line the release prints (`workflows-core`'s 12), says what the release does (its 20, 21, 23), names what it changed from (`dev-workflows`' 15, `/implement`'s old direct-run line), or names `docs-workflows` 1.56.0's text that still says the old (`workflows-core`'s 44, a *Known limits* line, which section 9's d1 answers). None says a pipeline command commits under an open run as what 1.115.0 does.

## 7. The `to-fix.md` entries

Command: a reader of TF's entries (`- **NAME — …` bullets, by section) at each commit, run over every non-merge commit of `origin/main..HEAD` that touches TF (`git rev-list --no-merges origin/main..HEAD -- docs/superpowers/to-fix.md`), comparing each entry's text before and after, and over `43d95e635` against this tree. Result:

| Entry | What the batch did | By (new ids) |
|---|---|---|
| ROWB-G1 | **closed** — row B owns a re-run's own branch; the entry removed | `8bb234e91` |
| MIDRUN-HANDOFF | **narrowed** — the start-side case and the shared-key case closed at the start; every gate stop names nothing to run under an open run; the reverse order and caller-worded stops and landings left open, by class (ruling R-W); the release named | `ae0e7543f`, `fd267420f`, `6d66b20d2`, `33a856512`, `121e54de8`, `abf7ca610` |
| D15 | **narrowed** — the `ignored` read; every `require-on-main` stop naming a switch, a merge or a pull opens with the ignored copy's commit; `branch-check`'s stop, row C's repair and `/update-spec`'s pending-change test closed; its read-only-mount case moved to *Accepted* (*D15 on a read-only specs mount*) | `fd267420f`, `6d66b20d2`, `33a856512`, `121e54de8`, `7d6da2d40`, `807dbfe48` |
| PASTE-QUOTING | **narrowed** — the 47 double-quoted `<path>` forms of PH §3.2, §3.3, §4.4 and §5 rewritten to B78's form, with `:(literal)` inside the quotes of every pathspec (ruling R-V); the 2 of §2.3 and §4.1 left to batch 2b | `11f45e212`, `637f251ef`, `121e54de8` |
| RESOLVE-BEFORE-FETCH | **narrowed** — a not-found stop calls `locate` first (22 stops in 20 command files); its residue and the two `docs-workflows` requests (section 9, e1 and e2) named | `36f9e607f`, `2be2f3306`, `f3ad3f1dd`, `b132ddbcb` |
| RO-SIZE, with PR10's remainder | **narrowed** (section 5); PR10's remainder closed for the gates | `094d43881`, `3c5443588`, `3f1d2e97b` |
| LB18 | **narrowed**, closing with RO-SIZE | `094d43881`, `3c5443588`, `3f1d2e97b` |
| BRANCHCHECK-SUFFIX | **left open**; its fix line rewritten to say batch 2a scripted `branch-check` without it | `abf7ca610` |
| RERUN-CONTINUATION | **filed** (ruling R-R, amended by R-S) | `05bad580d`, `386174a2c` |
| CREATE-BEFORE-FETCH | **filed**, M2's option C | `36f9e607f` |
| TU-LINK | **filed** (ruling R-AW), widened to the three survivors | `094d43881`, `3c5443588`, `abf7ca610` |
| GATE-STARTED-NONE, SWITCH-ASKS-BEFORE-D15, WORKTREE-HELD-SWITCH, START-PARTIAL-WRITE, INGEST-PACKAGE | **filed** by the final fix wave (ruling R-AY) | `3f1d2e97b` |
| BC-DEEPEN-POINTER, STOP-FILES-LOADER-WORDS, UNRELATED-HISTORIES-MERGE, and two lines under START-PARTIAL-WRITE | **filed** by this task (ruling R-BD): the re-review's N1, N3 and O2, and its N2 and O1; the same commit translated TF's three ids from before ruling R-O to the rewritten ones — in the opening of RERUN-CONTINUATION's section (now `0317968cf`), the final review section's range (now ending `abf7ca610`) and INGEST-PACKAGE's fix round 4 (now `1d1352be9`), so INGEST-PACKAGE's text changed there too | `f6c91ccaf` |
| P20-MUTANT-GAPS | **filed** by this record's fix round (ruling R-BG): P20's two families with no mutant, and the checks of the other seven with none of their own (V13) | the fix round's commit, after `3181a5617` |

The reader finds 71 entries on `main` and 83 in this tree — 13 added, ROWB-G1 removed; 82 at `3181a5617`, before P20-MUTANT-GAPS — and no DOC-D-G1 entry changed. `docs-workflows`' entries that the merge of `origin/main` closed or added are the 2026-12-18 record's, not this batch's.

**The working tree's five lines.** Beside this record, the record's commit edits two files under `docs/superpowers/`. In TF, RO-SIZE's two sentences that pointed at this record before it was written — one said it was "not yet written" — now name it (a claim with an expiry date), and the final review's section names the ledger file its ledger lines count in. In the census, its two commit ids from before ruling R-O, at its §9's opening and §9.6, now name the rewritten commits (`d3c543a80`, `b132ddbcb`). `git grep` of the 46 rewritten ids over the tree then finds none outside the ledger and rulings files, whose copies keep them as written. This record's fix round then added P20-MUTANT-GAPS to TF, with one sentence naming it in its section's opening, and changed one line of `.claude/rules/specs-git-selftest.md` (V10).

## 8. B78's rules (Task 1, Step 2)

Command: the census's §2 recipe — 18 `grep -F` checks over PH, the skill and TF — re-run on this tree; then `grep -c '"<check>:'` of the selftest for each check that implements a rule. Result: **16 of 18 still match**; the two that do not, 2a and 3, are rules the batch reworded as its rulings required, each found in its new words:

| # | B78's rule | Here | Its check, by task |
|---|---|---|---|
| 1 | §2.2's *An untracked copy that holds the default branch's bytes*: its `hash-object --no-filters` test and its single-quoted `rm` (1a, 1b, 1c) | PH:101 | `rom_a_untracked_line_default_bytes` (Task 5), `rom_stop_cprime_default_copy` (Task 6), `rr_refused_default_copy` (Task 8), `bc_switch_refused_default_copy` (Task 9) |
| 2 | Row A's line in its two forms (2a, 2b) | PH:317 — 2a's double-quoted `rm -- "<SPECS_PATH>/<path>"` is now B78's `rm -- "<SPECS_PATH>"/'<path>'` (ruling R-J, `8bb234e91`) and its pathspecs `':(literal)<path>'` (ruling R-V, `637f251ef`); 2b matches | `rom_a_untracked_line_default_bytes`, `rom_a_untracked_line_filtered` (Task 5) |
| 3 | §4.4 C′'s naming of an untracked copy holding `<default-ref>`'s bytes | PH:769, reworded by Task 6 (`11f45e212`): "An untracked file among them that §2.2's *…* finds holding `<default-ref>`'s bytes, `<default-ref>` the target, is named first in that paragraph's words" | `rom_stop_cprime_default_copy` (Task 6) |
| 4 | §4.4 C's stop naming those copies ahead of its commands where git refused the repair | PH:775 | `rr_refused_default_copy` (Task 8) |
| 5 | §6.2's refusal stop's clause | PH:870 | `bc_switch_refused_default_copy` (Task 9) |
| 6 | §6.2's *Stop* option, "opening one where it has none" | PH:858 | `bc_reuse_ask` (Task 9) |
| 7 | §4.1's *Untracked default copy* clause | PH:602 | batch 2b's (a `handoff-to-main` outcome line); no 2a task prints it |
| 8 | The skill's outcome for every exit but 0, 2 and the harness's timeout (8a to 8d) | the skill, lines 124 and 128 to 130 | `k_b78_exit_rules` (Tasks 3 and 12) |
| 9 | TF's PASTE-QUOTING entry | TF:267, narrowed (section 7) | the census's recipe B over PH: **49 forms at `43d95e635`** (§2.3 1, §3.2 7, §3.3 10, §4.1 1, §4.4 29, §5 1) **and 2 at HEAD** (§2.3 1, §4.1 1) |

Each check named is in the selftest's source (`grep -c '"<check>:'` prints 1, and 2 for `rr_refused_default_copy` and `k_b78_exit_rules`), and every group holding one passes in the chain (section 11).

## 9. The open requests

Thirteen requests to the DOC-D-G1 session, which owns `plugins/docs-workflows/**`: Task 16's report, *Open requests* — its own (a) and (b), written under ruling R-E, and Tasks 1, 3, 4, 10 and 14's, which it gathered. Nothing under `plugins/docs-workflows/` was edited. **Each anchor and each before-text was counted again on this tree.** The `workflows-core` anchors by `git grep -F -c -e '<anchor>' HEAD -- . ':!docs/superpowers/verification/'` — the tracked tree, save this record and its two companions, which quote each anchor and so add one to every count by the same command without the exclusion; the `docs-workflows` anchors and before-texts by `str.count` over the one file each names. Result:
- **Unique, so DOC-D-G1 can rely on each in the file named:** every anchor in `specs_git_lines.py` — a1's two, a2's two, a3's, b1's, b2's, b3's and its seven `<the move>` templates — 1 in the tree, in that file; SRG's four anchors (a1's, b1's, b2's and b3's paragraph) 1 in the tree, in SRG; and every `docs-workflows` anchor and before-text of (c) to (e), 1 in its file — the *Ending early* anchors counted as their bold `**Ending early.**`, the words alone recurring in `document.md`.
- **Not unique in the tree, unique in their source file:** the fence lines of a2 and b2 count 2 — SRG (lines 605 and 703) and the plan file, `docs/superpowers/plans/2026-12-11-git-g1-part3-batch2-scripted-handoff-and-gates.md` (lines 84 and 85), as Task 16's report says; and b3's PH anchor, `` `<the move>` in it being `the switch to <branch>`, and waits ``, counts 2 — PH (line 866) and its generated copy, `reference-parts/phase-handoff/branch-check.md` (line 108), which `scripts/reference-parts.py generate` writes and nobody edits. Each is 1 in the source file named first. None of (a) and (b) asks for an edit, so these anchors only point at the text DOC-D-G1 is asked to accept.

**(a) The start's question** reaches the eight `docs-workflows` commands that write into `$SPECS_PATH` at runtime, through `workflows-core`'s skill, with no edit to a `docs-workflows` file: for DOC-D-G1's word, not an edit. Before: none on `main` (`git show 43d95e635:plugins/workflows-core/scripts/specs_git_lines.py | grep -c '"ask\.'` prints 0).

- **a1.** `plugins/workflows-core/scripts/specs_git_lines.py`, anchor `"ask.open-run": "`: `"ask.open-run": "Another run of this session is still open on <branch>: <runs>. <this command> starts nothing beside a run still in progress, so say whether it is.",` — `<runs>` rendered by `"ask.run": "<command>, started <started>[ with <keys>]",` for each open run, `<keys>` its key set joined by ` and `, the bracketed part dropped where it holds none, the runs joined by `; `. Worded first in SRG §3.5, anchor `**A pipeline command asks first.** Every command but the five logging commands`.
- **a2.** The same file, anchors `"ask.choice.finished": "` and `"ask.choice.stop": "`: `"ask.choice.finished": "Finished or abandoned — end its protection and go on",` and `"ask.choice.stop": "Still in progress — stop <this command> here",`, in that order, presented verbatim, neither `(Recommended)`; in SRG §3.5: `choices: ["Finished or abandoned — end its protection and go on", "Still in progress — stop <this command> here"]`.
- **a3.** The same file, anchor `"ask.stopped": "`: `Run stopped: <runs> is still in progress on <branch>, so <this command> did not start. Finish that run, then type <this command> again; if you stopped it and will not go back to it, type <this command> again and answer "Finished or abandoned".`

**(b) The moving question** reaches `/docs-workflows:document` and `/docs-workflows:release-notes` at runtime — their re-run at the BRD-container stop asks before each move, and `/release-notes`' `branch-check` before §6.2's switch: for DOC-D-G1's word, not an edit.

- **b1.** `specs_git_lines.py`, anchor `"ask.open-run.moving": "`: `Another run of this session is still open on <branch>: <runs>. <this command> moves nothing under a run still in progress, so say whether it is.` Worded first in SRG §3.5's *A re-run asks before it moves*, anchor `**A re-run asks before it moves.** A `start --rerun` call makes no move`.
- **b2.** Anchor `"ask.choice.wait": "`: `"ask.choice.wait": "Still in progress — move nothing and wait",`, after a2's first option; in SRG §3.5, under the anchor `and the array is presented verbatim, neither option carrying `(Recommended)`, as at the start:` — `choices: ["Finished or abandoned — end its protection and go on", "Still in progress — move nothing and wait"]`.
- **b3.** Anchor `"ask.wait": "`: `Nothing moved: <runs> is still in progress on <branch>, so <the move> waits. Say when to go on, and the run makes it again.`, after which the turn ends and the same call is made on the user's next message (SRG §3.5's paragraph anchored `` `<the move>` the move's name above, then ends its turn ``). Each `<the move>` a `docs-workflows` command can meet, each anchor 1 in the tree outside the verification files: `"ask.rerun.switch-back": "the re-run's switch back of <target>",`, `"ask.rerun.catch-up": "the re-run's catch-up of <target>",`, `"ask.rerun.merged-leave": "the re-run's merged-branch leave of <target>",`, `"ask.rerun.replay": "the re-run's replay of <target>",`, `"ask.rerun.b2": "the re-run's B2 leave of <target>",`, `"ask.rerun.b4": "the re-run's B4 leave of <target>",` (both commands), and `"bc.switch.move": "the switch to <branch>",` (`/release-notes` alone; PH's anchor `` `<the move>` in it being `the switch to <branch>`, and waits ``, 1 in PH and 2 in the tree with its generated copy, as above).

**(c) *Ending early*** (Task 3's):

- **c1.** `plugins/docs-workflows/commands/document.md`, anchor the `**Ending early.**` paragraph (*Mode detection*). Before: ``— and every run-ending answer — each *Cancel* that stops the run (Mode A Phase 1's opening rule,``. After: ``— and every run-ending answer — the start's *Still in progress* (`workflows-core:specs-repo-git` §3.5), each *Cancel* that stops the run (Mode A Phase 1's opening rule,``.
- **c2.** `plugins/docs-workflows/commands/release-notes.md`, anchor its `**Ending early.**` paragraph, two places. (a) Before: ``— and every run-ending answer — the *Cancel* of Phase 1's diff-grounding``; after: ``— and every run-ending answer — the start's *Still in progress* (`workflows-core:specs-repo-git` §3.5), the *Cancel* of Phase 1's diff-grounding``. (b) Before: ``A stop before the specs-repo preflight — on a run flag, the address or an unset `$SPECS_PATH` — skips only the preflight``; after: ``A stop before the specs-repo preflight — on a run flag, the address, an unset `$SPECS_PATH` or the start's *Still in progress* — skips only the preflight``.

**(d) The docs page** (Task 14's):

- **d1.** `plugins/docs-workflows/docs/reference/session-cost.md`, anchor the paragraph opening "None of this touches git", its sentence opening "And where you typed the command while another run in this session". Before:

  ```text
  And where you typed the command while another run in this session — another command's, or the same command's with another key — was still open on the branch your checkout stands on, an entry committed on that branch is not pushed while that run stays open: that branch's next push carries it. If you stopped that run and never ended it, `/clear`, typing its command again with its key — the line saying that run is still open names it, where it took one — or moving your checkout off that branch ends it.
  ```

  After, word for word as `dev-workflows`' and `product-workflows`' copies of the page hold it:

  ```text
  A command typed while another run in this session is still open on the branch your checkout stands on first asks whether that run is finished or abandoned, and starts nothing beside one still in progress — save `/feedback`, `/prompt`, `/prompt-brainstorm`, `/prompt-grill-me` and `/diagnose-session`, which never ask that: where you typed one of those five while another run in this session — another command's, or the same command's with another key — was still open on that branch, an entry committed on that branch is not pushed while that run stays open: that branch's next push carries it. If you stopped that run and never ended it, `/clear`, typing its command again with its key — the line saying that run is still open names it, where it took one; a command that asks first then asks, and answering *Finished or abandoned* ends it — or moving your checkout off that branch ends it.
  ```

**(e) The census's sites in `docs-workflows` files** — RESOLVE-BEFORE-FETCH's two requests and Task 4's two "prompt-free" sentences:

- **e1 (the census's R1).** `plugins/docs-workflows/commands/document.md`, anchor *Mode detection*'s Keyed-mode bullet, the sentence opening "**`status: absent` is a stop, not a folder to create**". Before:

  ```text
  **`status: absent` is a stop, not a folder to create** — it surfaces the `key dir not found` rule in `Skill(skill: "workflows-core:reference", args: "escalation-rules stops")` (`choices: ["Re-enter key (you'll be prompted)", "Cancel"]`; *Cancel* ends the run) and names what creates a folder this command reads — **all three creators, not one**:
  ```

  After:

  ```text
  **`status: absent` is a stop, not a folder to create** — on a key address it first calls `locate` — `Skill(skill: "workflows-core:specs-git", args: "locate")`, with `--key <KEY>`, the key `read-key` read, and no `--started`, since this stop comes before the run's start — and prints every line of its `print` (`workflows-core:addressing` §3, *A not-found stop looks on the refs first*). Where it found the folder, or could not tell — its `where` is not `none`, or its `unread` is not empty — the run stops there, that line's action standing in place of the creators named below, and asks for no key: re-entering a key cannot help where a folder for it may exist, and a mistyped key is put right by re-running with the right one. Where it found none, or on an `@<path>` address, it surfaces the `key dir not found` rule in `Skill(skill: "workflows-core:reference", args: "escalation-rules stops")` (`choices: ["Re-enter key (you'll be prompted)", "Cancel"]`; *Cancel* ends the run) and names what creates a folder this command reads — **all three creators, not one**:
  ```

- **e2 (the census's R2).** `plugins/docs-workflows/commands/release-notes.md`, anchor Phase 0 step 1, the sentence opening "**`absent` is a stop, not a folder to create** — this command creates no folder in the specs tree." Before:

  ```text
  **`absent` is a stop, not a folder to create** — this command creates no folder in the specs tree. Surface the `key dir not found` rule in `Skill(skill: "workflows-core:reference", args: "escalation-rules stops")` (`choices: ["Re-enter key (you'll be prompted)", "Cancel"]`; *Cancel* ends the run) and name what does create one:
  ```

  After:

  ```text
  **`absent` is a stop, not a folder to create** — this command creates no folder in the specs tree. On a key address, first call `locate` — `Skill(skill: "workflows-core:specs-git", args: "locate")`, with `--key <KEY>`, the key `read-key` read, and no `--started`, since this stop comes before the run's start — and print every line of its `print` (`workflows-core:addressing` §3, *A not-found stop looks on the refs first*). Where it found the folder, or could not tell — its `where` is not `none`, or its `unread` is not empty — stop there, that line's action standing in place of the creators named below, and ask for no key: re-entering a key cannot help where a folder for it may exist, and a mistyped key is put right by re-running with the right one. Where it found none, or on an `@<path>` address, surface the `key dir not found` rule in `Skill(skill: "workflows-core:reference", args: "escalation-rules stops")` (`choices: ["Re-enter key (you'll be prompted)", "Cancel"]`; *Cancel* ends the run) and name what does create one:
  ```

- **e3 and e4.** `plugins/docs-workflows/commands/document.md` (e3) and `release-notes.md` (e4), each anchored at its BRD-container stop's **Re-entering fixes the run key set afresh, for the slice** paragraph. Before, both: ``The preflight is prompt-free and idempotent, and the container's key set is the wrong``. After, both, in the form Task 16 re-derived and the controller took (ledger line 389), since a re-run that finds no record of its own asks the start's question too (SRG §3.5): ``The preflight is idempotent, and asks nothing save `workflows-core:specs-repo-git` §3.5's question about another run of this session open on HEAD's branch — before each move of the checkout (*A re-run asks before it moves*), or, where it finds no record of its own, at its start (*A pipeline command asks first*) — and the container's key set is the wrong``.

**The merge conditions**, for the main controller at landing (Task 16's report): (1) the runtime switch of `/document`'s and `/release-notes`' `branch-check` to the script, which DOC-D-G1's word of 2026-12-11 allows once the batch passes its review — the final review and its fix wave are done; (2) DOC-D-G1's word on (a); (3) its word on (b). Also standing: the `skill` group's read-only checks of `docs-workflows` text, `k_docs_write_unattended` and `k_rerun_phase0`, must pass on whatever `docs-workflows` text `main` holds then; and whichever of this batch and DOC-D-G1's batch 3 lands second merges `main` and keeps the other's text in PH §4.0 and `handoff-to-main.md`. (c) to (e) land with DOC-D-G1's own release.

## 10. The reviews, and what became of each finding

Statements. Each verdict and finding is its review file's in `W`, or, for Tasks 1 to 3 and 15, which have no review file, and for every scoped re-review but Task 4's first (`task-4-rereview-1.md`), the ledger's line; each fix commit is on the branch (V3). None was re-derived here beyond what sections 3 to 9 measure.

| Task | Review | Findings | What became of them |
|---|---|---|---|
| 1 | sonnet; clean (ledger 63–65) | 2 Minor | deferred to Tasks 5–6 and 10, which re-ran recipe B and checked the 24 stops (ledger 245); 4 of the implementer's 7 concerns became rulings R-I to R-L |
| 2 | sonnet; *Needs fixes* (ledger 69) | 1 Important (a load the docstrings claimed), 2 Minor | fixed in `71b4fc15d`; 1 cosmetic Minor deferred (ledger 72) |
| 3 | opus; *Approved* (ledger 78) | 3 Minor | `end_protection` before the first save → the final review's I2, fixed in `b1306fc53`, residue START-PARTIAL-WRITE; the skill's two bullets → Task 12; the SRG list → Task 14 (`f3ad3f1dd`) |
| 4 | opus; *Needs fixes* (`task-4-review.md`) | 2 Important (the replay moved untested; a false freshness sentence), 5 Minor | fixed in `386174a2c` under rulings R-S and R-T, with Minors 1 and 5; re-review `task-4-rereview-1.md` clean; 4 Minors deferred (ledger 103, 112–114), the same-second tie (103, 112) set aside by ruling R-BA (7) |
| 5 | opus; *Needs fixes* (`task-5-review.md`) | 4 Important (the remote carrier, `--specs`' help, PH §3.6's exit codes, SRG's C′/C), 8 Minor | fixed in `5c68c72d8` (ruling R-U), Minor 7 by detection; re-review clean (ledger 142); Minors deferred (ledger 132–138), of which 136 became GATE-STARTED-NONE and 135 was set aside by R-BA (4) |
| 6 | opus; *Needs fixes* (`task-6-review.md`) | the security finding (ruling R-V, `637f251ef`), then 3 Important (row G's read, C′'s stash, G's commit), 8 Minor | fixed in `c734656f7` with Minors 2 and 3; re-review clean (ledger 167); 6 Minors deferred (ledger 158–163), 158 fixed by the final wave's M3 |
| 7 | opus; *Needs fixes* (`task-7-review.md`) | 3 Important (`check-ignore`'s magic, PH:333, R-W's residue), 7 Minor | fixed in `6d66b20d2` with Minors 1–5; re-review clean (ledger 188); 187 became WORKTREE-HELD-SWITCH; 182–183 deferred |
| 8 | opus; *Needs fixes* (`task-8-review.md`) | 4 Important (a no-op switch, the uncapped switch, SRG:614, the failed pull's `Fix:`), 9 Minor | round 1 `878fb7595` (rulings R-Y, R-Z, R-AA); its re-review found 2 Important (N1, N2) and 3 Minor; round 2 `31ee7eb3e` (R-AA amended, R-AB); re-review clean (ledger 213); 202–203 deferred |
| 9 | opus; *Needs fixes* (`task-9-review.md`) | 1 Important (§6.1 silent with no fork point), two R-V test gaps, Minors | round 1 `7d6da2d40`; the flake R-AC `d20d8ea23`; re-review clean (ledger 231); 226 folded into Task 12 (R-AL); 232 found already true by Task 14; 234 fixed by the final wave's M3, its residue UNRELATED-HISTORIES-MERGE; 227 and 233 deferred |
| 10 | opus; *Needs fixes* (`task-10-review.md`) | 3 Important (an ahead default, the kind gate, exit 2 after the fetch), 10 Minor | round 1 `2be2f3306`, `6264fc570`, `900b73048` (rulings R-AE, R-AG, R-AH, R-AI); re-review clean (ledger 256); one item parked by a ruling inside ledger line 257 (`s_group_unknown`'s registry half: a dropped group still fails `mutants.py --check`); 258 fixed by the final wave's I3; 260–262 fixed by Task 14 (`f3ad3f1dd`, `b132ddbcb`); 249 became WORKTREE-HELD-SWITCH; 259 deferred |
| 11 | opus; *Needs fixes* (`task-11-review.md`) | 2 Important (the wording rule missing, the orphan scan), 7 Minor | fixed in `cfb3a5d2f` (rulings R-AJ, R-AK), with the workspace report untracked; re-review clean (ledger 279); 280 widened into the final review's I1, fixed in `b1306fc53`; 281 deferred |
| 12 | opus; *Needs fixes* (`task-12-review.md`) | 3 Important (`--started` before a start, `ENTRY_OPENING`, the python3 reason), 8 Minor | fixed in `d3c543a80` (rulings R-AM, R-AN, R-AO) with Minors 1–7; re-review clean (ledger 302); 298 deferred |
| 13 | opus; *Needs fixes* (`task-13-review.md`) | 2 Important (`/update-spec`'s switch, the scratch classifier), 9 Minor | four rounds: `b81d48f64`, `a34910edb` (R-AP); `31db9d737`, `a01bc97dc` (NB1–NB4, R-AQ); `4b13a26ad` (R-AQ's third check, NB5–NB8); and, by a fresh implementer (R-AR), `59b84a868`, `e18ba2462`, `1d1352be9` (NB5's last part, Minors a–h); each round re-reviewed, the fourth clean (ledger 337); 338 swept by Task 14; 339, and the first half of 334, which states the same case, became INGEST-PACKAGE; 334's second half and 340 deferred, pre-existing |
| Merge | — | — | `3d00a36a5`, `4dfa418ea` (ruling R-AS); the full selftest PASS, 2,701 checks, on the merged tree (ledger 347) |
| 14 | opus; *Needs fixes* (`task-14-review.md`) | 3 Important (`/implement`'s printed line, the handoff rules' path claim, §6.1's by-hand reason), 5 Minor | fixed in `b132ddbcb` with Minors 5–8; re-review clean (ledger 361); 357 deferred |
| 15 | sonnet; *Needs fixes* (ledger 374) | 1 Important (stop forms cited as ordinary reads), 3 Minor | fixed in `3c5443588`; re-review clean (ledger 380), its nit folded into Task 16's round |
| 16 | opus; *Spec ✅*, *Needs fixes* (`task-16-review.md`) | 1 Important (the coupling bullet's `/brd-package` C″ case), 6 Minor | fixed in `abf7ca610` with M1–M5 and TU-LINK's third survivor; re-review clean (ledger 397); M6 deferred (ledger 400) |
| Final | opus, over `43d95e635..abf7ca610` (`final-review.md`): *Ready to merge — with fixes* | 0 Critical; 3 Important (I1 the stop files' row forms, I2 the start's exit 2 after a write, I3 two parked must-triage lines unfiled), 5 Minor, 14 declined to judge | the wave (ruling R-AY), `b1306fc53` and `3f1d2e97b` (`final-fix-report.md`): I1, I2, I3's line 258, M1, M3 and M4's repair half fixed; M2, M4's switch half, ledger 249/187 and 339 filed; M5 the controller's trailer rewrite (R-O, R-BC); the 14 set aside by ruling R-BA |
| Final re-review | opus, over `abf7ca610..3f1d2e97b` (`final-rereview.md`) | every finding addressed; no new Critical or Important; New Breakage N1–N3, Out-of-Scope O1–O2, all Minor | parked, with no second fix wave, and filed by this task in `f6c91ccaf` (ruling R-BD; section 7) |

**Deferred, with no to-fix entry, by ledger line**: 72, 113, 114, 132, 134 (save its `merge-tree` half, set aside by R-BA (8)), 137, 138, 159–163, 182, 183, 202, 203, 227, 233, 259, 281, 298, 334 (its second half), 340, 357 and 400 — each a cosmetic line, a coverage gap, a latent shape or a pre-existing case its review judged not to block, written in the ledger file beside this record. Every other finding listed is fixed in the commit named, set aside by a ruling, or filed in TF.

## 11. The full CI list

- **V14. Every `run:` step of `.github/workflows/validate-catalog.yml`, in order — all 42, as one `&&` chain under `set -o pipefail`, the docs self-test included.**
  - **The chain.** `<scratch>/gates-full.sh`, generated by `W/carry/mkchain.py` from the workflow on 2026-12-15; regenerated here from this tree's workflow (`python3 W/carry/mkchain.py .github/workflows/validate-catalog.yml S/gates-full-regen.sh`, which prints `42 run steps; 42 in chain`) it is byte-identical (`diff` prints nothing). The workflow is `main`'s: `git diff 43d95e635 HEAD -- .github/` prints nothing.
  - **The command**, from the worktree's top level, in the background, `TMPDIR` under `<scratch>`: `bash <scratch>/gates-full.sh > <scratch>/gates-T17.log 2>&1; echo "CHAIN_EXIT=$? SECONDS=…"`. The chain's exit is its own, read from the shell that ran it.
  - **The tree.** `f6c91ccaf` with this record, its rulings and its ledger written and section 7's five lines made, uncommitted — this record in draft. Its result lines were filled in after the chain, and a few of its sentences reworded once the steps that read these files (1 to 15) had run, so the quick gates ran again on the final files (*After this record was written*). This record's fix round came after the chain, which it did not re-run; the controller runs the full chain again on the committed head.
  - **When**: 11:23:16 to 12:09:18 UTC, **45 minutes 56 seconds** (2,756 s); the load average near 1, nothing else of this record's running beside it. HEAD was the same at the end.
  - **Expected**: every step exits 0.
  - **Result: `CHAIN_EXIT=0`**, every step's `=== step <n>` line printed, 42 of 42, and no `FAIL` line in the log (`grep -c FAIL` counts 0; the log is 2,262 lines). Each step's last line, as printed:

  | # | Step | Its last line |
  |---|---|---|
  | 1 | Self-test the catalog validator | `SELFTEST PASS` |
  | 2 | Validate manifests and catalog | `0 error(s), 0 warning(s) across 1 repo(s).` |
  | 3 | Self-test the requirement-ID gate | `SELFTEST PASS` |
  | 4 | Check requirement-ID grammar | `PASS: no dash-form requirement IDs under .` |
  | 5 | Check the spec-ID census against its baseline | `PASS: the spec-ID census under . equals scripts/spec-id-baseline.txt` |
  | 6 | Self-test the docs gate | `SELFTEST PASS` |
  | 7 | Check docs against the plugin tree | `PASS: docs are consistent with the plugin(s) under plugins/dev-workflows plugins/guideline-reviewers plugins/workflows-core plugins/docs-workflows plugins/product-workflows plugins/security-workflows plugins/prose-style` |
  | 8 | Self-test the reference-parts gate | `SELFTEST PASS` |
  | 9 | Check the split references, the entry-point files and their generated files | `reference-parts check-parts: PASS -- 4 split reference(s), 3 entry file(s), 39 generated file(s) fresh` |
  | 10 | Check the callers of the split references and the entry-point files | `reference-parts check-citations: PASS -- 4 split reference(s)` |
  | 11 | Check every asking command loads the question rules first | `reference-parts check-questions: PASS -- 41 command(s) load the question rules before their first question` |
  | 12 | Check every resolving command runs branch-check | `reference-parts check-branch-check: PASS -- 25 command(s) run branch-check` |
  | 13 | Install the mermaid gate's pinned parser | `added 152 packages in 2s` |
  | 14 | Self-test the mermaid gate | `SELFTEST PASS` |
  | 15 | Check every mermaid diagram parses | `PASS: all 54 mermaid blocks in 1509 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)` |
  | 16 | Self-test the session-cost window splitter | `SELFTEST PASS` |
  | 17 | Self-test the secret scan | `secret-scan selftest: PASS` |
  | 18 | Self-test the run-state file | `run-state selftest: PASS (270 checks)` |
  | 19 | Self-test the design pieces reader | `pieces selftest: PASS (77 checks)` |
  | 20 | Self-test the architecture harvest | `architecture-harvest selftest: PASS` |
  | 21 | Self-test the promotion signals | `promotion-signals selftest: PASS` |
  | 22 | Self-test the proposal record | `selftest: 64/64 passed` |
  | 23 | Self-test the ledger evidence writer | `selftest: 24/24 passed` |
  | 24 | Self-test the slice row writer | `selftest: 30/30 passed` |
  | 25 | Self-test the evidence citation check | `selftest: 30/30 passed` |
  | 26 | Self-test the question registry | `selftest: 28/28 passed` |
  | 27 | Self-test the bundle scanner | `SELFTEST PASS (145 cases, 0 failed)` |
  | 28 | Self-test the security register | `selftest: 121/121 passed` |
  | 29 | Self-test the weakness classes reader | `selftest: 57/57 passed` |
  | 30 | Self-test the key discovery | `selftest: 79/79 passed` |
  | 31 | Self-test the backlog line reader | `selftest: 328 passed` |
  | 32 | Self-test the bounded run | `SELFTEST PASS (23 cases, 0 failed)` |
  | 33 | Self-test the document lineage script | `selftest: 71 passed` |
  | 34 | Self-test the tree snapshot | `PASS` |
  | 35 | Self-test the run folder | `PASS writer-redo` |
  | 36 | Self-test the status line | `statusline selftest: 202 passed, 0 failed` |
  | 37 | Self-test the status line refresh hook | `statusline refresh selftest: 17 passed, 0 failed` |
  | 38 | Self-test the acli drift check | `check-acli-drift selftest: all cases pass` |
  | 39 | Every plugin's copied scripts are the same | no output |
  | 40 | Self-test the session branch | `session-branch selftest: PASS` |
  | 41 | Self-test the specs-repo git primitives | **`specs-git selftest: PASS (2714 checks)`** |
  | 42 | Check the specs-git mutants are not stale | `mutants: 252 checked, 0 stale` |

  - **The other lines**: step 2 also prints the worktree's path and `OK`; step 6 prints 435 `ok` lines before its `SELFTEST PASS`; step 7 prints check 9's two "not applicable" notes (`guideline-reviewers`, `prose-style`); step 9 prints 183 advisory `FLAG` lines before its PASS; step 10 prints `routed entry point(s): phase-handoff require-on-main, phase-handoff branch-check` and, per entry-point file, `21 request section(s), 335 citation(s) checked` (`require-on-main`), `29 …, 389 …` (`branch-check`) and `25 …, 149 …` (`handoff-to-main`); step 11 `41 command(s) present a choice list, 41 load the rules first`; step 12 `25 command(s) resolve a folder, 25 run branch-check, 19 producer(s) pass a prefix`; step 40 one `NOTE` line, a signal inside the wait lock skipped. The chain ran no per-step clock.
  - **Against the earlier figures**: step 10's sections and citations are the census recipe's (section 5); step 12's 25 and 19 are ruling R-K's; step 41's 2,714 is V9's; step 42's 252 is V11's. Against the docs-workflows to-fix release's chain at `60f6985d6`, step 9 holds 39 generated files where it held 36 (the three skill files), step 15 parses its 54 blocks in 1,509 tracked files where it read 1,336 (the new fixture files), and steps 41 and 42 print 2,714 and 252 where they printed 2,265 and 195; every other step's line is the same, save step 13's install time.

## 12. What the batch does not show

- **No live run.** No command ran in a real specs repository through the scripted gates or the start's question. `docs/superpowers/to-test-on-real-project.md`'s section *GIT-G1 Part 3 batch 2a* — nine items, ASK-PREREQ to RERUN-MOVING — has not been run; REPAIR-MOVING and RERUN-MOVING rest on the design's premise (its L6) that a logging command can be typed while an outer run waits on a question, which only a live run shows (Task 14's concern 2). Every proof here is the selftest's, on throwaway repositories.
- **The by-hand path's reads.** Where `specs-git.py` cannot run, or a run's start ran by hand, the gates run by hand from their entry files — `require-on-main.md` (234,980 bytes) and `branch-check.md` (54,759), each over one Read — and TF's BC-DEEPEN-POINTER is a pointer that path meets with no antecedent. No by-hand gate ran.
- **The residues two entries keep.** RESOLVE-BEFORE-FETCH: a folder on a branch pushed from another clone and never fetched here, and, where no fetch ran, a folder merged on origin's `<default>` since this clone last fetched; and `/document`'s and `/release-notes`' `absent` stops, which call no `locate` until e1 and e2 land. MIDRUN-HANDOFF: the reverse order — a logging command typed mid-run and left open while the outer run's handoff switches the checkout under it — and every stop or landing a caller words itself, which names its move or its commit under an open run, since the gate's JSON says nothing of one on any return.
- **The five residuals just filed** (section 7): BC-DEEPEN-POINTER, STOP-FILES-LOADER-WORDS, UNRELATED-HISTORIES-MERGE, and START-PARTIAL-WRITE's two lines. Two of them, N1 and N2, are one-sentence defects in executed text that ships in 1.115.0 (ruling R-BD's cost).
- **The three surviving mutants** (section 4), TAIL-G1's, which survive on `main` too; and **P20's families with no mutant** (V13), whose checks can assert too little unseen — filed as TF's P20-MUTANT-GAPS, for batch 2b (ruling R-BG).
- **The selftest rules file's timing recipe** printed a garbled time wherever a group's tenths rounded past 9 (V10); it is fixed in this record's fix round, its `%1R` made `%3R`, and the times this record gives were taken with `%3R` throughout.
- **173 mutants were not re-run** after `f3ad3f1dd`, on the code the final fix wave changed (V12).
- **DOC-D-G1's word is still pending** on the start's question and the re-run's question for its commands (section 9's merge conditions 2 and 3), and the seven edits its requests (c) to (e) ask for are unmade, so `docs-workflows` 1.56.0's text does not yet say what its commands do at runtime beside 1.115.0 (the coupling bullet and 1.115.0's *Known limits* say so).
- **Task 15's JSON sizes** were not re-measured (section 5), and the deferred findings with no entry (section 10) are recorded only in the ledger.
- **This record was not reviewed** before it was committed.

## After this record was written

The quick gates — the ones that read these files — ran again on the final files before each of the two commits that wrote them, `3181a5617` and the fix round's after it, with `TMPDIR` under `<scratch>`. Before `3181a5617`, on files whose SHA-256 sums were pinned and checked unchanged at the commit (`S/final-files.sha`, `S/quick-final.log`), each exited 0 and printed:
- `python3 scripts/validate-catalog.py`: `0 error(s), 0 warning(s) across 1 repo(s).`
- `./scripts/check-id-grammar.sh --root .`: `PASS: no dash-form requirement IDs under .`; `--baseline`: `PASS: the spec-ID census under . equals scripts/spec-id-baseline.txt`
- `node scripts/mermaid/check-mermaid.mjs --root .`: `PASS: all 54 mermaid blocks in 1509 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)`
- `./scripts/check-docs.sh --root .`: `PASS: docs are consistent with the plugin(s) under plugins/dev-workflows plugins/guideline-reviewers plugins/workflows-core plugins/docs-workflows plugins/product-workflows plugins/security-workflows plugins/prose-style`

The fix round's run, on its final files, is in its report to the controller, in the run's workspace (`W/task-17-report.md`), not in the tree, since writing it here would change the files it read. None of the three files holds a mermaid block.

## The landing (2026-12-20)

This section was written last. It comes after the landing's review, that review's fix round and the fix round's re-review, and after the gate chain ran on the head that lands. It covers what the landing changed. Where a figure above differs from the landing's, the landing's figure below supersedes it. Every figure here was measured on `8954c3180` by the command beside it, or is cited to the log that holds it.

### What the landing added

`git log --reverse --format='%h %s' 1e504a78b..HEAD` lists seven commits. `git diff --stat 1e504a78b HEAD` reports `59 files changed, 175 insertions(+), 121 deletions(-)`.

- `a9b6d1b15` fixed the final re-review's N1, N2 and N3, which section 10 records as parked:
  - N1: §6.1 names the shallow-clone test itself, and the generated `branch-check.md` holds it.
  - N2: the exit-2 sentences match the start's real writes before its save.
  - N3: the loader's sentence and its two pronouns are made exact.
- `31e140759` handled the open requests and released `docs-workflows` 1.56.1:
  - It made section 9's seven edits: c1, c2a, c2b and d1, e1 and e2, and e3 and e4 in their re-derived form. Each before-text counted 1 and then 0, and each after-text 0 and then 1.
  - The main controller gave the word on requests (a) and (b), after a sweep of `plugins/docs-workflows/` for any sentence that the two questions falsify. Eight preflight sentences and four sentences on the `/document` and `/release-notes` pages now name the start's question.
- `5d82f49ac` fixed O1 in the code. A start's refused removal of the parked file after its first save is now returned, as `error` with the `pre.stopped` line, not as exit 2. The new check `t_park_rerun_unlink`, in the `midrun` group, passes with the fix and fails on the code before it.
- `071b9bf53` did four things:
  - It named the start's question in the preflight sentence of the 20 commands outside `docs-workflows` that ask it, in SRG §3, and on the `/frames` page. The literal `Prompt-free; it prints its \`Environment:\` line`, counted wrap-insensitively over claim-sweep refinement 4's scope, went from 33 at `1e504a78b` to 5: the five logging commands, which never ask.
  - It re-dated the five releases to 2026-12-20.
  - It added `docs-workflows` 1.56.1 to the to-test section's heading.
  - It recorded the maintainer's approval of BRANCHCHECK-SUFFIX, given by name on 2026-12-19, for batch 2b.
- `19fd658bd` changed `/dev-workflows:fix` Phase 1b and its docs page to say the diagnosis runs "before Phase 2 asks anything". Before, they said "before it asks anything", which Phase 0's questions and Phase 1's *Nothing to fix* falsified.
- `a1376a04a` fixed the landing review's F1 to F9:
  - SRG's *Scope* and §1 rule 7's label, `session-hygiene` §7 and `phase-handoff` §1 rule 7 now name the open-run question wherever they called the two entry points prompt-free.
  - The `/epics`, environment, `/frames` and `/docs-capture` pages are made true.
  - The changelogs and the coupling bullet are made exact.
- `8954c3180` fixed the re-review's two NITs, in `session-hygiene` §7 and on the environment page.

### The reviews

- **The landing review**, on Opus, of `1e504a78b..19fd658bd`: 0 CRITICAL, 0 MAJOR, 2 MINOR and 7 NIT. All nine were fixed in `a1376a04a`. The review is `<scratch>/landing-review.md`.
- **The scoped re-review**, on Sonnet, of `a1376a04a`: F1 to F9 all fixed, with 2 NIT. Both were fixed in `8954c3180`. That commit was not reviewed again. The re-review is `<scratch>/landing-rereview.md`.
- The implementer's account of its three rounds is `<scratch>/landing-report.md`.

### Figures above that the landing changed

- **Section 1 (V2, V4).**
  - `git rev-list --count origin/main..HEAD` gives 62; `HEAD..origin/main` gives 0. `origin/main` is still `43d95e635`, so no merge is owed.
  - `git diff --stat 43d95e635 HEAD | tail -1` gives `305 files changed, 17622 insertions(+), 795 deletions(-)`.
  - `plugins/docs-workflows/` now holds 14 of them (`git diff --name-only 43d95e635 HEAD -- plugins/docs-workflows | wc -l`).
- **Section 2.**
  - V5: `docs-workflows` is **1.56.1**, in `plugin.json` and the catalog alike, against 1.56.0 on `main`. Every other version is as V5 gives it.
  - V6: the five headings are `## [1.115.0] — 2026-12-20`, `## [3.99.13] — 2026-12-20`, `## [4.73.5] — 2026-12-20`, `## [0.13.20] — 2026-12-20` and `## [1.56.1] — 2026-12-20`. No `Unreleased` heading stands.
  - V7: `gates-reference-parts.md` is 8,857 and `plugin-updates-coupling.md` 18,685. `CLAUDE.md` is still 34,460, and every other rules file is as V7 gives it.
- **Section 3 (V9) and section 11.** The selftest has one more check: `specs-git selftest: PASS (2715 checks)` (*The chain*, below).
- **Section 5, the HEAD column.**
  - The changed files: the loader 8,555; the skill 29,528; `branch-check.md` 54,894; `require-on-main.md` 235,011; `handoff-to-main.md` 119,416; PH whole 401,370; SRG whole 321,072.
  - Unchanged: `entry-files.md` 5,490, `gates.md` 13,836, `stops.md` 27,008, `stops-missing.md` 27,882 and `read-only-repos.md` 23,138.
  - By section 5's own recipe, *after, at most*:
    - `/specify` is **75,111** = 3 × 8,555 + 29,528 + 5,490 + 13,836 + 142 + 225 + 225;
    - `/create-prd` is **66,331** = 2 × 8,555 + 29,528 + 5,490 + 13,836 + 142 + 225;
    - `/vuln` is **43,715** = 8,555 + 29,528 + 5,490 + 142.
  - Every file on the gate path is still under one Read's 40,000 bytes, and the RO-SIZE verdict stands with these figures. TF's RO-SIZE and LB18 carry them.
- **Section 7.**
  - BC-DEEPEN-POINTER and STOP-FILES-LOADER-WORDS are deleted.
  - START-PARTIAL-WRITE keeps its head; its N2 and O1 lines are deleted.
  - RESOLVE-BEFORE-FETCH's sub-bullet on the two `docs-workflows` requests is deleted.
  - UNRELATED-HISTORIES-MERGE stays open.
  - BRANCHCHECK-SUFFIX records its approval.
  - Counted as `grep -c '^- \*\*' docs/superpowers/to-fix.md`, the tree holds 81 entries, against 83 at `1e504a78b` by the same count.
- **Section 9.**
  - The seven edits are made, and the word on (a) and (b) is given.
  - The merge conditions:
    - (1) is confirmed: the runtime switch of `/document`'s and `/release-notes`' `branch-check`.
    - (2) and (3) are given.
  - What it lists as also standing:
    - `k_docs_write_unattended` and `k_rerun_phase0` pass on the landed `docs-workflows` text, in the chain's selftest.
    - DOC-D-G1's batch 3 landed first, as the `docs-workflows` to-fix release at `43d95e635`, and this batch merged it at `3d00a36a5`.
  - (c) to (e) did not land with a `docs-workflows` release of their own. They landed with this batch, as 1.56.1.
  - The backup ref of ruling R-O, `refs/original/refs/heads/feat/git-g1-p3-batch2a`, is deleted once the branch has landed.
- **Section 10.** The final re-review's N1, N2, N3 and O1 were fixed at the landing, not parked. O2 stays filed, as UNRELATED-HISTORIES-MERGE.
- **Section 12.** Four of its bullets no longer hold, and the rest stand:
  - BC-DEEPEN-POINTER as a pointer with no antecedent;
  - N1 and N2 shipping in 1.115.0;
  - `/document`'s and `/release-notes`' `absent` stops calling no `locate`;
  - DOC-D-G1's word pending.

### The chain

- **The docs self-test** ran in the full chain on `19fd658bd`: `SELFTEST PASS`, its step ending 1,892 s after the chain started. The log is `<scratch>/gates-land-docsselftest-19fd658bd.log`. The rest of that run was stopped, because the landing's fix round was about to edit the tree the rest of the chain would read.
- **Nothing after `19fd658bd` touches the docs self-test's inputs.** `git diff --name-only 19fd658bd HEAD -- :/scripts/ :/.github/ :/.gitattributes | wc -l` prints 0. That self-test reads only its own fixture tree under `scripts/fixtures/docs/` (`CLAUDE.md`, *Running the gates*), so its result holds for `8954c3180`.
  - The landing's one change under `scripts/` is the selftest's `t_park_rerun_unlink`, in `5d82f49ac`, which comes before `19fd658bd`.
- **The other 41 steps** ran on `8954c3180`: `CHAIN_EXIT=0`, 1,290 s, 41 of 41 steps. The log is `<scratch>/gates-land3.log`. Its specs-git selftest printed `specs-git selftest: PASS (2715 checks)`, and its `mutants.py --check` printed `mutants: 252 checked, 0 stale`.

### What the landing does not show

- **No live run.** The to-test section *GIT-G1 Part 3 batch 2a* now heads five releases, and none of its items has been run.
- **No mutant was re-run for the landing.** It changed no mutant's `old` text (`mutants.py --check`, above), and its one new check, `t_park_rerun_unlink`, has no mutant, as the `midrun` group's convention gives each check none.
- **`8954c3180` was not reviewed**, and neither was this section.
