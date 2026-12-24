# Full review, first wave — `771197c7f` (2026-12-24)

**Reviewed state:** `main` at `771197c7f`: `product-workflows`, `dev-workflows`, `security-workflows`, `prose-style`, `acli`, `guideline-reviewers` and the root README, 18 slices, one reviewer each. `docs-workflows` is in `2026-12-24-full-review-wave2-docs.md` beside this file; `workflows-core`, CI and `scripts/` are still to come.

**How to read a line.** The id, the severity, what is wrong, and what became of it. The severity is the one an independent check left; where that check moved it, the first one stands in brackets. A second reader checked every BLOCKER and MAJOR and many of the rest. None was refuted; 14 findings changed their severity, and many a proposed fix was replaced. How the fixes were checked is in `docs/superpowers/verification/2026-12-24-full-review-wave1.md` and, for `security-workflows` and `guideline-reviewers`, in `2026-12-24-full-review-scan-and-guidelines.md` beside it.

**Where the 392 stand:** 388 fixed, 1 fixed in part (P6-4), 2 left as their lines say (P6-8, S1-11), 1 in `docs/superpowers/to-fix.md` (P3-6). By severity: 4 BLOCKER, 104 MAJOR, 225 MINOR, 59 NIT.

When a finding that waits is fixed, change its line here in the same commit.

**The ids of the changelogs that are not in the list.** `final review`: found by the last review of the whole branch, before its pull request. `HEREDOC`: a text another author wrote, put into a command between two marks, where the closing mark was a fixed word; found by the review of the `/brd-intake` fixes. `review of <slice>`, or of a finding: found by the review of its fixes. `CD-1` and `CD-2` (Gradle and Maven stop at the first failing module; skipped tests counted as passing) and `CE1-1` (the other places Claude Security lists under a flaw were read by nobody) were found by the second readers: the first two are fixed in `dev-workflows` 4.78.0, the third in `security-workflows` 0.14.0. `CE2-1` (a release campaign priced twice in `/brd-proposal`) is fixed in `product-workflows` 3.113.0, `CE3-1` (LINEAGE-CODE-BLOCK) is fixed in `workflows-core` 1.141.0, and `CE5-1` (uv can allow one package to build) is fixed in `dev-workflows` 4.79.0. `design A` and `question N`: built from that design or answer, with no finding of its own. `review of the join`: found by the reviewers who read the demo route's pieces as one.

## What the questions and the designs decide

Put to the maintainer on 2026-12-24, who answered yes to every question and to both designs on the same day. **Design A** carries a customer's corrections and the requirements themselves into the PRD (`docs/superpowers/specs/2026-12-24-brd-carry-design.md`): its batches 1 and 2 are in `product-workflows` 3.111.0, batch 3 is in 3.115.0, and batch 4 is BRD-CARRY-LATER in `to-fix.md`. **Design B** says how a proposal's totals are made (`docs/superpowers/specs/2026-12-24-proposal-totals-design.md`), and is in `product-workflows` 3.113.0.

1. Whether `/brd-intake` may recommend a stop where the document refers to pictures it cannot read.
2. "not checked" as a recorded answer for a picture nobody could read.
3. One confirmation in `/brd-split` for all rows of the slices confirmed.
4. Keeping an emptied slice that holds work.
5. A customer's reworded requirement reaching the slices.
6. Carving a slice from requirements put off.
7. Which finding stands where the blind check cannot settle one.
8. Allowing a name in the customer's own text that looks like one of ours.
9. When `/epics` asks for its plan's approval.
10. An Epic that depends on an earlier one of the same batch.
11. Asking about a requirement no Epic covers.
12. At which level a slice's ARD is reviewed.
13. One form for a PRD's open questions.
14. Handing off a design that departs from an architecture rule.
15. Who ticks off the follow-up of a fix that landed.
16. A number for each place Claude Security lists under one flaw.
17. `/brd-proposal` before design B.
18. `/fix` asking at once where a finding needs a person.
19. The rule that a report gives a verdict for each checklist item.
20. A pull request number nobody knows.
21. Rules of your own that `/prose-style-refresh` would drop.
22. A repository's lint script that rewrites files.
23. Three places where the bundled API guidelines disagree.
24. An architecture repository whose own tests fail already.
25. Numbering an ADR while others wait for review.
26. An install that would build a dependency, or take one from a git repository.
27. The same with an older npm.
28. The same with uv.
29. A draft pull request where an older copy of a library stays vulnerable.
30. One question for all branch names in `/vuln`.
31. The CI check for the flag that refuses git dependencies.
32. Showing the hours before a proposal is written.
33. Which proposal the customer has.
34. When a PRD counts as fully specified.
35. The text of a pull request in the specs repository.

## P1 — `/brd-intake`

- **P1-1** MAJOR — Figures the conversion did not write to files are never read, and no question says so. *Fixed: `product-workflows` 3.109.0 and 3.111.0.*
- **P1-2** MAJOR — Phase 3 builds a `sha256sum` command from the customer's own file names. *Fixed: `product-workflows` 3.109.0.*
- **P1-3** MAJOR — Resuming with a corrected or revised source silently keeps the old one. *Fixed: `product-workflows` 3.109.0.*
- **P1-4** MINOR (first MAJOR) — Phase 1's *Use a different key or path* leads into two questions about this same run, and one truthful answer stops it. *Fixed: `product-workflows` 3.109.0.*
- **P1-5** MINOR — A source path with a space, or a mistyped one, gets a stop that names the wrong cause. *Fixed: `product-workflows` 3.109.0.*
- **P1-6** MINOR — The saved `brd-reader` result is never reused for a BRD with figures. *Fixed: `product-workflows` 3.109.0.*
- **P1-7** MINOR — For an image nobody could read, the run recommends recording that it holds no obligation. *Fixed: `product-workflows` 3.111.0.*
- **P1-8** MINOR — A `figure-reader` dispatch that fails or leaves an image out has no branch, and what is recorded then is never retried. *Fixed: `product-workflows` 3.109.0.*
- **P1-9** MINOR — A stopped defect walk leaves a root with rows and no ledger, which `/brd-split` has no words for. *Fixed: `product-workflows` 3.111.0.*
- **P1-10** MINOR — A copy refused with exit 4 or 5 has no reason to be logged under, and the document's own refused copy has no stop. *Fixed: `product-workflows` 3.109.0.*
- **P1-11** MINOR — A re-run with `--sort-existing` overwrites the three seeds, which the consent does not list. *Fixed: `product-workflows` 3.109.0.*
- **P1-12** MINOR — The command's page leaves out the re-run confirmation, what it discards, the final confirmation and three stops. *Fixed: `product-workflows` 3.109.0.*
- **P1-13** NIT — *Ending early* lists every stop but the mode-reset program's. *Fixed: `product-workflows` 3.109.0.*
- **P1-14** NIT — An `unsourced` candidate asked singly still offers *Ask the customer about this*. *Fixed: `product-workflows` 3.109.0.*
- **P1-15** NIT — The plugin's README counts twelve reference files; there are thirteen. *Fixed: `product-workflows` 3.109.0.*

## P2 — `/brd-split`

