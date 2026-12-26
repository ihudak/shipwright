# The documentation backlog

The audit's output is one file: **`.dev-workflows/docs-backlog.yml`**, a list of every page your product could have, what each one is about, which ones exist, and what order the rest are worth writing in. It is not a report you read once — it is a file you keep, edit, argue with in a pull request, and re-run the audit against.

This page explains what is in it and how to work with it. The runnable version — the one `/docs-audit`, [`/docs-capture`](../commands/docs-capture.md), [`/docs-write`](../commands/docs-write.md), [`/docs-verify`](../commands/docs-verify.md) and their agents execute — is the plugin's own backlog-format reference, listed on [References](references.md). The vocabulary the file is written in (what a surface is, what a page type is, what decides priority) is on [the coverage model page](docs-coverage-model.md).

## Where it lives, and why it is committed

The backlog sits at **the git top level of your docs repository**, in `.dev-workflows/`, beside the profile `/docs-profile` writes and the state file `/docs-serve` keeps. That is one home and not a per-site one: if your repository publishes two sites — a `site/` beside the code, a `website/` in a monorepo — there is still **one backlog**, because the denominator is your product's surfaces and publishing twice does not give you a second set of them.

**It is meant to be tracked in git and reviewed in a pull request**, exactly like the profile beside it. In a repository this plugin scaffolded it will be: the scaffold's `.gitignore` ignores only `/docs-serve`'s state file by name and deliberately not the `.dev-workflows/` directory. Your repository may not be one of those, and its own `.gitignore` may well have a line that catches this path — so the run checks, and if something ignores the file it **tells you the path, the rule and the file the rule is in, rather than force-adding past it.** The backlog is still written; you decide whether to change the rule. Committing it matters for more than review: `/docs-capture`, `/docs-write` and `/docs-verify` start only once the backlog and the profile beside it are both tracked and neither has changed since its last commit, and otherwise stop, naming the file to commit.

**Editing it by hand is normal.** It is one of the four ways a page gets into the backlog, and the intended way for anything the code does not imply — a migration guide, a policy page, a comparison, the question a customer actually asked. Because the file is reviewed like code, a hand-added page is a proposal somebody can disagree with rather than a private note.

## If your repository formats YAML

Four commands — `/docs-capture`, `/docs-write`, `/docs-verify` and [`/docs-drift`](../commands/docs-drift.md) — read this file line by line, one whole item to a line. A formatter such as Prettier, run by a commit hook or by hand, spreads a long item over several lines, and those commands then stop on the file.

**The audit writes the backlog so that Prettier leaves it alone.** Each block, and the threshold, stands directly under a comment line, `# prettier-ignore`. Keep each comment where it is, with nothing between it and the key below it, and Prettier changes nothing in that block but, at most, its line endings, whatever its settings.

**A backlog without those comments** — one an older release wrote, or one that lost them in an edit — gets them from the first run of `/docs-capture`, `/docs-write` or `/docs-verify` that changes a unit in it. Beside the change to the unit, that command's commit then shows a new `# prettier-ignore` line above each block, and above the threshold, where one was missing. That happens once.

**A commit that takes such a backlog through Prettier before that reformats it.** The commands' stop then says that a formatter has probably rewritten the file. Run `/docs-audit --refresh` once and commit what it writes: it reads the reformatted file, keeps everything you own in it, and writes it back in shape with the comments. Mending the one line the stop names is not enough: a formatter leaves many such lines, and does it again at the next commit. Where the refresh cannot read the file either, a line was left unfinished by hand: mend the line the refresh names, then refresh.

**Your own comments stay.** A refresh writes the file anew and puts each comment back with the entry it stood on — above it, or at the end of its line — or, where that entry is gone, above the block it was in. Write a comment on a whole block above its `# prettier-ignore` line, never between that line and the block.

**Another formatter does not read that comment.** Set it to leave `.dev-workflows/` alone, in its own settings, before you put anything back.

**A walkthrough and a capture's record are written under the same comments**, one above each top-level key, for the same reason: the commands read them line by line too. One that an older release wrote, or that you wrote by hand, may lack them, and a commit through Prettier can then put it out of shape. The command that meets it stops and gives one command to run. That puts the file back on its lines, changes no answer or other value, and adds the comments. Look at the change, commit it, and run the command that stopped again.

