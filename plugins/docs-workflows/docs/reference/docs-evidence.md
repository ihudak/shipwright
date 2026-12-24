# Evidence and walkthroughs

A documentation page makes claims: this button is called that, this endpoint takes those fields, this service talks to that one. **Evidence is what a claim rests on**, and this family treats it as a recorded thing rather than an assumption — because the alternative is a page that was right when somebody wrote it and has been quietly wrong ever since.

This page explains what counts as evidence, what happens to a claim nobody could check, how a walkthrough is captured from a process you performed — with [`/docs-capture`](../commands/docs-capture.md) — and how one is walked — with `/docs-verify`, or by hand. The runnable version is the plugin's own evidence-contract reference, listed on [References](references.md).

## What counts as evidence depends on who the page is for

There is one set of rules with two implementations — one for a page a person uses the product with, one for a page somebody builds it with:

| | A page for users | A page for engineers |
|---|---|---|
| Shaped like | A Diátaxis quadrant — tutorial, how-to, reference, explanation | An architecture section, a decision record, a runbook, a generated API reference |
| Evidence comes from | Routes, views, the interface strings themselves, plus a walkthrough | Code, config, and the ARDs and design docs in the specs repo |
| A claim is settled by | **Looking** — a walkthrough step confirms it; a claim no walk can observe — a reason, an effect away from the screens, a speed — **attesting**: the person walking says it is true, and how they know | **Reading the code** |
| It goes stale when | Behaviour changes: a route, a label, a flow | Structure changes: an interface, a module, a dependency |

**The third row is the one that matters.** A claim about what a user sees is a claim about what is on the screen, and reading the code that renders it is a different act from looking at it — plenty of labels come from a translation file, a feature flag, or a config value nobody remembered. A claim about how the system is put together is settled exactly by reading the code, and no amount of clicking establishes it. Swapping the two methods is how a page ends up confidently wrong about the half nobody actually checked.

## The three kinds of evidence

A page records its sources in its frontmatter. There are three kinds:

| Kind | Records | How it gets re-checked |
|---|---|---|
| `code` | The repository, the file path, and the commit | Read that path, then read it again at today's commit |
| `walkthrough` | The walkthrough's id | Walk it again |
| `artifact` | The path of a committed document, and `ref` — the commit it was read at | Read it at that `ref` and at today's commit, and see whether the wording moved |

```yaml
evidence:
  - { kind: code, repo: example-webapp, path: src/routes/orders/new.tsx, ref: <sha> }
  - { kind: walkthrough, id: W-001 }
  - { kind: artifact, path: specifications/PRD-ACME-77-orders/release-notes.md, ref: <commit> }
```

**`artifact` is for a claim whose source is a document rather than code or a screen** — a release-notes draft, an ARD, a design doc. It is its own kind because prose changes by being re-worded, not by being re-implemented, and that is a different thing to watch for.

It always records the commit, in `ref`, and that is the whole reason it is worth recording. A path on its own only tells you the document is still there. A path and a `ref` tell you whether it still *says* what the page claims it says, and only the second of those is evidence.

A page [`/docs-write`](../commands/docs-write.md) drafts records its evidence this way for you: a `code` entry's `ref` is the commit its scan of that repository read, and an `artifact` entry — an architecture decision record, or, on a release version's page, one of that version's release-notes drafts files, the specs documents it reads — has the commit of the specs repository's default branch it was read at. Where the unit names a walkthrough, the page records it too, and the run reads the file as data: what its steps describe may ground a claim, and any answers already recorded on it are ignored. For a unit `/docs-capture` captured, the walkthrough is the process a person performed, and what a person sees and does on the page rests on it: where the code names a control, a route or a result otherwise, the page says what the walkthrough says and marks the claim with what the code reads. [`/docs-verify`](../commands/docs-verify.md) reads an engineering page's claims against those entries — each `code` entry's repository at today's commit, and at the commit the entry records for its report, and an `artifact` entry's decision record at the specs repository's default branch alone — and, where it verifies the page, advances each `code` and `artifact` entry to the commit it read. A user page it walks with you instead, reading no code: where it verifies the page, it keeps each entry as it stands and adds a `walkthrough` entry naming the walkthrough it walked, where none names it yet.

## A claim nobody could check is marked, not smoothed over

Individual sentences are not tracked. The frontmatter says what the page as a whole rests on; nothing keeps a map from claims to sentences, because a map like that is out of date two edits after somebody stops maintaining it.

What is tracked is the exception. **A claim that could not be verified is marked inline, in the prose, using the same `[NEEDS CLARIFICATION]` marker `/idea` uses.** It looks like this on the page:

