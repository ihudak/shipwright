# Items a resume pointer carries, and what speaks for it that they are done

**Why.** Each run carries on what earlier runs left open, of every Epic and lane of its PRD, and drops only what it can show to be settled. In a real folder hardly anything ever was, and the list grew with each run.

**What stood in the way**

- A branch waits for its merge. After the merge it is deleted, here and on origin, so no ref is left to ask.
- An item asks for a command. The command has been run since, by another session, and nobody looks. The pointers themselves say so, in their *Last completed* lines.
- Until 1.194.0 a run copied the items by hand and reworded them, so one request came to stand there many times.

## Approaches

1. **The script drops what it can prove.** It could only do so for an item that is nothing but a request. On a real list not one was: each gives a reason too, and the reason can hold a repository, a defect or a decision.
2. **Every run is shown every item that has a proof.** Built, and taken back after its review. A proof of the command is no proof of the rest of the text; a reviewer who followed the text dropped items that were still open. And an old list would cost each run much reading.
3. **The proof stands beside the items a run judges anyway.** Chosen. It costs nothing more to read than a line for each.
4. **An agent goes through the whole list, once.** It fits what is left of units nobody comes back to (POINTER-GROWS in `to-fix.md`). It is no part of this.

## Decisions

1. A run judges its own unit's items, and one of any unit that names branches, each of them merged, and no command. Its own come first.
2. For a command the evidence is the *Last completed* line as that run wrote it, so that its words can be held against the item's. It counts with the same unit and flags, later than the item's own waiting time, where it says `command complete` and nothing else, and its time has an offset.
3. For a branch it is a merge commit the default branch itself took, later than the item was written down, followed back over the pointers' *Read* lines, and later than any pointer that names the branch as the place of its artifact. A branch's name comes from those merges and is looked for in the text, never read out of it.
4. Where several pointers carry a request, it waits since the latest time they bring: what is asked for again is not settled by a run from before that.
5. Whatever cannot be told is not shown, and the item stays.

## Done when

- The cases that must show nothing hold in the self-test: `tn_proofs`.
- On a real list each run named is borne out by the history of the document that command writes.
