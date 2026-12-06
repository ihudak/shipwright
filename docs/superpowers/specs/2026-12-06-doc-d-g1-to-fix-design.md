# DOC-D-G1 fix batch: eight of the ten to-fix entries

Date: 2026-12-06. Status: **revision 2, for the maintainer.** Revision 1 (`2e92729fc`) went to an independent design review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/design-review.md`: 3 Critical, 20 Important, 11 Minor, six missing questions; verdict *approve with changes*). Revision 2 answers every finding; *Revision 2* below maps each to where it is settled. The maintainer's approvals of 2026-12-06 bind the design; they are restated in *The approvals*. Base: `main` at `745c8d5c3` (`docs-workflows` 1.50.0, `workflows-core` 1.109.4). Every `file:line` citation is at that commit and was re-read for revision 2. Anything not grounded in a citation is marked *assumption*. Each decision `F<n>-D<m>` is the author's. The nine questions at the end are the maintainer's. Where a decision waits on one, the body is written for the recommended answer, and the question says what changes under the other.

This batch fixes eight of the ten entries under *From DOC-D-G1* in `docs/superpowers/to-fix.md` (TF:258-311). The other two, VERIFIED-NO-DRAFTED and CAPTURE-STALE, are lifecycle edges back. They go to the next track's design, DOC-D-G2's `/docs-drift`, which the maintainer reviews. This batch does not touch them.

The three DOC-D-G1 designs are this one's parents and its model of form. Where this design changes one of their approved decisions, or a rule a shipped file states, *Departures* names it with its authority.

## Terms and abbreviations

**Terms.**

- **A backlog run** is a run of `/docs-write`, `/docs-verify` or `/docs-capture`. Each takes the documentation backlog's units one at a time and moves each unit it finishes (P:13).
- **A unit** is one entry of the backlog, `.dev-workflows/docs-backlog.yml`: one page to write.
- **The base** is the documentation repository's default branch. `backlog-lines.py moved` reads it as `origin/<base>`, and also reads the local `<base>` where that holds commits `origin/<base>` lacks (BL:45-58).
- **The base read** is the `moved` call a backlog run makes before its consent. It says which units the base, or another unmerged branch, has moved.
- **A record** is the account an interactive capture keeps of the steps a person has answered, at `.dev-workflows/records/<unit-id>.yml` (EC:137). A record changes no status, so only a read of the ref or the working tree that holds it shows a capture in flight (S3-D9).
- **A walk** is `/docs-verify` asking a person one question per walkthrough step, on a user page.
- **An uncoverable claim** is a claim on a user page that no step of the five walk verbs can observe. `walkthrough-composer` marks it so, with a reason (WC:72-77).
- **The stamp** is the `stamp:` mapping a walkthrough carries, naming the page and its git blob as they stood when a walk began; recorded answers count only behind a stamp that still names the page as it stands (EC:99-108, :192).
- **GIT-G1** is the family's git-discipline track. Its files — `workflows-core:phase-handoff`, `workflows-core:specs-repo-git`, their rules files, and each producer command's handoff lines — change only with the maintainer's approval by name. A truth-only fix is the exception: for DOC-D-G1 the maintainer gave a standing approval to make a plainly false GIT-G1 sentence true, each such edit named in the pull request. That approval excludes new rules and class changes.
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
| **FH**, **GL**, **KD** | `references/finish-and-handoff.md`, `references/gate-ledger.md`, `references/key-discovery.md` |
| **RNT**, **ST**, **PS** | `references/release-note-types.md`, `references/docs-workflow/scaffold-tree.md`, `references/docs-profiles/docs-profile-schema.md` |
| **WC** | `agents/walkthrough-composer.md` |
| **PH**, **BRUN** | `plugins/workflows-core/references/phase-handoff.md`, `plugins/workflows-core/references/bounded-run.md` |
| **BKR**, **BKM** | `.claude/rules/docs-workflows-backlog.md`, `.claude/rules/docs-workflows-backlog-map.md` |
| **RAT** | `docs/maintainers/rationale.md` |

## Revision 2 — the review's findings

| Finding | Where it is settled |
|---|---|
| **C1** — nothing wrote a release page's navigation entry; the page transcribed by hand; the frontmatter lost the repository's conventions | F6-D4, F6-D5: `release-drafts` writes the body to a file and a program builds the page; `doc-writer` under a release brief adds only the frontmatter fields a new page takes and each placement target's entry, held by programs. Chosen over regenerate-only placement, which would leave release pages outside a scaffold with no entry — NO-PLACEMENT-TARGET again |
| **C2** — refusing an absent draft is a gate on an advisory artifact | Q4. The body is written for the recommended answer, drafting from what the default branch holds (F6-D1), which keeps "None gates on it" true |
| **C3** — a pure-rationale page composes to zero steps | F8-D5: a zero-step walkthrough, specified end to end |
| **I1** — `FETCH_HEAD`'s age is wrong after a failed fetch | F2-D1: no age is given; the consent says the refs are as last fetched |
| **I2** — the fetch's cap had no mechanism | F2-D1: `bounded.py`, its Bash timeout, a printed exit, a test for `origin` that prints no URL, `--no-recurse-submodules`; BR:95 and FH:151 swept; Q1 states the network call and the ref writes before the consent |
| **I3** — B46's rule departed from unnamed; "fails closed" overclaimed; a third residual | F2-D2; *Departures*; *Residuals*; Q2 |
| **I4** — F3-D1 had no cap | F3-D1: a ref cap and a wall-clock budget, the rest counted and named |
| **I5** — worktree false positives | F3-D3: a worktree counts only where its record is uncommitted there, or its HEAD is detached; the git version fallback; each call capped |
| **I6** — the allowlist admitted executed files; the sibling test matched too loosely; internal units | F4-D3; Q3 |
| **I7** — the sibling test defeated the table's own rows; the row rule did not decide; the sample was unspecified | F4-D2, F4-D3 |
| **I8** — F4-D4 tightened existing `nav:` targets; a navigation file under a content root was ambiguous | F4-D4; *Departures*; Q3 |
| **I9** — the version had no class and was matched against free text | F6-D2 |
| **I10** — per-version pages against per-major pages; a page left stale by a later draft | Q5; F6-D8; *The to-fix updates* |
| **I11** — P-D15 miscited; the review rationale's two premises false | F6-D6; *Departures*; Q6 |
| **I12** — no failure path after `walk-retarget` or `walk-remove` | F7-D5 |
| **I13** — the step before a gone control; two capture rules | F7-D3 |
| **I14** — classes 4 and 5 are walkable | F8-D1: class 5 keeps its own remedy; class 4 is Q8 |
| **I15** — *Can't tell* had no exit | F8-D1, F8-D6 |
| **I16** — the attestation block rebuilt on every run | F8-D2 |
| **I17** — attested claims and bases in the commit message | F8-D2: never in a message; in the walkthrough, the report and the pull-request draft; the question warns |
| **I18** — the measurement's rules were loose; the batched form switched on by threshold | F8-D3; the batched form is Q8 |
| **I19** — a cross-machine coupling; "F7 can release alone" | *Release shape* |
| **I20** — *Departures* incomplete | *Departures* |
| **M1** | F1: the invariants and DC:1857 named; BL:412-413 read right |
| **M2** | F3-D2: `ahead` computed |
| **M3** | F7: the cost sentence corrected |
| **M4** | F7-D2: another step's `expect` changes only where that step was answered `differs` |
| **M5** | *Sweeps and budgets*: `CLAUDE.md`:99 and BKR:11 edited on a split; the coupling file's budget |
| **M6** | F4-D2: KD §1's family paths are the one list |
| **M7** | F6-D4: legacy drafts, fences, and the stop line |
| **M8** | the sweep table |
| **M9** | F2-D1, F2-D4 |
| **M10** | F3-D4; *Residuals* |
| **M11** | F8: DC:1700 and :1924 cited |

## Intent

DOC-D-G1 shipped the three backlog runs in `docs-workflows` 1.43.0 to 1.50.0. Its reviews left ten entries in TF. The maintainer's rule is that an entry in TF is to be fixed, not kept. This design fixes eight of them, in four batches, each released on its own.

For each entry it gives the problem, the decision, what changes by file and phase, what stays, the risks, and what a reviewer should test. Two entries asked for a measurement before any design. For those, it says how the measurement is made and what each result decides.

## The ten entries

| Entry | Disposition | Batch |
|---|---|---|
| WHY-UNDO-COPY | fixed: an exit code replaces the copied text (F1) | 1 |
| BASE-MOVED-STALE | fixed where a cheap true test exists: a fetch, a lifecycle order, a test of origin's reflog; each residual named and observable (F2) | 1 |
| CAPTURE-IN-FLIGHT | fixed where closable: every ref read within a budget, outside-class refs counted, other worktrees read, the fetch; each residual named and observable (F3) | 1 |
| NO-PLACEMENT-TARGET | fixed: a closed table of conventional navigation files, measured first (F4) | 2 |
| DOCS-WRITE-DOCPATHS | fixed: `/docs-write` reads the field's navigation files, and filters its scan of `<top>` (F5) | 2 |
| WHATSNEW-WRITE | fixed: `/docs-write` drafts a `release` unit's page from the drafts (F6) | 3 |
| STEP-RETARGET | fixed: a walked step is retargeted on the walker's answer, and removed where the product dropped it (F7) | 4 |
| UNWALKABLE-CLAIMS | fixed: an attested answer for an uncoverable claim of three classes, measured first (F8) | 4 |
| VERIFIED-NO-DRAFTED | not this batch: DOC-D-G2's `/docs-drift` design | — |
| CAPTURE-STALE | not this batch: DOC-D-G2's `/docs-drift` design | — |

## Goals, non-goals, anti-goals

**Goals.**

1. Each of the eight entries is deleted from TF in the commit that fixes it. A residual no design can close is named in *Residuals*, made observable where a run meets it, and placed as Q9 decides.
2. A `release` unit's *What's new* page is drafted by `/docs-write`, in RNT's shape and in its drafts' own words, and committed with its navigation entry and its unit's move to `drafted`.
3. A user page whose claims no walk step can observe can still reach `verified` through `/docs-verify`, and `verified` says exactly what it then asserts.
4. A walkthrough step whose control or route was renamed, or removed, stops going stale.
5. A drafted page gets a navigation entry wherever the repository keeps its navigation in a file a writer can follow safely.
6. No backlog run works a unit a second time because a ref it reads is stale, unreadable or out of reach, wherever a cheap true test exists.
7. Two GIT-G1 edits, approved by name, and only the truth edits they make necessary.

**Non-goals.**

- VERIFIED-NO-DRAFTED, CAPTURE-STALE, and every `stale` edge (DOC-D-G2).
- `/docs-verify` and `/docs-capture` taking a `release` unit (F6-D7).
- A change to `/docs-audit`'s enumeration or grouping of `release` surfaces. Its one change is the title `docs-auditor` gives such a surface (F6-D2).
- A browser driver (EC:196).
- `verified → published` (BF:114).
- A change to `code-scanner`, `doc-location-finder` or any other `workflows-core` agent.
- A `schema_version` bump of the backlog.
- A new command, agent, reference file, hook, skill or environment variable. So `CLAUDE.md`'s counts do not move.

**Anti-goals.**

- A page edited by a run that does not move its unit (S2's anti-goals).
- A marker removed for any reason but a resolved claim (EC:203). This design widens what resolves a claim; it does not weaken the rule.
- A user claim resolved by reading code, or an engineering claim by observation (EC:204).
- A *What's new* page whose body differs, by a byte, from the drafts it was assembled from.
- An agent attesting a claim. Only the person walking attests.
- A step rewritten, renumbered or reordered by an agent. A step changes only on the walker's own answer in that walk.
- A ref name, a worktree path, a version string or a navigation file's path reaching a command, a page or an agent before its class test.
- A caller matching a script's prose to decide what to do.
- A value read from the backlog, a walkthrough or a draft entering a commit message (FH:180).

## The approvals

On 2026-12-06 the maintainer approved:

1. **WHATSNEW-WRITE**, with two GIT-G1 edits by name: PH §4.0's register row for `release-notes.md` gains `/docs-write` as a reader; and `/release-notes`' decline line names the new reader. This reverses P's third question, which chose to refuse `release` units.
2. **UNWALKABLE-CLAIMS**: a method by which `verified` can still assert a claim no walk step observes, such as an attestation outcome. It changes what `verified` asserts and EC §5's table. The entry asks for a measurement first.
3. **STEP-RETARGET**: `/docs-verify` may retarget a walked step whose control or route was renamed. This changes S2's Goal 3.
4. **No approval needed**: NO-PLACEMENT-TARGET, DOCS-WRITE-DOCPATHS, WHY-UNDO-COPY, BASE-MOVED-STALE and CAPTURE-IN-FLIGHT.

What they leave open is in *Questions*: the fetch (Q1) and the `--next` stop (Q2), which change stated properties; the added-lines test on existing targets and internal units in navigation files (Q3); the release decisions the approval does not settle (Q4 to Q6); STEP-RETARGET's removal half (Q7); how far attestation reaches (Q8); and where the residuals go (Q9).

## Departures

Each row is an approved decision, or a rule a shipped file states, that this design changes.

| Approved decision, or stated rule | This design | Authority |
|---|---|---|
| P's third question and P-D14: `release` units refused | `/docs-write` drafts them (F6) | approval 1 |
| P-D14 and BKR:19: a backlog run reads one kind of specs document, `ard.md` | also `release-notes.md`, for a `release` unit alone (F6-D1) | follows from approval 1 |
| P-D5's Phase 5 and Phase 8 (P:71, P:74) and the family's D17 and D20 (AUD:97): every drafted page takes an Opus write and an Opus review | a `release` page's body is assembled by a program; `doc-writer` writes only its added frontmatter and its navigation entry; no Opus review (F6-D5, F6-D6) | Q6 |
| `docs-auditor`'s rule that a surface's `title` is "what a reader would call it" (`agents/docs-auditor.md`:72) | a `release` surface's `title` is its version heading's text, exactly (F6-D2) | follows from approval 1 |
| S2's Goal 3 and S2-D3: no step rewritten, renumbered, reordered or removed | a step is retargeted, or removed, on the walker's answer in that walk; never renumbered or reordered (F7) | approval 3; removal is Q7 |
| S2's Q1 and its non-goal "An attestation outcome" | an `attested` answer for an uncoverable claim of classes 1 to 3 (F8) | approval 2; class 4 is Q8 |
| S2's Goal 4 (S2:112), DV:418 ("nothing is written to the walkthrough" before the unresolved exit) and BKR:21 ("A walk ending without the move takes no token") | an attestation answered *Can't tell* ends a begun walk with `[claims-unresolved]`, its record commit holding the walkthrough and the backlog (F8-D6) | approval 2; S2's Goal 4 requires a defined exit |
| EC §4: the walkthrough's format is frozen; a walkthrough holds at least one step (DV:174, WC:49, BL:222) | a result gains `renamed` or `gone`; a walkthrough gains a top-level `attestations:` block; a walkthrough may hold no step where it holds an attestation (F7, F8-D5) | approvals 2 and 3 |
| BR:95 ("reads only"), FH:151 and FH:161 ("nothing here fetches") | one capped fetch of `origin` before the base read (F2-D1) | Q1 |
| B46's rule: an unreadable base is "never compared with the working backlog alone" (BL:52-54; TF:291) | where no merge base can be read, the lifecycle order compares the two (F2-D2) | fix of BASE-MOVED-STALE, no approval needed; named because B46 measured the rule |
| `--next` and `--batch` go on past an unreadable base, with a warning (FH:161) | they stop where the base's own backlog cannot be read (F2-D2) | Q2 |
| S3-D9 and S3's R11 (S3:534): `moved --records` reads the first 60 refs past its drops | every ref within a cap and a budget, refs outside the class counted, other worktrees read (F3) | fix of CAPTURE-IN-FLIGHT, no approval needed |
| DW:248-259: the writing agents' third reach test holds a placement target's frontmatter | a placement target that is no page takes the added-lines test, existing `nav:` configs included (F4-D4) | Q3 |

Each earlier design keeps its text as history. The plan adds one dated line under each superseded decision in P, S2 and S3, pointing here, as S3's *Revision 5* records its amendment.

## Decisions

### F1. WHY-UNDO-COPY

**The problem.** `backlog-lines.py edit` can fail after it has written the backlog. In one of those cases — its undo failed on its own write, and the file still holds the edit's bytes — the caller must restore the backlog from the copy it took first. In every other case the caller must leave the backlog alone, since restoring could overwrite another writer's change. The script signals the case by exit 2 with a fixed stderr line, `WHY_UNDO` (BL:575-577). FH §6.4 step 4 quotes that line byte for byte. Three commands say the backlog's fate "turns on that line, matched whole" (DW:372, DV:77, DC:1840). Three invariants restore "on any line but the one §6.4 quotes" (DW:527, DV:1250, DC:2037). The script's docstring quotes the line too (BL:416-418). The self-test holds the copies equal (BL:4884-4900). The entry asks for a citation in place of the copy, "if a caller can match a cited text whole" (TF:285).

**F1-D1. The signal becomes an exit code.** `edit` exits **5** in exactly the case `WHY_UNDO` names today. It still prints the same line on stderr, for a person to read. No caller reads that line to decide anything.

The reasons:

- A caller cites an exit code by its number, as each command already cites `edit`'s exits 3 and 4 (DW:26). A number is the script's interface, stated once in its docstring.
- A text match needs the whole text in every caller. A number does not.
- Only one code path exits 5. A crash exits 1 and a signal exits otherwise; the caller rule reads both as 2, which leaves the backlog alone.

Rejected:

- A JSON token on stdout. On exit 2 the script prints nothing on stdout; the caller rule reads stdout as one JSON object only on exits 0, 3 and 4 (BL:412-413). A token on exit 2 would add a second channel whose word every caller copies.
- A fixed first word on stderr. It is a text match under another name.

**What changes.**

- **BL**, `edit`: the undo-failed path exits 5. The docstring's exit list gains *Exit 5*. Its caller rule changes from "Any exit but 0, 3 and 4 … is read as 2" to "Any exit but 0, 3 and 4, and for `edit` 5, … is read as 2". It says that `edit` exiting 5 ends the unit and stops the run, and that the caller restores the backlog from its copy. It quotes no stderr line. A walk verb never exits 5, so a 5 from one is read as 2.
- **BL** `--selftest`, `case_edit_undo_failed`: it asserts exit 5 and the unchanged stderr line. It drops the two text-equality checks. It adds two: the docstring names exit 5 as the one restore code; and FH §6.4 holds no copy of `WHY_UNDO`'s text, so a copy cannot come back unseen.
- **FH §6.4 step 4**: "Where it exited 5, which also stops the run, the run restores the backlog from its copy. Where it exited 2, the run leaves the backlog exactly as it is …", the rest of the bullet as it stands. No quoted line.
- **DW** Phase 9 (:372), **DV** (:77), **DC** (:1840): "turns on that line, matched whole …" becomes "turns on the edit's exit: 5 restores the backlog from its copy, as §6.4 step 4 of the finish says; 2 leaves it as it is". Each stop line's alternative that names the stderr line is reworded to name the exit.
- **DC**:1857, the record commit's edit, and every other site that lists `edit`'s exits — found by subject, not by this list — gains exit 5 beside 2.
- **The three invariants** (DW:527, DV:1250, DC:2037): "NEVER restore the backlog after `edit` exited 2 on any line but the one §6.4 quotes" becomes "NEVER restore the backlog after `edit` exited anything but 5, save after an exit 0 that §6.4 step 4 names".
- **BKR**:15: "It also holds `finish-and-handoff.md` §6.4's quote of the one stderr line …" becomes "It also holds `finish-and-handoff.md` §6.4 to `edit`'s exit 5, the one exit on which a caller restores the backlog after a failed write, and to no copy of that exit's stderr text".

**What stays.** The three texts `WHY_UNDO`, `WHY_RACED` and `WHY_UNDO_BLOCKED`, and their meaning. Exit 2's handling. Exits 3 and 4. BF:70's prose, which describes the three cases and quotes none; it is re-read and left. §6.4 step 4's exit-0 restore.

**Risks.** A caller site the sweep misses still works: the stderr line is unchanged, so an old text match still matches. A site that reads 5 as 2 and has no text match leaves the backlog unrestored, which is the safe side; the report names the copy.

**What a reviewer should test.**

- The self-test's harness that forces the undo's own write to fail sees exit 5 and the line.
- Each of the three commands restores on 5 and leaves the backlog on 2.
- `command grep -rn "undo failed on its own write" plugins` finds the text in BL alone.

### F2. BASE-MOVED-STALE

**The problem.** Since 1.44.4, `moved` names the base wherever the base moved a unit after the working branch left it, and every backlog run passes such a unit over or stops on it (TF:288). Three cases remain.

- **(a) `moved` cannot tell.** No merge base can be read — a shallow clone, an orphan branch, a merge base's backlog unreadable — or the base's own backlog cannot be read, or git fails (BL:52-54). The base is then listed as unreadable and names nothing. `--next` and `--batch` may choose a unit the base moved. A `<unit-id>` run goes on. FH §6.2's adopt question says only that continuing may work a unit again, and recommends neither answer (FH:161). Answered *Continue on <branch>*, the re-check reads the branch's own entry (DW:206), and the unit is worked a second time.
- **(b) A move only the local `<base>` holds.** `origin/<base>` was force-pushed without it, or a branch was merged into the local `<base>` and its pull request then closed. `moved` names it as it names an unpushed move (BL:58-60). The run passes the unit over, or stops on it, though no shared history holds that move any more.
- **(c) A stale `origin/<base>`.** The entry does not list this case, but it has the same subject. Nothing in a backlog run fetches (FH:161: "as last fetched, for nothing here fetches"). A move the base received after this machine's last fetch is not seen by the base read. On an adopted branch the re-check reads the branch's own entry, so the unit is worked a second time. The cut path is safe, since §6.2 pulls `<base>` before it cuts (FH:164).

The entry asked first for a measurement of how often a run meets an unreadable base. No run has recorded it (TF:289). The decisions below do not need it: each costs nothing where the base is readable. Each narrows case (a), (b) or (c); none closes all of it. What stays open is listed in *Residuals*.

**F2-D1. One capped fetch before the base read.** BR §4, *The base*, gains one step, made once per run by every backlog run whose base read leads to a consent, after `<base>` resolves and before the first `moved` call:

1. **Is there an `origin`?** `git -C '<top>' remote` prints the remote names alone, never a URL; the run tests for a line that is exactly `origin`. None: nothing is fetched, and the consent says the repository has no `origin`.
2. **The fetch**, under BRUN's cap, with the Bash tool's timeout at 65000 ms or more: `GIT_TERMINAL_PROMPT=0 python3 "${CLAUDE_PLUGIN_ROOT}/scripts/bounded.py" 60 git -C '<top>' fetch --quiet --no-tags --no-recurse-submodules origin >/dev/null 2>&1; printf 'fetch exit %s\n' "$?"`. Its output is discarded, as FH §3's rule discards the output of every fetch, pull and push, since git can print a credential that `origin`'s URL carries (FH:80). The run reads the printed exit alone, as FH:164 reads the pull's.
3. **Exit 0**: the consent says the run fetched `origin`. **Any other exit**, 124 (the cap) among them: the run goes on, and the consent says the fetch failed and the refs are as last fetched. No age is given: a failed fetch rewrites `FETCH_HEAD` too, and a linked worktree keeps its own, so its time says nothing true.

The fetch reaches the network and writes `refs/remotes/origin/*` and `FETCH_HEAD` before the consent. It touches no branch, no index and no working tree. It fetches no deeper history, so a shallow clone stays shallow; F2-D2 covers it. FH §6.2's pull already reaches `origin` on every run that cuts. Q1 asks the maintainer to confirm, since BR:95, FH:151 and FH:161 state the opposite on purpose.

**Not fetched:** a run that stops before any consent. DV Phase 1 test 1's *missing clause* (DV:154) runs `moved` to explain a stop, with no consent to report a fetch in; it makes no fetch, and its line says the refs are as last fetched.

**F2-D2. Where no merge base can be read, the lifecycle order decides.** Where the base's own backlog was read and holds the unit, and no merge base's backlog could be read, `moved` compares the two statuses by the order of BF §3's forward edges: `missing`, `captured`, `drafted`, `verified`, `published` (BF:106-117). No shipped command moves a unit backward along that order; only a hand edit does (BF:119).

This departs from B46's rule that an unreadable base is "never compared with the working backlog alone" (BL:52-54). B46 rejected a comparison of statuses alone because it passed over a unit the working branch had moved itself (TF:291). The order avoids that: a unit this branch moved forward has a working status later than the base's, which the order reads as "this branch moved it", never as the base's move.

- **A base status later in the order than the working status** means the base moved the unit after the working branch left it. `moved` names that base in a new member, `base.presumed: {<id>: [<base>…]}`.
- **A base status outside the five** — `stale`, or a value this release does not know — names the base in `base.presumed` too. BF:104's rule is that a reader leaves a unit at a status it does not know alone; here that means not working it.
- **A base status equal to the working one, or earlier**, leaves that unit untold, as today. For `/docs-verify` on the branch that drafted the unit, this is the ordinary case: the base still holds it `missing`, and the run goes on. Where both moved it — the base `missing → captured`, this branch `missing → drafted` — the base reads as earlier and the unit goes untold. That residual is named in *Residuals*.

`moved` also gives each unreadable base its cause, in a new member, `base.why: {<base>: "merge-base" | "backlog" | "git"}`: no merge base, or a merge base's backlog unreadable; the base's own backlog unreadable; git failing or timing out. A base for which every `--id` was presumed is no longer listed in `base.unreadable`.

Each caller acts on the members:

- **`--next` and `--batch`** pass a presumed unit over. Its reason: "<base> holds <id> at <status>, later in the lifecycle than this branch's <status>, and no merge base can be read here — a shallow clone, an orphan branch, or an unreadable backlog — so the run takes it that <base> moved it."
- **`--next` and `--batch`** stop where a base's `why` is `backlog` or `git`: `<RUN>_BASE_UNREADABLE: <base>'s backlog <could not be read | could not be read: git failed> — mend it, or name the unit: /<command> <unit-id>.` A read that cannot run never lets the run choose, as DW:141 already holds for the unmerged-branch read. Q2 asks the maintainer, since this stops every `--next` while the base's backlog is out of shape.
- **A `<unit-id>` run** stops on a presumed unit before its consent, with the command's `_BASE_MOVED` line in a presumed form. That form names both remedies: merge `<base>` into the branch, which gives the read a merge base; or, in a shallow clone, deepen it — `git fetch --unshallow origin` — and run again. It adds that where this branch set the unit back by hand, the same merge carries the branch's own status and lets the read tell.
- **A `<unit-id>` run** whose base's `why` is `backlog` or `git` goes on, as today. The person named the unit. The consent and FH §6.2's question say which case remains.

**F2-D3. A move the local `<base>` alone holds, and origin dropped.** Before `moved` reads the local `<base>`, it tests whether `origin/<base>` once held the local `<base>`'s tip and holds it no longer. It reads `git reflog show --format=%H refs/remotes/origin/<base>`, its 100 newest entries, and runs `git merge-base --is-ancestor <local tip> <entry>` on each until one exits 0. Where one does, and the local tip is no ancestor of `origin/<base>` now, a force-push dropped the local `<base>`'s extra commits upstream. `moved` then does not read the local `<base>` as a base, as it already does not read one that is an ancestor of `origin/<base>` (BL:56-57). It lists it in a new member, `base.dropped: [<base>]`, which the consent and the report name. No reflog, an expired one, or no entry that holds the tip leaves the read as today. Each call takes BL's per-call git timeout (BL:468).

This needs F2-D1: only a fetch moves `origin/<base>` past the dropped tip.

**What cannot be closed** is made observable. A branch merged into the local `<base>` alone, whose pull request was then closed, was never on `origin`. Nothing either history holds tells it from unpushed work. So where the local `<base>` alone names a move, the `_BASE_MOVED` stop and the pass-over reason say so and give both remedies: "moved on your local <base> alone, which origin/<base> does not hold: if that move is wanted, push <base>; if not, reset <base> to origin/<base> — git -C '<top>' branch -f <base> origin/<base>, from a branch other than <base> — and run again."

**F2-D4. The adopt question says what it knows.** FH §6.2 step 1, where a base is still listed unreadable, names its cause from `base.why`, and keeps recommending neither answer: whether to continue is the person's call, as FH:161 reasons. FH:161 says "as last fetched" twice — of the count's ref, and of `nothing here fetches` — and both become "as this run fetched it, or, where its fetch failed, as last fetched".

**What changes.**

- **BR §4** (:95): the fetch step, and what the consent says of it; "reads only" becomes "reads, after one fetch of `origin`".
- **BL** `moved`: `base.presumed`, `base.why`, `base.dropped`; the reflog test; the docstring's *A limit:* sentence (BL:58-60) rewritten to the case that stays; the self-test's literal of `moved`'s output, which now holds the three members, empty where they name nothing; a case for each rule.
- **FH §6.2** (:151, :161): F2-D4, and :151's account of what a backlog run reads.
- **DW** Phase 1: the `<unit-id>` base read (:131-136), the `--next` and `--batch` read (:141), the consent (:174), the new stop, the presumed and local-only forms of `DOCS_WRITE_BASE_MOVED`.
- **DV** Phase 1 (:154's missing clause, :179, :186-196) and **DC** Phase 1 (:163-165, :178-190): the same, with their own stop codes.
- The three commands' docs pages: their account of the base read, and *Limits*.

**What stays.** `moved`'s rule wherever a merge base can be read, which B46 and B48 measured (TF:291). The unmerged-ref status read and its caps. `--own-moves`. The cut path and its pull.

**Risks.**

- **The fetch's time and its failure.** Its cap bounds it; its failure costs only the warning the run gives today.
- **A false presumption.** Where this branch set a unit back by hand, the run passes it over or stops. The stop names the one merge that settles it.
- **The reflog test's cost**: at most 100 `merge-base` calls.
- **DOC-D-G2's new edges.** `/docs-drift` adds `published → stale → drafted`, which moves a unit back along the order. DOC-D-G2's design must re-read F2-D2 when it adds them. The feature-gaps DOC-D-G2 heading names this (*The to-fix updates*).

**What a reviewer should test**, on throwaway repositories, as B46 and B48 did:

- A shallow clone whose base drafted a unit: `--next` passes it over as presumed, and a `<unit-id>` run stops with the presumed line.
- An orphan branch, the same.
- The base at `missing`, the working branch at `drafted`: `/docs-verify` goes on.
- The base at `stale`: presumed.
- The base's backlog out of shape: `--next` stops with `_BASE_UNREADABLE`; a `<unit-id>` run goes on, the question naming the cause.
- `origin/<base>` force-pushed without a move the local `<base>` holds: the local `<base>` is not read, and `base.dropped` names it.
- An unpushed local move: named, with both remedies.
- A fetch that fails, `origin` pointing at a path that does not exist: the consent says the refs are as last fetched.
- A repository with no `origin`: nothing fetched, and said.
- A base move pushed after the last fetch: seen after the run's fetch.

### F3. CAPTURE-IN-FLIGHT

**The problem.** A record changes no status, so a run sees a capture in flight only by reading what holds the record (TF:308). `moved --records` reads the base, the local `<base>`, and the 60 newest refs past its drops; a ref whose name is outside the branch class is dropped before them (BL:60-67, :93-97). So four kinds of record go unseen: one on an older ref; one on a ref whose name is outside the class; one on a branch never pushed from the machine it was made on; and one left uncommitted there. Two more cases share the subject: a record pushed from another machine after this machine's last fetch; and a record left uncommitted in another worktree of this repository on this machine. An unseen record lets `/docs-capture` capture the unit a second time, and lets `/docs-write --next` draft it from the code.

**What can be closed, and what cannot.**

| Case | Closable? | By |
|---|---|---|
| a record on a ref past the 60 newest | yes, within a cap and a budget; the rest counted and named as unknown | F3-D1 |
| a record on a ref whose name is outside the class | yes, counted and never named | F3-D2 |
| a record pushed from another machine, not yet fetched here | yes, where the fetch succeeds | F2-D1 |
| a record uncommitted in another worktree on this machine | yes | F3-D3 |
| a record on a branch never pushed from another machine | no: no read on this machine can reach it | F3-D4, observable |
| a record left uncommitted on another machine | no, for the same reason | F3-D4, observable |
| a record on a branch a single-branch clone does not fetch | no: the fetch brings only the branch the clone tracks | F3-D4, observable |

The entry asked first how often a real repository's unmerged branches pass 60. F3-D1 removes the question: it reads every ref up to a cap, and the plan measures its cost instead. The entry also asked how often a capture is left unpushed. No run has recorded it; F3-D4 makes each instance visible where it happens.

**F3-D1. Every ref is read for records, within a cap and a budget.** `moved --records` reads the record path on each ref under `refs/heads` and `refs/remotes/origin` past its drops, newest first, not only the first 60. It stops at whichever comes first: 2,000 refs read, or 20 seconds of wall-clock time spent on the records read. Each ref it did not read is counted in a new member, `records.unread: <n>`, and a caller names that count at the consent as refs whose records are unknown, never as none, as BL:104 already holds for an unreadable ref. The status read keeps its caps, 60 examined and 20 kept (BL:466-467), since it reads and parses a blob per ref.

The builder chooses between one `git ls-tree` per ref, as today, and one batched `git cat-file --batch-check` process over every `<oid>:<path>`. Either way BL:99-104's rule holds: a tree git cannot read locally is unknown, never none, and git fetches nothing. The plan's first task measures the read on a repository of 1,000 refs. The `moved` call's own Bash timeout is set above the budget, the status read's worst case and BL's per-call git timeout (BL:468) together, as BRUN requires of a capped call.

**F3-D2. A ref outside the branch class is read and counted.** Its record is read as any ref's is, and its name is never printed. Its `ahead` is computed as any ref's is, `git merge-base --is-ancestor <oid> HEAD` by its object id, which needs no name. A new member, `records.outside_class: {<id>: [{"ahead": <bool>}…]}`, gives one entry per such ref. Callers treat each entry as an unmerged ref's record, by the rules they already apply to `ahead` (DC:173, :183; DW:141): `--next`, in `/docs-capture` and `/docs-write`, passes the unit over where any entry is `ahead: true`, its reason giving the count; a `<unit-id>` consent names the count of such refs, as refs whose names the run does not print. A forged ref can only make a run pass a unit over or raise a warning, as DW:141 says of named refs.

**F3-D3. Other worktrees on this machine.** A record committed on another worktree's branch is on a ref, so F3-D1 reads it. What a ref cannot show is a record that worktree holds uncommitted, or one committed on a detached HEAD there. So `moved --records` lists `git worktree list --porcelain -z`. For each worktree but the one `--repo` names, not marked `prunable`, it holds the path to the absolute-path class, then asks git, under BL's per-call timeout and within F3-D1's budget: `git -c core.fsmonitor=false -C '<worktree>' status --porcelain -z --untracked-files=all -- ':(literal).dev-workflows/records/<id>.yml'`, and `git -C '<worktree>' symbolic-ref -q HEAD`. A worktree counts for the unit where the status prints anything — the record untracked or modified there — or where HEAD is detached and the record path exists in its HEAD's tree. A worktree whose record is committed on its branch, and unchanged, does not count: that is the ordinary layout, where every worktree holds the merged record a branch resumes (DC:184).

A new member, `records.worktrees: {<id>: [<path>…]}`, names each worktree that counts. One git cannot answer for, within its timeout or the budget, is listed in `records.unreadable_worktrees`. Where `git worktree list -z` is not supported (git before 2.36), the read is skipped, and the consent says that records in other worktrees are unknown. Callers treat a counted worktree as an unmerged ref with `ahead: true`: `--next` passes the unit over; a `<unit-id>` consent names the worktree's path, as data, recommending nothing, as DC:173 does for a ref.

**F3-D4. What cannot be closed is made visible.**

- **At the push offer.** FH §6.5, where the run made a record commit — `/docs-capture` after *Stop* or after a unit-level end (DC:1276, :1862) — prints one line above its array, before §6.5's own *<k> commit(s)* line where that is printed: "If you decline, this capture in flight stays on this machine: /docs-capture and /docs-write --next on any other machine cannot see it, and may capture this unit again or draft its page from the code." It is a docs-workflows line, not a GIT-G1 one, and it follows the pattern of GIT-G1's decline lines.
- **At the consent.** The consent of `/docs-capture`, and of a `/docs-write` run that takes a `missing` how-to or tutorial, says once that a capture in the session made on another machine is seen here only once its branch is pushed and fetched; whether this run fetched `origin` (F2-D1); and, where `git config --get-all remote.origin.fetch` holds no `*`, that this clone fetches one branch, so a record on any other is not seen.
- **On the pages.** The `/docs-capture` and `/docs-write` docs pages state each residual in *Limits*.

**What changes.**

- **BL** `moved --records`: F3-D1 to F3-D3, the docstring, the self-test.
- **DC** Phase 1: unit test 7 (:153), *The base read* (:163), *`--next`* (:178-190); the consent (:435).
- **DW** Phase 1: *A record here* and the `--next` read (:136, :141); the consent (:174).
- **FH §6.5**: the decline line, printed only where a record commit was made.
- The docs pages, *Limits*.

**What stays.** What a record is, and that it changes no status (S3-D9). The `ahead` rule. The status read's caps. DC's resume. `/docs-verify`, which reads no record (EC:137).

**Risks.** A repository with thousands of refs reaches the cap or the budget, and the consent names the refs left unread. A worktree on a disk that is not mounted takes BL's per-call timeout once and is listed unreadable, never read as holding none.

**What a reviewer should test.**

- A record on the 61st newest ref: seen.
- Two thousand and one refs: one counted in `records.unread` and named at the consent.
- A record on a ref whose name is outside the class: counted, its `ahead` computed, and the unit passed over.
- A record left uncommitted in a second worktree: seen, and named.
- Three worktrees each holding the merged record unchanged: none counted, and `--next` resumes the unit.
- A record pushed from a second clone after the first clone's last fetch: seen after the run's fetch.
- A *Stop* whose push is declined: the decline line printed first, above the array.

### F4. NO-PLACEMENT-TARGET

**The problem.** Where no build config holds a generated navigation block — a repository `/docs-init` did not scaffold — a drafted page's entry goes to each placement target: each `linked_from` path of the target `doc-location-finder` proposed, and each config holding a `nav:` key (DW:172). Where none exists, the run places nothing, and the report says the repository's own navigation decides. A build strict about pages left out of its navigation fails, and the unit does not commit. Any other build passes, and the page is committed with no navigation entry (TF:268).

**F4-D1. A closed table of conventional navigation files.** Where F5-D1 found no navigation file, DW Phase 2 step 3 tries a closed table of navigation files, each at a path a generator's own documentation fixes. The table lives in DW Phase 2 step 3, since the step says its rules are the command's own (DW:172). Each row is tried as F5-D1 tries a named file: the same tests (F4-D3), the sibling test among them. A path is never searched for: only a file at a row's fixed path is tried. The candidate rows, which the measurement (F4-D2) confirms or drops:

| Generator | Path | Form | A sibling's reference, as the file holds it |
|---|---|---|---|
| MkDocs with the awesome-pages plugin | `.pages` in the new page's directory | YAML, a `nav:` list | the page's file name, relative to that directory |
| MkDocs with literate-nav; mdBook; GitBook | `SUMMARY.md` at the content root | a Markdown list of links | the page's path relative to the file's directory |
| Jekyll, with a data navigation | `_data/navigation.yml` beside the site's build config | YAML list | the page's permalink, `/<path without extension>/` |
| Docusaurus, with JSON sidebars | `sidebars.json` beside the site's build config | JSON | the page's doc id, its path from the content root without extension |

"Beside the site's build config" means in the directory that holds the build config a `builds[]` entry names, or in `<top>` where the profile records none.

**Navigation kept in code is never edited.** Where the run finds `sidebars.js`, `sidebars.ts`, `.vitepress/config.*`, `docusaurus.config.*` or `astro.config.*` beside the build config, it names the file in the consent and the report: "navigation is kept in <path>, which is code this run does not edit — add the page's entry there by hand."

**F4-D2. The measurement, first, and one list.** The entry asks to measure "over the repositories that meet the case" (TF:269). The plan's first task of batch 2 makes it.

- **The sampling rule, fixed before any repository is read.** For each of MkDocs without a `nav:` key, mdBook, GitBook, Docusaurus, Jekyll, Hugo, VitePress and Sphinx: a public code search for the generator's own config file name, sorted by stars; the first three results whose repository holds a documentation site that `/docs-init` did not scaffold and, for MkDocs, whose config holds no `nav:` key. 24 repositories. A result skipped is recorded with why.
- **What is recorded, per repository.** Where its navigation lives: a data file, a Markdown list, code, page frontmatter, or the directory listing. The file's path. What F4-D3's sibling test prints on it for three of its pages. Whether an entry copied from a sibling's form, for a new page, builds.
- **What decides a row.** A row ships only where, on at least one sampled repository: the form is data or a Markdown list; the generator's documentation fixes the path; the sibling test finds a sibling; and the copied entry builds. A candidate failing one stays out. A form the sample shows that meets all four joins.
- **One list.** KD §1's *family's own paths* are "stated here once and cited everywhere else" (KD:36-63); they already name `**/.pages`, `**/SUMMARY.md` and the code forms. F4-D1's table cites that list, and each row it ships is added there where missing — `**/_data/navigation.yml` and `**/sidebars.json` are — so that `/document`'s and `/release-notes`' commit scan reads a commit touching such a file as documentation, as it reads the rest. That widens those commands' commit scan by those globs; the sweep names it.
- **The record.** The plan's progress file and the batch's commit message, as B46 recorded its measurement.

**F4-D3. What a navigation file must pass**, whether `documentation_paths` names it (F5-D1) or a row of F4-D1's table does. Each test fails closed; a file failing one is named in the consent with the test it failed.

1. **Class and place.** The path passes `rel-path`, and the containment test inside `<top>` (BR §3). It is no symbolic link, and a regular file of at most 256 KiB.
2. **Not executed.** It is none of: a `builds[]` entry's config; a file a build reads as its configuration or manifest — `mkdocs*.yml`, `docusaurus.config.*`, `_config.yml`, `book.toml`, `hugo.*`, `config.toml`, `config.yaml`, `conf.py`, `package.json`, `netlify.toml`, `vercel.json` — at any depth; and no path with a segment opening with `.` but the file name `.pages`. So no CI workflow, `.vitepress/` or `.github/` file can be a target.
3. **Its form.** Its extension is `.yml`, `.yaml`, `.json`, `.toml` or `.md`.
4. **The sibling test.** A program finds, as a whole token, the reference of at least one page git tracks under the new page's content root, in each form the row's last column gives — the path relative to the content root, to `<top>` and to the file's own directory, each with and without its extension, and the permalink form. A whole token is bounded on each side by the start or end of the line, whitespace, a quote, `(`, `)`, `[`, `]`, `{`, `}`, `,` or `:`. A page whose name without extension is `index` or `README` is never a sibling, since such a name matches almost any file.
5. **The unit's visibility.** For an internal unit, a navigation file is a target only where it lies under the content root's `internal/` tree. A file outside it would list an internal page in the public site's navigation, as DW:172 keeps internal entries off a public config. Q3 asks the maintainer.

**F4-D4. A placement target that is no page takes only added lines.** Today the writing agents' third reach test holds each placement target's frontmatter byte for byte (DW:248-259). For a page that stands. For a `nav:` config or a navigation file it tests almost nothing, since such a file rarely opens with `---`. So every placement target that is not a `linked_from` page — an existing `nav:` config, and a navigation file wherever it lies, under a content root included — takes a program in place of the frontmatter test. It exits 0 only where:

- every line of the copy stands in the file, in order and unchanged;
- the added lines form one run of at most 20 lines;
- the added run holds the new page's reference, as a whole token, in a form F4-D3's sibling test accepts;
- and nothing else changed, but that the line directly before the run may differ from the copy's line by a trailing comma alone, since a JSON list needs one.

Any other change is a refused write: a unit-level end, the file restored (FH §6.4). This binds existing `nav:` config targets too. An `mkdocs.yml` is also where a build's hooks are named, so an unbounded edit there is executed at Phase 7. The cost: an edit that must restructure a line — a scalar entry turned into a nested list, an empty `[]` filled — ends the unit, and the page's entry is added by hand. Q3 asks the maintainer.

**What changes.**

- **DW** Phase 2 step 3: the table, the code forms, F4-D3's tests, the order of F5-D1 then F4-D1, and the consent's text for each target and for none.
- **DW** Phase 5: F4-D4's program, in place of the frontmatter test, for every target that is no `linked_from` page.
- **DW** Phase 3's re-check (:207): each navigation file found is re-tested, as each placement target is.
- **KD** §1: the two globs (F4-D2).
- **UB** §2 (:40): "each is an existing page or navigation config" becomes "an existing page, navigation config or navigation file". UB §3.3 (:148) stands: "add only the page's entry … in the form the file's sibling entries take".
- The `/docs-write` docs page.

**What stays.** Regenerate's precedence: where it applies there is no placement target (DW:172). R20's two kinds of target. A batch asking nothing at placement. The frontmatter test for a `linked_from` page.

**Risks.**

- **A file that passes every test and is not navigation** gains one entry. The consent shows each target before the write; F4-D4 bounds the edit.
- **A writer that shapes the entry wrongly** breaks the build: a unit-level end, the file restored.
- **A generator changing its conventions.** The table names fixed paths, so a moved file is a missed target, never a wrong one.

**What a reviewer should test.**

- An mdBook repository: its `src/SUMMARY.md` gains the page's entry beside a sibling, relative to its own directory.
- An awesome-pages `.pages` file in the page's directory: the entry by file name.
- A Docusaurus repository with `sidebars.js`: named as code, not edited.
- A `sidebars.json` whose entry needs a comma on the line before: passes F4-D4.
- A writer that changes another line of `mkdocs.yml`'s `nav:`, or adds a `hooks:` line: the unit ends, and the file is restored.
- A profile naming `package.json` or `.github/workflows/docs.yml` in `documentation_paths`: refused by test 2.
- A file whose only match is a page named `index`: no sibling.
- An internal unit and a navigation file outside `internal/`: no target.
- A repository with none of the files: the consent and the report name each file looked for.

### F5. DOCS-WRITE-DOCPATHS

**The problem.** `docs-workflows` 1.42.0's `documentation_paths` names documentation the profile's other fields do not locate: navigation data, data files a generator renders, code samples a page includes (PS:140). Only the commit scan reads it, and PS says no writer places a file by it. `/docs-write` reads none of it. So a navigation data file that field names never takes a drafted page's entry. And in the docs-beside-code layout, `/docs-write` scans the documentation repository as code without the field's word on which paths are documentation (TF:273).

**F5-D1. A navigation file the profile names.** In DW Phase 2 step 3, where regenerate does not apply and no `nav:` config is a placement target, each **file** entry of `documentation_paths` is tried as a navigation file, and is a placement target where it passes F4-D3's five tests. A directory entry is never a target. F4-D1's table is tried only where F5-D1 found none.

**Why only where no `nav:` config is a target.** A `nav:` config is the site's navigation, and regenerate or R20 already handles it. A second navigation file beside it would be a second navigation. A `linked_from` page is a link inside content, not navigation, so it does not count. This departs from the entry's literal words, "where R20 finds none" (TF:274), which would let one `linked_from` page keep a navigation file from ever being a target.

**F5-D2. The schema's sentence is rewritten.** PS:140's "Only the commit scan reads it … Nothing else reads it: it does not say where pages are written, it is not a space, and no writer places a file by it" becomes: "Two consumers read it. The commit scan … [as it stands]. And `/docs-workflows:docs-write` tries each file it names as a navigation file that gains a drafted page's entry, where no `nav:` config does and the file passes that command's tests (its Phase 2 step 3). It does not say where pages are written, it is not a space, and no writer places a page by it." The same commit makes the edit, as TF:274 asks.

**F5-D3. A scan of `<top>` grounds no page on documentation.** In the docs-beside-code layout, `<top>` is also a code clone, and `code-scanner` may return a path under a content root, or under a `documentation_paths` entry, as evidence. A page is no evidence of itself, and neither are the documentation's own data and samples. So DW Phase 4 step 3, for a clone that is `<top>`, removes from the return each evidence path under a content root other than `.`, or under a `documentation_paths` entry other than `.`, before the brief is composed. A theme left with no path is read as unread, so its claims are marked. The report names each path removed. `code-scanner`'s brief does not change.

The entry made this part conditional on a measurement, "if measured to matter". The filter makes the measurement unnecessary: it changes nothing where no such path is returned, and it is right wherever one is.

**What changes.**

- **DW** Phase 2 step 3 (F5-D1), Phase 3's re-check, Phase 4 step 3 (F5-D3), the consent and the report.
- **PS**:140 (F5-D2), and each docs page that restates the field's readers: `docs/commands/docs-profile.md`, `docs/commands/document.md` and `docs/commands/release-notes.md` name it today (`command grep -ln documentation_paths plugins/docs-workflows/docs -r`), and the `/docs-write` page gains it.
- **KD** §1, where it describes the field's use: re-read, and corrected only where it says the commit scan is the field's only reader.

**What stays.** The commit scan's reading of the field (PS:140). `/docs-profile` never writing the field. The tagged-page search and page placement looking under content roots alone: a page carries `unit:` only under a content root, so the field adds nothing there.

**Risks.** A content root of `.` covers the whole repository, so F5-D3 skips it, as it skips the field's own `.`. Otherwise every code path would be removed.

**What a reviewer should test.**

- A profile naming `data/navigation.yml`, which holds a sibling's path: the file gains the entry.
- A profile naming a data file with no sibling: named in the consent, not a target.
- A profile naming a directory: ignored.
- A docs-beside-code repository whose scan returns a page under the content root: not recorded, and named in the report.

### F6. WHATSNEW-WRITE

**The problem.** `/docs-audit` mints one `release` surface per release version from `/release-notes`' drafts under `$SPECS_PATH` (AUD:160), and `ia-planner` gives it one `explanation` unit (`agents/ia-planner.md`:42, :48). `/docs-write` refuses that unit: `DOCS_WRITE_RELEASE_UNIT` names the manual paste (DW:100), and `--next` and `--batch` pass it over (DW:138). So each version's *What's new* page is still filled by hand (ST:73). P chose the refusal in its third question, since drafting would add a third reader of `release-notes.md` that two GIT-G1 sites do not name. The maintainer has approved both edits, and reversed that choice.

**F6-D1. Which drafts, read where.** A `release` unit's evidence entries are artifact entries (BR §5 step 2), one per `release-notes.md` the surface groups. The set of specs documents a backlog run may read widens by exactly one name, for one kind of unit: BR §3's `ARTIFACT_PATH` admits a path whose last segment is `release-notes.md` only for a unit whose surface is of kind `release`. Every other rule of P-D14 holds. The unit is refused where `$SPECS_PATH` is unset or empty, is no git repository, or the run carries `specs_git: blocked` or `misrooted`, by BR §5 step 3's existing refusals (BKR:19).

Each draft file is read at the commit `<default-ref>` names, by BR §8's read, never from the working tree. **A file `<default-ref>` lacks** is named in a `Specs:` line, as BR §8 names an ARD only the working tree holds, and the run drafts from the files `<default-ref>` holds. The consent names each absent file and what its absence costs: its drafts are left out of this page, and no command re-drafts a drafted page until DOC-D-G2 (F6-D8). Where no file is on `<default-ref>`, the unit is refused — there is nothing to draft: `DOCS_WRITE_RELEASE_SOURCE: none of <id>'s drafts is on the specs default branch — merge their handoff, then run again.` That refusal is about the content the run finds, which PH:435 leaves a consumer free to refuse; it gates on no handoff. Q4 asks the maintainer whether to refuse instead wherever any file is absent, which is a gate and a class change.