## When you edit it by hand

One item to a line. Put a text that holds `: ` or ` #` in double quotes. Indent a list deeper than its key. Use no tab, and no text that runs on under `|` or `>`. A stop names the line and one word:

| The word | What to change |
|---|---|
| `indent` | The line stands at the wrong column: a list's `- ` at its key's own column, most often. Move the list two spaces in. |
| `continuation` | The value goes on past its line, or holds `: ` without quotes. Put it on one line, in double quotes. |
| `unclosed-quote`, `unclosed-flow` | A quote or a bracket is not closed on its line. |
| `trailing` | Something follows a closed quote or bracket, or a comma is missing inside brackets. |
| `block-scalar` | The value opens with `\|` or `>`. Write it on the key's line, in double quotes. |
| `duplicate-key`, `units-twice` | A key stands twice, as after a merge that kept both sides. Keep one. |
| `key` | The key is quoted, or holds a character other than letters, digits, `_` and `-`. |
| `entry-opener`, `status` | A unit does not open with `- id:`, or has no `status:` of one word. |
| `tab`, `control`, `encoding` | The line holds a tab or a control character, or the file is not saved as UTF-8. |
| `anchor`, `alias`, `tag` | A value opens with `&`, `*` or `!`. Put it in double quotes. |
| `units-not-block`, `too-large` | `units:` has a value on its own line, or the file is above 8 MiB. |

## What is in it

| Block | Holds | Written by |
|---|---|---|
| `sources` | Every repository the run scanned, with the commit it was scanned at — and, after a refresh that could not read a repository, the entry an earlier run gave that one | The audit |
| `surfaces` | The denominator — every thing in the product documentation could be about | The audit |
| `units` | One entry per page: what it is about, who for, what type, what priority, what state — and, for a page marked out of date, why (`stale_reason`) | The audit, then you; `/docs-capture` to `captured`, or back by `--discard`; `/docs-write` to `drafted` with its `page_path`; `/docs-verify` to `verified`, or blocks it or names a walkthrough |
| `tutorial_candidates` | Proposed first journeys, one per role. **You pick** by setting `picked: true` | Proposed by the audit, picked by you |
| `coverage` | A fraction per audience-and-type cell | The audit, derived from `units` |
| `threshold` | The priority number at or below which "done" applies — 1 is the highest priority | Seeded at 2 by the first run, yours thereafter |

Two things in that table are worth reading twice. **`sources` records a commit, not just a name** — that is what makes the backlog checkable: the audit's own review looks for every file a surface rests on at that commit, and a page you write by hand takes the commit for its `evidence:` from there. It is not what shows that a page has gone out of date. A refresh writes it anew, so [`/docs-drift`](../commands/docs-drift.md) compares from the commit each page records in its own frontmatter instead. Each entry says which repository it is by its name and its `origin`, so that a run on a colleague's machine finds its own clone. A path an older release recorded is still read, and the next refresh takes it out. An `origin` that is itself a folder stands there as `file:///` and its last two names, or its last alone where it lies right in a home folder, and then the run asks where the clone is. And **`tutorial_candidates` is the one block the audit will not decide for you**: which journey a role should learn first is a judgement no scan can make, so the audit proposes and you pick by editing the file.

Your picks are safe from the next run. A `--refresh` never rewrites the four fields you own on an entry that is already there — the role, the journey, the rationale and `picked` — and only appends candidates for a role that has none, so `picked: true` is never quietly undone. The one field a run does write into an existing entry is `unit`, and only while it is still empty: when a picked candidate becomes a real unit, the run records that unit's id there, which is what stops the next run from minting a second page for the same journey.

**Two rules bind a unit you add by hand.** There is **at most one unit per surface, audience and page type** — a second is a duplicate that moves the coverage fraction without anything being written, and a page serving two roles is one unit with two roles listed, not two units. Give it a `priority` and a `priority_reason`: where the reason is missing, the next refresh writes both, over the priority you gave. And a unit for a page the code does not imply sets **`surface: null`** and gives its evidence on the unit itself. A refresh finds surfaces, so it can never tell you that what such a page is about has left the product, and every audit run tells you how many of these you have. Whether the page itself has gone out of date is found as for any other page: `/docs-drift` compares the sources the page records, and a page that records none relies on its `review_by` date alone.

