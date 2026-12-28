# Full review, second wave: `docs-workflows` — `7aba37bef` (2026-12-24)

**Reviewed state:** `main` at `7aba37bef`, `docs-workflows` 1.61.2, 10 slices, one reviewer each. The first wave is in `2026-12-24-full-review-wave1.md` beside this file. `workflows-core`, CI and `scripts/` have still to be read.

**How to read a line.** The id, the severity, what was wrong, and what became of it. The severity is the one an independent check left; where that check moved it, the first one stands in brackets. A second reader checked all 70 findings that were first a BLOCKER or a MAJOR, and 17 of the rest. None was refuted. 13 were narrowed, 7 changed their severity, and many a proposed fix was replaced. How the fixes were checked, and what was not, is in `docs/superpowers/verification/2026-12-24-full-review-wave2-docs.md`.

**Where the 217 stand:** all are fixed. What is still to be measured of E3-7 is LB23 in `docs/superpowers/to-test-on-real-project.md`. None waits for an answer. By severity: 1 BLOCKER, 66 MAJOR, 136 MINOR, 14 NIT.

When a rest is fixed, change its line here in the same commit.

**The ids of the changelog that are not in the list.** `review of the join`: found by the review that read the eight parts of this work together. `PRD-REF-LIMITS`, `PLACEMENT-STOP-REF` and `UNQUOTED-PATHS` were entries of `docs/superpowers/to-fix.md`, closed with this release.

## What the questions decided

Put to the maintainer on 2026-12-24, who answered yes to all 16 on the same day.

- **D1** Going on without a question where the style check leaves only small findings: `/document`, `/docs-write`, `/docs-verify`.
- **D2** *Cancel* at the push question of `/document`, and the report after it.
- **D3** A build check that does not apply, where a documentation repository has neither a build nor a dev server.
- **D4** Asking which repository is meant, where only a script named like `web:build` speaks for one.
- **D5** The product manager's early release note, once the developer files one under a release.
- **D6** A second note for the same PRD or Epic under one release.
- **D7** The promise of a link to the documentation in a release note.
- **D8** Leaving one screenshot out of a capture or a verification.
- **D9** Pressing the button a page ends with, and not only looking at it.
- **D10** Blocking a page whose claim rests on a file `/docs-verify` never reads.
- **D11** A refresh that ranks a page again when its code has moved.
- **D12** Pages you decided not to write.
- **D13** Stopping on a list of pages that holds one of its blocks twice.
- **D14** An empty first commit on `main`, made by `/docs-init`.
- **D15** Asking before `/docs-init` writes into a folder that holds files.
- **D16** A colour shade the run made itself, and the contrast check.

## E1 — `/document`, to its Phase 5.8

- **E1-1** MAJOR — The check of the claims against the code reads whatever the code clone has checked out, never the commits the run summarised. *Fixed: `docs-workflows` 1.62.0.*
- **E1-2** MAJOR — *Document as actual (code)* is recommended, and offered for all, on claims for which the code gives nothing to write. *Fixed: `docs-workflows` 1.62.0, `workflows-core` 1.142.0.*
- **E1-3** MAJOR — The recommended answers publish the PRD's design mock-ups as screenshots of the shipped product. *Fixed: `docs-workflows` 1.62.0.*
- **E1-4** MAJOR — The pages are planned on the documentation checkout as it stands, and the branch is then cut from another commit. *Fixed: `docs-workflows` 1.62.0.*
- **E1-5** MAJOR — *Continue with current local state* continues with nothing, and *Skip this repo* is recorded nowhere. *Fixed: `docs-workflows` 1.62.0, `workflows-core` 1.142.0.*
- **E1-6** MAJOR — A docs clone behind its default branch is profiled again, and the new profile replaces the one the team merged. *Fixed: `docs-workflows` 1.62.0.*
- **E1-7** MAJOR — An application repository whose `package.json` has a script such as `web:build` is taken as the documentation repository, ahead of `$DOCS_PATH` and without a question. *Fixed: `docs-workflows` 1.62.0; question D4.*
- **E1-8** MINOR — The run asks for an output file name, shows it in the plan, and no phase reads it. *Fixed: `docs-workflows` 1.62.0.*
- **E1-9** MINOR — The documentation question recommends what the step calls a mistake. *Fixed: `docs-workflows` 1.62.0.*
- **E1-10** MAJOR (first MINOR) — A clone you name for a missing repository is refused whenever its `origin` has another name. *Fixed: `docs-workflows` 1.62.0, `workflows-core` 1.142.0.*
- **E1-11** MINOR — A fetch that touches no file asks to stash your changes. *Fixed: `docs-workflows` 1.62.0.*
- **E1-12** MINOR — `diff-summarizer`'s fetch has no time limit, may ask for a password, and has no branch for a call that is cut off. *Fixed: `docs-workflows` 1.62.0.*
- **E1-13** MINOR — `@<path>` to a file in a PRD folder runs a one-shot edit with the PRD as its instructions. *Fixed: `docs-workflows` 1.62.0.*
- **E1-14** MINOR — Where every location is dropped, no branch says what happens. *Fixed: `docs-workflows` 1.62.0.*
- **E1-15** MAJOR (first MINOR) — How the landed copies are written is not said, and the plain reading retypes every document. *Fixed: `docs-workflows` 1.62.0.*
- **E1-16** MINOR — The profile guard asks about a branch the run will not cut. *Fixed: `docs-workflows` 1.62.0.*
- **E1-17** MINOR — The command's page names almost none of the questions a keyed run asks. *Fixed: `docs-workflows` 1.62.0.*
- **E1-18** MINOR — The docs signals miss a Docusaurus site with a TypeScript configuration, and a working directory known by its own profile. *Fixed: `docs-workflows` 1.62.0.*
- **E1-19** MINOR — *fetch + pull default branch* moves each code clone to its default branch and leaves it there, and nothing says so. *Fixed: `docs-workflows` 1.62.0.*
- **E1-20** MINOR — A screenshot kept where the run tells you to keep it is copied beside itself on every run. *Fixed: `docs-workflows` 1.62.0.*
- **E1-21** NIT — Text for a state no run reaches, and three sentences that lost their words. *Fixed: `docs-workflows` 1.62.0.*
- **E1-22** NIT — SECURITY: values written into a command unquoted or in double quotes, so that a `$(…)` in a folder's name ran. *Fixed: `docs-workflows` 1.62.0, and the read of a code clone's `origin` in 1.64.0.*

