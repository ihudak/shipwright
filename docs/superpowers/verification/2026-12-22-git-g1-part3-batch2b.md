# GIT-G1 Part 3 batch 2b — the scripted handoff — `workflows-core` 1.116.0, `product-workflows` 3.99.14, `dev-workflows` 4.73.6, `docs-workflows` 1.56.2 — verification record

**Plan:** `docs/superpowers/plans/2026-12-11-git-g1-part3-batch2b-scripted-handoff.md`, twelve tasks, with five added by the controller's ruling R-A (1A to 1E). **Design:** `docs/superpowers/specs/2026-11-13-git-g1-part3-design.md`, its parent `docs/superpowers/specs/2026-11-08-git-g1-shared-specs-git-design.md`, and the questions with the maintainer's answers M1 to M7 (all A, 2026-12-11), `docs/superpowers/specs/2026-12-11-git-g1-part3-batch2-design-questions.md`. **Release:** `workflows-core` 1.115.0 → **1.116.0**, `product-workflows` 3.99.13 → **3.99.14**, `dev-workflows` 4.73.5 → **4.73.6**, `docs-workflows` 1.56.1 → **1.56.2**, each section dated 2026-12-21; `security-workflows` stays 0.13.20, its files untouched. **Branch:** `feat/git-g1-p3-batch2b`, cut from `origin/main` at `f4826bce3` (batch 2a landed), with no merge since. **Beside this file:** its rulings, `2026-12-22-git-g1-part3-batch2b-rulings.md` — every `Ruling` line of the controller's ledger, word for word — and its ledger, `2026-12-22-git-g1-part3-batch2b-ledger.md` — the controller's `progress.md`, copied whole and word for word.

**Measured at `835a2e96d`**, the head once the final whole-branch review's one fix wave was committed and that wave's scoped re-review was in (ledger line 241), on a working tree that adds this record, its rulings and its ledger and changes nothing else. It was written after the final review, its fix wave and the re-review, and after ruling R-AP parked the re-review's three residuals for the landing instead of a second wave — written last, as `CLAUDE.md` asks of a verification record. Nothing here was copied from another record or plan: each figure was measured on the tree named beside it, or is cited to the run that measured it, and says so.

**No machine-local path.** This record, its rulings and its ledger name no home directory, user, host or temporary folder. The rule for the two copies is to write each such path as a placeholder; neither held one (the rulings and ledger headers say so), so neither changed. In this record, `W` is the run's workspace, `.superpowers/sdd/2026-12-11-git-g1-part3-batch2b-scripted-handoff/`, git-ignored, which holds the plan's task briefs and controller notes, every task report, the final review (`final-review.md`) and its fix report (`final-fix-report.md`), the review packages and `deferred-minors.md`. `<scratch>` is the controller's scratch folder for these batches, a `gitg1/` folder under the session's scratchpad; each task's scratch is `<scratch>/2b/t<n>/`, the fix wave's `<scratch>/2b/fw/`, and `S` is this record's own, `<scratch>/2b/t12/`. Neither `W` nor `<scratch>` is in the tree, so their files are cited by name. A "ledger line *n*" is `progress.md`'s line *n*, as the rulings, `to-fix.md` and the reviews cite it — line *n* + 11 of the ledger file. Short names: PH `plugins/workflows-core/references/phase-handoff.md`; SRG `plugins/workflows-core/references/specs-repo-git.md`; the script `plugins/workflows-core/scripts/specs-git.py`; the module `plugins/workflows-core/scripts/specs_git_handoff.py`; the lines module `plugins/workflows-core/scripts/specs_git_lines.py`; the state module `plugins/workflows-core/scripts/specs_git_state.py`; the skill `plugins/workflows-core/skills/specs-git/SKILL.md`; the loader `plugins/workflows-core/skills/reference/SKILL.md`; the selftest `scripts/selftests/specs_git_selftest.py`; the mutants file `scripts/selftests/specs-git-mutants.json`; TF `docs/superpowers/to-fix.md`; the to-test file `docs/superpowers/to-test-on-real-project.md`.

**Where each figure comes from.** Sections 1 to 9 were measured on this tree on 2026-12-22, each by the command beside it, save where a sentence names a run this record did not repeat: then it names the run, its log and the commit it ran on, and says so. Section 10 states the reviews as the ledger and `W`'s files hold them; none is re-derived beyond what sections 3 to 9 measure. Section 11 is this record's run of the 41-step gate chain. The full chain with the docs self-test is the controller's, on the head that holds this record (*The full chain*, last).

## Where and how it was measured

- **The machine.** 12 cores (`nproc`), Linux 6.18.67, git 2.56.1, Python 3.15.2 as `python3`, Node 26.14.0, GNU bash 5.3.20. The load average stood at 0.15 when the group runs began and 1.31 when they ended (`uptime`); it rose to about 4 while the chain, the base's selftest and the mutant run below ran side by side.
- **Where.** Every command ran from the worktree's top level unless it says otherwise. The base's selftest, the sweep's earlier counts and recipe B's base count read `git archive`s of their commits under `S` (`S/base/` at `f4826bce3`; `S/sw/<commit>/` at `87a2f61e5`, `bc9f7b327`, `ea3f31ad2`, `1b5ee4c7e`, `d48a0599f` and `835a2e96d`), each with `git init -q` run in it; nothing they ran touched the worktree. `TMPDIR` was a folder under `S` for every command. Nothing was pushed, merged or switched, and no stash was used.
- **The remote.** `git fetch origin` ran once, before section 1's figures: `origin/main` is `f4826bce3258009a70d08ecbbe4798da39f85d4b`, unmoved since the branch was cut.
- **No agent was dispatched** and no `claude -p` ran.

## 1. The tree

- **V1. The branch and the head.** Commands: `git branch --show-current`, `git rev-parse HEAD`, `git status --short`. Result: `feat/git-g1-p3-batch2b`; `835a2e96d7d3512aedac68cd87ae3763791ca61f`; a clean tree until this record's three files were written.
- **V2. `main`.** Commands: `git rev-parse origin/main`, `git merge-base HEAD origin/main`, `git rev-list --count HEAD..origin/main` and `origin/main..HEAD`, `git rev-list --count --merges origin/main..HEAD`. Result: `origin/main` and the merge base are both `f4826bce3`; **`HEAD..origin/main` counts 0**, so no merge is owed; `origin/main..HEAD` counts **35**, none a merge (Task 1's `git merge origin/main` was a no-op, ledger line 69).
- **V3. The commits on top of `main`.** Command: `git log --reverse --format='%h %s' origin/main..HEAD`, read against the ledger. Result, by task (each review and fix round in section 10):
  - **Task 1**, the re-baseline: no commit (ruling R-N).
  - **Task 1A**, BRANCHCHECK-SUFFIX: `a111e7e65`. **Task 1B**, `branch-check`'s ignored-copy read: `55d185051` (1A's M1, M2, M4), `f7ae5edc8`, `c1a5fa5f9`, `1780496bf`. **Task 1C**, the no-fork-point and worktree-held forms: `234cf668c`, `d23bf2d00`, `c897261f6`. **Task 1D**, START-PARTIAL-WRITE: `2201f4428`, `5aa346cb2`. **Task 1E**, INGEST-PACKAGE: `215dc4323`, `e135fb203`.
  - **Task 2**, `handoff prepare`: `f32272f51`, `92243151d`. **Task 3**, `handoff act`'s first half: `d632a963d`, `6b57515e7`. **Task 4**, its second half: `bb7f5cd20`. **Task 5**, `handoff pr`: `a0e55584a`, `81dcfc80d`. **Task 6**, declined, asked again, `[M4]`: `79cb90a60`, `440c6a331`, `498bb8428`. **Task 7**, row B reads the record: `ae3009dfd`, `2437df024`. **Task 8**, the skill and the loader's routing: `f86705e05`, `faeb31612`, `87a2f61e5`. **Task 9**, the claim sweep: `bc9f7b327`, `ea3f31ad2`. **Task 10**, RO-SIZE and every mutant: `1a28ccb61`, `d7db774a4`, `1b5ee4c7e`. **Task 11**, the release: `5c98f3b04`, `d48a0599f`. **The final fix wave**: `835a2e96d`.

  1 + 4 + 3 + 2 + 2 + 2 + 2 + 1 + 2 + 3 + 2 + 3 + 2 + 3 + 2 + 1 = 35.
