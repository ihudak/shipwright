# DOC-D-G1 to-fix, batch 1 — `edit`'s exit 5, the fetch, the base's causes, the records read — verification record

**Plan:** `docs/superpowers/plans/2026-12-06-doc-d-g1-to-fix.md` at its final revision `b723fa8a5`, amended once by `cfb5fdbea` (section 5): its *Global Constraints* (:100), with *Gates* (:144), *Traces* (:183), *Release* (:203), *The sweep* (:213) and *Exact copy* (:340), and batch 1, Tasks 1.1 to 1.11 (:779–:1040). **Design:** `docs/superpowers/specs/2026-12-06-doc-d-g1-to-fix-design.md`, revision 4 (`c91806d80`), approved by the maintainer on 2026-12-06 (`30ab75b93`), with the dated lines, *Departures* rows and *Residuals* rows that batch 1's rulings added. **Release:** `docs-workflows` 1.51.0 and `workflows-core` 1.109.14, each section dated 2026-12-08. **Branch:** `feat/doc-d-g1-to-fix-b1`, cut from `main` at `745c8d5c3`. `origin/main` was merged in three times:
- `aa6c4599a`, at `0ae474cfa`;
- `784a97c4f`, at `8d053b660`, which renumbered `workflows-core` from 1.109.11 to 1.109.13; the coupling rotation `a67a0142e` followed it;
- `9f7764cb0`, at `59d0c1088` (B72), which renumbered `workflows-core` to 1.109.14 and moved the coupling file's 1.109.6 bullet to a new `-history-10.md` (V9).

**Measured at `9f7764cb0`**, the head, against `origin/main` at `59d0c1088`, which is also the merge base. That is after the final whole-branch review (Fable), its fix wave of three commits (`0d7029a5e`, `1c724c896` and `92e1017e4`) with two scoped re-reviews, and the three merges.

**This is the record's second version.** The first, `36a7e8936`, measured `a67a0142e` against `8d053b660`, and its full CI list there printed `CHAIN EXIT=0`, `AP EXIT=0` and `MERMAID EXIT=0`. B72 then landed on `main`, and every value this version measures was re-derived at `9f7764cb0`. Where the third merge changed a value, the record says what it was before.

`W` below is the SDD folder `.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/`. It is git-ignored and is not part of the tree, so its files are cited by name.

**Where each figure comes from.** The checks V1 to V15, in sections 1 to 5 and 9, were measured on this tree on 2026-12-08, each by the command beside it. Sections 6, 7, 8, 10 and 11 are statements taken from the reports, the reviews and the ledger in `W`, each cited by file and line. This record re-ran none of their traces. Where a measured value and a report's value differ, the sentence says so.

## Where and how it was measured

- **The machine.** 12 cores (`nproc`), Linux 6.18.66, git 2.56.1, Python 3.15.2, and Node 26.14.0 with npm 11.21.3, loaded through nvm (`export NVM_DIR="$HOME/.config/nvm"; . "$NVM_DIR/nvm.sh"`).
- **Where.** Every command ran from the worktree root unless it says otherwise. Python called directly ran as `python3 -I` with `PYTHONDONTWRITEBYTECODE=1`. Counts over a tree read git's own objects (`git ls-tree -r`, `git cat-file --batch`) at the ref named, so they are independent of the working tree. No subagent and no `claude -p` was run. Nothing was pushed or merged.
- **The remote.** The one call that reached a remote was `env -u DISPLAY -u WAYLAND_DISPLAY SSH_ASKPASS_REQUIRE=never GIT_TERMINAL_PROMPT=0 GIT_ASKPASS= timeout 120 git -c credential.interactive=false fetch --quiet --no-tags origin main`, at 14:20:13 UTC for this version (and at 13:17:03 UTC for the first). It exited 0.
- **Scratch.** `$S` is `…/scratchpad/vr111`, outside the repository. It holds the tools written for this record: `v111.py` (V6), `sizes111.py` (V9), `sweep111.py` with its literal lists `lits.json` and `lits-ret.json` and the attribution `attr.py` (V11), `ciextract111.py` (V13), and `ci-chain-111.sh` (V13 to V15). This version's outputs are in `$S/b72/`:
  - `ci-chain-b72.sh`, `ci-chain-111.sh` with its logs moved there;
  - the chain's logs, and the mermaid gate's archive copy (V15);
  - `sweep.out` (V11);
  - `main/`, a `git archive` of `59d0c1088`'s `plugins/docs-workflows` (V10).

  The first version's outputs are in `$S` itself.

## 1. The tree