## E2 — `/document` from the writing on, its one-off edits, its agents and its finish

- **E2-1** MAJOR — A style check that found only small things sends them to a fixer that refuses them, and the run then has no way on. *Fixed: `docs-workflows` 1.62.0, `workflows-core` 1.142.0; question D1.*
- **E2-2** MAJOR — The gaps draft and the screenshots are linted, reviewed and rendered as if they were pages. *Fixed: `docs-workflows` 1.62.0.*
- **E2-3** MAJOR — When Vale finds an error, the checker is told to treat Vale as broken and drop what it found. *Fixed: `docs-workflows` 1.62.0.*
- **E2-4** MAJOR — Nothing builds the site again after the review's fixes, and the pull request still says the build passed. *Fixed: `docs-workflows` 1.62.0.*
- **E2-5** MAJOR — The pull request says "do not merge until the gaps are resolved" where there is no gap and no such file. *Fixed: `docs-workflows` 1.62.0.*
- **E2-6** MAJOR — SECURITY: A staged screenshot's own name is written into a shell command in double quotes, and what it holds runs. *Fixed: `docs-workflows` 1.62.0.*
- **E2-7** MAJOR — One refused commit in the middle of the run costs the squash, the push and the pull request, and the report says something false. *Fixed: `docs-workflows` 1.62.0.*
- **E2-8** MAJOR — *Cancel* at the push question throws the whole report away. *Fixed: `docs-workflows` 1.62.0; question D2.*
- **E2-9** MAJOR — The reviewer is never told what you decided to leave out, and calls the gap a blocker. *Fixed: `docs-workflows` 1.62.0.*
- **E2-10** MINOR (first MAJOR) — In a repository with neither a build nor a dev server, every run recommends a check that cannot run, then asks you to install a tool it cannot name. *Fixed: `docs-workflows` 1.62.0; question D3.*
- **E2-11** MAJOR — Direct mode with a prompt file kept elsewhere checks the prompt's folder, not the page's repository. *Fixed: `docs-workflows` 1.62.0.*
- **E2-12** MAJOR — *Cancel* at the question about uncommitted changes leaves your changes on another branch without a word. *Fixed: `docs-workflows` 1.62.0.*
- **E2-13** MAJOR — SECURITY: Four more files hold other people's words, and nothing says to write them without a shell. *Fixed: `docs-workflows` 1.62.0.*
- **E2-14** MINOR — "Let me fix manually" waits for nobody, and two of the three such questions say nothing of what follows. *Fixed: `docs-workflows` 1.62.0.*
- **E2-15** MINOR — `/document` ignores the branch pattern the documentation profile records. *Fixed: `docs-workflows` 1.62.0.*
- **E2-16** MINOR — Where git speaks another language, a rename that worked is reported as one that failed. *Fixed: `docs-workflows` 1.62.0.*
- **E2-17** MINOR — The repository's own checklist is recorded as checked before anybody has checked it. *Fixed: `docs-workflows` 1.62.0.*
- **E2-18** MINOR — The reviewer can be handed the style findings from before they were fixed. *Fixed: `docs-workflows` 1.62.0.*
- **E2-19** MINOR — A page that answered with a server error is sent to the fixer and never asked for again. *Fixed: `docs-workflows` 1.62.0.*
- **E2-20** MINOR — A site that takes more than two minutes to build is cut off, and no rule says what that is. *Fixed: `docs-workflows` 1.62.0.*
- **E2-21** MINOR — A writer that is blocked a second time has no rule. *Fixed: `docs-workflows` 1.62.0.*
- **E2-22** MINOR — A run that documents from the PRD alone hands the reviewer what the reviewer is told to refuse. *Fixed: `docs-workflows` 1.62.0.*
- **E2-23** MINOR — In direct mode, style findings that survive the one fix are lost. *Fixed: `docs-workflows` 1.62.0.*
- **E2-24** MINOR — A proposal that could not be applied is reported as applied. *Fixed: `docs-workflows` 1.62.0.*
- **E2-25** MINOR — Three things the text says the report shows have no place in the report. *Fixed: `docs-workflows` 1.62.0.*
- **E2-26** MINOR — A markdownlint set-up in YAML, or for its newer client, counts as "no linter is configured". *Fixed: `docs-workflows` 1.62.0.*
- **E2-27** MINOR — The writer is told that the plugin opens no pull request. *Fixed: `docs-workflows` 1.62.0.*
- **E2-28** MINOR — The page leaves out most of the questions of the second half. *Fixed: `docs-workflows` 1.62.0.*
- **E2-29** MINOR — Values in commands without quotes, or in double quotes, that the known list does not name. *Fixed: `docs-workflows` 1.62.0.*
- **E2-30** NIT — Small ones: `docs//` in a branch name, a one-off edit in a folder outside git, the count of the linters tried, a word of the reviewer that names nothing. *Fixed: `docs-workflows` 1.62.0.*