**A refresh ranks a page again when the code behind it moves, unless you edited its rank.** Beside each reason it writes itself, the audit keeps a `reason_mark`, a short code made from the priority and the reason. Change either, and the code no longer fits: every later refresh leaves both as you wrote them, and its report gives what it would have written. To keep a rank you agree with, change a word of its reason: a comment beside it does not count. To hand a page's rank back to the audit, delete its `priority_reason:` line; a tutorial and a page with `surface: null` have no rank of the audit's, so theirs stay yours to write. Leave `reason_mark` itself alone. A backlog an earlier release wrote has no marks, so its priorities stay as they are until you delete that line in the units you want ranked again.

## The states a page moves through

Every unit carries a `status`. These are the transitions, and the only ones:

```mermaid
stateDiagram-v2
  [*] --> missing: "/docs-audit mints the unit"
  missing --> captured: "/docs-capture records the process a person performed as a walkthrough"
  missing --> drafted: "/docs-write drafts its page, or --refresh finds one with unchecked claims"
  captured --> drafted: "/docs-write drafts its page from the walkthrough, or --refresh finds one with unchecked claims"
  drafted --> verified: "/docs-verify walks or reads the claims, or a person verifies them by hand"
  verified --> published: "the page ships"
  published --> stale: "you find the page out of date, as from a /docs-drift report"
  verified --> stale: "the same, on a page that has not shipped yet"
  drafted --> stale: "a What's new page alone: its version's drafts changed"
  stale --> verified: "/docs-verify checks the page again, or you do by hand"
  stale --> drafted: "/docs-write puts a What's new page together again, or you rewrite a page and leave its check for later"
  missing --> published: "/docs-audit --refresh finds a page carrying this unit id and no unresolved claim markers"
  captured --> published: "/docs-audit --refresh finds a page carrying this unit id and no unresolved claim markers"
  captured --> missing: "/docs-capture --discard takes the capture back, before a page is drafted from it"
```

**Ten of those fourteen transitions have a command behind them today, and four commands write them: `/docs-audit` five of them, `/docs-capture` `missing → captured` and, under `--discard`, `captured → missing`, `/docs-write` `missing → drafted`, `captured → drafted` and, for a *What's new* page, `stale → drafted`, and `/docs-verify` `drafted → verified` and `stale → verified`.** The initial audit mints units as `missing`; a `--refresh` run that finds a page already carrying the id of a unit still `missing` or `captured` moves that unit to `published` or to `drafted`, by the test in the next paragraph; `/docs-capture` moves a `missing` how-to or tutorial to `captured` in the one commit that holds the walkthrough of the process a person performed and each of its screenshots kept in the repository, and, under `--discard`, takes a `captured` unit no page carries back to `missing` in the one commit that removes them, with any record of it — each screenshot a committed file references kept; `/docs-write` moves a `missing` or `captured` unit to `drafted` in the one commit that writes its page, tags the page with the unit's id and leaves the page-level marker on it, and moves a *What's new* page's `stale` unit to `drafted` in the one commit that holds the page put together again; and `/docs-verify` moves a `drafted` or a `stale` unit to `verified` in the one commit that holds its page with every claim settled — walked with you, or attested by you, on a user page, read in the code on an engineering page — and the page-level marker removed where the page carries it. Where a claim on that page does not resolve — on a user page, one only another role can observe, one needing a precondition the walkthrough does not hold, or one you could not attest; on an engineering page, one its code does not settle, or one resting on a file that is gone or that the command never reads: a link, a submodule, a file above 1 MiB, a file under the documentation, or one in a repository above its limits — `/docs-verify` leaves the unit's status as it was and commits `blocked_by: [claims-unresolved]` instead — a token that stops the unit until you edit the page, its evidence or its source for each claim, or, for one you could not attest, have what you lacked at hand, clear it and run the command again, or verify the page by hand and move the unit yourself. A walk that does not finish leaves the unit's status as it was, with no token, its answers committed in the walkthrough for the next run to take — save one in which you could not attest a claim, which takes the token, committed with the walkthrough — and so does a prepare (`--prepare`), its walkthrough committed stamped and holding no answer, for a walk outside the session. Marking a page `stale` is always yours: `/docs-drift` lists the finished pages whose recorded sources have changed, and the *What's new* pages, drafted ones too, whose drafts have, and moves none of them, since whether such a page is wrong is for you to judge. And a page `/docs-verify` cannot verify, such as one holding a claim only another role can observe, is verified by hand: **you make those moves by editing the file.** The diagram shows the model, not fourteen pieces of automation you have today.

