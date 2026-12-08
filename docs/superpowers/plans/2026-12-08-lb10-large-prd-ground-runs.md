# LB10 — a large `/prd-ground` run fits — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `/product-workflows:prd-ground` finishes a 294-claim × 7-repository run as written: a repository's claims are split across `code-grounder` dispatches above 30, and no single tool call (a write, a here-document, a dispatch's input, a printed report) carries more than 64 KiB.

**Architecture:** Approach A, with D4. Phase 5 cuts each repository's claims, and above 30 claims each frame set's design pass, into chunks of at most 30. The claim list and the code findings `design-grounder` reads become run-folder files written once with `put` and attached; the `[DG#n]` verifier dispatches attach the claim list too. Every all-findings step of Phases 5–8 reads saved results and state files in bounded parts. `phase6.json`, `phase8.json`, Phase 8's grounding-file writes and the ledger map go in parts, and the Final report's per-finding lists become groups with counts.

**Tech Stack:** Markdown command, agent, reference and rules files that agents execute literally; Python 3 standard library (`ledger-evidence.py`, the scratch model); the gates `.github/workflows/validate-catalog.yml` runs.

**Spec:** `docs/superpowers/specs/2026-12-08-lb10-large-prd-ground-runs-design.md` (approved 2026-12-08, approach A with D4). §n below is a section of it. `PG` is `plugins/product-workflows/commands/prd-ground.md`. Line numbers are at `97be7faa2` and move as tasks land, so find each site by its quoted words.

## Global Constraints

### Values the design fixes
- **Threshold 30.** A set of `n` > 30 claims is cut into `C = ⌈n/30⌉` chunks in claim-list order. The first `n mod C` chunks take `⌈n/C⌉` claims and the rest `⌊n/C⌋`: 31 → 16 + 15; 294 → four of 30, then six of 29. A set of `n` ≤ 30 is one dispatch, exactly as today.
- **Code ids.** `p5-cg-<repository>` for a one-chunk repository. `p5-cg-<repository>-<c>` for chunk `c`, counted from 1. Phase 4.5's re-dispatch is `p45-cg-<repository>-cg_<K>`.
- **`K = (claims in chunks 1..c−1) + k`** for chunk `c`'s `CG#k`. The stable number's `o` becomes `2K − 1`. Its power of ten `P`, already greater than twice the claim count, is unchanged.
- **Order.** The BRD-wide renumbering runs by repository-resolution order, then chunk order, then each chunk's own order. Each chunk's references map through that chunk's own table. The known set is the union of a repository's chunks' claims.
- **Concurrency.** At most 4 `code-grounder` dispatches per Agent message, across all chunks. Each chunk checks its pin, so `COMMIT_MISMATCH` stops as today. Saved chunks are redone after `--rebaseline`, since the commit is in their input.
- **Design ids**, for a frame set over a claim list of more than 30: `p5-dg-<frame set>-f` (the class-1 pass) and `p5-dg-<frame set>-<c>`. A frame set over 30 claims or fewer keeps `p5-dg-<frame set>`. The renumbering takes the class-1 pass first, then the chunks in order.
- **Bounds.** The target is 64 KiB (65,536 bytes) for every write and input this design creates or rewrites. The hard limit is 128 KiB (131,072 bytes), one command-line argument. Phase 7's inputs keep their cap of 25 and are held to the hard limit, measured. The prose fixes counts and adds no per-call guard. An outlier past the hard limit meets the failure handling that exists: a `result_path` write that fails is `INPUT_MISSING`, met as *Saved dispatches* says.
- **Allowed shell work** on saved results: `grep -n` to locate a `finding_id:` or an id line, and `sed -n` to slice a range. **Not allowed:** any shell tool that interprets a field's value (`jq`, `awk` or `python3 -c` testing a verdict, an outcome, a claim id). Every decision is the orchestrator's own reading.
- **Every part is written once with `put` and read back** (`workflows-core:run-folder` §5; `.claude/rules/workflows-core-run-folder.md` invariant 6). Where the folder is unavailable, it is a `mktemp` file under `workflows-core:run-flags` §7's rule, named in the prompt the same way.
- **Unchanged** (§5.5): Phase 7's batching, cap, order, blindness and settling; the evidence check's parts (`PG`:2580-2594); fingerprints and reuse; B58's refusal (no merge or reconcile helper, no return parser).

