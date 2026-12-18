# The docs-workflows to-fix release of 2026-12 — `docs-workflows` 1.56.0, `workflows-core` 1.114.6, `product-workflows` 3.99.12 — verification record

**Plan:** the docs-workflows to-fix plan of 2026-12-15 for thirteen open entries of `docs/superpowers/to-fix.md`, with the maintainer's answers of the same day (every recommendation accepted, Q0 (a) to Q12 (a)) and the maintainer's rulings on batch 2's review (B1, *Read the PRD's branch*, and M1, `phase-handoff.md:488` approved by name). The plan lives outside the tree, in `R/plan.md`. **Release:** `docs-workflows` 1.55.1 → **1.56.0**, `workflows-core` 1.114.5 → **1.114.6**, `product-workflows` 3.99.11 → **3.99.12**, each section dated 2026-12-18; both batches ship in the one `docs-workflows` 1.56.0, as the maintainer's answers allowed where both land before the release is cut. **Branch:** `release/docs-to-fix-2026-12`, cut from `origin/main` at `2c2de5b4f`, which merged, in this order, batch 1 (`fix/docs-to-fix-1b` at `dd5a4c52c`: part 1a, part 1b and ARGV-LOCALE), batch 2 (`fix/docs-to-fix-b2` at `8ca632055`: DOCS-UNGATED-READS, NO-REF-WORDING, AUDIT-VERSION-CLASS and rulings B1 and M1) and the acli drift-issue fix (`fix/acli-drift-issue-body` at `bb1f9148a`). After the merges came five wording commits, the release commit `5e78e110d`, the final review's fix wave (`1e72d5af3` to `da1fa092c`), and the final re-review's NITs (`60f6985d6`).

**Measured at `60f6985d6`**, the head at dispatch, against its merge base with `origin/main`, `2c2de5b4f`. This record was written after the final fix wave and its NITs, as `CLAUDE.md` asks of a verification record, and it is the release's last commit before landing.

`R` below is the session scratchpad's `docsfix/` folder, which holds the plan, the briefs, every report and every review; `T` is its `verify/` folder, which holds this record's harnesses, fixtures and logs. Neither is in the tree, so their files are cited by name. Short names: BL `plugins/docs-workflows/scripts/backlog-lines.py`; KD `plugins/docs-workflows/scripts/key-discovery.py`; BR `plugins/docs-workflows/references/docs-iteration/backlog-run.md`; BF `plugins/docs-workflows/references/docs-audit/backlog-format.md`; DV, DC, DW, AUD, DOC and RN the `/docs-verify`, `/docs-capture`, `/docs-write`, `/docs-audit`, `/document` and `/release-notes` command files under `plugins/docs-workflows/commands/`; PH `plugins/workflows-core/references/phase-handoff.md`; CL `plugins/docs-workflows/CHANGELOG.md`; TF `docs/superpowers/to-fix.md`; TT `docs/superpowers/to-test-on-real-project.md`; "the coupling file" `.claude/rules/plugin-updates-coupling.md`; "the hook" `plugins/docs-workflows/hooks/changelog-owners-reminder.py` and its wrapper `.sh`.

**Where each figure comes from.** Sections 1 to 5 and 7 were measured on this tree on 2026-12-18, each by the command beside it, and **every proof in section 5 was re-run for this record** at `60f6985d6`, on fixtures built here. Sections 6 and 8 state the reports and reviews in `R`, each cited by file, and checked against the tree where a sentence says so. Where a measured value and a report's value differ, the sentence says so.

## Where and how it was measured

- **The machine.** 12 cores (`nproc`), Linux 6.18.67, git 2.56.1, Python 3.15.2 as `python3` and Python 3.13.18 as `/usr/bin/python3.13`, the locale `en_US.iso885915` installed (`locale -a`), Node 26.14.0 with npm 11.21.3, `jq` 1.8.2, Claude Code 2.1.352. The load average stood between 5 and 12 during the runs, other sessions' work among it.
- **Where.** Every command ran from the worktree root unless it says otherwise. The proofs read `git archive`s of the tree — `T/head/` at `60f6985d6`, `T/base/` at `2c2de5b4f`, `T/rel/` at `5e78e110d` (the release commit, before the final fix wave) and `T/pre/` at `0aff89e2f` (batch 1 before ARGV-LOCALE) — so nothing they ran touched the worktree. Python harnesses ran as `python3 -I -B`; the standalone self-tests ran as `python3 -B`, as the commands run the scripts but writing no bytecode. Nothing was pushed, merged or switched in any tree, and no stash was used.
- **The remote.** `git fetch origin` ran once, at 12:01 UTC, before anything else; `gh pr list --state open` read the open pull requests. Every fixture repository is a throwaway one under `T`, its git calls under `GIT_CONFIG_GLOBAL=/dev/null` and `GIT_CONFIG_NOSYSTEM=1`, its data invented (keys `DEMO-7`, `DEMO-77`, `ACME-7`; author `t`, `t@example.invalid`), and none reaches a remote but a bare one beside it.
- **No agent was dispatched** and no `claude -p` ran.

## 1. The tree

- **V1. The branch, the head, a clean tree.** Commands: `git branch --show-current`, `git rev-parse HEAD`, `git status --short`. Result: `release/docs-to-fix-2026-12`; `60f6985d69ce3772cfd6f791fa75a27f366b7c32`; nothing, before the gate chain (V12) and after it.
- **V2. `main`: the merge base, nothing since, and the versions free.** Commands: `git fetch origin`, then `git rev-parse origin/main`, `git merge-base HEAD origin/main`, `git merge-base --is-ancestor 2c2de5b4f HEAD`, `git rev-list --count HEAD..origin/main` and `origin/main..HEAD`; a reader of each `plugin.json` and its `marketplace.json` entry by `git show`; `git show 2c2de5b4f:plugins/<p>/CHANGELOG.md | grep -c '^## \[<v>\]'`; `git tag -l '<p>--v<v>'` and `git ls-remote --tags origin`; `gh pr list --state open`. Result:
  - `origin/main` is **`2c2de5b4f00c0d5d0e25adc527755d0a1d3271e1`** after the fetch, unmoved since the branch was cut. It is the merge base, `--is-ancestor` exits 0, **`HEAD..origin/main` counts 0** and `origin/main..HEAD` 114.
  - On `main`, `docs-workflows` is 1.55.1, `workflows-core` 1.114.5 and `product-workflows` 3.99.11, in `plugin.json` and the catalog alike. No `main` CHANGELOG holds a `[1.56.0]`, `[1.114.6]` or `[3.99.12]` heading in the plugin it would name, and no `<name>--v<version>` tag of the three exists locally or in the 7 lines `git ls-remote --tags origin` prints, **so the three versions are free on `main`**. `gh pr list --state open` prints `[]`: no open pull request claims them.
