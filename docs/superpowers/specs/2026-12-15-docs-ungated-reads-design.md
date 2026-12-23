# The small docs-workflows batch — DOCS-UNGATED-READS, NO-REF-WORDING, the profile's untracked copy — design

Date: 2026-12-15. Status: **approved by the maintainer 2026-12-23, all fourteen recommendations; narrowed the same day by revision 5**, which says what is left to build. Below revision 5, the text is revision 4 as approved, and every `file:line` there is at `origin/main` `26616f10c` (`docs-workflows` 1.55.0, `workflows-core` 1.114.4, `product-workflows` 3.99.10, `dev-workflows` 4.73.3), re-found by phrase.

**Revision 5 — what is left (2026-12-23, measured at `origin/main` `2e848a580`: `docs-workflows` 1.56.6, `workflows-core` 1.121.0, `product-workflows` 3.101.0, `dev-workflows` 4.73.12).** While revision 4 waited for approval, the docs-workflows to-fix release (`docs-workflows` 1.56.0, merged 2026-12-18 to 2026-12-19) closed DOCS-UNGATED-READS and NO-REF-WORDING, and GIT-G1 Part 3 batch 2b shipped the suffixed own branch. **Only the items in the second table are built. Where revision 4 and what shipped differ, what shipped stands**: it shipped under the maintainer's own answers of 2026-12-15.

| Already on main | How it shipped |
|---|---|
| D1.1 and D1.2's reads, D1.3's default-branch read, D1.4, D1.5, D1.6, D2 | `docs-workflows` 1.56.0. `in its folder and on no ref` counts 0 outside the CHANGELOGs |
| Q1, Q1b, Q2, Q3, Q5, Q12 | the same release with `workflows-core` 1.114.6. Q3 covers `prd.md` alone, on a branch `branch-key` resolves to the PRD |
| Q4 | as the sentence, revision 4's stated alternative, in `/create-prd`, `/update-prd` and `next-phase-offer`. Not reopened |
| Q11 | `/document` and `/release-notes` read each file where it stands, and `/docs-audit` skips |
| Q13, and the SUFFIX-CHAIN lead's rule-3 half | GIT-G1 Part 3 batch 2b (`phase-handoff` §6.1 and §2.2 rule 4) |
| A `prd.md` in the folder that has not landed | a `Landed copy:` line and a report line, never a stop. So `DOCUMENT_PRD_NOT_LANDED`, `RELEASE_NOTES_PRD_NOT_LANDED` and Q3's landing are **not built** |

| # | Left to build | The answer it follows | Measured |
|---|---|---|---|
| L1 | The docs profile's *A pull the redaction stops* step 1 reads an untracked copy by its blob, and step 4 says an untracked profile blocks the pull whatever its bytes | D3, Q8 | the schema's step 1 still runs `diff --quiet` alone, and step 4 still hedges |
| L2 | `document-lineage` §6 step 6's checkout test: dropped for `/document`; kept for `/release-notes` only for the `prd.md` it reads from its own branch, comparing `<default-ref>` with HEAD | Q7 | the text still says "the caller writes from the checkout's copies", which is false since 1.56.0, so `current` is withheld over a copy no run read |
| L3 | `/conformance`'s offers of `/document` and `/release-notes` carry `<merge-clause>` where its handoff carried a document they read at the default branch | Q9 | its Phase 7 still says "the two documentation commands gate none", and so gives no clause |
| L4 | `/release-notes`' `run_phase` reads the presence of `specification.md` and `design.md` in the copy Phase 3 reads | Q6 | still a working-tree glob |
| L5 | The commit scan's `workitem_key` tokens are read from the copy the run reads, in both commands, and `phase-handoff` §5 rule 2 names the read | Q10, Q1 | both still say "read off a folder this run resolved or listed" |
| L6 | On a read-only specs mount, `/docs-write`, `/docs-verify` and `/docs-audit` resolve `<default-ref>` by `specs-repo-git` §3.2 with no fetch | Q14, D1.3 | in a scratch repository with `.git` unwritable, `start` returns `gate: read-only` and `default_ref: null` while `origin/main` resolves. `/docs-audit` now skips its whole specs inventory there, which it read before 1.56.0 |
| L7 | `DOCUMENT_NO_PRD` and `RELEASE_NOTES_NO_PRD` look on the refs before they name `/create-prd`: a `prd.md` on the default branch or on a plugin branch gets that copy's landing or switch, never a second PRD | D1.1's *it never names `/create-prd`* | both test the file's presence in the working tree alone |

**Release, revised:** patch releases of `docs-workflows` (L1, L4 to L7), `workflows-core` (L2, L5) and `dev-workflows` (L3); `product-workflows` is not touched. The versions are taken at build time above `origin/main`. **GIT-G1 edits left:** L5's one clause in `phase-handoff` §5 rule 2, approved by name as Q1. Section 9's tests 1, 6 (the offer), 7, 10 (the read-only mount), 10a and 11 still apply, and so does the lineage half of Q7.

**Revision 2** answers the Fable review of revision 1 (`f04482b9c`; `.superpowers/sdd/2026-12-15-docs-ungated-reads/design-review.md`, verdict *Revise*) under the controller's rulings (`design-rev2-brief.md`, same directory):
- **C1.** Q3's exception is now defined by what the handoff carries: HEAD's committed copy on any unmerged `prd/` branch of the PRD folder, suffix included, with those paths in `inputs_read`. Row B is dropped as its precedent. The suffix state is added to the measured states and the tests.
- **I1.** Q4 is widened to `/update-prd`. A new Q9 covers `/conformance`'s offers. Every "gates nothing" sentence is listed, and `dev-workflows` joins the release.
- **I2.** The `workitem_key` read is now Q10, recommended to move.
- **I3.** The copies directory follows `/ready`'s form, made per brief and removed on return. That is now a decision, not a question.
- **I4.** The stops cite the "needs its landing" form and *The first missing document*'s state read. Their place, `emit-block` and the closed lists are decided.
- **I5.** The truth-edit list is completed.
- **I6.** Q7 says which half of LIN goes. The coupling bullet names the wrong report.
- **I7.** The second profile misread is added.
- **Minors and Nits.** Each is answered where its section stands. The review's question 4 is now Q11.

**Revision 3** answers the Opus re-review of revision 2 (`e9a6721f0`; `design-rereview.md`, verdict *Revise (short)*) under the controller's rulings (`design-rev3-brief.md`):
- **Issue 1.** A null `default_ref` in the start JSON is a read-only mount, not row G (measured, section 3.5). `/docs-audit` resolves `<default-ref>` by §3.2 there, with no fetch. Q11 is narrowed to a `<default-ref>` that does not resolve, and split by command. D1.3 states what `SKIPPED` costs.
- **Issue 2.** New Q13 (GIT-G1, by name): widen PH §6.1's own-branch clause to rule 4's suffix. The callers it reaches are listed and re-read, with a test variant.
- **Issue 3.** The uncommitted `prd.md` on the Q3 branch is settled. HEAD's copy is read only where HEAD holds one of its own. Where neither HEAD nor `<default-ref>` holds one, the stop's landing commits onto HEAD's branch, a departure from *Naming a landing* that is now part of Q3.
- **Minors 4–10 and Nits 11–14.**
  - Q4 names its mechanism.
  - CPRD:990–993 joins D1.8.
  - Q10's token comes from the copy read, and its cost is stated.
  - D1.1's state read is the per-document read.
  - D1.2 orders the Q3 test first and names RN:84.
  - Section 10's Epic bullet is folded into D1.1.
  - Q7 compares `<default-ref>` with HEAD on the Q3 branch.
  - Non-GIT-G1 fixes are called corrections.
  - The `/ready` precedent is worded as it runs.
  - The coupling bullet gains its missing direction.
  - Q9 and D1.2 are reconciled.
- **The `-2` revision HEAD is not on** stays a risk, with a TF lead for GIT-G1's owner (section 8).

