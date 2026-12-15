# The small docs-workflows batch — DOCS-UNGATED-READS, NO-REF-WORDING, the profile's untracked copy — design

Date: 2026-12-15. Status: **draft, revision 1** — for the design review, then the maintainer's approval (a hard gate: nothing is built before it). Every `file:line` is at `origin/main` `26616f10c` (`docs-workflows` 1.55.0, `workflows-core` 1.114.4, `product-workflows` 3.99.10), re-found by phrase.

**Abbreviations.** Paths are under `plugins/docs-workflows/` unless named.

| | Path |
|---|---|
| **DOC**, **RN**, **AUD** | `commands/document.md`, `commands/release-notes.md`, `commands/docs-audit.md` |
| **PS**, **FH** | `references/docs-profiles/docs-profile-schema.md`, `references/finish-and-handoff.md` |
| **PH**, **CMP**, **LIN** | `plugins/workflows-core/references/phase-handoff.md`, `…/components.md`, `…/document-lineage.md` |
| **CLF**, **CPRD** | `plugins/product-workflows/references/coverage-ledger-format.md`, `plugins/product-workflows/commands/create-prd.md` |
| **TF** | `docs/superpowers/to-fix.md` |

**GIT-G1** owns PH and `specs-repo-git`. A **truth edit** makes a GIT-G1 sentence true again after this batch's approved change made it false; the program's standing approval covers it, each named in the pull request. Every other GIT-G1 edit is an open question below, for approval by name.

## 1. Intent and why

`workflows-core:phase-handoff` §5 rule 2 says a consumer of a gated deliverable either gates it with `require-on-main` or reads it only as `<default-ref>` holds it, save the reads that rule exempts with a reason. Fix batches B67 to B72 brought every other plugin under that rule and left `docs-workflows`' share to two to-fix entries (TF:315, TF:325). A third defect, in the docs profile's redaction steps, came from B67's audit (the DOC-D-G1 to-fix ledger, *INCOMING* (1)). All three are still present at `26616f10c`: none was fixed by DOC-D-G1's four batches, B78 or anything since (*Already fixed since TF:315 was written*, below).

Why it matters: `/document` documents, and `/release-notes` announces, requirements that may never land; `/docs-audit` enumerates architecture decisions that are on no default branch; two remedy tables name a run that will read an older ledger than the one they read; two printed lines claim more than the gate searched; and one profile step asks the wrong failed-pull question.

## 2. Goals, non-goals, anti-goals

**Goals.**
- Each read TF:315 names either reads the copy its deliverable lands beside, prints a line for a working copy it did not read, or is exempted by name with its reason.
- The two remedy tables read the slice's two files as the stops they name read them, with the *not landed* form and the landing line.
- The two restatements of §4.4's `prd.md` rung carry its two states.
- The two NO-REF sites say what row F knows.
- The profile's step 1 reads an untracked copy by its blob.

**Non-goals.**
- `_conformance.md`: it is advisory (PH:466). `/document` and `/release-notes` keep reading it from the working tree, as `source-truth` §7.8 and the conformance handoff's array promise.
- `implementation.md`: a session file, not a gated deliverable.
- The lineage check's own reads: they are report-only (§5 rule 2's class).
- `/document`'s commit-scan tokens: they are keys, read off the folders as `addressing` §4 reads them, and a token only widens a search whose every hit is reported.
- A profile pull that fails over an untracked profile the redaction did **not** rewrite: PS:30's steps exist only for a pull the redaction stops.

**Anti-goals.**
- No new `require-on-main` gate or PH §3.4 row. A gate's rows D/E would stop `/release-notes`' own `prd/` branch (*Which states reach them*, below).
- No change to `specs-repo-git`, to any session-hygiene, feedback, follow-up or cost-emission reference, to any *Ending early* paragraph or to any end-of-run phase. Those belong to TAIL-G1.
- No blob-only comparison for the profile (CRLF under `core.autocrlf=input`).

## 3. The population measured

### 3.1 The reads, by phrase

