# /brd-reconcile

Takes the customer's returned review, freezes what they actually decided as `[CD#n]` records, and
then goes looking for everything in the tree that still asserts a position their answer overturned.
It is the command that closes the customer loop: the `[C]` questions `/brd-interview` held and
`/brd-package` sent stay open until this run confirms an answer to them, or finds their question
has stopped applying. With `--contract` it also closes, with no package at all, a held question the customer has already answered in a contract document — see [An answer already given in a contract document](#an-answer-already-given-in-a-contract-document).

## Who runs it

`/brd-reconcile` runs in the [pm](../roles-and-phases.md#pm--product-management) role,
cost-attribution phase `brd-to-prd` — the phase shared by every command of the BRD-to-PRD route. It
is the route's last command in the ordinary case, but not the end of every slice's route: a reopened decision, a disputed code or design finding, and a requirement they still want that your ledger does not build each send the slice back to [`/brd-interview`](brd-interview.md) — for a finding, best after [`/prd-ground --rebaseline`](prd-ground.md) — and a question still held for the customer sends it to [`/brd-package`](brd-package.md), each of which leads back here. It runs again on the
same review itself in six cases: to finish a run cancelled or stopped partway, where the re-run goes on
after the answers you had given ([*Stopping and resuming*](#stopping-and-resuming)), and
skips what the earlier pass already froze, or holds as answered with nothing frozen, and offers the rest — a run that stopped after freezing
leaves its pass open in `reconciliation-<date>.md`, listing what it froze and what that freeze was
to supersede or reopen, and recording each correction and each sweep item as it is disposed, and each banner as it is written; the
re-run adopts that pass, finishing its corrections, banners, defect resolutions, put-backs, ledger moves and
sweep without freezing, applying or sweeping anything twice — the records the freeze superseded or
reopened counting as the re-run's own, and any of those writes a freeze cut off part-way did not
make written by the re-run. Its handoff carries that pass's `reconciliation-<date>.md`, whatever its date, and what the stopped run wrote in the files it hands off anyway — the register, the round records and question set, the ledger and the parent's defect log — as its own; a file the stopped run bannered only where every banner in it is one that run's pass, or the re-run's own, records writing over the default branch's copy, and nothing else changed it — or, where that pass records no banner, as a pass a release before 3.96.0 left records none, only where its one banner is byte for byte the one the re-run would write; and never what the stopped run wrote into another slice's register or into an artifact a correction changed — not even where the re-run's own correction lands in that artifact too — each of which the re-run names for you to land, since staged whole it would carry whatever else is uncommitted there. It takes the corrections the stopped run disposed without asking again
where the review was read in schema mode; read in free-text mode, it shows you that run's
dispositions beside each correction to match. Where a pass records none of this, the re-run asks you to check what its
interrupted freeze wrote. A run lost at its last question, the handoff, had finished its pass, and no re-run adopts it. Re-run the command on the same review, or naming none: it offers that handoff again with every file the lost run wrote, then gives its next steps, and reconciles nothing else — whatever has become of the review's own pull request. A run over another review says first that the finished one is waiting, and its own handoff carries those files too. The re-run looks for an unfinished pass before any gate, so name the review when you re-run — `@` with its copy in the slice's folder, or the file the customer sent, byte for byte the same; a review the customer answered from material `--sent` admitted needs no `--sent` again, since the stopped run's pass names the folder it copied that material into, and the re-run reads that folder without checking it against a package landed since. Given `--sent` again, it must name the same material, or the run stops with `BRD_RECONCILE_SENT_CONFLICT` before writing anything: re-run without it. A re-run naming no review stops there with `BRD_RECONCILE_INTERRUPTED_PASS`, naming the one re-run that finishes the pass; one naming a *different* review stops too, and is re-run after that one. The stopped run's own writes then do not stop the re-run's gates where they are all that changed a file and the branch you stand on holds the default branch's copy of it, whatever became of the review's handoff: the banners its pass records writing on the package's prompt, wherever in the file each sits, and the defect-log cells its pass records writing in the parent's defect log — a `resolved-by`, a `customer-amended` or a `withdrawn` alike, and a defect it put back to open, with any resolution it then recorded — each the last cell the pass records for that defect, or an earlier one where the run stopped before writing the later — whichever slice's row the defect is raised on. Anything else there stops the gate, which names the first change it could not tie to the stopped run — an edit by hand above all: read those and land them yourself, then re-run. A pass a release before 3.96.0 left records none of its banners or resolutions, so its banners and its `withdrawn` and `customer-amended` resolutions still stop the gate, as they did before that release, its `resolved-by` resolutions being taken by the answers it froze; a review it answered from `--sent` material still needs `--sent` on the re-run; to sweep a dependent it could
only record, once that dependent has its own register on the default branch, against the changed ids
the earlier pass recorded; on a slice whose reconciliation left questions held that were
raised only about the defects of a requirement the customer withdrew, to close them; to take in a
requirement the customer calls missing that you had recorded for a person; with `--turn-down`, to turn down one you had taken in; and, once what else held the
PRD offer back is settled, to be offered it ([*What it offers next*](#what-it-offers-next)).

## Synopsis

```
/brd-reconcile <BRD-KEY> [@<review-file>] [--sent <path>…] [--free-text] [--turn-down [CD#n]…] [--skip-costs] [--skip-feedback] [--enforce-model=<model>]
/brd-reconcile <BRD-KEY> --contract [@<contract-answer-record>] [--skip-costs] [--skip-feedback] [--enforce-model=<model>]
```

- **`<BRD-KEY>`** (mandatory) — the slice this review answers. `resolve-address` searches every
  level it bounds (three) — a root, a slice, an idea-route PRD folder or an Epic folder alike — because a root has to resolve before it can be refused by name;
  format-validated only, never checked against a tracker. **Only a slice is reconciled**: a resolved
  root stops with `BRD_RECONCILE_ROOT_LEVEL`, naming the slices it is carved into, or [`/brd-split`](brd-split.md) as the way to carve one where it has none, and an idea-route PRD folder — a `PRD-`
  folder no BRD carved, carrying no `brd-link.md` — stops with `BRD_RECONCILE_NOT_A_SLICE`, naming
  [`/create-ard`](create-ard.md) and [`/specify`](specify.md) as the way that route goes on, once its PRD is on the default branch wherever the specs tree is a git repository — after [`/create-prd`](create-prd.md), its handoff merged, where the folder holds none yet. An `EPIC-` folder stops with `BRD_RECONCILE_EPIC_LEVEL`, naming the slice the Epic sits in where it sits in one — or, where that slice's `brd-link.md` names no `parent:`, the run stops with `BRD_RECONCILE_BRD_LINK_NO_PARENT` on that slice instead. `--sent`
  does not lift it.
- **A slice whose `brd-link.md` names its `parent:`.** [`/brd-split`](brd-split.md) writes a `parent:` into every slice's `brd-link.md`; one a hand edit left with none stops the run with `BRD_RECONCILE_BRD_LINK_NO_PARENT` in Phase 0, before anything is read through it. The stop names the file, prints `git log -p` on it to find the commit that carried the line, and says to restore the line and land it — or, where no commit carried it, to write it by hand as the key of the BRD folder the slice sits in, or to report it. A legacy folder with no kind prefix whose `brd-link.md` names no `parent:` beside its ledger or inventory is read as a BRD container instead, as before (the [`coverage-ledger-format`](../reference/references.md) reference states the stop once).
- **`@<path>` in place of the key** — an `@` token naming an existing directory under `$SPECS_PATH/specifications/` is the address: it resolves that folder and nothing else, the run taking the key the folder asserts, and it is how you get past an `ambiguous` stop naming two folders that assert one key. A bare key beside it — never a flag or a flag's value — naming the same folder is dropped as the same address typed twice; any other such bare token stops with `BRD_RECONCILE_TWO_ADDRESSES`. Any other `@` token is the review file, which is never a directory.
- **`@<review-file>`** (optional) — the file the customer sent back, **at whatever path it arrived
  on**, when the package went out as an archive and the review came back as a file. It does not
  have to be inside `$SPECS_PATH`. **Leave it off when the customer pulled the specs repository and
  committed their review** (one who could not push sends the file back, and then you pass it):
  their delivery note asked them to commit the review beside the bundle, named exactly as the prompt
  names it, and open a pull request. Once you merge it, the run finds that file on the default
  branch, in the slice's folder or one of its bundle folders and nowhere else, and asks you to
  confirm it — or, where several are waiting, lists them oldest first and asks which: a review
  reconciled later supersedes an earlier one's answer wherever the two differ, so a corrected resend
  goes last; a review on a branch of the repository not merged yet stops with
  `BRD_RECONCILE_REVIEW_NOT_MERGED`, naming the branch — a pull request from a fork shows up only once
  merged, and a branch whose name holds a character other than ASCII letters, digits and `. _ / @ + -`,
  or begins with one other than a letter, a digit or `_`, is not searched, the stop saying how many such branches it left out. Either way you say which file is
  the review — by naming it, or by confirming the one found — and a committed review is moved to its
  canonical name rather than copied, so the folder holds it once. `--sent` needs the path (`BRD_RECONCILE_SENT_NEEDS_REVIEW`).
- **`--free-text`** (optional) — you are telling the run the review is prose, so the reader reads it
  in free-text mode rather than detecting the mode. It never forces a schema parse. It is the
  remedy `BRD_RECONCILE_EMPTY_DIGEST` names for a prose review the schema pass could not see.
- **`--sent <path>`** (optional, repeatable) — the material the customer was *actually* sent, for a
  review that answers a package this plugin did not build: one authored by hand outside this route,
  or sent out of band. Each path may be a file or a directory and may sit anywhere; one that cannot be read stops
  the run with `BRD_RECONCILE_SENT_NOT_READABLE`, and one that is or holds a symbolic link, or anything else that is neither a file nor a folder, with `BRD_RECONCILE_SENT_HOLDS_LINK`. The
  run copies every path verbatim into the BRD folder's **customer-sent-`<YYYYMMDD>`/** and commits
  it beside the review, before anything reads either. A `.git` in it is passed over and named in the report, since git would take the
  copy for a repository of its own.

  Without it, such a review cannot be reconciled at all. The ordinary gate requires a
  `customer-review-prompt-<YYYYMMDD>.md` that `/brd-package` built and handed off, and there is no
  way to produce one after the fact — re-running `/brd-package` today builds a *different* document
  from the one the customer answered. What the gate is really protecting is that a quotation can be
  checked against a committed copy of the document it came from; `--sent` supplies that copy from
  the other direction, so the invariant holds and only its provenance changes. The run records
  which of the two it worked from, in the reconciliation record and in the final report, because
  operator-supplied material was not assembled under the packaging rules and a later reader needs
  to know that.

  It replaces the package gate and nothing else: every other input is still read, wherever it is on
  file. A slice never interviewed is admitted too. It holds no question set and, unless
  [`/create-prd`](create-prd.md) recorded an assumption there, no `decisions.md`, so the run creates
  the register — its header line alone — and a candidate there can answer only such an `[AS#n]`, a
  requirement the slice claims or one the package left out;
  any other goes to a human rather than being frozen. The run refuses the flag (`BRD_RECONCILE_SENT_REDUNDANT`) where a handed-off
  package already exists, rather than admitting a second answer to what the customer saw.

- **`--turn-down [CD#n]`** (optional, repeatable) — you took in a requirement the customer added, and you will not build it after all. Name the review that asked for it, and the requirement by its id, the brackets left out:

  ```
  /brd-reconcile ACME-001-01 @<the slice's folder>/customer-review-20261012.md --turn-down CD#8
  ```

  `[CD#8]` and `8` are read too, and several ids may follow the flag: `--turn-down CD#8 CD#9`. You need not know the number: with `--turn-down` alone the run lists what you took in from that review and asks which. The full line stands ready to copy in the report of the run that took the requirement in, and of each [`/brd-package`](brd-package.md) run since. An id that cannot be turned down, or a run that names no review, stops with `BRD_RECONCILE_TURN_DOWN` before the review is read, and writes nothing: the message says why — another review asked for it, a later one replaced it, it is turned down already, it is their answer to something else — and gives the line to run where there is one. Without the flag, a run asks nothing about what you took in. What follows is under [*Gates*](#gates), Phase 4.

- **`--contract`** (optional) — contract mode: record an answer the customer already gave in a contract document — a tender and its conditions, a contract or statement of work, a signed scope workbook — to a question held for them, with no package sent and no review returned. It reads no returned review, so it takes no `--sent`, no `--free-text` and no `--turn-down` (`BRD_RECONCILE_CONTRACT_FLAGS`). With it, an `@` file names a **contract-answers-`<date>`.md** record an earlier contract-mode run left in the slice's folder, which the run adopts and finishes; anything else stops with `BRD_RECONCILE_CONTRACT_RECORD`. See [An answer already given in a contract document](#an-answer-already-given-in-a-contract-document).

There is **no `--no-docs` flag**, because this command does no documentation grounding at all — see
[What it does not do](#what-it-does-not-do).

All three run flags apply to this command. `--skip-costs` (or `WORKFLOWS_SKIP_COSTS`) skips Phase 15's session-cost entry, still advancing the checkpoint and dropping any deferred cost record a [ceded](../reference/session-cost.md#ceded-runs) `/prompt-brainstorm` or `/prompt-grill-me` run left pending in this session — see [Session cost](../reference/session-cost.md). `--skip-feedback` (or `WORKFLOWS_SKIP_FEEDBACK`) narrows Phase 15's maintenance step to bugs-only, dispatching `defect-reporter` in place of `impl-maintenance` — see [Session feedback](../reference/session-feedback.md). `--enforce-model=<model>` (or `WORKFLOWS_ENFORCE_MODEL`) pins every dispatched agent in this run — `customer-review-reader`, `workflows-core:impl-maintenance`, and, under `--skip-feedback`, `defect-reporter` — to one model, and it is also the flag that changes a degrade path: on a session not on Opus, Fable or Mythos, Phase 1 otherwise records a degradation, since its walk runs on the session's model; under enforcement no degradation is recorded, dispatched agents use the enforced model, while the confirmation walk, the freeze and the sweep still run on the session's own model, since enforcement pins subagent dispatches and never the orchestrator's own inline work — see [Model routing](../reference/model-routing.md).

## No inferred decision becomes a `[CD#n]` without a human

That single rule is what the command is built around, because **normalising
prose into a decision register is inference, and promoting inference to customer authority silently
is the one way this workflow could fabricate a mandate the customer never gave.** A `[CD#n]` reads
downstream as frozen customer authority, decisions are built on it, and nothing on the page would
record that a sentence of prose was read into it by an agent.

**How the command guarantees it** is a property of its phase order, not of its prose:

- `customer-review-reader` is the only thing that reads the review, and it **cannot mint** — every
  free-text decision comes back a `candidate` with `confirmed: false`, and its hard rules forbid it
  any identifier in the delivery side's namespaces.
- The command **never widens that agent's mode**. It passes `auto`, or `free-text` where the operator
  says the file is prose with `--free-text`, and never `schema`. There is no second dispatch to get a different answer.
- Confirmation runs to completion **before** the freeze phase opens, and the freeze phase reads the
  confirmed set and nothing else.
- Every candidate is **a question of its own, with its verbatim quotation and its own answer**. Up to
  four stand on one screen, and never two that bear on one another ([*Up to four to a screen*](#up-to-four-to-a-screen)). There is no bulk
  confirmation, and that omission is required rather than permitted — the quotation is the whole
  mechanism, and one answer given for several turns a confirmation into a formality. The one group answered as one is one
  the review itself draws: an answer and the answers the reviewer's agent applied from it, which the
  customer was shown together, each still with its own quotation (*Gates*, Phase 4).
- A reason nobody gave is **never supplied**. A row confirmed or corrected with `reason: not stated`
  cannot be frozen as `decided` by anyone in the run, and a correction takes a reason — or an answer
  outside the options put — only as the customer's own words, copied out of the returned review, never
  ones the operator writes, and never a reason that only restates the answer. Where the customer
  corrects, drops or adds a requirement, or rejects one of your decisions, their own row is the reason:
  it is quoted whole, and no other is asked for.
- **Contract mode infers nothing either.** You supply the document, the place in it and the passage, verbatim, and name the option it chooses; the run shows the record as it will be written, and nothing is written until you confirm it. The passage is the customer's own words, and it is the record's whole `argumentation` — the customer's ground for the answer, which only an amendment to their document changes — so no reason is supplied there either.

## How it runs

```mermaid
flowchart TD
    p0["Phase 0 — Resolve inputs and gate the sent package"] --> w0{"Phase 0, before its gates: does a newer version of a document it builds on wait on a branch?"}
    w0 -->|"no, or Go on without it"| p1["Phase 1 — Classify + model routing"]
    w0 -->|"Stop — merge it first"| stopw(["Run ends — BRD_RECONCILE_NEWER_VERSION_WAITS"])
    p1 --> p2["Phase 2 — Canonicalise the returned review, and commit it before anything reads it"]
    p2 --> p3["Phase 3 — Ingest the review"]
    p3 --> p4["Phase 4 — Confirm every candidate"]
    p4 --> p5["Phase 5 — Freeze the customer decisions as [CD#n]"]
    p5 --> p6["Phase 6 — Apply the required corrections"]
    p6 --> p7["Phase 7 — Banner the superseded dated snapshots"]
    p7 --> p8["Phase 8 — Resolve the defects the review settled"]
    p8 --> p9["Phase 9 — Update the coverage ledger"]
    p9 --> p10["Phase 10 — The propagation sweep"]
    p10 --> p11["Phase 11 — The stale cross-reference sweep"]
    p11 --> p12["Phase 12 — Write the reconciliation record"]
    p12 --> p13["Phase 13 — Handoff"]
    p13 --> p14["Phase 14 — Next steps"]
    p14 --> p15["Phase 15 — Session maintenance, feedback & cost"]
    p14 -.->|"nothing left to re-enter for + no unallocated row and one covered-here + no prd.md"| prd["/create-prd (PM)"]
    p14 -.->|"nothing left to re-enter for + no unallocated row and one covered-here + prd.md landed"| updateprd["/update-prd (PM)"]
    p14 -.->|"nothing left to re-enter for + no unallocated row and one covered-here + any prd.md landed"| ard["/create-ard (PA, optional)"]
    p14 -.->|"nothing left to re-enter for + no unallocated row and one covered-here + any prd.md landed"| spec["/specify (PE)"]
    p14 -.->|"something to re-enter for — a customer's no still unsettled, a reopened decision, a held question, a disputed finding, an unswept dependent, a contract answer no package has carried, or a round left open on delivery-team work"| reentry["/brd-interview, /brd-package, /prd-ground --rebaseline, or /brd-reconcile on the same review, on this same &lt;BRD-KEY&gt; (PM)"]
```

In contract mode Phases 2, 3 and 4 give way to the contract walk, after Phase 1: the walk confirms each answer, the contract-answer record is written and handed off, and Phases 5 to 15 run on what it confirmed. No reader is dispatched there.

`customer-review-reader` is dispatched once, on the Opus chain, since a correction or a rejection it missed would be in no list; in a review that follows the schema the run counts the rows of sections 4 and 6 itself and shows any it passed over. `workflows-core:impl-maintenance` runs in the
terminal phase for session lessons-learned — replaced by `defect-reporter` under `--skip-feedback`/`WORKFLOWS_SKIP_FEEDBACK`. No other subagent is dispatched.

**The register keeps its lineage record**: the run never re-stamps `decisions.md`. It freezes the customer's answers and never re-reads a decision against the grounding, so the record `/brd-interview` wrote — naming the grounding those decisions were taken against — stands, and a register this run creates stays unrecorded until `/brd-interview` stamps it. Before the customer-review reader runs, the run checks the grounding up its chain, as `/brd-interview` does, and asks where it moved, recording your answer in the register; stopping there ends the run with `BRD_RECONCILE_UPSTREAM_STALE`, and a check that cannot be made ends it with `BRD_RECONCILE_LINEAGE_FAILED`, nothing written in either case.

## What it needs

- **A session with a large context window, about 1M tokens.** The run does not fit one of 200K. [Getting started](../getting-started.md#before-you-start) says how to keep a long run in one piece.
- **`<BRD-KEY>`, and a review — or `--contract` in its place** ([An answer already given in a contract document](#an-answer-already-given-in-a-contract-document) says what that mode needs instead) — a key absent — with no `@<path>` address naming the folder — or malformed stops with `BRD_RECONCILE_NEEDS_KEY`; an
  `@<review-file>` that is not a readable file, or no path and no review committed beside the
  bundle, stops with `BRD_RECONCILE_NEEDS_REVIEW`.
- **A finished review.** Until your customer agrees to send it, their file is named `<BRD-KEY> Customer Review - unfinished.md`. Where the run finds only that one, it stops with `BRD_RECONCILE_REVIEW_UNFINISHED` and names it. You can still take in what it holds, with `@<path>`: every row that says `OPEN` counts as unanswered, the run says that the review came back unfinished, and no group of answers is recommended for confirming, since your customer may not have seen all that was applied.
- **The review as a file, never a symbolic link.** A review that comes back as a link, in an archive or committed by a pull
  request, would have the run read and commit whatever file of yours it points to, and your customer can read that repository. So
  the run stops with `BRD_RECONCILE_REVIEW_NOT_A_FILE` before it reads anything: ask the customer for the file itself, or, where
  you made the link, give the path it points to. The same holds for `--sent` material: a link among it, at any depth, stops the run with
  `BRD_RECONCILE_SENT_HOLDS_LINK`, naming each one. A folder on the way to either may be a link, a `Downloads` on another disk, say: the run
  goes on, and prints where the file really lies before it reads it and again before it asks to commit it. Where a folder the copies go into is a link, the run stops with
  `BRD_RECONCILE_WRITE_LINK` and copies nothing.
- **What else a committed review's pull request changed.** Where the review came in by the
  customer's pull request, the run lists anything else that pull request changed in the slice's
  folder — a package document, the register, the ledger — with the commits that changed it and
  whether each is restored, unchanged or changed again on the default branch now, beside the
  question asking you to confirm the review: you reconcile knowing what came in, or cancel and
  revert that change first. That question never carries a recommendation, because what the run can
  see depends on how the pull request was merged: after a squash, a fast-forward or a rebase it sees
  only the commit that added the review, and it never looks outside the slice's folder.
- **A slice, not a root and not an idea-route PRD folder.** The moment the folder resolves, its
  prefix is tested — `BRD-` is a root, `EPIC-` an Epic folder, `PRD-` a slice or an idea-route PRD folder — never the
  folder's asserted `kind:`. An `EPIC-` folder stops with `BRD_RECONCILE_EPIC_LEVEL` before any gate runs: an Epic holds none of what this command reads, so the stop names `/brd-reconcile <SLICE-KEY>` on the slice above it where there is one — a `PRD-` folder carrying a `brd-link.md`, whatever its `parent:` says, the run stopping with `BRD_RECONCILE_BRD_LINK_NO_PARENT` on that slice instead where it names none — and no command where there is none. A `PRD-` folder carrying no `brd-link.md` was never carved from a BRD
  and stops with `BRD_RECONCILE_NOT_A_SLICE` before any gate runs: it has no package, ledger or inventory for a returned review to land in, and `--sent` does not lift it, so the stop sends it on along the
  idea route — `/create-ard` or `/specify`, or, where the folder holds a `prd.md`, [`/update-prd`](update-prd.md) to revise that PRD from what the review says — or, on a `--contract` run, what the contract document says, the stop saying there that the folder holds no question set for a contract answer to close. A resolved root stops with
  `BRD_RECONCILE_ROOT_LEVEL`, naming the slices it is carved into and `/brd-reconcile <SLICE-KEY> @<review-file>`
  for the one to reconcile — `/brd-reconcile <SLICE-KEY> --contract` on a `--contract` run — or, where it has none, `/brd-split <BRD-KEY> "<how to cut it>"` to carve one first; where the root already carries
  reconciliation artifacts, the stop names those files and leaves them in place, unread.
- **An existing BRD folder.** No folder for `<BRD-KEY>` — searched at every level
  `resolve-address` bounds (three below `specifications/`) — stops with `BRD_RECONCILE_NOT_FOUND` — where the folder is elsewhere in this clone (in your checkout's last commit, on another branch, or on the default branch at origin), or a folder of your checkout may be it and no key finds it (`workflows-core` 1.179.0 or newer), or the clone could not be read to tell, saying which and what to do, and otherwise naming both ways a folder comes to
  exist rather than asserting one.
- **A specs checkout not behind for the BRD.** Once the slice resolves and the specs-repo preflight
  has run, the run checks the branch the specs checkout stands on, before the package gate below.
  Where it is a plugin branch the default branch has moved past under the slice's parent `BRD-`
  folder — a document there, a sibling slice's included, added, changed or removed since that
  branch was cut, session files aside — the run stops, naming the paths and what to run: merge the
  default branch in, where this run builds on that branch — its own `brd/` branch, or an earlier
  phase's open branch it stacks on, with a deepening of the clone first where a shallow clone holds no commit the two share, and the switch to the default branch in its place where a complete clone holds none, since git will not merge them — or switch to the default branch, where it does not. Where the
  `brd/` branch the review's handoff would reuse is open and has changed something under that
  folder, it asks first whether to switch to that branch and continue there, or stop until its pull request, opened first where it has none, is merged, or closed and the branch deleted. A dependent BRD under another `BRD-` folder
  is checked too, but only before the run writes into it, and what that check finds never stops the
  run (*Gates*, below).
- **No newer version waiting on a branch.** Right after that check the run looks for a branch that holds a newer version of the slice's decision register, its coverage ledger, its inventory or its grounding, one that no merge has carried into the default branch — an assumption the last [`/create-prd`](create-prd.md) run recorded, for instance, while that PRD's pull request is open, or what the review of a sibling slice changed here. Where there is one, it names the branch and, where the document numbers them, the items it changed, and asks: stop, merge it first and run this again (recommended; the stop is `BRD_RECONCILE_NEWER_VERSION_WAITS`), or go on without it, which the final report and the pull request then say. The parent's requirement-defect log, which a sibling slice's review changes, gets a line and no question. Where going on switches your checkout to the default branch, the question says so, and you are not asked about that switch again. Nothing is asked about a branch whose change has merged, however it was merged and whether or not it was deleted, about one that did not change these documents, or only marks a decision or a finding as taken up by the PRD, the ARD or a specification, or about the run's own branch, on which it goes on. One whose conflict was settled by hand in a squash or a rebase still asks: delete that branch. One you have given up asks again on each run until you delete it. A branch no command here made gets one line and no question. One merged into the default branch of your clone and not pushed needs no merge: the run says so, and stops with the push that is left.
- **A review the reader could read.** A section with nothing in it says `none`, as the prompt asks. That
  holds for section 7 too, where the package put no question, and it does not make the review prose. Where section 7 or 8 says `none` and the package did ask, the run names each question or assumption left
  without an answer. Where `customer-review-reader` returns no decisions, no
  required changes, no challenges and no blockers, the run reads **section 2's verdict** to tell two states
  apart: `approved` beside four empty sets is a customer who approved and asked for nothing, and is
  recorded as the approval it is; any other verdict — or an absent one — beside four empty sets is
  a review contradicting itself or a parse that failed, and stops with
  `BRD_RECONCILE_EMPTY_DIGEST`.
- **A package already handed off to the specs repo's default branch — or `--sent` in its place.**
  `require-on-main` runs against
  the `customer-review-prompt-<date>.md` of the package the review answers — read from the review's
  `Package reviewed:` line where it can be — before anything else is read, that line excepted, and an unmerged pull
  request stops the run naming the branch/PR state. Where the package is not yet known it gates the
  most recent prompt, but a newer package not yet landed does not stop a review of an older one: the
  run tries each older prompt, and gates the package it resolves once it has read the review. A stop there, after the review is written, offers no switch of the specs checkout and names the package, what the gate found and what to do about it (`BRD_RECONCILE_PACKAGE_GATE_STOPPED`), as does one on the most recent package where the run cannot tell which package the review answers; its last line is the review's own handoff line, since a stop prints no final report. The gate is the prompt rather than the
  register because the committed package is what makes a quotation in the returned review checkable
  against the version the customer actually received. Where the gate reports the prompt is on no branch this plugin hands off, the run **splits a state the gate cannot**: no prompt in the folder means no package was
  ever built (`BRD_RECONCILE_NEEDS_PACKAGE`, run `/brd-package`), while a prompt in the folder means
  the package was built and never handed off, its handoff declined, say (`BRD_RECONCILE_PACKAGE_NOT_HANDED_OFF`, land the
  files that are already on disk: the stop prints the git commands that land them — on a new `brd/`
  branch where none of them that the default branch lacks is committed; where they are committed, on a branch of your own or on
  your local default branch — any of them that branch does not hold committed onto it first — by
  pushing that branch, where `origin` does not already hold every commit of it, and, for one of
  your own, merging it, or, where the default branch is protected, a new `brd/` branch and a pull
  request). The second must **not** send the operator back to `/brd-package`:
  that command will not rewrite a dated bundle, so it stops today and builds a *different* package on
  any other date. That split is made before the review is read; once the review is written, a prompt on no branch this plugin hands off stops as `BRD_RECONCILE_PACKAGE_GATE_STOPPED`, in the second stop's words and with its commands, never as the first, since the run found that prompt in the folder before — and where the review's handoff has since switched the specs checkout off the branch it stood on, a branch of your own or the default branch, that holds some of the package's files committed, taking them out of the folder, that stop names the branch and opens its commands with the switch back to it; where that prompt has left the folder by no such switch, the stop names no command and says to put the prompt back in the folder, then re-run. A re-run that adopts a stopped run's pass, as this page's opening describes, does not gate a prompt whose only changes from the default branch's copy are the banners that run's pass records writing, where the branch you stand on holds the default branch's copy.
- **The parent's defect log, settled.** On a slice the run writes its defect resolutions into the
  parent's `brd/brd-defect-log.md`, so `require-on-main` runs against that log before any answer is
  confirmed. Where it stops — the log edited in the checkout and not handed off, not on the default
  branch at all, changed on the default branch after the run's own branch was cut (merge the default
  branch into that branch), or a repository the gate cannot check — the run names what it found and
  waits for you to settle it and check again, or cancels with `BRD_RECONCILE_PARENT_LOG_UNSETTLED`.
  A run that adopts a stopped run's pass — a re-run naming the same review, as this page's opening describes, or a `--contract @<record>` run, as [An answer already given in a contract document](#an-answer-already-given-in-a-contract-document) says — does not gate a log whose only change from the default branch's copy is the cells that run's pass records writing — a `resolved-by`, a `customer-amended` or a `withdrawn`, each still open on the default branch, and a defect that run put back to open, withdrawn there, with any resolution it then recorded for it — each the last cell the pass records for that defect, or an earlier one where the run stopped before writing the later, which a hand edit back to that earlier value cannot be told from, so the final report names each such cell the run completes — and it tests the log so again each time you check again, never testing again whether what that run put back should have been. A pass a release before 3.96.0 left records no resolution, so of its resolutions only a `resolved-by` naming an answer it froze that settles the defect is taken.
  It tests once: after the review's handoff the run stands on its own branch, where the gate passes
  unless the handoff reused an older branch of the run's own, cut before the log last changed on the
  default branch — the write then lands on what that branch holds, and the newer entries meet it
  when that branch's pull request merges — and where that handoff was declined nothing before the write
  touches the log. A resolution
  is never left recorded for a later run: no later run would write it, and the questions it closes
  would stay held.
- **The slice's interview records and coverage ledger on the default branch.** The run writes its
  answers into the question set, the round records and the register, and its moves into the
  coverage ledger, so in review mode `require-on-main` runs against each of the four that the folder
  holds, after the parent's defect log is settled and before anything is written; in contract mode
  the ledger alone, the contract gate taking the other three. Any stop ends the run with
  `BRD_RECONCILE_NOT_ON_MAIN` once every file is gated, naming each that stopped, what the gate
  found and every command that writes there, and printing beneath it the git commands that land
  those in your folder and on no branch this plugin hands off, in the form your checkout calls for — land what is there,
  and re-run. A run that adopts a stopped run's pass gates none of them,
  in review mode, and not the ledger, in contract mode: no test can tell what that pass wrote there
  from another change, and a gate would refuse the very re-run that finishes it.
- **The grounding on the default branch.** The run tests the will-change rule on the findings'
  `horizon`s, and contract mode's re-run test re-derives what a stopped run's freeze wrote from
  them, so `require-on-main` runs against `grounding/code-grounding.md` and then
  `grounding/design-grounding.md`, each where the folder holds it — in review mode with the
  interview records' gate, in contract mode before that mode's gate tests anything — and both come
  from the copy the gates' results pick: on a `brd/` branch of the run's own, that branch's copy of
  each. An unmerged pull request or a branch never handed off stops the run with
  `BRD_RECONCILE_GROUNDING_NOT_ON_MAIN`, once both are gated; a grounding file in the folder and on
  no branch this plugin hands off is read nowhere, with a line saying so — a slice reconciled with `--sent` may never have
  been grounded — so a finding only it holds is one no grounding file holds. A run that adopts a
  stopped run's pass gates the grounding all the same: no run of this command writes there.
- **The inventory and the code-defect log, read as the default branch holds them.** The run
  writes neither — the code-defect log is `/brd-interview`'s alone — and no gate covers them, so it
  reads the inventory's rows and the log's `[CDF#n]` entries only as the default branch holds them,
  printing a `Landed copy:` line for one your working tree holds differently or alone; with none on
  the default branch the file is read nowhere, a log read nowhere being the absent log a BRD whose
  rounds raised no code defect has. The stale cross-reference sweep is the exception: it reads every
  file under the parent as your working tree holds it, since what it corrects is that working copy. Another BRD's register a package proposal follows, a
  dependent's grounding files, and the customer's document in the parent's folder, are read only as the
  default branch holds them, as the inventory is. A sibling slice's records, which decide
  whether a withdrawal is put back, are read both as the default branch holds them and as your
  working tree does, a ground standing in either keeping the put-back from being made; and the
  sibling slices the propagation sweep takes are found in both, a sibling whose register applies
  from this slice's in either copy being swept — its writes still guarded. The slice's
  `brd-link.md`, for its claims, each package's bundle manifest, and each self-review are read only
  as the default branch holds them, with the same `Landed copy:` line, the review reader handed that
  copy of the self-review's findings; the declared dependents in that `brd-link.md`, which this run
  itself adds to, are read as your working tree holds them. A missing self-review or bundle of the
  package the review answers is checked for on the default branch, and reported, never stopped on. The run's own files — its reconciliation records, canonicalised
  reviews and contract-answer records, and on a `--sent` run the sent files it commits — are read
  as your working tree holds them, as are the dated package files it banners, a banner being written
  into the working copy. On a specs tree that is no git repository the folder's own files are read,
  with no line.
- **`python3`, to write the ledger and to check it.** Each row an answer moves is written through the plugin's own `scripts/split-rows.py`; a row it refuses stays as it was and is named for you. A run that [puts back a withdrawal no answer still stands on](#it-puts-back-a-withdrawal-no-answer-still-stands-on) restores its ledger row through the same script; where it refuses, nothing more is written for that requirement and it is named for you. Every run also reads the ledger through that script, once its own moves have landed, to [name a superseded row whose answer no longer stands](#it-names-a-superseded-row-whose-answer-no-longer-stands); where it cannot, the run says those checks were not made. Without `python3` the run stops at its start, having written nothing.
- **`$SPECS_PATH`** (required) — if unset, the run stops naming `SPECS_PATH`.
- **No repository, and no `$REPOS_PATH`.** Every finding this run reads was pinned and independently
  re-derived by `/prd-ground`.

## What it produces

Under the BRD folder:

| Artifact | What it is |
|---|---|
| `customer-review-<date>.md` | The returned review, copied in byte for byte and committed **before** anything reads it. Stamped with the **customer's** date, not the run's; a second review of that date takes a `-<suffix>` |
| `reconciliation-<date>.md` | What changed, why, which ids, and what still needs a human. Stamped with the run's date; a same-day pass appends. Each pass, under `## Pass <n> — <the file it is over>`, opens before the first freeze |
| `contract-answers-<date>.md` | Contract mode only: each answer you confirmed — its question, document, version or date, place, passage, option and statement — written before the freeze, handed off, never edited |

The reconciliation record also names, on an `- **Agreed:**` line, each requirement you rejected that the
review agrees is not built, so that neither the next package nor a later
[`/brd-interview`](brd-interview.md) round asks about it again.

A **customer decision that overturns an earlier customer decision** is handled like any other
overturn, not left to mint a rival answer: the earlier `[CD#n]` is `superseded` where the new answer
replaces it — answers its own question again, whatever it chooses, so the same option with a
different reason replaces it too, or is their later word on the one requirement its question asked about — naming it in a closing `Superseded <YYYYMMDD>: by [CD#m]`
paragraph, and moving nothing else — and `reopened` where it contradicts or constrains without
replacing, which only a `decided` record can be. A record the will-change rule held `open` is
superseded where an answer to its own question replaces it; one `open` for want of its reason is
completed instead, minting nothing, by an answer choosing what it chose and stating a reason — never
on an entry that puts a record again on a `- **Re-puts:**` line, where it is superseded (step 3) —
and superseded by a new `[CD#n]` where the answer chooses differently, with a reason or without; a
`reopened` one is re-decided in place where
the answered entry names it on a `- **Re-puts:**` line, and superseded where an answer to its
question names it no such way. Where
the answer bears on any of the three without replacing it, the record keeps its status and is named,
with the constraining `[CD#n]`, under what still needs a human. `superseded` and `reopened` are
both statuses the register already defines for `[VD#n]` *and* `[CD#n]`, and an incoming customer decision is one of
the causes that may reopen anything. The case this exists for is the corrected resend the
canonicalisation step calls ordinary — without it, two `decided` answers to one question sit in the
register with nothing to adjudicate between them. A resend's answer that re-affirms the question's live
record never gets that far: Phase 4 records it and freezes nothing (below).

And it updates, in place: `decisions.md` (the new `[CD#n]`, the superseded `[AS#n]` and `[CD#n]`,
each with its closing `Superseded` paragraph, the reopened `[VD#n]` and `[CD#n]`, the `[CD#n]`
re-decided in place — created first, as its header line alone, where a `--sent` run finds none), the `[C]`
question set where one is on file — a slice never interviewed holds none, nor any round record —
`coverage-ledger.md`, the defect log — **the parent's**, when the
run stands on a slice — every dated artifact it banners, every dependent BRD's register the
propagation sweep wrote, and every artifact the stale-reference sweep corrected. The round record is
**appended to**, never bannered: each answered question's terminal disposition, and, where the run's
answers leave every question in a round with a terminal disposition, a closing `Status:` line — the
round's state being what its questions' dispositions decide, and its last `Status:` line the record
of it.

Each new `[CD#n]` that answers a held question copies its `evidence` from that question's own `- **Findings:**` line, and
nothing else in the entry — `evidence: []` where that line names no finding, never because the
findings were written somewhere the run could not read them. It copies its `altitude` the same way,
from what it answers — the held question's own
`- **Altitude:**` line, an assumption's field, or, for an escalated self-review finding, the altitude
of the record or question it targets — and where there is nothing to copy the run decides it by the
downstream artifact the answer must reach, and says so in the reconciliation record. A `[CD#n]`
confirming an assumption that carries `conditional_on` — a contingent acceptance included — copies
that too, as does a later re-decision of it the customer answers the same way, so the propagation
sweep reaches the live decision when the prerequisite's decision moves; one contradicting such an
assumption, or answering outside the options, decides its own dependency, and where it does not
carry the assumption's, the reconciliation record names that value beside it. An answer
outside the options the question put is frozen as the customer gave it: `chosen` carries it after
the register's one fixed marker, and `options_considered` stays as it was put — `["as assumed", "not
as assumed"]` for an assumption, which puts no options. **An answer that is `unmatched` —
about something the package never stated — is never frozen**: the operator records it for a human,
quoting the customer, or rejects it — or, where the reader mis-matched it, names what it does answer,
which re-points it and puts it to the operator again on the picker that takes, the re-point recorded in
the reconciliation record.

**What the customer says without being asked is frozen too, once you confirm it**: a requirement they
corrected or dropped, a decision of yours they rejected, a requirement they say the package left out.
Such a `[CD#n]` records `as the package states` or `not as the package states`, carries the customer's
rows as its reason, rests on no finding and belongs to no interview round. A decision of yours they
reject is reopened, never superseded, so [`/brd-interview`](brd-interview.md) takes it again; a
dropped requirement is rejected in the ledger; and, where a correction bears on open requirement
defects, you are asked which of them it answers. A row corrected through *Correct it* is recorded there too — what the reader
returned, the corrected answer and reason, and where in the review each was copied from — since
which of the customer's sentences is their reason is a reading the run cannot test.

The run makes **two** handoff offers, and they are two different questions: the first hands off the
customer's document — the contract-answer record, in contract mode — the second hands off what the run decided about it. Both land on one `brd/`
branch and one pull request, in the order they happened.
What looks like a secret in the lines the commit adds is asked about first: see *A question about what a commit adds* on `workflows-core`'s Environment reference page. If you have said in this run what to do with its files, the handoff does not ask again; a push needs its own word: see *What you have said about git counts* on the same reference page.
After you merge the pull request, run `/workflows-core:after-merge`, which the run names once it has
pushed: it checks the merge, brings the checkout back to the default branch, deletes the merged
branch and names the next command.

### It puts back a withdrawal no answer still stands on

When an answer drops a requirement, the run resolves the requirement's open defects `withdrawn` and
rejects its ledger row — and it records that withdrawal in the reconciliation record, on a
`Withdrawal` line naming every answer that withdrew the requirement, the defects it withdrew and the
row's value before and after. **Every run, in either mode, tests each recorded withdrawal again**,
and where no answer it rests on still stands — a correction superseded the answer that misread the
customer, the answer was re-decided, or a propagation sweep reverted or withdrew it — it puts back
what that withdrawal wrote, automatically, and says so in the final report:

1. the ledger row first, to the value it held before — `covered-here`, a deferral to this slice, or
   a supersession, never `covered-by` and never `unallocated` — through the plugin's own
   `scripts/split-rows.py`, which compares the row with what the withdrawal wrote before it writes;
2. then each withdrawn defect, back to open — the one way a resolution ever returns to open — and
   resolved again by the answer that settles it, where one does;
3. then each question that withdrawal had closed *answered by the customer — nothing frozen*,
   held for the customer again where a defect it carries stays open, or its requirement is wanted again, so the next package puts it
   and its round is open again — never a question an answer of its own closed.

It reads an answer only to read again one the withdrawal rested on that a propagation sweep
reverted, or one a release before 3.97.0 froze over it (below), writes nothing in the register, and records what
it puts back on a `Reopen` line before its writes. Anything someone has changed since — a defect resolved, a row moved
— is left as it is. **It puts nothing back where another answer still withdraws the requirement** —
this run's own, or an earlier one; where another answer it rested on has gone, the reconciliation record names the one it is kept on.
**It puts nothing back and names the requirement for you instead** where the only answer still
withdrawing it was left open for its reason, where another slice's withdrawal of it stands, where
the row's earlier value cannot be restored or the slice no longer claims the
requirement, where the row cannot be read or written, where the row still cites a defect it cannot
restore, or where any of its defects was withdrawn by hand or by a release before 3.97.0 — by no line
of this slice's or a sibling's. Where a release before 3.97.0 replaced an answer the withdrawal
rested on, or re-decided or completed it — or finished a later release's run that did, before that
run recorded any withdrawal or put-back — no line records whether the newer answer still withdraws the requirement, so the run reads that answer
again: where it still drops the requirement, the run records it on a line of its own and the
requirement stays withdrawn on it, named no more while that answer stands; where it does not, the run puts nothing back and
names the requirement for you. A
withdrawal made by hand or by an older release is named too where this run's answer replaces the
one that made it, whether or not anything was recorded beside it. A row rejected by your delivery
side, by hand or by an older release is no withdrawal: it is left as it reads, with any defect it
cites, and named for you once, while the other defects are put back. Where you put back every
defect and the row by hand, the run closes that withdrawal on a line of its own, writing nothing, so
a later withdrawal of the requirement starts afresh. An open defect that a question of this slice names, and that no held question and no answer on file
carries any more — one it puts back, one whose answer a sweep withdrew, or one an older release left
out of its answer — is named for you too, on every run: no command asks it again. A requirement left withdrawn because of a stop is named again on every run
until you change the row or the defect. Where this run's answers, or its propagation sweep, move an
answer another slice's recorded withdrawal rests on, and no other answer of that slice still holds
it — an answer only that slice's own run can read again, one an earlier release froze or a sweep
reverted, counting as not holding it — it names that slice's run for you, once this run's handoff is merged, and writes nothing there.

### It names a superseded row whose answer no longer stands

When an answer replaces a requirement with another — a `conflict` or `duplicate` settled by keeping
one row and dropping the other, or a requirement replaced outright — the ledger row takes
`superseded-by` the row kept, and the run records that on a `Supersession` line in the
reconciliation record, before the write, naming every answer of the run that gives the row that
value, one left open for its reason included, and the row's value before and after. A correction
that gives the row the value it already reads writes the line too, with that value on both sides.

**It never puts a superseded row back.** Correcting the answer that settled a pair can leave neither
row built: a `duplicate` corrected to keep the other row leaves each superseded by the other, and a
`conflict` corrected the same way rejects the row first kept while the other still reads superseded
by it. So, once its own ledger moves have landed, **every run, in either mode**, checks each recorded
supersession and names for you, without writing anything:

- **a superseded row whose answer no longer stands** — the row still reads the value the lines on
  it last wrote, and every answer any of those lines names has since been superseded, re-decided,
  reverted or withdrawn: one answer still standing, from any question, keeps the row from being
  named — with the lines, what moved each answer and what the row kept now reads, on every
  run until you set the row by hand to another value or the customer gives an answer that replaces
  the requirement with that same row again — setting it by hand to the value it already reads
  leaves nothing the run can see. Where an answer the lines name was replaced, re-decided
  or completed by a release before 3.98.0, which records no such line — or by a later release's run
  that a release before 3.98.0 finished — the run reads the newer answer again, and where it
  still replaces the requirement with the same row, records it on a line of its own, so nothing is
  named;
- **a supersession no line records** — written by hand, by another command or by a release before
  3.98.0 — once, in the run whose answer replaces the one that made it;
- **a `superseded-by` cycle** among the slice's own rows — each superseded by the other, or a longer
  ring — on every run while it stands. A ring through another slice's ledger is not seen, since the
  run reads no other ledger for it.

Where its propagation sweep reverts or withdraws the only answer still standing under a dependent
slice's recorded supersession, it names that slice's run for you, once this run's handoff is merged,
since only that run checks the row, and writes nothing there.

## What a returned decision may answer

The reader takes decisions from every section of the review, and joins the rows that give one answer.
Each answers one of six things, and is matched against what is on file for it.

| It answers | Where it came from |
|---|---|
| a `[C]` question, by its round and position | the `[C]` question set `/brd-interview` held |
| an `[AS#n]` | every open assumption in the register |
| an `[SR#n]` | a self-review finding `/brd-package` disposed `escalated-to-customer` |
| a `[BR#n]` the slice claims | any row saying what the customer wants of it, such as section 4's `corrected` or `withdrawn`; on one you will still not build, also `confirmed`, their agreement, or a row rejecting that decision |
| a `[VD#n]` | a row that rejects or amends one of your decisions, or accepts one you have decided again since |
| a missing requirement | section 4's `missing` rows, any other row that says the package left one out, and a row on one the package lists with no id |

`/brd-package` puts an escalated finding to the customer under its own `[SR#n]` rather than as a `[C]`,
since a `[C]` minted for it would have skipped the tag test. A row that names a requirement by the
customer's own number is looked up in their document. Anything else comes back `unmatched`, and is
never frozen into a `[CD#n]`: nothing records what it settles.

**The reader is handed what each is matched against**: `interview/customer-questions.md`,
`decisions.md`, the slice's inventory, the customer's own document, and the
`self-review-<date>.md` of the package the review answers — named by the `Package reviewed` line
the prompt prints and the review's section 1 repeats, else by the dates section 1 gives the documents it lists, where they all name one package; where the review names a package neither way, the one package, where the run found only one; and otherwise the operator's pick — a date the review names that matches no package the run found goes to the operator, never to another package. On a re-run that finishes an interrupted reconciliation of the same review, the package that reconciliation resolved comes first. The packages are those whose dated prompts the run found in the slice's folder before it gated the package, never what the folder holds after a later switch of the checkout — the review's own handoff can reuse a branch that lacks a newer prompt. A re-run finds its own: a package an earlier run's switch took out of the folder is not among them until it is switched or merged back, and the question says so where the review names its date. Where the package the review answers is one whose prompt a switch took out of the folder, the run stops before the review is read, the review's own copy the only thing written (`BRD_RECONCILE_PACKAGE_NOT_IN_FOLDER`), naming the files the folder lacks and how to bring them back — a merge of the default branch into the branch the run stands on, where that branch was cut before the package landed, or the switch back to the branch the review's handoff left — then the re-run. A package whose prompt the run can read nowhere any more — one that was not committed as the folder held it, and has since gone from the folder — is never resolved to, even where the review names it: the operator is asked instead, and that package is named above the question and not offered. Every package numbers its escalated findings from `[SR#1]` again, so no other
package's file is ever handed over: where the operator cannot tell either, or nothing can be resolved — no package can be read to ask about, or the interrupted reconciliation's package cannot be read here — no self-review is
passed, and every `[SR#n]` answer comes back `unmatched` and goes to a human. A
reader given only the first two returns every escalated
finding's answer as `unmatched` — an answer the customer gave, reported as matching nothing, which is
indistinguishable from one they never gave. The reader also reports which sets it was given, so an
unmatched row can be told apart from a question set nobody passed.

**A `[C]` row may also say it was applied from another answer.** The prompt tells the reviewer's
agent to apply each answer forward to the questions it plainly decides, and to record each such
answer as its own row ending `applied from <round>/<position>`, naming the question whose answer it
follows. The reader returns that marker exactly as written — in free-text mode only where the
quoted passage carries it word for word — and reports a malformed one as an anomaly rather than
repairing it. The run then confirms such a row together with the answer it follows (*Gates*,
Phase 4).

**A torn write matches nothing.** An entry, a record or a code-defect entry stamped with a round
whose `interview/round-<N>.md` does not exist or does not name it — what a
[`/brd-interview`](brd-interview.md) run left when it stopped before writing that record — counts
for nothing. An
answer citing a torn entry, a torn `[AS#n]` or a torn `[VD#n]` is carried `unmatched` and never frozen, a torn record
is neither superseded, reopened nor swept, and the final report names each torn write found. This
command removes none of them; the next `/brd-interview` run does.

## Up to four to a screen

The run puts the review's decisions to you up to four at a time. **Each keeps its own quotation, its own options and its own answer**; nothing on the screen answers two of them. Four quotations at once are easier to skim than one, so read each before you answer it.

- **The order** is the package's: the questions by round and position, which go requirement by requirement, then the assumptions, the escalated findings, and what the customer said without being asked — on a requirement, on a decision of yours, on what is missing. Each question opens with its number, `8 of 26`.
- **Two that bear on one another never share a screen**: two answers to one question, two that pull against each other, one that cites the other, one that corrects, extends, puts off, drops or wants again a requirement the other is about, or adds a missing one it is about, two that would reopen the same decision of yours. The later one waits for a later screen, so numbers can skip — 5, 6, 7, 9 — and its question then says what you answered to the first.
- **Some stand alone**: an answer with the answers applied from it; a missing requirement, while the run asks whether an earlier review brought it; and a decision whose quotation is too long for the dialog, which is printed whole above its question.
- **An answer settles its own question only.** Reject one, or send one back to the customer, and the others stand as you gave them. What an answer calls for — your reason for a rejection, the corrected row — is asked after the screen, one at a time. That question names the decision it is for. Words the run cannot read as an option put that one question again, alone. One you leave out is asked again on the next screen, and never counts as a yes. Where an answer changes what another question on the screen said, that one is asked again too, alone.
- **Typing `cancel` in any of them stops the walk**, and no answer on that screen counts. The answers of the screens before it are kept ([*Stopping and resuming*](#stopping-and-resuming)).

The contract walk (below) stays one answer at a time: you type each of its answers in from the document.

## An answer already given in a contract document

A question held for the customer may already be answered in a document the customer issued or signed: a tender's conditions settle who owns a piece of work, a signed scope workbook settles what is in scope. Sending such a question in the next package asks the customer to repeat a term they have already committed to, and buries the questions still open. `--contract` records the answer instead, with no package sent and no review returned. A document your own side wrote, the minutes of a conversation and your team's own principles are not contract documents: none is an answer the customer gave. Nor is the customer's BRD itself, whose sentences are what the questions ask about.

**What it takes.** A held `[C]` question whose last state is *held for the customer* — not one merged into another, whose answer is given on that other question — carrying no re-tag line, no `Re-puts:` line — an answer to a question that puts a record again stays with a returned review — and no answer already frozen against it, and whose requirement defects, where it has any, are not all withdrawn, or that still asks about another requirement. It also takes, to correct it, a question an earlier contract answer closed, where that answer is still the question's live record: the new answer supersedes it — even where it changes only the document or the place the passage came from — and the walk shows the record it replaces. A correction is taken even where the misread answer withdrew the question's requirement — the misreading that does most harm — and where no other answer still withdraws the requirement, the run puts back what that withdrawal wrote ([It puts back a withdrawal no answer still stands on](#it-puts-back-a-withdrawal-no-answer-still-stands-on)); where it cannot, it names each withdrawn defect and the rejected row under *what still needs a human*, with why. The run prints how many held questions qualify and how many each test turns away, with the qualifying addresses round by round, and stops with `BRD_RECONCILE_CONTRACT_NOTHING_HELD` where none does.

**What you do, one answer at a time.**

1. Name the question by its `<round>/<position>`, or type `done` where there are no more, or `cancel` to stop. An address that does not qualify is answered with the test it fails, and asked again.
2. Give the document — its title, and a path to the file where it is in the specs tree, on the default branch — its version or date where it has one, the place in it (a section, clause, page or row, in your own words, written `section 3.1` rather than with a section sign, and naming no `[BR#n]` or other identifier, since it ships in the register as the package's own words), and the passage, word for word — the whole clause, sentence, row or cell, at least six words long, or twelve characters in a language written without spaces; a shorter one is taken where you confirm it is a whole row, cell or clause, and the record shown back says so. Where the document is a text file in the specs tree, the run checks the passage occurs in it, whitespace and quote marks normalised, and asks again if it does not; that is all the check proves — not that the passage sits at the place you gave — and the record says `Quote checked: yes — the passage occurs in the file, whitespace and quote marks normalised`. A spreadsheet, a PDF or a document given by its title cannot be checked, and the run says so.
3. Say which of the question's options the passage chooses, or that it answers outside them.
4. Read the record as it will be written — the passage, where it came from, the option, the one-sentence statement, the findings, defects, altitude, round and every requirement defect it copies from the question, and the status it takes once the will-change rule has been tested on it — and choose *Confirm*, *Correct it* (re-enter whichever item is wrong, then see the record again; a corrected question is resolved again, and everything the record takes from the question — the option, asked again, and the findings, defects, altitude, round, statement and status — is taken again from the new one) or *Drop it* (record nothing for this answer; the question stays as it stands — held, or closed by the answer a correction would have replaced). A typed answer is read as one of the three or the question is asked again, because this is a picker through which the customer's authority enters the register. No option is recommended, and the question says so.
5. Record another, or finish; once every qualifying question is answered, the walk finishes by itself.

Typing `cancel` at any question of the walk stops it with `BRD_RECONCILE_CONTRACT_ABORTED`, nothing written; every question says so. Nothing is written until the walk finishes with at least one answer confirmed, and finishing with none confirmed stops with `BRD_RECONCILE_CONTRACT_NONE`. The run then writes **contract-answers-`<date>`.md** — the run's date, taking `-2`, `-3` and on where a record of that date is already there — offers to hand it off as it offers a returned review, and runs the rest of the command — the freeze, the defect resolutions, the ledger, both sweeps, the reconciliation record and the handoff — on what you confirmed.

**What it records.** Each answer is a `[CD#n]` like any other customer decision, with three differences a later reader can see: `taken: contract`, which says plainly that the question was put to no one because the customer's document answered it; `contract_source`, naming the document, its version or date and the place; and an `argumentation` that is the passage itself, verbatim. The question closes *answered by the customer*, naming that `[CD#n]`, in its round record and in the question set — the same line a package answer writes — so the next [`/brd-package`](brd-package.md) does not put it to the customer, and [`/brd-interview`](brd-interview.md) reads it as the customer's answer, a question deferred on it included. The register travels in the next package, so the customer sees every answer recorded from their document, with its passage and its place, and may answer it again in their review — which is why, where [`/brd-package`](brd-package.md) has anything to send, the run offers it in place of the hand-over. Where it has nothing to send, no package goes out, and your confirmation is the only check the answer has met until one does. The document's title and its version or date are quoted names, which the package's plugin-free scan reports rather than stops on; the place is your own words. To correct a misread answer, record the right one with another `--contract` run: it supersedes the earlier record.

**What it needs.** The slice's grounding gated as for any run, before anything else is tested, and the interview's question set, round records and register on the default branch — the run gates each, stopping with `BRD_RECONCILE_CONTRACT_NOT_ON_MAIN` once every one is gated, naming each that is not and printing the commands that land those on no branch this plugin hands off, and with `BRD_RECONCILE_CONTRACT_NO_QUESTIONS` where the slice holds no question set — and the parent's defect log settled and the coverage ledger on the default branch, as for any run. An unfinished pass stops the run with `BRD_RECONCILE_INTERRUPTED_PASS` before any gate — on a run without `@<record>`, any unfinished pass, and on a `--contract @<record>` run, one over another review or record — so a run a lost session cut off after its freeze is told the re-run that finishes it; re-run on that file — with `--contract @<record>` where it is a contract-answer record — to finish it first. A `--contract @<record>` run takes its answers from that record: it skips each entry already frozen, and each the register already holds as the same answer, shows you each that still qualifies, to confirm or leave — the record is never edited, so a wrong one is left and recorded again by a fresh run — and names each that no longer qualifies. It never stops for want of a confirmed entry: it adopts the pass a stopped run left and goes on through the freeze, the sweeps and the handoff, so the same re-run finishes a run a stop interrupted and sweeps a dependent whose register has since landed. The stopped run's own writes, which its pass lists, do not stop the re-run's gates where they are all that changed a file and the branch you stand on holds the default branch's copy of it, whatever became of that run's handoff, and each is what the files on record say that run wrote: each answer it froze exactly as its contract-answer record, its question and the grounding give it, field by field; each record it superseded, moved as its pass says; the lines answering its questions and closing their rounds; and the cells its pass records writing in the parent's defect log, a `withdrawn` and a put-back's open among them, each `resolved-by` also naming an answer that passed the field-by-field test — or, for a defect that run put back, the first decided answer settling it in your checkout's register, leaving out the answers that run froze and any the default branch does not hold unchanged. They land with the re-run's. Anything else stops the gate, which names every command that writes there and the first change it could not tie to the stopped run: an edit by hand, even inside an answer that run froze; another run's write; and the writes no file on record can check — a record it reopened, a question that closed because its requirement was withdrawn, and one held again because a defect of it was put back. Read those and land them yourself, then re-run. The stopped run's writes into another slice's register, by its sweep, are never landed by the re-run, which names each for you to land. A fresh `--contract` run that finds a contract-answer record no reconciliation pass names — its run stopped before freezing anything — offers to resume it, and resumes nothing unasked.

## Gates

- **Phase 0 — the root refusal, tested the moment the folder resolves.** A resolved `BRD-` root
  stops with `BRD_RECONCILE_ROOT_LEVEL` before any other gate runs: reconciling happens at the slice
  and nowhere else. A resolved `EPIC-` folder stops with `BRD_RECONCILE_EPIC_LEVEL` at the same moment. An idea-route PRD folder stops next, with `BRD_RECONCILE_NOT_A_SLICE`, before any
  other gate runs.
- **Phase 0 — the package merged, or `--sent` supplying it.** Reconciling against a package that exists only in a working tree
  would freeze customer authority against a document nobody can produce later. `--sent` meets that same requirement from the other direction, by committing the material the customer was actually sent into the folder beside the review; it is refused where a handed-off package already exists, save on a later run over a review an earlier run took with `--sent`, which reads the material that run recorded and makes no such check. Allocation and the
  interview rounds are **not** re-gated: both were gated upstream, and a second differently-worded
  copy of either rule would eventually disagree with the first.
- **Phase 2 — the date is derived from the review, not from the package.** The ladder reads the
  review's own section 1 date first, then a `<YYYYMMDD>` in the review's filename, supplied or found, then prompts. The
  filename rung is **rejected when its date equals the packaging date** of any prompt in the folder,
  since a review may answer an earlier package: the two matching is the signature of a reviewer echoing the stamp already printed in the
  package rather than dating their own work, and a date that records when the package was *sent*
  is no more the review's date than today's is.
- **Phase 2 — a returned review is never overwritten, and a second one that day is not refused.** A
  destination that already exists and is byte-identical is a resumed run and proceeds. One that
  **differs** is a second review carrying the same date — a corrected resend, or two reviewers on the
  customer side — which is ordinary, not an error: the run prompts for a disambiguating suffix and
  copies to `customer-review-<date>-<suffix>.md`. A date cannot disambiguate two files genuinely
  written the same day, and telling the operator to rename the incoming file would be telling them to
  record a date the review does not carry. Only declining to name a suffix stops the run
  (`BRD_RECONCILE_REVIEW_EXISTS`).
- **Phase 6 — a section-12 row instructs an edit; it does not authorise a field this command may not
  write.** Prose, `slices.md` and the seed files are corrected in place — with exceptions whose
  prose is not corrected in place either: `code-defect-log.md`; every file under `grounding/`,
  `interview/customer-questions.md` and the BRD defect log (the parent's, on a slice), each another
  command's or phase's to write, and any other document a bundled filename resolves to that no rule
  lets the phase write, each refused and carried into *what still needs a human*; and an effort proposal
  (`proposal.md` or `proposal-brief.md`, a slice's or the umbrella's, reachable only where a
  `--sent` package carried one, since a package [`/brd-package`](brd-package.md) builds carries
  none). A row asking to change a coverage-ledger `disposition`, an inventory row's
  `id`/`text`/`source_anchor`, **any field of a register record** — all sixteen of them,
  `argumentation` among them —
  `brd-link.md`'s `parent:`/`claims:`, any field of a `[CDF#n]` in the code-defect log, any line
  of a dated file — the prompt, a self-review, a round record, the bundle's manifest; a row naming a
  bundled document is taken on the working document it was copied from — or any line
  of an effort proposal or of an archived revision of one is **`refused-with-reason`** — each is
  fixed by a rule this command does not own, and the customer cannot be expected to know which; a
  proposal moves only by a revision, which archives the prior and classifies what moved, so it is
  never edited at all. The refusal names the channel that *does* carry the substance: a `[CD#n]`, with
  a `customer-amended` resolution of each defect it answers (one you did not confirm is under *what
  still needs a human* in the reconciliation record), a later [`/brd-interview`](brd-interview.md) round, whose
  operator owns every code-defect disposition, the next [`/brd-intake`](brd-intake.md) run, a re-run
  of the command that wrote the proposal ([`/prd-proposal`](prd-proposal.md) for a slice's,
  [`/brd-proposal`](brd-proposal.md) for the umbrella's, none for a row naming only an archived
  revision, and the row carried into *what still needs a human* either way), or — for a row asked to be built that already carries a fate — the next [`/brd-interview`](brd-interview.md) round, which asks you whether to build it, the reconciliation record's *what still needs a human* naming it until then.
  **What is refused is the edit, not the change** — and saying so is the difference between a
  refusal the customer accepts and one they re-request next round. **A correction to the
  transcription of a customer's image is applied**: the review's section 4 asks the customer to
  confirm or correct it, and a correction the transcription itself must carry comes back as a
  section-12 row naming the figures file, whose *Text*, *Annotations*, *Flow*, *Illegible* or
  *Depicts* the run corrects in place — it is the plugin's reading of the picture, not the
  customer's document. On a slice that file is the parent's, so where the cross-BRD guard stops the
  write the row is `deferred-to-next-round`, never `applied`. The image is never touched, the file's
  *Read*, *Appearance*, hash, *Linked from* and *Rows* lines are refused as
  [`/brd-intake`](brd-intake.md)'s, and the correction **closes no defect**: an inventory row
  quoting the corrected element is not rewritten, and since a corrected transcription is not
  corrected requirement text, any defect the row carries stays open for its own question while the
  row goes to *what still needs a human*. A later intake keeps the corrected transcription for as
  long as the image's bytes are unchanged.
- **Phase 4 — the confirmation gate.** No `[CD#n]` is written while any decision the reader returned
  is unconfirmed (`BRD_RECONCILE_UNCONFIRMED`). The run says first how many decisions it will put, and
  numbers them, up to four to a screen ([*Up to four to a screen*](#up-to-four-to-a-screen)); a walk cut short keeps its answers for the next run ([*Stopping and resuming*](#stopping-and-resuming)). Each question shows every row that gives the
  answer, whole above the question where the dialog cannot hold it, any other decision it pulls against, and what confirming it does. The four values are
  `confirm`, `correct`, `reject` and `ask-the-customer`. A requirement the customer calls missing takes
  one of four — taken in as a `[CD#n]` with no `[BR#n]` of its own, turned down, recorded for a human, or no request at all.
  Where an earlier review brought any, you are first asked, for each new one, whether it is one of those, turned-down ones
  included: whether two rows ask for one thing is yours to say, and no comparison of their words can. *Turn it down* where you will not build it: you type the
  end of the sentence *… we will not build it, because …*, leaving out names, prices and documents of yours, which nothing checks for, and the next [`/brd-package`](brd-package.md) tells them, once. It
  asks nothing of them and holds no PRD back. Where no package follows, tell them yourself.
  **You can turn one down after you took it in**: run the command again on the review that asked for it, or on the later one that reworded it, with `--turn-down`. After the last
  other question it shows what already stands on that requirement, and asks for your reason; typing `keep` leaves it in. Turned down, its `[CD#n]` reads `withdrawn`, the next package tells the customer that you had said you would build it and
  why you will not, and the next [`/update-prd`](update-prd.md) withdraws its story. Until they have been told, a run on that review without the flag puts the question again, to take it in after all or to mend the reason. *No request here* is for a row that asks for nothing, or takes a request back: they are told nothing. One you had recorded or turned down, and they speak of again in a later
  review, is shown with all they said of it and what you answered, and your answer settles all of it: *No request here* ends the wait, so it is no answer to
  a row that only repeats the wish. A row that only agrees with your turning it down is not put to you. An
  `unmatched` answer takes one of two — recorded for a human,
  quoting the customer, or rejected — and is never frozen on that form, save that a free-text answer
  naming what it does answer re-points it onto the options its target takes; the four-option picker carries no bulk
  confirmation, and a free-text answer is otherwise **normalised into those values or the candidate
  is re-asked** — never written through as another. *Reject* reads **no decision to freeze**: the
  customer declined to answer, or the row is not an answer at all (context, thanks, scheduling). It
  never says the review is not the customer's — a decline is theirs, and it is clear; it simply holds
  nothing the register can take, so it is neither confirmed nor sent back to the customer, and a
  held question it answers stays held, to be put again by the next package, save the two cases
  below where the question has stopped applying.
  The family's shared question rules name this picker for that reason:
  the prompt's free-text option is supplied by the harness and no picker can decline it, so a picker through which customer authority enters the register — this one, the missing-reason picker, the conflicting-answer picker, the propagation sweep's and contract mode's confirmation picker — is protected by what the run does with
  the answer rather than by what the array leaves out. Typing `cancel` at any question of the walk stops the run with **nothing
  frozen** (`BRD_RECONCILE_WALK_ABORTED`) — save where a missing reason is asked about, whose own *Cancel* goes back to the candidate — and each question says so. No record exists until the freeze phase. The answers of the screens before it are kept on your machine,
  and the stop names the re-run that goes on after them, on the review's copy in the slice's folder.
- **Phase 4 — a resumed run never re-asks what it already settled.** Every target is first
  resolved to its question's **live record**: the earliest record frozen against it — the one its
  first answer names, an answer frozen `open` for want of its reason on a question still held, the
  assumption itself, or the record its `- **Re-puts:**` line names — followed through every
  supersession to the successor that stands. An escalated `[SR#n]` resolves only through the
  self-review file of the package the review answers, since every package numbers those findings
  from `[SR#1]` again, and follows a `- **Re-escalates:**` line on its entry — one the operator
  confirmed names the same finding — to the earlier finding the customer already answered; where
  nothing resolves, nothing is skipped and the answer supersedes
  nothing. A candidate whose chain holds a record an earlier pass over **the same
  review** wrote is skipped as already reconciled, whatever that record's status is now, and one a
  review reconciled later has answered is skipped as answered since, so
  re-running an earlier review never reverts a later one's answer. A different review — a corrected
  resend — freezes nothing where its answer re-affirms the live record, tested once the operator
  has confirmed the row, and so the option it maps to and, in free-text mode, a missing reason: on
  a `decided` record, `conditional_on` or not, the same `chosen` and a reason byte-equal to the
  customer's words the record's `argumentation` closes on once whitespace is collapsed; on a
  `decided` or `open` one, the same `chosen` with no reason stated at all, since a missing reason is
  not a different one. It is reported as *already reconciled, re-affirmed by* that review, mints
  nothing, marks nothing answered and adds nothing to the propagation sweep; any other answer to
  that record, once frozen — the same option with a different reason included — is a new answer
  that supersedes it. An answer whose live record is `withdrawn` freezes nothing: the operator
  records it for a human or rejects it, and either way a held question it answers is closed,
  naming the withdrawal, so its round can close and no later package carries it. **A held question
  whose requirement defects are all withdrawn closes too**, once this run has resolved the defects:
  every `Requirement defect` line on it names a defect the parent's defect log now resolves
  `withdrawn` — by an earlier run, or by this one, on a decision it froze, completed or re-decided — the question asks about
  no requirement those defects do not touch, as one that another question was merged into can, and it has no
  record of its own: none frozen against it, by this run or an earlier one, and no `Re-puts:` line.
  So does one whose every requirement the customer has dropped, with or without such a line.
  A question that asks whether a requirement may be left out, or may come later, closes too once they have asked for it, or agreed to just that,
  anywhere in a review, or it is in scope or another slice's by now: no package puts it again, answered or not. A `confirmed` on a requirement the package plans for later agrees to just that; marked `corrected`, it goes to your team only where they say that they need it now.
  Such a question closes *answered by the customer — nothing frozen*, naming the withdrawn defects or requirements
  and, where this run withdrew them, the decision that did, whichever order the walk took the
  answers in. Where a later run puts one of those defects back, or the customer wants the requirement again, the question is held for the
  customer again, its round open again, and the next package puts it. The `answered by the customer — nothing frozen` line is never read as the question's own record, so a later answer
  cannot supersede the other question's withdrawal through it. A reply — a decline included — is kept,
  with the customer's condition for asking again, under *what still needs a human*. One defect still
  standing, or one other requirement asked about, keeps the question held, and a withdrawal frozen `open` withdraws nothing yet. A question
  that does carry a record — an answer frozen `open` for its reason, say — stays held, is named under
  *what still needs a human*, and a later answer to it is walked against that record — one that
  completes or replaces it with a reason closes the question. Where the
  defects were already withdrawn before this review and the question asks about no other requirement and has no record of its own, the
  walk offers such a reply the two record-or-reject options only — save where every answer that
  withdrawal still stands on is one this same review answers too: the reply then takes the full
  confirmation picker, since freezing those answers may put the defects back, and the walk names the
  conditions under which the put-back can still be stopped, and what then happens to a reply you
  confirm. A slice whose reconciliation left such questions held closes them when you re-run
  `/brd-reconcile <KEY>` on the review it already took, passing its `customer-review-<date>.md`. That
  re-run skips every decision the earlier pass froze, and offers again every answer to a question it
  froze nothing for, never one the customer declined; after a pass of an earlier release it also puts, for
  the first time, each requirement the review corrects, drops or calls missing and each decision it rejects. Its section-12 corrections are put again with every earlier pass's listing beside
  each, since that earlier pass's record names no row by position: point each to the listing that
  applied or refused it, and it is reported already disposed; one matched to a deferral, or to none, is
  disposed again. A live record `open` for want of its reason is **completed**,
  minting nothing, by an answer with its own `chosen` and a reason now stated — never on an entry
  that puts a record again on a `- **Re-puts:**` line, where it is superseded (step 3) — and
  superseded by one choosing differently. A record
  the will-change rule held open is never completed: it already carries the customer's choice and
  reason, so a later review's answer against it mints a new `[CD#n]` that supersedes it — never
  reopens it, since a record held `open` was never decided — and the rule is tested on the new one.
  One the rule wrote `conditional_on` its prerequisite is decided, so an answer that constrains it
  without replacing it may reopen it instead. And an answer to a question that puts a record again,
  on an entry naming it on a `- **Re-puts:**` line, turns on that record's status, read as the
  register stood before the freeze wrote anything: a record the rule held is superseded by the new
  `[CD#n]`; one that reads `reopened` — reopened by `/brd-interview` because a re-grounding moved its
  evidence, or reopened by this command, by a propagation sweep or by an interrupted run before
  [`/brd-interview`](brd-interview.md) put its question again — is **re-decided in place**, keeping its id, the customer's new reason appended beneath the `Reopened` paragraph;
  one another answer superseded while the question travelled is followed to its live successor,
  which the answer then acts on as though the line named it; and one withdrawn while it travelled
  keeps its status and takes no answer — nothing is frozen; recorded for a human, it is
  named there, and whether recorded or rejected the question is closed, naming the withdrawal. Where another
  answer in the same run also bears on that record, the `- **Re-puts:**` line decides it. Where
  answers reach one record with none naming it on such a line — one replacing it, others only
  constraining it — the one that replaces it decides it, as it would for the status the record held:
  superseded by that `[CD#n]`, or, where it was frozen `open` for want of its reason and the answer
  chose what it chose, completed by it; a terminal record takes nothing. Two or more answers that
  only constrain one `decided` record reopen it once, naming every one of them as the cause. In
  every case the record is named with every `[CD#n]` that reached it under what still needs a human.
- **Phase 4 — two candidates answering one question are never both frozen.** Where a second
  candidate is confirmed onto a question another candidate of the walk already took, the operator is
  shown both and picks one to freeze — or asks the customer and freezes neither; the one set aside is
  named under what still needs a human as a conflicting answer, beside the one frozen in its place (or noting that the one kept went back to the customer for its reason); a later candidate onto a question the operator sent back to the customer goes back with it.
- **Phase 4 — an answer and the answers applied from it are confirmed as one group.** A row the
  reviewer's agent marked `applied from <round>/<position>` was not asked of the customer: it was
  derived from the answer to that question, and shown to the customer with it at the end of a
  sitting. The answer and every row applied from it — and from those, in turn — are shown together,
  each with its quotation, and asked once:
  `choices: ["Confirm the answer and every answer applied from it (Recommended)", "Let me name the ones to correct (you'll be prompted)"]`
  — or, where any of them carries the line saying the basis of a proposal the package showed has
  moved (below), `choices: ["Confirm the answer and every answer applied from it", "Let me name the ones to correct (you'll be prompted)"]`,
  which recommends nothing. The second option asks which, by `<round>/<position>`, and asks again
  for a name that matches none of them; each one named goes to the ordinary four-option picker on
  its own, and the rest are confirmed. Every check that follows a confirmation — the
  conflicting-answer picker, the re-affirmation test, the missing-reason picker — still runs on each
  row alone. A confirmed row is frozen as a `[CD#n]` with `taken: applied` and `applied_from` the
  `[CD#n]` of the answer it follows, numbered and written after that one. **A row is frozen as
  applied only from its answer as the review gives it**: where that answer is corrected, rejected,
  recorded for a human, sent back to the customer, set aside as a conflicting answer, or sent back
  or frozen `open` for want of its reason, or was already reconciled by an earlier pass over the
  same review that did not list the row as applied from it, every row applied from it is **held** — nothing is frozen from
  it, a held question stays held, and the next package puts it again — because freezing it alone
  would record the agent's derivation as the customer's word. Where the answer's own fate already
  holds every row, the rows are held with no question put. A row applied from a question no single answer of
  the review answers is in no group, and is recorded for a human or rejected. An answer to a
  strategic question closes its own question only: what its coverage names closes only where the
  review answered it or applied it from that answer, and the rest stay held. Where the question's
  record on file is itself an applied one, a row re-affirms it only if it follows the same record;
  otherwise it is a new answer.
- **Phase 4 — a proposal whose basis has moved is named.** The proposal tested is the one the
  package showed — read from the prompt the customer was sent, its proposals table and its
  strategic questions, and matched to its line in the question's round record — never the round
  record's last line, which an interview run after the package may have written. Where that
  proposal follows a delivery-team decision, the candidate is shown with it and the decision's
  status now. Where the decision has since been reopened, superseded or withdrawn, or reopened and
  re-decided since the package's date (its `Reopened` paragraph says when, a sibling's re-decision
  included), or a later proposal or withdrawal follows the one the customer saw, or any of it cannot
  be read, the walk says plainly that a customer who confirmed the proposal confirmed a position
  whose stated basis has moved; no option is recommended, and the operator decides. A question the
  prompt showed with no proposal following a decision — a strategic question's planned answer, or
  none — is the customer's own answer, and nothing tests it. A proposal is matched to its line
  exactly, never to a later, longer line following the same decision, and is shown in the prompt's
  own words. Where the run cannot tell which package the review answers, it says that no prompt
  says what was proposed for each question carrying a proposal that follows a decision, and that
  line takes the group array that recommends nothing too.
- **Phase 4 — a reason nobody gave.** A confirmed candidate, or a corrected row, whose reason is
  `not stated` takes one of exactly two routes: ask the customer and freeze nothing, or freeze it `status: open`, which
  puts the answer on the record and makes it unusable downstream until the reason arrives — the second
  for a held question alone, since nothing asks again for the reason of an assumption or an escalated
  finding. The picker's last option, *Cancel — return to this candidate's four options*, resolves nothing: it puts the candidate back on the four-option picker, so *Correct it* can be taken there. Supplying
  the reason is not on the list — a supplied reason is the delivery team's argument recorded as the
  customer's, and it will be defended later as theirs. A held question whose `[CD#n]` is `open` for
  want of its reason **keeps** its *held for the customer* state and its round stays open, so the
  next package asks for the missing reason; closing the round there would retire the only mechanism
  that would ever chase it. A question an earlier review already answered is not held again: a new
  `chosen` given there with no reason supersedes its record with an `open` one that no package
  re-asks, so the record is named under what still needs a human. The same `chosen` with no reason
  never reaches this picker: it re-affirms the record and is skipped.
- **Phase 5 — a row the slice does not claim is written with the parent's key in front.** Every
  field the freeze writes names such a row `<PARENT-KEY> [BR#n]`, as
  [`/brd-interview`](brd-interview.md) wrote the question — the decision's statement and the options
  put, a question that names such a row bare qualified as it is copied — because the register ships
  in the slice's next package, which carries only the slice's own inventory and ledger. The customer's quoted
  reason, and an answer quoted outside the options, stay exactly as they wrote them, and
  [`/brd-package`](brd-package.md) reports a hit there rather than stopping on it.
- **Phase 5 — the will-change rule binds a customer decision too.** Where *every* finding in a
  `[CD#n]`'s `evidence` list carries `horizon: will-change`, the record is still written with the
  customer's answer verbatim, but never as an unconditional `decided`: `conditional_on` the
  prerequisite decision where every such finding names the same one, and `status: open` where they
  name more than one. Re-basing it on a `current` finding is not offered here, because a `[CD#n]`'s
  evidence is the question's as the customer was put it. A finding whose prerequisite does not carry
  its BRD key is never resolved into one: the record is held `open` and the unqualified value named.
  Either way the record is listed under what still needs a human in the reconciliation record. The
  customer did answer, so the question closes as *answered by the customer* and its round can close.
  Another answer to the question as put never settles a record held `open` or `conditional_on` — the
  new record's evidence is the question's too, so the rule fires on it again and it is written the
  same way in turn — superseding one held `open`, and one written `conditional_on` where the customer
  answered differently. What settles it is the prerequisite
  shipping, a `--rebaseline` grounding pass that supersedes the findings it rests on, and a later
  interview round — proposed once every round is closed, and only once the new findings no longer
  carry `will-change` — that puts the question against them on an entry naming the record on a
  `- **Re-puts:**` line, whose answer, frozen by a later run of this command, supersedes it. A record held
  `open` fires no re-entry option of its own, and is named in what remains. One written
  `conditional_on` is decided and consumable downstream, fires no re-entry option either, and has a
  second exit: the propagation sweep reaches it by that field when the prerequisite's decision
  moves, and may revert or reopen it in place. The propagation sweep's citation pass also reaches a
  held record of either kind that names an id a later reconciliation changed, and may withdraw or
  revert one held open.
- **Phase 5 — what is applied from a decision moves with it.** Where the freeze supersedes or
  reopens a record of the slice's register, every record there taken `applied` from it — and from
  those, in turn — is reopened in the same write, naming the record it followed and how that moved,
  and the slice's next [`/brd-interview`](brd-interview.md) puts it again. One already reopened or
  terminal does not move again; one held `open`, which cannot be reopened, is named for a human. A
  record this run's own answers replace takes that instead.
- **Phase 6 — the correction gate.** Every section-12 row takes `applied`,
  `applied-with-deviation`, `refused-with-reason` or `deferred-to-next-round`
  (`BRD_RECONCILE_UNDISPOSED_CORRECTION`). The run proposes one for each row and shows them as one list,
  which you take as it stands or change row by row; nothing is edited before that.
- **Phase 7 — dated snapshots are bannered, never rewritten.** A banner is prepended; nothing beneath
  it changes. Rewriting a dated prompt or self-review to match a later position falsifies the record
  the customer's review responds to, and every quotation in that review then points at a sentence
  that no longer exists.
- **Every phase that writes into another BRD is guarded.** A transcription correction
  into a parent's figures file, defect resolutions into a parent's log, sweep dispositions into a
  dependent's register, and stale-reference corrections into a sibling slice's artifacts are all
  cross-BRD writes, and each runs `require-on-main` against the
  target first — offering no switch of the specs checkout, which holds this run's own writes by then, save at the parent's defect log, which is gated before anything is written and settled before any answer is confirmed (above) — a write into a dependent BRD, under a `BRD-` folder other than this run's, also
  checks, once per such folder, that the branch the specs checkout stands on is not one the default
  branch has moved past there, and that check stopping counts as the gate stopping. Either one stopping — including on the artifact being on no branch the commands cut — or the target already holding uncommitted changes when the run first comes to write into it, none of them the run's own, means **record,
  never write**, naming the intended change and the branch/PR state — for that check, the branch the specs checkout stands on and the paths under that folder the default branch changed since it was cut, or that the clone cannot tell, and never a command to move the checkout while the run goes on — save the parent's defect log,
  which the run settles before confirming any answer and waits on rather than record (above).
  Recording never stops the run: letting
  a dependent's open pull request block the prerequisite's own customer loop would let any downstream
  BRD stall the BRD its own positions rest on.
- **Phase 10 — a folder it may not name.** Where a dependent's or a sibling slice's folder is named
  outside the folder-name class ([*The two sweeps*](#the-two-sweeps) gives it), the run stops with
  `BRD_RECONCILE_DEPENDENT_NAME` before the propagation sweep writes anything, and names the folder by
  its position in a listing. What the run froze stays: rename the folder or move it out, then re-run on
  the same review, which finishes the pass.
- **Phase 10 — the sweep gate.** Every position the propagation sweep reaches takes
  `inherited-unchanged`, `reverted`, `reopened` or `withdrawn` (`BRD_RECONCILE_UNSWEPT`), and an `inherited-unchanged` row is
  written too: an item checked and found unaffected and an item never reached are different facts.
  Two of the four are withheld where the format cannot carry them; the item takes one of the others,
  and where the withheld one is what it would have taken, it is also named for a human: `reopened` on an assumption, whose status vocabulary admits only `open`, `superseded` and
  `withdrawn`, so writing it would drop the assumption out of the *open* set the next package puts
  to the customer, and on any decision that is not `decided`, since `reopened` follows `decided`;
  and `reverted` where the record no longer says what the earlier position was — a re-decision
  overwrote those fields, and only the reasoning appended to `argumentation` survives it — or where
  the restored evidence fires the will-change rule and the restored position carries none of its
  resolutions. An item whose record is `superseded` or `withdrawn` is not presented at all: its row
  is written `inherited-unchanged`, and it is named for a human where this run's change would have
  moved it. An item reached through `applied_from` is not presented: the rule that a decision never
  stands on a basis that is gone disposes it — `reopened` where it is decided, `inherited-unchanged`
  where it is already reopened or terminal, and `inherited-unchanged` and named for a human where it
  is held `open`. A resumed run skips what an earlier pass disposed **and wrote**, and re-sweeps in full every
  dependent that pass could only record — otherwise merging that dependent's pull request, which is
  exactly what unblocks the sweep, would never let it land.

A run that stops — on a refusal under *What it needs*, a gate above, or a *Cancel* or an abort that ends the run — still writes the session-cost entry and ends with the terminal commit of the specs repository and its `Specs repo:` line, with no session maintenance, feedback or resume pointer. That commit holds only the session's own bookkeeping: what the run wrote after the returned review's handoff stays in the folder uncommitted. A stop at the run's start where `python3` cannot run the specs-repository script writes nothing. Cancelling either handoff is not a stop: the run goes on. A stop during the walk keeps the answers given and prints where they lie ([*Stopping and resuming*](#stopping-and-resuming)). Where `SPECS_PATH` is unset or misplaced, the cost entry stays in the run's printed output and nothing is committed.

## Stopping and resuming

**A walk that is cut off goes on where it stopped.** A session can end in the middle of the confirmations: you type `cancel`, the conversation is compacted, a container restarts. So the run keeps its working state in a **run folder**, which it opens just before it reads the review: the review as its reader read it, and each answer as you give it, screen by screen. Run the command again on the same review, on the same machine, and it says how many answers it holds and offers to go on after them. At most the screen you were on is asked again. A run cut off while it was freezing is the exception: a question about something that a record it had already written names too is put again, and the run says which record. Choose *Start over* to answer every question afresh; it deletes the kept answers.

**Nothing is frozen until every decision has its answer**, whether you gave them in one session or in three. Once they are frozen the folder is removed: from there the pass in `reconciliation-<date>.md` is what a re-run goes on from. It holds what was frozen, and beside it every answer that froze nothing, such as a refusal, with your reason. So a run cut off between the freeze and its end asks none of them again. The one exception is a review read as free text, where a second reading can quote a passage otherwise.

**A kept answer is used again only where the question would read exactly the same**, and where every record it names — a ledger row, a requirement defect, a decision, the question as it was put — still reads as it did when you answered. Where one has changed, that question is asked again, with what has changed, and so is a later one whose text gave your earlier answer, if that answer changes.

**Your kept answers are never deleted without your word**, save by the 30 days below. A folder keeps one walk for a slice, and that walk is good for one review as it was read. So the run says what differs and asks, start the walk over or stop and keep it (`BRD_RECONCILE_WALK_WAITING`), where the folder holds another review's walk; where the review's file has changed, by its content; where the package's self-review, the inventory or the customer's document has changed, or you picked another package; or where you give `--free-text` for a review that was read by its sections. The stop says how to go on with the kept walk, where that is still possible. A walk read with `--free-text` goes on as it was read, with the flag or without.

**Right before the freeze the run reads your records once more.** Where something an answer rests on has changed while you were answering, it freezes nothing yet, says what changed, and puts those questions again.

**Two runs at once on one review.** The second one finds the first one's walk and says that another session may still be running it. Resume it there, and the first stops at its next step with `BRD_RECONCILE_RUN_TAKEN_OVER`, before it freezes anything — or, where it was already freezing, once that is written. Where another run has frozen the review's answers since this one began, this one freezes nothing and stops with `BRD_RECONCILE_FROZEN_MEANWHILE`; run it again once the other has ended, and it goes on from what that one froze. This holds for one machine and one checkout. A run elsewhere is not seen, and its records meet yours where the second pull request merges; nor is an edit made in the moments between that last look and the freeze.

**Who sees the answers, and where the customer's words lie.** The folder is on your machine alone, unless you keep it in a directory that machines share, outside every repository, readable by you only, and nothing in it is ever committed. A colleague, or you on another machine, starts the walk from its first question. While it stands, it holds text of the customer's that did not lie there before: the review's rows, quoted in the questions, and the entries of your records beside them. A walk nobody takes up again is removed 30 days after its last write, by the next run of any command that keeps such a folder; delete the folder the stop names to remove it sooner. Claude Code keeps its own record of the session, the questions shown in it included, as for any run. Where it lives, and how to keep it across a container restart, is on `workflows-core`'s own environment page. Where no folder can be made, the run prints one `NOTE:` line and goes on without one, and a walk cut short then starts again from its first question.

The contract walk keeps no answers: typed `cancel`, or cut off, it starts again.

## The two sweeps

**Propagation.** Three sets are swept, and only the first is a scan: every BRD whose `brd-link.md`
declares `depends-on:` carrying this key — a slice, in practice, since every command that writes
the field refuses a root, though the scan searches every level for a hand-edited one; **every BRD
this ledger delegates to**, looked up from its own `covered-by` rows; **and every sibling slice
under the same parent whose register holds a decision applied from one of this slice's that this
run reopened, superseded or re-decided** — found among the parent's slices by their `brd-link.md`
naming that parent, and by the decision's `applied_from` field naming this slice's key, never by a
folder's name. A sibling need not declare `depends-on:` to rest on this slice's decision, since
[`/brd-interview`](brd-interview.md) applies answers from its siblings' registers and records that
link in `applied_from` alone. The second exists because a
child is carved with `parent:` and `claims:` and no `depends-on:` naming the BRD it was carved from
— so the scan alone could not reach it, and a customer withdrawing a
requirement this BRD had delegated would have left the owning BRD still grounding, interviewing and
packaging an obligation that was gone. A row whose disposition this run moved puts its owning BRD in
the set on that account alone, whether or not anything there cites a changed id. Decisions and assumptions carrying `conditional_on` are the **first** target and are
swept whether or not they cite a changed id — that is what the field is for, and the order is
load-bearing: the `conditional_on` pass is the complete one, found mechanically by a field, and
running the incomplete textual pass first makes the complete one an afterthought. **Then the
`applied_from` pass**, by a field too: every decision of a swept register applied from one of this
slice's that this run reopened, superseded or re-decided — and every decision of that register
applied from those, in turn — is reopened where it reads `decided`, in its own slice's register, so
that slice's next
[`/brd-interview`](brd-interview.md) puts it again; and a `reopened` or `withdrawn` write any pass
makes reaches the decisions of that register applied from the one it moves the same way. A decision
of yet another register applied from one this sweep moves is left to that register's next
interview, which reads the basis as it then stands. Last come
the decisions and assumptions whose text names a changed id. Every slice numbers its own decisions
from 1, so a bare `[CD#3]` in another slice's register is that slice's own and never matches: only
one written with this slice's key does, there and in the sweep below. Requirement and defect ids are
the parent's, and match in every slice under it, bare, or with the parent's key or that of any slice under it. The
one bare decision id that does match is in the `prerequisite` of a grounding finding, which always
names another BRD's decision: where that finding's BRD declares this slice in `depends-on:`, it is
named for you, since the id does not say whose decision it is. A dependent whose
own register is in flight — off the default branch, or holding changes nobody committed — is **recorded, never written**, so nothing overwrites somebody else's open
pull request or lands their uncommitted work, and no downstream BRD can stall the prerequisite's customer loop. Every id a sweep
write names carries the key of the BRD whose numbering it is, always in prose as `<BRD-KEY> [CD#n]`
— never the `<BRD-KEY>/[CD#n]` shape of a declared field such as `conditional_on`, since no sweep
write names the changed id in one: a `reverted` write restores that field to the value the record
already held, in the field's own shape — because the dependent's register numbers its own records,
and a bare id there names one of them or none. Each write says where the id goes: a `reverted`,
`reopened` or `withdrawn` record takes it — a reopened record's cause included — in a closing
paragraph appended to its `argumentation`, opening `Reverted`, `Reopened` or `Withdrawn` and the
date, beneath everything that field already holds and, on a customer decision, beneath the
customer's quoted reason and never inside it; an `inherited-unchanged` item
is left unwritten, and its row, naming both records, is in this run's reconciliation record.

**Stale cross-references.** Rooted at the **parent's** folder, so a sibling slice is reached. Two
searches: the changed ids, matched whitespace-tolerantly because an identifier is routinely broken
across a line wrap — this one also run over the dependents the propagation sweep found outside the
parent, slices whose `depends-on:` names this one, where it only reads and never corrects; and prose asserting a now-superseded position with no id in it at all. The second
cannot be reduced to a pattern, and it is the one that matters — **updating a register while a value
document still states the old position is the characteristic failure of this step**, and the
contradiction is invisible from the register, which is the only place anybody looks.

A hit is corrected only where it is **prose** that nothing else owns. Inside a coverage ledger's
`disposition`, an inventory row's `id`/`text`/`source_anchor`, **any field of a register record bar
its `argumentation`** — the one field of a record an `updated` may reach, being the route's own
prose — any entry of the code-defect log, any line of the figures file, any line of an effort
proposal or its brief (a slice's or the umbrella's, archived revisions included), or any line of the
customer's own captured files, it becomes `needs-a-human` instead: each of those is fixed by a rule
the sweep does not own — allocation belongs to [`/brd-split`](brd-split.md)'s walk, an inventory row
mirrors an immutable source, a decision moves only through this command's own freeze, the four sweep
dispositions or the reopening causes — and its `consumed_by` through the stamp
[`/create-prd`](create-prd.md), [`/update-prd`](update-prd.md), [`/create-ard`](create-ard.md) or
[`/specify`](specify.md) writes on a record it drew on — every code-defect disposition is the
operator's, a transcription records what the customer's image shows, which no decision changes, a proposal moves only by a revision —
re-running [`/prd-proposal`](prd-proposal.md) or [`/brd-proposal`](brd-proposal.md), which archives
the prior and classifies each change as a correction or a re-estimate, is the fix the reconciliation
record names — and the customer's document and every file captured with it are never touched at all.
The scope is every markdown file under the parent that its listing reads, which is exactly why the
carve-out has to be written down. That listing builds no command from a name: a name the family
writes must be in the folder-name class (letters, digits and combining marks of any script and
`. _ @ + -`, first a letter, a digit or `_`, no `..`), and a customer's captured file — under
`brd/source/` or `brd/source-external/`, or in a dated bundle or `customer-sent-` folder — is read
under any name that holds no control character and no bidirectional control — one that reorders
how text shows — with tools that build no command from
it. Any other entry, a symbolic link, and a folder that cannot be listed are not read: each is
named by its position in a listing of the folder holding it, or by its path, in the report and in
the record's *what still needs a human*, for a person to read; and a listing that cannot finish says
so rather than passing for the whole tree. The record writes every hit as one line,
`- **Hit:** <path> › <entry> — <what was found> — <outcome>`, the entry being the `[CDF#n]` a hit in a code-defect log landed in, the `[CDF#n]`, or the finding, that the customer's review disputes, and `none` elsewhere; so the next [`/brd-interview`](brd-interview.md)
run on the slice owning that log — a slice under the parent, or one under another parent that
names this slice in its `depends-on:` — puts the entry's disposition to the operator again until a
round record answers the flag, whatever reconciliations follow this one, and the hit does not live
only in a report.

## What it does not do

- **No documentation grounding, and no `--no-docs` flag.** `/brd-intake` and `/prd-ground` already
  ground this BRD against the shipped product documentation when `$DOCS_PATH` resolves. The whole
  content of this run is what the **customer** said; a documentation page is a claim about behaviour
  written by the delivery organisation, so consulting one here could only produce a sentence
  contradicting the one party whose authority the run is recording. There is nothing to switch off,
  so no flag exists to switch it.
- **It writes no finding.** A finding is not evidence until independently re-derived by a different agent, and this command re-derives nothing. So a code or design finding the customer disputes, like a code defect they dispute, is flagged with their words on a `- **Hit:**` line of the record, and the next [`/brd-interview`](brd-interview.md) round puts it to you. Run [`/prd-ground`](prd-ground.md) before that round where you can: it derives the finding again without reading the challenge, so the round shows you their words beside the newer finding.
- **It never supersedes a `will-change` finding.** One whose prerequisite decision this run froze is
  named with `/prd-ground <DEPENDENT-KEY> --rebaseline` as the fix, the dependent BRD whose grounding
  holds the finding; a supersession written here would have nothing on the other
  side of it.
- **It never allocates.** It may move a ledger row to `deferred-to`, `rejected` or `superseded-by`
  on a customer decision that reads `decided` — a withdrawn requirement is `rejected`, citing the
  defect-log entry resolved `withdrawn`, or, where no entry was written so, the `[CD#n]` that
  withdrew it; where two of the run's decisions would move one row, a withdrawal wins, and any other
  disagreement writes nothing and is named for a person — and it puts a row it rejected on a
  withdrawal it recorded back to the value the row held before, once no answer that withdrawal
  rested on still stands — but `covered-here`, save the one such a put-back restores,
  and `covered-by` stay `/brd-split`'s walk — a customer decision is not a statement about which BRD
  in the delivery organisation owns the work — and no row of its ledger ever returns to
  `unallocated`. So a row the customer asks to be built after it was rejected, deferred or superseded is not this command's to move, nor [`/brd-split`](brd-split.md)'s, which on the slice walks only `unallocated` rows. It is recorded with the customer's words, and the next [`/brd-interview`](brd-interview.md) round asks you: build it, or still not. A
  row still `unallocated` is named for `/brd-split` — an interviewed slice never holds one, but a
  `--sent` review of a slice never interviewed can.
- **It never writes into another BRD's ledger, and it never mints a `[BR#n]`.** A requirement the
  customer calls missing is taken in as a `[CD#n]`, which reaches the PRD at once but is never checked
  against the code and is counted by nothing that counts rows, and which each later package shows them for
  their word; or you turn it down, and the next package tells them why; or it is recorded as needing a human,
  naming the one route that gives it a row — a revised source document from the customer, intaken over
  the root BRD with [`/brd-intake`](brd-intake.md), which returns every row of the root's ledger to
  `unallocated`.
- **It never edits `brd/source/`.** The customer's document stays immutable; an amendment is a `[CD#n]`, and its text stays in
  the slice's returned review it came from, which the defect's `customer-amended <SLICE-KEY> <date>`
  resolution names where one is written — not where the same review withdrew the requirement, when
  the amendment is named for a person instead.
- **It never banners inside `bundle-<date>/`.** That directory is the permanent record of exactly
  what was sent and its whole value is that it is byte-identical to the customer's copy. An
  overturned bundle document is named in the reconciliation record instead.

## Example

Reconcile the review that came back for a synthetic customer BRD's slice, from wherever the
attachment was saved:

```
/product-workflows:brd-reconcile ACME-001-01 "@~/Downloads/ACME-001-01 Customer Review 20260422.md"
```

The `@<review-file>` token is **quoted**, because the command parses its arguments positionally and
a returned review routinely arrives under a name with spaces in it — the same reason
[`/brd-package`](brd-package.md)'s customer-facing note tells reviewers to quote the filename they
send back. Unquoted, `Customer`, `Review` and `20260422.md` are three further positional tokens and
the path the run resolves is not the file the customer sent.

The run takes the review's date from its own section 1, and from the name only where section 1 states
none. This name would serve: `ACME-001-01` was **packaged** on 15 April and the review came back
finished on the 22nd. Had it still carried the packaging date, with no date in section 1 either, the
run would have asked.

The run gates on the package being merged — the ordinary path, where a review answering a
hand-authored package takes `--sent` instead — copies the file to `customer-review-20260422.md` and
offers to commit it, dispatches `customer-review-reader`, surfaces every schema anomaly before
anything is confirmed, walks each candidate against its verbatim quotation, freezes the confirmed
answers as `[CD#n]` and closes their `[C]` questions, applies the review's required changes, banners
the dated prompt and self-review the answers overturned, writes `customer-amended ACME-001-01 20260422`
and `withdrawn` rows to the defect log, moves the ledger rows the decisions settled, sweeps `ACME-001-02`
and every other dependent starting with its `conditional_on` positions, sweeps every artifact under
`ACME-001` — this slice's parent — for the changed ids and for prose still asserting the old
position, and writes `reconciliation-<date>.md`.

Phase 14 then hands the route over. Nothing this run left behind reopened a decision, held a `[C]`
for the customer, left a finding in dispute, left a dependent only recorded, or left any other *no* of the customer's unsettled — so
the slice can advance — this slice's ledger leaves no row `unallocated` and at least one
`covered-here`, and the slice holds no `prd.md` yet, so all three exits are offered off the same key:

```
/product-workflows:create-prd ACME-001-01
/product-workflows:create-ard ACME-001-01
/product-workflows:specify ACME-001-01
```

Had this ledger left a row `unallocated`, or left none `covered-here`, all three lines would be
dropped, the run would say which test failed and end without a question, since a choice list never
holds *Stop here* alone. Had the slice held a `prd.md` written and not yet on the default branch,
all three would be dropped too, and the run would print that file's landing in their place and end
without a question. Had it held one already on the default branch, 
`/product-workflows:update-prd ACME-001-01` would stand first, recommended, in place of the first line, *once the pull request
above is merged*: that run reads the decisions and the ledger as the default branch holds them,
so typed before the merge it names the branch the review waits on and asks whether to go on without it; going on takes in nothing of the review. Had the run instead reopened a
decision or left a question held for the customer,
the slice could not advance, and Phase 14 would offer the re-entry the trigger names — another
`/brd-interview` round where every round is closed, or the resume of an open one that is not held
only for the customer, a re-package, or a `/prd-ground --rebaseline` pass — never the three above. Whatever else it offers, a record its propagation sweep reopened in a
dependent BRD is named beside the list with `/brd-interview` on that dependent's key.

## What it offers next

Phase 14 presents one of two lists, decided by what this run left behind, and runs nothing itself. No option but the update of a PRD that is already there is recommended, and an option whose condition does not hold is dropped rather than annotated. An offer marked *after the merge* says what has to reach the specs repo's default branch first, worded for how this run's handoff ended.

- **Nothing left to re-enter for** → where no claimed ledger row is still `unallocated`, at least one is `covered-here`, and the slice's `prd.md`, if one is written, is on the default branch, wherever the specs tree is a git repository, [`/create-prd <SLICE-KEY>`](create-prd.md), [`/create-ard <SLICE-KEY>`](create-ard.md) and [`/specify <SLICE-KEY>`](specify.md), or [`/update-spec <SLICE-KEY>`](update-spec.md) where the slice has a merged specification — each after the merge, `/create-prd` only where the slice holds no `prd.md`: beside one already on the default branch, or in the folder of a specs tree that is no git repository, the run offers [`/update-prd <SLICE-KEY>`](update-prd.md) first in its place, recommended: it takes into the PRD what was decided since it was written, while `/create-prd` would open on its existing-PRD question. Where a `prd.md` is written and not on the default branch of a specs tree that is a git repository, none of the three is offered: the run prints that file's landing, says why each was dropped, and puts no question — save on a draft a stopped `/create-prd` left, which is not to be landed: the run names `/create-prd <SLICE-KEY>`, which starts it again. Where either ledger test fails, none of the three is offered either: the run says which test failed, and, where `claims:` names rows, none of them `covered-here` and none `unallocated`, what each resolved to and that no command applies, and puts no question — and, where the slice claims no row, names [`/brd-split <PARENT-KEY>`](brd-split.md), the run that keeps or removes it, saying which form applies by the parent's ledger, which it leaves to you to check. Where the slice's `coverage-ledger.md` is absent or unreadable while its `brd-link.md` claims rows, none of the three is offered either, and the run reports the ledger's path and names [`/prd-ground <SLICE-KEY>`](prd-ground.md) in prose — never as an option, since it stops on that slice by design — as the run that tells a carve interrupted before the ledger was written from a file lost or damaged after it, and names the repair. The ledger tests read the slice's `coverage-ledger.md` as this run leaves it, since this run's handoff carries it to the default branch, and its `brd-link.md` as the default branch holds it, the copy the three commands read: where the folder holds a `brd-link.md` the default branch does not, none of the three is offered and the run names that file's landing, and where your working copy of it differs and a test fails, the run adds a line saying to land the run whose work it holds before running what it names. Reconciling another BRD or slice is named in the prose list.
- **A decision that reads `reopened`, a question held for the customer or an answer sent back, a code or design finding disputed and not answered, a dependent only recorded, a round left open on a question [`/brd-package`](brd-package.md) would refuse — a delivery-team question whose wait on the customer is over among them — or, in contract mode, an answer recorded from a contract document while [`/brd-package`](brd-package.md) has something to send** → only the re-entries those triggers fire, the last of them a package, so the customer sees the answers recorded from their documents before the PRD is written: another [`/brd-interview`](brd-interview.md) round, after the merge, for a reopened decision, a disputed finding or the question a round still holds open — with a plain [`/prd-ground <BRD-KEY>`](prd-ground.md) named before it where the round it resumes holds a question that needs grounding, and with `--round <N>` where more than one round is open, naming which of them it works — a bare run passes over a round below it that holds only questions waiting on the customer, as one a question this run held again reopens does, but may first work a round owed a requirement-defect question, which this command does not read; [`/brd-package`](brd-package.md) again, after the merge; `/prd-ground <BRD-KEY> --rebaseline`, after the merge; or this command again on the same review, after the merge and once each dependent's register is on the default branch.
- **A customer's "no" that is not settled** → the three are held back too, and the run names each with what settles it:
  - a code defect their review disputes, or another flagged one no round has answered → another [`/brd-interview`](brd-interview.md) round;
  - a code or design finding their review disputes → [`/prd-ground <BRD-KEY>`](prd-ground.md) first, with `--rebaseline` where the repository has moved since, which derives the finding again without reading their words, then another [`/brd-interview`](brd-interview.md) round, which puts their words to you: it stands, or they are right. The round does not wait for the grounding run;
  - a row on a requirement or on a decision of yours that you sent back → the customer's written reply, taken in with `/brd-reconcile <BRD-KEY> @<reply> --free-text`, and, where this review was reconciled with `--sent`, the `--sent` paths the run prints with it; a reply that only takes the row back leaves nothing to take in, so run this command on the same review again and reject the row there;
  - a requirement they call missing that you recorded for a person → this command again on the same review, to take it in or turn it down;
  - a `not-approved` verdict or a blocker → the customer, in a written reply that says they approve, or in the review of another package; the run prints their words on what would clear it;
  - a requirement they want built that your ledger does not build → another [`/brd-interview`](brd-interview.md) round, which asks you: build it, or still not, and why. Still not, the next [`/brd-package`](brd-package.md) gives the customer your reason and asks for their word. Only their agreement ends the hold — `confirmed` in their review's section 4, or a written reply — and their silence does not. Once two packages have given your reason and they still have not agreed, the run prints the command to go on without them: the PRD then names the requirement, their word and your answer, and builds nothing of it. To build it after all, re-open the round that said no, with `/brd-interview <BRD-KEY> --round <N>`. A row the run was to move and could not write holds the three back too: set it by hand to what the run names, and land it;
  - a decision of yours they rejected and you have decided again since → another package, which shows them the new decision and asks. Their word on it settles it. Where you gave them all they asked, one package that shows it is enough, whether or not they answer: the package judges that, and says under the decision what it does not give them, if anything. Where they have refused it more than once and nothing else is open, the run also says that [`/create-prd`](create-prd.md), or [`/update-prd`](update-prd.md) where the slice has its PRD, typed by hand, goes on: the PRD names the disagreement by both ids and settles it for neither side. Where that and a requirement you still will not build are all that is open, one line says so for both.

  A challenge to the derivation matrix has no finding to flag: once `/prd-ground` has derived the matrix again, run this command on the same review, and it asks whether that run upheld it.

  Of these, only the round, the package and the grounding run are choices in the list; where nothing is left to choose, the run puts no question. After a flag is answered or a ledger row set, run this command again on the same review to be offered the three. A run over another review reads only what is on file, so it names each earlier record that still holds such a point, and [`/create-prd`](create-prd.md) typed by hand is never stopped.
- **Beside the list, wherever more than one round is open** → `/brd-interview <BRD-KEY> --round <N>` for each open round holding a question [`/brd-package`](brd-package.md) would refuse — deferred, needing grounding or untagged, save a delivery-team question deferred only on questions held for the customer — ahead of the package, and each round open only by questions held for the customer named as travelling in the next package. The final report repeats those lines.
- **Beside either list, once this run's handoff is merged** → this command on a sibling slice, or on a dependent slice, whose withdrawal this run's answers or its sweep moved and no other answer of that slice still holds, one only that slice's own run can read again counting as not holding it — or on a dependent slice whose recorded supersession the sweep left with no other standing answer — in the form that slice's own last reconciliation takes — `@<its review>` or `--contract @<its contract-answer record>` — since only that slice's own run puts the withdrawal back or names the row.
- **Beside either list** → `/brd-interview <DEPENDENT-KEY>`, after the merge, for each dependent BRD whose decision the propagation sweep reopened — a sibling slice whose decision followed one of this slice's among them; and, where this run froze a `[CD#n]` or turned down a requirement you had taken in, [`/prd-proposal <SLICE-KEY>`](prd-proposal.md), which prices the slice once its `prd.md` is on the default branch, and, where it holds one already, once `/update-prd <SLICE-KEY>` has taken this review's decisions into it — save on a slice holding no `prd.md` that fails its ledger tests or whose ledger cannot be read, where no proposal is named, since `/create-prd` would stop there.

The detail follows.

This is where the BRD-to-PRD route **hands over** for a slice the customer reviewed — a slice needing no review hands over from [`/brd-interview`](brd-interview.md) — not where it ends. A reconciled BRD — decisions
frozen, dependents swept, every artifact under the parent checked — is the state the PRD pipeline
was waiting for, and Phase 14 offers all three of the route's entry points into the PRD pipeline against the same
`<SLICE-KEY>` — **on a slice, on a run that left nothing to re-enter for**, and each under the
precondition the offered command actually enforces:

| Handover | Offered when | Why |
|---|---|---|
| [`/create-prd <SLICE-KEY>`](create-prd.md) (PM) | **On a slice**, where the slice's ledger tests pass and it holds no `prd.md` | Its Phase 0 raises those refusals; beside a `prd.md`, landed or not, it would open on its existing-PRD question — beside a landed one the run offers `/update-prd` instead |
| [`/create-ard <SLICE-KEY>`](create-ard.md) (PA, optional) | **On a slice**, where the slice's ledger tests pass and its `prd.md`, if one is written, is on the default branch, wherever the specs tree is a git repository | Its own Phase 0 applies the same two tests, and its PRD gate stops on a `prd.md` never handed off; a slice that passes and holds none goes on |
| [`/specify <SLICE-KEY>`](specify.md) (PE) | **On a slice**, on the same two conditions as `/create-ard` | The same reasons, read out of its own Phase 0 rather than assumed symmetric with `/create-ard`'s |

**A root BRD never reaches this phase.** `/brd-reconcile` refuses one at its own Phase 0, with
`BRD_RECONCILE_ROOT_LEVEL`, naming the slices it is carved into, or, where it has none,
`/brd-split <BRD-KEY> "<how to cut it>"` as the way to carve one first. `prd.md`, `ard.md` and `specification.md` are authored in the `PRD-` slice folders
under a BRD, one of each per slice, and every one of the three also refuses a `BRD-` folder in its
own Phase 0 (`CREATE_PRD_BRD_NOT_SLICED`, `CREATE_ARD_BRD_NOT_SLICED`, `SPECIFY_BRD_NOT_SLICED`) —
so by the time Phase 14 makes this offer, the level question has already been settled twice over,
once by this command's own Phase 0 and once by each command it offers.

Both of the slice's ledger tests are read over the slice's **own claimed ledger rows** — narrowed by
`brd-link.md`'s `claims:` — and
off the ledger **file**, never off a `ledger:` line, whose `unallocated` term is a resolved count
that also holds rows a child has not walked yet. Where either test fails all three options are **dropped from
the choice list** rather than annotated, and the text says which one failed: a row still `unallocated` is
walked to a terminal disposition by [`/brd-split`](brd-split.md), while a slice whose `claims:` names rows, none of them `covered-here` and none `unallocated`, holds no requirement of its own at all — no PRD, ARD or specification is authored for it, and the text says what each claimed row resolved to and that no command applies. A slice whose `claims:` names no row has an empty gate set, whatever the state of its `coverage-ledger.md`, and is a standing empty child: the run names [`/brd-split <PARENT-KEY>`](brd-split.md), which keeps or removes it, and says which form applies — with a slicing instruction where the parent's ledger still holds an `unallocated` row, bare where it holds none — without reading that ledger itself, and names no re-cut form. Where `coverage-ledger.md` is absent, or present and unreadable, while `brd-link.md` claims rows — reachable on a `--sent` run, since this command gates no ledger of its own — neither test can be read: all three are dropped, and the run reports the path, as missing or as unreadable with the read error, since a ledger that cannot be read is not an empty gate set, and names [`/prd-ground <SLICE-KEY>`](prd-ground.md) in prose, never as an option, as the run whose stop on that slice names the repair. With all three dropped, *Stop here* is all a choice list would hold, so the run puts no question: it prints the reasons and ends. Where the tests pass and the slice's `prd.md` is written and not on the default branch of a specs tree that is a git repository, all three are dropped as well and the run prints that file's landing — its path and state, and the commands that land it — in their place: `/create-ard` and `/specify` would stop on that file, and `/create-prd` would open on its existing-PRD question (on a draft a stopped run left, it starts again), recommending a refresh, beside a line telling you to land it. For such a draft no landing is printed, and `/create-prd` alone is named. Again no question is put. Where the tests pass and the slice's `prd.md` is already on the default branch — or in its folder, on a specs tree that is no git repository — only `/create-prd` is dropped, for the same reason, and the run offers `/update-prd <SLICE-KEY>` in its place, first and recommended, beside `/create-ard` and `/specify`.

Each takes **one** address: a second one is refused (`CREATE_ARD_ONE_ADDRESS` / `SPECIFY_ONE_ADDRESS`), on every route,
so neither `/create-ard` nor `/specify` is ever offered with an Epic beside it. The three are **alternatives,
not a sequence** — neither `/create-ard` nor `/specify` waits on an unauthored PRD, though either stops on a `prd.md` written and never handed off — on an unmerged branch, or in the slice and on no branch this plugin hands off — a state this command reads before it offers any of the three, dropping all three there — and **all three carry a merge
clause** — a note of what must reach the default branch first, worded for how this run's handoff ended — because each runs `require-on-main` on the slice's `decisions.md`
before it reads the register, and the register is one of the files this command hands off: until that
merge each stops where the default branch holds no register yet, and otherwise asks whether to go on
without this review, naming the branch it waits on. The
clause names that wait and no other — `/create-prd`'s gate on `idea.md` and the other two's on
`prd.md` target files this command does not write. No option in either of
Phase 14's choice lists but the update of a PRD that is already there carries `(Recommended)`: which of the others is right depends entirely on what the reconciliation left behind.
An option whose condition this run did not meet is **dropped** from the choice list rather than annotated,
so every option an operator sees is one that applies.

The same phase also offers the route's **re-entries** — another [`/brd-interview`](brd-interview.md) round where a decision reads `reopened`, a flagged code defect or finding is unanswered, or a requirement they want has no answer from you yet, and every round is closed, or where the round still
open holds a deferred or untagged question for the resume to work, after a grounding pass where it
holds one that needs grounding; a reopened decision behind a round held open only for the customer
is named as waiting behind the re-package, since `/brd-interview` puts its question only in a round
it opens — [`/brd-package`](brd-package.md) where questions remain for
the customer, [`/prd-ground --rebaseline`](prd-ground.md) where a code or design finding is disputed,
and a second `/brd-reconcile` pass on this same review once a dependent recorded-not-written has its
own register on the default branch — or, where the check of the branch the specs checkout stood on stopped on that dependent's folder, once the branch the second pass starts on holds what the default branch changed there: the default branch merged into it — the clone deepened first (`git fetch --unshallow origin`) where, in a shallow clone, the check could not tell whether the default branch changed anything there, since git will not merge histories that share no commit — or that pass started from the default branch once this run's pull request is merged, the one way left in a complete clone whose branch shares no commit with the default branch, where git refuses both the deepening and the merge.

**Advancing and re-entering are two lists, and a run gets exactly one of them.** Phase 14 decides
whether the slice can advance from what the run left behind — anything the two points above name — and where
any of those is true the three BRD-route options are **dropped**, not annotated. That is a
refusal this phase can make and their own Phase 0s cannot — `/brd-interview` makes the same split for a slice that needs no customer review — unlike the level refusal and the slice's ledger tests above, which each of the three makes
for itself, and the wait for a landed `prd.md`, which `/create-ard`'s and `/specify`'s PRD gate makes: `/create-ard` on the BRD route and `/specify` on the BRD route run no gate
that catches a reopened decision — their gate on `decisions.md` tests which ref the register is on,
never what it holds — since routing an `open` or `reopened` record into their own
open-questions section is correct behaviour rather than a stop, so an operator sent there would get
an artifact built around a hole with nothing having refused it. Each re-entry option is likewise
conditioned on its own trigger and dropped otherwise, so the list an operator actually sees is
short and every option on it names something this run genuinely left.

## See also

- [The BRD-to-PRD route](../brd-workflow.md) — the route's own diagram and parameter table, and where this command sits on it.
- [Workflow overview](../workflow.md) — the whole plugin on one diagram, the BRD route beside the idea route.
- [Roles and phases](../roles-and-phases.md) — what the `pm` role owns and hands off.
- [Model routing](../reference/model-routing.md) — the classification rules this command applies.
- [References](../reference/references.md) — the plugin's own formats this command applies: the customer review schema (the twelve sections the returned review carries, and the one-new-file rule that makes section 12 the only channel for a change to a package document), the decision register format (the `[CD#n]` record, the mandatory `argumentation`, the causes that may reopen a decision, `conditional_on`, and the will-change rule the freeze applies to a `[CD#n]`), interview tagging (the `[C]` tag and the round vocabulary whose terminal disposition *answered by the customer* this command writes), the coverage ledger format (the dispositions, and the roll-up behind the ledger line every run ends with), the BRD format (the four defect resolutions, all of which this command writes — `customer-amended <SLICE-KEY> <date>`, `withdrawn`, and `resolved-by: <SLICE-KEY>/[CD#n]` for a defect whose question the customer answered, the first and the last qualified by the slice's key because each slice keeps its own reviews and numbers its own decisions, and `open` only back over a `withdrawn` it puts back — and the slice's one-hop inheritance of its parent's defect log) and bundle packaging (why the committed bundle is the permanent record, and therefore why nothing inside it is bannered).
- The `document-lineage` reference (shipped in `workflows-core`, listed on its References page) — the lineage record the register carries, and the upstream
  check run on the grounding files.
- The `run-folder` reference (shipped in `workflows-core`, listed on its References page) — the run folder this command keeps while you confirm a review's decisions.
- [Agents](../reference/agents.md) — `customer-review-reader`'s and `impl-maintenance`'s full
  contracts.
- [Session cost](../reference/session-cost.md), [Session feedback](../reference/session-feedback.md),
  and [Resume and checkpoints](../reference/resume-and-checkpoints.md) — the terminal bookkeeping a finished run emits, of which a stopped one writes the cost entry alone, and one stopped at its start where `python3` cannot run the specs-repository script, nothing.
