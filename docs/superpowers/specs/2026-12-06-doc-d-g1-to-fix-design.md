# DOC-D-G1 fix batch: eight of the ten to-fix entries

Date: 2026-12-06. Status: **revision 4, approved by the maintainer 2026-12-06** (the plan follows). Revision 1 (`2e92729fc`) went to an independent design review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/design-review.md`: 3 Critical, 20 Important, 11 Minor, six missing questions; *approve with changes*). Revision 2 (`2c10a19cd`) answered it and went to a re-review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/design-rereview.md`: every earlier finding settled save I10 in part; six new Important, eighteen Minor; *ready with changes*). The maintainer then answered all nine of revision 2's questions, and a tenth the re-review raised, each with the recommended option; *The maintainer's decisions*, at the end, records them as MD1 to MD9. Revision 3 (`fff55dd6e`) wrote the body for each decision and fixed every re-review finding. Its own re-review (the same file, *Re-review of revision 3*: one Important, seven Minor; *ready with changes*) is answered by revision 4. *Revision 2*, *Revision 3* and *Revision 4* below map each finding to where it is settled. Base: `main` at `745c8d5c3` (`docs-workflows` 1.50.0, `workflows-core` 1.109.4). Every `file:line` citation is at that commit, and each one revision 3 changes or adds was re-read. Anything not grounded in a citation is marked *assumption*. Each decision `F<n>-D<m>` is the author's.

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
- **Not actionable**: a unit a backlog run cannot work as it stands. `--next` and `--batch` pass it over, with the reason; a `<unit-id>` run stops on it, naming the reason (DW:95).
- **GIT-G1** is the family's git-discipline track. Its files — `workflows-core:phase-handoff`, `workflows-core:specs-repo-git`, their rules files, and each producer command's handoff lines — change only with the maintainer's approval by name. A truth-only fix is the exception: for DOC-D-G1 the maintainer gave a standing approval to make a plainly false GIT-G1 sentence true, each such edit named in the pull request. That approval excludes new rules and class changes.
- **A truth edit** is an edit whose only purpose is to make a false sentence true again, after an approved change made it false.

**Abbreviations.** Paths are under `plugins/docs-workflows/` unless named.