### Decisions this plan takes inside the design's latitude
- **PD1 — Phase 1's G.** §5.1 says "G is Σ over repositories of ⌈n_r/30⌉", but today G = K + F, and §5.2 also splits the design pass. The plan reads §5.1 as G's code term: **G = Σ_r ⌈n_r/30⌉ + Σ_frame sets d**, where d = 1 for N ≤ 30 and 1 + ⌈N/30⌉ above. Phase 1 prints n_r = N, the upper bound §7 names.
- **PD2 — the claim list goes in parts.** §5.2 says "about 65 KB at 294 claims and grows with the BRD … written once with put". That is at the target already, and over it for any larger BRD. So it is put as parts, each holding at most a claim count the builder fixes to fit the target at twice the measured rate (220 B a claim). Every part is attached and named in order.
- **PD3 — the class-1 pass attaches no `cg_findings` part.** It emits class 1 alone, which cites no `[CG#n]`, and `cg_findings` is optional in `design-grounder`'s contract. Every other design dispatch attaches every part.
- **PD4 — each grounding file stays one file**, appended in bounded parts. "As several files" (§5.3) would change `workflows-core:grounding-format` and every reader: `/brd-split`, `/brd-interview`, `/brd-package`, `/create-prd` and others. That is outside approach A's named files.
- **PD5 — the ledger map goes in parts.** `ledger-evidence.py` gains `--map <file>` (Task 5). A scratch estimate (`…/scratchpad/lb10/ledger_estimate.py`) gives 38,406 bytes for a first run at 294 × 7, 65,160 after one full supersession and 91,914 after two. A superseded id stays in the map (`PG`:2904-2906).
- **PD6 — a split frame set is reconciled only where every one of its dispatches returned `OK`.** One `NO_INDEX` or `STALE_INDEX` skips the set as today, and its other dispatches' findings are not kept.
- **PD7 — each part is keyed to its source's version.** The claim-list parts carry the blob of the file they were read from: `brd/brd-inventory.md`, or `prd.md` on the idea route. A `cg_findings` part carries the result name `<id>.<nonce>` it was cut from. Under `--no-code`, the parts carry `code-grounding.md`'s blob. So a changed source makes new parts and never reuses a stale one. Each chunk's inline `claims:` are copied from the claim-list parts as they hold them.
- **PD8 — the Final report drops nothing** (§5.3 as corrected at planning, 2026-12-08). Its groups keep their finding ids, as LB6's contradicts do: `<cause>: <count> — <ids>`. Where a written block carries the per-finding detail, the group adds the file and the value to search for. The lists no grounding file holds are printed in full, free text included: Phase 8 point 3's rewrites and the hits left standing; unresolved references; unchecked evidence entries and the parts not checked; retries whose verdict did not differ; *extend, nothing new to add*; `code-grounder` `notes`; `design-grounder`'s deferred class-4 gaps. The report is printed in as many parts of at most 64 KiB as it needs.

### Decided — interleaved design numbers (§5.2 as corrected at planning, 2026-12-08)
The bands of §5.2's first wording could collide: a class-1 pass returning `B` or more findings took chunk 1's slots. §5.2 now interleaves: `k′ = (k − 1)·S + b + 1`, with `S = 1 + C` dispatches, `b = 0` for the class-1 pass and `c` for chunk `c`, and the stable number `DG#<H′ + 2k′ − 1>`. Every `(k, b)` gives a distinct `k′` whatever any dispatch returns. It depends on the claim count alone, and it reduces to today's `DG#<H′ + 2k − 1>` where S = 1. Task 4's trace H2 shows no collision with a class-1 pass returning more findings than the claim count.

### Repository rules
- **Read before you edit.** Read each file in an area with the Read tool before editing there, so its rules file loads (`CLAUDE.md`, *Where the rest of the guidance lives*).
- **Prose is executed.** Every commit leaves each sentence true; no task names a later task's behaviour.
- **The claim-expiry sweep** runs in every prose task (`.claude/rules/claim-sweep.md`):
  - by subject, over refinement 4's scope;
  - literal counts taken before and after, wrap-insensitively, with `command grep`, since `grep` here is ugrep and skips ignored files;
  - the scratch counter `…/scratchpad/lb10/count.py`, which collapses whitespace per file, may be reused.
  - A hit dispositions its whole paragraph, and each task's sweep table starts the set, never ends it.
- **Size budgets.** Each budget is counted with `python3 -c "print(len(open(p,encoding='utf-8').read()))"`:
  - `CLAUDE.md` 35,968 characters: not touched.
  - `.claude/rules/brd-route.md` 19,962: it stays ≤ 20,000, or text moves to `prd-ground-verification.md`.
  - `plugin-updates-coupling.md` 18,912: past 20,000, rotate its oldest bullet to `-history-10.md` and update every list that names the history files' ranges.
- **Commits.** Run `git branch --show-current` immediately before each commit, on the task's feature branch in its own worktree. Never `git checkout` here, and never a bare `git stash`. Messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

### Gates (every task with a commit)
```bash
set -o pipefail; python3 scripts/validate-catalog.py && ./scripts/check-id-grammar.sh --root . && ./scripts/check-id-grammar.sh --baseline && ./scripts/check-docs.sh --root . && python3 scripts/reference-parts.py check-parts && python3 scripts/reference-parts.py check-citations && python3 scripts/reference-parts.py check-questions && python3 scripts/reference-parts.py check-branch-check && python3 plugins/product-workflows/scripts/ledger-evidence.py --selftest && python3 plugins/workflows-core/scripts/run-folder.py --selftest; echo "EXIT=$?"
```
Expected:
- `EXIT=0`;
- `0 error(s), 0 warning(s)`;
- `check-questions` 40;
- `ledger-evidence.py` `selftest: 20/20 passed`, 23/23 from Task 5 on.

`check-docs` takes minutes: give it a 600000 ms timeout. A task that edits `run-folder.md` runs `python3 scripts/reference-parts.py generate` first only if that file loads by part (check `skills/reference/` before editing).

### Traces and the model
- **A trace walks the prose on a named input.** It records the input, each deciding sentence by `PG:line` and quoted words, and the outcome. A step no sentence decides is a defect, fixed in that task. A trace is written against the text before the edit, where it shows the defect, and again after, where it shows the fix.
- **A probe** runs a real script on a throwaway folder under the session scratchpad, with `XDG_STATE_HOME` pointed there.
- **The model** is Task 1's scratch script, re-run by each later task over the calls that task changes.

## Review Focus