| # | Site | What it reads, and from where |
|---|---|---|
| R1 | DOC:141–149, *A PRD folder holding no `prd.md`* | `prd.md`'s **presence in the folder** decides `DOCUMENT_NO_PRD` |
| R2 | DOC:161–189, the *A `brd-link.md`* remedy table | the slice's `brd-link.md` and `coverage-ledger.md`, and the parent's ledger, where they stand |
| R3 | DOC:289, `multi-component-test` | every `epic.md` as `worktree` reads it — no `epics_at` (CMP:56) |
| R4 | DOC:291, *A document's state, and what each state names* | already reads by §4.4. Lacks the rung's two states, and carries the NO-REF slot |
| R5 | DOC:338–346 step 5, and DOC:516–520 Phase 3 *Read the PRD folder directly* | `prd.md`, the `specs` files, the Epics and "every artifact present", from the working tree, into `folder_read` |
| R6 | DOC:1152 (`doc-planner`'s `specs_dir`) and DOC:1557 (`doc-reviewer`'s *PRD folder path*) | each agent opens the PRD folder's files itself, in the working tree. Neither agent has Bash |
| R7 | RN:135–143, RN:155–183 | as R1 and R2, for `RELEASE_NOTES_NO_PRD` |
| R8 | RN:377, RN:543–552, Phase 3 | `prd.md` (content, `change_type`, `release_notes_category`) and the focus Epic's files, from the working tree |
| R9 | RN:868, *On a BRD-route slice* | the rung restated without its two states |
| R10 | RN:213–232, `run_phase` | `specification.md`/`design.md` **presence**, globbed in the working tree. It decides the documentation-link rule and the `stage:` line that `/dev-workflows:ready` reads |
| R11 | AUD:158–160, Phase 2.5 steps 2–4 | `ref` is `git rev-parse HEAD`. The `ard.md` and `release-notes.md` paths are listed from the tree (the step names no ref for the listing), and `docs-auditor` reads them at `ref` |
| R12 | PS:32, *A pull the redaction stops* step 1 | `git diff --quiet origin/<base> -- <profile>` |

The NO-REF sites are DOC:291's slot `<in its folder and on no ref | …>` and RN:865's `the prd.md in its folder and on no ref`. `grep -rn 'on no ref' plugins/docs-workflows --include=*.md`, with `CHANGELOG.md` left out, prints exactly these two lines.

### 3.2 Which states reach them