| | Path or meaning |
|---|---|
| **TF** | `docs/superpowers/to-fix.md` |
| **P**, **P-D1** to **P-D17** | the parent design, `docs/superpowers/specs/2026-11-17-doc-d-g1-docs-iteration-design.md`, and its decisions |
| **S2**, **S2-D1** to **S2-D15** | sub-project 2's design, `docs/superpowers/specs/2026-11-17-doc-d-g1-sp2-docs-verify-design.md` |
| **S3**, **S3-D1** to **S3-D21** | sub-project 3's design, `docs/superpowers/specs/2026-11-28-doc-d-g1-sp3-docs-capture-design.md` |
| **MD1** to **MD9** | the maintainer's decisions of 2026-12-06 on revision 2's nine questions, MD8 in three parts (*The maintainer's decisions*) |
| **DW**, **DV**, **DC**, **RN**, **AUD** | `commands/docs-write.md`, `commands/docs-verify.md`, `commands/docs-capture.md`, `commands/release-notes.md`, `commands/docs-audit.md` |
| **BL** | `scripts/backlog-lines.py` |
| **BR**, **UB** | `references/docs-iteration/backlog-run.md`, `references/docs-iteration/unit-brief.md` |
| **EC**, **BF**, **CM** | `references/docs-audit/evidence-contract.md`, `backlog-format.md`, `coverage-model.md` |
| **FH**, **GL**, **KD** | `references/finish-and-handoff.md`, `references/gate-ledger.md`, `references/key-discovery.md` |
| **RNT**, **ST**, **PS**, **FG** | `references/release-note-types.md`, `references/docs-workflow/scaffold-tree.md`, `references/docs-profiles/docs-profile-schema.md`, `references/docs-profiles/frontmatter-guidelines.md` |
| **WC** | `agents/walkthrough-composer.md` |
| **PH**, **BRUN** | `plugins/workflows-core/references/phase-handoff.md`, `plugins/workflows-core/references/bounded-run.md` |
| **BKR**, **BKM** | `.claude/rules/docs-workflows-backlog.md`, `.claude/rules/docs-workflows-backlog-map.md` |
| **RAT** | `docs/maintainers/rationale.md` |

## Revision 2 — the review's findings

| Finding | Where it is settled |
|---|---|
| **C1** — nothing wrote a release page's navigation entry; the page transcribed by hand; the frontmatter lost the repository's conventions | F6-D4, F6-D5: `release-drafts` writes the body to a file and a program builds the page, frontmatter included; `doc-writer` under a placement-only release brief adds each placement target's entry. Chosen over regenerate-only placement, which would leave a release page outside a scaffold with no entry |
| **C2** — refusing an absent draft is a gate on an advisory artifact | MD4, F6-D1, and the controller's ruling on N6 |
| **C3** — a pure-rationale page composes to zero steps | F8-D5 |
| **I1** — `FETCH_HEAD`'s age is wrong after a failed fetch | F2-D1: no age |
| **I2** — the fetch's cap had no mechanism | F2-D1; MD1 |
| **I3** — B46's rule departed from unnamed; "fails closed" overclaimed; a third residual | F2-D2; *Departures*; *Residuals*; MD2 |
| **I4** — F3-D1 had no cap | F3-D1 |
| **I5** — worktree false positives | F3-D3 |
| **I6** — the allowlist admitted executed files; the sibling test matched too loosely; internal units | F4-D3; MD3 |
| **I7** — the sibling test defeated the table's own rows; the row rule; the sample | F4-D2, F4-D3 |
| **I8** — F4-D4 tightened existing `nav:` targets | F4-D4; *Departures*; MD3 |
| **I9** — the version had no class and was matched against free text | F6-D2 |
| **I10** — per-version pages against per-major pages; a page left stale | MD5; F6-D8; *The to-fix updates* |
| **I11** — P-D15 miscited; the review rationale's premises false | F6-D6; *Departures*; MD6 |
| **I12** — no failure path after `walk-retarget` or `walk-remove` | F7-D5 |
| **I13** — the step before a gone control; two capture rules | F7-D3, F7-D4 |
| **I14** — classes 4 and 5 are walkable | F8-D1; MD8(a) |
| **I15** — *Can't tell* had no exit | F8-D6; MD8(c) |
| **I16** — the attestation block rebuilt on every run | F8-D2 |
| **I17** — attested claims and bases in the commit message | F8-D2 |
| **I18** — the measurement's rules were loose; the batched form by threshold | F8-D3; MD8(b) |
| **I19** — a cross-machine coupling; "F7 can release alone" | *Release shape* |
| **I20** — *Departures* incomplete | *Departures* |
| **M1** to **M11** | F1 (M1); F3-D2 (M2); F7 (M3); F7-D2 (M4); *Sweeps and budgets* (M5); F4-D2 (M6); F6-D3, F6-D4 (M7); the sweep table (M8); F2-D1, F2-D4 (M9); F3-D4, *Residuals* (M10); F8 (M11) |

## Revision 3 — the re-review's findings

| Finding | Where it is settled |
|---|---|
| **N1** — a lone common version could be the wrong one | F6-D2: the version is always the surface's title, resolved against the held files' headings; a held file lacking it is named with its cost |
| **N2** — the release frontmatter test could not pass, and bounded nothing's content | F6-D5: the page program writes the whole frontmatter, `published` and `meta.content-type` by a deterministic convention read; `doc-writer` is placement-only and the page is held byte for byte; F6-D6 says exactly what stays unchecked |
| **N3** — F3-D1 offered the `cat-file` form S3's R11a rejected | F3-D1: per-ref `ls-tree` only, citing S3:534 |
| **N4** — `doc-writer`'s validation blocked the zero-step page; the marker could not leave | F8-D7: UB §2.1's `coverage`, §3.4's validation and apply, the marker |
| **N5** — no program held a mapped attestation's claim to its line | F8-D2: the return test holds entry n's `claim`, whole, on the coverage entry's line |
| **N6** — the all-absent refusal | the controller's ruling: such a unit is not actionable (F6-D1); edit 1's After text names it |
| **m1** | F2-D1: "reads only" kept at BR:95 and FH:151; the fetch is its own sentence |
| **m2** | F2-D1: `'<plugin root>/scripts/bounded.py'` in BR §4; BRUN's consumer list edited in batch 1 |
| **m3** | F2-D4: FH:161's whole clause |
| **m4** | F2-D2: the base's own backlog read to the working backlog's 8 MiB cap |
| **m5** | F2-D5: a whole-call budget for `moved` |
| **m6** | F6-D5: `<scratch>/<unit id>/release-body.md` |
| **m7** | F6-D5: the commit held from Phase 1; the Phase 9 test before the `unit:` line |
| **m8** | F6-D3: "the scope comment after its own" |
| **m9** | the abbreviations: FG |
| **m10** | F6-D8 and the sweep: CM:33 and `ia-planner`:48 |
| **m11** | the sweep table: FH:178, FH:222, BF:148, DC:1700, `workflows-core/docs/family-map.md`:169 |
| **m12** | F8-D5: numbering from 1; why `walk-new` and `walk-attest` both write entries |
| **m13** | F7-D5: a verb's own exit midway; BL:426-427 amended |
| **m14** | F7-D3: the page keeps what followed, and the step before takes the gone step's `expect` |
| **m15** | F4-D3: the manifest list, `./` references, an F5-D1 file's forms |
| **m16** | *Release shape*: batch 3's cross-machine coupling |
| **m17** | the alternatives are now one line each in *The maintainer's decisions*; F8-D3's loop has a stop |
| **m18** | MD8(c), and *Departures* |

## Revision 4 — the re-review of revision 3

| Finding | Where it is settled |
|---|---|
| **N7** — a gone step's kept words could reach `verified` unobserved; two sentences promised a walk that never comes | F7-D3: a gone step counts as answered only where it is not the first step and the step before it was answered `differs`, whose observed text the kept words are then held to; F7-D4 and F7's *Risks*: the "next walk" sentences corrected |
| **n1** — the merge bases kept the 1 MiB cap | F2-D2: each merge base of HEAD with the base is read to `SHAPE_CAP` too |
| **n2** — two rules for a ref the budget left unread | F2-D5: counted in `more` and `records.unread`, never named |
| **n3** — the narrower frontmatter's cost; no `order:` | F6-D5 step 5: a deterministic `order:` under a scaffold's `whats-new/v<MAJOR>/`; F6-D6: the cost named |
| **n4** — the body file's directory | F6-D5 step 4: the run makes `<scratch>/<unit id>/` first |
| **n5** — what F8-D3's stop leaves behind | F8-D3's first row; *Release shape*; Goal 1 |
| **n6** — PH:435 paraphrased | F6-D1 and *The GIT-G1 edits*: PH:435 quoted exactly; "None gates on it" rested on what is true, and the stop it does cause named for the maintainer |
| **n7** — attributions | *Departures* (FH:161, BF:148's words); F7's sweep row and *What changes*: BF:148's "mended by hand first" |

## Intent

DOC-D-G1 shipped the three backlog runs in `docs-workflows` 1.43.0 to 1.50.0. Its reviews left ten entries in TF. The maintainer's rule is that an entry in TF is to be fixed, not kept. This design fixes eight of them, in four batches, each released on its own.

For each entry it gives the problem, the decision, what changes by file and phase, what stays, the risks, and what a reviewer should test. Two entries asked for a measurement before any design. For those, it says how the measurement is made and what each result decides.

## The ten entries

| Entry | Disposition | Batch |
|---|---|---|
| WHY-UNDO-COPY | fixed: an exit code replaces the copied text (F1) | 1 |
| BASE-MOVED-STALE | fixed where a cheap true test exists: a fetch, a lifecycle order, a test of origin's reflog; each residual moved to *Accepted* with its observable sign (F2, MD9) | 1 |
| CAPTURE-IN-FLIGHT | fixed where closable: every ref read within a budget, outside-class refs counted, other worktrees read, the fetch; each residual moved to *Accepted* (F3, MD9) | 1 |
| NO-PLACEMENT-TARGET | fixed: a closed table of conventional navigation files, measured first (F4) | 2 |
| DOCS-WRITE-DOCPATHS | fixed: `/docs-write` reads the field's navigation files, and filters its scan of `<top>` (F5) | 2 |
| WHATSNEW-WRITE | fixed: `/docs-write` drafts a `release` unit's page from the drafts (F6) | 3 |
| STEP-RETARGET | fixed: a walked step is retargeted on the walker's answer, and removed where the product dropped it (F7) | 4 |
| UNWALKABLE-CLAIMS | fixed: an attested answer for an uncoverable claim of three classes, measured first (F8) | 4 |
| VERIFIED-NO-DRAFTED | not this batch: DOC-D-G2's `/docs-drift` design | — |
| CAPTURE-STALE | not this batch: DOC-D-G2's `/docs-drift` design | — |

## Goals, non-goals, anti-goals

**Goals.**

1. Each of the eight entries is deleted from TF in the commit that fixes it. Each residual no design can close moves to TF's *Accepted — known, not to fix* with its observable sign (MD9). The one exception is F8-D3's stop: where it fires, UNWALKABLE-CLAIMS stays in TF, with the measurement's results.
2. A `release` unit's *What's new* page is drafted by `/docs-write`, in RNT's shape and in its drafts' own bytes, and committed with its navigation entry and its unit's move to `drafted`.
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
- An agent attesting a claim, or carrying a recorded attestation onto another claim. Only the person walking attests.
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

What those left open, the maintainer then decided on 2026-12-06 (*The maintainer's decisions*): the fetch (MD1) and the `--next` stop (MD2); the added-lines test on existing targets, and internal units in navigation files (MD3); drafting from what the default branch holds (MD4); per-version pages under a per-major hub (MD5); no Opus review of a release page (MD6); STEP-RETARGET's removal half (MD7); how far attestation reaches, and *Can't tell*'s exit (MD8); and where the residuals go (MD9). The controller ruled on one point the re-review raised, N6: a release unit with nothing on the default branch to draft from is not actionable.

## Departures

Each row is an approved decision, or a rule a shipped file states, that this design changes; five, :203 to :207, amend this design's own F3-D1 and F3-D3 after Task 1.4's review; six, :208 to :213, amend F2-D1, F2-D4 and the plan's *Exact copy* of them after Task 1.5's review; one, :216, amends F3-D1 and F3-D3 again, and F3-D2, after Task 1.7's review and its re-review; four, :217 to :220, amend F2-D2, F2-D1 with *Release shape*, F2-D3, and :210, after the final review of batch 1; ten, :221 to :230, amend F4-D1, F4-D2, F4-D3, F4-D4 and the plan's R8 and R10 after Task 2.1's measurement and the controller's ruling on it (2026-12-08); and nine, :231 to :239, amend F4-D3, F4-D4 and the plan's R8 after Task 2.2's implementation and its review, as the controller ruled on them and on its five fix rounds (2026-12-08, the fourth and fifth 2026-12-09); and one, :240, amends the plan's *Exact copy* of F4 and F5's lines, and F4-D1's code-form line, after Task 2.3's implementation, as the controller ruled on its concerns 1 and 5 (2026-12-09); and one, :241, amends a rule FH states, §6.4 steps 3 and 4, and the commands' reads of the files it holds to it, after Task 2.3's review and its re-reviews, as the controller ruled on the review's I2, on the implementer's concern 2, on re-reviews 1 to 5, and on fix round 5's concern 2 (2026-12-09), dated under F1, whose *What changes* names step 4; each dated under the decision it amends.

| Approved decision, or stated rule | This design | Authority |
|---|---|---|
| P's third question and P-D14: `release` units refused | `/docs-write` drafts them (F6) | approval 1 |
| P-D14 and BKR:19: a backlog run reads one kind of specs document, `ard.md` | also `release-notes.md`, for a `release` unit alone (F6-D1) | follows from approval 1 |
| P-D5's Phase 5 and Phase 8 (P:71, P:74) and the family's D17 and D20 (AUD:97): every drafted page takes an Opus write and an Opus review | a `release` page is written by a program; `doc-writer` writes only its navigation entry; no Opus review (F6-D5, F6-D6) | MD6 |
| `docs-auditor`'s rule that a surface's `title` is "what a reader would call it" (`agents/docs-auditor.md`:72) | a `release` surface's `title` is its version heading's text, exactly (F6-D2) | follows from approval 1 |
| CM:33 and `ia-planner`:48: a *What's new* page per major version, the unit the major's | a page per release version, under its major's hub page (F6-D8) | MD5 |
| S2's Goal 3 and S2-D3: no step rewritten, renumbered, reordered or removed | a step is retargeted, or removed, on the walker's answer in that walk; never renumbered or reordered (F7) | approval 3; MD7 |
| S2's Q1 and its non-goal "An attestation outcome" | an `attested` answer for an uncoverable claim of classes 1 to 3 (F8) | approval 2; MD8(a), MD8(b) |
| S2's Goal 4 (S2:112), DV:418 ("nothing is written to the walkthrough" before the unresolved exit), BKR:21 ("A walk ending without the move takes no token") and BF:148 (a walk that ends without the move "writes no token") | an attestation answered *Can't tell* ends a begun walk with `[claims-unresolved]`, its record commit holding the walkthrough and the backlog (F8-D6) | approval 2; MD8(c) |
| EC §4: the walkthrough's format is frozen; a walkthrough holds at least one step (DV:174, WC:49, BL:222) | a result gains `renamed` or `gone`; a walkthrough gains a top-level `attestations:` block; a walkthrough may hold no step where it holds an attestation (F7, F8-D5) | approvals 2 and 3 |
| FH:161 ("as last fetched, for nothing here fetches") | one capped fetch of `origin` before the base read (F2-D1) | MD1 |
| B46's rule: an unreadable base is "never compared with the working backlog alone" (BL:52-54; TF:291) | where no merge base can be read, the lifecycle order compares the two (F2-D2) | fix of BASE-MOVED-STALE, no approval needed; named because B46 measured the rule |
| BL:52 and :69: the base's backlog, and each merge base's, is read within a kept ref's 1 MiB cap (BL:465) | within the working backlog's 8 MiB cap (BL:464), since they are a few reads, not twenty (F2-D2) | fix of BASE-MOVED-STALE; it keeps MD2's stop from being permanent |
| `--next` and `--batch` go on past an unreadable base, with a warning (FH:161) | they stop where the base's own backlog cannot be read (F2-D2) | MD2 |
| S3-D9 and S3's R11 (S3:534): `moved --records` reads the first 60 refs past its drops | every ref within a cap and a budget, refs outside the class counted, other worktrees read (F3) | fix of CAPTURE-IN-FLIGHT, no approval needed |
| F3-D3: a worktree counts "where HEAD is detached and the record path exists in its HEAD's tree" | a detached HEAD is read as a ref is: `git merge-base --is-ancestor HEAD <base>` first, a merged one's committed records being the base's; its uncommitted status still counts. On failure the two differ: a ref whose merged test fails is read anyway, while a detached HEAD whose merged test fails leaves unknown every id its status did not name, the worktree listed unreadable | the controller's ruling on Task 1.4's review: a HEAD detached at the base would pass every merged record's unit over |
| F3-D3's status call, `status --porcelain -z --untracked-files=all` | it adds `--ignored=traditional` | Task 1.4's review, I3: a record an ignore pattern covers was read as none |
| F3-D3's status call, guarded by `-c core.fsmonitor=false` alone | the drivers are first listed in that worktree by `git config -z --name-only --get-regexp` over every `filter.<name>.clean`, `.process` and `.required` key, an empty name included, its failure making the worktree unreadable; then the status runs with each listed driver's `clean` and `process` set empty and `required` false, through `GIT_CONFIG_COUNT`, and with `--ignore-submodules=dirty` | Task 1.4's review, I1: the status ran configured filter programs, a submodule's too |
| F3-D3: each worktree is asked two calls, the status and `symbolic-ref` | first, `git rev-parse --path-format=absolute --git-common-dir --absolute-git-dir`: where the git directory's real path is `--repo`'s own, the worktree is `--repo`'s, listed by that directory as a submodule's checkout or a `--separate-git-dir` repository is, and is skipped; otherwise the common directory's real path must be this repository's, else the worktree is unreadable | Task 1.4's review, M1: a repository of its own at a listed path was read as this one's worktree |
| F3-D1 and F3-D3: the worktrees and the refs share the 20-second records budget | the worktrees take at most its first half, and each call's timeout is cut to what is left | Task 1.4's review, M2: one slow worktree left every ref unread |
| the plan's *Exact copy* of BR §4's fetch (F2-D1): `GIT_TERMINAL_PROMPT=0` and `-c gc.auto=0 -c maintenance.auto=false` alone | the fetch and step 4's call also set `GIT_ASKPASS=`, empty, and `SSH_ASKPASS_REQUIRE=never`, and pass `-c credential.interactive=false` and `-c remote.origin.followRemoteHEAD=never`: git, and an ssh of OpenSSH 8.4 or newer, ask nothing, and the fetch never creates or moves `refs/remotes/origin/HEAD`, which the base chain reads first | the controller's ruling on Task 1.5's review, I4 and M2: with no terminal, ssh asked an unknown host key's question through an askpass window the person could answer, and git asked for a credential through any askpass `GIT_ASKPASS`, `core.askPass` or `SSH_ASKPASS` named; the fetch created `origin/HEAD` where it was absent |
| the same *Exact copy*: `--no-tags` alone | it adds `--no-prune-tags` | Task 1.5's review, M2: under the person's `fetch.pruneTags` the fetch deleted a local-only tag and fetched tags |
| F2-D1 step 1: `git -C '<top>' remote` "prints the remote names alone, never a URL" | the test prints nothing: `git -C '<top>' remote 2>/dev/null \| command grep -qxF origin; printf 'origin test %s\n' "$?"` | Task 1.5's review, M1: a remote's name can be any text, a URL holding a credential among it |
| the controller's ruling on Task 1.3's review: in a partial clone, after a fetch that exits 0, one capped `cat-file -e` for `origin/<base>`'s tip and one for each merge base of HEAD with it | after any fetch but one the cap ended, one `cat-file --batch-check` under one 60-second cap, its standard input naming the backlog at `origin/<base>`'s tip, the local `<base>`'s tip and each merge base of HEAD with either, each object id once | Task 1.5's review, I1 and I2, and the controller's ruling: a fetch that exits 1 on one ref has updated the others, the base's new tip among them, without its backlog; and a call per object, 60 seconds each, had no bound |
| the plan's *Exact copy* of F2-D4 at FH:161 ("as this run fetched it, or, where its fetch failed, as last fetched") and of the consent's second fetch clause ("so the refs are as last fetched") | a fetch that failed leaves some or all of the refs as last fetched | Task 1.5's review, I1: `git fetch` exits other than 0 where one ref cannot be updated, having updated the others |
| the plan's *Exact copy* of FH:151's sentence ("A backlog run also fetches `origin` once, capped, …, as `backlog-run.md` §4 says") | "A backlog run also fetches `origin`, where `backlog-run.md` §4 says it does, once, capped, …" | Task 1.5's review, M4: no fetch is made with no `origin`, with no `<base>`, or before a `moved` call made only to explain a stop |
| BL:426-427: "no copy of a walkthrough is taken" | the verify commit copies the walkthrough before its verbs and can write it back (F7-D5) | approval 3 |
| DW:248-259: the writing agents' third reach test holds a placement target's frontmatter | a placement target that is no page takes the added-lines test, existing `nav:` configs included (F4-D4) | MD3 |
| F3-D1, F3-D2 and F3-D3: a ref read holds a record wherever its tree holds an entry at the record's path, and so does the tree of a detached HEAD not merged into the base (:203); `records.outside_class` gives one entry per ref outside the class that holds one (F3-D2) | a ref, in the branch class or outside it, or such a HEAD, whose entry at a unit's record path has the same mode and object id as the entry a base member holds there — `origin/<base>`, and the local `<base>` where `moved` reads it, each whose records were read — or as HEAD's own committed entry there, read once with the base members' by `git ls-tree -z --full-tree HEAD`, holds the base's record, or this branch's, unchanged and is left out for that unit: named in no `records.refs` or `records.worktrees` entry, counted in no `records.outside_class` entry nor in `records.unread`; a detached HEAD's uncommitted status still counts. An entry that differs from every base member's and from HEAD's, in its mode or its object id, a unit neither a base member nor HEAD holds a record of, and every unit where no base member's records were read, the base unreadable or undecided, and HEAD's were not, HEAD with no commit or its tree unreadable, are read as before | Task 1.7's review, I2, which the controller added as Task 1.7b: in the ordinary layout an unmerged branch cut after a record merged, with one commit of its own, and an unmerged detached HEAD descended from the base each read as a capture in flight though it held exactly the base's record, so `/docs-capture --next` passed the resume candidate over and a `<unit-id>` consent withheld its recommendation. The rule is the one F3-D3 already applies to a worktree's committed, unchanged record, "the ordinary layout", carried to refs and detached HEADs. The defect predates this batch; Task 1.4's raise of the cap from 60 refs to 2,000 widened it. HEAD's entry was added by the controller's ruling on the Opus re-review of Task 1.7: a branch cut from this branch, with a commit of its own, holding this branch's unmerged record unchanged, passed the candidate over though test 7 resumes that record here, against DC:190's "only where it is not already this branch's" |
| F2-D2: the presumed form of a `<unit-id>` run's `_BASE_MOVED` stop "names both remedies: merge `<base>` into the branch, which gives the read a merge base; or, in a shallow clone, deepen it" | the form reads the cause first, by two calls that reach no remote — `git merge-base HEAD '<base ref>'`, then `git rev-parse --is-shallow-repository` — and names one remedy by it: merge `<base>` in, where the two share history and a merge base's backlog is what could not be read; deepen a shallow clone, `git fetch --unshallow origin`; or, where the two share no history, start a branch afresh from `<base>`, the changes not yet committed committed first, and carry over each file still wanted | Task 1.6's review, I2, which amended the controller's ruling on its concern 2: run on throwaway repositories, the merge remedy is false on an orphan branch and in a shallow clone, where no merge gives the read a merge base |
| F2-D1's "a one-name truth edit to `workflows-core` in batch 1" (its paragraph on BRUN's consumer list), and *Release shape*'s share of `workflows-core`, "BRUN:5's consumer list" (its table) and "BRUN's consumer list alone" (its *Coupling*) | `workflows-core`'s share is BRUN's consumer list and `session-hygiene` §7, with its generated part `reference-parts/session-hygiene/env-check.md`: §7 names BR §4's `cat-file --batch-check` among the calls whose git output is read redacted or not at all, since in a partial clone it reaches a promisor remote, and names BR §4's origin test beside `test -n "$(git -C … remote get-url origin 2>/dev/null)"` among the tests for an `origin` that print none of git's output. §7 is no GIT-G1 file: the edit is a truth edit, named in the pull request, and its second half widens §7's one prescribed test to that class | the controller's ruling on Task 1.5's review, M6, and on its re-review, N5: the lazy `cat-file` reaches a remote, and BR §4's test was not the one §7 prescribed |
| F2-D3: "It reads `git reflog show --format=%H refs/remotes/origin/<base>`, its 100 newest entries" | `git reflog show --no-show-signature --format=%H -n 100 refs/remotes/origin/<base> --`: `--no-show-signature` keeps `log.showSignature` from running `gpg.program` on a commit the remote gave, and from writing its text into the entries; the closing `--` keeps a work-tree path named as the ref from making the ref ambiguous | Task 1.3's review, I1: with `log.showSignature` set the read ran `gpg.program`, whose text failed the entries' class test, and a work-tree path named like the ref made git exit 128; either left a dropped local `<base>` read, and named as an unpushed move |
| :210's origin test, `git -C '<top>' remote 2>/dev/null \| command grep -qxF origin; printf 'origin test %s\n' "$?"`, whose `$?` is `grep`'s | `r=$(git -C '<top>' remote 2>/dev/null) && { printf '%s\n' "$r" \| command grep -qxF origin; printf 'origin test %s\n' "$?"; } \|\| printf 'origin test unanswered\n'`: `origin test 0`, an `origin`; `origin test 1`, none; `origin test unanswered`, or any other output, or none, a test that did not answer, read as a fetch that failed, never as no `origin`. `session-hygiene` §7's example takes the same form | the final review of batch 1, M1: on a configuration git cannot read, `git remote` exited 128, `grep` read nothing and exited 1, and the run said the repository has no `origin` |
| F4-D2's sampling rule, "fixed before any repository is read": 24 repositories, three per generator | 21: GitHub's code search returned no exact `_config.yml` among its 100 results, so Jekyll's three are none; then three follow-ups, asked for after the census was read — awesome-nav v3's `.nav.yml`, `jekyll-data` under the `.html` form, and `sidebars.json` at `website/sidebars.json` — each read under the same rules, nothing cloned, built or run (F4-D2, as amended) | the controller's ruling on Task 2.1, Step 4 |
| F4-D1's `pages` row: `.pages` in the new page's directory, referenced by "the page's file name, relative to that directory" | `.pages` or `.nav.yml`, awesome-nav v3's default name, in the new page's directory; the reference is the page's path relative to the file's directory, a bare file name for a page beside it, so that an entry naming a page in a directory below counts (F4-D1, as amended) | the controller's ruling (a) on Task 2.1: v3 is the plugin's current form (`migration-v3.md`:49), and its entries may name a page in a subdirectory (`features/nav.md`:67-72) |
| F4-D1's `summary` row, "a Markdown list of links", and R10's parse of a `SUMMARY.md` by mdBook's list form | GitBook's form too: a list item with no link, a group label, and a `#` heading are lines holding no reference, so a file holding them can still take a write; an added entry still takes a sibling's linked form (UB §3.3), and `nav-added` holds it to the page's reference (F4-D1, as amended) | the controller's ruling (b): two census summaries failed the fourth condition on label lines alone |
| F4-D1's `jekyll-data` row: the page's permalink, `/<path without extension>/` | that, or `/<path without extension>.html`, a Jekyll page's default URL; never `<path>.html` without its leading `/`, which a title line matches (F4-D1, as amended) | the controller's ruling (c): Jekyll's own `pages.md` and its tutorial's navigation data use `.html` |
| F4-D1's `sidebars-json` row: `sidebars.json` beside the site's build config, or in `<top>` where the profile records none | `website/sidebars.json` from `<top>`, Docusaurus v1's documented path (`guides-navigation.md`:41) (F4-D1, as amended) | the controller's ruling (d): as specified the row reached none of 98 search results; 73 of them are `website/sidebars.json` |
| F4-D1's four candidate rows, and *Shared names*' four row names | a fifth row, `jupyter-toc`: `_toc.yml` at the content root (Jupyter Book v1; Sphinx with sphinx-external-toc), a YAML list of `file:` entries, referenced by the page's path relative to the file's directory, with or without its extension (F4-D1, as amended) | the controller's ruling (e), its name R9's next free one: the census showed the form, and it met all four conditions on 3 of 3 candidates |
| F4-D3 test 2: "no path with a segment opening with `.` but the file name `.pages`" | but a file name of exactly `.pages` or `.nav.yml` (F4-D3, as amended) | the controller's ruling (a) |
| F4-D3 test 3: "Its extension is `.yml`, `.yaml`, `.json`, `.toml` or `.md`" | one of those, or the file name `.pages`, which has no extension and is read as YAML (F4-D3, as amended) | the controller's ruling (a), on the measurement's concern 1 |
| F4-D3 test 4: a page named `index` or `README` is never a sibling; a whole token is bounded on each side by the listed characters | Hugo's `_index` is never a sibling either; and a token ends at the form's own delimiter, so a space inside a link's parentheses or a quoted scalar is part of it (F4-D3, as amended) | the controller's carries to Task 2.2, on the measurement's concerns 7 and 10 |
| the plan's R8: the YAML allowlist applies "in a `.yml` or `.yaml` target" | in a `.pages` file and a `.nav.yml` too, and in `_toc.yml` by its own `.yml` (F4-D4, as amended) | the controller's ruling (a), on the measurement's concern 1: a tagged entry added to a `.pages` file was held until the rules reached it |
| F4-D3 test 2's list of names, each as written (`mkdocs*.yml`, `_config.yml`, `package.json`, …) | each name in any case and with any extension, so `mkdocs.yaml`, `_config.toml`, `book.json` and `Package.JSON` are refused; and `_quarto`, `myst`, `_metadata` and `antora-playbook` join the list (F4-D3, as amended again) | Task 2.2's implementer's concern 1, which the controller ruled stands; the review's I1: `_quarto.yml` passed test 2 and holds commands Quarto runs. The list is defence in depth; the sibling rule (:234) is the guard |
| F4-D3 test 3: `.toml` is a navigation file's form | narrowed: test 3 admits `.yml`, `.yaml`, `.json`, `.md` and the name `.pages`; a TOML file gives `form` (F4-D3, as amended again; Residuals) | the controller's ruling on the review's I2: no row is TOML, and one entry of a TOML table cannot be bounded line by line |
| F4-D3 test 4: a whole token bounded on each side by the start or end of the line, whitespace, a quote, `(`, `)`, `[`, `]`, `{`, `}`, `,` or `:` | a token is a maximal run of characters outside those, or, on one line, what lies between a `(` and the next `)` or a quote and the next of the same quote, so a reference holding a space is found between its form's own delimiters alone: `(a b c.md)` holds no `b c.md` (F4-D3, as amended again) | the review's M1: a spaced form matched inside a longer token, giving a false sibling |
| F4-D4: one run of at most 20 added lines holding the page's reference as a whole token | exactly one entry of the row's form — in a YAML target one list item, its further lines at its key's column; in Markdown one link line; in JSON one string-literal line — whose reference is a value, never a key, a link's text or a comment, inside the list of a sibling's entry: the nearest entry at its indent, before or after it with no shallower line between — in a JSON target the line directly before or after it, blank lines passed over and no other line, and in a Markdown target the nearest list line with the same parent — has its shape — the same first key too, but under `nav-config` and `pages`, where that key is the entry's title and free — and holds a tracked page's reference in the same form and place, an index page counting, compared by exact value, though `nav-test`'s token test still leaves index pages out (F4-D4, as amended) | the controller's ruling on the review's I1 and I2, and on Task 2.2's implementer's concern 3: the run could carry entries beside the page's, or name the page as a key, a link's text or in a comment, and under `profile` nothing confined it to the navigation list; and its rulings on round 1's concerns 2 and 3: an index page is compared whole, and a free first key let a `jupyter-toc` `title:` stand beside a `file:`; and its ruling C on the re-review's M3: in a flat JSON file the search passed into another array |
| F4-D4 and the plan's R8: the added lines are judged one at a time, the copy not read | in a YAML target the copy is lexed line by line by this script's own reading, its value read and that read's reasons (`block-scalar`, `unclosed-quote`, `unclosed-flow`, `continuation`), and a copy holding anywhere, before the run or after it, a line that reading cannot bound takes no write (`yaml`); besides, no construct may be open at the run, nor hold the copy's line after it, a value written on the line after its key among them; no document marker but a lone `---` as the copy's first line, spaces and a comment after it or none; the run adopts nothing — no run line opens a node for the next, and the copy's next line lies no deeper than the run's dash (F4-D4, as amended) | the review's C1: a held run split a block, plain or quoted scalar in the copy, so a string's `!!python/object/apply` became a tag MkDocs's `yaml.Loader` runs at Phase 7; the controller's ruling B on the re-review's M1: a value on the line after its key was read as structure; and its ruling on re-review 2's M1: a line the reading could not bound, after the run, hid a second `nav:` that drops the entry |
| the plan's R8, under `nav-config`: the denylist alone keeps an entry out of a configuration key | the run lies in the copy's top-level `nav:` block, the last key at column 0 above it among the copy's structural lines; and under every row, in a YAML target, a copy takes no write (`changed`) where it holds a key twice in one mapping, a second `nav:` among them — two key lines at one column under one parent, with no shallower line between them, a quoted key compared as the scalar it reads as, and any two plain keys of a typed form, a null, a boolean, a number, a date or a symbol, compared as equal whatever their values, so that `1` and `2` refuse as `1` and `1.0` do — or where it holds a key this script's reading cannot read: one holding a `\`, plain or quoted, an alias, or `<<`, plain or quoted, the plain one YAML's merge key; a key after a tag or an anchor, a `?` key and a flow collection as a key stop that reading, so take no write as `yaml` (:235); and a run whose own entry holds a key twice, or one that reading cannot read, is no entry (`yaml`) (F4-D4, as amended) | Task 2.2's implementer's concern 2, which the controller ruled stands: an entry joined `plugins:` or `extra_javascript:`; the review's C1 and N2: a `nav:` inside a quoted scalar passed, and a second `nav:` would drop the entry; and the controller's ruling on re-review 2's M1: YAML keeps the last of two equal keys, so an entry was held in a list that a second `nav:` the lexer could not read, or a visible one under a row other than `nav-config`, discards; and its rulings on re-review 3: an entry was held in a list YAML's merge key `<<` merges away or drops (M1), and in a run whose free title repeated its other key, which YAML drops (N3) |
| F4-D4: the line directly before the run may differ by a trailing comma, in any target | in a JSON target alone (F4-D4, as amended) | the review's M2: in YAML and Markdown the comma changed the previous entry and was held |
| the plan's R8: the character rules hold in a YAML target alone | every added line, in every target, is strict UTF-8 and holds no control character, `U+2028`, `U+2029`, bidirectional control, `U+061C`, `U+200E`, `U+200F`, `U+FEFF`, `U+FFFE` or `U+FFFF`, a tab refused in YAML alone; else `yaml` in a YAML target and `changed` in another (F4-D4, as amended) | the review's I3: a Markdown or JSON line not UTF-8, or holding a bidirectional control, was held |
| F4-D4: a Markdown target's copy is read as lines, every line structure | the whole file, with the run, and the copy are each a plain summary, or the write is `changed`: every line one of a few kinds with one reading — a blank line, an ATX heading at column 0, a thematic break (`---`, `***`, `___`) at column 0 never directly after a marker-less link line, a whole-line HTML comment at column 0, a setext title over `=` alone, a list line (`-`, `*` or `+`, exactly one space, then a link or a label in a closed set of characters), or a marker-less link line at column 0 after the file's start, a blank line, a heading, a break, a comment, a setext title or another such line — with no tab and no lone CR, and list indents nesting as CommonMark's do: a block's first list line at 3 columns or less, each later one at the indent of an open item on the path to the previous list line, or from that line's content column to that column plus 3. The run is one list link line and adopts no list line as its child; its sibling is the nearest list line with the same parent, before or after it, a link line of the same marker. Anything else takes no write (F4-D4, as amended) | the controller's ruling A on the re-review's I1, M2 and M7: round 2's tracker, which read fences, comments and indented code one construct at a time, missed others — a fence inside an item, HTML blocks, a lone CR, an escaped bracket, a lazy continuation line — and refused GitBook's labels with children at 4 columns. Task 2.2 measured the model on the census's 15 Markdown navigation files: 12 pass as ruled, and the comment, setext-title and empty-target kinds admit the other three, each reading as CommonMark reads it |
| the plan's *Exact copy* of F4 and F5's consent and report lines, and F4-D1's code-form line (:471): a target "gains the page's entry beside <the sibling path nav-test printed>"; a file that is no target "is a symbolic link, no regular file, above 256 KiB, or outside the repository", "is a file a build or a host reads as its configuration" or "is not YAML, JSON, TOML or Markdown"; the line for none, "No placement target: no nav: config, …, and none stands at <each table path looked for>"; F4-D4's refused write, "the writer's change is not one added entry", its six reasons in the plan's words, "and the file is restored"; and "navigation is kept in <path>, which is code this run does not edit" | a target "gains the page's entry beside one it holds for another page, such as <the sibling nav-test printed>"; a file that is no target "is a symbolic link or lies through one, is no regular file, is above 256 KiB, or is no relative path inside the repository", "is a file a build, a host or a tool may read as its configuration or manifest — a build config the profile names, or one its name, or a directory's on its path, marks as such", or "is not YAML, JSON or Markdown by its name, or is not UTF-8 text", and a sixth alternative where `nav-test` gives no answer; the line for none, "No <placement \| navigation> target: no nav: config is one, …, and none that passes stands at …", `navigation` where the unit's `linked_from` pages are its only targets; the refused write, "the writing agents' change to it is not one added entry", each reason worded for its class as `backlog-lines.py`'s usage paragraph gives it, a seventh alternative where `nav-added` gives no answer, and "so the unit ends, and <the file is restored without the page's entry \| the file is not restored: a symbolic link stands at it or on its path, something that is no regular file stands at it, or the file there has another name, a hard link, or §6.4's test for one gave no answer, so §6.4 leaves it as it stands and keeps its copy, <copy path> \| the file is not restored: the restore's cp failed — <its message> — and its copy is kept, <copy path>>; the page is in no navigation until someone adds its entry by hand", its second and third alternatives as :241 amends §6.4 and its step 5 reports a failed `cp`; and "<path> may hold the site's navigation, and is code this run does not edit — where it lists pages, add the page's entry there by hand", a `builds[]` config among the code forms it names (F4-D1, as amended) | the controller's ruling on Task 2.3's concerns 1 and 5 (2026-12-09): each verbatim line was false on a case a run meets — the writer picks the sibling, which need not be the one `nav-test` names; a link at any segment of the path; a `builds[]` config, or a file under a directory opening with `.`, that no build or host reads; TOML, narrowed out of test 3 (:232); a unit whose `linked_from` pages are placement targets; a change a `doc-fixer` made; each reason word, wider since Task 2.2's five fix rounds than the plan's words; and a VitePress or Astro config with no sidebar, or a Docusaurus config whose sidebars are autogenerated or kept in `sidebars.*` |
| FH §6.4 step 4: the files the run edited "are restored from the copy the run took before its first edit of that file for the unit, `command cp -- '<copy>' '<top>/<path>'`", the backlog among them as the bullets after it say; and step 3: each created path is moved, `command mv -- '<top>/<path>' '<dir>/<path>'` | no restore is written through a symbolic link, onto anything that is no regular file, or into a file that has another name: immediately before each restore's `cp`, `test -L` runs on each directory on that path below `<top>`, the outermost first, then each deeper one, then on `<top>/<path>` itself, first, since `test -f` follows a link, then `test -e` and `test -f` on `<top>/<path>`, then `find '<top>/<path>' -prune -links +1` on a regular file there, read so that it fails closed — exit 0 printing nothing is no other name, and anything else, `find` missing or failing among it, is read as a hard link, the report saying where the test gave no answer; where a link stands at the path or on it, something that is no regular file stands at it — a directory, a FIFO, a socket or a device — or the file there has another name, a hard link, nothing is written: the path is left as it stands, its copy kept as a copy the report names, and the report names the path as not restored, and why; a path where nothing stands is restored by the `cp`; a backlog that is, or lies through, a link, is no regular file, or has another name, is not restored; and step 3 moves no created path where a directory on its path below `<top>` is a link, tested the outermost first, leaving it where it is and naming it, and why, the link that order finds first among it, a created path that is itself a link moved as one; `/docs-verify` makes step 4's tests, in step 4's order, on the page's path immediately before each read of the page — its compare, its scratch copy, and the reader's and the walk's copies — and reads the page only where a regular file stands there with no link at it or on it: a link, or something that is no regular file, leaves the page as it stands whatever a compare would find, or, at the reader's or the walk's copy, stops the run with `DOCS_VERIFY_PAGE_CHANGED`; its report's by-hand line prints the `cp` line only where step 4's tests would let a restore through — nothing standing at the path and no directory on it a link, or a regular file with no link at it or on its path and no other name — and otherwise names what stands there, a link by the first path that order finds one at, and says to remove or replace it before the page's copy is put back by hand; its walk's record copies the backlog, and a commit's hold reads the walkthrough, only on the same tests; and `/docs-write` makes them on its page, in step 4's order and with no `find`, after every `doc-writer` and `doc-fixer` dispatch, each style check, each run of the builds and a fix by hand, a link at its path or on it, or no regular file there, ending the unit as a refused write does, and again before Phase 9's marker test; step 4's report names a link it finds, the first path that order finds one at, as step 3's does; this holds for each command that hands §6.4 its paths, `/docs-write`, `/docs-verify` and `/docs-capture` (FH §6.4, as amended) | the controller's ruling on Task 2.3's review, I2 (2026-12-09): a writing agent that replaced a placement target with a link made `nav-added` refuse the write, `link`, and §6.4's `cp` then wrote the copy's bytes through the link to wherever it pointed, inside `<top>` or outside it, the link left standing — reproduced in scratch. The defect predates Task 2.3, whose refused-write line made the restore a line of `/docs-write`'s report. The no-regular-file case is the controller's ruling on the implementer's concern 2 after that fix (2026-12-09): a target replaced by a directory made `nav-added` refuse the write, and the `cp` wrote the copy into that directory as a new file while the report said the file was restored. The hard-link case and step 3 are the controller's ruling on Task 2.3's re-review 1 (2026-12-09): a target replaced by a hard link to a file outside `<top>` passed every earlier test and the `cp` wrote into the shared file, reproduced in scratch; and step 3's `mv`, and `/docs-verify`'s compare and move of the page, went through a link on a directory of the path, taking a file outside `<top>` out of where it stood. The fail-closed `find` and the by-hand line are the controller's ruling on Task 2.3's re-review 2 (2026-12-09): a `find` that failed, or was missing, printed nothing and let the `cp` run; and `/docs-verify`'s report told the user to restore the page with a `cp` that writes through the very link §6.4 refused. The test order, the by-hand line's forms and the tests before each read are the controller's ruling on Task 2.3's re-review 3 (2026-12-09): the by-hand `cp` line was still printed where a directory stood at the page's path, and running it wrote `page.md/<n>` inside the directory, and where a hard link stood there, writing into the shared file; the link the line named was the first the test found in an order no text stated; and the compare, the scratch copy and the reader's and the walk's copies read the page with no test first, so a link was followed, and a FIFO left the run waiting for ever — as, out of the same sweep, did the walk's record's copy of the backlog and a commit's hold of the walkthrough, and `/docs-write`'s marker test of its page. The page's own test after each write and the link step 4's report names are the controller's ruling on Task 2.3's re-review 4 (2026-12-09): `/docs-write`'s page was read with no test of its kind from Phase 6 to Phase 8 — by the style check, regenerate, the builds and the review — so a writing agent could leave a link there, whose target regenerate read into `mkdocs.yml` and the build rendered from outside `<top>`, or a FIFO, on which those reads waited for ever; and step 4's report did not name the link, as step 3's and `/docs-verify`'s by-hand line do. The test before each computation of `/docs-verify`'s page blob is the controller's ruling on fix round 5's concern 2 (2026-12-09): *The page, held* computed it with `git hash-object` after each style check and run of the builds, whose commands may write the page, with no test of its kind, so a FIFO left there left the run waiting for ever. The cause and link each not-restored line names, the hold before *Show remaining violations*' copy, and the markers line an ended unit prints are the controller's ruling on Task 2.3's re-review 5 (2026-12-09): the commands' report lines printed every cause at once where FH says the report names the one that stands there, and the link; `/docs-verify` copied the page after the style check's re-run with no hold first; and `/docs-write`'s markers line had the orchestrator count markers on a page the unit had ended on reading; and, out of its check, `/docs-verify`'s report had no line naming why the backlog, or an image placed over a file, was not restored, the image's one cause false for a hard link |

Each earlier design keeps its text as history. The plan adds one dated line under each superseded decision in P, S2 and S3, pointing here, as S3's *Revision 5* records its amendment.

## Decisions

### F1. WHY-UNDO-COPY

**The problem.** `backlog-lines.py edit` can fail after it has written the backlog. In one of those cases — its undo failed on its own write, and the file still holds the edit's bytes — the caller must restore the backlog from the copy it took first. In every other case the caller must leave the backlog alone, since restoring could overwrite another writer's change. The script signals the case by exit 2 with a fixed stderr line, `WHY_UNDO` (BL:575-577). FH §6.4 step 4 quotes that line byte for byte. Three commands say the backlog's fate "turns on that line, matched whole" (DW:372, DV:77, DC:1840). Three invariants restore "on any line but the one §6.4 quotes" (DW:527, DV:1250, DC:2037). The script's docstring quotes the line too (BL:417-420). The self-test holds the copies equal (BL:4884-4900). The entry asks for a citation in place of the copy, "if a caller can match a cited text whole" (TF:285).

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

*Amended 2026-12-09 by the controller's ruling on Task 2.3's review, I2 (Departures, :241): §6.4 step 4, which this decision's restore of the backlog runs in, writes no restore through a symbolic link, nor onto anything that is no regular file: where `<top>/<path>`, or a directory on that path below `<top>`, is a link, or `<top>/<path>` stands and is no regular file — a directory, a FIFO, a socket or a device — nothing is written, the path is left as it stands, its copy is kept and named, and the report names the path as not restored, and why — the backlog among the edited paths, so an exit-5 or exit-0 restore of a backlog that is, or lies through, a link, or is no regular file, is not made either.*

*Amended 2026-12-09 again, by the controller's rulings on the implementer's concern 2 and on Task 2.3's re-review 1 (Departures, :241): §6.4 step 4 also writes nothing where something that is no regular file stands at the path — a directory, a FIFO, a socket or a device — or where the file there has another name, a hard link, `find '<top>/<path>' -prune -links +1` printing it, each with the same outcome as a link; and step 3 moves no created path where a directory on its path below `<top>` is a symbolic link, leaving it where it is and naming it, and why. The backlog this decision restores is among the paths both hold to.*

*Amended 2026-12-09 a third time, by the controller's ruling on Task 2.3's re-review 2 (Departures, :241): §6.4 step 4's `find` fails closed — anything but exit 0 printing nothing, `find` missing or failing among it, is read as a hard link, nothing written, and the report says the test gave no answer — so this decision's restore of the backlog is not made on a test that did not answer either.*

*Amended 2026-12-09 a fourth time, by the controller's ruling on Task 2.3's re-review 3 (Departures, :241): §6.4 steps 3 and 4 test each directory on a path below `<top>` the outermost first, then each deeper one, then, in step 4, the path itself; and where `/docs-verify`'s walk's record takes the backlog's copy, the copy that a later exit 5 restores from, it reads the backlog only where a regular file stands at its path with no symbolic link at it or on it, and otherwise takes neither the copy nor the edit, and commits nothing.*

*Amended 2026-12-09 a fifth time, by the controller's ruling on Task 2.3's re-review 4 (Departures, :241): where §6.4 step 4 leaves a path unrestored because a symbolic link stands at it or on its path — the backlog this decision restores among such paths — its report names the link, the first path that order finds one at, as step 3's does.*

*Amended 2026-12-09 a sixth time, by the controller's rulings on fix round 5's concern 2 and on Task 2.3's re-review 5 and its check (Departures, :241): where §6.4 step 4 leaves a path unrestored — the backlog this decision restores among them — each command's report line names the one cause that stands there, and the link, never every cause at once; `/docs-verify`'s report gains that line for the backlog and for an image placed over a file; and `/docs-verify` computes its page's blob only after the tests §6.4 step 4 makes, in its order.*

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

**F2-D1. One capped fetch before the base read (MD1).** BR §4, *The base*, gains one step, made once per run by every backlog run whose base read leads to a consent, after `<base>` resolves and before the first `moved` call. BR §4's first sentence, that the base's name is resolved by a chain that "reads only" (BR:95), stays true and stays: the name is resolved before the fetch. The fetch is its own sentence after it:

1. **Is there an `origin`?** The run tests whether `git -C '<top>' remote` lists a line that is exactly `origin`, printing nothing of what it lists, since a remote's name can be a URL (Departures). None: nothing is fetched, and the consent says the repository has no `origin`.
2. **The fetch**, under BRUN's cap, with the Bash tool's timeout at 65000 ms or more: `GIT_TERMINAL_PROMPT=0 python3 '<plugin root>/scripts/bounded.py' 60 git -C '<top>' fetch --quiet --no-tags --no-recurse-submodules origin >/dev/null 2>&1; printf 'fetch exit %s\n' "$?"` — `<plugin root>` as BR:19 says a BR program writes it, and the command its own value. Its output is discarded, as FH §3's rule discards the output of every fetch, pull and push, since git can print a credential that `origin`'s URL carries (FH:80). The run reads the printed exit alone, as FH:164 reads the pull's.
3. **Exit 0**: the consent says the run fetched `origin`. **Any other exit**, 124 (the cap) among them: the run goes on, and the consent says the fetch failed and some or all of the refs are as last fetched (Departures). No age is given: a failed fetch rewrites `FETCH_HEAD` too, and a linked worktree keeps its own, so its time says nothing true.

The fetch reaches the network before the consent. Beyond the object store it writes the refs the clone's `remote.origin.fetch` names — `refs/remotes/origin/*`, as `git clone` sets it — with their reflogs, deleting each whose branch `origin` no longer has where the person's `fetch.prune` or `remote.origin.prune` says so, and `FETCH_HEAD`. Under that refspec it touches no branch, no tag, no index and no working tree: with the settings the Departures rows add, it never creates or moves `refs/remotes/origin/HEAD`, and fetches and deletes no tag. It fetches no deeper history, so a shallow clone stays shallow; F2-D2 covers it. FH §6.2's pull already reaches `origin` on every run that cuts.

*Amended 2026-12-06 by the controller's rulings on Task 1.3's review and on Task 1.5's review (Departures, :208 to :213): the fetch, and step 4's call, run with `GIT_ASKPASS=` and `SSH_ASKPASS_REQUIRE=never` beside `GIT_TERMINAL_PROMPT=0`, and with `-c credential.interactive=false` and `-c remote.origin.followRemoteHEAD=never`, and the fetch with `--no-prune-tags`, so that git, and an ssh of OpenSSH 8.4 or newer, ask nothing and the fetch writes no `origin/HEAD` and no tag; the origin test prints nothing; and in a partial clone (`remote.origin.promisor` true), after any fetch but one the cap ended, the run has git fetch the backlog at `origin/<base>`'s tip, at the local `<base>`'s tip and at each merge base of HEAD with either, in one `cat-file --batch-check` under one 60-second cap, run without `GIT_NO_LAZY_FETCH`, its output discarded and its exit printed (BR §4 step 4), since `moved` fetches no object and would otherwise read the base `why: git`. A call that fails leaves that, a residual (Residuals).*

**Not fetched:** a run that stops before any consent. DV Phase 1 test 1's *missing clause* (DV:154) runs `moved` to explain a stop, with no consent to report a fetch in; it makes no fetch, and its line says the refs are as last fetched.

*Amended 2026-12-06 by Task 1.5's re-review: what has no fetch before it is a `moved` call made only to explain a stop, with no consent after it, as BR §4's* Not fetched *says. A run that stops at `_BASE_UNREADABLE` or `_BASE_MOVED` has made its fetch, before its base read.*

**BRUN's consumer list** (BRUN:5) names the capped fetches of each command and reference that makes one. It gains `docs-workflows:backlog-run` §4's fetch, a one-name truth edit to `workflows-core` in batch 1.

*Amended 2026-12-08 by the final review of batch 1, M4 and M1 (Departures, :218 and :220): `workflows-core`'s share in batch 1 is BRUN's consumer list and `session-hygiene` §7, a truth edit outside GIT-G1's files, named in the pull request; and the origin test keeps `git remote`'s exit apart from `grep`'s, printing `origin test 0`, `origin test 1` or `origin test unanswered`, a test that did not answer being read as a fetch that failed, never as no `origin`.*

**F2-D2. Where no merge base can be read, the lifecycle order decides.** Where the base's own backlog was read and holds the unit, and no merge base's backlog could be read, `moved` compares the two statuses by the order of BF §3's forward edges: `missing`, `captured`, `drafted`, `verified`, `published` (BF:106-117). No shipped command moves a unit backward along that order; only a hand edit does (BF:119).

This departs from B46's rule that an unreadable base is "never compared with the working backlog alone" (BL:52-54). B46 rejected a comparison of statuses alone because it passed over a unit the working branch had moved itself (TF:291). The order avoids that: a unit this branch moved forward has a working status later than the base's, which the order reads as "this branch moved it", never as the base's move.

- **A base status later in the order than the working status** means the base moved the unit after the working branch left it. `moved` names that base in a new member, `base.presumed: {<id>: [<base>…]}`.
- **A base status outside the five** — `stale`, or a value this release does not know — names the base in `base.presumed` too. BF:104's rule is that a reader leaves a unit at a status it does not know alone; here that means not working it.
- **A base status equal to the working one, or earlier**, leaves that unit untold, as today. For `/docs-verify` on the branch that drafted the unit, this is the ordinary case: the base still holds it `missing`, and the run goes on. Where both moved it — the base `missing → captured`, this branch `missing → drafted` — the base reads as earlier and the unit goes untold. That residual is named in *Residuals*.

`moved` also gives each unreadable base its cause, in a new member, `base.why: {<base>: "merge-base" | "backlog" | "git"}`: no merge base, or a merge base's backlog unreadable; the base's own backlog unreadable; git failing, timing out, or the whole-call budget spent (F2-D5). A base for which every `--id` was presumed is no longer listed in `base.unreadable`.

**The base's own backlog is read to the working backlog's cap.** Today the base's backlog is read as a kept ref's is (BL:52, :69), within `REF_CAP`, 1 MiB (BL:465), while the working backlog may reach `SHAPE_CAP`, 8 MiB (BL:464). A backlog between the two would make the base unreadable on every run, and MD2's stop permanent. A merge base's backlog between the two would likewise be unreadable whenever a status differs, so B46's measured rule would never apply and every such read would fall to the lifecycle order. These are a few reads, not twenty, so `moved` reads to `SHAPE_CAP` the base's and the local `<base>`'s own backlog, and the backlog at each merge base of HEAD with either. Every other ref, and the per-ref merge base `--own-moves` reads (BL:73-77), keeps `REF_CAP`.

Each caller acts on the members:

- **`--next` and `--batch`** pass a presumed unit over. Its reason: "<base> holds <id> at <status>, later in the lifecycle than this branch's <status>, and no merge base can be read here — a shallow clone, an orphan branch, or an unreadable backlog — so the run takes it that <base> moved it."
- **`--next` and `--batch` stop (MD2)** where a base's `why` is `backlog` or `git`: `<RUN>_BASE_UNREADABLE: <base>'s backlog <could not be read | could not be read: git failed, or the read ran out of time> — mend it, or name the unit: /<command> <unit-id>.` A read that cannot run never lets the run choose, as DW:141 already holds for the unmerged-branch read.
- **A `<unit-id>` run** stops on a presumed unit before its consent, with the command's `_BASE_MOVED` line in a presumed form. That form names both remedies: merge `<base>` into the branch, which gives the read a merge base; or, in a shallow clone, deepen it — `git fetch --unshallow origin` — and run again. It adds that where this branch set the unit back by hand, the same merge carries the branch's own status and lets the read tell.
- **A `<unit-id>` run** whose base's `why` is `backlog` or `git` goes on, as today. The person named the unit. The consent and FH §6.2's question say which case remains.

*Amended 2026-12-08 by the final review of batch 1, M4 (Departures, :217), recording Task 1.6's review, I2: the presumed form names one remedy, by its cause — merge `<base>` in where the two share history, deepen a shallow clone, or start a branch afresh from `<base>` where they share none — the cause read by `git merge-base HEAD '<base ref>'` and `git rev-parse --is-shallow-repository`, two calls that reach no remote; the merge remedy is false on an orphan branch and in a shallow clone.*

**F2-D3. A move the local `<base>` alone holds, and origin dropped.** Before `moved` reads the local `<base>`, it tests whether `origin/<base>` once held the local `<base>`'s tip and holds it no longer. It reads `git reflog show --format=%H refs/remotes/origin/<base>`, its 100 newest entries, and runs `git merge-base --is-ancestor <local tip> <entry>` on each until one exits 0. Where one does, and the local tip is no ancestor of `origin/<base>` now, a force-push dropped the local `<base>`'s extra commits upstream. `moved` then does not read the local `<base>` as a base, as it already does not read one that is an ancestor of `origin/<base>` (BL:56-57). It lists it in a new member, `base.dropped: [<base>]`, which the consent and the report name. No reflog, an expired one, or no entry that holds the tip leaves the read as today.

*Amended 2026-12-08 by the final review of batch 1, M4 (Departures, :219), recording Task 1.3's review, I1: the reflog is read with `--no-show-signature` and a closing `--`, `git reflog show --no-show-signature --format=%H -n 100 refs/remotes/origin/<base> --`, so that no `gpg.program` runs and no work-tree path makes the ref ambiguous.*

This needs F2-D1: only a fetch moves `origin/<base>` past the dropped tip.

**What cannot be closed** is made observable. A branch merged into the local `<base>` alone, whose pull request was then closed, was never on `origin`. Nothing either history holds tells it from unpushed work. So where the local `<base>` alone names a move, the `_BASE_MOVED` stop and the pass-over reason say so and give both remedies: "moved on your local <base> alone, which origin/<base> does not hold: if that move is wanted, push <base>; if not, reset <base> to origin/<base> — git -C '<top>' branch -f <base> origin/<base>, from a branch other than <base> — and run again."

**F2-D4. The adopt question says what it knows.** FH §6.2 step 1, where a base is still listed unreadable, names its cause from `base.why`, and keeps recommending neither answer: whether to continue is the person's call, as FH:161 reasons. FH:161 has two sites. Its first clause, "as last fetched, for nothing here fetches", is replaced whole by "as this run fetched it, or, where its fetch failed, as last fetched". Its later "as last fetched" takes the same words. FH:151's account of what a backlog run's finish reads stays, and gains one sentence naming BR §4's fetch.

*Amended 2026-12-06 by Task 1.5's review (Departures, :212 and :213): FH:161 says a fetch that failed leaves some or all of the refs as last fetched, since one that exits 1 on one ref has updated the others; and FH:151's sentence says a backlog run fetches `origin` where `backlog-run.md` §4 says it does.*

**F2-D5. A whole-call budget for `moved`.** Each git call already takes BL's 30-second timeout (BL:468), but the calls add up: the status read examines up to 60 refs, several calls each, and F2-D3 adds up to 100. So `moved` holds a whole-call budget of 240 seconds, checked before each git call. Past it, it makes no further call. Each ref not yet read is counted, never named: in `more`, for the status read, and in `records.unread`, for the records read, its records unknown, never none. A base not yet decided takes `why: "git"`. It exits 0 with what it has. F3-D1's records budget sits inside it. Each caller runs `moved` with the Bash tool's timeout at 300000 ms.

**What changes.**

- **BR §4**: the fetch step, and what the consent says of it; BR:95's sentence kept.
- **BL** `moved`: `base.presumed`, `base.why`, `base.dropped`; the base read to `SHAPE_CAP`; the reflog test; the whole-call budget; the docstring's *A limit:* sentence (BL:58-60) rewritten to the case that stays; the self-test's literal of `moved`'s output, which now holds the three members, empty where they name nothing; a case for each rule.
- **FH §6.2** (:151, :161): F2-D4.
- **DW** Phase 1: the `<unit-id>` base read (:131-136), the `--next` and `--batch` read (:141), the consent (:174), the new stop, the presumed and local-only forms of `DOCS_WRITE_BASE_MOVED`, the Bash timeout.
- **DV** Phase 1 (:154's missing clause, :179, :186-196) and **DC** Phase 1 (:163-165, :178-190): the same, with their own stop codes.
- **BRUN**:5 (`workflows-core`): the consumer list; and **`session-hygiene` §7** (`workflows-core`), with its generated part: BR §4's `cat-file --batch-check` among the calls whose git output is read redacted or not at all, and BR §4's origin test among the tests for an `origin` that print none of git's output (Departures, :218 and :220).
- The three commands' docs pages: their account of the base read, and *Limits*.

**What stays.** `moved`'s rule wherever a merge base can be read, which B46 and B48 measured (TF:291). The unmerged-ref status read and its caps. `--own-moves`. The cut path and its pull.

**Risks.**

- **The fetch's time and its failure.** Its cap bounds it; its failure costs only the warning the run gives today.
- **A false presumption.** Where this branch set a unit back by hand, the run passes it over or stops. The stop names the one merge that settles it.
- **MD2's stop** halts every `--next` on every branch while the base's backlog is out of shape, until someone mends it. A `<unit-id>` run still works. Reading the base to `SHAPE_CAP` keeps a large but valid backlog from causing it.
- **DOC-D-G2's new edges.** `/docs-drift` adds `published → stale → drafted`, which moves a unit back along the order. DOC-D-G2's design must re-read F2-D2 when it adds them. The feature-gaps DOC-D-G2 heading names this (*The to-fix updates*).

**What a reviewer should test**, on throwaway repositories, as B46 and B48 did:

- A shallow clone whose base drafted a unit: `--next` passes it over as presumed, and a `<unit-id>` run stops with the presumed line.
- An orphan branch, the same.
- The base at `missing`, the working branch at `drafted`: `/docs-verify` goes on.
- The base at `stale`: presumed.
- The base's backlog out of shape: `--next` stops with `_BASE_UNREADABLE`; a `<unit-id>` run goes on, the question naming the cause.
- The base's backlog at 2 MiB and in shape: read, not unreadable.
- `origin/<base>` force-pushed without a move the local `<base>` holds: the local `<base>` is not read, and `base.dropped` names it.
- An unpushed local move: named, with both remedies.
- A fetch that fails, `origin` pointing at a path that does not exist: the consent says the refs are as last fetched.
- A repository with no `origin`: nothing fetched, and said.
- A base move pushed after the last fetch: seen after the run's fetch.
- A `moved` whose budget runs out, forced by a tiny budget in the self-test: exit 0, the unread refs counted in `more` and `records.unread`, none named.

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

**F3-D1. Every ref is read for records, within a cap and a budget.** `moved --records` reads the record path on each ref under `refs/heads` and `refs/remotes/origin` past its drops, newest first, not only the first 60. It stops at whichever comes first: 2,000 refs read, or 20 seconds of wall-clock time spent on the records read, inside F2-D5's whole-call budget. Each ref it did not read is counted in a new member, `records.unread: <n>`, and a caller names that count at the consent as refs whose records are unknown, never as none, as BL:104 already holds for an unreadable ref. The status read keeps its caps, 60 examined and 20 kept (BL:466-467), since it reads and parses a blob per ref.

*Amended 2026-12-06 by the fix batch's Departures rows (:203–:207): the other worktrees take at most the first half of the 20 seconds, so that the refs always have the rest, and each call's timeout is cut to what is left of the budgets (:207).* *Amended 2026-12-07 by the Departures row :216, after Task 1.7's review and its re-review: a ref whose entry at a unit's record path has the mode and object id of a base member's entry there, or of HEAD's own committed entry, holds the base's record, or this branch's, unchanged, and is left out for that unit wherever a base member's records, or HEAD's, were read.*

**The read stays one `git ls-tree` per ref**, as today (BL:98-104), never reading an object's content. A batched `git cat-file --batch-check` over `<oid>:<path>` was measured and rejected for this read in S3's R11a (S3:534): on git 2.56.1 it answers `missing` for a record whose blob a blobless clone lacks, which BL:89-91 says must still count. The plan's first task measures the per-ref read on a repository of 1,000 refs.

**F3-D2. A ref outside the branch class is read and counted.** Its record is read as any ref's is, and its name is never printed. Its `ahead` is computed as any ref's is, `git merge-base --is-ancestor <oid> HEAD` by its object id, which needs no name. A new member, `records.outside_class: {<id>: [{"ahead": <bool>}…]}`, gives one entry per such ref. Callers treat each entry as an unmerged ref's record, by the rules they already apply to `ahead` (DC:173, :183; DW:141): `--next`, in `/docs-capture` and `/docs-write`, passes the unit over where any entry is `ahead: true`, its reason giving the count; a `<unit-id>` consent names the count of such refs, as refs whose names the run does not print. A forged ref can only make a run pass a unit over or raise a warning, as DW:141 says of named refs.

*Amended 2026-12-08 by the Departures row :216, after Task 1.7's review and its re-review: a ref outside the class whose entry at a unit's record path has the mode and object id of a read base member's entry there, or of HEAD's own committed entry, holds the base's record, or this branch's, unchanged, and is left out of `records.outside_class` for that unit, as a ref in the class is left out of `records.refs`.*

**F3-D3. Other worktrees on this machine.** A record committed on another worktree's branch is on a ref, so F3-D1 reads it. What a ref cannot show is a record that worktree holds uncommitted, or one committed on a detached HEAD there. So `moved --records` lists `git worktree list --porcelain -z`. For each worktree but the one `--repo` names, not marked `prunable`, it holds the path to the absolute-path class, then asks git, under BL's per-call timeout and within F3-D1's budget: `git -c core.fsmonitor=false -C '<worktree>' status --porcelain -z --untracked-files=all -- ':(literal).dev-workflows/records/<id>.yml'`, and `git -C '<worktree>' symbolic-ref -q HEAD`. A worktree counts for the unit where the status prints anything — the record untracked or modified there — or where HEAD is detached and the record path exists in its HEAD's tree. A worktree whose record is committed on its branch, and unchanged, does not count: that is the ordinary layout, where every worktree holds the merged record a branch resumes (DC:184).

A new member, `records.worktrees: {<id>: [<path>…]}`, names each worktree that counts. One git cannot answer for, within its timeout or the budget, is listed in `records.unreadable_worktrees`. Where `git worktree list -z` is not supported (git before 2.36), the read is skipped, and the consent says that records in other worktrees are unknown. Callers treat a counted worktree as an unmerged ref with `ahead: true`: `--next` passes the unit over; a `<unit-id>` consent names the worktree's path, as data, recommending nothing, as DC:173 does for a ref.

*Amended 2026-12-06 by the fix batch's Departures rows (:203–:207): a detached HEAD is read as a ref is, its merged test first (:203); the status adds `--ignored=traditional` (:204) and runs no filter driver, a listing of the drivers made first, with `--ignore-submodules=dirty` (:205); a worktree is asked its common and git directories before anything else, `--repo`'s own skipped by its git directory and another repository's unreadable (:206); and the worktree read takes at most the first half of F3-D1's budget (:207).* *Amended 2026-12-07 by the Departures row :216, after Task 1.7's review and its re-review: an unmerged detached HEAD whose entry at a unit's record path is a base member's, or that of the HEAD `--repo` names, its mode and object id the same, does not count for that unit by its committed tree; its uncommitted status still counts.*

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

**What stays.** What a record is, and that it changes no status (S3-D9). The `ahead` rule. The status read's caps. The per-ref `ls-tree`. DC's resume. `/docs-verify`, which reads no record (EC:137).

**Risks.** A repository with thousands of refs reaches the cap or the budget, and the consent names the refs left unread. A worktree on a disk that is not mounted takes BL's per-call timeout once and is listed unreadable, never read as holding none.

**What a reviewer should test.**

- A record on the 61st newest ref: seen.
- Two thousand and one refs: one counted in `records.unread` and named at the consent.
- A record on a ref whose name is outside the class: counted, its `ahead` computed, and the unit passed over.
- A record whose blob a blobless clone lacks, on the 100th ref: counted.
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
| MkDocs with literate-nav; mdBook; GitBook | `SUMMARY.md` at the content root | a Markdown list of links | the page's path relative to the file's directory, with or without a leading `./` |
| Jekyll, with a data navigation | `_data/navigation.yml` beside the site's build config | YAML list | the page's permalink, `/<path without extension>/` |
| Docusaurus, with JSON sidebars | `sidebars.json` beside the site's build config | JSON | the page's doc id, its path from the content root without extension |

"Beside the site's build config" means in the directory that holds the build config a `builds[]` entry names, or in `<top>` where the profile records none.

**Navigation kept in code is never edited.** Where the run finds `sidebars.js`, `sidebars.ts`, `.vitepress/config.*`, `docusaurus.config.*` or `astro.config.*` beside the build config, it names the file in the consent and the report: "<path> may hold the site's navigation, and is code this run does not edit — where it lists pages, add the page's entry there by hand."

*Amended 2026-12-08 by Task 2.1's measurement and the controller's ruling on it (Departures, :222 to :226): every candidate row ships, and a fifth joins. The table, each row named by its row name, which is `nav-test`'s and `nav-added`'s `--row`:*

| Row | Generator | Path | Form | A sibling's reference, as the file holds it |
|---|---|---|---|---|
| `pages` | MkDocs with awesome-pages (v2, `.pages`) or awesome-nav (v3, `.nav.yml`) | `.pages` or `.nav.yml` in the new page's directory | YAML, a `nav:` list | the page's path relative to the file's directory, a bare file name for a page beside it |
| `summary` | MkDocs with literate-nav; mdBook; GitBook | `SUMMARY.md` at the content root | a Markdown list of links; GitBook's link-less group labels and `#` headings are lines holding no reference | the page's path relative to the file's directory |
| `jekyll-data` | Jekyll, with a data navigation | `_data/navigation.yml` beside the site's build config | YAML list | `/<path without extension>/` or `/<path without extension>.html`, the path from the content root |
| `sidebars-json` | Docusaurus v1, with JSON sidebars | `website/sidebars.json` from `<top>` | JSON | the page's doc id, its path from the content root without extension |
| `jupyter-toc` | Jupyter Book v1; Sphinx with sphinx-external-toc | `_toc.yml` at the content root | YAML, `file:` entries under `chapters:`, `sections:` or `parts:` | the page's path relative to the file's directory |

*A form that is a path — `pages`', `summary`'s and `jupyter-toc`'s, and `nav-config`'s own (R8) — is tried with and without the page's extension and with and without a leading `./` (F4-D3 test 4); a permalink and a doc id are tried as the table gives them. "Beside the site's build config" now places `jekyll-data` alone, and the code forms. `profile` and `nav-config` take every row's forms together (R9), which `jupyter-toc` widens by none, its form being `summary`'s.*

*Amended 2026-12-09 by the controller's ruling on Task 2.3's concerns 1 and 5 (Departures, :240): the consent's and the report's placement lines are those DW Phase 2's *The placement lines* gives, not the plan's *Exact copy*; and the code-form line above, which said navigation is kept in the file, says the file may hold it, a `builds[]` config among the code forms it names.*

**F4-D2. The measurement, first, and one list.** The entry asks to measure "over the repositories that meet the case" (TF:269). The plan's first task of batch 2 makes it.

- **The sampling rule, fixed before any repository is read.** For each of MkDocs without a `nav:` key, mdBook, GitBook, Docusaurus, Jekyll, Hugo, VitePress and Sphinx: a public code search for the generator's own config file name, sorted by stars; the first three results whose repository holds a documentation site that `/docs-init` did not scaffold and, for MkDocs, whose config holds no `nav:` key. 24 repositories. A result skipped is recorded with why.
- **What is recorded, per repository.** Where its navigation lives: a data file, a Markdown list, code, page frontmatter, or the directory listing. The file's path. What F4-D3's sibling test prints on it for three of its pages. Whether an entry copied from a sibling's form, for a new page, builds.
- **What decides a row.** A row ships only where, on at least one sampled repository: the form is data or a Markdown list; the generator's documentation fixes the path; the sibling test finds a sibling; and the copied entry builds. A candidate failing one stays out. A form the sample shows that meets all four joins.
- **One list.** KD §1's *family's own paths* are "stated here once and cited everywhere else" (KD:36-63); they already name `**/.pages`, `**/SUMMARY.md` and the code forms. F4-D1's table cites that list, and each row it ships is added there where missing — `**/_data/navigation.yml` and `**/sidebars.json` are — so that `/document`'s and `/release-notes`' commit scan reads a commit touching such a file as documentation, as it reads the rest. That widens those commands' commit scan by those globs; the sweep names it.
- **The record.** The plan's progress file and the batch's commit message, as B46 recorded its measurement.

*Amended 2026-12-08 by Task 2.1's measurement and the controller's ruling on it (Departures, :221). The census held 21 repositories, not 24: GitHub's code search returned no exact `_config.yml` among its 100 results, so Jekyll's three are none, and its evidence comes from its row's own search. Each candidate row met all four conditions on at least one candidate — `pages` on 3 of 3, `summary` on 3 of 3, `jekyll-data` on 1, the one file of the 30 at its path whose entries its form finds, and `sidebars-json` on 2 of 3 — and the census's `_toc.yml` met them on 3 of 3, so it joins as `jupyter-toc`. The fourth condition was R10's: a safe parse, and `nav-added`'s rules applied by hand, never a build. Three follow-ups were then read under the same rules: `.nav.yml` met all four on 3 of 3; `website/sidebars.json` on 3 of 3, reaching 73 of the 98 `sidebars.json` results; and `jekyll-data`'s `.html` form took its reach from 1 file of the 30 to 3. So the "only `SUMMARY.md`" and "no row" outcomes do not apply, and NO-PLACEMENT-TARGET leaves TF at release, not narrowed, its residuals named in Residuals. Each row that ships is added to KD §1 where missing, as the list rule above says: `**/.nav.yml` and `**/_toc.yml` join `**/_data/navigation.yml` and `**/sidebars.json` there.*

**F4-D3. What a navigation file must pass**, whether `documentation_paths` names it (F5-D1) or a row of F4-D1's table does. Each test fails closed; a file failing one is named in the consent with the test it failed.

1. **Class and place.** The path passes `rel-path`, and the containment test inside `<top>` (BR §3). It is no symbolic link, and a regular file of at most 256 KiB.
2. **Not executed.** It is none of: a `builds[]` entry's config; a file a build or a host reads as its configuration or manifest, at any depth — `mkdocs*.yml`, `docusaurus.config.*`, `_config.yml`, `book.toml`, `hugo.*`, `config.toml`, `config.yaml`, `conf.py`, `package.json`, `pyproject.toml`, `Cargo.toml`, `composer.json`, `deno.json`, `netlify.toml`, `vercel.json`, `amplify.yml`, `buildspec.yml`, `azure-pipelines.yml`, `bitbucket-pipelines.yml` and `readthedocs.yml`; and no path with a segment opening with `.` but the file name `.pages`. So no CI workflow, `.vitepress/` or `.github/` file can be a target.
3. **Its form.** Its extension is `.yml`, `.yaml`, `.json`, `.toml` or `.md`.
4. **The sibling test.** A program finds, as a whole token, the reference of at least one page git tracks under the new page's content root. For a row of F4-D1's table, the forms are that row's last column. For a file `documentation_paths` names, which has no row, they are every row's forms together. Each path form is tried with and without its extension, and with and without a leading `./`. A whole token is bounded on each side by the start or end of the line, whitespace, a quote, `(`, `)`, `[`, `]`, `{`, `}`, `,` or `:`. A page whose name without extension is `index` or `README` is never a sibling, since such a name matches almost any file.
5. **The unit's visibility (MD3).** For an internal unit, a navigation file is a target only where it lies under the content root's `internal/` tree. A file outside it would list an internal page in the public site's navigation, as DW:172 keeps internal entries off a public config.

*Amended 2026-12-08 by the controller's ruling on Task 2.1's measurement, and its carries to Task 2.2 (Departures, :227 to :229). Test 2: no path with a segment opening with `.` but a file name of exactly `.pages` or `.nav.yml`. Test 3: its extension is `.yml`, `.yaml`, `.json`, `.toml` or `.md`, or its file name is `.pages`, which has no extension and is read as YAML. Test 4: a page whose name without extension is `index`, `README` or Hugo's `_index` is never a sibling; and a token ends at the form's own delimiter: the reference is found whole, so a space inside a link's parentheses or a quoted scalar is part of it — `[Start](Getting started.md)` holds `Getting started.md` — and never a boundary.*

*Amended 2026-12-08 again, by Task 2.2's implementation and its review, as the controller ruled on them (Departures, :231 to :233). Test 2: each name of its list matches in any case and with any extension, and `_quarto`, `myst`, `_metadata` and `antora-playbook` join the list. Test 3: `.toml` is narrowed out, so a TOML file gives `form` (Residuals). Test 4: a token holding a space is found between its form's own delimiters alone, a link's parentheses or a quoted scalar's quotes, so `(a b c.md)` and `"Read the a b c.md notes"` hold no `b c.md`.*

*Amended 2026-12-10 by the controller's ruling on Task 2.6's review, I1. Test 2's list gains the CI and host configurations whose names open with no dot — `appveyor`, `cloudbuild`, `bitrise`, `codemagic`, `wercker`, `circle`, `codeship-services`, `codeship-steps`, `render`, `heroku`, `railway`, `firebase`, `now`, `app`, `docker-compose`, `compose`, `serverless` and `skaffold` — each matched as the others are, in any case, whole or followed by a dot; one whose name opens with a dot, or that lies under a dot directory, the dot rule already refuses. Its closing sentence, "So no CI workflow, `.vitepress/` or `.github/` file can be a target", holds by class and not of every CI file, since no list is complete: no file under `.github/` or `.vitepress/`, and no file whose name is on the list, can be a target. `backlog-lines.py`'s docstring states the list, and `/docs-write` Phase 2 step 3 cites it. Failing closed is the safer direction: a file the list refuses costs a hand-added entry. No Departures row: the test's rule is unchanged, and its list refuses more.*

**F4-D4. A placement target that is no page takes only added lines (MD3).** Today the writing agents' third reach test holds each placement target's frontmatter byte for byte (DW:248-259). For a page that stands. For a `nav:` config or a navigation file it tests almost nothing, since such a file rarely opens with `---`. So every placement target that is not a `linked_from` page — an existing `nav:` config, and a navigation file wherever it lies, under a content root included — takes a program in place of the frontmatter test. It exits 0 only where:

- every line of the copy stands in the file, in order and unchanged;
- the added lines form one run of at most 20 lines, which is exactly one entry of the row's form: in a YAML target one list item, its further lines at its key's column; in Markdown one link line; in JSON one string-literal line;
- the entry holds the new page's reference as a value, never as a key, a link's text or in a comment, equal to a form F4-D3's sibling test accepts for that file;
- the entry lies inside the list of a sibling's entry: the nearest entry at its indent, before or after it with no shallower line between, has its shape, its first key the same but under `nav-config` and `pages`, where it is the entry's title, and holds a tracked page's reference in the same form and place; in a JSON target that sibling is the line directly before or after it, blank lines passed over;
- in a YAML target, under every row, it changes how no line of the copy parses: the copy, lexed line by line by this script's own reading, holds nowhere a line that reading cannot bound, a document marker but a lone `---` as its first line among them, nor a key twice in one mapping, nor a key that reading cannot read, the merge key `<<` among them, and has no construct open at the run; no line of the run opens a node for the next, the run holds no key twice, nor one that reading cannot read, and the copy's next line lies no deeper than the run's dash; under `nav-config`, the run lies in the copy's top-level `nav:` block;
- in a Markdown target, the whole file with the run, and the copy, is a plain summary, every line of a few kinds with one reading and its list indents nesting as CommonMark's do; anything else takes no write;
- every added line is strict UTF-8 and holds no control or bidirectional character;
- and nothing else changed, but that in a JSON target the line directly before the run may differ from the copy's line by a trailing comma alone, since a JSON list needs one.

Any other change is a refused write: a unit-level end, the file restored (FH §6.4). This binds existing `nav:` config targets too: an `mkdocs.yml` is also where a build's hooks are named, so an unbounded edit there is executed at Phase 7. The cost, accepted with MD3: an edit that must restructure a line — a scalar entry turned into a nested list, an empty `[]` filled — ends the unit, and the page's entry is added by hand.

*Amended 2026-12-08 by the controller's ruling on Task 2.1's measurement (Departures, :230): the plan's R8 allowlist — each added line a list item opening `- `, or a continuation line deeper than its item's `- ` in the form `<key>: <scalar>`, and no `!`, `&` or `*` outside a quoted scalar — applies in a `.pages` file and a `.nav.yml` as in a `.yml` or `.yaml` one, and so in `_toc.yml` by its own `.yml`: a tag added to a `.pages` entry is refused, `yaml`, as one added to a `.yml` file is.*

*Amended 2026-12-08 by Task 2.2's implementation and its review, as the controller ruled on them (Departures, :234 to :238): the bullets above say what now holds. They said that the added lines form one run of at most 20 lines, which holds the page's reference as a whole token, and that the line before the run may gain a comma in any target. The run is now exactly one entry of the row's form, its reference a value, inside the list of a sibling's entry; in a YAML target the copy is lexed as YAML reads it, by `backlog-lines.py`'s own value read, so that the run splits no block, plain or quoted scalar and adopts no line, and under `nav-config` the run lies in the one top-level `nav:` block; every added line is held to the character rules; and the comma is a JSON target's alone. `nav-added` keeps its reason words: `changed` where the entry lands outside the `nav:` block or beside no sibling, and, in a Markdown or JSON target, where its line is not one entry; `yaml` where a YAML run is not one entry or the copy around it would parse otherwise; `reference` where no value is the page's.*

*Amended 2026-12-08 again, by the controller's rulings on Task 2.2's round-1 concerns (Departures, :234, :235 and :239): the first key of an entry is free only under `nav-config` and `pages`, where it is the entry's title, and under every other row, `profile` included, must equal the sibling's; an index page counts as `nav-added`'s sibling, compared by exact value; the one document marker a YAML copy may hold is a lone `---` as its first line, spaces and a comment after it or none, so `--- |` or `--- >-` there is `yaml`; and round 2 read a Markdown target's copy for fenced code blocks, HTML comments and indented code, a reading the next dated line replaces.*

*Amended 2026-12-08 a third time, by the controller's rulings on Task 2.2's re-review (Departures, :234, :235 and :239): a Markdown target takes a write only where the whole file with the run, and the copy, is a plain summary, every line of a few kinds with one reading and its list indents nesting as CommonMark's do; anything else takes no write, `changed`, and no tracker of fences, comments or indented code remains. A YAML copy is lexed line by line by `backlog-lines.py`'s own reading, which is what the lines above mean by "lexed as YAML reads it": a value written on the line after its key is that key's, its lines inside it; anything the reading could not bound left the rest of the copy unwritable, and under `nav-config` a column-0 key that was quoted or held a `\` took no write, `changed`, two rules the next dated line replaces; and a document marker but the lone first-line `---` is `yaml` under every row, tested before the `nav:` position. A JSON run's sibling is the line directly before or after it, blank lines passed over and no other line. Each target's reading of the copy is made once, so every target is linear.*

*Amended 2026-12-09 by the controller's ruling on Task 2.2's re-review 2, M1, and its rulings on re-review 3 (Departures, :235 and :236): YAML keeps the last of two equal keys, so an entry written into the list under the first is dropped, and `nav-added` held such an entry where the second key was a `nav:` the lexer could not read, or a visible one under a row other than `nav-config`. Under every row, in a YAML target, a copy holding a key twice in one mapping — two key lines at one column under one parent, with no shallower line between them, a quoted key compared as the scalar it reads as, and any two plain keys of a typed form compared as equal whatever their values — or a key `backlog-lines.py`'s reading cannot read, one holding a `\`, plain or quoted, an alias, or, by the rulings on re-review 3 (M1), `<<`, plain or quoted, the plain one YAML's merge key, now takes no write, `changed`, while a key after a tag or an anchor, a `?` key and a flow collection as a key stop that reading and give `yaml`, as below; this replaces the two-`nav:` test and the column-0 quoted-key rule under `nav-config`, so a key quoted with no `\` is compared as its scalar, and one holding a `\` refuses at any column. A copy holding anywhere a line that reading cannot bound, before the run or after it, now takes no write, `yaml`, where the third dated line left the lines before that line writable; tested first, it covers the document marker. By the rulings on re-review 3 (N3), a run whose own entry holds a key twice, or one that reading cannot read, is no entry, `yaml`. Task 2.2 measured the three rules on Task 2.1's 92 YAML navigation files, its edited copies among them, and on 18 real projects' MkDocs configurations holding a `nav:`, Material for MkDocs's own among them: none refuses any of them.*

*Amended 2026-12-09 by the controller's ruling on Task 2.3's review, I1: "a navigation file wherever it lies" includes one the placement search proposes as a `linked_from` path. DW holds a `linked_from` path whose name is one of KD §1's navigation-file globs as a navigation file — under `profile` where `documentation_paths` names it, otherwise under the row its name gives, `nav-test` reading a row's forms wherever the file lies — never as a page under the frontmatter test, and names one whose name is a code form as one, never a target; and a path more than one part of DW Phase 2 step 3 reaches is held once, under the first that takes it as a navigation file. The bound above is unchanged; no Departures row.*

*Amended 2026-12-09 again, by the controller's ruling on Task 2.3's re-review 1 (I2, I3, I4): DW sorts a `linked_from` path only once it lies under `<top>/` and passes `rel-path`, refusing one that fails, unprinted; it holds as a navigation file, under `profile`, any `linked_from` path a `documentation_paths` entry names, whatever its name, before it sorts by name; and, since a path form reaches only pages under the file's own directory, a `linked_from` file under `pages`, `summary` or `jupyter-toc` whose directory does not hold the page is no target, and a file under `profile` whose directory does not hold the page is one only where `nav-test` also finds a sibling under `jekyll-data` or `sidebars-json`, a permalink or a doc id, measured: such a file with path-form siblings took no entry under any form, and one with doc-id or permalink siblings did. The bound above is unchanged; no Departures row.*

*Amended 2026-12-09 a third time, by the controller's ruling on Task 2.3's re-review 2 (M1, M2): the `linked_from` path DW holds under `profile` is one that equals a `documentation_paths` entry after normalisation, never one below a directory entry; and the second `nav-test` run under `profile` finds a sibling's token by a permalink or a doc id, not an entry — it can pass a file no entry can be added to, which `nav-added` then refuses, ending the unit with its reason, and miss one whose only sibling is an index page, both failing closed, as `nav-test`'s token search does under every row.*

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
- **An internal page outside a scaffold** often gets no entry (MD3's accepted cost); the consent says so.

**What a reviewer should test.**

- An mdBook repository: its `src/SUMMARY.md`, whose entries read `./guides/foo.md`, gains the page's entry beside a sibling.
- An awesome-pages `.pages` file in the page's directory: the entry by file name.
- A Docusaurus repository with `sidebars.js`: named as code, not edited.
- A `sidebars.json` whose entry needs a comma on the line before: passes F4-D4.
- A writer that changes another line of `mkdocs.yml`'s `nav:`, or adds a `hooks:` line: the unit ends, and the file is restored.
- A profile naming `package.json`, `pyproject.toml` or `.github/workflows/docs.yml` in `documentation_paths`: refused by test 2.
- A file whose only match is a page named `index`: no sibling.
- An internal unit and a navigation file outside `internal/`: no target.
- A repository with none of the files: the consent and the report name each file looked for.

### F5. DOCS-WRITE-DOCPATHS

**The problem.** `docs-workflows` 1.42.0's `documentation_paths` names documentation the profile's other fields do not locate: navigation data, data files a generator renders, code samples a page includes (PS:140). Only the commit scan reads it, and PS says no writer places a file by it. `/docs-write` reads none of it. So a navigation data file that field names never takes a drafted page's entry. And in the docs-beside-code layout, `/docs-write` scans the documentation repository as code without the field's word on which paths are documentation (TF:273).

**F5-D1. A navigation file the profile names.** In DW Phase 2 step 3, where regenerate does not apply and no `nav:` config is a placement target, each **file** entry of `documentation_paths` is tried as a navigation file, and is a placement target where it passes F4-D3's five tests. A directory entry is never a target. F4-D1's table is tried only where F5-D1 found none.

**Why only where no `nav:` config is a target.** A `nav:` config is the site's navigation, and regenerate or R20 already handles it. A second navigation file beside it would be a second navigation. A `linked_from` page is a link inside content, not navigation, so it does not count. This departs from the entry's literal words, "where R20 finds none" (TF:274), which would let one `linked_from` page keep a navigation file from ever being a target.

**F5-D2. The schema's sentence is rewritten.** PS:140's "Only the commit scan reads it … Nothing else reads it: it does not say where pages are written, it is not a space, and no writer places a file by it" becomes: "Two consumers read it. The commit scan … [as it stands]. And `/docs-workflows:docs-write` tries each file it names as a navigation file that gains a drafted page's entry, where no `nav:` config does and the file passes that command's tests (its Phase 2 step 3). It does not say where pages are written, it is not a space, and no writer places a page by it." The same commit makes the edit, as TF:274 asks.

*Amended 2026-12-09 by the controller's ruling on Task 2.4's dispatch (2026-12-09): where the Exact copy and DW Phase 2 step 3, as Task 2.3 left it, differ, DW wins. PS:140 says that `/docs-write` writes each entry as that step writes a path, every empty and `.` segment dropped; that its placement runs only where the navigation is not regenerated; that it tries an entry naming a file where no `nav:` config is a placement target, before the conventional navigation files, and, whatever else is a target, an entry equal to a `linked_from` path the placement search proposes (Departures, :240); that a target is a file passing that command's tests, an entry naming a directory, or the whole repository, never one; and that it takes no entry outside its relative-path class. Since F5-D3 ships in the same commit, PS:140 also names `/docs-write`'s second reading, its Phase 4 step 3's, and says what each consumer does without the field.*

**F5-D3. A scan of `<top>` grounds no page on documentation.** In the docs-beside-code layout, `<top>` is also a code clone, and `code-scanner` may return a path under a content root, or under a `documentation_paths` entry, as evidence. A page is no evidence of itself, and neither are the documentation's own data and samples. So DW Phase 4 step 3, for a clone that is `<top>`, removes from the return each evidence path under a content root other than `.`, or under a `documentation_paths` entry other than `.`, before the brief is composed. A theme left with no path is read as unread, so its claims are marked. The report names each path removed. `code-scanner`'s brief does not change.

*Amended 2026-12-09 by Task 2.4's implementation, under the controller's ruling on Task 2.4's dispatch (2026-12-09): `workflows-core:handoff/code-scanner` gives `code-scanner` no field that keeps a path out of its return — `search_hints.paths` only adds places to look — so the return is filtered, by a program over the orchestrator's transcription of it — one, and a second only where the first is not JSON — never by the orchestrator's own comparison. "Under" is by path segment, each content root and entry written as DW Phase 2 step 3 writes a path, one that is then `.` left out. Where a root or an entry is left, the program also removes, failing closed, a path it cannot compare — no string, holding a `..` segment, absolute outside the clone, or naming the whole repository, with no segment left — since such a path may lie under the documentation. There, too, the kept return holds only the return's `status`, `repo`, `repo_path`, `prep` and `capability_map`, and of each theme its `theme`, `classification`, `evidence` and `error`, each kept evidence entry whole: every other field goes with the paths, the scanner's summaries — `reusable_components` and each `gap_summary` — and `dependency_coupling` among them, since each may restate a removed file. The free text kept is what the fields the program vouches for carry — among it a theme's `theme` and `error`, a kept entry's `note` and `symbols`, which describe that kept file, and `prep.refresh_note` — and none of the return's summaries. So the body's "grounds no page on documentation" holds of a file under a content root or an entry other than `.`, and where every root and entry is `.`, nothing is removed and the return reaches the brief whole. A `null` `capability_map` or `evidence` reads as an empty list. A theme left with no path reaches the brief marked `classification: error`, the return `PARTIAL` where it was `OK` or `EMPTY`, so that it takes DW's existing reading of `PARTIAL`'s errored themes, its claims unread, so marked. The report names each removed path by the path the program printed, which it prints only where `rel-path` passes, and otherwise by its position in the return. UB §2's `scanner_returns`, which said each return goes to the brief whole, names the kept return as the exception. Step 2's `context`, which said every returned evidence path becomes one of the page's evidence entries — untrue before this task, since the page's `evidence:` lists the unit's code entries (UB §2) — says instead that any returned path may ground one of the page's claims; so the body's "`code-scanner`'s brief does not change" narrows to DW's "`code-scanner`'s brief names no path to leave out", since its `context` changed (the controller's ruling on Task 2.4's concern 3, 2026-12-09). By the controller's rulings on Task 2.4's review (2026-12-09): the program's regex class is written as BR §3's, in escapes, so the program is ASCII-only; a transcription that is not JSON in UTF-8 exits 3 and is written again, once, under the next `<k>`, as DW's unit test 7 writes its value file again, a second exit 3 taking exit 1's end, a unit-level end; the report's line names a removal under the documentation, or one step 3 could not compare, and its Sources line gives a status as `code-scanner` returned it, naming the `PARTIAL` the filter made; and, in a `/docs-write` brief, UB §4.2's spot-check takes no file under a content root or a `documentation_paths` entry in `docs_repo_path` as a source, each written as DW Phase 2 step 3 writes a path, one naming the whole repository left out. By the controller's rulings on Task 2.4's re-review (2026-12-09): the dropped fields are named as every field the program does not vouch for, the scanner's summaries among them, since the free text kept is not all the scanner wrote; the program decodes `repo_path` and each root and entry as UTF-8 with `surrogateescape`, as it reads the return, so a non-ASCII root matches on a Python older than 3.15 under a non-UTF-8 locale; and the report's Sources line gives each unit's scan where the units of a batch differ, and its artifact line each unit's read of an artifact where they differ, since `<default-ref>` is resolved at each read (the controller's ruling on fix round 2's concern (b), 2026-12-09). By the controller's ruling on re-review 2 (2026-12-09): the free text kept is named by class; each unit's scan, and each unit's read of an artifact, takes a line of its own, so that no text a scan returned can run into the next unit's; and UB §4.2 step 2's reason names the documentation's own files, not what DW's filter keeps out, since UB excludes each root and entry the profile names while DW's filter takes the run's content roots and the entries that pass `rel-path`.*

The entry made this part conditional on a measurement, "if measured to matter". The filter makes the measurement unnecessary: it removes no path where none under the documentation, and none it cannot compare, is returned, and it is right wherever one is. Wherever a content root or an entry other than `.` is left, it keeps of the return only the fields it vouches for, whether or not it removes a path (the amendment above).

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

**F6-D1. Which drafts, read where (MD4, and the ruling on N6).** A `release` unit's evidence entries are artifact entries (BR §5 step 2), one per `release-notes.md` the surface groups. The set of specs documents a backlog run may read widens by exactly one name, for one kind of unit: BR §3's `ARTIFACT_PATH` admits a path whose last segment is `release-notes.md` only for a unit whose surface is of kind `release`. Every other rule of P-D14 holds. The unit is refused where `$SPECS_PATH` is unset or empty, is no git repository, or the run carries `specs_git: blocked` or `misrooted`, by BR §5 step 3's existing refusals (BKR:19).

Each draft file is read at the commit `<default-ref>` names, by BR §8's read, never from the working tree; that commit is held from Phase 1 for the run. Each file falls in one of three cases:

- **It holds the unit's version** (F6-D2): its drafts under that version go on the page.
- **`<default-ref>` lacks it**, or **it lacks the version there**: it is named — in a `Specs:` line where only the working tree holds the file, as BR §8 names an ARD only the working tree holds — and the consent says what its absence costs: its drafts are left out of this page, and no command re-drafts a drafted page until DOC-D-G2 (F6-D8).
- So **the page is drafted from what the default branch holds** (MD4).

**Where no file on `<default-ref>` holds the version, the unit is not actionable** — there is nothing to draft from (the controller's ruling on N6). `--next` and `--batch` pass it over, its reason: "nothing on the specs default branch to draft from: <each draft file, absent there or holding no <version> heading>". A `<unit-id>` run stops: `DOCS_WRITE_RELEASE_SOURCE: <id> has nothing on the specs default branch to draft from — <each draft file, absent there or holding no <version> heading>. A version's page is drafted from the drafts the default branch holds.` PH:435 says: *"**"Nothing stops" is about the handoff, not about the file's contents**: a consumer may perfectly well refuse what it finds inside an advisory artifact … and that is a different question from whether the artifact reached the default branch"*, and it defines the advisory class as one where "nothing stops **because of the decline**". What stays true is narrower than a reading of "finds": no consumer runs `require-on-main` on `release-notes.md`, and none reads the state of its handoff — a branch, a pull request, a merge; `/docs-write` reads `<default-ref>`, and finds no content there to draft from. So the artifact stays advisory, and "None gates on it" stays. *The GIT-G1 edits* names, for the maintainer, the one stop this causes.

**F6-D2. The version is the surface's title, resolved against the drafts' headings.** A surface carries no version field, and a version heading is free text the operator typed (RN:346). So:

- **A class.** `VERSION` is `^[A-Za-z0-9][A-Za-z0-9._+-]{0,63}$`, ASCII: `1.24.0`, `v2`, `2026.12`, `2.0.0-rc.1`. A heading outside it is never a version here; it is counted, and never printed.
- **The title is always the key.** The surface's `title`, read as data, is held to `VERSION`. A title outside the class makes the unit not actionable: `DOCS_WRITE_RELEASE_VERSION: <id>'s surface title is not a release version heading — set it to the heading its drafts are filed under, such as 1.24.0.`, the title never printed. No version is ever taken from a list the title does not name, so a file that lacks the unit's version can never lend it another one.
- **The set.** `release-drafts` (F6-D4) prints, across the files `<default-ref>` holds, the union of their in-class `#` version headings — the title line and `# Unreleased` set aside — as a numbered list, each entry with the files that hold it.
- **The choice, by index.** A program, given the surface's title and that list, prints the index of the entry equal to the title, whole and as text, or nothing. The run passes the index, never the text, to `release-drafts --version-index <k>`. Nothing equal: no file there holds the version, and F6-D1's not-actionable case applies.
- **`docs-auditor` titles a `release` surface with the heading's text exactly.** `agents/docs-auditor.md` step 5 (:72) and its handoff (`references/handoff/docs-auditor.md`) gain that rule, so new and refreshed backlogs carry a title in the class. An older backlog's surface with another title takes the stop above, whose remedy is one hand edit.
- **`# Unreleased` is never a version.** Its drafts are never on the page.

The version, in its class, is what reaches the page's `title` and `description`, `doc-location-finder`'s summary and the report.

**F6-D3. The page's shape is RNT's, and its body is the drafts' bytes.** The page's body holds, under the version, the three sections in RNT §1's order — `## Breaking changes`, `## Feature updates`, `## Fixes` — each only where some draft is filed under it. Each section holds every draft filed under that section and version, in evidence-file order and then file order, each draft's bytes as RNT §3 shaped them: a titled draft's `**Category:**` line, its `### <feature title>` and its prose; a fix's sentence. Left out: each scope comment, which records provenance and "is not part of the draft" (RN:757), in its multi-line form and in the legacy one-line form (RNT:113-118); each superseded note — from its `<!-- superseded by` line, which RN:761 puts directly above the note's own scope comment, up to the scope comment after its own, or the next `##` or `#` heading; and the file's title line. A legacy draft with no scope line (RNT:115-118) is kept as the section's text holds it. Where one key's scope comment appears twice under the version, both drafts stay, and the report names the key, so the person can settle it at the source.

**F6-D4. `release-drafts`, a verb of BL.** BL is the family's tested reader of every file a backlog run reads line by line, with a self-test CI runs on every push (BKR:15). A new script would need its own self-test and CI step; an inline program in DW would have neither.

- **Its call.** `release-drafts --specs <abs path> --commit <oid> --path <rel> [--path <rel> …] [--version-index <k> --out <abs path>]`, each argument in its BR §3 class.
- **Its read.** Each file at the commit, by object id, as `moved` reads a backlog (BL:68-71): a regular file's blob, at most 1 MiB, strict UTF-8. A file the commit lacks is listed as absent, never refused.
- **Its outline.** RNT §1's three levels. Lines inside a fenced code block — opened by three or more backticks or tildes, closed by the same character at least as many — are never headings. A line that is neither a heading nor inside a section is part of the version's text only where it is blank.
- **Without `--version-index`** it prints `{"absent": [<path>…], "outside_class": <n>, "versions": [{"heading": <text>, "files": [<path>…]}…]}`, the versions in a fixed order (by first appearance, in path order), each entry's index its place in that list.
- **With `--version-index <k>`** it writes the body, F6-D3's bytes from each file holding entry `k`, to `--out`, created exclusively, never over a file; and prints `{"version_index": <k>, "files": [<path>…], "lacking": [<path>…], "sections": {"Breaking changes": <n>, "Feature updates": <n>, "Fixes": <n>}, "keys_twice": [<key>…], "sha256": "<the body's hash>"}`. The body never passes through the orchestrator's hands, so no character is transcribed, and BL's ASCII-escaped JSON output (BL:4124) carries none of it.
- **Exit 3** on a file out of the outline: a `##` heading under a version that is none of the three; text, other than blank lines and the title, before the first version heading; a heading level below `###` directly under a section. It prints `{"refused": "outline", "path": <path>, "line": <n>, "reason": "<word>"}`. The run's line: `DOCS_WRITE_RELEASE_SHAPE: <id>'s drafts at <path> are outside release-notes' outline at line <n> (<reason>) — correct that file in the specs repository, and run again.` A unit-level end in a batch.
- **Its self-test** reads RNT §1's outline paragraph and its scope-comment example from the reference, as BL's self-test reads EC and BF (BKR:15), and holds `release-drafts` to them.

**F6-D5. The release path, phase by phase.** Where a phase is not named, it runs as for any unit.

1. **Phase 1.** Unit test 4 admits a `release` surface; `DOCS_WRITE_RELEASE_UNIT` is removed. `--next` and `--batch` take `release` units as candidates. Unit test 9, *Sources*, runs F6-D1 and F6-D2: the title's class test, `release-drafts` without `--version-index` at the commit `<default-ref>` resolves to, which the run holds for every later phase, and the index program. A `release` unit holds no code entry, so no clone is resolved.
2. **Phase 2.** Placement as for any unit, F4 and F5 included. `doc-location-finder`'s summary names a *What's new* page for the version, under the content root's `whats-new/v<MAJOR>/` where the repository has that section (MD5). The consent names, beyond what it names for any unit, each draft file read at the held commit, each file absent or lacking the version with its cost, the sections and their counts, and any key twice.
3. **Phase 4.** No scan.
4. **Phase 5, the body.** The run first makes `<scratch>/<unit id>/`, as BR §9 makes it before a unit's first copy, since for a `release` unit this call comes before any copy. Then `release-drafts --commit <the held commit> --version-index <k> --out '<scratch>/<unit id>/release-body.md'`, in the run's scratch directory (BR §9), one directory per unit so a batch's release units never collide. Its exit 0 and its `sha256` are held.
5. **Phase 5, the page.** A program, never the Write tool, creates the page exclusively at its path. Its frontmatter holds, each written as UB §3.3 step 2 writes a YAML value: `title: "<version>"`; `description: "What changed in <version>."`; `type`, `audience` and `visibility` from the unit; `evidence:`, one `{kind: artifact, path, ref}` per file read, `ref` the held commit (EC:44's example names exactly this); `review_by` as UB §2 sets it; and **FG's two new-page fields, by a convention read**: `published: <today, YYYY-MM-DD>` where a tracked Markdown page in the new page's directory — or, where it holds none, the nearest directory above it within the content root — carries a top-level `published:` line; and a `meta:` block holding `content-type: release-notes`, FG's value for a release-notes page (FG:46), where such a page carries a `meta:` block with a `content-type:` key. **And an `order:`**, where regenerate applies (ST §4) and the page lies under a `whats-new/v<MAJOR>/` directory: `order: <1000000 − (minor × 1000 + patch)>`, `minor` and `patch` the leading digits of the version's second and third dot-separated parts, `0` where a part is absent or opens with no digit, each capped at 999. So within one major's directory a newer version sorts first. A pre-release tail does not change the key; two versions with one key tie, and regenerate breaks the tie by title (ST §4). Every version page sorts after the directory's `maintenance.md` (order 20, ST:442), and the hub `index.md` leads the directory whatever its order, since regenerate lists a section's own `index.md` first (ST §4, *The block*). Then `<!-- docs-visibility: internal -->` on an internal page; then the page-level marker, read from EC §3 as BR §10's programs read it; then the body file's bytes. It refuses a body whose hash is not the held one.
6. **Phase 5, the release brief.** Where the page has a placement target, `doc-writer` is dispatched as DW Phase 5 step 3 dispatches it, under a **release brief**: UB §2's brief with `release_page: true`, whose `write_targets` are the placement targets alone. Under it, `doc-writer` adds the page's entry to each placement target, as UB §3.3 step 2 says for a placement target, and writes nothing else — the page is no write target. UB gains §3.5, *`doc-writer` under a release brief*, and §1 names it. Where the page has no placement target — regenerate applies, or none was found — no `doc-writer` is dispatched.
7. **The release tests**, after the dispatch, after Phase 6, after Phase 7, and at Phase 9 before its `unit:` line is written, each a unit-level end on failure:
   - **the page test**: the page is byte for byte what the program wrote — its frontmatter, its markers and its body, whose bytes are the body file's;
   - each placement target: F4-D4, or the frontmatter test for a `linked_from` page.

   After Phase 9 writes `unit:`, the page is held by Phase 9's own tests, as any page is (BR §10.2).
8. **Phase 6.** `docs-style-checker` runs and its rows are written. No `doc-fixer` is dispatched, since a fix would change a draft's words. Where violations remain, one question names each and says the fix belongs in the drafts, in the specs repository, then a new run: `choices: ["Keep the drafts' words and go on", "Cancel"]`. No option is recommended.
9. **Phase 7.** Navigation and build as for any page. A content failure is a unit-level end with no fixer pass, the report naming the failure and saying to fix it in the drafts. GL §9's sentence giving a content failure one `doc-fixer` pass gains this exception.
10. **Phase 8.** No review dispatch (F6-D6, MD6). The report's review section says why. The gate ledger, which GL §9's last paragraph hands to `doc-reviewer`, is printed in the report.
11. **Phase 9.** As for any page: `unit:`, the move `missing → drafted`, one commit, its message `docs: draft <unit-id> (explanation, user)` — no version and no draft text in it (FH:180).

**F6-D6. No Opus review of a release page (MD6).** P-D5 gives every drafted page an Opus review (P:74), as the family's D17 and D20 give every artefact-writing command a high-tier review (AUD:97). A `release` page departs from both. What would be reviewed decides it. The body is not this run's prose: the page test proves it is the drafts' bytes, and a finding on it could only be fixed by changing a draft's words, which this path forbids. The frontmatter is written by a program from the unit, the held commit and a convention read, and the page test holds it. The drafts' own review is not the reason: RN's style gate is the user's to skip (RN:749), and RN's second option writes a draft that may reach the default branch with no pull request (RN:794).

**What stays unchecked**, with no review: each navigation entry's label words. F4-D4 holds each entry to one added run of at most 20 lines holding the page's reference, and the build compiles it, but no program judges whether its label reads well. That is the whole of what MD6 accepts.

**What the narrower frontmatter costs.** Beyond the unit's own keys, a release page carries only `published`, `meta.content-type` and, in a scaffold, `order:` — never the other fields FG's *Detecting conventions* says a writer matches on neighbouring pages, such as `tags` or `meta.generation`. Where a repository's build or linter requires such a field, the build fails, a unit-level end with no fixer, or the style check reports it at F6-D5 step 8's question; the person adds the field by hand, after the commit, or to a convention the program then reads in a later release. That is the price of a page held byte for byte with no review.

**F6-D7. The page keeps the page-level marker; `/docs-verify` keeps refusing it.** EC §3's marker binds every page a backlog run drafts (EC:63), and a *What's new* page's claims are claims about the product that nobody has observed. `/docs-verify` keeps refusing a `release` unit in this batch. The cost: a public *What's new* page shows the marker until a person verifies it by hand at the documentation route's step 6, removes the marker, and moves the unit. Taking release units into `/docs-verify` is left to a later track; nothing here forecloses it.

**F6-D8. Per version under a per-major hub (MD5), and a page left stale.**

- **Where a version's page goes.** `/docs-audit` groups one surface per version (AUD:160). Each version's page is a new page, placed by `doc-location-finder` under the content root's `whats-new/v<MAJOR>/`, and the scaffold's per-major page becomes the hub that lists them. One unit stays one page, and no page holds two units. The texts that said otherwise are rewritten: ST:73's whole paragraph — the pages are no longer pasted; `/docs-write` drafts each version's page from its drafts; the per-major page links them — and ST §3.10's per-major page (ST:317-334), whose *What belongs here* becomes the links to that major's version pages; CM:33's *Feeds* cell, "one per major version, plus its maintenance page", becomes "one per release version, under its major's hub page, plus its maintenance page"; and `ia-planner`:48's "the unit here is the major version's `explanation`" becomes "the unit here is the version's `explanation`, its page under its major's hub". An older scaffold's per-major page keeps its paste text until edited by hand, which the route page says.
- **A page left stale.** A draft filed under a version after its page was drafted is not on the page, and no command re-drafts a drafted page. TF gains RELEASE-PAGE-STALE, owned by DOC-D-G2's `/docs-drift`, whose `stale` edges are where a re-draft belongs. Until then: add the draft to the page by hand.

**The two GIT-G1 edits** and their truth edits are worded in *The GIT-G1 edits* below.

**What changes, beyond the GIT-G1 edits.**

- **DW**: Phase 1 test 4 and `DOCS_WRITE_RELEASE_UNIT`; the candidates (:138); *Sources* (:146-149) with F6-D1's and F6-D2's lines; Phases 2 and 4 to 9 for a `release` unit (F6-D5); the invariants (:519, :522).
- **BR** §3 (`ARTIFACT_PATH`, `VERSION`), §5 step 3, §8 (the read, of an `ard.md` or a `release-notes.md`).
- **BL**: `release-drafts`, its docstring and self-test.
- **UB** §1 and a new §3.5 (the placement-only release brief).
- **GL** §9: `build_check`'s fixer sentence and its last paragraph.
- **`agents/docs-auditor.md`** (:72) and `references/handoff/docs-auditor.md`: the `release` surface's title.
- **`agents/ia-planner.md`** (:48) and **CM**:33: F6-D8.
- **DV**:156, `DOCS_VERIFY_RELEASE_UNIT`: "its text is that version's /docs-workflows:release-notes drafts, pasted by hand" becomes "its page is that version's /docs-workflows:release-notes drafts, which /docs-workflows:docs-write assembles — verify it by hand, as the documentation route's step 6 says, and move its unit to verified by hand".
- **DC**:126, `DOCS_CAPTURE_RELEASE_UNIT`: "its text is that version's … drafts, pasted by hand" becomes "its page is drafted from that version's /docs-workflows:release-notes drafts by /docs-workflows:docs-write".
- **ST**:73, the whole paragraph, and §3.10 (:296-334): F6-D8.
- **RNT** §1: it names `/docs-write` among the readers of the file's outline and of its two comment openings, so a change to either is a change to `release-drafts` too, as RNT §1 already names `/ready` for the scope comment (`.claude/rules/release-notes.md`:35).
- **BKR**:19: "A backlog run reads one kind of specs document — an `ard.md` …" becomes "two kinds: an `ard.md`, and, for a `release` unit alone, a `release-notes.md` …". Its last sentence, "An edit that widens the set … breaks this", stays, now naming the set of two.
- **RAT**:759, *A backlog run reads one kind of specs document*: rewritten to the set of two, keeping its reasons.
- **`plugins/workflows-core/docs/family-map.md`**:169: its one `release-notes.md` edge, to `/docs-audit`, gains a second, `rnfinal -.->|"release-notes.md, a release unit's drafts"| docswrite`, its label quoted for the mermaid gate.
- The docs pages: `/docs-write`, `/docs-verify`, `/docs-capture`, and the documentation route, `docs/docs-workflow.md`, its *What's new* step and step 4.

**What stays.** `/docs-audit`'s enumeration and grouping. `ia-planner`'s one `explanation` unit per surface. RN's write and its supersede rule. P-D14's refusals. `/docs-verify` and `/docs-capture` refusing a `release` unit.

**Risks.**

- **A surface for `Unreleased`.** Whether `/docs-audit` mints one is not grounded (*assumption*: it may, since the heading is a `#` heading). Its title, `Unreleased`, matches no entry, since `release-drafts` sets that heading aside, so the unit is not actionable.
- **A draft whose link breaks the build** ends the unit; the remedy is at the source.
- **One Opus dispatch per release page with a placement target**, for the release brief.

**What a reviewer should test.**

- A unit whose version two PRD folders' drafts hold, one carrying a superseded draft and one a legacy draft with no scope line: the page holds both folders' drafts in RNT's section order, no scope comment, no superseded draft, the legacy draft kept; the page test passes.
- A draft holding a non-ASCII character and a fenced block with a `#` line: the body holds both, byte for byte.
- One of two draft files only the working tree holds: drafted from the other, the consent naming the absent file. Both absent: not actionable — `--next` passes it over, a `<unit-id>` run stops with `DOCS_WRITE_RELEASE_SOURCE`.
- A unit titled `1.2` whose held files hold `1.1` and `1.2` and `1.1` alone: drafted from the first, the second named as lacking `1.2`.
- `$SPECS_PATH` unset: refused.
- A title `Release 1.2` (outside the class): not actionable, `DOCS_WRITE_RELEASE_VERSION`.
- A batch of two release units: two body files, no collision.
- A sibling page carrying `published:` and `meta.content-type`: the page carries both; none carrying them: neither.
- A non-scaffolded repository with `SUMMARY.md`: the release page's entry placed there by the release brief.
- `doc-writer` changing a byte of the page: the unit ends.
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

**F7-D3. A step whose control is gone, on the walker's answer (MD7).** At a `blocked` answer on such a step, after the reason, the walk asks once:

```
choices: ["No — keep the step blocked", "Yes — the product no longer offers it: drop its instruction from the page and this step"]
```

No option is recommended. *Yes* records `result: { outcome: blocked, note: "…", gone: true }`. EC §4 admits `gone` on `blocked` alone.

The move test counts a `gone` step as answered, not as blocked, only where all four hold:

- **it is not the first step.** A first step has no step before it to observe what followed; it stays blocked, and the report names the way out by hand;
- **the step before it was answered `differs` in this walk.** With the control gone, that step showed something other than its `expect`, the gone control; the walker's observed text is then the observation of what follows it now. Answered `confirmed`, `blocked` or not at all, the step before observed nothing that can stand for what followed, so the gone step stays blocked;
- **no capture's `after_step` is that step's number** — the one capture rule; a capture there would place an image of a screen the product no longer has, so the step stays blocked and the report names the way out by hand;
- **every other step's `expect` that names the gone target** is a reach expectation — `{kind: "visible", label: "<the gone label>"}` and nothing more, the form WC's Method steps 3 and 4 give the step before an instruction (WC:62, :68). Any other `expect` naming it states a claim about the gone control, so the step stays blocked, and the report names both steps.

**In the apply**, `doc-writer` removes the gone step's instruction — the claim whose only covering step, in the coverage map, is the gone step, and which names the gone control or route. The words that said what followed that instruction now follow the instruction before it, and they are **held to the observation**: the apply brief gives them the step before's `differs` observed text, and `doc-writer` applies it to them as it applies a `differs` (UB §3.4) — words the observed text contradicts rewritten to it, the rest kept as walked. So every word the page keeps there was observed in this walk, and `verified` asserts nothing unobserved. UB §2.1 gains the field, §3.4 the rule, and §4.6 has the reviewer check it.

**F7-D4. The removal.** `walk-remove --repo '<top>' --id '<wid>' --n '<n>'`, a new verb, removes the step. In the same write, each other step's reach `expect` naming the gone label is set to the gone step's own `expect`, so the step before reaches what the page still says follows. No step is renumbered: step numbers need only increase (EC:114). As for any `differs` answer today, no step's `expect` is rewritten to the observed text: the page holds the observation, and the walkthrough may lag it. A `verified` unit is not walked by `/docs-verify` again — DV takes `drafted` units alone (DV:154, :186) — until DOC-D-G2's drift track moves it back; an `expect` set this way is observed then, at that walk.

**F7-D5. When the verbs run, and their failure paths.** `walk-retarget`, `walk-remove` and F8-D2's `walk-attest --prune` run at DV Phase 10, after the backlog's edit and immediately before §6.3's `add`, inside the final hold of the walkthrough (DV:1065). Before the first of them, the run copies the walkthrough (BR §9's copies). Three paths follow:

- **A unit-level end after the verbs** — the ignore test, a refused commit: the run restores the walkthrough from that copy before its record commit, by a new verb, `walk-restore --repo '<top>' --id '<wid>' --from '<copy>' --blob '<the blob the last verb printed>'`, which writes the copy's bytes only where the file still holds that blob.
- **A verb's own exit 3 midway**, nothing written by that verb: a unit-level end, `walk-restore` given the blob the last verb that exited 0 printed, or, where none had, nothing to restore; then the record commit, as above.
- **Any other exit of a verb**, or of `walk-restore`: a stop, `DOCS_VERIFY_WALK_WRITE`. The walkthrough's state is unknown, so it is named in the report with the copy's path, and no record commit takes it.

BL stays the walkthrough's one writer (BKR:15). BL's caller rule, "no copy of a walkthrough is taken and no undo is made" (BL:426-427), gains "save the verify commit's copy, which `walk-restore` writes back". So a record commit never holds a retargeted or shortened walkthrough beside the page as it was, and the next run's `extend` appends no duplicate.

**F7-D6. Goal 3, revised.** S2's Goal 3 reads: "A hand-written walkthrough that misses claims is extended, never rewritten." It becomes: "A walkthrough that misses claims is extended. A step changes only on the walker's own answer in that walk: retargeted to the name a `differs` answer gave, or removed where a `blocked` answer says the product no longer offers it. No step is ever renumbered or reordered, and no agent changes one." `walkthrough-composer` is unchanged here: it still never rewrites, renumbers or removes a step (WC's *Hard rules*). The change is the command's, through the script's verbs, on a person's answer.

**What changes.**

- **EC** §4: the result's keys gain `renamed` and `gone`; *Who writes a walkthrough* (:164) gains the retarget and the removal. **EC** §5: the table's `differs` and `blocked` rows; *Recording results by hand*.
- **BL**: the answer form `walk-record` takes; `walk-retarget`, `walk-remove`, `walk-restore`; `walk-check`'s output (`renamed` and `gone` lists); the caller rule (BL:426-427); the self-test, pinned to EC's new text. A record's form (EC:137) takes neither key: `/docs-capture`'s answers never carry them, and `walk-check --record` refuses one that does, `class`.
- **DV**: Phase 3's consent (:220), "never a step rewritten, renumbered or removed"; *The walk*'s opening (:418) and the composed-steps question's text (:520); step 6's follow-up questions and its answer test (:550-584); step 8's move test (:824); Phase 6's apply brief; Phase 10 (F7-D5); *The prepare*'s checklist; the report's *Walk* section; FH §6.6's DV draft (FH:222).
- **UB** §2.1 (`answers.steps` may carry `renamed` and `gone`), §3.4, §4.6.
- **BKR**:21: the verify commit holds the retargeted or shortened walkthrough.
- **BF**:148: "a step `blocked` because the product no longer offers what it names is mended by hand first, as `commands/docs-verify.md` *The walk* step 8 says" becomes a sentence saying that such a step is removed on the walker's answer where F7-D3's four conditions hold, and is otherwise mended by hand first.
- The `/docs-verify` docs page, its walk account and *Limits*.

**What stays.** EC §5's three outcomes. A `differs` without a rename. The composer. `/docs-capture`, whose record form already writes a renamed step under the answer's name through the composer (TF:297).

**Risks.**

- **A walker answering *Yes* to a control merely hidden by the environment** removes a true instruction. The question's text says what *Yes* does; the reviewer sees the removal; the pull request's diff shows it.
- **A reach `expect` set to the gone step's `expect`** may differ from what the walker observed. The page holds the observation; the walkthrough lags it until a walk after DOC-D-G2 moves the unit back.

**What a reviewer should test.**

- A step whose button was renamed: `differs` and *Yes*; the page's instruction and the step's target both carry the new name in the verify commit, and a fixture walk of that walkthrough, on a copy of the unit set back to `drafted`, answers it `confirmed`.
- The step before it, answered `differs` too: its `expect` retargeted. Answered `confirmed`: kept, and the conflict reported.
- The rename ended by *Stop* and taken by the next run: the retarget lands in that run's verify commit.
- A `navigate` step whose route moved: retargeted.
- A gone confirmation dialog, the step before answered `differs` with what it showed: the page loses that instruction, and the words of what followed are held to that observed text, now after the instruction before; the walkthrough loses that step, and the step before it reaches what followed; no number changes.
- A gone step whose step before was answered `confirmed`: the gone step stays blocked. A gone first step: blocked.
- A gone step with a capture after it: the move test fails for it.
- A refused verify commit after `walk-retarget`: the walkthrough restored, and the record commit holds the original.
- `walk-remove` exiting 3 after `walk-retarget` exited 0: restored to the walkthrough before both.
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
- **Class 4** takes the unresolved exit as today, its way out the route by hand (MD8(a)).

To tell the classes apart without reading the composer's prose, WC's coverage entry for an uncoverable claim gains a `class`, one of `rationale`, `off-screen`, `timing`, `other-role` and `precondition`, beside its reason. DV's return test holds it to that set; WC's *Output* and Method step 5 name each class's word.

**The question**, one per claim (MD8(b): one basis never covers many claims), after the last step question and before the images (DV step 7). It gives the claim's line and quote, its class and the composer's reason, each as BR §2 writes a free-text value read from data. It says that the answer and its basis are written into the walkthrough, which is committed, and published wherever the repository is. It asks whether the claim is true of the product as the walker knows it:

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

**Rejected.** A read of the decision record, for class 1, which covers one class and only where an ARD states the page's very reason (*assumption*: rare; F8-D3 records it). A second walkthrough as another role, for class 4, which changes EC §4's one-role shape (EC:75). A whole-page attestation, today's route by hand under another name.

**F8-D2. Where attested answers are kept, and how they persist.** In the walkthrough, under a new top-level key, `attestations:`, a block sequence. Each entry opens `- n: <number>`, numbered from 1 in the order written, and holds `claim` (the quote as first written), `class`, `why` (the composer's reason) and, once answered, `result:` — `{ outcome: attested, basis: "…" }`, `{ outcome: differs, observed: "…" }` or `{ outcome: blocked, note: "…" }`.

Entries persist as steps do:

- **The composer maps claims to them.** In `extend`, WC reads the block as it reads the steps, and its coverage entry for a claim an existing entry states takes a third form, `attestation: <n>`.
- **A program holds each mapping.** DV's return test holds each `attestation: <n>` to an entry the walkthrough holds, and holds **that entry's `claim`, whole, on the coverage entry's `line`** of the page's copy — the same claim test it makes of a coverage entry's own quote. A mapping that fails makes the return unusable, as any failed test does. So no recorded answer is ever carried onto another claim: a composer that maps wrongly is refused, never believed.
- **New entries are appended.** For each attestable uncoverable claim no entry states, the run appends an entry by a new verb, `walk-attest --repo '<top>' --id '<wid>' --from '<file>'`, at DV step 5, after the steps are written, numbered after the last entry. `walk-attest` never rewrites or renumbers an entry. In `compose`, `walk-new` writes the first entries in the same write as the steps (F8-D5), so a walkthrough of no step never stands without its attestations; `walk-attest` appends in `extend`. That is why both write entries.
- **Results follow the stamp.** `walk-record --attestation <n> --answer '<file>'` writes a result. `walk-stamp` clears every attestation result as it clears every step's. Under a stamp that still names the page as it stands, recorded results count, and *Take these answers* takes them exactly as it takes a step's (EC:192), so a `--prepare` walker's hand-recorded answers persist.
- **Stale entries.** An entry no coverage entry names states no claim on the page any more. It is never asked, and the verify commit removes it, by `walk-attest --prune --keep '<file>'` (the entries the coverage map named), run with F7-D5's verbs and on its failure paths. A walk that ends without its move removes none.
- **Never in a commit message.** No claim, `why` or basis enters a commit message, whose body takes no value read from the walkthrough (FH:180, DV:1065). They stay in the walkthrough, the report and FH §6.6's pull-request draft.
- **A driver ignores the block.** A driver executes steps; attestations stay a person's. EC §5's *v2* paragraph (EC:196) says so: the steps' format does not change; the block is one a driver does not run.

**F8-D3. The measurement, first, and what each result decides.** The entry asks how many of a real backlog's user units take this exit (TF:294). It is batch 4's first task, made before any F8 code.

- **The population.** The user units of a real backlog whose page `/docs-write` drafted — the maintainer's live project of `docs/superpowers/to-test-on-real-project.md`'s DOC-D-G4 entry (:603), where one stands at plan time. Otherwise a proxy: 40 user pages of at least three public products, ten of each user type (`tutorial`, `how-to`, `reference`, `explanation`). The plan records which. The proxy's limit is stated with its results: its pages are not `/docs-write` output, so their prose, and the composer's reading of it, may differ from a drafted page's.
- **The instrument.** `walkthrough-composer` in `compose`, dispatched directly with the handoff DV Phase 5 writes for a page. Its return is held by DV's return test and claim test. Nothing is walked or written. A subsample of ten pages is dispatched twice, to measure the composer's stability.
- **A minimum.** The results decide nothing until the sample holds at least 50 uncoverable entries. Short of that, pages are added, by the same rule, until it does.
- **The tallies**, per page: claims; covered; uncoverable, by the composer's class. Per type: the share of pages with at least one uncoverable claim. Overall: the median and the 90th percentile of attestable claims on a page that has any.
- **Misclassification.** Two readers — the measurer and the batch's reviewer — each judge every uncoverable entry: could a five-verb step state it? An entry either reader judges walkable counts as misclassified. Disagreements are recorded with both reasons.
- **Stability.** On how many of the ten pages the two dispatches disagree on the uncoverable set.
- **The cost.** About 50 Opus dispatches per round.
- **The record.** The plan's progress file and the batch's commit message.

What each result decides:

| Result | Decides |
|---|---|
| misclassification above 1 in 10 | WC's Method step 5 is tightened, with examples drawn from half the sample's pages, and misclassification re-measured on the other half alone. **At most two rounds.** Attestation ships only once misclassification is at most 1 in 10 on the held-out half, since otherwise walkable claims would be attested instead of walked. Where two rounds do not reach it, F8 does not ship in batch 4, and F8 returns to the maintainer with both rounds' results. Batch 4 then releases F7 alone, and exactly this is left: UNWALKABLE-CLAIMS stays in TF, its entry gaining the measurement's results; F7-D5's verbs are `walk-retarget` and `walk-remove`, without `walk-attest --prune`; batch 4's coupling bullet covers `renamed`, `gone` and the restore alone, and F8's later release writes its own for `attestations:` and the walkthrough of no step; and EC §4's shape change is split, the result keys in batch 4 and the `attestations:` block and the walkthrough of no step in F8's release. |
| a class whose claims the readers judge walkable in most entries | that class leaves the attestable set, and takes the unresolved exit, as classes 4 and 5 do |
| the median and 90th percentile of attestable claims per affected page | recorded, as the size of the questions a rationale-heavy page asks; nothing is built by it (MD8(b)) |
| class 1 claims on pages whose unit names an ARD, stated by that ARD | recorded as the case for the rejected decision-record read |
| stability | recorded. Nothing changes: F8-D2's program refuses a wrong mapping, and an entry the composer fails to map is never asked, its claim getting a new entry |
| the exit's rate per type | recorded on the `/docs-verify` docs page and in the to-test entry's expectation |

**F8-D4. The unresolved exit narrows.** An uncoverable claim of an attestable class no longer sends a user unit to the exit before the walk. One of class 4 or 5 still does, and so does a marked claim the composer's map leaves out — `unmapped`, its line named (DV:430) — which is the composer's miss, not a class of claim. So `[claims-unresolved]`, on a user page, records those cases, and F8-D6's (BF:148). The engineering cases stand.

**F8-D5. A walkthrough of no step.** A page whose every claim is of an attestable class — the headline case, a pure-rationale `explanation` page — composes to no step. WC already returns `steps: []` in `compose` where every claim is uncoverable (WC:151); what refuses it today is the rest: `walk-new` writes 1 to 200 steps (BL:222), DV refuses a walkthrough whose `steps` name none (DV:174), DV's return test will not write a spec with no step, and WC calls a stepless walkthrough reaching `extend` a fault (WC:49). Each changes for a walkthrough that holds an attestation:

- **WC**, in `compose`, as today: `steps: []` and its coverage, `role` and `preconditions` still proposed. **In `extend`**, its entry validation's fault becomes "holds no step and no attestation entry"; and its Method step 6 and *Output*, which number appended steps "after its last `n`", number them from 1 where the walkthrough holds no step.
- **DV step 3**: the return test accepts `steps: []` where every coverage entry is uncoverable of an attestable class, and `unmapped` names nothing; its "numbered from its last `n` + 1" (DV:430) numbers from 1 where there is no step. The composed-steps question then shows the claims to be attested, in place of steps; its text says a walkthrough of no step will be written to hold them.
- **DV step 4**: the environment is asked as for any composed walkthrough: where the walker looks.
- **BL `walk-new`**: takes 0 to 200 steps, 0 only where its `--from` also holds at least one attestation entry, and writes the entries in the same write (F8-D2). It writes `steps: []` and then the `attestations:` block. `walk-check` already reads `steps: []` as in shape (EC:114); it prints `steps: []` and the attestations.
- **BL `walk-append`** on a walkthrough of no step: it replaces the line `steps: []` with `steps:` and writes the steps after it, numbered from 1, each dash at two spaces and each key at four, `walk-new`'s form — since today it writes "at the last step's key indent" (BL:251), which a walkthrough of no step lacks.
- **DV Phase 1 test 6** (:174): "its `steps` must name at least one step" admits, in its place, a walkthrough whose `attestations:` holds at least one entry.
- **DV step 6** asks no step question; the attestation questions follow at once. **Step 8's move test** holds every step answered (none) and every attestation answered by F8-D6's rule.
- **`--prepare`**: the checklist prints only the attestations, for a person to record by hand.
- **DW** reads such a walkthrough as data, where a `missing` unit names one (BR §7); unit test 7 for a `captured` unit still requires a step (DW:107). `/docs-capture` never writes a walkthrough of no step: its spec of no step is refused (DC:1700), whose "`walk-new` writes only of 1 to 200 steps" becomes "`walk-new` writes only of 1 to 200 steps where it holds no attestation, as a capture's never does".
- **A driver** runs no step, and the attestations stay a person's.

**F8-D6. The move test, and *Can't tell* (MD8(c)).** The move test passes where, beyond every step's rule today, every attestation entry the coverage map names is answered `attested` with a basis or `differs` with its text. *Stop*, or an entry left unanswered, ends the walk as today: the record commit, no token, resumable. **An entry answered *Can't tell*** has the same text on every later run, so a resumable end would bring `--next` back to it first on every run (DV:186). So it ends the walk with `[claims-unresolved]`: the record commit holds the walkthrough, as any walk's record does, and the backlog, by `edit --from drafted --status drafted --block claims-unresolved`. Its report names the claim, its reason, and the ways out: edit the page so the claim goes, which voids the answers; or verify the page by hand at the route's step 6; or, where what the walker lacked is now at hand, clear the token and run again, which takes the recorded answers and asks only that claim. This is the defined exit S2's Goal 4 requires (S2:112). It reverses BKR:21's and BF:148's "takes no token" for this one end, which the maintainer approved (MD8(c)).

**F8-D7. The apply brief, and the marker.** UB §2.1's `coverage` today holds `[{quote, line, steps: [<n>…]}]` (UB:114), and §3.4's entry validation returns `BLOCKED` where "a `coverage` entry carries no `steps`" (UB:176). On a page of attested claims every entry is `attestation: <n>`, so `doc-writer` would block and the unit would end. So:

- **UB §2.1**: a `coverage` entry carries `steps` or `attestation`, never both; and the brief gains `answers.attestations`, one `{n, claim, outcome, basis | observed}` per entry the coverage map names.
- **UB §3.4's validation**: an entry with neither is the block; an `attestation: <n>` naming no `answers.attestations` entry is the block; an `answers.attestations` entry whose `outcome` is neither `attested` nor `differs`, or a `differs` one with no `observed`, is the block.
- **UB §3.4's apply**: an `attested` claim is applied as a `confirmed` one is (UB:190, :196) — its own `[NEEDS CLARIFICATION]` marker, where it carries one, removed, and its words kept; a `differs` one's words rewritten to its `observed`, its marker removed.
- **UB §4.6**: the reviewer checks both.
- **The page-level marker** then leaves as today: DV's marker program, in `remove` mode, removes it only where no other marker stands outside fenced code (DV:885), which holds once each attested claim's own marker is gone.

**What changes.**

- **EC** §1's table (:23), its user cell: "**Observation** — a walkthrough step confirms it; a claim no walk can observe — a reason, an effect off the screens, a speed — **attestation**: the person walking states it true, and how they know". §1's prose keeps the split. **EC** §3 (:63): the marker leaves once every claim is "observed or attested in a walk, on a user page". **EC** §4: the `attestations:` block in the shape paragraph, its out-of-shape reasons, its example; a walkthrough of no step that holds an attestation; *Who writes a walkthrough*; *The record* (:137), whose "less two keys" becomes "less three", `attestations` among them. **EC** §5: a second table, for attested answers; *Which recorded results count* and *Recording results by hand* cover them; the *v2* paragraph (:196). **EC** §6: "NEVER record an attestation without its basis"; "NEVER ask to attest a claim a step can express, or one another role's walk or a precondition would let a step express".
- **BF** §3's `drafted → verified` row (:113): "a user page's claims observed or attested in a walk". BF:119 and :132, which describe what `/docs-verify` writes and what its verification removes, are re-read against it. **BF** §4 (:148): the user-page cases narrowed to F8-D4's and F8-D6's, and its "writes no token … which holds this file alone" gains the *Can't tell* end.
- **BL**: `walk-attest` (append and `--prune --keep`); `walk-record --attestation`; `walk-new` and `walk-append` for no step; `walk-check`'s output (the attestations' counts and outcomes); `walk-stamp` clearing them; the self-test, pinned to EC's new text.
- **WC**: the `class` word; Method steps 5 and 6; `attestation: <n>` in `extend`; F8-D5's entry validation; *Output*.
- **DV**: Phase 1 test 6 (:174); test 2's `claims-unresolved` line (:155), which names the new end; Phase 3's consent (:220), where "for an `explanation` unit … this is the likely end" becomes a sentence saying that each claim no walk can observe is asked after the walk, for the walker to attest with how they know it, and that classes 4 and 5 still end the unit; step 3's return test, with F8-D2's mapping test, and *Then show* (:518: an attestable claim no longer takes the exit); the composed-steps question's text (:520); step 5 (`walk-new` or `walk-attest`); the attestation questions between steps 6 and 7; step 8's move test (F8-D6); Phase 6's apply brief (F8-D7); Phase 10 (`--prune`, with F7-D5); *The prepare*; the report's *Walk* section.
- **UB** §2.1, §3.4 and §4.6: F8-D7.
- **FH** §6.3 step 1 (:178): its path list gains the *Can't tell* record commit, the walkthrough and the backlog. §6.6 (:222): `/docs-verify`'s draft lists each attested claim and its basis, and its account of a walk's record gains the *Can't tell* token. §6.3's message rule (:180) stands, unchanged.
- **DC**: its report's line for an account line no step expresses (DC:1700, :1924) gains a clause: once the page is drafted, `/docs-verify` asks to attest such a claim where it is a reason, an off-screen effect or a speed; and DC:1700's `walk-new` sentence (F8-D5). Its behaviour does not change.
- **BKR**:21: "once every claim on the page is resolved" gains "observed or attested"; "A walk ending without the move takes no token" gains "save an attestation answered *Can't tell*".
- The docs pages: `/docs-verify` (*Limits*, the walk's account), `/docs-capture` (*Limits*), the documentation route's step 6 (an `explanation` page is now walked and attested, not verified whole by hand).

**What stays.** The composer's five classes and their reasons. The engineering backend. `[claims-unresolved]`'s engineering cases. The stamp's rule. A person may still verify a page by hand (EC:63).

**Risks.**

- **`verified` asserts less for an attested claim than for an observed one.** The walkthrough records which claims were attested, and how each was known, so a reader can weigh them. Today such a page is verified by hand with no record.
- **A careless or forged basis.** Any committer can write a result behind a stamp (EC:108). The question that takes recorded answers shows each basis and names the file's source, as it does for step results.
- **A basis made public.** It is committed in the walkthrough. The question says so before the walker types it.
- **A walkable claim attested instead of walked**, where the composer misclassifies. F8-D3's first row gates the release on it.
- **A long run of questions on a rationale-heavy page**, one per claim (MD8(b)). F8-D3 records its size.

**What a reviewer should test.**

- A pure-rationale `explanation` page: a walkthrough of no step, its claims attested with bases, `doc-writer`'s apply passing validation and removing each attested claim's marker, the unit `verified`, the page-level marker removed; the report and the draft list each attested claim; the commit message holds none.
- A how-to with one sentence of why: its steps walked, the sentence attested.
- A claim another role observes (class 4): the unresolved exit, as today. A claim needing a precondition (class 5): the exit, its remedy named.
- *Not true*: the claim rewritten.
- *Can't tell*: the record commit with the token; `--next` passes the unit over; the token cleared, the next run asks only that claim.
- *Stop* during the attestations, then *Take these answers*: only unanswered entries asked.
- A composer return mapping `attestation: 2` to a claim whose line does not hold entry 2's `claim`: unusable, nothing written.
- `--prepare`, a hand-recorded `attested` result taken; one with no basis asked again.
- A page changed since the stamp: every attestation result cleared and asked again; an entry whose claim left the page never asked, and removed by the verify commit.
- `walk-append` onto a walkthrough of no step: `steps:` written in `walk-new`'s form, numbered from 1.
- A marked claim the composer's map leaves out: still the unresolved exit, with the token.

## Residuals

What this batch narrows and cannot close, each made observable where a run meets it — save the filter's kept text (DOCS-WRITE-DOCPATHS), which no line of a run shows and the `/docs-write` page's *Limits* states instead. Each moves to TF's *Accepted — known, not to fix* (TF:340) with its sign (MD9).

| Entry | Residual | Its observable sign |
|---|---|---|
| BASE-MOVED-STALE | a branch merged into the local `<base>` alone, its pull request closed: named as an unpushed move | the `_BASE_MOVED` stop and the pass-over reason give both remedies (F2-D3) |
| BASE-MOVED-STALE | both the base and this branch moved a unit — base `captured`, branch `drafted` — with no merge base readable: the base reads as earlier, and the unit goes untold | the base listed unreadable, `base.why` `merge-base`, at the consent and the adopt question (F2-D2, F2-D4) |
| BASE-MOVED-STALE | a `<unit-id>` run whose base's own backlog cannot be read goes on | the consent and the adopt question name the cause (F2-D2) |
| BASE-MOVED-STALE | a fetch that fails leaves some or all of the refs, `origin/<base>` among them, as last fetched | the consent says so (F2-D1, as amended) |
| BASE-MOVED-STALE | in a partial clone, a backlog at `origin/<base>`'s tip, at the local `<base>`'s tip or at a merge base of HEAD with either that the run's one capped fetch of them does not bring — `origin` refusing, or not answering in time — or that no such fetch is made for, after a fetch the cap ended: the base unreadable, `why: git` | the consent and the adopt question name the cause; `--next` and `--batch` stop with `_BASE_UNREADABLE`; a run made again where `origin` answers in time fetches it (F2-D1, as amended) |
| CAPTURE-IN-FLIGHT | a record on a branch never pushed from another machine, or uncommitted there | the decline line at the push offer, and the consent (F3-D4) |
| CAPTURE-IN-FLIGHT | a record past F3-D1's cap or budget, or F2-D5's | `records.unread`, its count named at the consent as unknown (F3-D1, F2-D5) |
| CAPTURE-IN-FLIGHT | a record on a branch a single-branch clone does not fetch | the consent (F3-D4) |
| CAPTURE-IN-FLIGHT | a record in another worktree, where git is older than 2.36 | the consent says records there are unknown (F3-D3) |
| CAPTURE-IN-FLIGHT | from a linked worktree of a repository made with `--separate-git-dir`, that repository's main worktree cannot be read for records: `git worktree list` names it by its git directory, and nothing in that directory points back to the work tree | the consent's `The worktree at <git dir> could not be read for records …` line names a path that is a git directory, on every run from that linked worktree. The remedy: run from the main worktree; or, where `extensions.worktreeConfig` is on, set `core.worktree` for the main worktree alone, `git -C '<main work tree>' config --worktree core.worktree '<main work tree>'` (the controller's ruling, Q9, on Task 1.4's review) |
| BASE-MOVED-STALE and CAPTURE-IN-FLIGHT | in a partial clone (`--filter=blob:none` or `--filter=tree:0`), refs other than the base, whose backlog blob (blobless) or trees (treeless) were never fetched, cannot be read | the same refs are named unreadable, or counted in the consent's `<n> ref(s) were not read for records …`, on every run. The remedy: a full clone (the controller's ruling, Q9, on Task 1.5's review, widened by its I3) |
| CAPTURE-IN-FLIGHT | a branch that resumed a capture but has not yet changed the record is left out — its entry equals the base's or HEAD's — so a second run may capture the same unit | two capture branches for one unit, the second run made while the first held the record unchanged; once one merges, the other conflicts on the unit's record, and on its walkthrough where both captures completed. The remedy: keep one capture. On the other capture's branch, revert its commits and push the branch, so that its copy on `origin` no longer carries it, and close the branch's open pull request unmerged unless the branch holds other work; where one capture has already merged and the other conflicts, resolve the conflict by keeping the record the merged capture holds, and its walkthrough where both captures completed (the controller's ruling on Task 1.7b, by design, as F3-D3 accepts the same for a worktree; Departures, :216) |
| NO-PLACEMENT-TARGET | navigation kept in code, in page frontmatter, or in a directory listing | the consent and the report name each file looked for, and any code form (F4-D1) |
| NO-PLACEMENT-TARGET | a `SUMMARY.md` that a GitBook configuration renames — `structure.summary` in `.gitbook.yaml`, such as `docs/summary.md` or `docs/TOC.md` — is not at the `summary` row's fixed path, so the table never tries it | the consent and the report name each table path looked for, and the renamed file is not among them. The remedy: name the file in the profile's `documentation_paths`, which F5-D1 tries under every row's forms |
| NO-PLACEMENT-TARGET | a navigation file that writes a path percent-encoded, as GitBook writes a space (`CI%20CD/…`): the sibling test finds a page's path as git tracks it, so an entry so written is no sibling, and a file whose every entry is so written is no target. A new page's own path holds no such character, since the page-path class (BR §3) admits none | the consent names the file as one that holds no entry, in its row's forms, for a page git tracks under the content root, an index page aside. The remedy: add the page's entry by hand |
| NO-PLACEMENT-TARGET | under `profile`, a navigation file whose entries are keyed by their titles, MkDocs-style (`- Home: index.md`), takes no entry beside a sibling under another title, since `profile` cannot tell a title key from a structural one, as `jupyter-toc`'s `file:` is | `nav-added` refuses the write, `changed`, and the report names it; the unit ends uncommitted, as every refused write ends it, on every run that tries the file. The remedy: take the file out of the profile's `documentation_paths`, run again, and add the page's entry there by hand once the page is committed |
| NO-PLACEMENT-TARGET | a YAML navigation file holding any line this script's reading cannot bound — a document marker but a lone `---` as line 1, a CR, NEL, U+2028 or U+2029 in a line, a line not strict UTF-8, a `?` key, an anchor or a tag before a key, a flow collection as a key or spanning lines, a value the value read refuses, a tab in an indent, or a multi-line quoted key — takes no entry at all, since the copy's lexer reads every line after that line as inside, and a key among them may replace the list an entry joined, failing closed | `nav-added` refuses the write, `yaml`, and the report names it; the unit ends uncommitted, as every refused write ends it, on every run that tries the file. A navigation file not strict UTF-8 fails `nav-test`'s `form` at the consent first, as not UTF-8 text, and the unit goes on without it. The remedy: rewrite the file without what the reading cannot bound, or, for a file the profile names, take it out of `documentation_paths`; run again — and, where you took it out of `documentation_paths`, add the page's entry there by hand once the page is committed |
| NO-PLACEMENT-TARGET | a YAML navigation file holding a key twice in one mapping, or a key this script's reading cannot read — one holding a `\`, plain or quoted, an alias, or `<<`, plain or quoted, the plain one YAML's merge key, which merges a mapping's keys into its parent's and drops those the parent holds — takes no entry, since YAML keeps the last of two equal keys and drops what the first holds; any two plain keys of a typed form in one mapping, a null, a boolean, a number, a date or a symbol, count as equal whatever their values, so a mapping keyed by `1` and `2`, or by two years, takes no entry either, failing closed. A key after a tag or an anchor, a `?` key and a flow collection as a key are the row before's, `yaml` | `nav-added` refuses the write, `changed`, and the report names it; the unit ends uncommitted, as every refused write ends it, on every run that tries the file. The remedy: for a repeated key, merge its two values first, since YAML already drops the first one's; otherwise rewrite the file without the key the reading cannot read, or, for a file the profile names, take it out of `documentation_paths`; run again — and, where you took it out of `documentation_paths`, add the page's entry there by hand once the page is committed |
| NO-PLACEMENT-TARGET | a Markdown navigation file that is not a plain summary — for example, one holding a fence, an HTML block other than a whole-line comment, a blockquote, a table, a lazy continuation line, text in a deeper indent (a nested entry after continuation text among them), a tab or a lone CR, or a list indent that does not nest as the plain summary's rule says — takes no entry | `nav-added` refuses the write, `changed`, and the report names it; the unit ends uncommitted, as every refused write ends it, on every run that tries the file. The remedy: rewrite the file as a plain summary, or, for a file the profile names, take it out of `documentation_paths`; run again — and, where you took it out of `documentation_paths`, add the page's entry there by hand once the page is committed |
| NO-PLACEMENT-TARGET | a TOML navigation file the profile's `documentation_paths` names is no target, since test 3 no longer admits TOML: one entry of a TOML table cannot be bounded line by line | the consent names the file as one that is not YAML, JSON or Markdown (`form`). The remedy: add the page's entry by hand |
| NO-PLACEMENT-TARGET | an edit that must restructure a line to hold the page's entry — a scalar entry turned into a nested list, an empty `[]` filled — is no one added entry, so a placement target that is no page, a `nav:` config included, takes no write that needs one | `nav-added` refuses the write, `changed`, as for any line changed, and the report names it; the unit ends uncommitted, as every refused write ends it, on every run that tries the file, while the file keeps that form. The remedy: change the file's form by hand — the scalar entry made a list, the empty list given a first entry — then run again (the cost F4-D4 accepts with MD3) |
| NO-PLACEMENT-TARGET | a build config's `nav:` block that holds a line the script's reading cannot bound, a key twice in one mapping or a key that reading cannot read — the lexer's and the key rows' cases, above — takes no entry, since F4-D4 binds an existing `nav:` config as it binds a navigation file (MD3); and, since no `nav-test` reads a `nav:` config first, a config not strict UTF-8 is among them | `nav-added` refuses the write, `yaml` or `changed`, and the report names it; the unit ends uncommitted, as every refused write ends it, on every run that places into that config. The remedy: rewrite the config without what the reading cannot read — for a repeated key, by merging its two values, since YAML already drops the first one's — then run again (accepted with MD3 by the controller's rulings on Task 2.2's fix round 1, concern 4, and its re-reviews 2 and 3 (Departures, :235, :236), measured on 18 real MkDocs configurations holding a `nav:`, none refused; the UTF-8 case noted on Task 2.5's fix round 1, concern 2, and confirmed by its re-review 1) |
| NO-PLACEMENT-TARGET | a navigation file whose entries name pages by a path from its own directory reaches only pages under that directory: under `pages`, `summary` or `jupyter-toc`, such a file whose directory does not hold the page — a `linked_from` path, since a table path's directory holds it — is no target; and one the profile names whose directory does not hold the page is a target only where `nav-test`, run again under `jekyll-data` or `sidebars-json`, finds a sibling by a permalink or a doc id — a token, which does not prove that an entry would hold; where none can, the write is refused, failing closed | the consent names a file that is no target with its own placement line, and the unit goes on without it; where a file the profile names passes by a permalink or a doc id and no entry can name the page, `nav-added` refuses the write and the unit ends uncommitted, on every run that tries the file. The remedy: add the page's entry by hand once the page is committed; for a file the profile names, take it out of `documentation_paths`, run again, and add the page's entry there by hand once the page is committed (accepted by the controller's rulings on Task 2.3's re-review 1 (I3), on its fix round 2's concern 1, and on its re-review 2 (M2, its edges accepted as measured), F4-D4's dated lines of 2026-12-09) |
| WHY-UNDO-COPY (FH §6.4, which F1 owns) | what a writing agent, a lint command or a build leaves where a file of the unit stood — a symbolic link at its path or on it, something that is no regular file, or a second name, a hard link — is left as it stands, since §6.4 writes no restore through it or into it and moves no created file through a linked directory: the edited file is not put back, and the created file stays where it stands, in `/docs-write`, `/docs-verify` and `/docs-capture` | the report names each path not restored or not moved, what stands there — a link by the first path found to be one — and the copy it kept; `/docs-verify`'s by-hand line says what to replace or remove before its page's copy goes back. The remedy: replace or remove what stands there, then put the copy back by hand (accepted by the controller's rulings on Task 2.3's review (I2), its implementer's concern 2 and re-reviews 1 to 5 (FH §6.4, as amended; Departures, :241)) |
| DOCS-WRITE-DOCPATHS | the filter leaves out files, not words about them: it keeps, as the scanner wrote them, a theme's `theme` and `error`, a kept evidence entry's `note` and `symbols`, and `prep.refresh_note`, any of which may still mention a page; and where no content root or `documentation_paths` entry is left but `.`, the whole repository, it removes nothing, so a page the scan returns can still ground a claim | none the run prints: the report names only the paths removed, and the `/docs-write` page's *Limits* states the limit. The remedy: where the content root is the whole repository, name the documentation's own files in `documentation_paths`; and read a drafted page's claims against its `evidence:` entries before it is verified (accepted by F5-D3 (its *Risks*: a root of `.` is skipped, or every code path would go) and by the controller's rulings on Task 2.4's fix round 1 (the kept `note` and `error`) and its re-review 2 (the kept text named by class)) |

*Amended 2026-12-08 by the final review of batch 1, M4: the three rows after the 2.36 row — the `--separate-git-dir` linked worktree, a partial clone's other refs and the resumed capture — come from the controller's rulings, and each sign and remedy is the one `docs/superpowers/to-fix.md`'s* Accepted *gives.*

*Amended 2026-12-08 by the controller's ruling on Task 2.1's measurement: the rows after NO-PLACEMENT-TARGET's first, a renamed `SUMMARY.md` and a percent-encoded path, come from it, the TOML row from its ruling on Task 2.2's review (Departures, :232), the `profile` title row and the lexer's row from its rulings on Task 2.2's round-1 concerns 3 and 4, the lexer's row completed and the Markdown row added by its rulings on Task 2.2's re-review (N3, and ruling A). The second states the case a run can meet: the ruling named a new page whose path holds a character the file percent-encodes, which the page-path class keeps from arising, so the case is a sibling's.*

*Amended 2026-12-09 by the controller's rulings on Task 2.2's re-review 2: the lexer's row now refuses the whole file, not the lines after the line it names, and the row after it, a key twice in one mapping or a key the reading cannot read, is new (M1); the Markdown row's list opens with "for example", since more lines than it names make a file no plain summary (N1). By its rulings on re-review 3, the key row names the merge key `<<` (M1), leaves the keys that stop the reading to the lexer's row, which now names a flow collection as a key, `yaml` (N1), and says that any two typed keys count as equal (N2).*

*Amended 2026-12-10 by the controller's rulings on Task 2.6's report, concerns 1 and 2, and on its review, M3. The `profile` title row, the lexer's row, the key row and the Markdown row each say, in their sign, that the unit ends uncommitted, and give the remedy `/docs-write`'s refused-write line and its page give — rewrite the file, or, for a file the profile names, take it out of `documentation_paths`, then run again, an entry added by hand only where the file was taken out, since after a rewrite the next run places it — in place of a bare "add the page's entry by hand", which a unit that ends uncommitted cannot follow; and the lexer's row says that a navigation file not strict UTF-8 fails `nav-test`'s `form` at the consent first. The five rows after the TOML row are the limits the 1.52.0 CHANGELOG's *Known limits* and the `/docs-write` page's *Limits* state that had no row here, each naming the decision or the ruling that accepts it: MD3's cost, a `nav:` config the reading cannot read, the reach of a path from a file's own directory, what a writing agent leaves in the way, and the filter's kept text. `docs/superpowers/to-fix.md`'s* Accepted *takes a bullet for each, as for every row of the entry; and the section's opening sentence names the filter's row as the one whose sign no line of a run shows.*

RELEASE-PAGE-STALE (F6-D8) is not a residual of an entry this batch closes: it is a new entry, DOC-D-G2's.

## The GIT-G1 edits

**Approved by name** on 2026-12-06. Each is re-derived against the tree at batch 3's landing, since `main` moves. `/docs-write` drafts from what the default branch holds (MD4), and passes over or stops on a unit with nothing there to draft from (the ruling on N6). It runs no `require-on-main` on `release-notes.md` and reads no state of its handoff; edit 1's notes say what that leaves standing.

1. **PH:472, §4.0's register row for `release-notes.md`.**
   - Before: "… `/docs-workflows:docs-audit` reads the drafts under `$SPECS_PATH` for its `release` kind — at the specs repository's `HEAD`, so a declined draft is missing from it — and `/dev-workflows:ready` reads a PRD folder's file from `<default-ref>` alone, counting a dev-stage draft toward the PRD's *Release Preparation* stage only once it is there: the two readers for which "what reads it reads your working copy" does not hold, which `/docs-workflows:release-notes` Phase 8 step 1a names in its line above the array. None gates on it, and §3.4 names no row for it"
   - After: "… `/docs-workflows:docs-audit` reads the drafts under `$SPECS_PATH` for its `release` kind — at the specs repository's `HEAD`, so a declined draft is missing from it — `/dev-workflows:ready` reads a PRD folder's file from `<default-ref>` alone, counting a dev-stage draft toward the PRD's *Release Preparation* stage only once it is there, and `/docs-workflows:docs-write` reads the drafts a `release` unit's evidence names from `<default-ref>` alone, so a declined draft is missing from the *What's new* page it drafts, and a version none of whose drafts is there yet has nothing it can draft from: the three readers for which "what reads it reads your working copy" does not hold, which `/docs-workflows:release-notes` Phase 8 step 1a names in its line above the array. None gates on it, and §3.4 names no row for it"
   - The added clause, "and a version none of whose drafts is there yet has nothing it can draft from", names N6's case. It is needed: without it, "a declined draft is missing from the page it drafts" would imply a page is always drafted. It describes what the approved reader does, as the row already describes the consequences for `/docs-audit` and `/ready`; it binds no producer or consumer, adds no gate and changes no class.
   - **"None gates on it" stays**, on what is true: no consumer runs `require-on-main` on `release-notes.md` or reads the state of its handoff, and `/docs-write` finds no content at `<default-ref>`. PH:435 defines the advisory class as "nothing stops **because of the decline**", and says a consumer's refusal of what it finds inside the artifact "is a different question from whether the artifact reached the default branch". **One stop follows all the same**: where every draft of a version was declined, `/docs-write <unit-id>` stops on that unit, for the content the decline left absent. The controller's ruling on N6 reads that as a refusal of content, not a gate. The pull request's GIT-G1 section names this clause, before and after, with PH:435 quoted exactly, so the maintainer can read it otherwise.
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
| 1 | whether a backlog run fetches | BR:95 (kept), FH:151, FH:161 (both sites), BRUN:5, the three docs pages |
| 1 | which refs and worktrees `moved --records` reads, and how many | BL:93-104, DC:23 of the `/docs-capture` docs page, its *Limits*, DW:136, S3:534's history line |
| 1 | the caps on the base's read | BL:52, :69, :464-465 |
| 2 | who reads `documentation_paths` | PS:140, KD §1, three docs pages |
| 2 | where a drafted page's navigation entry goes | DW:172, UB:40, the `/docs-write` page |
| 2 | the family's documentation paths | KD:36-63 |
| 3 | who renders a *What's new* page, and how many per release | ST:73 (whole paragraph), ST §3.10, CM:33, `ia-planner`:48, DW:100, DV:156, DC:126, the route page, RAT:759 |
| 3 | which specs documents a backlog run reads | BKR:19, BR §3 and §8, DW:519, RAT:759 |
| 3 | the readers of `release-notes.md` | PH:435, PH:472, RN:786, RN:791, RNT §1, `.claude/rules/release-notes.md`:35, `workflows-core/docs/family-map.md`:169 |
| 3 | a release surface's title | `agents/docs-auditor.md`:72, its handoff, `agents/ia-planner.md`:42 |
| 4 | who changes an existing walkthrough step, and whether a copy is taken | S2's Goal 3, EC:164, DV:220, DV:418, DV:520, DV:824, WC's *Hard rules*, BL:426-427, BF:148 ("is mended by hand first"), the `/docs-verify` page |
| 4 | what `verified` asserts for a user page | EC:23, EC:63, BF:113, BF:119, BF:132, BKR:21, the route's step 6 |
| 4 | what sends a user unit to the unresolved exit, and the token's cases | DV:155, DV:220, DV:518, BF:148, BKR:21, FH:178, FH:222, the `/docs-verify` page's *Limits* |
| 4 | a walkthrough's top-level keys and step count | EC:114-115, EC:137, EC:196, BL:222, DV:174, DV:430, WC:49, WC:151, DC:1700 |
| 4 | what a `coverage` entry carries | UB:114, UB:176, UB:190, UB:196, UB:286, WC's *Output* |

The exclusivity probe (refinement 3) runs over "only", "never", "no command", "by hand", "pasted", "reads only" and "the two readers".

**Budgets**, measured with `LC_ALL=C.UTF-8 wc -m` at the base:

- `CLAUDE.md`: 35,845 of 36,000. No count changes. The one possible edit is CLAUDE.md:99's rules-table row, which names `docs-workflows-backlog.md` and `-backlog-map.md` and gains `-backlog-map-2.md` on a split (below), about 20 characters.
- BKR: 17,592 of 20,000. Batches 1, 3 and 4 add about 900 characters.
- BKM: 19,378 of 20,000. The `/docs-write` and `/docs-verify` map lines grow in batches 2 to 4. Where an edit would pass 20,000, a map line moves first into a new `.claude/rules/docs-workflows-backlog-map-2.md` sharing BKM's `paths:`, as BKR was split out of `.claude/rules/docs-workflows.md`. The same commit edits CLAUDE.md:99's row and BKR:11's pointer to name it.
- `.claude/rules/plugin-updates-coupling.md`: 18,747 of 20,000. Batches 1, 3 and 4 each add one bullet, about 600 characters each. Where that would pass 20,000, its oldest bullets move to a new history file, as `plugin-updates-coupling-history-2.md` holds earlier ones, and the pointer in `.claude/rules/plugin-updates.md` names it.
- `.claude/rules/workflows-core-git.md`: 19,763. This batch does not edit it.

## Release shape

**Four batches, each released on its own.** Each is a minor of `docs-workflows`. Batches 1 and 3 are also patches of `workflows-core`, for prose alone. No other plugin changes. Version numbers are taken at each landing, since other work merges meanwhile.

| Batch | Entries | Plugins | Why in this order |
|---|---|---|---|
| 1 | F1, F2, F3 | `docs-workflows`; `workflows-core` (BRUN's consumer list and `session-hygiene` §7) | the smallest; centred on BL; F2-D1's fetch serves F3 |
| 2 | F4, F5 | `docs-workflows` | its first task is F4-D2's measurement; before batch 3, since both edit DW Phase 2 and a release page is placed by it |
| 3 | F6 | `docs-workflows`, `workflows-core` (PH, the family map) | the two GIT-G1 edits |
| 4 | F7, F8 | `docs-workflows` | the largest; both change the walk, EC §4 and §5, and BL's walk verbs, so the walkthrough's shape changes once; its first task is F8-D3's measurement |

Batch 4 releases once, F7 and F8 together, so the walkthrough's shape changes once. Its tasks put F7 first only so that F7's review does not wait on F8's measurement. The one exception is F8-D3's stop: where two rounds of tightening do not bring misclassification to 1 in 10, batch 4 releases F7 alone, F8 returns to the maintainer, and F8-D3's first row says exactly what is left.

Each batch takes the family's review routine: a review per task, a final review, and an independent review of the whole diff before its pull request.

**Coupling**, one bullet each in `.claude/rules/plugin-updates-coupling.md`:

- **Batch 1, two plugins.** `workflows-core`'s edit is BRUN's consumer list and `session-hygiene` §7 — §7's list of the calls whose git output is read redacted or not at all, and its tests for an `origin` that print none of git's output, each naming BR §4's, its origin test in the form the final review's M1 gave it (Departures, :218 and :220). Either side older breaks nothing; update both together.
- **Batch 3, two plugins.** With newer `docs-workflows` and older `workflows-core`, PH's register and class table, and the family map, do not name `/docs-write` as a reader. No program reads them at run time, so nothing breaks; a producer's prose is incomplete. The reverse names a reader not yet installed, which is harmless. Update both together.
- **Batch 3, two machines.** An older `docs-workflows` on another machine sharing the documentation repository runs an older `docs-auditor`, whose `/docs-audit --refresh` gives a new `release` surface a free-text title. A newer `/docs-write` finds that title outside `VERSION`, or naming no heading, and passes the unit over, or stops, with a hand-edit remedy. Every machine that runs `/docs-audit` on that repository updates `docs-workflows` together.
- **Batch 4, two machines.** An older `docs-workflows` on another machine sharing the documentation repository reads a walkthrough holding `attestations:`, a `renamed` or `gone` result, or no step, as out of shape (`top-key`, `result`; EC:114-115), or refuses it (DV:174), and names a remedy that is wrong. Every machine that runs `/docs-verify`, `/docs-write` or `/docs-capture` on that repository updates `docs-workflows` together. Where F8-D3's stop fires, this bullet names `renamed` and `gone` alone, and F8's release writes a second.

## The to-fix, feature-gaps and to-test updates

**TF.** Each entry is deleted in the commit that fixes it (TF:3). Each residual in *Residuals* moves to TF's *Accepted — known, not to fix* (TF:340), with its observable sign, in the same commit (MD9). TF gains RELEASE-PAGE-STALE in batch 3 (F6-D8), owned by DOC-D-G2. A new item any batch's review leaves is added, as each batch adds what its review leaves. The DOC-D-G1 section's opening paragraph gains one sentence per batch, as each earlier batch added one.

**Feature-gaps.** The DOC-D-G1 heading and row in `docs/superpowers/reviews/2026-10-26-feature-gaps-review.md` gain this design, then each batch's version. DOC-D-G2's heading gains two notes: `/docs-drift`'s backward edges must re-read F2-D2's order; and RELEASE-PAGE-STALE is its.

**`docs/superpowers/to-test-on-real-project.md`** gains one live check per batch:

1. a `--next` run in a shallow clone whose base drafted a unit, passing it over;
2. a non-scaffolded mdBook or Jekyll repository, a drafted page placed in its navigation file;
3. a `release` unit drafted from two PRD folders' drafts, placed under its major's hub and built;
4. a walk that retargets a renamed control, and an `explanation` page walked and attested to `verified`.

## Risks across the batch

- **Four releases in a row** each touch DW, DV or DC, and each edits a shipped command. Each batch's fixtures, the self-test, and a re-run of the earlier batches' fixtures are the check.
- **The walkthrough's format changes once, in batch 4** (F7, F8), as one self-test change and one cross-machine coupling — twice only where F8-D3's stop fires.
- **The fetch (F2-D1)** adds a capped network call, before the consent, to every backlog run that reaches one.
- **`verified`'s meaning widens** (F8). The walkthrough records which claims were attested, and how each was known.

## The maintainer's decisions

The maintainer answered each of revision 2's nine questions on 2026-12-06, choosing the recommended option each time, and approved a tenth point the re-review raised, MD8(c). The body is written for each. What was not chosen is one line each.

| | The decision, 2026-12-06 | Where the body holds it | Not chosen |
|---|---|---|---|
| **MD1** | Fetch `origin` once before the base read, capped at 60 seconds, its output discarded, its failure reported and never a stop | F2-D1 | no fetch, the consent asking the person to fetch first |
| **MD2** | `--next` and `--batch` stop where the base's own backlog cannot be read | F2-D2 | going on with a warning, as today |
| **MD3** | Both: the added-lines test binds every placement target that is no page, existing `nav:` configs included; and an internal unit's entry goes only into a navigation file under the content root's `internal/` tree | F4-D3 test 5, F4-D4 | binding only the new navigation files, and admitting internal entries to any |
| **MD4** | A `release` unit is drafted from what the default branch holds, each absent or lacking file named with its cost | F6-D1 | refusing while any draft file is absent, a gate on an advisory artifact |
| **MD5** | One page per release version, under `whats-new/v<MAJOR>/`, the per-major page becoming the hub | F6-D8 | regrouping `/docs-audit`'s surfaces per major and filling the per-major page |
| **MD6** | No Opus review of a `release` page | F6-D6 | `doc-reviewer` under the release brief, grading what the run wrote |
| **MD7** | STEP-RETARGET includes the removal half | F7-D3, F7-D4 | retargeting alone |
| **MD8(a)** | A claim only another role can observe (class 4) is not attestable | F8-D1 | attesting it, the basis naming the role |
| **MD8(b)** | Each claim is attested on its own; one basis never covers many | F8-D1, F8-D3 | a batched question with one basis |
| **MD8(c)** | *Can't tell* ends the walk with `[claims-unresolved]` in a record commit holding the walkthrough and the backlog, reversing BKR:21's "takes no token" for that end | F8-D6 | a resumable end with no token |
| **MD9** | Each residual moves to TF's *Accepted — known, not to fix*, with its observable sign | *Residuals*, *The to-fix updates* | narrowed TF entries |

**The controller's ruling on N6**, the same day: a `release` unit none of whose drafts is on the default branch — or none of whose files there holds its version — is **not actionable**, since there is nothing to draft from. `--next` and `--batch` pass it over with that reason; a `<unit-id>` run stops naming the files. It refuses for lack of content, not because a handoff has not merged: no consumer runs `require-on-main` on `release-notes.md` or reads its handoff's state, so PH:435's advisory class and "None gates on it" stay. Where every draft of a version was declined, a `<unit-id>` run does stop, for the content the decline left absent; *The GIT-G1 edits* names that for the maintainer. F6-D1 holds the ruling.

## What is left to the builder

- **Wording**: each new stop code's line; the question texts around the fixed arrays; the decline and consent lines.
- **BL**: the JSON of `base.presumed`, `base.why`, `base.dropped`, `records.unread`, `records.outside_class`, `records.worktrees` and `records.unreadable_worktrees`; the verbs `release-drafts`, `walk-retarget`, `walk-remove`, `walk-restore`, `walk-attest` and `walk-record --attestation`, with their exits; EC §4's new out-of-shape reasons; the self-test's cases, a forced small budget among them.
- **The programs**: the sibling test (F4-D3); the added-lines test (F4-D4); the release page's program, its convention read, the page test and the index program (F6).
- **F4-D1's table**, as F4-D2's measurement leaves it.
- **F5-D3**: where `code-scanner`'s handoff already carries a field that excludes paths, using it instead of filtering the return.
- **UB §3.5**, the placement-only release brief's text.

**Fixtures, as traced runs**, beyond each section's tests: each earlier batch's fixtures re-run after each later batch; a `--batch 3` mixing a `release` unit, a page placed in a navigation file and one placed by regenerate; a walk that both retargets a step and attests a claim, ended by *Stop* and resumed.