**Revision 4** answers the scoped re-check of revision 3 (`27124c99c`; `design-rereview2.md`: all 14 issues addressed, Q13's reach holds, five Minors and two Nits) under the controller's rulings (`design-rev4-brief.md`):
- **A.** UPRD's judgement marker stays on Q4's second-array rows, beside the clause.
- **B.** The Q3 branch's landing stops at the commit. The re-run's own handoff pushes and opens the pull request.
- **C.** That landing is scoped to row F; a `prd.md` on another plugin branch, or nowhere, takes its ordinary stop.
- **D.** Q13 lists every PH:752 sentence it re-words, with the new text.
- **E.** New Q14: the backlog runs on a read-only specs mount, measured (*Q14's population*).
- **F.** Q13's approximation bullet names the shared prefixes.
- **G.** Q3 says where its landing departure is written.

**Abbreviations.** Paths are under `plugins/docs-workflows/` unless named.

| | Path |
|---|---|
| **DOC**, **RN**, **AUD** | `commands/document.md`, `commands/release-notes.md`, `commands/docs-audit.md` |
| **PS**, **FH**, **BR** | `references/docs-profiles/docs-profile-schema.md`, `references/finish-and-handoff.md`, `references/docs-iteration/backlog-run.md` |
| **PH**, **CMP**, **LIN**, **NPO** | `plugins/workflows-core/references/` `phase-handoff.md`, `components.md`, `document-lineage.md`, `next-phase-offer.md` |
| **CLF**, **CPRD**, **UPRD** | `plugins/product-workflows/references/coverage-ledger-format.md`, `…/commands/create-prd.md`, `…/commands/update-prd.md` |
| **CONF** | `plugins/dev-workflows/commands/conformance.md` |
| **TF** | `docs/superpowers/to-fix.md` |

**GIT-G1** owns PH and `specs-repo-git`. A **truth edit** makes a GIT-G1 sentence true again after this batch's approved change made it false; the program's standing approval covers it, each named in the pull request. Every other GIT-G1 edit is an open question below, for approval by name. A **correction** is the same kind of fix to a sentence outside GIT-G1, which needs no approval.

## 1. Intent and why

`workflows-core:phase-handoff` §5 rule 2 says a consumer of a gated deliverable either gates it with `require-on-main` or reads it only as `<default-ref>` holds it, save the reads that rule exempts with a reason. Fix batches B67 to B72 brought every other plugin under that rule and left `docs-workflows`' share to two to-fix entries (TF:315, TF:325). A third defect, in the docs profile's redaction steps, came from B67's audit (the DOC-D-G1 to-fix ledger, *INCOMING* (1)). All three are still present at `26616f10c` (*Already fixed since TF:315 was written*, below).

Why it matters: `/document` documents, and `/release-notes` announces, requirements that may never land; `/docs-audit` enumerates architecture decisions that are on no default branch; two remedy tables name a run that will read an older ledger than the one they read; two printed lines claim more than the gate searched; and one profile step asks the wrong failed-pull question, or leaves an untracked profile staged while saying nothing is left to commit.

## 2. Goals, non-goals, anti-goals

**Goals.**
- Each read TF:315 names either reads the copy its deliverable lands beside, prints a line for a working copy it did not read, or is exempted by name with its reason.
- The two remedy tables read the slice's two files as the stops they name read them, with the *not landed* form and the landing line.
- The two restatements of PH §4.4's `prd.md` rung carry its two states.
- The two NO-REF sites say what row F knows.
- The profile's step 1 reads an untracked copy by its blob.
- Every offer, and every reason sentence, that rests on "`/release-notes` and `/document` gate nothing" says what they now wait on.

**Non-goals.**
- `_conformance.md`: it is advisory (PH:466). `/document` and `/release-notes` keep reading it from the working tree, as `source-truth` §7.8 and the conformance handoff's array promise.
- `implementation.md`: a session file, not a gated deliverable.
- The lineage check's own reads: they are report-only (§5 rule 2's class). Q7 changes only which caller runs its checkout test.
- The scan tokens' **keys**: a folder's `key:` is resolution, read as `addressing` §4 reads a carrier. The `workitem_key` tokens are Q10.
- A profile pull that fails over an untracked profile the redaction did **not** rewrite: PS:30's steps exist only for a pull the redaction stops.

**Anti-goals.**
- No new `require-on-main` gate or PH §3.4 row. A gate's rows D/E would stop `/release-notes` on its own `prd/` branch (*Which states reach them*, below).
- No change to `specs-repo-git`, to any session-hygiene, feedback, follow-up or cost-emission reference, to any *Ending early* paragraph or to any end-of-run phase. Those belong to TAIL-G1.
- No blob-only comparison for the profile (CRLF under `core.autocrlf=input`).

## 3. The population measured

### 3.1 The reads, by phrase

| # | Site | What it reads, and from where |
|---|---|---|
| R1 | DOC:141–149, *A PRD folder holding no `prd.md`* | `prd.md`'s **presence in the folder** decides `DOCUMENT_NO_PRD` |
| R2 | DOC:161–189, the *A `brd-link.md`* remedy table | the slice's `brd-link.md` and `coverage-ledger.md`, and the parent's ledger, where they stand |
| R3 | DOC:289, `multi-component-test` | every `epic.md` as `worktree` reads it — no `epics_at` (CMP:56) |
| R4 | DOC:291, *A document's state, and what each state names* | already reads by PH §4.4. Lacks the rung's two states, and carries the NO-REF slot |
| R5 | DOC:72 and DOC:338–346 (the `specs` list and `specs_dir`), DOC:516–520 Phase 3 *Read the PRD folder directly* | the `specs` list from `resolve-address`'s working-tree listing; `prd.md`, the Epics and "every artifact present", from the working tree, into `folder_read` |
| R6 | DOC:1152 (`doc-planner`'s `specs_dir`) and DOC:1557 (`doc-reviewer`'s *PRD folder path*) | each agent opens the PRD folder's files itself, in the working tree. Neither agent has Bash |
| R7 | RN:135–143, RN:155–183 | as R1 and R2, for `RELEASE_NOTES_NO_PRD` |
| R8 | RN:377, RN:543–552, Phase 3 | `prd.md` (content, `change_type`, `release_notes_category`) and the focus Epic's files, from the working tree |
| R9 | RN:868, *On a BRD-route slice* | the rung restated without its two states |
| R10 | RN:213–232, `run_phase` | `specification.md`/`design.md` **presence**, globbed in the working tree. It decides the documentation-link rule and the `stage:` line that `/dev-workflows:ready` reads |
| R11 | AUD:158–160, Phase 2.5 steps 2–4 | `ref` is `git rev-parse HEAD`. The `ard.md` and `release-notes.md` paths are listed from the tree (the step names no ref for the listing), and `docs-auditor` reads them at `ref` |
| R12 | DOC:272 and DOC:552–556; RN:415–419 | the commit scan's `workitem_key` tokens, read off each folder's `prd.md` or `epic.md` frontmatter in the working tree |
| R13 | PS:32, *A pull the redaction stops* step 1 | `git diff --quiet origin/<base> -- <profile>` |

The NO-REF string is `in its folder and on no ref`. Over claim-sweep refinement 4's scope it occurs 5 times: 2 outside the CHANGELOGs, at DOC:291's slot and RN:865 (a wrap-insensitive count, every file under `plugins/`, `README.md`, `CLAUDE.md`, `.claude/rules/` and `docs/maintainers/`). The bare `on no ref` is no fit for counting: most of its 26 hits outside the CHANGELOGs are true ("on no ref of that repository").

### 3.2 Which states reach them

- **A plugin branch of the run's own unit.** This state is ordinary.
  - `/document` and `/release-notes` carry the PRD key, and the Epic's, in their run key set. So `specs-repo-git` §3.5 B3 keeps HEAD on any unmerged branch those keys name.
  - The family's own lane, PE → `/conformance` → `/document` → `/release-notes` (NPO:518), lands `/document` on `conformance/<KEY>-…` straight after that handoff. That branch can carry `prd.md`, `specification.md` or `epic.md` annotated under `## Engineering review` (PH:466, CONF:591).
  - `/document`'s `branch-check` has no prefix, so it stops only where the branch is behind (PH §6.1, *It does not*). **Today R5/R6 document from those unmerged annotations.**
- **`/release-notes` on an unmerged `prd/` branch of the PRD folder.** This is the PM's recommended route.
  - `/create-prd` Phase 6 offers `Draft the release note now — /docs-workflows:release-notes <ADDRESS> (PM) (Recommended)` with no `<merge-clause>` (CPRD:973).
  - `handoff-to-main` leaves HEAD on `prd/<KEY>-<slug>`. `/release-notes` hands off with `prefix: prd` on the same folder, so it reuses that branch (PH §2.2 rule 3), and §6.2 offers *Switch* where HEAD is elsewhere. The note rides the PRD's pull request.
  - **Here HEAD's committed copy is the copy that lands with the note.** A `<default-ref>`-only read would stop the recommended route on every run.
- **The same, on a suffixed branch.** `/update-prd` can stand on a PRD whose first `prd/` branch was squash- or rebase-merged, on a clone that still holds that branch's local ref.
  - The preflight's settle loop deletes only branches merged by ancestry (`specs-repo-git.md`:502–524), so `<name>` stays, reads merged, and rule 4 cuts `prd/<KEY>-<slug>-2`.
  - `/update-prd` offers the release-note re-draft (PH:488; NPO:208). `/release-notes` then stands on `-2`.
  - Rule 3 tests `<name>` alone (PH:95), so the handoff cuts `-3`, at HEAD only where §2.2's stack test finds a path of `inputs_read` that `-2` changed. **Today that works only because a working-tree read puts `prd.md` in `inputs_read`.** The re-review measured this with `specs-git.py` in scratch repositories: `branch-merged` on the kept `<name>` reads merged, and `handoff-diff --fork` over `release-notes.md` and `prd.md` reads `differ: true`, while over `release-notes.md` alone it reads `differ: false`.
  - **`branch-check` disagrees.** PH §6.1's *It does* clause (PH:749) counts a branch as the run's own only where HEAD is *exactly* `<name>`, or carries another prefix. So on `-2`, where the default branch changed a path under the root after `-2` was cut, its stop tells the run it builds nothing there: switch to the default branch and re-run. Following that stop drafts the note from the pre-update PRD (Q13).
- **A `prd/` branch of the PRD folder that holds no `prd.md`.** On the idea route `/prd-ground` hands off on `prd/` (PH:256). A `/create-prd` on that branch whose handoff is declined leaves HEAD on `<name>`, with `prd.md` only in the working tree. HEAD's copy is then no copy at all (D1.2).
- **A PRD revision committed nowhere.** `/update-prd`'s handoff can be declined or fail over a PRD the default branch already holds. `prd.md` is then on `<default-ref>` and differs in the working tree: no stop fires, and any default-branch read drafts from the pre-update PRD.
- **Other branches.** G1 (any dirty OTHER path), a run typed mid-run, a refused switch, `status` unlisted, `misrooted`, and G2 (a person's own branch) each leave HEAD off the default branch. This includes keyless runs, which reach `/docs-audit` (R11): its B4 switches to the default branch only where no guard fired.
- **The default branch with uncommitted work.** A declined handoff, a hand edit or an unwritable `.git` leaves files uncommitted. So does a local default branch ahead of `origin`.
- **An unmerged slice allocation** (R2/R7). This is the state TF:317 names.
- **A PRD on an unmerged branch that HEAD is not on** (R1/R7). The folder test finds no `prd.md`, and the table names `/product-workflows:create-prd` — a second PRD. This is a latent instance of the rule *a not-handed-off stop names the landing, never the producer* (`docs/maintainers/rationale.md` L1).
- **An untracked profile** (R13).
  - It reaches PS:30 through `/document` Phase 6.2 step 1, `/docs-brand` Phase 7 step 2 and `/docs-profile` Phase 5 step 2. It does not reach through the backlog runs: FH:164 (§6.1) requires the profile tracked before any pull.
  - The likelier form is a never-committed profile, which `origin` lacks. The other form needs a teammate to have committed the same redacted bytes.
  - Both need the redaction to have rewritten the profile and the first pull to have failed. The population is small, and the fix is one step.

### 3.3 Measured: the profile's compare (git 2.56.1, scratch repositories)

| Case | `diff --quiet origin/<base> -- <p>` (today) | Hybrid: `hash-object -- <p>` vs `rev-parse '<ref>:./<p>'` | `hash-object --no-filters` | Today's steps 2–3, then |
|---|---|---|---|---|
| untracked, byte-identical | exit 1 (**reads as differing**) | identical | identical | step 4's wrong question; under the hybrid, `add` + pull exit 0, tree clean |
| untracked, CRLF, `core.autocrlf=input`, LF upstream | exit 1 | identical | **differs** | as above; `--no-filters` would also send it to step 4 |
| untracked, `origin` holds none | **exit 0** (**reads as identical**) | differs | — | step 2 stages it; where the second pull succeeds the run goes on with `A  .dev-workflows/docs-profile.yml` staged while saying nothing is left to commit. Under the hybrid it differs, and step 3 applies (both HEAD and `origin` lack it) |
| tracked, clean CRLF copy, same settings | exit 0 | (not used: the index lists it) | differs | — |

The review reproduced every row, and four more: an untracked copy that differs, an untracked link to identical bytes (the hybrid reads both as differing), and a tracked copy modified to `origin`'s bytes or not (the hybrid keeps today's `diff`).

So the right test is PH §3.2's *Worktree matches the ref* hybrid (B67, PH:288): `diff --quiet` where `ls-files --others` lists nothing, otherwise the **filtered** `hash-object` against the ref's blob, with a link counting as differing. **B78's shared form (PH:91, `hash-object --no-filters`) answers a different question**: whether removing a copy loses nothing. It would send the CRLF case to step 4, though the `add` and the pull succeed, since `git add` stores the filtered blob.

### 3.4 Already fixed since TF:315 was written — none

All five sub-items of TF:315 stand. DOC:516–520 and RN:377 read the working tree. AUD:158 reads `HEAD`. DOC:289 passes no `epics_at`. Both tables read where the files stand. `grep -c 'not landed\|allocation is not on the default branch'` prints 0 for DOC and for RN. Both NO-REF sites stand, and so does PS:32.

`git log --no-merges fcbd70ff4..origin/main` (`fcbd70ff4` wrote TF:315, 2026-12-08) over the four files lists 25 commits — among them DOC-D-G1's batches, B79, TAIL-G1's census fixes, `/fix`'s introduction and the docs push-and-PR finish. None of them changed these sites.

Three TF line citations have moved: TF:318's *about line 289* and TF:327's `document.md:289` are both DOC:291 now; `release-notes.md:865` still matches.

### 3.5 Measured: what the preflight's start JSON gives

The re-review ran `specs-git.py start` in scratch repositories (`dsr2/q11.sh`):

| State | `gate` | `specs_git` | `default_ref` |
|---|---|---|---|
| Detached HEAD | `pass` | `blocked` | `origin/main` |
| `SPECS_PATH` below the repository's top level | `pass` | `misrooted` | `origin/main` |
| Read-only `.git` | `read-only` | — | `null` |
| Not a repository | `not-a-repo` | — | `null` |
| Row G (no `main`, no `origin/HEAD`) | `pass` | — | `origin/topic`, which does not resolve |

A null `default_ref` therefore means the start resolved nothing because its gate did not pass: `_fetch` returns before `resolve_default` wherever `gate` is not `pass` (`specs-git.py`:4072–4076). Leaving aside the states that already skip (unset, not a repository), only a read-only specs mount reaches it, which `specs-repo-git.md`:331 calls "a normal state in this container setup". There the ref exists: PH §3.6 reads it with no fetch. Row G is a `default_ref` that is not null and does not resolve.

## 4. Per defect: sites, decision, form, precedent

### D1 — DOCS-UNGATED-READS

**D1.1 `/document` reads its documents at `<default-ref>` (R1, R5, R6).**
- **What moves.** Everything Phase 3 reads under the PRD folder is read with `git show "<default-ref>:./<path>"`, the Epic folders listed at that ref. That covers `prd.md`, each Epic's `epic.md`, `specification.md` and `design.md`, and every other gated deliverable. `implementation.md` and the `_conformance.md` records are the exceptions; they stay as Phase 0 and §7.8 read them. A ref read adds nothing to `inputs_read`. Each conformance entry's requirement text is taken from the copy read.
- **The `specs` list is taken at the ref** (`ls-tree` of the resolved folder at `<default-ref>`), not from `resolve-address`'s working-tree listing. So `specs_dir` is non-null only where the ref holds a specification.
- **Lines for what it did not read.** A document the working tree holds that the ref lacks, or holds otherwise, gets a `Landed copy:` line in the two forms CMP:53 prints. Each path gets one line per run, shared with CMP §3's lines for `epic.md`.
- **The copies directory** (decided, not a question). `/ready` is the precedent for the copies (ready.md:350–358). It removes them at its halt or once its Phase 5 step 4 report has printed (ready.md:644–647). This design removes them sooner.
  - **When it exists.** It is made with `command mktemp -d` under `workflows-core:run-flags` §7's `TMPDIR` when each brief is built: `doc-planner`'s at Phase 5.7, each re-invocation included, and `doc-reviewer`'s at Phase 7, the re-review included.
  - **What it holds.** Only the documents Phase 3 read at the ref, laid out as the PRD folder: `prd.md`, its `specification.md` and `design.md`, and each Epic folder's `epic.md`, `specification.md` and `design.md`. It holds no `_conformance.md` and no `implementation.md`, since neither agent reads them.
  - **Its role.** It is `doc-planner`'s `specs_dir`, at the resolved folder's level, and `doc-reviewer`'s *PRD folder path*.
  - **When it goes.** It is removed with `command rm -rf --` as the first step after that agent's dispatch ends, returned or failed, before the run reads any return, asks anything or stops.
  - **Why no *Ending early* clause.** Nothing but the dispatch stands between making the directory and removing it, so no stop or Cancel falls inside its life, and TAIL-G1's paragraph is untouched. DOC:2029's Invariants list of `mktemp` files gains it, beside `doc-writer`'s `copies.json`, which is "removed once its call has returned".
  - **Paths in the returns.** Each brief says the directory stands for `<PRD folder>` at `<default-ref>`, and asks the agent to name a PRD-folder document by its path relative to that directory. The run maps a path in a return back to `<PRD folder>/<path>`: `doc-planner`'s `requirement`'s `document`, and a `doc-reviewer` finding that cites a PRD-folder document. Triage verifies such a finding against the copy the run carries from Phase 3, never the working tree.
  - **Images.** Phase 5.6's image scan keeps the working-tree folder under its own name, since images are no gated deliverable. One name is never left in both roles.
- **The PRD's state, read once, after `branch-check`.** The read is *The first missing document*'s per-document read, *Each is read by its state* (PH:708), rows D and E included. It is **not** that rule's `prd.md` rung: the rung reads a BRD slice's ledger tests first, and on a failing slice it makes `prd.md` a gap whatever its state, so a landed `prd.md` on such a slice would become a stop. PH:708 keeps these tables "by their own rows, not through this rung". PH §6 orders `branch-check` before anything reads or gates the folder's documents (PH:727), so the state read moves after it. It has three outcomes:
  - **On `<default-ref>`.** The run goes on.
  - **On a plugin branch, or in the folder.** This is a new stop, `DOCUMENT_PRD_NOT_LANDED`. It prints the "needs its landing" form DOC:291 already prints for a document: its state in the slot's states, then the commands PH §4.4 gives its row. That is row F's in the form its HEAD test selects, with a `<new-branch>` under `prd/`, or rows D and E's with the branch and pull request found as §3.5 finds them. It never names `/create-prd`. *Naming a landing* is not the authority here: it reads only HEAD and the folder (PH:702).
  - **Nowhere.** It is `DOCUMENT_NO_PRD`'s table, which moves here with the read, its *cannot be read* form included.
  - `DOCUMENT_NO_PRD`'s *no PRD folder above the Epic* form (DOC:191–195) is a placement stop and stays before `branch-check`.
  - **Both stops are user halts.** They report the operator's tree, so `emit-block` does not fire, as for the step's other stops (DOC:91–92).
  - **The closed lists.** DOC:34's closed list of step 1's stops gains `DOCUMENT_PRD_NOT_LANDED`. DOC:87's *before anything else in this phase runs* is re-worded for the two stops that now follow `branch-check`.
- **Where there is no other copy.** That is `$SPECS_PATH` unset or empty, a specs tree that is no git repository, or a folder outside the work tree. Each file is read where it stands, and no line is printed. Where `<default-ref>` does not resolve, see Q11.
- **A focus Epic whose folder the ref lacks.** The run goes on. `Landed copy:` lines name each of its documents as not on the default branch, and Phase 9's *Assumptions & limitations* says the Epic was documented from its commits and the PRD alone. Under Q10 no `workitem_key` is read for it at the ref, so the scan takes the Epic's key alone.
- **Precedent.** `/dev-workflows:implement` Phase 1.7 and `/dev-workflows:ready` Phase 2 (B70 `d3e5079d2`), the nearest equivalent: a non-producer reading a PRD folder for content. `/ready`'s copies for `readiness-reviewer` set the agent form. The not-landed stop follows `/epics`' `EPICS_PRD_NOT_HANDED_OFF` in naming the landing and never the producer. §5 rule 2 already lets a `<default-ref>` reader stop where the folder holds a copy the ref does not (`/brd-split`, `/brd-interview`, `BRD_PACKAGE_ROUNDS_NOT_LANDED`).
- **Why not a gate.** `/document` hands nothing off in the specs repository, and a gate would add PH §3.3's repair offer and stops for no reader's benefit.

**D1.2 `/release-notes` reads at `<default-ref>`, save on an unmerged `prd/` branch of the PRD folder (R7, R8).**
- **The rule is D1.1's**, for `prd.md` and the focus Epic's files, and for `change_type`, `release_notes_category` and each conformance entry's `requirement_text`, all taken from the copy read. The same goes for its PRD stops, as `RELEASE_NOTES_PRD_NOT_LANDED` and `RELEASE_NOTES_NO_PRD`: one state read after `branch-check` (RN:209), so §6.2's *Switch to `prd/<KEY>-<slug>`* is asked first. They are user halts. RN:197's closed list gains the new stop, and RN:84's *stops here*, the counterpart of DOC:87, is re-worded, since `RELEASE_NOTES_NO_PRD` moves out of step 1 to after RN:209.
- **The order inside that read: the Q3 test comes first.** The run tests whether HEAD is the Q3 branch, and reads HEAD's copy there, before the state read. Otherwise the state read would find `prd.md` on a plugin branch and not on `<default-ref>`, which are rows D and E, and stop the PM route.
- **The exception (Q3), defined by what the handoff carries.**
  - **When.** HEAD is an unmerged `prd/` branch of the PRD folder: the name §2.2 gives `prefix: prd` and that folder, with or without rule 4's `-<n>` suffix, which `branch-merged HEAD` reads unmerged. The run tests that name against the one it builds from the folder, as §2.2 builds it, never by a looser pattern.
  - **What it reads.** Each file is read as **HEAD** holds it, `git show "HEAD:./<path>"`, **only where HEAD's branch holds a copy of its own** (PH:700's read: `cat-file -e "HEAD:./<path>"` exits 0 and HEAD's copy differs from `<default-ref>`'s). **Those paths are passed in `inputs_read`.** Where HEAD's copy is `<default-ref>`'s, the two reads are one, and the run reads it as D1.1 does.
  - **Where HEAD holds no `prd.md`.**
    - Where `<default-ref>` holds one, the branch was cut before the PRD landed, and §6.1 stops the run as behind before the read is reached: with Q13, by the merge remedy on a suffixed branch too.
    - Where `<default-ref>` holds none either, the state read decides, as everywhere else. Only its row-F case changes on the Q3 branch.
      - **In the folder** (row F: untracked, or staged and never committed): `RELEASE_NOTES_PRD_NOT_LANDED`, and its landing **stops at the commit**. It prints row F's opening `add -f` and `commit` onto HEAD's branch (PH:698's form for a file HEAD holds), then *re-run `/release-notes`*. That run reads HEAD's copy, and its own handoff reuses the branch (rule 3), or stacks on it, pushes it, and opens or finds the pull request. Rows D and E are not printed: their tail, "merge it, and re-run", would make the PM merge the PRD before drafting, and the note would no longer ride that pull request.
      - **On another plugin branch**: `RELEASE_NOTES_PRD_NOT_LANDED`, with rows D and E for that branch, as the state read gives them.
      - **Nowhere**: `RELEASE_NOTES_NO_PRD`.
    - **This departs from *Naming a landing*.** Where HEAD holds no copy of its own, that rule takes the files form, which cuts a new `prd/…-<n>` at `<default-ref>`. The re-run would then meet §6.2's *Switch to `<name>`* and, after it, rows D and E on the new branch: a loop.
    - **The departure is part of Q3** and approved with it, since it exists only on the Q3 branch.
    - **Where it is written (G).** Recommended: one PH §4.4 sentence under *Naming a landing*. On the branch a caller's handoff reuses or stacks on, under §5 rule 2's `/release-notes` exception, a file the folder holds that HEAD and `<default-ref>` both lack is landed by row F's opening commit alone, and the caller's re-run hands it off. `/release-notes`' stop cites that sentence. PH stays the one authority on landing forms, and PH §5 rule 4 forbids a restatement that cites nothing. The alternative is `/release-notes`' own stop text, citing row F and stating the departure: legal under rule 4, but the rule would then live outside its authority.
  - **What then lands it with the note.** Where HEAD is `<name>`, rule 3 reuses it. Where HEAD is a suffixed branch, rule 3 finds `<name>` merged and rule 4 cuts the next suffix. §2.2's stack test then finds a path of `inputs_read` that HEAD's branch changed, and cuts the new branch at HEAD. Either way the note lands beside the copy it was drafted from.
  - **A working copy differing from HEAD's** gets a line naming it as uncommitted and not read.
  - **The mechanism is not new.** §5 rule 2's grounding exception already names it (PH:719: "§2.2's stack test, which reads those reads in `inputs_read`, is how such a run builds on an unmerged grounding branch").
  - **Row B is not the precedent.** PH §6.1's *Neither test is row B's, on purpose* (PH:752) says why row B's ownership test is too wide for "this run's own branch".
- **A focus Epic whose folder the ref lacks.** As D1.1: the run goes on, with the lines, and drafts from the PRD, the implementation record and any diffs.
- **On a `conformance/` branch.** `/release-notes` reads `<default-ref>`'s `prd.md`. Its handoff still stacks on that branch, through the `_conformance.md` it reads from the working tree, which `inputs_read` lists.
  - **The stack is benign.** It carries only `## Engineering review` notes the note does not read, and the note's open entries came from that record.
  - **The wait is still real.** The note reads the pre-annotation copies until the annotations merge, and merging first avoids the stack. So Q9 still gives `/conformance`'s offer the clause.
- **Why not D1.1 alone.** It would stop the PM route measured in *Which states reach them* on every run until the PRD merges. It would also force a `<merge-clause>` onto the committed outcomes of CPRD:973 and end the note's ride on the PRD's pull request.

**D1.3 `/docs-audit` reads the specs tree at `<default-ref>` (R11).**
- **The ref.** Phase 2.5 step 2's `ref` becomes the commit `<default-ref>` names. `<default-ref>` is read from the last `start` JSON's `default_ref`, as `/docs-write` reads it, and resolved by `rev-parse --verify --quiet '<default-ref>^{commit}'` held to the object-id class (BR §8).
- **On a read-only specs mount** — the start JSON's `gate` is `read-only`, and its `default_ref` is `null` (section 3.5). Here `<default-ref>` is resolved by `specs-repo-git` §3.2 with no fetch, as PH §3.6 reads a read-only mount: the ref exists. No row-G line is printed.
  - **Today the backlog runs refuse these units on that mount.** BR §5 step 3 needs the start JSON to give a `default_ref`, so `/docs-write` and `/docs-verify` refuse the units the audit counts there.
  - **Q14 recommends that they resolve the ref as this bullet does.** Where Q14 is declined, D1.3 still enumerates on the mount, and says so as a limitation: the audit's coverage counts those units while `/docs-write` refuses them on that mount. A TF lead records it.
  - **Why not skip here, as under `blocked`.** On a read-only mount the operator has nothing to fix (`specs-repo-git.md`:331), so a skip would hide two kinds for good. The detached checkout `blocked` names is a state the operator leaves.
- **The listing.** Steps 3–4 list `ard.md` and `release-notes.md` at that commit with `ls-tree -r`, each path held to `addressing` §2's class as step 5's paragraph already requires. Titles and version headings are read there.
- **The lines.** A file the working tree holds that the commit lacks gets a `Specs:` line, and is not enumerated. Each line is worded for an audit and ends "not enumerated", never BR §8's "left out of this page".
- **Its states.**
  - **Under `specs_git: blocked` or `misrooted`** the inventory is `SKIPPED` with that reason, a skip and not a failure, as BR §5 step 3 refuses artifact evidence on each. That is a chosen match with the backlog runs, not forced: the ref is there (section 3.5).
    - **What it costs.** An audit on a detached checkout loses both the `decision` and the `release` kinds, which today it enumerates at HEAD.
    - The backlog it writes names them skipped. `/docs-write` would refuse their units in that state anyway (BR §5 step 3's `blocked` and `misrooted`, which Q14 leaves as they are).
  - **A specs tree that is no git repository** keeps today's third state (AUD:158, `ref: null`).
  - **A `default_ref` that does not resolve** (row G) is Q11: `SKIPPED`, as BR §8 stops on it.
- **The release kind moves too (Q5).** `release-notes.md` is advisory (PH:488), so §5 rule 2 does not require its move. But AUD step 5 records the specs tree as one `sources[]` entry with one `ref`, and `/docs-write` reads both kinds at `<default-ref>` alone, refusing a release surface whose drafts are not there.
- **Precedent.** `/docs-write` and `/docs-verify` (BR §8), the same plugin's readers of the same files.

**D1.4 `multi-component-test` passes `epics_at` `<default-ref>` (R3).** The test serves §4.4's *The first missing document*, which passes `<default-ref>` (CMP:56). Precedent: B71 `8757b9c1a`, and the dev-workflows callers in B70. Consequence: CMP:56's *A caller that passes neither … `/docs-workflows:document` alone* names no caller (a correction; the default rule is kept).

**D1.5 The two remedy tables read the slice's files as the stops they name read them (R2, R7).**
- **The copy read.** The slice's `brd-link.md` and `coverage-ledger.md`, and the parent's ledger that an empty gate set reads, are read as `<default-ref>` holds them, with no `Landed copy:` line.
- **The not-landed row.** It is tested before the slice rows. Each file the folder holds that the ref lacks is named by path with its state and landing, under `brd/`, and no test is read.
- **The landing line.** A failing row is followed by the landing line where a working copy differs from the ref's.
- **Whose wording.** Both come from §4.4's rung (*Two states of the slice's own two files*). That rung restates CLF §5.2 for a plugin that cannot read CLF, which `docs-workflows` is.
- **When the tables fire.** After D1.1 they fire only where `prd.md` is nowhere by the state read (T5).
- **Precedent.** `/epics` step 1b's table, `/update-prd` step 4, `/idea` and `/prd-proposal` (B70 `b04319ad3`, `c512cf61f`).

**D1.6 The two restatements carry the rung's two states (R4, R9).**
- **The form.** After the no-`parent:` sentence comes a *not landed* sentence: each file by path, its state and its landing, under `brd/`, naming nothing else. The failing-outcome sentence gains the landing line.
- **Precedent.** This is `/dev-workflows:design` Phase 0 step 3's form (B70 `c4164b5d0`).
- **Rejected.** A bare pointer to the rung would lose what each restatement says in its own text about which run it replaces.
- **A count to re-derive.** DOC:291's *printed in four of the forms* is re-counted after the edit.

**D1.7 Q10: the `workitem_key` tokens (R12).** The recommendation is to read each `workitem_key` from the copy of the `prd.md` or `epic.md` that the run reads — `<default-ref>`'s, or HEAD's on the Q3 branch (D1.2) — as B70 and B71 did for `/implement` and `/vuln` (PH:719).
- **What the token steers.** It picks which commits the scan finds, and so which diffs `diff-summarizer` reads. In `/document` that decides what is documented (DOC:557: work found beyond the record); in `/release-notes` it decides what the note describes.
- **The keys themselves** stay as they are, since they are resolution.
- **The alternative** is an exemption named in §5 rule 2. With T1 deleting *its reads … being that plugin's to move*, §5 rule 2 would otherwise record no working-tree read by `/document` while one remains. **Its cost:** a scan steered by a `workitem_key` that no landed document carries.

**D1.8 The consequential edits (by subject, not by site).** Each is a sentence the batch makes false or unsupported.
- **In `docs-workflows`:**
  - DOC:291's *Nothing in this command has checked these documents against the default branch* (no longer true of `prd.md`).
  - RN:863's *Phase 0 step 1 tested that file only in the working tree*.
  - RN:786 and RN:791's *`/docs-audit` reads the drafts at `HEAD`* (if Q5).
  - The agent bodies' input lines: `agents/doc-planner.md`:22 (*normally the resolved `PRD-` or `EPIC-` folder in the specs tree*) and `agents/doc-reviewer.md`:24.
- **In the pages:**
  - `docs/commands/docs-write.md`:181 and `docs/docs-workflow.md`:122 tell the reader to run the audit "with your specs checkout at its default branch's latest commit"; the audit now reads that branch itself.
  - `docs/commands/release-notes.md`:78 says `/docs-audit` "reads the committed drafts" (if Q5).
  - `docs/commands/release-notes.md`:82's list of the stops.
  - The `/document`, `/release-notes` and `/docs-audit` pages, and `docs/reference/docs-coverage-model.md`:9.
- **In `workflows-core`:**
  - CMP:56.
  - LIN:105 (Q7).
  - NPO:206–208's *the release-note route gates nothing and carries none*, with its generated `reference-parts/next-phase-offer/pm.md`:172, regenerated by `scripts/reference-parts.py` and never hand-edited (Q4).
  - `.claude/rules/workflows-core.md`:38 (*`/docs-workflows:document` passing neither and reading each `epic.md` from the working tree*).
  - `plugins/workflows-core/docs/reference/references.md`:14 (*`/document`, which asks for neither copy*), whose *Cited by* list is re-derived at the same time.
- **In `product-workflows`:**
  - CLF:720–722's *`DOCUMENT_NO_PRD` … `RELEASE_NOTES_NO_PRD` read the two files from the working tree … a defect that plugin's maintainers hold*. Both join that paragraph's closed list, a correction.
  - UPRD:278 (*`/docs-workflows:release-notes` gates nothing, so it waits on nothing this run wrote*) and its page `docs/commands/update-prd.md`:97.
  - CPRD:988 (*that is checked, not assumed: `/docs-workflows:release-notes` runs no `require-on-main` at all*) and CPRD:990–993 (*there is … no `(Recommended)` marker to withhold*), which Q4's second array makes false (Q4).
- **In `dev-workflows`:** CONF:926–931 (*An annotated document is the only such path: `/product-workflows:update-prd` and the two documentation commands gate none*) (Q9).
- **In the rules maps:** `/document` (`docs-workflows-2.md`:22), `/release-notes` (`release-notes.md`:20) and `/docs-audit` (`docs-workflows-backlog-map.md`:16).

### D2 — NO-REF-WORDING

| Site | Today | Becomes | Precedent |
|---|---|---|---|
| DOC:291, the slot's first state | `in its folder and on no ref` | `in its folder and not committed`, as *Naming a landing* reads and `/design`'s slot reads | B72 `29d0dd28c` |
| RN:865 | `the prd.md in its folder and on no ref, or on a plugin branch` | `the prd.md on a plugin branch` — the folder state is deleted (Q12) | B72 `7491f1d67`, PH §3.3 row F |

RN:865's folder state can no longer reach Phase 8 in a git repository with a `<default-ref>`: D1.2's Phase 0 stop fires first. On a specs tree that is no git repository, and for a folder outside the work tree, the folder's own file decides (RN:863), so *The file is there* applies. The plugin-branch state still reaches Phase 8: it is the PM route.

The string `in its folder and on no ref` is counted before and after the edit, wrap-insensitively, over refinement 4's scope (`.claude/rules/claim-sweep.md` refinement 7): 2 → 0 outside the CHANGELOGs; the 3 in the CHANGELOGs stay, plus any this batch's own entries quote.

### D3 — The profile's untracked copy

PS:32 step 1's first comparison takes PH §3.2's hybrid, restated inline as B67 restated it at each site (`product-workflows/commands/brd-package.md`:355–362).
- **An untracked profile.** Where `git -C '<top>' ls-files --others -- ':(literal).dev-workflows/docs-profile.yml'` prints the path: a link (`test -h`) differs. Otherwise compare `git -C '<top>' hash-object -- '.dev-workflows/docs-profile.yml'`, the path bare and never `./`, with `git -C '<top>' rev-parse --verify --quiet 'refs/remotes/origin/<base>:./.dev-workflows/docs-profile.yml'`. Equal prints `profile vs origin exit 0`. Anything else prints a non-zero status, a `rev-parse` that finds no blob included.
- **A tracked profile.** Where `ls-files --others` prints nothing, keep today's `diff --quiet`.
- **The steps after it.** Step 2's `add` and second pull then take only a copy identical to `origin`'s. A copy `origin` lacks now reads as differing and reaches step 3, which applies (HEAD lacks it too).
- **One sentence says why the diff alone is not used.** That sentence names both misreads: an untracked identical copy read as differing, and an untracked copy `origin` lacks read as identical.
- **No new citation**, so no check-16 preamble. The CHANGELOG entry names both misreads, the second (a profile left staged while the run says nothing is left to commit) as the likelier.

Step 4's text claims for an untracked copy what cannot be: the rewrite *may be what stopped the pull*, when an untracked profile stops it whatever its bytes (Q8).

## 5. Open questions — each with a recommendation

| Q | Question | Recommendation | What the answer changes |
|---|---|---|---|
| **Q1** (GIT-G1) | Name in §5 rule 2 (PH:719) `/document`'s and `/release-notes`' Phase 3 reads, `/document`'s agents' copies, their `workitem_key` reads (if Q10 *move*) and their two `*_PRD_NOT_LANDED` stops, as reads of `<default-ref>` alone, as B70 and B71 named each moved read | **Approve** | No: the reads still ship and are correct, but §5 rule 2's catalogue of `<default-ref>` readers omits them |
| **Q1b** (GIT-G1) | Name `/document` Phase 3 and `/release-notes` Phase 3 among the `<default-ref>` readers in §4.0's `epic.md` row (PH:492), beside T2 | **Approve** | No: §4.0's row stays true but incomplete |
| **Q2** (GIT-G1) | In §5 rule 2, replace *`DOCUMENT_NO_PRD` … still read the two from the working tree … that plugin's to move* by adding both tables to the closed list *the readers that only name what those tests name … and no others* | **Approve** | No: deleting that sentence (a truth edit) would leave the closed list excluding two readers that now read so — two live contradictory sentences |
| **Q3** (GIT-G1) | Add a §5 rule 2 exception, defined as D1.2 defines it: on an unmerged `prd/` branch of the PRD folder, suffix included, `/release-notes` reads HEAD's committed copy where HEAD holds one of its own, and passes those paths in `inputs_read`, so its handoff reuses the branch or stacks on it — the mechanism the grounding exception names. It includes the landing for a `prd.md` that is in the folder while neither HEAD nor `<default-ref>` holds it (row F): commit it onto HEAD's branch, then re-run `/release-notes`, whose own handoff pushes and opens the pull request. That is a departure from *Naming a landing*, whose files form would loop. It is written as one PH §4.4 sentence, which the stop cites | **Approve** | No: D1.2 reads `<default-ref>` always. The PM's recommended run after `/create-prd`, and the re-draft after `/update-prd`, stop or draft from the old PRD until the revision merges, and the note no longer rides the PRD's pull request |
| **Q4** | The PRD producers' release-note offer, CPRD:973 and UPRD Phase 6, after a handoff whose outcome committed no `prd.md`: *Declined by the user*, *Gate failed*, *Commit failed*, *Switch refused*. There `/release-notes` stops (`RELEASE_NOTES_PRD_NOT_LANDED`, or §6.2's refused switch on *Switch refused*), or, over a merged PRD, drafts from the pre-update copy | **`<merge-clause>` on those four outcomes**, resolved from NPO's table, whose rows for those four outcomes each name a wait that is true there (*Declined by the user*: "they are written but not there"). On every outcome that committed the PRD on a Q3 branch, the option carries none: the note rides or stacks on that branch, so "once the pull request above is merged" would be an over-wait the family's truthfulness rule forbids (NPO:110). Its mechanism is *Q4's mechanism*, below the table, and UPRD:278, its page :97, CPRD:988–993 and NPO:206–208 (with its `pm` part) are re-reasoned to match | A sentence in place of the clause, on the same outcomes; or log to TF as a product-workflows item. Either way the decline's own option already warns *the next phase will stop until this is on main* (PH §4.3) |
| **Q5** | Move `/docs-audit`'s `release` kind to `<default-ref>` with the `decision` kind | **Yes**. `release-notes.md` is advisory (PH:488), so rule 2 does not require it, but there is one ref per `sources[]` entry, and `/docs-write` refuses the rest anyway. Adds T3 and T3b | No: two refs for one source (a backlog-format change), or the ARD alone moves and `sources[]` misstates one kind's ref |
| **Q6** | `/release-notes`' `run_phase` presence glob (R10) | **Move it** to the copy Phase 3 reads — `<default-ref>`'s tree, or HEAD's on the Q3 branch. RN Phase 0's *the same inference `emit-cost` applies in Phase 11* is rewritten to say the two can differ where a specification or design is only in the working tree. Phase 11 and `cost-emission` (TAIL-G1's) are untouched | Leave it, and name it in §5 rule 2 as a read that only picks the stage — a further GIT-G1 approval. It still lets an uncommitted spec write `stage: dev`, which `/ready` counts toward *Release Preparation* |
| **Q7** | LIN:105's two halves for `/document`: the `absent` note lines, and the checkout test (*this checkout's copy differs …*, which withholds `current`) | **`/document` drops the checkout test and keeps the `absent` notes.** Its `Landed copy:` lines report each copy the check did not read, and it runs no gate, so `absent` stays news. `/release-notes` keeps the test, and LIN's reason with it, only where it reads HEAD's copy, the Q3 branch. There the test compares `<default-ref>` with **HEAD**, not with the working tree: otherwise an uncommitted edit to a file HEAD shares with the default branch withholds `current` for a copy not read. Elsewhere it reads `<default-ref>` and drops the test as `/document` does. A `workflows-core` edit, not GIT-G1. Update both plugins together (*Release shape and coupling*) | Keep the test for both and re-reason it: no mixed-version risk, but the report never says `current` over a checkout difference nothing it wrote rests on |
| **Q8** | PS:35 step 4 for an untracked profile that differs from `origin`'s | **Yes**: step 4's text says the profile is untracked here and `origin/<base>` commits one, which git will not pull over whatever its bytes | No: the hedged *may be what stopped the pull* stays false in that state |
| **Q9** (new) | CONF:926–931: `/conformance`'s offers of `/document` and `/release-notes` after a handoff of annotated documents those commands now read at `<default-ref>` | **`<merge-clause>`**, the family's own rule. NPO:108 gives the clause to `/create-ard`'s offer of `/harvest-decisions`, "though that command runs no `require-on-main`: it reads only the default branch". It applies where Phase 6 handed off an annotated `prd.md`, `specification.md`, `design.md` or `epic.md`. A `dev-workflows` patch | A sentence, or no change: the offers then send the user into a run that reads the pre-annotation copies with no warning |
| **Q10** (new; GIT-G1 only on the alternative) | The `workitem_key` tokens (D1.7), which steer which commits are documented | **Move** the read to the copy the run reads (`<default-ref>`'s, or HEAD's on the Q3 branch), as B70/B71 did | Exempt it by name in §5 rule 2 with its reason (a GIT-G1 approval). Its cost is a scan steered by a `workitem_key` no landed document carries |
| **Q11** (new) | A `<default-ref>` that does not resolve (row G). A null `default_ref` on a read-only mount is not this case: there `/docs-audit` resolves by §3.2, with no fetch, and prints no row-G line (D1.3) | **Split by command.** `/document` and `/release-notes` read each document where it stands, with one line saying the specs default branch could not be read and naming row G's commands, as DOC:291 already words row G (PH:708; `/ready`; `/implement` 1.7). `/docs-audit` is `SKIPPED`, as BR §8 stops on it, since its backlog's units would be refused by `/docs-write` there | A stop in `/document` and `/release-notes` (new stops in step 1's family). Or `ref: null` in `/docs-audit`, which enumerates units `/docs-write` then refuses |
| **Q12** (new) | RN:865's folder state, unreachable after D1.2, since every state that would reach it — a `prd.md` neither HEAD on the Q3 branch nor `<default-ref>` holds — is now `RELEASE_NOTES_PRD_NOT_LANDED` | **Delete it**, keeping the plugin-branch state | Reword it as B72 did (`in its folder and on no branch this plugin hands off`): harmless, but text no run reaches |
| **Q13** (new; GIT-G1, by name) | Widen PH §6.1's *It does* clause (PH:749) so that a branch counts as the run's own where HEAD is the name §2.2 gives the prefix and folder **with rule 4's `-<n>` suffix too**, where its branch changed a file of the chain since it forked. Its other-prefix clause already allows the suffix. The PH:752 sentences it falsifies are re-worded with it, each listed with its new text under *The Q13 widening's reach* | **Approve.** Every caller it reaches still reads true (*The Q13 widening's reach*, below) | No: a behind `/release-notes` run on `-2` is told it builds nothing there, and following the stop drafts the note from the pre-update PRD. The state is then recorded as a risk with a TF lead |
| **Q14** (new; not GIT-G1: BR is `docs-workflows`' own) | On a read-only specs mount (`gate: read-only`, `default_ref: null`), should BR §5 step 3, and BR §8 wherever it needs a ref, resolve `<default-ref>` by `specs-repo-git` §3.2 with no fetch, as D1.3 now does for `/docs-audit`? Today `/docs-write` and `/docs-verify` refuse every unit with artifact evidence on that mount, and name a cause that is false there ("the specs default branch did not resolve"). `specs-repo-git.md`:331 calls the mount "a normal state in this container setup" | **Yes, in this batch** — three sites, measured in *Q14's population* | No: D1.3 states the limitation (the audit counts those units; `/docs-write` refuses them on that mount), and a TF lead records it. Every decision, release and ARD-citing unit stays unworkable in such a container |

**Q14's population** (measured at `26616f10c`):
- **Commands.** Three backlog runs read `<default-ref>` from the start JSON's `default_ref`: DW:44, DV:98 and `/docs-capture` (DC:70).
  - `/docs-capture` is not affected. It reads no specs document (DC:456), and `<default-ref>` occurs there once, at that read (`grep -c '<default-ref>'`: 1).
  - **Two commands refuse on a null `default_ref`:** `/docs-write` and `/docs-verify`. The refusal is BR §5 step 3 (BR:151): *the start JSON gave a `default_ref`*; otherwise `<RUN>_ARTIFACT`.
- **Evidence.** Two kinds of artifact entry:
  - `ard.md`, in any non-release unit of `/docs-write` and in an engineering unit of `/docs-verify`;
  - `release-notes.md`, in `/docs-write`'s `release` units alone.
- **Sites to change: three.**
  - BR:151, step 3's condition: a `default_ref`, or, where `gate` is `read-only`, the ref §3.2 resolves with no fetch.
  - DW:44 and DV:98, where `<default-ref>` is read: the same resolution.
- **Sites re-read and left: four.**
  - DW:166 and DV:223, the refusals' cause lists. *the specs default branch did not resolve* stays, for row G alone.
  - BR:185, §8's read, which needs no change once `<default-ref>` resolves.
  - DC:70, which reads the value and never uses it.

**Q4's mechanism.**
- CPRD:973 is a literal `choices:` array presented verbatim, so CPRD gains a **second array**: the release-note option with `<merge-clause>` and without `(Recommended)`, the other options as they stand.
- A stated rule for this route says which array is presented. NPO's table still resolves `<merge-clause>` on every outcome, but this route takes it only in the second array.
- **The second array** is presented on the four outcomes Q4 names, on *Nothing to commit … on `<current>`, unmerged* where `<current>` is not a Q3 branch, on the two *Nothing to commit* rows where the default branch changed the PRD, and on the catch-all. **The first array** is presented on every other outcome.
- UPRD composes its release-note option (UPRD:245) and marks it by its own judgement (UPRD:246–261): *(Recommended — <artifact> asserts something this update reversed)* where the update reversed something the note asserts, the case UPRD:127 was written for. **That marker stays on the second-array rows.** The clause beside it says when to run the note: once the PRD's pull request merges, in the words its row gives. UPRD gains the clause on the same rows CPRD's second array covers.

**The Q13 widening's reach.** The widening is family-wide text, so it reaches every `branch-check` caller that passes a `prefix`. That is 19 commands, found by `grep -l 'phase-handoff branch-check' plugins/*/commands/*.md`, each call read for a `prefix:`:
- `/conformance`, `/design` and `/ready` (`dev-workflows`);
- `/release-notes` (`docs-workflows`);
- `/brd-intake`, `/brd-interview`, `/brd-package`, `/brd-proposal`, `/brd-reconcile`, `/brd-split`, `/create-ard`, `/create-prd`, `/epics`, `/idea`, `/prd-ground`, `/prd-proposal`, `/specify` and `/update-prd` (`product-workflows`);
- `/frames` (`workflows-core`).

The six callers that pass no `prefix` are not reached: `/fix`, `/implement`, `/vuln`, `/document`, `/update-spec` and `/security-workflows:scan`. Neither is `/brd-reconcile`'s cross-BRD guard call.

Each reached caller still reads true:
- **Where it stands on such a branch.** A caller stands on `<name>-<n>` of its own prefix and folder only where rule 4 once cut it, `<name>` being taken. Its next handoff then finds `<name>` merged or gone, and cuts a new branch. §2.2's stack test cuts that new branch at HEAD wherever HEAD's branch changed a path the run declares or read. So "this run builds on `<branch>`" holds for it as it holds for the other-prefix branch the clause already counts.
- **A branch that changed only other chain files.** Where the branch changed a chain file that the run neither declares nor reads, the merge remedy costs one merge more than needed: the same approximation the existing clause makes.
  - **This includes the shared prefixes, `prd` and `brd` (PH:256).** There `<name>-<n>` can be another command's branch: `/create-prd` on `/prd-proposal`'s `prd/…-2`, or `/brd-reconcile` on `/brd-package`'s `brd/…-2`.
  - The stack test then fires only where that branch changed a path the run declares or read.
  - Otherwise "It does" is this approximation, never a false stop: the merge remedy is harmless there, and today's switch remedy would also serve.
- **`/ready`.** It reads §6.1's stop without stopping (PH §6.3), so for it only the recorded finding's wording changes.
- **The PH:752 paragraph.** Each sentence the widening falsifies is re-worded in the same edit, with this text:
  - **Its lead** *Neither test is row B's, on purpose* no longer counts the cases. It becomes ***No test here is row B's, on purpose.***
  - ***The name test reads only the branch this run's handoff names as its own*** becomes: *The name test reads the branch this run's handoff names as its own, and that name with rule 4's `-<n>` suffix where its branch changed a file of the chain since it forked: a branch the handoff stacks on, since rule 4 then cuts the next suffix at HEAD.*
  - ***…where every stack §2.2 names lies…*** is false for the very stack C1 adds, `-3` cut at a same-prefix `-2`. It becomes *where every stack §2.2 names lies, save the one on the run's own suffixed branch, which the name test reads*.
  - ***…while an earlier phase's branch of the run's own chain that changed it is one the run builds on…*** becomes *while an earlier phase's branch of the run's own chain that changed it, or the run's own earlier suffixed branch, is one the run builds on*.
  - *Row B owns …* and *A run that passes no `prefix` stacks on nothing, and a switch serves it* were re-read and stay true.

**No *Ending early* clause is needed.**
- `DOCUMENT_PRD_NOT_LANDED` and the moved `DOCUMENT_NO_PRD` stay in DOC Phase 0 step 1, which holds the `branch-check` paragraph, so DOC:60's *step 1's `DOCUMENT_*` stops* covers both.
- `RELEASE_NOTES_PRD_NOT_LANDED` falls under RN:33's *each `RELEASE_NOTES_*` stop*. Both take the refusal tail as their siblings do.
- The copies directory has no stop inside its life (D1.1).

## 6. GIT-G1 edits, by name

**Truth edits** (standing approval; each named before and after in the pull request; `scripts/reference-parts.py` regenerates every generated part they touch):
- **T1**, PH:719 §5 rule 2: drop *and `/docs-workflows:document`, which passes neither and so reads as `worktree` does, its reads … being that plugin's to move* (made false by D1.1 and D1.4).
- **T2**, PH:492 §4.0 `epic.md` row: drop the same clause.
- **T3**, PH:488 §4.0 `release-notes.md` row: `/docs-audit` reads the drafts *at the specs repository's `HEAD`, so a declined draft is missing from it* becomes *on the default branch alone, …* (if Q5).
- **T3b**, PH:451 §4.0's advisory class row: *`release-notes.md`, which `/docs-workflows:docs-audit` reads at `HEAD`* becomes *on the default branch alone* (if Q5). Its generated copy, `reference-parts/phase-handoff/handoff-to-main.md`:243, is regenerated, never hand-edited.
- **T4**, PH:719: the *still read the two from the working tree* sentence goes, as Q2's edit replaces it.
- **T5**, PH:708: *`/docs-workflows:document`'s and `/docs-workflows:release-notes`' stops on a slice holding no `prd.md`* becomes *on a slice whose `prd.md` is nowhere*, as the state read now decides. *Read the slice's ledger by their own rows, not through this rung* was re-read and stays true.

**Edits needing approval by name:**
- Q1, Q1b and Q2.
- Q3, which includes its landing for a `prd.md` in the folder that HEAD lacks on the Q3 branch: row F's opening commit alone, then a re-run. That is a departure from PH §4.4's *Naming a landing*, written as one PH §4.4 sentence (D1.2).
- Q13, the PH §6.1 widening, with the PH:752 sentences it re-words.
- The naming that Q6's or Q10's alternative would add. Each is in this design's open-questions table with its recommendation.

## 7. Release shape and coupling

| Plugin | From → to | What |
|---|---|---|
| `docs-workflows` | 1.55.0 → **1.55.1** | DOC, RN, AUD, PS; BR, DW, DV (Q14); `agents/doc-planner.md`, `agents/doc-reviewer.md`; the command pages, `docs/docs-workflow.md`, `docs/reference/docs-coverage-model.md`; CHANGELOG |
| `workflows-core` | 1.114.4 → **1.114.5** | PH (T1–T5, Q1–Q3, Q1b, and §6.1 for Q13), CMP:56, LIN (Q7), NPO (Q4), the regenerated parts, `docs/reference/references.md`; CHANGELOG |
| `product-workflows` | 3.99.10 → **3.99.11** | CLF §5.2's closed list; CPRD Phase 6's second array and :988–993, UPRD Phase 6 and :278 (Q4), their pages; CHANGELOG |
| `dev-workflows` | 4.73.3 → **4.73.4** | CONF:926–931 (Q9), and its page where it restates the clause rule; CHANGELOG |

Patch bumps, as B70 to B72 released the same class of change. The versions are free on `origin/main` `26616f10c`, re-checked locally (the review confirmed no local branch or worktree claims them); no fetch was made. Re-check them at build time. Outside the plugins, `.claude/rules/workflows-core.md`:38 and the three rules maps change with them.

**The coupling bullet.** One bullet in `.claude/rules/plugin-updates-coupling.md`: *Update `workflows-core` 1.114.5, `docs-workflows` 1.55.1, `product-workflows` 3.99.11 and `dev-workflows` 4.73.4 together.* It states each direction:
- **`workflows-core` 1.114.5 beside `docs-workflows` 1.55.0 — the wrong report.** LIN no longer runs the checkout test for `/document`, while the older `/document` still writes from the checkout. Its lineage line can then say `current` over a PRD revised on an open `prd/` branch: the case LIN:105 exists to prevent.
- **`docs-workflows` 1.55.1 beside `workflows-core` 1.114.4.** `/document` still meets LIN's checkout test, and withholds `current` over a checkout difference, which is conservative. Its other reads need nothing newer: the rung's two states, *Naming a landing* and `epics_at` exist since 1.109.11.
- **The newer `product-workflows` or `dev-workflows` beside the older `docs-workflows`.** Their clauses name a wait the older commands do not have: an over-wait, nothing breaks.
- **The older ones beside the newer `docs-workflows`.** Their offers carry no clause where `/release-notes` now stops or `/document` reads the pre-annotation copy: a missed warning, nothing breaks.
- **`workflows-core` 1.114.5 beside `product-workflows` 3.99.10.** NPO's PM lane names a clause on the release-note route that the old `/create-prd` array lacks: a missed warning, nothing breaks.
- **`docs-workflows` 1.55.1 beside 1.55.0 on another machine** (Q14). On a read-only specs mount the older one still refuses the units the newer one drafts or verifies. The backlog itself is unchanged, so nothing breaks.

No run breaks in any direction. The wrong report is why the bullet says **update all four together**, and that is the recommended order. Read `plugin-updates.md` before writing the update commands, and name every plugin the bullet couples.

## 8. Risks

- **The PM route (Q3 declined).** Every PM run straight after `/create-prd` would stop, the largest population this batch touches.
- **Mixed versions (Q7).** The wrong report in the coupling bullet.
- **A revision on a suffixed branch that HEAD is not on.** `/update-prd` committed to `prd/<KEY>-<slug>-2`, and the user switched to the default branch before `/release-notes`. §6.2 tests `<name>` only, so nothing offers the switch. The working tree holds the old PRD, so no line is printed, and the note is drafted from the pre-update PRD.
  - This is no worse than today, and the batch does not fix it.
  - Fixing it means teaching PH §2.2 rule 3 and §6.2 the suffix chain, which is GIT-G1's.
  - **The batch adds a TF lead for GIT-G1's owner:** *SUFFIX-CHAIN — PH §2.2 rule 3 and §6.2 do not follow rule 4's suffix chain.* A run on the default branch is never offered the switch to `<name>-<n>`, and rule 3 never reuses `<name>-<n>`. That entry names this state and Q13 as its neighbour.
- **`doc-reviewer` path mapping.** Its findings cite paths. Its brief must say the copies stand for `<PRD folder>` at `<default-ref>`, and triage maps a path back before it acts (D1.1).
- **`specs_dir` splits in two.** Images stay in the working tree and documents move to the copies, so the builder names two variables.
- **A behind local default branch.** `/release-notes` on a local default behind `origin` reads `<default-ref>`'s (newer) copy while its handoff cuts at HEAD. This is no worse than today and is not addressed.
- **The `release` kind disappears for a while.** A draft on an unmerged `prd/` branch leaves `/docs-audit`'s `release` kind until it lands (Q5), which is intended.
- **Sweep misses.** "working tree" and "gates nothing" are common phrases, so the sweep runs by **subject** (refinement 6): each reader of `prd.md`, `epic.md`, `ard.md`, `brd-link.md`, `coverage-ledger.md` and `workitem_key` in DOC, RN and AUD, and every sentence in refinement 4's scope that names one of those three commands as a reader or as a route that waits on nothing.

## 9. What a reviewer should test

1. **The profile, in scratch repositories.** Each row of *Measured: the profile's compare*, with the old and the new step 1.
   - New: the untracked identical copy prints `exit 0`, and `add` plus pull exit 0.
   - The untracked copy `origin` lacks now differs, reaches step 3, and nothing is staged.
   - A link differs.
   - Old: exit 1, exit 1, exit 0 and staged.
2. **The PM route.** After `/create-prd` hands off, `/release-notes` stays on `prd/<KEY>-<slug>` and reads HEAD's copy, with `prd.md` in `inputs_read`. It prints a line for an uncommitted edit, and stages the note on the same branch (rule 3).
3. **The suffixed branch.** `/update-prd` runs after the first `prd/` branch was squash-merged (local ref kept), so HEAD is on `-2`. `/release-notes` reads HEAD's copy, and its handoff cuts `-3` **at HEAD** (§4.1's *Stacked on another phase's branch*), not at `<default-ref>`.
   - **Q13's variant.** Make the default branch change a path under the root after `-2` was cut. `branch-check` then stops with row B′'s merge remedy, not with "this run builds nothing on `<branch>`".
   - **The same variant for one other caller**: `/specify` on `spec/<KEY>-<slug>-2`.
   - **Without Q13** the stop names the switch to the default branch.
3a. **The Q3 branch holding no `prd.md`.** `/prd-ground` hands off on `prd/<KEY>-<slug>`, then `/create-prd`'s handoff is declined.
    - `/release-notes` stops with `RELEASE_NOTES_PRD_NOT_LANDED`. Its landing is the `add -f` and `commit` onto that branch and a re-run, and it prints no push, no pull request and no merge.
    - The re-run reads HEAD's copy. Its handoff reuses `prd/<KEY>-<slug>` (rule 3), pushes it, and opens or finds the pull request: no new `prd/…-<n>`, and no loop.
    - **The variants.** A `prd.md` only on another plugin branch gets rows D and E for that branch. One nowhere gets `RELEASE_NOTES_NO_PRD`.
4. **`/release-notes` after a declined `/create-prd` handoff** stops with `RELEASE_NOTES_PRD_NOT_LANDED`, landing under `prd/`, never naming `/create-prd`. CPRD's option carries the clause and no `(Recommended)` (Q4).
5. **`/update-prd` declined over a merged PRD.** `/release-notes` drafts from the default branch's copy with `Landed copy: … differs`. UPRD's offer carries the clause (Q4).
6. **`/document` after `/conformance`'s unmerged handoff** reads `<default-ref>`'s `prd.md` and prints `Landed copy: … differs`. `doc-planner` and `doc-reviewer` read the copies, and the directory is gone after each returns. CONF's offer carries the clause (Q9).
7. **`/document` with `prd.md` only on an unmerged `prd/` branch it does not stand on** gets `DOCUMENT_PRD_NOT_LANDED`, after `branch-check`, naming that branch's rows-D/E landing, never `/create-prd`.
8. **A slice whose `brd-split` allocation is unmerged.** Both tables print the *not landed* form under `brd/`. A differing ledger gets the landing line after a failing row.
9. **`multi-component-test`.** An Epic only in the working tree adds no target, and the line prints once.
10. **`/docs-audit` on a G1-kept plugin branch** holding an unmerged `ard.md`: not enumerated, and an audit-worded `Specs:` line. `sources[]`'s ref is `<default-ref>`'s commit.
    - Under `misrooted` or a detached HEAD (`blocked`), `SKIPPED`.
    - On a read-only `.git` (`gate: read-only`, `default_ref: null`), the inventory is read at the ref §3.2 resolves, with no fetch and no row-G line.
    - Under row G, `SKIPPED`, while `/document` and `/release-notes` read where the file stands with the row-G line (Q11).
10a. **Q14, on a read-only `.git`** (`gate: read-only`).
    - `/docs-write` drafts a `decision` unit and a `release` unit, reading the ARD and the drafts at the ref §3.2 resolves, with no fetch.
    - `/docs-verify` verifies an engineering unit that cites an ARD.
    - Under row G, `blocked` or `misrooted`, both still refuse with `<RUN>_ARTIFACT`, each with its own cause.
    - `/docs-capture` is unchanged.
11. **The `workitem_key` token** (Q10). An `epic.md` whose working copy changes `workitem_key`: the scan greps the value of the copy the run reads — the default branch's, or HEAD's on the Q3 branch.
12. **The counts.**
    - `in its folder and on no ref`: 2 → 0 outside the CHANGELOGs.
    - The rung restatements carrying *not landed*: 0 → ≥ 2.
    - "gates nothing" said of `/release-notes`: 0 after the edit.
    - Before and after counts for each subject swept.
13. **The gates.** The `.github/workflows/validate-catalog.yml` chain: `reference-parts.py` check and regenerate, `check-docs.sh` (pages list the new stops), id-grammar (both forms) and mermaid.

## 10. Left to the builder

- **Wording.** The exact text of both `*_PRD_NOT_LANDED` stops, of the `Landed copy:`, own-branch and audit `Specs:` lines, of Q11's row-G line, of LIN's split (Q7) and of PS step 4's untracked clause (Q8).
- **The copies directory.** Its brief sentence, and the run's mapping of returned paths.
- **The rest of the release.** The pages and agent bodies, the four CHANGELOG entries (PS's naming both misreads), the coupling bullet, the rules-map edits (bound by `instruction-file-maintenance`), TF's two entries deleted on closing (the profile item lives in the DOC-D-G1 ledger, not TF), and the SUFFIX-CHAIN lead added for GIT-G1's owner (section 8).
- **The verification record**, written last.
