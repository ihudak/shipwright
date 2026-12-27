# Effort-proposal format (embedded authority)

**Core references.** A citation of the form `workflows-core:<name>` names a shared reference in the `workflows-core` plugin. Load it with `Skill(skill: "workflows-core:reference", args: "<name>")` — never by path: `${CLAUDE_PLUGIN_ROOT}` resolves to this plugin, which does not carry it.

The canonical shape of the two artifacts `/prd-proposal` and `/brd-proposal` write: the section set
each carries, the two identifier namespaces they mint, the readiness tiers that cap confidence, the
confidence grades that fix the range, the closed set of evidence classes a cost driver may cite, the
rules a reviewer checks, in §14 what an umbrella run adds over a slice's own proposal, and in §15 the record of which version of each input a proposal priced. Design authority:
`docs/superpowers/specs/2026-09-08-proposal-commands-design.md` (removed from the tree 2026-09-23; `git show 62e791e8:docs/superpowers/specs/2026-09-08-proposal-commands-design.md` retrieves it).

**Written by `commands/prd-proposal.md` and `commands/brd-proposal.md`; reviewed against by
`agents/proposal-reviewer.md`.** The one command that reads **another folder's** proposal as a
proposal is `commands/brd-proposal.md`, which rolls each slice's into the umbrella; no command of
the build ladder opens one at all. The other targeted readers open only their own folder's:
`commands/prd-proposal.md` and `commands/brd-proposal.md` each open the canonical `proposal.md` a
prior run of theirs left there, or the copy before it that such a run archived and never handed off
(§2) — §8's stability anchor, read in Phase 4 by `/prd-proposal` and in Phase 6 by
`/brd-proposal`, and archived only in the `proposal.md`-authoring phase, **Phase 7 in `/prd-proposal`
and Phase 8 in `/brd-proposal`** (the two do not share the number: `/prd-proposal`'s Phase 8 authors the
*brief*), which is what lets §12's changelog name the cause of every figure that moved, and each first
reads that proposal's `priced-against` record, to say whether it is still current (§15.5),
`commands/prd-proposal.md` in Phase 0 and `commands/brd-proposal.md` in Phase 2, and to settle which copy
is the anchor (§2), in Phase 0 and in Phase 6 — and the reviewer
above opens the `proposal.md` it is handed and refuses without it. **That own-folder read is why an
umbrella's `proposal.md` is classed `advisory` rather than `unread`** in
`workflows-core:phase-handoff` §4.0: a later run of the command that wrote it is a reader like any
other. **One read is not a proposal read at all**: `commands/brd-reconcile.md`'s
stale-cross-reference sweep scans as prose every markdown file under a parent BRD that its listing
reads, a proposal among them, and never edits one it hits — the hit goes to *what still needs a human*, because a proposal
has its own revision model: re-running the command that wrote it archives the prior revision and
classifies each change it records as a correction or a re-estimate (§12).
**One read is of the record alone**: `commands/prd-proposal.md`'s next-step offer reads a sibling
slice's `priced-against` record (§15) — and nothing else of that sibling's proposal — to decide
whether to offer pricing it, and stops nothing.

## 1. What this format governs, and the two quantities it must never conflate

An effort proposal states **what human delivery time a requirement set will take, in hours** — by
work package, by role, as a range, with an argument for the number that resolves to records on the specs repository's default
branch.

**The family already measures a different quantity called "cost".** `workflows-core:cost-emission`
records **model spend in USD** for a run of a command. The two are unrelated, and no sentence in
either artifact, in either command, or in this file may let a reader take one for the other.

**Neither artifact carries money at all** — no rate, no currency symbol, no monetary total for human
hours, at any tier, under any flag. Rates are contractual and belong in a document this pipeline does
not produce, and a git-committed rate card is a disclosure waiting to happen.

**A proposal gates nothing on the build ladder.** `/create-ard`, `/specify`, `/epics`, `/design`,
`/implement` and `/ready` each resolve the same folder and neither know nor care whether it holds a
proposal: none requires one, reads one, or behaves differently because one exists, and no grade in
this file withholds permission to begin work. The one command that reads **another folder's**
proposal as a proposal is `/brd-proposal`, which gates on a slice's in order to roll it into the
umbrella — a second proposal rather than a phase of the build. **Every other such read is an
own-folder one, and §0 above is the census** (with the one prose-only scan and the one record-only read it names beside it): a
later run of either producing command, opening the `proposal.md` it left there as §8's stability
anchor (first reading its `priced-against` record: a slice's run in Phase 0, an umbrella's in Phases 2 and 6), and `agents/proposal-reviewer.md` inside the run that wrote it. Do not restate that census
here as "the one reader" — an unscoped form of this sentence stood on six surfaces against §0, and
this is the sentence it was copied from. A proposal is a document a vendor sends a customer; it is
not a phase and never a prerequisite for building anything.

## 2. The two artifacts, where they live, and how a revision is archived

| Artifact | Path | Rendered when |
|---|---|---|
| the proposal | `<folder>/proposal.md` | always |
| the rationale brief | `<folder>/proposal-brief.md` | tier ≥ 2 **and** `--no-brief` not given (§5) |

`<folder>` is the resolved folder itself — the `PRD-` slice for `/prd-proposal`, the `BRD-` container
for `/brd-proposal` — so the traceability section is relative links that resolve rather than names a
reader must go and find.

**Both artifacts open, under their frontmatter (§4), with a header block carrying the readiness tier
beside the date.** A reader is
never handed a number without being told what grade of evidence stands behind it.

**A revision archives its predecessor before overwriting it**, following the canonical-plus-archived
convention `commands/update-prd.md` Phase 3 already establishes: the prior `proposal.md` is copied to
`<folder>/revisions/<KEY>_proposal_<YYYYMMDD>.md` and the prior `proposal-brief.md` to
`<folder>/revisions/<KEY>_proposal-brief_<YYYYMMDD>.md`, and each stays where it is until the new one is
written over it. **Where that name is already taken by any file in `revisions/`**, whoever wrote it, the
archive takes the first name not taken of `<KEY>_proposal_<YYYYMMDD>-2.md`, `-3`, and so on (the brief
likewise), the suffix going before `.md`. The new canonical records `revision_of: revisions/<name>`, the
archived snapshot as actually written, suffix included. **A name counts as taken where `test -e` or
`test -L` succeeds on it**, and neither `revisions` nor the file archived is a symbolic link, which
both commands test before they ask anything and again at the copy (`workflows-core:read-only-repos`
§10, which needs no load).

**Where `revisions/` holds those very bytes already**, as after a run that was cut off, that file is the
archive, and no second one stands beside it. Once an archive is written, ask which files there hold the
same bytes, itself among them:

```bash
find '<folder>/revisions' -type f -name '*.md' -exec cmp -s '<the archive just written>' {} \; -print
```

Where that prints another, remove the one just written, and `revision_of:` names the other.

**Another version may wait on another branch**, and `branch-check` meets the run's own branch alone. So on
a git tree a run that goes on to write looks for one, whatever the folder holds: `/prd-proposal` before it
settles the predecessor, `/brd-proposal` before its walk. It asks `origin` and makes the two reads as
`commands/brd-proposal.md` Phase 3 does under *Then look for a newer version on a branch*, read there,
with this proposal's path in place of the slice's, on the branches of the run's own prefix, `prd/` or
`brd/`, save HEAD's branch, `origin`'s copy of it, and a branch whose copy is HEAD's own. For each branch where a version waits it prints the
line below, and says it again in the question's own text, where one is put on which copy the customer
has, and in the final report. Nothing stops for it.

`Another version of this proposal waits on <branch>, and this run does not go on from it. Where your customer has that one, or it is the one you want, stop this run, merge that branch, and run this command again. Where it was given up, close its pull request and delete the branch.`

**The predecessor is the copy the customer has**, and only that one is owed a changelog (§12): the
file on disk may be that copy, the draft of a run that was cut off (§4), or a hand edit. Both commands
settle which it is, by what `check` without `--working-copy` says of the folder's `proposal.md`
(§15.3), and ask only where it cannot be told:

- **`working_copy` reads `same`, or the folder holds no `proposal.md` and the default branch does**:
  the default branch's copy is the anchor, and nothing is asked.
- **`working_copy` reads anything else, the folder holding one**: that branch holds one version and
  this checkout another. Ask which the customer has:
  `choices: ["The one on the default branch", "The one in this checkout", "Neither — none of them was sent"]`
- **The result carries no `working_copy`, the folder holding one**: the default branch holds none.
  Ask the same:
  `choices: ["The one in this checkout", "None — it was never sent"]`
- **Neither holds one**: a first revision, and nothing is asked.

**The customer may have the copy an earlier run archived**, where that run was cut off or its proposal was
never sent. So where one of these two questions is put, and the folder's `proposal.md` names as
`revision_of:` a file in `revisions/` that the default branch does not hold, the question offers that
file too:
`choices: ["The one on the default branch", "The one in this checkout", "The one an earlier run archived — revisions/<name>", "Neither — none of them was sent"]`,
or, the default branch holding no proposal,
`choices: ["The one in this checkout", "The one an earlier run archived — revisions/<name>", "None — none of them was sent"]`.
The one `revision_of:` names is the only archive ever offered, never an older one beside it, so four
options are the most there are and none has to give way. `<name>` is the last part of that line, and
counts only where it has the form above and the file is there. The default branch holds the file where
the second of these prints, on any of its lines, the id the first prints; where that is the line of
`proposal.md`, the first option already stands for it:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" hash-object -- './<path>/revisions/<name>' 2>/dev/null
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" ls-tree "<commit>" -- './<path>/proposal.md' './<path>/revisions/' 2>/dev/null
```

`<path>` is the folder's, relative to `$SPECS_PATH`, and `<commit>` what `check` was given as `--ref`.
Where git could not make one of the two reads, the file is offered.

**On a specs tree that is no git repository** nothing says which copy was handed off. Where the folder's
`proposal.md` names as `revision_of:` a file `revisions/` holds, ask:
`choices: ["The one in this folder", "The one an earlier run archived — revisions/<name>", "None — none of them was sent"]`.
Else, where it is a draft:
`choices: ["The one in this folder", "None — it was never sent"]`.
Any other is the anchor, and nothing is asked.

The question's own text gives, for each copy, its `date`, the expected hours it states and, of a draft,
that its run ended before its review did, so that they can be told apart, and, where date and hours are
the same, the first sections in which the two differ, with what each says there. It says that this run
overwrites the file in the checkout, which is archived only where the answer names it; of a slice's
proposal it says, too, that a version counts as sent where a programme's proposal that was sent rolled
it up. A typed answer is one of these, or the question is put again.

**The copy the answer names is the anchor** (§8): its ids go on (§3), it is archived, and section 23
renders (§12). **One an earlier run archived is the anchor where it stands**: it is not archived again,
`revision_of:` names it, the handoff takes it along, and the file in the checkout is overwritten. On
*Neither* and on *None* there is no anchor: the run writes a first revision, archives no `proposal.md`
and overwrites the file. **What a person settled in a copy that is not the anchor is not lost with it,
and never taken over unasked**: a correction or a price in a slice's proposal (§8), a ruling on shared
work in an umbrella's (§14 rule 4), a suspected defect rejected in either (§7). `--redo` changes none of this: it frees the figures (§8).

**What earlier runs left in `revisions/` and this one does not hand off** the final report names, on a
git tree: each file this prints that is not among this run's archives. No later run hands it off either,
and a person may delete it.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" ls-files --others -- './<path>/revisions/' 2>/dev/null
```

