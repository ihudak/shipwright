# What the question budget left open: wrong closures, an unreadable list, and questions with no way out

**Status:** approved by the maintainer, 2026-12-28.

**Why.** The question budget (`workflows-core` 1.105.0, `product-workflows` 3.92.0) made the BRD route ask far fewer questions. Its replays named what it did not reach (`docs/superpowers/verification/2026-11-question-budget.md`, *Follow-up owed*). Two of those points undo its purpose: an answer can close a question it does not settle, and the list that should catch that ran to about 190 lines under one *All correct*. A person who confirms such a list confirms nothing.

**Goals.** A question is closed only where the answer given settles it. What a person is asked to check fits on a screen. A question that changes nothing is not asked, one asked twice is asked once, and one put to the wrong side can be handed over. Nothing is closed or dropped without being named.

**Not in it.** The budget, the strategic sittings, their stop rule and the customer's block stay as they are. No question is generated differently.

## 1. A strategic answer closes only what it settles

**Today.** Choosing an option closes every question the strategic question covers, on the planner's word, given before the answer, that each option decides them all. In the replay most wrong closures came from there.

**Approaches**

1. **The planner checks harder.** It checks this already, and it is the station that made the mistake.
2. **The run asks the person to confirm each covered question.** That is the detailed walk again.
3. **`answer-applier` reads the covered questions too, with the answer in hand.** Chosen. It runs after each answer as it is, so no dispatch is added, and it is not the agent that grouped them.

**Decisions**

1. Coverage orders and groups questions, and closes none. After the answer, the covered questions stand first among the applier's candidates, marked `covered`; it gives each the verdict it gives any other.
2. What it finds `determined` is recorded as applied, with an answer worded for that question. What it narrows or leaves stays open and is asked in detail.
3. Where the applier fails twice, nothing is closed. Today the coverage would be.
4. The strategic question says `Its answer may settle up to <m> questions`, and that the rest are asked one by one.

The customer's side works this way already: `/brd-reconcile` freezes a strategic answer for its own question alone, and the customer's agent closes another only where the answer plainly decides it.

**Cost.** A strategic sitting closes fewer questions, so more are asked in detail: on a large slice expect a sitting or two more.

## 2. The end-of-sitting list is short enough to check

**Decisions**

1. The applier and the planner write beside each closure, merge and drop its **doubt**: what a reader could fairly object to, in one line, or that there is nothing. The registry keeps it.
2. The list opens with **To check**: each closure with a doubt, with its question, the derived answer and the doubt. At most 25 stand on one screen; more of them take a further screen each, and none is passed over.
3. Below, each drop without a doubt stands with its reason, the first 25 of them, and **the rest** takes one line for each decision: what was decided, and how many questions it closed. The merges and the rows of the table are counted.
4. The full list is written to a file, and the line names its path, so that anybody can open it. The round record holds every closure as before.
5. Where *To check* holds anything, neither option is marked as recommended, and a person answers it also where recommended answers are taken automatically. Where all is sure, *All correct* stays marked.
6. A question, or a whole decision's group, can be named to reopen, as today.

**Refused:** leaving each closure with a doubt open. It is a question more for each, where a glance at a line is enough.

## 3. Intake drops a question that changes nothing

**Today.** The planner has no drop at intake, and only a candidate recommended with high confidence goes into the table. So a candidate the reader itself recommends to leave alone costs a question of its own.

**Decisions**

1. The planner may drop a candidate at intake, with a reason, where either answer leaves the same thing to build and the same thing to ask the customer: its readings come to one behaviour, another row answers it, or it says only that the product or its documentation works differently today, which is what the customer wants changed.
2. It drops no `conflict` between two rows that each ask for something, and none whose answer it had to supply itself. A `conflict` with a row that only tells how something works today is dropped: the trial kept three such questions, which ask the customer whether they want the change they ask for. *(Added after the approval, with that trial as its reason.)* One the operator asked to look at, and one that something on file already bears on, is asked all the same.
3. The list at the end of the first sitting shows them, first those with a doubt, and each can be brought back and is then asked singly. The final report names each with its reason. No prompt is added.
4. A dropped candidate is not logged as a defect. A later intake of the same document finds it again and judges it again.