- **P2-1** MAJOR — One requirement the instruction did not place makes the walk ask about every row, and Phase 2 never shows that a row was left out. *Fixed: `product-workflows` 3.111.0.*
- **P2-2** MAJOR — A later root run proposes new slices for rows that standing slices already claim; its recommended answers empty those slices and then offer to delete them. *Fixed: `product-workflows` 3.111.0.*
- **P2-3** MAJOR — Removing an "empty" child deletes its grounding, decisions and PRD without saying so, and hands off only three of the deletions. *Fixed: `product-workflows` 3.111.0.*
- **P2-4** MAJOR — Each full write of `slices.md` drops the earlier runs' slices and deferral reasons, which `/brd-package` and `/brd-interview` read. *Fixed: `product-workflows` 3.111.0.*
- **P2-5** MAJOR — After a revised document is taken in, a slice keeps the old wording of its requirements, and every check says it is in step. *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0.*
- **P2-6** MINOR (first MAJOR) — The walk's row read passes `[BR#n]` unquoted, which zsh refuses. *Fixed: `product-workflows` 3.111.0.*
- **P2-7** MAJOR — A root whose intake stopped in its defect walk is split anyway: no step tests that the ledger stands and holds every inventory row. *Fixed: `product-workflows` 3.111.0.*
- **P2-8** MAJOR — Rows deferred to the BRD can never be carved later, while the command and its page show exactly that as the second run. *Fixed: `product-workflows` 3.111.0, `dev-workflows` 4.79.0, `workflows-core` 1.143.0.*
- **P2-9** MINOR — With one slice, the bulk offer puts into it every row the confirmed slice left out, and does not say so. *Fixed: `product-workflows` 3.111.0.*
- **P2-10** MINOR — "…and defer the rest" has two readings on a root. *Fixed: `product-workflows` 3.111.0.*
- **P2-11** MINOR — *Cancel* while keys are taken both ends the run and does not. *Fixed: `product-workflows` 3.111.0.*
- **P2-12** MINOR — *Ground now* is recommended with no word that design frames must be in the slice first. *Fixed: `product-workflows` 3.111.0.*
- **P2-13** MINOR — CLF and the Final report count two routes to an orphan row where there are three. *Fixed: `product-workflows` 3.111.0.*
- **P2-14** NIT — CLF §2 says an orphan row's `evidence` stays empty; on two of the three routes it is not. *Fixed: `product-workflows` 3.111.0.*
- **P2-15** NIT — `split-rows.py`'s docstring sends the reader to the wrong reference for the orphan table. *Fixed: `product-workflows` 3.111.0.*
- **P2-16** NIT — The page's example skips the bulk offer, and its script list is short. *Fixed: `product-workflows` 3.111.0.*

## P3 — `/prd-ground`

- **P3-1** MAJOR — A blind verdict of `NOT-PROVABLE` fits two verification outcomes, and one of them overwrites the finding. *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0.*
- **P3-2** MAJOR — Two clones of one repository are both listed, and *Ground against all <K> listed* grounds both under one name. *Fixed: `product-workflows` 3.109.0.*
- **P3-3** MINOR — No step creates `grounding/`, so the first append of every first run fails. *Fixed: `product-workflows` 3.109.0.*
- **P3-4** MINOR — The verifier is not told that an untracked file is no mismatch, and a mismatch stops the run. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P3-5** MINOR — A staged edit that keeps the line count passes the baseline gate as clean. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P3-6** MINOR — The resume pointer settles a `/prd-ground` item by a heading `baselines.md` never has. *In `to-fix.md`: PRD-GROUND-SETTLES-NOTHING.*
- **P3-7** MINOR — The run's heading in `design-grounding.md` has no stated level or form, and lineage recognises only one. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P3-8** MINOR — The `Run folder kept:` line names the command without the run's flags, so resuming as told changes the run. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P3-9** MINOR — On a specs tree that is no git repository the report says `Lineage: current` though nothing was checked. *Fixed: `product-workflows` 3.109.0.*
- **P3-10** MINOR — The dispatch blocks and all three agents spell a requirement id `BR#n`, while every reader of the written claim needs `[BR#n]`. *Fixed: `product-workflows` 3.109.0.*
- **P3-11** MINOR — The docs page still says an idea-route run cannot meet an open `prd/` branch. *Fixed: `product-workflows` 3.109.0.*
- **P3-12** MINOR — The docs page names none of eight stops the command makes. *Fixed: `product-workflows` 3.109.0.*
- **P3-13** MINOR — *Getting started* says `/prd-ground` takes its repositories from `baselines.md`. *Fixed: `product-workflows` 3.109.0.*
- **P3-14** MINOR — Phase 5's `COMMIT_MISMATCH` stop has no message and reads as a restart inside the run. *Fixed: `product-workflows` 3.109.0.*
- **P3-15** MINOR — Phase 7 states its tests in another order than they must be applied. *Fixed: `product-workflows` 3.109.0.*
- **P3-16** NIT — Phase 10 says "Which of the six arrays below"; there are eight. *Fixed: `product-workflows` 3.109.0.*
- **P3-17** NIT — Two sentences cite a design document the plugin does not carry. *Fixed: `product-workflows` 3.109.0.*
- **P3-18** NIT — Two comparisons with other commands are out of date. *Fixed: `product-workflows` 3.109.0.*
- **P3-19** NIT — "On this route" on the docs page points at the wrong route. *Fixed: `product-workflows` 3.109.0.*
- **P3-20** NIT — Three pages say the command pins every mounted repository. *Fixed: `product-workflows` 3.109.0.*

## P4 — `/brd-interview`

- **P4-1** MAJOR — Merging or dropping a requirement-defect `[C]` loses its `[DEF#n]`: the customer is asked it again in a new round, and the defect never closes. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P4-2** MINOR (first MAJOR) — A resumed run can lose every `[AS#n]` the round recorded: the held round's list does not name them. *Fixed: `product-workflows` 3.109.0.*
- **P4-3** MINOR — Undoing the split of a strategic question splits it again. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P4-4** MINOR — A run resumed after a re-grounding stamps the register as checked against findings it never read. *Fixed: `product-workflows` 3.109.0.*
- **P4-5** MINOR — A question merged into another leaves its rows and findings behind wherever the registry is read. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P4-6** MINOR — The round record does not keep a `[V]`'s findings, though a later run is told to read them back. *Fixed: `product-workflows` 3.109.0.*
- **P4-7** MINOR — Three stops tell the operator to run the command that has just stopped. *Fixed: `product-workflows` 3.109.0.*
- **P4-8** MINOR — "every prompt this command raises is enumerated" leaves out three. *Fixed: `product-workflows` 3.109.0.*
- **P4-9** MINOR — The user page has a sentence with its middle missing. *Fixed: `product-workflows` 3.109.0.*
- **P4-10** MINOR — The user page leaves out stops the command has. *Fixed: `product-workflows` 3.109.0.*
- **P4-11** MINOR — The root stop says to carve a slice even where slices already stand. *Fixed: `product-workflows` 3.109.0.*
- **P4-12** MINOR — Two registry writes at once lose one of them, and both report success. *Fixed: `product-workflows` 3.109.0.*

## P5 — `/brd-package`

- **P5-1** MAJOR — The Final report reads two landed copies that Phase 8 has already deleted. *Fixed: `product-workflows` 3.109.0.*
- **P5-2** MAJOR — A defect whose reason names another slice's requirement stops every slice's package. *Fixed: `product-workflows` 3.109.0.*
- **P5-3** MAJOR — A second package ships dead references to earlier dated working files, and the check cannot see them. *Fixed: `product-workflows` 3.109.0.*
- **P5-4** MAJOR — After a re-grounding, part 5 sends the customer first to a superseded finding. *Fixed: `product-workflows` 3.109.0.*
- **P5-5** MAJOR — The delivery note names the specs repository from an unstated source, with nothing to strip a credential. *Fixed: `product-workflows` 3.109.0.*
- **P5-6** MAJOR — The self-review is told to cite ids bare, and a bare id of another BRD then makes the finding unshippable. *Fixed: `product-workflows` 3.109.0.*
- **P5-7** MAJOR — The customer answers assumptions in section 8, and the reader is told to take decisions from section 7. *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0.*
- **P5-8** MINOR (first MAJOR) — Nothing checks that the de-Obsidianising pass ran, so leftover frontmatter ships the specs tree's own paths. *Fixed: `product-workflows` 3.109.0.*
- **P5-9** MAJOR — One captured markdown file that is not UTF-8 makes the BRD unpackageable, found only at the end. *Fixed: `product-workflows` 3.109.0.*
- **P5-10** MAJOR — A customer's own path or library name that matches a certain class stops the package with no permitted repair. *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0.*
- **P5-11** MINOR — The scan misses the plugin's own name, the harness, model family names, variables and local paths. *Fixed: `product-workflows` 3.109.0.*
- **P5-12** MINOR — Relation 3 misses a working file named by its path, one with a space in its name, and the files §1.1 does not name. *Fixed: `product-workflows` 3.109.0.*
- **P5-13** MINOR — Part 7.2 quotes another BRD's decision statement, whose own ids then resolve in the wrong register. *Fixed: `product-workflows` 3.109.0.*
- **P5-14** MINOR — A prerequisite's bundle is taken from the working tree, though its register is read as landed. *Fixed: `product-workflows` 3.109.0.*
- **P5-15** MINOR — `--depends-on` naming the slice itself turns the package's own stops into notes. *Fixed: `product-workflows` 3.109.0.*
- **P5-16** MINOR — `declare` refuses a bundle whose path and `$SPECS_PATH` differ only by a symbolic link, and the whole handoff is lost. *Fixed: `product-workflows` 3.109.0.*
- **P5-17** MINOR — The manifest lists `.DS_Store`, `Thumbs.db` and other hidden files as the customer's files left out of the bundle. *Fixed: `product-workflows` 3.109.0.*
- **P5-18** MINOR — The `sets` call leaves its path arguments unquoted. *Fixed: `product-workflows` 3.109.0.*
- **P5-19** MINOR — Phase 7 does not say that the note names the prompt by its bundled filename, and nothing checks it. *Fixed: `product-workflows` 3.109.0.*
- **P5-20** MINOR — A rendered copy is never compared with the document it was rendered from. *Fixed: `product-workflows` 3.109.0.*
- **P5-21** MINOR — A token in the reviewer's own words is found only after every finding was disposed, and the re-run starts the walk again. *Fixed: `product-workflows` 3.109.0.*
- **P5-22** MINOR — The page says python3 serves one script; the command runs two. *Fixed: `product-workflows` 3.109.0.*
- **P5-23** NIT — The reviewer is told to cite a question by a bracketed id no question has. *Fixed: `product-workflows` 3.109.0.*
- **P5-24** NIT — "The two therefore differ by exactly that one entry" is wrong by one. *Fixed: `product-workflows` 3.109.0.*

