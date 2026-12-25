# /prompt

Logs a corrective interaction — a command anywhere in the plugin family produced something wrong and you're fixing it — then performs the correction directly.

## Who runs it

> **Correct through this command, not through a plain prompt.** Replying in the session and talking the model into a better answer gets you the better answer and nothing else. The same correction routed through `/prompt` gets you the identical fixed output *plus* a durable record of the path — the unsatisfactory result, your corrections, and the result you settled on — which is the signal the plugin is actually improved from. See [Session feedback](../reference/session-feedback.md).

`/prompt` runs outside the role pipeline, but it does report its cost: its cost phase **inherits the labels of the command it corrected**. Correcting a `/specify` output is priced as `specification`/`pe`; correcting a `/design` output as `planning`/`dev` — the cost of fixing a phase's output belongs to that phase. Correcting a `/security-workflows:scan` run takes its phase, `security-audit`, and records the role as `n/a`, since the scan's role lives in that run alone. With no target command it resolves to [`plugin-feedback`](../roles-and-phases.md#plugin-feedback)/`n/a`. [Workflow overview](../workflow.md#cross-cutting-commands) groups it under Plugin improvement, alongside [`/feedback`](feedback.md), [`/prompt-brainstorm`](prompt-brainstorm.md), and [`/prompt-grill-me`](prompt-grill-me.md). Of the three commands that capture a corrective interaction, `/prompt` is the one that just applies the fix — no hand-off, no interrogation. Run it whenever you correct a command's output yourself; logging the correction is what turns a one-off fix into signal the maintainer can act on for every other engineer hitting the same thing.

## Synopsis

```
/prompt <corrective request> [--skip-costs]
```

`--skip-costs` (or `$WORKFLOWS_SKIP_COSTS`, [`environment.md`](../reference/environment.md)) skips this run's session-cost entry, still advancing the checkpoint, and drops any deferred cost record a [ceded](../reference/session-cost.md#ceded-runs) [`/prompt-brainstorm`](prompt-brainstorm.md) or [`/prompt-grill-me`](prompt-grill-me.md) left pending in this session — naming each dropped record in its output rather than writing its entry; it is the only run flag this command applies — `--skip-feedback` and `--enforce-model` are reported ignored, since `/prompt` dispatches no `impl-maintenance` and invokes no model routing.

What you type after the command, once the run flag above is stripped, is the corrective request itself, captured **verbatim** as the User prompt block — never paraphrased — save that secrets, home-directory paths, non-public hosts, IP addresses and email addresses are replaced before it is written ([Session feedback](../reference/session-feedback.md#what-is-redacted)). Phase 1 infers which command's output you're correcting from recent context, asking only if genuinely ambiguous; if none applies, it records `n/a`.

Write the flag before or after the request, never inside it: a leading run of flag tokens and a trailing run of flag tokens are stripped, so a `--skip-costs` written in the middle of the request text itself is kept as part of the verbatim request, not read as a flag.

## What it needs

- **The request itself, verbatim** — the correction to apply, and the corrective-triple's User prompt block, verbatim save the redactions above.
- **Recent session context**, to infer the target `command` (or ask once if ambiguous). Where that context holds the one run this request corrects, its key keeps the specs checkout on that run's own unmerged branch, so the correction meets the copy that run wrote rather than the default branch's. **In a new session, or after `/clear`, write the key in the request** (`"ACME-1-01's specification: …"`): a key that names a folder of your specs repository, typed as the key or as the folder's whole name, does the same there. Without either, the run starts by moving the checkout to the default branch.
- **`$SPECS_PATH`** — for the feedback entry, the session-cost entry, and the specs-preflight/commit-artifacts bookkeeping; the correction itself is applied to your target files where they are, a document in your specifications repository among them.

## What it produces

Performs the correction directly against your target files. **It commits none of those edits: commit and push them yourself, or an open pull request merges without them.** The run's last lines, under `NOT COMMITTED:`, name each file the correction changed, its repository and its branch, and the `git add`, `git commit` and `git push` for them; the `Specs repo: committed …` line above them speaks of the feedback and cost entries alone. While another command's run in this session is still open on that branch, the lines name that run instead of the git commands.

**A document under review on another branch is not corrected here unsaid.** Where the document you name is absent from the checkout, or `origin` holds a newer copy of the branch you stand on, the run stops before anything is written and gives the lines that bring the right copy here, with the request to type again and the key or folder name that keeps the next run on that branch. Where the document stands here and a branch that is not merged changed it, the run asks: *Stop* and correct it on that branch, or correct the copy here, which leaves that branch without the correction. Where the branch you stand on changed the document too, it is corrected here with no question, and the run's end names the other branch. A branch that merged, by a squash or a rebase too, does not count. A document that stands under another folder's name on a branch, renamed there or here, is found all the same. The run asks `origin` which branches it has first, and says so where it could not. A branch that removed the document is named, and one whose name could mislead you or run something in a shell is counted and never shown.

It then appends an `origin: prompt` entry (Friction, User prompt verbatim with sensitive values redacted, Resolution — a one-line summary of the fix just applied) via the same specs-first ladder [Session feedback](../reference/session-feedback.md) describes, committed by the terminal `commit-artifacts` step, which pushes it unless the specs repository is on neither its default branch nor a branch the plugin created, has no `origin` that will take the push — none at all, one your git configuration does not push this branch to, one that deleted or refused the branch, or, on a branch the plugin created, one that does not have that branch yet — or the push would also publish commits other than the plugin's own session-file commits. On a specs repository whose default branch takes no push, they go to a session branch of your own instead, and you merge its pull request (the `workflows-core` environment page, *A specs repository whose default branch takes no push*). Otherwise, where the run's preflight had to stay on a plugin branch it would have left — one no key of the run names, or one already merged — and your checkout still stands there at the run's end, the terminal step lands the entry on the default branch instead, without moving your checkout, and pushes the default branch on the terms above; where it cannot land the entry, the entry stays in your working tree, held, and the run's `Specs repo:` line says what follows. And where you typed the command while another command's run in this session was still open on the branch your checkout stands on — one of the five logging commands (`/feedback`, `/prompt`, `/prompt-brainstorm`, `/prompt-grill-me` and [`/diagnose-session`](diagnose-session.md)), it does not first ask whether that run is finished, as every other command does — an entry committed on that branch is not pushed while that run stays open: that branch's next push carries it. The same holds where a command you typed after this one is still open there. If you stopped that run and never ended it, `/clear`, typing its command again with its key — the line saying that run is still open names it, where it took one; a command that asks first then asks, and answering *Finished or abandoned* ends it — or moving your checkout off that branch ends it.


A **session-cost entry** too, since this command reports its own spend: `phase`/`role` inherited from the target command — save a `/security-workflows:scan` target, whose phase is inherited and whose role is recorded as `n/a` — or [`plugin-feedback`](../roles-and-phases.md#plugin-feedback)/`n/a` when there is nothing to inherit. It lands beside the feedback entry under `$SPECS_PATH`, or in the keyless pending file — see [Session cost](../reference/session-cost.md).
## Gates

No reviewer and no fix cycle — `/prompt` **is** the fix, applied once, directly, with nothing downstream to re-check it. An empty request is asked for, and an answer that ends the run logs no entry: its cost entry is still written and committed. Beside the stop and the question on a document under review elsewhere, above, two things can still interrupt it: the specs-repo git guards (`specs-preflight`, `commit-artifacts`), and — since this command runs a cost phase and resolves a `key` — the offer to move this session's own pending cost entry to the PRD, made once where an earlier run of the session left one. A `prompt` entry itself is never silently skipped.

## Example

```
/workflows-core:prompt "design.md skipped the Alternatives considered section — add it back, listing the constraint each declined take optimised for"
```

The command applies the fix to `design.md` directly, on the branch `/design` handed it off on, takes `/design` from the session as the command it corrects, and logs the corrective triple — Friction, your verbatim request with any sensitive value redacted, and the one-line Resolution — to the PRD's feedback file. It ends on the three git commands that put the changed `design.md` on that branch.

## See also

- [Session feedback](../reference/session-feedback.md) — the entry format, including the two extra prose blocks a `prompt`-origin entry carries.
- [`/feedback`](feedback.md) — logs a standalone note with no corrective triple and no fix.
- [`/prompt-brainstorm`](prompt-brainstorm.md) and [`/prompt-grill-me`](prompt-grill-me.md) — the same corrective triple, explored with a brainstorming skill or interrogated inline instead of applied directly.
- [Workflow overview](../workflow.md#cross-cutting-commands) — where these four commands sit relative to the role pipeline.
- [References](../reference/references.md) — the shared specs-repository git reference, which holds the `specs-preflight` and `commit-artifacts` entry points this command runs.
