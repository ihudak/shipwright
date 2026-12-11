# GIT-G1 Part 3, batch 2b — the scripted handoff — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**This file is the second of batch 2's two plans.** It starts once batch 2a (`2026-12-11-git-g1-part3-batch2-scripted-handoff-and-gates.md`, beside it) has merged, and builds on its interfaces: `specs_git_handoff.py`, `_handoff_host()`, `others_open`, `ignored`, the `ask` object and its cumulative `--ended` answer, `PH_T` and `ph_pins()`, the `skillfile` declaration kind, and the skill's `## Gates`.

**Goal:** Every producer's `handoff-to-main` — its consent choice, its branch, commit, push and pull request, and its outcome line — runs in `specs-git.py` through the `specs-git` skill, and no handoff moves the checkout under another run of the session without the user's answer; closing MIDRUN-HANDOFF's reverse order, D15's fifth bullet and PASTE-QUOTING's handoff forms, and settling the parent design's rule gaps (i) and (ii).

**Architecture:** The handoff becomes four calls of the module, in the design's prepare-ask-act shape: `handoff prepare` reads everything the consent step shows and returns the array to present; `handoff answer` records the answer; `handoff act` gates, resolves the branch, asks before a move where another run is open, stages, commits and pushes, and returns the outcome; `handoff pr` probes for and opens the pull request from a body the run wrote. The record keeps the carried consent answer and the branches the run's handoffs made, which row B (batch 2a) then reads in place of a flag. The loader routes `phase-handoff handoff-to-main` to the skill; PH keeps its step-by-step text for a run where the script cannot start.

**Tech Stack:** Python 3 standard library; git ≥ 2.38; `gh` where present.