- **V3. The commits on top of `main`.** Commands: `git rev-list --count` over `2c2de5b4f..<ref>` for each merged head and for `HEAD`, with `--merges` and `--first-parent`; `git rev-parse <merge>^2` for the release's three merges; `git log --first-parent --reverse --format='%h %s' 2c2de5b4f..HEAD`. Result: **114 commits, 6 of them merges**:
  - **Batch 1, 58** (`2c2de5b4f..dd5a4c52c`, 38 on its first-parent chain, 3 merges): part 1a, 11 (`d94977252` to `a78eeb63a`); the merge of `origin/main` at `2c2de5b4f`, `81eb45aa1`; part 1b, 7 (`2dc765618` to `024baaa77`); the merge of part 1a's fix round (`bea7b36f6` to `2ef02b230`, 6), `0aff89e2f`; ARGV-LOCALE, 2 (`f872af838`, `fcf2cde07`); the merge of part 1b's fix round 1 (`41b123b13` to `84a15c148`, 14), `cc3ee5b35`; ARGV-LOCALE's fix round, 6 (`bc5063f3f` to `0054683ff`); part 1b's fix round 2 and the last NITs, 9 (`0ed9fb590` to `dd5a4c52c`).
  - **Batch 2, 32** (`2c2de5b4f..8ca632055`, all on one chain, no merge): the build, 5 (`521034090` to `65a451009`); fix round 1, 14 (`cf2a0e5a3` to `4ae3fef9c`, B1's `dcd24f0f1` and M1's `8442aeb6c` among them); fix round 2, 7 (`b62046e3a` to `8d796a97a`); fix round 3, 5 (`03842f74d` to `06c5d8919`); and `8ca632055`, the last NIT.
  - **The acli fix, 2**: `d16e0cf1c` and `bb1f9148a`.
  - **The release branch's own first-parent chain, 22**: the three merges, `71491a812` (second parent `dd5a4c52c`), `8769abdf6` (`8ca632055`) and `b7d729021` (`bb1f9148a`); step 1b's five wording commits, `345556273`, `8a3e64fba`, `d0ab30104`, `1db18af6c` and `e07898aef`; the release, `5e78e110d`; the final fix wave, 12, `1e72d5af3` to `da1fa092c`; the NITs, `60f6985d6`.

  58 + 32 + 2 + 22 = 114, and the merges are batch 1's 3 and the release's 3. Each merge's second parent is the reviewed head the brief names.
- **V4. The files.** Commands: `git diff --stat 2c2de5b4f HEAD | tail -1`, `--name-status` and `--numstat`, grouped by area. Result:
  - **`75 files changed, 2122 insertions(+), 638 deletions(-)`**: one added, `.claude/rules/docs-workflows-backlog-2.md`, and 74 modified. This record makes 76.
  - 46 under `plugins/docs-workflows/` (`+1,954 −508`). BL is `+1,069 −189` and KD `+160 −2`; the hook `+72 −11`, its wrapper `+3 −1`, `preload-context.sh` `+1 −1`; BR `+156 −15`; DC `+155 −62`, DOC `+52 −24`, RN `+49 −14`, DV `+32 −26`, DW `+19 −64`, AUD `+8 −6`; CL `+43`.
  - 9 under `plugins/workflows-core/` (`+39 −14`): PH `+5 −5`, `components.md` `+2 −1`, `next-phase-offer.md` `+2 −2`, the three generated parts `+4 −4`, the References page `+1 −1`, its CHANGELOG `+24`, `plugin.json` `+1 −1`.
  - 7 under `plugins/product-workflows/` (`+28 −12`): `create-prd.md` and `update-prd.md` `+2 −2` each, their pages `+1 −1` each, `coverage-ledger-format.md` `+4 −5`, its CHANGELOG `+17`, `plugin.json` `+1 −1`.
  - 8 rules files (`+31 −14`), `docs/maintainers/rationale.md` (`+5 −3`), TF and TT (`+43 −76`), `.claude-plugin/marketplace.json` (`+3 −3`), and `.github/workflows/acli-drift.yml` (`+19 −8`).

  46 + 9 + 7 + 8 + 1 + 2 + 1 + 1 = 75. **`.github/` changed**, so the local exception `CLAUDE.md` § Running the gates allows does not apply and the docs self-test runs in the chain (V12): `git diff --name-only 2c2de5b4f -- :/scripts/ :/.github/ :/.gitattributes` prints `.github/workflows/acli-drift.yml`. Nothing under `scripts/`, and neither `CLAUDE.md` nor `README.md`, changed.

## 2. The release

- **V5. The versions.** Command: a reader of every `plugin.json` and its `marketplace.json` entry at each ref, by `git show`. Result:

  | Plugin | HEAD `plugin.json` | HEAD catalog | `main` `2c2de5b4f` |
  |---|---|---|---|
  | `docs-workflows` | **1.56.0** | 1.56.0 | 1.55.1 |
  | `workflows-core` | **1.114.6** | 1.114.6 | 1.114.5 |
  | `product-workflows` | **3.99.12** | 3.99.12 | 3.99.11 |
  | `dev-workflows` | 4.73.4 | 4.73.4 | 4.73.4 |
  | `security-workflows` | 0.13.19 | 0.13.19 | 0.13.19 |
  | `prose-style`, `guideline-reviewers`, `acli` | 0.8.6, 1.2.13, 0.1.6 | the same | the same |

  **Three plugins are released**, the three whose shipped files changed (V4), each its next free version; `acli` takes none, its change being the repository's workflow file, not the plugin. `git diff 2c2de5b4f HEAD -- .claude-plugin/marketplace.json` shows the three version lines and nothing else.
