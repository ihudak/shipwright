# DOC-D-G1 to-fix, batch 3 — the *What's new* page — verification record

**Plan:** `docs/superpowers/plans/2026-12-06-doc-d-g1-to-fix.md`, re-anchored at `9170806c1` by the batch's amendment (`bd9c826c4`, `25c6e8a9c`, `940c4e786`) and amended since by the tasks' own dated notes: 32 of the branch's commits touch it (`git log --format=%h 9170806c1..HEAD -- <the plan>`), `+402 −185`, 24 of the added lines carrying an `Amended 2026-12-1…` note. Its sections at HEAD: *Gates* (:147), *Traces* (:188), *Release* (:208), *The sweep* (:218, batch 3's rows :231–:236), *Exact copy* (:356, batch 3's block re-anchored from :476), and batch 3, Tasks 3.1 to 3.10 (:1367–:1635). **Design:** `docs/superpowers/specs/2026-12-06-doc-d-g1-to-fix-design.md`, revision 4, approved by the maintainer on 2026-12-06. Batch 3 added 37 lines opening `*Amended` (27 dated 2026-12-10, 6 dated 2026-12-11, 4 dated 2026-12-12), reworded one *Departures* row (:198, CM:33's, MD5) and added one *Residuals* row (:1050, WHATSNEW-WRITE) (`git diff 9170806c1 HEAD -- <the design>`, `+142 −49`). **Release:** `docs-workflows` 1.53.0, `workflows-core` 1.110.2 and `product-workflows` 3.99.5, each section dated 2026-12-12. **Branch:** `feat/doc-d-g1-to-fix-b3`, cut from `main` at `9170806c1` (batch 2's merge; `W/progress.md`:437). `origin/main` was merged in four times:
- `1f65a02bb`, at `3b4dbf526` (#267, B77: `workflows-core` 1.109.20), after Task 3.7 (:540);
- `4642703c4`, at `b1287f878` (#268, TAIL-G1 batch 1: `workflows-core` 1.110.0), after Task 3.8 and the close (:561–:565);
- `dd52911af`, at `77c8145fc` (#269, TAIL-G1 batch 1's record, documentation only), as Task 3.9b's first commit (:577);
- `081155077`, at `8f9de219c` (#270, B78: `workflows-core` 1.110.1, `dev-workflows` 4.72.19, `product-workflows` 3.99.4), after the final fix wave's part 2 (:605).

**Measured at `4f08cfc73`**, the head at dispatch, against its merge base with `origin/main`, `8f9de219c`. That is after the Fable whole-branch final review, its fix wave in four parts (`f71ba442a`, `4eed06f5e`, `c381ad6dd`, `f276c0fe1`), the merge of #270 and its renumbering (`081155077`, `ccf3bc0cf`), the controller's commits (`c302ad088`, `50f848d33`, `b3b42b2de`, `4f08cfc73`) and the scoped re-review's three rounds. `origin/main` has not moved since (V2).

`W` below is the SDD folder `.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/`. It is git-ignored and is not part of the tree, so its files are cited by name. Short names: BL `plugins/docs-workflows/scripts/backlog-lines.py`; KD `plugins/docs-workflows/scripts/key-discovery.py`; DW, DV, DC, AUD and RN the `/docs-write`, `/docs-verify`, `/docs-capture`, `/docs-audit` and `/release-notes` command files; BR `references/docs-iteration/backlog-run.md`; RNT `references/release-note-types.md`; UB `references/docs-iteration/unit-brief.md`; FH `references/finish-and-handoff.md`; ST `references/docs-workflow/scaffold-tree.md`; PH `plugins/workflows-core/references/phase-handoff.md`; BKR, BKM and BKM-2 `.claude/rules/docs-workflows-backlog.md`, `-backlog-map.md` and `-backlog-map-2.md`; "the coupling file" and "-history-11" `.claude/rules/plugin-updates-coupling.md` and `.claude/rules/plugin-updates-coupling-history-11.md`; CL `plugins/docs-workflows/CHANGELOG.md`; TF `docs/superpowers/to-fix.md`; "the page" the `/docs-write` page, `plugins/docs-workflows/docs/commands/docs-write.md`.

**Where each figure comes from.** Sections 1 to 4, 6, 7 and 9 were measured on this tree on 2026-12-12, each by the command beside it, and **the traces of section 6 were re-run or written for this record**, at `4f08cfc73`. Sections 5, 8, 10 and 11 state the plan, the reports, the reviews and the ledger in `W`, each cited by file and line, each checked against the tree where a sentence says so. Where a measured value and a report's value differ, the sentence says so.

## Where and how it was measured

- **The machine.** 12 cores (`nproc`), Linux 6.18.67, git 2.56.1, Python 3.15.2, and Node 26.14.0 with npm 11.21.3, loaded through nvm (`export NVM_DIR="$HOME/.config/nvm"; . "$NVM_DIR/nvm.sh"`). Claude Code 2.1.346 for `claude plugin validate`. markdown-it-py 4.3.0, a copy outside the repository, for section 6's comparisons.
- **Where.** Every command ran from the worktree root unless it says otherwise. Python ran as `python3 -I`, with `-B` for every harness and `PYTHONDONTWRITEBYTECODE=1` for the scripts the tree ships; no `__pycache__` was left in the worktree or the archives (`find … -name __pycache__` prints nothing). Counts over a tree read git's own objects (`git ls-tree -r`, `git cat-file --batch`, `git show <ref>:<path>`) at the ref named, so they are independent of the working tree. No subagent and no `claude -p` ran. Nothing was pushed or merged.
- **The remote.** The one call that reached a remote was `env -u DISPLAY -u WAYLAND_DISPLAY SSH_ASKPASS_REQUIRE=never GIT_TERMINAL_PROMPT=0 GIT_ASKPASS= git -c credential.interactive=false fetch origin`, from 04:28:11 to 04:28:13 UTC; it exited 0. Every trace's remote was a `file://` bare repository under the scratch directory, run under the same environment with an empty `HOME` and `GIT_CONFIG_NOSYSTEM=1`.
- **Scratch.** `$T` is `…/scratchpad/t310`, outside the repository. It holds:
  - `tools/`: `v6.py` (V6), `sizes.py` (V9), `cases.py` and `splice.py` (V10), `sweep.py` with its literal list `lits.json` (211 literals, built by `mklits.py`) and `attr.py` (V11), `gitg1.py` (V5), `exact2.py` (section 7), `rd.py`, `html.py`, `crlf.py`, `failclosed.py`, `fileorder.sh` and `probe.py` (section 6), `ciext.py` (V13);
  - `tr/`: each trace's output, and `tr/progs/`, DW's four inline programs that read `release-drafts`' and `release-page`'s prints and the page (Phase 1's, Phase 5's body and page programs, and *The page's own test*), each extracted from HEAD's DW by its anchor;
  - `st/`: the self-tests' and `claude plugin validate`'s outputs;
  - `head/` and `base/`: `git archive`s of `plugins/docs-workflows` and `plugins/workflows-core` at `4f08cfc73` and `9170806c1`;
  - `chain.sh`, `ci-steps-wt.sh` and `ci-steps-mm.sh` (V13), with the first run's logs in `run1/`.

## 1. The tree

- **V1. The branch, the head, a clean tree.** Commands: `git branch --show-current`, `git rev-parse HEAD`, `git status --short`. Expected: `feat/doc-d-g1-to-fix-b3`, `4f08cfc73`, nothing. Result: `feat/doc-d-g1-to-fix-b3`; `4f08cfc73bf7404ad078702e1364703ea7bf0b55`; nothing, before the CI run (V13) and after it.
- **V2. `main`: the merge base, and nothing since.** Commands: the fetch above, then `git rev-parse origin/main`, `git merge-base HEAD origin/main`, `git merge-base --is-ancestor`, `git rev-list --count HEAD..origin/main`, and `git show origin/main:<each plugin.json>` and `:.claude-plugin/marketplace.json`. Result:
  - `origin/main` is **`8f9de219cab5175ae346cf314c538e7341832270`**, the commit `081155077` merged (its second parent), and it is the merge base; `git merge-base --is-ancestor 8f9de219c HEAD` exits 0, and **`HEAD..origin/main` counts 0**.
  - On `main`, `docs-workflows` is 1.52.0, `workflows-core` 1.110.1 and `product-workflows` 3.99.4, in `plugin.json` and the catalog alike, **so 1.53.0, 1.110.2 and 3.99.5 are free on `main`**. Open pull requests were not read (*What was not verified*).
- **V3. The commits on top of `main`.** Commands: `git rev-list --count 8f9de219c..HEAD`, the same with `--first-parent` and `--merges`; `git rev-list --first-parent --reverse 8f9de219c..HEAD`, compared in order with the ledger's list. Result: **51 commits, all 51 on the first-parent chain, 4 of them merges**, each the one the ledger names (`W/progress.md`), in this order:
  - the amendment, 3: `bd9c826c4`, `25c6e8a9c`, `940c4e786` (:437–:453);
  - Task 3.1, 5: `3193f8161`, `3dd34f757`, `fe653585d`, `367f9bec0`, `32c48a8d3` (:454–:469);
  - Task 3.2, 4: `776c57550`, `793875a80`, `4ec9527d7`, `53937d56d` (:470–:481);
  - Task 3.3, 5: `9d64c4fb9`, `ed4045005`, `fabe7587c`, `aee4d3618`, `81d5d3e0a` (:482–:498);
  - Task 3.4, 3: `7c80fdaff`, `ab5aaed07`, `855903946` (:499–:510);
  - Task 3.5, 3: `918605267`, `aab573661`, `b4171ac57` (:511–:522);
  - Task 3.6, 2: `a23cc12df`, `8ddb7b7e8` (:523–:527);
  - Task 3.7, 3: `8281d17ab`, `7a51e51c3`, `d7600b551` (:528–:539);
  - the merge `1f65a02bb` (:540);
  - Task 3.8, 3: `538bc82a1`, `d857f08db`, `321b25227` (:541–:558);
  - the merge `4642703c4` and its re-derivation, 5: `4642703c4`, `93ead2672`, `f30aba2a3`, `2dc565d98`, `b02553042` (:561–:572);
  - Task 3.9b, 4: the merge `dd52911af`, `26a8a2bd1`, `6c862341e`, `9c61f874f` (:569–:589);
  - the final fix wave, parts 1 and 2, and the controller's OUTLINE-CONTAINERS entry, 3: `f71ba442a`, `4eed06f5e`, `c302ad088` (:598–:602);
  - the merge `081155077` and its follow-ups, 3: `081155077`, `ccf3bc0cf`, `50f848d33` (:603–:606);
  - parts 3 and 4 and the controller's two commits, 4: `c381ad6dd`, `f276c0fe1`, `b3b42b2de`, `4f08cfc73` (:612–:620).

  3 + 5 + 4 + 5 + 3 + 3 + 2 + 3 + 1 + 3 + 5 + 4 + 3 + 3 + 4 = 51. Task 3.9, the close, made no commit (:559–:562). Counting the merged `main` commits, `9170806c1..HEAD` holds 104.
- **V4. The files.** Commands: `git diff --stat 8f9de219c HEAD | tail -1`, `--name-status` and `--numstat`, grouped by area. Result:
  - **`69 files changed, 3895 insertions(+), 526 deletions(-)`**, all 69 modified, none added or deleted. This record makes 70.
  - 43 under `plugins/docs-workflows/` (`+3,233 −236`). BL is `+2,725 −91`, KD `+1 −1`. The commands: DW `+268 −39`, `document.md` `+11 −9`, AUD `+6 −6`, DV `+5 −3`, DC `+4 −2`, RN and `docs-brand.md` `+3 −3` each, `docs-init.md` `+1 −1`. The references: UB `+46 −8`, BR `+14 −5`, `frontmatter-guidelines.md` `+9 −3`, ST `+6 −6`, RNT `+2`, `handoff/docs-auditor.md` `+2`, `gate-ledger.md` `+2 −2`, and FH, `coverage-model.md` and `evidence-contract.md` `+1 −1` each. The agents `doc-location-finder`, `docs-auditor` and `ia-planner`, `+1 −1` each; the skill `docs-frontmatter` `+5 −1`. The pages: the page `+29 −19`, `docs-workflow.md` `+10 −6`, `reference/references.md` `+3 −3`, the `/docs-audit` page `+3 −3`, `reference/agents.md` `+2`, the `/document`, `/release-notes` and `roles-and-phases.md` pages `+2 −2` each, `workflow.md` `+1`, and seven more `+1 −1` each. Then CL `+50`, `README.md` `+2 −2` and `plugin.json` `+1 −1`.
  - 5 under `plugins/product-workflows/` (`+27 −15`): `brd-intake.md` `+6 −6`, `create-prd.md` and `idea.md` `+4 −4` each, its CHANGELOG `+12`, `plugin.json` `+1 −1`.
  - 5 under `plugins/workflows-core/` (`+18 −4`): PH `+2 −2`, `reference-parts/phase-handoff/handoff-to-main.md` `+1 −1`, `docs/family-map.md` `+1`, its CHANGELOG `+13`, `plugin.json` `+1 −1`.
  - 8 rules files (`+27 −22`): BKR `+6 −7`, BKM `+3 −3`, BKM-2 `+7 −3`, `docs-workflows.md` `+1 −1`, the coupling file `+5 −4`, -history-11 `+3 −2`, `plugin-updates.md` `+1 −1`, `release-notes.md` `+1 −1`.
  - `docs/maintainers/rationale.md` `+2 −2`.
  - 6 under `docs/superpowers/` (`+585 −244`): the plan `+402 −185`, the design `+142 −49`, the DOC-D-G1 docs-iteration design `+8`, TF `+24 −7`, `to-test-on-real-project.md` `+6`, the feature-gaps review `+3 −3`.
  - `.claude-plugin/marketplace.json` `+3 −3`, the three versions.

  43 + 5 + 5 + 8 + 1 + 6 + 1 = 69. Nothing under `.github/` or `scripts/`, and not `CLAUDE.md`, changed (`git diff --stat 8f9de219c HEAD -- .github scripts CLAUDE.md` prints nothing).
- **V5. The GIT-G1 audit against `main`.** Commands: `git diff --stat 8f9de219c HEAD -- plugins/workflows-core/references/phase-handoff.md plugins/workflows-core/reference-parts/phase-handoff plugins/workflows-core/references/specs-repo-git.md .claude/rules/workflows-core-git.md`; `$T/tools/gitg1.py`, which takes each of *Exact copy*'s edits 1 to 4 and checks, at `8f9de219c` and HEAD, that its Before stands once on `main` and not at HEAD, its After once at HEAD, and that `main`'s line with Before replaced by After is HEAD's line byte for byte; and every changed command line that names `commit-artifacts`, `specs-preflight`, `handoff-to-main`, `require-on-main` or `branch-check`, attributed with `git blame -L` and `git log -L`. Expected: edits 1 to 4 and the regenerated part (Task 3.9, Step 4), plus the truth edits the rulings named. Result:
  - Of the GIT-G1 files, only PH (two lines) and `handoff-to-main.md` (one) changed: `2 files changed, 3 insertions(+), 3 deletions(-)`. `gitg1.py`: for each of edits 1 to 4, Before counts 1 on `main` and 0 at HEAD, After 1 at HEAD, and the replaced `main` line equals HEAD's, in PH, RN and `handoff-to-main.md` alike.
  - **The edits, by line and commit:**

  | Site | Commit | What it is |
  |---|---|---|
  | PH:488, §4.0's register row for `release-notes.md` | `a23cc12df` | edit 1, approved by name |
  | PH:451, §4.0's class table, its *advisory* row | `a23cc12df` | edit 4, a truth edit |
  | `handoff-to-main.md`:243 | `a23cc12df` | edit 4's row, regenerated |
  | RN:786 | `a23cc12df` | edit 3, a truth edit |
  | RN:791 | `a23cc12df`, then `8ddb7b7e8` | edit 2, approved; its clause a truth edit (:526) |
  | AUD:18, *Ending early*: the run-flag strip's two stops join its list, which names `commit-artifacts` | `26a8a2bd1` | a truth edit (Task 3.9b, bug 3) |
  | AUD:444, the invariant: the runs that end before it | `26a8a2bd1` | a truth edit (bug 3) |
  | `document.md`:60, *Ending early* in *Mode detection*: a run-flag stop joins its list | `26a8a2bd1` | a truth edit (bug 4) |
  | RN:33, *Ending early*: Phase 0's run-flag stops join the stops before the preflight | `26a8a2bd1` | a truth edit (bug 4) |
  | `document.md`:1823, an invariant on the preflight and `commit-artifacts` | `6c862341e`, then `9c61f874f` | a truth edit (the review's optional item; re-review N1) |
  | `document.md`:2291, Mode B's copy of that invariant | `6c862341e` | a truth edit |

  - **The other changed command lines that name one of those tokens** are not git lines, as Task 3.9b's report found and this record re-read: DW:14, :166, :579, :586, :877; `document.md`:39, :1846, :1860, :2246; `brd-intake.md`:44, :144; `create-prd.md`:49, :168; `idea.md`:44, :52, :58; AUD:407 and `docs-brand.md`:369, :398 are tail or cost sentences.
  - None of the merges' `main` text is in this diff, since the diff is against the merge base.

## 2. The release

- **V6. The versions.** Command: `$T/tools/v6.py . HEAD 8f9de219c 9170806c1`, which reads every `plugin.json` and its `marketplace.json` entry with `git show`. Expected: *Release*, "Take the next free versions above `main` at landing" (plan :210); the renumbering the last merge ruled (plan :1603, `W/progress.md`:605). Result:

  | Plugin | HEAD `plugin.json` | HEAD marketplace | `main` `8f9de219c` | `9170806c1` |
  |---|---|---|---|---|
  | `docs-workflows` | **1.53.0** | 1.53.0 | 1.52.0 | 1.52.0 |
  | `workflows-core` | **1.110.2** | 1.110.2 | 1.110.1 | 1.109.19 |
  | `product-workflows` | **3.99.5** | 3.99.5 | 3.99.4 | 3.99.3 |
  | `dev-workflows` | 4.72.19 | 4.72.19 | 4.72.19 | 4.72.17 |
  | `security-workflows` | 0.13.15 | 0.13.15 | 0.13.15 | 0.13.15 |
  | `prose-style`, `guideline-reviewers`, `acli` | 0.8.6, 1.2.13, 0.1.5 | the same | the same | the same |

  **Three plugins are released**, the three whose files changed (V4), each its next free number above `main`; `plugin.json` equals the catalog entry for every plugin. `git diff 8f9de219c HEAD -- .claude-plugin/marketplace.json` shows the three version lines and nothing else.
- **V7. The CHANGELOG sections.** Commands: `command grep -n -m3 '^## '` of each released plugin's CHANGELOG; each file's lines before its first section joined to its rest from the second section, compared by SHA-256 with `main`'s whole file; `git grep -c '^## .*Unreleased' HEAD -- 'plugins/*/CHANGELOG.md' | wc -l`. Expected: one new section each, first, dated on landing day (plan :211); the rest byte-equal to `main`'s; no `Unreleased` heading. Result:
  - CL: `## [1.53.0] — 2026-12-12`, CL:8–57 (50 lines);
  - `workflows-core`: `## [1.110.2] — 2026-12-12`, 13 lines;
  - `product-workflows`: `## [3.99.5] — 2026-12-12`, 12 lines;
  - each file's rest hashes as `main`'s file does, and **0 `Unreleased` headings**. The date holds where the merge lands on 2026-12-12 (UTC); a later landing owes the three headings a re-dating (`W/progress.md`:606, concern 6).
- **V8. The coupling.** Commands: `git diff 8f9de219c HEAD -- '.claude/rules/plugin-updates*'`; `$T/tools/fig.py`, which re-measures every figure in -history-11:10. Expected: the two bullets of *Exact copy*'s *Coupling*, renumbered (plan :1603), and the rotation by `main`'s own practice. Result:
  - **The two bullets** stand at the coupling file :25, "Update `workflows-core` 1.110.2 with `docs-workflows` 1.53.0", and :26, "Update `docs-workflows` to 1.53.0 on every machine that runs `/docs-workflows:docs-audit` …", after `main`'s 1.110.1 bullet (:24), whose text `50f848d33` corrected (a truth edit, :606).
  - **The rotation**: the bullet for `workflows-core` 1.109.12 left the coupling file for -history-11, byte-equal to `main`'s; -history-11's heading reads `(continued, 1.109.10 to 1.109.12)`, and `plugin-updates.md`'s pointer "up to `workflows-core` 1.109.12". `plugin-updates.md`'s "Read all twelve" and the coupling file's "all eleven" count the coupling file with its eleven history files, which `ls .claude/rules/plugin-updates-coupling*.md` lists, 12 at HEAD.
  - **The figures in -history-11:10**, each reproduced: 20,865 (`main`'s, from `2dc565d98`); 20,821; 21,457 and 21,522 (the 1.110.1 bullet at 2,145 and 2,210 characters); 20,184 (`main`'s coupling file at 18,654 plus 1,530, the two bullets' lines of 731 and 799 characters); 20,249 (with the 1.110.1 bullet as `50f848d33` left it).
- **V9. The sizes.** Command: `$T/tools/sizes.py . 9170806c1 8f9de219c HEAD`, which measures each file as `scripts/validate-catalog.py` does, `len()` of the text read as UTF-8, here from `git show <ref>:<path>`; `LC_ALL=C.UTF-8 wc -m` gives the same HEAD figures. Expected: `CLAUDE.md` at most 36,000, every rules file at most 20,000. Result:

  | File | `9170806c1` | `main` `8f9de219c` | **HEAD** |
  |---|---|---|---|
  | `CLAUDE.md` | 35,969 | 35,926 | **35,926** |
  | BKR | 19,429 | 19,429 | **18,008** |
  | BKM | 12,942 | 12,942 | **15,011** |
  | BKM-2 | 10,608 | 10,608 | **13,960** |
  | `.claude/rules/docs-workflows.md` | 19,654 | 19,654 | **19,674** |
  | the coupling file | 19,480 | 18,654 | **18,882** |
  | -history-11 | absent | 5,730 | **7,968** |
  | `.claude/rules/plugin-updates.md` | 4,374 | 4,453 | **4,453** |
  | `.claude/rules/release-notes.md` | 11,724 | 11,724 | **12,029** |

  - **`CLAUDE.md` is 35,926, 74 under its warning**, and the batch does not touch it; the 43 fewer characters since `9170806c1` are `main`'s.
  - **All 56 rules files are under 20,000** at HEAD (`git ls-tree --name-only HEAD .claude/rules/`, each measured as above). The largest is `dev-workflows-conformance.md` at 19,998, which the batch does not touch. `docs-workflows.md` is 326 under; BKR 1,992 under after the BKR move (Task 3.3, R-C1).
  - **The plugins' descriptions** are all unchanged against `main`, in `plugin.json` and the catalog alike: `docs-workflows` 896, `product-workflows` 899, `dev-workflows` 887, `security-workflows` 807, `prose-style` 676, `workflows-core` 585, `guideline-reviewers` 528, `acli` 502 — the largest 1 under `DESCRIPTION_WARN = 900`.
  - **One command's description changed**: DW's `description:` (`918605267`), from 564 characters to **598**, measured by `validate-catalog.py`'s own `frontmatter_description`, 2 under `ENTRY_DESC_WARN = 600` (validate-catalog.py:115). No agent's description changed.

## 3. The self-tests

- **V10. `backlog-lines.py`: 285 cases, 25 of them new.** Commands:
  - `PYTHONDONTWRITEBYTECODE=1 python3 -I plugins/docs-workflows/scripts/backlog-lines.py --selftest`, from 04:29:47 to 04:30:46 UTC, and again as CI's step 31 (V13);
  - the same in `$T/base`, the archive of `9170806c1`'s `plugins/docs-workflows`, as the control;
  - `command grep -o '^def case_[a-z0-9_]*'` of BL at `9170806c1` and HEAD, compared with `comm`; and, for each name only HEAD defines, `git log --reverse -S 'def case_<name>(' 9170806c1..HEAD -- <BL>` for the commit that added it.

  Expected: the plan's "283 after batch 3 (Task 3.1 adds 15, to 275; Task 3.2 adds 8, to 283)" (:175), amended to **285** (:178) by the final fix wave's two cases. Result:
  - The control: **`selftest: 260 passed`**, exit 0, 260 `ok` lines.
  - HEAD: **`selftest: 285 passed`**, exit 0, 286 lines, 285 of them `ok`. **285 `def case_`**, none of the base's 260 gone.
  - **The 25 only HEAD defines**, by the commit that added each:
    - `3193f8161` (Task 3.1), 15: `release_drafts_absent`, `release_drafts_argv_utf8`, `release_drafts_body_sections`, `release_drafts_bytes_exact`, `release_drafts_file_refused`, `release_drafts_heading_class`, `release_drafts_keys_twice`, `release_drafts_legacy_kept`, `release_drafts_listing`, `release_drafts_out_exclusive`, `release_drafts_outline_refused`, `release_drafts_rnt_pinned`, `release_drafts_scope_and_superseded`, `release_drafts_title_index`, `release_drafts_unreleased_set_aside`;
    - `776c57550` (Task 3.2), 8: `release_page_argv_utf8`, `release_page_conventions`, `release_page_exclusive`, `release_page_frontmatter`, `release_page_hash_refused`, `release_page_internal_and_marker`, `release_page_order`, `release_page_yaml_quoting`;
    - `f71ba442a` (the final fix wave, M2), 1: `release_drafts_html_comment`;
    - `4eed06f5e` (its part 2, concern 3), 1: `release_drafts_html_block`.

    15 + 8 + 1 + 1 = 25, and 260 + 25 = 285. **Each of the 25 prints `ok   <name>` exactly once** in HEAD's run (`command grep -cE '^ok +<name>$'`, run for each). The rounds rewrote several of these bodies after the commit named; they kept their names.
- **V10b. `key-discovery.py`: 77 cases.** Command: `PYTHONDONTWRITEBYTECODE=1 python3 -I plugins/docs-workflows/scripts/key-discovery.py --selftest`, at HEAD and in `$T/base`. Expected: `selftest: 77/77 passed` (plan :167). Result: **`selftest: 77/77 passed`**, exit 0, at both, and again as CI's step 30. KD's one changed line is the SystemExit probe's `except` (section 6).
- **V10c. Batches 1 and 2's cases against HEAD's program.** Commands: `$T/tools/cases.py`, which compares BL's definitions at `9170806c1` and HEAD by `ast`; and `$T/tools/splice.py $T/base/…/backlog-lines.py $T/head/…/backlog-lines.py`, which executes HEAD's BL as a module and then base's 260 `case_` functions, `CASES` and `selftest` in that namespace, so that every case is base's text and every name a case calls that is not a case is HEAD's. Result:
  - 254 of the 260 base cases are unchanged at HEAD. Six were edited by the batch, each passing in both versions: `edit_undo_failed`, `marker_phrase_pinned`, `export_name_out_of_class`, `export_bad_args`, `constants_assigned_once`, `moved_records_caps_pinned`.
  - The shared definitions the batch changed: `_Reader`, `_Shape`, `_nav_copy` and `read_shape` (`776c57550`); `_args` (`3193f8161`, `776c57550`); `_read_blob` (`3193f8161`, `3dd34f757`); `_require_top` (`3193f8161`); `BIDI_CONTROLS` and `NO_LINE` (`ed4045005`, written as escapes, each value equal); `X_RE` (`ed4045005`, written with escapes; over every code point it matches the same 76 and differs on 0); `SINGLE_FLAGS` (only the release verbs' flags added). No definition was removed.
  - **The splice: `selftest: 260 passed`**, exit 0, from 04:47:07 to 04:48:00 UTC. Base's own cases, batches 1 and 2's among them, pass against the program as batch 3 left it.

## 4. The sweep's counts

- **V11. The literals of the batch's sweep, counted.** Command: `$T/tools/sweep.py . $T/tools/lits.json 9170806c1 HEAD`. It covers claim-sweep refinement 4's scope at each ref — `plugins/` with every `CHANGELOG.md`, counted apart as history; the root `README.md`; `CLAUDE.md`; `.claude/rules/`; and `docs/maintainers/` (566 files at `9170806c1`, 570 at HEAD) — and nothing under `docs/superpowers/`. It collapses every whitespace run to one space in each file and in the literal, counts non-overlapping hits, and maps each hit back to the source line where it starts. Each count is "total (of which a CHANGELOG)". Expected: the plan's *The sweep*, batch 3's six rows (:231–:236), and the after-count of each subject the later rounds added, re-derived where the literal names a subject that must be gone.

  **Which commit moved each count** was measured too: `sweep.py` at `9170806c1` and at each of the 51 first-parent commits, then `$T/tools/attr.py`, which prints every change of a count outside history. That is the last column; "—" is no change.

  *The plan's batch-3 rows.* Row :231, who renders a *What's new* page:

  | Literal | base | HEAD | Expected, and what stands at HEAD | Moved by |
  |---|---|---|---|---|
  | `pasted by hand` | 2 | **1 (1)** | DV:158, DC:126 → 0; CL:10 is history | `8281d17ab` 2 → 0 |
  | `pasted in by hand` | 1 | **0** | → 0 | `8281d17ab` |
  | `one per major version` | 2 | **0** | → 0 | `9d64c4fb9` |
  | `A "What's new" page per major version` | 1 | **0** | → 0 | `8281d17ab` |
  | ``the major version's `explanation` `` | 1 | **0** | → 0 | `9d64c4fb9` |
  | `DOCS_WRITE_RELEASE_UNIT` | 3 (1) | **3 (3)** | removed outside history: CL:10, :15, :657 alone | `7c80fdaff` 2 → 1, `8281d17ab` 1 → 0 |
  | ``/docs-write` refuses a `release` unit`` | 1 | **0** | → 0 | `9d64c4fb9` |
  | `the scaffold's What's new section says` | 3 | **1** | DC:123, re-read | `7c80fdaff` 3 → 2, `8281d17ab` 2 → 1 |
  | `the per-major pages carry that`, `listed for completeness only` | 1 each | **0 each** | → 0 | `9d64c4fb9` |
  | `each page drafted, whatever its audience` | 3 | **3** | DW:802, :839, the page :11, each extended; the old endings `…;` and `…: it walks` count 0 | `918605267` 2 → 0, `8281d17ab` 1 → 0 (the endings) |
  | `such as a release's *What's new* page` | 1 | **0** | → 0 | `8281d17ab` |
  | `the hub that links them` | 0 | **1** | ST:73 | `9d64c4fb9` |

  Row :232, which specs documents a backlog run reads: `one kind of specs document` 2 → **0** (`9d64c4fb9`); `the one specs document` 4 → **0** (`9d64c4fb9`, `7c80fdaff`, `8281d17ab`); `The only specs document` 1 → **0** (`8281d17ab`); `each code repository and decision record` 3 (1) → **3 (1)**, the page :93 and `docs-workflow.md`:107 each extended (its old ending counts 1 → 0, `8281d17ab`), CL:620 history; `the specs commit the decision record was read at` 1 → **0** (`8281d17ab`); the scan-filter sentence's old ending 1 → **0** (`8281d17ab`), its head standing once, at the page :138.

  Row :233, the readers of `release-notes.md`: `the two readers` 1 → **0** and `the three readers` 0 → **1**, PH:488 (`a23cc12df`); `/docs-workflows:docs-write` in PH 1 → **3** (PH:451, :488, :719), in `handoff-to-main.md` 0 → **1** (:243) and in `require-on-main.md` **1**, unchanged (:275), each by `a23cc12df`; `` `/docs-audit` and `/ready` included`` 1 → **0** (`8281d17ab`). The N6 claim's sites, re-read and left: `no command stops on it` **5 (2)** and `no command stops on this` **15 (1)**, unchanged.

  Row :234, who writes and who reviews a drafted page. Each sentence the row names was extended with the release unit's route, so its head stands and its old ending is gone:

  | Head, standing | base → HEAD | Old ending, gone | Moved by |
  |---|---|---|---|
  | ``every `/docs-write` dispatch``, BKR:20 | 1 → **1** | `… dispatch —` 1 → 0 | `8281d17ab` |
  | `holds it to the style, build and review gates`, DW:14 | 1 → **1** | `…, and commits` 1 → 0 | `918605267` |
  | `` `doc-reviewer` its Opus pin``, DV:148, DW:89 | 2 → **2** | `… — named, overriding nothing — and every other` 2 → 1, DV:148's left | `918605267` |
  | `style-checks, builds and reviews it`, the page :191 | 1 → **1** | `…, and commits` 1 → 0 | `8281d17ab` |
  | `one Opus write and one Opus review`, DW:280 | 1 → **1** | `… review.` 1 → 0 | `918605267` |
  | `each unit's verdict`, FH:219 | 1 → **1** | `…, and each finding` 1 → 0 | `918605267` |
  | — | — | `written, built and reviewed in turn` 1 → 0 | `8281d17ab` |
  | ``save `/docs-write`'s release page``, AUD:97, `docs-init.md`:57, `docs-brand.md`:55 | 0 → **3** | — (the D17 and D20 sentence, beside `passes a high-tier review with no tiering by unit`, 6 → 6) | `918605267` |

  Unchanged and re-read: `doc-reviewer at its Opus pin, unless run_flags.enforced_model is set` (1, DW:743), `N/A — never reached` (3), `one fixer pass is made over its violations` (1), `composes one brief per unit` (1, UB:30), `doc-fixer, one re-run` (2), `fix its violations once` (2), ``have `doc-writer` draft the page and its entries`` (1), `with one fixer pass over what they find` (1), `gated by an Opus review` (6), `reviewed by an Opus reviewer` (1, the page :9); `for which no doc-reviewer is dispatched` 0.

  Row :235, a release surface's title: `what a reader would call it` **1**, `docs-auditor`:72, read. Row :236, the BKR move: `the bullet on its capture below`, `the backlog runs' invariants` and `the backlog's invariants are there.` 1 → **0** each (`9d64c4fb9`); `` `/docs-capture` moves a unit to `captured` `` **2**, BKM-2:23 and `docs/reference/docs-backlog.md`:21, unchanged.

  *The subjects the later rounds added.* The stop names and the hub:

  | Literal | base | HEAD | Where it stands at HEAD | Moved by |
  |---|---|---|---|---|
  | `DOCS_WRITE_RELEASE_SOURCE` | 0 | **9 (2)** | BKM:20; DW:131, :169 twice, :231; the page :129 twice; CL:10, :18 | `7c80fdaff` 0 → 4, `8281d17ab` 4 → 7 |
  | `DOCS_WRITE_RELEASE_VERSION` | 0 | **7 (1)** | BKM:20; DW:131, :169, :171; the page :129 twice; CL:16 | `7c80fdaff` 0 → 3, `8281d17ab` 3 → 6 |
  | `DOCS_WRITE_RELEASE_SHAPE` | 0 | **9 (1)** | BKM:20; DW:131, :169, :223 three times; the page :129 twice; CL:19 | `7c80fdaff` 0 → 5, `8281d17ab` 5 → 8, `c381ad6dd` 8 → 9, `f276c0fe1` 9 → 8 |
  | `DOCS_WRITE_RELEASE_READ` | 0 | **12 (1)** | BKM:20; DW:95, :131, :169, :172, :179, :224, :228, :230, :876; the page :136; CL:19 | `7c80fdaff` 0 → 9, `8281d17ab` 9 → 11 |
  | `DOCS_VERIFY_RELEASE_UNIT`, `DOCS_CAPTURE_RELEASE_UNIT` | 2 each | **5 (1) each** | BKM:21 or BKM-2:16; DV:156 or DC:123; each page twice; CL:27 | `8281d17ab` 2 → 3, `7a51e51c3` 3 → 4, each |
  | `Hub:` | 1 | **11 (3)** | BKM:20; DW:721 twice, :780; the page :115, :179; `docs-workflow.md`:122; FH:91; CL:23, :26, :48 | `918605267` 1 → 4, `8281d17ab` 4 → 8 |
  | `no command edits that page` | 0 | **3** | the page :115; `docs-workflow.md`:122; ST:73 | `9d64c4fb9` 0 → 1, `8281d17ab` 1 → 3 |
  | `no command re-drafts a drafted page` | 0 | **1** | DW:280 | `7c80fdaff` |
  | `no command drafts a drafted page again` | 0 | **3 (2)** | the page :180; CL:17, :49 | `8281d17ab` |
  | `RELEASE-PAGE-STALE`, `RELEASE-EVIDENCE-STALE` | 0 | **1 (1) each** | CL:46; TF holds both (section 10) | — |

  `# Unreleased`, the refusal reasons, the whole tag and the lone CR:

  | Literal | base | HEAD | Where it stands at HEAD | Moved by |
  |---|---|---|---|---|
  | `# Unreleased` | 41 (11) | **61 (16)** | 45 outside history, from 30: RN's 18, BL's 8, RNT's 5, the `/release-notes` page's 3, DW:171 twice, `release-notes-writer`'s 2, AUD:160, the coupling file :26, and six more single sites | `3193f8161` 30 → 35, `3dd34f757` → 36, `9d64c4fb9` → 37, `7a51e51c3` → 38, `538bc82a1` → 39, `d857f08db` → 43, `f71ba442a` → 44, `4eed06f5e` → 45 |
  | `mints none for # Unreleased` | 0 | **1** | DW:171 | `d857f08db` |
  | `set it to the heading its drafts are filed under` | 0 | **1** | the page :129 | `7c80fdaff` 0 → 1, `7a51e51c3` → 2, `d857f08db` → 1 |
  | `"fence", "comment")` | 0 | **0** | — | `3193f8161` 0 → 1, `7c80fdaff` → 2, `4eed06f5e` → 0 |
  | `"fence", "comment", "html")` | 0 | **2** | DW:202 (DW's reason tuple); BL:1089 (`OUTLINE_REASONS`) | `4eed06f5e` |
  | `OUTLINE_REASONS` | 0 | **6** | BL:1089, :6143, :6146, :15879, :15902, :15913 | `3193f8161` 0 → 4, `4eed06f5e` → 6 |
  | `HTML comment of another kind` | 0 | **2** | BL:600, :626 | `f71ba442a` |
  | `No comment's line is in any` | 0 | **0** | — | `367f9bec0` 0 → 1, `f71ba442a` → 0 |
  | `raw HTML block` | 1 | **19 (4)** | 15 outside history, from 1 (`.claude/rules/gates-mermaid.md`:19, another subject): AUD:160; the page :129, :183 twice; RNT:122 three times; BL's eight | `4eed06f5e` 1 → 11, `c302ad088` → 14, `4f08cfc73` → 15 |
  | `a whole open or closing tag, of any name` | 0 | **2** | BL:605, :1050 | `c381ad6dd` |
  | `any other whole tag alone on its line` | 0 | **1** | RNT:122 | `4eed06f5e` |
  | `nor does a whole open tag of type 1's names`, `a whole open tag not named pre`, `which is none of type 1's four` | 0 each | **0 each** | — (N-A's retired exclusion) | `4eed06f5e` 0 → 1, `c381ad6dd` 1 → 0, each |
  | `carriage return before a line feed` | 0 | **3 (1)** | DW:223; the page :129; CL:19 | `c381ad6dd` |
  | `a CR not before its \n` | 2 | **4** | BL:509, :585, :1020, :1078 | `c381ad6dd` 2 → 4 |
  | `TAB, LF and CR`, `TAB, CR, U+2028` | 0 each | **0 each** | — | `3dd34f757` 0 → 3 and 0 → 2, `c381ad6dd` → 0 |
  | `carriage return` | 12 (2) | **16 (3)** | outside history 13, from 10: DW:223, the page :129 among the new | `7c80fdaff` → 11, `8281d17ab` → 12, the merge `4642703c4` → 13 |

  ATX heading text, OUTLINE-CONTAINERS' class wording, and the versions:

  | Literal | base | HEAD | Where it stands at HEAD | Moved by |
  |---|---|---|---|---|
  | `as CommonMark 0.31.2 reads an ATX` | 0 | **3** | BL:612 (`_rd_heading_text`), :6197, :15692 | `f276c0fe1` |
  | `read as CommonMark reads it` | 0 | **2 (1)** | RNT:122; CL:16 | `f276c0fe1` |
  | `leading and trailing spaces and tabs stripped` | 0 | **2** | BL:613, :6199; `trailing spaces and tabs stripped` counts these two alone | `3193f8161` 0 → 3, `f276c0fe1` → 2 |
  | ``opens `# ` at column 0``, `` `## ` at column 0 `` | 0 | **0** | — (the column-0 rule, N-I) | `3193f8161` 0 → 1, `f276c0fe1` → 0, each |
  | `at column 0 and` | 1 | **2** | BL:6760; `walkthrough-composer`:88, another subject | `3193f8161` 1 → 3, `776c57550` → 4, `f276c0fe1` → 2 |
  | ``no `#` line inside a fenced code block, an HTML comment or a raw HTML block is a heading`` | 0 | **1** | AUD:160, step 4 | `4f08cfc73` |
  | ``a `#` line in a code block or a comment no heading`` | 0 | **1 (1)** | CL:28 | — |
  | `### Kept` / `### Refused` | 0 / 0 | **5 / 1** | BL's fixtures; the renamed one at BL:15966 | `f276c0fe1` 6 → 5 and 0 → 1 |
  | `The outline models no list item or block quote` | 0 | **1** | RNT:122 | `f276c0fe1` |
  | `A list item or a block quote can make a version's page differ from the rendered drafts` | 0 | **2 (1)** | the page :183; CL:52 | `f276c0fe1` |
  | `a list item left empty right after a list item's or a block quote's line` | 0 | **3 (1)** | the page :183; RNT:122; CL:52 | `f276c0fe1` |
  | `carry a superseded draft or a scope comment` | 0 | **2 (1)** | the page :183; CL:52 | `4f08cfc73` |
  | `a superseded draft or a scope comment kept` | 0 | **1** | RNT:122 | `4f08cfc73` |
  | `that it holds no superseded draft and no scope comment` | 0 | **2 (1)** | the page :183; CL:52 | `4f08cfc73` |
  | `or leave text off` / `or text left off` | 0 / 0 | **2 (1) / 1** | the page :183, CL:52 / RNT:122 | `f276c0fe1` |
  | `its versions, its sections, its text` | 0 | **2 (1)** | the page :183; CL:52 | `4f08cfc73` |
  | the retired forms: `The outline reads no list item or block quote`, `A fenced block or a raw HTML block inside a list item can split`, `The usual outcome is`, `where the rendered drafts show no break`, `… show a heading`, `… show none` | 0 each | **0 each** | — | each rose in `c302ad088` or `c381ad6dd` and fell in `c381ad6dd` or `f276c0fe1` |
  | `1.53.0` | 4 (4) | **20 (9)** | 11 outside history: the coupling file :24, :25 twice, :26 five times; -history-11:10 twice; `plugin.json`:3 | `538bc82a1` 0 → 9, `081155077` → 7, `ccf3bc0cf` → 10, `50f848d33` → 11 |
  | `1.110.2` | 0 | **7 (3)** | the coupling file :24, :25; -history-11:10; `workflows-core`'s `plugin.json`:3 | `081155077` 0 → 1, `ccf3bc0cf` → 3, `50f848d33` → 4 |
  | `3.99.5` | 0 | **2 (1)** | `product-workflows`' `plugin.json`:3 | `ccf3bc0cf` |
  | `1.109.21` (an earlier number) | 0 | **0** | — | `538bc82a1` 0 → 3, `4642703c4` → 0 |
  | ``1.110.1 with `docs-workflows` `` (an earlier bullet) | 0 | **0** | — | `4642703c4` 0 → 1, `081155077` → 0 |
  | `which makes 21,457`, `which makes 21,522`, `20,184`, `20,249`, `20,865` | 0 each | **1 each** | -history-11:10 | `ccf3bc0cf`, `c381ad6dd`, `ccf3bc0cf`, `c381ad6dd`, `2dc565d98` |
  | `whoever publishes the release notes` | 5 | **4** | `doc-planner`:46, :207; `document.md`:18, :1431 — kept as true and `/document`-scoped (`W/progress.md`:599, concern 5) | `f71ba442a` 5 → 4 |
  | `285 cases`, `25 more than 1.52.0's 260` | 0 | **1 (1) each** | CL:10; `283 cases` and `284 cases` count 0 | — |

  *Task 3.9b's subjects* — the `@file` read's place, the run-flag stops' tails and the doubled `absent` stops: 64 literals, each sentence's old form, its new form and the fix rounds' intermediate forms, each moved by `26a8a2bd1`, `6c862341e` or `9c61f874f` alone. **Every new form counts its intended number, and every old or intermediate form 0 at HEAD, save three that stand where the fix was not to reach**: ``Echo `📄 Reading prompt from`` at `implement.md`:353 (`dev-workflows`); `stops the run as §1 says …` in the six `product-workflows` commands below; and ``cost ALWAYS runs** — unless `run_flags.skip_costs` (see below) — it never`` at `document.md`:1765, Mode A's Phase 11, where the review's F1 concerned Mode B's Phase 7 alone, whose copy (:2247) now adds "or on those two stops". The multi-site ones:

  | Literal | base | HEAD | Where it stands at HEAD | Moved by |
  |---|---|---|---|---|
  | ``Direct mode's `@file` is read here, before the preflight.`` | 0 | **1** | `document.md`:39, before the key set (:41) and the preflight (:50) | `26a8a2bd1` |
  | ``Echo `📄 Reading prompt from`` | 2 | **1** | `implement.md`:353 (`dev-workflows`, out of scope; the `/document` form now reads `📄 Reading prompt from` without the `Echo`, at `document.md`:39 and :1846) | `26a8a2bd1` 2 → 1 |
  | ``run neither the preflight nor `commit-artifacts` `` | 0 | **2** | `document.md`:1823, :2291 | `6c862341e` |
  | `never failing the run; the two direct-mode stops *Ending early* takes before the preflight` | 0 | **1** | `document.md`:2291 | `6c862341e` 0 → 2, `9c61f874f` → 1 |
  | ``stops the run as §1 says of a whole name that then resolves `absent` `` | 9 | **6** | the six `product-workflows` commands that keep it — `brd-interview.md`:182, `brd-package.md`:140, `brd-reconcile.md`:219, `brd-split.md`:75, `prd-ground.md`:68, `update-prd.md`:32 — read | `6c862341e` 9 → 6 |
  | ``of that address, as it says of a whole name that then resolves `absent` `` | 0 | **3** | `brd-intake.md`:145, `create-prd.md`:168, `idea.md`:58 | `6c862341e` |
  | ``or found an `@<path>` address whose directory the preflight has since switched away`` | 0 | **2** | `brd-intake.md`:144, `create-prd.md`:168; `idea.md`:58 has the form without `found` | `6c862341e` |
  | ``where resolution returns `absent`, a whole name, or a prefix other than`` | 3 | **0** | — | `26a8a2bd1` 3 → 2, `6c862341e` → 0 |
  | `except (Exception, SystemExit) as e:  # any exception, or an argparse exit, is that case failing` | 7 | **9** | BL:16999, KD:1493, and the seven scripts that already had it — five of `product-workflows`', `security-workflows`' `register.py` and `workflows-core`'s `weakness-classes.py`; the old `except Exception as e:` form counts 0, from 2 | `26a8a2bd1` |

  **The subjects, read.** Every outside-history hit of the stop names, `Hub:`, the hub's sentences, the reasons tuple, `raw HTML block`, the CR forms, the ATX forms, OUTLINE-CONTAINERS' class wording, the versions and Task 3.9b's new forms was read here; each says what the code at HEAD does. **OUTLINE-CONTAINERS' class wording stands in its four copies** — the page :183, CL:52, RNT:122 and TF:276 — and the copies agree by phrase: the page and CL word for word, RNT in noun forms ("a superseded draft or a scope comment kept", "or text left off"), TF by its class, with the check each gives the user (its versions, its sections, its text, no superseded draft and no scope comment). Of the literals the attribution ran over, no retired form rose again after the commit that retired it.

## 5. Where the plan's wording is stale: the shipped form

Unlike batch 2, batch 3 wrote its rulings back into the plan as dated notes (the header), so most of its stale lines carry their own correction beside them. Each line below is the plan's, the shipped form, and the ruling. Commands: `git grep -n -F` of each line's fixed text at HEAD, V11's counter, and section 7's check.

- **The test count**, "283 after batch 3" (:175): **285** (V10), amended at :178 by the final fix wave's two cases.
- **The versions**, Task 3.8 Step 2's "`workflows-core`'s next free patch (1.109.20)" (:1585): **1.110.2**, with `product-workflows` **3.99.5**, by three dated notes at :1599, :1601 and :1603 (B77 took 1.109.20, #268 1.110.0, #270 1.110.1 and 3.99.4; "whoever landed second renumbers", `W/progress.md`:591).
- **The rotation**, Task 3.8 Step 3's move into `-history-10.md` with edits 1 to 8 (:1595): `main`'s rotation into -history-11 was kept and batch 3's edits 1 to 7 dropped (:1601, `W/progress.md`:562); the 1.109.11 bullet followed with #270, and the 1.109.12 bullet with this batch (:1603; V8). The plan's coupling figure, and the design's (:1149), is **18,882**, as part 3 corrected them (N-D).
- **The GIT-G1 audit's extent**, Task 3.9 Step 4's "exactly edits 1 to 4 and the regenerated part" (:1623): it holds for the GIT-G1 files (V5). Task 3.9b added seven truth edits in command files that name `commit-artifacts` — AUD:18 and :444, `document.md`:60, :1823 and :2291, RN:33 — under the standing approval for plainly false GIT-G1 sentences (`W/progress.md`:570, :585, :588); the plan carries no dated line for them, and the PR text names them (`W/progress.md`:622).
- **The machine bullet** (*Exact copy*, :715) and **RELEASE-PAGE-STALE's TF wording** (:772) differ from the tree: both were accepted as Task 3.8 landed them (plan :1599; `W/progress.md`:547, :550).
- **The release-drafts reasons**: the plan's interface row for `release-drafts` (:331) lists `comment` and `html` among its outline reasons, the last amended 2026-12-12 at the final fix wave; the shipped tuple is section 4's.
- **The close's mixed batch** (Task 3.9 Step 2, :1612): the close ran it as two runs (`W/progress.md`:560); this record did not re-run it (section 6).

## 6. The traces

**Re-run or written for this record**, at `4f08cfc73`, on the archive of its `plugins/docs-workflows` and `plugins/workflows-core` (`$T/head`), each fixture a throwaway repository under `$T/tr/`. Every git call runs under a scratch `HOME` with `GIT_CONFIG_NOSYSTEM=1`, every remote is `file://`, and every run is under the safety environment.

**Which code batch 3 touched, so which earlier traces re-run.** Batch 3 adds BL's `release-drafts` and `release-page` and changes the shared definitions V10c lists; it changes DW's Phase 1 (a `release` unit taken), Phases 2 and 4 to 9 (the release path), its report and invariants; DV's and DC's first refusal (a `release` unit refused before test 1); BR §3, §5 and §8; UB, RNT, ST, FH:219; and, by Task 3.9b, `/document`'s *Mode detection* and its Mode B Phase 7. **The harnesses batches 1 and 2's closes ran no longer survive** (`…/scratchpad/t27/`, `t28/` and `t39/` are gone), so batches 1 and 2's program traces were replaced by V10c's splice — base's 260 cases, which hold those traces' program-level checks, passing against HEAD's program — and the batch's own traces below. The close's own run of them found them "identical at HEAD and `9170806c1`" (`W/progress.md`:560).

**The release path end to end, CRLF** (`crlf.py`, and `crlf.py … lf` as the control). A drafts file of 302 bytes, 29 lines all ending CRLF, committed with `core.autocrlf false` (the blob equals the file):
- `release-drafts` listing and `--title 1.2.0`: exit 0, `title_index` 2, sections `Breaking changes` 1, `Feature updates` 0, `Fixes` 1, `major` `"1"`; DW's Phase 1 program over that print: exit 0.
- The body call (`--version-index 2 --out`): exit 0; the body keeps each draft's CRLF inside the drafts (4 CRLF, 5 bare LF, the section lines the verb writes), and its SHA-256 is the printed one. DW's Phase 5 body program: exit 0.
- `release-page` into a documentation repository whose backlog holds one release unit: exit 0, `docs/whats-new/v1/1.2.0.md`, `published` false, `meta` false, `created_dirs` `docs/whats-new` and `docs/whats-new/v1`; DW's page program: exit 0. The page ends with the body's bytes, its SHA-256 is the printed one, and it carries the hand-verification marker.
- *The page's own test* with the printed SHA-256: exit 0; with the body's SHA-256, the control: exit 1. BR §10.2's marker test, `visibility: public`: exit 0.
- The LF control gives the same structure, every exit the same.

**Hostile and kept drafts against markdown-it-py** (`html.py`, 42 drafts, each BL's listing beside markdown-it-py 4.3.0's level-1 headings): **42 of 42 as stated.**
- **One per raw-HTML block type**, each hiding a heading, a section, a scope comment or a marker: type 1 (`<pre>`, `<script>`, `<style>`, `<textarea>`), types 3 to 5 (`<?`, `<!DOCTYPE`, CDATA), type 6 (`<div>`, `<details>`), type 7 (`<span class>`, `</x-note>`) → each refused `html` at line 9; the type-2 comment → `comment`. markdown-it-py shows `1.0.0` alone in each, so no hidden version reaches a page.
- **Unclosed at the file's end**: types 1, 3, 4 and 5 → `html`; M2's h9, an unclosed comment → `comment`.
- **`<pre/>` and `<script/>` alone on a line, then a heading** → `html`, failing closed where the specification's text and markdown-it-py disagree (N-A); markdown-it-py hides the heading too.
- **A `#` line inside a closed `<pre>`** → `html`, by design: RNT:122 refuses a heading inside a block.
- **Kept**: each block type closed or ended by a blank line, then a heading; type 7 inside a paragraph, which opens nothing; `<pre/>` then a blank line; a whole comment on its line; a fenced `#` line → each versions list equals markdown-it-py's. A fence unclosed at the end → `fence`.
- **A lone CR**, mid-line and at the file's end → refused as a file, `control` (N-C); CRLF line ends → `1.0.0` and `2.0.0`.
- **ATX heading text** (N-I): ` # 2.0`, `#\t2.0` and `# 2.0 #` each read as heading `2.0`, as markdown-it-py reads them; `#2.0` is no heading; `# Unreleased` is set aside.

**The two section forms, by `--title`** (`rd.py`, written for this record): ` ## Fixes` and `## Fixes ##` under `# 2.0` each give `title_index` 1 and sections `Fixes` 1, a body exiting 0; the controls, `## Fixez` → `section` at line 3, and a four-space-indented `    ## Fixes` → `version-text` at line 3.

**Task 3.9's fail-closed cases** (`failclosed.py`, where a program decides them): **19 of 19.**
- `specifications/x/../release-notes.md`: BR §3's `release-artifact-path` and `artifact-path` each exit 1, and `release-drafts` on it exits 2 with empty stdout, one stderr line and no `--out` made.
- A title holding a newline (`1.2.0\n`, `1.2\n0`, `\n1.2.0`) fails the version class; `1.2.0` passes.
- `--version-index` 2, 0, -1 and `x` over one version: each exit 2, empty stdout, no `--out`.
- The body file replaced after the body call: `release-page` exits 3 `hash`, DW's page program exits 3 with `{"refused": "hash"}`, and `<top>` is unchanged.
- `docs/whats-new` a link to a directory outside `<top>`: `place`, nothing in the target. An internal unit's page at `docs/whats-new/v1/1.2.0.md`: `place`, nothing made; the control, `docs/internal/1.2.0.md`, exits 0, its body opening with `<!-- docs-visibility: internal -->`.
- A `--path` not UTF-8: `release-drafts` exits 2 with empty stdout; `release-page` exits 3 `encoding`, nothing made.
- `release-drafts` exiting 2 with nothing printed: DW's Phase 1 program exits 1 with `{"answer": false}`.
- *The page's own test* on a FIFO exits 2 at once, and on a link to a file whose hash matches exits 2; on the file itself, 0.
- `Unreleased`, `UNRELEASED` and `unReleased` each pass the version class, so DW's own ASCII-case test is what refuses them (DW:171); `--title Unreleased` exits 0 with `title_index` null.
- `--title 1.4.0` over a version whose one draft is superseded: `title_index` 1, every section 0.

The `mkdir` failure and the `--next` stop on `DOCS_WRITE_RELEASE_READ` are prose, not re-run.

**Task 3.9b's `@file` order** (`fileorder.sh`, HEAD's `specs-git.py` run for real under an empty `HOME`, a fresh session id, a `file://` origin and a git shim logging every call). HEAD's `document.md` reads the `@file` at :39, sets the key set at :41 and runs the preflight at :50.
- **HEAD's order, the read failing**: 0 git calls, no run record; a later `/docs-audit` start exits 0 with `midrun: null`, and its end exits 0 with "Specs repo: no session artifacts to commit".
- **The control, the old order**: `/document`'s start leaves a record with `end_commit` None, `protects` True, stage `done`; a later `/docs-audit` start reports `midrun` naming `/document`, its start time, `main` and `keys: []` — the bug Task 3.9b fixed.
- **A readable `@file`**: the read, then the key set and the start, before the first git call.

**The SystemExit probe** (`probe.py`: each script loaded as a module, a case raising `SystemExit(2)` put first, its `selftest()` run):
- at `9170806c1`: KD exits 2 after 14 lines with no `FAIL` line, and BL exits 2 with no line — the probe's exit escaped the self-test;
- at HEAD: KD exits 1 with one `FAIL` line and `selftest: 77/78 passed`; BL exits 1 with `FAIL aaa_probe_systemexit: SystemExit: 2` and `selftest: FAIL, 1 of 286 cases, the first aaa_probe_systemexit`.

**B78's page wording** (`/release-notes` page :58, last touched by `ccf3bc0cf`): its behind stop matches PH §6.1 (:737) — merge the default branch in where the run builds on the branch, switch where it does not — and its open-branch question matches PH §6.2's choice (:764), "Stop — merge <branch>'s pull request, opening one where it has none, or close it and delete <branch>, first", as "stop until its pull request, opened first where it has none, is merged, or closed and the branch deleted". PH's option wording counts 0 at `9170806c1` and `3b4dbf526`, and 1 at `8f9de219c` and HEAD (introduced by #270's `d01558e4d`); the page's form counts 0 on `main` and 1 at HEAD. CL:38's "since `workflows-core` 1.110.1" is true.

## 7. *Exact copy*, against the tree

Batch 3 had no measurement task, so this section replaces batch 2's "Task 2.1's figures" with the check the close's Step 1 makes: every batch-3 line of the plan's *Exact copy* against the tree. Command: `$T/tools/exact2.py`, which takes each code span of the plan's Before, After and Copy entries in batch 3's block (:476–:637, :641–:656, :713, :715, :729–:737, :761, :770–:775), parsing escaped backticks, and counts each, wrap-insensitively, at HEAD over the tree; then each mismatch read by hand. Expected: each Before 0, each After and Copy present where the plan places it. Result:
- **Before: 39 of 51** count 0 at HEAD as written. **After: 52 of 57** stand. **Copy: 79 of 94** stand verbatim.
- **Each exception is one of five kinds**, each read:
  - an append, whose Before is a prefix of its After and so still stands inside it: plan :545, :562, :573, :602, :613;
  - a Before whose hits are in other files, never the one the edit names: :555, :556, :558;
  - a Before written "`…`, becomes", which the span parser took with the comma; read by hand, each counts 0: :490, :492, :566, :575;
  - a template holding placeholders: :501;
  - a span inside a dated *Amended* note, which states history: :483, :508, :515, :524, :528, :542, :594, :599, :616, :624, :629, :713, :761.
- **Two lines differ from the tree**, each ruled: :715, the machine bullet, and :772, RELEASE-PAGE-STALE's wording (section 5).
- This agrees with the close's own table (`W/task-3.9-report.md`, section 4, whose verdicts read "verbatim" or "ruled departure"; the ledger, :560, sums them up as "verbatim or ruled").

## 8. The reviews, and what became of each finding

Statements. Each verdict, finding and disposition is the review file's and the ledger's (`W/progress.md`, the line named); none was re-derived here, and each fix commit is on the branch (V3). **Who reviewed:** by the maintainer's routing of 2026-12-07, Fable made the design-and-plan review of the amendment and the whole-branch final; every task review, re-review, the merge review and the final's scoped re-reviews were Opus. The batch's pre-flight was an Opus read-only pass (:438).

**The amendment** (`bd9c826c4`, :442): Fable review `aad0ae6071c02918a`, Ready to execute — With fixes, 0 Critical (:445): **I1** the `release-drafts` stop line (`DOCS_WRITE_RELEASE_READ`, a failed `mkdir` included); **I2** no program made the title's version test; **I3** nothing permitted a release unit's move; **I4**, **I5**, **M1–M13** and Nits. All fixed in `25c6e8a9c` (:447). Opus re-review `af1613aaa0aa94b51`: all addressed; concern 3 a contradiction, the design wrong; **N1–N6** (:450). Fixed in `940c4e786`, whose ledger line counts N1–N10 (:452), with the out-of-scope sites taken into Tasks 3.5 and 3.7 (:452).

**Task 3.1** (`3193f8161`): review `afb7683fd038126bf`, Needs fixes (:458): **I1** a marker over a note with no scope line took the next live note's scope comment, dropping a live note from a page; **M1–M7**. Fixed in `3dd34f757` (:460), with the controller's plan fix `fe653585d` (:461). Re-review 1 `ab5d403575c38d3d1`: **N1** a multi-line marker published the superseded note, **N2–N5** (:463); fixed in `367f9bec0` (:465). Re-review 2: **N6** `keys_twice`' body order unpinned, **N7** a docstring (:467); fixed by the controller in `32c48a8d3` (:468).

**Task 3.2** (`776c57550`): review `ae977149b14add608`, Needs fixes (:474): **I1** `_rp_unit` read no surface kind; **M1–M8**. Fixed in `793875a80` (:476), and the controller's interface line `4ec9527d7` (:477). Re-review: **N1–N4**, wording, the controller in `53937d56d` (:479–:480). The page-path class admitting dot segments became a lead (:475).

**Task 3.3** (`9d64c4fb9`, with the controller's `ed4045005`): review `aed6310debe6dd706`, Needs fixes (:486): **I1** `_release_path`'s pin never tied BL's text to BR's; **M1**, **M2**, BL naming. Fixed in `fabe7587c` (:488). Re-review 1: **N1** (Important) the textual check sliced the return line alone, **N2**, **N3** (:490); fixed in `aee4d3618` (:492). Re-review 2: **P1**, **P2**, mutants behind the normaliser (:494); fixed in `81d5d3e0a` (:496). The controller ran the reviewer's own mutants in place of a further round: every one killed (:497).

**Task 3.4** (`7c80fdaff`): review `a7569c70a787eac13` (:503): **I1** the `Specs:` line printed before a pass-over; **I2** a relative `$SPECS_PATH` gave `_READ` with a false cause; **M1–M6**. Fixed in `ab5aaed07` (:505). Re-review: concern 2 a Minor defect, and two Minors (:508); fixed by the controller in `855903946` (:509).

**Task 3.5** (`918605267`): review `ae835b0599ea74dde`, 0 Critical, 0 Important, **M1–M7** (:515). Fixed in `aab573661` (:517). Re-review: **N1**, **N2**, wording (:520); the controller in `b4171ac57` (:521).

**Task 3.6** (`a23cc12df`): the controller's verification in place of a review, every value from the plan by script (:525). Its concern 1 became edit 2's clause, a truth edit, `8ddb7b7e8` (:526).

**Task 3.7** (`8281d17ab`): review `a4de358d0feb40a63`, no Critical or Important, the controller's **R1–R6** and **M1–M9** (:532). Fixed in `7a51e51c3` (:534). Re-review: **N1–N3** (:537); the controller in `d7600b551`, with AUD's title-line hardening (:538). The lead that AUD mints a release surface for any `#` heading became AUDIT-VERSION-CLASS (:538).

**Task 3.8** (`538bc82a1`): rulings on the machine bullet and RELEASE-PAGE-STALE's wording (:547). Review `a1734de9d69f722f0`: **I1–I5**, **M1–M3**, a nit, and the evidence-staleness limit, which became RELEASE-EVIDENCE-STALE (:550–:551). Fixed in `d857f08db` (:553). Re-review: **N1**, **N2** (:556); the controller in `321b25227` (:557).

**Task 3.9, the close** (:559–:562): no commit, no defect; `main` had moved (#268), and the merge was ruled before the final.

**The merge of #268** (`4642703c4`, `93ead2672`; :564): concern 1, `main`'s -history-11 figure stale, a truth edit by the controller, `2dc565d98` (:565). Merge review `adf983fe5edb1c12d`: APPROVE after **F1** (CL's "its oldest bullet") and **F2** (the PR text), fixed by the controller in `b02553042` with a plan clause (:571–:572); `f30aba2a3` corrected three wordings in the plan's notes.

**Task 3.9b** (the six bugs a peer session found in files this batch owns, taken in batch 3 by the ruling at :570): `dd52911af` and `26a8a2bd1` (:577). Review `a76b8381bacea4f6c` (:582): **F1** (Important) `/document` Mode B Phase 7 said a run that ended early runs cost, false for the two no-tail stops; **F2** CL:33. Fixed in `6c862341e`, with the invariants made explicit and three `product-workflows` items (:585). Re-review: **N1**, `document.md`:1823's list, and an out-of-scope note on `idea.md`:52 (:587); the controller in `9c61f874f` (:588).

**The final review** (Fable `a984e6281dd3a71d8`, `77c8145fc..9c61f874f`): Ready with fixes (:595). **I1** the PR text stale — the controller's (:596; `W/progress.md`:622 records its rewrite). **M1** `doc-location-finder`:45; **M2** an unclosed comment read as text (h9); **M3** the `/document` page; **N1–N3**, N3 left by ruling. Fixed in `f71ba442a` (:598). The wave's concern 3, other raw-HTML blocks hiding a heading, was ruled a fix (:599): part 2, `4eed06f5e` (:601). Concern 1 of part 2, lists and block quotes, was ruled a stated limit, OUTLINE-CONTAINERS, the controller's `c302ad088` (:602).

**The merge of #270** (`081155077`, `ccf3bc0cf`; :605): truth edits 1 to 3 accepted, concerns 2 and 5 fixed by the controller in `50f848d33` (:606). Concern 1, #270's python3-cannot-run start stop, went to the peer's batch B79 (:606, :608).

**The scoped re-review** (Opus `aa80500d437a137b7`):
- Round 1, over `9c61f874f..50f848d33` with 47 hostile drafts against markdown-it-py (:609): every final finding addressed; **N-A** a whole `<pre/>`-style tag, **N-B** OUTLINE-CONTAINERS' effects, **N-C** the lone CR, **N-D** two figures, **N-E** a credit, **N-F** CL:42. All ruled fixes (:610), part 3, `c381ad6dd` (:612); its concern 1, a CRLF draft under `core.safecrlf=true`, accepted as a residual (:613).
- Round 2 (:614): **N-G**, **N-H** (the class wording), the out-of-scope column-0 rule ruled a batch-3 defect, **N-I** (:615). Part 4, `f276c0fe1` (:616); its concern 1 by the controller, `b3b42b2de` (:617).
- Round 3 (:618): **N-J**, **N-K** and an out-of-scope lead on AUD step 4, all fixed by the controller in `4f08cfc73` (:619–:620).

**Every finding listed is fixed in the commit named, accepted by the ruling named or as a residual (section 10), or logged as a lead (section 11).** The final review's I1 is the PR text's, outside the tree; `W/pr-body-b3.md` was rewritten after it (:622), and section 11 names the stale line numbers it cited, which the controller corrected before the pull request opened.

## 9. The full CI list

- **V13. Every `run:` step of `.github/workflows/validate-catalog.yml`, in order — all 40, under `set -o pipefail`.**
  - **The command**: `$T/chain.sh`, the controller's `W/tools/chain.sh` with its directory variable alone changed to `$T`. It runs `$T/ci-steps-wt.sh`, steps 1 to 12 and 16 to 40 (numbered 1 to 37 in its log), in the worktree, and `$T/ci-steps-mm.sh`, the mermaid steps 13 to 15, on a `git archive HEAD` copy (V15); each step's `run:` body is a block of its own whose failure ends its script and names itself, run by `bash -o pipefail`. Then `ASSERT_PUBLISHED=1 ./scripts/check-docs.sh --root .` (V14). It exports `PYTHONDONTWRITEBYTECODE=1`, `SSH_ASKPASS_REQUIRE=never`, `GIT_TERMINAL_PROMPT=0` and an empty `GIT_ASKPASS`, unsets `DISPLAY` and `WAYLAND_DISPLAY`, and loads nvm. Its `CHAIN EXIT` is the two step scripts' together; V14's exit is printed apart.
  - **Checked before it ran**: `$T/tools/ciext.py` takes each `run:` value from the workflow's own lines and compares it with the block of the same number, mapping the worktree script's 1 to 37 and the mermaid script's 1 to 3 back to the workflow's 1 to 40: **40 steps and 40 blocks, 0 differences**. The workflow is the same at `9170806c1`, `main` and HEAD (V4).
  - **How it ran**: the runner set no `ASSERT_PUBLISHED`, as a branch push leaves it empty; V14 arms it.
  - **When**: 04:28:51 to 05:26:23 UTC, at `4f08cfc73`. HEAD was the same at the end, and `git status --short` was empty. This record was written in a scratch copy and copied into the worktree only after the run.
  - **Expected**: every step exits 0, as the plan's *Gates* asks (:163–:178): `validate-catalog` prints 0 and 0; `check-questions` 40; `key-discovery` 77/77; `backlog-lines` 285 (V10).
  - **Result: `WORKTREE STEPS EXIT=0`, `MERMAID STEPS EXIT=0`, `CHAIN EXIT=0`**, every step's own exit 0, and no `FAILED` line in either log (`command grep -c FAILED` counts 0 in each). Each step's last line, as printed (`$T/tools/steps.py` over the two logs):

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
  | 15 | Check every mermaid diagram parses | `PASS: all 53 mermaid blocks in 1334 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)` |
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
  | 31 | Self-test the backlog line reader | `selftest: 285 passed` |
  | 32 | Self-test the bounded run | `SELFTEST PASS (23 cases, 0 failed)` |
  | 33 | Self-test the document lineage script | `selftest: 71 passed` |
  | 34 | Self-test the tree snapshot | `PASS` |
  | 35 | Self-test the run folder | `PASS writer-redo` |
  | 36 | Self-test the status line's plan usage | `statusline selftest: 19 passed, 0 failed` |
  | 37 | Every plugin's copied scripts are the same | no output, so no `::error` line |
  | 38 | Self-test the session branch | `session-branch selftest: PASS` |
  | 39 | Self-test the specs-repo git primitives | `specs-git selftest: PASS (2265 checks)` |
  | 40 | Check the specs-git mutants are not stale | `mutants: 195 checked, 0 stale` |

  - **The other lines**: step 2 also prints `=== <the worktree>` and `OK`; step 7 prints check 9's two "not applicable" notes (`guideline-reviewers`, `prose-style`). The mermaid copy's `git add` printed git's CRLF warning for three `dev-workflows` reference files, which the batch does not touch. The chain ran no per-step clock, so this record gives no step times.
  - **Against batch 2's record** (its section 9, at `3c546e71c`): every step prints as there save four. Step 31 prints 285 where it printed 260 (V10). Step 15 parses 1,334 tracked markdown files where it parsed 1,326: batch 2's own record and the seven `main` brought since (`git diff --name-status --diff-filter=AD 9170806c1 HEAD -- '*.md'`: TAIL-G1's plan, design, census and record, and three rules files), none of them batch 3's. Steps 39 and 40 print 2,265 checks and 195 mutants where they printed 1,715 and 115; batch 3 touches no `workflows-core` script, so the figures are `main`'s.
- **V14. The docs check armed as a push to `main` arms it.** Command: `ASSERT_PUBLISHED=1 ./scripts/check-docs.sh --root .`, the chain's last step, at `4f08cfc73`. Expected: PASS, check 18 finding no `— Unreleased` section (V7). Result: **`AP EXIT=0`**, `PASS: docs are consistent with the plugin(s) under` the seven plugins, its other lines check 9's two notes.
- **V15. The mermaid gate on a `git archive HEAD` copy.** The chain's own steps: `git archive HEAD | tar -x` into `mktemp -d $T/arch.XXXX`; there `git init -q && git -c core.excludesFile=/dev/null add -f -A`, which put 1,497 paths in `git ls-files`; then steps 13 to 15 as above, after nvm. Result: `SELFTEST PASS`, then `PASS: all 53 mermaid blocks in 1334 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)`, **`MERMAID STEPS EXIT=0`**. The copy was removed afterwards. This record holds no mermaid block.
- **V16. `claude plugin validate`** on the three plugins released, `plugins/docs-workflows`, `plugins/workflows-core` and `plugins/product-workflows`. Not a CI step: the plan's local pre-flight. Result: **`✔ Validation passed`**, exit 0, for each. Each lists one plugin-directory warning, `ICON_MISSING` (no icon), and one piece of advice, a README with no install line; both say they do not change the verdict, and neither is batch 3's.

**The printed EXITs at `4f08cfc73`, as printed:** `WORKTREE STEPS EXIT=0`, `MERMAID STEPS EXIT=0`, `AP EXIT=0`, `CHAIN EXIT=0`, and `chain.sh` itself exited 0. Step 31's `ok` line for each of the 25 new names stands once (V10).

## 10. The accepted residuals

Statements, checked against the tree.

- **One design *Residuals* row is batch 3's**, WHATSNEW-WRITE's hub row (:1050), and **TF's *Accepted — known, not to fix* gained one bullet**, TF:376 (`git diff 8f9de219c HEAD -- docs/superpowers/to-fix.md`, its `+- **` lines under *Accepted*). The row's *Residual* cell stands in the bullet verbatim; its *observable sign* cell stands verbatim with `ST` spelled out as `scaffold-tree.md`. The bullet ends "Narrowed by the DOC-D-G1 to-fix design and accepted (MD9); `docs-workflows` 1.53.0." The entry it narrows is gone from TF's live list: `^- **WHATSNEW-WRITE — ` counts 1 on `main` and 0 at HEAD.
- **RELEASE-PAGE-STALE** is not a residual of an entry this batch closes (the design, :1070); it stands in TF as an entry, DOC-D-G2's.
- **The CRLF residual** (`W/progress.md`:613): a CRLF draft gives a page with mixed line endings, which git refuses only under `core.safecrlf=true`, ending the unit at its commit. Section 6's CRLF trace shows the mixed endings; the refusal itself was not re-run.
- **Agreement with CL's *Known limits* (9 bullets) and the page's *Limits***: CL says "the `/docs-write` page's *Limits* states the first five", and the page's release limits list those five — the hub link, a late draft, an unnamed drafts file, the frontmatter, a list item or block quote — each matching CL's bullet by subject.
- **TF's new entries** against `main`: RELEASE-PAGE-STALE (TF:260), RELEASE-EVIDENCE-STALE (:261), HIDDEN-PAGE-PATH (:266), AUDIT-VERSION-CLASS (:271) and OUTLINE-CONTAINERS (:276), each present, OUTLINE-CONTAINERS' class wording as section 4 says.

## 11. Leads logged for the program's full review

Named here and out of this batch's scope; none is a finding against this batch's code.

- **The four TF entries batch 2 left**, each still standing: DOTSLASH-CONTENT-ROOT (TF:240), SELF-GROUND-DV-DC (:245), ARGV-LOCALE (:250, which batch 3 narrowed: its two release verbs read argv as UTF-8, R-E1), KD-CODE-FORMS (:255).
- **The new TF entries** (section 10): HIDDEN-PAGE-PATH and AUDIT-VERSION-CLASS this batch's, RELEASE-PAGE-STALE and RELEASE-EVIDENCE-STALE routed to DOC-D-G2, OUTLINE-CONTAINERS a stated limit.
- **`code-scanner`'s fetch, `set-head` and pull** (`agents/code-scanner.md`:64, :65, :74) still carry none of BR §4's no-prompt settings, and its `git status --porcelain` at :71 has no `--no-optional-locks` (:76 has it); batch 3 does not touch the file.
- **#270's python3-cannot-run start stop** belongs to the peer's batch B79, which edits the `docs-workflows` sites once this batch is on `main` and releases the next free patch (`W/progress.md`:608, :611).
- **BR §3's page-path class admitting dot segments**, family-wide (`W/progress.md`:475).
- **The PR text's GIT-G1 section** cites PH:478, PH:441, PH:621 and `handoff-to-main.md`:233, which are `9170806c1`'s line numbers. At HEAD those lines are PH:488, :451, :632 and `handoff-to-main.md`:243, after #270's ten lines; RN:794, which it also cites, is right. It is outside the tree; the controller corrected the four before the pull request opened.

## After this record was written

The full CI list ran again on the commit that adds this record — the 40 `run:` steps, mermaid on a `git archive HEAD` copy, and `ASSERT_PUBLISHED=1 ./scripts/check-docs.sh --root .` — by the same `chain.sh`. Its result is not written here, since writing it would change the file the gates read; it is reported with the commit.

The controller then made two wording corrections in sections 7 and 8, which the record's author named and could not amend: section 7's quote is the ledger's summary of the close's verdicts, and section 8 gives the amendment's fix commit's own count of findings. It also noted in sections 8 and 11 that the PR text's four stale line numbers were corrected. No figure changed.

## What was not verified

- **Batches 1 and 2's own trace harnesses** no longer survive, so those traces were not re-run as written; V10c's splice and section 6 stand in for them. **T-WALK** and batch 1's Phase-1 traces have no harness, although DW's Phase 1 changed. **The close's mixed batch** (a `release` unit beside a page placed in a navigation file and one placed by regenerate) and the unchanged `ard.md` unit were not re-run; their program pieces were.
- **No live agent ran a command's prose.** Every trace runs the real scripts, the programs extracted from the tree, or the git calls in the prose's order, with the orchestrator's reading simulated.
- **Open pull requests** were not read: one read-only fetch was the only remote call, so V2's "free" means free on `main`.
- **The reviews' verdicts and finding lists** are their files' and the ledger's (section 8).
- **Refinement 3's exclusivity probe** was not run for this record; section 4's subjects were read.
- **The `docs-workflows` description** was measured (896, unchanged), not re-read against the batch.
- **The live check** batch 3 adds to `docs/superpowers/to-test-on-real-project.md` (:375) has not been run; it is the maintainer's manual list.
- **The full CI list in section 9 ran at `4f08cfc73`, before this record existed.** The record's commit changes this one markdown file, which holds no mermaid block; the run after the commit is reported with it.
- **This record was not reviewed** before it was committed.
