# /brd-split

On a **root** — a BRD that owns its source document — proposes candidate slices from a mandatory
slicing instruction, since a root is never ground and carries no findings to cluster by; keys and
nests a `PRD-` folder per confirmed slice with its own `brd-link.md`, an inventory of the rows it
inherits, and an unallocated coverage ledger of its own. On a **slice** it instead gates on every
grounding finding carrying a verifier verdict. Both runs then walk every unallocated coverage-ledger
row one at a time through four resolutions until none remain `unallocated`, and write `slices.md`
with the rationale for each slice and each deferral. Where **two or more** rows have an answer that is
already settled — on a parent, the rows of the slices you confirmed; on a slice, any row still
`unallocated` — the walk first offers to write them all in one confirmation, stating each row it would
write, and where it would write it, and letting any of them be held back. It then asks one at a time
about the rest only. Run on a **slice** it allocates but does not slice: the proposal and
child-creation phases are skipped and the walk offers its own four resolutions — the same count as
`full` mode, a different set. Run again on a **fully allocated root with an instruction**, and
finding at least one row it can move, it performs the **re-cut**: a row this BRD put off itself is
carved into a new slice, or given to one that stands, and a row it delegated
to a child whose own ledger now records `deferred-to` against it is re-pointed onto a sibling, in
either case only a slice that has not been interviewed — the one case in which this command re-allocates a row that already
carries a fate, apart from the key repair a removal performs (Phase 4.5), taken against the owner's
own written refusal and needing no flag.

## Who runs it