- **V4. The files.** Command: `git diff --stat f4826bce3 HEAD | tail -1`, `--name-status` and `--numstat`, grouped by area. Result: **`134 files changed, 10693 insertions(+), 775 deletions(-)`**, 52 added and 82 modified:
  - `plugins/workflows-core/`, 34 files (`+2,975 −503`): the module `+1,689 −163`, the script `+435 −80`, the lines module `+173 −10`, the state module `+79 −18`; PH `+131 −72`, SRG `+11 −9`, `addressing.md`, `architecture-promotion.md` and `next-phase-offer.md` a few lines each; the skill `+81 −14`, its two new generated files `handoff.md` (`+67`) and `handoff-register.md` (`+58`), `gates.md` `+4 −2`, `stops.md` `+2 −2`; the generated `handoff-to-main.md` `+80 −46`, `branch-check.md` `+33 −21`, `require-on-main.md` `+26 −18` and seven `next-phase-offer` parts; `commands/frames.md`, its README and four docs pages; its CHANGELOG `+52`.
  - `plugins/product-workflows/` 24 files (`+165 −101`), `plugins/dev-workflows/` 9 (`+28 −11`), `plugins/docs-workflows/` 4 (`+32 −7`: `/release-notes`, its page, its CHANGELOG and manifest); nothing under `plugins/security-workflows/` (`git diff --name-only f4826bce3 HEAD -- plugins/security-workflows` prints nothing).
  - `scripts/`: the selftest `+4,862 −51`, the mutants file `+1,375 −15`, `scripts/reference-parts.py` `+63 −1`; 50 fixture files (`+1,135`), all added, in four new cases (`routed_three_green`, `routed_three_reads_file`, `skillfile_handoff_pair`, `skillfile_handoff_stale`).
  - 5 rules files (`+6 −6`), `CLAUDE.md` (`+1 −1`), `docs/maintainers/rationale.md` (`+3 −1`), `.claude-plugin/marketplace.json` (`+4 −4`), and 2 files under `docs/superpowers/` (`+44 −74`: TF and the to-test file).

  34 + 24 + 9 + 4 + 3 + 50 + 5 + 1 + 1 + 1 + 2 = 134. **`scripts/` changed**, so the local exception of `CLAUDE.md` § *Running the gates* does not apply, and the docs self-test runs in the full chain (*The full chain*, last).
- **The off-limits files.** Batch 2a's list stands save `plugins/docs-workflows/**`, which this batch's global constraints lift. Command: `git ls-files` filtered for `brd-intake.md`, `question-budget.md`, `question-planner.md`, `answer-applier.md`, `bounded-run.md` and `session-hygiene` (16 files, fixtures left out), then `git diff --name-only f4826bce3 HEAD --` over them. Result: one file, `plugins/product-workflows/docs/commands/brd-intake.md`, the command's docs page, which the list does not name (Task 9's sweep of the docs pages' summary of `branch-check`'s remedy); the command file `plugins/product-workflows/commands/brd-intake.md` and every other listed file are unchanged. TF's DOC-D-G1 entries are unchanged (section 7's reader).

## 2. The release