## E3 — `/docs-capture`

- **E3-1** BLOCKER — On macOS and Alpine, a capture from a folder can never start: the folder's class test uses a repetition count BSD `grep` refuses. *Fixed: `docs-workflows` 1.62.0.*
- **E3-2** MAJOR — An account that ends with a click loses the click: the walkthrough looks at the button and never presses it. The page's own example ends so. *Fixed: `docs-workflows` 1.62.0; question D9.*
- **E3-3** MAJOR — Resuming a record that was not committed: the branch step recommends the answer that hides the record and stops the run. *Fixed: `docs-workflows` 1.62.0.*
- **E3-4** MINOR (first MAJOR) — An image folder reached through a link, or one git ignores, is found out only after the last question, on every run. *Fixed: `docs-workflows` 1.62.0.*
- **E3-5** MAJOR — One screenshot that must not be published throws the whole capture away, at the last question. *Fixed: `docs-workflows` 1.62.0; question D8.*
- **E3-6** MINOR (first MAJOR) — The check of `notes.md` reports the line of a too-large screenshot as one no screenshot bears out, though the line opens with its number. *Fixed: `docs-workflows` 1.62.0.*
- **E3-7** MINOR (first MAJOR) — The command and what it must load may not fit a 200K-token session, and no page says so. *Fixed: `docs-workflows` 1.62.0, whose pages say so. The size itself is LB23 in `to-test-on-real-project.md`.*
- **E3-8** MINOR — `--next` asks about the same missing repository once for each unit that rests on it. *Fixed: `docs-workflows` 1.62.0.*
- **E3-9** MINOR — A wrong answer in the walk cannot be taken back, and neither the question nor the page says so. *Fixed: `docs-workflows` 1.62.0.*
- **E3-10** MINOR — The page leaves out what the run does to the code repositories, and three questions. *Fixed: `docs-workflows` 1.62.0.*
- **E3-11** MINOR — A capture you stopped yourself is shown as a rival, with no word on how to go on with it. *Fixed: `docs-workflows` 1.62.0.*
- **E3-12** MINOR — The role question and the content-root question have no way out. *Fixed: `docs-workflows` 1.62.0.*
- **E3-13** MINOR — A numbered list inside a step, indented as Markdown wants it, opens new steps, though both texts say it is the step's own. *Fixed: `docs-workflows` 1.62.0.*
- **E3-14** MINOR — Each run has the model retype 28 KB of plugin text into the planner's handoff. *Fixed: `docs-workflows` 1.62.0.*
- **E3-15** MINOR — The evidence page says a document is checked again at the commit it was read at, which can never show a change. *Fixed: `docs-workflows` 1.62.0.*
- **E3-16** NIT — A new capture can replace a picture another page still shows, and only the report says so. *Fixed: `docs-workflows` 1.62.0.*
- **E3-17** NIT — With `status.showUntrackedFiles=no`, a record that was never committed is described as one in "a commit git could not name". *Fixed: `docs-workflows` 1.62.0.*
- **E3-18** NIT — The first Write of every run goes to a file the Write tool will refuse. *Fixed: `docs-workflows` 1.62.0.*

## E4 — `/docs-verify`