- **A plugin branch of the run's own unit.** This state is ordinary. `/document` and `/release-notes` carry the PRD key (and the Epic's) in their run key set, so `specs-repo-git` §3.5 B3 keeps HEAD on any unmerged branch those keys name. The family's own lane, PE → `/conformance` → `/document` → `/release-notes` (`next-phase-offer`:518), lands `/document` on `conformance/<KEY>-…` straight after that handoff. That branch can carry annotated `prd.md`, `specification.md` or `epic.md` (PH:466). `/document`'s `branch-check` has no prefix, so it stops only where the branch is behind (PH §6.1, *It does not*). **Today R5/R6 document from those unmerged annotations.**
- **`/release-notes` on its own open `prd/` branch.** This is the PM's recommended route. `/create-prd` Phase 6 offers `Draft the release note now — /docs-workflows:release-notes <ADDRESS> (PM) (Recommended)` with no `<merge-clause>` (CPRD:973). `handoff-to-main` leaves HEAD on `prd/<KEY>-<slug>`. `/release-notes` hands off with `prefix: prd` on the same folder, so it reuses that branch (PH §2.2 rule 3), and §6.2 offers *Switch* where HEAD is elsewhere. The note rides the PRD's pull request. **Here the working copy is the copy that lands with the note, and a `<default-ref>`-only read would stop the recommended route on every run.** This measurement decides D1.2.
- **Other branches.** G1 (any dirty OTHER path), a run typed mid-run, a refused switch, `status` unlisted, `misrooted`, and G2 (a person's own branch) each leave HEAD off the default branch. This includes keyless runs, which reach `/docs-audit` (R11): its B4 switches to the default branch only where no guard fired.
- **The default branch with uncommitted work.** A declined handoff, a hand edit or an unwritable `.git` leaves files uncommitted. So does a local default branch ahead of `origin`.
- **An unmerged slice allocation** (R2/R7). This is the state TF:317 names.
- **A PRD on an unmerged branch that HEAD is not on** (R1/R7). The folder test finds no `prd.md`, and the table names `/product-workflows:create-prd` — a second PRD. This is a latent instance of the rule *a not-handed-off stop names the landing, never the producer* (`docs/maintainers/rationale.md` L1).
- **An untracked profile** (R12). It reaches PS:30 through `/document` Phase 6.2 step 1, `/docs-brand` Phase 7 step 2 and `/docs-profile` Phase 5 step 2. It does not reach through the backlog runs: FH:164 (§6.1) requires the profile tracked before any pull. The population is near zero. It needs a profile that is untracked, that held a credential an older release wrote, and whose redacted copy a teammate committed. It is still a wrong question, and the fix is one step.

### 3.3 Measured: the profile's compare (git 2.56.1, scratch repositories)

| Case | `diff --quiet origin/<base> -- <p>` | `hash-object -- <p>` vs `rev-parse '<ref>:./<p>'` | `hash-object --no-filters` | `add`, then `pull --ff-only` |
|---|---|---|---|---|
| untracked, byte-identical | exit 1 (**reads as differing**) | equal | equal | exit 0, tree clean |
| untracked, CRLF, `core.autocrlf=input`, LF upstream | exit 1 | equal | **differs** | exit 0 |
| tracked, clean CRLF copy, same settings | exit 0 | — | differs | — |

The first pull exits 1 in both untracked cases. So the right test is `phase-handoff` §3.2's *Worktree matches the ref* hybrid (B67, PH:288): `diff --quiet` where `ls-files --others` lists nothing, otherwise the **filtered** `hash-object` against the ref's blob, with a link counting as differing. **B78's shared form (PH:91, `hash-object --no-filters`) answers a different question**: whether removing a copy loses nothing. It would send the CRLF case to step 4, though the `add` and the pull succeed, since `git add` stores the filtered blob.

### 3.4 Already fixed since TF:315 was written — none

All five sub-items of TF:315 stand. DOC:516–520 and RN:377 read the working tree. AUD:158 reads `HEAD`. DOC:289 passes no `epics_at`. Both tables read where the files stand. `grep -c 'not landed\|allocation is not on the default branch'` prints 0 for DOC and for RN. Both NO-REF sites stand. PS:32 is unchanged. `git log --no-merges fcbd70ff4..origin/main` (`fcbd70ff4` wrote TF:315, 2026-12-08) over the four files lists 25 commits — among them DOC-D-G1's batches, B79, TAIL-G1's census fixes, `/fix`'s introduction and the docs push-and-PR finish — and none of them changed these sites. Three TF claims are re-anchored: TF:318's *about line 289* is DOC:291 now; TF:327's `document.md:289` is DOC:291 too; `release-notes.md:865` still matches.

## 4. Per defect: sites, decision, form, precedent

### D1 — DOCS-UNGATED-READS

**D1.1 `/document` reads its documents at `<default-ref>` (R1, R5, R6).**
- **What Phase 3 reads moves.** Everything Phase 3 reads under the PRD folder is read with `git show "<default-ref>:./<path>"`, the Epic folders listed at that ref. That covers `prd.md`, the `specs` files, each Epic's `epic.md`, `specification.md` and `design.md`, and every other gated deliverable. `implementation.md` and the `_conformance.md` records are the exceptions; they stay as Phase 0 and §7.8 read them.
- **Lines for what it did not read.** A document the working tree holds that the ref lacks, or holds otherwise, gets a `Landed copy:` line in the two forms CMP:53 prints. A ref read adds nothing to `inputs_read`.
- **The agents read the same copies.** The copies Phase 3 read are written into a run-scratch directory laid out as the PRD folder. That directory is `doc-planner`'s `specs_dir` and `doc-reviewer`'s *PRD folder path*. Phase 5.6's image scan keeps the working-tree folder, since images are no gated deliverable.
- **R1 becomes a state read.** It reads `prd.md`'s state as §4.4's *The first missing document* reads a document:
  - On `<default-ref>`, the run goes on.
  - On a plugin branch, or in the folder (committed elsewhere or not), it is a new stop, `DOCUMENT_PRD_NOT_LANDED`. The stop names the state and the landing as *Naming a landing* (PH:700–704) words them, under `prd/`, and never names `/create-prd`.
  - Nowhere, it is `DOCUMENT_NO_PRD`'s table, as today.
- **Where there is no other copy** — a specs tree that is no git repository, a folder outside the work tree, or no `<default-ref>` — each file is read where it stands, and no line is printed.
- **Precedent.** `/dev-workflows:implement` Phase 1.7 and `/dev-workflows:ready` Phase 2 (B70 `d3e5079d2`), the nearest equivalent: a non-producer reading a PRD folder for content. `/ready`'s *hands its reviewer the copies its reading keeps* is the model for R6. The not-landed stop follows `/design`'s `DESIGN_EPIC_NOT_LANDED` and `/epics`' `EPICS_PRD_NOT_HANDED_OFF`, worded by *Naming a landing*. §5 rule 2 already lets a `<default-ref>` reader stop where the folder holds a copy the ref does not (`/brd-split`, `/brd-interview`, `BRD_PACKAGE_ROUNDS_NOT_LANDED`).
- **Why not a gate.** `/document` hands nothing off in the specs repository, and a gate would add the repair offer and stops of PH §3.3 for no reader's benefit.

**D1.2 `/release-notes` reads at `<default-ref>`, save on its own `prd/` branch (R7, R8).**
- **The rule is D1.1's**, for `prd.md` and the focus Epic's files, and for `change_type`, `release_notes_category` and each conformance entry's `requirement_text`, all taken from the copy read.
- **The exception: HEAD is the run's own branch.** That is the branch §2.2 rule 3 would reuse for this run's handoff: prefix `prd/`, `branch-key` resolving it to a key of the run key set, `branch-merged` reading it unmerged. There each file is read as **HEAD** holds it, `git show "HEAD:./<path>"`. That is the committed copy, the one that lands with the note. A working copy differing from HEAD's gets a line naming it as uncommitted and not read.
- **The PRD stops.** A `prd.md` that neither copy holds is `RELEASE_NOTES_PRD_NOT_LANDED` where the folder or a plugin branch holds it — declined handoffs, hand edits and G2 branches among them — and `RELEASE_NOTES_NO_PRD` where it is nowhere.
- **Order.** Both PRD stops come **after** `branch-check`, so §6.2's *Switch to `prd/<KEY>-<slug>`* is asked first where the PRD sits on the run's own open branch.
- **Precedent.** D1.1's form, plus row B's notion of the run's own branch (PH §3.3 row B: *branch ownership, not artifact authorship*). §5 rule 2's grounding exception is reasoned the same way, by what the run's handoff carries (§2.2's stack test).
- **Why not D1.1 alone.** It would stop the PM route measured in *Which states reach them* on every run until the PRD merges. It would also force a `<merge-clause>` onto CPRD:973 and end the note's ride on the PRD's pull request. This exception needs approval by name (**Q3**).