**F6-D2. The version, resolved against a known set.** A surface carries no version field. Today its `title` is "what a reader would call it" (`agents/docs-auditor.md`:72), and a version heading is free text the operator typed (RN:346). So:

- **A class.** `VERSION` is `^[A-Za-z0-9][A-Za-z0-9._+-]{0,63}$`, ASCII: `1.24.0`, `v2`, `2026.12`, `2.0.0-rc.1`. A heading outside it is never a version here; it is counted, and never printed.
- **The set.** `release-drafts` (F6-D4) prints, per file, the `#` version headings in the class, the file's title line and `# Unreleased` set aside; and, across the files `<default-ref>` holds, the headings every one of them holds, as a numbered list.
- **The choice, by index.** Where the list holds one entry, it is the version. Where it holds several — two released versions in one file is ordinary, and then two surfaces share an evidence path — a program, given the surface's `title` and the list, prints the index of the entry equal to the title, whole and as text, or nothing. The run passes the index, never the text, back to `release-drafts --version-index <k>`. Nothing equal: `DOCS_WRITE_RELEASE_VERSION: <id>'s drafts hold several release versions, and its surface's title names none of them — set the surface's title to the version it documents.` An empty list: the same code, saying the drafts on the specs default branch share no version heading in its class, and to re-run `/docs-workflows:docs-audit --refresh`.
- **`docs-auditor` titles a `release` surface with the heading's text exactly.** `agents/docs-auditor.md` step 5 (:72) and its handoff (`references/handoff/docs-auditor.md`) gain that rule, so new and refreshed backlogs resolve by the title. An older backlog's surface with another title takes the stop above, whose remedy is one hand edit.
- **`# Unreleased` is never a version.** Drafts filed there alone give an empty list. A version's page is drafted once its drafts are filed under it.

