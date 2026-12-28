# The documentation route

A portal is not finished when it builds. [`/docs-init`](commands/docs-init.md) gives you a site that builds, lints and serves with a stub in every section, and [`/docs-audit`](commands/docs-audit.md) gives you a prioritised list of every page that site is missing — and then you are holding a backlog with no stated order to work through it. This page is that order: from an empty repository to a portal whose coverage grid says the work is done, step by step, with the parts no command runs written out as the procedure a person actually follows.

**Each of the eight steps below runs a command, though step 5's runs only before a page is drafted, step 6's cannot verify every page, and step 8's lists the pages to look at again and leaves it to you to say which of them are wrong. What a step's command leaves, you do by hand, and this page says how.** Read *by hand* as **no command of this plugin does that part for you** — not as *no command helps*: [`/document`](commands/document.md) in direct mode will apply an edit you describe to a page and style-check it, though it reads no backlog and moves no unit. **Nothing on this page asks you to run a command that is not installed.**

## The route

```mermaid
flowchart TD
    subgraph ONCE["Once — stand the portal up"]
        INIT["▶ start — /docs-init — scaffold the repository"]
        SERVE["/docs-serve — look at it"]
        AUDIT["/docs-audit — the backlog"]
        INIT --> SERVE
        SERVE --> AUDIT
    end
    subgraph LOOP["Repeatedly — until the coverage threshold is met"]
        DCAP["/docs-capture — capture a missing how-to or tutorial, in the session or from a folder you prepared"]
        WRITE["/docs-write — write the next unit"]
        CAPTURE["capture what the page shows — by hand"]
        VERIFY["verify the marked claims — /docs-verify, by hand where it cannot"]
        DCAP -->|"a captured unit"| WRITE
        WRITE -->|"a how-to or a tutorial drafted without a capture"| CAPTURE
        WRITE -->|"anything else"| VERIFY
        CAPTURE --> VERIFY
        VERIFY --> WRITE
        VERIFY -->|"the next missing how-to or tutorial"| DCAP
    end
    subgraph CADENCE["On a cadence"]
        REFRESH["/docs-audit --refresh — the product grew a surface"]
        DRIFT["/docs-drift — which finished pages to look at again"]
        ROT["look at those pages, and what review_by has aged, and mark each wrong one stale — by hand"]
        DRIFT --> ROT
    end
    AUDIT --> WRITE
    AUDIT -->|"a missing how-to or tutorial"| DCAP
    VERIFY --> REFRESH
    VERIFY --> DRIFT
    REFRESH --> WRITE
    ROT -->|"marked stale — verify it again"| VERIFY
    ROT -->|"a What's new page, marked stale — assemble it again"| WRITE

    classDef entry stroke:#dc2626,stroke-width:3px
    class INIT entry
```

Every *by hand* in a node is a step nothing in this plugin runs for you; the verify node carries one for a page its command cannot verify, such as one holding a claim only another role can observe. The loop in the middle opens with [`/docs-write`](commands/docs-write.md), which drafts a unit's page from the product's code and specifications — or, for a how-to or a tutorial, with [`/docs-capture`](commands/docs-capture.md), which first records the process as you perform it, in the session or from a folder you prepared, for `/docs-write` to draft the page from — and goes on to a check on purpose: a drafted page has not been checked against the product, and checking its claims is what [`/docs-verify`](commands/docs-verify.md) does with you — on the screen for a user page, which it walks with you step by step, or prepares for somebody to walk outside the session, and in the code for an engineering page, which it reads. [Workflow overview](workflow.md) draws all eleven of this plugin's commands and where each sits; this page draws only the ones on this route, plus the work between them.

---

## Once, to stand the portal up

### 1. `/docs-init` — scaffold the repository

```
/docs-workflows:docs-init /workspace/docs
```

Confirm the code repositories the portal documents — that set becomes the denominator every later coverage figure is a fraction of, and where you confirm one it is written into the profile, so the audit in step 3 does not have to ask again. Confirm the product's name and major version, which stand in every title.

Approve the logo and colour pair [`/docs-brand`](commands/docs-brand.md) extracts when the run offers them; it never applies branding silently. The run commits the scaffold on a branch, drafts a pull-request message, and asks once whether to push the branch and open the pull request — through `gh` on a GitHub-hosted repository, with the push itself on a GitLab-hosted one; on any other host it pushes and prints the draft.

**It never merges**: review and merge the pull request, then run `/workflows-core:after-merge`, which brings the checkout back to the default branch, before step 3, whose backlog is committed on the branch you stand on. A repository the run has just made has no remote. To open the pull request, make an empty repository on your host, add it as `origin`, push `main`, then push the branch. Without a host, merge the branch into `main` yourself.

What you have afterwards is a content tree with a stub in every section saying what belongs there, two builds over it — a public site and an internal one, or one if you passed `--public-only` — a linter, a CI workflow carrying the visibility gates, and `.dev-workflows/docs-profile.yml`. The run verifies both builds, the linter and the visibility gate against built output; it never starts a server, which is what step 2 is for.

A documentation repository that already exists does not need this step. Run [`/docs-profile`](commands/docs-profile.md) against it instead — that writes the same profile the rest of this route reads — and start at step 2.

### 2. `/docs-serve` — look at it

```
/docs-workflows:docs-serve
```

It starts the repository's own dev server and reports a URL; opening it is yours. **Expect the caveated one.** `/docs-serve` reports the profile's `public_base_url` where one is recorded and the in-container address with an explicit caveat where none is — and `/docs-init` deliberately does not invent that value, so on this route, one step after the scaffold, the caveated address is the case you will get. Inside a container it may not open from your browser: reach the port your container publishes. Record that address in `dev_servers.servers[].public_base_url`, and the next run prints the right one.

This step is here because seeing the empty portal is what makes the rest of the route concrete — a skeleton of stubs reads very differently on a screen than in a directory listing.

### 3. `/docs-audit` — the backlog, and the first real decision

```
/docs-workflows:docs-audit
```

The run enumerates the surfaces the product has, crosses each with the page types it earns, ranks the result and writes `.dev-workflows/docs-backlog.yml`. A scan writes nothing of its own into your code clones, but it switches each clean one to its default branch, pulls it and leaves it there, here and in steps 4 to 6: go back to your own branch afterwards. **Then read what it printed, because everything downstream obeys that file.** Three things are yours to settle before you write a line of prose:

- **The top twenty units and the `priority_reason` under each.** Correct the ones that are wrong. A priority or a reason you edit is preserved by every later run, since a mark beside each reason shows which ones a run wrote and nobody touched. Delete the reason line to have the page ranked again.
- **The tutorial candidates.** Which journey a role should learn first is the one judgement no scan can make, so the run proposes and you pick, by setting `picked: true` on a `tutorial_candidates[]` entry. The pick becomes a real unit on the **next `--refresh` run** (step 7), once each and never twice.
- **Commit the file, and the profile with it.** The run leaves the backlog in the working tree and neither branches nor commits in the documentation repository; the backlog is meant to be tracked and reviewed in a pull request like anything else. Where the run recorded the code repositories you confirmed as the profile's `source_repos[]`, the profile has changed too. [`/docs-write`](commands/docs-write.md), step 4, starts only once both files are tracked and neither has changed since its last commit: otherwise it stops — having written nothing but the profile's redaction, where the profile held a credential — and names the file to commit, on the branch the repository stands on or, where that is the default one, on a branch of your own cut from it. Where one of your project's own `.gitignore` rules catches the path, the run names the rule and the file it is in and writes the backlog anyway, rather than force-adding past a rule your project chose. Getting it committed is then yours to decide — changing the rule is the cleaner answer, and forcing the add is the other one.