- **E4-1** MAJOR — An engineering page with one claim the code does not show can never leave the queue: no record, advice nobody can follow, and `--next` takes it again every time. *Fixed: `docs-workflows` 1.62.0; question D10.*
- **E4-2** MAJOR — Going on with an interrupted walk: the branch step recommends the answer that hides your answers and stops the run. *Fixed: `docs-workflows` 1.62.0.*
- **E4-3** MAJOR — After a run is cut off while it applies, checks or reviews, the stop tells you to commit the half-made page, and that throws the walk away. *Fixed: `docs-workflows` 1.62.0.*
- **E4-4** MAJOR — A site that already fails its build is found out after the whole walk, and the run then edits a page that is not its own and leaves it so. *Fixed: `docs-workflows` 1.62.0: the run no longer touches a page that is not its own; 1.75.0: the site is built before the walk.*
- **E4-5** MAJOR — One reading you know to be wrong costs the whole run, and an answer that says so is handled by nothing. *Fixed: `docs-workflows` 1.62.0.*
- **E4-6** MINOR (first MAJOR) — `--next` says "no unit is actionable" and gives no reason, in the state every drafted page passes through. *Fixed: `docs-workflows` 1.62.0.*
- **E4-7** MAJOR — A style check that found only small things goes to a fixer that refuses it, and then a question lists every one. *Fixed: `docs-workflows` 1.62.0; question D1.*
- **E4-8** MINOR — One formal slip in an Opus answer ends the unit; `/docs-drift` asks once more. *Fixed: `docs-workflows` 1.62.0.*
- **E4-9** MINOR — A checked claim can be left out of the reading, as the text handed to the reader recommends, and nothing notices before the writer has run. *Fixed: `docs-workflows` 1.62.0.*
- **E4-10** MINOR — With git set not to list untracked files, the verify commit leaves the new walkthrough out. *Fixed: `docs-workflows` 1.62.0.*
- **E4-11** MINOR — The role, the environment and the preconditions of a walk are said in text the dialog does not show. *Fixed: `docs-workflows` 1.62.0.*
- **E4-12** MINOR — A wrong answer in the walk cannot be taken back, and the text prompts have no way out. *Fixed: `docs-workflows` 1.62.0.*
- **E4-13** MINOR — The status stop names no way on for three of the five statuses it refuses. *Fixed: `docs-workflows` 1.62.0.*
- **E4-14** MINOR — Two consents recommend going on where going on loses something, or cannot succeed. *Fixed: `docs-workflows` 1.62.0.*
- **E4-15** MINOR — The consent cannot be asked as one question, and the text says neither how to split it nor what may be shortened. *Fixed: `docs-workflows` 1.62.0.*
- **E4-16** MINOR — The page does not say that your code clones are switched and pulled, nor name five questions. *Fixed: `docs-workflows` 1.62.0.*
- **E4-17** MINOR — *Cancel* over one screenshot drops them all. *Fixed: `docs-workflows` 1.62.0; question D8.*
- **E4-18** MINOR — The page and the walkthrough are typed again into the brief, and every later comparison trusts the copy. *Fixed: `docs-workflows` 1.62.0.*
- **E4-19** MINOR — The second review is handed the first review's findings. *Fixed: `docs-workflows` 1.62.0.*
- **E4-20** MINOR — A how-to that ends with a click is verified without the click. *Fixed: `docs-workflows` 1.62.0; question D9.*
- **E4-21** MINOR — A working image under the site's static folder reads as one that does not resolve, and the picture you give takes its place. *Fixed: `docs-workflows` 1.62.0.*
- **E4-22** NIT — Small ones: a file written before it is read, a branch without quotes in a printed command, a build past ten minutes, an agent's notice taken for a broken answer. *Fixed: `docs-workflows` 1.62.0.*

## E5 — `/docs-write`, `/docs-drift`

- **E5-1** MAJOR — A page whose style check finds only small things goes to a fixer that refuses it, and a refusal ends the unit. *Fixed: `docs-workflows` 1.62.0; question D1.*
- **E5-2** MAJOR — The writer and the reviewer read the code in whatever branch the clone stands on, not at the commit the page is said to rest on. *Fixed: `docs-workflows` 1.62.0.*
- **E5-3** MAJOR — A page records as its evidence a file that was not there when it was written. *Fixed: `docs-workflows` 1.62.0.*
- **E5-4** MAJOR — *Continue with current local state* is offered when a repository cannot be fetched, and nothing says what it does. *Fixed: `docs-workflows` 1.62.0, `workflows-core` 1.142.0.*
- **E5-5** MINOR — SECURITY: The brief and the Fix Report hold other people's text, and nothing says to write them without a shell. *Fixed: `docs-workflows` 1.62.0.*
- **E5-6** MINOR — After you mend style violations by hand, the reviewer is handed the list of what you mended. *Fixed: `docs-workflows` 1.62.0.*
- **E5-7** MINOR — A build that runs out of time has no outcome. *Fixed: `docs-workflows` 1.62.0.*
- **E5-8** MINOR — A build command that holds an apostrophe stops the run with a reason that is not true. *Fixed: `docs-workflows` 1.62.0.*
- **E5-9** MINOR — After a run cut off before its commit, the next run finds a file at the page's place and does not say whose it can be. *Fixed: `docs-workflows` 1.62.0.*
- **E5-10** MINOR — A page that only gains a link can be rewritten, and nobody is told. *Fixed: `docs-workflows` 1.62.0.*
- **E5-11** MINOR — The page of `/docs-write` leaves out several questions an ordinary run asks. *Fixed: `docs-workflows` 1.62.0.*
- **E5-12** MINOR — At the consent, an answer in your own words has no rule but for a branch name. *Fixed: `docs-workflows` 1.62.0.*
- **E5-13** NIT — Small ones: a read-only clone said to be switched, `--batch=3` refused, a path with a space. *Fixed: `docs-workflows` 1.62.0.*

