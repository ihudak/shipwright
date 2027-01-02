# Escalation rules (shared)

<!-- reference-parts
part core always
part pickers
part stops
part scan
part branch-prefix
part version-line
part review needs=version-line
part blocked
alias core "§0" "A selection carries no text" "When no option is safe to recommend" "no option safe to recommend"
alias stops "Set <VAR>"
alias review "The offer to apply what a review leaves open" "A verdict that is not `BLOCK` spends neither" "A finding left open that needs a decision is recorded in the artifact"
-->

<!-- part: core -->
Canonical `choices:` arrays for escalation decision points, and the rules every question follows: they
bind every command of this plugin and of every plugin that depends on it, whether or not a rule here
names it. Command bodies are authoritative; where `/document` and `/epics` differ for the same
scenario, both variants are listed.

## §0 — Array shape: two to four options, and the free-text option is the harness's

**Every `choices:` array carries between two and four options, and never authors an "Other" option of
its own.** `AskUserQuestion` renders
`minItems: 2, maxItems: 4` and supplies the free-text escape itself — its own schema says *"There
should be no 'Other' option, that will be provided automatically."* A five-option array is not a
long prompt; it is a tool call the harness rejects at validation, so the run cannot present it at
all.

**Two consequences, both of which the rest of `escalation-rules` now depends on:**

1. **The free-text option is unconditional.** No array can decline it. A picker with a closed vocabulary
   handles the answer: *Closed-vocabulary pickers must normalise the free-text answer*.
2. **A fifth option must go somewhere else, not away.** Where an offer has more routes than four,
   `${CLAUDE_PLUGIN_ROOT}/references/next-phase-offer.md`'s *overflow rule* applies: the prose carries
   every route, the array carries the likeliest, and the run says the list is longer than the prompt
   where the dialog shows it, as that *overflow rule*'s step 3 says.