**The refresh reads the page before it decides, and this is the part worth knowing if you write pages by hand.** A page with a `[NEEDS CLARIFICATION]` marker left in it has a claim nobody checked — that marker is exactly what you are meant to leave (see [Evidence and walkthroughs](docs-evidence.md)). So a refresh that found such a page and published its unit would put an unchecked claim straight into the coverage figure. It does not: **a matched page with no marker takes its unit to `published`, and a matched page with a marker takes it to `drafted`**, with the page, the unit and the marker count in the run's report. Resolve the markers, then move the unit to `verified`: a refresh reads a page only for a unit still `missing` or `captured`, so it never revisits one it left `drafted`. For a page whose body opens with the page-level marker a drafted page carries, `/docs-verify` walks or reads the claims and, where they resolve, makes that move; for any other page, and one it cannot verify, you make it by editing the file.

**`verified → published` has no command behind it either.** That is the page shipping — a branch merged, a site deployed — which happens in your repository rather than in a command here. **You mark a unit `published`.** It is worth knowing which arrow that is, because `published` is the state the coverage fraction counts.

**A page marked `stale` carries its reason.** It stands in the unit's `stale_reason`, on the line under `status:`, in double quotes:

```yaml
    status: stale
    stale_reason: "published; src/orders/new.tsx 3f6c2a7..9b1d0e4; label \"Add item\" is now \"Add a line\""
```

It gives the status the unit had, the file that changed with the two commits it was compared between, and what changed. `/docs-drift` prints both lines for you to paste, and a few words of your own do as well. Keep it on one line, in double quotes, a `"` inside it written `\"`, and in the unit once: put a new reason in place of the one that stands there. The command that corrects the page sets it to `null` and leaves a comment after it, `# out of stale` and the time — at the end of the `status:` line where the unit has no `stale_reason`. Where you move the unit yourself, you write both. The comment makes git stop at a merge with a branch that moved the same unit, so leave it where it stands when you mark the page again. Step 8 of [The documentation route](../docs-workflow.md) says what to do with a page that has gone wrong, from the mark to the page being live again, and what to keep where git stops.

**There is deliberately no arrow from `drafted` to `published`, and that missing arrow is doing real work.** `drafted` means a page exists whose claims have not been walked — the writing pass leaves markers behind exactly where it could not confirm something. If a page could go straight from there to `published`, the coverage figure would go green over the pages nobody checked, which is the one number in this file worth having. The only route runs through `verified`.

The arrow from `missing` to `published` is not that same jump under another name. It fires only when a page already exists carrying the unit's id **and carrying no unresolved marker** — which means **a person wrote that id onto the page, or a page `/docs-write` drafted lost its page-level marker — to a person who verified it by hand, or to `/docs-verify` once every claim was walked, attested or read — and nothing left in it says a claim went unchecked**, and the audit is recording that judgement rather than making one of its own. A page `/docs-write` drafted keeps that marker until it is verified, so one whose unit's move a merge lost lands on `drafted`, never here, while the marker stands. Worth knowing what it rests on, though, where a person tagged the page: that tag, and no walkthrough. The absence of a marker means nobody recorded an unresolved claim, not that anybody walked one — the page's `review_by` date and the evidence rules are what catch that later.