## 4. A customer question on file twice is asked once

**Today.** A merge is refused where either question has an entry in `customer-questions.md`, since that entry would reach the customer all the same.

**Decisions**

1. A new question that asks what an entry on file asks is merged into that entry, which takes over its rows and its defect lines.
2. Of two entries on file, one is kept, and the other takes the state *merged into* it, beneath its entry as in its round record. Such an entry is no longer held, and no package shows it. The state exists, and `/brd-reconcile` reads it already; what was missing is that it stood in the round record alone.
3. The customer's one answer settles both.
4. A question a package has already carried stays as it is, on either side. So does one that something on file needs held: a deferral that waits on it, or a strategic question that covers it.

## 5. A question that is really the customer's can be handed over

**Decisions**

1. The question put to the team gets a fourth option, *Ask the customer instead (you'll be prompted for why it is theirs)*.
2. The run records the reason, as the state *re-tagged — [C]* the record's form has already, and words the question for the customer. It is not decided by the team, and no later answer re-tags it in this run.
3. A strategic question has no room for the option. Its text says that typing it does the same for the questions it covers.
4. It is not offered where the question puts one of the team's own decisions again, or answers something the customer left to the team.

## 6. A finding on a picture that is gone is retired

**Today.** `/prd-ground` ties an old design finding to a frame set by the pictures the set's index names. A finding that rests on a removed picture alone is tied to none, so no run retires it, and the interview goes on reading it.

**Decision.** A finding names its pictures by file name alone, so which set they stood in cannot be read. Where no index names any of them and no folder of `design/` holds a file of the name, the finding is retired, with a note that says so. The rule runs only where every set on disk was ground, or none is left, since a set that was skipped may hold the picture. `/brd-interview` needs no change: a retired finding it cannot place already has its decision put again.

## Documentation

The pages of `/brd-interview`, `/brd-intake`, `/brd-package`, `/brd-reconcile`, `/prd-ground` and `/frames`, *Your first BRD-route run* and the glossary say what a person now sees. `/frames`' page loses the exception it names since 1.197.4. Both changelogs, the coupling bullet and the live checks are part of the change, and the points it settles are marked so in the verification record.

## How it is checked

1. `question-registry.py`'s self-test covers the new list, the 25 to a screen, and what becomes of a doubt.
2. A made-up slice with about 60 questions whose right closures are written down first. The planner and the applier are run on it as they are and as changed. **It passes where no wrong closure is made that the *To check* list does not show, and where fewer are made than today.**
3. The same for intake, on about 40 candidates of which a known part changes nothing: no candidate that matters is dropped without a doubt beside it.
4. The gates, and a review of the whole change by an agent that did not write it.

**What the trial gave, 2026-12-28.** An agent that knew nothing of the change wrote the project and its right answers; the agents under test never saw those.

| | Before | After |
|---|---|---|
| Questions closed by six strategic answers | 52 | 36 |
| Closed wrongly | 16 | 0 |
| Settled, and left open | 0 | 0 |
| Intake candidates that change nothing, still asked about (of 14) | 14 | 1 |
| Intake candidates that matter, dropped (of 26) | 0 | 0 |
| Prompts at intake | 29 | 18 |

The intake figures of *After* are those of two runs, which agreed; the one candidate still asked about is a contradiction between two rows that a third one settles, which decision 3.2 keeps. The project is one small text, and the doubts were nine, each on a closure that was right.

**What the review gave.** Fourteen faults a run could meet, most of them where a run is stopped part-way or two rounds are open, and the sentences the change had made untrue. All were confirmed against the text and mended.

## Order

One branch and one release of both plugins, since the applier's answer and the command that reads it change together. Built in this order, each part reviewed before the next: 1 and 2, then 3, 6, 5, and 4 last, which reaches the most files.