## P6 — `/brd-reconcile`

- **P6-1** MAJOR — A requirement the customer marks `corrected` in section 4 is carried nowhere, and the run does not say so. *Fixed: `product-workflows` 3.111.0.*
- **P6-2** MAJOR — A `[VD#n]` the customer rejects in section 6 is sent to `/prd-ground`, and the slice advances with it still `decided`. *Fixed: `product-workflows` 3.111.0.*
- **P6-3** MAJOR — A `not-approved` review whose questions were all answered still gets "the route is finished with this slice". *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0.*
- **P6-4** MAJOR — A challenged finding is sent to `/prd-ground`, which never sees the challenge or its evidence. *Fixed in part: `product-workflows` 3.111.0: the run prints each challenge beside the grounding run, holds the PRD back, and asks whether that run upheld the finding; that the grounding run reads the challenge is BRD-CARRY-LATER in `to-fix.md`.*
- **P6-5** MAJOR — A customer who disputes a code defect's disposition is promised "a later interview round", and nothing opens one. *Fixed: `product-workflows` 3.111.0.*
- **P6-6** MAJOR — Both sweeps match a bare id in another slice's file, where it names that slice's own record. *Fixed: `product-workflows` 3.109.0.*
- **P6-7** MAJOR — An assumption answered in sections 7 and 8 is walked twice and filed as a conflict. *Fixed: `product-workflows` 3.111.0.*
- **P6-8** MINOR (first MAJOR) — The command file is 547 KB, 61% over the figure LB23 records. *Its figures are in `to-fix.md`, LB23; the size is not cut.*
- **P6-9** MINOR — Nothing says what `evidence` and `round` an answered `[SR#n]` freezes with, or which field names the finding. *Fixed: `product-workflows` 3.111.0.*
- **P6-10** MINOR — An assumption confirmed without a reason can be frozen `open`, and no package asks for the reason again. *Fixed: `product-workflows` 3.111.0.*
- **P6-11** MINOR — `cannot-say` has no place in the confirmation walk. *Fixed: `product-workflows` 3.111.0.*
- **P6-12** MINOR — Review mode has no stated way to stop the walk, and the rule beside it turns "stop" into an answer. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P6-13** MINOR — A session lost at the last handoff question is not finished by a re-run, though the command says it is. *Fixed: `product-workflows` 3.109.0.*
- **P6-14** MINOR — Phase 6 never says who disposes a correction, or shows it to anyone first. *Fixed: `product-workflows` 3.111.0.*
- **P6-15** MINOR — A free-text review's corrected text closes a defect for good with no operator having seen it. *Fixed: `product-workflows` 3.111.0.*
- **P6-16** MINOR — Section-12 rows aimed at a dated file have no disposition. *Fixed: `product-workflows` 3.109.0.*
- **P6-17** MINOR — Step 6a's fetch has no time limit; step 6c's, for the same purpose, has one. *Fixed: `product-workflows` 3.109.0.*
- **P6-18** MINOR — The reader reports only unanswered `[C]`s; the record must list all three kinds. *Fixed: `product-workflows` 3.111.0.*
- **P6-19** MINOR — The docs page gets the filename-date rule wrong, twice. *Fixed: `product-workflows` 3.109.0.*
- **P6-20** MINOR — The docs page's example path starts with `~`, which the command's own test cannot open. *Fixed: `product-workflows` 3.109.0.*
- **P6-21** MINOR — The docs page leaves out a stop a user can meet. *Fixed: `product-workflows` 3.109.0.*
- **P6-22** NIT — The pass heading's form is never given. *Fixed: `product-workflows` 3.109.0.*
- **P6-23** NIT — `conflict` cites ids that candidates do not have. *Fixed: `product-workflows` 3.111.0.*
- **P6-24** NIT — Step 6b's list is never made in a SHA-256 repository. *Fixed: `product-workflows` 3.109.0.*

## P7 — `/idea`, `/create-prd`, `/update-prd`

- **P7-1** BLOCKER — On the BRD route the PRD's author never reads the requirements it is writing the PRD for. *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0.*
- **P7-2** MAJOR — Two of the three routes given for a gap the grill cannot close lead to a run that does nothing. *Fixed: `product-workflows` 3.111.0.*
- **P7-3** MAJOR — A draft that a stopped `/create-prd` left behind is taken for a finished PRD, and `/brd-reconcile` then says to land it. *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0, `dev-workflows` 4.79.0, `docs-workflows` 1.63.0, `security-workflows` 0.15.0.*
- **P7-4** MAJOR — `/create-prd` tells the operator that `/update-prd` never reads the register; it does, so people are sent to overwrite a PRD. *Fixed: `product-workflows` 3.111.0.*
- **P7-5** MAJOR — The vendoring rule that refreshes a copy overwrites another source's copy, and `idea.md` then cites the wrong file. *Fixed: `product-workflows` 3.109.0.*
- **P7-6** MAJOR — Re-running `/idea` on an existing brief grills it from scratch, because the brief is read only after the grill. *Fixed: `product-workflows` 3.109.0.*
- **P7-7** MINOR — `/idea` recommends `/create-prd` for a folder that already holds a PRD. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P7-8** MINOR — The test that tells a file from a prompt misreads both. *Fixed: `product-workflows` 3.109.0.*
- **P7-9** MINOR — Implementation detail the grill surfaces is lost on the BRD route, and the report says the register carries it. *Fixed: `product-workflows` 3.111.0.*
- **P7-10** MINOR — `/update-prd` takes product decisions into the PRD and leaves each one marked as used by nobody. *Fixed: `product-workflows` 3.115.0.*
- **P7-11** MINOR — `/update-prd` never asks what should change, and drops the text a user types to say it; `/create-prd` drops a stray token too. *Fixed: `product-workflows` 3.109.0 and 3.111.0.*
- **P7-12** MINOR — `UPDATE_PRD_NO_PRD` sends a folder holding its PRD under the old file name to `/create-prd`, which writes a second PRD. *Fixed: `product-workflows` 3.109.0.*
- **P7-13** MINOR — `derived_from` is to be read from a field that `idea.md` does not have. *Fixed: `product-workflows` 3.109.0 and 3.111.0, `workflows-core` 1.136.0.*
- **P7-14** MINOR — A copied file whose name holds `#`, `?` or `%` gets a link that opens nothing. *Fixed: `product-workflows` 3.109.0.*
- **P7-15** MINOR — How a PRD writes an open question is given in four ways, and the choice decides whether later commands see it change. *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0.*
- **P7-16** MINOR — On a run addressed by `@<folder>`, every next step offered uses the key that just proved ambiguous. *Fixed: `product-workflows` 3.109.0 and 3.111.0.*
- **P7-17** NIT — Leftovers of inputs that no longer exist, and small slips. *Fixed: `product-workflows` 3.109.0 and 3.111.0.*