- **V6. The CHANGELOG sections.** Commands: `grep -n -m3 '^## '` of each released plugin's CHANGELOG; each file's lines before its first section joined to its rest from the second section, compared by SHA-256 with `main`'s whole file; `git grep -c '^## .*Unreleased' HEAD -- 'plugins/*/CHANGELOG.md' | wc -l`. Result:
  - CL: `## [1.56.0] — 2026-12-18`, CL:8–50 (43 lines): a lead paragraph carrying *What changes for you* (:10), *Fixed* (CL:12, its twelve bullets at :14–25 naming the thirteen entries, LINE-SLIP and NBSP-QUOTE in one), *Changed* (:27), *Changed — the repository's instruction files* (:31), *Known limits that ship with this release* (:35, its nine bullets at :39–47);
  - `workflows-core`: `## [1.114.6] — 2026-12-18`, 24 lines, with *Known limits* (BRANCHCHECK-SUFFIX, ARGV-LOCALE-FAMILY) and the line "Released with `docs-workflows` 1.56.0" (:30);
  - `product-workflows`: `## [3.99.12] — 2026-12-18`, 17 lines, with *Known limits* (ARGV-LOCALE-FAMILY, and a pointer to BRANCHCHECK-SUFFIX);
  - each file's rest hashes as `main`'s file does, and **0 `Unreleased` headings**. The date is today's; five places carry it — the three headings and TT's two `Released 2026-12-18` lines (TT:652, :662) — and nothing gates a stale one if the landing slips past 2026-12-18 (UTC).