**The arrow from `captured` to `published` is the same arrow, for a unit `/docs-capture` captured.** `/docs-capture` writes no unit id onto any page, so a page carrying a `captured` unit's id is one a person tagged — or a drafted page whose unit's move a merge lost, which, while its marker stands, lands on `drafted`. The one difference is in what the figure rests on: such a unit names a recorded walkthrough, but nothing checked the tagged page against it, so the figure still rests on the person's tag alone.

## What the coverage fraction counts

`coverage` reports, per audience-and-type cell, **the fraction of that cell's units that have reached `published`**. Not the fraction whose page exists. A unit can have a written page, a `page_path` and a status of `drafted`, and contribute **nothing** to the numerator — which is the point: a coverage grid that counted prose would be green the moment somebody typed, and this one only moves when a page has been checked and shipped. A `captured` unit counts in its cell's denominator and never in its numerator, for the same reason: a recorded walkthrough is a process somebody performed, not a page checked and shipped.

**A page you marked not planned counts in neither half**, nor towards *done*, and the report says how many there are ([below](#a-page-you-do-not-want)).

Every figure is recomputed from the `units` list in the same run that writes it. If you hand-edit a status, the number is stale until the next run; re-running the audit is what settles it.

## One trap worth knowing before you hand-edit

A unit carries both `visibility` (`public` or `internal`) and `page_path`. They look independent and are not. **The two-build split decides by path**: a page is internal because it sits under `docs/internal/`, which is what the public build drops. Nothing in either build reads `visibility`.

So a unit marked `visibility: internal` whose `page_path` is outside `docs/internal/` describes **a page that ships publicly**, and no build will complain — the link gate passes because nothing crosses a boundary, and the marker gate passes because the page carries no internal marker to find. The field says one thing and the artefact does another. If you set `visibility: internal` by hand, put the path under the internal tree in the same edit; the review gate checks the pair, because neither field is wrong on its own.

## What a run will never do to this file

- **Delete a unit it found in the file**, unless you say so at the review. A `--refresh` that finds a unit's surface, or one a tutorial's `journey` names, neither in the scan nor in one of its files marks the unit `blocked_by: [surface-removed]` and reports it, leaving the status alone. It may have moved to other files, or the feature may really be gone, and a run cannot tell those apart. Deleting it is your call. A refresh that could not read the specs repository marks no unit about a decision or a release: it keeps their surfaces, and the commit they were last read at, as the file had them. Nor does a refresh mark a unit about a code repository, or part of one, that it could not read, or that you left out of the run. A unit whose `page_path` no longer resolves gets the mirror treatment — `blocked_by: [page-missing]`, reported, status untouched — where no page carries its id: a page that was deleted, was moved without its `unit:` line, or was never committed look identical from here, and clearing a `published` status would erase the record that a page once shipped. A page that was moved with its `unit:` line is found, and the unit takes its new path.
- **Write a coverage figure it did not derive from the units in the same run.**
- **Mint a second unit for a tutorial candidate it has already minted one for.**
- **Overwrite your tutorial picks.**
- **Drop a key it does not know.** An `owner:` you added to a unit stands as you wrote it, and the report names it once.

## A page you do not want

**Keep its unit, and write `blocked_by: [not-planned]` in it.** With `--next`, `/docs-write`, `/docs-capture` and `/docs-verify` then pass it over, a run that names it stops, and no refresh plans the page again, since its place is taken. A unit you delete comes back: while its surface stands, the next `--refresh` finds the place empty and adds the page again, under a new id. Delete a unit only where its surface has gone. A unit kept this way counts nowhere: not in the coverage figures, not among the pages still to publish, and not in *done*. The audit's report says how many there are. [`/docs-drift`](../commands/docs-drift.md) still compares its page where one is finished, since somebody may be reading it. To have the page after all, take the token out. The figures in the file follow at the next refresh, both ways.

**A tutorial you do not want** works the same way: leave its entry in `tutorial_candidates` with `picked: false`. A role that has an entry gets no new proposal, and one you delete is proposed again.

## See also

- [The coverage model](docs-coverage-model.md) — surfaces, page types, and what decides the order pages get written in.
- [Evidence and walkthroughs](docs-evidence.md) — what a page's claims are allowed to rest on, and how a claim gets checked.
