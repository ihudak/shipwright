# Bug-diagnosis discipline (embedded — shared reference)

Feedback-loop-first discipline for **bug-shaped** SIGNIFICANT / HIGH-RISK tasks, and for each bug
`/fix` must locate. Cited by `/implement` (Phase 2B) and followed by `risk-planner` when the caller
sets `task_shape: bug`, and by `code-writer`, the coding subagent, where its request carries
`scratch_checkout: HEAD`. Cited by `/fix`, whose orchestrator follows steps 1–3 itself, before its
first edit, for each item whose cause it must locate (its Phase 1b), and runs the checks after the
review gate (its Phase 7).
Adapted from mattpocock `diagnosing-bugs`; aligns with `superpowers:verification-before-completion`.

**Who runs the repro.** Step 1's completion criterion requires *executing* a command, so it binds
whoever holds `Bash`: the `/implement` orchestrator; the `/fix` orchestrator, for each item its
Phase 1b locates; `risk-planner`, which carries `Bash` for this purpose alone; and `code-writer`, on
a plan step that runs the repro. **The `/fix` orchestrator's diagnosis runs are bounded too**:
before its first edit it runs the repro on the working tree, varying only the repro's arguments and
input there, and changes nothing in the working tree, the index, `HEAD` or branch state; it places
and reads every probe, and trims any fixture or script, only in the scratch checkout of `HEAD`
(below). `risk-planner`'s execution is
bounded — run the repro and read-only commands, making no file but the scratch checkout the section
below names where it says the repro runs in one, and never mutate the working tree, the index,
`HEAD`, or branch state; the caller owns every write. **`code-writer` carries out a plan's diagnosis
steps** — a run of the repro, a `[DEBUG-xxxx]` probe placed or read, a fixture or a script trimmed
to minimise the repro — and has `risk-planner`'s exception, held to the scratch checkout: it runs
each only in the scratch checkout of `HEAD` — the one the section below prescribes once the edits
have begun — and does so on every dispatch, its first included, before the run's first edit as after
it, since it never runs one against the working tree; it lists each run with its redacted output. It
never runs a test the run itself created or changed, in any tree, since that test is unreviewed
change: a step that runs one is the caller's, after the review (below). Whatever build that repro
itself needs is part of running it there; in the working tree `code-writer` runs no lint, build,
type-check or test at any class. A plan's bisect, which moves `HEAD`, and the checks after the
review gate are the orchestrator's own (below). An agent without `Bash` (`code-review` among them)
is never held to the completion criterion and must not be asked to satisfy it — it consumes the
evidence the criterion produced.

## Principle — build the feedback loop before hypothesizing

A bug fix is only as trustworthy as the loop that proves it. Establish a failing, observable loop
first; only then reason about cause.

## Redact before you show anything

This discipline has you show commands, their output, and captured artifacts. **Redact every secret
first** — write `<REDACTED>` in its place. Build the repro loop against environment variables so the
credential stays in the environment rather than in what you show. Captured artifacts are the sharpest
trap: a HAR file, a request log, or a core dump carries auth headers and session tokens, so quote only
the lines that carry the signal, never the whole capture.

If the redacted output is not enough to diagnose the bug, say so and ask — do not un-redact to make
the evidence more convenient.

## When a run may happen — the review gate

`/implement` runs this discipline on SIGNIFICANT / HIGH-RISK work, where nothing of the change runs
before the Opus code review returns a non-BLOCK verdict, or a settle prompt's **Proceed** settles it
as one (its Phase 3B step 8). `/fix` runs it for each item whose cause it must locate, under its
own review gate: nothing of its change, its regression tests included, runs before that gate (its
Phase 6) clears. **One rule places every run below**, the run's first edit of the change —
`/implement`'s, or `/fix`'s first regression test — a scan's patch applied included, a probe's
tagged line not — dividing it:

- **Before the first edit**, where no change exists yet to review, the repro runs on the working
  tree: `risk-planner`'s step 1 repro, on any dispatch but a re-plan's, and its minimisation by its
  arguments and input; and the `/fix` orchestrator's repro for each item its Phase 1b locates, and
  its minimisation the same way. A plan's diagnosis steps do not: `code-writer` carries them out in
  the scratch checkout of `HEAD` (below) on every dispatch, its first included, so a probe step 3
  places is placed and read there too, and the cleanup gate strips any tagged line that reached the
  working tree all the same. Nor do the `/fix` orchestrator's probes: it places and reads each in
  the scratch checkout of `HEAD`, so none reaches the working tree.
