# Workflow overview

`docs-workflows` carries the documentation tail of the pipeline the companion `product-workflows` and `dev-workflows` plugins drive. Every command it ships is shown below. The spine is short: once a Product Requirements Document's Epics are implemented and merged and the Product Engineer's conformance check of the PRD is settled, [`/docs-workflows:document`](commands/document.md) writes the product documentation and [`/docs-workflows:release-notes`](commands/release-notes.md) drafts the note that announces it.

Before that spine can run at all there has to be a documentation repository, and [`/docs-workflows:docs-init`](commands/docs-init.md) is the cold-start command that creates one — a portal skeleton that builds, serves, lints and carries a profile — running [`/docs-workflows:docs-brand`](commands/docs-brand.md) inline as one of its own phases. [`/docs-workflows:docs-profile`](commands/docs-profile.md), `/docs-workflows:docs-brand`, and [`/docs-workflows:docs-serve`](commands/docs-serve.md) also stand alone outside the spine — setup utilities reached at any point: the first teaches `/document` what an existing documentation repository looks like, the second extracts a logo and a rough colour pair from the product's own code and applies them to the docs site, and the third runs that repository's own dev server so you can look at it.

Between the cold start and the spine sits [`/docs-workflows:docs-audit`](commands/docs-audit.md), which answers what the portal is still missing: against a documentation repository that already exists, it reads the code repositories the profile records and the specs tree, and writes a coverage grid and a prioritised backlog into that repository to be worked through — so it runs after `/docs-init` on a fresh portal, and at any later point on one that has been filling up. [`/docs-workflows:docs-write`](commands/docs-write.md) works through it a unit at a time: it drafts a unit's page from that unit's evidence and commits the page with the unit's move to `drafted`, leaving the page's verification to [`/docs-workflows:docs-verify`](commands/docs-verify.md), which walks a user page with you or reads an engineering page's claims in the code, and commits the page with the unit's move to `verified` — or, for a page it cannot verify, such as one holding a claim only another role can observe, to a person. For a how-to or a tutorial, [`/docs-workflows:docs-capture`](commands/docs-capture.md) can come first: it records the process as a person performs it — in the session, one question per step it derives from the product's code, or from a folder of screenshots they prepared — and commits a walkthrough of it with the unit's move to `captured`, from which `/docs-write` drafts the page.

Once pages are finished, [`/docs-workflows:docs-drift`](commands/docs-drift.md) lists the ones whose recorded sources have changed since, and each release version's *What's new* page whose release-notes drafts have changed, for a person to look at again. The person marks a wrong page `stale` in the backlog, and `/docs-verify` then checks it again — or, for a *What's new* page, `/docs-write` puts it together again.

The ▶ node, outlined in red, is where the documentation flow starts: `/docs-workflows:docs-init`, for a project with no documentation repository yet.

