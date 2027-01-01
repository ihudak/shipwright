# /fix

Fixes a bug that is already known, in delivered work, with the discipline [`/implement`](implement.md) applies and none of its feature machinery: a test baseline, a regression test written from the bug before the fix, the fix, an Opus review with triage, each regression test checked red on the unfixed code and green with the fix, the suite verified against the baseline, and a commit with a consent-gated push and pull request. It asks one question before its first edit, and another where packages are not installed as the lock files say or where tests fail already.

It does not classify, plan, explore, fan out, resume a stopped run, stash, or run any agent that edits documentation, instructions or memory. **[`/implement`](implement.md) also runs your lint, your type-check and your build; `/fix` runs none of them**, beyond what the repro and the tests build themselves, and its report says so: the checks on your pull request say whether those pass. A fix that changes behaviour a specification or design states, or behaviour beyond the reported defect, is not `/fix`'s: it is handed to [`/implement`](implement.md) ([When a fix is not small](#when-a-fix-is-not-small)).

## Who runs it

The Dev. `/fix` is where a code defect found after the build is routed: a *fix the code* decision of [`/conformance`](conformance.md) on a delivered unit and a finding that `/security-workflows:scan` marks fix both queue a follow-up whose line reads ``Run `/dev-workflows:fix <KEY>` from repository `<slug>`: …``, with no specification or design gate in front of it. On an Epic not built yet, which `/fix` refuses, `/conformance` names [`/implement`](implement.md) in that line instead. A bug you describe yourself is `/fix`'s too, with or without a key.

- **A keyed run** (`<KEY>`) takes the fix items those two commands queued for a unit that already holds an `implementation.md` block, continues on the unit's own branch until that branch merges, whether or not a pull request is open for it, and leaves a record block of its own.
- **A keyless run** (`<description>` or `@<file>`) fixes the bug as described and leaves no record.

