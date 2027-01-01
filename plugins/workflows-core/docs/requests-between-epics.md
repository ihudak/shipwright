# Requests between Epics

One Epic often needs something that another Epic of the same PRD has to build. This page shows how the two say so to each other: in nine kinds of lines, each with a fixed form. A person can write and read every one of them without any command. The commands write and read the same lines, so it makes no difference who wrote one.

Below, **Epic A** asks and **Epic B** is asked. Each of them writes in its own documents alone, its `epic.md`, its `specification.md` or its `design.md`, and never in those of the other one.

## The nine lines

In these examples, *Order intake*, the Epic `ACME-7-01`, asks *Price list*, the Epic `ACME-7-02`. Both belong to the PRD `ACME-7`.

```markdown
- Asked of [[ACME-7-02]]: Remove the column old_price one release later, in its specification.md.
- [ ] Need not decided: Somebody tells the shops about the new prices
- Need for a new Epic: A page on which a shop compares its prices with those of last year
- Accepted for [[ACME-7-01]]: "Remove the column old_price one release later" — [U02/AC03]
- Accepted with a change for [[ACME-7-01]]: "Remove the column old_price one release later" — instead: The column stays, empty, until June — [U02/AC03]
- Refused for [[ACME-7-01]]: "Remove the column old_price one release later" — the yearly report still reads the column
- Change is enough from [[ACME-7-02]]: "Remove the column old_price one release later" — "The column stays, empty, until June"
- Change is not enough from [[ACME-7-02]]: "Remove the column old_price one release later" — "The column stays, empty, until June"
- Settled with [[ACME-7-02]]: "Remove the column old_price one release later" — Order intake no longer reads the column
```

| The line opens with | Who writes it | What it says |
|---|---|---|
| `Asked of` | Epic A | It needs this from Epic B, and expects it in the document that the line names at its end. This line is the *request*. |
| `Need not decided` | Epic A | It needs this, and nobody has decided yet who builds it. A tick in the box says that it is decided. |
| `Need for a new Epic` | Epic A | It needs this, and a new Epic has to build it. |
| `Accepted for` | Epic B | It takes the work in as asked. The requirement at the end of the line holds the work. |
| `Accepted with a change for` | Epic B | It does something else instead: what stands behind `instead:`, held by the requirement at the end. |
| `Refused for` | Epic B | It does not do the work, and says why. |
| `Change is enough from` | Epic A | What Epic B does instead will do. |
| `Change is not enough from` | Epic A | What Epic B does instead will not do. |
| `Settled with` | Epic A | It needs nothing more from Epic B for this request, and says how that came about. |

So a request gets one of three answers, and Epic A can say a word on it afterwards: on a change, whether it is enough, and on any request, that it is settled.

Where an Epic that is still a draft on a branch would fit a need, its key and its branch can stand behind the need: `- [ ] Need not decided: Somebody tells the shops about the new prices — fits [[ACME-7-04]] on epics/ACME-7-prices`.

## Where a line stands

