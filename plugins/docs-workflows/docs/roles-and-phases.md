# Roles and phases

[Workflow overview](workflow.md) shows where each command sits. This page says which role each of this plugin's commands runs in, what that role produces and hands over, and, at the end, what each cost-attribution phase means when you see it on a cost report or in a run's output.

**A command's role is fixed by the command, with one exception.** [`/document`](commands/document.md), in both its modes, [`/docs-init`](commands/docs-init.md), [`/docs-audit`](commands/docs-audit.md), [`/docs-write`](commands/docs-write.md), [`/docs-capture`](commands/docs-capture.md), [`/docs-verify`](commands/docs-verify.md), [`/docs-drift`](commands/docs-drift.md) and [`/docs-brand`](commands/docs-brand.md) always run in the `dev` role — a `/docs-brand` that `/docs-init` runs `--inline` is charged with that `/docs-init` run. [`/release-notes`](commands/release-notes.md) is the exception: it runs at two points in a PRD's life, and works out which one from the PRD folder ([below](#prd-creation)). [`/docs-profile`](commands/docs-profile.md) and [`/docs-serve`](commands/docs-serve.md) run in no role at all ([below](#outside-the-roles-docs-profile-and-docs-serve)).

## Dev — document what shipped, and keep the portal

- **Owns:** the product documentation of a shipped feature, and the documentation repository it is published from — its scaffold, its brand, the backlog of what it is still missing, the processes captured for it, and the pages drafted from that backlog, verified, and looked at again when what they rest on changes.
- **Runs:**
  - `/document <KEY>` (keyed mode) once a PRD's or an Epic's work has shipped, and `/document` with an `@file` or a description (direct mode) for a one-off edit;
  - `/docs-workflows:release-notes <PRD>` again once a `specification.md` or a `design.md` for it is on the specs repository's default branch — the late run;
  - `/docs-init`, for a product with no documentation repository, which also runs `/docs-brand --inline` unless you pass `--no-brand`; `/docs-brand` on its own, to apply a logo and colours from the product's code; `/docs-audit`, to find what the portal is missing; `/docs-capture`, to record a missing how-to or tutorial as you perform it, in the session or from a folder of screenshots you prepared, before its page is drafted; `/docs-write`, to draft the page for each unit of that backlog, and to put a release version's *What's new* page you marked `stale` together again; `/docs-verify`, to walk a user page or read an engineering page's claims in the code, whether the page was drafted or you marked it `stale`, and move its unit to `verified` — or, with `--prepare`, to commit a user page's walkthrough with a checklist for somebody to walk outside the session; and `/docs-drift`, to list the finished pages whose recorded sources have changed since each was read against them, and the *What's new* pages, drafted ones too, whose drafts have changed.
- **Consumes:**
  - keyed `/document` reads the PRD folder — the PRD and a specification where one exists, each as the specs repository's default branch holds it, and `implementation.md` — and the diffs of the refs it names and of the commits its scan for the unit's keys finds, from clones under `$REPOS_PATH`;
  - `/docs-audit` reads the code repositories the profile records, or a set you confirm where it records none, the specs tree as its default branch holds it, the documentation repository's own pages, and its existing backlog;
  - `/docs-brand` reads one code repository;
  - `/docs-write` reads the profile, and the whole backlog to select its units, then, for each unit it drafts in turn, the code repositories its evidence names, at their default branch, any architecture decision record it rests on, or, for a release version's *What's new* page, every release-notes drafts file that holds that version, at the specs repository's default branch, and any walkthrough the unit names;
  - `/docs-capture` reads the profile and the backlog, then, for the one unit it takes, your capture folder, once, or, in the session, the unit's record where it resumes one, and the code repositories its evidence names, at their default branch;
  - `/docs-verify` reads the profile and the backlog, then, for the one unit it takes, its page and — for a user page — its walkthrough, where it has one, and each image file you name, or — for an engineering page — the code repositories the page's `evidence:` names, at their default branch, and any architecture decision record it names, at the specs repository's default branch;
  - `/docs-drift` reads the backlog, its finished pages and its drafted *What's new* pages, and the files their `evidence:` names, each at the commit the page records and at its repository's default branch, a decision record at the specs repository's — for a *What's new* page, every release-notes drafts file there that holds its version too — and the profile, only where a repository is not at the path the backlog records, or it records none.
- **Produces:**
  - pages in the documentation repository. Keyed `/document` squashes its work on the branch it cut, where the plan you approved cuts one, writes a pull-request draft, and asks once to push that branch and open its pull request — through `gh` on a GitHub-hosted repository, with the push itself on a GitLab-hosted one; on any other host, or where neither can, it pushes and prints the draft for you to open — never merging it; direct mode leaves its edits uncommitted on the branch you are on, and creates no branch and no commit;
  - from `/docs-init` and a standalone `/docs-brand`, a branch with a commit and a pull-request draft, and one question that pushes the branch and, on a GitHub- or GitLab-hosted repository, opens its pull request, the draft printed in its report either way, with the pull request's link beside it where one is opened or found open — never merged;
  - from `/docs-audit`, the backlog, `.dev-workflows/docs-backlog.yml`, left in the working tree for you to review and commit, with the profile where the run recorded `source_repos[]` in it;
  - from `/docs-write`, one commit per unit on a branch — the page, its navigation and the unit's move to `drafted`, or a *What's new* page put together again and that move — with one question that pushes the branch and, on a GitHub- or GitLab-hosted repository, opens its pull request, the draft printed in its report either way, with the pull request's link beside it where one is opened or found open — never merged;
  - from `/docs-capture`, one commit on a branch — the walkthrough of what you did, each screenshot kept in the repository, the unit's move to `captured` and, for an interactive capture, the record of your answers — or, where an interactive capture's unit does not move once its walk has begun, one commit of the record alone; with one question that pushes the branch and, on a GitHub- or GitLab-hosted repository, opens its pull request, the draft printed in its report either way, with the pull request's link beside it where one is opened or found open — never merged; and, where you approved its draft of your numbered screenshots' notes, `notes.md` in your capture folder;
  - from `/docs-verify`, one commit on a branch — the page with your answers or the readings you took applied, a user page's walkthrough and images with it, and the unit's move to `verified` — or, instead, one commit of a record: the backlog's record of why, where a claim does not resolve, or the walkthrough with your answers and the backlog, where a walk does not finish — or, with `--prepare`, one commit of the walkthrough, stamped and holding no answer, and, where the unit did not name it yet, the backlog's entry naming it, its checklist printed for a walk outside the session; with one question that pushes the branch and, on a GitHub- or GitLab-hosted repository, opens its pull request, the draft printed in its report either way, with the pull request's link beside it where one is opened or found open — never merged;
  - from `/docs-drift`, a printed list of the pages to look at again, and no file in the documentation repository;
  - from the late `/release-notes`, a draft appended to `release-notes.md` in the PRD folder.
- **Hands over:**
  - each documentation-repository branch to that repository's own review, through its pull request — opened by the run, where you answer *Push* on a GitHub- or GitLab-hosted repository, or by you, from the draft the run prints — and, once you have merged it, `/workflows-core:after-merge` brings the checkout back to its default branch;
  - each walkthrough `/docs-capture` committed to `/docs-write`, which drafts the unit's page from it, and each record an interactive capture committed alone to the next `/docs-capture` run on its branch, which resumes it;
  - each page `/docs-write` drafted, a release version's *What's new* page aside, to `/docs-verify`, which walks it with you or reads it;
  - each walkthrough a `--prepare` committed to whoever walks it outside the session, from its checklist, and from them back to `/docs-verify` with the answers;
  - to you: a page `/docs-verify` cannot verify, such as one holding a claim only another role can observe, and a release version's *What's new* page, which it refuses, to verify by hand; each verified page, to publish; and each page `/docs-drift` lists, to look at again;
  - each page you then mark `stale` to `/docs-verify`, or, a *What's new* page, to `/docs-write`;
  - the release-notes draft to the specs repository's default branch by a pull request, offered behind a consent question, and from there to whoever publishes release notes;
  - the backlog to you, to read, correct and commit — with the profile, where the run recorded `source_repos[]` in it, since `/docs-write`, `/docs-capture` and `/docs-verify` start only once both are committed.

  A later `/docs-audit --refresh` reads the backlog back. It re-derives what the file says about the code — the sources, the surfaces and every coverage figure — and keeps the surfaces of what it cannot read: the specs repository, a code repository, or part of one. It keeps every unit, one you added by hand included, with its title, roles, page path, walkthrough and the reason you marked it `stale`, your `threshold`, your tutorial picks, and a unit's `priority` and `priority_reason` where you edited either, or where no mark shows that a run wrote them. A unit's `status` and `blocked_by` change only where the run finds a page for a unit still `missing` or `captured`, or a surface or page that has gone ([The documentation backlog](reference/docs-backlog.md)). [`/docs-serve`](commands/docs-serve.md) checks only whether the file exists, to choose the next step it offers.
- **Cost phases:** `documenting`, `docs-scaffold` and `docs-audit`, all role `dev`.

The companion `dev-workflows` plugin's own Roles and phases page describes the rest of the Dev role — design, implementation, readiness and conformance.

## PM — the early release note

- **Runs:** `/docs-workflows:release-notes <PRD>` on a PRD whose folder holds no `specification.md` and no `design.md` on the specs repository's default branch yet. Epics may or may not exist: a PRD can have drafted Epics while it is still in product hands, so Epic presence plays no part.
- **Consumes:** the PRD as its own unmerged `prd/` branch holds it, where your specs checkout stands there as `/create-prd`'s handoff leaves it, and as the specs repository's default branch holds it otherwise: an uncommitted PRD — a handoff you declined — is not read, and the run says so.
- **Produces:** the release-notes draft, appended to `release-notes.md` in the PRD folder. Nothing is built yet, so the diff-grounding question recommends the PRD alone.
- **Hands over:** the draft, by the same consented pull request into the specs repository's default branch, to whoever publishes release notes.
- **Cost phase:** `prd-creation`, role `pm` (the cost label follows your checkout: see [`/release-notes`](commands/release-notes.md)).

The companion `product-workflows` plugin's own Roles and phases page describes the PM role in full.

## Outside the roles: `/docs-profile` and `/docs-serve`

Neither command emits a cost entry, so neither is charged to a phase or a role. `/docs-profile` writes or refreshes the profile the other commands read, as a reviewable pull request; keyed `/document` also runs it inline, on a documentation repository that has no profile of its own and is not shaped like the plugin's built-in default one. `/docs-serve` starts, stops or checks the documentation site's dev server, or runs the site's build, and records nothing but its own run state. A correction to either through `workflows-core`'s feedback or `/prompt` commands is charged to `plugin-feedback`, since neither has a phase to inherit.

## Cost-attribution phases

Every cost-emitting command tags its cost line with a `phase` and a `role`. This plugin's nine cost-emitting commands reach four phases. Each can also be reached **by inheritance**: the companion `workflows-core` plugin's `/workflows-core:prompt`, `/workflows-core:feedback`, `/workflows-core:prompt-brainstorm` and `/workflows-core:prompt-grill-me` take the phase and role of the run they correct — for `/release-notes`, the pair its own inference gives. [Session cost](reference/session-cost.md) says where each entry lands.

### documenting

Emitted by `/document` in both modes, with a fixed `documenting`/`dev` pair, by `/docs-write`, `/docs-capture`, `/docs-verify` and `/docs-drift` with the same fixed pair, and by `/release-notes` where a `specification.md` or a `design.md` exists under the PRD's folder. Being in this phase means product documentation is being written, a process is being captured for it, it is being verified, or a finished page is being looked at again, for work engineering has started on or shipped.

### prd-creation

Emitted by `/release-notes`, role `pm`, where neither a `specification.md` nor a `design.md` exists under the PRD's folder. The companion `product-workflows` plugin's `/idea` and `/create-prd` charge it too, and so does the companion `workflows-core` plugin's `/workflows-core:frames` on a folder asserting `kind: prd` or `kind: epic`. Being in this phase means the spend is the PM's product-definition work on a PRD, here its first release note.

### docs-scaffold

Emitted by `/docs-init` and by a standalone `/docs-brand`, role `dev`. A `/docs-brand` that `/docs-init` runs `--inline` emits nothing of its own: `/docs-init`'s one entry covers the whole scaffold, branding included. Being in this phase means a documentation repository is being set up or re-branded.

### docs-audit

Emitted by `/docs-audit`, role `dev`. Being in this phase means the documentation a product is missing is being worked out into a coverage grid and a backlog; no page is written.