- **V7. The coupling.** Commands: `git diff 2c2de5b4f HEAD -- .claude/rules/plugin-updates-coupling.md`; the file's length by Python `len` at `2c2de5b4f`, `5e78e110d`, `da1fa092c` and HEAD. Result:
  - **Two bullets** stand at the top of the coupling file: :16, "Update `docs-workflows` to 1.56.0 on every machine that runs `/docs-workflows:docs-audit`, `/docs-workflows:docs-write`, `/docs-workflows:docs-verify` or …", and :17, "Update `workflows-core` 1.114.6 and `product-workflows` 3.99.12 with `docs-workflows` 1.56.0: no run breaks in either direction; what lags is text …". The diff adds those two lines and nothing else.
  - **The lengths**: 10,967 on `main`, 14,681 at `5e78e110d`, 15,109 at `da1fa092c` (the final fix report's figure) and **15,119** at HEAD, the NITs commit's "the older `components` §3" (N3) adding the last 10.
- **V8. The sizes and descriptions.** Command: each file measured as `scripts/validate-catalog.py` does, `len()` of the text read as UTF-8, from `git show <ref>:<path>`. Result:

  | File | `main` `2c2de5b4f` | **HEAD** |
  |---|---|---|
  | `CLAUDE.md` | 34,345 | **34,345** |
  | `.claude/rules/docs-workflows-backlog.md` | 19,206 | **18,917** |
  | `.claude/rules/docs-workflows-backlog-2.md` | — | **3,120** |
  | `.claude/rules/docs-workflows-backlog-map.md` | 15,392 | **18,175** |
  | `.claude/rules/docs-workflows.md` | 13,570 | **13,656** |
  | `.claude/rules/docs-workflows-2.md` | 5,734 | **6,026** |
  | `.claude/rules/release-notes.md` | 6,645 | **7,120** |
  | `.claude/rules/workflows-core.md` | 14,247 | **14,223** |
  | the coupling file | 10,967 | **15,119** |

  - **All 48 rules files are under 20,000** at HEAD (`git ls-tree --name-only HEAD .claude/rules/`, each measured as above); the largest is `docs-workflows-backlog.md` at 18,917. `CLAUDE.md` is untouched, 1,655 under its warning.
  - **The plugins' descriptions** are all unchanged against `main`, in `plugin.json` and the catalog alike: `dev-workflows` and `product-workflows` 899, `docs-workflows` 896, `security-workflows` 801, `prose-style` 676, `workflows-core` 585, `guideline-reviewers` 528, `acli` 502.
- **V9. The `workflows-core` edits approved by name, and the generated parts.** Commands: `git diff -U0 2c2de5b4f HEAD -- <PH, components.md, next-phase-offer.md, coverage-ledger-format.md>`, its hunk headers; `git diff --stat 2c2de5b4f HEAD -- plugins/workflows-core/reference-parts`; `python3 scripts/reference-parts.py generate` in `T/full/`, a `git archive` of HEAD, with the generated tree compared by `diff -r` before and after. Result:
  - PH changes five lines, each one the maintainer approved by name: :451 (§4.0's advisory row), :462 and :492 (the gated rows and the `epic.md` row), :719 (§5 rule 2, with B1's exception for `/release-notes`' own-branch read) — Q11 (a) — and :488 (§4.0's `release-notes.md` register row) — M1. `components.md` changes :56 (§3's rule, no caller named) and adds :145 (its *Consumers* line); `next-phase-offer.md` :206 and :208 (the `/create-prd` and `/update-prd` nodes); `coverage-ledger-format.md` §5.2 (:715–:721).
  - Three generated files changed, `reference-parts/next-phase-offer/pm.md` (`+2 −2`), `phase-handoff/handoff-to-main.md` and `phase-handoff/require-on-main.md` (`+1 −1` each). **`generate` on HEAD's archive prints `reference-parts generate: 0 written, 0 removed`**, and `diff -r` of the 36 generated files before and after prints nothing.
  - No other git authority moved: `git diff --stat 2c2de5b4f HEAD` lists no `specs-repo-git.md`, no script under `plugins/workflows-core/scripts/`, and no `workflows-core-git.md` or `workflows-core-handoff.md` rules file. Seven added lines in six command files name `commit-artifacts`, `specs-preflight`, `handoff-to-main`, `require-on-main` or `branch-check`. Counted per file at `main` and HEAD (`grep -oE` for those five names in backticks and for the `phase-handoff`, `specs-repo-git` and `specs-git` loads), DC, DW, DV, AUD, `create-prd.md` and `update-prd.md` hold the same counts; DOC and RN differ only by mentions of `specs-preflight` as what resolves `<default-ref>` (+2 and +1), one more `phase-handoff` load each, for §3.2's *Worktree matches the ref* test (DOC:544, RN:408), and, in RN, a `specs-repo-git` load for §3.5's `branch-key` and `branch-merged` (RN:410).

## 3. The to-fix entries closed

Command, for each: `git show <ref>:docs/superpowers/to-fix.md | grep -cE '^- \*\*<NAME> — '` at `2c2de5b4f` and HEAD; the closing lines by `grep -n` at HEAD; each case by its `ok` line in the standalone self-test (V10). **All thirteen count 1 on `main` and 0 at HEAD**, and TF's two new entries, ARGV-LOCALE-FAMILY (TF:225) and BRANCHCHECK-SUFFIX (TF:285), count 0 on `main` and 1 at HEAD.

| Entry | Closed by (HEAD) | Its proof |
|---|---|---|
| MOVED-BUDGET-FLAKE | BL's `_clock()` (:2270), read at `moved`'s three budget reads; `_VirtualClock` (:17899); `selftest()` (:21517) running every case on a clock nothing advances | `moved_records_budget_counted` (:18021), `walk_many_keys_read_in_time` (:12912) |
| ATTESTED-READBACK | a case holding `walk-new` and `walk-attest` to their read-back | `walk_attested_reads_back` (:14905) |
| HIDDEN-PAGE-PATH | BR:35's `PAGE_PATH`, no segment opening with `.`; BL's `_page_path` (:8657) | `page_path_hidden_segment` (:9954) |
| DOTSLASH-CONTENT-ROOT | BR:71's *The root form*, taken at Phase 0 step 7 of DW, DV and DC | `root_form_program` (:9998) |
| KD-CODE-FORMS | `references/key-discovery.md`:50 and :54 and KD's `FAMILY_DOC_PATHS` (:157) | KD's `docs_code_forms` (:1278) |
| SELF-GROUND-DV-DC | BR:169, §5 step 6's filter of `<top>`'s return; `export --omit` (BL:8701) passed by BR §13 | `export_omit` (:11550), `top_return_filtered` (:11607), `top_return_filter_dir_pinned` (:11664) |
| LINE-SLIP and NBSP-QUOTE | BR:540, §14's settle, before every quote-on-line test of DV and DC | `quotes_settled` (:16713) |
| CAPTURE-STALE | DC's `--discard` (*The discard* :209, its consent :918, write :1948, commit :1981); BF:113's `captured → missing` row; BL's `BACKWARD` (:1399) and `edit --walkthrough null` | `edit_walkthrough_cleared` (:11072), `edit_readback_pinned` (:11110), `moved_presumed_discard` (:10661), `moved_lifecycle_order_pinned` (:10571) |
| ARGV-LOCALE | 63 `python3 -I -X utf8` leads in `docs-workflows`' commands, references and agents (62 programs and BR §3's rule), and 3 in `hooks/`; `_utf8_restart_argv` in BL (:1145) and KD (:82); the hook's wrapper (`.sh`:12) | `inline_programs_utf8` (:21264), BL's `utf8_restart` (:21332), KD's `utf8_restart` (:931); section 5 |
| DOCS-UNGATED-READS | DOC:544 and RN:408, Phase 3's reads at `<default-ref>`; RN:410, *The PRD's own branch* (B1); AUD:158, Phase 2.5 step 2 at the default branch's commit; PH :451, :462, :488, :492, :719 | section 5 (the own-branch read) |
| NO-REF-WORDING | DOC and RN point at PH §4.4's rung (Q12 (a)); `on no ref` counts 0 in `docs-workflows`' commands (1 each in DOC and RN on `main`) | — |
| AUDIT-VERSION-CLASS | AUD:160, Phase 2.5 step 4's version held to BR §3's `VERSION`, and AUD:328's report line; RN:371–373, the line for a version outside the class | — |

**The lead counts** (`grep -rho "python3 -I -X utf8" plugins/docs-workflows/{commands,references,agents,skills}`): 63, and 66 with `hooks/` — `preload-context.sh`:41, the wrapper's `.sh`:12, and the hook's docstring. `python3 -I -c` and `python3 -I - ` count 0 under `plugins/docs-workflows/` outside its CHANGELOG. **ARGV-LOCALE-FAMILY's counts**, re-run with the entry's own three commands at HEAD: 34 `python3 -I` leads in 21 files, 23 `python3 -c` programs in 11 files, and 5 hook programs in 3 files — the entry's figures, and the release report's.

## 4. The self-tests

- **V10. `backlog-lines.py`: 328 cases, 12 of them new.** Commands:
  - `python3 -B plugins/docs-workflows/scripts/backlog-lines.py --selftest`, from 12:06:54 to 12:09:14 UTC, and again as the chain's step 31 (V12);
  - the same under `LC_ALL=en_US.iso885915 /usr/bin/python3.13`, where the script starts itself again under `-X utf8`, from 12:06:54 to 12:09:15 UTC;
  - `grep -o '^def case_[a-z0-9_]*'` of BL at `2c2de5b4f` and HEAD, compared with `comm`, and `git log --reverse -S 'def case_<name>(' 2c2de5b4f..HEAD -- <BL>` for the commit that added each name only HEAD defines.

  Result:
  - **`selftest: 328 passed`**, exit 0, under both, each 330 lines, 328 of them `ok`, no `FAIL` and no skip line. **316 `def case_` on `main`, 328 at HEAD**, none of `main`'s gone.
  - **The 12 only HEAD defines**, by the commit that added each: `0d7eb2daf`, `walk_attested_reads_back`; `cd49f40ad`, `page_path_hidden_segment`; `27ada0aa1`, `root_form_program`; `eb6bb7eb8`, `quotes_settled`; `2dc765618`, `export_omit` and `top_return_filtered`; `3c3e3eb14`, `edit_walkthrough_cleared` and `moved_presumed_discard`; `63e186b87`, `edit_readback_pinned`; `f872af838`, `inline_programs_utf8` and `utf8_restart`; `cdca409e7`, `top_return_filter_dir_pinned`. 316 + 12 = 328. **Each of the 12, and `moved_records_budget_counted`, `walk_many_keys_read_in_time`, `moved_lifecycle_order_pinned` and `blank_text_copies_pinned`, prints `ok   <name>` exactly once** in each run (`grep -cE '^ok +<name>$'`).
  - The reports' counts, each re-derived as a step: 316 on `main` (batch 2's report), 320 after part 1a, 324 after part 1b, 326 after ARGV-LOCALE, 327 at `0054683ff`, once the merge `cc3ee5b35` had brought part 1b's `edit_readback_pinned`, and 328 from batch 1's last round on (`cdca409e7`) — the figure the release report, the final review, the final fix report and its re-review each give.