- **V5. The versions.** Command: a reader of every `plugin.json` and its `.claude-plugin/marketplace.json` entry at each ref, by `git show`. Result:

  | Plugin | HEAD `plugin.json` | HEAD catalog | `main` `f4826bce3` |
  |---|---|---|---|
  | `workflows-core` | **1.116.0** | 1.116.0 | 1.115.0 |
  | `product-workflows` | **3.99.14** | 3.99.14 | 3.99.13 |
  | `dev-workflows` | **4.73.6** | 4.73.6 | 4.73.5 |
  | `docs-workflows` | **1.56.2** | 1.56.2 | 1.56.1 |
  | `security-workflows` | 0.13.20 | 0.13.20 | 0.13.20 |
  | `prose-style`, `guideline-reviewers`, `acli` | 0.8.6, 1.2.13, 0.1.6 | the same | the same |

  `git diff f4826bce3 HEAD -- .claude-plugin/marketplace.json` shows the four version lines and nothing else. `workflows-core` takes a minor version for its four new `handoff` subcommands (`prepare`, `answer`, `act`, `pr`), the other three a patch (Task 11's report, *Versions*).
- **V6. The CHANGELOG sections.** Commands: `grep -n -m3 '^## '` of each released plugin's CHANGELOG; `git grep -c '^## .*Unreleased' HEAD -- 'plugins/*/CHANGELOG.md' | wc -l`. Result: `## [1.116.0] — 2026-12-21` (`workflows-core`, line 8, 52 lines before 1.115.0's heading at 60), `## [3.99.14] — 2026-12-21` (line 8, 26 lines), `## [4.73.6] — 2026-12-21` (line 8, 17 lines), `## [1.56.2] — 2026-12-21` (line 8, 19 lines); **0 `Unreleased` headings**. The sections are dated 2026-12-21, the UTC day Task 11 wrote them (its report, line 3); this record is written on 2026-12-22 (`date -u +%F`), so a landing on any later UTC day re-dates the four headings (section 12). Nothing gates a stale date.
- **V7. The sizes and the descriptions.** Command: each file measured as `scripts/validate-catalog.py` measures it, `len()` of the text read as UTF-8; the skill by `wc -c`. Result:
  - `CLAUDE.md` 34,460 on `main`, **34,429** at HEAD: Task 9's one sentence, which ruling R-AM leaves for the user at landing (section 12).
  - The five rules files the batch changed, `main` → HEAD: `gates-reference-parts.md` 8,857 → 9,190; `plugin-updates-coupling.md` 18,685 → 19,579; `workflows-core-git.md` 12,453 → 12,604; `workflows-core-handoff.md` 5,965 → 6,201; `workflows-core.md` 14,735 → 14,708. **All 48 rules files are under 20,000**; the largest is `plugin-updates-coupling.md`, 19,579.
  - **The skill is 39,982 bytes**, 18 under one Read's 40,000 (`wc -c`); 29,528 on `main`.
  - **Every plugin's description is unchanged** against `main`, in `plugin.json` and the catalog alike, and equal between the two (the V5 reader compares them).

## 3. The selftest

- **V8. At the base.** Command: `git archive f4826bce3 | tar -x -C S/base`, `git init -q` there, then `GITHUB_ACTIONS= python3 plugins/workflows-core/scripts/specs-git.py --selftest` from it, timed with `TIMEFORMAT='base selftest %3R s'`. Result: **`specs-git selftest: PASS (2715 checks)`**, exit 0, from 02:18:05 to 02:32:42 UTC, 876.528 s, beside the chain and the mutant run (`S/base-selftest.log`). It agrees with Task 1's chain on the same commit, `specs-git selftest: PASS (2715 checks)` (`<scratch>/2b/t1/gates.log`, ledger line 69), and with batch 2a's landing (2a's record, *The chain*).
- **V9. At the tip.** The chain's step 40 (section 11), on this tree: **`specs-git selftest: PASS (3019 checks)`**, with no `partial:`. 2,715 → 3,019 is 304 checks more: 197 in the three new groups (V10) and 107 added to the groups the base had. The fix wave's full run and its `gates-noself.sh` chain's step 40, on its final tree before its commit, each printed `specs-git selftest: PASS (3019 checks)` (`W/final-fix-report.md`, *Tests and gates*).
- **V10. The groups the batch added, each alone.** Commands: `python3 plugins/workflows-core/scripts/specs-git.py --selftest --group '?'`, with `GITHUB_ACTIONS` empty, at the base's archive and at HEAD, its group list compared; then, for each group only HEAD lists, the loop of `.claude/rules/specs-git-selftest.md` § *How long it takes* with `TIMEFORMAT='<group> %3R s'`, each run's last line kept, from 02:15:41 to 02:17:27 UTC, nothing else of this record's running (`S/groups-new.log`). Result: **29 groups at the base, 32 at HEAD**, the three new ones listed after `locate` and before `tail`, none of the base's gone:

  | Group | Its line | Time |
  |---|---|---|
  | `hprep` | `specs-git selftest: PASS (64 checks; partial: hprep)` | 32.452 s |
  | `hact` | `PASS (95 checks; partial: hact)` | 49.777 s |
  | `hpr` | `PASS (38 checks; partial: hpr)` | 24.121 s |

  197 checks in the three. A `partial:` line is evidence about its group alone. The checks the batch added to older groups (`bcheck`, `rom`, `rom_stop`, `midrun`, `end`, `replay`, `lines`, `skill` and others) are counted only as the difference in V9.

## 4. The mutants

- **V11. The file.** Command: `python3 scripts/selftests/mutants.py --check` (the chain's step 41). Result: **`mutants: 422 checked, 0 stale`**. Against `main`, by a reader of the mutants file at `f4826bce3` and at HEAD: **252 on `main`, 422 at HEAD**, 170 new, none removed, and 9 of `main`'s rewritten in place — `rom_stop_rom_stop_d_other_worktree`, `bcheck_bc_ignored_stop`, `bcheck_bc_behind_not_builds_sibling`, `bcheck_bc_switch_refused_copies`, `bcheck_bc_switch_refused_copies_bytes`, `bcheck_bc_state_remedy`, `rom_stop_deepen_complete`, `rom_stop_shallow_never` and `bcheck_deepen_complete`. The 170 by group: `hact` 35, `bcheck` 30, `rom_stop` 22, `hprep` 20, `ask` 16, `rom` 12, `midrun` 9, `locate` 7, `hpr` 7, `end` 5, `lines` 2, `skill` 2, `rom_repair` 2, `replay` 1.
- **V12. Every mutant's outcome, and where it was last run.**

  | Run | Commit | Mutants | Outcome | Evidence |
  |---|---|---|---|---|
  | Every mutant the file then held, each once, in twelve shards, by Task 10 | `1b5ee4c7e` (four shards on a working tree `cmp`-identical to it for the selftest, the mutants file and `plugins/workflows-core/`, eight on a clean worktree at it) | 419 | **416 killed, 3 survived**, 0 stale, 0 timed out, 0 on a red baseline; Task 10's reader of the twelve logs finds each id once | `<scratch>/2b/t10/full-*.log`; Task 10's report, *The full mutant run*; **not repeated here** |
  | Every mutant of the four groups the final fix wave changed — `hact` 35, `hpr` 7, `lines` 14, `skill` 4 — its three new among them | the wave's final working tree, before its commit `835a2e96d` | 60 | **60 killed**, 0 survived, 0 stale | `<scratch>/2b/fw/mut-touched.log`, its last line `mutants: 60 killed, 0 survived, 0 stale, 0 timed out, 0 on a red baseline, of 60`; not repeated here |
  | The wave's three new mutants, by `--only` | the same tree | 3 | 3 killed | `<scratch>/2b/fw/mut1.log`; `W/final-fix-report.md` quotes each kill line |
  | The same three, by this record: `python3 scripts/selftests/mutants.py --only hact_hact_hostile_bytes_beneath --only hact_hact_hostile_bytes_copy_rm --only hact_hact_outcome_refused` | this tree (`835a2e96d`), 02:18:05 to 02:24:49 UTC, beside the chain | 3 | **`mutants: 3 killed, 0 survived, 0 stale, 0 timed out, 0 on a red baseline, of 3`** | `S/mut3.log` |

  So of the 422: the 60 in the wave's four groups were killed on the wave's tree, and the three among them it added were killed again here; the other 362, in the groups it did not change, were last run on `1b5ee4c7e`, 359 killed and 3 surviving. **Between `1b5ee4c7e` and HEAD, only `835a2e96d` changed a script under `plugins/workflows-core/scripts/`** (`git log --format=%h 1b5ee4c7e..HEAD -- plugins/workflows-core/scripts/ scripts/selftests/` prints it alone): the script `+3 −1` (its usage synopsis, FM7), the module `+6 −2` and the lines module `+4 −1` (FM4's outcome refusal and FM8's line) (`git show --numstat 835a2e96d`). The 362 were not re-run on it; `--check` finds each one's `old` text still there. Between them the mutants file gained only the wave's three (a reader of the file at `1b5ee4c7e` and HEAD: 3 new, 0 changed, 0 removed).
- **The three survivors** are TAIL-G1's TU-LINK: `tu_link_refused` (group `tail_followups`), `tc_link_refused` (`tail_cost`) and `tr_link` (`tail_resume`), each a link-refusal line of `plugins/workflows-core/scripts/specs_git_tail.py`, which the batch never touched (`git diff --stat f4826bce3 HEAD -- plugins/workflows-core/scripts/specs_git_tail.py` prints nothing). They survive on `main` too (2a's record, V12); TF's TU-LINK holds them, its owner TAIL-G1.
- **V13. P20-MUTANT-GAPS, closed.** Batch 2a filed the checks of P20's families that had no mutant of their own. Task 10 wrote one for each (`1a28ccb61`), each a one-line edit of the code the check guards, its `fails` the check's label and colon, each run before it was added and killed by its own check's line (`42 killed, 0 survived`, in four shards, `<scratch>/2b/t10/p20-a.log` to `p20-d.log`; not repeated here), and closed the entry. Task 10 then gave the carried coverage gaps a check and a mutant each (`1b5ee4c7e`: 20 checks, 23 new mutants and `hpr_hpr_no_slug` rewritten to kill by its own line, `24 killed`; not repeated here). **Re-derived here:** a reader of Task 10's two tables against the mutants file at HEAD finds all 42 P20 ids and all 24 of the gaps' ids, each with the `fails` the table gives. Every one of the 66 was in Task 10's full run (V12).

## 5. Bytes read to hand off and to gate

RO-SIZE's other half, as TF holds it after the fix wave re-measured it (FM6), each figure checked here. Commands: `wc -c` of each file at HEAD, and `git show <ref>:<path> | wc -c` at `2c2de5b4f` (2a's census base), `f4826bce3` (this batch's base) and `1b5ee4c7e` (Task 10's tree).

| File | `2c2de5b4f` | `f4826bce3` | `1b5ee4c7e` | **HEAD** |
|---|---|---|---|---|
| the loader, `skills/reference/SKILL.md` | 6,922 | 8,555 | 9,212 | **9,212** |
| `skills/reference/entry-files.md` | 4,179 | 5,490 | 5,376 | **5,376** |
| the skill, `skills/specs-git/SKILL.md` | 11,383 | 29,528 | 39,985 | **39,982** |
| `skills/specs-git/gates.md` | — | 13,836 | 16,288 | **16,288** |
| `skills/specs-git/handoff.md` | — | — | 14,058 | **14,058** |
| `skills/specs-git/handoff-register.md` | — | — | 36,309 | **36,309** |
| `skills/specs-git/stops.md` | — | 27,008 | 27,655 | **27,655** |
| `skills/specs-git/stops-missing.md` | — | 27,882 | 27,882 | **27,882** |
| `reference-parts/phase-handoff/handoff-to-main.md` | 119,370 | 119,416 | 156,237 | **156,720** |
| `reference-parts/phase-handoff/require-on-main.md` | 191,863 | 235,011 | 250,912 | **250,912** |
| `reference-parts/phase-handoff/branch-check.md` | 39,194 | 54,894 | 77,939 | **77,939** |
| PH, whole | 343,157 | 401,370 | 461,848 | **462,331** |
| SRG, whole | 305,204 | 321,072 | 324,401 | **324,401** |
| `read-only-repos.md` | 23,138 | 23,138 | 23,138 | **23,138** |

**The JSON a run reads**, re-measured here: Task 10's probe (`<scratch>/2b/t10/ro/probe.py`, copied to `S/ro/probe.py` and run as `python3 -I S/ro/probe.py S/ro/w`) builds, for `/create-prd` and `/specify`, a world shaped as the selftest's — a bare origin and a clone, every fetch and push sent to the bare origin by a git wrapper, a fake `gh`, invented data — and makes the real calls, printing `wc -c` of each stdout. `act`'s JSON names the script's and the specs repository's absolute paths, so its size depends on the folder's path length: `S/ro/w` is as long as Task 10's `<scratch>/2b/t10/ro/w`, and the output equals Task 10's line for line (`diff` of the two `probe.out` files prints nothing). Rows reached: `act` `pushed`, `pr` `pr-opened`, both gates `A`.

| Call | `/create-prd` | `/specify` |
|---|---|---|
| `start` (not counted) | 624 | 621 |
| `branch-check` | — | 142 |
| `require-on-main` (PRD, row A), (Epic, row A) | — | 225, 225 |
| `handoff prepare` | 549 | 553 |
| `handoff answer` | 108 | 108 |
| `handoff act` (`pushed`) | 952 | 985 |
| `handoff pr` (`pr-opened`) | 286 | 317 |

**Before and after**, by Task 10's recipe — the loader once per `Skill` request call (two in each handoff section: §4.3's probe sentence and §2's), `entry-files.md` once ("at most"), the skill once, `handoff.md` once (read for the body), each call's JSON; the *before* the by-hand handoff of `f4826bce3`, which read `handoff-to-main.md`, SRG and `read-only-repos` whole. Each sum computed by one Python expression over the sizes above:

| Run | Before (`f4826bce3`) | After (HEAD) |
|---|---|---|
| `/create-prd`'s handoff | **486,226** = 2 × 8,555 + 5,490 + 119,416 + 321,072 + 23,138 | **79,735** = 2 × 9,212 + 39,982 + 5,376 + 14,058 + 549 + 108 + 952 + 286 |
| — the loader once per section | 477,671 | 70,523 |
| `/specify`'s handoff | **486,226** | **79,803** = 2 × 9,212 + 39,982 + 5,376 + 14,058 + 553 + 108 + 985 + 317 |
| — the loader once per section | 477,671 | 70,591 |
| `/specify`'s gates and handoff (Epic address, idea route, no ARD: `branch-check`, two `require-on-main`, the handoff's two requests — 5 loader reads) | **555,847** = 5 × 8,555 + 29,528 + 5,490 + 13,836 + 142 + 225 + 225 + 119,416 + 321,072 + 23,138; 717,558 at `2c2de5b4f` = 5 × 6,922 + 4,179 + 39,194 + 191,863 + 119,370 + 305,204 + 23,138 | **124,319** = 5 × 9,212 + 39,982 + 5,376 + 16,288 + 14,058 + 142 + 225 + 225 + 553 + 108 + 985 + 317 |
| The gate path alone, 2a's recipe: `/vuln`; `/create-prd` from an idea; `/specify` | 43,715; 66,331; 75,111 (2a's landing, on `f4826bce3`'s sizes) | **54,712** = 9,212 + 39,982 + 5,376 + 142; **80,437** = 2 × 9,212 + 39,982 + 5,376 + 16,288 + 142 + 225; **89,874** = 3 × 9,212 + 39,982 + 5,376 + 16,288 + 142 + 225 + 225 |