- **V1. The branch, the head, a clean tree.** Commands: `git branch --show-current`, `git rev-parse HEAD`, `git status --short`. Expected: `feat/doc-d-g1-to-fix-b1`, `9f7764cb0`, nothing. Result: `feat/doc-d-g1-to-fix-b1`; `9f7764cb0c8cdeb4dfbd8bf81966ec5acc92c6c8`, a merge whose parents are `36a7e8936` (this record's first version) and `59d0c1088` (`origin/main`); nothing, both before the CI run (V13) and after it.
- **V2. `main` merged, and no movement since.** Commands: the fetch above, then `git rev-parse origin/main`, `git merge-base HEAD origin/main`, `git merge-base --is-ancestor origin/main HEAD`, `git rev-list --count HEAD..origin/main`. Expected: `59d0c1088`, the base the ledger's second merge line names (`W/progress.md`:198). Result: `origin/main` is `59d0c108895d11acadfce6e936ee53a0ee5ecc6b`, and so is the merge base. The ancestry test exits 0, and the branch is **0 commits behind**. What each later merge brought (`git log --first-parent` and `git diff --name-only` between the two `main`s, files counted by their top two path parts):
  - **The third merge** brought B72, #258: 67 files, of them 31 in `product-workflows`, 17 in `workflows-core`, 9 rules files, 5 in `dev-workflows`, 2 under `scripts/selftests`, and one each in `marketplace.json`, `docs/maintainers` and `docs/superpowers` (TF). Among its `workflows-core` files are `phase-handoff.md` and `specs-repo-git.md`, which are `main`'s changes and in no diff against `origin/main` (V5).
  - **The second merge** brought #256 and #257: 81 files, of them 30 in `product-workflows`, 17 in `workflows-core`, 14 in `dev-workflows`, 4 in `security-workflows`, 10 rules files, 2 under `scripts/selftests`, and one each in `CLAUDE.md`, `marketplace.json`, `docs/maintainers` and `docs/superpowers`.

  **Neither brought a file under `plugins/docs-workflows/`, or either of the two `workflows-core` references this batch edits.**
- **V3. The commits on top of `main`.** Commands: `git rev-list --count origin/main..HEAD`, the same with `--first-parent` and `--merges`; `git log --oneline --first-parent origin/main..HEAD`. Result: **42 commits, all 42 on the first-parent chain, 3 of them merges**:
  - **8 planning commits**, from `2e92729fc` (the design) to `b723fa8a5` (the plan's final revision): the design and its revisions 2 to 4, the approval `30ab75b93`, and the plan with its two revisions.
  - **34 from Task 1.2 on**, each the one the ledger names:
    - Task 1.2: `966e57aa6`, `cfb5fdbea` (`W/progress.md`:26);
    - Task 1.3: `d15127e17`, `553b42590` (:31);
    - Task 1.4: `d1e971c75`, `b04f4b27f`, `8490b9643` (:53);
    - Task 1.5: `c6bf08431`, `d5a8739bb`, `b68393c67` (:76);
    - Task 1.6: `871b8816a`, `6ce0d928b`, `cf9ea17ab` (:98);
    - Task 1.7: `cb0a3e7cb`, `337560fdd`, `a736a9d5b` (:134);
    - Task 1.7b: `4a2bde85d`, `3f1b2df33` (:140);
    - Task 1.8: `fdbfadcc4`, `1664f98bd`, `c9a7636a1`, `f420f79ee` (:156);
    - Task 1.9: the merge `aa6c4599a`, the release `d5d2c427e`, `87e9ff57c`, `829602252` (:173);
    - Task 1.10: `c21345203` (:177);
    - the final fix wave: `0d7029a5e`, `1c724c896`, `92e1017e4` (:189);
    - the merge `784a97c4f` (:190) and the rotation `a67a0142e` (:191);
    - this record's first version `36a7e8936` (:194) and the merge `9f7764cb0` (:198).

  8 + 34 = 42. Task 1.1 was the controller's measurement and made no commit (section 7).
- **V4. The files.** Commands: `git diff --stat origin/main...HEAD | tail -1`, `--name-status` and `--numstat`, grouped by area. Each runs once whole and once with this record left out (`-- . ':(exclude)<this record>'`), since the record's own size changes as it is written. Result:
  - **`49 files changed`** in all, the 49th this record.
  - Without it, **`48 files changed, 5626 insertions(+), 662 deletions(-)`**. Of the 48, 4 are added — the plan, the design, `.claude/rules/docs-workflows-backlog-map-2.md` and `.claude/rules/plugin-updates-coupling-history-10.md` — and the other 44 are modified.
  - Against `8d053b660`, the first version counted 48 files, `+5614 −664`. The third merge took `main`'s `-history-9.md` whole, so it no longer differs, and added `-history-10.md` (V9).

  By area:
  - 26 under `plugins/docs-workflows/` (`+2,852 −620`). BL is `+2,414 −399`. The commands: DC `+87 −57`, DW `+53 −23`, DV `+51 −37`, `docs-profile.md` `+12 −11`, `docs-init.md` `+4 −4`, `docs-brand.md` `+3 −3`, `docs-audit.md` and `document.md` `+1 −1` each. The references: BR `+43`, FH `+11 −7`, and `evidence-contract.md`, `gate-ledger.md` and `toolchain-preflight.md` `+1 −1` each. The pages: the `/docs-capture` page `+42 −24`, `/docs-write` `+35 −13`, `/docs-verify` `+24 −15`, the route page `+6 −6`, `/docs-brand`, `/docs-init` and `/docs-profile` `+4 −4` each, and `/docs-audit`, `getting-started.md` and `reference/references.md` `+1 −1` each. Then its CHANGELOG `+46` and `plugin.json` `+1 −1`.
  - 5 under `plugins/workflows-core/` (`+16 −4`): `references/bounded-run.md` `+1 −1`; `references/session-hygiene.md` `+1 −1`, with its generated `reference-parts/session-hygiene/env-check.md` `+1 −1`; the CHANGELOG `+12`; and `plugin.json` `+1 −1`.
  - 9 rules files (`+46 −16`), covered in V9:
    - `-history-10.md` `+14`, new;
    - `-backlog-map-2.md` `+19`;
    - BKM `+3 −6`, BKR `+3 −3`;
    - `docs-workflows.md` and the coupling file `+2 −2` each;
    - `docs-workflows-gates.md`, `-history.md` and `plugin-updates.md` `+1 −1` each.
  - `CLAUDE.md` (`+1 −1`): the rules table's row gains `` `-backlog-map-2.md` `` (`git diff --word-diff=plain`).
  - `.claude-plugin/marketplace.json` (`+2 −2`, the two versions).
  - 6 under `docs/superpowers/` (`+2,709 −19`): the plan `+1,669`, the design `+1,014`, TF `+13 −16`, `to-test-on-real-project.md` `+6`, the S3 design's dated lines `+4`, and the feature-gaps review `+3 −3`.

  26 + 5 + 9 + 1 + 1 + 6 = 48, and this record makes 49. Nothing under `.github/` or `scripts/` changed (`git diff --stat origin/main...HEAD -- .github scripts` prints nothing).
- **V5. The GIT-G1 audit.** Command: V4's `--name-status`. Expected: no file of the design's GIT-G1 definition (design :22). Result: the 49 hold no `plugins/workflows-core/references/phase-handoff.md`, nothing under `reference-parts/phase-handoff/`, no `specs-repo-git.md` and no `.claude/rules/workflows-core-git.md`. B72's edits to `phase-handoff.md` and `specs-repo-git.md` came in with the third merge, as `main`'s; they are in `origin/main` and in no diff against it. The five `workflows-core` files are those V4 names. `session-hygiene` §7 is a `workflows-core` reference outside GIT-G1's files. The final review's M6 ruled so (`W/progress.md`:180), and the pull request names its edit for review.

## 2. The release

- **V6. The versions.** Command: `$S/v111.py`, which reads every `plugin.json` and its `marketplace.json` entry with `git show` at HEAD and at `origin/main`. Expected: *Release*, "Take the next free versions above `main` at landing" (plan :205); `docs-workflows` takes a minor and `workflows-core` a patch (design, *Release shape*). Result:

  | Plugin | HEAD `plugin.json` | HEAD marketplace | `origin/main` | The step |
  |---|---|---|---|---|
  | `docs-workflows` | **1.51.0** | 1.51.0 | 1.50.1 | next minor |
  | `workflows-core` | **1.109.14** | 1.109.14 | 1.109.13 | next patch |
  | `dev-workflows`, `product-workflows`, `security-workflows`, `prose-style`, `guideline-reviewers`, `acli` | unchanged | unchanged | 4.72.14, 3.98.9, 0.13.13, 0.8.6, 1.2.13, 0.1.5 | — |

  The plugins released are exactly the two whose files changed (V4). **The `workflows-core` number moved twice**, as `main` took the one before it: 1.109.11 at the release `d5d2c427e`, 1.109.13 at the second merge, and 1.109.14 at the third, after B72 took 1.109.13 (`W/progress.md`:190, :198). Each time, the merge renumbered the batch's other mentions with it. For the third merge, `git diff --word-diff=plain 36a7e8936 HEAD` shows:
  - the `docs-workflows` 1.51.0 CHANGELOG's one mention, its only change under `plugins/docs-workflows/`;
  - the coupling bullet (V8);
  - four mentions in to-test and the feature-gaps review, files B72 did not touch.
- **V7. The two CHANGELOG sections.** Commands: `command grep -n -m3 '^## ' plugins/<p>/CHANGELOG.md`. Then, for each, the file's first seven lines joined to its rest from the second section, compared by SHA-256 with `origin/main`'s whole file. Then `git grep -c '^## .*Unreleased' HEAD -- 'plugins/*/CHANGELOG.md' | wc -l`. Expected: one new section each, first, dated on landing day (plan :206); the rest byte-equal to `main`'s; no `Unreleased` heading. Result: **0 `Unreleased` headings**.

  | Plugin | Heading | Lines | The rest equals `main`'s |
  |---|---|---|---|
  | `docs-workflows` | `## [1.51.0] — 2026-12-08` | :8–53 (46) | yes |
  | `workflows-core` | `## [1.109.14] — 2026-12-08` | :8–19 (12) | yes |

  `main`'s first headings are `## [1.50.1] — 2026-12-06` and `## [1.109.13] — 2026-12-08`. Against the first version's section, the `workflows-core` one differs in its heading and in one blank line at its end, before `main`'s 1.109.13 heading (`diff` of the two sections). The date holds where the merge lands on 2026-12-08 (UTC); a merge after midnight UTC owes each heading a re-dating.
- **V8. The coupling bullet.** Command: `git show HEAD:.claude/rules/plugin-updates-coupling.md | command grep -n '1\.51\.0\|1\.109\.14'`. Expected: one bullet for batch 1, two plugins, "Either side older breaks nothing; update both together" (design, *Release shape*, *Coupling*). Result: `plugin-updates-coupling.md`:23, "**Update `workflows-core` 1.109.14 with `docs-workflows` 1.51.0**: no run breaks in either direction". It names both of `workflows-core` 1.109.14's changes: `bounded-run`'s consumer list and `session-hygiene` §7. It stands after `main`'s 1.109.13 bullet; at `a67a0142e` it stood at :22 as the 1.109.13 bullet.
- **V9. The sizes the design budgets.** Command: `$S/sizes111.py`, which measures each file as `scripts/validate-catalog.py` does: `len()` of the text read as UTF-8 with universal newlines (validate-catalog.py:222 and :237), here from `git show <ref>:<path>`. It runs at the design's base `745c8d5c3`, at `origin/main` (`59d0c1088`) and at HEAD. `LC_ALL=C.UTF-8 wc -m` on the working tree gives the same HEAD figures for the four files it was run on (`CLAUDE.md`, BKR, the coupling file and `-history-10.md`). Expected: `CLAUDE.md` at most `CLAUDE_MD_WARN = 36_000`, and every rules file at most `RULES_FILE_WARN = 20_000` (validate-catalog.py:132–133). Result:

  | File | `745c8d5c3` | `origin/main` | **HEAD** |
  |---|---|---|---|
  | `CLAUDE.md` | 35,845 | 35,947 | **35,968** |
  | BKR, `.claude/rules/docs-workflows-backlog.md` | 17,592 | 17,592 | **18,435** |
  | BKM, `.claude/rules/docs-workflows-backlog-map.md` | 19,378 | 19,378 | **11,485** |
  | `.claude/rules/docs-workflows-backlog-map-2.md` (new) | — | — | **10,431** |
  | `.claude/rules/docs-workflows.md` | 19,416 | 19,416 | **19,654** |
  | `.claude/rules/docs-workflows-gates.md` | 5,354 | 5,354 | **5,362** |
  | `.claude/rules/plugin-updates-coupling.md` | 18,747 | 19,999 | **18,912** |
  | `.claude/rules/plugin-updates-coupling-history-9.md` | 5,382 | 19,138 | **19,138** |
  | `.claude/rules/plugin-updates-coupling-history-10.md` (new) | — | — | **2,704** |
  | `.claude/rules/plugin-updates-coupling-history.md` | 19,859 | 19,870 | **19,948** |
  | `.claude/rules/plugin-updates.md` | 4,281 | 4,292 | **4,363** |
  | `.claude/rules/workflows-core-git.md` (not to be edited) | 19,763 | 19,763 | **19,763** |

  - **`CLAUDE.md` is 35,968, 32 under its warning.** The batch adds 21 characters to it (35,947 → 35,968), the BKM split's row (V4). The rest of the growth since the design's base, 102 characters, is `main`'s; B72 did not change it.
  - **All 53 rules files are under 20,000** at HEAD (`git ls-tree --name-only HEAD .claude/rules/`, each measured as above). The largest is `dev-workflows.md` at 19,997, which the batch does not touch. `-history.md` is 52 under.
  - **The coupling file's three rotations**, two of them now history:
    1. **`a67a0142e`, on the second merge.** At `784a97c4f` the coupling file was **20,540** characters, past the warning. The rotation moved its oldest bullet (1.109.4) to the end of `-history-9.md`, and the five places that name the moved range said 1.109.4 where they had said 1.109.3: `-history-9.md`'s heading and its move record, the coupling file's :10, `-history.md`:10 and `plugin-updates.md`:24 (`git show a67a0142e`). It left the coupling file at 19,740 and `-history-9.md` at 19,146 (the first version of this record, at `a67a0142e`).
       - The ledger's ruling said "main alone 20,055, past the 20,000 warning" (`W/progress.md`:191), and the rotation's message says "main alone stood at 20,055". **That figure is the byte count**: `git show 8d053b660:… | wc -c` prints 20055, where `validate-catalog.py`'s count is 19,920, under the warning. The ledger now says so (:195). The rotation was still needed for the merged tree, whose 20,540 is characters.
    2. **B72's own, on `main`** (its release `e1b966519` and its fix pass `88a244f53`, the two commits between the two `main`s that touch `-history-9.md`). B72's bullet for its own 1.109.13 would have put the coupling file at 20,798, and at 20,799 once its fix pass lengthened that bullet, as `main`'s `-history-9.md` move record says. So B72 moved the same 1.109.4 bullet to `-history-9.md`.
       - **The third merge took `main`'s coupling file and `-history-9.md` whole** (`W/progress.md`:198). That supersedes `a67a0142e`'s move: the 1.109.4 bullet stands in `-history-9.md` as B72 placed it. The two moves leave `-history-9.md` differing in one line alone, :10, its move record (`diff` of `a67a0142e`'s and `59d0c1088`'s), which now gives B72's reason, 20,798, where `a67a0142e`'s gave the 20,540 of batch 1's bullet.
       - `git grep -n '20,540' HEAD -- .claude CLAUDE.md docs/maintainers plugins` prints nothing, so no live text keeps `a67a0142e`'s account.
       - `-history-9.md` is 19,138 at both `59d0c1088` and HEAD.
    3. **The third merge, `9f7764cb0`.** `main`'s coupling file stood at **19,999**, and batch 1's bullet (620 characters with its newline) put it at **20,619**, past the warning. `-history-9.md`, at 19,138, could not take another bullet under its own warning (:198). So the merge moved the 1.109.6 bullet (1,772 characters with its newline) to a new `.claude/rules/plugin-updates-coupling-history-10.md`, which shares its `paths:`.
       - The bullet stands there byte for byte, and no longer in the coupling file.
       - Three places now name the new file. Per line, against `59d0c1088` (`difflib` over the lines): the coupling file's :10 (`+65`), `plugin-updates.md`:24 (`+71`; its "ten" now "eleven") and `-history.md`:10 (`+78`).
       - The coupling file's account closes: 19,999 + 65 + 620 − 1,772 = **18,912**, its measured size.
  - **The descriptions.** Measured with V6's script, as `len()`: `docs-workflows` **896** and `workflows-core` **585**, each equal in `plugin.json` and `marketplace.json`, and unchanged from `origin/main`. Every other plugin's description is unchanged too. All are under `DESCRIPTION_WARN = 900` (validate-catalog.py:107). The `docs-workflows` description is 4 under. The eight `docs-workflows` commands the batch edits keep their `description:` unchanged, from 428 (`/docs-brand`) to 594 (`/docs-capture`) by validate-catalog.py's own `frontmatter_description`, each under `ENTRY_DESC_WARN = 600`.

## 3. The self-test

- **V10. 236 cases, 20 of them new.** Commands:
  - `python3 -I plugins/docs-workflows/scripts/backlog-lines.py --selftest` at HEAD, as CI's step 31 and again at the end of `ci-chain-b72.sh` (V13);
  - the same in `$S/b72/main`, the archive copy of `origin/main`, as the control;
  - `command grep -o '^def case_[a-z0-9_]*'` of BL at each ref, compared with `comm`.

  Expected: the plan's "236 after batch 1 (Task 1.3 adds 10, Task 1.4 adds 10)" (:170), re-derived from the tree. Every case at `origin/main` still runs at HEAD; the cases only HEAD defines are the new ones, and each runs. Result:
  - `origin/main` (the control, 14:23:43 to 14:24:01 UTC at `59d0c1088`): **`selftest: 216 passed`**, exit 0, 216 `ok` lines, 216 `def case_`. Neither later merge changed `plugins/docs-workflows/` on `main` (V2).
  - HEAD: **236 `def case_`**, and none of `origin/main`'s 216 names is gone. **The 20 only HEAD defines** are Task 1.3's `moved_lifecycle_order_pinned`, `moved_presumed_shallow`, `moved_presumed_orphan`, `moved_presumed_status_outside_five`, `moved_presumed_order_untold`, `moved_why_causes`, `moved_base_read_to_shape_cap`, `moved_dropped_after_force_push`, `moved_dropped_needs_reflog` and `moved_budget_spent`, and Task 1.4's `moved_records_past_sixty`, `moved_records_cap_counted`, `moved_records_budget_counted`, `moved_records_outside_class_counted`, `moved_records_blobless_hundredth`, `moved_records_worktree_uncommitted`, `moved_records_worktree_detached`, `moved_records_worktree_merged_uncounted`, `moved_records_worktree_unreadable` and `moved_records_caps_pinned`. These are the names the close lists (`W/task-1.10-report.md`, Step 1b).
  - HEAD's run: **`selftest: 236 passed`**, exit 0. It ran as CI's step 31 at `9f7764cb0` (39 s, 237 lines, 236 of them `ok`) and again at the chain's end (`BL EXIT=0`). The first version's run, at `a67a0142e`, printed the same. **Each of the 20 new names prints `ok   <name>` exactly once** in step 31's output (`command grep -cE '^ok +<name>$'`, run for each name).
  - BL is byte-equal at `c21345203` and at HEAD (`git diff --stat c21345203 HEAD -- …/backlog-lines.py` prints nothing), so the final fix wave changed no code. The cases the tasks rewrote kept their names, so the 216 names are `main`'s and their bodies may be the branch's.

## 4. The sweep's counts

- **V11. The literals of the batch's sweep, counted.** Command: `$S/sweep111.py $S/lits.json 745c8d5c3 origin/main HEAD`. It covers claim-sweep refinement 4's scope at each ref: `plugins/` with every `CHANGELOG.md`, counted apart as history; the root `README.md`; `CLAUDE.md`; `.claude/rules/`; and `docs/maintainers/`. It collapses every whitespace run to one space in each file and in the literal, counts non-overlapping hits, and maps each hit back to the source line where it starts. Expected: the plan's *The sweep*, batch 1's rows (:219–:222), and each task report's after-count, re-derived where the literal names a subject that must be gone. A retired form is expected at **0 outside history**. A new form is expected at **each site the shipped text holds**, read here at HEAD.

  **This version re-ran it** at `745c8d5c3`, `59d0c1088` and `9f7764cb0` (`$S/b72/sweep.out`), and compared it, literal by literal, with the first version's run at `745c8d5c3`, `8d053b660` and `a67a0142e` (`$S/sweep.out`). **All 69 literals count the same at all three refs.** Two literals' hit places moved: `matched whole` and `at most twenty`. They moved only in other plugins' CHANGELOGs and in `specs-git.py`, which the tables below do not cite by line. Every place the tables cite is unchanged. The third merge brought no file under `plugins/docs-workflows/` but the CHANGELOG's one renumbered mention (V6).

  Result, each count "total (of which CHANGELOG)", with `origin/main` now `59d0c1088`:

  *The plan's batch-1 rows.*

  | Literal | `745c8d5c3` | `origin/main` | HEAD | Expected, and what stands at HEAD |
  |---|---|---|---|---|
  | `matched whole` | 19 (4) | 19 (4) | **14 (4)** | its five `edit`-stderr sites gone. **15 → 10 outside history.** In `docs-workflows` 3 remain, DC:153 and BR:148, :176: each matches a file name in a listing or a `repo` as text, another subject, read here. The other 7 are in other plugins' files and in `.claude/rules/dev-workflows-conformance.md`. |
  | `so the backlog still holds the edit, unchecked` | 2 | 2 | **0** | 0. The `WHY_UNDO` constant splits it across two literals. |
  | `says of that line` | 1 | 1 | **0** | 0 |
  | `the one §6.4 quotes` | 3 | 3 | **0** | 0 |
  | `exited anything but 5` | 0 | 0 | **3** | the three invariants: DW:557, DV:1264, DC:2067 |
  | `nothing here fetches` | 1 | 1 | **1 (1)** | 0 outside history. The one is CL:16, the 1.51.0 section. |
  | `as last fetched` | 66 (5) | 66 (5) | **97 (11)** | each hit read. **61 → 86 outside history**, the close's figures (`W/task-1.10-report.md`, Step 5), which read the 25 new hits true. This record did not re-read them. |
  | `backlog-run`, in BRUN alone | 0 | 0 | **1** | 1: `bounded-run.md`:5 |
  | `first 60` | 7 | 7 | **8 (1)** | 0 where it names the records read. **7 → 7 outside history**, none naming the records read, read here: five are `[first 60 chars …]` templates (`implement.md`:1446, `ready.md`:944, `document.md`:1448 and :2072, `epics.md`:1096), and BL:10989 and :11429 are self-test text saying the read is no longer the first 60. CL:24 is history. |
  | `60 newest` | 0 | 0 | **0** | 0 |
  | `within a kept ref's limits` | 2 | 2 | **1** | each hit read. BL:89, where `--own-moves`' merge-base backlog is read within 1 MiB. |
  | `8 MiB`, in BL alone | 1 | 1 | **7** | the base's read to 8 MiB. Two in the docstring (BL:48, :59). The other five are self-test text (BL:5160, and :6391 to :6412 in `case_moved_base_read_to_shape_cap`). |

  *The tasks' and the reviews' retired forms*, each expected at 0 outside history. None stands in a CHANGELOG at any of the three refs. Which commit retired each was measured too. `$S/attr.py` runs the same counter at `b723fa8a5` and at each of the 32 first-parent commits after it, and prints every change of the count outside history.

  | Literal | `745c8d5c3` | `origin/main` | HEAD | The commits that took it down, outside history |
  |---|---|---|---|---|
  | `**2, or anything it cannot read**` | 6 | 6 | **0** | `966e57aa6` (Task 1.2): 6 → 0 |
  | `turns on that line` | 3 | 3 | **0** | `966e57aa6`: 3 → 0 |
  | `the 60 moved examines at most` | 1 | 1 | **0** | `d1e971c75` (Task 1.4): 1 → 0 |
  | `NEVER write anything` | 2 | 2 | **0** | `6ce0d928b` (Task 1.6, fix round 1): 2 → 1; `cb0a3e7cb` (Task 1.7): 1 → 0 |
  | `written nothing yet` | 1 | 1 | **0** | `6ce0d928b`: 1 → 0 |
  | `before anything is switched or written` | 1 | 1 | **0** | `6ce0d928b`: 1 → 0 |
  | `neither the base nor the unmerged-branch read` | 3 | 3 | **0** | `871b8816a` (Task 1.6): 3 → 2; `cb0a3e7cb`: 2 → 0 |
  | `names a base for — one a base moved` | 3 | 3 | **0** | `871b8816a`: 3 → 2; `cb0a3e7cb`: 2 → 0 |
  | `Nothing is written.` | 3 | 3 | **0** | `337560fdd` (Task 1.7, fix round 1; its review's M8): 3 → 0 |
  | `that capture is in flight there` | 1 | 1 | **0** | `337560fdd` (I2): 1 → 0 |
  | `and is resumed on its own branch` | 1 | 1 | **0** | `337560fdd`: 1 → 0 |
  | `unreadable: <each>` | 5 | 5 | **0** | `337560fdd` (I1): 5 → 0 |
  | `writes no file into a source repository` | 1 | 1 | **0** | `a736a9d5b` (Task 1.7, fix round 2): 1 → 0 |
  | `is shown before anything is written` | 3 | 3 | **0** | `0d7029a5e` (the final review's M5): 3 → 0 |
  | `made before anything is written` | 1 | 1 | **0** | `0d7029a5e`: 1 → 0 |
  | `Before it writes anything it shows you every step` | 1 | 1 | **0** | `0d7029a5e`: 1 → 0 |
  | `Before anything is written you see each screenshot` | 1 | 1 | **0** | `0d7029a5e`: 1 → 0 |
  | `*Cancel* ends the run with nothing written:` | 8 | 8 | **0** | `6ce0d928b`: 8 → 6; `337560fdd` (M1): 6 → 1; `92e1017e4` (the final re-review 2's R1): 1 → 0 |
  | `taking the stop route with nothing written` | 1 | 1 | **0** | `92e1017e4` (R2): 1 → 0 |

  The plan's rows above that went down did so in one commit each: `matched whole` 15 → 10 outside history, `so the backlog still holds the edit, unchecked` 2 → 0, `says of that line` 1 → 0 and `the one §6.4 quotes` 3 → 0, all at `966e57aa6`, Task 1.2's first commit. Of the 23 literals the attribution ran over, none rose in any commit. The attribution ran up to `a67a0142e`. The two commits since, this record's first version and the third merge, leave every count as it was, since all 69 count the same at `a67a0142e` and at HEAD.

  Nineteen more forms that a task introduced and a later round retired stand at 0 at all three refs, never having reached `main`: `The --records read below is not under the budget`, `its --records read's aside` (Task 1.3 → 1.4), `where its fetch failed, as last fetched`, `here the fetch exited 0`, `one call apiece` (Task 1.5 → its fix round), `has its records unread`, `This clone fetches one branch` (Task 1.6 → its fix round), `2,000 branches`, `branches a second`, `twenty branches`, `leaves the refs as they were` (Task 1.8 → its fix round), `8.2 seconds`, `conflicts on the unit's record and walkthrough`, `the record and walkthrough the merged capture holds` (Task 1.9 → its fix rounds), `This git cannot list worktrees with -z`, `this git cannot list them with -z`, `an origin test printing neither line, which fetches nothing`, `a truth edit under GIT-G1's standing approval for DOC-D-G1` and `runs a test that prints nothing` (the final review → its fix wave).

  *The new forms*, each placed at HEAD.

  | Literal | `origin/main` | HEAD | Where it stands at HEAD |
  |---|---|---|---|
  | `**5, 2, or anything it cannot read**` | 0 | **6** | DW:399; DV:416, :846, :1076; DC:1868, :1885: the six sites that list `edit`'s exits |
  | `some or all of the refs` | 0 | **25 (4)** | the three commands' outcome clause, consent and report: DW:160, :190, :440; DV:206, :230, :1116; DC:202, :463, :1931. The `/docs-write` page :95, :101, :143; the `/docs-verify` page :110, :112, :199; the `/docs-capture` page :71, :222; the route page :107. BR:124; FH:161 (twice). CL:10, :16 (twice) and :44. |
  | `The base: origin was fetched just now.` | 0 | **3** | DW:190, DV:230, DC:463: one consent clause each |
  | `The base: this repository has no origin, so nothing was fetched.` | 0 | **3** | the same three lines |
  | `origin test unanswered` | 0 | **9 (2)** | BR:111, :114; DW:160, DV:206, DC:202; `session-hygiene.md`:521 and its part `env-check.md`:67; CL:16 and `workflows-core`'s CHANGELOG:15 |
  | `could not be read for records` | 0 | **3 (1)** | DW:196, DC:472 (the worktree line, section 5); CL:51 |
  | `a git older than 2.36 cannot` | 0 | **6** | DW:198, :444 (twice); DC:474, :1936 (twice) |
  | `This clone fetches only the branches` | 0 | **2** | DW:199, DC:475 |
  | `may be in flight there` | 0 | **10** | DW:144, :153, :154, :190, :195; DC:193, :195, :196, :460, :471 |
  | `none on the refs read beyond the base's or this branch's record held unchanged` | 0 | **7** | DW:444 (4) and DC:1936 (3), the report's records lines |
  | `NEVER write a file of the run's own into a code repository` | 0 | **4** | DW:563, DV:1270, DC:2072, `docs-audit.md`:445 |
  | `NEVER write into a code repository` | 5 | **1** | `docs-init.md`:370, read true by Task 1.7's fix round (`W/task-1.7-fix1-report.md`, *Counts*) |
  | `Nothing here writes into the documentation repository` | 5 | **3** | DV:430, DC:1050 and :1310: the three that Task 1.7's fix round left, which its *Counts* placed at :430, :1048 and :1308 |
  | `conflicts on the unit's record, and on its walkthrough where both captures completed` | 0 | **3 (1)** | the `/docs-capture` page :224 and the `/docs-write` page :154; CL:52 |
  | `at most twenty` | 10 (2) | **39 (2)** | 29 added: DW 10, DC 8, DV 4, the `/docs-write` page 4 and the `/docs-capture` page 3. Task 1.7's fix round counts its I1 cap as DV +3, DW +10 and DC +7 (`W/task-1.7-fix1-report.md`, *Counts*). `main`'s 10 include DV:154's two, the form I1 copied (`W/task-1.7-review.md`, I1's *Fix*), the `/docs-verify` page :45 and BR:406. The other 6 are in other plugins and their rules file. |

  **"before anything is written"**, the M7 and M5 population: **79 (12) at `745c8d5c3`; 87 (13) at `0ae474cfa`, at `8d053b660` and at `59d0c1088`; and 70 (15) at HEAD**, so 74 → 55 outside history against `origin/main`. Its 8 additions since the design's base came with the first merge, `aa6c4599a`, so the final review's M5 sweep at `0d7029a5e` ran over a tree that held them. Neither later merge added any. This record counted the population and read none of the 55.

## 5. Where the plan's wording is stale: the shipped form

The plan changed once after `b723fa8a5`: `cfb5fdbea` amended *Exact copy*'s stop line, Task 1.2's Minor 3 (`git log b723fa8a5..HEAD -- <the plan>`). Its other rulings were not written back into it: "the plan is the argument, not shipped prose" (`W/progress.md`:139). The close found two of its Step 3 wordings stale, and the ledger asks this record to state the shipped form (`W/task-1.10-report.md`, *Concerns* 4; `W/progress.md`:176). Both shipped forms are stricter than the plan's.

- **V12. A bad reflog line distrusts the whole reflog; the plan says the entry is skipped.** Commands: `command grep -n` and `sed -n` on BL at HEAD; `command grep -n 'is skipped'` on the plan.
  - The plan, Task 1.10 Step 3 (:1016): "A reflog entry outside `OBJECT_ID` is skipped."
  - What ships: `_dropped` (BL:1572), F2-D3's test, reads `git reflog show --no-show-signature --format=%H -n 100 refs/remotes/origin/<base> --`. Where any entry is outside the object-id class, it returns False before asking any entry: `if not all(OBJECT_ID_RE.fullmatch(e) for e in entries): return False` (BL:1586–1587). False means the local `<base>` is not dropped, so it is read and its move is seen. The unit is then passed over, or the run stops: the fail-closed side.
  - The module docstring says so since the close's F1 (`c21345203`), BL:71–72: "No reflog, an expired one, one git does not give, one holding an entry outside the object-id class, whose entries are then never asked, or no entry that holds the tip leaves it read."
  - The close's T-110-REFLOG traced it (section 6): one bad line appended gave `dropped: []`, `base.moved` naming `main`, and no `merge-base --is-ancestor` call on any reflog entry.
- **The worktree line is the wider "could not be read for records"; the plan's is a timeout.** Commands: V11's counter for the new form; `command grep -n 'Git could not answer in time for the worktree at'` on the plan and on `plugins/docs-workflows/commands/*.md`.
  - The plan's *Exact copy* (:430): `Git could not answer in time for the worktree at <path>, so whether it holds a record of <id> is unknown.` The grep finds it at the plan's :430 and in none of `docs-workflows`' commands.
  - What ships, at DW:196 and DC:472: `The worktree at <path> could not be read for records, so whether it holds a record of <id> is unknown.`, `<path>` delimited. It prints for each worktree `records.unreadable_worktrees` names that `records.worktrees` does not name for the unit.
  - Why wider: `unreadable_worktrees` holds more than a timeout. It also holds git failing to read, an answer outside its form, a path holding a colon and a path not resolved in time (the ruling at `W/progress.md`:35), and a worktree whose common directory is another repository's (Task 1.4's review, M1, ruled at :44). A timeout-only line would be false for each of those.
- **A third, which the close names** (`W/task-1.10-report.md`, Step 1a): the plan's `This clone fetches one branch …` ships as `This clone fetches only the branches its remote.origin.fetch names …` (DW:199, DC:475), per Task 1.6's review, M3. Its bracket is count-neutral, and it prints where no `remote.origin.fetch` line holds `*`.

## 6. The traces

Statements, not checks. Each trace is taken from the report named, with the commit it ran on. **No trace was re-run for this record.** Where a later round re-ran one, the entry says so. The prose a trace walked could change in a later round; the trace was then re-run only where an entry below says so. BL, which every `moved` trace calls, has been byte-equal since the close (V10).

**Task 1.2, `966e57aa6`** (`W/task-1.2-report.md`, *Traces*). The real CLI, with a stand-in `git` failing the edit's `diff` and taking the directory's write bit:
- **mode 5**: exit 5, empty stdout, `WHY_UNDO`'s line. After `command cp -- <copy> <backlog>`, the backlog equals the copy and `git status` is clean.
- **mode 2r**: exit 2, `WHY_RACED`; the backlog still holds the edit.
- **mode 2b**: exit 2, `WHY_UNDO_BLOCKED`; another writer's line stands.
- **T-B1, PASS**: `/docs-write` Phase 9, `edit` exiting 5, restores the backlog. The stop line takes the 5 alternative, and the report names the backlog and the copy.
- **T-B2, PASS**: exit 2 leaves the backlog; the copy is kept and named.
- **T-B3, PASS**: `/docs-verify`'s record edit and `/docs-capture`'s record-commit edit, each exiting 5, restore as in T-B1. The report observes that DC's record edit never writes, so its exit 5 cannot happen, though the prose still decides it.

Not re-run after `cfb5fdbea` rewrote the 5 alternative. The controller verified the new phrase at the four sites (`W/progress.md`:25), and the close's Step 1c checked that every site names the same exits.

**Tasks 1.3, 1.4 and 1.7b: BL alone**, tested by its self-test (V10) and by mutants, each run on scratch copies:
- **Task 1.3**: 15 mutants red, two surviving singly by design (two guards) (`W/progress.md`:28). After the fix round, 27 named mutants fail (:30).
- **Task 1.4**: 47 of 47 mutants (:33). After fix round 1, 33 non-equivalent mutants fail, and the controller ran the self-test 30 wide on 12 cores under load: 30 of 30 passed (:46). After fix round 2, the mutants G1 and F1 fail (:51).
- **Task 1.7b** (`W/task-1.7b-report.md`, *Mutants*): 13 mutants, M1a to M11, each fail a case. M8, which drops the HEAD comparison, fails `ahead_false`.
  - Fable's `tk6` reproduction: `records.refs` before is `U-001: [docs/w1, ahead true]`, after `{}`. On `tk6-clean`, `--next` would resume U-001.
  - After the fix round `3f1b2df33`, the controller regenerated the reviewer's mutants: R1 and R2 fail `base_and_refs`, R4 and R10 fail `ahead_false`, and the control passes (:138).

**Task 1.5, `c6bf08431`** (`W/task-1.5-report.md`, *Traces*, throwaway repositories):
- **T-B9**: `origin` a missing path → `fetch exit 128`, the consent's second clause; `moved` exits 0.
- **T-B10**: no `origin` → nothing fetched, the consent's third clause.
- **T-B11 (RF4)**, ssh isolated with a scratch `known_hosts`:
  - a dead port, and the same under `BatchMode`, exit 128 in about 110 ms;
  - an unknown host key exits 128 (159 ms);
  - a host that accepts and never answers exits 124 at 60.2 s, the cap;
  - an unknown host key with a stand-in askpass that never answers exits 124 at 60 s.

  No `known_hosts` was written, and the run goes on. **An incident**: the first unknown-host run left `WAYLAND_DISPLAY` set, so ssh started the desktop's askpass, which may have shown a host-key question on the user's screen for up to 60 s. The cap ended it, nothing was left running, and the user was told (the report's opening; `W/progress.md`:55). It led to the never-prompt ruling (:56) and to the review's I4.
- **T-B12**: a move pushed from a second clone is seen after `fetch exit 0`. Local branches, HEAD, the index (a staged change) and the working tree (an untracked file) are unchanged, and `FETCH_HEAD` is written.
- **T-K8**: a `/docs-capture` *Stop* gives FH §6.5's decline line first, above the array.
- **T-K9**: a `/docs-verify` *Stop* gives no decline line.
- **Fix round 1, `d5a8739bb`** (`W/task-1.5-fix1-report.md`, *Probes*):
  - I1's rebuilt fixture: `fetch exit 1` with `origin/main` moved, step 4 sends 2 ids with `blob exit 0`, and `moved` then names U-002.
  - I2: a criss-cross with 3 merge bases sends 5 ids in one call, `blob exit 0` in about 940 ms. One cap against a promisor that never answers ends the whole call: `blob exit 124` in 60,164 ms.
  - I4: 0 askpass calls under the fix, against 1 in each control (an HTTP 401 origin, an ssh unknown host key, a key with a passphrase).

  The re-review re-ran I1, I2, I4 and M1 (`W/progress.md`:72).

**Task 1.6, `871b8816a`** (`W/task-1.6-report.md`, *Traces*). The real git calls are in the prose's order (`lib.sh` `collect`); the printed lines are the implementer's walk of DW (`walk.py`), not a harness.
- **T-B4**: a shallow clone whose base drafted U-002 → `presumed`. `--next` passes it over with the presumed reason; `<unit-id>` stops with the presumed `DOCS_WRITE_BASE_MOVED`.
- **T-B5**: an orphan branch, the same. Here the plan's merge remedy failed ("refusing to merge unrelated histories"), which led to the three-way remedy.
- **T-B6**: the base's backlog out of shape. `--next` stops with `DOCS_WRITE_BASE_UNREADABLE`; `<unit-id>` goes on, and the consent and §6.2's question name the cause, with no `(Recommended)`.
- **T-B6p** (extra): a blobless clone with `origin` gone → `why git`. `--next` stops with the partial-clone bracket. With `origin` back, `cat-file -e` exits 0 and `moved` names the move.
- **T-B7**: `origin` force-pushed without the local `main`'s move → `dropped ["main"]` and the consent's dropped line.
- **T-B8**: an unpushed local move → the local-only reason and form. After the printed reset, nothing is named.
- **T-B8b**: no `origin`, the local `main` moved → DW:133's form, ending `This repository has no origin.`
- **T-K1**: 70 branches, the record on the 61st newest → named in `records.refs`; `--next` passes U-001 over.
- **T-K2**: the ref `x$(id)` holds the record → counted in `outside_class`, the name printed nowhere.
- **T-K3**: a second worktree holds the record untracked → passed over, and the consent names the path. An unreadable worktree gives its clause.
- **T-K4**: a single-branch clone → the bracket prints. With a second refspec it does not, and the record is seen.
- **Fix round 1, `6ce0d928b`** (`W/task-1.6-fix1-report.md`, *Traces re-run*):
  - the presumed remedy by cause on copies of the reviewer's fixtures: `mb` (merge-base exit 0) by the merge remedy; `tb4` (exit 1, shallow) by `--unshallow`; `tb5` (exit 1, not shallow) by the afresh remedy. Each worked.
  - T-B6, T-B6p, T-K3's delimiting and T-K4 with one, two and no refspec lines were re-run with their new lines.
  - `ti1`: both candidates passed over, `DOCS_WRITE_NO_CANDIDATE`, with the failed fetch at the head of *Selection*.
  - T-B7, T-B8, T-B8b, T-K1 and T-K2 were unchanged.

  The re-review ran the three remedies literally on fresh copies, and each worked (`W/progress.md`:94). Fix round 2, `cf9ea17ab`, re-walked N1's commit-first afresh remedy: the uncommitted edit survives, and the control loses it (:97).

**Task 1.7, `cb0a3e7cb`** (`W/task-1.7-report.md`, *Traces*; the same `collect` and walk, for DV and DC):
- **T-B4v**: presumed `verified`. The shallow remedy is printed, and after `--unshallow` `moved` names the move.
- **T-B6v**: `DOCS_VERIFY_BASE_UNREADABLE` under `--next`; a `<unit-id>` run goes on, and its consent names the cause.
- **T-B8v**: the local-only reason and form.
- **T-B13**: (a) a full clone, the base at `missing` and the branch at `drafted` → nothing named, the run goes on. (b) Shallow → `unreadable`, `why merge-base`, and both kinds of run go on with the cause named.
- **T-B14**: the base at `stale` → presumed, with the "outside the lifecycle" alternative.
- **T-B15**: test 1's missing clause in a shallow clone makes no origin test and no fetch (`FETCH_HEAD` and `origin/main` unchanged). It names the presumed base "as last fetched" with the shallow remedy.
- **T-K5**: T-K1 to T-K3 under `/docs-capture --next`, with `tb6c` giving `DOCS_CAPTURE_BASE_UNREADABLE`.
- **T-K6**: three worktrees at `main`'s tip holding the merged record unchanged → `refs {}`, `worktrees {}`; `--next` resumes U-001.
- **T-K7**: 2,001 refs → `examined 2000`, `unread 1`, no ref name printed, in about 8.2 s. The cap ended the read before the budget, and the consent names the count as unknown.
- The presumed remedy by cause under DV and DC, each working. On `tb5`, with an uncommitted edit, the commit-first remedy keeps it; the control loses it, in no commit and no stash.
- `dropped` (`tb7dv`, `tb7dc`): both consents print the dropped line.
- **The review re-ran T-B15, T-K6, T-K7 and the afresh remedy under DC** (`W/progress.md`:111). Its `tk6` variant, one unrelated commit on `docs/w1`, exposed I2.
- **Fix round 1, `337560fdd`** (`W/task-1.7-fix1-report.md`, *Walks*):
  - `tk7b`: DC:193 names twenty refs, then "and 1980 more", in 1,144 characters, where the uncapped list was about 100,000.
  - `tk7c`, a `tree:0` clone: 300 unreadable, twenty named and "and 280 more".
  - the clone clause, checked against `code-scanner` step 2 run literally: a clean clone is switched to `main` and pulled, and `FETCH_HEAD` is written.

**Tasks 1.8 and 1.9** ran no traces: pages, rules, the sweep and the release. Task 1.9's review reproduced its I1 (the to-test setup) and I3 (`core.worktree` reaching linked worktrees under `extensions.worktreeConfig`, git 2.56.1). Its re-review re-reproduced them and R1 (`W/progress.md`:166, :170).

**Task 1.10, the close, at `829602252`, its two edits in `c21345203`** (`W/task-1.10-report.md`):
- **T-110-SGD**: a `--separate-git-dir` repository with a linked worktree.
  - From the linked worktree, the sign: `unreadable_worktrees` names the git directory.
  - From the main work tree: none.
  - With `extensions.worktreeConfig` and `config --worktree core.worktree`: the main work tree is read, and `git -C linked config --get core.worktree` prints nothing, so the setting does not leak.
- **T-N** (sp1's `/docs-write` family, `tn.py`): 9 checks, 0 failed, both at `main` (`0ae474cfa`) and at HEAD.
- **C19 to C21**, sp3 batch 3's records-read traces (`nxt.py`):
  - 22 checks: 0 failed at `main`, 5 failed at HEAD, each a designed change the report names.
  - `nxt110.py`, with exactly those five expectations moved to the shipped behaviour, passes 22 of 22 at HEAD and fails those five at `main`.
- **The T-N supplement**: BR §4's origin test and fetch, taken from the file and run literally.
  - No `origin` → `origin test 1`.
  - A `file://` origin → `origin test 0`, `fetch exit 0`: `refs/remotes/origin/main` stands, and neither `origin/HEAD` nor a tag is made.
- **T-110-KILL**: 2,500 branches.
  - Uncapped, `moved` exits 0 in 13.9 s, with 4,451 git calls through a logging shim.
  - `timeout -s TERM 3` → 124, `-s KILL 3` → 137. Both landed mid-read, with stdout empty. Nothing under `.git` is newer, no `*.lock` exists, and no git process is left.
  - The deciding sentences make it a stop, never a skip.
- **T-110-NL**: a worktree path holding a newline → `worktrees_outside_class: 1`, printed nowhere.
- **T-110-REFLOG**: section 5.
- **T-110-EDIT1**: `edit` exiting 1 after its write (or killed, 137) leaves the backlog holding the edit, unrestored. Exiting 1 before the write leaves it equal to the copy.
- **T-WALK** (sp1's, re-run in sp3 batch 1's C36) **was not re-run, by the close or here**: no harness of it survives (`W/task-1.10-report.md`, *Concerns* 2; the ruling at `W/progress.md`:176). T-N and the three records-read traces were re-run in its place.

**The final review, at `c21345203`** (`W/final-review.md`, *What I reproduced*), with fixtures under the safety env:
- `MOVED_BUDGET=0` and `RECORDS_BUDGET=0`: everything spent is named unknown;
- an unreadable ref is named, never read as none;
- worktrees: detached, untracked, a newline path, run from a linked worktree;
- **nothing launches**: filters, `fsmonitor`, `sshCommand`, `gpg.program` and two hooks set to touch marker files touch none, where a plain `git status`, the control, touches two;
- a shallow clone;
- a blobless clone run through BR §4 literally;
- a dropped local base;
- **2,500 branches in 7.5 s**, `examined: 2000`, `unread: 500`;
- refs outside the class;
- `GIT_ASKPASS=` empty.

It reproduced its M1 on a broken `.git/config`. The fix wave, `0d7029a5e`, ran the three fixtures literally (`W/final-fix1-report.md`, *M1*): an `origin` → `origin test 0`; none → `origin test 1`; a broken config → `origin test unanswered`, where the old form printed `origin test 1`. A directory in no repository also gives `origin test unanswered`. The final re-review 1 re-ran the three (`W/progress.md`:183).

## 7. Task 1.1's figures

Statements, from `W/progress.md`:15–20, the controller's measurement before Task 1.4. The fixture was built with `git fast-import`: `main` holding a backlog, plus 1,000 branches each one commit ahead, every tenth holding `.dev-workflows/records/U-<k>.yml` (100 records). The machine was git 2.56.1, Linux 6.18.66 x86_64, 12 cores. Per ref, newest first, it ran `ls-tree -z --full-tree <oid> -- <100 record paths>`, then `merge-base --is-ancestor` against the base and against HEAD.

| Run | Refs | Time | Rate | Within 20 s | Records found |
|---|---|---|---|---|---|
| scratchpad (tmpfs), warm | 1,001 | 4.23 s | 236.5/s | all | 100 |
| local disk (btrfs), fresh clone | 1,003 | 4.16 s | 241.2/s | all | 100 |
| local disk, warm second pass | 1,003 | 4.15 s | 241.9/s | — | — |

`/proc/sys/vm/drop_caches` was not permitted, so the "cold" run is a fresh clone whose objects had just been written: an upper bound on cold speed. A disk ten times slower still reads about 480 refs in 20 s. **The decision: at least 60 refs in 20 s cold, so F3-D1 ships as designed.**

How the figures reached the shipped text, measured at HEAD:
- The cap and the budget are `RECORDS_REFS_CAP = 2000` refs (BL:585) and `RECORDS_BUDGET = 20` seconds inside `MOVED_BUDGET = 240` (BL:589, :583).
- The pages say "about 240 refs a second — 2,000 in about 8 seconds — so there the cap ends it before the budget; on a slower disk the budget can end first" (the `/docs-write` page :152, the `/docs-capture` page :225). CL:24 states the measurement and "At about 240 refs a second, 2,000 take about 8 seconds".
- The ledger's planned page line, "a repository past about 4,800 refs leaves the rest counted in records.unread" (:20), did not ship: at that rate the 2,000-ref cap ends the read first.
- "About 8 seconds" is Task 1.9's review M3, which replaced "8.2 s" (`W/progress.md`:167). The other runs agree: Task 1.7's T-K7, 2,001 refs in about 8.2 s, and the final review's 2,500 branches in 7.5 s (section 6).

## 8. The reviews, and what became of each finding

Statements. Each verdict, finding and disposition is the review file's and the ledger's (`W/progress.md`, the line named); none was re-derived here. Each fix commit is on the branch (V3). "Verified" means the controller checked the fix commit itself; the ledger line names how. **Who reviewed:**
- Fable first-reviewed Tasks 1.2 to 1.7.
- Every re-review, and every review from Task 1.7b on, was Opus, the latter by the maintainer's routing of 2026-12-07 (:118).
- Fable made the final whole-branch review.

**Task 1.2** — review (Fable): Needs fixes, spec ✅, all four departures accepted (`W/task-1.2-review.md`; :24).
- **Important 1**: the "one path exits 5" guard pinned functions, not call sites, and a second call in `cmd_edit` survived. Fixed in `cfb5fdbea` with a call-site count, no tuple-5 return, and a `WHY_WRITE` arm in `case_edit_undo_failed` (216 stays).
- **Minor 2**: BL:576's stale comment. Fixed in `cfb5fdbea`.
- **Minor 3** (plan): the stop line's 5 alternative asserted the restore succeeded. Now "so §6.4 restores the backlog from the copy taken before the edit", in *Exact copy* and at four sites; `cfb5fdbea`.

Verified (:25). No re-review.

**Task 1.3** — review (Fable): Needs fixes, spec ✅ (`W/task-1.3-review.md`; :29). All fixed in `553b42590`, the arms folded into existing cases (226 stays):
- **I1**: the reflog read ran gpg through `log.showSignature`, and a path named like the ref disabled it. Now `--no-show-signature` and `--`, with signature and path arms.
- **I2**: "never drops a local base wrongly" was unpinned. Three arms.
- **I3**: the budget was pinned at 3 of 10 sites, its start unpinned. A 27-call sweep and a clock-start arm.
- **M1**: a criss-cross merge base refuting the move was ignored. Every merge base is read first, with a criss-cross arm.
- **M2**: seven more test gaps. Seven arms.
- **M3**: four docstring slips. Fixed.
- **M4**: the caller rule's local-only test lacked R4's origin clause. Fixed.
- *For later*: the partial-clone blob after the fetch was carried to Task 1.5, where it is BR §4 step 4. An undecided local base's records were carried to Task 1.4, ruled at :34.

Verified (:30).

**Task 1.4** — review (Fable): Needs fixes, spec ✅ (`W/task-1.4-review.md`; :41). Fixed in `b04f4b27f` but M6:
- **I1**: the status call into another worktree launched `filter.<d>.clean`/`process`, and a submodule's. The drivers are now listed and passed back empty through `GIT_CONFIG_COUNT`, with `--ignore-submodules=dirty`, and BL's other content-hashing calls on `moved`'s path were swept (:42).
- **I2**: three rules were unpinned. Pinned.
- **I3**: the ruled `--ignored=matching` missed a directory pattern. Now `--ignored=traditional` (:43).
- **M1**: no common-directory check. One bounded `rev-parse --git-common-dir` per worktree; a mismatch is unreadable.
- **M2**: one slow worktree spent the whole budget. Each call's timeout is now what is left, and the worktrees get at most half.
- **M3**: a positive answer was discarded on a later failure. Now kept.
- **M4**: smaller unpinned rules. Pinned.
- **M5**: the docstring. Fixed (:44).
- **M6**: the report's "first 60" count. A correction to the report, no code change.

Re-review 1 (Opus): every finding Fixed, Needs fixes (`W/task-1.4-rereview1.md`; :48). Fixed in `8490b9643` (:49), verified (:51):
- **Minor 1**: `FILTER_KEY_RE`'s `.+` refused an empty-named driver. Now `.*`.
- **Minor 2**: three rules were unpinned. Three arms.
- **Minor 3**: the design contradicted its *Departures*. Dated pointer lines, and rows :203 and :205.
- **The lead (Important, this task's code)**: with `--repo` a submodule checkout or a `--separate-git-dir` repository, the skip never matched. `--repo`'s own entry is now found by its absolute git directory.

Its residual, a linked worktree of a `--separate-git-dir` repository leaving the main worktree unreadable, is accepted (Q9, :52), TF:350.

**Task 1.5** — review (Fable): Needs fixes, spec ✅ (`W/task-1.5-review.md`; :62). Rulings :63 to :68; fixed in `d5a8739bb` unless said:
- **I1**: a fetch exiting non-zero may still move `origin/<base>`. Step 4 now runs after any exit but 124, and the clause says "some or all of the refs are as last fetched".
- **I2**: step 4 had no total bound. Now one `cat-file --batch-check` under one 60 s cap.
- **I3**: the residual covered a blobless clone too. **Accepted**, widened to any partial clone (:65), TF:351.
- **I4**: never-prompt needed more. `GIT_TERMINAL_PROMPT=0 GIT_ASKPASS= SSH_ASKPASS_REQUIRE=never` and `-c credential.interactive=false` on both calls. The prose claims git and ssh ask nothing, and names what still can.
- **M1**: the origin test could print a URL-shaped name. It now prints nothing of git's.
- **M2**: the fetch wrote `origin/HEAD` and pruned tags. Now `-c remote.origin.followRemoteHEAD=never` and `--no-prune-tags`.
- **M3**: step 4's wording. Fixed.
- **M4**: FH:151 was unconditional. Made conditional, a truth edit.
- **M5**: a stop after the fetch reported its outcome nowhere. Carried to Tasks 1.6 and 1.7, where it became Task 1.6's I1.
- **M6**: §7's list of remote-reaching calls gained the lazy `cat-file`, an edit named in the pull request. FH §6.2's lazy `switch` went to the full review (section 11).

Re-review 1 (Opus): every finding Fixed, Minor only (`W/task-1.5-rereview1.md`; :72). Fixed in `b68393c67` (:73), verified (:75):
- **N1**: BR:121's "never changes what a later run resolves `<base>` as" was false.
- **N2**: BR:121's tags claim was unqualified.
- **N3**: "git and ssh ask nothing" overreached below OpenSSH 8.4.
- **N4**: BR:136's promisor order.
- **N5**: §7 and BR named different origin-test forms. Both are now named, and the part regenerated.
- **N6**: the design's "Not fetched" line was stale. A dated line.

**Task 1.6** — review (Fable): Needs fixes, spec ✅ (`W/task-1.6-review.md`; :89). Fixed in `6ce0d928b` (:90):
- **I1**: the fetch's outcome was unreported on six ends. `Fetch:` now heads *Selection*.
- **I2**: the merge remedy was false in a shallow clone. The three-way remedy, by `merge-base`'s exit and then `--is-shallow-repository`, replaces the controller's two-way ruling.
- **I3**: *Selection* read "none" beside "unknown". The alternatives are now exclusive.
- **M1**: "later in the lifecycle" for a status outside it. Now "outside the lifecycle this release orders".
- **M2**: "a base in `unreadable` has its records unread" was false where `records.base` names it. Corrected in DW and in BL's caller rule, and widened to refs.
- **M3**: the bracket's trigger. Fixed.
- **M4**: the partial-clone bracket. Now only after a failed fetch or blob call.
- **M5 to M7**: wording. Fixed.
- **M8**: worktree paths undelimited. Now delimited.
- **M9**: no fail-closed invariant. Added.
- Concern 4: no "the first" needed. Concern 5's sites were fixed, FH included.

Re-review 1 (Opus): Needs fixes, all Minor (`W/task-1.6-rereview1.md`; :94). Fixed in `cf9ea17ab` (:95), verified (:97):
- **N1**: the afresh remedy could lose uncommitted work. It now leads with "commit this branch's own changes first".
- **N2**: FH:161 lacked M2's exception.
- **N3**: M9's wording was false.
- **N4**: the save-list omitted the build and lint writes.
- **N5**: `Branches:` had no "not read" form.
- Two nits.

**Task 1.7** — review (Fable): Needs fixes, spec ✅, departures 1–10 right (`W/task-1.7-review.md`; :111). Rulings :112–:115; fixed in `337560fdd`:
- **I1**: up to 2,000 ref names printed. Now at most twenty, newest first, "[ and <k> more]", in DW, DV and DC.
- **I2**: a merged record made every later branch "a capture in flight". Worded "may be in flight" here; BL's fix is Task 1.7b, `4a2bde85d` and `3f1b2df33`.
- **I3**: "Nothing here writes" contradicted the scan's fetch. Fixed in all three.
- **I4**: "NEVER write into a code repository" was false. Replaced in four commands, `/docs-audit` included; the consents say a clean clone is switched and pulled.
- **M1**: the post-branch "nothing was written" lines were qualified at the 14 sites listed.
- **M2**: "recommending nothing" had two meanings. Fixed.
- **M3**: DC:481's `(Recommended)` with unknown records. Kept, with a clause; that clause's wording is the re-review's N1.
- **M4 to M8**: fixed. M8 is a truth edit in all three commands.

Re-review 1 (Opus): **Approved**, no Critical or Important (`W/task-1.7-rereview1.md`; :123). Its items were fixed in `a736a9d5b` after Task 1.7b committed (:124), verified (:132):
- concerns 2 and 3, in the review's exact words;
- **N1**: DC:481's clause;
- **N2**: DW's hedge;
- **N3**: the I4 list's three gaps;
- **N4**: BKR:18's instruction-tier copy;
- **N5**: the M5 form's condition;
- two nits.

Its lead for Task 1.7b, HEAD's own record, went to Task 1.7b (:125). Its lead on `git status` and the index went to the full review (:126).

**Task 1.7b** — review (Opus): Spec ✅, Changes requested (`W/task-1.7b-review.md`; :135). Fixed in `3f1b2df33` (:136), verified by mutants (section 6):
- **I1**: HEAD's comparison was untested where the base also holds the unit.
- **M1**: the base members' records were always identical.
- **M2**: `WHY_RECORDS` omitted HEAD.
- **M3**: F3-D2 was not amended. Amended, with row :216.
- **N1 to N4**: fixed.
- **N5**: harmless, no action.

Concerns (:128–:129): 1, the caller wording, fixed in `a736a9d5b`. 2, a resumed capture not yet changed is left out: **accepted**, TF:352. 4, accepted by design.

**Task 1.8** — review (Opus): Spec ❌, Changes requested (`W/task-1.8-review.md`; :146). Fixed in `1664f98bd` (:147–:148):
- **I1**: BKR:18 lacked the refspec qualifier.
- **I2**: the pages counted branches where the cap and counts are of refs.
- **M1 to M5**: failed-fetch wording, *Limits*, the stop line, the redaction, the fail-closed case.
- **M6**: BKR:15's pointers re-pointed, a named departure from the plan's copy.
- **M7**: the "before anything is written" population swept, 67 → 57, the rest read true.
- **N1 to N6**: fixed.
- **N7**: carried to Task 1.9, the S3 lines re-dated.

Re-review 1 (Opus): Spec ✅, Changes requested (`W/task-1.8-rereview1.md`; :151). Fixed in `c9a7636a1` (:152), verified (:153):
- **R1**: BKR:18's objects, with reflogs.
- **R2**: four toolchain-before-any-write sites.
- **R3**: DW:550 and DC:1534.
- **N-a** and **N-b**.

The same claim at `evidence-contract.md`:7 was fixed in `f420f79ee` (:154–:155).

**Task 1.9** — review (Opus): Spec ❌, Changes requested (`W/task-1.9-review.md`; :166). Fixed in `87e9ff57c` (:167, :169):
- **I1**: the to-test setup.
- **I2**: the resumed-capture remedy was unsafe.
- **I3**: the `--separate-git-dir` remedy leaked `core.worktree`; now the per-worktree form.
- **M1 to M4**: M3 made "8.2 s" "about 8 seconds".
- **N1 to N5**.
- Ruling (b): a *Limits* bullet on the two pages.

Re-review 1 (Opus): Needs fixes (`W/task-1.9-rereview1.md`; :170). Fixed in `829602252` (:171), verified (:172):
- **R1 (Important, new)**: the `/docs-write` page said `--next` may draft the unit.
- **N6**: M2's remainder.
- **N7**: a referent.
- **N8**: the sign's walkthrough clause, at four sites.

**Task 1.10, the close** — its own findings (`W/task-1.10-report.md`, *Findings*), fixed in `c21345203`:
- **F1**: BL's docstring omitted the reflog cases.
- **F2**: route :207 omitted the redaction.

Its concerns were accepted (:176).

**The final review** (Fable, `0ae474cfa..c21345203`): With fixes, **0 Critical, 0 Important, 6 Minor, 2 Nit** (`W/final-review.md`; :179). Fixed in `0d7029a5e` (:180–:181):
- **M1**: the origin test read a failing `git remote` as no `origin`. Now the fail-closed form, `origin test unanswered`, at every reader, with §7 regenerated.
- **M2**: `worktrees_unknown: "git"` printed one of its three causes. Now "a git older than 2.36 cannot …".
- **M3**: the CHANGELOG's "byte for byte" for the map line.
- **M4**: the design lacked lines for four ruled changes. Dated lines, *Departures* and *Residuals*.
- **M5**: "before it writes anything" variants. A subject sweep, widened to pre-existing false sentences.
- **M6**: §7's owner. Outside GIT-G1's files; the CHANGELOG reworded.
- **N1**: the route's reflogs.
- **N2**: the PR text.

**Final re-review 1** (Opus): Needs fixes (`W/final-rereview1.md`; :183). Fixed in `1c724c896` (:184–:185):
- **F1**: M5's remainder on the `/docs-brand` page.
- **F2**: the design's BRUN line.
- the `/docs-init` sites.
- **F3**, pre-existing: `/docs-brand` and `/docs-profile` "nothing written" after the redaction.

**Final re-review 2** (Opus): Needs fixes (`W/final-rereview2.md`; :187). Applied by the controller in `92e1017e4` with the re-review's exact wording (:188); each literal counted 1 → 0, and V11 counts R1's and R2's at 0:
- **R1 (Minor)**: DC:1524's *Cancel*.
- **R2 (Nit)**: DV:856.
- **R3 (Nit)**: the CHANGELOG's "every outcome".

**Every finding listed is fixed in the commit named, accepted as a residual (section 10), or sent to the program's full review (section 11).** The one exception is Task 1.7b's N5, left as harmless by ruling. The final review's N2 was fixed in the pull-request text (`W/pr-body.md`), which is not in the tree.

## 9. The full CI list

- **V13. Every `run:` step of `.github/workflows/validate-catalog.yml`, in order — all 40, under `set -o pipefail`.**
  - **The command**: `$S/b72/ci-chain-b72.sh`, a copy of the controller's `…/scratchpad/ci-chain.sh` with its logs moved to `$S/b72` and a timestamp on each step. It runs `…/scratchpad/ci-steps.sh`, in which each step's `run:` body is a block of its own, `( set -e -o pipefail … ) || { echo "STEP <n> FAILED"; exit 1; }`, run by `bash -o pipefail`. So a failing step ends the chain and names itself, and the chain's exit is printed as `CHAIN EXIT=`.
  - **Checked before it ran**, at `9f7764cb0`: `$S/ciextract111.py` took each `run:` value from the workflow's own lines, dedenting a block scalar's deeper lines, and compared it with each block of `ci-steps.sh`. Result: 40 steps and 40 blocks, in order, 0 differences. No merge changed the workflow.
  - **How it ran**: the runner set no `ASSERT_PUBLISHED`, as a branch push leaves it empty; V14 arms it. Every step ran from the worktree root, the mermaid steps 13 to 15 included; V15 runs that gate again on an archive copy. The branch's diff against `origin/main` changes neither the workflow nor `scripts/` (V4).
  - **When**: 14:20:34 to 15:04:00 UTC, at `9f7764cb0`. HEAD was the same at the start and at the end of the script, and `git status --short` was empty both times. Nothing wrote to the worktree meanwhile: this version was edited in a scratch copy and copied in afterwards.
  - **Expected**: every step exits 0, as the plan's *Gates* asks (:163–:173). `validate-catalog` prints 0 and 0; `check-questions` prints 40; `key-discovery` 77/77; `backlog-lines` 236 (V10).
  - **Result: `CHAIN EXIT=0`**, and no `STEP <n> FAILED` line in the log (`command grep -c FAILED` counts 0). Each step's time is the gap between its timestamp and the next one's; its last line is as printed:

  | # | Step | Time | Its last line |
  |---|---|---|---|
  | 1 | Self-test the catalog validator | 0 s | `SELFTEST PASS` |
  | 2 | Validate manifests and catalog | 4 s | `0 error(s), 0 warning(s) across 1 repo(s).` |
  | 3 | Self-test the requirement-ID gate | 0 s | `SELFTEST PASS` |
  | 4 | Check requirement-ID grammar | 0 s | `PASS: no dash-form requirement IDs under .` |
  | 5 | Check the spec-ID census against its baseline | 0 s | `PASS: the spec-ID census under . equals scripts/spec-id-baseline.txt` |
  | 6 | Self-test the docs gate | 1,488 s | `SELFTEST PASS` |
  | 7 | Check docs against the plugin tree | 217 s | `PASS: docs are consistent with the plugin(s) under` the seven plugins |
  | 8 | Self-test the reference-parts gate | 10 s | `SELFTEST PASS` |
  | 9 | Check the split references, the entry-point files and their generated files | 0 s | `reference-parts check-parts: PASS -- 4 split reference(s), 3 entry file(s), 36 generated file(s) fresh` |
  | 10 | Check the callers of the split references and the entry-point files | 5 s | `reference-parts check-citations: PASS -- 4 split reference(s)` |
  | 11 | Check every asking command loads the question rules first | 1 s | `reference-parts check-questions: PASS -- 40 command(s) load the question rules before their first question` |
  | 12 | Check every resolving command runs branch-check | 0 s | `reference-parts check-branch-check: PASS -- 24 command(s) run branch-check` |
  | 13 | Install the mermaid gate's pinned parser | 2 s | `added 152 packages in 2s` |
  | 14 | Self-test the mermaid gate | 1 s | `SELFTEST PASS` |
  | 15 | Check every mermaid diagram parses | 4 s | `PASS: all 53 mermaid blocks in 1322 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)` |
  | 16 | Self-test the session-cost window splitter | 1 s | `SELFTEST PASS` |
  | 17 | Self-test the secret scan | 1 s | `secret-scan selftest: PASS` |
  | 18 | Self-test the run-state file | 3 s | `run-state selftest: PASS (270 checks)` |
  | 19 | Self-test the design pieces reader | 5 s | `pieces selftest: PASS (77 checks)` |
  | 20 | Self-test the architecture harvest | 1 s | `architecture-harvest selftest: PASS` |
  | 21 | Self-test the promotion signals | 2 s | `promotion-signals selftest: PASS` |
  | 22 | Self-test the proposal record | 4 s | `selftest: 64/64 passed` |
  | 23 | Self-test the ledger evidence writer | 0 s | `selftest: 20/20 passed` |
  | 24 | Self-test the slice row writer | 0 s | `selftest: 30/30 passed` |
  | 25 | Self-test the evidence citation check | 6 s | `selftest: 30/30 passed` |
  | 26 | Self-test the question registry | 0 s | `selftest: 28/28 passed` |
  | 27 | Self-test the bundle scanner | 0 s | `SELFTEST PASS (145 cases, 0 failed)` |
  | 28 | Self-test the security register | 9 s | `selftest: 121/121 passed` |
  | 29 | Self-test the weakness classes reader | 2 s | `selftest: 57/57 passed` |
  | 30 | Self-test the key discovery | 5 s | `selftest: 77/77 passed` |
  | 31 | Self-test the backlog line reader | 39 s | `selftest: 236 passed` |
  | 32 | Self-test the bounded run | 12 s | `SELFTEST PASS (23 cases, 0 failed)` |
  | 33 | Self-test the document lineage script | 4 s | `selftest: 71 passed` |
  | 34 | Self-test the tree snapshot | 1 s | `PASS` |
  | 35 | Self-test the run folder | 34 s | `PASS writer-redo` |
  | 36 | Self-test the status line's plan usage | 2 s | `statusline selftest: 19 passed, 0 failed` |
  | 37 | Every plugin's copied scripts are the same | 0 s | no output, so no `::error` line |
  | 38 | Self-test the session branch | 85 s | `session-branch selftest: PASS` |
  | 39 | Self-test the specs-repo git primitives | 656 s | `specs-git selftest: PASS (1715 checks)` |
  | 40 | Check the specs-git mutants are not stale | 1 s | `mutants: 115 checked, 0 stale` |

  - **The other lines**: step 2 also prints `=== <the worktree>` and `OK`; step 7 prints check 9's two "not applicable" notes (`guideline-reviewers`, `prose-style`). Step 13 installed into `scripts/mermaid/node_modules/`, which git ignores.
  - **Against the first version's run** (at `a67a0142e`, 13:18:45 to 14:02:36 UTC, every step exiting 0 and `CHAIN EXIT=0`, its logs in `$S`), three figures moved, each by a file the merges brought:
    - step 39 prints 1,715 checks where it printed 1,702, and step 40 counts 115 mutants where it counted 109. B72 brought `specs-git.py`, `specs_git_lines.py`, `scripts/selftests/specs_git_selftest.py` and `specs-git-mutants.json` (`git diff --name-only 8d053b660 59d0c1088 -- scripts plugins/*/scripts`).
    - steps 15 and V15 parse 1,322 tracked markdown files where they parsed 1,320. Since `a67a0142e` the tree gained exactly two, `-history-10.md` and this record (`git diff --name-status a67a0142e HEAD`, its added lines), and B72 added or removed none.
  - **Against the close's run** (`W/task-1.10-report.md`, Step 5, at `c21345203`): step 24 printed 29/29 there, and steps 39 and 40 printed 1,699 checks and 108 mutants. The second merge accounts for 30/30, 1,702 and 109, by `split-rows.py` and the same two self-test files; B72 accounts for the rest.
- **V14. The docs check armed as a push to `main` arms it.** Command: `ASSERT_PUBLISHED=1 ./scripts/check-docs.sh --root .`, from 15:04:00 to 15:07:37 UTC at `9f7764cb0`. Expected: PASS, with check 18 finding no `— Unreleased` section (V7). Result: **`AP EXIT=0`**, `PASS: docs are consistent with the plugin(s) under` the seven plugins, its other lines check 9's notes. The first version's run, at `a67a0142e`, also printed `AP EXIT=0`.
- **V15. The mermaid gate on a `git archive HEAD` copy.** Commands:
  1. `git archive HEAD | tar -x -C $S/b72/arch.TqGp`;
  2. there, `git init -q && git -c core.excludesFile=/dev/null add -f -A`, which puts 1,484 paths in `git ls-files`;
  3. `npm ci --prefix scripts/mermaid --ignore-scripts --no-audit --no-fund`;
  4. `node scripts/mermaid/check-mermaid.mjs --selftest`, then `--root .`.

  Expected: every block parses. Result: `SELFTEST PASS`, then `PASS: all 53 mermaid blocks in 1322 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)`, and **`MERMAID EXIT=0`** at 15:07:45 UTC. The first version's archive held 1,482 paths and 1,320 markdown files, and also printed `MERMAID EXIT=0`. The `add` printed git's CRLF warning for three `dev-workflows` reference files, which the batch does not touch. This record holds no mermaid block.

**The printed EXITs at `9f7764cb0`, as printed:** `CHAIN EXIT=0`, `AP EXIT=0`, `MERMAID EXIT=0`, and `BL EXIT=0` for the self-test run again at the end, at 15:08:25 UTC. Each step 31 `ok` line for the 20 new names stands once (V10).

## 10. The accepted residuals

Statements: the twelve bullets batch 1 added to TF's *Accepted — known, not to fix*, at TF:339–350 (`command grep -n` at HEAD). They stood at TF:341–352 until B72's edits above them came with the third merge. Each carries its sign and is dated `docs-workflows` 1.51.0. The design's *Residuals* holds the same twelve rows (:861–:872). The plan foresaw eight, one per row the design then held (Task 1.9 Step 4). Row 5 came with Task 1.5's rulings (:63–:65), and the last three from the controller's rulings (the design's note at :875). The ledger accepted twelve (`W/progress.md`:163).

1. **BASE-MOVED-STALE**: a branch merged into the local `<base>` alone, its pull request closed, is named as an unpushed move. Sign: the `_BASE_MOVED` stop and the pass-over reason give both remedies.
2. **BASE-MOVED-STALE**: the base `captured` and this branch `drafted` with no merge base readable leaves the unit untold. Sign: the base is listed unreadable, `base.why` `merge-base`, at the consent and the adopt question.
3. **BASE-MOVED-STALE**: a `<unit-id>` run whose base's own backlog cannot be read goes on. Sign: the consent and the adopt question name the cause.
4. **BASE-MOVED-STALE**: a failed fetch leaves some or all of the refs as last fetched. Sign: the consent says so.
5. **BASE-MOVED-STALE**: in a partial clone, a base backlog the run's one capped fetch does not bring. Sign: the cause is named; `--next` and `--batch` stop with `_BASE_UNREADABLE`; a run where `origin` answers fetches it.
6. **CAPTURE-IN-FLIGHT**: a record on a branch never pushed from another machine, or uncommitted there. Sign: the decline line at the push offer, and the consent.
7. **CAPTURE-IN-FLIGHT**: a record past the cap or a budget. Sign: `records.unread`, named at the consent as unknown.
8. **CAPTURE-IN-FLIGHT**: a record on a branch a single-branch clone does not fetch. Sign: the consent.
9. **CAPTURE-IN-FLIGHT**: a record in another worktree under git older than 2.36. Sign: the consent says records there are unknown.
10. **CAPTURE-IN-FLIGHT**: from a linked worktree of a `--separate-git-dir` repository, the main worktree cannot be read. Sign: the consent's worktree line names a git directory on every run. Remedy: run from the main worktree, or set `core.worktree` for it alone with `config --worktree`. T-110-SGD traced both.
11. **BASE-MOVED-STALE and CAPTURE-IN-FLIGHT**: in a partial clone, refs other than the base cannot be read. Sign: the same refs named unreadable, or counted, on every run. Remedy: a full clone.
12. **CAPTURE-IN-FLIGHT**: a branch that resumed a capture but has not changed the record is left out, so a second run may capture the same unit. Sign: two capture branches for one unit, and a conflict once one merges. Remedy: keep one capture; revert and push the other's commits and close its pull request, or resolve the conflict by keeping the merged capture's record.

The close checked all twelve against the tree at `829602252` and found each true. It traced bullet 10, and bullet 12's remedy was reproduced by Task 1.9's re-review (`W/task-1.10-report.md`, Step 1d). Since the close, TF has changed only by `main`'s entries (`git diff c21345203 HEAD -- docs/superpowers/to-fix.md`). The twelve bullets are byte-equal at `c21345203` and at HEAD: their lines hash alike (`command grep '^- \*\*\(BASE-MOVED-STALE\|CAPTURE-IN-FLIGHT\)' | sha256sum` at each). The three entries they narrow — WHY-UNDO-COPY, BASE-MOVED-STALE and CAPTURE-IN-FLIGHT — are gone from TF: their headings count 3 at `origin/main` and 0 at HEAD (`git show <ref>:docs/superpowers/to-fix.md | command grep -c`).

For a reader, the 1.51.0 CHANGELOG states them under *Known limits that ship with this release* (CL:37). The design's thirteenth *Residuals* row, NO-PLACEMENT-TARGET, is batch 2's.

## 11. Leads logged for the program's full review

Named here and out of this batch's scope. Each is the ledger's, with the line that routes it; none is a finding against this batch's code.

- **A git child stuck in the kernel outlasts `subprocess.run`'s timeout** (kill, then wait), family-wide (`W/progress.md`:38).
- **`tree-snapshot.py`, `run-folder.py`, `session-branch.py` and `specs-git.py` run `git status` in the user's own trees with filters live**: git's own behaviour there, for the full review to judge (:46).
- **Every capped remote call in the family** (`code-handoff`, `specs-git`, `session-branch`) **has the askpass exposure** BR §4's calls now close (:56).
- **FH §6.2's `switch` fetches lazily in a partial clone.** This predates the batch (:68; `W/task-1.5-review.md`, M6).
- **Two scripts not touched by this batch**, from an automated security review (:107–:110):
  - `statusline-command.sh`:627's `printf '%b'` over input and filesystem values, a terminal-escape injection;
  - `session-branch.py`'s `write_from` and `write_bytes`, whose parent path components are not guarded against a symlink.

  Both were added to the full review with `session-branch.py`'s treeless-clone lead.
- **`code-scanner`'s fetch, pull and `set-head` lack BR §4's no-prompt settings, and its pull has no cap** (:114).
- **`git status` without `--no-optional-locks` rewrites `.git/index`** (the stat cache): `code-scanner` step 2 and the commands' Phase 0 and 1 status calls, family-wide (:126; `W/task-1.7-rereview1.md`, *Leads*).

**Carried elsewhere, also out of scope:**
- Two `docs-workflows` defects from a peer session's B67 audit are scheduled as a small `docs-workflows` batch after DOC-D-G1 batch 4 (:100–:103). They are `docs-profile-schema.md`:32's untracked-profile compare, and the working-tree reads of gated deliverables, which TF now holds as DOCS-UNGATED-READS (TF:307, open).
- Batch 3's coupling rotation is re-planned against this tree (:162, :191).
- **NO-REF-WORDING**, TF's *From B70* entry, came with the second merge. B72 then reworded every other plugin's share, and the third merge brought the entry as it now stands: **`docs-workflows`' share alone**, two sites (TF:317–325, the entry at :321). The ledger carries that share to the same small `docs-workflows` batch (`W/progress.md`:196).

## After this record was written

Three gates — `python3 scripts/validate-catalog.py`, `./scripts/check-id-grammar.sh --root .` and `./scripts/check-docs.sh --root .` — run once more on the tree holding this record. Their result is not written here, since writing it would change the file they read; it is reported with the commit.

## What was not verified

- **No trace was re-run for this record** (section 6). Their outcomes are the reports'. Their scratch fixtures were not checked for whether they still exist.
- **No live agent ran a command's prose.** Every trace in section 6 walks the prose, or runs the real git calls in its order, with the orchestrator's reading simulated.
- **The reviews' verdicts and counts** are their files' and the ledger's (section 8).
- **The 25 new `as last fetched` hits and the 55 `before anything is written` hits outside history** were counted (V11), not read here. The `as last fetched` hits were read by the close. The `before anything is written` population was read by Task 1.8's fix round (its M7) and by the final fix wave's M5 sweep (`W/final-fix1-report.md`, its site table).
- **The live check** batch 1 adds to `docs/superpowers/to-test-on-real-project.md`, a `--next` run in a shallow clone whose base drafted a unit, has not been run. It is the maintainer's manual list (`W/progress.md`:164).
- **The full CI list ran at `9f7764cb0`, before this version of the record was written** (V13). The record's own commit changes this one markdown file, which holds no mermaid block; the three gates above ran over it.
- **This record was not reviewed** before it was committed: neither its first version nor this one.
