# GIT-G1 Part 3, batch 2b — the scripted handoff — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**This file is the second of batch 2's two plans.** It starts once batch 2a (`2026-12-11-git-g1-part3-batch2-scripted-handoff-and-gates.md`, beside it) has merged, and builds on its interfaces: `specs_git_handoff.py`, `others_open`, `ignored`, the `ask` object and its `--ended` answer, `PH_T` and `ph_pins()`, and the skill's `## Gates`.

**Goal:** Every producer's `handoff-to-main` — its consent choice, its branch, commit, push and pull request, and its outcome line — runs in `specs-git.py` through the `specs-git` skill, and no handoff moves the checkout under another run of the session without the user's answer; closing MIDRUN-HANDOFF's reverse order and D15's fifth bullet, and settling the parent design's rule gaps (i) and (ii).

**Architecture:** The handoff becomes three calls of the module, in the design's prepare-ask-act shape: `handoff prepare` reads everything the consent step shows and returns the array to present; `handoff act` gates, resolves the branch, asks before a move where another run is open, stages, commits and pushes, and returns the outcome; `handoff pr` opens the pull request from a body the run wrote. The record keeps the carried consent answer and the branches the run's handoffs made, which row B (batch 2a) then reads in place of a flag. The loader routes `phase-handoff handoff-to-main` to the skill; PH keeps its step-by-step text for a run where the script cannot start.

**Tech Stack:** Python 3 standard library; git ≥ 2.38; `gh` where present.