The version, in its class, is what reaches the page's `title` and `description`, `doc-location-finder`'s summary and the report.

**F6-D3. The page's shape is RNT's, and its body is the drafts' bytes.** The page's body holds, under the version, the three sections in RNT §1's order — `## Breaking changes`, `## Feature updates`, `## Fixes` — each only where some draft is filed under it. Each section holds every draft filed under that section and version, in evidence-file order and then file order, each draft's bytes as RNT §3 shaped them: a titled draft's `**Category:**` line, its `### <feature title>` and its prose; a fix's sentence. Left out: each scope comment, which records provenance and "is not part of the draft" (RN:757), in its multi-line form and in the legacy one-line form (RNT:113-118); each draft below a `<!-- superseded by` line, up to the next scope comment or the next `##` or `#` heading (RN:761); and the file's title line. A legacy draft with no scope line (RNT:115-118) is kept as the section's text holds it. Where one key's scope comment appears twice under the version, both drafts stay, and the report names the key, so the person can settle it at the source.

**F6-D4. `release-drafts`, a verb of BL.** BL is the family's tested reader of every file a backlog run reads line by line, with a self-test CI runs on every push (BKR:15). A new script would need its own self-test and CI step; an inline program in DW would have neither.

- **Its call.** `release-drafts --specs <abs path> --commit <oid> --path <rel> [--path <rel> …] [--version-index <k> --out <abs path>]`, each argument in its BR §3 class.
- **Its read.** Each file at the commit, by object id, as `moved` reads a backlog (BL:68-71): a regular file's blob, at most 1 MiB, strict UTF-8. A file the commit lacks is listed as absent, never refused.
- **Its outline.** RNT §1's three levels. Lines inside a fenced code block — opened by three or more backticks or tildes, closed by the same character at least as many — are never headings. A line that is neither a heading nor inside a section is part of the version's text only where it is blank.
- **Without `--version-index`** it prints `{"absent": [<path>…], "files": {<path>: {"versions": [<heading>…], "outside_class": <n>}}, "common": [<heading>…]}`.
- **With `--version-index <k>`** it writes the body, F6-D3's bytes, to `--out`, created exclusively, never over a file; and prints `{"version_index": <k>, "sections": {"Breaking changes": <n>, "Feature updates": <n>, "Fixes": <n>}, "keys_twice": [<key>…], "sha256": "<the body's hash>"}`. The body never passes through the orchestrator's hands, so no character is transcribed, and BL's ASCII-escaped JSON output (BL:4124) carries none of it.
- **Exit 3** on a file out of the outline: a `##` heading under a version that is none of the three; text, other than blank lines and the title, before the first version heading; a heading level below `###` directly under a section. It prints `{"refused": "outline", "path": <path>, "line": <n>, "reason": "<word>"}`. The run's line: `DOCS_WRITE_RELEASE_SHAPE: <id>'s drafts at <path> are outside release-notes' outline at line <n> (<reason>) — correct that file in the specs repository, and run again.` A unit-level end in a batch.
- **Its self-test** reads RNT §1's outline paragraph and its scope-comment example from the reference, as BL's self-test reads EC and BF (BKR:15), and holds `release-drafts` to them.

