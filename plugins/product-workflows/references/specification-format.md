# Specification format (embedded authority)

**Core references.** A citation of the form `workflows-core:<name>` names a shared reference in the `workflows-core` plugin. Load it with `Skill(skill: "workflows-core:reference", args: "<name>")` — never by path: `${CLAUDE_PLUGIN_ROOT}` resolves to this plugin, which does not carry it.

The canonical structure and per-stage rules for a product `specification.md`. `/specify` authors
against this file, `/update-spec` revises a merged one against it, and `spec-reviewer` reviews against
it. This is an embedded snapshot — see Provenance.

## Frontmatter

```yaml
---
kind: specification          # what this document is
key: <KEY>                   # this folder's key — must match the folder name
upstreams:                   # the lineage record — written by workflows-core's lineage.py only
  - path: <input path, relative to $SPECS_PATH>
    blob: <blob id of the bytes the writing run read: 40 lowercase hex, or 64 in a SHA-256 repository>
    version: null
unfinished: true             # only while the run that writes the file is not over; the stamp takes it out
---
```

**`upstreams:` is the lineage record** (`workflows-core:document-lineage` §1): one entry per input the writing run read — the PRD, the ARDs, on an Epic its `epic.md` and the PRD-level `specification.md` where the PRD has one, the grounding files and, on the BRD route, the slice's `decisions.md` — with the git blob id of the bytes it read and the input's `Version` where its kind carries one. An optional `accepted:` block beside it records what an operator accepted when an input had moved (§6 there). `/specify` stamps both on every run that writes this file and `/product-workflows:update-spec` on every run; every other writer — `/dev-workflows:design`, `/dev-workflows:implement` and `/dev-workflows:conformance`, which add notes (*Notes other commands write*, below) — keeps them unchanged, as every unknown key is kept. `/update-spec` compares each input with its recorded blob to find what moved upstream, and every consumer's `upstream-check` reads it.
**`inputs_at` is the legacy form** — the default-branch commit an earlier run read its inputs at, a 40-character SHA. Nothing writes it any more; `/update-spec` reads it, on a specification with no `upstreams:`, as the baseline for its upstream diff, and a revision it writes carries `upstreams:` instead. **Absent both — every specification written before either existed — it is a null baseline**: what moved upstream since cannot be told, and `/update-spec` says so rather than guess a baseline from this file's history, which records those other writers' notes as well as its authoring.

**Unknown frontmatter keys are preserved.** Every command that rewrites this file keeps fields it does not recognise, in place and unmodified — the same rule `workflows-core:prd-format` states for a PRD, and for the same reason: a user's own field must survive a run that did not author it. `workitem_key` is the documented example, and it is reserved rather than special-cased.

`key:` records the folder's key, so that nothing downstream parses one out of a directory name, and
`kind:` names this document. Neither makes this file the folder's carrier: `workflows-core:addressing`
§4 reads a folder's kind and key off the folder's carrier, found in §4's order — `brd-link.md` in a
BRD-route slice, `idea.md` or `prd.md` in an idea-route PRD folder, `epic.md` in an Epic folder —
and passes over `kind: specification`, so the carrier is never this file. The filename is
`specification.md` and carries no key: the folder supplies identity, the filename supplies kind.

## Header

```
# Specification

- **Feature name**: <human-readable feature name>
- **Version**: 1
- **Created**: <YYYY-MM-DD>
- **Author**: <whoami>
- **Published**: no
- **Open questions**: <N>
```

Rules: `Published` starts `no` (only a human sets `yes`). `Version` starts `1`, and each
`/update-spec` run raises it by one; `Created`, `Author` and `Published` stand through an update.
`Open questions` is the number of `- [ ]` items in the file, wherever they stand, an open need among them
and no other fixed line (*The fixed lines*, below), and each command that
adds or ticks one sets it. Sections appear in stage order:
Problem statement → Scope → User stories (with nested Acceptance criteria → Test cases).

## Stage 1 — Problem statement

