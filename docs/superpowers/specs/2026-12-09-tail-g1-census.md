# TAIL-G1 census — every stop of every command, and the tail it takes

TAIL-G1 makes every command's end-of-run sequence one shared thing (`docs/superpowers/specs/2026-12-08-tail-g1-shared-end-of-run-design.md`). Its §6.2 puts a census first: every stop of every command, read from the command's *Ending early* paragraph and its tail phases, with the members each stop runs, so that the smallest set of tail profiles covering every stop can be fixed. This document is that census. It has one row per (command, route), a route being a set of stops that run the same members in the same order with the same own actions, and its Result section fixes the profile set the script's table copies. Each plugin's section names the commit it was measured at, and every `file:line` in it is at that commit. Every command is read by the method below.

## How every census task reads a command

1. Record `git rev-parse --short HEAD` as the section's measured commit.
2. Locate the tail with `command grep -n -E 'Ending early|workflows-core:impl-maintenance|defect-reporter|emit-auto|emit-bugs|emit-manual|emit-prompt|args: "followup-emission"\)|emit-cost|run-flags skip-cost|deferred|resume-pointer|close-run|args: "end"|specs-repo-git commit-artifacts|cedes' <file>`.
3. Read the **Ending early** paragraph whole, and each phase those hits fall in, with the Read tool.
4. List the routes:
   - the finished run;
   - every stop route the paragraph names;
   - every stop the phases name that the paragraph does not;
   - the pre-preflight stops;
   - a cede;
   - an exit-9 stop, where the run folder belongs to another session (no tail: run-folder invariant 2).
5. **Cross-check the stop ids.**
   - Find the prefix the command's named stops share, from its paragraph.
   - List them with `command grep -oE '\b<PREFIX>[A-Z0-9_]+\b' <file> | sort -u`.
   - Confirm each id is in a row, or in the section's *Not a stop* list with its reason (a field name or an example, say).

## Marks

M = maintenance (`impl-maintenance`, or `defect-reporter` under `--skip-feedback`); F = feedback (`emit-auto`/`emit-bugs`; `emit-manual`/`emit-prompt` in the logging commands); U = follow-ups; C = cost (`emit-cost`, `run-flags skip-cost`, or the §13.1 deferred record); R = the resume pointer; E = the commit (`end`).

## Rows and profiles

**Row format:**

| Command | Route — its stops | Members, in order | Own actions, and between which members | Profile | Where |
|---|---|---|---|---|---|

- `Profile` is one of the candidates of §6.2:
  - `full` (M F U C R E);
  - `no-resume` (M F U C E);
  - `refusal` (C E);
  - `commit-only` (E);
  - `none`.

  Read it by PD2: a member the command never runs does not stop a row being `full`. Where no candidate fits, write `NEW: <marks>`, for Task 5's Result.
- `Where` is `file:line` at the measured commit.