## E6 — `/release-notes` and the changelog reminder

- **E6-1** MAJOR — The writer checks the note's claims against whatever branch the code clone stands on. *Fixed: `docs-workflows` 1.62.0.*
- **E6-2** MAJOR — The PM's note stays live under `# Unreleased` when the dev's note is filed under a version. *Fixed: `docs-workflows` 1.62.0; question D5.*
- **E6-3** MAJOR — Following the run's own advice to re-run it leaves two live notes for one change under the same version. *Fixed: `docs-workflows` 1.62.0; question D6.*
- **E6-4** MAJOR — On an Epic address the writer is handed no PRD, though five of its steps read one. *Fixed: `docs-workflows` 1.62.0.*
- **E6-5** MAJOR — The style check's findings are never shown: "report only" reports a number. *Fixed: `docs-workflows` 1.62.0.*
- **E6-6** MAJOR — *Continue with current local state* does the same as *Skip this repo*. *Fixed: `docs-workflows` 1.62.0, `workflows-core` 1.142.0.*
- **E6-7** MAJOR — A path the user names for an unmatched repository is refused every time. *Fixed: `docs-workflows` 1.62.0, `workflows-core` 1.142.0.*
- **E6-8** MINOR — The run-ending answers of Phases 5 and 6 are missing from *Ending early*. *Fixed: `docs-workflows` 1.62.0.*
- **E6-9** MINOR — The dev run promises a documentation link, and there is no way to give one. *Fixed: `docs-workflows` 1.62.0; question D7.*
- **E6-10** MINOR — The conformance ⚠ fires on work the record saw, and its remedy cannot clear it. *Fixed: `docs-workflows` 1.62.0.*
- **E6-11** MINOR — A TODO marker left in the draft renders as a broken sentence, and the paste reminder does not say so. *Fixed: `docs-workflows` 1.62.0.*
- **E6-12** MINOR — The generic gap prompt has no array and no handling, and two of the three `recommended_action` values have no reader. *Fixed: `docs-workflows` 1.62.0.*
- **E6-13** MINOR — *Next step* never says when an earlier phase is "pending", so a shipped PRD can be sent to `/create-ard` and `/epics`. *Fixed: `docs-workflows` 1.62.0.*
- **E6-14** MINOR — The command's page never says that a bare `/release-notes` reaches Claude Code's own command. *Fixed: `docs-workflows` 1.62.0, and the page of `/upgrade` in `dev-workflows` 4.78.4.*
- **E6-15** MINOR — The page leaves out Phase 5's questions, and names a switch and a pull the run never makes. *Fixed: `docs-workflows` 1.62.0.*
- **E6-16** MINOR — Things the run must report have no line in its report. *Fixed: `docs-workflows` 1.62.0.*
- **E6-17** MINOR — A later block on the same branch brings the earlier note's work back. *Fixed: `docs-workflows` 1.62.0.*
- **E6-18** MINOR — The reminder hook asks for a changelog entry where the family forbids one. *Fixed: `docs-workflows` 1.62.0.*
- **E6-19** MINOR — The reminder takes a snippet for a page. *Fixed: `docs-workflows` 1.62.0.*
- **E6-20** MINOR — The hook misreads three ordinary ways to write its YAML. *Fixed: `docs-workflows` 1.62.0.*
- **E6-21** MINOR — Values not yet listed that enter a command unquoted. *Fixed: `docs-workflows` 1.62.0.*
- **E6-22** NIT — Two small untruths in the references. *Fixed: `docs-workflows` 1.62.0.*

## E7 — `/docs-audit`