`/brd-split` runs in the [pm](../roles-and-phases.md#pm--product-management) role,
cost-attribution phase `brd-to-prd` — the phase shared by every command of the BRD-to-PRD route. It
is the only command of the route that runs at both levels: once on the root, right after
[`/brd-intake`](brd-intake.md), to carve slices from a slicing instruction; and once more on each
slice it carved, after [`/prd-ground`](prd-ground.md) has grounded that slice, to walk its ledger to
a recorded fate and hand on to [`/brd-interview`](brd-interview.md). There is a **third** occasion,
and it is a re-run on the **parent**, for what was put off: an instruction typed against the parent's now
fully-allocated ledger carves the next slice from the rows the parent deferred itself, and re-points
a row a grounded slice's own walk recorded `deferred-to` against onto a sibling — the **re-cut**. It takes no flag
and adds no command; it is this same command, on the same parent key, given the argument the route
already made mandatory for carving a root.

## Synopsis

```
/brd-split <BRD-KEY> [<instruction>] [--skip-costs] [--skip-feedback] [--enforce-model=<model>]
```

- **`<BRD-KEY>`** (mandatory) — the BRD to split and allocate. A key naming either level a
  BRD folder can occupy works, and the level decides the run mode (below). Resolved via
  `resolve-address`; format-validated only, never checked against a tracker.
- **`@<path>` in place of the key** — an `@` token naming an existing directory under `$SPECS_PATH/specifications/` is the address: it resolves that folder and nothing else, the run taking the key the folder asserts, and it is how you get past an `ambiguous` stop naming two folders that assert one key. Every bare token is then the instruction, save the first bare token, where it is the first and names the same key, which is dropped as the same address typed twice; a key inside the text stays text.
- **`<instruction>`** (**mandatory on a root that still has a row to place, optional on a slice**) — every token after
  the key (or every bare token beside an `@<path>` address), joined verbatim: a slicing instruction in your own words, such as `cover orders and
  measurements in the first iteration` or `slice everything this BRD still holds that no child
  covers`. **On a root with a row still `unallocated` it cannot be omitted**: a root is never ground,
  so it carries no findings to cluster candidate slices from, and the instruction is the only
  grouping signal there is — absent, the run stops with `BRD_SPLIT_NEEDS_INSTRUCTION`. A root run
  that proposes nothing needs none and does not stop: on a fully allocated ledger there is nothing
  to group, whether the run is a no-op or is there to resolve a standing empty child or reconcile a child out of step. **That is the
  one run on which the argument is otherwise free, and it is given a meaning there rather than a
  flag being added for it** — on a fully allocated root it selects the re-cut (below). On a slice it stays optional and seeds only the
  walk's per-row recommendation; omitted there, the walk offers each row with no instruction-seeded
  recommendation. It is prose and is never validated against anything — what it means is settled
  against this BRD's own rows in Phase 1.5. The three run flags below are stripped only where they
  are written before the key, or form a trailing run after the instruction, at the very end of the
  argument list; a flag written right after the key, with no such trailing run reaching back to it,
  is instruction text.

All three run flags apply to this command. `--skip-costs` (or `WORKFLOWS_SKIP_COSTS`) skips Phase 8's session-cost entry, still advancing the checkpoint and dropping any deferred cost record a [ceded](../reference/session-cost.md#ceded-runs) `/prompt-brainstorm` or `/prompt-grill-me` run left pending in this session — see [Session cost](../reference/session-cost.md). `--skip-feedback` (or `WORKFLOWS_SKIP_FEEDBACK`) narrows Phase 8's maintenance step to bugs-only, dispatching `defect-reporter` in place of `impl-maintenance` — see [Session feedback](../reference/session-feedback.md). `--enforce-model=<model>` (or `WORKFLOWS_ENFORCE_MODEL`) pins the one dispatched agent in this run — `workflows-core:impl-maintenance`, and, under `--skip-feedback`, `defect-reporter` — to one model; Phase 1.5's reading and grill and Phase 4's walk still run on the session's own model, since enforcement pins subagent dispatches and never the orchestrator's own inline work — see [Model routing](../reference/model-routing.md).

## What an instruction does

**It seeds two things on an ordinary run, and it decides nothing.** In `full` mode it seeds the Phase 2 grouping and the
Phase 4 walk's per-row recommendation; in `allocate-only`, where Phase 2 never runs, it seeds the
walk alone — which is what makes it a real argument on a slice rather than an ignored one. It can also
settle rows without a slice: *orders, then reports, defer the rest* proposes two slices and
recommends deferring every other row when the walk asks about it.

**Phase 2 shows the slices and then every row no slice carries**, so nothing is left out unseen; *Edit*
moves a row into a slice. **Where slices already stand**, each proposed group names the slice its rows
go to: the one that already claims them, or a new one, whether that slice has been interviewed or has a
PRD, and which rows another slice would lose. So a
run after a cancelled walk, or after a revised document, gives each slice its own rows back rather
than keying new slices beside them.

**Phase 1.5 reads it in two steps.** *Step A* places every row the instruction plainly determines,
asking nothing: a set operation over the ledger (*everything no child covers*) resolves entirely
here. *Step B* grills only the residue — one question at a time, each with a recommended answer,
**capped at five and gated on a value test: ask only where one answer places more than one row.**

**The value test is the real gate, and the reason is the fallback.** Phase 4 settles every
unallocated row regardless — one at a time, or inside its Step 1 offer where that fires — and
Phase 2's picker lets you move rows by hand, so an unplaced row costs nothing you were not already
paying, and a question that disambiguates a single row spends a turn to save at most one prompt that
was coming anyway. What earns a question is a terminology decision that
moves several rows at once. That also sizes the cap: in [`/idea`](idea.md) an unresolved bounded
question ships as a marker inside the artifact, so ≤10 earns its length; here the residue has a free
fallback, so ≤5 does.

**In `full` mode the instruction is the whole picture — there is no grounded one yet.** A root is
never ground, so Phase 2's clustering has nothing to weigh a placement against beyond what the
instruction itself says; whether a row is `NOT-PROVABLE` or `will-change` is not knowable until its
slice is ground, which is why grounding runs next. It is the slice's own walk — never this one —
that resolves a blocked row's disposition, with the finding already in hand.

**Nothing is invented for a row it could not place.** That row is left unclustered and walked with no
recommendation in Phase 4 — the same fate a row nothing clusters with has, and the same
picker a run with no instruction shows. `slices.md` records the instruction verbatim
alongside how it was read.

**On a `full` run whose ledger is already fully allocated, and which finds at least one row it can move, it
seeds a third thing — and that thing is the run: the re-cut.** There the argument is otherwise free — Phase 1.5 places `unallocated` rows and
there are none — so the command gives it a meaning there instead of taking a flag for it. Phase 0 step 9a
builds a **re-cut candidate set** out of the rows whose owner has written down that nobody is building them: a
row this BRD deferred itself, `deferred-to: <this BRD>`, as a requirement you put off to a later iteration is; and a
row this BRD's ledger reads `covered-by: <A>` for while A's own row for that same `[BR#n]` reads `deferred-to: <A>`.
Every one is read from the `disposition` column — never from a `claims:` list, which a
child still carries for a row it has deferred, and never from an inventory, which a source-owning BRD holds
every row in whatever its fate. The same instruction is then read over that set exactly as it is read over
an unallocated one: Phase 1.5 places it, Phase 2 groups it and **fixes a receiver per group**, Phase 3 keys
whatever new slice was confirmed, and Phase 4's Step 2R offers each move one row at a time, receiver
already settled. Step 9a runs in `full` mode only, so the re-cut is unreachable on a slice.

**The precondition is the whole of it.** A row this BRD deferred itself is its own to give. `deferred-to: <A>` is A stating in its own ledger that it is not
building this, so the parent re-points against a refusal the row's owner wrote down and never over a live
commitment: a row A still intends to build reads `covered-here` and cannot be moved, and a row A never took
does not read `covered-by: <A>` here to begin with. That is what makes this the one case in which
`/brd-split` re-allocates a row already carrying a fate, apart from the key repair a removal performs
(Phase 4.5).

**The receiver has not been interviewed.** An eligible receiver is a child of this same parent holding no
`decisions.md` with a `[VD#n]` or `[CD#n]` record in it and no `interview/round-*.md`, in your
working tree or on the specs repo's default branch — either one showing an interview disqualifies
it — and missing neither its inventory nor its ledger — or a slice this same run carves, which has none of these
by construction. A register that exists and holds decisions is closed to added scope, since adding
scope is none of the causes that may reopen a decision; and a child missing
a file is never reconciled, so it could never take the row. Being interviewed disqualifies a
**receiver** and never a **donor**, so an uninterviewed donor stays eligible for every other row; what
excludes it is a per-row clause instead — **a row's own donor is never that row's receiver**, so a standing
child donating any row in a group cannot be that group's target.

**A second per-row clause sits beside that one: a child already holding a ledger row for that `[BR#n]` is
not a receiver for that row.** The seeded row on a receiver is a **new** row born in the initial state, and
where a row for that id already exists there is no new row to be born: writing `unallocated` over it would
return a terminal row to the initial state, which no command may do, and leaving it would have the receiver
claim a requirement its own ledger says somebody else owns — a row its `allocate-only` walk never visits,
since that walk visits only `unallocated` rows, so it could never reach `covered-here`. The state is
ordinary rather than exotic: a child whose provisional claim on that same `[BR#n]` an earlier walk withdrew
holds exactly one orphan row for it and stays standing on its other claims, which is often the very child
you would name. Where the requirement is genuinely that child's to build, the two routes that work are
Phase 4.5's removal repair, which returns the requirement to the parent's own live obligations, and a
**new sibling**, which holds no row for anything and is eligible for every candidate by construction.
**A run cut off part way is the exception**: a slice it seeded still claims the rows it had not moved yet,
each `unallocated` in its own ledger, so the same instruction, typed again, goes on into that slice. A bare
run there asks before it takes those rows off the slice for good.

Phase 0 step 9a reports both sets before
anything else runs, names the children it excluded and why — including, per candidate row, which of the two
per-row clauses excluded which child — and, where the candidate set is empty, says so of this BRD's own rows and, while
children exist, which of the two reasons left them giving none, so "nothing to re-cut" is never
indistinguishable from an instruction the command failed to parse.

**Nothing travels with the row.** A row this BRD deferred itself was never ground, so its new slice grounds it for the
first time. A slice that donates a row ground it before deferring it, so a `[CG#n]` or `[DG#n]` in the
donor's grounding files may cite a `[BR#n]` it no longer owns: those findings cannot move, because an id is
assigned once and never renumbered, and they cannot be inherited either, because a finding carried in from
an earlier run is unverified by definition. The receiver re-derives
against the same pins, at the cost of one row's grounding. The donor's decisions stay too, and stay true —
a `[VD#n]` or a frozen `[CD#n]` about deferring the row records *the donor's refusal to build it*, which the
move acts on rather than reverses. The run **reports** every decision in the donor's register whose
`evidence` touches the moved row, by `id` and `statement`, resolved in two hops — a decision's `evidence`
names findings, and a finding's `claim` names the `[BR#n]` it was derived against — and each decision of the customer's that
names the row, which cites no finding. A donor holding none is reported as holding none rather than omitted. The donor's register, its round records — those the default
branch holds — and its grounding files are read as the default branch holds them, with a `Landed copy:` line for one your
working tree holds differently or alone. Nothing here edits a decision, a register or a grounding
file.

**On the re-cut path an unplaced candidate is not walked at all**, and that is a resolution of a
different kind: the row already carries a fate, so there is no picker that could leave it
where it is more cheaply than not showing it. It stays with its donor, Step 2R passes over it, the final
report names it, and `slices.md` records it. `slices.md` records the instruction verbatim alongside how it
was read on this path too — one instruction, read once, and only the set it was read against differs.

## Two modes

Phase 0 step 5 sets the mode from the resolved folder's prefix and its `brd-link.md`: a `BRD-` folder
is a root, a `PRD-` folder carrying a `brd-link.md` is a slice — or stops with
`BRD_SPLIT_BRD_LINK_NO_PARENT` where that file names no `parent:` — and only a folder with no kind
prefix is placed by its `parent:` field, a reliable signal, unlike a key's segment count, which is a
naming convention rather than a depth declaration.

| | `split_mode: full` | `split_mode: allocate-only` |
|---|---|---|
| Applies to | a BRD that owns its source document | a **slice** (`parent:` present) |
| Phase 1.5 — read the slicing instruction | runs — mandatory, gated in Phase 0 | runs (when one was given) — it seeds the walk, not a grouping |
| Phase 2 — propose slices | runs | skipped |
| Phase 3 — key and nest children | runs | skipped — this is the child creation the one-level cap forbids |
| Phase 4 — walk the ledger | runs, **four** resolutions — no `covered-here` | runs, **four** — this walk offers no `covered-by` |
| Phase 4 Step 1 — the bulk offer | on an ordinary run, fires where the slices you confirmed carry ≥2 offerable rows, and covers those rows alone (below) | fires where ≥2 rows are still `unallocated` and not placed on another disposition by the instruction; writes `covered-here`, and carries the marker the per-row picker already carries |
| Phase 4 Step 2R — the re-cut walk | runs **in place of** the walk above on a fully allocated ledger an instruction found a re-cuttable row on | never — the candidate set is built in `full` mode only |
| Phase 4.5 — resolve standing empty children | runs | skipped — a slice has no children |
| `rejected: [DEF#n]` resolves in | this BRD's own defect log | the **parent's** log, one hop |
| Phase 7 — next steps | ground each child that **gained a row this run**, never every non-empty one — *Ground now* runs it here, after the pull request merges | **the route does not end here** — [`/brd-interview`](brd-interview.md) on this slice, Recommended; *Stop here* is the other option, not the only one |
| Announced? | no — the ordinary case | yes, `BRD_SPLIT_ON_SLICE`, a **notice, not a stop**, at Phase 0 and again in the final report |

A slice's walk offers no `covered-by`, and the reason is about **who writes** it, not about whether
a slice may carry one. On a slice the disposition names a **sibling under the same parent, or that
parent** — never a child, since no child can exist below a slice — only its Epics — and it records an
**orphan row**: a ledger row for a `[BR#n]` this slice no longer claims, whose claim the **parent's**
own walk withdrew. **Two routes reach that one state — the first two of the three routes
by which the parent's walk withdraws a claim a slice had, the only two that
write `covered-by` — and neither is a second kind of row.** On the
first the claim was never more than provisional: Phase 3 writes a child's `claims:` provisionally, and
where Phase 4 settles a claimed requirement elsewhere the claim and the copied inventory row are
withdrawn while the ledger row stays and takes that walk's terminal disposition. On the second the
claim was committed by an earlier run and then deferred by the slice itself, and a re-cut moved it to a
sibling — the same withdrawal, over a row that already carried a fate. Either way
the ledger row stays: a ledger row is never deleted. Every row a
slice's own walk stands on is a row that slice claims, so there is nothing for it to delegate. The
walk states that reason before its first row rather than presenting a shorter list without
explanation. **The cap is on nesting, not on allocation**: a slice whose rows could never leave
`unallocated` could never become PRD-eligible, which is the deadlock the coverage ledger exists
to prevent.

## How it runs

```mermaid
flowchart TD
    p0["Phase 0 — Resolve inputs and gate on verification"] --> w0{"Phase 0, before its gates: does a newer version of a document it builds on wait on a branch?"}
    w0 -->|"no, or Go on without it"| p1["Phase 1 — Classify + model routing"]
    w0 -->|"Stop — merge it first"| stopw(["Run ends — BRD_SPLIT_NEWER_VERSION_WAITS"])
    p1 --> p15["Phase 1.5 — Read the slicing instruction (only when one was given; both modes)"]
    p15 --> p2["Phase 2 — Propose slices"]
    p2 --> p3["Phase 3 — Key and nest each confirmed slice"]
    p3 --> p4["Phase 4 — Walk the ledger (Step 1 bulk offer where every answer is settled by construction, then the one-at-a-time walk — Step 2, or Step 2R on the re-cut path — then Step 3 reconciles every standing child)"]
    p4 --> p45["Phase 4.5 — Resolve standing empty children"]
    p45 --> p5["Phase 5 — Write slices.md"]
    p5 --> p6["Phase 6 — Handoff"]
    p6 --> p7["Phase 7 — Next steps"]
    p7 --> p8["Phase 8 — Session maintenance, feedback & cost"]
```

**Phase 0 chooses between four paths once it has read the ledger, the child set and the re-cut
candidate set, and the first that matches is the run's own.** The order is stated because a fully
allocated ledger satisfies the front of two of them and only one is the run the operator asked for:

- **The re-cut** — no row `unallocated`, and an instruction that found a re-cuttable row, one this BRD
  deferred itself among them. Phase 1.5
  places the candidate set, Phase 2 proposes from that placement and fixes a receiver per group,
  Phase 3 keys whatever was confirmed, Phase 4 runs **Step 2R in place of Step 2**, and Phases 4.5,
  5, 6 and 7 run as usual — so a parent holding both a re-cuttable row and a standing empty child
  resolves both in the same run.
- **The no-op** — no row `unallocated`, no child standing empty, no child out of step with the
  parent's ledger, and no re-cuttable row: the run skips straight from Phase 0 to Phase 6, which
  reports nothing to commit — unless its branch holds a deliverable commit an earlier run could not push, or a merge of the default branch you made and have not pushed, which
  it pushes then, or unless that branch is already on `origin`, holding the run's files unmerged, and no pull request was ever opened for that push, when Phase 6 opens one. A child is **in step** where its `brd-link.md` `claims:`, the rows of
  its `brd/brd-inventory.md`, and the parent's rows reading `covered-by: <that child>` name the same
  `[BR#n]` ids — the same test [`/prd-ground`](prd-ground.md) applies before grounding a slice — and its
  inventory gives each of them as the parent's does and names the same document. A
  child missing its inventory or ledger, or holding a ledger, an inventory or a `claims:` list the
  bundled row script refuses — the extent the coverage-ledger-format reference defines as
  unreconcilable — is not out of step: it is reported, never reconciled, since re-seeding a lost ledger would overwrite
  what that child's own walk settled — and never offered a row either, by any walk or re-cut of the
  run, which names it beside each list it is left out of, with the file it is missing or cannot read,
  or what the script said of it; [`/prd-ground`](prd-ground.md) on that child names the repair. A
  **bare** re-run builds no candidate set at all, so on a fully allocated parent it is this path
  **where no child is standing empty or out of step** — where one is, it takes the third path below,
  which is exactly what keeps a bare run the reachable fix the stops naming it promise.
- **The reconcile path** — no row `unallocated`, but a child standing empty or a child out of step.
  Not a no-op: the walk it has no rows for is skipped, Phase 4's Step 3 reconciles every standing
  child against the parent's ledger — writing nothing for a child already in step — and then the
  empty-child resolution runs. Step 3 goes first because it can change which children are empty: a
  carve cancelled after it re-pointed a row onto an empty child, and before it reconciled that child,
  leaves the parent naming a child that claims nothing, and reconciling it gives the child its claim
  back rather than offering it for removal. A slice holding a requirement in words a revised document
  has since changed takes the new wording here, in its inventory and its ledger row, and the document's
  new name where it has one; its disposition,
  its findings and its decisions stand, and the report names each such row. This path keeps a child kept empty by an earlier run
  reachable by the one command that can remove it, and a child an interrupted carve left out of
  step reachable by the one command that writes a slice's claims.
- **The ordinary run** — anything else: Phases 2–6 as written, in whichever mode Phase 0 resolved.

**The re-cut branch and the reconcile branch exist for the same reason.** Deciding the no-op on the ledger alone would leave a
standing empty child, and a child a stopped carve left out of step, unreachable in every run after the one that left it so; deciding it before the
candidate set was built would swallow the re-cut, whose starting state is indistinguishable
from a no-op's until that set exists. The decision is taken in **both** run modes, so a fully allocated
slice reaches it exactly as a parent does — `allocate-only` simply satisfies the other parts by
construction, since no child exists or can be created below a slice and the candidate set is built in
`full` mode only. `workflows-core:impl-maintenance` runs in
Phase 8 for session lessons-learned — replaced by `defect-reporter` under `--skip-feedback`/`WORKFLOWS_SKIP_FEEDBACK` — and no other subagent is dispatched — every finding this command
reads was already independently verified by `/prd-ground`'s own agents.

## What it needs

- **A session with a large context window, about 1M tokens.** The run does not fit one of 200K. [Getting started](../getting-started.md#before-you-start) says how to keep a long run in one piece.
- **`<BRD-KEY>`** — mandatory, unless an `@<path>` address names the folder; absent with no such address, or malformed, stops the run with `BRD_SPLIT_NEEDS_KEY`.
- **`<instruction>`, on a root that still has a row to place.** A root is never ground, so it has no
  findings to cluster candidate slices from; an absent instruction on a `split_mode: full` run whose
  ledger still holds an `unallocated` row stops with `BRD_SPLIT_NEEDS_INSTRUCTION`, naming the same
  run again with one. Where nothing is `unallocated` the run groups nothing, so it needs no
  instruction and does not stop — and one supplied there is not discarded either: it is the
  re-cut's invocation, and this stop is unreachable on that path, which only exists where an
  instruction was given. A slice needs no instruction at
  all — its walk takes recommendations from one but does not require it.
- **An existing BRD folder.** No folder for `<BRD-KEY>` — searched at every level `resolve-address`
  bounds (three below `specifications/`, plus its legacy fallback) — stops the run with `BRD_SPLIT_NOT_FOUND`. Where the folder is elsewhere in this clone (in your checkout's last commit, on another branch, or on the default branch at origin), or a folder of your checkout may be it and no key finds it (`workflows-core` 1.179.0 or newer), or the clone could not be read to tell, that stop says which and what to do; otherwise it names both ways a folder
  comes to exist rather than asserting one: `/brd-intake` for a BRD with a source document of its
  own, `/brd-split` on the parent for a slice. With no folder there is no `brd-link.md` to say
  which of the two the key was meant to be, and a key's segment count is a naming convention, not a
  depth declaration.
- **Not an idea-route PRD folder.** A `PRD-` folder carrying no `brd-link.md` — `/create-prd`'s own
  output, never carved from a BRD — has no ledger and no inventory to allocate, and would otherwise
  be read as a root that owns its source document. It stops with `BRD_SPLIT_NOT_A_BRD` before the
  run mode is set, naming [`/create-ard`](create-ard.md) and [`/specify`](specify.md) as the way the idea route goes on, once its
  PRD is on the default branch wherever the specs tree is a git repository — after
  [`/create-prd`](create-prd.md), its handoff merged, where the folder holds none yet — and
  `/brd-intake` where the key was meant to name a BRD.
- **Not an Epic folder.** An `EPIC-` folder carries no `brd-link.md` either, and would be read the
  same way; it stops with `BRD_SPLIT_EPIC_LEVEL` before the run mode is set, naming
  `/brd-split <SLICE-KEY>` on the slice above the Epic where it sits in one — or, where that slice's
  `brd-link.md` names no `parent:`, stopping with `BRD_SPLIT_BRD_LINK_NO_PARENT` on that slice instead —
  and no command where it does not.
- **Every folder directly under the BRD folder named in the folder-name class.** Before a full run reads any existing child's `brd-link.md`, it holds each subdirectory's name to the class every folder name the family reads is held to — letters, digits and combining marks of any script and `. _ @ + -`, first a letter, a digit or `_`, no `..`. A folder outside it may be a child the run cannot read, so the run stops with `BRD_SPLIT_CHILD_NAME`, naming that folder by its position in a listing of the BRD folder's folders and saying to rename it or move it out, having allocated and written nothing. The reserved subdirectories, such as `brd/` and `grounding/`, are passed over untested.
- **A slice whose `brd-link.md` names its `parent:`.** A `PRD-` folder carrying a `brd-link.md` is a slice whatever its `parent:` says — its prefix decides, and only an unprefixed folder is placed by its `parent:` — so the run never takes one naming none for a root and carves children inside it. [`/brd-split`](brd-split.md) writes a `parent:` into every slice's `brd-link.md`; one a hand edit left with none stops the run with `BRD_SPLIT_BRD_LINK_NO_PARENT` in Phase 0, before anything is read through it and before the run mode is set. The stop names the file, prints `git log -p` on it to find the commit that carried the line, and says to restore the line and land it — or, where no commit carried it, to write it by hand as the key of the BRD folder the slice sits in, or to report it. A legacy folder with no kind prefix whose `brd-link.md` names no `parent:` beside its ledger or inventory is read as a BRD container instead, as before (the [`coverage-ledger-format`](../reference/references.md) reference states the stop once).
- **Nothing more, at either level.** A key that resolves to a **slice** does not stop the run; it
  sets `allocate-only` (see "Two modes" above) and emits the `BRD_SPLIT_ON_SLICE` notice. What the
  one-level cap forbids is creating anything below a slice but its Epics:
  a slice of a slice would inherit
  `brd/source/` and a requirement defect log from a parent that holds neither, so its inventory
  header would name a path that does not exist.
- **A specs checkout not behind for the BRD.** Once the folder resolves and the specs-repo
  preflight has run, the run checks the branch the specs checkout stands on, before any gate
  below. Where it is a plugin branch the default branch has moved past under the root's `BRD-`
  folder — the resolved folder on a root, its parent on a slice — a document there, any slice's
  included, added, changed or removed since that branch was cut, session files aside, the run
  stops, naming the paths and what to run: merge the default branch in, where this run builds on
  that branch — its own `brd/` branch, or an earlier phase's open branch it stacks on, with a deepening of the clone first where a shallow clone holds no commit the two share, and the switch to the default branch in its place where a complete clone holds none, since git will not merge them — or switch
  to the default branch, where it does not. Where the `brd/` branch this run's handoff would reuse
  is open and has changed something under that folder, it asks first whether to switch to that
  branch and continue there, or stop until its pull request, opened first where it has none, is merged, or closed and the branch deleted.
- **No newer version waiting on a branch.** Right after that check the run looks for a branch that holds a newer version of the coverage ledger, the inventory or, on a slice, the grounding, one that no merge has carried into the default branch — a slice's ledger, for instance, which a re-cut of its BRD changed while that run's pull request is open. Where there is one, it names the branch and, where the document numbers them, the items it changed, and asks: stop, merge it first and run this again (recommended; the stop is `BRD_SPLIT_NEWER_VERSION_WAITS`), or go on without it, which the final report and the pull request then say. On a root it also looks at each slice's ledger and first interview round: with an instruction it asks about one that waits, since a re-cut moves requirements by them, and with none it prints a line. Where going on switches your checkout to the default branch, the question says so, and you are not asked about that switch again. Nothing is asked about a branch whose change has merged, however it was merged and whether or not it was deleted, about one that did not change these documents, or only marks a decision or a finding as taken up by the PRD, the ARD or a specification, or about the run's own branch, on which it goes on. One whose conflict was settled by hand in a squash or a rebase still asks: delete that branch. One you have given up asks again on each run until you delete it. A branch no command here made gets one line and no question. One merged into the default branch of your clone and not pushed needs no merge: the run says so, and stops with the push that is left.
- **On a slice: `/prd-ground`'s findings already merged to the specs repo's default branch.**
  `split_mode: allocate-only` only — a root is never ground, so this gate and the next two do not
  run there at all; a root's own inventory-only check is stated separately below. Phase 0 gates
  `grounding/code-grounding.md` on `origin/<default>` via `require-on-main` before reading
  anything else — an open, unmerged grounding pull request stops the run naming the branch/PR
  state. Findings written and never handed off — a `grounding/code-grounding.md` in the slice's
  folder that neither the default branch nor any branch the plugin hands off carries — stop it with
  `BRD_SPLIT_GROUNDING_NOT_HANDED_OFF`, whose action is to land the grounding files already on
  disk, the ones `/prd-ground`'s handoff would have landed: the stop prints the git commands that
  land them — on a new `brd/` branch where none of them that the default branch lacks is committed;
  where they are committed, on a branch of your own or on your local default branch — any of them
  that branch does not hold committed onto it first — by pushing that branch, where `origin` does
  not already hold every commit of it, and, for one of your own, merging it, or, where the default
  branch is protected, a new `brd/` branch and a pull request — and it names `/prd-ground` only to
  warn against it, since only the landing of the findings written is missing, which a re-run
  reaches only through the same handoff. Where your branch committed a change to the slice's `brd-link.md` or `coverage-ledger.md` that the default branch does not hold, while the grounding files are uncommitted, the new `brd/` branch starts from the default branch's copy of that file, so the stop leaves it out of what it lands and says to land your branch too where that change is wanted. A BRD that has never been grounded at all — no `code-grounding.md` in the slice's folder
  either — stops naming the fix — but which fix depends on why no findings exist, and the inventory that decides it is the copy on the default branch, the one `/prd-ground` reads: an inventory in the slice's folder that the default branch does not hold stops the run with `BRD_SPLIT_INVENTORY_NOT_LANDED`, naming the parent run's handoff to land, and a working copy that differs from the default branch's gets a `Landed copy:` line beside the stop the default branch's copy picks. With at least one `[BR#n]` row in the inventory, grounding simply has
  not run: `BRD_SPLIT_NEEDS_GROUNDING`, naming `/prd-ground`. With **no** row, there is nothing to
  ground and `/prd-ground` would stop on the same emptiness (`PRD_GROUND_EMPTY_INVENTORY`), so
  naming it would be a loop: `BRD_SPLIT_EMPTY_INVENTORY (split_mode: allocate-only)` instead, naming
  `/brd-split` on the parent, or no form of it where the parent's ledger cannot be read. With **no inventory file** at all, in the folder or on the default branch — never written, by a `/brd-split` run on
  the parent interrupted after it wrote this slice's `brd-link.md`, or lost after it was written —
  `/prd-ground` stops with
  `PRD_GROUND_NO_INVENTORY`, so this run stops with `BRD_SPLIT_NO_INVENTORY (split_mode:
  allocate-only)`, whose remedy is `/prd-ground`'s own for that stop and turns on the slice's
  `claims:` and the parent's ledger, and tells the two causes apart — a slice claiming nothing gets
  the empty-inventory remedy.
- **On a slice: there is grounding to verify.** Two presence tests run before the count below,
  because a count is vacuously satisfied by an empty set — a BRD with two indexed frame sets and no
  design grounding at all would pass it, and its
  slices could reach build with their designs never reconciled. A `code-grounding.md` that the
  code gate let through but that records no `[CG#n]` stops with `BRD_SPLIT_NO_FINDINGS`, whose
  message says which copy that was — the default branch's, your own branch's amendment of it, or,
  on a specs tree that is no git repository, the folder's — and, where your own branch removed the
  file, says to restore it from the default branch. Where the folder's **design/**
  holds any frame set, `design-grounding.md` must itself be on the default branch — the run
  executes `require-on-main` against it rather than trusting the code gate's single-commit
  implication, which `/prd-ground --no-code` breaks by design. A `design-grounding.md` written in
  the slice's folder and never handed off stops it with `BRD_SPLIT_GROUNDING_NOT_HANDED_OFF`, the
  stop the code file takes, naming that file, and never with a `--no-code` re-ground, since only its landing is
  missing. A **design/** subdirectory that no
  entry in `design-grounding.md`'s frame-set list covers — absent from it, or listed as having no
  index or a stale one (an index whose frames are all gone) — stops with `BRD_SPLIT_DESIGN_NOT_GROUND`, which names `/prd-ground <KEY> --no-code` as
  the repair so the missing design pass can be added without re-deriving verified code findings.
  A subdirectory named outside the folder-name class — letters, digits and combining marks of any
  script and `. _ @ + -`, first a letter, a digit or `_`, no `..` — stops the same way first, before
  `design-grounding.md` is gated, whatever its list records: nothing indexes or grounds such a set,
  so the stop names it by its position in a listing of **design/**'s folders and says to rename it
  and run `/workflows-core:frames` before the re-run. A **design/** folder that cannot be listed
  stops the run before either, with `BRD_SPLIT_DESIGN_UNREADABLE`, since it may hold sets no
  grounding covers. A
  set the operator explicitly skipped with `--no-design` passes, and is recorded in `slices.md` as
  a limit on what the split could check.
- **On a slice: which design findings the next two gates read.** Where the design-grounding gate
  above ran, the copy it passed. Where it did not — no frame set under `design/` — the run gates a
  `design-grounding.md` your folder holds in its own right, as `/brd-interview` gates its design
  findings, so both grounding files come from the copy their gates pick — on a branch of your own
  that amends both, that branch's copy of each. One the gate stops on — a copy on a branch not yet
  merged, say, or one your working tree changed outside a branch of your own — stops the run,
  naming the file and its state; one on no branch this plugin hands off is read nowhere, with a line saying so, and the
  run goes on: with no frame set on disk the design findings are optional evidence.
- **On a slice: every finding verified.** A finding with no recorded verifier outcome (`agree` /
  `extend` / `contradict` / `unprovable`) is not evidence this command may act on. Any such finding
  on file stops the run with `BRD_SPLIT_UNVERIFIED: N findings have no verifier verdict — run
  /product-workflows:prd-ground first.`
- **On a slice: every finding block is well-formed.** The finding record's field set is closed to
  its own — `id`, `claim`, `verdict`, `prior_verdict`, `evidence`, `control`, `commit`, `altitude`, `horizon`, `class`, `cites`, `prerequisite` and `consumed_by` — plus `outcome` and `notes`. A block carrying
  any other key stops the run with `BRD_SPLIT_MALFORMED_FINDING`, naming each finding and key. The
  keys that actually occur are the verifier's own return fields — `own_verdict` above all, with `control_outcome` beside it, the verifier's own judgement of whether a finding's `control` fired. `own_verdict` is a field the verifier *returns* to its caller, which
  leaves a block that carries it stating two verdicts at once while `verdict` is the one every
  consumer reads. The verified-outcome test above cannot catch it, because such a block does carry
  an outcome; the repair is to remove the offending key by hand, not to re-derive the corpus.
- **On a slice: the inventory has landed.** The slice's `brd/brd-inventory.md`, which the carve on
  its parent wrote and this run only reads, is read from here on as the default branch holds it — a
  copy made in a temporary directory, which every row-script call passes as `--inventory`. A working
  copy that differs gets a `Landed copy:` line and the default branch's is read; one the default
  branch does not hold stops the run with `BRD_SPLIT_INVENTORY_NOT_LANDED`, naming the file's state —
  uncommitted, committed on a branch, or on a branch with a pull request open — and the commands that
  land it, since a declined handoff, a repository that cannot be written to or a hand edit leaves no
  handoff to name. The ledger, which this run writes, is read where it stands. On a specs tree that
  is no git repository the folder's own inventory is read.
- **On a root: the inventory is non-empty, and the intake that read it has finished.** A root is never ground, so there is no grounding gate
  here at all — `/brd-intake`'s inventory is what this mode reads. Zero `[BR#n]` rows stops with
  `BRD_SPLIT_EMPTY_INVENTORY (split_mode: full)`, naming a corrected `/brd-intake` re-run over the
  same folder rather than `/prd-ground`, which refuses a root outright (`PRD_GROUND_ROOT_LEVEL`).
  That re-run is named only on a BRD container. A legacy folder with no prefix that carries neither
  a coverage ledger nor an inventory, and no `prd.md` the idea-route refusal could act on, also runs
  in this mode and stops the same way; it is no container, and `/brd-intake` refuses to re-run over
  it, so its stop names a fresh intake under a new key instead — and, where the folder holds an
  `idea.md` and no `prd.md` (an idea in a legacy, unprefixed folder), also
  [`/create-prd`](create-prd.md) on the same key, which accepts the folder and writes the `prd.md`
  that turns a re-run into the idea-route refusal above. Where that folder holds its PRD under its
  file name from before the artifact filenames lost their keys, the stop prints the rename of that file to `prd.md` — the commands, and the frontmatter fields it then takes, with the ARD's own rename where that file is under its old name too — in place of `/create-prd`, which reads `prd.md` alone and would write a second PRD.
  An intake you stopped while it asked about defects has written the inventory and not the ledger; a
  re-intake stopped there leaves the old ledger with no row for a new requirement. Either stops the
  run with `BRD_SPLIT_INTAKE_UNFINISHED`, naming the requirements that have no row, or the ones the
  ledger still words as the earlier document did while the new inventory is in no commit, and the
  `/brd-intake` run to resume. Where the ledger is not in the folder, the run first looks for it
  on every branch, `origin`'s included: one that holds it stops the run with `BRD_SPLIT_LEDGER_LOST`,
  which says where it is and how to bring it back, since a new intake would set every requirement back
  to `unallocated`. An inventory that is not in the folder is looked for the same way and stops the run
  with `BRD_SPLIT_INVENTORY_LOST`, on a slice too: a new intake would number the requirements afresh,
  while the slices, their findings and their decisions cite the old numbers.
- **`$SPECS_PATH`** (required) — if unset, the run stops naming `SPECS_PATH`.
- **`python3`** — for four bundled scripts, standard library only. `scripts/git-read.py` reads the specs repository without running a program its git configuration names. `scripts/split-rows.py` makes
  every table row and `claims:` entry the run writes and, after its opening checks, every read of a
  ledger or inventory row it shows you or works from — those checks' reads of dispositions, claims
  and ids are the run's own: a new slice's three files, each ledger `disposition` it sets — refusing a
  row that does not read what the run expected, and `unallocated` always — a child's reconcile, the
  bulk offer's cut first lines and ranges, the list of what an emptied slice's folder holds, and an
  opening and a closing check of this BRD's ledger against its inventory and every child. It splits each row by the one rule `scripts/ledger-evidence.py` splits a ledger by, so an
  empty cell keeps its column, and writes each file whole through a temporary file, so a failed write
  leaves the file as it was. `scripts/bounded.py` caps the specs-repo fetch *Ground now* makes, and `scripts/run-folder.py`
  keeps its list of children; where it cannot run, *Ground now* goes on after a one-line note. The
  run holds each existing child's ledger, inventory and `claims:` list to the first while it
  enumerates the children, marking a
  child whose files it refuses unreconcilable, and proves the script can run before any proposal or
  walk, on every path but the no-op, stopping with `BRD_SPLIT_ROWS_SCRIPT` where it cannot — or where the script refuses a file, or refuses its
  input a second time — every write already taken staying written and nothing handed off.
- **`$REPOS_PATH`** (*Ground now* only) — resolved as [`/prd-ground`](prd-ground.md) resolves it,
  to list the clones once for every child; where no entry resolves, the run asks for it, passes the path you type to each child run as `--repos-path` — each entry's real path; a path containing whitespace is refused and asked for again, since it cannot pass to a child run — so no child asks again, and *Cancel* there
  drops the continuation, not the split.

## What it produces

Under the resolved BRD folder — `$SPECS_PATH/specifications/BRD-<BRD-KEY>-<slug>/` for a root
BRD, and the `PRD-<SLICE-KEY>-<slug>/` slice folder inside it for a slice:

- `coverage-ledger.md` — updated so no row remains `unallocated`: each row now reads
  `covered-by: <SLICE-KEY>`, `deferred-to: <this BRD>`, `rejected: [DEF#n]`, or
  `superseded-by: [BR#n]` — or, on a slice, `covered-here`. **On a re-cut run this file is written where no row was `unallocated` to
  begin with**: each re-pointed row takes `covered-by: <B-KEY>` for the receiving sibling, and the
  **donor's** own `coverage-ledger.md` takes the same value on its row for that `[BR#n]` — the
  parent's row written first, so a run interrupted between the two leaves the parent pointing one hop
  at the receiver rather than a second hop through the donor. No row returns to `unallocated` on
  either ledger, and no ledger row is ever deleted.
- `slices.md` — written in a fixed layout: frontmatter
  `kind: slices` and `key:`, then one heading per block type in a fixed order — structural only:
  no script parses it, and every reader reads the blocks as prose. A file with no such frontmatter is left in its own layout by every in-place edit
  and only rewritten in this layout by
  a full run. One block per slice that stands (its key, its folder,
  and the rationale that grouped its rows: what in the instruction placed it), and one block per row
  this BRD still defers, with its reason: a later full run carries both kinds over from the runs
  before it. Then, for this run alone, one block for the
  Phase 4 Step 1 bulk offer where it fired, naming what it wrote and what was held back; and, when the run
  was given an instruction, one block for the instruction itself — **verbatim**, with how it was
  read: which rows Phase 1.5's Step A placed directly, which the Step B grill settled and by what
  terminology decision, and which it could not place. That block is written whether or not the
  instruction produced a slice, because a reading that produced nothing is the one a later reader
  most needs, and the verbatim text is what shows whether the instruction or the reading was wrong.
  On a re-cut run the same block records that same reading over the **candidate** set — one
  instruction, read once, and only the set it was read against differs.

  Two further blocks exist because the ledger cannot say what they say. **On a re-cut run**, one
  entry per candidate row: its `[BR#n]`, the donor it stood on, and either the receiver it went to —
  with whether that receiver is a slice this run keyed or a child that already stood, and whether the
  write came from the per-row picker or from the bulk offer — or the fact that it was **left with its
  donor**, with the reason, alongside the donor's decisions the run reported for it by `id`. A
  re-pointed row and a row this BRD allocated to the same slice on its first pass read identically on
  both ledgers afterwards, so nothing else in the tree records that a requirement changed hands, which
  slice gave it up, or what that slice had already decided about it. And **whenever Phase 4.5 removes
  a child**, one block for it: its key, that it was removed for claiming nothing, and every row the
  removal re-pointed onto this BRD by `[BR#n]` and by the ledger it sits on — this BRD's own
  included — or that it re-pointed none.
In `allocate-only` mode the run writes exactly the two files above, `coverage-ledger.md` and
`slices.md`; Phase 3 never runs, so no child folder is created.

- One nested folder per confirmed slice still claiming at least one row after the walk
  (`split_mode: full` only),
  `BRD-<KEY>-<slug>/PRD-<CHILD-KEY>-<child-slug>/`, each holding three files: `brd-link.md` naming its
  parent and its claimed `[BR#n]` rows; `brd/brd-inventory.md`, the claimed rows copied verbatim
  from this BRD's inventory under a header naming the parent's source document — with each of its
  restatement notes whose two rows the child both claims — every
  `source_anchor` in it still resolving against the parent's files — its `brd/source/`,
  `brd/source-external/` or `brd/brd-figures.md`, by the anchor's form; and its own `coverage-ledger.md` with
  every row `unallocated`. The claim list is **provisional** until the walk ends and Phase 4's Step 3
  reconciles every standing child against this BRD's ledger — a run cancelled before that leaves
  the three files provisional, [`/prd-ground`](prd-ground.md) refuses such a slice, and the next run
  of this command that reaches Step 3 reconciles it: a row proposed for
  a child but settled elsewhere loses its claim and its inventory row, while its ledger row stays as
  an **orphan row** carrying the disposition the walk settled — including `covered-by: <SIBLING-KEY>`
  where another child took it. A ledger row is never deleted. **A re-cut withdraws a claim that was
  no longer provisional** — the donor committed to the row in an earlier run and then recorded
  `deferred-to` against it — and it is withdrawn the same way and produces the same orphan row: the
  donor's `claims:` entry and its copied inventory row go together, and the receiver gains a
  `claims:` entry, a copied inventory row and one `unallocated` ledger row of its own, whether it is
  a slice this run keyed or a child that already stood.

  Those last two files are what let the child re-enter the route: `/prd-ground`
  gates on the child's ledger and reads the child's inventory, and `/brd-intake` — the only other
  command that creates either — never runs on a slice, which has no document to intake. Those rows
  are then allocated by `/brd-split` run on the child itself, in `allocate-only` mode, which is what
  makes the child PRD-eligible. The same requirement carries a fate at both levels, saying two
  different things: `covered-by: <CHILD-KEY>` here records **which** BRD owns it, and the child's own
  row records **what that BRD decided to do with it**. A slice whose
  every row ends up resolved elsewhere is either removed or kept empty with a recorded reason
  (Phase 4.5).

Behind Phase 6's consent choice, these are committed, pushed, and a pull request opened against
the specs repo's default branch under the shared `brd/<BRD-KEY>-<slug>` branch prefix (the slug in ASCII, `ö` as `o`) — skipped
with a "nothing to commit" report on the no-op path, and on a reconcile-path run that reconciled nothing and kept every empty child unchanged — unless the branch holds a deliverable commit an earlier run could not push, or a merge of the default branch you made and have not pushed, which is pushed then, or unless that branch is already on `origin`, holding the run's files unmerged, and no pull request was ever opened for that push, when one is opened.
What looks like a secret in the lines the commit adds is asked about first: see *A question about what a commit adds* on `workflows-core`'s Environment reference page. If you have said in this run what to do with its files, the handoff does not ask again; a push needs its own word: see *What you have said about git counts* on the same reference page.
After you merge the pull request, run `/workflows-core:after-merge`, which the run names once it has
pushed: it checks the merge, brings the checkout back to the default branch, deletes the merged
branch and names the next command.

## Gates

- **Phase 0 — the instruction gate, on a root.** `split_mode: full` cannot propose a slice with
  nothing to group by, so an absent `<instruction>` on a run whose ledger still holds an
  `unallocated` row stops it. The stop fires **late in Phase 0**, after the ledger has been read,
  the existing children enumerated and the re-cut candidate set built, because only then is it known
  whether this run proposes anything at all: where nothing is `unallocated` the run groups nothing
  and needs no instruction, and one supplied there is the re-cut's invocation rather than a
  missing input (see [What it needs](#what-it-needs)). A slice needs none either: its walk's per-row
  recommendation is the only thing an instruction seeds there.
- **Phase 0 — grounding merged to main, on a slice only.** `split_mode: allocate-only` only — a root
  is never ground, so this gate is skipped entirely there and a root's own gate is the inventory
  count above. On a slice, `require-on-main` against `grounding/code-grounding.md` runs before
  anything else is read — an unmerged grounding pull request, findings written in the slice's
  folder and never handed off, or a BRD never grounded at all, stops the run rather than acting on a
  deliverable that might still change underneath it.
- **Phase 0 — verification gate, on a slice only.** Same mode restriction. No row is resolved
  against a claim no one has verified: every grounding finding on file must carry a verifier
  outcome before this command does anything else.
- **Phase 4 — the allocation walk.** The command cannot complete while any coverage-ledger row is
  `unallocated`. Every remaining row is presented one at a time via `AskUserQuestion`, through
  exactly four resolutions in `split_mode: full` — assign to a named
  slice (`covered-by`), defer to this BRD (`deferred-to`), from which a later run can carve a slice, reject citing a `[DEF#n]`, or mark
  superseded by another `[BR#n]`. *Assign to a named slice* then asks for the slice's key as a
  question of its own, never folded into the row's picker: a picker of the children this run keyed
  or found nested, less any barred for the row, with the child the row's confirmed group was keyed into
  first, marked recommended where the instruction placed the row there. A row the inventory notes as a restatement is shown with the other row of the pair, and where no placement names a child, the slice that already covers that other row comes first, recommended, so the pair stays in one slice. Where more than four are eligible it shows three and names the rest
  in its last option, a typed key reaches any of them and is checked against them, and where only one
  is eligible it is taken without asking. A child whose own ledger holds an **orphan row** for that `[BR#n]`
  — a row for a requirement it no longer claims, recording a claim a walk withdrew from it — is never
  offered that row, and the walk says why; a child that still claims it is offered it whatever its
  own row reads, save `covered-by` — a re-cut withdrawal left unfinished, which the next run's
  reconcile completes — so after a `/brd-intake` re-run over this BRD each slice can take back its own
  claimed rows with nothing stripped; where no child is
  left for it, the row is deferred, rejected or superseded, or a later run with an instruction
  placing it keys a new slice for it. `allocate-only` offers a different four: `covered-here` replaces
  `covered-by`, which is the one that walk does not offer. `covered-here` is what makes a **slice**
  PRD-eligible, and it is absent from the parent's picker because a BRD is a container that builds
  nothing itself — every row that must be built goes to a slice, and Phase 2 always produces at
  least one.
- **Phase 4 Step 1 — the bulk offer, and it is an offer.** Slicing is mandatory, so a whole BRD
  becoming one slice is the ordinary shape of this route: every row on the parent takes
  `covered-by: <the one slice>`, and every row on that slice then takes `covered-here`. An answer you
  have already given is asked for **once** instead of once per row: on a parent, for every row of the
  slices you confirmed, one or several, whether the instruction placed the row there or you moved it
  there, each listed with its own `covered-by: <SLICE-KEY>` where they go to several; on a slice, for
  every row still `unallocated` that the instruction did not place elsewhere. Every other row is named
  in the offer, and the walk asks about those alone: a row no confirmed slice carries, one the
  instruction settles another way, and one its slice may not take. A
  forty-row BRD resolved to a single slice costs 40 + 40 = **80** prompts without it and **2** with
  it, across the same two runs and the same two pull requests. **On a re-cut run it fires on a third
  condition, over a different uniformity**: two or more placed candidates carrying **one** confirmed
  receiver between them. The count is over the rows Phase 2 gave a target, never over standing
  folders — an uninterviewed donor stands and is eligible and receives none of these rows, so counting
  folders would fire this offer only where every donor happened to have been interviewed, which is the
  opposite of the ordinary case.

  Three things keep it an offer rather than a mode. It **states what it will write** before you
  answer — the disposition spelled out, the count, and, at 50 rows or fewer, every `[BR#n]` with the
  first line of its text (and, with several slices standing, the slice each goes to); above 50, a
  count per slice with its rows as ranges, `[BR#3]–[BR#41]`, and a fourth option that lists every row
  first and then asks again. A first line, its leading and trailing whitespace stripped, longer
  than 110 characters is cut at the last word that fits, with an ellipsis, by the bundled script, the full text staying in the inventory and the
  ledger. On an ordinary run it also states the `brd-link.md` `claims:` entries it adds alongside. On the re-cut path
  it states a different second write and touches no `claims:` list at all: the donor's ledger row,
  taking `covered-by: <B-KEY>` after the parent's — the `claims:` entries are the reconcile's there,
  withdrawn from the donor and added to the receiver a step later. It is **refusable per row**: the second
  option takes a list of `[BR#n]` ids or ranges to hold back — each resolved against the rows the
  offer named, never read as a row it did not — prints what it will hold back, and walks exactly those
  one at a time, so three
  exceptions out of forty cost one offer, one naming prompt and three row prompts — **5**, not 40.
  And the **third option is the ordinary walk** — with several slices standing, each row's picker
  still recommending the slice the instruction placed it on, where it did — which is where *every* answer the run cannot use
  falls through to — at the offer itself and at the hold-back prompt, an empty answer included — so
  nothing is ever written in bulk that you were not shown and did not confirm.

  Its vocabulary is those two dispositions and the re-point, and no others: `deferred-to` needs a
  per-row rationale, `rejected` a `[DEF#n]`, and `superseded-by` a `[BR#n]`, and a bulk form of any of
  the three would either skip a prompt that carries content or copy one row's reason onto rows that do
  not share it. The re-point needs none of those — the donor came from the candidate set and the
  receiver from Phase 2's confirmation, and neither is a sentence you have to type.
  On a re-cut run it does not fire where the placed candidates carry two or more distinct receivers,
  where one `<B-KEY>` in the list would stand for two destinations and the rows going to each would be
  invisible in it; nor, on any run, on a single row, where it would spend a prompt to save
  one. On a re-cut run the rows it leaves out are every
  candidate the placement left unplaced, named with the donor it stays with. Neither `full` offer, nor
  the re-cut one, recommends an option, and for the same reason each time: the run knows which
  slice a delegated row would go to, not whether this row is one to delegate — and which sibling a re-pointed row would go
  to, not whether this row is one to move. `slices.md` records that the offer fired, what it
  wrote, and what was held back, because the ledger rows read identically either way.
- **Phase 4 Step 2R — the re-cut walk, and it is a per-row offer.** It runs **in place of** the
  ordinary walk on the re-cut path — never beside it, because on that path no row is `unallocated` and
  the ordinary walk's opening set is empty. Each candidate is presented one at a time, quoting the
  row's `id` and `text` from **this BRD's own** inventory, the donor's key, **both** dispositions
  quoted from the two ledgers rather than asserted, the receiver Phase 2 fixed, and every decision in
  the donor's register whose `evidence` touches the row or in which the customer speaks of it. Where the
  customer put the row off themselves, the question says so in their words and recommends nothing. Where this BRD deferred the row itself, it is
  the donor: there is one disposition to quote, and no decision, since a root is never interviewed. The picker is two options — re-point, or
  leave it with the donor — and an answer the step cannot use falls to the second, the answer that
  writes least and changes nothing. The allocation gate does **not** bear on any of this: a candidate
  already carries a terminal disposition, so a run that ends with every candidate left
  where it was is a complete run rather than a stalled one. **There is no no-receiver stop, and adding
  one would be wrong.** A candidate set with no eligible child standing is not a failure — Phase 3 can
  always key a new slice — and a proposal you read and declined is an answer, not an error: Step 2R
  simply has nothing to offer, every candidate is reported left with its donor, and Phases 4.5, 5, 6
  and 7 run as usual.
- **Phase 4.5 — no child left standing while claiming nothing** (`split_mode: full` only). The set is
  **every** child standing now, not only the ones this run created: a slice whose every proposed row
  ended the walk resolved elsewhere, any child an earlier run left empty, and — on the re-cut path —
  a **donor** whose last remaining claim was moved to a sibling. Emptiness is **recomputed here,
  after the walk**, off each standing child's `claims:` list as the reconcile left it, never taken
  from what Phase 0 marked: on a re-cut run, and on the reconcile path, that marking goes stale inside the same run in both
  directions, since a child it marked may have just been given a row and a child it did not mark may
  have just lost its last one. A child with no
  recorded reason, whose folder holds nothing but the slice's own three files and session files, is
  offered removal (recommended); one already carrying a reason is offered keeping
  it (recommended), removing it now, or updating the reason — so a deliberate decision is not
  re-litigated, and removal stays reachable. **Where the folder holds anything else** — grounding,
  decisions, a round, a package, a PRD, design screens — the run names each before it asks, with every
  file no commit holds as it stands and every document elsewhere that cites the slice, and recommends
  keeping it. What a colleague has merged into the folder counts too, as this clone last fetched the
  default branch: where your branch has not taken those files yet, or that branch cannot be read, the
  slice stays, no question is put, and the report says why. A removal takes the whole folder, session
  files and their cost entries included, which the question counts, and the pull request carries the
  deletion of every file git held. One an earlier run was cut off from handing over is named in the
  report, with how to commit it or undo it. A reason recorded before that child was given a row and
  emptied again is printed with a note saying so, because it was answered about a different
  situation. Such a child's ledger is not necessarily empty — it
  keeps one terminal orphan row per withdrawn claim — but its `claims:` list is, which is what every
  stop naming this phase reacts to. The phase never gives a child rows: `covered-by: <child>` is
  Phase 4's walk and nothing else — its ordinary walk, against a row still `unallocated` on this
  BRD's ledger, or its re-cut walk, against a row the child holding it recorded `deferred-to`
  against.
- **Phase 4.5 — a removal repairs the keys that pointed at what it deletes.** Before deleting a
  folder, the phase reads this BRD's own ledger **and** every other standing child's for rows whose
  `disposition` names the child being removed, and names each in the removal confirmation — with its
  `[BR#n]`, the ledger it sits on, and what it will be rewritten to — as prose beside the unchanged
  picker. On removal, a row on this BRD's own ledger takes `deferred-to: <this BRD>` and a row on
  another child's takes `covered-by: <PARENT-KEY>`: never back to the slice that donated it, which
  recorded that it will not build it, and never to `unallocated`, which `/brd-split` never writes onto
  a row already carrying a fate — so a removal never reopens the allocation gate. Every such write lands **before** the deletion, so an
  interrupted run leaves an empty folder still on disk and every reading accurate, rather than a key
  naming a folder that is gone. A re-cut is what lets a
  child that a ledger still names end a run claiming nothing; where the read finds no such
  row nothing extra is written, which is every removal on a tree no re-cut has touched.
- **No-op on a fully-allocated ledger, with three exceptions.** Re-running `/brd-split` once every row
  already has a disposition changes nothing **unless** a child is standing empty, in which case
  Phase 4.5 still runs, **or** a child is out of step with this ledger, in which case Step 3
  reconciles it (the reconcile path), **or** the run was given an instruction that found a re-cuttable
  row, in which case it is the re-cut. A **bare** re-run builds no candidate set at all,
  so with no child standing empty or out of step it reports the ledger line and stops.

A run that refuses — at a gate above or under *What it needs* — or ends on a *Cancel* before its handoff still writes the session-cost entry and ends with the terminal commit of the specs repository and its `Specs repo:` line, with no session maintenance, feedback or resume pointer; rows a cancelled walk already wrote stay written, uncommitted. A stop at the run's start where `python3` cannot run the specs-repository script writes nothing. Cancelling the handoff is not a stop: the files stay written and the run goes on to its next-step offer. A stop inside *Ground now* comes after the split's own session commit, and adds nothing to it. Where `SPECS_PATH` is unset or misplaced, the cost entry stays in the run's printed output and nothing is committed.

## Example

Split a synthetic customer BRD once its intake pull request has merged, naming the slicing
instruction a root cannot omit:

```
/product-workflows:brd-split ACME-001 cover orders and measurements in the first iteration
```

A root is never ground, so the instruction is the only grouping signal there is; with rows still to
place, an invocation without one stops with `BRD_SPLIT_NEEDS_INSTRUCTION`.

Step A places the rows whose text names an order or a measurement; Step B asks at most five
questions, and only where one answer moves several rows — *the BRD writes "form" for an order record
and for a compliance artifact; which is meant in these six?* Phase 2 then proposes
`orders-and-measurements` as a slice, and names the rows it leaves out. Confirmed and keyed as
`ACME-001-01`, its rows are written `covered-by: ACME-001-01` behind one confirmation, and Phase 4 asks
about each row left out: here you defer them, with a reason each. Once that run's pull request has
merged, a second one, `/product-workflows:brd-split ACME-001 slice everything no child covers`, takes
those deferred rows up: it proposes a slice for them, keys it, and offers to move them to it.

Later, `ACME-001-01` is ground, its own `allocate-only` walk records `deferred-to: ACME-001-01`
against the measurement rows, and a third run on the **parent** —
`/product-workflows:brd-split ACME-001 peel the measurement rows off the first slice` — is a
re-cut too. `ACME-001`'s ledger has no `unallocated` row, so the instruction is read over the re-cut
candidate set instead: the measurement rows, which read `covered-by: ACME-001-01` here and
`deferred-to: ACME-001-01` there. Phase 2 proposes a `measurements` slice as their receiver, naming
`ACME-001-01` as each row's donor; Step 2R offers each move one row at a time, showing what
`ACME-001-01` decided about the row before you answer. Each accepted row takes `covered-by` for the
new slice on **both** ledgers, `ACME-001-01` gives up the claim and the copied inventory row, and the
new slice re-enters at `/prd-ground` with a row nobody has yet ground for it. Had every child able to
take those rows already been interviewed, the run would still not stop — Phase 3 can always key a new
slice — and declining every proposal is an answer, after which each row simply stays where it was.

The run resolves the BRD, confirms an instruction was given, proposes candidate slices from it,
keys and nests a folder per confirmed slice, walks every remaining ledger row to one of the four
resolutions, writes `slices.md`, and offers to branch, commit, push, and open a pull request. Its
next-step offer names [`/prd-ground`](prd-ground.md) on **each child that gained a row this run** —
the slices this run keyed and still claiming a row after the empty-child phase, and any child that
already stood which the walk newly resolved a row to or Phase 4's Step 3 added a row to — once
this run's deliverables reach the specs repo's default branch — a clause beside the offer says what has to happen first, worded
for how this run's handoff ended, since a no-op run, a reconcile-path run that wrote nothing, and a declined handoff open no
pull request to wait on. The offer says which of three cases each child is, because only one of them
is a re-run: a slice keyed this run and a standing child nobody ever ground are each a first pass,
while a standing child that is **already** ground needs `/prd-ground` again — the row arrived after
its findings, so no finding on file was derived against it, and a finding carried in from an earlier
run is unverified by definition. A child that gained nothing is not in the set and nothing is offered
for it, a donor that gained no row included. **This BRD's own next step is nothing**: a root is never ground, so
[`/brd-interview`](brd-interview.md) refuses it outright (`BRD_INTERVIEW_ROOT_LEVEL`) and is not
offered here. It is each such child's own re-entry at `/prd-ground` and then, in
`allocate-only` mode, `/brd-split` again that carries the route forward — and that second
`/brd-split` run is what offers `/brd-interview` next, on the child's own key.

**_Ground now_ runs that grounding for you, in the same session — only when you choose it.** It is
the recommended option on a root run whose pull request is open (or that had nothing to commit, its files already on the default branch):
you pick the children — all of them by default, or the ones you will work on soon, since grounding
a slice nobody touches for weeks spends Opus time on a baseline that goes stale — name the
repositories once, from the clones it lists, and see each child's cost before you confirm. The
split then finishes — its cost entry, its session commit, its report — and waits:
**you merge its pull request**, the plugin never does, and tell it so; it checks the merge, squash
and rebase included, and asks again if it finds none. Then it runs
[`/prd-ground`](prd-ground.md) once per chosen child, one after another, each a complete run with
its own pull request in that child's folder and its own cost entry under that child's key. Each grounding run asks its own questions — the repository it cannot find, its handoff, its next step — and a *Stop here* or *Cancel* there, its handoff's *Cancel* included, ends the children not yet ground, while *Just write the files* at its handoff lets the next child run; the split tells you so before the first run. **The children still to come outlive a compaction.** Grounding takes hours, and Claude Code may compact the conversation meanwhile, so once you confirm, the run writes the children, their repositories and which of them are done to a **run folder**. That lies outside every repository; where it lives is on `workflows-core`'s own environment page. The run goes on from that list, and removes it when *Ground now* ends. A session you close before that leaves it behind: a new session does not go on from it, so run `/prd-ground` yourself for the children the split's final report names; the next *Ground now* of the same BRD replaces it, and otherwise it goes after 30 days. **Design screens are read only from a slice's own `design/` folder**, which does not exist before this run
creates the slice: to have them checked in that first pass, choose *Ground each child later*, export
them into each slice's `design/`, run `/workflows-core:frames` on the slice, and then ground it ([Design screens](../brd-workflow.md#design-screens)). *Ground
each child later* names the command and runs nothing; on an outcome that
is neither an open pull request nor nothing to commit with the children's files already on the default branch — a declined handoff, one you stopped at the question on a possible secret, a failed gate, a refused switch, a failed commit, no remote, an origin that could not be reached, a push that failed or was refused, a pull request not opened, or nothing to commit while those files are not on the default branch yet — *Ground now* is not offered,
and the run says what has to happen first.

## What it offers next

Phase 7's offer depends on the mode. An offer marked *after the merge* says what has to reach the specs repo's default branch first, worded for how this run's handoff ended.

**On a root (`full`):**

- **Each child that gained a row this run** → [`/prd-ground <CHILD-KEY>`](prd-ground.md), after the merge. The offer says which case each child is: a slice keyed this run, or a standing child never ground, is a first pass; a standing child already ground is a re-run, since no finding on file covers the row it gained. A child that gained nothing, and a child left claiming nothing, is not offered. Where no child gained a row this run, both child-grounding options — this one and *Ground now* — are dropped, and the run says so.
- ***Ground now*** (recommended) → runs that grounding here, one complete run per child you choose, once this run's files are on the default branch — you merge its pull request; the run never does. Once you confirm, it tells you to merge it only when the run asks, since the run's own session commit rides in the same pull request. It is offered only where the handoff opened a pull request or found one already open, or the files are already on the default branch; otherwise *Ground each child later*, which names the command and runs nothing, is the recommended option.
- ***Split another BRD*** → always offered, naming no key.
- Nothing for the root itself: [`/brd-interview`](brd-interview.md) refuses a root.

**On a slice (`allocate-only`):**

- **The slice's decision step** → [`/brd-interview <BRD-KEY>`](brd-interview.md) (recommended), after the merge. [`/create-prd`](create-prd.md) is not offered yet: it seeds the PRD from the register that `/brd-interview` writes.

## See also

- [The BRD-to-PRD route](../brd-workflow.md) — the route's own diagram and parameter table, and where this command sits on it.
- [Workflow overview](../workflow.md) — the whole plugin on one diagram, the BRD route beside the idea route.
- [Roles and phases](../roles-and-phases.md) — what the `pm` role owns and hands off.
- [Model routing](../reference/model-routing.md) — the classification rules this command applies.
- The `addressing` reference (shipped in `workflows-core`, listed on its References page) — the `<BRD-KEY>` grammar and folder
  resolution this command uses, including how a slice
  nests inside its parent and why that nesting — and only the nesting — is capped at one level.
- [References](../reference/references.md) — the plugin's own formats this command applies: the coverage ledger format (the authority for the ledger row shape, the six dispositions, the allocation gate this command enforces, the PRD-eligibility rule a slice's `covered-here` rows satisfy, and the re-cut: what makes a row movable, which rows change and in what order, who may receive one, and what the mechanism does not relax) and the decision register format (the causes for reopening a decision, which is why a sibling holding decisions cannot receive a re-pointed row).
- The `grounding-format` reference (shipped in `workflows-core`, listed on its References page) — the four verification outcomes,
  which this command's Phase 0 gate depends on.
- The `run-folder` reference (shipped in `workflows-core`, listed on its References page) — the run folder *Ground now* keeps its list of children in.
- [Agents](../reference/agents.md) — `impl-maintenance`'s full contract.
- [Session cost](../reference/session-cost.md), [Session feedback](../reference/session-feedback.md),
  and [Resume and checkpoints](../reference/resume-and-checkpoints.md) — the terminal Phase 8 bookkeeping a finished run emits, of which a stopped one writes the cost entry alone, and one stopped at its start where `python3` cannot run the specs-repository script, nothing.