**A member a route runs only under a condition** (the environment comparison's *Stop*, `--skip-costs`, `misrooted`) still counts as run. Report-only is the member's own business (`specs-repo-git` §4's refusal tail).

**A finished run whose `close-run` `close` exits 9** has a row of its own in each command that keeps a run folder. That row describes only what comes after the finished run's members, which have already run by then: nothing, since the terminal commit never runs (`workflows-core:run-folder` `close-run` step 2). Its Members column is `—`, followed in brackets by the finished run's members, and its profile is `none`, because `end` is never called.

## dev-workflows

Measured at `6ad3e4975`. The six command files are byte-identical at `af9b4d270`, where the method's worked example was taken (`git diff --stat af9b4d270 6ad3e4975 -- plugins/dev-workflows/commands` prints nothing), so the worked example's line numbers still hold; its rows are re-derived below, with the own actions it left out added. No command of this plugin cedes: `cedes` matches no line of any of the six.

### `/design`

| Command | Route — its stops | Members, in order | Own actions, and between which members | Profile | Where |
|---|---|---|---|---|---|
| `/design` | finished run (a *Stop* at Phase 8's opening comparison included: the same members under `specs_git: misrooted`) | M F C R E | Phase 7's handoff, once per Epic the *Next Epic* loop takes, before M, the run's redacted session files declared in its `deliverable_paths`; Phase 8's run-environment comparison (`session-hygiene` §6 point 3) before M, where this run created or resumed `_design-session.md`; `close-run` between R and E. `/design` runs no U. | `full` | design.md:793, 812, 815, 830, 862, 884, 890, 892 |
| `/design` | every named `DESIGN_*` stop after the preflight (`DESIGN_BRD_NOT_SLICED`, `DESIGN_NO_SPEC`, `DESIGN_EPIC_NOT_LANDED`, `DESIGN_LINEAGE_FAILED`, `DESIGN_UPSTREAM_STALE`); Phase 0's stop on a folder it cannot place and step 4's on a PRD with nothing to design; the shared references' stops (`branch-check`'s, `require-on-main`'s stopping states, step 3's `ambiguous`, `misrooted` or `misnamed` PRD dir, Phase 2.5's `unmerged` ARD, the lineage check's *Stop*); every *Cancel* that ends the run after the preflight (*Open the run folder*'s *Cancel*, an escalation rule's at Phase 3 or 4, Phase 6's *Cancel the whole run*); every other ending answer or refusal (Phase 0 step 4's *Split*, Phase 1.5's relaunch on Opus, Phase 3's re-split or add-the-component-first, the strict gate's *I've remounted — re-scan*, Phase 7's refusal of an unresolved `- [ ]`); a stop on an Epic the *Next Epic* loop took; a plugin-gap halt | C E | `emit-block` at a plugin-gap halt, before it escalates; once the run folder is settled, `run-stop-line` after the stop message (and, on a *Next Epic* stop, after each earlier Epic's `Phase handoff (<EPIC>):` line) — *Open the run folder*'s *Cancel* prints only the `Run folder kept: …` line, as `run-stop-line` step 2 words it; Phase 8's opening run-environment comparison before C, where this run created or resumed `_design-session.md` — a *Stop* there makes C report-only and E skip; each redacted session file put back after that comparison and before C's first write or E, whichever comes first | `refusal` | design.md:30, 32, 107, 815, 865 |
| `/design` | a stop before the preflight: the address — none given or `invalid` (`DESIGN_NEEDS_KEY`), `ambiguous`, `misrooted` (`SPECS_PATH_INSIDE_TREE`), `misnamed` (`ADDRESS_FOLDER_NAME`), `absent` and its *Cancel* — step 2's `$SPECS_PATH` *Cancel*, or a run flag (`RUN_FLAGS_BAD_MODEL`, `RUN_FLAGS_MODEL_UNAVAILABLE`) | C E (`end --no-preflight`) | — | `refusal` | design.md:30, 38, 45, 80, 88, 93 |
| `/design` | a run-environment *Stop* at Phase 1's comparison on a resume (§6 point 1) or at Phase 7's (point 2), its line `RESUME_ENVIRONMENT_CHANGED:` | M F C R E, under `specs_git: misrooted` (F, C and R report-only; E skips) | `run-stop-line` after the stop message, the tail unguarded and no `close-run`; at Phase 7, the threat review's temporary files removed before M; each redacted session file put back before the tail's first write | `full` | design.md:30, 32, 240, 784, 788, 815, 901 |
| `/design` | a call of the run-folder script exiting 9, or a read exiting 2 with `run folder no longer exists`, before `close-run` (`DESIGN_RUN_TAKEN_OVER`) | — | — | `none` | design.md:111–115 |
| `/design` | a finished run whose `close-run` `close` exits 9 | — (after the finished run's M F C R; no E) | `close-run`'s `NOTE:`; no Final report | `none` | design.md:890; run-folder.md:252 |

**Stop ids.** `command grep -oE '\bDESIGN_[A-Z0-9_]+\b' plugins/dev-workflows/commands/design.md | sort -u` prints seven: `DESIGN_BRD_NOT_SLICED`, `DESIGN_EPIC_NOT_LANDED`, `DESIGN_LINEAGE_FAILED`, `DESIGN_NEEDS_KEY`, `DESIGN_NO_SPEC`, `DESIGN_RUN_TAKEN_OVER`, `DESIGN_UPSTREAM_STALE`. All seven are in rows: five in the second, `DESIGN_NEEDS_KEY` in the third, `DESIGN_RUN_TAKEN_OVER` in the fifth. The shared references' ids the file names are in rows too: `RUN_FLAGS_BAD_MODEL`, `RUN_FLAGS_MODEL_UNAVAILABLE`, and `SPECS_PATH_INSIDE_TREE` and `ADDRESS_FOLDER_NAME` at line 45 in the third; the same two at line 145 (step 3's PRD dir) in the second; `RESUME_ENVIRONMENT_CHANGED` (line 901), the line any `session-hygiene` §6 comparison's *Stop* prints, in the fourth, and in the first two as their Phase 8 comparison's *Stop*.

**Not a stop.** `RUN_FLAGS_` (line 102) is the prefix written as `RUN_FLAGS_*`, naming the run-flag stops of the third row. Phase 7's handoff *Cancel* declines the handoff and the run goes on, and *Stop here* at the *Next Epic* offer ends only the loop (design.md:30).

### `/implement`

`/implement` keeps no run folder (run-folder.md:5): its exit 9 is `run-state.py`'s session guard, which takes C and E (row 7), so it has no `none` row.

| Command | Route — its stops | Members, in order | Own actions, and between which members | Profile | Where |
|---|---|---|---|---|---|
| `/implement` | finished keyed run | M F U C R E | Phase 4's clearing of its handoff files (`run-state.py set files …`) before M; Agents 1–3 dispatched beside M; Phase 4.5's specs handoff, Phase 4.6's code-repo handoff (with the session-branch `commit`, `lift` and `put-back` where they apply), Phase 4.7's implementation record and Phase 5's report between F and U; `run-state.py remove` between R and E | `full` | implement.md:1385, 1394, 1459, 1474, 1494, 1510, 1548, 1581, 1682, 1711, 1734, 1740, 1742 |
| `/implement` | finished direct run (`mode: direct`) | M F U C E today (R not called) | as the keyed run, save Phase 4.7, which a direct run skips; `run-state.py remove` between C and E. **A difference batch 2 removes:** `/implement` direct mode never calls the pointer step today (it writes the pointer on keyed runs only), and PD3 requires the call. Called with nothing to write, as `/scan`'s keyless run already calls R, it runs M F U C R E. | `full` | implement.md:1552, 1734, 1740, 1742 |
| `/implement` | a stop before the preflight: the address — none given, `invalid`, `ambiguous`, `misrooted`, `misnamed`, `absent`, or on a resume a folder other than the earlier run's `unit_folder` — the session-model gate, the stopped-run question's *Cancel* or its `peek`, the specs-repository test (`IMPLEMENT_IN_SPECS_REPO`, a keyed run's), a token's checks, the no-description stop, the design-doc guard, or a run flag (`RUN_FLAGS_BAD_MODEL`, `RUN_FLAGS_MODEL_UNAVAILABLE`) | C E (`end --no-preflight`) | none: no run-state file of its own, so no removal, and no session-branch `put-back` before the preflight | `refusal` | implement.md:16, 22, 84, 89, 167 |
| `/implement` | a stop after the preflight and before the run holds a run-state file of its own: Phase 0's (`IMPLEMENT_BRD_NOT_SLICED`, `IMPLEMENT_NEEDS_SPEC`, `IMPLEMENT_SPEC_NOT_HANDED_OFF`, `IMPLEMENT_NEEDS_DESIGN`, `IMPLEMENT_DESIGN_NOT_HANDED_OFF`, `IMPLEMENT_LINEAGE_FAILED`, `IMPLEMENT_UPSTREAM_STALE`, a folder it cannot place, `branch-check`'s, `require-on-main`'s stopping states, an `unmerged` ARD, the lineage *Stop*, the picker's and the built-unit question's *Cancel*, *Split into Epics first*) and Phase 1's (its multi-component questions); on a resume, each before step 9's `init --resume` — step 4's run-environment *Stop* (under `specs_git: misrooted`), step 5's unproven state or *Cancel*, step 7's gate, step 9's chain exits | C E | §8.3's `put-back` before C, in session-branch mode where *Resuming* step 5 lifted the session files again; `emit-block` at a plugin-gap halt | `refusal` | implement.md:16, 91, 92, 94, 113 |
| `/implement` | a stop once the run holds its own run-state file that runs no Phase 4.6: Phase 1.4's own stops, Phase 1.7's escalations, Phase 2A's and Phase 2B's *Cancel* and *Stop*, Pre-Phase 3.5's *Cancel*, a snapshot that fails twice before the run's first edit, the run-state file's exit `4` met after an edit, and every other ending answer | C E | §8.3's `put-back` before C where `session_branch_lift` is `true` (none on exit `4`); `run-state.py remove` between C and E | `refusal` | implement.md:16, 624, 628, 632, 634, 1528, 1740 |
| `/implement` | a stop in Phase 4.6's *"Every run"* list, and a resumed run whose file holds `stopping` | C E | Phase 4.6 before C: the stop's reason written as `stopping`, then `finish-code-branch` with `clean_finish: false` and that reason as the blocking fact, with the session-branch `commit`, `lift` and `put-back` where they apply; `run-state.py remove` between C and E | `refusal` | implement.md:1514, 1524, 1740, 1783 |
| `/implement` | a run-state call exiting 9: the session guard, or `init --recover`'s tombstone | C E | none: no Phase 4.6, no `put-back`, no removal; C reads its keys with `read`. On a direct run from inside the specs repository, C passes `report_only: true` and E `--superseded`. | `refusal` | implement.md:622, 626, 1713, 1725, 1740, 1754, 1807 |

**Stop ids.** `command grep -oE '\bIMPLEMENT_[A-Z0-9_]+\b' plugins/dev-workflows/commands/implement.md | sort -u` prints eight: `IMPLEMENT_BRD_NOT_SLICED`, `IMPLEMENT_DESIGN_NOT_HANDED_OFF`, `IMPLEMENT_IN_SPECS_REPO`, `IMPLEMENT_LINEAGE_FAILED`, `IMPLEMENT_NEEDS_DESIGN`, `IMPLEMENT_NEEDS_SPEC`, `IMPLEMENT_SPEC_NOT_HANDED_OFF`, `IMPLEMENT_UPSTREAM_STALE`. All eight are in rows: `IMPLEMENT_IN_SPECS_REPO` in the third, the other seven in the fourth. `RUN_FLAGS_BAD_MODEL` and `RUN_FLAGS_MODEL_UNAVAILABLE` (line 22) are in the third.

**Not a stop.** No id. Phase 4.5's handoff *Cancel* and a *cancel* at Phase 6's follow-up preview are not stops (implement.md:16), nor is either *Investigate further* arm (implement.md:1526). On a direct run the specs-repository test prints a line and runs on (implement.md:167).

### `/ready`

| Command | Route — its stops | Members, in order | Own actions, and between which members | Profile | Where |
|---|---|---|---|---|---|
| `/ready` | finished run | M F U C R E | Phase 5's report, its step 2a's Agents 1 and 3 and its step 3 handoff, before M; Agent 2 dispatched beside M; `close-run` between R and E | `full` | ready.md:904, 919, 954, 970, 999, 1032, 1057, 1061, 1063 |
| `/ready` | a stop after the preflight: `READY_BRD_NOT_SLICED` and the stop on a folder step 1 cannot place; step 4's `ambiguous`, `misrooted` (`SPECS_PATH_INSIDE_TREE`) and `misnamed` (`ADDRESS_FOLDER_NAME`); every stop of `branch-check`'s that ends the run (§6.2's, and §6.1's after its *Switch*); the *Cancel* of step 3's checkout warning and of `READY_FOCUS_NOT_FOUND`'s question; Phase 4's plugin-gap halt | C E | `emit-block` at Phase 4's halt, before it escalates; `run-stop-line` after the stop message once step 1b has opened the run folder — every one of these but `READY_BRD_NOT_SLICED` and the placement stop | `refusal` | ready.md:33, 114, 1035, 1055 |
| `/ready` | a stop before the preflight: the address — none given or `invalid` (`READY_NEEDS_KEY`), `ambiguous`, `misrooted` (`SPECS_PATH_INSIDE_TREE`), `misnamed` (`ADDRESS_FOLDER_NAME`), `absent` and its *Cancel* — a run flag (`RUN_FLAGS_BAD_MODEL`, `RUN_FLAGS_MODEL_UNAVAILABLE`), and step 2's `$SPECS_PATH` *Cancel*, which the paragraph does not name | C E (`end --no-preflight`) | — | `refusal` | ready.md:33, 39, 47, 89, 147; specs-repo-git.md:738 |
| `/ready` | a call of the run-folder script exiting 9, or a read exiting 2 with `run folder no longer exists`, before `close-run` (`READY_RUN_TAKEN_OVER`) | — | — | `none` | ready.md:33, 122–126 |
| `/ready` | a finished run whose `close-run` `close` exits 9 | — (after the finished run's M F U C R; no E) | `close-run`'s `NOTE:` | `none` | ready.md:1061 |

**Stop ids.** `command grep -oE '\bREADY_[A-Z0-9_]+\b' plugins/dev-workflows/commands/ready.md | sort -u` prints four: `READY_BRD_NOT_SLICED`, `READY_FOCUS_NOT_FOUND`, `READY_NEEDS_KEY`, `READY_RUN_TAKEN_OVER`. All four are in rows: the first two in the second (`READY_FOCUS_NOT_FOUND` by its question's *Cancel*), `READY_NEEDS_KEY` in the third, `READY_RUN_TAKEN_OVER` in the fourth. The shared ids: `RUN_FLAGS_BAD_MODEL` and `RUN_FLAGS_MODEL_UNAVAILABLE` (line 39) in the third; `SPECS_PATH_INSIDE_TREE` and `ADDRESS_FOLDER_NAME` at line 47 in the third and at line 204 in the second.

**Not a stop.** `RUN_FLAGS_` (line 114) is the prefix written as `RUN_FLAGS_*`. `READY_FOCUS_NOT_FOUND`'s other two answers go on (ready.md:438). Phase 5's handoff *Cancel* and a *cancel* at Phase 7's follow-up preview are not stops, and a stop of `branch-check`'s §6.1 does not end this run unless it follows *Switch* (ready.md:33, 197).

### `/conformance`

| Command | Route — its stops | Members, in order | Own actions, and between which members | Profile | Where |
|---|---|---|---|---|---|
| `/conformance` | finished run | M F U C R E | Phase 5's writes — the in-place withdrawal of a follow-up line in `follow-ups.md` among them — Phase 5.5's Agents 1 and 3, Phase 6's handoff and Phase 7's report, before M; Agent 2 dispatched beside M; `close-run` between R and E | `full` | conformance.md:550, 697, 737, 800, 937, 945, 957, 959, 961, 967, 977, 979, 981 |
| `/conformance` | a stop after the preflight: step 3's `CONFORMANCE_BRD_NOT_SLICED` and `CONFORMANCE_EPIC_FOLDERS`; `branch-check`'s; step 4's gate; step 5's `CONFORMANCE_RECORD_BEHIND` and `CONFORMANCE_RECORD_UNMERGED`; step 6's lineage *Stop* (`CONFORMANCE_UPSTREAM_STALE`); (b)'s `CONFORMANCE_ARD_NOT_ON_MAIN`, its gate's own and `CONFORMANCE_NO_REQUIREMENTS`; (c)'s `CONFORMANCE_NOT_IMPLEMENTED`, `CONFORMANCE_PRD_NOT_IMPLEMENTED`, `CONFORMANCE_BRANCH_MISSING` and `CONFORMANCE_NO_CODE`; every run-ending answer — (c)'s *Stop until the branch is found*, *Stop until it is merged* and both its *Cancel*s, (d)'s probe *Cancel*, Phase 4's walk *Cancel*; Phase 5's `CONFORMANCE_LINEAGE_FAILED`; a plugin-gap halt | C E | `emit-block` at a plugin-gap halt, before it escalates; `run-stop-line` after the stop message once step 3a has opened the run folder — every one of these but step 3's two | `refusal` | conformance.md:138, 148, 150, 676, 975, 977 |
| `/conformance` | a stop before the preflight: steps 1–2's — `CONFORMANCE_TWO_ADDRESSES`, an `@<path>` outside the path's class (`ADDRESS_FOLDER_NAME`), none given or `invalid` (`CONFORMANCE_NEEDS_KEY`), `ambiguous`, `misrooted` (`SPECS_PATH_INSIDE_TREE`), `misnamed` (`ADDRESS_FOLDER_NAME`), `absent`, the `$SPECS_PATH` *Cancel* — or a run flag (`RUN_FLAGS_BAD_MODEL`, `RUN_FLAGS_MODEL_UNAVAILABLE`) | C E (`end --no-preflight`) | — | `refusal` | conformance.md:39, 45, 46, 48, 49, 52, 148 |
| `/conformance` | a call of the run-folder script exiting 9, or a read exiting 2 with `run folder no longer exists`, before `close-run` (`CONFORMANCE_RUN_TAKEN_OVER`) | — | — | `none` | conformance.md:80–84, 150 |
| `/conformance` | a finished run whose `close-run` `close` exits 9 | — (after the finished run's M F U C R; no E) | `close-run`'s `NOTE:` | `none` | conformance.md:979 |

**Stop ids.** `command grep -oE '\bCONFORMANCE_[A-Z0-9_]+\b' plugins/dev-workflows/commands/conformance.md | sort -u` prints fifteen: `CONFORMANCE_ARD_NOT_ON_MAIN`, `CONFORMANCE_BRANCH_MISSING`, `CONFORMANCE_BRD_NOT_SLICED`, `CONFORMANCE_EPIC_FOLDERS`, `CONFORMANCE_LINEAGE_FAILED`, `CONFORMANCE_NEEDS_KEY`, `CONFORMANCE_NOT_IMPLEMENTED`, `CONFORMANCE_NO_CODE`, `CONFORMANCE_NO_REQUIREMENTS`, `CONFORMANCE_PRD_NOT_IMPLEMENTED`, `CONFORMANCE_RECORD_BEHIND`, `CONFORMANCE_RECORD_UNMERGED`, `CONFORMANCE_RUN_TAKEN_OVER`, `CONFORMANCE_TWO_ADDRESSES`, `CONFORMANCE_UPSTREAM_STALE`. All fifteen are in rows: `CONFORMANCE_NEEDS_KEY` and `CONFORMANCE_TWO_ADDRESSES` in the third, `CONFORMANCE_RUN_TAKEN_OVER` in the fourth, the other twelve in the second. The shared ids are in the third: `RUN_FLAGS_BAD_MODEL` and `RUN_FLAGS_MODEL_UNAVAILABLE` (line 39), `ADDRESS_FOLDER_NAME` (lines 45 and 48) and `SPECS_PATH_INSIDE_TREE` (line 48).

**Not a stop.** `RUN_FLAGS_` (line 70) is the prefix written as `RUN_FLAGS_*`. Phase 6's handoff *Cancel* declines the handoff and the run goes on, and a *cancel* at Phase 8's follow-up preview drops only the items it names (conformance.md:148).

### `/upgrade`

`/upgrade` runs no U, C or R on any route: it emits no cost entry, and it writes no `resume.md` (`session-hygiene` §1's skip list). By PD2 its finished run is `full` and its stops `refusal`. A stop's tail is E alone, yet its profile is `refusal` (C E): `/upgrade` never runs C, so step 10's `commit-artifacts` is the whole of its refusal tail (upgrade.md:28).

| Command | Route — its stops | Members, in order | Own actions, and between which members | Profile | Where |
|---|---|---|---|---|---|
| `/upgrade` | finished run | M F E | step 6.5's per-component commits, step 7.5's code-repo handoff and step 7.6's removal of the run's handoff and tree-read files (none where the run folder is open), before M; `close-run` between F and E | `full` | upgrade.md:300, 318, 324, 340, 344, 346 |
| `/upgrade` | a stop after the preflight: Phase 0.5's (a stash git refuses, the dirty tree's *cancel*, a tree read that fails twice, the branch-start question's *Cancel*, a move git refuses, `pre_existing_dirty could not be written`); Phase 1's (a plan declined at step 7, every component `NOT_FOUND` or skipped, a conflict left unresolved); Phase 2 prep step 2's *Cancel this run*; a resumed run's (HEAD off the run's branch, *Stop the run* at *Edits made between sessions* or at a code-handoff §7.4 question); a plugin-gap halt | E | `emit-block` at a plugin-gap halt, before it escalates; step 7.6's removal of the run's handoff and tree-read files, where the run keeps no run folder; `run-stop-line` after the stop message once the run folder is open — its start-over form for every component `NOT_FOUND` | `refusal` | upgrade.md:28, 324, 346 |
| `/upgrade` | a run-flag stop before the preflight (`RUN_FLAGS_BAD_MODEL`, `RUN_FLAGS_MODEL_UNAVAILABLE`) | E (`end --no-preflight`) | — | `refusal` | upgrade.md:16, 28 |
| `/upgrade` | a call of the run-folder script exiting 9, or a read exiting 2 with `run folder no longer exists`, before `close-run` (`UPGRADE_RUN_TAKEN_OVER`) | — | — | `none` | upgrade.md:28, 40–44 |
| `/upgrade` | a finished run whose `close-run` `close` exits 9 | — (after the finished run's M F; no E) | `close-run`'s `NOTE:` | `none` | upgrade.md:346 |

**Stop ids.** `command grep -oE '\bUPGRADE_[A-Z0-9_]+\b' plugins/dev-workflows/commands/upgrade.md | sort -u` prints one, `UPGRADE_RUN_TAKEN_OVER`, in the fourth row. Every other stop of the command is unnamed. `RUN_FLAGS_BAD_MODEL` and `RUN_FLAGS_MODEL_UNAVAILABLE` (line 16) are in the third.

**Not a stop.** No id. What ends a component and not the run — Phase 1 step 6's *cancel the component*, an executor's `BLOCKED`, `NEEDS HUMAN`, a review that stayed blocked — and a step 6.5 commit that does not land, which ends the loop and goes on through step 7.5 to steps 8–10 (upgrade.md:28).

### `/vuln`

`/vuln` runs no U, C or R on any route: it emits no cost entry, and it writes no `resume.md` (`session-hygiene` §1's skip list). By PD2 its finished run is `full` and its stops `refusal`. A stop's tail is E alone, yet its profile is `refusal` (C E): `/vuln` never runs C, so Step 4's terminal `commit-artifacts` is the whole of its refusal tail (vuln.md:22).

| Command | Route — its stops | Members, in order | Own actions, and between which members | Profile | Where |
|---|---|---|---|---|---|
| `/vuln` | finished run | M F E | Step 3.9's code-repo handoff, once per CVE; Step 4's removal of the run's handoff and tree-read files (none where the run folder is open) and its result table, before M; `close-run` between F and E | `full` | vuln.md:364, 399, 417, 449, 453, 455 |
| `/vuln` | a stop after the preflight: Step 1's address stops (`VULN_ADDRESS_NOT_A_FOLDER`, an `@<path>` to a folder with no carrier, a folder the preflight has since switched off the checkout, a whole name that resolves `absent`, and `resolve-address`'s own); every stop `branch-check` makes; Step 1.5's (the first-CVE question's *Cancel*, a failed switch, a tree read that fails twice, residue in the tree before a CVE, `pre_existing_dirty could not be written`); Step 3's *Cancel this run*; a resumed run's (HEAD at another commit than a CVE's branch, *Stop the run* at *Edits made between sessions* or at a code-handoff §7.4 question); a plugin-gap halt | E | `emit-block` at a plugin-gap halt, before it escalates; Step 4's removal of the run's handoff and tree-read files, where the run keeps no run folder; `run-stop-line` after the stop message once the run folder is open — none for Step 1's address stops and `branch-check`'s, which come before it | `refusal` | vuln.md:22, 48, 49, 50, 399, 455 |
| `/vuln` | a stop before the preflight: a run flag (`RUN_FLAGS_BAD_MODEL`, `RUN_FLAGS_MODEL_UNAVAILABLE`), and two the paragraph does not name — Step 0's `ADDRESS_FOLDER_NAME` stop on an `@<path>` outside the path's class, and the `$SPECS_PATH` *Cancel* of *Required path environment variable unset* where an `@<path>` must be placed | E (`end --no-preflight`) | — | `refusal` | vuln.md:16, 22, 42; specs-repo-git.md:738 |
| `/vuln` | a call of the run-folder script exiting 9, or a read exiting 2 with `run folder no longer exists`, before `close-run` (`VULN_RUN_TAKEN_OVER`) | — | — | `none` | vuln.md:22, 63–67 |
| `/vuln` | a finished run whose `close-run` `close` exits 9 | — (after the finished run's M F; no E) | `close-run`'s `NOTE:` | `none` | vuln.md:455 |

**Stop ids.** `command grep -oE '\bVULN_[A-Z0-9_]+\b' plugins/dev-workflows/commands/vuln.md | sort -u` prints two: `VULN_ADDRESS_NOT_A_FOLDER`, in the second row, and `VULN_RUN_TAKEN_OVER`, in the fourth. `RUN_FLAGS_BAD_MODEL` and `RUN_FLAGS_MODEL_UNAVAILABLE` (line 16) and `ADDRESS_FOLDER_NAME` (line 42) are in the third.

**Not a stop.** No id. What ends a CVE and not the run — a fixer's `BLOCKED` or `BUILD_FAILED`, `NEEDS HUMAN`, a review that stayed blocked — and a CVE whose Step 3.9 commit did not land, which ends the loop and goes on through Step 4 whole (vuln.md:22).

## security-workflows

Measured at `6ad3e4975`. `/security-workflows:scan` does not cede: `cedes` matches no line of `scan.md`.

### `/scan`

| Command | Route — its stops | Members, in order | Own actions, and between which members | Profile | Where |
|---|---|---|---|---|---|
| `/scan` | finished run, keyed or keyless (on a keyless run R is called and `session-hygiene` §1 writes no file) | M F U C R E | Phase 7.1–7.5 (the reservations, the register commit, the unit note, the worktree's removal, the report) before M; Agents 1–3 dispatched beside M, or Agent 4 alone on a run that recorded nothing; the fix-back run record (`register.py commit`, effect `p76-fix-back`) right after U, for each finding whose line U's preview left out; the maintenance proposals after it, before C; `close-run`, which removes `run_dir`, or, where the run folder is unavailable, the `mktemp` `$run_dir` removal, between R and E; E passes `register_rebuild`; the settle line after E, where it applies | `full` | scan.md:480, 702, 720, 729, 736, 740, 742, 748, 752, 762, 764, 766, 770 |
| `/scan` | a stop after the preflight: each `SECURITY_*` line from step 4's preflight on (`SECURITY_SPECS_MISROOTED`, `SECURITY_USAGE` at step 5 and Phase 4, `SECURITY_NO_IMPLEMENTATION`, `SECURITY_PREREQ_PYTHON`, `SECURITY_PREREQ_WORKFLOWS`, `SECURITY_RESUME_REPORT_GONE`, `SECURITY_TREE_DIRTY`, `SECURITY_EPIC_MERGED`, `SECURITY_BRANCH_MISSING`, `SECURITY_NOTHING_TO_VERIFY`, `SECURITY_NOTHING_TO_TRIAGE`, `SECURITY_ALL_SKIPPED`, `SECURITY_NO_REPORT`); a stop `branch-check` makes at step 4; a switch or a fast-forward git refuses at Phase 1; a `register.py` exit 2 before 7.2 has written the run's record; every run-ending answer — step 8's *Cancel*, Phase 1's switch *Cancel*, Phase 3's *Cancel*, Phase 4's *Stop to clean the files*; Phase 3 step 5's skill that does not return control | C E | once step 5b has opened the run folder, `run-stop-line` after the stop message — its start-over form for `SECURITY_RESUME_REPORT_GONE` — save step 8's *Cancel* on a run that did not resume, which discards the folder instead; a scan folder Phase 4 created or copied into that no record names deleted, save where the run folder is kept (its place in the order unstated); 7.4's worktree removal, a report directory copied out first, where Phase 2 added one, before C; the `mktemp` `$run_dir` removal between C and E; E passes `register_rebuild`; the settle line after E, where it applies | `refusal` | scan.md:46–67, 69, 343, 545, 598, 766, 770 |
| `/scan` | a stop before the preflight: step 2's and step 4's `SECURITY_USAGE`, step 2's and step 4's `ADDRESS_FOLDER_NAME` on an `@<path>` outside the path's class, step 3's `$SPECS_PATH` *Cancel*, step 4's address stops (an `@<path>` to a folder with no carrier, `ambiguous`, `misrooted` with `SPECS_PATH_INSIDE_TREE`, `misnamed` with `ADDRESS_FOLDER_NAME`, `absent`), or a run flag (`RUN_FLAGS_BAD_MODEL`, `RUN_FLAGS_MODEL_UNAVAILABLE`) | C E (`end --no-preflight`) | — | `refusal` | scan.md:55–57, 75, 80, 85, 91, 93 |
| `/scan` | a call of the run-folder script exiting 9, or a read exiting 2 with `run folder no longer exists`, before `close-run` (`SECURITY_RUN_TAKEN_OVER`) | — | — | `none` | scan.md:69, 139–143 |
| `/scan` | a finished run whose `close-run` `close` exits 9 | — (after the finished run's M F U C R; no E) | `close-run`'s `NOTE:` | `none` | scan.md:766; run-folder.md:252 |

**Stop ids.** `command grep -oE '\bSECURITY_[A-Z0-9_]+\b' plugins/security-workflows/commands/scan.md | sort -u` prints fourteen: `SECURITY_ALL_SKIPPED`, `SECURITY_BRANCH_MISSING`, `SECURITY_EPIC_MERGED`, `SECURITY_NOTHING_TO_TRIAGE`, `SECURITY_NOTHING_TO_VERIFY`, `SECURITY_NO_IMPLEMENTATION`, `SECURITY_NO_REPORT`, `SECURITY_PREREQ_PYTHON`, `SECURITY_PREREQ_WORKFLOWS`, `SECURITY_RESUME_REPORT_GONE`, `SECURITY_RUN_TAKEN_OVER`, `SECURITY_SPECS_MISROOTED`, `SECURITY_TREE_DIRTY`, `SECURITY_USAGE`. All fourteen are in rows: `SECURITY_RUN_TAKEN_OVER` in the fourth, `SECURITY_USAGE` in the second (step 5, Phase 4) and the third (steps 2 and 4), the other twelve in the second. The shared ids are in the third: `RUN_FLAGS_BAD_MODEL` and `RUN_FLAGS_MODEL_UNAVAILABLE` (line 75), `ADDRESS_FOLDER_NAME` (lines 80 and 93) and `SPECS_PATH_INSIDE_TREE` (line 93).

**Not a stop.** No id. A *cancel* at the follow-up preview leaves a finding's line unwritten and returns it to `fix` (scan.md:742), and an exit 2 of the fix-back record stops nothing (scan.md:746).

## product-workflows

## docs-workflows

## workflows-core

## Result