**F6-D5. The release path, phase by phase.** Where a phase is not named, it runs as for any unit.

1. **Phase 1.** Unit test 4 admits a `release` surface; `DOCS_WRITE_RELEASE_UNIT` is removed. `--next` and `--batch` take `release` units as candidates. Unit test 9, *Sources*, runs F6-D1 and F6-D2: `release-drafts` without `--version-index`, then the index program. A `release` unit holds no code entry, so no clone is resolved.
2. **Phase 2.** Placement as for any unit. `doc-location-finder`'s summary names a *What's new* page for the version. The consent names, beyond what it names for any unit, each draft file read at `<default-ref>`, each file absent with its cost, the sections and their counts, and any key twice.
3. **Phase 4.** No scan.
4. **Phase 5, the body.** `release-drafts --version-index <k> --out '<scratch>/release-body.md'`, in the run's scratch directory (BR §9). Its exit 0 and its `sha256` are held.
5. **Phase 5, the page.** A program, never the Write tool, creates the page exclusively at its path, from: a frontmatter holding `title: "<version>"`, `description: "What changed in <version>."`, `type`, `audience` and `visibility` from the unit, `evidence:` with one `{kind: artifact, path, ref}` per file read, `ref` the commit read (EC:44's example names exactly this), and `review_by` as UB §2 sets it, each written as UB §3.3 step 2 writes a YAML value; then `<!-- docs-visibility: internal -->` on an internal page; then the page-level marker, read from EC §3 as BR §10's programs read it; then the body file's bytes. It refuses a body whose hash is not the held one.
6. **Phase 5, the release brief.** `doc-writer` is dispatched as DW Phase 5 step 3 dispatches it, under a **release brief**: UB §2's brief with `release_page: true`, the page as `{kind: extend-existing, path: <page>}`, and each placement target. Under it, `doc-writer` takes UB §3.3 step 2 alone: it adds to the page's frontmatter only the fields FG gives a new page where the repository's pages carry them — the `published` date — changes no key the program wrote and no line below the frontmatter, and adds the page's entry to each placement target. UB gains §3.5, *`doc-writer` under a release brief*, and §1 names it. This dispatch is what places a release page's navigation entry outside regenerate, as for any page. Chosen over regenerate-only placement, which would leave a release page outside a scaffold with no entry.
7. **The release tests**, after the dispatch, after Phase 6, after Phase 7, and at Phase 9 before the commit, each a unit-level end on failure:
   - **the transcription test**: the page's text after the frontmatter, the visibility marker and the page-level marker is the body file's bytes, exactly;
   - **the frontmatter test**: F4-D4's added-lines program, run over the frontmatter block against the program's own, so only added lines pass;
   - each placement target: F4-D4, or the frontmatter test for a `linked_from` page.
8. **Phase 6.** `docs-style-checker` runs and its rows are written. No `doc-fixer` is dispatched, since a fix would change a draft's words. Where violations remain, one question names each and says the fix belongs in the drafts, in the specs repository, then a new run: `choices: ["Keep the drafts' words and go on", "Cancel"]`. No option is recommended.
9. **Phase 7.** Navigation and build as for any page. A content failure is a unit-level end with no fixer pass, the report naming the failure and saying to fix it in the drafts. GL §9's sentence giving a content failure one `doc-fixer` pass gains this exception.
10. **Phase 8.** No review dispatch (F6-D6). The report's review section says why. The gate ledger, which GL §9's last paragraph hands to `doc-reviewer`, is printed in the report.
11. **Phase 9.** As for any page: `unit:`, the move `missing → drafted`, one commit, its message `docs: draft <unit-id> (explanation, user)` — no version and no draft text in it (FH:180).

**F6-D6. No Opus review of a release page.** P-D5 gives every drafted page an Opus review (P:74), as the family's D17 and D20 give every artefact-writing command a high-tier review (AUD:97). This design departs from both for a `release` page, and Q6 asks the maintainer. The reason is what would be reviewed. The body is not this run's prose: the transcription test proves it is the drafts' bytes, and a review finding on it could only be fixed by changing a draft's words, which this path forbids. What the run does write — the program's frontmatter, `doc-writer`'s added fields and each navigation entry — is held by programs (F6-D5 step 7) and by the build. The drafts' own review is not the reason: RN's style gate is the user's to skip (RN:749), and RN's second option writes a draft that may reach the default branch with no pull request (RN:794).

**F6-D7. The page keeps the page-level marker; `/docs-verify` keeps refusing it.** EC §3's marker binds every page a backlog run drafts (EC:63), and a *What's new* page's claims are claims about the product that nobody has observed. `/docs-verify` keeps refusing a `release` unit in this batch. The cost: a public *What's new* page shows the marker until a person verifies it by hand at the documentation route's step 6, removes the marker, and moves the unit — as an `explanation` page did before F8. Taking release units into `/docs-verify` is left to a later track; nothing here forecloses it.

**F6-D8. Two limits, named.**

- **A page left stale.** A draft filed under a version after its page was drafted is not on the page, and no command re-drafts a drafted page. TF gains RELEASE-PAGE-STALE, owned by DOC-D-G2's `/docs-drift`, whose `stale` edges are where a re-draft belongs. Until then: add the draft to the page by hand.
- **Per version, or per major.** `/docs-audit` groups one surface per version (AUD:160), while CM:33 and `ia-planner`:48 speak of a page per major version, and ST's scaffold writes one page per major (ST:317-334). Q5 asks where a version's page goes. The body is written for the recommended answer: each version's page is a new page placed under `whats-new/v<MAJOR>/` by `doc-location-finder`, and the per-major page becomes the hub that lists them. ST:73's whole paragraph and ST §3.10's per-major text are rewritten to say so: the pages are no longer pasted, `/docs-write` drafts them, and the per-major page links them.

**The two GIT-G1 edits** and their truth edits are worded in *The GIT-G1 edits* below.

**What changes, beyond the GIT-G1 edits.**

- **DW**: Phase 1 test 4 and `DOCS_WRITE_RELEASE_UNIT`; the candidates (:138); *Sources* (:146-149) with F6-D1's and F6-D2's lines; Phases 2 and 4 to 9 for a `release` unit (F6-D5); the invariants (:519, :522).
- **BR** §3 (`ARTIFACT_PATH`, `VERSION`), §5 step 3, §8 (the read, of an `ard.md` or a `release-notes.md`).
- **BL**: `release-drafts`, its docstring and self-test.
- **UB** §1 and a new §3.5 (the release brief).
- **GL** §9: `build_check`'s fixer sentence and its last paragraph.
- **`agents/docs-auditor.md`** (:72) and `references/handoff/docs-auditor.md`: the `release` surface's title.
- **DV**:156, `DOCS_VERIFY_RELEASE_UNIT`: "its text is that version's /docs-workflows:release-notes drafts, pasted by hand" becomes "its page is that version's /docs-workflows:release-notes drafts, which /docs-workflows:docs-write assembles — verify it by hand, as the documentation route's step 6 says, and move its unit to verified by hand".
- **DC**:126, `DOCS_CAPTURE_RELEASE_UNIT`: "its text is that version's … drafts, pasted by hand" becomes "its page is drafted from that version's /docs-workflows:release-notes drafts by /docs-workflows:docs-write".
- **ST**:73, the whole paragraph, and §3.10 (:296-334): F6-D8.
- **RNT** §1: it names `/docs-write` among the readers of the file's outline and of its two comment openings, so a change to either is a change to `release-drafts` too, as RNT §1 already names `/ready` for the scope comment (`.claude/rules/release-notes.md`:35).
- **BKR**:19: "A backlog run reads one kind of specs document — an `ard.md` …" becomes "two kinds: an `ard.md`, and, for a `release` unit alone, a `release-notes.md` …". Its last sentence, "An edit that widens the set … breaks this", stays, now naming the set of two.
- **RAT**:759, *A backlog run reads one kind of specs document*: rewritten to the set of two, keeping its reasons.
- The docs pages: `/docs-write`, `/docs-verify`, `/docs-capture`, and the documentation route, `docs/docs-workflow.md`, its *What's new* step and step 4.

**What stays.** `/docs-audit`'s enumeration and grouping. `ia-planner`'s one `explanation` unit per surface. RN's write and its supersede rule. P-D14's refusals. `/docs-verify` and `/docs-capture` refusing a `release` unit.

**Risks.**

- **A surface for `Unreleased`.** Whether `/docs-audit` mints one is not grounded (*assumption*: it may, since the heading is a `#` heading). F6-D2 refuses it with a remedy.
- **A draft whose link breaks the build** ends the unit; the remedy is at the source.
- **One Opus dispatch per release page**, for the release brief.

**What a reviewer should test.**

- A unit whose version two PRD folders' drafts hold, one carrying a superseded draft and one a legacy draft with no scope line: the page holds both folders' drafts in RNT's section order, no scope comment, no superseded draft, the legacy draft kept; the transcription test passes.
- A draft holding a non-ASCII character and a fenced block with a `#` line: the body holds both, byte for byte.
- One of two draft files only the working tree holds: drafted from the other, the consent naming the absent file. Both absent: refused.
- `$SPECS_PATH` unset: refused.
- Drafts under `# Unreleased` alone: refused.
- Two common versions, the surface title naming one: that one. Naming neither: refused. A heading `Release 1.2` (outside the class): counted, not offered.
- A non-scaffolded repository with `SUMMARY.md`: the release page's entry placed there by the release brief.
- `doc-writer` changing a line of the body, or a key the program wrote: the unit ends.
- A style violation: no fixer, and the question.
- A draft with a broken relative link: the build fails, the unit ends with no fixer.
- `--batch 3` holding a `release` unit, and `--next` choosing one.
- RN's decline line, printed with the new reader.
- `/docs-verify` and `/docs-capture` stopping on a `release` unit with the reworded lines.

### F7. STEP-RETARGET

**The problem.** A walker who finds a step's control or route under another name answers `differs` (EC:175). `doc-writer` rewrites the page's instruction to the new name (UB §3.4). The step keeps its old target, since no walk verb rewrites a step and the composer, in `extend`, never rewrites, renumbers or removes one, as S2's Goal 3 holds (S2:111). So a later walk answers that step `differs` again, and the composer appends a step for the new name. A step `blocked` because the product no longer offers what it names is the sharper case: no run clears it (DV:824).

The entry asked first how often a walked page's controls are renamed between walks. No walk has been recorded since `/docs-verify` shipped, so it cannot be measured on walks. The change does not depend on it: nothing is automated, and the walker types the new name. **The cost** is one more question on every `differs` answer, and every `blocked` answer, on a step whose target names a control or a route — asked whether or not anything was renamed or removed. The plan may measure a proxy — how often user-facing label strings change between releases in the i18n files of a few public products — to set the to-test entry's expectation. The result gates nothing.

**F7-D1. A renamed control or route, on the walker's answer.** At a `differs` answer on a step whose `target` names a control (a mapping holding `label`) or a route (`navigate`'s string), after the observed text, the walk asks once:

