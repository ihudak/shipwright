# Follow-ups

A follow-up is a line written into the specs tree for something a command's run surfaced but could
not finish itself — a manual publish step, an edit somebody else owns, a gap between the PRD and the
code. It outlives the session, which is the whole reason it is written down rather than just
reported.

## The line

Plain markdown, in a plain checklist:

    - [ ] <one imperative line naming the out-of-scope action> — <why it is out of scope>

No effort symbols, no priority glyphs, no tags, no dates. **That is deliberate, not an
omission**: the list lives in the specs repo, where none of that would render and all of it would be
noise.

Where a follow-up refers to something the run already wrote, the line links it rather than
summarising it — a summary in two places is one that drifts in one of them.

## Where it lands

**`follow-ups.md` in the folder the run resolved**, appended, alongside the artifacts the follow-ups
are about — save that `/dev-workflows:implement` writes into the folder of the unit it implemented, the Epic's whether you named the Epic or its picker chose it under a PRD, so one unit's follow-ups land in one file, `/dev-workflows:conformance` writes each follow-up into the folder of the unit whose [`/fix`](../commands/fix.md) or `/implement` run it asks for — an Epic's, or the PRD's where the PRD has no Epics — even on a PRD run, and `/security-workflows:scan` writes its line for the product architect into the folder that holds the PRD, the Epic's parent on an Epic run, while each finding's line goes into the unit's folder. Verbose context — a table, a multi-step note, a paste-ready draft — goes in the same file
as a section below the checklist, and the line links it.

**No folder resolved → report-only.** The follow-ups stay in the Final Report and the run says so.
Nothing is ever written into your working directory, which may be a code repository.

**The run found `$SPECS_PATH` misplaced or its environment changed since its preflight, or stopped because its environment no longer matched its session file's → report-only too**, whether or not a folder resolved: nothing is written
under `$SPECS_PATH`, and the notice says that is the reason.

That is the whole ladder.

## A ticked follow-up

**A follow-up is a request, and its tick says that the change was committed — never that the defect is closed.** `/fix` ticks the line of each fix it commits, and so does `/implement` for a fix `/conformance` or `/security-workflows:scan` queued. Both tick right after they record the commit, so a run that commits nothing ticks nothing. Any other follow-up a run answered is yours to tick once its change has merged: the run's next step names it.

**Closing stays with the two checks.** `/conformance` marks its entry resolved once the code satisfies the requirement, and ticks a line still open for it. `/security-workflows:scan` closes a finding on evidence. Whichever of them still finds the defect asks for the fix again, on a new line beside the ticked one that names the commit it was found at. So a tick loses nothing where the pull request is closed unmerged, a rebase drops the commit, or the fix did not hold.

**A fix you committed by hand** ticks nothing. Tick its line yourself, or leave it: once its entry is resolved or its finding closed, `/fix` and `/implement` print the line as `Settled — not built: …` and build nothing from it.

## A withdrawn follow-up

One command withdraws a follow-up after writing it: `/conformance`, when a *fix the code* decision whose follow-up an earlier run of it wrote no longer stands — the PE's PRD run overrules a Dev's, or, on any run — a PRD run's own lines on its re-run included — the decision's requirement has been withdrawn or its text is no longer in its document — wherever this checkout's copy of the file holds the line. A line this checkout does not hold yet — one on a Dev's unmerged `conformance/` branch, or on a session branch — cannot be ticked from here: the run names it in its report, and a later PRD run ticks it once the checkout holds it. Until then neither `/fix` nor `/implement` builds it: a PRD run writes every line it rules must not be built into its own `_conformance.md` as `withdraws: <the line>`, verbatim, and their read-back skips an open task whose line equals one — reading the PRD's record as checked out and as on the default branch — and prints it as `Overruled by …` or `Withdrawn by …`, not built. The edit ticks the line and appends `— withdrawn: <KEY>/[DD#n]`, with `(requirement withdrawn)` or `(orphaned)` after it in the second case, and never deletes it. A ticked line counts as done, so a later `/fix` or `/implement` of the unit does not read it back as open. **A follow-up a group of discrepancies shares** — one *fix the code* decided for several requirements whose evidence shares one location, which `/conformance` queues as a single line — is withdrawn only when every decision it carries no longer stands; where only some are overruled or withdrawn, the line is kept for the rest, and the run names it in its report.

## A re-queued follow-up

The same command writes one line the duplicate check below would skip: when the PE confirms a Dev's *fix the code* decision whose follow-up is no longer open — ticked, never written because it was cancelled at the Epic run's preview, or equal to a line the PRD's own record carries as `withdraws:`, which `/fix` and `/implement` would skip — the PRD run queues a new line ending `— confirmed: <PRD-KEY>/[DD#n]`. A line the Dev's unmerged `conformance/` branch holds open is not re-queued, since it arrives with that branch. A line only a session branch holds is one the PRD run cannot see, so it is re-queued, and the two stand side by side once that branch merges. The PE's confirmation is a new request for that change, so a ticked line naming it does not block it; a line already carrying the same `— confirmed:` suffix does, so a re-run does not write it twice.

On either run, a *fix the code* of the checked unit's own record that the run still finds undone, and that no line asks for any more, is queued again the same way, ending `— confirmed: <KEY>/[DD#n] @ <commit>`: the fix is not in the commit the run traced, or did not hold, or its follow-up was cancelled at the preview. A fix the PE overruled is never asked for again.

## What never becomes a follow-up

No command performs a round-trip with a tracker, so no follow-up ever asks you to *paste the PRD
into the tracker*, *paste the release note into the tracker* or *re-import the increment*.