`## Problem statement` — who is affected and the problem today; why the current situation is
insufficient; why solving it matters now (business/user impact). Validation:
- Solution-free (describe the problem, not the fix).
- ≤ 1500 characters (excluding the Open questions sub-heading + items).
- No technology/implementation details.
- Infer reasonable defaults; raise genuine uncertainty as `- [ ]` under an `### Open questions`
  sub-heading (omit the sub-heading if none). Never fabricate specifics.

## Stage 2 — Scope

`## Scope` with **In scope** and **Out of scope** lists. Validation:
- In scope: ≥ 1 delivered behaviour (or `- [ ] What must this feature deliver?`); *what*, not *how*
  (no SDK classes/internal APIs/DB tables/code paths unless the problem statement requires them as
  constraints); ordered by contribution to the problem.
- Out of scope: only meaningful, confusable exclusions; ordered by confusability. Don't invent
  exclusions to fill the list; one line may exclude an outcome for several triggers. A requirement its Epic covers and this specification does not deliver is
  one, named with its reason (*What an Epic covers*, below).
- Coverage scan (drafting aid): configuration lifecycle; runtime lifecycle; failure states;
  paired-state transitions (every state-changing behaviour needs an inverse/recovery, an explicit
  exclusion, or an open question); ways in (each way a page or screen is reached, for each state of
  who reaches it: signed out, session ended, role refused); cardinality; sensitive data; customer
  visibility.
- `### Open questions` only for unclear include/exclude boundaries; omit if none.
- Below the two lists stand the fixed lines, where the Epic has any (*The fixed lines*, below). None is a scope line, so this stage orders and words none, and no story has to deliver one.

## Stage 3 — User stories

`## User stories`; each `### [U01]: <title>` … `### [U02]: <title>` (incrementing, contiguous),
separated by `---`, in the form `As a [role], I want [capability], so that [benefit].` Validation:
- Answers who (specific role, not "the user"/"everyone"), what (concrete capability), why
  (observable/measurable benefit), and how completion is verifiable.
- Split stories combining unrelated capabilities; merge stories too thin to verify independently.
- No implementation detail; replace vague verbs (support/manage/handle/surface) with concrete
  behaviour (displayed/stored/rejected/transmitted/recorded/changed).
- Ordered by contribution to the problem (core-value story first, then supporting, then
  lifecycle/visibility/auditability).
- `#### Open questions` per story only for assumptions/decisions needing stakeholder input; omit if none. Four hashes, not three: heading depth alone places an open-questions heading under its story or its criterion, and `###` is the story-heading level, so a three-hash heading here opens a sibling of the story and belongs to neither.

## Stage 4 — Acceptance criteria (EARS)

Under each user story, `#### [AC01]: <title>` … (AC numbering restarts at `AC01` per story,
contiguous). One EARS statement each. Order by how directly each verifies the story's core benefit
(primary outcome first, then supporting, then failure/edge, then auditability). EARS patterns
(mandatory verb `shall`):
- **Ubiquitous:** `The [system] shall [response].`
- **Event-driven:** `When [preconditions] [trigger], the [system] shall [response].`
- **State-driven:** `While [state], the [system] shall [response].` (`During` = synonym.)
- **Optional feature:** `Where [feature is included], the [system] shall [response].` (build/licence
  optionality only — NOT user preferences, which are `While`.)
- **Unwanted behaviour:** `If [preconditions] [unwanted condition], then the [system] shall [response].`
- **Compound:** combine two of the above; use sparingly.
Validation:
- Uses `shall`; `[system]` names a specific component (not "the system"); `[response]` is measurable
  with a concrete verb.
- Display criteria (status/details/errors/summaries) name the exact fields shown (e.g. outcome,
  timestamp, failure message, acting user, identifier, change type).
- No implementation *how*; split any criterion with `and` between two verbs; `While` for runtime
  state, `Where` for static/data conditions.
- An exact-message criterion for one fault states its scope — *with no other fault present* — or the
  order the faults are checked in, so a test can tell which message wins when two apply.
- A loading, empty or waiting state states how a bounded wait ends it (the result arriving, a timeout
  and what it shows); a control's state (disabled, hidden, read-only) states its inverse — when it is
  enabled, shown or editable again; a mark, message or highlight states when it clears.
