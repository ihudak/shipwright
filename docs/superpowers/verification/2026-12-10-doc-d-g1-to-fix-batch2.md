# DOC-D-G1 to-fix, batch 2 — navigation files, `documentation_paths`' second reader, a scan that grounds no page on the documentation — verification record

**Plan:** `docs/superpowers/plans/2026-12-06-doc-d-g1-to-fix.md` at its final revision `b723fa8a5`, amended once by `cfb5fdbea` in batch 1, and unchanged since (`git log 814930bce..HEAD -- <the plan>` prints nothing): its *Global Constraints*, with *Gates* (:144), *Traces* (:183), *Release* (:203), *The sweep* (:213) and *Exact copy* (:340, F4 and F5 at :443), and batch 2, Tasks 2.1 to 2.8 (:1041–:1206). **Design:** `docs/superpowers/specs/2026-12-06-doc-d-g1-to-fix-design.md`, revision 4, approved by the maintainer on 2026-12-06, with the 37 dated lines, the 21 *Departures* rows (:221–:241) and the 15 *Residuals* rows (:970–:984) that batch 2's rulings added (`git diff 814930bce HEAD -- <the design>`). **Release:** `docs-workflows` 1.52.0, its section dated 2026-12-10; no other plugin. **Branch:** `feat/doc-d-g1-to-fix-b2`, cut from `main` at `814930bce` (batch 1's merge). `origin/main` was merged in twice:
- `1dfa108fb`, at `d1199f30a` (Task 2.6, Step 1; `W/progress.md`:382);
- `29db612cf`, at `0b7dbbb19` (#262, LB10: `workflows-core` 1.109.17, `product-workflows` 3.99.0), after the close (:408).

**Measured at `3c546e71c`**, the head at dispatch, against its merge base with `origin/main`, `0b7dbbb19`. That is after the Fable whole-branch final review, its fix wave (`024153e94`, `77ed1e3b4`, `65e4e761e`), the controller's two wording commits (`251e0bbaf`, `3c546e71c`) and both scoped re-reviews. `origin/main` has since moved on to `71863d9c8`; V2 says what it brought, and nothing here is measured against it but V2, V6 and V7.

`W` below is the SDD folder `.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/`. It is git-ignored and is not part of the tree, so its files are cited by name. Short names: BL `plugins/docs-workflows/scripts/backlog-lines.py`; DW, DV, DC the `/docs-write`, `/docs-verify` and `/docs-capture` command files; FH `references/finish-and-handoff.md`; BR `references/docs-iteration/backlog-run.md`; UB `references/docs-iteration/unit-brief.md`; PS `references/docs-profiles/docs-profile-schema.md`; KD `references/key-discovery.md` and `scripts/key-discovery.py`; BKR and BKM `.claude/rules/docs-workflows-backlog.md` and `-backlog-map.md`; CL `plugins/docs-workflows/CHANGELOG.md`; TF `docs/superpowers/to-fix.md`; "the page" the `/docs-write` page, `plugins/docs-workflows/docs/commands/docs-write.md`.

**Where each figure comes from.** Sections 1 to 4, 6 and 9 were measured on this tree on 2026-12-10, each by the command beside it, and **the traces of section 6 were re-run for this record**, at `3c546e71c`. Sections 5, 7, 8, 10 and 11 state the reports, the reviews and the ledger in `W`, each cited by file and line, each checked against the tree where a sentence says so. Where a measured value and a report's value differ, the sentence says so.

## Where and how it was measured

- **The machine.** 12 cores (`nproc`), Linux 6.18.66, git 2.56.1, Python 3.15.2, and Node 26.14.0 with npm 11.21.3, loaded through nvm (`export NVM_DIR="$HOME/.config/nvm"; . "$NVM_DIR/nvm.sh"`). Claude Code 2.1.339 for `claude plugin validate`.
- **Where.** Every command ran from the worktree root unless it says otherwise. Python ran as `python3 -I`, with `-B` for every harness and `PYTHONDONTWRITEBYTECODE=1` for the scripts the tree ships; no `__pycache__` was left. Counts over a tree read git's own objects (`git ls-tree -r`, `git cat-file --batch`) at the ref named, so they are independent of the working tree. No subagent and no `claude -p` ran. Nothing was pushed or merged.
- **The remote.** The one call that reached a remote was `env -u DISPLAY -u WAYLAND_DISPLAY SSH_ASKPASS_REQUIRE=never GIT_TERMINAL_PROMPT=0 GIT_ASKPASS= timeout 120 git -c credential.interactive=false fetch origin`, from 12:16:11 to 12:16:14 UTC. It exited 0 and moved `origin/main` from `0b7dbbb19` to `71863d9c8`. Every trace's remote was a `file://` bare repository under the scratch directory, run under the same environment.
- **Scratch.** `$T` is `…/scratchpad/t28`, outside the repository. It holds:
  - `tools/`: `v6.py` (V6), `sizes.py` (V9), `sweep.py` with its literal list `lits.json` (V11), `resid.py` (section 10), `ciextract.py` (V13);
  - the trace harnesses (section 6): `h/` (`lib.py`, `tn.py`, `nxt.py`, `nxt110.py`), `fc/` (`b1fc.py`, `mkkill.py`, `crash_edit.py`, the logging shim `fc/shim/git`), `tnsup.sh`, `t2.py`, `t2_28.py`, `sgd.py`, `tb.py`, `fw.py` and `cli/bin/git`, each run's output beside it as `<name>.<tree>.out`;
  - `head/`, `base/`, `pre/` and `main/`: `git archive`s of `plugins/docs-workflows` at `3c546e71c`, `814930bce`, `29db612cf` and `0b7dbbb19`;
  - `chain.sh`, `ci-steps-wt.sh` and `ci-steps-mm.sh` (V13), with the first run's logs in `run1/`.

## 1. The tree

- **V1. The branch, the head, a clean tree.** Commands: `git branch --show-current`, `git rev-parse HEAD`, `git status --short`. Expected: `feat/doc-d-g1-to-fix-b2`, `3c546e71c`, nothing. Result: `feat/doc-d-g1-to-fix-b2`; `3c546e71c4bba9fc66c4c67d2fa3ee629a2a43fe`; nothing, before the CI run (V13) and after it.
- **V2. `main`: the merge base, and what has landed since.** Commands: the fetch above, then `git rev-parse origin/main`, `git merge-base HEAD origin/main`, `git rev-list --count HEAD..origin/main`, `git log --oneline --first-parent 0b7dbbb19..origin/main`, `git diff --name-only` and `--stat` between the two, and `git merge-tree --write-tree --name-only HEAD origin/main`. Result:
  - The merge base is **`0b7dbbb19`**, the commit `29db612cf` merged; `git merge-base --is-ancestor 0b7dbbb19 HEAD` exits 0.
  - **`origin/main` moved past it**, to `71863d9c861f4adf228541f97d702ae72a25df01`: three pull requests, #263 (B74), #264 (B75) and #265 (B76), 16 commits the branch lacks.
  - They change **36 files** (`+153 −53`): 14 in `product-workflows`, 10 in `workflows-core`, 4 in `security-workflows`, 3 in `dev-workflows`, 4 rules files and `.claude-plugin/marketplace.json`. **None is under `plugins/docs-workflows/`.**
  - In `marketplace.json` they move `dev-workflows` 4.72.16 → 4.72.17, `workflows-core` 1.109.17 → 1.109.19, `product-workflows` 3.99.0 → 3.99.3 and `security-workflows` 0.13.14 → 0.13.15. **`docs-workflows` stays 1.51.0 on `main`**, in `plugin.json` and the catalog alike, **so 1.52.0 is still free.**
  - The one file both sides change is `marketplace.json`, on different lines. `git merge-tree --write-tree` exits 0 with no conflict; it wrote a tree object and no ref. Nothing was merged.
- **V3. The commits on top of `main`.** Commands: `git rev-list --count 0b7dbbb19..HEAD`, the same with `--first-parent` and `--merges`; `git log --oneline --first-parent 814930bce..HEAD`. Result: **49 commits, all 49 on the first-parent chain, 2 of them merges**, each the one the ledger names (`W/progress.md`):
  - Task 2.2, 13: `3ce892c13` (the design takes Task 2.1's measurement), `c96a77642`, `745d7b0c0`, `00545e2b9`, `a06bfbe3a`, `50f5512cc`, `64b36fbfe`, `52d0819de`, `e0e0f3fe6`, `4cd3f43dd`, `bb76696e0`, `0d54acf0d`, `0db4f6402` (:220–:247);
  - Task 2.3, 13: `372ca4935`, `45f71cb97`, `dc15af921`, `61e5a4ee8`, `1d44c4abb`, `765c1e3e3`, `62b4227ba`, `5b198af8e`, `c5375228c`, `47cb92eb9`, `0d9eded6e`, `0d6c03fef`, `a54070db1` (:250–:331);
  - Task 2.4, 6: `c67a64aa6`, `a22330a16`, `86e280005`, `f42944b99`, `2b104544e`, `bb368c9e0` (:337–:364);
  - Task 2.5, 4: `2f1e753ea`, `8c57d811d`, `5fab408de`, `aeb44c366` (:367–:381);
  - Task 2.6, 6: the merge `1dfa108fb`, the release `e23c602d0`, `087316820`, `a5fe19815`, `c44f8de03`, `ebe412fe8` (:382–:403);
  - Task 2.7, 1: `866325099` (:405);
  - the merge `29db612cf` (:408);
  - the final fix wave and its re-reviews, 5: `024153e94`, `77ed1e3b4`, `251e0bbaf`, `65e4e761e`, `3c546e71c` (:412–:425).

  13 + 13 + 6 + 4 + 6 + 1 + 1 + 5 = 49. Task 2.1 was the controller's measurement and made no commit (section 7). Counting the merged `main` commits, `814930bce..HEAD` holds 90.
- **V4. The files.** Commands: `git diff --stat 0b7dbbb19 HEAD | tail -1`, `--name-status` and `--numstat`, grouped by area. Result:
  - **`30 files changed, 2650 insertions(+), 170 deletions(-)`**, all 30 modified, none added or deleted. This record makes 31.
  - 21 under `plugins/docs-workflows/` (`+2,465 −141`). BL is `+2,195 −49`. The commands: DW `+122 −26`, DV `+21 −19`, DC `+6 −6`. The references: UB `+12 −5`, KD's reference `+5 −1`, FH `+2 −2`, and `backlog-format.md`, BR and PS `+1 −1` each. KD's script `+7 −2`. The pages: the `/docs-write` page `+29 −11`, the `/docs-verify` page `+7 −7`, `docs-workflow.md` `+3 −3`, the `/docs-capture` page `+2 −2`, and the `/docs-profile` page, `reference/references.md`, `reference/resume-and-checkpoints.md` and `workflow.md` `+1 −1` each. Then CL `+46` and `plugin.json` `+1 −1`.
  - 3 rules files (`+7 −7`): BKR `+4 −4`, BKM `+2 −2`, `-backlog-map-2.md` `+1 −1`.
  - `docs/maintainers/rationale.md` `+3 −1`.
  - 4 under `docs/superpowers/` (`+174 −20`): the design `+130 −7`, TF `+36 −11`, `to-test-on-real-project.md` `+6`, and the feature-gaps review `+2 −2`.
  - `.claude-plugin/marketplace.json` `+1 −1`, the one version.

  21 + 3 + 1 + 4 + 1 = 30. Nothing under `.github/` or `scripts/`, and not `CLAUDE.md`, changed (`git diff --stat 0b7dbbb19 HEAD -- .github scripts CLAUDE.md` prints nothing).
- **V5. The GIT-G1 audit.** Commands: `git diff --stat 0b7dbbb19 HEAD -- plugins/workflows-core/references/phase-handoff.md plugins/workflows-core/reference-parts/phase-handoff plugins/workflows-core/references/specs-repo-git.md .claude/rules/workflows-core-git.md`, and the `-`/`+` lines of `git diff 0b7dbbb19 HEAD -- 'plugins/*/commands/*.md'` matched for `commit-artifacts`, `handoff-to-main`, `require-on-main` and `branch-check`. Expected: none (the design's GIT-G1 definition, :22; Task 2.7 Step 4). Result: **none**. The first prints nothing, and the second counts 0 lines. No `workflows-core` file is in V4's list; the two merges brought `main`'s, which are in no diff against the merge base.

## 2. The release

- **V6. The versions.** Command: `$T/tools/v6.py . HEAD 0b7dbbb19 origin/main 814930bce`, which reads every `plugin.json` and its `marketplace.json` entry with `git show`. Expected: *Release*, "Take the next free versions above `main` at landing" (plan :205); `docs-workflows`' next free minor (Task 2.6 Step 2, :1176). Result:

  | Plugin | HEAD `plugin.json` | HEAD marketplace | merge base `0b7dbbb19` | `origin/main` `71863d9c8` |
  |---|---|---|---|---|
  | `docs-workflows` | **1.52.0** | 1.52.0 | 1.51.0 | 1.51.0 |
  | `workflows-core` | 1.109.17 | 1.109.17 | 1.109.17 | 1.109.19 |
  | `dev-workflows` | 4.72.16 | 4.72.16 | 4.72.16 | 4.72.17 |
  | `product-workflows` | 3.99.0 | 3.99.0 | 3.99.0 | 3.99.3 |
  | `security-workflows` | 0.13.14 | 0.13.14 | 0.13.14 | 0.13.15 |
  | `prose-style`, `guideline-reviewers`, `acli` | 0.8.6, 1.2.13, 0.1.5 | the same | the same | the same |

  **Only `docs-workflows` is released**, the one plugin whose files changed (V4). Every other plugin's HEAD version is the merge base's. `git diff 0b7dbbb19 HEAD -- <its plugin.json> .claude-plugin/marketplace.json` shows the two `1.51.0` → `1.52.0` lines and nothing else.
- **V7. The CHANGELOG section.** Commands: `command grep -n -m3 '^## ' plugins/docs-workflows/CHANGELOG.md`; the file's first seven lines joined to its rest from the second section, compared by SHA-256 with the merge base's and `origin/main`'s whole file; `git grep -c '^## .*Unreleased' HEAD -- 'plugins/*/CHANGELOG.md' | wc -l`. Expected: one new section, first, dated on landing day (plan :206); the rest byte-equal to `main`'s; no `Unreleased` heading. Result: `## [1.52.0] — 2026-12-10`, CL:8–53 (46 lines); the rest hashes as `0b7dbbb19`'s and `71863d9c8`'s file do (`eaddff34…` each); **0 `Unreleased` headings**. The date holds where the merge lands on 2026-12-10 (UTC); a later landing owes the heading a re-dating.
- **V8. The coupling: none.** Commands: `git diff --stat 0b7dbbb19 HEAD -- '.claude/rules/plugin-updates*'`, and `git grep -n '1\.52\.0' HEAD -- .claude CLAUDE.md`. Expected: "Batch 2 adds none" (plan :209). Result: the first prints nothing. The second finds one line, `plugin-updates-coupling-history.md`:25, a `workflows-core` 1.52.0 bullet of long ago, another subject.
- **V9. The sizes.** Command: `$T/tools/sizes.py . 814930bce 0b7dbbb19 HEAD origin/main`, which measures each file as `scripts/validate-catalog.py` does: `len()` of the text read as UTF-8 with universal newlines, here from `git show <ref>:<path>`. `LC_ALL=C.UTF-8 wc -m` on the working tree gives the same HEAD figures for the four files it was run on (`CLAUDE.md`, BKR, BKM, `-backlog-map-2.md`). Expected: `CLAUDE.md` at most `CLAUDE_MD_WARN = 36_000`, every rules file at most `RULES_FILE_WARN = 20_000` (validate-catalog.py:132–133). Result:

  | File | `814930bce` | merge base `0b7dbbb19` | **HEAD** |
  |---|---|---|---|
  | `CLAUDE.md` | 35,968 | 35,969 | **35,969** |
  | BKR, `.claude/rules/docs-workflows-backlog.md` | 18,435 | 18,435 | **19,429** |
  | BKM, `.claude/rules/docs-workflows-backlog-map.md` | 11,485 | 11,485 | **12,942** |
  | `.claude/rules/docs-workflows-backlog-map-2.md` | 10,431 | 10,431 | **10,608** |
  | `.claude/rules/docs-workflows.md` (not edited) | 19,654 | 19,654 | **19,654** |
  | `.claude/rules/workflows-core-git.md` (not to be edited) | 19,763 | 19,763 | **19,763** |

  - **`CLAUDE.md` is 35,969, 31 under its warning**, and the batch does not touch it: the one character since `814930bce` came with the first merge (`d1199f30a` already holds 35,969).
  - **All 53 rules files are under 20,000** at HEAD (`git ls-tree --name-only HEAD .claude/rules/`, each measured as above). The largest is `dev-workflows-conformance.md` at 19,998, which the batch does not touch. **BKR is 571 under**, after the batch's +994.
  - **The description.** `docs-workflows`' is **896** characters (`len()`), equal in `plugin.json` and `marketplace.json`, and its SHA-256 at HEAD equals the merge base's: **unchanged**, 4 under `DESCRIPTION_WARN = 900` (validate-catalog.py:107). The plan's *Release* (:208) says no batch makes a sentence of it false; this record did not re-read it against the batch. Every other plugin's description is unchanged too. `git diff 0b7dbbb19 HEAD -- 'plugins/*/commands/*.md' 'plugins/*/agents/*.md'` holds no `description:` line, so no command's or agent's description changed.

## 3. The self-tests

- **V10. `backlog-lines.py`: 260 cases, 24 of them new.** Commands:
  - `PYTHONDONTWRITEBYTECODE=1 python3 -I plugins/docs-workflows/scripts/backlog-lines.py --selftest`, from 12:17:20 to 12:18:02 UTC, and again as CI's step 31 (V13);
  - the same in `$T/main`, the archive of the merge base's `plugins/docs-workflows`, as the control, from 12:18:31 to 12:19:10 UTC;
  - `command grep -o '^def case_[a-z0-9_]*'` of BL at `814930bce`, `0b7dbbb19` and HEAD, compared with `comm`; and, for each name only HEAD defines, `git log --reverse -S 'def case_<name>(' 814930bce..HEAD -- <BL>` for the commit that added it.

  Expected: the plan's "254 after batch 2 (Task 2.2 adds 18)" (:171), re-derived from the tree; the dispatch's 260. Result:
  - The control: **`selftest: 236 passed`**, exit 0, 236 `ok` lines. BL is the same at `814930bce` and the merge base (their `def case_` lists are equal), so neither merge changed it.
  - HEAD: **`selftest: 260 passed`**, exit 0, 261 lines, 260 of them `ok`. **260 `def case_`**, none of the base's 236 gone.
  - **The 24 only HEAD defines**, by the commit that added each:
    - `c96a77642` (Task 2.2), 18: `nav_added_changed_or_yaml_refused`, `nav_added_continuation_lines`, `nav_added_crlf_held`, `nav_added_no_reference_refused`, `nav_added_one_run_held`, `nav_added_run_too_long_refused`, `nav_added_trailing_comma_held`, `nav_added_two_runs_refused`, `nav_test_dot_segment_refused`, `nav_test_executed_refused`, `nav_test_form_refused`, `nav_test_implicit_listing`, `nav_test_index_never_sibling`, `nav_test_internal_visibility`, `nav_test_place_refused`, `nav_test_profile_forms`, `nav_test_rows`, `nav_test_whole_token`;
    - `087316820` (Task 2.6, fix round 1, the review's I1), 1: `nav_test_ci_host_refused`;
    - `024153e94` (the final fix wave, M3), 2: `nav_added_json_whole`, `nav_test_json_whole`;
    - `77ed1e3b4` (its follow-up, concern 3), 2: `nav_test_json_objects_no_sibling`, `nav_test_json_string_alone`;
    - `65e4e761e` (its round 3, re-review 1's OOS 1), 1: `nav_test_room_for_one_entry`.

    18 + 1 + 2 + 2 + 1 = 24, and 236 + 24 = 260. The plan's 254 is Task 2.2's alone; the six since are each a review finding's case. **Each of the 24 prints `ok   <name>` exactly once** in HEAD's run (`command grep -cE '^ok +<name>$'`, run for each).
  - The rounds rewrote the 18 cases' bodies after `c96a77642`; they kept their names, so the attribution names the commit that added each name.
- **V10b. `key-discovery.py`: 77 cases.** Command: `PYTHONDONTWRITEBYTECODE=1 python3 -I plugins/docs-workflows/scripts/key-discovery.py --selftest`. Expected: `selftest: 77/77 passed` (plan :167; Task 2.3 changes its list and adds no case). Result: **`selftest: 77/77 passed`**, exit 0, and again as CI's step 30.

## 4. The sweep's counts

- **V11. The literals of the batch's sweep, counted.** Command: `$T/tools/sweep.py . $T/tools/lits.json count 814930bce 0b7dbbb19 HEAD`. It covers claim-sweep refinement 4's scope at each ref — `plugins/` with every `CHANGELOG.md`, counted apart as history; the root `README.md`; `CLAUDE.md`; `.claude/rules/`; and `docs/maintainers/` — and nothing under `docs/superpowers/`, so the design, TF and to-test, which several fix reports counted with it, are outside these figures. It collapses every whitespace run to one space in each file and in the literal, counts non-overlapping hits, and maps each hit back to the source line where it starts. Expected: the plan's *The sweep*, batch 2's three rows (:223–:225), and the after-count of each subject the later rounds added, re-derived where the literal names a subject that must be gone. Each count is "total (of which CL)"; `814930bce` and the merge base give the same count for every literal, so one column stands for both.

  **Which commit moved each count** was measured too: `$T/tools/sweep.py . $T/tools/lits.json attr 814930bce <the 49 first-parent commits>` runs the counter at each and prints every change of a count outside history. That is the last column.

  *The plan's batch-2 rows.*

  | Literal | base | HEAD | Expected, and what stands at HEAD | Moved by |
  |---|---|---|---|---|
  | `Only the commit scan reads it` | 1 | **0** | 1 → 0 | `c67a64aa6` (Task 2.4) |
  | `Nothing else reads it` | 1 | **0** | → 0 | `c67a64aa6` |
  | `the repository's own navigation decides` | 6 (1) | **6 (2)** | each hit read. Outside history 5 → 4: DW:218, `docs-workflow.md`:118, UB:40 and UB:230, each read here and each true against DW Phase 2 step 3 (no part gives a target, so the run places nothing). CL:18 is history. | `372ca4935` (Task 2.3): 5 → 4 |
  | `page or navigation config` | 2 | **0** | UB:40 and UB:127 → the navigation-file form | `372ca4935` |
  | `page, navigation config or navigation file` | 0 | **2** | UB:40, verbatim (*Exact copy*), and UB:134 | `372ca4935` |
  | `_data/navigation.yml`, in KD alone | 0 | **2** | one per file: KD's reference :60, its script :127 | `372ca4935` |
  | `sidebars.json`, in KD alone | 0 | **2** | :61, :128 | `372ca4935` |
  | `.nav.yml`, in KD alone | 0 | **2** | :57, :124 (the row `pages` took after Task 2.1) | `372ca4935` |
  | `_toc.yml`, in KD alone | 0 | **2** | :59, :126 (the row `jupyter-toc`) | `372ca4935` |
  | `.pages` and `SUMMARY.md`, in KD alone | 2 each | **2 each** | unchanged: :56, :123; :58, :125 | — |

  *The subjects the later rounds added*, Task 2.7's five, then the close's and the final wave's.

  | Literal | base | HEAD | Where it stands at HEAD | Moved by |
  |---|---|---|---|---|
  | §6.4's guards: `No restore is written through a symbolic link` | 0 | **1** | FH:190 | `61e5a4ee8` |
  | `No created path is moved through a symbolic link` | 0 | **1** | FH:189 | `765c1e3e3` |
  | `-prune -links +1` | 0 | **1** | FH:190 | `765c1e3e3` |
  | the page's own test: `The page's own test` | 0 | **7 (2)** | DW:350, :375, :399, :427, :434; CL:28 twice | `47cb92eb9`: 0 → 5 |
  | `the page's own test` | 0 | **5 (2)** | DW:26, :548; BKM:20; CL:30, :34 | `47cb92eb9` 0 → 1, `0d6c03fef` 1 → 2, `2f1e753ea` 2 → 3 |
  | the scan filter: `does not vouch for` | 0 | **9 (1)** | DW:296, :641; UB:51; PS:140; the page :35, :173; BKM:20; `rationale.md`:747; CL:10 | `86e280005` 0 → 1, `f42944b99` 1 → 4, `2f1e753ea` 4 → 8 |
  | `evidence removed from the scan of` | 0 | **1** | DW:550, the ruled Units line | `c67a64aa6` |
  | `grounds no page on` | 0 | **4 (2)** | DW:296; the page :35; CL:10, :26 | `c67a64aa6` 0 → 1, `2f1e753ea` 1 → 2 |
  | `Evidence left out` (the plan's copy) | 0 | **0** | never shipped (section 5) | — |
  | the second reader: `Two consumers read it` | 0 | **2** | PS:140; `rationale.md`:747 | `c67a64aa6`, `2f1e753ea` |
  | `documentation_paths` | 23 (5) | **78 (22)** | 56 outside history, from 18; not read here, as the field's name, not a claim | twelve commits, eleven rises from `c96a77642` to `024153e94` and one fall, `77ed1e3b4` 57 → 56 |
  | the executed list: `appveyor` | 0 | **5 (1)** | BL:459 (the docstring), :756 (`NAV_EXECUTED`), :13517, :13522; CL:16 | `087316820` |
  | ``the list `backlog-lines.py`'s docstring gives`` | 0 | **1** | DW:205 | `087316820` |
  | `no CI workflow` (the review's I1) | 0 | **0** | — | — |
  | `is ever one` | 0 | **1 (1)** | CL:16, the claim by its class: "no name a build, a CI service or a host reads … and no file whose name is on that list, is ever one" | — |
  | the close: `all three rows' forms` | 0 | **0** | — | `c96a77642` 0 → 1, `866325099` 1 → 0 |
  | `every row's forms` | 0 | **3** | BL:480, :743, :13476 | `c96a77642` 0 → 2, `866325099` 2 → 3 |
  | the code form: `navigation is kept in` (the plan's copy) | 0 | **0** | — | `372ca4935` 0 → 1, `45f71cb97` 1 → 0 |
  | `may hold the site's navigation` | 0 | **7 (2)** | DW:203, :217, :650; the page :93, :95; CL:10, :17 | `45f71cb97` 0 → 3, `2f1e753ea` 3 → 5 |
  | BKR:15: `the one reading of a navigation file's entries` | 0 | **1** | BL:5, ruled true as a claim about programs (`W/progress.md`:374) | `c96a77642` 0 → 1, `2f1e753ea` 1 → 2, `5fab408de` 2 → 1 (Task 2.5's I2) |
  | the final wave, the refused write's remedy: `put back any copy named above first` | 0 | **0** | — | `aeb44c366` 0 → 1, `024153e94` 1 → 0 |
  | `, then put the copy back by hand` | 0 | **0** | — | `2f1e753ea` 0 → 1, `024153e94` 1 → 0 |
  | `and only then put` | 0 | **4 (3)** | the page :172; CL:10, :27, :51 | `024153e94` 0 → 2, `251e0bbaf` 2 → 1 (re-review 1's B1) |
  | `never that other name` | 0 | **5 (3)** | DW:371; the page :172; CL:10, :27, :51 | `024153e94` 0 → 2 |
  | M1: `and the caller restores the backlog from the copy it took before the edit:` | 1 | **0** | — | `024153e94` |
  | `section 6.4 step 4's tests let a restore through` | 0 | **2** | BL:666, :688 | `024153e94` |
  | M2: ``where `<top>/.dev-workflows/unfinished` is a symbolic link (`test -L`)`` | 1 | **0** | — | `024153e94` |
  | ``where `<top>/.dev-workflows` is a symbolic link`` | 0 | **1** | FH:189 | `024153e94` |
  | ``.dev-workflows/unfinished` cannot be used`` | 0 | **2** | the page :109; `docs-workflow.md`:122 | `2f1e753ea` |
  | M3 and concern 3: `JSON value as a strict reader reads` | 0 | **8 (2)** | DW:205, :363; BL:463, :4856, :13732, :13901; CL:16, :20 | `024153e94` 0 → 6 |
  | `whose entries are objects` | 0 | **4 (1)** | DW:205; the page :166; BL:4929; CL:45 | `024153e94` 0 → 1, `77ed1e3b4` 1 → 3 |
  | `whose lists are written on one line` | 0 | **3 (1)** | the page :166; BL:4929; CL:45 | `77ed1e3b4` |
  | `an array's element alone on its line` | 0 | **3** | DW:205; BL:13781, :13783 | `77ed1e3b4` |
  | `never one inside an object` | 0 | **0** | — | `77ed1e3b4` 0 → 1, `251e0bbaf` 1 → 0 (re-review 1's B2) |
  | the size: `256 KiB` | 0 | **14 (1)** | DW:205, :215, :371; the page :95; BL:452, :487, :491, :980, :13563, :13564, :13582, :13628, :13630; CL:16 | `c96a77642` 0 → 6, `00545e2b9` 6 → 5, `372ca4935` 5 → 8, `2f1e753ea` 8 → 9, `65e4e761e` 9 → 13 |
  | `248 KiB` | 0 | **7 (1)** | DW:205, :215; the page :95; BL:452, :454, :491; CL:16 | `65e4e761e` |
  | `253,952` | 0 | **3** | BL:452, :733, :13628 | `65e4e761e` |
  | `NAV_ENTRY_ROOM` | 0 | **5** | BL:733, :739, :4988, :13338, :13628 | `65e4e761e` |
  | `a file of exactly 256 KiB passes` | 0 | **0** | — | `c96a77642` 0 → 1, `65e4e761e` 1 → 0 |
  | `too near` (re-review 2's N3) | 0 | **0** | — | `65e4e761e` 0 → 1, `3c546e71c` 1 → 0 |
  | `holds 260 cases` | 0 | **1 (1)** | CL:10; `holds 255 cases`, `257` and `259` count 0 | — |

  **The size subject, read.** Every outside-history hit of `256 KiB` and `248 KiB` was read here. Each `256 KiB` names what `nav-added` reads (DW:205, :215, :371, the page :95, BL's docstring and `NAV_FILE_CAP`'s comment) or a self-test arm of it, and each `248 KiB` names `nav-test`'s `place`; none says `nav-test` passes a file above 248 KiB. This agrees with the final re-review 2's refinement-8 check on the subject (`W/final2-rereview2.md`).

  Of the literals the attribution ran over, no retired form rose again after the commit that retired it.

## 5. Where the plan's wording is stale: the shipped form

The plan has not changed since batch 1 (above). Its rulings were not written back into it: "the plan is the argument, the design records the departure" (`W/progress.md`:254). Each line below is the plan's, the shipped form, and the ruling. Commands: `git grep -n -F` of each line's fixed text at HEAD over `plugins/`, `.claude/`, `CLAUDE.md`, `docs/maintainers/`, TF and to-test, and V11's counter.

*Exact copy*, F4 and F5 (:443–:456):
- **The code form**, "navigation is kept in <path>, which is code this run does not edit — add the page's entry there by hand": 0 hits. Ships at DW:217 as "<path> may hold the site's navigation, and is code this run does not edit — where it lists pages, add the page's entry there by hand." Ruled: Task 2.3's concern 5 (:251), *Departures* :240 and F4-D1's dated line.
- **A target, at the consent**, "gains the page's entry beside <the sibling path nav-test printed>": 0 hits. Ships at DW:214 as "… gains the page's entry beside one it holds for another page, such as <the sibling nav-test printed>.", with a third alternative, "the placement search proposed, held by its generator's file name" (Task 2.3's review, I1, :257). Ruled: :240.
- **A file that is no target**: the plan's `place` alternative, "is a symbolic link, no regular file, above 256 KiB, or outside the repository", has 0 hits. DW:215's now reads "is a symbolic link or lies through one, is no regular file, is above 248 KiB, which leaves no room for an entry under the 256 KiB the check of a write reads, or is no relative path inside the repository". Its other alternatives widened by Task 2.2's rulings, and a path-from-folder line was added at DW:216 (re-review 1's I3, :262–:275). Ruled: :240; the 248 KiB by the controller's ruling on the final re-review 1's OOS 1 (:419, :421); `documentation_paths[<k>]` by the Task 2.4 dispatch's ruling (:336).
- **None**: the plan's "No placement target: no nav: config, no navigation file …" has 0 hits. Ships at DW:218, "No <placement | navigation> target: no nav: config is one, …", keeping "the repository's own navigation decides". Ruled: :240.
- **F4-D4's refused write**: the plan's "the writer's change is not one added entry … and the file is restored" has 0 hits. DW:371 reads "the writing agents' change to it is not one added entry", with a not-restored alternative per §6.4 step 4's outcome and a tail saying the unit is not committed and what to put back first. Ruled: :240 and :241; the tail by Task 2.5's I1 (`5fab408de`) and N3 (`aeb44c366`), recorded by the close's dated line (`866325099`); then the final review's I1 (`024153e94`), and the final re-reviews' B1 (`251e0bbaf`) and N1 (`3c546e71c`).
- **PS:140**, "Two consumers read it. The commit scan …": present at PS:140. Its `/docs-write` clause follows DW Phase 2 step 3 as Task 2.3 left it, ruled under F5-D2's dated line (:336). Task 2.7 checked each of its clauses against PS:140 (`W/task-2.7-report.md`, Step 1).
- **F5-D3's report line**, "Evidence left out: …": 0 hits. Ships at DW:550 as "evidence removed from the scan of <top> — under the documentation, or a path Phase 4 step 3 could not compare: …". Ruled at :365.
- **UB:40**, "each is an existing page, navigation config or navigation file": **verbatim** at UB:40.
- **BKR:15, batch 2's sentence**, "`nav-test` and `nav-added`, the one reading of a navigation file's entries, are tested by it too; …": 0 hits. BKR:15 reads "`nav-test` and `nav-added`, the verbs of the one program that reads a navigation file's entries — `doc-writer`, which adds the entry in its siblings' form, and `doc-reviewer`, which grades it, read them as agents — are tested by the same `--selftest` too; …". Ruled: Task 2.5's concern 1 (:368), its review's I2 (:373) and re-review's N2 (:379).
- **TF, the section's sentence**: **verbatim** at TF:233, "The to-fix batch's batch 2 (…; `docs-workflows` 1.52.0) fixed NO-PLACEMENT-TARGET and DOCS-WRITE-DOCPATHS, and moved what it could not close to *Accepted*." The sentence after it, naming the four leads, was accepted as Task 2.6's concern 3 (:387).
- **TF's *Accepted* bullets**: fifteen, one per design *Residuals* row (section 10), saying what is true at HEAD rather than the *Exact copy*'s cells. Ruled: Task 2.6's concern 1 and 2 (:385–:386), its fix rounds' R1 and R2 (:392), and the final wave's M4 and concern 2 (:411, :413).
- **The to-test heading**, `## DOC-D-G1 to-fix batch 2 — \`docs-workflows\` 1.52.0`: **verbatim**, to-test:369.

The plan's other figures that the batch moved:
- **"Record the 24 census rows"** (Task 2.1 Step 5, :1068; Task 2.8, :1204): the census holds **21** (section 7). *Departures* :221 and F4-D2's dated line (:497) record it.
- **"254 after batch 2 (Task 2.2 adds 18)"** (:171): **260**, Task 2.2's 18 and six review cases (V10).
- **"A file growing past 256 KiB at the re-check is refused"** (Task 2.7 Step 3, :1192): `nav-test` now refuses **from 253,953 bytes**, above 248 KiB. The statement is still true, since 256 KiB is above that; the final re-review 2 named it as out of scope (`W/final2-rereview2.md`, *Out-of-Scope Observations*). Section 6 re-runs the trace at the shipped threshold.
- **"`profile` and `nav-config` take all four candidate rows' forms"** (Task 2.7 Step 1, :1188): five rows shipped, so they take all five rows' forms; Task 2.7 traced the union of the five, and section 6 re-runs that trace.
- **"Delete NO-PLACEMENT-TARGET … with one *Accepted* bullet"** (Task 2.6 Step 3, :1183): fifteen bullets, one per *Residuals* row the batch reaches, as *Exact copy*'s "one bullet per row of the design's *Residuals* that the batch reaches" (:624) says; the two plan lines differ, and the shipped form follows the second.

## 6. The traces

**Re-run for this record**, at `3c546e71c`, from 12:23:29 to 12:27:28 UTC (`sgd.py` and `tb.py` again, their output saved, at 12:36:30 to 12:36:33), on an archive of its `plugins/docs-workflows` (`$T/head`), each fixture a throwaway repository under `$T/w-*`. Each harness is the one Task 2.7 ran (`…/scratchpad/t27/`), copied into `$T`: `h/lib.py`, `tn.py`, `nxt.py` and `nxt110.py` hash as `t27/h.sha` lists them, and `fc/crash_edit.py`, `fc/shim/git` and `tnsup.sh` compare equal (`cmp`); `fc/b1fc.py`, `fc/mkkill.py` and `t2.py` differ from Task 2.7's only in the one `sys.path` line that names `t27/h`, now `t28/h` (`diff`). Each Python harness runs as `T37_TREE=$T/<tree> T37_SCRATCH=$T/w-<name> python3 -I -B <harness>`, and `tnsup.sh` as `bash --noprofile --norc tnsup.sh $T/head <T-N's documentation repository> $T/w-head`. Every git call runs under a scratch `HOME` with `GIT_CONFIG_NOSYSTEM=1`, and every remote is `file://`, under the safety environment.

**Which code batch 2 touched, so which traces re-run.** `git diff -U0 814930bce HEAD` over BL removes only docstring lines, `SINGLE_FLAGS`' line, `_args`' verb list, one case's docstring and `CASES`' last line: `moved`, `--records` and `edit` are unchanged, and the new code is `nav-test`, `nav-added`, their constants and cases. Its hunks in DW fall in the preamble (:14, :26), Phases 2 to 7 and 9, the report and the invariants; in DV in the preamble (:37–:79), Phases 5, 6 and 10, the report and the invariants; in DC in Phases 8 and 9, the report and the invariants; in BR at :186 alone; in FH in §6.4 steps 3 and 4. **No Phase 1 changed in any of the three**, so batch 1's Phase-1 traces (Tasks 1.5 to 1.7's T-B4 to T-B15 and T-K1 to T-K9, walked from their own harnesses) were not re-run; batch 1's close's set was, as Task 2.7 ran it, with what touches FH §6.4 and `edit`'s exits added.

**Batch 1's traces.**
- **T-N** (`h/tn.py`, `/docs-write` on a missing how-to: check, the page-tag read, the base read with `--records`, the marker test, the edit to `drafted`, one draft commit): **9 of 9** at HEAD, and 9 of 9 on `$T/base` (`814930bce`).
- **C19 to C21, adapted** (`h/nxt110.py`: `/docs-capture --next`, R45's ancestry test and DW's *A record here*, `moved --own-moves --records` on real repositories with an origin): **22 of 22** at HEAD and at `814930bce`.
- **C19 to C21, unadapted** (`h/nxt.py`): 22 checks, **5 failed, at HEAD and at `814930bce` alike**, the same five failure lines as Task 2.7's run (`t27/nxt.head.out`, compared with `diff`), each a designed change of batch 1 that `nxt110.py` moves.
- **T-110-KILL** (`fc/b1fc.py`, 2,500 branches built with `git fast-import`, every tenth holding U-001's record): uncapped, `moved --own-moves --records` exits 0 with `examined` 2000, `unread` 500 and 200 refs naming U-001. Under `timeout -s TERM 3` it exits 124 after 924 git calls (443 `ls-tree`), and under `-s KILL 3` −9 (137 in a shell) after 914 (438): each time stdout is empty, no file under `.git` is newer than the marker, no `*.lock` exists and no process is left (`pgrep -fa`).
- **T-110-NL**: a worktree path holding a newline → `worktrees` names `wt-plain` alone, `worktrees_outside_class` 1, `worktrees_unknown` null; stdout holds `ODDNAME` and `SECRETLINE` 0 times.
- **T-110-REFLOG**: plainly, `dropped: ["main"]` and `moved: {}`; with one reflog line outside the object-id class appended by the shim — `zzzz`, `$(id)`, 39 ones, 40 `A`s — each gives `dropped: []` and `moved: {"U-001": ["main"]}`, and no `is-ancestor` call carries the bad line.
- **T-110-EDIT1**: `edit` exiting 1 after its write, or killed (−9) after it, leaves the backlog changed, unrestored, with empty stdout and stderr and no temporary file; exiting 1 before the write leaves it equal to the copy. 14 of 14 for these four (`b1fc.head.out`), from 12:23:49 to 12:24:09 UTC.
- **T-110-SGD** (`sgd.py`, written for this record from the close's description, `W/task-1.10-report.md`:61–65, since no harness of it survives): `git init --separate-git-dir`, a committed backlog, `git worktree add`, a record left in the main work tree. From the linked worktree, `unreadable_worktrees` names the git directory `main.git`; from the main work tree, `[]`; with `extensions.worktreeConfig true` and `config --worktree core.worktree <main work tree>`, from the linked worktree, `worktrees: {"U-001": [".../main.git"]}` and none unreadable; and `git -C linked config --get core.worktree` prints nothing (exit 1). 4 of 4.
- **The T-N supplement** (`tnsup.sh`, BR §4's origin test and fetch taken from `$T/head`'s BR by `grep -o`, run on T-N's fixture): no `origin` → `origin test 1`; a `file://` bare `origin` with `main` pushed → `origin test 0`, then `fetch exit 0`; `refs/remotes/origin/main` stands, `refs/remotes/origin/HEAD` is absent, and 0 tags.
- **T-B1 to T-B3, the CLI part** (`tb.py`, with Task 1.2's stand-in `git`, `…/scratchpad/t12/cli/bin/git`, copied unchanged): `edit` under the stand-in exits **5** with empty stdout and `WHY_UNDO`'s one line; FH §6.4 step 4's tests, run in its order (`test -L` on each directory, then the path; `test -e` and `test -f`; `find -prune -links +1` read fail-closed), find a regular file with no other name, and the `cp` restores it: the backlog equals the copy and `git status` is clean. Mode 2r exits 2 and leaves the edit; mode 2b exits 2 and the other writer's line stands. With the backlog replaced by a symbolic link before the restore, the tests stop at the link, and its target outside `<top>` is byte-equal afterwards. FH holds "**Where it exited 5**, … the run restores the backlog from its copy." and the no-restore-through rule once each. 6 of 6. The prose walk of T-B1 to T-B3 (`W/task-1.2-report.md`, *Traces*) was not re-run.
- **T-WALK** was not re-run: no harness of it survives, as batch 1's close and record said.

**Task 2.7's Steps 1 to 3** (`t2.py`).
- **Unchanged, at HEAD: 52 of 53.** The one failure is "Phase 2: at exactly 256 KiB nav-test prints target true", which now prints `{"target": false, "failed": "place"}`: the designed change of `65e4e761e`, which made `nav-test` refuse above 248 KiB. Every other check passes as at `866325099`, the sentence counts among them, so the deciding sentences it quotes stand in DW and FH as Task 2.7 found them.
- **`t2_28.py`, Step 3b moved to the shipped threshold, every other line Task 2.7's: 55 of 55.** Step 1, R9 by the verb: each of the five rows' forms, `jekyll-data`'s two among them, as a file's only sibling, gives `target: true` under both `--row profile` and `--row nav-config`; the permalink form under `--row sidebars-json` gives `sibling` (13 checks). Step 2a: the scaffold's own configs, taken from `scaffold-tree.md` §5 and §6 in `$T/head`, make regenerate apply, so no placement target is tried, although its `SUMMARY.md`, `.pages` and the profile's file each pass `nav-test`; and the two counter-cases (one config's comment not `# generated:`; no `nav:` in either) put the `nav:` configs, then the profile's file, first. Step 2b: a `linked_from` page keeps DW's frontmatter program — a body link exits 0, a frontmatter change 1, the page swapped for a same-frontmatter link 1. Step 3a: a navigation file swapped for a symbolic link before the re-check gives `nav-test` `place`, and at Phase 5 `nav-added` `link` (the control, the entry added in place, held); §6.4 step 4's tests find the link, no `cp` runs, and the link's target is byte-equal; `docs/guides` swapped for a link gives `link` and `place`. **Step 3b, as moved**: a `SUMMARY.md` of exactly 253,952 bytes passes `nav-test`; at 253,953, and at 262,144, the re-check's `nav-test` gives `place`; one entry added beside its sibling in the 253,952-byte file is held (`added: [4, 4]`), the room; an added entry of over 8 KiB, which carries the file past 262,144, gives `link`; and a `--copy` above 256 KiB exits 2 with stdout empty. Step 3c: BR §3's `rel-path`, taken from the tree, exits 1 on `../x.yml`, `docs/../../x.yml`, `/etc/x.yml` and `-x.yml` and 0 on `x.yml` and `./data/nav.yml`; `nav-test --file ../x.yml` exits 2; DW names such an entry by its position, never its value.

**The final wave's new cases** (`fw.py`): **41 of 41 at HEAD**. The same harness on `$T/pre`, the archive of `29db612cf` (the tree the final review read), run without the filter's control, fails 23 of its 40 checks — every one a case the wave changed — so each case tests the wave's change.
- **The JSON form.** Under `--row sidebars-json` and `--row profile`, a `sidebars.json` holding a `//` comment, a trailing comma, a byte-order mark, a key twice in one object, `NaN` or `Infinity` gives `form`, and the strict control `target: true`. At `29db612cf` all twelve gave `target: true`. `nav-added`: an element added beside the sibling with its comma, or appended after the last with the line before gaining its comma, is held; one added with no comma, so the file no longer parses, gives `changed` (held at `29db612cf`); a run duplicating the key gives `changed`.
- **The JSON sibling.** Docusaurus v2 objects (`{"type": "doc", "id": …}`), a one-line list, a one-line list inside a multi-line object, the doc id as an object's key, and the doc id as an object's value on a line of its own each give `sibling`; Docusaurus v1's lists as the values of a nested object, one string to a line, give `target: true`, and `nav-added` holds an entry beside that sibling. At `29db612cf` the first five gave `target: true`.
- **`.dev-workflows` as a link.** FH §6.4 step 3's tests, walked in its order (`.dev-workflows` first, then `unfinished`, each by `test -L`, then `test -e` and `test -d`): with `<top>/.dev-workflows` a link to a directory outside `<top>`, or a regular file, nothing is made, nothing is moved, the created page stays, and nothing is written outside `<top>`; with a directory, the control, `unfinished/U-1/` is made and the page moved into it. Step 3 as it stood before the wave, testing `unfinished` alone, makes the `mkdir` and the `mv` through the link, outside `<top>`. FH holds the rule once.
- **The filter's `'`.** DW Phase 4 step 3's program, extracted by its anchor `def shown(p):` and run as DW runs it, over a return whose evidence holds `docs/it's.md`, `src/a'b.py` and `docs/a.md`, with the root `docs`: it exits 0, prints the removed `docs/it's.md` with `"path": null` and `docs/a.md` by its path, keeps `src/a'b.py` whole in the kept file, drops `gap_summary`, and prints no `'` anywhere. The same program from `29db612cf`'s DW prints `"docs/it's.md"`.
- **The size room, per row.** A `.pages` (row `pages`), a `SUMMARY.md` (`summary`) and a `website/sidebars.json` (`sidebars-json`), each exactly 253,952 bytes, each pass `nav-test`; each takes one entry beside its sibling, held; and each, one byte longer, gives `place`. At `29db612cf` the 253,953-byte files passed.

## 7. Task 2.1's figures

Statements from `W/task-2.1-measurement.md`, measured 2026-12-08, read only through `env -u GITHUB_TOKEN gh api` and `gh search code`, every repository pinned by its default branch's head commit; nothing was cloned, built or run (R10). The ruling is `W/progress.md`:208–:217, and the design's record of it F4-D1's and F4-D2's dated lines (:475, :497) and *Departures* :221–:230.

**The census holds 21 rows, not the plan's 24** (`command grep -cE '^\| [0-9]+ \|'` over its section 2 prints 21). GitHub's code search returned no exact `_config.yml` among its 100 results, so Jekyll's three are none; every other generator gave three. Where navigation lives, over the 21:

| Where | Census rows | Count |
|---|---|---|
| a Markdown list (`SUMMARY.md` or `summary.md`) | 4 to 9 | 6 |
| code (a JS sidebar, a VitePress config, an HTML template) | 10, 14, 19, 20, 21 | 5 |
| the directory listing | 1, 2, 11, 12 | 4 |
| a page body (`toctree`) | 17, 18 | 2 |
| a data file, Jupyter Book's `_toc.yml` | 16 | 1 |
| data in the build config (MkDocs 0.x's `pages:`) | 3 | 1 |
| page front matter | 15 | 1 |
| none, a one-page site | 13 | 1 |

**The candidate rows**, the first three at each row's fixed path that pass its sibling test, each tried on all four conditions (the form; a path the generator's documentation fixes; a sibling; the safe parse and `nav-added`'s rules applied by hand to an added entry). The measurement's sections 3 and 4 hold 13 candidate rows; the follow-ups, asked for after the census was read, hold 8 more in two tables, two of them section 3's rows again, and a count by form over the 30 `jekyll-data` files already read:

| Row | Candidates read | Met all four | Follow-up |
|---|---|---|---|
| `pages` (`.pages`) | 3 | 3 of 3 | `.nav.yml`, awesome-nav v3's name: 4 rows read, 3 of 3 by result, and 3 of 3 one per repository |
| `summary` (`SUMMARY.md`) | 3 | 3 of 3 | — |
| `jekyll-data` (`_data/navigation.yml`) | 1, the one file of 30 at the path its form found | 1 | the `.html` forms over the 30: `/<p>/` or `/<p>.html` reach 3 files (4 counting a comment-only hit); `<p>.html` matched title text and was left out |
| `sidebars-json` (`sidebars.json`) | 3 | 2 of 3 (both Docusaurus v1; the v2 one's path is named in code) | `website/sidebars.json`, 73 of 98 results: 4 rows read, 3 of 3 |
| `jupyter-toc` (`_toc.yml`), a new form from census row 16 | 3 | 3 of 3 | — |

**The decisions, as ruled** (:208–:217) and **as shipped** (DW Phase 2 step 3's table, DW:194–:200; KD §1; BL's `NAV_ROWS`, BL:744, which Task 2.7 held equal to the table's last column):
- (a) `pages` ships, `.pages` or `.nav.yml` in `<page dir>`, referenced by the page's path relative to the file's directory; F4-D3 test 2's exception names both; R8's YAML rules reach both.
- (b) `summary` ships, `<content root>/SUMMARY.md`, GitBook's link-less labels and `#` headings holding no reference.
- (c) `jekyll-data` ships, `_data/navigation.yml` beside the build config, `/<p>/` or `/<p>.html`, never `<p>.html`.
- (d) `sidebars-json` ships at `website/sidebars.json`, by doc id.
- (e) `jupyter-toc` joins, `<content root>/_toc.yml`, R9's next free name.
- Two residuals named by the ruling ship as *Residuals* rows :971 and :972 (section 10).
- KD §1 gains `**/.nav.yml`, `**/_toc.yml`, `**/_data/navigation.yml` and `**/sidebars.json` (V11).
- **No row was dropped**, so R9's "a dropped row's form stays under `profile` and `nav-config`" holds for no row: those two take all five rows' forms, `nav-config` also the path from `--root`, which section 6's Step 1 re-ran.
- **Which census sites the rows reach**: rows 4 to 7 and 9 by `summary` (a `SUMMARY.md` at a content root), and row 16 by `jupyter-toc` (`content/_toc.yml`). The release commit `e23c602d0` named the first five alone; `087316820`'s body corrects it (the review's M5), without an amend.

## 8. The reviews, and what became of each finding

Statements. Each verdict, finding and disposition is the review file's and the ledger's (`W/progress.md`, the line named); none was re-derived here, and each fix commit is on the branch (V3). **Who reviewed:** every task review and re-review in batch 2 was Opus, by the maintainer's routing of 2026-12-07 (:118: Fable only for design and plan reviews and each batch's whole-branch final); Fable made the final whole-branch review, and Opus its two scoped re-reviews.

**Task 2.2** — review: Spec ❌, Changes requested (`W/task-2.2-review.md`; :223): **C1**, a held `nav-config` run splitting a multi-line value so a tag went live at MkDocs's load; **I1** under `profile` nothing confined the run to the list; **I2** the run not held to one entry; **I3** non-YAML added lines untested; **M1–M5** (the spaced token, the comma exception, two quadratic costs, four guards unpinned); **N1–N6**. Ruled into one model (:224); fixed in round 1, `745d7b0c0` and `00545e2b9` (:225), and round 2, `a06bfbe3a` and `50f5512cc`, on the round-1 concerns (:226–:227).
- Re-review 1: Spec ❌, Changes requested, 0 C, 1 I, 7 M, 3 N (`W/task-2.2-rereview1.md`; :230): **I1** the Markdown tracker missed constructs; **M1–M7**; **N1–N3**. Fixed in round 3, `64b36fbfe` and `52d0819de` (:231–:233), by ruling A, the plain-summary model, and B to E.
- Re-review 2: Spec ✅, Changes requested (`W/task-2.2-rereview2.md`; :236): **M1** a held YAML write in a list a later duplicate key discards; **N1**. Fixed in round 4, `e0e0f3fe6` and `4cd3f43dd` (:237–:238).
- Re-review 3: Spec ✅, Changes requested (`W/task-2.2-rereview3.md`; :241): **M1** the `<<` merge key; **N1–N3**. Fixed in round 5, `bb76696e0` and `0d54acf0d` (:242–:243).
- Re-review 4: Spec ✅, **Approved**, one Nit (`W/task-2.2-rereview4.md`; :246), fixed by the controller in `0db4f6402` (:247).
- The rounds' concerns were each ruled: accepted as fail-closed costs, given a *Residuals* row, or carried to Task 2.3 (:221, :226, :228, :234, :239, :244).

**Task 2.3** — before its review, fix 0 (`45f71cb97`) on the implementer's concerns 5 and 6, and the controller's `dc15af921` (:251–:254). Review: Spec ❌, Needs fixes (`W/task-2.3-review.md`; :256): **I1** a navigation file proposed as `linked_from` had no single holding; **I2** FH §6.4 step 4's `cp` restored through a link (predating the task, routed in); **M3–M10**, M9 carried to Task 2.5. Fixed in round 1, `61e5a4ee8` (:258), and round 1b, `1d44c4abb`, on the implementer's concern 2, a defect (:259–:260).
- Re-review 1, Changes requested (`W/task-2.3-rereview1.md`; :262–:270): **I1–I5**, **M1–M3**, the out-of-scope §6.4 step 3 and DV:48 case ruled in, and the Task 2.5 list's gaps. Fixed in round 2, `765c1e3e3` (:272–:281).
- Re-review 2, Changes requested (`W/task-2.3-rereview2.md`; :284–:289): **Important 1**, DV's by-hand `cp` through the link; **M1–M4**; the DV:48 link case ruled in. Fixed in round 3, `62b4227ba` (:291), and the controller's `5b198af8e` (:292).
- Re-review 3, Changes requested (`W/task-2.3-rereview3.md`; :294–:298): **Important 1**, the by-hand `cp` onto a directory or a hard link; **M1–M3**; the FIFO hang ruled in with a read sweep. Fixed in round 4 by a fresh Opus implementer, `c5375228c` (:300–:301).
- Re-review 4, Changes requested (`W/task-2.3-rereview4.md`; :304): **I1** the DW page read unguarded in Phases 6–8; **M2** FH:190 not naming the link. Fixed in round 5, `47cb92eb9` (:306–:311); its concern 2, DV's page hold, a defect, fixed by the controller in `0d9eded6e` (:315–:321).
- Re-review 5, the final one: 0 Important, 3 Minor (`W/task-2.3-rereview5.md`; :322–:325), fixed by the controller in `0d6c03fef` (:326). Its check of that commit: approved, one Minor and a nit (:327), fixed by the controller in `a54070db1` (:328).
- Left as ruled: fix 5's concern 3 accepted, and the `BACKLOG_EDIT` conditionals left as they are (:326, :333).

**Task 2.4** — before its review, the implementer's concern 3, a defect, fixed by the controller in `a22330a16` (:340). Review: Spec ✅, Needs fixes (`W/task-2.4-review.md`; :345–:348): **I1** literal invisible characters in the filter's regex; **I2** free text passing the filter; **M1–M6**, plus the controller's **M7**. Fixed in round 1, `86e280005` (:350).
- Re-review 1 (`W/task-2.4-rereview1.md`; :354): **N1–N3** and the out-of-scope **O1** (argv decoded by the locale, failing open) and **O2** (a per-clone Sources line). Fixed in round 2, `f42944b99` (:357); the report's concern (b), a defect, fixed by the controller in `2b104544e` (:359). The family-wide argv pattern became the lead ARGV-LOCALE (:355).
- Re-review 2 (`W/task-2.4-rereview2.md`; :362): **B1–B5**, Minor wording, and two out-of-scope notes. Fixed by the controller in `bb368c9e0` (:363).
- Concern 5 became the lead SELF-GROUND-DV-DC (:342).

**Task 2.5** — before its review, the report's observation that BF:70 was false, fixed by the controller in `8c57d811d` (:370). Review: Needs fixes (`W/task-2.5-review.md`; :373): **I1** *Limits* told the user to add the entry by hand where a refusal ends the unit; **I2** BKR:15's "the one reading"; **M1–M8**. Fixed in round 1, `5fab408de` (:376), with DW:371's tail and the DW:341 clause.
- Re-review 1 (`W/task-2.5-rereview1.md`; :379): **N1–N4** and one out-of-scope note. Fixed by the controller in `aeb44c366` (:380).

**Task 2.6** — review: Needs fixes (`W/task-2.6-review.md`; :389): **I1** CL:16's "no CI workflow … is ever one" was false; Minors on CL:10, :16, :17, :26, TF's ARGV-LOCALE and DOTSLASH entries, TF :361–:363, and the commit body's census rows; three out-of-scope notes (DW:203, BL's docstring, the page). Fixed in round 1, `087316820` (:392), the executed list gaining 18 names and one case; the report's page :169 finding, a defect, fixed by the controller in `a5fe19815` (:394).
- Re-review 1 (`W/task-2.6-rereview1.md`; :396): **N1** (Important) the filter row's remedy made each file a profile candidate ending every run `changed`; **N2–N9**; concern 4 relabelled NO-PLACEMENT-TARGET; four out-of-scope items. Fixed in round 2, `c44f8de03` (:399).
- Re-review 2 (`W/task-2.6-rereview2.md`; :401): **B1–B4**, Minor wording. Fixed by the controller in `ebe412fe8` (:402).

**Task 2.7, the close** — its own two findings (`W/task-2.7-report.md`, section 11), fixed in `866325099`: Departures :240's refused-write tail without a dated line, and `nav-test`'s docstring saying "all three rows' forms" (V11). The controller verified the diff (:405).

**The final review** (Fable, `0b7dbbb19..29db612cf`): **Ready to merge: With fixes**, 0 Critical (`W/final2-review.md`; :410). Ruled at :411; fixed in `024153e94` unless said:
- **I1**: DW:371's tail told the user to put the copy back through the link, hard link or non-regular file §6.4 refused.
- **M1**: BL's `edit` docstring restored unconditionally (V11's M1 row).
- **M2**: FH §6.4 step 3 tested `unfinished` but not `.dev-workflows` (V11; section 6's trace).
- **M3**: a held JSON write could leave `sidebars.json` unparseable — in code: `nav-test` gives `form`, `nav-added` `changed` (section 6).
- **M4**: a profile JSON file of object entries passed `nav-test` and always ended `changed` — accepted as a limit, then, after concern 3, worded as "no target" across both rows (*Residuals* :974).
- **M5**: CL:30 overclaimed five pages. **M6**: to-test:373 expected what the verb refuses. **M8**: design :978 against its row.
- **N1–N4**: `shown()`'s missing `'` pre-check (section 6), DW:205, the `/docs-profile` page :52, DW:371's "no longer".
- **M7**: `W/pr-body-b2.md` stale after the second merge — **the controller's, after the wave** (:411). The PR text is not in the tree. At this record's writing that file was last written at 07:49:14 UTC on 2026-12-10, before the merge `29db612cf` (07:49:22 UTC) and the final review, and still reads `selftest: 255 passed` (:198); so M7 is open, pending the controller.
- The fix wave's concerns (:413): 1 and 4 accepted; **3, a defect** (a JSON file whose siblings stand only inside objects passed `nav-test` and ended every run `changed`), fixed in `77ed1e3b4` (:415); 2 given a *Residuals* row (:975) and a TF bullet.
- **Final re-review 1** (Opus, `29db612cf..77ed1e3b4`): every finding addressed; **B1–B3**, Minor wording; **OOS 1**, a file within one entry of the 256 KiB cap refused on every run, a defect (`W/final2-rereview1.md`; :418). B1–B3 fixed by the controller in `251e0bbaf`; OOS 1 in code, `65e4e761e`, `NAV_ENTRY_ROOM` (:419–:421).
- **Final re-review 2** (Opus, `77ed1e3b4..65e4e761e`): B1–B3 and OOS 1 addressed; **N1–N4**, Minor; the plan's 256 KiB out of scope (`W/final2-rereview2.md`; :424). Fixed by the controller in `3c546e71c` (:425); the plan's wording is section 5's.

**Every finding listed is fixed in the commit named, accepted by the ruling named or as a residual (section 10), or logged as a lead (section 11).** The one exception is the final review's M7, open at this writing (above).

## 9. The full CI list

- **V13. Every `run:` step of `.github/workflows/validate-catalog.yml`, in order — all 40, under `set -o pipefail`.**
  - **The command**: `$T/chain.sh`, the controller's `…/scratchpad/t23/chain.sh` with its directory variable alone changed to `$T` (`diff` shows that one line). It runs `$T/ci-steps-wt.sh`, steps 1 to 12 and 16 to 40, in the worktree, and `$T/ci-steps-mm.sh`, the mermaid steps 13 to 15, on a `git archive HEAD` copy (V15); each step's `run:` body is a block of its own, `( set -e -o pipefail … ) || { echo "STEP <n> FAILED"; exit 1; }`, run by `bash -o pipefail`, so a failing step ends its script and names itself. Then `ASSERT_PUBLISHED=1 ./scripts/check-docs.sh --root .` (V14). It exports `PYTHONDONTWRITEBYTECODE=1`, `SSH_ASKPASS_REQUIRE=never`, `GIT_TERMINAL_PROMPT=0` and an empty `GIT_ASKPASS`, unsets `DISPLAY` and `WAYLAND_DISPLAY`, and loads nvm.
  - **Checked before it ran**: `$T/tools/ciextract.py .github/workflows/validate-catalog.yml $T/ci-steps-wt.sh $T/ci-steps-mm.sh` takes each `run:` value from the workflow's own lines, dedenting a block scalar's deeper lines, and compares it with the block of the same number: **40 steps and 40 blocks, numbered 1 to 40, 0 differences**; 13, 14 and 15 are the mermaid script's. The workflow is the same at the merge base, at HEAD and at `origin/main` (`git diff --stat` prints nothing for `.github`).
  - **How it ran**: the runner set no `ASSERT_PUBLISHED`, as a branch push leaves it empty; V14 arms it.
  - **When**: 12:23:25 to 13:19:35 UTC, at `3c546e71c`. HEAD was the same at the end, and `git status --short` was empty. This record was written in a scratch copy and copied into the worktree only after the run.
  - **Expected**: every step exits 0, as the plan's *Gates* asks (:163–:175): `validate-catalog` prints 0 and 0; `check-questions` 40; `key-discovery` 77/77; `backlog-lines` 260 (V10).
  - **Result: `WORKTREE STEPS EXIT=0`, `MERMAID STEPS EXIT=0`, `CHAIN EXIT=0`**, and no `STEP <n> FAILED` line in either log (`command grep -c FAILED` counts 0 in each). Each step's last line, as printed (`$T/tools/steps.py` over the two logs):

  | # | Step | Its last line |
  |---|---|---|
  | 1 | Self-test the catalog validator | `SELFTEST PASS` |
  | 2 | Validate manifests and catalog | `0 error(s), 0 warning(s) across 1 repo(s).` |
  | 3 | Self-test the requirement-ID gate | `SELFTEST PASS` |
  | 4 | Check requirement-ID grammar | `PASS: no dash-form requirement IDs under .` |
  | 5 | Check the spec-ID census against its baseline | `PASS: the spec-ID census under . equals scripts/spec-id-baseline.txt` |
  | 6 | Self-test the docs gate | `SELFTEST PASS` |
  | 7 | Check docs against the plugin tree | `PASS: docs are consistent with the plugin(s) under` the seven plugins |
  | 8 | Self-test the reference-parts gate | `SELFTEST PASS` |
  | 9 | Check the split references, the entry-point files and their generated files | `reference-parts check-parts: PASS -- 4 split reference(s), 3 entry file(s), 36 generated file(s) fresh` |
  | 10 | Check the callers of the split references and the entry-point files | `reference-parts check-citations: PASS -- 4 split reference(s)` |
  | 11 | Check every asking command loads the question rules first | `reference-parts check-questions: PASS -- 40 command(s) load the question rules before their first question` |
  | 12 | Check every resolving command runs branch-check | `reference-parts check-branch-check: PASS -- 24 command(s) run branch-check` |
  | 13 | Install the mermaid gate's pinned parser | `added 152 packages in 2s` |
  | 14 | Self-test the mermaid gate | `SELFTEST PASS` |
  | 15 | Check every mermaid diagram parses | `PASS: all 53 mermaid blocks in 1326 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)` |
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
  | 30 | Self-test the key discovery | `selftest: 77/77 passed` |
  | 31 | Self-test the backlog line reader | `selftest: 260 passed` |
  | 32 | Self-test the bounded run | `SELFTEST PASS (23 cases, 0 failed)` |
  | 33 | Self-test the document lineage script | `selftest: 71 passed` |
  | 34 | Self-test the tree snapshot | `PASS` |
  | 35 | Self-test the run folder | `PASS writer-redo` |
  | 36 | Self-test the status line's plan usage | `statusline selftest: 19 passed, 0 failed` |
  | 37 | Every plugin's copied scripts are the same | no output, so no `::error` line |
  | 38 | Self-test the session branch | `session-branch selftest: PASS` |
  | 39 | Self-test the specs-repo git primitives | `specs-git selftest: PASS (1715 checks)` |
  | 40 | Check the specs-git mutants are not stale | `mutants: 115 checked, 0 stale` |

  - **The other lines**: step 2 also prints `=== <the worktree>` and `OK`; step 7 prints check 9's two "not applicable" notes (`guideline-reviewers`, `prose-style`). The mermaid copy's `git add` printed git's CRLF warning for three `dev-workflows` reference files, which the batch does not touch. The chain ran no per-step clock, so this record gives no step times.
  - **Against the close's run** (`W/task-2.7-report.md`, section 8, at `866325099`): steps 2, 11, 39 and 40 print as there (0 warnings, 40, 1,715, 115). Step 31 prints 260 where it printed 255 (V10), and step 15 parses 1,326 tracked markdown files where it parsed 1,323: the merge `29db612cf` brought exactly three, LB10's plan, design and verification record (`git diff --name-status --diff-filter=AD 866325099 3c546e71c -- '*.md'`). Step 23 prints 24/24 where batch 1's record gave 20/20; batch 2 does not touch that script (V4), so the figure is `main`'s.
- **V14. The docs check armed as a push to `main` arms it.** Command: `ASSERT_PUBLISHED=1 ./scripts/check-docs.sh --root .`, the chain's last step, at `3c546e71c`. Expected: PASS, check 18 finding no `— Unreleased` section (V7). Result: **`AP EXIT=0`**, `PASS: docs are consistent with the plugin(s) under` the seven plugins, its other lines check 9's two notes.
- **V15. The mermaid gate on a `git archive HEAD` copy.** The chain's own steps: `git archive HEAD | tar -x` into `mktemp -d $T/arch.XXXX`; there `git init -q && git -c core.excludesFile=/dev/null add -f -A`, which put 1,488 paths in `git ls-files`; then steps 13 to 15 as above, after nvm. Result: `SELFTEST PASS`, then `PASS: all 53 mermaid blocks in 1326 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)`, **`MERMAID STEPS EXIT=0`**. The copy, `$T/arch.abak`, was removed afterwards. This record holds no mermaid block.
- **V16. `claude plugin validate plugins/docs-workflows`.** Not a CI step: the plan's local pre-flight (:152), run here on the one plugin released. Result: **`✔ Validation passed`**, exit 0. It lists one plugin-directory warning, `ICON_MISSING` (no icon), and one piece of advice, a README with no install line; both say they do not change the verdict, and neither is batch 2's.

**The printed EXITs at `3c546e71c`, as printed:** `WORKTREE STEPS EXIT=0`, `MERMAID STEPS EXIT=0`, `AP EXIT=0`, `CHAIN EXIT=0`, and `chain.sh` itself exited 0. Step 31's `ok` line for each of the 24 new names stands once (V10).

## 10. The accepted residuals

Statements, checked against the tree. **Fifteen design *Residuals* rows** are batch 2's (:970–:984, `git diff 814930bce HEAD -- <the design>`), and **TF's *Accepted — known, not to fix* gained fifteen bullets**, TF:354–:368, one per row, in the rows' order (`git diff 0b7dbbb19 HEAD -- docs/superpowers/to-fix.md`, its `+- **` lines). Fourteen are NO-PLACEMENT-TARGET's and one DOCS-WRITE-DOCPATHS'; each bullet ends `` `docs-workflows` 1.52.0``. The two entries they narrow are gone from TF: `^- **NO-PLACEMENT-TARGET — ` and `^- **DOCS-WRITE-DOCPATHS — ` count 1 each at the merge base and 0 at HEAD, and the four lead entries count 0 and 4 (`git show <ref>:docs/superpowers/to-fix.md | command grep -c`; section 11).

**Agreement, design against TF** (`$T/tools/resid.py`, then a containment test per row): each row's *Residual* cell stands in its bullet verbatim, save two whose citation is spelled out in TF — :972's "BR §3" as "`backlog-run.md` §3", and :975's "F4-D3 test 3" as "the design's F4-D3 test 3". Each row's *Its observable sign* cell, its trailing parenthetical naming the accepting ruling left aside, stands in its bullet verbatim — "FH §6.4" spelled out at :983 — save :976's last sentence, where the row says a file not strict UTF-8 "fails `nav-test`'s `form` at the consent first" and TF:360 says it "is refused before that, at the consent, as not UTF-8 text (`form`)": the same claim in other words. Each bullet names its accepting decision or ruling where the row's parenthetical does.

**Agreement with CL's *Known limits* (CL:40–:52, 13 bullets) and the page's *Limits* (:161–:173, 13 bullets)**, read here, by subject:

| Design row | TF | CL | The page |
|---|---|---|---|
| :970 navigation in code, frontmatter or a directory listing | :354 | :40 | :161 |
| :971 a `SUMMARY.md` a GitBook configuration renames | :355 | :41 | :162 |
| :972 an entry written percent-encoded | :356 | :43 | :164 |
| :973 a title-keyed file under `profile` | :357 | :44 | :165 |
| :974 a JSON file whose entries are objects, or whose lists are on one line | :358 | :45 | :166 |
| :975 a JSON file a strict reader cannot read whole | :359 | :46 | :167 |
| :976 a YAML file holding a line the reading cannot bound | :360 | :47 | :168 |
| :977 a YAML key twice in one mapping, or one the reading cannot read | :361 | :47 | :168 |
| :978 a Markdown file that is not a plain summary | :362 | :48 | :169 |
| :979 a TOML file | :363 | :49 | :170 |
| :980 an edit that must restructure a line (MD3) | :364 | :42, and CL:20's "The cost" | :163, by its class |
| :981 a build config's `nav:` block the reading cannot read | :365 | :47 | :168 |
| :982 a file naming pages by a path from its own folder | :366 | :50 | :171 |
| :983 what a writing agent leaves in the way (FH §6.4) | :367 | :51 | :172 |
| :984 the filter leaves out files, not words about them | :368 | :52 | :173 |

Each of the 15 has its counterpart in all four places, and no bullet of CL's *Known limits* or the page's *Limits* in batch 2's block lacks a row. Three rows share CL:47 and the page :168, which name each case. **One observation, not a defect:** row :980's case, a scalar entry turned into a nested list or an empty `[]` filled, is named in CL (:20, *The cost*) and TF, but the page names it only by its class, at :163 ("Each navigation file … takes exactly one [entry] … anything else ends the unit uncommitted … first changing the file where the refusal came from the file's own form"); `command grep -c restructure` on the page prints 0. CL:38's "the `/docs-write` page's *Limits* states it" holds by that class sentence.

## 11. Leads logged for the program's full review

Named here and out of this batch's scope; none is a finding against this batch's code.

- **The four TF entries** the batch's reviews left, each logged by a ruling rather than fixed in the batch (TF:233's second sentence), under *From DOC-D-G1*:
  - **DOTSLASH-CONTENT-ROOT** (TF:260): a content root written with a `.` or an empty segment, as `./docs/`, admits no page path — from Task 2.3's concern 7 (`W/progress.md`:251).
  - **SELF-GROUND-DV-DC** (TF:265): `/docs-verify` and `/docs-capture` read the documentation repository as a code clone with no filter — Task 2.4's concern 5 (:342).
  - **ARGV-LOCALE** (TF:270): an inline `python3 -I -c` program decodes an argument by the locale's codec — Task 2.4's re-review 1, O1 (:355), its programs listed in `W/task-2.4-fix2-report.md` §7.
  - **KD-CODE-FORMS** (TF:275): KD §1 lacks the code forms DW names — Task 2.3's fix 1, concern 3 (:259).
- **`code-scanner`'s fetch, pull and `set-head` lack BR §4's no-prompt settings, and its pull has no cap** (batch 1's ledger, :114).
- **`git status` without `--no-optional-locks` rewrites `.git/index`**, family-wide (batch 1's ledger, :126).
- **BSD `find`'s `-prune -links +n`**, which FH §6.4 step 4 reads, was measured on GNU `find` alone (Task 2.3's rulings, :282, :292).

## After this record was written

The full CI list ran again on the commit that adds this record — the 40 `run:` steps, mermaid on a `git archive HEAD` copy, and `ASSERT_PUBLISHED=1 ./scripts/check-docs.sh --root .` — by the same `chain.sh`. Its result is not written here, since writing it would change the file the gates read; it is reported with the commit.

## What was not verified

- **Batch 1's per-task traces of Phase 1** (Tasks 1.5 to 1.7's T-B4 to T-B15 and T-K1 to T-K9) were not re-run: no Phase 1 of DW, DV or DC changed, and `moved` is unchanged (section 6). **T-WALK** has no harness. The prose walks of T-B1 to T-B3 were not re-run; their CLI part was.
- **No live agent ran a command's prose.** Every trace runs the real scripts, the programs extracted from the tree, or the git calls in the prose's order, with the orchestrator's reading simulated.
- **Task 2.1's figures** are the measurement file's; nothing was searched or read on GitHub for this record.
- **The reviews' verdicts and finding lists** are their files' and the ledger's (section 8).
- **`documentation_paths`'s 56 sites outside history** were counted, not read; Task 2.7 read every one outside DW and PS. Refinement 3's exclusivity probe was not run for this record.
- **The `docs-workflows` description** was measured (896, unchanged), not re-read against the batch (V9).
- **The live check** batch 2 adds to `docs/superpowers/to-test-on-real-project.md` (:369) has not been run; it is the maintainer's manual list.
- **The full CI list in section 9 ran at `3c546e71c`, before this record existed.** The record's commit changes this one markdown file, which holds no mermaid block; the run after the commit is reported with it.
- **This record was not reviewed** before it was committed.