**A selection carries no text.** Choosing an option returns its label and nothing else. An option
that needs text from the operator — a name, a path, a key, a reason, a correction — is labelled
`… (you'll be prompted)` or `… (you'll be prompted for <what>)`, whatever the rest of its wording,
and choosing it is followed at once by one plain-text question asking for that text (one exception:
where *Manual fix notes — the run drafts them* has the run draft the notes, the prompt *Provide
manual fix notes (you'll be prompted)* promises is that section's picker of the draft, whose *Write
my own notes* asks the plain-text question); the run never reads the bare selection as a refusal
or as a promise the operator broke. Its label never words the
text as a promise or an instruction the selection itself would have to carry out (`— name it`,
`I'll say which`, `give the reason`, `(enter the path)`). A free-text answer in the harness's own field that already carries
the text is taken as given, and nothing is asked again. A question whose whole answer is text with
no default — a name, a URL, a reason — and no other way on is asked in plain text: never as a picker
built for it, and never with an "I'll provide it" option. **An array whose other option is a real
alternative is not built for the text, and stays** — a *Cancel* that ends the run the way the prose
after the array states, a *Skip*, a way on without the text: its text option carries the marker
above and is followed by the plain-text question, and the prose after the array — or the rule of
this reference it cites, which states it for every citer — says what each other option does. An alternative no prose handles is not a real one: write its handling there.
What this forbids is an array with no real alternative to offer, which is asked as a plain-text
question instead. A plain-text question may still name its own way out in the question itself
(`…, or type cancel`), as the *Branch prefix undetected* identity variant does, and needs no array
for it.

**A call waits for what it rests on.** A question is the only call of its message, and where a step asks several at once, they are entries of one call: a call sent beside one is skipped, or made before its answer. A question another's answer can make needless, as the handoff's after the re-review offer, and a dispatch that a check can change, as a review's, are sent once that has returned.

**A question that rests on an `[AD#N]` Rule quotes it**, as read again in the ARD for this question: the question first, in one sentence; under it, word for word, each clause that bears on it and what its Binds line says of this case, `[…]` for what is left out, and the place; the limit below never takes this quote away. Where an option is said to keep the Rule, every clause of it has been read against that option, and each `[…]` says what it leaves out, `[… who may cancel an order]`, so that a clause the option breaks does not go missing unseen. It names an option that departs from it as an ARD deviation. An option the run words itself that its inputs or an earlier answer exclude is dropped, or put as a challenge that quotes them. **The record of the answer names the Rule too**, where the run records its decisions: the Rule's id, the opening words of each clause that the question quoted, and the option taken, as one that keeps it or as a departure, so that a later read finds the point settled and nobody is asked again.

**A command the run names of its own accord while it is still going comes with when to type it**: say first what has to happen before it, a merge or this run's end, and give no copy-ready form until then; then go on with the run, or put its open question again. One that a phase's text or a script gives goes out as it came.

### A question's own text has a limit

`AskUserQuestion` refuses a question of more than about 2,000 characters, so a rule that puts content in *the question's own text* — a play-back, a list of findings, a conflict quoted whole — is kept by fitting the content, never by asking a question the tool refuses or by moving the content into prose printed before it. Count the text before the call and keep it under 1,900 characters. **Any count a question gives comes from a command that has returned**, never from memory. Where the text does not fit, take the first of these that does:

1. **One line per item, where the text stands in a file already**, the artifact or a draft — never for words the person is to compare or that the answer freezes, an old text beside its new one or a customer's own answer: those go by 2 —: give the file's absolute path and, for each item, its id and what it says happens, and type none of it again, a word in another language copied as it stands.
2. **Split it at its own items** — a story, a criterion, a finding, a conflict — into up to four questions in one call, each showing its items whole and offering the same options, the first saying how many there are. A gate split this way is passed only where every one of them is answered with the option that passes it; an answer that corrects one part reopens that part alone.
3. **Write it to a file** where the run keeps its temporary files, and go on as in 1. Lines too many for one question are split as in 2, over more than one call where four questions do not hold them.

**No item is dropped, and none is replaced by a count**, save where the command's own text names the items a count stands for, as `/specify`'s last gate does for test cases that add nothing to their criterion. *"62 test cases"* alone asks the user to confirm what nothing showed them. Leave out what means nothing to the user, such as the path of a copy the run made for an agent, and say that the text is shortened wherever it is. Where a command records a question's shown text, it records the text as asked, each part of a split as a question of its own.

## Choice lists are presented verbatim

**A choice list written into a command phase is presented to the user verbatim. Its options, their
order, their wording, and the `(Recommended)` marker are not the orchestrator's to change, add to or
take from. An orchestrator that believes a different option is correct for this run says so in prose
alongside the list — it never edits the list.** There is no permitted adjustment.
<!-- /part -->

<!-- part: pickers -->
## Closed-vocabulary pickers must normalise the free-text answer

A picker whose options are drawn from a **closed vocabulary another authority fixes** has no room for
a fifth *value*: one nothing downstream can read is a state no consumer handles. These pickers used
to protect that by omitting the free-text option. **Under §0 they cannot** — the harness supplies it
whatever the array says — so the protection moves from the array's shape to the run's handling of the
answer:

**A free-text answer on one of the thirteen arrays below is normalised into that array's own vocabulary,
or the question is re-asked. It is never written through as a new value.** `/document`'s image
disposition is the shipped worked example: its free text *"resolves to one of the three dispositions
above … There is no fourth disposition and no 'skip on my own judgement' path here."*

**The thirteen:**

| Array | Its closed vocabulary | Owner |
|---|---|---|
| the candidate-confirmation picker, with its two-option form for an `unmatched` answer, its own form for a requirement the package left out, with the question before it whether that row is one they asked for before, the question which defects a corrected text answers, and its group form for an answer and the answers applied from it | `confirm` / `correct` / `reject` / `ask-the-customer`; on the two-option form, `record-for-a-human` / `reject`, or a re-point onto something the package put or states, which re-asks the candidate on the form that target takes — never a freeze; on the form for a requirement the package left out, `take-it-in` / `turn-it-down` / `record-for-a-human` / `no-request`, and on the question before it, none of the records shown or the one named; on the defects question, every defect listed, none, or the ones named; on the group form — two fixed arrays, one recommending confirmation and one, where the group's root or any member carries the line saying the basis of a proposal the package showed has moved, or that no prompt says what was proposed, recommending nothing — confirm every member, or name the ones to correct, the second option marked `(you'll be prompted)` since it asks for their addresses, each named re-asked on the four-option form — never a freeze of a member not confirmed; on every form a typed `cancel`, which aborts the walk with nothing frozen, as each question's text says | `/product-workflows:brd-reconcile`, *Confirm every candidate* |
| the missing-reason picker | ask the customer, or, on a `[C]` alone, freeze `status: open`; its own *Cancel* returns to the candidate | `/product-workflows:brd-reconcile`, *Confirm every candidate* |
| the propagation-sweep picker | `inherited-unchanged` / `reverted` / `reopened` / `withdrawn`; presented without `reopened` on an `[AS#n]` item or on any decision not `decided`, without `reverted` on an item whose prior position the record does not preserve or whose restored evidence the will-change rule fires on unresolved, and not presented at all on an item whose record is `superseded` or `withdrawn` | `/product-workflows:brd-reconcile`, *The propagation sweep* |
| the will-change resolution picker | the exactly three resolutions of `product-workflows:decision-register-format` §6 | `/product-workflows:brd-interview` |
| the `[SR#n]` disposition picker | `fixed` / `accepted-risk` / `escalated-to-customer` / `rejected-with-reason`; where the finding's named artifact is one this command may not change, presented with *Agreed — repaired outside this package* (`accepted-risk` with its `fixed-by:` marker) in place of `fixed`; and without `escalated-to-customer` where `product-workflows:interview-tagging` §2's test does not hold | `/product-workflows:brd-package` |
| the degradation-tier picker | `Full` / `Partial` / `Documents only` — the three rows of `product-workflows:bundle-packaging` §3 | `/product-workflows:brd-package` |
| the customer-content ruling picker | ship the package, or hold it — the two outcomes `product-workflows:bundle-packaging` §6.3's *The operator's ruling* fixes | `/product-workflows:brd-package`, once per pass that reports a hit |
| the `engagement_model` picker | `time-and-material` / `fixed-price` | `/product-workflows:prd-proposal` Phase 2, over the two shapes `product-workflows:proposal-format` §4 sections 16–18 fixes; `/product-workflows:brd-proposal` re-asks the same question over the same committed profile |
| the conflicting-answer picker | freeze this candidate / keep the earlier one / ask the customer — the one not frozen set aside as a conflicting answer, never a second freeze | `/product-workflows:brd-reconcile`, *Confirm every candidate* |
| the `/conformance` decision picker, with its PRD-run confirm form, its stale-entry form, its cluster form and its mitigation forms | `fix-code` / `amend-document` / `accept`; on the stale-entry form, mark it resolved or keep Dev's decision; on the cluster form, one of the three for every item of the cluster, or *Split* into a question per item, or a decision typed for each item, taken as the answers to their own questions, or a typed `Cancel`, which ends the run as the array's *Cancel* does; on a mitigation's forms, the same less `accept`, on every form and from free text — an answer that would accept, keeping or confirming Dev's `accept` included, is normalised into no option and asked again — never a fourth decision | `/dev-workflows:conformance`, *The walk* |
| the plan-conflict ruling picker | the finding governs and the plan is revised to it / the fix is applied and the plan text kept, the deviation logged; in `/fix`, the finding governs and is fixed / the brief governs and the finding stays as it is, recorded as accepted — the two rulings a `review-fixer` `DEFERRED — plan-conflict` finding waits on; never a third | `/dev-workflows:implement`, Phase 3B step 7's review-fixer sub-step; `/dev-workflows:fix`, Phase 6, *Fix the survivors* |
| the contract-answer confirmation picker, with its two-option re-read form for an entry a `--contract @<record>` run takes from a record already on file | `confirm` / `correct` / `drop` — *Correct it* asks for the shown item to re-enter, and the entry is put again; on the re-read form, `confirm` / `leave`; on either, a typed `cancel`, which aborts the walk with nothing written, as the walk's preamble names it in each question's text; never a freeze of an entry not confirmed as shown, and never another outcome | `/product-workflows:brd-reconcile`, *Contract mode* |
| the two pairs that answer the customer | `the finding stands` / `the customer is right`, and `build it` / `still not built`, or the deferral every `[V]` offers; what holds instead and the reason are the answer's text, never a third value (`product-workflows:decision-register-format` §1) | `/product-workflows:brd-interview`, *What the customer left for us to answer* |

**The eighth's value is configuration**: it is written to a committed `proposal-profile.yml` and loaded
again on every later run of both proposal commands, to choose which of
`product-workflows:proposal-format` §4's two section shapes to render, so a third value written through
would be re-read with no shape to render for it. The proposal-profile confirmation picker's *Correct a
field* option, in both commands, is a second route to the same field, and is normalised the same way.

**The first three, the ninth and the twelfth carry a customer's authority into the decision register.**
Normalising prose into a register row is inference, and promoting inference to customer authority
silently is the one way that workflow could fabricate a mandate the customer never gave (D14): what is
typed there and is neither their decision nor a refusal of it is never frozen as theirs.

**No operator is trapped**: the free-text option is always there and, on these thirteen, is normalised
rather than frozen. The tenth keeps its `Cancel` within the cap on every form but its cluster form, whose four slots hold the three decisions and *Split*: there the exit is the free-text answer, a typed `Cancel`, which the walk's preamble names above the first question and which ends the run as the other forms' *Cancel* does. The second keeps one too, labelled for what it does: it returns the candidate to the first's four options rather than aborting, so it adds no value to that picker's vocabulary. The twelfth carries none on either form: its exit is a typed `cancel`, which every question of its walk names in its own text and which aborts the walk, freezing nothing. Where aborting has a consequence the
operator must see before choosing, the command states it in the prose introducing the walk rather
than in an option: `/brd-package`'s and `/brd-reconcile`'s walks both do.

**This list is closed, and it is not a licence to prune elsewhere.** It marks where a free-text answer
needs *normalising*, not where an array may be shortened; §0's cap binds every array equally.
<!-- /part -->

<!-- part: core -->
## The `(Recommended)` marker is unconditional

**A `(Recommended)` marker applies whenever its list is shown.** A marker that carries its own
condition — `(Recommended for <case>)`, `(Recommended if <case>)` — is malformed: it hands the user
the gate the command was supposed to evaluate, and it cannot be honoured verbatim by an orchestrator
that must not edit the list. Write it one of two ways instead:

- the condition **gates the prompt** (the list is only shown in that case) → the marker is a plain
  `(Recommended)`; or
- the condition **lives in the option's own description** → the list carries no marker at all.

A **reason** annotation is not a condition and is fine: `(Recommended — <why>)` states why the option
is recommended, unconditionally, and is honoured verbatim like any other marker (`/document`
Phase 5 and `/epics` Phase 1 both use it).

**An array may carry a placeholder, such as `<recommended>`, that the command resolves at each showing**, to `(Recommended — <why>)` on one option and to nothing on the rest, as `<BRD-KEY>` and `<merge-clause>` are filled in (`references/next-phase-offer.md`'s *Resolving this placeholder is not a rewording*): that is no edit to the list. Adding a marker where the command put no placeholder is one.

**A question the run words itself is marked too** — one with no `choices:` list in the command or in a
reference: a grill's, a decision met on the way. Where the run recommends an answer, the option that
gives it stands first and its label ends in `(Recommended)` or `(Recommended — <why>)`, and no other
label does; an option that needs a text keeps `(you'll be prompted)`, before the mark (§0, *A selection
carries no text*). `/workflows-core:answer-recommended` goes by the label alone, so a recommendation
that only the question's text names is one it cannot take. **Some of these questions carry no mark, whatever the
run would answer**, since a marked option can be taken with nobody asked: one on what a customer decided
or wants, or one that answers a customer; one that throws away work or a requirement; one that accepts a
risk or lets a finding stand; one that confirms a summary of what the run did or is about to write; one
that sends something to other people for the first time; and one on a fact only the user holds, what they did, saw or were told.
**That the answer the run would give reverses one the user gave is no reason to keep it back.** Where it would undo, narrow or contradict an answer
the user gave in person on the very point the question asks about, in this run or in one whose
record the run has read (a session file, a note, a ticked question, with no `(auto)` behind it), the mark reads
`(Recommended — reverses your answer: <why>)`, and the text quotes that answer with its place: the hook leaves a mark in these words to the user.
That a document says otherwise today is no such answer, nor is a text the user confirmed as part of a summary: there the mark is the plain one.
It stays too where a document above has changed since that answer and the run is to take the change in: the question then quotes both. A choice the documents or the code speak for
is none of these, though the user decides it: it is marked. Where no option is marked, the question's
text may say what the run would answer, and says that the answer is the user's. A run adds no gate of its
own where its command has none.

**A command can have every question marked**, as `/product-workflows:update-spec` does. There a question with options that
carries no mark, by its list or by any text, this one's among them, is marked all the same: on the option that
the run would answer, `(Recommended — yours to decide: <why>)`, `<why>` what it has read that speaks for it. Where nothing it
has read does, that is the option which changes least and can be asked about again, and `<why>` says so, with what would
have to come first where the text names something. The hook leaves a mark in these words to the user, at each level. So a sentence that no option is recommended, or that has the
question's text say so, does not hold there, and nothing else about the question changes: a mark that a list has stays as it is, no option is
added, and none is worded anew. One question stands as it is given: that which a script words whole, its JSON holding an `ask`
with `choices` of its own. A script's `recommend`, `recommended` or list of solutions that names none is no such question.

**What a hook answered is never told as the user's.** Such an answer comes with a note, *These answers were
given by the answer-recommended hook, not by the user in person*; once a compaction has taken the note,
`~/.claude/dev-workflows/answer-recommended/<session id>.md` lists them, the id what
`printenv CLAUDE_CODE_SESSION_ID` prints. A question, a summary, a report or a
record that names one later says *taken automatically*, never *you confirmed* or *as you decided*, in place of
a command's own *you chose it* too; and no step that needs the user's own confirmation rests on one, save a play-back gate held as `workflows-core:grilling-technique` *With the recommended answers switched on, a gate asks about the run's own assumptions alone* says.

**A call holds marked questions or unmarked ones, never both**: one unmarked, marked on an option that
needs a text, or marked as the user's to decide, sends the whole call to the user, and the marked ones wait with it. Keep the order, and end
the call where the kind changes. Questions that a command itself puts into one call stay together.

When no option is safe to recommend across the runs that reach a prompt, omit the marker and say so
beside the list, in the question's own text, where the dialog shows it — never only in prose printed
before the prompt (`/document` Phase 5.6 omits it so for its per-occurrence image review).

## When a choice list fires

**A choice list blocks whenever it is shown.** Presenting one and continuing without an answer is never
correct — the list *is* the wait.

**A list is shown only when its firing condition holds.** A list with no written condition is shown
every time its phase runs. That is the default, and it is the right default for most phases.

**A list written for a question whose answer is already determined is a defect**, not a formality — it
spends a user turn on a prompt with one plausible answer. Where the answer is determined on some runs
and open on others, write the firing condition and keep the list for the runs where it is open.

**The inline-confirmation form.** When the answer is determined, state the resolution in one line that
names what was resolved and how to correct it, then proceed without waiting:

```
Reading this as a <type> — say so if it's actually a <other-type>.
```

An inline confirmation is **not** a choice list: it carries no `choices:` array, it never waits, and the
run continues on the stated resolution. It is the correct form wherever a phase would otherwise ask a
question with one plausible answer.

**An answer the user has already given is not asked for again.** Where their own words in this run settle a question as it would be shown now, the run does not put it: it prints `Not asked: <the question> — "<their words>": <the answer>`, records and takes that answer, and lists it, with each correction made on the way, in the next summary they confirm, where *Correct it* takes it back, or in the final report where none follows. Each later review is told what is settled.

- **Their own words**: what they typed or picked, and a text they handed over as their answers; no other document (what one settles of the artifact is the grill's own rule), no agent's report, no answer a hook gave, no earlier session's file, save what the command says a resumed run takes up. Of two, the later counts, and one given for one Epic or one handoff is none for the next unless it says so.
- **They settle it** where they speak of this very point and leave only one of its answers. A wish in general words (*keep it simple*) settles nothing and only speaks for a recommendation. An instruction on a kind of question answers each of that kind.
- **Asked all the same**: the gate at which a summary is confirmed; what the words could not know and might change them; a `BLOCKER` left standing or a risk accepted; a departure from an `[AD#N]` Rule; a push, a pull request or a move of the checkout they do not name (*finish it by yourself* names none, and *commit only* is an end of its own); what looks like a secret; anything thrown away; and a question of which the command says that no typed word answers it.

## Whether a question can be put to a person

A run can ask where the tool `AskUserQuestion` is among its tools, or where it is an agent whose brief says that its session passes questions on and has a person. A run without either, as one started with `claude -p`, cannot. What the user typed behind the key still answers a question that *An answer the user has already given is not asked for again* lets it answer, and no other. What a command does then, and what it does where a question comes back without an answer, the command says.
<!-- /part -->

<!-- part: stops -->
## key dir not found

`choices: ["Re-enter key (you'll be prompted)", "Cancel"]`

Used when the address resolved to no folder — `resolve-address` returned `status: absent`, or a
folder that resolved earlier in the run is gone when a later phase reads it. *Re-enter key* is
followed by one plain-text question for the key, which is read and resolved as the original address
was (`workflows-core:addressing` §1, §3). *Cancel* ends the run there, the stop standing as it
would with no list.
**A folder that is there is never this case, whatever it holds**: re-entering a key that resolved
cannot help. A command that stops on what such a folder holds — a BRD container, a folder placed at
no level, a PRD folder carrying no key, a PRD folder with no `prd.md` — raises a named stop of its
own instead, as `/document`'s and `/release-notes`' `*_BRD_NOT_SLICED`, `*_FOLDER_NOT_PLACED`,
`*_PRD_NO_KEY` and `*_NO_PRD` do. (The
folder read is an inline step each command performs, not an agent returning a status — this rule
described a dispatch that no longer exists.)
**Nor is a folder that `locate` finds elsewhere in the clone** — in the checkout's last commit, its working tree no longer holding it, on another branch, or on the default branch at origin — **nor one it cannot tell of**, where part of the clone could not be read (`workflows-core:addressing` §3, *A not-found stop looks on the refs first*): a not-found stop that calls it prints its line, which names what to do, and stops there, asking for no key, since re-entering a key cannot help where a folder for it may exist, and a mistyped key is put right by re-running with the right one. At such a stop the list is asked only where `locate` found none and read every ref, or where the address was an `@<path>`.

## Required path environment variable unset

`choices: ["Set <VAR> (you'll be prompted for the path)", "Cancel"]`

Used when a command stops — or, for `REPOS_PATH`, asks — because a path environment variable it
requires is unset, or resolves to nothing that exists. `<VAR>` is that variable's own name, written out — the list names the variable
the run is missing, never a generic placeholder. *Set <VAR>* is followed at once by one plain-text
question for the path (§0, *A selection carries no text*); the answer — for `REPOS_PATH` one
directory or a colon-separated list — is carried as `$<VAR>` for the rest of the run once it names
an existing directory (for a list, once one of its entries does), and the question is asked again
where it does not, saying which path is no directory. **It is carried, and tested, as what this
prints for it**, for a list each entry by itself, so that a leading `~/` and a relative path hold in
every later call: `python3 -I -X utf8 -c 'import os, sys; print(os.path.abspath(os.path.expanduser(sys.argv[1])))' '<path>'`,
each `'` in the path written `'\''`. **No variable outlives a Bash call**: every later call that names
`$<VAR>` or runs a script opens with `export <VAR>='<the value>';`, quoted the same way, since
`git -C ""` reads the repository the session stands in and a resolution handed `""` finds no folder;
and a dispatch is handed the value itself. *Cancel* ends the run there, the stop standing as it would with no list, save
where a citer below says otherwise.

`/brd-build` (Phase 0 step 2), `/brd-intake` (Phase 0 step 5), `/prd-ground` (Phase 0 step 3 for `SPECS_PATH` and Phase 0 step 7
for `REPOS_PATH`), `/brd-split` (Phase 0 step 2, and for `REPOS_PATH` Phase 7's *Ground now*
step 2, borrowing `/prd-ground`'s step 7, where *Cancel* drops the continuation rather than
ending the run), `/brd-interview` (Phase 0 step 3), `/brd-package`
(Phase 0 step 3), `/brd-reconcile` (Phase 0 step 3), `/frames` (Phase 0 step 0), `/prd-proposal`
(Phase 0 step 1), `/brd-proposal` (Phase 0 step 1), `/idea` (Phase 0 step 1),
`/security-workflows:scan` (Phase 0 step 3, on every run), `/implement` (Phase 0
*Address resolution*, on a `<KEY>` address only), `/fix` (Phase 0, on a `<KEY>` address only), `/document` (*Mode detection*, keyed mode on a
`<KEY>` address only, and for `REPOS_PATH` keyed mode's Phase 0 step 3a on a run whose
implementation record holds no block, its Phase 1 otherwise), `/release-notes` (Phase 0
step 1, on a `<KEY>` address only, and for `REPOS_PATH` Phase 1, with diff grounding on),
`/conformance` (Phase 0 step 2), `/vuln` (Step 0, on an `@<path>` address only), `/ready` (Phase 0 step 2), `/create-prd` (Phase 0 step 2b),
`/update-prd` (Phase 0 step 2), and — for `SPECS_PATH` and `REPOS_PATH` both — `/design` (Phase 0
step 2, and Phase 1 step 4), `/specify` (Phase 0 step 2, and Phase 1 step 4), `/create-ard` (Phase 0
step 2, and Phase 1 step 3) and `/epics` (Phase 0 step 0a, and Phase 1, with code examination on)
cite this rule by name. **`REPOS_PATH` is
asked for only where no entry of `${REPOS_PATH:-/workspace}` — for `/prd-ground`, of its `--repos-path` value where one is given — is an existing directory**: a value
that resolves is used without a question, and `/design`, `/specify`, `/create-ard`, `/epics`,
`/document` and `/release-notes` print it on a `Repos:` line instead. **Where a citer's run can go on
without code, its array carries that run's own way on between the two options** — `/specify` *Proceed without code scan*, `/create-ard` *Ground only the
confirmed-mounted set (record the rest as open questions)*, `/epics` *Turn code scan off — produce
Epic drafts from PRD content alone*, `/document` *Proceed without the repos — PRD-only for every
repo*, `/release-notes` *PRD content only* — and no option is marked; `/design`, `/prd-ground` and
`/brd-split`'s *Ground now* cannot run without code, and keep the two-option list. A citer this rule
does not name for `REPOS_PATH` requires `SPECS_PATH` alone (`/idea --ground-code` reads
`${REPOS_PATH:-/workspace}` with its default and never stops on it; a `$DOCS_PATH` that does not
resolve only skips documentation grounding, or, in `/document`, one rung of its docs-repository
ladder, and stops nothing). **State the set by its
property, not by counting from the end of the list, nor by naming a subset**: the clause read "for
the last four" until the list grew, at which point it silently described a different set, and a
named subset that replaced it then left `/brd-split` and `/brd-intake` out of it. Derive the set
rather than trusting this list:
`grep -rl 'Required path environment variable unset' plugins/*/commands/*.md`, run from the
repository root. For `SPECS_PATH` it is a stop, not a degradation: there is no "continue without
it" option, because that path is where the run's inputs and outputs live. `REPOS_PATH` holds only
code a run reads, which is why a citer whose run can go on without it offers that way on. No
command offers *Set <VAR>* without naming this rule in the same paragraph — `scripts/check-docs.sh`
check 23 holds that, so a command never carries a typed path on its own terms; a citer uses the list
written here, save the `REPOS_PATH` way on, which this rule gives a citer whose run can go on
without code.
<!-- /part -->

<!-- part: scan -->
## Repo resolution — specifying a different absolute path

In every *Repo unresolved (zero matches)* variant, and in *Repo missing (after resolution)*,
*Specify a different absolute path for this repo* is followed by one plain-text question for the
path, which the citing command takes as that repo's clone the way its own text after the array says,
a leading `~/` read as the home folder and a relative path made absolute first; a path that is not a
directory is asked for again.

**The path is that repository's clone on the person's word.** Its `origin` can bear another name, as after a rename or on a fork, or be missing, which is often why no clone matched. So every dispatch that takes such a path leaves `repo_url_slug` out, and the agent trusts `repo_path` as given; handed the slug, it would return `REPO_MISSING` for that path every time. Say once which clone was taken: `<repo>: read from <path>, as you named it — its origin is <slug>`, `<slug>` read as `workflows-core:components` §1 reads one, or `— it has no origin`.

## Repo unresolved (zero matches) — /document

`choices: ["Skip and continue without its refs", "I'll clone it — wait", "Cancel", "Specify a different absolute path for this repo (you'll be prompted)"]`

Used in `/document` Phase 4 when a repo slug has zero matches in the
slug→clone map. The first option names **refs**, not PRs: that command builds
its `refs[]` from `implementation.md` and the `git log --grep` scan beside it,
and reads a pull request only as the commits a merged one landed (`/document` Phase 4 step 1).

## Repo unresolved (zero matches) — /epics

`choices: ["Skip and continue without this repo's scan", "I'll clone it — wait", "Cancel", "Specify a different absolute path for this repo (you'll be prompted)"]`

Used in `/epics` Phase 4 when a repo slug has zero matches in the
slug→clone map.

## Repo unresolved (zero matches) — /prd-ground

`choices: ["Skip and continue without this repo", "I'll clone it — wait", "Cancel", "Specify a different absolute path for this repo (you'll be prompted)"]`

Used in `/prd-ground` Phase 1 step 3 when a repo the operator named has zero matches in the
slug→clone map. Same options, same order as *Repo unresolved (zero matches) — /epics*; the first one drops
"'s scan" because this command grounds a claim against a repository rather than scanning one for
capabilities, and skipping it leaves that repository's claims ungrounded rather than unscanned.

## No repos derivable — /epics

`choices: ["List repos to scan manually (you'll be prompted)", "Proceed without code scan", "Cancel"]`

Used in `/idea` Phase 2.6 when the proposed theme → repo mapping is empty (no
theme matches any mounted repo), in `/specify` Phase 3 step 1 when its candidate list is empty,
and, in the form below, in `/epics` Phase 4 when the final resolved repo list is empty (every repo was skipped or
missing — "Use case B with no repos derivable"). The `— /epics` suffix on this heading is
historical — `/epics` was its first citer — not a scope restriction; the rule serves every
command whose repo set comes up empty this way, `/idea`, `/specify` and `/epics` among them, and any future
citer with the same empty-repo-set shape uses it too. *List repos to scan manually* is followed by one plain-text question for the
repositories' names, each resolved as the citing command resolves a derived one. *Cancel* ends
the run, on this list and on the `/epics` and `/prd-ground` forms below.

In `/epics` Phase 4 step 3 the first entry asks no plain-text question but puts a picker:
`choices: ["Choose repos to scan", "Proceed without code scan", "Cancel"]`

*Choose repos to scan* is followed by `/epics` Phase 1's repository picker — the session's own
repository first, recommended, where one stands, then the clones under `$REPOS_PATH`, capped as
`workflows-core:epic-picker` *The cap* says of a picker built from a listing, beside *Turn code
scan off*, which is this list's *Proceed without code scan* — and each name it takes, the
harness's free-text option taking any other, is resolved as a derived one. In a live `/epics` run
the plain-text question was easy to overlook from inside the very repository the run should have
scanned. The label carries no `(you'll be prompted)`, since what follows it is a picker, not the
plain-text question §0's marker promises.

In `/prd-ground` Phase 1 step 4 the *Proceed without code scan* entry is omitted:
`choices: ["List repos to check manually (you'll be prompted)", "Cancel"]`

and *scan* reads *check*, for the reason *Repo unresolved (zero matches) — /prd-ground* gives. The dropped
option is not a shortening: grounding has nothing to check a claim against without at least one
mounted repository, which is why that command already refuses to start with none
(`/product-workflows:prd-ground` Phase 0 step 7) — an option offering to proceed anyway would name an
outcome the command cannot deliver.

## Repo missing (after resolution)

`choices: ["Skip this repo", "I'll clone it — wait", "Specify a different absolute path for this repo (you'll be prompted)", "Cancel"]`

Used when a diff-summarizer or code-scanner batch returns `REPO_MISSING` at
Phase 5 after Phase 4 already checked, in `/idea` Phase 2.6, which has no
earlier check, in `/implement` Phase 1.7, and in `/docs-workflows:docs-write` twice: at its Phase 1, before any scan, where a source repository resolves by neither its recorded path nor its origin, and at its Phase 4 on `REPO_MISSING`; and in `/docs-workflows:docs-verify` at the same two points, at its Phase 2 and its Phase 5; and in `/docs-workflows:docs-capture` at the same two points, at its Phase 1 and its Phase 5. `REPO_MISSING` means `repo_path`
is not a directory, **or** it holds no `.git` of its own, or the clone's `origin` slug does not match
`repo_url_slug`, or it has no `origin` to compare — the agent's note says which,
and in the last three the directory exists; *Specify a different absolute path for this repo* is the
option that resolves those three, which the previous list had no answer
for at all. Present this choice per affected repo. No `(Recommended)` marker —
which option is right depends entirely on why the repo is absent.

## Stashing the user's changes

**Nine stash choices run this procedure**: the Stash choice of § *Dirty working tree*, and the
"Stash … and continue" choices of the documentation commands that branch a repository they write
into (`/document` Phase 6.2's two, `/docs-profile` Phase 5, `/docs-init` Phase 2.5, `/docs-brand` Phase 7, `/docs-write` Phase 3, `/docs-verify` Phase 4 and `/docs-capture` Phase 4, through `docs-workflows:finish-and-handoff` §6.2). `/implement` and `/upgrade` keep their own: each records a `stash_ref` that
`dev-workflows:code-handoff` reads; `/vuln` and `/fix` never stash, `/fix` stopping on a tracked change instead.

**What no stash reaches.** The changes in a submodule are in no stash of the repository around it: git says `No local changes to save`, or stashes the rest and leaves them. The `changes` read says so behind such a path, `(a submodule, which no stash reaches)`. So where a question that offers a Stash option names one, `/implement`'s and `/upgrade`'s own among them:

- **where every path it names is one**, that option does nothing: `I have committed it there — look again` stands in its place;
- **where there are others beside it**, the option stays, and the question's own text says which paths the stash leaves as they are.

Either way no choice is marked `(Recommended)`, and that text says for each such path: `<path> is a submodule. Commit its changes there, and put them and every commit made there on a branch with the first command beneath, <name> being a name you choose; then run the other two: git keeps the branch, and the tree is clean.` and beneath it, each on a line of its own, `git -C '<repo>/<path>' switch -c <name>`, `git -C '<repo>' restore --staged -- ':(literal)<path>'` and `git -C '<repo>' submodule update --recursive --checkout -- '<path>'`. Where the changes lie in a submodule of the submodule, the text says to do the same there first. *Look again* makes the question's read once more: where it prints nothing, the run goes on as after a stash, and otherwise the question is asked by what it prints. An option that goes on with the changes in the tree needs no warning: a move that would take away a submodule's work, or what is staged, is not made (`${CLAUDE_PLUGIN_ROOT}/references/read-only-repos.md` §3, *The look before a move*).

1. **Stash under a name no other run shares**, reading the stash ref on both sides of it:
   `git -C '<repo>' rev-parse -q --verify refs/stash` (empty where there is none), then
   `git -C '<repo>' stash push -u -m '<command> <KEY>: <why> <UTC timestamp>'`, untracked files
   included, since `status --porcelain` counts them, then the same `rev-parse` again. A caller that names a pathspec appends it to that push after `--`, so the stash takes only the paths it names: `/docs-workflows:docs-write`, `/docs-workflows:docs-verify` and `/docs-workflows:docs-capture` name `. ':(exclude).dev-workflows/unfinished'`, so that a stash never takes the files of a unit an earlier run did not commit. **A caller may leave out the same way a file that a run takes up again where it stands uncommitted**, one `':(exclude)<path>'` for each file or folder, as many as it names: the seven documentation commands above and § *Dirty working tree*'s Stash add `.dev-workflows/walkthroughs` and `.dev-workflows/records`, since each uncommitted walkthrough and capture record there holds a person's work that no other copy has, and the unit it belongs to takes it up again. A file so left out is no change left behind: a read of the tree that comes after leaves the same paths out, and where nothing else had changed the ref does not change, so nothing was stashed. **Where the run's own redaction rewrote a docs profile in `<repo>`** (`docs-workflows`' `docs-profile-schema.md`, *Redact before reading*), the push also leaves it out, `':(exclude).dev-workflows/docs-profile.yml'` appended after the caller's pathspec, or after `-- .` where the caller names none, so that the profile keeps its redacted form and no stash holds it. **Where `.dev-workflows` is a symbolic link** (`test -L '<repo>/.dev-workflows'`), git refuses an exclusion under it, once it has recorded the entry, so each is written with the folder the link leads to: what `git -C '<repo>/.dev-workflows' rev-parse --show-prefix` prints in place of `.dev-workflows/`, or, where `git -C '<repo>/.dev-workflows' rev-parse --show-toplevel` does not print `<repo>`'s own top level, no exclusion at all, since the repository then holds the link and none of those files.
   `<KEY>` is the run's key, or its command name alone where it has none. Never a bare `git stash`. **Where the
   ref did not change, nothing was stashed** — git prints `No local changes to save` and exits 0 on
   a clean tree — so record nothing and say so. Where the choice was § *Dirty working tree*'s, present that choice again rather than re-dispatching: what stash cannot take (changed content inside a submodule) keeps the tree dirty, and a re-dispatch would only return `DIRTY_TREE` again. Anywhere else, go on as the choice says. **Where the push exits
   non-zero** (`You do not have the initial commit yet` on a repository with no commit), report
   git's message and present the choice that led here again. Where the ref changed all the same, git recorded an entry before it
   stopped, and the working tree may hold the same changes still: carry steps 2 and 4 out for it, saying so, and say beside the
   choice that another *Stash* records another entry.
2. **Record it at once**: its commit — the entry `git -C '<repo>' stash list --no-show-signature --format='%H %gs'`
   lists with this run's message, which no other run shares, where `stash@{0}` may already be
   another session's — and where HEAD stood when the run reached the choice — `git -C '<repo>' branch --show-current`, or, where that prints nothing (a detached HEAD) or a name outside `read-only-repos.md` §3's *Branch names* class, which counts as detached, `git -C '<repo>' rev-parse HEAD`. A caller that has already moved HEAD records
   where it stood before the move, and passes that.
3. **Never apply or pop it.** The run then moves HEAD — a switch, a pull, a new branch — and the
   changes belong where they were made.
4. **Name it wherever the run ends** — its final report, or the stop message of a run that ends
   early, a later repository's *Cancel* included; a run inside another (`/docs-profile --inline`
   inside `/document`) hands the record back, and the outer run names it — by its message, with the
   commands that restore it: `git -C '<repo>' switch --no-overwrite-ignore <branch>` (`switch --detach --no-overwrite-ignore <commit>` where HEAD was detached), then
   `git -C '<repo>' stash apply <stash commit>`, and once the result is checked,
   `git -C '<repo>' stash drop <ref>`, `<ref>` being the `stash@{<n>}` that
   `git -C '<repo>' stash list --no-show-signature --format='%gd %H'` pairs with that commit. **By commit, never by
   index**: the stash stack is shared by every worktree and session, and each later stash shifts
   every index under it.

## Dirty working tree

`choices: ["Stash changes and retry this repo", "Use the checkout as it stands — no fetch, switch or pull", "Skip this repo", "Cancel"]`

The question's own text names the repository and each dirty path, one line each of
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<repo>' changes` (`workflows-core:read-only-repos` §9), read by the run itself since `DIRTY_TREE` carries no paths, with, beside a path whose line ends `(in doubt: …)`, that a filter such as git-lfs covers it and it may hold nothing new, which one `git status` there settles; where that read exits other than 0, the text says that git could not read which paths they are: every choice turns on them
(`${CLAUDE_PLUGIN_ROOT}/references/epic-picker.md`'s *The cap*). A submodule among them changes the Stash option (§ *Stashing the user's changes*, *What no stash reaches*).

**A walkthrough or a capture record is no change this question is about**: the folder
`.dev-workflows/walkthroughs/` or `.dev-workflows/records/`, or a path under either, in a clone that also holds the documentation,
is what a person answered in `/docs-workflows:docs-verify` or `/docs-workflows:docs-capture`, and a stash
would hide it from the run that takes it up. `code-scanner` and `diff-summarizer` return no
`DIRTY_TREE` for one, the question names none, and where that read lists one beside other paths, the
Stash leaves it where it stands: one that is staged is unstaged first, `git -C '<repo>' restore --staged -- ':(literal)<path>'`,
since git puts every staged path into a stash, and the push ends
`-- . ':(exclude).dev-workflows/walkthroughs' ':(exclude).dev-workflows/records'`.

Used in `/document` Phase 5 when a diff-summarizer returns `DIRTY_TREE`. `/create-ard`, `/design`,
`/release-notes` and `/implement` (Phase 1.7) cite this rule by name without reproducing the list,
so per the "Choice lists are presented verbatim" convention they use the list written under
this heading; `/epics` (Phase 5) and `/specify` (Phase 4) reproduce the same list inline. **`/docs-audit`,
`/docs-write` (Phase 4), `/docs-verify` (Phase 5) and `/docs-capture` (Phase 5) reproduce a list without the second choice**, and each says why: a
coverage denominator, a page, or a process's skeleton is a claim about the product as it ships. A new citer that reproduces a list inline states which one it uses.

**The uncommitted changes are the user's, in a repository the run only reads, so no choice commits,
pushes or discards them.** Each choice does exactly this, and **the answer holds for the rest of the
run**: a later dispatch to the same repository — a second scan round — is made the way the answer
left it, and asks nothing, save a Stash that stashed nothing (§ *Stashing the user's changes* step 1).

- **Stash changes and retry this repo** — stash per § *Stashing the user's changes*, then
  re-dispatch the agent for this repo unchanged.
- **Use the checkout as it stands — no fetch, switch or pull** — re-dispatch the agent for this repo
  with its refresh off: `code-scanner` with `refresh.pull` and `refresh.switch_to_default_branch`
  false, `diff-summarizer` with `refresh.fetch` and `refresh.pull` false. Neither then changes the
  repository. **`code-scanner` reads the working tree as it is**, so a line it cites may be one no
  commit holds: the run's final report says so per repository —
  `<repo>: read as it stands at <prep.branch_at_scan> @ <git -C '<repo>' rev-parse --short HEAD>, with uncommitted changes`
  — and an ARD, specification, design or Epic the run writes says the same where it names the code
  it was grounded on (an ARD's `## Grounding findings`). **`diff-summarizer` diffs the refs the
  clone already holds**, which may be behind `origin`; the final report says
  `<repo>: read without a fetch`.
- **Skip this repo** — the run goes on without it, and its report names the repository skipped.
- **Cancel** — the run ends, naming any stash it took.
<!-- /part -->

<!-- part: branch-prefix -->
## Branch prefix undetected

`choices: ["Use `<fallback>` (default for this command)", "Use my initials (you'll be prompted for them)"]`

Used by every branch-creating command (`/implement`, `/fix`, `/document` (keyed mode only — a direct-mode run creates no branch), `/docs-profile`, `/docs-init`, `/docs-brand` standalone, `/docs-write`, `/docs-verify`, `/docs-capture`, `/upgrade`, `/vuln`, and `/promote-decisions`, `/apply-decisions` and `/init-architecture` for their branches in the architecture repository) when the `branch-naming.md` §2 identity ladder — `$GIT_USER_INITIALS`, `git config user.initials`, then inference from existing branches — yields nothing. `<fallback>` is that command's own default (`feat/`, `docs/`, `fix/`, `chore/`).

**Identity variant.** When the value is filling an **identity** placeholder in a convention documented by the repo itself (`<your-name-or-initials>`, `<user>`, …), the fallback choice is omitted — a generic prefix is not a name, and the documented convention requires a real identity — and so is the picker: an answer that is text with no default is asked in plain text, its way out named in the question (§0, *A selection carries no text*), as `branch-naming.md` §2.5 asks it, in one prompt whose opening line names the convention:

`"This repo's documented convention starts the branch with your name or initials, and I couldn't infer one. Enter your initials (lowercase; 2–8 characters from [a-z0-9-], starting with a letter or digit, e.g. `iv-gu` or `ivgu`), or type `cancel`:"`

A `cancel` answer — or a blank one, where the host sends it — ends the run before any branch is created, as *Cancel* does elsewhere. After *Use my initials*, prompt for the value with: `"Enter your initials (lowercase; 2–8 characters from [a-z0-9-], starting with a letter or digit, e.g. `iv-gu` or `ivgu`):"`. Either way, then suggest, without persisting, `GIT_USER_INITIALS` or `git config --global user.initials`.
<!-- /part -->

<!-- part: scan -->
## Refresh blocked

`choices: ["Continue with current local state", "Skip this repo", "Cancel"]`

Used in `/document` Phase 5 when a diff-summarizer returns `REFRESH_BLOCKED`. `/create-ard`, `/design`,
`/docs-audit`, `/docs-write`, `/docs-verify`, `/docs-capture`, `/release-notes` and `/implement` (Phase 1.7) cite this rule by name without
reproducing the list, so per the "Choice lists are presented verbatim" convention they use the
list written under this heading; `/epics` (Phase 5) and `/specify` (Phase 4) reproduce the same list
inline. **`/docs-audit`, `/docs-write` (Phase 4), `/docs-verify` (Phase 5) and `/docs-capture` (Phase 5) reproduce a list without *Continue with current local state* after a read by ref of the session's own repository or of the documentation repository, and after the second dispatch that choice makes there (below), and `/docs-audit` also on a read-only mount that refuses, where that dispatch would be refused again**, and each says why: a coverage denominator, a page, or a process's skeleton is a claim about the product as it ships, which that checkout's branch is not (`workflows-core:scan-refresh` §6 lets a fixed-policy caller leave it out). A new citer that reproduces a list inline states which one it uses.

**Each choice does what § *Dirty working tree* says of its own, and the answer holds for the rest of the run, as there:**

- **Continue with current local state** — re-dispatch the agent for this repo with its refresh off, as that section's *Use the checkout as it stands* does, so that it reads what the clone already holds. The final report's line for the repository is the one that choice gives, with `the refresh failed: <the reason in prep.refresh_note>` after it. **That line, and a document the run writes, say `with uncommitted changes` only where that section's `changes` read of the repository prints something**, since a refresh is mostly refused on a clean tree; where that read exits other than 0, they say `git could not tell whether it holds uncommitted changes` in its place. **Where that dispatch is refused too** — on a read-only mount whose default branch cannot be told, or whose files git cannot read — nothing is asked again: the run prints `<repo>: not read — <that reason>` at once and goes on without the repository, as at *Skip this repo*, its report repeating the line; `/design` returns to its Phase 3 gate for it instead. After a read by ref it does what `workflows-core:scan-refresh` §6 says instead.
- **Skip this repo** — the run goes on without it, and its report names the repository skipped, and why.
- **Cancel** — the run ends, naming any stash it took.

`/docs-audit`, `/docs-write`, `/docs-verify` and `/docs-capture` give *Continue with current local state* a meaning of their own, a read by ref: what each writes is a claim about the product as it ships.

## Read-only mount — ref stale or diverged

`choices: ["Scan released code at `<ref>` (Recommended — cites shipped behavior)", "Cancel — refresh on the host (`git -C <path> fetch`) or re-mount read-write, then re-run"]`

Used when `code-scanner` or `diff-summarizer` returns `prep.read_only: true` **and** either `prep.ref_committed_at` is more than 14 days old or `prep.head_divergence.ahead > 0`, per `${CLAUDE_PLUGIN_ROOT}/references/read-only-repos.md` §5. Present per affected repo. Neither agent accepts a parameter that points a read-only mount's scan at its working tree or at a branch — `code-scanner`'s `refresh.read_default_by_ref` reads only the default ref, and changes nothing on a read-only mount — so a user who genuinely needs the unmerged working tree says so through the harness's free-text option (§0), because scanning an unmerged tree is what caused this feature's original defect: released behavior cited from unreleased code.

A read-only mount is not a failure: the scan proceeds at `prep.scanned_ref` and does not use the `Refresh blocked` list, save where the mount's default branch cannot be told or git cannot read its files. This prompt exists only because the container cannot fetch, so refreshing the clone is an action only the user can take on the host.

The condition gates the prompt, so the `(Recommended — <why>)` reason annotation is well-formed under *The `(Recommended)` marker is unconditional*.
<!-- /part -->

<!-- part: version-line -->
## A recorded verdict names the version it was taken against

**The review cap assumes a fix cycle only removes defects, and a fix can introduce one.** Once the cap
is spent, the verdict on record can have been reached against a version of the artifact that is no
longer the one on disk: a reader meets a `PASS` beside a file the `PASS` never saw.

**Every command that records a review verdict states what that verdict was taken against**, and where
**any** edit followed it — a `MAJOR` fix applied inline, a decision the user settled at a finding's question, an escalation's manual fix notes, a deferred
finding written into the artifact, a style pass, a resumed verify step — the final report says so
plainly and names the edits. One line: *"`<verdict>` was reached before <the edits>, which followed
it; the current text has not been reviewed."*

**The line names by id what an edit changed in substance, apart from what it only reworded.** Where
an edit after the verdict changed what an identified item says — an `[AD#N]` decision or its Rule, a
contract row, a criterion or test case (`[Uxx]`, `[ACxx]`, `[TCxx]`), a PRD's `[FR#N]` or `[AC#N]` —
the line adds *"Changed in substance since: <each id>"*, and an edit that changed the substance of
text carrying no id names its section; an edit that changed only wording is counted among the edits
and listed nowhere else. A reviewer of the pull request then checks exactly those, and need not diff the whole artifact.

**The line also goes into the pull request of a specs-repository handoff, and into a session record.** A command that hands a reviewed artifact off in its specs-repository handoff puts the verdict in the handoff's `body_facts`, and the pull request is what a reviewer reads before merging: there the verdict carries this line, and every finding the run leaves open is listed beside it with its severity. A session record the command keeps (`/specify`'s `_session.md`, `/design`'s `_design-session.md`) records the verdict with the same line.

**Which commands this binds is a behavioural test, not a list**: a command records a review verdict, and
anything it does afterwards can change what that verdict was about — `/vuln` and `/upgrade`, which edit
through a resumed verify step, among them.

**Once the cap is spent, this is deliberately a reporting rule and not another cycle**, for every command, save that a command that dispatches `overlap-reader` — `/design`, `/specify`, `/update-spec`, `/create-prd`, `/update-prd` and `/create-ard` — first has it read, once, the edits answering the last review and the decisions settled at its questions (*The read after the last review*, which part `review` holds); that read is not a review and raises no cap. Raising the
cap has no fixed point, since each new review can find something the previous fix introduced; what
costs the reader is not the unreviewed edit but believing the verdict covers it. Where that read ran, the version line names it and the number of conflicts it returned, zero included, names each edit answering one of those conflicts as read by nothing further, and still says the verdict predates the edits. **Where no edit followed the verdict,
say that too**, so a clean run reads as checked rather than as unreported. A run whose verdict was
not `BLOCK` has not spent the cap. Two offers can follow such a review, each under a rule of its own that part `review` holds and that names the commands making it: *Findings a review leaves open — the offer to apply them*, which puts the residue to the user, and *Edits after a verdict that is not BLOCK — the unspent re-review*, which offers the re-review the cap still holds.
<!-- /part -->

<!-- part: review -->
## Findings a review leaves open — the offer to apply them

**A finding the gate does not fix is a defect the run knows of, and shipping it is the user's
decision, not the run's.**

**So, after each review the gate takes whose verdict is not `BLOCK` — the first review or the
re-review, or, where the command triages, one the run goes on from as from such a verdict at a
triage settle prompt's **Proceed** (`workflows-core:finding-triage` § When triage empties the
survivor set, § On re-review) — and before whatever follows it, where it leaves open at least one finding whose fix is only an edit, or, in a command of the asking set below, at least one whose fix needs a decision the run does not have, act on them once. Where at least one finding whose fix is only an edit is open, offer once to apply those:**

`choices: ["Apply them (Recommended)", "Go on without applying them — they stay in the final report and the pull request"]`

**The question's own text lists the findings, one numbered line per finding, from 1**, so that the last number is their count — its severity, where it is,
and what the edit would change — and says whether a re-review remains. It never points at a list
printed elsewhere ("listed above"): text a run prints before a question can stay in its thinking. **Left open** means not applied, not overridden and not dismissed; where the
command triages, a finding its triage marked unverified is never applied (`workflows-core:finding-triage` § The step), here as anywhere; and the re-review's offer carries every finding of the first
review still open beside its own, save one whose decision the user left open at its question, which is not put to them again. A free-text
answer naming some of the findings applies those.

**A last review that returned `BLOCK`, or stayed blocked, is followed by the same offer and the same questions in the commands that fix inline and in `/epics`**, once each of its BLOCKERs is settled by anything but *Cancel the whole run*.

- **Taken**, each edit is the orchestrator's own, read against what it overlaps (*An inline fix is
  read against what it overlaps*, below) before anything follows — save in `/implement` and `/fix`, whose
  orchestrators edit no source: there the edits are `review-fixer`'s — in `/implement`, after the first review in that
  review's one fixer pass and after the re-review in one pass more (its Phase 3B step 7); in `/fix`, in the fixer pass of the
  review round that made the offer, its capped review loop deciding whether a review follows (its Phase 6), with no unspent re-review offer after it. After the
  first review the unspent re-review offer (*Edits after a verdict that is not BLOCK — the unspent
  re-review*, below) follows, after the asking set's decision questions (next paragraph) too, so a
  re-review taken there covers the decisions settled at them as well; after the re-review no review
  follows, and the version line above names these edits, which a command that dispatches `overlap-reader` has it read first (*The read after the last review*, below).
- **Declined**, the findings stay open, listed in the final report and the pull request, as the
  option says.

**A finding whose fix needs a decision the run does not have is no edit, and the offer does not apply
it; one whose edit would change what the user settled**, a threshold, a limit, a name, **is such a
finding**. The **asking set** — `/create-prd`, `/update-prd`, `/create-ard`, `/specify`, `/update-spec`,
`/design` and `/epics`, each of which settles decisions of this kind with the user as it goes — puts each such finding to the user
in a question of its own, as *A decision a finding needs — one question per finding* (below) says:
after the offer is answered, whatever the answer, *Go on without applying them* included, since each
question carries its own *Leave it open*; and where no finding whose fix is only an edit is open, no
offer is made and those questions alone are asked. In the asking set the offer's own text says that
each such decision follows as a question of its own. Every other command — save `/fix`, which asks
about a `BLOCKER` or `MAJOR` its fixer defers as soon as it does (its Phase 6) — records such a finding where
*A finding left open is recorded in the artifact* (below) names the command, and
otherwise lists it in the final report and the pull request.

**Which edits were made since, a program says.** In a command that dispatches `overlap-reader`, copy the artifact to a temporary folder as soon as a review has returned, before anything answers it, and again before the first edit that settles a conflict of a read that can have a second: `d=$(command mktemp -d -t dw-round-XXXXXX) && command cp -- '<the artifact>' "$d"/ && printf '%s\n' "$d"`. Each list of edits, for an agent's `changed` and for the version line, then comes from two calls of `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/doc-check.py" '<the artifact>' --kind <its kind> --base '<the copy made for that round>'`: with `--replaced`, the text that each edit replaced, and with `--changes --max 2000`, whose lines ending `since the copy before`, what is new or gone. The source of each is the run's to add. Where a call exits other than 0, the run lists the edits itself, and says so.

**The offer is not a fix cycle and raises no cap**, and neither are the asking set's decision questions:
neither dispatches a review — `/implement`'s `review-fixer` pass after the re-review is no second fix
cycle, since no review follows it, and `/fix`'s offer joins a pass its capped review loop already allows — and what the cap allows after either is exactly what it allowed
before. Used by the commands that fix inline —
`/create-prd`, `/update-prd`, `/create-ard`, `/specify`, `/update-spec` (which acts on its verdict as
`/specify` does), `/design`, `/prd-proposal` and `/brd-proposal` — by `/epics`, whose orchestrator applies the offer's edits itself after its first
review and its one re-review, since `doc-fixer`, which takes its `MAJOR` findings whose fix is only
an edit, takes no `NIT` —
and by `/implement`, through `review-fixer`, after its first review and its one
re-review, never after its review of the Phase 3.5 delta, whose edits would follow its tests — and by `/fix`, through `review-fixer`, in each review round whose verdict is not `BLOCK` or which its Phase 6 (*Fix the survivors*) counts as not `BLOCK` for the offer.

### A decision a finding needs — one question per finding

**A finding whose fix needs a decision is the grill's to settle while the person is there, not the
final report's.**

**So a command of the asking set puts each finding whose fix needs a decision the run does not have
— where the command triages, a survivor of its triage — to the user, one question per finding:**

`choices: ["<option 1><recommended>", "<option 2><recommended>", "<option 3><recommended>", "Leave it open"]`

- **The question's own text names the finding** — its severity, where it is, and the decision it
  needs — and never points at text printed before it, for the reason the offer above gives.
- **The options are the reviewer's** for that decision; where the reviewer gives none, the run drafts
  the answers as its grill would. One to three are carried, so the array holds two to four options
  (§0); where there are more than three, the array carries the three likeliest, the question's own
  text lists them all, and a free-text answer may name one the array does not carry.
- **`<recommended>` resolves per showing**, as *The `(Recommended)` marker is unconditional* lets a
  placeholder resolve: to `(Recommended — <why>)` on the option the reviewer or the run recommends,
  or, where it would undo an answer the user gave, to `(Recommended — reverses your answer: <why>)`, as `core` says,
  and to the empty string on every other. Where neither recommends one, every placeholder resolves
  to the empty string and the question's own text says that no option is recommended.
- **The last option is always *Leave it open*.**

**Where the `[AD#N]` Rules of an ARD bind the document, `/design`, `/specify` and `/update-spec` have these questions read against them before the first is put**: write every one of them, each with its options, to a temporary file, and dispatch `overlap-reader` once, `caller` the Rule read of questions that are about to be put, `scope: rules`, `draft_path` that file, and the command's other inputs as its whole-artifact read passes them, `changed`, `first`, `covers` and `siblings` left out. A question that the reply names a Rule for quotes it (`core`, *A question that rests on an `[AD#N]` Rule quotes it*), and an option it names as a departure is offered as an ARD deviation alone, its label ending `(you'll be prompted for why)` before any mark, so that no hook takes it and the record gets its reason. `artifact_path` is the written artifact's path, and `none` only before the run's first write of it. A departure it returns outside these questions is settled as one of the whole-artifact read's is, save one in an item that this run did not change, which the final report names. The file is removed once the reply has been read. A command that keeps a run folder saves this dispatch under the id its review phase names, one for findings on the threat review included. In a live run two such questions went out without their Rule, and the user had to decide both points again. **Two more kinds of question are read so, before the first of them is put**: those that the conflicts of a read after a review lead to (*The read after a BLOCK's fix cycle*, *The read after the last review*, both below), and those on what a sibling Epic's document says (`workflows-core:sibling-epics` §5). In one live run a question of the first kind said that both its answers kept a Rule, and the re-review returned the one taken as a `BLOCKER`; in another, a proposal of the second kind departed from two Rules that the question did not quote. Where there is no such question, nothing is dispatched; where the dispatch fails, the run reads the Rules itself and says so in the question. **The run itself holds each option against the requirements**, before any of these questions is put and in every command that has a `prd.md` above its document: it reads there the live requirements that speak of the question's subject, those of another Epic among them, since the lists that a read gets hold this Epic's alone. An option that one of them rules out carries no mark, so that no automatic answer takes it, and says that it changes that requirement, by its id. In a live run a recommended option contradicted a criterion of the PRD, was taken with nobody asked, and only the last read found it.

A finding the command's triage marked unverified is never asked: it stays open, recorded where *A
finding left open is recorded in the artifact* names the command and otherwise
listed in the final report and the pull request, as any finding left open is.

An option, or a free-text answer that settles the decision, is applied as an edit, read against what
it overlaps (*An inline fix is read against what it overlaps*). A free-text answer that settles
nothing is asked once more, and a second that settles nothing is taken as *Leave it open*. In a
`BLOCK`'s fix cycle, which *A BLOCK review's other findings — folded into its fix cycle* says when it
reaches, that cycle's re-review covers it — `/epics`, whose fixes are `doc-fixer`'s, asks before it dispatches one; after a verdict that is not `BLOCK`, it is an edit
answering the verdict's findings, and the unspent re-review offer, made after these questions where
the cap still holds one, covers it where it is taken; after the last review the version line names
it among the edits the verdict predates, and a command that dispatches `overlap-reader` has it read first (*The read after the last review*, below). **Leave it open** leaves the finding open, recorded as *A
finding left open is recorded in the artifact* says for the command, and the run does not put it to the user again.

### A finding that stood before the run

In `/product-workflows:update-prd` and `/product-workflows:update-spec` each finding names its `Cause`: `edit`, with what was changed, or
`untouched`, which the document had before the run. One that names an edit, or no cause, is dealt with as this file says of every
finding, also where it is on text the run did not change.

**`untouched` is taken only where the comparison bears it out.** Before each dispatch, wherever the run has written to the document, the command makes
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/doc-check.py" '<the document>' --kind <prd or specification> --base '<the archived copy the run started from>' --changes --max 2000 >| '<a temporary file>'`,
and the brief names that file under `Changed since Base`. Where a line of it ending `since the copy before` names the item or the
section a finding is on, or an item the finding names, the finding is dealt with as one that names an edit. So is one on an open question
this run wrote or answered, which the list leaves out, and so is every one where the call exited other than 0.

**A `BLOCKER` that is `untouched` is asked about, never mended unasked**: the person came with another change. It is put to them as *A
decision a finding needs* (above) says, those that one edit or one answer mends together in one question, a departure from an `[AD#N]` Rule by its own question, before the fix cycle or,
from the re-review, before the escalation. The text says that it stood there before this run; where its fix is only an edit, that edit is the
one option beside *Leave it open*. No option of this question is marked. An answer is applied with the fix cycle's edits, or, after the re-review, as an edit that no
review follows. One left open is recorded as a finding that needs a decision is, whatever its fix, its line opening `Blocks: `, so that
the next run and `/dev-workflows:design` meet it as an open question. It stands under `Settled` in the re-review's brief, as left open, and
counts for no verdict any more, which is recorded as `<the reviewer's verdict>, <n> of its BLOCKERs from before this run and left open`: where no
other `BLOCKER` is left, the run goes on as after a verdict that is not `BLOCK`.

**Any other finding that is `untouched` is not put to the person at all**: who changes one line is not asked about the rest of the
document. It stands neither in the offer to apply findings nor in a question of its own nor among those to fold in, whether its fix
is an edit or needs a decision. It is recorded as *A finding left open is recorded in the artifact* says, and the run's summary, its
final report and the pull request name each, since nobody was asked: `<n> findings that stood before this run are open points now:`, and
beneath it a line for each, the severest first, `<severity> <place> — <the finding, in one sentence>`.
Each stands under `Settled` in the re-review's brief, as left open with nobody asked, and is written once. A finding on a citation that
`doc-check.py` names on the base too is that script's: it stands in the line `workflows-core:pre-lint` has for those, with their count, and
is written nowhere.

## Edits after a verdict that is not BLOCK — the unspent re-review

**A verdict that is not `BLOCK` spends neither half of the cap**, nor does a `BLOCK` the first triage
settle prompt's **Proceed** settles as not `BLOCK` before any fixer ran, so the no-fixed-point argument
above reaches neither. A run that edits the reviewed artifact in answer to such a verdict's
findings — a first review's findings the user chose to apply at the offer above, a decision one of them needed that the user settled at its question, or the fixer pass a command dispatches over them — still holds the cap's one re-review, and handing off without offering it ships edited text
unreviewed for no reason the cap gives.

**So, before the step that follows the review gate, offer it once** — the handoff in most adopters,
step 7.5 in `/implement`, whose tests still run on either answer:

`choices: ["Re-review the edited <artifact> once (Recommended)", "Go on without it — the report says the verdict predates the edits"]`

`<artifact>` is a bare noun phrase, with no leading article, that names what was reviewed — `prd.md`, `ard.md`, `specification.md`, `design.md`,
`proposal.md`, Epic drafts, pages, code change. The offer is made where all
three hold: the verdict was not `BLOCK`, or was settled as not `BLOCK` at a triage settle prompt's
**Proceed**, as *Findings a review leaves open — the offer to apply them* counts such a verdict; the
run has not re-reviewed this artifact; and an edit answering the verdict's findings followed it — or,
in `/design`, a change taken in from an input, or made for a sibling Epic's document, after the copies that review read were made (its Phase 6,
*Saved, where the run folder is open*). An edit of any other kind — a style pass, a resumed verify
step — stays under the reporting rule above and makes no offer.