- **From the first edit until a non-BLOCK review — on `/fix`, until its review gate clears (its
  Phase 6) — nothing runs against the working tree**, which
  holds the change: no check — a lint, a build, a type-check or a test — and no repro or probe,
  save one: the type-check of the test sources `test-writer` wrote, before the review (`/implement`
  Phase 3B step 4b) — a standalone checker, no build tool, project script or plugin, the
  orchestrator's own, that compiles them and runs no test and none of the repository's own code. A
  command that writes the change rather than checks it, as an install, a code generation or a
  formatting does, is no check, repro or probe: what it writes is part of the change, and the review
  diff carries it. A probe or the repro runs only in the scratch checkout of `HEAD` (below), the
  tree before the change. That takes a probe placed once the edits have begun and every run of the
  repro a plan step makes, which `code-writer` carries out there; and step 1's repro **on a re-plan**
  (`/implement` Phase 3A step 5's, or a `blocked` return's Revise at its Phase 3A step 1), which
  `risk-planner` runs there before the first edit as after it. Neither runs a test the run
  created or changed, in that checkout or any other: it is unreviewed change. `risk-planner`'s
  re-plan runs the original repro, and names each such test it left unrun. So a plan carries no step
  that runs a check, the repro or a probe against the working tree between the first edit and the
  review.
- **A fixture or script `code-writer` trims** to minimise the repro (step 1) is trimmed and tried in
  the scratch checkout, before the first edit as after it: trimming it in the working tree would be
  an edit no cleanup gate strips.
- **After the gate, never before it**, and the orchestrator's own (`/implement` Phase 3B step 8, and
  its Phase 3.5 step 3 for the red-capability check's second path, below; `/fix` Phase 7), never
  `code-writer`'s: step 5's re-run of the repro, against the working tree; then the
  **red-capability check** — the reviewed regression test from step 4, run in a scratch checkout of
  `HEAD`, the pre-change tree, with that test file copied in at its own path, must fail there on its
  assertion of this bug's symptom, not on a symbol only the change adds — read from its output or the
  report it writes, never from its exit status alone, since the Maven command `test-baseliner` runs
  exits 0 over a failing test. **Where the code is right and lacks only the test**, as an item of
  `/fix` can, no unfixed tree makes it fail: the orchestrator first breaks, in that checkout alone,
  the lines the test guards, by the smallest change that ends the behaviour, and a test not red there
  leaves the item unfixed. On `/implement` two paths
  reach it, both on bug work (`task_shape: bug`) alone: Phase 3B step 8 on SIGNIFICANT / HIGH-RISK
  work, and, at every class, a plan step `code-writer` left to the caller that runs a test the run
  created or changed and expects it to fail — the repro written as a new test, a test-first step —
  which `/implement` Phase 3.5 step 3 runs as this check, the step's own command from its own
  directory, after the review gate at MODERATE and above and, at SIMPLE, which has none, in Phase
  3.5 all the same; the failure the step expects is the assertion it must fail on, and its outcome
  is this check's on either path. On `/fix` one path reaches it: its Phase 7 runs it on each item's
  regression test, after the repro's re-run for each item its Phase 1b located. The **green check**
  is the caller's verify run (`/implement` Phase 3.5, `/fix` Phase 7), in which the same test must
  pass. Where the red check passes instead, the test does not show it catches this bug, and the
  caller's report says so. Where it fails on anything but that assertion — a missing test bootstrap,
  a submodule's content, a helper only the change adds — or passes and does not show that it
  read the checkout's code (*What such a run proves*, below), the red check is **inconclusive**: the
  caller's report says so under `### Assumptions & limitations`, naming what it failed on or what was
  not shown, and the green check is still the caller's verify run.

**Where the user set `--checks-first`** (`run_flags.checks_first`), the caller's own runs do not wait for the gate. Once the change and its tests are written and every probe
is stripped, the orchestrator makes each run the list above places after the gate, the checks and
their fix attempts with them, and only then dispatches the first review. It records the tree so
checked, the id `${CLAUDE_PLUGIN_ROOT}/references/code-handoff.md` §6.1's snapshot prints. Once the gate has cleared it takes that
snapshot again: the same id means that the review changed no file, so the results stand and nothing
runs twice; another id, or none, and the runs are made again. Nothing else moves: `risk-planner`,
`code-writer` and every reviewer run what they ran, and where.