- **A state or a term that two or more criteria test is defined once**, before the criteria that use it are
  drafted: in one list right under `## User stories`, ahead of the first story, an entry for each,
  `- **Finished order** means …`, in a paragraph only where there are no more than two. The criteria use that term and explain it nowhere else, so that a
  correction is one edit; in a live run one state explained piecemeal in several criteria brought 41, 34, 26
  and 12 conflicts in four reads in a row. A definition is held against the ARD, the scope and what the Epic
  covers as a criterion is, and one of a term that `prd.md` explains too, under its user stories say, against
  those words, which carry no id and stand in no list: each difference is named at the play-back.
- **Nothing is left out.** Before the stage closes, list each of these, and for one that nothing
  carries write a criterion, a stated exclusion or, where a choice stays open, an open question:
  - each in-scope line, with the story and the criterion that deliver it, and each behaviour a story's
    sentence promises; a story that serves no in-scope line, or not the problem, does not belong here;
  - what each trigger can get, begun from the trigger and never from what a criterion already gives it:
    success, each refusal, any other refusal, no answer, its input absent or not recognised, an option
    given and left out; and, where it changes data, somebody else's change meanwhile, a failure
    part-way, and which outcomes are recorded;
  - where a criterion names some values of a field (a status, a mode, a type, a role), of an answer or
    of a platform's way of doing a thing, the other values;
  - the way back from each state a criterion brings about (Stage 2's paired-state transitions);
  - where a criterion picks one or some out of several, the closest, the first, the newest or the one that
    fits, what holds where more qualify equally than it takes, and where none does.

  **Ask only what is the person's choice**: where more than one answer would make a sound product, and
  nothing read prefers one. A choice several triggers share is one question. Where the documents, the
  code, an answer already given or a criterion for a like trigger settles it, or one answer alone is
  sensible — *any other refusal*, *no answer*, an ended session, a list still empty, when a message
  clears — write that answer, in one criterion for all the triggers that answer alike, and list it in
  the play-back, together with the others and before the rest, as the run's assumption. A mechanism,
  such as two requests at once or a failure part-way, is never put as such: say what each person then
  sees or finds, and hold that to the same test (two renewals at once: is the date moved once or twice?).
- AC-level `##### Open questions` under the criterion; story-level `#### Open questions` after the last AC.

## Stage 5 — Test cases

Under each AC, `##### Test cases` with `**[TC01]: <title> — <Category>:**` (TC numbering restarts at
`TC01` per AC, contiguous). Category ∈ `Happy path` / `Negative / boundary` / `State / lifecycle` /
`Security / privacy` / `Audit / observability`, chosen by what the expected result verifies (not by
position). Each test: **Preconditions**, **Steps** (numbered), **Expected result** (single pass/fail
outcome asserting the *parent* AC's behaviour, reusing the AC's exact terms). Validation:
- ≥ 1 happy-path AND ≥ 1 negative/boundary per AC; add state/lifecycle, security/privacy,
  audit/observability where the criterion warrants.
- Self-contained (own preconditions/data; never depends on another test's outcome).
- Checks what its parent AC states, no less and no more: each trigger, response, figure and state the
  criterion gives is checked by some case's expected result, and an expected result that checks a behaviour the
  criterion does not name needs that behaviour added to the criterion (or a criterion of its own) first.
  An edit to a criterion, one split in two among them, is held against each of its cases in the same pass.
- **An id of an example product's PRD or ARD** stands without square brackets, and with a number that the
  real ones do not hold, `requirement AC#931`. The number is what counts: the lineage check reads such an id
  with and without brackets as a citation of the real one, whose change would put this specification out of
  date. In brackets, the check before the review can report it as missing from the PRD too.
- Can fail: for each case name, in the run's working, a wrong build it would catch, and change the data
  or the expected result where there is none. Nothing earlier on the path — a validation, a permission,
  a cache — answers before what the case tests; a wait is timed from the event that opens its window; and test
  data the case looks for, or says is absent, occurs in no fixed text the specification quotes there.
- Ordered within an AC by criticality (primary success first).
- `###### Open questions` after the criterion's last test case, each item a `- [ ]` naming the `[TCxx]`
  it is about, where it is about one; omit if none. Never between two test cases: the lineage check
  reads a test case under that heading as part of the questions, so a change to it goes unseen.

Each field takes this literal micro-format — match it exactly, so every test case reads the same
field by field to `spec-reviewer`, to `/design` and `/implement`, which trace each `[TCxx]`, and to a
person scanning the spec:

```
**[TC01]: <title> — Happy path:**
- *Preconditions:* <state>
- *Steps:* 1. <action> 2. <action>
- *Expected result:* <single pass/fail outcome asserting the parent AC>
```

## Identifier conventions

`[Uxx]` unique+contiguous document-wide; `[ACxx]` unique+contiguous within each story; `[TCxx]`
unique+contiguous within each AC. After `Published: yes`, IDs are contracts — never silently
change/remove; changes are traced via the specs repo's change-management (human-run). **Once the
specification has merged, an ID is never renumbered or reused either**: `/dev-workflows:design` may
already cite it, and `/update-spec` revises by the rules below, never by renumbering.

**An Epic's specification names each item of the PRD-level specification it builds on**, in the story or
criterion built on it: `PRD-level specification [Uxx/ACxx]`, or `[Uxx]` for a whole story, the phrase once
before several IDs, each written out and never a range. A bare `[Uxx]` or `[ACxx]` is the Epic's own.

**Changing an item of a merged specification** — the rule `workflows-core:prd-format` § Changing a
requirement applies to a PRD's requirements, applied here to `[Uxx]`, `[ACxx]` and `[TCxx]`:

- **A wording fix that keeps the meaning keeps the ID**, its text rewritten in place. **The test is by
  cases, the old text beside the new**: it is wording only where every case either text decides, the
  other decides the same way, so that a test written for one passes and fails on the same
  implementations as a test written for the other. A condition, exception, actor, value, limit or
  outcome added, dropped or changed is a change of meaning, however close the words — an exception for
  a case that "cannot happen" or that another item already makes, a limit that "was always meant" and
  an open list ("among them") closed to the members it names included.
- **A change elsewhere can change an item's meaning with its own text untouched**: another item, or a
  line with no ID — a scope line, a definition — that overrides, narrows or widens it, or makes an
  exception to it or takes one away; an ID it cites that changed or was withdrawn; a term it uses. The
  test is the same, one of its cases decided otherwise. Saying which of two items wins settles the
  conflict between them, but the item narrowed does not keep its ID for it: it is superseded by one
  that states its exception itself. An order that a third item gives the answers to one request is such
  a saying: where one of them now answers more cases, each item behind it that decided one
  of those cases is narrowed. Where an item's own text, each term in it read as before, already
  states exactly what now holds, as when an exception to it is withdrawn, it stands.
- **An item's own cases.** One that takes over another's set, condition, value or outcome ("each
  returning customer", as that one defines them; "refuses it as that one does") changes with it,
  whatever else ties the two. One whose own trigger is another's outcome decides no more than what
  follows once that occurs: a change to when it occurs is the other item's, and naming the new ID is
  wording. **A story** changes its meaning only where its own role, capability or benefit has to read
  differently, never because a criterion under it changed or a term was redefined. An item nested
  under one that takes a new ID or is withdrawn goes with it. One that fires only on the outcome of an
  item now withdrawn can never fire again, and is withdrawn too.
- **A change of meaning gets a new ID**: the new item takes the next free number in its scope — after
  every number already used there, superseded and withdrawn ones included — and the old item stays
  where it is, its text unchanged, its heading marked superseded.
- **A removal is marked withdrawn**, with the date and the reason; nothing replaces it. An item whose
  meaning moves to another scope — a criterion that now belongs to another story — is withdrawn, its
  reason naming where it went, and the new item is added there.

The two markers are appended to the item's heading line — after the title of a `### [Uxx]:` or
`#### [ACxx]:` heading, and after the closing `**` of a `**[TCxx]: <title> — <Category>:**` line:

- ` — Superseded by [ACnn], <YYYY-MM-DD>` — naming the new item, which is in the same scope: an
  `[ACnn]` of the same story, a `[Unn]` for a story, a `[TCnn]` of the same criterion;
- ` — Withdrawn <YYYY-MM-DD>: <reason>`.

**Live items.** An item whose heading carries either marker, and every item nested under it, is **not
live**: it keeps its number and counts for contiguity, its text stays as it was — save its `- [ ]` open-question lines and its `ARD deviation:` lines, which an update ticks as *Notes other commands write* says — and every reader
that enumerates, covers, traces or counts a specification's requirements skips it — `spec-reviewer`
and `workflows-core:pre-lint`'s specification checks; `/dev-workflows:design`'s requirement
extraction, `interface-designer`'s `spec_lines`, `dev-workflows:design-format`'s coverage table and
`design-reviewer`'s traceability check; `/dev-workflows:implement`'s in-scope IDs and `code-review`'s
`applicable_spec`; `/dev-workflows:conformance`'s trace; `/product-workflows:epics`' requirement parse
into `_coverage.md`; and `product-workflows:proposal-format`'s test-case count. A citation of a
superseded or withdrawn item still resolves — to the item, and through its marker to what replaced it
or why it went, following the chain where the replacement was itself superseded later — so nothing that
cites one ever points at nothing.

**A script puts the edits in**, `scripts/spec-items.py` of this plugin, and no program of the run's own:
stories, criteria and test cases are added, reworded, replaced, withdrawn and dropped by their IDs, each
citation stays on the item it names, and the file is written whole or not at all. `/specify` Phase 5 and
`/update-spec` Phase 4 give the call. It follows the rules above and decides none of them: whether a change
is one of meaning is settled before. **Before a specification has merged**, its numbers run on without a
gap: an item put between two others, one split in two or one dropped moves the numbers behind it, and
every citation with them. Never renumber an ID a published or a merged specification carries: with the merged
version as its `--base`, the script refuses to.

## What an Epic covers

An Epic's `## Covers` names the requirements it is there to satisfy, and its specification accounts for
each: `spec-reviewer` reports one it leaves out. `/specify` and `/update-spec` hand it the list on every
review of an Epic's specification, on either route; a PRD-level specification has no Epic and no list.

**The list has one entry for each requirement, its id and its text** as the run read it: `prd.md`'s, or,
for an id of the PRD-level specification, that document's.

- A story named beside none of its criteria brings each live criterion under it, the story and they one
  entry; one named beside some of them is carried by those.
- A superseded id is read as the live one that replaced it, along the chain. A withdrawn one, and one its
  document does not hold, or whose document the run did not read, has no entry.
- `[SM#N]` and `[SMC#N]` have no entry: a metric is measured over the product, and no story delivers it.

After the entries stand the Epic's `### In scope` and `### Out of scope`, word for word: several Epics can
cover one requirement, each for a part. An Epic with no `epic.md`, or none of whose ids has an entry, has no
list.

**A requirement is left out** where no live story, criterion or in-scope line of the specification
delivers it, or a part of it the text states. What counts is the behaviour, in whatever words, never
whether the id is cited. **It is accounted for, and not left out**, where one of these holds of what is
missing:

- it is a part the Epic does not take: its `### Out of scope` names it, or its `### In scope` takes
  another part of the requirement and not this one — a requirement the Epic's own scope says nothing of
  at all is still owed;
- the specification's **Out of scope** list names it with the reason, by its id or in its words — a line
  that gives no reason does not account for it;
- a `- [ ]` question of the specification asks whether, or how, it is delivered;
- the item that delivered it is marked `Withdrawn`, whose reason gives it up.

## The fixed lines

Two Epics of one PRD speak about a request or a need in nine fixed lines, each a list item of its own. In an Epic's specification they stand below the two lists of `## Scope`, ahead of its `### Open questions`. `A` is the key of the Epic that asks, and `B` the key of the Epic that is asked.

| Fixed line | Written by | What it says |
|---|---|---|
| `- Asked of [[B]]: <what>, in its <document>.` | Epic A | The request |
| `- [ ] Need not decided: <what>` | Epic A | Nobody has decided about this need yet. Where an Epic C fits and is still a draft, `— fits [[C]] on <branch>` stands behind it and is no part of its words. A tick says that the need has been decided |
| `- Need for a new Epic: <what>` | Epic A | The need waits for a new Epic |
| `- Accepted for [[A]]: "<words>" — <requirements>` | Epic B | Epic B takes the work in as asked, and these requirements hold it |
| `- Accepted with a change for [[A]]: "<words>" — instead: <change> — <requirements>` | Epic B | Epic B does something else instead, and these requirements hold it |
| `- Refused for [[A]]: "<words>" — <reason>` | Epic B | Epic B does not do the work |
| `- Change is enough from [[B]]: "<words>" — "<change>"` | Epic A | Epic A accepts this change |
| `- Change is not enough from [[B]]: "<words>" — "<change>"` | Epic A | Epic A does not accept this change |
| `- Settled with [[B]]: "<words>" — <how>` | Epic A | Epic A needs nothing more from Epic B for this request |

- **What an answer names.** `<requirements>` is what holds the work: a live story or criterion by its ID, as `[U10]` or `[U10/AC12]`, and a line under **In scope**, which has none, by its whole text in quotation marks. The answer counts only while each of them is live and such a line keeps its text.
- **These openings are reserved.** A line that says something else is worded differently, since one that opens so is read as a fixed line, and reported as broken where it lacks a part.
- **An open need counts in `Open questions`**, `- [ ] Need not decided: …` without a tick, wherever it stands. `/update-spec` shows it among the open questions and proposes no answer: it is ticked or taken out on the user's word alone. No other fixed line counts there, with a box or without.

How a run asks, answers, marks and reads back these lines, and when one counts, is `workflows-core:epic-requests`'s.

## Notes other commands write

`/dev-workflows:design` adds an `## Engineering review` section, `- [ ]` open questions and
`Engineering proposal (/design): …` answers (`dev-workflows:design-format`); `/dev-workflows:implement`
adds `- [ ]` notes for a conformance gap or a post-review departure; `/dev-workflows:conformance` adds
notes on a PRD run, on other documents than this one too (below). `/specify` and `/update-spec` add `## Refinement notes`: one plain `- ` bullet for each
review finding the user deferred, and for each other one the run leaves open whose fix is only an edit. None of these is a stage: a reader reads them as context, and none is
renumbered.

**What an update settles.** `/update-spec` offers, as an item to change, every open `- [ ]` in the file
save a fixed line (*The fixed lines*, above, says how an open need is shown) and one under an item that is not live — a stage's own open question, a note and a change of an input
that an earlier update put off (`… — put off <YYYY-MM-DD>`) alike — and each
bullet still plain under `## Refinement notes` or `## Engineering review`, a proposal that an earlier
release of `/dev-workflows:design` wrote so among them. One it adopts becomes `- [x] … — adopted in Version <N>`, one it
declines `- [x] …` with the reason, one the user leaves open stays as it is, and none is deleted. **An
item that is not live keeps no open question**: an update ticks each `- [ ]` under one, save a fixed line,
`- [x] … — closed with [ACxx]`, the ID of the item superseded or withdrawn, and writes one that is open
for the replacement too under the replacement.

**The same on a PRD, an ARD and an Epic.** Where the PE decides that a document is to change and the code
is right, `/dev-workflows:conformance` leaves a `- [ ]` note under `## Engineering review` in `prd.md`, an
ARD file or `epic.md` as well: the requirement, what shipped, and the record's entry, `<KEY>/[DD#n]`. The
command that revises that document takes it up: `/update-prd`, a refine by `/create-ard`, and `/epics` on
that Epic's own address. **Every open `- [ ]` under that heading, in the copy the run revises, is a change
to settle**, before the run asks anything of its own; each command says where among its changes it comes:

- **`/update-prd` and `/create-ard`** ask about each once, the question's own text giving the requirement as
  it stands, what shipped and the entry:
  `choices: ["Change the document to match the code (Recommended)", "Keep the requirement as it stands (you'll be prompted for the reason)", "Leave the note open"]`.
  **`/epics`** puts each into the plan it asks the user to approve, as a change this run makes, which
  *Revise* can decline, with a reason, or leave open.
- **A change that departs from what settles the requirement is not this rule's to recommend.** On a BRD
  slice a requirement can rest on the customer's own words, and a change to those is theirs to answer.
  There `/update-prd` puts, in place of the question above, its own on a change that states otherwise than a
  built row or a `decided` product record, which recommends keeping it, the reason its tick then gives being that
  row's or record's id; and a refine by `/create-ard` adopts
  one that contradicts a `decided` record only with the answer the slice's `decisions.md` holds by now, as
  `/update-spec` does. `/epics` adopts none that contradicts a live requirement of the PRD: the PRD changes
  first, by `/update-prd`, and the note stays open until it has.
- **The requirement then changes by its own document's rule on ids**, never in place where its meaning
  changes and the document gives it an id.
- **Each note is ticked with what became of it, and none is deleted**: `- [x] … — adopted <YYYY-MM-DD>: <the
  new id, or the section, that says it now>`, `- [x] … — declined <YYYY-MM-DD>: <reason>`, or, where the
  requirement it names was superseded or withdrawn before this run, `- [x] … — closed with <that id>`, which
  asks nothing. One left open stays as it is, and the next run offers it again.
- **The final report and the handoff's `body_facts` name each with what became of it.** Of a declined one the
  report says that the code still differs from the document, that `/dev-workflows:conformance` does not put
  `<KEY>/[DD#n]` again while it does, and that
  `/dev-workflows:fix <EPIC-KEY> "<the requirement, and what the code does instead>"` is the run that makes the
  code follow the document — `<PRD-KEY>` where the PRD has no Epics. The words are needed: the PE's decision
  queued no fix for that run to find.

**An `ARD deviation:` line** (`workflows-core:ard-resolution`, *Deviation-record convention*) stands under
the `Open questions` sub-heading of the stage, story or criterion it concerns. It is a decision, so it is a
plain `- ` line, which the header does not count and an update does not offer. One an older specification
holds as a `- [ ]` item is offered as any other, and one the user keeps is written plain, never ticked as
adopted. An update that ends a departure — the item superseded, withdrawn or brought back to the Rule —
ticks its line, `- [x] … — closed with` that item's ID, and writes it plain under a replacement that still
departs.

## Archiving before a rewrite

A run that rewrites `specification.md` — `/specify` over an existing copy, `/update-spec` over its base —
copies each existing copy into `<feature-folder>/revisions/` before its first write: `<default-ref>`'s
(read with `show '<default-ref>:./<feature-folder>/specification.md'`, made as the command's *Git
reads* paragraph has every read of the specs repository made) as
`specification_<YYYYMMDD>.md`, the working tree's, where it differs, as
`specification_<YYYYMMDD>-worktree.md`, each taking the first free `-2`, `-3`, … form where its name is
taken — **unless a file in `revisions/` already holds exactly that content**, byte for byte, which
then stands as its archive — and reports each path. **Nothing is archived through a symbolic link**: a
name is taken where `test -e` or `test -L` succeeds on it, and where `test -L` succeeds on
`<feature-folder>/revisions` or `<feature-folder>/specification.md`, the copy has failed before it is
made, its `<error>` `<that name> is a symbolic link, and git keeps a link and never what it points to:
put the folder or the file itself in its place`. The run looks for that before its first question about
the copies, and again right before each copy. Where a copy fails, the run stops before writing
anything, with its own `<COMMAND>_ARCHIVE_FAILED: could not archive <feature-folder>/specification.md to
<archive path> (<error>). This folder's specification.md was not touched — <command> never overwrites a
specification it has not archived. Make revisions/ writable, then re-run '<the command as typed>'.`
