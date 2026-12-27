# LB10 — a large `/prd-ground` run fits: claims split across grounders, and no call too large

`docs/superpowers/to-fix.md`'s LB10, from a live BRD-route engagement (a slice of 294 requirements grounded against 7 repositories). The maintainer approved designing it on 2026-12-08, chose approach A below the same day, declined approach B for now, took D4 and approved this design (2026-12-08).

## 1. Intent

`/product-workflows:prd-ground` should finish a run of that size with the command as written, with no protocol improvised beside it. The live run could not: one `code-grounder` per repository with every claim would not fit, so the operator cut 30 claims per dispatch, wrote inputs and outputs as files and parsed the returns by hand.

The run folder (`workflows-core` 1.99.0, `product-workflows` 3.87.0) already fixed half of it: results go to files with receipts, and a stopped run resumes. What is left is two things:

- one grounder still gets a repository's every claim;
- several single calls (a write, a dispatch's input) grow with the claim count past what one call carries.

## 2. What was measured

All figures are for 294 claims × 7 repositories, at about 1 KB a finding block. The research is in the lead's notes, every figure with its line.

- **One `code-grounder` result is about 300 KB**, written in one here-document (`agents/code-grounder.md`'s Output). The cap is 128 KiB (`docs/maintainers/rationale.md`, *evidence-check*, *The manifest goes in parts*).
- **Every `design-grounder` dispatch carries every claim finding of every repository** as `cg_findings` (`commands/prd-ground.md` ~1864–1872): about 2 MB, typed twice (`dispatch --input -`, then the Agent prompt).
- **`phase6.json`** is written in one here-document (~1978): about 600 KB where prerequisites hold frozen decisions.
- **`phase8.json` and the Phase 8 grounding files** are composed by the orchestrator: about 2 MB of blocks.
- **The orchestrator reads about 2 MB of grounder results and about 5.5 MB of verifier results.** No context holds that at once. The run folder makes a run survivable across compaction and restarts only where each step reads what it needs from files in bounded parts.

## 3. Goals, non-goals, anti-goals

- **Goal.** A run of that size completes as written. No single tool call (a write, a here-document, a dispatch's input, a printed report) carries more than 64 KiB, and no step needs every finding in context at once.
- **Goal.** Above a stated claim count, a repository's claims are split across `code-grounder` dispatches of a stated size.
- **Non-goal (approach B, declined for now).** Moving Phase 5, 7 and 8's mechanical work into a script, with the agents returning JSON. The orchestrator still reads and composes; this design only bounds what each call carries.

  *Amended 2026-12-26: a smaller program was built since, `product-workflows`' `scripts/findings.py`, which looks findings up, holds each answer against its input, copies entries and puts edits in place. It decides nothing, and approach B stays declined (`docs/maintainers/rationale.md`, *A program that checks and does not decide*).*
- **Non-goal.** Merge and reconcile helpers, and a return parser. The operator suggested them. They are part of B, and B58's refusal still holds under A (`rationale.md`, *Refused: the script building the manifest itself*): the returns are YAML whose free-text notes no standard-library parser reads.
- **Anti-goal.** Anything that weakens verification: a batch whose make-up depends on an answer, a sample, a cheaper tier, or a derive dispatch reading anything that carries a finding's answer (`.claude/rules/prd-ground-verification.md`; D4 below makes the one amendment, a file holding the claim list alone). Splitting touches grounding only. Phase 7's batches, their cap of 25 and their order are unchanged.

## 4. Approaches

- **A. Make it fit (chosen).** Split the claims, and bound every call that grows with the claim count. Medium-sized: `/prd-ground`, `code-grounder` and `design-grounder`, and their docs. With D4, also `grounding-verifier` and `.claude/rules/prd-ground-verification.md`.
- **B. Make it lean (declined for now).** A, plus a standard-library script that owns the mechanical rules of Phases 5, 7 and 8 as their only copy, with JSON returns. It answers B58's "second copy of Phase 7" by moving the rules, not copying them. It is GIT-G1-sized. It stays open as its own track if runs of this size recur.
- **Splitting alone (rejected).** It leaves the design dispatch's 2 MB input and the over-cap writes in place, so the run still breaks.

## 5. The design

### 5.1 Splitting a repository's claims (D1)

- **Threshold and size.** A repository with more than 30 claims to answer (Phase 5's set: the whole list, or the claims no on-file finding answers) is cut into ⌈n/30⌉ chunks of near-equal size, sizes differing by at most one, in claim-list order. A repository with 30 or fewer is one dispatch, exactly as today.
  - **Why 30.** The live run's 30 worked. A chunk's result is then about 30 KB, inside the bound. `code-grounder`'s 30-second cap per claim bounds a chunk at 15 minutes of search.
  - **Why near-equal.** 31 claims become 16 + 15, not 30 + 1.
- **Ids.** A one-chunk repository keeps `p5-cg-<repository>`. A split one's chunks are `p5-cg-<repository>-<c>`, `<c>` counted from 1. Resume counting already matches an id followed by `-` (~819–827), and no id form holds a `-`.
- **Repository-wide finding index.** Each chunk numbers its own findings from `CG#1`, as `code-grounder`'s contract says. The run reads chunk `c`'s `CG#k` as the repository's finding `K = (claims in chunks 1..c−1) + k`.
  - Everywhere the command now says "the finding its Phase 5 dispatch numbered `CG#k`", it reads `K`: the stable number's `o = 2K − 1`, and Phase 4.5's `p45-cg-<repository>-cg_<K>`. `P` already exceeds twice the claim count.
- **Order.** The BRD-wide renumbering runs in repository-resolution order, then chunk order, then each chunk's own order. That is claim-list order, as today.
- **References.** Each chunk's return is mapped through its own table, as each dispatch's is today (a `CG#n` in a return names that return's own finding).
- **The known set.** It is the union of the repository's chunks' claims (Phase 8's frame-set rule, ~2803).
- **Concurrency and stops.**
  - Concurrency stays at most 4 `code-grounder` dispatches per Agent message, across all chunks.
  - Each chunk checks its pin, so `COMMIT_MISMATCH` still stops the run as today. Saved chunks are redone after `--rebaseline`, since the commit is in their input.
- **Phase 1's cost statement.** G is Σ over repositories of ⌈n_r/30⌉. "Carries all N claims" becomes "carries at most 30 claims". The builder derives the time term again from the same model.
- **Agent and docs.** `code-grounder`'s description ("one instance per repo") and the command page's two sentences change with the command.

### 5.2 `design-grounder` reads the code findings from files, and is split too (D2)

- **One part per chunk.** As Phase 5 reads each `code-grounder` return back, it writes that return's claim findings into one `cg_findings` part, with:
  - Phase 4.5's replacement applied;
  - every id in stable numbers;
  - only the fields `design-grounder` takes (id, claim, verdict, evidence, commit).

  It writes the part with `put` (`workflows-core:run-folder`, invariant 6), once, and reads it back thereafter.

  *Amended 2026-12-09 by the build's Task 4, its rulings R1 and R11 as its review left them, named in `product-workflows` 3.99.0's CHANGELOG, Departures from the approved design: the parts are written as the design pass begins, not as Phase 5 reads each return back — by then every chunk has returned and each finding has passed Phase 4.5's rule, and, where the run folder is open, a chunk's part is written only once each Phase 4.5 re-dispatch whose replacement it holds is recorded done — and none where no design pass runs, under `--no-design` or with no frame set (R11); and a part is named `scratch/cg/<id>.<nonce>-<s>.yaml`, `<s>` the stable number its chunk's `CG#1` takes, where the plan's PD7 keyed it to `<id>.<nonce>` alone, since a part is never written again once it stands and a chunk whose findings' stable numbers have moved since an earlier session wrote its part must get a new one (R1).*
- **What the dispatch carries.** Each frame set's dispatch attaches every part (`dispatch --attach`, which the fingerprint covers), in place of the inline `cg_findings`. Its prompt names the parts' paths.
- **How the agent reads them.** `design-grounder` searches the parts, by a claim's requirement id or a term, and never reads them whole.
- **Where the folder is unavailable.** The parts go to files under the session's scratchpad (`workflows-core:run-flags` §7), named in the prompt the same way.
- **What it saves.** The 2 MB input goes. So does its second typing, and the orchestrator types each part once, from a return of about 30 KB.
- **The claim list goes as a file too.** It is about 65 KB at 294 claims and grows with the BRD. It is written once with `put` and attached to every `design-grounder` dispatch, in place of the inline list.
- **`design-grounder` is split above the same threshold.** Class 2 ("a requirement asks for a field no frame shows") can produce a finding for nearly every claim a frame set does not cover. That puts one frame set's result past the bound at this size, and the agent writes it once, whole, with `Write`. So above 30 claims, each frame set gets:
  - **one class-1 dispatch**, given the whole claim list and emitting class 1 alone. "A frame shows a field no requirement asks for" is a negative over the whole list, so it can't be split. Its output grows with the frame set's fields, not with the claims.
  - **one dispatch per claim chunk**, chunks cut as D1 cuts them, each emitting classes 2–4 for its own claims only. Each class is a negative over the frame set, or a test of one requirement, so a chunk decides it alone.
- **Ids and stable numbers for a split frame set.** The dispatches are `p5-dg-<frame set>-f` (the class-1 pass) and `p5-dg-<frame set>-<c>`. `[DG#n]` findings are not one per claim, so D1's `K` cannot place them. The dispatches' numbers are interleaved instead: a dispatch's `k` becomes `k′ = (k − 1)·S + b + 1`, where `S = 1 + C` is the frame set's dispatch count, `b` is 0 for the class-1 pass and `c` for chunk `c`, and the stable number is `DG#<H′ + 2k′ − 1>`. Every `(k, b)` gives a distinct `k′`, whatever any dispatch returns. It depends on the claim count alone, and where `S` is 1 it is today's `DG#<H′ + 2k − 1>`. The BRD-wide renumbering takes the class-1 pass first, then the chunks in order. *(Corrected 2026-12-08, at planning: the first wording gave each dispatch a band `b·B + k` sized by the claim count. The class-1 pass's output grows with the frame set's fields, so a class-1 pass returning `B` or more findings collided with chunk 1.)*

### 5.3 Every call stays within a bound (D3)

- **Two numbers.** The hard limit is Linux's 128 KiB on one command-line argument, which a here-document typed into one shell call is passed as. The target is 64 KiB, half of it, the bound `evidence-check.py`'s parts already use.
  - **The target** binds every write and every input this design creates or rewrites.
  - **Phase 7's dispatch inputs** keep their cap of 25 findings and are held to the hard limit, measured. At this size a compare input is 50–75 KB.
- **A target, shown by measurement, not a guard in every call.** The orchestrator cannot measure a part's bytes before it types it. So the prose fixes counts that keep each part within the target at the measured rates, and the synthetic check below shows it. An outlier that passes the hard limit meets the failure handling that already exists. A `result_path` write that fails is `INPUT_MISSING`, met as *Saved dispatches* says.
- **Writes that pass the target at this size go in parts:** `phase6.json`, `phase8.json` and the Phase 8 grounding files. Each is written in parts, or as several files, with its readers changed to match.
- **The Final report writes no overflow file, and drops nothing.**
  - Its per-finding lists are grouped by cause with their ids, `<cause>: <count> — <ids>`, as LB6 groups the contradicts. Where a written grounding block holds a finding's detail, the group names the file and the value to search for, instead of repeating it.
  - A list whose detail no file holds is printed in full: Phase 8 point 3's rewrites and the hits left standing, unresolved references, unchecked entries and parts, retries whose verdict did not differ, *extend, nothing new to add*, `code-grounder`'s notes, and the deferred class-4 gaps. A `NOT-PROVABLE` whose search ran out is told from a true refutation only by its note (Phase 5).
  - The report is printed in as many parts as the bound requires.
  - *(Corrected 2026-12-08, at planning: the first wording said the grounding files already held every list's detail, which is false for the lists above.)*
- **No step needs every finding in context at once.** The builder audits each step of Phases 5–8 that ranges over all findings (the renumbering, the reference checks, Phase 7's sets, Phase 8's census and writes, the ledger map) and states how it runs in bounded parts. Inputs are read from the saved results and the files above, never held from an earlier turn.
  - **Allowed under A:** the orchestrator keeps the state it derives (Phase 7's outcomes, settlements, flagged entries, sweep rewrites, running tallies) in run-folder files, written with `put` or `fact` in bounded parts and read back. Shell tools locate and slice saved results: `grep -n` for a `finding_id:`, a `sed -n` range.
  - **Not allowed:** a shell tool that interprets a field's value. Every decision still comes from the orchestrator's own reading. That keeps this inside A and short of B58's refused parser.

### 5.4 The verifier's copy of the claim list (D4, taken by the maintainer, 2026-12-08)

- **The problem.** Every `[DG#n]` batch's derive and compare dispatch carries the whole claim list inline (`commands/prd-ground.md` ~2064, ~2077, ~2128), about 65 KB at 294 claims. A compare input adds 25 findings with their evidence, controls and derived entries, about 60 KB. That makes about 125 KB, at the hard limit at this size and over it for any larger BRD.
- **The proposal.** Attach the claim list as a file to those two dispatches, as D2 does for `design-grounder`.
- **Why it needed the maintainer.** It amends a recorded invariant, and the maintainer approved the amendment. `.claude/rules/prd-ground-verification.md` says that in derive mode `grounding-verifier` "reads nothing under the run folder but its own `result_path` file", and compare reads nothing there either. The amendment would add "and the claim list its dispatch attaches". The claim list holds the requirements' ids and text only: the premise, which derive already carries inline. It holds no verdict, evidence, control or citation, so blindness holds.
- **What the amendment avoided.** A `[DG#n]` batch would have to shrink below 25 as the claim list grows, which ties the batch's make-up to the BRD's size. The other way is to cut the inline list by finding class, which ties the input to a property of each finding.

### 5.5 Unchanged

- Phase 7's batching, its cap of 25, its order, blindness and settling.

  *Amended 2026-12-09 by the build's Task 3, its review's C2, named in `product-workflows` 3.99.0's CHANGELOG, Departures from the approved design — for this bullet and §3's "Phase 7's batches … are unchanged" alike: Phase 7's retry and second-opinion batches are built only once every dispatch that can add to them has returned — a retry derive once every dispatch of its group in its unit but the unit's retries, a retry compare once every retry derive of its group in that unit, a second opinion's derive once every dispatch of its group in the pass its disputes came from, that pass's retries included, has returned, and its compare once every second-opinion derive of its group has — each batch's findings read from Phase 7's state files, so each holds the same findings in every session. Before, which findings shared a retry compare depended on when each derive returned. The cap of 25, the order, blindness and settling are unchanged, and no batch's make-up depends on a finding's answer.*
- The evidence check's parts.
- The run folder's fingerprints and reuse rules.
- B58's refusal.

## 6. Constraints

- Every rule in `.claude/rules/prd-ground-verification.md` and `.claude/rules/workflows-core-run-folder.md` holds. In particular, inputs a later session builds again must come out byte for byte the same, so every part above is written once with `put` and read back.
- The family's prose rules apply: prose is executed, the claim-expiry sweep, sentence context.
- Releases: `product-workflows`. `workflows-core` is involved only if a shared reference's sentence changes; if so it takes 1.109.15 or later.

## 7. Left to the builder

- The exact part sizes and file names, within 64 KiB and the run folder's naming.
- How the written parts of `phase6.json` and `phase8.json` are read back.
- The parts for `--no-code`, which has no returns to cut them from, and the cost statement's G before the per-repository counts are known (the full claim count as the upper bound).

## 8. The synthetic check

It is an analytic model, run once and recorded in the verification record, as B58 measured its 574,233-byte manifest. It is not a driven run of the command and not a committed self-test.

- A script generates findings, claims and inventories at the measured rates for 294 × 7.
- It computes each call's bytes from the command's own templates, and shows each within its bound.
- A hand trace shows that a split repository's stable numbers equal those of the same claims sent in one dispatch, and that a split frame set's interleaved numbers never collide.