```
choices: ["No — it showed something else", "Yes — it is named otherwise now (you'll be prompted for its name)"]
```

No option is recommended. *Yes* asks in plain text for the name it has now: one line of 1 to 500 characters, held to the answer test's rules for a line of text (DV:554-581). The answer file and the recorded result gain one key: `result: { outcome: differs, observed: "…", renamed: "<the name now>" }`. EC §4 admits `renamed` on `differs` alone.

**F7-D2. The retarget.** `walk-retarget --repo '<top>' --id '<wid>' --n '<n>' --to '<file>'`, a new verb, sets the step's target to the name: the `label` value of a mapping target, or the string of a `navigate` target. In another step, an `expect` value equal, whole, to the old name becomes the new name only where that step's recorded result in this walk is `differs`: that step saw the renamed control too. One answered `confirmed` keeps its value, since its walker saw the old name there, and the report names the two steps as a conflict for the person to settle. Nothing else changes. It refuses (exit 3) a step whose target is neither form, a name outside its class, or a walkthrough out of shape. It prints each line it changed. The report lists each retarget, the old and the new name, as data.

A walk that ends without its move retargets nothing: its record commit keeps the `renamed` result, and the next run that takes the answers retargets in its verify commit. Under `--prepare`, a person recording by hand writes `renamed: "<the name now>"` in the same result line; EC §5's *Recording results by hand* says so.

