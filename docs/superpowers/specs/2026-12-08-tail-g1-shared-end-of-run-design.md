# TAIL-G1 — the end-of-run sequence, shared

`docs/superpowers/to-fix.md`'s TAIL-G1. It is the track after GIT-G1, and reuses that track's skill and script (`docs/superpowers/specs/2026-11-08-git-g1-shared-specs-git-design.md` §2, §5.3). The maintainer approved designing and building it on 2026-12-08, and approved this design, with batch 2's question to the DOC-D-G1 session, on 2026-12-09.

## 1. Intent

Every command ends with the same members, in the same order:

1. session maintenance (`workflows-core:impl-maintenance`, or `defect-reporter` under `--skip-feedback`);
2. feedback;
3. follow-ups;
4. the cost entry;
5. the resume pointer;
6. the specs-repository commit.

Each command carries its own prose wrapper around them: 2 KB to 29 KB of tail per command, across 32 to 38 commands. Each copy can drift, and copies have been dropped: four live runs dropped lines that rested on the run remembering (LC31). B73 fixed one such gap, a command that never took D28's guard.

TAIL-G1 makes the tail one shared thing. A command names its stop's **tail profile**, calls each member in order, and passes only what it alone has: its report, its follow-up items, its cost labels, the pointer's content. The script makes the writes.

The commit is already scripted: `specs-git.py end`, through the `workflows-core:specs-git` skill.

## 2. What was measured

Measured on `main` at `814930bce`; the research notes, each figure with its line, are the lead's.

- **Who makes each tail write today.**
  - The run's own Write calls make most of them: feedback (`feedback-emission`), follow-ups (`followup-emission`), the cost entry and its checkpoint (`cost-emission` §11 steps 6–7; `session-cost.py` only measures, `session-cost.py:10-12`), and the resume pointer (`session-hygiene` §1).
  - Scripts write only `register.py`'s register in `/scan`, `lineage.py accept`'s `accepted:` field, and `specs-git.py end`'s commit.
- **Counts, by `grep -lF <pattern> plugins/*/commands/*.md`:**

  | Member | Commands |
  |---|---|
  | maintenance | 32 |
  | `defect-reporter` | 32 |
  | `emit-auto` | 32 |
  | follow-ups | 15 |
  | `emit-cost` | 32 |
  | `skip-cost` | 32 |
  | resume pointer | 27 |
  | `close-run` | 9 |
  | the commit | 38 |