## P8 — `/create-ard`, `/epics`

- **P8-1** MAJOR — Two commands send the user to `/epics <PRD>` to refine existing Epics, and that run never touches an existing Epic. *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0.*
- **P8-2** MAJOR — A refined ARD never reaches the Epics drafted from the old one: `/epics` does not record the ARD, and `/create-ard` does not name them. *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0.*
- **P8-3** MAJOR — The plan the user approves is made before the ARD, the components and the Epics are read, and nothing brings it back when they call for another set of Epics. *Fixed: `product-workflows` 3.111.0.*
- **P8-4** MAJOR — The reviewer calls a dependency on an earlier Epic of the same batch a defect, while the writer and the command are told to create them. *Fixed: `product-workflows` 3.111.0.*
- **P8-5** MINOR (first MAJOR) — Nothing says where the ARD draft stands until Phase 6, and either reading breaks something. *Fixed: `product-workflows` 3.111.0.*
- **P8-6** MAJOR — A run on a PRD whose Epics already cover everything scans the code, then asks for a "missing input". *Fixed: `product-workflows` 3.111.0.*
- **P8-7** MINOR — The reviewer's `Scope:` has no rule for a slice, whose run is PRD-level and whose frontmatter says `epic`. *Fixed: `product-workflows` 3.111.0.*
- **P8-8** MINOR — The ARD commits the architect's local paths to the shared repository. *Fixed: `product-workflows` 3.111.0.*
- **P8-9** MINOR — `/epics` uses `themes`, `vi_goal` and `existing_epic_themes`, and no step sets them. *Fixed: `product-workflows` 3.111.0.*
- **P8-10** MINOR — `_coverage.md` is written once, and later steps change which Epic covers what. *Fixed: `product-workflows` 3.111.0.*
- **P8-11** MINOR — A requirement no Epic covers is put to nobody on a first run. *Fixed: `product-workflows` 3.111.0.*
- **P8-12** MINOR — On a slice with no PRD, `derived_from` names a file the route never creates. *Fixed: `product-workflows` 3.111.0.*
- **P8-13** MINOR — The advisory's check for several components in one repository needs a path the run does not have yet. *Fixed: `product-workflows` 3.111.0.*
- **P8-14** MINOR — For a PRD that already has Epics, the ARD's offer has no array. *Fixed: `product-workflows` 3.111.0.*
- **P8-15** MINOR — The clarification gate asks for one prompt that cannot hold its questions. *Fixed: `product-workflows` 3.111.0.*
- **P8-16** MINOR — The list of files the documentation agent must not edit leaves out `threat-model.md`. *Fixed: `product-workflows` 3.111.0.*
- **P8-17** MINOR — Nothing says when an ARD is `draft` and when it is `reviewed`. *Fixed: `product-workflows` 3.111.0.*
- **P8-18** MINOR — The `/epics` page leaves out three questions the command asks, and describes the code scan by a retired term. *Fixed: `product-workflows` 3.111.0.*
- **P8-19** MINOR — The `/create-ard` page says the ARD comes from `ard-seed.md`, which it says elsewhere is normally absent. *Fixed: `product-workflows` 3.111.0.*
- **P8-20** NIT — Two tables say they give each command's flags exactly and leave out `--no-arch`. *Fixed: `product-workflows` 3.111.0.*
- **P8-21** NIT — The report and the coverage file have slots with values the run cannot give. *Fixed: `product-workflows` 3.111.0.*
- **P8-22** NIT — A `/create-ard` run that ends early leaves its temporary files behind. *Fixed: `product-workflows` 3.111.0.*
- **P8-23** NIT — "Confirm the scope" does not say whether to ask. *Fixed: `product-workflows` 3.111.0.*
- **P8-24** NIT — Whether the reviewer hears of a size split on a first run is said two ways. *Fixed: `product-workflows` 3.111.0.*
- **P8-25** NIT — Pre-lint wraps a tracker ticket as a wikilink, and the Epic reviewer asks that every wikilink resolve in the specs tree. *Fixed: `product-workflows` 3.111.0.*
- **P8-26** NIT — Small false statements. *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0.*

## P9 — `/specify`, `/update-spec`

- **P9-1** MAJOR — An Epic's specification is written without reading the PRD-level specification its `## Covers` cites. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P9-2** MAJOR — On a slice that has its own specification, `/specify <SLICE>` first offers to resume that finished session, and can leave its merged `_session.md` modified. *Fixed: `product-workflows` 3.109.0.*
- **P9-3** MAJOR — An Epic whose specification was interrupted after its first stage shows as ● done. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P9-4** MAJOR — After the second Epic, *Next Epic* shows the first as not started and recommends it again; it also has no end and an unhandled choice. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P9-5** MAJOR — Phase 3's soft gate for an unmounted repository can never fire, so the gap it promises to record is not recorded. *Fixed: `product-workflows` 3.109.0.*
- **P9-6** MINOR — A `consumed_by` stamp alone stacks the second Epic's pull request on the first's, and neither the command nor the page says so. *Fixed: `product-workflows` 3.109.0.*
- **P9-7** MINOR — No command takes up a merged specification's own open questions, though every report says to resolve them first. *Fixed: `product-workflows` 3.109.0.*
- **P9-8** MINOR — A repair at the ARD gate can change the grounding files after they were read, and the lineage then records the copy nobody read. *Fixed: `product-workflows` 3.109.0.*
- **P9-9** NIT — The format gives a test case's open question a form the header count does not see, and two rules for that count. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P9-10** NIT — /update-spec says it reads an address "exactly as" /specify does, then allows only a directory. *Fixed: `product-workflows` 3.109.0.*
- **P9-11** NIT — The environment page's "first three" names the wrong commands. *Fixed: `product-workflows` 3.109.0.*
- **P9-12** NIT — The /specify page's list of agents an enforced model pins leaves out two, and names one of the two that degrade. *Fixed: `product-workflows` 3.109.0.*
- **P9-13** NIT — Grilling-technique counts ten commands; its own recipe gives twelve files, and eleven use the technique. *Fixed: `workflows-core` 1.136.0.*

## P10 — `/prd-proposal`, `/brd-proposal`

