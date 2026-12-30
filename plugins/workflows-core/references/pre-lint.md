# Structural pre-lint (embedded — shared reference)

Deterministic, grep-expressible structural checks the reviewer-gated commands run against a
just-authored artifact **before** dispatching their Opus reviewer — so an Opus review pass is not
consumed BLOCKing on mechanical structure. **Advisory:** surface findings, inline-fix the mechanical
ones, leave content gaps for the author, then proceed to the reviewer. Pre-lint **never hard-stops**
on its own; the reviewer remains the gate.

Each caller cites this file, states its **artifact type** and the **file(s)** to check, runs four
things — **The script** on a PRD, an ARD, a threat model, a specification or a design, the **Universal checks**, the
**key-collision** check when the artifact is a PRD, an ARD, a threat model or an Epic file, and its
**artifact-specific block** — and surfaces the findings. Severities: **BLOCKER**
(missing required section, duplicate ID, stray generic placeholder), **MAJOR** (a structural rule
broken), **MINOR** (ID gap, informational count). Inline-fix only the mechanical (renumber a duplicate
ID this run introduced, never one the artifact already carried; delete a stray placeholder token); anything needing content goes back to the author/grill.

## The script

`scripts/doc-check.py` makes the checks that a program can settle; never write one of your own beside it. It
reports, asks nothing and changes nothing:

    python3 "${CLAUDE_PLUGIN_ROOT}/scripts/doc-check.py" '<file>'

`${CLAUDE_PLUGIN_ROOT}` is `workflows-core`'s root. Add what the caller has:

- **`--kind prd|specification|design|ard|threat-model --folder '<feature folder>'`** for a draft that stands
  under another name or in another place: what the document builds on is read beside that folder's own.
- **`--base '<copy>'`** — the copy the revision started from: an archive in `revisions/`, `prior_ard`,
  `threat_model.prior`, or a file holding the default branch's copy. `--changes` lists beside the findings each item
  added, changed or no longer live since: hold that list against the changes the run meant to make. With `--changes`
  give `--max 2000` too: its list stands last, and the 80 lines the script prints cut it first. A last line
  `… and <n> more` is no finding: make the call again with the number it names.
- **`--repo '<slug>=<clone>@<commit>'`**, once for each repository scanned: each `<path>:<line>` the document cites
  is looked up at that commit; leave out a repository scanned with uncommitted changes. Whether a line has moved since is
  told of an ARD whose `grounded_repos:` names the commit it was read at, and of any document given the next flag.
- **`--read-at '<slug>=<commit>'`**, for a repository `--repo` names at a later commit: the one the document was read
  at. Beside each cited line that has moved or changed since, it says how many files changed in between and which of
  them the document cites, which changed file locks the version of a dependency, and which lines cite that repository
  and speak of *every*, *no* or *only* — by the English words; in a document in another language read for those
  sentences yourself. A new file the document does not name shows in the number alone.
- **`--places`** — every place of a cited id, where its line names seven and says how many more, and every pair of the line on
  threat entries, which names four.
- **`--counts`** — one line with the live items and the open questions, an open `Need not decided` among them, for a play-back or a report to copy.
- **`--repo '<slug>=<clone>@<commit>' --cited`** — a list of its own and none of the finds: each `<path>:<line>` cited, with
  the line of the document and the first words that stand there. **Hold each against the sentence that cites it**: the script
  tells a line that is blank, gone or moved, and never one that says something else than is claimed of it.
- **`--base '<copy>' --replaced`** — a list of its own and none of the finds: the text each item changed, gone or no longer live
  since held in that copy, in the form a session file takes, so that nobody copies old text by hand.

No line means nothing found. A line that ends `since the copy before` is the list of `--changes`, and no finding; a line
`not checked: <what> (<why>)` is none either: say it in the report. Each other line is `<file>:<line>: <what>`, without
the line's number where something is gone; an id cited in several places is one line, the other places behind it:

- **BLOCKER** — an id given twice; an item or a frontmatter key that is gone; a not-live item whose text is not what the
  copy before held; a changed Where or Answers.
- **MINOR** — a number missing in a series; more than one `shall`; what *Test strategy* does not name, which `design-format`
  keys to seams and not to criteria; an id that is the PRD-level specification's; and, in a PRD or an ARD, a `[[KEY]]` with no
  folder, whose Epic can still be cut.