- **E7-1** MAJOR — A refresh can never re-rank a unit whose signals changed, and reports it as "a reason a human edited". *Fixed: `docs-workflows` 1.62.0; question D11.*
- **E7-2** MAJOR — A documentation repository that is also a source is switched off its branch, or stashed, by the audit's own scan. *Fixed: `docs-workflows` 1.62.0.*
- **E7-3** MAJOR — The recommended answer to "which repositories" takes in the specs repository and the documentation repository. *Fixed: `docs-workflows` 1.62.0.*
- **E7-4** MAJOR — With no clone listed, the question recommends auditing an empty list, and no typed path can be taken. *Fixed: `docs-workflows` 1.62.0.*
- **E7-5** MAJOR — A unit id is given out a second time, and the old page then publishes the new unit. *Fixed: `docs-workflows` 1.62.0.*
- **E7-6** MAJOR — A unit a person deletes from the backlog comes back at the next refresh. *Fixed: `docs-workflows` 1.62.0; question D12.*
- **E7-7** MAJOR — SECURITY: Values from a committed file or an agent reach a shell in double quotes or bare. *Fixed: `docs-workflows` 1.62.0.*
- **E7-8** MINOR — Reconciliation moves a unit to `published` or `drafted` and never says to write its `page_path`. *Fixed: `docs-workflows` 1.62.0.*
- **E7-9** MINOR — A page that was moved is reported missing, though its tag has just been found elsewhere. *Fixed: `docs-workflows` 1.62.0.*
- **E7-10** MINOR — Phase 5 writes the backlog from what Phase 0 read, and never looks whether it changed since. *Fixed: `docs-workflows` 1.62.0.*
- **E7-11** MINOR — In a shallow clone, churn reads as low. *Fixed: `docs-workflows` 1.62.0.*
- **E7-12** MINOR — The commit recorded for a source can be another than the one its paths were read at. *Fixed: `docs-workflows` 1.62.0.*
- **E7-13** MINOR — A repository the run skipped or excluded is not passed on, so a kind only it holds reads as "the product has none". *Fixed: `docs-workflows` 1.62.0.*
- **E7-14** MINOR — When the role theme cannot be read, a refresh empties `roles` on every surface it re-read. *Fixed: `docs-workflows` 1.62.0.*
- **E7-15** MINOR — The review runs on a file whose `medium` hides an unmeasured churn, and the reviewer's rule for that case can never fire. *Fixed: `docs-workflows` 1.62.0.*
- **E7-16** MINOR — The write test ignores a doubled unit id, on which every other command refuses the whole file. *Fixed: `docs-workflows` 1.62.0.*
- **E7-17** MINOR — Coverage and the unit counts are not worked out again after the review's edits. *Fixed: `docs-workflows` 1.62.0.*
- **E7-18** MINOR — "NEVER delete a unit, for any reason" forbids the only fix for a unit this run minted by mistake. *Fixed: `docs-workflows` 1.62.0.*
- **E7-19** MINOR — The review flags every minted tutorial for a reason the format itself dictates, and judges hand-written units' reasons. *Fixed: `docs-workflows` 1.62.0.*
- **E7-20** MINOR — The reviewer contradicts itself twice. *Fixed: `docs-workflows` 1.62.0.*
- **E7-21** MINOR — An area ARD never becomes a decision surface, and two things the report should tell have no line in it. *Fixed: `docs-workflows` 1.62.0.*
- **E7-22** MINOR — A refresh marks a unit `[surface-removed]` without looking whether the surface's files are still there. *Fixed: `docs-workflows` 1.62.0.*
- **E7-23** MINOR — A recorded path is taken without a look at the recorded origin, so a different repository at that path is audited in silence. *Fixed: `docs-workflows` 1.62.0.*
- **E7-24** MINOR — A refresh drops a unit key it does not know. *Fixed: `docs-workflows` 1.62.0.*
- **E7-25** MINOR — On an ordinary refresh with nothing new, the planner's status is explained by two reasons that are both false. *Fixed: `docs-workflows` 1.62.0.*
- **E7-26** MINOR — The second scan round can go to the two kinds nobody reads. *Fixed: `docs-workflows` 1.62.0.*
- **E7-27** MINOR — The report's shapes leave out the Phase 2.5 stop, and a stopped review has no next step. *Fixed: `docs-workflows` 1.62.0.*
- **E7-28** MINOR — The maintenance page of a release is promised in three places and never planned. *Fixed: `docs-workflows` 1.62.0.*
- **E7-29** MINOR — The write test looks at the top folder alone. *Fixed: `docs-workflows` 1.62.0.*
- **E7-30** NIT — The model reason miscounts, and two agents quote a text that is no longer there. *Fixed: `docs-workflows` 1.62.0.*
- **E7-31** NIT — `evidence-contract.md`'s recipe for its own readers lists files that do not read it. *Fixed: `docs-workflows` 1.62.0.*

## E8 — `/docs-init`, `/docs-brand`, `/docs-profile`, `/docs-serve`

