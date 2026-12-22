# One resume pointer per run — design

Date: 2026-12-22. Status: approved by the user 2026-12-22; amended the same day (runs never delete — see *What a run removes*), the amendment approved.

## Intent and the why

`workflows-core:session-hygiene` §1 keeps one resume pointer per PRD folder, `<PRD-dir>/dev-workflows/resume.md` (`<BRD-dir>/…` on the BRD route; an Epic's run writes its parent PRD's), and every run of every Epic, role, person and Shipwright instance **overwrites the whole file**. On a specs repository many people and instances write to, two pull requests that both carry a `resume.md` commit for the same PRD always conflict: whichever merges second cannot. The user meets this constantly and resolves it by hand ("resolve conflicts, please"); it is the specs file that conflicts by far the most.

The family already avoids this shape elsewhere: cost entries are one file per session, "so no merge conflicts across many teams or one person's N sessions" (`cost-emission`). And it already knows `resume.md` conflicts: `session-branch.py` settles `dev-workflows/resume.md` whole in its own merges — a workaround for session-branch mode only, which a pull request on a hosting service never gets (a hosting service ignores `.gitattributes` merge drivers when it decides mergeability).

So the fix belongs where the pointer is written, not in a conflict resolver after the fact.

## Goals

- No two runs ever write the same pointer file, and no pointer file is ever changed after it is written, so a pointer never causes a merge conflict — across people, instances, sessions, or two independent units one session works on while the first one's pull request is open.
- No open item is lost: every unsettled item any pointer in the folder carries reaches the next pointer written there.
- The folder is cleaned up by the after-merge command (designed separately), never by a run.
- A person starting a fresh session can still find where to pick up.

## Non-goals