```mermaid
flowchart TD
    subgraph UP["Upstream — in the product-workflows and dev-workflows plugins"]
        implement["/dev-workflows:implement"]:::dev
        conformanceprd["/dev-workflows:conformance (PRD)"]:::dev
        createprd["/product-workflows:create-prd"]:::prod
        createard["/product-workflows:create-ard"]:::prod
    end
    subgraph EARLY["PM — an early draft"]
        rnpm["/docs-workflows:release-notes (early draft)"]:::docs
    end
    subgraph DOCS["Dev — documentation & release notes"]
        document["/docs-workflows:document (keyed)"]:::docs
        rndev["/docs-workflows:release-notes (final)"]:::docs
    end
    subgraph COLD["Cold start — a project with no docs repository"]
        init["▶ docs start — /docs-workflows:docs-init"]:::docs
    end
    subgraph PLAN["Plan — what the portal is still missing"]
        audit["/docs-workflows:docs-audit"]:::docs
    end
    subgraph MANUAL["Implement the backlog — capture, drafting, verification and the look back by command, the rest manual today"]
        docscapture["/docs-workflows:docs-capture"]:::docs
        docswrite["/docs-workflows:docs-write"]:::docs
        docsverify["/docs-workflows:docs-verify"]:::docs
        docsdrift["/docs-workflows:docs-drift"]:::docs
        units["Manual: select unit, write, verify and publish"]:::manual
        direct["/docs-workflows:document (direct — optional prose help)"]:::docs
    end
    subgraph SETUP["Anytime — setup utilities"]
        profile["/docs-workflows:docs-profile"]:::docs
        brand["/docs-workflows:docs-brand"]:::docs
        docsserve["/docs-workflows:docs-serve"]:::docs
    end

    implement -->|"every Epic merged, after the PE's PRD run — implementation.md"| document
    conformanceprd -.->|"action: once settled — the PE, every Epic merged"| document
    conformanceprd -.->|"_conformance.md — recorded decisions, taken without asking"| document
    conformanceprd -.->|"_conformance.md — recorded decisions, taken without asking"| rndev
    implement -.->|implementation.md — diff grounding on| rndev
    createprd -.->|prd.md, before any spec or design| rnpm
    createprd -->|prd.md| rndev
    document -.->|next step, not an input| rndev
    init -.->|call: inline unless --no-brand| brand
    init -->|"source_repos[] in the profile"| audit
    createard -.->|ard.md| audit
    rndev -.->|release-notes.md| audit
    rndev -.->|"release-notes.md, a release unit's drafts"| docswrite
    audit -->|.dev-workflows/docs-backlog.yml| units
    audit -->|"a unit of .dev-workflows/docs-backlog.yml"| docswrite
    audit -->|"a missing how-to or tutorial unit of .dev-workflows/docs-backlog.yml"| docscapture
    docscapture -->|"a captured unit and its walkthrough"| docswrite
    docswrite -.->|"a drafted page /docs-verify cannot verify — verify it by hand, then publish"| units
    docswrite -->|"a drafted page, its unit moved to drafted"| docsverify
    docsverify -.->|"a verified page, its unit moved to verified — publish it"| units
    docsverify -.->|"claims unresolved — blocked_by [claims-unresolved] committed: edit the page or its source, or verify it by hand"| units
    units -.->|action: optional prose edit| direct
    direct -.->|edited pages — unit tracking stays manual| units
    units -.->|action: periodic --refresh| audit
    units -.->|"finished pages, on a cadence"| docsdrift
    docsdrift -.->|"the pages a source change may have made wrong — look at each"| units
    units -.->|"a wrong page, its unit marked stale"| docsverify
    units -.->|"a What's new page, its unit marked stale"| docswrite
    init -->|.dev-workflows/docs-profile.yml| docsserve
    profile -.->|.dev-workflows/docs-profile.yml| document
    profile -.->|.dev-workflows/docs-profile.yml| audit
    profile -.->|dev_servers block| docsserve
    brand -.->|preview the branded site| docsserve
    document -.->|"its pull request, once you merge it — as after every branch pushed here"| aftermerge["/workflows-core:after-merge — after you merge"]:::core

    classDef prod fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
    classDef dev fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef docs fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef manual fill:#f3f4f6,stroke:#6b7280,color:#1f2937,stroke-dasharray:5 5
    classDef core fill:#ede9fe,stroke:#6d28d9,color:#4c1d95
    classDef entry stroke:#dc2626,stroke-width:3px
    class init entry
```

Five nodes are drawn for continuity and are not this plugin's commands: `/dev-workflows:implement` and `/dev-workflows:conformance` ship in the companion `dev-workflows` plugin, `/product-workflows:create-prd` and `/product-workflows:create-ard` in the companion `product-workflows` plugin, and `/workflows-core:after-merge` in `workflows-core`, and each is documented there. That last one is for you to type once you have merged a pull request that a command here opened. It checks the merge, brings the documentation checkout back to its default branch, and deletes the merged branch on your machine. Every command here that pushes a branch names it; the diagram draws it once, from `/document`. `/document` reads what `/implement` and `/dev-workflows:fix` recorded, and it is the Product Engineer's `/dev-workflows:conformance` of the PRD that offers it, once every Epic has merged and that run's decisions are settled; `/implement` offers it only after that run. The two dashed `_conformance.md` edges are the records `/dev-workflows:conformance` writes, which both documentation commands read: each record in scope — the PRD's, and each Epic's, whose decisions stay a Dev's proposals until the PE rules on them — read from your specs checkout. A decision recorded there on a requirement — save one on a Rule of a design's threat review, a threat mitigation the design settles, which neither command takes — is taken without asking you again: a claim whose entry says *fix the code* is left out, since the fix has not landed, and one whose entry says *amend the document* or *accept* describes what the code does. `/document` takes one only for a discrepancy it still finds in the code; `/release-notes` follows each open entry without re-checking the code. Neither drafts a bug report or holds the release for a decision so taken, and each report names every entry it took.

**`/release-notes` is drawn twice** because it runs at two moments: an early draft from `prd.md`, before any specification or design, and a final note once the Epics are implemented. It reads nothing `/document` writes — its inputs are `prd.md`, the Epic folder an Epic address names, its own earlier notes, `/dev-workflows:conformance`'s `_conformance.md` records where there are any, and `implementation.md` where diff grounding is on — so the edge between the two documentation commands is the order `/document` suggests, not a handover.