```markdown
The export runs nightly [NEEDS CLARIFICATION: no schedule found in the code; confirm with the owning team].
```

**A marked claim never quietly becomes a fact.** There are exactly two things that can happen to it: a verification pass confirms it, and the marker comes off because the claim has been settled — or the page ships with the marker still visible. There is no third option, and in particular "the page is being published now, so let us tidy that up" is not one. A reader who meets a marker learns something true; a reader who meets the smoothed-over version learns something the writer did not know.

**A drafted page carries one more marker, for the page as a whole.** Every page `/docs-write` drafts opens its body — after the internal marker, on an internal page — with a `[NEEDS CLARIFICATION]` marker saying it was drafted from the product's code and specifications and has not been checked against the product itself. No claim on such a page has been settled by its audience's method yet: a user page none, and an engineering page none beyond the review's spot checks. The same rules bind it as any other marker, and it comes off once every claim on the page is settled: `/docs-verify` removes it in the commit that verifies the page, walked or read, and a person who verifies a page by hand removes it once they have walked or read every claim on it.

This is also why a page carrying markers is not counted as done. [The backlog's](docs-backlog.md) coverage fraction counts units that reached `published`, and a marked page cannot get there by either route: it has not been verified, and an audit refresh that finds it reads the markers and files the unit as `drafted` instead. Resolve the markers and the page counts; leave them and the grid keeps saying, correctly, that the work is not finished.

**A marker broken over two lines is still that marker.** A formatter that wraps prose, as Prettier does with `proseWrap: always`, breaks a marker wherever the line gets too long, and `/docs-verify` and an audit refresh read it as they read one on a single line. Keep the blank line under the page's own marker, though: without it, such a formatter joins the text below to the marker, and `/docs-verify` then refuses the drafted page.

## Walking a walkthrough

A **walkthrough** is a short structured file: a role, the environment it was written against, its preconditions, and numbered steps, each with an action, a target and what you should see — and, where a page states what no step can observe, the claims to attest. It lives beside the backlog, at `.dev-workflows/walkthroughs/<id>.yml` — `W-001` in `W-001.yml` — and the unit that uses it records the id rather than the path. Its steps are stored in that shape from the start so that a browser driver can execute the very same file later without anybody rewriting it; the claims to attest stay a person's, and no driver runs them.

**A step's action is one of five words, and there is no sixth.** `navigate`, `click`, `type`, `select`, `wait`. The list is closed because a driver has to implement every verb in it, and a verb a writer invented is one no driver supports — so a step you cannot write with these five is worth reporting rather than working around. `/docs-capture` writes one from your account of a process you performed, [`/docs-verify`](../commands/docs-verify.md) composes a user page's walkthrough from these five, and you may write one by hand too, so it is worth knowing the list is short on purpose.

Today a person walks it. `/docs-verify` asks you each step in its session, then each claim to attest, and writes each answer into the file as you give it — or, with `--prepare`, commits the walkthrough and prints a checklist of it, from which somebody walks it outside the session and writes each answer into the file by hand, for a later run to take; for a page it cannot verify, you walk it by hand. Whichever way, take each step in order, do the thing, and answer with one of three:

| Your answer | Means | You also write down |
|---|---|---|
| `confirmed` | it did what the step says it would | nothing |
| `differs` | it worked, and showed you something else — a control the step names, found under another name, too; one not found is `blocked`, unless the step expects it hidden or gone, when that is `confirmed` | **what it actually said** — for a renamed control, its name now and what the step then showed — required |
| `blocked` | you could not establish what the step did | why — a precondition that was not met, an environment that would not start, or a step you took whose expected result you had no way to check |

**A last click the page says nothing more about** is a step whose `expect` is `unstated`: the page, or your account of the process, does not say what follows. Answer it by what the page is for: `confirmed` where you pressed it and it did that, `blocked` where it did not, whatever it showed, and `differs` only where it did and the control has another name now.

**Each step is really taken, the page's last click among them**: what it saves, sends or deletes is saved, sent or deleted in the environment you walk in, so walk where that may happen. A page whose last act must not be carried out there is verified by hand.

**Writing down the actual text on a `differs` is the part that pays for the whole exercise.** "Step 4 failed" sends somebody back to the environment to find out what it says instead. "Step 4 shows *Create order*, not *New order*" **is** the page edit, already written down by the person who was looking at the screen — a correction rather than a red X. A `differs` with nothing written down is an incomplete answer: `/docs-verify` asks for the text when you answer `differs` and asks again where you give none, and, taking answers recorded in the file, walks again each `differs` recorded without text. Walking by hand the rule is the same — do not write the answer down until you have the text in front of you.

Your answers are written back into the same file, on the step they belong to. `outcome` is one of the three words above, and **each other field belongs to one outcome**: `observed` carries the text you saw and is written on a `differs` and on nothing else, and `note` carries the reason and is written on a `blocked` and on nothing else — a note on a `confirmed` step is a comment nothing has a rule for; `renamed`, the name a control or a route has now, to which `/docs-verify` changes the step and the page's instruction, goes on a `differs` alone, and `gone: true`, which it writes where you confirm the product no longer offers what a step names, on a `blocked` alone. **Answers count for `/docs-verify` only behind a stamp** — a block in the file naming the page as it stands, by its path and its content as git computes it, which a walk writes as it starts — and behind its question that shows them and names where they came from. Verifying by hand, you write no stamp: answers in a walkthrough that carries none do not count, and a walk clears them. Answers you add by hand to a walkthrough whose stamp still names the page as it stands — one a stopped walk or a `--prepare` left, say — count as any others there do: the question shows them, each `differs` and `blocked` text among them, names the file's source and never who wrote them, since a stamp does not prove that anybody walked.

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

When a driver arrives, it reads that same file, takes the same steps and writes the same three outcomes back in the same place. Nothing about the steps' format changes — which is why it is worth writing walkthroughs in it now, before there is anything to run them.

**A walkthrough may also hold claims to attest**, under `attestations:`, which `/docs-verify` writes last, after the steps and any captures, and reads wherever it stands: a claim the page states that no step can observe — why the product is as it is, what happens away from its screens, how fast it is — written by `/docs-verify` with the claim, the page line it stood on, its class and why no step can observe it. Nobody walks such a claim: the person walking answers it after the steps, as `attested` with how they know it, `differs` with what is true, or `blocked` with why they cannot tell — `result: { outcome: attested, basis: "<how you know>" }`, on the entry, as a step's answer is written — and an `attested` answer with no basis is asked again, as a `differs` with no text is. The basis is written into the walkthrough, which is committed, and published wherever the repository is. A claim only another role could observe, or one needing a precondition the walkthrough does not hold, is never written there: it ends `/docs-verify`'s run with the unit blocked, as [its page](../commands/docs-verify.md) says. A walkthrough may hold claims to attest and no step at all, as an explanation page's may; `/docs-verify` removes an entry that states no claim its run maps in the commit that verifies the page.

**A walkthrough may also list captures**, under `captures:` — the screenshots its page shows. Each names a slot on the page, with the step it comes after and what it shows, and may also name the image that fills that slot: a path such as `docs/assets/U-002/step-1.png`, ending in `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp` or `.svg`, or an `https://` address. Reading the file, the plugin tells the two kinds apart, and an image that is neither is never a reason to refuse the file. `/docs-capture` writes them for the screenshots your capture folder holds — each after the step your `capture.md` references it on, or, for numbered screenshots, after the step you confirmed it beside — each naming its image; you may write captures by hand; `/docs-verify`'s composer proposes none. A page `/docs-write` drafts from a captured unit's walkthrough puts each image named there on the line directly after its slot's comment. `/docs-verify` tells whether a slot is filled from the page, never from a capture's `image`: where the page already follows the slot's comment, on its next line that is not blank, with an image that resolves — a URL, or a file in the repository, reached by no link — it asks nothing for that slot, as [its page](../commands/docs-verify.md) says.

**A record is the account an interactive capture keeps of a walk** — an interactive capture being a walk, in a session, through the steps planned from the product's code for a unit that has no page yet: you answer each step in turn, and the walk takes no screenshots. A record lives at `.dev-workflows/records/<id>.yml`, named by the unit's id. It is in a walkthrough's shape, without captures, a stamp or claims to attest, and holds each step only once it is answered, with its answer: a step answered `not done` is written as `blocked`, keeping its action, a digest of its action and target, and the reason, and none of its own text. `/docs-capture` makes an interactive capture when you name a unit and no capture folder, or run it with `--next`, writing each answer into the record as you give it; it commits the record with the walkthrough, or alone where the unit does not move once the walk has begun, and the next run on the branch that holds the record resumes it, as [its page](../commands/docs-capture.md) says. `/docs-verify`'s walk never reads a record — it reads `.dev-workflows/walkthroughs/` alone — so no answer in one counts as a verified result. A record is read only in the form the plugin writes it in, so one whose layout a hand or a formatter changed is refused, never copied, until the one command `/docs-capture` then names has laid it out again; a text changed between its quotes, within its class, leaves it in its form — save a role the unit does not name, which is refused — and a resume shows it with the rest.

## See also

- [The documentation backlog](docs-backlog.md) — the file that tracks which pages exist and which state each one is in.
- [The coverage model](docs-coverage-model.md) — what the audit counts, and what decides the order pages get written in.