- **To be read, one time** — `<n> of <m> points of ## <section> cite no line of code`, of an ARD: read each point it names. One that says
  how the code is today, and where a third party's behaviour was not looked up or tried, lacks its source → **BLOCKER**. One that says something is not there has its source in the search it names: what was
  searched for, and where. One on what will be, or on a decision, needs none. A line that such points alone leave stays without a word.
- **To be read, and no finding yet** — `names <id>`, with or without `of <document>`, `, which <id> replaced`, `which was superseded` or
  `which was withdrawn`: true of a mention of what was too. Read each place it gives. One that takes the old item for what holds today → **MAJOR**; one that tells what was before is
  right, and needs no word.
- **MAJOR** — every other one. A line that says `<n> threat entries answer threats that <model> does not hold live` is one finding
  and no question for each: a revised model ends many at once, and `/dev-workflows:design`'s threat review takes them up together.

**A line can be wrong**: read the place first, and where the document is right leave it as it is, with a word why — a
file in a repository nobody passed, a criterion that a section takes in other words.
**A run mends what it caused**: a line on what it wrote or changed, and a citation of an item it replaced. Every other line of a
document merged before, one the script gives on that copy too, is named in one line with the count of them. Never change an
item that copy held as it stands because of a line alone: its id is cited elsewhere. Where the script runs again after an
edit, hold its lines against the last ones without their line numbers, those behind `(and` too, which every edit above them
moves: what is left is new, and so is a line that names more places than before. Any exit but 0, and a Python that does
not start, is a check that did not run: read the top of the script, its docstring, which lists every check, and make those
of the kind by reading.

**A fixed line is no finding, of the script or of any check below.** In an Epic file, a specification and a design, a list item that opens as one of the nine lines of `workflows-core:epic-requests` §1 is what two Epics say to each other about a request or a need. Its words, a key or an ID in them included, are repeated from the other Epic's document and stay as they are. The script passes over these lines by itself; discard each hit in one that a `grep` of this file gives, the placeholder scan's and the auto-link collision's among them, and never mend one here. **One thing counts**: a `- [ ] Need not decided: …` without a tick is an open question, in whichever section of a specification or a design it stands, and the script adds it to the count that it holds against the header.

What it does not judge stays with this file and with the reviewer: whether a sentence that cited an old id is as
true of the one that replaced it, whether a row, a test or a source fits its criterion, whether a new item overlaps
an old one.

## Universal checks (every artifact)

1. **Placeholder scan** — `grep -nE "\b(TBD|TODO|FIXME|XXX)\b|<[a-z][a-z0-9 _./,'()-]*>" '<file>'`. Any hit →
   BLOCKER (a shipped artifact carries no placeholder). Does NOT flag `[NEEDS CLARIFICATION: …]` or
   `- [ ]` open questions — those are counted per-artifact below. The class takes an apostrophe, a
   comma and parentheses because a placeholder written as a phrase — `<the service's dev port>`,
   `<value, e.g. 30>`, `<port (dev)>` — is still one: without them, one reached three Epics of a live
   run. **Do not widen it to "anything up to `>`".** That was measured on a live specs tree and caught
   `<the ISBN>` in an API template — `?isbn=<the ISBN>`, the notation an ARD's Rule and an Epic's
   criteria use for a request's parameter — which this pattern leaves alone, its class holding no
   capital letter; the absent `:` keeps a markdown autolink (`<https://…>`) out as well.
   **Inside code, the `<…>` half reads only what code cannot be.** Code is literal by the author's
   own markup — `<fieldset>`, `EventEmitter<number>`, a `<b>` fixture, a design's decision written as
   a code block — so: a `<…>` hit inside a **fenced block** is discarded; one inside an **inline code
   span** is discarded where its content is a single token (`<fieldset>`, `<n>`) and kept where it
   holds a space — `` `<path or glob>` `` is a template slot left unfilled, the shape `design-format`'s
   own *Pieces* template writes, and markup or a generic type never holds one. **`TBD`, `TODO`,
   `FIXME` and `XXX` are flagged everywhere**, code included: a `// TODO` in a design's code block is
   work left undone. Without the fenced-block exclusion a block that *is* the decision could never
   reach zero BLOCKERs. **A display format with a variable part** — a count in a label, a parameter
   in a URL — goes in inline code with a one-token slot (`` `(<n> ratings)` ``) or names the variable
   in words ("the rating count in parentheses"); bare in prose, it reads as a placeholder and is
   flagged.
