# /prompt-grill-me

Logs a corrective interaction, then grills the fix inline with a bounded (≤5-question) interrogation — self-contained, no plugin dependency.

## Who runs it

`/prompt-grill-me` runs outside the role pipeline and, alone with [`/prompt-brainstorm`](prompt-brainstorm.md) among the four feedback commands, **defers** its cost entry rather than writing one itself. Its Phase 3 is a long interactive grill that [cedes the session](../reference/session-cost.md#ceded-runs), so the expensive part of the run happens after this command's last controllable step, and a cost line written here would price only the logging prologue. Phase 2 therefore records the labels the entry will carry, and the next cost-emitting run in the session writes it — attributed to the phase whose output you were correcting, not to whatever you happened to run next — unless `--skip-costs` applies, to this run (the record is marked `"skip": true` and no entry is written for it) or to that next run (which drops the record unreplayed). [Workflow overview](../workflow.md#cross-cutting-commands) groups it under Plugin improvement, alongside [`/feedback`](feedback.md), [`/prompt`](prompt.md), and [`/prompt-brainstorm`](prompt-brainstorm.md). Reach for this one when a correction deserves more scrutiny than a one-shot fix but doesn't need a full brainstorming session — same logging, a short interrogation instead. Logging every correction here, not only the dramatic ones, is what lets the maintainer see the same friction recurring across engineers.

## Synopsis

```
/prompt-grill-me <corrective request> [--skip-costs]
```

`--skip-costs` (or `$WORKFLOWS_SKIP_COSTS`, [`environment.md`](../reference/environment.md)) writes the deferred record (described under What it produces below) with `"skip": true`, so the next cost-emitting run in the session still carves this segment out of its own window and then writes no entry for it; it is the only run flag this command applies — `--skip-feedback` and `--enforce-model` are reported ignored, since `/prompt-grill-me` dispatches no `impl-maintenance` and invokes no model routing.

What you type after the command, once the run flag above is stripped, is the corrective request, captured **verbatim** as the User prompt block — save that secrets, home-directory paths, non-public hosts, IP addresses and email addresses are replaced before it is written ([Session feedback](../reference/session-feedback.md#what-is-redacted)). Phase 1 infers the target command from recent context, asking only if genuinely ambiguous; if none applies, it records `n/a`.

Write the flag before or after the request, never inside it: a leading run of flag tokens and a trailing run of flag tokens are stripped, so a `--skip-costs` written in the middle of the request text itself is kept as part of the verbatim request, not read as a flag.

## What it needs

- **The request itself, verbatim** — the correction to interrogate, and the corrective-triple's User prompt block, verbatim save the redactions above.
- **Recent session context**, to infer the target `command`. Where that context holds the one run this request corrects, its key keeps the specs checkout on that run's own unmerged branch, so the correction meets the copy that run wrote rather than the default branch's. **In a new session, or after `/clear`, write the key in the request** (`"ACME-1-01's specification: …"`): a key that names a folder of your specs repository, typed as the key or as the folder's whole name, does the same there. Without either, the run starts by moving the checkout to the default branch.
- **`$SPECS_PATH`** — for the specs-preflight/commit-artifacts bookkeeping, and for the document you correct where it is one of your specifications repository.
- **No plugin dependency.** Unlike [`/prompt-brainstorm`](prompt-brainstorm.md), which hands off to the separate `superpowers` plugin's `brainstorming` skill, this command's grill runs entirely on the grilling technique `workflows-core` bundles — nothing outside `workflows-core` is required.

## What it produces

An `origin: prompt` entry (Friction, User prompt verbatim with sensitive values redacted, Resolution fixed at `Grilled the fix inline`), appended via the ladder [Session feedback](../reference/session-feedback.md) describes. **A deferred session-cost record too** — written in Phase 2 alongside the feedback entry, carrying the labels the cost entry will take. It is local and never committed; the next cost-emitting run in the session turns it into a real entry, attributed to the phase whose output you were correcting — unless `--skip-costs` applies, to this run (the record is marked `"skip": true` and no entry is written for it) or to that next run (which drops the record unreplayed). See [Session cost](../reference/session-cost.md#spend-a-command-cannot-measure-itself). **The terminal `commit-artifacts` step runs inside Phase 2, before the Phase 3 grill** — not after — because the grill is interactive and may run long, and a commit placed after it would never execute. Phase 3 then interrogates the correction directly: one question at a time, capped at 5 (the highest Impact×Uncertainty questions about the fix), with any leftover high-impact gap named at the end rather than pursued further. The entry is written before the grill, so it holds your request and not the outcome: the run's closing message says what changed, and that `/workflows-core:feedback <the outcome>` logs it.

**The command commits no fix the grill leads to.** It says so before the first question, and at the end lists, under `NOT COMMITTED:`, each file the fix changed, its repository and its branch, and the git commands that commit and push them. Until you run them, an open pull request of that branch merges without the fix.

**A document under review on another branch is not corrected here unsaid.** Where the document you name is absent from the checkout, or `origin` holds a newer copy of the branch you stand on, the run stops before anything is written and gives the lines that bring the right copy here, with the request to type again and the key or folder name that keeps the next run on that branch. Where the document stands here and a branch that is not merged changed it, the run asks: *Stop* and correct it on that branch, or correct the copy here, which leaves that branch without the correction. Where the branch you stand on changed the document too, it is corrected here with no question, and the run's end names the other branch. A branch that merged, by a squash or a rebase too, does not count. A document that stands under another folder's name on a branch, renamed there or here, is found all the same. The run asks `origin` which branches it has first, and says so where it could not. A branch that removed the document is named, and one whose name could mislead you or run something in a shell is counted and never shown.

## Gates

No reviewer — the bounded grill itself is the only structure, and it is bounded on purpose: it stops at 5 questions rather than running to convergence the way `/create-prd`'s or `/design`'s relentless grills do. An empty request is asked for, and an answer that ends the run logs no entry.

## Example

```
/workflows-core:prompt-grill-me "the /epics draft put an acceptance criterion under the wrong Epic"
```

The command logs the corrective triple, commits it to the specs repo immediately, then interrogates the fix inline — at most 5 questions — following the embedded grilling technique.

## See also

- [Session feedback](../reference/session-feedback.md) — the entry format, including the two extra prose blocks a `prompt`-origin entry carries.
- [`/feedback`](feedback.md) — logs a standalone note with no corrective triple.
- [`/prompt`](prompt.md) — the same corrective triple, applied directly with no interrogation.
- [`/prompt-brainstorm`](prompt-brainstorm.md) — the same corrective triple, explored with the separate `superpowers:brainstorming` skill instead of grilled inline.
- [Workflow overview](../workflow.md#cross-cutting-commands) — where these four commands sit relative to the role pipeline.
- [References](../reference/references.md) — the shared specs-repository git reference, which holds the `specs-preflight`/`commit-artifacts` entry points and explains why this command's commit runs before its final phase rather than after.
