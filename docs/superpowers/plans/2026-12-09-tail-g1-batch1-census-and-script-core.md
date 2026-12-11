# TAIL-G1 batch 1 — the census and the script core — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every stop of every command is mapped to one tail profile in a committed census. `specs-git.py` gains `tail <call>` subcommands, through a new module `specs_git_tail.py`, that make each tail member's writes, and `end --profile` reports a member the stop needed and the run never called. No command changes.

**Architecture:** Approach A of the spec. Tasks 1–5 read each command's *Ending early* paragraph and tail phases into one census document, whose Result fixes the profile set. Tasks 6–12 build the module, which shares the run's state record (`specs_git_state.py`, new field `tail`). It prints only lines its references hold verbatim, pinned the way `specs_git_lines.py` pins today. It is tested in new groups of `scripts/selftests/specs_git_selftest.py`, with a mutant per group. Its per-command table of scripted members ships empty, so no live run changes until batch 2 routes callers to it.

**Tech Stack:** Python 3 standard library (`specs-git.py`, its modules, `session-cost.py`); markdown references and rules files; the gates `.github/workflows/validate-catalog.yml` runs.

**Spec:** `docs/superpowers/specs/2026-12-08-tail-g1-shared-end-of-run-design.md` (approved 2026-12-09). §n below is a section of it. Line numbers are at `af9b4d270` and move as tasks land, so find each site by its quoted words.

## Global Constraints

### Values the spec fixes
- **Member order** (§1): maintenance → feedback → follow-ups → cost → resume pointer → commit. A command's own actions may sit between any two (§6.4).
- **What the run keeps** (§4 anti-goal, §6.3): the maintenance report, which feedback entries it yields, which follow-ups to offer and the user's answer to `followup-emission` §7's preview, the pointer's body, and the cost labels. The script guesses none of them.
- **Never fatal** (§4, §8). A member reports its own failure and the run goes on. Exit 2 (`specs-git: not run (…)`) only before the call's first write, as `start` and `end` do today.
- **One record** (§6.1): the run's state record. No new file outside the repository, and no copied script.
- **A failed call still counts as made** (§6.6): the attempt is recorded before anything else.
- **The bounded write paths are unchanged** (§8): the tail writes only paths `commit-artifacts` already stages (`specs-repo-git` §2.1).
- **These hold** (§8): the run-folder invariants, report-only under `misrooted`, `specs-repo-git` §8's session-branch mode, the three run flags, and the cede exception.
- **MIDRUN-LATEWRITE is out of scope** (§3). The seam (§6.7) is one function, and it records nothing per entry.

### Files no task edits
Other sessions own them:
- `plugins/product-workflows/commands/brd-intake.md`;
- `plugins/product-workflows/references/question-budget.md`;
- `plugins/product-workflows/agents/question-planner.md`, `plugins/product-workflows/agents/answer-applier.md`;
- everything under `plugins/docs-workflows/`;
- `plugins/workflows-core/references/bounded-run.md`;
- `plugins/workflows-core/references/session-hygiene.md` and `plugins/workflows-core/reference-parts/session-hygiene/`;
- the DOC-D-G1 entries in `docs/superpowers/to-fix.md`.

Reading any of them is allowed. The census reads them, and Task 6's pins read `session-hygiene.md`. No command file is edited at all (§7 batch 1).