- **Tail profiles exist only as prose.** The parent design named six (§5.3). Part 2a deferred them, and Part 3's L2 merged them into its wrapper-slimming batches. `specs-repo-git` §4 states the refusal tail's rules in prose (~738–795), and `end` takes no profile.
- **What varies per command:**
  - where its report goes;
  - its maintenance handoff;
  - where its follow-up items come from;
  - its cost labels;
  - its commit key;
  - its own actions between members: `close-run` in nine commands, `/implement`'s `run-state.py remove`, `/document`'s handoff between feedback and follow-ups, `/scan`'s proposals and its settle line.

  The canonical order holds everywhere but the cede exception (`/prompt-brainstorm`, `/prompt-grill-me`, `/brd-split`'s *Ground now*).
- **The run folder.** D28 guards five tail steps as effects, four of them in the shared references and the maintenance step in each command (`run-folder.md:117`).
- **Overlap with GIT-G1 Part 3.**
  - Batch 2 (the scripted handoff and gates) edits, among the commands, only `/brd-package` and `architecture-promotion.md` §11.2. It shares with TAIL-G1 `skills/specs-git/SKILL.md`, `specs-git.py` (its start and `_open_run`, against TAIL-G1's end), `specs_git_state.py`'s fields, `specs_git_lines.py` and `specs-repo-git` §4.
  - Part 3's slimming batches edit every command's tail. That overlap is why P5 put TAIL-G1 last.

## 3. Decisions already made

- **TAIL-G1 is built now, before Part 3's batch 2** (the maintainer, 2026-12-08). This reverses Part 3's P5 order.
  - TAIL-G1 rewrites each command's tail and *Ending early* paragraph in one pass.
  - Part 3's slimming batches then slim the start, handoff and gate wrappers only, and leave the tail alone.
  - Part 3's batch 2 is planned on TAIL-G1's changes to the shared files.
- **MIDRUN-LATEWRITE waits for the live test** (the maintainer, 2026-12-08). Its record of what each run wrote rests on the run record's identity, which Part 3's P2 left unchanged until the live test decides whether to rewrite it. TAIL-G1 builds the seam (§6.7) and records nothing per entry.

## 4. Goals, non-goals, anti-goals

- **Goal.** One definition of each tail profile and of the member order. A command's tail shrinks to its member calls, its own actions between them, and its own inputs.
- **Goal.** The script makes every tail write to the specs repository, so that a later change can record which run made each (§6.7). It makes every write that goes through `feedback-emission` and `cost-emission` too, the tail's or not (§6.3). Otherwise the feedback ladder, its de-duplication and its redaction would live twice, once in the script and once in prose for the other entry points, which this repository's own rule calls a defect. And the logging commands are MIDRUN-LATEWRITE's main remaining population (Part 3 §6).
- **Goal.** `end` reports a member that the stop's profile required and that did not run. It is never fatal; a `NOTE:` names the member. A dropped member becomes visible.
- **Non-goal.** MIDRUN-LATEWRITE's record, and anything that changes the run record's identity (Part 3's P2).
- **Non-goal.** The handoff and the gates, which are Part 3's.
- **Non-goal.** The other bookkeeping files a run writes with its own `Write` calls: `implementation.md`, `_security.md`, `pr-draft.md` and the `*-implementation-gaps.md` draft. MIDRUN-LATEWRITE brings them under the script when it is built, on the seam this design leaves.
- **Anti-goal.** Moving judgment into the script. Several decisions stay with the run:
  - what the maintenance report says;
  - which feedback entries it yields;
  - which follow-ups to offer, and the user's answer to §7's preview;
  - what the pointer carries forward;
  - the cost labels.

  A script that guessed these would write plausible wrong records.
- **Anti-goal.** A tail failure that stops a run. Every member reports its failure and the run goes on, as `commit-artifacts` does today.

## 5. Approaches

- **A. The script makes the writes; the members are called one by one through the `specs-git` skill (chosen, the lead's call, stated to the maintainer).** Mechanical work moves into the script: target paths, de-duplication, entry formats, the checkpoint, the replay of a deferred claim, the environment check before a write, and the completeness check at `end`. It gives MIDRUN-LATEWRITE its home. It stops resting on the run remembering.
- **B. One file of shared prose, with the runs still writing.** It is cheaper. But it leaves every write resting on the run remembering, and gives MIDRUN-LATEWRITE nothing to build on.
- **C. One `tail` call doing every member at once.** It cannot work. Maintenance is an agent dispatch, follow-ups ask the user a question, and commands run their own actions between members.

## 6. The design

### 6.1 Where it lives

- **The code.** A module `plugins/workflows-core/scripts/specs_git_tail.py`, beside `specs_git_state.py` and `specs_git_lines.py`. `specs-git.py` gains `tail <member>` subcommands, and the `specs-git` skill gains their entry points.
- **One record.** The tail shares the run's state record (`specs_git_state.py`): `start` opens it, each member call records that it ran, and `end` reads it. No new record outside the repository, and no copied script: every plugin reaches it through the skill, as it reaches `end` today.
- **Tests.** The selftest and its mutants live where `.claude/rules/specs-git-selftest.md` says, with tail scenario groups of their own.

### 6.2 Profiles

- **A census comes first.** Batch 1 takes a census of every stop of every command and the members each runs, read from each command's *Ending early* paragraph and its tail phases.
- **The smallest covering set.** The census fixes the smallest set of profiles that covers every stop.
  - The starting candidates are the parent design's six, narrowed by what the research found in use: `full`; `no-resume` (`/prd-ground`'s Phase 3, 5 and 7 stops); `refusal` (`specs-repo-git` §4's refusal tail); `commit-only`; and `none` (the four no-tail cases).
  - The cede exception stays as it is: the commit runs before the cede.
- **One definition.** Each profile names its members in order. It is defined once in the script's table and stated in the skill's text. `specs-repo-git` §4's refusal-tail prose becomes a citation of it.

### 6.3 The members: what the run keeps, what the script does

| Member | The run keeps | The script does |
|---|---|---|
| Maintenance | The agent dispatch and its handoff facts. | Nothing; it cannot dispatch. But the guard (effect `tail-maintenance`, the report `put` to `scratch/tail-maintenance/report.md`, its `started` and `done` handling) is written once in the skill's text, and each command passes its handoff facts. That retires the per-command copies of D28's guard. B73's gap could not recur. |
| Feedback: every `feedback-emission` entry point (`emit-auto`, `emit-bugs`, and also `emit-block` mid-run, `emit-prompt` and `emit-manual` in the logging commands) | Composing the entries from the report, by `feedback-emission`'s rules. | Resolving the target path (PRD folder, documentation, security, keyless), de-duplicating by `id`, appending. |
| Follow-ups | Choosing the items, and asking `followup-emission` §7's preview. | Appending the approved lines to the right `follow-ups.md`, and the in-place edit `/conformance` makes. |
| Cost: every `cost-emission` entry point, the §13.1 deferred record `/prompt-brainstorm` and `/prompt-grill-me` write included | The labels (`command`, `phase`, `role`, `target_command`, `run_role`). | Running `session-cost.py`, assembling and appending the entry, writing the checkpoint, writing a deferred record and replaying it as a §13 claim. Under `--skip-costs`, `skip-cost`. |
| Resume pointer | Composing the body by `session-hygiene` §1's rules, its carry-forward checks included. | Writing `resume.md` whole, with the redaction that is mechanical (origin URLs through `redact-url`). |
| Commit | Nothing new. | `end`, as today, plus the profile check. |

- **The environment check on every member.** Each member call runs `session-hygiene` §7's environment check from the state record's `Environment:` line before it writes. It falls to report-only where the environment has changed, as every emitter does under `misrooted` today.
- **The run-folder guards.** Where the run keeps a folder, each member's `tail-*` effect bookkeeping is the script's, through `run-folder.py`. An exit 9 from it stops the run, as today.

### 6.4 What a command keeps

- One call per member, at its place in the profile's order.
- Its own actions between members, unchanged: `close-run`, `run-state.py remove`, `/document`'s handoff, `/scan`'s proposals and settle line.
- The inputs only it has.

The canonical order binds the members among themselves, and a command's own actions may sit between any two.

### 6.5 How callers switch

- **Every caller of a routed entry point switches at once, by routing**, as GIT-G1 Part 2a's D1 did. The `reference` loader sends every `feedback-emission` and `cost-emission` entry point, `followup-emission`, `run-flags skip-cost` and, once released, `session-hygiene resume-pointer` to the skill. So no command runs an entry point by script while another runs it by hand. Maintenance switches per command (§6.6).
- **The references become contracts the script follows.** They keep their rules, and keep their by-hand text for a run where the script cannot start, as `phase-handoff` does in Part 3's batch 2.
- **Slimming follows, one plugin family per batch.** Each command's tail phases and *Ending early* paragraph become profile names and member calls.

### 6.6 `end`'s profile check, while members switch at different times

- **It checks only the members the script can see for that command.** Members switch at different times:
  - the routed members in batch 2;
  - maintenance per command, in its slimming batch, since each command dispatches the agent itself and no loader call can route it;
  - the resume pointer once its files are released.

  The script keeps a table of which members are scripted for which command, growing batch by batch. `end` names a member only where three things hold: the stop's profile requires it, the table says it is scripted for this command, and the run made no call for it. Anything else would print a false `NOTE:` on every finished run.
- **A call that fails still counts as made.** A member call records its attempt before it does anything else. A call that then fails reports its own failure line, and `end` does not report it as missing too.
- **Maintenance joins the check through the skill's own step.** It has no write of its own. Once a command is slimmed, its maintenance step is the skill's guarded step: the effect, the report `put`, and a `tail maintenance` call recording that it ran.
- **A run with no state record.** Some stops take their tail before the preflight, so `end` runs with `--no-preflight`. And a session with `CLAUDE_CODE_SESSION_ID` unset never has a record.
  - These runs' members still write through the script.
  - Their environment check runs only where a printed `Environment:` line exists to compare against, as today.
  - `end` checks no profile for them, and says nothing about it.
  - No call infers which record it belongs to (Part 3's P2).
  - The cost if wrong: a dropped member on such a stop stays invisible. That is mostly the refusal tail, two members long.

### 6.7 The seam MIDRUN-LATEWRITE needs

Every tail write goes through one script function that knows the run (its record) and the entry it writes (path and entry id). MIDRUN-LATEWRITE then adds the per-entry record of who wrote what, and `_own_commits`' use of it. TAIL-G1 writes no such record.

## 7. Batches

Each batch runs the family's cycle: design questions, plan, plan review, build, final review, gates, pull request.

1. **The census and the script core.** The profile table; `specs_git_tail.py` with every member's mechanical work; the state-record fields a member's run needs; `end`'s profile check; selftest groups and mutants. No command changes.
2. **The skill's entry points, the loader's routing, and the references as contracts.** Every caller of a routed entry point switches at once. `session-hygiene`'s resume-pointer routing waits until its files are released to this track (§8). The routing switches `docs-workflows`' commands at runtime without editing their files, so batch 2 waits for the DOC-D-G1 session's word on that too (§8).
3. **Onward: slimming, one plugin family per batch.** `docs-workflows` comes last, after its files are released (§8).

## 8. Constraints

- **Files on another session's do-not-touch list.** `plugins/workflows-core/references/session-hygiene.md` with its `reference-parts/session-hygiene/`, and `plugins/docs-workflows/**`, belong to the DOC-D-G1 session's list. Neither is edited until that session or the maintainer releases them. The batches are ordered so that everything else lands first.
  - Batch 2's routing changes how `docs-workflows`' commands run without touching their files, while that session may still be verifying its own batches. So batch 2 also waits for that session's word, or the maintainer's, on that runtime switch.
  - Batch 1 touches neither.
- **Never fatal.**
- **The bounded write paths are unchanged.** The tail writes only paths `commit-artifacts` already stages (`specs-repo-git` §2.1).
- **These hold:**
  - the run-folder invariants;
  - report-only under `misrooted`;
  - `specs-repo-git` §8's session-branch mode;
  - the three run flags;
  - the cede exception.
- **Instruction-file budgets.**
  - `CLAUDE.md` is at 35,968 characters, against a 36,000 warning. Any row it gains is paid for by condensing it.
  - `.claude/rules/workflows-core-git.md` is at 19,763. The tail's authority goes in a rules file of its own, sharing that file's `paths:`.
- **Versions.** `workflows-core` takes 1.109.15 or later, unless B73's fix pass or another release takes it first. The other plugins bump as their commands change.

## 9. Left to the builder

- The profile set, after the census.
- The JSON shape of each member's input.
- How much of the pointer's redaction is mechanical.
- Whether the run-folder bookkeeping moves into the script in batch 1 or 2.
- How the selftest models a member's write.

## 10. Done when

- **Batch 1:** every stop of every command maps to one profile in the census; each member's write is tested in the selftest, with a mutant per scenario group; CI is green.
- **Batch 2:** every caller of a routed entry point runs it through the skill; `end` names a required, scripted member that did not run; the references state what the script guarantees.
- **Batches 3 onward:** each command's tail and *Ending early* paragraph, measured in bytes before and after.
- **Each batch:** a verification record written last, dated changelogs, and coupling bullets where the coupling file's own test calls for one.