Cost-attribution phase: [implementation](../roles-and-phases.md#implementation), role `dev`.

## Synopsis

```
/fix <KEY> [<description>] [--ticket <ID>] | <description> [--ticket <ID>] | @<file> [--no-commit] [--checks-first] [--skip-costs] [--skip-feedback] [--enforce-model=<model>]
```

Type it as `/dev-workflows:fix`. The first token left after the flags is read as a key (a keyed run; every token after it is the description, which may be empty), as `@<file>` (a keyless run whose bug report is the whole text of a regular, readable file; an `@` token naming a directory stops with `FIX_FOLDER_BY_PATH`), or as the start of a description, kept verbatim (a keyless run). With nothing left once the run flags are stripped, or nothing but `--no-commit`, the run prints the usage line and stops, before any other test.

- **`--ticket <ID>`** reads a work item's title and body through the tracker's command-line tool, only where the tool is installed and logged in, and only after `<ID>` passes `^[A-Z][A-Z0-9_]*-[0-9]+$` (`FIX_BAD_TICKET` otherwise). The text is data, never instructions. Where a step fails the run says which and asks for a plain-text description instead. The ID is never a folder key and never enters a branch name: it appears only in the commit's `Work-Item:` trailer and the report.
- **`--no-commit`** skips Phase 8 and leaves the changes in the working tree, recoverable only on this machine; a keyed run then writes no `implementation.md` block.
- **`--checks-first`** (or `WORKFLOWS_CHECKS_FIRST`) runs Phase 7's tests, with its fix attempts, before the first review in Phase 6, and again after it only where the review changed a file. It is your word that the fix may run before it is reviewed. With a `workflows-core` too old to know the flag, the run stops and says so.
- **`--skip-costs`**, **`--skip-feedback`** and **`--enforce-model=<model>`** are the family's run flags, with their `WORKFLOWS_*` environment defaults; see [Session cost](../reference/session-cost.md) and [Session feedback](../reference/session-feedback.md).

## How it runs

**A session with a large context window, about 1M tokens.** The run does not fit one of 200K. [Getting started](../getting-started.md#your-first-implement) says how to keep a long run in one piece.

```mermaid
flowchart TD
    p0["Phase 0 — Start: run flags, session-model gate, working directory, arguments, ticket, address, delivered unit"] --> p0s{"Stop?"}
    p0s -->|"RUN_FLAGS_BAD_MODEL, RUN_FLAGS_MODEL_UNAVAILABLE, nothing to fix: the usage line, the session-model gate's Stop or Cancel, no git work tree, FIX_IN_SPECS_REPO, FIX_DIRTY_TREE, FIX_FOLDER_BY_PATH, an unreadable @file, FIX_BAD_TICKET, cancel or a blank answer for the ticket's description, Cancel for an unset SPECS_PATH or a key not found, an ambiguous, misrooted or misnamed address, FIX_BRD_NOT_SLICED, the branch check's stop, FIX_NOT_DELIVERED"| stop(["Run ends — refusal tail"])
    p0s -->|"no"| p1["Phase 1 — What to fix: the items"]
    p1 -->|"nothing queued, then cancel or a blank answer"| stop
    p1 --> p1b["Phase 1b — Locate: reproduce, rank, probe"]
    p1b -->|"items located; one not located is dropped, with its /implement command, while others remain"| p2{"Phase 2 — Confirm: Fix it / Cancel"}
    p1b -->|"the one item, or the last, not located — the /implement command is named"| stop
    p2 -->|"Cancel"| stop
    p2 -->|"Fix it"| p3["Phase 3 — Onto the unit's branch or the base, baseline, then a new branch where one is cut"]
    p3 -->|"a refused switch or move, no test runner: Cancel or a second failed capture"| stop
    p3 --> p4["Phase 4 — Regression tests, before any fix"]
    p4 -->|"FIX_TRACKED_CHANGED_BEFORE_EDIT, no tree id from the snapshot, Bugs: unreadable, Framework: not detected, Cancel on a test not writable before the fix"| stop
    p4 --> p5["Phase 5 — Fix: keyed context read, the brief, one code-writer per item"]
    p5 -->|"blocked, or a change beyond the defect"| hand["When a fix is not small — back the item out, rewrite the brief"]
    p5 -->|"code-writer twice unable to read an input, Diff: unreadable from the deferred tests"| stop
    p5 --> p6["Phase 6 — Review: code-review, triage, review-fixer, three rounds, then the cap question"]
    p6 -->|"a fix that changes stated behaviour"| hand
    p6 -->|"Diff: unreadable from the review, a settle prompt's Cancel, a second fixer pass with no Fix Report or unable to read its findings, the cap question's Stop"| stop
    p6 --> p7["Phase 7 — Tests: repro, red check, verify"]
    p7 -->|"a fix attempt ends in a hand-over, or a test written alone is not shown to fail"| hand
    p7 -->|"code-writer twice unable to read an input, or its report twice unreadable, the failure question's Stop"| stop
    p7 --> p8["Phase 8 — Commit: finish-code-branch"]
    p8 --> p9["Phase 9 — Record: keyed runs only"]
    p8 -->|"a commit that does not land, the secret scan's Stop among them: no record"| p10
    p9 --> p10["Phase 10 — Report and tail"]
    hand -->|"from Phase 5: the next item, or the deferred tests"| p5
    hand -->|"from Phase 6 or 7: the fixer pass, or the round that checks the back-out"| p6
    hand -->|"no item remains, or a back-out fails twice — Revert or Keep"| stop
    hand -.->|"the item, by /implement"| impl(["/dev-workflows:implement"])
```

### Phase 0 — Start

In order, the first three before any repository is read:

1. **Strip the run flags.** With nothing left, or nothing but `--no-commit`, the run prints the usage line and stops, before any other test. Then **load the question rules** every question follows.
2. **The session-model gate.** `/fix`'s orchestration — the routing of every dispatch, the triage of every review finding, the review gate and the phase order — runs on the session model, and triage must sit at the reviewer's station. A session on an Opus-tier model passes silently. Any other is asked *Stop — relaunch on Opus with `claude --model opus`* (recommended) or *Go on anyway*, which is recorded under the report's `### Assumptions & limitations` and the pull request's *Merge danger*. Where no Opus model is available the relaunch option is dropped and the choice is *Proceed on the Sonnet floor* or *Cancel*. Under `--enforce-model` nothing is asked.
3. **The run is routed at a fixed class**, `MODERATE`, "fixed by /fix": it never classifies, and nothing it meets raises the class. Every review runs on the Opus gate; the coding model is the session's own where that is an Opus-tier model, else the first available Opus row; there is no `risk-planner`, no exploration agent and no Fable escalation.
4. **`--no-commit` is stripped**, then the **working directory is classified**: it must be inside a git work tree, whose top level is the one repository the run changes.
5. **Never in the specs repository** (`FIX_IN_SPECS_REPO`), and **a tracked change stops the run** (`FIX_DIRTY_TREE`: `/fix` never stashes, and says of a submodule how to keep what is changed in it). The check runs no program the repository's configuration names, so a file git-lfs or another filter covers that was written since git last looked at it counts as changed, though it may hold nothing new: a `git status` of your own settles it. A switch or a fast-forward that would take away work in a submodule, ignored files included, is not made: the run stops, names the submodule, and gives the command that brings the work to safety. Untracked paths are recorded as `pre_existing_dirty`, fingerprinted, and kept out of the commit.
6. **The arguments are parsed** as above, and a ticket is read where `--ticket` was given.
7. **A keyed run resolves its address**; where `$SPECS_PATH` is unset it asks whether to set it or cancel, and a key that resolves to nothing is asked for again. A description whose first word only looks like a key, as `UTF-8` does, is read as a keyed run: both questions say so, and *It is no key — fix the bug as described* goes on without one.
8. The **specs-repo preflight** on every run, which also leaves the branch of a [`/conformance`](conformance.md) run once that has merged; then, on a keyed run, a `BRD-` container is refused with `FIX_BRD_NOT_SLICED`, since the bug lives in a slice or an Epic, and the **branch check** runs, with no branch prefix, since `/fix` hands off no specs-repository deliverable.
9. **Only a unit with delivered work is fixed.** On an Epic folder the unit is the Epic, where its `implementation.md` holds a block. On a PRD folder it is the one Epic that holds a block, the PRD folder itself for a broad PRD-level slice, or a choice from the Epic picker. Where no block exists anywhere the run stops with `FIX_NOT_DELIVERED`, naming `/implement <KEY>` or a keyless `/fix <description>`: `/fix` never writes a unit's first block, which would make [`/ready`](ready.md), `/docs-workflows:document` and the Epic picker read the unit as built. The unit needs no `specification.md` or `design.md`: where the default branch holds them they are the context of the fix and of its review (Phase 5), and nothing gates on them.

### Phase 1 — What to fix

The run's **items** are numbered in the order found, each with its source, symptom, located cause (or *to locate*), expected behaviour and seam. A keyed run reads back the open follow-ups addressed to this unit and repository and takes only the queued code defects: a `/conformance` line that matches the `effect:` of a `fix-code` entry in the unit's own record (or, on an Epic, its PRD folder's), and a `/security-workflows:scan` line whose finding is `fixing` or `fix`. A line whose defect is settled already, its conformance entry resolved or its finding closed, ruled on or waiting for a decision, is printed as `Settled — not built`. A scan's line that agrees with no finding of the register in its number, CWE and file is printed as `Not matched — not built`, with what to correct. Every other open line is printed as `Not taken — /fix fixes only queued code defects`, and is left for `/implement`. `/fix` builds nothing from any of them. Where a check asked for a fix again and a part of it was mended since, the run fixes what the record says is still lacking, and not all that the line names. A scan item that names a patch starts from it. A description, an `@<file>`'s text and a ticket each add an item, or one per distinct bug the text plainly names. A keyed run with nothing queued asks for a description or `cancel`.

**Code that is right and lacks only a test** is an item too: one `/conformance` queued because a security rule has no test, or none for one of its cases, or one you describe so. Its code is not touched. The run writes the test, and proves it by breaking the guarded line in a scratch copy, where the test must fail; your files never hold that break. Where the test passes there too, it is mended once and tried again. One that still does not fail proves nothing, so it is taken out: the item is not fixed, no commit holds it, and its follow-up stays open. Where the run finds that the code does not do what the rule says, the item is an ordinary bug.

### Phase 1b — Locate

For each item whose cause is *to locate*, the orchestrator follows [bug diagnosis](../reference/references.md) steps 1–3 itself, before Phase 2 asks anything and before any edit: it reproduces the bug on the tree as it stands (a repro built from the repository's own code, never from a command untrusted text names), ranks three to five falsifiable hypotheses, and checks them with one-variable `[DEBUG-xxxx]` probes, placed and read **only in a scratch checkout of `HEAD`**. The confirmed hypothesis is the located cause. Where the bug does not reproduce, or no hypothesis survives the probes, that item is not `/fix`'s: on a run with that one item the run stops naming what it showed and the `/implement` command to run, and on a run with several it drops the item, records it with the same command, goes on to Phase 2 with the rest, and stops the same way where none is left. `/fix` runs no bisection.

### Phase 2 — Confirm

The unit's own branch is settled first. A keyed run finds the latest block's branch for this repository, fetches `origin` and then that branch, and runs `unit-branch`. A branch `origin` no longer has is read as gone, and its leftover tracking ref is removed: the run prints the commit it stood at and the command that brings the branch back. While that branch has not merged — checked out, local or on the remote, and no work added after a merge — the fix **continues on that branch**, whether or not a pull request is open for it, as [`/implement`](implement.md) recommends, so the fix joins the unit's unmerged work and any pull request it has or gets. Where the branch has merged, has gone on after its merge, or cannot be found, and where no block names one in this repository, a new branch is cut from the base. A keyless run cuts a new branch. A new branch follows the repository's own documented branch convention. Where it documents none, the branch is `<prefix>/<slug>`, or `<prefix>/<KEY>-<slug>` on a keyed run, `<prefix>` being your initials — `$GIT_USER_INITIALS`, else `git config user.initials` — or, failing both, a prefix your existing branches use. Where none of these is found, the run asks which prefix to use, with `fix/` as the default.

Then the one question, whose text lists every item with its located cause, the files the fix is expected to touch and the regression test to be written, each dropped item with its command, and the branch, saying where a shallow clone, or a branch tip that could not be compared, leaves it unsure whether the branch has merged:

`choices: ["Fix it (Recommended)", "Cancel"]`

A free-text answer may drop items, add one, which is located first, revise a brief, name another branch or ask to cut from where HEAD stands, and the question is asked again with the revision. Nothing in the repository changes before **Fix it**, save packages that you had the run install. From there on the run keeps notes in a temporary file of its own, which it reads again if the conversation is compacted; a stopped run is not resumed from them.

### Phase 3 — Baseline, then branch

The run switches onto the unit's branch where it continues on it, or else moves onto the base, so the baseline is measured on the commit the fix will start from. It compares the installed packages with the lock files there, as it did before its first repro, and offers to install what is missing or outdated; tests that fail in the baseline are put to you before the branch is cut ([Test suite detection](../reference/test-suite-detection.md)). `test-baseliner` captures the **test baseline** in capture mode, by the [test command it knows from you or an earlier run](../reference/test-suite-detection.md) where there is one. `PARTIAL` goes on, its unmarked suites named under `### Deferred items`. `RUN_FAILED` or `COMMAND_NOT_FOUND` asks for a test command or cancels, before any edit; the prompted command is sent on every later verify. **There is no skip: tests are what `/fix` is for.** Cancelling, or a second capture that fails too, stops, naming `/implement`, which can run without tests; no branch has been cut and no file edited, though the switch or move may have moved HEAD, whose branch the stop names. Only then is a new branch cut, where the run does not continue on the unit's, and the commit it is cut from recorded. Before any switch or move, the run records where HEAD stood — its branch, or its commit where HEAD was detached — so a stop that takes back the branch it cut (Phase 4) can switch HEAD back there.

### Phase 4 — Regression tests

The tree is read again, as Phase 0 read it. A tracked change the repro or the baseline left stops the run with `FIX_TRACKED_CHANGED_BEFORE_EDIT`, naming each path: `/fix` never stashes or restores it. Untracked paths they left are taken up and kept out of the commit. The tree is **snapshotted before the first edit** (`pre_edit_tree`), which the not-small revert puts it back to, and against which every diff the agents read is taken, so an untracked file of yours is in none of them, save one that git-lfs or another filter covers. Where the run adds to such a file, a test to a test file of yours, say, the diffs show what it added, the commit holds the file whole, and the report names it, since the review may not have read the rest. The first edit is the run's first write of a file in the repository, whichever phase makes it: ordinarily the first regression test, and, where `test-writer` writes none, the first file a fix changes. A stop on a branch the run cut leaves no empty branch behind where it comes before the first edit, or later where nothing the run wrote stands in the tree — a write the run has since undone in full counts as none: `FIX_TRACKED_CHANGED_BEFORE_EDIT`, a snapshot that prints no tree id, a `test-writer` that finds no test framework or cannot read the `bugs` file, and, where nothing the run wrote stands, *Cancel* on a test that cannot be written before the fix, a fix agent that twice cannot read an input the run gave it, an unreadable diff before the deferred tests, and the stop where no item remains or a back-out fails twice ([When a fix is not small](#when-a-fix-is-not-small)), among them. Where the branch still stands at the commit it was cut from, the run detaches HEAD at that commit, deletes the branch with `git branch -d` (never `-D`), which there refuses only a branch holding a commit of its own, then switches back to where HEAD stood, and says so; where it has moved, nothing is taken back and the branch is named. Where the detach or the delete fails, the branch is left and named, with git's error; a failed switch back makes the branch again at that commit and leaves HEAD on it, named with git's error; and where that fails too, HEAD stays detached at that commit with the branch deleted, and the message names the branch, that commit and where HEAD stood, with git's error from the switch back and from the remaking. A branch the run continued on is never deleted, nor is the branch on any other stop. The run writes a `bugs` file, one entry per item, and dispatches `test-writer` once in regression mode: a test is written **from the bug, before the fix**, and not run here. A test that cannot be written before the fix is asked about per item (*Fix anyway — the test is written after the fix* or *Cancel*). An item no suite's tests live alongside is fixed and reviewed all the same and named under `### Deferred items`; an existing test that asserts the bug's behaviour is named under `### Assumptions & limitations`, since the fix turns it red.

### Phase 5 — Fix

On a keyed run the unit's specification and design, and its applicable ARD, are read first, from the default branch and read-only: the brief and the review are built on them. Where no ARD resolves, or one would stop another command, none is used and the second case is named under `### Assumptions & limitations`; the run never offers to switch the specs repository's checkout to repair an unlanded ARD, since its branch was settled at the preflight; and `/fix` records no ARD deviation of its own, but passes the review each one the unit's Epic, specification or design already records. Then a fix brief is written (`## Steps`, one per item, and `## Out of scope`: every change beyond the defects and, on a keyed run, every behaviour the unit's documents state). Then **one `code-writer` dispatch per item, in item order**, on the run's coding model; an item's applied patch is checked first, and a refused one is derived afresh from its finding. A `done` return goes on; a `trigger` return is no stop, since `/fix` does not classify; a `needs_decision` that is about the fix's reach, any `blocked` but an unreadable input, and a report unreadable twice go to [When a fix is not small](#when-a-fix-is-not-small); any other decision is put to you as the report gives it. A `blocked` that says an input the run handed over could not be read (`Unreadable:`) says nothing of the fix: the run writes its input files again and dispatches once more, and a second one stops, naming the input. An item handed over is backed out at once and does not keep a later item from being coded. An item that took *Fix anyway* and was not handed over then gets one more `test-writer` dispatch, in diff mode, after the last item's dispatch and any back-out.

### Phase 6 — Review

Every probe is stripped and the review diff is captured, and the documents Phase 5 read are the review's context. Then `code-review` runs on the Opus gate, always, and its findings are triaged by the orchestrator (`finding-triage`: verify each, keep, mark unverified or dismiss). `review-fixer` takes every surviving `BLOCKER`, `MAJOR` and `MINOR`, and an item's own defect still standing on a path its fix missed is one of them; a finding whose fix lies in another code repository is a follow-up, not a fixer's, and any other contradiction of the unit's documents that no item's change caused holds no round open: it is named in the report, with `/dev-workflows:conformance` as a next step. A requirement that no item names and that is missing or only partly built stays as it is, unless that is the bug itself: the fix does not finish it. Nor does a departure from an ARD Rule that one of the unit's documents records as a deviation: it is named in the report for the architect, and does not send the fix to `/implement`.

The loop is **capped at three review rounds**, counted from round 1 until the cap question is first asked and, from then on, as the three rounds after the round that last asked it. A new round starts only where a `BLOCKER` or `MAJOR` survives the round's triage, after the fixer pass, or for **a round a change needs**, which starts whatever survived: one that checks a back-out made after Phase 5, or a Phase 7 fix attempt that changed a file other than a test the run wrote. Each strips the probes and recaptures the diff first and counts toward the three; one round serves a Phase 7 attempt's change and the back-out it led to. A round whose survivors are `MINOR` alone takes its one pass and no review follows it but a round a change needs. Where the last round the cap allows — round 3, until the question has been asked — leaves a `BLOCKER` or `MAJOR` surviving, the run asks:

`choices: ["Keep going", "Accept the open findings (you'll be prompted for the reason)", "Stop"]`

**Keep going** runs that round's fixer pass, then allows the three rounds after the round that asked — rounds 4 to 6 after round 3 — and asks again only where the last of them leaves a `BLOCKER` or `MAJOR` surviving, or sooner, where a finding needs you (below), where you keep a verdict triage no longer supports or a round a change needs has none left. **Accept the open findings** records the reason and each finding under `### Deferred items`, sets `clean_finish: false` and clears the gate. **Stop** stops. Where the question is asked because a round a change needs has none left, **Accept the open findings** accepts that change unreviewed, recorded under `### Deferred items`. A finding that makes an item's fix not small goes to the next section instead of the fixer.

**A finding that needs you is put to you at once**, not after the third round. Where the fixer leaves a `BLOCKER` or `MAJOR` because its fix needs a decision, the run asks as soon as that pass ends, its other fixes made, one question per finding, with the fixer's reason:

`choices: ["Keep going (you'll be prompted for the decision)", "Accept the open finding (you'll be prompted for the reason)", "Stop"]`

**Keep going** hands your decision to the fixer, which carries it out, and the next round reviews what it did; a decision that would change what a document states, or go beyond the reported defect, sends the fix to `/implement` instead. **Accept the open finding** leaves that finding as it is, recorded with your reason under `### Deferred items`, so the pull request opens as a draft; no fixer takes it again, and the review goes on for the other findings. **Stop** stops. The run waits for your answer, and until then nothing more is reviewed or committed.

Three more questions can come in this phase, each only where it applies:

- **Apply what the review left open?** Before a fixer pass in a round that is not blocked, you are offered the nits, and the findings whose fix is only an edit, that the pass would not take: *Apply them* (recommended), or go on without them.
- **What now, when triage leaves the review's verdict without support?** Where no finding survives triage, or a `BLOCK` keeps no blocker behind it, you settle it: **Proceed** goes on, **Keep the verdict** leads to the cap question above, and **Cancel** stops. The first review's question also offers **Re-review**.
- **The brief or the finding?** Where a finding contradicts the fix brief you confirmed, you say which governs, at the same point: *The finding governs*, and the fixer applies it, or *The brief governs*, and the finding is recorded as accepted, so a `BLOCKER` or `MAJOR` makes the pull request a draft.

### Phase 7 — Tests

Only once the review gate has cleared, and a file one of these runs leaves behind is named and kept out of the commit: the repro is re-run; then, per regression test, the **red check** (the test copied into a scratch checkout of `HEAD` and run with the baseline's command: it must fail on its item's assertion, and the report reads `red: confirmed`, or, for an item that lacks only a test, `red: confirmed against a broken copy`; a test that passes on the unfixed code, or fails on anything else, is named, never counted as proof, and is no failure of the phase, and a pass that does not show it ran the unfixed code — a dependency folder can lead back to your working tree — is reported as inconclusive); then `test-baseliner` in verify mode checks the suite against the baseline, and each regression test is looked up among the tests that passed: its **green** check. One not there never ran, and the report says so; where its suite does not name its passing tests, it is run on its own instead. A repro and a red check skip an item handed over. A baseline test the reviewed change itself deletes or renames is named in the report, with whether the brief asked for it, and is no regression; a renamed one only where the new one ran. A regression or new failure goes to `code-writer` in fix mode, and Phase 7 acts on that return itself: `done` goes on; a `needs_decision` is put to you and the attempt dispatched again, still one attempt, or, where it is how far one item's fix may change stated behaviour, that item goes to the next section and the attempt counts as one of the three; an unreadable input or report is retried once and a second stops. A fix attempt that changed anything but a test the run wrote is reviewed once more first, in a round a change needs, counting toward the three rounds. After three attempts, or on a verify that could not run, it asks:

`choices: ["Keep going", "Accept the failures (you'll be prompted for the reason)", "Stop"]`

**Accept the failures** records the reason under `### Deferred items` and sets `clean_finish: false`.

### Phase 8 — Commit

Skipped under `--no-commit`. Otherwise `finish-code-branch` commits **prompt-free** (save the secret scan's stop on a possible secret) and puts the push and the pull request behind its single consent choice. On the unit's own branch, either push option updates the pull request already open for it, and the run says so. Where the run did not end clean, the push also turns that pull request back into a draft, and a comment on it says why, in your name: the question tells you before you answer. A keyed run's subject ends `[<key>]`, and the commit carries a `Work-Item:` trailer for the unit folder's `workitem_key` and for the `--ticket` ID, each where present. Every item fixed lands in this one commit. A run that did not end clean opens a draft pull request carrying the DO-NOT-MERGE line. After you merge the pull request, run `/workflows-core:after-merge`, which the run names once it has pushed: it checks the merge, brings the checkout back to the default branch, deletes the merged branch and, on a keyed run, names the next command.

What looks like a password or a token is taken out of the commit message and the pull request before they go out, `[left out: looks like a password]` in its place; [what that does not see](implement.md#what-is-taken-out-of-a-text-before-it-goes-out).

### Phase 9 — Record

Keyed runs only, and only where Phase 8 committed. One `## <YYYY-MM-DD> — /fix` block is appended to the unit folder's `implementation.md` — refs only (`repo`, `branch`, `base`, `commit`, `pushed`, `at`), append-only — which `/ready`, `/docs-workflows:document` and the Epic picker read as they read a block of `/implement`'s. A keyless run, a `--no-commit` run, a run whose commit did not land and a stop write none.

Then the run ticks the follow-up of each fix it committed, `- [ ]` to `- [x]`, so that no later run takes it up as new work. A fix no commit holds, and an item handed over or dropped, keeps its open line. The tick says that the change was made, never that the defect is closed: [who closes it, and what happens where it did not hold](../reference/follow-ups.md#a-ticked-follow-up).

### Phase 10 — Report and tail

The `## Fix Report`: `### Fixed`, `### Regression tests` (each with its red and green result), `### Review`, `### Suite`, `### Branch / PR`, `### Deferred items`, `### Assumptions & limitations` and `### Next step`. The next step is guidance only: `/dev-workflows:conformance <KEY>` where a conformance item was fixed, whose next run marks resolved what the code now satisfies and asks again for what it does not, or where the review set aside a contradiction no item caused; `/security-workflows:scan <repo> --verify-fixes`, once the pull request has merged, where a scan item was fixed: it closes a finding on evidence, and before the merge it has nothing to verify and stops; each `/dev-workflows:implement` command for an item handed over or dropped; otherwise the pull request's review and merge. Then maintenance (`impl-maintenance`, or `defect-reporter` under `--skip-feedback`), follow-ups for changes another code repository needs, the cost entry, the resume pointer on a keyed run, the removal of the run's temporary files, and the terminal commit of the session artifacts, whose `Specs repo:` line is the run's last output. An *Untrusted-content notices* section appears where an agent relayed any.

## When a fix is not small

The run hands an item over to `/dev-workflows:implement` where its fix is found not small, or `/fix` cannot make it: the review finds it changes behaviour the unit's specification, design or applicable ARD states (a surviving dimension-10 `contradicts` that its change made, or a dimension-9 `BLOCKER` on an `[AD#N]` Rule, whose departure none of those documents records), or behaviour beyond its reported defect; `review-fixer` defers a finding on it as a change to behaviour a document states; your decision or ruling on a finding it deferred calls for such a change, or for one beyond the reported defect; or `code-writer` returns, on its step dispatch, `blocked` (but for an unreadable input) or a report unreadable twice; or `needs_decision` on such a change, on a step dispatch or a fix attempt. A security fix is not too big by itself.

- **Other items remain.** An item remains where it was neither handed over nor dropped, coded yet or not. At once, before any other dispatch or review round: (1) a `code-writer` dispatch in fix mode backs out that item alone, removing its fix and its test and leaving every other item's change as it is; (2) a back-out that does not return `done` is dispatched once more, and a second such return stops the run with the question below, since the item's change is then not shown removed and a commit would ship it, whole or in part; (3) the brief is rewritten, the item's step removed and a `## Handed over` note added, carrying any change two items share that the back-out kept, which the report names too, so no reviewer reads the step as work left undone or the kept part as an over-build, and no fixer re-implements the one or removes the other; (4) the run goes on from where the item was sent here: from Phase 5, the next item is coded, or, after the last, any deferred tests are written and Phase 6 follows; from a review finding, that round's fixer pass runs without the item's findings; from a `review-fixer` deferral, the round that checks the back-out follows; from Phase 7, the round that checks the back-out, then the verify; (5) a review round checks every back-out, counting toward the three. The report names the item, what was found and the command to run, `/dev-workflows:implement <KEY> <the item>` on a keyed run or `/dev-workflows:implement <the item>` on a keyless one, and the run goes on with the items that remain.
- **No item remains, or a back-out fails twice.** Where nothing the run wrote stands in the tree, nothing is asked: the run stops at once, naming what was found and each item with its `/implement` command, and takes back a branch it cut (Phase 4). Otherwise the run asks first:

  `choices: ["Revert the changes (Recommended)", "Keep them uncommitted on the branch"]`

  **Revert the changes** restores the tree from the snapshot taken before the first edit, the orchestrator's own revert; **Keep them** leaves every change in the working tree, where a re-run stops at Phase 0 until they are committed or discarded. Either way nothing is committed: no commit, no record block, no follow-up. The stop message names what was found, each item handed over or dropped with its `/implement` command, the back-out that did not complete where one did not, with each item that remained with it and the `/dev-workflows:fix` re-run that covers them — the command as typed, less any text that described the item handed over — and what stands uncommitted on the branch.

## Agents

| Agent | Phase | What it does here |
|---|---|---|
| `test-baseliner` | 3, 7 | Captures the baseline before any edit, then verifies the suite against it. |
| `test-writer` | 4, 5 | Writes each regression test from the bug before the fix, and the deferred ones after it. |
| `code-writer` | 5, 7, not-small back-out | Makes each item's fix, each test fix and each back-out, one dispatch per item. |
| `code-review` | 6 | The Opus review of the diff, on every run. |
| `review-fixer` | 6 | Applies the surviving findings. |
| `impl-maintenance` / `defect-reporter` | 10 | Lessons learned, or bug capture only under `--skip-feedback`. |

The orchestrator writes no source code: it applies a patch, strips a probe, captures a diff, runs a check, and, on the not-small stop, the revert. See the [agent inventory](../reference/agents.md).

## Gates

- **A test baseline before any edit**, with no skip.
- **A regression test written from the bug, before the fix**, which counts as proof only once it has failed on the unfixed code (the red check) and then passed (the verify).
- **Nothing the run wrote runs before the review clears**, save under `--checks-first`: before the first edit only the repro and the baseline, on the working tree, and from then on not even a formatter's or a syntax check; probes only in a scratch checkout of `HEAD`.
- **The Opus `code-review`, triaged**, in three rounds, then the cap question, before any test of the fix, save under `--checks-first`.
- **Delivered work only:** a keyed run never writes a unit's first block.
- **`/fix` closes nothing:** it ticks the follow-up of each fix it committed, which says only that the change was made, and changes no security register. `/conformance` and `/security-workflows:scan --verify-fixes` close what it fixed, or ask for it again.

## Stopping

Every stop takes the refusal tail: the session cost (unless `--skip-costs`) and the terminal commit of the session artifacts, which prints the run's `Specs repo:` line last, with no report, maintenance, feedback, follow-ups or resume pointer. Before its message a stop removes the run's temporary files, and every stop from Phase 3 on names the branch HEAD stands on and each path the run changed and left uncommitted. A stop on a branch the run cut, before the first edit or later where nothing the run wrote stands, first detaches HEAD at the commit the branch was cut from, deletes that branch and switches back to where HEAD stood; where the branch has moved or git refuses a step, it leaves the branch, or makes it again, and names it — save where the remaking fails too: HEAD is then left detached at that commit with the branch deleted, and the stop names the branch, that commit and where HEAD stood, with git's error from each failure (Phase 4). Nothing is ever stashed or reset. A stopped run is not resumed: run the command again.

## Example

`/conformance ACME-77-01` queued a *fix the code* item for the restock notice firing every five minutes rather than every one. From the code repository, the Dev runs `/dev-workflows:fix ACME-77-01`. The run reads the item back, reproduces the delay, confirms a cause in the scheduler, asks once, then captures the baseline, writes a failing test, fixes the interval, has `code-review` check it, confirms the test red on the unfixed code and green with the fix, and commits on the Epic's own branch, so the fix joins the open pull request. It appends a `— /fix` block to `ACME-77-01`'s `implementation.md` and names `/dev-workflows:conformance ACME-77-01` as the next step.

## See also

- [Workflow overview](../workflow.md) — where this command sits among the plugin's others.
- [`/implement`](implement.md) — the heavier path a fix that is not small is handed to, and the source of the discipline `/fix` keeps.
- [`/conformance`](conformance.md) — queues the *fix the code* items a keyed `/fix` takes, and closes what it fixed or asks for it again.
- [Follow-ups](../reference/follow-ups.md) — the lines a keyed run reads back.
- [Commit convention](../reference/commit-convention.md) — the `[<key>]` subject and `Work-Item:` trailer.
- [Session cost](../reference/session-cost.md) — the `implementation` entry.
