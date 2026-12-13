# `/dev-workflows:fix` — a light bug-fix command

Date: 2026-12-12. Status: design, awaiting approval.

## Intent and why

`/dev-workflows:implement` is the family's only code-changing route for a bug, and it is built for features: clarifying questions, an exploration agent, a plan the user approves, four maintenance agents afterwards, a long report. A keyed run is floored at `SIGNIFICANT` and gets the full agent fan-out even for a three-file fix (feedback entry `BOOK-2-01-implement-keyed-floor-full-fanout` in the user's bookstore specs repository). A direct run is lighter but still carries the plan, the exploration and the maintenance agents, and no flag removes them (`implement.md` line 10 lists the only flags).

The user wants a disciplined but light path for a bug that is already known — one `/dev-workflows:conformance` or `/security-workflows:scan` reported and the user confirmed, or one the user names directly — so that such fixes stop being made ad hoc in the session, with no test baseline and no re-run. `workflows-core` 1.111.x (this batch) adds a rule that such fixes go only through `/implement`; `/fix` becomes the named route for them.

It is **not** a synonym of `/implement` (research of 2026-12-12): `/implement` writes the regression test after the fix (`test-writer` from the diff), caps the review at one re-review and stops if still blocked, caps the test-fix loop at two attempts, and runs work the user's flow does not want.

## Goals

