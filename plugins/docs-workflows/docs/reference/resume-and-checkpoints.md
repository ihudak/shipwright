# Resume and checkpoints

A pipeline command ends by doing two separate things: in its report it suggests — never performs — the right context action for what comes next, `/compact`, `/clear` or a session `/rename`, and then, in its terminal cost phase, it writes a small pointer file recording where things stand. The mechanism is shared across the family and belongs to the companion `workflows-core` plugin's session-hygiene reference; this page says what this plugin's eleven commands do with it, and names the other state a command here leaves between runs.

## Which commands write a resume pointer

Two, both on a PRD folder: [`/document`](../commands/document.md) in keyed mode and [`/release-notes`](../commands/release-notes.md). Each writes a new pointer of its own, `<PRD-dir>/dev-workflows/resume/<stamp>-<id8>.md`, in its terminal cost phase, Phase 11, on a run that takes the whole emitter tail — the five closing steps feedback, follow-ups, cost, the resume pointer and `commit-artifacts` — after its cost entry, so the pointer reflects the completed run, and before the terminal commit, so the pointer is committed and pushed with the run's other session files. No stop of either command takes that tail: each stop, and each answer that ends the run, takes the refusal tail — its cost entry, unless `--skip-costs`, and `commit-artifacts`, with no resume pointer — or, where its command says so, no tail at all, so a run that stops writes none. An Epic's run writes the pointer of the PRD folder above it. The write happens under `--skip-costs` too.

The others write none:

- **`/docs-init`, `/docs-audit`, [`/docs-write`](../commands/docs-write.md), [`/docs-capture`](../commands/docs-capture.md), [`/docs-verify`](../commands/docs-verify.md), [`/docs-drift`](../commands/docs-drift.md) and a standalone `/docs-brand`** run the resume-pointer step where they reach it, but resolve no PRD folder, so the shared rule's second rung applies: no file, and the printed `### Next step` is the record. An `--inline` `/docs-brand` has no tail of its own.
- **`/document` in direct mode** takes no address, so it has no PRD folder to anchor a pointer to, and is on the shared skip list.
- **`/docs-profile` and `/docs-serve`** have no resume step at all.

A run that found `$SPECS_PATH` misplaced, or found its environment changed since its preflight printed it ([Environment](environment.md)), writes no pointer either. Where `$SPECS_PATH` is not writable, the file is skipped with a one-line warning to set it.

## What it holds

Each pointer is a "last known position", written once by one run, never changed by a later one, and kept tiny. Its name is the UTC time of the write, as `YYYYMMDDTHHMMSSZ`, then eight letters and digits of the session's id, so the names sort by time:

```markdown
# Resume — <KEY>[ / <EPIC-KEY>] (<role>)

- **Last completed:** <command> <args> — <phase or 'command complete'> (<ISO datetime with its UTC offset>)
- **Artifact:** <relative path to the deliverable just written/committed, or 'none (read-only)'>
- **Next step:** <the exact next command from ### Next step, or 'PRD fully processed'>
- **Suggested session name:** <KEY>-<slug>-<role>
- **Carry-forward decisions:** <0–N one-line items; 'none' if none>
- **Read:** <the pointers this run read; 'none' if none>
```

**Written once, but nothing open is dropped.** A PRD folder's pointers are written by every run that writes one, of every Epic and every role under it, so before it writes, the run reads the folder's open pointers: each that no other pointer's *Read* line names, and the legacy `resume.md` where it stands, unless such a line names it with the *Last completed* datetime it holds now. Each item an open pointer carried, and each open item of its *Next step* that this run's *Next step* does not name, goes into the new *Carry-forward decisions* line, once however many open pointers carry it, unless it is settled — by this run, or by a check of what the item waits on that fetches and writes nothing: a merge, a push, a ticked follow-up or a later record of the command it asks for, among others. An item the check cannot settle is carried, never dropped. An item asking for a command keeps the `(waiting since <ISO datetime>)` it was first written with, the earliest where several pointers carry it. An open pointer the run cannot read is kept, adds nothing, its *Read* line included, and is named in the run's report. Anything secret or personal that could land in that line is redacted before writing: a pointer records what to do next, never a sensitive value.

**Pointers accumulate.** A run that writes a pointer never deletes or edits another, nor the legacy `resume.md`, so branches that each add one merge clean. They go only once a later pointer has superseded them and you run `/workflows-core:after-merge`, the one command that removes any: where a folder of the work you merged holds 20 or more superseded pointers, it offers a pull request that deletes those and nothing else. An open pointer always stays. The legacy `resume.md` is the one pointer per folder that earlier releases overwrote on every run; an older plugin version still installed elsewhere keeps writing it, and a current run reads it and never writes it.

