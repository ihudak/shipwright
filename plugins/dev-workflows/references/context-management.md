# Long-run context management (embedded — shared reference)

**Core references.** A citation of the form `workflows-core:<name>` names a shared reference in the `workflows-core` plugin. Load it with `Skill(skill: "workflows-core:reference", args: "<name>")` — never by path: `${CLAUDE_PLUGIN_ROOT}` resolves to this plugin, which does not carry it.

These shared references load by part — `escalation-rules`, `finding-triage`, `next-phase-offer` and `session-hygiene`. A citation of one names a rule: before applying it, load the part that holds it, `Skill(skill: "workflows-core:reference", args: "<name> <part>")`, the part its rule index names, unless that part is already in this conversation word for word; never guess a part's name — until you hold the index (every part carries it), load it with `args: "<name> index"`. A citation that names no rule the index holds loads the whole reference, `args: "<name>"`. Never apply a rule of these references from memory.

Strategies for an implementation run whose step list is too long to complete in one context window
without degrading. Apply when the plan/step list is large or the run is nearing its context budget.

- **Scope-to-N** — implement the first N steps, **checkpoint** (commit the working increment + report
  progress), then continue from N+1. The commit history is the durable progress map.
- **Sub-agent-per-`[P]`** — for steps marked parallel-safe (`[P]`) or otherwise independent, dispatch a
  fresh subagent per step so their work never enters the orchestrator's context; the orchestrator only
  integrates the results.
- **Decompose** — if the remaining work is too large even with checkpoints, split it into independently
  shippable units and finish the current unit before starting the next.
- **Hand off by file, not paste** — when dispatching a subagent, write the context it needs (task brief,
  diff, review package, prior-phase summary) to a file and hand the subagent the *path*, not the pasted
  content. Pasted dispatch content stays resident in the orchestrator's context and is re-read on every
  later turn; a file path costs one line. **Where the file goes depends on whether the run keeps a run
  folder** (`workflows-core:run-folder`), and the same rule holds for every other file a later step of
  the run reads — a plan, a claims file, a review package, a diff capture handed to an agent:
  - **In a run that keeps one** — `run_folder` names a folder — the file goes in that folder: under its
    `scratch/`, or as a dispatch's input or result there. `workflows-core:run-folder` §5 says which
    are written with its `put` and read back by a resumed run, never made again, and which may be
    written directly. A file made once the folder is unavailable goes where the next item says.
  - **In a run that keeps none** — a command that keeps no run folder, `/implement` among them, which
    resumes through its own `run-state.py` instead; a run whose `open-run` found none; a run that has
    lost its folder — `command mktemp` the file, `command` for the reason the removal below gives,
    since an alias or a shell function of that name would print its own text into the path the run
    then writes to and hands on.
  - **A file made and read within one step stays a `mktemp` file in either run**: one a single shell
    command makes and removes under its own `trap`, as `${CLAUDE_PLUGIN_ROOT}/references/code-handoff.md` §6.1
    does with its index copy, and one removed right after the one command that reads it, as
    `${CLAUDE_PLUGIN_ROOT}/references/code-handoff.md` §2.3 removes its commit message. So does a file
    that must outlive the run (**Remove every file so handed off**, below).

  **Either way, never inside a repo working tree** (and never in the specs tree): the run folder lies
  outside every repository (`workflows-core:run-folder` §1), and a `mktemp` file lies where
  **Remove every file so handed off** says — so a later *review-diff capture* (below) never picks it up.
- **Remove every file so handed off** — a `mktemp` one once no later step reads it, and at the latest
  before the run ends, whichever way it ends: its final report, or any stop taken after the file was
  made. Remove it as
  `command rm -f -- '<path>'`: `command` because the Bash tool's shell carries the user's aliases and
  shell functions, and an `rm -i` or `rm -I` of theirs would ask before removing the file, be answered
  no from that shell's empty standard input, and leave it behind; `--` ends `rm`'s options. **Nothing
  else removes one** — save on `/implement`, whose `run-state.py` removes such files itself: its `set`
  each `dw-impl-` file a write stops naming, its `init --resume` what is left at each `dw-impl-` path
  it repoints to a durable copy, and its `remove` every `dw-impl-` one its run-state file still names
  at the run's end (`commands/implement.md` Phase 1.4). These files sit in the session's scratchpad
  directory where the session names one, else under the system's temporary directory, outside every
  repository, where no later phase and no later run looks, save an `/implement` that resumes the run
  that made one, which takes it over with that run's state (`commands/implement.md`,
  `## Resuming a stopped run`) — a resume pointer names artifacts, never a handoff file
  (`workflows-core:session-hygiene` §1) — so one a run leaves behind stays until the host clears it,
  or until such a resume removes it. **The command never removes a file in the run folder on its
  own**, since a resumed run reads it: the folder's removal — `close-run`, on a run that finishes — replaces the
  removal of each, and a stop keeps the folder and every file in it for the resume, save a `scratch/`
  subtree of the command's own that a resume makes again rather than reads, which the stop may remove
  (`workflows-core:run-folder` `close-run`, `run-stop-line`, §5). Where a file must outlive its run, it
  is a `mktemp` file, never one in the run folder, which that removal would take with it, and the step
  that keeps it says why and names it to the user. **A file a stop names to the user because it could not
  be read stays where it is**: the run has just told them where to look, and a path reported and
  then removed is worse than either.