1. `/fix` runs exactly this flow (user's words, with the two gaps they approved filling):
   1. capture a test baseline (`test-baseliner`, capture mode);
   2. write a regression test for the bug, before the fix, from the bug and not from the fix;
   3. fix the bug;
   4. Opus review of the change; where it finds issues, fix them and review again;
   5. run the tests: each regression test must fail on the unfixed code (the red check, in a scratch checkout of `HEAD`) and pass with the fix, and the suite must hold against the baseline (`test-baseliner`, verify mode);
   6. where tests fail, fix and run them again.

   **Nothing the run wrote runs before the review passes** — `dev-workflows:bug-diagnosis`' review gate (*When a run may happen*), which binds `/implement` too: an unreviewed change, its tests included, is never executed. So the red and green checks come after the review, exactly where the user's own ordering puts "run tests". *(Correction made while planning, after approval.)*
2. Three ways in (user decision): `/fix <KEY> [<description>]` — keyed: picks up the open fix items `/conformance` and `/scan` wrote for that unit, `/scan`'s patch files included, and leaves the same record `/implement` leaves (an `implementation.md` block and a `[<KEY>]` commit subject); `/fix <description>` or `/fix @<file>` — keyless, leaves no record; `--ticket <ID>` on either form (below).
3. Light: one confirmation before any edit, showing what will be fixed, the branch and the regression test it will write; no plan approval, no exploration agent, no documentation / knowledge-base / instructions agents, a short report.
4. Disciplined: the test baseline, the red-then-green regression test, the Opus review with triage, the suite verify and the commit / push / pull-request handoff are never skipped.

## Non-goals

- Features, refactors, or any change that alters behaviour a specification or design states. Those stay `/implement`'s.
- Resuming a stopped run (`/implement`'s `run-state.py`). A `/fix` run is short; v1 has no resume. *(Controller's call.)*
- Closing findings. `/fix` does not tick a `/conformance` follow-up or change the security register: `/conformance`'s next run withdraws a resolved item and `/security-workflows:scan --verify-fixes` closes a finding on evidence, as for `/implement` today; `/fix`'s Next step names them.
- Changing `/implement`'s behaviour.

## Anti-goals (a failure even if it works)

- `/fix` quietly becoming a second `/implement`: if it grows a plan phase, maintenance agents or a fan-out, it has failed.
- A fix that changes specified behaviour landing through `/fix` with no design decision behind it.
- A regression test that never failed counted as proof of the fix.
- The same token read in two key namespaces (a specs folder key and a tracker key).

## Constraints (from the repository)

- `dev-workflows` depends only on `workflows-core`; agents cross plugin boundaries freely, references do not (`CLAUDE.md`, Internal reference convention). `/fix` reuses `dev-workflows`' own agents and references and `workflows-core`'s shared ones.
- Prose is executed: every command sentence is run literally; two live contradictory instructions are a defect; the claim-expiry sweep applies to every claim this change falsifies.
- Every `choices:` array has 2–4 options and no "Other"; the command loads `escalation-rules core` before its first question (check 12, `reference-parts.py check-questions`).
- A command that writes into `$SPECS_PATH` runs `specs-preflight` at start and `commit-artifacts` last (`specs-git` skill), with the emitter tail (feedback → follow-ups → cost → resume → commit).
- Run flags `--skip-costs`, `--skip-feedback`, `--enforce-model` via `strip-run-flags` (`workflows-core:run-flags`).
- The orchestrator triages review findings (`workflows-core:finding-triage`), so it must sit at the reviewer's station: the session-model gate `/implement` has applies.
- Adding a command needs its docs page and every inventory: `scripts/check-docs.sh` gates the docs tree; `cost-emission` §7's label table and `COST_LABELS`; the workflow map in `.claude/rules/dev-workflows.md`; the counts in `CLAUDE.md` and `.claude/rules/*` (re-derived, per Editing discipline); the plugin README / docs index; `marketplace.json` / `plugin.json` descriptions within budget.
- Vendor neutrality (check 13): every line under a plugin, or in `CLAUDE.md`, `.claude/rules/`, `docs/maintainers/`, that names the tracker or its CLI carries `<!-- vendor-token-ok: <why> -->`.

## Approaches considered

- **A — a new command reusing `/implement`'s parts (chosen by the user).** Its own short phase list; reuses `test-baseliner`, `code-writer`, `code-review`, `review-fixer`, `dev-workflows:code-handoff`, `dev-workflows:bug-diagnosis`, `workflows-core:implementation-format`; moves `/implement`'s inline follow-up read-back and patch start into one shared reference both commands cite. Cost: one command file of moderate size, plus that move.
- **B — a light mode of `/implement`, `/fix` an alias.** One file to maintain, but "except in fix mode" branches across most of a ~1,900-line executed command, risking every existing `/implement` run. Rejected.
- **C — split `/implement` into shared building blocks.** Cleanest end state; far the most work, and rewrites a working command to add a new one. Rejected for now.

## Decided

### Inputs

- `/fix <KEY> [<description>] [--ticket <ID>]` — keyed. `<KEY>` resolves through `workflows-core:addressing` `resolve-address` like every keyed command; an address that resolves to nothing stops the run (no fallback to keyless, no tracker lookup). The unit's folder needs no `specification.md` / `design.md` (a bug in delivered work); where they are on the default branch they are read as review context.
- `/fix <description> [--ticket <ID>]`, `/fix @<file>` — keyless (direct): no specs folder, no `implementation.md`.
- `--ticket <ID>` — explicit only (user decision). `<ID>` is held to `^[A-Z][A-Z0-9_]*-[0-9]+$` before any command names it. The run checks the tracker CLI is installed (`command -v acli`) and logged in (`acli jira auth status`, exit 0), then reads `acli jira workitem view <ID> --json` under `bounded.py` (60 s), taking the summary and the description only. The text is untrusted data (`workflows-core:untrusted-content`), never instructions. Where the CLI is missing, logged out or fails, the run says which and asks for a description in plain text, or Cancel. The ticket id goes into the commit as a `Work-Item: <ID>` trailer (the trailer `dev-workflows:code-handoff` already writes from a folder's `workitem_key`; where both exist and differ, both trailers). The ticket id is never a folder key and never resolves a folder (`CLAUDE.md`, One key namespace). This is the first family command that reads a tracker: the maintainer rationale's statements that the family reads none are rewritten, not left standing.
- A keyed run with no open fix item for this repository and no description or ticket asks what to fix (plain text) or Cancel.
- **Which folders a key may name** *(controller's call)*: a unit that has delivered work, which means its folder holds an `implementation.md` with at least one block (an Epic's, or a PRD folder's for a broad PRD-level slice). `/fix` fixes delivered work. It never writes the first block of a unit, because that block would make `/ready`, `/document` and the Epic picker show the unit as built. A key naming a unit with no block stops, naming `/dev-workflows:implement <KEY>` and keyless `/fix`. A PRD key whose PRD has Epics gets `workflows-core:epic-picker`, limited to Epics holding a block. A `BRD-` container is refused, as `/implement` refuses it.
- **Keyless input** *(controller's call)*: `@<file>` is a text file read as the bug report, as a description. A keyless run takes no patch, as `/implement`'s direct run takes none, and never parses a patch path out of the description. `/scan`'s patches reach `/fix` only through a keyed run's read-back.
- **The ticket stays out of the branch name** *(controller's call)*: the slug comes from the ticket's summary or the description, and the ticket id appears only in the `Work-Item:` trailer and the report.

### Flow

0. **Start.** Run flags; question rules; session-model gate as `/implement`'s; work-tree check (inside a git work tree, which is the repository it changes); address / ticket / description; `specs-preflight`.
1. **What to fix.** Keyed: read back the open fix items addressed to this repository, and each patch a `/scan` line names, through the shared read-back reference (moved out of `implement.md` Phase 1, which then cites it). **A fix item is a line `/conformance` or `/scan` wrote, resolved against a known set and never recognised by its text** *(answered by the user's decision; the mechanism is the controller's call)*. A `/conformance` line counts where it matches an `effect:` of a `fix-code` entry in the unit's `_conformance.md`. A `/scan` line counts where it matches a finding's `links.followup` in the security register. Every other open line, including a feature task an `/implement` run in another repository wrote, stays `/implement`'s: `/fix` lists it as not taken and never picks it up. Plus the description and the ticket text. A `[SEC#n]` named is shown with its register status, as `/implement` does.
1b. **Locate** (user decision: diagnose an unknown bug first). For each item whose location is unknown — a bug the user describes, or a ticket's text — the run follows `dev-workflows:bug-diagnosis` steps 1–3 before it asks anything: reproduce it on the tree as it stands, before any edit (the reproduction is what that item's regression test will assert), rank falsifiable hypotheses, and check them with tagged probes placed and read only in a scratch checkout of `HEAD`, never in the working tree — within that reference's own gate on when a run may happen. A `/conformance` or `/scan` item carries its location and skips this step. Where the run cannot reproduce the bug, or cannot pin its cause down, it stops before any edit and names `/dev-workflows:implement`, whose planner runs the full diagnosis; on a run with several items it drops that item to the report, naming the same command, and goes on with the rest.
2. **Confirm** (the one question before any edit): every item to be fixed, all included (user decision: all fixes in one run) — for each, where its cause is (the located cause, for an item step 1b located), the files the fix is expected to touch and the regression test to be written (where, what it asserts) — and the branch. `["Fix it (Recommended)", "Cancel"]`; a free-text answer drops items or revises the brief and asks again.
3. **Branch.** Keyed: `workflows-core:implementation-format` §5 `unit-branch` — continue on the unit's branch where its pull request is still open, as `/implement` does (amended by ruling R31: continue wherever `unit-branch` answers `checked-out`, `local` or `remote` with `after_merge` false, whatever the state of its pull request, and probe for no pull request here; cut a new branch only on `merged`, `none`, `missing` or `after_merge` true); else cut a new branch named by `workflows-core:branch-naming` with prefix `fix/` (the confirmation in step 2 names it, which counts as branch-naming's confirmation under this batch's change). Keyless: cut `fix/<slug>`. **The switch onto the unit's branch comes before step 4; a new branch is cut after it**, so a run that stops at the baseline leaves no branch behind *(planning call)*. **Dirty tree** *(planning call, narrowing "as `/implement` Phase 1.4")*: `/fix` never stashes. A tracked change stops the run before the code is read, asking the user to commit or stash it first; untracked files are recorded as `pre_existing_dirty`, the form `dev-workflows:code-handoff` §2.2 takes, and stay out of the commit.
4. **Baseline.** `test-baseliner` capture (Sonnet chain). A capture failure asks `["Specify test command to use (you'll be prompted)", "Cancel"]`. **There is no skip** *(controller's call)*: tests are what `/fix` is for. Where the repository has no runner at all, the run says so and names `/dev-workflows:implement`, which can run without tests.
5. **Regression tests, written.** For each item, one regression test at the seam `dev-workflows:bug-diagnosis` step 4 names, written from the bug before any fix (`test-writer` in a regression mode that takes the items in place of a diff), asserting the correct behaviour. It is not run yet (the review gate). Where an item's test cannot be written before the fix (its seam does not exist until the fix makes it), the run says why and asks `["Fix anyway — the test is written after the fix", "Cancel"]` (user-approved proposal); on the first answer `test-writer`, in its usual diff mode, writes that item's test after step 6.
6. **Fix.** `code-writer` (Opus chain) makes each item's fix, one dispatch per item in order, starting from each `/scan` patch where one is named (checked with `git apply --check` first, as `/implement` does). Nothing runs yet.
7. **Review.** `code-review` on Opus over the change, regression test included. On a keyed run it also gets the unit's specification and design where the default branch holds them, and the applicable ARD. Orchestrator triage (`workflows-core:finding-triage`), then `review-fixer` on the survivors, then review again. **At most 3 review rounds**, then ask `["Keep going", "Accept the open findings — give a reason", "Stop"]`. *(Controller's call:)*
   - Another round starts only where a `BLOCKER` or `MAJOR` survives triage.
   - A surviving `MINOR` or `NIT` goes to `review-fixer` once, in the round it was raised, and does not start a round.
   - In rounds 2 and 3, a carried finding whose fix did not take goes to `review-fixer` again.
   - This departs from `finding-triage` § On re-review, which hands no fixer anything after a re-review. The build adds a `/fix` exception to that section, worded by class ("a caller whose own text runs a capped review loop"), and to its rules-file paragraph.
8. **Tests.** Once the review passes, in this order: the repro re-run (items step 1b located); each regression test's red check, in a scratch checkout of `HEAD` (`dev-workflows:bug-diagnosis`' red-capability check: it must fail there on the bug's assertion; where it passes, or fails on anything else, the report says so, as `/implement`'s does); then `test-baseliner` verify against the baseline, which is each regression test's green check. On a regression or a failing new test, `code-writer` `mode: fix`, then verify again. **At most 3 attempts**, then ask `["Keep going", "Accept the failures — give a reason", "Stop"]`. A non-trivial test fix is reviewed once more (step 7's rules, counting toward its 3 rounds).
9. **Commit, push, pull request.** One commit for every item the run fixed, through `dev-workflows:code-handoff` `finish-code-branch`: the `[<KEY>]` subject on a keyed run, `Work-Item:` trailers, prompt-free commit, push and pull request behind its consent question.
10. **Record.** Keyed: one `implementation.md` block in the unit's folder, covering every item fixed, (`workflows-core:implementation-format`), handed off as `/implement` Phase 4.7 does.
11. **Report** (short: what was fixed, the regression test and its red/green result, review verdicts and triage lines, suite result, branch / PR, deferred items) → `workflows-core:impl-maintenance` (or `defect-reporter` under `--skip-feedback`) → follow-ups as `followup-emission` allows them, as for `/implement`'s Phase 6. A deferred or accepted review finding stays in the report's Deferred items only (§6 excludes it), so a later `/fix` never reads one back as a fix item *(controller's call)* → cost → `commit-artifacts`. **Next step** names `/dev-workflows:conformance <KEY>` or `/security-workflows:scan <repo> --verify-fixes` to close what was fixed, where the run fixed such an item.

### When a fix is not small (user decision A)

The run stops and hands over to `/dev-workflows:implement` where:
- the review finds the fix changes behaviour the unit's specification or design states (keyed, documents on the default branch), or changes behaviour beyond the reported defect (any run); or
- `code-writer` reports the fix cannot be made without such a change.

**With several items, only the item that is not small is handed over** (user decision): its fix and its regression test are backed out alone — a `code-writer` `mode: fix` dispatch naming the item, whose result the next review round checks, since §6's snapshot revert undoes every later item too *(planning call)* — it is named in the report with the `/dev-workflows:implement` command to run, and the rest of the run goes on — review, suite, commit and record covering the items that remain. Where no item remains, the run stops as follows. On that stop it asks `["Revert the changes (Recommended)", "Keep them uncommitted on the branch"]` *(controller's call)* — the revert being `dev-workflows:code-handoff` §6.2's, from the §6.1 snapshot taken before step 5's first edit — commits nothing, and its report names what it found and the `/dev-workflows:implement` command to run. A security fix is not "too big" by itself: `/fix` does not classify, so `/implement`'s §1.1 security trigger is no stop here — the Opus review always runs.

### The applicable ARD *(controller's call)*

A keyed run resolves the applicable ARD read-only through `workflows-core:ard-resolution`. It stops on nothing: no ARD means no ARD. The ARD goes to `code-review`. A fix that would break an `[AD#N]` Rule with no recorded ARD deviation is a change to specified behaviour: the review raises it and the run stops and hands over (next section). `/fix` records no deviation, since that is a design decision. `/fix` joins `CLAUDE.md`'s list of commands that respect the ARD.

### Models

`/fix` invokes the `workflows-core:model-routing` skill with a fixed class of `MODERATE` and does not classify: `test-baseliner` on the Sonnet chain, `code-writer` and `review-fixer` on the Opus-tier coding model, `code-review` on Opus; `--enforce-model` overrides per `classification` §10. No `risk-planner`, no exploration agent, no Fable escalation.

### Routing from the other commands (the rule this batch adds)

`workflows-core:next-phase-offer`'s *A reported code defect's fix is routed* names `/dev-workflows:fix <KEY>` (keyed run) or `/dev-workflows:fix` with the prompt lines (a `/scan` run on a path) for a confirmed defect, and `/dev-workflows:implement` where the fix needs a specification or design change; `/conformance`'s and `/scan`'s Next steps and docs pages follow. The follow-up lines those commands write keep naming `/dev-workflows:implement` *(controller's call: both commands read them, and changing the line text would orphan open lines already written)*.

### Documentation (user requirement — part of the work, not a follow-up)

- **A page for the command**, `plugins/dev-workflows/docs/commands/fix.md`, derived from the command file as `CLAUDE.md` requires: the synopsis from its argument parsing (`<KEY>`, `<description>`, `@<file>`, `--ticket`, the run flags), its phases from its `## Phase` headings, the agents it dispatches, the one confirmation, the loop caps, the stop-and-hand-over case, what a keyed run records, and a **mermaid flow** of the run (baseline → red test → fix → green → review loop → suite loop → commit/PR → record), its labels quoted where they hold `[ ] ( ) { } |` or `#`.
- **Every page and diagram that names the routes this changes**, found by subject across `plugins/*/docs/`, the plugin READMEs, the repo-root `README.md` and `docs/maintainers/`: the `dev-workflows` docs index and command list, its workflow, roles-and-phases and getting-started pages and their mermaid diagrams, `workflows-core`'s family map and workflow pages, the `/conformance` and `/scan` pages (whose *No code fix in the session* text names `/implement` today), the `/implement` page (a pointer to `/fix` for a known small bug), and the agents and references pages where they list callers (`test-baseliner`, `code-writer`, `code-review`, `review-fixer`, `bug-diagnosis`, `code-handoff`, the moved read-back reference).
- **The instruction tiers**: `CLAUDE.md`'s command count and list for `dev-workflows`, `.claude/rules/dev-workflows.md`'s workflow map and caller lines, `.claude/rules/workflows-core*.md` caller sets (model-routing callers, `--skip-*` and `--enforce-model` consumer counts, `impl-maintenance` count), each count re-derived by its stated recipe, and `security-workflows.md`'s routing bullet. The claim-expiry sweep covers every sentence that says `/implement` is the only route for a bug fix, or that no command reads a tracker.

## Scope the plan must carry *(from the builder check)*

- **`branch-naming` §1.3's *Named in the caller's own question* gains `/fix`.** That list exists from this batch on (`fix/batch-2026-12-12`, workflows-core 1.112.0). The build branches from the batch once the batch lands, never from the commit before it.
- **The "commits nothing" stop needs an exception** in `.claude/rules/dev-workflows.md`'s code-commands invariant that a code-changing run always commits. The exception is worded for the hand-over stop alone.

## Left to the builder (the plan)

- Exact agent use for step 5's test: `code-writer` `mode: step` on a one-step brief, or another existing mode; add an agent mode only if none fits, and say why.
- How step 5 runs one test (the repository's runner, from `test-baseliner`'s detected command) and how the red result is read.
- The shared read-back reference's name and boundaries, cut from `implement.md` Phase 1 without changing `/implement`'s behaviour (itemise what moves, per the drift-risk rule).
- `cost-emission` §7's phase/role labels for `/fix`, `feedback-emission` §2's filing, `command-namespaces.json`, and the exact wording of each documentation change above.
- The report's exact sections and the `### Next step` wording.
- Release: `dev-workflows` minor (new command), `workflows-core` patch or minor (next-phase-offer, cost labels), `security-workflows` patch (Next step); CHANGELOGs and coupling bullets.