**A run that enumerated no surface at all writes no backlog**, and that is not a failure: no plan is made, an existing file is left exactly as it was, and the report says whether the product genuinely has none of these things or the scan could not tell. Settle that before step 4, which has nothing to open otherwise.

[The documentation backlog](reference/docs-backlog.md) is what each block holds; [the coverage model](reference/docs-coverage-model.md) is what the words in it mean.

---

## Then, repeatedly, until the coverage threshold is met

These three steps are the loop: [`/docs-write`](commands/docs-write.md) drafts a unit's page; the capture of a how-to's or a tutorial's process is `/docs-capture`'s before the draft — in the session, or from a folder you prepared — or yours by hand after it; and the verification is `/docs-verify`'s — for a user page a walk you answer, in its session or, after `--prepare`, outside it; for an engineering page a reading — save for a page it cannot verify, which is yours.

### 4. Write the next unit — `/docs-write`

```
/docs-workflows:docs-write --next
```

[`/docs-write`](commands/docs-write.md) drafts the page for a backlog unit from that unit's own evidence, and commits the page, its navigation and the unit's move to `drafted` together, in one commit on a branch of the documentation repository. `--next` takes the next unit it can draft. Name one instead with `/docs-write <unit-id>`, or take up to ten in one run with `--batch <n>`, which leaves out tutorials and how-tos, whose process a batch should not draft unwatched.

**What it selects, and what it refuses.** `--next` goes through the units lowest priority number first, then in file order, and takes the first it can draft. That is a unit for which all of this holds:

- its `status` is `missing` or `captured` — under `--batch`, `missing` alone — **and its `blocked_by` is empty**: a run records `blocked_by` and leaves the `status` alone, so a blocked unit keeps its status;
- its backlog entry has a `page_path:` line, `null` until a page exists, and no page already carries its id;
- its surface still resolves, the coverage model admits its type, audience and visibility, and the run can read its evidence;
- its walkthrough, where it names one, is a regular file of at most 1 MiB under `.dev-workflows/walkthroughs/` — for a `captured` unit, one in shape, holding a step, with each of its screenshots where the capture left it;
- where it is internal, the profile records an internal build to keep it off the public site;
- where it is the *What's new* page of a release version, its surface's title is that version's heading in a [`/release-notes`](commands/release-notes.md) drafts file on the specs default branch, with a draft under it that no later one superseded.

`--next` and `--batch` pass over a unit that fails any of these. **A unit you name that fails one stops the run**, with a line naming the one thing to change. A `stale` unit is one it takes only where you name it, and only a *What's new* page's (step 8).