**F7-D3. A step whose control is gone, on the walker's answer.** At a `blocked` answer on such a step, after the reason, the walk asks once:

```
choices: ["No — keep the step blocked", "Yes — the product no longer offers it: drop its instruction from the page and this step"]
```

No option is recommended. *Yes* records `result: { outcome: blocked, note: "…", gone: true }`. EC §4 admits `gone` on `blocked` alone. Q7 asks the maintainer whether this half ships; the plan builds it as a separate task that the answer keeps or drops.

The move test counts a `gone` step as answered, not as blocked, where both hold:

- **no capture's `after_step` is that step's number** — the one rule; a capture there would place an image of a screen the product no longer has, so the step stays blocked and the report names the way out by hand;
- **every other step's `expect` that names the gone target** is a reach expectation — `{kind: "visible", label: "<the gone label>"}` and nothing more, the form WC's Method steps 3 and 4 give the step before an instruction (WC:62, :68). Any other `expect` naming it states a claim about the gone control, so the step stays blocked, and the report names both steps.

In the apply, `doc-writer` removes each claim whose only covering step, in the coverage map, is the gone step: the instruction, and what the page says followed it. UB §3.4 gains that rule, and §4.6 has the reviewer check it.

**F7-D4. The removal.** `walk-remove --repo '<top>' --id '<wid>' --n '<n>'`, a new verb, removes the step. In the same write, each other step's reach `expect` naming the gone label is set to the gone step's own `expect`: the element the walker reached next. No step is renumbered: step numbers need only increase (EC:114). The next walk re-asks every step, since the page changed and the stamp no longer names it (EC:192), so an `expect` set this way is observed then.