Task 10 measured `/specify`'s handoff at 236,043 on `1b5ee4c7e`, 156,237 of it `handoff-to-main.md` read for `specify.md:1386`'s citation of §2.2; the fix wave's FM6 took that citation, and `design.md:793`'s, out of their sentences, which gives the 79,803. The gate path grew with the skill and `gates.md`. The JSON of the gates (142, 225) is the same as 2a measured.

- **Every file on both ordinary paths is under one Read's 40,000 bytes**: the skill 39,982, `gates.md` 16,288, `handoff.md` 14,058, the loader 9,212.
- **What still reads a file over one Read** — Task 10's settle recipe (`<scratch>/2b/t10/settle_reads.py`, 2a's census §9.6 recipe extended to the routed handoff), run here from the top level as `python3 <scratch>/2b/t10/settle_reads.py S/settle-table5.md > S/settle5.out`: it prints `check-citations exit 0 {'require-on-main': (21, 334), 'branch-check': (29, 390), 'handoff-to-main': (26, 155)}`, and its output and table are byte-identical to the fix wave's (`<scratch>/2b/fw/settle4.out`, `settle-table4.md`; `diff` and `cmp` print nothing). Counted from its `READ` blocks, as lookups / sentences / sections: `require-on-main.md` (250,912) 20 / 16 / 16; `branch-check.md` (77,939) 13 / 10 / 10; `handoff-to-main.md` (156,720) 14 / 11 / 11 — `design.md:797`, `implement.md:1796`, `brd-intake.md:2092`, `brd-interview.md:4237`, `brd-package.md:1940`, `brd-reconcile.md:1171`, `brd-split.md:1782`, `create-ard.md:998`, `prd-ground.md:3703`, `prd-proposal.md:898` and PH:59; PH whole (462,331) 10 / 10 / 10 — PH:59 among `handoff-to-main.md`'s, the reference's own §2 opening, and two whole loads, `harvest-decisions.md`:30 and `architecture-promotion.md`:84, among PH's. Of the 26 `handoff-to-main` request sections, the recipe's own line, `request sections 26 read nothing 13`, finds 13 that look up no file; of the others, 10 look up `handoff-to-main.md`, 2 `branch-check.md`, 1 the whole PH, and 5 `handoff.md` (14,058, under one Read), some more than one (Task 10's tree had twelve that looked up none; FM6 took `/specify`'s lookup out).
- **The verdict: RO-SIZE narrowed, not closed**, as TF holds it. Neither gate nor the handoff reads an entry file on its ordinary path; a lookup a command's sentence makes of a section the skill does not serve still reads one, and a by-hand path reads the entry file whole. **PR10's remainder is closed for the handoff**: no handoff path reads SRG. LB18 stays open, closing with RO-SIZE's residue, its figures as TF now gives them (`require-on-main.md` 250,912; the gate path 54,712 to 89,874).

## 6. The claim sweep

Task 9 swept the batch's subjects over refinement 4's scope and the to-test file with batch 2a's counter (`<scratch>/2b/t9/count.py`: whitespace collapsed across each file and the string, each hit mapped back to its line; files from `git ls-files` of `plugins/`, `README.md`, `CLAUDE.md`, `docs/maintainers/` and the to-test file, plus `.claude/rules/*.md`). Its three string lists — the plan's Step 1 strings with the claims Tasks 1A to 8 changed (`<scratch>/2b/t9/strings.txt`, 78), its own strings (`strings2.txt`, 32) and its fix round's (`r1/strings.txt`, 27) — hold 137 strings. **Command, re-run here:** that counter over the archive of each of six commits, for all 137 (`S/sw-table.tsv`). **Every one of Task 9's counts reproduces**: its *before* at `87a2f61e5` and its *after* at `bc9f7b327` for the first two lists, its fix round's *before* at `bc9f7b327` and *after* at `ea3f31ad2` for the third — 0 mismatches against its saved count files (`before-plan.txt`, `c-before.txt`, `c-after.txt`, `c2-before.txt`, `c2-after.txt`, `r1/before.txt`, `r1/after.txt`).

The plan's Step 1 strings, all files (the counter's first column):

| String | Before (`87a2f61e5`) | Task 9 (`bc9f7b327`) | Its fix round (`ea3f31ad2`) | HEAD |
|---|---|---|---|---|
| `own handoff` | 45 | 45 | 45 | 47 |
| `switch under` | 1 | 1 | 1 | 1 |
| `never offered` | 61 | 61 | 61 | 61 |
| `not offered` | 103 | 104 | 104 | 109 |
| `unstaged` | 28 | 28 | 28 | 28 |
| `reads its own file` | 2 | 2 | 2 | 2 |
| `read their own generated file` | 0 | 0 | 0 | 0 |
| `own generated file` | 3 | 2 | 2 | 2 |
| `handoff-to-main.md` | 17 | 17 | 17 | 24 |
| `carried answer` | 1 | 1 | 1 | 1 |
| `routing exception` | 0 | 0 | 0 | 0 |
| `--own-branch` | 3 | 3 | 3 | 4 |
| `until Part 3` | 0 | 0 | 0 | 0 |
| `batch 2b` | 3 | 10 | 10 | 9 |

**Every count that moved after `ea3f31ad2` moved by the release or the fix wave.** Of the 137 rows, 25 move between `ea3f31ad2` and HEAD — 24 strings, `whatever `-2`, `-3` suffix` standing in two of the lists; the counter's `--detail` at both, compared file by file (`S/sw-detail.txt`), puts each new hit in one of these:

- **The release's four new CHANGELOG sections** (`workflows-core` lines 8 to 59, `product-workflows` 8 to 33, `dev-workflows` 8 to 24, `docs-workflows` 8 to 26) and **its coupling bullet** (`.claude/rules/plugin-updates-coupling.md`:16). Each says what 1.116.0 changed from — the retired `--own-branch`, BRANCHCHECK-SUFFIX's old "release note's branch check … for one it builds nothing on", SWITCH-ASKS-BEFORE-D15, PASTE-QUOTING, the old "stacked read", 1.115.0's "whose switch makes no open-run test" — or names what it adds (`handoff-to-main.md`, `handoff-register.md`, `gate_switched`, *Ignored declaration*, *Not offered*). Every hit in a CHANGELOG's older sections stands where it stood, its line moved down by the new section.
- **The fix wave**, `835a2e96d`, the only commit after `ea3f31ad2` that touched a file outside the CHANGELOGs holding a moved string (`git log --format=%h ea3f31ad2..HEAD --` over the module, the lines module, the script, PH and `release-notes.md` prints it alone): `/release-notes`' two *Not offered* rows (`release-notes.md`:811 and :861, FM3) in `not offered` and `Phase handoff: not offered`; FM4's PH sentence and citation (PH:113, :210) with their generated copy (`handoff-to-main.md`:75, :172), its template and docstrings in `the disk refuses`; FM7's usage synopsis (the script's line 41) in `--not-run`.
- **The to-test file's heading**, which the release filled with the four versions in place of "batch 2b" five times (`batch 2b` 7 → 2 there; 10 → 9 in all, the new CHANGELOG sections adding four).

**The fix wave's own strings**, counted by the same counter at `d48a0599f` and HEAD (`S/fw-counts.txt`), all files / source files:
- FM8: `<artifacts> stay written and uncommitted` **5/4 → 0/0**; `it left <artifacts> written and uncommitted` **0/0 → 5/4** — PH, its generated copy, the lines module, `workflows-core`'s 1.116.0 section and the to-test file. Under `docs/`, the old string stands only in the batch's plan and the design questions, dated design records kept as history (`grep -rlF` over `docs/`, then each file counted with whitespace collapsed: 3 → 2).
- FM3: `the report says no offer was made and why` **1 → 0**; `that no handoff was offered, why` **1 → 0**.
- FM6's sweep of Task 10's superseded figures (79,738, 236,043, 280,559, 39,985, 54,715, 89,877, 80,440, 156,237, 461,848, 70,526, 226,831, 124,322, 79,806): **0 at HEAD** over the counter's scope; in TF, `236,043`, `280,559` and `156,237` stand once each, in RO-SIZE's *What batch 2b closed* (TF line 168), in sentences that name them as Task 10's figures and say what the fix wave changed.