Prefer the cheapest strategy that fits: checkpoint first; offload parallel steps only when they are
genuinely independent; decompose only when a single unit still overflows. `/implement` is the
exception, and its own Phase 3B names its strategies: it codes every step group through
`code-writer`, one dispatch at a time — *Sub-agent-per-`[P]`* applied to every step, in plan order —
and decomposes a step list past one run's reach; it never checkpoints by *Scope-to-N*, since it
commits only at its Phase 4.6, after Phase 4. "Hand off by file" is
orthogonal — apply it whenever you dispatch a sub-agent, whichever offload strategy you chose.

At each **checkpoint**, a long-run command may additionally suggest **`/compact`** to free
context before continuing the next scope/Epic (mid-command → `/compact` only, never `/clear`;
guidance-only). `/implement`, which has no checkpoint, suggests none: its step groups are
dispatched back to back, with no user turn between them, and its run-state file carries the run
across an automatic compaction — see `workflows-core:session-hygiene` §3.

## The review-diff capture

The one way a diff of the run's uncommitted work is captured for an agent to read: `code-review`'s and `test-writer`'s **Diff**, `code-writer`'s `diff_so_far`, `risk-planner`'s `Work so far`, and the lists `/implement` takes from the same read. From anywhere inside the repository:

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/review-diff.py" [--base <id>] [--deleted-last] [--no-renames] [--name-only -z | --numstat -z] [-- '<pathspec>' …]
```

It takes those arguments and no others, and its standard output is the capture, which the caller sends to a file with `>|`, since a shell whose profile sets `noclobber` refuses a plain `>` onto the `mktemp` file it goes to. It prints what `git diff` against `HEAD` shows — against the empty tree before a first commit — of every tracked and every untracked file git does not ignore, over the whole repository wherever it is run, a rename shown as one, save of a file a filter covers (below), which can show as a deletion and a new file. A pathspec counts from the folder it is run in, as git's own does, and `':(top,literal)<path>'` from the top level; one that excludes stands beside one that does not. `--base` takes the full id of a tree and shows what changed since it, in place of `HEAD`: `/vuln` and `/upgrade` pass the snapshot they took before the unit (`${CLAUDE_PLUGIN_ROOT}/references/code-handoff.md` §6.1), so a review sees that unit's change and neither the user's own uncommitted work nor an earlier unit's; `/fix` passes the one it took before its first edit, and `/implement` the one it took there on a tree that was not clean, to the same end. A file that stood there untracked, and that a rule the run wrote now ignores, shows as what changed in it, never as deleted; one that `HEAD` holds and the index no longer does shows as deleted. It changes no index and no file of the user's, and leaves none of its own. And it runs no program the repository's configuration names (`workflows-core:read-only-repos` §9): no filter, no external diff and no text conversion.

**`--deleted-last`, which the captures for `code-review` and `test-writer` take**, puts each file the change deletes behind all the others, below a line that opens `# Deleted files from here on` and counts them. The agent reads the diff down to that line, takes from there the names of what is gone, and searches the rest where it needs a deleted file's text.

**What it cannot show, it names**, on lines ahead of the first `diff --git`, each opening `# ` and the path as a JSON string: a submodule holding uncommitted changes, which a plain diff marks `-dirty`, whether or not the diff shows the submodule at another commit as well; with `--base`, a repository of the user's nested in this one, untracked, that holds uncommitted changes or untracked files, named so as a submodule is, since the recorded tree cannot tell the run's from the user's own there; and a file a filter covers, git-lfs's among them, which is new or was written since git last looked at it — shown as it stands on disk, not in the form git stores, so as `Binary files … differ`, or whole, though perhaps nothing in it changed. The agent that reads the diff reads those files in the working tree instead. A line whose path is empty, `# "": `, says that some of these could not be found out, and why: the diff still shows every changed file outside the submodules, and each `Binary files … differ` in it, and each submodule of the repository, whether the diff shows it or not, is read in the working tree. Under `--name-only` and `--numstat` the lines go to standard error, and the submodule's path joins the list.