**D1.3 `/docs-audit` reads the specs tree at `<default-ref>` (R11).**
- **The ref.** Phase 2.5 step 2's `ref` becomes the commit `<default-ref>` names. `<default-ref>` is read from the last `start` JSON's `default_ref`, as `/docs-write` reads it, and resolved by `rev-parse --verify --quiet '<default-ref>^{commit}'` held to the object-id class (`backlog-run.md` §8).
- **The listing.** Steps 3–4 list `ard.md` and `release-notes.md` at that commit, and read titles and version headings there.
- **The line.** A file the working tree holds that the commit lacks gets backlog-run §8's `Specs:` line in its kind's form, and is not enumerated.
- **No default branch.** Where `<default-ref>` does not resolve, the inventory is `SKIPPED` with that reason, as step 1's skips are.
- **The release kind moves too.** AUD step 5 records the specs tree as one `sources[]` entry with one `ref` for both kinds, so moving the `decision` kind alone would leave that entry misstating the `release` kind's ref. `/docs-write` already reads both kinds at `<default-ref>` alone, and refuses a release surface whose drafts are not there (**Q5**).
- **Precedent.** `/docs-write` and `/docs-verify` (`backlog-run.md` §8), the same plugin's readers of the same files.

**D1.4 `multi-component-test` passes `epics_at` `<default-ref>` (R3).** The test serves §4.4's *The first missing document*, which passes `<default-ref>` (CMP:56). Precedent: B71 `8757b9c1a`, and the dev-workflows callers in B70. Consequence: CMP:56's *A caller that passes neither … `/docs-workflows:document` alone* names no caller (a truth edit; the default rule is kept).