**The scratch checkout** is outside every repository and is removed whatever the run in it exits
with, a red check's expected failure included. One Bash call makes it, runs in it and removes it, since
no shell variable survives from one call to the next — its `mktemp` call written
`command mktemp -d "<scratchpad>/dw-bug-XXXXXX"` where the session names a scratchpad directory that exists:
`( d=$(command mktemp -d -t dw-bug-XXXXXX) && trap 'case "$d" in */dw-bug-*) command rm -rf -- "$d" ;; esac' EXIT && command mkdir -- "$d/tree" && GIT_INDEX_FILE="$d/index" git -C '<top level>' -c core.hooksPath=/dev/null --work-tree="$d/tree" checkout HEAD -- . && cd -- "$d"/'tree/<the directory the run needs>' && <the run> )`.
The checkout reads `HEAD`'s tree through an index file of its own into `"$d/tree"`, so nothing is
written into the working tree, its index or its refs; it keeps the `export-ignore` paths a
`git archive` would drop, a test bootstrap among them; and with `core.hooksPath` pointed at nothing,
no hook of the repository's runs, as a `post-checkout` hook otherwise would. The subshell's `trap`
removes the directory on every exit, and its guard matches the `mktemp` prefix, since BSD
`mktemp -t` appends a suffix of its own after the template. **Its limit: it holds no submodule's
content**, a submodule's directory standing empty there, so a run that needs one is inconclusive in
it.

**Each dependency directory git does not track** — `node_modules`, a workspace package's own among
them, `vendor` — which the run needs is copied in from the working tree inside the same call, before
the run, and nothing is installed:
`T="$d"/'tree/<dir>/node_modules' && command mkdir -p -- "$T" && command cp -a '<top level>/<dir>/node_modules/.' "$T"`,
each `'` in a path written `'\''`. **The directory itself is never linked**: what is in it finds the
project's own code from where it stands — a workspace's packages by relative links, Composer's
autoloader by its own folder — so through a link the run loads that code from the working tree, the
change included. Nor is a build output (`dist`, `target`) brought in: it may hold the change, built.

- **A `node_modules` above some 1 GB** (`du -sk`) may have its packages linked one by one and its own
  links copied, its caches left out, by this in place of that `cp`:
  `S='<top level>/<dir>/node_modules' && ( builtin cd -- "$S" && command find . -mindepth 1 -maxdepth 2 \( -type d \( -name .cache -o -name .vite \) -prune \) -o \( -type d -name '@*' -exec mkdir "$T"/{} \; \) -o \( -type d -exec ln -s "$S"/{} "$T"/{} \; -prune \) -o -exec cp -a {} "$T"/{} \; )`.
- **A Python virtual environment is neither copied nor linked**: the paths in it are absolute, so an
  editable install leads to the working tree from a copy too. Run its interpreter where it stands,
  with the source folder of every package of the repository's own on `PYTHONPATH` before it, each as
  it lies in the checkout, `"$d"/'tree/<source folder>'`, a `:` between two.

**What such a run proves.** An outcome the working tree does not give counts by itself: the red
check's failure on its assertion, a lint that passes. **One the working tree gives too** — a red check
that passes, a lint or a type-check that fails — **counts only where the run shows which code it
read**: for each file the change edits, a template or a data file among them, or the break where one is
made, the same call prints the file it is loaded from, as the runtime or the checker names it (`require.resolve`, `__file__`, `getFileName()`, a type-checker's
list of files), and each lies in the checkout; a lint that reads the files it is given and no other
shows it by its command. Otherwise that outcome is **inconclusive**, since a link, an absolute path, an
editable install or a package cache outside the repository can each have led to the change: it is
never read as a test that misses its bug, nor as a failure older than the change.

**No run here goes through a package runner to a tool the project has not installed**, a repro on the
working tree included: `npx` and `npm exec` fetch it, or run a copy left in npm's cache, and
`pnpm dlx`, `yarn dlx`, `bunx`, `uvx` and `pipx run` fetch one too. Use the first two only where
`test -e` finds `node_modules/.bin/<the tool>` in the directory the run starts from or in one above
it, in the scratch checkout for a run made there, and the others never. Where it finds none, the tool
is not installed: the run is not made, and what reports it says so.

## Steps

