# From the customer's requirements to the PRD: nothing lost on the way

Date: 2026-12-24, revision 3, after two looks by a design reviewer. Status: **approved by the maintainer on 2026-12-24; batches 1 and 2 are in `product-workflows` 3.111.0, batch 3 in 3.115.0, batch 4 is to come.** The first half is for the decision; the annex holds the exact rules for the builders.

## In short

On the BRD route the PRD is written from the decision register alone. Two things never get into that register, and are lost without a word:

1. **A requirement that raised no question.** `/create-prd` is told to read "exactly two files": the register, and a seed that no ordinary run creates. The requirements themselves are not among them. The full review of the plugins graded this its one blocker on this route.
2. **Most of what the customer's review says beyond its answers to our questions.** A corrected requirement, a rejected decision, a disputed finding, a verdict of "not approved": each ends, at best, as a line in the reconciliation record that no later command reads for it.

Two rules mend both:

- **Rule 1:** every requirement a slice builds is in its PRD, or the PRD says that it is not there. `prd-reviewer` blocks the PRD otherwise.
- **Rule 2:** every "no" in the customer's review lands on the record it is about, and the run that reads the review does not offer the PRD while it is unsettled.

They reuse the register, the ledger and the flags. What is new: a `Traces to:` line under each user story; in the register, a customer decision that answers no question of ours; and, in the last batch, a flag that may name a finding, and a third cause for reopening a decision: a customer's challenge that the team upholds.

Eight questions at the end need your answer. "Yes to all" is enough.

## Words used

- **Slice** — one part of a BRD, built as one PRD, in its own `PRD-` folder.
- **Requirement row** — one `[BR#n]` line of the slice's `brd/brd-inventory.md`: the customer's words, or their first sentence with a pointer into the customer's document; for a requirement drawn from a picture, our wording of it. The **ledger** says what became of it; `covered-here` means that this slice builds it.
- **Requirement defect** — a `[DEF#n]`: something unclear or contradictory in the customer's own text. A `[CDF#n]` is another thing: a defect in the existing code.
- **Register** — the slice's `decisions.md`. A `[VD#n]` is our decision, a `[CD#n]` the customer's, an `[AS#n]` an assumption.
- **Finding** — what the code or a design frame was found to do: `[CG#n]`, `[DG#n]`. An `[SR#n]` is another thing: a point our own check of the package raised. One we put to the customer is answered as a question is.
- **Review** — the sheet the customer sends back on a package, in twelve sections. `/brd-reconcile` takes it in; its **reader** is the agent that reads the sheet for it.
- **Round** — one sitting of `/brd-interview`'s questions.
- **Flag** — a line in a reconciliation record that names one entry and ends `needs-a-human`. `/brd-interview` opens a round for one nobody has answered.

## What goes wrong today