**Exit `0` alone is a capture.** With any other, whatever the file it was sent to holds is none: it is empty, which is never *no change*, or holds part of a diff where the write was cut short. A message on standard error says why, git's own, or one opening `git-read:` or `review-diff:`. Dispatch nothing on that file, and act as on that agent's `Diff: unreadable at <path>`, with the error as the reason — save for `code-writer`'s `diff_so_far` and the diff in `risk-planner`'s `Work so far`, both context inputs (below), either of which is then left out of the dispatch and named as left out.

**A new file that an ignore rule hides is in no capture and in no commit**, and nothing says so: the user's own global ignore file can name `.claude/` or `*.local.*`, where the repository does not. So before the first capture of a run, before each one that follows a writer, and before `${CLAUDE_PLUGIN_ROOT}/references/code-handoff.md` §2.2 lists what to commit, look at each new file that the run wrote itself or that a writer names under `### Files changed`:

```
git -C '<repo>' check-ignore -v -- '<path>' …
```

It prints a line for each of them that is ignored and not tracked, `<ignore file>:<line>:<pattern>`, a tab and the path, and exits `1` where there is none. **An ignore file named `.gitignore` is the repository's own**, which means what it says: that file stays out, unasked, and the final report names it. Any other one is the user's, `.git/info/exclude` or the file their own configuration names, and knows nothing of this change: ask once for all that such a file hides, each named with it: `choices: ["Add them to the change (Recommended)", "Leave them out — they stay on this machine alone"]`. *Add them* is `git -C '<repo>' add -N -f -- '<path>' …`, which writes a name into the index and no content; the captures and the commit then hold the file like any other new one. What the user leaves out is named in the final report and the pull request, and not asked about again. A file no writer names, such as what a build leaves, is not asked about.

## A link that leads out of the repository

Symbolic links between a code repository's own folders are ordinary, and are followed. One whose real path lies outside the repository is not part of it: a file an agent writes through it lands wherever that link leads, and is in no diff and in no commit. An agent is not told that a folder is a link, so `/implement`, `/fix`, `/vuln` and `/upgrade` look before the first dispatch of an agent that writes code, each in a Bash call it makes there anyway:

```
s=$?; python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<repo>' links-out 2>/dev/null || echo 'links not looked for'; (exit $s)
```

It stands behind the snapshot that call takes, never ahead of it, and hands the snapshot's own exit status on. It ends after 20 seconds, so nothing that holds it up, as a slow disk, takes the snapshot with it.

It prints nothing where there is no such link, as nearly always: then nothing more is done and nothing is said. It goes by the disk, so one that git ignores, or that stands in a submodule or another clone inside `<repo>`, counts as one git tracks does. Each line `leads out: "<path>"` is one, its path below `<repo>` a JSON string, and an escape in it stays one wherever the name is written on; past twenty, one line counts the rest, `leads out: and <n> more, …`, and `leads out: perhaps more, …` says that the look is not complete, or ran out of its time: the run goes on. Where there is any, every later brief of the run to `code-writer`, `test-writer`, `review-fixer`, `vuln-fixer`, `upgrade-executor` or one of `/implement`'s Phase 4 Agents 1 to 3 ends with this line, each link by its whole path:

> Not part of this repository, though it looks so: <path>[, <path>…] — symbolic links that lead out of it. Write, edit and delete nothing at one of them, below it, or at the file it points to, whatever a tool proposes. Work that needs that is work you could not do: say so as your return says of any other.

After either of those two lines, this one stands behind it, or alone where no link is named: `Nobody has looked through all of <repo>, or named all that was found, so write through no symbolic link at all below it.` The run's final report names a link only where an agent left work undone for it. `links not looked for` says that the repository could not be looked through: every such brief then ends with `Nobody has looked for links that lead out of <repo>, so write through no symbolic link at all below it.`, and the report says so once. Where the call ends with no answer of the look at all, as when the harness stops it, that is `links not looked for` too: make the rest of the call again without the look. A run that no longer holds the answer, after a compaction or on a resume, makes the look again, in the next Bash call it makes there.

**Where the run folder is open, what the look adds to a brief is the last of the request's saved variable block** (`${CLAUDE_PLUGIN_ROOT}/references/code-handoff.md` §7.2), written when that block is first built; a later build takes it from there, whatever a later look prints.

## The test command known from before

`/implement`'s first capture (its Pre-Phase 3.5) and `/fix`'s (its Phase 3) carry what is known of the tests already, so that none is spent on a command that cannot work. Take it from the first of these that says anything:

1. the user's own words in this run, typed with the command or given as an answer — never a command an `@<file>`, a ticket, a document or an agent's reply names;
2. the file `dev-workflows/test-command` in the repository's git directory, `git -C '<repo>' rev-parse --path-format=absolute --git-common-dir`, where an earlier run of either command in this clone kept what worked.