**A unit somebody else may have in hand.** `--next` and `--batch` pass over one that a branch that has not landed, or the default branch since your branch left it, has already moved — or is taken to have moved, where no merge base can be read; name it, and the run stops. `--next` also passes over a `missing` how-to or tutorial whose interactive capture is recorded — on the default branch, on a branch not yet merged, in another worktree of this repository, or in your working tree. A branch that holds the default branch's record, or yours, unchanged counts for nothing. Name such a unit and it is drafted all the same: the question before the run drafts names each record. [`/docs-write`'s failure modes](commands/docs-write.md#failure-modes) list them all.

`[surface-removed]` means the last `--refresh` no longer found that unit's surface, or one a tutorial's `journey` names — and since a refresh re-derives `surfaces[]`, the row the unit's evidence came from is gone with it — while `[page-missing]` means its recorded page is not where the backlog says. Both are judgements a run cannot make and left for you: a surface none of whose files shows it any more may have moved as well as left the product. A refresh puts `[surface-removed]` on no unit about something it could not read, whether the specs repository, a code repository or part of one, since it keeps those surfaces as they stood. Settle each token, then clear `blocked_by`; until you do, `--next` and `--batch` pass the unit over, and naming it stops the run. On a tutorial, mend its `journey` first: take out each id the refresh's report names as gone, or put in its place the id that surface has now, and correct the page if it is written already. Cleared over a journey that still names one, the token comes back at the next refresh. The list is open, so a unit may carry a token somebody added by hand for a reason of their own — `[not-planned]`, for one, which [keeps a page you do not want out of the plan](reference/docs-backlog.md#a-page-you-do-not-want).

**What the unit tells it.** Its `type` is the shape of the page — the four user types are the Diátaxis quadrants (`tutorial`, `how-to`, `reference`, `explanation`) and the four engineering types take the shape their own tradition fixes: an `architecture` page is an arc42 or C4 section, a `decision` page is a MADR record, a `runbook` is a runbook, and `api-reference` is generated API reference. Its `audience` decides what its claims may rest on. Where the unit names a `surface`, that row in `surfaces[]` carries the `evidence[]` list of the files to read; where the unit's `surface` is `null` — a page somebody added by hand for something the code does not imply — the evidence is on the **unit** instead, in its own `evidence` list, and a tutorial's journey adds the evidence of each surface it passes through. The run scans each code repository that evidence names at its default branch, and reads an architecture decision record — or, for a release version's *What's new* page, that version's release-notes drafts — at the specs repository's default branch, never a working-tree copy. [Evidence and walkthroughs](reference/docs-evidence.md) is what those files entitle a page to assert: a claim about what a user sees is settled by looking at it, and a claim about how the system is put together is settled by reading the code, and swapping the two is how a page ends up confidently wrong about the half nobody checked.

**What it asks before it drafts.** It takes the unit's recorded `page_path`, or finds a place for the page, then asks once whether to go on, showing:

- each unit with its page path, and each file that will gain the page's entry — or each navigation file it tried that takes none, with the test it failed;
- each code repository and decision record it will read, one outside `$REPOS_PATH` marked as admitted only by your answer;
- the branch, and every build and lint command it will run, verbatim;
- for a release version's page, each drafts file it read, each one it left out and why, and the page's section counts.

No page is written and no repository is scanned before that answer. **For a `captured` unit with screenshots a second question follows**: whether they show anything that must not be published. There you can leave single ones off the page.

**The branch.** The run continues on the branch you stand on, or cuts a new one from the default branch, and asks which where you stand on a branch of your own. That question says how many commits of the default branch yours lacks. Where the default branch already holds all of your branch's work, or all it has of the unit in hand, as after a merge, the run says so and recommends a new branch. It asks about any uncommitted change before it writes a page, save a walkthrough's or a capture's record's, which it leaves as they stand. A unit that the default branch has moved since your branch left it is never drafted from there: `--next` and `--batch` pass it over, and a unit you name stops the run, so that no page is written twice. What the run fetches first, how it tells that a unit moved, and what it does where it cannot tell, is in [the command's page](commands/docs-write.md#gates).

**What the page carries.** Its frontmatter, and the lines that open its body:

- **The four keys this family reserves** — `type`, `audience` and `visibility`, from the unit, and **`unit: <the unit's id>`**, which is the link in both directions: it is what a later `--refresh` matches the page back to. The run writes `unit:` only in the commit that moves the unit, so a page that never reached that commit carries no unit id, and no refresh ever matches it to the unit.
- **`evidence:`** — one entry per source the page rests on, in the three-kind shape [Evidence and walkthroughs](reference/docs-evidence.md) fixes. A `code` entry's `ref` is the commit the run's scan of that repository read, never the commit the backlog recorded, and an `artifact` entry's `ref` is the specs commit the decision record, or a release version's drafts file, was read at. Step 6 re-reads the code *at the ref the evidence entry records*.
- **`review_by`** — a date: the day of the run plus 90 days for a surface of `high` volatility, 180 for `medium`, 365 for `low`, and 180 for a unit with no surface. Step 8 brings the page back to you once it has passed.
- **The markers.** Every claim the evidence does not ground is marked `[NEEDS CLARIFICATION: why]` inline, where a reader meets it, and the page's first body line is one more marker, for the page as a whole, saying it was drafted from the product's code and specifications and has not been checked against the product itself. On an internal page that line comes second, after the internal marker below. Step 6 is where they come off.
- **The internal marker, where the page is internal** — `<!-- docs-visibility: internal -->`, the first line after the frontmatter, for the reason the procedure below gives.
- **Image slots.** Where the unit names a walkthrough, each capture it lists becomes a `<!-- docs-image-slot: <slot> -->` comment where the page describes what that capture shows. For a `captured` unit, the screenshot its capture took follows each comment, on the next line, save one you left out, so the slot is filled already, and step 6's walk asks nothing for it while that image stays the comment's next line that is not blank — a formatter's blank line between them changes nothing — and its file or URL resolves; otherwise step 5 captures the image by hand, and step 6's walk asks you for it, where the profile records its `images` settings, and puts it in place.

**The navigation.** Where the profile records its builds and every build config carries the generated `nav:` block a `/docs-init` scaffold writes, the run regenerates that block — each section's pages sorted on their frontmatter `order`, then `title`, a page with no `order` after every page that has one — so you place nothing. Otherwise it adds the page's entry, beside one for another page, in each page its placement search names as linking to the new one and in each navigation config holding a `nav:` block; and, where no config's `nav:` block takes it, in each navigation file the profile's `documentation_paths` names, or else in one a site generator keeps at a fixed path — a `SUMMARY.md`, a `.pages` file or a `_toc.yml`, for example — each only where it passes the run's tests. Each is listed in the question above — an internal page's entry going only on internal pages, into the internal build's config and into a navigation file under the content root's `internal/` folder. Code that may hold the navigation — a `sidebars.js`, say — is named in that question and never edited, for you to add the entry to by hand. Where no navigation config or navigation file takes the entry, the question says so, naming each conventional path it looked for, and the repository's own navigation decides.

**The build, the review and the commit.** Before the unit moves, the page goes through a style check — the repository's own linter and the semantic prose pass, with one fixer pass over what they find and a question to you over any major finding left — then every build the question showed, which must pass, and an Opus review, its findings triaged before any fix, with one fix cycle and one re-review. A release version's *What's new* page takes no fixer pass and no review: its body is its drafts' bytes, so a major style violation is asked about, a build that fails on its content ends the unit, and no reviewer reads the page. Then the page, its navigation and the unit's move — `status: drafted`, and its `page_path` where none was recorded — go into one commit, `docs: draft <unit-id> (<type>, <audience>)` or your profile's commit convention where it takes only a summary and holds no apostrophe, line break, control character or bidirectional control — a convention that does not keeps the `docs:` form, and the report says so. After the last unit the run asks once whether to push the branch and open its pull request, never forced: on a GitHub-hosted repository with `gh` installed and logged in it opens it through `gh`, on a GitLab-hosted one with the push itself; anywhere else it pushes and prints the draft in its report — the units moved, their pages, the review verdicts, or, for a release version's page, that no review ran, the builds and the markers left — which it writes to no file of the repository. It never merges. A batch's units stack on one branch, and so make one pull request.

**A release version's *What's new* page.** `/docs-audit` makes one `release` surface for each release version the [`/release-notes`](commands/release-notes.md) drafts on the specs default branch are filed under — a version alone, such as `2.4`: a heading such as `# Release 2.4` is outside the release-version class, so it gets no surface, and the audit counts it — and this step drafts that version's page from the drafts the specs default branch holds: a program writes it, their bytes unchanged under the release notes' three sections, with no scan, no fixer pass and no review.

A public version's page goes in its major version's section, `whats-new/v<major>/`, where the repository has one, and in a repository `/docs-init` scaffolded the regenerated navigation lists it there. That section's own page, `whats-new/v<major>/index.md`, is the hub that links its versions, and **each version's link on it is added by hand**, save where the run's placement search names that page as one linking to the new one, when the run adds the link itself; otherwise no command edits that page, and the run's report says so in its `Hub:` line. A scaffold an earlier release of this plugin wrote has a major version's page that still says the changes shipped in that major belong on it, each taken from its draft: it keeps that text until you edit it by hand into the list of its versions' links.

The run reads every drafts file on the specs default branch that holds the version, whether the last [`/docs-audit`](commands/docs-audit.md) named it or not, and names each one that may hold a draft of it and could not be read. A draft that reaches that branch after the page is drafted is not on the page until the page is put together again: `/docs-drift` lists the page, you mark its unit `stale`, and `/docs-write <unit-id>` does the rest, as step 8 says. `/docs-verify` refuses the page, so step 6 is yours by hand.

**A unit that does not commit** — a build still failing, a review finding you defer, a cancel once the branch is settled — carries no `unit:` line. Every file the run created for it is moved under `.dev-workflows/unfinished/<unit-id>/`, or the next free `-2`, `-3` directory, and every file it edited for it is restored from the copy the run took first — neither through a symbolic link: a created file under a folder that is now a link, or where `.dev-workflows/unfinished` cannot be used, and an edited file that a link, something that is no regular file, or a second name now stands at or on the path of, are left as they stand, each edited file's copy kept, and the report names each. Nothing is deleted, and a batch ends there, the units before it committed. The next run names each such directory and reads nothing in it; they block nothing, and what becomes of them is yours.

**Watch `visibility` against `page_path`.** The two-build split decides by path: a page is internal because it sits under `docs/internal/`, and nothing in either build reads the `visibility` value. So a unit marked `visibility: internal` whose `page_path` is outside that tree describes a page that **ships publicly**, with both build gates green. `/docs-write` puts an internal unit's page under its content root's `internal/`, refuses an internal unit whose recorded `page_path` lies elsewhere, and refuses one outright where no build the profile records keeps an internal page off the public site. By hand, set the pair in one edit. [Documentation visibility](reference/docs-visibility.md) is the model behind it.

#### A page written any other way

A page `/docs-write` does not write — one it refuses, such as a unit resting on a document it does not read — is written by hand, and these steps are then yours. Create the page under the section its surface belongs to, in the content root the profile declares for it. Then its frontmatter, and the lines beneath it:

- **The four reserved keys** — `type`, `audience`, `visibility` and `unit: <the unit's id>`, as above.
- **`evidence:`** — **a `code` entry carries a `ref`, and where the evidence came from a surface this frontmatter is where that `ref` first gets written**: a surface's `evidence[]` rows carry a repository and a path and no commit, so the commit to record is that repository's entry in the backlog's own `sources[]`, which is the commit the audit's scan read. (A `surface: null` unit's own `evidence` list already carries its refs — copy them across.) A page written without one leaves step 6 nothing to read against, and step 8's [`/docs-drift`](commands/docs-drift.md) nothing to compare from.
- **`review_by`** — a date. Nothing sets it on a page written by hand, so a page written without one is a page no review date ever brings back to you in step 8.
- **The internal marker, where the page is internal.** Every file under `docs/internal/` carries `<!-- docs-visibility: internal -->` as its **first line after the frontmatter**. It is an HTML comment because it has to survive into the built output, where the CI marker gate greps for it — a frontmatter key would be consumed by the renderer and never reach the artefact. A hand-written internal page missing it fails nothing at all and silently weakens that gate, which is the only defence against an internal snippet leaking into a public page.
- **The page-level marker**, as the first line of the body — after the internal marker, where there is one — with a blank line under it, word for word: `[NEEDS CLARIFICATION: this page was drafted from the product's code and specifications and has not been checked against the product itself.]` It says that nobody has checked the page yet, and step 6's command takes no drafted page without it.

Mark every claim you could not ground with `[NEEDS CLARIFICATION: why]`, in the prose, where a reader meets it — a marked claim is never quietly smoothed into a fact, and a page ships with its markers showing rather than being held back over one unresolved sentence.

**Add the page to the navigation.** The scaffold's configs list every page in a `nav:` block, sorted in each section by the pages' frontmatter `order`, then `title`, and the public build runs in strict mode with a page missing from that list reported — so a page left out fails `mkdocs build --strict`, locally and in CI. On a page written by hand, place its entry yourself, exactly where that sort puts it: a public page into `mkdocs.yml` and, where the scaffold has one, `mkdocs.internal.yml`; an internal page into `mkdocs.internal.yml` alone. Placed by the rule, the entry is what the next regeneration of the block — by `/docs-write`, or by a keyed `/document` run — holds anyway; placed anywhere else, it is moved there the next time the block is regenerated.

**Then update the unit** in the same commit as the page: `page_path` to where you put the page, and `status: drafted`.

### 5. Capture the process — `/docs-capture`, or by hand

A `how-to` or a `tutorial` needs the sequence of screens it describes, and **that sequence is not derivable from routes** — which is why this step exists, whether a command runs it or you do.

**In the session, before step 4 drafts the page.** For a `missing` how-to or tutorial, run [`/docs-capture`](commands/docs-capture.md) with the unit's id and no folder — or with `--next`, which takes the first unit it can capture:

```
/docs-workflows:docs-capture <unit-id>
```

This is an interactive capture: you prepare nothing. Once the branch is settled, an Opus planner derives the process's steps from the product's code, and the run shows you every one, each with where in the code it comes from, then asks you each in turn, in a real environment you set up first, as the role and in the environment the run settled with you — `confirmed`, `differs` with what you did and saw, or `not done` with why — writing each answer into the unit's record, `.dev-workflows/records/<unit-id>.yml`, as you give it, and taking no screenshot.

After the last step, the composer turns each `differs` answer into the steps that replace it, and the run shows you the whole walkthrough, each `differs` step beside what replaces it, and asks whether to write it; it then commits the walkthrough, the record and the unit's move to `captured` in one commit on a branch, and asks once to push the branch and, on a GitHub- or GitLab-hosted repository, open its pull request.

**Where the walk ends before then** — *Stop*, a *Cancel*, or anything that ends the run once your first answer is written — the run commits the record alone, the unit still `missing`, so that no answer you gave is lost, save where [its page](commands/docs-capture.md#a-capture-in-the-session) says the record is left uncommitted. **Run the same command again on the branch that holds the record to resume it** — in a new session, or on another machine once the branch is pushed: it derives the steps from the code again, lines them up with the recorded answers, and asks only the steps left. Step 4 then drafts the page from the walkthrough, as for a capture from a folder.

**From a folder, before step 4 drafts the page.** For a `missing` how-to or tutorial, perform the process once in a real environment, screenshot each step, and write what you did as numbered steps in a `capture.md` beside the screenshots it references — or, with no `capture.md`, number the screenshots in the order you took them, with a `notes.md` saying what you did, or with none — in a folder outside the documentation repository, the code repositories the unit's evidence names and the specs repository — [the folder convention](commands/docs-capture.md#the-folder-convention) says how. Then run [`/docs-capture`](commands/docs-capture.md) on it:

```
/docs-workflows:docs-capture <unit-id> <capture-dir>
```

It reads the folder once. For numbered screenshots, an Opus reader then drafts `notes.md` from them where you wrote none — one line per screenshot, for you to correct and approve, the run saving what you approve as `notes.md` in your folder — or checks the `notes.md` you wrote against them, for you to fix or accept; nothing of the capture is written in the documentation repository until later. It derives the process from the product's code where the unit's evidence names a repository it can read, and turns your account into a walkthrough.

Before it writes the walkthrough it shows you every step, with the line of your account it states — and, for numbered screenshots, the screenshot that follows it — every line no step expresses and every difference from the code, settling none, and asks whether to write it; where it takes any screenshot, it asks too whether they show anything that must not be published, and there you can leave single ones out. It then commits the walkthrough, the unit's move to `captured` and, where screenshots are kept in the repository, each screenshot, placed as the table below says, in one commit on a branch — under `object-store` or `cdn` a screenshot stays at the address you uploaded it to, and the walkthrough names that address — and asks once to push the branch and, on a GitHub- or GitLab-hosted repository, open its pull request.

Step 4 then drafts the page from that walkthrough and the unit's evidence — `/docs-write <unit-id>`, or `--next`, which takes a `captured` unit as it takes a `missing` one — and references each screenshot where the capture left it, save those you leave off the page; step 6 verifies it. A `captured` unit is captured again only once its capture is taken back, below.

**Taking a capture back, before step 4 drafts the page.** Where the process changes after its capture, or a screenshot cannot serve the page — the profile now places images elsewhere, or one was left out — take the capture back and capture the unit again:

```
/docs-workflows:docs-capture --discard <unit-id>
```

It takes a `captured` unit that no page carries yet back to `missing`, removing in one commit, on a branch, its walkthrough, its record where a capture in the session made one, and each screenshot of the capture stored in the repository that no committed file references, after one question naming each file. Merge that branch, then capture the unit again. A screenshot a build already published stays published, and the repository's history keeps every file removed: for a public unit the run names each such screenshot.

**By hand, once step 4 has drafted the page from the code.** **Walk the flow in a real environment** and screenshot each step the page describes. Where the unit names a `walkthrough`, follow it; before step 6, a unit drafted without a capture has one only where somebody wrote it, or an earlier `/docs-verify` run composed it and committed it. Where there is none, walk the flow yourself and consider writing the file as you go — `/docs-verify` composes one at step 6 where the unit has none, but proposes no captures, so on such a page a slot comes only from a file somebody wrote. The steps' format is fixed now so that a browser driver can execute the very same file later, without anybody rewriting it; what the format has gained since for a person alone, the claims a walker attests, is one no driver runs.

A walkthrough lives at **`<top>/.dev-workflows/walkthroughs/<id>.yml`**, where `<top>` is the git top level of the documentation repository — the same home as the backlog and the profile, and not the content root, which matters where the site sits in a `site/` or `website/` directory below it. The unit records the **id** and never the path. This is a walkthrough's shape, save what a walk adds — each step's answer and the stamp — and a capture's optional image, which [Evidence and walkthroughs](reference/docs-evidence.md) describes. Keep the `# prettier-ignore` lines in one you write by hand: they [keep Prettier off the file](reference/docs-backlog.md#if-your-repository-formats-yaml).

```yaml
# prettier-ignore
walkthrough:
  id: W-001
  unit: U-001
  role: customer
  environment: docker              # which environment it was written against
# prettier-ignore
preconditions:
  - "catalog seeded"
  - "signed in as customer"
# prettier-ignore
steps:
  - n: 1
    action: navigate               # navigate | click | type | select | wait — and no sixth
    target: "/orders/new"
    expect: { kind: heading, text: "New order" }
# prettier-ignore
captures:
  - { slot: img-order-form, after_step: 1, shows: "the empty order form" }
```

**The action vocabulary is closed at those five words**, because a driver has to implement every one of them and a verb a writer invented is a verb no driver supports; a step you cannot express with the five is worth reporting rather than working around. `expect.kind` is deliberately *not* closed. Each entry in `captures` names a **slot** — a placeholder in the page, which the screenshot you take then fills; on a page `/docs-write` drafted it is already there, as a `<!-- docs-image-slot: <slot> -->` comment, and on a page written by hand you leave it yourself — so `slot` is the name that connects the image you produce to the place it belongs. On a page drafted for a `captured` unit, `/docs-write` writes the screenshot its capture took on the line directly after each slot's comment, so the slot reads as filled while it stays there.

**For a page `/docs-verify` walks (step 6) whose slots are not filled yet, keep each capture outside the repository until then:** it asks for each image after the step its slot follows — or, for a step walked outside the session after `--prepare`, once it takes the answers — and places it itself — under `in-repo`, the file you name, at `<images.root>/<unit-id>/<slot>.<extension>`, or `<content root>/internal/assets/<unit-id>/<slot>.<extension>` for an internal page; under `object-store` or `cdn`, the URL you uploaded it to — and writes its reference. A copy you saved into the repository first would stay there beside the one it places, unreferenced. The table is where images go, and how you place one by hand on a page it does not walk.

**Where the images go is the profile's `images.policy`, and it has three values — check which one your repository records before you place anything by hand:**

| `images.policy` | Where a screenshot goes | Replacing one |
|---|---|---|
| `in-repo` (the scaffold's default) | Committed under `images.root` (default `docs/assets`) and referenced by relative path — **but an internal-only image goes under `docs/internal/` instead**, see below | Overwrite the same path — one path per slot, never a new filename beside the old one |
| `object-store` | An S3-compatible bucket; every public-build URL must resolve under `images.public_prefix`, internal media under `images.internal_prefix` | Overwrite in place, as above — and sweep orphans, since deleting a page does not delete its objects |
| `cdn` | You upload it and supply the URL; no binary is ever committed | A CDN URL is immutable, so a replacement is a **new** URL and the page edit is a URL swap |

Under `in-repo`, `images.max_bytes` (default 300 KB) is the CI budget checked per image, and one over it fails that check — prefer SVG, then an optimised PNG. `images.root` and `images.max_bytes` mean nothing under the other two policies, and `images.public_prefix` means nothing under `in-repo`. **Record `images.root` where your build serves images from a folder no content root holds** — a Docusaurus site's `static/img`, say: a root the profile records is trusted wherever it lies, while the default, `docs/assets`, taken where the profile records none, is used only where one of the profile's content roots holds it. Where none does, no command places a public image there — the site's build is not known to serve it — and `/document`, `/docs-capture`, `/docs-verify` and `/docs-write` each name `images.root` as the field to set instead. [`/docs-profile`](commands/docs-profile.md) records it for you where your pages already keep their images in one folder of a plain name — ASCII letters, digits, `.`, `_`, `-` and `/`, opening with a letter, a digit or `_`, as [`/docs-capture`](commands/docs-capture.md) requires of an image's path, so never GitBook's `.gitbook/assets` — and asks you which folder to record where they keep them beside each page or in several; where no page references a committed image yet, it records none, so set it by hand where your build serves images from a folder no content root holds. The commit scan counts the root, recorded or the default, as documentation.

**Under `in-repo`, an image only internal pages may see belongs under `docs/internal/` and never under `images.root`.** This is the trap in the step, and it is invisible from inside the repository: a file under `images.root` is copied into **both** builds whether or not any page references it, because MkDocs copies the content tree and does not trace references. So a screenshot of an internal screen, saved to the shared assets directory and referenced only by an internal page, **ships in the public site** — and neither CI gate fires: nothing links into `internal/`, and an image cannot carry the visibility marker the second gate greps for. Knowing the rule alone is not enough here, which is why the mechanism is spelled out: the instinct that an unreferenced file is harmless is exactly the instinct that is wrong. The same separation that drops internal *pages* from the public build drops internal *files*, and it works on path and on nothing else. [Documentation visibility](reference/docs-visibility.md) is the whole model.

### 6. Verify the marked claims — `/docs-verify`, or by hand where it cannot

Run [`/docs-verify`](commands/docs-verify.md):

```
/docs-workflows:docs-verify --next
```

It takes the next unit whose `blocked_by` is empty and that is either `drafted`, its page still opening with the page-level marker, or `stale`, which is how you mark a finished page that has gone wrong (step 8) — or name one, `/docs-verify <unit-id>` — and verifies the page by its audience's method. A unit the default branch moved on after the branch or commit you stand on left it — or holds further along, where no merge base can be read — is never verified from there: `--next` passes it over, and a unit you name stops the run before the question that shows its page, so no page or backlog change is written. It asks once before it scans a repository, composes a walkthrough or writes anything but the profile's redaction, where it held a credential, and what its fetch of `origin` writes, the default branch settled as in step 4, showing the page, what it will read and every build and lint command it will run. Then:

- **A user page is walked with you.**

  Its unit's entry needs a `walkthrough:` line — `null` where it has none yet. The run first builds the site as it stands, so that you know before you walk whether it can be built: a failure is put to you, and where it is at another page the run names that page and recommends that you stop and mend it first. Then an Opus agent reads the page, never the code, and composes a walkthrough whose steps observe every claim on it, or adds the steps an existing one misses — a claim no step can observe, such as a sentence of rationale, it lists for you to attest — and you see every step and every claim to attest it proposes before any is written and, where there are any, are asked whether to write them — *Cancel* writes nothing and leaves the unit as it was, as the [`/docs-verify` page](commands/docs-verify.md) says; for a new walkthrough you name, once, the environment you walk it in.

  Then the run asks you each step in turn — `confirmed`, `differs` with what you saw, or `blocked` with why, and, for a button or a route found under another name or no longer offered, whether to change the step and the page's instruction to its name now, or drop both — then each claim to attest — true, with how you know it, not true, with what is, or that you cannot tell — and writes each answer into the walkthrough as you give it.

  Where the page carries image slots and the profile records its `images` settings, it asks for each image after the step its slot follows (a slot whose comment the page already follows, on its next line that is not blank, with an image that resolves — a URL, or a file in the repository — it asks nothing, and the image you give for a slot whose next line opens with an image that does not resolve takes that image's place), and, once the walk passes — every step answered, none blocked but one you confirmed the product no longer offers, where the run can remove it, each differs with what you saw, and each claim to attest answered true with how you know it, or not true with what is — and you have given any, whether they show nothing that must not be published, where you can leave single ones out.
- **Or a user page's walk is prepared, for somebody to walk outside the session.**

  `/docs-verify <unit-id> --prepare` composes or extends the walkthrough the same way, shows you every step and every claim to attest it proposes and, where there are any, asks whether to write them, then stamps it for the page as it stands — clearing any answer it held — commits it, with the unit's `walkthrough:` naming it where it did not, and prints a checklist: what to walk, with the branch and commit that hold the walkthrough, the stamp to leave as it is, the role, the environment and the preconditions, each step with what it should show, each claim to attest, each screenshot slot and whether the run that takes the answers will ask for its image — and, for one it will, the size limit and file types, or the address prefix its URL must open with, and, for an internal page whose images go to a CDN, that an image there is public — and how to write each answer on its step or its claim.

  It asks you no step and no claim, runs no build or review, and leaves the page and the unit's status as they are; like any run that commits, it asks once to push the branch and, on a GitHub- or GitLab-hosted repository, open its pull request, and prints the draft, for you to paste wherever it neither opens a pull request nor finds one open.

  Whoever walks it — you, or somebody with the environment — answers each step as the table under *By hand* below says, and each claim as the checklist says, writes each answer on its step or its claim in the walkthrough file, leaves the stamp and the page as they are, commits the file on the branch the run committed it on, which the checklist names, and runs `/docs-verify <unit-id>`, which shows you the answers and asks whether to take them.
- **An engineering page is read**, in the code at today's commit of every repository the page's `evidence:` names, and in its architecture decision record at the specs repository's default branch; where an entry records an older commit, the report shows that reading too. It asks about each claim the decision record and the code state differently, and shows you the readings and asks again before it changes anything.

Then, outside a prepare, it rewrites each claim that reads otherwise to say what you saw or what was read, removes the page-level marker where the page carries it, holds the page to the style check, the builds and an Opus review, and commits the page — with a user page's walkthrough and images — and the unit's move to `verified` in one commit on a branch. It asks once to push the branch and, on a GitHub- or GitLab-hosted repository, open its pull request, and prints the draft, for you to paste wherever it neither opens a pull request nor finds one open.

**Where a claim does not resolve**, nothing on the page changes. The unit keeps its status and gains `blocked_by: [claims-unresolved]`, that record is committed, and the report lists each claim and why:

- on an engineering page, its code or decision record does not settle it, an evidence path is gone, or is one the run never reads (a link, a submodule, a file above 1 MiB, a file under the documentation, a repository above 50,000 files or 512 MiB), or the decision record and the code disagree and you leave it undecided, or you say that a reading is wrong;
- on a user page, only another role can observe it, or a walkthrough cannot for want of a precondition it does not hold or, being new, cannot hold beside its others, or the composer's map leaves out a claim that carries a marker.

Edit the page or its source for each claim — or, for one a walkthrough being extended cannot observe for want of a precondition it can hold beside its others, add it to the walkthrough's `preconditions:`. Correct or remove each evidence entry that is gone or never read, commit, clear the token and run it again. Or verify the page by hand, as below, and move the unit by hand.

**An explanation page** states the product's rationale, which no walk observes, so the run asks you to attest each such claim after the walk, with how you know it. An answer that you cannot tell still lets you answer the claims after it, asks for no screenshot, and ends the run with the same token, the walkthrough committed with your answers.

**Where a walk does not finish** — you stop, a step stays `blocked` or unanswered, a last click failed and has no new name, a claim to attest stays unanswered, a later gate fails, or you cancel once the walk has begun — the run commits the walkthrough with every answer given, and no token, save the *Can't tell* answer above — unless the walkthrough changed under it or could not be written, which the report names. `/docs-verify <unit-id>` then offers to take those answers, walks the steps left and asks the claims left. A step `blocked` because the product no longer offers what it names is removed on your answer in any walk that allows it, and otherwise stays blocked until you mend it by hand, as the [`/docs-verify` page](commands/docs-verify.md) says; where the mend corrects the page, the run after it walks every step again.

**Where it could not read a repository this time** — you skipped it, or its scan or its copy failed or ran out of time — it writes no token and commits nothing: make that repository readable and run it again.

**By hand, for a page `/docs-verify` cannot verify.** For a user page, walk the steps in a real environment and answer each one:

| Answer | Means | You also write down |
|---|---|---|
| `confirmed` | it did what the step said it would — or, on a last click the page says nothing more about, what the page is for | nothing |
| `differs` | it worked, and showed something else — a control the step names, found under another name, too; one not found is `blocked`, unless the step expects it hidden or gone, when that is `confirmed` | **the text you actually saw** — for a renamed control, its name now and what the step then showed — required |
| `blocked` | you could not establish what the step did — or, on such a last click, it did not do what the page is for, whatever it showed | why: a precondition unmet, an environment that would not start, an expected result you had no way to check |

**Writing the observed text down on a `differs` is what pays for the exercise.** "Step 4 failed" sends somebody back to the environment to find out what it says instead; "step 4 shows *Create order*, not *New order*" **is** the page edit, already written by the person who was looking at the screen. A `differs` with nothing written down is an incomplete answer — do not record it until you have the text in front of you.

Answers go back into the walkthrough file, on the step they belong to, and **each field beside the outcome belongs to one outcome**: `observed` carries the text you saw and is written on a `differs` and on nothing else; `note` carries the reason and is written on a `blocked` and on nothing else; and `renamed`, the name a control or a route has now, to which `/docs-verify` changes the step and the page, goes on a `differs` alone, as `gone: true`, which it writes where you confirm the product no longer offers what a step names, goes on a `blocked` alone. A note on a `confirmed` step is a comment nothing has a rule for. **Verifying by hand, you write no stamp.** A later `/docs-verify` run takes only answers recorded behind a stamp naming the page as it stands, and clears the rest when it walks, so answers in a walkthrough that carries no stamp do not count. Answers you add by hand behind a stamp that still names the page as it stands — one a stopped walk or a `--prepare` left — count as any others there do: the run's question shows them and names the file's source, never who wrote them, since a stamp does not prove that anybody walked.

```yaml
  - n: 2
    action: click
    target: { label: "Add item" }
    expect: { kind: visible, label: "Item details" }
    result: { outcome: differs, observed: "Line item details" }
  - n: 3
    action: click
    target: { label: "Submit" }
    expect: { kind: visible, label: "Order placed" }
    result: { outcome: blocked, note: "payment sandbox would not come up" }
```

**For an engineering page you verify by hand**, re-read the code at the ref the evidence entry records, and again at today's commit. There is no environment to stand up and nothing to walk — the reading is the whole of it.

**A release version's *What's new* page**, which `/docs-verify` refuses, is a user page you verify by hand: check each change it describes against the product, as a user meets it, then dispose of its markers and set its status as below. Of the lines `/docs-write` wrote above and below its drafts, take off the page-level marker alone. Leave `<!-- prettier-ignore-start -->` and `<!-- prettier-ignore-end -->`: your readers do not see them, and without them Prettier changes the drafts, after which no command puts the page together again.

**Then dispose of each marker.** A claim that survives becomes prose and its `[NEEDS CLARIFICATION]` marker comes off, because the claim has been settled. One that does not **stays marked** and ships marked — there is no third disposition, and "the page is being published now, so let us tidy that up" is not one of them.

**A drafted page's own marker comes off once every claim is settled.** A page `/docs-write` drafted carries a marker for the page as a whole, saying it has not been checked against the product: its first body line, or, on an internal page, the line after `<!-- docs-visibility: internal -->`, which stays where it is. `/docs-verify` removes it in the commit that verifies the page; by hand, remove it once you have walked or read every claim on the page. Until it is gone, a `--refresh` that meets the page lands its unit on `drafted`, never `published`.

**Then set the status, and the two cases end differently.** A page you resolved every marker on goes `status: verified` — for a page `/docs-verify` verified, its commit has already made that move — and then `published` when the page actually ships. **A page still carrying a marker takes `drafted` and stops there** — it may be merged and deployed with the marker showing, which is what *ships marked* means, but its unit may not reach `published` by any route: not the ordinary one, which runs through `verified`, and not the `--refresh` reconciliation, which reads the page, finds the marker and lands the unit on `drafted` itself. Resolve the marker and the unit moves on; until then the grid says, correctly, that this one is not finished.

**`verified → published` has no command behind it, now or later** — that transition is a branch merged and a site deployed, which happens in your repository. It is worth knowing which arrow that is, because `published` is the state the coverage fraction counts, and there is deliberately no arrow from `drafted` straight to it: if there were, the grid could go green over pages the family knows it never walked.

---

## Then, on a cadence

### 7. `/docs-audit --refresh` — when the product grows a surface

```
/docs-workflows:docs-audit --refresh
```

Run it after a new integration, a new role or a new release, so the denominator grows with the product rather than freezing at day one. It re-derives the sources, the surfaces and every coverage figure against today's code. What it cannot read it keeps as it stood, and says so in its report: the decision and release surfaces, with the commit they were last read at, where it cannot read the specs repository, as where `$SPECS_PATH` is unset in that session; and the surfaces of a code repository, or of the part of one, that it cannot read.

**It is read-only about your edits:**

- every unit you added stands, and so do your tutorial picks;
- a priority or a reason you edited stands, with the re-derived one reported beside it rather than written over it, while a priority or a reason you did not touch follows the code;
- a candidate you marked `picked: true` becomes a unit — once, with its id recorded so no later run mints a second page for the same journey.

**What has gone is marked, never deleted.** A unit whose surface has left the scan, or a tutorial with a surface of its journey gone, is marked `blocked_by: [surface-removed]` and reported, and one whose recorded page is no longer there gets `[page-missing]` the same way; a surface none of whose files shows it any more may have moved as well as left the product, and only you can tell those apart. One no scan named while a file of it, a documentation page aside, still shows it, or leaves that open, is kept too, and the report names it. When the product drops a whole repository, take its entry out of `source_repos[]` in the profile before you refresh: that is what marks its units, never excluding it when the run asks.

### 8. `/docs-drift` — look again at finished pages

```
/docs-workflows:docs-drift
```

**Run it, and look at each page it lists.** A finished page — one whose unit is `verified` or `published` — records in its `evidence:` which files it rests on and the commit each was read at. [The command](commands/docs-drift.md) compares those files with what their repositories' default branches hold today. An agent then reads the pages whose files changed, at most twenty a run, and the report shows the sentences a change may have made wrong, each beside that change. A page whose files changed and that no agent read — past the twentieth, its change too large, or not text — is listed with the reason, and so is one the agent could not judge: read those yourself. **A release version's *What's new* page** is compared with that version's release-notes drafts instead, as soon as the page is drafted, and the report names each drafts file that changed. It is a list to look at, not a verdict, and the command changes no page and no unit's status: both are yours.

**A page that is still right** needs its evidence brought up to date. Set the `ref` of every evidence entry the page has in the repository of the change to the full commit the last lines of the report give for that repository; where the path it names is gone, point the entry at the path that holds that code now, with that commit as its `ref`, and take it out only where nothing took its place. Commit the page: until you do, it comes back on every run. The short commits beside the page will not do: an entry that holds one is out of form, and the next run does not compare it. A *What's new* page whose drafts changed is never brought up to date this way: mark it, below.

**A page it did not compare may have changed all the same.** The report names each such page and why, and counts the pages that record no evidence at all. Where the reason is one you can cure, such as a repository with no clone here or an entry out of form, cure it and run again. For the rest, read the page yourself, or let its review date, below, bring it back.

**A page past its review date**, the `review_by` in its frontmatter, may be wrong with no file changed: a product renamed, a process changed, a policy that moved. The report names the finished pages past theirs: read each again. A page that is still right takes a new date. One that is not, you mark as below, like any other.

#### A page that is not right

You mark the page's unit `stale`, with the reason. Then one command checks the page against today's product, or puts it together again. Your readers see the page as it is until the branch with the corrected one is merged.

**1. Mark it.** In `.dev-workflows/docs-backlog.yml`, find the page's unit, and put the two lines the report prints under the page in place of the unit's `status:` line:

```yaml
    status: stale
    stale_reason: "published; src/orders/new.tsx 3f6c2a7..9b1d0e4; label \"Add item\" is now \"Add a line\""
```

They paste as they are printed. Where the unit already has a `stale_reason:` line, `stale_reason: null` included, they take the place of that line too. Where the report prints no lines under the page, or for a page you found yourself, write the two with a few words of your own as the reason, on one line and always in double quotes, a `"` inside it written `\"` and a `\` written `\\`. **Each of these makes the whole backlog one the commands cannot read:** a unit that holds `stale_reason:` twice, a reason on two lines, a reason with a colon and no quotes, and a bare `"` inside the quotes. Never leave the reason out: the next run shows it to you, and where two branches mark the same page, it makes git stop at the merge, so that neither mark is lost. Where you mark a page again and have nothing new to say, change the word after `status:` alone, and leave the comment `# out of stale …` that ends that line or the next: the last move out of `stale` left it, and it makes git stop at a merge that would lose your mark.

**2. Look at the page's evidence, in the same commit.**

- **On a user page**, set the `ref`s as for a page that is still right, above. `/docs-verify` walks such a page in the product and leaves its evidence as it is, so without this every later report lists the page again.
- **On an engineering page**, leave each `ref`: `/docs-verify` compares with it, and then sets it. Correct only an entry whose path is gone, path and `ref` together, as for a page that is still right: otherwise `/docs-verify` blocks the unit.
- **On a *What's new* page**, change nothing. Where the report says that a drafts file's heading differs from the version, and its drafts are that version's, correct the heading and merge it before you mark the page, and run the report again: `/docs-write` leaves those drafts out.

**3. Commit on a new branch of your own, cut from the default branch once you have pulled it, and run the command for the page from there.** The command asks whether to continue on that branch: do, so that its pull request carries the mark with the corrected page.

- **For a user page or an engineering page**, `/docs-workflows:docs-verify <unit-id>`, which is step 6. It asks you nothing about a screenshot that is already on the page: look at each one yourself, and replace one that shows the old screen.
- **For a *What's new* page**, `/docs-workflows:docs-write <unit-id>`, which puts the page together again from its version's drafts and leaves the unit `drafted`. Where somebody has edited its text, or a formatter has changed it, which the report says as *edited since it was assembled*, no command replaces it: correct it by hand, below. After the run, check the page by hand, as step 6 says.

**4. Where the page was live, set its unit to `published` again**, once the branch is merged and the site deployed. A page marked `stale` does not count as published, and no command marks it so again for you. The coverage figures in the backlog show either change only after the next `/docs-audit --refresh` (step 7).

**Where the report says *blocked***, no command takes the unit yet: settle what its `blocked_by` names, and clear it, first.

**By hand instead.** You can correct the page yourself, and for some pages a command tells you to. Edit it where it stands, keeping its path and its `unit:` line, and mark each claim you can no longer ground rather than leave it standing. Set each `code` and `artifact` evidence entry's `ref` to the full commit you read it at — on a *What's new* page, with one entry for each drafts file it now rests on, and no other — and give the page a new `review_by`. On a *What's new* page, copy each draft as its file holds it, and keep all of them between the lines `<!-- prettier-ignore-start -->` and `<!-- prettier-ignore-end -->`, a blank line inside each; write the two where the page has none. Mark the unit `stale`, with its reason, in the same commit. Then:

- **Check every claim as step 6 says**, and set the unit to `verified`, with `stale_reason: null`.
- **Or leave the check for later**: set it to `drafted`, with `stale_reason: null`, and put the page-level marker back, character for character — `[NEEDS CLARIFICATION: this page was drafted from the product's code and specifications and has not been checked against the product itself.]` — where a drafted page carries it: the first line of its body, after the internal marker on an internal page, with a blank line under it. `/docs-verify` takes no `drafted` page that does not open with that marker, word for word. A formatter may break it over lines, and it is still the same marker; the blank line keeps such a formatter from joining the text below to it.

**Whenever you take a unit out of `stale` by hand, put the time after that `null`**: `stale_reason: null # out of stale <today's date and time>`, as in `stale_reason: null # out of stale 2026-12-24T09:30:00Z`. The commands leave the same comment. Without it, git can merge two branches that moved the same unit and never stop, and one of the two moves is lost.

**Marked by mistake.** Set the unit back to `verified`, and then to `published` where the page is live — or to `drafted` where the page still carries the page-level marker, since nobody has checked it yet. Set `stale_reason: null # out of stale <today's date and time>` with it. Where a report listed a user page or an engineering page, bring its evidence up to date too, as for a page that is still right, or the next one lists it again. A *What's new* page stays listed until its drafts are on it: a new `ref` alone would only hide that they are missing.

**Where git stops at a merge**, two branches moved the same unit. In `.dev-workflows/docs-backlog.yml`, keep the status that comes first in this order: `stale`, `drafted`, `verified`, `published`. Save where one of the two is the next step on the other's work, as a page drafted, squash-merged and then verified on the same branch: keep the later status, and that branch's page. Where the status you keep is `verified` against `published`, move the unit on to `published` again once the merged page is live. Where both sides hold the same status, keep all the lines of one side. Leave one `status:` line and at most one `stale_reason:` line in the unit, and each block, such as `units:` or `surfaces:`, once in the file: two of any make the whole backlog one the commands cannot read. With `stale`, keep the `stale_reason:` line of the side that marked the page. With any other status, keep a line that ends in `# out of stale …`, where one side has it: it makes git stop at the next such merge. With `drafted`, put the page-level marker back on the page where the merge left it without one, as *Or leave the check for later*, above, says.

**A merge can still lose a mark that has no reason**, where the comment was missing: somebody moved the unit by hand without writing it, or removed it together with the mark. You can tell by a unit at `verified` or `drafted` while `git log -p -- .dev-workflows/docs-backlog.yml` shows a later `status: stale`. Mark the page again, with a reason.

**A page still `drafted` needs no mark**, since nobody has verified it yet: rewrite it where it stands, its unit stays `drafted`, and step 6 covers the rewrite. A drafted *What's new* page whose drafts changed is the exception: mark it, and `/docs-write` puts it together again. Where the report says it was edited, put the changes on it by hand and set its evidence as *By hand instead* says: its unit stays `drafted`.

---

## What to expect, stated honestly

The four user page types do not cost the same, and one of the four prioritisation signals — *write first what can be grounded now* — leans the ranking the same way:

| Page type | What it takes |
|---|---|
| `reference`, `explanation` | Ground almost entirely from code; `/docs-write` drafts them, a batch included, and little human input remains beyond walking the draft |
| `how-to` | **Requires** a capture — a sequence of screens is not derivable from routes: `/docs-capture`'s before the draft, in the session or from a folder, or yours by hand after it; a batch leaves it out |
| `tutorial` | Needs a human to choose the journey first (step 3), then a capture, as a how-to does; a batch leaves it out |

So the realistic order front-loads reference and explanation — which is also where a reader with no documentation at all gets the most immediate value, and the cheapest way to make a portal stop being empty. It is a lean and not a rule: the signal that outweighs every other is *does this page's absence block the primary journey*, which points squarely at how-tos, and a separate rule biases a **high-churn** surface away from step-by-step toward explanation and reference because those survive churn. A ranked backlog is the resultant of all four signals, not of this table.

**Done is a threshold, not a feeling.** Every unit whose `priority` number is at or below the backlog's `threshold` — priorities 1 and 2, at the seeded value of 2 — save one you marked `not-planned`, has reached `published`, and every claim on the pages behind them is either evidence-backed or visibly marked. **Those two halves are not independent:** a page that still carries a marker ships with it showing, and its unit stays at `drafted` and counts toward nothing, so *visibly marked* describes what a page may look like on its way to done and never what a `published` unit rests on. The threshold is a number you set: the first run seeds it at 2 and says so, `--threshold <n>` sets it, and every later run writes back whatever you left there.

## See also

- [`/docs-init`](commands/docs-init.md) — step 1: what the scaffold writes and what it leaves on the branch.
- [`/docs-serve`](commands/docs-serve.md) — step 2: starting, stopping and checking the dev server.
- [`/docs-audit`](commands/docs-audit.md) — steps 3 and 7: the flags, the phases, the gates and every failure mode.
- [`/docs-write`](commands/docs-write.md) — step 4: the selectors, the consent, the gates, the commit and every failure mode.
- [`/docs-capture`](commands/docs-capture.md) — step 5 before the draft: the capture in the session and its resume, the folder convention and both its forms, the consent, the steps question, the commits and every failure mode.
- [`/docs-verify`](commands/docs-verify.md) — step 6: the selectors, the consent, the walk and the readings, the gates, the commit and every failure mode.
- [`/docs-drift`](commands/docs-drift.md) — step 8: what counts as a change, the report and what to do with each page it lists, its limits and every failure mode.
- [`/document`](commands/document.md) — the two modes, and what direct mode does with the prose of a page you write yourself.
- [The documentation backlog](reference/docs-backlog.md) — the file this route is worked through: each block, the status lifecycle, what the coverage fraction counts.
- [The coverage model](reference/docs-coverage-model.md) — surfaces, the page types a surface earns, and what decides the order.
- [Evidence and walkthroughs](reference/docs-evidence.md) — what a claim may rest on, what a marked claim looks like, and how a walkthrough is walked.
- [Documentation visibility](reference/docs-visibility.md) — the two-build public/internal split behind step 4's `visibility` warning.
- [Workflow overview](workflow.md) — all eleven commands of this plugin, including the ones off this route.
- [Getting started](getting-started.md) — install, the environment variables, and a first run end to end.