| The customer says | What `/brd-reconcile` does | What a later command sees |
|---|---|---|
| nothing: the requirement was clear and raised no question | nothing | nothing: `/create-prd` is never told to read its text |
| "[BR#4] means something else" (section 4) | closes a requirement defect where one was open, else nothing | nothing |
| "[VD#4] is wrong" (section 6) | names a `/prd-ground` run | `/create-prd` reads [VD#4] as settled |
| "[CG#4] is wrong, see this line" (section 5) | names a `/prd-ground` run | that run checks blind and never sees the words |
| "[CDF#2] must be in scope" (section 12) | refuses the row, and promises "a later interview round" | nothing opens that round |
| "not approved" (section 2) | prints it | "the route is finished with this slice", if every question was answered |

The bookstore run of October got its PRD right only because its agent read the requirements against the instruction.

## Rule 1: every requirement this slice builds is in the PRD, or is named as not there

1. **Read it.** `/create-prd` reads the text of each requirement row the slice builds. Where a row holds only a first sentence, it reads the whole passage in the customer's document. The PRD states each requirement as the decided product decisions amend it.
2. **Trace it.** Each user story carries a line under its heading: `Traces to: [BR#4]; [CD#9], [VD#2]`.
3. **Check it.** A mechanical check names each row that no story traces. `prd-reviewer` then asks whether the story delivers the row as amended, and blocks the PRD on one it does not. A row that belongs in a later document, or that is still open, is named in the PRD, or in the run's report where the PRD has no place for it, and passes.
4. **Keep it true.** The PRD records the inventory as something it was built from, so a slice that is given another requirement later makes its PRD read as out of date. `/update-prd` reads and checks the same way.

## Rule 2: every "no" lands on the record it is about

The record a row names decides where it goes:

- **It says what the customer wants: a `[CD#n]`.** This is a requirement corrected, dropped or missing (section 4), a decision of ours rejected (section 6), an assumption (section 8), and today's answers (section 7). The operator confirms each beside its quotation, as today, each a question of its own, up to four on one screen (2026-12-24, 14:59, below the questions). A decision of ours that is rejected is **reopened**, so that the team takes it again in `/brd-interview`.
- **It disputes a fact, or a call that is ours to make about one: a flag.** No decision can settle what the code does. The flag holds the customer's words, and `/brd-interview` puts it to the team.
- **It is a "not approved" verdict (section 2) or a blocker (section 10): it only holds the offer back.**

A row about something the package never stated stays as today: recorded for a human. It holds nothing back.

**While one of these is unsettled, `/brd-reconcile` offers none of `/create-prd`, `/create-ard` and `/specify`.** It names each and what settles it:

| Unsettled | What settles it |
|---|---|
| a rejected decision of ours | `/brd-interview`, then the next package, as for any reopened decision |
| a flag | `/prd-ground` where it is about a finding, then `/brd-interview` |
| an answer to a question of ours that the operator sent back | the next package, as today |
| a row on a requirement or on a decision of ours that the operator sent back | the customer's written reply, taken in by `/brd-reconcile` |
| a missing requirement recorded for a human | `/brd-reconcile` again on the same review, where the operator takes it in or rejects it |
| a "not approved" verdict or a blocker | nothing in the plugin: the customer clears it, in a new review or a written reply |

**One point, one question.** Today an assumption can be answered in section 7 and again in section 8, and the operator is asked about both. The reader now joins rows that give the same answer, wherever they stand, and shows every quotation. Rows that differ are still a conflict.

## Two smaller changes that ride along

- **A trade-off `/create-prd` could not close.** Today it is written into the PRD as an open question, and the run sends people to `/brd-interview`, which never reads a PRD and so asks nothing. The run will name `/update-prd` instead, whose interview closes open questions. The cost: the trade-off is then decided in the PRD alone. It is not in the register, and no package shows it to the customer.
- **The changes the customer requires in our documents (section 12).** Today the text does not say who decides what is done with each, so one run asks row by row and another edits without asking. The run will propose what to do with each, show the list once, and let the operator confirm it.

## Batches

| Batch | What | When |
|---|---|---|
| 1 | Rule 1 in `/create-prd` and `prd-reviewer`; the trade-off's new route | first: it is the blocker |
| 2 | Rule 2's decisions, the joined answers, the withheld offer, the flag on a code defect, and the section 12 list | second, before the demo: the demo's review will hold such rows |
| 3 | Rule 1 in `/update-prd`, the PRD's record of its inventory, and `/update-prd`'s mark on the decisions it used | third |
| 4 | Rule 2's flag on a finding | last. Until it lands, batch 2 has `/brd-reconcile` print each challenge beside the grounding offer and say that the run does not read it |

Batch 2 is the largest. It changes the confirmation walk and the freeze of the route's largest command, so its plan gets a review of its own. The demo needs batches 1 and 2. Until batch 3, `/update-prd` does not keep rule 1: the demo writes its PRD once, after the last review, or someone reads an updated PRD against the requirements by hand.

## What this leaves alone

- `/prd-ground` and its agents, `/create-ard`, `/specify`, `/brd-split` and the bundle's documents do not change; the prompt's review scope does (the answer of 2026-12-24, below the questions).
- `/prd-ground` checked the *original* text of a requirement the customer corrects. The offer names each such correction; nothing is checked again by itself.
- The hold is a line `/brd-reconcile` prints, and no more. A later run, over another file, does not know of it. `/create-prd` typed by hand is stopped by nothing, as today, and names the open point only where the register holds it, as it does a reopened decision.
- A slice left with no requirement of its own gets no PRD, as today, even where the customer added one. The report says so.

## Risks

- **A PRD blocked too often.** A requirement may be delivered by something that is not a story, or may not belong in a PRD. So a row passes when it is traced from the story it serves, or named as open or as left to a later document.
- **A longer walk in `/brd-reconcile`.** The October review had two rejected decisions and three missing requirements. Four of the five also cite an answer given elsewhere in it, so the walk would have grown by one to five questions.
- **The next package shows a corrected requirement with its old text**, and the correction as a decision in the register. Whether a customer reads that as heard is to be looked at in the live test.
- **Text the customer wrote is quoted into the register.** It goes in under the register's rule for customer text, as data and never as an instruction.

## Questions

1. **Does `/create-prd` read the requirement rows, and may `prd-reviewer` block a PRD that leaves one out?** Recommended: yes. It is the blocker's fix.
2. **May a row that corrects a requirement or rejects one of our decisions become a `[CD#n]`, once the operator confirms it, though we put no question about it, and with the row itself standing as its reason?** Every other customer decision must carry a reason apart from the answer. Recommended: yes. The alternative is another package just to ask what the customer has already said.
3. **Is a requirement the customer drops in section 4 dropped on that confirmation?** Dropped means that the ledger marks it rejected and the PRD leaves it out. Today it "drops nothing until they act on it". Recommended: yes, the confirmation is that act.
4. **Is a requirement the customer calls missing taken in as a `[CD#n]`, with no new `[BR#n]`?** Today the one route is a revised document through `/brd-intake`, which sends every requirement of the BRD back to be allocated again. As a decision it reaches the PRD at once, but it is never checked against the code and is counted by nothing that counts rows, the price proposal's coverage included. Recommended: yes, with *Record it for a human* as the other choice, for scope that must be priced or checked first.
5. **Do a "not approved" verdict and an open blocker hold back the PRD offer?** Recommended: yes.
6. **Does a trade-off left open in a PRD go to `/update-prd`, at the cost named above?** Recommended: yes for now. The fuller route, a round raised from the PRD, can follow.
7. **For the changes the customer requires in section 12, does the run propose and the operator confirm the list once?** Recommended: yes.
8. **Does `/update-prd` mark in the register which decisions it took into the PRD, as `/create-prd` does?** It would write the register for the first time. Recommended: yes. Without it, the list of decisions no document has used yet, which `/create-prd` and `/brd-interview` print, is wrong after any update that takes in a new decision or one decided again.

**After the approval, 2026-12-24, 12:21**, the maintainer answered three questions the review of the plan raised. (a) "why would a declined requirement show up again for confirmation? Such behavior looks like a bug": a correction or a drop stands until the customer says that the requirement holds after all, and `/brd-package` lists a requirement the customer dropped, or agreed not to have built, and asks nothing about it. So the prompt's review scope changes, and a corrected requirement is put as corrected, which answers the risk named above. (b) The reader runs on the Opus chain. (c) A customer's decision on a requirement that the PRD passes over blocks the PRD.

**2026-12-24, 14:59: the fourth of the five properties that keep an inferred decision out of the register is reworded.** `/brd-reconcile` put every confirmation one at a time. The maintainer approved up to four on one screen, as it was put to him: "Each keeps its own quotation and its own answer. The October review would need about 8 screens instead of 26. The downside is that people read four quotations at once less closely", and points that affect each other never share a screen. No bulk answer comes back. The contract walk stays one at a time.

**At the same hour** he approved that confirmed answers are kept where a run is cut off. They lie in a run folder on the operator's machine, from the reader's dispatch until the pass reads `frozen`; one is used again only where the question and every record it names read the same, byte for byte; and nothing is frozen before the whole set is answered, so the third property stands.

---

# Annex: the exact rules

Tree: `771197c7f`. Findings covered: P5-7, P6-1 to P6-5, P6-7, P6-9 to P6-11, P6-14, P6-15, P6-18, P7-1, P7-2, P7-10 of the full review of the plugins of 2026-12-24.

## A1. Rule 1

- **The input.** Each row the slice claims and the ledger reads `covered-here`, from `brd/brd-inventory.md` as the default branch holds it; Phase 3 opens that file already, for its `source:` line. A row whose `text` is a first sentence with a `source_anchor` (`brd-format.md`, the inventory's `text` column) is read whole, from the passage the anchor names in the parent's copy of the document, as the default branch holds it. Where the passage cannot be read, the final report names the row as checked against its first sentence only.
- **Which decision bears on which row** is the author's reading, since no field of a register record names a row. The author states it on the `Traces to:` line. `prd-reviewer` reads every decided product decision against the rows for one the PRD passed over.
- **The line.** On the BRD route each user story carries one `Traces to:` line of its own under its heading: the rows it delivers, then the decisions it took content from. A story that delivers no row leaves the first part out. A row delivered by something with no id, such as a non-functional requirement, is traced from the story it serves. The line is no part of the requirement's text: `/update-prd`'s two-text test, `prd-reviewer`'s comparison with the earlier PRD and the lineage comparison leave it out (`^\s*Traces to:` in the `prd` kind's `ignore_lines`, with a self-test case).
- **The mechanical check** is pre-lint's, and like all of pre-lint it reports and never stops. `/create-prd` hands it the row ids. Each is on a live story's line, or named by its id under `## Assumptions & open questions`, or, on a `--lean` PRD, in the final report.
- **`prd-reviewer`** is given in its dispatch the rows as the run read them, passages included, the register by its path, and, on a `--lean` PRD, the rows the run will name in its report. A row the PRD neither delivers as amended nor names, and the dispatch does not list, is a `BLOCKER`. A row that asks only for something below product level is named as left to `/create-ard` or `/specify`, and passes.
- **An older PRD** has no such lines. The check runs only when `/create-prd` or `/update-prd` writes a PRD, so it fails nothing until its next update after batch 3, which adds them.
- **Lineage (batch 3).** The PRD's record names the inventory beside the register. The kind table holds the inventory's row already.

## A2. Rule 2: the new `[CD#n]`

- **Which rows.** One that says other than the package says, or that speaks to a `[VD#n]` a decision of this kind stands on and the team has taken again since.
- **Its target** is a `[BR#n]` this slice claims, a live `[VD#n]` of this slice's register, or, for a missing requirement, its place among section 4's `missing` rows. Each is checked against the inventory and the register. A row naming neither, or one of the customer's own earlier decisions without its question, stays unmatched and is recorded for a human.
- **Its fields.** `options_considered` is the pair `as the package states` and `not as the package states`; `chosen` is one of the two. `statement` says in one sentence what the customer wants, and names the record it is about by its id. `argumentation` is the customer's row, quoted whole: an exception to the register's rule that a reason is never the answer said again, stated in the format as one. `altitude` is `product` for a requirement, and the rejected decision's own for a `[VD#n]`. `evidence` is empty and `round` is left out: one more kind of record with no round.
- **An answered `[SR#n]`** takes as `evidence` the findings of its `rests_on`, and as `round` that of the record or question it names, else none.
- **What follows from it.** A rejected `[VD#n]` is `reopened`, never superseded. A corrected requirement closes, as `customer-amended`, those of its open requirement defects that the operator confirms the text answers. A dropped one takes the value today's rule gives a withdrawal: `rejected: [DEF#n]` where it had an open requirement defect, which is then `withdrawn`, and `rejected: <SLICE-KEY>/[CD#n]` where it had none.
- **A missing requirement** is put on an array of three: freeze it, *Record it for a human*, or reject it. *Ask the customer* is left out, since the customer has said it.
- **`cannot-say`** on an assumption chooses nothing and takes *Ask the customer*. The answer that freezes a record open for want of its reason is offered on a `[C]` alone, since nothing asks for the others again.

### What a later run finds

The pass's `- **Frozen:**` line names the target beside the record, as it names a question's round and position today. Later runs read that line:

- **A re-run over the same review, or a run that takes over a stopped one,** skips a target the line names already. A `missing` row cannot always be found by its place, since a prose review is drafted afresh on each run. There the operator is shown each record an earlier pass over this review froze for a missing row, and says whether this row is one of them.
- **A later review's row on the same target** is compared with the latest record frozen for it, as a later answer to a question is today: the same again freezes nothing, a different one replaces it.
- **Once such a record stands on a `[VD#n]` and the team has taken that decision again, a later review's row on it is returned whatever it says.** One that now agrees with the package is frozen `as the package states` and replaces the earlier record. Without this a rejection outlives the position it rejected. On a requirement a later `confirmed` leaves a correction or a drop standing, since the package it answers ships the register; only words that the requirement holds after all take it back (the maintainer's answer of 2026-12-24, 12:21, below the questions).