1. **The claim source changes between two sessions of one run.** A re-cut lands on `main` mid-run. The claim-list parts must not be reused stale. Expected: new parts keyed to the new blob (PD7), and every dispatch that attaches them, or copies its claims from them, is redone. Pinned in Task 3, trace T3.2.
2. **A split frame set's class-1 pass returns ≥ B findings.** A large export, and a BRD just over 30 claims. Expected: no two findings share a stable number. Pinned in Task 4, trace H2, under the open decision.
3. **The run folder is unavailable, or lost after parts were written.** Expected: the claim-list parts, `cg_findings` parts and state files are `mktemp` files, and every prompt names them. A run that loses its folder mid-way names findings the same way before and after (`PG`:1650-1653), and a derive dispatch still opens nothing but its result and the claim list. Pinned in Task 3 (T3.3) and Task 4 (T4.5).
4. **A repository's to-answer set crosses 30 between sessions or runs.** An earlier session split 31 claims, and a resume after a pull leaves 29 to answer. Expected: the old ids' results are simply not reused, Phase 0 step 10 counts both id forms, and K-based stable numbers equal the unsplit ones. Pinned in Task 2, traces T2.4 and H1 and probe P2.1.
5. **A chunk returns a finding count different from its claims**, or a `CG#k` with k beyond its chunk's size. Expected: the finding is never mapped into a neighbouring chunk's K range. It is handled as a parse failure, reported, and never written. The builder words the handling at the renumbering's own site. Pinned in Task 2, trace T2.5.

---

### Task 1: The analytic model and its baseline (no commit)

**Files:**
- Create: `.superpowers/sdd/2026-12-08-lb10/model.py` (git-ignored; Python standard library; run as `python3 -I`)

**Interfaces:**
- Produces: `python3 -I model.py --tree <worktree> [--json]`. It prints one row per bounded call: name, bytes at the measured rate, bytes at twice the rate, the bound (64 KiB or 128 KiB), and PASS or FAIL. With `--json` it prints the same as data. Later tasks run it, and Task 9 records its final output. It also prints the hand traces H1 and H2 (Tasks 2 and 4).