**The gray backlog step is manual, not an installed command.** Four commands drawn beside it take parts of it:

- [`/docs-write`](commands/docs-write.md) selects an actionable unit, drafts its page, writes the page's `unit:` and the backlog's `page_path` and `status`, and commits them together. Where you marked a release version's *What's new* page `stale`, it puts that page together again from its drafts.
- `/docs-capture` takes a `missing` how-to or tutorial unit and captures its process as you perform it: in the session, asking you each step it derives from the code and writing each answer into the unit's record, or from a folder of screenshots you prepared outside the repository. It turns your account into a walkthrough you confirm step by step, and commits it with each screenshot kept in the repository, the record and the unit's move to `captured`, for `/docs-write` to draft the page from. An interactive capture that ends before then commits its record alone, and the next run on that branch resumes it.
- `/docs-verify` takes a unit that is drafted, or whose page you marked `stale`. It walks a user page with you from a walkthrough it composes or extends, or reads an engineering page's claims in the code and its decision record, applies the answers you give or the readings you take, and commits the page with the unit's move to `verified`. Where a claim does not resolve, it commits the record of why, `blocked_by: [claims-unresolved]`, and leaves the unit at the status it had. Where a walk does not finish, it commits the walkthrough with your answers for its next run to take. With `--prepare` it commits a user page's walkthrough, stamped, with a checklist printed for a walk outside the session, whose answers its next run takes.
- `/docs-drift` lists the finished pages whose recorded sources have changed since each was read against them, and the *What's new* pages, drafted ones too, whose drafts have changed.

**What stays manual:** verifying a page `/docs-verify` cannot, such as one holding a claim only another role can observe; publishing any page; looking at each page `/docs-drift` lists, and marking the wrong ones `stale`; and every step for a page written any other way. [The documentation route](docs-workflow.md) says how to select the unit, write its page, maintain those fields, verify its claims and publish it. `/document` direct mode can help with a described edit, but neither mode reads the backlog or manages those fields. The return edge to `/docs-audit --refresh` is a periodic coverage check, not a substitute for verifying the page.

**One command name here collides with a Claude Code built-in of the same name: `/release-notes`.** Typing the bare form reaches Claude Code's own command instead of this one, so use the qualified `/docs-workflows:release-notes`. `/document`, `/docs-init`, `/docs-audit`, `/docs-write`, `/docs-capture`, `/docs-verify`, `/docs-drift`, `/docs-profile`, `/docs-brand`, and `/docs-serve` are not known to collide today, so the rest work either way, and the diagram above spells out the qualified form throughout because that form always works.

## The two modes of `/document`

`/document` is one command with two modes, selected by its first argument token, and the difference between them is the whole shape of the run.

| Mode | Selected by | What it does | Gates |
|---|---|---|---|
| Keyed | a positional address — a key, or `@<path>` naming a folder in the specs tree | Reads the resolved PRD folder, resolves the repos its implementation record and commit scan name, summarises the refs they record in parallel, locates write targets, plans, writes | Style check, then an Opus `doc-reviewer` review |
| Direct | no positional address — free text, an `@file` that holds your request, or a plain directory | A one-shot prose edit on what the request names: `@file` is the request, not the page to change | Style check only — no reviewer, and Phase 3 creates no branch and no commit of the edit |

A change that touches both code and docs is `/dev-workflows:implement`'s, not either mode of this command.

## Where each command writes