### Joined answers

The reader returns one decision for each target, from whichever section, with every row that gives it. A row on nothing the package asks (it stands under a requirement, a position or no record) that gives, as its own content, the review's answer to something the package does ask, the one row citing the other, is quoted beside that answer and is no decision of its own. What it says of the record it stands under still counts: a requirement it drops or corrects, a position it rejects. A row on a question, an assumption or an escalated `[SR#n]` is always a decision on that, whatever else it cites. Where a joined row also says something the answer does not hold, it is a decision on its own record, shown with the answer beside it. (2026-12-24: these four sentences say what the plan and the review of its Task 6 read into this paragraph.) The reader returns every kind the review left unanswered: each `[C]` put to the customer, each open `[AS#n]`, each escalated `[SR#n]`. Packages already sent keep working, since sections 7 and 8 are both read.

## A3. Rule 2: verdict and blocker

A blocker is a row of section 10, which the reader returns in a field of its own. A section 10 that says none, and then lists what does not stop the work, returns none. The run prints the row's own words on what would clear it and who clears it. Section 11, the readiness statement, triggers nothing: the customer is asked to say there both what may start and what may not, so the sentence of an ordinary approval also names something not cleared. It is printed beside the offer.

## A4. Rule 2: flags

- **On a code defect (batch 2).** `/brd-reconcile` Phase 12 writes one `- **Hit:**` line for a customer's row against a `[CDF#n]`, in the form `code-defect-log-format.md` §7 has. `/brd-interview` and `/brd-package` read it as they stand.
- **On a finding (batch 4).** The line names the finding where one of its kind names a code defect today. Every other hit in a grounding file keeps naming none, so no line an earlier run wrote becomes a flag.
- **Once for a review (batch 2 on).** A re-run over the same review writes none where an earlier pass holds it.
- **The round** shows the customer's words beside the finding as it now stands, or the one that replaced it, and asks: it stands, and why; or decide again what rests on it. The second reopens each decided record whose `evidence` names either. That is a third cause for reopening a decision, beside a new finding and a customer decision, and the format says so. The reopened decision names the challenge by the finding and the review's date in words, never by the review's file name.
- `/prd-ground` first is the order the offer names, and no gate. The challenge is never handed to the verifier, which is blind by design.

