# Progress-aware Epic picker — Shared Reference

How an **Epic-unit** command chooses which Epic to work on when it was given a PRD folder rather than
an Epic folder. Extracted from the retired tracker-input front-end, which owned it only because that
front-end happened to be where key classification lived; nothing about the pattern was ever
tracker-specific.

**Consumed for the Epic pick itself by** `/specify`, `/design`, `/implement` and `/dev-workflows:fix`. **No PRD-level command
makes that pick**: `/epics`, `/document` and `/release-notes` operate on the PRD as a whole and must keep
working for a PRD with no Epics at all.

**A second, larger set consumes the *picker rules* without making that pick, and this file used to deny
it existed**: every command or reference that builds a picker from a listing of its own —
directories, repositories, waiting files, drafts, components, slices, ledger rows, or a PRD's Epics
for some other purpose than choosing the unit to work on — and cites *The cap*, some of them the
auto-select-at-one and typed-answer rules too. Several resolve no PRD folder at all,
so *PRD-level commands never use it* was true of the Epic pick and false of the file. **This set is
described rather than listed**, because a list of its members went stale twice as members joined.
**Re-derive both sets** with `grep -rl epic-picker plugins/*/commands plugins/*/agents plugins/*/references`,
reading each hit for which of the two it is, if either: the paragraphs a change to the
`AskUserQuestion` arity constraint would touch — *The cap*, its remainder option's description, and
the rule resolving a typed answer against the items listed — are read by every member of either set,
not only by the commands named above.

## The picker

Given a resolved `PRD-` folder (`workflows-core:addressing` §3) and no Epic in the address:

1. **Enumerate the `EPIC-` folders directly under it.** A directory listing — the tree *is* the
   hierarchy, so there is nothing to read and nothing to import. **Each name the listing prints is
   held to `workflows-core:addressing` §2's class before any command is built from it** — checked as
   text for a `'`, then with that section's program, or in one call with the listing, `Skill(skill: "workflows-core:address", args: "")` for `children` — and a folder outside it that may be an Epic
   folder is named by its position, with its remedy, and left out of the picker, as §2's *A folder
   refused by its name* says, `<P>` the PRD folder's path; the count below is of the folders in the
   class. A command lists only the Epics it
   can act on where its own rule says so: `/design` those whose `specification.md` is on the default
   branch (in its folder, on a specs tree that is no git repository), counting the rest (`/design`
   Phase 0 step 4), and `/implement` those whose `specification.md` and `design.md` both are (in its
   folder, on a specs tree that is no git repository), counting the rest and naming each with what it needs
   first (`/implement` Phase 0), and `/dev-workflows:fix` those whose `implementation.md` holds at least one
   block (`references/implementation-format.md` §1), the only units it fixes (its Phase 0, which also says
   when it puts one Epic or none to the operator, and stops where none holds one). The branches below count the Epics the command lists.
2. Branch on how many there are:

- **The address named an `EPIC-` folder** → no picker; proceed for that Epic.
- **Exactly one `EPIC-` folder** → no picker; auto-proceed for it, and emit a one-line notice saying
  which, so an auto-selection is never silent — save where the command's own policy asks instead:
  `/implement` puts that Epic and one broad PRD-level slice to the operator where the PRD folder
  holds its own `specification.md` and `design.md` on the default branch, the broad slice `/design` designs as one unit
  — never on a multi-component PRD, where the flat `specification.md` is a requirements source and no slice (`${CLAUDE_PLUGIN_ROOT}/references/components.md` §3) —
  and asks whether to implement the one Epic again where it already holds an implementation record (`/implement`
  Phase 0); and `/specify`, on a multi-component PRD with no PRD-level `specification.md`, puts that Epic and the broad PRD-level spec to the operator, the spec recommended (`/specify` Phase 2).