**D1.5 The two remedy tables read the slice's files as the stops they name read them (R2, R7).**
- **The copy read.** The slice's `brd-link.md` and `coverage-ledger.md`, and the parent's ledger that an empty gate set reads, are read as `<default-ref>` holds them, with no `Landed copy:` line.
- **The not-landed row.** It is tested before the slice rows. Each file the folder holds that the ref lacks is named by path with its state and landing, under `brd/`, and no test is read.
- **The landing line.** A failing row is followed by the landing line where a working copy differs from the ref's.
- **Whose wording.** Both come from §4.4's rung (*Two states of the slice's own two files*). That rung is the restatement of CLF §5.2 for a plugin that cannot read CLF, which `docs-workflows` cannot.
- **Precedent.** `/epics` step 1b's table, `/update-prd` step 4, `/idea` and `/prd-proposal` (B70 `b04319ad3`, `c512cf61f`).

**D1.6 The two restatements carry the rung's two states (R4, R9).** After the no-`parent:` sentence comes a *not landed* sentence: each file by path, its state and its landing, under `brd/`, naming nothing else. The failing-outcome sentence gains the landing line. This is `/dev-workflows:design` Phase 0 step 3's form (B70 `c4164b5d0`). The alternative, a bare pointer to the rung, was rejected: each restatement says what replaces which run in its own text, which a pointer would lose. DOC:291's *printed in four of the forms* count is re-derived after the edit.

**D1.7 The consequential edits (by subject, not by site).**
- DOC:291's *Nothing in this command has checked these documents against the default branch* is no longer true of `prd.md`.
- RN:863's *Phase 0 step 1 tested that file only in the working tree* is no longer true.
- RN:786 and RN:791's *`/docs-audit` reads the drafts at `HEAD`* become *on the default branch alone* (if Q5).
- LIN:105's reason *the caller writes from the checkout's copies* is false for `/document` after D1.1 (**Q7**).
- CLF:720–722's *`DOCUMENT_NO_PRD` … `RELEASE_NOTES_NO_PRD` read the two files from the working tree … a defect that plugin's maintainers hold* is false. Both join that paragraph's closed list, a `product-workflows` truth edit.
- The rules maps for `/document` (`docs-workflows-2.md`:22), `/release-notes` (`release-notes.md`:20) and `/docs-audit` (`docs-workflows-backlog-map.md`:16).
- The three command pages, among them the stop list in `docs/commands/release-notes.md`:82, and `docs/reference/docs-coverage-model.md`:9.

### D2 — NO-REF-WORDING

| Site | Today | Becomes | Precedent |
|---|---|---|---|
| DOC:291, the slot's first state | `in its folder and on no ref` | `in its folder and not committed`, as *Naming a landing* reads and `/design`'s slot reads | B72 `29d0dd28c` |
| RN:865 | `the prd.md in its folder and on no ref` | `the prd.md in its folder and on no branch this plugin hands off` | B72 `7491f1d67`, PH §3.3 row F |

The literal is counted before (2) and after (0) over claim-sweep refinement 4's scope (`.claude/rules/claim-sweep.md` refinement 7).

### D3 — The profile's untracked copy