- [ ] **Step 1: Write the generator.** Inputs at §2's rates:
  - 294 claims × 7 repositories;
  - a claim 220 B (65 KB ÷ 294);
  - a finding block 1,024 B, two evidence entries a finding (B58's rate);
  - verifier results 5.5 MB in all, about 1.3 KB per finding per return;
  - phase6 entries about 225 B (600 KB over about 2,650 findings).

  State every rate §2 does not give as an assumption in the output: 2 frame sets, one `[DG#n]` per claim per frame set, 549 contradicts (the live count, rationale `#verifier-blind-batched`, LB6). Build each call from the command's own text: read the fixed lines of each `→ Agent` quoted block out of `PG` itself, never a copy.
- [ ] **Step 2: Run it on the current tree** — the failing test. Expected FAIL rows, within ±25% of §2:
  - a `code-grounder` result ≈ 300 KB;
  - a `design-grounder` input ≈ 2 MB;
  - `phase6.json` ≈ 600 KB;
  - `phase8.json` and the Phase 8 writes ≈ 2 MB;
  - a `[DG#n]` compare input ≈ 125 KB;
  - the ledger map after two supersessions ≈ 92 KB.

  A figure outside ±25% is reported to the controller with its inputs, never tuned to match.
- [ ] **Step 3: Report** the table and the rates. Tasks 3, 4, 6 and 7 fix their part counts from it.

### Task 2: D1 — a repository's claims split across `code-grounder` dispatches

**Files:**
- Modify `PG`:
  - Phase 1's cost statement, its code term and time term only (950–954);
  - Phase 4.5's re-dispatch id (1461–1467);
  - *Saved dispatches*' id list (1547–1550);
  - *Stable numbers*' `[CG#n]` bullet and worked example (1633–1646);
  - the `code-grounder` section (1662–1694);
  - the renumbering (1696–1719);
  - Phase 7 *Batches*' "its Phase 5 dispatch's" (2053);
  - Phase 8's known set (2800–2805).
- Re-read, expected unchanged: Phase 0 step 10's counting (813–831); Phase 3 *This run's own pins* and *Each repository's place* (1266–1289).
- Modify: `plugins/product-workflows/agents/code-grounder.md` — its description (line 3, "one instance per repo") and body (line 16).
- Modify: `plugins/product-workflows/docs/commands/prd-ground.md` — *How it runs*' `code-grounder` clause (175–176) and the cost paragraph (634).

**Interfaces:**
- Produces: the chunk ids and `K` (*Global Constraints*), and a **counts table**. For each repository, in place order, its chunks' claim counts, recorded once Phase 5 cuts them: a `fact`, or a `put` file where it passes a command line. Task 6 numbers from it.

- [ ] **Step 1: Write the traces against today's text.**
  - **T2.1** 31 claims, one repository, first run. Today: one dispatch of 31. Expected after: `p5-cg-api-1` holding claims 1–16 and `p5-cg-api-2` holding claims 17–31.
  - **T2.2** 294 claims. Expected: ten chunks, 1–4 of 30 and 5–10 of 29.
  - **T2.3** 30 claims. Expected: `p5-cg-api`, input byte-identical to today's.
  - **T2.4** Review Focus 4.
  - **T2.5** Review Focus 5: a chunk of 30 returns 31 findings.
  - **T2.6** The cost statement. The design term is unchanged in this task, d = 1.
    - N = 294, K = 7, F = 2, M = 0: G = 72, V = 168, T1 = 240, T3 = 720, H = 14.
    - N = 30, K = 2, F = 1: G = 3, V = 8, T1 = 11, T3 = 33, H = 1, as today.
- [ ] **Step 2: Hand trace H1**, in the model. H = 40, N = 31, place i = 1, P = 100.
  - Unsplit: `CG#17` → o = 33 → `CG#174`.
  - Split: chunk 2's `CG#1` → K = 16 + 1 = 17 → `CG#174`.
  - Chunk 1's `CG#16` → `CG#172`, which is unsplit `CG#16`. The baseline stays `CG#141`.
- [ ] **Step 3: Probe P2.1.** With `run-folder.py` in a scratch `XDG_STATE_HOME`, open a folder, then `dispatch` and `done` the ids `p5-cg-api`, `p5-cg-api-2`, `p45-cg-api-cg_17` and `p5-cg-api_v2-1`. Run `results <folder> --match 'cg-api'` and apply Phase 0 step 10's begin/end rule (`PG`:819–821). Expected: the first three counted, `p5-cg-api_v2-1` not.
- [ ] **Step 4: Edit `PG`.**
  - The threshold, sizes, ids, order, K, references, known set and concurrency are copied from *Global Constraints*.
  - **The cost statement:**
    - "K, one per repository" becomes `K×⌈N/30⌉` code dispatches, K where N ≤ 30;
    - "a grounding dispatch, which carries all N claims" becomes "carries at most 30 claims";
    - "grows with the claim count only through V" becomes "through V and, above 30 claims, through G";
    - the builder derives the time term from the same model (30 s a claim, 4 at a time). It must reduce to today's `⌈K/4⌉×⌈N/2⌉` where N ≤ 30. One derivation that does: `⌈C/4⌉×⌈s/2⌉`, with C = K×⌈N/30⌉ and s = ⌈N/⌈N/30⌉⌉. At N = 294, K = 7 it gives 18 × 15 = 270 minutes, so H = ⌈(270 + 546)/60⌉ = 14.
- [ ] **Step 5: Agent and docs.** Change `code-grounder`'s two sentences ("one instance per repo", "dispatches one instance per repository") to say one instance per chunk of at most 30 of a repository's claims. Update the page's two sentences to match.
- [ ] **Step 6: Re-run the traces and H1.** Each shows its expected outcome. Re-run the model: the `code-grounder` result row is ≈ 30 KB, PASS.
- [ ] **Step 7: The sweep.** Before and after counts, each hit's paragraph re-read:

  | Literal | Before |
  |---|---|
  | `one instance per repo` | 5 (`code-grounder.md`:2 → 0; the other three name `code-scanner` or `diff-summarizer` and stay) |
  | `carries all N claims` | 1 → 0 |
  | `only through V` | 2 (`CHANGELOG.md` is history and stays; `PG` → 0) |
  | `K, one per repository` | 1 → 0 |
  | `one per repository, ≤4` | 2 → 0 |
  | `one grounding dispatch per repository` | 1 → 0 |
  | `numbered \`CG#k\`` | 1 → 0 |
  | `the finding that repository's dispatch numbered` | 1 → 0 |
  | `\`cg_3\`` | 1 (re-read: the example becomes a K) |
  | `its Phase 5 dispatch's` | 1 |
  | `that dispatch's claims carried` | 1 |
  | `the claims each dispatch carries` | 1 |
  | `Each dispatch gets its own pinned commit` | 1 |

  Also re-read `brd-interview.md`'s "grounds every claim once per repository and once per frame set" (1) and `brd-route.md`'s map line `code-grounder@Opus ×N`. Edit either only if false; the map line keeps the size budget.
- [ ] **Step 8: Gates, then commit:** `feat(product-workflows): /prd-ground splits a repository's claims across code-grounder dispatches above 30`.

### Task 3: The bounded-parts rule, the claim list as files, and the verifier's attachment (D2's claim list, D4)

**Files:**
- Modify `PG`:
  - a new paragraph, **Bounded parts.**, after *Saved dispatches*' last paragraph (after 1624);
  - the input rule (1581–1599), including "a derive dispatch reads nothing in the run folder but its own result" (1597–1598);
  - the `design-grounder` input's `inventory:` lines (1863–1867);
  - Phase 7's derive and compare `inventory` lines (2064, 2077);
  - *Always pass `inventory`* (2128–2136);
  - the batch `INPUT_MISSING` wording (2183);
  - Phase 0 step 10's list of folder writes (939–944).
- Modify:
  - `plugins/product-workflows/agents/design-grounder.md` — Inputs (32–44); *Nor read anything else* (53); the refusal (55–57);
  - `plugins/product-workflows/agents/grounding-verifier.md` — Inputs (27–30); the table and *`inventory` is required* (73–81); the derive read rule (91); the hard rule (261);
  - `.claude/rules/prd-ground-verification.md` — invariants 1 and 3;
  - `docs/maintainers/rationale.md` — `## verifier-blind-batched`, one new paragraph;
  - `plugins/workflows-core/references/run-folder.md` — §4 `run-dispatch`, *its area* (116);
  - `plugins/product-workflows/docs/commands/prd-ground.md` — *Blind verification* (733) and the specs-tree reads sentence in *How it runs*.

**Interfaces:**
- Consumes: the model (Task 1).
- Produces:
  - **The claim list in parts** (PD2, PD7), written once with `put` after `open-run` settles and before Phase 5's first dispatch. Default name `scratch/claims/<blob12>-<n>.yaml`, where `<blob12>` is the first 12 hex digits of the source file's blob. The builder may rename it within the run folder's naming, and later tasks use the name this task lands. Each part holds `- id:` / `text:` entries as today's inline block, in claim-list order.
  - **The agent input `inventory_paths:`** — the parts' absolute paths, in order — in both `design-grounder` and `grounding-verifier`, replacing `inventory:`. An absent `inventory_paths`, or a part that cannot be read, is `INPUT_MISSING` naming `inventory_paths`, wherever `inventory` was required.
  - **The *Bounded parts.* paragraph:**
    - the 64 KiB target and the 128 KiB hard limit;
    - written once with `put` and read back;
    - a `mktemp` file where there is no folder;
    - the allowed and forbidden shell work;
    - inputs read from saved results and files, never held from an earlier turn.

    Tasks 4, 6 and 7 add their steps to it.

- [ ] **Step 1: Traces against today's text.**
  - **T3.1** A `[DG#n]` derive dispatch. Expected after: it carries `inventory_paths:` and attaches every part (`--attach`, so the fingerprint covers them). It carries no `verdict`, `evidence`, `control` or `cites`. The agent opens its `result_path` and the named parts, and nothing else.
  - **T3.2** Review Focus 1.
  - **T3.3** Review Focus 3, the claim-list half.
  - **T3.4** A `code-grounder` chunk's inline `claims:` equal the parts' entries for its ids, byte for byte.
- [ ] **Step 2: Edit `PG` and the two agents** to the interfaces above. Phase 7's "exactly as design-grounder was handed it" becomes the same parts, attached the same way.
- [ ] **Step 3: The D4 amendment.**
  - In `.claude/rules/prd-ground-verification.md` invariant 3, after "reads nothing under the run folder but its own `result_path` file", add **"and the claim-list files its dispatch attaches"**.
  - In invariant 1, make clear that the claim list is the premise and carries no answer.
  - In `grounding-verifier.md`, make both the read rule (91) and the hard rule (261) name the attached claim-list files as the one exception, in derive and compare alike.
  - Add the rationale paragraph under `## verifier-blind-batched`, dated 2026-12-08, LB10 D4: the problem (§5.4: about 125 KB a compare input), why blindness holds (ids and text only), and the two alternatives refused (batches shrinking below 25 with the BRD's size; an inline list cut by finding class).
- [ ] **Step 4: The shared reference.** `run-folder.md` §4's *its area* says the command hands a `blind` agent "its own result path and nothing else of the folder". Add the exception: a file under `scratch/` its command names that holds no dispatch's return, such as `/prd-ground`'s claim list. This makes Task 8 release `workflows-core`.
- [ ] **Step 5: Re-run T3.1–T3.4 and the model.** Expected: the `[DG#n]` compare input row is ≈ 60 KB, PASS against 128 KiB; each claim-list part is PASS against 64 KiB.
- [ ] **Step 6: The sweep.** Subject: what a derive dispatch reads in the run folder. Before → after:

  | Literal | Before → after |
  |---|---|
  | `nothing in the run folder but its own result` | 1 → 0 |
  | `reads nothing else in the folder` | 1 → 0 |
  | `its own result path and nothing else of the folder` | 1 → 0 |
  | `reads nothing under the run folder but its own` | 2 (rules → amended; `CHANGELOG.md` stays) |
  | `except the file at \`result_path\`` | 2 → each amended |
  | `exactly as design-grounder was handed it` | 1 → 0 |
  | `every claim from Phase 0 step 8` | 1 → 0 |

  Also count `inventory:` in `PG` (3), `design-grounder.md` (2) and `grounding-verifier.md` (1). Each → 0, or re-read where it names something else. The exclusivity probe (refinement 3) runs over "nothing else", "only", "never reads" in the two agents.
- [ ] **Step 7: Gates, then commit:** `feat(product-workflows): /prd-ground hands the claim list to design-grounder and the design verifier as files`.

### Task 4: D2 — `cg_findings` from parts, and the split design pass

**Precondition:** the open decision (a) or (b) is recorded in the controller's ledger.

**Files:**
- Modify `PG`:
  - *Saved dispatches*' design ids (1550);
  - the input rule (1581–1599), for attaching parts;
  - *Stable numbers*' `[DG#n]` bullet (1639–1642);
  - the `design-grounder` section (1847–1906);
  - Phase 4.5's "merged before the `design-grounder` dispatch builds `cg_findings`" (1466–1467);
  - Phase 3 *This run's own pins*' "every design pass, whose input carries every repository's findings" (1273–1275);
  - Phase 1's cost statement, its F term;
  - Phase 7 *Always pass `frame_set_dir`*' "once per frame set" (2121–2123);
  - Phase 8's census and frame-set rule where a set's dispatch status counts (2754–2760, 2789–2800), and its `--no-code` `cg_findings` line (2815);
  - *Bounded parts.*
- Modify:
  - `design-grounder.md`: its description, the body line "once per frame set" (18), Inputs, Process step 4 and step 7, and the read rule (53);
  - the docs page: *How it runs*' `design-grounder` clause (176–177); *Moved repositories*; the cost paragraph's design term;
  - `plugins/product-workflows/docs/reference/agents.md`'s `design-grounder` row, if it becomes false.

**Interfaces:**
- Consumes: the counts table (Task 2); `inventory_paths` (Task 3).
- Produces:
  - **`cg_findings_paths:`** — the parts' absolute paths, in stable-number order — replacing inline `cg_findings`.
  - **`classes:`** — `1`, or `2-4`; absent means all four.
  - **`claim_ids:`** — the chunk's requirement ids; absent means every claim.
  - **One `cg_findings` part per `code-grounder` chunk**, put once as Phase 5 reads that chunk back:
    - Phase 4.5's replacement applied;
    - every id and in-text reference in stable numbers;
    - the fields `id`, `claim`, `verdict`, `evidence`, `commit` only;
    - default name `scratch/cg/<id>.<nonce>.yaml` (PD7).
  - **Under `--no-code`**, parts cut from the on-file set, by a rule the builder fixes within 64 KiB, keyed to `code-grounding.md`'s blob (§7).

- [ ] **Step 1: Traces against today's text.**
  - **T4.1** N = 31, one frame set `web`. Expected after:
    - `p5-dg-web-f`: `classes: 1`, every claim-list part, no `cg_findings` (PD3);
    - `p5-dg-web-1`: `classes: 2-4`, `claim_ids` 1–16, every claim-list part and every `cg_findings` part;
    - `p5-dg-web-2`: claims 17–31, the same attachments.
  - **T4.2** N = 30. Expected: `p5-dg-web`, all four classes, every part attached.
  - **T4.3** In a split set, one dispatch returns `NO_INDEX`. Expected: the census records `skipped: no index`, and none of the set's findings are kept (PD6).
  - **T4.4** `--no-code` at 31 claims.
  - **T4.5** Review Focus 3, the parts half.
  - **T4.6** A moved repository on resume. Expected: the chunk passes are redone, the class-1 pass is reused, and Phase 0 step 10's "up to <d>" stays an upper bound.
- [ ] **Step 2: Hand trace H2**, in the model, under the recorded decision. N = 31, so B = 100, S = 3, H′ = 0. The class-1 pass returns 3 findings, chunk 1 returns 2, chunk 2 returns 1. Then the adversarial case: the class-1 pass returns 101.
  - **(a):** `DG#1, #3, #5 | #201, #203 | #401`; the adversarial case collides (`DG#201` twice), recorded as the known limit.
  - **(b):** `DG#1, #7, #13 | #3, #9 | #5`; the adversarial case puts class-1's 101st finding at `DG#601`, with no collision.
- [ ] **Step 3: Edit `PG` and `design-grounder.md`** to the interfaces. `design-grounder` searches the parts by a claim's requirement id or a term, and never reads them whole. A chunk pass emits classes 2–4 for its `claim_ids` alone, and the class-1 pass class 1 alone. The cost statement's F term takes PD1's d: re-run T2.6 at N = 294, K = 7, F = 2, expecting G = 92, T1 = 260, T3 = 780. Re-word 1273–1275 to "every design pass that carries this run's `[CG#n]`", as Phase 0 step 10 already says.
- [ ] **Step 4: Re-run T4.1–T4.6, H2 and the model.** Expected: the `design-grounder` input row is ≤ 64 KiB, against ≈ 2 MB before; a `cg_findings` part ≈ 30 KB; a chunk's result PASS.
- [ ] **Step 5: The sweep.** Subjects: what `design-grounder` is handed, and how many design dispatches a frame set takes.

  | Literal | Before → after |
  |---|---|
  | `\`cg_findings\`` | 19 (`CHANGELOG.md`:4 stays) |
  | `cg_findings:` | 2 → 0 |
  | `builds \`cg_findings\`` | 2 → 0 |
  | `once per frame set` | 4; `frame-describer.md` stays |
  | `dispatched \`design-grounder\` once per frame set` | 1 → 0 |
  | `F design, one per frame set` | 2 → 0 |
  | `one design dispatch per frame set` | 1 → 0 |
  | `one per exported frame set` | 1 → 0 |
  | `whose input carries every repository's findings` | 3; `CHANGELOG.md`:2 stays |
  | `every repository's code findings` | 1 → 0 |
- [ ] **Step 6: Gates, then commit:** `feat(product-workflows): design-grounder reads the code findings from parts and is split above 30 claims`.

### Task 5: `ledger-evidence.py` takes its map in parts (PD5)

**Files:**
- Modify: `plugins/product-workflows/scripts/ledger-evidence.py` — its docstring, `main`'s `write` parser (around 572–590), the map reader, and three new cases.

**Interfaces:**
- Produces: `ledger-evidence.py write --ledger <path> [--map <file>]...`.
  - With one or more `--map`, standard input is not read. Each file is one JSON object, and the map is their union.
  - A key in two files, or a file missing or unreadable, refuses the map with exit 3, writing nothing.
  - Without `--map`, behaviour is byte-identical to today.

- [ ] **Step 1: Write the failing cases** in the file's `case_*` style:
  - `case_map_parts_are_read_as_one_map` — two parts write the same ledger bytes as their union sent on stdin.
  - `case_a_key_in_two_map_parts_exits_3` — exit 3; the ledger is unchanged.
  - `case_an_unreadable_map_part_exits_3` — exit 3; the ledger is unchanged.
- [ ] **Step 2: Run** `python3 plugins/product-workflows/scripts/ledger-evidence.py --selftest`. Expected: the three new cases FAIL, and 20 pass.
- [ ] **Step 3: Implement** `--map`, `action="append"`, read with the existing map validation applied to the union.
- [ ] **Step 4: Run the self-test.** Expected: `selftest: 23/23 passed`.
- [ ] **Step 5: Gates, then commit:** `feat(product-workflows): ledger-evidence.py reads its map in parts`.

### Task 6: D3 — Phases 5 to 7 in bounded parts, and Phase 6's record in parts

**Files:**
- Modify `PG`:
  - *Bounded parts.*: the audit's Phase 5–7 steps;
  - the renumbering (1696–1719), the `[DG#n]` renumbering and the frame-set record (1888–1903);
  - *Every reference resolves* (1908–1922);
  - Phase 6's record (1951–1981);
  - Phase 7's set and batches (2049–2056);
  - the outcome state Phase 7 holds: settlements, flagged entries, retries, disputes, sweep rewrites (2192–2433);
  - *Record every route* (2285–2294);
  - Phase 0 step 10's list of folder writes (939–944).
- Modify, only if its prd-ground example becomes false: `run-folder.md` §5's "(`/prd-ground` sets fact `phase6` after writing `phase6.json` …)" (260). The docs page *What the run settled*, if it becomes false.

**Interfaces:**
- Consumes: the counts table (Task 2); every design dispatch's receipt `findings:` count; the parts (Tasks 3 and 4).
- Produces:
  - **The renumbering, from counts.** Repository r's chunk c's `CG#k` takes the BRD-wide `CG#<H + R + Σ_{earlier repositories} n + K>`. `[DG#n]` ids take each design dispatch's receipt count. So no step holds every finding to number one. T2.5's guard is what makes this sound.
  - **Phase 7 state files**, one per batch and unit, put once after acting on the batch and keyed to its result names (PD7), read back on resume. **Tallies** are summed from them in bounded reads.
  - **Phase 6's record as parts.** `phase6.json` keeps `decisions` and names its `findings` parts. Each part ≤ 64 KiB; the builder fixes the entry count from the model. Read-back is the builder's (§7), and the holds test still compares `decisions` first.

- [ ] **Step 1: Traces against today's text.**
  - **T6.1** H = 0, R = 7, seven repositories of 294 claims, place order = resolution order. Repository 3, chunk 5, `CG#2`, so K = 122. Expected:
    - BRD-wide `CG#717` (7 + 2 × 294 + 122);
    - stable `CG#2244` (P = 1000; 0 + 1 + 2 × 1000 + 243).
  - **T6.2** A Phase 6 resume finds one `findings` part missing. Expected per the builder's read-back rule, written down; never a crash, and never a judgement reused against other decisions.
  - **T6.3** A run stopped mid-Phase 7 and resumed. Expected: each batch's state is read back and not decided again, and the tally sums match a run that never stopped.
  - **T6.4** A static check over the lines this branch adds to `PG`: `git diff -U0 origin/main -- plugins/product-workflows/commands/prd-ground.md | command grep -nE '^\+.*(jq |python3 -c|awk )'`. Expected: no line that tests a field's value.
- [ ] **Step 2: Write the audit into *Bounded parts.*** For each step, say how it runs in bounded parts and from which files:
  - the renumbering;
  - the three reference checks;
  - the `cg_findings` parts;
  - Phase 6's judgement;
  - Phase 7's set, batches, outcome state and tallies.

  Each step's own site gains one clause citing the paragraph. Run the reference checks part by part, resolving each reference against the counts and the on-file blocks (located with `grep -n`, read by the orchestrator).
- [ ] **Step 3: Phase 6's record in parts**, as the interface says. If `run-folder.md` §5's example is now false, re-word it, and Task 8 releases `workflows-core`.
- [ ] **Step 4: Re-run T6.1–T6.4 and the model.** Expected: each phase6 part PASS ≤ 64 KiB, and ≤ 128 KiB at twice the rate.
- [ ] **Step 5: The sweep.** Subject: where Phase 6's record lives and how it is written.

  | Literal | Before |
  |---|---|
  | `phase6.json` | 5 |
  | `through a quoted here-document` | 8 (each hit's paragraph re-read) |
  | `RUN_FOLDER_EOF` | 4 |

  Each count after is the builder's, from the read-back form chosen.
- [ ] **Step 6: Gates, then commit:** `feat(product-workflows): /prd-ground numbers, checks and verifies in bounded parts, and writes Phase 6's record in parts`.

### Task 7: D3 — Phase 8's writes, its record in parts, and the Final report's counts

**Precondition:** none beyond Task 6 (PD8 is settled by §5.3 as corrected).

**Files:**
- Modify `PG`:
  - Phase 8's writes (2601–2615);
  - the in-place edits (2614–2729);
  - the census (2740–2840);
  - the divergences (2842–2862);
  - the derivation matrix (2864–2883);
  - the ledger column (2885–2945);
  - *The record* (2954–2987);
  - its readers: Phase 0 step 10's *A run Phase 8 began* (909–919), Phase 11's close step (3334–3344) and the Final report's resumed-run rule (3361);
  - the Final report (3363–3434);
  - *Bounded parts.*: Phase 8's steps.
- Modify: `run-folder.md` §5's `phase8.json` clause, if it becomes false. The docs page's Phase 7 gate wording that "the final report … name[s] both verdicts", and *Stopping and resuming*' Phase 8 record.

**Interfaces:**
- Consumes: the Phase 7 state files and the counts table (Task 6); `ledger-evidence.py --map` (Task 5).
- Produces:
  - **Staged blocks.** Phase 8 composes its appended blocks into bounded part files with `put` before its first write. Points 1–5 read them from there: the scan, the rewrite, the reference check and the evidence manifest, its parts unchanged.
  - **Appends.** Each grounding file is appended from the staged parts, one call per part, ≤ 64 KiB (PD4). Copying a staged part's bytes is not retyping it.
  - **In-place edits.** An edit to an on-file block is located with `grep -n`, read as a slice, and made with Edit.
  - **The ledger map** goes as `put` parts, then `ledger-evidence.py write --ledger … --map <part>…`.
  - **`phase8.json`** becomes an object of its small fields naming its `report` and other list parts, each ≤ 64 KiB. Fact `phase8` is set once every part and the index are written. Any part missing, or not one JSON object, is `PRD_GROUND_WRITE_RECORD_LOST`, with that part named as `<path>`.

- [ ] **Step 1: Traces against today's text.**
  - **T7.1** Phase 8 at 294 × 7. Expected: every staged part and every append PASS; the manifest parts as today.
  - **T7.2** Resumed at Phase 9 with one record part removed. Expected: `PRD_GROUND_WRITE_RECORD_LOST` naming it, and `run-stop-line`'s start-over line.
  - **T7.3** The Final report with 549 contradicts and 40 retries. Expected:
    - every list in groups `<cause>: <count> — <ids>`;
    - each group whose detail a block carries names the file and the search value, for example `outcome: contradict`, or the note phrase `was made again because`;
    - PD8's lists, printed in full;
    - the verification block unchanged;
    - the printed report ≤ 64 KiB.
  - **T7.4** The ledger map after two supersessions. Expected: two or more parts; exit 0. An exit 3 is rebuilt from the parts once, as `PG`:2924–2928 says.
- [ ] **Step 2: Edit `PG`** to the interfaces. The Final report writes no overflow file (§5.3).
- [ ] **Step 3: Re-run T7.1–T7.4 and the model.** Expected: every Phase 8, record, ledger and Final-report row PASS.
- [ ] **Step 4: The sweep.** Subjects: how Phase 8 writes, where its record lives, and what the Final report lists per finding.

  | Literal | Before |
  |---|---|
  | `phase8.json` | 6 |
  | `RUN_FOLDER_EOF` | as Task 6 left it |
  | `by finding id` in `PG` and the docs page | each hit read |

  Also re-read every Final-report mention in the docs page, and in `docs/maintainers/rationale.md`'s *verifier-blind-batched* (the LB6 paragraph).
- [ ] **Step 5: Gates, then commit:** `feat(product-workflows): /prd-ground writes Phase 8 and its record in parts, and its Final report counts`.

### Task 8: Release

**Files:**
- `plugins/product-workflows/.claude-plugin/plugin.json` and `CHANGELOG.md`;
- `plugins/workflows-core/.claude-plugin/plugin.json` and `CHANGELOG.md`;
- `.claude-plugin/marketplace.json`;
- `.claude/rules/plugin-updates-coupling.md`, rotating if it passes 20,000 characters;
- `docs/superpowers/to-fix.md`.

- [ ] **Step 1: Merge `origin/main`, never rebase.** Take the next free versions above `main`: the next minor of `product-workflows` and the next patch of `workflows-core` above what `main` then holds (B73 takes `product-workflows` 3.98.10 and `workflows-core` 1.109.15 first, so these are 3.99.0 and 1.109.16 or later), a patch, since Task 3 changed `run-folder.md`.
- [ ] **Step 2: CHANGELOGs**, dated `2026-12-08`, each opening **What changes for you**:
  - `product-workflows`: the split, the files, the verifier's attachment, the counts in the Final report, `ledger-evidence.py --map`;
  - `workflows-core`: the `blind` area's one exception, and §5's example if changed.

  Re-read the `product-workflows` description (899 characters) against the release: no change expected.
- [ ] **Step 3: The coupling bullet**, by `plugin-updates-coupling.md`'s own test. The pair is this release's `workflows-core` with its `product-workflows`: no run breaks in either direction. Beside 1.109.14, the reference's `blind` area says "nothing else of the folder" while 3.99.0's derive dispatch attaches the claim list, the command's own text deciding: wording. Beside 3.98.9, 1.109.15 names an exception no dispatch makes. Word it in the file's form.
- [ ] **Step 4: LB10 out of `to-fix.md`**, in this closing commit:
  - delete its entry (280–282);
  - re-word the section intro's "LB12 reads as fixed there, and LB10 in part" (278) so it names no deleted item;
  - count `LB10` in the file: 2 → 0.
- [ ] **Step 5: The full CI list.** Every `run:` step of `validate-catalog.yml`, in order, as one `&&` chain, with the copied-scripts loop and the session-cost block copied as they stand. Then the mermaid gate on a `git archive HEAD` copy. Then `claude plugin validate .`. Expected: `EXIT=0` for each.
- [ ] **Step 6: Commit:** `release: product-workflows <version>, workflows-core <version> — a large /prd-ground run fits (LB10)`.

### Task 9: The verification record (written last, after the final review's fix wave)

**Files:**
- Create: `docs/superpowers/verification/2026-12-08-lb10-large-prd-ground-runs.md`, in the form of `2026-12-08-doc-d-g1-to-fix-batch1.md`.

- [ ] **Step 1: Re-run the model on the final tree** (§8). Record its table: every call's bytes at the measured rate and at twice the rate against its bound, the rates and assumptions, and H1 and H2. Every expected value is re-derived against this tree, never copied from this plan.
- [ ] **Step 2: Record each trace's final outcome**, T2.1–T7.4 and P2.1, mapping each Review Focus line to its trace.
- [ ] **Step 3: Record the sweep counts**, before and after, per task.
- [ ] **Step 4: Record the gates** with their commands and outputs.
- [ ] **Step 5: Name the live run owed:** a slice of about 300 claims against several repositories, run as written.
- [ ] **Step 6: Commit:** `docs: LB10 verification record`.