- **E8-1** MAJOR — The gate against links into `internal/` does not exist: the strict build passes them. *Fixed: `docs-workflows` 1.62.0.*
- **E8-2** MAJOR — The check for tools passes with MkDocs alone, and the scaffold then cannot be built for want of Material. *Fixed: `docs-workflows` 1.62.0, and the root README.*
- **E8-3** MAJOR — In an empty repository the run leaves no default branch, and the pull request it asks for cannot be opened. *Fixed: `docs-workflows` 1.62.0; question D14.*
- **E8-4** MAJOR — The recommended answer records the specs repository and the documentation repository as the product's code. *Fixed: `docs-workflows` 1.62.0.*
- **E8-5** MAJOR — Nothing builds the site after the last edit, and the pull request still says it passed. *Fixed: `docs-workflows` 1.62.0.*
- **E8-6** MAJOR — Without a path, the run can scaffold into the source tree you stand in, or offer a folder that cannot be made. *Fixed: `docs-workflows` 1.62.0; question D15.*
- **E8-7** MAJOR — Files that already stand at the scaffold's paths are written over, and no sentence speaks of them. *Fixed: `docs-workflows` 1.62.0.*
- **E8-8** MAJOR — What was read before the switch and the pull is used after it. *Fixed: `docs-workflows` 1.62.0.*
- **E8-9** MAJOR — A second run goes back to the branch of the first, though that was merged, and its pull request conflicts. *Fixed: `docs-workflows` 1.62.0.*
- **E8-10** MAJOR — On an ordinary MkDocs, Docusaurus or VitePress site, /docs-profile looks for nothing the site has. *Fixed: `docs-workflows` 1.62.0.*
- **E8-11** MAJOR — A site with a light and a dark theme is outside what /docs-brand knows, and nothing says so. *Fixed: `docs-workflows` 1.62.0.*
- **E8-12** MAJOR — The review judges a site you built by the scaffold's rules, and the run then applies them. *Fixed: `docs-workflows` 1.62.0.*
- **E8-13** MAJOR — SECURITY: Values from a committed state file, and file names of a code repository, go into commands unprotected. *Fixed: `docs-workflows` 1.62.0.*
- **E8-14** MAJOR — The link form of one example site is prescribed for every site, and the strict build lets it through. *Fixed: `docs-workflows` 1.62.0.*
- **E8-15** MAJOR — Outside GitHub the workflow never runs, and the run reports its gates as in place. *Fixed: `docs-workflows` 1.62.0.*
- **E8-16** MINOR — The workflow runs on `main` alone, whatever the default branch is called. *Fixed: `docs-workflows` 1.62.0.*
- **E8-17** MINOR — The contrast question comes on nearly every run, about a shade the command made itself. *Fixed: `docs-workflows` 1.62.0; question D16.*
- **E8-18** MINOR — A primary replaced at the contrast question keeps the old primary's shades, and a defaulted accent stays old too. *Fixed: `docs-workflows` 1.62.0.*
- **E8-19** MINOR — The first Tailwind colour wins even where it is no colour, and the CSS pattern takes `--primary-foreground`. *Fixed: `docs-workflows` 1.62.0.*
- **E8-20** MINOR — The logo recommended first is the largest SVG in the assets, whatever it shows. *Fixed: `docs-workflows` 1.62.0.*
- **E8-21** MINOR — A logo over 300 KB passes every check here and fails the first CI run. *Fixed: `docs-workflows` 1.62.0.*
- **E8-22** MINOR — "Resolve it and re-run" is refused by the re-run. *Fixed: `docs-workflows` 1.62.0.*
- **E8-23** MINOR — A part of an internal snippet carries no marker, so gate 2 passes it. *Fixed: `docs-workflows` 1.62.0.*
- **E8-24** MINOR — With no public build, gate 2 passes, and a step nobody could run has no word in the report. *Fixed: `docs-workflows` 1.62.0.*
- **E8-25** MINOR — A refresh matches by names the agent makes up, so it proposes a second space and never finds a profile up to date. *Fixed: `docs-workflows` 1.62.0.*
- **E8-26** MINOR — The additions to the repository's CLAUDE.md are called confirmed, and nobody was shown them. *Fixed: `docs-workflows` 1.62.0.*
- **E8-27** MINOR — The formatter the run has just found can rewrite the whole repository. *Fixed: `docs-workflows` 1.62.0.*
- **E8-28** MINOR — Whether you are asked for a branch prefix depends on which of two texts the run follows. *Fixed: `docs-workflows` 1.62.0.*
- **E8-29** MINOR — Nothing says how the set of repositories decides on `integrations/`. *Fixed: `docs-workflows` 1.62.0.*
- **E8-30** MINOR — The frontmatter skill applies one site's fields to every site, and can put a placeholder owner on a page. *Fixed: `docs-workflows` 1.62.0.*
- **E8-31** MINOR — Three waits can outlast the call that makes them. *Fixed: `docs-workflows` 1.62.0.*
- **E8-32** MINOR — Two pages answer in one paragraph of 2,254 and 1,179 words. *Fixed: `docs-workflows` 1.62.0.*
- **E8-33** MINOR — Values written into a command unquoted or in double quotes, that no list names yet. *Fixed: `docs-workflows` 1.62.0.*
- **E8-34** NIT — Small ones: lost words, a theme with no fixed version, `docs//` in a branch name, two servers without port numbers. *Fixed: `docs-workflows` 1.62.0.*