PS:32 step 1's first comparison takes PH §3.2's hybrid, restated inline as B67 restated it at each site (`brd-package.md`:355–362).
- **An untracked profile.** Where `git -C '<top>' ls-files --others -- ':(literal).dev-workflows/docs-profile.yml'` prints the path: a link (`test -h`) differs. Otherwise compare `git -C '<top>' hash-object -- '.dev-workflows/docs-profile.yml'`, the path bare and never `./`, with `git -C '<top>' rev-parse --verify --quiet 'refs/remotes/origin/<base>:./.dev-workflows/docs-profile.yml'`. Equal prints `profile vs origin exit 0`, and anything else prints a non-zero status.
- **A tracked profile.** Where it prints nothing, keep today's `diff --quiet`.
- **The steps after it.** Step 2's `add` and second pull then take the untracked case, as measured (*Measured: the profile's compare*). A sentence says why the diff alone is not used. No new citation, so no check-16 preamble.

Step 4's text claims for an untracked copy what cannot be: the rewrite *may be what stopped the pull*, when an untracked profile stops it whatever its bytes (**Q8**).

## 5. Open questions — each with a recommendation

| Q | Question | Recommendation | What the answer changes |
|---|---|---|---|
| **Q1** (GIT-G1) | Name in §5 rule 2 (PH:719) `/document`'s and `/release-notes`' Phase 3 reads, `/document`'s agents' copies and their two `*_PRD_NOT_LANDED` stops, as reads of `<default-ref>` alone, as B70 and B71 named each moved read | **Approve** | No: the reads still ship and are correct, but §5 rule 2's catalogue of `<default-ref>` readers omits them |
| **Q1b** (GIT-G1) | Name `/document` Phase 3 and `/release-notes` Phase 3 among the `<default-ref>` readers in §4.0's `epic.md` row (PH:492), beside T2 | **Approve** | No: §4.0's row stays true but incomplete |
| **Q2** (GIT-G1) | In §5 rule 2, replace *`DOCUMENT_NO_PRD` … still read the two from the working tree … that plugin's to move* by adding both tables to the closed list *the readers that only name what those tests name … and no others* | **Approve** | No: deleting that sentence (a truth edit) would leave the closed list excluding two readers that now read so — two live contradictory sentences |
| **Q3** (GIT-G1) | Add a §5 rule 2 exception: `/release-notes` on its own open `prd/` branch reads HEAD's committed copy, because its handoff reuses that branch and the note lands beside that copy | **Approve** | No: D1.2 reads `<default-ref>` always. The PM's recommended run after `/create-prd` stops until the PRD merges, CPRD:973 needs a `<merge-clause>`, and the note no longer rides the PRD's pull request |
| **Q4** | After a `/create-prd` handoff that committed no `prd.md` (*Declined by the user*, *Gate failed*, *Commit failed*, *Switch refused*), its recommended *Draft the release note now* leads to `RELEASE_NOTES_PRD_NOT_LANDED`. Fix in this batch? | **Yes**: one sentence in CPRD Phase 6's question text, on those outcomes only, saying `/release-notes` stops until the PRD is committed and that its stop prints the commands. `product-workflows` patch | No: logged to TF as a product-workflows item. The decline's own option already warns *the next phase will stop until this is on main* (PH §4.3), so nothing misleads, but the offer stays one of a run that stops on arrival |
| **Q5** | Move `/docs-audit`'s `release` kind to `<default-ref>` with the `decision` kind | **Yes** (one ref per `sources[]` entry; `/docs-write` refuses the rest anyway) | No: two refs for one source (a backlog-format change), or the ARD alone moves and `sources[]` misstates one kind's ref |
| **Q6** | `/release-notes`' `run_phase` presence glob (R10) | **Move it** to the copy Phase 3 reads — `<default-ref>`'s tree, or HEAD's on its own branch — and rewrite RN Phase 0's *the same inference `emit-cost` applies in Phase 11* to say the two can differ where a specification or design is only in the working tree. Phase 11 and `cost-emission` (TAIL-G1's) are untouched | Leave it, and name it in §5 rule 2 as a read that only picks the stage — a further GIT-G1 approval. It still lets an uncommitted spec write `stage: dev`, which `/ready` counts toward *Release Preparation* |
| **Q7** | LIN:105's checkout test (*this checkout's copy differs …*, which withholds `current`) for `/document` | **`/document` keeps step 3's rule, as `/ready` does**, its `Landed copy:` lines reporting what the check did not read. The test and its reason stay for `/release-notes`, which writes from HEAD's copy on its own branch. A `workflows-core` edit, not GIT-G1 | No: keep the test and re-reason it. `/document`'s report then never says `current` over a checkout difference that nothing it wrote rests on |
| **Q8** | PS:35 step 4 for an untracked profile that differs from `origin`'s | **Yes**: step 4's text says the profile is untracked here and `origin/<base>` commits one, which git will not pull over whatever its bytes | No: the hedged *may be what stopped the pull* stays false in that state. The population is near zero |

