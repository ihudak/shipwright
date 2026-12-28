# /prd-ground

Grounding workflow serving both routes into a PRD, its route detected from the resolved folder and
never declared. Pins every repository you name to a verified commit, grounds every claim in the
resolved folder's own claim list against code (`code-grounder`, Opus) and an exported design frame set
(`design-grounder`, Opus), independently re-derives every live finding — blind, then compared, in batches (`grounding-verifier`, Opus) — each frontmatter-pinned, no override unless `--enforce-model` enforces one — and, on
the BRD route, assigns each finding a `current` / `will-change` horizon against declared
prerequisite BRDs.

## Which route, and how it is detected

The moment `<KEY>` resolves to a folder, this command reads the route off the folder's **name
prefix** — `BRD-`, `EPIC-` or `PRD-` — and, for a `PRD-` folder, off whether it holds a
`brd-link.md`. A BRD-route slice is a `PRD-` folder even though its own `brd-link.md` says
`kind: brd`, and it is exactly the folder this command grounds.

- **A resolved `BRD-` folder is a root** — refused (`PRD_GROUND_ROOT_LEVEL`); a root BRD is never
  ground — grounding happens at a `PRD-` folder, a slice or an idea-route PRD folder.
- **A resolved `EPIC-` folder is refused too** (`PRD_GROUND_EPIC_LEVEL`) — grounding is PRD-altitude
  on both routes, and an Epic folder holds no `prd.md` of its own (it sits one level up). A legacy
  folder with no prefix whose carrier asserts `kind: epic` is an Epic folder, and is refused the same
  way.
- **A `PRD-` folder carrying `brd-link.md` → the BRD route.** Every existing step applies unchanged,
  over that slice's own `[BR#n]` inventory.
- **A `PRD-` folder with no `brd-link.md`, sitting inside a BRD folder → a stop.** Only a slice
  sits inside a BRD — the parent is recognised by its `BRD-` prefix, or, where it is a legacy
  unprefixed folder, by the positive evidence that it is a BRD — and no [`/brd-split`](brd-split.md)
  run finds such a folder again, since that command finds a child by its `brd-link.md`. Which stop
  turns on what the folder holds. An **empty** folder is a carve that stopped between creating it and
  writing its first file: `PRD_GROUND_CARVE_INTERRUPTED` names deleting it and then the parent's
  instructed re-run. A folder holding **anything** — a ledger, grounding, decisions — is a slice
  that lost its `brd-link.md`: `PRD_GROUND_LINK_MISSING` names the commit to restore it from where
  any ref holds one, and otherwise what the file must say, and never names removing the folder.
  Neither names `/create-prd`, which would author a PRD inside a BRD.
- **Any other `PRD-` folder with no `brd-link.md` → the idea route.** `/create-prd`'s own unprompted
  output; its claims come from its own `prd.md`.
- **Resolved through the legacy unprefixed fallback, with no ledger and no inventory** — split on
  `prd.md` being present and asserting `kind: prd`: present → the idea route; absent, or present
  without `kind: prd` → the BRD route's no-link branch, which stops naming what the folder carries
  (`PRD_GROUND_NO_INVENTORY` or `PRD_GROUND_NEEDS_INTAKE`). A folder holding `brd/source/` alone
  carries neither BRD file and lands here too; `/brd-intake` refuses it as well, so the
  remedy is the same. It is no BRD container, so the stop names a fresh `/brd-intake` under a new
  key rather than a re-run over this folder, which that command refuses. **Where the folder holds an
  `idea.md` and no `prd.md`** — an idea in that unprefixed folder — the stop also names
  [`/create-prd`](create-prd.md) on the same key, which accepts the folder and writes the `prd.md`
  that puts a re-run of this command on the idea route. Where it holds its PRD under its file name
  from before the artifact filenames lost their keys, the stop prints the rename of that file to `prd.md` — the commands, and the frontmatter fields it then takes, with the ARD's own rename where that file is under its old name too — in place of `/create-prd`, which reads `prd.md` alone and would write a second PRD.

## Who runs it

