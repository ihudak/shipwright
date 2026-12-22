# One resume pointer per run — design

Date: 2026-12-22. Status: approach approved by the user; design for approval.

## Intent and the why

`workflows-core:session-hygiene` §1 keeps one resume pointer per PRD folder, `<PRD-dir>/dev-workflows/resume.md` (`<BRD-dir>/…` on the BRD route; an Epic's run writes its parent PRD's), and every run of every Epic, role, person and Shipwright instance **overwrites the whole file**. On a specs repository many people and instances write to, two pull requests that both carry a `resume.md` commit for the same PRD always conflict: whichever merges second cannot. The user meets this constantly and resolves it by hand ("resolve conflicts, please"); it is the specs file that conflicts by far the most.

The family already avoids this shape elsewhere: cost entries are one file per session, "so no merge conflicts across many teams or one person's N sessions" (`cost-emission`). And it already knows `resume.md` conflicts: `session-branch.py` settles `dev-workflows/resume.md` whole in its own merges — a workaround for session-branch mode only, which a pull request on a hosting service never gets (a hosting service ignores `.gitattributes` merge drivers when it decides mergeability).

So the fix belongs where the pointer is written, not in a conflict resolver after the fact.

## Goals

- No two runs ever write the same pointer file, and no pointer file is ever changed after it is written, so a pointer never causes a merge conflict — across people, instances, sessions, or two independent units one session works on while the first one's pull request is open.
- No open item is lost: every unsettled item any pointer in the folder carries reaches the next pointer written there.
- The folder cleans itself up without a separate command.
- A person starting a fresh session can still find where to pick up.

## Non-goals

- A merge-conflict resolver command. Considered and dropped: with `resume.md` fixed, the user's other specs conflicts are rare, and asking the session to resolve them stays the way to handle them.
- The after-merge command (designed separately, after `/fix` lands). It does not touch pointers.
- Changing what a pointer holds (its template's lines, its settle checks, redaction) — only where it lives, what a run reads before writing, and what it removes.

## Anti-goals

- A deletion that can meet a modification of the same file on another branch (a modify/delete conflict, or, in session-branch mode, a replay that drops the newer version).
- Dropping an open item because the file it was in went away.

## Constraints

- `specs-repo-git` §2.1's tier-1 shape `<specs-root>/{specs|specifications|vis}/**/dev-workflows/**` already admits `dev-workflows/resume/<name>.md` and its removal; staging is by enumeration with `update-index --add --remove`, so a removed pointer is staged by the existing machinery. No new path shape.
- The write goes through `specs_git_tail.py`'s `tail resume` (`_resume`) and its seam (`_write_entry`); a deletion goes through the same seam's rules (no link, under `$SPECS_PATH`, not report-only, not `misrooted`).
- The run keeps the judgement, the script makes the writes (`.claude/rules/workflows-core-tail.md` invariant 1): which items are settled stays the run's.
- Mixed versions coexist for a while: instances on an older plugin keep overwriting the legacy `resume.md` and read only it.
- A unit whose inputs are in an open pull request already cannot start: `require-on-main` stops it. Independent units can, and do — `/design` for two Epics, `/specify` for one and `/design` for another, `/implement` while its own pull request is open — which is why one file per session still conflicts and one per run does not.
- "Prose is executed": every command that says "write/overwrite `<PRD-dir>/dev-workflows/resume.md`" must say the new thing. Mentions today: 194 of `resume\.md` in 54 files under `plugins/` (CHANGELOGs excluded), 6 in 3 files under `.claude/rules/`, 8 in `docs/maintainers/rationale.md` (`grep -ro 'resume\.md' <scope> | grep -v CHANGELOG | wc -l`, run 2026-12-22 on `origin/main` a92764081). Not every mention changes — the name stays meaningful for the legacy file — so the sweep dispositions each.

## Approaches

- **A1. One pointer per run, written once — chosen.** Each run writes a new file and never changes it. No shared file, no modification after writing, so neither a two-writer conflict nor a modify/delete is possible. A run deletes the pointers it read and carried from at once.
- **A2. One pointer per session, overwritten by that session's later runs.** The user's first pick; the builder check showed it still conflicts: one session's runs on two independent units, each on its own branch cut from a default branch without the other's pointer, both add `resume/<session>.md` with different content. It also needs an age gate on deletion, and that gate misjudges on a stale branch (a run on a branch cut days ago deletes a pointer whose active session has a newer copy on the default branch), and session-branch mode's replay cannot settle a delete against a modify without either refusing the sync or dropping the newer copy.
- **B. One pointer per Epic and role.** Few, readable files, but conflicts whenever two instances work the same Epic in the same role.
- **C. Keep one file, stop committing it.** The pointer stops being shared across people, machines and per-container clones.
- (Rejected outright: keep the shared file and resolve its conflicts by rule — the hosting service still shows every conflict, and the user still has to act.)

## The design

### Where a pointer is written

`<PRD-dir>/dev-workflows/resume/<stamp>-<id8>.md`:

- `<stamp>` — the run's UTC clock reading at the write, `YYYYMMDDTHHMMSSZ` (the instant §1's command check already reads with `date -u`, written compactly), so names sort by time and the newest pointer is the last name.
- `<id8>` — a uniquifier: the first eight characters of `CLAUDE_CODE_SESSION_ID` where it is set, else eight random lowercase hex characters. It only keeps two runs of the same second apart; nothing matches it against a cost file.