- **Taken**, it is the cap's one re-review. In a command that dispatches `overlap-reader`, the edits made since the first review are read first, as *The read after a BLOCK's fix cycle* (below) says. Dispatch it as the command dispatches its re-review after
  a `BLOCK` — with the fixer's report as `claims_file` where the command passes one there — and
  triage it where the command triages its re-review (`workflows-core:finding-triage` § On re-review). A `BLOCK`,
  or, where the command triages, a review that **stayed blocked**, is handled as the command handles
  one after its fix cycle — its own `Review verdict BLOCK (unresolved after one fix cycle)` rule,
  which part `blocked` holds, or `/implement`'s stayed-blocked stop; any other verdict, or **Proceed** at a settle prompt,
  goes on to the step that follows the review gate, as after the command's own re-review, and none
  starts a fix cycle: a command that fixes inline, or `/implement`, puts its findings to the offer above — and a command of the asking set each decision one needs to its own question — whose edits no review follows, and every other reports them. The version line then names the re-review's verdict, and
  an edit after it falls back to the reporting rule above, the cap now spent — read first, in a command that dispatches `overlap-reader`, as *The read after the last review* (below) says.
- **Where it looks first, in `/product-workflows:update-spec` and `/product-workflows:update-prd`.** The re-review reads the whole
  document, since an edit can make a sentence far from it untrue, and is told what was edited. Before its first dispatch the command copies what that review reads:
  `d=$(command mktemp -d -t dw-reviewed-XXXXXX) && command cp -- '<the document>' "$d"/ && printf '%s\n' "$d"`.
  Before the re-review, one after a `BLOCK`'s fix cycle too, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/doc-check.py" '<the document>' --kind <prd or specification> --base '<that folder>/<the document's name>' --again >| '<that folder>/scope.txt'`,
  and the brief carries `Look first: <that folder>/scope.txt`, left out where the call exits other than 0 or printed nothing.
- **Declined**, the run goes on exactly as before, and the version line says the verdict predates
  the edits.

**It never raises the cap.** A run that went through a `BLOCK`'s fix cycle spent its re-review there,
and nothing here offers another; a `BLOCK` the first settle prompt's **Proceed** settled before any
fixer ran spent neither half, and is offered the re-review as above. **Which commands it reaches is a behavioural test, as above: a command whose cap
allows a re-review, whose verdict that is not `BLOCK` leads to the handoff without one, and which can
edit the reviewed artifact on the way.** The eight commands that fix inline edit it through the offer
above, and the seven of the asking set through their decision questions too; `/epics`, `/document`, `/docs-write` and `/docs-verify` dispatch `doc-fixer` over the findings — `/docs-verify` also `doc-writer`, over a finding on an answer's application, and `/epics` also folds a
finding's rewording in itself, under any verdict, where the user takes it for text they chose, and splits, at its last count, an Epic an *Epic size* finding named —
and `/implement` `review-fixer`, over the findings and over those the user applies at the offer above. The points `A finding left open is
recorded in the artifact` writes answer no finding, and make no offer. `/vuln` and `/upgrade` re-run their review after the `PASS WITH RECOMMENDATIONS`
fixer pass, spending the re-review there, so the offer never arises; `/fix`'s capped review loop decides its own rounds, so it makes none; `/docs-init`, `/docs-brand` and
`/docs-audit` cap at no re-review, so there is none to offer.

### The read after a BLOCK's fix cycle

**Before the re-review a `BLOCK`'s fix cycle leads to, a command that dispatches `overlap-reader` (`/design`, `/specify`, `/update-spec`, `/create-prd`, `/update-prd`, `/create-ard`) has it read the cycle's edits, once, in place of the inline read** (*An inline fix is read against what it overlaps*, below), since the re-review is the last one and would be spent on what the cycle itself wrote. `caller` names this read, and `changed` lists each edit of the cycle, one for a folded finding or a settled decision among them; the rest of the brief, and what becomes of its conflicts, is as the next section says, each settled before the re-review is dispatched and its edit read inline. An operational step is read inline all the same, since the agent reads no repository. **Each read by this agent is a dispatch of its own**, this one, the one below and the command's own ahead of the review; the agent of an earlier read is never sent a further message for it. A new one brings eyes that have not yet taken a sentence for right, and costs no more: over one long specification, the fourth and the fifth read of one agent cost about 1.2 times what its first reads did, since its whole history is stored anew each time.

**Where more than five edits settled the conflicts of this read, the agent reads those once more, before the re-review**, by the same brief, `changed` naming each with the text it replaced: such edits bring conflicts of their own. In a live run 22 conflicts were settled and read by the run alone, and both `BLOCKER`s of the re-review stood on text written for that. What settles a conflict of this second read goes to no agent; the re-review reads it.

**The unspent re-review, where the user takes it, has the same read ahead of it, the second one included**: over the edits made since the first review, `caller` the read before the unspent re-review. That re-review is the last one too, and in a live run it returned as a `BLOCKER` a contradiction that such an edit had brought in and the inline read had not seen. Where it is declined, nothing is read.

### The read after the last review

**Where the cap's last review — its re-review, whether after a `BLOCK`'s fix cycle or taken at the unspent re-review offer above — is followed by an edit applied at its offer to apply what it leaves open or in an escalation's manual fix notes, or by a decision settled at a finding's question, a command that dispatches `overlap-reader` (`/design`, `/specify`, `/update-spec`, `/create-prd`, `/update-prd`, `/create-ard`) dispatches it once more, before the handoff.** An edit answering the review's findings is one applied at the offer to apply what it leaves open, or an escalation's manual fix notes; an edit of any other kind — a deferral's note, a point *A finding left open is recorded in the artifact* writes, a style pass — makes no read, and the version line alone names it. The read comes once the questions that review led to are settled, and before any such point is written.

- **The brief.** `caller` is the read after the last review, and `scope` is `all`. `artifact_path` is the written artifact's path, never `none`. `changed` lists each of those edits made after that review — its id, or its section where it has none, and its source: `review` for an edit answering a finding, `decision` for a decision settled at its question. **It comes from a program, never from memory**: *Which edits were made since*, under *Findings a review leaves open*. The command's other inputs are those its whole-artifact read passes, each as that read passes it: `session_path` (on `/design` and `/specify` only), `spec_path` (on `/design` only), `covers` (on `/specify` and `/update-spec` only), `ard_paths`, `applicable_ard`, `do_not_read` and `first`. `/create-prd` and `/update-prd` make no such read, and pass `do_not_read` and `first` alone, as `/create-prd` Phase 4 gives them; nor does `/create-ard`, whose Phase 5 gives its brief.
- **Its conflicts.** One that a confirmed decision, a live requirement or an inherited `[AD#N]` Rule already decides, and none of the others says otherwise, or where one side is a plain error or two wordings of one outcome, is corrected and not asked by itself (`workflows-core:grilling-technique`, *Before the play-back, read what the part settles against what overlaps it*). No play-back follows this read, so all such corrections stand in one question, a line each with what settles it, save one that would undo, narrow or contradict an answer the user gave in person: that one is no correction, here and wherever corrections are made at once, and is asked at its own question, which quotes the answer and is marked as `core` says. The one question: `choices: ["Apply them as listed (Recommended)", "Take some one by one (you'll be prompted for which)"]`; after a `BLOCK`'s fix cycle, and before the unspent re-review, they are made at once and named at the run's next question. One that leaves a choice, an `uncarried` entry only where it is the person's by the specification's format, or where keeping the Rule would change what the user chose, is asked at its own question. A question that opens a decision a second time lists every situation the decision has to cover, each state an item can be in among them, and offers one rule for all of them. On `status: ERROR`, or a dispatch that fails, the orchestrator runs the read inline over the brief's inputs, as for its whole-artifact read, and the version line says the agent failed and why.
- **No loop.** After the last review, an edit answering one of this read's conflicts is not read again by the agent, and *An inline fix is read against what it overlaps*, which reaches an inline edit answering a review finding, does not reach it. **The run itself holds each such edit against the `[AD#N]` Rules that bind the document**, once, their text word for word and no agent dispatched, since an edit made last can bring in a departure that nobody then sees. One that departs from a Rule is corrected so that it keeps it, or asked about as a conflict that leaves a choice. The version line names each such edit as read by nothing further, this look aside.

**Where the unspent re-review was declined**, the cap was never spent and no such read follows: the version line says the verdict predates the edits, as before, since the person chose to go on without a review. **A command that dispatches no `overlap-reader`** reports the edits after its last review under the version line alone, as before.

## An inline fix is read against what it overlaps

**A fix edits a few places in an artifact and leaves the rest unread, and the rest is where its new
defects land**, which then spend the one re-review.

**So every inline edit that answers a review finding is read against everything that overlaps it, in
the artifact and among the `[AD#N]` Rules it inherits, and an operational step against what it acts
on, before the step that follows it** — a `BLOCK`'s fix cycle before its re-review (by
`overlap-reader` in a command that dispatches it: *The read after a BLOCK's fix cycle*), a finding the
user chose to apply at the offer above, or a decision they settled at its question, before the
re-review offer or the handoff, and an escalation's manual fix notes before the handoff, which no
review follows at all:

- each requirement the edit adds or changes — a criterion, a test case, a scope line, a story, a
  decision's Rule, a cost line — is read against everything that overlaps it, in its own section and
  across the others, as `workflows-core:grilling-technique`'s *What a requirement overlaps* lists
  it: its condition, the class its term splits, what it imports and what imports it, its trigger's other outcomes, its place on
  a path, and the inherited `[AD#N]` Rules, each kind listed before it is read;
- each operational step the edit adds or changes — a restart, a delete, a scale, a migration, a
  bootstrap, run against a deployed system — is read against everything its selector reaches in the
  deploy files of the repositories the run grounded in, stateful workloads and containers with side
  effects included: a restart by namespace reaches the databases in it;
- each test case the edit left alone is read against every criterion the edit changed, since a
  criterion can forbid a step a test case written before it still takes;
- a pair that gives one condition two outcomes, or a test case whose step a criterion now forbids,
  is fixed in the same pass; where fixing it needs a decision the run does not have, it is put to the
  user one question at a time, as the grill asks.

This is the orchestrator reading its own edit; it is not a review, and it neither spends nor adds to
the cap.

Used by the commands that fix inline — `/create-prd`, `/update-prd`, `/create-ard`, `/specify`,
`/update-spec`, `/design`, `/prd-proposal` and `/brd-proposal` — at their own fix steps, and by `/epics` at the
edits it makes itself — on the offer to apply what a review leaves open, and for a decision a finding needed —
and, before a re-review, at every edit of the cycle, `doc-fixer`'s among them.

## A finding left open is recorded in the artifact

**The final report is read once, by whoever ran the command; the next phase reads the artifact. So
every finding the run leaves open is also written into the artifact**, as a point still to settle that
names the finding and, where it puts one in doubt, the requirement: one the user did not have applied,
one whose decision they left open, a deferred `BLOCKER`, and, where the command triages, one its triage
marked unverified, with `unverified` beside it. One they overrode is settled; a note whose Fix asks for
neither an edit nor a decision is none; and a point that stands there already is not written twice. It
stands where the artifact keeps its open points:

- `specification.md` — a finding that needs a decision as a `- [ ]` item under the `Open questions`
  sub-heading of the stage it concerns, at the depth `product-workflows:specification-format` fixes for
  that stage, with the header's `- **Open questions**: N` count updated; one that needs only an edit, and
  each deferral, as one plain `- ` bullet under `## Refinement notes`, which counts as no question and
  which `/update-spec` offers as an item to change;
- `ard.md` — an entry under `## Open questions`;
- `prd.md` — a `- [ ]` line (`references/prd-format.md` § Adapt-in menu) under
  `## Assumptions & open questions`, adding that adapt-in section where a hybrid or full PRD does
  not carry it yet. A PRD on the lean profile — `/create-prd`'s kept `--lean`, or the profile
  `/update-prd` infers from the sections present — has no such cluster, so there the final report
  alone carries it. On the BRD route, `/create-prd` also puts each finding that needs a decision
  through its Phase 3 triage of a gap the grill cannot close, on any profile, so one only the customer
  can settle becomes an `[AS#n]` in `decisions.md` and reaches the customer through `/brd-package`;
  `/update-prd` records no decision and no assumption, so it writes the PRD entry alone;
- `epic.md` — a finding that needs a decision as an inline `[NEEDS CLARIFICATION: <question>]` marker at
  the point in the Epic it concerns (`product-workflows:epic-writer`, *Uncertainty markers*), within that
  section's cap of three per Epic, counting the markers the Epic already carries, the open slots going
  to the highest severity first, then in the order the review listed them; every other one, a finding
  past the cap among them, as a plain bullet under `## Refinement notes`, the final report naming the
  Epic as under-specified where the cap left one out;
- `design.md` — a line under `## Risks & mitigations`, a section added where it is absent,
  `- Left open by the review: <the finding> — <what would settle it>`, never a `- [ ]`, which would
  block its handoff.

**It is written after the last review the run takes** — once the offers, the decision questions and the
unspent re-review offer are settled and any re-review they led to has returned, immediately before the
handoff — so no review of this run is spent on it. **A command of the asking set puts each decision to
the user first** (*A decision a finding needs — one question per finding*). Writing one is an edit after
the verdict, which the final report names under `A recorded verdict names the version it was taken
against`; it answers no finding, so it makes no re-review offer. An Epic's marker is asked again
wherever the Epic is next read: by `/specify`'s grill, by an Epic-level `/create-ard`'s where it is an
architecture decision, and by a later `/epics` run on the Epic, whose reviewer holds one left
unresolved as a `BLOCKER`. Used by the asking set, `/update-spec` recording as `/specify` does.

## A BLOCK review's other findings — folded into its fix cycle

**A `BLOCK` review seldom carries its BLOCKERs alone. So, where a command that fixes inline — `/create-prd`, `/update-prd`, `/create-ard`, `/specify`,
`/update-spec`, `/design`, `/prd-proposal` and `/brd-proposal` — has a review return `BLOCK` and go to its fix cycle,
ask once, before the fix cycle starts, where that `BLOCK` review also leaves open at least one
`MAJOR`, `MINOR` or `NIT` finding whose fix is only an edit, or, in a command of the asking set
(*Findings a review leaves open — the offer to apply them*), at least one whose fix needs a decision
the run does not have:**

`choices: ["Fold them into this fix cycle (Recommended)", "Fix the BLOCKERs only — the rest wait for the re-review"]`

Where the command triages, a finding counts only as a survivor of its triage: one the triage
marked unverified never counts, and is never listed or folded in.

The question's own text lists the findings as *Findings a review leaves open — the offer to apply
them* says its own question does: one numbered line per finding, with its severity, where it is and what the
edit would change. A finding whose fix needs a decision the run does not have is listed too, marked
as needing one, with the decision it needs in place of the edit; in the asking set, the text says
that each such decision is put as a question of its own in this fix cycle on *Fold*, and otherwise
waits for the re-review.

- **Fold them into this fix cycle** — each finding whose fix is only an edit is applied in the same
  fix cycle as the BLOCKER fixes, read against what it overlaps (*An inline fix is read against what
  it overlaps*), so the one re-review covers it. A finding whose fix needs a decision is no edit: a
  command of the asking set puts each to the user in this fix cycle, one question per finding, as
  *A decision a finding needs — one question per finding* says, and applies each answer with the
  fixes, so the one re-review covers it too; every other command — `/prd-proposal` and
  `/brd-proposal` — leaves it open, as *Findings a review leaves open — the offer to apply them* says
  of such a finding.
- **Fix the BLOCKERs only** — the findings stay open and wait for the re-review: its offer carries
  them where it makes one, as *Findings a review leaves open — the offer to apply them* says of every
  finding of the first review still open, and in the asking set that rule puts each finding that
  needs a decision to its own question after the re-review, whether or not an offer is made.
  Elsewhere, a finding that needs a decision makes no offer on its own; it is recorded where *A
  finding left open is recorded in the artifact* names the command, and
  otherwise listed in the final report and the pull request. A re-review that returns `BLOCK`, or
  stays blocked where the command triages, is followed by both once its BLOCKERs are settled.

A free-text answer naming some of the findings folds those in, and leaves the rest open.

**It is not the offer to apply what a review leaves open** — it follows a `BLOCK`, never a verdict
that is not — **and it raises no cap**: what it folds in is applied in the fix cycle the cap already
allows and is checked by that cycle's one re-review. `/epics`, `/document`, `/implement` and `/fix` are
outside it, since their `BLOCK` path dispatches a fixer: it takes the BLOCKERs with the `MAJOR`
survivors — in `/epics` the `MAJOR`s whose fix is only an edit — and `/implement`'s and `/fix`'s `review-fixer` the `MINOR` ones too, and the rest go where each command
says — to the re-review's offer in `/epics` and `/implement`, to the offer of the round that raised them in `/fix`, and to Phase 9's `### Deferred items`
in `/document`.
<!-- /part -->

<!-- part: blocked -->
## Review verdict BLOCK (unresolved after one fix cycle) — commands that fix inline

**Where the run can draft the fix, the question offers the draft at once**, its own text holding the finding, the draft, and that `cancel`, typed as the answer, ends the run:

`choices: ["Fix it as drafted (Recommended)", "Fix it another way (you'll be prompted)", "Defer to a follow-up issue (record in the final report)", "Override and accept the finding (you'll be prompted for the rationale)"]`

**A `BLOCKER` whose fix needs a decision the run does not have gets no draft**, since a draft would take that decision for the user. Its question names the decision and the options the finding names, and recommends none:

`choices: ["Provide manual fix notes (you'll be prompted)", "Defer to a follow-up issue (record in the final report)", "Override and accept the finding (you'll be prompted for the rationale)", "Cancel the whole run"]`

Used by the commands that fix their own reviewer's findings inline, with no delegated writer — `/create-prd`, `/update-prd`, `/create-ard`, `/specify`, `/update-spec`, `/design`, `/prd-proposal` and `/brd-proposal` — when the one re-review returns `BLOCK`, whether it followed a `BLOCK`'s fix cycle or was the unspent re-review offered after a verdict that was not (*Edits after a verdict that is not BLOCK — the unspent re-review*); for `/prd-proposal` and `/brd-proposal`, which triage their re-review, when the review stayed blocked (`workflows-core:finding-triage` § On re-review). The other six do not triage their re-review, so their re-review's `BLOCK` verdict itself is what takes this rule.
Escalate per unresolved BLOCKER individually. **The draft** is notes the run writes from the finding's suggested fix and the artifact, as *Manual fix notes — the run drafts them* describes them; that section's own picker is not shown here. "Fix it as drafted" → the draft is that BLOCKER's manual fix notes. "Fix it another way" and "Provide manual fix notes" → ask for them in one plain-text question, whose first line says that the run waits for the notes and does nothing until they arrive. Apply the notes inline in one bounded pass, with no further re-review, reading them first per `An inline fix is read against what it overlaps` and, in a command that dispatches `overlap-reader`, once more as *The read after the last review* says. "Defer" → record the finding as deferred in the run's final report, and in the artifact as *A finding left open is recorded in the artifact* says. "Override" → ask for the user's rationale in plain text and record the finding, with it, in the run's final report. "Cancel", chosen or typed, aborts the run.

**Then the other findings**: once each BLOCKER is settled by anything but *Cancel*, the offer and the questions of *Findings a review leaves open — the offer to apply them* follow for the rest.

### Manual fix notes — the run drafts them

**A bare request for notes reads as a run still at work. So the option drafts before it asks, one BLOCKER at a time.** What follows is `/epics`', `/document`'s, `/docs-write`'s and `/docs-verify`'s; a command that fixes inline offers its draft in the escalation's own question (above). The escalation asks about each
unresolved BLOCKER on its own, so the drafted-notes question is asked straight after a BLOCKER's
*Provide manual fix notes* answer and carries that BLOCKER's draft alone: notes the run drafts from the
finding's suggested fix and the artifact, in the question's own text, never in text printed before
it, for the reason *Findings a review leaves open — the offer to apply them* gives for its list:

`choices: ["Apply these notes (Recommended)", "Write my own notes (you'll be prompted)"]`

This picker is the prompt *Provide manual fix notes (you'll be prompted)* promises, the one exception
§0's *A selection carries no text* names; *Write my own notes* asks that rule's plain-text question.

- **Apply these notes** — the draft is that BLOCKER's notes.
- **Write my own notes** — the run asks for them in plain text, and the prompt's first line says
  that the run waits for the notes and does nothing until they arrive.

A free-text answer to the picker is that BLOCKER's notes.

**A BLOCKER whose fix needs a decision the run does not have gets no draft** (as a BLOCKER
`doc-fixer` deferred with `Stop condition flag: NEEDS HUMAN` in `/document`, `/epics`, `/docs-write` or `/docs-verify` does), since a
draft would take that decision for the user. The run drafts nothing and asks in plain text, as §0
asks: the prompt's first line says that the run waits for the notes and does nothing until they
arrive, and the prompt then names the decision the notes must settle and the options the finding
names, recommending none.

Everything after is unchanged: the notes are applied in one bounded pass, with no further re-review — applied through `doc-fixer` in `/epics`, `/document` and `/docs-write`, and in `/docs-verify` through the agent the finding belongs to — `doc-writer` for a finding on an answer's application, `doc-fixer` for any other — as their commands say.

## Review verdict BLOCK (unresolved after one fix cycle) — /document

`choices: ["Provide manual fix notes (you'll be prompted)", "Defer to a follow-up issue (record in Phase 9 report)", "Override and accept the finding (you'll be prompted for the rationale)", "Cancel the whole run"]`

Used in `/document` Phase 7 at either of two points: when `doc-fixer` returns `Stop condition flag: NEEDS HUMAN` — it deferred a BLOCKER as needing a human decision, so no re-review runs — or when the review stayed blocked (`workflows-core:finding-triage` § On re-review).
Escalate per unresolved BLOCKER individually. "Manual fix notes" gets the BLOCKER's notes as
*Manual fix notes — the run drafts them* says. "Override" asks for the rationale in plain text, which
`/document` records with the finding in `### Deferred items`. `/docs-workflows:docs-write` escalates at
the same two points (its Phase 8), and `/docs-workflows:docs-verify` at them and wherever a finding needs more than a rewording, which no agent makes on a page being verified (its Phase 9), each with a list of its own, which its command holds, since this one's
*Defer* names `/document`'s report and a unit deferred there is not committed.

## Review verdict BLOCK (unresolved after one fix cycle) — /epics

`choices: ["Provide manual fix notes (you'll be prompted)", "Defer to a follow-up issue (record in Phase 9 report)", "Override and accept the finding (you'll be prompted for the rationale)", "Cancel the whole run"]`

Used in `/epics` Phase 7 at either of two points: when `doc-fixer` returns `Stop condition flag: NEEDS HUMAN` — it deferred a BLOCKER as needing a human decision, so no re-review runs — or when the review stayed blocked (`workflows-core:finding-triage` § On re-review).
Escalate per unresolved BLOCKER individually. "Manual fix notes" gets the BLOCKER's notes as
*Manual fix notes — the run drafts them* says. "Override" asks for the rationale in plain text, which
the Phase 9 report records with the finding. "Defer" means the finding goes
into an Epic-refinement note in the draft itself (appended as a
`## Refinement notes` section, one plain `- ` bullet per finding) in addition to the Phase 9 report;
a deferred finding whose fix needs a decision also becomes a marker in the Epic (*A finding left
open is recorded in the artifact*). The other findings follow as in the commands that fix inline.

**One kind of BLOCKER never comes to this list**: one on what the Epics wait for — a circle, a line that
leaves a wait open, or that neither was checked. `/epics` puts it to the user as a question of its own
(its Phase 7), at either point and on every other re-review, and it is settled there: no notes are drafted
for it, and it is never deferred or overridden.
<!-- /part -->