- **Two or more** → render the picker, one row per Epic: its marker, its `key` (read from the
  folder's frontmatter per §4, never parsed from the directory name) and its title — **capped at four
  options, see *The cap* below**.
- **None** → the command's own no-Epics policy — typically: split with `/product-workflows:epics` first,
  after landing the PRD where its `prd.md` is not on the default branch, since `/epics` stops on one
  the default branch does not hold (`/product-workflows:epics` Phase 0), or author one broad
  PRD-level artifact. Where a command that lists fewer Epics than the folder holds lists none, its
  own Phase 0 says what it does: `/implement` takes its broad PRD-level slice, with a notice, where
  it offers one — asking first where the slice already holds an implementation record — and
  otherwise stops on the first Epic it left out.

## The marker, and where it comes from

**Each command supplies its own done-predicate, and the predicate is a file in the Epic
folder** — never a status somebody declared — save for an Epic the run itself has finished (*An Epic
this run has finished*, below):

- **○ not started** — neither the command's output artifact nor its resume file is there → selectable.
- **◐ in progress** — a resume file or a draft of the artifact exists, and no finished one → selectable as a resume;
  or one that is finished and not handed off → selectable, for its handoff.
- **● done** — the artifact is there, finished → shown greyed and not default-selectable; selecting it does what
  the command's own ● rule says — `/specify` rewrites the specification behind an archive, and stops on a
  published one. For `/implement` and `/dev-workflows:fix` the artifact is a record — an `implementation.md` holding at least one
  block, never a file holding only its heading (`references/implementation-format.md` §1).

**Finished, or a draft — one test, three answers.** A command that writes its document before its run
is over leaves one behind wherever the run stops, so the file alone does not say that the work is done.
This test reads a document its command stamps with a lineage record
(`${CLAUDE_PLUGIN_ROOT}/references/document-lineage.md` §5 step 2). Its answer is the first of these
that holds:

1. **A draft** — the folder's copy carries no `upstreams:` in its frontmatter. The stamp is the run's
   last write to it, and `/create-prd`'s, `/specify`'s, `/update-spec`'s and `/design`'s first write over an
   earlier copy leaves that block out, so a rewrite that stopped half way is a draft too. **A copy without it that carries
   `unfinished: true` is a draft wherever it stands but on the default branch**, on a branch of its own prefix too: those commands write
   that mark with the same first write, and the stamp takes it out (`${CLAUDE_PLUGIN_ROOT}/references/document-lineage.md` §1). What the default
   branch holds somebody merged, and the check of the chain above it says that it is unfinished (§6 step 3 there). Any other copy without
   `upstreams:` is no draft where it was
   written before the record existed or was handed off as it stands, which is one of these:
   - the default branch's, now (`${CLAUDE_PLUGIN_ROOT}/references/phase-handoff.md` §3.2, *Worktree
     matches the ref*) or at an earlier commit, by the read below with that branch's ref in place of
     `--remotes=origin`, which then prints `held`;
   - HEAD's, of a document whose copy on the default branch carries none either;
   - one that a branch of the document's own handoff prefix (`prd/`, `spec/`, `design/`), local or on
     `origin`, holds, by the read below with `--branches='<prefix>*' --remotes='origin/<prefix>*'` in
     place of `--remotes=origin`: a handoff follows the stamp, and the commands a stop prints to rename
     an old file commit it there, so `require-on-main` names that branch and its pull request. Not
     where a copy of the document has carried a record before, since a later one without it is a
     rewrite that stopped: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" log -1 --format=%h -G'^upstreams:' "<default-ref>" --branches='<prefix>*' --remotes='origin/<prefix>*' -- './<path>' 2>/dev/null`
     prints a commit then.
2. **Finished, not handed off** — the folder holds the document, the specs tree is a git repository, and
   no ref of `origin` holds the document as it stands on disk, or, where it has no `origin`, no local
   branch does: it was never committed, its commit was never pushed, or it was
   changed since. This prints `not held`, `<path>` being the document's, relative to `$SPECS_PATH`:

   ```bash
   b=$(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" hash-object -- '<path>' 2>/dev/null) && o=$(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" log --remotes=origin --full-history -m --root --raw --no-abbrev --no-renames --format= -- './<path>' 2>/dev/null) && case "$o" in *" $b "*) echo held;; *) echo 'not held';; esac
   ```

   Where there is no `origin` (`git -C "$SPECS_PATH" remote get-url origin >/dev/null 2>&1` fails),
   `--branches` stands in place of `--remotes=origin`. It reads the history of those refs and not their tips alone, so a document whose branch was merged and
   deleted reads `held` after the default branch has changed it again. Any exit but `0` is no answer: say
   that git could not tell, and take the document as not handed off, since a handoff made again finds
   what is left of it.
3. **Finished** — every other one, a document only the default branch holds among them. A specs tree that
   is no git repository has nowhere to hand a document off to, so there every
   document that is no draft is simply finished, and nothing asks about its handoff.

Where the command stamps nothing — on a PRD folder outside the specs repository's work tree — the file's
presence decides.

**The second answer leaves only the handoff.** The stamp comes before the handoff's question, which can
wait for hours, and a push can be refused after it. So the row is ◐ and says *finished, not handed off*,
and the next run on it offers that handoff and recommends no rewrite. A handoff the user declined, to
handle git themselves, reads the same until they push it, or, where there is no `origin`, commit it. So
does a document another command (`/design`, `/implement`, `/conformance`) has written notes into since,
until those are pushed, or, where there is no `origin`, committed; a handoff made here carries those
notes with it.