2. **Identifier integrity** — the script's, for the kinds it reads. For any other artifact with an ID series, the numbers form a
   contiguous run from the scheme's base with no duplicates. A duplicate → BLOCKER; a gap → MINOR.
3. **Required-section presence** — every mandatory heading listed for the artifact is present, as a line
   of its own (`sed 's/[[:space:]]*$//' '<file>' | grep -nxF '## <heading>'`): `### Scope` and
   `## Context & problem` are no `## Scope` and no `## Context`. A missing required heading → BLOCKER.

## Auto-link collision (PRD, ARD, threat-model and Epic files only)

An artifact whose body is pasted into a tracker must contain no token that tracker will auto-link. The pattern below matches the two-segment issue-key shape every common tracker links on; **it is an auto-link detector, not a key validator**, and its narrowness is exactly what makes it correct. Run:

    grep -nE '(^|[^A-Za-z0-9_-]|[a-z]-)[A-Z]{2,10}-[0-9]+\b' '<file>'

The tail of a longer dashed id, `AB-12` in `XY-AB-12`, is no hit.

For the PRD, run against the body **below the frontmatter** — `/create-prd` pastes only that, and the
frontmatter's `key:` / `ref:` / `seeded_from_prd:` / `revision_of:` legitimately carry keys.
For the ARD and the threat model, scan **below the frontmatter**. For Epic files, scan **below the frontmatter** as well —
`epic-writer` writes `kind:`, `key:` and `target:` there, and `key:` legitimately carries the Epic's
key; scanning the whole file reported that line on every Epic of a live run.

Discard a hit ONLY when it is a deliberate tracker reference: inside a wikilink (`[[KEY-123]]`), inside
a markdown link (link text or URL), or inside a fenced code block. Inline code (`` `KEY-123` ``) is NOT excluded and IS flagged.
Classify every surviving hit into exactly one of four branches, and name the branch in the finding — the taxonomy is not exhaustive by assumption, so a hit that fits none of the first three belongs in the fourth:

1. **A requirement ID** (`US`/`AC`/`SM`/`SMC`/`UC`/`FR`/`AD`/`TH` prefix) → **BLOCKER**; convert it to `[PREFIX#N]`. Mechanical, so inline-fix it under the standard pre-lint contract.
2. **A specs-tree key** → **BLOCKER**. Extend the hit over every `-<digits>` segment that follows it — the grep matches only two segments, so on `ACME-90-01` it reports `ACME-90` — and resolve that whole key with `workflows-core:addressing`'s `resolve-key` (`Skill(skill: "workflows-core:address", args: "")` for `resolve-key`; resolution against the tree, never a pattern). `found` puts it in this branch; `absent` sends it on to branch 3 or 4, save a key the document's own sources name as planned — a seed, an Epic plan, a sibling PRD — which belongs here too, the finding naming that source; `ambiguous`, and `misnamed` — a folder named outside `workflows-core:addressing` §2's class, which it reads nothing of — are each reported with the hit and never stop the run, since pre-lint never hard-stops. A key in this branch is wrapped as `[[KEY]]`, the whole key, the specs tree's own traceability form (`workflows-core:doc-structure-conventions` §1). Mechanical — the resolution, or that source, is the confirmation — so inline-fix it, each hit where it stands: a replacement over the whole file also reaches a key inside a link, its address included, and breaks it. Where the hit sits in inline code, which a wikilink cannot enter, take the key out of the span and write the wikilink beside it.
3. **A real tracker ticket** (a key in a project that actually exists, and resolving to no specs folder) → **BLOCKER**; wrap it as `[[KEY-123]]` so a tracker and a wiki-style importer both read it as the deliberate reference it is. Not mechanical — confirm the key with the author before wrapping.
4. **None of these — a standards, protocol, or algorithm reference** such as `ISO-8601`, `RFC-8446`, `TLS-13`, `SHA-256`, or `HTTP-2` → **MINOR**; leave the token **exactly as written** and report it. It is correct prose that happens to match the grep, so there is nothing in the artifact to fix. NEVER rewrite it as `[PREFIX#N]` and NEVER wrap it in a wikilink — `[[ISO-8601]]` is a dangling link to a ticket that does not exist, and the inline-fix clauses of branches 1 and 2 do not reach this branch. If a tracker project genuinely shares the prefix, that is the author's call to make, never the linter's.