### Decisions this plan takes inside the spec's latitude (§9)
- **PD1 — The census is one document**, `docs/superpowers/specs/2026-12-09-tail-g1-census.md`. It has one row per (command, route), a route being a set of stops that run the same members in the same order with the same own actions. Its Result section fixes the profile set.
- **PD2 — Applicability is per command, not per profile.** A profile names the members of a kind of stop in canonical order. `SCRIPTED` (command → members it runs through the script) says which of them a command runs. So a finished `/upgrade` run is `full`, though it writes no cost entry and no pointer. Reason: §6.6's three-part test already filters by command, and per-command profiles would multiply the set.
- **PD3 — Every member is called even with nothing to write**: no plugin-facing signal, an empty Defects list, no qualifying follow-up. The call records the member and writes nothing. Reason: otherwise §6.6 cannot tell an empty member from a dropped one.
- **PD4 — `emit-block` writes through `tail feedback` but records no member.** It fires mid-run at a halt. Counting it would hide a dropped tail `emit-auto`.
- **PD5 — A call records only into the record its `--started` names** (`state.find`). Without `--started`, without `CLAUDE_CODE_SESSION_ID`, or where `find` returns no record, it writes and records nothing (§6.6, Part 3's P2).
- **PD6 — The run passes what it resolved; the script resolves nothing.** The input names `folder` (the folder the run's `resolve-address`, or `resolve-key`, found) and `level` (`brd`, `prd` or `epic`, where `addressing` §4.1 placed it). The PRD dir is `folder` for `brd`/`prd` and its parent for `epic`, as `feedback-emission` §2 tier 1 says. A `folder` that is not under `realpath($SPECS_PATH)/specifications/` is a usage error. `cost-defer` records `folder` and `level` too. A replayed record without them goes to tier 2 (finding F5).
- **PD7 — Tier 3 (`source = directory`) is not built.** No input names that directory and no caller passes one (finding F2). A run with `source: directory` and no `$SPECS_PATH` is report-only.
- **PD8 — Lines.** A call prints only lines whose text its reference holds verbatim. They are templates in a new `TAIL_T` table in `specs_git_lines.py`, pinned by `tail_pins()` to `feedback-emission.md`, `followup-emission.md`, `cost-emission.md`, `run-flags.md` and `session-hygiene.md`. Every other outcome is a JSON field, for batch 2's contracts to word. `end`'s `NOTE:` line is added to `specs-repo-git` §6 and pinned there, in `T`.
- **PD9 — The run-folder guards (`tail-*` effects) move into the script in batch 2, not here.** The feedback guard's *report's kind* branch re-dispatches an agent. Its maintenance half is the skill's text, and the skill's text is batch 2's.
- **PD10 — Input** is one JSON object, read from `--input -` (stdin) or `--input <file>`. An unknown key, a missing required key or a wrong type is a usage error.
- **PD11 — Host.** `specs_git_tail.py` imports nothing from `specs-git.py`. `specs-git.py` hands it a `types.SimpleNamespace` of what it needs (Task 6's Interfaces), so tests can pass a fake.
- **PD12 — Dates and ids.** Feedback's `date` is the UTC date (`_today()`), and cost's `date` the UTC instant (`STAMP`). Cost's `id` is `<Epic key, else PRD key, else NOKEY>-<command's first word, slash dropped>-<date>` (finding F3).
- **PD13 — Follow-ups.**
  - A new file holds the bare checklist.
  - A task line goes after the last line before the file's first line opening `## `, or at the end where it has none.
  - A note goes at the end, as its own `## <heading>` section.
  - An exact repeat of an **open** line (`- [ ] <same text>`) is skipped. That repeat is a match under every rule of `followup-emission` §5. Every other §5 match is the run's.
- **PD14 — The pointer's redaction**: `redact_text` over the whole body, which is the URL-userinfo rule, fail-closed across line breaks; then a line diff names every line it changed or removed in the output's `redacted_lines` (amended in Task 11's review: the rule can remove the lines between a URL and a later `@`, so the loss is reported, never silent). The rest of `session-hygiene` §1's *Redact before writing* stays the run's.
- **PD15 — Tests.**
  - The groups are `tail`, `tail_feedback`, `tail_followups`, `tail_cost`, `tail_resume` and `tail_end`, in that order, between `midrun` and `skill`.
  - The labels are `tl_`, `tf_`, `tu_`, `tc_`, `tr_` and `te_` (`t_` is taken, 362 uses).
  - Writes go into real repositories that `new_repo` builds. Cost runs the real `session-cost.py` on fixture transcripts under a temporary `HOME`, through `cli()` with `cwd=`.
- **PD16 — The environment check per call** compares the whole `Environment:` line. Where it changed, the call saves `specs_git: misrooted` and `misrooted_notice` into the record, so later calls and `end` act on it, as `session-hygiene` §7's `env-check` does.
- **PD17 — Release**: `workflows-core` only, at the next minor above the version `origin/main` holds at release time. There is no coupling bullet: no dependent relies on the new text.
- **PD18 — `CLAUDE.md`'s budget.** Its table writes the modules as `specs_git_*.py`, and the new rules file joins the read-only/handoff row. `CLAUDE.md` stays ≤ 36,000 characters.

### Repository rules
- **Work tree.** Execute on a feature branch in its own worktree, e.g. `feat/tail-g1-b1`, cut from `docs/designs-lb10-tail-g1-sh-at`, which holds the spec and this plan. Never `git checkout` in a shared tree, and never a bare `git stash`. Run `git branch --show-current` immediately before each commit. Messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- **Read before you edit.** Read a file in the area with the Read tool before editing there, so its rules load. Before a selftest edit, Read part of `plugins/workflows-core/scripts/specs-git.py` with `offset` and `limit` (`.claude/rules/specs-git-selftest.md`).
- **Selftest file.** It runs in the script's namespace: bind no top-level name the script holds, and nest every test inside `selftest()`. Each new group is added to `GROUPS` and to `scenarios_selftest`'s `ALL` string, `selftest` staying last.
- **Mutants.** Each is one line of a script under `plugins/workflows-core/scripts/`, added to `scripts/selftests/specs-git-mutants.json` with `id`, `group`, `file`, `old`, `new` and `fails`. A task proves each with `python3 scripts/selftests/mutants.py --only <id>` printing `killed <id>`.
- **Temporary files** go under the session scratchpad: `export TMPDIR=<scratchpad>` (`workflows-core:run-flags` §7).
- **The claim-expiry sweep** runs in every prose edit (`.claude/rules/claim-sweep.md`): by subject, over refinement 4's scope, the literal counted before and after, wrap-insensitively, with `command grep -r` (`grep` here is ugrep and skips ignored files, and `.claude/` is ignored).
- **`.claude/` is globally ignored**, so a new file there needs `git add -f`.
- **Budgets**, each counted with `python3 -c "import sys;print(len(open(sys.argv[1],encoding='utf-8').read()))" <file>`:
  - `CLAUDE.md` is at 35,969 and stays ≤ 36,000;
  - `.claude/rules/workflows-core-git.md` is at 19,763 and stays ≤ 20,000;
  - `.claude/rules/workflows-core.md` is at 19,268 and stays ≤ 20,000.

### Gates
Each code task runs these. The release task runs every `run:` step of `.github/workflows/validate-catalog.yml`, in order.
```bash
set -o pipefail; python3 scripts/validate-catalog.py && ./scripts/check-docs.sh --root . && python3 scripts/reference-parts.py check-parts && python3 scripts/reference-parts.py check-citations && python3 plugins/workflows-core/scripts/specs-git.py --selftest && python3 scripts/selftests/mutants.py --check; echo "EXIT=$?"
```
Expected:
- `EXIT=0`;
- `specs-git selftest: PASS (<n> checks)`, with no `partial:`;
- `mutants: <n> checked, 0 stale`.

A census task runs only `node scripts/mermaid/check-mermaid.mjs --root .` (after `npm ci --prefix scripts/mermaid --ignore-scripts --no-audit --no-fund`) and `./scripts/check-id-grammar.sh --root .`.

## Review Focus

The inputs the spec implies but no happy path exercises, most likely first. Each has its test in the task named.
1. **A session with `CLAUDE_CODE_SESSION_ID` unset**, or a run that never started (`end --no-preflight`). A call must still write, exit 0 and record nothing. It must never raise `NoSession` into exit 2. → Task 6 `tl_no_session`, Task 7 `tf_no_session_writes`.
2. **A `folder` that escapes the specs tree** (`../`, an absolute path elsewhere, a symlink out). It must be refused with nothing written, since the bounded paths are a hard constraint. → Task 6 `tl_contained`.
3. **Prose that looks like structure.** A Friction holding a line `id: X`, or a fenced block, or a file with CRLF ends. The dedupe must read `id:` only inside an entry's YAML fence. → Task 7 `tf_id_lookalike`.
4. **A write that fails mid-ladder** (a path component that is a file, a read-only directory). It must fall to the next tier with that tier's notice, as both ladders say, never stop the run. → Task 7 `tf_write_fails`, Task 9 `tc_write_fails`.
5. **A deferred-cost file that is not a §13.1 list.** `cost-defer` must never overwrite it (§13.1: "never overwrite an existing one"). `tail cost` must leave it and still measure. → Task 10 `tc_defer_unreadable`.

---

## Census (Tasks 1–5)

**How every census task reads a command.**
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

**Marks.** M = maintenance (`impl-maintenance`, or `defect-reporter` under `--skip-feedback`); F = feedback (`emit-auto`/`emit-bugs`; `emit-manual`/`emit-prompt` in the logging commands); U = follow-ups; C = cost (`emit-cost`, `run-flags skip-cost`, or the §13.1 deferred record); R = the resume pointer; E = the commit (`end`).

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

**Worked example**, from `plugins/dev-workflows/commands/design.md` at `af9b4d270`; Task 1 re-derives it:

| Command | Route — its stops | Members, in order | Own actions, and between which members | Profile | Where |
|---|---|---|---|---|---|
| `/design` | finished run | M F C R E | `close-run` between R and E; the redacted session files are declared at Phase 7 | `full` | design.md:812, 862, 884, 890 |
| `/design` | every named `DESIGN_*` stop (`DESIGN_BRD_NOT_SLICED`, `DESIGN_NO_SPEC`, `DESIGN_EPIC_NOT_LANDED`, `DESIGN_LINEAGE_FAILED`, `DESIGN_UPSTREAM_STALE`), the shared references' stops, every *Cancel* and every other ending answer or refusal | C E | Phase 8's run-environment comparison before C, where `_design-session.md` was created or resumed; the redacted session files put back before C's first write | `refusal` | design.md:30 |
| `/design` | a stop before the preflight (the address, a run flag) | C E (`end --no-preflight`) | — | `refusal` | design.md:30 |
| `/design` | a run-environment *Stop* at Phase 1 or Phase 7 | M F C R E, under `misrooted` | — | `full` | design.md:30 |
| `/design` | a call of the run-folder script exiting 9 | — | — | `none` | design.md:111 |

Each census task commits its section alone: `docs: TAIL-G1 census — <plugin>`.

### Task 1: census — `dev-workflows` and `security-workflows`

**Files:**
- Create `docs/superpowers/specs/2026-12-09-tail-g1-census.md`, with:
  - its title, one paragraph stating the census's purpose (§6.2) and its reading method (*How every census task reads a command* above, copied);
  - the marks;
  - empty sections, in order: `dev-workflows`, `security-workflows`, `product-workflows`, `docs-workflows`, `workflows-core`, `Result`.
- Fill `## dev-workflows` (`/design`, `/implement`, `/ready`, `/conformance`, `/upgrade`, `/vuln`) and `## security-workflows` (`/scan`).

- [ ] **Step 1:** For each command, read and write its rows as the method says. Name each own action:
  - `close-run`;
  - `/implement`'s `run-state.py remove` and its `--superseded` end;
  - `/upgrade`'s and `/vuln`'s file removal;
  - `/scan`'s proposals, settle line and `$run_dir` removal.
- [ ] **Step 2: Cross-check.** For each of the seven, run step 5 of the method. The section lists the stop ids its rows hold and its *Not a stop* list.
- [ ] **Step 3:** Run the census gates. Commit.

### Task 2: census — `product-workflows`, the idea route and decisions

**Files:** Modify the census: `## product-workflows`, the rows for `/idea`, `/create-prd`, `/update-prd`, `/create-ard`, `/specify`, `/update-spec`, `/epics`, `/harvest-decisions` and `/promote-decisions`.

- [ ] **Step 1:** Read and write the rows. The parent design's `commit-only` candidates are here (`/harvest-decisions`, `/promote-decisions`; GIT-G1 §5.3). `/idea` writes no pointer (`session-hygiene` §1 *Skipped*), which PD2 covers.
- [ ] **Step 2:** Cross-check, as in Task 1. Run the census gates. Commit.

### Task 3: census — `product-workflows`, the BRD route and the proposals

**Files:** Modify the census: append to `## product-workflows` the rows for `/brd-intake`, `/brd-split`, `/prd-ground`, `/brd-interview`, `/brd-package`, `/brd-reconcile`, `/prd-proposal` and `/brd-proposal`.

- [ ] **Step 1:** Read and write the rows. Read `/brd-intake` only; it is never edited. The known special routes, each to be confirmed from the file:
  - `/prd-ground`'s Phase 3, 5 and 7 stops (`no-resume`, §6.2);
  - `/prd-ground`'s `PRD_GROUND_TYPED_ONLY` (`none`, `specs-repo-git` §4);
  - `/brd-split`'s *Ground now* (the cede: E before the hand-off);
  - `/brd-proposal`'s operator ends (GIT-G1 §5.3's "full but with no handoff offered first", which PD2 reads as `full`, unless the members differ).
- [ ] **Step 2:** Cross-check. Run the census gates. Commit.

### Task 4: census — `docs-workflows`

**Files:** Modify the census: `## docs-workflows`, the rows for all ten commands. `/docs-profile` and `/docs-serve` write nothing into `$SPECS_PATH`: one row each, `none`, with the reason.

- [ ] **Step 1:** Read and write the rows. Read only; no file under `plugins/docs-workflows/` is edited. The known special routes:
  - the stops before a docs repository resolves, or, for `/document` direct mode, before its write target does (`none`, `specs-repo-git` §4);
  - the stops past the earliest that run maintenance (`specs-repo-git` §4's feedback bullet);
  - `/document`'s handoff between F and U (§2);
  - a `/docs-brand` run under `/docs-init --inline`, which calls nothing (`none`).
- [ ] **Step 2:** Cross-check. Run the census gates. Commit.

### Task 5: census — `workflows-core`, and the Result

**Files:** Modify the census: `## workflows-core` (`/feedback`, `/prompt`, `/prompt-brainstorm`, `/prompt-grill-me`, `/statusline` (`none`: no specs write), `/frames`, `/diagnose-session`), and `## Result`.

- [ ] **Step 1:** Read and write the `workflows-core` rows.
  - The logging commands have no *Ending early*. Their routes are in their phases.
  - `/prompt-brainstorm` and `/prompt-grill-me` write the §13.1 deferred record (C) and commit (E) before their Phase 3 cede.
- [ ] **Step 2: Write `### The profile set`.**
  - It is the smallest set covering every row. Each profile names its members in canonical order, as a table: `| Profile | Members, in order | Rows it covers (count) |`.
  - Every `NEW:` row from Tasks 1–4 is settled here, one of two ways: it maps to an existing profile under PD2, with the reason; or a profile is added, named in kebab-case.
  - Task 6's `PROFILES` is copied from this table.
- [ ] **Step 3: Write `### Members per command`.** A table: `| Command | M | F | U | C | R |`, each cell `yes` or blank. It says which members each command's tail runs. Batch 2 builds `SCRIPTED` from it.
- [ ] **Step 4: Write `### Own actions between members`** (command, action, between which members) and **`### The cede exception`** (the three cedes, each with E before the hand-off).
- [ ] **Step 5: Write `### Cross-checks`.** Each census count must equal its recipe at the measured commit. Each row of the table gives the recipe, the count it returned and the census count:

  | Census count | Recipe | Expected at `af9b4d270` |
  |---|---|---|
  | commands with M | `command grep -l 'workflows-core:impl-maintenance' plugins/*/commands/*.md \| wc -l` | 32 |
  | commands with F (`emit-auto`) | `command grep -l 'emit-auto' plugins/*/commands/*.md \| wc -l` | 32 |
  | commands with U | `command grep -l 'args: "followup-emission")' plugins/*/commands/*.md \| wc -l` | 15 |
  | commands with C by `emit-cost` | `command grep -l 'emit-cost' plugins/*/commands/*.md \| wc -l` | 32, plus the 2 deferring commands |
  | commands with `skip-cost` | `command grep -l 'run-flags skip-cost' plugins/*/commands/*.md \| wc -l` | 32 (finding F1: not `grep -lF skip-cost`, which returns 40) |
  | commands with R | `command grep -l 'resume-pointer' plugins/*/commands/*.md \| wc -l` | 27 |
  | commands with `close-run` | `command grep -l 'close-run' plugins/*/commands/*.md \| wc -l` | 9 |
  | commands with E | ``command grep -lE 'commit-artifacts` entry point\|args: "specs-repo-git commit-artifacts\|workflows-core:specs-git", args: "end' plugins/*/commands/*.md \| wc -l`` | 38 |

  Where a count differs, the section names each command on one side and not the other, and why.
- [ ] **Step 6: Write `### Findings`.** List any route whose members break the canonical order outside the cede exception, and any stop the method could not place. Each is written as found, never fixed, for the maintainer.
- [ ] **Step 7:** Run the census gates. Commit: `docs: TAIL-G1 census — workflows-core, and the Result`.

---

### Task 6: the script core — module, record field, `tail` CLI, maintenance, environment check, seam, profiles, pins; the rules that bind them

**Files:**
- Create: `plugins/workflows-core/scripts/specs_git_tail.py`.
- Modify: `plugins/workflows-core/scripts/specs-git.py`: the module docstring's usage and prose; `main()`'s parser and the `--specs` exception; new `tail_cli(a)` and `_tail_host()`.
- Modify: `plugins/workflows-core/scripts/specs_git_state.py`:
  - `FIELDS` gains `"tail": {}`;
  - `_read`'s setdefault tuple gains `"tail"`;
  - the docstring's field paragraph and its "lack these seven fields" sentence.
- Modify: `plugins/workflows-core/scripts/specs_git_lines.py`:
  - the new `TAIL_T`, `TAIL_SOURCES`, `tail_source_of(tid)` and `tail_pins(texts)`;
  - `fill()` looks a template id up in `TAIL_T` after `T`;
  - the docstring.
- Modify: `scripts/selftests/specs_git_selftest.py`: the new `scenarios_tail(tmp)`, `GROUPS` and `ALL`.
- Modify: `scripts/selftests/specs-git-mutants.json`.
- Create: `.claude/rules/workflows-core-tail.md` (`git add -f`).
- Modify:
  - `.claude/rules/workflows-core-git.md`, `.claude/rules/workflows-core-read-only.md` and `.claude/rules/workflows-core-handoff.md`: the `paths:` of each gains `"plugins/workflows-core/scripts/specs_git_tail.py"`;
  - `.claude/rules/workflows-core-git.md`'s authority sentence "or its two modules, …", which names the third module;
  - `.claude/rules/specs-git-selftest.md`: its `paths:` gains the module, and its "the three scripts the mutants name" is corrected (finding F6);
  - `.claude/rules/workflows-core.md`'s "specs-git (with its two modules, `specs_git_state.py` and `specs_git_lines.py`)";
  - `CLAUDE.md`'s rows for `specs-git-selftest.md`, `workflows-core-git.md`, `workflows-core-read-only.md` and `workflows-core-handoff.md` (PD18).

**Interfaces:**
- Produces, in `specs_git_tail.py`:
  - `MEMBERS = ("maintenance", "feedback", "followups", "cost", "resume", "commit")`.
  - `PROFILES: dict[str, tuple[str, ...]]`, copied from the census Result's profile table.
  - `SCRIPTED: dict[str, frozenset[str]] = {}`: command (`/name`) → the members it runs through the script. Empty in this batch.
  - `CALLS: dict[str, str | None]`: call → the member it records: `maintenance` → `maintenance`, `feedback` → `feedback` (save `emit-block`, PD4), `followups` → `followups`, `cost`/`skip-cost`/`cost-defer` → `cost`, `cost-relocate` → `None`, `resume` → `resume`.
  - `member(host, call: str, specs: str, command: str, started: str | None, data: dict) -> dict`. The one entry point. It validates `data`, opens `ctx`, records the attempt, runs the environment check, dispatches to `_<call>(ctx, data)`, and records the outcome.
  - `missing(rec: dict, command: str, profile: str) -> list[str]`: the members of `PROFILES[profile]` that are not `commit`, are in `SCRIPTED.get(command, frozenset())`, and have no entry in `rec["tail"]`, in profile order.
  - `prd_dir(specs: str, folder: str | None, level: str | None) -> str | None` (PD6).
  - `_write_entry(ctx: dict, path: str, entry_id: str | None, text: str, mode: str) -> dict`. **The seam (§6.7).** Every write into `$SPECS_PATH` goes through it, `mode` one of:
    - `append`;
    - `create` (the text whole, on a missing file);
    - `replace` (whole, through a temporary file beside it and `os.replace`);
    - `delete`.

    It refuses a path not under `realpath(specs)`. It returns `{"ok", "path", "error"}`.
  - `_write_local(path: str, text: str, mode: str) -> dict`: the one writer under `~/.claude/` (the cost checkpoint and the deferred file).
  - `ctx` keys: `host`, `specs`, `command`, `started`, `session` (or `None`), `record_path` (or `None`), `rec` (or `None`), `report_only` (bool), `reason` (`None`, `misrooted`, `unset` or `unwritable`), `print` (list).
  - The JSON every call returns: `{"call", "member", "recorded", "report_only", "reason", "paths", "print", "error"}`, plus each call's own fields.
- Produces, in `specs-git.py`:
  - `tail_cli(a) -> dict`;
  - `_tail_host() -> types.SimpleNamespace` with `state`, `lines`, `env_line`, `gate`, `carrier` (`_carrier`), `redact_text`, `today` (`_today`), `stamp` (UTC now as `state.STAMP`), `here` (`HERE`), `not_run` (`NotRun`), `key_re` (`KEY_RE`).
  - CLI: `specs-git.py --specs "<value>" tail <call> --command /<name> [--started <stamp>] [--input <file> | --input -]`. `<call>` is one of `maintenance`, `feedback`, `followups`, `cost`, `skip-cost`, `cost-defer`, `cost-relocate` and `resume`. `tail` is a `--specs` exception, as `start` and `end` are: the value as set, `""` for unset, never checked first. This task implements `maintenance` alone. The other calls are usage errors naming the call (`specs-git: not run (usage: tail <call> is not built yet)`) until their task.
- Produces, in `specs_git_lines.py`: `TAIL_T: dict[str, str]`; `TAIL_SOURCES = {"fb.": "feedback-emission.md", "fu.": "followup-emission.md", "cost.": "cost-emission.md", "flags.": "run-flags.md", "rp.": "session-hygiene.md"}`; `tail_pins(texts: dict[str, str]) -> list[str]`, with `texts` keyed by file name and one failure per template its source lacks, whitespace-collapsed as `pins()` compares.

**Common input keys** (every call but `maintenance` and `skip-cost`):
- `key` (string matching `KEY_RE`, or `null`);
- `folder` (path, absolute or relative to `$SPECS_PATH`, or `null`);
- `level` (`brd`, `prd`, `epic` or `null`, required where `folder` is set);
- `source` (`specs`, `directory` or `none`);
- `plugin_version` (string);
- `misrooted` (bool, default `false`), with `misrooted_notice` (list of lines, optional): the run carries `specs_git: misrooted` from outside the script.

`maintenance` takes an optional `{"agent": "impl-maintenance" | "defect-reporter"}` and writes nothing.

**The environment check** (§6.3, PD16), in `member()` before any write:
- **Record found:**
  - its `specs_git` is `misrooted` → report-only, reason `misrooted`;
  - its `env_line` is set and differs from `host.env_line(specs)` → report-only, reason `misrooted`. The `env.changed` template is filled from the two whole lines, through `_redact_env_line`'s form, as `end` builds it, and goes in `print`. The record saves `specs_git: "misrooted"` and `misrooted_notice`.
- **No record:**
  - `data["misrooted"]` → report-only;
  - `specs` empty, not a directory, or not writable (`os.access(W_OK)`) → report-only, reason `unset` or `unwritable`;
  - `host.gate(specs)["misrooted"]` → report-only, reason `misrooted`.
- `specs_git: blocked` changes nothing here: the files are written and the commit is `end`'s to refuse.

- [ ] **Step 1: Write the failing checks** in `scenarios_tail(tmp)`. Use a temporary `HOME` and session `s-tail`, and a start record made by `cli("--specs", repo, "start", "--command", "/tl-x", env=…)`, read back through its `started`.

  | Label | Setup | Assertion |
  |---|---|---|
  | `tl_cli_usage:` | `tail` with no call; an unknown call; no `--command`; `--input -` given `[]`, `{"bogus": 1}`, bytes that are not UTF-8 | each exit 2 with one `specs-git: not run (usage:` line; the record file and the repository's `git status --porcelain` unchanged |
  | `tl_records_attempt:` | `tail maintenance --started <stamp>` | exit 0; `recorded` true; the record's `tail["maintenance"]["outcome"] == "done"` and its `at` matches `STARTED_RE` |
  | `tl_failed_counts:` | in process: `member()` with a host whose `env_line` raises `OSError` after the attempt is saved | returned `error` set, no exception; `rec["tail"]["maintenance"]["outcome"] == "failed"`; `missing(rec, cmd, <a profile holding maintenance>)` with `SCRIPTED` patched to hold it lacks `maintenance` |
  | `tl_no_session:` | `CLAUDE_CODE_SESSION_ID` absent | exit 0; `recorded` false; no file under the temporary `HOME`'s `specs-git/` |
  | `tl_no_started:` | a record at `/tl-x.json`, the call without `--started` | `recorded` false; the record file byte-identical |
  | `tl_env_changed:` | start under one `REPOS_PATH`, then the call under another | `report_only` true, `reason == "misrooted"`; `print[0]` starts `Environment changed: started in`; the record's `specs_git == "misrooted"` |
  | `tl_misrooted_record:` | a record whose `specs_git` is `misrooted` | `report_only` true; no `Environment changed:` line printed again |
  | `tl_input_misrooted:` | no record, `{"misrooted": true, …}` | `report_only` true |
  | `tl_contained:` | `_write_entry` on `<specs>/../x`, and on a path through a symlink inside `specs` pointing outside; `folder` set to `/tmp/elsewhere` or to `specifications/../..` | `ok` false and nothing written; the `folder` cases exit 2 with a usage line |
  | `tl_seam_only:` | parse `specs_git_tail.py` with `ast` | every `open(` whose mode holds `w`, `a` or `x`, and every `os.replace`, `os.remove`, `os.unlink`, `os.rename` and `shutil.move`, sits inside `_write_entry` or `_write_local` |
  | `tl_profiles:` | — | `PROFILES` equals the census Result's table, as a literal copied into the check; each profile's members keep `MEMBERS`' order, with `commit` last where present |
  | `tl_scripted_empty:` | — | `SCRIPTED == {}` (batch 1 switches no command) |
  | `tl_pins:` | `tail_pins` over the five references' texts; then over a copy with one template's words changed | `[]`; then one failure naming that template id |
  | `tl_record_old:` | a record file written without `tail` | `state.load(...)["tail"] == {}` |
  | `tl_prd_dir:` | `prd_dir` for `brd`, `prd`, `epic` and `None` | the folder, the folder, its parent, `None` |

- [ ] **Step 2:** Run `python3 plugins/workflows-core/scripts/specs-git.py --selftest --group tail`. Expected: FAIL, since nothing is built.
- [ ] **Step 3: Implement.**
  - Build the module, the state field, the `TAIL_T` infrastructure (no templates yet, so `tail_pins` passes on an empty table), `fill()`'s lookup, the CLI and `maintenance`.
  - Add `("tail", scenarios_tail)` to `GROUPS` after `midrun`, and `tail` to `ALL` before `skill`.
  - `member()` saves the attempt (`{"at": stamp, "outcome": "started", "call": call}`) before the environment check. It saves the outcome (`done` or `failed`) last, inside a `try/finally` that never raises.
- [ ] **Step 4:** Run `--group tail`, then `--group lines --group state --group skill --group selftest`. Expected: PASS for each.
- [ ] **Step 5: Mutants.** Add two to `scripts/selftests/specs-git-mutants.json`:
  - `tl_env_changed`, group `tail`: the comparison of the two `Environment:` lines made always equal; `fails` `tl_env_changed:`;
  - `tl_no_started`, group `tail`: the record path taken as `<command>.json` where no `--started` is given; `fails` `tl_no_started:`.

  Prove each with `python3 scripts/selftests/mutants.py --only <id>`. Expected: `killed <id>`.
- [ ] **Step 6: The rules that bind it.**
  - Write `.claude/rules/workflows-core-tail.md`.
    - Its `paths:` is `workflows-core-git.md`'s, with the new module added there and to the read-only and handoff files.
    - It states what exists after this task: the module and its one entry point; `PROFILES`, defined here once and copied from the census, which a later batch states in the skill's text; `SCRIPTED`, empty until batch 2 routes callers; and the calls built so far, `maintenance` alone.
    - It states the invariants: what the run keeps and what the script does (§6.3); a failed call counts as made; the seam; the environment check; never fatal; lines pinned to their references.
    - It states the group and label prefixes, and the census's path.
    - It is written with no sentence about a call not yet built. Each later task adds its own line.
  - Update the four rules files and `CLAUDE.md`'s rows (PD18). Count each budget after the edit.
  - Run the claim sweep on the subject "specs-git.py's modules" over refinement 4's scope. Count `two modules` before and after.
- [ ] **Step 7:** Run the gates. Commit: `feat(tail-g1): specs_git_tail.py core — tail CLI, record field, profiles, seam, environment check`.

### Task 7: feedback

**Files:** Modify `specs_git_tail.py` (`_feedback`), `specs_git_lines.py` (the `fb.` templates), the selftest (`scenarios_tail_feedback`, `GROUPS`, `ALL`), the mutants file, the rules file's call list, and `specs-git.py`'s docstring.

**Interfaces:**
- Consumes `member()`, `ctx`, `_write_entry`, `prd_dir` and the host (Task 6).
- Input, besides the common keys:
  - `entry` (`emit-auto`, `emit-bugs`, `emit-block`, `emit-manual` or `emit-prompt`);
  - `command` (the entries' `command:` field; default the `--command`; `n/a` allowed);
  - `docs_repo_slug` and `repo_slug` (each `[A-Za-z0-9._-]+` or `null`);
  - `entries`, a list, each with:
    - `category` (`feedback-emission` §1's vocabulary);
    - `impact` (`blocker`, `friction` or `polish`);
    - `slug` (kebab-case);
    - `friction`, `suggested_improvement`;
    - for `emit-prompt` also `user_prompt` and `resolution`.

  The run has redacted every prose field already (§1.1). The script redacts nothing here.
- Output fields: `path` (or `null`), `tier` (`prd`, `documentation`, `security`, `unfiled` or `report-only`), `entries` (each `{"id", "outcome": "written" | "skipped"}`), and `rendered` (the entries as rendered, which a report-only run prints).

**Rules the call applies** (`feedback-emission` §1–§3, §6):
- **The target.** Walk the ladder:
  - report-only (Task 6's check);
  - tier 1: `<PRD-dir>/dev-workflows/<key>-feedback.md`;
  - tier 2, documentation: `documentation/<docs_repo_slug>/dev-workflows/feedback/<date>.md`, where the `--command` is one of `/docs-init`, `/docs-audit`, `/docs-write`, `/docs-verify`, `/docs-capture`, `/docs-brand` or `/document`, and `docs_repo_slug` is set;
  - tier 2, security: `security/<repo_slug>/dev-workflows/feedback/<date>.md`, where the `--command` is `/scan`, `key` is null and `repo_slug` is set;
  - tier 2, otherwise: `dev-workflows-feedback/<key or date>.md`, with the `unfiled — …` line;
  - tier 4.

  A failed write drops to the next tier.
- **A new file** opens with §1's frontmatter:
  - `type: dev-workflows-feedback`;
  - `prd:` the key, or `n/a`;
  - `slug:` the PRD dir's name with a leading `<KIND>-<key>-` or `<key>-` removed, tested against the key the run holds; else the whole name; or the date on a keyless file.
- **The entry**, as §1's example writes it:
  - the header `## <date> — <command> — <category>`;
  - a fenced `yaml` block of the eight fields, in §1's order;
  - `**Friction:**` and `**Suggested improvement:**` paragraphs;
  - for `emit-prompt`, `**User prompt:**` and `**Resolution:**`.

  `id` is `<key or NOKEY>-<command without its slash, or manual / prompt for n/a>-<slug>`. `author` is `git -C <specs> config user.email`, or `unknown`. `origin` is `auto` for `emit-auto`, `emit-bugs` and `emit-block`, and `manual` or `prompt` otherwise.
- **Dedupe** reads `id:` lines only inside a fenced `yaml` block under an entry header:
  - `auto` entries are skipped on an existing id;
  - `manual` and `prompt` entries take `-2`, `-3`, … ;
  - `emit-bugs` drops `polish` entries;
  - `emit-block` takes one entry, `impact` forced to `blocker`.
- **Lines** (`fb.` templates): `no plugin-facing signal — nothing persisted`, printed for `emit-auto` with no entries; and `unfiled — move under the PRD dir if it belongs to one.`
- **Recording**: `emit-block` records no member (PD4). An empty `entries` writes nothing and records the member (PD3).

- [ ] **Step 1: Write the failing checks** in `scenarios_tail_feedback(tmp)`:

  | Label | Assertion |
  |---|---|
  | `tf_tier1_prd:` | a `PRD-A-1-x` folder: the file at `<folder>/dev-workflows/A-1-feedback.md` equals a literal expected text (frontmatter, then one entry), with `date` taken from `_today()` when rendered |
  | `tf_tier1_epic:` | an `EPIC-A-1-01-y` folder under it, `level` `epic`: the file is in the parent's `dev-workflows/` |
  | `tf_dedupe_auto:` | the same `emit-auto` call twice: the second `entries[0].outcome == "skipped"`, and the file byte-identical |
  | `tf_id_lookalike:` | an existing file whose prose holds a line `id: A-1-design-x` outside any yaml fence: a new entry with that id is written |
  | `tf_manual_suffix:` | `emit-manual` three times with one slug: the ids end `-x`, `-x-2`, `-x-3` |
  | `tf_bugs_polish:` | `emit-bugs` with a `polish` entry and a `friction` one: one entry written |
  | `tf_block_not_member:` | `emit-block`: one entry with `impact: blocker`; `rec["tail"]` lacks `feedback` |
  | `tf_empty:` | `emit-auto` with `entries: []`: nothing written; `print == ["no plugin-facing signal — nothing persisted"]`; `rec["tail"]["feedback"]` set |
  | `tf_documentation:` | `/docs-write`, no folder, `docs_repo_slug: "acme-docs"`: the documentation path; a slug holding `/` exits 2 |
  | `tf_security:` | `/scan`, no key, `repo_slug: "api"`: the security path; without `repo_slug`, the unfiled path and the `unfiled —` line |
  | `tf_keyless:` | no folder, `key` null: `dev-workflows-feedback/<date>.md`, the id opening `NOKEY-` |
  | `tf_report_only:` | `--specs ""`: nothing written; `rendered` holds the entry text |
  | `tf_write_fails:` | the PRD dir's `dev-workflows` made a file: written at the unfiled path; `tier == "unfiled"` |
  | `tf_no_session_writes:` | no session id: the file written; `recorded` false |
  | `tf_author:` | the repository's `user.email` set, then unset: `author` is that value, then `unknown` |
  | `tf_bounded:` | after each write above, `status(repo)["artifact"]` lists the path and `"other"` does not |
  | `tf_pins:` | `tail_pins` passes with the `fb.` templates added |

- [ ] **Step 2:** Run `--group tail_feedback`. Expected: FAIL.
- [ ] **Step 3: Implement** `_feedback`, and register the group after `tail`.
- [ ] **Step 4:** Run `--group tail_feedback --group tail --group lines`. Expected: PASS.
- [ ] **Step 5: Mutants:**
  - `tf_dedupe_auto`: the existing-id test made never true; `fails` `tf_dedupe_auto:`;
  - `tf_epic_parent`: the parent step for `epic` dropped in `prd_dir`; `fails` `tf_tier1_epic:`.

  Prove each.
- [ ] **Step 6:** Add the `tail feedback` line to the docstring's usage block and to the rules file's call list. Run the gates. Commit: `feat(tail-g1): tail feedback — ladder, entry, dedupe`.

### Task 8: follow-ups

**Files:** Modify `specs_git_tail.py` (`_followups`), `specs_git_lines.py` (the `fu.` templates), the selftest (`scenarios_tail_followups`), the mutants file, the rules file and the docstring.

**Interfaces:**
- Consumes Task 6.
- Input, besides the common keys:
  - `items`: a list, each `{"line", "note"?: {"heading", "body"}, "folder"?, "level"?, "key"?}`. `line` is the task line's text without its `- [ ] `.
  - `unit_folder`/`unit_level`: optional, at call level.
  - `withdrawals`: a list, each `{"line", "suffix", "folder", "level"}`, for `/conformance`'s in-place edit.
  - A call naming `unit_folder` beside an item's `folder` is a usage error (`followup-emission` §8).

  The items are the ones the user approved at §7's preview. The run has applied §5's dedupe.
- Output fields: `files` (each `{"path", "written": N, "skipped": [lines]}`) and `not_found` (withdrawals whose open line is not in the file).

**Rules:**
- **The target** is `follow-ups.md` in the item's folder, else in `unit_folder`, else in `folder`, each placed as it stands, since follow-ups land in the unit's own folder (`followup-emission` §2). No folder resolved → report-only.
- **Placement** is PD13's.
- **A withdrawal** replaces `- [ ] <line>` with `- [x] <line> — <suffix>`. A line that is absent, or already ticked, goes in `not_found`.
- **Lines** (`fu.` templates):
  - `⚠ No resolved folder — N follow-up(s) kept in this report only.`;
  - `⚠ SPECS_PATH is misplaced, or the run's environment changed (specs_git: misrooted) — N follow-up(s) kept in this report only.`;
  - `SKIP — already exists`;
  - `<N> follow-up(s) written to <file>`, one per file, joined by `; ` (§8 *Guarded*'s wording).
- **Empty `items` and `withdrawals`**: writes nothing, prints nothing, records the member (PD3).

- [ ] **Step 1: Write the failing checks:**

  | Label | Assertion |
  |---|---|
  | `tu_new_file:` | no file: it holds exactly `- [ ] <line>\n` |
  | `tu_before_notes:` | a file of two task lines, a blank line and `## Note A\n\nbody\n`: the new line follows the second task line; a note item's section is appended at the end |
  | `tu_open_repeat:` | the same line open in the file: skipped, and `SKIP — already exists` printed; the same line ticked (`- [x] …`): written |
  | `tu_per_item_folder:` | two items in two Epic folders: each in its own file; `unit_folder` beside an item `folder`: exit 2 |
  | `tu_withdraw:` | an open line: `- [x] <line> — withdrawn: A-1/[DD#2]`; a ticked or absent line: in `not_found`, the file unchanged |
  | `tu_report_only:` | no folder: the `No resolved folder` line with N; `misrooted`: the `SPECS_PATH is misplaced` line; nothing written |
  | `tu_empty:` | `items: []`: nothing written or printed; `rec["tail"]["followups"]` set |
  | `tu_written_line:` | two files written: one line, `1 follow-up(s) written to <a>; 2 follow-up(s) written to <b>` |
  | `tu_crlf:` | a file with CRLF ends: the line inserted with CRLF, the rest byte-identical |
  | `tu_bounded:` | every path written is classified `artifact` |

- [ ] **Step 2:** Run the group. Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4:** Run the group. Expected: PASS.
- [ ] **Step 5: Mutants:**
  - `tu_open_repeat`: ticked lines counted as repeats too; `fails` `tu_open_repeat:`;
  - `tu_before_notes`: the line appended at the end; `fails` `tu_before_notes:`.

  Prove each.
- [ ] **Step 6:** Update the docstring and the rules file. Run the gates. Commit: `feat(tail-g1): tail followups — placement, open-line repeat, withdrawal`.

### Task 9: cost I — the transcript, labels, entry, ladder and checkpoint

**Files:** Modify `specs_git_tail.py` (`_cost`, `resolve_transcript`, `labels`, `render_cost_entry`, `COST_LABELS`), `specs_git_lines.py` (the `cost.` templates), the selftest (`scenarios_tail_cost`), the mutants file, the rules file and the docstring.

**Interfaces:**
- Consumes Task 6.
- Produces:
  - `resolve_transcript(cwd: str, home: str, invocation: dict) -> dict | None`. It returns `{"main", "session_id", "sid8", "subagents"}` (`cost-emission` §1):
    - the cwd slug, with every character outside `[A-Za-z0-9]` written `-`, else the project directory whose transcripts' `cwd` equals the absolute cwd;
    - among `*.jsonl` there, the file whose newest record invoking `invocation` has the newest `timestamp`.

    A record invokes it where it is either of two things:
    - a `user` record whose text opens with session-cost.py's `MARKER_OPEN` or `MARKER_MSG`, names `/<invocation.skill>`, and holds `<command-args>` equal, stripped, to `invocation.args` stripped;
    - an `assistant` `tool_use` named `Skill` whose `input.skill` equals `invocation.skill` and whose `input.args` matches, stripped.

    Load `session-cost.py` as a module through the host to read its marker constants, and do not copy them.
  - `COST_LABELS: dict[str, tuple[str, str] | None]`: `cost-emission` §7's table, with `None` for an `inferred` row.
  - `labels(row: str, phase: str, role: str, data: dict, specs: str, host) -> tuple[str, str]`. It applies §7: a fixed pair as passed, or an `inferred` row by its inference:
    - `/release-notes`: any `specification.md` or `design.md` under the PRD dir;
    - `/frames`: the carrier's kind of `folder`;
    - `/conformance`: `level`;
    - `/scan`: `run_role`;
    - the four feedback commands and `/diagnose-session`: `target_command`, one level only, with the `n/a` cases.
  - `render_cost_entry(fields: dict, models: list) -> str`. The entry exactly as §6's example lays it out:
    - `epic:` only where an Epic key is in scope;
    - `cost_statusline_usd:` only where not null;
    - `compactions:` only where above 0;
    - each model row `- {model: …, cost_usd: …, input_tokens: …, output_tokens: …, cache_read_tokens: …, cache_write_tokens: …[, modifiers: […]][, note: …]}`, keys in that order and `null` for a null cost.
- Input, besides the common keys:
  - `invocation` (`{"skill", "args"}`, required);
  - `entry_command` (the entry's `command:`; default the `--command`, e.g. `/document (keyed mode)`);
  - `phase` and `role` (required: a §7 pair, or `inferred`);
  - `target_command` and `run_role` (optional);
  - `report_only` (bool, §11);
  - `docs_repo_slug` and `repo_slug`.
- Output fields: `path`, `tier` (`prd`, `documentation`, `security`, `pending` or `report-only`), `entry` (its text), `measured` (bool), `checkpoint` (`written` or `not-advanced`), and `pending` (on a keyed tier-1 run, each pending file `{"file", "date", "session", "commands", "total", "preselected"}`; `[]` otherwise).

**Rules** (`cost-emission` §1–§3, §6–§9, §11 steps 1–8, without claims; Task 10 adds them):
- **No transcript** → print the `cost not measured — no transcript under ~/.claude/projects/<cwd-slug>/ holds this run's invocation` line. Write nothing, advance no checkpoint, and return `measured` false.
- **Measure.** Run `python3 <host.here>/session-cost.py` with:
  - `--transcript`, `--subagents-dir`;
  - `--prices`, `cost-emission` §4's table: the first readable file of `$DEV_WORKFLOWS_COST_PRICES` and `<host.here>/../references/cost-prices.yaml`;
  - `--checkpoint ~/.claude/dev-workflows/cost-state/<session_id>.json`;
  - `--snapshot ~/.claude/dev-workflows/cost-snapshots/<session_id>.json`;
  - `--now-ts <UTC now>`.

  It runs as a subprocess with a 120 s timeout. A failure is `error` set, exit 0.
- **The entry.** `prd:` is the PRD dir's carrier key (`host.carrier`), or `n/a`, and `epic:` the `key` where `level` is `epic`. The id follows PD12.
- **The ladder** (§8):
  - report-only, where the record or the input says so, or `report_only` is true;
  - tier 1: `<PRD-dir>/dev-workflows/cost/<sid8>.md`;
  - documentation: as in Task 7, under `cost/<sid8>.md`;
  - security: as in Task 7, under `cost/<sid8>.md`, and report-only where `/scan` has no `repo_slug`;
  - pending: `dev-workflows-cost/pending-<date>-<sid8>.md`, with `prd: n/a`.

  A new file opens with `type: dev-workflows-cost`, `prd`, `session: <sid8>`. A failed write drops to the next tier.
- **The §6.1 warning** (`cost.` template, three lines) prints where an unpriced model has the largest token total, in every tier.
- **The checkpoint** is written with `new_checkpoint` in every tier once measured (§3, §11 step 7), through `_write_local`.

- [ ] **Step 1: Write the failing checks.** Fixture transcripts go under the temporary `HOME`'s `.claude/projects/<slug>/`, two sessions' files, the invocation typed and through the Skill tool.

  | Label | Assertion |
  |---|---|
  | `tc_transcript_typed:` / `tc_transcript_skill:` | the file holding the typed envelope, either order, or the `Skill` `tool_use`, with equal args, is resolved |
  | `tc_transcript_newest:` | two files both holding the invocation: the one whose record is newer, not the newer file |
  | `tc_transcript_quoted:` | an envelope quoted inside prose is not an invocation |
  | `tc_transcript_none:` | no file holds it: the `cost not measured` line; no checkpoint file; nothing written |
  | `tc_labels_table:` | `COST_LABELS` equals §7's table parsed from `cost-emission.md`'s `\| \`/x\` \| phase \| role \|` rows |
  | `tc_infer:` | one check per branch of each inference above, the `/release-notes` keyless target and the `/frames` refused branch included |
  | `tc_entry_render:` | `render_cost_entry` on a fixture equals a literal text: one row with `modifiers`, one null row with `note`, statusline absent, compactions 0 absent |
  | `tc_dominance:` | an unpriced model with the most tokens: the three warning lines in `print` |
  | `tc_tier1:` / `tc_docs:` / `tc_security:` / `tc_pending:` | each path and frontmatter; `/scan` keyless without `repo_slug` is report-only |
  | `tc_report_only:` | `report_only: true`, then `misrooted`, then `--specs ""`: nothing in the repository; the checkpoint written all the same |
  | `tc_checkpoint_always:` | the checkpoint file equals `new_checkpoint` after a tier-1 run, and after a report-only one |
  | `tc_pending_listed:` | a keyed run with two pending files, one of this `<sid8>` and one charged to `plugin-feedback`: both listed, the first `preselected` true and the second false |
  | `tc_write_fails:` | the PRD dir's `dev-workflows` made a file: the entry goes to pending |
  | `tc_bounded:` | every path written is classified `artifact` |

- [ ] **Step 2:** Run the group. Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4:** Run `--group tail_cost --group tail`. Expected: PASS. Run `python3 plugins/workflows-core/scripts/session-cost.py --selftest`. Expected: it passes, unchanged.
- [ ] **Step 5: Mutants:**
  - `tc_checkpoint_always`: the checkpoint write skipped on report-only; `fails` `tc_checkpoint_always:`;
  - `tc_infer_conformance`: `epic` mapped to `pe`; `fails` `tc_infer:`, carried as far into the message as tells the `/conformance` branch apart.

  Prove each.
- [ ] **Step 6:** Update the docstring and the rules file. Run the gates. Commit: `feat(tail-g1): tail cost — transcript, labels, entry, ladder, checkpoint`.

### Task 10: cost II — the deferred record, its replay, `skip-cost` and relocation

**Files:** Modify `specs_git_tail.py` (`_cost`'s claims, `_cost_defer`, `_skip_cost`, `_cost_relocate`), `specs_git_lines.py` (the `cost.` and `flags.` templates), the selftest (`scenarios_tail_cost`), the mutants file, the rules file and the docstring.

**Interfaces:**
- Consumes Task 9's `resolve_transcript`, `labels` and `render_cost_entry`, and the ladder.
- `cost-defer` input:
  - `invocation`;
  - `plugin` (the ceding command's plugin name);
  - `target_command`, `key`, `epic`, `folder`, `level`, `source`, `plugin_version`;
  - `skip` (bool).

  It appends `{"command", "plugin", "phase": "inferred", "role": "inferred", "target_command", "key", "epic", "folder", "level", "source", "plugin_version", "ceded_at": <UTC now>, "skip"}` to `~/.claude/dev-workflows/cost-state/deferred-<session_id>.json`, creating `[record]` where absent. An existing file that does not parse as a list is never written: `error` set, the file untouched. It records the member `cost`.
- `skip-cost` takes no input but `invocation` (`run-flags` §5). It:
  - resolves the transcript;
  - runs `session-cost.py … --advance-only`;
  - prints `cost attribution for <command> dropped (--skip-costs)` once per deferred record, and deletes the file;
  - for an unreadable file, prints `deferred cost records unreadable — dropped (--skip-costs)` once and deletes it where it can;
  - with no transcript, prints `cost checkpoint not advanced — no transcript holds this run's invocation` and still drops the deferred records;
  - writes nothing into `$SPECS_PATH`;
  - records `cost`.
- `cost` with a deferred file:
  - one `--claim <record command>` per record, oldest first;
  - per matched claim without `skip: true`, an entry built from its segment and the record's own `command`, `plugin_version`, `key`, `epic`, `folder`, `level` and `source`, its labels by `labels()` on its `target_command`, its `date` and id from `ceded_at`, and its target through the ladder from the record's own fields. A record without `folder` goes to pending (PD6).
  - `skip: true` → no entry;
  - `unmatched_claims` → field `unmatched`, no entry;
  - `cost_statusline_usd` omitted where any claim matched (§13.4);
  - the deferred file deleted after the checkpoint write.

  An unreadable deferred file → no claims, the file left in place, field `deferred_unreadable` true.
- `cost-relocate` input: `{"files": [<pending file paths the user chose>], "folder", "level", "key"}`. For each file, the entries are appended into `<PRD-dir>/dev-workflows/cost/<the file's sid8>.md` (frontmatter on creation, its `prd` the PRD dir's carrier key), and the pending file is then deleted through `_write_entry`. A failed append leaves the pending file. It records no member.

- [ ] **Step 1: Write the failing checks:**

  | Label | Assertion |
  |---|---|
  | `tc_defer_append:` | two `cost-defer` calls: the file is a two-element list, in order, each with `folder` and `level` |
  | `tc_defer_unreadable:` | the file holds `{"x": 1}`: `cost-defer` returns `error`, the file byte-identical; `tail cost` measures, `deferred_unreadable` true, the file still there |
  | `tc_replay_matched:` | a deferred `/prompt-grill-me` record on target `/specify`, then a `/design` run: two entries, the replayed one `phase: specification`, `role: pe`, `date` `ceded_at`, the record's `plugin_version`; no `cost_statusline_usd`; the deferred file gone |
  | `tc_replay_skip:` | `skip: true`: no replayed entry; this run's remainder excludes the segment (its `cost_computed_usd` below the unsplit figure) |
  | `tc_replay_unmatched:` | a record whose command never ran: `unmatched` names it; no replayed entry; the file deleted |
  | `tc_replay_no_folder:` | a record without `folder`: its entry is in the pending file |
  | `tc_skip_cost:` | the checkpoint advanced; the drop line once per record; the file deleted; `git status` of the repository clean; `rec["tail"]["cost"]` set |
  | `tc_skip_unreadable:` / `tc_skip_no_transcript:` | the one unreadable line, then the file gone; the `not advanced` line |
  | `tc_relocate:` | two chosen pending files: their entries appended to the PRD dir's cost files and the pending files deleted; an unchosen one untouched; a target made unwritable: that pending file kept |

- [ ] **Step 2:** Run the group. Expected: FAIL on the new checks.
- [ ] **Step 3: Implement.**
- [ ] **Step 4:** Run the group. Expected: PASS.
- [ ] **Step 5: Mutants:**
  - `tc_replay_skip`: `skip` ignored; `fails` `tc_replay_skip:`;
  - `tc_defer_unreadable`: an unreadable file overwritten with `[record]`; `fails` `tc_defer_unreadable:`.

  Prove each.
- [ ] **Step 6:** Update the docstring and the rules file. Run the gates. Commit: `feat(tail-g1): tail cost-defer, the replay, skip-cost and relocation`.

### Task 11: the resume pointer

**Files:** Modify `specs_git_tail.py` (`_resume`), `specs_git_lines.py` (the `rp.` template), the selftest (`scenarios_tail_resume`), the mutants file, the rules file and the docstring. `session-hygiene.md` is read, never edited.

**Interfaces:**
- Consumes Task 6.
- Input, besides the common keys: `body` (the pointer's whole text, composed by the run by `session-hygiene` §1).
- Output fields: `path` (or `null`) and `written` (bool).

**Rules** (`session-hygiene` §1's *Location*):
- report-only (misrooted) → not written;
- the PRD dir exists → `<PRD-dir>/dev-workflows/resume.md`, `replace` mode, its body run through `host.redact_text` whole, then a line diff naming each line changed or removed in `redacted_lines` (PD14, amended), a final newline added where missing;
- no PRD dir → skipped, nothing printed;
- `$SPECS_PATH` unset or not writable → `⚠ could not persist a resume pointer — set $SPECS_PATH` (`rp.` template).

- [ ] **Step 1: Write the failing checks:**

  | Label | Assertion |
  |---|---|
  | `tr_write:` | an existing pointer: replaced whole by the new body; an Epic folder: written in the parent's `dev-workflows/` |
  | `tr_redact:` | a body holding `https://u:tok@example.invalid/r.git`: the file holds `redact_text`'s form, and no `tok` |
  | `tr_no_folder:` | `folder` null: nothing written; `print == []` |
  | `tr_unwritable:` | `--specs ""`: the `could not persist` line |
  | `tr_misrooted:` | a misrooted record: nothing written |
  | `tr_bounded:` | the path is classified `artifact` |

- [ ] **Step 2:** Run the group. Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4:** Run the group. Expected: PASS.
- [ ] **Step 5: Mutant** `tr_redact`: the body written unredacted; `fails` `tr_redact:`. Prove it.
- [ ] **Step 6:** Update the docstring and the rules file. Run the gates. Commit: `feat(tail-g1): tail resume — the pointer written whole, origin URLs redacted`.

### Task 12: `end --profile`

**Files:**
- Modify `specs-git.py`: `end()` gains `profile=None`; the parser gains `--profile`; the docstring.
- Modify `specs_git_lines.py`: `T` gains `end.tail-missing`.
- Modify `plugins/workflows-core/references/specs-repo-git.md` §6: one new paragraph after the paragraph *A file count is singular at one.*
- Modify the selftest (`scenarios_tail_end`), the mutants file and the rules file.

**Interfaces:**
- Consumes `missing()`, `PROFILES` and `SCRIPTED` (Task 6).
- `end(…, profile=None)`.
  - An unknown `--profile` is a usage error, before any write.
  - The check runs only where `profile` is given, `--started` is given, the record found was made by the script's start (`started_by_script`), and neither `--no-preflight` nor `--superseded` is given; `--resume` checks as a first call does (Ruling T12-3).
  - It loads the tail module only where `--profile` is given, so a copy without it runs every primitive and every end without `--profile`.
  - It appends one `end.tail-missing` line per missing member, in profile order, to `run["tail_pre"]`, which `_pre()` prints after `run["pre"]` and before the `Specs repo:` line on every path that prints a line (`_stop`, `finish_end`, `_push_step`, `_midrun_kept` and the error path), and alone on the silent no-op (Ruling T12-1).
  - The JSON gains `tail_missing` (a list, `[]` where unchecked).
- The template, added to `specs-repo-git` §6 inside this paragraph (its gating sentence per Ruling T12-2):

  > **A member the stop's tail profile runs, and the run never called.** Where `end` is given the stop's profile (`--profile`), it prints, before the `Specs repo:` line, one line for each member that profile runs, that the script runs for this command, and that the run made no call for: `NOTE: tail member <member> did not run — the <profile> tail runs it, and this run made no call for it.` It is never fatal. Save on an end with `--no-preflight` or `--superseded`, or without the `--started` of a start the script made, which checks no profile and says nothing about it, every end prints these lines, an end with `--resume` included, and on the silent no-op they are the only lines it prints. A call that failed still counts as made, and an end run by hand prints none.

- [ ] **Step 1: Write the failing checks.** These are in-process `end()` calls on a repository with a start record. `SCRIPTED` is patched through `_load_module("specs_git_tail").SCRIPTED` and restored in a `finally`.

  | Label | Assertion |
  |---|---|
  | `te_names_missing:` | `SCRIPTED["/te-x"] = {"maintenance", "feedback", "cost"}`; the record's `tail` holds `maintenance` and `cost`; `profile="full"`: `tail_missing == ["feedback"]`; the `NOTE: tail member feedback did not run — the full tail runs it, and this run made no call for it.` line comes before the `Specs repo:` line in `print` |
  | `te_attempt_counts:` | `feedback` recorded `failed`: not named |
  | `te_unscripted:` | `feedback` absent from `SCRIPTED`: not named |
  | `te_quiet:` | no `profile`; `no_preflight`; no `started`; `superseded`; a record no start of the script made; a `--started` naming no record: `tail_missing == []`, and no `NOTE: tail member` line |
  | `te_resume:`, `te_silent:`, `te_commit:`, `te_misrooted:`, `te_error_path:` | (review round 1) `--resume` names the missing member; the silent no-op prints the NOTE lines alone; `commit` is never named; the NOTE precedes the misrooted row and the error path's NOT FINISHED line |
  | `te_order:` | two missing members: their lines in profile order |
  | `te_unknown_profile:` | the CLI's `--profile bogus` exits 2 with a usage line, and the record is unchanged |
  | `te_pinned:` | `lines.pins(...)` over the edited reference finds `end.tail-missing` (covered by `l_pins_all`; this check asserts the id is in `T`) |

- [ ] **Step 2:** Run the group. Expected: FAIL.
- [ ] **Step 3: Implement.** Write the §6 paragraph word for word as above.
- [ ] **Step 4:** Run `--group tail_end --group end --group lines --group skill`. Expected: PASS.
- [ ] **Step 5: Mutant** `te_names_missing`: the "made no call" test inverted; `fails` `te_names_missing:`. Prove it.
- [ ] **Step 6: The claim sweep.**
  - Run it over refinement 4's scope for the subject "what `end` prints": `specs-repo-git` §6's lists of what follows the outcome line, and the skill's *End* paragraph, which reads `Its print is any line that comes before the run's Specs repo: line`. Adjust none that stays true. The skill is batch 2's, and its sentence already admits a line before the outcome line.
  - Count `NOTE: tail member` before (0) and after (1 in `specs-repo-git.md`, 1 in `specs_git_lines.py`).
- [ ] **Step 7:** Update the docstring and the rules file. Run the gates. Commit: `feat(tail-g1): end --profile names a scripted member the run never called`.

### Task 13: release

**Files:** `plugins/workflows-core/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` (the `workflows-core` entry's `version`), `plugins/workflows-core/CHANGELOG.md`, `docs/superpowers/to-fix.md` (the TAIL-G1 entry only).

- [ ] **Step 1: Merge** `origin/main` into the branch: `git fetch origin && git merge origin/main`, never a rebase. Resolve conflicts keeping both sides' meaning. LB10 may have released `workflows-core` and `product-workflows` meanwhile.
- [ ] **Step 2: The version** (PD17). Read `plugins/workflows-core/.claude-plugin/plugin.json` as merged, and take the next minor: `X.Y.Z` → `X.(Y+1).0`. Write it in both manifests (finding F4: not 1.109.15).
- [ ] **Step 3: The CHANGELOG.**
  - Add a dated section at the top (`## [<version>] — <YYYY-MM-DD>`), opening with **What changes for you**: nothing a run does yet. `specs-git.py` gains `tail` calls and `end --profile`, which no command calls until batch 2.
  - Then `### Added`:
    - the module and its calls;
    - the record's `tail` field;
    - `specs-repo-git` §6's `NOTE:` line;
    - the census's path.
- [ ] **Step 4:** Add one line to TAIL-G1's entry in `docs/superpowers/to-fix.md`, naming batch 1's commit range and the census. Touch no other entry.
- [ ] **Step 5: The full gates.** Run every `run:` step of `.github/workflows/validate-catalog.yml`, in order, as one `&&` chain ending `; echo "EXIT=$?"`. Expected: `EXIT=0`. Then run every mutant this batch added: `python3 scripts/selftests/mutants.py --only tl_env_changed --only tl_no_started --only tf_dedupe_auto --only tf_epic_parent --only tu_open_repeat --only tu_before_notes --only tc_checkpoint_always --only tc_infer_conformance --only tc_replay_skip --only tc_defer_unreadable --only tr_redact --only te_names_missing`. Expected: twelve `killed` lines, and exit 0.
- [ ] **Step 6:** Commit: `release: workflows-core <version> — TAIL-G1 batch 1, the tail's script core`.

### Task 14: verification record (after the final review's fix wave)

**Files:** Create `docs/superpowers/verification/<YYYY-MM-DD>-tail-g1-batch1.md`, modelled on `docs/superpowers/verification/2026-12-08-doc-d-g1-to-fix-batch1.md`.

- [ ] **Step 1:** Write it last, on the final tree, re-deriving every value (`CLAUDE.md`, *A sub-project's verification record is written last*):
  - **§10's batch 1 criteria**, each with its evidence:
    - every stop mapped, from the census's cross-checks, re-run;
    - each member's write tested, from the check labels per group;
    - a mutant per group, from the twelve `killed` lines;
    - CI green, from the run's URL.
  - **The Review Focus lines**, each mapped to its check.
  - **The gates**, each with the command that produced it.
  - **What batch 1 does not show**: no live run uses the calls until batch 2 routes them.
- [ ] **Step 2:** Commit: `docs: verification record for TAIL-G1 batch 1`.

---

## Not in this plan

- **Batch 2 — the skill's entry points, the loader's routing, and the references as contracts** (§6.5, §7 item 2). It waits on three things:
  - **The DOC-D-G1 session's word, or the maintainer's**, on routing that switches `docs-workflows`' commands at runtime without editing their files (§8).
  - **The release of `session-hygiene.md` and `reference-parts/session-hygiene/`** before `session-hygiene resume-pointer` is routed (§7 item 2, §8).
  - **This batch's census**, from which batch 2 fills `SCRIPTED` for the routed members.

  Batch 2 also takes:
  - the run-folder guards (PD9);
  - the contracts' text for every outcome this batch returns only as a JSON field (PD8);
  - the decisions on findings F2, F3 and F5.
- **Batches 3 onward — slimming, one plugin family per batch** (§6.5, §7 item 3). Each command's tail phases and *Ending early* paragraph become a profile name and member calls, and maintenance joins `SCRIPTED` per command (§6.6). Each waits on batch 2. `docs-workflows` comes last, after its files are released (§8).
- **MIDRUN-LATEWRITE** (§3, §6.7) waits for the live test.