**No *Ending early* clause is needed.** `DOCUMENT_PRD_NOT_LANDED` sits in DOC Phase 0 step 1, after its `branch-check` paragraph, so DOC:60's *step 1's `DOCUMENT_*` stops* covers it. `RELEASE_NOTES_PRD_NOT_LANDED` falls under RN:33's *each `RELEASE_NOTES_*` stop*. Both take the refusal tail as their siblings do. A reviewer who finds a different placement turns this into a question for TAIL-G1's owner.

## 6. GIT-G1 edits, by name

**Truth edits** (standing approval; each named before and after in the pull request):
- **T1**, PH:719 §5 rule 2: drop *and `/docs-workflows:document`, which passes neither and so reads as `worktree` does, its reads … being that plugin's to move* (made false by D1.1 and D1.4).
- **T2**, PH:492 §4.0 `epic.md` row: drop the same clause.
- **T3**, PH:488 §4.0 `release-notes.md` row: `/docs-audit` reads the drafts *at the specs repository's `HEAD`, so a declined draft is missing from it* becomes *on the default branch alone, …* (if Q5).
- **T4**, PH:719: the *still read the two from the working tree* sentence goes, as Q2's edit replaces it.
- `scripts/reference-parts.py` regenerates the parts that hold §4.0, §4.4 and §5.

PH:708's *read the slice's ledger by their own rows, not through this rung* was re-read and stays true.

**Edits needing approval by name:** Q1, Q1b, Q2 and Q3 — and, only where Q6 is answered *leave it*, its naming of `run_phase` in §5 rule 2. Each is in this design's open-questions table with its recommendation.

## 7. Release shape and coupling

| Plugin | From → to | What |
|---|---|---|
| `docs-workflows` | 1.55.0 → **1.55.1** | DOC, RN, AUD, PS; the three command pages, `docs-coverage-model.md`; CHANGELOG |
| `workflows-core` | 1.114.4 → **1.114.5** | PH (T1–T4, Q1–Q3, Q1b), CMP:56, LIN (Q7), regenerated parts; CHANGELOG |
| `product-workflows` | 3.99.10 → **3.99.11** | CLF §5.2's closed list; CPRD Phase 6's sentence (Q4) and its page; CHANGELOG |

Patch bumps, as B70 to B72 released the same class of change. The versions are free on `origin/main` `26616f10c`, re-checked locally; no fetch was made. Re-check them at build time.

**The coupling bullet.** One bullet in `.claude/rules/plugin-updates-coupling.md`: *Update `workflows-core` 1.114.5 with `docs-workflows` 1.55.1 and `product-workflows` 3.99.11.*
- Beside an older `workflows-core`, 1.55.1's `/document` still meets LIN's checkout test and withholds `current` over a checkout difference (Q7). Its other reads need nothing newer: the rung's two states, *Naming a landing* and `epics_at` exist since 1.109.11.
- Beside an older `docs-workflows`, 1.114.5's §5 rule 2 and CLF §5.2 name reads that release does not make.
- 3.99.11's sentence names a stop that older `docs-workflows` does not make.
- No run breaks in any direction.

Read `plugin-updates.md` before writing the update commands, and name all three plugins.

## 8. Risks