The file is created, never overwritten: where the name already stands, the write is refused (it cannot happen by construction; a refusal is reported like any failed write). The location tiers of §1 (*Location*) are otherwise unchanged: no PRD dir → no file; not writable → the `⚠ could not persist a resume pointer` line.

### What a run reads before writing

§1's *Read the pointer you overwrite first* becomes **read every pointer in the folder**: each `dev-workflows/resume/*.md` in the working tree, and the legacy `dev-workflows/resume.md` where it stands. Each open item of each — its carry-forward items, and each open item of its *Next step* this run's *Next step* does not name — goes through the existing settle checks unchanged, and every unsettled one is carried into this run's pointer once: two pointers carrying the same item (the same line, its `(waiting since …)` marker aside) yield one carried line, keeping the **earliest** waiting datetime, so merging pointers never makes an item look newer than it is. A pointer that cannot be read or parsed contributes nothing, is kept, and is named in the run's report.

The newest pointer therefore holds everything still open in what its run saw. Two runs on parallel branches each carry what they saw; once both merge, the next run reads both.

### What a run removes

After its own pointer is written — never before, and never where that write failed — a run deletes:

- **Each per-run pointer it read and carried from.** Safe at once, with no age test: no pointer is ever modified after it is written, so a deletion can meet only another deletion (no conflict), and a stale branch's copy of a pointer is identical to every other copy. The deletion and the pointer carrying its items land in the same commit, so on the default branch they arrive together when that commit's pull request merges.
- **The legacy `resume.md`, under two tests**, because older-version instances still modify it: its working-tree content equals `<default-ref>`'s copy (the ref the run's preflight resolved, read with `git show`, write-free), so the run is not deciding from a stale copy; and its *Last completed* datetime is more than **7 days** before this run's clock reading, so no active older-version session is likely still changing it on an open pull request. Where either test fails, or the datetime cannot be read, the run reads it and leaves it.

Never deleted: this run's own pointer, and a pointer that could not be read. Deletions go through the seam's rules and are returned in the call's JSON (`removed`), so `commit-artifacts` stages them and the report names them.

### Finding where to pick up

The user-facing docs say: open the last file by name in `dev-workflows/resume/`; it carries everything still open as of its run. The run's own `### Next step` still prints as today.

### Session-branch mode

`session-branch.py`'s handling of the legacy file stays. A per-run pointer is never modified after it is written, so a replay meets at most an add on one side, or a delete on one side with the other side unchanged from the base; the builder confirms the class `dev-workflows/resume/*.md` falls in (`_BLOCK_RE`) settles both cleanly, and adds a selftest for each.

## Residual conflict cases (stated to the user)

1. **The transition.** Older-version instances keep overwriting the legacy `resume.md` and conflict with each other on it as today, until they update. A new-version run never writes it, and deletes it only under the two tests above, so it adds no conflict on it.
2. Two runs deleting the same pointer: a delete/delete is no conflict.

Any other specs conflict is handled as today, by asking the session to resolve it.

## Decided

- One pointer per run, written once and never modified: `resume/<stamp>-<id8>.md`.
- A run reads every pointer, carries the deduplicated union of unsettled items (earliest waiting datetime kept), writes its own, then deletes every per-run pointer it carried from.
- The legacy `resume.md` is read, never written, and deleted only when its copy matches `<default-ref>`'s and it is more than 7 days old.
- No conflict-resolver command; the after-merge command is separate and does not touch pointers.

## Calls made in writing this up (for the user to check)

- `<id8>` from `CLAUDE_CODE_SESSION_ID`, random hex where unset — no transcript resolution in `tail resume`, and no link to the cost file's id.
- An unreadable pointer is kept and reported, never deleted.
- The legacy file's two tests read `<default-ref>` with `git show`; `tail resume` gains that one read.

## Left to the builder

- The exact rewrite of §1 (*Location*, *Read the pointer you overwrite first*, the template's intro) and of the generated `reference-parts/session-hygiene/` parts (regenerated, never edited: `.claude/rules/gates-reference-parts.md`).
- `_resume`'s new inputs and outputs: whether the run passes the list of pointers it carried from, or the call lists the folder itself and returns what it found for the run to judge; the `removed` list; the create-only write. Its selftests in the `tail_resume` group (`tr_`), with a mutant.
- The session-branch selftests above.
- The claim sweep over every statement of "one pointer per folder" / "overwritten by each run" across the scope above, by phrase, with before/after counts (`.claude/rules/claim-sweep.md` refinements 7 and 8), including the four `resume-and-checkpoints.md` pages and the `environment.md` pages.
- Versions, CHANGELOGs and the coupling bullet for every plugin whose files change (`.claude/rules/plugin-updates-coupling.md`).