- **P10-1** BLOCKER — The umbrella tells the customer that requirements its slices deferred or rejected are priced. *Fixed: `product-workflows` 3.113.0.*
- **P10-2** MAJOR — De-duplication compares finding ids that each slice numbers from 1, so it flags unrelated work and never finds shared work. *Fixed: `product-workflows` 3.113.0.*
- **P10-3** MAJOR — "Deduct it" has no amount, and nothing says what a deduction does to Low, High and the role columns. *Fixed: `product-workflows` 3.113.0.*
- **P10-4** MAJOR — An umbrella's own cost driver can cite nothing its reviewer is able to open, and the umbrella has no rule for its naive baseline. *Fixed: `product-workflows` 3.113.0.*
- **P10-5** MAJOR — The umbrella reads a slice-level confidence that no slice proposal carries. *Fixed: `product-workflows` 3.113.0.*
- **P10-6** MAJOR — Every slice excluded still produces an umbrella: a programme total over nothing. *Fixed: `product-workflows` 3.113.0.*
- **P10-7** MAJOR — Excluding a slice that is carved but not yet merged stops the run in Phase 8, after the umbrella is written. *Fixed: `product-workflows` 3.113.0.*
- **P10-8** MAJOR — Pricing the next slice before the first pull request merges asks for the whole profile again, and then makes the first proposal stale. *Fixed: `product-workflows` 3.113.0, `workflows-core` 1.149.0.*
- **P10-9** MAJOR — Nothing keeps the plugin's own vocabulary out of the customer's document, and two instructions put it in. *Fixed: `product-workflows` 3.113.0.*
- **P10-10** MAJOR — The anchor is whatever `proposal.md` is on disk, so a blocked draft or a hand edit becomes "the previous revision" the customer is told about. *Fixed: `product-workflows` 3.113.0.*
- **P10-11** MAJOR — A re-run mints packages, drivers and ids before it opens the anchor, and has no rule for one that goes away. *Fixed: `product-workflows` 3.113.0.*
- **P10-12** MAJOR — The next-step offer sends an ordinary re-price to `--redo`, which discards the anchor and leaves the changelog nothing to diff. *Fixed: `product-workflows` 3.113.0.*
- **P10-13** MAJOR — No rule says how a package's hours are reached, the document need not show it, and the operator never sees the grid before the reviewer does. *Fixed: `product-workflows` 3.113.0.*
- **P10-14** MINOR (first MAJOR) — The schedule has no computation, and the reviewer's FTE test contradicts the peak-concurrency rule. *Fixed: `product-workflows` 3.113.0.*
- **P10-15** MAJOR — The remainder is listed by `[BR#n]`, which the format calls the customer's own identifier and the customer never wrote. *Fixed: `product-workflows` 3.113.0.*
- **P10-16** MAJOR — A PRD worked Epic by Epic never reaches tier 4, and tier 3 keeps recommending the step that cannot raise it. *Fixed: `product-workflows` 3.113.0.*
- **P10-17** MAJOR — A slice priced on an open pull request, or landed but not in this checkout, is walked as never priced. *Fixed: `product-workflows` 3.113.0, `workflows-core` 1.149.0.*
- **P10-18** MINOR — The brief for the reviewer's obligations check points at the wrong file, so an unanswered customer question can go missing unseen. *Fixed: `product-workflows` 3.113.0.*
- **P10-19** MINOR — No rule says totals are the sum of the rendered figures, and the rounding of a half is open, so a correct grid can fail the sum check by 0.1 h. *Fixed: `product-workflows` 3.113.0.*
- **P10-20** MINOR — A slice with no PRD is offered "Price the slice first", a run that stops. *Fixed: `product-workflows` 3.113.0, `workflows-core` 1.149.0.*
- **P10-21** NIT (first MINOR) — The grill asks for the vendor's name, a footer note and the client's name, and no section uses them. *Fixed: `product-workflows` 3.113.0.*
- **P10-22** MINOR — Check 2 asks for role totals of Low and High, which the grid does not have. *Fixed: `product-workflows` 3.113.0.*
- **P10-23** MINOR — "Narrower than the default of the grade one step above" does not say on which side, and has no answer for High. *Fixed: `product-workflows` 3.113.0.*
- **P10-24** MINOR — A confirmed self-review finding sends the customer to the one file the family keeps from them. *Fixed: `product-workflows` 3.113.0.*
- **P10-25** MINOR — An inclusion taken against the walk's advice is to be "enumerated in the coverage statement", which the customer reads. *Fixed: `product-workflows` 3.113.0.*
- **P10-26** MINOR — At tier 1 the run says nothing raises the tier, on a slice where two commands do. *Fixed: `product-workflows` 3.113.0, `workflows-core` 1.149.0.*
- **P10-27** MINOR — The command page leaves out a question each Low package brings. *Fixed: `product-workflows` 3.113.0.*
- **P10-28** NIT — `stamp` rewrites the proposal in place, so a failed write leaves it cut short. *Fixed: `product-workflows` 3.113.0, `workflows-core` 1.149.0.*
- **P10-29** NIT — The record's temporary file is never removed. *Fixed: `product-workflows` 3.113.0.*

## P11 — `/init-architecture`, `/harvest-decisions`, `/promote-decisions`, `/apply-decisions`

- **P11-1** MAJOR — The report's next step has the architect accept an ADR in one place, and the repository this family sets up keeps the status in three. *Fixed: `product-workflows` 3.109.0.*
- **P11-2** MINOR (first MAJOR) — A test that fails already on the default branch is found only after the architect has approved everything, and then stops the run. *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0.*
- **P11-3** MAJOR — A `# comment` inside a code block in one decision cuts its Rule and drops every later decision of the ARD, with no problem reported. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P11-4** MAJOR — An architecture review that was settled still counts as a departure, so /promote-decisions offers to supersede an ADR nobody departs from any more. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P11-5** MAJOR — An ADR merged while it still says `proposed` is reported by nothing, and the run says every record is decided. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P11-6** MAJOR — A second promotion made while the first one's ADRs are still in review gives its ADR the same number. *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0.*
- **P11-7** MINOR (first MAJOR) — The ledger script refuses `RADAR`, the id this family's own catalog gives the radar. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P11-8** MINOR — A drafted ADR can keep two placeholders of the family's own template. *Fixed: `workflows-core` 1.136.0.*
- **P11-9** MINOR — An ADR that brings a new term says the glossary is changed in the same pull request, and nothing changes it. *Fixed: `workflows-core` 1.136.0.*
- **P11-10** MINOR — The grounder and the signals script name an ADR without a frontmatter id differently, so its departures are not counted. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P11-11** MINOR — Any link in an ARD's open questions whose text opens like a ticket or a CWE is reported as an architecture artifact teams depart from. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P11-12** MINOR — /init-architecture sets up a repository on `master` or `trunk` with no origin, and neither later command ever runs in it. *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0.*
- **P11-13** MINOR — With no origin, /promote-decisions and /apply-decisions recommend a push that cannot work. *Fixed: `product-workflows` 3.109.0, `workflows-core` 1.136.0.*
- **P11-14** MINOR — After a set-up, whether the specs repository holds an ARD is counted wrongly in two cases. *Fixed: `product-workflows` 3.109.0.*
- **P11-15** MINOR — A specs repository with no origin, in a folder whose name has a space, never sees its ADRs again. *Fixed: `product-workflows` 3.109.0.*
- **P11-16** MINOR — A symbolic link at `architecture/` takes the harvest out of the specs repository. *Fixed: `product-workflows` 3.109.0.*
- **P11-17** MINOR — The /promote-decisions page leaves out two questions and several stops. *Fixed: `product-workflows` 3.109.0.*
- **P11-18** NIT — A folder of a larger repository, which grounding accepts as the architecture repository, is called read-only. *Fixed: `product-workflows` 3.111.0, `workflows-core` 1.143.0.*
- **P11-19** NIT — Two pages lag behind the commands. *Fixed: `product-workflows` 3.109.0.*

## D1 — `/implement`

- **D1-1** MAJOR — Phase 4's instructions agent edits the user's own `~/.claude/CLAUDE.md`, unreviewed and unasked. *Fixed: `dev-workflows` 4.78.0.*
- **D1-2** MINOR — An ordinary keyed run has no task description: the rule that defines it has no branch for the unit. *Fixed: `dev-workflows` 4.78.0.*
- **D1-3** MINOR — From about Phase 5 the state file's `open` is longer than the Bash tool shows, and nothing says to read the rest. *Fixed: `dev-workflows` 4.78.0.*
- **D1-4** MINOR — The report and the pull request say no edit followed the review, though Phase 4's agents edited files after it. *Fixed: `dev-workflows` 4.78.0.*
- **D1-5** MINOR — The user page never mentions the question that confirms the branch name. *Fixed: `dev-workflows` 4.78.0.*
- **D1-6** MINOR — The routing policy requires a `### Model Routing` section that the report template does not have. *Fixed: `dev-workflows` 4.80.0, `workflows-core` 1.145.0.*
- **D1-7** MINOR — A stop that dies in its tail is offered for resume as a finished run. *Fixed: `dev-workflows` 4.78.0.*
- **D1-8** MINOR — A plan whose first step is "ask user X" goes to the approval question like any other. *Fixed: `dev-workflows` 4.78.0.*
- **D1-9** MINOR — On a specs tree that is no git repository, a failing slice is sent to the wrong stop message. *Fixed: `dev-workflows` 4.78.0.*
- **D1-10** MINOR — Nothing says what to do where the suffixed branch name is taken as well. *Fixed: `dev-workflows` 4.78.0, `workflows-core` 1.136.0.*
- **D1-11** NIT — The multi-source floor leaves `planning_model` unresolved. *Fixed: `dev-workflows` 4.78.0.*
- **D1-12** NIT — A patch's changed files are recorded in git's quoted form, and a rename without its old path. *Fixed: `dev-workflows` 4.78.0.*
- **D1-13** NIT — `context-management.md` gives no rule for a failed capture meant for the planner. *Fixed: `dev-workflows` 4.78.0.*

