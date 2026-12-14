# DOC-D-G1 to-fix batch — eight entries in four releases — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Revision 3 (2026-12-06)**, the final revision, answers the Opus re-review of revision 2 (`cd9a447ce`; the same file, *Plan re-review (Opus)*: *Ready with changes*, I1–I17 and I19 resolved, I18 in part, five new Important and ten Minor), under the controller's rulings on it. **Self-test counts from batch 2 on move by one**, for N4's new case: 254, 268, 275, 286 and 297, or 286 on F8-D3's stop.

*Batch 3's figures in the revision tables below — the counts 268 and 275, DW:3's 590, RAT:759 and the rotation into `-history-9.md` — are revision 3's, kept as history; batch 3's head note (2026-12-10) holds the current ones, where 275 is Task 3.1's count, not Task 3.2's.*

*Batch 4 gains Task 4.7b (F9, OUTLINE-CONTAINERS), added 2026-12-12 by the maintainer's decision MD10 with the controller's rulings on its draft's review and re-review; batch 4's head note says what changed.*

| Finding | Where it is settled |
|---|---|
| **N1** DW:3's description past 600 | *Exact copy*, F6: `(none for a release page)`, 564 → 590 by `validate-catalog.py`'s own `frontmatter_description` |
| **N2** the D17 and D20 extension on the pages | *Exact copy*, F6: the three command sites alone (AUD:97, `docs-init.md`:57, `docs-brand.md`:55); the pages left; *The sweep*'s row, 0 → 3; Task 3.7 |
| **N3** R20's page rule | R20 and Task 4.1 Step 1: `_index.md` and `README.md` alone dropped, a bundle's `index.md` or `index.mdx` its page, `.mdx` taken, each type directory read by its own tree sha, the round robin skipping a product with none left. Verified through `gh api` (R20's last paragraph): the 40 pages and the 4/3/3 split form |
| **N4** the allowlist against `jekyll-data` | R8: continuation lines; Task 2.2's new case `nav_added_continuation_lines`; Task 2.1's fourth condition takes `nav-added`'s rules |
| **N5** the dropped row's forms | R8, R9, Task 2.1 Step 4, Task 2.7 Steps 1 and 6 |
| **M1** the existing cases batch 1 rewrites | Tasks 1.3 and 1.4, Step 1 |
| **M2** `--root` | R8 |
| **M3** the safe parsers | R10: `json`, `tomllib`, and PyYAML's `yaml.safe_load` in a scratch venv |
| **M4** prefix matches, `.vitepress/`, fewer than three | Task 2.1 Steps 1 and 3 |
| **M5** FH:80's citation | Task 1.5 Step 2 |
| **M6** `gone` and `renamed` on a step not retargetable | Task 4.2's interfaces and cases |
| **M7** `--was` | Task 4.10's PR text |
| **M8** `--title`'s `null` print; Task 3.4's order | R11; Task 3.4 |
| **M9** RAT:759 | *Exact copy*, F6; Task 3.3 |
| **M10** the base's records under the budgets; denylist before allowlist | R5; Task 1.4's case; R8 |

**Revision 2 (2026-12-06)** answers Fable's plan review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/plan-review.md`: *Ready with changes*, 0 Critical, 19 Important, and Minors), under the controller's ten rulings on it. Revision 1 (`7f480a286`) was written from the design's approved revision 4.

| Finding or ruling | Where it is settled |
|---|---|
| **I1** the `undo failed` count | *The sweep*, batch 1's first row; Task 1.2 Step 6: the needle `so the backlog still holds the edit, unchecked` |
| **I2** no pin of the lifecycle order | Task 1.3's tenth case, `moved_lifecycle_order_pinned`; counts 236, 253, 274, 296 (285 on the stop) — ruling 6; revision 3 moves each after batch 1 by one |
| **I3** the budget's start; the worktree order | R5; Task 1.3 Step 2; Task 1.4 Step 2; `worktrees_unknown` (R6); *Exact copy*, F3's budget line — ruling 6 |
| **I4** the decline line on `/docs-verify` | *Exact copy*, F3; Task 1.5 |
| **I5** the mermaid gate before the commit | *Gates*; every pages task and Task 3.6 |
| **I6** `key-discovery.py` | Task 2.3's files; the per-task chain |
| **I7** the YAML allowlist | R8; Task 2.2's interfaces and cases; Task 2.7's PR text — ruling 3 |
| **I8** who reads `docs_dir` | R8: `--root` is the profile's content root; nothing parses `docs_dir` |
| **I9** Task 2.1's builds, its sample, a zero-row outcome | Task 2.1 rewritten: no build, a safe parse; the fixed candidate set; R10; Tasks 2.6 and 2.7's no-row and `SUMMARY.md`-only forms — ruling 4 |
| **I10** the superseded span | Task 3.1's `release_drafts_scope_and_superseded`, in F6-D3's words |
| **I11** the consent's counts before Phase 5 | `release-drafts --title` (R11); Task 3.5's comparison — ruling 7 |
| **I12** `release-page`'s root, containment, caps, version | R12; *Shared names*; Task 3.2 |
| **I13** `<MAJOR>` | R11's `major`; R12's `--order`; Task 3.5 — ruling 7 |
| **I14** who writes and reviews a drafted page | *The sweep*, batch 3's new row; *Exact copy*, F6; BKR:19 and RAT:759 in Task 3.3; BR §8 |
| **I15** F7-D3's move test with no program | R27; `walk-check`'s `retargetable` and `gone_kept`; Tasks 4.2 and 4.3 — ruling 8 |
| **I16** the rotation's missed pointer; R22 | R22 rewritten: into `-history-9.md`; *Exact copy*, the rotation; the budget table — ruling 2 |
| **I17** line 28 | *Execution* — ruling 10 |
| **I18** the proxy, the held-out half, the unreleased composer | R18 to R20; Task 4.1 rewritten; Task 4.5 Step 2 — ruling 9 |
| **I19** two counts wrong at base | *The sweep*, batch 3's readers row; Task 3.6 Step 3 |
| **Ruling 1** F8-D3's second reader is Opus | R24; Task 4.1 Step 4; Task 4.10's PR text names R15, R18 to R20 and the reader |
| **Ruling 5** the fetch's two `-c` settings | *Exact copy*, F2; Task 1.10's PR text |
| **The Minors** | each in its owning place, as the review words it |

**Goal:** Fix eight of DOC-D-G1's ten to-fix entries in four `docs-workflows` releases: `edit` signals its one restore case by an exit code; the backlog runs fetch `origin` once and read every ref, worktree and unreadable base they can; a drafted page reaches a repository's navigation file; `/docs-write` drafts a release version's *What's new* page from its drafts; and `/docs-verify` retargets a renamed step, removes a gone one, and takes an attested answer for a claim no walk can observe.

**Architecture:**
- `plugins/docs-workflows/scripts/backlog-lines.py` (BL) stays the one tested reader and writer of the backlog, a walkthrough and a record. It also becomes the one reader of a navigation file's entries and of a release's drafts, and the writer of a release page:
  - `moved` gains `base.presumed`, `base.why` and `base.dropped`, a whole-call budget, and a records read over every ref and worktree;
  - `edit` exits 5;
  - new verbs: `nav-test`, `nav-added`, `release-drafts`, `release-page`, `walk-retarget`, `walk-remove`, `walk-restore` and `walk-attest`.
- The three commands (`/docs-write`, `/docs-verify`, `/docs-capture`) and their shared references (BR, FH, UB, EC, BF) cite those verbs by their exits and JSON, never by their prose.
- `workflows-core` takes two prose patches: BRUN's consumer list in batch 1, and the GIT-G1 edits and the family map in batch 3.

**Tech Stack:** markdown prose that agents execute; one Python 3 stdlib script with `--selftest`; generated reference parts (`python3 scripts/reference-parts.py generate`); the repository's gates.

**Spec:** `docs/superpowers/specs/2026-12-06-doc-d-g1-to-fix-design.md`, revision 4 (`c91806d80`), approved by the maintainer on 2026-12-06 (`30ab75b93`). It is cited as *F1*…*F8* and *F<n>-D<m>*, *MD1*…*MD9*, *the N6 ruling*, and by its abbreviations unchanged: TF, P, S2, S3, DW, DV, DC, RN, AUD, BL, BR, UB, EC, BF, CM, FH, GL, KD, RNT, ST, PS, FG, WC, PH, BRUN, BKR, BKM, BKM-2 (`.claude/rules/docs-workflows-backlog-map-2.md`, made by batch 1's BKM split), RAT. Its *Departures*, *Residuals*, *The GIT-G1 edits*, *Sweeps and budgets* and *Release shape* bind every task.
- **Model of shape:** `docs/superpowers/plans/2026-11-28-doc-d-g1-docs-capture.md` (sp3's plan).
- **The design is the authority.** A decision it states is not repeated here, only cited. This plan adds what a builder cannot decide alone; *Rulings* lists each choice the design left open.

**Execution:** subagent-driven, batch by batch.
- Opus implements every task but the three measurements (Tasks 1.1, 2.1, 4.1), which the controller runs itself.
- **[security-sensitive]** tasks get their first review from Fable, and any re-review of a fix round from Opus.
- **[mechanical]** tasks are reviewed by Opus.
- Each batch ends with a whole-branch review by Fable against the design and this plan, then an independent Opus review of the whole diff before its pull request (the family's review routine).
- **Each task's dispatch carries the task, *Global Constraints*, and the design sections the task cites, each named by its section** (F6-D5, *The GIT-G1 edits*, …): the spec travels with the plan. A value the plan fixes is in the task, *Shared names* or *Exact copy*; a rule the design states is read there.
- The progress file is `.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/progress.md` (git-ignored). The measurements record there, and in their batch's commit message.

**Batches** (the design's *Release shape*). Each batch is its own branch, pull request and release, in its own worktree. Versions are plan-time expectations, re-derived at landing (*Release*).

| Batch | Entries | Branch | Worktree | Release (plan time: `main` at `972a09075` holds `docs-workflows` 1.50.1, `workflows-core` 1.109.5, `dev-workflows` 4.72.9) |
|---|---|---|---|---|
| 1 | F1, F2, F3 | `feat/doc-d-g1-to-fix-b1`, cut in this worktree from `feat/doc-d-g1-to-fix`, so the design and this plan land with it; `origin/main` merged in first | `/home/ihudak/dev/ai-tools/ai-workflows-wt/doc-d-g1-to-fix` | `docs-workflows` 1.51.0; `workflows-core` 1.109.6 |
| 2 | F4, F5 | `feat/doc-d-g1-to-fix-b2`, from `origin/main` after batch 1 merges | `/home/ihudak/dev/ai-tools/ai-workflows-wt/doc-d-g1-to-fix-b2` | `docs-workflows` 1.52.0 |
| 3 | F6 | `feat/doc-d-g1-to-fix-b3`, from `origin/main` after batch 2 merges | `/home/ihudak/dev/ai-tools/ai-workflows-wt/doc-d-g1-to-fix`, where the branch was cut (the planned `…-b3` worktree was not made) | `docs-workflows` 1.53.0; `workflows-core` 1.109.20 (re-derived 2026-12-10 at `9170806c1`, batch 3's head note) |
| 4 | F7, F8, F9 | `feat/doc-d-g1-to-fix-b4`, from `origin/main` after batch 3 merges | `/home/ihudak/dev/ai-tools/ai-workflows-wt/doc-d-g1-to-fix`, where the branch was cut (the planned `…-b4` worktree was not made) | `docs-workflows` `<X4>`, the next free minor at batch 4's last merge of `main` (1.54.0 today, at `852455a2e`); on the F8 form also `workflows-core` `<W4>`, the next free patch then (1.110.4 today, B79 having taken 1.110.3) — batch 4's head note |

`dev-workflows` 4.72.9 is unchanged: no batch edits a file under `plugins/dev-workflows/`. A sweep that finds a false sentence there releases a patch of it (*Release*).

**Base:** `30ab75b93`, this branch: the design's commits on `main` at `745c8d5c3`. Every `file:line` the design and this plan cite is at `745c8d5c3`. Between `745c8d5c3` and `972a09075` (`origin/main` at plan time, #249, the repository's rename), only these changed: `CLAUDE.md` (35,845 → 35,839), each plugin's `plugin.json`, `CHANGELOG.md` and `docs/getting-started.md`, `plugins/acli/README.md`, the root `README.md` and `marketplace.json`. No other cited line moved. **Batch 3's citations are re-anchored at `9170806c1`**, `main` after batches 1 and 2 (its head note). **Batch 4's are re-anchored at `b84085578`**, `main` after batches 1 to 3, and again at `ef66d5310`, this branch after it merged `main`'s `852455a2e` (B79), where no line batch 4 cites moved (its head note). **Locate every site by its quoted phrase**; a line number is a finding aid.

**The GIT-G1 edits**, all in batch 3, each re-derived at batch 3's landing (*Exact copy*, *The GIT-G1 edits*):

| # | Site | Kind | Task |
|---|---|---|---|
| 1 | PH:478, §4.0's register row for `release-notes.md` | approved by name | 3.6 |
| 2 | RN:791, `/release-notes`' decline line | approved by name | 3.6 |
| 3 | RN:786, the sentence introducing the decline line | truth edit, standing approval | 3.6 |
| 4 | PH:441, §4.0's class table, its *advisory* row (`handoff-to-main.md`:233) | truth edit, standing approval; regenerates `reference-parts/phase-handoff/handoff-to-main.md` | 3.6 |

---

## Global Constraints

### What is not ours

- **Never edited:**
  - `workflows-core:specs-repo-git` and `.claude/rules/workflows-core-git.md`;
  - `.claude/rules/workflows-core-handoff.md`, `phase-handoff`'s authority rules file (the controller's ruling R-A3);
  - every agent of `workflows-core`, `code-scanner` and `doc-location-finder` included (the design's non-goals);
  - `phase-handoff.md` save edits 1 and 4, and its generated parts save the regeneration edit 4 needs;
  - `commands/release-notes.md` save edits 2 and 3;
  - `.github/`;
  - the backlog's `schema_version`.
- **Left as they stand** (the design's *Left as they stand*): PH §5 rule 2's named readers (PH:708); SRG; the register's other rows. Batch 3's pull request names them.
- **Any other GIT-G1 sentence a step finds false** gets a truth-only edit under the standing approval, named in the pull request with its before and after. Anything that adds a rule or changes a class goes to the controller as a question and is not edited.
- **No new command, agent, reference file, hook, skill or environment variable.** So `CLAUDE.md`'s counts do not move, and `check-questions` stays at 40.

### Repository rules

- **Prose is executed.** Every sentence an agent reads is true in the release that ships it, so a batch never names a later batch's behaviour. Batch 4's F7 sentences never name an attestation until F8 ships.
- **Shell commands in prose:**
  - every git call takes `-C '<top>'`, or `git -C "$SPECS_PATH"`;
  - each value is single-quoted, with `'` written `'\''`, and options end with `--`;
  - a pathspec built from data takes `':(literal)<path>'`.
- **Data reaches an inline `python3 -I -c` program only as a single-quoted argument**, and a program in a list item sits in a fenced block.
- **No agent-returned or walker-typed text is retyped by the orchestrator into a file a verb reads**, beyond the answer files the walk already writes with the Write tool and holds by DV's answer test (DV:570-597 at `b84085578`; DV:554-581 at plan time). Every other file a verb reads is written by a program.
- **Resolve identifiers against a known set; never parse one out of free text:**
  - a version, against `release-drafts`' heading list;
  - a step or an attestation entry, against the last `walk-check`'s numbers;
  - a navigation row, against F4-D1's table;
  - a base, against `moved`'s `base` member, never a printed name.
- **P-D4 holds: one prose copy.** The phrases a gate or a recipe reads stay literal in each command body. These are unchanged by this plan: the core-references preamble, the load-by-part paragraph, **Load the question rules.**, `strip-run-flags`, `emit-cost`, the relay sentence.
- **`grep` here is ugrep, so every count uses `command grep`.** A count is taken before and after each edit, wrap-insensitively, over refinement 4's scope (`.claude/rules/claim-sweep.md`).
- **User pages** (`plugins/*/docs/**`, READMEs):
  - no `§`, no `F<n>-D<m>`, `MD<n>` or `<plugin>:<reference>` (check 25);
  - a table cell at most 200 characters (check 6);
  - a page naming a command links its page (check 28).

  Every claim on a page is derived from the command or reference that runs it.
- **Ids.** No dash-form requirement id. Every executed regex uses `[0-9]`, never `\d`.
- **Commits.** Run `git branch --show-current` immediately before each commit, expecting the batch's branch. Never `git checkout`, never a bare `git stash`. Each message ends with the committing session's attribution lines.
- **Lessons carried from sp2 and sp3:**
  - a `choices:` label that asks for text says `(you'll be prompted …)` (check 12); every array in *Exact copy* is already in that form;
  - a held call names its cause by stdout and exit, never stderr;
  - each task that reads a person's file builds one CRLF fixture.

### Gates

**The per-task chain**, from the batch's worktree root: a subset of `.github/workflows/validate-catalog.yml`'s `run:` steps, in CI's order (`CLAUDE.md`, *Running the gates*). Read the printed value:

```bash
set -o pipefail; python3 scripts/validate-catalog.py && ./scripts/check-id-grammar.sh --root . && ./scripts/check-id-grammar.sh --baseline && ./scripts/check-docs.sh --root . && python3 scripts/reference-parts.py check-parts && python3 scripts/reference-parts.py check-citations && python3 scripts/reference-parts.py check-questions && python3 scripts/reference-parts.py check-branch-check && python3 plugins/docs-workflows/scripts/key-discovery.py --selftest && python3 plugins/docs-workflows/scripts/backlog-lines.py --selftest; echo "EXIT=$?"
```

Then `claude plugin validate .`, which is **not a CI step**: a local pre-flight of the manifests (`.claude/rules/plugin-updates.md`), run after the chain and read on its own.

**The mermaid gate, locally**, for every task that edits a mermaid block or a page holding one. It reads `git archive HEAD`, so **it runs after the task's commit**, and a failure is fixed in a further commit of the same task before the task is reported done:

```bash
export NVM_DIR="$HOME/.config/nvm"; . "$NVM_DIR/nvm.sh"
m=$(command mktemp -d -p '<the session scratchpad>') && git -C '<worktree>' archive HEAD | tar -x -C "$m" && cd "$m" && git init -q && git add -A && npm ci --prefix scripts/mermaid --ignore-scripts --no-audit --no-fund && node scripts/mermaid/check-mermaid.mjs --selftest && node scripts/mermaid/check-mermaid.mjs --root .; echo "EXIT=$?"
```

**The full CI list**, in each close task: every `run:` step of `.github/workflows/validate-catalog.yml`, in order, as one `&&` chain. Copy the two multi-line blocks (the session-cost window splitter, and the copied-scripts `cmp` loop) from the file as they stand, and run the mermaid steps as above.

**Expected:**
- `EXIT=0`;
- `validate-catalog` prints `0 error(s), 0 warning(s)`;
- `check-questions` prints 40, in every batch;
- `key-discovery.py --selftest` prints `selftest: 77/77 passed`, in every batch: Task 2.3 changes its list and adds no case;
- `backlog-lines.py --selftest` prints `selftest: <n> passed`:
  - 216 at base;
  - 236 after batch 1 (Task 1.3 adds 10, Task 1.4 adds 10);
  - 254 after batch 2 (Task 2.2 adds 18), as planned; **260 as batch 2 landed**, measured at `9170806c1` (2026-12-10);
  - 283 after batch 3 (Task 3.1 adds 15, to 275; Task 3.2 adds 8, to 283), each task's last case the controller's ruling R-E1's (batch 3's head note);
  - 309 after batch 4 (Task 4.2 adds 11, to 296; Task 4.4 adds 11, to 307; Task 4.4b adds none; Task 4.7b adds 2, to 309); 298 where F8-D3's stop fires (296, and Task 4.7b's 2) — re-derived 2026-12-12 from the 285 the self-test passes at `b84085578` (batch 4's head note; the amendment below).

  (Amended 2026-12-11 and 2026-12-12, batch 3's final fix wave, on its final review's M2 and the controller's ruling on its concern 3: batch 3 lands **285**, not 283, the two fixes adding one case each, `release_drafts_html_comment` and `release_drafts_html_block`, beside `release_drafts_outline_refused`. Every later expected count moves with it: batch 4 to 307 (Task 4.2 to 296, Task 4.4 to 307), or 296 where F8-D3's stop fires — the two tasks' *Run:* lines and the re-anchoring note's *Counts and versions* among them.)

  (Amended 2026-12-12, MD10: Task 4.7b adds `release_drafts_containers` and `release_drafts_separator`, on both forms.)

  A task that lands more or fewer cases than its list names says why in its report, and every later expected count moves with it.

**Notes:**
- Every count is re-derived at landing, since a fix batch on `main` can add cases.
- `--baseline` runs alone, never with `--root .`.
- A task editing a reference that loads by part runs `python3 scripts/reference-parts.py generate` first, and never hand-edits a generated file.
- `check-docs` takes about four minutes.

### Traces

**Command prose is tested by traced runs.** No harness executes a command's prose, so each fixture is a scenario trace in the task report:
- the input;
- each deciding sentence, quoted as `file:line`;
- the outcome;
- any step no sentence decides, which is a defect fixed in that task.

A trace that needs git behaviour (a shallow clone, a force-push, a second worktree, a refused commit) builds a throwaway repository under the session's scratchpad and quotes the commands and their output. A trace that needs an agent's return simulates it with a held file and says so.

Traces are named by family:
- **T-B** the base read;
- **T-K** the records read;
- **T-N** navigation;
- **T-W** a *What's new* page;
- **T-S** a step retargeted or removed;
- **T-T** an attestation;
- **T-O** the drafts' outline: list items, block quotes and the separator.

**Each later batch re-runs every earlier batch's traces** in its close task (the design's *Fixtures, as traced runs*).

### Release (every batch)

- Merge `origin/main` first, never rebase. Take the next free versions above `main` at landing; the pull request that lands second takes the next free ones.
- Date each CHANGELOG section on landing day (UTC).
- Release every plugin whose files change, as a patch where only pages or prose change.
- The `docs-workflows` description (896 characters) stays as it is: no batch makes a sentence of it false. Each close task re-reads it against its batch.
- `.claude/rules/plugin-updates-coupling.md` takes the batch's bullets (*Exact copy*, *Coupling*). Batch 2 adds none.
- **TF.** Each fixed entry is deleted in its batch's release commit, the commit that ships its fix; each residual moves to *Accepted — known, not to fix* in that commit (MD9). The DOC-D-G1 section's opening paragraph gains the batch's sentence (*Exact copy*, *The to-fix updates*).
- **The superseded decisions.** Each earlier design keeps its text; the batch whose release supersedes a decision adds one dated line under it (*Exact copy*). The pages task makes them.

### The sweep (every batch)

**By subject**, over refinement 4's scope: `plugins/` (every `CHANGELOG.md` included, where a hit is history and stays), the root `README.md`, `CLAUDE.md`, `.claude/rules/` and `docs/maintainers/`. Count each literal string changed before and after (refinements 7 and 8). A phrase hit dispositions its whole paragraph (refinement 1). The design's rows are the start, never the set:

| Batch | Subject | Known sites | Count before and after |
|---|---|---|---|
| 1 | what the caller of `edit` matches to restore the backlog, and which sites list `edit`'s exits | FH §6.4, DW:372, DV:46, DV:77, DV:404, DV:834, DV:846, DV:1064, DC:50, DC:1840, DC:1857, DW:527, DV:1250, DC:2037, BL's docstring and self-test, BKR:15, BF:70 (re-read, left) | `matched whole` where it names `edit`'s stderr line (5 at base: FH:192, BL:418, DW:372, DV:77, DC:1840 → 0; every other hit is another subject and stays); `so the backlog still holds the edit, unchecked` (2 at base in source, BL's docstring and FH:192, the `WHY_UNDO` constant splitting it across two literals → 0, the constant alone holding it); `says of that line` (1, DC:1857 → 0); `the one §6.4 quotes` (3 → 0); `exited anything but 5` (0 → 3) |
| 1 | whether a backlog run fetches | BR:95 (kept), FH:151, FH:161 (both sites), BRUN:5, the three docs pages | `nothing here fetches` (→ 0); `as last fetched` (each hit read); `backlog-run` in BRUN (0 → 1) |
| 1 | which refs and worktrees `moved --records` reads, and how many | BL:93-104, DC:23 of the `/docs-capture` page, its *Limits*, DW:136, S3:534's history line | `first 60` and `60 newest` (each hit read; outside history → 0 where it names the records read) |
| 1 | the caps on the base's read | BL:52, :69, :464-465 | `within a kept ref's limits` (each hit read) |
| 2 | who reads `documentation_paths` | PS:140, KD §1, three docs pages | `Only the commit scan reads it` (1 → 0); `Nothing else reads it` (→ 0) |
| 2 | where a drafted page's navigation entry goes | DW:172, UB:40, the `/docs-write` page | `the repository's own navigation decides` (each hit read); `page or navigation config` (UB, → `navigation file` form) |
| 2 | the family's documentation paths | KD:36-63 | `_data/navigation.yml` and `sidebars.json` in KD (0 → 1 each, per row shipped) |
| 3 | who renders a *What's new* page, how many per release, and what links it | ST:73 (whole paragraph), ST §3.10 (the hub :312, the per-major page :317-334), CM:33, `ia-planner`:48, DW:100, DV:158, DC:126, the route page (`docs/docs-workflow.md`:101, :128, its *What's new* step and step 4), `docs/reference/docs-coverage-model.md`:19, FG:46, RAT:763; DW:573 and DW:610, and the `/docs-write` page :11, which send a page to `/docs-verify` | `pasted by hand` (2: DV:158, DC:126 → 0); `pasted in by hand` (1: `docs-workflow.md`:101 → 0); `one per major version` (2: CM:33, `ia-planner`:48 → 0); `A "What's new" page per major version` (1: `docs-coverage-model.md`:19 → 0); `` the major version's `explanation` `` (1: `ia-planner`:48 → 0); `DOCS_WRITE_RELEASE_UNIT` (2 outside history: DW:100, the `/docs-write` page :128 → 0; `CHANGELOG.md`:607 is history and stays); `` /docs-write` refuses a `release` unit `` (1: ST:73 → 0); `the scaffold's What's new section says` (3: DW:100, DV:158, DC:126 → 1, DC:126, whose clause the rewritten ST:73 keeps true); `the per-major pages carry that` (1: ST:312 → 0); `listed for completeness only` (1: FG:46 → 0); `each page drafted, whatever its audience` (3: DW:573, DW:610, the `/docs-write` page :11 — each extended, a release page sent to verification by hand; the re-review's out-of-scope sites); `` such as a release's *What's new* page `` (1: `docs/docs-workflow.md`:128 → 0, the amendment review's M2); `the hub that links them` (0 → 1: ST:73, each hit read) |
| 3 | which specs documents a backlog run reads | BKR:19, BR §3 (:35, the class program :46-62) and §8 (:178-182), DW:3's evidence list, DW:24's classes, DW:164, DW:643, RAT:763, the `/docs-write` page (:36, :55, :82, :93, :136), `docs/reference/docs-evidence.md`:41, `docs/docs-workflow.md`:105, :107 and :112 | `one kind of specs document` (2: BKR:19, RAT:763 → 0); `the one specs document` (4: DW:164, BR:35, `docs-workflow.md`:105, `docs-evidence.md`:41 → 0); `The only specs document` (1: the `/docs-write` page :36 → 0); `each code repository and decision record` (2 outside history: the `/docs-write` page :93 and `docs/docs-workflow.md`:107, each extended; `CHANGELOG.md`:570 is history); `the specs commit the decision record was read at` (1: `docs/docs-workflow.md`:112 → 0); `a unit whose scan of the documentation repository itself the run filters` (1: the `/docs-write` page :136, extended) — the last three the re-review's out-of-scope sites |
| 3 | the readers of `release-notes.md` | PH:441, PH:478, RN:786, RN:791, RNT §1, `.claude/rules/release-notes.md`:35, `workflows-core/docs/family-map.md`:169, the `/release-notes` page (`docs/commands/release-notes.md`:78); the N6 claim's three sites, re-read and left — PH:478's "None gates on it", the advisory array's "no command stops on this" (PH:621, presented at RN:794) and the `/release-notes` page's "no command stops on it" (:78) | in PH alone: `the two readers` (1 → 0) and `the three readers` (0 → 1); `/docs-workflows:docs-write` in PH (1, PH:708 → 3), in `handoff-to-main.md` (0 → 1) and in `require-on-main.md` (1, unchanged); `` `/docs-audit` and `/ready` included `` (1: the `/release-notes` page :78 → 0); `no command stops on it` and `no command stops on this` (3 and 14 outside history, unchanged) |
| 3 | who writes and who reviews a drafted page | BKR:20, DW:3 (the command's `description`), DW:14, DW:73 and its record's `reason` (:78), DW:89, DW:209, *What permits the unit's move* (DW:472-478) and its invariant (DW:652, left), DW:516, DW:596, the `/docs-write` page (:9, its diagram's nodes `p5`, `p6` and `p8`, :83, :84, :86, :105, :181, :187), `docs/docs-workflow.md`:120, FH:219, `docs/docs-workflow.md` and the `/docs-write` page where they name the review verdicts, AUD:97 and the same D17 and D20 sentence in `commands/docs-init.md`:57 and `commands/docs-brand.md`:55 (the three commands' pages re-read and left), UB §1 and §2, UB:28 | `every \`/docs-write\` dispatch` (BKR, 1 → 0); `holds it to the style, build and review gates` (1, DW:14, extended); `` `doc-reviewer` its Opus pin `` (2: DW:89, extended; DV:148, `/docs-verify`'s, stays); `doc-reviewer at its Opus pin, unless run_flags.enforced_model is set` (1, DW:516, extended); `N/A — never reached` (3, DW:596 gaining an alternative before it; `docs-audit.md`:383 and DV:1199 stay); `one fixer pass is made over its violations` (1, the `/docs-write` page :105, extended); `written, built and reviewed in turn` (1 → 0, the `/docs-write` page :187); `composes one brief per unit` (1, UB:28, extended) — these the amendment review's I3, I5, M2 and M8; `doc-fixer, one re-run` (2: the `/docs-write` page :58, extended; the `/docs-verify` page :72 stays); `fix its violations once` (2: the `/docs-write` page :84, extended; the `/docs-verify` page :99 stays); `` have `doc-writer` draft the page and its entries `` (1, the `/docs-write` page :83, its cell rewritten); `style-checks, builds and reviews it` (1, the `/docs-write` page :181, extended); `with one fixer pass over what they find` (1, `docs/docs-workflow.md`:120, its paragraph extended) — these the re-review's out-of-scope sites; `one Opus write and one Opus review` (1, DW:209, extended); `gated by an Opus review` (2 in DW, :73 and :78, each extended; DV:132, DV:137 and two `product-workflows` pages are other commands' and stay); `reviewed by an Opus reviewer` (1, the `/docs-write` page :9, extended); `passes a high-tier review with no tiering by unit` (6, unchanged; `save \`/docs-write\`'s release page` 0 → 3, in the commands alone); `each unit's verdict` (FH:219, 1, extended) |
| 3 | a release surface's title | `agents/docs-auditor.md`:72, its handoff, `agents/ia-planner.md`:42 | `what a reader would call it` (1, each hit read) |
| 3 | where `/docs-capture`'s invariant lives (the BKR move, R-C1) | BKR:11, BKR:17, BKM:11, BKM-2's title and :11, `.claude/rules/docs-workflows.md`:13; `CLAUDE.md`:99 re-read and left, since it names no line range (R-C3) | `the bullet on its capture below` (1: BKR:17 → 0); `the backlog runs' invariants` (1: `docs-workflows.md`:13 → 0); `the backlog's invariants are there.` (1: BKM:11 → 0); `` `/docs-capture` moves a unit to `captured` `` (2: BKR:22 and `docs/reference/docs-backlog.md`:21 → 2: BKM-2's moved bullet and that page, unchanged) |
| 4 | who changes an existing walkthrough step, and whether a copy is taken | S2's Goal 3, EC:164, DV:236, DV:434, DV:536, DV:552 (the recorded-answers question), DV:840 (its sentence on a gone step), WC's *Hard rules*, BL:879-880, DV:68, DV:44, DV:877, FH:185, BF:148 ("is mended by hand first"), the `/docs-verify` page (:117, :120, :129, :145, :191), `docs/docs-workflow.md`:217 | `never a step rewritten, renumbered or removed` (1: DV:236 → 0); `no copy of a walkthrough is taken` (1: BL:880, kept, gaining its exception); `takes no copy of a walkthrough` (1: DV:68, kept, gaining its exception — the pre-flight's find); `never among them` (9 → 10: DV:877 gains one; DV:44 and FH:185 stay true, each gaining the copy `walk-restore` alone reads); `is mended by hand first` (2: BF:148 and the `/docs-verify` page :145 → 0, each "is otherwise mended by hand first"); `stays blocked until you mend it by hand` (1: `docs/docs-workflow.md`:217, kept after "and otherwise", its sentence gaining the removal on your answer in any walk that allows it); `frozen` (EC:164 and `docs/docs-workflow.md`:163, each re-read against the changed shape); `since no run rewrites a step` (1: the `/docs-verify` page :120 → 0); `none rewrites a step` (1: DV:840 → 0); `stays blocked on every run` (1: the page's :120 → 0, its sentence now "**Otherwise it stays blocked**", after the removal on your answer where all four hold) |
| 4 | what `verified` asserts for a user page | EC:23, EC:63, BF:113, BF:119, BF:132, BKR:21, `docs/reference/docs-evidence.md`:15 (EC:23's mirror) and :55, `docs/reference/docs-backlog.md`:58 (BF:132's mirror), `docs/reference/references.md`:45, the route's step 6 | `observed in a walk` (3: BF:113, BF:132, EC:63 → 0); `observed or attested` (0 → 4: those three and BKR:21); `walked or read` (5: `docs/reference/docs-backlog.md`:58 → "walked, attested or read", BF:132's mirror; `docs/docs-workflow.md`:250's verification by hand, `docs/reference/docs-evidence.md`:55 (twice) and `docs/reference/references.md`:45 stay, each the page walked — its attestations asked in the walk — or read → 4) |
| 4 | what sends a user unit to the unresolved exit, and the token's cases | DV:22, DV:159, DV:236, DV:534, DV:840, DV:1255, BF:148, BKR:21, FH:178, FH:226, `docs/docs-workflow.md`:217, the `/docs-verify` page's *Limits* (a bold label at :186, inside *Failure modes* at :152) | `takes no token` (1: BKR:21, gaining the *Can't tell* end); `writes no token` (2: BF:148, gaining it; `docs/docs-workflow.md`:217, whose hit is the unread-repository case and stays, its walk clause gaining the end by *Exact copy*); `no walkthrough step can express` (1: BF:148, narrowed) |
| 4 | a walkthrough's top-level keys and step count | EC:114-115, EC:137, EC:196, BL:326, BL:355, BL:427-428, DV:178, DV:180, DV:446, DV:1243, WC:49, WC:151, DC:1730, the `/docs-verify` page :164 | `1 to 200 steps` (1: DC:1730, extended); `less two keys` (4: EC:137, BL:45, BL:360, BL:11265 → 0) and `less three keys` (0 → 4); `holds no step` (14, each read: DV:180, DV:1243, WC:49 and the `/docs-verify` page :164 each gain "and no attestation entry", or "no claim to attest" on the page; DW:129, a `captured` unit's, stays; WC:56, DC:161, DC:1499, DC:1508, DC:1739, EC:137 and BL:399, :11526 and :13182 are records' and skeletons' and stay) |
| 4 | what a `coverage` entry carries | UB:124, UB:186, UB:200, UB:206, UB:331, WC's *Output*, WC:3, `docs/reference/agents.md`:25 (WC:3's mirror, gaining the class and the attestation entry; *amended 2026-12-12 by the controller's ruling on Task 4.5's review, its Minor 5*) | ``carries no `steps` `` (1: UB:186 → 0, by *Exact copy*'s UB:186 pair, F8) |
| 4 | F8's subject: a claim no step expresses takes the unresolved exit, or its page is verified by hand (an explanation page) — **stays true** for a claim of class 4 or 5 (`other-role`, `precondition`), which F8 still sends to the exit, and in every `/docs-capture` context; **changes** for classes 1 to 3, attestable on a user unit | below, one row per phrase | each row's count is outside `CHANGELOG.md`, wrap-insensitive, at `b84085578`; "→" gives the F8 form; on the stop form each stays as it stands |
| 4 | — `no step expresses` | BKM:21, WC:72, WC:89, DC:242, DC:459, DC:1508, DC:1960, DV:534 (×4), DV:840, DV:860, DV:1081, DV:1143, the `/docs-capture` page :97, :175, :232, :234 (×2), `docs/docs-workflow.md`:161, FH:228 | 22 → 21: DV:534's remedy clause leaves it; BKM:21, DV:840 and DV:860 keep it, each gaining "that is not attestable"; WC:72, DV:1081 and DV:1143 stay true as they stand; WC:89, every DC site, the `/docs-capture` page's four and `docs-workflow.md`:161 are `/docs-capture`'s and stay; FH:228 is `/docs-capture`'s draft and stays |
| 4 | — `no walkthrough step expresses` | DV:22, DV:1153, DV:1178, DV:1199, DV:1215, DV:1255, the `/docs-capture` page :98, FH:226 | 8 → 7: DV:1178 leaves it; DV:22, DV:1215 and DV:1255 keep it, each qualified; DV:1153 and DV:1199 list what the run left unresolved, attestable claims of an exit included, and stay; the page's :98 is `/docs-capture`'s; FH:226 lists a record commit's claims and stays, gaining the *Can't tell* end by its own *Exact copy* |
| 4 | — `no step can express` | WC:3, DV:236 (×2), DV:240, DV:434, the `/docs-verify` page :67 | 6 → 6: WC:3 extended; DV:236, DV:240 and DV:434 rewritten by *Exact copy*, the phrase standing beside "attestable" or "not attestable" (DV:236 then holding it three times); the page's :67 leaves it |
| 4 | — `no step can observe` | the `/docs-verify` page :13, :114 (×2), :122, :145, :188; `docs/docs-workflow.md`:217 | 7 → 3: the page's :13 and :114 (×2) keep it, each now naming a claim the run asks you to attest; the rest leave it |
| 4 | — `such as an explanation page` | the `/docs-write` page :11, `docs/docs-workflow.md`:45, `docs/reference/docs-backlog.md`:50, `docs/roles-and-phases.md`:23, `docs/workflow.md`:3 and :81, `plugins/workflows-core/docs/family-map.md`:202 | 7 → 0, each "such as one holding a claim only another role can observe" |
| 4 | — `rationale no walk observes` | the docs-workflows `README.md`:22, DV:534, the `/docs-write` page :11, `docs/reference/docs-backlog.md`:50, BF:119 | 5 → 0 |
| 4 | — the new nouns, counted after | every site above | `is not attestable` (0 → 10); `only another role can observe` (0 → 19); each a noun the next sweep matches on |
| 4 | the composed-steps question's labels | DV:539, DV:545, DV:548, DV:860, DV:1143, the `/docs-verify` page :114 and :122 | `Write these steps` (9 → 9, each kept); `Write these entries` (0 → 9 on the F8 form: the second pair of arrays, DV:548 (×2), DV:860, DV:1143 (×2), and the page's :114 and :122) |
| 4 | what `release-drafts`' outline reads inside a list item or a block quote, and its reason words | RNT:22-32 and :122, `commands/docs-audit.md`:160, the `/docs-write` page :129 and :183, DW:202, BL's docstring, `_rd_tag`, `_rd_para` and `OUTLINE_REASONS`; CHANGELOG:75 and :81 (1.53.0, history, stay) | `The outline models no list item or block quote` (1: RNT:122 → 0); `modelling no list item or block quote` (2: the page :183, CHANGELOG:81 → 1); `A list item or a block quote can make a version's page differ` (2 → 1, the CHANGELOG's); `a list item left empty` (3: RNT:122, the page :183, CHANGELOG:81 → 1); `list items and block quotes unread` (2: BL:734, BL:7162 → 0); `_rd_para` (6: BL → 0); `RN_MARKERS_RE` (2 → 0) and `RN_INDENTED_RE` (3 → 0); `"fence", "comment", "html")` (2: BL:1227, DW:202 → 0) and `"html", "nested")` (0 → 2); `an HTML comment or a raw HTML block is a heading` (1: `commands/docs-audit.md`:160 → 0); `OUTLINE-CONTAINERS` (1: CHANGELOG:75 → 2, with `<X4>`'s *Fixed* item; no residual) |
| 4 | what a version's body holds (F9-D4's separator) | Task 4.8's list below: each site's After or "stays true" | `drafts' bytes` (22: 18 outside the CHANGELOG, 4 in it → 22, every hit stays true or history); `a blank line before each` (4, all BL: :783, :7319 twice, :18016 → 4, :783 and one of :7319's extended by Task 4.7b); `byte for byte` where it names the release page or its body (the page :115, DW:606, DW:669, BL:783, each read; the page :115 extended by Task 4.8) |

*The two F9 rows (added 2026-12-12 by the maintainer's decision MD10) were counted wrap-insensitively over refinement 4's scope at `cf8d07c8b`; their counts are the same at `db53c09c0`.*

**The exclusivity probe** (refinement 3) runs over "only", "never", "no command", "by hand", "pasted", "reads only", "the two readers", "the one", "is refused", "this release" and "for completeness".

### Budgets

Measured with `LC_ALL=C.UTF-8 wc -m` at `972a09075`, and for batch 3 again at `9170806c1` (2026-12-10), where `wc -m` equals Python's `len`, which `validate-catalog.py` measures. Every task that edits one of these files measures it before and after; a rules file above 20,000, or `CLAUDE.md` above 36,000, stops the task.

| File | At `972a09075` | At `9170806c1` | Batch 3, measured on a simulation (below) | Plan |
|---|---|---|---|---|
| `CLAUDE.md` | 35,839 | 35,969 | no edit: the BKR move and the rotation touch no row of it (R-B3, R-C3) | 35,969; any edit measured first, against 36,000 |
| BKR | 17,592 | 19,429 | the move −2,968, to 16,461 (Task 3.3 Step 1); Task 3.3's BKR:19 +283, to 16,744; Task 3.7's BKR:20 +87 and BKR:15 +458, to 17,289 | 18,008 at `b84085578`; 18,371 after batch 4 (18,226 on the stop form) |
| BKM | 19,378 | 12,942 | +34 for the move's pointer (BKM:11), to 12,976; then Task 3.7's `/docs-write` map line, measured there | under 20,000 |
| BKM-2 | — | 10,608 | +3,270 for the move, to 13,878 | under 20,000 |
| `.claude/rules/docs-workflows.md` | 19,416 | 19,654 | +20 for the move's pointer (:13), to 19,674 | under 20,000; any other growth measured first |
| `.claude/rules/release-notes.md` | 11,724 | 11,724 | +305 for :35 (*Exact copy*, F6), to 12,029 | under 20,000 |
| `.claude/rules/plugin-updates-coupling.md` | 18,747 | 19,480 | **the coupling rotation** (below): 17,956 after edits 1, 4 and 5; 18,938 with batch 3's two bullets — 20,462 with them and no rotation | 18,882 at `b84085578`; 19,643 at `852455a2e`, B79's bullet in it; 20,750 with batch 4's two bullets (20,257 on the stop form, the machine bullet alone), so *Batch 4's coupling rotation*: 19,871 (19,378 on the stop form) |
| `.claude/rules/plugin-updates-coupling-history-10.md` | — | 8,390 | 10,386, its landing date ten characters | under 20,000 |
| `.claude/rules/plugin-updates-coupling-history.md` | — | 19,957 | 19,958 (edit 7) | 42 under the warning; not edited again |
| `.claude/rules/plugin-updates.md` | — | 4,374 | 4,376 (edit 6) | under |
| `.claude/rules/plugin-updates-coupling-history-9.md` | 5,382 | 19,138 | not edited: it has no room | — |
| `.claude/rules/workflows-core-git.md` | 19,763 | 19,763 | none | not edited |

**The simulations**, in `/tmp/claude-1000/s/169491817995/scratchpad/b3am/` (a session scratchpad, not kept): `bin/simbkr2.py` applies the BKR move (*Exact copy*, *The BKR move*), Task 3.3's BKR:19 edits and Task 3.7's BKR:20 and BKR:15 sentences to the tree's files and prints each size; `bin/simrot2.py` applies the rotation's edits 1 to 8 (*Exact copy*, *The coupling rotation*), its date `2026-12-11`; `.claude/rules/release-notes.md`:35 was measured by the same replacement in Python. Each task re-measures its own edit, since a bullet's wording, a landing date or a later merge moves the figures.

**The BKM split** was made by batch 1 (Task 1.8): `.claude/rules/docs-workflows-backlog-map-2.md` holds `/docs-capture`'s map line and its two caller lines, and BKM, BKR:11, `.claude/rules/docs-workflows.md`:13 and :31 and `CLAUDE.md`:99 point to it. No batch splits BKM again; Task 3.7's `/docs-write` map line has about 7,000 characters of room.

**Batch 4's figures** (2026-12-12, Python `len` at `b84085578`, measured on the amendment's simulation, which applies batch 4's *Exact copy* in task order; R-A4): `CLAUDE.md` 35,926, no edit; BKR 18,008 → 18,371 (BKR:21's F7 clause +75 and F8 clauses +22 and +43; BKR:15's sentence +143 and its F8 addition +80), 18,226 on the stop form; BKM 15,011, its `/docs-verify` line (BKM:21) 5,501, → 15,057 with *Exact copy*'s BKM:21 clauses before Task 4.8's own additions to that line, so no split; BKM-2 13,960 and `.claude/rules/docs-workflows.md` 19,674, no edit; the coupling file 18,882 → 19,754 with batch 4's two bullets (455 and 417 characters with their line feeds, `<W4>` and `<X4>` at 1.110.4 and 1.54.0 — any value of the same length gives the same figures), 19,261 on the stop form; `-history-11.md` 7,968; `plugin-updates.md` 4,453. **Re-measured at `ef66d5310`** (2026-12-12, after B79, `852455a2e`, the same simulation with the fix round's pairs): `CLAUDE.md` 35,924, B79's, no edit; BKR, BKM, BKM-2 and `.claude/rules/docs-workflows.md` as above, B79 editing none of them; the coupling file 19,643, B79's five-plugin bullet (761 characters with its line feed) in it, → 20,750 with batch 4's two bullets, 20,257 on the stop form — over 20,000 on both forms — so *Exact copy*'s *Batch 4's coupling rotation* is taken: 19,871 after it, 129 characters of room (19,378 and 622 on the stop form); `-history-11.md` 7,968 → 9,452 (9,374 on the stop form); `plugin-updates.md` 4,453, unchanged. Task 4.9 re-measures every figure against `main` as it then stands. (Amended 2026-12-12, MD10: F9's clause adds 235 characters to the machine bullet on both forms, and two to the rotation's step 6 sentence on the F8 form; the figures after `ef66d5310` carry them.)

**The BKR move** (the controller's ruling R-C1), Task 3.3's first step, before its BKR:19 edits. At 19,429 after batches 1 and 2, BKR would reach about 20,080 with batch 3's sentences, so:
- Move BKR:22, `/docs-capture`'s invariant (3,059 characters with its line feed), byte for byte to the end of `.claude/rules/docs-workflows-backlog-map-2.md`, under a new `## Invariants` heading after its workflow map. BKM-2's `paths:` equal BKR's, so the invariant loads wherever it did.
- Re-point, by phrase, each pointer that names where `/docs-capture`'s invariant lives: BKM-2's title and opening paragraph; BKR:11; BKR:17's "as the bullet on its capture below says", whose "below" would point at nothing; BKM:11's "the backlog's invariants are there"; and `.claude/rules/docs-workflows.md`:13 (*Exact copy*, *The BKR move*). `CLAUDE.md`:99 names the three files and "the docs backlog: invariants; map", no line range, and stays (R-C3); `docs/maintainers/rationale.md`:751's four reasons are BKR:15, :17, :19 and :21's, none of them the moved one, and stay.
- **The gate on BKM-2's new heading is `validate-catalog`'s rules-file checks**; the pointers are held by the sweep's row (*The sweep*, batch 3's last row).

**The coupling rotation** (R22, rewritten by the controller's ruling R-B1), in batch 3's release task, before its two bullets. At 19,480, the coupling file would reach 20,462 with them. The tree's practice, each history file's header says, moves the oldest bullet to the newest history file with room, and makes a new file only where none has room; `-history-10.md`, at 8,390, has room:
- Move the coupling file's oldest bullet, `workflows-core` 1.109.10's (line 16, 1,623 characters with its line feed), byte for byte to the end of `.claude/rules/plugin-updates-coupling-history-10.md`.
- Edits 2 to 8 (*Exact copy*, *The coupling rotation*): `-history-10.md`'s heading and paragraph; the coupling file's :10 and its 1.109.11 bullet, whose "the bullets above" would point at nothing; `plugin-updates.md`:24; `plugin-updates-coupling-history.md`:10, which also mends a range `026dae32d` left at 1.109.8 (R-B2); and the two bullets. No file is added, so "read all ten" (the coupling file's :10) and "Read all eleven" (`plugin-updates.md`:24) stand, and `CLAUDE.md`:118, which names no range, takes no edit (R-B3).
- Measured on the simulation: the coupling file 17,956 after the move and edits 4 and 5, 18,938 with the two bullets; `-history-10.md` 10,386; `plugin-updates-coupling-history.md` 19,958; `plugin-updates.md` 4,376; `CLAUDE.md` 35,969.

### Shared names (every task uses these, exactly)

**Classes** — BR §3's, unchanged: `UNIT_ID`, `ARTIFACT_PATH`, `OBJECT_ID`, the branch class, `rel-path`, `abs-path`, the containment test. New:
- **`VERSION`** — `^[A-Za-z0-9][A-Za-z0-9._+-]{0,63}$`, ASCII (F6-D2), in BR §3 and BL alike. Task 3.1 writes BR §3's bullet (the controller's ruling R-D1), and the class program's entry for it, the class key **`version`** (the amendment review's I2), so that the orchestrator's class test can hold a surface title to it.
- **`release-artifact-path`** — `ARTIFACT_PATH`'s release form, `^specifications(/<folder>)+/release-notes\.md$`, the folder rule `artifact-path`'s, admitted only for a unit whose surface is of kind `release`: a class of BR §3's class program, tested there as `artifact-path` is, `release-notes.md` in `ard.md`'s place (F6-D1; the controller's ruling R-D2). Task 3.3 adds it.
- **A class word** — one of `rationale`, `off-screen`, `timing`, `other-role`, `precondition` (F8-D1). Classes 1 to 3, the attestable ones, are the first three. **`class` is `walkthrough-composer`'s in `compose` and `extend` alone** (the controller's ruling R-B1, 2026-12-12): its `capture` mode returns no `class`, so `/docs-capture`'s two return tests (DC:1436, DC:1655), which admit no coverage-entry key beyond `quote`, `line` and one of `steps` and `uncoverable`, stand unchanged. **Attestable**, in DV, is an `uncoverable` coverage entry whose `class` is one of the first three; one of `other-role` or `precondition` is **not attestable**, the noun every DV copy below uses.
- **A navigation row** — one of `pages`, `summary`, `jekyll-data`, `sidebars-json` (F4-D1's four candidates, each tried at its fixed path only where Task 2.1 ships it), plus `profile` (a `documentation_paths` file) and `nav-config` (an existing `nav:` config, R8). **`profile` and `nav-config` accept the four candidates' reference forms together**, and any form Task 2.1 adds, whether or not Task 2.1 ships a row's fixed path: a form says how a file names a page, not where the table looks.

**`<plugin root>`** is the value `${CLAUDE_PLUGIN_ROOT}` arrives as in the command's body (BR:19). **`<top>`**, **`<base>`**, **`<default-ref>`** and **`<scratch>`** are as sp1 to sp3 define them (BR §4, §9).

**The script's constants** (BL, module level; a self-test case lowers one by `_with`, never by an environment variable):

| Name | Value | Rule |
|---|---|---|
| `MOVED_BUDGET` | 240 (seconds) | F2-D5: its clock starts with the verb, and it is checked before each git call after the ref listing (R5) |
| `REFLOG_CAP` | 100 (entries) | F2-D3 |
| `RECORDS_REFS_CAP` | 2000 (refs) | F3-D1 |
| `RECORDS_BUDGET` | 20 (seconds) | F3-D1, inside `MOVED_BUDGET` |
| `NAV_FILE_CAP` | 262144 (bytes) | F4-D3 test 1 |
| `NAV_RUN_CAP` | 20 (lines) | F4-D4 |
| `DRAFTS_FILE_CAP` | 1048576 (bytes) | F6-D4 |
| `DRAFTS_TOTAL_CAP` | 16777216 (bytes), the drafts files' sizes summed from `cat-file -s` before any blob is read | F6-D4 (Task 3.1's review, M4) |

`SHAPE_CAP`, `REF_CAP`, `EXAMINE_CAP` (60), `READ_REFS_CAP` (20) and `GIT_TIMEOUT` (30) are unchanged.

**`moved`'s output, after batch 1** (the keys today's output holds stay, in their order; the new ones follow each object's existing keys):

```text
"base": {"moved": {<id>: [<base>...]}, "unreadable": [<base>...],
         "presumed": {<id>: [{"base": <base>, "status": <status>}...]},
         "why": {<base>: "merge-base" | "backlog" | "git"},
         "dropped": [<base>...]}
"records": {"base": ..., "refs": ..., "examined": <n>,
            "unread": <n>,
            "outside_class": {<id>: [{"ahead": <bool>}...]},
            "worktrees": {<id>: [<abs path>...]},
            "unreadable_worktrees": [<abs path>...],
            "worktrees_outside_class": <n>,
            "worktrees_unknown": null | "git" | "budget"}
```

- `presumed`'s `status` is the base's status for the unit, in the status class (R2).
- `why` names each base in `base.unreadable` and each base holding a `presumed` id (R3).
- `dropped` names the local `<base>`, as `<base>`, where F2-D3's test finds it dropped.
- `worktrees_unknown` is `null` where the other worktrees were listed, `"git"` where `git worktree list --porcelain -z` is unsupported or fails, and `"budget"` where the budget ended before the list (R6).
- Without `--records` there is no `records` key, as today. With no presumed id, no cause and nothing dropped, the three new `base` keys print `{}`, `{}` and `[]`.

**BL's new verbs, and what they print.** Exit 2 is always usage, a class failure or an unreadable input, with BL's one stderr line and an empty stdout. Exit 3 is a refusal on content, nothing written, with one JSON object.

| Verb | Batch | Prints on exit 0 | Exit 3 (`refused` word) |
|---|---|---|---|
| `nav-test --repo <top> --file <rel> --page <rel> --root <rel> --row <row> [--internal]` | 2 | `{"target": true, "sibling": <rel>}` or `{"target": false, "failed": "place"\|"executed"\|"form"\|"sibling"\|"visibility"}` | none: every test's failure is exit 0, `target: false` |
| `nav-added --repo <top> --copy <abs> --file <rel> --page <rel> --root <rel> --row <row>` | 2 | `{"held": true, "added": [<first line>, <last line>]}` or `{"held": false, "reason": "link"\|"changed"\|"runs"\|"long"\|"reference"\|"yaml"}` | none |
| `release-drafts --specs <abs> --commit <oid> --path <rel> … [--title <version>]` | 3 | `{"absent": [<rel>...], "outside_class": <n>, "versions": [{"heading": <text>, "files": [<rel>...]}...]}`; with `--title`, also `"title_index": <k>\|null` (1-based) and, for that entry, `"files"`, `"lacking"`, `"sections"`, `"keys_twice"` and `"major": <digits>\|null`, writing nothing (R11) | `outline` (`path`, `line`, `reason`: `before-version`, `version-text`, `section`, `level`, `fence`, `comment`, `html` — the last amended 2026-12-12, batch 3's final fix wave); `file` (`path`, `reason`: `too-large`, `too-large-total`, `not-regular`, `not-utf8`, `control`) |
| `release-drafts … --version-index <k> --out <abs>` | 3 | `{"version_index": <k>, "files": [...], "lacking": [...], "sections": {"Breaking changes": <n>, "Feature updates": <n>, "Fixes": <n>}, "keys_twice": [<key>...], "sha256": <hex>}` | as above |
| `release-page --repo <top> --id <unit> --root <rel> --page <rel> --version <version> --commit <oid> --path <rel> … --review-by <date> --today <date> --body <abs> --sha256 <hex> [--order --major <digits>]` | 3 | `{"page": <rel>, "sha256": <the page's hex>, "published": <bool>, "meta": <bool>, "order": <n>\|null, "created_dirs": [<rel>...]}` | `exists`, `hash`, `marker`, `unit`, `version`, `place`, `order`, `encoding` (R12) |
| `walk-record … --n <n> --answer <file>` (answer gains `renamed` or `gone`) | 4 | as today | as today, and `result` for a `renamed` or a `gone` on a step absent from `retargetable`. **A key on the wrong outcome** — `renamed` on any outcome but `differs`, `gone` on any but `blocked` — is the answer outside its class, **exit 2, `WHY_ANSWER`**, from `_answer` (BL:4464), as `note` on `confirmed` is today (`case_walk_record_note_on_confirmed_refused`, BL:10324, and `case_walk_record_missing_observed_refused`, BL:10315, by their helper `_record_refused`, BL:10298; the controller's ruling R-B6) |
| `walk-retarget --repo <top> --id <wid> --n <n>` | 4 | `{"n": <n>, "lines": [<line>...], "expect_retargeted": [<m>...], "conflicts": [<m>...], "blob": <oid>}` | `target` (neither form), `renamed` (no `renamed` result), `name` (outside the class), `shape` |
| `walk-remove --repo <top> --id <wid> --n <n>` | 4 | `{"removed": <n>, "expect_set": [<m>...], "blob": <oid>}` | `step`, `kept` (not gone, or held by R27's test, with its `why` and `by`), `shape` |
| `walk-restore --repo <top> --id <wid> --from <abs> --blob <oid> --was <oid>` | 4 | `{"restored": true, "blob": <the copy's oid>}` | `blob` (the file holds another blob than `--blob`), `copy` (the copy's blob is not `--was`, the blob the run held before its first verb) |
| `walk-attest --repo <top> --id <wid> --from <file>` | 4 (F8) | `{"appended": [<n>...], "blob": <oid>}` | `shape`, `class`, `too-many-steps` (an entry's number past 999,999,999 once appended). *(Amended 2026-12-12 by Task 4.4's review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.4-review.md`), its Minor 4 and the implementer's Departure 2: the row named `shape` and `class` alone.)* |
| `walk-attest --repo <top> --id <wid> --prune --keep <file>` | 4 (F8) | `{"pruned": [<n>...], "blob": <oid>}` | `shape`, `keep` |
| `walk-record … --attestation <n> --answer <file>` | 4 (F8) | as `walk-record` | `attestation` (no such entry). An answer outside the attestation answer's class — `attested` with no `basis`, a `basis` of more than one line or above 2,000 characters, a key on the wrong outcome — is exit 2, `WHY_ANSWER`, as the step answer's is (R-B6's rule, applied by this amendment to the same answer test) |
| `walk-check … [--claims <abs>]` | 4 | today's keys, then `"renamed": [<n>...], "gone": [<n>...], "retargetable": [<n>...], "gone_kept": [{"n": <n>, "why": "first"\|"before"\|"capture"\|"expect", "by": <m>\|null}...]` (R27); from F8 also `"attestations": [<n>...], "attestation_outcomes": {"attested": [...], "differs": [...], "blocked": [...], "none": [...]}, "attested_no_basis": [<n>...], "attestation_differs_no_observed": [<n>...]`. `--claims` writes `{"attestations": [{"n", "claim"}...]}` to a new file and prints its object, which holds no claim's text (R17); from Task 4.4b each object is `{"n", "claim", "line"}`, and `walk-new`'s and `walk-attest`'s `--from` entries are `{"claim", "line", "class", "why"}` *(amended 2026-12-12 by the controller's ruling R-q on Task 4.5's re-review 2)*. *(Amended 2026-12-12 by Task 4.4's review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.4-review.md`): the controller's ruling R-j adds `attestation_differs_no_observed`, after `attested_no_basis`, the entries answered `differs` whose `observed` is absent or reads as no text, in entry order, never on `--record`; and Departure 1, accepted, makes `--claims` print its object, where the row said it printed no text.)* | as today |
| `walk-stamp … --at <stamp>` (prints the attestation entries it cleared) | 4 (F8) | `{"stamp_line": <n>, "cleared": [<n>...], "cleared_attestations": [<n>...]}`: `cleared` the steps whose result it removed, as today, and `cleared_attestations` the attestation entries whose result it removed, in entry order, `[]` where none. *(Amended 2026-12-12 by Task 4.4's review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.4-review.md`): the controller's ruling R-k adds this row and `cleared_attestations`, so that Task 4.6's report takes the attestation results a walk clears from the verb.)* | as today |

`release-drafts` and `release-page` read each `--path`, and `release-page` every other argument it writes into the page, as UTF-8 whatever the locale's codec — `os.fsencode(<the argument>).decode("utf-8", "surrogateescape")` — and hand a path to git as that text's UTF-8 bytes; a `--path` whose bytes are not strict UTF-8 is `release-drafts`' exit 2, a class failure, and any value `release-page` would write into the page that is not strict UTF-8 is its exit 3 `encoding` (R12; the controller's ruling R-E1). `walk-retarget`, `walk-remove` and both forms of `walk-attest` print `blob`, the walkthrough's `git hash-object --no-filters` after the write (R16). **A walk verb and the three new walk verbs never exit 4 or 5**, and a caller reads either as 2.

**The stop codes this plan adds or reshapes.** `<RUN>` is `DOCS_WRITE`, `DOCS_VERIFY` or `DOCS_CAPTURE`:
- `<RUN>_BASE_UNREADABLE` (batch 1, new);
- `<RUN>_BASE_MOVED` (batch 1: two new forms);
- `<RUN>_BACKLOG_EDIT` (batch 1: names the exit);
- `DOCS_WRITE_RELEASE_SOURCE`, `DOCS_WRITE_RELEASE_VERSION`, `DOCS_WRITE_RELEASE_SHAPE` and `DOCS_WRITE_RELEASE_READ` (batch 3, new; the last the amendment review's I1);
- `DOCS_WRITE_RELEASE_UNIT` (batch 3, removed);
- `DOCS_VERIFY_RELEASE_UNIT` and `DOCS_CAPTURE_RELEASE_UNIT` (batch 3, reworded);
- `DOCS_VERIFY_WALK_WRITE` (batch 4: a route of its own for a verify commit's walk verbs in DV:59's list, its opening sentence rewritten, and its second form's remedy naming the verify commit's copy, save where `walk-restore` refused `copy` — *Exact copy*, F7; the controller's ruling R-B5; the amendment review's I4).

**The commits** (FH §6.3), unchanged in form. A release unit's is `docs: draft <unit-id> (explanation, user)`, with `Unit:` and `Page:` lines and nothing read from a draft (F6-D5 step 11).

### Exact copy

Fenced blocks and code spans are the text to write, character for character; the fence is not part of the text. `[…]` marks an optional clause, `<a | b>` an alternative.

#### F1 — `edit`'s exit 5 (Task 1.2)

**BL's docstring:**
- **The exit paragraph.** Replace `Three exits 2 follow edit's write, each with a <why> of its own: a write -- the edit's or its undo's -- not reading back as written; an undo not written, since the backlog no longer held the edit's bytes but another writer's; and an undo that failed on its own write, the backlog then read again and found to hold the edit's bytes exactly -- where that read finds other bytes, the undo counts as blocked, and where it fails, as a write not reading back.` with:
  `Two exits 2 follow edit's write, each with a <why> of its own: a write -- the edit's or its undo's -- not reading back as written; and an undo not written, since the backlog no longer held the edit's bytes but another writer's.`
- **After `Exit 4: edit undone; the file holds the bytes it read.`**, insert:
  `Exit 5: edit's undo failed on its own write, the backlog then read again and found to hold the edit's bytes exactly -- where that read finds other bytes, the undo counts as blocked, and where it fails, as a write not reading back, each an exit 2; stdout is empty, and stderr holds its one line, for a person to read. Only edit exits 5.`
- `A walk verb never exits 4.` becomes `A walk verb never exits 4 or 5.`
- **The caller rule.** Its first sentence's `Any exit but 0, 3 and 4 -- a crash's 1, a signal's -- is read as 2` becomes `Any exit but 0, 3 and 4, and for edit 5, -- a crash's 1, a signal's -- is read as 2`. From `edit exiting 2 ends the unit and stops the run, and what the caller then does with the backlog turns on stderr's one line, matched whole.` through `leaving it is the side that cannot destroy one.`, the text becomes:
  `edit exiting 5 ends the unit and stops the run, and the caller restores the backlog from the copy it took before the edit: the one exit on which a caller restores it. edit exiting 2 ends the unit and stops the run, and leaves the backlog as it is, to be compared with that copy -- the read-back and the blocked undo after a write among them, an exit 2 before any write, and a crash: restoring there could overwrite another writer's change, and leaving it is the side that cannot destroy one. No caller reads stderr's line to decide anything.`
- `A walk verb exiting 4 is read as exiting 2.` becomes `A walk verb exiting 4 or 5 is read as exiting 2.`

**FH §6.4 step 4, its second bullet, whole:**
```
   - **Where it exited 5**, which also stops the run, the run restores the backlog from its copy. **Where it exited 2**, which also stops the run — a write that did not read back as written, an undo another writer's change blocked, an exit 2 before any write, and any exit the run cannot read, which it reads as 2 — the run leaves the backlog exactly as it is, since restoring there could overwrite another writer's change, and the report names the backlog and the copy for the user to compare.
```

**DW Phase 9 step 3, its third exit bullet** (DW:372). Its opening `**2, or anything it cannot read**` becomes `**5, 2, or anything it cannot read**`, and its stop line and the sentence after it become:
```
`DOCS_WRITE_BACKLOG_EDIT: backlog-lines.py edit could not finish the unit's move — it exited <5: its undo failed on its own write, so §6.4 restores the backlog from the copy taken before the edit | 2, or with a result this run cannot read, so the backlog is left as it is>; the report names the backlog and the copy taken before the edit.` Then take the stop route. **What becomes of the backlog turns on the edit's exit: 5 restores the backlog from its copy, as §6.4 step 4 of the finish says; 2 leaves it as it is**, and so does any exit this run cannot read, read as 2: restoring there could overwrite another writer's change, so the report names the backlog and the copy for the user to compare.
```
The bullet's last sentence, `**The restore is safe only up to the script's read**: …`, stands.

**DV:77, and DC:1840 and DC:1857.** The same change in each:
- `exiting 2` becomes `exiting 5 or 2`, and `**2, or anything it` becomes `**5, 2, or anything it`;
- the stop line's `<the one stderr line, whose text is fixed>` becomes `it exited <5: its undo failed on its own write, so §6.4 restores the backlog from the copy taken before the edit | 2, or with a result this run cannot read, so the backlog is left as it is>`;
- the sentence beginning `Whether the backlog is restored from its copy turns on that line` (DV), or `**What becomes of the backlog turns on that line` (DC), becomes DW's bolded sentence above, its last clause in DC reading `for you to compare`.

**The other sites that list `edit`'s exits**, each found by subject and re-counted (*The sweep*, batch 1's first row):
- DV:46 `its backlog edit exiting 2` and DV:846 `an \`edit\` exiting 2` each become `… exiting 5 or 2`;
- DV:404 (the read's record), DV:834 (the walk's record) and DV:1064 (the move), `**2, or anything it cannot read**`, each become `**5, 2, or anything it cannot read**` (3 at base → 0);
- DC:50 `its edit exiting 2, 3 or 4` becomes `its edit exiting 5, 2, 3 or 4`;
- DC:1857's `the backlog left or restored as Phase 8 step 5 says of that line` becomes `the backlog left or restored as Phase 8 step 5 says of that exit`.

**The three invariants** (DW:527, DV:1250, DC:2037). `NEVER restore the backlog after \`edit\` exited 2 on any line but the one §6.4 quotes` becomes `NEVER restore the backlog after \`edit\` exited anything but 5, save after an exit 0 that §6.4 step 4 names`.

**BKR:15.** `It also holds \`finish-and-handoff.md\` §6.4's quote of the one stderr line that has a caller restore the backlog, byte for byte, so that line and the script's text change together;` becomes `It also holds \`finish-and-handoff.md\` §6.4 to \`edit\`'s exit 5, the one exit on which a caller restores the backlog after a failed write, and to no copy of that exit's stderr text;`.

#### F2 — the base (Tasks 1.3, 1.5, 1.6, 1.7)

**BR §4's fetch** (F2-D1), a new paragraph after BR:95's sentence, which stays. The Bash tool's timeout is 65000 ms. The origin test is `git -C '<top>' remote`, a printed line exactly `origin`. The two `-c` settings keep git's automatic maintenance from running inside the 60-second cap and making a fetch that succeeded read as failed; they are a builder's detail of MD1 (ruling 5), named in batch 1's pull request:
```bash
GIT_TERMINAL_PROMPT=0 python3 '<plugin root>/scripts/bounded.py' 60 git -c gc.auto=0 -c maintenance.auto=false -C '<top>' fetch --quiet --no-tags --no-recurse-submodules origin >/dev/null 2>&1; printf 'fetch exit %s\n' "$?"
```

**The consent's fetch clause**, one of three, once per run:
- `The base: origin was fetched just now.`
- `The base: the fetch of origin failed (exit <n>), so the refs are as last fetched.` — `<n>` the printed exit, `124` being the 60-second cap.
- `The base: this repository has no origin, so nothing was fetched.`

**`base.why`'s words**, in the consent, the report and FH §6.2's adopt question:
- `merge-base` → `no merge base of this branch with <base> can be read — a shallow clone, an orphan branch, or a merge base's backlog unreadable`;
- `backlog` → `<base>'s own backlog could not be read`;
- `git` → `git failed, or ran out of time, reading <base>`.

**`base.dropped`'s line**, at the consent and in the report: `The base: your local <base> holds commits origin/<base> once held and holds no longer — origin/<base> was force-pushed without them — so it was not read as a base.`

**The pass-over reasons** for `--next` and `--batch`:
- presumed (F2-D2, the design's words): `<base> holds <id> at <status>, later in the lifecycle than this branch's <status>, and no merge base can be read here — a shallow clone, an orphan branch, or an unreadable backlog — so the run takes it that <base> moved it.`
- local-only (F2-D3, the design's words): `<id> was moved on your local <base> alone, which origin/<base> does not hold: if that move is wanted, push <base>; if not, reset <base> to origin/<base> — git -C '<top>' branch -f <base> origin/<base>, from a branch other than <base> — and run again.`

**`<RUN>_BASE_UNREADABLE`** (MD2, the design's words), `<command>` being `docs-write`, `docs-verify` or `docs-capture`:
`<RUN>_BASE_UNREADABLE: <base>'s backlog <could not be read | could not be read: git failed, or the read ran out of time> — mend it, or name the unit: /<command> <unit-id>.` The first alternative is `why: backlog`, the second `why: git`.

**`DOCS_WRITE_BASE_MOVED`'s two new forms** (`<where HEAD stands>` takes DW:133-136's three cases):
- presumed: `DOCS_WRITE_BASE_MOVED: <base> holds <id> at <status>, later in the lifecycle than the <missing | captured> the backlog here holds, and no merge base of <where HEAD stands> with <base> can be read — a shallow clone, an orphan branch, or an unreadable backlog — so the run takes it that <base> moved it. Merge <base> into <where HEAD stands>, which gives the read a merge base; or, in a shallow clone, deepen it — git -C '<top>' fetch --unshallow origin — and run /docs-write <id> again. Where this branch set the unit back by hand, the same merge carries this branch's own status and lets the read tell.`
- local-only: `DOCS_WRITE_BASE_MOVED: <id> was moved on your local <base> alone, which origin/<base> does not hold, after <where HEAD stands> left it, and the backlog here still holds it as <missing | captured> — if that move is wanted, push <base>; if not, reset <base> to origin/<base> — git -C '<top>' branch -f <base> origin/<base>, from a branch other than <base> — and run /docs-write <id> again.`

`DOCS_VERIFY_BASE_MOVED` and `DOCS_CAPTURE_BASE_MOVED` take both forms as namesakes:
- the prefix and `/docs-write` become the command's own;
- `<missing | captured>` becomes `drafted` (DV) or `missing` (DC).

**DV Phase 1 test 1's missing clause** (DV:154), which makes no fetch:
- `the default branch moved it after this branch left it` becomes `the default branch, as last fetched, moved it after this branch left it`;
- a new alternative, where `presumed` names a base for `<id>`: `the default branch, as last fetched, holds it at <status>, later than missing, and no merge base of this branch with it can be read, so the run takes it that <base> moved it — merge <base> into this branch, or run /docs-verify on a branch cut from <base>`.

**FH:161** (F2-D4, the design's words). `as last fetched, for nothing here fetches` becomes `as this run fetched it, or, where its fetch failed, as last fetched`, and the paragraph's later `as last fetched` takes the same words. **FH:151** gains, after the sentence ending ``and `unfinished/` is `<top>/.dev-workflows/unfinished/`.``, the sentence: `A backlog run also fetches \`origin\` once, capped, after \`<base>\` is resolved and before its base read, as \`backlog-run.md\` §4 says; the name is resolved before that fetch.`

**BRUN:5.** In the list `the capped fetches, \`gh\` calls and clone-identity lines of …`, after `` `dev-workflows:code-handoff`, `` insert `` `docs-workflows:docs-iteration/backlog-run` §4, ``, cited as `docs-workflows:docs-audit/evidence-contract` is elsewhere.

#### F3 — the records read (Tasks 1.4, 1.5, 1.6, 1.7)

**The consent's records clauses** (`/docs-capture`; `/docs-write` for a `missing` how-to or tutorial):
- `<n> ref(s) were not read for records — past the read's cap of 2,000 or its time budget — so whether they hold a record of a unit here is unknown.`
- `<n> ref(s) whose names this run does not print hold a record of <id>[, <k> of them with commits this branch lacks].`
- `Another worktree of this repository, at <path>, holds a record of <id> not committed there, or on a detached HEAD: an interactive capture of it may be in flight there.`
- `Git could not answer in time for the worktree at <path>, so whether it holds a record of <id> is unknown.`
- `<n> worktree(s) whose paths this run does not print were not read for records.`
- `worktrees_unknown: "git"`: `This git cannot list worktrees with -z, so whether another worktree holds a record of <id> is unknown.`
- `worktrees_unknown: "budget"`: `The read ran out of time before it listed this repository's other worktrees, so whether one holds a record of <id> is unknown.`
- (F3-D4) `A capture made on another machine is seen here only once its branch is pushed and fetched; <this run fetched origin | this run's fetch of origin failed, so a capture pushed since the last fetch is not seen | this repository has no origin>.[ This clone fetches one branch, so a record on any other branch is not seen.]` The bracket prints where `git -C '<top>' config --get-all remote.origin.fetch` prints no line holding `*`.

**The pass-over reasons** (`--next`; `--batch` takes no how-to or tutorial):
- `<n> ref(s) whose names this run does not print hold a record of <id> with commits this branch lacks: a capture of it may be in flight there.`
- `Another worktree of this repository, at <path>, holds a record of <id>: a capture of it may be in flight there.`

**FH §6.5's decline line** (F3-D4, the design's words), printed only where `/docs-workflows:docs-capture` made an interactive capture's `record` commit — after *Stop*, or after a unit-level end (DC:1276, :1862) — never on a `/docs-verify` run's `record` commit; above the array, and before §6.5's own `<k> commit(s)` line:
`If you decline, this capture in flight stays on this machine: /docs-capture and /docs-write --next on any other machine cannot see it, and may capture this unit again or draft its page from the code.`

#### F4 and F5 — navigation (Tasks 2.3, 2.4)

- **A code form** (F4-D1, the design's words): `navigation is kept in <path>, which is code this run does not edit — add the page's entry there by hand.`
- **A target, at the consent:** `<path> — a navigation file <by its generator's convention | the profile's documentation_paths names> — gains the page's entry beside <the sibling path nav-test printed>.`
- **A file that is no target**, at the consent, by `nav-test`'s `failed`:
  `<path> is no placement target: it <is a symbolic link, no regular file, above 256 KiB, or outside the repository | is a file a build or a host reads as its configuration | is not YAML, JSON, TOML or Markdown | holds no entry for a page beside the new one | lies outside the content root's internal/ tree, and the unit is internal>.`
  The alternatives are `place`, `executed`, `form`, `sibling` and `visibility`, in that order.
- **None:** `No placement target: no nav: config, no navigation file the profile's documentation_paths names passes, and none stands at <each table path looked for> — the repository's own navigation decides.`
- **F4-D4's refused write**, in the report, by `nav-added`'s `reason`:
  `<path>: the writer's change is not one added entry — <it is a symbolic link or no regular file | a line of the file changed | more than one run of lines was added | more than 20 lines were added | the added lines hold no reference to the page | an added line is not a YAML list item, or holds a tag, an anchor or an alias> — and the file is restored.`
  The alternatives are `link`, `changed`, `runs`, `long`, `reference` and `yaml`.
- **PS:140** (F5-D2, the design's words): `Only the commit scan reads it … Nothing else reads it: it does not say where pages are written, it is not a space, and no writer places a file by it` becomes `Two consumers read it. The commit scan …`, the commit scan's sentence as it stands, then: `And \`/docs-workflows:docs-write\` tries each file it names as a navigation file that gains a drafted page's entry, where no \`nav:\` config does and the file passes that command's tests (its Phase 2 step 3). It does not say where pages are written, it is not a space, and no writer places a page by it.`
- **F5-D3's report line:** `Evidence left out: <path> lies under <the content root <root> | the documentation_paths entry <entry>>, and the documentation is no evidence of itself.`
- **UB:40** (F4, the design's words): `each is an existing page or navigation config` becomes `each is an existing page, navigation config or navigation file`.

#### F6 — the release page (Tasks 3.1 to 3.7)

*Re-anchored 2026-12-10 at `9170806c1` (batch 3's head note). The lines marked* new *are the controller's rulings on batch 3's pre-flight or on the amendment's review, each naming which; every other line stands as revision 3 wrote it, its citation re-anchored, save where it names the amendment review or its re-review.*

**The run's lines** (DW):
- **The pass-over reason** (F6-D1, the design's words): `nothing on the specs default branch to draft from: <each draft file, <absent there | holding no <version> heading | holding <version> with no draft under it> | no draft file: its surface's evidence names none>`
- `DOCS_WRITE_RELEASE_SOURCE: <id> has nothing on the specs default branch to draft from — <each draft file, <absent there | holding no <version> heading | holding <version> with no draft under it> | no draft file: its surface's evidence names none>. A version's page is drafted from the drafts the default branch holds.`

  (Both amended 2026-12-11, Task 3.4, carry 1, from `<each draft file, absent there or holding no <version> heading>`: a version some drafts file holds, whose every section counts 0 in `release-drafts --title`'s print — every draft under it superseded, or none filed there — is nothing to draft from, as a version no file holds is, so each file holding it is named `holding <version> with no draft under it`; and a `release` unit whose evidence gives no artifact entry has nothing to draft from either, named by the last alternative before any call, since `release-drafts` takes one `--path` at least and its exit 2 would stop the run with `DOCS_WRITE_RELEASE_READ`.)
- `DOCS_WRITE_RELEASE_VERSION: <id>'s surface title is not a release version heading — set it to the heading its drafts are filed under, such as 1.24.0.`
  (Amended 2026-12-11, Task 3.4's review, M6: it also refuses a title of `Unreleased`, in any ASCII case — in the `version` class, but the heading `release-drafts` sets aside, never a version — at unit test 9's first step, before any call; else `--title Unreleased` would print `title_index` `null` and `DOCS_WRITE_RELEASE_SOURCE` would say each file holds no `Unreleased` heading where one does.)
  (Amended 2026-12-11 again, on Task 3.9's concern 2: the shipped line, DW:171, carries the `# Unreleased` cure Task 3.8's fix round 1 added, on its review's I1, the controller's C1, since the remedy above names no cure for a title of `Unreleased`, whose drafts are filed under no version heading — and reads `DOCS_WRITE_RELEASE_VERSION: <id>'s surface title is not a release version heading — where its drafts are filed under a version heading, set the title to that heading, such as 1.24.0; where they are filed under # Unreleased alone, an earlier /docs-workflows:docs-audit minted the surface: run /docs-workflows:docs-audit --refresh, which mints none for # Unreleased, and, where it marks <id> [surface-removed], remove <id> from the backlog by hand.`)
- `DOCS_WRITE_RELEASE_SHAPE: <id>'s drafts at <path> are outside release-notes' outline at line <n> (<reason>) — correct that file in the specs repository, and run again.` Its second form, for `refused: file` (R13): `DOCS_WRITE_RELEASE_SHAPE: <id>'s drafts at <path> cannot be read at the specs default branch (<reason>): each drafts file must be a regular UTF-8 file of at most 1 MiB holding no control character but tab, line feed and a carriage return before a line feed, and the drafts files the unit names at most 16 MiB together — correct that file, or for `too-large-total` the unit's drafts files, in the specs repository, and run again.` (Task 3.1's review: `control` and `too-large-total` name a regular UTF-8 file of at most 1 MiB, so the form names every reason's rule. Amended 2026-12-12, on the scoped re-review of the final fix wave, N-C: a carriage return not before a line feed is `control`, so the form names a carriage return before a line feed.) **At unit test 9 the unit is then not actionable**: a `<unit-id>` run stops with this line, and `--next` and `--batch` pass the unit over with the same words as its reason. At Phase 5 the body call reads the same files at the held commit, and any exit but 0 there is a unit-level end with the body call's own line (below), never this one (the amendment re-review's concern 3).
- **New: `DOCS_WRITE_RELEASE_READ`** (unit test 9, Task 3.4; the amendment review's I1), for a `mkdir` of `<scratch>/<unit id>` that failed, and for `release-drafts --title` exiting anything but 0 or 3, exiting 3 with a print that is not one JSON object holding `refused` as `outline` or `file` with that form's fields, or exiting 0 with a print that is not one JSON object holding `title_index` (the re-review's N1); a stop under every selector, its alternatives naming the exit alone, never stderr:
  `DOCS_WRITE_RELEASE_READ: <id>'s drafts could not be read at the specs default branch — <the run's scratch directory for <id> could not be made | the backlog-lines.py release-drafts call exited <n> | backlog-lines.py release-drafts printed no JSON object this run reads> — so the run cannot tell which versions those drafts are filed under. No page, navigation entry or backlog change was written; run /docs-write again, and, where it stops here again, write this version's page by hand.`
  (Amended 2026-12-11, Task 3.4, from `printed no JSON object`: the alternative also names an exit 3 or 0 whose print is one JSON object of another form, which `printed no JSON object` misstated; and `/docs-write` takes it too where no exit printed at all, as where the Bash tool's timeout ended the call.) (Amended again 2026-12-11, Task 3.4's review, M5, from `backlog-lines.py release-drafts exited <n>`: `release-drafts` exits 0, 2 or 3 alone, so an exit it never gives — 1, 126 or 127 among them — is the shell's, which could not open `release-title.json` for the redirect or could not run `python3`, or a signal's, which ended the call (128 and above: Task 3.4's re-review), and the alternative names the call, not the program.)
- **New: `DOCS_WRITE_ARTIFACT`'s release form** (DW:164, Task 3.4; R-D2). Its first alternative, `its evidence entry <k> is not an ard.md under the specifications tree with every folder on its path named in workflows-core:addressing §2's class, the one specs document this run reads: correct the entry, rename the folder into that class, or write the page by hand`, becomes:
  `its evidence entry <k> is not <an ard.md | a release-notes.md> under the specifications tree with every folder on its path named in workflows-core:addressing §2's class, which is what this run reads of the specs repository <for any unit but a release one | for a release unit>: correct the entry, rename the folder into that class, or write the page by hand`
  — `a release-notes.md` and `for a release unit` for a unit whose surface is of kind `release`, the others otherwise. The line's other alternatives stand. The same alternative refuses a `release` unit's entry that `backlog-run.md` §5 step 2 sorts as a code entry (the amendment review's M3). **Its lead-in** (M4), `its step 3, and Phase 4 step 1 where \`<default-ref>\` does not resolve:`, becomes `its step 3; and, where \`<default-ref>\` does not resolve, Phase 4 step 1, and unit test 9 for a \`release\` unit:` — a stop, as BR §8 says.
  **New** (amended 2026-12-11, Task 3.4's review, I2, by the controller's ruling): after `$SPECS_PATH is unset or empty: set it to the specs checkout`, the line gains the alternative `$SPECS_PATH is not an absolute path, or holds a control or bidirectional character: set it to the specs checkout's absolute path, free of both` (its wording amended 2026-12-11 by Task 3.4's re-review, concern 2: a value holding a control or bidirectional character fails `abs-path` too, so the alternative names both causes), for a `release` unit, whose *Sources* step 3 holds `"$SPECS_PATH"` to `abs-path` by BR §3's class test once it finds it set and not empty — `release-drafts` takes `--specs` in that class alone, and a relative value, which passes `git -C "$SPECS_PATH" rev-parse --is-inside-work-tree`, would otherwise stop the run with `DOCS_WRITE_RELEASE_READ`, a false cause; a refusal, as each other alternative of the environment's is, so `--next` and `--batch` pass the unit over. And (the same review's M3): a `default_ref` the start JSON did not give is §5 step 3's own refusal, printing `the specs default branch did not resolve`; the stop the lead-in names is where a given `default_ref`'s resolution to a commit fails (BR §8), at Phase 4 step 1 and at unit test 9's step 3 for a `release` unit.
- **A file the commit lacks, where the working tree holds it**: BR §8's release form (below, *The references*), which DW prints at unit test 9 (Task 3.4; the amendment review's M5).
- **The consent, for a release unit**, beyond any unit's:
  `Drafts read at the specs default branch: <each file>. <Each absent or lacking file: <path> — <absent there | holds no <version> heading>>: its drafts are left out of this page, and no command re-drafts a drafted page. Sections: Breaking changes <n>, Feature updates <n>, Fixes <n>.[ Drafted twice: <each key> — both drafts are on the page; settle it in the drafts.]`
- **The frontmatter** (F6-D5 step 5), in this order:
  - `title: "<version>"`;
  - `description: "What changed in <version>."`;
  - `type`, `audience` and `visibility` from the unit;
  - `evidence:`, one `{kind: artifact, path: <path>, ref: <held commit>}` per file read;
  - `review_by`;
  - `published: <today>` and `meta:` with `  content-type: release-notes`, each only by the convention read;
  - `order: <n>` only under `--order`.

  Each value is written as UB §3.3 step 2 writes one.
- **New: the body call's print differing** (Phase 5, Task 3.5; R-D5, R11), a unit-level end, in the report's *Units* line for the unit:
  `<id>: backlog-lines.py release-drafts, writing the page's body, <printed <each of files, lacking files, section counts and twice-drafted keys that differs> other than the consent showed | exited <n>, or printed no JSON object> — so the unit ends before its page is written; run /docs-write <id> again.`

  (Amended 2026-12-11, Task 3.5, from `exited <n>, or printed no JSON object`, to `its call exited <n> | printed no JSON object this run reads`, its first form `exited <n> | printed no JSON object this run reads` corrected the same day by Task 3.5's fix round 1, on its review's Minor 4. `release-drafts` exits 0, 2 or 3 alone, so an exit it never gives — 1, 126 or 127 among them — is the shell's, which could not open `release-body.json` for the redirect or could not run `python3`, or a signal's, which ended the call (128 and above): the alternative names the call, not the program, as Task 3.4's review, Minor 5, found for `DOCS_WRITE_RELEASE_READ`. And `printed no JSON object` misstated an exit 0 whose print is one JSON object of another form, and named nothing for a call that printed no exit, as where the Bash tool's timeout ended it, as Task 3.4 found for that line. `its call exited <n>` names any exit but 0; the other, an exit 0 whose print is not the object, or no exit.)
- **New: the held print no longer reading** (Phase 5, Task 3.5; added by Task 3.5, and given its *Exact copy* entry by its fix round 1, on its review's Minor 2), a unit-level end, in the report's *Units* line for the unit, where Phase 5's reader of the body call's print exits 4 — `release-title.json`, which no step of the run writes after Phase 1's call, no longer reading as Phase 1's program read it, so nothing says what the consent showed:
  `<id>: <scratch>/<unit id>/release-title.json, the drafts' print the consent showed, no longer reads as Phase 1 read it — something other than this run writes in its temporary directory; start a new session, and run /docs-write <id> again.`
  (Dated 2026-12-11, Task 3.5's fix round 1: the case had no route — an exit 4 implies the held print changed since Phase 1, and the body call's line, whose subject is `release-drafts`, would misname it — so DW:26 lists it among the unit-level ends, after the insertion *DW's executed prose* gives DW:26 (below).)
- **New: `release-page`'s ends** (Phase 5, Task 3.5; R-D5, R12), each a unit-level end, in the report's *Units* line for the unit:
  `<id>'s release page: backlog-lines.py release-page <refused to write it (<word>): <reason> — so the unit ends, and no page or directory was written | gave no answer (<exit <n> | no JSON object printed>) — so the unit ends, and §6.4 takes whatever stands at <page path> as a created path>.`

  (Amended 2026-12-11, Task 3.5, carrying Task 3.2's report, concern 4, and its review, M7: the no-answer alternative becomes `gave no answer (<exit <n> | no JSON object this run reads>) — so the unit ends, §6.4 takes whatever stands at <page path> as a created path, and any directory it made on the path to <page dir>, <page dir> itself included, may be left standing`. An exit 2 after a `mkdir` can leave a directory the program made, which §6.4 neither moves nor names, and `backlog-lines.py`'s caller rule says so ("a directory it made on that path may stand"); and `no JSON object printed` misstated an exit 0 or 3 whose print is one JSON object of another form, as above. `exit <n>` names an exit but 0 and 3; the other, an exit 0 or 3 whose print is not the object, or no exit.)
  `<reason>`, by the `refused` word:
  - `exists`: `something now stands at <page path>, which named no file at the consent`;
  - `hash`: `the body file is not the one release-drafts wrote, by its hash`;
  - `marker`: `this plugin's evidence-contract reference gives no page-level marker in the words the program reads — the plugin's files are out of step; update the plugin`;
  - `unit`: `<id> is not one entry of the backlog the program read, or the surface it names is not one release surface there` (amended 2026-12-11, Task 3.2's review, I1: the program refuses `unit` unless the entry names exactly one surface whose `kind` is `release`, and only then holds `--version` to that surface's title);
  - `version`: `the version is not, whole, <id>'s surface title as the backlog holds it`;
  - `place`: `<page path> lies through a symbolic link, or outside its content root, on the path the program would make`; (amended 2026-12-11, Task 3.5, carrying Task 3.2's report, worded by class: `<page path> cannot be written there safely: on its path below the repository, a directory is a symbolic link or no directory, or changed while the program made its way to it, or its content root, or a directory on that root's path, does not exist — or, the unit being internal, the page lies outside that root's internal/ tree` — the program also refuses `place` for a file standing where a directory belongs, a directory swapped or found not empty after its `mkdir`, a content root that does not exist, and an internal unit's page outside `<root>/internal/` (R28), none of which the first wording named);
  - `order`: `an order was asked for a page whose directory is not <content root>/whats-new/v<major>`;
  - `encoding`: `a value it was given to write into the page is not UTF-8 text` (R-E1; the amendment review's M6).
- **New: the release page test's line** (Phases 5 to 9, Task 3.5; R-D5), a unit-level end, printed only where DW's *The page's own test* passed first — a failure of that test prints that test's own line (DW:377):
  `<page path>: the release page is not, byte for byte, what backlog-lines.py release-page wrote — <its sha256 differs from the one release-page printed | the page test gave no answer> — after <the release brief's dispatch | the style check | the builds | Phase 9's test of the page> — so the unit ends, and no later step reads the page.`

  (Amended 2026-12-11, Task 3.5: `after <release-page's write | the release brief's dispatch | the style check | the builds | Phase 9's test of the page>`, and DW's *The page's own test* line gains the same first alternative. `release-page`'s write is a write that reaches the page before a later read of it, which DW's *The page's own test* says that test follows; where the page has no placement target, no dispatch follows the write, and R12's first site would be after the style check, which has read the page by then — through a link, where a directory on its path was renamed and a link put in its place after the program opened it, the case Task 3.2's review left to "the caller's page test". So the release tests run once `release-page` has written the page too, before anything reads it, each placement target's test only at the sites after the release brief's dispatch, which takes the copies it compares with.)
- **New: *The page's own test*'s line** (DW, batch 2's; given its *Exact copy* entry 2026-12-11 by Task 3.5's fix round 1, on its review's third out-of-scope point), a unit-level end, which the report names in place of the refused-write line:
  `<page path>: <a symbolic link stands at the page's path or on it, at <the link> | no regular file stands at the page's path — <a directory | a FIFO | a socket, a device or another kind of file | nothing>> after <release-page's write | the writing agents' dispatch | the style check | the builds | your fix | Phase 9's test of the page> — so the unit ends, and no later step reads the page.`
  (Dated 2026-12-11, Task 3.5 and its fix round 1: `release-page's write` is the release tests' first site (the release page test's note above); and `Phase 9's test of the page` is new for every unit — where Phase 9 step 1's own tests find a link or no regular file, the unit ended with no line saying after what, and DW's Phase 9 step 1 now names it by this line.)
- **New: a `captured` `release` unit** (unit test 7, Task 3.5's fix round 1, on its review's second out-of-scope point), a refusal — a `<unit-id>` run stops, and `--next` passes it over with the same words — made at test 7 before any of a `captured` unit's steps, since test 1 runs before test 4 resolves the surface and so cannot know the unit's kind:
  `DOCS_WRITE_WALKTHROUGH: <id> is captured, and it is a release unit, which /docs-workflows:docs-capture never captures — its status is a hand edit: set it to missing in the backlog, and run /docs-write <id> again.`
  (Dated 2026-12-11: `/docs-workflows:docs-capture` refuses a `release` unit (`DOCS_CAPTURE_RELEASE_UNIT`), so a `captured` one comes only from a hand-edited backlog; drafted, its consent's fitness question would name images that the release page, a program's, never references. `--batch` never meets it, its candidates being `missing` alone.)
- **Phase 6's question**, nothing recommended (the design's array):
  ```
  choices: ["Keep the drafts' words and go on", "Cancel"]
  ```
  Its text names each violation and says: `A release page's body is its drafts' words, so a fix belongs in the drafts, in the specs repository, then a new run.` **New** (R-D8): *Cancel* takes *Units and their ends*' *Cancel* after Phase 3 (DW:26) — §6.4 for the unit, then the stop route — and the report's stop reads: `Cancelled at the style check: <id> is not drafted, and §6.4 has undone its unit as the Units section says — correct its drafts in the specs repository, then run /docs-write <id> again.`
- **Phase 7's content failure**, a unit-level end with no fixer: `<id>'s release page fails the build: <the failure> — the page is its drafts' bytes, so fix the drafts in the specs repository, and run /docs-write <id> again.`
  (Amended 2026-12-11, Task 3.7's fix round 1, by the controller's ruling on its review's out-of-scope point: the line names a second cure, for a build that requires a frontmatter field the page does not carry, which a fix to the drafts cannot mend — the design's *What the narrower frontmatter costs* (:721) and the `/docs-write` page's Limits: `<id>'s release page fails the build: <the failure> — the page is its drafts' bytes and its frontmatter a program's: where the failure lies in a draft, fix the drafts in the specs repository, and run /docs-write <id> again; where it lies elsewhere — a frontmatter field the build requires that the page does not carry, or an entry the run added — write this version's page by hand.` DW names both cures and chooses neither, the build's own words, which `<the failure>` quotes, saying which one a failure takes.) (Its second cure widened 2026-12-11 by the controller's ruling on Task 3.7's re-review, N1: an entry the run added can fail the build too, and neither drafts fix covers it.)
- **Phase 8, the report's review section:** `No review: a release page's body is its drafts' bytes, held byte for byte, and its frontmatter a program's; each navigation entry's label is unreviewed.`
- **New: the report's per-unit artifact line** (DW:542, Task 3.5; R-D3). Its `<how it was read> being <the specs commit it was read at | the Specs: line Phase 4 printed | resolves nowhere>` becomes `<how it was read> being <the specs commit it was read at | the Specs: line Phase 4 printed | resolves nowhere>, or, for a release unit's drafts file, <read by release-drafts at <the held commit>[, holding no <version> heading there] | the Specs: line Phase 1 printed | resolves nowhere>`.
- **New: the report's `Hub:` line** (Task 3.5; R-E2, its condition and words the amendment review's I4), under a release unit that committed, whose page's directory `<page dir>` is `<content root>/whats-new/v<major>`, none of whose placement targets is `<page dir>/index.md`, and where `<page dir>/index.md` is a regular file and no link (`test -f` succeeding, `test -L` failing) once the unit has committed:
  `Hub: no command edits <page dir>/index.md, the major's page, so this run added no link to <page path> there — where it lists its major's versions, add this one's link by hand, newest first.`

**DW's executed prose** (Tasks 3.4 and 3.5):
- **New: DW:26**, *Units and their ends* (Task 3.5; R-D8). After `and the page's own test (Phase 5);` insert: ` for a release unit, \`release-drafts\`' body call printing other than Phase 1's print or exiting other than 0, \`release-page\` refusing the page or giving no answer, the release page test, and a build's content failure, which takes no fixer (Phases 5 and 7);`
- **New: DW:73**, the model routing's classification (Task 3.5; R-D7): `written from evidence the run reads and gated by an Opus review, its blast radius` becomes `written from evidence the run reads and gated by an Opus review — save a release unit's page, which a program writes from its drafts' bytes and no review reads — its blast radius`. **DW:78**, the record's `reason`: `"one page per unit, written from read evidence and gated by an Opus review; nothing merges"` becomes `"one page per unit, written from read evidence and gated by an Opus review, a release page by a program and unreviewed; nothing merges"`.
- **New: Phase 5 step 4** (DW:393, Task 3.5; R-D8): `then \`status: DONE\` with the page written goes on` becomes `then \`status: DONE\` with the page written — under a release brief, with each placement target's entry added, and neither the page nor anything else written — goes on` (its wording the amendment review's M7).
- **New: *What permits the unit's move*** (DW:472-478, Task 3.5; the amendment review's I3). After `- a review that stayed blocked, each of whose BLOCKERs was answered by *Manual fix notes* applied or by *Override*, its rationale recorded;` insert `- for a \`release\` unit, which no review reads: its page passing the release tests at each of their sites before Phase 9's;`. The build bullet after it stands for a release unit too, so DW:652's invariant, `NEVER move a unit without one of Phase 8's permitting outcomes and a passing or not-applicable build`, stays true unedited.
- **New: DW:14** (Task 3.5; I5): `has \`doc-writer\` write it, holds it to the style, build and review gates, and commits` becomes `has \`doc-writer\` write it, holds it to the style, build and review gates — a \`release\` unit's page a program writes from its drafts' bytes, and no review reads (Phases 5 and 8) — and commits`. The review's insertion, with the comma before `and commits` dropped so the dash pair closes the clause.
- **New: DW:24** (Task 3.4; I5): `\`ARTIFACT_PATH\`, \`OBJECT_ID\`` becomes `\`ARTIFACT_PATH\` and its release form, \`VERSION\`, \`OBJECT_ID\``.
- **New: DW:89** (Task 3.5; I5, worded by the re-review's N10), two replacements, each exact once in DW: `` `doc-writer` the implementation model — `` becomes `` `doc-writer` the implementation model, a release brief's placement write included — ``, the "since" clause after it left as it stands; and `` `doc-reviewer` its Opus pin — named `` becomes `` `doc-reviewer` its Opus pin where one is dispatched, as none is for a release unit — named ``.
- **New: DW:516**, the report's classification line (Task 3.5; I5): `doc-reviewer at its Opus pin, unless run_flags.enforced_model is set — §10)` becomes `doc-reviewer at its Opus pin, unless run_flags.enforced_model is set — §10; for a release unit, doc-writer only where its page has a placement target, placing the page's entry alone, and no doc-reviewer)` (the re-review's N4).
- **New: DW:596**, the feedback brief's `Review verdict:` (Task 3.5; I5): `| stayed blocked — <its answer> | N/A — never reached]` becomes `| stayed blocked — <its answer> | none — a release page takes no review | N/A — never reached]`.
- **New: DW:573**, the report's *Next step* (Task 3.5; the re-review's out-of-scope sites, which batch 3 owns; F6-D7): `run /docs-verify <unit-id> for each page drafted, whatever its audience;` becomes `run /docs-verify <unit-id> for each page drafted, whatever its audience, save a release unit's, which /docs-verify refuses: verify that page by hand, as the documentation route's step 6 says, and move its unit to verified by hand;` — DV:158's words.
- **New: DW:610**, Phase 13's follow-ups (Task 3.5; the same): `running \`/docs-verify <unit-id>\` for each page drafted, whatever its audience;` becomes `running \`/docs-verify <unit-id>\` for each page drafted, whatever its audience, save a release unit's, which \`/docs-verify\` refuses: verifying that page by hand, as the documentation route's step 6 says, and moving its unit to verified by hand;`.
- **DW:209** (the consent's batch sentence): `For a batch, that each unit takes one Opus write and one Opus review.` becomes `For a batch, that each unit takes one Opus write and one Opus review, save a release unit, whose page a program writes, which takes one Opus placement write where it has a placement target, and no review.`
- **DW:3, the command's `description`** (R-D7): `from the unit's evidence: the code repositories it names, read at their default branch, an ARD on the specs default branch, and a captured unit's walkthrough` becomes `from the unit's evidence: its code repositories, at their default branch, an ARD or a release's drafts on the specs default branch, and a captured unit's walkthrough`, and `runs the build and an Opus review` becomes `runs the build and an Opus review (none for a release page)`. Measured with `validate-catalog.py`'s own `frontmatter_description`: 564 → 598, under its `ENTRY_DESC_WARN` of 600 (`b3am/bin/desc.py`, which imports it).

**The references and the agents** (Task 3.3, unless named):
- **BKR:19**, four edits:
  - its opening, `A backlog run reads one kind of specs document — an \`ard.md\` under \`$SPECS_PATH\`'s \`specifications/\` tree, at \`<default-ref>\` alone —`, becomes `A backlog run reads two kinds of specs document — an \`ard.md\` under \`$SPECS_PATH\`'s \`specifications/\` tree, and, for a \`release\` unit alone, a \`release-notes.md\` there, each at \`<default-ref>\` alone —`;
  - `The set is the one file \`/docs-workflows:docs-audit\`'s \`decision\` kind enumerates.` becomes `The set is the one file \`/docs-workflows:docs-audit\`'s \`decision\` kind enumerates and, for a \`release\` unit, the drafts files its \`release\` kind groups by version.`;
  - `and reads an admitted one by \`git -C "$SPECS_PATH" show '<commit>:./<path>'\`,` becomes `and reads an admitted \`ard.md\` by \`git -C "$SPECS_PATH" show '<commit>:./<path>'\`, and a \`release\` unit's drafts by \`backlog-lines.py release-drafts\` alone, which never passes their text through the orchestrator,`;
  - its last sentence stands, now naming the set of two.
- **BR §8** (:178-182): it resolves `<default-ref>`'s commit and names a copy only the working tree holds, for both kinds; an `ard.md` is read by `git show` as today, and **a `release-notes.md` is read by `release-drafts` alone**, never by `git show` into the orchestrator. **It holds both `Specs:` forms** (Task 3.3; the amendment review's M5): the `ard.md` line at :182 as it stands, and, for a `release-notes.md`, `Specs: <path> is in the specs working tree alone, not on the default branch, so its drafts are left out of this page.`; `/docs-write` prints the one its unit's kind takes, and writes no line of its own.
- **RAT:763**, whole: `**A backlog run reads two kinds of specs document.** So no scan reads, switches or pulls the specs checkout, and no other specs document reaches a page. The second kind, a \`release\` unit's \`release-notes.md\`, is read at the specs default branch by \`backlog-lines.py release-drafts\` alone, never into the orchestrator, and \`workflows-core:phase-handoff\`'s row for that file names \`/docs-write\` among the readers that do not read the working copy (the DOC-D-G1 to-fix design, F6-D1).` The old reason, that reading the file would add a third reader and so a `release` unit is refused, leaves with the refusal.
- **FH:219** (Task 3.5): `each unit's verdict` becomes `each unit's verdict, or, for a release page, that no review ran (\`/docs-workflows:docs-write\` Phase 8)`.
- **The D17 and D20 sentence** (Task 3.5), in the three command sites alone — AUD:97, `commands/docs-init.md`:57 and `commands/docs-brand.md`:55, whose set includes "the artefact-writing commands that design plans after them": `passes a high-tier review with no tiering by unit` becomes `passes a high-tier review with no tiering by unit, save \`/docs-write\`'s release page, whose body is its drafts' bytes, held byte for byte, so no review runs on it`. **The three commands' docs pages are re-read and left**: their sentence's set is the three portal-building commands, which never held `/docs-write`.
- **CM:33's *Feeds* cell** (the design's words): `one per major version, plus its maintenance page` becomes `one per release version, a public one under its major's hub page, plus its maintenance page` ("a public one" the re-review's N5: an internal version's page lies under `internal/`, R28).
- **`ia-planner`:48** (the design's words): `the unit here is the major version's \`explanation\`` becomes `the unit here is the version's \`explanation\`, a public one's page under its major's hub` (N5). The same paragraph's quote of CM's cell, `§2 names *"one per major version, plus its maintenance page"*`, becomes `§2 names *"one per release version, a public one under its major's hub page, plus its maintenance page"*`, so the quote stays CM's words.
- **New: FG:46** (R-D7; "a page beside it, or in the nearest directory above" the amendment review's Nit, reworded by Task 3.3's review, M1, and its re-review, N3), the `release-notes` row's cell: `\`/release-notes\` drafts the note; listed for completeness only` becomes `\`/release-notes\` drafts the note, and \`/docs-write\` sets this value on a release version's *What's new* page where a page of its directory — or, where git tracks none there, of the nearest directory above it, within its content root, that holds one — carries a \`meta:\` block holding \`content-type:\`` (amended 2026-12-11, Task 3.3's review, M1: `release-page`'s convention read takes the page's own directory where git tracks a page there, and the nearest directory above that holds one only where it tracks none, so the Nit's "a page beside it, or in the nearest directory above", which read as either directory, is reworded; FG's sentence on who applies the fields, and the `docs-frontmatter` skill's `meta.content-type` item, which reuse it, change with it; and "within its content root" added by Task 3.3's re-review, N3, since the read never looks above `--root`, R12's "within `--root`").
- **ST:73, whole** (its last clause new, R-E2; "where the placement puts it there" the amendment review's Nit):
  ```
  **"What's new" is fed, not written from scratch.** Its entries come from the `/release-notes` drafts already sitting in `$SPECS_PATH`, which that command writes for its user to paste wherever release notes are published. `/docs-audit` enumerates a `release` surface per release version from those same drafts (`references/docs-audit/coverage-model.md` §2), so a version with no page shows up as a `missing` unit in the backlog, and `/docs-write` drafts that version's page from the drafts the specs default branch holds, their bytes unchanged — under `whats-new/v<MAJOR>/`, where the placement puts it there, which the generated `nav:` then lists (§4); the per-major page is the hub that links them, each link added by hand, since no command edits that page. `references/release-note-types.md` supplies the section split inside each page — breaking changes, feature updates, fixes — because that reference already owns the destination map and the per-destination prose shape. Nothing is re-derived here.
  ```
- **ST §3.10's per-major page** (`docs/whats-new/v<MAJOR>/index.md`): its body after the frontmatter becomes (its second paragraph new, R-E2; "public" in its first two the re-review's N5; no `§` in it, since `/docs-init` writes the stub into the user's repository, where it would point at nothing — the amendment review's M9):
  ```
  One major version's hub. Each public release version in this major has a page of its own here, drafted by `/docs-write` from that version's release-notes drafts, its sections following `references/release-note-types.md`: breaking changes, feature updates, fixes.

  **What belongs here:** links to this major's version pages, newest first, each added by hand when its page is drafted: the generated `nav:` lists every public version page under this section, and no command edits this page.

  **What does not:** the changes themselves, which each version's page carries, and migration tutorials. A breaking change names its remediation in a sentence and links a guide; the guide lives in `guides/`, where it can be found by someone who is not reading release notes.
  ```
- **ST §3.10's hub** (`docs/whats-new/index.md`, :312): `Nothing that has to be edited when a release ships—the per-major pages carry that.` becomes `Nothing that has to be edited when a release ships—each public version's page, under its major's page, carries that.` (N5)

- **New: UB:28**, §2's opening paragraph (Task 3.5; the amendment review's M8): after `` and `claims_file` before a re-review. `` (unique in UB; the re-review's N3, so that the next sentence's "it" keeps its antecedent) insert ` For a \`release\` unit, \`/docs-workflows:docs-write\` composes a release brief (§1, §3.5) only where the page has a placement target, which its \`doc-writer\` dispatch alone names: it dispatches no \`doc-reviewer\`, and adds no reviewer's field.`

**The rules** (Task 3.7):
- **BKR:20:** `a brief without \`answers\` — every \`/docs-write\` dispatch — reads both agents by` becomes `a brief without \`answers\` — every \`/docs-write\` dispatch but a release brief, which reads \`doc-writer\` by §3.5 and dispatches no \`doc-reviewer\` — reads both agents by`.
  (Amended 2026-12-11, Task 3.7's fix round 1, on its review's R6: `and dispatches no \`doc-reviewer\`` becomes `and for which no \`doc-reviewer\` is dispatched` — a brief dispatches nothing; `/docs-workflows:docs-write` dispatches no `doc-reviewer` for a `release` unit. +14.)
- **New: `.claude/rules/release-notes.md`:35** (measured +305): after its last clause, `a change to the \`stage:\` line, the \`at:\` line or the first line's date is a change to \`/ready\` too`, insert `; and §1 names \`/docs-workflows:docs-write\` among the readers of the file's outline and of both comment openings, which \`backlog-lines.py release-drafts\` reads at the specs default branch for a \`release\` unit's page: a change to either is a change to that script too, whose \`--selftest\` reads them from §1`.

**The pages** (Task 3.7):
- **DV:158** (the design's words, to the line's end; R-D9): `its text is that version's /docs-workflows:release-notes drafts, pasted by hand, as the scaffold's What's new section says.` becomes `its page is that version's /docs-workflows:release-notes drafts, which /docs-workflows:docs-write assembles — verify it by hand, as the documentation route's step 6 says, and move its unit to verified by hand.` The line's closing backtick stands.
  (Amended 2026-12-11, on Task 3.9's concern 2: as shipped, at DV:156, the refusal comes first, before test 1, and is scoped by status — a `release` unit at `missing`, `captured` or `drafted`, so that no `moved` call is made for it; one at any other status takes test 1 — by the controller's rulings R1 and R2 on Task 3.7's review (R1 the same refusal first in `/docs-capture`, at every status) and its fix round 1's scoping of R2; and its line reads `DOCS_VERIFY_RELEASE_UNIT: <id> is a What's new page for a release version, which this command does not verify — its page is that version's /docs-workflows:release-notes drafts, which /docs-workflows:docs-write assembles — [draft it with /docs-workflows:docs-write first — or, where a branch not yet merged drafted it, merge that branch — then ]verify it by hand, as the documentation route's step 6 says, and move its unit to verified by hand.`, the bracket for a `missing` or `captured` unit alone (Task 3.7's re-review, N2, fixed at `d7600b551`).)
- **DC:126** (the design's words): `its text is that version's … drafts, pasted by hand` becomes `its page is drafted from that version's /docs-workflows:release-notes drafts by /docs-workflows:docs-write`. Its trailing `, as the scaffold's What's new section says.` stays, since the rewritten ST:73 says so.
- **The `/docs-write` page's diagram:** node `p5`'s label `Phase 5 — Write: doc-writer @Opus, the tree read before and after` becomes `Phase 5 — Write: doc-writer @Opus, the tree read before and after; a release page by program`, and node `p8`'s `Phase 8 — Review: doc-reviewer @Opus, triage, one fix cycle and one re-review` becomes `Phase 8 — Review: doc-reviewer @Opus, triage, one fix cycle and one re-review; none for a release page`. **New** (R-D7): node `p4`'s (:55) `Phase 4 — Ground: read the decision records at the specs default branch; one code scan per repository` becomes `Phase 4 — Ground: read the decision records at the specs default branch; one code scan per repository; neither for a release page`. Each label quoted as it stands.
- **New: the `/docs-write` page's prose** (R-D7):
  - :9: `reviewed by an Opus reviewer (unless \`--enforce-model\` pins another model);` becomes `reviewed by an Opus reviewer (unless \`--enforce-model\` pins another model) — save a release version's *What's new* page, which a program writes from that version's drafts and no reviewer reads;`.
  - :36: `The only specs document the run reads is an \`ard.md\` under the specifications tree, at the specs repository's default branch — never a working-tree copy, and never a scan of that repository.` becomes `The specs documents the run reads are an \`ard.md\` under the specifications tree and, for a release version's *What's new* page, that version's \`release-notes.md\` drafts files, each at the specs repository's default branch — never a working-tree copy, and never a scan of that repository.`
  - :82, the Phase 4 row's second cell, whole (196 characters, under check 6's 200): `Read each decision record at the specs default branch; scan each code repository at its default branch, at most four at a time, the documentation's own files filtered out; a release page, neither.`
  - :86, the Phase 8 row's second cell gains, at its end, ` None for a release version's page.` (141 characters).
- **New: the `/docs-write` page's :105 and :187** (the amendment review's M2):
  - :105, *The style check, the build and the review*: after its last sentence, `…fix notes, defer, override with a rationale, or cancel.`, append ` A release version's *What's new* page takes no fixer pass and no review: its body is its drafts' bytes, so a style violation is asked about, a build that fails on its content ends the unit, and no reviewer reads the page.`
  - :187: `then written, built and reviewed in turn on one branch.` becomes `then written, built and — save a release version's page — reviewed in turn on one branch.`
- **New: the `/docs-write` page's other release sites** (Task 3.7; the re-review's out-of-scope sites, which batch 3 owns), each *Before* exact once at `9170806c1`:
  - :11: `Run [\`/docs-verify\`](docs-verify.md) on each page drafted, whatever its audience: it walks` becomes `Run [\`/docs-verify\`](docs-verify.md) on each page drafted, whatever its audience, save a release version's *What's new* page, which it refuses: it walks`; and `A page it cannot verify, such as an explanation page, which usually holds rationale no walk observes, is yours to verify by hand,` becomes `A page it cannot verify, such as an explanation page, which usually holds rationale no walk observes, or one it refuses, a release version's *What's new* page, is yours to verify by hand, and its unit to move to \`verified\` by hand,`.
  - :58, the diagram's node `p6`: `Phase 6 — Style: docs-style-checker, doc-fixer, one re-run` becomes `Phase 6 — Style: docs-style-checker, doc-fixer, one re-run; for a release page, no fixer and a question`, quoted as it stands.
  - :83, the Phase 5 row's second cell, whole (197 characters): `Write the brief and have \`doc-writer\` draft the page and its entries — a release page by program, its entries alone; refuse any edit outside them, and any navigation change but the one added entry.`
  - :84, the Phase 6 row's second cell, whole (134 characters): `Run the style check over the page, fix its violations once, and re-run it; for a release page, fix nothing and ask about what is left.`
  - :93: `each code repository and decision record the run will read,` becomes `each code repository and decision record the run will read — for a release version's page, each drafts file read at the specs default branch, each left out and why, and its section counts —`.
    (Amended 2026-12-11, Task 3.7's fix round 1, on its review's M5: the *After* ends `each left out and why, its section counts, and each key two drafts name —`, since the consent's release clause names each key drafted twice, DW:280's `Drafted twice:` sentence, a warning the user is asked to act on.)
  - :136, `DOCS_WRITE_SCRATCH` (R-D4): `— for a captured unit whose screenshots are at addresses, or a unit whose scan of the documentation repository itself the run filters, the run's temporary directory` becomes `— for a captured unit whose screenshots are at addresses, a unit whose scan of the documentation repository itself the run filters, or a release version's unit, whose drafts' read it holds, the run's temporary directory`.
  - :181: `drafts the page, style-checks, builds and reviews it, and commits` becomes `drafts the page, style-checks, builds and reviews it — a release version's *What's new* page, which \`--next\` may take too, has nothing scanned, is written from its drafts by a program and is reviewed by nobody — and commits`.
  - after :134's bullet, a bullet of its own (N2): `- \`DOCS_WRITE_RELEASE_READ\` — a release version's drafts could not be read at the specs default branch, or the run's temporary directory for the unit could not be made. \`--next\` and \`--batch\` stop here too, rather than pass the unit over — and on \`DOCS_WRITE_ARTIFACT\` where the specs default branch's commit cannot be resolved for a release version's unit: run again, and, where it stops here again, write that version's page by hand.`
- **New: `docs/commands/release-notes.md`:78** (R-D7, the pre-flight's C9): before `The run prints that cost,` insert `[\`/docs-write\`](docs-write.md) drafts a version's *What's new* page from the drafts on the default branch alone, so it leaves a declined draft off that page; where none of a version's drafts is there, it has nothing to draft the page from. `; and `` `/docs-audit` and `/ready` included `` becomes `` `/docs-audit`, `/docs-write` and `/ready` included ``.
- **New: `docs/reference/docs-evidence.md`:41** (R-D7): `an \`artifact\` entry — an architecture decision record, the one specs document it reads — has` becomes `an \`artifact\` entry — an architecture decision record, or, on a release version's page, one of that version's release-notes drafts files, the specs documents it reads — has`.
- **New: `docs/docs-workflow.md`** (R-D7):
  - :101: `and which is not the *What's new* page of a release version, whose content is that version's [\`/release-notes\`](commands/release-notes.md) drafts, pasted in by hand.` becomes `and, where it is the *What's new* page of a release version, whose title is a version some of that version's [\`/release-notes\`](commands/release-notes.md) drafts on the specs default branch are filed under.`
    (Amended 2026-12-11, Task 3.7, where the command differs: the *After* reads `and, where it is the *What's new* page of a release version, whose surface's title is that version's heading in a [\`/release-notes\`](commands/release-notes.md) drafts file its evidence names, on the specs default branch, with a draft under it that no later one superseded.` — DW's test 9 holds the surface's `title` to the version, never the unit's own, reads only the drafts files the unit's evidence names, and refuses a version whose every draft is superseded (its step 5), none of which the first wording said.)
  - :105: `and reads an architecture decision record, the one specs document it reads, at the specs repository's default branch — never a working-tree copy.` becomes `and reads an architecture decision record — or, for a release version's *What's new* page, that version's release-notes drafts — at the specs repository's default branch, never a working-tree copy.`
- **New: `docs/docs-workflow.md`:128** (the amendment review's M2): `such as a release's *What's new* page or a unit resting on a document it does not read` becomes `such as a unit resting on a document it does not read`.
- **New: `docs/docs-workflow.md`'s other release sites** (Task 3.7; the re-review's out-of-scope sites), each *Before* exact once:
  - :107: `each code repository and decision record it will read —` becomes `each code repository and decision record it will read, and, for a release version's page, each drafts file —`.
    (Amended 2026-12-11, Task 3.7: inserted there, the clause put a drafts file before the sentence's `— one outside \`$REPOS_PATH\` marked as admitted only by your answer —`, whose `one` then named a drafts file. The release clause goes at the list's end instead: `the branch, and every build and lint command it will run, verbatim.` becomes `the branch, and every build and lint command it will run, verbatim, and, for a release version's page, each drafts file it read at the specs default branch, each one it left out and why, and the page's section counts.`, the consent's release clause as DW Phase 2 gives it.)
    (Amended again 2026-12-11, Task 3.7's fix round 1, on its review's M5: the release clause also names the consent's twice-drafted keys, DW:280's `Drafted twice:` sentence — it ends `and the page's section counts and each key two of its drafts name.`)
  - :112: `an \`artifact\` entry's \`ref\` is the specs commit the decision record was read at.` becomes `an \`artifact\` entry's \`ref\` is the specs commit the decision record, or a release version's drafts file, was read at.`
  - :120: `with one fix cycle and one re-review. Then the page,` becomes `with one fix cycle and one re-review. A release version's *What's new* page takes no fixer pass and no review: its body is its drafts' bytes, so a style violation is asked about, a build that fails on its content ends the unit, and no reviewer reads the page. Then the page,`.
- **New: `docs/reference/docs-coverage-model.md`:19** (R-D7): `A "What's new" page per major version, plus its maintenance page` becomes `A "What's new" page per release version, a public one under its major's hub page, plus its maintenance page` (N5).
- **The family map** (`plugins/workflows-core/docs/family-map.md`, Task 3.6), a new line after :169:
  `    rnfinal -.->|"release-notes.md, a release unit's drafts"| docswrite`
  — the label quoted for the mermaid gate.

#### The GIT-G1 edits (Task 3.6)

Copied from the design, character for character. Each `…` is the row's text before the quoted part, which stands. *Re-anchored 2026-12-10 at `9170806c1`: edits 1 to 3 are exact, once each; edit 4's* Before *and* After *take the ending B67's fix pass (`6cd73c04a`) gave the sentence (the controller's ruling R-A3).*

1. **PH:478, §4.0's register row for `release-notes.md`** (approved by name).
   - Before: "… `/docs-workflows:docs-audit` reads the drafts under `$SPECS_PATH` for its `release` kind — at the specs repository's `HEAD`, so a declined draft is missing from it — and `/dev-workflows:ready` reads a PRD folder's file from `<default-ref>` alone, counting a dev-stage draft toward the PRD's *Release Preparation* stage only once it is there: the two readers for which "what reads it reads your working copy" does not hold, which `/docs-workflows:release-notes` Phase 8 step 1a names in its line above the array. None gates on it, and §3.4 names no row for it"
   - After: "… `/docs-workflows:docs-audit` reads the drafts under `$SPECS_PATH` for its `release` kind — at the specs repository's `HEAD`, so a declined draft is missing from it — `/dev-workflows:ready` reads a PRD folder's file from `<default-ref>` alone, counting a dev-stage draft toward the PRD's *Release Preparation* stage only once it is there, and `/docs-workflows:docs-write` reads the drafts a `release` unit's evidence names from `<default-ref>` alone, so a declined draft is missing from the *What's new* page it drafts, and a version none of whose drafts is there yet has nothing it can draft from: the three readers for which "what reads it reads your working copy" does not hold, which `/docs-workflows:release-notes` Phase 8 step 1a names in its line above the array. None gates on it, and §3.4 names no row for it"
2. **RN:791, `/release-notes`' decline line** (approved by name).
   - Before: "… a later /release-notes run reads it only while the checkout stays where it was written; /docs-workflows:docs-audit, which reads the drafts at HEAD, does not see it at all; and, where this draft is a dev-stage one, /dev-workflows:ready counts it toward the PRD's Release Preparation stage only once it is on the default branch — whatever the second option says about your working copy."
   - After: "… a later /release-notes run reads it only while the checkout stays where it was written; /docs-workflows:docs-audit, which reads the drafts at HEAD, does not see it at all; /docs-workflows:docs-write, which reads the drafts on the default branch alone, leaves it out of any What's new page it drafts for its version before the draft is there; and, where this draft is a dev-stage one, /dev-workflows:ready counts it toward the PRD's Release Preparation stage only once it is on the default branch — whatever the second option says about your working copy." (Its last clause amended 2026-12-11 by the controller's ruling on Task 3.6's report: "until it is there" read as though a draft landing later joined a page already drafted, and no command re-drafts a drafted page; a truth edit, named in the PR.)
3. **RN:786** (truth edit).
   - Before: "— the array's "what reads it reads your working copy" holding for every reader but `/docs-workflows:docs-audit` and `/dev-workflows:ready`: `/docs-audit` reads the drafts at the specs repository's `HEAD` and so misses one left uncommitted, and `/ready` counts a dev-stage draft toward the PRD's *Release Preparation* stage only once it is on the default branch, and a pm-stage one never."
   - After: "— the array's "what reads it reads your working copy" holding for every reader but `/docs-workflows:docs-audit`, `/dev-workflows:ready` and `/docs-workflows:docs-write`: `/docs-audit` reads the drafts at the specs repository's `HEAD` and so misses one left uncommitted; `/ready` counts a dev-stage draft toward the PRD's *Release Preparation* stage only once it is on the default branch, and a pm-stage one never; and `/docs-write` drafts a version's *What's new* page from the drafts on the default branch alone."
4. **PH:441, the *advisory* row** (truth edit; the generated part `handoff-to-main.md`:233).
   - Before: "… and `release-notes.md`, which `/docs-workflows:docs-audit` reads at `HEAD` and `/dev-workflows:ready` on the default branch, are the two cases that print one."
   - After: "… and `release-notes.md`, which `/docs-workflows:docs-audit` reads at `HEAD`, and `/dev-workflows:ready` and `/docs-workflows:docs-write` on the default branch, are the two cases that print one."
   - The sentence after it, B67's, names `grounding/baselines.md`'s reader "a third such reader" and stands: "the two cases" counts artifacts.

**The pull request's GIT-G1 section** names edits 1 and 2 as approved by name, and edits 3 and 4 as truth edits under the standing approval, each before and after. It also names edit 1's added clause, `and a version none of whose drafts is there yet has nothing it can draft from`, with PH:441 quoted exactly, and the one stop it describes: where every draft of a version was declined, `/docs-write <unit-id>` stops for the content the decline left absent (the N6 ruling); and, so that the maintainer reads the claim whole, its three sites, each left as it stands on that ruling: PH:478's "None gates on it", the advisory array's second option, "no command stops on this; what reads it reads your working copy" (PH §4.3, PH:621), which `/release-notes` presents (RN:794), and the `/release-notes` page's "no command stops on it" (`docs/commands/release-notes.md`:78), beside which Task 3.7 adds `/docs-write`'s sentence (the controller's ruling R-D7). It then names *Left as they stand*.

#### F7 — the step (Tasks 4.2, 4.3)

*Re-anchored 2026-12-12 at `b84085578` (batch 4's head note): each* Before *below is the tree's text there, once in its file at the point its task applies it, checked by the amendment's simulation — and again at `ef66d5310`, after B79, the fix round's pairs among them, in task order, on both forms; `\`` in a span stands for a backtick, as elsewhere here, and a DV line number is the tree's before any batch 4 edit.*

- **The rename question** (F7-D1), nothing recommended:
  ```
  choices: ["No — it showed something else", "Yes — it is named otherwise now (you'll be prompted for its name)"]
  ```
  *Yes* asks in plain text: `What is it named now? One line, as the screen shows it.`
- **The gone question** (F7-D3), nothing recommended:
  ```
  choices: ["No — keep the step blocked", "Yes — the product no longer offers it: drop its instruction from the page and this step"]
  ```
- **The report's *Walk* section:**
  - `Retargeted: step <n>, <old name> → <new name>.`
  - `Step <m>'s expect names <old name>, and you answered it confirmed: it keeps <old name>, beside step <n> retargeted to <new name> — settle the two by hand.`
  - `Removed: step <n>, which the product no longer offers; its instruction left the page, and step <m> now reaches what follows.`
  - `Step <n> stays blocked: <it is the first step | the step before it was not answered differs in this walk | a capture follows it, or one's after_step is neither a step number nor null, empty or absent | step <m>'s expect states a claim about it, or cannot be read> — mend it by hand: edit the page and the walkthrough, commit, and run /docs-verify <id> again.` *(Amended 2026-12-12 by the controller's ruling on Task 4.3's review, its Minor 7: the `capture` and `expect` alternatives widened to every case `gone_kept`'s `why` covers.)* *(Amended 2026-12-12 by the controller's ruling R-c on Task 4.3's re-review, its new Minor 3: the `capture` alternative in the one phrase every site uses for an `after_step` the check takes to name every step, DV:856's among them.)*
- **`DOCS_VERIFY_WALK_WRITE`** (Task 4.3; the controller's ruling R-B5), in place of the plan-time "new alternative": the verify commit's walk verbs are a route of their own, and the line's second form names their copy as the remedy, so the line stays one line. Its reason is the line's own `could not be written — backlog-lines.py <its verb> exited <n>[: …]`, `<its verb>` now `walk-retarget`, `walk-remove` or `walk-restore` too; no reason is added.
  - **DV:59's list ("these, and no other") gains a bullet**, after DV:66's: `- **A verify commit's walk verb** (Phase 10, and *The walk* step 10): \`walk-retarget\` or \`walk-remove\` exiting anything but 0 or 3, or 0 with an answer that is not one JSON object, and \`walk-restore\` exiting anything but 0, its \`blob\` and \`copy\` refusals among them, or 0 with an answer that is not one JSON object — such an answer taking this route whatever the call's last line; the walkthrough's state is then unknown — or, on \`copy\`, the copy cannot write it back — so no record commit takes it.`. *(Amended 2026-12-12 by the controller's ruling on Task 4.3's review, its Minor 6: each citation that covers `walk-restore` names *The walk* step 10, where it runs, here and at DV:54, DV:62 and DV:68's opening.)* *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review 2, its out-of-scope observation 1: `walk-restore` routed on 0 with an answer that is not one JSON object, as the other two verbs are and as BR §12's caller rule reads it.)* *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review 3, its M3 (R-h), an answer that is not one JSON object taking this route whatever the call's last line, and M4, the `copy` refusal's state, which is known.)*
  - **DV:68's opening:** `— the script's docstring takes no copy of a walkthrough and makes no undo.` becomes `— the script's caller rule takes no copy of a walkthrough and makes no undo, save the verify commit's copy, taken before its first walk verb and written back by \`walk-restore\` alone (Phase 10, and *The walk* step 10).`. *(Amended 2026-12-12 by the controller's ruling on Task 4.3's review, its Minor 6: *The walk* step 10, where `walk-restore` runs, cited.)*
  - **DV:68's second form:** `whatever stands in it, uncommitted — a step, a stamp, an answer — look at it, then commit it or restore it from git |` becomes `whatever stands in the walkthrough, uncommitted — a step, a stamp, an answer — look at the walkthrough, then commit it or restore it from git[ — or, after the verify commit's <retarget | removal>, from its copy at <copy path>, which holds the walkthrough, with this walk's answers, as it stood before <it | them>] |`. The bracket is taken on that route alone, and never where `walk-restore` refused `copy`: the report then says the copy at <copy path> no longer holds what the run copied, and names git as the one remedy. In the same form, `no record commit is made, since its state is not this run's:` becomes `no record commit is made, since <its state is not this run's | the copy at <copy path>, which would write the walkthrough back, no longer holds what the run copied, as walk-restore's copy refusal says>:`, since after that refusal the walkthrough holds this run's own changes, none undone. *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review 3, its M4: "since its state is not this run's" was false on the `copy` route.)* *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review 4, its N1: the shared continuation names the walkthrough, since its "it" had come to point at the copy that the `copy` alternative names, so the first pair's Before widens to take `whatever stands in it`; that alternative's "write it back" names the walkthrough too.)*
  - **DV:75:** `the second form is taken, save at the \`prepare\` commit's hold after it, and the report names the walkthrough as one to look at.` becomes `the second form is taken, save at the \`prepare\` commit's hold after it, and the report names the walkthrough as one to look at — on the route of a verify commit's walk verb, with the second form's bracket, which names the copy Phase 10 took, save where \`walk-restore\` refused \`copy\`: the report then says the copy at <copy path> no longer holds what the run copied, and names git as the one remedy.` — the exception the amendment review's I4 adds, since that refusal means the copy was swapped or edited.
  - **DV:56**, the held file's write call (the amendment review's I5), and **BR:446**, §12's own, each once in its file: `\`walk-append\`, \`walk-stamp\` or \`walk-record\`` becomes `\`walk-append\`, \`walk-stamp\`, \`walk-record\`, \`walk-retarget\`, \`walk-remove\` or \`walk-restore\``, so each new verb runs only where the walkthrough holds its last blob. Task 4.4, where F8 ships, widens each: `\`walk-record\`, \`walk-retarget\`, \`walk-remove\` or \`walk-restore\`` becomes `\`walk-record\`, \`walk-retarget\`, \`walk-remove\`, \`walk-restore\` or \`walk-attest\``.
  - **DV:62** (the routes; M8): `or whose verb did not finish (*The walk* steps 5 and 6).` becomes `at *The walk* steps 5, 6 or 10 or at Phase 10 — save a verify commit's walk verb that exited 0 with an answer that is not one JSON object, which takes that verb's route, below, whatever its last line — or whose verb did not finish (*The walk* steps 5 and 6).`, a verify commit's walk verb that did not finish being DV:59's new bullet's alone; and **DV:72** (*could not be written*): `- *could not be written* — a verb that did not finish, \`<n>\` the call's exit:` becomes `- *could not be written* — a verb that did not finish, or \`walk-restore\` refusing, \`<n>\` the call's exit:`. *(Amended 2026-12-12 by the controller's ruling on Task 4.3's review, its Minor 6: DV:62's After names *The walk* step 10, where `walk-restore` runs.)* *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review 3, its O2 and M3 (R-h): DV:62 names its bracket words at every write, and a walk verb that did not finish only at *The walk* steps 5 and 6, so that the list names each case once, a verify commit's walk verb on its own route.)*
  - **DV:54's hold:** `the \`prepare\` commit after it too, so that a prepare's checklist names a commit observed to hold it.` becomes `the \`prepare\` commit after it too, so that a prepare's checklist names a commit observed to hold it. **After \`walk-restore\`** (Phase 10, and *The walk* step 10), the walkthrough's last blob is the blob its copy holds, the \`--was\` it was given, which it prints as \`blob\`.`. *(Amended 2026-12-12 by the controller's ruling on Task 4.3's review, its Minor 6: *The walk* step 10, where `walk-restore` runs, cited.)*
  - Task 4.7, where F8 ships, widens the new bullet's verbs to `walk-retarget`, `walk-remove` or `walk-attest --prune`, and each occurrence in DV of `<retarget | removal>` and `<walk-retarget | walk-remove>`, its Before taken at its own site — three of the first and three of the second, at four sites. `walk-attest --prune` changes no step and names none, so it joins an alternative only where the alternative names a verb's write, never where it names a step's change. *(Amended 2026-12-12 by the controller's ruling on Task 4.3's review, its Minor 8: Task 4.3 wrote the fill rule, a second occurrence.)* *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review, its new Minor 1: DV:1169, the report's line, added a third `<retarget | removal>` and three `<walk-retarget | walk-remove>`, so every site is named, with what a prune takes at each.)* The sites:
    - **DV:69**, the second form's bracket in `DOCS_VERIFY_WALK_WRITE`'s line ("after the verify commit's `<retarget | removal>`, from its copy"): `<retarget | removal | prune>`, since a prune writes the walkthrough after the copy was taken, and the copy holds it as it stood before the prune too.
    - **DV:1102**, Phase 10 step 3's rule filling that bracket ("`<retarget | removal>` the kind of the last verb this step ran"): `<retarget | removal | prune>`, as the bracket it fills.
    - **DV:1169**, the report's changed-steps line, in its not-written-back ending ("step <n>'s `<retarget | removal>` in a state not known, where its verb did not finish"): no `prune` there, since that alternative names a step; the bracket becomes `<step <n>'s <retarget | removal> | the prune>`, since a prune that did not finish leaves the walkthrough's state as unknown as a step's verb does.
    - **DV:1169**, its `none` ending's three `<walk-retarget | walk-remove> on step <n>` (refused, not run, did not finish): each becomes `<<walk-retarget | walk-remove> on step <n> | walk-attest --prune>`, since a prune can be the first of Phase 10 step 3's verbs not to exit 0 with its answer, where no retarget or removal ran before it; and the "did not finish" alternative's tail, `step <n> in a state not known`, becomes `<step <n> | the walkthrough> in a state not known`, since a prune has no `<n>`.
    - The line's list gains one line for a prune that exited 0 with its answer, `Pruned: attestation entries <n…>, which state no claim this run maps.`, its numbers the prune's `pruned`, a set the script prints — no free text, and never in a commit message; a prune changes no step, so that line names entries, never a step. A prune that exited 0 with its answer takes the list's form, its line the list's only one where it is the only verb that exited 0 with its answer, and its endings' "each retarget and removal just listed" read "each retarget and removal just listed, and the prune", since the write-back undoes the prune with them, and a walkthrough left unwritten-back holds it; `none` stands only where no verb of Phase 10 step 3 exited 0 with its answer, so a run whose prune alone exited 0 with its answer never takes `none — no step to change`. *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review 2, its N2: the prune's "did not finish" tail names the walkthrough, and a prune alone that exited 0 takes one ending.)* *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review 3, its M2: a verb counts as exited 0 only with its answer, one JSON object, as DV:1102 says; one that exited 0 with any other answer did not finish.)* *(Amended 2026-12-13 by the controller's ruling R-pr1 on Task 4.7's review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.7-review.md`), its Concerns 1 and 2 and its Minor 6: a prune deletes attestation entries, results included, from a tracked file, so the deletion is named — this list's line, FH §6.6's verify-commit item, "each attestation entry it pruned, by its number", and a clause of the walk's consent (DV:237) saying the verify commit removes the entries that state no claim the run maps; the note read "gains no line for a prune", which left the list empty where the prune alone exited 0 with its answer.)*
- **BKR:21's F7 clause:** `with a user unit's images and changed walkthrough` becomes `with a user unit's images and changed walkthrough, its steps retargeted or removed only on the walker's answers in that walk`. It holds whether or not F8 ships.
- **DV:552** (the recorded-answers question; the amendment review's I6): `each \`differs\` step's observed text and each \`blocked\` step's note` becomes `each \`differs\` step's observed text and each \`blocked\` step's note, and each \`differs\` step's \`renamed\` name, to which taking retargets the step and the page's instruction` — a `renamed` another person wrote by hand under `--prepare` is shown before *Take these answers* acts on it; a taken `gone` needs no such line, since *Take* walks every `blocked` step again.
- **DV:840** (step 8's sentence on a gone step, false under F7 as the `/docs-verify` page's :120 is; the sweep of I1's subject): `**For a step \`blocked\` because the product no longer offers what it names**, no run of this command clears it, since none rewrites a step and a page that still names what is not there gets a step for it again:` becomes `**For a step \`blocked\` because the product no longer offers what it names**, a *Yes* at step 6's gone question counts it as answered wherever \`walk-check\`'s \`gone_kept\` does not name it, and a walk that passes removes it — the page's instruction for it at Phase 6, the step at Phase 10, both in the verify commit; one \`gone_kept\` names, or one answered *No* there, stays blocked, since no run of this command removes a step but on a *Yes* where \`gone_kept\` does not name it, and a page that still names what is not there gets a step for it again:` (the re-review's N2: the sentence stands in step 8's failing branch, where the walk ends with its record commit and nothing is removed). *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review 2, its out-of-scope observation 2: "changes a step" was false of a retarget, and of another step's `expect` that a retarget or a removal changes; the sentence's reason is about removal.)*
- **DV:236's consent** (DV:220 at plan time; on the F8 form the same sentence also takes *F8*'s DV:236 pairs): `never a step rewritten, renumbered or removed` becomes `a step changed only on an answer of this walk — one you give here, or a recorded one you take at the recorded-answers question — retargeted to the name a differs answer gives, or removed where a blocked answer says the product no longer offers it, another step changing with it only where its expected result names what the changed step acted on — and never renumbered or reordered`. *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review 2, its out-of-scope observation 2: F7-D2 also changes another `differs` step's `expect`, and F7-D4 another step's bare reach `expect`.)* **The prepare's consent** (the re-review's Nit 3), after DV:239's bullet, a new one before `- in place of its clause on the steps shown:`, where the walk's clause it replaces stands in the walk's consent, before its clause on the steps shown: `- in place of its clause on a step changed, and of its clause on the attestation entries the verify commit removes: that a prepare retargets and removes no step, and removes no attestation entry, whatever answers the walkthrough holds;` — a prepare gives no answer and takes none, so the walk's clause would hold there only vacuously. *(Amended 2026-12-13 by the controller's ruling on Task 4.7's re-review 1, its Minor 2: R-pr1 adds to the walk's consent (DV:237), after its clause on a step changed, a clause saying the walk's verify commit removes each attestation entry that states no claim the run maps; a prepare makes no verify commit and removes no attestation entry (DV:1390), so this bullet replaces that clause too, which would otherwise be false in a prepare's consent.)*
- **BF:148's sentence:** `a step \`blocked\` because the product no longer offers what it names is mended by hand first, as \`commands/docs-verify.md\` *The walk* step 8 says` becomes `a step \`blocked\` because the product no longer offers what it names is removed on the walker's answer where \`commands/docs-verify.md\` *The walk* step 8's four conditions hold, and is otherwise mended by hand first, as that step says`.
- **The walkthrough's copy is no edited path** (Task 4.3; the controller's ruling R-B2). F7-D5's copy is taken in BR §9's place and form, `<scratch>/<unit id>/<n>`, before the verify commit's first walk verb, but it is no copy §6.4 restores: `walk-restore` alone writes it back, through the script, never `cp`. Each site keeps "never among them" true:
  - **DV:44:** `with the copy taken first; the walkthrough is never among them.` becomes `with the copy taken first; the walkthrough is never among them — Phase 10's copy of it, taken in \`backlog-run.md\` §9's place and form before the verify commit's first walk verb, is no copy §6.4 restores, and \`walk-restore\` alone reads it (*Copies*).`.
  - **DV:877** (*Copies*): `and the backlog at Phase 10 — or at Phase 5's unresolved exit, or a walk's record, which take it there.` becomes `and the backlog at Phase 10 — or at Phase 5's unresolved exit, or a walk's record, which take it there. The walkthrough is never among them: Phase 10 copies it before the verify commit's first walk verb, in §9's place and form, \`<scratch>/<unit id>/<n>\`; its \`--was\` is the walkthrough's last blob as the run held it before that verb, which the copy must hold, never a hash taken from the copy; §6.4 never restores it, and \`backlog-lines.py walk-restore\` alone reads it, never \`cp\`.`.
  - **FH:185** (§6.4): `instead, or, where it cannot, leaves it as it stands and names it. In this order:` becomes `instead, or, where it cannot, leaves it as it stands and names it; where that command copies the walkthrough before its verify commit's walk verbs, its own \`backlog-lines.py walk-restore\` alone writes that copy back, never this section's \`cp\`. In this order:`.
- **BL's caller rule** (BL:879-880, BL:426-427 at plan time; Task 4.2), matched wrap-insensitively and rewrapped to the docstring's width: `walk-stamp, walk-record, walk-new and walk-append exiting 3 wrote nothing, and exiting anything else but 0 stop the run, the walkthrough's state taken as unknown, whatever stderr's line says, since no copy of a walkthrough is taken and no undo is made.` becomes `walk-stamp, walk-record, walk-new, walk-append, walk-retarget and walk-remove exiting 3 wrote nothing, and exiting anything else but 0 stop the run, the walkthrough's state taken as unknown, whatever stderr's line says, since no copy of a walkthrough is taken and no undo is made, save the verify commit's copy, which walk-restore writes back; walk-restore exiting anything but 0 stops the run too.`. Task 4.4, where F8 ships, adds `walk-attest` to its verbs exiting 3. *(Amended 2026-12-12 by the controller's ruling R-h on Task 4.3's third re-review: a sentence of its own follows this After in BL, saying that a walk verb that writes and exits 0 with a stdout that is not one JSON object is read as exiting 2, its write call read so whatever its last line, as DV:62, :67, :72, :865 and :1102 route it. The After stands as written.)*
- **The pages** (Task 4.8; both forms):
  - **The `/docs-verify` page :117** (M5): `**A button, a menu item or a route you find under another name is \`differs\`**: type the name it has now and what the step then showed, and the page's instruction is rewritten to that name.` becomes `**A button, a menu item or a route you find under another name is \`differs\`**: type the name it has now and what the step then showed; then, where the run asks whether it is named otherwise now, answer *Yes* and type the name again, and the page's instruction and the step are both changed to that name in the verify commit, once the walk passes.`. *(Amended 2026-12-14 by the controller's ruling on Task 4.8's review, its M5: the step and the instruction change in the verify commit, once the walk passes, as DV step 6's rename question and step 8 say. The After also carries Task 4.8's departure 2, which that review accepted: what you type is the name the control has now and what the step then showed, and the rename question takes the name again, as EC §5 and DV step 6 record it.)*
  - **The `/docs-verify` page :120** (I1): `**A step \`blocked\` because the product no longer offers what it names stays blocked on every run**, since no run rewrites a step: correct the page where it names what the product no longer offers,` becomes `**A step \`blocked\` because the product no longer offers what it names**, by its label or its route, is asked about once more: where you confirm the product no longer offers it, the run removes the step and the page's instruction for it in the verify commit, once the walk passes — only where it is not the walkthrough's first step, you answered the step before it \`differs\` in this walk, no screenshot follows it — one set after no step, or after a step the walkthrough does not have, follows the last step, and one set after anything else that is not a step number follows every step — and no other step states a claim about what it names, or holds an expectation the run cannot read. **Otherwise it stays blocked**, since no run removes a step but on such an answer where all four hold: correct the page where it names what the product no longer offers,` (the re-review's N3: a later walk in which you answer the step before it `differs` and confirm this one gone removes it, where the other three hold). *(Amended 2026-12-14 by the controller's ruling on Task 4.8's review, its M5: the removal is made in the verify commit, once the walk passes, as DV step 8 says — after a *Can't tell*, which no walk passes, a confirmed gone step is removed by no commit of that walk. The After also carries Task 4.8's departure 3, which that review accepted: ", by its label or its route,", since DV asks the gone question only of a step its check lists as retargetable.)* *(Amended 2026-12-12 by the controller's addendum to Task 4.3's fix round 2: "no screenshot follows it" now says which screenshots follow a step, so that it holds under R-b, widened to an `after_step` that is null, empty or absent, or names no step of the walkthrough, and under R-c, an `after_step` that is neither a step number nor null, empty or absent.)* *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review 2, its N5 and out-of-scope observation 2: the three placements no longer overlap, the fourth condition takes the unread case EC:164 states, and "removes a step" replaces "changes a step", which a retarget made false.)*
  - **The `/docs-verify` page :129** (the prepare's checklist; M5): `a button, menu item or route found under another name is \`differs\`, with the name it has now and what the step then showed;` becomes `a button, menu item or route found under another name is \`differs\`, with the name it has now and what the step then showed and, where the step names it by its label or its route — the checklist names each such step — its name now again, in the same braces — \`result: { outcome: differs, observed: "<what you saw>", renamed: "<the name it has now>" }\` — to which the run that takes the answers changes the step and the page's instruction;` *(Amended 2026-12-14 by the controller's ruling on Task 4.8's review, accepting its departure 2: what is typed is the name the control has now and what the step then showed, the name given again in `renamed`, as EC §5 and DV's prepare checklist record it; and the checklist names each step that takes `renamed`.)*.
  - **The `/docs-verify` page :145:** `A step blocked because the product no longer offers what it names is mended by hand first, as *The walk* above says;` becomes `A step blocked because the product no longer offers what it names is removed on your answer where the walk allows it, as *The walk* above says, and is otherwise mended by hand first;`.
  - **The `/docs-verify` page :191** (*Limits*): `- **A walked step is never rewritten.** A step whose button or route you found under another name keeps the old name in the walkthrough after the page is rewritten, so a later walk answers it \`differs\` again; edit that step by hand to stop it.` becomes `- **A walked step changes only on your answer.** A step whose button or route you found under another name is retargeted to the name you give, or that a recorded answer you take gives, and one whose button or route the product no longer offers is removed where the walk allows it, as *The walk* above says. With a rename, an expected value that is, whole, the old name takes the new one — the whole \`expect\`, or a field of it other than \`kind\` where every field is one value on one line — in the retargeted step and in each other step you answered \`differs\`, though an empty value (\`null\`) is never changed; with a removal, a step that expected only to see what the removed step acted on takes the removed step's expected result, where it had one. Any other step you answered \`differs\` or \`blocked\` keeps what it had, so a later walk answers it so again until you edit it by hand.`. *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review, its out-of-scope observation 1: "any other step … keeps what it had" was false under F7-D2 for a `differs` step whose `expect` held the old name, and under F7-D4 for a step whose bare reach `expect` named the removed step's target.)* *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review 2, its N3 and R-d: the rename sentence takes R-a's limits in the page's words, and R-d; the removal sentence holds where the removed step has no `expect`.)*
  - **`docs/docs-workflow.md`:217:** `a step \`blocked\` because the product no longer offers what it names stays blocked until you mend it by hand, as the [\`/docs-verify\` page](commands/docs-verify.md) says,` becomes `a step \`blocked\` because the product no longer offers what it names is removed on your answer in any walk that allows it, and otherwise stays blocked until you mend it by hand, as the [\`/docs-verify\` page](commands/docs-verify.md) says,` ("in any walk" by the re-review's N3, true as the page's :120 is).
- **S2's Goal 3, as revised** (F7-D6, the design's words), the text of the dated line under S2's Goal 3: `A walkthrough that misses claims is extended. A step changes only on the walker's own answer in that walk: retargeted to the name a \`differs\` answer gave, or removed where a \`blocked\` answer says the product no longer offers it, another step changing with it only where its expected result names what the changed step acted on. No step is ever renumbered or reordered, and no agent changes one.` *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review 2, its out-of-scope observation 2, with the design's dated line under F7-D6.)*

#### F8 — the attestation (Tasks 4.4 to 4.8)

*Re-anchored 2026-12-12 at `b84085578`, and again at `ef66d5310` after B79, as F7's is. Each pair below is taken only where F8 ships.*

- **The question** (F8-D1), nothing recommended:
  ```
  choices: ["True (you'll be prompted for how you know)", "Not true (you'll be prompted for what is)", "Can't tell (you'll be prompted for why)", "Stop — keep these answers for a later run"]
  ```
  Its text: `Claim on line <line>: <quote>. Its class: <class word>. Why no step can observe it: <reason>. Your answer, and how you know, are written into the walkthrough, which is committed, and published wherever this repository is. Is the claim true of the product as you know it?` Each value is written as BR §2 writes a free-text value read from data.

  The prompts:
  - *True*: `How do you know? One line: what you checked, where, and as which role.`
  - *Not true*: `What is true? One line.`
  - *Can't tell*: `Why can't you tell? One line.`
- **The *Can't tell* end's report:** `<id> stays drafted, blocked by claims-unresolved: you could not tell whether the claim on line <line> holds (<your reason>). Ways out: edit the page so the claim goes, which voids the recorded answers; or verify the page by hand at the documentation route's step 6; or, once what you lacked is at hand, clear the token and run /docs-verify <id> again, which takes the recorded answers and asks again only what this walk left open: each claim answered Can't tell or not reached, and each step left to walk again.` *(Amended 2026-12-13 by the controller's ruling R-ct2 on Task 4.6's review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.6-review.md`), its Important 2: the line ended `which takes the recorded answers and asks only that claim.`, false with two claims answered *Can't tell*, with a step left to walk again, or with a *Stop* after *Can't tell*, whose record carries the token too by its ruling R-ct1. `Can't tell` stands without asterisks, as the run prints the line.)*
- **The composed-steps question's text, for a walkthrough of no step** (beside DV:536's general text, below): `No step can observe these claims; each will be asked after the walk, for you to attest: <each claim: its line, its quote, its class>. A walkthrough with no step will be written to hold them.`
- **DV, Task 4.6** (the controller's rulings R-B3, R-B4 and R-B7), each pair in this order on the line it names:
  - **DV:22** (*Ending early*; B79, landed, added a sentence to the same line, outside this span, which the After keeps): `a claim no walkthrough step expresses or a marked line the composer's map leaves out, *The walk* step 3` becomes `a claim no walkthrough step expresses that is not attestable or a marked line the composer's map leaves out, *The walk* step 3`.
  - **DV:159** (test 2's `claims-unresolved` line): `edit the page or its source, or verify the page by hand as the documentation route's step 6 says, then clear the token.\`` becomes `edit the page or its source, or verify the page by hand as the documentation route's step 6 says, then clear the token; for a claim its walker could not attest, clear it once what they lacked is at hand, and the next run asks again only what that walk left open: each claim answered Can't tell or not reached, and each step left to walk again.\``. *(Amended 2026-12-13 by the controller's ruling R-ct2 on Task 4.6's review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.6-review.md`), its Important 2: the After ended `and the next run asks only that claim.`, false with two claims answered *Can't tell*, with a step left to walk again, or with a *Stop* after *Can't tell*. Test 2 prints this line in a later run, which walked nothing, so it reads "that walk", the walk of the claim's walker, where the *Can't tell* report reads "this walk".)*
  - **DV:178** (test 6.4): `and its \`steps\` must name at least one step, since a step is appended only after the last.` becomes `and its \`steps\` must name at least one step, since a step is appended only after the last — or, where they name none, its \`attestations\` must hold at least one entry, its steps then numbered from 1.`; and **DV:180**'s alternative: `<wid> holds no step, and a step is appended only after the last — write its steps by hand` becomes `<wid> holds no step and no attestation entry, so nothing in it can be extended — write its steps by hand`.
  - **DV:236** (the walk's consent), whole, after F7's pair on it — its steps clause: `that every step it proposes is shown before any is written, and that one question then asks whether to write them — the composed-steps question, whose *Cancel* writes nothing and ends the run, the unit staying \`drafted\` — save where no step would be written, when the question is not asked: it proposes no step, or a claim no step can express, or a marked claim the composer's map leaves out, ends the unit first; that the question takes the steps whole, so a step declined after it is written is edited out of the walkthrough by hand (*The walk*);` becomes `that every step the composer proposes, and every attestation entry the walk will add, is shown before any is written, and that one question then asks whether to write them — the composed-steps question, whose *Cancel* writes nothing and ends the run, the unit staying \`drafted\` — save where nothing would be written to the walkthrough, when the question is not asked: it proposes no step and the walk adds no entry, or a claim no step can express that is not attestable, or a marked claim the composer's map leaves out, ends the unit first; that the question takes them whole, so a step or an entry declined after it is written is edited out of the walkthrough by hand (*The walk*);`; and its unresolved clause, which replaces the plan-time pair for an `explanation` unit and leaves nothing dangling: `that a claim no step can express — why the product is as it is, what happens away from its screens, its speed or its load, what only another role sees, or, in a walkthrough being extended, what needs a precondition it does not hold — or a claim carrying a marker that the composer's map leaves out, leaves the unit \`drafted\` with \`blocked_by: [claims-unresolved]\`, the backlog alone committed and nothing written to the walkthrough, and, for an \`explanation\` unit, whose page states the product's rationale, that this is the likely end, its route the documentation route's step 6, by hand;` becomes `that an attestable claim — one no step can express because it says why the product is as it is, what happens away from its screens, or its speed or its load — is asked after the walk, one question per claim, for you to attest with how you know it, the answer and that basis written into the walkthrough, which is committed, and published wherever this repository is, and that an answer that you cannot tell leaves the unit \`drafted\` with \`blocked_by: [claims-unresolved]\`, the walk's record committed; that a claim no step can express and that is not attestable — what only another role sees, or, in a walkthrough being extended, what needs a precondition it does not hold — or a claim carrying a marker that the composer's map leaves out, leaves the unit \`drafted\` with \`blocked_by: [claims-unresolved]\`, the backlog alone committed and nothing written to the walkthrough;`. *(Amended 2026-12-12 by the controller's ruling R-n on Task 4.5's review, its I1: class 5 is a claim of either mode — in `compose`, one whose precondition cannot stand beside those the composer proposes. In the unresolved clause's After, `or, in a walkthrough being extended, what needs a precondition it does not hold` reads `or what needs a precondition the walkthrough does not hold, or, for a new one, cannot hold beside its others`; its Before stands as written, since it is DV:236 as the tree reads it. The clause names no way out, so the ruling on that task's re-review 1, its Minor 1, leaves this After as it reads here: DV:534's and DV:1178's pairs carry the edit-or-verify way out.)* *(Amended 2026-12-13 by the controller's ruling on Task 4.7's re-review 1 (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.7-rereview1.md`), its Minor 1: R-pr1 inserted, before this clause, a clause on the attestation entries the verify commit removes, whose own "it" names the entry, so this clause's "every step it proposes" names the composer outright, as the prepare's bullet (DV:242) already does.)*
  - **DV:240** (the prepare's consent): `that every step the composer proposes is shown before any is written, and that one question then asks whether to write them and prepare the walk — the composed-steps question, whose *Cancel* writes nothing and ends the run, the unit staying \`drafted\` — save where no step would be written, when the question is not asked: it proposes no step, or a claim no step can express, or a marked claim the composer's map leaves out, ends the unit first; that the question takes the steps whole, so a step declined once written is edited out of the walkthrough by hand (*The prepare* step 1);` becomes `that every step the composer proposes, and every attestation entry the prepare will add, is shown before any is written, and that one question then asks whether to write them and prepare the walk — the composed-steps question, whose *Cancel* writes nothing and ends the run, the unit staying \`drafted\` — save where nothing would be written to the walkthrough, when the question is not asked: it proposes no step and the prepare adds no entry, or a claim no step can express that is not attestable, or a marked claim the composer's map leaves out, ends the unit first; that the question takes them whole, so a step or an entry declined once written is edited out of the walkthrough by hand (*The prepare* step 1);`; and, since a prepare asks nothing (the amendment review's I3), its opening clause, **DV:239**: `records each step's result in the file by hand` becomes `records each step's and each attestation entry's result in the file by hand`; and after DV:240's bullet a new one, before `- in place of the recorded answers, or the results that do not count:`: `- in place of its clause on an attestable claim: that each is written into the walkthrough as an attestation entry and named in the checklist, for whoever walks it to record by hand with how they know it — the basis written into the walkthrough, which is committed, and published wherever this repository is; nothing is asked here, and no answer of this run takes a token;` — without it the prepare's consent would inherit DV:236's attestation question and its *Can't tell* end.
  - **DV:434** (*The walk*'s opening): `and nothing is written to the walkthrough for a page holding a claim no step can express. **The steps are written only once the operator chooses to write them**: wherever step 5 will write steps, step 3's composed-steps question stands` becomes `and nothing is written to the walkthrough for a page holding a claim no step can express that is not attestable. **The steps and the attestation entries are written only once the operator chooses to write them**: wherever step 5 will write either, step 3's composed-steps question stands`; and `The composed-steps question takes the steps whole: to decline some of them, choose to write them, then answer *Stop* at the first step, which commits them with the walk's record (step 10),` becomes `The composed-steps question takes them whole: to decline some of them, choose to write them, then answer *Stop* at the walk's first question, a step's or an attestation's, which commits them with the walk's record (step 10),`.
  - **DV:534** (*Then show*), its trigger: `**Where any claim is \`uncoverable\`** — no step of the five verbs can observe it — **or \`unmapped\` names a line**,` becomes `**Where any claim is \`uncoverable\` and not attestable** — no step of the five verbs can observe it, and its \`class\` is \`other-role\` or \`precondition\` — **or \`unmapped\` names a line**,`; and its remedy: `Its report lists each claim no step expresses and why, and each line \`unmapped\` names, and names the way out, each under its condition for the operator to judge, since a reason is data: for a claim no step expresses, edit the page so that no such claim remains, clear the token and run again — or verify the page by hand, as the documentation route's step 6 says, the route an \`explanation\` page takes, whose rationale no walk observes;` becomes `Its report lists each claim no step expresses, with its class and why, and each line \`unmapped\` names, and names the way out, each under its condition for the operator to judge, since a reason is data: for a claim only another role can observe, edit the page so that no such claim remains, clear the token and run again — or verify the page by hand, as the documentation route's step 6 says;`. *(Amended 2026-12-12 by the controller's ruling R-n on Task 4.5's review, its I1, its way out widened by the ruling on that task's re-review 1, its Minor 1: class 5 is a claim of either mode — in `compose`, one whose precondition cannot stand beside those the composer proposes — and adding a precondition that cannot stand beside the walkthrough's others, in either mode, is no way out; in `compose` the exit writes no walkthrough at all. Such a claim takes the design's edit-or-verify way out (F8-D1, its R-n line). In the remedy's After, `for a claim only another role can observe, edit the page` reads `for a claim only another role can observe, or one needing a precondition that cannot stand beside the walkthrough's others, or, for a new walkthrough, beside those proposed, edit the page`; and the clause after the pair's span, `for one that needs a precondition the walkthrough does not hold, add it to the walkthrough's \`preconditions:\`, commit, clear the token and run again`, reads `for one that needs a precondition a walkthrough being extended does not hold and can hold beside its others, add it to the walkthrough's \`preconditions:\`, commit, clear the token and run again`.)*
  - **DV:536** (the composed-steps question; R-B7), its trigger: `**The composed-steps question**, where no claim is \`uncoverable\` and \`unmapped\` names no line, and step 5 will write steps — in \`compose\`, and in \`extend\` where \`appended\` is not empty: ask once, after *Then show*'s showing and before step 4. No question stands where nothing will be written — \`extend\` with \`appended\` empty — and none in the unresolved exit above.` becomes `**The composed-steps question**, where no claim is \`uncoverable\` but an attestable one and \`unmapped\` names no line, and step 5 will write to the walkthrough — in \`compose\`, and in \`extend\` where \`appended\` is not empty or an attestation entry is to be appended: ask once, after *Then show*'s showing and before step 4. It is the one question before any write to the walkthrough, and it names what step 5 will write: steps, attestation entries, or both. No question stands where nothing will be written — \`extend\` with \`appended\` empty and no attestation entry to append — and none in the unresolved exit above.`; and its text: `the counts, claims covered and steps to append; in \`compose\`, the role the walkthrough will be walked as and each precondition it will hold; every step to append, by the number it will take, with its action, target and expect; and the composer's \`notes\`, where it gives any. It then says that choosing to write them writes those steps into \`.dev-workflows/walkthroughs/<wid>.yml\` — in \`compose\`, a new walkthrough there, walked as that role and under those preconditions; in \`extend\`, after its last step, no step rewritten — and that the run then goes on with them;` becomes `the counts, claims covered, steps to append and attestation entries to append; in \`compose\`, the role the walkthrough will be walked as and each precondition it will hold; every step to append, by the number it will take, with its action, target and expect; every attestation entry to append, by the number it will take, with its claim's line, quote and class; and the composer's \`notes\`, where it gives any. It then says that choosing to write them writes those steps and entries into \`.dev-workflows/walkthroughs/<wid>.yml\` — in \`compose\`, a new walkthrough there, walked as that role and under those preconditions, holding no step where none is proposed; in \`extend\`, after its last step and its last entry, none rewritten — that each entry's claim is asked after the walk, for the walker to attest, the answer and its basis written into the walkthrough, which is committed, and published wherever this repository is; and that the run then goes on with them;`.
  - **DV:546**, after the prepare's array, a second pair (the amendment review's concern 2), for an entries-only write, whose first label would be false: `and where step 5 will write attestation entries and no step — \`compose\` with no step proposed, or \`extend\` with \`appended\` empty:`, then `choices: ["Write these entries and walk (Recommended)", "Cancel"]` in its own fenced block, then `and in a prepare:` and `choices: ["Write these entries and prepare the walk (Recommended)", "Cancel"]`, each block at the step's indent as the first pair's are. The first pair stays wherever a step is written; check 12 holds, two options in each, and `check-questions` stays at 40. **DV:548:** `*Write these steps and walk*, or *Write these steps and prepare the walk*, goes on to step 4.` becomes `*Write these steps and walk*, *Write these steps and prepare the walk*, *Write these entries and walk* or *Write these entries and prepare the walk* goes on to step 4.`.
  - **DV:840** (step 8): `every claim being covered, since step 3 took the unresolved exit on any claim no step expresses.` becomes `every claim being covered by a step or stated by an attestation entry, since step 3 took the unresolved exit on any claim no step expresses that is not attestable.`; and `Failing writes **no token**, so the unit stays resumable:` becomes `Failing writes **no token**, save where an attestation was answered *Can't tell*, whose end this step gives, so the unit stays resumable:`.
  - **DV:860** (*The prepare* step 1): `its unresolved exit — a claim no step expresses, or a marked line the composer's map leaves out — which commits the backlog alone in its \`record\` commit, makes no prepare commit, leaves the walkthrough as it stands and goes to Phase 11; **the composed-steps question**, wherever steps will be written,` becomes `its unresolved exit — a claim no step expresses that is not attestable, or a marked line the composer's map leaves out — which commits the backlog alone in its \`record\` commit, makes no prepare commit, leaves the walkthrough as it stands and goes to Phase 11; **the composed-steps question**, wherever steps or attestation entries will be written,`; and its label (concern 2): `with the prepare's label, *Write these steps and prepare the walk*, its *Cancel*` becomes `with the prepare's label, *Write these steps and prepare the walk* — *Write these entries and prepare the walk* where no step will be written, its *Cancel*`.
  - **DV:1143** (the report's *Walk*): `not asked — no step to write |` becomes `not asked — nothing to write |`; and its labels (concern 2): `<Write these steps and walk | Write these steps and prepare the walk | Cancel` becomes `<Write these steps and walk | Write these steps and prepare the walk | Write these entries and walk | Write these entries and prepare the walk | Cancel`.
  - **DV:1178** (the next step): `for a user page's claim no walkthrough step expresses, edit the page so that none remains, or verify it by hand, the route an explanation page takes;` becomes `for a user page's claim only another role can observe, edit the page so that none remains, or verify it by hand;`. *(Amended 2026-12-12 by the controller's ruling R-n on Task 4.5's review, its I1, its way out widened by the ruling on that task's re-review 1, its Minor 1, as on DV:534's pair, the conflicting precondition taking the edit-or-verify way out: the After reads `for a user page's claim only another role can observe, or one needing a precondition that cannot stand beside the walkthrough's others, or, for a new walkthrough, beside those proposed, edit the page so that none remains, or verify it by hand;`, and the clause after it, `for one that needs a precondition the walkthrough does not hold, add it to the walkthrough's preconditions:, commit, clear the token and run again`, reads `for one that needs a precondition a walkthrough being extended does not hold and can hold beside its others, add it to the walkthrough's preconditions:, commit, clear the token and run again`.)*
  - **DV:1199** (the feedback handoff's events; the amendment review's Nit): `a claim no walkthrough step expresses, recorded answers taken or walked again,` becomes `a claim no walkthrough step expresses, a claim attested or answered *Not true*, a *Can't tell* answer and why, recorded answers taken or walked again,`. *(Amended 2026-12-13 by the controller's ruling on Task 4.6's re-review 1 (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.6-rereview1.md`), its out-of-scope observation: the After read `a *Can't tell* end and why`; by ruling R-ct1 a walk stopped after a *Can't tell* answer records the token too, and the event names the answer at either end.)*
  - **DV:1215** (the follow-ups): `each claim left unresolved, each claim no walkthrough step expresses, each evidence entry gone at today,` becomes `each claim left unresolved, each claim no walkthrough step expresses that no attested answer resolved, each evidence entry gone at today,`.
  - **DV:1243** and **DV:1255** (the invariants): `or a user unit whose walkthrough is out of shape, holds no step, or is another unit's` becomes `or a user unit whose walkthrough is out of shape, holds no step and no attestation entry, or is another unit's`; and `or a claim no walkthrough step expresses or a marked line the composer's map leaves out, and for nothing else: a walk stopped, blocked or unanswered is recorded with no token, resumable` becomes `or a claim no walkthrough step expresses that is not attestable or a marked line the composer's map leaves out, and for an attestation answered *Can't tell*, whose record commit holds the walkthrough too, and for nothing else: a walk stopped, blocked or unanswered is recorded with no token, resumable`.
- **The return test's held file** (DV:496 and DV:499; the amendment review's I2). DV:499 holds `(mode == "compose") == bool(now)`, which calls any `extend` of a walkthrough of no step `file` before the write condition is reached. The held file gains a key, `attestations_now`, the `attestations` list `walk-check` printed, held to `steps_now`'s form, in `keys` (DV:496): `keys = {"mode", "roles", "steps_now", "attestations_now", "status", "steps", "coverage", "claims"}`; and DV:499's check becomes `(mode == "compose") == bool(now or h["attestations_now"])`, so an `extend` of a walkthrough holding no step but an attestation entry passes it, and one holding neither is still `file`, as WC:49's fault is. **Pinned by T-T14** (Task 4.6).
- **The return test's write condition** (DV:519, inside the program DV:449-532; R-B4). Today `if un or unmapped or not st: why("write")` refuses any spec with no step. It becomes, as a program fragment:
  ```python
  ATT = ("rationale", "off-screen", "timing")   # the attestable classes; other-role and precondition are not
  na = [i + 1 for i, e in enumerate(c) if "uncoverable" in e and e["class"] not in ATT]   # not attestable
  at = [i + 1 for i, e in enumerate(c) if "uncoverable" in e and e["class"] in ATT]       # each a new attestation entry
  a0 = h["attestations_now"][-1] + 1 if h["attestations_now"] else 1
  anew = list(range(a0, a0 + len(at)))                                                    # the numbers those entries take
  if out:
      if na or unmapped or not (st or at): why("write")
  ```
  So `steps: []` passes in `compose` only where every coverage entry is attestable — `entry()` already refuses there a `steps` entry naming no step, since none exists — and in `extend` where nothing is appended but at least one attestable entry is new, the attestation-only case; any entry not attestable, or a line `unmapped` names, is refused as now. The ruling's "and the unit is a user unit" is the program's context: DV runs it only on a user unit's walk (Phase 5), so it tests nothing for it. `entry()` gains `class` beside `uncoverable`, held to the five words, and, in `extend`, `attestation: <n>` naming an entry `walk-check --claims` printed — the coverage entry's `quote` equal to that entry's decoded `claim`, and no `n` named by two coverage entries, each failure unusable *(amended 2026-12-12 by the controller's ruling R-o on Task 4.5's review, its C1; pinned by T-T6b and T-T6c)*, and the coverage entry's `line` equal to that entry's `line`, the line `walk-check --claims` writes beside its `claim` (Task 4.4b), unusable too *(amended 2026-12-12 by the controller's ruling R-q on Task 4.5's re-review 2, which supersedes ruling R-p's refusal, on that task's re-review 1, of a mapped coverage entry whose `quote` another coverage entry of the return carries; pinned by T-T6d and T-T6e)*, and no mapped coverage entry whose `quote` and `line` another coverage entry of the return also carries, unusable too *(amended 2026-12-12 by the controller's ruling on Task 4.5's re-review 3, its Minor 2: two claims of the same text on one line; pinned by T-T6f)*; and each attestation entry the program writes for `walk-new`'s or `walk-attest`'s `--from` carries its claim's coverage `line` as its `line` (Task 4.4b); the composer's `capture` mode is not DV's and is untouched. **Pinned by T-T14** (Task 4.6). Three things around the fragment, each stated in the program (the amendment review's M2):
  - **`entry()` requires `class` beside every `uncoverable`** in DV's modes, `k == {"uncoverable", "class"}`, the class one of the five words, so a return lacking it is `why("coverage")`, never a traceback at `e["class"]`;
  - **the final `print`** gains `"attestable": at, "not_attestable": na, "attestations_appended": anew`, which *Then show* and the composed-steps question read;
  - **in `extend` with no step appended**, `out` is not written — no `{"steps": []}` reaches `walk-append`, which would refuse it — and step 5 runs `walk-attest` alone, its `--from` written by the same program from `at`'s entries; and in `compose`, `spec` carries `"attestations"` beside `"steps"`, `at`'s entries in the form `walk-attest`'s `--from` gives them, so that `walk-new`'s `--from` holds the attestation it needs to take 0 steps and writes the block (Task 4.4; the re-review's Nit 2).
- **Attestable, defined** (R-B3; Task 4.6): *The walk* step 3 gains, after the return test's bullet, the bullet `- **Attestable**: a coverage entry \`uncoverable\` whose \`class\` is \`rationale\`, \`off-screen\` or \`timing\` — a claim no step can observe, which the walker is asked to attest after the last step's question; one whose \`class\` is \`other-role\` or \`precondition\` is **not attestable**, and takes *Then show*'s unresolved exit.` Every DV copy above uses that noun.
- **EC §1's user cell** (the design's words): `**Observation** — a walkthrough step confirms it; a claim no walk can observe — a reason, an effect off the screens, a speed — **attestation**: the person walking states it true, and how they know`.
- **EC §3 (:63):** `observed in a walk on a user page,` becomes `observed or attested in a walk on a user page,` — no comma before "on a user page", as the tree has none (R-A1); the marker phrase itself is untouched, which `case_marker_phrase_pinned` holds.
- **EC and BL, Task 4.4:**
  - **EC:137** (*The record*): `A record is read in a walkthrough's shape, less two keys: a \`captures:\` or a \`stamp:\` is out of a record's shape, \`top-key\`,` becomes `A record is read in a walkthrough's shape, less three keys: a \`captures:\`, a \`stamp:\` or an \`attestations:\` is out of a record's shape, \`top-key\`,`. *(Amended 2026-12-12 by Task 4.4's review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.4-review.md`), the implementer's Departure 8, kept: in EC the same sentence goes on, past the copy's span, `so a record holds steps as they were answered and nothing placed, stamped or attested.`, where it read `nothing placed or stamped.`; the After stands as written.)*
  - **BL:45**, **BL:360** and **BL:11265** (`case_record_shape_refuses_captures_stamp`'s docstring), wrap-insensitive: `A record it reads in a walkthrough's shape less two keys,` becomes `A record it reads in a walkthrough's shape less three keys,`; `A record is read in a walkthrough's shape less two keys, captures: and stamp: each top-key there,` becomes `A record is read in a walkthrough's shape less three keys, captures:, stamp: and attestations: each top-key there,`; and `A record's shape is a walkthrough's less two keys: a captures: or a stamp: is out of it, top-key,` becomes `A record's shape is a walkthrough's less three keys: a captures:, a stamp: or an attestations: is out of it, top-key,`.
  - **BL:427-428** (`align`; the controller's smaller item), wrap-insensitive: `so that walk-new's --from serves as a left list unchanged: 1 to 200 entries,` becomes `so that walk-new's --from serves as a left list unchanged wherever it holds a step, as a capture's always does: 1 to 200 entries,`.
- **EC §6, two new lines** (the design's words):
  - `NEVER record an attestation without its basis.`
  - `NEVER ask to attest a claim a step can express, or one another role's walk or a precondition would let a step express.`
- **BF §3's `drafted → verified` row (:113):** `a user page's claims observed in a walk,` becomes `a user page's claims observed or attested in a walk,`.
- **BKR:21:** `once every claim on the page is resolved` becomes `once every claim on the page is resolved, observed or attested`; `A walk ending without the move takes no token` becomes `A walk ending without the move takes no token, save an attestation answered *Can't tell*`.
- **DC:1508 and DC:1960** ("DC:1700 and DC:1924's clause" at plan time, the account line no step expresses), each gaining the clause: `**each account line no step expresses**: each coverage entry \`uncoverable\` names, by its line, with its quote and why,` becomes `**each account line no step expresses**: each coverage entry \`uncoverable\` names, by its line, with its quote and why — once the page is drafted, /docs-workflows:docs-verify asks the person walking to attest such a claim where it is a reason, an effect away from the screens or a speed —`; and `<each account line no step expresses: each uncoverable entry, by its line, with its quote and why, and each line outside any item, by its number>` becomes `<each account line no step expresses: each uncoverable entry, by its line, with its quote and why, and each line outside any item, by its number; once the page is drafted, /docs-workflows:docs-verify asks the person walking to attest such a claim where it is a reason, an effect away from the screens or a speed>`.
- **DC:1730's sentence** (DC:1700 at plan time; the design's words): `which \`walk-new\` writes only of 1 to 200 steps:` becomes `which \`walk-new\` writes only of 1 to 200 steps where it holds no attestation, as a capture's never does:`.
- **WC, Task 4.5** (R-B1: `class` in `compose` and `extend` alone):
  - **WC:3** (the description, from its first word to the sentence before its pin sentence, `The orchestrator pins it to the §2 Opus reasoning chain.`, which stands): `Composes a walkthrough of the five verbs navigate, click, type, select and wait: for /docs-verify, one observing a user page's claims, whole in compose or only the missing steps in extend; for /docs-capture, in capture, the steps a person's account of a process says and nothing more. Returns the steps and a coverage map giving each claim or account line its covering steps, or why no step can express it. It reads its handoff, the page or the account, and the evidence contract alone, never code or an image, and writes nothing.` becomes `Composes a walkthrough of the five walk verbs: for /docs-verify, one observing a user page's claims, whole in compose or only the missing steps in extend; for /docs-capture, in capture, the steps a person's account of a process says and nothing more. Returns the steps and a coverage map giving each claim or account line its covering steps, or why no step can express it — with its class, for /docs-verify — or, in extend, the attestation entry that states it. It reads no code or image, and writes nothing.`. *(Amended 2026-12-12 by the controller's ruling on Task 4.5's report, its concern 1: the After read `Returns the steps and a coverage map giving each claim or account line its covering steps, or why no step can express it — with its class, for /docs-verify — or, in extend, the attestation entry that states it.`, in place of the `Returns` sentence alone, which took the description from 587 to 676 characters, past `validate-catalog`'s 600-character warning for an agent's own description; the verbs' names and the read sentence are trimmed, to 565, the pin sentence that five agents share kept.)*
  - **WC:49** (*Entry validation*): `in \`extend\`, \`walkthrough\` holds no step: the command routes a walkthrough with no step before it dispatches you, so one that reaches you to extend is a fault, never a file to number from;` becomes `in \`extend\`, \`walkthrough\` holds no step and no attestation entry: the command routes such a walkthrough before it dispatches you, so one that reaches you to extend is a fault, never a file to number from — one holding no step but an attestation entry is extended, your steps numbered from 1;`.
  - **WC:72** (Method step 5): `never a step that would pass whatever the product does. So, each in its coverage entry:` becomes `never a step that would pass whatever the product does. So, each in its coverage entry — in \`compose\` and \`extend\` with its bullet's word as \`class\`, and in \`capture\` with no \`class\`:`; and each bullet's opening — `- a statement of rationale or design` becomes `- \`rationale\` — a statement of rationale or design`; `- a claim about what happens away from the product's screens` becomes `- \`off-screen\` — a claim about what happens away from the product's screens`; `- a claim about time, speed or load` becomes `- \`timing\` — a claim about time, speed or load`; `- a claim only a role other than the walkthrough's could observe` becomes `- \`other-role\` — a claim only a role other than the walkthrough's could observe`; `- in \`extend\`, a claim that needs a precondition` becomes `- \`precondition\` — in \`extend\`, a claim that needs a precondition`. *(Amended 2026-12-12 by the controller's ruling R-n on Task 4.5's review, its I1: class 5 is a claim of either mode, so the last bullet, whole, reads `- \`precondition\` — a claim that needs a precondition no step of the five can bring about, the reason naming it: in \`extend\`, one the walkthrough does not hold; in \`compose\`, one that cannot stand beside the preconditions you propose for the page's other claims, since they conflict — of preconditions that conflict, you propose the set that stands together which most of the page's claims need (step 6). In \`compose\`, a claim needing a precondition that can stand beside them takes it among the preconditions you propose, and a step (step 6).`, in place of this pair's After and the rest of its line; its clause on preconditions that conflict is the ruling on that task's re-review 1, its Minor 2, made a set by the ruling on its re-review 2 (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.5-rereview2.md`), its Minor 3.)*
  - **WC:143** (*Output*'s block): after the line `    uncoverable: "<why>"            # in place of steps`, two lines: `    class: rationale | off-screen | timing | other-role | precondition   # compose and extend, beside uncoverable; never in capture` and `    attestation: <n>                # extend: in place of steps, the existing attestation entry that states the claim`. *(Amended 2026-12-12 by the controller's ruling on Task 4.5's re-review 1, its out-of-scope observation on WC:149: the second line's comment reads `# extend: in place of steps, or of uncoverable and class, the existing attestation entry that states the claim`, as *Method* step 5 has it.)*
  - **WC:152**, after the `preconditions` bullet, a new bullet: `- **\`class\`**, in \`compose\` and \`extend\` alone, stands beside each \`uncoverable\`: the word of the *Method* step 5 bullet its reason fits. **A coverage entry in \`capture\` holds no \`class\`**, since \`/docs-workflows:docs-capture\`'s return tests admit no key in an entry beyond \`quote\`, \`line\` and one of \`steps\` and \`uncoverable\`.` — **the sentence Task 4.10 holds, by `command grep -F`, to pin the scope**.
- **BF, FH, Task 4.7:**
  - **BF:119:** `every claim resolved — walked on a user page, read on an engineering page —` becomes `every claim resolved — walked or attested on a user page, read on an engineering page —`; and `as an \`explanation\` page usually is, whose rationale no walk observes,` becomes `as a page holding a claim only another role can observe is,`.
  - **BF:132:** `once every claim on the page was observed in a walk or read in the code` becomes `once every claim on the page was observed or attested in a walk or read in the code`.
  - **BF:148**, after F7's pair on it: `and the token is committed in the run's \`record\` commit, which holds this file alone. In this increment it records three cases:` becomes `and the token is committed in the run's \`record\` commit, which holds this file alone, save the fourth case's, which holds the walkthrough too. In this increment it records four cases:`; `and, on a user page, a claim no walkthrough step can express, or one carrying a marker that the composer's map leaves out, found before anything is written to the walkthrough.` becomes `on a user page, a claim no walkthrough step can express that is not attestable — one only another role can observe, or one needing a precondition the walkthrough does not hold — or one carrying a marker that the composer's map leaves out, found before anything is written to the walkthrough; and a claim its walker was asked to attest and answered *Can't tell*, every record of whose walk carries the token.`; and `— a step unanswered or \`blocked\`, the operator stopping, a later gate failing — writes no token:` becomes `— a step unanswered or \`blocked\`, the operator stopping, a later gate failing — writes no token, save that fourth case:`; and its way out (the amendment review's Nit): `commit, clear the token and run \`/docs-verify\` again — or verify the page by hand` becomes `commit, clear the token and run \`/docs-verify\` again, or, for the fourth case, clear it once what was lacking is at hand, the next run asking again only what that walk left open: each claim answered *Can't tell* or not reached, and each step left to walk again — or verify the page by hand`. *(Amended 2026-12-13 by the controller's rulings R-ct1 and R-ct2 on Task 4.6's review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.6-review.md`), its Importants 1 and 2, as Task 4.6's fix round 1 reported: the After read "which ends the walk", false where a *Stop* after that answer records the walk, which carries the token too; and "the next run asking only that claim", false with two such answers or a step left to walk again.)*
  - **FH:178** (§6.3 step 1): `for the \`record\` commit of a user unit's walk, and for its \`prepare\` commit;` becomes `for the \`record\` commit of a user unit's walk — with the backlog too where that commit's edit wrote \`claims-unresolved\`, where an attestation of the walk was answered *Can't tell* — and for its \`prepare\` commit;`. *(Amended 2026-12-13 by the controller's ruling on Task 4.6's re-review 1 (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.6-rereview1.md`), its out-of-scope observation: the After read `at an attestation answered *Can't tell*`, which reads as one point in the walk; by ruling R-ct1 every record of such a walk takes the token.)*
  - **FH:226** (§6.6): `or, for a walk's record, no token,` becomes `or, for a walk's record, no token, save where an attestation of the walk was answered *Can't tell*, whose claim and reason it names with the token,`. *(Amended 2026-12-13 by the controller's ruling on Task 4.6's re-review 1 (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.6-rereview1.md`), its out-of-scope observation: the After read `save at an attestation answered *Can't tell*`, which reads as one point in the walk; by ruling R-ct1 every record of such a walk takes the token.)*
- **UB, Task 4.7:** **UB:186** (§3.4's validation; the amendment review's M6): `a \`coverage\` entry carries no \`steps\`, or names a step no \`answers.steps\` entry gives` becomes `a \`coverage\` entry carries neither \`steps\` nor \`attestation\`, or names a step no \`answers.steps\` entry gives, or an attestation no \`answers.attestations\` entry gives`.
- **The pages, the rules and the family map, Task 4.8** (R-B3; user pages carry no `§` and no design id, check 25):
  - **The `/docs-verify` page:** :13 — `You see every step it proposes, and then one question, the composed-steps question, lists them again and asks whether to write them, before any is written: *Cancel* writes nothing and ends the run, the unit still \`drafted\`; where no step would be written — it proposes none, or a claim no step can observe, or a marked claim its map leaves out, ends the run's work first, as *The walk* below says — the question is not asked. The question takes the steps whole: to decline some once they are written, answer *Stop* at the first step,` becomes `You see every step it proposes, and every claim no step can observe that the run will ask you to attest, and then one question, the composed-steps question, lists them again and asks whether to write them, before any is written: *Cancel* writes nothing and ends the run, the unit still \`drafted\`; where nothing would be written — it proposes no step and adds no claim to attest, or a claim only another role can observe, one needing a precondition the walkthrough does not hold, or a marked claim its map leaves out, ends the run's work first, as *The walk* below says — the question is not asked. The question takes them whole: to decline some once they are written, answer *Stop* at the walk's first question,`; and `Then the run asks you about each step in turn, and writes each answer into the walkthrough the moment you give it.` becomes `Then the run asks you about each step in turn, then about each claim to attest, and writes each answer into the walkthrough the moment you give it.`; :67 (the diagram's edge label, quoted, so the mermaid gate passes it) — `|"a claim unresolved, or one no step can express — the record commit"|` becomes `|"a claim unresolved, one only another role can observe, or Can't tell — the record commit"|`; :114 — `and any claim no step can observe. **A claim no step can observe** — why the product is as it is, what happens away from its screens, how fast it is or how it behaves under load, what only another role sees, or, for a walkthrough being extended, what needs a precondition it does not hold — ends the run's work on the unit before anything is written to the walkthrough:` becomes `and any claim no step can observe. **A claim no step can observe** — why the product is as it is, what happens away from its screens, how fast it is or how it behaves under load — is asked after the walk, one question per claim: is it true, as you know the product, and how do you know; your answer and that basis are written into the walkthrough, which is committed, and published wherever the repository is. **A claim only another role sees**, or **one needing a precondition the walkthrough does not hold** — or, for a new walkthrough, cannot hold beside the others it needs — ends the run's work on the unit before anything is written to the walkthrough:` *(Amended 2026-12-14 by the controller's ruling on Task 4.8's review, accepting the form ruling R-n gave this After, as the note below says: the precondition class is a claim of either mode, and for a new walkthrough one whose precondition cannot stand beside the others it needs.)*; and `An *explanation* page states the product's rationale, so this is where it usually ends: verify such a page by hand, as [The documentation route](../docs-workflow.md) says. Otherwise, where the run will write steps, the composed-steps question lists every one of them` becomes `An *explanation* page states the product's rationale, so its claims are usually asked after the walk for you to attest, and its walkthrough may hold no step at all. Unless the run ended as above, where it will write steps or claims to attest, the composed-steps question lists every one of them`; and its label (concern 2): `and asks whether to write them: *Write these steps and walk*, or *Cancel*,` becomes `and asks whether to write them: *Write these steps and walk* — *Write these entries and walk* where it proposes no step, or *Cancel*,`; :117 (F7, above); :122 — `The composer runs and its steps are shown as above, and a claim no step can observe, or a marked claim its map leaves out, ends the unit the same way, with only the backlog's record committed. Where the run will write steps,` becomes `The composer runs and its steps are shown as above, and a claim only another role can observe, one needing a precondition the walkthrough does not hold, or a marked claim its map leaves out, ends the unit the same way, with only the backlog's record committed. Where the run will write steps or claims to attest,`, and its label: `asks whether to write them: *Write these steps and prepare the walk*, or *Cancel*,` becomes `asks whether to write them: *Write these steps and prepare the walk* — *Write these entries and prepare the walk* where it proposes no step, or *Cancel*,`; :129, after F7's pair, a new checklist bullet before `- then: commit that file alone, on that branch, and run \`/docs-verify <unit-id>\`.`: `- each claim to attest, by its line and quote, its class and why no step can observe it, and how to record your answer: a line on its entry, at the indent of its other keys — \`result: { outcome: attested, basis: "<how you know>" }\` where the claim holds, as you know it, the basis saying what you checked, where, and as which role; \`result: { outcome: differs, observed: "<what is true>" }\` where it does not; or \`result: { outcome: blocked, note: "<why>" }\` where you cannot tell — written as a step's answer is; each text, the basis among them, is written into the walkthrough, which is committed, and published wherever the repository is, and an entry left with no result, a \`blocked\` one, an \`attested\` one with no basis and a \`differs\` one with no observed text are asked again by the run that takes the answers;` *(Amended 2026-12-14 by the controller's ruling on Task 4.8's review, accepting the bullet's mirror of the prepare's checklist bullet that the task's brief asked for (R-ct4): the bullet gives the claim's class and why no step can observe it, what each answer is written for, and every entry asked again — none, `blocked`, `attested` with no basis, `differs` with no text — as DV's prepare checklist does.)* (M5); :132 (M5): `and walks with you each step left unanswered, \`blocked\`, or \`differs\` without its text.` becomes `and walks with you each step left unanswered, \`blocked\`, or \`differs\` without its text, and asks each claim left unanswered, \`blocked\`, or answered without its basis or its text. Two claims in the same words on one line, such as two cells of one table row, are never matched to an answer, and both are asked on every run.` *(Amended 2026-12-14 by the controller's ruling on Task 4.8's review, accepting its departure 4: "left unattested" would take in a claim answered *Not true* with its text, which no run asks again; the run asks again a claim with no answer, a `blocked` one, an `attested` one with no basis and a `differs` one with no text.)* (its last sentence added 2026-12-12 by the controller's ruling on Task 4.5's re-review 4, its Minor 2; the design's F8-D2 records that the run-time sentences of the ordinary case stand); :145, after F7's pair — `On a user page, a claim no step can observe takes the same token,` becomes `On a user page, a claim only another role can observe, or one needing a precondition the walkthrough does not hold, takes the same token,`; and `commits the walkthrough with every answer given, and no token, so \`/docs-verify <unit-id>\` takes those answers and walks the rest.` becomes `commits the walkthrough with every answer given, and no token, so \`/docs-verify <unit-id>\` takes those answers and walks the rest — save where you answered *Can't tell* to a claim you were asked to attest, which takes the token too, the backlog committed with the walkthrough: clear it once what you lacked is at hand, and the next run asks again only what that walk left open: each claim answered *Can't tell* or not reached, and each step left to walk again.`; :164 (*Failure modes*) — `it holds no step,` becomes `it holds no step and no claim to attest,`; :188 (*Limits*) — `- **A user page holding any claim no step can observe** — a sentence of rationale is one — cannot be verified by this command:` becomes `- **A user page holding a claim only another role can observe**, or one needing a precondition the walkthrough does not hold, cannot be verified by this command:`. *(Amended 2026-12-12 by the controller, after Task 4.4's re-review 1: by R-j, a `differs` answer with no observed text is asked again too.)* *(Amended 2026-12-12 by the controller's ruling R-n on Task 4.5's review, its I1: class 5 is a claim of either mode — for a new walkthrough, one whose precondition cannot stand beside the others it needs. In :114's After, `**A claim only another role sees**, or, for a walkthrough being extended, **one needing a precondition it does not hold**,` reads `**A claim only another role sees**, or **one needing a precondition the walkthrough does not hold** — or, for a new walkthrough, cannot hold beside the others it needs —`. The page's three ways out by adding the precondition, which no pair here changes, hold only for one a walkthrough being extended can hold beside its others (the ruling on that task's re-review 1, its Minor 1): adding a precondition that cannot stand beside the walkthrough's others, or, for a new walkthrough, which the run never writes, beside those proposed, is no way out, so its claim takes the design's edit-or-verify way out (F8-D1, its R-n line), the page edited so that none remains or verified by hand, as :188 gives it. So :145's `where the claim needs a precondition the walkthrough does not hold, add it to the walkthrough's \`preconditions:\`, commit, clear the token and run again` reads `where the claim needs a precondition a walkthrough being extended does not hold and can hold beside its others, add it to the walkthrough's \`preconditions:\`, commit, clear the token and run again`; :114's `For a claim that needs a precondition, add it to the walkthrough's \`preconditions:\`` reads `For a claim that needs a precondition a walkthrough being extended does not hold and can hold beside its others, add it to the walkthrough's \`preconditions:\``; and :188's `or, for a claim needing a precondition the walkthrough does not hold, add the precondition there` reads `or, for a claim needing a precondition a walkthrough being extended does not hold and can hold beside its others, add the precondition there`. The Afters at :122 and :188, `one needing a precondition the walkthrough does not hold`, stand: a new walkthrough, never written, holds none.)* *(Amended 2026-12-13 by the controller's ruling R-ct2 on Task 4.6's review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.6-review.md`), its Important 2: :145's second After ended `and the next run asks only that claim.`, false with two claims answered *Can't tell*, with a step left to walk again, or with a *Stop* after *Can't tell*, whose record takes the token too by its ruling R-ct1, as that After's "which takes the token too" already says of any walk with such an answer. It reads "that walk", the walk that ends without the move, which the sentence names; Task 4.8 applies it.)* *(Amended 2026-12-14 by the controller's ruling on Task 4.8's review, its M6: :13's After read "it proposes no step and finds no claim to attest", which is false in `extend`, where a claim an existing attestation entry states is asked after the walk though nothing is written for it (DV Phase 3, *The walk's consent*: "the walk adds no entry"); it reads "adds no claim to attest". The After also carries Task 4.8's departure 1, which that review accepted: the precondition class, as R-n names it.)*
  - **`docs/docs-workflow.md`:** :45 — `the verify node carries one for a page its command cannot verify, such as an explanation page.` becomes `the verify node carries one for a page its command cannot verify, such as one holding a claim only another role can observe.`; :217, beside F7's pair on it — `on a user page, no step can observe it, a sentence of rationale among them, or the composer's map leaves out a claim that carries a marker —` becomes `on a user page, only another role can observe it, or a walkthrough cannot for want of a precondition it does not hold or, being new, cannot hold beside its others, or the composer's map leaves out a claim that carries a marker —` *(Amended 2026-12-14 by the controller's ruling on Task 4.8's review, accepting the form ruling R-n gave this After, as the note after it says: a walkthrough cannot observe a claim for want of a precondition it does not hold, or, being new, cannot hold beside its others.)* *(amended 2026-12-12 by the controller's ruling R-n on Task 4.5's review, its I1: this After reads `on a user page, only another role can observe it, or a walkthrough cannot for want of a precondition it does not hold or, being new, cannot hold beside its others, or the composer's map leaves out a claim that carries a marker —`; and, by the ruling on that task's re-review 1, its Minor 1, the same sentence's way out, `or, for one a walkthrough being extended cannot observe for want of a precondition, add it to the walkthrough's \`preconditions:\``, reads `or, for one a walkthrough being extended cannot observe for want of a precondition it can hold beside its others, add it to the walkthrough's \`preconditions:\``, since a precondition that cannot stand beside the walkthrough's others, or, for a new one, beside those proposed, takes the sentence's other ways out, the design's edit-or-verify way out)*; `**An explanation page** states the product's rationale, which no walk observes, so this is where it usually ends: verify it by hand.` becomes `**An explanation page** states the product's rationale, which no walk observes, so the run asks you to attest each such claim after the walk, with how you know it; an answer that you cannot tell still lets you answer the claims after it, asks for no screenshot, and ends the run with the same token, the walkthrough committed with your answers.` *(Amended 2026-12-14 by the controller's ruling on Task 4.8's review, accepting its departure 5: by ruling R-ct1 an answer that you cannot tell still lets you answer the claims after it and asks for no screenshot, as DV step 6 says, before it ends the run with the token.)*; and `the run commits the walkthrough with every answer given, and no token, unless the walkthrough changed under it` becomes `the run commits the walkthrough with every answer given, and no token — save the *Can't tell* answer above — unless the walkthrough changed under it`.
  - **The `/docs-write` page :11:** `A page it cannot verify, such as an explanation page, which usually holds rationale no walk observes, or one it refuses,` becomes `A page it cannot verify, such as one holding a claim only another role can observe, or one it refuses,`.
  - **`docs/reference/docs-backlog.md`:50:** `— walked with you on a user page, read in the code on an engineering page —` becomes `— walked with you, or attested by you, on a user page, read in the code on an engineering page —`; `Where a claim on that page does not resolve — on a user page, one no step of a walk can observe —` becomes `Where a claim on that page does not resolve — on a user page, one only another role can observe, one needing a precondition the walkthrough does not hold, or one you could not attest —` *(Amended 2026-12-14 by the controller's ruling on Task 4.8's review, accepting its departure 1: a claim needing a precondition the walkthrough does not hold is the other class that is not attestable (R-n), and takes the same exit.)*; and `a page \`/docs-verify\` cannot verify, such as an explanation page, which usually holds rationale no walk observes, is verified by hand:` becomes `a page \`/docs-verify\` cannot verify, such as one holding a claim only another role can observe, is verified by hand:`; and :58 (M5, BF:132's mirror): `once every claim was walked or read` becomes `once every claim was walked, attested or read`.
  - **`docs/roles-and-phases.md`:23:** `a page it cannot verify, such as an explanation page, and a release version's` becomes `a page it cannot verify, such as one holding a claim only another role can observe, and a release version's`.
  - **`docs/workflow.md`:** :3 — `or, for a page it cannot verify, such as an explanation page, to a person.` becomes `or, for a page it cannot verify, such as one holding a claim only another role can observe, to a person.`; :81 — `verifying a page it cannot verify, such as an explanation page, and publishing any page stay manual.` becomes `verifying a page it cannot verify, such as one holding a claim only another role can observe, and publishing any page stay manual.`.
  - **The docs-workflows `README.md`:22:** `verifying by hand a page \`/docs-verify\` cannot (an explanation page, say, which usually holds rationale no walk observes),` becomes `verifying by hand a page \`/docs-verify\` cannot (one holding a claim only another role can observe, say),`.
  - **`docs/reference/docs-evidence.md`:15** (EC:23's mirror): `| A claim is settled by | **Looking** — a walkthrough step confirms it | **Reading the code** |` becomes `| A claim is settled by | **Looking** — a walkthrough step confirms it; a claim no walk can observe — a reason, an effect away from the screens, a speed — **attesting**: the person walking says it is true, and how they know | **Reading the code** |`.
  - **BKM:21** (`/docs-verify`'s map line), before Task 4.8 adds the attestation questions, the *Can't tell* end and F7's verbs to it in its arrow form: `unresolved (a claim no step expresses, or a marked line the map leaves out: the record commit below, the walkthrough untouched) | [the composed-steps question, where steps will be written,` becomes `unresolved (a claim no step expresses that is not attestable, or a marked line the map leaves out: the record commit below, the walkthrough untouched) | [the composed-steps question, where steps or attestation entries will be written,`.
  - **`plugins/workflows-core/docs/family-map.md`:202** (R-B3; the F8 form's one `workflows-core` edit, `<W4>`): `Verifying a page it cannot verify, such as an explanation page, and publishing any page stay manual,` becomes `On a user page it asks you to attest each claim no walk can observe — a reason, an effect away from the screens, a speed — with how you know it, so an explanation page can reach \`verified\` too. Verifying a page it cannot verify, such as one holding a claim only another role can observe, and publishing any page stay manual,`.
- **Where Task 4.1 drops a class from the attestable set**, every wording above that lists the attestable classes, or the ones that are not, takes the classes that remain: EC §1's cell and its mirror, `docs/reference/docs-evidence.md`:15; DV:236's unresolved clause; the `ATT` set; DC:1508 and DC:1960's clause; WC's *Output* line and Method step 5's words; the `/docs-verify` page's :114 and the family map's sentence; every "only another role can observe", which then names the dropped class's claims too; and the question's text, its prompts unchanged.
- **The prepare's checklist head:** `- **How to record each attestation entry's result**: one line on the entry, at the indent of its keys — four spaces in a walkthrough this command wrote — \`result: { outcome: attested, basis: "<how you know>" }\` where the claim holds, as you know it, the basis saying what you checked, where, and as which role; \`result: { outcome: differs, observed: "<what is true>" }\` where it does not; or \`result: { outcome: blocked, note: "<why>" }\` where you cannot tell — the text on that one line, inside its double quotes, each \`\\` in it written \`\\\` and each \`"\` written \`\"\`. Each text, the basis among them, is written into the walkthrough, which is committed, and published wherever this repository is. An entry left with no result, a \`blocked\` one, an \`attested\` one with no basis and a \`differs\` one with no observed text are asked again by the run that takes the results.` *(Amended 2026-12-12 by the controller, after Task 4.4's re-review 1 (its new Minor): by R-j, `walk-check` lists a `differs` attestation answer with no observed text, and EC:226 asks it again, so this After names it too.)* *(Amended 2026-12-13 by the controller's ruling R-ct4 on Task 4.6's review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.6-review.md`), its Important 4: this After is the bullet Task 4.6 landed in *The prepare* step 4's checklist, after *How to record each step's result*, byte for byte, each backtick in it written here as an escaped backtick. It follows the step bullet's form and names, beside the earlier After's two cases, an entry left with no result and a `blocked` one, which the run that takes the results also asks again. The earlier After read `Attestations — under each entry, record one result: { outcome: attested, basis: "<how you know>" }, { outcome: differs, observed: "<what is true>" } or { outcome: blocked, note: "<why you cannot tell>" }. An \`attested\` result without its basis, or a \`differs\` result without its text, is asked again.` Task 4.8's checklist bullet on the `/docs-verify` page mirrors this one.)*

#### F9 — the outline's containers and the separator (Tasks 4.7b, 4.8, 4.9)

*Added 2026-12-12 by the maintainer's decision MD10. Each pair is at `cf8d07c8b`, its file unchanged at `db53c09c0`, and is taken on both forms.*

- **BL's docstring, its `release-drafts` paragraph (Task 4.7b).** Each change is rewrapped to the docstring's width.
  - Before: "alone on the line, where no paragraph is open, as CommonMark reads one, its list items and block quotes unread (_rd_para)."
  - After: "alone on the line past its containers' markers, where no paragraph is open and the line is no paragraph's lazy continuation, as CommonMark reads both (_RdBlocks)."
  - After "and none inside a block opens a fence or another block.", insert: "A section's lines are read in CommonMark 0.31.2's block structure (_RdBlocks; F9-D1): its block quotes, lists and list items, each item's content column -- the marker's own indentation, its width and the 1 to 4 columns after it, or 1 where 5 or more or none follow -- and the leaf open in the deepest; a tab to the next multiple of four, one a marker takes in part counted by the columns it leaves; a blank line closing the outermost open block quote with all inside it, and the deepest list item where it holds no block; a line blank past the block quote markers it continues read as a blank line by the containers inside them, down to the next open block quote; a list outliving its last item until a line that is neither blank nor an item of its kind; and a lazy line, one that fails to continue at least one container and opens no block where a paragraph is the deepest leaf, continuing that paragraph and closing nothing. Each rule above holds inside a list item or a block quote too, its three columns counted from the container's content, but no line inside one is a heading, a scope comment or a marker of the outline, and a fence, indented code or a raw HTML block opened inside one ends where CommonMark ends it, at the latest with its container. The model counts its steps -- one a line; one a container a line that is not blank tries to continue, the first it fails included; one more on a blank line or on such a blank rest; one a pass of the block-start loop; one a character each cursor scan reads, the one it stops at included; and one a character a line's text is copied out -- which the self-test holds to 32 a byte on its five texts."
  - Before: "or an HTML comment of another kind whose first line holds no -->, at that line, since a # line inside it would be read as a heading; and html, a raw HTML block of another kind, at its first line, that holds a heading or a scope comment's or a marker's first line, which CommonMark reads as the block's text, or, of type 1 or 3 to 5, is left open at the file's end, since it would run on into the page after it."
  - After: "or an HTML comment of another kind whose first line holds no -->, at that line, at any depth, since a # line inside it would be read as a heading, and inside a list item or a block quote its container ends it before its -->; html, a raw HTML block of another kind, at its first line, at any depth, that holds a line which, past at most three columns of its container's content, is a heading or a scope comment's or a marker's first line, which CommonMark reads as the block's text, or, of type 1 or 3 to 5, ends before its end condition -- at the file's end, or where the list item or block quote holding it ends -- since its element would stay open on the page after it; and nested, a scope comment's or a marker's first line where CommonMark opens a comment block with it inside a list item or a block quote, at that line, since /release-notes writes each outside every container."
- **BL's docstring, the `--version-index` body sentence (BL:783 at `cf8d07c8b`; Task 4.7b).**
  - Before: "a blank line before each, and each draft's lines byte for byte, its last given a \n where it has none: no version heading, no title line, nothing else."
  - After: "a blank line before each, and after that blank line, before a draft whose first line would otherwise be read on inside a list or indented code the draft before it in that section leaves open, the line <!-- --> and another blank line (F9-D4); directly after a draft that leaves a fenced code block open inside a list item, the line <!-- -->, before the next draft's blank line or the next section's, such a draft running on through the blank lines after it, which are that block's text; and each draft's lines byte for byte, its last given a \n where it has none: no version heading, no title line, nothing else."
- **`_rd_entry`'s docstring (BL:7319 at `cf8d07c8b`; Task 4.7b).**
  - Before: "then each of its drafts, a blank line before each."
  - After: "then each of its drafts, a blank line before each, and after that blank line, before a draft _rd_joins finds would be read on inside what the draft before it in that section leaves open, the line <!-- --> and another blank line; and directly after a draft whose tail is a fence its list item leaves open, the line <!-- -->, before the next draft's blank line or, after a section's last draft, the next section's."
  - `_rd_drafts`' docstring names `head` and `tail`, and says a draft whose tail is a fence its list item leaves open runs on through the blank lines after it, up to the next scope comment, marker or the section's end.
- **DW:202 (Task 4.7b):** `"fence", "comment", "html"):` becomes `"fence", "comment", "html", "nested"):`.
- **DW:659, the release page's build-failure line (Task 4.7b).**
  - Before: "where it lies elsewhere — a frontmatter field the build requires that the page does not carry, or an entry the run added — write this version's page by hand."
  - After: "where it lies elsewhere — a frontmatter field the build requires that the page does not carry, a `<!-- -->` line the program wrote between two drafts, or an entry the run added — write this version's page by hand."
- **RNT §1, the levels paragraph (:22–32; Task 4.8).** Insert after "…never lands inside the next.", rewrapped to the file's width: "Each of the three is an ATX heading as CommonMark 0.31.2 reads one at the file's top level — never a `#` line inside a fenced code block, an HTML comment, a raw HTML block, a list item or a block quote — and an underlined (setext) heading is none of them." `release_drafts_rnt_pinned`'s held phrases all stay in that paragraph.
- **RNT:122, its last sentence (Task 4.8).** Replace "**The outline models no list item or block quote**: … or text left off." with:
  "**List items and block quotes are read as CommonMark 0.31.2 reads them**: `release-drafts` follows which lines each list item and block quote holds — a block quote's by their `>`, a list item's by their indentation to its content, a paragraph's lazy continuation lines among them — and each rule above holds inside one too, its three columns counted from the item's or the quote's content, so a fenced or raw HTML block opened there ends where CommonMark ends it, at the latest where the item or the quote ends. **No line inside a list item or a block quote is a heading, a scope comment or a marker of this outline**: an ATX heading there — `# 2.0`, `## Fixes` or `#### Note` — is draft text, at any level. Three things there are refused: a line with which CommonMark opens a comment block that is a scope comment's or a marker's first line (`nested`, at that line), since `/docs-workflows:release-notes` writes each at the start of a line, outside every list item and block quote — inside a fenced or indented code block such a line is text, and inside a raw HTML block or an unclosed comment that block or comment is refused first; a raw HTML block that runs to the line holding its end — `<pre`, `<script`, `<style`, `<textarea`, `<?`, `<!` and a letter, `<![CDATA[` — and ends before it, where the item or the quote ends (`html`, at the block's first line); and an HTML comment of another kind whose first line holds no `-->` (`comment`), which CommonMark ends with its container before its `-->`, refused even where its `-->` comes first, one rule at every depth. **A version's page keeps its drafts apart**: it joins a section's drafts one blank line apart, and on the page, unlike in this file, a list or indented code goes on past that blank line, so where a draft would be read on inside the list or the indented code the draft before it leaves open — its first line indented at least to the content of that list's open item, where the item holds a block; or opening an item of that list's kind, the same bullet or the same ordered delimiter; or indented code after indented code — `release-drafts` writes the line `<!-- -->` and a blank line before that draft, which ends the list or the code block; and where a draft leaves a fenced code block open inside a list item, where the blank line would be that block's text, it writes `<!-- -->` directly after the draft, keeping the blank lines the draft ends with; so each draft renders on the page as it renders here."
- **docs-audit.md:160 (Task 4.8).**
  - Before: "and no `#` line inside a fenced code block, an HTML comment or a raw HTML block is a heading, as `release-drafts` takes none there, so a `# 2.0` in a draft's code sample files nothing under `2.0`"
  - After: "and no `#` line inside a fenced code block, an HTML comment, a raw HTML block, a list item or a block quote is a heading — each read as CommonMark reads it — as `release-drafts` takes none there, so a `# 2.0` in a draft's code sample, or in a bullet's text, files nothing under `2.0`"
- **The `/docs-write` page :115, *Outputs*' release-page bullet (Task 4.8).** After "…with no scope comment and no draft a later one superseded.", insert: "Where two drafts would otherwise run together on the page — a draft indented under a list item the one before it leaves open, a list item with the same bullet or numbering style as the list the one before it ends in, or indented code after indented code — the body holds the line `<!-- -->` between them, which keeps each draft on the page as it renders in its file; it also follows directly a draft whose bullet ends inside a code sample it leaves unclosed, so the sample does not take the blank line after it. Removing that line, by hand or with a formatter, rejoins the two drafts, or gives the sample that blank line."
- **The `/docs-write` page :129, the parenthesis (Task 4.8).**
  - Before: "(an HTML comment of your own that opens a line of a section and does not close on that line lies outside it, since a heading inside it would be read as one, and so does a raw HTML block — `<pre>` or `<div>`, say — that holds a heading, a scope comment or a marker, or one that runs to its closing tag or marker, as `<pre>` does, and finds none before the file's end)"
  - After: "(an HTML comment of your own that opens a line of a section, or of a list item or a block quote in one, and does not close on that line lies outside it, since a heading inside it would be read as one, or its list item or block quote would end it before its `-->`; so does a raw HTML block — `<pre>` or `<div>`, say — that holds a heading, a scope comment or a marker, or one that runs to its closing tag or marker, as `<pre>` does, and finds none before the file's end, or before the end of the list item or block quote holding it; and so does a scope comment or a superseded note's marker inside a list item or a block quote)"
- **The `/docs-write` page :183 (Task 4.8):** the bullet "**A list item or a block quote can make a version's page differ from the rendered drafts.** …" is deleted. *Limits*' release list keeps its other four bullets, and no sentence counts them.
- **CHANGELOG `<X4>`, under *Fixed* (Task 4.9):**
  "- **OUTLINE-CONTAINERS — `release-drafts` reads list items and block quotes as CommonMark 0.31.2 does** (`scripts/backlog-lines.py` `release-drafts`; `commands/docs-write.md` unit test 9's program and its release page's build-failure line; `references/release-note-types.md` §1; `commands/docs-audit.md` Phase 2.5 step 4; `docs/commands/docs-write.md`). A fenced or raw HTML block inside a list item or a block quote now ends where CommonMark ends it, and no line inside one is a heading, a scope comment or a marker of the outline, so a code sample under a bullet holding a `#` line is drafted as the rendered drafts show it, where 1.53.0 refused the file or read the line as a heading. Where two drafts would run together on a version's page — a draft indented under a list item the one before it leaves open, a list item of the kind the one before it ends in, or indented code after indented code, all three of which 1.53.0 joined, as it writes a section's drafts one blank line apart — the page holds the line `<!-- -->` between them, where 1.53.0's page held none; and the line follows directly a draft whose bullet ends inside a code sample it leaves unclosed, so the sample does not take the blank line after it. New refusals, each `DOCS_WRITE_RELEASE_SHAPE` with its line: a scope comment or a superseded note's marker inside a list item or a block quote (`nested`); and a raw HTML block such as `<pre>` or `<script>` that the list item or block quote holding it ends before its closing tag (`html`), as a multi-line HTML comment there is (`comment`). 1.53.0's known limit on list items and block quotes no longer applies."
  It carries no *Known limits* item, and the section's intro does not name the entry, so OUTLINE-CONTAINERS counts 2 in the CHANGELOG after the edit.
- **TF:218, batch 3's sentence's tail (Task 4.9).**
  - Before: "and its final fix wave found a limit of `release-drafts`' outline, OUTLINE-CONTAINERS, which the release states and which is entered below."
  - After: "and its final fix wave found a limit of `release-drafts`' outline, OUTLINE-CONTAINERS, which the release stated; the to-fix batch's batch 4 fixed it (below), and it is not listed."
- **TF, batch 4's sentence (Task 4.9).** Its `<its entries>` read "STEP-RETARGET, UNWALKABLE-CLAIMS and OUTLINE-CONTAINERS", or "STEP-RETARGET and OUTLINE-CONTAINERS" where F8-D3's stop fires. The template's clause on *Accepted* stands or goes as F7's and F8's residuals decide. F9 adds none.
- **to-test, batch 4's entry gains check 5 (Task 4.9):** "a `release` unit drafted from drafts whose bullets hold a fenced code sample with a `#` line, and from two drafts the second of which is indented under the first's bullet, built by the docs site: the version's page holds each sample inside its bullet, its versions and sections are the drafts' own, and the indented draft renders as its own paragraph after a `<!-- -->` line the build accepts."

#### Coupling (Tasks 1.9, 3.8, 4.9)

`<X>` and `<Y>` are the versions each release task takes; batch 4's `workflows-core` version is written `<W4>`, beside its `docs-workflows` `<X4>` (batch 4's head note).

- **Batch 1:** `- **Update \`workflows-core\` <Y1> with \`docs-workflows\` <X1>**: no run breaks in either direction. \`workflows-core\` <Y1>'s one change is \`bounded-run\`'s consumer list naming \`docs-workflows:docs-iteration/backlog-run\` §4's capped fetch of \`origin\`; beside an older \`workflows-core\` the list omits it, and beside an older \`docs-workflows\` it names a fetch not yet installed. Update both together.`
- **Batch 3, two plugins:** `- **Update \`workflows-core\` <Y3> with \`docs-workflows\` <X3>**: no run breaks in either direction. Beside an older \`workflows-core\`, \`phase-handoff\`'s register row and class table for \`release-notes.md\`, and the family map, do not name \`/docs-workflows:docs-write\` as a reader of the drafts; no program reads them at run time, so nothing breaks: \`phase-handoff\`'s register and class table omit a reader the producer's line names — wording. The reverse names a reader not yet installed, which is harmless. Update both together.` (The controller's ruling R-B5, and the amendment review's Nit on its consequence, the design's *Release shape* wording: the producer, `/release-notes`, names `/docs-write` in its own line, so the gap is `phase-handoff`'s. `<X3>` is 1.53.0 and `<Y3>` 1.109.20 at `9170806c1`, re-derived at landing.)
  (Amended 2026-12-12, at the merge of `main` after #270, a truth edit: as shipped, the bullet adds, after its first `— wording.`, `Beside 1.110.0 or earlier, 1.53.0's /release-notes page says branch-check's *Stop* option has a pull request opened first where the branch has none, which the older option does not say — wording.` — B78's wording of that page, which rides 1.53.0, relies on `workflows-core` 1.110.1's `branch-check`, and #270's own bullet names that coupling for the other plugins' pages only. Task 3.8's third note gives the figures.)
- **Batch 3, two machines:** `- **Update \`docs-workflows\` to <X3> on every machine that runs \`/docs-workflows:docs-audit\` on a documentation repository where another machine's <X3> drafts**: an older \`docs-auditor\` gives a new \`release\` surface a free-text title on \`/docs-audit --refresh\`, and \`/docs-write\` <X3> then finds that title outside the release-version class, or naming no draft heading, and passes the unit over or stops on it, naming a hand edit as the remedy.`
- **Batch 4, two machines:** `- **Update \`docs-workflows\` to <X4> on every machine that runs \`/docs-workflows:docs-verify\`, \`/docs-workflows:docs-write\` or \`/docs-workflows:docs-capture\` on a documentation repository where another machine's <X4> walks or drafts a release page**: an older \`docs-workflows\` reads a walkthrough holding an \`attestations:\` block, a \`renamed\` or \`gone\` result, or no step, as out of shape, or refuses it, and names a remedy that is wrong; and an older \`/docs-write\` refuses, as outside release-notes' outline, a drafts file <X4> reads — one whose list item holds a code sample with a \`#\` line, say — and names a correction the file does not need.` **Where F8-D3's stop fires**, the bullet reads `a \`renamed\` or \`gone\` result` in place of `an \`attestations:\` block, a \`renamed\` or \`gone\` result, or no step`, and F8's later release writes its own. F9's clause, after `names a remedy that is wrong`, stands on both forms (MD10).
- **Batch 4, two plugins** (the F8 form alone; the controller's ruling R-B3), before the machine bullet: `- **Update \`workflows-core\` <W4> with \`docs-workflows\` <X4>**: no run breaks in either direction. Beside an older \`workflows-core\`, the family map gives an explanation page as one \`/docs-workflows:docs-verify\` cannot verify, which <X4>'s \`/docs-verify\` verifies by the walker's attestations; beside an older \`docs-workflows\`, <W4>'s map names attestations that release does not ask for. No program reads the map — wording. Update both together.` 455 characters with its line feed, the machine bullet 652 (614 on the stop form): the coupling file, 19,643 at `852455a2e` with B79's bullet in it, 20,750 with both and 20,257 on the stop form, so *Batch 4's coupling rotation* below is taken (*Budgets*). Both go after the `docs-workflows` 1.53.0 machine bullet, which stands after B79's `workflows-core` 1.110.3 bullet, and before the `product-workflows` 3.97.0 bullet, the two-plugin bullet first.

#### The BKM split, the BKR move and the coupling rotation

**The BKM split** (made by batch 1's Task 1.8; kept as history):

- **`.claude/rules/docs-workflows-backlog-map-2.md`**: BKM's frontmatter, byte for byte; then `# docs-workflows — the docs backlog's workflow map, continued`; then `Loaded with \`.claude/rules/docs-workflows-backlog-map.md\`, whose \`paths:\` it shares and which it continues: \`/docs-capture\`'s map line and its two agents' caller lines, split out to keep that file under 20,000 characters.`; then `## Workflow map` and the fenced block.
- **BKM's opening paragraph** gains: `` `/docs-capture`'s map line and its two agents' caller lines are in `.claude/rules/docs-workflows-backlog-map-2.md`. ``
- **BKR:11:** `the backlog's workflow map is in \`.claude/rules/docs-workflows-backlog-map.md\`` becomes `the backlog's workflow map is in \`.claude/rules/docs-workflows-backlog-map.md\` and, for \`/docs-capture\`, \`.claude/rules/docs-workflows-backlog-map-2.md\``.
- **`.claude/rules/docs-workflows.md`:13:** `` the backlog runs' map lines and `capture-reader`'s, `claim-reader`'s, `skeleton-planner`'s and `walkthrough-composer`'s caller lines → `.claude/rules/docs-workflows-backlog-map.md` `` becomes `` `/docs-write`'s and `/docs-verify`'s map lines and `claim-reader`'s and `walkthrough-composer`'s caller lines → `.claude/rules/docs-workflows-backlog-map.md`; `/docs-capture`'s map line and `capture-reader`'s and `skeleton-planner`'s caller lines → `.claude/rules/docs-workflows-backlog-map-2.md` ``.
- **`.claude/rules/docs-workflows.md`:31:** `` the backlog runs' lines and `capture-reader`'s, `claim-reader`'s, `skeleton-planner`'s and `walkthrough-composer`'s caller lines are in `.claude/rules/docs-workflows-backlog-map.md`, loaded with this file `` becomes `` `/docs-write`'s and `/docs-verify`'s lines and `claim-reader`'s and `walkthrough-composer`'s caller lines are in `.claude/rules/docs-workflows-backlog-map.md`, and `/docs-capture`'s line and `capture-reader`'s and `skeleton-planner`'s caller lines in `.claude/rules/docs-workflows-backlog-map-2.md`, both loaded with this file ``.
- **`CLAUDE.md`:99:** `` | `docs-workflows-backlog.md`, `-backlog-map.md` | `` becomes `` | `docs-workflows-backlog.md`, `-backlog-map.md`, `-backlog-map-2.md` | `` (+21).

**The BKR move** (Task 3.3 Step 1; the controller's ruling R-C1), each replacement exact once in its file, measured on `b3am/bin/simbkr2.py`:
- **BKR:22**, the bullet opening `- **\`/docs-capture\` moves a unit to \`captured\` only in the one commit that holds its walkthrough and its images.**`, is removed from BKR with its line feed, and appended, byte for byte, to `.claude/rules/docs-workflows-backlog-map-2.md` after a blank line, `## Invariants` and a blank line, the file then ending with the bullet's line feed.
- **BKM-2's title**, `# docs-workflows — the docs backlog's workflow map, continued`, becomes `# docs-workflows — the docs backlog's workflow map, continued, and \`/docs-capture\`'s invariant`.
- **BKM-2's opening paragraph**: `\`/docs-capture\`'s map line and its two agents' caller lines, split out to keep that file under 20,000 characters.` becomes `\`/docs-capture\`'s map line and its two agents' caller lines, split out to keep that file under 20,000 characters; and \`/docs-capture\`'s invariant, moved out of \`.claude/rules/docs-workflows-backlog.md\`, whose \`paths:\` it shares too, to keep that file under 20,000 characters.`
- **BKR:11:** `the backlog's workflow map is in \`.claude/rules/docs-workflows-backlog-map.md\` and, for \`/docs-capture\`, \`.claude/rules/docs-workflows-backlog-map-2.md\`;` becomes `the backlog's workflow map is in \`.claude/rules/docs-workflows-backlog-map.md\` and, for \`/docs-capture\`, \`.claude/rules/docs-workflows-backlog-map-2.md\`, which also holds \`/docs-capture\`'s invariant;`.
- **BKR:17:** `as the bullet on its capture below says.` becomes `as the bullet on its capture in \`.claude/rules/docs-workflows-backlog-map-2.md\` says.`
- **BKM:11:** `the backlog's invariants are there. \`/docs-capture\`'s map line and its two agents' caller lines are in \`.claude/rules/docs-workflows-backlog-map-2.md\`.` becomes `the backlog's invariants are there, save \`/docs-capture\`'s, which \`.claude/rules/docs-workflows-backlog-map-2.md\` holds with \`/docs-capture\`'s map line and its two agents' caller lines.`
- **`.claude/rules/docs-workflows.md`:13:** `` `/docs-capture`'s map line and `capture-reader`'s and `skeleton-planner`'s caller lines → `.claude/rules/docs-workflows-backlog-map-2.md`; the backlog runs' invariants → `.claude/rules/docs-workflows-backlog.md`. `` becomes `` `/docs-capture`'s map line and invariant and `capture-reader`'s and `skeleton-planner`'s caller lines → `.claude/rules/docs-workflows-backlog-map-2.md`; the backlog runs' other invariants → `.claude/rules/docs-workflows-backlog.md`. ``
- Sizes: BKR 19,429 → 16,461; BKM-2 10,608 → 13,878; BKM 12,942 → 12,976; `.claude/rules/docs-workflows.md` 19,654 → 19,674. `CLAUDE.md` takes no edit (R-C3).

**The coupling rotation** (Task 3.8 Step 3; R22 as the controller's ruling R-B1 rewrites it), the pre-flight's re-plan, its edits 1 to 8 verbatim, `<date>` the landing date (UTC), each exact once in its file:
1. **Move** the coupling file's line 16, the bullet opening `- **Update \`workflows-core\` 1.109.10 with \`product-workflows\` 3.98.6**`, byte for byte with its line feed, to the end of `.claude/rules/plugin-updates-coupling-history-10.md`. Its own clause, "the 1.109.9 bullet, now in `…-history-10.md`, among them", stays true there.
2. **`-history-10.md`'s heading:** `(continued, 1.109.6 to 1.109.9)` becomes `(continued, 1.109.6 to 1.109.10)`.
3. **`-history-10.md`'s paragraph:** before ` New bullets go to \`plugin-updates-coupling.md\`.` insert:
   ` The bullet for \`workflows-core\` 1.109.10 — with \`product-workflows\` 3.98.6 — followed on <date>, when that file took the bullets for \`workflows-core\` 1.109.20 — with \`docs-workflows\` 1.53.0 — and for \`docs-workflows\` 1.53.0 on every machine that runs \`/docs-workflows:docs-audit\`: with it kept there that file would have been 20,462 characters, measured the same way.`
   The figure is the coupling file's length with both bullets and the 1.109.10 bullet kept, re-measured at landing (the pre-flight's 20,391 had the bullet's wording before R-B5 and the amendment review's Nit on it).
4. **The coupling file's :10:** `The bullets up to \`workflows-core\` 1.109.9 continue in \`.claude/rules/plugin-updates-coupling-history-10.md\` (1.109.6 to 1.109.9),` becomes `The bullets up to \`workflows-core\` 1.109.10 continue in \`.claude/rules/plugin-updates-coupling-history-10.md\` (1.109.6 to 1.109.10),`.
5. **The coupling file's 1.109.11 bullet** (the pointer face, as `026dae32d` did for 1.109.10): `so the bullets above apply to this set too.` becomes `so the earlier bullets apply to this set too, the 1.109.10 bullet, now in \`.claude/rules/plugin-updates-coupling-history-10.md\`, among them.` Without it, "above" points at nothing.
6. **`plugin-updates.md`:24:** `for releases up to \`workflows-core\` 1.109.9, \`.claude/rules/plugin-updates-coupling-history-10.md\` (1.109.6 to 1.109.9),` becomes `for releases up to \`workflows-core\` 1.109.10, \`.claude/rules/plugin-updates-coupling-history-10.md\` (1.109.6 to 1.109.10),`.
7. **`plugin-updates-coupling-history.md`:10:** `and those for 1.109.6 to 1.109.8 in \`.claude/rules/plugin-updates-coupling-history-10.md\`` becomes `and those for 1.109.6 to 1.109.10 in \`.claude/rules/plugin-updates-coupling-history-10.md\``. **This also mends a defect that predates this batch** (R-B2): `026dae32d`, the 1.109.9 move, left the range at 1.109.8. The pull request names it as a truth edit.
8. **The two bullets** (*Coupling*, batch 3) go after the 1.109.19 bullet and before the `product-workflows` 3.97.0 bullet: the two-plugin bullet first, then the machine bullet, as `-history-8.md` pairs its 3.94.0 machine bullet.

`CLAUDE.md`:118 takes no edit: its row names no range ("`plugin-updates.md` names each file's `workflows-core` range"), and no file is added (R-B3). Measured on `b3am/bin/simrot2.py`, its date `2026-12-11`: the coupling file 19,480 → 17,956 after edits 1, 4 and 5, → 18,938 with edit 8; `-history-10.md` 8,390 → 10,386; `plugin-updates-coupling-history.md` 19,957 → 19,958; `plugin-updates.md` 4,374 → 4,376; `CLAUDE.md` 35,969, unchanged.

*(Amended 2026-12-11, after `main`'s #268: edits 1 to 7 are superseded. #268 moved the 1.109.10 bullet into a new `-history-11.md`, so the merge of `main` at `4642703c4` dropped edits 1 to 7 and kept `main`'s rotation, edit 8's bullets went after `main`'s 1.110.0 bullet, and the 1.109.11 bullet moved to `-history-11.md` in place of the 1.109.10 bullet's move; Task 3.8's second note gives the edits and the figures.)* *(Amended 2026-12-12, after `main`'s #270: #270 made the same 1.109.11 move with its own wording, so the merge of `main` at `081155077` kept `main`'s again, edit 8's bullets went after `main`'s 1.110.1 bullet, and the 1.109.12 bullet moved to `-history-11.md`; Task 3.8's third note gives the edits and the figures.)*

**Batch 4's coupling rotation** (2026-12-12; the controller's ruling R-A4 and the pre-flight's section 4, written as a contingency in the amendment and made the plan's form by the fix round, since B79 landed first, `852455a2e`, with a five-plugin bullet of 761 characters). The coupling file is 19,643 at `852455a2e`; batch 4's bullets would make it 20,750 on the F8 form and 20,257 on the stop form, over 20,000 on both, so on both forms the rotation is taken. It follows the tree's practice — the newest history file with room, never a new file — each edit exact once in its file at `ef66d5310`, `<date>` the landing date (UTC):
1. **Move** the coupling file's oldest `workflows-core` bullet, line 16, the bullet opening `- **Update \`workflows-core\` 1.109.13 with \`product-workflows\` 3.98.9 and \`dev-workflows\` 4.72.14**` (976 characters with its line feed), byte for byte to the end of `.claude/rules/plugin-updates-coupling-history-11.md`. Its own clause, "the 1.109.12 bullet, now in `.claude/rules/plugin-updates-coupling-history-11.md`, among them", stays true there.
2. **The coupling file's :10:** `The bullets up to \`workflows-core\` 1.109.12 continue in \`.claude/rules/plugin-updates-coupling-history-11.md\` (1.109.10 to 1.109.12)` becomes `The bullets up to \`workflows-core\` 1.109.13 continue in \`.claude/rules/plugin-updates-coupling-history-11.md\` (1.109.10 to 1.109.13)` (+0).
3. **The 1.109.15 bullet** (the next with a "bullets above" sentence; the pointer face, as `ccf3bc0cf` did for the 1.109.13 bullet, and the amendment review's M4): `so the bullets above apply to this set too. \`docs-workflows\` needs none` becomes `so the earlier bullets apply to this set too, the 1.109.13 bullet, now in \`.claude/rules/plugin-updates-coupling-history-11.md\`, among them. \`docs-workflows\` needs none` (+97). A bullet in another file is not above.
4. **`plugin-updates.md`:24:** `for releases up to \`workflows-core\` 1.109.12, \`.claude/rules/plugin-updates-coupling-history-11.md\` (1.109.10 to 1.109.12)` becomes `for releases up to \`workflows-core\` 1.109.13, \`.claude/rules/plugin-updates-coupling-history-11.md\` (1.109.10 to 1.109.13)` (4,453, +0).
5. **`-history-11.md`'s title:** `(continued, 1.109.10 to 1.109.12)` becomes `(continued, 1.109.10 to 1.109.13)`.
6. **`-history-11.md`'s :10 paragraph**, before ` New bullets go to \`plugin-updates-coupling.md\`.`, gains one sentence in the file's form: ` The bullet for \`workflows-core\` 1.109.13 — with \`product-workflows\` 3.98.9 and \`dev-workflows\` 4.72.14 — followed on <date>, when that file took the bullets for \`workflows-core\` <W4> — with \`docs-workflows\` <X4> — and for \`docs-workflows\` <X4> on every machine that runs \`/docs-workflows:docs-verify\`: with it kept there that file would have been <N> characters, measured the same way: its <M> at \`<main's commit>\` plus the <K> characters of those two bullets' lines, their line feeds included.` On the stop form, `the bullet for \`docs-workflows\` <X4> on every machine that runs \`/docs-workflows:docs-verify\`` alone, and `that bullet's line, its line feed included`. Today's values, at `852455a2e`: `<M>` 19,643, `<K>` 1,107 (614 on the stop form), `<N>` 20,750 (20,257), `<main's commit>` `852455a2e`; the sentence is 508 characters (430 on the stop form), with `<date>` ten characters and `<W4>` and `<X4>` at 1.110.4 and 1.54.0.
7. **`CLAUDE.md`:117** names no range ("`plugin-updates-coupling-history.md`, then `-history-2.md` to `-history-11.md`") and takes no edit; no file is added, so "read all eleven" (the coupling file's :10) and "Read all twelve" (`plugin-updates.md`:24) stand.

Measured on the fix round's simulation at `ef66d5310` (`b4am/rot.py`), the two bullets placed as *Coupling* says: the coupling file 19,871 after edits 1 to 3 on the F8 form, 129 characters of room, and 19,378 on the stop form, 622 of room; `-history-11.md` 7,968 → 9,452 (9,374 on the stop form); `plugin-updates.md` 4,453, unchanged. **The second move is not taken today.** Where Task 4.9 finds the coupling file grown by more than that room when it merges `main`, the next oldest bullet, `workflows-core` 1.109.14's (then line 16, 620 characters with its line feed), follows by the same edits: :10's, `plugin-updates.md`:24's and the title's range reaching 1.109.14, step 3's clause reading `the 1.109.13 and 1.109.14 bullets, now in` (+111 in place of +97), and step 6's sentence naming both, `with them kept there` — 19,265 on the F8 form today (735 of room), 18,772 on the stop form, and `-history-11.md` 10,121 (10,043). Where `main`'s own rotation has already moved the bullet named here, the next oldest `workflows-core` bullet moves in its place by the same edits, as batch 3's merges did twice.

*(Amended 2026-12-12 by the maintainer's decision MD10: the machine bullet carries F9's clause on both forms, 235 characters more (*Coupling*). Every figure above for the coupling file with batch 4's bullets carries them, and step 6's sentence is two characters longer on the F8 form, its `<K>` 1,107 in place of 872, so `-history-11.md` is 9,452 there, and 10,121 after the second move; `plugin-updates.md` does not change. Both forms stay under 20,000 after the rotation. The 129 characters of room left on the F8 form are under any coupling bullet's length — the shortest line opening with `- ` across the coupling file and its eleven history files is 170 characters with its line feed, at `cf8d07c8b` and at `db53c09c0` — so the next coupling bullet after batch 4's rotates the file again; on the stop form, with 622 of room, it does where that bullet is longer than 622.)*

#### BKR's sentences (Tasks 1.8, 2.5, 3.7, 4.8)

Each is inserted where it says; BKR:19 and BKR:20 are F6's (*Exact copy*, F6), BKR:21's F7 and F8 clauses theirs.
- **Batch 1, BKR:18** (the finish invariant), after its bold opening sentence: `Before its base read it fetches \`origin\` once, capped at 60 seconds, its output discarded and its exit alone read (\`backlog-run.md\` §4); that fetch writes \`refs/remotes/origin/*\` and \`FETCH_HEAD\`, and no branch, index or working tree.`
- **Batch 1, BKR:15**, after `and \`moved --records\` and \`align\`, are tested by the same \`--selftest\`.`: `So are \`moved\`'s \`presumed\`, \`why\` and \`dropped\`, the lifecycle order \`moved_lifecycle_order_pinned\` holds to \`backlog-format.md\` §3, its whole-call budget, and \`--records\`' read of every ref, of a ref outside the branch class and of the other worktrees.`
- **Batch 2, BKR:15**, after batch 1's sentence: `\`nav-test\` and \`nav-added\`, the one reading of a navigation file's entries, are tested by it too; \`/docs-workflows:docs-write\` passes the first at its Phase 2 and the second at its Phase 5, for every placement target that is no page.`
- **Batch 3, BKR:15** (re-anchored 2026-12-10, the controller's ruling R-D9, in batch 2's ruled form), after batch 2's sentence as it landed, which ends `` to every placement target that is no `linked_from` page. ``: `` `release-drafts` and `release-page`, the verbs of the one program that writes a release page from its drafts' bytes, are tested by the same `--selftest` too, which reads `release-note-types.md` §1's outline paragraph and scope-comment example, and `backlog-run.md` §3's `VERSION`, so that each and the script change in one commit; `/docs-workflows:docs-write` passes the first at its Phase 1 and Phase 5, and the second at its Phase 5, for a `release` unit. `` — never "the one reader of a release's drafts", since `/docs-audit`, `docs-auditor`, `/ready` and `/release-notes` read them too; and naming `backlog-run.md` §3's `VERSION`, the second reference the self-test pins (the amendment review's M10). Measured +458 (`b3am/bin/simbkr2.py`).
  (Amended 2026-12-11, Task 3.7, where the script and the carries differ: the sentence lands as `` `release-drafts` and `release-page`, the verbs of the one program that writes a release page from its drafts' bytes, are tested by the same `--selftest` too, which reads `release-note-types.md` §1's outline paragraph, section map and both comment openings, its scope-comment example among them, and `backlog-run.md` §3's `VERSION` and `release-artifact-path`, so that each and the script change in one commit; and `release-page` reads the page-level marker it writes out of `evidence-contract.md` §3 by the phrase the three programs above find it by, a fourth reader, holding no copy of the phrase's words: it reads the script's own `EC_MARKER_PHRASE`, the constant the `--selftest` holds to `evidence-contract.md` §3. `/docs-workflows:docs-write` passes the first at its Phase 1 and Phase 5, and the second at its Phase 5, for a `release` unit. `` — `release_drafts_rnt_pinned` reads §1's section map and its legacy one-line form and superseded marker besides the example; `release_drafts_argv_utf8` pins `_release_path` to §3's `release-artifact-path` (Task 3.3's report, §10); and `case_marker_phrase_pinned` names `release-page` a reader of the marker's phrase (Task 3.2's report, §7). Measured +846 in place of +458; with BKR:20's +87 and BKR:19's carried `abs-path` clause, +96, BKR is 16,801 → 17,830.)
  (Amended again 2026-12-11, Task 3.7's fix round 1, on its review's M9: after `the constant the \`--selftest\` holds to \`evidence-contract.md\` §3` the sentence gains `; and on an internal unit's page it writes the visibility marker from the script's own \`VISIBILITY_MARKER\`, the constant the \`--selftest\` holds to \`visibility.md\` §5` — `release-page` writes that marker too (BL:6752), from the constant `case_visibility_marker_pinned` holds to `visibility.md` §5. +164, with R6's +14 at BKR:20: BKR 17,830 → 18,008.)
- **Batch 4, BKR:15**, after batch 3's — that is, after `for a \`release\` unit.` and before ` Of the \`--record\` verbs`, each once in BKR at `b84085578` (re-anchored 2026-12-12): `\`walk-retarget\`, \`walk-remove\` and \`walk-restore\`, and \`walk-check\`'s \`retargetable\` and \`gone_kept\`, are tested by the same \`--selftest\` too.` ("by it too" until 2026-12-10, when batch 3's sentence before it took the ruled form and no longer ends on the self-test.) Where F8 ships, Task 4.8 adds: ` So are \`walk-attest\`, \`walk-record --attestation\` and a walkthrough of no step.`

#### The to-fix, feature-gaps and to-test updates

- **TF, the DOC-D-G1 section's opening paragraph**, per batch: `The to-fix batch's batch <k> (\`docs/superpowers/specs/2026-12-06-doc-d-g1-to-fix-design.md\`; \`docs-workflows\` <X>) fixed <its entries>, and moved what it could not close to *Accepted*.`
- **A residual in *Accepted***, one bullet per row of the design's *Residuals* that the batch reaches: `- **<ENTRY>: <the row's residual cell>.** Its sign: <the row's sign cell>. Narrowed by the DOC-D-G1 to-fix design and accepted (MD9); \`docs-workflows\` <X>.`
- **Batch 3's sentence** (the controller's rulings R-D10 and R-E2): the template above as it stands, `<its entries>` reading `WHATSNEW-WRITE`, its clause on *Accepted* kept, since the design's *Residuals* gives WHATSNEW-WRITE one row, the hub's link (R-E2); that row takes the bullet above.
- **TF:233's WHATSNEW-WRITE sentence** (batch 3; R-D10), in the paragraph's "fixed it (below), and it is not listed" form, its pointer re-aimed: `WHATSNEW-WRITE is the design's own entry; its other, DOCUMENT-NAV,` becomes `WHATSNEW-WRITE was the design's own entry; the to-fix batch's batch 3 fixed it (below), and it is not listed. The design's other, DOCUMENT-NAV,` — "its other" would otherwise name WHATSNEW-WRITE's.
- **RELEASE-PAGE-STALE** (batch 3), under *From DOC-D-G1*: `- **RELEASE-PAGE-STALE — a draft filed under a version after its *What's new* page was drafted is not on the page, and no command re-drafts a drafted page.** Owner: DOC-D-G2's \`/docs-drift\`, whose \`stale\` edges are where a re-draft belongs. Until then, add the draft to the page by hand. Source: the DOC-D-G1 to-fix design, F6-D8; \`docs-workflows\` <X3>.`
- **The feature-gaps review's DOC-D-G2 heading** (batch 1, then RELEASE-PAGE-STALE's note in batch 3):
  - `/docs-drift's backward edges (published → stale → drafted) must re-read backlog-lines.py moved's lifecycle-order comparison (the DOC-D-G1 to-fix design, F2-D2), which reads a base status later in the order as the base's move.`
  - `RELEASE-PAGE-STALE (docs/superpowers/to-fix.md) is this track's: a release page's re-draft belongs to its stale edges.`
- **A dated line under a superseded decision** in P, S2 or S3, on its own line directly under the decision: `*Amended <date> by the DOC-D-G1 to-fix design (\`docs/superpowers/specs/2026-12-06-doc-d-g1-to-fix-design.md\`, <F-id>), released in \`docs-workflows\` <X>: <what now holds, one clause>. The text above stays as history.*`
- **`docs/superpowers/to-test-on-real-project.md`**, one entry per batch: `## DOC-D-G1 to-fix batch <k> — \`docs-workflows\` <X>[, \`workflows-core\` <Y>]`, with one bullet holding the design's check for that batch (*The to-fix, feature-gaps and to-test updates*), its setup, and what to expect.

### Rulings where the design is silent or leaves it to the builder

- **R1 — F3-D1's measurement is batch 1's first task** (the design: "the plan's first task"). It measures; it changes no cap. Task 1.1 gives the decision rule.
- **R2 — `presumed` carries the base's status.** F2-D2's pass-over reason prints `<status>`, which the design's `{<id>: [<base>…]}` does not carry. Each entry is `{"base", "status"}`. The status is in the status class, since a base whose backlog gives one outside it is unreadable today.
- **R3 — what `why` names.** It names each base in `base.unreadable` and each base holding a `presumed` id, the latter always `merge-base`. A base whose every id was presumed leaves `base.unreadable` (F2-D2), and its `why` stays for the consent.
- **R4 — the local-only form's trigger.** It applies where `base.moved[<id>]` names `<base>` and not `origin/<base>`, and `git -C '<top>' rev-parse --verify --quiet 'refs/remotes/origin/<base>'` finds it. This is FH:161's own test, so the caller never tells a base by a printed name.
- **R5 — the constants and the budget's start.** As *Shared names* gives them. A self-test lowers one with `_with`; `moved_records_caps_pinned` pins every value, and Tasks 2.2 and 3.1 extend it with their own constants.
  - **`MOVED_BUDGET`'s clock starts with the verb, and is checked before each git call after the ref listing.** The three calls that make the listing possible — HEAD's `symbolic-ref`, the base's `rev-parse` and the `for-each-ref` listing — take `GIT_TIMEOUT` alone, so a spent budget still leaves a base name and a ref list to count.
  - **The records read's order** is the base and the local `<base>` first, then the other worktrees, then the refs, newest first. Worktrees come before refs because a machine holds few of them, and a capture in flight there is the likelier case.
  - **The budgets over it.** The base's and the local `<base>`'s records reads, one `ls-tree` each, are under `MOVED_BUDGET` alone. The worktrees and the refs are inside `RECORDS_BUDGET` too.
    - So under `RECORDS_BUDGET` 0 the base's records are read as today, and `why` gains nothing for the records read: `worktrees_unknown` is `"budget"`, and every ref is counted in `unread`.
    - Under `MOVED_BUDGET` 0 no records read is made. The base, undecided, stands in `base.unreadable` with `why: "git"`, its records unknown, as any base `moved` could not read.
- **R6 — three worktree members the design leaves to the JSON.**
  - `worktrees_outside_class` counts a worktree whose path fails `abs-path`; it is never read, and never printed.
  - `worktrees_unknown` is `"git"` for git before 2.36, or `git worktree list --porcelain -z` exiting other than 0; `"budget"` where `MOVED_BUDGET` or `RECORDS_BUDGET` ended before the list; `null` otherwise. Each value has its own consent line (*Exact copy*, F3).
  - A worktree listed but not yet read when the budget ends is in `unreadable_worktrees`, as one git could not answer for in time.
  - A worktree marked `prunable` is skipped and counted nowhere, since its directory is gone.
- **R7 — F4's two programs are BL verbs**, `nav-test` and `nav-added`, not inline programs. Both tests need the row's reference forms. As verbs, the forms have one implementation (P-D4) and a self-test CI runs, which F6-D4's reasoning gives for `release-drafts`. The command's own BR §3 rel-path and containment tests run first; `nav-test` makes tests 1 (link, regular, size), 2, 3, 4 and 5.
- **R8 — an existing `nav:` config's form, and a YAML target's added lines** (F4-D4).
  - **The form.** A `nav:` config has no table row. Under row `nav-config` it accepts the page's path relative to `--root`, with and without its extension, as well as the four candidate rows' reference forms together (*Shared names*; N5). **`--root` is the one content root that config's builds render**: the profile's `builds[]` entries carry no content root (PS:120, `{id, config, command, out, visibility}`), since a `builds[]` list is for a repository whose one content root renders into more than one output. Where the profile records no `builds[]`, `--root` is the content root the page lies under. No `docs_dir`, and no YAML, is parsed.
  - **The allowlist (the controller's ruling 3, widened by its ruling on N4).** In a `.yml` or `.yaml` target, the added run is one or more list items:
    - each item's first line, after its indent, opens with `- `;
    - each further line of that item is a **continuation line**: indented deeper than its item's `- `, and of the form `<key>: <scalar>`, as a Jekyll `_data/navigation.yml` entry's `  url: /foo/` is;
    - no added line holds `!`, `&` or `*` outside a quoted scalar.

    Any other added line is `yaml`. This shuts out a tag such as `!!python/…`, `!ENV`, an anchor and an alias, which MkDocs's own loader (PyYAML's unsafe `Loader`) would honour at Phase 7's build.
  - **The denylist stays as well, and is tested first.** Under `nav-config`, an added line whose key — after a `- ` where it opens one — is `hooks`, `plugins`, `markdown_extensions`, `theme` or `INHERIT` is `changed`, before the allowlist is tested, so a `hooks:` line reads `changed`, never `yaml`.
  - This tightens F4-D4 beyond MD3's wording, in its spirit, and batch 2's pull request names it.
- **R9 — row names** are *Shared names*' four, plus `profile` and `nav-config`. **A row Task 2.1 drops loses its row name (`--row`), its table row, its KD glob and its page line; its reference form stays under `profile` and `nav-config`** (*Shared names*). This departs from F4-D3 test 4's "every row's forms together", which would drop the form with the row, and batch 2's pull request names it. A form Task 2.1 adds takes the next free name the controller approves.
- **R10 — F4-D2's fourth test is a safe parse and a held write, never a build** (the controller's ruling 4, and its ruling on N4). Building a public repository runs its code, so Task 2.1 builds none. "The copied entry builds" becomes two tests:
  - the navigation file, with an entry added in a sibling's form, still parses under a safe parser for its format;
  - that added entry passes `nav-added`'s rules (R8 and Task 2.2's interfaces), applied by hand, since the verb is Task 2.2's: a row whose entry cannot take a write is dropped.

  **The safe parsers**, named: JSON by `json.loads`; TOML by `tomllib.loads` (Python's standard library); a `SUMMARY.md` by mdBook's list form (each entry line `- [<text>](<path>)` or `* [<text>](<path>)`, any indent); and **YAML by PyYAML's `yaml.safe_load`, run in a throwaway venv in the session scratchpad** (`python3 -m venv`, then `pip install PyYAML==6.0.2`), since PyYAML is not installed on this machine. The version is recorded. The candidate set, the zero-row outcome and the `SUMMARY.md`-only outcome are Task 2.1's.
- **R11 — the index program is `release-drafts --title`** (the controller's ruling 7). Given the surface's title, already in `VERSION`, it prints, writing nothing:
  - `title_index`, the 1-based index of the entry equal to the title, or `null`;
  - for that entry, the `files`, `lacking`, `sections` and `keys_twice` the body call will print, so the consent shows them before Phase 5. **Where `title_index` is `null`**, these print as `"files": []`, `"lacking"` every file read at the commit (the absent ones stay in `absent`), each section `0`, and `"keys_twice": []`;
  - `major`: the version's leading ASCII digits after one optional leading `v`, as a string, or `null` where it opens with no digit (`v2` gives `"2"`, `2026.12` gives `"2026"`, `1.24.0` gives `"1"`).

  The run passes the index alone to `--version-index`, and the major alone to `release-page --major` (F6-D2). Phase 5 compares the body call's printed `files`, `lacking`, `sections` and `keys_twice` with the title call's; any difference is a unit-level end, with its line (*Exact copy*, F6).
  - **Where the title call's print is held** (the controller's ruling R-D4): in `<scratch>/<unit id>/release-title.json`, the call's standard output redirected there by the shell, so a program writes it, never the orchestrator. `<scratch>/<unit id>/` is made first, at Phase 1, by batch 2's route: where the run has not made the scratch directory, DW unit test 7's (DW:125) — the session's scratchpad tested by `test -d`, then `command mktemp -d -t dw-docs-write-XXXXXX`, then `backlog-run.md` §3's scratch test, a failure of any being `DOCS_WRITE_SCRATCH`, a stop; then `command mkdir -p -- '<scratch>/<unit id>'`, as Phase 4 step 3 makes it (DW:296), its failure `DOCS_WRITE_RELEASE_READ`, a stop (the amendment review's I1). Phase 5 reuses the directory for the body file (F6-D5 step 4).
- **R12 — the page's program is a BL verb, `release-page`.**
  - Every argument is in its class, and `--path` is the set the body call printed as `files`.
  - **Each `--path`, and every other argument it writes into the page, is read as UTF-8** (the controller's ruling R-E1, on ARGV-LOCALE): `os.fsencode(<the argument>).decode("utf-8", "surrogateescape")`, before its class test; a value that is not strict UTF-8 is refused, exit 3 `encoding`, nothing written, no directory included. `release-drafts` reads its own `--path` the same way and hands git its UTF-8 bytes (F6-D4), since the paths `release-page` is given are the ones `release-drafts` printed: under a non-UTF-8 locale on a Python before 3.15, a non-ASCII folder would otherwise reach the page mis-decoded whatever this verb did.
  - **`--version` is held**: the verb refuses `unit` unless the entry names exactly one surface of kind `release` (Task 3.2's review, I1); `--version` must then be, whole, that surface's `title`, as the working backlog holds it, or the verb refuses `version`.
  - It reads `type`, `audience` and `visibility` from the working backlog by `--id`, and the marker from EC §3 by BR §10.1's phrase, as `marker_phrase_pinned` holds.
  - **Containment** (`place`): `--page` is the page path relative to `<top>`, as `nav-test`'s is, and lies under `--root` (the amendment review's M12); no segment of `<page>` below `<top>` is a symbolic link; the deepest existing parent's realpath lies inside `<top>/<root>`'s realpath; **for a unit the backlog holds as `visibility: internal`, `<page>` lies under `<root>/internal/`**, the page-path test's own rule for an internal unit, held by the program too, so an internal release page never reaches the public tree whatever page path the command passed; that `--root` is the page's content root is the command's page-path test's to hold (Phase 5 step 1), since the program reads no profile (the re-review's N6) (the internal `release` unit, below); each missing directory is made by `mkdir` one segment at a time, never through a link, and printed in `created_dirs` for the report; the page is opened `O_CREAT|O_EXCL|O_NOFOLLOW`.
  - **The convention read** reads at most 200 tracked `*.md` pages (`git ls-files -z`) of the directory it settles on, each only to its frontmatter's close within its first 256 lines.
  - **`--order --major <digits>`** writes `order:` only where the page's parent, relative to `--root`, is exactly `whats-new/v<digits>`; otherwise it refuses `order`. The command passes it only where regenerate applies, `major` is not `null`, and `<top>/<root>/whats-new/v<major>` was a directory and no link before Phase 5 (`test -d`, `test -L`). Where that directory does not exist, MD5's *where the repository has that section* fails: no `--order` is passed, `doc-location-finder`'s summary names no such section, and the page goes where its target says, `release-page` making any missing directory as above.
  - **The page test** (the controller's ruling R-D5) runs at each of its sites only after DW's *The page's own test* (DW:375) has passed there: `test -L` on each directory on the page's path below `<top>`, the outermost first, then on `<top>/<page path>` itself, then `test -f` on it — batch 2's half of the old "a regular file and no link". Then an inline program reads the page and compares its sha256 with the one `release-page` printed: exit 0, equal; exit 1, differs; any other exit or output, no answer. Each failure but the own test's is the release page test's line (*Exact copy*, F6), a unit-level end; the own test's failure prints that test's line. Its sites: after the release brief's dispatch, where there is one; after each style check (Phase 6); after each run of the builds (Phase 7); and at Phase 9, after step 1's test and before `unit:` (F6-D5 step 7). So the program never follows a link on a directory, nor waits for ever on a FIFO.
    *(Amended 2026-12-11, Task 3.5, dated by its fix round 1 on its review's Minor 1: the sites open with one more, once `release-page` has written the page, before anything reads it — where the page has no placement target no dispatch follows the write, and the first site above would come after the style check had read the page — and each placement target's test, the third of the release tests, runs only at the sites after the release brief's dispatch, which takes the copies it compares with. The release page test's line in* Exact copy *F6 carries the alternative.)*
- **R13 — `release-drafts` refuses a file it cannot read as text, or one whose size takes the drafts files past 16 MiB together**, exit 3 `refused: file`, with `DOCS_WRITE_RELEASE_SHAPE`'s second form; as for `outline`, at unit test 9 the unit is then not actionable — a `<unit-id>` run stops with `DOCS_WRITE_RELEASE_SHAPE`, and `--next` and `--batch` pass the unit over with the same words as its reason — and at Phase 5 any exit but 0 from the body call is a unit-level end with the body call's own line (the amendment re-review's concern 3). The design's "at most 1 MiB, strict UTF-8" gives no route for the failure.
- **R14 — a version heading** is a line opening `# ` at column 0, outside a fence, its text the rest of the line with trailing spaces and tabs stripped. No setext heading counts. A `# ` heading whose text is outside `VERSION` is counted in `outside_class` and never printed. **The title line** is line 1 where it opens `# Release notes — ` (RNT:31, RN:134), set aside, never a version; a `# Release notes — ` line anywhere else is outside the class.
  *(Amended 2026-12-12, batch 3's final re-check, N-I, the controller's ruling: a version heading is a level-1 heading whose text, read as CommonMark 0.31.2 reads an ATX heading's content, is in `VERSION` — past at most three spaces, after its `#` and a space or a tab, its leading and trailing spaces and tabs stripped, and a closing run of `#`s stripped where a space or a tab precedes it or it is the whole text — so ` # 2.0`, `#` and a tab then `2.0`, and `# 2.0 #` are each version 2.0's heading, where the rule above put them outside the class and left their drafts off every page; `#2.0` is no heading, as before. A section's `##` heading is read the same way, and `# Unreleased` is set aside by its text so read; the title line keeps its form.)*
- **R15 — `walk-retarget` takes no `--to`.** It reads the new name from the step's own recorded `renamed`, which *Take these answers* carries across runs. A `--to` file would be a second copy that a program would have to write from the walkthrough. This departs from F7-D2's signature, and batch 4's pull request names the departure.
- **R16 — the blob `walk-restore` needs** (F7-D5) is the one each of `walk-retarget`, `walk-remove` and `walk-attest --prune` prints as `blob`. Its `--was`, the blob the run held before its first verb, against which it tests the copy, is a second argument F7-D5's signature lacks; batch 4's pull request names that departure beside R15's.
- **R17 — `walk-check --claims <abs>`** writes the attestation entries' claims to a new file for DV's mapping test (F8-D2), so BL stays the walkthrough's one reader. It prints its object, which holds no claim's text. From Task 4.4b the file gives each entry's `line` beside its decoded `claim`, which DV's mapping test holds equal to the mapped coverage entry's `line` (the controller's ruling R-q on Task 4.5's re-review 2). *(Amended 2026-12-12 by Task 4.4's review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.4-review.md`), the implementer's Departure 1, accepted: it read "It prints no text." A caller reads a stdout that is not one JSON object on exit 0 as exit 2, so walk-check prints its usual object.)*
- **R18 — F8-D3's classes come from the reasons, and the composer is dispatched from the worktree.**
  - The measurement runs before any F8 code, so the composer has no `class` word yet. Each reader assigns each uncoverable entry the class of WC Method step 5's bullet its reason fits, or `unclassed`.
  - **Every dispatch, in every round and in Task 4.5 Step 2, is a `general-purpose` agent with `model: "opus"`**, told to read the worktree's `plugins/docs-workflows/agents/walkthrough-composer.md` whole and act as that agent on the handoff file it is given, returning only what its *Output* says. `subagent_type: docs-workflows:walkthrough-composer` would run the installed plugin's body, not the worktree's tightened one. **The limit**, recorded with the results: that agent holds the general-purpose tools rather than the composer's `["Read"]`, and reads the body as an instruction rather than as its system prompt.
  - Task 4.5 re-dispatches the classed composer, the same way, on ten sampled pages and records each class that differs.
  - **The proxy's handoff is the controller's** (the controller's ruling R-B8, 2026-12-12), written by the rule R20 gives, and recorded beside the dispatch's limit as **a limit of the proxy**: its `roles` are one fixed role per product, not a unit's own, so class 4, `other-role`, is judged against that one role.
- **R19 — F8-D3's misclassification rate** is the entries either reader judges walkable, over the entries in classes 1 to 3 plus those `unclassed`, since those would be attested. A class's own rate, for the second row of the design's table, is over that class's entries. *(Amended 2026-12-12 by the controller's ruling R-l on Task 4.5's report, its concern 2, its reason reworded by the ruling on that task's review, its Minor 1, and its last sentence by ruling R-n: the premise holds once F8 ships. `walkthrough-composer` gives a claim whose reason fits none of its Method step 5's five bullets the class `off-screen`, since the walk observes only what the five verbs reach, and such a claim lies beyond them — a command run in a terminal and what it prints or does, a file's content, or an act no verb performs, such as a hover, a drag or a keyboard shortcut; so such a claim, `unclassed` here, is attested. A claim another role's walk, or a precondition the last bullet names — in `extend`, one the walkthrough does not hold; in `compose`, one that cannot stand beside those the composer proposes (the ruling on that task's re-review 1, its Minor 3, worded by the ruling on its re-review 2, its Minor 2) — would let a step observe still takes `other-role` or `precondition`, in either mode, and is never attested. The design's F8-D1 carries the same dated lines.)*
- **R20 — F8-D3's population is the proxy, three named products** (the controller's ruling 9). At plan time no live project of the DOC-D-G4 entry holds drafted user units (that entry is unrun); Task 4.1 Step 1 checks again and takes a live project where one stands. Each product is public, permissively licensed, and holds pages of all four types in its own directories (verified at plan time with `gh api`):
  - **Kubernetes' documentation** (`kubernetes/website`, CC-BY-4.0): `content/en/docs/tutorials/` (tutorial), `tasks/` (how-to), `reference/` (reference), `concepts/` (explanation).
  - **Istio's documentation** (`istio/istio.io`, Apache-2.0): `content/en/docs/examples/` (tutorial), `tasks/` (how-to), `reference/` (reference), `concepts/` (explanation).
  - **Gatsby's documentation** (`gatsbyjs/gatsby`, MIT): `docs/docs/tutorial/` (tutorial), `docs/docs/how-to/` (how-to), `docs/docs/reference/` (reference), `docs/docs/conceptual/` (explanation).

  **The page rule** (the controller's ruling on N3):
  - Each type directory's tree is read by **its own tree sha** — `gh api repos/<r>/contents/<parent>?ref=<commit>` gives the directory's sha, then `gh api 'repos/<r>/git/trees/<sha>?recursive=1'` — so it is never the whole repository's tree, which comes back `truncated` for Istio.
  - **A page** is a `*.md` or `*.mdx` blob under that directory, less `_index.md` and `README.md`, and less any above 100 KiB (a generated reference), each skip recorded. A leaf bundle's `index.md` or `index.mdx` is that bundle's page, as Istio's pages and Gatsby's tutorials are.
  - Pages are sorted by path in byte order. The round robin skips a product with no page left of a type.

  **Verified through `gh api` on 2026-12-06** (`/tmp/claude-1000/s/169491817995/scratchpad/n3/n3.json`), at `kubernetes/website` `ee8a16e892f4`, `istio/istio.io` `d00577c855e1` and `gatsbyjs/gatsby` `0ac6c88a72c4`, no tree truncated. Pages per type:

  | Product | tutorial | how-to | reference | explanation |
  |---|---|---|---|---|
  | Kubernetes | 31 | 197 | 1,089 | 165 |
  | Istio (bundles) | 14 | 64 | 135 | 4 |
  | Gatsby | 19 (all `index.mdx`) | 145 | 117 | 19 |

  So the 40 pages and the 4/3/3 split of each type form. Istio's four explanation pages cover its three, and only a third extension round would find it empty, where the round robin skips it. Task 4.1 Step 1 gives the round-robin rule and the halves.

  *(Amended 2026-12-12, the controller's ruling R-B8 on batch 4's pre-flight.)* **The raw record above no longer exists** (the pre-flight, its section 7), so no page list survives; the tree keeps the prefixes and the counts. **The reads** are `env -u GITHUB_TOKEN gh api`, on the three repositories, at each default branch's commit, resolved once by Task 4.1 Step 1 and recorded as a full SHA: public, read-only reads, with nothing about the user or this project in any request. **The handoff** for each proxy page is the one DV Phase 5 writes (DV:438), its `unit` written by this rule: `id`, the page's path, lower-cased, with each `/` and `.` made `-`; `title`, its front matter's `title`, else its first `#` heading, else its file name; `type`, its directory's type above; `audience`, `user`; and `roles`, one role per product, fixed before the first dispatch — Kubernetes `cluster operator`, Istio `mesh operator`, Gatsby `site developer`. Class 4 is judged against that one role, a limit of the proxy recorded beside R18's dispatch limit.
- **R21 — the BKM split moves `/docs-capture`'s block.** It is BKM's largest (about 9,050 characters), and this track grows `/docs-write`'s and `/docs-verify`'s lines, which stay together with `/docs-audit`'s.
- **R22 — the coupling rotation** (rewritten 2026-12-10 by the controller's ruling R-B1, on the pre-flight's re-plan) moves the coupling file's oldest bullet, `workflows-core` 1.109.10's, into `-history-10.md`, the newest history file with room (8,390 characters); `-history-9.md`, at 19,138, has none: the 1.108.0 bullet, which revision 3 planned to move there, moved there with other work, and the file now runs to 1.109.4. The tree's practice, each history file's header says, is a new file only where the newest one has no room — as the design's *Sweeps and budgets*, amended the same day (R-B4), now says too, so batch 3 departs from nothing. Its edits 1 to 8 and their sizes are *Exact copy*'s *The coupling rotation* and *Budgets*'; edit 7 also mends a range `026dae32d` left behind (R-B2), and `CLAUDE.md`:118 takes no edit (R-B3).
- **R23 — the i18n proxy for F7** (the design: "may") is not measured. It gates nothing, and batch 4's to-test entry says the rate is unmeasured.
- **R24 — F8-D3's second reader** is a fresh Opus reviewer (the controller's ruling 1), given the entries, EC §4 and §5 and WC Method steps 3 to 5, and never the measurer's judgments. Batch 4's pull request names it, beside R15, R18, R19 and R20.
- **R25 — TF's commit.** Each entry leaves TF in its batch's release commit, the commit that ships its fix (TF:3; sp3's practice).
- **R26 — verification records** are `docs/superpowers/verification/<date>-doc-d-g1-to-fix-batch<k>.md`.
- **R27 — one BL function decides a step's retarget and removal** (the controller's ruling 8). F7-D1's trigger and F7-D3's four conditions read the steps' targets and `expect`s, which only the script reads (BKR:15).
  - `walk-check` prints `retargetable`, each step whose target is a mapping holding `label` or a `navigate` string, which is the trigger for both follow-up questions.
  - It also prints `gone_kept`, one entry per step answered `blocked` with `gone: true` that F7-D3 keeps blocked. Its `why` is `first` (the first step), `before` (the step before was not answered `differs` in this walk), `capture` (a capture's `after_step` is this step; or is neither a step number nor null, empty or absent, which the check takes to name every step; or, where this step is the last step, is null, empty or absent, or names no step of the walkthrough, which places that capture after it) or `expect` (another step's `expect` names the gone target in more than a bare reach expectation, or cannot be read). `by` is that other step's number, for `expect`, and `null` otherwise. *(Amended 2026-12-12 by the controller's rulings R-b and R-c on Task 4.3's re-review, R-b's capture after a gone last step and R-c's phrase; and the `expect` test's unread case, which `_step_moves` applies and DV:856 and the stays-blocked line state. Amended again the same day by the controller's addendum, which widens R-b to an `after_step` that names no step of the walkthrough.)*
  - DV's move test reads them. `walk-remove` calls the same function and refuses `kept` unless the step is gone and absent from `gone_kept`.

- **R28 — an internal `release` unit** (the controller's ruling on the amendment review's *Declined* point). `/docs-audit` can mint one: `ia-planner` sets `visibility` from `audience` — `user`, so `public`, for a `release` surface's `explanation` unit — and departs from that default where the surface's own evidence says the thing is not customer-facing (`agents/ia-planner.md`:86), and `backlog-format.md` §1 lets a person set it independently (its comment on `visibility`, `public|internal — defaults from audience, set independently`, :39; the re-review's N8); nothing in either confines a `release` unit to `public`. **It is drafted, fail-closed**, never refused:
  - unit test 6 holds it to an internal build, as any internal unit;
  - Phase 2's summary names no `whats-new/v<major>/` section for it, that section being the public tree's, and the page-path test puts its page under `<content root>/internal/` (BR §3), at Phase 2 and at Phase 3's re-check;
  - so `--order` is never passed, its directory never being `<root>/whats-new/v<major>`, and no `Hub:` line prints;
  - `release-page` reads `visibility` from the backlog and refuses `place` for an internal unit's page outside `<root>/internal/` (R12), so the program holds the rule whatever page path the command passed; that `--root` is the page's content root is the command's page-path test's to hold (Phase 5 step 1), since the program reads no profile (the re-review's N6), and writes `<!-- docs-visibility: internal -->` (F6-D5 step 5).

  Chosen over refusing the unit with a stop of its own: the audit mints it lawfully, and every route to the public tree is closed by a test the command and the program each make — the program's relative to the `--root` it is given, the command's page-path test holding that `--root` to the page's content root (N6) — the visibility marker and the internal build's exclusion behind them; a refusal would close nothing more and would leave a lawful unit with no route but a hand-written page. Task 3.2's `release_page_exclusive` and Task 3.5's T-W27 test it.

## Review Focus

The inputs a person will meet that no gate exercises, most likely first. Each has its test in the owning task.

| # | Input | Expected | Test |
|---|---|---|---|
| RF1 | A navigation file that lists pages implicitly: an awesome-pages `.pages` whose `nav:` is `[index.md, ...]`, a `sidebars.json` holding only `{"type": "autogenerated"}` | No sibling, so no target. The consent names the file and says the repository's own navigation decides; nothing is written to it | 2.2 `nav_test_implicit_listing`; 2.3 T-N8 |
| RF2 | A navigation file with CRLF endings, the writer adding its entry in the file's ending, or in LF | An entry in the file's own ending is held; a run whose ending differs, or any other line whose ending changed, is `changed` and restored | 2.2 `nav_added_crlf_held`; 2.3 T-N9 |
| RF3 | Version headings as people type them: `# v1.24.0`, `# 1.24.0 ` (trailing space), `# 1.24.0 — 2026-12-01`, `## 1.24.0` | `v1.24.0` and `1.24.0` are in class; the dated one is counted, never printed; `## 1.24.0` under a version, or before the first, is `DOCS_WRITE_RELEASE_SHAPE` with its line | 3.1 `release_drafts_heading_class`, `release_drafts_outline_refused`; 3.4 T-W7 |
| RF4 | An `origin` over SSH whose key needs a passphrase, or an unknown host, with no terminal | The fetch fails, or is capped at 60 s, never hangs the run; the consent says the refs are as last fetched; the run goes on | 1.5 T-B11 |
| RF5 | A renamed control's name typed with `"`, `#`, `: `, a leading `-` or non-ASCII | Stored by `walk-record` as typed, read back by `walk-check` in shape; `walk-retarget` writes it exactly; a walk on the retargeted step reads the same name | 4.2 `walk_rename_name_text`; 4.3 T-S2 |
| RF6 | A drafts file whose bullets hold a fenced code sample with a `#` line, a heading or `<details>`; two drafts filed one after another, the second indented under the first's bullet, or both lists of one kind, or the first ending inside a code sample its bullet leaves unclosed | Read, each sample and heading inside its bullet on the page; a scope comment inside a bullet refused `nested`; between two drafts that would run together, and directly after a draft ending inside an unclosed sample in its bullet, the body holds `<!-- -->`, each draft rendering as in its file | 4.7b `release_drafts_containers`, `release_drafts_separator`; T-O1, T-O2 |

## Coverage (design item → task)

| Design item | Task |
|---|---|
| F1-D1 | 1.2 |
| F2-D1 the fetch | 1.5 (BR §4, FH, BRUN), 1.6, 1.7 (the calls and consents) |
| F2-D2 the lifecycle order, `presumed`, `why`, the base to `SHAPE_CAP`, MD2's stop | 1.3 (BL), 1.6, 1.7 (callers) |
| F2-D3 `dropped`, the local-only form | 1.3, 1.6, 1.7 |
| F2-D4 the adopt question, FH:151 and :161 | 1.5 |
| F2-D5 the whole-call budget | 1.3; the 300000-ms Bash timeout in 1.6, 1.7 |
| F3-D1 every ref, its cap, budget and measurement | 1.1, 1.4 |
| F3-D2 refs outside the class | 1.4, 1.6, 1.7 |
| F3-D3 other worktrees | 1.4, 1.6, 1.7 |
| F3-D4 the decline line, the consent, *Limits* | 1.5 (FH §6.5), 1.6, 1.7, 1.8 |
| F4-D1 the table, code forms | 2.1 (rows), 2.2 (forms), 2.3 (DW) |
| F4-D2 the measurement, KD's globs | 2.1, 2.3 |
| F4-D3 the five tests | 2.2, 2.3 |
| F4-D4 the added-lines test | 2.2, 2.3 |
| F5-D1 a profile-named file | 2.3 |
| F5-D2 PS:140 | 2.4 |
| F5-D3 the scan filter | 2.4 |
| F6-D1 the drafts' read, not actionable; `release-artifact-path` | 3.3 (BR), 3.4 (DW Phase 1, `DOCS_WRITE_ARTIFACT`) |
| F6-D2 the version and its class, `docs-auditor` | 3.1 (`VERSION` in BL and BR §3), 3.3, 3.4 |
| F6-D3 the body's shape | 3.1 |
| F6-D4 `release-drafts`, its `--path` read as UTF-8 | 3.1 |
| F6-D5 the release path, phase by phase; R28, an internal `release` unit | 3.2 (the page program, its UTF-8 read, its internal `place`), 3.4 (Phase 1, the scratch directory, `DOCS_WRITE_RELEASE_READ`), 3.5 (Phases 2, 4 to 9, DW:26, the report's lines, UB §1, §2 and §3.5, GL §9) |
| F6-D6 no review | 3.5 |
| F6-D7 the marker; DV and DC still refusing | 3.2 (the marker), 3.7 (DV:158, DC:126) |
| F6-D8 per version under a hub, its links by hand; RELEASE-PAGE-STALE | 3.3 (ST, CM, `ia-planner`, FG), 3.5 (the `Hub:` line), 3.7, 3.8 (TF) |
| The GIT-G1 edits 1 to 4 | 3.6 |
| F7-D1 to F7-D6 | 4.2 (BL, EC), 4.3 (DV, UB, BF, FH) |
| F8-D1 the method, the class word | 4.4 (EC), 4.5 (WC), 4.6 (DV) |
| F8-D2 the block, persistence, mapping | 4.4, 4.4b, 4.6, 4.7 |
| F8-D3 the measurement and its stop | 4.1 |
| F8-D4 the exit narrowed | 4.6 |
| F8-D5 a walkthrough of no step | 4.4, 4.5, 4.6, 4.7 (DW, DC) |
| F8-D6 the move test, *Can't tell* | 4.6, 4.7 |
| F8-D7 the apply brief, the marker | 4.7 |
| F8's subject on the pages, the rules and the family map (the controller's ruling R-B3) | 4.8 (the pages, BKM, `workflows-core/docs/family-map.md`:202), 4.9 (`workflows-core` `<W4>`, the two-plugin bullet) |
| F9-D1 to F9-D4, F9-D6 | 4.7b |
| F9-D7 the readers, and the mutant pass | 4.7b (Steps 3 and 4), 4.10 |
| F9's prose: RNT §1, docs-audit.md:160, the `/docs-write` page | 4.8 |
| F9's close: TF, the CHANGELOG, the machine coupling bullet, to-test check 5 | 4.9 |
| *Departures*' dated lines | 1.8, 3.7, 4.8 |
| *Residuals* to *Accepted* | 1.9, 2.6, 3.8 (WHATSNEW-WRITE's hub row), 4.9 |
| *Sweeps and budgets* | each pages task; the BKM split (1.8); the BKR move (3.3); 3.8 (the rotation) |
| *Release shape*, coupling | 1.9, 2.6, 3.8, 4.9 |
| *The to-fix, feature-gaps and to-test updates* | each release task |
| *What is left to the builder* | *Exact copy* (wording), *Shared names* (JSON, verbs), R7 to R17, 2.1 (the table), 2.4 (F5-D3's handoff field) |

---

# Batch 1 — the base and the records (`feat/doc-d-g1-to-fix-b1`)

*Usable:* `edit`'s restore case is an exit code no caller copies. Every backlog run fetches `origin` once before its base read. It passes over, or stops on, a unit the base presumably moved, and stops `--next` on a base whose own backlog cannot be read. It names a local `<base>` that origin dropped, and reads every ref, a ref outside the class and every other worktree for a capture in flight.

### Task 1.1: The records-read measurement [controller, before Task 1.4]

**Files:** none in the tree; the progress file.

- [ ] **Step 1: Build the repository.** In the session's scratchpad, build a repository whose `main` holds a backlog, and 1,000 branches, each one commit ahead of `main`, every tenth holding `.dev-workflows/records/U-<k>.yml`. Record git's version, the machine, and whether the disk is local.
- [ ] **Step 2: Time F3-D1's per-ref read**, cold (after `sync; echo 3 > /proc/sys/vm/drop_caches` where permitted, else a fresh clone) and warm. For each ref, newest first, it makes:
  - one `git ls-tree -z --full-tree <oid> -- .dev-workflows/records/U-1.yml … .dev-workflows/records/U-100.yml`;
  - `git merge-base --is-ancestor <oid> <base oid>`;
  - `git merge-base --is-ancestor <oid> HEAD`.

  Record the refs read in 20 s, and the total for 1,000.
- [ ] **Step 3: Decide.**
  - **At least 60 refs in 20 s, cold:** F3-D1 ships as designed. Record the rate, which Task 1.8 states on the `/docs-capture` page's *Limits*: about N refs a second here, so a repository past 20 × N refs leaves the rest counted in `records.unread`.
  - **Fewer than 60:** stop. F3-D1 would read fewer refs than today's 60, and that goes back to the controller and the maintainer with the numbers before Task 1.4 starts.
- [ ] **Step 4: Record** in the progress file. Task 1.9's commit message carries the figures.

### Task 1.2: `edit` exits 5 (F1) [security-sensitive]

**Files:**
- `plugins/docs-workflows/scripts/backlog-lines.py`: the undo-failed path; the docstring (*Exact copy*, F1); `case_edit_undo_failed`.
- `plugins/docs-workflows/references/finish-and-handoff.md` §6.4 step 4.
- `commands/docs-write.md` Phase 9 step 3 and the invariant; `commands/docs-verify.md`:46, :77, :404, :834, :846, :1064 and the invariant; `commands/docs-capture.md`:50, :1840, :1857 and the invariant (*Exact copy*, F1, *The other sites*); every further site that lists `edit`'s exits, found by subject (`command grep -rn "exiting 2\|exited 2\|\*\*2, or anything" plugins/docs-workflows`). BF:70 is re-read and left, as the design says.

**Interfaces:** produces `edit`'s exit 5. Every later task that cites `edit`'s exits names 0, 3, 4, 5 and 2.

- [ ] **Step 1: Before counts** (*The sweep*, batch 1's first row).
- [ ] **Step 2: The failing case.** `case_edit_undo_failed` now asserts:
  - exit 5;
  - stdout empty;
  - stderr exactly `backlog-lines: not run (<WHY_UNDO>)`, as today;
  - the docstring's exit paragraph holds `Exit 5:` once, and its caller rule holds `edit exiting 5 ends the unit and stops the run, and the caller restores the backlog`;
  - FH §6.4 holds no copy of `WHY_UNDO`'s text, nor its first eight words.

  It drops the two text-equality checks (the caller rule and FH quoting the line). Its AST checks stand: `WHY_UNDO` named in `_undo_failed` alone, and assigned once. `edit_undo_failed_over_another_writer` and `edit_undo_failed_unreadable` stand at exit 2. Run: FAIL on the exit.
- [ ] **Step 3: Implement.** `_undo_failed`'s caller exits 5 where it returns `WHY_UNDO`, and 2 otherwise; no other path exits 5. Write the docstring. Run: `selftest: 216 passed`.
- [ ] **Step 4: The prose** (*Exact copy*, F1), FH and the three commands.
- [ ] **Step 5: Traces.**
  - **T-B1:** `/docs-write`'s Phase 9 with `edit` forced to 5. The backlog is restored from its copy, and the stop line takes the 5 alternative.
  - **T-B2:** the same with exit 2, `WHY_RACED`. The backlog is left, and the report names it and the copy.
  - **T-B3:** `/docs-verify`'s record edit exiting 5, and `/docs-capture`'s record commit edit exiting 5. Each restores, as T-B1.
- [ ] **Step 6: After counts** (*The sweep*, batch 1's first row). `so the backlog still holds the edit, unchecked`, wrap-insensitive over the scope, finds 0 matches in source: `WHY_UNDO`, whose two literals split it, alone holds it. `says of that line` is 0, `the one §6.4 quotes` 0, and `exited anything but 5` 3. `undo failed on its own write` is no gate: the new stop lines and BL's *Exit 5* sentence hold it by design, and BF:70 keeps it.
- [ ] **Step 7: Gates. Step 8: Commit:** `fix(doc-d-g1): backlog-lines.py edit exits 5 where its undo failed on its own write, and no caller matches its stderr`.

### Task 1.3: `moved`'s base read — the lifecycle order, the causes, the dropped base and the budget (F2-D2, F2-D3, F2-D5) [security-sensitive]

**Files:**
- `plugins/docs-workflows/scripts/backlog-lines.py`: `cmd_moved` and its base read; the constants (*Shared names*); the docstring's `moved` paragraph, its *A limit:* sentence (BL:58-60) rewritten to F2-D3's case that stays; the self-test.

**Interfaces:**
- Produces `base.presumed`, `base.why` and `base.dropped` (*Shared names*), and `MOVED_BUDGET`'s behaviour: exit 0 with what was read, unread refs counted in `more`, an undecided base taking `why: "git"`. Task 1.4 adds the budget's share of `records.unread`.
- Tasks 1.6 and 1.7 consume these exactly.

- [ ] **Step 1: The failing cases** (10 new):
  - `moved_lifecycle_order_pinned`: BF §3's table, read from `backlog-format.md` itself. BL's order is BF's six statuses less `stale`, and every row whose *From* and *To* both lie in the order goes forward in it (`missing → captured`, `missing → drafted`, `captured → drafted`, `captured → published`, `drafted → verified`, `verified → published`, `missing → published`, …). So a backward edge between the five, or a new status, fails here first, which is what DOC-D-G2's edges must re-read (F2-D2's *Risks*).
  - `moved_presumed_shallow`: a depth-1 clone whose `origin/main` holds U-1 `drafted` and HEAD's branch `missing` gives `presumed {U-1: [{base: "origin/main", status: "drafted"}]}`, `why {"origin/main": "merge-base"}`, and `origin/main` absent from `base.unreadable`.
  - `moved_presumed_orphan`: the same on an orphan branch.
  - `moved_presumed_status_outside_five`: the base at `stale`, and at `retired` (in the status class, not one of the five), is presumed in each.
  - `moved_presumed_order_untold`: base `missing` with working `drafted`, and base `captured` with working `drafted`, are each untold; the base stays in `base.unreadable`, `why` `merge-base`.
  - `moved_why_causes`: a base backlog out of shape gives `backlog`; a forced git failure on the base's blob gives `git`; a shallow clone gives `merge-base`.
  - `moved_base_read_to_shape_cap`: the base's backlog at 2 MiB, in shape, is read, not unreadable; a merge base's 2 MiB backlog is read; a kept ref's 2 MiB backlog is still unreadable (`REF_CAP`).
  - `moved_dropped_after_force_push`: `origin/main`'s reflog holds the local `main`'s tip, and `origin/main` is then force-pushed without it. The local `main` is not read, `dropped ["main"]`, and nothing is moved by it.
  - `moved_dropped_needs_reflog`: the same with the reflog expired (`git reflog expire --expire=now --all`) reads the local `main` as today, unpushed, with `dropped []`.
  - `moved_budget_spent`: `_with("MOVED_BUDGET", 0, …)` exits 0. The listing is made (R5), the base is undecided, `why: {"origin/main": "git"}`; `more` counts every listed ref; no ref is named.

  **Existing cases this task rewrites** (M1), each named in the task report with what changed:
  - `case_base_shallow_unknown`: U-001, `drafted` on the base and `missing` on the branch, is now presumed, its base out of `base.unreadable` with `why` `merge-base`, no longer unreadable;
  - every literal of `moved`'s full output gains `"presumed": {}, "why": {}, "dropped": []` inside `base` (or the members the case makes): `moved_without_records_unchanged`, `case_ref_name_outside_class` (BL:4622), `case_moved_records_base_and_refs` (:9675), `case_moved_records_one_ls_tree_per_ref` (:9912, :9967) and `case_moved_records_unreadable_base` (:10053, :10077);
  - `_moved_ok`'s check of `base` compares the two members it reads today and ignores the three new ones, which the new cases check.

  Run: FAIL naming `moved_lifecycle_order_pinned`.
- [ ] **Step 2: Implement.**
  - **The order** is BF §3's five, `missing` < `captured` < `drafted` < `verified` < `published`, held to BF's text by `moved_lifecycle_order_pinned`.
  - **The budget** (R5): its clock starts with the verb; HEAD's `symbolic-ref`, the base's `rev-parse` and the `for-each-ref` listing take `GIT_TIMEOUT` alone; every git call after the listing is checked against it first.
  - **The reflog test** reads `git reflog show --format=%H -n 100 refs/remotes/origin/<base>` and runs `merge-base --is-ancestor <local tip> <entry>` per entry until one exits 0. It holds `REFLOG_CAP`, and each call is under the budget.

  Run: `selftest: 226 passed`.
- [ ] **Step 3: The docstring.** `moved`'s paragraph:
  - states the order, the three members, the 8 MiB reads (the base's, the local `<base>`'s, and each merge base's backlog) and the budget;
  - its *A limit:* sentence names only the local merge whose pull request was closed;
  - the caller rule gains: `presumed` and a local-only move pass the unit over or stop a run named for it; a base whose `why` is `backlog` or `git` stops `--next` and `--batch` and is named at a `<unit-id>` run's consent; `dropped` is named; a ref counted in `more` or `records.unread` holds records unknown, never none.
- [ ] **Step 4: Gates. Step 5: Commit:** `feat(doc-d-g1): moved presumes a base's move by the lifecycle order, names each unreadable base's cause, drops a force-pushed local base, and holds a whole-call budget`.

### Task 1.4: `moved --records` — every ref, refs outside the class, other worktrees (F3-D1 to F3-D3) [security-sensitive]

Runs after Task 1.1's decision.

**Files:** `plugins/docs-workflows/scripts/backlog-lines.py`: the records read, its docstring sentences (BL:93-104), the self-test.

**Interfaces:**
- Produces `records.unread`, `outside_class`, `worktrees`, `unreadable_worktrees`, `worktrees_outside_class` and `worktrees_unknown` (*Shared names*, R6).
- `examined` counts every ref read. The read stays one `ls-tree` per ref (S3's R11a).

- [ ] **Step 1: The failing cases** (10 new):
  - `moved_records_past_sixty`: a record on the 61st newest ref is listed in `refs`.
  - `moved_records_cap_counted`: under `_with("RECORDS_REFS_CAP", 3, …)`, with four refs, `unread` is 1 and the fourth ref is named nowhere.
  - `moved_records_budget_counted` (R5, M10): under `_with("RECORDS_BUDGET", 0, …)`, the base's records are read as without the budget, `why` holds nothing for it, `worktrees_unknown` is `"budget"`, and every ref is counted in `unread`, none named. Under `_with("MOVED_BUDGET", 0, …)` (F2-D5), no records read is made: the base stands in `base.unreadable` with `why: "git"`, its records unknown, and every ref is counted, none named.
  - `moved_records_outside_class_counted`: a ref `refs/heads/x$(id)` (a name git takes and the branch class refuses, as the existing outside-class case uses), which holds a record and a commit HEAD lacks, gives `outside_class {U-1: [{ahead: true}]}`, and its name is in no output byte.
  - `moved_records_blobless_hundredth`: a `--filter=blob:none` clone whose 100th ref holds a record lists it.
  - `moved_records_worktree_uncommitted`: `git worktree add` a second worktree and write `records/U-1.yml` there, untracked. `worktrees {U-1: [<its path>]}`.
  - `moved_records_worktree_detached`: a worktree on a detached HEAD whose tree holds the record is counted.
  - `moved_records_worktree_merged_uncounted`: three worktrees, each holding the merged record unchanged on its branch, give `worktrees {}`.
  - `moved_records_worktree_unreadable`: a worktree whose `.git` file is made unreadable is listed in `unreadable_worktrees`, never as holding none; one marked `prunable` is skipped.
  - `moved_records_caps_pinned`: the batch 1 constants hold *Shared names*' values, and `EXAMINE_CAP` and `READ_REFS_CAP` hold 60 and 20. Tasks 2.2 and 3.1 extend it with `NAV_FILE_CAP`, `NAV_RUN_CAP`, `DRAFTS_FILE_CAP` and `DRAFTS_TOTAL_CAP`.

  **Existing cases this task rewrites** (M1): `case_moved_records_unkept_ref_seen`, whose "one past them is not" and `examined` 58 assume the 60-ref cap, now reads every ref and counts them all in `examined`; and `moved_records_one_ls_tree_per_ref` and the other `moved_records_*` literals gain the new members, empty (`worktrees_unknown: null`). Run: FAIL naming `moved_records_past_sixty`.
- [ ] **Step 2: Implement.**
  - **The order and the budgets** (R5): the base and the local `<base>`, under `MOVED_BUDGET` alone; then the other worktrees, then the refs, newest first, inside `RECORDS_BUDGET` too.
  - **The worktree read:** list with `git worktree list --porcelain -z`, and skip the worktree `--repo` names by `os.path.realpath`. Hold each path to `abs-path`. Make the two calls F3-D3 gives, each under `GIT_TIMEOUT` and the records budget. A budget that ends before the list sets `worktrees_unknown: "budget"`; one that ends partway puts each listed worktree not yet read in `unreadable_worktrees`.
  - **A worktree counts** where the status prints anything, or HEAD is detached and `git -C '<worktree>' ls-tree -z HEAD -- <path>` lists an entry.

  Run: `selftest: 236 passed`.
- [ ] **Step 3: The docstring**, BL:93-104 rewritten: every ref past the drops, newest first, to `RECORDS_REFS_CAP` or `RECORDS_BUDGET`; the members; the worktree read; and its git floor.
- [ ] **Step 4: Gates. Step 5: Commit:** `feat(doc-d-g1): moved --records reads every ref within a cap and a budget, counts refs outside the class, and reads the other worktrees`.

### Task 1.5: The fetch and the finish — BR §4, FH §6.2 and §6.5, BRUN (F2-D1, F2-D4, F3-D4) [security-sensitive]

**Files:**
- `plugins/docs-workflows/references/docs-iteration/backlog-run.md` §4: the origin test, the fetch, the three outcomes, *Not fetched* (DV's missing clause); BR:95 kept.
- `plugins/docs-workflows/references/finish-and-handoff.md`: FH:151's sentence; FH:161's two sites; §6.2 step 1's cause from `base.why`; §6.5's decline line.
- `plugins/workflows-core/references/bounded-run.md`:5.

**Interfaces:**
- Produces BR §4's fetch, which Tasks 1.6 and 1.7 cite as `backlog-run.md` §4's fetch.
- Produces its printed outcome, `fetch exit <n>`, which the consent's fetch clause (*Exact copy*) reports.
- Produces FH §6.5's decline line, printed only for `/docs-workflows:docs-capture`'s interactive record commit (*Exact copy*, F3), never for a `/docs-verify` `record` commit.

- [ ] **Step 1: Before counts.** `nothing here fetches` (FH, 1), `as last fetched` (FH:161, 2), and `backlog-run` in BRUN (0).
- [ ] **Step 2: BR §4** (*Exact copy*, F2). The step runs once per run, after `<base>` resolves and before the first `moved` call, only in a run whose base read leads to a consent. Its output is discarded, as FH §3's rule (FH:80) discards the output of every fetch, pull and push that reference runs — FH itself runs no fetch, only §6.2's pull and §3's push — since git can print a credential `origin`'s URL carries. The fetch touches no branch, index or working tree.
- [ ] **Step 3: FH and BRUN** (*Exact copy*). In FH §6.2 step 1, where `base.unreadable` lists a base, the question names its cause in `base.why`'s words and recommends neither answer.
- [ ] **Step 4: Traces**, each on a throwaway repository:
  - **T-B9:** `origin` set to a path that does not exist. `fetch exit 128`, and the consent's second clause.
  - **T-B10:** no `origin`. Nothing fetched, and the third clause.
  - **T-B11 (RF4):** `origin` set to `ssh://git@127.0.0.1:1/x.git`, and to a host with an unknown key, with no terminal. The fetch fails or is capped at 60 s; the run goes on.
  - **T-B12:** a base move pushed from a second clone after the first clone's last fetch is seen by the base read after this run's fetch.
  - **T-K8:** a `/docs-capture` *Stop* whose push is declined prints the decline line, above the array, first.
  - **T-K9:** a `/docs-verify` walk ended by *Stop*, its `record` commit made, its push offered: no decline line.
- [ ] **Step 5: After counts:** `nothing here fetches` 0; `backlog-run` in BRUN 1. Then BRUN's recipe, `command grep -rl 'scripts/bounded\.py' plugins/*/commands plugins/*/agents plugins/*/references`, lists `backlog-run.md` too.
- [ ] **Step 6: Gates. Step 7: Commit:** `feat(doc-d-g1): a backlog run fetches origin once, capped, before its base read; the adopt question names an unreadable base's cause`.

### Task 1.6: `/docs-write` Phase 1 — the fetch, the new members and their lines [security-sensitive]

**Files:** `plugins/docs-workflows/commands/docs-write.md`:
- *The base* and the `<unit-id>` base read (:131-136): BR §4's fetch first; the Bash timeout of 300000 ms on `moved`; `presumed`, the local-only test (R4), `why`, `dropped`, `records.unread`, `outside_class` and the worktree members, each as F2-D2, F2-D3, F3-D2 and F3-D3 say for a `<unit-id>` run;
- *A record here* (:136);
- the `--next` and `--batch` read (:141), with the pass-over reasons and `DOCS_WRITE_BASE_UNREADABLE`;
- the consent (:174): the fetch clause, `why`, `dropped`, and the records clauses (*Exact copy*);
- the report's *Selection*, *Sources* and *Git state*, where they name the base read.

**Interfaces:** consumes Tasks 1.3, 1.4 and 1.5. Every new printed line is from *Exact copy*.

- [ ] **Step 1: Before counts.** `DOCS_WRITE_BASE_MOVED` (2), and `--records` calls (2).
- [ ] **Step 2: Edit** (*Exact copy*, F2 and F3).
- [ ] **Step 3: Traces**, each on throwaway repositories as B46 and B48 did:
  - **T-B4:** a shallow clone whose base drafted a unit. `--next` passes it over with the presumed reason; `<unit-id>` stops with the presumed `DOCS_WRITE_BASE_MOVED`.
  - **T-B5:** an orphan branch, the same.
  - **T-B6:** the base's backlog out of shape. `--next` stops with `DOCS_WRITE_BASE_UNREADABLE`'s first alternative; `<unit-id>` goes on, the consent and §6.2's question naming the cause.
  - **T-B7:** `origin/main` force-pushed without the local `main`'s move. The consent names `dropped`.
  - **T-B8:** an unpushed local move. `--next` gives the local-only reason; `<unit-id>` stops with the local-only form.
  - **T-K1:** a record on the 61st ref. `--next` passes a `missing` how-to over.
  - **T-K2:** a record on a ref outside the class, ahead. Passed over with the count's reason.
  - **T-K3:** a record uncommitted in a second worktree. Passed over, and the consent of a `<unit-id>` run names the path.
  - **T-K4:** a single-branch clone. The consent's bracket prints.
- [ ] **Step 4: Gates. Step 5: Commit:** `feat(doc-d-g1): /docs-write fetches before its base read, presumes, names and stops by moved's new members`.

### Task 1.7: `/docs-verify` and `/docs-capture` Phase 1 [security-sensitive]

**Files:**
- `commands/docs-verify.md`: Phase 1 test 1's missing clause (:154, *Exact copy*: no fetch, `as last fetched`, the presumed alternative); *The base* read (:179, :186-196) with the fetch, the Bash timeouts, `presumed`, the local-only form, `why`, `dropped` and `DOCS_VERIFY_BASE_UNREADABLE`; the consent (Phase 3); the report.
- `commands/docs-capture.md`: Phase 1 unit test 7 (:153), *The base read* (:163-165), `--next` (:178-190) with the pass-over reasons and `DOCS_CAPTURE_BASE_UNREADABLE`, the consent (:435) with the fetch clause, the records clauses and F3-D4's sentence, the report.

**Interfaces:** consumes Tasks 1.3 to 1.5, exactly as Task 1.6 does.

- [ ] **Step 1: Edit** (*Exact copy*). `/docs-verify` reads no record, so it takes F2 alone.
- [ ] **Step 2: Traces:**
  - **T-B4v**, **T-B6v** and **T-B8v:** T-B4, T-B6 and T-B8 under `/docs-verify`.
  - **T-B13:** the base at `missing` with the working branch at `drafted`. `/docs-verify` goes on.
  - **T-B14:** the base at `stale`. Presumed.
  - **T-B15:** test 1's missing clause in a shallow clone. No fetch is made, and the line names the presumed base, as last fetched.
  - **T-K5:** T-K1 to T-K3 under `/docs-capture --next`.
  - **T-K6:** three worktrees each holding the merged record unchanged. `/docs-capture --next` resumes the unit.
  - **T-K7:** 2,001 refs, made by `git update-ref --stdin`, the cap as shipped. At least one ref is counted, and the consent names the count as unknown, never a ref. Where Task 1.1's rate reads fewer than 2,000 refs in 20 s here, the budget binds first, and the count is 2,001 less the refs read.
- [ ] **Step 3: Gates. Step 4: Commit:** `feat(doc-d-g1): /docs-verify and /docs-capture fetch before the base read, and read moved's new members`.

### Task 1.8: Pages, rules and sweep, batch 1 [mechanical]

**Files:**
- The `/docs-write`, `/docs-verify` and `/docs-capture` docs pages: the base read; the fetch; *Limits* naming each batch-1 residual (*Residuals*' rows for BASE-MOVED-STALE and CAPTURE-IN-FLIGHT), and Task 1.1's rate.
- `docs/reference/references.md` (BR §4).
- BKR: BKR:15's exit-5 sentence (*Exact copy*, F1), and batch 1's BKR:15 and BKR:18 sentences (*Exact copy*, *BKR's sentences*).
- BKM (the three map lines gain `fetch origin (bounded, 60 s)`; split first where it would pass 20,000).
- The dated lines under S3-D9 and S3's R11 (S3:534), each naming F3.

- [ ] **Step 1: The sweep**, batch 1's four rows, and the probe. Before counts; edits; after counts against *The sweep*'s expectations.
- [ ] **Step 2: Sizes:** BKR, BKM, `CLAUDE.md`, before and after.
- [ ] **Step 3: Gates. Step 4: Commit:** `docs(doc-d-g1): batch 1 on the pages and in the rules — the fetch, the base's causes, the records read`. **Step 5: The mermaid gate**, on that commit (*Gates*).

### Task 1.9: Release, batch 1 [mechanical]

**Files:**
- `plugin.json` and `CHANGELOG.md` of `docs-workflows` and `workflows-core`, and `.claude-plugin/marketplace.json` (versions only);
- `.claude/rules/plugin-updates-coupling.md`;
- `docs/superpowers/to-fix.md`, `to-test-on-real-project.md`, and the feature-gaps review.

- [ ] **Step 1: Merge; re-derive** every count, size and version.
- [ ] **Step 2: Versions:** `docs-workflows`' next free minor (1.51.0 at plan time), and `workflows-core`'s next free patch (1.109.6). The CHANGELOG names:
  - exit 5;
  - the fetch and its failure;
  - `presumed`, `why`, `dropped`, MD2's stop and the budget;
  - the records read, with Task 1.1's rate;
  - each residual.

  `workflows-core`'s names BRUN's list.
- [ ] **Step 3: The coupling bullet** (*Exact copy*, batch 1). Measure the file: about 19,350 after.
- [ ] **Step 4: TF:**
  - delete WHY-UNDO-COPY, BASE-MOVED-STALE and CAPTURE-IN-FLIGHT;
  - eight *Accepted* bullets, one per *Residuals* row of the two entries;
  - the section's sentence.

  **To-test:** the design's check 1 (a `--next` in a shallow clone whose base drafted a unit, passing it over). **Feature-gaps:** the DOC-D-G1 heading and row gain the design and this version; DOC-D-G2's heading gains the order note (*Exact copy*).
- [ ] **Step 5: Gates. Step 6: Commit:** `release(doc-d-g1): docs-workflows <X>, workflows-core <Y> — the to-fix batch 1: edit's exit 5, the fetch, the base's causes, the records read`. Its body carries Task 1.1's measurement.

### Task 1.10: Close, batch 1 [security-sensitive]

- [ ] **Step 1: Consistency.**
  - Every printed line and array batch 1 adds is verbatim in its owner (`command grep -F`).
  - The selftest case names in Tasks 1.3 and 1.4 each run.
  - BL's docstring and the three commands name the same exits.
- [ ] **Step 2: No regression.**
  - sp3's batch 3 records-read traces, and the sp1 plan's `/docs-write` traces (its own T-N family, not this plan's), re-run against the final tree.
  - Every hunk of `git diff origin/main...HEAD -- plugins/docs-workflows/commands plugins/docs-workflows/references` listed with the condition under which it acts.
- [ ] **Step 3: Fail-closed.**
  - A `moved` killed mid-read (Bash timeout) is a stop, never a skip.
  - A worktree path holding a newline is counted in `worktrees_outside_class`, never printed.
  - A reflog entry outside `OBJECT_ID` is skipped.
  - `edit` exiting 1 leaves the backlog.
- [ ] **Step 4: GIT-G1 audit.** `git diff origin/main...HEAD --stat` shows no GIT-G1 file (*Global Constraints*), and `plugins/workflows-core/` holds BRUN:5 alone.
- [ ] **Step 5: The sweep's counts; the full CI list.**
- [ ] **Step 6: The PR text:**
  - the three entries, and their residuals moved to *Accepted* (MD9);
  - Task 1.1's measurement;
  - the design's *Departures* this batch makes: FH:161 (the fetch, MD1); `--next` and `--batch` stopping on an unreadable base backlog (MD2); B46's rule (BL:52-54); BL:52's and :69's cap; S3-D9 with S3's R11 (S3:534);
  - the fetch's `-c gc.auto=0 -c maintenance.auto=false`, a builder's detail of MD1 (the controller's ruling 5);
  - the versions and the coupling;
  - the attribution lines.

### Task 1.11: Verification record, batch 1 [mechanical]

Written last, after the final fix wave. `docs/superpowers/verification/<date>-doc-d-g1-to-fix-batch1.md` holds:
- every expected value re-derived against the merged tree, never copied from this plan: the selftest count, the sizes, the sweep's counts;
- each trace by name with its outcome;
- Task 1.1's figures;
- each review's findings and their disposition;
- the full CI list's printed `EXIT`.

Commit: `docs(doc-d-g1): to-fix batch 1 verification record`.

---

# Batch 2 — navigation (`feat/doc-d-g1-to-fix-b2`)

*Usable:* a drafted page's entry goes into a navigation file the profile names, or one at a generator's fixed path, under five tests and an added-lines check. Navigation kept in code is named, never edited, and a scan of `<top>` grounds no page on the documentation itself.

### Task 2.1: The navigation-file measurement (F4-D2) [controller, first]

**Files:** none in the tree; the progress file.

**Nothing is cloned, built or run** (the controller's ruling 4; R10). Every file is read through `env -u GITHUB_TOKEN gh api repos/<r>/contents/<path>`, and a repository's tracked pages through `env -u GITHUB_TOKEN gh api 'repos/<r>/git/trees/<sha>?recursive=1'`, `<sha>` the content root's own tree where the whole repository's comes back `truncated` (as R20 reads a type directory). Each repository's commit read is recorded.

**What a search result counts as** (M4): `--filename` matches by prefix, so a result counts only where its path's last segment equals the name searched, exactly (`mkdocs.yml.in` and `mkdocs.yml~` do not). **Fewer than three qualifying** among the 100: take those that qualify and record the shortfall; for a row, Step 4 decides on what was found.

- [ ] **Step 1: The census** (F4-D2's sample). The candidate set is fixed before any repository is read:
  - For each generator, the first 100 results of `env -u GITHUB_TOKEN gh search code --filename <name> --limit 100 --json repository,path`, ordered by the repository's full name.
  - The names searched: MkDocs (`mkdocs.yml`, taking only a config with no `nav:` key), mdBook (`book.toml`), GitBook (`.gitbook.yaml`), Docusaurus (`docusaurus.config.js`, then `docusaurus.config.ts`), Jekyll (`_config.yml`), Hugo (`hugo.toml`, then `config.toml`) and Sphinx (`conf.py`). **VitePress** is searched with the query `path:.vitepress` beside `--filename` (`config.mts`, then `config.ts`, `config.js` and `config.mjs`), and a result counts only where its path ends `.vitepress/config.<ext>`.
  - Take the first three repositories that hold a documentation site `/docs-init` did not scaffold. That gives 24, or fewer where a generator's search falls short. Each result skipped is recorded with why.
- [ ] **Step 2: Per census repository, record** where navigation lives (a data file, a Markdown list, code, page frontmatter, or the directory listing), its path, and what `nav-test`'s sibling rule finds for three of its pages, applied by hand to the forms of F4-D1's last column.
- [ ] **Step 3: Per row, the four conditions** (F4-D2, the fourth as R10 rewrites it):
  - **The row's candidates:** the first 100 results of `env -u GITHUB_TOKEN gh search code --filename <the row's file name> --limit 100 --json repository,path` (`.pages`, `SUMMARY.md`, `navigation.yml`, `sidebars.json`), ordered by the repository's full name. Keep those at the row's fixed path, and take the first three that pass the row's sibling test.
  - **The conditions:** the form is data or a Markdown list; the generator's documentation fixes the path (cited in the progress file); the sibling test finds a sibling; and the fourth, R10's two tests — the file, with an entry added in a sibling's form for a new page, still parses under R10's safe parser, **and that added entry passes `nav-added`'s rules** (R8's allowlist and denylist, one run of at most 20 lines, a whole-token reference), applied by hand. A row whose own entries cannot take a write fails the fourth.
  - A form the census shows that meets all four is a candidate row too, its candidates found the same way.
- [ ] **Step 4: Decide:**
  - **A row meeting all four on at least one candidate** ships.
  - **A row that does not** loses its row name (Task 2.2's `--row`), its table row (Task 2.3), its KD glob and its page line, and *Residuals*' NO-PLACEMENT-TARGET row names its path. **Its reference form stays** under `profile` and `nav-config` (R9).
  - **A new form meeting all four** joins, with its path, its form and its reference column, the controller approving its row name (R9). Task 2.2 implements it as a row.
  - **Only `SUMMARY.md` survives:** that row ships alone.
  - **No row survives:** F4 ships the `nav:` config path — F4-D4's added-lines test on every existing `nav:` config, with R8 — and F5-D1's profile-named files under F4-D3's tests. F4-D1's table ships empty, its code forms still named. NO-PLACEMENT-TARGET is **narrowed in TF, not deleted** (Task 2.6), its residual stated: a repository whose navigation is in a data or list file at a generator's fixed path gets no entry unless its profile names that file.
- [ ] **Step 5: Record** the 24 census rows, each row's candidates, each skip and each decision in the progress file. Task 2.6's commit message carries them.

### Task 2.2: `nav-test` and `nav-added` (F4-D3, F4-D4) [security-sensitive]

**Files:** `plugins/docs-workflows/scripts/backlog-lines.py`: the two verbs, the forms per row as Task 2.1 left them, the docstring's opening sentence and usage lines, its paragraphs and caller rule, the self-test.

**Interfaces** (*Shared names*' table; Task 2.3 calls these exactly):
- `nav-test` makes F4-D3's tests 1 to 5, in order, the first that fails named:
  - **1:** no link, a regular file, at most `NAV_FILE_CAP`, opened `O_NOFOLLOW`;
  - **2:** F4-D3's list of executed names, at any depth, and no segment opening with `.` but a file name of exactly `.pages`;
  - **3:** the extension;
  - **4:** the sibling, against `git ls-files -z -- '<root>'` pages;
  - **5:** `--internal` requires the file under `<root>/internal/`.

  The command runs BR §3's `rel-path` and containment tests before it.
- `nav-added` compares the copy and the file line by line, each line's own ending kept. It holds where:
  - the copy's lines stand in order, unchanged;
  - one run of added lines, at most `NAV_RUN_CAP`, holds the page's reference as a whole token in the row's forms, its path read relative to `--root` (R8);
  - the line before the run differs at most by a trailing comma;
  - under `nav-config`, no added line's key is `hooks`, `plugins`, `markdown_extensions`, `theme` or `INHERIT` (`changed`, R8's denylist), **tested before the allowlist**;
  - **in a `.yml` or `.yaml` file**, the run is list items, each opening `- ` after its indent, with continuation lines indented deeper than their item's `- ` in the form `<key>: <scalar>`, and no added line holds `!`, `&` or `*` outside a quoted scalar (`yaml`, R8's allowlist).
- `nav-test` and `nav-added` under `profile` and `nav-config` take the four candidate rows' reference forms whatever Task 2.1 ships (R9).
- `moved_records_caps_pinned` gains `NAV_FILE_CAP` and `NAV_RUN_CAP` (R5).

- [ ] **Step 1: The failing cases** (18 new):
  - `nav_test_rows`: one fixture per row Task 2.1 ships (where none ships, the same four forms under `--row profile`). `.pages` by file name; `SUMMARY.md` with `./guides/foo.md` and with `guides/foo.md`; `_data/navigation.yml` by permalink; `sidebars.json` by doc id. Each gives `target: true` and its sibling.
  - `nav_test_profile_forms`: a `data/navigation.yml` named by the profile matches any row's form.
  - `nav_test_executed_refused`: `package.json`, `pyproject.toml`, `mkdocs.yml`, `docs/mkdocs.insiders.yml` and `conf.py` each give `executed`.
  - `nav_test_dot_segment_refused`: `.github/workflows/docs.yml` and `.vitepress/nav.json` give `executed`; `.pages` passes.
  - `nav_test_form_refused`: `nav.txt` gives `form`.
  - `nav_test_place_refused`: a symbolic link, a directory, and a 300 KiB file each give `place`.
  - `nav_test_index_never_sibling`: a file whose only match is `index.md` or `README.md` gives `sibling`.
  - `nav_test_whole_token`: `foo.md` inside `barfoo.md` and `foo.mdx` is not a sibling; `(foo.md)`, `"foo.md"` and `[foo.md]` are.
  - `nav_test_internal_visibility`: an internal unit with a file outside `internal/` gives `visibility`.
  - `nav_test_implicit_listing` (RF1): `.pages` holding `nav: [index.md, ...]`, and `sidebars.json` holding only an autogenerated item, each give `sibling`.
  - `nav_added_one_run_held`.
  - `nav_added_trailing_comma_held`: a JSON list's last line gains a comma.
  - `nav_added_changed_or_yaml_refused`: another line changed gives `changed`; under `nav-config`, a `hooks:` or `theme:` line added in `mkdocs.yml` gives `changed`, not `yaml`, the denylist tested first; in a YAML target, an added `- !!python/name:os.system foo.md`, `- !ENV X`, `- &a foo.md` or `- *a` gives `yaml`, and a line at the item's own indent not opening `- ` gives `yaml`; `- "a!b": foo.md`, the `!` inside quotes, is held.
  - `nav_added_continuation_lines`: a Jekyll `_data/navigation.yml` entry, `- title: "Foo"` then `  url: /foo/`, is held; a continuation line at the item's indent or shallower, one not `<key>: <scalar>` (a nested `- ` or a bare scalar), and `  url: !!python/name:x` each give `yaml`.
  - `nav_added_run_too_long_refused`: 21 lines give `long`.
  - `nav_added_two_runs_refused` gives `runs`.
  - `nav_added_no_reference_refused` gives `reference`.
  - `nav_added_crlf_held` (RF2): a CRLF `SUMMARY.md` with an entry in CRLF is held; one whose other lines turned LF gives `changed`.

  Run: FAIL naming `nav_test_rows`.
- [ ] **Step 2: Implement. Run:** `selftest: 254 passed`.
- [ ] **Step 3: Gates. Step 4: Commit:** `feat(doc-d-g1): backlog-lines.py nav-test and nav-added, one reading of a navigation file's entries`.

### Task 2.3: `/docs-write` places into a navigation file (F4-D1, F4-D3, F4-D4, F5-D1) [security-sensitive]

**Files:**
- `commands/docs-write.md`:
  - Phase 2 step 3, in this order:
    - **regenerate first**: where it applies there is no placement target, as today;
    - **the `nav:` configs**, as today;
    - **F5-D1, only where no `nav:` config is a target**: each file entry of `documentation_paths`, never a directory, through `nav-test --row profile`;
    - **F4-D1, only where F5-D1 found none**: each table row's file at its fixed path, through `nav-test --row <row>`. *Beside the site's build config* means in the directory holding the config a `builds[]` entry names, or `<top>` where the profile records none;
    - **the code forms**, beside the build config, each found by `test -f` on a listed name, never read or edited: `sidebars.<ext>`, `.vitepress/config.<ext>`, `docusaurus.config.<ext>` and `astro.config.<ext>`, `<ext>` each of `js`, `cjs`, `mjs`, `ts`, `cts` and `mts`;
    - the consent's lines (*Exact copy*);
  - Phase 3's re-check (:207): each navigation file re-tested;
  - Phase 5: `nav-added` in place of the frontmatter program for every placement target that is no `linked_from` page, a `nav:` config included (MD3), with `--row nav-config` for a config, `--row profile` for a profile-named file, and the row's name otherwise; `--root` as R8 says;
  - the report.
- `references/docs-iteration/unit-brief.md` §2 (:40, *Exact copy*).
- `references/key-discovery.md` §1 and `scripts/key-discovery.py`'s `FAMILY_DOC_PATHS` (:105), together: a glob per shipped row missing there (`**/_data/navigation.yml`, `**/sidebars.json`). `case_docs_family_paths_match_the_reference` holds the two equal, so `python3 plugins/docs-workflows/scripts/key-discovery.py --selftest` prints `selftest: 77/77 passed` after the edit, as before.

**Interfaces:** consumes Task 2.2's verbs. Produces the placement targets Task 3.5's release brief takes.

- [ ] **Step 1: Edit.**
- [ ] **Step 2: Traces:**
  - **T-N1:** an mdBook repository whose `src/SUMMARY.md` reads `./guides/foo.md` gains the page's entry beside a sibling.
  - **T-N2:** an awesome-pages `.pages` in the page's directory, by file name.
  - **T-N3:** a Docusaurus repository with `sidebars.js`. Named as code, not edited.
  - **T-N4:** `sidebars.json` with a comma on the line before. Passes `nav-added`.
  - **T-N5:** a writer that changes another line of `mkdocs.yml`'s `nav:`, or adds `hooks:`. The unit ends, and the file is restored.
  - **T-N6:** a profile naming `package.json`, `pyproject.toml` or `.github/workflows/docs.yml`. Refused at the consent by `executed`.
  - **T-N7:** an internal unit with a navigation file outside `internal/`. No target.
  - **T-N8 (RF1):** an implicit listing. No target, and the consent says so.
  - **T-N9 (RF2):** a CRLF `SUMMARY.md`.
  - **T-N10:** a repository with none of the files. The consent and the report name each path looked for.
  - **T-N11:** `--batch 2`, two units placed into one `SUMMARY.md`. Each unit's copy is taken before its own edit, and both hold.
- [ ] **Step 3: Gates. Step 4: Commit:** `feat(doc-d-g1): /docs-write places a drafted page's entry in a navigation file, and holds every non-page target to one added entry`.

### Task 2.4: `documentation_paths`' second reader, and a scan that grounds no page on documentation (F5-D2, F5-D3) [security-sensitive]

**Files:**
- `references/docs-profiles/docs-profile-schema.md`:140 (*Exact copy*);
- `commands/docs-write.md` Phase 4 step 3: for a clone that is `<top>`, each evidence path under a content root other than `.`, or under a `documentation_paths` entry other than `.`, is removed before the brief; a theme left with no path is read as unread; the report's line (*Exact copy*). **The filter is a program over the held return**: the orchestrator transcribes the scan's return once, with the Write tool, into `<scratch>/<unit id>/scan-<k>.json`; an inline `python3 -I -c` program, given that file and each content root and `documentation_paths` entry as single-quoted arguments (each already in its class), writes the kept return to `<scratch>/<unit id>/scan-<k>.kept.json` and prints each removed path's index, never the orchestrator. The brief's `scanner_returns` takes the kept file. Where `code-scanner`'s handoff already carries a field that excludes paths, use it instead, and record which.
- KD §1, where it says the commit scan is the field's only reader.

- [ ] **Step 1: Edit. Step 2: Traces:**
  - **T-N12:** a docs-beside-code repository whose scan returns a page under the content root. Not recorded, and named in the report.
  - **T-N13:** a content root of `.`. Nothing is filtered.
  - **T-N14:** a profile naming a directory. Ignored.
- [ ] **Step 3: Gates. Step 4: Commit:** `feat(doc-d-g1): documentation_paths' files are navigation candidates, and a scan of the docs repository grounds no page on its documentation`.

### Task 2.5: Pages, rules and sweep, batch 2 [mechanical]

**Files:**
- the `/docs-write` page (placement, *Limits*);
- `docs/commands/docs-profile.md`, `document.md` and `release-notes.md`, and the command files `commands/docs-profile.md` and `commands/document.md`, where they name the field's readers;
- `docs/reference/references.md`;
- BKM's `/docs-write` line (measure; split first where needed);
- BKR where it names the writing agents' third test, and batch 2's BKR:15 sentence (*Exact copy*, *BKR's sentences*).

- [ ] **Step 1: The sweep**, batch 2's three rows, and the probe. **Step 2: Edits; after counts. Step 3: Gates. Step 4: Commit:** `docs(doc-d-g1): batch 2 on the pages and in the rules — navigation files and documentation_paths' second reader`. **Step 5: The mermaid gate**, on that commit.

### Task 2.6: Release, batch 2 [mechanical]

- [ ] **Step 1: Merge; re-derive. Step 2: Version:** `docs-workflows`' next free minor (1.52.0). The CHANGELOG names:
  - the table's rows as Task 2.1 left them;
  - the code forms;
  - MD3's cost: an edit that must restructure a line ends the unit;
  - an internal page's entry only under `internal/`;
  - KD §1's new globs, which widen `/document`'s and `/release-notes`' commit scan to a commit touching such a file (F4-D2);
  - the residual.
- [ ] **Step 3: TF:** delete DOCS-WRITE-DOCPATHS. Delete NO-PLACEMENT-TARGET where Task 2.1 shipped at least one row, with one *Accepted* bullet (*Residuals*' row, naming each dropped row's form). **Where no row shipped**, narrow NO-PLACEMENT-TARGET in place instead, keeping it in TF with Task 2.1's results and Step 4's residual. Then the section's sentence. **To-test:** the design's check 2, its repository one whose row shipped, or, where none did, a profile-named navigation file. **Feature-gaps:** the version. No coupling bullet.
- [ ] **Step 4: Gates. Step 5: Commit:** `release(doc-d-g1): docs-workflows <X> — the to-fix batch 2: a drafted page reaches a navigation file`. Its body carries Task 2.1's table.

### Task 2.7: Close, batch 2 [security-sensitive]

- [ ] **Step 1: Consistency.** Every batch 2 line verbatim. KD's globs equal the shipped rows. **Each shipped row's forms in the verb equal its table cell** (F4-D1's last column), and **`profile` and `nav-config` take all four candidate rows' forms**, whatever Task 2.1 shipped (R9).
- [ ] **Step 2: No regression.** Batch 1's traces. A scaffolded repository, where regenerate applies, has no placement target (DW:172). A `linked_from` page keeps the frontmatter test.
- [ ] **Step 3: Fail-closed.**
  - A navigation file swapped for a link between Phase 2 and Phase 5 gives `link`.
  - A file growing past 256 KiB at the re-check is refused.
  - A `documentation_paths` entry `../x.yml` fails `rel-path`.
- [ ] **Step 4: GIT-G1 audit:** none. **Step 5: The sweep's counts; the full CI list. Step 6: The PR text:**
  - Task 2.1's table and decisions, and that it built no public repository (R10);
  - MD3, both parts;
  - the YAML allowlist, with its continuation lines, which tightens F4-D4 beyond MD3's wording in its spirit (R8, the controller's ruling 3 and its ruling on N4), and Task 2.1's fourth condition taking `nav-added`'s rules;
  - the departure from F4-D3 test 4's "every row's forms together": a dropped row's form stays under `profile` and `nav-config` (R9);
  - F5-D1's departure from TF:274's words;
  - the attribution lines.

### Task 2.8: Verification record, batch 2 [mechanical]

As Task 1.11, at `docs/superpowers/verification/<date>-doc-d-g1-to-fix-batch2.md`, with Task 2.1's 24 rows. Batch 1's traces are re-run. Commit: `docs(doc-d-g1): to-fix batch 2 verification record`.

---

# Batch 3 — the *What's new* page (`feat/doc-d-g1-to-fix-b3`)

*Usable:* `/docs-write` drafts a `release` unit's page from the drafts on the specs default branch, its body their bytes. It writes the page with a program, places its entry with a placement-only brief, and commits it with the unit's move. It passes over, or stops on, a unit with nothing to draft from.

**Re-anchored 2026-12-10** against `main` at `9170806c1`, which holds batches 1 and 2 (`docs-workflows` 1.52.0, `workflows-core` 1.109.19), by the controller's rulings on batch 3's read-only pre-flight (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/b3-preflight-report.md`; the rulings in `b3-amend-brief.md` there, named R-A1 to R-E2 below). The design's sections this batch cites carry a dated line each. What changed here:
- **Citations** (R-A1), each to the pre-flight's current line, its text checked: DW:138 → DW:146, DW:146-149 → unit test 9 (:129) and *Sources* (:162-165), DW:519 and :522 → DW:643 and :646, DW:174 → DW:209, the DW phases (Phase 2 :169-251, its step 3 :188-207 and consent :209; Phase 4 :269-342, step 1 :273; Phase 5 :346-393, *The page's own test* :375; Phase 6 :397-427; Phase 7 :431-439; Phase 8 :443-480; Phase 9 :484-494), FH §6.6 → FH:219, GL §9's fixer sentence GL:188 and last paragraph GL:190, UB §1 :5-24, §2 :26-63, §3.4 :163-215 (§3.5 goes before §4, :216), PH:472 → PH:478, PH:435 → PH:441 (`handoff-to-main.md`:233), PH:692 → PH:708 (`require-on-main.md`:273), DV:156 → DV:158, RAT:759 → RAT:763, BR §5 step 3 → BR:146, BR §8 → BR:178-182 (its `Specs:` line :182), BKM's `/docs-write` line → BKM:20, TF's entry → TF:235 (and TF:233), the feature-gaps DOC-D-G2 heading → :292; the design's BL:68-71 → BL:85-88 and BL:4124 → BL:6003. Every other batch 3 citation was found true where it stood.
- **Counts and versions** (R-A2): `backlog-lines.py --selftest` 260 at the base, 275 after Task 3.1, 283 after Task 3.2 (R-E1's two cases among them); batch 4 to 309, or 298 on F8-D3's stop (amended 2026-12-12, from 305 and 294: batch 3 landed 285, *Global checks*; and again by MD10, from 307 and 296: Task 4.7b's two cases). `docs-workflows` 1.53.0 and `workflows-core` 1.109.20; batch 4's versions are its head note's. *Budgets* re-measured.
- **GIT-G1 edit 4** (R-A3): its *Before* and *After* end "are the two cases that print one", B67's wording; `.claude/rules/workflows-core-handoff.md` joins *Never edited*.
- **The coupling rotation** (R-B1 to R-B5): R22, *Exact copy*'s rotation and Task 3.8 Step 3 replaced by the pre-flight's re-plan, the 1.109.10 bullet into `-history-10.md`; `plugin-updates-coupling-history.md`:10 mended (R-B2); no `CLAUDE.md` edit (R-B3); the two-plugin bullet's gap worded where it lies (R-B5).
- **The BKR move** (R-C1 to R-C3): BKR:22, `/docs-capture`'s invariant, moves into BKM-2 as Task 3.3's first step, so BKR stays under 20,000.
- **Conflicts the pre-flight found** (R-D1 to R-D10): BR §3's `VERSION` moves into Task 3.1; `release-artifact-path` (Task 3.3) and `DOCS_WRITE_ARTIFACT`'s release form (Task 3.4); Phase 4's §8 read exempted and the report's artifact line given a release form (Task 3.5); the scratch directory made at Phase 1 (Task 3.4); the page test after DW's *The page's own test*, and a report line for each release end (Task 3.5); UB §1 and §2 for a release brief (Task 3.5); the sites the sweep missed (Tasks 3.3 to 3.5 and 3.7); Phase 6's *Cancel*, DW:26 and Phase 5 step 4 (Task 3.5); DV:158 to the line's end, BKR:15 in batch 2's ruled form, and the added sweep strings (Task 3.7); TF's sentences (Task 3.8).
- **Design-level** (R-E1, R-E2): `release-page` — and, by this amendment's own finding, `release-drafts` — read their paths as UTF-8 (Tasks 3.1, 3.2); and a scaffold's per-major hub links its versions by hand, a residual with its `Hub:` line (Tasks 3.3, 3.5, 3.8).
- **The amendment's review** (`b3-amend-review.md`, *With fixes*, and the controller's rulings on it, the same day): `DOCS_WRITE_RELEASE_READ` for a `release-drafts` call that gives no answer and a `mkdir` that fails (I1); the `version` class in Task 3.1 (I2); a release unit's bullet in *What permits the unit's move* (I3); the `Hub:` line's condition and words (I4); DW's other who-writes sites (I5); its Minors M1 to M13 and its Nits, each where it names; and R28, an internal `release` unit, drafted fail-closed. The self-test counts stay 275 and 283 (M11 folds two refusals into one case); BKR:15's sentence (M10) and the two-plugin coupling bullet (its Nit) are re-measured in *Budgets*.
- **The amendment's re-review** (`b3-amend-rereview1.md`, and the controller's rulings on it, the same day): `release-drafts`' exit 3 is not actionable at unit test 9 and the body call's own line at Phase 5, never "a unit-level end in a batch" (its concern 3); an exit 3 the run cannot read is `DOCS_WRITE_RELEASE_READ` (N1); the page's failure modes keep `_READ` out of the pass-over bullet (N2); UB:28's sentence after `claims_file`'s (N3); DW:516 and DW:89's words (N4, N10); the sentences that put every version's page under its hub say the public page's (N5); R12 and R28 claim containment only within the `--root` given (N6); and three Nits (N7 to N9). Batch 3 also owns the false sentences the re-review found outside its tasks: DW:573 and DW:610 (Task 3.5), and the `/docs-write` page's :11, :58, :83, :84, :93, :136 and :181 and the route page's :107, :112 and :120 (Task 3.7). No count or size outside the pages moves; the two rewritten page cells measure 197 and 134.

### Task 3.1: `release-drafts` (F6-D2 to F6-D4) [security-sensitive]

**Files:**
- `plugins/docs-workflows/scripts/backlog-lines.py`: the verb, `VERSION`, `DRAFTS_FILE_CAP`, `DRAFTS_TOTAL_CAP`, the docstring's opening sentence and usage lines, its paragraph and caller rule, the self-test.
- `plugins/docs-workflows/references/docs-iteration/backlog-run.md` §3: the `VERSION` bullet, and in the class program's `C` (BR:47) the entry `"version": r"[A-Za-z0-9][A-Za-z0-9._+-]{0,63}"`, which the program's last branch matches whole under `re.ASCII` (*Shared names*; the amendment review's I2) — both moved here from Task 3.3, so that this task's self-test passes at its own commit (the controller's ruling R-D1) and Task 3.4 can hold a title to `VERSION` by the class test, with no copy of the pattern of its own.

**Interfaces** (*Shared names*' table; Tasks 3.4 and 3.5 call these):
- **The read:** each file is read at the commit by object id, `git -C '<specs>' ls-tree` then `cat-file blob`, as `moved` reads a backlog. A file the commit lacks goes in `absent`.
- **Each `--path`** is read as UTF-8 whatever the locale's codec, `os.fsencode(<the argument>).decode("utf-8", "surrogateescape")`, before its class test, and reaches git as that text's UTF-8 bytes; one whose bytes are not strict UTF-8 fails `ARTIFACT_PATH`'s release form, exit 2 (F6-D4; R12; the controller's ruling R-E1, carried to this verb).
- **The outline** is RNT §1's three levels (R14), and a fence follows F6-D4's rule.
- **The body** is F6-D3's bytes, in evidence-file order then file order. It is written by `O_CREAT|O_EXCL`, and its sha256 is printed.
- **Exit 3** for `outline` and `file` (R13): at unit test 9 the unit is then not actionable — a `<unit-id>` run stops with `DOCS_WRITE_RELEASE_SHAPE`, and `--next` and `--batch` pass the unit over with the same words as its reason — and at Phase 5 any exit but 0 from the body call is a unit-level end with the body call's own line (the amendment re-review's concern 3).

- [ ] **Step 1: The failing cases** (15 new):
  - `release_drafts_listing`: two files list the union of their versions by first appearance in path order, with `absent` and `outside_class`.
  - `release_drafts_title_index`: `--title 1.2` over `1.1` and `1.2` gives `title_index` 2 (1-based), with that entry's `files`, `lacking`, `sections` and `keys_twice`, equal to what `--version-index 2 --out` then prints, and nothing written; `major` is `"1"`, and `"2"` for `v2`, `"2026"` for `2026.12`, `null` for `beta`; an absent title gives `title_index` `null`.
  - `release_drafts_unreleased_set_aside`: `# Unreleased` is in no list, and `--title Unreleased` gives `null`; line 1's `# Release notes — K-1 slug` is the title line, set aside (R14).
  - `release_drafts_heading_class` (RF3): `# v1.24.0` and `# 1.24.0 ` are in; `# 1.24.0 — 2026-12-01` is counted. BL's `VERSION` pattern equals both the `VERSION` bullet and the class program's `version` entry, each read from `backlog-run.md` itself — the two this task adds there (I2). *(Amended 2026-12-12, N-I, R14's note: an indented heading, a tab after the `#` and a closing `#` run are in too, each read with its drafts; ` ## Fixes` and `## Fixes ##` are the Fixes section; `#2.0` stays a draft's text.)*
  - `release_drafts_body_sections`: RNT's section order, each section only where filled.
  - `release_drafts_scope_and_superseded`: no scope comment in either form; a superseded note removed from its marker — a `<!-- superseded by` line, which RN:761 puts directly above the note's own scope comment, or a comment running from it to the line holding `-->` — up to the scope comment after its own, a scope comment being its own only across blank lines from the marker's last line, or to the next marker line, or the next `##` or `#` heading (F6-D3, as amended by the controller's ruling on Task 3.1's re-review); the note's text is on no page.
  - `release_drafts_legacy_kept`: a legacy draft with no scope line is kept as the section holds it.
  - `release_drafts_keys_twice`: one key's scope comment twice under the version keeps both, and `keys_twice` names it.
  - `release_drafts_bytes_exact`: a non-ASCII character, a fenced block holding a `#` line, and CRLF all survive byte for byte; `sha256` is the body's.
  - `release_drafts_outline_refused`: a `## Notes` under a version, text before the first version, and a `####` under a section each give exit 3 with line and reason.
  - `release_drafts_file_refused`: a file over 1 MiB, one not UTF-8, and a symbolic link's blob each give exit 3 `file`.
  - `release_drafts_absent`: a path the commit lacks is in `absent`, never refused.
  - `release_drafts_out_exclusive`: an existing `--out` is exit 2, nothing written.
  - `release_drafts_rnt_pinned`: RNT §1's outline paragraph and its scope-comment example, read from the reference, hold the verb's levels and both comment openings.
  - **New** `release_drafts_argv_utf8` (R-E1): a drafts file under a folder named in a non-ASCII script, its `--path` given as the text a process whose locale codec is not UTF-8 holds for those bytes (in the self-test, the surrogate-escaped form `os.fsdecode` gives under an ASCII codec), is read at the commit and printed in `files` as its UTF-8 text; a `--path` whose bytes are not strict UTF-8 is exit 2, nothing printed on stdout.

  `moved_records_caps_pinned` gains `DRAFTS_FILE_CAP` (R5), and Task 3.1's fix round `DRAFTS_TOTAL_CAP`. Run: FAIL.
- [ ] **Step 2: Implement. Run:** `selftest: 275 passed`. **Step 3: Gates. Step 4: Commit:** `feat(doc-d-g1): backlog-lines.py release-drafts reads a version's drafts in release-notes' outline and writes their bytes`.

### Task 3.2: `release-page` (F6-D5 step 5, R12) [security-sensitive]

**Files:** `plugins/docs-workflows/scripts/backlog-lines.py`: the verb, the docstring's opening sentence and usage lines, its paragraph and caller rule, the self-test.

**Interfaces:**
- **What it writes** is F6-D5 step 5's page, in that order:
  - the frontmatter (*Exact copy*, F6), each value by UB §3.3 step 2's rule;
  - `<!-- docs-visibility: internal -->` on an internal unit;
  - the marker read from EC §3;
  - the body file's bytes.
- **Its arguments, read as UTF-8**: each `--path`, and every other argument it writes into the page, by `os.fsencode(<the argument>).decode("utf-8", "surrogateescape")`, before its class test (R12; the controller's ruling R-E1).
- **The convention read** looks at the tracked Markdown pages (`git ls-files -z`) in the page's directory, or, where it holds none, the nearest directory above within `--root`, at most 200 pages, each only to its frontmatter's close within its first 256 lines (R12). It looks for a top-level `published:` line, and a top-level `meta:` block holding `content-type:`.
- **Containment and directories** as R12 says: no link segment, the deepest existing parent inside `<top>/<root>`, each missing directory made one segment at a time and printed in `created_dirs`, the page opened `O_CREAT|O_EXCL|O_NOFOLLOW`.
- **`--order --major <digits>`** writes `order: <1000000 − (minor × 1000 + patch)>` by F6-D5's rule, only where the page's parent, relative to `--root`, is exactly `whats-new/v<digits>`; otherwise it refuses `order`.
- **Its refusals:** `exists`; `hash`, the body's sha256 not `--sha256`; `marker`, EC giving none; `unit`, `--id` not one entry, or the surface it names not one `release` surface (Task 3.2's review, I1); `version`, `--version` not the unit's surface title as the backlog holds it; `place`, containment failing; `order`; `encoding`, a value it would write into the page not strict UTF-8 (R-E1; M6). For an internal unit, a page outside `<root>/internal/` is `place` too (R12). Each writes nothing, no directory included.

- [ ] **Step 1: The failing cases** (8 new):
  - `release_page_frontmatter`: every key in order, `evidence` one entry per `--path` with `ref` the commit.
  - `release_page_conventions`: a sibling with `published:` and `meta: content-type:` gives both; none gives neither; a sibling one directory up gives both.
  - `release_page_order`: under `whats-new/v1/`, `1.24.3` gives 975997, and `1.1000.1` caps at 999 (1000000 − 999001 = 999); under `whats-new/v2/`, `2.0.0-rc.1` and `v2` each give 1000000; `--order --major 1` for a page under `whats-new/v2/`, or under `guides/`, gives exit 3 `order`; without `--order` there is none.
  - `release_page_internal_and_marker`: an internal unit's line, then the marker, then the body.
  - `release_page_hash_refused`: a body hash that differs, a `--version` that is not the unit's surface title, EC with no marker in BR §10.1's words — `EC_PATH` pointed by `_with` at a fixture evidence-contract reference that gives none — and an `--id` that is no one entry, each give exit 3 (`hash`, `version`, `marker`, `unit`), and no file; the last two folded in by the amendment review's M11, so the count does not move (the re-review's N7).
  - `release_page_exclusive`: an existing page gives exit 3 `exists`; a page path through a symbolic-link directory gives `place`, and so does an internal unit's page under `whats-new/v1/` (R12, the internal `release` unit, R28); a missing `whats-new/v3/` is made and printed in `created_dirs`.
  - `release_page_yaml_quoting`: `--version 1.0` writes `title: "1.0"`; a version holding `+` is quoted.
  - **New** `release_page_argv_utf8` (R-E1): a `--path` under a folder named in a non-ASCII script, given as `release_drafts_argv_utf8` gives it, is written into `evidence:` as its UTF-8 text; a `--path` whose bytes are not strict UTF-8 gives exit 3 `encoding`, and no file and no directory.

  Run: FAIL.
- [ ] **Step 2: Implement. Run:** `selftest: 283 passed`. **Step 3: Gates. Step 4: Commit:** `feat(doc-d-g1): backlog-lines.py release-page writes a release page whose body is its drafts' bytes`.

### Task 3.3: The release unit's references — BR, RNT, `docs-auditor`, `ia-planner`, CM, ST, FG (F6-D1, F6-D2, F6-D7, F6-D8) [security-sensitive]

**Files:**
- **First, the BKR move** (*Budgets*, *The BKR move*; *Exact copy*, *The BKR move*; the controller's rulings R-C1 and R-C2): BKR:22 into `.claude/rules/docs-workflows-backlog-map-2.md` under `## Invariants`, and the pointers in BKM-2, BKR:11, BKR:17, BKM:11 and `.claude/rules/docs-workflows.md`:13. It comes first because this task is BKR's first editor in batch 3, before its BKR:19 edits.
- **BR** §3 (:35-62):
  - `ARTIFACT_PATH` (:35) admits a last segment `release-notes.md` only for a unit whose surface is of kind `release`, its words no longer "the one specs document this run reads";
  - the class program (:46-62) gains `release-artifact-path`, `ARTIFACT_PATH`'s release form (*Shared names*; the controller's ruling R-D2): the folder rule of `artifact-path` (:59), `release-notes.md` in `ard.md`'s place, its test written beside that one's;
  - `VERSION` and its `version` class are already there (Task 3.1).
- **BR** §5 step 3 (:146): its refusals cover both kinds, an entry of a `release` unit held to `release-artifact-path`.
- **BR** §8 (:178-182; *Exact copy*, F6): it resolves the commit and names a working-tree-only copy for both kinds, holding both `Specs:` forms (the amendment review's M5); a `release-notes.md`'s content is read by `release-drafts` alone, never by `git show` into the orchestrator.
- **RNT** §1: it names `/docs-write` among the readers of the outline and of both comment openings, so a change to either is a change to `release-drafts`. **It keeps the anchors `release_drafts_rnt_pinned` reads** — the outline paragraph and the scope-comment example, as Task 3.1 pinned them (the controller's ruling R-D1); the edit adds a sentence and changes none of them.
- **`agents/docs-auditor.md`** step 5 (:72), and `references/handoff/docs-auditor.md`: a `release` surface's `title` is its version heading's text exactly.
- **`agents/ia-planner.md`**:48 (both its sentence and its quote of CM), CM:33, ST:73, ST §3.10's per-major page (:317-334) and its hub (:312) (*Exact copy*, F6) — the per-major page saying its links are added by hand (the controller's ruling R-E2).
- **FG**:46 (*Exact copy*, F6; the controller's ruling R-D7).
- **BKR:19** (*Exact copy*, F6, its four edits) and **RAT:763** (*Exact copy*, F6, whole). They are the invariant on what a backlog run may read from the specs repository, so they ride with the references that change it.

- [ ] **Step 1: The BKR move.** Measure BKR, BKM-2, BKM and `.claude/rules/docs-workflows.md` before; make the move and its pointers; measure after — BKR 16,461, BKM-2 13,878, BKM 12,976, `docs-workflows.md` 19,674 at `9170806c1` (*Budgets*). Count the sweep's BKR-move row: `the bullet on its capture below` 1 → 0, `the backlog runs' invariants` 1 → 0, `the backlog's invariants are there.` 1 → 0. Read `CLAUDE.md`:99: it names the three files and no line range, so it takes no edit (R-C3). Run `python3 scripts/validate-catalog.py`: `0 error(s), 0 warning(s)`.
- [ ] **Step 2: The rest of the edits; measure BKR** (+283 for BKR:19, to 16,744). Count `the one specs document` at BR:35 (1 → 0 in BR).
- [ ] **Step 3: Traces:**
  - **T-W1:** `docs-auditor`'s handoff on a drafts file holding `# 1.24.0` gives a surface titled `1.24.0`.
  - **T-W2:** `$SPECS_PATH` unset refuses the unit (BR §5 step 3).
  - **T-W21:** the class program: `specifications/PRD-1/release-notes.md` passes `release-artifact-path` and fails `artifact-path`; `specifications/PRD-1/ard.md` the reverse; `specifications/x/../release-notes.md` fails both.
- [ ] **Step 4: Gates. Step 5: Commit:** `feat(doc-d-g1): a release unit's drafts are a backlog run's second kind of specs document; a release surface is titled by its version`. The commit message names the BKR move.

### Task 3.4: `/docs-write` Phase 1 takes a `release` unit (F6-D1, F6-D2, F6-D5 step 1) [security-sensitive]

**Files:** `commands/docs-write.md`:
- *Classes and tests* (:24), `VERSION` and `ARTIFACT_PATH`'s release form among BR §3's classes (*Exact copy*, F6; the amendment review's I5);
- unit test 4 (:100), with `DOCS_WRITE_RELEASE_UNIT` removed;
- the candidates (:146), "surface kind not `release`" removed;
- unit test 9 (:129) and *Sources* (:162-165), for a release unit, in this order:
  1. the title's `VERSION` test, by `backlog-run.md` §3's class test, `version` (I2), `DOCS_WRITE_RELEASE_VERSION`;
  2. **`<scratch>/<unit id>/`, made by batch 2's route** (R11; the controller's ruling R-D4): where the run has not made the scratch directory, unit test 7's route (:125) — `test -d` on the session's scratchpad, `command mktemp -d -t dw-docs-write-XXXXXX`, `backlog-run.md` §3's scratch test, each failure `DOCS_WRITE_SCRATCH`, a stop — then `command mkdir -p -- '<scratch>/<unit id>'`, as Phase 4 step 3 makes it (:296), a `mkdir` that fails being item 4's `DOCS_WRITE_RELEASE_READ`;
  3. `release-drafts --title` at the held commit, `<default-ref>` resolved once and held for every later phase — where it does not resolve to a commit, `DOCS_WRITE_ARTIFACT`, a stop, as BR §8 says — a `default_ref` the start JSON did not give being BR §5 step 3's refusal, a pass-over (amended 2026-12-11, Task 3.4's re-review) (the amendment review's M4) — its standard output redirected to `<scratch>/<unit id>/release-title.json`;
  4. **its exit first** (the amendment review's I1): exit 3, its print one JSON object holding `refused` as `outline` or `file` with that form's fields, is `DOCS_WRITE_RELEASE_SHAPE` in that form — the unit not actionable, so a `<unit-id>` run stops with it, and `--next` and `--batch` pass the unit over with the same words (concern 3). A `mkdir` that failed, any exit but 0 or 3, an exit 3 whose print is not that object (the re-review's N1), and an exit 0 whose print is not one JSON object holding `title_index`, each stop with `DOCS_WRITE_RELEASE_READ` under every selector, never a pass-over, so a read that could not run never lets `--next` or `--batch` choose past the unit; then take the stop route. Only an exit 0 print holding `title_index` is read, and that file is what Phase 5 compares with (R11);
  5. each absent file tested in the working tree, for BR §8's release `Specs:` line, which DW prints and does not restate (M5);
  6. `title_index` `null` (its print then as R11 gives it): not actionable, with the pass-over reason or `DOCS_WRITE_RELEASE_SOURCE`, each file named from `absent` or `lacking`.

  (Items 5 and 6 amended 2026-12-11. By Task 3.4's review, I1, item 6 runs before item 5, which is made only for a unit that passed item 6, so no `Specs:` line names a page the run will not draft. By its M4 and carry 1, item 6 also takes a `title_index` whose every section counts 0, each file holding the version then named from `files`, and a unit with no artifact entry, as *Exact copy*'s amended `DOCS_WRITE_RELEASE_SOURCE` says.)
- `DOCS_WRITE_ARTIFACT` (:164), its release form and its lead-in (*Exact copy*, F6; the controller's ruling R-D2; M4), so that an entry of a `release` unit is held to `release-artifact-path`, and **an entry of a `release` unit that `backlog-run.md` §5 step 2 sorts as a code entry refuses the unit with that release form** (the amendment review's M3) — so no clone is resolved for one, read or pulled;
- `DOCS_WRITE_RELEASE_READ` (*Exact copy*, F6; I1);
- the consent's release clause (*Exact copy*), its files, lacking files, section counts and twice-drafted keys from that print;
- the invariants (:643, :646).

**Interfaces:** consumes Task 3.1 (`release-drafts` and the `version` class) and Task 3.3's `release-artifact-path`. Produces `<k>`, `major`, the held commit, `<scratch>/<unit id>/` and the held `--title` print for Task 3.5.

**Between this task and Task 3.5** a `release` unit that passes Phase 1 would go on through Phases 2 to 9 as any unit, drafted by `doc-writer` and reviewed: no release ships that state, since Task 3.5 lands in the same batch before its release task, so the task's reviewer does not raise it (the amendment review's Nit).

- [ ] **Step 1: Edit. Count** `the one specs document` at DW:164 (1 → 0 in DW) and `DOCS_WRITE_RELEASE_UNIT` in DW (1 → 0). **Step 2: Traces:**
  - **T-W3:** one of two draft files only the working tree holds. Drafted from the other; the consent and BR §8's release `Specs:` line name the absent one.
  - **T-W4:** both absent. `--next` passes the unit over; `<unit-id>` stops with `DOCS_WRITE_RELEASE_SOURCE`.
  - **T-W5:** a unit titled `1.2` whose held files hold `1.1` and `1.2`, and `1.1` alone. Drafted from the first, the second named as lacking `1.2`.
  - **T-W6:** the title `Release 1.2`. `DOCS_WRITE_RELEASE_VERSION`, the title never printed.
  - **T-W7 (RF3):** a draft with `## 1.24.0` before any `#` heading gives `DOCS_WRITE_RELEASE_SHAPE`.
  - **T-W8:** `--batch 3` holding a `release` unit, and `--next` choosing one.
  - **T-W22:** a run whose first scratch use is a release unit's test 9: the scratch directory and `<unit id>/` are made there, the `--title` print held in `release-title.json`; a `mktemp` that fails stops with `DOCS_WRITE_SCRATCH`, and a `mkdir` of `<unit id>/` that fails with `DOCS_WRITE_RELEASE_READ`.
  - **T-W23:** a release unit's evidence entry naming `specifications/x/ard.md`: `DOCS_WRITE_ARTIFACT` in its release form; and one naming a code repository's file, which §5 step 2 sorts as a code entry: the same line, no clone resolved.
  - **T-W26:** a `--next` run whose `release-drafts --title` call exits 2 — a throwaway specs repository whose `objects/` directory the trace makes unreadable after item 3 resolved the default ref and before the call (the review's "`--specs` naming no repository" cannot be met once *Sources* step 3 has admitted `$SPECS_PATH`): `DOCS_WRITE_RELEASE_READ`, `backlog-lines.py release-drafts exited 2` (since 2026-12-11, Task 3.4's review, M5: `the backlog-lines.py release-drafts call exited 2`), and no candidate passed over for it or taken after it (I1).
  - **T-W28** (added 2026-12-11, carry 1, from Task 3.1's review): a version whose only draft is superseded, so its sections all count 0 in the `--title` print. `--next` passes the unit over and `<unit-id>` stops, each with `DOCS_WRITE_RELEASE_SOURCE`'s words, the file named as holding the version with no draft under it.
  - **T-W29** (added 2026-12-11, Task 3.4's review, I2): a relative `$SPECS_PATH` naming the specs checkout from the session's directory. *Sources* step 3's `abs-path` test refuses the unit with `DOCS_WRITE_ARTIFACT`'s `$SPECS_PATH is not an absolute path` alternative: `--next` passes it over, `<unit-id>` stops, and no `release-drafts` call is made.
- [ ] **Step 3: Gates. Step 4: Commit:** `feat(doc-d-g1): /docs-write takes a release unit, its version resolved against its drafts' headings on the specs default branch`.

### Task 3.5: The release path, Phases 2 and 4 to 9 (F6-D5, F6-D6) [security-sensitive]

**Files:**
- `commands/docs-write.md`, each phase as F6-D5 says:
  - **Phase 2** (:169-251): `doc-location-finder`'s summary names a *What's new* page under `whats-new/v<major>/`, `<major>` the held `major`, only where `major` is not `null`, the unit is public, and, tried for each content root `<root>` of the run (the amendment review's M13), `<top>/<root>/whats-new/v<major>` is a directory and no link (`test -d`, `test -L`) — MD5's *where the repository has that section*, named for each root that has it. For an internal unit the summary names none, and the page goes under `<content root>/internal/` by the page-path test (R28).
  - **Phase 4** (:269-342): no scan; and **step 1 (:273) makes no `backlog-run.md` §8 read** of a `release` unit's drafts files, which `release-drafts` reads (the controller's ruling R-D3).
  - **Phase 5** (:346-393):
    - reuse `<scratch>/<unit id>/`, which Phase 1 made (Task 3.4);
    - run `release-drafts --version-index <k> --out '<scratch>/<unit id>/release-body.md'`, holding `sha256`; compare its `files`, `lacking`, `sections` and `keys_twice` with the held `--title` print, any difference, or an exit other than 0, a unit-level end with its line (*Exact copy*, F6; R11);
    - run `release-page` with `--root`, `--page` the page path relative to `<top>` (R12; M12), and `--path` the set the body call printed as `files`; add `--order --major <major>` only where regenerate applies, `major` is not `null`, and the page's directory is `<root>/whats-new/v<major>`, which existed before this phase (R12). Where it did not exist, no `--order` is passed, and `created_dirs` joins the report. Its exit 3, by its `refused` word, and any other exit or output, each a unit-level end with its line (*Exact copy*, F6);
    - the release brief's `doc-writer` dispatch, only where a placement target exists;
    - then, at each of the release tests' sites, *The page's own test* (:375) first, then the page test (R12), then each target's test (F6-D5 step 7; the controller's ruling R-D5);
    - step 4 (:393), its release-brief form of `DONE` (*Exact copy*, F6; R-D8).
  - **Phase 6** (:397-427): the question (*Exact copy*), with no `doc-fixer`; its *Cancel* is *Units and their ends*' *Cancel* after Phase 3 (R-D8).
  - **Phase 7** (:431-439): a content failure is a unit-level end with no fixer.
  - **Phase 8** (:443-480): no review; the report's line; the gate ledger printed; and *What permits the unit's move* (:472-478) gains the release unit's bullet (*Exact copy*, F6; the amendment review's I3), so the invariant at :652, which this task re-reads, stays true unedited.
  - **Phase 9** (:484-494): the page test, after step 1's test, before `unit:`, then as any page.
  - **Phase 11**, the report: the per-unit artifact line's release form (:542; R-D3); the release lines of *Exact copy*, F6, in the *Units* section; and the `Hub:` line, only where `<page dir>/index.md` is a regular file and no link once the unit has committed (the controller's ruling R-E2; the amendment review's I4).
  - *Units and their ends* (:26), the release ends among the unit-level ends (R-D8); the model routing's reason (:73, :78; R-D7); the consent's batch sentence (:209) and the `description` (:3); and, by the amendment review's I5, the opening paragraph's gates (:14), the dispatches' models (:89), the report's classification line (:516) and the feedback brief's `Review verdict:` (:596); and, by the re-review's out-of-scope sites, which batch 3 owns, the report's *Next step* (:573) and Phase 13's follow-ups (:610), which send no release unit to `/docs-verify`, which refuses it (F6-D7), and say to verify its page by hand in DV:158's words (*Exact copy*, F6).
- The D17 and D20 sentence in AUD:97, `commands/docs-init.md`:57 and `commands/docs-brand.md`:55, and FH:219's verdict line (*Exact copy*, F6): executed prose, so here rather than in the pages task.
- `references/docs-iteration/unit-brief.md` (the controller's ruling R-D6):
  - §2's opening paragraph (:28), which says each brief's `doc-writer` and `doc-reviewer` dispatches both name it: a release unit's sentence (*Exact copy*, F6; the amendment review's M8);
  - §1 (:5-24) defines **a release brief** as it defines an apply brief at :24: a brief that carries `release_page: true` as a top-level field of its own, besides `brief_kind: unit`, `/docs-workflows:docs-write`'s for a `release` unit; where `release_page` is met only inside another field's value, the brief is no release brief. §1's `doc-writer` entries name §3.5 under a release brief;
  - §2 (:26-63): `release_page: true` among the fields; and `write_targets` (:40), `page_path` (:48), `evidence` (:50) and `artifacts` (:52) each say that under a release brief §3.5 gives the field, so that none of their bullets is false under one;
  - a new §3.5, *`doc-writer` under a release brief*, before §4 (:216): `write_targets` are the placement targets alone; `page_path` is the page `release-page` wrote, a file that exists and is no write target; `artifacts` and `evidence` are `[]`, since no draft passes through the orchestrator and the writer grounds no claim; add only the page's entry to each target, as §3.3 step 2 says; write nothing else.
  - BKR:16, the rule on `unit-brief.md` §1, is re-read in the same change, as it says; where §3.5 holds a paragraph saying how a section §1 does not name reads under a release brief, BKR:16's list of such paragraphs takes it, and BKR is measured.
- `references/gate-ledger.md` §9: `build_check`'s fixer sentence (GL:188) gains the release page's exception; its last paragraph (GL:190) says the ledger is printed in the report where no `doc-reviewer` runs.

**Interfaces:** consumes Tasks 2.3, 3.2 and 3.4.

- [ ] **Step 1: Edit. Count** `gated by an Opus review` in DW (2, each extended), `Opus write and one Opus review` (1, extended), `each unit's verdict` (1, extended), `save \`/docs-write\`'s release page` (0 → 3), and I5's and M8's strings (*The sweep*, batch 3's who-writes row), each extended. Measure DW:3 with `validate-catalog.py`'s `frontmatter_description`: 598.
- [ ] **Step 2: Traces:**
  - **T-W9:** a unit whose version two PRD folders' drafts hold, one with a superseded draft and one with a legacy draft. The page holds both folders' drafts in RNT's order, no scope comment and no superseded draft; the page test passes; the commit message holds no version; the report's artifact line reads each file as read by `release-drafts` at the held commit.
    *(Amended 2026-12-11, Task 3.5's fix round 1, on its review's Minor 3: "the commit message holds no version" reads as its subject holds no version and its message no draft text; its `Page:` line names the page path, held to `PAGE_PATH`, which holds the version's digits where the page is named after it — FH §6.3 writes that line into every commit, and FH:180's rule, that no other value read from the backlog enters the message, stands.)*
  - **T-W10:** a non-ASCII character and a fenced `#` line, byte for byte on the page.
  - **T-W11:** two release units in one batch. Two body files, no collision.
  - **T-W12:** a sibling page carrying `published:` and `meta.content-type`. The page carries both.
  - **T-W13:** a non-scaffolded repository with `SUMMARY.md`. The entry is placed by the release brief.
  - **T-W14:** a `doc-writer` that changes a byte of the page. The unit ends, with the release page test's line.
  - **T-W15:** a style violation. No fixer, and the question; its *Cancel* runs §6.4, then the stop route.
  - **T-W16:** a draft with a broken relative link. The build fails and the unit ends with no fixer.
  - **T-W17:** a scaffolded repository. `order:` is written, no placement target, regenerate lists the page after `maintenance.md`, and the report prints the `Hub:` line for `whats-new/v1/index.md`, which the scaffold wrote.
  - **T-W20:** a scaffolded repository with no `whats-new/v2/` for version `2.0.0`. No `--order`; the page goes where its target says, any missing directory made and reported; no `Hub:` line, since no `<page dir>/index.md` stands there (I4).
  - **T-W27:** an internal `release` unit, in a repository with an internal build and a public `whats-new/v1/`: the summary names no *What's new* section, the page lies under `<content root>/internal/`, no `--order` is passed, the page carries `<!-- docs-visibility: internal -->`, and no `Hub:` line prints; a page path for it under `whats-new/v1/` fails the page-path test, and, passed to `release-page` directly, its `place` (R28).
  - **T-W24:** a `doc-writer` that leaves a symbolic link, then in a second run a FIFO, at the page's path. *The page's own test* ends the unit with its own line; the page test never reads the page.
  - **T-W25:** the body file changed between Phase 5's two calls (simulated by a held file): `release-page` refuses `hash`, its line printed, nothing written.
- [ ] **Step 3: Gates. Step 4: Commit:** `feat(doc-d-g1): /docs-write drafts a release page by program, places it by a placement-only brief, and reviews nothing a person did not write`.

### Task 3.6: The GIT-G1 edits and the family map [security-sensitive]

**Files:**
- `plugins/workflows-core/references/phase-handoff.md` (edits 1 and 4, PH:478 and PH:441);
- `plugins/docs-workflows/commands/release-notes.md` (edits 2 and 3, RN:791 and RN:786);
- `plugins/workflows-core/reference-parts/phase-handoff/handoff-to-main.md` (generated; edit 4's row at :233);
- `plugins/workflows-core/docs/family-map.md`:169 (*Exact copy*).

- [ ] **Step 1: Re-derive each edit's *Before*** against the tree, by `command grep -F` on its quoted text: each exact once. Edit 4's is the re-anchored one (*Exact copy*; the controller's ruling R-A3). Any that has moved since 2026-12-10 goes to the controller before an edit.
- [ ] **Step 2: Edits 1 to 4** (*Exact copy*), then `python3 scripts/reference-parts.py generate`. `git diff --stat` shows `handoff-to-main.md` changed and no other generated file.
- [ ] **Step 3: Counts**, in PH alone (*The sweep*, batch 3's readers row): `the two readers` 0; `the three readers` 1; `/docs-workflows:docs-write` 3 (1 at `9170806c1`, PH:708); in `handoff-to-main.md` 1, and in `require-on-main.md` 1, unchanged. The register's other rows are unchanged (`git diff -U0` shows two hunks in PH).
- [ ] **Step 4: Trace T-W18:** RN's decline line printed with the new reader.
- [ ] **Step 5: Gates. Step 6: Commit:** `docs(doc-d-g1): GIT-G1 — /docs-write reads release-notes.md from the default branch (edits 1 and 2 approved by name; 3 and 4 truth edits)`. **Step 7: The mermaid gate**, on that commit (the family map).

### Task 3.7: Pages, rules and sweep, batch 3 [mechanical]

**Files:**
- the `/docs-write` page (a release unit; :9, :36, the diagram's `p4` (:55), `p5` (:57) and `p8` (:61), :82, :86, :105 and :187 (the amendment review's M2), and its failure modes at :128, `DOCS_WRITE_RELEASE_UNIT` out and three new refusals in — `DOCS_WRITE_RELEASE_SOURCE`, `_VERSION` and `_SHAPE` — and `DOCS_WRITE_RELEASE_READ` (I1) in a bullet of its own after :134's, saying it stops `--next` and `--batch` too, as does `DOCS_WRITE_ARTIFACT` where the specs default branch's commit cannot be resolved at a release unit's test 9 (amended 2026-12-11, Task 3.4's re-review: a `default_ref` the start JSON did not give is BR §5 step 3's refusal, a pass-over) (the re-review's N2); and, by the re-review's out-of-scope sites, which batch 3 owns, :11, :58 (`p6`), :83, :84, :93, :136 and :181 (*Exact copy*, F6), the `/docs-verify` and `/docs-capture` pages (their reworded stops), and `docs/docs-workflow.md` (:101, :105, :107, :112, :120 (the re-review's out-of-scope sites), :128 (M2), its *What's new* step and step 4, plus a sentence that an older scaffold's per-major page keeps its paste text until edited by hand, and that each version's link on its major's page is added by hand);
- `docs/commands/release-notes.md`:78, `docs/reference/docs-evidence.md`:41 and `docs/reference/docs-coverage-model.md`:19 (*Exact copy*, F6; the controller's ruling R-D7);
- `commands/docs-verify.md`:158, to the line's end (R-D9), and `commands/docs-capture.md`:126 (*Exact copy*);
- *The sweep*'s batch 3 row on who writes and reviews a drafted page (*Exact copy*, F6), its rules and pages: BKR:20, the `/docs-write` page's diagram nodes and prose, and `docs/docs-workflow.md` and the `/docs-write` page where they name the review verdicts (Task 3.5 makes the row's command and reference edits);
- batch 3's BKR:15 sentence (*Exact copy*, *BKR's sentences*; R-D9);
- `.claude/rules/release-notes.md`:35 (*Exact copy*, F6);
- BKM's `/docs-write` line (BKM:20);
- the dated lines under P's third question, P-D14 and P-D5 (P:71, P:74).

- [ ] **Step 1: The sweep**, batch 3's six rows, and the probe; each count before, over refinement 4's scope. **Step 2: Edits; after counts** — among them `pasted by hand` 2 → 0, `pasted in by hand` 1 → 0, `the one specs document` 4 → 0 (with Tasks 3.3 and 3.4), `The only specs document` 1 → 0, `A "What's new" page per major version` 1 → 0, `DOCS_WRITE_RELEASE_UNIT` 2 → 0 outside history (with Task 3.4), `` `/docs-audit` and `/ready` included `` 1 → 0; **sizes**: BKR 16,744 → 17,289 (+87, +458), `.claude/rules/release-notes.md` 11,724 → 12,029, BKM 12,976 → measured with its line. **Step 3: Traces T-W19:** `/docs-verify` and `/docs-capture` stop on a `release` unit with the reworded lines. **Step 4: Gates. Step 5: Commit:** `docs(doc-d-g1): batch 3 on the pages and in the rules — a version's What's new page is drafted`. **Step 6: The mermaid gate**, on that commit (the `/docs-write` page's diagram).

### Task 3.8: Release, batch 3 [mechanical]

- [ ] **Step 1: Merge; re-derive** every count, size and version, and every GIT-G1 edit.
- [ ] **Step 2: Versions:** `docs-workflows`' next free minor (1.53.0 at `9170806c1`), and `workflows-core`'s next free patch (1.109.20). The CHANGELOG names:
  - a release unit drafted;
  - MD4, MD5 and MD6;
  - the N6 ruling's stop;
  - the narrower frontmatter's cost;
  - the marker shown until a hand verification (F6-D7);
  - the hub's link added by hand, in *Known limits* (R-E2);
  - RELEASE-PAGE-STALE.

  `workflows-core`'s names the GIT-G1 edits and the family map.
- [ ] **Step 3: The coupling rotation, then the two bullets** (*Exact copy*, *The coupling rotation*, edits 1 to 8, `<date>` the landing date; the controller's rulings R-B1 to R-B5). Measure: the coupling file 19,480 → 17,956 after edits 1, 4 and 5, → 18,938 with the two bullets; `-history-10.md` 8,390 → 10,386; `plugin-updates-coupling-history.md` 19,957 → 19,958; `plugin-updates.md` 4,374 → 4,376; `CLAUDE.md` 35,969, no edit (R-B3). Edit 3's figure, the coupling file with both bullets and the 1.109.10 bullet kept (20,462 at `9170806c1`), is re-measured with the bullets as written. `validate-catalog` still prints 0 warnings.
- [ ] **Step 4: TF:** delete WHATSNEW-WRITE (TF:235); TF:233's sentence (*Exact copy*, *The to-fix …*; R-D10); add RELEASE-PAGE-STALE; WHATSNEW-WRITE's residual to *Accepted* (the design's *Residuals*, its hub row; R-E2); batch 3's sentence, its clause on *Accepted* kept. **To-test:** the design's check 3. **Feature-gaps:** the version, and DOC-D-G2's RELEASE-PAGE-STALE note (:292).
- [ ] **Step 5: Gates. Step 6: Commit:** `release(doc-d-g1): docs-workflows <X>, workflows-core <Y> — the to-fix batch 3: a version's What's new page drafted from its drafts`.

  *(Amended 2026-12-11, Task 3.8, as it landed.)* **Versions:** `docs-workflows` 1.53.0, as planned, and `workflows-core` **1.109.21**, not 1.109.20, which B77 (#267) took on `main` before this batch merged it at `1f65a02bb`; every `1.109.20` of batch 3 in *Exact copy*'s *Coupling* and *The coupling rotation*'s edit 3 reads 1.109.21, and the two bullets go after B77's 1.109.20 bullet, the coupling file's newest `workflows-core` bullet. **The rotation, re-measured** from the coupling file's 19,831 after that merge: 18,307 after edits 1, 4 and 5; 19,638 with the two bullets, so the 1.109.11 bullet stays; edit 3's figure, with the 1.109.10 bullet kept, 21,162 (19,607 and 21,131 as the bullets first landed, before fix round 1's nit lengthened the machine bullet by 31); `-history-10.md` 8,390 → 10,386; `plugin-updates-coupling-history.md` 19,957 → 19,958; `plugin-updates.md` 4,374 → 4,376; `CLAUDE.md` 35,969, no edit. **The machine bullet**, a truth edit: its `naming a hand edit as the remedy` held for a title outside the release-version class, whose `DOCS_WRITE_RELEASE_VERSION` names one, and not for a title in the class naming no draft heading, whose `DOCS_WRITE_RELEASE_SOURCE` names none; it now reads `passes the unit over or stops on it — naming a hand edit to the title as the remedy where the title is outside the class, and nothing to draft from where it names no heading`, and adds the case Task 3.7's fix round made: `An older /docs-audit can also mint a release surface for # Unreleased, whose unit /docs-write 1.53.0 refuses, by its title or as naming no draft heading, and which a 1.53.0 --refresh drops again, marking that unit [surface-removed].` (the words `refuses, by its title or as naming no draft heading` are Task 3.8's fix round 1's, on its review's nit: an older auditor's in-class title for that surface names no draft heading) **RELEASE-PAGE-STALE** reads `a draft that reaches the specs default branch under a version after its What's new page was drafted`, in place of `a draft filed under a version after …`, since a draft filed before the page but merged after it is left out too, as the route page and the `/docs-write` page's *Limits* say.

  *(Amended 2026-12-11 again, re-derived after #268, at the merge of `main` `4642703c4`.)* **Versions:** `workflows-core` **1.110.1**, not 1.109.21: #268 (TAIL-G1 batch 1) took `workflows-core` to 1.110.0 on `main`, so batch 3's `workflows-core` CHANGELOG section, its two-plugin bullet and every live `1.109.21` read 1.110.1; `docs-workflows` stays 1.53.0. **The rotation:** #268 moved the same 1.109.10 bullet into a new `.claude/rules/plugin-updates-coupling-history-11.md`, so `main`'s rotation is kept and edits 1 to 7 are dropped — `-history-10.md` is `main`'s bytes again (8,390), and `plugin-updates.md`:24, `plugin-updates-coupling-history.md`:10 and the 1.109.11 bullet take `main`'s text; since #268, `plugin-updates-coupling-history.md`:10 names no other history file's range, so edit 7's mend (R-B2) is moot. The two bullets (edit 8) go after `main`'s 1.110.0 bullet, before the `product-workflows` 3.97.0 bullet. With them the coupling file, `main`'s 19,312, would be 20,642, so its next oldest bullet, 1.109.11's (2,912 characters with its line feed), moves byte for byte to the end of `-history-11.md`, by #268's practice: that file's heading reads `(continued, 1.109.10 to 1.109.11)`, and its paragraph gains the move's sentence with the figure 20,642, measured as #268 measured its 20,479 — the coupling file with the new bullets and the moved bullet kept, nothing else changed (that first figure of `-history-11.md`:10 itself now reads 20,865, the 1.110.0 bullet as it landed: the controller's truth edit `2dc565d98`, 2026-12-11); the coupling file's :10 and `plugin-updates.md`:24 give `-history-11.md`'s range as 1.109.10 to 1.109.11; and the 1.109.12 bullet, now the coupling file's first, reads `so the earlier bullets apply to this set too, the 1.109.11 bullet, now in \`.claude/rules/plugin-updates-coupling-history-11.md\`, among them.`, the pattern `main` keeps in the 1.109.10 bullet. **Sizes:** the coupling file 17,839; `-history-11.md` 2,352 → 5,705; `-history-10.md` 8,390; `plugin-updates-coupling-history.md` 19,377; `plugin-updates.md` 4,441 → 4,453; `CLAUDE.md` 35,926, `main`'s, no edit — its row names `-history-2.md` to `-history-11.md` and no range. The 1.109.12 bullet stays: the coupling file is under 20,000 with it. `docs-workflows`' 1.53.0 CHANGELOG names the 1.109.11 move in place of the 1.109.10 one.

  *(Amended 2026-12-12, re-derived after #270, at the merge of `main` `081155077`.)* **Versions:** `workflows-core` **1.110.2**, not 1.110.1, and `product-workflows` **3.99.5**, not 3.99.4 (Task 3.9b's release): #270 (B78) took `workflows-core` 1.110.1, `dev-workflows` 4.72.19 and `product-workflows` 3.99.4 on `main`, and whoever landed second renumbers; `docs-workflows` stays 1.53.0, and the three sections are dated 2026-12-12, the day they reach `main`. **The rotation:** #270 moved the same 1.109.11 bullet into `-history-11.md`, with its own sentence and the 1.109.12 bullet's back-reference in its own form, so `main`'s rotation is kept again and the second note's move is dropped — `-history-11.md`'s heading, paragraph and copy of the bullet, the coupling file's :10, `plugin-updates.md`:24 and the 1.109.12 bullet take `main`'s text; the controller's truth edit `2dc565d98` (20,865) stands. The two bullets go after `main`'s 1.110.1 bullet, before the `product-workflows` 3.97.0 bullet, the two-plugin bullet with 1.110.2 and a clause on B78's `/release-notes` page wording, which rides 1.53.0 (a truth edit, at *Exact copy*'s *Coupling*). With them the coupling file, `main`'s 18,654, would be 20,184 (19,984 without the clause), so its next oldest `workflows-core` bullet, 1.109.12's (1,464 characters with its line feed), moves byte for byte to the end of `-history-11.md`: that file's heading reads `(continued, 1.109.10 to 1.109.12)`, and its paragraph gains the move's sentence with the figure 20,184, measured as #270 measured its own, `main`'s 18,654 at `8f9de219c` plus the 1,530 characters of the two bullets' lines; the coupling file's :10 and `plugin-updates.md`:24 give the range as 1.109.10 to 1.109.12; and the 1.109.13 bullet, now the coupling file's first, reads `so the earlier bullets apply to this set too, the 1.109.12 bullet, now in \`.claude/rules/plugin-updates-coupling-history-11.md\`, among them.`. `main`'s own figure for the 1.109.11 move, 20,821, took the 1.110.1 bullet at 1,509 characters, before B78's fix pass lengthened it to 2,145: the paragraph adds, as `-history-9.md` does for a bullet lengthened after its move, that this makes 21,457 (a truth edit). **Sizes:** the coupling file 18,817, and 18,882 once `50f848d33` lengthened `main`'s 1.110.1 bullet; `-history-11.md` 5,730 → 7,831, and 7,968 once its paragraph took the two figures that lengthening gives (the scoped re-review's N-D); `plugin-updates.md` 4,453; `CLAUDE.md` 35,926, `main`'s, no edit — its row names `-history-2.md` to `-history-11.md` and no range. **B78's page edit** rides 1.53.0: the `/release-notes` page's open-branch question now reads `stop until its pull request, opened first where it has none, is merged, or closed and the branch deleted`, as `phase-handoff` §6.2's *Stop* option and stop line say since 1.110.1; `docs-workflows`' 1.53.0 CHANGELOG names it, and names the 1.109.12 move in place of the 1.109.11 one.

### Task 3.9: Close, batch 3 [security-sensitive]

- [ ] **Step 1: Consistency.**
  - Every batch 3 line and the Phase 6 array are verbatim.
  - The four GIT-G1 edits are byte-equal to *Exact copy*.
  - `release-drafts`' levels equal RNT §1's (`release_drafts_rnt_pinned`).
  - No live bullet of UB §2 is false under a release brief (R-D6), read bullet by bullet.
- [ ] **Step 2: No regression.** Batches 1 and 2's traces. An `ard.md` artifact unit reads as before, its report line unchanged. The design's mixed batch: `--batch 3` with a `release` unit, a page placed in a navigation file and one placed by regenerate.
- [ ] **Step 3: Fail-closed.**
  - A draft path `specifications/x/../release-notes.md` fails `ARTIFACT_PATH`'s release form.
  - A body file replaced between Phase 5's two calls gives `hash`.
  - A title holding a newline is not actionable, never printed.
  - `--version-index` beyond the list is exit 2.
  - A page path through a directory swapped for a link after Phase 2 gives `release-page`'s `place`, and nothing is written.
  - A link or a FIFO at the page's path after the dispatch ends the unit at *The page's own test*, before the page test reads it.
  - A `--path` whose bytes are not UTF-8 gives `release-drafts`' exit 2, and `release-page`'s `encoding`.
  - `release-drafts --title` exiting anything but 0 or 3, or a `mkdir` of `<scratch>/<unit id>` failing, stops `--next` with `DOCS_WRITE_RELEASE_READ`, passing nothing over (I1).
  - An internal `release` unit's page path outside `<content root>/internal/` fails the page-path test, and `release-page`'s `place` (R28).
- [ ] **Step 4: GIT-G1 audit:** exactly edits 1 to 4 and the regenerated part. **Step 5: The sweep's counts; the full CI list.**
- [ ] **Step 6: The PR text:**
  - *The pull request's GIT-G1 section* (*Exact copy*), the N6 claim's three sites among it;
  - MD4 to MD6, and the N6 ruling;
  - the design's departures this batch makes (P's third question, P-D14, P-D5 with AUD:97's D17 and D20, `docs-auditor`:72, CM:33 and `ia-planner`:48);
  - the rotation into `-history-10.md`, the newest history file with room (R22, the controller's ruling R-B1), and edit 7's truth edit to `plugin-updates-coupling-history.md`:10, a range `026dae32d` left at 1.109.8 (R-B2);
  - the BKR move (R-C1);
  - R-E1, ARGV-LOCALE closed for the two release verbs, and R-E2, the hub's residual;
  - the attribution lines.

### Task 3.10: Verification record, batch 3 [mechanical]

As Task 1.11, at `…-batch3.md`. Batches 1 and 2's traces are re-run. Commit: `docs(doc-d-g1): to-fix batch 3 verification record`.

---

# Batch 4 — the step and the attestation (`feat/doc-d-g1-to-fix-b4`)

*Usable:* a walked step whose control was renamed is retargeted on the walker's answer, and one the product dropped is removed. A page whose claims no walk can observe reaches `verified` by the walker's attested answers, each with its basis. A release version's page is drafted from a drafts file whose list items or block quotes hold code samples, headings or raw HTML, each draft on the page as CommonMark renders it in its file. **Where F8-D3's stop fires**, the first and third sentences hold, and Tasks 4.4, 4.4b and 4.5 to 4.7 do not run.

**Re-anchored 2026-12-12** against `main` at `b84085578`, which holds batches 1 to 3 (`docs-workflows` 1.53.0, `workflows-core` 1.110.2), by the controller's rulings on batch 4's read-only pre-flight (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/b4-preflight-report.md`; the rulings in `b4-amend-brief.md` there, named R-A1 to R-B8 below) and the coordinator's correction to R-A3 the same day. The design's sections this batch cites carry a dated line each. What changed here:
- **Citations** (R-A1), each to the tree's line at `b84085578`, its text checked: DV:154 → :158, :155 → :159, :174 → :178 (its refusal alternative :180), :186 → :198, :220 → :236 (the prepare's consent :240), :418 → :434, :430 → :446 (the return test; its program DV:449-532, the write condition DV:519), :518 → :534, :520 → :536, :550-584 → :566-600 (the answer test :570-597), :824 → :840, :885 → :901, :1065 → :1081; DW:107 → DW:109 (unit test 7 at DW:103); DC:1700 → DC:1730, and "DC:1700 and DC:1924's clause" on an account line no step expresses → DC:1508 and DC:1960; FH:222 → FH:226, FH:178 and FH:185 standing; UB:114 → :124, :176 → :186, :190 → :200, :196 → :206, :286 → :331 (§2.1 :68, §3.4 :166, §4.6 :306); BL:426-427 → BL:879-880, BL's `align` sentence BL:427-428; TF's UNWALKABLE-CLAIMS → TF:225 (its case, fix and until-then :226 to :228), STEP-RETARGET → TF:230, *Accepted* → TF:335; the to-test DOC-D-G4 entry → :639. WC and EC stand where the plan cites them, save EC:63's text, which has no comma before "on a user page" (*Exact copy*, F8). Every *Exact copy* Before for batch 4 was checked once in its file at `b84085578`, at the point its task applies it, by the amendment's simulation.
- **Counts** (R-A2): `backlog-lines.py --selftest` 285 at `b84085578`; 296 after Task 4.2, 307 after Task 4.4 and after Task 4.4b, which adds assertions and no case, 309 after Task 4.7b; 298 where F8-D3's stop fires (296 before Task 4.7b). `check-questions` stays at 40: no question is added outside the commands it counts.
- **Versions** (R-A3, as the coordinator corrected it): `docs-workflows` takes `<X4>`, its next free minor at batch 4's last merge of `main`. On the F8 form, `workflows-core` takes `<W4>`, its next free patch then, for `plugins/workflows-core/docs/family-map.md`:202 alone. **Today's values**, at `852455a2e`, B79 having taken `docs-workflows` 1.53.1 and `workflows-core` 1.110.3: `<X4>` 1.54.0 and `<W4>` 1.110.4, each free, to be re-checked at Task 4.9 against `main` as it then stands; *Exact copy* keeps the placeholders. B79 has landed, so the rule that whichever of batch 4 and B79 lands second renumbers is moot; another release landing first still moves either number.
- **Worktree and budgets** (R-A4): batch 4 runs in `/home/ihudak/dev/ai-tools/ai-workflows-wt/doc-d-g1-to-fix`, where its branch was cut. *Budgets* re-measured: BKR 18,371 after batch 4 (18,226 on the stop form); BKM 15,011, no split; the coupling file 19,754 with both bullets at `b84085578`. At `ef66d5310`, after B79, it is 19,643, and 20,750 with both bullets (20,257 on the stop form), so *Batch 4's coupling rotation* moves the 1.109.13 bullet on both forms: 19,871 (19,378), F9's clause in the machine bullet (MD10).
- **The copy is no edited path** (R-B2): DV:44, DV:877 and FH:185 keep "never among them" true, each naming Phase 10's copy, which `walk-restore` alone writes back (Task 4.3). BR §9 takes no edit: it governs each file a command names, and DV:877 names the walkthrough as none of them. BR §12 does, at BR:446 (the fix round's I5): its write call names `walk-retarget`, `walk-remove` and `walk-restore`, as DV:56 does.
- **`class` in `compose` and `extend` alone** (R-B1): `walkthrough-composer`'s `capture` mode returns no `class`, so `/docs-capture`'s return tests (DC:1436, DC:1655) stand unchanged and the design's "Its behaviour does not change" stays true; WC's *Output* bullet says so, and Task 4.10 pins it (Task 4.5).
- **F8's subject swept** (R-B3): a row per phrase in *Sweeps*, each site dispositioned; the class that stays — `other-role`, `precondition`, and every `/docs-capture` context — and the class that changes, classes 1 to 3, attestable on a user unit; *Exact copy*, F8, for each site F8 makes false, on the pages (Task 4.8), in DV (Task 4.6), in BF, FH and DC (Task 4.7), in WC (Task 4.5), in EC and BL (Task 4.4), and in `workflows-core`'s family map, which makes batch 4 a two-plugin release on the F8 form, its two-plugin coupling bullet worded with `<W4>` beside `<X4>` (Task 4.9).
- **DV:236, :240, :434 and :534** (R-B4) rewritten by *Exact copy*, and the return test's write condition by its program fragment, pinned by T-T14 (Task 4.6). The ruling's "and the unit is a user unit" is the program's context, not a test: DV runs the return test only on a user unit's walk.
- **`DOCS_VERIFY_WALK_WRITE`** (R-B5): the plan-time "new alternative" is a route of its own in DV:59's list, its opening sentence and its second form's remedy naming the verify commit's copy, and DV:54's hold after `walk-restore` (Task 4.3; Task 4.7 widens it).
- **Exit codes** (R-B6): a `renamed` or a `gone` on the wrong outcome is the answer outside its class, exit 2 `WHY_ANSWER` by `_answer` (BL:4464), as `note` on `confirmed` is; exit 3 `result` stays for one on a step absent from `retargetable` (*Shared names*; Task 4.2's interface and its cases `walk_record_renamed` and `walk_record_gone`). This amendment applies the same rule to the attestation answer (*Shared names*' `walk-record --attestation` row; Task 4.4's `walk_record_attestation_refused`).
- **The composed-steps question** (R-B7) is the one question before any write to the walkthrough, steps or attestation entries: DV:536's trigger and text, and DV:236, :240, :434 and :860 with it; an `extend` that appends attestation entries and no step asks it (Task 4.6, T-T13; Task 4.10).
- **The proxy's handoff and reads** (R-B8): R20's page rule gains the handoff's `unit` and `roles`, and the reads are `env -u GITHUB_TOKEN gh api` at each default branch's commit, resolved once and recorded; the fixed role per product is a limit of the proxy beside R18's (Task 4.1).
- **Smaller items:** `walk-append` onto `steps: []` only where an attestation entry stands, `no-steps` otherwise, `walk_append_no_steps` keeping its case (Task 4.4); BL:427-428's `align` sentence (Task 4.4); "less two keys" → "less three keys" at EC:137, BL:45, BL:360 and BL:11265 (Task 4.4); the `/docs-verify` page's *Limits*, a bold label at :186 inside *Failure modes* (:152), and its :191, false under F7 (Task 4.8); the user pages F8 makes false beyond the plan-time list (Task 4.8); BKR:15's insertion point (*BKR's sentences*); the design's to-test citation :603 → :639.
- **B79 has landed** (`852455a2e`, merged into this branch at `ef66d5310`, cleanly): `docs-workflows` 1.53.1, `workflows-core` 1.110.3, and a five-plugin coupling bullet, so the second-to-land rule this note gave it is moot. Each of its edits in a file batch 4 edits changed one line for one line, so no line batch 4 cites moved; the sites re-anchored onto its text:
  - **DV:22** (*Ending early*): B79 added a sentence after "recording nothing." — a start `python3` cannot run, or any other stop `workflows-core:specs-repo-git` §4 names as taking no tail, takes none. Batch 4's pair on the line replaces a span B79 did not touch, so its Before is the tree's text and its After keeps B79's words; DV:22 → DV:22.
  - **Phase 0 step 3's "Every later stop takes the stop route"** (DV:93, DC:66, DW:40): B79 qualified it, "save a start `python3` cannot run at step 5's preflight, or any other stop `workflows-core:specs-repo-git` §4 names as taking no tail". Batch 4 has no pair there. The one stop it adds, `DOCS_VERIFY_WALK_WRITE`'s Phase 10 route, comes after step 5's preflight, so it takes the stop route as B79's form says; F7's unit-level ends at Phase 10 and F8's *Can't tell* end at step 8 are no stops (*Ending early*) and go on to Phase 11.
  - DV:105, DV:1225, DV:1273, DC:20, :78, :2033, :2073 and DW:20, :52, :849, :887: B79's; batch 4 cites none.
  - **The pages**: B79's sentence on a stop at the run's start is the `/docs-verify` page's :184, the `/docs-write` page's :141 and the `/docs-capture` page's :212, each in *Failure modes*; batch 4's page sites (the `/docs-verify` page's :13, :67, :114, :117, :120, :122, :129, :132, :145, :164, :186 to :191; the `/docs-write` page's :11; the `/docs-capture` page's *Limits*, from :214) are other lines and stand.
  - **BR**, now a batch 4 edit (the fix round's I5): B79 edited BR:96; batch 4's pair is BR:446, §12's write call, which stands.
  - **The coupling file**: B79's bullet is its line 26, after the 1.110.2 bullet; *Batch 4's coupling rotation* is now the plan's form, and *Coupling* places batch 4's bullets after the 1.53.0 machine bullet, line 27.
  - `CLAUDE.md` 35,926 → 35,924 (B79's one line), no batch 4 edit. B79 also edited `references/toolchain-preflight.md` and `docs/getting-started.md`, neither a batch 4 edit.
- **Fix round 1** (2026-12-12; the Fable review of this amendment, `.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/b4-amend-review.md`, and the coordinator's rulings on it, `b4-amend-fix1-brief.md`, the same directory): each finding taken by the review's fix, in *Exact copy* and the tasks — I1 the `/docs-verify` page's :120, and step 8's own sentence on a gone step (DV:840), which the sweep of its subject found false too; I2 the return test's held file; I3 the prepare's consent; I4 the bracket never after a `copy` refusal (DV:75, T-S11); I5 DV:56 and BR:446; I6 DV:552, the consent's wording, T-S4, and Task 4.6's step 4; M1 DV:877's `--was`; M2 the fragment's surroundings; M3 the stop clauses; M4 the rotation's step 3; M5 the pages (`docs/reference/docs-backlog.md`:58; the `/docs-verify` page's :117, :129, :132); M6 UB:186; M7 T-T15's negative leg; M8 DV:62 and DV:72; the Nits on BF:148's way out and DV:1199's events (the review's DV:1200 is the line after the events, and its DV:553 and DV:500 are DV:552 and DV:499, its BR:445 BR:446 — the tree's lines here); concern 2's second pair of arrays and labels. **Left as pure style**, by the coordinator's ruling: `docs/reference/docs-backlog.md`:42 and :52's "walks or reads the claims", and DV:14 and DV:20's leads — loose, not false.
- **Fix round 2** (2026-12-12; the re-review of fix round 1, `.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/b4-amend-rereview1.md`, and the controller's rulings on it, `b4-amend-fix2-brief.md`, the same directory): each finding taken by the re-review's text — N1 T-S11's second leg, a walkthrough changed after the walk verb now caught by `walk-restore`'s write call, `not-held`, DV:62's route, no copy named (DV:59 and DV:75 not widened), and F7-D5's third path saying so; N2 DV:840's After; N3 the `/docs-verify` page's :120, "**Otherwise it stays blocked**", and `docs/docs-workflow.md`:217, removed "in any walk that allows it"; N4 an `attested` result with no basis, in the page's checklist bullet and the prepare's checklist head; N5 `walked or read`, 5 → 4; N6 this note's bullet on Phase 0 step 3; N7 Task 4.8's stop clause, BKM:21's F7 verbs; Nit 1 DV:552's After; Nit 2 `compose`'s `attestations`, the fragment's third bullet; Nit 3 the prepare's bullet on a step changed (Task 4.3).
- **F9** (2026-12-12; the maintainer's decision MD10, and the controller's rulings on F9's draft review and re-review, `.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/oc-revise-brief.md` and `oc-revise2-brief.md`): Task 4.7b is added between Tasks 4.7 and 4.8, on both forms, and the batches table names F9 for batch 4. Its rows are in *Usable*, *Counts*, **Order**, Task 4.1 Step 5, *Gates*, *Traces*, *Review Focus*, *Coverage*, *The sweep*, *Exact copy* (F9, and *Coupling*'s machine bullet) and Tasks 4.8 to 4.11; *Budgets*, *Coupling*, the rotation and *Worktree and budgets* above carry the machine bullet's 235 more characters (652, or 614 on the stop form), and `-history-11.md` two more on the F8 form. Its citations are at `cf8d07c8b`; every plugin file and TF they name is unchanged at `db53c09c0`, where Task 4.7b was inserted.

**Order.** Task 4.1 starts first. Tasks 4.2 and 4.3 (F7) run while it runs. Tasks 4.4, 4.5, 4.4b, 4.6 and 4.7 (F8) wait on its decision, and run in that order: Task 4.4b runs after Task 4.5 and before Task 4.6, which reads and writes the entry's `line`, and only where Task 4.4 runs *(amended 2026-12-12 by the controller's ruling R-q on Task 4.5's re-review 2, and placed after Task 4.5 by the ruling on its re-review 3, its Minor 3)*. Task 4.7b (F9) depends on neither F7 nor F8: it runs after Task 4.7, or after Task 4.3 where F8-D3's stop fires, so that it follows every task before it that edits BL or DW (Tasks 4.2, 4.4 and 4.4b edit BL, and Task 4.7 DW), and its two self-test cases add to their count: 309, or 298.

### Task 4.1: The uncoverable-claims measurement (F8-D3) [controller, first]

**Files:** none in the tree but, on a tightening round, `agents/walkthrough-composer.md` Method step 5; the progress file.

- [ ] **Step 1: The population** (R20). Check the DOC-D-G4 entry for a live project with drafted user units, and take it where one stands. Otherwise take the proxy, R20's three products, each read at its default branch's commit, resolved once and recorded as a full SHA, by `env -u GITHUB_TOKEN gh api` — public, read-only reads carrying nothing about the user or this project (R-B8):
  - **The pages of a type** in a product are R20's page rule's: the type directory read by its own tree sha; each `*.md` or `*.mdx` blob under it, a leaf bundle's `index.md` or `index.mdx` being that bundle's page; less `_index.md` and `README.md`, and less any page above 100 KiB, each skip recorded; sorted by path in byte order.
  - **Round robin:** for each type in the order tutorial, how-to, reference, explanation, take that type's pages in turn — Kubernetes' first, Istio's first, Gatsby's first, Kubernetes' second, and so on — until ten of the type are taken (four, three and three), skipping a product with no page of that type left. That gives 40 pages; R20's plan-time read shows each split forms.
  - **Each page's index** is its place, 1 to 10, among its type's pages. The **even half** is the pages with an even index (20), and the **odd half**, held out, those with an odd index (20).
  - **More pages, where the minimums are short:** at least 50 uncoverable entries over the sample, and at least 25 in the odd half on its own. Short of either, continue each type's round robin, one page per type at a time, indices 11, 12, …, falling into the halves by the same parity, until both hold.

  The proxy's limits — not `/docs-write` output, and one fixed role per product (R20, as R-B8 amended it) — are stated with the results, beside R18's dispatch limit.
- [ ] **Step 2: The dispatches** (R18): a `general-purpose` agent, `model: "opus"`, told to read this worktree's `plugins/docs-workflows/agents/walkthrough-composer.md` and act as it in `compose`, on the handoff DV Phase 5 writes for the page (DV:438), its `unit` written by R20's handoff rule (R-B8). Each return is held by DV's return test and claim test, run as programs on the held file. Ten pages are dispatched twice: index 1 and index 2 of each type, and index 3 of the tutorials and the how-tos. About 50 Opus dispatches a round.
- [ ] **Step 3: The tallies.**
  - Per page: claims; covered; uncoverable, by class (R18).
  - Per type: the share of pages with at least one uncoverable claim.
  - Overall: the median and the 90th percentile of attestable claims on a page that has any.
- [ ] **Step 4: The two readers** (R24). The measurer, then a fresh Opus reviewer, blind, each judge every uncoverable entry: could a five-verb step state it? Record each disagreement with both reasons. Compute R19's rates, overall, per class and for the odd half alone, and the stability of the ten pages.
- [ ] **Step 5: Decide**, by the design's table:
  - **misclassification at most 1 in 10:** F8 ships; Tasks 4.4, 4.4b and 4.5 to 4.7 run.
  - **above 1 in 10:** tighten WC Method step 5, with examples drawn **only from the even half's pages**, and re-measure the odd half alone with the tightened body, by Step 2's dispatch and Step 4's two readers. **At most two rounds**, the second's examples from the even half too, so no held-out result feeds an example.
    - Reached at most 1 in 10 on the odd half: F8 ships, with the tightened step 5, committed as this task's own commit, `fix(doc-d-g1): walkthrough-composer's uncoverable classes, tightened by the F8-D3 measurement`.
    - Not reached: **F8's stop.** F8 returns to the controller and the maintainer with both rounds' results. Tasks 4.4, 4.4b and 4.5 to 4.7 do not run, and Task 4.7b does. Tasks 4.2, 4.3 and 4.8 to 4.11 take their *stop* clauses, and the tightened step 5 is reverted.
  - **A class the readers judge walkable in most of its entries:** it leaves the attestable set, as classes 4 and 5. Task 4.5's `class` set and Task 4.6's exit say so; every wording that the class-drop bullet of *Exact copy*, F8, lists takes the classes that remain; and the design's class list is narrowed in the pull request.
  - **The other rows** are recorded: the class-1 ARD count, which is not measurable on the proxy; stability; and each type's exit rate, for Task 4.8's page and the to-test entry.
  - **Stability is round 1's alone.** A tightening round does not re-run it on the odd half: stability decides nothing (the design's table), and the round's dispatches are spent on the held-out measure.
- [ ] **Step 6: Record** in the progress file. Task 4.9's commit message carries the results.

### Task 4.2: The walkthrough's step results and verbs — `renamed`, `gone`, retarget, remove, restore (F7-D1, F7-D2, F7-D4, F7-D5) [security-sensitive]

**Files:**
- `plugins/docs-workflows/scripts/backlog-lines.py`:
  - `walk-record`'s answer form (`renamed` on `differs` alone, a line of 1 to 500 characters in the answer test's text class; `gone: true` on `blocked` alone), and **both refused, exit 3 `result`, on a step absent from `retargetable`** — a target neither a `label` mapping nor a `navigate` string, a digest-shaped one among them (M6); a `renamed` on any outcome but `differs`, or a `gone` on any but `blocked`, is the answer outside its class, **exit 2, `WHY_ANSWER`**, by `_answer` (BL:4464), as `note` on `confirmed` is (R-B6);
  - `walk-check`'s `renamed`, `gone`, `retargetable` and `gone_kept`, and `--record` refusing `renamed` or `gone` with `class`;
  - **one function** computing `retargetable` and `gone_kept` (R27), which `walk-check` prints and `walk-remove` calls;
  - `walk-retarget` (R15), `walk-remove` and `walk-restore` (*Shared names*), with their usage lines at the docstring's head;
  - the caller rule (BL:879-880; BL:426-427 at plan time), by *Exact copy*, F7: "save the verify commit's copy, which walk-restore writes back";
  - the self-test, pinned to EC's new text.
- `references/docs-audit/evidence-contract.md` §4 (the result keys, *Who writes a walkthrough* :164) and §5 (the `differs` and `blocked` rows, *Recording results by hand*). **Where F8-D3's stop fires**, EC §4's shape change is split here: the result keys alone.

**Interfaces:**
- `walk-retarget` sets the step's target to its recorded `renamed`: a mapping's `label`, or the `navigate` string. In the step's own `expect`, and in another step's where that step's recorded result is `differs`, each value equal, whole, to the old name — a scalar `expect`, or a mapping's values, `kind` aside, in a one-level flow mapping of scalars or a block mapping of scalars — becomes the new name, save a plain `null`, `Null`, `NULL` or `~`, which denotes no value and is neither rewritten nor listed in `conflicts`; another step answered `confirmed` is listed in `conflicts`. *(Amended 2026-12-12 by the controller's ruling on Task 4.3's review, Concern 1, amending F7-D2: the retargeted step's own `expect` too, since it is answered `differs` by construction; BL and its self-test take it in the round after Task 4.3's first fix round.)* *(Amended 2026-12-12 by the controller's ruling R-a on Task 4.3's re-review, its new Minor 4: a scalar `expect` too, and the rule's limits stated in one form.)* *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review 2, R-d: a plain null word never rewritten.)*
- `walk-remove` refuses `kept` unless the step is answered `blocked` with `gone: true` and stands in no `gone_kept` entry (R27). It deletes the step, and sets each other step's reach `expect` naming the gone label (`{kind: "visible", label: <it>}` and nothing more) to the gone step's own `expect`; a `label` that is a plain `null`, `Null`, `NULL` or `~` names no text, so names no gone label, and the fourth test reads such a value so too. A gone step whose own `expect` is a plain `null`, `Null`, `NULL` or `~`, or empty, has none for this write, so those `expect`s stand. Nothing is renumbered. *(Amended 2026-12-12 by the controller's ruling R-g on Task 4.3's third re-review, which carries R-d to the expect test and to this write.)* *(Amended again the same day by the controller's ruling R-i on Task 4.3's fourth re-review: a removed step's null or empty `expect` is none.)*
- `walk-restore` writes the copy's bytes only where the file's `git hash-object --no-filters` equals `--blob`, and the copy's own blob equals `--was`, the blob the run held for the walkthrough before its first verb (its last blob, which §12's write call held it to); otherwise it refuses `blob` or `copy`, writing nothing.

- [ ] **Step 1: The failing cases** (11 new):
  - `walk_record_renamed`: `differs` with `renamed` written and read back; `renamed` on `confirmed` gives exit 2 with empty stdout and `backlog-lines: not run (the answer file is outside its class)`, by `_record_refused` (BL:10298); `renamed` on a step whose target is neither a `label` mapping nor a `navigate` string gives exit 3 `result`.
  - `walk_record_gone`: `blocked` with `gone: true`; `gone` on `differs` gives exit 2, as `renamed` on `confirmed` does; `gone` on a step absent from `retargetable` — a digest-shaped target among them — gives exit 3 `result`.
  - `walk_retarget_label`: a mapping target's `label` set, and the changed lines printed.
  - `walk_retarget_route`: a `navigate` string set.
  - `walk_retarget_expect_rule`: the step before, answered `differs`, has its `expect` retargeted; answered `confirmed`, it is kept and listed in `conflicts`; and the retargeted step's own `expect` is retargeted too, whatever the step before was answered — each value equal, whole, to the old name — a scalar `expect`, or a mapping's values, `kind` aside, in a one-level flow mapping of scalars or a block mapping of scalars — a `navigate` step's `{kind: url, path: <the old route>}` among them; and, by R-a, a scalar `expect` equal to the old route — the retargeted step's own and another `differs` step's — retargeted, a `confirmed` one's kept and listed in `conflicts`; and, by R-d, a plain null word kept and not listed — where a quoted target `"null"` is renamed, the step's own quoted `"null"` retargeted and its plain `null` beside it kept, a `differs` step's plain `null` and `{kind: visible, label: null}` kept and not listed, and a `confirmed` step's plain `null` not in `conflicts`; and, in a run of its own where a target `"~"` is renamed, a `differs` step's plain `~` kept and not listed (F7-D2's amendments). *(Amended 2026-12-12 by the controller's ruling R-a on Task 4.3's re-review, its new Minor 4.)* *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review 2, its N7, R-a's scalar case in a clause of its own; and R-d's case.)* *(Amended again the same day by Task 4.3's fix round 3, Part B: R-d's case as the self-test asserts it.)*
  - `walk_retarget_refused`: a target of neither form gives `target`; no `renamed` gives `renamed`; a walkthrough out of shape gives `shape`. Nothing is written.
  - `walk_remove_step`: the step is gone, the step before's reach `expect` is the gone step's own, no number changes, and `blob` is printed; and, by R-g, with a gone target `"null"`, another step's `{kind: visible, label: null}` stands while a quoted `label: "null"` is set, and a `{kind: visible, text: null}` or a plain `Null` `expect` keeps no gone step; and, by R-i, a gone step whose own `expect` is a plain `null`, `~` or empty leaves the step before's bare reach `expect` standing, `expect_set` `[]`; a gone step `gone_kept` names gives exit 3 `kept`, nothing written. *(Amended 2026-12-12 by the controller's ruling R-g on Task 4.3's third re-review: R-g's case as the self-test asserts it.)* *(Amended again the same day by the controller's ruling R-i on Task 4.3's fourth re-review: R-i's case.)*
  - `walk_restore_blob_guard`: the right blobs restore; another file blob gives exit 3 `blob`, and a copy whose blob is not `--was` gives `copy`, each writing nothing.
  - `walk_check_renamed_gone`: the `renamed` and `gone` lists; `retargetable` (a `label` mapping and a `navigate` string, not a digest-shaped target); and `gone_kept` with each `why` — `first`, `before` (the step before answered `confirmed`, and unanswered), `capture`, and `expect` with its `by` — and a removable gone step absent from it.
  - `walk_check_record_refuses_rename`: a record carrying `renamed` gives form out, `class`.
  - `walk_rename_name_text` (RF5): names holding `"`, `#`, `: `, a leading `-` and non-ASCII are recorded, read back in shape, and retargeted exactly.

  `walk_shape_paragraph_pinned` reads EC's new §4. Run: FAIL.
- [ ] **Step 2: Implement. Run:** `selftest: 296 passed`. **Step 3: Gates. Step 4: Commit:** `feat(doc-d-g1): a walkthrough step can be retargeted, removed and restored, each on a recorded answer`.

### Task 4.3: `/docs-verify` retargets and removes a step (F7) [security-sensitive]

**Files:**
- `commands/docs-verify.md`:
  - Phase 3's consent (:236, *Exact copy*), and the prepare's new bullet on a step changed, before DV:240's (*Exact copy*, F7; the re-review's Nit 3);
  - *The walk*'s opening (:434);
  - the composed-steps question's text (:536);
  - step 6's follow-up questions (*Exact copy*, F7), each asked only for a step the last `walk-check` lists in `retargetable` (R27), and the answer test (:566-600);
  - the recorded-answers question (:552, *Exact copy*, F7): each `differs` step's `renamed` name, which *Take these answers* acts on;
  - step 8's move test (:840): F7-D3's four conditions read from `walk-check`'s `gone_kept`, never from the steps themselves; each entry keeps its step blocked, with its report line by `why` and `by`; and its sentence on a gone step (*Exact copy*, F7);
  - Phase 6's apply brief (the gone step's instruction, and the step before's `differs` text for the words that follow);
  - Phase 10 (F7-D5): copy the walkthrough, its `--was` the walkthrough's last blob as the run held it before the first verb, never a hash taken from the copy; run `walk-retarget` and `walk-remove` after the backlog's edit and before §6.3's ignore test, each in §12's write call, the walkthrough held before it, ahead of the commit's own hold (DV:1081); then the three failure paths with `walk-restore`, and `DOCS_VERIFY_WALK_WRITE`'s route, opening and second form in their two-verb form, the second form's bracket never where `walk-restore` refused `copy`, with DV:54's hold after `walk-restore` and DV:56's write call naming the new verbs (DV:54, :56, :59-75, :62 and :72 among them; *Exact copy*, F7; R-B5);
  - the copy's sites, DV:44 and *Copies* (DV:877), each keeping "never among them" true (*Exact copy*, F7; R-B2);
  - *The prepare*'s checklist (`renamed: "<the name now>"`);
  - the report's *Walk* section.
- `references/docs-iteration/unit-brief.md` (§2.1 at UB:68, §3.4 at :166, §4.6 at :306): §2.1 (`answers.steps` may carry `renamed` and `gone`), §3.4 (the gone instruction removed, the following words held to the step before's observed text), and §4.6 (the reviewer checks both). **§2.1's `coverage` bullet holds the span `states_definition_pinned` holds byte-equal to WC Method step 3** (from its lead to its end); every edit there goes around that span, never inside it.
- `references/docs-audit/backlog-format.md`:148 (*Exact copy*).
- `references/docs-iteration/backlog-run.md` §12's write call (BR:446, *Exact copy*, F7): the new verbs named, so each runs only where the walkthrough holds its last blob.
- `references/finish-and-handoff.md` §6.6's DV draft (FH:226): retargets and removals listed; and §6.4 (FH:185), the copy `walk-restore` alone writes back (*Exact copy*, F7; R-B2).

**Interfaces:** consumes Task 4.2. **Where F8-D3's stop fires**, F7-D5's verbs are these two alone, and no sentence names `walk-attest`.

- [ ] **Step 1: Edit. Step 2: Traces:**
  - **T-S1:** a renamed button, answered `differs` and *Yes*. The page and the target carry the new name in the verify commit; a fixture walk of the walkthrough, on a copy of the unit set back to `drafted`, answers it `confirmed`.
  - **T-S2 (RF5):** a name typed with `"` and `#`, end to end.
  - **T-S3:** the step before answered `differs` is retargeted; answered `confirmed`, it is kept and the conflict reported.
  - **T-S4:** a rename ended by *Stop* and taken by the next run. The recorded-answers question shows the `renamed` name; the retarget lands in that run's verify commit.
  - **T-S5:** a `navigate` route moved. Retargeted.
  - **T-S6:** a gone confirmation dialog, the step before answered `differs`. The instruction leaves the page, the following words are held to the observed text, the step is removed, the step before reaches what followed, and no number changes.
  - **T-S7:** a gone step whose step before was answered `confirmed` stays blocked; a gone first step stays blocked.
  - **T-S8:** a gone step with a capture after it fails the move test.
  - **T-S9:** a refused verify commit after `walk-retarget`. The walkthrough is restored, and the record commit holds the original.
  - **T-S10:** `walk-remove` exiting 3 after `walk-retarget` exited 0. Restored to the walkthrough before both.
  - **T-S11:** a verify commit refused after `walk-retarget`, its §6.4 restore run: the page and each image come back from their §9 copies by `cp`, the walkthrough by `walk-restore` alone, and the next hold of it finds the copy's blob, its `--was` (DV:54); then the same with the walkthrough changed under the run after the walk verb, so `walk-restore`'s write call (BR §12, DV:56) prints `not-held` and the verb does not run: `DOCS_VERIFY_WALK_WRITE`, *changed outside this run* at `walk-restore`, in its second form without the bracket — DV:62's route, the copy untested — and no record commit takes the walkthrough; `walk-restore`'s own `blob` refusal, for a change between the bracket and the verb, stays pinned at verb level by `walk_restore_blob_guard` (Task 4.2); then the copy edited after the walk verb, so `walk-restore` exits 3 `copy`: the second form without the bracket, the report saying the copy no longer holds what the run copied and naming git, and no record commit.
- [ ] **Step 3: Gates. Step 4: Commit:** `feat(doc-d-g1): /docs-verify retargets a renamed step and removes a gone one, on the walker's answer`.

### Task 4.4: The attestations block — EC and BL (F8-D1, F8-D2, F8-D5) [security-sensitive]

Runs only where Task 4.1 decided F8 ships.

**Files:**
- `references/docs-audit/evidence-contract.md`:
  - §1's table (*Exact copy*);
  - §3 (:63, *Exact copy*, F8);
  - §4: the `attestations:` block in the shape paragraph — a sixth top-level key, each once, written as the walkthrough's last key, after `steps:` and after `captures:` where that stands, and read wherever it stands — its out-of-shape reasons, its example, a walkthrough of no step that holds an attestation, *Who writes a walkthrough*, and *The record*'s "less three" (EC:137, *Exact copy*, F8);
  - §5: the second table, *Which recorded results count*, *Recording results by hand*, and *v2* (:196);
  - §6's two lines.
- `plugins/docs-workflows/scripts/backlog-lines.py`:
  - `walk-attest`, both forms, with its usage lines;
  - `walk-record --attestation`;
  - `walk-stamp` clearing attestation results;
  - `walk-new` taking 0 steps only where `--from` holds at least one attestation, writing `steps: []` then the block;
  - `walk-append` onto `steps: []` in `walk-new`'s form, numbered from 1, **only where the walkthrough holds an attestation entry**; onto `steps: []` with none, `no-steps` stands as today, and `walk_append_no_steps` (BL:10463) keeps its flow case;
  - the docstring's "less two keys" at BL:45, BL:360 and BL:11265, `align`'s sentence at BL:427-428, and the caller rule (BL:879-880) gaining `walk-attest` (*Exact copy*, F8);
  - `walk-check`'s attestation members and `--claims` (R17);
  - a record's form refusing `attestations`;
  - the self-test, pinned to EC.
- `commands/docs-verify.md`:56 and `references/docs-iteration/backlog-run.md`:446, the write call's verbs gaining `walk-attest` (*Exact copy*, F7's DV:56 bullet; the amendment review's I5).

**Interfaces:**
- **An entry** opens `- n: <n>` and holds `claim`, `line`, `class`, `why` and, once answered, `result:` in flow form (`line` from Task 4.4b; *amended 2026-12-13 by the controller's ruling on Task 4.4b's review, its Minor 3*). An answer file is `{outcome, basis | observed | note}`; `basis` is a line of 1 to 2,000 characters.
- **`--from`** for `walk-attest` is `{"attestations": [{"claim", "line", "class", "why"}...]}`, written by DV's return-test program from the held return (`line` from Task 4.4b, as *Shared names* gives it; *amended 2026-12-13 by the same ruling*).
- *Task 4.4b adds `line`, after `claim`, to an entry and to each `--from` entry (the controller's ruling R-q on Task 4.5's re-review 2).*
- **`--keep`** is `{"keep": [<n>...]}`, written by a program from the coverage map and the run's `attestations_appended`: every entry a coverage entry names by `attestation: <n>`, and every entry the run appended *(amended 2026-12-12 by the controller's ruling on Task 4.5's re-review 4, its out-of-scope observation: without the second part, the same run's verify commit pruned the entries it had just appended, answers and all)*.

- [ ] **Step 1: The failing cases** (11 new):
  - `walk_attest_append`: entries are numbered after the last, and from 1 on an empty block.
  - `walk_attest_never_rewrites`: existing entries are byte-equal after an append.
  - `walk_attest_prune`: entries `--keep` does not name are removed; the rest are unchanged and keep their numbers.
  - `walk_record_attestation`: `attested` with `basis`, `differs` with `observed`, and `blocked` with `note` are each written and read back.
  - `walk_record_attestation_refused`: `attested` without `basis`, a multi-line `basis`, and one over 2,000 characters each give exit 2 `WHY_ANSWER`, as a step answer outside its class does (R-B6, *Shared names*); `--attestation 9` absent gives exit 3 `attestation`; each writes nothing.
  - `walk_stamp_clears_attestations`.
  - `walk_new_no_step`: 0 steps and 2 attestations give `steps: []` then the block, in shape.
  - `walk_new_no_step_refused`: 0 steps with no attestation gives exit 2 `--from`.
  - `walk_append_onto_no_step`: onto a walkthrough of no step holding an attestation entry, `steps:` written in `walk-new`'s form, numbered from 1, the block after it unchanged.
  - `walk_check_attestations`: the members, and `--claims` writing the claims to a new file, printing its object, which holds no claim's text. *(Amended 2026-12-12 by Task 4.4's review (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.4-review.md`), Departure 1: it read "with no text on stdout".)*
  - `walk_attestations_shape_pinned`: EC §4's block paragraph and example, read from EC, hold the verbs.

  Run: FAIL.
- [ ] **Step 2: Implement. Run:** `selftest: 307 passed`. **Step 3: Gates. Step 4: Commit:** `feat(doc-d-g1): a walkthrough's attestations block, its verbs, and a walkthrough of no step`.

### Task 4.5: `walkthrough-composer` — the class word, the mapping, no step (F8-D1, F8-D2, F8-D5) [security-sensitive]

**Files:** `agents/walkthrough-composer.md`:
- the coverage entry's `class` (*Shared names*), in *Output* and Method step 5, each class's word beside its bullet, **in `compose` and `extend` alone, never in `capture`** (R-B1), and the *Output* bullet saying so (*Exact copy*, F8);
- the description (WC:3) and the entry validation's fault (WC:49) (*Exact copy*, F8);
- in `extend`, the block read as the steps are, and a coverage entry `attestation: <n>` for a claim an entry states;
- F8-D5's entry validation (a walkthrough with no step and no attestation entry is the fault);
- Method step 6 and *Output* numbering from 1 where there is no step.

The composer still never rewrites, renumbers or removes a step (*Hard rules*).

- [ ] **Step 1: Edit.**
- [ ] **Step 2: Re-check (R18).** Re-dispatch the composer, edited in this worktree, on Task 4.1's ten stability pages, by R18's dispatch (a `general-purpose` Opus agent reading this worktree's `agents/walkthrough-composer.md`). Record, per uncoverable entry, the composer's `class` beside the measured one, and the dispatch's limit beside them. More than one in ten differing goes to the controller before Task 4.6.
- [ ] **Step 3: Gates. Step 4: Commit:** `feat(doc-d-g1): walkthrough-composer classes each uncoverable claim, and maps a claim to its attestation`.

### Task 4.4b: an attestation entry's `line` (F8-D2) [security-sensitive]

*Added 2026-12-12 by the controller's ruling R-q on Task 4.5's re-review 2 (`.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/task-4.5-rereview2.md`), which supersedes ruling R-p's never-map (the design's F8-D2, its R-q line).* Runs only where Task 4.4 runs, after Task 4.5 and before Task 4.6, whose return test reads `line` from the `--claims` file and whose step 5 writes it into `--from` *(placed so by the controller's ruling on Task 4.5's re-review 3, its Minor 3; it read "after it and before Task 4.5")*.

**Files:**
- `plugins/docs-workflows/scripts/backlog-lines.py`:
  - the shape reader: an attestation entry's keys gain `line`, required, written after `claim` and before `class` — `ATT_KEYS` `("n", "claim", "line", "class", "why", "result")` and `ATT_HELD` `("claim", "line", "class", "why")` — its value a plain positive integer, in the step-number class (`STEP_N_RE`); an entry lacking it, a `line` that is not a plain positive integer (`0`, a negative number, a quoted number, a word, a block under it), or a `line` written before `claim` or after `class` is out of shape, reason `attestation`;
  - `walk-new --from` and `walk-attest --from`: each entry is `{"claim", "line", "class", "why"}`, `line` a JSON integer — never a boolean — from 1 to 999,999,999 (`_line_number`), and an entry lacking it, or holding it outside that class, is refused as any entry outside `_attestation_class` is (exit 2, `--from`), before any write; each writes `line` plain, on its own line after `claim` and before `class`, at the entry's key indent;
  - `walk-check --claims`: the file is `{"attestations": [{"n": <n>, "claim": "<the decoded claim>", "line": <line>}...]}`, one object per entry, in entry order, `line` a JSON integer; the printed object is unchanged and holds no claim's text;
  - the docstring: `walk-new`'s and `walk-attest`'s `--from` entries and `walk-check --claims`'s file, as above.
  - the self-test's fixtures that build an attestation entry, as a JSON object or as YAML text, each given a valid `line`, so that every case still passes, or is still refused for its own defect and never for a missing `line` *(amended 2026-12-12 by the controller's rulings on Task 4.5's re-review 3, its Minor 1, and on its re-review 4, its Minor 1)*:
    - the shared helpers: `_att` (BL:13317), the JSON entry, which gains a `line` argument with a valid default; `_att_entry` (BL:13305), the YAML entry, which gains one too and writes `line` after `claim`; and `STEPLESS_SPEC` (BL:13339) and `STEPLESS_ADDED` (BL:13342), which those two build;
    - the four cases Step 1 names — `case_walk_attest_append` (BL:13346), `case_walk_new_no_step` (BL:13661), `case_walk_check_attestations` (BL:13778), whose `--claims` file (:13813) gains each entry's `line`, and `case_walk_attestations_shape_pinned` (BL:13857), whose spec (:13880) gives each entry the `line` of EC's example and whose reading of EC's in-shape bullet (:13897–:13902) takes `line` among the keys an entry holds;
    - and the nine cases besides: `case_walk_symlink_refused` (BL:11421, its `--from` at :11429), `case_record_shape_refuses_captures_stamp` (BL:12280, its block at :12285), `case_walk_attest_never_rewrites` (BL:13438, its `--from` at :13453), `case_walk_attest_prune` (BL:13465), `case_walk_record_attestation` (BL:13534), `case_walk_record_attestation_refused` (BL:13572), `case_walk_stamp_clears_attestations` (BL:13631), `case_walk_new_no_step_refused` (BL:13708, its refusal list at :13718) and `case_walk_append_onto_no_step` (BL:13738);
    - in each refusal list, an entry written by hand rather than by a helper gains a valid `line` too, so that only the assertion testing `line` itself lacks one or holds a bad one: `{"claim": "c", "class": "rationale"}`, refused for lacking `why` (BL:13420), and `case_walk_attest_append`'s YAML `bad` block (BL:13411), whose entry is refused for lacking `class` and `why`.

    Found by one grep of the self-test (from BL:8430) for `"claim"`, `claim:`, `_att(`, `_att_entry(` and `STEPLESS_`; the other hits are these fixtures' own uses. Line numbers are at `1ac398823`, where BL is unchanged since BASE; each name is the anchor where a line has moved.
- `plugins/docs-workflows/references/docs-audit/evidence-contract.md`, *The attestations* (§4): the in-shape bullet's keys (`n`, `claim`, `line`, `class`, `why` and `result`, of which it holds `claim`, `line`, `class` and `why`, `line` a plain positive integer written after `claim` and before `class`); the out-of-shape reasons (a key outside the six, an entry lacking `line`, a `line` that is not a plain positive integer or is written out of that order); *Each writes one form* (`line` written plain); and the example block, a `line` in each entry, after its `claim`. And EC:186, *Who writes a walkthrough*: `each entry that states no claim on the page any more` becomes `each entry no coverage entry of the run names and the run did not append`, the prune's keep list in EC's own words *(amended 2026-12-12 by the controller's rulings on Task 4.5's re-review 4: its Minor 2, since such an entry may still state a claim, one a step now takes or one of two claims of the same text on one line; and its ruling on the keep list, in the design's F8-D2, its bullet on stale entries)*.

**Interfaces:**
- **An entry** opens `- n: <n>` and holds `claim`, `line`, `class`, `why` and, once answered, `result:`. `line` is the page line of the claim as first written, the coverage entry's `line` the return gave it.
- **`--from`** for `walk-new` and `walk-attest`: entries `{"claim", "line", "class", "why"}`, written by DV's return-test program from the held return, each `line` its coverage entry's (Task 4.6).
- **The `--claims` file**: `{"attestations": [{"n", "claim", "line"}...]}`. Task 4.6's return test reads its lines, and holds each mapped coverage entry's `line` equal to its entry's `line`, beside its `quote` equal to its entry's `claim`.

- [ ] **Step 1: The failing assertions**, added to Task 4.4's cases, so that no case is added and the count stays 307, as *Gates* gives it (296 where F8-D3's stop fires, where this task does not run) *(amended 2026-12-12 by the controller's ruling on Task 4.5's re-review 3, its Minor 4: it cited counts of a task the plan does not yet hold)*:
  - `walk_attest_append`: each appended entry carries its `--from` `line`, written after `claim` and before `class`; an entry of `--from` lacking `line`, with `line: 0`, `line: -3`, `line: "12"` or `line: true` gives exit 2 `--from`, and the walkthrough's blob is unchanged.
  - `walk_new_no_step`: the block's entries carry `line`, in that place; a `--from` entry lacking `line` gives exit 2 `--from`, and no file is written.
  - `walk_attestations_shape_pinned`: `ATT_KEYS` and `ATT_HELD` are EC's, read from EC's in-shape bullet, `line` among them; EC's example block reads in shape.
  - the shape cases, in `walk_check_attestations`: a walkthrough whose entry lacks `line`, holds `line: 0`, `line: -1`, `line: "4"` or `line: four`, or writes `line` before `claim` or after `class`, each reads out of shape, reason `attestation`;
  - `walk_check_attestations`'s `--claims`: the file holds each entry's `n`, decoded `claim` and `line`, in entry order, and the printed object holds no claim's text;
  - CRLF: in `walk_attest_append`'s CRLF file, the appended entry's `line` line ends CRLF, as its other lines do; and in `walk_check_attestations`, `--claims` gives a CRLF file's `line` as an LF file's.

  Run: FAIL.
- [ ] **Step 2: Implement. Run:** `selftest: 307 passed`.
- [ ] **Step 3: Gates.**
- [ ] **Step 4: Commit:** `feat(doc-d-g1): an attestation entry carries its claim's line (Task 4.4b)`.

**Why no compatibility case:** the `attestations:` block ships in this batch, so no walkthrough in the field holds an entry without `line`; an entry lacking it is out of shape, as an entry lacking `claim` is.

### Task 4.6: `/docs-verify`'s walk — the attestation questions and *Can't tell* (F8-D1, F8-D2, F8-D4 to F8-D6) [security-sensitive]

**Files:** `commands/docs-verify.md`:
- *Ending early* (:22), Phase 1 test 2's `claims-unresolved` line (:159), naming the new end, test 6.4 (:178) and its refusal (:180) (*Exact copy*, F8);
- Phase 3's consents (:236 and :240, and the prepare's opening clause :239 and its new bullet after :240, *Exact copy*, F8; :236 after F7's pair);
- *The walk*'s opening (:434, *Exact copy*, F8);
- *The walk* step 3's return test (the class word; F8-D2's mapping test, using `walk-check --claims`; `steps: []` where every entry is uncoverable of an attestable class and `unmapped` names nothing, by *Exact copy*'s program fragment for the write condition, DV:519 (R-B4); numbering from 1), the held file's `attestations_now` (:496, :499), the bullet defining **attestable**, *Then show* (:534), the composed-steps question's trigger and text (:536; R-B7), and its second pair of arrays, for entries and no step (:546), with its labels at :548 (*Exact copy*, F8). *(Amended 2026-12-12 by the controller's ruling R-o on Task 4.5's review, its C1: F8-D2's mapping test holds, beside the entry and the line, each mapped coverage entry's `quote` equal to that entry's `claim` as YAML reads it, the `--claims` file's decoded text, and no `attestation: <n>` named by two coverage entries; either failure makes the return unusable, pinned by T-T6b and T-T6c.)* *(Amended 2026-12-12 by the controller's ruling R-q on Task 4.5's re-review 2, its Important, which supersedes ruling R-p, on that task's re-review 1, and withdraws R-p's refusal of a mapped coverage entry whose `quote` another coverage entry of the same return carries: the mapping test also holds each mapped coverage entry's `line` equal to that entry's `line`, as the `--claims` file gives it beside the decoded `claim` (Task 4.4b), and a failure makes the return unusable, pinned by T-T6d and T-T6e; and step 5's `--from` entries, `walk-new`'s and `walk-attest`'s, carry each claim's coverage `line` as the entry's `line`.)* *(Amended 2026-12-12 by the controller's ruling on Task 4.5's re-review 3, its Minor 2: the mapping test also refuses a mapped coverage entry whose `quote` and `line` another coverage entry of the same return carries — two claims of the same text on one line, which no line tells apart — and the return is unusable, pinned by T-T6f.)* *(Amended 2026-12-12 by the controller's ruling R-n on Task 4.5's review, its I1, and the ruling on its re-review 1, its Minor 1: class 5 is a claim of either mode, and the pairs for DV:236's unresolved clause, DV:534's remedy and DV:1178's next step each carry an R-n note, *Exact copy*: a precondition that cannot stand beside the walkthrough's others, in either mode, takes the edit-or-verify way out, and adding it to `preconditions:` stays for one a walkthrough being extended can hold beside its others.)*
- the composer-return statements outside *The walk* (the controller's ruling on Task 4.5's review, its Minor 5; *amended 2026-12-12*): DV:28 (*Untrusted input*'s bullet on `walkthrough-composer`'s return) and DV:1280 (*Invariants*' ALWAYS line), each of which holds the return to the step classes and each coverage entry's `line` and `quote` to the page's copy, each gaining the coverage entry's `class`, held to the five words beside each `uncoverable`, and F8-D2's mapping test: each `attestation: <n>` naming an entry the walkthrough holds, its `quote` that entry's `claim` and its `line` that entry's `line` (the controller's ruling R-q on Task 4.5's re-review 2), the quote standing on that line, no entry named twice, and no other coverage entry carrying both its `quote` and its `line` (the ruling on that task's re-review 3, its Minor 2);
- step 4, the recorded-answers question (:552): each attested entry's claim and basis, and each attestation `differs` text;
- step 5 (`walk-new` with the block in `compose`, `walk-attest` in `extend`);
- the attestation questions after the last step question and before the images (*Exact copy*);
- step 8's move test (F8-D6), and the *Can't tell* end: `edit --from drafted --status drafted --block claims-unresolved`, a record commit holding the walkthrough and the backlog, and the report's line;
- *The prepare* (the attestations checklist), and its step 1 (:860), its label among them;
- the report's *Walk* section (:1143), its labels among them, the next step (:1178), the feedback handoff's events (:1199), the follow-ups (:1215), and the invariants (:1243, :1255) (*Exact copy*, F8).
- the readers of Task 4.4's two added keys: *Take* asks again each entry `walk-check`'s `attestation_differs_no_observed` lists (R-j, EC:226); and the results a walk clears — DV:562's and DV:876's "the steps its `cleared` names" and the report's "the results the stamp cleared" (:1164) — take `walk-stamp`'s `cleared_attestations` beside `cleared` (R-k). *(Amended 2026-12-12 by the controller, after Task 4.4's re-review 1.)*

- [ ] **Step 1: Edit. Step 2: Traces:**
  - **T-T1:** a how-to with one sentence of why. Its steps are walked and the sentence attested.
  - **T-T2:** class 4 and class 5 claims. The unresolved exit, as today, the remedy named.
  - **T-T3:** *Not true*. The claim rewritten (through Task 4.7's apply).
  - **T-T4:** *Can't tell*. The record commit with the token; `--next` passes the unit over; the token cleared, the next run asks only that claim.
  - **T-T5:** *Stop* during the attestations, then *Take these answers*. Only the unanswered entries are asked.
  - **T-T6:** a return mapping `attestation: 2` to a claim whose line lacks entry 2's `claim`. Unusable, nothing written.
  - **T-T6b (R-o):** a return mapping `attestation: 2` from a quote that stands on the line holding entry 2's `claim` but is not that claim. Unusable, nothing written. *(Amended 2026-12-12 by the controller's ruling R-o on Task 4.5's review, its C1, as T-T6c.)*
  - **T-T6c (R-o):** two coverage entries naming `attestation: 1`. Unusable.
  - **T-T6d (R-q):** a page holding one attestable sentence on two lines, the walkthrough holding an answered entry for each, its `claim` that sentence and its `line` that claim's line. Each claim maps to the entry of its own line, the return is usable, and no answer is asked again. *(Amended 2026-12-12 by the controller's ruling R-q on Task 4.5's re-review 2, which supersedes ruling R-p's T-T6d, a return refused for mapping one of the two.)*
  - **T-T6e (R-q):** the same page, the return mapping the two claims to each other's entries. Unusable, nothing written. *(Added 2026-12-12 by the same ruling.)*
  - **T-T6f:** a page whose one table row holds the same attestable quote twice, and a walkthrough holding two entries whose `claim` is that quote and whose `line` is that row's line. A return mapping each of the two claims to one of the two entries: unusable, nothing written. A return leaving both unmapped, each `uncoverable` with its `class`: usable, and both are asked. *(Added 2026-12-12 by the controller's ruling on Task 4.5's re-review 3, its Minor 2.)*
  - **T-T7:** `--prepare`, a hand-recorded `attested` taken; one with no basis asked again; a hand-recorded `differs` with no observed text asked again, as `walk-check`'s `attestation_differs_no_observed` lists it (R-j).
  - **T-T8:** a page changed since the stamp. Every attestation result is cleared and asked again; an entry whose claim left the page is never asked.
  - **T-T9:** a marked claim the map leaves out. Still the unresolved exit.
  - **T-T13 (R-B7):** `extend` on a walkthrough whose page gained one sentence of why and no walkable claim: the composer appends no step and maps the claim attestable; the composed-steps question is asked, naming one attestation entry to append and no step, its array the entries' pair, *Write these entries and walk*; *Cancel* writes nothing; answering to write appends the entry alone, and the claim is asked after the walk.
  - **T-T14 (R-B4):** the return test's write condition and its file check, on six held files: `compose`, every entry attestable and `steps: []` — held, the spec written with no step; `compose`, one entry `other-role` — `write`, nothing written; `extend`, nothing appended and one new attestable entry — held; `extend`, nothing appended and nothing new — no spec written, as today; and two more (I2): `extend`, `steps_now: []`, `attestations_now: [1]`, one step returned — held, `appended: [1]`; the same with `attestations_now: []` — `file`.
- [ ] **Step 3: Gates. Step 4: Commit:** `feat(doc-d-g1): /docs-verify asks the walker to attest each claim no walk can observe, and ends a walk at Can't tell with its token`.

### Task 4.7: The apply, the commit and the readers of a stepless walkthrough (F8-D2, F8-D5, F8-D7) [security-sensitive]

**Files:**
- `commands/docs-verify.md`: Phase 6's apply brief (`answers.attestations`); Phase 10's `walk-attest --prune --keep` with F7-D5's verbs and paths, its `--keep` written by a program from both parts of the keep list — every entry a coverage entry of the run's return names by `attestation: <n>`, and every entry in the return-test program's `attestations_appended` (`anew`) — so the prune never removes an entry its own run appended *(amended 2026-12-12 by the controller's ruling on Task 4.5's re-review 4, its out-of-scope observation; pinned by T-T12b)*, and `DOCS_VERIFY_WALK_WRITE`'s walk-verb route widened to `walk-attest --prune` and its second form's bracket to `<retarget | removal | prune>` — at every occurrence in DV of `<retarget | removal>` and `<walk-retarget | walk-remove>`, at DV:69, DV:1102 and DV:1169, each as *Exact copy* F7's Task 4.7 bullet says (*Exact copy*, F7). *(Amended 2026-12-12 by the controller's ruling on Task 4.3's re-review, its new Minors 1 and 7: every site named, where this line named two, and this line's own note.)*
- `references/docs-iteration/unit-brief.md`: §2.1 (`coverage` carries `steps` or `attestation`; `answers.attestations`), §3.4 (validation, its line UB:186 by *Exact copy*, F8, and apply, F8-D7) and §4.6 — each edit around the span `states_definition_pinned` holds, as in Task 4.3.
- `references/finish-and-handoff.md`: §6.3 step 1 (:178), the *Can't tell* record commit's paths; §6.6 (:226), each attested claim and its basis, and the token (*Exact copy*, F8).
- `references/docs-audit/backlog-format.md` §3 (:113), and §4 (:148) with the *Can't tell* end and its way out; :119 and :132 (*Exact copy*, F8).
- `commands/docs-write.md`: reads a stepless walkthrough as data for a `missing` unit; a `captured` unit's walkthrough (unit test 7, DW:103) still requires a step (DW:109).
- `commands/docs-capture.md`:1508, :1730 and :1960 (*Exact copy*, F8; DC:1700 and :1924 at plan time).

- [ ] **Step 1: Edit. Step 2: Traces:**
  - **T-T10:** a pure-rationale `explanation` page. The composed-steps question shows the entries' array, *Write these entries and walk*; a walkthrough of no step; its claims attested; the apply passes validation and removes each claim's marker; the unit `verified`; the page-level marker removed; the report and the draft list each attested claim; the commit message holds none.
  - **T-T11:** `walk-append` onto a walkthrough of no step, end to end.
  - **T-T12:** the design's fixture: a walk that retargets a step and attests a claim, ended by *Stop* and resumed.
  - **T-T12b:** the keep list. A run appends entry 3 for an attestable claim no entry states, and the walker answers *Yes*; entry 2, whose claim has left the page, is named by no coverage entry, and the run did not append it. The verify commit's `walk-attest --prune` keeps entry 3 with its `attested` result, and entry 1, which a coverage entry names, unchanged; it removes entry 2. *(Added 2026-12-12 by the controller's ruling on Task 4.5's re-review 4, its out-of-scope observation.)*
- [ ] **Step 3: Gates. Step 4: Commit:** `feat(doc-d-g1): an attested claim is applied as a confirmed one, its basis in the draft and never in a commit message`.

### Task 4.7b: `release-drafts` reads list items and block quotes, and keeps two drafts apart on a page (F9-D1 to F9-D4, F9-D6) [security-sensitive]

*Added 2026-12-12 by the maintainer's decision MD10, with the controller's rulings on its draft's review and re-review. Runs on both forms of batch 4, since F9 depends on neither F7 nor F8: after Task 4.7 on the F8 form, and after Task 4.3 where F8-D3's stop fires. *Part 5* below is the probes' results in the last draft, `.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/oc-draft-v3.md`, which Step 3 copies into the harness as `draft_v3.txt`.*

*Amended 2026-12-13 by the controller's ruling R-BQ (`oc-blankq-brief.md`): the prototype read a line blank after its block quote markers by its indentation, and so closed a list item that holds a block, with the fence inside it, where CommonMark continues them (F9's dated line). The model now tests each container on the line's rest, and keeps every open quote's index to stay linear. The fixture block gains five rows and the guard's fifth text, still in the cases it had, so the counts stay 309 and 298. Step 4 gains the fix's mutants. Step 3's runs were re-taken into `oc-oracle/out6/`, with generators that write such lines; `task_fx3.py` now reads its fixture block from this plan.*

**Files:**
- `plugins/docs-workflows/scripts/backlog-lines.py`:
  - F9-D6: `_RdBlocks` (new), `_rd_tag`, `_rd_outline`, `_rd_drafts`, `_rd_joins` (new), `_rd_entry` and `OUTLINE_REASONS`;
  - `_rd_para`, `RN_MARKERS_RE` and `RN_INDENTED_RE` removed; `RN_BREAK_RE` and `RN_SETEXT_RE` lose their ` {0,3}`;
  - the docstring's `release-drafts` paragraph, its `--version-index` body sentence (BL:783 at `cf8d07c8b`), and `_rd_entry`'s and `_rd_drafts`' docstrings (*Exact copy*, F9);
  - the self-test.
- `plugins/docs-workflows/commands/docs-write.md`:
  - :202, its tuple becoming `("before-version", "version-text", "section", "level", "fence", "comment", "html", "nested")`. It changes in this task, because `release_drafts_outline_refused` pins it to `OUTLINE_REASONS`;
  - :659, the release page's build-failure line (*Exact copy*, F9).

**Interfaces:**
- **The read order is unchanged:** entries and sizes, then each blob, then each file's outline, in `--path`'s order. No refusal is added after the outlines: the listing, `--title` and `--version-index` refuse exactly the same files.
- **`_RdBlocks()`** is the model. `step(n, text)` reads line `n`; `steps` is its counter; `tail()` is F9-D4's tail. It keeps the index of every open block quote, outermost first (`quotes`), beside the outermost's (`quote`), and a line counts the quotes it continues, so that a line blank past them (`>` alone, `> ` and spaces) reads the containers below them as a blank line in one step (F9-D1; the ruling R-BQ). The prototype at `.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/oc-oracle/cm.py` (Step 3) is the reference the readers and the mutant pass measured; adapt it to BL's names and style. The model before R-BQ is `cm_v5_pre_blankq.py` beside it, for the record.
- **`_rd_drafts(data, start, end)`** yields `(key, draft, head, tail)`: `head` is the draft's first line's text, and `tail` is `_RdBlocks.tail()` after its last line that is not blank. It steps a fresh model over the section's span, as `_rd_outline` does. A draft whose tail is `("fence",)` runs on to the last blank line before the next scope comment, marker or the section's end; every other draft ends at its last line that is not blank.
- **`_RdBlocks.tail()`** is `("fence",)` where the stack is not empty, no block quote is open (the outermost quote's index is `None`) and the open leaf is a fence; else the list, code or `None` state of F9-D4. It reads no more of the stack than `stack[0]` and `stack[1]`.
- **`_rd_joins(tail, head)`** returns `"F"` where `tail` is `("fence",)`, whatever `head` is; otherwise `"J1"`, `"J2"`, `"J3"` or `None`, by F9-D4:
  - J1: `tail` is a list whose column is not `None`, and `head`'s indentation in columns is at least that column;
  - J2: a fresh `_RdBlocks` stepped over `head` opens, as its outermost container, a list of `tail`'s kind;
  - J3: `tail` is `("code",)` and `head` is indented four columns or more.
- **`_rd_entry`** keeps each section's previous tail across parts and files. For a draft after that section's first, where `_rd_joins` returns J1, J2 or J3, it appends `b"\n<!-- -->\n"` before the `b"\n"` it already writes before the draft; where it returns `"F"`, it appends `b"<!-- -->\n"` instead. Once every file is read, for each section with drafts before the body's last section, where `_rd_joins(<its last draft's tail>, None)` is `"F"`, it appends `b"<!-- -->\n"` to that section's body, before the next section's blank line and heading. It counts no line.
- **Exit codes and prints are unchanged**, save the reason word `nested`.

- [ ] **Step 1: The failing cases: 2 new, 3 extended.** `F`, `H`, `S`, `SUP` and `V1`/`V2` are as below. A row's file is read alone, by its path; one repository may hold every row's file, at `specifications/PRD-<i>/release-notes.md`.
  - A list `want` is the listing's version headings, by `_drafts_ok`.
  - A tuple `want` is `_drafts_refused`'s `{"refused": "outline", "path": <its path>, "line": <line>, "reason": <reason>}`.
  - A body is exact by `_drafts_body(..., index=1)`, with `sections` Fixes 1 unless noted.

```python
F = "`" * 3
H = RD_TITLE + "\n# 1.0\n\n## Fixes\n\n"          # the next line is line 7
S, SUP = _scope_line, RD_SUPERSEDED
V1, V2 = ["1.0"], ["1.0", "2.0"]
def R(line, reason):
    return ("refused", line, reason)

# NEW release_drafts_containers (F9-D1, F9-D2): the model's rules, TF's cases, CRLF, depth and the step guard.
ROWS = [  # the review's 44 rule rows: (name, data, want)
 # a list item's content column and its continuation
 ("an item continues at its content column", H + "- a\n  # 2.0\n", V1),
 ("and not one column short of it", H + "- a\n # 2.0\n", V2),
 ("the marker's own indentation counts", H + " - a\n  # 2.0\n", V2),
 ("an ordered marker's width counts", H + "10. a\n   # 2.0\n", V2),
 ("four spaces after the marker are the item's", H + "-    a\n\n  # 2.0\n", V2),
 ("five or more leave the content column at the marker's width plus one", H + "-     a\n  # 2.0\n", V1),
 ("an empty item's content column is the marker's width plus one", H + "-   \n  # 2.0\n", V1),
 ("an empty item ends at a blank line", H + "-\n\n  # 2.0\n", V2),
 ("an item holding a block goes on past a blank line", H + "- a\n\n  # 2.0\n", V1),
 # what opens a list item
 ("a marker needs a space, a tab or the line's end after it", H + "-a\n  # 2.0\n", V2),
 ("an ordered marker holds at most nine digits", H + "1234567890. " + S("PRD-1"), V1),
 ("nine digits open an item", H + "123456789. " + S("PRD-1"), R(7, "nested")),
 ("an ordered item interrupting a paragraph is numbered 1", H + "a\n2. b\n   # 2.0\n", V2),
 ("one numbered 1 interrupts it", H + "a\n1. b\n   # 2.0\n", V1),
 ("an empty item interrupts no paragraph", H + "a\n*\n  # 2.0\n", V2),
 ("a marker four columns in opens no item", H + "    - " + S("PRD-1"), V1),
 ("a thematic break is no list item", H + "* * *\n  # 2.0\n", V2),
 # lazy continuation
 ("a lazy line continues the paragraph and closes nothing", H + "- a\nlazy\n  # 2.0\n", V1),
 ("no lazy line where the leaf is no paragraph", H + "- " + F + "\nx\n  # 2.0\n", V2),
 ("a whole tag alone on a lazy line opens no block", H + "> a\n<custom>\n# 2.0\n", V2),
 ("a setext underline on a lazy line is the paragraph's text", H + "> a\n===\n<custom>\n# 2.0\n", V2),
 # block quotes
 ("a quote's > takes one space after it", H + S("PRD-1") + ">    <!-- a note\n> -->\n", R(8, "comment")),
 ("and one only", H + S("PRD-1") + ">     <!-- a note\n", V1),
 ("a continuing quote's > takes one space too", H + S("PRD-1") + "> a\n>\n>    <!-- a note\n> -->\n", R(10, "comment")),
 ("a > four columns in opens no quote", H + S("PRD-1") + "    > <!-- a note\n", V1),
 ("a > four columns in continues no quote", H + S("PRD-1") + "> <div>\n    > # x\n", V1),
 # tabs
 ("a tab is four columns: indented code", H + "\t# 2.0\n", V1),
 ("a tab after a bullet is the item's padding", H + S("PRD-1") + "-\t<!-- a note\n", R(8, "comment")),
 ("two tabs after a bullet leave indented code", H + S("PRD-1") + "-\t\t<!-- a note\n", V1),
 ("a tab after > gives one column to the quote", H + S("PRD-1") + ">\t<!-- a note\n", R(8, "comment")),
 ("two tabs after > leave indented code", H + S("PRD-1") + ">\t\t<!-- a note\n", V1),
 ("a tab stop is every four columns", H + "-\ta\n  # 2.0\n", V2),
 ("a tab the quote's > takes one column of leaves two", H + S("PRD-1") + ">\t   <!-- a note\n", V1),
 ("and one more space after it still opens a block", H + S("PRD-1") + ">\t <!-- a note\n", R(8, "comment")),
 ("a tab after a quote's space runs to the next stop of four", H + S("PRD-1") + "> \t<!-- a note\n", R(8, "comment")),
 # leaves
 ("a fence closes on its own character", H + F + "\n~~~\n# 2.0\n" + F + "\n", V1),
 ("a fence's closing line sits past at most three columns", H + F + "\n    " + F + "\n# 2.0\n" + F + "\n", V1),
 ("a backtick fence's info string holds no backtick", H + F + " a`b\n# 2.0\n", V2),
 ("a fence four columns in opens none", H + "    " + F + "\n# 2.0\n", V2),
 ("a heading four columns in is none", H + "    # 2.0\n", V1),
 ("a raw HTML block four columns in is none", H + "    <div>\n# 2.0\n", V2),
 ("indented code interrupts no paragraph", H + "a\n    b\n<custom>\n# 2.0\n", V2),
 ("indented code is no paragraph", H + "    a\n<custom>\n# 2.0\n", R(8, "html")),
 ("a setext underline ends its paragraph", H + "a\n===\n<custom>\n# 2.0\n", R(9, "html")),
]
ROWS += [  # the blank-line rule's quote index: the two survivors of the 44, and the outermost quote's index
 ("a blank line ends a block quote", H + S("PRD-1") + "> <pre>\n\n> </pre>\n", R(8, "html")),      # b3: read
 ("a quote closed earlier leaves no mark on a blank line", H + S("PRD-1") + "> q\n- a\n\n  # 2.0\n", V1),  # b3: V2
 ("an inner quote's end leaves the outer one's index", H + S("PRD-1") + "> > a\n> <pre>\n\n> </pre>\n", R(9, "html")),  # b3: read
 ("c6", H + "1. item\n2.\n<br>\n# 2.0\n", R(9, "html")),                    # TF's c6; b3: read, V2
 ("c7", H + "- <div>\n  # A note\n\n## Fixes\n", R(7, "html")),             # TF's c7; b3: read
 ("10,000 block quotes on one line", H + S("PRD-1") + "> " * 10000 + "x\n", V1),   # no recursion
]
ROWS += [  # R-BQ: a line blank after its quote markers is a blank line to the containers below them
 ("a fence goes on in its item past a line blank after its quote marker",
  H + "> - " + F + "\n> \n>   <!-- superseded by 2.0 -->\n", V1),                          # before R-BQ: R(9, "nested")
 ("an item goes on past a line blank after its quote marker",
  H + "> - " + F + "\n> \n>   a\nb\n2. c\n   # 2.0\n", V2),                                # before R-BQ: V1
 ("an empty item ends at a line blank after its quote marker",
  H + "> -\n>   \n>   " + F + "\n>  " + F + "\n> <!-- superseded by 2.0 -->\n", R(11, "nested")),  # before R-BQ: V1
 ("the next quote down ends at a line blank after the outer one's marker",
  H + "> - > " + F + "\n>\n>   > <!-- superseded by 2.0 -->\n", R(9, "nested")),
 ("a quote closed earlier leaves no index below the outer one",
  H + "> > a\n> - " + F + "\n> \n>   <!-- superseded by 2.0 -->\n", V1),                   # before R-BQ: R(10, "nested")
]
ROWS += [  # Task 4.7b's review: the rows its mutants #33 and X99 survived
 ("a heading four columns in on a paragraph's line is its text", H + "a\n    # b\n<custom>\n# 2.0\n", V2),
 ("and on a lazy line", H + "> a\n    # b\n<custom>\n# 2.0\n", V2),
 ("a heading four columns into a raw HTML block is its text", H + S("PRD-1") + "<div>\n    # 2.0\n", V1),
 ("four columns past its item's content too", H + S("PRD-1") + "- <div>\n      # 2.0\n", V1),
]
READ = [  # (name, data, body): listing V1, body exact, Fixes 1
 ("c1", H + "- " + F + "\n  # 2.0\n  " + F + "\n",                                    # b3: version-text at 9
  "## Fixes\n\n- " + F + "\n  # 2.0\n  " + F + "\n"),
 ("c2", H + "- " + F + "sh\n  ls\n  " + F + "\n",                                     # b3: fence at 9
  "## Fixes\n\n- " + F + "sh\n  ls\n  " + F + "\n"),
 ("c4", H + "- item\n\n  " + F + "\n  x\n" + F + "\n# 2.0\n" + F + "\n",                # b3: version-text at 13
  "## Fixes\n\n- item\n\n  " + F + "\n  x\n" + F + "\n# 2.0\n" + F + "\n"),
 ("c8", H + S("PRD-1") + "- a\n  ## Fixes\n\n  #### Deep\n> # 2.0\n",                  # b3: level at 11
  "## Fixes\n\n- a\n  ## Fixes\n\n  #### Deep\n> # 2.0\n"),
 ("a fence open at the file's end in an item", H + S("PRD-1") + "- a\n  " + F + "\n  x\n",   # b3: fence at 9
  "## Fixes\n\n- a\n  " + F + "\n  x\n"),
 ("a tab item and a lazy quote line", H + S("PRD-1") + "-\ta\n\n\tb\n> a\nlazy\n",
  "## Fixes\n\n-\ta\n\n\tb\n> a\nlazy\n"),
 ("CRLF", H + S("PRD-1") + "- " + F + "sh\r\n  # 2.0\r\n  " + F + "\r\n> <!-- a note -->\r\n",  # b3: version-text at 10
  "## Fixes\n\n- " + F + "sh\r\n  # 2.0\r\n  " + F + "\r\n> <!-- a note -->\r\n"),
]
C3 = H + "- item\n  " + F + "\n# 2.0\n\n## Fixes\n\nb\n"                                # TF's c3; b3: fence at 8
#   listing V2; index 1 body "## Fixes\n\n- item\n  " + F + "\n"; index 2 body "## Fixes\n\nb\n".
C5 = (RD_TITLE + "\n# 1.0\n\n## Feature updates\n\n" + S("PRD-1") + "- " + F + "sh\n  ls\n  " + F
      + "\n\n## Fixes\n\n" + SUP + "old\n" + S("PRD-2") + "Fixed b.\n\n" + F + "\nc\n" + F + "\n"
      + S("PRD-3") + "- " + F + "sh\n  ls\n  " + F + "\n")
#   TF's c5: batch 3 reads it as one Feature updates draft, ## Fixes, the marker, "old" and two scope comments
#   inside it. Now: listing V1; sections Feature updates 1, Fixes 2; body
#   "## Feature updates\n\n- " + F + "sh\n  ls\n  " + F + "\n\n## Fixes\n\nFixed b.\n\n" + F + "\nc\n" + F
#   + "\n\n- " + F + "sh\n  ls\n  " + F + "\n"
GUARD = ["- + " * 2000 + "x", "- + " * 1000 + "x\n" + "\n" * 20000,
         "> " * 100000 + "x\n" + "x\n" * 100000, "- " * 2000 + "x\n" + " " * 4000 + "y",
         "> " + "- + " * 1000 + "x\n" + ">\n" * 20000]
#   the step guard: for each text, a fresh _RdBlocks() stepped over text.split("\n") (n from 1); after each line,
#   its steps so far at most 32 * len(text), the whole text's length. Steps: one per line; one per open container
#   a line that is not blank tries to continue, the first it fails included, or the first whose turn finds the
#   line's rest blank; one more on a blank line or on such a blank rest; one per pass of the block-start loop; one
#   per character each cursor scan reads, the one it stops at included; and one per character a line's text is
#   copied out. The prototype gives 1.00, 3.50, 1.50, 1.50 and 3.27 steps per byte; a blank-line stack walk gives
#   3,335.89 on the second, a slice per marker 2,001.75 on the first (and 170.32 on the second), a cursor that
#   rescans per container 1,002.13 on the fourth, and a walk of the containers after a blank rest 1,820.83 on the
#   fifth. Checked after each line, a form past the bound fails at the line that crosses it: the walk at line 192
#   of the second, the slice at line 1 of the first, the rescan at line 2 of the fourth, and the blank-rest walk
#   at line 352 of the fifth.

# NEW release_drafts_separator (F9-D4): one file each, each draft after its own scope comment (PRD-1, PRD-2, ...
# in order), a draft opening with SUP taking none; body exact by _drafts_body, Fixes the live drafts' count.
SEP = "\n<!-- -->\n"   # with the "\n" before each draft: a blank line, <!-- -->, a blank line
FSEP = "<!-- -->\n"   # after a draft whose fence its list item leaves open: <!-- --> directly, then a blank line
WRITTEN = [  # (drafts, the body after "## Fixes\n\n")
 (["- Fixed a.\n", "  more\n"], "- Fixed a.\n" + SEP + "\n  more\n"),                        # J1
 (["- a\n  " + F + "\n  code\n", "  text\n"], "- a\n  " + F + "\n  code\n" + FSEP + "\n  text\n"),  # a fence open
 (["- a\n  " + F + "\n  code\n", "Fixed b.\n"], "- a\n  " + F + "\n  code\n" + FSEP + "\nFixed b.\n"),  # whatever follows
 (["- a\n  - b\n    " + F + "\n    code\n", "- c\n"], "- a\n  - b\n    " + F + "\n    code\n" + FSEP + "\n- c\n"),
 (["- a\n  " + F + "\n  code\n\n\n", "Fixed b.\n"], "- a\n  " + F + "\n  code\n\n\n" + FSEP + "\nFixed b.\n"),  # its blank lines
 (["- a\n  " + F + "sh\n  ls\n\n", SUP + "old\n", "Fixed b.\n"], "- a\n  " + F + "sh\n  ls\n\n" + FSEP + "\nFixed b.\n"),
 (["- a\n  1. b\n", "- c\n"], "- a\n  1. b\n" + SEP + "\n- c\n"),                           # J2: the outermost list's kind
 (["- Fixed a.\n", SUP + "old\n", "  new, indented\n"], "- Fixed a.\n" + SEP + "\n  new, indented\n"),  # across a note
 (["- a\n\n      code\n", "    x\n"], "- a\n\n      code\n" + SEP + "\n    x\n"),              # J1
 (["1. a\n2. b\n", "1. c\n"], "1. a\n2. b\n" + SEP + "\n1. c\n"),                             # J2
 (["-\n", "- b\n"], "-\n" + SEP + "\n- b\n"),                                                # J2 after an empty item
 (["- a\n", " - b\n"], "- a\n" + SEP + "\n - b\n"),                                          # J2, marker indented
 (["    code a\n", "\tcode b\n"], "    code a\n" + SEP + "\n\tcode b\n"),                     # J3
 (["- a\n", "- b\n", "- c\n"], "- a\n" + SEP + "\n- b\n" + SEP + "\n- c\n"),
 (["- Fixed a.\r\n", "  more\r\n"], "- Fixed a.\r\n" + SEP + "\n  more\r\n"),                  # CRLF
 (["- a\n* b\n", "* c\n"], "- a\n* b\n" + SEP + "\n* c\n"),                                   # the outermost open list's kind
 (["Fixed a.\n\n- b\n", "  more\n"], "Fixed a.\n\n- b\n" + SEP + "\n  more\n"),
]
NONE = [  # joined by "\n" alone: the body after "## Fixes\n\n" is "\n".join(drafts)
 ["- a\n", "* b\n"], ["1. a\n", "1) b\n"], ["- a\n", "1. b\n"], ["1. a\n", "  b\n"], ["> - a\n", "  b\n"],
 ["-\n", "  b\n"], ["- a\n- b\n", "Fixed c.\n"], ["    code a\n", "Fixed c.\n"], ["Fixed a.\n", "    code b\n"],
 ["- a\n", "### T\n"], ["- a\n", "- - -\n"], ["- a\n* b\n", "- c\n"], ["    code a\n", "   text\n"],
 ["- a\n  1. b\n", "1. c\n"],                    # not the nested list's kind
 [">     code a\n", "    code b\n"],               # indented code inside a block quote is no code tail
 ["- > " + F + "\n  > code\n", "Fixed b.\n"],      # a fence inside a block quote: the blank line ends the quote
 ["- a\n  " + F + "\n  code\n"],                  # a fence open in the body's last draft: nothing follows it
 ["- a\n", "Fixed b.\n  more\n"],  # Task 4.7b's review (X103): a draft's head is its first line, never its last
]
FX = (RD_TITLE + "\n# 1.0\n\n## Breaking changes\n\n" + S("PRD-1") + "- a\n  " + F + "\n  code\n\n## Fixes\n\n"
      + S("PRD-2") + "Fixed b.\n")
#   Breaking changes 1, Fixes 1; body "## Breaking changes\n\n- a\n  " + F + "\n  code\n\n" + FSEP
#   + "\n## Fixes\n\nFixed b.\n": the separator before the next section's heading too.
XA = H + S("PRD-1") + "- Fixed a.\n"
XB = "# Release notes — PRD-2 slug\n\n# 1.0\n\n## Fixes\n\n" + S("PRD-2") + "  Fixed b, indented.\n"
#   [RD_A, RD_B]: Fixes 2, body "## Fixes\n\n- Fixed a.\n" + SEP + "\n  Fixed b, indented.\n";
#   [RD_B, RD_A]: Fixes 2, body "## Fixes\n\n  Fixed b, indented.\n\n- Fixed a.\n".
PERV = (RD_TITLE + "\n# 1.0\n\n## Fixes\n\nFixed.\n\n# 2.0\n\n## Fixes\n\n" + S("PRD-1") + "- a\n"
        + S("PRD-2") + "  b\n")
#   index 1 body "## Fixes\n\nFixed.\n"; index 2 body "## Fixes\n\n- a\n" + SEP + "\n  b\n".
OTHER = (RD_TITLE + "\n# 1.0\n\n## Breaking changes\n\n" + S("PRD-1") + "- a\n\n## Fixes\n\n" + S("PRD-2") + "  b\n")
#   Breaking changes 1, Fixes 1; body "## Breaking changes\n\n- a\n\n## Fixes\n\n  b\n".
YA = H + S("PRD-1") + "- Fixed a.\n\n## Breaking changes\n\n" + S("PRD-2") + "Gone.\n"
YB = "# Release notes — PRD-2 slug\n\n# 1.0\n\n## Fixes\n\n" + S("PRD-3") + "  Fixed c, indented.\n"
#   [RD_A, RD_B]: each section's own tail. Breaking changes 1, Fixes 2; body
#   "## Breaking changes\n\nGone.\n\n## Fixes\n\n- Fixed a.\n" + SEP + "\n  Fixed c, indented.\n".

# EXTENDED release_drafts_outline_refused: four rows join its loop (path RD_A)
NESTED = [
 (H + S("PRD-1") + "- a\n  " + S("PRD-2") + "  b\n", 9, "nested"),
 (H + S("PRD-1") + "> " + SUP + "> old\n", 8, "nested"),
 (H + "- " + S("PRD-1") + "x\n", 7, "nested"),
 (H + "1. <!-- release-note scope: PRD-1 2026-12-01\n   stage: dev\n   -->\n", 7, "nested"),
]
# _eq(seen, set(OUTLINE_REASONS)) now holds eight words; DW's tuple pin stands, now with "nested".

# EXTENDED release_drafts_html_comment: refused "comment"
COMMENT = [
 (H + S("PRD-1") + "- a\n  <!-- a note\n  -->\n", 9),            # closed inside its item: the accepted over-refusal
 (H + S("PRD-1") + "1.  a\n\n    <!-- a note\n    -->\n", 10),  # b3: read
 (H + S("PRD-1") + "> <!-- a note\n> -->\n", 8),                # b3: read
 # Task 4.7b's review (X100): inside another raw HTML block, the accepted over-refusal, which no reader shares
 (H + S("PRD-1") + "<div>\n<!-- a note\n-->\n", 9),
 (H + S("PRD-1") + "- <div>\n  <!-- a note\n  -->\n", 9),  # and in an item
]
# read: H + S("PRD-1") + "- a <!-- after text -->\n- <!-- a note -->\n"
#   -> body "## Fixes\n\n- a <!-- after text -->\n- <!-- a note -->\n"

# EXTENDED release_drafts_html_block: refused "html"
HTML = [
 (H + S("PRD-1") + "- <div>\n  # 2.0\n", 8),
 (H + S("PRD-1") + "> <div>\n> " + S("PRD-2"), 8),
 (H + S("PRD-1") + "> <pre>\n> x\n", 8),                          # type 1 open at the file's end in a quote
 (H + S("PRD-1") + "- <script>\n  x\n" + S("PRD-2") + "Fixed b.\n", 8),   # ended by its item
 (H + S("PRD-1") + "> <textarea>\n\nFixed b.\n", 8),              # ended by the quote's end
]
# read: H + S("PRD-1") + "- <details>\n  <summary>x</summary>\n\n  body\n  </details>\n"
#   -> body "## Fixes\n\n- <details>\n  <summary>x</summary>\n\n  body\n  </details>\n"
# read: H + S("PRD-1") + "> <pre>\n> x\n> </pre>\n" -> body "## Fixes\n\n> <pre>\n> x\n> </pre>\n"
```

  *(Amended 2026-12-13 by the controller's ruling on Task 4.7b's review (`task-4.7b-review.md`): mutant #33, killed in the prototype's pass only by an assertion in `outline.py`, and the review's mutants X99, X100 and X103 against F9's new code, each get a row; X100's pins batch 3's accepted over-refusal, which the readers do not share.)* The block gains seven rows, in the cases it had, so the counts stay 309 and 298: four in a third `ROWS +=` block (#33's two and X99's two), two in `COMMENT` (X100's) and one in `NONE` (X103's, in `NONE`'s draft form, each draft's scope comment added as for every entry there).

  Run: FAIL on the two new cases, and on the new rows of the three extended ones.
- [ ] **Step 2: Implement** F9-D6, DW:202 and DW:659. **Run:** expect `selftest: 309 passed`: 307 after Tasks 4.4 and 4.4b, plus 2. Where F8-D3's stop fires, expect 298: 296 plus 2.
- [ ] **Step 3: The readers' run (F9-D7), at review time, by the task's reviewer, with nothing committed.**
  - **The harness.** It sits at `.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/oc-oracle/`, which is gitignored and never committed.
    - It was copied there when F9 was inserted into the design and the plan (2026-12-13), not at this task's dispatch, since a reboot clears the drafting probe's scratchpad. Each file keeps its name and its path under its source directory:
      - from `/tmp/claude-1000/s/169491817995/scratchpad/ocd/` to `.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/oc-oracle/`: `cm.py`, `outline.py`, `bl.py`, `oracle_check.py`, `rows_run.py`, `task_fx3.py`, `draft_v3.txt` (whose fixture block `task_fx3.py` read until R-BQ, when it began to read this plan's), `sep_check3.py`, `nostrip.py`, `three2.py`, `cmjs_three.py`, `fuzz2.py` (which `refusal_check2.py` reads), `fuzz3.py`, `cmjs_check3.py`, `refusal_check2.py`, `ordinary.py`, `selftest_mut2.py`, `selftest_base.py`, `mut3.py`, `timing4.py`, `timing5.py`, `timing6.py`, `guard3.py`, `guard3b.py`, `gmut/walk/cm.py`, `gmut/slice/cm.py`, `gmut/rescan/cm.py`, `cm3/cmjs.py`, `cm3/cmjs.js`, `cm3/cmsig.js`, `cm3/cmsig_ns.js`, `timing7.py`, `t_sections.py`, `t_pairs.py`, `t_slowest.py`, `v2run.py`, `v2proto/cm.py`, `v2proto/outline.py`, `v2proto/bl.py`, `v3ncrun.py`, `v3nocarry/cm.py`, `v3nocarry/outline.py`, `v3nocarry/bl.py`, and every file of `out4/`, the results Part 5 cites;
      - from `/tmp/claude-1000/s/169491817995/scratchpad/ocr/` to the same directory: `rows.py` and `rq.py`;
      - written there by R-BQ (2026-12-13), with `cm.py` fixed in place:
        - the model before the fix, `cm_v5_pre_blankq.py`;
        - the four quadratic forms in `gmut/`, re-derived from the fixed `cm.py`: `walk`, `slice`, `rescan`, and `blankq`, the walk of the containers after a line's blank rest. Their earlier copies are in `gmut_v5_pre_blankq/`;
        - `qbcount.py`, `body_flags.py`, `refusal_cmjs.py` and `cm3/blocks.js`;
        - a `_v5_pre_blankq.py` copy of each script R-BQ changed: `fuzz2.py`, `fuzz3.py`, `three2.py`, `ordinary.py`, `task_fx3.py`, `guard3.py`, `guard3b.py`, `timing4.py`, `timing7.py` and `mut3.py`;
        - `out6/`, the results R-BQ re-took.
    - One `sed` over the copies, save `draft_v3.txt`, which stays the draft byte for byte, then rewrote `/tmp/claude-1000/s/169491817995/scratchpad/ocd` and `/tmp/claude-1000/s/169491817995/scratchpad/ocr` to that directory's absolute path, `/tmp/claude-1000/s/169491817995/scratchpad/fw3/oracle` to `<oc-oracle>/readers/py`, and `/tmp/claude-1000/s/169491817995/scratchpad/cmjs/node_modules/commonmark` to `<oc-oracle>/readers/js/node_modules/commonmark`.
    - For the shipped code, `outline.py` is replaced by an adapter that imports the worktree's `backlog-lines.py` by path (`importlib.util.spec_from_file_location`). It exposes `rd_outline`, `rd_drafts`, `joins` and `rd_entry` over `_rd_outline`, `_rd_drafts`, `_rd_joins` and `_rd_entry`, and rebuilds the trace (each draft's first line in the body) from `_rd_drafts`' yields. `cm.py` is replaced the same way, by one that exposes `Model` over `_RdBlocks`, its `steps`, `step` and `tail()`.
  - **The readers**, under `oc-oracle/readers/`, copied there with the harness from the drafting probe's installs, which these commands make:
    - `python3 -m pip install --no-deps --target <oc-oracle>/readers/py markdown-it-py==4.3.0 mdurl==0.1.2`;
    - pandoc 3.12.1, from its release archive, on `PATH`;
    - `npm install --prefix <oc-oracle>/readers/js --ignore-scripts commonmark@0.31.2`, with node from nvm (`export NVM_DIR="$HOME/.config/nvm"; . "$NVM_DIR/nvm.sh"`).

    Every Python run uses `python3 -I -B`, with each directory put on `sys.path` by absolute path.
  - **The runs**, each on fresh seeds, with their figures in the report:
    - `three2.py <seed> 20000` and `cmjs_three.py <seed> 20000`, two seeds: every accepted body agrees with all three readers, save a divergence where the other reader or commonmark.js agrees with the model (M1, M2, pandoc's lone tag); commonmark.js differs on none.
    - `sep_check3.py`: every separator row exact, and each draft rendering on the page as in its file in both readers, no trailing whitespace stripped.
    - `fuzz3.py` and `cmjs_check3.py <seed> 20000 lines | drafts | nocont`, two seeds for each of `lines` and `drafts` and one for `nocont`, comparing with no code block's or HTML block's trailing whitespace stripped (`nostrip.py`; `STRIP=1` restores revision 2's comparison):
      - 0 divergences from markdown-it-py outside the M0 to M4 shapes;
      - 0 body problems outside them;
      - per-draft render equality with the separator: 0 unequal in commonmark.js, and in markdown-it-py only in flagged departure shapes;
      - the detection cross-check, at every draft whose separator is not a fence tail's: 0 disagreements;
      - on `nocont`, every body batch 3's once its separator lines are removed, and no fence tail.
    - `refusal_check2.py <seed> 40000`: each refusal of `fence`, `comment`, `html` and `nested` confirmed by markdown-it-py at the line named, save in a departure shape that commonmark.js confirms (`refusal_cmjs.py <seed> 40000`).
    - `ordinary.py <seed> 3000`: 0 refusals, 0 divergences, 0 separators.
    - `timing7.py`, with `timing4.py` and `timing5.py` for the absolute figures: batch 3 run beside each shape, and each shape's time at twice its input at most 2.5 times its time at the input, the runs at the two sizes interleaved, best of five each. A shape over 2.5 is run again at its input, twice it and four times it, interleaved, batch 3 beside it, and fails only where both doublings cost more than 2.5 times: a quadratic step costs about 4 times at each, and the machine's load moved a single doubling to 3.07 in F9 and 3.03 in batch 3 alike (Part 5). No figure is held to Part 5's seconds, which move with the load.
    - `guard3.py` and `guard3b.py`: the guard's five texts within 32 steps per byte on the shipped model, and each of the four quadratic forms failing at least one of them.
    - The lines blank after their block quote markers, since R-BQ: `fuzz2.py`, `fuzz3.py` and `three2.py` write them (`>` alone, `>` and spaces, `> >`, inside lists, around fences and indented code) at the rate `QB_P`, 0.05 where it is unset, and `ordinary.py` in three of its shapes. `qbcount.py <generator> <seed> 20000` (`ordinary` with 3,000) counts, for each generator but `nocont`, which writes none, the lines on which the model before R-BQ leaves other containers or another leaf than the shipped one: at least 300 on each run's seed. One more seed of each of `three2.py`, `fuzz3.py` `lines` and `drafts`, and `refusal_check2.py` is run at `QB_P=0.4`, with its commonmark.js companion.
- [ ] **Step 4: The mutant pass, at review time, against the same harness.** `mut3.py`'s 94 mutants, re-derived for BL's names: the first review's 41 rule mutants; 13 of the blank-line rule, the quote index, the tail and J1 to J3; the re-review's 17 of the quote index, the cursor's cached run, the tail and the joins; 10 of the fence tail; and R-BQ's 13 of a line blank after its block quote markers: the line read as before R-BQ, the jump's target three ways and its bound by an empty item, the count of the quotes continued two ways, the quote index list kept through a truncate two ways and a push, the rest tested at the first container alone, the walk of the containers, and the step on a blank rest. Each is applied to a copy of BL, and the `release_drafts` and `release_page` cases are run.
  - Expected: every mutant killed, save the ten equivalents the prototype's pass names (Part 5, and `out6/mut3.txt` at R-BQ): indented code that does not continue on a blank line; the second indentation guard in the list-marker test; the cursor's cached run reused before its start; a list that closes with its item; the separator tested before a section's first draft too; the tail taken at blank lines too; a superseded note's tail; the fence tail at the top level too; blank lines carried past a marker; and the step not counted on a blank rest, which changes no outline and only lowers the step counter, which the guard bounds from above.
  - Name any other survivor, and add a row that kills it or say why it is equivalent.
  - *(Amended 2026-12-13 by the controller's ruling on Task 4.7b's review (`task-4.7b-review.md`).)* The review added 14 mutants of its own against F9's new code, group X, in its Step 4. After the review's fix round, every one of them is killed save X102, a fresh model not made at a `##` heading, which changes only `steps`, a counter production code never reads. The pass now runs the 94 and the 14, and expects every mutant killed save eleven equivalents: the ten above and X102. Mutant 33, a heading opened at four columns or more, is killed by the block's rows since that round; the prototype's pass killed it only by an assertion in `outline.py`.
- [ ] **Step 5: Traces (T-O):**
  - **T-O1:** `/docs-write` on a `release` unit whose drafts file holds a scope comment inside a bullet (`- a`, then `  <!-- release-note scope: PRD-2 2026-12-01 -->`).
    - Unit test 9's program (DW:202) admits the print, `"reason": "nested"`, and the run gives `DOCS_WRITE_RELEASE_SHAPE: <id>'s drafts at <path> are outside release-notes' outline at line <n> (nested) — correct that file in the specs repository, and run again.` (DW:223).
    - `--next` passes over the unit with that reason.
  - **T-O2:** a `release` unit whose version's drafts lie in two PRD folders' files. The first's last draft is `- Fixed a.`, and the second's first draft is `  Fixed b, indented.`.
    - Phase 5's body holds `- Fixed a.`, a blank line, `<!-- -->`, a blank line and `  Fixed b, indented.`.
    - `release-page` writes it, the page test holds it byte for byte, and the report names no review.
    - With the files in the other path order, the body holds no separator.
- [ ] **Step 6: Gates. Step 7: Commit:** `feat(doc-d-g1): release-drafts reads list items and block quotes as CommonMark does, and keeps two drafts apart on a page where they would run together`.

### Task 4.8: Pages, rules and sweep, batch 4 [mechanical]

**Files:**
- the `/docs-verify` page (the walk, *Limits* — a bold label at :186 inside *Failure modes*, :152 — and Task 4.1's exit rate per type): :13, :67, :114, :117, :120, :122, :129 and the checklist bullet after it, :132, :145, :164, :188 and :191 (*Exact copy*, F7 and F8); the `/docs-capture` page (*Limits*), re-read, its `/docs-capture` contexts staying; and `docs/docs-workflow.md` step 6 (an `explanation` page is walked and attested): :45 and :217 (*Exact copy*, F7 and F8);
- `docs/reference/docs-evidence.md`:15, the `/docs-write` page :11, `docs/reference/docs-backlog.md`:50 and :58, `docs/roles-and-phases.md`:23, `docs/workflow.md`:3 and :81, and the docs-workflows `README.md`:22 (*Exact copy*, F8; R-B3);
- `plugins/workflows-core/docs/family-map.md`:202 (*Exact copy*, F8; the F8 form's one `workflows-core` edit, released by Task 4.9 as `<W4>`);
- BKR:21's F7 clause (*Exact copy*, F7) and its F8 clauses (*Exact copy*, F8), and batch 4's BKR:15 sentence (*Exact copy*, *BKR's sentences*);
- EC:164's and `docs/docs-workflow.md`:161's `frozen` sentences, re-read against the changed shape;
- BKM's `/docs-verify` line, BKM:21 (*Exact copy*, F8, then this task's additions; no split, *Budgets*);
- the dated lines under S2's Goal 3 (F7-D6's text), S2-D3, S2's Q1 and its non-goal, and S2's Goal 4.
- the sites Task 4.4's review (its Minor 5) found no task named: the `/docs-verify` page :40 ("hold at least one step", false once a walkthrough may hold none), `docs/reference/docs-evidence.md`:92 (the attestations block), DC:1337 ("at least one step, since `walk-new` takes 1 to 200" — re-read: true of `/docs-capture`'s own walkthroughs, or reworded), and `.claude/rules/docs-workflows-backlog.md`:15's list of what `--selftest` reads (the attestations' cases as an item, beside this task's added sentence). *(Amended 2026-12-12 by the controller, after Task 4.4's review.)*
- `docs/reference/agents.md`:25, WC:3's mirror: its `walkthrough-composer` row's "maps each claim or line to its steps, or why none can" gains the class, for `/docs-verify`, and, in `extend`, the attestation entry that states the claim, as WC:3's *Exact copy* After says (the *Sweeps* row "what a `coverage` entry carries"); and the R-n notes on the `/docs-verify` page's pairs, its :114, :145 and :188 ways out among them, and on `docs/docs-workflow.md`:217's (*Exact copy*, F8): a precondition that cannot stand beside the walkthrough's others, in either mode, takes the edit-or-verify way out, and adding it to `preconditions:` stays for one a walkthrough being extended can hold beside its others. *(Amended 2026-12-12 by the controller's rulings on Task 4.5's review, its Minor 5 and its I1, and on its re-review 1, its Minor 1.)*
- RNT §1: the levels paragraph (:22–32) gains one sentence, and :122's last sentence is replaced (*Exact copy*, F9). `docs/reference/references.md`:29 is re-read and left as it is.
- `commands/docs-audit.md`:160's clause (*Exact copy*, F9).
- the `/docs-write` page: *Outputs*' release-page bullet (:115), the `DOCS_WRITE_RELEASE_SHAPE` gloss (:129), and *Limits*' :183 bullet, deleted (*Exact copy*, F9).
- the `/docs-verify` page, beyond its *Exact copy* pairs (*added 2026-12-13 by the controller's rulings R-pr1 on Task 4.7's review and R-ct1 on Task 4.6's review, after Task 4.7's re-review 1 and Task 4.6's fix round 1, its concern 3*): its consent paragraph (:108) gains the walk's clause that its verify commit removes each attestation entry that states no claim the run maps, with any answer it holds, the report and the pull-request draft naming each by its number, and that a prepare removes none; its *One commit* bullet (:144) names that removal and the report's `Pruned:` line; its checklist's attestation bullet mirrors the prepare's checklist bullet (plan :818, R-ct4); and its lines that say *Can't tell* ends the walk (:14, :117) say it ends the walk's images, not its attestation questions, every record of such a walk — a *Stop* after that answer included — carrying `claims-unresolved` (R-ct1). Each in the page's own words, re-read against DV as Task 4.7 leaves it.

- [ ] **Step 1: The sweep**, batch 4's rows in *Sweeps* — the five subject rows, F8's phrase rows and F9's two rows, each count re-taken before the edit against the row's figure — and the probe. F9's second row's sites, each with its After or "stays true", at `cf8d07c8b`:
  - **`drafts' bytes`, 22 hits.** Every one stays true. The separator is the program's line, as batch 3's `## <name>` headings and blank lines are, and no draft's word changes. A site that names a draft's words, or says no agent writes one, holds as it did.
    - `.claude/rules/docs-workflows-backlog-map.md`:20 ("the page: frontmatter, markers and the drafts' bytes");
    - `.claude/rules/docs-workflows-backlog.md`:15 ("writes a release page from its drafts' bytes");
    - docs-audit.md:97, `docs-brand.md`:55 and `docs-init.md`:57 ("whose body is its drafts' bytes, held byte for byte, so no review runs on it");
    - DW:14 and DW:73 ("writes from its drafts' bytes");
    - DW:466 ("whose body is its drafts' bytes, and no agent writes a word of it");
    - DW:606 ("its body, the drafts' bytes");
    - DW:659 ("the page is its drafts' bytes and its frontmatter a program's"). It stays, and its "elsewhere" list gains the separator (*Exact copy*, F9; Task 4.7b);
    - DW:669, twice, and DW:778 (the review line, verbatim with DW:669's);
    - the `/docs-write` page :105 and `docs/docs-workflow.md`:120 ("its body is its drafts' bytes, so a style violation is asked about");
    - `references/docs-iteration/unit-brief.md`:226;
    - `references/gate-ledger.md`:188;
    - BL:18121, `case_release_drafts_bytes_exact`'s docstring, since its drafts join nothing;
    - CHANGELOG :39, :50, :55 and :59, history.
  - **`a blank line before each`, 4 hits, all BL:**
    - :783 is extended by Task 4.7b, and the string stays;
    - of :7319's two, the drafts' one is extended by Task 4.7b and the sections' one ("a blank line before each but the first") stays;
    - :18016, `case_release_drafts_body_sections`' docstring, stays true, since its drafts join nothing.
  - **`byte for byte`, where it names the release page or its body:**
    - the page :115 is extended (*Exact copy*, F9);
    - DW:606 ("the page is byte for byte what the program wrote"), DW:669, DW:878, the page :107 and `unit-brief.md`:249 stay true, since each holds the page to what `release-page` wrote;
    - BL:783's "each draft's lines byte for byte" stays inside its After.
- [ ] **Step 2: Edits; after counts; sizes. Step 2b: Trace T-O3:** `/docs-audit` Phase 2.5 step 4 on a drafts file whose bullet holds a fenced sample with `  # 2.0`: no entry for `2.0` (docs-audit.md:160, as edited). **Step 3: Gates. Step 4: Commit:** `docs(doc-d-g1): batch 4 on the pages and in the rules — a step retargeted or removed, a claim attested, list items read in the drafts' outline`; on the stop form, `docs(doc-d-g1): batch 4 on the pages and in the rules — a step retargeted or removed, list items read in the drafts' outline`. **Step 5: The mermaid gate**, on that commit.

**Where F8-D3's stop fires:** only the F7 rows, the `/docs-verify` page's F7 pairs (:117, :120, :129, :145, :191) and `docs/docs-workflow.md`:217's, BKR:21's F7 clause, BKM:21's F7 verbs in its arrow form, as on the F8 form, batch 4's BKR:15 sentence without its F8 addition, and F7's dated lines; F9's rows, edits and T-O3 stand as on the F8 form; the family map stays, and no `workflows-core` file is edited.

### Task 4.9: Release, batch 4 [mechanical]

- [ ] **Step 1: Merge; re-derive. Step 2: Versions:** `docs-workflows`' next free minor at this merge of `main`, `<X4>` (1.54.0 free at `852455a2e`, B79 having taken 1.53.1); and, on the F8 form, `workflows-core`'s next free patch at this merge, `<W4>` (1.110.4 free at `852455a2e`, B79 having taken 1.110.3) — its `plugin.json`, its `marketplace.json` entry and its CHANGELOG, which names the family map's sentence alone. A release that lands first moves either number. The `docs-workflows` CHANGELOG names:
  - what `verified` now asserts;
  - each attested claim's record;
  - MD7 and MD8(a) to MD8(c);
  - the design's *Risks* for F7 and F8;
  - OUTLINE-CONTAINERS fixed (F9): its *Fixed* item, and no known limit (*Exact copy*, F9);
  - Task 4.1's results.

  **Where F8-D3's stop fires**, it names MD7, the design's *Risks* for F7, OUTLINE-CONTAINERS fixed (F9) and Task 4.1's results, F8's stop among them: `verified` asserts what it did, no claim is attested, and MD8 and F8's risks are not this release's.
- [ ] **Step 3: The coupling bullets** (*Exact copy*, *Coupling*: batch 4's two-plugin bullet, then its machine bullet; on the stop form the machine bullet alone, in its stop form). The machine bullet carries F9's clause on both forms (*Coupling*). Measure the coupling file with them, then take *Batch 4's coupling rotation*, on either form, every figure re-measured — the second move with it where the first leaves the file over 20,000.
- [ ] **Step 4: TF:** delete STEP-RETARGET, UNWALKABLE-CLAIMS and OUTLINE-CONTAINERS (TF:276–280 at `cf8d07c8b`); batch 4's sentence, its entries naming all three; batch 3's sentence's OUTLINE-CONTAINERS clause re-aimed (*Exact copy*, F9). **Where F8-D3's stop fires**, UNWALKABLE-CLAIMS stays, gaining the measurement's results, and batch 4's sentence names STEP-RETARGET and OUTLINE-CONTAINERS. **To-test:** the design's checks 4 and 5, check 4's rename rate unmeasured (R23); **where F8-D3's stop fires**, check 4 is its first half alone, a walk that retargets a renamed control and removes a gone one, and check 5 stands. **Feature-gaps:** the version.
- [ ] **Step 5: Gates. Step 6: Commit:** `release(doc-d-g1): docs-workflows <X4> — the to-fix batch 4: a step retargeted or removed, a claim attested, list items read in the drafts' outline`, naming `workflows-core <W4>` beside it on the F8 form; on the stop form, `release(doc-d-g1): docs-workflows <X4> — the to-fix batch 4: a step retargeted or removed, list items read in the drafts' outline`, naming no `workflows-core`. Its body carries Task 4.1's results.

*(Amended 2026-12-14 by the controller, after the merge of `main` at `b80f07c28`, its main `214d1fab6`: `.superpowers/sdd/2026-12-06-doc-d-g1-to-fix/merge-main-1-report.md` and `merge-main-1-review.md`.)*

**Step 1.** The merge was taken early, before Task 4.8's fix round. At this task's dispatch, `origin` is fetched again. Where `main` has moved, it is merged again in the same way, with no rebase, and every value below is re-derived.

**Step 2: versions.**
- At `214d1fab6`, `docs-workflows` stands at 1.54.1: the 2026-12-12-r2 batch took 1.54.0 and `/fix` took 1.54.1. So `<X4>` is **1.55.0**.
- `workflows-core` stands at 1.114.3, so `<W4>` is **1.114.4**.
- Each is re-checked as free at the dispatch's fetch.
- The batch's own "1.54.0" written as its release becomes `<X4>`. That covers:
  - S2's eight dated lines (`docs/superpowers/specs/2026-11-17-doc-d-g1-sp2-docs-verify-design.md` :113, :116, :133, :266, :276, :801, :810 and :816, as Task 4.8 wrote them; the Task 4.8 review's M2);
  - every other site that `git diff origin/main -- . ':!*CHANGELOG.md'` shows the batch added with "1.54.0" or "1.110.4".

  The plan's and the to-fix design's dated notes that call 1.54.0 and 1.110.4 "free at `852455a2e`" are history and stay.

**Step 3: the coupling bullets.**
- **Position.** Since `main`'s update-all rule (`71a6638f4`), the coupling file lists its newest bullets first. Batch 4's two bullets therefore go at the top of *Releases to update together*, above the `workflows-core` 1.114.3 bullet: the two-plugin bullet first, then the machine bullet.
- **The rotation is moot.** *Batch 4's coupling rotation* has nothing to act on: `main` deleted every `plugin-updates-coupling-history*.md`, and the coupling file is 7,677 characters. Near 20,000 characters, `main` deletes the oldest bullets and never archives them. *Budgets*' coupling row is superseded.
- **Check each bullet against main's rules.** Check against the head of `.claude/rules/plugin-updates-coupling.md` (a bullet for a release that relies on another plugin's newer text, naming both directions where both mislead) and against `plugin-updates.md`'s update-all rule. Neither bullet holds an update command.

**Step 5: gates.** `check-questions` names 41 commands, since `main`'s `/fix`. The self-test stays at 309.

*(Amended 2026-12-14, Task 4.9, as it landed.)* `docs-workflows` 1.55.0 and `workflows-core` 1.114.4, each free at `214d1fab6`. Four departures from *Exact copy*, each a truth edit:
- **The two-plugin bullet** ends at `— wording.`: `Update both together.` is dropped, since `main`'s coupling file now says only what breaks when one side lags, an update naming every installed family plugin (`.claude/rules/plugin-updates.md`), and none of its bullets since carries the sentence. 433 characters with its line feed; the machine bullet 652; the coupling file 7,677 → 8,762 (Python `len`).
- **The CHANGELOG's F9 item** reads `1.53.0 to 1.54.1` where its After reads `1.53.0` for what the older outline did (three times), since 1.53.1 to 1.54.1 left `release-drafts` as 1.53.0 shipped it, and 1.54.1 is what a lagging machine holds; `1.53.0's known limit` stands, 1.53.0's CHANGELOG having stated it. The section's lead names none of the three entries, so OUTLINE-CONTAINERS counts 2 in the CHANGELOG, as F9's item says.
- **TF's batch 4 sentence** carries no clause on *Accepted*: the design's *Residuals* has no row for F7, F8 or F9. TF:218's sentences that said UNWALKABLE-CLAIMS and STEP-RETARGET stand — `is the limit`, `ships with it`, `It names … among the owners of`, `as STEP-RETARGET's entry now says` — are put in the past, as batch 1's release put WHY-UNDO-COPY's and BASE-MOVED-STALE's.
- **Two sentences outside TF that the deletion falsified**: the to-test entry of sub-project 2's batch 3 (`docs/superpowers/to-test-on-real-project.md`, its `(to-fix's STEP-RETARGET)`), which now says its expectation is 1.46.0's to 1.54.1's, the batch 4 entry checking the retarget; and the feature-gaps review's DOC-D-G1 heading, whose account of 1.46.0 said a page holding a claim no step can observe is still verified by hand, and now says until 1.55.0.

### Task 4.10: Close, batch 4 [security-sensitive]

- [ ] **Step 1: Consistency.**
  - Every array and line verbatim.
  - EC §4's examples are each `ok` under `walk-check`.
  - The class set is equal in WC, DV's return test and EC (`command grep -F` on each word).
  - **`class` stays out of `capture`** (R-B1): `command grep -F` finds WC's *Output* sentence `**A coverage entry in \`capture\` holds no \`class\`**`, and `command grep -c 'return k == {"uncoverable"} and line(x\["uncoverable"\], False)' plugins/docs-workflows/commands/docs-capture.md` prints 2, as at `b84085578` (DC:1436, DC:1655).
  - The outline's reason words agree. `release_drafts_outline_refused` pins `OUTLINE_REASONS` to DW:202's tuple, and `command grep -c '"html", "nested")' plugins/docs-workflows/scripts/backlog-lines.py plugins/docs-workflows/commands/docs-write.md` prints 1 for each file. ``command grep -cF '`nested`' plugins/docs-workflows/references/release-note-types.md`` prints at least 1. The `/docs-write` page names no reason word, before or after.
  - `command grep -c 'The outline models no list item or block quote' plugins/docs-workflows/references/release-note-types.md` prints 0.
  - `command grep -rn -e _rd_para -e RN_MARKERS_RE -e RN_INDENTED_RE plugins/` prints nothing.
- [ ] **Step 2: No regression.** Every earlier batch's traces. sp2's T-U1 and T-E1. sp3's capture to `/docs-verify` (T-V1). **T-T15** (R-B1): a `/docs-capture` run whose account holds a line no step expresses, by the edited composer, passes DC's return test unchanged, its coverage entry holding no `class`; and its negative leg (the amendment review's M7): a capture return whose coverage entry holds a `class` is refused as unusable by DC:1436 and DC:1655. T-T13 and T-T14 again (R-B7, R-B4). T-O1 to T-O3. Every earlier T-W trace is re-run: where one's drafts hold a list item or a block quote, or two drafts that would join, its outcome is re-derived under F9, and the report names it.
- [ ] **Step 3: Fail-closed.**
  - A recorded `attested` result whose basis is blank is not counted.
  - A `gone` on a step whose target is a digest-shaped string is refused.
  - `walk-restore` with a blob outside `OBJECT_ID` is exit 2.
  - A composer return with an unknown class word is unusable.
  - A scope comment inside a list item is refused `nested`, and never read as a draft boundary.
  - `- <script>` ended by its item is refused `html`.
  - A file opening 10,000 block quotes on one line is read with no recursion error.
  - The step guard's five texts each stay within 32 steps per byte.
  - A draft that leaves a fence open in a list item is followed directly by `<!-- -->`, its blank lines kept.
- [ ] **Step 4: GIT-G1 audit:** none. **Step 5: The sweep's counts; the full CI list.**
- [ ] **Step 6: The PR text:**
  - MD7 and MD8;
  - R15's departure from F7-D2's signature, and `walk-restore`'s `--was`, a departure from F7-D5's (R16; M7);
  - F8-D3's measurement as run: R18 (classes from the reasons; the worktree composer dispatched by a `general-purpose` Opus agent, and that limit), R19 (the rate's denominator), R20 (the three named products, the round robin and the halves), and the second reader, a fresh Opus reviewer where the design says "the batch's reviewer" (R24);
  - R27, one script function for the retarget trigger and F7-D3's conditions;
  - the design's departures this batch makes (S2's Goals 3 and 4, Q1, DV:434, BKR:21, BF:148, EC §4, BL:879-880, and F9's RNT:122 and F6-D3), and the amendment's rulings R-A1 to R-B8 where they change a design sentence (batch 4's head note);
  - Task 4.1's results, and whether F8 shipped;
  - the coupling;
  - MD10 and F9, and the controller's rulings on its draft's review and re-review;
  - F9-D7's readers' figures and the mutant pass, re-run on the branch;
  - the readers' departures (M0 to M4, pandoc's lone tag), out of scope;
  - the new refusals of hand edits, and the closed comment, an accepted over-refusal;
  - the separator, what removing it does, and its MDX exposure;
  - that DW:223's message is unchanged;
  - the attribution lines.

**Where F8-D3's stop fires:** Step 1 drops the class set's equality and the R-B1 grep (`class` is not shipped, and WC's *Output* sentence does not exist); Step 2 drops T-T13, T-T14 and T-T15; Step 3 drops the blank basis and the unknown class word; Step 6 drops MD8, and its list of departures takes F7's and F9's alone (S2's Goal 3, DV:434, BKR:21, BF:148, EC §4's result keys, BL:879-880; RNT:122 and F6-D3). The rest stands: F7's traces, the gone step's digest-shaped target and `walk-restore`'s `OBJECT_ID`, and Task 4.1's results with F8's stop. Every F9 item stands.

### Task 4.11: Verification record, batch 4 [mechanical]

As Task 1.11, at `…-batch4.md`, with Task 4.1's tallies. Every earlier batch's traces are re-run. The record holds F9's traces T-O1 to T-O3, F9-D7's readers' figures and the mutant pass's. Its expected self-test is 309, re-derived at the tree being verified. Commit: `docs(doc-d-g1): to-fix batch 4 verification record`.

**Where F8-D3's stop fires:** the record holds F7's traces (T-S1 to T-S11) and Task 4.1's tallies with F8's stop and both rounds' results, and no F8 trace (T-T1 to T-T15); its expected values are re-derived against the stop form's tree, the self-test 298, with F9's traces and figures. The commit is the same.