- **V10b. HEAD's new cases against `main`'s prose, the control.** Command: `T/bin/runcases.py`, which loads a BL by path and runs the named cases alone through its own `selftest()`, run on HEAD's BL copied into `T/ctl/`, an archive of `main`'s plugins, so that every command and reference it reads is `main`'s. Result: **`selftest: FAIL, 6 of 12 cases`**. The six that hold prose fail: `inline_programs_utf8` (61 places on `main` named, in ten files, `commands/docs-capture.md:88` first), `root_form_program` and `top_return_filtered` (§3 and §5 hold no such program: got 0, want 1), `top_return_filter_dir_pinned` (DV runs no filter: got 0, want 1), and `page_path_hidden_segment` and `quotes_settled`, whose extractor finds no program led `python3 -I -X utf8` in `main`'s BR and stops on an `IndexError` — failing closed rather than on its own assertion. The six that hold the script pass, as they must with HEAD's script: the reports' mutants of the script, which this record did not re-run, are their controls.
- **V11. `key-discovery.py`: 79 cases.** Commands: `python3 -B plugins/docs-workflows/scripts/key-discovery.py --selftest`, and the same under `LC_ALL=en_US.iso885915 /usr/bin/python3.13`. Result: **`selftest: 79/79 passed`**, exit 0, under both; 77 `def case_` on `main` and 79 at HEAD, the two new `case_docs_code_forms` (`52a8de247`) and `case_utf8_restart` (`f872af838`), each printed `ok` once.
- **The other self-tests** ran in the chain, each in V12's table.

## 5. The proofs, re-run

- **V13. ARGV-LOCALE's trace under `/usr/bin/python3.13` and `LC_ALL=en_US.iso885915`.** Both exist here (`python3.13 --version`, `locale -a`), and under that locale Python 3.13's UTF-8 mode is 0 and its file system encoding `iso8859-15`. Commands: `T/bin/trace.py <tree> /usr/bin/python3.13 <locale> <work>`, ARGV-LOCALE's harness (copied from `R/argv/`), which extracts each program from the tree's own bytes and runs it with the flags its own lead names, the arguments handed as UTF-8 bytes; `T/bin/trace-scripts.sh`, which runs `backlog-lines.py export --whole --omit docs/café` and `key-discovery.py scan --docs-content docs/café` as the commands run them, with no flag, on a scratch repository; `T/bin/probe.py`, which starts itself through BL's own `_utf8_restart_argv` and prints what the new process got. Result (`T/argv/programs.log`, `scripts.log`, `probe.log`):

  | Probe | `main`, Latin-9 | `main`, C.UTF-8 (reference) | HEAD, Latin-9 |
  |---|---|---|---|
  | the program lead | `python3 -I -c` | `python3 -I -c` | `python3 -I -X utf8 -c` |
  | §3 class test `rel-path docs/Gdańsk` | **exit 1** | 0 | 0 |
  | §3 class test `artifact-path specifications/PRD-café/ard.md` | **exit 1** | 0 | 0 |
  | §3 class test `rel-path docs/café` | 0 | 0 | 0 |
  | DV's source test, export root `…/docs/café` | **exit 1, `[null]`** | exit 0, `["src/x.py"]` | exit 0, `["src/x.py"]` |
  | §11's walk class test `ref` under `docs/imágenes` | exit 0, **the name read as `imÃ¡genes`** | exit 0, `imágenes` | exit 0, `imágenes` |
  | §11's image program, `state` and `place`, under `docs/imágenes` and `docs/zdjęcia` | absent, placed | the same | the same |

  | Script run (as the commands run it) | `0aff89e2f`, Latin-9 | `0aff89e2f`, C.UTF-8 | HEAD, Latin-9 |
  |---|---|---|---|
  | `export --whole --omit docs/café` | exit 0, **files 2, `docs/café/page.md` exported, the omit read as `docs/cafÃ©` omitting 0** | files 1, the omit 1 | files 1, the omit 1 |
  | `key-discovery.py scan --docs-content docs/café`: `content_paths` | **`docs/cafÃ©`** | `docs/café` | `docs/café` |

  `0aff89e2f` stands in for `main` in the second table, since `main`'s BL has no `--omit` (it is part 1b's). HEAD under Latin-9 answers each probe as the reference does. **The restart hands the bytes on**: `probe.py docs/café Gdańsk $'raw\xff'`, run as `python3.13 -I -B` under Latin-9, prints `utf8_mode` 1, `isolated` 1 and `dont_write_bytecode` 1, the new command line `python3.13 -X utf8 -I -B probe.py`, and the three arguments' bytes `646f63732f636166c3a9`, `476461c584736b` and `726177ff` — the bytes given. These are the figures ARGV-LOCALE's report gives, re-derived.