- A merge-conflict resolver command. Considered and dropped: with `resume.md` fixed, the user's other specs conflicts are rare, and asking the session to resolve them stays the way to handle them.
- The after-merge command (designed separately; `/fix` has since landed). It owns pruning pointers, including the legacy `resume.md`; this design only states what it may rely on.
- Changing what a pointer holds (its template's lines, its settle checks, redaction) — only where it lives, what a run reads before writing, and what it removes.

## Anti-goals

- A deletion that can meet a modification of the same file on another branch (a modify/delete conflict, or, in session-branch mode, a replay that drops the newer version).
- A run that deletes a pointer and adds a near-copy of its content: two branches doing so for the same pointer conflict as `rename/rename`.
- Dropping an open item because the file it was in went away.

## Constraints

- `specs-repo-git` §2.1's tier-1 shape `<specs-root>/{specs|specifications|vis}/**/dev-workflows/**` already admits `dev-workflows/resume/<name>.md` and its removal; staging is by enumeration with `update-index --add --remove`, so a removed pointer is staged by the existing machinery. No new path shape.
- The write goes through `specs_git_tail.py`'s `tail resume` (`_resume`) and its seam (`_write_entry`); a deletion goes through the same seam's rules (no link, under `$SPECS_PATH`, not report-only, not `misrooted`).
- The run keeps the judgement, the script makes the writes (`.claude/rules/workflows-core-tail.md` invariant 1): which items are settled stays the run's.
- Mixed versions coexist for a while: instances on an older plugin keep overwriting the legacy `resume.md` and read only it.
- A unit whose inputs are in an open pull request already cannot start: `require-on-main` stops it. Independent units can, and do — `/design` for two Epics, `/specify` for one and `/design` for another, `/implement` while its own pull request is open — which is why one file per session still conflicts and one per run does not.
- "Prose is executed": every command that says "write/overwrite `<PRD-dir>/dev-workflows/resume.md`" must say the new thing. Mentions today: 194 of `resume\.md` in 54 files under `plugins/` (CHANGELOGs excluded), 6 in 3 files under `.claude/rules/`, 8 in `docs/maintainers/rationale.md` (`grep -ro 'resume\.md' <scope> | grep -v CHANGELOG | wc -l`, run 2026-12-22 on `origin/main` a92764081). Not every mention changes — the name stays meaningful for the legacy file — so the sweep dispositions each.

## Approaches

- **A1. One pointer per run, written once — chosen.** Each run writes a new file and never changes or deletes any pointer. No shared file, no modification, no deletion by a run, so neither a two-writer conflict, a modify/delete, nor a rename pairing is possible.
- **A2. One pointer per session, overwritten by that session's later runs.** The user's first pick; the builder check showed it still conflicts: one session's runs on two independent units, each on its own branch cut from a default branch without the other's pointer, both add `resume/<session>.md` with different content. It also needs an age gate on deletion, and that gate misjudges on a stale branch (a run on a branch cut days ago deletes a pointer whose active session has a newer copy on the default branch), and session-branch mode's replay cannot settle a delete against a modify without either refusing the sync or dropping the newer copy.
- **B. One pointer per Epic and role.** Few, readable files, but conflicts whenever two instances work the same Epic in the same role.
- **C. Keep one file, stop committing it.** The pointer stops being shared across people, machines and per-container clones.
- (Rejected outright: keep the shared file and resolve its conflicts by rule — the hosting service still shows every conflict, and the user still has to act.)

## The design

### Where a pointer is written

`<PRD-dir>/dev-workflows/resume/<stamp>-<id8>.md`:

- `<stamp>` — the UTC time of the write, `YYYYMMDDTHHMMSSZ`, as `date -u +%Y%m%dT%H%M%SZ` prints it immediately before the write (§1, *Location*) — its own reading, not the one §1's command check takes — so names sort by time and the newest pointer is the last name.
- `<id8>` — a uniquifier: the first eight characters of `CLAUDE_CODE_SESSION_ID` where it is set, else eight random lowercase hex characters. It only keeps two runs of the same second apart; nothing matches it against a cost file.

The file is created, never overwritten: where the name already stands, the write is refused (it cannot happen by construction; a refusal is reported like any failed write). The location tiers of §1 (*Location*) are otherwise unchanged: no PRD dir → no file; not writable → the `⚠ could not persist a resume pointer` line.

### What a run reads before writing

§1's *Read the pointer you overwrite first* becomes **read the folder's open pointers** (*Read the folder's open pointers first*). Each pointer gains a template line, `- **Read:** <names>`: the file names of the per-run pointers its run read, and `resume.md (<that file's Last completed datetime, as it reads>)` where it read the legacy file, or `none`. A run reads only the frontier, in the working tree: each `dev-workflows/resume/*.md` that no other readable pointer of the folder lists in its *Read* line, and the legacy `dev-workflows/resume.md` where it stands, unless a readable pointer lists `resume.md` with the datetime that file's *Last completed* holds now, the same text (an older plugin version keeps rewriting it, so a changed datetime makes it frontier again). A superseded pointer — a per-run one another readable pointer lists, or the legacy file while its *Last completed* datetime is the same text a readable pointer recorded for it — is skipped whole: its open items reached the pointer that read it, carried or settled there. Without this, an item a later run settled itself (a *Next step* `/create-ard X`, settled by the `/create-ard` run that wrote the next pointer, which leaves no dated record the command check reads) would be read again from the earlier pointer and carried again, since no pointer is ever deleted. Each open item of each frontier pointer — its carry-forward items, and each open item of its *Next step* this run's *Next step* does not name — goes through the existing settle checks unchanged, and every unsettled one is carried into this run's pointer once: two pointers carrying the same item (the same line, its `(waiting since …)` marker aside) yield one carried line, keeping the **earliest** waiting datetime, so merging pointers never makes an item look newer than it is. A pointer that cannot be read or parsed lists nothing, so it supersedes nothing (erring to carrying); it contributes nothing, is kept, is left out of the new pointer's *Read* line, and is named in the run's report.

The newest pointer therefore holds everything still open in what its run saw, and the frontier together holds everything open. Two runs on parallel branches each carry what they saw and each list what they read; once both merge, both are frontier and the next run reads both.

### What a run removes

**Nothing.** A run never deletes or edits a pointer — no per-run one, and not the legacy `resume.md`.

*Why (the amendment).* The first version of this design had each run delete, after writing, the pointers it carried from. The Task 1 review showed, and the controller reproduced with `git merge-tree` (git 2.54), that two branches which each delete the same pointer and add a pointer holding its carried items conflict: git pairs the deletion with the near-copy as a rename, and two renames of one file to two names are `CONFLICT (rename/rename)`. A hosting service's merge detects renames the same way, and `.gitattributes` cannot turn that off. Three shapes merge clean, all measured the same day: both sides only add; one side only deletes while the other only adds; both sides delete the same file and add nothing. So pruning is safe only in a change that adds no pointer: the after-merge command's, which writes none. The user approved moving cleanup there.

*What that costs.* Pointers accumulate between cleanups, one per run; each run reads every pointer's *Read* line to find the frontier, and the frontier's items. They are small, and the newest holds everything still open in what its run saw. One item can also stay longer than it needs, erring to carrying: an item a run on one branch settled itself, leaving no record the command check reads, while a sibling branch's pointer, whose run never read that run's pointer, carries it — after both merge, the sibling's pointer is open and the item is carried again until that command runs again and writes a pointer here (§1 lists it among the items that stay longer than they need). The single file conflicted in that case instead, so this is no regression.

*What the after-merge command may rely on* (its own design decides how it prunes): pointers are never modified after they are written; their names sort by time; the newest on the default branch carries every item open in what its run saw; a per-run pointer another readable pointer lists as read is superseded, its items in the pointer that read it; the legacy `resume.md` is superseded only while its *Last completed* datetime is the same text a readable pointer recorded for it in its *Read* line — an older release that rewrites the file changes that datetime and makes it open again, so a listed legacy file is not thereby safe to delete; and a deletion that adds no pointer in the same change merges clean against any run's add. One rule binds the pruning: **deleting a pointer that lists others reopens every pointer only it listed**, and their items, already carried or settled, come back. So the cleanup deletes a pointer only together with every pointer it lists — a set closed under *Read* — or works oldest first, deleting a pointer only once no pointer it lists still stands. Either way an open pointer — one no readable pointer lists — holds items no other pointer carries, so deleting it drops them.

### Finding where to pick up

The user-facing docs say: open the last file by name in `dev-workflows/resume/`; it carries everything still open as of its run. The run's own `### Next step` still prints as today.

### Session-branch mode

`session-branch.py`'s handling of the legacy file stays. A per-run pointer is only ever added by a run, so a replay meets an add on one side or on both (different names); the later pruning meets a delete on one side over an unchanged file, or on both. Selftests pin each (plan Task 1).

## Residual conflict cases (stated to the user)

1. **The transition.** Older-version instances keep overwriting the legacy `resume.md` and conflict with each other on it as today, until they update. A new-version run never writes it, so it adds no conflict on it.

Any other specs conflict is handled as today, by asking the session to resolve it.

## Decided

- One pointer per run, written once and never modified: `resume/<stamp>-<id8>.md`.
- A run reads every pointer, carries the deduplicated union of unsettled items (earliest waiting datetime kept), and writes its own. It deletes nothing.
- The legacy `resume.md` is read, never written, never deleted by a run.
- No conflict-resolver command. Pruning pointers is the after-merge command's.

## Calls made in writing this up (for the user to check)

- `<id8>` from `CLAUDE_CODE_SESSION_ID`, random hex where unset — no transcript resolution in `tail resume`, and no link to the cost file's id.
- An unreadable pointer is kept and reported, never deleted.

## Left to the builder

- The exact rewrite of §1 (*Location*, *Read the pointer you overwrite first*, the template's intro) and of the generated `reference-parts/session-hygiene/` parts (regenerated, never edited: `.claude/rules/gates-reference-parts.md`).
- `_resume`'s new inputs and outputs: whether the run passes the list of pointers it carried from, or the call lists the folder itself and returns what it found for the run to judge; the `removed` list; the create-only write. Its selftests in the `tail_resume` group (`tr_`), with a mutant.
- The session-branch selftests above.
- The claim sweep over every statement of "one pointer per folder" / "overwritten by each run" across the scope above, by phrase, with before/after counts (`.claude/rules/claim-sweep.md` refinements 7 and 8), including the four `resume-and-checkpoints.md` pages and the `environment.md` pages.
- Versions, CHANGELOGs and the coupling bullet for every plugin whose files change (`.claude/rules/plugin-updates-coupling.md`).