## D2 — `/fix`, the code handoff, the test and review agents

- **D2-1** MAJOR — `test-baseliner` reads counts and test names that Maven, Gradle, Karma and multi-file Jest do not print, so a healthy suite has no baseline by its own rules. *Fixed: `dev-workflows` 4.78.0.*
- **D2-2** MAJOR — A JavaScript suite with one test file loses every baseline name when the run adds a second file. *Fixed: `dev-workflows` 4.78.0.*
- **D2-3** MAJOR — SECURITY: the Karma and Angular commands can fetch and run a package from the registry. *Fixed: `dev-workflows` 4.78.0.*
- **D2-4** MAJOR — A keyed `/fix` after the unit's branch was merged and deleted fails its whole fetch and continues on the merged branch. *Fixed: `dev-workflows` 4.78.0.*
- **D2-5** MAJOR — An incomplete fix of a queued `/conformance` item is set aside as "not caused by the item", and the gate clears. *Fixed: `dev-workflows` 4.78.0.*
- **D2-6** MAJOR — `/fix` hands the fixer the whole review, and the fixer treats every finding in it as confirmed. *Fixed: `dev-workflows` 4.78.0.*
- **D2-7** MINOR (first MAJOR) — A requirement that was already only partly built can be completed inside a bug fix, with no review after it. *Fixed: `dev-workflows` 4.78.0.*
- **D2-8** MINOR — A finding the fixer defers for a human decision goes round the loop twice before anyone is asked. *Fixed: `dev-workflows` 4.80.0, `workflows-core` 1.145.0.*
- **D2-9** MINOR — `/fix` reads the tree after a check run, but nothing tells it to read the tree before. *Fixed: `dev-workflows` 4.78.0.*
- **D2-10** MINOR — On an open pull request, `/fix`'s push choice does not say that it updates it. *Fixed: `dev-workflows` 4.78.0.*
- **D2-11** MINOR — A bug fix on a `feat/` branch gets a `feat:` subject. *Fixed: `dev-workflows` 4.78.0.*
- **D2-12** MINOR — Parts of `code-writer`'s report that need an answer are read by nothing in `/fix`. *Fixed: `dev-workflows` 4.78.0.*
- **D2-13** MAJOR (first MINOR) — The exact return shapes of `vuln-fixer` and `upgrade-executor` leave out the skipped install scripts. *Fixed: `dev-workflows` 4.79.0.*
- **D2-14** MINOR — `risk-planner` is sent the specification and design in a field it does not define, and never the ARD. *Fixed: `dev-workflows` 4.78.0.*
- **D2-15** MINOR — A retried fixer pass is not told that the first attempt may have edited files. *Fixed: `dev-workflows` 4.78.0.*
- **D2-16** MINOR — "each regression test is green" is concluded without looking for the test. *Fixed: `dev-workflows` 4.78.0.*
- **D2-17** MINOR — A failed capture of the diff so far: stop, or go on without it. *Fixed: `dev-workflows` 4.78.0.*
- **D2-18** MINOR — `test-baseliner` says a suite with no names is compared by counts, and that nothing is ever compared by counts. *Fixed: `dev-workflows` 4.78.0.*
- **D2-19** MINOR — A bug description that starts like a key is taken as one, with no way back. *Fixed: `dev-workflows` 4.78.0.*
- **D2-20** MINOR — The `/fix` page leaves out four questions and gets its Phase 0 heading wrong. *Fixed: `dev-workflows` 4.78.0.*
- **D2-21** NIT — Three small false or dead statements. *Fixed: `dev-workflows` 4.78.0.*
- **D2-22** NIT — `code-writer`'s handoff says `HEAD` on every dispatch of bug work; `/implement`'s fix attempts send `none`. *Fixed: `dev-workflows` 4.78.0.*

## D3 — `/design`, `/ready`

- **D3-1** MAJOR — After the second Epic, *Next Epic* shows the first one as not started and recommends designing it again; with a run folder that pick goes round in circles. *Fixed: `dev-workflows` 4.78.0, `workflows-core` 1.136.0.*
- **D3-2** MAJOR — An ARD deviation must be recorded as an open question, and an open question blocks the handoff. *Fixed: `dev-workflows` 4.80.0, `workflows-core` 1.145.0, `product-workflows` 3.112.0.*
- **D3-3** MINOR (first MAJOR) — The strict repository gate has a *Skip* in front of it, and a path given outside `$REPOS_PATH` still fails it. *Fixed: `dev-workflows` 4.78.0.*
- **D3-4** MINOR — The handoff declares `_design-glossary.md` even where the run never wrote one. *Fixed: `dev-workflows` 4.78.0, `product-workflows` 3.109.0.*
- **D3-5** MINOR — `/design` adds open questions to the specification and leaves its header count wrong. *Fixed: `dev-workflows` 4.78.0, `product-workflows` 3.109.0.*
- **D3-6** MINOR — *Getting started* says `/design` stops only where no repository is mounted. *Fixed: `dev-workflows` 4.78.0.*
- **D3-7** MINOR — *I've remounted — re-scan* ends the run. *Fixed: `dev-workflows` 4.78.0.*
- **D3-8** MINOR — `/ready` never accepts a specs repository whose default branch is not `main` or `master`. *Fixed: `dev-workflows` 4.78.0.*
- **D3-9** MINOR — `/ready` can cap the verdict at `PARTIAL` for a finding its record never shows. *Fixed: `dev-workflows` 4.78.0.*
- **D3-10** MINOR — `/ready --claimed "In Review"` or `"Closed"` is always reported as an over-claim. *Fixed: `dev-workflows` 4.78.0.*
- **D3-11** MINOR — A done Epic "offers *revise*", and nothing defines that offer. *Fixed: `dev-workflows` 4.78.0, `workflows-core` 1.136.0.*
- **D3-12** MINOR — With `prd.md` not on the default branch, `/ready`'s record gives two different reasons for one verdict. *Fixed: `dev-workflows` 4.78.0.*
- **D3-13** MINOR — `/ready`'s `Run folder kept:` line drops `--claimed`, so resuming as told drops the claim. *Fixed: `dev-workflows` 4.78.0, `workflows-core` 1.136.0.*
- **D3-14** NIT — `/design`'s next step never names `/ready`. *Fixed: `dev-workflows` 4.78.0.*
- **D3-15** NIT — The final report "always states exactly one" fan-out outcome, though the loop can have one per Epic. *Fixed: `dev-workflows` 4.78.0.*
- **D3-16** NIT — Three passages say `/design` and `/conformance` are the only exceptions beside `/ready`; `/fix` is one too. *Fixed: `dev-workflows` 4.78.0.*

## D4 — `/conformance`

- **D4-1** MAJOR — Nothing ever ticks the follow-up of a fix that landed, so every later `/fix` and `/implement` takes it as work again. *Fixed: `dev-workflows` 4.79.0, `workflows-core` 1.143.0.*
- **D4-2** MAJOR — A requirement that two repositories satisfy together is put to the person as a discrepancy. *Fixed: `dev-workflows` 4.78.0.*
- **D4-3** MAJOR — The walk does not show the departures and deferrals on record, though `/implement` writes them for it. *Fixed: `dev-workflows` 4.78.0.*
- **D4-4** MAJOR — A requirement whose other repository was not traced is reported as missing. *Fixed: `dev-workflows` 4.78.0.*
- **D4-5** MAJOR — An evidence path and a commit read from a record go into a shell command untested and unquoted. *Fixed: `dev-workflows` 4.78.0, `workflows-core` 1.136.0.*
- **D4-6** MINOR — Neither the report nor the page says that a missing test, or a departure from the design alone, goes unreported; the reason the page gives is wrong for a test case. *Fixed: `dev-workflows` 4.78.0.*
- **D4-7** MAJOR — An entry already `resolved` has no rule for what comes next: its requirement can fail again while the record still says `resolved`. *Fixed: `dev-workflows` 4.78.0 and 4.79.0.*
- **D4-8** MINOR — The lists of the record name a requirement by its id alone, which names several. *Fixed: `dev-workflows` 4.78.0.*
- **D4-9** MINOR — A *fix the code* whose follow-up was cancelled at the preview is never queued again on an Epic, or on the PRD's own entries. *Fixed: `dev-workflows` 4.79.0, `workflows-core` 1.143.0.*
- **D4-10** MINOR — The format does not say to leave out a `flags:` line that has nothing to say, and one reader then drops the entry. *Fixed: `dev-workflows` 4.78.0.*
- **D4-11** MINOR — "couldn't find remote ref" is looked for in git's translated output. *Fixed: `dev-workflows` 4.78.0, `workflows-core` 1.136.0.*
- **D4-12** MINOR — The list of what the documentation agent must not edit leaves out `threat-model.md`. *Fixed: `dev-workflows` 4.78.0; `/scan`'s list: `security-workflows` 0.14.0; `/epics`' list: `product-workflows` 3.111.0.*
- **D4-13** MINOR — The tracer's command forms are unquoted. *Fixed: `dev-workflows` 4.78.0.*
- **D4-14** MINOR — A clone with no `origin` is reported as no clone, with a remedy that cannot help. *Fixed: `dev-workflows` 4.78.0.*
- **D4-15** NIT — The format counts five reasons for an unused model; the command has six. *Fixed: `dev-workflows` 4.78.0.*
- **D4-16** NIT — *Ending early* lists every stop but step 6's. *Fixed: `dev-workflows` 4.78.0.*
- **D4-17** NIT — `run-state.py`: a file that is not UTF-8 exits 2, not 5, and its message names no file. *Fixed: `dev-workflows` 4.78.0.*