**An Epic this run has finished** — its handoff offered, whatever the answer, in a command that has a
*Next Epic* loop — is ● whatever the checkout holds, since the branch the next Epic's handoff cuts can take
its files out of the working tree. That loop's picker leaves it out, and any option that takes no Epic
with it; `/specify`'s and `/design`'s *Next Epic* sections say how the loop ends.

`/implement` shows ○ and ● alone: it lists only Epics whose `specification.md` and `design.md` are on
the default branch, and no file in an Epic's folder marks one of its runs under way, so it has no ◐
(`/implement` Phase 0). `/dev-workflows:fix` shows ● alone: it lists only Epics holding an implementation
record, and recommends none (its Phase 0).

Default cursor on the first actionable row, in-progress before not-started.

## The cap

`AskUserQuestion` renders at most four options (`${CLAUDE_PLUGIN_ROOT}/references/escalation-rules.md`
§0), and this picker is built from a directory listing — so a PRD with five Epics overflows it, and a
`/specify`, `/implement` or `/dev-workflows:fix` run that appends its own option overflows at four. A picker that is one
row per Epic is a picker that stops working on a perfectly ordinary PRD, which is why this is part
of the picker rather than advice beside it.

**Print every Epic as prose above the prompt** — marker, key and title, one line each, in the
ordering above — because a greyed ● row reads better there than in an option. **The picker does not
depend on that list being seen, though**: what guarantees that every Epic is named is the remainder
option's description, below, which the dialog shows whatever else the run prints. **Where the Epics
and the option the command adds, if any, fit in four, the array carries them all**, and the prose
list is still printed. **Otherwise the cap applies**: the array carries **at most three Epic rows plus
one remainder option**, fewer Epic rows where the command adds its own option (below). **The
remainder option is always the array's last option, after any option the command adds**, so the
operator who finds no row for the Epic they want looks in the same place in every picker. **A row's
label shows the Epic's bare `key`**, as *The picker* reads it from the frontmatter, never the
folder's `EPIC-` prefix, and the prose list shows the same. **The
remainder option is labelled `Another Epic (you'll be prompted for its key)`, and its `description`
names every Epic the array leaves out** — marker, key and title each, in the picker's order, after
`Not shown as an option:` — because `AskUserQuestion` renders each option's description under its
label, so an Epic the array leaves out reaches the user even where the prose list was never
printed. Five Epics, with no option added:

    Epics under PRD-ACME-77 orders:
      ◐ ACME-77-02  order intake       (in progress)
      ○ ACME-77-03  billing hand-off
      ○ ACME-77-04  tax rules
      ○ ACME-77-05  refund path
      ● ACME-77-01  catalogue sync     (done — selecting it does what the command's ● rule says)

    choices: ["◐ ACME-77-02 order intake (Recommended)", "○ ACME-77-03 billing hand-off", "○ ACME-77-04 tax rules", "Another Epic (you'll be prompted for its key)"]
    description of the last option: "Not shown as an option: ○ ACME-77-05 refund path; ● ACME-77-01 catalogue sync (done)"

Choosing the last option asks for the key in plain text, and a key typed straight into the
harness's free-text option is taken as given (`${CLAUDE_PLUGIN_ROOT}/references/escalation-rules.md`
§0, *A selection carries no text*); either way the run first reads the typed token with `read-key`
(`Skill(skill: "workflows-core:address", args: "")` for `read-key`, `workflows-core:addressing` §1), so that `EPIC-ACME-77-05` and `ACME-77-05`
both yield the key `ACME-77-05`, and then resolves that key **against the keys the picker listed** —
the array's rows and the remainder option's description — never by parsing one out of the answer.

**The description rule binds every picker built from a listing, not only this one** — every member
of the second set above. No option of such a picker points at "the list above" or leans on a set
named only in prose. Its remainder option is labelled `Another <item> (you'll be prompted for <what
it asks>)`, and its `description` names every item the array leaves out, each as the prose list
shows it and in the prose list's order, after `Not shown as an option:`. An option that stands for a
set rather than one item — *all of them*, *these N*, *the proposed set*, *confirm this set* — names
every item of that set in its `description`, and so does an option that asks for names from it —
*name the ones to include*, *adjust the list*, *a different set* — each in the prose list's order.
A typed answer is resolved against the items the picker listed, the descriptions' included, never
parsed out of the answer. **The question's own text may name the set instead of each option's
`description`**, where several options turn on the one set or the set is the question's whole
subject, as `${CLAUDE_PLUGIN_ROOT}/references/next-phase-offer.md`'s *overflow rule* names in its
step 3 the routes an array leaves out; either way the set is named where the dialog shows it, never
only in prose printed before the prompt. **A question over a set the run itself produced** — a
review's findings, the failures a check left, the follow-up tasks a read-back found — names that set
as its own rule says, where the dialog shows it (`${CLAUDE_PLUGIN_ROOT}/references/escalation-rules.md`'s
*Findings a review leaves open — the offer to apply them*, for a review's findings, and
`${CLAUDE_PLUGIN_ROOT}/references/followup-emission.md` §7, for a follow-up preview), and, where no
rule says, in the question's own text; a rule that names the set only in prose printed before the
prompt does not meet this.