**A brief goes with the proposal that has its `date` and its `revision_of:`.** So where the anchor is a
copy an earlier run archived, see whose the brief in the folder is. Where it is the later
`proposal.md`'s, it is overwritten, and the anchor's own, where it had one, stands in `revisions/`
already and is handed off as it stands. Else that run never came to the brief, and the one in the folder
is archived as any prior brief is.

**An archived revision keeps the `priced-against` record it ended with** (§15): archiving keeps the
bytes and re-renders nothing, so each revision still says which inputs it priced.

## 3. Two identifier namespaces, and deliberately only two

`[WP#n]` names a work package. `[ED#n]` names an estimate driver. Every hours figure, confidence
grade, schedule row, acceptance clause and scope lever attaches to a `[WP#n]`; every driver row to an
`[ED#n]`. Ids are contiguous, assigned once, and never renumbered within a revision chain. One
whose subject is gone is marked `Withdrawn` in place (§4.1) and still counts in the series. An
umbrella mints `[WP#n]` alone (§14).

**A re-estimate gate is a property of its `[WP#n]`, not a namespace of its own.** The family already
carries fifteen bracketed namespaces, and a sixteenth earning its keep is a higher bar than a
seventeenth being conceivable.

**Both stay in the bracketed form** (§11): they are the plugin's own identifiers, and nothing pastes a
work-package label into a tracker. A mnemonic label for a package is carried as the package's **title**,
never as its identifier.

## 4. `proposal.md` — the section set

`proposal.md` opens with frontmatter: `kind: proposal`, `key`, `title`, `date`,
`readiness_tier: <n> · <name>`, `engagement_model`, `revision_of`, `none` on a first revision, and
`draft: true`. `proposal-brief.md` opens with the same lines, its own `kind: proposal-brief`.

**`draft: true` stands in both until the review has ended**, by its verdict, or by a person's answer to one
that stayed `BLOCK`, so that a file left by a run that was cut off, or that stopped, says of itself that it is not finished. The run takes the line out of each once
its last review is settled and before it hands off (`commands/prd-proposal.md` Phase 10,
`commands/brd-proposal.md` Phase 11), and that is no edit after the verdict, and none the stamp follows:
the `check` the run makes after it reads the record. **A draft is never current** (§15.5). A person who
has read one and lets it stand takes the line out by hand.

The sections, in this order. Two sections are conditional and are marked; every other section renders at every
tier, and a section with nothing to say says so rather than being omitted.