## E9 — the script that reads and writes the backlog

- **E9-1** MAJOR — `--next` passes a unit over for a branch that is already in HEAD, or already landed by a squash or rebase merge. *Fixed: `docs-workflows` 1.62.0.*
- **E9-2** MAJOR — Merged branches use up the sixty refs `moved` looks at, so an open branch that drafts the unit is not seen. *Fixed: `docs-workflows` 1.62.0.*
- **E9-3** MINOR — A key the commands take for unset, `edit` takes for set, once the work is done. *Fixed: `docs-workflows` 1.62.0.*
- **E9-4** MINOR — Under a `-diff` or `binary` attribute every move of a unit is undone, after the work, and nothing says why. *Fixed: `docs-workflows` 1.62.0.*
- **E9-5** MINOR — Merge markers left in a drafts file go onto the *What's new* page, which nobody reviews. *Fixed: `docs-workflows` 1.62.0.*
- **E9-6** MINOR — `check` says `ok` to a list or mapping in brackets with a comma missing, and to a block given twice. *Fixed: `docs-workflows` 1.62.0; question D13.*
- **E9-7** MINOR — Text after the `-->` of a one-line scope comment is dropped from the page without a word. *Fixed: `docs-workflows` 1.62.0.*
- **E9-8** MINOR — A byte order mark puts a backlog, a walkthrough or a drafts file out of shape at a line that looks right. *Fixed: `docs-workflows` 1.62.0.*
- **E9-9** MINOR — A model's count of the units decides whether three commands stop. *Fixed: `docs-workflows` 1.62.0.*
- **E9-10** MINOR — The page that invites hand edits gives no rule of the layout, and no page explains the word a stop names. *Fixed: `docs-workflows` 1.62.0.*
- **E9-11** MINOR — "The caller's rule in the script's docstring" stands at line 1148 of a 24,067-line file. *Fixed: `docs-workflows` 1.62.0.*
- **E9-12** MINOR — A release surface written on one line passes every test before the page and is refused at it, with a reason that points elsewhere. *Fixed: `docs-workflows` 1.62.0, save a quoted key on that line, which is refused as before.*
- **E9-13** NIT — Each call compiles the self-test, which more than doubles its time. *Fixed: `docs-workflows` 1.62.0.*

## E10 — the comparison script of `/docs-drift`, and the pages a new user reads first

- **E10-1** MAJOR — On the route from an empty folder, the route's own command for step 4 stops, and the pull request it speaks of cannot be opened. *Fixed: `docs-workflows` 1.62.0.*
- **E10-2** MINOR — A page written by hand as step 4 says is refused at step 6, since the list of what it must carry leaves out one line. *Fixed: `docs-workflows` 1.62.0.*
- **E10-3** MINOR — The paragraph on what the plugin runs with your permissions leaves out that `/document` runs every build of the profile. *Fixed: `docs-workflows` 1.62.0.*
- **E10-4** MINOR — The first-run pages promise a run that asks one question; an ordinary run asks eight or more. *Fixed: `docs-workflows` 1.62.0.*
- **E10-5** MINOR — The page has you run `/document` right after `/docs-profile`, and does not say to merge the profile first. *Fixed: `docs-workflows` 1.62.0.*
- **E10-6** MINOR — "It falls back to a bundled default profile, or offers to profile the repository" is not what `/document` does. *Fixed: `docs-workflows` 1.62.0.*
- **E10-7** MINOR — Two pages call `@note.md` the file to correct; the command takes its text as your instructions. *Fixed: `docs-workflows` 1.62.0.*
- **E10-8** MINOR — "A wrong default never writes anywhere unexpected": four commands switch and pull the clones they find there. *Fixed: `docs-workflows` 1.62.0, and the same page of `dev-workflows` 4.78.4 and `product-workflows` 3.110.4.*
- **E10-9** MINOR — The environment page says it lists every variable, and leaves out the three a user is most likely to look up. *Fixed: `docs-workflows` 1.62.0.*
- **E10-10** MINOR — What `/release-notes` charges its cost to without `SPECS_PATH` is told in two ways, and one is false. *Fixed: `docs-workflows` 1.62.0.*
- **E10-11** MINOR — The pages a new user reads first hold paragraphs no one can look anything up in. *Fixed: `docs-workflows` 1.62.0.*
- **E10-12** NIT — Small ones: what `/docs-init` needs, what opens in your browser, what `/docs-drift` prints without `origin`, which commands stop without `SPECS_PATH`. *Fixed: `docs-workflows` 1.62.0, and the root README.*