- **V14. The PRD's own-branch read of `/release-notes`, on a scratch fixture.** Command: `T/own/read.py <plugins> <specs> origin/main <path> <key>…`, which runs RN:410's *The PRD's own branch* in its order — `git symbolic-ref --quiet --short HEAD`; the name held for a `'` and then by BR §3's class test, `branch` class, extracted from HEAD's bytes and run with its own lead; `specs-git.py branch-key --branch '<name>' --key <K>…` and `branch-merged --ref refs/heads/<name> --default-ref origin/main`, HEAD's script — and prints the `Landed copy:` lines the paragraph and RN:408 name, and the `[FR#1]` line of the text read. The fixture (`T/own/`): a bare `origin.git` and its clone `specs/`, `main` holding a README, and `specifications/PRD-DEMO-7-gizmos/prd.md` (`[FR#1] Gizmos sync hourly.`) committed and pushed on `prd/DEMO-7-gizmos`. Result (`T/own/own.log`):

  | Case | branch-key / branch-merged | Read | Lines printed |
  |---|---|---|---|
  | 1. HEAD on `prd/DEMO-7-gizmos`, unmerged, the working copy edited to `every minute`, uncommitted | `prd`, `DEMO-7` / not merged | **the branch's commit: `hourly`** | `… is read as prd/DEMO-7-gizmos holds it — the PRD's own branch, not merged yet`, and `… differs from prd/DEMO-7-gizmos's committed copy — prd/DEMO-7-gizmos's committed copy is read; commit the working copy on prd/DEMO-7-gizmos first …` |
  | 2. the same, the key set `[DEMO-7-01, DEMO-7]` (an Epic-level run) | `DEMO-7` / not merged | the branch's commit | the same two |
  | 3. HEAD on `main`, the PRD only in the working tree (a declined handoff) | no plugin branch | nothing | `… is not on the default branch — not read; merge it first for this run to read it` |
  | 4. HEAD on `prd/DEMO-77-other`, the run keyed `DEMO-7` | `prd`, no key | nothing (`main` holds none) | — |
  | 5. a detached HEAD at the PRD's commit | `symbolic-ref` exits 1 | nothing | `… is not on the default branch — not read …` |
  | 6. HEAD on `prd/DEMO-7-it's` | the name holds a `'`, no class | nothing | — |
  | 7. HEAD on `prd/DEMO-7-empty`, unmerged, its commit holding no `prd.md` | `DEMO-7` / not merged | nothing | `… is not committed on prd/DEMO-7-empty — not read; commit it there first …` |
  | 8. `prd/DEMO-7-gizmos` merged into `main`; HEAD on rule 4's `prd/DEMO-7-gizmos-2`, its commit `every five minutes` | `DEMO-7` / not merged | **the branch's commit: `every five minutes`** | `… is read as prd/DEMO-7-gizmos-2 holds it …` |
  | 9. HEAD on `prd/DEMO-7-gizmos`, now merged | `DEMO-7` / merged, test 1 | `main`'s copy: `hourly` | — |

  The uncommitted edit is never read (case 1), a key the run does not hold never resolves a branch (case 4), a suffixed branch resolves (case 8), and every case the paragraph sends to `<default-ref>` reads `main` (cases 3 to 6 and 9). The harness plays the orchestrator: it is RN's text run in order, not a `/release-notes` run.
- **V15. The acli drift issue's fence, on crafted outputs.** Command: `T/acli/extract.py`, which prints the `run:` body of the step *Open or update the drift issue* from a workflow file, run on `.github/workflows/acli-drift.yml` at `main`, at `d16e0cf1c` (the fix's first commit) and at HEAD — HEAD's body equals the extraction the fix's own trace used, byte for byte; then `T/acli/run.py`, which runs each body under `bash` with `LANG=C.UTF-8`, `RUNNER_TEMP` a fresh directory holding the crafted `acli-version.txt` and `acli-drift.txt`, and a `gh` stub on `PATH` that answers `issue list` with `[]` and copies the `--body-file` it is handed, and reads the body: the opening fence's length, whether the first line after it that can close a fence of that length (`^ {0,3}` and at least that many backticks) is the step's own closing line, the version line, and whether a NUL byte reached the body. Result (`T/acli/run.log`), every run exiting 0:

  | Case | `main` | `d16e0cf1c` | **HEAD** |
  |---|---|---|---|
  | plain drift text | fence 4, closed by its own line | the same | **the same** |
  | a line of 7 backticks, then one of 4 | fence 4, **closed early** | fence 8, own line | **fence 8, own line** |
  | NUL and invalid UTF-8 bytes, then a line of 6 backticks | fence 4, **closed early**, NUL in the body | fence 4, **closed early** | **fence 7, own line, no NUL** |
  | a version line holding backticks, an escape, a tab and a bell | the version's code span **broken by its backticks** | backticks and control characters removed | **removed** |
  | no output files | the two default lines, fence 4 | the same | **the same** |
  | 60,000 bytes cut from a longer output: a 5-run before the cut, a 10-run after it | fence 4, **closed early** | fence 6, own line | **fence 6, own line** |

  So the fence is counted on what the issue holds, after the cut, and on bytes: `bb1f9148a`'s `LC_ALL=C grep -a` and the `tr -d '\000'` close the binary case `d16e0cf1c` left open. The step was run locally, not on a GitHub runner.
- **V16. The changelog-owners hook under the Latin-9 locale.** Command: the hook's real wrapper, `bash <tree>/plugins/docs-workflows/hooks/changelog-owners-reminder.sh`, run under `env -i` with `PATH` led by a directory holding a `python3` link to `/usr/bin/python3.13` (or to Python 3.15, the control), `LC_ALL=en_US.iso885915` (or `C.UTF-8`), `CLAUDE_PLUGIN_ROOT` the same tree's plugin, and a PostToolUse payload, UTF-8 bytes, naming a page; at `main`, at `5e78e110d` and at HEAD. The fixtures (`T/hook/`): two repositories whose profile's `content_root` is `docs/Gdańsk/` or `docs/café/`, `owners_spaces: [main]`, a page committed without `changelog` or `owners` and then modified. Result (`T/hook/trace.log`):

  | Wrapper and script | Python 3.13, Latin-9: `Gdańsk` / `café` | Python 3.15, C.UTF-8 |
  |---|---|---|
  | `main` | **no output**, exit 0 / **no output**, exit 0 | the warning, exit 0 |
  | `5e78e110d` | **no output**, exit 0 / **no output**, exit 0 | the warning, exit 0 |
  | **HEAD** | **the warning**, exit 0 / **the warning**, exit 0 | the warning, exit 0 |

  The warning is `{"systemMessage": "page.md — changelog: newest entry is none, expected an entry dated 2026-12-18; owners: add an owners block with docs-owner-placeholder. Run the docs-frontmatter skill."}`, both legs, as the page lacks both blocks. **Nine malformed payloads** (`T/hook/bad/`) — invalid UTF-8, empty, not JSON, a JSON array, a lone-surrogate escape, an escaped NUL in the path, a numeric path, a path in Latin-1 bytes, no `tool_input` — each give **exit 0 and no output** through HEAD's wrapper, under both Pythons. These are the final fix report's figures for NIT 4, re-derived on fixtures of this record's own.

## 6. The reviews, and what became of each finding

Statements. Each verdict and finding is its review file's in `R`, and each fix commit is on the branch (V3); none was re-derived here beyond what section 5 and V10 re-run.

- **Part 1a** (`part1a-report.md`, `part1a-review.md`): *CHANGES REQUIRED* — **MAJOR** the budget flake still in `moved_records_blobless_hundredth` and the cases like it; MINORs the unpinned §14 blank test and the references page; NITs the page's settle sentence, `./-x`'s root form and the schema's pointer. Fixed in `bea7b36f6` (every case on a never-advancing clock), `8630dd998`, `02e63733f`, `145147b54`, `d8c552c9f` and `2ef02b230`, merged into part 1b at `0aff89e2f`.
- **Part 1b** (`part1b-report.md`, `part1b-review.md`): *CHANGES REQUIRED* — **MAJOR 1** DC's argument invariant still forbade `--discard`; **MAJOR 2** the branch questions still said no command moves a unit back; MINORs 1–6 and NITs. Fixed in `41b123b13` to `84a15c148`; re-review `part1b-fix1-review.md` *APPROVED*, with MINOR A (the discard check's shallow clone) and NITs A to D.
- **ARGV-LOCALE** (`argv-report.md`, `argv-review.md`): *APPROVED, with three MINOR fixes recommended* — the byte hand-off unpinned under a single-byte locale, the "before anything else" wording and the second compile, and three program shapes the lint missed; fixed in `bc5063f3f` to `0054683ff`, two of them argued and upheld (the hoist cannot avoid the second compile; the review's regex matched correct content); re-review `argv-fix1-review.md` *APPROVED*, NITs N1–N3.
- **Batch 1's last round** took part 1b's MINOR A and NITs A to D and ARGV-LOCALE's N1–N3 together, in the nine commits `0ed9fb590` to `dd5a4c52c`; re-review `part1b-fix2-review.md` *APPROVED*, every finding resolved, with a new NIT E and five observations. Step 1b on the release branch took NIT E and observations 3 to 5 (`345556273`, `8a3e64fba`, `d0ab30104`, `1db18af6c`); the final fix wave took observation 1, the filter-directory pin (`da1fa092c`); observation 2 is section 8's lead.
- **Batch 2** (`batch2-report.md`, `batch2-review.md`): *CHANGES REQUIRED* — **B1** `/release-notes`' default-branch read against the family's own early-note offers, ruled by the maintainer as *Read the PRD's branch* and built in `dcd24f0f1`; **M1** PH:488, approved by name and fixed in `8442aeb6c`; **M2** the References page, **M3** the rung pointers, MINORs m1–m6 and NITs n1–n6, fixed in `cf2a0e5a3` to `4ae3fef9c`. Re-review `batch2-fix1-review.md` *APPROVED WITH MINORS* (N1, the suffixed branch, logged as BRANCHCHECK-SUFFIX; N2–N4, n-a to n-f), fixed in `b62046e3a` to `8d796a97a`; re-review `batch2-fix2-review.md` *APPROVED* (P1, p-a to p-e), fixed in `03842f74d` to `06c5d8919`; re-review `batch2-fix3-review.md` *APPROVED* (n-1), fixed in `8ca632055`.
- **The release** (`release-report.md`): the three merges, step 1b and the release commit; its concerns went to the final review.
- **The final whole-branch review** (`final-review.md`, at `5e78e110d`): *CHANGES REQUIRED* — **MAJOR 1** the settle's residuals and its owed measurement tracked only in the CHANGELOG; **MINOR 1** a settle claimed in the backlog map that did not ship; **MINOR 2** the leads' "never the working tree"; **MINOR 3** the coupling bullet missing `components` §3; **MINOR 4** the SELF-GROUND live check's omit order; NITs 1–5 (the merge remedy, "both of the plugin's scripts", the self-grounding overclaim, the hook's stdin decode, `workflows-core`'s *Known limits*); and the two observations. Fixed in the twelve commits `1e72d5af3` to `da1fa092c` (`final-fix-report.md`), NIT 4 by running the hook's script under `python3 -I -X utf8`, since a UTF-8 decode alone left it silent (V16). Re-review `final-fix-review.md`, at `da1fa092c`: *APPROVED*, every finding resolved, the pin acceptable, NITs N1–N4.
- **N1–N4** were applied after that re-review, in `60f6985d6`: the settle's live check opens each hand-made page with the page-level marker (N1) and records, for each quote refolded or refused, the characters that differed (N2); the coupling bullet says "the older `components` §3" (N3); TF:218's clause gains its connectives (N4). **No review file covers `60f6985d6`**; this record read its word diff against N1–N4 and checked that the stop it names, `DOCS_VERIFY_NO_PAGE_MARKER`, stands in DV and that BR §10.2 is the marker test it cites.

**Every finding listed is fixed in the commit named, accepted by a ruling or as a residual (section 8), or logged as a new to-fix entry.**

## 7. The full CI list

- **V12. Every `run:` step of `.github/workflows/validate-catalog.yml`, in order — all 42, as one `&&` chain under `set -o pipefail`, the docs self-test included.**
  - **The command**: `python3 <scratchpad>/gates/mkchain.py .github/workflows/validate-catalog.yml R/chain-release.sh`, with no skip flag, which found **42 `run:` steps, 42 in the chain**, each step's body in a block of its own after an `=== step <n>` line; then, from the worktree root, in the background, `bash R/chain-release.sh > R/chain-release.log 2>&1; echo "CHAIN_EXIT=$?" >> R/chain-release.log`. The chain's exit is its own, appended by the same shell, and read from the log.
  - **How it ran**: `ASSERT_PUBLISHED` unset, as a branch push leaves it; V17 arms it. Section 5's proofs and V10's self-tests ran beside it on the same machine.
  - **When**: 12:02:15 to 13:31:58 UTC, **89 minutes 43 seconds** (5,383 s), at `60f6985d6`, the load average near 11 from other sessions' work. HEAD was the same at the end, and `git status --short` printed nothing. This record was written in `T` and copied into the worktree only after the chain and V17 had run.
  - **Expected**: every step exits 0.
  - **Result: `CHAIN_EXIT=0`**, every step's `=== step <n>` line printed, 42 of 42, and no `FAIL` line in the log (`grep -c FAIL` counts 0). Each step's last line, as printed (`T/bin/steps.py` over the log):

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
  | 13 | Install the mermaid gate's pinned parser | `added 152 packages in 6s` |
  | 14 | Self-test the mermaid gate | `SELFTEST PASS` |
  | 15 | Check every mermaid diagram parses | `PASS: all 54 mermaid blocks in 1336 tracked markdown files parse (mermaid 11.17.2, marked 16.4.2)` |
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
  | 41 | Self-test the specs-repo git primitives | `specs-git selftest: PASS (2265 checks)` |
  | 42 | Check the specs-git mutants are not stale | `mutants: 195 checked, 0 stale` |

  - **The other lines**: step 2 also prints `=== <the worktree>` and `OK`; step 6 prints 435 `ok` lines before its `SELFTEST PASS`; step 7 prints check 9's two "not applicable" notes (`guideline-reviewers`, `prose-style`); step 40 prints one `NOTE` line, a signal inside the wait lock skipped, before its PASS. The chain ran no per-step clock, so this record gives no step times.
  - **Against the reports**: `check-questions` 41 commands, `check-branch-check` 25, 36 generated files fresh, 54 mermaid blocks in 1,336 files, `key-discovery` 79/79, `backlog-lines` 328, `specs-git` 2,265 checks and the mutants check 195, 0 stale — each the figure the release report's fast chain (41 steps, the docs self-test left out) and the final fix report give. The docs self-test, which the release report, the final review and the final fix report each left to this run, passes its 435 cases.

- **V17. The docs check armed as a push to `main` arms it.** Command: `ASSERT_PUBLISHED=1 ./scripts/check-docs.sh --root .`, after the chain, at `60f6985d6`. Expected: PASS, check 18 finding no `— Unreleased` section (V6). Result: **`AP_EXIT=0`**, from 13:32:16 to 13:40:36 UTC, on the clean tree at `60f6985d6` before this record was copied in: `PASS: docs are consistent with the plugin(s) under` the seven plugins, its other lines check 9's two notes.

**The printed EXITs at `60f6985d6`, as printed:** `CHAIN_EXIT=0` and `AP_EXIT=0`.

## 8. The accepted residuals and the new entries

Statements, checked against the tree where a sentence says so.

- **TF's *Accepted* gains seven entries** (`awk` over its *Accepted* section: 36 bullets on `main`, 43 at HEAD): MOVED-BUDGET-FLAKE's residual, a records-read git call still cut at the budget left, and the second `hanging` leg's real wait (TF:312); SELF-GROUND-DV-DC's content root of `.` (:334), its unverifiable evidence under the documentation (:335) and its root reached through a symbolic link (:336); CAPTURE-STALE's published images and history (:337) and its read where no merge base can be read (:338); and LINE-SLIP and NBSP-QUOTE's settle that folds quotes alone (:339), whose deferred measurement (Q0 (a)) is TT:657's live check. CL's *Known limits* states each of the seven (CL:39–45), and ARGV-LOCALE-FAMILY and the suffixed-branch limit (:46, :47).
- **TF's two new entries**: ARGV-LOCALE-FAMILY (TF:225), the other plugins' 34 `python3 -I` leads, whose counts section 3 re-derives; and BRANCHCHECK-SUFFIX (TF:285), under a section of its own for the batch whose re-review found it, GIT-G1 Part 3's to fix, stated in `workflows-core` 1.114.6's and `product-workflows` 3.99.12's *Known limits*.
- **The rulings that accepted a departure**: Q0 (a), the settle built before its measurement; B1, the own-branch read as §5 rule 2's exception; M1, PH:488 approved by name; one `docs-workflows` 1.56.0 for both batches; ARGV-LOCALE's restart over a flag at every call, and its one extra compile under a non-UTF-8 locale; NIT 4's `python3 -I -X utf8` in the wrapper rather than a self-restart; MINOR 1 settled by dropping the CHANGELOG's claim rather than regrowing the map; and the pin holding three clauses word for word, so a rewording of any edits the case in the same commit.
- **A lead the tree does not hold.** `part1b-fix2-review.md`'s observation 2 — `case_inline_programs_utf8`'s no-blank `<` alternative would flag correct HTML such as `<code>python3</code>` or `python3<!-- … -->` — was confirmed by the final review and left "not for this release" by it and by the release report; nothing in TF, TT, any plugin's CHANGELOG, `.claude/rules/`, `CLAUDE.md` or `docs/maintainers/` names it (`grep -rl` for `code>python3`, `no-blank` and `no blank before` over them prints nothing; `.claude/rules/docs-workflows-backlog.md` states the alternative, "or by a `<` with none", and not what it would flag). It fails closed and loudly, and the lint's five directories hold no such line today, so its population is 0; it is named here so that it is written down somewhere in the tree.

## After this record was written

The quick gates ran again on the tree holding this record before its commit — `check-docs.sh --root .`, `check-id-grammar.sh --root .` and `--baseline`, and the mermaid check, the gates that read this file. Their result is not written here, since writing it would change the file they read; it is reported with the commit. The record holds no mermaid block.

## What was not verified

- **The live checks.** TT's two new sections — batch 1's SELF-GROUND-DV-DC, DOTSLASH-CONTENT-ROOT, CAPTURE-STALE and *LINE-SLIP and NBSP-QUOTE — the settle on the measured pages*, and batch 2's LANDED-PRD and OWN-BRANCH-NOTE — have not been run: each needs a real documentation or specs repository and a live command run, and they are the maintainer's manual list. So the settle's benefit on the measured pages, Q0 (a)'s deferred measurement, is still unmade; Task 4.1's held returns are not on this machine.
- **No live agent ran a command's prose.** Every proof here runs the real scripts and the programs extracted from the commands' own bytes, with the orchestrator's reading played by a harness (V14 most of all); no `/docs-verify`, `/docs-capture --discard`, `/document`, `/release-notes` or `/docs-audit` ran end to end.
- **The reports' mutants were not re-run.** V10b's control shows that the prose-held cases fail on `main`'s text; the script-held cases' controls are the reports' mutants (`R/part1a-report.md`, `part1b-report.md`, `argv-report.md`, `final-fix-report.md`), not repeated here.
- **Python 3.11 and 3.12** are absent here, so the restart and the hook's `-X utf8` ran under 3.13 and 3.15 alone; macOS was not tried.
- **The acli workflow** ran as its extracted step under `bash`, with a `gh` stub; no GitHub runner and no real `acli` output.
- **The reviews' verdicts and finding lists** are their files' (section 6); `60f6985d6` was checked here and not reviewed by an agent.
- **This record was not reviewed** before it was committed.