| # | Section | Notes |
|---|---|---|
| 1 | Header block | who it is from and for (the profile's `vendor.name` and `client.name`), tier, date, `revision_of` where one exists, the engagement model from the profile |
| 2 | Scope | what is being estimated, in the customer's own terms |
| 3 | The naive baseline | §8 — mandatory at every tier, and printed before the drivers, its table as §4.1 fixes it |
| 4 | Cost drivers | the `[ED#n]` table, as §4.1 fixes it; at tier 1, in its place, an explicit statement that the drivers are **not known** — **and under the table, or under that statement, the bridge (§8)**; an umbrella's is one line for each slice, and no bridge (§14) |
| 5 | Work packages | the `[WP#n]` set — §7, each with its share of the naive baseline in hours (§8); the shares add up to it; an umbrella's own packages have none, and each says what it rests on (§14); and under them, where there is one, the line of each suspected defect that was looked at and has no work priced for it (§7) |
| 6 | Hours by package and role | the `[WP#n]` × role grid, carrying an **Expected**, a **Low** and a **High** total column per package plus a totals row and a totals column — the shape the arithmetic check reconciles in both directions, its table as §4.1 fixes it; and one sentence that the hours are <the vendor>'s own estimate, made package by package, with no fixed rate per requirement |
| 7 | Confidence and range | per package, with a stated reason (§6), its table as §4.1 fixes it |
| 8 | Re-estimate gates | one row per `[WP#n]` carrying one, with its trigger event; one, on a slice's proposal, for each requirement not priced that a gate will price (§8), naming the requirement — **and, at tier 1, the document-level row §5 fixes wherever §5's bullets write a gate at all**, in the same table, naming the document where a per-package row names its `[WP#n]`. Where §5 writes none, the section says why rather than leaving the tier-1 cap unexplained |
| 9 | Delivery approach | how the packages sequence into deliverable increments |
| 10 | Team composition | roles and counts, from the profile |
| 11 | Indicative schedule | with peak concurrency, never a sum of FTEs; its table as §4.1 fixes it, its weeks as §8 reaches them |
| 12 | Assumptions | |
| 13 | Dependencies | including everything §8's open-items sweep produced, and the work of others a package waits for (§8) |
| 14 | Risks | |
| 15 | What the range does **not** cover | §9 — a different list from section 20 |
| 16 | Engagement governance | shaped by `engagement_model` — cadence, reporting, who accepts on each side, and what each model makes of all three |
| 17 | Change control | shaped by `engagement_model` |
| 18 | Scope levers and priced options | shaped by `engagement_model` — the `[WP#n]`s that may be dropped, deferred or taken up, and what each does to the range. **This is the priced-options table §7's defect-package prohibition names**, and a defect-remediation package never renders in it |
| 19 | Acceptance | per package, which is why a package must be independently acceptable |
| 20 | Exclusions from scope | each live requirement this proposal does not price, with its reason (§8), among them, in §4.1's form; an umbrella's stand in section 21's statement (§14) |
| 21 | Traceability | opens with §11's key; every live requirement, a story standing for its criteria, → its `[WP#n]`, or section 20 where this proposal does not price it, in the forms §4.1 and §11 fix. **Every live `[SM#n]` and `[SMC#n]` in a slice's `prd.md` is traced** — to the `[WP#n]` that delivers or measures it, or to section 20 as an exclusion — so a success measure the customer wrote is never silently left unpriced; an umbrella traces its slices, and holds the coverage statement (§14) |
| 22 | Reconciliation to a prior estimate | **conditional** — renders only under `--baseline`; absent is not a gap and is never apologised for |
| 23 | Changelog | **conditional** — renders only on a revision; §12 |

**The profile's `footer_note` stands above the `priced-against` record**, below the last section that
renders. **After it comes that record (§15)** — on a slice's proposal and an umbrella's alike. It is
machine data in an HTML comment, not a section: it is counted against neither this set nor §10's, carries
no prose, and is never reviewed for content.

### 4.1 The tables a script adds up

`figures` (§15.3) reads the tables below and adds them up, so their form is fixed: the header row to the
letter, and one table of each in the document. Every other table is the run's own.

| Table | Section | Its columns |
|---|---|---|
| baseline | 3 | `Requirement`, `Face-value reading`, `Hours` |
| drivers | 4 | `Driver`, `What it is`, `Evidence`, `Packages and hours`, `Hours` — not at tier 1, where no driver is known |
| hours | 6 | `Package`, one column for each role of the profile, by its `id` in capitals, `Expected`, `Low`, `High` |
| grades | 7 | `Package`, `Confidence`, `Band`, `Range (hours)`, `Reason` |
| weeks | 11 | `Week`, `Packages`, the same role columns, `Hours` |

- Each table ends with a total row, whose first cell is `**Total**`. In it *Confidence*, *Band* and the
  drivers' *Packages and hours* stay empty. No empty line stands inside a table, and one stands under it.
- A figure is the digits 0 to 9, six at most before the point, written `5` and never `05` (`0` and `0.5`
  are right), with at most one decimal, no unit, no sign and no separator for thousands. Low and High
  always carry the decimal: `figures` prints a whole figure without it, so a Low, a High or an end of a
  range it prints as `30` is written `30.0`. A role with nothing in a package reads `0`.
- A row opens with its id: `[WP#n] <title>` in the hours table, `[WP#n]` in the grades, `[ED#n]` in the
  drivers.
- *Packages and hours* reads `[WP#2] 18, [WP#4] 4`. A band reads `−20 % / +40 %`, a range `30.4 – 53.2`,
  a role's cell of a week `20 (0.67 FTE)`. A role with no hours in a week reads `0` or `0 (0.00 FTE)`,
  and a week is its number alone. Every space in these forms is an ordinary one, the one before `%` too.
- A role's column is its `id` in capitals: letters, digits, spaces and `_ . & / + -`.
- A cell is written by `references/brd-format.md` §2.3's encoding: a literal `|` as `\|`, a line break as
  `<br>`, one space on each side.
- **A package that is gone stays, marked**: its row reads `[WP#n] Withdrawn` in the hours table, its
  other cells empty, and `Withdrawn` as its *Confidence* with the cause as its *Reason*. A driver that is
  gone reads `[ED#n] Withdrawn` with the cause under *What it is*. Neither is in any sum. At tier 1,
  where there is no such table, one sentence under section 4's statement names them, each with its words,
  `Withdrawn, since <the cause>: [ED#1] <its words>; [ED#2] <its words>; [ED#3] <its words>, withdrawn earlier since <its cause>`,
  and each later revision repeats
  it until there is a table again. They count in the series (§3), and there a driver whose subject is
  back takes its own number again.

**Sections 20 and 21 keep one form, since a programme's proposal reads there what became of each
requirement** (§14 rule 2). Their headings are `## 20. Exclusions from scope` and
`## 21. Traceability`. A row of section 21 that maps a requirement is one line of a table and holds the
story's id, `[US#n]`, and each `[WP#n]` that delivers it: no range of ids, and never the criteria
alone. A line of section 20 that leaves a story out whole opens, after its list's mark, with the id and
the story's title in the PRD, `[US#n] <its title>: <the reason>`, one line for each story. A line that
leaves out a part is written with the part's words first and the id after them. Any other line, also one
that opens with the id and goes on in other words, is read for what it says: it leaves out the part it
names, or, where it names none, the whole story.

**A total is the sum of the figures as printed.** Every figure is rounded once, halves up, to one decimal
(an FTE to two), and computed with `decimal`, never with binary floating point: 45 hours at −15 % is
38.25, printed 38.3. So three Low packages of 13, 29 and 15 hours print lows of 7.2, 16.0 and 8.3, and
their total is 31.5, not the 31.4 that 57 hours would give.

**A proposal written before these forms were fixed is read as it stands.** `figures` names under `unread`
each table it cannot read, with the line. No run rewrites such a file in place. Re-pricing the folder
writes the tables anew; where only the form is at fault, such as a total row not marked `**Total**` or a
frontmatter without `readiness_tier`, a person may put it right by hand and merge that edit instead: no
input moved, so its record stays current.

## 5. Readiness tiers, and the ceiling each puts on confidence

The tier is **graded, never gated**, and this section adds no refusal of its own. The only hard
refusal on readiness is the absence of the caller's own gated input, which that caller's
`require-on-main` already performs — `prd.md` for `/prd-proposal`, each included slice's
`proposal.md` for `/brd-proposal`.

| Tier | Reached when the resolved folder holds | What the tier changes |
|---|---|---|
| **1 · Indicative** | `prd.md` | the driver section states outright that the drivers are not known; standing banner in the header |
| **2 · Grounded** | \+ verified grounding, \+ a settled decision register | drivers carry evidence; **the floor for a document that goes to a customer** |
| **3 · Architected** | \+ `ard.md` | discovery becomes translation of an existing architecture rather than authoring one |
| **4 · Specified** | \+ `specification.md`, or one in every `EPIC-` folder whose `epic.md` the default branch holds, where there is such a folder | QA is sized from the authored test-case count, of the PRD's own specification where there is one, else summed over the Epics'; the definition of done is built from the acceptance criteria — live items only, a superseded or withdrawn one not counted (`references/specification-format.md` § Identifier conventions) |

**Both tier conditions reuse rules that already exist.** *Verified grounding* means every finding
carries a verifier outcome — `workflows-core:grounding-format`'s rule that a finding without an
outcome is not evidence. *A settled register* means **a `decisions.md` is present, `interview/`
holds at least one `round-<N>.md` record, and every round is settled** — the tests
`commands/brd-package.md` already applies, its `BRD_PACKAGE_NOT_INTERVIEWED` and
`BRD_PACKAGE_ROUNDS_NOT_LANDED` stops for the middle one, a torn write (`references/decision-register-format.md` §8) naming no round. **The presence half
and the round half are not redundant**: a folder holding no register has no round to settle, and
neither has a register `commands/create-prd.md` created holding only an open `[AS#n]` for a
customer-authority gap, before any interview — so a condition worded only as *every round is
settled* is vacuously true on both, and combined with grounding, which is reachable on either route,
it would grade a never-interviewed folder at tier 2 and unlock the brief this section's own floor
withholds. **The round is read off `interview/`, never off what the register lists**: a round whose
every question a verified finding settled leaves a register holding its header line alone
(`references/decision-register-format.md` §1), an ordinary interviewed state that grades tier 2.

**The tier caps confidence; it never sets it.** Range width is computed bottom-up from per-package
confidence (§6). The tier is a ceiling: evidence can only push a package lower.

**What the folder holds is what the specs repository's default branch holds of it** (§15.1): a
grounding file, a register, a round, an `ard.md` or a `specification.md`, the folder's own or an Epic's,
that only the working tree holds grades as absent, and one whose working copy differs is graded as the
default branch holds it — a proposal prices what landed. A folder whose tier inputs have not landed grades tier 1, and the run
says why rather than stopping.

**Both tables above are read over a `PRD-` folder.** A `BRD-` container holds no `prd.md`, `ard.md`
or `specification.md` of its own — those are authored in the slices under it — so an umbrella's tier
is not graded off this ladder at all: it is the minimum of its included slices' tiers (§14), and the
ceiling that minimum sets is then the ceiling in the second table.

| Tier | Highest grade any package may carry |
|---|---|
| **1 · Indicative** | **Low** |
| **2 · Grounded** | **Medium** |
| **3 · Architected** | **High** for a package an `[AD#n]` covers; **Medium** for one it does not |
| **4 · Specified** | **High** |

**At tier 1 the document carries at most one document-level re-estimate gate, and whether it carries
one at all is decided by what capped the folder** — never **§8's no-hours commitment**, attached per
package against a trigger nobody has scheduled. **The per-package re-estimate gates themselves still
render, and at this tier every package carries one**: the ceiling in the table above puts every
package at Low, where §6 makes a declared gate mandatory, and §4's section 8 is the single table
those rows and the document-level row share. What tier 1 forbids is the commitment, not the gate.
**A document-level gate is written only where the thing that would lift the cap has a producer on
this folder's own route**, and the two halves of tier 2 differ on exactly that:

- **Grounding is missing — whether or not the register is missing with it.** The gate's trigger is
  grounding the folder, and it has a producer on either route: `commands/prd-ground.md` runs on
  `route: idea` as readily as on a slice. **A folder missing both halves takes this bullet, not the one
  below** — a fresh idea-route folder holding nothing but `prd.md` is that case and the ordinary one —
  because grounding is the half a run on this folder's own route can actually supply, and the bullet
  below presupposes it in its own first words. Naming grounding unconditionally would instead write a
  trigger that has *already fired* into a proposal for a folder that command has run on, which is
  reachable on either route. To the customer it reads
  `We estimate again once the code behind these requirements has been checked.`
- **The folder is already ground and the register is the missing half.** On the BRD route the trigger is
  settling the register, produced by `commands/brd-interview.md` and `commands/brd-reconcile.md` on a
  slice, and reads `We estimate again once the open decisions are taken.` **On the idea route it has no
  producer at all, so no gate is written** — the document says in its own words that the decisions behind
  these requirements are not on record, so the estimate stays indicative. The idea-route limitation is
  **disclosed rather than mitigated** — the paragraph below says so of the cap itself, and a gate is a
  mitigation. Writing one here would be the worse of the two errors above: not a trigger that has already
  fired, but a customer-facing commitment to a re-estimate no run on this route can ever honour.

The grade stays Low because Low is honest. **What does not ride on it is a prohibition** (§8).

**The brief does not render below tier 2**, irrespective of the flag: its spine is the driver
argument, and below tier 2 that spine does not exist. A two-page pre-read explaining why a number is
large, written when the reasons are unknown, is the one artifact this format must not produce.

**An idea-route PRD caps at tier 1 today, and that is a truthful grade rather than a defect.** **The
cap rests on the register alone.** `commands/prd-ground.md` runs on `route: idea`, gating `prd.md`
rather than a ledger, so *verified grounding* is reachable from a folder `/idea` and `/create-prd`
built — it is the optional, ungated run that supplies that half of tier 2 on **either** route. What
no idea-route folder can reach is the other half: a `decisions.md` holds a decision only from
`commands/brd-interview.md`, which settles each round into it, and `commands/brd-reconcile.md`,
which freezes the customer's `[CD#n]`s into it and writes the dependent BRDs' registers in its
propagation sweep — **and both run only on a BRD slice**; every other write into one —
`commands/create-prd.md`'s `[AS#n]` for a customer-authority gap, which may create the file, and the
`consumed_by` stamps the build ladder puts on records it drew on — also happens only on a BRD slice,
so the cap holds for the same reason whichever writer is named. So an idea-route folder that has
been ground still grades tier 1, and it grades there because it holds no register — which is what
the run prints as the cap, rather than a claim that nothing was ground. **The limitation is
disclosed rather than mitigated**: the tier is printed, the brief is withheld, the driver section
says outright that the drivers are unknown, and no re-estimate gate is written for a trigger this
route does not produce. A code scan discovers capability; grounding asks whether a specific claim is
true of a specific commit, and only the second can carry a driver. A tier-1 proposal is still a real
document — scope, packages, team, schedule, a ranged number, every assumption and dependency. What
it does not carry is the argument for why the number is what it is.

## 6. Confidence grades, the default band, and what a deviation costs

| Confidence | Band about the expected figure |
|---|---|
| **High** | −15 % / +30 % |
| **Medium** | −20 % / +40 % |
| **Low** | −45 % / +80 %, and a declared re-estimate gate (§8) is **mandatory**, not optional |

**The band is the default the command computes, and any deviation from it — in either direction —
carries a stated reason in the confidence section.** Widening and narrowing are treated alike: an
earlier draft allowed free widening, and measured against the document this format is derived from it
failed three of that document's ten packages, all of them narrower than their grade's default on at
least one side. One of the three had been downgraded a grade between revisions and had kept the band
of the grade it left, which is drift no author notices and no reader can see.

**Severity, because a deviation is not one thing:**

- a deviation with **no stated reason** is a **recommendation**;
- a band **narrower, on either side by itself, than the default of the grade one step above** is a
  **BLOCKER** — a Medium package priced tighter than any High package claims precision its own grade
  denies, and no reason rescues that. No grade stands above High, so its own default is its floor, on
  each side: narrower is a **BLOCKER** there too, unless the reason says that the package is time-boxed,
  its hours fixed beforehand.

**Low and High are rendered to one decimal place of an hour.** `figures` (§15.3) compares the band a
package prints with its grade's default, side by side as printed, and its Low and High with that band,
worked out from the Expected figure as printed and rounded to the precision they are printed in. So a
proposal written before this precision rule, an anchor revision among them, may carry whole hours: on a
38 h package a −20 % edge of 30.4 h printed as 30 h agrees with its band.

**Confidence is stated per package with a reason, and the document says in as many words that the low and
high figures describe a credible range rather than best and worst cases.** No document gives one grade to
a whole slice or a whole proposal: `figures` prints the hours behind each grade.

## 7. Work packages

Requirements cluster by **delivery seam** — what can be built, tested and accepted independently. That
property is load-bearing: sections 9 and 19 of §4 both rest on it, and a package that cannot be
accepted on its own makes both of them false.

**Two packages are always present:** a discovery-and-design package first, and a test/UAT/release package
last — first and last in the order the document prints them, not by number. Where `EPIC-` folders exist
under the resolved folder they seed the clustering of the middle packages; where they do not, nothing is
missing and the document says nothing about it. Epics are never required. **On a revision the anchor's
packages stand** (§8): an Epic written since is matched to the packages that hold its requirements, and
seeds a new one only for what none of them holds.

**A defect-remediation package is created automatically, and it is never a scope lever.** Where the
folder holds an unrepaired code defect, its repair is its own `[WP#n]`. Asking a customer to authorise
deferring a defect the vendor's own work found returns that deferral carrying the customer's authority
on a question the vendor's policy has already answered.

**Three sources are swept and unioned**, because the obvious single source is necessary and nowhere
near sufficient — `code-defect-log.md` has one writer and it records only defects a decision turned on:

1. **`code-defect-log.md`** — every `[CDF#n]` whose disposition is `open`, `in-scope` or
   `conditional`, save one `references/decision-register-format.md` §8 calls a torn write, which
   no round recorded raising. Needs no confirmation: a standing `[CDF#n]` is a defect somebody already
   adjudicated.
2. **A verified grounding finding whose own text records a defect** rather than a capability, save one §8
   no longer takes as evidence because the team has said that it does not hold.
   **Operator confirmation required.**
3. **An `[SR#n]` self-review finding** in a `self-review-<YYYYMMDD>.md` of the folder, where one exists,
   naming a code defect and dispositioned `accepted-risk` or `escalated-to-customer`. **Operator confirmation required.**

**Both filters name the values they admit, because neither vocabulary has a value meaning
*resolved*.** `code-defect-log-format.md` §4 fixes five dispositions and states that there is **no
`fixed` disposition** — nothing on this route builds anything, so a repaired defect keeps whatever
disposition it had — and a filter reading *not recorded as resolved* would therefore admit all five.
The two source 1 excludes are excluded for opposite reasons: `withdrawn` means the intent basis was
wrong and there was never a defect, and `out-of-scope` means the repair is recorded and deliberately
not this engagement's work. Neither may be priced into a mandatory scope §7 then forbids the customer
from declining. A `conditional` entry **is** packaged, and its `blocked_on` is carried into §4 section
13 as a dependency: what the repair waits on is what a reader needs in order to schedule it, and
dropping the field would put a package in the document with no statement of what it turns on.

**Source 3's four values are `commands/brd-package.md`'s**, and the two it admits are the two under
which the defect the finding names is still standing. `rejected-with-reason` refused the finding
outright and never reached the customer; `fixed` records a correction made against the finding inside
the packaging run. **Where a `fixed` disposition corrected a bundle document rather than the code it
named, the code defect is still standing** — and it reaches this sweep through source 1 or source 2,
both of which read records of the code rather than records of the bundle.

Sources 2 and 3 need confirmation because neither is a defect *register*: a finding may already be
repaired, may not be the vendor's to repair, or may be no defect at all. A confirmed defect from any
source is identical downstream — same package, same exclusion from the lever table.

**A candidate the operator rejects keeps one line in section 5**, under the packages, one for each:

`- Looked at, with no work of its own priced for it: [CG#n], <what it is about>, <its place>.`

`[CG#n]` stands for the finding's own id, and `<its place>` is the `file:line`, or the screen, it
records. The customer reads the line and *Reject* gives no reason, so it holds true whichever of the
three was meant. `<what it is about>` names the behaviour as a subject and never states it — `what the
export writes for an empty list`, not `the export writes an empty file` — since code repaired since then
no longer does what the finding says. It never says or hints that something is wrong there, whose fault
or whose work it is, that it was or will be repaired, or why no work is priced.

**A re-run takes the line over from the anchor (§2) and does not ask again**, while the finding stands
under the same id at the same place and reads as it did: the file that holds it is the version the
anchor's record names (§15.2), or its entry there is, word for word, its `consumed_by` aside, the one in that version, which
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" cat-file blob '<id>' 2>/dev/null`
prints. Where the entry differs, or that version cannot be read, the run asks again, and so it does
about each under `--redo`. The line of a finding that is gone, or that is no candidate any more, goes
with it. One confirmed at a later run is a package like any other, and its hours are a re-estimate
(§12), since the line said what that revision priced and no more. One the anchor priced and the operator
rejects now takes the line too, and its package is marked `Withdrawn` (§4.1), its cause `<the vendor> no
longer proposes this work`; the question names that package.

**A defect-remediation package never renders into the scope-lever table or the priced-options table.**
Where it cannot fit the delivery window, that is disclosed as a schedule fact, not tendered as an
option.

## 8. The estimate

**The naive baseline is computed and printed first**, at every tier: what the requirement would cost if
read at face value, with no correctness, completeness or enforcement obligation. It is the anchor that
makes the real number legible — without it the driver table has no subject. A live requirement this
proposal does not price has no row there, never one of 0 hours: section 20 names it with the reason, and
section 8 the gate that will price it, where one will.

**Two grounds alone leave a live requirement unpriced.** Something not yet decided, or not yet
described, settles whether or how it is built — an open question, a missing description, the interface
of a third party; **or the work is not the vendor's**, since by the PRD's own words or a decision on
record the customer or a third party does it. Section 20 names that thing, or who does the work and
where that is recorded; section 13 names the work too where a package waits for it. That a requirement
is small, unclear in size or new to the team is no ground: it has a package of its own, graded Low, or a
place in another, which is then graded Low as a whole.

**Every driver cites evidence from a closed set of three classes**, each resolving to something an
independent reader can open on the specs repository's default branch (§15.1):

1. a **verified grounding finding** — `[CG#n]` or `[DG#n]`, carrying a verifier outcome other than
   `unprovable`: without one `workflows-core:grounding-format` says that it is not evidence, and
   `unprovable` marks one the second check could not settle; cited with the `file:line` the finding
   itself records. **One that a `decided` `[VD#n]` says does not hold** — the team took the customer's
   challenge of it (`references/decision-register-format.md` §1) — is no evidence either, nor is the
   one that replaced it while it reads the same;
2. a **frozen decision** — `[VD#n]` or `[CD#n]` in the register, for the driver class that is *scope
   the customer added after the baseline*. **A decision is attributed to the side that made it,
   wherever either artifact names one**: a `[VD#n]` is the delivery team's, a `[CD#n]` the
   customer's (`references/decision-register-format.md`), and a sentence crediting the other side
   misstates who carries it;
3. a **confirmed code defect** — `[CDF#n]`, or a §7-confirmed finding from either other source. One from
   a self-review is cited by its `[SR#n]` and the code's own `file:line`, never by that file's name:
   `references/bundle-packaging.md` §1.1 keeps the file from the customer.

**A driver citing nothing from that set does not render at all**, save as a row marked `Withdrawn`
(§4.1), which claims nothing. The value of the rule is that it is mechanically checkable rather than a
matter of authorial care.

**The narrowing is per-driver, not global: a driver making a claim about the code cites class 1**,
because a decision cannot evidence a statement about a repository. Restricting the whole set to
grounding was the first draft of this rule and it was wrong — in the source engagement a driver worth
roughly a tenth of the estimate cited four decisions and no code, and was the single row the customer
was most likely to recognise as theirs.

**A package's Expected hours are three parts**: its requirements at face value, which is its share of the
naive baseline; what each driver adds to it, which the driver table says; and the rest, said in words.
The rest is discovery and design, and what of test, UAT and release no baseline line and no driver
accounts for; in any other package it is nothing, or says what it is, and at tier 1, where no driver is
known, it reads *its reasons are not known*. The hours are the run's own estimate on the profile's
productivity basis: no rate per requirement stands behind them. **Section 4 prints the bridge under the
drivers**: the baseline, the drivers' total, the rest with what it is, and the Expected total. The three
add up to it.

**The operator may correct a package's hours where they are shown, once in a run and before either
document is written** (`commands/prd-proposal.md` Phase 6). A corrected figure is not the run's own, so
the bridge names it on a line of its own, added to the three:
`Adjusted by <the vendor>: [WP#n] <+ or − hours> — <the reason>`, the role named after the hours,
`+6 (<the role's title>)`, where they were put on one. The package's Low and High follow from its band.
**What carries forward is the difference that line states**: a re-run, under `--redo` too, adds it to the
run's own hours of the package, whether those moved or not, until the operator takes it back. It goes
with a package that is withdrawn. One that stands only in a copy that is not the anchor is never
added unasked: the run puts it to the operator.

**The operator may have a requirement left out on the first ground priced all the same**, at the same
question. Its hours are a figure the vendor set, so a line of the bridge carries them whole:
`Adjusted by <the vendor>: [WP#n] +<hours> for <the requirement's id and words> — <the reason>`. It has no
row in the baseline. It leaves section 20, section 21 maps it to that `[WP#n]`, the package is graded
Low, and the package's gate names what is still open. The line is carried while that is open. **Once it
is settled the run prices the requirement itself and the line goes**, never one on top of the other, and
the changelog names what was settled as the cause. Taken back, or settled as the work of somebody else,
the requirement stands in section 20 again, without the line; withdrawn, it takes its line with it;
superseded while still open, it hands its line to the one in its place. In a package of its own a
correction of the package changes that line, and no second one stands beside it.

**QA effort is sized from the authored test-case count at tier 4 and from a stated ratio below it, and
the document says which of the two it used** — a ratio silently replaced by a count is a change of basis
a reader is entitled to see.

**The weeks follow from the hours.** In one week a role gives `count` × `share` ×
`calendar.hours_per_week` hours, `count` and `share` being 1 where the profile names none, save that a
role marked `part_time` states its `share`. A package lasts as long as its slowest role: that role's
hours in it ÷ what the role gives in a week. No week asks more of a role than it gives. The people in a
week are, for each role with hours in it, those hours ÷ (`share` × `calendar.hours_per_week`), rounded
up; **peak concurrency** is the largest such sum of any week. An FTE in the week table is the role's
hours that week ÷ `calendar.hours_per_week`. A figure over several weeks is an average, and is called
one.

**A package graded Low carries a declared re-estimate gate naming its trigger event** — a profiling
result, an arriving decision, a load measurement. A wide range with a dated gate is an honest artifact;
a narrow range over unprofiled work is not.

**The no-hours commitment belongs to a gate, not to a grade.** An earlier draft attached *"no
implementation hours inside this package are incurred before the gate"* to the Low grade itself, which
composed with §5's tier-1 ceiling to make the ordinary output of this format a document forbidding any
work from starting. **The commitment is a property the operator attaches to a particular declared
gate**, where delivery genuinely should not begin before a trigger fires. Declaring the gate is
mandatory at Low; making the commitment is not, and a gate without one is a re-estimate promise rather
than a stop.

**Open items become dependencies automatically.** Open assumption records, each customer question whose
last recorded state is *held for the customer*, and each `conditional` `[CDF#n]` with its `blocked_on`
render into section 13 and into the brief's *what is needed before week 1* list. Derived from those
records, never authored — so a question raised of the customer and not yet answered cannot vanish between
the review package and the proposal.

**The stability rule, which is what makes a re-run safe.** A re-run always re-derives its inputs, but
the prior revision is an **anchor**: a package's expected hours carry forward unchanged unless
something feeding them changed, and where a figure moves the changelog (§12) names the cause. A figure
that moved with no cited cause is a defect. `--redo` lifts this rule for one run, for when the prior
estimate is known to be wrong: every figure may move, the ids stay, and the changelog lists each that
did.

## 9. The range carries its own exclusions, and they are not the document's exclusions

Section 15 of §4 is a **short block stating what the low-to-high band does not cover** — a reversal of
a settled decision, a discovery that materially more of the system is live than the evidence records,
customer-side delay on a named dependency, a decision resolved in the direction that widens scope.

**This is a different list from section 20, exclusions from scope**, and conflating them is how a
reader concludes the high figure is a ceiling. It is not: it is the top of a band computed under stated
conditions, and this block is the conditions. They are two sections rather than one for that reason.

## 10. `proposal-brief.md` — the section set

The brief is a short pre-read, derived from the same resolved data set as the proposal and never
re-authored from it. **Its spine is the driver argument** — the naive baseline, why the number is not
that, and what the largest single share of the estimate is owed to.

**The spine is not the whole brief.** It also carries, in the customer's own terms and each derived
rather than written fresh. Its header names the vendor and the client as the proposal's does, an
umbrella's with §11's sentence on *slice* and *PRD*, and it ends with the same footer note:

| # | Section | Derived from |
|---|---|---|
| 1 | The driver argument | §8's bridge, every line of it — an umbrella's, the slices' lines of section 4 and the four rows of its table *Programme* — and the Expected total with its Low and High, called a credible range and no ceiling |
| 2 | Corrections this revision owes the customer | §12's correction rows |
| 3 | Reconciliation to their prior estimate | §4 section 22, where `--baseline` was given |
| 4 | Each requirement or item not priced, with its reason, and the gate that will price it where there is one | section 20 and §8's re-estimate gates; an umbrella's, each requirement section 21's statement counts as not priced, in a slice left out, not yet placed or not readable |
| 5 | What is needed before week 1 | §8's open-items sweep |
| 6 | Any requirement where the vendor's architecture and the customer's own text still contradict each other | the register and the grounding findings |

**Every figure the brief repeats matches the proposal**, and every item in its rows that the proposal
carries reaches the brief. A spine-only brief is a defect, not a shorter brief: the brief is the
document that gets read first.

## 11. Written for the customer: plain words, and the form an id is cited in

**A proposal is read by a customer who holds none of the plugin's records and gets no prompt that
explains them.** So neither artifact names a command, a plugin, one of its reference files, an
environment variable or a `§`, the `priced-against` record aside, and neither speaks of the plugin's own
steps in the plugin's words:

| Not | But |
|---|---|
| the register is settled; it leaves nothing open | every decision is taken; none is open |
| grounding, a grounding finding | we checked the requirement against the code; what we found there |
| the defect sweep; there is no code-defect log | we looked for defects in the code, and found … |
| round 1, question 26 | the question in its words |
| this folder's route; the tier-1 ceiling | what is missing, and what it does to the range |
| the operator, for whoever runs this command | <the vendor> |

An umbrella and its brief each say once, in the header block, after the sentence on the tier, what two
words mean:
`a slice is a part of the programme that is specified and priced by itself; its PRD is the document that states what it must do`.

The readiness tier stays by its name: the header says in one sentence what it means.

**An id stands with its words.** Where a requirement, a decision or a finding is first cited, its words
stand beside it; in a list of requirements every one has them. A link to a record is an extra: the
sentence is complete without it, since the customer may not hold the file. Section 21 opens with a key,
one line for each kind of id the two artifacts cite: `[BR#n]` a requirement of your document, as we
numbered it; `[US#n]` a story of what a user does, `[AC#n]` a test it must pass, and the other kinds of
the PRD and the specification as those name them; `[CG#n]` something we found in the code, and `[DG#n]`
in the designs, which was checked a second time, independently; `[VD#n]` a decision of ours; `[CD#n]` a
decision of yours; `[AS#n]` an assumption; `[DEF#n]` a defect we found in your document; `[CDF#n]` a
defect in the code; `[SR#n]` a point our own
review raised; `[AD#n]` an architecture decision; `[WP#n]` a work package; `[ED#n]` a reason for its
hours.

**A requirement is cited in the form its source carries it.** The ids of a PRD, an ARD, a specification
or a coverage ledger are the plugin's, in brackets. Where the customer's own document numbers the
requirement, its number stands beside ours, as that document writes it. **A conversion in either
direction is the defect** the reviewer looks for. `[WP#n]` and `[ED#n]` stay bracketed (§3).

**The two artifacts sit outside `workflows-core:pre-lint`'s *Auto-link collision* check**, which is
scoped to PRD, ARD, threat-model and Epic files: that check protects documents pasted into a tracker, and
these go to a customer. Everything else `pre-lint` performs — its universal checks, identifier integrity,
required-section presence — does run.

## 12. The changelog section, and the classification that is its whole value

Rendered on a revision only. One row per moved figure or changed section, save where a class below
gathers them, each with a direction and a pointer to the section that now carries it, generated by
diffing against the anchor, under `--redo` too.

**Each row is classified, and the classification is computed rather than written:**

- a change that **withdraws or contradicts a statement the previous revision made to the customer** is
  a **correction**, save one the customer decided;
- a figure that moved is a **re-estimate**, and so is **a change the customer decided**, such as a
  requirement they withdrew after it was priced: its cause is that decision, in their words, since what the
  previous revision said was right when it said it;
- **what the rules of this format alone changed**, the inputs being the same — a total that had been
  added wrong, a tier they no longer give, with the grades and ranges under it and, at tier 1, its
  drivers, a band they no longer allow, with its range, or a driver withdrawn because its evidence was
  never settled — is a **correction**: the previous revision told the customer otherwise;
- **a Low or a High that only rounds otherwise**, its package keeping its Expected hours, its grade and
  its band, and a total that moves by such alone, or because it was rounded from the exact sum and not
  added from the figures as printed, are one row together: a re-estimate whose cause is *rounding*,
  giving each figure before and after and saying that no hours changed;
- **a *Looked at* line (§7) that is new or gone**, no figure with it: all of them are one row, after the
  figures, and neither of the two;
- **a change of form or of wording alone**, no figure and no statement with it, is one row at the end,
  `The tables were brought into a fixed form and some sentences reworded; no figure and no statement changed by it.`,
  and neither of the two.

**Corrections are listed first, are stated in the customer's own terms, and are never folded into a net
total.** A revision that quietly nets a withdrawn claim against a re-estimate is precisely the artifact
this rule exists to prevent.

## 13. The risk this format cannot remove, stated to the operator who sends the document

**A plausible number with a defensible-looking argument is more dangerous than an obviously rough one.**
The tier in the header, the mandatory naive baseline, the citation rule that prevents a driver rendering
without evidence, and per-package confidence are the mitigations. The residual risk is real, and the
person sending the document is the one carrying it.

**Two limits of the checks, stated rather than left to be discovered.** Shared work between slices
is found by reading their proposals side by side, so work that no proposal names is not found, and
the umbrella overstates. And a productivity basis captured once and never revisited silently
mis-scales every later proposal, which is why the profile is shown back for confirmation on every
run rather than read silently.

## 14. The umbrella — what `/brd-proposal` adds over a slice's own proposal

Everything above governs both artifacts at both altitudes, save where this section says otherwise:
`commands/brd-proposal.md` renders §4's same twenty-three-row section set, at programme altitude, by
six rules.

**Rule 1 — a slice's line is read, never worked out.** `figures` (§15.3) reads it from that slice's
landed `proposal.md`: its hours by role, Expected, Low and High, its hours by grade, its tier. The
umbrella computes none of them again, and restates neither the slice's drivers nor its packages, save
the rows rules 3 and 4 quote. A proposal `figures` cannot read, or in which a figure disagrees, is
priced again by `/prd-proposal`, never mended here. A line whose slice's inputs have moved since it was
priced carries a note under the table naming them, in §11's words. Where the slice no longer builds a
requirement as it was priced — the customer has withdrawn it since, it was deferred, replaced or given
to another slice, the container's ledger no longer gives it to this one, or the slice's PRD has dropped
it or put a new story in its place — the note names it and says that its hours are still in the line,
whether or not anything else of the slice has moved. Where the container has no ledger that can be
read, the slice's own ledger and PRD decide this alone. **It names a story by itself too**: one the
slice's proposal prices (rule 2) that was live in the PRD it priced, and that the slice's PRD has
withdrawn, replaced or dropped since, where its requirement still counts as priced through another
story, or the story carries none. The note gives the story by id and words, and what replaced it where
something did, and says the same of its hours. A criterion that changed under a story that stands takes
no such note: the one that names the PRD as moved covers it. Where the slice's ledger, its PRD, its
proposal or the PRD that proposal priced cannot be read, or where a requirement has gone so and the PRD
that was priced has no `Traces to:` line, a note says of that slice, once, that this could not be told.
What the umbrella adds around the lines is its own: aggregated roles, one team, one schedule, the
dependencies between slices, and the coverage statement.

**Rule 2 — coverage follows each requirement into its slice.** Each row of the container's own
`coverage-ledger.md` is counted once, by `coverage` (§15.3), which finds rule 1's notes too; what no
script can tell it names, and leaves to the run. A row `covered-by: <KEY>` is read on in that slice's
`coverage-ledger.md`, as the same commit holds it (`references/coverage-ledger-format.md` §6.2 reads
the working tree; a proposal prices what landed), and the slice's word comes first:

| The slice's row | Count |
|---|---|
| `rejected`, in any slice | withdrawn or rejected |
| `deferred-to`, in any slice | deferred |
| `covered-here`, in an included slice whose PRD holds it and whose proposal prices it | priced |
| `covered-here`, in an included slice whose PRD holds it and whose proposal does not price it | not priced |
| `covered-here`, in an included slice whose PRD leaves it out | not yet placed |
| `covered-here`, in an excluded slice | in a slice left out |
| `unallocated`, in any slice | not yet placed |
| `superseded-by` | none: its replacement is counted by its own row |
| `covered-by`, any other word, no row for the requirement, no ledger, no such slice, or two of that key | not readable; nothing is followed a second hop (§6.1 there) |

A row of the container's own that reads `deferred-to` its own key, or `rejected`, is counted as such;
`unallocated` or `covered-here` is not yet placed; `superseded-by` is in no count; any other word,
`deferred-to` another key among them, is not readable.

- **A slice's PRD holds a row** where a live story's `Traces to:` line carries its `[BR#n]`, or an open
  question, its box not ticked, names it: a line `- [ ] …` under `## Assumptions & open questions` that
  names the id (`workflows-core:prd-format`). The ids such a line names stand at its end, or directly
  before `, not in this PRD:` or `, left to`, and these two count there alone; the ` — ` before them
  joins no two ids. A question with no id there, as an older PRD may have it, is read, and names the
  requirement it asks about. A line that reads `not in this PRD` is no such question, and the statement
  gives its reason. Where a story carries the row and such a line leaves a part of it out, the
  statement names that part under the row. Where an open question names a row that a story carries, the
  statement gives the question under the row too, save a line that reads `left to` a later document. A
  story is live where no line of its own under its `### [US#n]:` heading opens `**Withdrawn:**` or
  `**Superseded by:**`; a mark at the end of a criterion's line is the criterion's. A `Traces to:` line
  behind a list's mark or in bold is one all the same. A PRD with no `Traces to:` line was written
  before a run checked this: its rows count as priced, and the statement says of that slice that
  *priced* means *taken on by it*.
- **A slice's proposal prices a row** where section 21 of its landed `proposal.md` maps a live story
  that carries the row in its PRD to a `[WP#n]` (§4.1). Where it maps none of them the row is not
  priced, for the reason section 20 gives; where section 20 names none of them either, as a proposal
  written before §8 asked for it may leave it, the reason reads
  `its slice's proposal gives no hours for it`; where the PRD that proposal priced (rule 1) carries the
  row in a story it maps, the reason reads `its wording has changed since its slice was priced`; and
  where that PRD cannot be read,
  `this estimate gives no hours for it as it is worded now; whether hours for an earlier wording are still in it could not be checked`.
  Where it maps some of them alone, or section 20 leaves out a criterion or another part of one it
  maps, the row is priced and the statement names that part under it. A row that only an open question
  names is not priced, and its reason is the question, also where a `not in this PRD` line leaves a
  part of it out, which the statement then names under it. In a PRD with no `Traces to:` line nothing
  says which story carries a row, and this test is not made. A range, two ids of one kind joined by a
  hyphen or a dash, with or without spaces, in a `Traces to:` line as well, names each id in it; a
  criterion names the story the PRD holds it under, which is the one its label line names,
  `**For [US#n] — …**`, or `**[US#n] …**` in an older PRD; and a package that is marked `Withdrawn`,
  has 0 hours or stands in no row of the hours table prices nothing. A story that section 21 maps and
  section 20 names whole, by its id and title (§4.1), is not priced; a line there in another form that
  names the story and no part of it names it whole; and in a proposal written before §4.1 fixed the
  form a line of section 21, in a list or a table and under whatever heading, maps what it gives a
  `[WP#n]`, the story or the requirement itself.

**The statement** opens `<N> requirements, and <M> more replaced by another`, then gives the seven
counts in this order, each printed though it is zero: priced; not priced; withdrawn or rejected;
deferred; in a slice left out; not yet placed; not readable. They add up to N. Then:
`The count is of your document as we last took it in. A requirement you added in a review is in none of these counts: the proposal of its slice, where there is one, says whether it is priced.`
Then each requirement replaced by another, on a line of its own,
`[BR#n] <its words>: replaced by [BR#m] <its words>`, and every one outside the first count, under its
own, with its id, its words, which are the container's ledger's `text`, and its reason, in these words,
or as the last two rows say:

| The row | The reason |
|---|---|
| `rejected: <KEY>/[CD#n]` | `you withdrew it, by your decision [CD#n] on <the slice's title>` |
| `rejected: [DEF#n]` | `withdrawn or rejected over a defect we raised on it, [DEF#n]` |
| `deferred-to` | `put off; nothing in this programme builds it` |
| `covered-here`, in a slice left out | `<the slice's title> is left out` |
| `unallocated`, or the container's `covered-here` | `it is not decided yet which part builds it` |
| not readable | `our own records on it do not agree yet` |
| the slice's PRD leaves it out | the reason of its `not in this PRD` line; where no line names it, `its slice's PRD does not hold it` |
| not priced | as this rule gives it above |

Only the first of these is always the customer's own doing (`references/coverage-ledger-format.md` §3),
so no other says `you`. The first two say themselves what the decision or the defect did, so the id has
its words there (§11). A slice's title is its `prd.md`'s `title:`, among the copies the run landed
(§15.3); where they hold no `prd.md` of it, its folder's name after the key, each dash read as a space.

**It names each slice left out**, whether or not a requirement is counted there, and what that slice
needs before it can be taken in. One that is priced, its proposal not merged yet, is called priced, and
waits for the release of its proposal. Where the container holds no landed ledger, the document claims no count,
never one made up from the slices' own ledgers, and says so.

**Rule 3 — the umbrella prices only work that no slice holds**, in packages printed in this order:
running the programme; the discovery and design across the slices; joining them; testing them
together, with one release across them. The second and the last are §7's two fixed packages here.
Each package has its own `[WP#n]` in the umbrella's own series, its own grade, and a line in section
5 saying what it rests on, such as `three included slices, two of them dependent`. **Each slice's
own discovery, test and release hours stay in its line**, and section 6 says so: `Each slice's line
holds that slice's own discovery, test and release, as if it were delivered alone.` So with one
included slice there is nothing to design across, to join or to release together: such a package
holds 0 hours and says so. The umbrella mints no `[ED#n]`: its packages rest on the shape of the
programme. Section 3 is the sum of the slices' baselines, stated as summed. Section 4 is one line
for each slice: its baseline, its drivers' total and its largest driver as `<SLICE-KEY>/[ED#n]`, or
`not known` for a tier-1 slice; and under the table one sentence for each slice that has a largest
driver says what it is, in the words of *What it is* in that slice's proposal.

The defect sweep is not repeated: each confirmed defect of a slice is inside that slice's line, so
the umbrella sweeps only what the container itself holds and reports what it found there. One it
confirms takes a `[WP#n]` whose basis is that record, printed before the last package, and one the
operator rejects keeps §7's line under the umbrella's own packages.

**Rule 4 — shared work is found by reading, and the operator decides.** The run sets the slices'
packages and drivers side by side and proposes each piece of work that two or more of them seem to
build, at the smallest row that names it: one driver's hours in one package, else a package. The two
fixed packages of a slice are never proposed as packages; a driver's hours inside one are proposed
like any other. Slices that hold the same work are one group, and so are two that priced one
requirement (rule 1). Counted once, all but the largest row of the group come off; partly the same,
the hours the operator gives come off its smallest row, and are at most that row's. **No row gives
up more than it holds**: where two groups together would take more off one package, or off one
driver's part of it, than its hours, the operator says which ruling stands, and the other group
takes nothing off that package. What comes off is one line for each package it comes from, with Low,
High and the roles in that package's own proportion (`figures --deduct`), and never an edit to a
slice's figures.

**Section 6 lists every group the operator ruled on**, kept or taken off, in a table
`Shared work | Rows | Ruling`, each row quoted as `<SLICE-KEY>/[WP#n]` or `<SLICE-KEY>/[ED#n]`, with its
words and its hours, the ruling written `Separate pieces`, `One piece: <hours> off <SLICE-KEY>/[WP#n]`,
or
`Partly the same: <hours> off <SLICE-KEY>/[WP#n] — <the reason>`, with one `<hours> off …` for each
line, joined by `, `, and `Gives way to <the other piece of work>` in place of what takes nothing
off for that reason. A re-run takes a ruling from the anchor's list where the group it finds holds the
same rows, each of a slice it includes and each still reading so, and one that gives way only where the
ruling it names is taken too; under `--redo` it takes none. It asks about the others, naming the earlier
ruling, and about each group on which a copy that is not the anchor (§2) rules and the anchor does not,
or rules otherwise, naming that ruling and the date of its copy; and it names in the changelog each group
the anchor did not list. **The document says**
that work which
no slice's proposal names cannot be found this way (section 15).

**Rule 5 — the total is the slices' lines, plus rule 3, less rule 4**, added up by
`figures --umbrella`, which with `--slices` also holds each line, each baseline and each deduction
to the slice's own proposal. It reads five tables in §4.1's manner, beside section 7's grades of the
umbrella's own packages. The roles are one set of columns in all of them, the profile's, then any a
line still carries:

| Table | Section | Its columns |
|---|---|---|
| slices | 6 | `Slice`, the roles, `Expected`, `Low`, `High`, `Hours by grade`, `Tier` |
| own packages | 6 | §4.1's hours table |
| deductions | 6 | `Deduction`, `From`, the roles, `Expected`, `Low`, `High` — left out where nothing comes off |
| programme | 6 | `Programme`, the roles, `Expected`, `Low`, `High`; the rows `Slices`, `Own packages`, `Less shared work`, `**Total**` |
| baselines | 4 | `Slice`, `Baseline`, `Drivers`, `Largest driver` |

- A *Slice* cell opens with the slice's key, never its folder's name.
- *Hours by grade* reads `High 45, Medium 75`: a grade with no package is left out, and one whose
  packages come to 0 hours reads `0`. The tier of the total is the lowest of the lines'.
- Each deduction opens with words of its own, no two alike, and its `From` reads
  `<SLICE-KEY>/[WP#n]`. *Less shared work* is printed without a sign, `0` in each column where
  nothing comes off.
- *Largest driver* reads `<SLICE-KEY>/[ED#n] <hours>`, and `none` where *Drivers* is 0. In the total
  row of the baselines, *Drivers* and *Largest driver* stay empty.

**Rule 6 — a programme with no included slice has no proposal.** The run stops and says so.

**Sequencing.** Slices sharing a team do not add their FTE figures; peak concurrency is computed
from the programme schedule, which is §4 section 11's rule applied across slices rather than within
one. Slice order comes from `depends_on` in each slice's PRD frontmatter; a slice whose PRD records
none contributes no edge, and the document says so rather than inferring one from folder order.

**The umbrella's tier is the minimum of its included slices' tiers, and it prints the mix.** A
programme cannot claim to be specified because three of its five slices are. §5's ceiling for that
minimum tier then caps every package the umbrella mints of its own, and §5's brief floor is read
against that same minimum — so one tier-1 slice withholds `proposal-brief.md` for the whole
programme. **§5's tier-1 document-level gate reads here as the umbrella's own, and it names which
slices**: its trigger is §5's own — whatever capped each of them — applied per included slice whose
tier set the minimum and named by key, because the umbrella grades no folder of its own and an
unqualified trigger would name nothing at this altitude. **§5's producerless case cannot arise
here**: every included slice is a `PRD-` folder under a `BRD-` container, so a register-capped slice
always has `commands/brd-interview.md` as its trigger's producer, and the gate is always writable.
The per-package gates §6 makes mandatory at Low are declared for the `[WP#n]`s the umbrella mints of
its own; a slice's own gates are inside that slice's line and are not restated at this altitude.

**Ranges are summed, and stated as summed**, carrying §6's caveat that low and high are not
simultaneous outcomes. A statistical roll-up would be narrower and unexplainable in the meeting this
document exists to survive; that trade is refused here and recorded so it is not proposed later.

**Two sections read differently at this altitude, and neither is optional.** §4 section 15 (what the
range does not cover) additionally says what rule 4 cannot find, and every slice-level condition
that would move the programme's band; §4 section 22 never renders, because `/brd-proposal` takes no
`--baseline` — a prior estimate reconciles against the slice that was estimated, not against the
umbrella over it.

## 15. The `priced-against` record — which version of each input a proposal priced

**Whether a proposal is current is decided by content, not by time.** Every `proposal.md` either
command writes ends with one HTML comment recording the git blob id of every input the run priced,
and a later reader compares those ids with the inputs as the specs repository's default branch holds
them. A time — a commit's or a file's — records no version: a commit time says when a change landed,
never whether a proposal landed after it priced it, a squash merge can carry a proposal and the
change it never priced in one commit, and a shallow clone gives every file one time. **A proposal written before this record existed carries none**, and
`commands/brd-proposal.md` Phase 2 decides it by the times it always did, over `prd.md`,
`decisions.md` and `grounding/` alone.

### 15.1 The input sets

**A slice's** — every input `commands/prd-proposal.md` reads to price the folder, paths relative to it:

| Input | Why the pricing reads it |
|---|---|
| `prd.md` — never a legacy `<KEY>_<slug>.md`, which `workflows-core:addressing` §5's fallback does not cover and `commands/prd-proposal.md` Phase 0 asks to be renamed | the requirement set the packages cluster |
| `decisions.md` | tier 2's settled-register half; frozen decisions are driver evidence |
| `ard.md` | tier 3 |
| `specification.md` | tier 4; the authored count of live test cases sizes QA |
| `code-defect-log.md` | defect source 1 (§7) |
| every `.md` file under `grounding/` (in any case), recursively, no name beginning with `.` — an editor's backup, an autosave or any other file is not a grounding record | tier 2's verified-grounding half; driver evidence; defect source 2 |
| every `interview/round-<N>.md`, and `interview/customer-questions.md` | the register's settledness; the open-items sweep's unanswered customer questions (§8) |
| every `self-review-<YYYYMMDD>.md` | defect source 3 |
| `epic.md` in every immediate `EPIC-*` subfolder | seeds the middle work packages (§7) |
| `specification.md` in every immediate `EPIC-*` subfolder | tier 4 where every Epic has one; the authored count of live test cases |
| `$SPECS_PATH/.dev-workflows/proposal-profile.yml` | productivity basis, roles, calendar, engagement model |
| the `--baseline` file, where one was given | section 22's reconciliation to a prior estimate |

**Every input in both sets but the profile and the baseline is the copy the specs repository's
default branch holds** — the only copy either command reads (`commands/prd-proposal.md` Phase 0
step 6, `commands/brd-proposal.md` Phases 3 and 5), since a proposal goes to a customer and prices
what landed. An input only the working tree holds is no input, and one whose working copy differs is
recorded as the default branch holds it. The profile and the baseline are read and recorded where
they stand. **At the default branch a symlink or a submodule is no file**, so nothing is read through
it and it is no input; `land` names one standing where the working tree holds an input, at its path or
a folder above it, so the run can say to commit the file itself. A file name
there that is not UTF-8 stops the run only where it is an input's, as on disk. **An entry whose path
names no file under the folder on every system is no input either**, there or on disk — a part that is
empty, `.` or `..`; one holding a backslash, a colon or a NUL, which Windows reads as a separator, a
drive or a stream; one ending in a dot or a space, which Windows drops; or one naming a device Windows
reserves (`con`, `prn`, `aux`, `nul`, `conin$`, `conout$`, `com1` to `com9` and `lpt1` to `lpt9`, and
`com` or `lpt` with a superscript 1, 2 or 3), in any case and with any extension. A colon is an
ordinary file name on macOS and Linux, and git reads any of these from a crafted commit although a
Windows checkout refuses it, so the record never holds one, `land` never writes it — no run prices
it — and the run goes on: `land` names each such entry the default branch or the working tree
holds where an input would be, as it names a symlink, so the run can say to rename it. A `--baseline`
file under the specs root whose path is one stops the run, since the operator named it; one outside
the root is recorded as `<outside>`, below. **On a specs tree that is no git repository** there is no other copy: the files are read
and recorded as they stand, a symlink counting as the file or directory it points at — the pricing
reads through it, so the record does too — a dangling one being no input, a directory reached twice
through links walked once, by the path a sorted walk meets first, a link up to the folder or
above it not followed, and an entry whose path names no file under the folder on every system
passed over unnamed — no line records it, so a change to it moves no verdict.
**The `--baseline` file is recorded by where it sits**, on a line flagged `baseline`: inside the
folder by its folder-relative path, so a moved folder keeps it; elsewhere under `$SPECS_PATH` by its
`$SPECS_PATH/` path; outside it as `<outside>` — its id recorded, its path not, since a local path
has no place in a document a customer receives (section 22 names it by file name alone). `check`
compares it wherever this machine holds it; an `<outside>` one, or one missing here, it lists under
`unverifiable` and never counts — absence says nothing about whether the reconciliation still holds.
It may never be the folder's own `proposal.md` or `proposal-brief.md`, which the run rewrites.

**An umbrella's** — paths relative to the BRD folder:

| Input | What a change to it means |
|---|---|
| `<slice>/brd-link.md`, for every slice `commands/brd-proposal.md` Phase 2's positive test finds | a slice carved or removed since |
| `<slice>/proposal.md`, for every slice holding one, included or excluded | a slice re-priced since, or one excluded then whose proposal landed since |
| `coverage-ledger.md`, the root ledger | the coverage statement (§14) |
| `<slice>/coverage-ledger.md`, for every slice holding one, included or excluded | what the slice did with a requirement (§14) |
| `code-defect-log.md`, every `.md` file under `grounding/` and every `self-review-<YYYYMMDD>.md` in the BRD folder itself, read as a slice's are | the container's own defect sources, which `commands/brd-proposal.md` Phase 6 step 3 sweeps |
| for every slice the umbrella excluded that holds no `proposal.md`: that slice's own input set above, its paths under `<slice>/` (the profile once, for all) | an excluded unpriced slice whose inputs moved, so it may be estimable now; one excluded although estimable reads stale only when its inputs move |
| `$SPECS_PATH/.dev-workflows/proposal-profile.yml` | team shape and calendar: peak concurrency and the schedule |

**At the default branch the positive test runs over the commit's tree**, each folder there holding a
`brd-link.md` held to `workflows-core:addressing` §2's class first, and **every slice it finds must be
one `commands/brd-proposal.md`'s walk included or excluded**. The walk reads the working tree, so a
slice only the default branch holds — a checkout behind it, or one whose branch removed the slice and
has not landed — is one it never saw: `slices` refuses it before the walk asks anything, `record` and
`land` again at the commit they read (§15.3), and the run stops rather than record it as included or
roll up without it.

**Not inputs:** `proposal.md` and `proposal-brief.md` (the output, and §8's stability anchor),
`revisions/`, and — in a slice's own set — `brd-link.md` and `coverage-ledger.md`, which
`/prd-proposal` reads only to word a refusal. **An input absent when the run priced has no line**,
so its later appearance is a change: `ard.md` landing after a tier-2 proposal makes it stale, which
is the point — the umbrella above it takes the minimum of its slices' tiers (§14). **The profile is
one file for the whole specs repository**, so correcting it makes every proposal priced under the
old one stale — truthfully: a re-run would price each of them differently.

### 15.2 The record

```
<!-- priced-against
$SPECS_PATH/.dev-workflows/proposal-profile.yml <id>
PRD-1234-01/brd-link.md <id>
PRD-1234-01/coverage-ledger.md <id>
PRD-1234-01/proposal.md <id>
PRD-1234-02/brd-link.md <id> excluded
PRD-1234-02/coverage-ledger.md <id>
coverage-ledger.md <id>
-->
```

That one is an umbrella's; a slice's has the same shape over its own set, and never an `excluded`.
**The block is the last thing in the file** — only whitespace may follow it — and holds one line per
input present when the run recorded: the path as §15.1 writes it, one space, and the file's git
blob id — the one the default branch's commit holds it under, or, for the profile, the baseline and
every input on a specs tree that is no git repository, the one `git hash-object` gives the file's
content, and, where a filter driver covers the file, the one git's index holds (§15.3) — 40 lowercase hexadecimal characters, or 64 in a
repository using SHA-256 objects — sorted by path in byte order. **In an umbrella's record an excluded
slice's `brd-link.md` line ends ` excluded`**, which is how a later reader knows which slices the
umbrella included; that word appears on no other line. The id is git's because inside a repository
`hash-object` converts line endings as a commit would — a CRLF and an LF checkout of one file hash
alike — and outside one it still runs. **A record an earlier release took from the working tree
therefore reads current against an unchanged default branch**, with two exceptions, each read as
`changed` until the proposal is re-priced once: a file whose committed blob holds CRLF line endings,
recorded where git converts line endings — `core.autocrlf` `true` or `input`, or a `text`,
`text=auto` or `eol` attribute — which `hash-object` read with LF endings and so to another id, and a
working copy a filter driver had smudged, recorded once that driver was gone from the configuration. An input such a
record took through a symlink, or from a working copy no merge carried, reads `removed` or `changed`
for the same reason. The paths are folder-relative so a folder moved with `git mv`
keeps its record; the profile, which sits outside every folder, keeps its literal `$SPECS_PATH/`
prefix, as does a baseline elsewhere under the specs root, and one outside it is `<outside>` (§15.1). **An HTML comment** because a proposal is a document a vendor sends a customer: it is
invisible wherever the markdown renders, archived with the revision it belongs to (§2), and committed
and gated with it.

**A record that does not parse is no record** — not the last thing in the file, not closed, a line
that is not `<path> <id>` (or an umbrella's `<slice>/brd-link.md <id> excluded`), an id of any other
length, a path recorded twice. The reader falls back to the time rule and says the record is
unreadable. **A line whose path names no file under the folder on every system (§15.1) parses, and
is never joined into a path to open**: no input has that path, so the reader lists it as `removed`,
and the proposal reads stale.

### 15.3 The script, and who runs what

**One bundled script computes, writes and compares the record, adds up the tables and counts what became
of each requirement, and nothing else does**:
`${CLAUDE_PLUGIN_ROOT}/scripts/proposal-record.py`, Python standard library only, self-tested in CI.
Enumerating §15.1, listing what the default branch holds, hashing, sorting, parsing and adding up are
exactly what a run re-deriving them from prose gets subtly wrong, so **no run computes, copies or edits an id
itself**, and no run enumerates the copies it reads.

| Subcommand | What it does | Run by |
|---|---|---|
| `slices --specs <SPECS_PATH> --folder <BRD folder> --brd-key <KEY> --ref <default-ref>` | settles the slices the working tree holds against those the commit holds, landing and recording nothing, and prints the `commit` it read and the working tree's `slices`; one only the commit holds exits 2, `slices not checked out:`; on a specs tree that is no git repository it settles nothing | `/brd-proposal` Phase 2, before the walk asks anything |
| `land --specs <SPECS_PATH> --folder <folder> [--brd-key <KEY> --included <slice-dir>,… [--excluded <slice-dir>,…]] --ref <ref> --into <dir>` | writes each input the ref's commit holds under `<dir>`, at its folder-relative path — an umbrella's included slices' `prd.md` with them — and prints the `commit` it read and the `landed`, `not_landed`, `not_regular`, `differs`, `unread` and `unrecordable` paths, relative to `$SPECS_PATH`: `not_regular` each symlink or submodule the commit holds at a working-tree input's path or a folder above it, never also `not_landed`; `differs` by `workflows-core:phase-handoff` §3.2's worktree test; `unread` each landed input whose working copy that test cannot judge, since a filter driver covers it; and `unrecordable` each entry the commit or the working tree holds where an input would be whose path names no file under the folder on every system (§15.1), never also another list; on a specs tree that is no git repository it writes and names nothing | `/prd-proposal` Phase 0 step 6; `/brd-proposal` Phases 3 and 5 |
| `record --specs <SPECS_PATH> --folder <folder> [--baseline <file>] --ref <commit>` | prints a slice's record for the inputs the commit holds, the profile and the baseline as they stand — or, on a specs tree that is no git repository, where `--ref` is ignored, for the inputs on disk now | `/prd-proposal`, end of Phase 2 |
| `record … --brd-key <KEY> --included <slice-dir>,… [--excluded <slice-dir>,…] --ref <commit>` | prints an umbrella's, at least one slice included, the excluded slices marked, once every slice the commit or the working tree holds is in exactly one of the walk's two sets | `/brd-proposal`, end of Phase 5 |
| `stamp --proposal <proposal.md> --record <file> [--excluded <slice-dir>,…]` | makes the block in `<file>` the last thing in the proposal, replacing a record already ending it and removing any other — a damaged one's stray opening line, which hides what follows it, included — and preserving every other byte; `--excluded` sets an umbrella's excluded marks; prints whether it wrote | the authoring phase, the pre-lint, and after the triage's last edit |
| `check --specs <SPECS_PATH> --proposal <proposal.md> [--brd-key <KEY>] --ref <default-ref> [--working-copy]` | compares the record of the proposal the ref's commit holds — or, with `--working-copy`, of its working copy — with the inputs that commit holds, the profile and the baseline as they stand — or, on a specs tree that is no git repository, the working copy's record with the inputs on disk; a proposal archived in `revisions/` is held to the inputs of the folder above it | the authoring phase, once more before the handoff, and `/brd-proposal` Phase 2's umbrella, with `--working-copy`; that umbrella once more without it, there and in Phase 6; `/brd-proposal` Phase 2's slices, and Phase 3's look at one the working tree alone holds; `/prd-proposal` Phases 0, 4 and 11 |
| `figures --proposal <proposal.md> [--specs <SPECS_PATH> --ref <ref>] [--hours-per-week <n>] [--deduct '[WP#n]=<hours>']… [--umbrella [--slices <dir>]]` | reads §4.1's tables, of the file or of the copy the ref's commit holds, and prints what they add up to: `readable`, each table it could not read under `unread`, each figure that disagrees under `mismatches`, each band off its default under `deviations`, the totals, the hours by role and by grade, the baseline, the drivers' total, the largest driver and the tier; `--deduct` prints what those hours of a package are by role, Low and High; `--umbrella` reads §14's tables instead, and `--slices` holds them to the proposals of the slices the umbrella's record includes, as `<dir>` holds them | `/prd-proposal` Phases 0, 4, 6 and 9; `/brd-proposal` Phases 2, 3, 6 and 10 |
| `coverage --specs <SPECS_PATH> --landed <dir> --brd-key <KEY> [--excluded <slice-dir>,…]` | counts each requirement of the container's ledger by §14 rule 2, over the copies `land` wrote under `<dir>`, every slice there that `--excluded` does not name being included, and finds rule 1's notes, by the `prd.md` each slice's record names; prints `ledger`, `n`, `replaced`, the seven `counts`; `rows`, each with its count and reason, the stories that carry it and the packages that price them, its parts left out and its open questions; `slices`, each with its title, how many requirements count as priced in it and its `notes`; and under `undecided` each requirement a file in another form leaves open, with `why` | `/brd-proposal` Phase 6 step 1, and again where a slice is left out after it |

`check` prints `basis: content` with `current` and the `changed`, `added` and `removed` paths, and with
`draft: true` where the frontmatter reads so (§4), which makes `current` false by itself and stands
beside `basis: none` too — an umbrella's adding the `included` and `excluded` slices its record names,
`stale_slices` (each included slice whose own record reads stale or that is a draft, with why — which
also makes `current` false) and
`unrecorded_slices` (each included slice whose proposal carries no readable record) and
`unverifiable_slices` (each included slice's own `unverifiable`), and on a slice's, `unverifiable` where
its baseline cannot be compared here — or `basis: none` with
`reason: no-record`, or `reason: unreadable` and a `detail`. **With `--ref` and without
`--working-copy`, wherever the commit holds the proposal, the result adds `working_copy`**, the
proposal's working copy against the commit's by that same worktree test: `same`; `current` where it
differs and its own record reads current at the commit — a re-priced proposal not yet landed, which
`commands/brd-proposal.md` Phases 3 and 12 and `commands/prd-proposal.md` Phase 11 name to land
rather than to price again; `unread` where a filter driver covers it, so that whether it differs
cannot be told, and its record is the commit's or does not read current there; or `other`. **Exit 0 whenever it ran**: a stale or
recordless proposal is a result, not a failure, and so is one whose figures disagree. **With `--ref`, the record read is the one the
commit holds at the proposal's path** — `reason: no-record` where it holds none — since that is the
copy a reader rolls up or a sibling's offer weighs; `--working-copy` reads the proposal a run wrote
and has not handed off. **The script runs no program the repository's configuration
names, and fetches nothing** (`workflows-core:read-only-repos` §9, its own copy of `git-read.py`).
What git stores of a file git-lfs or another filter covers only that filter can say, so such a file's
id is the one git's index holds, where nothing wrote the file since git last looked at it, and any
other has none. Exit 2 when it could not run — a profile, or a `--baseline` under the specs root, that
a filter covers and that was written since, which the user's own `git status` settles where nothing in it changed,
or that did change or is not tracked, which committing it settles; a partial
clone that lacks what it must read; a repository git does not read; a `--ref` naming no commit, a slice folder at
the commit named outside `workflows-core:addressing` §2's class, a `--baseline` under the specs root
whose path names no file under the folder on every system (§15.1), `land`'s write of an input that would resolve outside
`--into` — through a link already there — and, for `record` and `land`, a slice the commit or the
working tree holds that neither `--included` nor `--excluded` names, one only the commit holds
printed as `slices not checked out:`, as `slices` prints it, among the causes, or, for `coverage`, no slice
of the key under `<dir>`, or an `--excluded` that names a folder that is none, or every one — the cause on stderr.
A caller treats any non-zero exit as could-not-run: a `python3` a signal kills mid-run exits otherwise (128 or more).

### 15.4 When the ids are taken

**Once, when pricing begins, and never again for the same proposal.** `record` writes the block to a
temporary file, never inside a repository — `/prd-proposal` at the end of Phase 2, once
the profile is settled and before Phase 3 reads the landed copies; `/brd-proposal` at the end of
Phase 5, once the walk has settled which slices are excluded and the profile is settled, and before
Phase 6 reads a slice's figures — each at the commit its landed copies came from, so the record names
exactly the copies the run reads. The authoring phase stamps that file's block and runs `check`
against the default branch: where it, the profile or the baseline moved while the run was pricing, the record still holds the ids the run began from, so the
proposal reads as stale at once and the final report names each moved input. A record of later ids
would claim the run priced content it may only partly have seen.

### 15.5 What current means

**A slice's proposal is current** where `check` returns `basis: content` and `current: true`, and
**stale** where it returns `current: false`, each path it lists being why, or its `draft: true`: the run
that wrote it ended before its review did (§4), whatever has moved since. **What the default
branch holds counts, and a working copy no merge carried does not**: a re-run prices what landed, so
every caller passes `check` the default branch as `--ref`, and the record read is the one in the
proposal the default branch holds — a slice re-priced on a branch nobody has merged is judged as the
copy an umbrella rolls up. Only a check of a record its own run stamped (the authoring phase, and once more before the handoff),
one of the proposal in the command's own folder (`commands/prd-proposal.md` Phase 0,
`commands/brd-proposal.md` Phase 2), one of a slice's proposal that the working tree alone holds, which
asks only whether it is a draft (`commands/brd-proposal.md` Phase 3), and that of an anchor the default
branch does not hold as it stands (`commands/prd-proposal.md` Phase 4, `commands/brd-proposal.md` Phase 6),
read the working copy's record, with `--working-copy`. Where `check` returns `basis: none`, `commands/brd-proposal.md` Phase 2's time
rule decides, finding a proposal the default branch does not hold undecidable.

**An umbrella is current** where `check --brd-key` returns `current: true` — which the script already
makes false while any included slice's own record reads stale, naming it under `stale_slices` — **and**
every slice under `unrecorded_slices` is current by its times, one whose times cannot be ordered
counting as not current. A slice whose own inputs moved needs re-pricing, and so does every umbrella
that included it, which is why no included slice's `prd.md` sits in the umbrella's set; an excluded
slice holding no proposal is the opposite case, watched through its own inputs (§15.1), because
nothing else would show it becoming estimable. `commands/brd-proposal.md` Phase 2 runs this test before the walk and offers to
stop where the umbrella is current and its tables add up (§14); `commands/prd-proposal.md` Phase 0 does
the same for a slice's or an idea-route proposal that is current, whose tables add up (§4.1) and whose
ranges are no narrower than their grades allow (§6).

**The readers**: `commands/brd-proposal.md` — each slice's record in Phase 2, as the one command
reading another folder's proposal, and its own umbrella's, as an own-folder read — and
`commands/prd-proposal.md`: its own folder's in Phases 0 and 4, and, in its next-step offer, a sibling's,
of which it reads nothing else (§0).