## D5 — `/vuln`, `/upgrade`, install-time code

- **D5-1** MAJOR — SECURITY: `npm install --ignore-scripts` still runs code that a dependency taken from a git repository ships. *Fixed: `dev-workflows` 4.79.0.*
- **D5-2** MAJOR — SECURITY: A requirements file, or a uv project's own setting, turns the build of a source package back on, and the package's code runs. *Fixed: `dev-workflows` 4.79.0.*
- **D5-3** MAJOR — `/vuln` has no outcome for a library that is already safe, or for a CVE with no fixed release. *Fixed: `dev-workflows` 4.79.0.*
- **D5-4** MAJOR — A CVE is reported `OK` without any check that the vulnerable version is gone. *Fixed: `dev-workflows` 4.79.0.*
- **D5-5** MAJOR — A reverted fix can be committed and offered as an ordinary pull request that says the CVE is remediated. *Fixed: `dev-workflows` 4.79.0.*
- **D5-6** MAJOR — The review of a risky fix covers the user's own uncommitted files, and the fixer may edit and commit them. *Fixed: `dev-workflows` 4.79.0.*
- **D5-7** MAJOR — A resumed `/upgrade` plans on, and cuts its branch from, whatever branch the user has gone back to. *Fixed: `dev-workflows` 4.79.0.*
- **D5-8** MAJOR — In an `/upgrade` batch, a regression the user kept is charged to every later component. *Fixed: `dev-workflows` 4.79.0.*
- **D5-9** MAJOR — The Opus risk plan the user approves never reaches the agent that does the upgrade. *Fixed: `dev-workflows` 4.79.0.*
- **D5-10** MAJOR — The Spring Boot 3 recipe renames JDK packages and breaks the build. *Fixed: `dev-workflows` 4.79.0.*
- **D5-11** MAJOR — A version range in the manifest makes the fixer refuse a good report as stale. *Fixed: `dev-workflows` 4.79.0.*
- **D5-12** MAJOR — In a Python repository with a virtual environment, the tests can run on the old version and be reported `OK`. *Fixed: `dev-workflows` 4.79.0.*
- **D5-13** MINOR — Nothing says in which folder, or for which workspace member, an install runs. *Fixed: `dev-workflows` 4.79.0.*
- **D5-14** MINOR — `/vuln` stops on a branch that exists, and the naming rule it follows says to add a suffix. *Fixed: `dev-workflows` 4.79.0, `workflows-core` 1.143.0.*
- **D5-15** MINOR — Both commands confirm the branch name, and neither they nor their pages say so. *Fixed: `dev-workflows` 4.79.0, `workflows-core` 1.143.0.*
- **D5-16** MINOR — An allowed npm package can be reported as built when npm ran nothing. *Fixed: `dev-workflows` 4.79.0.*
- **D5-17** MINOR — Nothing says what happens when the Opus confirmation pass disagrees. *Fixed: `dev-workflows` 4.79.0.*
- **D5-18** MINOR — A Gradle build with dependency locking or verification refuses the new version, and the references do not say so. *Fixed: `dev-workflows` 4.79.0.*
- **D5-19** MINOR — The secret scan reads only the first credential on a line. *Fixed: `dev-workflows` 4.79.0.*
- **D5-20** MINOR — Two files disagree on which safe version to pick. *Fixed: `dev-workflows` 4.79.0.*
- **D5-21** MINOR — Neither command says what to do with no argument. *Fixed: `dev-workflows` 4.79.0.*
- **D5-22** MINOR — SECURITY: The rebuild command the user is told to run is built from the name a package gives itself, which can hold shell text. *Fixed: `dev-workflows` 4.79.0.*
- **D5-23** MINOR — The plan format cannot hold `.github/workflows`, which the command offers as a component. *Fixed: `dev-workflows` 4.79.0.*
- **D5-24** MINOR — Facts in the lookup references that send an agent to the wrong value. *Fixed: `dev-workflows` 4.79.0.*
- **D5-25** NIT — Small ones. *Fixed: `dev-workflows` 4.79.0.*

## S1 — `security-workflows`, the register format

- **S1-1** BLOCKER — No scan by the current Claude Security ever closes a fix: `register.py` looks for a mode name that version no longer writes. *Fixed: `security-workflows` 0.14.0, `workflows-core` 1.138.0.*
- **S1-2** MAJOR — A second scan that finds the "fixed" flaw still there asks nothing and sends the Dev to merge. *Fixed: `security-workflows` 0.15.0, `dev-workflows` 4.79.0, `workflows-core` 1.143.0.*
- **S1-3** MAJOR — One flaw copied into two places in a file makes the whole scan impossible to record. *Fixed: `security-workflows` 0.14.0, `workflows-core` 1.138.0.*
- **S1-4** MAJOR — A finding already fixed on the branch is handed to `/fix` again. *Fixed: `security-workflows` 0.15.0, `dev-workflows` 4.79.0, `workflows-core` 1.143.0.*
- **S1-5** MINOR — A verifying scan that closes nothing does not say why. *Fixed: `security-workflows` 0.14.0, `workflows-core` 1.138.0.*
- **S1-6** MINOR — The scan's report lands in the folder Claude Code was started in, and the `--import` line a stop prints is then refused. *Fixed: `security-workflows` 0.14.0.*
- **S1-7** MINOR — A live file with a `%` in its name is offered as gone, with *confirm fixed* suggested. *Fixed: `security-workflows` 0.14.0, `workflows-core` 1.138.0.*
- **S1-8** MINOR — A repository name the register cannot hold is found out only after the scan is paid for. *Fixed: `security-workflows` 0.14.0.*
- **S1-9** MINOR — SECURITY: Rebuilding the register writes through a symbolic link that the specs repository commits. *Fixed: `security-workflows` 0.14.0, `workflows-core` 1.138.0.*
- **S1-10** MINOR — Cancelling a follow-up in a `--verify-fixes <KEY>` run drops a pending `--triage` offer. *Fixed: `security-workflows` 0.14.0.*
- **S1-11** MINOR — The folder to scan is handed over in a form Claude Security's recipe says is never the folder. *Not settled by reading: a live run decides (`to-test-on-real-project.md`, SCAN-VERIFY).*
- **S1-12** MINOR — Most commands leave the repository's path unquoted. *Fixed: `security-workflows` 0.14.0.*
- **S1-13** NIT — "Claude Security marks a scan unverified only where none returned" is not so. *Fixed: `security-workflows` 0.14.0.*
- **S1-14** NIT — A paragraph cuts the status table in two. *Fixed: `security-workflows` 0.14.0, `workflows-core` 1.138.0.*

## Q1 — `prose-style`, `acli`, `guideline-reviewers`, the root README

