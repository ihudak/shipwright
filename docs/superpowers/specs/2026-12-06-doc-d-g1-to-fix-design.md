# DOC-D-G1 fix batch: eight of the ten to-fix entries

Date: 2026-12-06. Status: **draft, for review.** The maintainer's approvals of 2026-12-06 bind it. They are recorded in the session's memory and restated in *The approvals* below. Base: `main` at `745c8d5c3` (`docs-workflows` 1.50.0, `workflows-core` 1.109.4). Every `file:line` citation is at that commit. Anything not grounded in a citation is marked *assumption*. Each decision `F<n>-D<m>` is the author's. The questions at the end are the maintainer's.

This batch fixes eight of the ten entries under *From DOC-D-G1* in `docs/superpowers/to-fix.md` (TF:258-311). The other two, VERIFIED-NO-DRAFTED and CAPTURE-STALE, are lifecycle edges back. They go to the next track's design, DOC-D-G2's `/docs-drift`, which the maintainer reviews. This batch does not touch them.

The three DOC-D-G1 designs are this one's parents and its model of form. Where this design changes one of their approved decisions, *Departures* names the change and the approval behind it.

## Terms and abbreviations

**Terms.**

- **A backlog run** is a run of `/docs-write`, `/docs-verify` or `/docs-capture`. Each takes the documentation backlog's units one at a time and moves each unit it finishes (P:13).
- **A unit** is one entry of the backlog, `.dev-workflows/docs-backlog.yml`: one page to write.
- **The base** is the documentation repository's default branch. `backlog-lines.py moved` reads it as `origin/<base>`, and also reads the local `<base>` where that holds commits `origin/<base>` lacks (BL:45-58).
- **The base read** is the `moved` call a backlog run makes before its consent. It says which units the base, or another unmerged branch, has moved.
- **A record** is the account an interactive capture keeps of the steps a person has answered, at `.dev-workflows/records/<unit-id>.yml` (EC:137). A record changes no status, so only a read of the ref that holds it shows a capture in flight (S3-D9).
- **A walk** is `/docs-verify` asking a person one question per walkthrough step, on a user page.
- **An uncoverable claim** is a claim on a user page that no step of the five walk verbs can observe. `walkthrough-composer` marks it so, with a reason (WC:72-77).
- **GIT-G1** is the family's git-discipline track. Its files — `workflows-core:phase-handoff`, `workflows-core:specs-repo-git`, their rules files, and each producer command's handoff lines — change only with the maintainer's approval by name. A truth-only fix is the exception: for DOC-D-G1 the maintainer gave a standing approval to make a plainly false GIT-G1 sentence true, each such edit named in the pull request.
- **A truth edit** is an edit whose only purpose is to make a false sentence true again, after an approved change made it false.

**Abbreviations.** Paths are under `plugins/docs-workflows/` unless named.

| | Path or meaning |
|---|---|
| **TF** | `docs/superpowers/to-fix.md` |
| **P**, **P-D1** to **P-D17** | the parent design, `docs/superpowers/specs/2026-11-17-doc-d-g1-docs-iteration-design.md`, and its decisions |
| **S2**, **S2-D1** to **S2-D15** | sub-project 2's design, `docs/superpowers/specs/2026-11-17-doc-d-g1-sp2-docs-verify-design.md` |
| **S3**, **S3-D1** to **S3-D21** | sub-project 3's design, `docs/superpowers/specs/2026-11-28-doc-d-g1-sp3-docs-capture-design.md` |
| **DW**, **DV**, **DC**, **RN**, **AUD** | `commands/docs-write.md`, `commands/docs-verify.md`, `commands/docs-capture.md`, `commands/release-notes.md`, `commands/docs-audit.md` |
| **BL** | `scripts/backlog-lines.py` |
| **BR**, **UB** | `references/docs-iteration/backlog-run.md`, `references/docs-iteration/unit-brief.md` |
| **EC**, **BF**, **CM** | `references/docs-audit/evidence-contract.md`, `backlog-format.md`, `coverage-model.md` |
| **FH**, **GL** | `references/finish-and-handoff.md`, `references/gate-ledger.md` |
| **RNT**, **ST**, **PS** | `references/release-note-types.md`, `references/docs-workflow/scaffold-tree.md`, `references/docs-profiles/docs-profile-schema.md` |
| **WC** | `agents/walkthrough-composer.md` |
| **PH** | `plugins/workflows-core/references/phase-handoff.md` |
| **BKR**, **BKM** | `.claude/rules/docs-workflows-backlog.md`, `.claude/rules/docs-workflows-backlog-map.md` |
| **RAT** | `docs/maintainers/rationale.md` |

## Intent

DOC-D-G1 shipped the three backlog runs in `docs-workflows` 1.43.0 to 1.50.0. Its reviews left ten entries in TF. The maintainer's rule is that an entry in TF is to be fixed, not kept. This design fixes eight of them, in four batches, each released on its own.

For each entry it gives the problem, the decision, what changes by file and phase, what stays, the risks, and what a reviewer should test. Two entries asked for a measurement before any design. For those, it says how the measurement is made and what each result decides.

## The ten entries

| Entry | Disposition | Batch |
|---|---|---|
| WHY-UNDO-COPY | fixed: an exit code replaces the copied text (F1) | 1 |
| BASE-MOVED-STALE | fixed: a fetch, a presumption by lifecycle order, a test of origin's reflog; the rest made observable (F2) | 1 |
| CAPTURE-IN-FLIGHT | fixed where closable: every ref read, other worktrees read, the fetch; the rest made observable (F3) | 1 |
| NO-PLACEMENT-TARGET | fixed: a closed table of conventional navigation files, measured first (F4) | 2 |
| DOCS-WRITE-DOCPATHS | fixed: `/docs-write` reads the field's navigation files, and filters its scan of `<top>` (F5) | 2 |
| WHATSNEW-WRITE | fixed: `/docs-write` drafts a `release` unit's page from the drafts (F6) | 3 |
| STEP-RETARGET | fixed: a walked step is retargeted on the walker's answer, and removed where the product dropped it (F7) | 4 |
| UNWALKABLE-CLAIMS | fixed: an attested answer for an uncoverable claim, measured first (F8) | 4 |
| VERIFIED-NO-DRAFTED | not this batch: DOC-D-G2's `/docs-drift` design | — |
| CAPTURE-STALE | not this batch: DOC-D-G2's `/docs-drift` design | — |

## Goals, non-goals, anti-goals

**Goals.**

1. Each of the eight entries is deleted from TF in the commit that fixes it. A residual that no design can close is stated as a limit and made observable where a run meets it.
2. A `release` unit's *What's new* page is drafted by `/docs-write`, in RNT's shape, from `/release-notes`' drafts, and committed with its unit's move to `drafted`.
3. A user page whose claims no walk step can observe can still reach `verified` through `/docs-verify`, and `verified` says exactly what it then asserts.
4. A walkthrough step whose control or route was renamed, or removed, stops going stale.
5. A drafted page gets a navigation entry wherever the repository keeps its navigation in a file a writer can follow.
6. No backlog run works a unit a second time because a ref it reads is stale, unreadable or out of reach, wherever a cheap true test exists.
7. Two GIT-G1 edits, approved by name, and only the truth edits they make necessary.

**Non-goals.**

- VERIFIED-NO-DRAFTED, CAPTURE-STALE, and every `stale` edge (DOC-D-G2).
- `/docs-verify` taking a `release` unit (Q4 asks).
- `/docs-capture` taking a `release` unit.
- Any change to `/docs-audit`'s enumeration of `release` surfaces, or to its grouping per version.
- A browser driver (EC:196).
- `verified → published` (BF:114).
- A change to `code-scanner`, `doc-location-finder` or any other `workflows-core` agent.
- A `schema_version` bump of the backlog.
- A new command, agent, reference file, hook, skill or environment variable. So `CLAUDE.md`'s counts do not move.

**Anti-goals.**