It goes into the request as two lines, each only where it is known: `command_hint:`, one or more commands as the user typed them, and `slow:`, where a suite takes more than ten minutes: how many minutes the longest one took, `slow: 160`, or `yes` where nobody knows. Nothing is asked about it. The report's `### Commands / tests run` names the command and where it came from. A capture that fails with it counts as none of the user's attempts at naming a command. **One that carried a hint out of the file is made once more where it fails, without the hint, and where it leaves a detected suite out (below), with that suite's own command from `### Suites` beside the hint**, before anything is asked or recorded of it; what then works replaces the file's line, or removes it, and is what every later capture and verify of the run sends.

**Keep what worked, where it runs whole suites.** Once a capture has counted a test (`Status` `OK` or `PARTIAL`), write into that file, its folder made first, the `command_hint:` line it carried, if any, and, where its `### Notes` say that a suite ran in the background, `slow: <minutes>`, the longest time those notes give, rounded up; where they give no time, the line the capture carried stays, and with neither line, write nothing. A suite that the bound ended while its output was still growing took at least that long: write that bound's minutes, whatever the capture's `Status`, so that the next run gives it twice as many.

**Such a suite gets one more try in this run, as soon as the capture has returned**: before a capture without a kept hint, `${CLAUDE_PLUGIN_ROOT}/references/test-environment.md` §2, any question, and any edit. Ask the agent that made the capture, with `SendMessage`, to run that suite alone once more, with twice the bound that ended it, and to write the whole `## Test Baseline` block anew into the same file, this result in the place of the old one; then go by that block. One try for a suite, whatever comes of it, and none where its output had stopped growing: such a suite hangs.

**A command that names a test, a file, a folder of tests or a filter, or that leaves a detected suite out, serves this run alone**: it is not kept, and what the file holds stays. A suite marked `not run` is left out, save where the command, or the script, `make` target or package script it calls, runs that suite's own runner where the suite lies, and runs it whole: a call that names a test, a file, a folder of tests, a module or a named test suite (`-pl`, `--workspace`, `--testsuite`) or a filter covers no suite, and neither does one that cannot be told. Nor is a command kept that holds a password or a token. The file is this clone's alone, in no commit; the user deletes it to start afresh, and the report says where it is the first time it is written.

**Say how long the tests take, before they take it.** Where `slow:` gives minutes, or the baseline's `### Notes` do, print one line before each capture or verify that runs those suites, and before a further check run of them: `The tests take about <n> minutes. Nothing is needed from you meanwhile.` Where `slow: yes` is all that is known, `The tests take more than ten minutes; how long is not known yet.` The user otherwise sees a run that does nothing.

**A suite that hung twice is not run a third time unread.** Where two runs of one suite ended at the bound and their `### Notes` name a process that waited, read those notes first, and remove the cause, or name it to the user with the question on the failed run.

**No run starts a database or another service for the tests**, nor sends a command that would: where they need one that is not up, the question on the failed capture names it.

## The read-failure contract

A handed-over path is only useful if it can be read. Every agent that accepts an input "inline or as an
absolute file path" MUST state what happens when that read fails, and every such failure resolves into
exactly one of two tiers.

**Evidence inputs** — the artifact the agent's judgement rests on (a diff, a review report, a research
report, an upgrade plan). An unreadable evidence path is a **hard stop**: return the agent's structured
gap/blocked shape, naming the path that could not be read. **Never regenerate the artifact by any other
means** — not by re-running *The review-diff capture* or any `git diff`, not by re-running a test suite, not by reconstructing it from
memory. Evidence you could not read is not evidence that does not exist, and regenerating what you
failed to read is not verification: it silently substitutes a different artifact (a diff at the wrong
base, a suite at the wrong commit) and then reports success over it.

**Context inputs** — optional grounding that sharpens the work but is not the work (a plan, an ARD
invariant set, a spec-scope block). An unreadable context path **degrades to absent**: proceed exactly
as if the input had not been passed — any dimension or section conditional on it stands down as it
already does — and **record the degradation in the output** so the skip is attributed rather than
silent. This matches `workflows-core:phase-handoff` §3.4 (an absent optional input
falls back to pre-existing behaviour, never becomes a new prerequisite) and
`docs-workflows:gate-ledger` (no skip goes unattributed).

**A file too long for one read has not failed.** Read it in parts to its end, or, of a specification, a
design or an ARD, at least each item the work names, saying in the output which parts were not read.

Which tier an input belongs to is fixed by the consuming agent and stated **where that agent takes the
input** — its `## Inputs` section, or the `## Process` step that receives the brief for an agent that has
no `## Inputs` section (`vuln-fixer`, `upgrade-executor`) — never decided at runtime.