- **Q1-1** BLOCKER — `/prose-review-pr` reviews the files on disk, not the pull request's. *Fixed: `prose-style` 0.9.0.*
- **Q1-2** MAJOR — A pull request merged with GitHub's merge button is never found by its number. *Fixed: `prose-style` 0.9.0.*
- **Q1-3** MAJOR — An open pull request's number is matched as a substring of any remote branch name, and the wrong branch is reviewed as that pull request. *Fixed: `prose-style` 0.10.0.*
- **Q1-4** MAJOR — `/prose-style-refresh` deletes overlay rules that the sources it managed to read do not repeat. *Fixed: `prose-style` 0.10.0.*
- **Q1-5** MAJOR — File names from a pull request, and a typed branch name, reach the shell untested. *Fixed: `prose-style` 0.9.0, `guideline-reviewers` 1.3.0.*
- **Q1-6** MINOR — Changed files are misplaced when the command runs from a subdirectory, and when a name is not ASCII. *Fixed: `prose-style` 0.9.0.*
- **Q1-7** MINOR — A failed fetch is silent, and a single-branch clone can review no branch. *Fixed: `prose-style` 0.9.0.*
- **Q1-8** MINOR — `--fix`'s second check drops `--rules` and `--doc-type`, and its count leaves files out. *Fixed: `prose-style` 0.9.0.*
- **Q1-9** MINOR — A directory the user names is reported as holding no markdown where its path holds `build`, `dist` or `vendor`. *Fixed: `prose-style` 0.9.0.*
- **Q1-10** MINOR — A named file that is not `.md` is dropped without a word, and paths are unquoted in the `find`. *Fixed: `prose-style` 0.9.0.*
- **Q1-11** MINOR — A third of the checker's rules have no severity. *Fixed: `prose-style` 0.9.0.*
- **Q1-12** MINOR — The same word has two rule ids, one of which is fixed and the other never. *Fixed: `prose-style` 0.9.0.*
- **Q1-13** MINOR — `/prose-review-pr` misses a Vale configuration below the directory it runs from. *Fixed: `prose-style` 0.9.0.*
- **Q1-14** MINOR — `--severity` says nothing about Vale's findings. *Fixed: `prose-style` 0.9.0.*
- **Q1-15** MINOR — The page says the two sets of findings are merged; the command keeps them apart. *Fixed: `prose-style` 0.9.0.*
- **Q1-16** MINOR — The refresh is told to page through a long document with parameters its tool does not have. *Fixed: `prose-style` 0.9.0.*
- **Q1-17** MINOR — With `mode: replace`, a subject the source does not cover loses the baseline's rules. *Fixed: `prose-style` 0.9.0.*
- **Q1-18** MINOR — `--dry-run` still offers to create the directory and to write `source.yml`. *Fixed: `prose-style` 0.9.0.*
- **Q1-19** MINOR — A `README.md` in an overlay directory is both ignored and read as rules. *Fixed: `prose-style` 0.9.0, `guideline-reviewers` 1.3.0.*
- **Q1-20** MINOR — Two taught examples of `## Allowed` do the opposite of what they say. *Fixed: `prose-style` 0.9.0.*
- **Q1-21** MINOR — Files from two repositories are all checked under the first one's overlay. *Fixed: `prose-style` 0.9.0.*
- **Q1-22** MINOR — The baseline both requires and forbids `>` between navigation steps. *Fixed: `prose-style` 0.9.0.*
- **Q1-23** MINOR — Product commands pass an input the checker does not declare. *Fixed: `product-workflows` 3.109.0.*
- **Q1-24** MINOR — `/release-notes` has no branch for a style check that failed. *Fixed: `docs-workflows` 1.62.0.*
- **Q1-25** NIT — One bullet says inline code is never flagged and gives a flagged example in inline code. *Fixed: `prose-style` 0.9.0.*
- **Q1-26** NIT — After a git failure the user is told to give file paths, which the command does not take. *Fixed: `prose-style` 0.9.0.*
- **Q1-27** NIT — The fix offers promise formatting fixes the fixer refuses. *Fixed: `prose-style` 0.9.0.*
- **Q1-28** NIT — The closing `--fix` suggestion drops the run's other flags. *Fixed: `prose-style` 0.9.0.*
- **Q1-29** NIT — Two references send the reader to each other for a rule neither explains. *Fixed: `prose-style` 0.9.0.*
- **Q1-30** MINOR — In a container, the documented login covers Jira only, and Confluence stays signed out. *Fixed: `acli` 0.1.7.*
- **Q1-31** MINOR — Comment text is shown only in double quotes, where backticks and `$` run or vanish. *Fixed: `acli` 0.1.7.*
- **Q1-32** NIT — `--editor` is offered to an agent that has no editor. *Fixed: `acli` 0.1.7.*
- **Q1-33** MAJOR — `guideline-reviewer` runs the repository's lint script even where it holds `--fix`, and rewrites source files. *Fixed: `guideline-reviewers` 1.3.1, `docs-workflows` 1.63.0.*
- **Q1-34** MAJOR — Nine of the 24 API guideline files are never loaded, so their rules are not applied and compliant APIs are marked wrong. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-35** MAJOR — The agent's rule for a scope's resource contradicts the mapping it loads. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-36** MINOR (first MAJOR) — The linter flags the guideline's own form of a custom method. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-37** MAJOR — `check_guidelines.py` reports critical violations on correct JSX and misses real ones, because a tag "ends" at an arrow function. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-38** MAJOR — The override shown for adopting the ruleset is not a valid rule, and following it turns the lint off. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-39** MINOR — `extends` needs a stable path to the bundled ruleset, and none is given. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-40** MINOR — Four rules read schema properties as headers and scopes. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-41** MINOR — Nobody checks an operation marked `security: []`. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-42** MINOR — A naming violation is a Mistake with the linter and an Improvement without it. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-43** MINOR — A missing `operationId` is a Mistake by the agent's list and a warning from the linter. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-44** MINOR — A repository's `.spectral.js` ruleset is ignored. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-45** MINOR — Current Bun and TypeScript ESLint set-ups are not recognised. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-46** MINOR — The scanner reports "No violations found." for code it never opened. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-47** MINOR — Two of the scanner's checks do not test what they say. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-48** MINOR — Nothing says what to do with the scanner's findings. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-49** MINOR — The agent must always offer a report file that nothing can write. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-50** MINOR — The overlay's result has no place in either report format, and the API command does not hand over `--rules`. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-51** MINOR — The starter template breaks two of the rules a review applies. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-52** MINOR — Update responses must carry `version`, which the recommended locking mechanism does not use. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-53** MINOR — Documented value lists break the enum rule, which the linter enforces at `error`. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-54** MINOR — Bulk operations contradict two other rules. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-55** MINOR — `createdTime` is required in one file and is the example of a bad name in another. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-56** MINOR — An idempotent custom method has no allowed HTTP method. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-57** MINOR — Versioning of operational APIs is mandatory in one file and optional in another, and an example breaks the version rule. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-58** MINOR — The error envelope is **should** in one file and **must** in three. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-59** MINOR — The words that make a rule binding are defined in a form no file uses. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-60** MINOR — The multi-service example maps a POST to `read`. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-61** NIT — `nextPageKey` is required and optional for page-number paging. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-62** NIT — The guide names a service in the form it forbids. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-63** NIT — The ruleset cites a section that is in another file. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-64** MINOR — A Level AAA criterion is presented as part of the AA target. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-65** MINOR — A missing help menu is reported as a WCAG failure it is not. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-66** MINOR — The dashboard rules contradict themselves on headings and on reflow. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-67** NIT — The limit of two header actions is both mandatory and not enforced. *Fixed: `guideline-reviewers` 1.3.0.*
- **Q1-68** MINOR — The size of the marketplace's skill listing is out of date in six pages, and the README differs from the other five. *Fixed: the README and five places with the first wave, `guideline-reviewers`' page in `guideline-reviewers` 1.3.0.*
- **Q1-69** MINOR — The README says every `product-workflows` command stops without `SPECS_PATH`, and leaves `/fix` out. *Fixed: the README, and `docs-workflows` 1.62.0.*
- **Q1-70** NIT — `guideline-reviewers`' homepage is the repository's front page. *Fixed: `guideline-reviewers` 1.3.0.*