The released CHANGELOG sentences the batch made false (Task 9's report, *Released CHANGELOG sentences*) are left as history and stated as changed in the new sections, as Task 11's report lists them.

## 7. The `to-fix.md` entries

Command: a reader of TF's entries — each `- **…**` bullet keyed by its whole bold span, with its indented lines — at each commit, run over every non-merge commit of `origin/main..HEAD` that touches TF (`git rev-list --reverse --no-merges origin/main..HEAD -- docs/superpowers/to-fix.md`), comparing each entry's text before and after, and over `f4826bce3` against HEAD (`S/tf.py`). It finds **81 entries on `main` and 74 at HEAD**, as `grep -c '^- \*\*' docs/superpowers/to-fix.md` counts them at both. Result:

| Entry | What the batch did | By |
|---|---|---|
| BRANCHCHECK-SUFFIX | **closed** — `branch-check` takes the caller's own branch with rule 4's `-<n>` suffix where it resolves to a key of the run's key set (approved by the maintainer by name, 2026-12-19); the entry removed | `a111e7e65` (its suffix test guarded in `55d185051`) |
| SWITCH-ASKS-BEFORE-D15 | **closed** — `branch-check --switch` reads the ignored copies before it asks; removed | `f7ae5edc8` (§6.2's order, `1780496bf`) |
| UNRELATED-HISTORIES-MERGE | **closed** — no merge is named where the histories share no commit; removed | `234cf668c` (ruling R-R, `c897261f6`) |
| START-PARTIAL-WRITE | **closed** — a start's refused write after its first is returned; removed | `2201f4428`, `5aa346cb2` (R-U) |
| INGEST-PACKAGE | **closed** — `/brd-reconcile` resolves against the package set its run read; removed | `215dc4323`, `e135fb203` (R-W) |
| GATE-STARTED-NONE | **closed** — widened by 1D and the widening undone, then a note line in the gates and in `locate`; removed | `2201f4428`, `5aa346cb2`, `ae3009dfd`, `2437df024` |
| PASTE-QUOTING | **closed** — PH's last two double-quoted `<path>` forms rewritten (recipe B: 2 at `f4826bce3`, 0 at HEAD, `<scratch>/recipeB.py --list` over each tree's PH), then removed | `bb7f5cd20`, `a0e55584a` |
| P20-MUTANT-GAPS | **closed** — 42 mutants (V13); removed, its section's opening recording the closure | `1a28ccb61` |
| D15 | **narrowed** — its `branch-check` read-set bullet and its handoff-diff bullet (`[M7]`) removed; the callers' bullet stays with MIDRUN-HANDOFF's residue (ruling R-I) | `c1a5fa5f9`, `bb7f5cd20` |
| MIDRUN-HANDOFF | **narrowed** (ruling R-H) — the handoff's move asks; a stop or landing a caller words itself stays open; its head rewritten | `d632a963d` |
| WORKTREE-HELD-SWITCH | **narrowed** (ruling R-S) — removed by 1C, filed again narrowed to the switches the gates' printers do not word | `d23bf2d00`, `c897261f6` |
| RO-SIZE | **narrowed** by batches 2a and 2b (section 5); its head rewritten | `d7db774a4`, `835a2e96d` |
| LB18 | **kept open**, its figures re-measured; closes with RO-SIZE's residue | `d7db774a4`, `835a2e96d` |
| PR-URL-RENAMED | **filed** by the fix wave (FM5, ruling R-AO), in a new section *From GIT-G1 Part 3 batch 2b — any machine* | `835a2e96d` |
| CREATE-BEFORE-FETCH, RERUN-CONTINUATION, TU-LINK | **unchanged** — other owners (`addressing`'s creating commands, the start's continuation, TAIL-G1) | — |

81 − 8 closed + 1 filed = 74; MIDRUN-HANDOFF, RO-SIZE and WORKTREE-HELD-SWITCH change their bold heads, so the reader lists each as one removed and one added. No DOC-D-G1 entry and no *Accepted* entry changed.

## 8. B78's and DOC-D-G1's lines (Task 1, Step 2)

Command: `grep -cF` and `grep -nF` of each line Task 1 checked, over PH at HEAD (and `plugins/docs-workflows/commands/release-notes.md` for the decline line); for DOC-D-G1's four, a `diff` of the line at `f4826bce3` against HEAD; then `grep -c '"<check>:'` of the selftest for each check named. Result: **every line is there**; each of DOC-D-G1's four reads word for word as `main` holds it, as the plan's DOC-D-G1 constraint asks.

| # | Line | Here | Its check, by task |
|---|---|---|---|
| 1 | §2.2's *An untracked copy that holds the default branch's bytes* | PH:107, the paragraph (the phrase 11 times in PH) | `hact_cut_refused_default_copy`, `hact_switch_refused_default_copy` (Tasks 3 and 4, ruling R-Y); the second `hact_hostile_paths` check (the fix wave's FI2); 2a's `bc_switch_refused_default_copy` and `rr_refused_default_copy` |
| 2 | §2.6's *An earlier session's push* | PH:190 | `hpr_earlier_session_push` (3 checks), `hpr_earlier_probe_fails` (Task 5) |
| 3 | its probe, `--state all --json number,state,url,headRefOid` | PH:192 (3 times: 192, 200, 208) | the `hpr` checks that compare the fake `gh`'s log with `probe_line()` — `hpr_opened`, `hpr_nopr_closed_same_head`, `hpr_nopr_merged_same_head` among them (Task 5) |
| 4 | the closed form's remedy, "no re-run opens another for this commit: reopen it, or open one from <branch> into <default>" | PH:195 | `hpr_nopr_closed_same_head` (its label built at run time by its loop), the second `hpr_earlier_session_push` check (#4 closed) |
| 5 | §2.6's *A reused branch with no pull request* | PH:200 | `hpr_nopr_reused`, `hpr_nopr_open_reused`, `hpr_nopr_other_head_named` (Task 5) |
| 6 | the *could not be checked* clause, with no §4.2 text | PH:204 | `hpr_nopr_probe_fails`, `hpr_no_slug`'s `--mode reused` check |
| 7 | §4.1's *Untracked default copy* row | PH:645 | `hact_cut_refused_default_copy`, `hact_switch_refused_default_copy` |
| 8 | §4.1's *Switch refused* row | PH:650 | `hact_switch_refused` (2 checks) |
| 9 | DOC-D-G1: §4.0's advisory row | PH:507, unchanged | `l_docdg1_advisory` (2 checks: the row and the array as batch 3 shipped them; a word of the parenthetical changed fails `hand.choice.advisory` alone) |
| 10 | DOC-D-G1: §4.0's register row for `release-notes.md` | PH:545, unchanged | none in the selftest; unchanged by `diff` |
| 11 | DOC-D-G1: §4.3's advisory array, "(no command stops on this; what reads it reads your working copy)" | PH:711, unchanged | `l_docdg1_advisory`; `hand.choice.advisory`'s pin |
| 12 | DOC-D-G1: `/release-notes`' decline line | `release-notes.md`:830 (825 on `main`), unchanged word for word | none in the selftest: the producer prints it above the array itself (`l_hand_next`'s comment; PH §4.3); unchanged by `diff` |

Each check named is in the selftest's source (`grep -c '"<check>:'` prints 1 or more; `hpr_nopr_closed_same_head` and `hpr_nopr_merged_same_head` are built from a loop variable and print 0, their source found by name), and every group holding one passes in the chain (section 11). PASTE-QUOTING's count — recipe B's double-quoted `<path>` forms in PH — is 2 at `f4826bce3` (§2.3 1, §4.1 1) and 0 at HEAD (section 7).

## 9. The open request

One request is open, Task 2's, to an off-limits file (2a's list), carried unchanged by Task 9 (its report, *Requests*); no other task wrote one (Tasks 1A to 1D, 3 to 7 name none; 1E and 8 say "None"; Tasks 10, 11 and the fix wave write none). **Each anchor, before-text and after-text was counted again on this tree**: the anchor by `git grep -F -c` over the tracked tree, save `docs/superpowers/verification/` (this record quotes it) and `.superpowers/`; the before- and after-texts by `str.count` over the file, literally and with whitespace collapsed, since the file is hard-wrapped there.

- **File:** `plugins/product-workflows/commands/brd-intake.md`, Phase 7's run-folder guard, line 2094 (the file unchanged by this batch: `git diff --stat f4826bce3 HEAD --` over it prints nothing).
- **Anchor:** "`handoff-to-main` reuses the branch that session made or found — the one fact `p7-handoff-branch`" — **1** in the tree, in that file.
- **Before:** "the one fact `p7-handoff-branch` records where it is still unmerged, a suffix rule 4 gave it included, and otherwise its intended name" — **1**, wrap-insensitively (a line break falls inside it, lines 2094 to 2096; literally 0).
- **After:** "the one fact `p7-handoff-branch` records where it is one rule 3 may reuse — still unmerged, and sharing a commit with the default branch where the clone is complete — a suffix rule 4 gave it included, and otherwise the one the rules settle for its intended name" — **0**.
- **Why:** the resumed run's summary restates §2.2 rule 3's reuse without ruling R-R's exception — a branch that shares no commit with `<default-ref>` on a complete clone is never reused — and names "its intended name" where rule 4's walk (ruling R-P) may settle a suffixed one; the other summaries were made true in the batch (Task 2's sweep, subject (c); Task 9's I4). The file's citations pass `check-citations` unedited (Task 8's report, *Requests*).

## 10. The reviews, and what became of each finding

Statements. Each verdict and finding is the ledger's line named; the final review is `W/final-review.md`, its fix wave `W/final-fix-report.md`; each fix commit is on the branch (V3). No task review left a review file in `W`: each is summarised in the ledger as the reviewer handed it back.