- A page edited by a run that does not move its unit (S2's anti-goals).
- A marker removed for any reason but a resolved claim (EC:203). This design widens what resolves a claim; it does not weaken the rule.
- A user claim resolved by reading code, or an engineering claim by observation (EC:204).
- A *What's new* page whose words differ from the drafts it was drafted from.
- An agent attesting a claim. Only the person walking attests.
- A step rewritten, renumbered or reordered by an agent. A step changes only on the walker's own answer in that walk.
- A ref name, a worktree path, a version string or a navigation file's path reaching a command before its class test.
- A caller matching a script's prose to decide what to do.

## The approvals

On 2026-12-06 the maintainer approved:

1. **WHATSNEW-WRITE**, with two GIT-G1 edits by name: PH §4.0's register row for `release-notes.md` gains `/docs-write` as a reader; and `/release-notes`' decline line names the new reader. This reverses P's third question, which chose to refuse `release` units.
2. **UNWALKABLE-CLAIMS**: a method by which `verified` can still assert a claim no walk step observes, such as an attestation outcome. It changes what `verified` asserts and EC §5's table. The entry asks for a measurement first.
3. **STEP-RETARGET**: `/docs-verify` may retarget a walked step whose control or route was renamed. This changes S2's Goal 3.
4. **No approval needed**: NO-PLACEMENT-TARGET, DOCS-WRITE-DOCPATHS, WHY-UNDO-COPY, BASE-MOVED-STALE and CAPTURE-IN-FLIGHT.

What the approvals leave open, and this design asks (*Questions*): STEP-RETARGET's second half, removing a step whose control is gone (Q2); and the one property F2 changes that a shipped reference states on purpose, that nothing in a backlog run fetches (Q1).

## Departures from approved designs

| Approved decision | This design | Authority |
|---|---|---|
| P's third question and P-D14: `release` units refused | `/docs-write` drafts them (F6) | approval 1 |
| P-D14: the specs documents a backlog run reads are `ard.md` alone | also `release-notes.md`, for a `release` unit alone (F6) | follows from approval 1 |
| S2's Goal 3 and S2-D3: no step rewritten, renumbered, reordered or removed | a step is retargeted, or removed, on the walker's answer in that walk; never renumbered or reordered (F7) | approval 3; removal is Q2 |
| S2's Q1 and its non-goal "An attestation outcome" | an `attested` answer for an uncoverable claim (F8) | approval 2 |
| EC §4: the walkthrough's format is frozen | a result gains `renamed` or `gone`; a walkthrough gains a top-level `attestations:` block (F7, F8) | approvals 2 and 3 |
| FH §6.2: "nothing here fetches" | one fetch of `origin` before the base read (F2-D1) | Q1 |
| P-D15 and DW's review gate: every drafted page takes an Opus write and an Opus review | a `release` page is assembled by a program and held to its drafts by a test, with no Opus write and no Opus review (F6-D5) | Q3 |

Each earlier design keeps its text as history. The plan adds one dated line under each superseded decision in P, S2 and S3, pointing here, as S3's *Revision 5* records its amendment.

## Decisions

### F1. WHY-UNDO-COPY

**The problem.** `backlog-lines.py edit` can fail after it has written the backlog. In one of those cases — its undo failed on its own write, and the file still holds the edit's bytes — the caller must restore the backlog from the copy it took first. In every other case the caller must leave the backlog alone, since restoring could overwrite another writer's change. The script signals the case by exit 2 with a fixed stderr line, `WHY_UNDO` (BL:575-577). FH §6.4 step 4 quotes that line byte for byte. The three commands say the backlog's fate "turns on that line, matched whole" (DW:372, DV:77, DC:1840). The script's docstring quotes it too (BL:416-418). The self-test holds the copies equal (BL:4884-4900). The entry asks for a citation in place of the copy, "if a caller can match a cited text whole" (TF:285).

**F1-D1. The signal becomes an exit code.** `edit` exits **5** in exactly the case `WHY_UNDO` names today. It still prints the same line on stderr, for a person to read. No caller reads that line to decide anything.

The reasons:

- A caller cites an exit code by its number, as each command already cites `edit`'s exits 3 and 4 (DW:26). A number is the script's interface, stated once in its docstring.
- A text match needs the whole text in every caller. A number does not.
- It fails closed. Only one code path exits 5. A crash exits 1 and a signal exits otherwise; the caller rule reads both as 2, which leaves the backlog alone.

Rejected:

- A JSON token on stdout, such as `{"not_run": "undo-failed"}`. It is still a copied string, and the caller rule reads stdout on a non-zero exit as no answer (BL:412-413).
- A fixed first word on stderr. It is a text match under another name.

**What changes.**

- **BL**, `edit`: the undo-failed path exits 5. The docstring's exit list gains *Exit 5*. Its caller rule changes from "Any exit but 0, 3 and 4 … is read as 2" to "Any exit but 0, 3 and 4, and for `edit` 5, … is read as 2". It says that `edit` exiting 5 ends the unit and stops the run, and that the caller restores the backlog from its copy. It quotes no stderr line. A walk verb never exits 5, so a 5 from one is read as 2.
- **BL** `--selftest`, `case_edit_undo_failed`: it asserts exit 5 and the unchanged stderr line. It drops the two text-equality checks. It adds two: the docstring names exit 5 as the one restore code; and FH §6.4 holds no copy of `WHY_UNDO`'s text, so a copy cannot come back unseen.
- **FH §6.4 step 4**: "Where it exited 5, which also stops the run, the run restores the backlog from its copy. Where it exited 2, the run leaves the backlog exactly as it is …", the rest of the bullet as it stands. No quoted line.
- **DW** Phase 9 (:372), **DV** (:77), **DC** (:1840): "turns on that line, matched whole …" becomes "turns on the edit's exit: 5 restores the backlog from its copy, as §6.4 step 4 of the finish says; 2 leaves it as it is". Each stop line's alternative that names the stderr line is reworded to name the exit.
- **BKR**:15: "It also holds `finish-and-handoff.md` §6.4's quote of the one stderr line …" becomes "It also holds `finish-and-handoff.md` §6.4 to `edit`'s exit 5, the one exit that has a caller restore the backlog, and to no copy of that exit's stderr text".

**What stays.** The three texts `WHY_UNDO`, `WHY_RACED` and `WHY_UNDO_BLOCKED`, and their meaning. Exit 2's handling. Exits 3 and 4. BF:70's prose, which describes the three cases and quotes none; it is re-read and left.

**Risks.** A caller site the sweep misses still works: the stderr line is unchanged, so an old text match still matches. A site that reads 5 as 2 and has no text match would leave the backlog unrestored, which is the safe side; the report names the copy for the user to compare.

**What a reviewer should test.**

- The self-test's harness that forces the undo's own write to fail sees exit 5 and the line.
- Each of the three commands restores on 5 and leaves the backlog on 2.
- `command grep -rn "undo failed on its own write" plugins` finds the text in BL alone.

### F2. BASE-MOVED-STALE

**The problem.** Since 1.44.4, `moved` names the base wherever the base moved a unit after the working branch left it, and every backlog run passes such a unit over or stops on it (TF:288). Three cases remain.

- **(a) `moved` cannot tell.** No merge base can be read — a shallow clone, an orphan branch, a merge base's backlog unreadable — or the base's own backlog cannot be read, or git fails (BL:52-54). The base is then listed as unreadable and names nothing. `--next` and `--batch` may choose a unit the base moved. A `<unit-id>` run goes on. FH §6.2's adopt question says only that continuing may work a unit again, and recommends neither answer (FH:161). Answered *Continue on <branch>*, the re-check reads the branch's own entry (DW:206), and the unit is worked a second time.
- **(b) A move only the local `<base>` holds.** `origin/<base>` was force-pushed without it, or a branch was merged into the local `<base>` and its pull request then closed. `moved` names it as it names an unpushed move (BL:58-60). The run passes the unit over, or stops on it, though no shared history holds that move any more.
- **(c) A stale `origin/<base>`.** The entry does not list this case, but it has the same subject. Nothing in a backlog run fetches (FH:161: "as last fetched, for nothing here fetches"). A move the base received after this machine's last fetch is not seen by the base read. On an adopted branch the re-check reads the branch's own entry. So the unit is worked a second time. The cut path is safe, since §6.2 pulls `<base>` before it cuts.

The entry asked first for a measurement of how often a run meets an unreadable base. No run has recorded it (TF:289). The decisions below do not need it: each costs nothing where the base is readable, and each fails closed where it is not.

**F2-D1. One fetch before the base read.** BR §4, *The base*, gains one step that every backlog run takes once, after it resolves `<base>` and before its first `moved` call: `GIT_TERMINAL_PROMPT=0 git -C '<top>' fetch --quiet --no-tags origin >/dev/null 2>&1`, with a 120-second timeout. Its output is discarded, as FH §3's rule discards the output of every fetch, pull and push, since git can print a credential that `origin`'s URL carries (FH:80).

- Exit 0: the remote-tracking refs are current, and the consent says the run fetched `origin`.
- Any other exit, or the timeout: the run goes on with the refs as last fetched. The consent says the fetch failed and gives the age of the last fetch, read from the modification time of `git rev-parse --git-path FETCH_HEAD`, or "never" where that file is absent.
- No remote named `origin`: nothing is fetched, and the consent says so.
- It fetches no deeper history. `--unshallow` can be large, so a shallow clone stays shallow. F2-D2 covers it.

The fetch writes only remote-tracking refs and `FETCH_HEAD`. It touches no branch, no index and no working tree. FH §6.2's pull already reaches `origin` on every run that cuts. Q1 asks the maintainer to confirm the fetch, since FH:161 states the opposite on purpose.

**F2-D2. Where no merge base can be read, the lifecycle order decides.** Where the base's own backlog was read and holds the unit, and no merge base's backlog could be read, `moved` compares the two statuses by the order of BF §3's forward edges: `missing`, `captured`, `drafted`, `verified`, `published` (BF:106-117). No command moves a unit backward along that order; only a hand edit does. So:

- **A base status later in the order than the working status** means the base moved the unit after the working branch left it. `moved` names that base in a new member, `base.presumed: {<id>: [<base>…]}`.
- **A base status outside the five** — `stale`, or a value this release does not know — names the base in `base.presumed` too. BF:104's rule is that a reader leaves a unit at a status it does not know alone. Leaving it alone here means not working it.
- **A base status equal to the working one, or earlier**, leaves that unit untold, as today. For `/docs-verify` on the branch that drafted the unit, this is the ordinary case: the base still holds it `missing`, and the run goes on.

`moved` also gives each unreadable base its cause, in a new member, `base.why: {<base>: "merge-base" | "backlog" | "git"}`: no merge base or its backlog unreadable; the base's own backlog unreadable; git failing or timing out. A base whose every `--id` was presumed is no longer listed in `base.unreadable`.

Each caller acts on the members:

- **`--next` and `--batch`** pass a presumed unit over. Its reason: "<base> holds <id> at <status>, later in the lifecycle than this branch's <status>, and no merge base can be read here — a shallow clone, an orphan branch, or an unreadable backlog — so the run takes it that <base> moved it."
- **`--next` and `--batch`** stop where a base's `why` is `backlog` or `git`: `<RUN>_BASE_UNREADABLE: <base>'s backlog <could not be read | could not be read: git failed> — mend it, or name the unit: /<command> <unit-id>.` A read that cannot run never lets the run choose, as DW:141 already holds for the unmerged-branch read.
- **A `<unit-id>` run** stops on a presumed unit before its consent, with the command's `_BASE_MOVED` line in a presumed form. That form names both remedies: merge `<base>` into the branch, which gives the read a merge base; or, in a shallow clone, deepen it — `git fetch --unshallow origin` — and run again. It adds that where this branch set the unit back by hand, the same merge carries the branch's own status and lets the read tell.
- **A `<unit-id>` run** whose base's `why` is `backlog` or `git` goes on, as today. The person named the unit. The consent and FH §6.2's question say which case remains.

**F2-D3. A move the local `<base>` alone holds, and origin dropped.** Before `moved` reads the local `<base>`, it tests whether `origin/<base>` once held the local `<base>`'s tip and holds it no longer. It reads `git reflog show --format=%H refs/remotes/origin/<base>`, its 100 newest entries, and runs `git merge-base --is-ancestor <local tip> <entry>` on each until one exits 0. Where one does, and the local tip is no ancestor of `origin/<base>` now, a force-push dropped the local `<base>`'s extra commits upstream. `moved` then does not read the local `<base>` as a base, as it already does not read one that is an ancestor of `origin/<base>` (BL:56-57). It lists it in a new member, `base.dropped: [<base>]`, which the consent and the report name. No reflog, an expired one, or no entry that holds the tip leaves the read as today.

This needs F2-D1: only a fetch moves `origin/<base>` past the dropped tip.

**What cannot be closed**, made observable. A branch merged into the local `<base>` alone, whose pull request was then closed, was never on `origin`. Nothing either history holds tells it from unpushed work. So where the local `<base>` alone names a move, the `_BASE_MOVED` stop and the pass-over reason say so and give both remedies: "moved on your local <base> alone, which origin/<base> does not hold: if that move is wanted, push <base>; if not, reset <base> to origin/<base> — git -C '<top>' branch -f <base> origin/<base>, from a branch other than <base> — and run again."

**F2-D4. The adopt question names what remains.** FH §6.2 step 1's question, where a base is still listed unreadable, names its cause from `base.why`. It keeps recommending neither answer: whether to continue is the person's call, as FH:161 reasons. Its "as last fetched, for nothing here fetches" becomes "as this run fetched it, or, where its fetch failed, as last fetched".

**What changes.**

- **BR §4**: the fetch step, and what the consent says of it.
- **BL** `moved`: `base.presumed`, `base.why`, `base.dropped`; the reflog test; the docstring's *A limit:* sentence (BL:58-60) rewritten to the case that stays; the self-test's literal of `moved`'s output, which now holds the three members, empty where they name nothing; cases for each rule.
- **FH §6.2** step 1: F2-D4.
- **DW** Phase 1: the `<unit-id>` base read (:131-136), the `--next` and `--batch` read (:141), the consent (:174), the new stop, the presumed and local-only forms of `DOCS_WRITE_BASE_MOVED`.
- **DV** Phase 1 (:179, :186-196) and **DC** Phase 1 (:165, :178-190): the same, with their own stop codes.
- The three commands' docs pages, *Limits* and their account of the base read.

**What stays.** `moved`'s rule wherever a merge base can be read, which B46 and B48 measured (TF:291). The unmerged-ref read and its caps. `--own-moves`. The cut path and its pull.

**Risks.**

- **The fetch's time and its failure.** It is bounded by its timeout, and its failure costs only the warning the run gives today.
- **A false presumption.** Where this branch set a unit back by hand, the run passes it over or stops. The stop names the one merge that settles it.
- **The reflog test's cost**: at most 100 `merge-base` calls, each a few milliseconds.
- **DOC-D-G2's new edges.** `/docs-drift` adds `published → stale → drafted`, which moves a unit back along the order. DOC-D-G2's design must re-read F2-D2 when it adds them. TF's DOC-D-G2 entries, and that track's feature-gaps heading, name this.

**What a reviewer should test**, on throwaway repositories, as B46 and B48 did:

- A shallow clone whose base drafted a unit: `--next` passes it over as presumed, and a `<unit-id>` run stops with the presumed line.
- An orphan branch, the same.
- The base at `missing`, the working branch at `drafted`: `/docs-verify` goes on.
- The base at `stale`: presumed.
- The base's backlog out of shape: `--next` stops with `_BASE_UNREADABLE`, and a `<unit-id>` run goes on with the question naming the cause.
- `origin/<base>` force-pushed without a move the local `<base>` holds: the local `<base>` is not read, and `base.dropped` names it.
- An unpushed local move: named, with both remedies.
- A fetch that fails, `origin` pointing at a path that does not exist: the consent gives the last fetch's age.
- A base move pushed after the last fetch: seen after the run's fetch.

### F3. CAPTURE-IN-FLIGHT

**The problem.** A record changes no status, so a run sees a capture in flight only by reading the ref that holds the record (TF:308). `moved --records` reads the base, the local `<base>`, and the 60 newest refs past its drops; a ref whose name is outside the branch class is dropped before them (BL:60-67, :93-97). So four kinds of record go unseen: one on an older ref; one on a ref whose name is outside the class; one on a branch never pushed from the machine it was made on; and one left uncommitted there. Two more cases share the subject: a record pushed from another machine after this machine's last fetch; and a record left uncommitted in another worktree of this repository on this machine. An unseen record lets `/docs-capture` capture the unit a second time, and lets `/docs-write --next` draft it from the code.

**What can be closed, and what cannot.**

| Case | Closable? | By |
|---|---|---|
| a record on a ref past the 60 newest | yes | F3-D1 |
| a record on a ref whose name is outside the class | yes, counted and never named | F3-D2 |
| a record pushed from another machine, not yet fetched here | yes | F2-D1's fetch |
| a record in another worktree on this machine, committed or not | yes | F3-D3 |
| a record on a branch never pushed from another machine | no: no read on this machine can reach it | made observable, F3-D4 |
| a record left uncommitted on another machine | no, for the same reason | made observable, F3-D4 |

The entry asked first how often a real repository's unmerged branches pass 60. F3-D1 removes the question: it reads every ref, and the plan measures its cost instead. The entry also asked how often a capture is left unpushed. No run has recorded it, and F3-D4 makes each instance visible where it happens.

**F3-D1. Every ref is read for records.** `moved --records` reads the record path on every ref under `refs/heads` and `refs/remotes/origin`, past its drops, not the first 60. The status read keeps its caps, 60 examined and 20 kept, since it reads and parses a blob per ref. The records read asks only whether a path exists in a tree. The builder chooses between one `git ls-tree` per ref, as today, and one batched `git cat-file --batch-check` process over every `<oid>:<path>`. Either way BL:99-104's rule holds: a tree git cannot read locally is unknown, never none, and git fetches nothing. `records.examined` counts every ref read. The plan's first task measures the read on a repository of 1,000 refs; it must finish inside the script's git timeout.

**F3-D2. A ref outside the branch class is read and counted.** Its record is read as any ref's is, and its name is never printed. A new member, `records.outside_class: {<id>: <n>}`, counts such refs per unit. Each caller treats a count above 0 as an unmerged ref holding a record and holding commits this branch lacks, `ahead: true`. `--next`, in `/docs-capture` and `/docs-write`, passes the unit over, its reason giving the count. A `<unit-id>` consent names the count as refs whose names the run does not print. A forged ref can only make a run pass a unit over or raise a warning, as DW:141 says of named refs.

**F3-D3. Other worktrees on this machine.** `moved --records` lists `git worktree list --porcelain -z`. For each worktree but the one `--repo` names, it holds the path to the absolute-path class, then tests the record path there by `lstat`: a regular file or a link counts. A new member, `records.worktrees: {<id>: [<path>…]}`, names each worktree holding one. A worktree that git marks prunable, or whose path cannot be read, is listed in `records.unreadable_worktrees`. Callers treat a worktree's record as a ref's with `ahead: true`: `--next` passes the unit over, and a `<unit-id>` consent names the worktree, as data, recommending nothing, as DC:173 does for a ref.

**F3-D4. What cannot be closed is made visible.**

- **At the push offer.** FH §6.5's push offer, where the run made a record commit — `/docs-capture` after *Stop* or after a unit-level end (DC:1276, :1862) — prints one line above its choice: "If you decline, this capture in flight stays on this machine: /docs-capture and /docs-write --next on any other machine cannot see it, and may capture this unit again or draft its page from the code." This is a docs-workflows line, not GIT-G1's, and it follows the pattern of GIT-G1's decline lines.
- **At the consent.** The consent of `/docs-capture`, and of a `/docs-write` run that takes a `missing` how-to or tutorial, says once that a capture in the session made on another machine is seen here only once its branch is pushed; and says whether this run fetched `origin`, or the age of the last fetch (F2-D1).
- **On the pages.** The `/docs-capture` and `/docs-write` docs pages state the limit in *Limits*.

**What changes.**

- **BL** `moved --records`: F3-D1 to F3-D3, the docstring, the self-test.
- **DC** Phase 1: unit test 7 (:153), *The base read* (:163), *`--next`* (:178-190); the consent (:435); FH §6.5's line where DC reaches it.
- **DW** Phase 1: *A record here* and the `--next` read (:136, :141); the consent (:174).
- **FH §6.5**: the decline line, printed only where a record commit was made.
- The docs pages, *Limits*.

**What stays.** What a record is, and that it changes no status (S3-D9). The `ahead` rule. The status read's caps. DC's resume. `/docs-verify`, which reads no record (EC:137).

**Risks.** A repository with many thousands of refs, which F3-D1's measurement bounds. A worktree on a removable disk that is not mounted, which is listed as unreadable and never read as none.

**What a reviewer should test.**

- A record on the 61st newest ref: seen.
- A record on a ref whose name is outside the class: counted, and the unit passed over.
- A record left uncommitted in a second worktree: seen, and named.
- A record pushed from a second clone after the first clone's last fetch: seen after the run's fetch.
- A *Stop* whose push is declined: the decline line is printed above the choice.

### F4. NO-PLACEMENT-TARGET

**The problem.** Where no build config holds a generated navigation block — a repository `/docs-init` did not scaffold — a drafted page's entry goes to each placement target: each `linked_from` path of the target `doc-location-finder` proposed, and each config holding a `nav:` key (DW:172). Where none exists, the run places nothing, and the report says the repository's own navigation decides. A build strict about pages left out of its navigation fails, and the unit does not commit. Any other build passes, and the page is committed with no navigation entry (TF:268).

**F4-D1. A closed table of conventional navigation files.** Where F5-D1 found no navigation file, DW Phase 2 step 3 tries a closed table of navigation files, each at a path a generator's own documentation fixes. The table lives in DW Phase 2 step 3, since the step says its rules are the command's own (DW:172). Each row is tried as F5-D1 tries a named file, with the same tests, the sibling test among them. A path is never searched for: a file at a fixed path is tried, and nothing else. The candidate rows, which the measurement (F4-D2) confirms or drops:

| Generator | Path | Form |
|---|---|---|
| MkDocs with the awesome-pages plugin | `.pages` in the new page's directory | YAML, a `nav:` list |
| MkDocs with literate-nav; mdBook; GitBook | `SUMMARY.md` at the content root | a Markdown list of links |
| Jekyll, with a data navigation | `_data/navigation.yml` beside the site's build config | YAML list |
| Docusaurus, with JSON sidebars | `sidebars.json` beside the site's build config | JSON |

"Beside the site's build config" means in the directory that holds the build config a `builds[]` entry names, or in `<top>` where the profile records none.

**Navigation kept in code is never edited.** Where the run finds `sidebars.js`, `sidebars.ts`, `.vitepress/config.*`, `docusaurus.config.*` or `astro.config.*` beside the build config, it names the file in the consent and the report: "navigation is kept in <path>, which is code this run does not edit — add the page's entry there by hand." The list is the code forms of the generators the table names. It holds no file a build executes that the run would write.

**F4-D2. The measurement, first.** The entry asks to measure "over the repositories that meet the case" (TF:269). The plan's first task of batch 2 makes it.

- **The population.** Public documentation repositories, three for each of MkDocs without a `nav:` key, mdBook, GitBook, Docusaurus, Jekyll, Hugo, VitePress and Sphinx: 24 repositories. None scaffolded by `/docs-init`.
- **What is recorded, per repository.** Where its navigation lives: a data file, a Markdown list, code, page frontmatter, or the directory listing. The file's path. Whether a new entry can be written by copying a sibling's form.
- **What decides a row.** A row ships only where all three hold: the form is data or a Markdown list; at least one sampled repository keeps its navigation there; and the generator's documentation fixes the path. A candidate failing one stays out. A form the sample shows that the table lacks, and that meets all three, joins it.
- **The record.** The plan's progress file and the batch's commit message, as B46 recorded its measurement.

**F4-D3. What remains is observable.** Navigation kept in page frontmatter — Docusaurus's generated sidebars, Hugo's `weight`, a theme's `nav_order` — or in a directory listing has no file to write. There the page needs no entry, or one in its own frontmatter that the repository's conventions decide. The consent says before the write that no entry will be placed. The report names each file the run looked for and why each failed, and any code form it found.

**F4-D4. A placement target that is no page takes only added lines.** Today the writing agents' third reach test holds each placement target's frontmatter byte for byte (DW:248-259). For a page that stands. For a `nav:` config or a navigation file it tests almost nothing, since such a file rarely opens with `---`. So for a placement target that is no page, a program compares the file with its copy. It exits 0 only where every line of the copy stands in the file, in order and unchanged, and the added lines form one run of at most 20 lines. One exception: the line directly before the added run may differ from the copy's line by a trailing comma alone, since a JSON list needs one. Any other change is a refused write, a unit-level end, the file restored (FH §6.4).

**What changes.**

- **DW** Phase 2 step 3: the table, the code forms, the order of F5-D1 then F4-D1, the consent's text for each target and for none.
- **DW** Phase 5: the reach test for a target that is no page.
- **DW** Phase 3's re-check (:207): each navigation file found is re-tested, as each placement target is.
- **UB** §2 (:40): "each is an existing page or navigation config" becomes "an existing page, navigation config or navigation file". UB §3.3 (:148) stands: "add only the page's entry … in the form the file's sibling entries take".
- The `/docs-write` docs page.

**What stays.** Regenerate's precedence: where it applies there is no placement target (DW:172). R20's two kinds of target. A batch asking nothing at placement.

**Risks.**

- **A file that passes the sibling test and is not navigation** gains an entry. The consent shows each target before the write, and F4-D4 bounds the edit to added lines.
- **A writer that shapes the entry wrongly** breaks the build. That is a unit-level end, the file restored.
- **A generator changing its conventions.** The table names fixed paths, so a moved file is a missed target, never a wrong one.

**What a reviewer should test.**

- An mdBook repository: its `src/SUMMARY.md` gains the page's entry beside a sibling.
- A Docusaurus repository with `sidebars.js`: named as code, not edited.
- A Docusaurus repository with `sidebars.json`, whose entry needs a comma on the line before: passes F4-D4.
- A writer that changes another line of a navigation file: the unit ends, and the file is restored.
- A repository with none of the files: the consent and the report name each file looked for.

### F5. DOCS-WRITE-DOCPATHS

**The problem.** `docs-workflows` 1.42.0's `documentation_paths` names documentation the profile's other fields do not locate: navigation data, data files a generator renders, code samples a page includes (PS:140). Only the commit scan reads it, and PS says no writer places a file by it. `/docs-write` reads none of it. So a navigation data file that field names never takes a drafted page's entry. And in the docs-beside-code layout, `/docs-write` scans the documentation repository as code without the field's word on which paths are documentation (TF:273).

**F5-D1. A navigation file the profile names.** In DW Phase 2 step 3, where regenerate does not apply and no `nav:` config is a placement target, each **file** entry of `documentation_paths` is tried as a navigation file. It is a placement target where it passes each of these tests:

- `rel-path`, and the containment test inside `<top>` (BR §3);
- no symbolic link, and a regular file;
- an extension among `.yml`, `.yaml`, `.json`, `.toml` and `.md` — a data form, or a Markdown list, whose entries a writer follows by copying a sibling;
- **the sibling test**: a program finds, on some line of the file, the path of at least one page git tracks under the new page's content root, relative to that content root or to `<top>`, with its extension or without it.

A file failing any test is named in the consent with the test it failed. A directory entry is never a target. F4-D1's table is tried only where F5-D1 found none.

**Why only where no `nav:` config is a target.** A `nav:` config is the site's navigation, and regenerate or R20 already handles it. A second navigation file beside it would be a second navigation. A `linked_from` page is a link inside content, not navigation, so it does not count. This departs from the entry's literal words, "where R20 finds none" (TF:274), which would let one `linked_from` page keep a navigation file from ever being a target.

**F5-D2. The schema's sentence is rewritten.** PS:140's "Only the commit scan reads it … Nothing else reads it: it does not say where pages are written, it is not a space, and no writer places a file by it" becomes: "Two consumers read it. The commit scan … [as it stands]. And `/docs-workflows:docs-write` tries each file it names as a navigation file that gains a drafted page's entry, where no `nav:` config does and the file passes that command's tests (its Phase 2 step 3). It does not say where pages are written, it is not a space, and no writer places a page by it." The same commit makes the edit, as TF:274 asks.

**F5-D3. A scan of `<top>` grounds no page on documentation.** In the docs-beside-code layout, `<top>` is also a code clone, and `code-scanner` may return a path under a content root, or under a `documentation_paths` entry, as evidence. A page is no evidence of itself, and neither are the documentation's own data and samples. So DW Phase 4 step 3, for a clone that is `<top>`, removes from the return each evidence path that lies under a content root other than `.`, or under a `documentation_paths` entry other than `.`, before the brief is composed. A theme left with no path is read as unread, so its claims are marked. The report names each path removed. `code-scanner`'s brief does not change.

The entry made this part conditional on a measurement, "if measured to matter". The filter makes the measurement unnecessary: it changes nothing where no such path is returned, and it is right wherever one is.

**What changes.**

- **DW** Phase 2 step 3 (F5-D1), Phase 3's re-check (the target re-tested), Phase 4 step 3 (F5-D3), the consent and the report.
- **PS**:140 (F5-D2), and each docs page that restates the field's readers: `docs/commands/docs-profile.md`, `docs/commands/document.md` and `docs/commands/release-notes.md` name it today (`command grep -ln documentation_paths plugins/docs-workflows/docs -r`), and the `/docs-write` page gains it.
- **`references/key-discovery.md`** §1, where it states who reads the field: re-read, and corrected only where it claims the commit scan is the only reader.

**What stays.** The commit scan's reading of the field (PS:140). `/docs-profile` never writing the field. The tagged-page search and page placement looking under content roots alone: a page carries `unit:` only under a content root, so the field adds nothing there.

**Risks.** A content root of `.` covers the whole repository, so F5-D3 skips it, as the field's own entry of `.` is skipped. Otherwise every code path would be removed.

**What a reviewer should test.**

- A profile naming `data/navigation.yml`, which holds a sibling's path: the file gains the entry.
- A profile naming a data file with no sibling: named in the consent, not a target.
- A profile naming a directory: ignored.
- A docs-beside-code repository whose scan returns a page under the content root: not recorded, and named in the report.

### F6. WHATSNEW-WRITE

**The problem.** `/docs-audit` mints one `release` surface per release version from `/release-notes`' drafts under `$SPECS_PATH` (AUD:160), and `ia-planner` gives it one `explanation` unit (`agents/ia-planner.md`:42, :48). `/docs-write` refuses that unit: `DOCS_WRITE_RELEASE_UNIT` names the manual paste (DW:100), and `--next` and `--batch` pass it over (DW:138). So each version's *What's new* page is still filled by hand (ST:73). P chose the refusal in its third question, since drafting would add a third reader of `release-notes.md` that two GIT-G1 sites do not name. The maintainer has approved both edits, and reversed that choice.

**F6-D1. Which drafts, read where.** A `release` unit's evidence entries are artifact entries (BR §5 step 2), one per `release-notes.md` the surface groups. The set of specs documents a backlog run may read widens by exactly one name, for one kind of unit: BR §3's `ARTIFACT_PATH` admits a path whose last segment is `release-notes.md` only for a unit whose surface is of kind `release`. Every other rule of P-D14 holds. Each draft file is read at the commit `<default-ref>` names, by BR §8's read, never from the working tree. A copy only the working tree holds is named in a `Specs:` line and not read. The unit is refused where `$SPECS_PATH` is unset or empty, is no git repository, or the run carries `specs_git: blocked` or `misrooted` (BKR:19). A file absent at `<default-ref>` refuses the unit: `DOCS_WRITE_RELEASE_SOURCE: <id>'s drafts at <path> are not on the specs default branch — merge their handoff, then run again.`

**F6-D2. The version, resolved against a known set.** A surface carries no version field: its `title` is "what a reader would call it" (`agents/docs-auditor.md`:72). Parsing a version out of that free text is what CLAUDE.md's editing discipline forbids. So the version is resolved against the set of `#` version headings the drafts hold. The page's version is the one heading every evidence file holds, the file's title line and `# Unreleased` set aside. Where every file holds more than one such heading, it is the one equal, whole and as text, to the surface's `title`. Otherwise the unit is refused:

- no heading common to every file: `DOCS_WRITE_RELEASE_VERSION: <id>'s drafts share no release version on the specs default branch — re-run /docs-workflows:docs-audit --refresh.`
- several, none equal to the title: the same code, naming each common heading as data and saying to set the surface's `title` to the version it documents.
- `# Unreleased` alone: the same code, saying that a version's page is drafted once its drafts are filed under it. An unreleased version has no *What's new* page to publish.

**F6-D3. The page's shape is RNT's, and its words are the drafts'.** The page holds, under the version, the three sections in RNT §1's order — `## Breaking changes`, `## Feature updates`, `## Fixes` — each only where some draft is filed under it. Each section holds every draft filed under that section and version, in evidence-file order and then file order, each draft's text byte for byte as RNT §3 shaped it: a titled draft's `**Category:**` line, its `### <feature title>` and its prose; a fix's sentence. Left out: each draft's scope comment, which records provenance and "is not part of the draft" (RN:757); each draft below a `<!-- superseded by` line (RN:761); and the file's title line. Where one key's scope comment appears twice under the version, both drafts stay, and the report names the key, so the person can settle it at the source.

**F6-D4. A program reads the drafts.** BL gains one verb, `release-drafts`. It is given the specs checkout, the commit, and each draft path. It reads each file at that commit by object id, at most 1 MiB, as strict UTF-8, and parses RNT §1's three-level outline. Without `--version` it prints each file's version headings. With `--version` it prints the drafts of each section, in order, as JSON strings, and the keys that appear twice. It exits 3 on a file out of the outline: a `##` section that is none of the three, text before the first version heading other than the title, or a draft not opened by its scope comment. Its self-test reads RNT §1's outline and example from the reference, as BL's self-test already reads EC and BF.

BL is the family's tested reader of every file a backlog run reads line by line, with a self-test CI runs on every push (BKR:15). A new script would need its own self-test and its own CI step. An inline program in DW would have neither.

**F6-D5. The page is assembled by a program, with no Opus write and no Opus review.** The release path takes these phases:

1. **Phase 1.** Unit test 4 admits a `release` surface. `--next` and `--batch` take `release` units as candidates. Unit test 9, *Sources*, runs F6-D1 and F6-D2.
2. **Phase 2.** Placement as for any unit. `doc-location-finder`'s summary names a *What's new* page for the resolved version.
3. **Phase 4.** No scan: a `release` unit has no code entry.
4. **Phase 5.** The run writes the page with the Write tool, in a fixed form: frontmatter holding `title` (the version), `description` ("What changed in <version>."), `type`, `audience` and `visibility` from the unit, `evidence` (one `{kind: artifact, path, ref}` per draft file, `ref` the commit read, as EC:44's example shows), and `review_by` as UB §2 sets it; then the visibility marker where the unit is internal; then the page-level marker; then F6-D3's body, from `release-drafts`' output. `unit:` is written at Phase 9, as for every page. No `doc-writer` is dispatched.
5. **The transcription test.** A program compares the page's body — after the frontmatter and the markers — with the assembly, byte for byte. It runs after Phase 5, after Phase 6, after Phase 7, and at Phase 9 before the commit. A difference is a unit-level end.
6. **Phase 6.** `docs-style-checker` runs and its rows are written. No `doc-fixer` is dispatched, since a fix would reword a draft. Where violations remain, one question names each and says that the fix belongs in the drafts, the `/release-notes` file: `choices: ["Keep the drafts' words and go on", "Cancel"]`. No option is recommended.
7. **Phase 7.** Navigation and build as for any page. A content failure is a unit-level end with no fixer pass. The report names the failure and says to fix it in the drafts.
8. **Phase 8.** No review dispatch. The report's review section says that the page is its drafts, held to them by the transcription test. The gate ledger, which GL §9 hands to `doc-reviewer` (GL §9, its last paragraph), is printed in the report instead, for the operator.
9. **Phase 9.** As for any page: `unit:`, the move `missing → drafted`, one commit.

Why no Opus write: a writer that rewords a draft makes the page a second source of truth, which ST §3.10 forbids ("writing it again by hand creates a second source of truth"). Why no Opus review: the drafts reach the specs default branch only by a pull request a team reviews (RN:769-770), after RN's own style gate (RN Phase 7), and the transcription test proves the page is exactly them. Q3 asks the maintainer to confirm, with its alternative.

**F6-D6. The page keeps the page-level marker, and verification stays by hand.** EC §3's marker binds every page a backlog run drafts (EC:63). A *What's new* page's claims are claims about the product that nobody has observed, so the marker is true of it. `/docs-verify` keeps refusing a `release` unit in this batch (Q4). The page is verified by hand at the documentation route's step 6, which removes the marker and moves the unit, as an `explanation` page is today.

**The two GIT-G1 edits** and their truth edits are worded in *The GIT-G1 edits* below.

**What changes, beyond the GIT-G1 edits.**

- **DW**: Phase 1 test 4 and its `DOCS_WRITE_RELEASE_UNIT` line, removed; the `--next` and `--batch` candidates (:138); *Sources* (:146-149) with F6-D1's and F6-D2's lines; Phases 4 to 9 for a `release` unit (F6-D5); the invariants (:519, :522).
- **BR** §3 (`ARTIFACT_PATH`), §5 step 3, §8 (the read, now of an `ard.md` or a `release-notes.md`).
- **BL**: `release-drafts`, its docstring, its self-test.
- **GL** §9: `build_check`'s sentence giving a content failure one `doc-fixer` pass gains the `release` exception; its last paragraph, which hands the ledger to `doc-reviewer`, says where a `release` unit's goes instead.
- **DV**:156, `DOCS_VERIFY_RELEASE_UNIT`: "its text is that version's /docs-workflows:release-notes drafts, pasted by hand" becomes "its page is that version's /docs-workflows:release-notes drafts, which /docs-workflows:docs-write assembles — verify it by hand, as the documentation route's step 6 says, and move its unit to verified by hand".
- **DC**:126, `DOCS_CAPTURE_RELEASE_UNIT`: "its text is that version's … drafts, pasted by hand" becomes "its page is drafted from that version's /docs-workflows:release-notes drafts by /docs-workflows:docs-write".
- **ST**:73: "Rendering the page is still by hand: `/docs-write` refuses a `release` unit and names this paste instead" becomes a sentence saying that `/docs-write` drafts each version's page from those drafts, word for word, in RNT's sections.
- **RNT** §1: it names `/docs-write` among the readers of the file's outline and of its two comment openings, so that a change to either is a change to `release-drafts` too, as RNT §1 already names `/ready` for the scope comment (`.claude/rules/release-notes.md`:35).
- **BKR**:19: "A backlog run reads one kind of specs document — an `ard.md` …" becomes "two kinds: an `ard.md`, and, for a `release` unit alone, a `release-notes.md` …". Its last sentence, "An edit that widens the set … breaks this", stays, now naming the set of two.
- **RAT**:759, *A backlog run reads one kind of specs document*: rewritten to the set of two, keeping its reasons.
- The docs pages: `/docs-write`, `/docs-verify`, `/docs-capture`, and the documentation route, `docs/docs-workflow.md`, its *What's new* step and step 4.

**What stays.** `/docs-audit`'s enumeration and grouping. `ia-planner`'s one `explanation` unit per surface. RN's write and its supersede rule. P-D14's refusals. `/docs-verify` and `/docs-capture` refusing a `release` unit.

**Risks.**

- **Per version or per major.** `/docs-audit` groups one surface per version (AUD:160), while CM:33 and `ia-planner`:48 speak of a page per major version, and ST's scaffold has one hub page per major (ST:317-334). This is older than this batch. `/docs-write` drafts one page per unit, whatever the audit's grouping gives. `doc-location-finder` places it, and the consent shows where. Settling the grouping is a non-goal.
- **A surface for `Unreleased`.** Whether `/docs-audit` mints one is not grounded (*assumption*: it may, since the heading is a `#` heading). F6-D2 refuses such a unit with a remedy.
- **A draft whose link breaks the build** ends the unit. The remedy is at the source.
- **A *What's new* page shows the page-level marker** until a person verifies it. Q4's alternative removes that cost.

**What a reviewer should test.**

- A unit whose version two PRD folders' drafts hold, one of them carrying a superseded draft: the page holds both folders' drafts in RNT's section order, with no scope comment and no superseded draft, and passes the transcription test.
- A draft file only the working tree holds: refused, with its `Specs:` line.
- `$SPECS_PATH` unset: refused.
- Drafts under `# Unreleased` alone: refused.
- Two common versions, the surface title naming one: that one. Naming neither: refused.
- A style violation: no fixer, and the question.
- A draft with a broken relative link: the build fails, and the unit ends with no fixer.
- `--batch 3` holding a `release` unit, and `--next` choosing one.
- RN's decline line, printed with the new reader.
- `/docs-verify` and `/docs-capture` stopping on a `release` unit with the reworded lines.

### F7. STEP-RETARGET

**The problem.** A walker who finds a step's control or route under another name answers `differs` (EC:175). `doc-writer` rewrites the page's instruction to the new name (UB §3.4). The step keeps its old target, since no walk verb rewrites a step and the composer, in `extend`, never rewrites, renumbers or removes one, as S2's Goal 3 holds (S2:111). So a later walk answers that step `differs` again, and the composer appends a step for the new name. A step `blocked` because the product no longer offers what it names is the sharper case: no run clears it (DV:824).

The entry asked first how often a walked page's controls are renamed between walks. No walk has been recorded since `/docs-verify` shipped, so it cannot be measured on walks. The change does not depend on it. Nothing is automated: the walker types the new name, and the cost is one question on a `differs` answer where a rename happened, and none elsewhere. The plan may measure a proxy — how often user-facing label strings change between releases in the i18n files of a few public products — to set the to-test entry's expectation. The result gates nothing.

**F7-D1. A renamed control or route, on the walker's answer.** At a `differs` answer on a step whose `target` names a control (a mapping holding `label`) or a route (`navigate`'s string), after the observed text, the walk asks once:

```
choices: ["No — it showed something else", "Yes — it is named otherwise now (you'll be prompted for its name)"]
```

No option is recommended. *Yes* asks in plain text for the name it has now: one line of 1 to 500 characters, held to the answer test's rules for a line of text (DV:554-581). The answer file and the recorded result gain one key: `result: { outcome: differs, observed: "…", renamed: "<the name now>" }`. EC §4 admits `renamed` on `differs` alone.

**F7-D2. The step is retargeted in the verify commit, never earlier.** The page and its walkthrough then change together. At Phase 10, before the add, for each step whose recorded result holds `renamed`, a new verb, `walk-retarget --repo '<top>' --id '<wid>' --n '<n>' --to '<file>'`, sets the step's target to the name: the `label` value of a mapping target, or the string of a `navigate` target. In every step of the walkthrough, each `expect` value equal, whole, to the old name becomes the new name too. Nothing else changes. It refuses (exit 3) a step whose target is neither, a name outside its class, or a walkthrough out of shape. It prints each line it changed. The report lists each retarget, the old and the new name as data.

A walk that ends without its move retargets nothing: its record commit keeps the `renamed` result, and the next run that takes the answers retargets in its verify commit. Under `--prepare`, a person recording by hand writes `renamed: "<the name now>"` in the same result line. EC §5's *Recording results by hand* says so.

**F7-D3. A step whose control is gone, on the walker's answer.** At a `blocked` answer on such a step, after the reason, the walk asks once:

```
choices: ["No — keep the step blocked", "Yes — the product no longer offers it: drop its instruction from the page and this step"]
```

No option is recommended. *Yes* records `result: { outcome: blocked, note: "…", gone: true }`. EC §4 admits `gone` on `blocked` alone. The move test then counts that step as answered, not as blocked, where no capture's `after_step` names it. A capture after it fails the move test for that step, as any `blocked` step does, and the report names the way out by hand, since its image shows a screen the product no longer has. In the apply, `doc-writer` removes each claim whose only covering step, in the coverage map, is the gone step: the instruction, and what the page says followed it. UB §3.4 gains that rule, and §4.6 has the reviewer check it. At Phase 10, before the add, a new verb, `walk-remove --n '<n>'`, removes the step. No other step is renumbered: step numbers need only increase (EC:114).

The approval names retargeting. Removal is the entry's other half (TF:299), and it changes Goal 3 further. Q2 asks the maintainer. Until Q2 is answered, the plan builds F7-D1 and F7-D2, and builds F7-D3 as a separate task that the answer keeps or drops.

**F7-D4. Goal 3, revised.** S2's Goal 3 reads: "A hand-written walkthrough that misses claims is extended, never rewritten." It becomes: "A walkthrough that misses claims is extended. A step changes only on the walker's own answer in that walk: retargeted to the name a `differs` answer gave, or removed where a `blocked` answer says the product no longer offers it. No step is ever renumbered or reordered, and no agent changes one." `walkthrough-composer` is unchanged: it still never rewrites, renumbers or removes a step (WC's *Hard rules*). The change is the command's, through the script's verbs, on a person's answer.

**What changes.**

- **EC** §4: the result's keys gain `renamed` and `gone`; *Who writes a walkthrough* (:164) gains the retarget and the removal. **EC** §5: the table's `differs` and `blocked` rows; *Recording results by hand*.
- **BL**: the answer form `walk-record` takes; `walk-retarget`; `walk-remove`; `walk-check`'s output (a `renamed` and a `gone` list); the self-test, pinned to EC's new text. A record's form (EC:137) takes neither key: `/docs-capture`'s answers never carry them, and `walk-check --record` refuses one that does, `class`.
- **DV**: Phase 3's consent (:220), "never a step rewritten, renumbered or removed"; *The walk*'s opening (:418) and the composed-steps question's text; step 6's follow-up questions and its answer test (:550-584); step 8's move test (:824); Phase 6's apply brief; Phase 10's verbs before the add; *The prepare*'s checklist; the report's *Walk* section.
- **UB** §2.1 (`answers.steps` may carry `renamed` and `gone`), §3.4, §4.6.
- **BKR**:21: the verify commit holds the retargeted or shortened walkthrough.
- The `/docs-verify` docs page, its walk account and *Limits*.

**What stays.** EC §5's three outcomes. A `differs` without a rename. The composer. `/docs-capture`, whose record form already writes a renamed step under the answer's name through the composer (TF:297).

**Risks.**

- **A walker answering *Yes* to a control merely hidden by the environment** removes a true instruction. The question's text says what *Yes* does. The reviewer sees the removal. The pull request's diff shows it.
- **A retarget on a label that another step's `expect` uses for another element** changes that `expect` too. The report lists every line changed, so the walker sees it in the commit.

**What a reviewer should test.**

- A step whose button was renamed: answered `differs` and *Yes*; the page's instruction and the step's target both carry the new name in the verify commit, and a later walk answers it `confirmed`.
- The same, ended by *Stop* and taken by the next run: the retarget lands in that run's verify commit.
- A `navigate` step whose route moved: retargeted.
- A gone confirmation dialog: the page loses that instruction and the walkthrough that step; no number changes.
- A gone step with a capture after it: the move test fails for it.
- A record carrying `renamed`: refused by `walk-check --record`.

### F8. UNWALKABLE-CLAIMS

**The problem.** `walkthrough-composer` marks `uncoverable` each claim no step of the five verbs can observe (WC:72-77). There are five classes:

1. a statement of rationale or design;
2. an effect away from the product's screens, such as a message sent or data stored;
3. a claim about time, speed or load;
4. a claim only a role other than the walkthrough's can observe;
5. in `extend`, a claim needing a precondition the walkthrough does not hold.

One such claim sends the unit to the unresolved exit before anything is written to the walkthrough: the unit stays `drafted` with `blocked_by: [claims-unresolved]`, and the backlog alone is committed (DV:518, *Then show*). Every `explanation` page holds rationale, so this is where one usually ends. So does a how-to with one sentence of why, and a page two roles observe (TF:293). The way out is to edit the claim away, or to verify the whole page by hand and move its unit by hand, with no record of how (TF:295). `/docs-capture` meets the same limit in a person's account: it reports each line no step expresses and writes no step for it (DC:1650, :1700).

**F8-D1. The method: an attested answer, per claim, by the person walking.** After the last step question, the walk asks one question per uncoverable claim. The question gives the claim's line and quote, and the composer's reason that no step can observe it. It asks whether the claim is true of the product as the walker knows it:

```
choices: ["True (you'll be prompted for how you know)", "Not true (you'll be prompted for what is)", "Can't tell (you'll be prompted for why)", "Stop — keep these answers for a later run"]
```

- **True** records `attested`, with the walker's **basis**: one line saying how they know — what they checked, where, as which role. A basis is required.
- **Not true** records `differs`, with what is true. `doc-writer` rewrites the claim to it, as it rewrites a step's `differs` (UB §3.4).
- **Can't tell** records `blocked`, with the reason. The move test fails, no token is written, and the walk's record keeps every answer, as a `blocked` step does today (DV:824).
- **Stop** keeps the answers for a later run.

**What `verified` asserts, after this change.** A user unit at `verified` asserts that every claim on its page is resolved, and recorded in its walkthrough under a stamp naming the page as it was walked: each claim a step can express, by a step answered `confirmed`, or applied from a `differs`; and each claim no step can express, attested true by the person walking, with how they know, or applied from their `differs`. An attested claim is a person's statement, not an observation. The walkthrough records which claims are which, and the verify commit's body and the report list each attested claim with its basis.

**Why this method.** Four reasons:

1. **It covers all five classes.** Each other method covers one.
2. **It keeps EC §1's split.** No user claim is resolved by reading code. The attestation is a person's, about the product, recorded with its basis.
3. **It narrows the by-hand route instead of replacing it.** Today such a page is verified whole by hand, with nothing recorded. Under this method, every claim a step can express is still walked, and only the rest are attested — each recorded, with its basis, under the stamp.
4. **It reuses the walk.** The stamp, the record commit, *Take these answers* and `--prepare` all carry attested answers as they carry step answers.

**Rejected.**

- **A read of the decision record for rationale (class 1).** `claim-reader` would read the ARD at `<default-ref>`. It covers class 1 only, and only where an ARD states the page's very reason (*assumption*: rare; F8-D3 measures it).
- **A second walkthrough as another role (class 4).** A walkthrough holds one role (EC:75), so this changes EC §4's shape for one class.
- **A whole-page attestation.** That is today's route by hand under another name.

**F8-D2. Where attested answers are kept.** In the walkthrough, under a new top-level key, `attestations:`, a block sequence. Each entry holds `n` (from 1, in page order), `line`, `claim` (the quote) and `why` (the composer's reason), and, once answered, `result:` — `{ outcome: attested, basis: "…" }`, `{ outcome: differs, observed: "…" }` or `{ outcome: blocked, note: "…" }`.

- **Written by the script alone.** A new verb, `walk-attest --repo --id --from <file>`, writes the block anew from the composer's held return, entries with no result. `walk-record --attestation <n> --answer <file>` writes a result. `walk-stamp` clears attestation results as it clears step results.
- **Counted only behind a stamp**, as EC:192 says of step results. *Take these answers* takes a recorded attested answer only where the composer's current entry has the same `line` and `claim`. Any other entry is asked again. A claim the composer words differently on a second run is asked again, never mismatched.
- **`--prepare`** writes the block with the steps, and its checklist prints each entry, for a person to record a result by hand as they record a step's.
- **A driver ignores the block.** A driver executes steps; attestations stay a person's. EC §5's *v2* paragraph says so.

**F8-D3. The measurement, first, and what each result decides.** The entry asks how many of a real backlog's user units take this exit (TF:294). It is batch 4's first task, made before any F8 code.

- **The population.** The user units of a real backlog whose page exists — the maintainer's live project of `docs/superpowers/to-test-on-real-project.md`'s DOC-D-G4 entry, where one stands at plan time. Otherwise a proxy: 40 user pages of at least three public products, ten of each user type (`tutorial`, `how-to`, `reference`, `explanation`). Q6 asks which.
- **The instrument.** `walkthrough-composer` in `compose`, dispatched directly with the handoff DV Phase 5 writes for a page: the page's copy, and the unit's id, title, type, audience and roles. Its return is held by DV's return test and claim test. Nothing is walked or written. A subsample of ten pages is dispatched twice, to measure the composer's stability.
- **The tallies**, per page: claims; covered; uncoverable, by class (the measurer classifies each from its reason, and records the classification). Per type: the share of pages with at least one uncoverable claim. Overall: the median and the 90th percentile of uncoverable claims on a page that has any. **Misclassification**: of the uncoverable entries, how many a five-verb step could state. The measurer judges each, and the batch's reviewer re-judges a sample of 20. **Stability**: on how many of the ten pages the two dispatches disagree on the uncoverable set.
- **The cost.** About 50 Opus dispatches.
- **The record.** The plan's progress file and the batch's commit message.

What each result decides:

| Result | Decides |
|---|---|
| misclassification above 1 in 10 | WC's Method step 5 is tightened first, with examples of claims a step can state, and the measurement repeated. Attestation ships only once misclassification is at most 1 in 10, since otherwise walkable claims would be attested instead of walked. |
| 90th percentile of uncoverable claims per affected page above 8 | a batched form is built: one question lists every claim, `["All are true (you'll be prompted for how you know)", "Some are not, or I can't tell (you'll be asked about each)", "Stop — keep these answers for a later run"]`, one basis covering all, and per-claim questions for the rest. At 8 or below, the per-claim form alone ships. |
| class 1 claims on pages whose unit names an ARD, stated by that ARD, at least half | recorded as the case for the rejected decision-record read, as a later option. Nothing in this batch changes. |
| stability above 2 in 10 disagreements | recorded, and the risk stated. Nothing changes: F8-D2 matches answers by `line` and `claim`, so an unstable composer re-asks and never mismatches. |
| the exit's rate per type | recorded on the `/docs-verify` docs page, and in the to-test entry's expectation. |

**F8-D4. The unresolved exit narrows.** An uncoverable claim no longer sends a user unit to the exit. A marked claim the composer's map leaves out — `unmapped`, its line named (DV:430) — still does, since that is the composer's miss, not a class of claim. So `[claims-unresolved]`, on a user page, now records only that case (BF:148). The engineering cases stand.

**What changes.**

- **EC** §1's table (:23), its user cell: "**Observation** — a walkthrough step confirms it; a claim no step can express, **attestation** — the person walking states it true, and how they know". §1's prose keeps the split. **EC** §3 (:63): the marker leaves once every claim is "observed or attested in a walk, on a user page". **EC** §4: the `attestations:` block in the shape paragraph, its out-of-shape reasons, its example; *Who writes a walkthrough*. **EC** §5: a second table, for attested answers; *Which recorded results count* and *Recording results by hand* cover them; the *v2* paragraph. **EC** §6: "NEVER record an attestation without its basis"; "NEVER ask to attest a claim a step can express — only a claim the composer returned `uncoverable`".
- **BF** §3's `drafted → verified` row (:113): "a user page's claims observed or attested in a walk". **BF** §4 (:148): the user-page case narrowed to F8-D4.
- **BL**: `walk-attest`; `walk-record --attestation`; `walk-check`'s output (the attestations' counts and outcomes); `walk-stamp` clearing them; the self-test, pinned to EC's new text.
- **DV**: Phase 3's consent (:220), where "for an `explanation` unit … this is the likely end" becomes a sentence saying that each claim no step can express is asked after the walk, for the walker to attest with how they know it; *The walk* step 3's *Then show* (DV:518: only `unmapped` takes the exit); the composed-steps question's text (it names the claims to be attested); step 5 (`walk-attest` after the steps are written); a new step between step 6 and step 7 for the attestation questions; step 8's move test (every attestation answered `attested` or `differs` with text, none `blocked` or unanswered); Phase 6's apply brief (`answers.attestations`); *The prepare*; the report's *Walk* section; the commit body.
- **UB** §2.1: `answers.attestations`, each `{n, line, claim, outcome, basis | observed}`. §3.4: `doc-writer` keeps an attested claim's words, and rewrites a `differs` one's to its observed text. §4.6: the reviewer checks both.
- **DC**: its report's line for an account line no step expresses (DC:1700, :1924) gains a clause: once the page is drafted, `/docs-verify` asks to attest such a claim. Its behaviour does not change.
- **BKR**:21: "once every claim on the page is resolved" gains "observed or attested".
- The docs pages: `/docs-verify` (*Limits*, the walk's account), `/docs-capture` (*Limits*), the documentation route's step 6 (an `explanation` page is now walked and attested, not verified whole by hand).

**What stays.** The composer's five classes and its reasons (unless the measurement tightens step 5). The engineering backend. `[claims-unresolved]`'s engineering cases. The stamp's rule. A person may still verify a page by hand (EC:63).

**Risks.**

- **`verified` asserts less for an attested claim than for an observed one.** The record says which claims were attested, and how each was known, so a reader can weigh them. Today such a page is verified by hand with no record.
- **A careless or forged basis.** Any committer can write a result behind a stamp (EC:108). The question that takes recorded answers shows each basis and names the file's source, as it does for step results.
- **A long attestation for an `explanation` page.** F8-D3's second row bounds it.
- **A walkable claim attested instead of walked**, where the composer misclassifies. F8-D3's first row gates the release on it.

**What a reviewer should test.**

- An `explanation` page: its walkable claims walked, its rationale attested with a basis, the unit `verified`, the marker removed, the commit body listing each attested claim.
- A how-to with one sentence of why: the same.
- *Not true* on an attestation: the claim rewritten.
- *Can't tell*: the record commit, no token, and the next run taking the other answers and asking only that one.
- *Stop* during the attestations, then *Take these answers*: only unanswered entries asked.
- A page changed since the stamp: every attestation asked again.
- `--prepare`: the checklist prints the attestations, a hand-recorded `attested` result is taken, and one with no basis is asked again.
- A marked claim the composer's map leaves out: still the unresolved exit, with the token.

## The GIT-G1 edits

**Approved by name** on 2026-12-06. Each is re-derived against the tree at batch 3's landing, since `main` moves.

1. **PH:472, §4.0's register row for `release-notes.md`.**
   - Before: "… `/docs-workflows:docs-audit` reads the drafts under `$SPECS_PATH` for its `release` kind — at the specs repository's `HEAD`, so a declined draft is missing from it — and `/dev-workflows:ready` reads a PRD folder's file from `<default-ref>` alone, counting a dev-stage draft toward the PRD's *Release Preparation* stage only once it is there: the two readers for which "what reads it reads your working copy" does not hold, which `/docs-workflows:release-notes` Phase 8 step 1a names in its line above the array. None gates on it, and §3.4 names no row for it"
   - After: "… `/docs-workflows:docs-audit` reads the drafts under `$SPECS_PATH` for its `release` kind — at the specs repository's `HEAD`, so a declined draft is missing from it — `/dev-workflows:ready` reads a PRD folder's file from `<default-ref>` alone, counting a dev-stage draft toward the PRD's *Release Preparation* stage only once it is there, and `/docs-workflows:docs-write` reads the drafts a `release` unit's evidence names from `<default-ref>` alone, so a declined draft is missing from the *What's new* page it drafts: the three readers for which "what reads it reads your working copy" does not hold, which `/docs-workflows:release-notes` Phase 8 step 1a names in its line above the array. None gates on it, and §3.4 names no row for it"
2. **RN:791, `/release-notes`' decline line.**
   - Before: "… a later /release-notes run reads it only while the checkout stays where it was written; /docs-workflows:docs-audit, which reads the drafts at HEAD, does not see it at all; and, where this draft is a dev-stage one, /dev-workflows:ready counts it toward the PRD's Release Preparation stage only once it is on the default branch — whatever the second option says about your working copy."
   - After: "… a later /release-notes run reads it only while the checkout stays where it was written; /docs-workflows:docs-audit, which reads the drafts at HEAD, does not see it at all; /docs-workflows:docs-write, which reads the drafts on the default branch alone, leaves it out of its version's What's new page until it is there; and, where this draft is a dev-stage one, /dev-workflows:ready counts it toward the PRD's Release Preparation stage only once it is on the default branch — whatever the second option says about your working copy."

**Truth edits these two make necessary**, under the standing approval for DOC-D-G1, each named in the pull request:

3. **RN:786**, the sentence of step 1a that introduces the decline line, in the same paragraph.
   - Before: "— the array's "what reads it reads your working copy" holding for every reader but `/docs-workflows:docs-audit` and `/dev-workflows:ready`: `/docs-audit` reads the drafts at the specs repository's `HEAD` and so misses one left uncommitted, and `/ready` counts a dev-stage draft toward the PRD's *Release Preparation* stage only once it is on the default branch, and a pm-stage one never."
   - After: "— the array's "what reads it reads your working copy" holding for every reader but `/docs-workflows:docs-audit`, `/dev-workflows:ready` and `/docs-workflows:docs-write`: `/docs-audit` reads the drafts at the specs repository's `HEAD` and so misses one left uncommitted; `/ready` counts a dev-stage draft toward the PRD's *Release Preparation* stage only once it is on the default branch, and a pm-stage one never; and `/docs-write` drafts a version's *What's new* page from the drafts on the default branch alone."
4. **PH:435, §4.0's class table, its *advisory* row.** The sentence names the readers of `release-notes.md` that do not read the working copy.
   - Before: "… and `release-notes.md`, which `/docs-workflows:docs-audit` reads at `HEAD` and `/dev-workflows:ready` on the default branch, are the two cases."
   - After: "… and `release-notes.md`, which `/docs-workflows:docs-audit` reads at `HEAD`, and `/dev-workflows:ready` and `/docs-workflows:docs-write` on the default branch, are the two cases."
   - "The two cases" counts artifacts, `_conformance.md` and `release-notes.md`, and stays two. The row sits inside `handoff-to-main`'s entry, so `reference-parts/phase-handoff/handoff-to-main.md` is regenerated by `scripts/reference-parts.py` in the same commit.

**Left as they stand.**

- PH §5 rule 2's named readers (PH:692). The rule covers a consumer of a **gated** deliverable, and `release-notes.md` is advisory.
- `workflows-core:specs-repo-git`, and `.claude/rules/workflows-core-git.md`'s counts. `/docs-write` already reads the specs repository at `<default-ref>` and writes only its bookkeeping there, so it joins and leaves no class.
- The register's rows for every other artifact.

No other edit of this batch touches a GIT-G1 file. F3-D4's decline line is in FH §6.5, a docs-workflows reference.

## Sweeps and budgets

**The sweeps are by subject**, over the scope `.claude/rules/claim-sweep.md` refinement 4 gives, counted before and after each edit, wrap-insensitively (refinement 7). No list below is the set. Each subject's known sites are named only as a start.

| Batch | Subject | Known sites |
|---|---|---|
| 1 | what the caller of `edit` matches to restore the backlog | FH §6.4, DW:372, DV:77, DC:1840, BL's docstring and self-test, BKR:15 |
| 1 | whether a backlog run fetches | FH:161, BR §4, the three docs pages |
| 1 | which refs `moved --records` reads, and how many | BL:93-97, the `/docs-capture` docs page (its `--next` line and *Limits*), DW:136, TF |
| 2 | who reads `documentation_paths` | PS:140, `key-discovery.md` §1, the profile's docs page |
| 2 | where a drafted page's navigation entry goes | DW:172, UB:40, the `/docs-write` page |
| 3 | who renders a *What's new* page | ST:73, DW:100, DV:156, DC:126, the route page, RAT:759 |
| 3 | which specs documents a backlog run reads | BKR:19, BR §3 and §8, DW:519, RAT:759 |
| 3 | the readers of `release-notes.md` | PH:435, PH:472, RN:786, RN:791, RNT §1, `.claude/rules/release-notes.md`:35 |
| 4 | who changes an existing walkthrough step | S2's Goal 3, EC:164, DV:220, DV:418, DV:824, WC's *Hard rules*, the `/docs-verify` page |
| 4 | what `verified` asserts for a user page | EC:23, EC:63, BF:113, BKR:21, the route's step 6 |
| 4 | what sends a user unit to the unresolved exit | DV:220, DV:518, BF:148, the `/docs-verify` page's *Limits* |

The exclusivity probe (refinement 3) runs over "only", "never", "no command", "by hand", "pasted" and "the two readers".

**Budgets**, measured with `LC_ALL=C.UTF-8 wc -m` at the base:

- `CLAUDE.md`: 35,845 of 36,000. This batch edits nothing there. It adds no command, agent, reference file, hook, skill or environment variable.
- BKR: 17,592 of 20,000. Batches 1, 3 and 4 add about 700 characters.
- BKM: 19,378 of 20,000. The `/docs-write` and `/docs-verify` map lines grow in batches 2, 3 and 4. Where an edit would pass 20,000, a map line moves first into a new `.claude/rules/docs-workflows-backlog-map-2.md` sharing BKM's `paths:`, as BKR was split out of `.claude/rules/docs-workflows.md` (BKR:11).
- `.claude/rules/workflows-core-git.md`: 19,763. This batch does not edit it.

## Release shape

**Four batches, each released on its own.** Each is a minor of `docs-workflows`. Batch 3 is also a patch of `workflows-core`. No other plugin changes. Version numbers are taken at each landing, since other work merges meanwhile; at the base they would be 1.51.0 to 1.54.0 and 1.109.5.

| Batch | Entries | Plugins | Why in this order |
|---|---|---|---|
| 1 | F1, F2, F3 | `docs-workflows` | the smallest; centred on BL; F2-D1's fetch serves F3 |
| 2 | F4, F5 | `docs-workflows` | its first task is F4-D2's measurement; before batch 3, since both edit DW Phase 2 and a `release` page is placed by it |
| 3 | F6 | `docs-workflows`, `workflows-core` | the two GIT-G1 edits; the only batch crossing plugins |
| 4 | F7, F8 | `docs-workflows` | the largest; both change the walk, EC §4 and §5, and BL's walk verbs, so one shape change, not two; its first task is F8-D3's measurement |

Within batch 4, F7's tasks come before F8's. Where F8's measurement or review runs long, F7 can release alone, as S3's plan kept its `notes` form separable.

Each batch takes the family's review routine: a review per task, a final review, and an independent review of the whole diff before its pull request.

**Coupling.** Only batch 3 couples two plugins. With newer `docs-workflows` and older `workflows-core`, PH's register and class table do not name `/docs-write` as a reader. No program reads the register at run time, so nothing breaks; a producer's prose is incomplete. The reverse names a reader not yet installed, which is harmless. Update both together. Batch 3 writes its bullet in `.claude/rules/plugin-updates-coupling.md`.

## The to-fix, feature-gaps and to-test updates

**TF.** Each entry is deleted in the commit that fixes it (TF:3). Two residuals are by nature not closable: BASE-MOVED-STALE's local merge whose pull request was closed (F2-D3), and CAPTURE-IN-FLIGHT's record on another machine never pushed or never committed (F3). Each is made observable where a run meets it. Q5 asks whether each moves to TF's *Accepted — known, not to fix*, with its observable sign, or stays as a narrowed entry. A new item any batch's review leaves is added as each batch adds what its review leaves. The DOC-D-G1 section's opening paragraph gains one sentence per batch, as each earlier batch added one.

**Feature-gaps.** The DOC-D-G1 heading and row in `docs/superpowers/reviews/2026-10-26-feature-gaps-review.md` gain this design, then each batch's version. DOC-D-G2's heading gains F2-D2's note: `/docs-drift`'s backward edges must re-read the presumption.

**`docs/superpowers/to-test-on-real-project.md`** gains one live check per batch:

1. a `--next` run in a shallow clone whose base drafted a unit, passing it over;
2. a non-scaffolded mdBook or Jekyll repository, a drafted page placed in its navigation file;
3. a `release` unit drafted from two PRD folders' drafts and built;
4. a walk that retargets a renamed control, and an `explanation` page walked and attested to `verified`.

## Risks across the batch

- **Four releases in a row** each touch DW, DV or DC, and each edits a shipped command. Each batch's fixtures, the self-test, and a re-run of the earlier batches' fixtures are the check.
- **The walkthrough's format changes twice in one batch** (F7, F8). They land as one self-test change in batch 4.
- **The fetch (F2-D1)** adds a network call to every backlog run. Where the network is slow, its timeout bounds it; where it is absent, the run says so and goes on.
- **`verified`'s meaning widens** (F8). The walkthrough records which claims were attested, and the reader can weigh them.

## Questions for the maintainer

1. **The fetch before the base read (F2-D1).** FH:161 states, on purpose, that nothing in a backlog run fetches. F2 and F3 rely on a fetch to see a base move or a record pushed since this machine's last fetch.
   - **Recommended: one fetch of `origin` before the base read**, its output discarded, its failure reported with the last fetch's age, never a stop. It writes only remote-tracking refs, and `/docs-write` already pulls on every cut.
   - Alternative: no fetch. The consent gives the last fetch's age and says to fetch first. Case (c) of F2 and the third row of F3's table then stay open, observable only.
2. **STEP-RETARGET's second half: removing a step whose control is gone (F7-D3).** The approval names retargeting. TF:299 asks for removal too, and it changes Goal 3 further.
   - **Recommended: include it**, on the walker's own answer to a question that says what it does, never on a step with a capture after it, never renumbering. Without it, a `blocked` step whose control is gone still needs a hand edit, and the entry stays half open.
   - Alternative: retargeting alone. TF keeps a narrowed STEP-RETARGET for the gone case.
3. **A `release` page's gates (F6-D5).**
   - **Recommended: assembled by `release-drafts` and the run, with no Opus write and no Opus review**, held to its drafts byte for byte by the transcription test, with style and build still run. The page cannot drift from its drafts, and a run costs no Opus dispatch.
   - Alternative: `doc-writer` under a release brief, then the transcription test and the usual Opus review. Two Opus dispatches per page. The writer handles a repository's own frontmatter conventions, which the fixed form does not.
4. **`/docs-verify` and a `release` unit (F6-D6).**
   - **Recommended: keep refusing it in this batch.** A *What's new* page is verified by hand at the route's step 6, as an `explanation` page is today, its stop line saying so.
   - Alternative: take it once F8 lands. Its walkable claims are walked and the rest attested. The cost: a long walk for a large release, and a check of F8's batched form on such pages.
5. **The two residuals that are not closable (F2-D3, F3).**
   - **Recommended: move each to TF's *Accepted — known, not to fix***, with the observable sign each run now gives, and delete both entries.
   - Alternative: keep each as a narrowed entry.
6. **Where F8's measurement is made (F8-D3).**
   - **Recommended: the live project's backlog where one stands at plan time, otherwise the proxy of 40 public pages**, the plan recording which.
   - Alternative: wait for a live backlog. Batch 4 then waits too.
7. **The release shape.**
   - **Recommended: four batches, each released on its own**, as S2's fourth question chose for its sub-project. Each fix reaches users as soon as it passes review, and the riskiest batch comes last.
   - Alternative: one release after batch 4. Fewer version bumps, and every fix waits for the largest.

## What is left to the builder

- **Wording**: each new stop code's line; the question texts around the fixed arrays; the decline and consent lines.
- **BL**: the JSON of `base.presumed`, `base.why`, `base.dropped`, `records.outside_class`, `records.worktrees` and `records.unreadable_worktrees`; the choice between batched and per-ref records reads (F3-D1); the verbs `release-drafts`, `walk-retarget`, `walk-remove`, `walk-attest` and `walk-record --attestation`, with their exits; EC §4's new out-of-shape reasons; the self-test's cases.
- **The programs**: the sibling test (F5-D1); the added-lines test (F4-D4); the transcription test (F6-D5).
- **F4-D1's table**, as F4-D2's measurement leaves it.
- **F5-D3**: where `code-scanner`'s handoff already carries a field that excludes paths, using it instead of filtering the return.

**Fixtures, as traced runs**, beyond each section's tests: each earlier batch's fixtures re-run after each later batch; a `--batch 3` mixing a `release` unit, a page placed in a navigation file and one placed by regenerate; a walk that both retargets a step and attests a claim, ended by *Stop* and resumed.