## A5. Texts to change

Each sentence listed is rewritten in the batch that makes it false, and counted before and after.

| File | Change | Batch |
|---|---|---|
| `commands/create-prd.md`, its page | Phase 2's third input; "exactly two files" in every place; the trade-off's route | 1 |
| `agents/prd-reviewer.md` | the rows and the register as inputs; the new test | 1 |
| `workflows-core`: `prd-format`, `pre-lint`, `lineage-kinds.json` and its self-test, `document-lineage` §4's row for a PRD | the line, and that it is no part of a requirement's text; the check; the ignored line | 1 |
| `agents/customer-review-reader.md` | targets, joined rows, every unanswered kind, the blockers' field | 2 |
| `references/customer-review-schema.md`, whose text is rendered into the customer's prompt | an assumption is answered in section 8; the sentence that a withdrawal "drops nothing until they act on it" | 2 |
| `commands/brd-reconcile.md`, its page | Phases 3 and 4 (targets, the live record), 5 (the field table, the array for a missing row), 6 (the challenge paragraph, the section 12 list, the refusals), 8, 9 (missing, withdrawn), 12 (the hit line), 14 (triggers and arrays); "never frozen" for an answer matching no question; the fifth property of *How no inferred decision becomes a `[CD#n]`* | 2 |
| `references/decision-register-format.md` §1, §2, §4 | the option pair, the records with no round, the reason exception; the third cause in batch 4 | 2, 4 |
| `commands/create-prd.md:778`, `commands/brd-package.md:448` | "freezes a `[CD#n]` only from"; "two record shapes" | 2 |
| `workflows-core`: `escalation-rules` (the arrays it names), `next-phase-offer` (the BRD lane) | the new array, the triggers | 2 |
| `commands/update-prd.md`, its page; `commands/create-prd.md` Phase 5 (the capture); `workflows-core`: `document-lineage`, `prd-format` (the `upstreams:` comment) | rule 1, the inventory in the record, the register's stamp | 3 |
| `references/code-defect-log-format.md` §6, §7; `commands/brd-interview.md`; `commands/brd-package.md`; `commands/brd-reconcile.md` Phase 12; `commands/create-prd.md:732` ("admits exactly two") | the flag on a finding, the third cause | 4 |
| `docs/brd-workflow.md`; `.claude/rules/product-workflows.md`, `brd-route.md`; the coupling bullet | the same statements; `/create-prd` against an older `workflows-core` marks every story changed | each |

Each batch has its live test in `docs/superpowers/to-test-on-real-project.md`.