| Task | Review | Findings | What became of them |
|---|---|---|---|
| 1 | the controller's spot-check (ruling R-N; ledger 70) | — | the four DOC-D-G1 pins, recipe B's two forms and the skill's size confirmed by `sed -n` and `wc -c`; no commit |
| 1A | opus; *Spec ✅, Approved* (ledger 77) | 0 Critical, 0 Important, 4 Minor | M1, M2, M4 folded into 1B (ruling R-Q), fixed in `55d185051`; M3 (P20's stale `bcheck` count) → Task 10, re-counted in `1a28ccb61` |
| 1B | opus; *Needs fixes* (ledger 86) | 1 Important (§6.2's "in this order"), 8 Minor | round 1 `1780496bf`; re-review (sonnet) clean (ledger 89); m4 and m9's `<base>` → Task 10 (`bcheck_bc_behind_suffix`, `bc_ignored_merge_since_fork`), m8 → Task 11's wording; the rest deferred (ledger 87) |
| 1C | opus; *Needs fixes* (ledger 93) | 4 Important (the no-merge form's rename and remote deletion, B′'s read, WORKTREE-HELD-SWITCH closed with a live residue, the prunable line), 6 Minor | round 1 `c897261f6` (rulings R-R, R-S, R-T, with spec gaps A and B); re-review (opus) clean (ledger 99); m9's call sites → Task 10 (`rom_stop_switch_held_c`, `rom_stop_switch_held_bprime_unrelated`, `bc_switch_held_unrelated`); ledger 100 → Task 2, 101 → Tasks 3 and 9; m5, m6, m8 deferred (ledger 97) |
| 1D | opus; *Needs fixes* (ledger 106) | 1 Important (the unsaved record), 6 Minor | round 1 `5aa346cb2` (R-U, R-V); re-review (opus) clean (ledger 113); `t_partial_unsaved`'s `branch` → Task 10 (`midrun_t_partial_unsaved_branch`), the null-`started` text → Task 7; the rest deferred (ledger 109, 114) |
| 1E | opus; *Needs fixes* (ledger 118) | 3 Important (step 3 before step 4, the re-run's set, case 4's missing files), 3 Minor | round 1 `e135fb203` (R-W); re-review (opus) clean (ledger 123); minors deferred (ledger 120, 124) |
| 2 | opus; *Needs fixes* (ledger 128) | 2 Important (SRG's protection lists, prepare's flags), 7 Minor | round 1 `92243151d` (R-X, with Minor 1); re-review (sonnet) clean (ledger 133); the `brd-intake.md` request open (section 9); the rest deferred (ledger 130), m3 and m5 fixed by later tasks (the final review's triage) |
| 3 | opus; *Needs fixes* (ledger 138) | 1 Important (an orphan HEAD's refused cut stacked on it), 7 Minor | round 1 `6b57515e7` (R-Z, with M2, M5); re-review (sonnet) clean (ledger 143); concern 1, a 2a defect, → Task 4 (ruling R-Y), M6 → Task 4, M1 → Task 8; the rest deferred (ledger 140) |
| 4 | opus; *Spec compliant, Approved* (ledger 147) | 1 Important (`handoff pr`'s contract where its call cannot run), 4 Minor | the Important and Minors 1–3 → Task 5 (ruling R-AA), fixed in `a0e55584a`; Minor 4 → Task 10 (`hact_push_capped`, `hact_nothing_switch_back_refused`; the lift-skipped half not done) |
| 5 | opus; *Needs fixes* (ledger 153) | 1 Important (`--mode reused` with one open PR unchecked), 8 Minor | round 1 `81dcfc80d` (R-AB, Minors 1–5); re-review (sonnet) clean (ledger 158); ledger 155's misrooted-in-`reused`, non-JSON probe and `hpr_no_slug` → Task 10; its renamed repository → the fix wave's FM5, filed as PR-URL-RENAMED |
| 6 | opus; *Needs fixes* (ledger 162) | 2 Important (`[M4]` firing on a pre-write exit, unlabelled lines), 7 Minor | round 1 `440c6a331` (R-AC, R-AD); its re-review (opus) found 6 Minor breakage (ledger 169); round 2 `498bb8428` (R-AE); re-review (sonnet) clean (ledger 174); ledger 165 → Task 10; 166 a maintainer item; 171 and 175 partly → Task 10 (the per-site and `--not-run` checks), the rest deferred |
| 7 | opus; *Needs fixes* (ledger 180) | 1 Important (row B's reach after a by-hand handoff), 6 Minor, ⚠ P3 (`branch_switch` recorded nothing) | round 1 `2437df024` (R-AF: I1 fixed in text, P3 verified and fixed by `gate_switched`; R-AG); re-review (opus) clean with 4 Minor breakage (ledger 186) → Task 8 (ruling R-AH), fixed in `f86705e05`; ledger 183's M5 → Task 10, M6 → Task 9; 188 → the final review |
| 8 | opus; *Needs fixes* (ledger 193) | 2 Important (the skill's exit handling for `act` and `pr`; the references page), 9 Minor | round 1 `faeb31612` (R-AI); its re-review (opus) found two trims that dropped rules and three texts disagreeing (ledger 198); round 2 `87a2f61e5` (R-AJ, R-AK); re-review (sonnet) clean, one Minor → Task 9 (ledger 204); ledger 195's M8 → the final review's FI1, M7 → Task 9; 200's SKILL.md:192 → the final review's FM2 |
| 9 | opus; *Needs fixes* (ledger 210) | 4 Important (`/release-notes` "stacks" on its own suffixed branch, `references.md`:28, a live test's command name, a fourth resumed-run summary), 8 Minor | round 1 `ea3f31ad2` (R-AL: I1–I4, M1–M4, M7); M5, an edit to `CLAUDE.md`, withheld (ruling R-AM; section 12); re-review (sonnet) clean (ledger 218); M6 a maintainer item (ledger 212); M8 deferred (ledger 213) |
| 10 | sonnet; *Spec ✅, Approved* (ledger 223) | 0 Critical, 0 Important, 4 Minor | → the final review (ledger 224), which parks them |
| 11 | opus; *Needs fixes* (ledger 229) | 8 Important (false CHANGELOG and coupling sentences), 10 Minor | round 1 `d48a0599f` (R-AN); re-review (sonnet): all addressed save two new false locators (ledger 233) → the final fix wave (FM1) |
| Final | opus, over `f4826bce3..d48a0599f` (`final-review.md`): *Ready to merge — With fixes* | 0 Critical; 2 Important (FI1 the skill cites §4.1's *A consent choice asked again* without its rule; FI2 no `hact` check of a non-UTF-8 declared path), 9 Minor (FM1–FM9), two plan-level notes | the wave (ruling R-AO), `835a2e96d` (`final-fix-report.md`): FI1, FI2, FM1–FM4, FM6–FM8 fixed, FM5 filed as PR-URL-RENAMED; FM9 parked; the plan-level R2 note to the maintainer; the check-citations gap (citations the skill serves are not gated) parked as a known limit |
| Final re-review | opus, scoped to `835a2e96d` (ledger 241) | every finding ADDRESSED; no new Critical or Important; 3 residuals, Minor or Nit (N1–N3), and 2 out-of-scope notes | no second wave; N1–N3 parked for the main controller to fold in at landing (ruling R-AP; section 12) |

**Deferred, with no to-fix entry**: the minors at ledger lines 87, 97, 100–101, 109, 114, 120, 124, 130, 140, 155, 171, 175, 188, 195, 200, 213 and 224 that no later task fixed, each a cosmetic line, a coverage gap, a near-zero population or a pre-existing case. The final review's triage (`final-review.md`, *Deferred-minors triage*) names which were already fixed and which it parks — among the parked, the selftest's reading of git's translated messages (1C's m5) and Task 10's four minors — and they are recorded only in the ledger file beside this record. Every other finding listed is fixed in the commit named, set aside by a ruling, filed in TF, or put to the maintainer (section 13).

## 11. The gate chain

- **V14. The 41-step chain**: `<scratch>/2b/gates-noself.sh`, the controller's, every `run:` step of `.github/workflows/validate-catalog.yml` in order as one `&&` chain under `set -o pipefail`, save the docs self-test (`<scratch>/2b/gates-full.sh` holds it as step 6 of 42). A reader of the three, this record's, finds `gates-full.sh`'s 42 commands equal to the workflow's 42 `run:` steps, in order, whitespace aside, and `gates-noself.sh`'s 41 equal to those 42 without step 6. The workflow is `main`'s: `git diff f4826bce3 HEAD -- .github/` prints nothing.
  - **The command**, from the worktree's top level, in the background, `TMPDIR` under `S`: `bash <scratch>/2b/gates-noself.sh > S/gates-T12.log 2>&1; echo "CHAIN_EXIT=$?" >> S/gates-T12.log`. The chain's exit is its own, read from the shell that ran it.
  - **The tree.** `835a2e96d`, clean: the chain ran before this record's files were written into the worktree (`git status --short` printed nothing when it began), so it says nothing about them; section *After this record was written* runs the gates that read them.
  - **When**: 02:18:05 to 02:44:37 UTC, **26 minutes 32 seconds** (1,592 s), beside the base's selftest (until 02:32:42) and the three-mutant run (until 02:24:49), the load average near 4. HEAD was `835a2e96d` at the end too (`git rev-parse HEAD`, appended to the log after the exit line).
  - **Expected**: every step exits 0.
  - **Result: `CHAIN_EXIT=0`**, every step's `=== step <n>` line printed, 41 of 41, and no `FAIL` line in the log (`grep -c FAIL` counts 0; the log is 1,896 lines). Each step's last line, as printed, the step's name the workflow's (`S/chaintable.py` over the log):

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
  | 12 | Install the mermaid gate's pinned parser | `added 152 packages in 3s` |
  | 13 | Self-test the mermaid gate | `SELFTEST PASS` |
  | 14 | Check every mermaid diagram parses | `PASS: all 54 mermaid blocks in 1564 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)` |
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
  | 40 | Self-test the specs-repo git primitives | `specs-git selftest: PASS (3019 checks)` |
  | 41 | Check the specs-git mutants are not stale | `mutants: 422 checked, 0 stale` |

  - **The other lines**: step 2 also prints the worktree's path and `OK`; step 6 prints check 9's two "not applicable" notes (`guideline-reviewers`, `prose-style`); step 8 prints 247 advisory `FLAG` lines before its PASS; step 9 prints `routed entry point(s): phase-handoff require-on-main, phase-handoff branch-check, phase-handoff handoff-to-main` and, per entry-point file, `21 request section(s), 334 citation(s) checked` (`require-on-main`), `29 …, 390 …` (`branch-check`) and `26 …, 155 …` (`handoff-to-main`); step 10 `41 command(s) present a choice list, 41 load the rules first`; step 11 `25 command(s) resolve a folder, 25 run branch-check, 19 producer(s) pass a prefix`; step 39 one `NOTE` line, a signal inside the wait lock skipped. The chain ran no per-step clock.
  - **Against the earlier figures**: step 9's sections and citations are the settle recipe's (section 5); step 40's 3,019 is V9's; step 41's 422 is V11's. Against batch 2a's landing chain (2a's record, *The chain*): step 8 holds 41 generated files where 2a's held 39 (the two new skill files, `handoff.md` and `handoff-register.md`); step 9 now routes three entry points where it routed two, and counts 334, 390 and 155 citations in 21, 29 and 26 request sections where Task 1 counted 333, 387 and 149 in 21, 29 and 25 at the base (ledger line 69); step 14 parses its 54 blocks in 1,564 tracked markdown files, the batch adding 52 (`git ls-tree -r --name-only <ref> | grep -c '\.md$'`: 1,537 on `main`, 1,589 at HEAD — the 50 fixture files and the two skill files); steps 40 and 41 print 3,019 and 422 where they printed 2,715 and 252.

## 12. The conditions for landing

For the main controller, who lands the batch; none is this record's to settle.

1. **`[M6]`** — `/release-notes`' handoff runs in the script at runtime, as every `handoff-to-main` request does once the loader routes it (Task 8), with its decline line and §4.0's advisory row as DOC-D-G1's batch 3 shipped them (section 8). The plan makes this wait on the batch passing its review; the global constraints (*Facts that changed*) leave its confirmation to the main controller at landing.
2. **The `CLAUDE.md` edit (ruling R-AM).** `bc9f7b327` changed one sentence of *Internal reference convention*: the loader's routing "of `phase-handoff`'s `require-on-main` and `branch-check`" became "of `phase-handoff`'s three" (`CLAUDE.md` 34,460 → 34,429), which makes a false pointer true now that all three entry points are routed. No agent message authorises a `CLAUDE.md` change, so the edit is to be put to the user at landing — kept, or reverted, which would leave the pointer naming two routed entry points where three are. Task 9's review M5 also offers a wording that names the noun: "of the three `phase-handoff` entry points it routes" (+28 characters, to 34,457) — an offer, not an edit.
3. **The release dates.** The four new sections are dated 2026-12-21 (V6); this record is written on 2026-12-22 UTC. A landing on a later UTC day than the sections' date re-dates the four headings to that day, as batch 2a's landing re-dated its five; check 18 fires only on the push that publishes them.
4. **Ruling R-AP's three residuals**, parked for the landing, each a one-phrase text fix whose exact wording the re-review gives (ledger line 241), none changing behaviour:
   - **N1** — the skill's line 36: trim T16 left "it changes nothing you do" right after `midrun`, readable as "`midrun` changes nothing you do", against the same paragraph and line 188; the fix "; `replaced` changes nothing you do" (+9 bytes, to 39,991). The only one a literal run could misread, on the rare by-hand end of a run typed mid-run.
   - **N2** — PH:113's parenthetical lists the record-of-the-branch refusal but not the new outcome refusal two sentences later; the fix "…or of its outcome, below", then `python3 scripts/reference-parts.py generate`.
   - **N3** — `release-notes.md`:814–815's reason for printing the *Not offered* row by hand ("`--not-offered` exits 2 where this session holds no record") does not hold for step 1a's real runs, which follow a start that saved a record; the line printed is the same, only the reason misleads.
5. **The full chain with the docs self-test** on the head that holds this record (*The full chain*, last).

## 13. What the batch does not show

- **No live run.** No command ran in a real specs repository through the scripted handoff. The to-test file's section *GIT-G1 Part 3 batch 2b* (line 684) — eight items, HANDOFF-MOVING to BRANCHCHECK-SUFFIX, and its *What a miss looks like* line — has not been run. Every proof here is the selftest's, on throwaway repositories, and Task 10's and this record's probe, on invented data; no real `gh` or GitHub answer was read (the final review declined to judge live `gh` behaviour).
- **The by-hand path's reads.** Where `specs-git.py` cannot run, where a run's start ran by hand, or where a handoff went by hand while the record stands (ruling R-AF: every later `require-on-main` of that run runs by hand), the run reads the entry files — `handoff-to-main.md` (156,720), `require-on-main.md` (250,912), `branch-check.md` (77,939) — each over one Read. No by-hand handoff or gate ran. The fix wave's FM9 — `/frames`' by-hand fallback reads 156 KB for one line it already quotes — is parked (ruling R-AO).
- **P2's identity question, still after r4.** The design's P2 leaves record identity — the `started` stamp, parking, the 15-minute `resumable` window — as 1.84.0 shipped it, and defers whether to rewrite it until after the r4 rehearsal; the questions file (*Why now, and what the r4 rehearsal may still change*) records that batch 2's plan was written before r4's findings, which are not in this tree. This batch rewrote no identity rule: every new call takes the explicit `--started` stamp (ruling R-C sends a `handoff` call whose `--started` names no record to the by-hand path).
- **The residues the entries keep** (section 7): MIDRUN-HANDOFF's and D15's callers' half — a stop or landing a caller words itself names a move or a commit under an open run, and makes no ignored-copy read; WORKTREE-HELD-SWITCH's switches the gates' printers do not word; RO-SIZE's lookups and LB18 (section 5); PR-URL-RENAMED, a pull request opened but reported *PR NOT opened* where `gh`'s URL names the repository by another name than origin's (population not measured).
- **The parked findings**: R-AP's N1–N3 (section 12), which ship in the branch's text until the landing folds them in; FM9; the check-citations gap — `check-citations` does not gate a citation the skill serves, so a §2, §4.1 or §4.3 citation needing text the skill lacks would pass (FI1 was one such); the fix wave's re-review's two out-of-scope notes — where `next.run` is null the run still writes a body file no call removes (the skill's lines 177 and 184), and an outcome refusal on the pushed row leaves `print` empty (line 188) (ledger 241).
- **The maintainer items**: `/brd-package`'s *Ending early* does not name the `[M4]` line its end can print, nor do nine other commands' in their near-zero case (ledger 209, 212; M4's answer A says no *Ending early* changes, and TAIL-G1 owns that paragraph); a `--later` consent that declines, then a stop in Phase 8, prints no line for that offer (ledger 166; pre-existing); the final review's plan-level note on R2 — `prepare` asks the moving question before the consent array, so a user who wants option 2, which moves nothing, must wait or end the other run's protection (ledger 237, 238); and the open request (section 9).
- **The three surviving mutants** (section 4), TAIL-G1's, which survive on `main` too.
- **362 mutants were not re-run** after `1b5ee4c7e` on the code the fix wave changed (V12).
- **The skill is 18 bytes under one Read** (39,982 of 40,000): the next sentence added to it needs a trim or a declared skill file, and N1's fix takes 9 of the 18.
- **This record was not reviewed** before it was committed.

## After this record was written

The quick gates — the ones that read these files — ran on the final files before the commit, with `TMPDIR` under `S`, the three files staged so that a gate that reads git's tracked files reads them as the commit holds them. Their SHA-256 sums were pinned before the run and checked unchanged after it and immediately before the commit (`S/final-files.sha`, `S/quick-final2.log`). Each gate exited 0 and printed:
- `python3 scripts/validate-catalog.py`: `0 error(s), 0 warning(s) across 1 repo(s).`
- `./scripts/check-id-grammar.sh --root .`: `PASS: no dash-form requirement IDs under .`; `--baseline`: `PASS: the spec-ID census under . equals scripts/spec-id-baseline.txt`
- `node scripts/mermaid/check-mermaid.mjs --root .`: `PASS: all 54 mermaid blocks in 1567 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)` — three files more than section 11's chain read, these three, none of which holds a mermaid block (`grep -c` of a mermaid fence prints 0 for each).
- `./scripts/check-docs.sh --root .`: `PASS: docs are consistent with the plugin(s) under plugins/dev-workflows plugins/guideline-reviewers plugins/workflows-core plugins/docs-workflows plugins/product-workflows plugins/security-workflows plugins/prose-style`

A first run, on the files before this section was written and not yet staged, printed the same lines save the mermaid gate's `1564 tracked markdown files` (`S/quick-final.log`). The lines above were written from that run and then checked against the second, which printed each of them.

## The full chain, with the docs self-test (the controller's)

The controller ran `<scratch>/2b/gates-full.sh` — all 42 steps, the docs self-test (`./scripts/check-docs.sh --selftest`) among them, since `scripts/` changed (V4) — on `37eb58197`, the head that holds this record, from 2026-12-22T02:55:24Z (`<scratch>/2b/fullchain/start.txt`, `head.txt`). Its log, `<scratch>/2b/fullchain/gates-full.log`, ends `CHAIN_EXIT=0 SECONDS=2966 HEAD=37eb58197`, 42 of 42 steps run and no `FAIL` line: step 6's last line is `SELFTEST PASS`, step 41's `specs-git selftest: PASS (3019 checks)` and step 42's `mutants: 422 checked, 0 stale`. The main controller wrote this paragraph at the landing, from that log; the landing's own chain is in the section below.

## The landing (2026-12-22)

This section was written last. It comes after the landing's review, that review's fix round and its re-review, after the gate chain ran on the landing's last code head, and after the maintainer's word on the conditions. It covers what the landing changed; where a figure above differs from the landing's, the landing's figure here supersedes it. Every figure was measured on `11529fe63` by the command beside it, or is cited to the log that holds it.

### What the landing added

`git log --reverse --format='%h %s' 37eb58197..11529fe63` lists four commits; `git diff --stat 37eb58197 11529fe63` reports `10 files changed, 34 insertions(+), 15 deletions(-)`.

- `45ffbf964` folded in ruling R-AP's N1 to N3 (section 12, item 4), re-dated the four releases and filed the controller's three maintainer items:
  - N1: the skill's start paragraph says "`replaced` changes nothing you do", where "it" read as `midrun`.
  - N2: §2.2's parenthetical names the outcome record's refusal beside the branch record's; `handoff-to-main.md` regenerated (`reference-parts.py generate`: 1 written).
  - N3: `/release-notes` step 1a's reason for printing the *Not offered* row by hand. The re-review was right that the old reason failed: a start with `$SPECS_PATH` unset saves a record (`start`'s first save, at stage `fetch`). The true reason is that `handoff prepare --not-offered` exits 2 on the second case's `--folder=`, which lies outside `$SPECS_PATH` (`handoff_cli`'s usage check).
  - The four headings `## [1.116.0]`, `## [3.99.14]`, `## [4.73.6]` and `## [1.56.2]` read `— 2026-12-22`, the landing's UTC day.
  - TF gained M4-ENDING-EARLY, LATER-DECLINE-STOP and PREPARE-ASKS-BEFORE-CONSENT (section 12's maintainer items, and section 13's). M4-ENDING-EARLY counts the commands that carry `/brd-package`'s *Ending early* sentence, "then the cost and `Specs repo:` lines, end the run", whitespace collapsed over `plugins/`: nine files, `/brd-package` and **eight** others. Section 13 and the controller's report said nine others; `brd-proposal.md` words its end differently.
- `fe40f45bc` fixed the landing review's F1 (N3's reason covered the second case alone; it now says one by-hand form serves both, since the call exits 2 on the second) and F2 (PREPARE-ASKS-BEFORE-CONSENT's population leaves out what PH §4.3 asks nothing of: a `--later` consent, `specs_git: blocked` or `misrooted`, and a §2.1 gate failing on path, repository or permission grounds).
- `2337c666c` re-measured the sums the batch states, since N1 added 8 bytes to the skill and N2 26 to `handoff-to-main.md` and to PH: section 5's recipe gives the figures below, and `workflows-core` 1.116.0's CHANGELOG and TF's RO-SIZE and LB18 now carry them. `git grep` of each old figure outside this record's three files prints nothing.
- `11529fe63` carries the maintainer's word (below): `CLAUDE.md` names `phase-handoff`'s three routed entry points, and the three new TF entries record the option chosen.

### The conditions (section 12)

1. **`[M6]`** — confirmed by the main controller. `git diff -U0 f4826bce3 11529fe63 -- plugins/workflows-core/references/phase-handoff.md` changes no text of §4.0's class table: its five hunks inside §4.0 add or widen `<!-- entry: … -->` region markers only, which select lines for the skill's generated files, and `release-notes.md`'s decline line is unchanged; `l_docdg1_advisory` holds both, in the chain below. The batch passed its final review, its fix wave's re-review and the landing's review, which is the condition DOC-D-G1 set; the maintainer's standing word ("merge and push everything when done") is the release M6's answer A allows.
2. **The `CLAUDE.md` edit** — put to the maintainer on 2026-12-22, who chose to name the three: "the loader's routing of `specs-repo-git`'s two entry points and of `phase-handoff`'s `require-on-main`, `branch-check` and `handoff-to-main` to its `specs-git` skill". `CLAUDE.md` is **34,479** characters (`len()` of the file read as UTF-8), against 34,460 on `main` and 34,429 at `37eb58197`. The landing review found the sentence true either way and named the three as the more exact, by `CLAUDE.md`'s own rule on numbers.
3. **The release dates** — re-dated to 2026-12-22 (`45ffbf964`). `git grep -c '^## .*Unreleased' -- 'plugins/*/CHANGELOG.md' | wc -l` prints 0.
4. **N1 to N3** — folded in (`45ffbf964`, `fe40f45bc`).
5. **The full chain with the docs self-test** — the section above.

The maintainer's word on the three items (section 13), given the same day: M4-ENDING-EARLY (a), one clause in `/brd-package` now and the other eight to TAIL-G1's batch 2; LATER-DECLINE-STOP (a), `end` prints the *Declined by the user* row for a recorded decline no call printed; PREPARE-ASKS-BEFORE-CONSENT (b), the moving question only on option 1, at `act`. The fixes are a later batch's; TF holds each entry with its decision.

### The reviews

- **The landing review**, on Sonnet, of `37eb58197..45ffbf964`, from a detached snapshot: 0 CRITICAL, 0 MAJOR, 1 MINOR (F1) and 1 NIT (F2), both fixed in `fe40f45bc` (`<scratch>/2b/landing/landing-review.md`).
- **The scoped re-review**, the same reviewer, of `fe40f45bc`: clean, 0 findings (the same file, *Re-review of fe40f45bc*).
- `2337c666c` and `11529fe63` were not reviewed: the first's figures are section 5's recipe over the sizes below, each sum checked by one Python expression; the second is the maintainer's chosen wording, word for word, and the decisions as given.

### Figures above that the landing changed

- **Section 1.** `origin/main` is still `f4826bce3`; `git rev-list --count origin/main..HEAD` gives 41 with this record's landing commit, 40 before it.
- **Section 2.** V6: the four headings are dated 2026-12-22 (above). V7: `CLAUDE.md` 34,479; the skill **39,990** bytes (`wc -c`), 10 under one Read's 40,000, so section 13's "18 bytes under" is now 10.
- **Section 5, the HEAD column.** The skill 39,990; `handoff-to-main.md` **156,746**; PH whole **462,357**; every other file as section 5 gives it. By section 5's recipe: `/create-prd`'s handoff **79,743**, `/specify`'s **79,811** (once per section 70,531 and 70,599), `/specify`'s gates and handoff **124,327**, the gate path **54,720**, **80,445** and **89,882**. Every file on both ordinary paths is still under one Read, and RO-SIZE's verdict stands with these figures.
- **Section 7.** `grep -c '^- \*\*' docs/superpowers/to-fix.md` gives **77** at `11529fe63`: the 74 at `37eb58197` and the landing's three.

### The chain

- **On `2337c666c`, the landing's last code head**: `<scratch>/2b/landing/gates-land.sh`, built by `mkchain.py` from the worktree's `validate-catalog.yml` with the docs self-test left out — 41 of its 42 steps — from 2026-12-22T04:01:18Z to 04:24:50Z. Its log, `<scratch>/2b/landing/gates-land.log`, ends `CHAIN_EXIT=0`, on a clean tree, with `specs-git selftest: PASS (3019 checks)` and `mutants: 422 checked, 0 stale`.
- **The docs self-test** is the controller's pass on `37eb58197` (the section above). It holds for the landing: `git diff --name-only 37eb58197 HEAD -- :/scripts/ :/.github/ :/.gitattributes`, `git ls-files --others --exclude-standard` over the same paths and `git ls-files --others --ignored --exclude-standard -- :/scripts/fixtures/docs/` each print nothing (`CLAUDE.md`, *Running the gates*).
- **`11529fe63` and this record's commit** change only `CLAUDE.md` and files under `docs/superpowers/`, which no selftest reads (a `grep` of `scripts/` and `plugins/workflows-core/scripts/` for `to-fix` matches nothing, and for `CLAUDE.md` only `validate-catalog.py`, `check-docs.sh` and `check-id-grammar.sh`). The quick gates that read them ran on the final files; their lines are in the landing's report to the maintainer, not here, since writing them here would change the files they read.