- **The PM route (Q3 declined).** Every PM run straight after `/create-prd` would stop: the largest population this batch touches.
- **Two agents reading a scratch directory.** `doc-reviewer` cites paths in its findings. Its brief must say the copies stand for `<PRD folder>` at `<default-ref>`, and triage maps a path back before it acts.
- **`specs_dir` splits in two.** Images stay in the working tree and documents move to the copies, so the builder names two variables. One name left in two roles would scan images in the copies directory.
- **One line per path per run.** CMP §3 prints `epic.md` `Landed copy:` lines once in the run, and D1.1 prints its own for the same paths.
- **A behind local default branch.** `/release-notes` on a local default behind `origin` reads `<default-ref>`'s (newer) copy while its handoff cuts at HEAD. This is no worse than today and is not addressed.
- **The `release` kind disappears for a while.** A draft on an unmerged `prd/` branch leaves `/docs-audit`'s `release` kind until it lands (Q5), which is intended.
- **Sweep misses.** "working tree" is a common phrase, so the sweep runs by **subject** (refinement 6): each reader of `prd.md`, `epic.md`, `ard.md`, `brd-link.md` and `coverage-ledger.md` in DOC, RN and AUD, and every sentence in scope that names one of those three commands as a reader.

## 9. What a reviewer should test

1. **The profile, in scratch repositories** — the three rows of *Measured: the profile's compare*, with the old and the new step 1. New: the untracked identical copy prints `exit 0`, and `add` plus pull exit 0. A link differs. Old: exit 1.
2. **The PM route.** After `/create-prd` hands off, `/release-notes` stays on `prd/<KEY>-<slug>`, reads HEAD's copy, prints a line for an uncommitted edit, and stages the note on the same branch.
3. **`/release-notes` after a declined `/create-prd` handoff** stops with `RELEASE_NOTES_PRD_NOT_LANDED`, landing under `prd/`, never naming `/create-prd`. CPRD's offer text says so (Q4).
4. **`/document` after `/conformance`'s unmerged handoff** reads `<default-ref>`'s `prd.md` and prints `Landed copy: … differs`. `doc-planner` and `doc-reviewer` read the copies.
5. **`/document` with `prd.md` only on an unmerged, unchecked-out `prd/` branch** gets `DOCUMENT_PRD_NOT_LANDED`, naming that branch's landing, never `/create-prd`.
6. **A slice whose `brd-split` allocation is unmerged.** Both tables print the *not landed* form under `brd/`. A differing ledger gets the landing line after a failing row.
7. **`multi-component-test`.** An Epic only in the working tree adds no target, and the line prints once.
8. **`/docs-audit` on a G1-kept plugin branch** holding an unmerged `ard.md`: not enumerated, and a `Specs:` line. `sources[]`'s ref is `<default-ref>`'s commit.
9. **The counts.** `on no ref` 2 → 0. The rung restatements carry *not landed* (count 0 → ≥ 2). The claim sweep's before and after counts over refinement 4's scope.
10. **The gates.** The `.github/workflows/validate-catalog.yml` chain, `reference-parts.py` check and regenerate, `check-docs.sh` (pages list the new stops), id-grammar and mermaid.

## 10. Left to the builder

- **Wording.** The exact text of both `*_PRD_NOT_LANDED` stops, of the `Landed copy:`, `Specs:` and own-branch lines, of LIN's split (Q7) and of PS step 4's untracked clause (Q8).
- **The copies directory.** Its mechanics (`mktemp` where `workflows-core:run-flags` puts a run's files, its removal on every exit) and its layout, mirroring the resolved folder's level for `specs_dir`.
- **Where each test sits** in RN Phase 0, keeping the constraint that §6.2's question comes before either PRD stop. DOC's stop stays inside step 1.
- **The listing commands.** `/docs-audit`'s at-commit listing (`ls-tree -r`), held to `addressing` §2's class as step 5's paragraph already requires.
- **The rest of the release.** The pages, the three CHANGELOG entries, the coupling bullet, the rules-map edits (bound by `instruction-file-maintenance`), and TF's two entries deleted on closing (the profile item lives in the DOC-D-G1 ledger, not TF).
- **The verification record**, written last.