The ARD is not itself pasted anywhere, but `epic-writer` copies its `AD` references into Epic
drafts, which are. Catching it at the source is cheaper than catching it downstream.
The threat model is not pasted anywhere either. It is checked because it can name another folder's key — on an Epic-level model, an inherited decision's or threat's — which the specs tree writes as a `[[KEY]]` link, and because its own ids keep the `[TH#N]` form.

## PRD — `prd.md` (`/create-prd`; format `prd-format.md`)

- Required headings: `## Problem`, `## Goal`, `## Target audience`, `## User Stories`,
  `## Acceptance Criteria`, `## Scope`, `## Success Metrics`.
- **A story id repeated as a `### [US#N]:` heading under `## Acceptance Criteria` is the usual duplicate**, and renumbering is the wrong fix for it: name the fix in the finding — group that story's criteria under a `**For [US#N] — <title>**` label line (`prd-format.md` § Spine) — and, where this run wrote the heading, make it inline. A mechanical fix renumbers only a duplicate this run introduced, never an id the PRD already carried.
- Report the count of open questions, the `- [ ]` lines under `## Assumptions & open questions` (a relentless-grilled PRD should converge to 0; >0 → MINOR). A `[NEEDS CLARIFICATION: …]` anywhere in the PRD (`grep -nF '[NEEDS CLARIFICATION' '<file>'`) → MINOR: it is `idea.md`'s marker, and what it asks is written as such a line (`prd-format.md` § Adapt-in menu).
- **Requirement rows — only where the caller hands their ids** (`/create-prd` and `/update-prd` on a BRD slice: each `[BR#n]` it builds). Each is on the `Traces to:` line of a live story, one marked neither superseded nor withdrawn (`grep -nE '^[[:space:]]*Traces to:' '<file>'` prints the lines, one in a code block or a comment being none, and `grep -E '^[[:space:]]*Traces to:' '<file>' | grep -oE '\[BR#[0-9]+\]' | sort -u` the ids on them); or is named by its id under `## Assumptions & open questions`; or is among the ids the caller says its final report names, which it says on a `--lean` PRD alone. One that is none of these → MAJOR, naming the row. With no ids handed over nothing is checked.

## ARD — `ard.md` (`/create-ard`; format `ard-format.md`)

- Required headings: `## Context`, `## Grounding findings (architecture as-is)`,
  `## Architecture decisions`, `## Cross-repo / component approach`, `## Stack & invariants`,
  `## Edge cases & risks`, `## Open questions`, `## Deferred`.
