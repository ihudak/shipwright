# product-workflows documentation

| I want to… | Go to |
|---|---|
| install this and set it up | [Getting started](getting-started.md) |
| take a customer's BRD through the route for the first time, one command at a time | [Your first BRD-route run](getting-started.md#your-first-brd-route-run) |
| look up a term a page uses before it defines it — slice, ledger, `covered-here`, `[G]`/`[V]`/`[C]` | [Glossary](reference/glossary.md) |
| understand the whole pipeline first | [Workflow overview](workflow.md) |
| know what my role is responsible for | [Roles and phases](roles-and-phases.md) |
| see all six commands of the BRD-to-PRD route as one diagram, plus the edges it hands over on, with a parameter table | [BRD workflow](brd-workflow.md) |
| make one BRD out of the PDFs, Word files and spreadsheets a customer sent | [`/brd-build`](commands/brd-build.md) |
| turn a customer BRD into a grounded inventory with every requirement allocated | [`/brd-intake`](commands/brd-intake.md), [`/prd-ground`](commands/prd-ground.md), [`/brd-split`](commands/brd-split.md) |
| have a designer's exported screens checked against the requirements, on either route | [Design screens](brd-workflow.md#design-screens) — `/workflows-core:frames`, then `/prd-ground` |
| ground an idea-route PRD's own requirements against code and design before architecting it | [`/prd-ground`](commands/prd-ground.md) |
| decide an allocated BRD's open questions without asking the wrong party | [`/brd-interview`](commands/brd-interview.md) |
| package a decided BRD for a customer whose reviewer has nothing installed | [`/brd-package`](commands/brd-package.md) |
| freeze a returned customer review into decisions and sweep what it overturned | [`/brd-reconcile`](commands/brd-reconcile.md) |
| turn a raw idea into something actionable | [`/idea`](commands/idea.md) |
| write or refresh a Product Requirements Document | [`/create-prd`](commands/create-prd.md), [`/update-prd`](commands/update-prd.md) |
| record an architecture decision | [`/create-ard`](commands/create-ard.md) |
| keep the team's architecture decisions where the next ARD finds them | [`/harvest-decisions`](commands/harvest-decisions.md) |
| promote the team's decisions to organisation ADRs | [`/promote-decisions`](commands/promote-decisions.md) |
| set up an architecture repository for a project that has none | [`/init-architecture`](commands/init-architecture.md) |
| carry accepted decisions into the architecture repository's standards, patterns, radar and glossary | [`/apply-decisions`](commands/apply-decisions.md) |
| break a PRD into Epics | [`/epics`](commands/epics.md) |
| write a specification | [`/specify`](commands/specify.md) |
| revise a merged specification, keeping its IDs | [`/update-spec`](commands/update-spec.md) |
| answer what another Epic of the PRD asks of mine, or settle a request of mine that was refused | [Requests between Epics](commands/specify.md#requests-between-epics) — `/epics`, `/specify` or `/update-spec` on my Epic |
| price a requirement set — work packages, hours by role, a range with its evidence | [`/prd-proposal`](commands/prd-proposal.md) |
| roll a BRD's priced slices into one programme proposal, with its coverage counted from the ledgers | [`/brd-proposal`](commands/brd-proposal.md) |
| read an effort proposal, or know what one guarantees before sending it | [Effort proposals](reference/proposal-format.md) |
| understand what a run cost | [Session cost](reference/session-cost.md) |

Four pages orient you before you touch a command: [Getting started](getting-started.md) installs the plugin, sets your environment variables and walks a first run on each route; [Workflow overview](workflow.md) shows the whole pipeline as one diagram; [BRD workflow](brd-workflow.md) shows the second route into a PRD — from a customer-supplied BRD to a grounded, allocated, decided inventory, back out through a customer review the plugin waits on, and on into the PRD pipeline through the BRD route — as its own diagram; [Roles and phases](roles-and-phases.md) says what each role owns and hands off. Every other page below documents one command, one shared subsystem, or — for [Agents](reference/agents.md) and [References](reference/references.md) — one whole inventory.

## Commands

- [`/prd-ground`](commands/prd-ground.md) — pin every repository you name, ground a slice's `[BR#n]` requirements on the BRD route or a PRD's own `[AC#n]`/`[FR#n]` rows on the idea route (optional and ungated there), and independently re-derive every live finding on Opus.
- [`/brd-build`](commands/brd-build.md) — optional, before `/brd-intake`: put one BRD together from a customer's files, every requirement quoted with its file and place, and what was left out listed with the reason.
- [`/brd-intake`](commands/brd-intake.md) — intake a customer BRD verbatim, with the files it links, extract its requirement inventory, and write a coverage ledger with every row unallocated.
- [`/brd-interview`](commands/brd-interview.md) — tag every open question `[G]`/`[V]`/`[C]` before it is asked, answer the `[G]`s from the findings, and record the delivery team's decisions.
- [`/brd-package`](commands/brd-package.md) — attack the decided package, then render a plugin-free customer prompt and a de-Obsidianised bundle for a reviewer with nothing installed.
- [`/brd-proposal`](commands/brd-proposal.md) — roll a BRD container's slice proposals into one programme umbrella: one line for each included slice, the work across slices, work two slices share counted once, and what became of every requirement.
- [`/brd-reconcile`](commands/brd-reconcile.md) — freeze the customer's returned answers as `[CD#n]` once an operator confirms each one, then sweep every dependent BRD and every stale cross-reference; with `--contract`, record an answer the customer already gave in a contract document, with no package.
- [`/brd-split`](commands/brd-split.md) — on a root, propose and key slices from a mandatory slicing instruction; on a slice, walk every ledger row to a recorded fate.
- [`/create-ard`](commands/create-ard.md) — author an Architecture Requirements/Decision Document for a PRD, or for one Epic inside it, grounded on the mounted code.
- [`/create-prd`](commands/create-prd.md) — turn a refined idea plus a key into a reviewed Product Requirements Document.
- [`/epics`](commands/epics.md) — break a Product Requirements Document into reviewed child Epic drafts.
- [`/harvest-decisions`](commands/harvest-decisions.md) — harvest every merged ARD's decisions into the team architecture knowledge base `/create-ard`, `/specify`, `/update-spec` and `/dev-workflows:design` ground on.
- [`/promote-decisions`](commands/promote-decisions.md) — rank the team's decisions and the ADRs teams depart from, draft the organisation ADRs the architect picks, and record the outcome on the records.
- [`/init-architecture`](commands/init-architecture.md) — set up an architecture repository: a foundation with its own checks, a radar from the project's package files, and standards from the documents you name.
- [`/apply-decisions`](commands/apply-decisions.md) — find the accepted decisions the architecture repository's chapters do not say yet, approve the edits, and settle the architecture reviews ARDs left open.
- [`/idea`](commands/idea.md) — refine a raw prompt or a markdown file — a note, a saved community post, product feedback or an existing PRD — into a one-page idea brief.
- [`/prd-proposal`](commands/prd-proposal.md) — author an effort proposal for one PRD folder: work packages, hours by package and role, and a range whose width comes from per-package confidence, with every cost driver citing a record on the specs repository's default branch.
- [`/specify`](commands/specify.md) — author an org-standard specification for one item through a relentless grill.
- [`/update-prd`](commands/update-prd.md) — refresh an existing Product Requirements Document.
- [`/update-spec`](commands/update-spec.md) — revise a merged specification in place: what moved upstream, what is wrong, its own open questions and notes, and, on an Epic, what other Epics ask of it and what became of its own requests, its IDs kept.

One step beside these ships in the companion `workflows-core` plugin: `/workflows-core:frames` indexes the design screens you put into a slice's or a PRD's `design/` folder, so that `/prd-ground` can read them ([Design screens](brd-workflow.md#design-screens)).

## Reference

- [Glossary](reference/glossary.md) — the terms these pages use, often before they define them, each in a sentence or two with a link to the page that owns it.
- [Agents](reference/agents.md) — the subagent inventory: what each helper agent does and which command calls it.
- [References](reference/references.md) — the reference-doc inventory under `references/`, grouped by concern.
- Skills — this plugin ships 0 bundled skills of its own. The `model-routing` skill every command here but `/harvest-decisions` loads at its classification step ships in `workflows-core`, alongside the classification reference it resolves.
- [Environment](reference/environment.md) — every environment variable the plugin reads, and what it configures.
- [Hooks](reference/hooks.md) — the bundled hook and what it does.
- [Model routing](reference/model-routing.md) — the task-complexity classification and model fallback chain commands apply before acting.
- [Effort proposals](reference/proposal-format.md) — the two customer-facing estimate documents: hours never money, the readiness tiers, the confidence bands, and what a cost driver may cite.
- [Session cost](reference/session-cost.md) — how a run's dollar cost is computed, attributed, and persisted.
- [Session feedback](reference/session-feedback.md) — two different signals about the plugin itself: this plugin's own automatic capture, and the companion plugin's `/workflows-core:feedback`, which logs what you tell it, and `/workflows-core:prompt*`, which captures a bad result and your correction of it.
- [Resume and checkpoints](reference/resume-and-checkpoints.md) — session hygiene: checkpointing state and resuming a long-running command.