**In the Epic pick, the first actionable row carries `(Recommended)`**, whether or not the cap
applied: the row the default cursor lands on (*The marker, and where it comes from*), ◐ before ○, as
the example's first row does. This rule binds the Epic pick only; a picker of the second set marks
by its own command's rules. A command's own rule recommends something else, or nothing, in four
places, two per command, and wins there. `/specify`, on a multi-component PRD with no PRD-level
`specification.md`, recommends the broad PRD-level spec, wherever it offers one — over the one Epic in its one-Epic question
and over every Epic row in this picker (`/specify` Phase 2). `/implement` recommends nothing wherever
its broad PRD-level slice stands beside the Epics — in its one-Epic question and in this picker alike,
which is where the PRD folder holds its own `specification.md` and `design.md` on the default branch
and the PRD is not multi-component (`/implement` Phase 0) — since which unit the run implements is
the operator's to say. **Where every Epic row is ●, nothing is actionable and no Epic row carries the marker**, nor
does any option save `/specify`'s broad spec where its rule above recommends it: say so in the
question's own text (`${CLAUDE_PLUGIN_ROOT}/references/escalation-rules.md`,
*When no option is safe to recommend*).

**A command that adds its own option to this picker counts it against the four.** `/specify`
appends *"Author one broad PRD-level spec instead"* to a run's first picker, whatever the PRD holds —
it is the command that authors the spec — and to none its *Next Epic* loop renders, so up to three Epics fit beside it, and with four or more
its array carries at most **two** Epic rows plus that option plus the remainder option. `/implement` appends *"Implement one broad PRD-level slice
instead"* **only where the PRD folder holds its own `specification.md` and `design.md` on the default branch and the PRD is not multi-component** (`${CLAUDE_PLUGIN_ROOT}/references/components.md` §3), the same condition its
one-Epic branch above carries, so, where the Epics and that option do not fit in four, its array carries at most **two** Epic rows where it appends that option and at most **three** where it does not, the freed row going back to the Epics. The added
option is never the one the **cap** drops: it is the alternative to picking any Epic at all, and a
picker that hides it to fit forces a choice the command means to leave open. `/implement`
withholding it is a different thing and not an exception to that — where the PRD folder lacks either
file on the default branch the slice is a unit its gate would stop on, and on a multi-component PRD the flat file is a requirements source its Epics are built from rather than a unit, so in neither case is there a choice to leave open. `/dev-workflows:fix` appends its PRD-level slice only where the PRD folder's own `implementation.md` holds a block (its Phase 0), counted against the four as `/implement`'s is, and recommends neither it nor any Epic row, every row it lists being ●.

**Reading the artifact rather than a declared status is the point, not an accident of the rewrite.**
A status is a human's claim about the work and can lag it — which is why the version of this picker
that read one had to print the raw status text beside each row as a hedge. A file, and the record
stamped in it, is either there or not.

**A command whose done-predicate artifact does not exist yet shows the markers it can support and
says which it cannot.** Claiming ● on a signal the tree cannot supply is worse than a shorter legend.
Every consumer's artifact exists today — `/specify`'s `specification.md`, `/design`'s
`design.md`, `/implement`'s and `/dev-workflows:fix`'s `implementation.md` — and each shows every marker its listing can reach:
all three for `/specify` and `/design`, ○ and ● for `/implement`, whose listing leaves no state
for ◐ to mark, and ● for `/dev-workflows:fix`, whose listing holds only units already built (*The marker, and where it comes from*, above). So this is a rule for the next command
that adopts the picker, not a live caveat.

## What the picker does not do

**One Epic per invocation, with no "next Epic?" loop where the command's own work is heavy.**
`/implement` and `/dev-workflows:fix` are explicit about this — code-writing is branchy, so each run targets one Epic. A
lighter command may offer a next-Epic loop; that is the command's call, not this file's.

**It never picks silently.** Auto-selection at one Epic emits a notice; a greyed ● row is selectable
only deliberately; and "author one broad PRD-level artifact instead" is an explicit option wherever
the command offers it, rather than something inferred from an empty selection.