## What qualifies as a follow-up

Only a signal whose action lands **outside the current change** or needs a **manual human step** becomes a follow-up: a change another code repository needs (`/dev-workflows:implement` changes code only in the repository it branches; run from that repository on the same unit, it prints the open follow-up and adds its change to what it implements, and on an Epic whose target is another repository implements only the changes its open follow-ups list), a file or page owned by someone else, a manual publish step (uploading a screenshot, publishing release notes, creating Epics in a tracker by hand), a spec-versus-PRD mismatch that needs the PRD updated to match, a question `/docs-workflows:document` left as a `TODO` on a page for a person to settle before the page is published, or a decision another role must record — `/security-workflows:scan`'s line for the product architect, below. It deliberately does **not** fire for anything the run's own report or draft already tracks in scope — a deferred review BLOCKER (save one whose fix lies in another code repository), a skipped test, an in-draft `<!-- TODO -->` marker (save such a question's) — since those belong to the current task and duplicating them as a separate follow-up would just create two places tracking the same thing. If nothing in a run qualifies after this filter, the whole phase is a silent no-op: no preview, no prompt, nothing written, and the run looks exactly as if the phase didn't exist.

Before anything is inserted, the target section is checked for a follow-up with the same stable key — `key` plus the file path, gap id, signal type, other repository and unit, or page and question that identifies it — and a match is skipped and reported rather than re-inserted, so re-running a pipeline over the same ground does not duplicate a task that's already there. For a change another repository needs, the check is change by change: a change any line for that repository and unit already names, open or ticked, is not added again — a ticked line's change is done — and one no line names goes on a new line, since the run there may implement exactly what the open lines list. Another repository is written ``repository `<name>` ``, its name the last segment of its `origin` URL (`api` for `team-a/api` over ssh or https, with or without a trailing `/` and from a fork alike, and for a `server:api` remote with no `/` at all). One the run was not given takes the repository part of its component's id where the ARD's components (or, where it lists none, the Epics' targets) or the design's target span name one (`bookstore` for `bookstore:orders`) — otherwise the name the run gives it — with `(not given)` after it. A repository with no `origin` is named by its folder's name. The key holds only as far as the name does: two runs that name one repository differently — a name the run gave it, the folder of one with no `origin` (called otherwise on another machine, or in a run not given it, or written as a path by an earlier release), a fork or repository renamed, a mirror, a URL in another case — can add its task twice, and two repositories whose URLs end in the same name, or one with no `origin` whose folder is called so, share a key, so each one's follow-ups are read back by the other's runs too, and a change a line already names is not listed again (within one run they share one line). The line writes the repository in that form once, for that repository alone, and the unit is compared as the whole address of the run the line asks for.

**A security finding's line is the exception.** `/security-workflows:scan` writes one line per finding it queues for a fix, carrying that finding's `[SEC#n]`, and a line carrying a `[SEC#n]` is matched only against an **open** line carrying the same `[SEC#n]` for the same repository and unit — never against a ticked line, and never against a line without that token, in whatever words it names the change. The register decides when a finding needs a fix, so a finding reopened, or still reported, after its fix landed is queued again beside its old ticked line, and so is one another command already named in its own words; a re-run still writes it once. A line without the token is matched as before, a `[SEC#n]` line included. A security finding's line names its patch, where there is one — the scan's, or one an earlier scan made for a fix never reopened since — in a `starting from` clause, by a path in the specs repository, which the read-back of `/fix` and `/implement` resolves there.

**The scan's line for the product architect is matched by its own three values.** Where a scan run accepts a risk whose weakness class's accepted risks recur in a repository's findings register, and no team decision prevents the class, `/security-workflows:scan` writes one line asking the product architect to run `/product-workflows:create-ard <PRD-KEY>` and record a decision that prevents it — into the folder that holds the PRD on the specs repository's default branch, on a BRD-route slice only where its `brd-link.md` names a `parent:` and the slice passes the slice's ledger tests, as the scan's own page says; otherwise it is a sentence in its report, which no follow-up file holds. That line carries no `[SEC#n]`, so it is never matched as a line without the token: it is matched by the PRD key inside its `/product-workflows:create-ard` run, taken whole, so `ACME-17` matches no `ACME-17-01`; by its CWE, as the link text `[CWE-89]`, which matches no `[CWE-890]`; and by its register, `security/<repo>/register.md`. Only an **open** line carrying all three stands for it, so a re-run writes it once, while a ticked line blocks nothing: once the product architect has ticked it, a later scan that accepts another risk of that class raises it again, for as long as no team decision prevents the class.

**A `TODO` on a page is matched by the page and the question.** The page is compared by its whole path, the question by what it asks, in any words, and where the run cannot tell, it writes the line; and only an **open** line stands for both: a second run on the page writes nothing twice, and two questions on one page are two lines. Once you have settled a question and changed the page, tick its line. A later run that leaves the same question on the page again asks for it again. A fault of the product that `/document` met in the code is matched the same way, by its file and by what is wrong, and a ticked line stands for it too: somebody has decided.

## Reviewing before anything is written

Follow-ups never interrupt a run mid-flight. Once the Final Report is composed, every qualifying follow-up is shown together as one batch preview, grouped by the file it would land in, each row naming the triggering signal, the target file and section, and the exact task line that would be written. You act on all of them with a single choice, whose question names every row by its number and its action, so you can answer it even where the preview scrolled away — approve every previewed row, select some — the run then asks, in plain text, for the row numbers to keep, taken only from the numbers listed — or cancel and leave everything in the report only. Nothing is written without that one confirmation.