- The script reads the series, the four fields of a decision, the markers and the contract rows. With `--base`, a decision the `prior_ard` copy already held without its `**Alternatives:**` is no finding.
- **Contracts — only when the frontmatter `components:` has two or more `kind: code` entries** (an entry's `kind` defaults to `code`) (`${CLAUDE_PLUGIN_ROOT}/references/components.md` §5). `## Contracts` is then a required heading (missing → BLOCKER), with `### Schema ownership`, `### Versioning and compatibility` and `### Landing order` under it (a missing one → MAJOR). A row whose `AD` names a decision that is not there is a BLOCKER. With fewer than two code entries `## Contracts` is not required, and its absence is not reported.

## Threat model — `threat-model.md` (`/create-ard`; format `${CLAUDE_PLUGIN_ROOT}/references/threat-model-format.md`)

- Frontmatter `kind: threat-model` (else MAJOR).
- Required headings: `## Scope`, `## Not considered`, `## Threats`.
- A threat's Threat line holds `attacker:`, `action:` and `asset:` (a missing one → MAJOR). Its `- **Category:**`, where it is not `—`, is one of `S`, `T`, `R`, `I`, `D`, `E` (else MINOR). The script reads the five fields, an empty Category or CWE being written `—`, and their order.
- A live block — one carrying neither `**Superseded by:**` nor `**Withdrawn:**`, each counted only as its own list item at the start of a line (`- **Superseded by:**`, `- **Withdrawn:**`) and never where it is written inline inside another field's text — has a Disposition opening `Mitigated by `, `Deferred to design: ` or `Accepted — ` (else MAJOR); a `Mitigated by ` one does not hold both `; the rest deferred to design: ` and `; the rest accepted — ` (else MAJOR: format §4's *One remainder, whole*); a `Deferred to design: ` or `Accepted — ` one holds neither (else MAJOR: format §4's *No marker in the second or third form's own text*, since a reader reads such a Disposition by its opening alone, so the rest it seems to defer or accept is neither — and an `Accepted — ` one, read as wholly accepted, leaves no design asked about the rest it seems to defer, so this advisory check flags it ahead of `product-workflows:ard-reviewer`, which blocks it, as it flags a faulted review date below). An acceptance — an `Accepted — ` Disposition's text after `Accepted — `, or a `Mitigated by ` one's accepted rest, its text after `; the rest accepted — ` (format §4, *An acceptance*) — holds a non-empty owner and a non-empty reason, `; `-separated as the format writes them, then a review date that is not faulted: the text after its last `; review by ` is, whole, a calendar date `YYYY-MM-DD` (else MAJOR). A reader takes an acceptance faulted for its review date alone as keeping its form (format §4, *A faulted review date*), so this advisory check flags the date on the model a run writes, ahead of `product-workflows:ard-reviewer`, which blocks it.
- On a live block, the script reads each decision pair and makes the staleness check of `${CLAUDE_PLUGIN_ROOT}/references/threat-model-format.md` §6 against the ARD files beside and above the model. A pair's ARD file, where it is not `ard.md`, is, whole, in `workflows-core:addressing` §2's class of a folder's name — the class `workflows-core:ard-resolution` holds an area file's name to — tested as that section tests one: checked as text for a `'`, then handed, as one single-quoted argument, to its program, `Skill(skill: "workflows-core:address", args: "")` for `class`, in the class only where it exits 0 (else MAJOR).
- Where a `**Superseded by:**` line is new — the run holds no prior copy of the model, or the prior copy's same `[TH#N]` block does not carry it — the `[TH#M]` it names is live (else MAJOR). An older line may name a threat since superseded or withdrawn in turn: the format never rewrites it, and a reader follows the chain.
- A `### [TH#N]` heading under `## Inherited threats` → MAJOR: an inherited threat is written as a bullet, so that neither this model's `[TH#N]` series nor its lineage items count it.
- `## Answered when sent back` (format §11), where the model holds it, is checked for nothing: its bullets are the run's record of answers, no threats, and a `[TH#N]` one cites is a reference (the ID-series rule above). Its keys stand in the wikilink form, which the auto-link check discards.
- Of this block's findings, inline-fix only a duplicate `[TH#N]` this run introduced, under the opening's inline-fix contract; every other finding of this block goes back to the author.

## spec — `specification.md` (`/specify` and `/update-spec`; format `specification-format.md`)

- Required headings: `## Problem statement`, `## Scope`, `## User stories`; header fields
  `- **Published**:` and `- **Open questions**:`.
- The rest is the script's: the three series, the markers' form, the header's count of open questions, a happy-path
  and a negative test case for each live criterion, and one `shall` in each.

## Epic — per-Epic file (`/epics`; template in `product-workflows:epic-writer`, NOT a `*-format.md` doc)

- Required headings per Epic file: `## Goal`, `## Business value`, `## Scope`, `### In scope`,
  `### Out of scope`, `## Acceptance criteria`, `## Independent Test`, `## Dependencies`, `## Covers`,
  `## Suggested stories`, `## References`.
- Acceptance criteria are Given/When/Then bullets (`grep -nE '^- Given .*, when .*, then ' '<file>'`;
  a `## Acceptance criteria` section with zero G/W/T bullets → MAJOR).
- `[NEEDS CLARIFICATION: …]` count ≤ 3 per Epic (`grep -oF '[NEEDS CLARIFICATION' '<file>' | wc -l`;
  epic-writer cap; >3 → MAJOR).
- `## Covers` references parent-PRD IDs in bracketed form — any series `prd-format.md` § Changing a
  requirement lists (`[US#N]`, `[AC#N]`, `[SM#N]`, `[SMC#N]`, `[UC#N]`, `[FR#N]`), and, where `/epics`
  folded in a PRD-level specification, its `[Uxx]` and `[Uxx/ACxx]` ids; Epics do not mint their own
  criterion IDs.