**Spec:** `docs/superpowers/specs/2026-11-13-git-g1-part3-design.md` (§4.4, §5.2, §9's *Batch 2*), its parent's §5.2 and §6, and `docs/superpowers/specs/2026-12-11-git-g1-part3-batch2-design-questions.md` (*the questions*), the controller's rulings of 2026-12-11 among them. The `to-fix.md` entries this plan closes: MIDRUN-HANDOFF (its reverse order, as batch 2a left it), D15 (its fifth bullet), PASTE-QUOTING (its handoff forms, as batch 2a left it). HANDOFF-NOPR and UNTRACKED-REMEDY were closed in prose by bug batch B78; the script implements PH as B78 left it. Abbreviations as batch 2a's plan.

**The maintainer's answers this plan rests on** (all A, 2026-12-11): `[M4]` an answered offer a stop overtakes; `[M5]` *Not offered*; `[M6]` the runtime switch of `/release-notes`' handoff; `[M7]` an ignored declared path.

**Base:** branch `feat/git-g1-p3-batch2b`, cut from `origin/main` after batch 2a has merged, in a worktree of its own; line numbers are re-derived in Task 1.

## Global Constraints

Batch 2a's, every one — stdlib only; one JSON object per call and exit 2 only before the first write; the script asks nothing; every printed line a template pinned in its reference; bounded calls with `GIT_NO_LAZY_FETCH=1` on reads; exit 2 with no session id, and a usage error with no `--started` where the session holds a record of `--command`; `--misrooted-stdin` and the environment comparison on every new subcommand; the selftest's private home and session; the seam prefixes; the budgets; the off-limits files and the form of a request; generated files never edited; prose never hard-wrapped; identity quarantine and vendor neutrality; scratch under the scratchpad; the gate chain — with these in place of its branch name and subject prefix: `git branch --show-current` prints `feat/git-g1-p3-batch2b`; subjects `feat(git-g1-p3b2b): …`. In addition:

- **`handoff-to-main` stays behind the caller's consent** (PH §1 rule 7): `handoff act` runs only on an answer `1` that `handoff answer` recorded for the handoff's label, or that the record carries from an earlier phase.
- **PH §1 rule 4, widened, binds the module**: no `push --force`, `branch -D`, `merge`, `rebase`, `reset`, `stash`, `checkout --`, `switch --discard-changes` or `switch -f`; a deliverable push rejected as non-fast-forward is reported, never replayed. A selftest check (`hact_never_destructive`) runs the group's worlds under a git wrapper that fails on any of those and asserts none was called.
- **The deliverable commit carries `Co-Authored-By`** (PH §1 rule 6) — the trailer the run hands in the message file, as `handoff-commit` takes it today.
- **The body, the title and the template fill are the run's** (PH §2.7, §2.7.1): the script never writes a pull-request body.
- **PASTE-QUOTING.** Every remedy line the handoff prints that names a path — `<SPECS_PATH>`, a declared path, an untracked copy in B78's `rm` — single-quotes it, each `'` written `'\''`; paths reach git as data, never through a shell.
- **B78's rules, as merged**: §2.2's *An untracked copy that holds the default branch's bytes* (named only for copies still untracked when the line prints, never a path §2.3 staged), §2.6's *An earlier session's push* and *A reused branch with no pull request* with their `--state all --json number,state,url,headRefOid` probe, the closed form's remedy, the *could not be checked* clause with no §4.2 text, and §4.1's *Untracked default copy* clause. Each is implemented as B78's merged PH words it and tested in the task that owns it.
- **DOC-D-G1's conditions.** `/release-notes`' handoff switches to the script at runtime once 2b passes its review `[M6]`. DOC-D-G1's batch 3 edits PH §4.0's class table at the advisory row (about line 441) and the register's `release-notes.md` row (about line 478), regenerates `reference-parts/phase-handoff/handoff-to-main.md`, and edits `/release-notes`' decline line (`release-notes.md`, about lines 786 and 791). **The scripted handoff keeps the advisory row's sentence and that decline line word for word as batch 3 ships them**: where a template pins text of either, it is pinned against batch 3's merged text, and a `lines` check fails where the two differ. Whichever batch lands second merges `main` and keeps the other side's text.

## Review Focus

1. **A run that died between the push and the pull request, run again** — with a run folder whose effect was `started`, and without one. The re-run reuses the branch, finds nothing to stage, and probes every pull request of the branch: an open one is named; a closed or merged one whose head is origin's tip is left and named with its remedy; none for that head, and one is opened; a probe that cannot answer appends the *could not be checked* clause. Test: Task 5's `hpr_nopr_reused`, `hpr_nopr_closed_same_head`, `hpr_nopr_probe_fails`, `hpr_earlier_session_push`.
2. **A producer offering more than one handoff in one run** (`/brd-reconcile`'s two; the *Next Epic* loops of `/design` and `/specify`), and a consent choice asked again after an interruption. Each offer carries its label, the second reuses the first's branch, and a choice asked again supersedes the earlier answer's line. Test: Task 2's `hprep_two_labels`, Task 6's `hdec_asked_again`.
3. **A `.git/config` the run cannot write** (a container's read-only mount of it), a `branch.autoSetupMerge=always` setting, and an `origin` that is unreachable, holds no `<default>`, or is not on `github.com`. The cut never writes an upstream; the probe's line is the one PH §4.3 gives each state. Test: Task 3's `hact_config_read_only`, `hact_autosetupmerge`, Task 2's `hprep_remote_<state>`.
4. **A declared path a customer or a designer named** — a space, `$(`, a backtick, a quote, a leading `-`, a line feed, bytes that are not UTF-8 — through `--path=` and a `deliverable_paths_file`. Staged, committed and named as itself, never a shell word, single-quoted in every remedy. Test: Task 4's `hact_hostile_paths` and `hact_paste_quoting_<form>`.
5. **A run the user reported finished that goes on after all**, and reaches its own handoff while the later run is open. Its handoff's switch asks, and on *Still in progress* moves nothing. Test: Task 3's `hact_switch_other_open_after`.

---

## Rulings this plan takes

- **R1 — the run-folder fact stays the run's.** PH §2.2's *The branch an earlier session cut, on a resumed run* reads and sets a `run-folder.py` fact; `handoff act` takes the fact's value as `--recorded-branch <b>`, and whether the caller found its effect `started` as `--effect-started`, and returns `branch`; the skill's text has the run set the fact from it. The script calls no `run-folder.py`. *Cost if wrong:* two inputs and one output, kept by the run as it keeps them today.
- **R2 — the prepare call resolves the branch it would move to**, so the open-run question comes before the consent choice (the design's §4.4, *Where the question stands*); `--later` (for `/brd-package`, whose execution comes two phases later) skips that question at prepare, and `act` always asks. *Cost if wrong:* a resolution read twice.
- **R3 — `--own-branch` is retired** once row B reads the record's `handoff_branches` (Task 7). The skill stops naming it in the same commit; the flag becomes a usage error. *Cost if wrong:* none at runtime; a run whose text still passed it would see a usage error and correct the call, as the skill's exit-2 rule says.

## File map

- Modify the module (`handoff_prepare`, `handoff_answer`, `handoff_act`, `handoff_pr`, `resolve_branch`), the script (the `handoff` parser with `prepare`, `answer`, `act`, `pr`; `end`'s carried-answer line), the lines (`hand.*`), the state (`handoff_consent`, `handoff_branches`).
- Modify the skill (`## Handoff`; `## Gates` loses `--own-branch`); the generated `plugins/workflows-core/skills/specs-git/handoff.md`, declared as a `skillfile` in PH (§4.0's three rules and its register of declared artifacts, §2.7, §2.7.1, §2.9); the loader and `entry-files.md`; PH (§2, §4.1, §4.3; its `reference-entry-files` and `reference-skill-files` blocks); `plugins/workflows-core/reference-parts/` (regenerated); `scripts/reference-parts.py` and fixtures.
- Modify `workflows-core:architecture-promotion` §11.2; `plugins/workflows-core/commands/frames.md` (its *Not offered* line through `handoff prepare`); `plugins/product-workflows/commands/brd-package.md` (Phases 7 and 9 only).
- Modify the selftest (groups `hprep`, `hact`, `hpr`; checks in `end`, `rom`, `skill`, `lines`), the mutants, `to-fix.md`, `to-test-on-real-project.md`, the rules files, `rationale.md`, the docs pages, the manifests and CHANGELOGs; create the record.

---

### Task 1: Merge `main`, re-baseline, and check B78's and DOC-D-G1's lines

- [ ] **Step 1:** `git merge origin/main` (never a rebase), taking batch 2a and whatever else has merged (TAIL-G1's batch 2 and DOC-D-G1's batch 3 among the likely).
- [ ] **Step 2: Check the lines this plan implements exist**, each by a `grep -F` of its words, quoted in the task report with its PH line, and fail the task where one is missing: B78's §2.2 paragraph *An untracked copy that holds the default branch's bytes*; §2.6's *An earlier session's push* and *A reused branch with no pull request*, with the `--state all --json number,state,url,headRefOid` probe; the closed form's remedy ("no re-run opens another for this commit: reopen it, or open one from <branch> into <default>"); the *could not be checked* clause; §4.1's *Untracked default copy* clause and *Switch refused* row; and, from DOC-D-G1's batch 3 where it has merged, §4.0's advisory row and the register's `release-notes.md` row.
- [ ] **Step 3: Re-derive and record**: the full selftest's PASS line; `mutants.py --check`; `wc -c` of PH and of `reference-parts/phase-handoff/handoff-to-main.md` on this merged base; the 22 + 1 producers (`grep -lE 'phase-handoff handoff-to-main' plugins/*/commands/*.md`, and `architecture-promotion.md` §11.2); and the **"before" bytes** for Task 10: what `/create-prd` and `/specify` read to hand off by the loader's rules on this base (the loader, `entry-files.md`, `handoff-to-main.md`, and the SRG and `read-only-repos` lookups PH §2 has a handoff make where no read of either is in the run).
- [ ] **Step 4:** Read with the Read tool, so the rules load: `CLAUDE.md`, PH (one range), the script (one range), the selftest (one range), `.claude/rules/plugin-updates-coupling.md`.
- [ ] **Step 5:** Gates. Expected `EXIT=0`.

---

### Task 2: `handoff prepare` — the consent step, its lines, and *Not offered* `[M5]`

**Files:** the module, the script's parser, PH §4.1 (*Not offered* row) and §4.3 (the prepare call's place), the lines (`hand.flags`, `hand.no-remote.*`, `hand.not-offered`, the four arrays), the state (`handoff_consent`), `plugins/workflows-core/commands/frames.md` (its Phase 3 skip), the selftest (group `hprep`), the mutants.

**Interfaces:**
- Consumes: 2a's `others_open`, `ask` shape and `_handoff_host()`; `env_line` and `end`'s environment comparison; `owner_repo_of`; `sb.git_bounded`.
- Produces: the CLI `specs-git.py --specs <root> handoff prepare --command /<name> --started <stamp> --class gated-stopping|gated-fallback|advisory|unread --prefix <pfx> (--folder=<f> | --keyless harvest|promote) [--label '<the handoff>'] [--later] [--not-offered '<reason>'] [--misrooted-stdin] [--ended <stamp>]...`.
- Produces: `handoff_prepare(host, root, command, started, cls, prefix, folder=None, keyless=None, label=None, later=False, not_offered=None, misrooted_notice=None, ended=()) -> dict`: where `not_offered`, `{"print": [<hand.not-offered>], "ask": None, "offered": false}`; else the flag line where the run carries `blocked` or `misrooted`, from the record or from `--misrooted-stdin` or the environment comparison, and no probe; else PH §2.1's probe — `test -n` on origin's URL, the bounded fetch again where the start said `offline: true`, the `ls-remote` that tells *fetch failed while origin answers* from *origin holds no `<default>`* from `unreachable`, and `owner-repo` for the forge notice — and the one no-remote line PH §4.3 builds from what it found; the branch §2.2 would hand off on (Task 3's `resolve_branch`, read-only); where that branch is not HEAD and not `later`, `others_open` first (kind `moving`, `<the move>` `the handoff's switch to <branch>`), returned before the consent array; then `{"ask": {"kind": "consent", "print": [<the line, where one applies>], "choices": [<the class's array>], "on": {"1": {"act": true}, "2": {"declined": true}, "3": {"declined": true}}}, "remote": "origin"|"none"|"unreachable", "noted": null|"fetch-failed"|"no-default", "label": label}`. `on["1"]` names no call: `handoff act` needs the message file and the paths the run writes after the answer, so the skill builds that call from the handoff's parameters (Task 8).
- Produces: the record field `handoff_consent`, `{<label or "">: {"class", "remote", "noted", "answer": null, "acted": false, "at"}}`, written by prepare; `answer` written by `handoff answer` (Task 6), `acted` by `handoff act` (Task 3).

- [ ] **Step 1: Word in PH first** — §4.1's new row `Phase handoff: not offered — <reason>` `[M5]`, printed only where a producer's text names a reason at its consent step; the sentence it replaces ("never offered … none for the third") rewritten by its class: a run that never reaches its consent step prints none; a producer that skips its offer for a reason its text names prints the row. §4.3: the prepare call is where the four steps above the array run. Keep §4.3's advisory array and §4.0's advisory row word for word as DOC-D-G1's batch 3 ships them (Global Constraints).
- [ ] **Step 2: Write the failing checks** in a new group `hprep`: `hprep_class_<each of four>` (the array is PH §4.3's for the class), `hprep_flags_blocked`, `hprep_flags_misrooted`, `hprep_misrooted_carried` (`--misrooted-stdin`, the record clean: the flag line, no fetch), `hprep_env_changed`, `hprep_remote_none`, `hprep_remote_unreachable`, `hprep_remote_fetch_failed`, `hprep_remote_no_default`, `hprep_remote_no_slug`, `hprep_remote_not_github` (each the line PH §4.3 gives, and the order and joining of several), `hprep_no_url_printed` (a URL carrying a credential: no line or field holds it), `hprep_other_open` (another run open, the branch not HEAD: kind `moving` before the consent array, the moving array), `hprep_later_not_asked`, `hprep_head_branch_not_asked`, `hprep_two_labels`, `hprep_not_offered` `[M5]`, `hprep_records_consent`, `hprep_no_session_exit2`, `hprep_no_started_usage`; in `lines`, `l_docdg1_advisory` (the advisory array's parenthetical and §4.0's advisory row read the same in PH as the template pins).
- [ ] **Step 3–5:** run to fail (`--group hprep`); implement; run `--group hprep --group lines`. Expected: PASS.
- [ ] **Step 6: `/frames`** (M-19): its Phase 3 skip, where every index matches `<default-ref>`, calls the skill's `handoff` entry point with `--not-offered 'every index this run wrote is already on <default> as written'` and prints its `print`, in place of the line it writes today; the line it prints is the same words. Read its Phase 3 end to end after the edit.
- [ ] **Step 7: Mutants** `hprep_hprep_other_open`, `hprep_hprep_no_url_printed`, `hprep_hprep_misrooted_carried`; killed; stale rewritten.
- [ ] **Step 8: Commit** — `feat(git-g1-p3b2b): the handoff's consent step runs in specs-git.py`.

---

### Task 3: `handoff act`, part 1 — the gate, the branch, and the move that asks

**Files:** the module (`resolve_branch`, `handoff_act`'s first half), the script's parser, PH §2.2 (only where a line is unworded; every path in its commands single-quoted), the lines, the state (`handoff_branches`), the selftest (group `hact`), the mutants, `to-fix.md` (MIDRUN-HANDOFF).

**Interfaces:**
- Consumes: Task 2's record; `branch_merged`, `branch_key`, `safe_branch`, `handoff_diff`, 2a's `others_open` and `ignored`, `sb.lift`/`sb.put_back`.
- Produces: `resolve_branch(host, root, prefix, folder=None, keyless=None, keys=(), recorded=None, remote="origin") -> {"name", "how": "create"|"reuse"|"suffix", "ref", "substituted": bool}` — PH §2.2's intended name from the resolved folder's own name (never a title), the keyless `kb/harvest-<date>` and `kb/promote-<date>`, rules 1 to 4 (both refs; the `ls-remote --exit-code` confirmation of a remote-only ref, none where `remote` is `unreachable`; rule 3's ownership and `branch_merged` against the ref that exists; rule 4's lowest free suffix), and `recorded` tested first (R1).
- Produces: the CLI `specs-git.py --specs <root> handoff act --command /<name> --started <stamp> --prefix <pfx> (--folder=<f> | --keyless …) [--label …] [--recorded-branch <b>] [--effect-started] [--path=<p>]... [--paths-from <file>]... [--inputs-from <file>] --message-file <file> [--misrooted-stdin] [--ended <stamp>]...`.
- Produces: `handoff_act(…)`'s first half: **on entry, before its first move or refusal, the label's `handoff_consent` entry is marked `acted: true`** (I17), so every outcome it then reaches is the handoff's own line; §2.1's gate (the environment comparison; path, repo, writable `.git`; `blocked`; `misrooted` from any source) → §4.1's *Gate failed* row; the safe-class test on HEAD; `resolve_branch`; where the switch or the cut would leave HEAD, `others_open` (kind `moving`) and nothing moved on an `ask`; the cut at HEAD where HEAD is `<default>` or a G2 branch, else at `<default-ref>` unless `handoff_diff --fork` over the declared paths and `--inputs-from` says the branch changed one (then at HEAD, with the *Stacked* clause), and at HEAD with that clause where git refuses the cut at `<default-ref>` — with B78's *Untracked default copy* clause for each copy that holds `<default-ref>`'s bytes and is still untracked when the line prints; `--no-track` on every cut; the reuse switch, `switch --no-track -c <name> origin/<name>` where only the remote ref exists; git's refusal → §4.1's *Switch refused* row in B78's wording, its clause naming each copy that holds the branch's bytes, nothing moved; in session-branch mode `lift` and `put-back` around the move. Then the record's `handoff_branches` gains `{"label", "branch", "how", "prefix", "at"}`.

- [ ] **Step 1: Write the failing checks** in a new group `hact`: `hact_gate_misrooted`, `hact_gate_misrooted_carried`, `hact_gate_blocked`, `hact_gate_env_changed`, `hact_unsafe_head`, `hact_rule2_new`, `hact_rule3_reuse_local`, `hact_rule3_reuse_remote_only`, `hact_rule3_merged_by_squash` (not reused: rule 4), `hact_rule1_remote_deleted`, `hact_rule1_unreachable` (no `ls-remote` made), `hact_rule4_suffix`, `hact_recorded_branch` (R1), `hact_keyless_kb`, `hact_cut_default_ref`, `hact_cut_stacked`, `hact_cut_refused`, `hact_cut_refused_default_copy` (B78: the clause names the copy, its `rm` single-quoted; a declared deliverable §2.3 then stages is not named), `hact_switch_refused`, `hact_switch_refused_default_copy` (B78), `hact_config_read_only`, `hact_autosetupmerge`, `hact_session_branch`, `hact_switch_other_open_before` and `hact_switch_other_open_after` (kind `moving`, `on["2"]` the wait line naming `the handoff's switch to <branch>`; nothing moved), `hact_switch_ended`, `hact_reuse_head_not_asked`, `hact_records_branch`, `hact_marks_acted_on_entry`, `hact_never_destructive`, `hact_no_session_exit2`, `hact_no_started_usage`.
- [ ] **Step 2–4:** fail; implement; run `--group hact --group handoff --group mode`. Expected: PASS.
- [ ] **Step 5: Mutants** `hact_hact_switch_other_open_after`, `hact_hact_rule3_merged_by_squash`, `hact_hact_config_read_only` (drop `--no-track`), `hact_hact_cut_refused_default_copy` (take the copies before §2.3's stage); killed; stale rewritten.
- [ ] **Step 6: `to-fix.md`** — MIDRUN-HANDOFF deleted, in this commit: its reverse order, the last of it, closes here.
- [ ] **Step 7: Commit** — `feat(git-g1-p3b2b): the handoff's branch and its move run in specs-git.py, and the move asks first`.

---

### Task 4: `handoff act`, part 2 — stage, commit, push, and the outcome line; D15's fifth bullet `[M7]`

**Files:** the module (`handoff_act`'s second half), PH §2.3 (D15's fifth bullet; every path in its commands single-quoted) and §4.1, the lines, the selftest (group `hact`), the mutants, `to-fix.md` (D15; PASTE-QUOTING).

**Interfaces:**
- Consumes: `handoff_stage`, `handoff_commit` (today's), `push`'s redaction, `ignored`.
- Produces: `handoff_act`'s second half: §2.3's staging over the declared paths, an ignored declared path staged with `git add -f` and named with its rule on the outcome line `[M7]`; the account of every declared path; nothing to stage → §2.3's two tests, which place the deliverable, and B78's two cases (*An earlier session's push* where `--effect-started` and the rest of its conditions hold; *A reused branch with no pull request* otherwise), each naming `handoff pr`'s matching mode in `next`, or §4.1's *Nothing to commit* row; the switch back to the branch HEAD stood on where the run created the branch and has nothing to commit (§2.3); §2.4's commit by pathspec with the run's message file and its index restore; §2.5's push, `push -u origin <branch>`, bounded, its output read only through `redact_text`, a non-fast-forward rejection reported on its row and never replayed; `remote: none` and `unreachable` → their rows, with the exact push to run later, single-quoted. Returns `{"row", "branch", "committed": bool, "pushed": bool, "nothing_at": null|"default"|"branch-unmerged"|"changed-after-cut"|"behind", "unaccounted": [...], "print": [<the §4.1 line, for every row but the pushed one>], "next": null | {"run": "<handoff pr … --mode new|reused|earlier>"}}` — `nothing_at` where nothing was committed (the parent design's §5.2, *the nothing-to-commit location*), `next` set where the push succeeded or where a B78 case needs the probe.

- [ ] **Step 1: Word in PH first** — §2.3's stage of an ignored declared path and the clause naming its rule `[M7]`; the sentence in §2.3 and in D15's text that says the stage leaves such a path unstaged, rewritten by its class; §2.3's and §4.1's command forms with a path single-quoted (count the double-quoted `<path>` forms in §2 and §4.1 before and after, and record both).
- [ ] **Step 2: Write the failing checks** in `hact`: `hact_stage_commit_push`, `hact_unaccounted`, `hact_nothing_switch_back`, `hact_nothing_at_<each of four>`, `hact_nothing_reused_on_origin` (`next` names `--mode reused`), `hact_nothing_earlier_session` (`--effect-started`: `next` names `--mode earlier`), `hact_push_rejected` (reported, no replay), `hact_push_failed`, `hact_remote_none_row`, `hact_unreachable_row` (the exact push, single-quoted), `hact_reused_unfetched_clause`, `hact_ignored_declared` `[M7]`, `hact_hostile_paths`, `hact_paths_from`, `hact_coauthored`, and `hact_paste_quoting_<form>` for each outcome form that names a path, with a path holding `$(`, a backtick, `"` and `'` (`bash -n` of each command parses, the path one word).
- [ ] **Step 3–5:** fail; implement; run `--group hact --group handoff`. Expected: PASS.
- [ ] **Step 6: Mutants** `hact_hact_ignored_declared`, `hact_hact_push_rejected`, `hact_hact_paste_quoting_unreachable`; killed.
- [ ] **Step 7: `to-fix.md`**, in this commit: D15's fifth bullet removed, and D15 with it where nothing else of it stands `[M7]`.
- [ ] **Step 8: Commit** — `feat(git-g1-p3b2b): the handoff stages, commits and pushes in specs-git.py`.

---

### Task 5: `handoff pr` — the pull request, a call of its own, with B78's probe

**Files:** the module (`handoff_pr`), the script's parser, PH §2.6 and §4.2 (only where unworded), the lines, the selftest (group `hpr`), the mutants, `to-fix.md` (PASTE-QUOTING).

**Interfaces:**
- Consumes: `owner_repo_of`; the record's `handoff_branches` and `handoff_consent`.
- Produces: the CLI `specs-git.py --specs <root> handoff pr --command /<name> --started <stamp> --branch <b> --mode new|reused|earlier [--title '<title>'] [--body-file <file>] [--label …]` and `handoff_pr(…) -> {"row", "pr": int|None, "url": str|None, "print": [<the §4.1 line>]}`. `owner-repo`'s slug test first. **The probe is B78's, unchanged** (I18): `gh pr list -R … --head <branch> --state all --json number,state,url,headRefOid`, bounded. Mode `new`: an open one is reported (*already existed*), none opened; else `gh auth status`, then `gh pr create -R … --base <default> --head <branch> --title … --body-file …`, bounded; a failure → §4.1's *PR not opened* row, in its no-`<default>` form where the probe noted that, with §4.2's text. Modes `reused` and `earlier`: as B78's §2.6 words each — one open: the *Nothing to commit* line unchanged (`reused`) or *already existed* (`earlier`); none open and one whose `headRefOid` is origin's tip, closed or merged: left as it is, the line with B78's appended `; its pull request #<n> is <merged | closed — no re-run opens another for this commit: reopen it, or open one from <branch> into <default>>`; none for that head: one opened as in `new`, a pull request listed with another head named as B78 names it; the probe cannot answer: in `reused`, the *Nothing to commit* line with the *could not be checked* clause and **no §4.2 text**; in `earlier`, §4.2's instruction and *PR not opened* with its `<reason>`. The line's `<downstream-clause>` comes from the record's `handoff_consent` class.

- [ ] **Step 1: Write the failing checks** in a new group `hpr` (a fake `gh` on `PATH` that logs its argv and prints what each case gives it): `hpr_opened`, `hpr_open_exists`, `hpr_nopr_reused` (Review Focus 1: none for that head, one opened), `hpr_nopr_closed_same_head` (left, named, with the remedy), `hpr_nopr_merged_same_head`, `hpr_nopr_other_head_named`, `hpr_nopr_probe_fails` (`reused`: the clause, no §4.2 text), `hpr_earlier_session_push` (`earlier`: each of its four outcomes), `hpr_earlier_probe_fails` (§4.2 and *PR not opened*), `hpr_no_slug` (no `gh` call), `hpr_gh_missing`, `hpr_gh_fails`, `hpr_no_default`, `hpr_not_github`, `hpr_body_file_verbatim`, `hpr_downstream_clause_<class>`, `hpr_paste_quoting` (§4.2's text, a path single-quoted).
- [ ] **Step 2–4:** fail; implement; run `--group hpr`. Expected: PASS.
- [ ] **Step 5: Mutants** `hpr_hpr_nopr_closed_same_head` (compare `headRefOid` with the local branch's tip), `hpr_hpr_no_slug`, `hpr_hpr_nopr_probe_fails` (print §4.2 in `reused`); killed.
- [ ] **Step 6: `to-fix.md`** — PASTE-QUOTING deleted, in this commit: the handoff's forms, the last of it, close here.
- [ ] **Step 7: Commit** — `feat(git-g1-p3b2b): the pull request is a call of its own, with B78's probe`.

---

### Task 6: Declined, asked again, and an answer a stop overtakes `[M4]`; `/brd-package`'s preparation

**Files:** the module (`handoff_answer`), the script (`end`'s carried-answer line), PH §4.1 (the new row `[M4]`; *A consent choice asked again*) and §4.3 (*What each option means*), the lines, the state, `plugins/product-workflows/commands/brd-package.md` (Phase 7 step 1, Phase 9's first two paragraphs; not its *Ending early*), the selftest (groups `hprep`, `end`), the mutants.

**Interfaces:**
- Consumes: Task 2's `handoff_consent` record and today's `declined` subcommand.
- Produces: `specs-git.py handoff answer --command /<name> --started <stamp> [--label …] --option 1|2|3 [--path=<p>]... [--paths-from <file>]...` — records the answer; on 2 or 3 it prints §4.1's *Declined by the user* line with the class's clause — the advisory one as DOC-D-G1's batch 3 ships it — and runs today's `declined` on the declared paths; an answer recorded again for the same label replaces the earlier one, whose line is void (§4.1, *A consent choice asked again*).
- Produces: `end` — where the record holds an answer `1` for a label not `acted`, the line `hand.not-acted` before its `Specs repo:` line `[M4]`: `Phase handoff: NOT handed off — the run stopped before its handoff ran; <artifacts> stay written and uncommitted.` An answer `act` marked `acted` prints nothing here, whatever row `act` reached.
- Produces: `/brd-package` Phase 7 calls `handoff prepare --later` and `handoff answer`; Phase 9 calls `handoff act` on the carried answer, and its open-run question comes there (R2).

- [ ] **Step 1: Word in PH** §4.1's `[M4]` row and its place in the row order.
- [ ] **Step 2: Write the failing checks**: `hdec_option2`, `hdec_option3` (each the declined line, the class's clause, the paths in the record's declined list), `hdec_asked_again`, `end_not_acted_line` `[M4]` (a recorded `1`, a stop before `act`: the line precedes `Specs repo:`), `end_acted_no_line`, `end_acted_no_remote_no_line` (`act` reached *No remote*: no `[M4]` line), `end_acted_push_failed_no_line`, `end_declined_no_line`.
- [ ] **Step 3–5:** fail; implement; run `--group hprep --group end`. Expected: PASS.
- [ ] **Step 6: `/brd-package`.** Edit Phase 7 step 1 and Phase 9's opening paragraphs to the three calls; leave *Ending early* and Phase 11 alone (TAIL-G1's; the questions' P19). Read both phases end to end after the edit, and its *Ending early*'s sentence on Phase 7's *Cancel*, which stays true.
- [ ] **Step 7: Mutants** `end_end_not_acted_line`, `end_end_acted_no_remote_no_line` (`acted` set in `handoff_pr` instead of on `act`'s entry); killed.
- [ ] **Step 8: Commit** — `feat(git-g1-p3b2b): a carried consent answer, its decline, and the line a stop leaves`.

---

### Task 7: Row B reads the run's own handoffs

**Files:** the module (`require_on_main`'s ownership), the skill (`## Gates`), PH §3.3 row B (only where its wording names how ownership is known), the selftest (group `rom`), the mutants.

- [ ] **Step 1: Write the failing checks** in `rom`: `rom_b_own_handoff` (the record's `handoff_branches` names HEAD's branch: `pass_amending` with no flag), `rom_b_other_label` (a handoff of this run under another label still owns it), `rom_own_branch_retired` (`--own-branch` is a usage error, R3).
- [ ] **Step 2–4:** fail; implement; remove the flag and every sentence of the skill naming it; run `--group rom --group skill`. Expected: PASS.
- [ ] **Step 5: Mutant** `rom_rom_b_own_handoff`; killed; every 2a mutant naming the flag's code rewritten.
- [ ] **Step 6: Commit** — `feat(git-g1-p3b2b): row B knows the run's own branch from its record`.

---

### Task 8: The skill, the loader's routing, and `/promote-decisions`

**Files:** the skill (`## Handoff`), the generated `handoff.md`, PH's `reference-skill-files` and `reference-entry-files` blocks, `reference-parts/` (regenerated), the loader and `entry-files.md`, `scripts/reference-parts.py` and fixtures, `.claude/rules/gates-reference-parts.md`, `workflows-core:architecture-promotion` §11.2, the selftest (group `skill`).

**Interfaces:**
- Produces: `Skill(skill: "workflows-core:specs-git", args: "handoff")` — the consent step (`handoff prepare`, its `ask` presented as 2a's skill text presents one; the answer by `handoff answer`); on the first option `handoff act` with `--recorded-branch` and `--effect-started` where the caller keeps a run folder (R1), then the run sets its fact from `branch`; where `next` names `handoff pr`, the run writes the title and the body by `handoff.md`'s rules (PH §2.7, §2.7.1's template rule) into a file under `TMPDIR` for mode `new`, or where a mode's probe will open one, makes the call, and removes the file; each call's `print` verbatim, where the command says.
- Produces: `handoff.md`, a `skillfile` of PH (2a's declaration kind): §4.0's three rules the entry file holds in part and §4.0's register of declared artifacts — the lookup the parent design's §5.4 names (audit-C N10) — with §2.7, §2.7.1 and §2.9. Its size measured, under 90 KB.
- Produces: the loader paragraph of 2a, widened: **Three entry points of `phase-handoff` run in a script**; `entry-files.md`'s sentence on `handoff-to-main`'s file says it is what that skill's fallback reads; `check-citations` accepting it.
- Produces: `architecture-promotion.md` §11.2 making the request `Skill(skill: "workflows-core:reference", args: "phase-handoff handoff-to-main")` in place of its prose citation (the design's L1).

- [ ] **Step 1: Write the failing checks**: `k_handoff_section` (every flag of the `handoff` parsers named in the skill, and none they lack); `check-parts` on a stale `handoff.md` (a red `reference-parts.py` fixture); a red and a green `reference-parts.py` fixture for the widened paragraph.
- [ ] **Step 2: Settle the citations** for the 23 producers' handoff request sections (`check-citations`' count for `handoff-to-main` at Task 1's base), as 2a's Task 13 Step 1 did for the gates: each citation of PH with the text that serves it after routing and its bytes; `check-citations` run against the routed set on `release-notes.md` and `brd-intake.md` before it is chosen, a failing citation class there kept served as today and written as a request (the file, a content anchor, before and after). Write the routed set into the loader paragraph.
- [ ] **Step 3–5:** fail; implement; run `--group skill` and `python3 scripts/reference-parts.py --selftest && python3 scripts/reference-parts.py check-parts && python3 scripts/reference-parts.py check-citations && python3 scripts/reference-parts.py check-questions && python3 scripts/reference-parts.py check-branch-check`. Expected: PASS.
- [ ] **Step 6: The rules file.** `.claude/rules/gates-reference-parts.md`: the routed paragraph's third entry point, and `handoff.md` among the skill files. Under 20,000.
- [ ] **Step 7: Commit** — `feat(git-g1-p3b2b): the loader sends handoff-to-main to the specs-git skill`.

---

### Task 9: The claim sweep, the docs pages, the rules files and the live tests

**Files:** PH, SRG (§3.5, §4 step 1), the skill, `.claude/rules/workflows-core.md`, `workflows-core-handoff.md`, `gates-reference-parts.md`, `docs/maintainers/rationale.md` (`stay-landing`), the `docs/` pages the sweep lists (save `plugins/docs-workflows/docs/`, whose sites go to DOC-D-G1 as requests), `docs/superpowers/to-test-on-real-project.md`.

- [ ] **Step 1: Read `.claude/rules/claim-sweep.md` with the Read tool**, then count, before any edit, wrap-insensitively, across refinement 4's scope and `to-test-on-real-project.md`: `own handoff`; `switch under`; `never offered`; `not offered`; `unstaged`; `reads its own file`; `read their own generated file`; `own generated file`; `handoff-to-main.md`; `carried answer`; `routing exception`; `--own-branch`; `until Part 3`; `batch 2b`; plus the exclusivity probe over each paragraph a hit lands in. Save the counts.
- [ ] **Step 2: Sweep by subject:** (a) every statement that a handoff moves the checkout under an open run, or that only the gates ask (the design's §4.4, now true of the handoff too); (b) every statement that a run the user reported finished, going on, can switch under the later run; (c) PH §4.1's three-states paragraph and every copy of "never offered … none" `[M5]`; (d) every statement that §2.3 leaves an ignored declared path unstaged `[M7]`; (e) every statement that `handoff-to-main` reads its own file, or that a producer reads `phase-handoff` to hand off — `CLAUDE.md`'s pointer and the `workflows-core.md` clause it points to among them; (f) the stops a stop between consent and execution leaves unreported `[M4]`; (g) every statement naming `--own-branch`; (h) every sentence that names a later batch as a promise, rewritten as what holds now. Read each hit's whole paragraph and each phase the change touches end to end.
- [ ] **Step 3: Count again**, before and after for each string, with the intended after-count beside it; `CLAUDE.md` no longer than at Task 1; every rules file under 20,000.
- [ ] **Step 4: Rules and rationale.** `workflows-core-handoff.md`'s authority paragraph: `handoff-to-main` runs in `specs-git.py` through the skill, the producers' count re-derived with its command. `rationale.md`'s `stay-landing`: a dated paragraph on the handoff's question.
- [ ] **Step 5: Live tests**, a new section headed with Task 11's release: (1) a producer's consent with `/prompt` open on the branch — the moving array before the consent array; (2) a re-run after a push with no pull request — opened; with a closed one for that head — left and named with its remedy; with `gh` logged out — the *could not be checked* clause; (3) `/brd-package` stopped in Phase 8 after consenting — the `[M4]` line; (4) `/frames` over an unchanged set — the *Not offered* line `[M5]`; (5) a declared path an ignore rule hides — staged, the rule named `[M7]`; (6) `/brd-reconcile`'s two handoffs — two labelled lines, the second on the first's branch; (7) `/release-notes`' decline — its line as DOC-D-G1 ships it.
- [ ] **Step 6: Gates.** Expected `EXIT=0`. Commit — `docs(git-g1-p3b2b): the claim sweep, the rules and the live tests`.

---

### Task 10: RO-SIZE's other half, and every mutant

- [ ] **Step 1: Bytes read to hand off, before and after.** Before: Task 1 Step 3's figures. After: the loader, the skill, `handoff.md`, every lookup Task 8 Step 2's list leaves to the whole reference, and the JSON of the four calls on a selftest-shaped world, for `/create-prd` and `/specify`; and `/specify`'s whole run of gates and handoff, joining 2a's table. Record PR10's remainder, as B78 left it, as closed for the handoff.
- [ ] **Step 2: The ordinary paths.** Every ordinary producer path that still reads a single file or range over what one Read holds, from Task 8 Step 2's list; where 2a left RO-SIZE narrowed, its residues re-measured, and the entry deleted where none remains, else kept with each residue's bytes and owner.
- [ ] **Step 3:** The full selftest's PASS line, no `partial:`; then `python3 scripts/selftests/mutants.py`: every mutant killed. A survivor is a check that asserts too little: fix the check, never the mutant.

---

### Task 11: Release

- [ ] **Step 1: Merge `origin/main`** if it has moved (never a rebase), keeping DOC-D-G1 batch 3's text where both changed PH §4.0, `handoff-to-main.md` or the decline line; regenerate `reference-parts/` and the skill files; re-run the full selftest and `mutants.py --check`.
- [ ] **Step 2: Derive each version** from `main` as it stands: `workflows-core` a minor (new subcommands); `product-workflows` a patch (`brd-package.md`); both manifests for each.
- [ ] **Step 3: CHANGELOG sections**, dated the release day, never `— Unreleased`, each opening with what changes for the user: the handoff runs in the script; its switch asks first where another run is open; a consent a stop overtakes is named `[M4]`; *Not offered* `[M5]`; an ignored declared path is staged and named `[M7]`; every remedy path single-quoted.
- [ ] **Step 4: Coupling.** Read every `.claude/rules/plugin-updates-coupling*.md` with the Read tool; write a bullet only where the file's own test is met (`/brd-package`'s calls need this `workflows-core` or later); rotate the oldest bullet where the file would pass 20,000, updating every range statement; `CLAUDE.md` no longer than at Task 1.
- [ ] **Step 5:** Fill the release into Task 9's live-test heading.
- [ ] **Step 6: Gates**, then commit — `release(workflows-core): the scripted handoff`. `/release-notes`' handoff switches at runtime with this release once 2b has passed its review `[M6]`.

---

### Task 12: The verification record — written last

- [ ] **Step 1: After the final whole-branch review and its one fix wave**, re-derive on the final tree, each with the command beside it: the versions; the selftest's PASS line and count at the base and the tip; each new group's count and time; every mutant's outcome; Task 10's tables and its RO-SIZE verdict; the sweep's counts before and after; each `to-fix.md` entry closed, with its commit; each B78 and DOC-D-G1 line of Task 1 Step 2 with its check; each open request, with its file, anchor and text; the gate chain's `EXIT=0`; the reviews and what became of each finding; what the batch does not show (no live run; the by-hand path's reads; P2's identity question, still after r4).
- [ ] **Step 2: Commit** the record, and beside it the rulings and the ledger, verbatim, before the workspace goes — `docs: verification record for GIT-G1 Part 3 batch 2b`.

---

## Self-review notes

- **Spec coverage.** Parent design §5.2's handoff items: the consent class named by the caller (Task 2); the probe and the line above the array, always (Task 2); a caller slot for lines above the flag line — kept as today, the caller printing its own lines before it presents the `ask`; a caller-side skip with a reason (`--not-offered`, `[M5]`, wired to `/frames`); a call on options 2 and 3 (Task 6's `answer`); several offers per run, labelled (Tasks 2, 6); prepare then execute later (`--later`, Task 6); the outcome as fields and the line, the nothing-to-commit location among them (Tasks 4, 5); `inputs_read` and the keyless producers (`--inputs-from`; `--keyless`); §2.7.1 and §4 step 4's forms for docs-repository commits stay usable — the module adds nothing they read, and PH's text for them is unchanged. §5.4's lookup of §4.0's register (`handoff.md`, Task 8). The design's §4.4 for the handoff's switch (Task 3) and the question before the consent (Task 2, R2). Gaps (i) and (ii) (Tasks 2, 6). B78's handoff rules (Tasks 3, 4, 5). DOC-D-G1's two texts (Tasks 2, 6, 11).
- **Design §9's batch-2 checks, this half:** the handoff's switch for each answer, with the other run started before and after (`hact_switch_*`); the prepare's question before the array (`hprep_other_open`).
- **Proportion.** Twelve tasks; roughly 1,300 to 1,900 lines of module code and 3,500 to 5,000 of tests; a little smaller than 2a, most of it in Tasks 3 to 5.