**F7-D5. When the verbs run, and their failure path.** `walk-retarget` and `walk-remove` run at DV Phase 10, after the backlog's edit and immediately before §6.3's `add`, inside the final hold of the walkthrough (DV:1065). Before the first of them, the run copies the walkthrough (BR §9's copies). On any unit-level end after them — the ignore test, a refused commit — the run restores the walkthrough from that copy before its record commit, by a new verb, `walk-restore --repo '<top>' --id '<wid>' --from '<copy>' --blob '<the blob the last verb printed>'`, which writes the copy's bytes only where the file still holds that blob. BL stays the walkthrough's one writer (BKR:15). So a record commit never holds a retargeted or shortened walkthrough beside the page as it was, and the next run's `extend` appends no duplicate.

**F7-D6. Goal 3, revised.** S2's Goal 3 reads: "A hand-written walkthrough that misses claims is extended, never rewritten." It becomes: "A walkthrough that misses claims is extended. A step changes only on the walker's own answer in that walk: retargeted to the name a `differs` answer gave, or removed where a `blocked` answer says the product no longer offers it. No step is ever renumbered or reordered, and no agent changes one." `walkthrough-composer` is unchanged here: it still never rewrites, renumbers or removes a step (WC's *Hard rules*). The change is the command's, through the script's verbs, on a person's answer.

**What changes.**

- **EC** §4: the result's keys gain `renamed` and `gone`; *Who writes a walkthrough* (:164) gains the retarget and the removal. **EC** §5: the table's `differs` and `blocked` rows; *Recording results by hand*.
- **BL**: the answer form `walk-record` takes; `walk-retarget`, `walk-remove`, `walk-restore`; `walk-check`'s output (`renamed` and `gone` lists); the self-test, pinned to EC's new text. A record's form (EC:137) takes neither key: `/docs-capture`'s answers never carry them, and `walk-check --record` refuses one that does, `class`.
- **DV**: Phase 3's consent (:220), "never a step rewritten, renumbered or removed"; *The walk*'s opening (:418) and the composed-steps question's text (:520); step 6's follow-up questions and its answer test (:550-584); step 8's move test (:824); Phase 6's apply brief; Phase 10 (F7-D5); *The prepare*'s checklist; the report's *Walk* section; FH §6.6's DV draft (FH:222).
- **UB** §2.1 (`answers.steps` may carry `renamed` and `gone`), §3.4, §4.6.
- **BKR**:21: the verify commit holds the retargeted or shortened walkthrough.
- The `/docs-verify` docs page, its walk account and *Limits*.

**What stays.** EC §5's three outcomes. A `differs` without a rename. The composer. `/docs-capture`, whose record form already writes a renamed step under the answer's name through the composer (TF:297).

**Risks.**

- **A walker answering *Yes* to a control merely hidden by the environment** removes a true instruction. The question's text says what *Yes* does; the reviewer sees the removal; the pull request's diff shows it.
- **A reach `expect` set to the gone step's `expect`** may be wrong; the next walk observes it.

**What a reviewer should test.**

- A step whose button was renamed: `differs` and *Yes*; the page's instruction and the step's target both carry the new name in the verify commit, and a later walk answers it `confirmed`.
- The step before it, answered `differs` too: its `expect` retargeted. Answered `confirmed`: kept, and the conflict reported.
- The rename ended by *Stop* and taken by the next run: the retarget lands in that run's verify commit.
- A `navigate` step whose route moved: retargeted.
- A gone confirmation dialog: the page loses that instruction and the walkthrough that step; the step before it reaches what followed; no number changes.
- A gone step with a capture after it: the move test fails for it.
- A refused verify commit after `walk-retarget`: the walkthrough restored, and the record commit holds the original.
- A record carrying `renamed`: refused by `walk-check --record`.

### F8. UNWALKABLE-CLAIMS

**The problem.** `walkthrough-composer` marks `uncoverable` each claim no step of the five verbs can observe (WC:72-77). There are five classes:

1. a statement of rationale or design;
2. an effect away from the product's screens, such as a message sent or data stored;
3. a claim about time, speed or load;
4. a claim only a role other than the walkthrough's can observe;
5. in `extend`, a claim needing a precondition the walkthrough does not hold.

One such claim sends the unit to the unresolved exit before anything is written to the walkthrough: the unit stays `drafted` with `blocked_by: [claims-unresolved]`, and the backlog alone is committed (DV:518, *Then show*). Every `explanation` page holds rationale, so this is where one usually ends. So does a how-to with one sentence of why, and a page two roles observe (TF:293). The way out is to edit the claim away, or to verify the whole page by hand and move its unit by hand, with no record of how (TF:295). `/docs-capture` meets the same limit in a person's account: it reports each line no step expresses and writes no step for it (DC:1700, :1924).

**F8-D1. The method: an attested answer, per claim, for classes 1 to 3.** The approval covers "a claim no walk step can observe". Classes 1 to 3 are that: no walk of the five verbs, as any role, observes a reason, an effect off the screens, or a speed. Classes 4 and 5 are not: another role's walk observes a class 4 claim, and a class 5 claim needs only a precondition. So:

- **Classes 1 to 3** are asked after the walk, one question per claim (below), and attested.
- **Class 5** keeps its existing remedy: the unit takes the unresolved exit as today, and the report says to add the precondition to the walkthrough's `preconditions:`, commit, clear the token and run again (TF:295).
- **Class 4** takes the unresolved exit as today, its way out the route by hand. Q8 asks the maintainer whether to attest it too.

To tell the classes apart without reading the composer's prose, WC's coverage entry for an uncoverable claim gains a `class`, one of `rationale`, `off-screen`, `timing`, `other-role` and `precondition`, beside its reason. DV's return test holds it to that set; WC's *Output* and Method step 5 name each class's word.

**The question**, after the last step question and before the images (DV step 7). It gives the claim's line and quote, its class and the composer's reason, each as BR §2 writes a free-text value read from data. It says that the answer and its basis are written into the walkthrough, which is committed, and published wherever the repository is. It asks whether the claim is true of the product as the walker knows it:

```
choices: ["True (you'll be prompted for how you know)", "Not true (you'll be prompted for what is)", "Can't tell (you'll be prompted for why)", "Stop — keep these answers for a later run"]
```

- **True** records `attested`, with the walker's **basis**: one line of 1 to 2,000 characters saying how they know — what they checked, where, as which role. A basis is required; an answer without one is asked again.
- **Not true** records `differs`, with what is true. `doc-writer` rewrites the claim to it, as it rewrites a step's `differs` (UB §3.4).
- **Can't tell** records `blocked`, with the reason, and ends the walk by F8-D6.
- **Stop** keeps the answers for a later run, as a step's *Stop* does.

**What `verified` asserts, after this change.** A user unit at `verified` asserts that every claim on its page is resolved, and recorded in its walkthrough under a stamp naming the page as it was walked: each claim a step can express, by a step answered `confirmed`, or applied from a `differs`; and each claim of the three attestable classes, attested true by the person walking, with how they know, or applied from their `differs`. An attested claim is a person's statement, not an observation. The walkthrough records which claims are which; the report and the pull-request draft list each attested claim with its basis.

**Why this method.** Four reasons:

1. **It covers the three classes no walk can observe**, each by the same means. Each other method covers one.
2. **It keeps EC §1's split.** No user claim is resolved by reading code. The attestation is a person's, about the product, recorded with its basis.
3. **It narrows the by-hand route instead of replacing it.** Today such a page is verified whole by hand, with nothing recorded. Under this method every claim a step can express is still walked; only the rest are attested — each recorded, with its basis, under the stamp.
4. **It reuses the walk.** The stamp, the record commit, *Take these answers* and `--prepare` carry attested answers as they carry step answers.

**Rejected.**

- **A read of the decision record, for class 1.** `claim-reader` would read the ARD at `<default-ref>`. It covers class 1 only, and only where an ARD states the page's very reason (*assumption*: rare; F8-D3 records it).
- **A second walkthrough as another role, for class 4.** A walkthrough holds one role (EC:75), so this changes EC §4's shape for one class.
- **A whole-page attestation.** That is today's route by hand under another name. A batched question with one basis for many claims comes close to it, so it is not built by threshold; Q8 asks.

**F8-D2. Where attested answers are kept, and how they persist.** In the walkthrough, under a new top-level key, `attestations:`, a block sequence. Each entry opens `- n: <number>`, numbered from 1 in the order written, and holds `claim` (the quote as first written), `class`, `why` (the composer's reason) and, once answered, `result:` — `{ outcome: attested, basis: "…" }`, `{ outcome: differs, observed: "…" }` or `{ outcome: blocked, note: "…" }`.

Entries persist as steps do:

- **The composer maps claims to them.** In `extend`, WC reads the block as it reads the steps, and its coverage entry for a claim an existing entry states takes a third form, `attestation: <n>`. An entry states a claim where its `claim` stands on the page as the claim's words. DV's return test holds each `attestation: <n>` to an entry the walkthrough holds, and its claim test holds the coverage entry's quote to its line.
- **New entries are appended.** For each attestable uncoverable claim no entry states, the run appends an entry by a new verb, `walk-attest --repo '<top>' --id '<wid>' --from '<file>'`, at DV step 5, after the steps are written, numbered after the last entry. `walk-attest` never rewrites or renumbers an entry.
- **Results follow the stamp.** `walk-record --attestation <n> --answer '<file>'` writes a result. `walk-stamp` clears every attestation result as it clears every step's. Under a stamp that still names the page as it stands, recorded results count, and *Take these answers* takes them exactly as it takes a step's (EC:192), so a `--prepare` walker's hand-recorded answers persist.
- **Stale entries.** An entry no coverage entry names states no claim on the page any more. It is never asked, and the verify commit removes it, by `walk-attest --prune --keep '<file>'` (the entries the coverage map named), run with F7-D5's verbs, inside the final hold, restored with them on a unit-level end. A walk that ends without its move removes none.
- **Never in a commit message.** No claim, `why` or basis enters a commit message, whose body takes no value read from the walkthrough (FH:180, DV:1065). They stay in the walkthrough, the report and FH §6.6's pull-request draft.
- **A driver ignores the block.** A driver executes steps; attestations stay a person's. EC §5's *v2* paragraph (EC:196) says so: the steps' format does not change; the block is one a driver does not run.

**F8-D3. The measurement, first, and what each result decides.** The entry asks how many of a real backlog's user units take this exit (TF:294). It is batch 4's first task, made before any F8 code.

- **The population.** The user units of a real backlog whose page `/docs-write` drafted — the maintainer's live project of `docs/superpowers/to-test-on-real-project.md`'s DOC-D-G4 entry, where one stands at plan time. Otherwise a proxy: 40 user pages of at least three public products, ten of each user type (`tutorial`, `how-to`, `reference`, `explanation`). The proxy's limit is stated with its results: its pages are not `/docs-write` output, so their prose, and the composer's reading of it, may differ from a drafted page's.
- **The instrument.** `walkthrough-composer` in `compose`, dispatched directly with the handoff DV Phase 5 writes for a page. Its return is held by DV's return test and claim test. Nothing is walked or written. A subsample of ten pages is dispatched twice, to measure the composer's stability.
- **A minimum.** The results decide nothing until the sample holds at least 50 uncoverable entries. Short of that, pages are added, by the same rule, until it does.
- **The tallies**, per page: claims; covered; uncoverable, by the composer's class. Per type: the share of pages with at least one uncoverable claim. Overall: the median and the 90th percentile of attestable claims on a page that has any.
- **Misclassification.** Two readers — the measurer and the batch's reviewer — each judge every uncoverable entry: could a five-verb step state it? An entry either reader judges walkable counts as misclassified. Disagreements are recorded with both reasons.
- **Stability.** On how many of the ten pages the two dispatches disagree on the uncoverable set.
- **The cost.** About 50 Opus dispatches.
- **The record.** The plan's progress file and the batch's commit message.

What each result decides:

| Result | Decides |
|---|---|
| misclassification above 1 in 10 | WC's Method step 5 is tightened first, with examples drawn from half the sample's pages, and misclassification re-measured on the other half alone. Attestation ships only once it is at most 1 in 10 there, since otherwise walkable claims would be attested instead of walked. |
| a class whose claims the readers judge walkable in most entries | that class leaves the attestable set, and takes the unresolved exit, as classes 4 and 5 do |
| the 90th percentile of attestable claims per affected page | recorded, with the median, as the evidence for Q8's one-basis question; nothing is built by it |
| class 1 claims on pages whose unit names an ARD, stated by that ARD | recorded as the case for the rejected decision-record read |
| stability | recorded. Nothing changes: an entry the composer fails to map is never asked, and its claim gets a new entry, so instability re-asks and never mismatches |
| the exit's rate per type | recorded on the `/docs-verify` docs page and in the to-test entry's expectation |

**F8-D4. The unresolved exit narrows.** An uncoverable claim of an attestable class no longer sends a user unit to the exit before the walk. One of class 4 or 5 still does, and so does a marked claim the composer's map leaves out — `unmapped`, its line named (DV:430) — which is the composer's miss, not a class of claim. So `[claims-unresolved]`, on a user page, records those cases, and F8-D6's (BF:148). The engineering cases stand.

**F8-D5. A walkthrough of no step.** A page whose every claim is of an attestable class — the headline case, a pure-rationale `explanation` page — composes to no step. Today a walkthrough must hold one: `walk-new` writes 1 to 200 steps (BL:222), DV refuses a walkthrough whose `steps` name none (DV:174), and WC calls a stepless walkthrough reaching `extend` a fault (WC:49). Each changes for a walkthrough that holds an attestation:

- **WC**, in `compose`: a page whose every claim is uncoverable of an attestable class returns `status: DONE`, `steps: []`, and its coverage; it still proposes `role` and `preconditions`. Its entry validation's `extend` fault becomes "holds no step and no attestation entry".
- **DV step 3**: the return test accepts `steps: []` where every coverage entry is uncoverable of an attestable class, and `unmapped` names nothing. The composed-steps question then shows the claims to be attested, in place of steps; its text says a walkthrough of no step will be written to hold them.
- **DV step 4**: the environment is asked as for any composed walkthrough: where the walker looks.
- **BL `walk-new`**: takes 0 to 200 steps, 0 only where its `--from` also holds at least one attestation entry. It writes `steps: []` and then the `attestations:` block. `walk-check` already reads `steps: []` as in shape (EC:114); it prints `steps: []` and the attestations.
- **BL `walk-append`** on a walkthrough of no step: it replaces the line `steps: []` with `steps:` and writes the steps after it, numbered from 1, each dash at two spaces and each key at four, `walk-new`'s form — since today it writes "at the last step's key indent" (BL:251), which a walkthrough of no step lacks.
- **DV Phase 1 test 6** (:174): "its `steps` must name at least one step" admits, in its place, a walkthrough whose `attestations:` holds at least one entry.
- **DV step 6** asks no step question; the attestation questions follow at once. **Step 8's move test** holds every step answered (none) and every attestation answered by F8-D6's rule.
- **`--prepare`**: the checklist prints only the attestations, for a person to record by hand.
- **DW** reads such a walkthrough as data, where a `missing` unit names one (BR §7); unit test 7 for a `captured` unit still requires a step (DW:107), and `/docs-capture` never writes a walkthrough of no step (DC:1700).
- **A driver** runs no step, and the attestations stay a person's.

**F8-D6. The move test, and *Can't tell*.** The move test passes where, beyond every step's rule today, every attestation entry the coverage map names is answered `attested` with a basis or `differs` with its text. *Stop*, or an entry left unanswered, ends the walk as today: the record commit, no token, resumable. **An entry answered *Can't tell*** has the same text on every later run, so a resumable end would bring `--next` back to it first on every run (DV:186). So it ends the walk with `[claims-unresolved]`: the record commit holds the walkthrough, as any walk's record does, and the backlog, by `edit --from drafted --status drafted --block claims-unresolved`. Its report names the claim, its reason, and the ways out: edit the page so the claim goes, which voids the answers; or verify the page by hand at the route's step 6; or, where what the walker lacked is now at hand, clear the token and run again, which takes the recorded answers and asks only that claim. This is the defined exit S2's Goal 4 requires (S2:112).

**What changes.**

- **EC** §1's table (:23), its user cell: "**Observation** — a walkthrough step confirms it; a claim no walk can observe — a reason, an effect off the screens, a speed — **attestation**: the person walking states it true, and how they know". §1's prose keeps the split. **EC** §3 (:63): the marker leaves once every claim is "observed or attested in a walk, on a user page". **EC** §4: the `attestations:` block in the shape paragraph, its out-of-shape reasons, its example; a walkthrough of no step that holds an attestation; *Who writes a walkthrough*; *The record* (:137), whose "less two keys" becomes "less three", `attestations` among them. **EC** §5: a second table, for attested answers; *Which recorded results count* and *Recording results by hand* cover them; the *v2* paragraph (:196). **EC** §6: "NEVER record an attestation without its basis"; "NEVER ask to attest a claim a step can express, or one another role's walk or a precondition would let a step express".
- **BF** §3's `drafted → verified` row (:113): "a user page's claims observed or attested in a walk". BF:119 and :132, which describe what `/docs-verify` writes and what its verification removes, are re-read against it. **BF** §4 (:148): the user-page cases narrowed to F8-D4's and F8-D6's.
- **BL**: `walk-attest` (append and `--prune --keep`); `walk-record --attestation`; `walk-new` and `walk-append` for no step; `walk-check`'s output (the attestations' counts and outcomes); `walk-stamp` clearing them; the self-test, pinned to EC's new text.
- **WC**: the `class` word; Method step 5; `attestation: <n>` in `extend`; F8-D5's `compose` and entry validation; *Output*.
- **DV**: Phase 1 test 6 (:174); test 2's `claims-unresolved` line (:155), which names the new end; Phase 3's consent (:220), where "for an `explanation` unit … this is the likely end" becomes a sentence saying that each claim no walk can observe is asked after the walk, for the walker to attest with how they know it, and that classes 4 and 5 still end the unit; step 3's return test and *Then show* (:518: an attestable claim no longer takes the exit); the composed-steps question's text (:520); step 5 (`walk-attest`); the attestation questions between steps 6 and 7; step 8's move test (F8-D6); Phase 6's apply brief (`answers.attestations`); Phase 10 (`--prune`, with F7-D5); *The prepare*; the report's *Walk* section.
- **UB** §2.1: `answers.attestations`, each `{n, claim, outcome, basis | observed}`. §3.4: `doc-writer` keeps an attested claim's words, and rewrites a `differs` one's to its observed text. §4.6: the reviewer checks both.
- **FH** §6.6 (:222): `/docs-verify`'s draft lists each attested claim and its basis. §6.3's message rule (:180) stands, unchanged.
- **DC**: its report's line for an account line no step expresses (DC:1700, :1924) gains a clause: once the page is drafted, `/docs-verify` asks to attest such a claim where it is a reason, an off-screen effect or a speed. Its behaviour does not change.
- **BKR**:21: "once every claim on the page is resolved" gains "observed or attested"; "A walk ending without the move takes no token" gains "save an attestation answered *Can't tell*".
- The docs pages: `/docs-verify` (*Limits*, the walk's account), `/docs-capture` (*Limits*), the documentation route's step 6 (an `explanation` page is now walked and attested, not verified whole by hand).

**What stays.** The composer's five classes and their reasons. The engineering backend. `[claims-unresolved]`'s engineering cases. The stamp's rule. A person may still verify a page by hand (EC:63).

**Risks.**

- **`verified` asserts less for an attested claim than for an observed one.** The walkthrough records which claims were attested, and how each was known, so a reader can weigh them. Today such a page is verified by hand with no record.
- **A careless or forged basis.** Any committer can write a result behind a stamp (EC:108). The question that takes recorded answers shows each basis and names the file's source, as it does for step results.
- **A basis made public.** It is committed in the walkthrough. The question says so before the walker types it.
- **A walkable claim attested instead of walked**, where the composer misclassifies. F8-D3's first row gates the release on it.
- **A long run of questions on a rationale-heavy page.** F8-D3 records its size; Q8 asks whether one basis may cover many claims.

**What a reviewer should test.**

- A pure-rationale `explanation` page: a walkthrough of no step, its claims attested with bases, the unit `verified`, the marker removed; the report and the draft list each attested claim; the commit message holds none.
- A how-to with one sentence of why: its steps walked, the sentence attested.
- A claim another role observes (class 4): the unresolved exit, as today. A claim needing a precondition (class 5): the exit, its remedy named.
- *Not true*: the claim rewritten.
- *Can't tell*: the record commit with the token; `--next` passes the unit over; the token cleared, the next run asks only that claim.
- *Stop* during the attestations, then *Take these answers*: only unanswered entries asked.
- `--prepare`, a hand-recorded `attested` result taken; one with no basis asked again.
- A page changed since the stamp: every attestation result cleared and asked again; an entry whose claim left the page never asked, and removed by the verify commit.
- `walk-append` onto a walkthrough of no step: `steps:` written in `walk-new`'s form.
- A marked claim the composer's map leaves out: still the unresolved exit, with the token.

## Residuals

What this batch narrows and cannot close, each made observable where a run meets it. Q9 asks where each goes.

| Entry | Residual | Its observable sign |
|---|---|---|
| BASE-MOVED-STALE | a branch merged into the local `<base>` alone, its pull request closed: named as an unpushed move | the `_BASE_MOVED` stop and the pass-over reason give both remedies (F2-D3) |
| BASE-MOVED-STALE | both the base and this branch moved a unit — base `captured`, branch `drafted` — with no merge base readable: the base reads as earlier, and the unit goes untold | the base listed unreadable, `base.why` `merge-base`, at the consent and the adopt question (F2-D2, F2-D4) |
| BASE-MOVED-STALE | a `<unit-id>` run whose base's own backlog cannot be read goes on | the consent and the adopt question name the cause (F2-D2) |
| BASE-MOVED-STALE | a fetch that fails leaves `origin/<base>` as last fetched | the consent says so (F2-D1) |
| CAPTURE-IN-FLIGHT | a record on a branch never pushed from another machine, or uncommitted there | the decline line at the push offer, and the consent (F3-D4) |
| CAPTURE-IN-FLIGHT | a record past F3-D1's cap or budget | `records.unread`, named at the consent as unknown (F3-D1) |
| CAPTURE-IN-FLIGHT | a record on a branch a single-branch clone does not fetch | the consent (F3-D4) |
| CAPTURE-IN-FLIGHT | a record in another worktree, where git is older than 2.36 | the consent says records there are unknown (F3-D3) |
| NO-PLACEMENT-TARGET | navigation kept in code, in page frontmatter, or in a directory listing | the consent and the report name each file looked for, and any code form (F4-D1) |
| WHATSNEW-WRITE | a draft filed after its version's page was drafted | TF's new RELEASE-PAGE-STALE, DOC-D-G2's (F6-D8) |

## The GIT-G1 edits

**Approved by name** on 2026-12-06. Each is re-derived against the tree at batch 3's landing, since `main` moves. Each After text is written for Q4's recommended answer, under which `/docs-write` drafts from what the default branch holds and gates on nothing, so "None gates on it" stays true.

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
4. **PH:435, §4.0's class table, its *advisory* row**, which names the readers of `release-notes.md` that do not read the working copy.
   - Before: "… and `release-notes.md`, which `/docs-workflows:docs-audit` reads at `HEAD` and `/dev-workflows:ready` on the default branch, are the two cases."
   - After: "… and `release-notes.md`, which `/docs-workflows:docs-audit` reads at `HEAD`, and `/dev-workflows:ready` and `/docs-workflows:docs-write` on the default branch, are the two cases."
   - "The two cases" counts artifacts, `_conformance.md` and `release-notes.md`, and stays two. The row sits inside `handoff-to-main`'s entry, so `reference-parts/phase-handoff/handoff-to-main.md` is regenerated by `scripts/reference-parts.py` in the same commit.

Under Q4's alternative, edits 1 to 3 would also have to say that `/docs-write` refuses a `release` unit while any of its drafts is off the default branch, and edit 1's "None gates on it" would become false: a class change, beyond both the two edits approved by name and the standing truth-edit approval.

**Left as they stand.**

- PH §5 rule 2's named readers (PH:692). The rule covers a consumer of a **gated** deliverable, and `release-notes.md` is advisory.
- `workflows-core:specs-repo-git`, and `.claude/rules/workflows-core-git.md`'s counts. `/docs-write` already reads the specs repository at `<default-ref>` and writes only its bookkeeping there, so it joins and leaves no class.
- The register's rows for every other artifact.

No other edit of this batch touches a GIT-G1 file. F3-D4's decline line is in FH §6.5, a docs-workflows reference.

## Sweeps and budgets

**The sweeps are by subject**, over the scope `.claude/rules/claim-sweep.md` refinement 4 gives, counted before and after each edit, wrap-insensitively (refinement 7). A phrase hit dispositions its whole paragraph (refinement 1). No list below is the set; each names known sites only as a start.

| Batch | Subject | Known sites |
|---|---|---|
| 1 | what the caller of `edit` matches to restore the backlog | FH §6.4, DW:372, DV:77, DC:1840, DC:1857, DW:527, DV:1250, DC:2037, BL's docstring and self-test, BKR:15 |
| 1 | whether a backlog run fetches | BR:95, FH:151, FH:161 (twice), the three docs pages |
| 1 | which refs and worktrees `moved --records` reads, and how many | BL:93-104, DC:23 of the `/docs-capture` docs page, its *Limits*, DW:136, S3:534's history line |
| 2 | who reads `documentation_paths` | PS:140, KD §1, three docs pages |
| 2 | where a drafted page's navigation entry goes | DW:172, UB:40, the `/docs-write` page |
| 2 | the family's documentation paths | KD:36-63 |
| 3 | who renders a *What's new* page | ST:73 (whole paragraph), ST §3.10, DW:100, DV:156, DC:126, the route page, RAT:759 |
| 3 | which specs documents a backlog run reads | BKR:19, BR §3 and §8, DW:519, RAT:759 |
| 3 | the readers of `release-notes.md` | PH:435, PH:472, RN:786, RN:791, RNT §1, `.claude/rules/release-notes.md`:35 |
| 3 | a release surface's title | `agents/docs-auditor.md`:72, its handoff, `agents/ia-planner.md`:42 |
| 4 | who changes an existing walkthrough step | S2's Goal 3, EC:164, DV:220, DV:418, DV:520, DV:824, WC's *Hard rules*, the `/docs-verify` page |
| 4 | what `verified` asserts for a user page | EC:23, EC:63, BF:113, BF:119, BF:132, BKR:21, the route's step 6 |
| 4 | what sends a user unit to the unresolved exit, and the token's cases | DV:155, DV:220, DV:518, BF:148, BKR:21, the `/docs-verify` page's *Limits* |
| 4 | a walkthrough's top-level keys and step count | EC:114-115, EC:137, EC:196, BL:222, DV:174, WC:49 |

The exclusivity probe (refinement 3) runs over "only", "never", "no command", "by hand", "pasted", "reads only" and "the two readers".

**Budgets**, measured with `LC_ALL=C.UTF-8 wc -m` at the base:

- `CLAUDE.md`: 35,845 of 36,000. No count changes. The one possible edit is CLAUDE.md:99's rules-table row, which names `docs-workflows-backlog.md` and `-backlog-map.md` and gains `-backlog-map-2.md` on a split (below), about 20 characters.
- BKR: 17,592 of 20,000. Batches 1, 3 and 4 add about 900 characters.
- BKM: 19,378 of 20,000. The `/docs-write` and `/docs-verify` map lines grow in batches 2 to 4. Where an edit would pass 20,000, a map line moves first into a new `.claude/rules/docs-workflows-backlog-map-2.md` sharing BKM's `paths:`, as BKR was split out of `.claude/rules/docs-workflows.md`. The same commit edits CLAUDE.md:99's row and BKR:11's pointer to name it.
- `.claude/rules/plugin-updates-coupling.md`: 18,747 of 20,000. Batches 3 and 4 each add one bullet, about 600 characters each. Where that would pass 20,000, its oldest bullets move to a new history file, as `plugin-updates-coupling-history-2.md` holds earlier ones, and the pointer in `.claude/rules/plugin-updates.md` names it.
- `.claude/rules/workflows-core-git.md`: 19,763. This batch does not edit it.

## Release shape

**Four batches, each released on its own.** Each is a minor of `docs-workflows`. Batch 3 is also a patch of `workflows-core`. No other plugin changes. Version numbers are taken at each landing, since other work merges meanwhile; at the base they would be 1.51.0 to 1.54.0 and 1.109.5.

| Batch | Entries | Plugins | Why in this order |
|---|---|---|---|
| 1 | F1, F2, F3 | `docs-workflows` | the smallest; centred on BL; F2-D1's fetch serves F3 |
| 2 | F4, F5 | `docs-workflows` | its first task is F4-D2's measurement; before batch 3, since both edit DW Phase 2 and a release page is placed by it |
| 3 | F6 | `docs-workflows`, `workflows-core` | the two GIT-G1 edits; the only batch crossing plugins |
| 4 | F7, F8 | `docs-workflows` | the largest; both change the walk, EC §4 and §5, and BL's walk verbs, so the walkthrough's shape changes once; its first task is F8-D3's measurement |

Batch 4 releases once, F7 and F8 together, so the walkthrough's shape changes once. Its tasks put F7 first only so that F7's review does not wait on F8's measurement.

Each batch takes the family's review routine: a review per task, a final review, and an independent review of the whole diff before its pull request.

**Coupling**, one bullet each in `.claude/rules/plugin-updates-coupling.md`:

- **Batch 3, two plugins.** With newer `docs-workflows` and older `workflows-core`, PH's register and class table do not name `/docs-write` as a reader. No program reads the register at run time, so nothing breaks; a producer's prose is incomplete. The reverse names a reader not yet installed, which is harmless. Update both together.
- **Batch 4, two machines.** An older `docs-workflows` on another machine sharing the documentation repository reads a walkthrough holding `attestations:`, a `renamed` or `gone` result, or no step, as out of shape (`top-key`, `result`; EC:114-115), or refuses it (DV:174), and names a remedy that is wrong. Every machine that runs `/docs-verify`, `/docs-write` or `/docs-capture` on that repository updates `docs-workflows` together.

## The to-fix, feature-gaps and to-test updates

**TF.** Each entry is deleted in the commit that fixes it (TF:3). Each residual in *Residuals* goes where Q9 decides. TF gains RELEASE-PAGE-STALE in batch 3 (F6-D8), owned by DOC-D-G2. A new item any batch's review leaves is added, as each batch adds what its review leaves. The DOC-D-G1 section's opening paragraph gains one sentence per batch, as each earlier batch added one.

**Feature-gaps.** The DOC-D-G1 heading and row in `docs/superpowers/reviews/2026-10-26-feature-gaps-review.md` gain this design, then each batch's version. DOC-D-G2's heading gains two notes: `/docs-drift`'s backward edges must re-read F2-D2's order; and RELEASE-PAGE-STALE is its.

**`docs/superpowers/to-test-on-real-project.md`** gains one live check per batch:

1. a `--next` run in a shallow clone whose base drafted a unit, passing it over;
2. a non-scaffolded mdBook or Jekyll repository, a drafted page placed in its navigation file;
3. a `release` unit drafted from two PRD folders' drafts, placed and built;
4. a walk that retargets a renamed control, and an `explanation` page walked and attested to `verified`.

## Risks across the batch

- **Four releases in a row** each touch DW, DV or DC, and each edits a shipped command. Each batch's fixtures, the self-test, and a re-run of the earlier batches' fixtures are the check.
- **The walkthrough's format changes once, in batch 4** (F7, F8), as one self-test change and one cross-machine coupling.
- **The fetch (F2-D1)** adds a capped network call to every backlog run that reaches a consent.
- **`verified`'s meaning widens** (F8). The walkthrough records which claims were attested, and how each was known.

## Questions for the maintainer

Each is written so that either answer is buildable; the body follows the recommendation.

1. **The fetch before the base read (F2-D1).** BR:95, FH:151 and FH:161 state, on purpose, that a backlog run reads only and fetches nothing. The fetch reaches the network and writes `origin`'s remote-tracking refs and `FETCH_HEAD` before the consent.
   - **Recommended: one fetch, capped at 60 seconds**, its output discarded, its failure reported and never a stop. It closes case (c) of F2 and makes a record pushed from another machine visible. Cost: up to a minute per run where the network is slow, and a network call before the person has agreed to anything.
   - Alternative: no fetch. Cost: F2's case (c) stays open, and a pushed record stays unseen until the person fetches; the consent tells them to fetch first.
2. **`--next` and `--batch` stopping where the base's own backlog cannot be read (F2-D2).**
   - **Recommended: stop**, naming the cause and that `/<command> <unit-id>` still runs. A read that cannot run never lets the run choose, as DW:141 holds for other refs. Cost: while the base's backlog is out of shape, every `--next` on every branch stops until someone mends it.
   - Alternative: go on with the warning, as today. Cost: `--next` may choose a unit the base moved, and work it a second time.
3. **The added-lines test on existing targets, and internal units in navigation files (F4-D3, F4-D4).**
   - **Recommended: both rules.** The added-lines test binds every placement target that is no page, existing `nav:` configs included, since a config like `mkdocs.yml` also names a build's hooks. An internal unit's entry goes only into a navigation file under the content root's `internal/` tree. Cost: an entry that needs a line restructured ends the unit and is added by hand; an internal page outside a scaffold often gets no entry.
   - Alternative: the test binds only the new navigation files, and an internal unit's entry goes into any navigation file that passes. Cost: an unbounded edit to a build config stays possible, as today; and an internal page can be listed in a public navigation.
4. **A `release` unit whose drafts are not all on the default branch (F6-D1).**
   - **Recommended: draft from what the default branch holds**, naming each absent file and its cost at the consent; refuse only where none is there. The two approved GIT-G1 texts stay true: nothing gates on the artifact. Cost: a page drafted while a PRD's drafts are unmerged lacks them, and stays so until the drafts are added by hand or DOC-D-G2 re-drafts.
   - Alternative: refuse while any draft file is absent. Cost: a gate on an advisory artifact — a class change in PH §4.0 that needs your approval by name, beyond the two edits approved — and three After texts reworded.
5. **Where a version's page goes in a scaffolded tree (F6-D8).** `/docs-audit` makes a unit per version; ST's scaffold has one page per major, `whats-new/v<MAJOR>/index.md`.
   - **Recommended: a new page per version, under `whats-new/v<MAJOR>/`**, the per-major page becoming the hub that lists them; ST's text rewritten to say so. One unit stays one page, and no page holds two units. Cost: the scaffold's per-major page changes meaning, and an older scaffold's per-major page keeps its paste text until edited.
   - Alternative: change `/docs-audit` to group one surface per major and fill the per-major page. Cost: a change to `/docs-audit`'s grouping, which this batch keeps out of scope, and `/docs-write` filling an existing page, which no backlog run does.
6. **A `release` page's review (F6-D6).** P-D5 and the family's D17 and D20 give every drafted page an Opus review.
   - **Recommended: no Opus review** of a `release` page. Its body is held byte for byte to its drafts, and what the run writes is held by programs and the build. Cost: a departure from D17 and D20; the frontmatter fields and navigation entry `doc-writer` adds are checked only by programs.
   - Alternative: `doc-reviewer` under the release brief, grading the frontmatter and the navigation entry, never the body, a finding on the body reported and never fixed. Cost: one more Opus dispatch per release page, and a release section in UB §4.
7. **STEP-RETARGET's second half: removing a step whose control is gone (F7-D3, F7-D4).** The approval names retargeting.
   - **Recommended: include it**, on the walker's own answer to a question that says what it does, never where a capture or a non-reach `expect` names the step, never renumbering. Cost: a mistaken *Yes* removes a true instruction, which the review and the diff show.
   - Alternative: retargeting alone. Cost: a `blocked` step whose control is gone still needs a hand edit, and TF keeps a narrowed STEP-RETARGET.
8. **How far attestation reaches (F8-D1).**
   - (a) **Class 4, a claim only another role can observe. Recommended: not attested**; it takes the unresolved exit as today, its way out by hand. It is observable — by a walk as that role — so attesting it reaches past "a claim no walk step can observe". Cost: a page two roles observe still ends at the exit.
     Alternative: attest it, the basis naming the role it was observed as. Cost: an observable claim resolved by a person's word.
   - (b) **One basis for many claims. Recommended: no; one question and one basis per claim.** Cost: a long run of questions on a rationale-heavy page, whose size F8-D3 records.
     Alternative: a batched question — "All are true", one basis, per-claim questions for the rest. Cost: close to the whole-page attestation the design rejects.
9. **Where the residuals go (*Residuals*).**
   - **Recommended: move each to TF's *Accepted — known, not to fix***, with its observable sign, and delete the narrowed entries. Cost: each limit is then accepted, not pursued.
   - Alternative: keep each as a narrowed TF entry. Cost: entries that no design in view can close stay open.

## What is left to the builder

- **Wording**: each new stop code's line; the question texts around the fixed arrays; the decline and consent lines.
- **BL**: the JSON of `base.presumed`, `base.why`, `base.dropped`, `records.unread`, `records.outside_class`, `records.worktrees` and `records.unreadable_worktrees`; the choice between batched and per-ref records reads (F3-D1); the verbs `release-drafts`, `walk-retarget`, `walk-remove`, `walk-restore`, `walk-attest` and `walk-record --attestation`, with their exits; EC §4's new out-of-shape reasons; the self-test's cases.
- **The programs**: the sibling test (F4-D3); the added-lines test (F4-D4); the release page's program, the transcription test and the index program (F6).
- **F4-D1's table**, as F4-D2's measurement leaves it.
- **F5-D3**: where `code-scanner`'s handoff already carries a field that excludes paths, using it instead of filtering the return.
- **UB §3.5**, the release brief's text.

**Fixtures, as traced runs**, beyond each section's tests: each earlier batch's fixtures re-run after each later batch; a `--batch 3` mixing a `release` unit, a page placed in a navigation file and one placed by regenerate; a walk that both retargets a step and attests a claim, ended by *Stop* and resumed.
