# DOC-D-G1 to-fix, batch 4 — a step retargeted or removed, a claim attested, list items read in the drafts' outline — verification record

**Plan:** `docs/superpowers/plans/2026-12-06-doc-d-g1-to-fix.md`, re-anchored at `b84085578` by the batch's amendment (`64cd02baa`, `1d8dae3a4`, `bae213208`, the controller's `77838cb83`), extended by F9 and Task 4.7b (`8ec7ccb0e`, `84f2ac1b2`, MD10), re-planned for Task 4.9 against `main` at `214d1fab6` (`ad674e116`), and amended since by the tasks' own dated notes: 44 of the branch's commits touch it (`git log --format=%h b84085578..HEAD -- <the plan>`), `+764 −110` against `main`, 67 of the added lines carrying 102 `Amended 2026-12-1…` notes (61 dated 2026-12-12, 14 dated 2026-12-13, 26 dated 2026-12-14, 1 dated 2026-12-15). Its sections at HEAD: *Gates* (:149), *Traces* (:192), *The sweep* (:223, batch 4's rows :242–:257), *Shared names* (:298), *Exact copy* (:377; F7 :680, F8 :731, F9 :820, *Coupling* :861), and batch 4, Tasks 4.1 to 4.11 (:1849–:2540). **Design:** `docs/superpowers/specs/2026-12-06-doc-d-g1-to-fix-design.md`, revision 4, approved by the maintainer on 2026-12-06, amended for this batch on 2026-12-12 and by MD10 the same day; `+469 −97` against `main`, 38 added lines carrying 41 dated notes. **Release:** `docs-workflows` 1.55.0 and `workflows-core` 1.114.4, each section dated 2026-12-15. **Branch:** `feat/doc-d-g1-to-fix-b4`, cut from `main` at `b84085578` (batch 3's merge; `W/progress.md`:633). `origin/main` was merged in three times:
- `ef66d5310`, at `852455a2e` (#272, B79: `workflows-core` 1.110.3, `docs-workflows` 1.53.1 and three more), during the amendment (:647–:650);
- `b80f07c28`, at `214d1fab6` (fifteen merges: B80, `/fix`, the rules split, the update-all rule, `docs-workflows` 1.54.0 and 1.54.1, `workflows-core` 1.114.3), after Task 4.8 (:909–:912);
- `e0dba47dd`, at `bc58aa8e5` (`docs-workflows` 1.54.2, `/document`'s Phase 5.6 restored), after the Fable final review (:964–:969).

**Measured at `5c7f2a2e9`**, the head at dispatch, against its merge base with `origin/main`, `bc58aa8e5`. That is after the Fable whole-branch final review, its fix wave in three rounds (`d56a8f2f4` and `1bfd73334`, `474456920` and `62d346a24`, `a7a844301`), the merge of `bc58aa8e5` and the re-dating (`5c7f2a2e9`). `origin/main` stood at `bc58aa8e5` at the controller's last fetch (:982); this record made none.

`W` below is the SDD folder `.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/`. It is git-ignored and is not part of the tree, so its files are cited by name. Short names: BL `plugins/docs-workflows/scripts/backlog-lines.py`; KD `plugins/docs-workflows/scripts/key-discovery.py`; DV, DC, DW and AUD the `/docs-verify`, `/docs-capture`, `/docs-write` and `/docs-audit` command files; WC `agents/walkthrough-composer.md`; EC `references/docs-audit/evidence-contract.md`; BF `references/docs-audit/backlog-format.md`; UB `references/docs-iteration/unit-brief.md`; BR `references/docs-iteration/backlog-run.md`; FH `references/finish-and-handoff.md`; RNT `references/release-note-types.md`; BKR, BKM and BKM-2 `.claude/rules/docs-workflows-backlog.md`, `-backlog-map.md` and `-backlog-map-2.md`; "the coupling file" `.claude/rules/plugin-updates-coupling.md`; CL `plugins/docs-workflows/CHANGELOG.md`; TF `docs/superpowers/to-fix.md`; "the page" the `/docs-verify` page, `plugins/docs-workflows/docs/commands/docs-verify.md`; S2 `docs/superpowers/specs/2026-11-17-doc-d-g1-sp2-docs-verify-design.md`.

**Where each figure comes from.** Sections 1 to 3, 5, 7 to 9 and 11 were measured on this tree on 2026-12-15, each by the command beside it, and **the traces of section 7 and the runs of section 8 were re-run or written for this record**, at `5c7f2a2e9`. Sections 4, 6, 10, 12 and 13 state the plan, the reports, the reviews and the ledger in `W`, each cited by file and line, each checked against the tree where a sentence says so. Where a measured value and a report's or the ledger's value differ, the sentence says so.

## Where and how it was measured

- **The machine.** 12 cores (`nproc`), Linux 6.18.67, git 2.56.1, Python 3.15.2, and Node 26.14.0 with npm 11.21.3, loaded through nvm (`export NVM_DIR="$HOME/.config/nvm"; . "$NVM_DIR/nvm.sh"`). Claude Code 2.1.347 for `claude plugin validate`. For section 8, the readers F9-D7 names: markdown-it-py 4.3.0 and commonmark.js 0.31.2, vendored in `W/oc-oracle/readers/`, and pandoc 3.12.1.
- **Where.** Every command ran from the worktree root unless it says otherwise. Python ran as `python3 -I`, with `-B` for every harness and `PYTHONDONTWRITEBYTECODE=1` for the scripts the tree ships; no `__pycache__` was left in the worktree, in `W` or in the archives (`find … -name __pycache__` prints nothing). Counts over a tree read git's own objects (`git ls-tree -r`, `git cat-file --batch`, `git show <ref>:<path>`) at the ref named, so they are independent of the working tree. No subagent and no `claude -p` ran. Nothing was fetched, pushed or merged.
- **The remote.** None was reached. Every trace's repository is a throwaway one under the scratch directory, its git calls under a scratch `HOME`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_TERMINAL_PROMPT=0`, an empty `GIT_ASKPASS`, `SSH_ASKPASS_REQUIRE=never`, and `DISPLAY` and `WAYLAND_DISPLAY` unset; no trace needs a remote.
- **Scratch.** `$T` is the session scratchpad's `t411/`, outside the repository. It holds:
  - `head/`, `base/` and `b3/`: `git archive`s of `plugins/docs-workflows` and `plugins/workflows-core` at `5c7f2a2e9`, `bc58aa8e5` and `b84085578`; `ctl/`, BL at `07f39d715` (the head the final reviewed) and at `1bfd73334` (the fix wave before its re-review), as two traces' controls;
  - `bin/`: Task 4.10's trace harness, copied, its directory variable alone changed, and adapted where section 7 says, with `fr.py` and `claimtest2.py` written for this record; `tools/`: `cases.py` (V10c), `sweep4.py` (V11) and `gen_chain.py` (V13);
  - `rv/`: Task 4.7b's reviewer's harness, copied from `W/oc-oracle/review-4.7b/` with its directory variable alone changed, its `readers/` and `cm3/` the links to `W/oc-oracle/`'s, `head/` BL and the plan at `5c7f2a2e9`, and every run's output in `rv/out/` (section 8);
  - `st/`, `ci/` and the trace logs: each self-test's, the chain's and each trace's output.

## 1. The tree

- **V1. The branch, the head, a clean tree.** Commands: `git branch --show-current`, `git rev-parse HEAD`, `git status --short`. Expected: `feat/doc-d-g1-to-fix-b4`, `5c7f2a2e9`, nothing. Result: `feat/doc-d-g1-to-fix-b4`; `5c7f2a2e9da3e42973a365983b8945749d937bb4`; nothing, before the CI run (V13) and after it.
- **V2. `main`: the merge base, and nothing since.** Commands: `git rev-parse origin/main`, `git merge-base HEAD origin/main`, `git merge-base --is-ancestor bc58aa8e5 HEAD`, `git rev-list --count HEAD..origin/main`, and `git show <ref>:<each plugin.json>` and `:.claude-plugin/marketplace.json`. Result:
  - `origin/main` is **`bc58aa8e558fe6cf96c9888e598a00166faf59a5`**, the commit `e0dba47dd` merged (its second parent), and it is the merge base; `git merge-base --is-ancestor` exits 0, and **`HEAD..origin/main` counts 0** — as of the controller's fetch of about 01:30 UTC (`W/progress.md`:982), since this record fetched nothing.
  - On `main`, `docs-workflows` is 1.54.2 and `workflows-core` 1.114.3, in `plugin.json` and the catalog alike, **so 1.55.0 and 1.114.4 are free on `main`**. Open pull requests were not read here; the controller's fetch found none (:982).
- **V3. The commits on top of `main`.** Commands: `git rev-list --count bc58aa8e5..HEAD`, the same with `--first-parent` and `--merges`; `git log --first-parent --reverse --format='%h %s' bc58aa8e5..HEAD`, compared in order with the ledger's list. Result: **65 commits, all 65 on the first-parent chain, 3 of them merges**, each the one the ledger names (`W/progress.md`), in this order:
  - the amendment, with the merge of B79, 5: `64cd02baa` (:644), the merge `ef66d5310` (:650), `1d8dae3a4` (:651), `bae213208` (:656), the controller's `77838cb83` (:657);
  - Task 4.2, 3: `8820e4a9c`, `b0e2d7848`, `cadd61cc2` (:689–:701);
  - Task 4.3, 12: `ea61a2232`, `fbed30dc6`, `14df4a052` (F7-D2's amendment, its code half), `974850940`, `c8167d2e0`, `50b09c3c4`, `003f22cb1`, `e4c692fb4`, `def2388d0`, `3d93764f0`, `9517eb3dc`, `8f607d242` (:705–:760);
  - Task 4.4, 3: `c76cbf477`, `cf8d07c8b`, `7db36c356` (:762–:778);
  - Task 4.5, 7: `ff255db5f`, `74ab2abb1`, `7f84e4c9b`, `a42b011d8`, `0e21fccee`, `1ac398823`, `db53c09c0` (:785–:843);
  - F9's insertion, 2: `8ec7ccb0e`, `84f2ac1b2` (R-BQ) (:845–:855);
  - Task 4.4b, 3: `b5c63f85e` and `32000dd25`, cherry-picked from its side branch's `b5ced930c` and `c23a6f01d`, and the controller's `48e5b00c7` (:850–:857);
  - Task 4.6, 4: `9a535914c`, `fc064d4c4`, `24addede0`, `a6d696708` (:860–:873);
  - Task 4.7, 3: `d7b4c82e7`, `a74778909`, `6b2815130` (:875–:885);
  - Task 4.7b, 3: `a6698546a`, `40389586e`, `8f6f81688` (:888–:900);
  - Task 4.8, with the merge of `214d1fab6`, 5: `b7dfafa25` (:904), the merge `b80f07c28` (:912), `1ef97ead4`, `3cad06ea5`, `6c1b3f6a5` (:919–:925);
  - Task 4.9, 6: the re-plan `ad674e116` (:926), `dcb3330ba`, `3039d73ee`, `f54605a38`, `d5b11705c`, `6ec669dba` (:929–:945);
  - Task 4.10, 2: `ea8cf3f3b`, `07f39d715` (:948–:961);
  - the final review, with the merge of `bc58aa8e5`, 6: the merge `e0dba47dd`, `d56a8f2f4`, `1bfd73334`, `474456920`, `62d346a24` (the three security leads in TF), `a7a844301` (:969–:981);
  - the re-dating, 1: `5c7f2a2e9` (:983).

  5 + 3 + 12 + 3 + 7 + 2 + 3 + 4 + 3 + 3 + 5 + 6 + 2 + 6 + 1 = 65. Task 4.1, the measurement, made no commit (:659–:693). Counting the merged `main` commits, `b84085578..HEAD` holds 250.
- **V4. The files.** Commands: `git diff --stat bc58aa8e5 HEAD | tail -1`, `--name-status` and `--numstat`, grouped by area. Result:
  - **`42 files changed, 6060 insertions(+), 1049 deletions(-)`**, all 42 modified, none added or deleted. This record makes 43.
  - 28 under `plugins/docs-workflows/` (`+4,738 −814`). BL is `+4,195 −540`. The commands: DV `+233 −97`, DC `+56 −46`, DW `+4 −4`, AUD `+1 −1`. The agents: WC `+31 −18`, `capture-reader` and `skeleton-planner` `+1 −1` each. The references: EC `+51 −15`, UB `+25 −12`, RNT `+9 −6`, BF `+4 −4`, FH `+3 −3`, BR `+1 −1`. The pages: the page `+31 −29`, `reference/docs-evidence.md` `+8 −6`, `docs-workflow.md` `+6 −6`, the `/docs-write` page `+5 −6`, `roles-and-phases.md` `+5 −5`, `reference/resume-and-checkpoints.md` `+3 −3`, `reference/agents.md` `+3 −1`, the `/docs-capture` page, `reference/docs-backlog.md` and `workflow.md` `+2 −2` each, `getting-started.md` `+1 −1`. Then CL `+53`, `README.md` `+1 −1` and `plugin.json` `+1 −1`.
  - 3 under `plugins/workflows-core/` (`+12 −2`): `docs/family-map.md` `+1 −1`, its CHANGELOG `+10`, `plugin.json` `+1 −1`.
  - 4 rules files (`+7 −5`): BKR, BKM `+2 −2` each, BKM-2 `+1 −1`, the coupling file `+2`.
  - 6 under `docs/superpowers/` (`+1,301 −226`): the plan `+764 −110`, the design `+469 −97`, TF `+41 −16`, S2 `+16` (its superseded decisions' dated lines), `to-test-on-real-project.md` `+9 −1`, the feature-gaps review `+2 −2`.
  - `.claude-plugin/marketplace.json` `+2 −2`, the two versions.

  28 + 3 + 4 + 6 + 1 = 42. Nothing under `.github/` or `scripts/`, and not `CLAUDE.md`, changed (`git diff --stat bc58aa8e5 HEAD -- .github scripts CLAUDE.md` prints nothing).
- **V5. The GIT-G1 audit against `main`.** Commands: `git diff --stat bc58aa8e5 HEAD -- plugins/workflows-core/references/phase-handoff.md plugins/workflows-core/reference-parts plugins/workflows-core/references/specs-repo-git.md .claude/rules/workflows-core-git.md`; `git diff -U0 bc58aa8e5 HEAD -- 'plugins/*/commands/*.md'`, its changed lines that name `commit-artifacts`, `specs-preflight`, `handoff-to-main`, `require-on-main` or `branch-check`, each read by `--word-diff`. Expected: none (the plan's batch 4 has no GIT-G1 edit). Result: **none**. The first command prints nothing. Two changed command lines name such a token, DV:20 (*The phases, in run order*) and DV:22 (*Ending early*); in each the words that changed are the attestation's and *Can't tell*'s, elsewhere on the line, and the `commit-artifacts` clause is `main`'s, byte for byte.

## 2. The release

- **V6. The versions.** Command: a reader of every `plugin.json` and its `marketplace.json` entry at each ref, by `git show`. Expected: *Release*, "Take the next free versions above `main` at landing" (plan :215); Task 4.9's re-plan, `<X4>` 1.55.0 and `<W4>` 1.114.4 (plan :2451, :2456). Result:

  | Plugin | HEAD `plugin.json` | HEAD marketplace | `main` `bc58aa8e5` | `b84085578` |
  |---|---|---|---|---|
  | `docs-workflows` | **1.55.0** | 1.55.0 | 1.54.2 | 1.53.0 |
  | `workflows-core` | **1.114.4** | 1.114.4 | 1.114.3 | 1.110.2 |
  | `dev-workflows` | 4.73.3 | 4.73.3 | 4.73.3 | 4.72.19 |
  | `product-workflows` | 3.99.10 | 3.99.10 | 3.99.10 | 3.99.5 |
  | `security-workflows` | 0.13.19 | 0.13.19 | 0.13.19 | 0.13.15 |
  | `prose-style`, `guideline-reviewers`, `acli` | 0.8.6, 1.2.13, 0.1.6 | the same | the same | 0.8.6, 1.2.13, 0.1.5 |

  **Two plugins are released**, the two whose files changed (V4): `docs-workflows` its next free minor, `workflows-core` its next free patch; `plugin.json` equals the catalog entry for every plugin. `git diff bc58aa8e5 HEAD -- .claude-plugin/marketplace.json` shows the two version lines and nothing else.
- **V7. The CHANGELOG sections.** Commands: `command grep -n -m3 '^## '` of each released plugin's CHANGELOG; each file's lines before its first section joined to its rest from the second section, compared by SHA-256 with `main`'s whole file; `git grep -c '^## .*Unreleased' HEAD -- 'plugins/*/CHANGELOG.md' | wc -l`. Expected: one new section each, first, dated on landing day (plan :216); the rest byte-equal to `main`'s; no `Unreleased` heading. Result:
  - CL: `## [1.55.0] — 2026-12-15`, CL:8–60 (53 lines), above `main`'s `[1.54.2] — 2026-12-14`;
  - `workflows-core`: `## [1.114.4] — 2026-12-15`, 10 lines, above `[1.114.3] — 2026-12-13`;
  - each file's rest hashes as `main`'s file does, and **0 `Unreleased` headings**. The re-dating `5c7f2a2e9` moved both headings, and `to-test-on-real-project.md`'s batch 4 entry, from 2026-12-14 to 2026-12-15 (:983); the date holds where the merge lands on 2026-12-15 (UTC).
- **V8. The coupling.** Commands: `git diff bc58aa8e5 HEAD -- '.claude/rules/plugin-updates*'`; each bullet's and the file's length by Python `len`, at `b84085578`, `bc58aa8e5`, `1bfd73334`, `62d346a24` and HEAD. Expected: *Coupling*'s two bullets, at the top of *Releases to update together* by `main`'s update-all rule, the rotation moot (Task 4.9's re-plan, plan :2466–:2467). Result:
  - **The two bullets** stand at the coupling file :16, "Update `workflows-core` 1.114.4 with `docs-workflows` 1.55.0", and :17, "Update `docs-workflows` to 1.55.0 on every machine that runs `/docs-workflows:docs-audit`, `/docs-workflows:docs-verify`, `/docs-workflows:docs-write` or `/docs-workflows:docs-capture` …", above `main`'s 1.114.3 bullet (:18). The diff adds those two lines and nothing else.
  - **The lengths**: the file 7,677 on `main` and **9,695** at HEAD, the two-plugin bullet **433** and the machine bullet **1,585**, each with its line feed — the figures fix round 2 reported (`W/final4-fix2-report.md`). At `1bfd73334` they were 9,525 and 1,415, the figures the plan's 2026-12-14 note gives (plan :2532); fix round 2's M-b grew the machine bullet. No history file exists to rotate into: `ls .claude/rules/plugin-updates-coupling*.md` lists the one file.
- **V9. The sizes.** Command: each file measured as `scripts/validate-catalog.py` does, `len()` of the text read as UTF-8, from `git show <ref>:<path>`; `LC_ALL=C.UTF-8 wc -m` gives the same HEAD figures. Expected: `CLAUDE.md` at most 36,000, every rules file at most 20,000. Result:

  | File | `b84085578` | `main` `bc58aa8e5` | **HEAD** |
  |---|---|---|---|
  | `CLAUDE.md` | 35,926 | 34,729 | **34,729** |
  | BKR | 18,008 | 18,314 | **19,986** |
  | BKM | 15,011 | 15,217 | **16,577** |
  | BKM-2 | 13,960 | 14,066 | **14,117** |
  | the coupling file | 18,882 | 7,677 | **9,695** |
  | `.claude/rules/docs-workflows.md` | 19,674 | 14,049 | **14,049** |

  - **`CLAUDE.md` is 34,729, 1,271 under its warning**, and the batch does not touch it; the 1,197 fewer characters since `b84085578` are `main`'s.
  - **All 54 rules files are under 20,000** at HEAD (`git ls-tree --name-only HEAD .claude/rules/`, each measured as above). The largest is BKR at **19,986, 14 under**: Task 4.10's fix round completed BKR:15 to that figure, and the controller's ruling keeps the headroom, a later edit that needs room splitting BKR into a `-2` continuation (:959–:960).
  - **The plugins' descriptions** are all unchanged against `main`, in `plugin.json` and the catalog alike: `dev-workflows` and `product-workflows` 899, `docs-workflows` 896, `security-workflows` 801, `prose-style` 676, `workflows-core` 585, `guideline-reviewers` 528, `acli` 502 — the largest 1 under `DESCRIPTION_WARN = 900` (validate-catalog.py:107). The `docs-workflows` description was re-read against the batch (*Release*, plan :218): its `/docs-verify` clause, "resolves its claims by a code read or a walk", stays true, the attestation questions being asked in the walk.
  - **One agent's description changed**: WC's, from 587 characters to **565** (Task 4.5's fix round 0, `74ab2abb1`, :787, :791), measured by `validate-catalog.py`'s own `frontmatter_description`, 35 under `ENTRY_DESC_WARN = 600` (validate-catalog.py:115). No command's description changed: DW 598, DC 594, DV 592, AUD 553.

## 3. The self-tests

- **V10. `backlog-lines.py`: 316 cases, 31 of them new.** Commands:
  - `PYTHONDONTWRITEBYTECODE=1 python3 -I plugins/docs-workflows/scripts/backlog-lines.py --selftest`, from 00:37:47 to 00:38:51 UTC, and again as CI's step 31 (V13);
  - the same in `$T/base`, the archive of `bc58aa8e5`'s `plugins/docs-workflows`, as the control;
  - `command grep -o '^def case_[a-z0-9_]*'` of BL at `bc58aa8e5` and HEAD, compared with `comm`; and, for each name only HEAD defines, `git log --reverse -S 'def case_<name>(' b84085578..HEAD -- <BL>` for the commit that added it; and the same count of `def case_` at each fix commit.

  Expected: the plan's "309 after batch 4" (:178) and Task 4.11's "309" (:2538) are stale — the final fix wave added cases — so the count was re-derived here: the controller's 316 (:984), and the plan's two dated notes' 313 and 316 (:2532, :2534), each marked `[Task 4.11 re-derives]`. Result:
  - The control: **`selftest: 285 passed`**, exit 0, 285 `ok` lines. BL at `bc58aa8e5` is byte-equal to BL at `b84085578` and at `214d1fab6`, so 285 is batch 3's count.
  - HEAD: **`selftest: 316 passed`**, exit 0, 317 lines, 316 of them `ok`. **316 `def case_`**, none of the base's 285 gone.
  - `def case_` by commit: 296 at `8820e4a9c`, 307 at `c76cbf477`, 309 at `a6698546a` and `07f39d715`, **313 at `1bfd73334`** and **316 at `62d346a24`**, `a7a844301` and HEAD — the two notes' figures, each re-derived.
  - **The 31 only HEAD defines**, by the commit that added each:
    - `8820e4a9c` (Task 4.2), 11: `walk_check_record_refuses_rename`, `walk_check_renamed_gone`, `walk_record_gone`, `walk_record_renamed`, `walk_remove_step`, `walk_rename_name_text`, `walk_restore_blob_guard`, `walk_retarget_expect_rule`, `walk_retarget_label`, `walk_retarget_refused`, `walk_retarget_route`;
    - `c76cbf477` (Task 4.4), 11: `walk_append_onto_no_step`, `walk_attest_append`, `walk_attest_never_rewrites`, `walk_attest_prune`, `walk_attestations_shape_pinned`, `walk_check_attestations`, `walk_new_no_step`, `walk_new_no_step_refused`, `walk_record_attestation`, `walk_record_attestation_refused`, `walk_stamp_clears_attestations`;
    - `a6698546a` (Task 4.7b), 2: `release_drafts_containers`, `release_drafts_separator`;
    - `d56a8f2f4` (the final review's fix wave), 4: `walk_retarget_at_once` (I1: a chain, a swap, one old name taking two new names, two taking one, an unchanged rename beside a change), `walk_check_renamed_no_name` (M1), `walk_check_gone_word_edge` (M2), `walk_invisible_text` (M4);
    - `474456920` (its fix round 2), 3: `walk_check_renamed_untargetable` (N-c), `record_older_format_characters` (M-b), `blank_text_copies_pinned` (M-c).

    11 + 11 + 2 + 4 + 3 = 31, and 285 + 31 = 316. Task 4.4b added assertions and no case (:856). **Each of the 31 prints `ok   <name>` exactly once** in HEAD's run (`command grep -cE '^ok +<name>$'`, run for each). The rounds rewrote several of these bodies after the commit named; they kept their names.
- **V10b. `key-discovery.py`: 77 cases.** Command: `PYTHONDONTWRITEBYTECODE=1 python3 -I plugins/docs-workflows/scripts/key-discovery.py --selftest`, at HEAD and in `$T/base`. Expected: `selftest: 77/77 passed` (plan :172). Result: **`selftest: 77/77 passed`**, exit 0, at both, and again as CI's step 30. KD is unchanged against `main`.
- **V10c. Batches 1 to 3's cases against HEAD's program.** Commands: `$T/tools/cases.py`, which compares BL's definitions at `bc58aa8e5` and HEAD by `ast`; `$T/bin/splice.py $T/base/…/backlog-lines.py $T/head/…/backlog-lines.py`, which executes HEAD's BL as a module and then base's 285 `case_` functions, `CASES` and `selftest` in that namespace, so that every case is base's text and every name a case calls that is not a case is HEAD's; and `$T/bin/splice2.py` on the cases that fail, which reads `_eq` modulo batch 4's added output keys — a new key the case's `want` lacks dropped, its value printed where it is not empty, and a new key whose value the `want` gives otherwise (HEAD's own helper writing its default) taken as the `want`'s, every drop and every such value counted and printed — its key list given the final fix wave's two new `walk-check` keys, `renamed_no_name` and `renamed_untargetable`. Result:
  - 259 of the 285 base cases are unchanged at HEAD; 26 were edited by the batch, none removed. The shared definitions: 3 removed (`RN_INDENTED_RE`, `RN_MARKERS_RE`, `_rd_para`, F9's), 99 added, 52 changed. Of BL's 98 release-path definitions — every `_rd`, `RN_`, `_Rd`, drafts and release name, and `OUTLINE_REASONS` — **none changed by `ast` between `40389586e`, where Task 4.7b's re-review ran its readers and mutants, and HEAD**; the final fix wave's BL edits are the walk verbs', the blank test's and the escapes'.
  - **The splice: `selftest: FAIL, 16 of 285 cases`**, exit 1, from 00:36:25 to 00:37:17 UTC: **269 pass as written**. Of the 16, **14 pass under `splice2.py`**, its drops and values being only `walk-check`'s and `walk-stamp`'s new keys, `retargetable`'s value 18 times among them and once dropped holding `[1, 2, 4]`, from a case whose `want` is `main`'s literal output (`retargetable`, `cleared_attestations`, `renamed`, `renamed_no_name`, `renamed_untargetable`, `gone`, `gone_kept`, `attestations`, `attestation_outcomes`, `attested_no_basis`, `attestation_differs_no_observed`); and **2 fail on intended changes**: `walk_new_captures` (`images_outside_class` is no longer the last key) and `release_drafts_outline_refused` (`OUTLINE_REASONS` holds an eighth word, `nested`). **The same 16 names fail as in Task 4.10's run** (`diff` of the two `FAIL` lists prints nothing), which ran before the final fix wave.
- **V10d. The specs-git self-test and the mutants check** ran as CI's steps 41 and 42 (V13): `specs-git selftest: PASS (2265 checks)` and `mutants: 195 checked, 0 stale`. Batch 4 changes no `workflows-core` script (V4), so both figures are `main`'s.

## 4. Task 4.1: the measurement, and F8 shipped

Statements: the figures are the ledger's (`W/progress.md`:659–:693, and the controller's correction at :957), each sum and ratio below re-computed here; the measurement's own files lie outside `W` and the tree, and were not re-read.

- **The population** (:661): no live project holds drafted user units, so R20's proxy — `kubernetes/website` at `cc19388ff745`, `istio/istio.io` at `084f942a552d` and `gatsbyjs/gatsby` at `0ac6c88a72c4`, each its default branch's commit, resolved once and recorded by `env -u GITHUB_TOKEN gh api` (85 reads). 40 pages, ten of each type, split 4/3/3 by product, with 24 extension pages, of which none was needed; 203 pages skipped by R20's rule, each recorded. Each handoff the controller's, its `roles` one fixed role per product (R-B8).
- **The dispatch** (:662–:664): 50 Opus `general-purpose` composer dispatches in round 1 — the 40 pages and ten repeats — each told to act as WC, under R18's limit (the general-purpose tools; the body read as an instruction).
- **The unusable returns, as corrected** (:957): **6 of 50 first returns were unusable** — 4 LINE-SLIP (how-to-5, tutorial-6, explanation-8, reference-7) and 2 NBSP-QUOTE (tutorial-9, reference-10) — not "7 of 50 (5 LINE-SLIP, 2 NBSP-QUOTE)" as :674 and :691 had it, which counted reference-7's two slipped places apart. Each was re-dispatched once (:665, :670). **3 of the 6 re-runs held** — how-to-5 (:668), tutorial-6 (:669) and explanation-8 (:678, its readers' chunks) — and 3 did not: tutorial-9 and reference-10 again on the no-break space (:670, :672), reference-7 again on its lines (:691). :691's "reruns held 4 of 6" disagrees with the returns the ledger names, which give 3; the three pages dropped and the 37 measured agree with 3. So **37 of the 40 primary pages were measured**.
- **Step 3** (:680): 3,166 claims, 117 covered, **3,049 uncoverable** (117 + 3,049 = 3,166). Pages holding an uncoverable claim, by type: tutorial 9/9, how-to 10/10, reference 8/8, explanation 10/10. Attestable claims on a page holding any: median 58, 90th percentile 146, maximum 412.
- **Step 4, R19's rate** (:681): **1.29%** — 39 of 3,016, the entries either reader judged walkable over those either classed 1 to 3 or `unclassed`; 1.13% (34 of 3,004) on the both-readers denominator. Odd half 2.29% (22 of 960; 22 of 956, 2.30%, on both), even half 0.83% (17 of 2,056); 22 + 17 = 39 and 960 + 2,056 = 3,016. Walkable: the first reader 28, the blind reader 27; walkable agreement 3,024 of 3,049 (99.18%), class agreement 2,677 of 3,049 (87.80%); 25 disagreements.
- **Per class** (:682), either reader walkable over the entries, by the first reader's class (the blind reader's in brackets): class 1 2/504 (2/494), class 2 17/1,959 (17/1,655), class 3 0/38 (0/39), `unclassed` 20/514 (15/817), class 4 0/4 (0/4), class 5 1/30 (6/40). Each reader's classes sum to 3,049. The highest attestable rate is `unclassed`'s by the first reader, 3.89% (:692), far from a majority, so **no class leaves the attestable set**.
- **Stability** (:684): over the ten repeated pages, the exact-quote Jaccard of the uncoverable sets has median 0.65, minimum 0.25 (reference-2, two or three entries), maximum 0.88. It decides nothing.
- **Exit rate per type** (:685), pages holding a class 4 or 5 entry (first reader / blind / either), against today's every page holding an uncoverable claim: tutorial 1/9, 4/9, 4/9 (9/9); how-to 3/10 each (10/10); reference 2/8, 1/8, 2/8 (8/8); explanation 2/10, 3/10, 3/10 (10/10). The class-1 count of claims an ARD states is not measurable on the proxy (:686).
- **The decision** (:692): at most one in ten, so **F8 shipped**: Tasks 4.4 to 4.7 ran, with Task 4.4b, and no tightening round. The brief's *Where F8-D3's stop fires* paragraph does not apply.
- **The same figures elsewhere**: CL's *Known limits* (1.29%, the median 58) and the PR text's *Task 4.1* section each equal the ledger's.

## 5. The sweep's counts

- **V11. The batch's sweep, and the final fix wave's refinement-7 rows, counted.** Command: `$T/tools/sweep4.py .`. It covers claim-sweep refinement 4's scope at each ref — `plugins/` with every `CHANGELOG.md`, counted apart as history; the root `README.md`; `CLAUDE.md`; `.claude/rules/`; and `docs/maintainers/` — and nothing under `docs/superpowers/`. It collapses every whitespace run to one space in each file and in the literal, and counts non-overlapping hits. Each count is "outside history (+ in a CHANGELOG)". Expected: the plan's *The sweep*, batch 4's rows (:242–:257), each "→" the after-count outside `CHANGELOG.md`; and each fix round's refinement-7 table, `W/final4-fix-report.md`, `-fix2-report.md` and `-fix3-report.md`, re-counted at HEAD.

  *The plan's batch-4 rows*, at `b84085578` (where the plan counted them), `main` and HEAD:

  | Literal | `b84085578` | `main` | **HEAD** | Plan's after |
  |---|---|---|---|---|
  | `never a step rewritten, renumbered or removed` | 1 (+1) | 1 (+1) | **0 (+1)** | 0 |
  | `no copy of a walkthrough is taken`, `takes no copy of a walkthrough` | 1 each | 1 each | **1 each** | 1 each, each gaining its exception |
  | `never among them` | 9 | 9 | **10** | 10 |
  | `is mended by hand first` | 2 (+1) | 2 (+1) | **0 (+1)** | 0 |
  | `stays blocked until you mend it by hand` | 1 | 1 | **1** | 1 |
  | `since no run rewrites a step`, `none rewrites a step`, `stays blocked on every run` | 1 each | 1 each | **0 each** | 0 each |
  | `observed in a walk` | 3 (+2) | 3 (+2) | **0 (+2)** | 0 |
  | `observed or attested` | 0 | 0 | **4 (+1)** | 4 |
  | `walked or read` | 5 | 5 | **4** | 4 |
  | `takes no token`, `writes no token` | 1, 2 (+1) | the same | **1, 2 (+1)** | each read |
  | `no walkthrough step can express`, `1 to 200 steps` | 1 (+1), 1 | the same | **1 (+1), 1** | each read |
  | `less two keys` / `less three keys` | 4 / 0 | 4 / 0 | **0 / 4** | 0 / 4 |
  | `holds no step` | 14 (+1) | 14 (+1) | **21 (+1)** | each read |
  | ``carries no `steps` `` | 1 | 1 | **0** | 0 |
  | `no step expresses` | 22 (+3) | 22 (+3) | **23 (+4)** | 21 |
  | `no walkthrough step expresses` | 8 | 8 | **7** | 7 |
  | `no step can express` | 6 (+1) | 6 (+1) | **11 (+3)** | 6 |
  | `no step can observe` | 7 (+2) | 7 (+2) | **13 (+3)** | 3 |
  | `such as an explanation page` | 7 (+1) | 7 (+1) | **0 (+2)** | 0 |
  | `rationale no walk observes` | 5 | 5 | **0** | 0 |
  | `is not attestable` | 0 | 0 | **15** | 10 |
  | `only another role can observe` | 0 | 0 | **19 (+5)** | 19 |
  | `Write these steps` / `Write these entries` | 9 (+4) / 0 | the same | **9 (+4) / 9 (+2)** | 9 / 9 |
  | `The outline models no list item or block quote` | 1 | 1 | **0** | 0 |
  | `modelling no list item or block quote`, `A list item or a block quote can make a version's page differ`, `a list item left empty` | 1 (+1), 1 (+1), 2 (+1) | the same | **0 (+1) each** | 0 outside history |
  | `list items and block quotes unread`, `_rd_para`, `RN_MARKERS_RE`, `RN_INDENTED_RE` | 2, 6, 2, 3 | the same | **0 each** | 0 |
  | `"fence", "comment", "html")` / `"html", "nested")` | 2 / 0 | 2 / 0 | **0 / 2** | 0 / 2 |
  | `an HTML comment or a raw HTML block is a heading` | 1 | 1 | **0** | 0 |
  | `OUTLINE-CONTAINERS` | 0 (+1) | 0 (+1) | **0 (+2)** | 2 in the CHANGELOG |
  | `drafts' bytes`, `a blank line before each` | 18 (+4), 4 | the same | **18 (+4), 4** | each read, 4 |
  | `frozen` | 350 (+79) | 349 (+79) | **349 (+79)** | its two sites re-read: EC's, now EC:188, "the steps, their five verbs, `target`, `expect` and the three outcomes — is frozen here", true; `docs-workflow.md`:163's now "The steps' format is fixed now …; what the format has gained since for a person alone, the claims a walker attests, is one no driver runs" (Task 4.8, `b7dfafa25`) |

  **Four rows stand above the plan's after-count**, and each equals the after-count Task 4.8 dispositioned (`W/task-4.8-report.md` :115–:122, :135): `no step expresses` 23 (`reference/agents.md`:29's note, a `/docs-capture` context), `no step can express` 11, `no step can observe` 13 (the page's :118 and :131, `docs-workflow.md`:211, `docs-evidence.md`:61 and :92 twice, `README.md`:22, each naming a claim the run asks you to attest) and `is not attestable` 15 (BKM:21). Task 4.10's review read all 83 live hits of those four rows and `holds no step` and found every one true (`W/task-4.10-review.md` :91–:106). The final fix wave moved none of them: each count, and `holds no step`'s, is the same at `07f39d715`, Task 4.10's last commit, and at HEAD.

  *The final fix wave's refinement-7 rows*, at the round's base, its head and HEAD, each against the report (the reports count over the same scope, CHANGELOG hits included):

  | Round | Literal | Base | Round's head | **HEAD** | Report |
  |---|---|---|---|---|---|
  | 1 (`e0dba47dd` → `1bfd73334`) | `the copy the line names`; `from its copy at <copy path>` | 1; 1 | 0; 0 | **0; 0** | 1 → 0 each |
  | 1 | `with its bracket`; `second form's bracket`; `its bracket as Phase 10` | 2; 1; 1 | 0 each | **0 each** | → 0 each |
  | 1 | `fourth form` | 0 | 7 | **7** | 0 → 7 |
  | 1 | `commit it or restore it` | 4 | 4 | **4** | 4 → 4 |
  | 1 | `restore it from git` | 3 | 4 | **6** | 3 → 4 |
  | 1 | `names the copy` | 17 (+3) | 20 (+4) | **20 (+4)** | 20 → 24, CHANGELOG hits included |
  | 1 | `` `Removed: step <n> `` | 1 (+1) | 1 (+1) | **1 (+1)** | 2 → 2 |
  | 1 | `now reaches what follows`; `states a claim about` | 1; 3 | 0; 0 | **0; 0** | → 0 each |
  | 1 | `walk-retarget --repo '<top>' --id '<wid>' --n`; `--n '<n>'` | 1; 3 | 0; 2 | **0; 2** | 1 → 0; 3 → 2 |
  | 2 (`1bfd73334` → `62d346a24`) | `holds what the verify commit's walk verbs wrote` / `held what …` | 1 / 0 | 1 / 1 | **1 / 1** | 1 → 1 / 0 → 1 |
  | 2 | `look at it first` | 0 | 3 | **3** | 0 → 3 |
  | 2 | ``refused `blob` `` | 1 | 1 (+1) | **1 (+1)** | 1 → 2 |
  | 2 | `did not run or did not finish`; `names git as the one remedy` | 1 (+1); 1 | 0; 0 | **0; 0** | 2 → 0; 1 → 0 |
  | 2 | `commit it or restore it from git` | 4 | 4 | **4** | 4 → 4 |
  | 2 | `alphanumeric boundar`; `a record edited by hand is refused` | 8; 2 | 0; 0 | **0; 0** | → 0 each |
  | 2 | `as whole words` | 4 | 2 | **2** | 4 → 2 |
  | 2 | `any other script` | 0 | 7 (+1) | **7 (+1)** | 0 → 8 |
  | 2 | `renamed_untargetable` | 0 | 19 (+1) | **19 (+1)** | 0 → 20 |
  | 2 | `blank_text` | 0 | 44 | **43** | 0 → 44 |
  | 3 (`62d346a24` → `a7a844301`) | `the last of them in a state not known` | 0 | 2 (+1) | **2 (+1)** | 0 → 3 |
  | 3 | `look at it first` / `Look at the walkthrough first` | 3 / 0 | 3 / 1 | **3 / 1** | 3 → 3 / 0 → 1 |
  | 3 | `what changed it since is not this run's`; `a step renamed its own name among them` | 0; 0 | 1; 1 | **1; 1** | 0 → 1 each |
  | 3 | `so that the line never says`; `retargeted steps whose old name`; `not blank_text(ls` | 1; 1; 1 | 0 each | **0 each** | → 0 each |
  | 3 | `more than whitespace and format characters` | 17 | 19 | **19** | 17 → 19 |

  **Every row reproduces its report**, CHANGELOG hits counted as the reports did, and two have moved since, each by a later round of the same wave: `restore it from git` 4 → 6, round 2's M-a giving the `copy` refusal's own ending, "restore it from git, and never commit it as it stands", in DV:69 and the page :175; and `blank_text` 44 → 43, round 3's N-2 reverting DC:638 to the notes-structure test (`not blank_text(ls` 1 → 0). The report's `` `walk-retarget … --n` `` is counted here as DV:1205's whole call at `e0dba47dd`, the one prose hit; the CLI usage line and the parser tuple that also changed are BL's.

## 6. Where the plan's wording is stale: the shipped form

Batch 4 wrote its rulings back into the plan as dated notes (the header), so most stale lines carry their own correction. Each line below is the plan's, the shipped form, and the ruling. Commands: `git grep -n -F` of each line's fixed text at HEAD, V11's counter, and section 9's check.

- **The test count**: Task 4.11's "Its expected self-test is 309" (:2538) and *Gates*' "309 after batch 4" (:178): **316** (V10), by the controller's ruling (:984). The plan's two dated notes on the final fix wave (:2532, :2534) give 313 and 316, each marked `[Task 4.11 re-derives]`: both re-derived (V10), and the markers stand in the committed plan, since this record's commit changes this file alone.
- **`check-questions`**: "stays at 40" (:118) and "prints 40, in every batch" (:171): **41**, since `main`'s `/fix`, as Task 4.9's re-plan note says (:2451, its Step 5 :2470) (V13).
- **The versions**: the head note's "Today's values … `<X4>` 1.54.0 and `<W4>` 1.110.4" (:1824): **1.55.0 and 1.114.4**, by Task 4.9's re-plan (:2451, :2456); *Exact copy* keeps the placeholders.
- **The coupling rotation** (*Batch 4's coupling rotation*, :909; *Budgets*' coupling row, :275 and :286; the head note's *Worktree and budgets*, :1825): **moot**, `main` having deleted every history file (:2467); the bullets go at the top (V8).
- ***Shared names*' `walk-retarget` row** (:355, `walk-retarget --repo <top> --id <wid> --n <n>`, its object per step): **one call, no `--n`**, the object `{"retargets": […], "ambiguous": […], "blob"}` (BL:426–:455), by the final review's I1, whose dated note says the Afters that give `--n` "are the plan as written, not as landed" (:2529).
- **The sweep's expected after-counts** for four batch-4 rows (:248, :250, :251 and :254): Task 4.8's dispositioned counts (V11).
- **Twelve *Exact copy* items** the final fix wave changed after Task 4.10 folded the plan (section 9).
- **Task 4.11's *Where F8-D3's stop fires*** (:2540): moot, since F8 shipped (section 4).

## 7. The traces

**Re-run or written for this record**, at `5c7f2a2e9`, on the archive of its `plugins/docs-workflows` and `plugins/workflows-core` (`$T/head`), each fixture a throwaway repository under `$T/tr/`, every git call under the scratch environment of *Where and how it was measured*. Task 4.10's harness (its `bin/`) was copied and re-run; its outputs are compared below with its own logs of Task 4.10's run, on the archive of `6ec669dba`, whose plugin files `ea8cf3f3b` and `07f39d715` leave as they are, each log normalised for times, temporary names and object ids. Every agent return is a held file; no agent was dispatched.

**Which code changed since Task 4.10's traces, so what was adapted.** The final fix wave changed `walk-retarget`'s call (I1: one call, no `--n`), `walk-check`'s output (two keys), the gone test (M2, I-B), the blank test and its thirteen inline copies in DV's and DC's programs (M4, M-c), the record's form (M-b), and DV's stop forms (I2, I-A, M-a, R-1). No trace of Task 4.10's harness calls `walk-retarget`; two needed changes:
- **T-T15** located DC's two coverage programs by their line numbers (DC:1348, DC:1604), which the wave moved (now DC:1356, DC:1613): it now locates each by its entry test's text, `return k == {"uncoverable"} and line(x["uncoverable"], False)`, which stands in exactly two programs, and diffs each against `main`'s; and its folder-form leg runs the program's own `blank_text` line beside its `line` and `entry` definitions, which now call it.
- **The splice's `splice2.py`** takes `walk-check`'s two new keys as additions (V10c).

**Batches 1 to 3's traces**, by the splice (V10c): `main`'s 285 cases, which hold batches 1 to 3's program-level traces — batch 3's 25 release cases among them — against HEAD's program: 269 pass as written, 14 modulo the new keys, 2 fail on intended changes, as in Task 4.10's run.

**F9's traces, T-O1 to T-O3, and batch 3's T-W traces under F9** (`trace_w.py`, each beside `main`'s BL, byte-equal to 1.54.1's and 1.53.0's): **every outcome as in Task 4.10's run** (the normalised logs are equal).
- **T-O1**, a scope comment inside a bullet: HEAD refuses the listing and `--title 1.0` alike, exit 3, `nested` at line 9, where `main` took the file and split the draft there; DW unit test 9's program (DW:202) over HEAD's print exits 3 with it; `DOCS_WRITE_RELEASE_SHAPE`'s line stands at DW:223.
- **T-O2**, two PRD folders, the second's first draft indented: in path order [A, B] the body holds `<!-- -->` between the two drafts, where `main`'s joined them; in [B, A], no separator and the same body as `main`'s. `release-page` writes the page, which ends with the body's bytes, its SHA-256 the printed one.
- **T-O3**, `/docs-audit` step 4's reading, a bullet's fenced sample holding `  # 2.0`: the listing is `['1.0']` at both; the fence on the bullet's own line, and `  # 2.0` in a bullet's text, each `version-text` at `main` and `['1.0']` at HEAD.
- **T-W3, T-W4, T-W5, T-W7, T-W9, T-W10** (and T-W10's sample under a bullet, listing and body) **and T-W28**: each the same at both. **Two bullet drafts in one section** now take the separator, where `main` joined them into one list — F9's intent; two prose drafts, the same at both. 12 of the 18 comparisons agree, and each of the six that differ is one of the above.

**The attestation and the composer's return, T-T14, T-T13, T-T15 and T-T10** (`tt.py`, `tt10.py`, each program taken from the command's own bytes at HEAD; the verbs HEAD's script):
- **T-T14**, the return test's write condition and file check: **6 of 6 as the plan states** — compose, every entry attestable, `steps: []`: exit 0, `spec.json` written; compose, one entry `other-role`: exit 1, `write`; extend, nothing appended, one new attestable entry: `attest.json`; extend, nothing new: no file; extend onto `steps: []` with one entry: `spec.json`; the same with no entry: exit 1, `file`.
- **T-T13**, extend on a page that gained one sentence of why: the claims' read holds `attestations: []`; the return held, `attestations_appended [1]`; `walk-attest --from` appends the entry alone, the walkthrough's old bytes kept, and `walk-check` then lists it unanswered.
- **T-T15**, `/docs-capture`'s two return tests: the record form's program holds a return with no `class` (exit 0) and refuses one with a class (exit 1, `coverage`); the folder form's entry test, its own lines, gives `True` and `False`. **One leg's outcome changed**: Task 4.10's "byte-equal to 1.54.1's" is now **False** for both programs. Each differs from `main`'s in three lines alone — `unicodedata` imported, the one-line `blank_text`, and `blank_text(v)` for `not v.strip()` in `line` and in `step` — the final wave's M-c (`474456920`), which held every text a person or an agent writes to more than whitespace and format characters. R-B1 still holds: neither program reads `class` otherwise, and its outcomes are Task 4.10's.
- **T-T10**, a pure-rationale explanation page: **9 of 9** — the return holds two attestable entries and no step; `walk-new` writes `steps: []` with them; `walk-stamp`; each attestation answered `True` by `walk-record --attestation`; the move test's read lists both attested; the keep program keeps both, so no prune; a held file whose digest is not the one step 3 kept is refused `changed`; the move.

**sp2's T-U1 and T-E1, sp3's T-V1** (`tu1.py`, `claimtest.py`, `claimtest2.py`):
- **T-U1**, a composed walk to `verified`: **all legs pass** — the return held with two steps appended and nothing attestable; `walk-new`, `walk-stamp`, two `walk-record`s; the move test's read passes, and Phase 10 step 3 makes no verb (no step in `renamed` or `gone`, no entry); the move; one commit holds the walkthrough and the backlog.
- **T-V1**, a captured unit's drafted page extended: every claim covered by the capture's steps, nothing appended, so no composed-steps question and no step 5; the capture's slot filled, so never asked.
- **T-E1**, an engineering unit's read: Task 4.10 found *The read* unchanged; at HEAD one program in it changed, the claim test (DV:363–:371), by M-c. DV's claim test, run from its own bytes on held files at HEAD and at `main`: a quote on its line exits 0 at both; a quote one line off (LINE-SLIP) and a quote with U+0020 where the page holds U+00A0 (NBSP-QUOTE) exit 1 at both; **a quote of U+200B alone, on its line, exits 0 at `main` and 1 at HEAD**, M-c's intended change. The rest of T-E1 is prose and was traced by citation, as at Task 4.10.

**Task 4.10's fail-closed probes** (`failclosed.py`): **34 of 34**, each as at Task 4.10 — a blank, spaces-only or missing basis listed in `attested_no_basis` and refused by `walk-record` (exit 2); `gone` on a digest-shaped target (exit 3, `result`); `walk-restore` with `--blob` or `--was` outside `OBJECT_ID` (exit 2), the control exit 0; an unknown, empty, absent or wrong-case class refused `coverage`; a scope comment nested in an item or a quote refused `nested` by the listing, `--title` and the body call; `- <script>` refused `html`, its closed control accepted; 10,000 block quotes on one line read in 0.90 s (1.14 s at Task 4.10); the step guard at 1.00, 3.50, 1.50, 1.50 and 3.27 steps a byte on its five texts; a fence left open in an item followed directly by `<!-- -->`, its blank lines kept.

**The final review's own cases**, written for this record (`fr.py`; HEAD's BL run as the command runs it, beside a control): **13 of 13 as stated.**
- **A two-rename chain** — step 1 (`differs`) expects `Save`; step 2's button `Save` renamed `Store`; step 3's button `Store` renamed `Keep`. HEAD's one `walk-retarget` call: exit 0, step 1's expect `Store`, step 2's target `Store`, step 3's `Keep`, nothing ambiguous. **The control**, `07f39d715`'s per-step calls (`--n 2`, then `--n 3`): step 1's expect ends `Keep` — the final's I1, reproduced.
- **A swap** — step 1 `A` renamed `B`, expecting `B`; step 2 `B` renamed `A`, expecting `A`. HEAD: step 1 targets `B` expecting `A`, step 2 targets `A` expecting `B`. The control: both expects end `A`, a value one call wrote read again by the next.
- **The gone test in Japanese** — step 2's button `保存` answered gone; step 3 waits for the text `保存ボタンが表示される`. HEAD: `gone_kept` `[{"n": 2, "why": "expect", "by": 3}]`, and `walk-remove --n 2` refuses `kept`, exit 3, nothing written. **The control**, `1bfd73334`'s alphanumeric-boundary rule: `gone_kept` empty and the step removed, exit 0 — re-review 1's I-B, failing open. And `OK` against `Booking saved` (not named), `Click OK.` (named), `OKάρτα` (a Greek letter after it: not named), `저장OK을` (Korean around it: named), each as I-B's rule says.
- **The fourth form's routes.** Its routes are the stops DV:76 lists once a Phase 10 verb has run; the prose was read against DV:69 and :76, and the program legs that tell the alternatives apart were run, after `walk-retarget` exited 0 on a committed walkthrough whose copy was taken first: `walk-restore` with the last blob and the copy's own writes the copy back, exit 0, the walkthrough the copy's bytes (the record's hold then reads it, the third alternative's route where it changes after); a walkthrough changed after the verb makes `walk-restore` refuse `blob`, exit 3, nothing written — the fourth form's second alternative; a copy changed after it was taken makes it refuse `copy`, exit 3, nothing written — the second form's own cause, git the remedy (M-a). A verb that does not finish, the first alternative, was not simulated.

**Not re-run**: batch 3's own harness (`t310/`) and batches 1 and 2's no longer survive; the splice, `trace_w.py` and the self-test's release cases stand in for their program legs (*What was not verified*).

## 8. F9-D7's readers and the mutant pass, re-run on the branch

**The harness**: Task 4.7b's reviewer's, durable at `W/oc-oracle/review-4.7b/` and copied to `$T/rv/` with its directory variable alone changed; its readers `W/oc-oracle/readers/` (markdown-it-py 4.3.0, commonmark.js 0.31.2) and `W/oc-oracle/cm3/`; pandoc 3.12.1. **The script under test is the shipped BL at `5c7f2a2e9`** (`BL_PATH` the archive's, byte-equal to the worktree's), never `W/oc-oracle/bl.py`, which is batch 3's snapshot and serves only as the harness's batch-3 column. The adapters assert, line by line, that the shipped model's result, state and steps equal the prototype's; `CM_PROTO` names the prototype with the re-review's empty-marker flag, `W/oc-oracle/cm.py`'s copy. The seeds and counts are the reviewer's: 20,000 bodies a run, 40,000 for the refusal runs, 3,000 ordinary files; `QB_P=0.4` on the `_qb` seeds. The runs took 00:45:27 to 00:49:58 UTC in six lanes, the refusal runs again at 40,000 after a first pass at 20,000 (below), and the mutant pass 00:52:16 to 00:56:59 with six workers. Each new output is compared with the reviewer's file in `W/oc-oracle/review-4.7b/out/` — its `_emptym2` version where the re-review re-ran one.

**Why the figures should not move**: none of BL's 98 release-path definitions changed by `ast` between `40389586e`, the head the re-review measured, and HEAD (V10c); the final wave's BL edits lie elsewhere, and `d5b11705c` changed a comment.

**The readers' agreement**, new beside old:

| Run | `40389586e` (the review, the re-review) | **`5c7f2a2e9`** |
|---|---|---|
| three2 8401 | all agree 19,978; markdown-it-py only 1 (M1); pandoc only 21 (lone tag); both 0 | **the same, byte for byte** |
| three2 8402 | all agree 19,973; markdown-it-py only 1 (M1); pandoc only 25; both 1, flagged M2 by the re-review's harness | **the same, byte for byte** |
| three2 8451_qb | all agree 19,987; pandoc only 13; nothing else | **the same, byte for byte** |
| cmjs_three 8401, 8402, 8451_qb | commonmark.js differs on 0, 0, 0 | **0, 0, 0, byte for byte** |
| sep_check3 | 45 rows, 0 bad | **the same, byte for byte** |
| fuzz3, seven seeds (lines 8101, 8102, 8151_qb; drafts 8201, 8202, 8251_qb; nocont 8301) | 0 divergences outside M0–M4 (8202 and 8251_qb one each, M2); body problems only in flagged shapes; unequal drafts only in flagged files (3 and 1); separators 40, 36, 8, 584, 634, 265, 50 | **the same, byte for byte** |
| cmjs_check3, the same seven | outline differences 0, body problems 0, unequal drafts with the separator 0; without it 68, 61, 14, 1,052, 1,152, 483, 100 | **the same, byte for byte** |
| ordinary 8601 | 3,000 files; batch 3 refuses 1,355 (`version-text`), shipped 0; 0 divergences; 0 separators; 30,138 drafts | **the same, byte for byte** |
| refusal 8501 / 8551_qb (40,000) | 17,581 / 18,826 refusals; markdown-it-py leaves 1 / 6 unconfirmed (8551: nested 4, comment 1, html 1), each flagged, commonmark.js confirming each | **the same totals and the same unconfirmed refusals**; the flagged/unflagged split moves by 1 to 3 within `fence`, `html` and `nested` |

- **The refusal runs.** The first review ran them with the prototype before the re-review's empty-marker flag, and the re-review did not re-run them. Under that flag 1 to 3 confirmed refusals per reason gain the `m2` flag, and nothing else moves; run again with the earlier prototype (`CM_PROTO` its `cm_proto.py`), all four outputs equal the review's byte for byte. A first pass at 20,000 bodies gave about half the refusals (8,914 and 9,470 in all): the review's count was 40,000.
- **The lockstep**: every run's line "lines held equal to the prototype" equals the old file's — 16,922,548 lines over the 26 runs that print one, each line's result, state and steps the prototype's.
- **The step guard and timing** (`pure/guard3.py`, `pure/guard3b.py`, `timing/timing7.py`): steps per byte identical to `W/oc-oracle/out6/guard3_final.txt` on all nine texts and five models (the linear column 1.00, 3.50, 1.50, 1.50, 3.27); `guard3b`: the linear model passes all five texts, and each quadratic form fails one at least (walk text 2; slice texts 1, 2, 4, 5; rescan text 4; blankq text 5), as at the review; `timing7`: **worst F9 doubling ratio 2.07** against the 2.5 limit (the review's 2.06), shapes 1.99 to 2.07, at a load of about 2.3.
- **The plan's fixture block**, by the pure adapter on HEAD's BL with HEAD's plan: **142 checks, 0 bad** (the re-review's 142).

**The mutant pass** (`mut_bl2.py`: 108 patterns, each found exactly once in HEAD's BL; each mutant applied to a copy and run by A, the plan's fixture block over the pure adapter, and B, the copy's own 27 release self-test cases; the unmutated copy 142/0 on A and 27/0 on B), new beside old:

| Group | `40389586e` (the re-review) | **`5c7f2a2e9`** |
|---|---|---|
| 41 | A 37, B 39, either 39; survived #9, #38 | **the same** |
| 13 | 13, 13, 13; none | **the same** |
| 17 | 12, 12, 12; #59, #61, #67, #68, #69 | **the same** |
| 10 | 7, 8, 8; #73, #80 | **the same** |
| R-BQ | 12, 12, 12; #93 | **the same** |
| **The 94** | A 81, B 84, either 84; **10 survive, exactly the named equivalents** | **the same** |
| X (the review's 14) | 11, 13, 13; **X102 survives**, equivalent | **the same** |

Every one of the 108 rows — its A and B verdicts, its fixture count and its failing case names — is identical to the re-review's output (`diff` prints nothing), and no mutant is killed by A alone. **The equivalents**, as the plan names them (:2379, and X102 at :2381) and the review ruled them: #9 (code continues only on indent), #38 (a list item opens at 4+ columns), #59, #61, #67, #68, #69 (the cursor's cached run, a list outliving its item, a separator before the first draft, a tail taken at blank lines, a superseded note's tail), #73, #80 (the fence tail at the top level, blank lines carried past a marker), #93 (no step counted on a blank rest) and X102 (no fresh model at a `##` heading, which changes only a counter no production code reads).

## 9. *Exact copy*, against the tree

Command: `$T/bin/paircheck.py . HEAD 680 871`, Task 4.10's pair check over plan :680–:871 (F7, F8, F9 and *Coupling*), which counts every `` `X` becomes `Y` `` pair and every quoted Before/After pair wrap-insensitively over `plugins/`, `.claude/rules/`, `docs/superpowers/` (the plan excluded), the root `README.md`, `CLAUDE.md` and `docs/maintainers/`; `linecheck.py` on the same lines, for every span of 30 characters or more that is no pair's side, and every fenced block and quoted insert; `quotes.py`, for F9's double-quoted inserts; each also at `07f39d715`, Task 4.10's last commit and the head the final review read, as the control. The plan has changed since `07f39d715` only by three dated notes, after Task 4.9 (:2486) and before Task 4.11 (:2528–:2534), so every line number before :2486 is the same at both.

- **At `07f39d715`: 118 pairs, 0 flagged** — every After once in each file holding it, no Before left outside history — as Task 4.10's fold left it.
- **At HEAD: 118 pairs, 7 flagged; and 5 more spans that stood at `07f39d715` stand no more.** Each moved by the final fix wave, each named here with the dated plan note that covers its subject:

  | Plan line | Item | Moved by | Covered by |
  |---|---|---|---|
  | :701, first pair | DV:68's second form, its bracket "or, after the verify commit's <retarget \| removal \| prune>, from its copy at <copy path>…" | `d56a8f2f4` (I2: the fourth form) | the 2026-12-14 note (:2528), I2 |
  | :701, second pair | DV:68's opening alternation `<its state is not this run's \| the copy at <copy path> …>` | `474456920` (M-a: the `copy` refusal's own cause) | the 2026-12-15 note (:2534), M-a |
  | :702 | DV:75's "with the second form's bracket, which names the copy Phase 10 took" | `d56a8f2f4` (I2: DV:76's fourth-form rule) | :2528, I2 |
  | :696 (span) | the report's `Removed: …, and step <m> now reaches what follows.` | `d56a8f2f4` (M3: built from `expect_set`) | :2528, M3 |
  | :697 (span) | `Step <n> stays blocked: … step <m>'s expect states a claim about it …` | `d56a8f2f4` (M2: "names it", the whole-word rule) | :2528, M2 |
  | :709 (span) | `<step <n>'s <retarget \| removal> \| the prune>` | `d56a8f2f4` (I1: one retarget call names no step) | :2528, I1 |
  | :710 (two spans) | `<walk-retarget \| walk-remove> on step <n>` and its prune form | `d56a8f2f4` (I1: `<walk-retarget \| walk-remove on step <n> \| walk-attest --prune>`) | :2528, I1 |
  | :723 | the page :117, the rename typed again | `d56a8f2f4` (M1/M4: "one line of up to 500 characters that shows something, more than spaces and invisible characters …") | :2528, M1 and M4 |
  | :724 | the page :120, the gone question's fourth condition | `474456920` (I-B: "names it — as a whole word where the text around it is in Latin, Greek or Cyrillic letters, … and anywhere at all in any other script") | :2528, M2; :2534, I-B |
  | :725 | the page :129, the prepare's checklist | `d56a8f2f4` (M1: "never a `sha256:` digest") and `474456920` (N-c: "a `renamed` on any other step is not applied") | :2528, M1; :2534, N-c |
  | :727 | the page :191 (*Limits*), "A walked step changes only on your answer" | `d56a8f2f4` (I1: every rename made at once, the chain and the swap, an ambiguous value left and named) | :2528, I1 |

  **None is uncovered by subject**: each lies in a finding the two notes name. **None is covered by line**: the notes name findings, not plan lines, and the one sentence that names *Exact copy* Afters as "the plan as written, not as landed" (:2529, I1's) names those that give `walk-retarget` `--n '<n>'`, of which *Exact copy* holds none — the one such text is *Shared names*' row, :355 (section 6). So a reader of :696–:727 finds no pointer beside them to the shipped text. The second pair at :701 leaves its Before standing once in DV, inside the new fourth form ("no record commit is made, since its state is not this run's: the walkthrough <holds …"), which `d56a8f2f4` wrote; it is no edit left unapplied.
- **The other non-pair items**: 52 spans count 0 live at both refs — placeholders (`<X4>`, `<W4>`), the `W` file citations, quoted Befores, the program fragment's lines, the fixture comment — as at Task 4.10.
- **F9's inserts** (`quotes.py`): :841 and :843 stand in RNT; :847 (the `/docs-write` page's *Outputs*), :853 (CL's item) and :859 (the to-test check) differ from the tree at `07f39d715` and at HEAD alike, covered by Task 4.9's dated as-landed notes (:2472–:2484), as Task 4.10's report and the 2026-12-14 note say.

## 10. The reviews, and what became of each finding

Statements. Each verdict, finding and disposition is the review file's and the ledger's (`W/progress.md`, the line named); none was re-derived here, and each fix commit is on the branch (V3). **Who reviewed:** by the maintainer's routing of 2026-12-07, Fable made the design-and-plan reviews — the amendment's (`a3cacdd12f4a8d670`, :646) and F9's draft and its re-review (`a51749a6441d96cb1`, :782, :814) — and the whole-branch final (`a298f7add6c2f5d5c`, :963); every task review and re-review, the amendment's re-review, the merge review and the final's scoped re-reviews were Opus. The batch's pre-flight was an Opus read-only pass (`abc794cfc652c5869`, :636–:637), and Task 4.1's two readers' seats were Opus agents, the second blind (:666).

**The amendment** (`64cd02baa`, :644): Fable review, Ready with fixes, 0 Critical (`W/b4-amend-review.md`, :649): **I1** the page's :120 false under F7; **I2** DV:500's mode check before the new write condition; **I3** the prepare's consent; **I4** the bracket after a `copy` refusal; **I5** the write-call enumeration lacking the new verbs; **I6** the recorded-answers question; **M1–M8**, Nits. All fixed but one Nit, left as pure style ("walks or reads the claims", DV:14 and :20's leads: loose, not false; :650), in fix round 1, `1d8dae3a4`, which also re-anchored every Before onto B79's merged text (:651). Opus re-review `a44e7c2ab47172f50` (`W/b4-amend-rereview1.md`): every item addressed; **N1** and **N2** (Important), **N3–N7**, Nits (:654). Fixed in `bae213208` (:656), and the controller's concern 1 in `77838cb83` (:657).

**F9's draft** (MD10, :755–:756; Opus drafter `ad4b23a2139d30553`, `W/oc-draft.md`, :765): Fable review, Revise first (`W/oc-review.md`, :782): the separator to close J1 to J3, three quadratic shapes, three F9-D1 sentences, fixtures killing 5 of 41 mutants, and Minors; ruled Q1–Q9 (:783). Draft v2 (:806); Fable re-review, Insert after the fixes (`W/oc-rereview.md`, :814): the guard's margin, three missing rows, Minors 1–7; ruled (:815). v3 controller-verified (:825), inserted at `8ec7ccb0e` (:845). The controller's Step 3 check failed on one unflagged `nested` refusal — the model tested a quote's blank on the whole line — ruled R-BQ and fixed in `84f2ac1b2`, every figure re-taken (:846–:847, :855).

**Task 4.2** (`8820e4a9c`): review `ada5094f6715947df`, Needs fixes (:694): **I1** `expect_retargeted` and `conflicts` listed unchanged steps; **I2** no CRLF fixture; **I3** two pages' "two other fields"; **M1–M5**. Rulings (:695–:697), I3 to Task 4.8. Fixed in `b0e2d7848` (:699). Re-review `ae76605ec7d605f55`: all fixed; new Minors (:700); fixed in `cadd61cc2`, controller-verified (:701).

**Task 4.3** (`ea61a2232`): review `af27260bde34ae8ea`, Needs fixes (:708): **I1** DV:1102 forced the second form; Minors; F7-D2 amended (:706). Fix round 1 `fbed30dc6` and F7-D2's code half `14df4a052` (:713, :715). Re-review 1 `a09e90c336838ac8d`: two Minors partial, new Minors 1–7 (:717); **R-a**, **R-b**, **R-c** (:718–:720); fix round 2 `974850940`, `c8167d2e0` (:722, :726). Re-review 2 `aff6075639b1df355`: **N1–N8** (:728); **R-d**, **R-e** (:729–:730); fix round 3 `50b09c3c4`, `003f22cb1`, the controller's `e4c692fb4` (:732–:734). Re-review 3 `aa790b962fb94115a`: all addressed; **M1–M5**, **O1**, **O2** (:736); **R-f**, **R-g**, **R-h** (:738–:740); fix round 4 `def2388d0`, `3d93764f0` (:743, :746). Re-review 4 `a65cffb39b39c242f`: all fixed; **N1–N3**, **O1**, **O2** (:748); **R-i** (:749); fix round 5 `9517eb3dc`, `8f607d242`, checked by the controller in place of a sixth re-review (:751, :758).

**Task 4.4** (`c76cbf477`): review `a639589aa880523c8`, Changes requested (:768): **I1** classes 4 and 5 "written as a step"; **I2** a `differs` attestation with no observed text; **M1–M6**. **R-j**, **R-k** (:769–:770). Fixed in `cf8d07c8b` (:774). Re-review `adc366084473199c8`: all addressed, Minor 5 deferred to Task 4.8 by ruling; a controller's Minor (:776), fixed in `7db36c356` (:777).

**Task 4.5** (`ff255db5f`): **R-l** and the description's budget, fixed in round 0, `74ab2abb1` (:786–:791). R18's re-check (Step 2, `W/task-4.5-r18-results.md`): 46 of 339 classes differ, 45 of them `rationale` against `off-screen`, so **R-m**; one crossing entry stands; 114 unmatched entries recorded as a limit (:794–:797), and the re-check after R-m 35% → 16% (:809). Review `af97286ad944f2df9`, Changes requested (:798): **C1** a line of several claims let one entry's answer cover another; **I1** class 5 in `compose`; **M1–M7**. **R-o**, **R-n** (:799–:801). Fix round 1 `7f84e4c9b` (:803). Re-review 1 `a9898ca337f6ffb23` (:810): **Important** two claims of one text could swap entries; **R-p** (:811); fix round 2 `a42b011d8` (:817). Re-review 2 (:820): **Important** R-p's cost; **R-q**, superseding it, and Task 4.4b added (:822); fix round 3 `0e21fccee` (:828). Re-review 3: seven Minors (:830); fix round 4 `1ac398823` (:834). Re-review 4: one Minor partly, a new Minor, and the keep list (:836); **the keep-list ruling** (:837); fix round 5 `db53c09c0`, controller-verified (:842).

**Task 4.4b** (`b5c63f85e`, cherry-picked): review: spec compliant; **Minors 1–3** and a style Nit; and an observation, no case pinning `_attested`'s read-back (:851), later ATTESTED-READBACK. Fixed in `32000dd25`; Minor 3 by the controller, `48e5b00c7` (:853, :856).

**Task 4.6** (`9a535914c`): review, no Critical (:862): **I1** *Stop* after *Can't tell* recorded no token; **I2** "asks only that claim" false; **I3** a refusal left `spec.json`; **I4** the prepare's checklist head; Minors. **R-ct1** to **R-ct4** (:863–:866). Fix round 1 `fc064d4c4` and the controller's `24addede0` (:868). Re-review 1: all fixed; one Minor and three out-of-scope items (:870), fixed in `a6d696708`, controller-verified (:872).

**Task 4.7** (`d7b4c82e7`): review, no Critical (:877): **I1** FH:226's next step could not run on a `claims-unresolved` record; **M1–M7**. **R-pr1** and the held file's digest (:878–:879). Fix round 1 `a74778909` (:881). Re-review 1: all fixed; **M1**, **M2** (:883), fixed by the controller in `6b2815130` (:884).

**Task 4.7b** (`a6698546a`): review `a6826257f9d542965` (:891): Step 3 all pass; Step 4, **I1–I3** mutants #33, X99 and X103 surviving, **M1** X100; two harness Minors. Rulings: a row for every non-equivalent survivor (:892–:894). Fixed in `40389586e` (:896). Re-review 1: all fixed, its own kill table equal to the implementer's on all 108; **Minor 1**, a block's count in a plan note (:898), fixed by the controller in `8f6f81688` (:899).

**Task 4.8** (`b7dfafa25`): review `ad752f6db4eefed40` (:908): **I1** the page's :97; **M1–M13**. Before its fix round, the merge of `214d1fab6` at `b80f07c28` (:912); the Opus merge review (`W/merge-main-1-review.md`): sound; four Minors, `main`'s, folded in as truth edits (:916–:917). Fix round 1 `1ef97ead4`, and the plan's folds `3cad06ea5` (:919–:921). Re-review 1: all fixed; **N1–N3** (:923), fixed by the controller in `6c1b3f6a5` (:924).

**Task 4.9** (the re-plan `ad674e116`, :926; `dcb3330ba`, :929): review `ac444eb11ca4a596d`, Needs fixes (:932): **I1** TF:218's "that batch" re-pointed; **I2** the machine bullet left out `/docs-audit`; **M1–M11**. Fix round 1 `3039d73ee`, and `f54605a38` (the MDX limit, by ruling; :935–:937). Re-review 1: 12 of 13 fixed; I2 partial, **Important 1** the `/docs-audit` clause, and Minors (:939); fix round 2 `d5b11705c` (:941). Re-review 2: Important 1 partial (a `#` line in a fence in an item), the rest fixed (:943), fixed by the controller in `6ec669dba` (:944).

**Task 4.10** (`ea8cf3f3b`): review `aaa61683a551ae84b`, approve after Minors (:956): **M1–M5**, four Nits; the controller's correction of Task 4.1's tally (:957). Fixed in `07f39d715`, controller-verified (:959).

**The final review** (Fable `a298f7add6c2f5d5c`, `214d1fab6..07f39d715`, `W/final4-review.md`): Ready to merge — with fixes (:966): **I1** two renames in one walk rewrite the wrong expect; **I2** three `DOCS_VERIFY_WALK_WRITE` stops after a verb named no copy; **M1–M7**, **N1–N3**. Ruled in `W/final4-fix-brief.md` (:967). After the merge of `bc58aa8e5` at `e0dba47dd`, the fix wave `d56a8f2f4` and `1bfd73334` (:969). An automated security review flagged three MEDIUM issues in `main`'s `workflows-core` scripts, ruled leads (:971–:972). Opus re-review 1 `a5e45618b4e48d757` (`W/final4-rereview1.md`): the merge sound; I2 and M4 partial; **I-A**, **I-B** (Important), **M-a–M-d**, **N-a–N-e** (:973); ruled in `W/final4-fix2-brief.md` (:974); fix round 2 `474456920`, and the three leads `62d346a24` (:976). Re-review 2 (`W/final4-rereview2.md`): all addressed but I-A's residual, **R-1**; **R-2**, **N-1–N-5** (:978); ruled in `W/final4-fix3-brief.md` (:979); fix round 3 `a7a844301`, controller-verified (:980). Then the re-dating, `5c7f2a2e9` (:983).

**Every finding listed is fixed in the commit named, accepted by the ruling named or as a residual (section 12), or logged as a lead (section 13).** The PR text's own findings (Task 4.10's review M4 and M5, the final's M6 and C2) are outside the tree; `W/pr-text.md` carries them.

## 11. The full CI list

- **V13. Every `run:` step of `.github/workflows/validate-catalog.yml`, in order — all 42, as one `&&` chain under `set -o pipefail`.**
  - **The command**: `$T/ci/run-ci.sh`, Task 4.10's runner with its directory variable alone changed. It writes `git archive HEAD` into a fresh directory under `$T`, there runs `git init -q && git -c core.excludesFile=/dev/null add -f -A` (1,508 paths in `git ls-files`), then runs `$T/ci/ci-ordered.sh`: the 42 steps in CI's order, one `&&` chain, each step's `run:` body in a block of its own that `cd`s to the worktree, or to the archive for the three mermaid steps (13 to 15), and prints `STEP <n> OK`. Then, apart, `ASSERT_PUBLISHED=1 ./scripts/check-docs.sh --root .` (V14). It exports `PYTHONDONTWRITEBYTECODE=1`, `SSH_ASKPASS_REQUIRE=never`, `GIT_TERMINAL_PROMPT=0` and an empty `GIT_ASKPASS`, unsets `DISPLAY` and `WAYLAND_DISPLAY`, and loads nvm. The chain's `CHAIN EXIT` is its own exit code, printed by the script's last line; V14's exit is printed apart.
  - **Checked before it ran**: `$T/tools/gen_chain.py` takes each `run:` value from HEAD's workflow — a `run:` key not in a comment, `run: |` taking its block, dedented — and writes the chain; it found **42 steps, 3 of them mermaid's**, and its output equals Task 4.10's `ci-ordered.sh` byte for byte (`diff` prints nothing). `.github/` is unchanged against `main` (V4).
  - **How it ran**: the runner set no `ASSERT_PUBLISHED`, as a branch push leaves it empty; V14 arms it. The traces of section 7 and the runs of section 8 ran beside it on the same machine.
  - **When**: 00:35:34 to 01:26:57 UTC, at `5c7f2a2e9`. HEAD was the same at the end, and `git status --short` printed nothing. This record was written in a scratch copy and copied into the worktree only after the run.
  - **Expected**: every step exits 0, as the plan's *Gates* asks (:166–:191): `validate-catalog` prints 0 and 0; `check-questions` 41 (section 6); `key-discovery` 77/77; `backlog-lines` 316 (V10).
  - **Result: `CHAIN EXIT=0`, the runner's `CHAIN RC=0`**, every step's `STEP <n> OK` printed, 42 of 42, and no `FAIL` line in the log (`command grep -c` counts 0). Each step's last line, as printed (`$T/tools/steps.py` over the log):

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
  | 9 | Check the split references, the entry-point files and their generated files | `reference-parts check-parts: PASS -- 4 split reference(s), 3 entry file(s), 36 generated file(s) fresh` |
  | 10 | Check the callers of the split references and the entry-point files | `reference-parts check-citations: PASS -- 4 split reference(s)` |
  | 11 | Check every asking command loads the question rules first | `reference-parts check-questions: PASS -- 41 command(s) load the question rules before their first question` |
  | 12 | Check every resolving command runs branch-check | `reference-parts check-branch-check: PASS -- 25 command(s) run branch-check` |
  | 13 | Install the mermaid gates pinned parser | `added 152 packages in 2s` |
  | 14 | Self-test the mermaid gate | `SELFTEST PASS` |
  | 15 | Check every mermaid diagram parses | `PASS: all 54 mermaid blocks in 1341 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)` |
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
  | 31 | Self-test the backlog line reader | `selftest: 316 passed` |
  | 32 | Self-test the bounded run | `SELFTEST PASS (23 cases, 0 failed)` |
  | 33 | Self-test the document lineage script | `selftest: 71 passed` |
  | 34 | Self-test the tree snapshot | `PASS` |
  | 35 | Self-test the run folder | `PASS writer-redo` |
  | 36 | Self-test the status line | `statusline selftest: 182 passed, 0 failed` |
  | 37 | Self-test the status line refresh hook | `statusline refresh selftest: 17 passed, 0 failed` |
  | 38 | Self-test the acli drift check | `check-acli-drift selftest: all cases pass` |
  | 39 | Every plugins copied scripts are the same | no output |
  | 40 | Self-test the session branch | `session-branch selftest: PASS` |
  | 41 | Self-test the specs-repo git primitives | `specs-git selftest: PASS (2265 checks)` |
  | 42 | Check the specs-git mutants are not stale | `mutants: 195 checked, 0 stale` |

  - **The other lines**: step 2 also prints `=== <the worktree>` and `OK`; step 7 prints check 9's two "not applicable" notes (`guideline-reviewers`, `prose-style`). The archive's `git add` printed git's CRLF warning for three `dev-workflows` reference files, which the batch does not touch. The chain ran no per-step clock, so this record gives no step times.
  - **Against Task 4.10's run** (`W/task-4.10-report.md`, at `ea8cf3f3b`, its log in the scratchpad's `t410/ci/`): every step's last line is the same, save two: step 31 prints `selftest: 316 passed` where it printed 309 (V10), and step 13's `npm ci` took 2 s where it took 3 s (`diff` of the two tables, by `steps.py`, shows those two rows alone). Task 4.10's chain ran from 18:49:15 to 19:45:18 UTC on 2026-12-14; this one took 51 minutes. So `check-questions` names 41 commands, `check-branch-check` 25, the mermaid gate parses 54 blocks in 1,341 files, `specs-git` runs 2,265 checks and the mutants check counts 195, each as at Task 4.10: since `ea8cf3f3b` no script under `scripts/` or `plugins/workflows-core/scripts/` changed, and no markdown file was added or deleted (`git diff --stat` and `--diff-filter=AD ea8cf3f3b HEAD` print nothing).
- **V14. The docs check armed as a push to `main` arms it.** Command: `ASSERT_PUBLISHED=1 ./scripts/check-docs.sh --root .`, the runner's last step, at `5c7f2a2e9`. Expected: PASS, check 18 finding no `— Unreleased` section (V7). Result: **`AP EXIT=0`**, `PASS: docs are consistent with the plugin(s) under` the seven plugins, its other lines check 9's two notes.
- **V15. The mermaid gate on a `git archive HEAD` copy**: steps 13 to 15 of the chain, in the archive: `added 152 packages in 2s`, `SELFTEST PASS`, then `PASS: all 54 mermaid blocks in 1341 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)`. The copy was removed afterwards. This record holds no mermaid block.
- **V16. `claude plugin validate`** on the catalog, `plugins/docs-workflows` and `plugins/workflows-core`. Not a CI step: the plan's local pre-flight (:157). Result: **`✔ Validation passed`**, exit 0, for each. Each plugin lists one plugin-directory warning (no icon) and one piece of advice (a README with no install line), each saying it does not change the verdict, and a note that `plugin.json` declares no `network.hosts`; none is batch 4's.

**The printed EXITs at `5c7f2a2e9`, as printed:** `CHAIN EXIT=0`, `CHAIN RC=0`, `AP EXIT=0`, and `run-ci.sh` itself exited 0 (`RUN EXIT=0`); the run ended at 01:30:42, the docs check included.

## 12. The accepted residuals

Statements, checked against the tree where a sentence says so.

- **No design *Residuals* row is batch 4's**, and TF's *Accepted — known, not to fix* gains nothing: the design's *Residuals* (:1375) holds no row for F7, F8 or F9, and `git diff bc58aa8e5 HEAD -- docs/superpowers/to-fix.md` touches no line under *Accepted*. The three entries the batch fixes — UNWALKABLE-CLAIMS, STEP-RETARGET and OUTLINE-CONTAINERS — are deleted from TF's live list in the release commit, `dcb3330ba` (each `^- **<NAME> — ` counts 1 on `main` and 0 at HEAD).
- **CL's *Known limits* for 1.55.0, 11 bullets** (CL:47–:57), each, as CL says, "a risk the design accepted for this release (F7, F8 and F9, *Risks*), or a limit the `/docs-verify` page states": `verified` asserting less for an attested claim; a careless or forged basis; a basis made public; a walkable claim attested instead of walked (the measurement's 1.29%); a long run of questions (its median 58); a *Yes* to the gone question removing a true instruction; an expectation set at a removal lagging what was seen; a walked step changing only on the walker's answer; two claims in the same words on one line, asked on every run; a claim only another role can observe, or one needing a precondition, still unverifiable; and the separator line's MDX exposure (`f54605a38`, by ruling, :936). The page's *Limits* (:188) states two of them by subject, the other-role or precondition claim (:190) and a walked step changing only on your answer (:193); its account of the prepare (:134) states the same-line pair. The design's *Risks* were not re-read bullet by bullet against the other eight.
- **The rulings that accepted a residual or a departure**:
  - the amendment review's "loose, not false" Nit, left as pure style (:650);
  - Task 4.3: R-b counting out-of-class captures, failing closed (:726); fix round 5's unqualified `no-blob` sentence, not false (:754);
  - Task 4.5: R18's 114 unmatched entries, recorded as a limit, and the one crossing entry, which stands (:796–:797); the same-line pair, never mapped, asked on every run, with its population of 0 in 569 (:832, :838);
  - F9: the readers' departures (markdown-it-py's M0 to M4, pandoc's lone tag), out of scope since the outline follows the spec; the closed comment inside a list item, and a comment inside another raw HTML block, refused `comment` — an accepted over-refusal X100's row now pins (:892); the separator's MDX exposure (:936);
  - Task 4.10: BKR's 14 characters of headroom, a later edit to split BKR rather than cut it (:960);
  - the final review: `target` no longer a refusal of `walk-retarget` (I1's departure, :969); and M-b's `class` break, an older capture record whose typed text is format characters alone refused, stated in CL, the coupling bullet and `DOCS_CAPTURE_RECORD` (:974).

## 13. Leads logged for the program's full review

Named here and out of this batch's scope; none is a finding against this batch's code.

- **TF's new entries, each with its evidence and a reproduction**, by the controller's rulings (:818, :671–:673, :851, :972):
  - **LINE-SLIP** (TF:266): the composer's coverage `line` one off on long pages — 4 of Task 4.1's 50 first returns; section 7's claim test refuses such a return at HEAD as at `main`.
  - **NBSP-QUOTE** (TF:271): a quote with U+0020 where the page holds U+00A0, refused on every dispatch — 2 of the 50; reproduced again in section 7.
  - **MOVED-BUDGET-FLAKE** (TF:276): `moved_records_budget_counted` times real budgets; it failed under load twice in the batch (:817, :828). It did not fail in this record's runs: the standalone self-test (V10), run while the CI chain ran beside it, and CI's step 31 each passed 316, so it was not re-run alone.
  - **ATTESTED-READBACK** (TF:281): no case shows `_attested` catching an entry written wrong; four mutants each dropping one comparison passed all 309 cases at Task 4.10.
  - **STATUSLINE-ESCAPE** (TF:360), **STATUSLINE-GIT-CONFIG** (TF:365, widened by R-2 to the family's `git status` reads, `--no-optional-locks` or not) and **SESSION-BRANCH-SYMLINK** (TF:370): `main`'s `workflows-core` scripts, which batch 4 never touched (`git diff bc58aa8e5 HEAD -- plugins/workflows-core/scripts` prints nothing), each reproduced at `474456920`.
- **Earlier batches' TF entries**, each still standing: DOTSLASH-CONTENT-ROOT (TF:230), SELF-GROUND-DV-DC (:235), ARGV-LOCALE (:240), KD-CODE-FORMS (:245), RELEASE-PAGE-STALE (:250), RELEASE-EVIDENCE-STALE (:251), HIDDEN-PAGE-PATH (:256), AUDIT-VERSION-CLASS (:261).
- **The other leads the ledger names**: most of Task 4.1's `unclassed` entries are terminal-command or output claims, so the class split depends on that reading while the rate does not (:677, :687; R-l since); `walk-retarget` and `walk-remove` compare a plain non-string `expect` value by its text, pre-existing (:726).
- **Found by this record**:
  - **The plan's two `[Task 4.11 re-derives]` markers** (:2532, :2534) stand in the committed plan: this record re-derives both figures (V8, V10), and its commit changes only this file, so the markers reach `main` with the plan unless a later commit removes them.
  - **Twelve *Exact copy* items** at :696–:727 differ from the tree under notes that name their findings and no plan line (section 9).
  - **The ledger's ":691 reruns held 4 of 6"** disagrees with the returns it names, which give 3 (section 4).


## After this record was written

A controller commit after this record's adds this paragraph and changes the plan alone besides: it removes the two `[Task 4.11 re-derives]` markers left in Task 4.10's dated notes (:2532, :2534), whose figures — 313 at `1bfd73334`, 316 from `62d346a24` on — section 3 confirms, and adds a dated note before Task 4.11 pointing *Exact copy*'s twelve moved items (section 9) at this record. No figure here changes with it.

The quick gates ran again on the commit that adds this record — `validate-catalog.py`, `check-id-grammar.sh --root .` and `--baseline`, and `check-docs.sh --root .`, plain and with `ASSERT_PUBLISHED=1`, the gates that read this file. Their result is not written here, since writing it would change the file the gates read; it is reported with the commit. The record holds no mermaid block, so the mermaid gate's figure of section 11 stands for it.

## What was not verified

- **Composer behaviour.** No agent was dispatched, so neither Task 4.1's measurement nor Task 4.5's R18 re-check was re-run: WC's class word, its mapping of a claim to an entry, and the two readers' judgments are the ledger's figures (section 4), and every composer return in section 7 is a held file.
- **MDX and MkDocs rendering.** No MDX or MkDocs toolchain was run, so the separator's MDX exposure is stated from CommonMark's reading and the CHANGELOG, not observed, and no version's page was rendered; the final review declined MkDocs rendering too (:966). The readers of section 8 are CommonMark's (markdown-it-py, commonmark.js, pandoc), not a site generator's.
- **Batches 1 to 3's own trace harnesses** (`t27/`, `t28/`, `t39/`, `t310/` under the scratchpad) no longer survive, so their traces were not re-run as written; the splice (V10c), `trace_w.py` and the self-test's 27 release cases stand in for their program legs. Batch 3's CRLF residual — a refusal under `core.safecrlf=true` — was not re-run.
- **No live agent ran a command's prose.** Every trace runs the real scripts, the programs extracted from the command's own bytes, or the verbs in the prose's order, with the orchestrator's reading simulated. T-E1's prose, T-U1's Phase 6 marker removal and T-T10's prose legs were traced by citation; the fourth form's first alternative (a verb that does not finish) was not simulated, and the stop line's wording was read, not run.
- **Open pull requests** were not read, and nothing was fetched, so V2's "free" means free on `main` as the controller's fetch of 2026-12-15 left it (:982).
- **The reviews' verdicts and finding lists** are their files' and the ledger's (section 10); Task 4.1's own files, outside `W` and the tree, were not re-read.
- **Refinement 3's exclusivity probe** was not run for this record; section 5's rows were counted, and the four that stand above the plan's after-count rest on Task 4.10's review's reading of every hit.
- **The design's *Risks*** were not re-read bullet by bullet against CL's eight *Known limits* the page does not state (section 12).
- **The readers' runs** re-used the reviewer's seeds and counts, so they show the shipped code unchanged against the same inputs, and no fresh seed was run.
- **The live check** batch 4 adds to `docs/superpowers/to-test-on-real-project.md` has not been run; it is the maintainer's manual list.
- **The full CI list in section 11 ran at `5c7f2a2e9`, before this record existed.** The record's commit changes this one markdown file; the quick gates after it are reported with the commit.
- **This record was not reviewed** before it was committed.