1. **Repro first.** Construct a **red-capable, deterministic, fast, agent-runnable** reproduction
   command that fails *because of this bug* — before forming any hypothesis. A bug you cannot
   reproduce on demand is not yet ready to fix.

   **Minimise it once it is red.** Cut the command's own inputs — arguments, input data, steps of a
   script — **one at a time**, re-running it after each cut, and keep only what the failure needs. It
   is minimal when removing any remaining element makes it go green. A minimal repro leaves fewer
   moving parts to suspect at step 2, and becomes the regression test step 4 lands where a correct seam
   exists. `risk-planner` writes no file: it varies only the command's arguments and standard input,
   and trimming a fixture or a script is a plan step `code-writer` carries out in the scratch
   checkout (above).

   **A performance regression takes a different repro.** Logs usually mislead about time, so the
   repro is a **measurement** — a timing harness, a profiler, a query plan — run on the current code,
   and it is red when the time exceeds the expected figure by more than its own run-to-run spread.
   Measure first, fix second. Finding where the time went in by bisecting between a good and a bad
   state moves `HEAD`, so it is the plan's first step, which the `/implement` orchestrator carries out
   itself from a clean tree before the run's first edit — before any patch is applied — ending in
   `git bisect reset`; never something `risk-planner` or `code-writer` runs, and never in the scratch
   checkout, which holds no history. Where the tree
   is not clean or the run already has edits, the plan omits the bisection and says why among its risks.
   `/fix`, which has no plan and never moves `HEAD` to diagnose, runs no bisection: a cause only a
   bisection would find is one it cannot pin down (its Phase 1b).

   **Completion criterion — one command, already run.** Step 1 is not finished until you can name
   **one** command — a test invocation, a script path, a `curl` — that you have **already run at least
   once**, showing the invocation and its (redacted) output. It must be **red-capable** (it drives the
   actual bug path and asserts the user's exact symptom, so it can go red on this bug and green once
   fixed — "runs without erroring" is not red-capable), **deterministic**, **fast**, and
   **agent-runnable** unattended. A command you have described but not executed does not satisfy this.

   **If you catch yourself reading code to build a theory before that command exists, stop.** Jumping
   straight to a hypothesis is the exact failure this discipline prevents. No red-capable command, no
   step 2.

   **Non-deterministic bugs.** The goal is not a clean repro but a **higher reproduction rate**. Loop
   the trigger, parallelise, add stress, narrow timing windows, inject sleeps. A bug that reproduces
   half the time is debuggable; one that reproduces 1% of the time is not — raise the rate until it is,
   and state the rate you achieved.

   **When you genuinely cannot build a loop**, stop and say so explicitly, listing what you tried,
   and name what would let you build one: access to an environment that reproduces it, or a
   redacted captured artifact — a HAR file, a log dump, a core dump, a timestamped recording. Whoever can ask the user
   asks; an agent that cannot returns the list to its caller (`risk-planner` in its `Needs:` line).
   `code-writer`, whose plan's repro does not go red in the scratch checkout of `HEAD`, returns
   `blocked` with the command, its directory, its output, the plan's recorded rate and the runs it
   made (its *Bug work*); the caller puts the block to the user, and a SIGNIFICANT or HIGH-RISK
   re-plan hands that output to `risk-planner`. A plan whose ranking reads `Ranking withheld` — the
   user chose to proceed without a repro — is the exception: `code-writer` runs its repro step,
   lists the result, and does not block on it.
   Do not go on to step 2 without a loop.
   A 30-second flaky loop is barely better than no loop; a 2-second deterministic one is worth the
   effort it takes to get there.

2. **Rank falsifiable hypotheses.** List **3–5** candidate causes, each stating (a) what it predicts
   you would observe and (b) the cheapest observation that would **falsify** it. Order by likelihood ×
   cheapness-to-test. A hypothesis you cannot falsify is not a hypothesis — drop it.
3. **Instrument with tagged, removable probes.** Each probe changes **one variable at a time** and
   names the hypothesis from step 2, or the pair of hypotheses, its result decides, so every result can
   be read back to what it settled. Prefer a debugger or REPL inspection where the environment allows it, then targeted
   logs at the boundaries that tell two hypotheses apart; never log everything and grep. Tag every
   temporary probe `[DEBUG-xxxx]` (a short unique token per probe). Every `[DEBUG-xxxx]`
   probe MUST be removed before the change is finalized (`code-writer` places and reads it in the
   scratch checkout, above, on every dispatch, as the `/fix` orchestrator places and reads its own,
   and the `/implement` Phase 3B cleanup gate strips any that reached the working tree before the
   review diff is captured). **A probe never writes a secret's value**: one that checks
   a credential, token, key or connection string records only whether it is set and whether it is empty —
   `SET`, `EMPTY` or `UNSET`, and its length where that tells hypotheses apart — never the value and
   never a line that echoes it, as `env | grep` does — because what a probe writes
   lands in logs and CI output that outlive the run, where the redaction above never reaches.
4. **Fix at the correct seam; regression-test there.** Land the fix and its regression test at the
   **correct seam** (see `${CLAUDE_PLUGIN_ROOT}/references/design-format.md` `## Seams` — prefer the
   highest seam that still isolates the behavior). If **no correct seam exists**, that is itself a
   finding — record it (the code needs a seam before it can be safely tested); do NOT bolt a test onto
   the wrong seam to manufacture green.
5. **Evidence before the claim.** Never report the bug fixed until the repro from step 1 goes green.
6. **Name the confirmed hypothesis.** Where step 2 produced a ranked list and the fix was verified —
   the step-1 repro, or the regression test in the caller's verify run, ran green after the fix —
   state which hypothesis the fix acted on, or that it acted on none of them, and what showed it — a
   probe's result, or that the repro went green after a fix aimed at that hypothesis alone — in the
   run's report and the pull-request body, so the next person to debug this code learns what the
   cause was and not just that it was fixed. With no ranked list, there is nothing to name, and
   nothing is invented.