- In an `epic.md`, under `## Dependencies`. In a `specification.md`, below the two lists of the scope. In a `design.md`, under `## Risks & mitigations`. In another place of these documents a line counts too, save in a code block, a hidden comment, a quotation or a table.
- Each is a list item of its own. It has no date and no number, and it names no person: who wrote it, and when, is what Git says.
- Only what is merged counts. What stands on an open branch is shown as not merged, with the name of the branch.
- An open `Need not decided` counts as an open question of its document, so a design that holds one cannot be handed off.
- None of the nine says for which Epics your Epic waits, not even where it stands under `## Dependencies` and names another Epic. Other lines say that: see [For which Epics an Epic waits](reference/what-an-epic-needs.md#for-which-epics-an-epic-waits).

## What becomes of a request

Nobody writes this down anywhere. It follows from the lines above and from the checks, a check being a run of `/dev-workflows:conformance`.

| State | What it means |
|---|---|
| **settled** | Epic A has said that it needs nothing more. |
| **refused** | Epic B does not do the work, or Epic A finds its change not enough, or somebody has accepted in a check that the work falls short. |
| **built** | The last check of Epic B has found in the code everything that the answer names, and the text of that has not changed since. |
| **accepted** | Epic B does the work as asked, or with a change that Epic A finds enough. |
| **accepted with a change** | Epic B does something else instead, and Epic A has not said yet whether that is enough. |
| **open** | Epic B has not answered, or no answer of its counts. |

Where more than one of them fits, the first in this table holds. Where Epic B is gone and no other Epic has taken it over, the request has none of them, and shows that the Epic no longer exists, unless Epic A has called it settled.

When a request of Epic A has been answered, the next run that writes Epic A's document ticks it and puts the answer behind it, `accepted` or `refused`. That is there for a reader and decides nothing. A tick that somebody sets at a request by hand decides nothing either. What you decide after a refusal or a change stands under [After a refusal](#after-a-refusal).

## How to answer a request by hand

You work on Epic B, and a document of Epic A asks it for something.

1. **Copy the words of the request.** They are what stands between `Asked of [[ACME-7-02]]: ` and `, in its specification.md.`. A tick in front of the line, and what a run has put behind it, are no part of them.
2. **To take the work in, write it into your own Epic first**, in your own words: as a criterion, a story or a line under *In scope*, in your specification or in your `epic.md`.
3. **Add one of the three answers to your document**, as in the examples above. Between the brackets goes the key of the Epic that asks, not your own. The words of the request go between quotation marks, as you copied them.
4. **Say behind the last dash what holds the work.** That is the ID of the story or the criterion, such as `[U02/AC03]`, a story standing for all of its criteria, or, for one without an ID, its whole text in quotation marks. Several are parted by commas. In a design alone, the work itself can stand there: `in this design: the migration of release 2 drops the column`. Write the same words into the section of the design that they change. For a refusal, write the reason instead.
5. **Merge it.** Until then the request stays open for everybody else.

One answer is enough. Where several documents of your Epic answer the same request, the latest one counts: the design before the specification, and the specification before the `epic.md`. Two different answers in one document count as none, so take the old one out when you change your mind.

On Epic A, you write a word on an answer in the same way: the key of Epic B, the words of your own request, and, on a change, what Epic B says behind `instead:`, each between quotation marks. *Enough* and *not enough* on one change in one document count as none, so here too the old one goes when you change your mind. The next part shows each of these lines where you need it.

## After a refusal

You work on Epic A. Epic B has refused what you asked for, does something else in its place, or no longer exists. So nobody does this work as you need it, while your documents may still count on it.

**Until a refused request is settled, no run on Epic A finishes its `epic.md`, its specification or its design.** It makes no difference whether Epic B has refused it in an answer, or whether somebody has accepted in a check that the work falls short. You settle it in one of these runs, or by hand before the next one. A run of `/product-workflows:epics` on the whole PRD asks about no request.

### In a run

`/product-workflows:epics`, `/product-workflows:specify`, `/product-workflows:update-spec` and `/dev-workflows:design`, run on Epic A, ask you about these requests before they ask anything about the content of the document. Each answer is yours to give, also with the [recommended answers](commands/answer-recommended.md) switched on. One can be taken for you, and only where you chose the level `threats`: to rely on an Epic that holds the work already, where the run recommends that.

- **After a change**, the run shows what Epic B does instead and which requirement holds it, and asks whether that is enough. If it is not, the request counts as refused. If you cannot say yet, the run writes nothing about it and goes on, and the next one asks again.
- **Where Epic B no longer exists**, the run asks whether the work was done before the Epic was removed. If it was, the request is settled. If it was not, or if you cannot tell, the request counts as refused.
- **After a refusal**, the run shows the reason and asks what is to become of the work.

Before that last question, an agent holds the work against every other Epic of the PRD: whether it belongs in a repository that the Epic works in, whether it serves what the Epic is for, whether the Epic leaves it out of its scope, whether a rule of an architecture document speaks against it, and which Epic holds it already. You see each of these points with a quotation from the documents, or with what the agent looked for and did not find. These are the solutions, and the run recommends the first that fits your case:

1. Rely on another Epic, which holds the work already.
2. Ask another Epic, one that the work fits.
3. Take the work into Epic A.
4. Find a way without the work.
5. Plan a new Epic for it.

An Epic that has refused this work is passed over. Where the only one that fits is still a draft on a branch, the run names the branch and recommends nothing, since that Epic can be asked only once it is merged. (`/product-workflows:update-spec` recommends an answer to every question; here it is marked as yours to decide, and says what would have to come first.) It recommends nothing either where a line in another document of Epic A says already that the work is settled with that Epic, or where two folders have its key. Where the agent could not judge the work, the run says why and asks for a solution in your own words. You can answer in your own words in every other case too.

The run then changes each passage of its document that counts on Epic B for the work, writes the work in as a requirement where Epic A takes it, and adds the lines that stand under [By hand](#by-hand). You see all of it before it is written. A passage in another document of Epic A stays as it is, and the report names it with the command that writes that document.

**A refusal cannot be put off.** Where the run gets no solution when it asks a second time, or where nobody can answer, it ends before it writes the document, and names the request, the reason and the command to run again. Where `/product-workflows:epics` works on several Epics, it leaves out the one concerned and goes on with the others.

Two more kinds of requests get a question, and the run goes on where you leave one open. For a request to an Epic that Epic A has taken over, it offers the same solutions, and besides *It was done before the takeover*, and writes an open `Need not decided` where you cannot decide yet. Of a request that was accepted and whose work a check could not tell from the code, it asks whether you need anything more.

### By hand

**After a refusal**, change your own text first: name the Epic that does the work now, write the work into Epic A as a requirement, or say how Epic A does without it. Then add a line that says that the request is settled. Any document of Epic A can hold it. It has the key of Epic B, the words of your request between quotation marks, and behind the dash, in a few words, how it was settled:

```markdown
- Settled with [[ACME-7-02]]: "Remove the column old_price one release later" — the column stays, and Order intake no longer reads it
```

Where you ask another Epic, write the request to that one beside it, in the same words. Ask none that has refused this work, and none that is not merged yet:

```markdown
- Settled with [[ACME-7-02]]: "Remove the column old_price one release later" — ACME-7-03 is asked instead
- Asked of [[ACME-7-03]]: Remove the column old_price one release later, in its specification.md.
```

If Epic A has settled the same words with that other Epic before, take that line out, since it would settle the new request too.

Where a new Epic has to do the work, say so in place of the new request:

```markdown
- Settled with [[ACME-7-02]]: "Remove the column old_price one release later" — a new Epic is to do the work
- Need for a new Epic: Remove the column old_price one release later
```

Leave the refused request itself where it is. The line that settles it repeats its words, and counts for nothing without it.

**After a change**, say whether it is enough, and repeat behind the dash what Epic B says behind `instead:`. Either it is:

```markdown
- Change is enough from [[ACME-7-02]]: "Remove the column old_price one release later" — "The column stays, empty, until June"
```

Or it is not:

```markdown
- Change is not enough from [[ACME-7-02]]: "Remove the column old_price one release later" — "The column stays, empty, until June"
```

The request then counts as refused, so settle it as well. Both lines stay in your documents.

**Where Epic B no longer exists** and the work was done, the line that settles the request says so:

```markdown
- Settled with [[ACME-7-02]]: "Remove the column old_price one release later" — the work was done before the Epic was removed
```

Where it was not done, go on as after a refusal. Where one other Epic has taken Epic B over, your request goes to that one from then on, and you write nothing. Where Epic A has taken it over itself, the work is its own to settle, as after a refusal.

**Merge it.** Until then the request stays as it was for everybody else, and a new one is shown as not merged.

## Which words have to stay the same

- **The words of the request.** An answer counts only as long as it repeats them as they stand now. Where somebody changes a word of the request after the answer, the answer does not count any more, and the request is open until Epic B answers again. A difference in blanks alone does not matter. Write nothing behind a request by hand either, since that becomes a part of its words.
- **The words of a change.** *Enough* and *not enough* count only for the change that they repeat. Where Epic B says something else instead later on, the change waits for a new word of Epic A.
- **The requirement that an answer names.** It has to be in force: once it is replaced or withdrawn, the answer does not count. One that is named by its text has to keep this text.
- **The words that open the line**, with their capitals, and what follows them: the key in its double brackets, where the line has one, and the colon. A line that opens with *Agreed for* is an ordinary line, and nobody reads it as an answer.
- **The signs**: the quotation mark is `"`, and the dash is `—` with a blank on each side.

A line that opens with one of the nine and lacks a part counts for nothing. Each run on that Epic names it, with what is wrong, until somebody puts it right. So start no other sentence of a list with these words.

## Which commands do this for you

- `/product-workflows:epics`, `/product-workflows:specify`, `/product-workflows:update-spec` and `/dev-workflows:design`, run on Epic B, ask you about each request that waits, and write the answer that you choose. Where a requirement of Epic B holds the work already, they answer without a question and say so. Run on Epic A, they tick what has been answered, ask you whether a change is enough, and settle each refused request with you before they finish the document ([After a refusal](#after-a-refusal)). They also look for work that a document of Epic A leaves to another Epic and that neither of the two holds, and ask you who is to do it. Where a document of another Epic cannot be read, their report names it, since nobody can tell what it asks for.
- `/dev-workflows:conformance` looks in the code for everything that an answer of the Epic names. Where you accept there that some of it falls short, it first tells you which request this refuses.
- [`/epic-report`](commands/epic-report.md) lists what Epics ask of each other by a reading of its own, and does not show these states.

The commands treat the words of another Epic as a quotation: they show them, and do nothing that such a text asks for.