`/prd-ground` runs in the [pm](../roles-and-phases.md#pm--product-management) role,
cost-attribution phase `brd-to-prd`, on either route — the same role and phase as every other
command of the BRD route, so the route is PM's end to end. **The PM runs it by default**: its only
inputs are the repositories to ground against, which it proposes from the clones under
`$REPOS_PATH`, and the handoff answer — neither needs an architect, since `code-grounder` and the
blind `grounding-verifier` do the grounding. **What it does need is the code cloned**, which a PM
often does not have; where the PM cannot clone the code repositories, a PA or PE runs it instead — both have them cloned for their own work, and teams have fewer PAs than PEs, so either may. Whoever runs it, its cost entry reads `pm`. A PA
may still review the grounding pull request. A slice reaches it already carved by
[`/brd-split`](brd-split.md) — whose *Ground now* can run it straight after the split's pull
request merges — and its findings hand back to `/brd-split`, for that same slice's ledger to be
allocated. On the idea route it is run the same way, typically after [`/create-prd`](create-prd.md),
and there it is **optional and ungated**: nothing in [`/create-ard`](create-ard.md) or
[`/specify`](specify.md) requires it to have run.

## Synopsis

```
/prd-ground <KEY> [--repos <name>[,<name>…]] [--repos-path <dir>[:<dir>…]] [--from-split <BRD-KEY>] [--depends-on <BRD-KEY>…] [--derivation-matrix|--no-derivation-matrix] [--no-code] [--no-design] [--no-docs] [--docs <path>] [--rebaseline] [--skip-costs] [--skip-feedback] [--enforce-model=<model>]
```

- **`<KEY>`** (mandatory) — the folder to ground, on either route. `resolve-address` searches every
  level it bounds (three), because a root or an Epic has to resolve before it can be refused by
  name; format-validated only, never checked against a tracker. **Only a slice or an idea-route PRD
  folder is ground**: a resolved `BRD-` root stops with `PRD_GROUND_ROOT_LEVEL`, naming
  the slices it is carved into, or [`/brd-split`](brd-split.md) as the way to carve one where it has
  none; a resolved `EPIC-` folder stops with
  `PRD_GROUND_EPIC_LEVEL`, naming the PRD folder it sits in — or, where that folder is a slice whose
  `brd-link.md` names no `parent:`, stops with `PRD_GROUND_BRD_LINK_NO_PARENT` on that slice instead.
- **`@<path>` in place of the key** — an `@` token naming an existing directory under `$SPECS_PATH/specifications/` is the address: it resolves that folder and nothing else, the run taking the key the folder asserts, and it is how you get past an `ambiguous` stop naming two folders that assert one key. A bare key beside it — never a flag or a flag's value — naming the same folder is dropped as the same address typed twice; any other such bare token stops with `PRD_GROUND_TWO_ADDRESSES`.
- **`--repos <name>[,<name>…]`** (optional) — the repositories to ground against, as one
  comma-separated token — a slug, or an absolute path to a clone — so the run asks nothing about
  them, a repository named twice being ground once, at the first clone given; without it the run lists the clones under `$REPOS_PATH` as candidates and asks — all but
  the specs repository and the documentation root, which are no code, though either may still be
  named. The list holds one clone for each repository, two clones being one repository only where
  their `origin` is the same: where you have a second clone or a worktree, it names the clone the run
  would ground — the one your session stands in, (on a resumed run, the one it began with), else a clone before a worktree, else by the
  folder's name, an ending `-repo`, `_repo` or `_fast` first, then the one named as the repository — and, beside it, the others as not ground unless you type their path instead. One run
  grounds one repository of a name: where two share one — an `api` in each of two organisations — the
  list shows both, the run offers no *all*, and it asks which one you mean wherever you name it. A
  clone that holds hardly any code, such as one that holds documents alone, says so in the list: it would cost what
  any repository costs, and a document is no evidence. It asks on every run not given this flag, a re-run included — save a run that resumes,
  which takes the answer it recorded itself while the question it would ask, with its list of
  clones, is unchanged ([Stopping and resuming](#stopping-and-resuming)); where the folder's
  `grounding/baselines.md` records some of the clones listed, but not all, it offers those first, as
  recommended, and you still confirm.
- **`--repos-path <dir>[:<dir>…]`** (optional) — the `$REPOS_PATH` this run uses in place of the
  environment's. [`/brd-split`](brd-split.md)'s *Ground now* passes it where you answered its
  `REPOS_PATH` question, so a child run does not ask again.
- **`--from-split <BRD-KEY>`** (set by [`/brd-split`](brd-split.md)'s *Ground now*) — the root that
  run split. This command runs only when you type it, or from that continuation: a run the model
  starts on its own, without this flag, stops with `PRD_GROUND_TYPED_ONLY`. Wherever the flag is
  given, typed by hand included, it must name the slice's own parent, and on the idea route, which
  has no parent, it always stops — both with `PRD_GROUND_NOT_FROM_SPLIT`. It changes nothing else.
- **`--depends-on <BRD-KEY>`** (optional, repeatable, **BRD route only**) — declares a prerequisite
  BRD; the slice's own key is dropped with a warning. Persisted to `brd-link.md` additively across runs; the file may also be edited by hand. A
  prerequisite contributes a `will-change` horizon only through its **frozen** decisions, and frozen
  is a field test rather than a judgement — `status: decided` in that BRD's own register, never a record
  that merely reads as settled. The part of one by which that BRD's customer drops or puts off a requirement changes
  nothing here, since nothing is built from it, and nor does a decision taken only on such a requirement before they did, or on one your team has
  since rejected or put off, in that BRD's walk or in its parent's: a finding an earlier run marked `will-change` for it goes back to `current` on the next run. The register, and the round records that tell a torn write, are read
  as the specs repo's default branch holds them, with a `Landed copy:` line for one your working tree
  holds differently or alone, so only a decision that has landed sets a horizon; on a specs tree that
  is no git repository the folder's files are read. A prerequisite declared while it is still in flight carries `open`
  records and contributes nothing, which is ordinary and is reported as its own state rather than as
  a silent absence. A horizon a new prerequisite moves on a finding an earlier run wrote — an
  on-file finding — is never rewritten in place: the finding is superseded and a successor with the
  same verdict and the new horizon is appended and verified — or, for a design finding no frame
  set places, it is superseded with none — so a decision taken on the old horizon
  is put again by [`/brd-interview`](brd-interview.md). Where a declared prerequisite slice has no
  frozen decision on the default branch yet, the next-step offer can print `/brd-interview <PREREQ-KEY>` for it — the step
  that freezes decisions — or, where its register is written and not landed, the landing of it, with the re-run of this one that follows it, running neither. **Refused outright on the idea route** —
  `PRD_GROUND_NO_PREREQUISITES` — because a `will-change` horizon needs a decision register to
  freeze a prerequisite's decision in, and the idea route has none anywhere: every finding there is
  `current`, whatever this flag names, so accepting it and doing nothing would leave a documented
  flag with a stated effect that never happens.
- **`--derivation-matrix` / `--no-derivation-matrix`** (optional, mutually exclusive) — force the
  implementation-altitude data-source matrix on or off. Left unset, the command defaults it on when
  the claim list reads as reporting- or data-centric, on either route, and off otherwise.
- **`--no-code`** (optional) — add design grounding over a code grounding that is already on file
  and already verified, without re-deriving it. This is a **run mode**, not a step skip:
  `grounding/code-grounding.md` is read-only for the whole run, this run produces no `[CG#n]` at
  all, and every finding already in that file keeps its verdict, its evidence and its verifier
  outcome — it is neither re-derived nor re-verified. It is the flag to reach for when a folder turns
  out to have exported frame sets and no design grounding: without it, the only way to add the
  missing pass is a full re-run that puts every verified code finding back through derivation. The
  repositories are still resolved and still pinned, because a design finding that reconciles
  against code is pinned to the commit of the code finding it cites. Documentation grounding and the
  derivation matrix are off under this mode — both are written into the file it holds read-only —
  and the run refuses outright when combined with `--no-design` (nothing left to ground,
  `PRD_GROUND_NOTHING_TO_GROUND`), with `--rebaseline` (which rewrites code findings by id,
  `PRD_GROUND_NO_CODE_REBASELINE`), with an explicit `--derivation-matrix`
  (`PRD_GROUND_NO_CODE_MATRIX`), or against a folder with no verified code grounding to build on
  (`PRD_GROUND_NO_CODE_UNGROUNDED`). A frame set ground again retires the design findings it had, on
  any run that grounds it; so does one that rests on pictures you have since removed, once no set on disk holds
  them and every set could be ground.
- **`--no-design`** (optional) — skip the `design-grounder` pass even when an exported frame set
  is present. Frame sets live in the resolved folder's reserved **design/** subdirectory, one
  subdirectory per set — images plus an index file naming what each frame depicts, which
  `design-grounder` refuses to run without, since a filename is not a reliable statement of what a
  frame shows. `/workflows-core:frames` writes that index, and
  [Design screens](../brd-workflow.md#design-screens) has the steps from the exported pictures to the
  grounding. A symbolic link in a set is neither: no agent opens it, and the report names it, so put
  the file itself in its place. No **design/**
  folder means the pass is skipped and the run says so. A design finding on a requirement whose
  wording has changed since stands as it was on such a run, and the report names it, with the run
  that grounds its set again. A set's folder name must be in the
  folder-name class every folder name the family reads is held to — letters, digits and combining
  marks of any script and `. _ @ + -`, first a letter, a digit or `_`, no `..`: the run reads a set
  named outside it nowhere, and names it by its position in a listing of **design/**'s folders, with
  the advice to rename it, never by its name. A design/ folder that cannot be listed is read as
  one whose sets nothing can read, never as an empty one, and the run says so.
- **`--no-docs`** (optional) — turn documentation grounding off for this run.
- **`--docs <path>`** (optional) — point documentation grounding at that root for this run instead of `${DOCS_PATH:-/workspace/docs}`. The flag and its value are stripped together before the address is parsed.
- **`--rebaseline`** (optional) — re-run grounding against code that has moved since the last
  pass. Supersedes the affected findings by id rather than renumbering them, so a citation into an
  already-sent package still resolves, and keeps on each the verdict it carried as `prior_verdict`,
  which is what lets [`/brd-interview`](brd-interview.md) tell a re-grounding that came back as it
  stood from one that moved a decision's ground.

All three run flags apply to this command. `--skip-costs` (or `WORKFLOWS_SKIP_COSTS`) skips Phase 11's session-cost entry, still advancing the checkpoint and dropping any deferred cost record a [ceded](../reference/session-cost.md#ceded-runs) `/prompt-brainstorm` or `/prompt-grill-me` run left pending in this session — see [Session cost](../reference/session-cost.md). `--skip-feedback` (or `WORKFLOWS_SKIP_FEEDBACK`) narrows Phase 11's maintenance step to bugs-only, dispatching `defect-reporter` in place of `impl-maintenance` — see [Session feedback](../reference/session-feedback.md). `--enforce-model=<model>` (or `WORKFLOWS_ENFORCE_MODEL`) pins every dispatched agent in this run — `workflows-core:docs-grounder`, `code-grounder`, `design-grounder`, `grounding-verifier` (overriding their frontmatter Opus pin), `workflows-core:impl-maintenance`, and, under `--skip-feedback`, `defect-reporter` — to one model; if no Opus resolves, the three grounding agents otherwise degrade to the best-available model and record it, and `ground_tier` records that degraded tier, which does not happen under enforcement since the enforced model is used instead and `ground_tier` records that enforced id — see [Model routing](../reference/model-routing.md). `ground_tier` is printed on its own line of the final report, from the run's model-routing record, and nowhere else: no grounding file names the model or the tier its corpus was ground at.

## How it runs

```mermaid
flowchart TD
    p0["Phase 0 — Resolve inputs and gate on main"] --> w0{"Phase 0, before its gates: does a newer version of a document it builds on wait on a branch?"}
    w0 -->|"no, or Go on without it"| p1["Phase 1 — Resolve repositories"]
    w0 -->|"Stop — merge it first"| stopw(["Run ends — PRD_GROUND_NEWER_VERSION_WAITS"])
    p1 --> p2["Phase 2 — Classify + model routing"]
    p2 --> p3["Phase 3 — Baseline integrity gate"]
    p3 --> p4["Phase 4 — Prerequisites"]
    p4 --> p45["Phase 4.5 — Documentation leads (optional)"]
    p45 --> p5["Phase 5 — Fan out grounding"]
    p5 --> p6["Phase 6 — Horizons"]
    p6 --> p7["Phase 7 — Verify"]
    p7 --> p8["Phase 8 — Write findings"]
    p8 --> p9["Phase 9 — Handoff"]
    p9 --> p10["Phase 10 — Next steps"]
    p10 --> p11["Phase 11 — Session maintenance, feedback & cost"]
```

The phases are the same shape on either route — only Phase 0's gate and claim-list source fork, per
"Which route" above. Five subagents are dispatched, and all five are read-only toward every
repository and root they touch, `code-grounder`, `design-grounder` and `grounding-verifier` writing
only their own result file — `code-grounder` and `grounding-verifier` through a temporary file beside it — into the run's folder ([Stopping and resuming](#stopping-and-resuming)): `workflows-core:docs-grounder` (Phase 4.5, read-only grounding on the shipped product
docs — default ON when `$DOCS_PATH` resolves, advisory, never a gate), `code-grounder` (Phase 5, one
per repository — or, where a repository has more than 30 claims to answer, one per chunk of at most 30 of them, the chunks differing in size by one claim at most — ≤4 concurrent across them all, frontmatter-pinned to Opus — no override unless `--enforce-model`/`WORKFLOWS_ENFORCE_MODEL` enforces one), `design-grounder` (Phase 5, on each exported frame set one dispatch where the claim list holds 30 claims or fewer, and otherwise one for the frame-only class — a field a frame shows that no requirement asks for — over every claim and one for the other three classes over each chunk of at most 30 claims, cut as a repository's are — ≤4 concurrent across every frame set's, after every
`code-grounder` instance has returned — its fourth reconciliation class cites a `[CG#n]` — frontmatter-pinned to Opus, no override unless `--enforce-model`/`WORKFLOWS_ENFORCE_MODEL` enforces one), and
`grounding-verifier` (Phase 7, two dispatches per batch of up to 25 findings — a blind `mode: derive`, then `mode: compare` — frontmatter-pinned to Opus — no override unless `--enforce-model`/`WORKFLOWS_ENFORCE_MODEL` enforces one) — plus `workflows-core:impl-maintenance` (Phase 11, session lessons-learned, also read-only: it reads the session handoff and suggests, writing nothing — replaced by `defect-reporter` under `--skip-feedback`/`WORKFLOWS_SKIP_FEEDBACK`). In the specs tree, each grounder and the verifier reads only what its dispatch names — `code-grounder` nothing outside its repository, `design-grounder` and the verifier nothing outside the frame set they are handed — so none of them reads any folder's grounding, the one its run grounds or another. The claim list reaches `design-grounder`, and the verifier on a batch of design findings, as claim-list files, each holding at most 100 requirements, by id and text — in the run's folder, or, where no folder is kept, as temporary files in the session's scratchpad, or in the system's temporary directory where the session has none — and `code-grounder` as its own claims, copied from those files. The code findings reach `design-grounder` the same way, as files it searches rather than reads whole: this run's, one file for each of Phase 5's `code-grounder` dispatches, holding that dispatch's findings' ids, requirements, verdicts, evidence and commits — or, under `--no-code`, those on file, at most 30 to a file — every design dispatch but a frame-only one attaching them all; no verifier dispatch is handed them. And the result file, and the temporary file `code-grounder` and `grounding-verifier` write it through, are the only files those three write: none in the session's scratchpad or anywhere else, not even one they remove before replying; where no run folder is kept they write none, and return their results in their reply.

**Each grounding file records its lineage**: the exact version (git blob id) of what it was built from — the slice's `brd/brd-inventory.md` on the BRD route, `prd.md` on the idea route — and, for `design-grounding.md`, each frame-set index it read; never a prerequisite BRD's register, the parent's files or this slice's own decision register, which is built on the grounding. On the idea route the run first checks `prd.md` up its chain: where the PRD was built from an idea that has since changed, or carries no lineage record yet, it shows what moved and asks whether to revise the PRD first, which stops the run with `PRD_GROUND_UPSTREAM_STALE`, or proceed, which is recorded in the grounding files, where every later command on the PRD's own documents finds it, as this run finds one you gave there. On the BRD route it checks nothing — the inventory is the top of the chain — and on a specs tree that is no git repository it checks nothing either and says so. **On the BRD route a requirement reworded since the last grounding is checked again**, even where no code has moved: once [`/brd-split`](brd-split.md) has brought a revised document's wording into the slice, the run compares the inventory with the version the record names, grounds each reworded requirement again against the repositories it is given, and supersedes every earlier code finding on it. A repository left out of the run owes a new finding: the run names it before it grounds anything, the report gives the run that brings it, and a decision resting on the old one waits. Whether a new finding puts a decision again is [`/brd-interview`](brd-interview.md)'s to say. Where the recorded version cannot be read, the run compares the words each finding quotes. On either route, a record or a check whose script fails stops the run with `PRD_GROUND_LINEAGE_FAILED`. **A re-run that changed nothing reads as no change to anything built on the grounding**: the fresh repository-pin finding each code run mints, each finding's re-verification outcome, and the divergences, frame-set and dated run sections are left out of the comparison, while a changed finding still reaches the documents at its altitude and a changed derivation matrix every specification.

## What it needs

- **A session with a large context window, about 1M tokens.** The run does not fit one of 200K. [Getting started](../getting-started.md#before-you-start) says how to keep a long run in one piece.
- **`<KEY>`** — mandatory, unless an `@<path>` address names the folder; absent with no such address, or malformed, stops the run with `PRD_GROUND_NEEDS_KEY`.
- **A folder for it in this checkout.** A key that resolves to none stops the run with `PRD_GROUND_NOT_FOUND`. The run looks on the specs repository's branches first and says where it found the folder; where it found none, the stop names the command that creates each kind of folder.
- **Not a root, and not an Epic folder.** `PRD_GROUND_ROOT_LEVEL` and `PRD_GROUND_EPIC_LEVEL`, per
  "Which route" above.
- **A slice whose `brd-link.md` names its `parent:`.** [`/brd-split`](brd-split.md) writes a `parent:` into every slice's `brd-link.md`; one a hand edit left with none stops the run with `PRD_GROUND_BRD_LINK_NO_PARENT` in Phase 0, before anything is read through it. The stop names the file, prints `git log -p` on it to find the commit that carried the line, and says to restore the line and land it — or, where no commit carried it, to write it by hand as the key of the BRD folder the slice sits in, or to report it. A legacy folder with no kind prefix whose `brd-link.md` names no `parent:` beside its ledger or inventory is read as a BRD container instead, as before (the [`coverage-ledger-format`](../reference/references.md) reference states the stop once).
- **A specs checkout not behind for the folder.** Once the folder resolves and the specs-repo
  preflight has run, the run checks the branch the specs checkout stands on, before either route's
  gate below. Where it is a plugin branch the default branch has moved past under the address's
  top-level folder in `specifications/` — the `BRD-` folder above a slice, or the PRD folder itself
  on the idea route — a document there added, changed or removed since that branch was cut, session
  files aside, the run stops, naming the paths and what to run: merge the default branch in, where
  this run builds on that branch — its own branch (`brd/` on the BRD route, `prd/` on the idea
  route), or an earlier phase's open branch it stacks on, with a deepening of the clone first where a shallow clone holds no commit the two share, and the switch to the default branch in its place where a complete clone holds none, since git will not merge them — or switch to the default branch, where
  it does not. Where the branch this run's handoff would reuse is open and has changed something
  under that folder, it asks first whether to switch to that branch and continue there, or stop until its pull request, opened first where it has none, is merged, or closed and the branch deleted.
- **No newer version waiting on a branch.** Right after that check the run looks for a branch that holds a newer version of the slice's coverage ledger or inventory, or, on the idea route, of the PRD, or, unless `--no-design`, of a frame set's index, a set the default branch does not hold yet among them, one that no merge has carried into the default branch — the pictures the last `/workflows-core:frames` run described, for instance, while its pull request is open. Where there is one, it names the branch and, where the document numbers them, the items it changed, and asks: stop, merge it first and run this again (recommended; the stop is `PRD_GROUND_NEWER_VERSION_WAITS`), or go on without it, which the final report and the pull request then say. Where going on switches your checkout to the default branch, the question says so, and you are not asked about that switch again. Nothing is asked about a branch whose change has merged, however it was merged and whether or not it was deleted, about one that did not change these documents, or about the run's own branch, on which it goes on. One whose conflict was settled by hand in a squash or a rebase still asks: delete that branch. One you have given up asks again on each run until you delete it. A branch no command here made gets one line and no question. One merged into the default branch of your clone and not pushed needs no merge: the run says so, and stops with the push that is left.
- **`$REPOS_PATH`** — required, on either route, unless `--repos-path` names it; resolved as one
  directory or a colon-separated list. No resolvable entry stops the run naming `REPOS_PATH`.
- **`$DOCS_PATH`** (optional, default `/workspace/docs`) — documentation grounding, resolved once
  in Phase 1 alongside the repo prompt and consumed **lead-only** in Phase 4.5. Missing,
  unreadable, or carrying no markdown file is a silent, non-blocking skip. Turned off with
  `--no-docs`, and also off under `--no-code` — a divergence is written into `code-grounding.md`,
  which that mode does not write. **A document is never evidence for a `[CG#n]`** — see the Phase 4.5 gate below.
- **`python3`** — for seven bundled scripts, standard library only: `scripts/git-read.py`, which reads the clones and the specs repository without running a program their git configuration names; `scripts/bounded.py`, which caps
  the `git remote` call Phase 1 makes in each clone it lists; `scripts/run-folder.py`, which keeps
  the run's folder ([Stopping and resuming](#stopping-and-resuming)); `scripts/evidence-check.py`,
  which checks every place a finding cites before Phase 8 writes it; `scripts/findings.py`, which
  holds each agent's answer against what was asked, copies entries and edits findings on file; and, on the BRD route,
  `scripts/split-rows.py`, which compares the wording of the requirements, and
  `scripts/ledger-evidence.py`, which writes the coverage ledger's `evidence` column in Phase 8.
  Without it the run stops at its start, having written nothing, before any of the seven runs.
- **A clean working tree per resolved repository.** The Phase 3 baseline-integrity gate runs
  `rev-parse HEAD`, a `diff --ignore-cr-at-eol --stat HEAD --`, and a line-count check on any
  tracked file `status --porcelain` reports, **before any finding is written**, each read in a way that runs no
  program the clone's own git configuration names ([Environment](../reference/environment.md)). Any
  non-empty content diff, staged or not, stops the run with `PRD_GROUND_DIRTY_TREE` — grounding a dirty tree would
  cite an unidentifiable snapshot. So does a file git-lfs or another filter covers that was written
  since git last looked at it, even with the same content, since no filter is run: the stop says so,
  and your own `git status` in that clone settles it. And so does a clone whose files git cannot
  read, such as one made with `--filter` that never fetched them. The stop names the repository, the commit, and the remedy: settle that working tree
  (commit, stash, or check out a clean copy) and re-run, or commit the changes and re-run with
  `--rebaseline` if they are what you meant to ground (unavailable under `--no-code`, which names
  the plain re-run instead). For a tracked file that holds settings of your own, it gives the git
  command that has git pass your change over, so that the file stops no later run; the same command with `--no-skip-worktree` takes that back. The plugin never settles it for you — it mounts code repositories
  read-only and writes to none of them.
- **An answer, or `--rebaseline`, when code has moved.** If a repository's `HEAD` has moved since the last
  recorded pin and `--rebaseline` was not given, the run asks, before it pays for anything, whether to
  ground it again, which is what the flag does, or to stop. The question names each such repository with
  both commits, and what grounding it again costs and supersedes. On *Stop*, and always under `--no-code`,
  the run ends with `PRD_GROUND_NEEDS_REBASELINE`: with the clone back at that pin, the same command goes
  on from the findings on file.
- **A repository that stays put for the whole run.** If a resolved repository's `HEAD` moves, or a
  tracked file in it changes, *after* Phase 3 pinned it, the verifier refuses rather than verifying and the run stops with
  `PRD_GROUND_VERIFY_COMMIT_MISMATCH`, naming the finding, and the pinned commit with the `HEAD` it
  actually found, or that the files changed. The cheap remedy is to put the clone back as it was at that
  commit and type the same command again, which goes on with everything the run has saved. The other is
  a re-run from a clean tree **with `--rebaseline`**, which grounds the repository anew: a new pin is
  written to `grounding/baselines.md` only in Phase 8, with the findings it pins, so the pin an
  earlier run recorded still stands, and a plain re-run would find its `HEAD` no longer matching it
  and ask first. Because no stop before Phase 8
  records a pin, a `--rebaseline` run that stops midway leaves the old pin recorded, and its re-run
  supersedes the old findings as a completed run would have. A `code-grounder` dispatch that finds a moved
  `HEAD` in Phase 5 stops the run with `PRD_GROUND_COMMIT_MISMATCH`, whose remedies are the same.

### On the BRD route

- **An inventory with at least one `[BR#n]` row.** A slice whose inventory holds none has nothing to
  ground, so this command writes no finding and hands nothing off — and every downstream command on
  the route gates on that handoff. Rather than reporting a quiet success that leaves `/brd-split`
  and `/brd-interview` refusing the slice and naming this command as the fix, the run stops with
  `PRD_GROUND_EMPTY_INVENTORY` and names the upstream fix: `/brd-split` on the parent, since a
  slice that was allocated nothing has no document of its own to intake. Which form of that run to
  type depends on the parent's own ledger, and the stop says so — and where that ledger cannot be
  read it names neither form, a case every remedy table that hands this stop's remedy on inherits. Where the parent still holds an `unallocated` row the
  run walks it too and can offer `covered-by` against this slice — and a run with rows still to place
  needs a slicing instruction to group them. Where none is left, the **bare** run offers to remove
  this slice or to keep it against a recorded reason, and that is the whole of what it offers; adding
  an instruction to that same run can additionally **re-cut** onto this slice a row the parent
  deferred itself, or delegated to a sibling that has since recorded `deferred-to` against it — the one case in which
  `/brd-split` re-allocates a row already carrying a fate, apart from the key repair a removal
  performs (its Phase 4.5). That third outcome is not guaranteed to be
  on offer: it needs such a row to exist and it needs this slice never to have been interviewed, so a
  slice emptied after its own interview can only be removed or kept. Where this slice's own ledger
  or inventory is missing or cannot be read — as it is where a remedy table hands this stop's remedy
  to a claimless slice with no ledger or no inventory — that run offers it no row, neither
  `covered-by` nor a re-cut, and the stop says so: removing or keeping it is the whole of what it offers.
- **This BRD's own inventory and ledger already on the specs repo's main branch.** `/prd-ground`
  gates `coverage-ledger.md` on `origin/<default>` via `require-on-main` before reading anything
  else; an unmerged pull request stops the run naming the branch/PR state. It gates
  `brd/brd-inventory.md` separately, never inferring it from the ledger's gate, and splits that
  file's own row F the same way. **The ledger's gate resolves first** — including, where the
  ledger is on no branch this plugin hands off, whether it is in the folder at all — and the inventory's is evaluated only
  after it, so where both stop, the ledger's stop is the one printed: the ledger's never-produced
  branch accounts for an inventory an interrupted carve left behind, and an inventory stop printed
  first would name the wrong remedy. **The one exception** is a ledger in the folder and on no branch this plugin hands off
  beside a missing inventory: there the inventory's own stop prints, because a slice missing a file
  cannot be reconciled against its parent. No inventory in the folder stops with
  `PRD_GROUND_NO_INVENTORY`, and under that order the ledger was always written when it does, so
  on a slice the inventory was written and then lost: its remedy turns on the slice's `claims:` and
  the parent's ledger — a slice claiming nothing gets the empty-inventory remedy; a slice whose
  ledger is on the default branch but missing from the working tree — on the default branch since
  before the run's own branch was cut, and unchanged there since — is told to restore it from there (a ledger that arrived
  or changed after the cut stops at the gate, which tells you to merge the default branch in); and otherwise the inventory is restored from the ref that carried it, or reported, since a parent `/brd-split` writes nothing into a slice
  with a file missing and never re-creates one — and on a folder carrying no
  `brd-link.md` it names a fresh intake under a new key, and also `/create-prd` on the same key where the
  folder holds an `idea.md` and no `prd.md`, or the rename of the PRD to `prd.md` where it holds one under its file name from before the artifact filenames lost their keys. An inventory in the folder and on no branch this plugin hands off, with a `coverage-ledger.md` there too, stops with
  `PRD_GROUND_INVENTORY_NOT_HANDED_OFF`, whose action is to land it — the stop prints the git
  commands, on a new `brd/` branch where it is uncommitted; where it is committed, on a branch of
  your own or on your local default branch, by pushing that branch, where `origin` does not already
  hold every commit of it, and, for one of your own, merging it, or, where the default branch is
  protected, a new `brd/` branch and a pull request — and which names no
  `/brd-intake` run: that command refuses a slice and any folder that is not a container, and every
  container has already been refused as a root. Where the gate reports
  the ledger is on no branch the commands cut, the run **splits a state the gate cannot**, exactly as
  [`/brd-reconcile`](brd-reconcile.md) does for a file that is on no branch this plugin hands off. No `coverage-ledger.md` in the folder
  means it was never produced or was lost after it was written, and the stop names the producing run by level: a folder carrying no
  `brd-link.md` — no slice, and no container [`/brd-intake`](brd-intake.md) would re-run over — stops with
  `PRD_GROUND_NEEDS_INTAKE`, naming a fresh intake under a new key, and also `/create-prd` on the
  same key where the folder holds an `idea.md` and no `prd.md`, or the rename of the PRD to `prd.md` where it holds one under its file name from before the artifact filenames lost their keys; a
  **slice** — recognised by the `parent:` field in its `brd-link.md` — stops with
  `PRD_GROUND_NEEDS_SPLIT`, whose remedy turns on the slice's `claims:` and the parent's ledger — it
  gives the empty-inventory remedy where the slice claims nothing; where none of the rows it claims
  is settled onto it on the parent's ledger, the files that run had not reached were never written, by a parent
  [`/brd-split`](brd-split.md) interrupted after writing the slice's `brd-link.md`, so it names
  removing that folder — which no command committed, and which is removed from every branch carrying it where it was committed by hand, the default branch included — and then that parent's instructed re-run where one of those
  rows is still `unallocated` there, and otherwise the hand edit that empties the left-over `claims:`
  followed by the parent re-run in the form its ledger calls for; otherwise it says the ledger was lost after it was written, with the inventory where that is missing too, and what is missing must be restored from the ref that carried it; and it names no form where the
  parent's ledger cannot be read — because a slice has no
  source document of its own to intake and its ledger and inventory are written by the parent's split. A ledger **in** the
  folder and on no branch this plugin hands off means it was produced, but not whether the carve that wrote it finished:
  `/brd-split` writes a slice's three files before its walk places a row and reconciles them against
  the parent's ledger only when the walk completes. So the run reads the **parent's** ledger first
  — unless the inventory is missing, the exception above. Where that ledger still holds an `unallocated` row — an interrupted carve, or a `/brd-intake`
  re-run over the parent, which resets every row; the stop says what the ledger shows and not
  which — the run stops with `PRD_GROUND_CARVE_UNFINISHED`: the slice's files are provisional,
  nothing in the folder is to be committed, and the fix is the parent's **instructed** re-run,
  `/brd-split <PARENT-KEY> "<how to cut it>"`, taken to completion, since the bare form stops asking
  for an instruction while a row is unallocated. Where the parent is fully allocated and the slice's
  ledger or inventory cannot be read, the run stops with `PRD_GROUND_SLICE_FILE_UNREADABLE` (below),
  naming the file and the error, rather than landing a file no run can read; for a file no branch
  holds, it says to report it where its content is lost, since nothing re-creates it. Where the parent is fully allocated but this slice
  is not what it records — a carve stopped after its last walk write and before it reconciled this
  slice — the run stops with `PRD_GROUND_SLICE_UNRECONCILED` (below). Where the parent's ledger
  cannot be read, the run stops with `PRD_GROUND_SLICE_UNRECONCILED`, reporting that ledger by path
  and naming no `/brd-split` form. Only where the parent
  is fully allocated and this slice agrees with it was the handoff simply declined, and the run stops
  with `PRD_GROUND_NOT_HANDED_OFF`, whose action is to land the inventory and the ledger already on
  disk — the stop prints the git commands, on a new `brd/` branch where neither is committed (one the default branch already holds aside); where
  they are committed, on a branch of your own or on your local default branch — where only one of them is, the
  other committed onto that branch first — by pushing that branch, where
  `origin` does not already hold every commit of it, and, for one of your own, merging it, or, where
  the default branch is protected, a new `brd/` branch and a pull request. It
  names the producing command only where re-running it would actually stage them, and the clause it
  carries is read off this slice's own `claims:` list. Where this slice **claims rows**, a **bare**
  `/brd-split` on a fully-allocated parent writes nothing into this slice and declares none of its
  files — but an instruction typed after the key can still make it a live run, where the parent holds a row it
  deferred itself or a child has recorded it will not build; that run stages what its own walk moved, never these files as
  they stand. Where this slice **claims nothing** the parent re-run is not a no-op at all: the bare
  form resolves the empty child and stages that decision rather than this slice's inventory and
  ledger, while an **instructed** run that re-cuts a row onto this slice does declare all three and
  lands them as its own walk leaves them. Committing what is already on disk stays the direct route to
  landing them as they stand. `/brd-intake` is never named here: it re-runs only over a BRD
  container, and every container has already been refused as a root.
- **This slice in step with its parent.** Once both gates pass, both files must be in the working
  tree: a gate passes a file that is on the default branch and missing from a working tree on a
  branch this run reuses, where the file was on the default branch already when that branch was
  cut (one that arrived after the cut stops the gate itself, which names the merge that brings it
  in), and there the run stops with `PRD_GROUND_RESTORE_FROM_DEFAULT`, naming the
  restore — on a specs tree that is no git repository a missing one stops it the same way, the
  stop saying there is no default branch to restore from — rather than reading a missing inventory as an empty set and sending the operator to a
  `/brd-split` run that writes nothing into a slice with a file missing. Both must also be readable:
  one in the folder that the run cannot read stops with `PRD_GROUND_SLICE_FILE_UNREADABLE`, naming
  the file and the error, rather than failing at the last write of a spent run. Then the run compares three sets of
  `[BR#n]` ids: the slice's `brd-link.md` `claims:`, the rows of its `brd/brd-inventory.md`, and the
  rows of the parent's `coverage-ledger.md` reading exactly `covered-by: <this slice's key>`. Every
  completed `/brd-split` run leaves the three equal, so a difference means the slice's files are not
  the allocation the parent records — typically a carve cancelled mid-walk whose provisional files
  were committed by hand, which both gates pass. A requirement the parent's inventory now words
  otherwise than the slice's is a difference too. The run stops with `PRD_GROUND_SLICE_UNRECONCILED`,
  naming each id by the set that lacks it, or as reworded, and grounds nothing. Its remedy is the parent's
  **instructed** re-run where the parent still holds an `unallocated` row, and otherwise the **bare**
  `/brd-split <PARENT-KEY>`, which reconciles every child against the parent's ledger and writes
  nothing for a child already in step; where the parent's ledger cannot be read, it names no form.

### On the idea route

- **`prd.md` already on the specs repo's main branch.** `/prd-ground` gates `<PRD-dir>/prd.md` on
  `origin/<default>` via `require-on-main` for the same reason the BRD route gates its ledger: a
  claim list read off an unmerged artifact produces a finding set nothing downstream can reproduce.
  Where `prd.md` is on neither the default branch nor a branch this plugin hands off, and not in the folder either, no [`/create-prd`](create-prd.md) run has
  ever landed here and the run stops with `PRD_GROUND_NEEDS_PRD`. Where it is written in the folder
  but on no branch this plugin hands off — produced, never handed off — the run stops with `PRD_GROUND_PRD_NOT_HANDED_OFF`,
  printing the git commands that land that file — on a new `prd/` branch where it is uncommitted;
  where it is committed, on a branch of your own or on your local default branch, by pushing that
  branch, where `origin` does not already hold every commit of it, and, for one of your own,
  merging it, or, where the default branch is protected, a new `prd/` branch and a pull request —
  and explicitly **not** re-running `/create-prd`, which would author a second PRD over the one
  already written. Beside a `prd.md` with no lineage record that neither the default branch
  nor a `prd/` branch holds as it stands, or that a `prd/` branch holds over a finished one, or that is still marked as unfinished and not on the default branch — a draft
  a stopped `/create-prd` left, over a merged PRD too, or one that a person or a release before 3.72.0
  wrote — the stop names that command instead, to start it again.
- **A claim list built from `prd.md`, not an inventory, and from live rows only** — a requirement
  marked `Superseded by` or `Withdrawn` grounds nothing. Every `[AC#n]` row under
  `## Acceptance Criteria`, every `[FR#n]` row under `## Functional requirements` (present only on a
  `--full`-profile PRD), and every `[US#n]` row **whose story carries no live acceptance criterion of its
  own** — a story is reached through its own acceptance criteria wherever it has any, so grounding
  both would ground one capability twice, and this fallback is what keeps a PRD that skipped
  acceptance criteria from contributing nothing at all.
- **Three prefixes excluded, and the exclusion reported by count, never merely applied**: `[UC#n]` —
  a narrative journey whose evidence is a list of sites rather than a single anchor, which is where a
  plausible-but-adjacent finding hides most easily; `[SM#n]` and `[SMC#n]` — measurable,
  technology-agnostic outcomes that no commit satisfies or falsifies, so grounding one would return
  evidence about whether the metric is *instrumented*, a claim adjacent to the one the row states.
  The count and the excluded prefixes, and how many rows were left out as superseded or withdrawn,
  are reported before Phase 1's repo prompt and again in the Final report.
- **At least one resulting claim.** A PRD with no live `[AC#n]` and no live `[FR#n]` — a `--lean` one, or one whose rows were withdrawn — and,
  by the `[US#n]` fallback above, no live `[US#n]` either — stops with `PRD_GROUND_NO_CLAIMS`, naming
  [`/update-prd`](update-prd.md) as the fix to add acceptance criteria and explicitly **not**
  `/create-prd`, which would rewrite the PRD rather than add to it. Writing an empty
  `grounding/code-grounding.md` instead would hand `/create-ard` and `/specify` a folder that reads
  as *checked, nothing found* rather than *never run*.

## What it produces

Under the resolved folder — the `PRD-<SLICE-KEY>-<slug>/` slice folder inside a BRD on that route, or `/create-prd`'s own
`PRD-<KEY>-<slug>/` folder on the idea route:

- `grounding/baselines.md` — one dated entry per repository, named by its remote slug (the last
  segment of its `origin` URL, the name Phase 1 resolves it by): the pinned commit and how it was
  verified, appended in Phase 8 with the findings it pins, never earlier. `--rebaseline` appends rather than overwrites.
- `grounding/code-grounding.md` — every `[CG#n]` finding, plus the optional derivation matrix (one `## Derivation matrix` section, which each run that writes one reconciles row by row, leaving a row it derives again unchanged exactly as it stands) and,
  when documentation grounding ran, a `## Documentation divergences` section: one identifier-free
  prose entry per page that contradicts a verified `[CG#n]`, naming that finding by id. There is one such section, opening with the date of the run that wrote it: each run with documentation grounding on replaces it whole, and a run with it off leaves it as it stands.
- `grounding/design-grounding.md` — every `[DG#n]` finding, or a note explaining why design
  grounding did not run, **plus a `## Frame sets covered` section listing every subdirectory of the
  folder's design/ with its disposition** — `ground`, `skipped: --no-design`, `skipped: no index`, `skipped: stale index` or `refused: name`, the last for a set named outside the folder-name class, which its row names by its position rather than by its name.
  That census is written on every run, including one that ground no designs at all, and it is what
  `/brd-split`'s design gate reads on the BRD route. On the idea route the frame sets it names include the
  idea's own source images, vendored under `design/idea-sources/` by [`/idea`](idea.md) Phase 4.5. **Under
  `--no-code` this is the only grounding file the run writes**: `code-grounding.md` and
  `baselines.md` are held read-only and stand exactly as the run that wrote them left them. The
  ledger's `evidence` column below is rebuilt in that mode too, and is the one other thing such a
  run writes.
- `coverage-ledger.md`'s `evidence` column — **BRD route only**, rebuilt as the last write of Phase
  8 over every row of the slice's ledger: each row takes the id of every `[CG#n]`/`[DG#n]` whose
  claim names that row's `[BR#n]` — every `[CG#n]` by number, then every `[DG#n]` — and a row no
  finding names keeps an empty cell. The run decides which finding names which row, and the bundled
  `scripts/ledger-evidence.py` writes the cells: it splits each row only on the delimiters the
  table's cell encoding defines, so an empty cell keeps its column, and changes no other byte of
  the file. A ledger it cannot read that way — a header that is not the five columns in order, a row
  whose cell count differs, a duplicate row — it refuses, writing
  nothing, and the final report gives its reason; the run never repairs the ledger by hand. A map it
  refuses — the run's own input, malformed or naming a requirement the ledger has no row for — the
  run rebuilds from its findings and sends once more, and a second refusal is reported the same way.
  A write that fails part-way leaves the ledger as it was, since the script writes the whole file
  beside it and renames it into place. Nothing else in
  the row is touched — this command allocates nothing and writes no disposition. It is an index over
  the two grounding files and never a second copy of what they say, which is why a finding marked
  `SUPERSEDED` stays listed: the verdict lives in the file the id resolves to. Without it the
  column would be empty on every ledger for ever, and since the ledger and both grounding files all
  ship in the customer bundle, the package would hand the customer the one document listing every
  requirement and unable to tell a checked one from an unchecked one.
- `brd-link.md` — **BRD route only.** The `depends-on:` list, merged additively across runs; written only by a run whose `--depends-on` adds a prerequisite, and handed off by any run that finds it changed from the last commit — so a change a stopped run left behind goes out with the re-run. Never
  written on the idea route, since `--depends-on` is refused there before Phase 4 could persist one.

**Phase 8 writes in parts.** It first composes the findings, entries and sections it is about to
write into the grounding files in parts — in the run's folder, or in temporary files where it has none — runs each check
below over those parts and makes every correction there; then it appends each file's new findings
one part at a time, edits a finding already on file one finding at a time, and hands the ledger
script its map in parts. Nothing it types in one call is more than one part, so a run of a few
hundred requirements against several repositories writes the same way as a small one.

**A finding that names another names it by the id the file carries, bracketed — `[CG#4]`.** Each
grounder numbers its own findings from 1, so when the run merges them into one sequence it rewrites
every reference to a grounder's own findings through that grounder's own renumbering, all at once,
so that no rewritten number is rewritten again; a design grounder's references to code findings
carry the numbers under which the run handed those findings over, and the run reads them back to
the file's ids in the same pass. A reference that names no finding of the run or on file is a parse
failure: the run rewords it out before writing and the final report lists it.

**The three grounding files are written for a reader with no plugin, and name nothing of your
machine.** On the BRD route they go to the customer in the review bundle as written, and
[`/brd-package`](brd-package.md) stops on any command, agent or skill name, section-sign reference,
decision-row id or model id it finds in them, save a model id, or another name or a section sign of the customer's that reads like one of this family's own, in what a finding quotes from them (below), a home folder's or a clone's path their code names, and a model's name in words, which it puts to you to rule on. A path variable of this family's in an evidence path is never the customer's, and stops the package. So every note, heading and lead-in the run writes says
what happened in plain words; nothing it writes names the model or the tier the corpus was ground at
— that goes on its own line of the final report — or a directory of your machine: a command run
against a repository names its checkout `'<repo>'`, and a path in your code repository is written
from the repository's root. Before writing, Phase 8 scans everything it is about to write for those
tokens, and for the paths of the repositories it resolved, `$SPECS_PATH`, the documentation root,
the run's own folder, the session's scratchpad where it names one and each temporary file handed to an agent by their literal value, and rewrites a sentence
that has one — a local path replaced by `'<repo>'`
in a command, by the path from the root it lies under where it names a file, so an evidence path
still names the same file, and by words such as *the checkout* in prose, and a path into the run's
folder, the scratchpad or such a temporary file, which no reader can open, reworded out — the
longest of those paths deciding where one lies inside another, and an evidence entry citing such a
file left out by the citation check below —
changing no id, verdict, outcome, line or control result. The final report lists every rewrite.
**Naming that a finding records is left as written**, since rewording it would break the record: a path,
line or route in your code repository, a command run against your repository
(`git -C '<repo>' grep …`), a frame path or label, a documentation page's path, the requirement
text a finding quotes. A path your code names counts as such naming whatever its shape — `/tmp/…`
in a script, `/api/v1/…` — so the run leaves it alone; only the literal value of one of the run's
own paths marks a path as your machine's. A model your requirement, code, configuration or documents
name counts as such naming too — `claude-sonnet-4-6` in a requirement or a configuration line — and
is quoted as given, beside the requirement or the path it comes from; only a model your own tooling
ran on — this run's, a pass's or a tool's — and the record of a tier are kept out. Where a plugin token — a command name, say — sits inside such naming,
the final report names it, because on the BRD route `/brd-package` will still stop on it, and a section sign
quoted from your requirement or a file of yours, or in the name of a file it cites, which it puts to you to rule on — save a
route that bears one of this family's one-word command names, `/ready`, and a path through a
`references/` directory of yours, which it puts to you to rule on as your own: one after a folder of
yours, `src/main/resources/references/…` — never after one of this family's plugin folders or a
version folder under one, as an installed copy lays them out, which still stops it; one heading a file that is neither markdown nor, exactly,
one of this family's reference files, `references/api.json`; or, in a finding's evidence path, one
naming none of this family's reference files or directories exactly. A bare `references/<name>.md`,
an extension-less `references/<name>`, or `references/` alone outside an evidence path still stops
it; it names each of those there too, as one `/brd-package` will put to you to
rule on as the customer's own. This covers what the run writes: the notes, opening lines and run headings an earlier run left on file stay as they are, and you can reword their free text by hand — an earlier run's tier line or local path among them.

**Large files, short answers.** The findings of a big project do not fit a session. `/update-prd`, `/create-ard`, `/specify` and `/update-spec` look them up and mark the ones they used with the bundled `scripts/findings.py`. Ask Claude for the findings on a requirement, or for those no document has drawn on yet, and it can use the same script.

**Every answer is held against what was asked.** `scripts/findings.py` names a finding an agent's answer leaves out, gives twice or gives unasked, an entry it cannot read, and a comparison that does not repeat the independent answer it was given. Before the independent check goes out, it sees that the input holds nothing of the first answer. At the end it names a result that does not follow from the two independent answers behind it. It decides nothing: the run looks again at what it names, and the final report says how often each test spoke and what was set aside. It copies findings into the files without typing them again, and changes one on file so that nothing beside it moves.

**Every place a finding cites is checked before it is written.** Before Phase 8 writes anything, the bundled `scripts/evidence-check.py` looks up each evidence entry the run is about to write — whichever agent gave it — a code path at the finding's pinned commit, never in your working tree, a frame path in its frame set, and a design finding's other paths at the commit of the code finding it cites; and, where the entry cites lines, it checks that none goes past the file's last line. A path written with a leading `./` is read as the path after it. An entry that fails — a file the commit or the frame set does not hold, a directory, or a line past the end — is left out of what the run writes, a note on the finding names it, and the final report lists it — by the finding's id, beside the phrase that finds that note, as it prints every list of findings whose detail a finding's block holds (Phase 7's gate, below); an entry citing some lines its file has and some past its end is written with the lines it has, the note naming the line left out. A value the script refuses — a path that is not a plain path from the root, or lines that are not line numbers — is never quoted, in the note or the report, and is named by its position in the finding's evidence instead. A finding whose re-verification contradicted it, or added to its evidence, and every place of whose evidence is missing — whatever statements of what was searched it also holds — is not written on that re-verification: it keeps the verdict, evidence and control it had before, its outcome reads `unprovable`, and the final report flags it as verification inconclusive because every place the re-derivation cited is missing, naming only the places the re-derivation gave. The exception is a contradiction its control forced — the finding owed a control and its control failed or was missing — since its earlier verdict rests on a search never shown able to find what it says is absent: a finding this run produced is written `NOT-PROVABLE` instead, keeping that control, with one entry naming the missing places, and the final report flags it as verification inconclusive because the control on the absence failed, or was missing, and every place the re-derivation cited is missing; a finding already on file is left exactly as it stands, with no successor, and reported as not verified by this run. Any other finding every cited place of which is missing keeps one entry saying so, its verdict unchanged, and the final report names it. Nothing here stops the run: its agent results are saved, so a stop would meet the same entry again on every resume. An entry the script cannot check is written as it stands and the final report names it, with the reason: its repository or frame set cannot be read, or the path is a symbolic link or a submodule, lies inside or beyond one, or cites lines in a file kept as a Git LFS pointer or passed through a filter at checkout, whose lines at the commit may not be the ones you see, or whose filter a partial clone cannot tell. The script runs no program a clone's own git configuration names, and fetches nothing. The run sends the script its findings in parts of at most 100 findings, so a large run's check fits the calls that carry it, typing each part again from the findings it is about to write and matching every result back to them by its path and lines; a finding whose results do not match back is written unchecked and named in the final report. The script gives up on a clone whose git stops answering, and checks for at most eight minutes a part; where it cannot run on a part, or does not finish, the final report says that part was not checked.

Behind Phase 9's consent choice, these are committed, pushed, and a pull request opened against the
specs repo's default branch — under the shared `brd/<KEY>-<slug>` branch prefix on the BRD route
(shared by every `/brd-*` command), or `prd/<KEY>-<slug>` on the idea route (shared with
`/create-prd`, `/update-prd`, [`/prd-proposal`](prd-proposal.md) and `/docs-workflows:release-notes`), the slug in ASCII (`ö` as `o`). Where such a branch is
still open and unmerged — an `/update-prd` or a `/prd-proposal` one, say — the run commits onto it
and the findings join its pull request.
What looks like a secret in the lines the commit adds is asked about first: see *A question about what a commit adds* on `workflows-core`'s Environment reference page. If you have said in this run what to do with its files, the handoff does not ask again; a push needs its own word: see *What you have said about git counts* on the same reference page.
After you merge the pull request, run `/workflows-core:after-merge`, which the run names once it has
pushed: it checks the merge, brings the checkout back to the default branch, deletes the merged
branch and names the next command.

## Gates

- **Phase 0 — the level refusals, tested the moment the folder resolves.** A resolved `BRD-` root
  stops with `PRD_GROUND_ROOT_LEVEL`; a resolved `EPIC-` folder stops with `PRD_GROUND_EPIC_LEVEL`.
  Grounding happens at the slice, or at an idea-route PRD folder, and nowhere else.
- **Phase 0 — `require-on-main`, on whichever artifact the route makes authoritative.** On the BRD
  route, this slice's inventory and its ledger, separately — the inventory's own stops name whether
  it is missing from the folder or merely unmerged, because re-running the producer on the second
  would rewrite it; no grounding starts until the command that wrote them — `/brd-split` on the
  parent, since a root is refused before this gate — has merged its output. Past both gates, the
  slice must also agree with its parent's ledger (`PRD_GROUND_SLICE_UNRECONCILED`), because a carve
  cancelled mid-walk leaves provisional files that pass both.
  On the idea route, `prd.md` itself — a claim list read off an unmerged artifact would ground a
  document `/create-ard`, `/specify` and [`/epics`](epics.md) cannot yet see. See "What it needs" above for the exact stop
  conditions on each route.
- **Phase 0's last step, and every phase after it — the run's folder.** Three stops are the run
  folder's own ([Stopping and resuming](#stopping-and-resuming)). `PRD_GROUND_RUN_TAKEN_OVER`, in
  whichever phase: another session has resumed this run, or started it over, so this one stops at
  once and writes nothing more — no cost entry, no terminal commit, no `Run folder kept:` line and no
  Final report, or no part of it beyond those already printed. `PRD_GROUND_WRITE_INTERRUPTED`, on a resumed run whose earlier session stopped
  part-way through Phase 8's writes, where you answer *Stop* rather than restore the files: they are
  left as they are now, and the folder keeps the copies a restore needs, so running the command again
  and resuming asks once more, and restoring puts them back and writes them again. `PRD_GROUND_WRITE_RECORD_LOST`, on a resumed run
  whose earlier session finished Phase 8's writes, where the record of what that session settled,
  or one of its parts, cannot be read, the stop naming which: the run cannot hand the findings off or report on them, and the stop says to review
  the files under `grounding/` and hand them off yourself, or to run the command again and start over.
- **Phase 3 — baseline integrity, run by the orchestrator itself, not delegated to an agent.**
  Every repository is pinned and proven clean in content — not merely in `git status` — before
  Phase 5 dispatches a single agent. `code-grounder` and `grounding-verifier` each separately
  re-verify their own pinned commit against `HEAD`, but that check alone cannot see a dirty
  working tree sitting around an otherwise-matching `HEAD`; this phase is what closes that gap.
  Each repository's outcome is recorded as a `[CG#n]` finding like any other and is verified like
  any other — but it answers a question about a *repository* rather than about a requirement row, so
  it is never `consumed_by` anything, and the downstream reports that list what is still unconsumed
  exclude it. Counting it would
  put one item per repository into every such report forever, with no action that could close one.
  It owes no positive control: the three commands are git's own report over the whole checkout, not
  a search that could have missed something. And each run that grounds code records a fresh one per
  repository and supersedes that repository's earlier baseline findings — each one an earlier
  `grounding/baselines.md` entry records by id — rather than re-verifying them, so a repository
  carries one live baseline finding however often the folder is re-ground. **No two repositories
  may stand at one commit** (`PRD_GROUND_AMBIGUOUS_PIN`), repositories told apart by remote slug:
  two this run resolved at the same `HEAD`, or one whose `HEAD` is a pin `grounding/baselines.md`
  records for another, stop the run before any grounding. A finding records a commit and never a repository, so this is what lets every
  later phase read a finding's repository off its commit. Two clones of one project at one commit
  are the usual cause, and the stop names both and the re-run that separates them — or, where the
  file records the other under a name no clone you have carries, asks you to check out another
  commit, since naming it would resolve nothing. A clone with no readable `origin` is named by its
  directory's basename, so before that check, where the file records no entry under that basename
  but records a name no clone carries at this clone's commit, an ancestor of it or a descendant of it — a renamed
  directory, or an entry recorded under another name for it — the run asks whether it is the same repository,
  and on *Same repository* records it under the earlier name, so one repository is never recorded
  under two. The one case it
  does not cover is the earlier pin of a repository a `--rebaseline` pass re-pins, where
  `grounding/baselines.md` already records a second repository at that pin: that pass retires every finding at the pin, whichever repository ground it, and
  a class-4 `[DG#n]` citing one of them is superseded through the cascade, with its note.
- **Phase 4.5 — documentation is a lead and a divergence, never evidence.** No `[CG#n]` or
  `[DG#n]` may cite a documentation page in its `evidence`, under any verdict, in any phase — and
  a repository's own prose is documentation too. Which files those are is a closed list read off
  the path: `CLAUDE.md` and `AGENTS.md`, `.github/copilot-instructions.md` and the files under
  `.github/instructions/`, `.claude/rules/` and `.cursor/rules/`, any `README*`, any `.md`, `.mdx`,
  `.rst` or `.adoc` file, and a `.txt` file under the top-level `docs/` — a code or configuration
  file under `docs/` is not one. `code-grounder` and `grounding-verifier` never give one as an
  evidence path, as at most a lead to the code that is evidence (a search that found nothing is
  stated in words, so naming a README searched is not citing it), and the orchestrator rejects a
  finding that does: a grounder's is re-dispatched once into the same finding id, then stops the run
  with `PRD_GROUND_DOC_EVIDENCE`.
  Grounding answers whether a claim is true of a *specific commit*,
  and a document is a claim
  *about* behaviour rather than the behaviour: citing one would let a confident, stale page satisfy
  a claim the code does not — exactly the failure the `NOT-PROVABLE` verdict exists to make
  sayable. The digest is therefore never passed into `code-grounder`, `design-grounder`, or
  `grounding-verifier`, whose input contracts carry no documentation field. The orchestrator uses
  it twice: as a **lead**, surfacing a page that names a subsystem no resolved repository covers so
  the operator can add that repository before Phase 5 dispatches — one question for every lead, after which an added repository is resolved and pinned like the rest, the cost statement is printed again with the new count, the class floors at SIGNIFICANT once more than one repository is in the set, and the shared-pin check runs again over the whole set; and as a **divergence**, recorded
  in Phase 8. A divergence gets **no identifier of its own** — it names the verified `[CG#n]` it
  diverges from instead, because a divergence is not an answer to a requirement premise, and a new
  prefix would sit permanently unverified in a namespace where an unverified id blocks
  [`/brd-split`](brd-split.md).
- **Phase 7 — `grounding-verifier` over every finding, frontmatter-pinned to Opus (no override unless `--enforce-model`/`WORKFLOWS_ENFORCE_MODEL` enforces one).** Every finding the run holds
  is verified, except any already reading `SUPERSEDED`: its own, and every `[CG#n]` already on file
  pinned to a repository whose `HEAD` still matches its recorded pin (none under `--no-code`), but
  never one on a reworded requirement (above), a `[DG#n]` already on file, or an earlier baseline finding (the run supersedes a
  repository's for the fresh one it records, and any other repository's is not this run's to
  re-check). A retired finding keeps the outcome it had, and re-deriving it could only bring it back to life beside its successor. It runs in batches of up to 25 findings per repository or frame set, each in two dispatches: a blind re-derivation that is handed each finding's requirement and source and never its verdict, evidence, control or citation — and refuses a dispatch that carries one, which stops the run with `PRD_GROUND_VERIFY_UNBLIND` — then a comparison that runs the original's control and settles the outcome without changing the blind result. A finding whose result comes back incomplete is re-dispatched once in each verification pass and in each second opinion (below) — the first pass, and the class-4 sweep's re-check of a design finding whose cited code finding this run rewrote. Where a re-dispatch's blind verdict differs from a usable one it replaced — one lacking only the positive control its own absence claim owed, or one whose every evidence entry the comparison listed as false where no second opinion weighs it (below) — the outcome is decided on the re-dispatch alone, and the finding's notes name both verdicts and why the first was made again, while the final report lists the finding by id beside the phrase that finds that note. A `contradict` on a differing blind verdict that the comparison disputed and the control did not force, its blind verdict lacking only that control, is not replaced: its re-dispatch is its second opinion (below), weighed against it. The comparison is handed the blind result verbatim, copies it into its return and checks the copy against it before it returns, and its copy counts as changed only where a structured value changed — the re-derived verdict, an evidence entry's path or lines, or a control's result — never where a free-text note was reworded. The comparison also checks every entry of the blind result's evidence that names a file, whatever the outcome, and lists those whose lines do not show what the entry says, each by its position, path and lines and whether the verdict rests on it — a line past the end of its file, or a route the entry calls unmounted that another router mounts. Listing one changes nothing in the blind result: the run never writes a listed entry into a finding, the finding's notes say which entry was left out and why, and the final report lists each finding that left one out, by id, beside the phrase that finds those lines; an evidence list whose every entry is listed disputes the blind result (below), and no `contradict` is ever written with an empty evidence list. A finding without a
  verifier outcome is never treated as evidence. **The outcome is first reconciled against the verdict
  the verifier re-derived**, which it returns on every outcome, since the two verdicts decide it: the
  same verdict is `agree`, or `extend` where evidence is added; a re-derivation that could not settle
  what the finding settled (`NOT-PROVABLE` over another verdict) is `unprovable`, so the finding
  stands, marked inconclusive, and the report lists it by id; any other difference is `contradict`. A
  return labelled otherwise is normalised and reported.

  **Something the code does not have gets one verdict**, whatever the requirement says of it: `AMENDED`,
  corrected to *the surface does not exist at `<commit>`; the rule is a requirement on new work*. Reports
  written by an earlier release can say `REWRITTEN` where the requirement read as though the thing
  existed. Such a finding keeps its word, counts as the same verdict in every later check, and is neither
  superseded nor reopens a decision for that.

  **A second, independent route to `contradict` runs off the finding's positive control.** The
  verifier decides first whether the finding owed one at all — a baseline finding owes none, and
  neither do three of the four `[DG#n]` classes: classes 1 and 3 resolve against the requirement
  inventory the caller handed in, which is a lookup rather than a search, and class 4's code half
  belongs to the `[CG#n]` it cites — then runs
  any control it finds rather than reading it. A control that owed to be
  there and is not, or one that fails on a finding whose verdict **rests on** the absence,
  normalises to `contradict` even where the verifier's own search or reading also found nothing: two
  searches or readings sharing one blind spot is the state a control exists to expose. The one
  exception is a finding already reading `NOT-PROVABLE` with its own failed control recorded — that is what the format tells
  a writer to do, and reproducing its result is agreement. The final report counts every outcome any of four routes forced — the two verdicts, where the return was labelled otherwise, a control, a dispute settled `unprovable` (below), or a re-verification settled `unprovable` because every place it cited is missing (see *Every place a finding cites is checked before it is written*) — the first three read from the verifier's own fields, those of a comparison that raised a dispute included — a `contradict` the verifier returned itself on a missing control counts as one the run normalised — and the fourth from the citation check's result, and names each by finding id. It also groups the contradicts by cause, each group with its count and findings: forced by a control, a verdict split for each pair of verdicts (`NOT-PROVABLE → AMENDED`, say), and any other — so a cause that dominates a run reads as one line. The run does not pause on a dominant cause. Every list of findings in the final report is printed the same way, and drops nothing: the findings alike in every value the list gives share one line, with their ids; where the list also gives text, a path or another finding's id, that line names the file and the phrase that finds the detail in each finding's block, wherever the block holds it, and a finding whose detail no block holds is printed in full — as are every rewrite, unresolved reference, unchecked citation, retry that came out the same, extension with nothing new to add, code grounder's note and deferred design gap. A report longer than one part is printed in parts, each a message of its own headed `Final report, part <i> of <n>`: the lists in the earlier parts, printed just before the resume pointer is written, and in the last — the one a headless run returns — the verification block, the counts and tally, the untrusted-content notices (or, where there are more than 20, where to find them) and the closing lines, ending on the BRD route with the ledger line. **A `contradict` the comparison disputes
  gets a second blind opinion.** The comparison never changes the blind result, but it flags one whose
  own evidence does not establish its own verdict — a listed entry the verdict cannot stand without, and an evidence list whose every entry it listed, among them — never one merely because the original's verdict
  differs. A `contradict` resting on a flagged blind verdict is re-derived blind once more — by its re-dispatch, where that blind verdict also lacked the control it owed — unless
  the control forced it: that route takes precedence even where the blind verdict also differs, and
  the control gives the same result on every run. Where the two blind verdicts agree the
  `contradict` stands, unless the second comparison listed every entry of its blind evidence — and where the second comparison disputes its own blind result in any other way, it still stands, and the final report lists it as **upheld, still disputed by the comparison**; a `contradict` the control forced whose comparison disputed it is named the same way, **forced by its control, still disputed by the comparison**, and a dispute on any other outcome, which takes no second opinion either, is listed as **still disputed by the comparison**. A result no second opinion weighs — any but a `contradict` on a differing blind verdict the control did not force, and never a second opinion's own result, which is settled as below — whose comparison listed every entry of its evidence is re-dispatched once like an incomplete result; where the re-dispatch's comparison lists every entry again, a `contradict` the control forced writes nothing and is not verified, as an incomplete result is (below), and any other result becomes `unprovable` as below, its blind evidence written nowhere, and the report flags it as verification inconclusive because every entry of the blind evidence was found false. Where the two blind verdicts agree but the second comparison listed every entry of its blind evidence, nothing is left to write: the outcome becomes `unprovable` as below, and the report flags it as verification inconclusive because every entry of the second blind evidence was found false, naming the verdict and every listed entry. Where they disagree the outcome becomes `unprovable`, the finding keeps its
  verdict, its notes record the two verdicts and the dispute, and the report flags it as
  verification inconclusive, naming both verdicts — and, where the second blind verdict is the
  finding's own, says so, since the settlement compares the two blind verdicts only and the
  finding's agreement with one of them is not a vote. The second opinion is not a retry, and its own
  dispatches get one retry of their own — save a re-dispatch that serves as one, which gets none. A `contradict` outcome on an own-run
  finding — one this run produced, which nothing outside this run cites yet — rewrites it in place:
  same id, replaced verdict and evidence. On an on-file finding — one an earlier run wrote, which a
  decision may already cite — it supersedes the finding instead, keeping its verdict as
  `prior_verdict`, and appends a successor with the next id carrying the verifier's verdict, so an
  existing citation keeps resolving and [`/brd-interview`](brd-interview.md) sees the change as it
  sees any re-grounding; a class-4 `[DG#n]` citing a code finding superseded this way is superseded
  with it, its note saying in words which re-grounding re-derives it and the final report giving the
  command: `--no-code` where the code finding has a successor, and a plain re-run where it has none,
  since that re-grounds a claim nothing on file answers. An `agree`/`extend`/`unprovable` outcome
  is recorded alongside the finding unchanged (`extend` also
  adds the evidence the verifier's own search turned up that the comparison did not find false and the finding does not already hold: an
  entry whose lines overlap those of one the finding cites on the same file widens that entry's
  lines, keeping its note, and any other is appended). Which anchor each finding
  is verified against depends on what it rests on: a `[CG#n]` and a class-4 `[DG#n]` are re-derived
  against the pinned repository, a class-1/2/3 `[DG#n]` against the frame set it was reconciled
  from. A verifier that
  refuses rather than verifying (a moved `HEAD`, a repository or frame set no longer resolvable)
  stops the run before Phase 8 writes anything — as a dispatch of any of the three agents that fails outright, returning nothing the run can read, does (`PRD_GROUND_DISPATCH_FAILED`; resuming dispatches it again) — and so does a finding this run produced that is still
  incomplete after its retry in the pass that dispatched it (`PRD_GROUND_VERIFY_INCOMPLETE`) — save a result no second opinion weighs whose every evidence entry is still listed, which becomes `unprovable` as above unless the control forced its `contradict` — so no finding is ever written
  without an outcome, which is what keeps `/brd-split`'s own verification gate reachable on the BRD
  route. A finding is incomplete when it is missing from a return, has a blank `own_evidence`, is a result no second opinion weighs whose every evidence entry the comparison listed as false (above), is an
  `INCOMPLETE` entry carrying no outcome, has a comparison echo that differs from the blind result, has a comparison that returned no list of false evidence, or one whose entry lacks its position or whether the verdict rests on it, names no entry, the wrong one, or one another entry names too, or
  is a `contradict` whose return lacks the positive control the rewritten finding would owe. The same
  incomplete return on an on-file finding, after its retry, writes nothing, save that same `unprovable`: the finding keeps the
  verdict and outcome it had, the report names it as **not verified by this run**, and the run
  continues. An `agree`/`extend`/`unprovable` finding whose blind verdict still lacks its owed control
  after the retry proceeds through the normal reconciliation.

## When it is worth running (idea route)

Grounding is optional here and nothing gates on it, so the signal is worth stating rather than
leaving to be discovered after paying for a run. It earns its cost where the PRD describes an
existing product being extended: an `[AC#n]` the code already satisfies is scope that does not need
building, and a premise the code contradicts is a requirement that would have been built on sand —
both found before an architecture or a specification is authored against them. It earns little on a
greenfield PRD, where every finding is a verified absence — true, and low-information — and each one
still costs an independent Opus re-derivation (Phase 7, batched, frontmatter-pinned, no override unless `--enforce-model` enforces one). Phase 1 states that cost as its first output on every run that grounds code: the claim count; the findings each repository adds, one per claim plus its baseline; the verification batches and dispatches those take, and those each frame set's design findings take; the model they run on, Opus unless `--enforce-model` sets another; how many claim findings already on file, baselines excluded, a re-run re-verifies; the dispatches of both fan-outs — each repository's grounding dispatches, one for every 30 claims or part of 30, so one where it has 30 or fewer, and each frame set's design dispatches beside the verifying ones — one, where there are 30 claims or fewer, and otherwise one for the frame-only class and one for every 30 claims or part of 30 — plus one for each finding sent back for citing a documentation file, which it cannot count in advance; and an estimate, said to be one and neither a measurement nor a bound, of the tokens and the hours of wall clock those dispatches take, with its formula and the two figures it assumes printed in the line — 1 to 3 million tokens a dispatch, a flat figure that does not grow with the claim count, so a grounding dispatch over many claims can take more, and 30 seconds a claim or a finding, borrowed from the cap on each claim's code search, which bounds that search and nothing else — and a note that a run of this size can span days. The Final report repeats the verification arithmetic as a verification block filled in with what the run actually dispatched, derive, compare, retry and second-opinion dispatches included, since a headless run may not show Phase 1's lines; where the report is printed in parts, that block is in the last part, the one a headless run returns. The Final report names a greenfield PRD outright rather than only reporting its findings: where every claim comes
back a verified absence, it states plainly that this PRD is greenfield against the repositories
resolved, instead of presenting a wall of absences as a mixed result — a second run over the same
folder is exactly what that headline exists to make unnecessary.

## Example

On the BRD route, ground a slice once its parent's `/brd-split` has carved it and that pull request
has merged:

```
/product-workflows:prd-ground ACME-001-01
```

The run resolves the slice, gates its inventory and ledger on main, resolves the repositories in
scope and the documentation root, pins and proves each repository clean, grounds every `[BR#n]`
claim against code and any exported design frames, independently re-derives every live finding on Opus (frontmatter-pinned — no override unless `--enforce-model` enforces one),
assigns horizons against any declared prerequisites, writes the findings, and offers to branch,
commit, push, and open a pull request. Its next-step offer names
[`/brd-split`](brd-split.md) running in `allocate-only` mode: this slice's ledger is walked to a
recorded fate, but no child is created, because nesting is capped at one level. The exception is a
slice holding a design frame set the run could not reconcile, which `/brd-split` refuses: there the
offer recommends `/workflows-core:frames` — which ships in the companion plugin — to write the
missing index, and a `--no-code` re-run here to ground the set, before `/brd-split` can be taken at
all, naming first, by its position, any set it read nowhere because its folder name is outside the
folder-name class, to be renamed before `/frames` can index it; where no set lacks an index and the
blocker is such a set, or a design/ folder that cannot be listed, it recommends that repair itself —
the rename, or making the folder readable — before `/frames` and the re-run; where the set's index is intact and its frames are gone, it recommends restoring them and the
`--no-code` re-run instead, since `/frames` writes nothing over an empty set. Above the offer, the run
names every image in the parent's captured source that a row of this slice cites and no frame set
holds, with the route that grounds it — a report only.
`/brd-split` is not where the route ends: it hands on to
[`/brd-interview`](brd-interview.md).

On the idea route, ground a PRD once [`/create-prd`](create-prd.md)'s handoff has merged:

```
/product-workflows:prd-ground ACME-77
```

The run detects the idea route from the absence of `brd-link.md`, gates `prd.md` on main instead of
a ledger, builds its claim list from the PRD's own `[AC#n]`/`[FR#n]` rows (reporting the count and
the excluded prefixes, and handing on beside a claim the text of each requirement it cites), then runs the same repository resolution, pinning, fan-out, verification,
and write as the BRD route. Its next-step offer names [`/create-ard`](create-ard.md) and
[`/specify`](specify.md) side by side, with [`/update-prd`](update-prd.md) named first wherever a
*requirement* claim came back `CONFIRMED` — the one of
the six verdicts that says the premise holds with evidence, so a
PRD asking for something the code already does is worth revising before an architecture or a
specification is authored against it. It is not recommended by itself, since a criterion that asks for
something to stay as it is comes back `CONFIRMED` too: the question lists those apart. The count beside it is of distinct requirement claims; the
baseline finding the run writes per repository is `CONFIRMED` too, and is not one of them.

## What it offers next

Phase 10's offer depends on the route, and nothing is run for you. An offer marked *after the merge* says what has to reach the specs repo's default branch first, worded for how this run's handoff ended. A run that stops before it writes findings makes no offer beyond the stop's own remedy. A stop or *Cancel* still writes the session-cost entry and ends with the terminal commit of the specs repository and its `Specs repo:` line, with no resume pointer — and with no session maintenance or feedback either, save after a stop in Phase 3, 5 or 7, which runs both. These stops run none of this: `PRD_GROUND_TYPED_ONLY`, where the model started the command and nobody elected a run, `PRD_GROUND_RUN_TAKEN_OVER`, where another session has taken the run over ([Stopping and resuming](#stopping-and-resuming)), and a stop at the run's start where `python3` cannot run the specs-repository script. A stop taken once the run's folder is open also prints, after its own message, a `Run folder kept:` line, save the two that section names. Where `SPECS_PATH` is unset or misplaced, the cost entry stays in the run's printed output and nothing is committed.

**On the idea route:**

- [`/specify <KEY>`](specify.md) (PE) — [`/update-spec <KEY>`](update-spec.md) where the folder has a merged specification — and [`/create-ard <KEY>`](create-ard.md) (PA, optional), side by side and both after the merge; neither is recommended over the other.
- **Where any requirement claim came back `CONFIRMED`** → [`/update-prd <KEY>`](update-prd.md) (PM) first, not recommended over the others, with the count of distinct claims and those that only ask to keep what is there listed apart; it waits for nothing. The baseline finding does not count.

**On the BRD route** (always a slice):

- **A requirement still `unallocated` in the slice's ledger, and no frame set left unreconciled** → [`/brd-split <BRD-KEY>`](brd-split.md) (recommended), after the merge. It runs `allocate-only` on a slice, so no child is created. [`/brd-interview`](brd-interview.md) comes after it, and `/brd-split` offers it.
- **Every requirement allocated already, and no frame set left unreconciled** — you ground the slice again, with `--rebaseline` say → [`/brd-interview <BRD-KEY>`](brd-interview.md) (recommended), after the merge. `/brd-split` would have nothing to do.
- **A frame set with no index, or one on disk and missing from the census** → `/workflows-core:frames <BRD-KEY>` (recommended), from the companion `workflows-core` plugin, to write the index, then a `--no-code` re-run of this command. Any set named outside the folder-name class is named above the offer by its position, with the advice to rename it first: `/frames` indexes no such set. `/brd-split` is not offered: it would refuse the slice. Nor is `/brd-interview`, on a slice allocated already: it would ask nothing about a set nobody has read.
- **A frame set named outside the folder-name class, or a design/ folder that cannot be listed, and no set lacking an index or missing from the census** → *Repair the frame sets nothing can read* (recommended), which prints each such set by its position with the advice to rename it — or says to make design/ readable — then `/workflows-core:frames <BRD-KEY>` and a `--no-code` re-run, and runs nothing.
- **A frame set whose index is intact but whose frames are gone, and no set of the two lines above** → restore the frames, then `/prd-ground <BRD-KEY> --no-code` (recommended). Where a set of either line above stands beside it, that line's offer is shown instead, with each set whose frames are gone named above it, by its index path, with this repair.
- **A declared prerequisite slice whose decisions are not frozen and on the default branch yet** → *Decide a prerequisite first* beside the options above. It prints `/brd-interview <PREREQ-KEY>` for each such slice — or, where the run printed a `Landed copy:` line for that slice's `decisions.md`, the landing of the handoff that wrote it, with `/brd-interview` for after it only where its decisions are still not frozen once landed — and a re-run of this command once its decisions are frozen and on the default branch, and runs nothing.

Above any of these lists, the run names every customer image a row of this slice cites that no frame set holds — a copy only a set named outside the folder-name class holds counting as none, since nothing reads that set — a report only.

## Stopping and resuming

A session can end in the middle of a run — a crash, a container restart, usage limits that stop you for hours. So the run keeps its working state in a **run folder**, which it opens at the end of Phase 0, once every Phase 0 refusal has had its chance, and running `/product-workflows:prd-ground <KEY>` again on the same machine offers to continue it. The folder lies outside every repository and is readable by you alone, so nothing in it is ever committed; where it lives, and how to keep it across a container restart, is on `workflows-core`'s own environment page. It is named after this command, the key and the specs repository — by its `origin` — and not after the directory you start in, so a run started from another directory finds it, and another project whose own specs repository holds the same key gets a folder of its own. Where no folder can be made or written — a full disk, a directory you cannot write — the run prints one `NOTE:` line and goes on exactly as it would without one, and cannot then be resumed; a folder that stops being usable mid-run is met the same way.

**What a resume reuses.**

- **Agent results.** Every result of `code-grounder`, `design-grounder` and `grounding-verifier`, and of Phase 4.5's one-claim re-dispatch, is saved once the run has gone on with it. A return that stops the run is never saved, nor is a dispatch that fails outright and stops it, so the run that resumes after that stop dispatches it again rather than meeting the same stop on a saved result. A resumed run reuses a saved result only while the dispatch it would make now is the same — the same clone at the same commit, the same claims and findings, the same frame-set files — and the agent's instructions and its model are unchanged, save a result you choose to keep (below); it dispatches the rest. An agent cut off mid-flight is dispatched again. Phase 4.5's `docs-grounder` is not saved, and runs again. Phase 11's maintenance dispatch is not saved either, but its step is made once (*The closing steps*, below). The Final report of a resumed run says what it reused, on one line — `Resumed: <r> saved agent result(s) reused, <d> dispatched (…)`, in all and for each agent — or, where it went on from the handoff, that it reused and dispatched nothing; a resume that redid work you expected it to reuse shows there.
- **Your answers.** Phase 1's repository questions, Phase 3's rename question and its question on repositories that moved, Phase 4.5's leads question and Phase 9's handoff choice are recorded with what you were shown. A resumed run reuses each while the question it would ask is shown the same, printing `Answer reused from earlier in this run — …`, and asks again where it is not: Phase 4.5's documentation pass runs again, so its leads question is asked again wherever it returns other leads. An answer that ends the run — a *Cancel* in Phase 1, Phase 3's typed *cancel* or its *Stop* — and *I'll clone it — wait* are never recorded, so a resume asks again rather than stopping, or waiting, on the same answer; Phase 9's *Cancel* only declines the handoff, and is recorded like any other answer. Every other question is asked again. To answer a recorded question again, start over.
- **What the run settled.** Each repository's pin and its place in the numbering are recorded, and so is the horizon Phase 6 settled each finding at, which a resumed run takes while the prerequisites' frozen decisions it was settled against are unchanged — so, where nothing they rest on has changed, findings are numbered and settled as the earlier session did. A part of that record that cannot be read is no stop: the findings it settled are settled again, against the same decisions. What Phase 7 decided on each verifier result — each finding's outcome, its retry or second opinion, and how a dispute was settled — is recorded beside that result too, so a resumed run that reuses the result reads the decision back rather than making it again — save a dispute's settlement whose first blind re-derivation has been made again since, which it settles again against the new one — and its verification figures come out as they would have without the stop.
- **Phase 8's writes and Phase 9's handoff, each made once.** Before Phase 8 first writes, the run copies into the folder each file it may write that exists — `grounding/code-grounding.md`, `grounding/design-grounding.md`, `grounding/baselines.md` and, on the BRD route, `coverage-ledger.md`. A resumed run whose earlier session finished Phase 8 runs none of Phases 1 to 8: it goes on at Phase 9, or at Phase 10 where the handoff was made too, from the record that session saved — an index and the parts it names, its final-report lines among them — and grounds nothing again. One whose earlier session stopped part-way through Phase 8's writes first asks whether to restore those files to how they stood before that session began writing and write them again — recommended — or to stop. A handoff an earlier session began and never recorded as finished is made again on the branch that session made or found, where that branch is not merged, and shares a commit with the default branch where the clone is complete, so nothing is committed twice. On the BRD route, where an earlier session's Phase 8 left `coverage-ledger.md` changed and uncommitted on your default branch, Phase 0's ledger gate does not stop the resumed run on that change, which is the run's own.

- **The closing steps, each made once.** The maintenance step, the feedback, the session-cost entry and the resume pointer are each recorded as made on a finished run, and a resumed run skips those an earlier session finished rather than making them a second time. The maintenance agent's report is kept in the run folder as it returns, with which agent wrote it, and the feedback is drawn from that saved report — under `--skip-feedback`, so is whether there is any defect to persist. A maintenance step an earlier session began and never recorded as finished is dispatched again only where its report was not saved. Where `--skip-feedback` is on for the session that goes on and was off for the one that saved the report, or the reverse — whether you typed the flag or `WORKFLOWS_SKIP_FEEDBACK` changed — or where the run does not know which agent saved it, the agent this session's setting names is dispatched again and its report replaces the saved one, unless an earlier session already wrote the feedback: then nothing is made again, and the run says the feedback was written by an earlier session. A feedback step an earlier session began and never recorded as finished runs again on the saved report: each entry that session logged is skipped as already logged, save one whose short slug comes out differently this time, which is logged a second time — and, where the report was made again by the other agent, an entry that session logged may stand beside this run's. A stop's closing steps are not recorded as made: after a stop in Phase 3, 5 or 7, which runs maintenance, feedback and the cost entry, the session that finishes the run makes its own.

**The question it asks.** On a start that finds this run unfinished, the run asks whether to resume it — recommended — or start over, showing when it started, when it was last written, the last phase it logged and how many agent results it holds, and also:

- where another session owns the run, that the session may still be running in another terminal or container, and that resuming takes it over;
- where the arguments you typed differ from those it ran with, both: resuming goes on with the arguments typed now and redoes the saved results they change, so a stop that names a flag to add — `PRD_GROUND_NEEDS_REBASELINE`'s `--rebaseline` — is resumed by typing the command with it; the run then records them in place of the earlier ones, and a later start compares with these;
- unless an earlier session finished Phase 8's writes, each repository that has moved since this run pinned it, with how many saved results that leaves unused, and each it can no longer read where it pinned it — and, where a moved repository's findings fed a design pass, that each design pass they fed is done again too wherever those findings come back otherwise, and with it the `[DG#n]` verification it feeds wherever its own findings do;
- that resuming reuses each answer the run recorded while its question is unchanged;
- where an earlier session finished Phase 8's writes, that resuming goes on from the handoff and grounds nothing again, or, where it stopped part-way through them, that resuming first asks whether to put the files back, and starting over leaves them as they are now.

*Start over* deletes the folder, its saved results and recorded answers with it, and the run goes on as a new one.

**Moved repositories.** A resumed run that reaches Phase 3 pins each repository again there. A pin `grounding/baselines.md` already records decides first, as on any run: for a repository that has moved off it the run asks whether to ground it again or to stop, unless `--rebaseline` is given. Otherwise a repository whose `HEAD` has left the pin this run logged is pinned at its new `HEAD`, and its grounding and verification are redone, and so is every design pass that carries this run's code findings — every one but a frame-only pass — with the `[DG#n]` verification it feeds wherever those findings come back otherwise; every other repository's saved results are reused. The Final report says `<repo> moved since this run pinned it (<old> → <new>); its grounding is redone`.

**Changed instructions or models.** A saved result is also tied to its agent's own instructions — the `code-grounder`, `design-grounder` or `grounding-verifier` file — and to the model it ran on, so a plugin update that changes one of those three agents, or a session that resolves another model for them, makes it stale. A shared reference an agent reads while it works does not count: a change to one between two sessions — to `grounding-verifier`'s `grounding-format` reference, say — leaves the saved results reused, as written under the reference before it. A resumed run counts the stale results at the end of Phase 2, once it knows the model: ten or fewer are redone without asking, one line saying how many and why; more than ten, and it asks *Resume and redo them*, *Resume and keep them* or *Start over*, recommending none, where *Start over* begins a new run at Phase 1. Of those, a `grounding-verifier` result written below Opus is redone whatever you answer, since every verification is an Opus re-derivation. Answering *Resume and keep them* reuses any other stale result only where the run comes to its dispatch again with the same input: one whose input changed as well — the command's own text for that dispatch, which an update changed too, or a file the input is built from — is redone whatever you answer. The Final report names each kept result the run did not dispatch again, on a `Kept from earlier agent instructions or models:` line.

**One session per run.** Resuming takes the run over, and so does *Start over*, whose new run stands at the same place: where Claude Code names each session, a session still running the run, in another terminal or container, stops with `PRD_GROUND_RUN_TAKEN_OVER` the next time it writes to the folder, writing nothing more. An agent that session had already dispatched may keep working until then. Where a session has no name from Claude Code, nothing tells the two apart, and neither stops.

**Blind verification.** Each blind `mode: derive` result is saved apart from every grounder's result, under a name that does not say whether it is a first check or a second opinion, and in that mode the verifier reads nothing else in the folder but the claim-list files its dispatch attaches, which hold the requirements' ids and text and no finding's answer. A resumed run reuses this run's own verification and never an earlier run's: *Start over* deletes the folder, and a run that finishes removes it. Claude Code can copy what you write in the conversation to an agent that starts later. So while the findings are being checked, keep back what you think of a single one, and say it once the report is there. A checker that saw such a remark takes nothing from it, and the final report names the finding.

**When it stops, and when it finishes.** A stop the run takes once its folder is open keeps the folder and prints, after its own message, `Run folder kept: <folder> — run /product-workflows:prd-ground <the arguments> again to resume.`, with the arguments you typed, less `--from-split`, and with any change the stop asks for — save `PRD_GROUND_RUN_TAKEN_OVER`, and Phase 0's held ledger stop (an uncommitted change to `coverage-ledger.md` on your default branch) on a run that has only just made its folder, which removes the folder, since it holds nothing yet. After `PRD_GROUND_WRITE_RECORD_LOST`, which resuming would only meet again, the line says so and names *Start over* instead. A stop earlier in Phase 0 prints no such line: the run has not opened its folder yet, and one an earlier session kept stays as it was. A run that finishes removes its folder just before its terminal commit, or says in a `NOTE:` why it could not, in which case a later run removes it with the other old folders below; where another session took the run over at that point, it prints a `NOTE:` and ends there, with no terminal commit and no last part of the final report. A folder no session has written for 30 days is removed by the next run of any command that keeps one.

**It writes over nobody else's marks.** Before its first write the run fetches the default branch. Where another session has changed the slice's grounding files or its coverage ledger there meanwhile — a command that marked a finding as used, say — the run stops with `PRD_GROUND_FILES_MOVED`, names the files and prints the command that brings the change into your checkout. Run it again afterwards: it takes up what it had saved. Where it could keep no run folder, it goes on and names the files in its report instead.

**It writes through no symbolic link.** Where a file under the folder's `grounding/`, that folder itself or, on the BRD route, `coverage-ledger.md` is a link, the run stops with `PRD_GROUND_WRITE_LINK`, naming it, and writes nothing there: git keeps a link and never what it points to, and one somebody committed can point anywhere on your machine. Put the file or the folder itself there and run the command again: it takes up what the run had saved.

## See also

- [The BRD-to-PRD route](../brd-workflow.md) — the route's own diagram and parameter table, and where this command sits on it.
- [Workflow overview](../workflow.md) — the whole plugin on one diagram, the BRD route beside the idea route.
- [Roles and phases](../roles-and-phases.md) — what the `pm` role owns and hands off, on either
  route.
- [Model routing](../reference/model-routing.md) — the classification rules this command applies.
- The `addressing` reference (shipped in `workflows-core`, listed on its References page) — the `<KEY>` grammar and folder
  resolution this command uses, including how a slice
  nests inside its parent.
- The `grounding-format` reference (shipped in `workflows-core`, listed on its References page) — the authority for the finding
  record, the six verdicts, the two horizons, the baseline-integrity procedure this command's
  Phase 3 runs, and the four verification outcomes this command's Phase 7 acts on.
- [References](../reference/references.md) — the coverage ledger format: the ledger line every command of the BRD-to-PRD route ends its final report with, this one included on the BRD route.
- The `prd-format` reference (shipped in `workflows-core`, listed on its References page) — the `[AC#n]`/`[FR#n]`/`[US#n]` grammar this
  command reads its claim list from, on the idea route.
- The `document-lineage` reference (shipped in `workflows-core`, listed on its References page) — the lineage record each grounding file carries, and the
  upstream check run on `prd.md` on the idea route.
- The `docs-grounding` reference (shipped in `workflows-core`, listed on its References page) — the `$DOCS_PATH` resolution gate,
  the `docs grounding:` line this command shows verbatim, and the lead-only consumption mode this
  command's Phase 4.5 applies.
- The `read-only-repos` reference (shipped in `workflows-core`, listed on its References page) — the read-only posture this command
  holds toward every repository it resolves.
- The `run-folder` reference (shipped in `workflows-core`, listed on its References page) — the run folder this command keeps, which
  [Stopping and resuming](#stopping-and-resuming) describes; `workflows-core`'s own environment page says where it lives.
- [Agents](../reference/agents.md) — the full contracts for `docs-grounder`, `code-grounder`,
  `design-grounder`, and `grounding-verifier`.
- [Session cost](../reference/session-cost.md), [Session feedback](../reference/session-feedback.md),
  and [Resume and checkpoints](../reference/resume-and-checkpoints.md) — the terminal Phase 11 bookkeeping a finished run emits, of which a stopped one writes the cost entry, and the feedback too after a stop in Phase 3, 5 or 7, while `PRD_GROUND_TYPED_ONLY` and one stopped at its start where `python3` cannot run the specs-repository script write nothing, and one another session took over, nothing more.