In a fresh session, open the last file by name in `dev-workflows/resume/` to see what ran last, what it produced and what to run next, instead of scrolling back through a compacted or cleared transcript: it carries everything still open as of its run. Where two branches each added a pointer and both have merged, more than one can be open, and the newest lacks the other branch's items; the next run that writes a pointer reads every open one. A legacy `dev-workflows/resume.md`, which an earlier release on another machine still rewrites, is open too unless a pointer's *Read* line names it with the *Last completed* datetime it shows now: rewritten after the newest pointer, it may hold the latest position, so read it as well.

## The suggestion: `/compact`, `/clear` and `/rename`

Both commands end their report with a `### Context hygiene` block — guidance only, never run for you:

- **Keyed `/document`** suggests `/compact` before going on to `/release-notes` for the PRD, since that run is still the Dev's, and `/rename <PRD-ID>-<slug>-dev`.
- **`/release-notes`** suggests nothing where the PRD is fully processed, `/clear` before switching roles where an architecture or Epic phase is still pending for the PRD, and `/rename <PRD-ID>-<slug>-<role>`, `<role>` being `pm` on the early run and `dev` on the late one ([Roles and phases](../roles-and-phases.md)).

Direct-mode `/document`, `/docs-init`, `/docs-audit`, `/docs-write`, `/docs-capture`, `/docs-verify`, `/docs-drift`, `/docs-brand`, `/docs-profile` and `/docs-serve` print no such block.

## Checkpoints

- **The cost checkpoint.** Every cost-emitting run here advances a small local file, keyed by session id and never committed, that records where the last cost phase left off, so the next run's cost window starts there — `--skip-costs` included. [Session cost](session-cost.md) describes it.
- **`/docs-serve`'s run state.** `/docs-serve` records each server it starts in `.dev-workflows/docs-serve.state.json` in the documentation repository, keyed by the port the server bound, with its process, process group and log. A later `/docs-serve` reads it to find a server already running, and `--status` and `--stop` read it to report or end one. It is local bookkeeping: never staged, never committed, and kept out of `git status` by an ignore line for the file alone, since `.dev-workflows/` also holds the committed profile.
- **The backlog runs' unfinished units.** A unit that `/docs-write`, `/docs-capture` or `/docs-verify` did not commit leaves the files the run created for it — and, for `/docs-verify`, and for a *What's new* page `/docs-write` was assembling again, the page as the run left it, where that differs from the page you consented to — under `.dev-workflows/unfinished/<unit-id>/` in the documentation repository, or the next free `-2`, `-3` directory, where it can move them there safely. A file under a folder that is a symbolic link stays where it stands, and so does such a page where a symbolic link, or something that is no regular file, stands at its path, or where the move fails, as on a full disk; where `.dev-workflows` or `.dev-workflows/unfinished` is itself a link, or no directory, such a page is copied into the run's scratch directory instead. The report names each. The next run names each such directory and reads nothing in it: they block nothing, and no run resumes from them.
- **A user page's walk.** [`/docs-verify`](../commands/docs-verify.md) writes each answer into the page's walkthrough, `.dev-workflows/walkthroughs/<id>.yml`, as you give it, and where the unit does not move once the walk has begun, commits the walkthrough with its answers wherever it can, naming it in its report where it cannot. The next `/docs-verify <unit-id>` asks whether to take those answers — where the walkthrough's stamp still names the page as it stands — and walks only the steps, and asks only the claims to attest, that they leave open; after a claim answered *Can't tell*, whose record also blocks the unit with `claims-unresolved`, it does so once you clear that token.
- **A capture in the session.** [`/docs-capture`](../commands/docs-capture.md) writes each answer into the unit's record, `.dev-workflows/records/<id>.yml`, as you give it, and where the unit does not move once the walk has begun, commits the record wherever it can, naming it in its report where it cannot. The next `/docs-capture <unit-id>` on the branch that holds the record resumes it: it derives the steps from the code again, lines them up with the recorded answers, and asks only the steps left.

None of this plugin's commands keeps a session file to resume a half-finished run from: a walk's answers live in the walkthrough, and a capture's in its record, each a file of the documentation repository.

## See also

- [Session feedback](session-feedback.md) — the step that runs before the cost entry and the pointer.
- [Session cost](session-cost.md) — the cost entry the pointer follows, and the checkpoint it advances.