**Spec:** `docs/superpowers/specs/2026-11-13-git-g1-part3-design.md` (§4.4, §5.2, §9's *Batch 2*), its parent's §5.2 and §6, and `docs/superpowers/specs/2026-12-11-git-g1-part3-batch2-design-questions.md` (*the questions*). The `to-fix.md` entries this plan closes: MIDRUN-HANDOFF (its reverse order, as batch 2a left it) and D15 (its fifth bullet). HANDOFF-NOPR and UNTRACKED-REMEDY were closed in prose by bug batch B78; the script implements PH as B78 left it. Abbreviations as batch 2a's plan.

**Open questions this plan rests on:** `[M4]` (an answered offer a stop overtakes, option A), `[M5]` (*Not offered*, option A), `[M6]` (the merge waits for the DOC-D-G1 session's word), `[M7]` (an ignored declared path, option A).

**Base:** branch `feat/git-g1-p3-batch2b`, cut from `origin/main` after batch 2a has merged, in a worktree of its own; line numbers are re-derived in Task 1.

## Global Constraints

Batch 2a's, every one, with these in place of its branch name and subject prefix: `git branch --show-current` prints `feat/git-g1-p3-batch2b`; subjects `feat(git-g1-p3b2b): …`. In addition:

- **`handoff-to-main` stays behind the caller's consent** (PH §1 rule 7): `handoff act` runs only from the first option of a `handoff prepare`'s array, its answer recorded, or from a carried answer the record holds.
- **PH §1 rule 4, widened, binds the module**: no `push --force`, `branch -D`, `merge`, `rebase`, `reset`, `stash`, `checkout --`, `switch --discard-changes` or `switch -f`; a deliverable push rejected as non-fast-forward is reported, never replayed. A selftest check (`hact_never_destructive`) runs the group's worlds under a git wrapper that fails on any of those and asserts none was called.
- **The deliverable commit carries `Co-Authored-By`** (PH §1 rule 6) — the trailer the run hands in the message file, as `handoff-commit` takes it today.
- **The body, the title and the template fill are the run's** (PH §2.7, §2.7.1): the script never writes a pull-request body.

## Review Focus

1. **A run that died between the push and the pull request, run again.** The re-run reuses the branch, finds nothing to stage, and opens the missing pull request, as B78's rule says; a run whose branch already has an open pull request opens none. Test: Task 5's `hpr_nopr_reused` and `hpr_open_exists`.
2. **A producer offering more than one handoff in one run** (`/brd-reconcile`'s two; the *Next Epic* loops of `/design` and `/specify`), and a consent choice asked again after an interruption. Each offer carries its label, the second reuses the first's branch, and a choice asked again supersedes the earlier answer's line. Test: Task 2's `hprep_two_labels`, Task 6's `hdec_asked_again`.
3. **A `.git/config` the run cannot write** (a container's read-only mount of it), a `branch.autoSetupMerge=always` setting, and an `origin` that is unreachable, holds no `<default>`, or is not on `github.com`. The cut never writes an upstream; the probe's line is the one PH §4.3 gives each state. Test: Task 3's `hact_config_read_only`, `hact_autosetupmerge`, Task 2's `hprep_remote_<state>`.
4. **A declared path a customer or a designer named** — a space, `$(`, a backtick, a quote, a leading `-`, a line feed, bytes that are not UTF-8 — through `--path=` and a `deliverable_paths_file`. Staged, committed and named as itself, never a shell word. Test: Task 4's `hact_hostile_paths`.
5. **A run the user reported finished that goes on after all**, and reaches its own handoff while the later run is open. Its handoff's switch asks, and on *Still in progress* moves nothing. Test: Task 3's `hact_switch_other_open_after`.

---

## Rulings this plan takes

- **R1 — the run-folder fact stays the run's.** PH §2.2's *The branch an earlier session cut, on a resumed run* reads and sets a `run-folder.py` fact; `handoff act` takes the fact's value as `--recorded-branch <b>` and returns `branch`, and the skill's text has the run set the fact from it. The script calls no `run-folder.py`. *Cost if wrong:* one input and one output, kept by the run as it keeps them today.
- **R2 — the prepare call resolves the branch it would move to**, so the open-run question comes before the consent choice (the design's §4.4, *Where the question stands*); `--later` (for `/brd-package`, whose execution comes two phases later) skips that question at prepare, and `act` always asks. *Cost if wrong:* a resolution read twice.
- **R3 — `--own-branch` is retired** once row B reads the record's handoffs (Task 7). The skill stops naming it in the same commit; the flag becomes a usage error. *Cost if wrong:* none at runtime; a run whose text still passed it would see a usage error and correct the call, as the skill's exit-2 rule says.

## File map

- Modify the module (`handoff_prepare`, `handoff_act`, `handoff_pr`), the script (the `handoff` parser with `prepare`, `act`, `pr`; `end`'s carried-answer line), the lines (`hand.*`), the state (`consent`, `handoffs`), the skill (`## Handoff`; `## Gates` loses `--own-branch`), a generated `plugins/workflows-core/skills/specs-git/handoff.md` (the run's judgment text: PH §4.0's three rules the entry file holds in part, §2.7, §2.7.1, §2.9), the loader and `entry-files.md`, PH's `reference-entry-files` block and §2, §4.1, §4.3, `plugins/workflows-core/reference-parts/` (regenerated), `scripts/reference-parts.py` and fixtures, `workflows-core:architecture-promotion` §11.2, `plugins/product-workflows/commands/brd-package.md` (Phases 7 and 9 only), the selftest (groups `hprep`, `hact`, `hpr`; checks in `end`, `rom`, `skill`), the mutants, `to-fix.md`, `to-test-on-real-project.md`, the rules files, `rationale.md`, the docs pages, the manifests and CHANGELOGs, the record.

---

### Task 1: Merge `main`, and re-baseline

- [ ] **Step 1:** `git merge origin/main` (never a rebase), taking batch 2a and whatever else has merged (TAIL-G1's batch 2 among the likely).
- [ ] **Step 2:** Re-derive and record: the full selftest's PASS line; `mutants.py --check`; `wc -c` of PH and `reference-parts/phase-handoff/handoff-to-main.md`; the 22 + 1 producers (`grep -lE 'phase-handoff handoff-to-main' plugins/*/commands/*.md` and `architecture-promotion.md` §11.2); B78's text of PH §2.2's cut, §2.3's reused-branch rule, §2.6 and §4.1's *Switch refused* and *Nothing to commit* rows, quoted in the report, since Tasks 3 to 5 implement them as they stand.
- [ ] **Step 3:** Read with the Read tool, so the rules load: `CLAUDE.md`, PH (one range), the script (one range), the selftest (one range), `.claude/rules/plugin-updates-coupling.md`.
- [ ] **Step 4:** Gates. Expected `EXIT=0`.

---

### Task 2: `handoff prepare` — the consent step, its lines, and *Not offered* `[M5]`

**Files:** the module, the script's parser, PH §4.1 (*Not offered* row) and §4.3 (the prepare call's place), the lines (`hand.flags`, `hand.no-remote.*`, `hand.not-offered`, the four arrays), the state (`consent`), the selftest (group `hprep`), the mutants.

**Interfaces:**
- Consumes: 2a's `others_open` and `ask` shape; `env_line` and `end`'s environment comparison (Part 2a's D4); `owner_repo_of`; `sb.git_bounded`.
- Produces: the CLI `specs-git.py --specs <root> handoff prepare --command /<name> --started <stamp> --class gated-stopping|gated-fallback|advisory|unread --prefix <pfx> (--folder=<f> | --keyless harvest|promote) [--label '<the handoff>'] [--later] [--not-offered '<reason>'] [--ended <stamp>]...`.
- Produces: `handoff_prepare(host, root, command, started, cls, prefix, folder=None, keyless=None, label=None, later=False, not_offered=None, ended=()) -> dict`: where `not_offered`, `{"print": [<hand.not-offered>], "ask": None, "offered": false}`; else the flag line where the record carries `blocked` or `misrooted` (and no probe), else PH §2.1's probe — `test -n` on origin's URL, the bounded fetch again where the start said `offline: true`, the `ls-remote` that tells *fetch failed while origin answers* from *origin holds no `<default>`* from `unreachable`, and `owner-repo` for the forge notice — and the one no-remote line PH §4.3 builds from what it found; the branch §2.2 would hand off on (Task 3's `resolve_branch`, read-only); where that branch is not HEAD and not `later`, `others_open` first (an `ask` of kind `moving`, `<the move>` `the handoff's switch to <branch>`, returned before the consent array); then `{"ask": {"kind": "consent", "print": [<the line, where one applies>], "choices": [<the class's array>], "on": {"1": {"act": true}, "2": {"declined": true}, "3": {"declined": true}}}, "remote": "origin"|"none"|"unreachable", "noted": null|"fetch-failed"|"no-default", "label": label}`. `on["1"]` names no call: `handoff act` needs the message file and the paths the run writes after the answer, so the skill builds that call from the handoff's parameters (Task 8).
- Produces: the record field `consent`, `{<label or "">: {"class", "remote", "noted", "answer": null, "acted": false, "at"}}`, written by prepare; `answer` written by Task 6.

- [ ] **Step 1: Word in PH first** — §4.1's new row `Phase handoff: not offered — <reason>` `[M5]`, printed only where a producer's text names a reason at its consent step, and the sentence it replaces ("never offered … none for the third") rewritten by its class: a run that never reaches its consent step prints none; a producer that skips its offer for a reason its text names prints the row. §4.3: the prepare call is where the four steps above the array run.
- [ ] **Step 2: Write the failing checks** in a new group `hprep`: `hprep_class_<each of four>` (the array is PH §4.3's for the class), `hprep_flags_blocked`, `hprep_flags_misrooted` (the flag line, no fetch made), `hprep_remote_none`, `hprep_remote_unreachable`, `hprep_remote_fetch_failed`, `hprep_remote_no_default`, `hprep_remote_no_slug`, `hprep_remote_not_github` (each the line PH §4.3 gives, and the order and joining of several), `hprep_no_url_printed` (a URL carrying a credential: no line or field holds it), `hprep_other_open` (another run open, the branch not HEAD: kind `moving` before the consent array), `hprep_later_not_asked`, `hprep_head_branch_not_asked` (the branch is HEAD: no question), `hprep_two_labels`, `hprep_not_offered` `[M5]`, `hprep_records_consent`.
- [ ] **Step 3–5:** run to fail (`--group hprep`); implement; run `--group hprep --group lines`. Expected: PASS.
- [ ] **Step 6: Mutants** `hprep_hprep_other_open`, `hprep_hprep_no_url_printed`; killed; stale rewritten.
- [ ] **Step 7: Commit** — `feat(git-g1-p3b2b): the handoff's consent step runs in specs-git.py`.

---

### Task 3: `handoff act`, part 1 — the gate, the branch, and the move that asks

**Files:** the module (`resolve_branch`, `handoff_act`'s first half), the script's parser, PH §2.2 (only where a line is unworded), the lines, the state (`handoffs`), the selftest (group `hact`), the mutants.

**Interfaces:**
- Consumes: Task 2's record; `branch_merged`, `branch_key`, `safe_branch`, `handoff_diff`, 2a's `others_open` and `ignored`, `sb.lift`/`sb.put_back`.
- Produces: `resolve_branch(host, root, prefix, folder=None, keyless=None, keys=(), recorded=None, remote="origin") -> {"name", "how": "create"|"reuse"|"suffix", "ref", "substituted": bool}` — PH §2.2's intended name from the resolved folder's own name (never a title), the keyless `kb/harvest-<date>` and `kb/promote-<date>`, rules 1 to 4 (both refs; the `ls-remote --exit-code` confirmation of a remote-only ref, none where `remote` is `unreachable`; rule 3's ownership and `branch_merged` against the ref that exists; rule 4's lowest free suffix), and `recorded` tested first (R1).
- Produces: the CLI `specs-git.py --specs <root> handoff act --command /<name> --started <stamp> --prefix <pfx> (--folder=<f> | --keyless …) [--label …] [--recorded-branch <b>] [--path=<p>]... [--paths-from <file>]... [--inputs-from <file>] --message-file <file> [--ended <stamp>]...`.
- Produces: `handoff_act(…)`'s first half: §2.1's gate (env comparison; path, repo, writable `.git`; `blocked`; `misrooted`) → §4.1's *Gate failed* row; the safe-class test on HEAD; `resolve_branch`; where the switch or the cut would leave HEAD, `others_open` (kind `moving`) and nothing moved on an `ask`; the cut at HEAD where HEAD is `<default>` or a G2 branch, else at `<default-ref>` unless `handoff_diff --fork` over the declared paths and `--inputs-from` says the branch changed one (then at HEAD, with the *Stacked* clause), and at HEAD with that clause where git refuses the cut at `<default-ref>`; `--no-track` on every cut; the reuse switch, `switch --no-track -c <name> origin/<name>` where only the remote ref exists; git's refusal → §4.1's *Switch refused* row in B78's wording, nothing moved; in session-branch mode `lift` and `put-back` around the move. Then the record's `handoffs` gains `{"label", "branch", "how", "prefix", "at"}`.

- [ ] **Step 1: Write the failing checks** in a new group `hact`: `hact_gate_misrooted`, `hact_gate_blocked`, `hact_gate_env_changed`, `hact_unsafe_head`, `hact_rule2_new`, `hact_rule3_reuse_local`, `hact_rule3_reuse_remote_only`, `hact_rule3_merged_by_squash` (not reused: rule 4), `hact_rule1_remote_deleted` (`ls-remote` exits 2: absent), `hact_rule1_unreachable` (no `ls-remote` made), `hact_rule4_suffix` (the *Branch name substituted* clause), `hact_recorded_branch` (R1), `hact_keyless_kb`, `hact_cut_default_ref`, `hact_cut_stacked` (the branch changed an input: cut at HEAD, *Stacked*), `hact_cut_refused` (git refuses the cut at `<default-ref>`: at HEAD, *Stacked*), `hact_switch_refused`, `hact_config_read_only`, `hact_autosetupmerge`, `hact_session_branch`, `hact_switch_other_open_before` and `hact_switch_other_open_after` (kind `moving`, its `on["2"]` the wait line naming `the handoff's switch to <branch>`; nothing moved), `hact_switch_ended`, `hact_reuse_head_not_asked`, `hact_records_handoff`, `hact_never_destructive`.
- [ ] **Step 2–4:** fail; implement; run `--group hact --group handoff --group mode`. Expected: PASS.
- [ ] **Step 5: Mutants** `hact_hact_switch_other_open_after`, `hact_hact_rule3_merged_by_squash`, `hact_hact_config_read_only` (drop `--no-track`); killed; stale rewritten.
- [ ] **Step 6: `to-fix.md`** — MIDRUN-HANDOFF deleted, in this commit: its reverse order, the last of it, closes here.
- [ ] **Step 7: Commit** — `feat(git-g1-p3b2b): the handoff's branch and its move run in specs-git.py, and the move asks first`.

---

### Task 4: `handoff act`, part 2 — stage, commit, push, and the outcome line; D15's fifth bullet `[M7]`

**Files:** the module (`handoff_act`'s second half), PH §2.3 (D15's fifth bullet) and §4.1, the lines, the selftest (group `hact`), the mutants, `to-fix.md`.

**Interfaces:**
- Consumes: `handoff_stage`, `handoff_commit` (today's), `push`'s redaction, `ignored`.
- Produces: `handoff_act`'s second half: §2.3's staging over the declared paths, an ignored declared path staged with `git add -f` and named with its rule on the outcome line `[M7]`; the account of every declared path; nothing to stage → B78's reused-branch rule (a branch on `origin` with nothing new asks `handoff pr`'s probe, Task 5) or §4.1's *Nothing to commit* row, and the switch back to the branch HEAD stood on where the run created the branch and has nothing to commit (§2.3); §2.4's commit by pathspec with the run's message file and its index restore; §2.5's push, `push -u origin <branch>`, bounded, its output read only through `redact_text`, a non-fast-forward rejection reported on its row and never replayed; `remote: none` and `unreachable` → their rows, with the exact push to run later. Returns `{"row", "branch", "committed": bool, "pushed": bool, "unaccounted": [...], "print": [<the §4.1 line, for every row but the pushed one>], "next": null | {"run": "<handoff pr …>"}}` — `next` set where the push succeeded, or where B78's rule needs a pull request on a branch already on `origin`.

- [ ] **Step 1: Word in PH first** — §2.3's stage of an ignored declared path and the clause naming its rule `[M7]`; the sentence in §2.3 and in D15's text that says the stage leaves such a path unstaged, rewritten by its class.
- [ ] **Step 2: Write the failing checks** in `hact`: `hact_stage_commit_push`, `hact_unaccounted`, `hact_nothing_switch_back`, `hact_nothing_reused_on_origin` (B78's rule: `next` is the pull-request call), `hact_push_rejected` (reported, no replay), `hact_push_failed`, `hact_remote_none_row`, `hact_unreachable_row` (the exact push), `hact_reused_unfetched_clause`, `hact_ignored_declared` `[M7]` (staged with `-f`, the rule named), `hact_hostile_paths`, `hact_paths_from`, `hact_coauthored` (the trailer from the message file is in the commit).
- [ ] **Step 3–5:** fail; implement; run `--group hact --group handoff`. Expected: PASS.
- [ ] **Step 6: Mutants** `hact_hact_ignored_declared`, `hact_hact_push_rejected`; killed.
- [ ] **Step 7: `to-fix.md`** — D15's fifth bullet deleted, and D15 with it where nothing else of it stands, in this commit `[M7]`.
- [ ] **Step 8: Commit** — `feat(git-g1-p3b2b): the handoff stages, commits and pushes in specs-git.py`.

---

### Task 5: `handoff pr` — the pull request, a call of its own

**Files:** the module (`handoff_pr`), the script's parser, PH §2.6 and §4.2 (only where unworded), the lines, the selftest (group `hpr`), the mutants.

**Interfaces:**
- Consumes: `owner_repo_of`; the record's `handoffs` and `consent`.
- Produces: the CLI `specs-git.py --specs <root> handoff pr --command /<name> --started <stamp> --branch <b> --title '<title>' --body-file <file> [--label …]` and `handoff_pr(…) -> {"row", "pr": int|None, "url": str|None, "print": [<the §4.1 line>]}`: `owner-repo`'s slug test first (no `gh` call where it fails: §4.2's text); `gh pr list -R … --head <branch> --state open --json number,url`, bounded — an open one is reported, none opened; else `gh pr create -R … --base <default> --head <branch> --title … --body-file …`, bounded; a failure → §4.1's *PR not opened* row, in its no-`<default>` form where the probe noted that, and §4.2's text; the line's `<downstream-clause>` from the record's `consent` class. The record's consent entry is marked `acted: true`.

- [ ] **Step 1: Write the failing checks** in a new group `hpr` (a fake `gh` on `PATH` that logs its argv and prints what each case gives it): `hpr_opened`, `hpr_open_exists`, `hpr_nopr_reused` (Review Focus 1), `hpr_no_slug` (no `gh` call), `hpr_gh_missing`, `hpr_gh_fails`, `hpr_no_default`, `hpr_not_github`, `hpr_body_file_verbatim` (`gh` received the file, not a re-typed body), `hpr_downstream_clause_<class>`, `hpr_marks_acted`.
- [ ] **Step 2–4:** fail; implement; run `--group hpr`. Expected: PASS.
- [ ] **Step 5: Mutants** `hpr_hpr_open_exists`, `hpr_hpr_no_slug`; killed.
- [ ] **Step 6: Commit** — `feat(git-g1-p3b2b): the pull request is a call of its own`.

---

### Task 6: Declined, asked again, and an answer a stop overtakes `[M4]`; `/brd-package`'s preparation

**Files:** the module (the consent answer), the script (`end`'s carried-answer line), PH §4.1 (the new row `[M4]`; *A consent choice asked again*) and §4.3 (*What each option means*), the lines, the state, `plugins/product-workflows/commands/brd-package.md` (Phase 7 step 1, Phase 9's first two paragraphs; not its *Ending early*), the selftest (groups `hprep`, `end`), the mutants.

**Interfaces:**
- Consumes: Task 2's `consent` record and today's `declined` subcommand.
- Produces: `specs-git.py handoff answer --command /<name> --started <stamp> [--label …] --option 1|2|3` — records the answer; on 2 or 3 it prints §4.1's *Declined by the user* line with the class's clause and runs today's `declined` on the declared paths; an answer recorded again for the same label replaces the earlier one, whose line is void (§4.1, *A consent choice asked again*).
- Produces: `end` — where the record holds a consent answer `1` not `acted`, the line `hand.not-acted` before its `Specs repo:` line `[M4]`: `Phase handoff: NOT handed off — the run stopped before its handoff ran; <artifacts> stay written and uncommitted.`
- Produces: `/brd-package` Phase 7 calls `handoff prepare --later` and `handoff answer`; Phase 9 calls `handoff act` on the carried answer, and its open-run question comes there (R2).

- [ ] **Step 1: Word in PH** §4.1's `[M4]` row and its place in the row order.
- [ ] **Step 2: Write the failing checks**: `hdec_option2`, `hdec_option3` (each the declined line, the class's clause, the paths in the record's declined list), `hdec_asked_again`, `end_not_acted_line` `[M4]` (a recorded `1`, a stop before `act`: the line precedes `Specs repo:`), `end_acted_no_line`, `end_declined_no_line`.
- [ ] **Step 3–5:** fail; implement; run `--group hprep --group end`. Expected: PASS.
- [ ] **Step 6: `/brd-package`.** Edit Phase 7 step 1 and Phase 9's opening paragraphs to the three calls; leave *Ending early* and Phase 11 alone (TAIL-G1's; the questions' P19). Read both phases end to end after the edit, and its *Ending early*'s sentence on Phase 7's *Cancel*, which stays true.
- [ ] **Step 7: Mutant** `end_end_not_acted_line`; killed.
- [ ] **Step 8: Commit** — `feat(git-g1-p3b2b): a carried consent answer, its decline, and the line a stop leaves`.

---

### Task 7: Row B reads the run's own handoffs

**Files:** the module (`require_on_main`'s ownership), the skill (`## Gates`), PH §3.3 row B (only where its wording names how ownership is known), the selftest (group `rom`), the mutants.

- [ ] **Step 1: Write the failing checks** in `rom`: `rom_b_own_handoff` (the record's `handoffs` names HEAD's branch: `pass_amending` with no flag), `rom_b_other_label` (a handoff of this run under another label still owns it), `rom_own_branch_retired` (`--own-branch` is a usage error, R3).
- [ ] **Step 2–4:** fail; implement; remove the flag and every sentence of the skill naming it; run `--group rom --group skill`. Expected: PASS.
- [ ] **Step 5: Mutant** `rom_rom_b_own_handoff`; killed; every 2a mutant naming the flag's code rewritten.
- [ ] **Step 6: Commit** — `feat(git-g1-p3b2b): row B knows the run's own branch from its record`.

---

### Task 8: The skill, the loader's routing, and `/promote-decisions`

**Files:** the skill (`## Handoff`), the generated `handoff.md`, PH's `reference-entry-files` block, `reference-parts/` (regenerated), the loader and `entry-files.md`, `scripts/reference-parts.py` and fixtures, `workflows-core:architecture-promotion` §11.2, the selftest (group `skill`).

**Interfaces:**
- Produces: `Skill(skill: "workflows-core:specs-git", args: "handoff")` — the consent step (`handoff prepare`, its `ask` presented as 2a's skill text presents one; the answer by `handoff answer`); on the first option `handoff act`; where its `next` names `handoff pr`, the run writes the title and the body by `handoff.md`'s rules (PH §2.7, §2.7.1's template rule) into a file under `TMPDIR`, makes the call, and removes the file; each call's `print` verbatim, where the command says.
- Produces: the loader paragraph of 2a, widened: **Three entry points of `phase-handoff` run in a script**; `entry-files.md`'s sentence on `handoff-to-main`'s file says it is what that skill's fallback reads; `check-citations` accepting it.
- Produces: `architecture-promotion.md` §11.2 making the request `Skill(skill: "workflows-core:reference", args: "phase-handoff handoff-to-main")` in place of its prose citation (the design's L1).

- [ ] **Step 1: Write the failing checks**: `k_handoff_section` (every flag of the `handoff` parsers named in the skill, and none they lack); `k_handoff_md_generated`; a red and a green `reference-parts.py` fixture for the widened paragraph.
- [ ] **Step 2: Settle the citations** for the 23 producers as 2a's Task 10 step 3 did for the consumers, and write the routed set into the loader paragraph.
- [ ] **Step 3–5:** fail; implement; run `--group skill` and the five `reference-parts.py` steps. Expected: PASS.
- [ ] **Step 6: Commit** — `feat(git-g1-p3b2b): the loader sends handoff-to-main to the specs-git skill`.

---

### Task 9: The claim sweep, the docs pages, the rules files and the live tests

Batch 2a's Task 11, for this batch's subjects: (a) every statement that a handoff moves the checkout under an open run, or that only the gates ask (the design's §4.4, now true of the handoff too); (b) every statement that a run the user reported finished, going on, can switch under the later run; (c) PH §4.1's three-states paragraph and every copy of "never offered … none" `[M5]`; (d) every statement that §2.3 leaves an ignored declared path unstaged `[M7]`; (e) every statement that `handoff-to-main` reads its own file, or that a producer reads `phase-handoff` to hand off; (f) the stops that a stop between consent and execution leaves unreported `[M4]`. Strings counted before and after, wrap-insensitively, across refinement 4's scope: `own handoff`; `switch under`; `never offered`; `not offered`; `unstaged`; `reads its own file`; `handoff-to-main.md`; `carried answer`; plus the exclusivity probe over each paragraph hit. Rules: `workflows-core-handoff.md`'s authority paragraph, the producers' count re-derived with its command. `rationale.md`: a dated paragraph in `stay-landing`. Live tests, in a new section headed with Task 11's release: (1) a producer's consent with `/prompt` open on the branch — asked before the array; (2) a re-run after a push with no pull request — the pull request opened; (3) `/brd-package` stopped in Phase 8 after consenting — the `[M4]` line; (4) `/frames` over an unchanged set — the *Not offered* line `[M5]`; (5) a declared path an ignore rule hides — staged, the rule named `[M7]`; (6) `/brd-reconcile`'s two handoffs — two labelled lines, the second on the first's branch. Gates `EXIT=0`; commit `docs(git-g1-p3b2b): the claim sweep, the rules and the live tests`.

---

### Task 10: RO-SIZE's other half, and every mutant

- [ ] **Step 1:** The bytes a producer reads to hand off: `/create-prd` before (the loader, `entry-files.md`, `handoff-to-main.md`: 112,137 at `77c8145fc`) and after (the loader, the skill, `handoff.md`, and the JSON of the three calls on a selftest-shaped world); and `/specify`'s whole run of gates and handoff before and after, joining 2a's table.
- [ ] **Step 2:** The full selftest's PASS line, no `partial:`; then `python3 scripts/selftests/mutants.py`: every mutant killed.

---

### Task 11: Release

As 2a's Task 13: merge `origin/main`; derive `workflows-core` (a minor) and a `product-workflows` patch (`brd-package.md`) from `main`; dated CHANGELOG sections opening with what changes for the user; every coupling file read, a bullet where its test is met (`/brd-package`'s calls need this `workflows-core` or later); the live tests' heading filled in; the merge waits for the DOC-D-G1 session's word on `/release-notes`' handoff `[M6]`. Commit `release(workflows-core): the scripted handoff`.

---

### Task 12: The verification record — written last

As 2a's Task 14, after the final review's fix wave: every number re-derived on the final tree with its command; Task 10's tables beside 2a's; the sweep's counts; `to-fix.md`'s closures with their commits; the open requests; what the batch does not show (no live run; the by-hand path; P2's identity question, still after r4). The rulings and the ledger committed beside it before the workspace goes.

---

## Self-review notes

- **Spec coverage.** Parent design §5.2's handoff items: the consent class named by the caller (Task 2); the probe and the line above the array, always (Task 2); a caller slot for lines above the flag line — kept as today, the caller printing its own lines before it presents the `ask` (no option needed); a caller-side skip with a reason (`--not-offered`, `[M5]`); a call on options 2 and 3 (Task 6's `answer`); several offers per run, labelled (Tasks 2, 6); prepare then execute later (`--later`, Task 6); the outcome as fields and the line (Tasks 4, 5); `inputs_read` and the prefix-less and keyless producers (`--inputs-from`; `--keyless`; a producer passing no `prefix` hands off through `dev-workflows:code-handoff`, outside this entry point); §2.7.1 and §4 step 4's forms for docs-repository commits stay usable — the module adds nothing they read, and PH's text for them is unchanged. The design's §4.4 for the handoff's switch (Task 3), and the question before the consent (Task 2, R2). Gaps (i) and (ii) (Tasks 2, 6).
- **Design §9's batch-2 checks, this half:** the handoff's switch for each answer, with the other run started before and after (`hact_switch_*`); the prepare's question before the array (`hprep_other_open`).
- **Proportion.** Twelve tasks; roughly 1,200 to 1,800 lines of module code and 3,000 to 4,500 of tests; a little smaller than 2a, most of it in Tasks 3 to 5.