- A `_coverage.md` file is present in the output dir.
- Refined Epic files (from `/epics` refinement mode — `EPIC-<EPIC-KEY>-<eslug>/epic.md`, the keyed
  folder and keyless filename `epic-writer` writes; never `<EPIC-KEY>.md`, which that agent forbids)
  carry a `## Scope` with real in/out bullets (not just the summary).

## design — `design.md` (`/design`; format `design-format.md`)

- Required (core) headings: `## Context & problem`, `## Requirements coverage`,
  `## Architecture & components`, `## Interfaces / contracts`, `## Test strategy`, `## Out of scope`,
  `## Open questions`; header field `- **Open questions**:`.
- Scaled sections `## Seams`, `## Data flow`, `## Error handling & edge cases`, `## Risks & mitigations`,
  `## Migration / rollout / backward-compatibility`, `## Observability & release verification` are
  present for MODERATE+ **or** replaced by a
  one-line `_N/A — <why>_`; a MODERATE+ design missing `## Seams` with no `_N/A_` → MAJOR.
- Report the `- [ ]` count under `## Open questions`, and each open `Need not decided` of the whole design with it (design-format requires 0 to hand off — the
  design-reviewer enforces the hard block; pre-lint only reports it).
- **Coverage** — the script names each live criterion of the specification beside the design that *Requirements coverage*, *Test
  strategy* or *Observability & release verification* does not name, where that section names criteria at all, and a test case left out
  beside others of its criterion. Where a line of the section takes it in words the script could not read, the finding falls.
- **Unscoped `kubectl` operational command** — a rollout, a rollback step or a runbook that restarts,
  deletes or scales every workload of a kind in a namespace, where it meant one:

      grep -nE 'kubectl( +(-n|--namespace)( +|=)[^ `|;&]+)* +(rollout +restart|delete|scale)( +[a-z][a-z.]*)?( +(-n|--namespace)( +|=)[^ `|;&]+| +(--all|--all-namespaces|-A)| +--replicas=[0-9]+)* *($|[`|;&#\\])' <file>

  A hit is a command that names at most a resource kind and otherwise only a namespace, `--all` or a
  replica count — no resource name, no `-l`/`--selector`, no `-f`. Each → **MAJOR**, advisory: quote
  the line and ask the author to name the resource or a selector. Unlike the placeholder scan, this
  one reads code blocks too, where such a command is usually written; a namespace flag before the
  verb, a trailing `#` comment and a `\` line continuation are matched, and a command split across
  lines with its resource on the next line is not — read those by hand. Never inline-fixed: which
  resource was meant is the author's to say. A `kubectl get` or any other read-only verb is outside
  the pattern.
- **`## Threat review` (`design-format.md` section 15) — only where the draft holds a line `## Threat review` outside any fenced block.** The section runs from that line to the next `## ` heading outside a fenced block, or the end of the file; an entry runs from its `### [DT#` heading to the next `### ` or `## ` heading. Each finding of this group is MAJOR, save a missing Disposition and a dash-form id, which are BLOCKER.
  - The section holds a `- **Models read:**` line.
  - Every `### [DT#` heading carries the colon after its `]`. The script reads the numbering, the six fields and their order; a missing Disposition is a BLOCKER.
  - The Answers value, the text after `- **Answers:** `, matches `^(\[\[[^]]+\]\] \[TH#[0-9]+\]|—)$`.
  - The Disposition value, the text after `- **Disposition:** `, matches one of `^Mitigated — Rule: \S`, `^Not this design's — (answered in \[\[[^]]+\]\] design\.md$|the interface it attacks is not built by this design: \S|does not arise: \S)` and `^Returned to the architect — \S`.
  - On a live entry — one with no `- **Withdrawn:**` list item at the start of a line — whose Disposition opens `Mitigated — Rule: `, the Test value is not `—`.
  - The section holds no `- [ ]` line.
  - An entry id written with a dash in place of its `#`, bracketed or bare, anywhere in the draft → BLOCKER.

  A design never enters the *Auto-link collision* check, whose scope is PRD, ARD, threat-model and Epic files, so `DT` is not among that check's requirement-ID prefixes.
- **Bound `[DT#N]` entries — wherever the caller hands a prior design's path**, whether or not the draft holds a `## Threat review` section: the script's, with that path as its `--base`. A bound entry is never renumbered or deleted, and one whose Where or Answers changes is a new entry.