**In the documentation repository.** *Asks to push* means one question at the end: it pushes the branch and, on GitHub or GitLab, opens the pull request, [as a draft](commands/document.md#a-draft-pull-request) where a blocking problem is left; elsewhere it prints the text for you to open one. No command merges.

| Command | Writes | Commits | Pushes |
|---|---|---|---|
| `/docs-init` | the page skeleton, the build configs, `.vale.ini` and its vocabulary, the CI workflow, the profile | once, on a branch of its own; in a repository that had no commit, an empty first one on `main` before it | asks; that `main` goes first |
| `/docs-brand` | theme colours, CSS variables, the logo and favicon | once, on a branch of its own; under `--inline`, in `/docs-init`'s commit | asks |
| `/docs-profile` | `.dev-workflows/docs-profile.yml` and, where you agree, lines in `CLAUDE.md` | once, on a branch of its own; inline, on `/document`'s | asks; inline, `/document` does |
| `/docs-serve` | its record of running servers, and where nothing ignores that yet, a line in `.git/info/exclude` | never | never |
| `/docs-audit` | `.dev-workflows/docs-backlog.yml`, and the profile's `source_repos[]` where it was absent | never: you commit both, and `/docs-write`, `/docs-capture` and `/docs-verify` start only then | never |
| `/docs-capture` | a walkthrough under `.dev-workflows/walkthroughs/`, its screenshots, an interactive capture's record under `.dev-workflows/records/`, the unit's move to `captured` | once, on a branch it cuts or continues; an interrupted interactive capture commits its record alone | asks |
| `/docs-write` | a page for each unit, its navigation, the unit's move to `drafted` | once per unit, on a branch it cuts or continues | asks |
| `/docs-verify` | the verified page, a user page's walkthrough and images, the unit's move to `verified` | once, on a branch it cuts or continues; where a claim does not resolve or a walk does not finish, a record of that alone; with `--prepare`, the walkthrough alone | asks |
| `/docs-drift` | nothing | never | never |
| `/document`, keyed | pages, and on a scaffolded repository the generated `nav:` blocks | once, on a branch of its own, unless you choose no branch at the plan | asks |
| `/document`, direct | the edit you described | never | never |

- **A unit that does not commit** — a build still failing, a review finding you defer — leaves its files under `.dev-workflows/unfinished/`, never deleted. [`/docs-write`](commands/docs-write.md), `/docs-capture` and `/docs-verify` each say on their page what stays where, and the report names each file.
- **The profile** may also lose a credential an earlier release recorded in it. Any command that reads it can do that, and leaves the change for you to commit.
- **A pull-request draft** is printed in the report, never written to a file of the repository.

**Elsewhere:**

- **`$SPECS_PATH`** — session bookkeeping, and the drafts a run leaves beside a PRD:
  - **Bookkeeping**: the cost, feedback and follow-up entries that `/document`, `/release-notes`, `/docs-init`, `/docs-audit`, `/docs-write`, `/docs-capture`, `/docs-verify`, `/docs-drift` and a standalone `/docs-brand` run emit ([Session cost](reference/session-cost.md), [Session feedback](reference/session-feedback.md)), and the resume pointer keyed `/document` and `/release-notes` write ([Resume and checkpoints](reference/resume-and-checkpoints.md)). `/docs-profile` and `/docs-serve` write nothing here, and nor does an `--inline` `/docs-brand` run, whose cost belongs to its caller's entry.
  - **Drafts**: `/document`'s `pr-draft.md` and `<KEY>-implementation-gaps.md`, committed with the bookkeeping at the run's end. A screenshot `/document` stages there for you to upload is kept out of `git status`.
  - **`/release-notes`' `release-notes.md`**, the one deliverable any of the eleven writes there: that run hands it off by pull request, on a `prd/` branch, behind your consent. It lies in the PRD folder, the draft appended under the release version's heading and the section its change type selects. It is the authored body only: whoever publishes it adds any identifiers or wrapper their publishing process needs. The run writes nothing in a docs or code repository.
  - **Where a run has no PRD to attribute to** — `/docs-init`, `/docs-audit`, `/docs-write`, `/docs-capture`, `/docs-verify`, `/docs-drift`, a standalone `/docs-brand`, and `/document` in direct mode — its cost and feedback go under `documentation/<docs-repo-slug>/`, one folder for each docs repository, and its follow-ups stay in its report.
  - **Where nothing is committed**: a run that found the specs checkout on a detached HEAD writes these files and commits none. One that found `$SPECS_PATH` misplaced or its environment changed commits none either, and keeps its cost and feedback in its output. Where the PRD folder cannot be written, `/document` and `/release-notes` ask for another directory for their drafts.
- **Your capture folder** — `/docs-capture` reads the folder you prepared and, where you approved the draft it made of your numbered screenshots, writes `notes.md` there, once, and never over another file.

## Sources of truth

- **The PRD folder** is what a keyed run reads: the Product Requirements Document itself, plus the implementation record and commit scan that name the diffs to summarise. See [Getting started](getting-started.md) for what has to be in place before a keyed run works at all.
- **The resolved docs profile** is what tells `/document` where a page belongs, what frontmatter it carries, and how to verify the render. The repository's own profile first. Where it has none, a repository shaped like the plugin's own example takes the bundled default, and any other is profiled there and then, on the same branch as the pages; cancel that and the run stops.

See the [documentation index](README.md) for the per-command pages and the agent, reference and environment inventories.
