#!/usr/bin/env python3
r"""backlog-lines.py — the one line reader of the documentation backlog, <top>/.dev-workflows/docs-backlog.yml, of a
walkthrough, <top>/.dev-workflows/walkthroughs/<id>.yml, and of an interactive capture's record,
<top>/.dev-workflows/records/<id>.yml, and the export of a source repository's commit for the reader a command names:
/docs-verify's claim reader, and /docs-capture's skeleton planner; the one reading of a navigation file's entries, by
which /docs-write tests a file as the place for a drafted page's entry and holds its write there to one entry; the
reader by which /docs-write reads a release's drafts, the specs repository's release-notes.md files, listing the
versions they are filed under and writing a version's What's new page body from their bytes; and the writer of that
page, which puts its frontmatter and its markers before that body's bytes.

  backlog-lines.py check --repo <top>
  backlog-lines.py moved --repo <top> --base <name> --id <id> [--id <id> ...] [--own-moves] [--records]
  backlog-lines.py reason-marks --repo <top> [--id <id> ...]
  backlog-lines.py edit  --repo <top> --id <id> --status <status> [--page-path <rel>] [--from <status>]
                         [--walkthrough <id>] [--block <token>] [--clear-stale-reason]
  backlog-lines.py export --repo <clone> --commit <oid> --out <dir> --manifest <file> [--whole]
                         [--path <rel> ...] [--omit <rel> ...]
  backlog-lines.py walk-check  --repo <top> --id <id> [--record [--roles <file>] [--covers <file>] | --claims <file>]
  backlog-lines.py walk-stamp  --repo <top> --id <id> --page <rel> --blob <oid> --at <stamp>
  backlog-lines.py walk-record --repo <top> --id <id> (--n <n> | --attestation <n>) --answer <file>
  backlog-lines.py walk-new    --repo <top> --id <id> --from <file> [--record --answer <file>]
  backlog-lines.py walk-append --repo <top> --id <id> --from <file> [--record --answer <file> [--after <n>]]
  backlog-lines.py walk-retarget --repo <top> --id <id>
  backlog-lines.py walk-remove   --repo <top> --id <id> --n <n>
  backlog-lines.py walk-restore  --repo <top> --id <id> --from <file> --blob <oid> --was <oid>
  backlog-lines.py walk-attest   --repo <top> --id <id> (--from <file> | --prune --keep <file>)
  backlog-lines.py walk-mend     --repo <top> --id <id> [--record]
  backlog-lines.py align --repo <top> --right <file> (--left <file> [--id <id>] | --left-record <id>)
  backlog-lines.py id-class --id <id>
  backlog-lines.py in-the-way --repo <top> --ref <ref>
  backlog-lines.py nav-test  --repo <top> --file <rel> --page <rel> --root <rel> --row <row> [--internal]
  backlog-lines.py nav-added --repo <top> --copy <file> --file <rel> --page <rel> --root <rel> --row <row>
  backlog-lines.py release-drafts --specs <abs> --commit <oid> [--path <rel> ...]
                         [--title <version> [--find] | --version-index <k> --out <abs>]
  backlog-lines.py release-page --repo <top> --id <id> --root <rel> --page <rel> --version <version>
                         --commit <oid> --path <rel> [--path <rel> ...] --review-by <date> --today <date>
                         --body <abs> --sha256 <hex> [--order --major <digits>]
  backlog-lines.py --selftest

The caller's rule, which fails closed: what a caller does with each verb's exits, a paragraph for each, the verb its
first word. For every verb, any exit but 0, 3 and 4, and for edit 5, -- a crash's 1, a signal's -- is read as 2, and so
is a stdout that is not one JSON object on an exit 0, 3 or 4, or not empty on edit's exit 5. No caller reads stderr's
line to decide anything.

check exiting anything but 0 is a stop, never a skip: never read as in shape, or as no duplicate.

moved exiting anything but 0 is a stop, never a skip: never read as nothing moved or, under --records, as no record
held. A unit in base's presumed, or one only the local <base> moved -- base's moved naming <base> and not
origin/<base>, where refs/remotes/origin/<base> resolves -- is passed over by --next and --batch, and stops a run named
for it. A base whose why is backlog or git stops --next and --batch, and is named at the consent of a run named for a
unit; a base in dropped is named. A ref counted in more holds moves unknown, and one counted in records.unread records
unknown: never read as moving nothing or as holding none. Under --records a base named in base's unreadable, a ref
named in unreadable, a worktree named in records.unreadable_worktrees or counted in records.worktrees_outside_class,
and, where records.worktrees_unknown is not null, every other worktree, holds records unknown, never read as holding
none -- save that a base records.base, or a ref records.refs, names for an id holds that id's record, since a tree can
be read where a status could not. A base in base's unreadable is counted nowhere in records: records.unread counts refs
alone. A worktree records.worktrees names for an id holds that id's record, even where records.unreadable_worktrees
names it too, another id's answer there being unknown. records.refs, records.outside_class and records.worktrees leave
out, for an id, a ref, and another worktree's detached HEAD by its committed tree, whose entry at that id's record path
is one a base member whose records were read, or HEAD, holds there, its mode and object id the same: it holds the
base's record, or this branch's, unchanged, the ordinary layout, and no capture in flight. So a caller never reads a
ref's or a worktree's absence from them as no record there.

reason-marks exiting anything but 0 without --id, or printing shape out, tells of no pair that a run wrote it: each
stands. With --id, its exit 3 wrote nothing, and any other but 0 leaves the marks' state unknown; either way the run
goes on, restores nothing and says that those units stand unmarked, whose pairs the next refresh keeps.

edit exiting 3 or 4 ends the unit, the backlog as it was. edit exiting 5 ends the unit and stops the run, and the
caller restores the backlog from the copy it took before the edit, where finish-and-handoff.md section 6.4 step 4's
tests let a restore through -- no symbolic link at the backlog or on its path, nothing there that is no regular file,
and no second name for it -- else leaves it as it stands and names it, its copy kept: the one exit on which a caller
restores it after a failed write. edit exiting 2 ends the unit and stops the run, and leaves the backlog as it is, to
be compared with that copy -- the read-back and the blocked undo after a write among them, an exit 2 before any write,
and a crash: restoring there could overwrite another writer's change, and leaving it is the side that cannot destroy
one.

export exiting 3 leaves that commit unread, and exiting anything else but 0 -- a 4 among them -- is a stop; either way
a partial --out is the caller's to remove with its scratch.

walk-check, walk-stamp, walk-record, walk-new, walk-append, walk-retarget, walk-remove, walk-restore, walk-attest and
walk-mend: a walk verb exiting 4 or 5 is read as exiting 2. walk-check exiting anything but 0 is a stop, never a skip:
never read as in shape. walk-stamp, walk-record, walk-new, walk-append, walk-retarget, walk-remove and walk-attest
exiting 3 wrote nothing, and exiting anything else but 0 stop the run, the walkthrough's state taken as unknown,
whatever stderr's line says, since no copy of a walkthrough is taken and no undo is made, save the verify commit's
copy, which walk-restore writes back; walk-restore exiting anything but 0 stops the run too. A walk verb that writes
and exits 0 with a stdout that is not one JSON object is read as exiting 2, the walkthrough's state unknown, and its
write call (backlog-run.md section 12) is read so whatever its last line: the blob, or no-blob, printed after the verb
counts for nothing then. No command runs walk-mend: a stop that found mendable true names it, for a person to run and
to commit what it wrote. A caller reads the file walk-check --claims names only after an exit 0 whose object is shape
ok; after any other answer a file there is never read. A capture whose entry reads image_kind none, or whose slot is
outside its class, holds no image a caller uses; one whose entry reads url holds a URL by shape alone, never
backlog-run.md section 11's URL, and a caller holds it to that URL before any page references it.

walk-check --record's form out, like its shape out, is a record the caller refuses and never copies, and the caller
reads role_in_roles and covers only where the form is written, the one place they are printed. A caller that passed
--roles or --covers and finds no form, or its key absent, reads the record as refused: never as written, as a role
among the roles, or as covered. walk-new --record exiting 3, exists, leaves the record that stands as it was, never
replaced. walk-new exiting 3, record-absent, record-form or record-step, wrote nothing and left the record as it was,
its record-form a record to refuse, as walk-append --record's is. walk-append --record exiting 3 wrote nothing --
record-form being a record to refuse, as walk-check --record's form out is -- and exiting anything else but 0 leaves
the record's state unknown, as the walkthrough's is.

align exiting 3, record-absent, record-form or record-step, left the record as it was, its record-form a record to
refuse; align exiting anything else but 0 is a stop, never a skip: never read as an alignment.

id-class exiting anything but 0 is a stop, never a skip: never read as in class.

in-the-way exiting anything but 0 is read as untold true, never as nothing in the way.

nav-test exiting anything but 0, or printing anything but target true, is no target, never read as one.

nav-added exiting anything but 0, or printing anything but held true, is a refused write, the file restored from the
caller's copy where finish-and-handoff.md section 6.4 step 4's tests let a restore through, else left as it stands and
named, its copy kept, never read as held.

release-drafts exiting 3, its print one JSON object holding refused as outline, with path, line and reason, or as file,
with path and reason, names a drafts file /docs-write cannot draft from: at its unit test 9 the unit is not actionable,
a run named for it stopping and --next and --batch passing it over. Any other answer -- another exit but 0, an exit 3
whose print is not such an object, or an exit 0 whose print is not one JSON object holding the members the caller reads
-- is no answer, never read as no version, no draft or a body: at unit test 9 it stops the run under every selector,
never a pass-over. A file --find names in doubtful, or counts in outside, may hold a draft of the version, and is never
read as holding none. At /docs-write's Phase 5 the body call exiting anything but 0 ends the unit, and so does a print
whose files, lacking, sections or keys_twice differ from the --title print the run held; a file at --out after an exit
but 0 is never read.

release-page exiting 3, its print one JSON object holding refused as one of its eight words, wrote nothing, no page and
no directory: at /docs-write's Phase 5 it ends the unit with that word's line. Any other answer -- another exit but 0,
an exit 3 whose print is not such an object, or an exit 0 whose print is not one JSON object holding page, sha256,
published, meta, order and created_dirs -- is no answer, never read as a page written or as nothing written: it ends
the unit, whatever stands at the page's path is taken as a created path (finish-and-handoff.md section 6.4), and a
directory it made on that path may stand. On exit 0 the caller holds the printed sha256, which its page test compares
with the page's own, and names each of created_dirs in its report.

It never parses the backlog as YAML -- no YAML parser ships with the plugins -- and reads it line by line, in the one
shape docs-workflows' backlog-format reference states in section 1, under "The line shape a backlog run reads.":
every line a whole item, no value continuing past the line it opens on, so that no line inside a value can pass for a
unit entry. This script is that shape's one implementer. A change to the paragraph is a change here and to --selftest,
in the same commit, and --selftest holds the two together: it reads the paragraph's reasons and the section's schema
from the reference itself, and fails where either disagrees with this script. The file is decoded as UTF-8, strictly,
and split on \n alone; a CR ends a line only before its \n; and a byte order mark before line 1 is in no line, and is
kept by each verb that writes. A unit entry spans from its `- id:` line to the line before the next line at its indent
opening `- `, or the next column-0 line that is neither blank nor a comment. A walkthrough it reads the same way, in
the shape docs-workflows' evidence-contract reference states in section 4, under "The shape a walkthrough is read in.":
those line rules, at most 1 MiB, and a walkthrough's own structure in place of the backlog's units. It is that shape's
one implementer too, and --selftest holds the two together as it holds the backlog's, reading that paragraph's reasons,
section 4's example and its stamp from the reference itself. A record it reads in a walkthrough's shape less three
keys, then holds to the form section 4's paragraph "The record." states, whose reasons and example --selftest reads
from the reference too.

check tests the shape. It prints {"shape": "ok", "schema_version": "<digits>"|null, "units": <n>, "duplicates":
[<id>...], "duplicates_outside_class": <n>, "ids_outside_class": <n>, "unprotected": [<key>...]}: schema_version the
top-level key's plain digits where it holds them, else null; units the number of entries; duplicates each id two or
more entries hold, in file order, printed only where it is in the unit-id class, ^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$, and
otherwise counted, once per id, in duplicates_outside_class; ids_outside_class the number of entries whose id is outside
that class; and unprotected each top-level key but schema_version, generated_at and generated_by, in file order, whose
line does not stand directly under a line `# prettier-ignore`, the comment by which Prettier leaves a key as it stands
(the reference's section 1) -- a key named there puts nothing out of shape. Or it prints {"shape": "out", "line": <n>,
"reason": "<word>", "formatter": <bool>}: <n> the first line out of shape, 1-based (0 for too-large, whose reason is the
whole file); <word> the paragraph's reason for it; and formatter true where that line is in one of the two forms
Prettier leaves one in -- unclosed-flow, on a line that ends at the bracket a flow collection opens with, and
continuation, on a value standing on the line below its key -- so that a caller can say a formatter has probably
rewritten the file. No other line sets it, though a hand can write either form too.

moved tells which of the --id units the base, or a branch not merged into it, has moved. It resolves the base as
refs/remotes/origin/<base>, else refs/heads/<base>, and reads HEAD's branch itself. The base moves a unit where it
moved it after HEAD's branch left it: where the unit's status in the base's backlog, read by object id and tested as a
kept ref's is below, but to the working backlog's 8 MiB in place of 1 MiB, differs from its working status and from its
status at every merge base of HEAD with the base (`git merge-base --all`), read the same way -- no backlog or no entry
there being a status that differs. A limit: a unit the base took out of a status and put back at it since, stale to
verified and to stale again, stands there as at the merge base, and is named nowhere. What makes git stop at that merge is
the second mark's own stale_reason, or the trace edit left (below), where the second mark kept it (backlog-format
section 3); a mark with neither, as where the unit was moved by hand and no trace written, or where the comment was
removed with the mark, is lost there. No merge base is read where no unit's status in the base's backlog
differs from its working status, and the base moves nothing where a merge base's backlog is the base's own blob. An
absent backlog on the base, or an entry absent there, moves nothing. Where no merge base can be read -- none (an orphan
branch, a shallow clone), or a merge base's backlog unreadable -- the lifecycle order tells: missing, captured, drafted,
verified and published, the backlog-format reference's section 3 statuses less stale, in the order its rows move a unit
forward, which --selftest holds to that section's table. A unit whose status in the base's backlog is later in that
order than its working status, or outside it -- stale, or a status this release does not know -- is presumed the base's
move, since no shipped command moves a unit back along it but one, and a hand edit the rest -- a way back through stale,
which a person's mark opens and /docs-verify or /docs-write ends, reads alike without a merge base, and is taken as the
base's too, failing closed. And, without a merge base, the base's capture of a unit the working backlog holds missing
reads alike with the working branch's own /docs-capture --discard of that capture, which the order cannot tell from it,
and takes as the base's move, failing closed. A unit missing in the base's backlog and captured in the working one is
presumed too, as that one command's move, /docs-capture --discard's captured to missing, which that table holds --
though without a merge base it reads alike with a capture the working branch made and the base never had, which the
order cannot tell from it, and takes as the move, failing closed. So is a unit stale in the working backlog and drafted,
verified or published in the base's, the statuses that table's rows reach from stale, as the move that took it out of
stale -- though without a merge base it reads alike with a mark the working branch made and the base never had, which
moved takes as that move too, failing closed. The base names each of the three in presumed, never in moved. One whose
status there is otherwise earlier, or, its status there being in the order, whose working status is outside it and is
not so presumed over, is untold, and the base is unreadable and moves nothing; so is a base whose own backlog cannot be
read -- above 8 MiB,
recorded in the tree as anything but a regular file, out of shape, holding one of the ids twice, or giving one a status
outside the status class -- or on which, or on whose merge bases, git fails or times out. Every merge base is read
before any is judged, and an id a readable one holds at the base's own status is told all the same, as moving nothing,
and never passed to the order. Where the base resolved as origin/<base>, a local <base> that holds commits origin/<base>
lacks -- one that is no ancestor of it -- is read as the base is, by the same rule, so a move made there and not pushed
is seen; a local <base> that is an ancestor of origin/<base>, which then holds every move it holds, is not read, nor one
HEAD is on, and one git cannot place is unreadable. Nor is a local <base> that origin/<base> dropped: before it reads
one that is no ancestor of origin/<base>, moved reads the 100 newest entries of origin/<base>'s reflog, `git reflog show
--format=%H -n 100 refs/remotes/origin/<base> --`, and runs `git merge-base --is-ancestor <local
tip> <entry>` on each entry but origin/<base>'s own tip, each once, until one exits 0; where one does, origin/<base>
once held the local <base>'s tip and, force-pushed, holds it no longer, so the local <base> is not read -- its records
neither -- and is named in dropped. No reflog, an expired one, one git does not give, one holding an entry outside the
object-id class, whose entries are then never asked, or no entry that holds the tip leaves it read. A limit: a
branch merged into the local <base> alone, its pull request then closed, was never on origin/<base>, so its move is
named as an unpushed move is, since nothing either history holds tells the two apart. It lists `git for-each-ref
--sort=-committerdate` over refs/heads and refs/remotes/origin, each ref with its object id, full name and short name --
exit 2 where git says that it cannot read one but origin/HEAD, or lacks its commit; one it passes over without a word, as a folder of
refs it may not open, or one whose name it takes for no ref's, is not seen here either --
and drops refs/remotes/origin/HEAD, HEAD's branch, <base> and origin/<base> -- by full name, since git shortens
refs/remotes/origin/HEAD to "origin" and shortens a ref another one shadows to "heads/..." or "remotes/...". A ref whose
short name is outside the branch class, ^[A-Za-z0-9_][A-Za-z0-9._/@+-]*$, is read as any other, counted in
names_outside_class and named nowhere: where moved or unreadable would name it, `a branch whose name is outside the safe
class` stands. Of the refs left, newest first, it examines at most 2,000, and keeps each whose object id is a full object
name, ^[0-9a-f]{40}([0-9a-f]{24})?$, that is not merged into the base and whose backlog differs
from its merge base's (or that shares no merge base with the base), stopping once it has kept 200. A kept ref's backlog
is read by its object id with `git cat-file`, at most 1 MiB, and tested as check tests one. An entry absent there, or
a ref with no backlog, is not moved. A backlog over 1 MiB, out of shape, recorded in the tree as anything but a
regular file (a symbolic link's blob is its target's name, never a file), holding one of the ids twice, or giving one
a status outside ^[a-z][a-z-]{0,31}$ -- or a ref git cannot answer for -- makes the ref unreadable. A unit is moved on
a ref where its status there differs from its status in the working backlog, which must be in shape and hold each --id
exactly once -- save that a ref `git merge-base --is-ancestor <oid> HEAD` exits 0 for moves nothing, HEAD holding every
commit of it, as of this branch's own older copy on origin. With --own-moves it is moved only where the ref changed
that status itself: where the status there also differs from the unit's status in the backlog at the ref's merge base
with the base, so that a branch cut before the unit moved on the base, still holding the older status, moves nothing.
That backlog is read by its object id within a kept ref's limits, and one those limits make unreadable makes the ref
unreadable; no backlog there, or no entry for the unit, is a status that differs; and a ref sharing no merge base with
the base is compared as without the flag. And with the flag a ref that landed moves nothing, though a clone keeps it
and a squash or a rebase leaves it no ancestor of the base: no unit is moved on it whose status there the base has held
since that merge base, in a backlog of the base's first-parent line, `git log --first-parent --raw --no-abbrev
--format= -n 200 <merge base>..<base oid> -- <the backlog>`, each read within a kept ref's limits. What of that line
git does not give, what those limits make unreadable, and what lies past its 200 newest commits that changed the
backlog hide no move: the ref is named as one that did not land. So is one whose status the base never held, as where a
branch cut from it landed by one squash. A limit: an open branch that gives a unit a status the base took since that
branch left it, by another branch or by that branch's own landing, and left again, moves it nowhere -- a capture from a
folder, say, beside one landed and taken back, or a draft landed by a squash, reverted, and gone on with on its branch;
an interactive capture is seen by its record all the same. Without it a merge base's backlog is compared with the ref's
by tree entry alone, never read. The flag does not change how the base or the local <base> is read. moved holds a
whole-call budget of 240 seconds, its clock started with the
verb: its calls up to the listing, four or five -- `rev-parse --show-toplevel`, HEAD's symbolic-ref, the base's
rev-parse, made twice where origin/<base> does not resolve, and the listing -- take the 30-second timeout alone, and
every git call after the listing -- the status read's, and under --records the records read's (below) -- is checked
against the budget first and given the 30-second timeout or what is left of the budget, whichever is less: a call the
budget so cuts short is the budget's end, never git's answer. Under --records the status read of the refs ends 20
seconds before it, so that the records read keeps its time however many refs there are. Past it moved makes no further
call and exits 0 with what it read: a base it had not decided -- the base, or a local <base> the listing holds at
another commit than the base's -- is unreadable, and each ref not yet read is counted, never named: in more, by the
status read, and in records.unread, by
the records read. It prints {"moved": {<id>: [<ref>...]}, "unreadable": [<ref>...], "base": {"moved": {<id>:
[<ref>...]}, "unreadable": [<ref>...], "presumed": {<id>: [{"base": <name>, "status": <status>}...]}, "why": {<name>:
"merge-base"|"backlog"|"git"}, "dropped": [<name>...]}, "read": <n>, "more": <n>, "names_outside_class": <n>}: moved
names only the ids the base or some ref moved, the base first, by the name it resolved as -- origin/<base> or <base> --
then the local <base>, as <base>, where it is read, then each ref as above, newest first; unreadable lists the
base first where it is unreadable, then the local <base> where it is read and unreadable, then each unreadable ref; base
holds the part of moved and unreadable that the base and the local <base> give, and presumed, why and dropped, so that a
caller reads a base off it and never off a printed name, which a ref can share -- a local branch named origin/<base>,
where no remote-tracking ref shadows it, is printed as origin/<base>; presumed names, for each id a base is presumed to
have moved, that base and its status there, the base first, then the local <base>; why gives each base in base's
unreadable, and each base presumed to have moved an id, its cause, the base first: merge-base where no merge base can be
read, as for every presumed id; backlog where its own backlog cannot be read; and git where git failed or timed out on
it or on its merge bases, where the budget ended before it was decided, or, under --records, where its records' tree
cannot be read, or the budget ended before it was (below), and its status read gave no cause; dropped names the local
<base>, as <base>, where origin/<base> dropped it; and each of those three is empty where it names nothing. read counts
the refs kept, each either compared or unreadable, and never counts the base or the local <base>; more counts every ref
past the point it stopped, a cap's or the budget's. With --records the object also holds, after those keys, "records":
{"base": {<id>: [<name>...]}, "refs": {<id>: [{"ref": <ref>, "ahead": <bool>}...]}, "examined": <n>, "unread": <n>,
"outside_class": {<id>: [{"ahead": <bool>}...]}, "worktrees": {<id>: [<path>...]}, "unreadable_worktrees": [<path>...],
"worktrees_outside_class": <n>, "worktrees_unknown": null|"git"|"budget"}, which says what holds each --id's
interactive-capture record, .dev-workflows/records/<id>.yml: in a commit's tree, any entry at that path -- a file, a
symbolic link, a directory or a submodule's entry -- its object never read, so a record whose blob a blobless clone
lacks counts; in another worktree, the record untracked, ignored or changed there, or held by the tree of a detached
HEAD not merged into the base -- save, in the tree of a ref the refs read takes (below), or of such a HEAD, an entry
whose mode and object id are those of the entry a base member whose records were read, or HEAD's commit, holds at that
path: that is the base's record, or this branch's, held unchanged, the ordinary layout, and no capture in flight
(below). Only an id something holds appears in base, refs, outside_class or worktrees. The read goes in this order: the
base and the local <base>, and then HEAD, under the budget alone; then the other worktrees, and then the refs, inside a
second budget too, of 20 seconds, its clock started with the records read -- the worktrees within the first half of its
time, so that the refs always have the rest -- each of their git calls checked against every budget first and given the
time left before the nearest deadline where that is less than 30 seconds. base names the base that holds it, by the name
it resolved as, then the local <base>, as <base>, where moved reads it -- never one the budget left undecided, nor one
dropped. The refs read takes every ref the listing holds past the four drops by full name above -- in the branch class
or outside it -- newest first, up to 2,000, whether or not the status read's caps stopped it, kept or not; each ref past
that cap, each the budget ends before its ls-tree answers, and each row of the listing outside its form, is counted in
unread and named nowhere, its records unknown. A ref that `git merge-base --is-ancestor <oid> <base oid>` finds merged
into the base (exit 0; any other exit, or none, leaves it in) is left out, the base's own read covering what that one
holds; the cap counts it all the same. A ref read is left out for an id, too, where its entry at that id's record path
has the same mode and object id as the entry a base member holds there -- the base, and the local <base> where moved
reads it, each whose records were read -- or as HEAD's own committed entry there, which one `git ls-tree -z --full-tree
HEAD -- <path>...` gives, asked once after the base's, every --id's path in it: it holds the base's record, or this
branch's, unchanged, as a branch cut after that record merged, or cut from this branch, does until it changes it. Such a
ref is named in no refs entry and counted in no outside_class entry for that id, nor in unread; examined counts it, as a
ref read, and one that holds no other record is asked no ahead test. An entry that differs from every base member's and
from HEAD's, in its mode or its object id, counts, and so does each entry of an id that neither a base member read nor
HEAD holds a record of -- every id's, where no base member's records were read and HEAD's were not, since an unreadable
or undecided base, and a HEAD whose ls-tree exits other than 0 or does not answer, as where HEAD has no commit, or whose
read the budget ends before, are nothing to compare with. refs names, newest first, each ref in the branch class that
holds it, and outside_class gives, newest first, one entry for each ref outside the class that holds it, naming none;
each one's ahead is false only where `git merge-base --is-ancestor <oid> HEAD` exits 0, HEAD then holding every commit
the ref does, and true on any other exit or none, or where the budget ends before it answers: the ref is then read all
the same, and every ref after it counted in unread. examined counts the refs read, in the class or outside it, an
unreadable one among them, never the base or the local <base>, nor a ref left out as merged. The base, the local <base>
where it is read, and each ref read are each asked by one `git ls-tree -z --full-tree <oid> -- <path>...`, every --id's
path in that one call, each id in the unit-id class. One that exits other than 0, or does not answer, is a tree git
cannot read locally -- a tree a treeless clone lacks, whether or not its promisor could answer, since git here fetches
nothing -- and is never read as no record: that base or ref is named in no records entry; a base, and a ref in the
class, is listed in unreadable as moved lists one it cannot answer for -- the base or the local <base> in base's
unreadable too -- once, in unreadable's order, the refs newest first, and a ref outside the class is counted in unread;
and the read goes on. A base whose records read the budget ends before is listed so too. So under --records unreadable
also names a base or a ref whose records are unknown; such a base or ref may also stand in moved, its status read, and
read counts such a ref only where moved kept it. Where one, or HEAD's, answers outside its form -- each entry <mode> SP
<type> SP <object id> TAB <path> NUL, its mode one of 100644, 100755, 120000, 040000 and 160000, its type blob, tree or
commit, its path one asked for and given once, and nothing after the last NUL -- or where git printed the object id of a
ref the cap takes outside the object-id class, moved exits 2. The worktree read lists `git worktree list --porcelain
-z`, which needs git 2.36 or later: where the budget ends before the listing, worktrees_unknown is budget; where the
listing exits other than 0 or does not answer -- an older git exits 129 on -z -- or answers outside its form, git; and
null otherwise, the other worktree members holding nothing but where it is null. A worktree the listing marks bare, or
prunable, its directory or its .git gone, is skipped and counted nowhere; one whose path is not strict UTF-8 in the
absolute-path class is counted in worktrees_outside_class, never resolved, read or printed; and so is skipped, counted
nowhere, the one --repo names, where its listed path is --repo's real path or resolves to it, or where git names there
--repo's own git directory, as a listing names a submodule's checkout, or a repository made with --separate-git-dir, by
that directory. Each path is resolved by os.path.realpath in a thread joined for no longer than a git call is given
(above), since a hung mount can hold it. Each other worktree is asked in its own directory, with GIT_CEILING_DIRECTORIES
naming the parent of its real path, so that git, where that worktree holds no repository of its own, never answers from
one above it -- a main worktree listed by its git directory with GIT_DIR naming that, and unreadable unless git names
another folder as its work tree --, in this order: `git rev-parse --path-format=absolute --git-common-dir
--absolute-git-dir`, exit 0 and two absolute paths -- where the second's real path is --repo's own git directory, the
worktree is --repo's, skipped as
above, and otherwise the first's real path must be this repository's common directory, both read the same way once in
--repo, so that a repository git finds there that is not this one is never read as its worktree; `git
status --porcelain -z --untracked-files=all --ignored=traditional -- ':(literal)<path>'...`, every --id's path in that
one call, exit 0; `git symbolic-ref -q HEAD`, exit 0 on a branch and 1 detached;
and, on a detached HEAD, read as a ref is, `git merge-base --is-ancestor HEAD <base oid>`, exit 0 merged and 1 not, and,
where it is not merged, `git ls-tree -z --full-tree HEAD -- <path>...`, exit 0. It holds an id's record where its status
names that id's path, or a path under it -- as an entry, untracked, ignored or changed, or as a rename's or a copy's
source, save one changed in the work tree alone that a filter driver covers: no filter is run, so git-read.py's
changes() is asked whether anything wrote it since git last looked at it, and one that something wrote is unknown, the
worktree listed in unreadable_worktrees, while one that nothing wrote is not held -- or where its HEAD is detached, not
merged, and its tree holds an entry at the path that is no base member's
and not --repo's HEAD's, compared as a ref's is (above); a merged detached HEAD's committed records are the base's, and
so is an unmerged one's entry that a base member holds, its mode and object id the same, and --repo's branch's is one
that --repo's HEAD holds so, though its status still counts; and one whose record is committed on its branch and
unchanged holds none: that is the ordinary layout, in which every worktree holds the merged record a branch resumes. A
record its status named is held whatever the calls after the status give. worktrees names, for each id in --id's order,
each worktree that holds its record, by its path, in the listing's order. A worktree git cannot answer for -- a call
exiting other than as above, not answering, or answering outside its form; its path not resolved in time; or the parent
of its real path holding a colon, which no ceiling can name, when it is asked nothing -- and each the budget ends before
or inside the read of, is listed in unreadable_worktrees, in the listing's order, never read as holding none, save one
whose status named every --id's record; where --repo's own git directories cannot be read, each worktree it would read
is listed so. A worktree may stand in worktrees for one id and in unreadable_worktrees at once: its status named that
id's record, and another id's answer is unknown. Without --records the object is what it was before the flag, byte for
byte, but base's presumed, why and dropped, which came after it.

reason-marks tells, for /docs-audit, whether anybody edited a unit's priority or priority_reason since a run wrote the
two, by a mark a run leaves beside them: the unit's reason_mark, the first 12 hexadecimal digits, in lower case, of the
SHA-256 of the UTF-8 bytes of the priority, one line feed and the reason, each as the text YAML reads. It asks git
nothing, and --repo need be no work tree. Without --id it writes nothing and prints {"shape": "ok", "own": [<id>...],
"edited": [<id>...], "unmarked": [<id>...], "unset": [<id>...], "duplicates": [<id>...], "ids_outside_class": <n>},
each id in file order and in one list: own, its mark that of the pair it holds; edited, its mark another, as beside a
pair no mark can be made of, a block, a flow collection or an escape YAML does not define; unmarked, its pair there and
its reason_mark absent, empty or null; unset, its priority or its priority_reason absent, empty or null, whatever its mark;
duplicates, each id two or more entries hold, in no other list; and ids_outside_class as check counts them -- or, for a
backlog out of shape, check's answer. With --id it writes each named unit's mark, in double quotes, in place where the
unit has the key, the rest of its line kept, and otherwise on a line of its own directly under priority_reason:, at its
indent, with the file's line ending; it changes no other line, writes no # prettier-ignore, and an id given twice is
one. All or none: it refuses, exit 3, the file untouched, {"refused": "<why>", "id": <the first id refused>|null},
<why> shape, for a file out of shape, its id null, or for a unit whose pair no mark can be made of, or whose
reason_mark holds a block; id-absent; id-twice; and unset. Before it writes, the new bytes must read back in shape,
each named unit's mark that of its pair and every other line as it was; it writes as edit does, a new file renamed over
the backlog, which is read again just before the rename -- changed since, exit 2, nothing written -- and after it --
not the bytes written, exit 2, the backlog's state unknown. It takes no diff and undoes nothing, since the audit calls
it on a file it has just written and not committed. It prints {"marked": [<id>...], "same": [<id>...]}, in --id's
order: each it wrote, and each whose mark was right already, in quotes.

edit writes one unit's move. It refuses, exit 3, the file untouched: a backlog out of shape; an --id no entry or two
entries hold; where --from is given, an entry whose status: is another -- tested before the refusals after it; where
--page-path is given, an entry with no page_path: line, or a page_path already set to another path (null, Null, NULL,
~, an empty value and an empty quoted scalar are unset); where --walkthrough is given, an entry with no walkthrough:
line, or a walkthrough already set to another id, unset as page_path is -- or, for --walkthrough null, the one spelling
YAML reads as no string it takes, which clears the walkthrough instead, one holding a block or a value this reader
cannot read as text; where --block is given, an entry with no blocked_by: line, or a blocked_by holding anything but []
or an empty value; where --clear-stale-reason is given, an entry whose stale_reason: line holds a block; and a backlog
that changed while it read it. Where the unit already holds the values asked for, it writes nothing, no comment either
-- the file keeps its bytes and its mtime -- and prints changed and protected empty. Otherwise it replaces the status:
value -- and the page_path value where --page-path is given and page_path is unset, the walkthrough value where
--walkthrough is given and walkthrough is unset -- or, for --walkthrough null, by null where walkthrough is set, the
move /docs-capture --discard writes, captured to missing, an unset one left as it is -- and the blocked_by value, by
[<token>], where --block is given, and the stale_reason value, whatever one-line value it is, by null, where
--clear-stale-reason is given, an unset one left as it is and an entry with no such line taking none -- keeping each
line's indent, key, trailing comment and line ending and every other byte; where it takes the unit out of stale, leaves
its trace, ` # out of stale <YYYY-MM-DDTHH:MM:SSZ>`, the time in UTC, at the end of the stale_reason: line, after a
comment that stands there, or of the status: line in an entry with no such key, in place of an earlier trace on either
line, so that git stops at a merge with a branch that moved the unit too; writes the comment `# prettier-ignore`
directly above each top-level key check names in unprotected (above), so that Prettier, run by a hook of the commit
that takes the edit, leaves the file in shape; checks that the result reads back as that edit, in shape, each of those
keys holding what was asked; and writes it atomically, a new file beside the backlog renamed over it. Immediately
before the rename it reads the backlog again and refuses, exit 3, one that no longer holds the bytes it read; after it,
it reads the backlog back and requires the bytes it wrote. That narrows the window in which another writer's change is
lost to the instant between the last read and the rename; it does not close it. Then it runs `git -C <top> diff --text
-U0 --no-color -- .dev-workflows/docs-backlog.yml`. Where the lines that diff removes and adds are not exactly the
lines it changed, all inside the entry, and the comments it wrote -- or git cannot show them -- it writes back the
bytes it read, by the same rename, only where the file still holds what it wrote, reads them back, and exits 4; where
the file no longer holds what it wrote, it writes nothing back and exits 2; and where its own write of those bytes
fails, it exits 5 where the file, read again, holds what it wrote, and 2 otherwise. It prints {"first": <n>, "last":
<n>, "changed": [<n>...], "protected": [<key>...]}, the entry's first and last line and the lines it changed, each
numbered as in the file it read, and the keys it wrote the comment above, in file order; on exit 3 {"refused": "<why>",
"line": <n>|null, "reason": "<word>"|null}, <why> one of shape, id-absent, id-twice, status-differs, no-page-path,
page-path-set, no-walkthrough, walkthrough-set, no-blocked-by, blocked, stale-reason-block and changed-while-reading,
and line, where it is not null, the line out of shape, the line refused or, for a key the entry lacks, the entry's
first; on exit 4 the same object as on exit 0 and "undone": "<why>" before it, <why> hunk-outside or diff-failed, the
second too where a filter driver covers the backlog and makes other content of it.

export writes one commit of a source repository under --out as regular files, and a manifest of them, for the reader a
command names: /docs-verify's claim reader, and /docs-capture's skeleton planner. Each reads them with Read, Grep and
Glob and runs nothing. --repo must be a clone's top level: <repo>/.git exists -- tested before
any git call, since a directory laid out as a git directory can be committed into any repository -- and `git -C <repo>
rev-parse --show-toplevel` prints <repo>'s resolved path. It refuses, exit 3, commit-absent, where
`cat-file -e <oid>^{commit}` fails. Before any git call it opens --out's parent and --manifest's, each a real directory,
without following a link, and it makes both relative to those descriptors, so a parent swapped for a link meanwhile
carries nothing elsewhere. It lists `ls-tree -r -z -l --full-tree <oid>`, each --path a pathspec `:(literal)<p>` where
--whole is absent, <p> and each --omit outside ASCII first asked for by itself and taken as the tree spells it, decomposed
or composed (_as_held) -- a listing git does not give within 30 seconds, as on a very large tree, is exit 2. It leaves out
first each path under an --omit, whatever its mode, counting it under each --omit it lies under and printing none: an
--omit is compared by its segments, every empty and . segment dropped, as backlog-run.md section 5 step 6's filter
compares a root -- so ./docs/ omits as docs does, docs-extra/x.py lies under no --omit docs, and a path equal to an
--omit naming a file is under it. Then it leaves out, counting each and printing none: a symbolic link (link); a
submodule (submodule); any other mode but 100644 and 100755 (other); a name not strict UTF-8, holding an empty, . or ..
segment, a segment a file system reads as .git (in any case, or in HFS+'s or NTFS's spelling of it), a control
character, U+2028, U+2029 or a bidirectional control, or above 4,096 bytes, or whose written path under --out reaches
the file system's PATH_MAX, so that no reader could open it by its absolute path (name); and a blob above 1 MiB (large).
Where the clone lacks a blob it would write -- a partial clone's, which the listing sizes BAD, or, on a git before 2.45,
fails on -- it refuses, exit 3,
blob-absent. Where what remains is above 50,000 files or 512 MiB (536,870,912 bytes) it refuses, exit 3, over-cap. None
of these refusals creates anything. Otherwise it makes --out, mode 0700, and writes each file under it at its repository
path: each directory made, mode 0700, and opened relative to its parent's descriptor without following a link; each file
created exclusively, mode 0600, relative to its directory's descriptor, without following one. A mkdir or a create
failing because the name is taken -- two names one under a file system's case folding -- or a segment is too long for
the file system skips that file, or every file under that directory, counted name; any other failure is exit 2. A path
segment named, in any case, .gitignore, .ignore or .rgignore -- which a search tool would honour, hiding other files --
or .svn, .hg, .bzr, .jj or .sl -- which the Grep tool passes over wherever they stand -- is written with .exported
appended. The contents come raw from one `cat-file --batch`, by object id -- no filter and no textconv runs -- each
header naming a blob of the size the listing gave, else exit 2, or, where it says the clone lacks the blob, blob-absent,
the partial --out left and no manifest written; where it runs past 300 seconds export refuses, exit 3, timeout, the
partial --out left for the caller to remove and no manifest written. It writes --manifest last, created exclusively
without following a link: for each file written, in tree order, its path as written and its repository path, the first
relative to --out and the second to the clone's top level, each followed by a NUL -- the two equal but for a renamed
segment. It checks nothing out, fetches nothing, and leaves the clone's index and working tree alone. It prints
{"files": <n>, "bytes": <n>, "skipped": {"link": <n>, "submodule": <n>, "other": <n>, "name": <n>, "large": <n>},
"paths": {<p>: "exported"|"absent"|"skipped"|"omitted"}}, and, where an --omit is given, "omitted": {<o>: <n>} after
paths, each --omit as given with the number of the listing's paths it left out: files and bytes those written; each
--path omitted where it lies under an --omit, compared as an --omit is, and otherwise exported where it, or a path under
it, is in the manifest, absent where the listing holds neither, and skipped otherwise, a --path compared as git reads a
pathspec (./, // and /./ collapsed, . the whole tree, a trailing / or /. a directory alone). On exit 3 it prints
{"refused": "<why>", "files": <n>|null, "bytes": <n>|null}, <why> commit-absent, blob-absent, over-cap or timeout, the
counts those of the files it would write, null for commit-absent and blob-absent.

The walk verbs read and write the walkthrough <top>/.dev-workflows/walkthroughs/<id>.yml -- or, under --record, the
record <top>/.dev-workflows/records/<id>.yml (below), which walk-new also reads, and never writes, where its --from
takes from the record -- and run no git, save the blob walk-retarget, walk-remove, walk-restore and walk-attest ask it
for (below).
walkthroughs, or records, must be a real directory and the walkthrough, or the record, a regular file, both by lstat,
each opened without following a link, the file never waited on and read to 1 MiB and one byte, so that a larger one
reads as too-large. They take a walkthrough, or a record, by --id and never compare it with the file's own
walkthrough.id, which walk-check prints.

walk-check tests the walkthrough's shape. It prints {"shape": "ok", "id": <id>|null, "unit": <id>|null, "steps":
[<n>...], "outcomes": {"confirmed": [<n>...], "differs": [<n>...], "blocked": [<n>...], "none": [<n>...]},
"differs_no_observed": [<n>...], "blocked_no_note": [<n>...], "stamp": {"state": "none"|"ok"|"out", "page": <path>|null,
"blob": <oid>|null, "reason": "<word>"|null}, "slots": [{"slot": <slot>, "after_step": <n>|null}...],
"slots_outside_class": <n>}: id and unit the walkthrough: block's two, each where it is in the unit-id class and
otherwise null; steps each step's n, in file order; outcomes each step by its result's outcome, none a step with no
result:; differs_no_observed each differs step whose observed is absent or reads as no text -- empty, null, Null, NULL,
~, or a quoted value that is blank, of whitespace and format characters (Unicode category Cf: U+200B, U+2060, U+FEFF,
U+00AD and the bidirectional controls among them) alone, '' and "" among them -- and blocked_no_note each blocked step
whose note is; stamp none where there is no stamp:, ok where it is in its one form -- page and blob then printed -- and
otherwise out, page and blob null and reason one of form (stamp: with anything on its line, nothing under it, or a line
under it that is not two spaces, a key, ": " and a value with nothing after it, a blank line and a comment among them),
keys (the keys under it not page, blob and at, each once, in that order), page (page no plain scalar in the page-path
class, or one above 4,096 bytes), blob (blob no plain scalar in the object-id class) and at (at no double-quoted value
in the stamp-time class, ^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$); slots each captures entry whose slot
is in the unit-id class, in file order, its after_step where that, its text as YAML reads it, is a step number -- read
as gone_kept's capture test, below, reads it -- and otherwise null; slots_outside_class the number of the others, an
entry with no slot among them. Where any capture holds image, the entry of each capture that holds one gains
"image_kind": "path"|"url"|"none", after "image": <path> where that is path -- path where the image, its scalar as YAML
reads it, is in the image-path class, ^[A-Za-z0-9_][A-Za-z0-9._/-]*\.(png|jpg|jpeg|gif|webp|svg)$, with no empty, . or
.. segment, at most 4,096 bytes; url, never printed, where it is a URL by shape, one line opening https://, at most
2,048 characters, holding no whitespace, no lone surrogate and no character backlog-run.md section 3's class test's X
names; and none otherwise, an empty value among them -- and the object gains "images_outside_class": <n> after
slots_outside_class, the captures whose image is none, one whose slot is outside its class among them. Where no capture
holds image, neither key is printed. Then the object holds seven keys a walkthrough's shape gives, never a record's
(--record, below), from the one test of a step's retarget and removal, which walk-record, walk-retarget and walk-remove
read too and never derive again: "renamed": [<n>...], "renamed_no_name": [<n>...], "renamed_untargetable": [<n>...],
"gone": [<n>...], "retargetable": [<n>...], "gone_kept": [{"n": <n>, "why": "first"|"before"|"capture"|"expect", "by":
<n>|null}...], "failed_last_click": [<n>...]: retargetable each step whose target names a control or a route -- a mapping holding label once, a
one-level flow mapping of scalars on target's line or a block mapping of scalars under it, or a navigate step's scalar
-- that name's text as YAML reads a string, not blank (as differs_no_observed reads blank) and not in the digest class;
renamed each of those whose result, differs, holds a renamed that passes walk-retarget's name test -- its text as YAML
reads a string, one line of at most 500 characters, not blank and not in the digest class -- and renamed_no_name, as
differs_no_observed lists an observed that reads as no text, each whose result holds one that fails it, which
walk-retarget refuses, name, and which renamed never lists; renamed_untargetable each step whose result holds a renamed
and which is not retargetable -- a renamed recorded by hand on such a step, which no verb writes and no retarget takes
--; gone each whose result is blocked holding gone: true; gone_kept each gone step that is kept, why the first that
holds of first (it is the first step), before (the step before it is not answered differs), capture (a capture's
after_step names it, or is neither a step number nor null, empty or absent, which walk-check takes to name every step;
or, where it is the last step, a capture's after_step is null, empty or absent, or names no step of the walkthrough,
which places that capture after it) and expect (another step's expect names its target in more than a bare reach
expectation: its values' texts, kind aside, each normalised as a target's value is (--record, below), hold the name
normalised as a word where words are set apart -- no Latin, Greek or Cyrillic letter or ASCII digit directly before it
where its first character is one, nor after it where its last is one, so OK is named in Click OK. and in OK保存 and not in
Booking saved or /books, and in any other script any occurrence names it -- and it is not kind and label alone, kind's
text visible and label's the name, whole -- a plain null, Null, NULL or ~, the whole expect or a value, holding no name
and making no bare reach expectation, since it names no text, as walk-retarget, below, reads it too; or that expect
cannot be read as a scalar or a mapping of scalars), and by that other step's number for expect, the first in file
order, and null otherwise; failed_last_click each step answered differs which renamed does not list and whose expect, a
mapping of scalars, holds a kind whose text is unstated -- its key quoted or not, a comma after its last entry or not --
or is that word alone: the page says nothing of what follows that step, so with no new name it would keep the words of
an act that did something else. Last, a walkthrough's alone too, four keys of its attestation entries (walk-attest, below):
"attestations": [<n>...], "attestation_outcomes": {"attested": [<n>...], "differs": [<n>...], "blocked": [<n>...],
"none": [<n>...]}, "attested_no_basis": [<n>...], "attestation_differs_no_observed": [<n>...]: attestations each entry's
n, in file order; attestation_outcomes each entry by its result's outcome, none an entry with no result:;
attested_no_basis each attested entry whose basis is absent or reads as no text, as differs_no_observed reads an
observed; and attestation_differs_no_observed each differs entry whose observed is. With --claims <file>, in the
absolute-path class, absent by lstat, in a parent that is a real directory by lstat, it also writes {"attestations":
[{"n": <n>, "claim": <text>|null, "line": <line>}...]} to that new file, one JSON object in ASCII, one object per entry
in entry order, each entry's claim as YAML reads it -- null where it names no text: empty, a plain null, Null, NULL or
~, or a double-quoted value holding an escape YAML does not define -- and its line, a JSON integer; the file is created
exclusively, mode 0600 less the umask, through no link, as release-drafts makes its --out. It prints the object above,
which holds no claim's text, and, where the walkthrough is out of shape, writes no file. Or it prints {"shape":
"out", "line": <n>, "reason": "<word>", "mendable": <bool>}, line and reason as check gives them, line 0 for too-large
and for a file with no walkthrough: key, and mendable whether walk-mend (below) would bring it into its shape.
A step number is ^[1-9][0-9]{0,8}$.

walk-stamp stamps the walkthrough for a walk. It removes the stamp: block, where there is one, and every step's
result:, and every attestation entry's, with the lines under it, and writes the stamp directly after the walkthrough:
block's last line that is neither blank nor a comment: stamp:, then `  page: <--page>`, `  blob: <--blob>` and `  at:
"<--at>"`. A `# prettier-ignore` directly above the stamp it removes goes with it. It prints {"stamp_line": <n>,
"cleared": [<n>...], "cleared_attestations": [<n>...]}: the stamp: line in the file it wrote, the steps whose result it
removed, and the attestation entries whose result it removed, each in file order.

walk-record writes one step's answer. --answer names a JSON object the caller wrote, at most 64 KiB: outcome one of
confirmed, differs and blocked; observed given with differs and note with blocked, each required there and refused
anywhere else, a string that is not blank -- holding more than whitespace and format characters (walk-check, above) --
at most 2,000 characters, holding no \n, \r, U+0085, U+2028 or U+2029; with differs, renamed, optional, a string as
observed is but at most 500 characters, and with blocked, gone, optional, JSON true, each refused with any other
outcome; no other key. It writes `result: { outcome: <o> }`, with `, observed: "<e>"` -- then `, renamed: "<e>"` where
the answer holds one -- or `, note: "<e>"` -- then `, gone: true` where it holds one -- before its }, at the step's key
indent, in place of the step's result: and the lines under it, or else after the step's last line that is neither blank
nor a comment. <e> is the text on one line, \ and " escaped with \, and every other C0 control, DEL and C1 control,
U+FFFE and U+FFFF, and every format character, Unicode category Cf -- the bidirectional controls (U+061C, U+200E,
U+200F, U+202A to U+202E, U+2066 to U+2069) and U+200B, U+2060, U+FEFF and U+00AD among them -- written \uXXXX, or
\UXXXXXXXX above U+FFFF, so the line stays in shape and reads as it shows, no invisible character reaching it raw. It
prints {"n": <n>, "line": <n>}, the step and the line it wrote; its read-back decodes the value it wrote and requires
the answer's text. An answer holding renamed or gone is refused, exit 3, result, nothing written, where the step is not
among walk-check's retargetable: a step whose target is in none of the forms walk-check names there, or whose name is
blank or in the digest class. With --attestation <n> in place of --n, a step number, it writes attestation entry <n>'s
answer (walk-attest, below): --answer's object holds outcome, one of attested, differs and blocked, and its one key --
basis with attested, observed with differs and note with blocked -- required, a string as observed is, and no other key;
it writes `result: { outcome: <o>, <key>: "<e>" }` at the entry's key indent, where and as it writes a step's, and
prints {"n": <n>, "line": <n>}, the entry and the line it wrote. An answer outside its class is exit 2, as a step's is,
tested before the walkthrough's shape; then it refuses, exit 3, nothing written: shape, then attestation (no entry is
<n>, a step of that number or none).

walk-new creates the walkthrough from --from, a JSON object the caller wrote, at most 1 MiB, holding unit, in
--walkthrough's class since it is written plain, role and environment, the environment not blank (walk-check, above),
preconditions, a list, and steps, 1 to 200 objects, each holding action -- one of navigate, click, type, select and wait
--, target -- a string or an object -- and expect -- an object holding kind --, and no other key. A target's or an
expect's keys are in ^[a-z_][a-z0-9_]{0,31}$, less the words YAML reads as no string (null, true, false, yes, no, on,
off, y, n), and every other string -- a value, or a list's item -- is at most 500 characters and holds no \n, \r,
U+0085, U+2028 or U+2029. Without --record, --from may also hold captures, a list -- [] the same as none -- each entry
holding slot, in the unit-id class and no slot twice, after_step, a JSON integer, never a boolean, from 1 to the number
of steps, shows, a string as above that is not blank, and image, in the image-path class or a URL by shape (walk-check,
above), and no other key; attestations, a list -- [] the same as none -- of at most 200 entries, each holding claim and
why, strings as above that are not blank, line, the claim's page line, a JSON integer, never a boolean, from 1 to
999,999,999, and class, one of rationale, off-screen and timing, and no other key, with which steps may be [], a
walkthrough of no step, where it holds at least one entry, and only there; "from_record": true, in place of role,
environment and preconditions; and, as a step, {"record_step": <n>}, that key alone, <n> a JSON integer, never a
boolean, in the step-number class. from_record and a record_step take from the record
<top>/.dev-workflows/records/<id>.yml, --id's, which walk-new reads as walk-check --record does and never writes:
from_record its role, environment and preconditions, and a record_step its step <n>'s action, target and expect, its
result dropped, <n> a confirmed step -- each value decoded from the record's lines by the form's own read (--record,
below), held to walk-new's class as though --from had held it, and written by walk-new itself, no line of the record
copied. The file is walkthrough: with id (--id) and unit plain and role and environment double-quoted at a two-space
indent; preconditions:, each item double-quoted at a two-space indent, or [] where there is none; steps:, each
`  - n: <k>` from 1, then action plain, target double-quoted or a one-line flow mapping of double-quoted values, and
expect a flow mapping of double-quoted values, at a four-space indent, or steps: [] where there is none; captures: only
where --from holds them, after the last step, each `  - { slot: "<slot>", after_step: <n>, shows: "<shows>", image:
"<image>" }` in --from's order, after_step plain digits; attestations: only where --from holds them, the last key, each
entry `  - n: <k>` from 1 in --from's order, then claim double-quoted, line plain, class plain and why double-quoted,
in that order, at a four-space indent; each string written as walk-record writes one, each top-level key directly under
a line `# prettier-ignore` (walk-mend, below), and each line ending in \n. It holds --from to its class first, then,
where --from takes from the record, the record -- exit 3, record-absent, record-form and record-step, tested in that
order (below) -- and the walkthrough's name last. It makes walkthroughs where it is absent, mode 0777 less the umask,
and creates the file exclusively: a new file beside it, mode 0666 less the umask, written and synced, then linked to the
walkthrough's name -- which fails where any entry has that name -- and removed; or, where the file system makes no hard
link, created under that name, exclusively too, and removed again where its write fails. It prints {"created": true,
"steps": [<n>...]}.

walk-append appends the steps of --from, a JSON object holding steps alone, each a full step -- action, target and
expect -- held as walk-new holds one: a record_step is walk-new's alone, and walk-append refuses it, exit 2, as it
refuses captures and from_record. It writes them after the steps: block's last line that is neither blank nor a comment,
numbered from the last step's n + 1, each dash at the steps' indent and each key at the last step's key indent.
Onto a walkthrough of no step it writes them only where the walkthrough holds an attestation entry and a steps: key:
under steps:, which steps: [] becomes, a comment after the [] kept after it, numbered from 1, each dash at two spaces
and each key at four, as walk-new writes them, the block unchanged; one of no step that holds no entry, or no steps:
key, it refuses, no-steps. It prints {"appended": [<n>...]}.

walk-retarget retargets, in one call, every step walk-check lists in renamed -- each step whose target names a control
or a route and whose result holds a renamed that passes the name test -- to the name its renamed gives, its text as YAML
reads it: each such step's target -- a mapping's label, or a navigate step's scalar -- then holds its own new name,
written as walk-record writes a text. In the expect of each step answered differs, those steps' own among them, since
their walkers saw the new names too, renamed standing on differs alone, each value equal, whole, to an old name -- a
retargeted step's target's name before the call, its text as YAML reads it -- takes that step's new name: a scalar
expect, or a mapping's values, kind aside, in a one-level flow mapping of scalars or a block mapping of scalars. Every
value is compared with the old names as the walkthrough held them before the call, one substitution made all at once, so
no value one retarget writes is read again by another: a chain (Save renamed Store, Store renamed Keep) gives a value
Save the name Store, and a swap (A renamed B, B renamed A) gives each value the other name. A value equal to old names
that all take one new name takes it; one equal to an old name that two steps take to different new names is left as it
stands and listed in ambiguous, since no one of them is the value's. A plain null, Null, NULL or ~, which denotes no
value and names no text, is never such a value: it stands, and nothing lists it. A step answered confirmed whose expect
holds an old name so is left as it stands and listed in that retarget's conflicts, since its walker saw the old name; a
blocked or unanswered step is left as it stands. A step whose renamed equals the name its target holds already -- a
second run among them -- changes nothing and has no retargets entry, though that name counts among its old name's new
names: a value equal to an old name it shares with a step renamed otherwise stands, in ambiguous. It prints
{"retargets": [{"n": <n>, "lines": [<n>...], "expect_retargeted": [<n>...], "conflicts": [<n>...]}...], "ambiguous":
[{"n": <n>, "field": <key>|null, "steps": [<n>...]}...], "blob": <oid>}: one retargets entry per step it retargeted, in
file order -- each listed step but one whose renamed is its own name -- its lines each line holding a change it made for
that step -- its target's, and each holding a value it gave that step's new name -- its expect_retargeted the steps
whose expect took that step's new name, in step order, the step's own where its expect did, and its conflicts the
confirmed steps it left holding that step's old name; one ambiguous entry per value left, in file order, n the step
whose expect holds it, field its key in that expect, or null for a scalar expect, and steps the listed steps whose old
name it equals, one renamed its own name among them; and blob the walkthrough's blob after the write. Where nothing
changes -- each step's renamed the name its target holds -- nothing is written, and blob is the walkthrough's as it
stands. It refuses, exit 3, nothing written for any step, in this order: renamed (no step is in renamed or
renamed_no_name: none whose target names a control or a route holds a renamed, which a renamed on any other target never
makes it) and name (a step in renamed_no_name, its renamed failing the name test -- the first in file order named by "n"
in the refusal's object, besides: one such step refuses the call).

walk-remove removes step --n, its lines from its dash to its last line that is neither blank nor a comment, where
walk-check lists it in gone and in no gone_kept entry, and renumbers nothing: each step after it keeps its number. In
each other step whose expect is a bare reach expectation naming the removed step's target -- kind and label alone,
kind's text visible and label's the name, whole, which a label that is a plain null, Null, NULL or ~ never is, since it
names no text -- it writes the removed step's own expect in place of that expect, its lines moved to that step's key
indent; where the removed step has no expect -- or one that is a plain null, Null, NULL or ~, or empty, which denotes no
value -- those expects stand. It prints {"removed": <n>, "expect_set": [<n>...], "blob": <oid>}: expect_set the steps
whose expect it wrote, and blob as walk-retarget's. It refuses, exit 3, nothing written: step (no step --n), then kept
(--n not in gone, or in a gone_kept entry), whose object holds "why" and "by" besides, that entry's, or null where --n
is not in gone.

walk-restore writes the copy --from names back over the walkthrough, only where the walkthrough's blob is --blob -- the
blob walk-retarget or walk-remove printed last -- and the copy's own blob is --was, the walkthrough's when the copy was
taken, both tested before anything is opened to write. It writes as the walk verbs write (below), keeping the
walkthrough's mode, nothing where it already holds the copy's bytes, holds the copy to no shape, and prints {"restored":
true, "blob": <oid>}, the copy's blob. It refuses, exit 3, nothing written: blob (the walkthrough above 1 MiB, its blob
not --blob, or, read again immediately before the rename, no longer the bytes it tested) and copy (the copy no regular
file by lstat, a link, absent, unreadable or above 1 MiB, or its blob not --was).

walk-attest writes the walkthrough's attestation entries, under attestations:, the block evidence-contract section 4's
paragraph "The attestations." states: each a claim no step can express, for the person walking to state true and say
how they know. With --from <file>, a JSON object holding attestations alone, 1 to 200 entries, each holding claim and
why, strings as walk-new takes them that are not blank, line, a JSON integer as walk-new takes it, and class, a
string, and no other key, it appends each entry, `- n: <k>`, then claim written as walk-record writes a text, line
plain, class plain and why written as walk-record writes a text, in that order: after the last entry's last line
that is neither blank nor a comment, numbered from the last entry's n + 1, each dash at that entry's dash indent and
each key at its key indent; and where the walkthrough holds no entry, numbered from 1, each dash at two spaces and each
key at four, after an attestations: with nothing under it, under attestations: in place of attestations: [], a comment
after the [] kept after it, or otherwise under a new attestations: after the file's last line, as its last key. It never
rewrites or renumbers an entry that stands, and prints {"appended": [<n>...], "blob": <oid>}, the numbers it wrote and
the walkthrough's blob after the write. It refuses, exit 3, nothing written, in this order: shape, class (an entry whose
class is not rationale, off-screen or timing) and too-many-steps (an entry's number above 999,999,999, once appended).
With --prune and --keep <file>, a JSON object holding keep alone, a list of attestation entry numbers, each in the
step-number class, a JSON integer, never a boolean, none twice, [] among them, it removes each entry whose n --keep does
not name, its lines from its dash to its last line that is neither blank nor a comment, and renumbers nothing: each
entry it keeps keeps its number, and attestations: stands, with nothing under it, where it removes every one. It prints
{"pruned": [<n>...], "blob": <oid>}, the entries it removed, in file order, and blob as above; where it removes none it
writes nothing, and blob is the walkthrough's as it stands. It refuses, exit 3, nothing written: shape, then keep
(--keep naming a number no entry holds). It takes exactly one of --from and --keep, --prune with --keep and never
without it.

walk-mend puts a walkthrough, or under --record a record, that a formatter rewrote back in the layout its readers take,
and prints {"changed": <bool>}, false where the file stood so already and nothing is written. Where the file is out of
its shape, it puts each item that Prettier spread over lines back on one -- a flow collection or a quoted text cut by
the line's end, a value on the line below its key, a plain text folded -- each line end one space, or none after a [ or
before a ], and the comma Prettier writes after a collection's last item dropped, and no other character; a comment
inside such an item, or a blank line, ends it. Where a record is then out of its form, it writes each line again as the
walk verbs write it for its values, so that a record Prettier quoted otherwise is in its form again -- and a
preconditions: list a hand gave in brackets as the block list walk-new writes, every item in it. It holds what it so
wrote to what it read, each key and each value, by a reading of the lines that is not the form's. Last, and for a
file in its layout this alone, it writes `# prettier-ignore`, the comment by which Prettier leaves the key below it as
it stands, directly above each top-level key lacking it. walk-new writes that comment above each key it writes, and
walk-stamp, walk-append and walk-attest --from write it above each top-level key of the file lacking it; the other verbs
keep it. No reader asks for it, and a record is in its form with it or without. It reads at most 16 MiB of text again as
items grow, and past that mends nothing. It refuses, exit 3, nothing written: shape, or, for a record in its shape,
record-form, with the line and reason of the file as it stands, where that would not bring it into both, or would drop
or change a value or a hand's comment -- a list holding a collection, a pair, an empty item or a text walk-new would
not write among them; too-large; and changed-while-reading. It runs no git.

A walkthrough's blob, and its copy's, is the object id git gives its bytes: `git -C <top> hash-object --no-filters
--stdin`, the bytes on its stdin and nothing written to the object store. walk-retarget, walk-remove
and walk-attest ask for it before they write, and where git does not answer with an object id, each exits 2, nothing
written, as walk-restore does. walk-retarget, walk-remove and walk-attest make that call after every refusal but
changed-while-reading, which the last read before the rename gives after it; walk-restore makes it for the walkthrough
before every refusal but blob for a walkthrough above 1 MiB, and for the copy before copy for a blob not --was and blob
for a change before the rename.

--record, a bare flag on walk-check, walk-new, walk-append and walk-mend, has each read or write an interactive
capture's record, <top>/.dev-workflows/records/<id>.yml, in place of the walkthrough, by the same tests and the same
writes, its exit-2 lines naming the record and records. A record is read in a walkthrough's shape less three keys,
captures:, stamp: and attestations: each top-key there, then held to walk-new's form, line for line: each line parsed
into its values, each value held to the class of the verb that writes it -- walk-new's for the walkthrough: block, the
preconditions and a step, walk-record's for a result -- and written again as walk-new, walk-append or walk-record would
write it, which must give the line's bytes, every line ending in the file's line ending, its first line's; a blocked
step is in the digest form -- its action, a target that is sha256: and the lowercase hexadecimal SHA-256 of its
normalised action and target, no expect, and its result -- and no other step is in it. The form is out at its first line
not so, with one reason: rewrite (a line those verbs would write otherwise: another indent, quoting or spacing -- a
mapping key quoted, a list written in flow, a mapping as a block under target: or expect: among them --, a trailing
comment, a raw bidirectional control -- a raw format character of any other kind, Unicode category Cf, being a layout a
release before 1.55.0 wrote, which the form takes too --, an escape YAML does not define, a line ending not the file's,
or none), line (a comment other than one `# prettier-ignore` directly above a top-level key, which an earlier release's
record does not hold, a blank line, a key the record does not take or one out of its place -- line 0 where the file ends
before a line the form needs), class (a value outside its class -- no string where a string goes: empty, a collection, a
block under a string's key, or a plain token YAML reads as no string, such as null, ~, true or 12; a key or a mapping
walk-new does not take -- or a target in the digest class on a step that is not blocked and holds an expect, or a result
holding renamed or gone), result (a step with no result, or a result in block form), digest (a blocked step not in the
digest form, or a step with no expect on another outcome) and number (step numbers not 1 to k, k at most 200, in file
order). The normalisation is this script's alone: the action as it stands; a string target, or each value of a mapping
target but its value key, made NFKC, case-folded, NFKC again, and each run of whitespace one space with none at either
end; the bytes hashed the UTF-8 of the compact JSON list [action, target], keys sorted and nothing escaped to ASCII.
walk-check --record prints walk-check's object for the record's shape, less renamed, renamed_no_name,
renamed_untargetable, gone, retargetable, gone_kept and failed_last_click and the attestations' four, and where it is in shape adds "form":
{"state": "written"|"out", "line": <n>|null, "reason": "<word>"|null}, and, where the form is out, "mendable"
(walk-check, above) after it, as beside its shape out; where the form is written, --roles <file>, a JSON list of 1 to 64
strings each at most 500 characters on one line, adds "role_in_roles": <bool>, whether the record's role is one of them,
whole, as text; and --covers <file>, {"steps": [<a full step walk-new takes, never a record_step>...], at most 200,
"coverage": [{"line": <n>, "steps": [<k>...]} | {"line": <n>, "uncoverable": "<why>"}...]}, <k> 1-based indexes into
steps, at least one, <why> a text of at most 2,000 characters on one line, adds "covers": {"state": "ok"|"fail",
"entries": [<k>...], "differs_without_entry": [<n>...]}: entries each 1-based coverage entry whose line is no differs
step's result: line, or one of whose steps is no step of the file, or holds a target or expect value, kind aside, that
stands in none of that differs step's own target values, expect values (kind aside) or decoded observed text, each
compared whole as its own string; differs_without_entry each differs step whose result: line no entry names; and ok
where both are empty. Where the pairs it compares would count more than 64 MiB of text -- each pair its recorded step's
values joined, times the composed step's values -- it refuses, exit 2, before comparing past that. walk-new --record and
walk-append --record take --from holding exactly one full step, never a record_step, whose string target is not in the
digest class, and --answer <file>, required, held as walk-record holds one, less renamed and gone, and write that step
with its result in one write, a blocked one in the digest form. walk-new --record, once --from and --answer are each in
their class, refuses a --from whose unit is not --id, exit 2, nothing written, since a record's unit is the id that
names it; it makes records where it is absent, as walk-new makes walkthroughs, and prints {"created": true, "steps":
[1]}. walk-append --record refuses a record out of its form, exit 3, record-form, with the form's line and reason, then
one whose unit is not --id, record-form, line null and reason unit, both before step-absent and no-steps, and prints
{"appended": [<n>]}; with --after <n>, a step number, it writes the step after recorded step <n>, numbered <n> + 1,
drops every step after <n>, and prints {"appended": [<n> + 1], "dropped": [<n>...]}. A record whose steps: holds no step
is in its form; walk-append --record refuses it, exit 3, no-steps, or step-absent under --after. On walk-check, walk-new
and walk-append, --answer, --roles, --covers and --after without --record are a usage error, as --record on walk-stamp,
walk-record or walk-attest is, and walk-check's --claims with --record.

A written line takes the file's line ending, its first line's that has one, and a last line with none gains it where
a line is written after it. walk-stamp, walk-record, walk-append, walk-retarget, walk-remove and walk-attest keep every
line they do not write -- but the steps walk-append --record --after drops, the step walk-remove removes and the entries
walk-attest --prune removes -- byte for byte and in order, and check that before they write, with that the file they
would write reads in shape as the change asked; they write as edit does, a new file beside the walkthrough renamed over
it, the walkthrough read again immediately before the rename and refused, exit 3, changed-while-reading, where it no
longer holds the bytes they read; and after it they read the walkthrough back and require the bytes they wrote. Where
the walkthrough already holds them they write nothing. walk-new reads the file it created back the same way, and
walk-restore writes the copy's bytes the same way, its refusal before the rename blob (above), and walk-mend its own as
walk-stamp does. On exit 3 each prints {"refused": "<why>", "line": <n>|null, "reason": "<word>"|null}, <why> one of
shape (the walkthrough, or, under --record, the record, out of its shape, line and reason as walk-check gives them),
record-form (walk-append --record: the record out of its form, line and reason as walk-check --record gives them, or
holding a unit not --id, line null and reason unit, which no shape or form reason is; walk-mend --record: a form it
cannot mend; walk-new taking from the record: the record out of its shape or its form, line and reason as walk-check or
walk-check --record gives them, or holding a unit not --from's, line null and reason unit), record-absent (walk-new
taking from the record: nothing at the record's path by lstat, records absent or no entry of that name in it -- anything
else standing there is exit 2, as the record's reader refuses it), record-step (walk-new: a record_step naming no
recorded step, or one whose outcome is not confirmed), step-absent (walk-record: no step is --n; walk-append --record:
none is --after), attestation (walk-record --attestation: no entry is <n>), no-steps (walk-append, under --record too
where --after is not given: no steps: block, or no step in it and no attestation entry in the walkthrough),
too-many-steps (walk-append: above 200 steps, or a step number above 999,999,999, once appended; walk-attest: an entry's
number above it), result (walk-record: renamed or gone answered of a step not retargetable), class and keep
(walk-attest, above), renamed and name (walk-retarget, above; name's object holding n besides), step and kept
(walk-remove, above; kept's object holding why and by besides), blob and copy (walk-restore, above), too-large (the file
it would write above 1 MiB), changed-while-reading and exists (walk-new: an entry has the walkthrough's name, or the
record's).

align pairs two lists of walkthrough steps by the normalisation (--record, above) and prints indices alone; it runs no
git and writes nothing. --right names the skeleton's list. The left list is --left's, or the record --left-record names,
read as walk-check --record reads one: all its steps in file order -- confirmed, differs and the digest form of blocked
-- each indexed by its step number, which its form runs 1 to k. --left and --right each name a JSON object, at most
1 MiB, read for its steps member alone, every other key ignored, so that walk-new's --from serves as a left list
unchanged wherever it holds a step, as a capture's always does: 1 to 200 entries, each a full step -- action, target and
expect -- or, on the left alone, {"record_step": <n>}, each held as walk-new holds one; a list outside that class is
exit 2, with a line of its own for each side. A record_step takes, from the record --id names, its step <n>'s action,
target and expect, decoded by the form's own read, <n> a confirmed step; one with no --id is exit 2. The record,
--left-record's or --id's, is read only where one is asked for -- --id with no record_step reads none -- and after the
list files are held to their class, --left first; it is refused, exit 3, as walk-new refuses one: record-absent, then
record-form, with walk-check's or walk-check --record's line and reason, or, the record in its form, with line null and
reason unit where its unit is not the id that names it, --left-record's or --id's, its own id compared with no name;
then record-step (a record_step naming no recorded step, or one whose outcome is not confirmed). Two steps pair where
their normalised action and target, the bytes the digest form hashes, are equal; a record's digest step pairs with a
step whose action is the action it states, on a line of its own that the digest does not hold, and whose digest is its
target. The pairing has the length of a longest common subsequence of the two lists, and its pairs are chosen backwards
from the last: at each place, of the pairs that can stand there in a longest pairing, the one with the earliest
right-hand index, then the latest left-hand index -- so a tie leaves more of the skeleton after the last pair, to be
asked, never less, and the answer is one. Two paired steps' expects differ where the mappings of every key, kind
included, each value normalised as a target's value is, are unequal; a digest step holds no expect and is never
compared. It prints {"pairs": [[<l>, <r>]...], "expect_differs": [[<l>, <r>]...], "digest_pairs": [[<l>, <r>]...],
"left_unpaired": [<l>...], "right_unpaired": [<r>...], "last_pair": [<l>, <r>]|null, "left": <n>, "right": <n>}: each
index 1-based and each list ascending; pairs the pairing; expect_differs the pairs whose expects differ, and
digest_pairs those a digest step stands in; left_unpaired and right_unpaired each list's steps no pair holds; last_pair
the last pair, null where there is none; left and right each list's count. On exit 3 it prints {"refused": "<why>",
"line": <n>|null, "reason": "<word>"|null}, as walk-new does.

id-class tests --id, reading and running nothing, and prints {"unit_id": <bool>, "walkthrough": <bool>}: whether it is
in the unit-id class, and in --walkthrough's class below, which edit takes and walk-new holds its --id and its unit to
-- a walkthrough id, so null, which edit's --walkthrough also takes, to clear one, answers false.

in-the-way names what a merge, a switch or a pull that brings the commit of --ref into the checkout of --repo, by a plain
git command, takes away without a word: each file an ignore rule hides here that stands at a path that commit has
otherwise than HEAD, where it needs a folder, or in a folder that stands where it has a file. A merge is tried, in a store of
its own, so what it writes at no path of that commit counts too: in a folder one side has renamed, and a conflict's second
file, by git merge's name and by git pull's. It prints {"in_the_way":
[<path>...], "taken": [{"why": <text>, "move": <command>|null}...], "untold": <bool>}, each path relative to --repo: those at such a path first, in git's order, then the
others by name; and of a folder that holds more than one of them and no file git tracks or shows as untracked, the
folder alone. A repository of its own that stands where that commit has a submodule is left as it is, and not named. A
file only HEAD has is none, and neither is one no ignore rule hides, for which git stops by itself. taken is what git
removes with a submodule's folder, or, where it does not refuse to, with that of another repository here, where that commit has a
file or a link in its place, and,
in a sparse checkout, what it writes over though it refuses to in any other, a file nobody ignores among it, and what stands
where HEAD holds a file or a folder, which a merge git refuses puts back, a changed file that a sparse checkout's patterns
leave out, which such a merge takes off the disk, and what is staged in a folder whose place that commit takes: why,
and the command that moves it out of the repository, or into a stash where it is staged, null where no line can show its name and
where no stash takes it, as in a sparse checkout (git-read.py's all_lost, put_back, staged_lost and told). A path is in one of the two lists alone.
untold is true where git could not make a read this takes, as in a clone that lacks that commit's folders: more can then stand in the
way. Not seen is what a rebase puts back on the way. It
is the test workflows-core's own stops make (specs_git_handoff.py, in_the_way), to which --selftest holds it.

nav-test tests one file as a navigation file a drafted page's entry may be placed in, by the design's F4-D3 tests, in
order, the first that fails named, writing nothing. --file is the file, --page the new page and --root the content root
the page lies under, each relative to --repo, which must be a git work tree's top level; --row names the row whose
reference forms it reads: pages, summary, jekyll-data, sidebars-json and jupyter-toc, each a row of /docs-write's table
of conventional navigation files; profile, a file the profile's documentation_paths names; and nav-config, an existing
nav: config. It prints {"target": true, "sibling": <path>}, or {"target": false, "failed": "<word>"}: place, the file
read below --repo one segment at a time, each directory opened without following a link and the file a regular file by
lstat, opened without following one and never waited on, at most 248 KiB (253,952 bytes) -- 256 KiB (262,144 bytes),
the most nav-added reads, less 8 KiB of room for the one entry a write adds -- so a symbolic link at any segment, an
absent file, one of another kind, or one above 248 KiB is place, and no file outside the repository is read;
executed, a segment but the last opening with ., a file name opening with . but exactly .pages or .nav.yml, or a name a
build, a CI service or a host reads as its configuration or manifest, in any case: one opening mkdocs, or one of
docusaurus.config, _config, book, hugo, config, conf, package, pyproject, cargo, composer, deno, netlify, vercel,
amplify, buildspec, azure-pipelines, bitbucket-pipelines, readthedocs, _quarto, myst, _metadata, antora-playbook,
appveyor, cloudbuild, bitrise, codemagic, wercker, circle, codeship-services, codeship-steps, render, heroku, railway,
firebase, now, app, docker-compose, compose, serverless and skaffold, whole or followed by a dot and any extension -- so
no file under .github/ or .vitepress/, and no file whose name is on that list, is a target; form, a name ending none of
.yml, .yaml, .json and .md and not exactly .pages -- so a TOML file is none --, bytes not strict UTF-8, or, for a name
ending .json, text that is not one JSON value as a strict reader reads it -- json.loads, with no key twice in one
object, since a JSON reader keeps the last of two equal keys, and no NaN, Infinity or -Infinity -- so that a JSON file
nav-test passes is one whose held write nav-added can check by the same reading; sibling, the file holding, as a whole
token, the reference of no page git tracks under --root (`git ls-files -z --
':(literal)<root>'`) -- a page a path ending .md or .mdx, in the relative-path class, neither --page nor --file, whose
name without its extension is none of index, readme and _index in any case; and visibility, with --internal, the
file not under <root>/internal/ (internal/ where --root is .). A whole token is a maximal run of characters none of
ASCII whitespace, a quote, (, ), [, ], {, }, a comma and a colon, or, on one line, what lies between a ( and the next ),
or between a quote and the next of the same quote -- a form's own delimiters -- so that a reference holding a space, or
another of those characters, is found between them alone: [Start](Getting started.md) holds Getting started.md, and (a b
c.md) holds no b c.md. In a file whose name ends .json, a whole token is instead a string that is an element of an
array and stands alone on its line, the line one string literal and a comma or none, as nav-added reads a line -- the
one form beside which nav-added holds an added entry -- so that a reference that is an object's key or value, as in
{"type": "doc", "id": "<p>"} or {"title": "A", "url": "/<p>/"}, or that shares its line with another token, as in a
list written on one line, is no sibling, and a file holding no other is no target. A page's references, by row:
under pages, summary and jupyter-toc, its path relative to --file's directory, where it lies under it; under
jekyll-data, /<p>/ and /<p>.html, <p> its path relative to --root without its extension; under sidebars-json, its doc
id, that <p>; under profile, every row's forms; and under nav-config, those and its path relative to --root -- each
path, relative to the file's directory or to --root, tried as it is and without its extension, each with and without a
leading ./. sibling names the first page, in the listing's order, whose reference
the file holds, by its path relative to --repo.

nav-added holds a write to a navigation file to exactly one entry of the row's form, inside the list of a sibling's
entry, that changes how no line of the copy parses: --copy names the copy of --file the caller took before the write, a
regular file of at most 256 KiB, and it compares the two line by line, as bytes, each line split after its \n and
keeping its own ending, writing nothing; --repo must be a git work tree's top level, as for nav-test, since a sibling is
a page git tracks. It prints {"held": true, "added": [<first>, <last>]}, the added run's first and last line in the
file, 1-based, or {"held": false, "reason": "<word>"}, its tests in this order: link, the file failing nav-test's place
read with 256 KiB in place of its 248 KiB, the room nav-test leaves being the entry's; changed, a line of the copy that
does not stand in the file, in order and unchanged, or a file of no more lines than the copy that is not it; runs, every
line of the copy standing but the added lines not one run; long, a run of more than 20 lines; then the run's own, by its
target's class -- JSON, a file whose name ends .json, Markdown, one that ends .md, and YAML, every other file and every
nav: config -- each target's reading of the copy, and of the file, made once. A YAML target's are, in order: yaml, under
every row, where the copy, lexed line by line by this script's own reading -- its value read and that read's reasons
block-scalar, unclosed-quote, unclosed-flow and continuation -- holds anywhere, before the run or after it, a line that
reading cannot bound, since a key past it may replace the run's list unseen: a document marker, --- or ... at column 0,
but a lone --- as its first line, spaces and a comment after it or none; a flow collection left open, a value the read
refuses, a ? key, a tag or an anchor before a key, a multi-line quoted key, a tab in an indent, a line not strict UTF-8,
or one holding a break YAML reads in it, a CR not before its \n, U+0085, U+2028 or U+2029 -- a flow collection spread
over lines, as Prettier leaves a long one, or standing on the line below its key, being read as if it stood on one line,
each of its lines a construct's, save one that holds a comment, or whose lines but its closing bracket's stand no deeper
than its key, which is left open --; changed, under every row,
where a mapping of the copy holds a key twice, since YAML keeps the last of two equal keys and drops what the first
holds -- two key lines at one column under one parent, a key after a line's "- " opening a new item's mapping and a
shallower line closing each deeper one, a quoted key compared as the scalar it reads as, and any two plain keys of a
form YAML may read as other than a string, a null, a boolean, a number, a date or a Ruby symbol, compared as equal
whatever their values, so that 1 and 2 refuse as 1 and 1.0 do -- or where the copy holds a key that reading cannot read:
one holding a \, plain or quoted, an alias, or <<, plain or quoted, the plain one YAML's merge key, which merges a
mapping's keys into its parent's and drops those the parent holds (a key after a tag or an anchor, a ? key or a flow
collection as a key is one too, but stops that reading, so gives yaml first); under nav-config, changed where the last
key at column 0 above the run, a line opening - and a space there passed over, is not nav: with nothing after its colon
but spaces or tabs and a comment -- so that no entry joins plugins:, markdown_extensions:, extra_javascript: or any
other key's list -- or where an added line's key, the text before its first colon that a space, a tab or the line's end
follows, past its indent and any "- " entries, one pair of quotes around it stripped, is hooks, plugins,
markdown_extensions, theme or INHERIT, R8's denylist; yaml where an added line is not strict UTF-8, holds a character
the relative-path class refuses, a tab among them, or U+061C, U+200E, U+200F, U+FEFF, U+FFFE or U+FFFF, holds a comment,
or holds !, & or * outside a quoted scalar or a quote it does not close -- a quote opening a quoted scalar only where
YAML begins a node, at the line's start past its indent, after a sequence entry's "- " there, or after a mapping's ": ",
and anywhere else being a plain scalar's own character; yaml where the run is not one entry: a first line, its indent in
spaces, then "- " and a scalar, or a key, a colon, spaces and a scalar, and only after such a key further lines at that
key's column, each a key, a colon, spaces and a scalar -- a key a quoted scalar or plain text opening with none of
YAML's indicators, a scalar a quoted one closed at its line's end or a plain one opening with none of them, holding no
": " and not ending with a colon, so that no line of the run leaves a node open for the next -- and its keys, read as
the copy's are, hold none twice and none that reading cannot read, since YAML would drop the first of two; yaml where
the copy, in that reading, has before the run a construct still open there, or a construct that holds the copy's line
after the run: a block scalar; a value continued on deeper lines, the value written on its key's line or, where that
line holds the key alone, on the next line deeper than the key that opens neither an entry nor a key; or a quoted scalar
left open; or where the run lies deeper than the column of the value before it, which it would continue; yaml where the
copy's first line after the run that is neither blank nor a comment lies deeper than the run's dash, which the entry
would adopt; reference where no value of the entry equals one of the page's forms, nav-test's under --row, a key never
counting; and changed where neither neighbour is a sibling: the nearest line at the run's indent before the run, or
after it, with no line shallower between them, lines deeper, blank, comments or inside a construct passed over, that
opens an entry of the run's shape -- as many lines, the same keys after its first, and the same first key but under
nav-config and pages, where the first key is the entry's title, and free -- whose value in a line that holds the page's
reference in the run equals a form, of the same kind as the page's there, of a page git tracks under --root (`git
ls-files -z`) other than --page and --file, an index page among them, its kind the path, the
permalink, the doc id or the path from --root, as it is or without its extension, with or without ./. A Markdown target
takes a write only where the whole file with the run, and the copy, is a plain summary: every line blank, spaces only;
an ATX heading at column 0, # to ######, then a space and text or nothing; a thematic break at column 0, exactly ---,
*** or ___, never --- directly after a marker-less link line, which would make it a setext heading; a whole-line HTML
comment at column 0, opening <!-- and holding --> past it; a setext title, a line at column 0 in a label's characters
directly followed by = alone; a list line, its indent in spaces, its marker -, * or + and exactly one space, then a
link, [<text>](<ref>) with nothing after it but spaces, <text> holding none of the backslash, the backtick, [, ], < and
>, <ref> no space, no backslash, and none of (, ), < and >, and empty as an mdBook draft chapter's may be, or a label,
text opening with a letter or a digit, no ordered-list marker at its start, and holding none of the backslash, the
backtick, <, >, ~, [, ] and |; or a marker-less link line at column 0, which, and a setext title too, may follow only
the file's start, a blank line, a heading, a break, a comment, a setext heading or another marker-less link line -- and
no line holding a tab or a CR. A list block runs from its first list line to the next heading, break, comment, setext
heading or marker-less line, blank lines not ending it; its first list line is indented 3 columns or less, and each
later one sits at the indent of an item still open on the path to the previous list line, that item's sibling, or from
the previous list line's content column, its indent + 2, to that column + 3, its child; any other indent is no plain
summary. Its rules are: changed where the run is more than one line, its line is not strict UTF-8, holds a character the
relative-path class refuses or U+061C, U+200E, U+200F, U+FEFF, U+FFFE or U+FFFF, either file is no plain summary, the
run's line is no list line opening with a link, or a list line is its child, which it would adopt; reference where its
<ref> equals none of the page's forms; and changed where neither the list line before it nor the one after it with the
same parent in its block is a link line of its marker -- a different marker at one level starting a new list -- whose
target is a sibling's form of the same kind. A JSON target's are: changed where the run is more than one line, its line
fails the same character rule or is not one string literal and a comma or none, or the copy's first line after it that
is not blank lies deeper than it; reference where the literal equals none of the page's forms; changed where neither the
copy's line directly before the run nor the one directly after it, blank lines passed over and no other line, is a
string-literal line at the run's indent whose literal is a sibling's form of the same kind; and changed where the file
with the run is not one JSON value as nav-test's form test reads one -- as a run with no comma before a line of its
list, or a comma left before the list's close, leaves it -- so that a held write leaves the file one a JSON reader
reads. Only in a JSON target may the line directly before the run differ from the copy's by a comma alone, before its
own ending, as a JSON list needs. Where the file reads as the copy with one run inserted in more than one way, as a run
beside lines of its own text can, every way is tried, the latest first and the comma's last, and the file is held where
one way's run passes, since each gives the file's bytes; otherwise the reason is the first way's.

release-drafts reads a release's drafts for /docs-write: each --path, a release-notes.md under the specifications tree
of --specs, the specs repository's top level, at --commit, by object id as moved reads a backlog -- `git ls-tree -z
--full-tree <commit> -- ':(literal)<path>'`, then `git cat-file -s` and `git cat-file blob` on the object id it lists --
so no filter or textconv runs, nothing is fetched and the working tree is never read; a <path> outside ASCII that the tree
does not hold so is looked for in its other spelling, composed for decomposed or the reverse (_tree_path), and is named in
every print as --path gave it. A path the tree holds no entry at is absent, never refused; and so is one that names, in
another spelling, a file an earlier --path named, so that no draft is read twice.
It takes every --path's entry and size first, in --path's order, before it reads any blob, and
refuses, exit 3, file, the first whose entry is no regular file's blob -- a symbolic link's, whose blob is its target's
name, a tree's or a submodule's (not-regular) --, whose blob cat-file -s sizes above 1 MiB (too-large), whatever the
sum, or whose size takes the sum of the files' sizes above 16 MiB (too-large-total). It then reads each blob, in
--path's order, and refuses, exit 3, file, the first whose bytes are not strict UTF-8 (not-utf8) or hold a C0 control
character other than TAB and LF, a CR not before its \n, which ends a line for CommonMark and never for this outline,
DEL, or a C1 control, U+0080 to U+009F (control) -- a CR before its \n, U+2028, U+2029 and the bidirectional controls
are a page's content, not the file's shape, and stay as the drafts hold them -- or, exit 3,
outline, the first out of release-notes' outline, the release-note-types reference's section 1, of three levels -- a
version's # heading, a section's ## heading and a draft's ### title. It reads each file one line at a time, its lines
split on \n alone, a CR ending one only before its \n. It holds each file's bytes and, once for each version heading the
file holds, the spans of that heading's sections, none of its lines: a section's span is read again for a body, and each
draft is written into the body as it is read. So what it holds is a few times its input, save one entry for each
distinct version heading, held for each file that holds it and once in the listing it prints, which files of many
short, distinct headings make tens of times their size -- a residual. A heading is a line opening, past at most three spaces, with 1 to 6 #s and then a space,
a tab or the line's end; no setext heading counts. A fenced code block opens on a line of at most three spaces and three
or more backticks, with no backtick after them, or three or more tildes, and closes on a line of at most three spaces
and at least as many of its character, with nothing after them but spaces and tabs. In a section, outside a fence, a
scope comment opens on a line opening, past at most three spaces, with `<!-- release-note scope:`, and a marker opens on
one opening so with `<!-- superseded by`; each is a comment, running to the line holding -->, its first in the one-line
form. Any other line there opening so with <!-- opens an HTML comment of another kind: text where the line holds -->,
and refused where it holds none, whatever line closes it. Any other line there, outside a comment too, opening, past at
most three spaces, one of CommonMark 0.31.2's raw HTML blocks of another kind opens a block of text: type 1, <pre,
<script, <style or <textarea, in any letter case, then a space, a tab, > or the line's end; 3, <?; 4, <! and an ASCII
letter; 5, <![CDATA[; 6, < or </ and one of the spec's block tag names, RN_HTML_NAMES, in any letter case, then a space,
a tab, the line's end, > or />; and 7, a whole open or closing tag, of any name -- an open tag of type 1's names
among them, which the spec's text excludes and markdown-it-py does not, so the outline fails closed --, alone on the
line past its containers' markers, where no paragraph is open and the line is no paragraph's lazy continuation, as
CommonMark reads both (_RdBlocks). Types 1 and 3 to 5 run to the line holding </pre>, </script>, </style> or
</textarea>, in any letter case, ?>, > or ]]>, their first where it holds it, or to the file's end; types 6 and 7 to the
line before the next blank one,
or the file's end. No line inside a fence is a heading, a scope comment or a marker; none inside a comment opens a
fence, another comment or a block; and none inside a block opens a fence or another block. A section's lines are read in
CommonMark 0.31.2's block structure (_RdBlocks; F9-D1): its block quotes, lists and list items, each item's content
column -- the marker's own indentation, its width and the 1 to 4 columns after it, or 1 where 5 or more or none follow
-- and the leaf open in the deepest; a tab to the next multiple of four, one a marker takes in part counted by the
columns it leaves; a blank line closing the outermost open block quote with all inside it, and the deepest list item
where it holds no block; a line blank past the block quote markers it continues read as a blank line by the containers
inside them, down to the next open block quote; a list outliving its last item until a line that is neither blank nor an
item of its kind; and a lazy line, one that fails to continue at least one container and opens no block where a
paragraph is the deepest leaf, continuing that paragraph and closing nothing. Each rule above holds inside a list item
or a block quote too, its three columns counted from the container's content, but no line inside one is a heading, a
scope comment or a marker of the outline, and a fence, indented code or a raw HTML block opened inside one ends where
CommonMark ends it, at the latest with its container. The model counts its steps -- one a line; one a container a line
that is not blank tries to continue, the first it fails included; one more on a blank line or on such a blank rest; one
a pass of the block-start loop; one a character each cursor scan reads, the one it stops at included; and one a
character a line's text is copied out -- which the self-test holds to 32 a byte on its five texts. Line 1, less a byte
order mark, where it opens `# Release notes — `, is the file's title, set aside. A heading's text is its content as
CommonMark 0.31.2 reads an ATX heading's: the rest of its line after its #s and the space or tab after them, its
leading and trailing spaces and tabs stripped, and then a closing run of #s, where a space or a tab precedes it or it
is the whole text, stripped with the spaces and tabs before it -- so # 2.0, a 2.0 heading indented up to three spaces,
one with a tab after its # and # 2.0 # all have the text 2.0, and #2.0 is no heading. Each level-1 heading but the
file's title opens a part of the file,
which runs to the next: a version heading's where its text is in the version class, ^[A-Za-z0-9][A-Za-z0-9._+-]{0,63}$
-- save where that text is Unreleased, in any ASCII case, whose part is set aside, counted nowhere --; and otherwise a
heading outside the class, counted in outside_class and never printed, a `# Release notes — ` line past line 1 among
them. A ## heading in a part opens a section, which runs to the next heading of level 1 or 2, where its text is one of
Breaking changes, Feature updates and Fixes. A file out of the outline is refused at its first line so, with one
reason: before-version, a line other than a blank one, which holds spaces and tabs alone, before the first part;
section, a level-2 heading whose text is not one of the three;
version-text, a line other than a blank one in a part before its first section; level, a heading of level 4 to 6 in a
section; fence, a fenced block left open at the file's end, at its opening line; comment, a scope comment or a marker
whose lines reach a heading, or the file's end, before one holding -->, at its opening line, or with anything but
spaces and tabs after its -->, at that line, since that text would be on no page, or an HTML comment of another kind
whose first line holds no -->, at that line, at any depth, since a # line inside it would be read as a heading, and
inside a list item or a block quote its container ends it before its -->; conflict, a line outside a fence that opens
with seven < or seven > and then a space or its end, as git leaves at either end of a conflict, in place of any other
reason for that line; html, a raw HTML block of another kind, at its first line, at any depth, that holds a line which,
past at most three columns of its container's content, is a heading or a scope comment's or a marker's first line,
which CommonMark reads as the block's text, or, of type 1 or 3 to 5, ends before its end condition -- at the file's
end, or where the list item or block quote holding it ends -- since its element would stay open on the page after it;
and nested, a scope comment's or a marker's first line where
CommonMark opens a comment block with it inside a list item or a block quote, at that line, since /release-notes writes
each outside every container. Every part is held to the outline, Unreleased's and one outside the class too. A version's
drafts are, under each of its version headings, each section's lines less those that are no draft's (F6-D3): each scope
comment; and each superseded note, from its marker's first line up to the line before the next scope comment or marker,
or the section's end -- save that a scope comment it reaches from the marker's last line across blank lines alone is the
note's own, left out with it, the note then running on past it to the next; a scope comment it reaches across a line
that is not blank is no note's own: the note ends there, and that scope comment's draft stands. Each scope comment left
opens a draft, which runs to the next scope comment or marker, or the section's end, and
the text before a section's first is a draft too, the legacy drafts that carry no scope line, as the section holds them;
each draft loses its leading and trailing blank lines, and one of blank lines alone is none. A draft's key is the first
word after `<!-- release-note scope:` on its scope comment's first line, up to any -->. Without --title or
--version-index it prints {"absent": [<path>...], "outside_class": <n>, "versions": [{"heading": <version>, "files":
[<path>...]}...]}: absent each --path the tree holds nothing at; outside_class the level-1 headings counted, in every
file read; versions each version heading's text once, by first appearance, the files in --path's order and each file's
lines in theirs, each with the files holding it -- every path in --path's order, one given twice read once. With --title
<version> it also prints, writing nothing, "title_index": <k>|null, the 1-based place in versions of the entry whose
heading is --title, whole, as text, or null where none is; "files", the files holding that heading, and "lacking", every
other file read, an absent one staying in absent alone; "sections", {"Breaking changes": <n>, "Feature updates": <n>,
"Fixes": <n>}, each section's drafts under that heading; "keys_twice", each key two or more of those drafts name, by
first appearance in the body's order (below), printed only where it is in workflows-core:addressing section 1's key
grammar, ^[A-Z][A-Z0-9_]*(-[0-9]+)+$, and otherwise named nowhere; and "major", --title's leading ASCII digits after one
optional leading v, as a string, or null where it opens with no digit. Where title_index is null, files is [], lacking
every file read, each section 0 and keys_twice []. With --find beside --title, --path may be left out, and the version's
other drafts files are looked for too. A candidate is a file, or a symbolic link, named release-notes.md under the
commit's specifications tree that no --path names -- a folder there that is a link or a submodule is not entered, and is
named nowhere -- in the order `git ls-tree -r -z --full-tree <commit> -- ':(literal)specifications/'` lists them, and a
file is read by its object id as a --path's is. One whose bytes do not hold --title's text, less a v that opens it
before a digit -- as it stands, or with a NUL between its characters, as UTF-16 has it -- is passed over, named nowhere.
One that holds it is found where a version heading in it is --title, and doubtful where a --path's file would be
refused, which here refuses nothing, by that refusal's reason: one of the outline's, not-utf8 or control. Read, with no
heading that is --title, it is doubtful by the reason heading where a level-1 heading of it outside the version class
holds that text as a number of its own, as # 2.4 — 2026-12-01 does for 2.4 and # 2.4.1 — 2026-12-20 does not, or where a
version heading in it is --title but for that v, as v2.4 and 2.4 are to each other; and passed over otherwise, a version
heading that is any other text being another version. One that is not read is doubtful whether or not it holds that
text, since nobody knows: link, a symbolic link, whose target is not followed; not-read, git not giving its blob, as in
a clone that lacks it; too-large, above 1 MiB; and too-large-total, above what the --path files and the files found
before it leave of 16 MiB, of which a file passed over, or doubtful, uses none. It then prints what --title prints for
the --path files and, after them, the found ones, as if --path had named those too, so that title_index, files, lacking,
sections and keys_twice hold for a body call given those paths in that order; and, after major, "found": [<path>...],
the found files, in that listing's order, "doubtful": [{"path": <path>, "reason": "<word>"}...], first each file of
lacking that is doubtful by the reason heading, by the rule for a candidate, in --path's order, and then the doubtful
candidates, in that listing's, and "outside": <n>, the candidates whose path is outside the release-artifact-path class,
which it prints nowhere, counted where their bytes hold that text or are not read. A --path's file is refused as without
--find, before any candidate is looked for. With --version-index <k>, a place in versions, and --out it writes entry
<k>'s body to --out and prints {"version_index": <k>, "files": [...], "lacking": [...], "sections": {...}, "keys_twice":
[...], "sha256": "<hex>"}, those four as --title prints them for that entry, and sha256 the body's SHA-256
in lowercase hexadecimal. The body is, for each section in that order that holds a draft, `## <name>` and a \n, a blank
line before it but the first, then each of its drafts -- from each file in --path's order, each of its parts under that
heading and each of their sections of that name, in file order -- a blank line before each, and after that blank line,
before a draft whose first line would otherwise be read on inside a list or indented code the draft before it in that
section leaves open, the line <!-- --> and another blank line (F9-D4); directly after a draft that leaves a fenced code
block open inside a list item, the line <!-- -->, before the next draft's blank line or the next section's, such a draft
running on through the blank lines after it, which are that block's text; and each draft's lines byte for byte, its last
given a \n where it has none: no version heading, no title line, nothing else. --out is created
exclusively, mode 0600, relative to its parent's descriptor opened without following a link, and through no link: an
entry --out names when it is made is exit 2, nothing written. Where a write after the create fails, it exits 2, and
removes the file it made where --out still names that file, by the device and inode the file's descriptor gave -- a test
that narrows the window in which another writer's file, renamed over it, could be removed, to the moment between the
test and the removal, and does not close it -- and leaves it where the descriptor gave none: a caller never reads --out
after an exit but 0. It never prints a draft's text. On exit 3 it prints {"refused": "outline", "path": <path>, "line":
<n>, "reason": "<word>"} or {"refused": "file", "path": <path>, "reason": "<word>"}, the first refusal in the order
above -- every entry and size before any file's bytes -- and writes nothing.

release-page writes a release unit's What's new page for /docs-write: the page --page names, relative to --repo,
whose body is the file --body names, the body release-drafts wrote. It reads that file as a regular file by lstat,
opened without following a link and never waited on, at most 32 MiB, else exit 2, and refuses, exit 3, hash, where
its SHA-256 is not --sha256. It reads the page-level marker out of the evidence-contract reference as backlog-run.md
section 10.1's program reads it, by the phrase "this page-level marker, character for character: ", and refuses
marker where that file cannot be read as UTF-8 text, gives no marker in those words, or gives one holding a character
the relative-path class refuses. It reads the working backlog as edit does, exit 2 where it is unreadable or out of
shape, and refuses unit where no entry, or two, hold --id, or where the entry names no one release surface: the one
surface whose id is the text of its surface: and whose kind is release -- the entry naming none (null, ~ or empty),
no surface or two of that id, or the surface's kind absent, given twice or not
release, each refusing it. Each value is compared as its text as a one-line scalar -- a plain one's own, a quoted
one's with its quotes and escapes read. A surface is read only as an item of the block sequence directly under the
top-level surfaces:, opening with "- " and a key, its keys those at that key's column, or written as a flow mapping on
its line, its keys that mapping's own. The entry's type and audience, each in --status's class, and its visibility,
public or internal, are what the page carries; one absent, given as a block or a flow collection, or outside its class
is exit 2. It refuses version where --version is not, whole, the title of that release surface -- the title absent,
given twice or not a one-line scalar among the causes. Then it refuses place: for a unit whose visibility is internal, a
--page not under <root>/internal/ (internal/ where --root is .); a directory on --page's path below --repo that is a
symbolic link or anything but a directory, or that is swapped for another between its test and its open -- each tested
by lstat, opened relative to its parent's descriptor without following a link, and held to that lstat's device and inode
--; and a --root, or a directory on it, that does not exist, so that the deepest directory on the path that exists lies
inside <top>/<root>. Under --order --major <digits> it refuses order where the page's directory, relative to --root,
is not exactly whats-new/v<digits>, or <digits> is not --version's major, its leading ASCII digits after one optional
v -- which an internal unit's page, under <root>/internal/, never passes. It refuses exists where the page's directory
exists and any entry has the page's name there, a link naming nothing among them. Every refusal so far is made before
anything is made or written. Then the convention read: it lists the pages git tracks under --root, `git
ls-files -z -- ':(literal)<root>'`, each path ending .md, and takes the page's directory, or,
where the listing holds no such page directly in it, the nearest directory above it within --root that holds one --
none at all giving neither answer, and a directory the listing names that does not exist neither -- and reads at
most 200 of its pages, in the listing's order, each through that directory's descriptor above: a regular file by
lstat, opened only then, without following a link and never waited on, and held to that lstat's device and inode,
a link, a FIFO, a device or any other file but a regular one skipped and never opened; at most 64 KiB of each, the
line that cap cuts read as none. A page counts only where its first line is ---, a byte order mark before it
allowed, and a line of --- or ... closes its frontmatter within its first 256 lines, spaces, tabs and a CR after
either allowed: published where a line before the close is published: at column 0, followed by a space, a tab or the
line's end; and meta where one is meta: at column 0 with nothing after its colon but spaces, tabs and a comment, and
its block -- the lines after it up to the next at column 0 that is neither blank nor a comment -- holds content-type:
at the column of its first key. Nothing of a page but those two answers is kept, printed or written. Then it makes
each directory missing on --page's path, one segment at a time, by mkdir relative to its parent's descriptor, mode
0777 less the umask, and opens it without following a link -- a link or anything but a directory there by then, as
another writer could put, refuses place, and so does a directory there that is not empty once opened -- another
writer's put in its place, or the one it made with another writer's entry already in it -- and creates the page
exclusively, mode 0666 less the umask,
relative to its directory's descriptor and through no link, an entry there by then refusing exists. A refusal after
a directory was made removes, deepest first, each directory this call made, only where its parent's descriptor
still finds there, by device and inode, the one it opened as made, and only where it is empty -- a test that narrows
the window in which another writer's directory, renamed over it, could be removed, to the moment between the test
and the removal, and does not close it; nor does it close the window between the mkdir and the open, in which an
empty directory another writer puts at the name is opened, held and removed as this call's -- and is exit 3 only
where every one was removed: where another writer's entry in it, or a link or a directory swapped for it, keeps one, the
call exits 2, what stands on the path left as it stands. A mkdir that fails is exit 2, each directory made before it
removed so. A write after the create that fails is exit 2, the page removed where its name still names the file it made,
by the device and inode its descriptor gave, as release-drafts removes its body, and left where that descriptor gave
none, each directory it made then removed so. The page is, each line ending \n:
---; title: "<version>"; description: "What changed in <version>."; type:, audience: and visibility:, the unit's;
evidence:, then, for each --path in --path's order, one given twice written once, `  - { kind: artifact, path:
<path>, ref: <commit> }`; review_by: <--review-by>; published: <--today>, where the convention read found published;
meta: and `  content-type: release-notes`, where it found meta; order: <n>, under --order, n 1000000 less 1000 times
the version's minor and less its patch -- the leading ASCII digits of its second and third dot-separated parts, 0
where a part is absent or opens with no digit, each capped at 999 --; ---; a blank line; on an internal unit's page
<!-- docs-visibility: internal --> and a blank line; the page-level marker; and, where the body holds any byte, a
blank line, <!-- prettier-ignore-start -->, a blank line, the body's bytes, a blank line and <!-- prettier-ignore-end -->,
between which two Prettier changes nothing, so that a page it formatted still reads as unedited. title's and
description's values are double-quoted, and each other value is written as unit-brief.md section 3.3 step 2 says, plain
where a plain scalar holds it and otherwise double-quoted, \ and "
escaped: one holding ": " or " #", opening with a YAML indicator, or holding [, ], {, } or , inside evidence:'s flow
mappings, and one a plain scalar would not hold as its text -- empty, opening or ending with a space, ending with a
colon, or one YAML reads as no string, as an object id of digits alone would be; the dates and the order are plain.
Every value it writes has passed a class test that holds no line break, control character or bidirectional control.
It prints {"page": <path>, "sha256": "<hex>", "published": <bool>, "meta": <bool>, "order": <n>|null,
"created_dirs": [<path>...]}: page --page; sha256 the page's SHA-256 in lowercase hexadecimal; published and meta the
convention read's answers; order the one written, or null; and created_dirs each directory it made, relative to
--repo, outermost first. On exit 3 it prints {"refused": "<word>"}, <word> one of exists, hash, marker, unit, version,
place, order and encoding, and has written nothing, no directory included.

The arguments are tested before anything is read or run: --id against the unit-id class; --walkthrough against the same
class, less every value YAML reads, written plain as edit writes it, as something other than a string -- a null,
boolean, integer, float or date of YAML 1.1 or of YAML 1.2's core schema, such as null, true, y, 017, 0x1f, 1_000, 1.5,
1e3 or 2026-11-18 -- which would not read back as an id, null as no walkthrough at all (the refusal is a little wider,
refusing a few spellings of digits, _ and . that YAML reads as strings, such as 0_8 or 2026-1-5); --base against the
branch class; --status, --from and --block against ^[a-z][a-z-]{0,31}$, less the words YAML reads as something other
than a string (null, true, false, yes, no, on, off, y, n); --page-path against ^[A-Za-z0-9_][A-Za-z0-9._/-]*\.md$ with
no empty segment and no segment that opens with ., . and .. among them; --repo, a directory, which moved and edit also
hold to being a git work tree's top level, and export to the absolute-path class -- opening with /, and holding no
control character, U+2028, U+2029 or bidirectional control -- and to being a clone's top level, as its paragraph says;
--commit against ^[0-9a-f]{40}([0-9a-f]{24})?$; --out and --manifest against the absolute-path class, each absent by
lstat, in a parent that is a real directory by lstat, and not naming one entry -- one base name in one directory,
however spelled; each --path against the relative-path class -- not empty, opening with neither / nor -, holding no ..
segment and none of those characters -- valid UTF-8 and at most 4,096 bytes. A walk verb's --id is in the unit-id class,
walk-new's in --walkthrough's, since it writes the id plain; align's --id and --left-record in the unit-id class; --page
in the page-path class, as --page-path, and at most 4,096 bytes; --blob and --was in the object-id class, as --commit;
--at in the stamp-time class; --n, --attestation and --after each a step number; walk-check's --claims in the
absolute-path class, absent by lstat, in a parent that is a real directory by lstat; --answer, --from, --keep, --roles,
--covers, --left and --right in the absolute-path class, the file each names a regular file by lstat, opened without
following a link and never waited on, its content held as its verb's paragraph says -- walk-restore's --from refused,
where it is not so, exit 3, copy, as its paragraph says. nav-test's and nav-added's --repo is held, as moved's and
edit's is, to being a git work tree's top level; their --file is in the relative-path class with no empty or . segment,
and so is --root, or it is .; --page in the page-path class, at most 4,096 bytes, and under --root; --row one of
nav-test's seven rows; and nav-added's --copy in the absolute-path class, the file it names held as nav-added's
paragraph says. release-drafts' --specs is in the absolute-path class, a directory, held to being a git work tree's top
level, and --commit in the object-id class, naming a commit there (`git cat-file -e <oid>^{commit}`); each --path is
read as UTF-8 whatever the locale's codec, os.fsencode(<the argument>).decode("utf-8", "surrogateescape"), refused where
that holds a surrogate -- bytes that are not strict UTF-8 -- and held to backlog-run.md section 3's
release-artifact-path class -- specifications, one folder or more, each opening with a letter, a digit or _ and holding
letters, digits, combining marks and . _ @ + - alone and no .., then release-notes.md -- and reaches git as that text's
UTF-8 bytes, no other argument decoded so by the script itself (each is decoded as UTF-8, below); --title is in the
version class; at least one --path is given, save under --find, which is given with --title alone; --version-index is in
^[1-9][0-9]{0,8}$, given with --out and never with --title, one past versions being exit 2; and --out is held as
export's. release-page's
--repo is held, as nav-test's is, to being a git work tree's top level; each argument it writes into the page --
--version, --commit, each --path, --review-by and --today -- is read as UTF-8 whatever the locale's codec, as
release-drafts' --path is, before any class test, and one that holds a surrogate refuses the run, exit 3, encoding,
nothing read or run; then --id is in the unit-id class, --root and --page are held as nav-test's are, --version is in
the version class, --commit in the object-id class, each --path in the release-artifact-path class, --review-by and
--today in ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ and a calendar date, --body in the absolute-path class, --sha256 in
^[0-9a-f]{64}$, and --major in ^[0-9]{1,20}$, given with --order and never without it. id-class answers for its --id
rather than refusing it. in-the-way's --repo is held as nav-test's is, and its --ref opens with refs/ and is in the
branch class whole. --own-moves, --records, --clear-stale-reason, --whole, --record, --prune, --internal, --find
and --order take no value;
export takes --whole, a --path, or both, and any --omit beside them; align takes --right and exactly one of --left and --left-record, and --id with
--left alone; a walk verb takes every flag its usage line names outside brackets, exactly one of two in parentheses, and
the flags bracketed after --record only with it, --answer then required. A flag given twice (--id to moved and to
reason-marks, --path and --omit to export, and --path to release-drafts and to release-page, aside), or as
--flag=value, refuses the run. <top>/.dev-workflows must be a real directory and the backlog a regular file, both by
lstat: a symbolic link to either is refused, never followed,
and the backlog is opened without following a link and never waited on.

What it prints of the backlog, a walkthrough, a record, a ref, a worktree, a navigation file, a drafts file or an
argument is line numbers, counts, fixed words, align's step indices, moved --records' booleans, and values that passed
a class test: a unit id, a walkthrough's or a record's id and unit and a slot in the unit-id class, a branch name in the
branch class, a worktree's path in the absolute-path class, a status moved presumes in the status class, the schema
version's digits, a --path in the relative-path class, a stamp's page and blob in the page-path and object-id classes,
walk-retarget's, walk-remove's, walk-restore's and walk-attest's blob in the object-id class, walk-retarget's field, a
key of a step's expect in the line shape's key grammar, a step number, a capture's image in the image-path class,
nav-test's sibling, a page git tracks, in the relative-path class, release-drafts' --path, and each path --find finds or
doubts, in its release form, version
heading in the version class, key in the key grammar, major's digits and body's SHA-256, and release-page's --page, in
the page-path class, each directory it made, a leading part of that --page, its page's SHA-256, its convention read's
two booleans and its order's number. A value that fails is counted, never printed, not even in an error; an observed
text, a note, a renamed, a claim, a why or a basis is never printed, nor a record's role, environment, precondition,
target or expect, nor a --roles or --covers file's text, nor a capture's shows, nor an image that is a URL, nor any text
of align's lists, of a navigation file or of its copy, nor a draft's text, which release-drafts writes to its --out and
release-page into its page alone, nor anything of a page the convention read reads. Outside --selftest it opens no file
but the backlog, a walkthrough under .dev-workflows/walkthroughs/, a record under .dev-workflows/records/, the JSON
files a walk verb or align names, the copy walk-restore's --from names, and those export makes, the navigation file
nav-test and nav-added read below --repo, the copy nav-added's --copy names, the body release-drafts makes, and, for
release-page, the body its --body names, this plugin's evidence-contract reference, and the pages git tracks in the one
directory its convention read takes, and writes nothing but the backlog, that walkthrough or that record -- walk-new
making walkthroughs, or under --record records, where it is absent -- and, for walk-check, the file its --claims names,
for export, the files under --out and the file --manifest names, for release-drafts, the file its --out names, and, for
release-page, the page --page names and each directory it makes on its path; it runs git as an argument list, never a
shell, with a 30-second timeout per call, or less where a budget has less left -- export's one cat-file --batch, 300
seconds, and moved's calls after its listing under its 240-second budget, its --records read's of the other worktrees
and the refs under a 20-second one besides (above) -- in its own environment less every variable whose name starts with
GIT_ but those that give git its settings, GIT_KEPT's, plus GIT_ASKPASS empty, SSH_ASKPASS_REQUIRE=never and LC_ALL=C,
and, for a call moved --records makes in another worktree, GIT_CEILING_DIRECTORIES naming the parent of that worktree's
real path and, for a main worktree listed by its git directory, GIT_DIR naming that; LANGUAGE is dropped. Each git call
is git-read.py's inert read, that script standing beside this one: it runs no program the repository's configuration names -- a file-system monitor, a filter, a textconv,
an external diff, a hook and gpg among them -- writes no index but the one a diff refreshes, reaches no remote and asks
nothing, and an object a partial clone lacks is a failed call. It is made once a run for each repository, worktree and
clone, by a few git calls that list its configuration, and again once the run has written a file; each of those calls,
at most four, and of the calls of git-read.py's changes(), at most eight where no submodule stands at a record's path,
is given its share of the time one call has. Where it cannot be made -- the configuration cannot be read, or git is
older than 2.31 and that names a filter or merge driver -- git counts as not answering. Git's stderr is never printed.

Exit 0: it ran, and the answer is the one JSON object on stdout -- for check, the shape in or out. Exit 2: it could not
run -- an argument outside its class, a usage error, --repo no directory or no work tree's top level, .dev-workflows or
the backlog refused as above or unreadable, git not run or not answering where moved must have an answer (HEAD, the
base, the branch list -- a branch git cannot read among them --, and under --records the ls-tree of a base or a ref
answering out of its form, or a ref's object id outside its class), the working backlog out of shape or not holding an
--id once (moved), a write that failed (the backlog unchanged), a backlog that changed while reason-marks read it, or
that did not hold its bytes once written, export's own -- --repo no clone's top level, --out or --manifest refused as
above, git not listing the commit or not giving a blob as it listed it, or a write of the export that failed, a partial
--out then left --, a walk verb's own -- walkthroughs or the walkthrough, or under --record, or where walk-new takes
from it, records or the record, refused as above or unreadable, the file --answer, walk-new's, walk-append's or
walk-attest's --from, --keep, --roles or --covers names outside its class, walk-check's --claims refused as above, or
its file not written, the file it made removed as release-drafts removes its --out, git not answering the blob call of
walk-retarget, walk-remove, walk-restore or walk-attest with an object id, nothing written, walk-new --record's --from
holding a unit not --id, the --covers test past its work cap, a write of the walkthrough or the record that failed, the
file as it was, or one not reading back as written --, align's own -- the file --left or --right names outside its
class, a --left record_step with no --id, records or the record refused as above or unreadable --, nav-test's and
nav-added's own -- git not listing the pages under --root, or the file --copy names outside its class --,
release-drafts' own -- --specs no directory, git not run in --specs or not naming it a work tree's top level, --commit
naming no commit there, git not listing a --path at it in its form, or, under --find, the specifications tree, as in a
clone made without folders, or not giving a --path's blob as it listed it or sized it, a --version-index past versions,
an entry --out names when it is made, or the body's write failing, the file it made removed where --out still names it,
as its paragraph says --, release-page's own -- the file --body names outside its class, the working backlog out of
shape, the unit's type, audience or visibility absent or outside its class, a directory on --page's path that cannot be
read or made, git not listing the pages under --root, the page's write failing, or a directory it made not removed by
it after a refusal or a failure, or swapped for another writer's entry, each as its paragraph says -- or an internal
error; stdout is empty and stderr holds one line, "backlog-lines: not run (<why>)", <why> fixed text. Two exits 2
follow edit's write, each with a <why> of its own: a write -- the edit's or its undo's -- not reading back as written;
and an undo not written, since the backlog no longer held the edit's bytes but another writer's. Exit 3: edit, or
reason-marks with --id, refused on the file's content before writing, the file untouched; export refused the commit --
commit-absent, blob-absent or over-cap, nothing created, or timeout or a blob-absent its cat-file --batch met, a
partial --out left and no manifest; or a walk verb refused on the walkthrough's content, or the record's, or
walk-attest on a --from entry's class, or walk-restore on a blob, or on its copy -- no regular file, a link, absent,
unreadable, above 1 MiB, or a blob not --was --, nothing written; or align refused on the record's content --
record-absent, record-form or record-step; or release-drafts refused a drafts file, outline or file, nothing written;
or release-page refused the page, nothing written, no directory included. Exit 4: edit undone; the file holds the bytes
it read. Exit 5: edit's undo failed on its own write, the backlog then read again and found to hold the edit's bytes
exactly -- where that read finds other bytes, the undo counts as blocked, and where it fails, as a write not reading
back, each an exit 2; stdout is empty, and stderr holds its one line, for a person to read. Only edit exits 4 or 5.
nav-test and nav-added exit 0 or 2 alone: every failed test and every refused write is an exit 0. So does in-the-way,
a read git could not make being untold. reason-marks,
release-drafts and release-page each exit 0, 2 or 3 alone. --selftest exits 0 when every case passes and 1 otherwise.

It decodes every argument as UTF-8 whatever the locale, as it reads its files: under a codec that is not UTF-8 it starts
itself again in Python's UTF-8 mode, first thing, as every script the plugins ship does (the block after the imports;
scripts/check-inline-python.py says why). -X utf8 given in any form keeps it as it is, -X utf8=0 among them.
release-drafts' and release-page's own decoding of their arguments stays, and holds those wherever it is not started
again, as under -X utf8=0. --selftest calls main in this process and starts nothing again.

drift-compare.py, beside this script, loads it as a module and takes names of it, private ones among them: its
case_names_taken holds each of them to be here, so a name changed here is changed there too.

Python standard library only.
"""

import codecs
import os
import sys

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

import argparse
import array
import ast
import bisect
import contextlib
import datetime
import errno
import hashlib
import importlib.util
import io
import json
import posixpath
import re
import stat
import subprocess
import tempfile
import threading
import time
import unicodedata

sys.dont_write_bytecode = True  # so loading git-read.py leaves no __pycache__ beside it

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    """The script `name`, beside this file, as a module; where it cannot be loaded, a run ends here."""
    try:
        spec = importlib.util.spec_from_file_location(name[:-len(".py")].replace("-", "_"), os.path.join(HERE, name))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    except Exception as e:
        if __name__ != "__main__":  # drift-compare.py loads this file, and names the one that is missing
            raise ImportError(name, name=name) from e
        sys.stderr.write("backlog-lines: not run (%s, beside this script, could not be loaded)\n" % name)
        sys.exit(2)


GR = _load("git-read.py")

BACKLOG_DIR = ".dev-workflows"
BACKLOG_NAME = "docs-backlog.yml"
BACKLOG_PATH = BACKLOG_DIR + "/" + BACKLOG_NAME
SHAPE_CAP = 8 * 1024 * 1024  # bytes: a larger backlog is out of shape, too-large
REF_CAP = 1024 * 1024  # bytes: a larger backlog on a ref is unreadable
EXAMINE_CAP = 2000  # refs examined at most, newest first
READ_REFS_CAP = 200  # refs kept and read at most
BASE_LINE_CAP = 200  # commits: those of the base's own line moved --own-moves reads at most for one merge base, newest first
GIT_TIMEOUT = 30  # seconds, every git call
# seconds: moved's whole call, its clock started with the verb; checked before each git call it makes after its ref
# listing, the --records read's among them, it makes none past it (F2-D5)
MOVED_BUDGET = 240
REFLOG_CAP = 100  # entries: the newest of refs/remotes/origin/<base>'s reflog moved's dropped test reads (F2-D3)
RECORDS_REFS_CAP = 2000  # refs: moved --records takes at most off its listing past the drops, newest first (F3-D1)
# seconds: moved --records' read of the other worktrees and the refs, its clock started with the records read, inside
# MOVED_BUDGET, the worktrees within its first half; the base's and the local <base>'s records reads are under
# MOVED_BUDGET alone (F3-D1, R5)
RECORDS_BUDGET = 20
NAV_FILE_CAP = 262144  # bytes: a navigation file nav-added reads at most, before or after a write (F4-D3 test 1)
# bytes: the room nav-test leaves below NAV_FILE_CAP for the one entry a write adds, so that a file it passes is one
# nav-added can still read with the entry (F4-D3 test 1, as amended by the controller's ruling on the batch 2 final fix
# wave): nav-test passes a file of at most NAV_FILE_CAP - NAV_ENTRY_ROOM bytes, 253,952. An entry holds one reference
# to the page, whose path is at most 4,096 bytes (--page's class, EXPORT_NAME_CAP's figure), and a reference adds at
# most a leading ./ or / and a trailing / or .html to it; 4 KiB would not hold even that path with its punctuation.
# 8 KiB holds it and leaves some 4,000 bytes for the line's indent, a title, the form's punctuation and line ending,
# and any further keys of a sibling's shape, none of which a class bounds. A longer entry still fails closed: nav-added
# reads no file above NAV_FILE_CAP, and refuses the write (link).
NAV_ENTRY_ROOM = 8192
NAV_RUN_CAP = 20  # lines: the one run of added lines nav-added holds, at most (F4-D4)
# The navigation rows nav-test and nav-added take as --row, each with the kinds of reference it reads a page by
# (_nav_forms): F4-D1's five table rows, profile -- a file the profile's documentation_paths names -- and nav-config --
# an existing nav: config -- which take every row's forms together (R9), nav-config its own path from --root too (R8).
NAV_ROWS = {"pages": ("path",), "summary": ("path",), "jekyll-data": ("permalink",), "sidebars-json": ("docid",),
            "jupyter-toc": ("path",), "profile": ("path", "permalink", "docid"),
            "nav-config": ("path", "permalink", "docid", "root")}
NAV_DOT_NAMES = (".pages", ".nav.yml")  # the file names F4-D3 test 2 lets open with a dot
# F4-D3 test 2's names a build, a CI service or a host reads as its configuration or manifest, each matched in any
# case, whole or followed by a dot and anything (so with any extension); and any name opening mkdocs (mkdocs*.yml, and
# its .yaml). A CI or host configuration whose name opens with a dot, or which lies under a dot directory, is refused
# by the dot rule instead; the names here open with none, and no list of them is complete. Failing closed costs a
# hand-added entry.
NAV_EXECUTED = ("docusaurus.config", "_config", "book", "hugo", "config", "conf", "package", "pyproject", "cargo",
                "composer", "deno", "netlify", "vercel", "amplify", "buildspec", "azure-pipelines",
                "bitbucket-pipelines", "readthedocs", "_quarto", "myst", "_metadata", "antora-playbook",
                "appveyor", "cloudbuild", "bitrise", "codemagic", "wercker", "circle", "codeship-services",
                "codeship-steps", "render", "heroku", "railway", "firebase", "now", "app", "docker-compose", "compose",
                "serverless", "skaffold")
NAV_FORMS = (".yml", ".yaml", ".json", ".md")  # F4-D3 test 3's extensions, besides the name .pages; TOML narrowed out
NAV_PAGE_EXTS = (".md", ".mdx")  # a page the sibling test reads
NAV_INDEX = ("index", "readme", "_index")  # a page name, its extension dropped, compared case-folded: no sibling
NAV_BOUND = " \t\n\r\f\v\"'()[]{},:"  # what bounds a whole token, besides the text's start and end (F4-D3 test 4)
NAV_BOUND_RE = re.compile("[" + re.escape(NAV_BOUND) + "]+")
# A token between a form's own delimiters, on one line: a link target's parentheses, or a quoted scalar's quotes.
NAV_DELIMITED_RE = re.compile(r"\(([^()\n]*)\)|\"([^\"\n]*)\"|'([^'\n]*)'")
# The tokens of a JSON text _nav_json_whole has read: a string, a structural character, or a run of anything else --
# a number, true, false or null -- the whitespace between them passed over (_nav_json_tokens).
NAV_JSON_TOKEN_RE = re.compile(r"\"(?:[^\"\\]|\\.)*\"|[\[\]{}:,]|[^\s\[\]{}:,\"]+")
NAV_DENY = ("hooks", "plugins", "markdown_extensions", "theme", "INHERIT")  # R8's denylist, under nav-config
NAV_KEY_RE = re.compile(r"(.*?):(?:[ \t]|\Z)")
# A plain key YAML may read as other than a string -- a null, a boolean, a number, a date, or a symbol a reader of
# Ruby's makes of a leading colon -- in any case, as YAML 1.1's readers and YAML 1.2's core schema read them; any two
# such keys of one mapping are taken for one (rule 1), whatever their values, failing closed, since 1 and 1.0, or yes
# and on, are one key to PyYAML.
NAV_TYPED_RE = re.compile(r"(?i)~?|null|true|false|yes|no|on|off|y|n|[-+]?\.?[0-9][0-9a-fxob_.,:+ tz-]*"
                          r"|[-+]?\.(?:inf|nan)|:.*")
NAV_TYPED = ("typed",)  # the key every NAV_TYPED_RE key compares as
NAV_MERGE = ("<<", "\"<<\"", "'<<'")  # <<, YAML's merge key when plain, as a key's text: a key rule 2 cannot read
NAV_TOP_RE = re.compile(r"nav:(?:[ \t]+(?:#.*)?)?")  # the top-level nav: line a nav-config run must lie under
NAV_INDICATORS = "-?:,[]{}#&*!|>'\"%@` \t"  # what a plain scalar nav-added reads may not open with
NAV_NODE_OPENERS = "[{|>&*!"  # what opens a node, never a plain key, where a structural line's node begins
NAV_MARKER_RE = re.compile(r"(?:---|\.\.\.)(?:[ \t]|$)")  # a document marker at column 0
NAV_FIRST_DOC_RE = re.compile(r"---(?: +(?:#.*)?)?")  # the one marker a copy may hold: its first line, a lone ---
NAV_TITLED = ("nav-config", "pages")  # the rows whose entry's first key is its title, and so free
# A Markdown navigation file's line kinds (Ruling A, _nav_md_plain): a list line, its marker and one space, then its
# content; a link, its text holding none of [ ] < > \ ` and its target no space, ( ) < > or \ -- and empty, as an
# mdBook draft chapter's is, among them; an ATX heading at column 0; a setext title's underline, = alone; a label's or
# a title's characters, none of < > ` ~ \ [ ] |; and an ordered-list marker a label may not open with.
NAV_MD_LIST_RE = re.compile(r"( *)([-*+]) (.*)")
NAV_MD_LINK_RE = re.compile(r"\[([^\[\]<>\\`]*)\]\(([^ ()<>\\]*)\)")
NAV_MD_HEAD_RE = re.compile(r"#{1,6}(?: .*)?")
NAV_MD_SETEXT_RE = re.compile(r"=+ *")
NAV_MD_BREAKS = ("---", "***", "___")
NAV_MD_LABEL_BAD = "<>`~\\[]|"
NAV_MD_ORDERED_RE = re.compile(r"[0-9]+[.)]")
NAV_BOM = chr(0xFEFF)  # a byte order mark, which YAML reads at the stream's start alone
# What YAML reads as a line break inside what this script reads as one line: a CR not before its \n, NEL, U+2028
# and U+2029.
NAV_BREAK_RE = re.compile("[" + "".join(chr(c) for c in (0x0D, 0x85, 0x2028, 0x2029)) + "]")
# Characters an added YAML line may not hold besides X_RE's: the Arabic letter mark, the two directional marks, the
# byte order mark, and the two noncharacters.
NAV_MARKS = "".join(chr(c) for c in (0x061C, 0x200E, 0x200F, 0xFEFF, 0xFFFE, 0xFFFF))
# release-drafts (F6-D2 to F6-D4): the cap on a drafts file, the version class, and release-notes' outline -- the
# release-note-types reference's section 1, which --selftest reads RN_TITLE, RN_SECTIONS, RN_SCOPE and RN_SUPERSEDED
# from (release_drafts_rnt_pinned) -- with the key a scope comment names.
DRAFTS_FILE_CAP = 1048576  # bytes: a drafts file release-drafts reads at most, sized by cat-file -s first (F6-D4)
# bytes: the drafts files release-drafts reads at most in one call, summed from cat-file -s before any blob is read
# (the controller's ruling on Task 3.1's review, M4)
DRAFTS_TOTAL_CAP = 16777216
# VERSION: a release version -- a drafts file's # heading, and a release surface's title, which --title takes (F6-D2).
# backlog-run.md section 3's VERSION bullet and its class program's version entry, which --selftest holds equal to it.
VERSION_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+-]{0,63}", re.ASCII)
RN_KEY_RE = re.compile(r"[A-Z][A-Z0-9_]*(-[0-9]+)+", re.ASCII)  # a scope comment's key: addressing section 1's grammar
RN_SECTIONS = ("Breaking changes", "Feature updates", "Fixes")  # a version's ## sections, in their order
RN_TITLE = "# Release notes — "  # what line 1 opens with where it is the file's title, set aside
RN_UNRELEASED = "unreleased"  # a # heading's text, in ASCII lower case, that is never a version, its part set aside
RN_SCOPE = "<!-- release-note scope:"  # what a scope comment's first line opens with, in either of its forms
RN_SUPERSEDED = "<!-- superseded by"  # what a superseded note's marker line opens with
RN_SCOPE_RE = re.compile(" {0,3}" + re.escape(RN_SCOPE))  # a scope comment's first line, past at most three spaces
RN_SUPERSEDED_RE = re.compile(" {0,3}" + re.escape(RN_SUPERSEDED))  # a marker line, past at most three spaces
RN_COMMENT_RE = re.compile(" {0,3}<!--")  # any HTML comment's first line, past at most three spaces
RN_CONFLICT_RE = re.compile(r"(?:<{7}|>{7})(?: |$)")  # a line git leaves at either end of a conflict
# CommonMark 0.31.2's raw HTML blocks (spec section 4.6, "HTML blocks") but its type 2, a comment, which the three
# above read. RN_HTML_NAMES is the spec's list of type 6's block tag names, copied from it. RN_HTML_STARTS holds types
# 1 and 3 to 6, in the spec's order: each one's start condition, matched from a line's start past at most three spaces,
# any letter case an ASCII one alone, and its end condition, searched on each of the block's lines from its first,
# that line its last -- None for type 6, which ends at the line before a blank one. RN_HTML_TAG_RE is type 7's start,
# matched whole: a whole open or closing tag, of any name, alone on its line -- the spec's text excludes an open tag of
# type 1's four names, <pre/> say, which markdown-it-py reads as a block, so where the two disagree this reads one,
# failing closed; it ends as type 6 does, and opens only where no paragraph is open and the line is no paragraph's
# lazy continuation (_RdBlocks), since type 7 can do neither.
RN_HTML_NAMES = (
    "address", "article", "aside", "base", "basefont", "blockquote", "body", "caption", "center", "col", "colgroup",
    "dd", "details", "dialog", "dir", "div", "dl", "dt", "fieldset", "figcaption", "figure", "footer", "form", "frame",
    "frameset", "h1", "h2", "h3", "h4", "h5", "h6", "head", "header", "hr", "html", "iframe", "legend", "li", "link",
    "main", "menu", "menuitem", "nav", "noframes", "ol", "optgroup", "option", "p", "param", "search", "section",
    "summary", "table", "tbody", "td", "tfoot", "th", "thead", "title", "tr", "track", "ul")
RN_HTML_RAW = ("pre", "script", "style", "textarea")  # type 1's tag names
RN_HTML_STARTS = (
    (re.compile(r" {0,3}<(?:%s)(?:[ \t>]|$)" % "|".join(RN_HTML_RAW), re.I | re.A),
     re.compile(r"</(?:%s)>" % "|".join(RN_HTML_RAW), re.I | re.A)),
    (re.compile(r" {0,3}<\?"), re.compile(r"\?>")),
    (re.compile(r" {0,3}<![A-Za-z]"), re.compile(">")),
    (re.compile(r" {0,3}<!\[CDATA\["), re.compile(r"\]\]>")),
    (re.compile(r" {0,3}</?(?:%s)(?:[ \t]|/?>|$)" % "|".join(RN_HTML_NAMES), re.I | re.A), None))
RN_HTML_TAG_RE = re.compile(
    r" {0,3}(?:<[A-Za-z][A-Za-z0-9-]*(?:[ \t]+[A-Za-z_:][A-Za-z0-9_.:-]*"
    r"""(?:[ \t]*=[ \t]*(?:[^"'=<>`\x00-\x20]+|'[^']*'|"[^"]*"))?)*[ \t]*/?>|</[A-Za-z][A-Za-z0-9-]*[ \t]*>)[ \t]*""")
# What _RdBlocks matches at an offset into a section's line, past its containers' markers and an indentation it
# counts in columns, so none applies " {0,3}" to the raw line: a thematic break and a setext underline, each matched
# whole; a list item's ordered marker, 1 to 9 digits and then . or ); the rest of a line, spaces and tabs alone; an
# HTML comment's end condition; and the characters a block other than a paragraph or indented code can open with. And
# the line release-drafts writes between two drafts that would run together on a version's page, and directly after
# a draft that leaves a fence open in a list item, where another draft or another section follows it (F9-D4).
RN_BREAK_RE = re.compile(r"(?:(?:\*[ \t]*){3,}|(?:-[ \t]*){3,}|(?:_[ \t]*){3,})")
RN_SETEXT_RE = re.compile(r"(?:=+|-+)[ \t]*")
RN_ORDERED_RE = re.compile(r"([0-9]{1,9})([.)])")
RN_BLANK_REST_RE = re.compile(r"[ \t]*\Z")
RN_COMMENT_END_RE = re.compile("-->")
RN_OPENERS = frozenset("#`~*+_=<>0123456789-")
RN_SEPARATOR = b"<!-- -->\n"
# A drafts file's control characters, refused (control): C0 but TAB and LF, a CR not before its \n -- a line ending
# CommonMark reads and the outline, which splits lines on \n alone, does not, so a heading or a fence's line after one
# would be read as text --, DEL, and C1 -- U+0080 to U+009F, which UTF-8 writes as \xc2 and one of \x80 to \x9f. A CR
# before its \n, the line and paragraph separators and the bidirectional controls are a page's content, not the file's
# shape, and are left as the drafts hold them.
RN_CONTROL_RE = re.compile(rb"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]|\r(?!\n)|\xc2[\x80-\x9f]")
RN_HEADING_RE = re.compile(r" {0,3}(#{1,6})(?:[ \t]|$)")  # a heading's line, matched from its start: its #s
RN_FENCE_RE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")  # a fence's opening line: its run, then its info string
RN_FENCE_END_RE = re.compile(r" {0,3}(`{3,}|~{3,})[ \t]*")  # a fence's closing line
MAJOR_RE = re.compile(r"v?([0-9]+)", re.ASCII)  # --title's major: its leading digits after one optional v (R11)
# Why release-drafts refuses a file, exit 3: out of the outline; and its entry, its size or its bytes (file). Each but
# not-regular is a reason --find doubts a file for too; not-read, link and heading are that list's own.
OUTLINE_REASONS = ("before-version", "version-text", "section", "level", "fence", "comment", "html", "nested",
                   "conflict")
FILE_REASONS = ("too-large", "too-large-total", "not-regular", "not-utf8", "control")
# release-page (F6-D5 step 5, R12): what its convention read reads at most -- the tracked Markdown pages of one
# directory, in the listing's order, and of each its lines and bytes up to its frontmatter's close -- and the body.
PAGE_CONV_PAGES = 200  # pages: those of the one directory the convention read settles on
PAGE_CONV_LINES = 256  # lines: a page's frontmatter counts only where it closes within its first 256
PAGE_CONV_BYTES = 65536  # bytes: what it reads of a page; a frontmatter closing past them counts as none
# bytes: the --body file at most -- twice DRAFTS_TOTAL_CAP, above any body release-drafts writes
PAGE_BODY_CAP = 33554432
# A page's frontmatter as the convention read takes it: its first line, a byte order mark before it allowed, and its
# closing line, each with spaces or tabs and a CR after it; and the two keys it looks for at column 0, each followed by
# a space, a tab or the line's end -- published:, and meta: with no value but a comment, whose block holds
# content-type: at its first key's column.
PAGE_OPEN_RE = re.compile(rb"(?:\xef\xbb\xbf)?---[ \t]*\r?")
PAGE_CLOSE_RE = re.compile(rb"(?:---|\.\.\.)[ \t]*\r?")
PAGE_PUBLISHED_RE = re.compile(rb"published:(?:[ \t]|\Z)")
PAGE_META_RE = re.compile(rb"meta:[ \t]*(?:#.*)?")
PAGE_TYPE_RE = re.compile(rb"content-type:(?:[ \t]|\Z)")
YAML_INDICATORS = "-?:,[]{}#&*!|>'\"%@`"  # what a plain YAML scalar release-page writes may not open with
# The evidence-contract reference, whose section 3 gives the page-level marker. backlog-run.md's two marker programs,
# section 10.1's read and section 10.2's test, find the marker there by EC_MARKER_PHRASE; /docs-write runs them at its
# Phase 0 and Phase 9, and /docs-verify at its Phase 0 and its Phases 1 and 4. docs-verify.md's own marker program,
# which removes the marker, finds it by the same phrase, and release-page reads the marker it writes by it too.
EC_PATH = os.path.join(HERE, os.pardir, "references", "docs-audit", "evidence-contract.md")
EC_MARKER_PHRASE = "this page-level marker, character for character: "
# An internal page's first line after its frontmatter, which release-page writes and backlog-run.md's section 10.2
# program, and docs-verify.md's marker program and frontmatter program, match as page text.
VISIBILITY_MARKER = "<!-- docs-visibility: internal -->"
# The lines round the drafts of a What's new page, between which Prettier leaves every byte as it stands, whatever its
# settings: release-page and drift-compare.py's reassemble write them, and that script's _below reads past them. Such a
# page is always a .md file, by the page-path class; in an .mdx one these would be a syntax error.
DRAFTS_KEPT = (b"<!-- prettier-ignore-start -->", b"<!-- prettier-ignore-end -->")
# BF section 3's six statuses less stale, in the order its rows move a unit forward: where no merge base can be read,
# a base status later in it than the working one -- or outside it -- is presumed the base's move (F2-D2), which also
# takes the working branch's own discard of a capture the base holds, captured there and missing here, for the base's
# capture, failing closed. --selftest holds it to BF's table.
LIFECYCLE = ("missing", "captured", "drafted", "verified", "published")
# BF section 3's one row back along LIFECYCLE, /docs-capture --discard's captured -> missing, as (from, to): where no
# merge base can be read, a base holding a unit at `to` that the working backlog holds at `from` is presumed that move,
# as a later status is presumed a forward one -- which also takes a capture the working branch made, and the base
# never had, for a discard, failing closed. --selftest holds it to BF's table.
BACKWARD = (("captured", "missing"),)
# What BF section 3's rows reach from stale, less stale, in LIFECYCLE's order: where no merge base can be read, a base
# holding a unit at one of them that the working backlog holds at stale is presumed to have moved it on -- which also
# takes a mark the working branch made, and the base never had, for one the base took back, failing closed. --selftest
# holds it to BF's table.
AFTER_STALE = ("drafted", "verified", "published")
EXPORT_FILE_CAP = 1048576  # bytes: a larger blob is not exported, counted large
EXPORT_FILES_CAP = 50000  # files: an export that would write more is refused, over-cap
EXPORT_BYTES_CAP = 536870912  # bytes: an export that would write more is refused, over-cap
EXPORT_TIMEOUT = 300  # seconds: export's one cat-file --batch
EXPORT_NAME_CAP = 4096  # bytes: a longer tree name is not exported, counted name; a longer --path is refused
WALK_DIR = "walkthroughs"  # under .dev-workflows: <id>.yml
RECORD_DIR = "records"  # under .dev-workflows: <id>.yml, an interactive capture's record, read and written by --record
RECORD_TREE = BACKLOG_DIR + "/" + RECORD_DIR  # where moved --records asks of a ref's tree for <id>.yml
WALK_CAP = 1024 * 1024  # bytes: a larger walkthrough, or record, is out of shape, too-large
ROLES_CAP = 64  # roles walk-check --record's --roles file holds at most
# characters: the --covers test's work at most -- each pair it compares counts its recorded step's text times the
# composed step's values -- past which it is refused, exit 2, so two files at their 1 MiB caps never run for minutes
COVERS_WORK_CAP = 64 * 1024 * 1024
ANSWER_CAP = 64 * 1024  # bytes: walk-record's --answer file at most
STEPS_FILE_CAP = 1024 * 1024  # bytes: walk-new's and walk-append's --from file at most, and each of align's lists
ANSWER_TEXT_CAP = 2000  # characters: an observed text or a note
STEP_TEXT_CAP = 500  # characters: each string walk-new or walk-append writes
STEPS_CAP = 200  # steps a walkthrough holds once walk-new or walk-append has written
MEND_WORK = 16 * 1024 * 1024  # characters: what walk-mend reads of the items it puts back on one line, at most
STAMP_PAGE_CAP = 4096  # bytes: a stamp's page, and walk-stamp's --page, at most -- EXPORT_NAME_CAP's figure
IMAGE_PATH_CAP = 4096  # bytes: a capture's image in the image-path class at most
URL_CAP = 2048  # characters: a capture's image that is a URL by shape at most
URL_PREFIX = "https://"  # what a capture's image that is a URL by shape opens with

# Every pattern that tests a whole value is used with fullmatch and is ASCII; digits are [0-9].
UNIT_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", re.ASCII)
STATUS_RE = re.compile(r"[a-z][a-z-]{0,31}", re.ASCII)
STATUS_RESERVED = ("null", "true", "false", "yes", "no", "on", "off", "y", "n")  # YAML reads these as no string
# A plain scalar YAML reads as something other than a string, in every form the unit-id class lets through: YAML 1.1's
# null, bool, int, float and date, by its type repository's expressions (PyYAML resolves the same less y, n and the
# spec's wider float), a date's month and day taken at one digit or two as some loaders read one; and YAML 1.2 core's
# null, bool, int and float. edit writes --walkthrough plain, so such a value would not read back as an id: null, the
# one that matters most, as no walkthrough at all. The pattern is a little wider than those forms: it also takes a few
# spellings of digits, _ and . near them that YAML reads as strings, such as 0_8, as the docstring says.
NON_STRING_RE = re.compile(
    r"null|Null|NULL"
    r"|y|Y|yes|Yes|YES|n|N|no|No|NO|true|True|TRUE|false|False|FALSE|on|On|ON|off|Off|OFF"
    r"|0b[01_]+|0o[0-7]+|0x[0-9a-fA-F_]+|[0-9][0-9_]*"
    r"|[0-9][0-9_]*\.[0-9._]*(?:[eE][-+]?[0-9]+)?|[0-9]+(?:\.[0-9]*)?[eE][-+]?[0-9]+"
    r"|[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}", re.ASCII)
PAGE_PATH_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._/-]*\.md", re.ASCII)
OBJECT_ID_RE = re.compile(r"[0-9a-f]{40}([0-9a-f]{24})?", re.ASCII)
# One entry of `git ls-tree -z`, its NUL set aside: <mode> SP <type> SP <object id> TAB <path>. moved --records holds
# the mode and the type to the sets below, and the path to the ones it asked for.
LS_TREE_RE = re.compile(rb"([0-9]{6}) ([a-z]+) ([0-9a-f]{40}(?:[0-9a-f]{24})?)\t([^\0]*)", re.ASCII)
LS_TREE_MODES = (b"100644", b"100755", b"120000", b"040000", b"160000")  # a file, a link, a tree, a submodule
LS_TREE_TYPES = (b"blob", b"tree", b"commit")
BRANCH_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._/@+-]*", re.ASCII)  # read-only-repos section 3's class
OUTSIDE_NAME = "a branch whose name is outside the safe class"  # moved's name for a ref outside it, that section's words
STAMP_AT_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", re.ASCII)  # STAMP_AT: --at
TRACE = " # out of stale "  # what the trace of an edit out of stale opens with, its time after it (_leave_trace)
TRACE_RE = re.compile(r" +# out of stale [0-9][0-9TZ:. +-]*(?= #|\Z)")  # one in a comment, its time in any such form
STEP_N_RE = re.compile(r"[1-9][0-9]{0,8}", re.ASCII)  # a step number: a walkthrough's `- n:`, --n and --after
JSON_KEY_RE = re.compile(r"[a-z_][a-z0-9_]{0,31}", re.ASCII)  # a key of a target or an expect walk-new writes
DIGEST_RE = re.compile(r"sha256:[0-9a-f]{64}", re.ASCII)  # a not-done step's target in a record: _digest's
# F7-D3's expect test's words (_word_char): ASCII digits, and the letters of the scripts named here. The word
# characters are found among the runs of alphanumeric characters, str.isalnum's -- \w less _ -- which --selftest
# holds to str.isalnum, and to every word character, over every code point; an ASCII text's runs are its words whole.
WORD_SCRIPTS = ("LATIN ", "GREEK ", "CYRILLIC ")
WORD_RUN_RE = re.compile(r"[^\W_]+")
ASCII_RUN_RE = re.compile(r"[A-Za-z0-9]+")
WORD_CHARS = {}  # _word_char's answers, each character's read once
SHA256_RE = re.compile(r"[0-9a-f]{64}", re.ASCII)  # release-page's --sha256, a SHA-256 in lowercase hexadecimal
DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", re.ASCII)  # --review-by and --today, a calendar date besides
# IMAGE_PATH: a capture's image as a path, with no empty, . or .. segment and at most IMAGE_PATH_CAP bytes besides.
IMAGE_PATH_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._/-]*\.(png|jpg|jpeg|gif|webp|svg)", re.ASCII)
SINGLE_FLAGS = ("--repo", "--base", "--ref", "--status", "--page-path", "--own-moves", "--from", "--walkthrough",
                "--block", "--clear-stale-reason", "--commit", "--out", "--manifest", "--whole", "--page", "--blob",
                "--at", "--n",
                "--answer", "--record", "--roles", "--covers", "--after", "--records", "--left", "--right",
                "--left-record", "--file", "--root", "--row", "--copy",
                "--internal", "--specs", "--title", "--find", "--version-index", "--version", "--review-by", "--today",
                "--body", "--sha256", "--order", "--major", "--was", "--attestation", "--keep", "--claims",
                "--prune")  # each taken once: a second refuses the run
# backlog-run.md section 3's X: the characters its relative-path and absolute-path classes, and export's names, refuse.
X_RE = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029\u202a-\u202e\u2066-\u2069]")

# The reasons, one word each, the paragraph's: --selftest holds this tuple to it.
REASONS = ("block-scalar", "anchor", "alias", "tag", "tab", "control", "encoding", "unclosed-quote",
           "unclosed-flow", "trailing", "key", "continuation", "units-twice", "units-not-block", "entry-opener",
           "duplicate-key", "indent", "status", "too-large")
# The comment by which Prettier leaves the key below it as it stands, and the top-level keys that stand without it, whose
# short plain values Prettier leaves on their lines: --selftest holds both to backlog-format section 1's paragraph on it.
IGNORE_LINE = "# prettier-ignore"
PLAIN_TOP = ("schema_version", "generated_at", "generated_by")
# A walkthrough's reasons, evidence-contract section 4's paragraph's: --selftest holds this tuple to it. The backlog's
# line reasons -- REASONS less units-twice, units-not-block, entry-opener and status, which are its structure's --
# then the walkthrough's structure's own.
WALK_REASONS = ("block-scalar", "anchor", "alias", "tag", "tab", "control", "encoding", "unclosed-quote",
                "unclosed-flow", "trailing", "key", "continuation", "duplicate-key", "indent", "too-large",
                "top-key", "walkthrough", "step-opener", "step-number", "step-key", "action", "outcome", "result",
                "capture", "attestation")
# Why walk-check reads a stamp as out of its form; the file stays in shape.
STAMP_REASONS = ("form", "keys", "page", "blob", "at")
# Why a record in its shape is out of walk-new's form, evidence-contract section 4's *The record*: --selftest holds
# this tuple to that paragraph.
FORM_REASONS = ("rewrite", "line", "class", "result", "digest", "number")
ACTIONS = ("navigate", "click", "type", "select", "wait")  # evidence-contract section 4's closed vocabulary
OUTCOMES = ("confirmed", "differs", "blocked")
TOP_KEYS = ("walkthrough", "stamp", "preconditions", "steps", "captures", "attestations")
# a record's: captures:, stamp: and attestations: are top-key there
RECORD_TOP_KEYS = ("walkthrough", "preconditions", "steps")
STEP_KEYS = ("n", "action", "target", "expect", "result")
RESULT_KEYS = ("outcome", "observed", "note", "renamed", "gone")
# Each result key but outcome, and the one outcome it stands on: evidence-contract section 4's in-shape list, which
# --selftest holds to this tuple. gone stands there as a plain true alone.
RESULT_ONLY = (("observed", "differs"), ("note", "blocked"), ("renamed", "differs"), ("gone", "blocked"))
CAPTURE_KEYS = ("slot", "after_step", "shows", "image")
# An attestation entry: a claim no walk step can observe, which the person walking states true and says how they know
# (evidence-contract section 4's *The attestations*). Its keys, the four it holds besides n -- line, the claim's page
# line as first written, a step number written after claim and before class -- and the classes a claim is attested in
# -- the attestable three of /docs-verify's five; other-role and precondition are never attested: a claim in either
# takes /docs-verify's unresolved exit.
ATT_KEYS = ("n", "claim", "line", "class", "why", "result")
ATT_HELD = ("claim", "line", "class", "why")
ATTEST_CLASSES = ("rationale", "off-screen", "timing")
ATT_OUTCOMES = ("attested", "differs", "blocked")
ATT_RESULT_KEYS = ("outcome", "basis", "observed", "note")
# Each attestation result key but outcome, and the one outcome it stands on: evidence-contract section 4's in-shape
# list, which --selftest holds to this tuple. Each is the one key its outcome requires of an answer.
ATT_RESULT_ONLY = (("basis", "attested"), ("observed", "differs"), ("note", "blocked"))

# The fixed <why> of every exit 2; none carries a value from the command line, the backlog or a ref.
WHY_USAGE = "usage: an unknown subcommand or flag, a flag without its value, or a flag given twice"
WHY_REPO = "--repo is not a directory"
WHY_ID = "--id is outside the unit-id class"
WHY_BASE = "--base is outside the branch class"
WHY_REF = "--ref is no ref's full name in the branch class"
WHY_STATUS = "--status is outside the status class"
WHY_PAGE_PATH = "--page-path is outside the page-path class"
WHY_FROM = "--from is outside the status class"
WHY_WALKTHROUGH = ("--walkthrough is outside the unit-id class, or is a spelling YAML reads as no string but null, "
                   "or one near such a spelling")
WHY_BLOCK = "--block is outside the status class"
WHY_DIR = "<top>/.dev-workflows is not a real directory (absent, or a symbolic link)"
WHY_FILE = "the backlog is not a regular file (absent, a symbolic link, or another kind of file)"
WHY_READ = "the backlog could not be read"
# git-read.py's own reason is not printed: it can quote what git said. The one cause a person cannot see is named.
NO_READ = ", or did not give the configuration there: a git before 2.31 cannot where that names a filter or merge driver"
WHY_NO_GIT = "git could not be run in --repo" + NO_READ
WHY_NOT_TOP = "--repo is not the top level of a git work tree"
WHY_HEAD = "git could not read HEAD in --repo"
WHY_NO_BASE = "--base names neither origin/<base> nor a local branch <base>"
WHY_LIST = ("git could not list the branches of --repo, or could not read one of them: git for-each-ref there names a "
            "damaged one")
WHY_WORKING_SHAPE = "the working backlog is out of shape (run check)"
WHY_WORKING_ID = "an --id is not held by exactly one unit of the working backlog"
WHY_WRITE = "the backlog could not be written; it is unchanged"
WHY_MARKS_CHANGED = "the backlog changed while it was read, so no mark was written"
WHY_MARKS_RACED = ("the backlog does not hold what was written: another writer's bytes, or a failed read; the marks' state "
                   "is unknown")
# After a write, three: only WHY_UNDO's case, exit 5, has the caller restore; the other two, exit 2, leave the
# backlog as it is.
WHY_UNDO = ("the edit was written and its undo failed on its own write, so the backlog still holds the edit, "
            "unchecked; restore the backlog from the copy taken before the edit")
WHY_RACED = ("a write of the backlog -- the edit's or its undo's -- did not read back as written: another writer's "
             "bytes, or a failed read; leave the backlog as it is and compare it with the copy taken before the edit")
WHY_UNDO_BLOCKED = ("the edit was written, and its undo was not: the backlog no longer held the edit's bytes but "
                    "another writer's, so nothing was written back; leave the backlog as it is and compare it with "
                    "the copy taken before the edit")
WHY_INTERNAL = "internal error"
# export's.
WHY_REPO_ABS = "--repo is outside the absolute-path class"
WHY_COMMIT = "--commit is outside the object-id class"
WHY_OUT = "--out is outside the absolute-path class, already exists, or its parent is not a real directory"
WHY_MANIFEST = ("--manifest is outside the absolute-path class, already exists, its parent is not a real directory, "
                "or it is --out")
WHY_PATH = "--path is outside the relative-path class, is not UTF-8, or is above 4,096 bytes"
WHY_OMIT = ("--omit is outside the relative-path class, is not UTF-8, is above 4,096 bytes, or names the whole tree: "
            "no segment but empty and . ones")
WHY_CLONE = "--repo is not a clone's top level: it holds no .git, or git does not name it its top level"
WHY_TREE = "git could not list the commit's tree"
WHY_BLOB = "git did not give a blob of the commit as its listing named it"
WHY_EXPORT_WRITE = "the export could not be written"
# The walk verbs'.
WHY_WALK_ID = ("--id is outside the unit-id class, or is a spelling YAML reads as no string, or one near such a "
               "spelling")
WHY_PAGE = "--page is outside the page-path class"
WHY_BLOB_ARG = "--blob is outside the object-id class"
WHY_AT = "--at is outside the stamp-time class"
WHY_N = "--n is outside the step-number class"
WHY_ANSWER_PATH = "--answer is outside the absolute-path class"
WHY_ATTESTATION = "--attestation is outside the step-number class"
WHY_KEEP_PATH = "--keep is outside the absolute-path class"
WHY_KEEP = "the --keep file is outside its class"
WHY_CLAIMS = "--claims is outside the absolute-path class, already exists, or its parent is not a real directory"
WHY_CLAIMS_WRITE = "the --claims file could not be written"
WHY_STEPS_PATH = "--from is outside the absolute-path class"
WHY_WALK_DIR = "<top>/.dev-workflows/walkthroughs is not a real directory (absent, or a symbolic link)"
WHY_WALK_FILE = "the walkthrough is not a regular file (absent, a symbolic link, or another kind of file)"
WHY_WALK_READ = "the walkthrough could not be read"
WHY_ANSWER = "the answer file is outside its class"
WHY_STEPS_FILE = "the --from file is outside its class"
WHY_WALK_WRITE = "the walkthrough could not be written; it is as it was"
WHY_WALK_RACED = ("a write of the walkthrough did not read back as written: another writer's bytes, or a failed "
                  "read; the walkthrough's state is unknown")
WHY_WAS = "--was is outside the object-id class"
WHY_WALK_HASH = "git did not give the walkthrough's blob, or its copy's"
# The record's, under --record: the walkthrough's texts, naming the record.
WHY_AFTER = "--after is outside the step-number class"
WHY_ROLES_PATH = "--roles is outside the absolute-path class"
WHY_COVERS_PATH = "--covers is outside the absolute-path class"
WHY_RECORD_DIR = "<top>/.dev-workflows/records is not a real directory (absent, or a symbolic link)"
WHY_RECORD_FILE = "the record is not a regular file (absent, a symbolic link, or another kind of file)"
WHY_RECORD_READ = "the record could not be read"
WHY_ROLES = "the --roles file is outside its class"
WHY_COVERS = "the --covers file is outside its class"
WHY_COVERS_COST = "the --covers test would compare more than 64 MiB of text, so it was not run"
WHY_RECORD_WRITE = "the record could not be written; it is as it was"
WHY_RECORD_RACED = ("a write of the record did not read back as written: another writer's bytes, or a failed read; "
                    "the record's state is unknown")
WHY_RECORDS = ("git could not tell which refs hold a record: its ls-tree of the base, of HEAD or of a ref answered "
               "outside its form, or it printed a ref's object id outside the object-id class")
WHY_LEFT_PATH = "--left is outside the absolute-path class"
WHY_RIGHT_PATH = "--right is outside the absolute-path class"
WHY_LEFT_RECORD = "--left-record is outside the unit-id class"
WHY_LEFT = "the --left file is outside its class"
WHY_RIGHT = "the --right file is outside its class"
WHY_LEFT_ID = "the --left file holds a record_step, and no --id names the record it is taken from"
WHY_RECORD_UNIT = "under --record, the --from file's unit is not --id: a record's unit is the id that names it"
# nav-test's and nav-added's.
WHY_NAV_FILE = "--file is outside the relative-path class, or holds an empty or . segment"
WHY_NAV_ROOT = "--root is not ., and is outside the relative-path class or holds an empty or . segment"
WHY_NAV_PAGE = "--page is outside the page-path class, or does not lie under --root"
WHY_NAV_ROW = "--row names no navigation row"
WHY_COPY_PATH = "--copy is outside the absolute-path class"
WHY_COPY = "the --copy file is outside its class: no regular file, a symbolic link, or above 256 KiB"
WHY_NAV_LIST = "git could not list the pages under --root"
WHY_SPECS = "--specs is outside the absolute-path class"
WHY_SPECS_DIR = "--specs is not a directory"
WHY_SPECS_GIT = "git could not be run in --specs" + NO_READ
WHY_SPECS_TOP = "--specs is not the top level of a git work tree"
WHY_SPECS_COMMIT = "--commit names no commit in --specs"
WHY_RELEASE_PATH = ("--path is not UTF-8, or is outside the release-artifact-path class "
                    "(specifications, its folders, then release-notes.md)")
WHY_TITLE = "--title is outside the version class"
WHY_VERSION_INDEX = "--version-index is not a whole number from 1"
WHY_VERSION_PAST = "--version-index names no version the drafts list"
WHY_DRAFTS_TREE = "git could not list a --path at --commit, or answered outside its form"
WHY_DRAFTS_FIND = "git could not list the specifications tree at --commit, or answered outside its form"
WHY_DRAFTS_BLOB = "git did not give a drafts file's blob as its listing named it"
WHY_BODY_WRITE = "the body could not be written in full; --out is not to be read"
WHY_RP_VERSION = "--version is outside the version class"
WHY_RP_DATE = "--review-by or --today is not a calendar date in the form YYYY-MM-DD"
WHY_RP_BODY_PATH = "--body is outside the absolute-path class"
WHY_RP_SHA256 = "--sha256 is not a SHA-256 in lowercase hexadecimal"
WHY_RP_MAJOR = "--major is not 1 to 20 ASCII digits"
WHY_RP_BODY = "the --body file is outside its class: no regular file, a symbolic link, or above 32 MiB"
WHY_RP_UNIT = ("the unit's type, audience or visibility is absent, given as a block or a flow collection, or outside "
               "its class")
WHY_RP_DIR = "a directory on --page's path could not be read or made; each one this run made is removed"
WHY_RP_WRITE = "the page could not be written in full; what stands at --page is not to be read"
WHY_RP_LEFT = ("a directory this run made on --page's path was not removed once the page was refused or not "
               "written -- it could not be, or another writer's entry stands in its place: what stands on that path "
               "is not to be read")

_IO = {"git": 0, "reads": 0, "writes": 0}  # what a run did, for --selftest's "nothing read or written"


class NotRun(Exception):
    """The script cannot run; its one argument is the fixed <why>. It exits 2, save as _UndoFailed."""


class _UndoFailed(NotRun):
    """edit's undo failed on its own write, the backlog read again holding the edit's bytes exactly: the one NotRun
    that exits 5, the one exit on which a caller restores the backlog from its copy after a failed write. Only
    _undo_failed makes one."""


class Out(Exception):
    """A line out of shape: (line, reason), the reason one of REASONS; formatter is True where the line is in one of the
    two forms Prettier leaves one in, which check prints."""
    formatter = False

    def __init__(self, line, reason, formatter=False):
        assert reason in REASONS, reason
        super().__init__(line, reason)
        self.line, self.reason, self.formatter = line, reason, formatter


class WalkOut(Out):
    """A walkthrough's line out of shape for its structure: (line, reason), the reason one of WALK_REASONS. A line out
    of the backlog's line rules is an Out, whose reason is one of WALK_REASONS too."""

    def __init__(self, line, reason):
        assert reason in WALK_REASONS, reason
        Exception.__init__(self, line, reason)
        self.line, self.reason = line, reason


# ---- the shape: one line at a time ----

class _Value:
    """A value on its key's or its dash's line: kind (empty, plain, squote, dquote or flow), the span [start, end) of
    its token in the line, and the token's text (a plain scalar's without its trailing spaces)."""
    __slots__ = ("kind", "start", "end", "text")

    def __init__(self, kind, start, end, text):
        self.kind, self.start, self.end, self.text = kind, start, end, text


class _Item:
    """A key, or a sequence item, and what may hang under it: opens is True only for a key whose value is empty."""
    __slots__ = ("line", "key", "value", "opens", "had_child", "inner")

    def __init__(self, line, key, value, inner=None):
        self.line, self.key, self.value, self.inner = line, key, value, inner
        self.opens = value is not None and value.kind == "empty"
        self.had_child = False


class _Frame:
    """An open block: its indent, map or seq, its role (root, units, entry or None), its last item, and its entry."""
    __slots__ = ("indent", "kind", "role", "last", "entry")

    def __init__(self, indent, kind, role=None, entry=None):
        self.indent, self.kind, self.role, self.entry, self.last = indent, kind, role, entry, None


class _Entry:
    """A unit entry: its first and last line, its id (a plain scalar's text) and its keys at the entry's key indent."""
    __slots__ = ("first", "last", "id", "keys")

    def __init__(self, first, uid):
        self.first, self.last, self.id, self.keys = first, None, uid, {}


class _Shape:
    """The backlog read: its schema_version, its unit entries and its lines' texts; surfaces, release-page's
    read of the surfaces table -- an _Entry for each item directly under the one top-level surfaces: that is a mapping,
    in block form, its keys at the item's key column, or on one line (_flow_pairs), its values' places then those in
    that mapping's text; each key given twice held as None, its id left None; and tops, (line, key) for each top-level
    key."""
    __slots__ = ("schema_version", "entries", "texts", "surfaces", "tops")

    def __init__(self, schema_version, entries, texts, surfaces=(), tops=()):
        self.schema_version, self.entries, self.texts, self.surfaces = schema_version, entries, texts, surfaces
        self.tops = tops


KEY_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_-]*):(?= |\Z)", re.ASCII)
FLOW_KEY_RE = re.compile(r"[^,\[\]{}]*?:(?=[ ,\[\]{}]|\Z)")  # up to the `:` that ends a flow collection's key
DIGITS_RE = re.compile(r"[0-9]{1,20}", re.ASCII)
CLOSER = {"[": "]", "{": "}"}


def _chars(n, line):
    """Out where the line holds a tab or a control character: any C0 control, a CR not ending the line before its \\n,
    DEL, a C1 control (U+0080 to U+009F, U+0085 among them), U+2028, U+2029, U+FFFE or U+FFFF."""
    for ch in line:
        o = ord(ch)
        if ch == "\t":
            raise Out(n, "tab")
        if o < 0x20 or 0x7F <= o <= 0x9F or o in (0x2028, 0x2029, 0xFFFE, 0xFFFF):
            raise Out(n, "control")


def _quoted(line, j):
    """The index just past the quoted scalar opening at line[j], closed on this line ('' inside single quotes, a
    backslash escaping the next character inside double quotes); None where it is not closed."""
    q, i = line[j], j + 1
    while i < len(line):
        c = line[i]
        if q == '"' and c == "\\":
            i += 2
            continue
        if c == q:
            if q == "'" and i + 1 < len(line) and line[i + 1] == "'":
                i += 2
                continue
            return i + 1
        i += 1
    return None


def _trailing(n, line, end):
    """Out unless what follows a closed quote or flow collection is nothing, spaces, or spaces and a comment."""
    rest = line[end:]
    tail = rest.lstrip(" ")
    if tail and not (tail[0] == "#" and len(tail) < len(rest)):
        raise Out(n, "trailing")


def _flow(n, line, j):
    """The index just past the flow collection opening at line[j], its brackets balanced outside quotes on this line.
    Two families of YAML tokenizer read a flow collection -- pure-Python PyYAML's, and libyaml's with YAML 1.2's --
    and they disagree about a `?` and about where a quote opens a quoted scalar, which can hide a bracket. The shape
    admits only what both read alike, and on one line:
    - a plain scalar ends at a ` #`, a `,`, `[`, `]`, `{` or `}`, or a `:` before a space, one of `,[]{}` or the line's
      end; spaces do not end it, and a quote or a `#` inside it is the scalar's;
    - a `?` outside quotes anywhere in the collection is out of shape (key): one family ends a plain scalar there and
      opens a key, the other keeps it in the scalar;
    - a quote outside a plain scalar opens a quoted scalar, which must close on this line, and only directly after
      `[`, `{`, `,` or a `:` a space follows, spaces between; a quote anywhere else -- after a closed quote or bracket,
      a `- `, or a `:` with no space after it -- is out of shape (unclosed-quote), since one family opens a quoted
      scalar there and the other does not;
    - a `#` outside a plain scalar, or after a space, opens a comment, which leaves the collection open
      (unclosed-flow); an anchor, an alias or a tag where a token starts is out of shape;
    - once an item is whole -- its scalar ended, or its quote or bracket closed -- a `,`, a `:` where it has none yet, or
      the closing bracket follows, and no item is empty, else no family reads the collection (trailing, once it is
      closed: a line out of shape for another reason keeps that one).
    """
    stack, i, plain, loose = [], j, False, False
    items = [[False, False, False]]  # one for each open bracket, last: whether its item is whole, has its `:`, holds anything
    while i < len(line):
        c = line[i]
        if c == " ":
            i += 1
            continue
        if c == "#" and (line[i - 1] == " " or not plain):  # a comment: the rest of the line is not the collection's
            break
        if c == "?":  # the two tokenizer families read it differently, inside a plain scalar or out of one
            raise Out(n, "key")
        if plain:
            if not (c in ",[]{}" or (c == ":" and (i + 1 == len(line) or line[i + 1] in " ,[]{}"))):
                i += 1
                continue
            plain, items[-1][0] = False, True  # the scalar ends here, and c is read as the token it opens
        if c in "&*!":
            raise Out(n, {"&": "anchor", "*": "alias", "!": "tag"}[c])
        if c in "'\"":
            k = i - 1
            while line[k] == " ":
                k -= 1
            if not (line[k] in "[{," or (line[k] == ":" and k + 1 < i)):  # not where both families open a scalar
                raise Out(n, "unclosed-quote")
            end = _quoted(line, i)
            if end is None:
                raise Out(n, "unclosed-quote")
            i, items[-1][0], items[-1][2] = end, True, True
            continue
        if c in "]}":
            if not stack or CLOSER[stack.pop()] != c:
                raise Out(n, "unclosed-flow")
            items.pop()
            i, items[-1][0] = i + 1, True
            if not stack:
                if loose:
                    raise Out(n, "trailing")
                return i
            continue
        if c == ",":
            loose = loose or not items[-1][2]
            i, items[-1] = i + 1, [False, False, False]
            continue
        if c == ":":  # a token of its own; one against text, its item not whole, is that text's first character
            if items[-1][0] or i + 1 == len(line) or line[i + 1] in " ,[]{}":
                loose, items[-1][0], items[-1][1] = loose or items[-1][1], False, True
            i, items[-1][2] = i + 1, True
            continue
        loose, items[-1][2] = loose or items[-1][0], True
        if c in "[{":
            stack.append(c)
            items.append([False, False, False])
        elif c != "-" or line[i + 1:i + 2] not in ("", " "):  # a `-` before a space is a token of its own
            plain = True
        i += 1
    # Prettier spreads a collection by ending the line at the bracket that opens it, and writes no comment after one.
    raise Out(n, "unclosed-flow", formatter=i == len(line) and line.rstrip(" ")[-1] in "[{")


def _value(n, line, pos):
    """The value that opens at or after line[pos], once the spaces before it are passed; Out where it is no value
    the shape admits."""
    j = pos
    while j < len(line) and line[j] == " ":
        j += 1
    if j == len(line) or (line[j] == "#" and j > pos):
        return _Value("empty", pos, pos, "")
    c = line[j]
    if c in "|>":
        raise Out(n, "block-scalar")
    if c in "&*!":
        raise Out(n, {"&": "anchor", "*": "alias", "!": "tag"}[c])
    if c in "'\"":
        end = _quoted(line, j)
        if end is None:
            raise Out(n, "unclosed-quote")
        _trailing(n, line, end)
        return _Value("squote" if c == "'" else "dquote", j, end, line[j:end])
    if c in "[{":
        end = _flow(n, line, j)
        _trailing(n, line, end)
        return _Value("flow", j, end, line[j:end])
    # A plain scalar: not opening with a reserved or flow indicator, nor with a -, ? or : that opens a structure.
    if c in "#%@`,]}" or (c in "-?:" and (j + 1 == len(line) or line[j + 1] == " ")):
        raise Out(n, "continuation")
    k = line.find(" #", j)
    body = (line[j:] if k < 0 else line[j:k]).rstrip(" ")
    if ": " in body or body.endswith(":"):  # a mapping inside the value: no plain scalar
        raise Out(n, "continuation")
    return _Value("plain", j, j + len(body), body)


def _mapping(n, line, col):
    """(key, value) where line[col:] is `key:` or `key: value`, the key in the grammar; None where it is no mapping
    line; Out where it is a key outside the grammar, a quoted key or a `? ` key."""
    x = line[col:]
    if x == "?" or x.startswith("? "):
        raise Out(n, "key")
    m = KEY_RE.match(x)
    if m:
        return m.group(1), _value(n, line, col + m.end())
    if x[0] in "'\"":
        end = _quoted(line, col)
        if end is not None:
            after = line[end:].lstrip(" ")
            if after.startswith(":") and (len(after) == 1 or after[1] == " "):
                raise Out(n, "key")
        return None
    if x[0] in "[{":
        return None
    k = x.find(" #")
    body = (x if k < 0 else x[:k]).rstrip(" ")
    if ": " in body or body.endswith(":"):
        raise Out(n, "key")
    return None


def _seq(n, line, col):
    """("map", key, value, key column) or ("value", value) for the item a `- ` line at col opens; Out where the
    item is empty, its value left to the lines below."""
    j = col + 1
    while j < len(line) and line[j] == " ":
        j += 1
    if j == len(line) or line[j] == "#":
        raise Out(n, "continuation")
    got = _mapping(n, line, j)
    if got is not None:
        return "map", got[0], got[1], j
    return "value", _value(n, line, j)


class _Reader:
    """The structure of one backlog, a line at a time: a stack of open blocks, each top-level key's line, none given
    twice, the units key and the entries; and, bookkeeping alone that puts no line out of shape, the surfaces: key and
    the surfaces under it."""

    def __init__(self):
        self.stack = [_Frame(0, "map", "root")]
        self.entries, self.schema, self.units_item = [], None, None
        self.surfaces_item, self.surfaces, self.tops = None, [], []

    def line(self, n, line, i, seq):
        """Place one line that is neither blank nor a comment, at indent i; Out where it is out of shape. Every entry
        the line closes is checked for its status: key only once the line itself has passed, since a line out of
        shape inside an entry -- one under-indented among its keys -- closes nothing."""
        closing = []
        while self.stack[-1].indent > i:
            frame = self.stack.pop()
            if frame.role == "entry":
                frame.entry.last = n - 1
                closing.append(frame.entry)
        self._place(n, line, i, seq)
        for entry in closing:
            if "status" not in entry.keys:
                raise Out(entry.first, "status")

    def end(self, last_line):
        while len(self.stack) > 1:
            frame = self.stack.pop()
            if frame.role == "entry":
                frame.entry.last = last_line
                if "status" not in frame.entry.keys:
                    raise Out(frame.entry.first, "status")

    def _place(self, n, line, i, seq):
        top = self.stack[-1]
        if top.indent < i:  # a block under top's last item
            item = top.last
            if item is None or item.inner is not None:  # nothing to hang under, or between a dash and its keys
                raise Out(n, "indent")
            if not item.opens:  # a value continuing past its line
                raise Out(n, "continuation")
            if item.had_child:  # a second block under one key, at another indent
                raise Out(n, "indent")
            item.had_child = True
            units = item is self.units_item
            if units and not seq:
                raise Out(n, "entry-opener")
            surfaces = seq and item is self.surfaces_item
            top = _Frame(i, "seq" if seq else "map", "units" if units else "surfaces" if surfaces else None)
            self.stack.append(top)
        if top.kind == "map":
            if seq:  # a block sequence at its key's own indent, or a dash among a mapping's keys
                raise Out(n, "indent")
            got = _mapping(n, line, i)
            if got is None:  # under a key with no value on its line, the block's first line is that key's value
                raise Out(n, "continuation", formatter=top.last is None and top.role != "root")
            key, value = got
            item = _Item(n, key, value)
            if top.role == "root":
                self.tops.append((n, key))
            if top.role == "root" and key == "units":
                if self.units_item is not None:
                    raise Out(n, "units-twice")
                if not (value.kind == "empty" or (value.kind == "flow" and value.text == "[]")):
                    raise Out(n, "units-not-block")
                self.units_item = item
            elif top.role == "root" and any(key == held for _, held in self.tops[:-1]):
                raise Out(n, "duplicate-key")
            elif top.role == "root" and key == "schema_version":
                self.schema = value
            elif top.role == "root" and key == "surfaces":
                self.surfaces_item = item
            elif top.role == "entry":
                if key in top.entry.keys:
                    raise Out(n, "duplicate-key")
                top.entry.keys[key] = item
                if key == "status" and value.kind != "plain":
                    raise Out(n, "status")
            elif top.role == "surface":  # a key given twice is held as None: no value read for it
                top.entry.keys[key] = None if key in top.entry.keys else item
            top.last = item
            return
        if not seq:  # a line at a sequence's indent that does not open `- `
            raise Out(n, "indent")
        got = _seq(n, line, i)
        if top.role == "units" and (got[0] != "map" or got[1] != "id" or got[2].kind != "plain"):
            raise Out(n, "entry-opener")
        if got[0] == "value":
            top.last = _Item(n, None, got[1])
            pairs = _flow_pairs(got[1].text, True) if top.role == "surfaces" and got[1].kind == "flow" else None
            if pairs is not None:  # a surface on one line
                self.surfaces.append(_Entry(n, None))
                keys = self.surfaces[-1].keys
                for key, value in pairs:
                    keys[key] = None if key in keys else _Item(n, key, value)
            return
        key, value, col = got[1], got[2], got[3]
        top.last = _Item(n, None, None, inner=col)
        inner = _Frame(col, "map")
        first = _Item(n, key, value)
        if top.role == "units":
            inner.role, inner.entry = "entry", _Entry(n, value.text)
            inner.entry.keys[key] = first
            self.entries.append(inner.entry)
        elif top.role == "surfaces":
            inner.role, inner.entry = "surface", _Entry(n, None)
            inner.entry.keys[key] = first
            self.surfaces.append(inner.entry)
        inner.last = first
        self.stack.append(inner)


def read_shape(data):
    """The backlog's shape, a _Shape, where `data` is in it; Out at the first line out of it."""
    reader = _Reader()
    texts, last = _read_lines(data, SHAPE_CAP, reader)
    reader.end(last)
    sv = None
    if reader.schema is not None and reader.schema.kind == "plain" and DIGITS_RE.fullmatch(reader.schema.text):
        sv = reader.schema.text
    return _Shape(sv, reader.entries, texts, reader.surfaces, reader.tops)


def _under_ignore(texts, n):
    """Whether line n (1-based) of `texts` stands directly under an IGNORE_LINE."""
    return n > 1 and texts[n - 2].rstrip("\r") == IGNORE_LINE


def _mark(data):
    """The byte order mark `data` opens with, as an editor on Windows writes one: a reader passes it over, and a writer
    puts it back. Empty where there is none."""
    return codecs.BOM_UTF8 if data.startswith(codecs.BOM_UTF8) else b""


def _read_lines(data, cap, reader):
    """The line rules every shape this script reads shares, the backlog's and a walkthrough's: Out(0, too-large)
    above `cap` bytes; a byte order mark before line 1 passed over, and in no line's text; each line decoded as UTF-8,
    strictly, split on \\n alone, a CR ending a line only before its \\n, and held to _chars; `---` as line 1 only;
    indentation ASCII spaces only; a line opening `- ` at column 0 out
    of shape. Each line that is neither blank nor a comment goes to reader.line(n, line, indent, seq). Returns the
    lines' texts, each with its CR, and the number of the last line."""
    if len(data) > cap:
        raise Out(0, "too-large")
    segs = data[len(_mark(data)):].split(b"\n")
    texts = []
    for k, raw in enumerate(segs):
        n = k + 1
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            raise Out(n, "encoding")
        texts.append(text)
        line = text[:-1] if text.endswith("\r") and k < len(segs) - 1 else text  # a CRLF line ending
        _chars(n, line)
        if n == 1 and line == "---":
            continue
        i = len(line) - len(line.lstrip(" "))
        rest = line[i:]
        if rest and rest[0].isspace():  # indentation holding anything but ASCII spaces
            raise Out(n, "indent")
        if not rest or rest[0] == "#":
            continue
        seq = rest == "-" or rest.startswith("- ")
        if i == 0 and seq:  # a line opening `- ` at column 0
            raise Out(n, "indent")
        reader.line(n, line, i, seq)
    return texts, len(segs) - 1 if segs[-1] == b"" else len(segs)


# ---- the backlog on disk ----

def _open_dir(top):
    """A descriptor of <top>/.dev-workflows, a real directory by lstat and opened without following a link."""
    path = os.path.join(top, BACKLOG_DIR)
    try:
        st = os.lstat(path)
    except OSError:
        raise NotRun(WHY_DIR)
    if not stat.S_ISDIR(st.st_mode):
        raise NotRun(WHY_DIR)
    try:
        dfd = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0))
    except OSError:
        raise NotRun(WHY_DIR)
    fst = os.fstat(dfd)
    if not stat.S_ISDIR(fst.st_mode) or (fst.st_dev, fst.st_ino) != (st.st_dev, st.st_ino):
        os.close(dfd)
        raise NotRun(WHY_DIR)
    return dfd


def _read_file_at(dfd, name, cap, why_file, why_read):
    """(bytes, mode) of the file `name` in the open directory `dfd` -- at most `cap` + 1 bytes, which is enough to call
    it too large. It is a regular file by lstat, opened without following a link and never waited on; anything else
    is NotRun(why_file), and a failed read NotRun(why_read)."""
    try:
        st = os.stat(name, dir_fd=dfd, follow_symlinks=False)
    except OSError:
        raise NotRun(why_file)
    if not stat.S_ISREG(st.st_mode):
        raise NotRun(why_file)
    try:
        fd = os.open(name, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0), dir_fd=dfd)
    except OSError:
        raise NotRun(why_read)
    try:
        fst = os.fstat(fd)
        if not stat.S_ISREG(fst.st_mode) or (fst.st_dev, fst.st_ino) != (st.st_dev, st.st_ino):
            raise NotRun(why_file)
        chunks, left = [], cap + 1
        while left > 0:
            b = os.read(fd, min(left, 1 << 20))
            if not b:
                break
            chunks.append(b)
            left -= len(b)
    except OSError:
        raise NotRun(why_read)
    finally:
        os.close(fd)
    return b"".join(chunks), stat.S_IMODE(fst.st_mode)


def _read_at(dfd):
    """(bytes, mode) of the backlog in the open .dev-workflows `dfd`, as _read_file_at reads a file, to SHAPE_CAP."""
    return _read_file_at(dfd, BACKLOG_NAME, SHAPE_CAP, WHY_FILE, WHY_READ)


def _read_backlog(top):
    """(bytes, mode) of <top>'s backlog, as _read_at reads it."""
    dfd = _open_dir(top)
    try:
        got = _read_at(dfd)
    finally:
        os.close(dfd)
    _IO["reads"] += 1
    return got


class _Changed(Exception):
    """The backlog no longer held what a write expected to replace, so nothing was written."""


def _replace_at(dfd, name, data, mode, expect, read_now):
    """The shared atomic write, the backlog's and a walkthrough's: replace the file `name` in the open directory `dfd`
    with `data` -- a new file beside it, written, given `mode` and synced, renamed over it, and the rename synced where
    the platform allows. Nothing is written through a link.

    Immediately before the rename it reads the file again with read_now(), through the same directory descriptor, and
    where the file no longer holds `expect` it removes its new file and raises _Changed, the file untouched. That
    narrows the window in which another writer's change is lost to the instant between that read and the rename; it
    does not close it, since no lock is shared with other writers. OSError or NotRun where it cannot write: the rename
    has then not happened."""
    tmpname = None
    try:
        tmpname = ".%s.%d.%s.tmp" % (name, os.getpid(), os.urandom(4).hex())
        fd = os.open(tmpname, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600, dir_fd=dfd)
        try:
            view = memoryview(data)
            while view:
                view = view[os.write(fd, view):]
            os.fchmod(fd, mode)
            os.fsync(fd)
        finally:
            os.close(fd)
        if read_now() != expect:  # the last look before the rename: the window stays open only from here
            raise _Changed()
        os.replace(tmpname, name, src_dir_fd=dfd, dst_dir_fd=dfd)
        tmpname = None
        _IO["writes"] += 1
        _READS.clear()
        with contextlib.suppress(OSError):
            os.fsync(dfd)
    finally:
        if tmpname is not None:
            with contextlib.suppress(OSError):
                os.unlink(tmpname, dir_fd=dfd)


def _write_backlog(top, data, mode, expect):
    """Replace the backlog with `data` by _replace_at, its last look _read_at's. _Changed where the backlog no longer
    holds `expect`; OSError or NotRun where it cannot write."""
    dfd = _open_dir(top)
    try:
        _replace_at(dfd, BACKLOG_NAME, data, mode, expect, lambda: _read_at(dfd)[0])
    finally:
        with contextlib.suppress(OSError):  # so an OSError always means the rename did not happen
            os.close(dfd)


# ---- git ----

# git on macOS composes a path outside ASCII it is given, and so finds nothing where a tree holds the path decomposed;
# under this option it takes the path as spelled, and finds nothing where the tree holds it composed (_spellings). Only
# for a path in a tree: a call that reads the work tree needs the setting the repository has.
AS_SPELLED = ("-c", "core.precomposeunicode=false")
# Set for every git call, beside what git-read.py sets: git runs no askpass program, and ssh asks through none.
NO_ASK = {"GIT_ASKPASS": "", "SSH_ASKPASS_REQUIRE": "never"}
# The caller's GIT_ variables _git_env keeps: git's settings, as a container or a CI runner gives a safe.directory, without
# which git refuses a repository another user owns. A stray GIT_DIR or GIT_WORK_TREE is none of them.
GIT_KEPT = ("GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM")
# What _git_env adds while moved --records asks git in another worktree, GIT_CEILING_DIRECTORIES and, for a main worktree
# listed by its git directory, GIT_DIR; and the timeout _mgit gives the one call it makes (None: GIT_TIMEOUT). Each empty or None otherwise.
_ENV = {}
_CALL = {"timeout": None, "said": b""}  # said: the last call's stderr, never printed: cmd_moved reads its listing's
# git-read.py's inert read of each repository a verb asks, by its path and _ENV as it stood. main empties it, and so does
# each file written, since a repository's configuration can include a file of its own.
_READS = {}


def _git_env():
    """The environment git-read.py's inert read is made from: the script's less every GIT_ variable -- so a stray GIT_DIR,
    GIT_WORK_TREE or GIT_INDEX_FILE never points git away from <top> -- but GIT_KEPT's, plus NO_ASK and, while moved
    --records asks git in another worktree, _ENV: GIT_CEILING_DIRECTORIES naming that worktree's parent, so that git,
    finding no repository there, never answers from one above it; and GIT_DIR for the main worktree listed by its git
    directory. LC_ALL=C, and no LANGUAGE, since cmd_moved reads git's own words."""
    env = {k: v for k, v in os.environ.items() if (not k.startswith("GIT_") or k.startswith(GIT_KEPT)) and k != "LANGUAGE"}
    env.update(NO_ASK, LC_ALL="C")
    env.update(_ENV)
    return env


def _slice(calls):
    """The seconds each of `calls` git calls gets that git-read.py makes one after another, so that all of them take no
    longer than one call may here: GIT_TIMEOUT, or the fewer _mgit gives it or _BUDGET leaves."""
    limit = _CALL["timeout"]
    if limit is None:
        left = _left()
        limit = GIT_TIMEOUT if left is None else max(0, min(GIT_TIMEOUT, left))
    return limit / calls


def _read(top):
    """git-read.py's inert read of the repository at `top`: a read that runs no program its configuration names, and
    fetches nothing. Each worktree and each clone has its own, since each has a configuration of its own. GR.NotRun where
    git does not give that configuration, or is older than 2.31 where it names a filter or merge driver."""
    key = (top, *sorted(_ENV.items()))
    if key not in _READS:
        _READS[key] = GR.inert(top, _git_env(), _slice(4))  # the most calls it makes where it makes a read
    return _READS[key]


def _git(top, *args, settings=(), data=None):
    """(git's exit code, its stdout) for git's `args` in `top`, the subcommand first, under _read, an argument list and
    no shell, within GIT_TIMEOUT seconds, or the fewer _mgit gives it, what _read takes among them; None where that read
    cannot be made, or git cannot be started or does not finish. `settings` are git's own options, such as -c <key>=<value>.
    Its stdin is empty, or holds `data` where that is given. Its stderr is never printed."""
    _IO["git"] += 1
    _CALL["said"] = b""
    until = time.monotonic() + (GIT_TIMEOUT if _CALL["timeout"] is None else _CALL["timeout"])
    try:
        read = _read(top)
        r = GR.run(read, *args, settings=settings, input=data, capture_output=True, timeout=max(0, until - time.monotonic()))
    except (GR.NotRun, OSError, subprocess.SubprocessError):
        return None
    _CALL["said"] = r.stderr
    # a git before 2.45 answers no, exit 1, to a merge-base for which it could not read a commit, and says so on stderr
    if args[0] == "merge-base" and r.returncode == 1 and b"error: Could not read " in r.stderr:
        return 128, r.stdout
    return r.returncode, r.stdout


def _spellings(path):
    """The options to ask git for `path` in a tree under, in turn, until it finds something: as spelled, then as the
    repository's own setting has it (AS_SPELLED). One in ASCII has one spelling, and is asked once."""
    return ((),) if path.isascii() else (AS_SPELLED, ())


def _same_path(name, path):
    """Whether `name`, bytes git printed, is `path` in either spelling."""
    return unicodedata.normalize("NFC", name.decode("utf-8", "surrogateescape")) == unicodedata.normalize("NFC", path)


def _tree_path(path, names):
    """`path` as a tree spells it, `names(folder)` the names, as text, of what lies in a folder of that tree, given with a
    / at its end, or empty for the whole: each segment as given where it stands there so, else the one there that is it
    in another form, composed before any other; and from the first that is not there, as given. git finds a decomposed
    name by no composed path, on macOS too, and on Linux a composed one by no decomposed path."""
    out = ""
    for seg in path.split("/"):
        nfc = unicodedata.normalize("NFC", seg)
        same = [n for n in (() if seg.isascii() else names(out)) if unicodedata.normalize("NFC", n) == nfc]
        out += min(same, key=lambda n: (n != seg, n != nfc, n), default=seg) + "/"
    return out[:-1]


def _same_folder(a, b):
    """Whether two paths name one folder, however each spells it: in another case, on a file system that takes both for
    one. False where either is gone."""
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def _require_top(top, why_git=WHY_NO_GIT, why_top=WHY_NOT_TOP):
    """NotRun unless <top> is the top level of a git work tree: why_git where git cannot be run there, why_top where
    it is not -- --repo's lines, or release-drafts' --specs'."""
    r = _git(top, "rev-parse", "--show-toplevel")
    if r is None:
        raise NotRun(why_git)
    path = r[1].rstrip(b"\n")
    if r[0] != 0 or not path or not _same_folder(path, os.fsencode(top)):
        raise NotRun(why_top)


def _oid(r):
    """The object id a `git rev-parse`, `git merge-base` or `git hash-object` answered with; None where it did not."""
    if r is None or r[0] != 0:
        return None
    text = r[1].decode("ascii", "replace").strip()
    return text if OBJECT_ID_RE.fullmatch(text) else None


def _hash_blob(top, data):
    """The object id git gives `data` as a blob in <top>'s object format: `git hash-object --no-filters --stdin`, the
    bytes on its stdin and nothing written to the object store. NotRun(WHY_WALK_HASH) where git does not answer with
    one."""
    oid = _oid(_git(top, "hash-object", "--no-filters", "--stdin", data=data))
    if oid is None:
        raise NotRun(WHY_WALK_HASH)
    return oid


# ---- check ----

def _unprotected(shape):
    """(line, key) for each top-level key, less PLAIN_TOP's, whose line does not stand directly under an IGNORE_LINE, in
    file order."""
    return [(n, key) for n, key in shape.tops if key not in PLAIN_TOP and not _under_ignore(shape.texts, n)]


def _out_answer(o):
    """check's answer for a backlog out of shape at the Out `o`."""
    return {"shape": "out", "line": o.line, "reason": o.reason, "formatter": o.formatter}


def cmd_check(top, forms=False):
    """check's answer. forms adds its two keys on formatters, `formatter` or `unprotected`, and check always asks for
    them; drift-compare.py, whose pages verb prints `formatter` too, holds its own answer to this one."""
    data, _ = _read_backlog(top)
    try:
        shape = read_shape(data)
    except Out as o:
        answer = _out_answer(o)
        if not forms:
            del answer["formatter"]
        return 0, answer
    counts = {}
    for e in shape.entries:
        counts[e.id] = counts.get(e.id, 0) + 1
    answer = {"shape": "ok", "schema_version": shape.schema_version, "units": len(shape.entries),
              "duplicates": [i for i, c in counts.items() if c > 1 and _unit_id(i)],
              "duplicates_outside_class": sum(1 for i, c in counts.items() if c > 1 and not _unit_id(i)),
              "ids_outside_class": sum(1 for e in shape.entries if not _unit_id(e.id))}
    if forms:
        answer["unprotected"] = [key for _, key in _unprotected(shape)]
    return 0, answer


# ---- moved ----

ABSENT, ERROR, BAD = "absent", "error", "bad"
RAW_RE = re.compile(rb"^:[0-7]{6} ([0-7]{6}) [0-9a-f]+ ([0-9a-f]+) ", re.M)  # one of `log --raw`: the new side's mode and id
FILE_MODES = (b"100644", b"100755")
# On _clock()'s clock, time.monotonic(): until, MOVED_BUDGET's deadline, while moved reads after its listing;
# records, RECORDS_BUDGET's, while its --records read reads the other worktrees and the refs; worktrees, half
# RECORDS_BUDGET's time from the records read's start, while it reads the other worktrees, so that the refs always have
# the rest. Each None otherwise.
_BUDGET = {"until": None, "records": None, "worktrees": None}


class _Spent(Exception):
    """moved's whole-call budget, MOVED_BUDGET, is spent -- or, in the records read of the other worktrees and the
    refs, RECORDS_BUDGET, or the worktrees' half of it: no further git call is made."""


def _clock():
    """time.monotonic(), the one clock moved's budgets read -- MOVED_BUDGET's start, RECORDS_BUDGET's and _left()'s --
    named once so that the --selftest can run them on a clock of its own (_VirtualClock)."""
    return time.monotonic()


def _left():
    """The seconds left before the nearest deadline _BUDGET sets; None where it sets none."""
    deadlines = [until for until in _BUDGET.values() if until is not None]
    return min(deadlines) - _clock() if deadlines else None


def _mgit(top, *args):
    """_git, for moved's read after its ref listing: _Spent, and no call made, once a deadline _BUDGET sets has passed;
    otherwise the call is made with a timeout of GIT_TIMEOUT or the seconds left before that deadline, whichever is
    fewer, and a call that deadline ended -- not answering once it has passed -- is _Spent too, never an answer."""
    left = _left()
    if left is not None and left <= 0:
        raise _Spent()
    _CALL["timeout"] = GIT_TIMEOUT if left is None else min(GIT_TIMEOUT, left)
    try:
        r = _git(top, *args)
    finally:
        _CALL["timeout"] = None
    if r is None and left is not None and _left() <= 0:
        raise _Spent()
    return r


def _realpath(path):
    """os.path.realpath(path), or None where it raises."""
    try:
        return os.path.realpath(path)
    except (OSError, ValueError):
        return None


def _resolve(path):
    """_realpath(path) for moved --records' worktree read, which can wait on a hung mount: made in a daemon thread
    joined for GIT_TIMEOUT or the seconds left before _BUDGET's nearest deadline, whichever is fewer. None where it
    has not returned by then, or raised; _Spent where the deadline is past, before or after the wait."""
    left = _left()
    if left is not None and left <= 0:
        raise _Spent()
    got = []
    worker = threading.Thread(target=lambda: got.append(_realpath(path)), daemon=True)
    worker.start()
    worker.join(GIT_TIMEOUT if left is None else min(GIT_TIMEOUT, left))
    if got:
        return got[0]
    if left is not None and _left() <= 0:
        raise _Spent()
    return None


def _tree_entry(top, commit):
    """(mode, type, object id) of the backlog in `commit`'s tree; ABSENT where there is none; ERROR where git cannot
    say."""
    r = _mgit(top, "ls-tree", "-z", "--full-tree", commit, "--", BACKLOG_PATH)
    if r is None or r[0] != 0:
        return ERROR
    for record in r[1].split(b"\0"):
        head, tab, name = record.partition(b"\t")
        fields = head.split(b" ")
        if tab and name == BACKLOG_PATH.encode() and len(fields) == 3:
            return fields[0], fields[1], fields[2].decode("ascii", "replace")
    return ABSENT


def _blob_size(top, blob):
    """The size `git cat-file -s` gives the blob, by object id; None where it gives none. moved's read and
    release-drafts' each size a blob by it before reading it."""
    size = _mgit(top, "cat-file", "-s", blob)
    text = size[1].strip() if size is not None and size[0] == 0 else b""
    return int(text) if text.isdigit() else None


def _blob_bytes(top, blob, size):
    """The blob's bytes, by object id, `git cat-file blob` -- no filter or textconv runs; None where git does not
    give `size` of them."""
    r = _mgit(top, "cat-file", "blob", blob)
    return r[1] if r is not None and r[0] == 0 and len(r[1]) == size else None


def _read_blob(top, entry, cap=REF_CAP):
    """The backlog's bytes at a tree entry, read by object id: a regular file's mode, a blob, at most `cap` bytes --
    REF_CAP, or SHAPE_CAP for the backlog of a base and of each merge base of HEAD with one. BAD where the backlog
    itself cannot be read: recorded in the tree as anything but a regular file, or above `cap`, which cat-file -s
    tells before the blob is read; ERROR where git fails, or does not answer, reading it."""
    mode, kind, blob = entry
    if mode not in FILE_MODES or kind != b"blob":
        return BAD
    if not OBJECT_ID_RE.fullmatch(blob):
        return ERROR
    size = _blob_size(top, blob)
    if size is None:
        return ERROR
    if size > cap:
        return BAD
    data = _blob_bytes(top, blob, size)
    return ERROR if data is None else data


def _ref_entries(top, base_oid, oid):
    """None where the ref is not kept: merged into the base, no backlog in its tree, or the same backlog as its merge
    base's. ERROR where it is kept and git cannot say. Otherwise (the backlog's tree entry, the object id of the ref's
    merge base with the base, or None where there is none, and the backlog's tree entry there -- ABSENT where there is no
    merge base, or no backlog in its tree). _Spent where the budget ends first."""
    if not OBJECT_ID_RE.fullmatch(oid):
        return ERROR
    r = _mgit(top, "merge-base", "--is-ancestor", oid, base_oid)
    if r is None or r[0] not in (0, 1):
        return ERROR
    if r[0] == 0:
        return None
    entry = _tree_entry(top, oid)
    if entry is ERROR:
        return ERROR
    if entry is ABSENT:
        return None
    mb = _mgit(top, "merge-base", base_oid, oid)
    if mb is None or mb[0] not in (0, 1):
        return ERROR
    mb_oid, mb_entry = _oid(mb), ABSENT
    if mb_oid is not None:  # with no merge base at all the ref is kept: there is nothing to compare it with
        mb_entry = _tree_entry(top, mb_oid)
        if mb_entry is ERROR:
            return ERROR
        if mb_entry == entry:
            return None
    return entry, mb_oid, mb_entry


def _statuses(blob, ids):
    """{id: status} of each of `ids` an entry of the backlog `blob` holds; None where the backlog is unreadable: ERROR,
    BAD, out of shape, holding one of the ids twice, or giving one a status outside the status class."""
    if blob is ERROR or blob is BAD:
        return None
    try:
        shape = read_shape(blob)
    except Out:
        return None
    got = {}
    for uid in ids:
        hits = [e for e in shape.entries if e.id == uid]
        if len(hits) > 1 or (hits and not STATUS_RE.fullmatch(hits[0].keys["status"].value.text)):
            return None
        if hits:
            got[uid] = hits[0].keys["status"].value.text
    return got


def _statuses_at(top, entry, ids, seen):
    """_statuses of the backlog at a tree entry, read to REF_CAP. `seen`, one read's own, keeps each answer by the blob's
    object id, since many refs, and many commits of the base's line, hold one backlog."""
    mode, kind, blob = entry
    if mode not in FILE_MODES or kind != b"blob":
        return None
    if blob not in seen:
        seen[blob] = _statuses(_read_blob(top, entry), ids)
    return seen[blob]


def _landed(top, base_oid, fork, ids, seen):
    """{id: each status the unit had in a backlog the base's own line has held since `fork`, a ref's merge base with it}:
    what a ref that landed gave the base, whether by a merge commit, by a squash or rebased. The line is the base's first
    parents, its BASE_LINE_CAP newest commits that changed the backlog. A backlog that cannot be read adds nothing, nor
    does a line git does not give, so that a ref counts as if it had not landed."""
    r = _mgit(top, "log", "--first-parent", "--raw", "--no-abbrev", "--format=", "-n", str(BASE_LINE_CAP),
              fork + ".." + base_oid, "--", BACKLOG_PATH)
    held = {}
    for m in RAW_RE.finditer(r[1]) if r is not None and r[0] == 0 else ():
        got = _statuses_at(top, (m.group(1), b"blob", m.group(2).decode("ascii")), ids, seen)
        for uid, status in (got or {}).items():
            held.setdefault(uid, set()).add(status)
    return held


def _by_order(tip, own, differ):
    """The lifecycle order's answer for the ids in `differ`, where no merge base's backlog can be read (F2-D2):
    (presumed, untold) -- presumed {id: the base's status} for each id whose base status is later in LIFECYCLE than
    its working status, or outside LIFECYCLE, or is a BACKWARD row's `to` where its working status is that row's
    `from`, or is in AFTER_STALE where its working status is stale; untold whether any other id is left, its base
    status earlier, or its working status one nothing here places."""
    presumed, untold = {}, False
    for uid in differ:
        theirs, ours = tip[uid], own[uid]
        if theirs not in LIFECYCLE or (ours in LIFECYCLE and LIFECYCLE.index(theirs) > LIFECYCLE.index(ours)) or (
                (ours, theirs) in BACKWARD) or (ours == "stale" and theirs in AFTER_STALE):
            presumed[uid] = theirs
        else:
            untold = True
    return presumed, untold


def _base_moves(top, base_oid, own, ids):
    """What a base -- the base, or the local <base> -- moved since HEAD's branch left it: (moved, presumed, why,
    unreadable). moved is the ids whose status in the base's backlog differs from the working status and from the
    status at every merge base of HEAD with the base (`git merge-base --all`), no backlog or no entry at a merge base
    being a status that differs; nothing where no id's status there differs from the working one, read before any
    merge base is, or where a merge base's backlog is the base's own blob. Each backlog, the base's and each merge
    base's, is read to SHAPE_CAP, every merge base's before any is judged. Where no merge base can be read -- none (an
    orphan branch, a shallow clone), or a merge base's backlog unreadable -- why is merge-base, and _by_order tells:
    presumed its presumed ids, unreadable whether it left any untold. An id a readable merge base holds at the base's
    own status is told even so, as moving nothing, and is never passed to _by_order; where that tells every id, the
    base is read, its why None. Where the base's own backlog cannot be read -- above SHAPE_CAP, not a regular file,
    out of shape, holding one of the ids twice or giving one a status outside the status class -- why is backlog;
    where git fails or does not answer, on the base's backlog or on the merge bases, or the budget is spent, git;
    each unreadable, moving and presuming nothing. why is None where the base's backlog told every id."""
    try:
        entry = _tree_entry(top, base_oid)
        if entry is ERROR:
            return set(), {}, "git", True
        if entry is ABSENT:
            return set(), {}, None, False
        blob = _read_blob(top, entry, SHAPE_CAP)
        if blob is ERROR:
            return set(), {}, "git", True
        tip = _statuses(blob, ids)
        if tip is None:
            return set(), {}, "backlog", True
        differ = [uid for uid in ids if uid in tip and tip[uid] != own[uid]]
        if not differ:
            return set(), {}, None, False
        r = _mgit(top, "merge-base", "--all", "HEAD", base_oid)
        if r is None or r[0] not in (0, 1):
            return set(), {}, "git", True
        forks = r[1].decode("ascii", "replace").split()
        if r[0] == 1 and not forks:  # no merge base: an orphan branch, a shallow clone
            presumed, untold = _by_order(tip, own, differ)
            return set(), presumed, "merge-base", untold
        if r[0] != 0 or not forks or not all(OBJECT_ID_RE.fullmatch(f) for f in forks):
            return set(), {}, "git", True
        entries = [_tree_entry(top, fork) for fork in forks]
        if entry in entries:  # the base's backlog is a merge base's: it moved nothing since
            return set(), {}, None, False
        if ERROR in entries:
            return set(), {}, "git", True
        at_forks, fork_unreadable = [], False
        for fork_entry in entries:  # every merge base read before any is judged
            got = {}
            if fork_entry is not ABSENT:
                fork_blob = _read_blob(top, fork_entry, SHAPE_CAP)
                if fork_blob is ERROR:
                    return set(), {}, "git", True
                got = _statuses(fork_blob, differ)
            if got is None:
                fork_unreadable = True
            else:
                at_forks.append(got)
    except _Spent:
        return set(), {}, "git", True
    if fork_unreadable:  # a merge base's backlog unreadable: no merge base can be read for an id the others leave
        # A readable merge base holding the base's own status tells that the base moved nothing since: told.
        left = [uid for uid in differ if all(tip[uid] != at.get(uid) for at in at_forks)]
        if not left:
            return set(), {}, None, False
        presumed, untold = _by_order(tip, own, left)
        return set(), presumed, "merge-base", untold
    return {uid for uid in differ if all(tip[uid] != at.get(uid) for at in at_forks)}, {}, None, False


def _dropped(top, base, base_oid, local_oid):
    """F2-D3's test, made where the local <base>'s tip is no ancestor of origin/<base>: whether origin/<base> once held
    it -- an entry of refs/remotes/origin/<base>'s reflog, among its REFLOG_CAP newest, that `git merge-base
    --is-ancestor <local tip> <entry>` finds holds it, exiting 0 -- and so was force-pushed without it; origin/<base>'s
    own tip is not asked, nor an entry twice. False where there is no reflog, an expired one, one git does not give,
    one holding an entry outside the object-id class, or no entry that holds the tip. _Spent where the budget ends
    first. The closing -- keeps a work-tree path named as the ref from making the ref ambiguous."""
    r = _mgit(top, "reflog", "show", "--format=%H", "-n", str(REFLOG_CAP),
              "refs/remotes/origin/" + base, "--")
    if r is None or r[0] != 0:
        return False
    entries = r[1].decode("ascii", "replace").split()[:REFLOG_CAP]
    if not all(OBJECT_ID_RE.fullmatch(e) for e in entries):
        return False
    for entry in dict.fromkeys(entries):
        if entry == base_oid:  # origin/<base> now, which holds no tip the local <base> is ahead of
            continue
        held = _mgit(top, "merge-base", "--is-ancestor", local_oid, entry)
        if held is not None and held[0] == 0:
            return True
    return False


def _local_base(top, base, base_oid, own, ids, listed):
    """The local <base>'s read, made where the base resolved as origin/<base> and HEAD is not on the local <base>.
    ("skip", None, None) where it is not read: absent, at origin/<base>'s commit, or an ancestor of it, which then
    holds every move it holds. ("dropped", None, None) where _dropped finds origin/<base> force-pushed without its tip.
    Otherwise ("read", its object id, _base_moves' answer): one git cannot place -- `git merge-base --is-ancestor`
    exiting neither 0 nor 1, or not answering -- unreadable, its why git. Where the budget ends before it is decided
    it is unreadable too, its why git, save where its rev-parse was not made and `listed`, its object id in moved's
    ref listing, shows no local <base>, or one at origin/<base>'s commit; its object id is then None."""
    local_oid = None
    try:
        local_oid = _oid(_mgit(top, "rev-parse", "--verify", "--quiet", "--end-of-options",
                               "refs/heads/" + base + "^{commit}"))
        if local_oid is None or local_oid == base_oid:
            return "skip", None, None
        behind = _mgit(top, "merge-base", "--is-ancestor", local_oid, base_oid)
        if behind is None or behind[0] not in (0, 1):
            return "read", local_oid, (set(), {}, "git", True)
        if behind[0] == 0:
            return "skip", None, None
        if _dropped(top, base, base_oid, local_oid):
            return "dropped", None, None
    except _Spent:
        if local_oid is None and (listed is None or listed == base_oid):
            return "skip", None, None
        return "read", local_oid, (set(), {}, "git", True)
    return "read", local_oid, _base_moves(top, local_oid, own, ids)


STATUS_XY = frozenset(b" MTADRCU?!")  # the two status letters of a `git status --porcelain` entry, each one of these


def _tree_held(r, paths):
    """{id: (mode, object id)} of each id whose record path the answer `r` of a `git ls-tree -z --full-tree
    <tree-ish> -- <path>...` holds an entry at, that entry's mode and object id as git printed them, each path resolved
    against `paths` -- {path: id}, the set asked for -- never an id parsed out of it. None where git exited other than
    0, or did not answer; BAD where the answer is outside its form: an entry not <mode> SP <type> SP <object id> TAB
    <path> NUL, its mode or type outside its set, its path one not asked for or given twice, or bytes after the last
    NUL."""
    if r is None or r[0] != 0:
        return None
    entries = r[1].split(b"\0")
    if entries[-1] != b"":  # bytes after the last NUL, or an entry with none
        return BAD
    held = {}
    for entry in entries[:-1]:
        m = LS_TREE_RE.fullmatch(entry)
        if (m is None or m.group(1) not in LS_TREE_MODES or m.group(2) not in LS_TREE_TYPES
                or m.group(4) not in paths or paths[m.group(4)] in held):
            return BAD
        held[paths[m.group(4)]] = (m.group(1), m.group(3))
    return held


def _not_ordinary(held, ordinary):
    """The ids of `held` -- {id: (mode, object id)}, a ref's or a detached HEAD's _tree_held -- whose entry differs
    from every entry in `ordinary` at that id's path, {id: {(mode, object id)...}}: each entry a base member read holds
    there, and HEAD's own committed one. A record held unchanged, its mode and object id a base member's or HEAD's, is
    the ordinary layout -- the base's record, or this branch's, which a run here resumes, or, on a detached HEAD, stops
    on at its re-check -- never a capture in flight, as F3-D3 already reads a worktree's committed, unchanged record.
    An id that neither a base member read nor HEAD holds a record of is kept, and so is every id where no base
    member's records were read and HEAD's were not: there is nothing to compare with."""
    return {uid for uid, entry in held.items() if entry not in ordinary.get(uid, ())}


def _record_id(name, paths):
    """The id in `paths` -- {path: id} -- whose record path `name` is, or lies under; None where there is none."""
    return next((uid for path, uid in paths.items() if name == path or name.startswith(path + b"/")), None)


def _status_held(out, paths):
    """(the ids whose record path, or a path under it, a worktree's `git status --porcelain -z` answer `out` names, those
    of them it names as changed in the work tree alone): each entry's path, and after a rename's or a copy's its
    source's, resolved against `paths`. None where the answer is outside its form: an entry not XY SP <path> NUL, X and Y
    each in STATUS_XY, a rename or a copy with no source after it, or a path that is none of those asked, nor under
    one."""
    if out == b"":
        return set(), set()
    if not out.endswith(b"\0"):
        return None
    fields, held, written, i = out[:-1].split(b"\0"), set(), set(), 0
    while i < len(fields):
        entry = fields[i]
        if len(entry) < 4 or entry[2:3] != b" " or not all(c in STATUS_XY for c in entry[:2]):
            return None
        names = [entry[3:]]
        if b"R" in entry[:2] or b"C" in entry[:2]:  # a rename or a copy: its source follows, a field of its own
            i += 1
            if i == len(fields):
                return None
            names.append(fields[i])
        for name in names:
            uid = _record_id(name, paths)
            if uid is None:
                return None
            (written if entry[:2] == b" M" else held).add(uid)
        i += 1
    return held | written, written - held


def _worktree_list(out):
    """[(path, its attribute lines)], each as bytes, of a `git worktree list --porcelain -z` answer `out`, in its
    order; None where the answer is outside its form: each worktree's lines ended by a NUL, the first `worktree <path>`
    and none empty, and the worktree by one NUL more."""
    if not out.endswith(b"\0\0"):
        return None
    listed = []
    for block in out[:-2].split(b"\0\0"):
        fields = block.split(b"\0")
        if not fields[0].startswith(b"worktree ") or len(fields[0]) == len(b"worktree ") or b"" in fields:
            return None
        listed.append((fields[0][len(b"worktree "):], fields[1:]))
    return listed


def _git_dirs(where):
    """(the common git directory, the git directory), each the real path of what git finds at `where`, by one `git
    rev-parse --path-format=absolute --git-common-dir --absolute-git-dir` -- exit 0, two absolute paths, each with its
    newline -- each resolved by _resolve; None where git or a resolution does not give both. _Spent where the budget
    ends first."""
    r = _mgit(where, "rev-parse", "--path-format=absolute", "--git-common-dir", "--absolute-git-dir")
    if r is None or r[0] != 0 or not r[1].endswith(b"\n"):
        return None
    texts = r[1][:-1].split(b"\n")
    if len(texts) != 2 or not all(t.startswith(b"/") and b"\0" not in t for t in texts):
        return None
    dirs = tuple(_resolve(os.fsdecode(t)) for t in texts)
    return None if None in dirs else dirs


def _filtered_records(path, specs, paths, written):
    """What becomes of the ids in `written`, whose records the worktree's status names as changed in the work tree alone,
    where its configuration defines a filter driver: (those changed, those that cannot be told). No filter is run, so
    where one covers a record the status compares what stands there with what the filter made of it. git-read.py's
    changes() then says which of them something wrote since git last looked at it: whether that changed it only the
    filter could tell, and one that nothing wrote has not changed. None of them can be told where that call fails."""
    try:
        listed, doubt = GR.changes(_read(path), *specs, untracked="no", timeout=_slice(8))
    except GR.NotRun:
        return set(), written
    changed, unsure = set(), set()
    for _, names in listed:
        (unsure if names[0] in doubt else changed).update(_record_id(os.fsencode(name), paths) for name in names)
    return written & changed, written & unsure - changed


def _worktree_held(path, real, paths, mine, base_oid, ordinary):
    """F3-D3: (held, known, spent) of another worktree, listed at `path`, its real path `real`: held, the ids it holds
    a record of; known, whether every asked id's answer is in hand; spent, whether the budget ended inside the read.
    None where it is --repo's own after all: git names there `mine`'s git directory, --repo's -- as a listing names a
    submodule's checkout, or a repository made with --separate-git-dir, by that directory. Each call is made in the
    worktree, under GIT_TIMEOUT and the budgets (_mgit), with GIT_CEILING_DIRECTORIES naming the parent of `real`, so
    that git, where the worktree holds no repository of its own, answers from none above it. In order: _git_dirs,
    whose common directory must be `mine`'s, this repository's, so that a repository git finds there that is
    another's is never read as this one's worktree; `git status --porcelain -z --untracked-files=all
    --ignored=traditional -- ':(literal)<path>'...`, every id's path in that one call, exit 0 -- its entries naming a
    record, or a path under it, untracked, ignored or changed there, or a rename's or a copy's source, are held whatever
    the calls after it give, save one a filter covers whose change no call can tell (_filtered_records), which is
    unknown; `git symbolic-ref -q HEAD`, exit 0 on a branch and 1
    detached; and, on a detached HEAD, read as a ref is, `git merge-base --is-ancestor HEAD <base oid>`, exit 0 merged
    and 1 not, and where it is not merged `git ls-tree -z --full-tree HEAD -- <path>...`, exit 0 in its form, whose
    entries are held too, save each whose mode and object id a base member read, or --repo's HEAD, holds at that path
    (_not_ordinary, over `ordinary`): a record committed there unchanged is the base's or --repo's branch's, as a ref's
    is, its status above still counting. A merged detached HEAD's committed records are the base's, as a merged ref's
    are. Any other exit, no answer, an answer outside its form, or a parent whose path holds a colon, which
    GIT_CEILING_DIRECTORIES, a colon-separated list, cannot name -- then no call is made -- ends the read, known only
    where the status named every id."""
    held = set()
    parent = os.path.dirname(real)
    if ":" in parent:
        return held, False, False
    asked = [p.decode("ascii") for p in paths]
    specs = [":(literal)" + p for p in asked]
    _ENV["GIT_CEILING_DIRECTORIES"] = parent
    if real == mine[0]:  # the main worktree, listed by its git directory, which git is told to take for none it finds
        _ENV["GIT_DIR"] = real
    try:
        dirs = _git_dirs(path)
        if dirs is not None and dirs[1] == mine[1]:  # --repo's own, listed by its git directory
            return None
        if dirs is None or dirs[0] != mine[0]:
            return held, False, False
        if real == mine[0]:  # read where the configuration says where its work tree is: git takes this folder for it else
            top = _mgit(path, "rev-parse", "--show-toplevel")
            if top is None or top[0] != 0 or _realpath(os.fsdecode(top[1][:-1])) in (None, real):
                return held, False, False
        r = _mgit(path, "status", "--porcelain", "-z", "--untracked-files=all", "--ignored=traditional", "--", *specs)
        status = _status_held(r[1], paths) if r is not None and r[0] == 0 else None
        if status is None:
            return held, False, False
        named, written = status
        unknown = set()
        if written and _read(path).drivers:
            held |= named - written
            changed, unknown = _filtered_records(path, specs, paths, written)
            named = named - written | changed
        held |= named
        head = _mgit(path, "symbolic-ref", "-q", "HEAD")
        if head is None or head[0] not in (0, 1):
            return held, len(held) == len(paths), False
        if head[0] == 1:  # a detached HEAD, read as a ref is: a record committed there and not merged is on no ref
            merged = _mgit(path, "merge-base", "--is-ancestor", "HEAD", base_oid)
            if merged is None or merged[0] not in (0, 1):
                return held, len(held) == len(paths), False
            if merged[0] == 1:
                tree = _tree_held(_mgit(path, "ls-tree", "-z", "--full-tree", "HEAD", "--", *asked), paths)
                if tree is None or tree is BAD:
                    return held, len(held) == len(paths), False
                held |= _not_ordinary(tree, ordinary)
        return held, unknown <= held, False
    except _Spent:
        return held, len(held) == len(paths), True
    finally:
        _ENV.clear()


def _worktrees(top, paths, ids, base_oid, ordinary):
    """F3-D3 and R6: (worktrees, unreadable_worktrees, worktrees_outside_class, worktrees_unknown) of the other
    worktrees `git worktree list --porcelain -z` names -- git 2.36's -z at the least. worktrees_unknown is budget where
    the budget ends before the listing, git where it exits other than 0, does not answer -- an older git exits 129 on -z
    -- or answers outside its form, each with nothing else; otherwise None. A worktree the listing marks bare, or
    prunable, its directory or its .git gone, is skipped and counted nowhere; one whose path is not strict UTF-8 in the
    absolute-path class is counted, never read, resolved or printed; and so is skipped the one `top` names, where its
    listed path is `top`'s real path or resolves to it (_resolve), or where git names there `top`'s own git directory
    (_worktree_held). This repository's git directories are read first (_git_dirs); each other worktree, in the
    listing's order, by _worktree_held, a detached HEAD's entries compared with `ordinary`. worktrees names, for
    each id in --id's order, each worktree that holds its record, in the listing's order. A worktree not resolved in
    time, one git cannot answer for -- for any id but those its status named -- and each the budget ends before or
    inside the read of, the same, is listed unreadable, never read as holding none; where this repository's git
    directories cannot be read, so is each worktree. With no other worktree listed, they are not asked."""
    try:
        r = _mgit(top, "worktree", "list", "--porcelain", "-z")
    except _Spent:
        return {}, [], 0, "budget"
    listed = _worktree_list(r[1]) if r is not None and r[0] == 0 else None
    if listed is None:
        return {}, [], 0, "git"
    here, candidates, outside = os.path.realpath(top), [], 0
    for raw, attrs in listed:
        if any(a == b"bare" or a == b"prunable" or a.startswith(b"prunable ") for a in attrs):
            continue
        try:
            path = raw.decode("utf-8")
        except UnicodeDecodeError:
            path = None
        if path is None or not _abs_path(path):  # tested before any resolution, which a hostile path must not reach
            outside += 1
        elif path != here:
            candidates.append(path)
    if not candidates:
        return {}, [], outside, None
    try:
        mine = _git_dirs(top)
    except _Spent:
        mine = None
    if mine is None:
        return {}, candidates, outside, None
    held, unreadable = {}, []
    for i, path in enumerate(candidates):
        try:
            real = _resolve(path)
        except _Spent:  # the budget ended before this worktree was read: it and every one after
            unreadable += candidates[i:]
            break
        if real == here:
            continue
        answer = ((set(), False, False) if real is None
                  else _worktree_held(path, real, paths, mine, base_oid, ordinary))
        if answer is None:  # --repo's own, by its git directory
            continue
        got, known, spent = answer
        for uid in got:
            held.setdefault(uid, []).append(path)
        if not known:
            unreadable.append(path)
        if spent:  # the budget ended inside this worktree's read: every one after it unread
            unreadable += candidates[i + 1:]
            break
    return {uid: held[uid] for uid in ids if uid in held}, unreadable, outside, None


def _records(top, members, refs, odd, ids):
    """moved --records' member, and what it could not read, in R5's order: first which of `members` -- the base, and
    the local <base> where moved reads it, each a (name, object id) -- hold each id's record, under MOVED_BUDGET alone;
    then, inside RECORDS_BUDGET too, its clock started with this read, which other worktree holds one (_worktrees),
    within the first half of RECORDS_BUDGET's time; then which of `refs` -- every ref moved lists past its drops,
    newest first, each an (object id, short name, index in moved's own list), the name None for a ref whose short name
    is outside the branch class -- does, in what RECORDS_BUDGET leaves. A record is
    .dev-workflows/records/<id>.yml: any entry the tree holds at that path, a file, a link, a tree or a submodule's
    entry, its object never read. At most RECORDS_REFS_CAP refs are taken; a ref `git merge-base --is-ancestor <oid>
    <base>` finds merged into the base (exit 0) is left out, the base's own read covering what it holds; examined
    counts the refs read. Each member and each ref read is asked by one `git ls-tree -z --full-tree <oid> --
    <path>...`, every id's path in that one call, each id in the unit-id class, and so is HEAD, once, after the members,
    under MOVED_BUDGET alone. Each entry a member read, or HEAD, holds is kept, its mode and object id, from that one
    answer; a ref read, and another worktree's detached HEAD, is left out for each id whose entry is one of them
    (_not_ordinary), holding the base's record of it, or this branch's, unchanged -- named in no refs or outside_class
    entry, counted in no unread, and asked no ahead test where it holds no other record. HEAD's ls-tree exiting other
    than 0, not answering -- HEAD with no commit among them -- or the budget ending first leaves the base's entries
    alone compared, and with no member read and no entry of HEAD's, nothing is compared. A ref holding a record carries
    ahead, false only where `git merge-base --is-ancestor <oid> HEAD` exits 0, and true where it does not, does not
    answer, or the budget ends before it does -- the ref read all the same, and every ref after it counted. A member or
    a ref whose ls-tree exits other than 0, or does not answer, is a tree git cannot read here -- as in a treeless
    clone, whether or not its promisor could answer, since git fetches nothing here -- so
    its records are unknown, never "no record", and the read goes on (R11b): a member is returned among the members
    unread, as is one the budget ends before; a ref in the class among the refs unread, by its index; a ref outside the
    class is counted in unread. So is every ref past the cap, each the budget ends before its record is found, and each
    of the `odd` rows the listing gave outside its form. NotRun where the object id of a ref the cap takes is outside
    its class, or where the ls-tree of a member, of HEAD or of a ref answers outside its form. (the member, the names of
    the members unread, in `members`' order, the indices of the in-class refs unread, in `refs`' order)"""
    paths = {("%s/%s.yml" % (RECORD_TREE, uid)).encode("ascii"): uid for uid in ids}
    asked = [p.decode("ascii") for p in paths]
    base_oid = members[0][1]
    taken = refs[:RECORDS_REFS_CAP]
    if not all(OBJECT_ID_RE.fullmatch(oid) for oid, _, _ in taken):
        raise NotRun(WHY_RECORDS)
    start = _clock()  # RECORDS_BUDGET's clock starts with the records read
    by_base, ordinary, members_unread = {}, {}, []
    for name, oid in members:  # the base and the local <base>: under MOVED_BUDGET alone
        try:
            held = _tree_held(_mgit(top, "ls-tree", "-z", "--full-tree", oid, "--", *asked), paths)
        except _Spent:
            held = None
        if held is BAD:
            raise NotRun(WHY_RECORDS)
        if held is None:  # a tree git cannot read here, or the budget ended first: its records unknown
            members_unread.append(name)
            continue
        for uid in ids:
            if uid in held:
                by_base.setdefault(uid, []).append(name)
                ordinary.setdefault(uid, set()).add(held[uid])
    try:  # HEAD's own entries, read once with the members': a ref holding one unchanged holds this branch's record
        here = _tree_held(_mgit(top, "ls-tree", "-z", "--full-tree", "HEAD", "--", *asked), paths)
    except _Spent:
        here = None
    if here is BAD:
        raise NotRun(WHY_RECORDS)
    for uid, entry in (here or {}).items():  # no commit, or a tree git cannot read: the base's alone compared
        ordinary.setdefault(uid, set()).add(entry)
    _BUDGET["records"] = start + RECORDS_BUDGET
    try:
        _BUDGET["worktrees"] = start + RECORDS_BUDGET / 2
        try:
            worktrees, unreadable_worktrees, worktrees_outside, worktrees_unknown = _worktrees(top, paths, ids,
                                                                                               base_oid, ordinary)
        finally:
            _BUDGET["worktrees"] = None
        by_ref, outside, refs_unread, examined, unread = {}, {}, [], 0, len(refs) - len(taken) + odd
        for t, (oid, name, k) in enumerate(taken):
            try:
                merged = _mgit(top, "merge-base", "--is-ancestor", oid, base_oid)
                if merged is not None and merged[0] == 0:
                    continue
                held = _tree_held(_mgit(top, "ls-tree", "-z", "--full-tree", oid, "--", *asked), paths)
                if held is BAD:
                    raise NotRun(WHY_RECORDS)
            except _Spent:  # the budget ended before this ref's record was read: it and every ref after it
                unread += len(taken) - t
                break
            if held is not None:  # each record it holds unchanged, its entry a base member's or HEAD's, left out
                held = _not_ordinary(held, ordinary)
            ahead, spent = None, False
            if held:
                try:
                    behind = _mgit(top, "merge-base", "--is-ancestor", oid, "HEAD")
                    ahead = behind is None or behind[0] != 0
                except _Spent:  # the record found stands, ahead as where git does not answer
                    ahead, spent = True, True
            examined += 1
            if held is None:  # a tree git cannot read here: named in unreadable, or, outside the class, counted
                if name is None:
                    unread += 1
                else:
                    refs_unread.append(k)
                continue
            for uid in ids:
                if uid in held and name is None:
                    outside.setdefault(uid, []).append({"ahead": ahead})
                elif uid in held:
                    by_ref.setdefault(uid, []).append({"ref": name, "ahead": ahead})
            if spent:
                unread += len(taken) - t - 1
                break
    finally:
        _BUDGET["records"] = None
    return ({"base": {uid: by_base[uid] for uid in ids if uid in by_base},
             "refs": {uid: by_ref[uid] for uid in ids if uid in by_ref}, "examined": examined, "unread": unread,
             "outside_class": {uid: outside[uid] for uid in ids if uid in outside}, "worktrees": worktrees,
             "unreadable_worktrees": unreadable_worktrees, "worktrees_outside_class": worktrees_outside,
             "worktrees_unknown": worktrees_unknown},
            members_unread, refs_unread)


def cmd_moved(top, base, ids, own_moves=False, records=False):
    start = _clock()  # MOVED_BUDGET's clock starts with the verb
    _require_top(top)
    data, _ = _read_backlog(top)
    try:
        working = read_shape(data)
    except Out:
        raise NotRun(WHY_WORKING_SHAPE)
    own = {}
    for uid in ids:
        hits = [e for e in working.entries if e.id == uid]
        if len(hits) != 1:
            raise NotRun(WHY_WORKING_ID)
        own[uid] = hits[0].keys["status"].value.text
    head = _git(top, "symbolic-ref", "--quiet", "HEAD")
    if head is None or head[0] not in (0, 1):
        raise NotRun(WHY_HEAD)
    head_ref = head[1].decode("utf-8", "surrogateescape").strip() if head[0] == 0 else None
    base_oid = base_name = None
    for ref, name in (("refs/remotes/origin/" + base, "origin/" + base), ("refs/heads/" + base, base)):
        base_oid = _oid(_git(top, "rev-parse", "--verify", "--quiet", "--end-of-options", ref + "^{commit}"))
        if base_oid is not None:
            base_name = name
            break
    # The full name is listed beside the short one, and the drops compare full names: the short name of
    # refs/remotes/origin/HEAD is "origin", and a local branch can shadow another ref's short name.
    r = _git(top, "for-each-ref", "--sort=-committerdate", "--format=%(objectname) %(refname) %(refname:short)",
             "refs/heads", "refs/remotes/origin")
    # git exits 0 over a ref whose content it cannot read, and says so on stderr alone; one whose commit the clone lacks
    # fails the call. Either could be the base, which the rev-parse above answered for as for none, or hold a move.
    # origin/HEAD is dropped below, whatever it holds.
    damaged = set(re.findall(rb"ignoring broken ref (\S+)", _CALL["said"])) - {b"refs/remotes/origin/HEAD"}
    if r is None or r[0] != 0 or damaged:
        raise NotRun(WHY_LIST)
    if base_oid is None:
        raise NotRun(WHY_NO_BASE)
    drop = {"refs/remotes/origin/HEAD", "refs/heads/" + base, "refs/remotes/origin/" + base, head_ref}
    # remaining: the refs, newest first, each (object id, short name), the name OUTSIDE_NAME for one outside the branch
    # class; every_ref: the same refs, each (object id, short name, index in remaining), the name None outside the
    # class, which the records read takes; odd: the rows outside the listing's form.
    remaining, every_ref, outside, odd, listed = [], [], 0, 0, None
    for row in r[1].decode("utf-8", "surrogateescape").split("\n"):
        if not row:
            continue
        parts = row.split(" ")
        if len(parts) != 3:
            outside += 1
            odd += 1
            continue
        oid, full, short = parts
        if full == "refs/heads/" + base:  # the local <base>, as the listing holds it
            listed = oid
        if full in drop:
            continue
        named = BRANCH_RE.fullmatch(short) is not None
        outside += not named
        every_ref.append((oid, short if named else None, len(remaining)))
        remaining.append((oid, short if named else OUTSIDE_NAME))
    # Every git call from here -- the status read's, and under --records the records read's -- is checked against the
    # budget first (_mgit). The calls above, four or five -- rev-parse --show-toplevel, HEAD's symbolic-ref, the base's
    # rev-parse (two, where origin/<base> does not resolve) and the listing -- took GIT_TIMEOUT alone, so a spent budget
    # still leaves a base name and a ref list to count; the clock they ran on started with the verb.
    _BUDGET["until"] = start + MOVED_BUDGET
    try:
        return _moved_read(top, base, ids, own_moves, records, own, head_ref, base_oid, base_name, remaining, outside,
                           listed, every_ref, odd)
    finally:
        _BUDGET["until"] = _BUDGET["records"] = _BUDGET["worktrees"] = _CALL["timeout"] = None
        _ENV.clear()


def _moved_read(top, base, ids, own_moves, records, own, head_ref, base_oid, base_name, remaining, outside, listed,
                every_ref, odd):
    """cmd_moved's read after its ref listing, under MOVED_BUDGET: the base, the local <base>, each ref, and under
    --records the records -- the base's and the local <base>'s, the other worktrees', and every ref's."""
    moved, unreadable, examined, kept = {}, [], 0, 0
    base_moved, base_unreadable, presumed, why, dropped = {}, [], {}, {}, []

    def take(name, answer):  # one base's (moved, presumed, why, unreadable), from _base_moves
        by, pres, cause, unknown = answer
        for uid in by:
            moved.setdefault(uid, []).append(name)
            base_moved.setdefault(uid, []).append(name)
        for uid, status in pres.items():
            presumed.setdefault(uid, []).append({"base": name, "status": status})
        if cause is not None:
            why[name] = cause
        if unknown:
            unreadable.append(name)
            base_unreadable.append(name)
    take(base_name, _base_moves(top, base_oid, own, ids))
    members = [(base_name, base_oid)]
    # A local <base> holding commits origin/<base> lacks -- one that is no ancestor of it, read only where the base
    # resolved as origin/<base> and HEAD is not on the local <base> -- is read as the base is, so a move made there and
    # not pushed is seen. A local <base> that is an ancestor of origin/<base> holds nothing origin/<base> lacks; one
    # whose tip origin/<base>'s reflog once held, and origin/<base> holds no longer, was dropped by a force-push.
    if base_name != base and head_ref != "refs/heads/" + base:
        state, local_oid, answer = _local_base(top, base, base_oid, own, ids, listed)
        if state == "dropped":
            dropped.append(base)
        elif state == "read":
            if local_oid is not None:  # read, as the base is: its records too
                members.append((base, local_oid))
            take(base, answer)
    unread = []  # the index in remaining of each ref unreadable names
    seen, lines = {}, {}  # _statuses_at's, and _landed's answers by merge base
    _BUDGET["until"] -= RECORDS_BUDGET if records else 0  # however many refs there are, the records read keeps its time
    for k, (oid, name) in enumerate(remaining):
        if examined == EXAMINE_CAP or kept == READ_REFS_CAP:
            break
        try:
            got = _ref_entries(top, base_oid, oid)
            theirs, at_base, fork = None, {}, None
            if got is not None and got is not ERROR:
                entry, fork, fork_entry = got
                theirs = _statuses_at(top, entry, ids, seen)
                # With --own-moves a ref moves a unit only where it changed the unit's status itself: the status at
                # its merge base, read as the ref's own backlog is read, is the other status it must differ from. No
                # backlog there, or no entry for the unit, differs from any status.
                if own_moves and theirs is not None and fork_entry is not ABSENT:
                    at_base = _statuses_at(top, fork_entry, ids, seen)
        except _Spent:  # the budget ended before this ref was read: more counts it and every ref after it
            break
        examined += 1
        if got is None:
            continue
        kept += 1
        if theirs is None or at_base is None:
            unreadable.append(name)
            unread.append(k)
            continue
        moves = [uid for uid, status in theirs.items() if status != own[uid] and status != at_base.get(uid)]
        try:  # what HEAD holds already is no move, nor, with --own-moves, is what the base has held since the ref left it
            in_head = _mgit(top, "merge-base", "--is-ancestor", oid, "HEAD") if moves else None
            if in_head is not None and in_head[0] == 0:
                moves = []
            if moves and own_moves and fork is not None:
                if fork not in lines:
                    lines[fork] = _landed(top, base_oid, fork, ids, seen)
                moves = [uid for uid in moves if theirs[uid] not in lines[fork].get(uid, ())]
        except _Spent:  # the budget ended before either was told: the ref counts, and the next one ends the read
            pass
        for uid in moves:
            moved.setdefault(uid, []).append(name)
    _BUDGET["until"] += RECORDS_BUDGET if records else 0
    found = None
    if records:  # every ref past the drops, to RECORDS_REFS_CAP, whether or not the status read's caps stopped it
        found, members_unread, refs_unread = _records(top, members, every_ref, odd, ids)
        # R11b: a base member or a ref whose tree git cannot read here is unreadable, as moved lists one it cannot
        # answer for -- the base, then the local <base>, then each ref, newest first, each once. A base member's why,
        # where its status read gave it none, is git.
        for name in members_unread:
            why.setdefault(name, "git")
        base_unreadable = [n for n in dict.fromkeys((base_name, base)) if n in base_unreadable or n in members_unread]
        unreadable = base_unreadable + [remaining[k][1] for k in sorted(set(unread) | set(refs_unread))]
    got = {"moved": {uid: moved[uid] for uid in ids if uid in moved}, "unreadable": unreadable,
           "base": {"moved": {uid: base_moved[uid] for uid in ids if uid in base_moved},
                    "unreadable": base_unreadable,
                    "presumed": {uid: presumed[uid] for uid in ids if uid in presumed},
                    "why": {n: why[n] for n in dict.fromkeys((base_name, base)) if n in why},
                    "dropped": dropped},
           "read": kept, "more": len(remaining) - examined, "names_outside_class": outside}
    if found is not None:
        got["records"] = found
    return 0, got


# ---- reason-marks ----

def _pair_text(item):
    """What a unit's key holds, for reason-marks: its text as YAML reads it; "" where it holds none, the key absent,
    empty or null; and None where it is no text on its line -- a block, a flow collection, or a double-quoted scalar with
    an escape YAML does not define, or one of half a character, which UTF-8 does not write."""
    if item is None or (item.value.kind == "empty" and not item.had_child) or (
            item.value.kind == "plain" and item.value.text in NULL_WORDS):
        return ""
    text = _rp_text(item)
    return None if text is None or any(0xD800 <= ord(c) <= 0xDFFF for c in text) else text


def _reason_mark(entry):
    """(how a unit's pair stands, the mark of that pair, or None where none can be made): own, edited, unmarked or unset,
    as the docstring's reason-marks paragraph has them."""
    pair = [_pair_text(entry.keys.get(key)) for key in ("priority", "priority_reason")]
    held = _pair_text(entry.keys.get("reason_mark"))
    if "" in pair:
        return "unset", None
    mark = None if None in pair else hashlib.sha256("\n".join(pair).encode("utf-8")).hexdigest()[:12]
    return "unmarked" if held == "" else "own" if mark is not None and held == mark else "edited", mark


def cmd_reason_marks(top, ids=None):
    """reason-marks' answer: the comparison, or with `ids` the write of each one's mark."""
    data, mode = _read_backlog(top)
    try:
        shape = read_shape(data)
    except Out as o:
        return (0, _out_answer(o)) if ids is None else (3, {"refused": "shape", "id": None})
    units = {}
    for e in shape.entries:
        units.setdefault(e.id, []).append(e)
    if ids is None:
        answer = {"shape": "ok", "own": [], "edited": [], "unmarked": [], "unset": [], "duplicates": [],
                  "ids_outside_class": sum(1 for e in shape.entries if not _unit_id(e.id))}
        for uid, entries in units.items():
            if _unit_id(uid):
                answer["duplicates" if len(entries) > 1 else _reason_mark(entries[0])[0]].append(uid)
        return 0, answer
    lines, edits, marks, marked, same = _lines_of(shape.texts), [], {}, [], []
    eol = _eol(lines)
    for uid in dict.fromkeys(ids):
        entries = units.get(uid, [])
        if len(entries) != 1:
            return 3, {"refused": "id-twice" if entries else "id-absent", "id": uid}
        how, mark = _reason_mark(entries[0])
        held, reason = (entries[0].keys.get(key) for key in ("reason_mark", "priority_reason"))
        if mark is None or (held is not None and held.had_child):
            return 3, {"refused": "unset" if how == "unset" else "shape", "id": uid}
        marks[uid] = mark
        if how == "own" and held.value.kind != "plain":
            same.append(uid)
            continue
        marked.append(uid)
        if held is not None:
            at = held.line - 1
            edits.append((at, at + 1, [_replace(lines[at], held.value, '"%s"' % mark)]))
        else:
            under = lines[reason.line - 1]
            edits.append((reason.line, reason.line,
                          ['%sreason_mark: "%s"%s' % (" " * (len(under) - len(under.lstrip(" "))), mark, eol)]))
    if edits:
        new, gone, added = _splice(lines, edits, eol)
        new_data = _mark(data) + "".join(new).encode("utf-8")
        # What it is about to write must hold each named unit's mark beside the pair it was made of, and nothing else new.
        try:
            after = {e.id: _reason_mark(e) for e in read_shape(new_data).entries}
        except Out:
            raise NotRun(WHY_INTERNAL)
        if not _kept(lines, new, gone, added) or any(after[uid] != ("own", mark) for uid, mark in marks.items()):
            raise NotRun(WHY_INTERNAL)
        try:
            _write_backlog(top, new_data, mode, data)
        except _Changed:
            raise NotRun(WHY_MARKS_CHANGED)
        except OSError:
            raise NotRun(WHY_WRITE)
        try:
            landed = _read_backlog(top)[0]
        except Exception:
            landed = None
        if landed != new_data:
            raise NotRun(WHY_MARKS_RACED)
    return 0, {"marked": marked, "same": same}


# ---- edit ----

HUNK_RE = re.compile(rb"@@ -([0-9]+)(?:,([0-9]+))? \+([0-9]+)(?:,([0-9]+))? @@")


def _diff_lines(out):
    """(the old side's removed line numbers, the new side's added ones) of a diff's hunks, each hunk's body read
    against its header; None where a body does not match its header."""
    removed, added = set(), set()
    lines = out.split(b"\n")
    k = 0
    while k < len(lines):
        m = HUNK_RE.match(lines[k])
        k += 1
        if not m:
            continue
        old, left_old = int(m.group(1)), int(m.group(2) if m.group(2) is not None else 1)
        new, left_new = int(m.group(3)), int(m.group(4) if m.group(4) is not None else 1)
        while left_old > 0 or left_new > 0:
            if k == len(lines):
                return None
            body = lines[k]
            k += 1
            mark = body[:1]
            if mark == b"\\":
                continue
            if mark == b" " and left_old > 0 and left_new > 0:
                old, new, left_old, left_new = old + 1, new + 1, left_old - 1, left_new - 1
            elif mark == b"-" and left_old > 0:
                removed.add(old)
                old, left_old = old + 1, left_old - 1
            elif mark == b"+" and left_new > 0:
                added.add(new)
                new, left_new = new + 1, left_new - 1
            else:
                return None
    return removed, added


def _scalar_text(value):
    """A scalar value's text -- page_path's or walkthrough's -- as YAML reads it, where this reader can say; None where
    it cannot."""
    if value.kind == "plain":
        return value.text
    if value.kind == "squote":
        return value.text[1:-1].replace("''", "'")
    if value.kind == "dquote" and "\\" not in value.text:
        return value.text[1:-1]
    return None


def _replace(line, value, new):
    """`line` with `value`'s token replaced by `new`; an empty value takes ` <new>` right after its colon. The indent,
    the key, any trailing comment and the line ending are kept."""
    if value.kind == "empty":
        return line[:value.start] + " " + new + line[value.start:]
    return line[:value.start] + new + line[value.end:]


def _undo_failed(top, new_data):
    """The NotRun to raise for an undo whose own write failed. The write can fail before its last look at the
    backlog, so what the backlog holds is read here, and _UndoFailed with WHY_UNDO -- exit 5, the one exit on which
    the caller restores from its copy after a failed write -- is returned only where that read finds the edit's bytes
    exactly: any other bytes are another writer's (WHY_UNDO_BLOCKED), and a read that fails is a failed read
    (WHY_RACED), each an exit 2. This is the only place WHY_UNDO, or exit 5, is chosen."""
    try:
        now = _read_backlog(top)[0]
    except Exception:
        return NotRun(WHY_RACED)
    return _UndoFailed(WHY_UNDO) if now == new_data else NotRun(WHY_UNDO_BLOCKED)


def _refuse(why, line=None, reason=None):
    return 3, {"refused": why, "line": line, "reason": reason}


def _is_unset(item):
    """Whether a key's line reads as unset: null, ~, or an empty value with no block under it."""
    return (item.value.kind == "empty" and not item.had_child) or (
        item.value.kind == "plain" and item.value.text in ("null", "~"))


def _set_unset(entry, key, new, texts, absent, taken):
    """Set `key`'s value to `new` in `texts` where it is unset -- as _is_unset has it, or another word YAML reads as null,
    or an empty quoted scalar, which a command reads as none too -- and leave it where it already reads as `new`. The
    refusal where the entry has no such line (`absent`, at the entry's first line) or the line holds anything else
    (`taken`, at its line); None otherwise."""
    item = entry.keys.get(key)
    if item is None:
        return _refuse(absent, entry.first)
    if _is_unset(item) or item.value.text in NULL_WORDS + ("''", '""'):
        texts[item.line - 1] = _replace(texts[item.line - 1], item.value, new)
    elif item.had_child or _scalar_text(item.value) != new:
        return _refuse(taken, item.line)
    return None


def _clear(entry, key, texts, absent, taken):
    """Write null over `key`'s value in `texts` where it holds a scalar this reader reads as text, and leave it where it
    is already unset. The refusal where the entry has no such line (`absent`, at the entry's first line) or the line
    holds a block, or a value this reader cannot read as text (`taken`, at its line); None otherwise. edit's
    --walkthrough null: /docs-capture --discard's move back, captured to missing."""
    item = entry.keys.get(key)
    if item is None:
        return _refuse(absent, entry.first)
    if _is_unset(item):
        return None
    if item.had_child or _scalar_text(item.value) is None:
        return _refuse(taken, item.line)
    texts[item.line - 1] = _replace(texts[item.line - 1], item.value, "null")
    return None


def _clear_reason(entry, texts):
    """Write null over the entry's stale_reason in `texts`, whatever value stands on its line: a reason is a person's
    free text, so none is refused for how it is quoted, as _clear refuses one it cannot read. Left as it is where it is
    already unset, or where the entry has no such key, since a mark need not hold one. The refusal where a block stands
    under the key, which no one line's edit takes out (stale-reason-block, at its line); None otherwise. edit's
    --clear-stale-reason: the way out of stale."""
    item = entry.keys.get("stale_reason")
    if item is None or _is_unset(item):
        return None
    if item.had_child:
        return _refuse("stale-reason-block", item.line)
    texts[item.line - 1] = _replace(texts[item.line - 1], item.value, "null")
    return None


def _utc_now():
    """The time now, in UTC and to the second, as a stamp gives one: a trace's, which --selftest replaces."""
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _leave_trace(entry, held, texts, at):
    """Write TRACE and `at` at the end of the entry's stale_reason: line in `texts`, `held` as this edit changed it, or
    of its status: line where it has no such key: what makes git stop where another branch moved the unit too, since the
    lines two branches change then meet (backlog-format section 3). An earlier trace in the comment of either line is
    taken off, a person's own words kept, and so are the other line's bytes where it holds none."""
    status, home = entry.keys["status"], entry.keys.get("stale_reason", entry.keys["status"])
    for item in {status.line: status, home.line: home}.values():
        k = item.line - 1
        end = len(texts[k]) - len(held[k]) + item.value.end  # where the value ends, as this edit wrote it
        line, cr = texts[k], "\r" * texts[k].endswith("\r")
        tail = line[end:len(line) - len(cr)]
        left = TRACE_RE.sub("", tail)
        if item is home:
            left = left.rstrip(" ") + TRACE + at
        texts[k] = line[:end] + left + cr


def cmd_edit(top, uid, status, page_path, from_status=None, walkthrough=None, block=None, clear_reason=False):
    _require_top(top)
    data, mode = _read_backlog(top)
    try:
        shape = read_shape(data)
    except Out as o:
        return _refuse("shape", o.line, o.reason)
    hits = [e for e in shape.entries if e.id == uid]
    if not hits:
        return _refuse("id-absent")
    if len(hits) > 1:
        return _refuse("id-twice")
    entry = hits[0]
    st = entry.keys["status"]
    if from_status is not None and st.value.text != from_status:  # the move asked for starts from another status
        return _refuse("status-differs", st.line)
    texts = list(shape.texts)
    texts[st.line - 1] = _replace(texts[st.line - 1], st.value, status)
    if page_path is not None:
        refused = _set_unset(entry, "page_path", page_path, texts, "no-page-path", "page-path-set")
        if refused is not None:
            return refused
    if walkthrough is not None:
        refused = (_clear(entry, "walkthrough", texts, "no-walkthrough", "walkthrough-set") if walkthrough == "null"
                   else _set_unset(entry, "walkthrough", walkthrough, texts, "no-walkthrough", "walkthrough-set"))
        if refused is not None:
            return refused
    if block is not None:
        bb = entry.keys.get("blocked_by")
        if bb is None:
            return _refuse("no-blocked-by", entry.first)
        if not ((bb.value.kind == "empty" and not bb.had_child) or (bb.value.kind == "flow" and bb.value.text == "[]")):
            return _refuse("blocked", bb.line)
        texts[bb.line - 1] = _replace(texts[bb.line - 1], bb.value, "[" + block + "]")
    if clear_reason:
        refused = _clear_reason(entry, texts)
        if refused is not None:
            return refused
    out_of_stale = _utc_now() if st.value.text == "stale" != status else None
    if out_of_stale is not None:
        _leave_trace(entry, shape.texts, texts, out_of_stale)
    changed = [k + 1 for k, (a, b) in enumerate(zip(shape.texts, texts)) if a != b]
    result = {"first": entry.first, "last": entry.last, "changed": changed, "protected": []}
    if not changed:  # the unit already holds these values: nothing is written, and the file keeps its bytes and mtime
        return 0, result
    # Beside the move, the comment that keeps Prettier off each top-level key lacking it: the commit that takes this
    # edit is the one whose hook would else put the file out of shape. `now` gives a line of the file read, numbered
    # as it was read, its number in the file written, where each comment stands directly above its key's line.
    bare = _unprotected(shape)
    result["protected"] = [key for _, key in bare]
    comment, at = IGNORE_LINE + _eol(_lines_of(texts))[:-1], {n for n, _ in bare}
    new_data = _mark(data) + "\n".join(comment + "\n" + line if n in at else line
                                       for n, line in enumerate(texts, 1)).encode("utf-8")

    def now(n):
        return n + sum(1 for m, _ in bare if m <= n)
    # What it is about to write must read back as the edit, in shape, the entry where it was -- up to the line before
    # the next one's, a comment written above that one among its lines -- each key asked for holding what was asked.
    try:
        after = read_shape(new_data)
    except Out:
        raise NotRun(WHY_INTERNAL)
    back = [e for e in after.entries if e.id == uid]
    keys = back[0].keys if len(back) == 1 else {}
    if (len(back) != 1 or (back[0].first, back[0].last) != (now(entry.first), now(entry.last + 1) - 1)
            or keys["status"].value.text != status
            or (page_path is not None and _scalar_text(keys["page_path"].value) != page_path)
            or (walkthrough is not None and (not _is_unset(keys["walkthrough"]) if walkthrough == "null"
                                             else _scalar_text(keys["walkthrough"].value) != walkthrough))
            or (block is not None and (keys["blocked_by"].value.kind, keys["blocked_by"].value.text)
                != ("flow", "[" + block + "]"))
            or (clear_reason and "stale_reason" in keys and not _is_unset(keys["stale_reason"]))
            or (out_of_stale is not None and not after.texts[keys.get("stale_reason", keys["status"]).line - 1].rstrip(
                "\r").endswith(TRACE + out_of_stale))
            or not all(entry.first <= k <= entry.last for k in changed) or _unprotected(after)):
        raise NotRun(WHY_INTERNAL)
    try:
        _write_backlog(top, new_data, mode, data)
    except _Changed:
        return _refuse("changed-while-reading")
    except OSError:
        raise NotRun(WHY_WRITE)
    # What landed must be what it wrote, byte for byte, before git is asked about it. Where it is not, another writer
    # replaced it after the rename, and writing back the bytes this run read would lose that writer's change too.
    try:
        landed = _read_backlog(top)[0]
    except Exception:
        landed = None
    if landed != new_data:
        raise NotRun(WHY_RACED)
    why = None
    try:
        r = _git(top, "diff", "--text", "-U0", "--no-color", "--", BACKLOG_PATH)  # whatever its attributes hide
        lines = _diff_lines(r[1]) if r is not None and r[0] == 0 else None
        told = set(changed) | ({1} & at if _mark(data) else set())  # a comment above line 1 takes the mark off that line
        if lines is None:
            why = "diff-failed"
        elif lines != (told, {now(k) for k in told} | {n + k for k, (n, _) in enumerate(bare)}):
            # under a filter the lines above are not the ones a commit would store: git could not show those
            why = "diff-failed" if GR.filtered(_read(top), [BACKLOG_PATH], _slice(4)) else "hunk-outside"
    except Exception:  # whatever went wrong after the write, the write is undone
        why = "diff-failed"
    if why is None:
        return 0, result
    # The undo writes back only over the edit's own bytes. Which of three things went wrong decides what the caller
    # may do: only an undo that failed on its own write, over a backlog read again and found to hold the edit, leaves
    # the edit in place for the caller's copy to replace -- exit 5; the other two exit 2.
    try:
        _write_backlog(top, data, mode, new_data)
    except (_Changed, NotRun):  # the backlog no longer held the edit's bytes: another writer's change stands
        raise NotRun(WHY_UNDO_BLOCKED)
    except OSError:  # the undo's own write failed, perhaps before its last look: what the backlog holds is read now
        raise _undo_failed(top, new_data)
    try:
        landed = _read_backlog(top)[0]
    except Exception:
        landed = None
    if landed != data:  # the undo landed and another writer replaced it, or it cannot be read back
        raise NotRun(WHY_RACED)
    return 4, dict({"undone": why}, **result)


# ---- export ----

# A search tool reads the first three as rules that hide other files, and the Grep tool passes over the other five
# wherever they stand: a segment of any of these names, in any case, is written with RENAMED_SUFFIX appended.
RENAMED = (b".gitignore", b".ignore", b".rgignore", b".svn", b".hg", b".bzr", b".jj", b".sl")
RENAMED_SUFFIX = b".exported"
SKIP_ERRNOS = (errno.EEXIST, errno.ENAMETOOLONG)  # a name taken under case folding, or a segment too long: skipped
_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
_DIR_FLAGS = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | _NOFOLLOW


def _abs_path(s):
    """backlog-run.md section 3's absolute-path class: --repo, --out and --manifest."""
    return s.startswith("/") and X_RE.search(s) is None


def _rel_path(s):
    """backlog-run.md section 3's relative-path class, valid UTF-8 and at most EXPORT_NAME_CAP bytes: --path."""
    try:
        size = len(s.encode("utf-8"))
    except UnicodeEncodeError:
        return False
    return (s != "" and s[0] not in "/-" and ".." not in s.split("/") and X_RE.search(s) is None
            and size <= EXPORT_NAME_CAP)


def _open_parent(path, why):
    """(a descriptor of `path`'s parent, a real directory opened without following a link, and `path`'s base name as
    bytes), where that base name -- neither empty, . nor .. -- names nothing there by lstat; NotRun(why) otherwise.
    export makes --out and --manifest relative to these descriptors, so a parent swapped for a link after the test
    carries nothing elsewhere."""
    head, base = os.path.split(os.fsencode(path))
    if base in (b"", b".", b".."):
        raise NotRun(why)
    try:
        fd = os.open(head, _DIR_FLAGS)
    except OSError:
        raise NotRun(why)
    try:
        os.stat(base, dir_fd=fd, follow_symlinks=False)
    except FileNotFoundError:
        return fd, base
    except OSError:
        pass
    os.close(fd)
    raise NotRun(why)


def _fresh(path, why):
    """NotRun(why) unless `path` is absent by lstat and its parent is a real directory by lstat: _open_parent's test,
    its descriptor closed."""
    os.close(_open_parent(path, why)[0])


def _same_place(a, b):
    """Whether the paths `a` and `b`, each in a real directory, name one entry: one base name, in one directory."""
    (ha, ba), (hb, bb) = os.path.split(os.fsencode(a)), os.path.split(os.fsencode(b))
    return ba == bb and os.path.samefile(ha, hb)


def _reads_as_git(seg):
    """Whether a file system reads the segment as .git: in any case; with the characters HFS+ passes over; or, on NTFS, by
    its short name, with dots or spaces after it, or with a stream's name behind a colon. git refuses the same ones."""
    plain = re.sub("[\u200c-\u200f\u202a-\u202e\u206a-\u206f\ufeff]", "", seg).lower()
    return plain.split(":")[0].rstrip(" .") in (".git", "git~1")


def _name_in_class(raw):
    """A tree name export writes: strict UTF-8, at most EXPORT_NAME_CAP bytes, no empty, . or .. segment, no segment
    a file system reads as .git (_reads_as_git), and no character X_RE names."""
    if len(raw) > EXPORT_NAME_CAP:
        return False
    try:
        name = raw.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return X_RE.search(name) is None and all(s not in ("", ".", "..") and not _reads_as_git(s)
                                             for s in name.split("/"))


def _written_segment(seg):
    """The segment as export writes it: one of RENAMED, in any case, with RENAMED_SUFFIX appended."""
    return seg + RENAMED_SUFFIX if seg.lower() in RENAMED else seg


def _make_dir(name, dfd):
    """mkdir `name`, mode 0700, in the open directory `dfd`: export's one mkdir, which --selftest wraps."""
    os.mkdir(name, 0o700, dir_fd=dfd)


def _create_file(name, dfd):
    """A descriptor of the new file `name` in the open directory `dfd`: created exclusively, mode 0600, through no
    link. export's one create, which --selftest wraps."""
    return os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW, 0o600, dir_fd=dfd)


def _dir_at(root, want, made, failed):
    """A descriptor of the directory `want`, a tuple of repository segments, under the open directory `root`, each
    level by its written segment: made here where this export has not made it yet, and opened relative to its
    parent's descriptor without following a link. None where a level's mkdir fails EEXIST or ENAMETOOLONG -- that
    level is then in `failed` -- and NotRun on any other failure. A level is keyed by its repository segments, so two
    that write one name -- a renamed segment beside a committed one already ending .exported -- never share a
    directory: the second mkdir fails EEXIST."""
    fd = None
    try:
        fd = os.dup(root)
        for i, seg in enumerate(want):
            key, name = want[:i + 1], _written_segment(seg)
            if key not in made:
                try:
                    _make_dir(name, fd)
                except OSError as e:
                    if e.errno not in SKIP_ERRNOS:
                        raise
                    failed.add(key)
                    return None
                made.add(key)
            child = os.open(name, _DIR_FLAGS, dir_fd=fd)
            os.close(fd)
            fd = child
        got, fd = fd, None
        return got
    except OSError:
        raise NotRun(WHY_EXPORT_WRITE)
    finally:
        if fd is not None:
            os.close(fd)


class _Stream(Exception):
    """cat-file --batch did not answer as asked: killed at the timeout, or a header or a body not as listed."""


class _Missing(Exception):
    """cat-file --batch answered that the clone lacks the object."""


def _blob(proc, oid, size, fd):
    """Copy the blob `oid` from the running cat-file --batch into `fd`: the header naming it, a blob of `size` bytes,
    then its bytes and a line feed. _Missing where the header says the clone lacks it; _Stream where the stream does
    not answer so; NotRun where `fd` cannot be written."""
    try:
        proc.stdin.write(oid + b"\n")
        proc.stdin.flush()
        header = proc.stdout.readline(256)
    except (OSError, ValueError):
        raise _Stream()
    if header == oid + b" missing\n":
        raise _Missing()
    if header != b"%s blob %d\n" % (oid, size):
        raise _Stream()
    left = size
    while left:
        try:
            chunk = proc.stdout.read(min(left, 1 << 20))
        except (OSError, ValueError):
            raise _Stream()
        if not chunk:
            raise _Stream()
        view = memoryview(chunk)
        try:
            while view:
                view = view[os.write(fd, view):]
        except OSError:
            raise NotRun(WHY_EXPORT_WRITE)
        left -= len(chunk)
    try:
        if proc.stdout.read(1) != b"\n":
            raise _Stream()
    except (OSError, ValueError):
        raise _Stream()


def _export_files(repo, keep, out_dir, out_base, skipped):
    """Make --out, `out_base` in the open directory `out_dir`, mode 0700, and write under it each of `keep` --
    (repository path, object id, size), in tree order -- by its written path, its contents from one cat-file --batch.
    ("done", the (written path, repository path, size) of each file written, in tree order); or ("timeout", None)
    where EXPORT_TIMEOUT passed first, or ("blob-absent", None) where cat-file says the clone lacks a blob, --out then
    left as it stands. A mkdir or a create failing EEXIST or ENAMETOOLONG skips the file, counted name in `skipped`;
    any other failure is NotRun."""
    try:
        _make_dir(out_base, out_dir)
        root = os.open(out_base, _DIR_FLAGS, dir_fd=out_dir)
    except OSError:
        raise NotRun(WHY_EXPORT_WRITE)
    _IO["writes"] += 1
    done, made, failed, dirs, dfd, proc, timer, expired = [], set(), set(), None, None, None, None, []
    finished = False
    deadline = time.monotonic() + EXPORT_TIMEOUT
    try:
        try:
            os.fchmod(root, 0o700)
        except OSError:
            raise NotRun(WHY_EXPORT_WRITE)
        if keep:
            _IO["git"] += 1
            try:
                read = _read(repo)
                proc = subprocess.Popen(GR.argv(read, "cat-file", "--batch"), stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=read.env)
            except (GR.NotRun, OSError, subprocess.SubprocessError):
                raise NotRun(WHY_NO_GIT)

            def expire():
                expired.append(True)
                with contextlib.suppress(OSError):
                    proc.kill()
            timer = threading.Timer(max(deadline - time.monotonic(), 0), expire)
            timer.daemon = True
            timer.start()
        for name, oid, size in keep:
            if expired or time.monotonic() >= deadline:
                return "timeout", None
            segs = name.split(b"/")
            base = _written_segment(segs[-1])
            want = tuple(segs[:-1])
            if any(want[:i] in failed for i in range(1, len(want) + 1)):
                skipped["name"] += 1
                continue
            if want != dirs:
                if dfd is not None:
                    os.close(dfd)
                    dfd = None
                dirs = None
                dfd = _dir_at(root, want, made, failed)
                if dfd is None:
                    skipped["name"] += 1
                    continue
                dirs = want
            try:
                fd = _create_file(base, dfd)
            except OSError as e:
                if e.errno not in SKIP_ERRNOS:
                    raise NotRun(WHY_EXPORT_WRITE)
                skipped["name"] += 1
                continue
            try:
                _blob(proc, oid, size, fd)
            except _Missing:
                return "blob-absent", None
            except _Stream:
                if expired or time.monotonic() >= deadline:
                    return "timeout", None
                raise NotRun(WHY_BLOB)
            finally:
                os.close(fd)
            done.append((b"/".join([_written_segment(s) for s in segs]), name, size))
            _IO["writes"] += 1
        finished = True
        return "done", done
    finally:
        if timer is not None:
            timer.cancel()
        if proc is not None:
            with contextlib.suppress(OSError, ValueError):
                proc.stdin.close()
            if not finished:  # a timeout or a failure: git may be blocked writing a blob nobody will read
                with contextlib.suppress(OSError):
                    proc.kill()
            try:
                proc.wait(timeout=GIT_TIMEOUT)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            with contextlib.suppress(OSError, ValueError):
                proc.stdout.close()
        for fd in (dfd, root):
            if fd is not None:
                with contextlib.suppress(OSError):
                    os.close(fd)


def _omit_segs(o):
    """An --omit's segments, as bytes, every empty and . segment dropped -- backlog-run.md section 5 step 6's filter's
    reading of a root; an empty list names the whole tree, which no --omit may."""
    return [s for s in o.encode("utf-8").split(b"/") if s not in (b"", b".")]


def _under_omit(segs, omit):
    """Whether a path's segments lie under the omit's: its first segments are all of the omit's, so a path equal to
    the omit is under it, and docs-extra/x.py is not under docs."""
    return segs[:len(omit)] == omit


def _as_held(repo, commit, path):
    """A --path or an --omit as the tree of `commit` spells it, which is read off what git lists where it finds nothing
    by the path's own spelling and something by the other; `path` itself in every other case. NotRun where git lists no
    tree."""
    for spelled in () if path.isascii() else _spellings(path):
        r = _git(repo, "ls-tree", "-z", "--full-tree", commit, "--", ":(literal)" + path, settings=spelled)
        if r is None or r[0] != 0:
            raise NotRun(WHY_TREE)
        if r[1] and spelled:
            return path
        if r[1]:  # the path, or, for one that names a folder by a / at its end, what lies in it
            segs = r[1].partition(b"\0")[0].partition(b"\t")[2].decode("utf-8", "surrogateescape").split("/")
            return "/".join(segs[:len(_omit_segs(path))]) + ("/" if path.endswith(("/", "/.")) else "")
    return path


def _path_states(paths, listed, written, omits=()):
    """{<p>: exported | absent | skipped | omitted} for each --path, `paths` giving each as the tree spells it
    (_as_held): omitted where it lies under an --omit, compared by segments as an --omit is; otherwise exported where
    it, or a path under it, is a repository path `written` holds; absent where the listing holds neither; skipped
    otherwise. A path is compared as git reads a pathspec --
    ./, // and /./ collapsed, . the whole tree, and a trailing / or /. naming a directory alone."""
    states = {}
    for p, held in paths.items():
        if any(_under_omit(_omit_segs(held), o) for o in omits):
            states[p] = "omitted"
            continue
        raw = held.encode("utf-8")
        norm, dir_only = posixpath.normpath(raw), raw.endswith((b"/", b"/."))

        def under(name):
            return norm == b"." or (name == norm and not dir_only) or name.startswith(norm + b"/")
        states[p] = ("exported" if any(under(n) for n in written) else
                     "absent" if not any(under(n) for n in listed) else "skipped")
    return states


def _path_max(dfd):
    """The longest path, in bytes and counting its terminating NUL, the file system under the open directory `dfd`
    lets a reader open; 4096 where it names no limit."""
    try:
        got = os.fpathconf(dfd, "PC_PATH_MAX")
    except (OSError, ValueError):
        got = None
    return got if got is not None and got > 0 else 4096


def cmd_export(repo, commit, out, manifest, whole, paths, omits=()):
    out_dir = man_dir = None
    try:
        out_dir, out_base = _open_parent(out, WHY_OUT)
        man_dir, man_base = _open_parent(manifest, WHY_MANIFEST)
        return _export_commit(repo, commit, os.fsencode(out), out_dir, out_base, man_dir, man_base, whole, paths,
                              omits)
    finally:
        for fd in (out_dir, man_dir):
            if fd is not None:
                with contextlib.suppress(OSError):
                    os.close(fd)


def _export_commit(repo, commit, out, out_dir, out_base, man_dir, man_base, whole, paths, omits=()):
    if not os.path.lexists(os.path.join(repo, ".git")):  # before any git call: see the docstring
        raise NotRun(WHY_CLONE)
    r = _git(repo, "rev-parse", "--show-toplevel")
    if r is None:
        raise NotRun(WHY_NO_GIT)
    top = r[1].rstrip(b"\n")
    if r[0] != 0 or not top or not _same_folder(top, os.fsencode(repo)):
        raise NotRun(WHY_CLONE)
    r = _git(repo, "cat-file", "-e", commit + "^{commit}")
    if r is None:
        raise NotRun(WHY_NO_GIT)
    if r[0] != 0:
        return 3, {"refused": "commit-absent", "files": None, "bytes": None}
    held = {p: _as_held(repo, commit, p) for p in (*paths, *omits)}
    specs = [] if whole else ["--"] + [":(literal)" + held[p] for p in paths]
    spelled = () if "".join(specs).isascii() else AS_SPELLED
    r = _git(repo, "ls-tree", "-r", "-z", "-l", "--full-tree", commit, *specs, settings=spelled)
    if r is not None and r[0] != 0:
        # with every tree here, it is a blob's size that is not: a git before 2.45 fails on it, and a later one prints BAD
        trees = _git(repo, "ls-tree", "-r", "-z", "--full-tree", commit, *specs, settings=spelled)
        if trees is not None and trees[0] == 0:
            return 3, {"refused": "blob-absent", "files": None, "bytes": None}
    if r is None or r[0] != 0:
        raise NotRun(WHY_TREE)
    path_max = _path_max(out_dir)
    listed, keep, absent = [], [], False
    skipped = {"link": 0, "submodule": 0, "other": 0, "name": 0, "large": 0}
    omit_segs = [_omit_segs(held[o]) for o in omits]
    omitted = [0] * len(omits)
    for record in r[1].split(b"\0"):
        if not record:
            continue
        head, tab, name = record.partition(b"\t")
        fields = head.split()
        if not tab or not name or len(fields) != 4:
            raise NotRun(WHY_TREE)
        mode, kind, oid, size = fields
        listed.append(name)
        hit = [k for k, o in enumerate(omit_segs) if _under_omit(name.split(b"/"), o)]
        for k in hit:
            omitted[k] += 1
        if hit:
            continue
        if mode == b"120000":
            skipped["link"] += 1
        elif mode == b"160000":
            skipped["submodule"] += 1
        elif mode not in FILE_MODES or kind != b"blob":
            skipped["other"] += 1
        elif not _name_in_class(name):
            skipped["name"] += 1
        elif len(out) + 1 + len(b"/".join(_written_segment(s) for s in name.split(b"/"))) >= path_max:
            skipped["name"] += 1  # written, it could not be opened by its absolute path
        elif not OBJECT_ID_RE.fullmatch(oid.decode("ascii", "replace")):
            raise NotRun(WHY_TREE)
        elif size == b"BAD":  # git could not read the blob's size: a partial clone that lacks it
            absent = True
        elif not size.isdigit():
            raise NotRun(WHY_TREE)
        elif int(size) > EXPORT_FILE_CAP:
            skipped["large"] += 1
        else:
            keep.append((name, oid, int(size)))
    if absent:
        return 3, {"refused": "blob-absent", "files": None, "bytes": None}
    total = sum(size for _, _, size in keep)
    if len(keep) > EXPORT_FILES_CAP or total > EXPORT_BYTES_CAP:
        return 3, {"refused": "over-cap", "files": len(keep), "bytes": total}
    how, done = _export_files(repo, keep, out_dir, out_base, skipped)
    if how == "timeout":
        return 3, {"refused": "timeout", "files": len(keep), "bytes": total}
    if how == "blob-absent":
        return 3, {"refused": "blob-absent", "files": None, "bytes": None}
    try:  # last, so a manifest exists only beside a whole export
        fd = os.open(man_base, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW, 0o600, dir_fd=man_dir)
    except OSError:
        raise NotRun(WHY_EXPORT_WRITE)
    try:
        view = memoryview(b"".join(written + b"\0" + name + b"\0" for written, name, _ in done))
        while view:
            view = view[os.write(fd, view):]
    except OSError:
        raise NotRun(WHY_EXPORT_WRITE)
    finally:
        os.close(fd)
    _IO["writes"] += 1
    got = {"files": len(done), "bytes": sum(size for _, _, size in done), "skipped": skipped,
           "paths": _path_states({p: held[p] for p in paths}, listed, [name for _, name, _ in done], omit_segs)}
    if omits:
        got["omitted"] = dict(zip(omits, omitted))
    return 0, got


# ---- the walkthroughs: the shape ----

class _WItem(_Item):
    """An _Item of a walkthrough: also its last line -- its own, or its block's last line that is neither blank nor a
    comment -- the block under it, and, for a flow mapping read key by key, its pairs."""
    __slots__ = ("last", "child", "pairs")

    def __init__(self, line, key, value, inner=None):
        super().__init__(line, key, value, inner)
        self.last, self.child, self.pairs = line, None, None


class _WFrame:
    """An open block of a walkthrough: its indent, map or seq, its role (root, walkthrough, stamp, steps, step,
    result, captures, capture, attestations, attestation, att-result or None), the item it hangs under, its keys, its
    last item and its last line."""
    __slots__ = ("indent", "kind", "role", "owner", "keys", "item", "end", "step")

    def __init__(self, indent, kind, role, owner=None):
        self.indent, self.kind, self.role, self.owner = indent, kind, role, owner
        self.keys, self.item, self.end, self.step = {}, None, None, None


class _WStep:
    """A step, or an attestation entry: its number, its first and last line, its dash's and its keys' indent, its
    _WResult (an entry's _WAttResult) or None, and its keys, each to its _WItem, once it closes."""
    __slots__ = ("n", "first", "last", "dash", "col", "result", "keys")

    def __init__(self, n, first, dash, col):
        self.n, self.first, self.last, self.dash, self.col, self.result = n, first, first, dash, col, None
        self.keys = {}


class _WResult:
    """A step's result: its first and last line, its outcome's text, and its observed, note, renamed and gone values
    or None."""
    __slots__ = ("line", "last", "outcome", "observed", "note", "renamed", "gone")


class _WAttResult:
    """An attestation entry's result: its first and last line, its outcome's text, and its basis, observed and note
    values or None."""
    __slots__ = ("line", "last", "outcome", "basis", "observed", "note")


class _Walk:
    """A walkthrough in shape: its lines' texts, its top-level items, its walkthrough: block's keys, its steps, its
    captures, each its keys to their values, block or flow, and its attestation entries, each a _WStep."""
    __slots__ = ("texts", "top", "wt", "steps", "captures", "attestations")


def _empty_seq(value):
    """Whether a value on its key's line leaves a block sequence to the lines below it, or is an empty one: empty,
    or [] with spaces between, or none."""
    return value.kind == "empty" or (value.kind == "flow" and value.text[0] == "[" and not value.text[1:-1].strip(" "))


def _flow_pairs(text, nested=False):
    """[(key, _Value)] of a flow mapping `_flow` admitted, one level deep: `{}`, or `{ key: value, ... }`, each key in
    the key grammar followed by `: ` and each value empty, a quoted scalar or a plain one that opens with no indicator,
    or, with `nested`, a collection, given whole; None where it holds anything else -- an entry that is no `key: value`,
    and, without `nested`, a trailing comma."""
    if not (text.startswith("{") and text.endswith("}")):
        return None
    end, pairs = len(text) - 1, []

    def skip(i):
        while i < end and text[i] == " ":
            i += 1
        return i
    i = skip(1)
    if i == end:
        return pairs
    while True:
        m = KEY_RE.match(text, i)
        if m is None:
            return None
        j = skip(m.end())
        c = text[j] if j < end else ""
        if c in ("", ","):
            value = _Value("empty", j, j, "")
        elif c in "'\"":
            k = _quoted(text, j)
            if k is None or k > end:
                return None
            value = _Value("squote" if c == "'" else "dquote", j, k, text[j:k])
            j = k
        elif nested and c in "[{":
            k = _flow(0, text, j)
            value = _Value("flow", j, k, text[j:k])
            j = k
        elif c in "[]{}#%@`|>&*!," or (c in "-?:" and (j + 1 == end or text[j + 1] == " ")):
            return None
        else:
            k = j
            while k < end and text[k] not in ",[]{}" and not (
                    text[k] == ":" and (k + 1 == end or text[k + 1] in " ,[]{}")):
                k += 1
            if k < end and text[k] != ",":
                return None
            body = text[j:k].rstrip(" ")
            value = _Value("plain", j, j + len(body), body)
            j = k
        pairs.append((m.group(1), value))
        j = skip(j)
        if j == end:
            return pairs
        if text[j] != ",":
            return None
        i = skip(j + 1)
        if i == end:
            return pairs if nested else None


# A double-quoted scalar's escapes, as YAML defines them: one character each, and \x, \u and \U with their hex digits.
YAML_ESCAPES = {"0": "\x00", "a": "\x07", "b": "\x08", "t": "\x09", "\x09": "\x09", "n": "\x0a", "v": "\x0b",
                "f": "\x0c", "r": "\x0d", "e": "\x1b", " ": " ", "\"": "\"", "/": "/", "\\": "\\", "N": "\x85",
                "_": "\xa0", "L": "\u2028", "P": "\u2029"}
YAML_HEX_ESCAPES = {"x": 2, "u": 4, "U": 8}
NULL_KEY = ("null",)  # the one key every key whose text is null, Null, NULL or ~, and an absent key, counts as
NULL_WORDS = ("null", "Null", "NULL", "~")


def _key_id(key):
    """What a mapping key is compared by, the walkthrough's one rule for a key twice: its text -- a quoted key's as
    its quotes and escapes give it -- so 1 and "1" are one key and yes and true two; except that a key whose text is
    null, Null, NULL or ~, or no key at all, is NULL_KEY. A key that is not text (a collection) is itself."""
    return NULL_KEY if key is None or (isinstance(key, str) and key in NULL_WORDS) else key


def _yaml_text(kind, token):
    """The text YAML reads a scalar token on one line as: a plain one's own, a single-quoted one's with '' read as ',
    a double-quoted one's with its escapes read; None where a double-quoted one holds an escape YAML does not
    define."""
    if kind == "plain":
        return token
    body = token[1:-1]
    if kind == "squote":
        return body.replace("''", "'")
    out, i = [], 0
    while i < len(body):
        c = body[i]
        if c != "\\":
            out.append(c)
            i += 1
            continue
        e = body[i + 1:i + 2]
        if e in YAML_ESCAPES:
            out.append(YAML_ESCAPES[e])
            i += 2
        elif e in YAML_HEX_ESCAPES:
            k = YAML_HEX_ESCAPES[e]
            digits = body[i + 2:i + 2 + k]
            if len(digits) != k or not all(ch in "0123456789abcdefABCDEF" for ch in digits) \
                    or int(digits, 16) > 0x10FFFF:
                return None
            out.append(chr(int(digits, 16)))
            i += 2 + k
        else:
            return None
    return "".join(out)


def _flow_twice(text):
    """Whether the flow collection `text`, as `_flow` admitted it on one line, holds a key twice in one of its
    mappings, at any depth -- a mapping entry's key being the scalar before its `:`, or the whole entry where it has
    none, and two keys being one by _key_id's rule, by their text and never by the value YAML would resolve it to; a
    key with an escape YAML does not define, or a collection, equals no other. A `:` at a token's start is the value
    indicator, as _flow reads it. Each frame is [bracket, keys seen, the entry's key so far, past its `:`]."""
    stack, i, n = [], 0, len(text)

    def seen(frame, key):
        key = _key_id(key)
        if key in frame[1]:
            return True
        frame[1].add(key)
        return False

    def entry_done(frame):  # an entry of a mapping with no `: ` is a key whose value is null
        twice = frame[0] == "{" and not frame[3] and frame[2] is not None and seen(frame, frame[2])
        frame[2], frame[3] = None, False
        return twice
    while i < n:
        c = text[i]
        if c == " ":
            i += 1
        elif c in "[{":
            stack.append([c, set(), None, False])
            i += 1
        elif c in "]}":
            if entry_done(stack.pop()):
                return True
            i += 1
            if not stack:
                return False
            if not stack[-1][3]:
                stack[-1][2] = object()  # a collection as a key
        elif c == ",":
            if entry_done(stack[-1]):
                return True
            i += 1
        elif c == ":":  # at a token's start, the value indicator, as _flow reads one
            frame = stack[-1]
            if frame[0] == "{" and not frame[3]:
                if seen(frame, frame[2]):
                    return True
                frame[3] = True
            i += 1
        elif c in "'\"":
            end = _quoted(text, i)
            if not stack[-1][3]:
                key = _yaml_text("squote" if c == "'" else "dquote", text[i:end])
                stack[-1][2] = object() if key is None else key
            i = end
        else:
            j = i
            while j < n and text[j] not in ",[]{}" and not (
                    text[j] == ":" and (j + 1 == n or text[j + 1] in " ,[]{}")):
                j += 1
            if not stack[-1][3]:
                stack[-1][2] = text[i:j].rstrip(" ")
            i = j
    return False


def _result_check(pairs, line):
    """WalkOut unless a result's pairs, {key: (line, value)}, hold a plain outcome of the three and each other key on
    its one outcome, RESULT_ONLY's -- an observed or a renamed on differs alone, a note or a gone on blocked alone --
    gone a plain true; `line` the result's own."""
    if "outcome" not in pairs:
        raise WalkOut(line, "outcome")
    at, value = pairs["outcome"]
    if value.kind != "plain" or value.text not in OUTCOMES:
        raise WalkOut(at, "outcome")
    for key, only in RESULT_ONLY:
        if key in pairs and value.text != only:
            raise WalkOut(pairs[key][0], "result")
    if "gone" in pairs and (pairs["gone"][1].kind != "plain" or pairs["gone"][1].text != "true"):
        raise WalkOut(pairs["gone"][0], "result")


def _att_result_check(pairs, line):
    """WalkOut unless an attestation's result pairs, {key: (line, value)}, hold a plain outcome of ATT_OUTCOMES and
    each other key on its one outcome, ATT_RESULT_ONLY's -- a basis on attested alone, an observed on differs alone, a
    note on blocked alone; `line` the result's own."""
    if "outcome" not in pairs:
        raise WalkOut(line, "outcome")
    at, value = pairs["outcome"]
    if value.kind != "plain" or value.text not in ATT_OUTCOMES:
        raise WalkOut(at, "outcome")
    for key, only in ATT_RESULT_ONLY:
        if key in pairs and value.text != only:
            raise WalkOut(pairs[key][0], "result")


def _scalar_value(value):
    """Whether a value is a scalar on its line: empty, plain or quoted."""
    return value.kind in ("empty", "plain", "squote", "dquote")


class _WalkReader:
    """The structure of one walkthrough, a line at a time, on the backlog's line functions: a stack of open blocks,
    each with its role, and the steps and captures as they close. `top_keys` are the top-level keys it takes: a
    walkthrough's, or a record's."""

    def __init__(self, top_keys=TOP_KEYS):
        self.root = _WFrame(0, "map", "root")
        self.stack, self.placed, self.prev_n, self.prev_a = [self.root], 0, 0, 0
        self.steps, self.captures, self.wt, self.top_keys = [], [], None, top_keys
        self.attestations = []

    def line(self, n, line, i, seq):
        while self.stack[-1].indent > i:
            self._close(self.stack.pop())
        self._place(n, line, i, seq)
        self.placed = n

    def end(self, last_line):
        while len(self.stack) > 1:
            self._close(self.stack.pop())
        self._top_done()
        if self.wt is None:
            raise WalkOut(0, "walkthrough")

    def walk(self, texts):
        w = _Walk()
        w.texts, w.top, w.wt, w.steps, w.captures = texts, self.root.keys, self.wt, self.steps, self.captures
        w.attestations = self.attestations
        return w

    def _top_done(self):
        """The top-level item before the next, or the last: a walkthrough: with no block under it is out."""
        item = self.root.item
        if item is not None and item.key == "walkthrough" and not item.had_child:
            raise WalkOut(item.line, "walkthrough")

    def _close(self, frame):
        frame.end = self.placed
        frame.owner.last = frame.end
        keys = frame.keys
        if frame.role == "walkthrough":
            if "id" not in keys or "unit" not in keys:
                raise WalkOut(frame.owner.line, "walkthrough")
            self.wt = keys
        elif frame.role == "result":
            _result_check({k: (it.line, it.value) for k, it in keys.items()}, frame.owner.line)
        elif frame.role == "att-result":
            _att_result_check({k: (it.line, it.value) for k, it in keys.items()}, frame.owner.line)
        elif frame.role == "attestation":
            entry = frame.step
            entry.last, entry.keys = frame.end, keys
            if any(key not in keys for key in ATT_HELD):
                raise WalkOut(entry.first, "attestation")
            item = keys.get("result")
            if item is not None:
                if item.pairs is not None:
                    pairs = item.pairs
                elif item.child is not None:
                    pairs = {k: (it.line, it.value) for k, it in item.child.keys.items()}
                else:  # `result:` with nothing under it
                    raise WalkOut(item.line, "result")
                r = _WAttResult()
                r.line, r.last, r.outcome = item.line, item.last, pairs["outcome"][1].text
                for key in ATT_RESULT_KEYS[1:]:
                    setattr(r, key, pairs[key][1] if key in pairs else None)
                entry.result = r
        elif frame.role == "capture":
            self.captures.append({k: it.value for k, it in keys.items()})
        elif frame.role == "step":
            step = frame.step
            step.last, step.keys = frame.end, keys
            if "action" not in keys:
                raise WalkOut(step.first, "action")
            item = keys.get("result")
            if item is not None:
                if item.pairs is not None:
                    pairs = item.pairs
                elif item.child is not None:
                    pairs = {k: (it.line, it.value) for k, it in item.child.keys.items()}
                else:  # `result:` with nothing under it
                    raise WalkOut(item.line, "result")
                r = _WResult()
                r.line, r.last, r.outcome = item.line, item.last, pairs["outcome"][1].text
                for key in RESULT_KEYS[1:]:
                    setattr(r, key, pairs[key][1] if key in pairs else None)
                step.result = r

    def _child_role(self, frame, item, seq, n):
        """The role of a block opening under `item`, a key of `frame`; WalkOut where the block may not open there."""
        role, key = frame.role, item.key
        if role == "root":
            if key == "walkthrough":
                if seq:
                    raise WalkOut(n, "walkthrough")
                return "walkthrough"
            if key == "steps":
                if not seq:
                    raise WalkOut(n, "step-opener")
                return "steps"
            if key == "captures":
                if not seq:
                    raise WalkOut(n, "capture")
                return "captures"
            if key == "attestations":
                if not seq:
                    raise WalkOut(n, "attestation")
                return "attestations"
            return "stamp" if key == "stamp" else None
        if role in ("step", "attestation") and key == "result":
            if seq:
                raise WalkOut(n, "result")
            return "result" if role == "step" else "att-result"
        if role == "attestation":  # claim, line, class and why: a scalar on its line, nothing under it
            raise WalkOut(n, "attestation")
        if role in ("result", "capture", "att-result"):  # one level deep
            raise WalkOut(n, "result" if role == "att-result" else role)
        return "stamp" if role == "stamp" else None

    def _place(self, n, line, i, seq):
        top = self.stack[-1]
        if top.indent < i:  # a block under top's last item
            item = top.item
            if item is None or item.inner is not None:
                raise WalkOut(n, "indent")
            if not item.opens:
                raise WalkOut(n, "continuation")
            if item.had_child:
                raise WalkOut(n, "indent")
            item.had_child = True
            top = _WFrame(i, "seq" if seq else "map", self._child_role(top, item, seq, n), item)
            item.child = top
            self.stack.append(top)
        if top.kind == "map":
            if seq:
                raise WalkOut(n, "indent")
            got = _mapping(n, line, i)
            if got is None:
                raise WalkOut(n, "continuation")
            item = _WItem(n, got[0], got[1])
            self._key(top, item, n)
            self._flow_once(top, item.value, n, item.key)
            top.keys[item.key] = item
            top.item = item
            return
        if not seq:
            raise WalkOut(n, "indent")
        got = _seq(n, line, i)
        self._entry(top, got, n)
        self._flow_once(top, got[1] if got[0] == "value" else got[2], n, None)

    def _flow_once(self, frame, value, n, key):
        """WalkOut(duplicate-key) where a flow collection on the line holds a key twice in one of its mappings -- a
        target's, an expect's or any other -- the stamp's aside, which is read, never refused."""
        in_stamp = frame.role == "stamp" or (frame.role == "root" and key == "stamp")
        if value.kind == "flow" and not in_stamp and _flow_twice(value.text):
            raise WalkOut(n, "duplicate-key")

    def _key(self, frame, item, n):
        """WalkOut where a key may not stand in `frame`, or its value may not stand after it."""
        role, key, value = frame.role, item.key, item.value
        if role == "root":
            self._top_done()
            if key not in self.top_keys:
                raise WalkOut(n, "top-key")
        elif role == "step" and key not in STEP_KEYS:
            raise WalkOut(n, "step-key")
        elif role == "result" and key not in RESULT_KEYS:
            raise WalkOut(n, "result")
        elif role == "capture" and key not in CAPTURE_KEYS:
            raise WalkOut(n, "capture")
        elif role == "attestation" and key not in ATT_KEYS:
            raise WalkOut(n, "attestation")
        elif role == "att-result" and key not in ATT_RESULT_KEYS:
            raise WalkOut(n, "result")
        # _key_id's rule, as flow mappings take it, in constant time: a block key is plain text, so the rule makes it
        # one with another only where the two are equal, or both null words.
        if role != "stamp" and (key in frame.keys or (_key_id(key) is NULL_KEY
                                                      and any(w in frame.keys for w in NULL_WORDS))):
            raise WalkOut(n, "duplicate-key")
        if role == "root":
            if key == "walkthrough" and value.kind != "empty":
                raise WalkOut(n, "walkthrough")
            if key == "steps" and not _empty_seq(value):
                raise WalkOut(n, "step-opener")
            if key == "captures" and not _empty_seq(value):
                raise WalkOut(n, "capture")
            if key == "attestations" and not _empty_seq(value):
                raise WalkOut(n, "attestation")
        elif role == "walkthrough":
            if key in ("id", "unit") and value.kind != "plain":
                raise WalkOut(n, "walkthrough")
        elif role == "step":
            if key == "action" and not (value.kind in ("plain", "squote", "dquote")
                                        and _scalar_text(value) in ACTIONS):
                raise WalkOut(n, "action")
            if key == "result":
                item.pairs = self._flow_result(value, n)
        elif role == "attestation":
            if key in ("claim", "why") and not _scalar_value(value):
                raise WalkOut(n, "attestation")
            # line: a plain step number, as an entry's n is, written after claim and before class
            if key == "line" and not (value.kind == "plain" and STEP_N_RE.fullmatch(value.text)
                                      and "claim" in frame.keys and "class" not in frame.keys):
                raise WalkOut(n, "attestation")
            if key == "class" and not (value.kind == "plain" and value.text in ATTEST_CLASSES):
                raise WalkOut(n, "attestation")
            if key == "result":
                item.pairs = self._flow_result(value, n, ATT_RESULT_KEYS, _att_result_check)
        elif role in ("result", "capture", "att-result") and not _scalar_value(value):
            raise WalkOut(n, "result" if role == "att-result" else role)

    def _flow_result(self, value, n, keys=RESULT_KEYS, check=_result_check):
        """A result on its key's line -- a step's, or with ATT_RESULT_KEYS and _att_result_check an attestation's:
        its pairs where it is a flow mapping in shape; None where it is empty, a block mapping to follow; WalkOut
        otherwise."""
        if value.kind == "empty":
            return None
        pairs = _flow_pairs(value.text) if value.kind == "flow" else None
        if pairs is None:
            raise WalkOut(n, "result")
        got = {}
        for key, v in pairs:
            if key not in keys:
                raise WalkOut(n, "result")
            if key in got:
                raise WalkOut(n, "duplicate-key")
            got[key] = (n, v)
        check(got, n)
        return got

    def _entry(self, frame, got, n):
        """A `- ` line in the sequence `frame`: a step, a capture, or an item of any other sequence."""
        role, num = frame.role, None
        if role == "steps":
            if got[0] != "map" or got[1] != "n" or got[2].kind != "plain" or not STEP_N_RE.fullmatch(got[2].text):
                raise WalkOut(n, "step-opener")
            num = int(got[2].text)
            if num <= self.prev_n:
                raise WalkOut(n, "step-number")
            self.prev_n = num
        elif role == "attestations":
            if got[0] != "map" or got[1] != "n" or got[2].kind != "plain" or not STEP_N_RE.fullmatch(got[2].text):
                raise WalkOut(n, "attestation")
            num = int(got[2].text)
            if num <= self.prev_a:
                raise WalkOut(n, "attestation")
            self.prev_a = num
        elif role == "captures":
            if got[0] == "value":
                pairs = _flow_pairs(got[1].text) if got[1].kind == "flow" else None
                if pairs is None:
                    raise WalkOut(n, "capture")
                seen = {}
                for key, v in pairs:
                    if key not in CAPTURE_KEYS:
                        raise WalkOut(n, "capture")
                    if key in seen:
                        raise WalkOut(n, "duplicate-key")
                    seen[key] = v
                self.captures.append(seen)
            elif got[1] not in CAPTURE_KEYS or not _scalar_value(got[2]):
                raise WalkOut(n, "capture")
        if got[0] == "value":
            frame.item = _WItem(n, None, got[1])
            return
        key, value, col = got[1], got[2], got[3]
        frame.item = _WItem(n, None, None, inner=col)
        inner_role = {"steps": "step", "captures": "capture", "stamp": "stamp",
                      "attestations": "attestation"}.get(role)
        inner = _WFrame(col, "map", inner_role, frame.item)
        first = _WItem(n, key, value)
        inner.keys[key], inner.item = first, first
        if inner_role in ("step", "attestation"):
            inner.step = _WStep(num, n, frame.indent, col)
            (self.steps if inner_role == "step" else self.attestations).append(inner.step)
        self.stack.append(inner)


def read_walk(data):
    """The walkthrough, a _Walk, where `data` is in evidence-contract section 4's shape; Out at the first line out of
    it, its reason one of WALK_REASONS."""
    reader = _WalkReader()
    texts, last = _read_lines(data, WALK_CAP, reader)
    reader.end(last)
    return reader.walk(texts)


def read_record(data):
    """The record, a _Walk, where `data` is in a record's shape: a walkthrough's, less captures:, stamp: and
    attestations:, each top-key there, so that holding text alone is a property of the shape; Out at the first line
    out of it."""
    reader = _WalkReader(RECORD_TOP_KEYS)
    texts, last = _read_lines(data, WALK_CAP, reader)
    reader.end(last)
    return reader.walk(texts)


def _blank(text):
    """Whether `text` reads as no text: every character whitespace (str.isspace) or a format character, Unicode
    category Cf -- U+200B, U+2060, U+FEFF, U+00AD and the bidirectional controls among them, each shown as nothing --
    the empty text among them. The one test of "more than whitespace" a walk verb makes of a text it writes or
    reads -- an observed text, a note, a basis, a name, an environment, a capture's shows, an attestation entry's
    claim and why, and a coverage entry's why -- so an invisible text is no text. The commands' programs that hold a
    person's or an agent's text to it carry a copy, blank_text, which names this function."""
    return all(ch.isspace() or unicodedata.category(ch) == "Cf" for ch in text)


def _no_text(value):
    """Whether a result's observed, note or basis value reads as no text: absent, empty, null, ~, or a quoted scalar
    that is blank -- whitespace and format characters alone (_blank), '' and "" among them. A double-quoted one whose
    escapes YAML does not define counts as none."""
    if value is None or value.kind == "empty":
        return True
    if value.kind == "plain":
        return value.text in ("null", "Null", "NULL", "~")
    text = _yaml_text(value.kind, value.text)
    return text is None or _blank(text)


def _stamp_state(w):
    """{"state", "page", "blob", "reason"} of the walkthrough's stamp: none, ok in its one form, or out with a reason
    of STAMP_REASONS -- read, never refused."""
    item = w.top.get("stamp")
    if item is None:
        return {"state": "none", "page": None, "blob": None, "reason": None}

    def out(reason):
        assert reason in STAMP_REASONS, reason
        return {"state": "out", "page": None, "blob": None, "reason": reason}
    lines = [t[:-1] if t.endswith("\r") else t for t in w.texts[item.line - 1:item.last]]
    if lines[0] != "stamp:" or len(lines) < 2:
        return out("form")
    got = []
    for line in lines[1:]:
        m = KEY_RE.match(line, 2) if line.startswith("  ") and line[2:3] not in (" ", "#", "-", "") else None
        if m is None:
            return out("form")
        value = _value(0, line, m.end())
        if value.end != len(line) or value.kind not in ("plain", "dquote"):
            return out("form")
        got.append((m.group(1), value))
    if [k for k, _ in got] != ["page", "blob", "at"]:
        return out("keys")
    page, blob, at = (v for _, v in got)
    if page.kind != "plain" or not _stamp_page(page.text):
        return out("page")
    if blob.kind != "plain" or not OBJECT_ID_RE.fullmatch(blob.text):
        return out("blob")
    if at.kind != "dquote" or not STAMP_AT_RE.fullmatch(at.text[1:-1]):
        return out("at")
    return {"state": "ok", "page": page.text, "blob": blob.text, "reason": None}


def _image_class(s):
    """The class a capture's image is in, walk-new's test of one and walk-check's alike: "path" where it is in
    IMAGE_PATH -- ASCII, its extension lowercase, with no empty, . or .. segment, at most IMAGE_PATH_CAP bytes; "url"
    where it is a URL by shape -- one line opening URL_PREFIX, at most URL_CAP characters, holding no whitespace, no
    character X_RE names and no lone surrogate (_one_line's test); None where it is in neither, or is no string.
    backlog-run.md section 11's URL stays the one test of a URL a page may reference: this is not it."""
    if not isinstance(s, str):
        return None
    if (IMAGE_PATH_RE.fullmatch(s) and len(s) <= IMAGE_PATH_CAP
            and all(seg not in ("", ".", "..") for seg in s.split("/"))):
        return "path"
    if (s.startswith(URL_PREFIX) and _one_line(s, URL_CAP) and X_RE.search(s) is None
            and not any(ch.isspace() for ch in s)):
        return "url"
    return None


def _image_kind(value):
    """(kind, text) of a capture's image value on read: its text as YAML reads the scalar, and the kind _image_class
    gives it -- "none" where it is in neither class, empty, or a double-quoted scalar holding an escape YAML does not
    define."""
    text = _yaml_text(value.kind, value.text) if value.kind in ("plain", "squote", "dquote") else None
    return (_image_class(text) or "none"), text


def _walk_report(w):
    """walk-check's object for a walkthrough in shape: counts, step numbers and values in their classes only. Where a
    capture holds image, its slot's entry gains image_kind -- and image, printed, where that is path -- and the
    object images_outside_class, the captures whose image is none, one whose slot is outside its class among them;
    where none holds image, neither key is printed, so the object is what it was before the key. walk-check adds
    _step_moves' seven keys after it, then _attest_report's four, for a walkthrough and never a record."""
    outcomes = {o: [] for o in OUTCOMES + ("none",)}
    no_observed, no_note = [], []
    for s in w.steps:
        r = s.result
        outcomes["none" if r is None else r.outcome].append(s.n)
        if r is not None and r.outcome == "differs" and _no_text(r.observed):
            no_observed.append(s.n)
        if r is not None and r.outcome == "blocked" and _no_text(r.note):
            no_note.append(s.n)
    slots, outside, images, images_outside = [], 0, False, 0
    for c in w.captures:
        slot, after, image = c.get("slot"), c.get("after_step"), c.get("image")
        kind = path = None
        if image is not None:  # R12: the image keys, where a capture holds image
            images = True
            kind, path = _image_kind(image)
            images_outside += kind == "none"
        text = _scalar_text(slot) if slot is not None and slot.kind != "empty" else None
        if text is None or not _unit_id(text):
            outside += 1
            continue
        step = _after_step(after)  # R-f: the move test's one reader -- its number where it is one, else null
        entry = {"slot": text, "after_step": step if type(step) is int else None}
        if kind == "path":  # in IMAGE_PATH, so printed; a URL never is
            entry["image"] = path
        if kind is not None:
            entry["image_kind"] = kind
        slots.append(entry)
    wid, unit = w.wt["id"].value.text, w.wt["unit"].value.text
    report = {"shape": "ok", "id": wid if _unit_id(wid) else None, "unit": unit if _unit_id(unit) else None,
              "steps": [s.n for s in w.steps], "outcomes": outcomes, "differs_no_observed": no_observed,
              "blocked_no_note": no_note, "stamp": _stamp_state(w), "slots": slots, "slots_outside_class": outside}
    if images:
        report["images_outside_class"] = images_outside
    return report


# ---- the walkthroughs: a step's retarget and removal (R27) ----

def _text_of(value):
    """The text YAML reads a scalar value as, where it reads a string: a quoted scalar's, or a plain one's that is no
    word YAML reads as something else (null, ~, a boolean, a number, a date: NON_STRING_RE's); None otherwise, a
    double-quoted scalar holding an escape YAML does not define among them."""
    if value.kind not in ("plain", "squote", "dquote") or (
            value.kind == "plain" and (value.text in NULL_WORDS or NON_STRING_RE.fullmatch(value.text))):
        return None
    return _yaml_text(value.kind, value.text)


def _map_items(item):
    """[(key, value, line, start, end)] of a step key's value read as a one-level mapping of scalars -- a flow mapping
    on the key's own line, or a block mapping under it whose every value is a scalar on its own key's line -- each
    value's token at [start, end) of its line; None where the value is neither."""
    v = item.value
    if v.kind == "flow":
        pairs = _flow_pairs(v.text)
        return None if pairs is None else [(k, pv, item.line, v.start + pv.start, v.start + pv.end) for k, pv in pairs]
    if v.kind != "empty" or item.child is None or item.child.kind != "map":
        return None
    got = []
    for k, it in item.child.keys.items():
        if it.child is not None or not _scalar_value(it.value):
            return None
        got.append((k, it.value, it.line, it.value.start, it.value.end))
    return got


def _target_name(s):
    """(name, line, start, end) where step `s` names a control or a route: its target a mapping holding label once,
    in _map_items' forms, whatever the action, or, on a navigate step, a scalar -- that value's text as YAML reads a
    string (_text_of), not blank (_blank) and not in the digest class -- its token at [start, end) of its line.
    None otherwise: F7-D1's follow-up questions are asked of these steps alone."""
    item = s.keys.get("target")
    if item is None:
        return None
    items = _map_items(item)
    if items is not None:
        found = [(v, line, a, b) for k, v, line, a, b in items if k == "label"]
        if len(found) != 1:
            return None
        value, line, a, b = found[0]
    elif item.value.kind in ("plain", "squote", "dquote") and _scalar_text(s.keys["action"].value) == "navigate":
        value, line, a, b = item.value, item.line, item.value.start, item.value.end
    else:
        return None
    name = _text_of(value)
    if name is None or _blank(name) or DIGEST_RE.fullmatch(name):
        return None
    return name, line, a, b


def _expect_texts(item):
    """(texts, reach) of a step's expect as F7-D3's fourth test and walk-remove read it: texts its values' texts, kind
    aside, as YAML reads each, normalised and joined by a line feed; reach the label's text where the expect is kind
    and label alone, kind's text visible, else None. A plain null, Null, NULL or ~, the whole expect or a value, names
    no text, as _names_text reads it (R-g): it gives no text, and a label so gives no reach. None where it cannot be
    read: neither a scalar nor a one-level mapping of scalars, or a value holding an escape YAML does not define -- an
    expect read as naming every target."""
    v = item.value
    if v.kind in ("plain", "squote", "dquote"):
        if not _names_text(v):  # a plain null word names no text (R-g)
            return "", None
        text = _yaml_text(v.kind, v.text)
        return None if text is None else (_norm(text), None)
    if v.kind == "empty" and item.child is None:
        return "", None
    items = _map_items(item)
    if items is None:
        return None
    texts = {}
    for k, pv, _, _, _ in items:
        if pv.kind != "empty" and (pv.kind != "plain" or _names_text(pv)):  # a plain null word names none (R-g)
            text = _yaml_text(pv.kind, pv.text)
            if text is None:
                return None
            texts[k] = text
    reach = (texts["label"] if len(items) == 2 and set(texts) == {"kind", "label"} and texts["kind"] == "visible"
             else None)
    return "\n".join(_norm(t) for k, t in texts.items() if k != "kind"), reach


def _unstated(s):
    """Whether step `s`'s expect says that the page tells nothing of what follows (evidence-contract.md section 4): a
    mapping of scalars whose kind's text is unstated, in _map_items' forms or, written by a hand, in _flow_loose's; or
    that word alone, a scalar."""
    item = s.keys.get("expect")
    if item is None:
        return False
    v, items = item.value, _map_items(item)
    if _scalar_value(v) and v.kind != "empty":
        return _yaml_text(v.kind, v.text) == "unstated"
    pairs = [i[:2] for i in items] if items is not None else _flow_loose(v.text) if v.kind == "flow" else None
    return any(k == "kind" and pv.kind != "empty" and _yaml_text(pv.kind, pv.text) == "unstated" for k, pv in pairs or ())


def _after_step(value):
    """The step a capture's after_step names: its number, where its text as YAML reads it is a step number -- an
    escaped double-quoted one among them; None where it is null, empty or absent -- a quoted empty text among the
    empty ones (R-e), as walk-check's slots print it -- a capture the walk places after the last step, as it places
    one whose number names no step; True where it is neither a step number nor null, empty or absent -- every step, so
    F7-D3's capture test fails closed. walk-check's slots read after_step here too (R-f), printing its number where it
    is one and null otherwise, so the slot the walk places by and the capture test read one value."""
    if value is None or value.kind == "empty" or (value.kind == "plain" and value.text in NULL_WORDS):
        return None
    text = _yaml_text(value.kind, value.text) if value.kind in ("plain", "squote", "dquote") else None
    if text == "":  # a quoted empty text, "" or '', is empty too
        return None
    return int(text) if text is not None and STEP_N_RE.fullmatch(text) else True


def _word_char(ch):
    """Whether `ch` joins a word for F7-D3's expect test: an ASCII digit, or a letter (str.isalpha) whose Unicode name
    opens LATIN, GREEK or CYRILLIC -- the scripts that set words apart with spaces and marks. Every other character, a
    letter of any other script among them, stands beside a name as an edge would, so in Chinese, Japanese, Korean,
    Thai or any other script a name is named wherever it stands: the test fails closed. Read through WORD_CHARS, each
    character's answer computed once."""
    got = WORD_CHARS.get(ch)
    if got is None:
        got = ch in "0123456789" or (ch.isalpha() and unicodedata.name(ch, "").startswith(WORD_SCRIPTS))
        WORD_CHARS[ch] = got
    return got


def _word_marks(text):
    """Two characters `text` does not hold, the first two from U+E000 up: the marks _word_marked writes."""
    present, marks, cp = set(text), [], 0xE000
    while len(marks) < 2:
        if chr(cp) not in present:
            marks.append(chr(cp))
        cp += 1
    return marks


def _word_marked(text, marks):
    """`text` with each run of word characters (_word_char) between the first mark and the second, every other
    character as it stands. A text holds a name as F7-D3's expect test reads it -- no edge where a word character of
    the text meets a word character at the name's own edge -- exactly where its marked form holds the name's, the name
    marked as though it stood alone: a name whose edge character is a word character opens or closes a run there, so
    its marked form matches only where the text's run opens or closes there too, and a name whose edge character is
    none matches whatever stands beside it. The marks are none of the text's characters, so a match never takes one
    for a character of the text. Runs are found among the alphanumeric runs (WORD_RUN_RE), every word character being
    alphanumeric, a text in ASCII alone marked whole by one C-speed substitution (ASCII_RUN_RE)."""
    if text.isascii():
        return ASCII_RUN_RE.sub(marks[0] + r"\g<0>" + marks[1], text)

    def run(m):
        out, inside = [], False
        for ch in m.group(0):
            word = _word_char(ch)
            if word != inside:
                out.append(marks[0] if word else marks[1])
                inside = word
            out.append(ch)
        if inside:
            out.append(marks[1])
        return "".join(out)
    return WORD_RUN_RE.sub(run, text)


class _ExpectIndex:
    """F7-D3's fourth test over every step at once: each step's expect read once, by _expect_texts, and the texts of
    the readable ones joined into one text searched at C speed -- one C-speed scan of the joined text per distinct
    gone name, and no Python pass over the steps per gone step. first(name, k) is the index of the first step in file
    order, the k-th aside, whose expect names the target `name`: one that cannot be read, or one whose texts hold the
    name normalised as a whole word where words are set apart -- no Latin, Greek or Cyrillic letter or ASCII digit
    (_word_char) directly before it where its first character is one, nor after it where its last is one, so OK is
    named in "Click OK." and in "OK保存" and not in "Booking saved" or "/books", and in any other script any occurrence
    names it -- and that is not a bare reach expectation naming it, whole; None where no step's does."""

    def __init__(self, steps):
        self.unread, self.reach, self.at, texts = [], [], [], []
        for k, s in enumerate(steps):
            item = s.keys.get("expect")
            got = _expect_texts(item) if item is not None else False
            if got is None:  # an expect that cannot be read names every target: the test fails closed
                self.unread.append(k)
            elif got is not False:
                self.reach.append(got[1])
                self.at.append(k)
                texts.append(got[0])
        # Each step's text marked at its word edges (_word_marked), so a name standing as a word is one C-speed find; a
        # normalised name holds no line feed, so no match spans two steps' texts, nor two values of one.
        self.marks = _word_marks("\n".join(texts))
        marked = [_word_marked(t, self.marks) for t in texts]
        self.starts, self.ends, pos = [], [], 0
        for t in marked:
            self.starts.append(pos)
            self.ends.append(pos + len(t))
            pos += len(t) + 1
        self.text = "\n".join(marked)
        self.firsts = {}  # each name's first two steps, read once

    def _two(self, name):
        """The indexes of the first two steps, in file order, whose readable expect names `name`, as a word where its
        edge is a word character (_word_marked) -- none where the name holds a mark, a character no step's text
        holds."""
        got = self.firsts.get(name)
        if got is None:
            plain, got, pos = _norm(name), [], 0
            want = None if any(m in plain for m in self.marks) else _word_marked(plain, self.marks)
            while want is not None and self.starts and len(got) < 2:
                p = self.text.find(want, pos)
                if p == -1:
                    break
                j = bisect.bisect_right(self.starts, p) - 1
                if p + len(want) <= self.ends[j] and self.reach[j] != name:
                    got.append(self.at[j])
                pos = self.ends[j] + 1  # the next step's text: a step counts once
            self.firsts[name] = got
        return got

    def first(self, name, k):
        found = [j for j in self._two(name) if j != k][:1] + [j for j in self.unread[:2] if j != k][:1]
        return min(found) if found else None


def _new_name(value):
    """The name a step's recorded renamed gives, where walk-retarget takes it -- its text as YAML reads a string
    (_text_of), one line of at most STEP_TEXT_CAP characters (_one_line), not blank (_blank) and not in the digest
    class, since a digest names no control or route; None otherwise, the step then in walk-check's renamed_no_name."""
    new = _text_of(value)
    if new is None or not _one_line(new, STEP_TEXT_CAP, False) or _blank(new) or DIGEST_RE.fullmatch(new):
        return None
    return new


def _step_moves(w):
    """R27, the one test of a step's retarget and removal, F7-D1's trigger and F7-D3's four conditions: walk-check
    prints it, walk-record reads retargetable from it, walk-retarget renamed and renamed_no_name, and walk-remove gone
    and gone_kept. retargetable is each step _target_name names a control or a route for; renamed each of those
    whose result holds a renamed that passes the name test (_new_name), and renamed_no_name each whose result holds
    one that fails it, renamed standing on differs alone; renamed_untargetable each step not retargetable whose result
    holds a renamed, which no retarget takes; gone each of those answered blocked holding gone: true; and
    gone_kept one entry per gone step
    kept blocked, its why the first of the four that holds -- first (it is the first step), before (the step before it
    is not answered differs), capture (a capture's after_step names it, or is neither a step number nor null, empty or
    absent, _after_step's True; or, for the last step, a capture's after_step is null, empty or absent, or names no
    step of the walkthrough) and expect (another step's expect names its target in more than a bare reach
    expectation: its texts, kind aside, as _expect_texts reads them, a plain null word giving none (R-g), hold the
    name normalised as a word where words are set apart (_ExpectIndex), and it is not kind and label alone with kind
    visible and label the name, whole; or it cannot be read) -- and by that other step's number for expect, the first
    in file order, None otherwise. failed_last_click is each step answered differs whose expect is unstated (_unstated)
    and which renamed does not list: the page holds no words that what it showed could be rewritten to."""
    names = {s.n: _target_name(s) for s in w.steps}
    ret = [s.n for s in w.steps if names[s.n] is not None]
    held = [s for s in w.steps if names[s.n] is not None and s.result is not None and s.result.renamed is not None]
    renamed = [s.n for s in held if _new_name(s.result.renamed) is not None]
    no_name = [s.n for s in held if _new_name(s.result.renamed) is None]
    untargetable = [s.n for s in w.steps
                    if names[s.n] is None and s.result is not None and s.result.renamed is not None]
    gone = [s.n for s in w.steps if names[s.n] is not None and s.result is not None and s.result.gone is not None]
    gone_set = set(gone)
    afters = [_after_step(c.get("after_step")) for c in w.captures]
    every = any(a is True for a in afters)  # neither a step number nor null, empty or absent: it names every step
    named = {a for a in afters if a is not True and a is not None}
    numbers = {s.n for s in w.steps}
    # null, empty or absent, or names no step of the walkthrough: the walk places that capture after the last step
    after_last = any(a is None or (a is not True and a not in numbers) for a in afters)
    index, kept = None, []  # the expect test's index, made at the first gone step that reaches it
    for k, s in enumerate(w.steps):
        if s.n not in gone_set:
            continue
        why = by = None
        before = w.steps[k - 1].result if k else None
        if k == 0:
            why = "first"
        elif before is None or before.outcome != "differs":
            why = "before"
        elif every or s.n in named or (after_last and k == len(w.steps) - 1):
            why = "capture"
        else:
            index = index or _ExpectIndex(w.steps)
            j = index.first(names[s.n][0], k)
            if j is not None:
                why, by = "expect", w.steps[j].n
        if why is not None:
            kept.append({"n": s.n, "why": why, "by": by})
    named_anew = set(renamed)
    failed = [s.n for s in w.steps
              if s.result is not None and s.result.outcome == "differs" and s.n not in named_anew and _unstated(s)]
    return {"renamed": renamed, "renamed_no_name": no_name, "renamed_untargetable": untargetable, "gone": gone,
            "retargetable": ret, "gone_kept": kept, "failed_last_click": failed}


# ---- the walkthroughs: the escape ----

NO_LINE = frozenset("\n\r\x85\u2028\u2029")  # what no string a walk verb writes may hold


def _dq(text):
    """`text` as a YAML double-quoted scalar on one line: \\ and " escaped with \\, and every C0 control, DEL, C1
    control, U+2028, U+2029, U+FFFE and U+FFFF, and every format character, Unicode category Cf -- the bidirectional
    controls, U+200B, U+2060, U+FEFF and U+00AD among them -- written \\uXXXX, or \\UXXXXXXXX above U+FFFF: none of
    them reaches the file raw, so the line stays in the line shape and reads as it shows."""
    out = []
    for ch in text:
        o = ord(ch)
        if ch in "\\\"":
            out.append("\\" + ch)
        elif (o < 0x20 or 0x7F <= o <= 0x9F or o in (0x2028, 0x2029, 0xFFFE, 0xFFFF)
              or unicodedata.category(ch) == "Cf"):
            out.append("\\u%04X" % o if o <= 0xFFFF else "\\U%08X" % o)
        else:
            out.append(ch)
    return "\"" + "".join(out) + "\""


DQ_U_RE = re.compile(r"[0-9A-Fa-f]{4}", re.ASCII)
DQ_BIG_U_RE = re.compile(r"[0-9A-Fa-f]{8}", re.ASCII)


def _dq_text(token):
    """The text of a double-quoted scalar `token` as _dq writes one -- \\\\, \\", \\uXXXX and \\UXXXXXXXX its only
    escapes, the last at most U+10FFFF; None where it holds anything else."""
    if len(token) < 2 or token[0] != "\"" or token[-1] != "\"":
        return None
    body, out, i = token[1:-1], [], 0
    while i < len(body):
        c = body[i]
        if c == "\"":
            return None
        if c != "\\":
            out.append(c)
            i += 1
        elif body[i + 1:i + 2] in ("\\", "\""):
            out.append(body[i + 1])
            i += 2
        elif body[i + 1:i + 2] == "u" and DQ_U_RE.fullmatch(body[i + 2:i + 6]):
            out.append(chr(int(body[i + 2:i + 6], 16)))
            i += 6
        elif (body[i + 1:i + 2] == "U" and DQ_BIG_U_RE.fullmatch(body[i + 2:i + 10])
              and int(body[i + 2:i + 10], 16) <= 0x10FFFF):
            out.append(chr(int(body[i + 2:i + 10], 16)))
            i += 10
        else:
            return None
    return "".join(out)


def _one_line(value, cap, empty_ok=True):
    """Whether `value` is a string a walk verb writes: at most `cap` characters, holding no line break -- \\n, \\r,
    U+0085, U+2028 or U+2029 -- and no lone surrogate, and not empty unless `empty_ok`."""
    if not isinstance(value, str) or len(value) > cap or (not value and not empty_ok):
        return False
    if any(ch in NO_LINE for ch in value):
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


# ---- the record: the normalisation and the form ----

def _norm(s):
    """A label as the normalisation compares it: NFKC, case-folded, NFKC again, each run of whitespace one space and
    none at either end. The expression is the rule."""
    return " ".join(unicodedata.normalize("NFKC", unicodedata.normalize("NFKC", s).casefold()).split())


def _norm_key(action, target):
    """The bytes a step is compared and digested by -- the one implementation of the normalisation: the action as it
    stands, and the target normalised, a mapping's keys sorted and its `value` set aside, as one compact JSON list in
    UTF-8."""
    t = _norm(target) if isinstance(target, str) else {k: _norm(v) for k, v in target.items() if k != "value"}
    return json.dumps([action, t], ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _digest(action, target):
    """A not-done step's target in a record: sha256: and the lowercase hexadecimal SHA-256 of its _norm_key."""
    return "sha256:" + hashlib.sha256(_norm_key(action, target)).hexdigest()


class _FormOut(Exception):
    """A record's line out of walk-new's form: (line, reason), the reason one of FORM_REASONS."""

    def __init__(self, line, reason):
        assert reason in FORM_REASONS, reason
        Exception.__init__(self, line, reason)
        self.line, self.reason = line, reason


class _Form:
    """A record's lines in file order, taken one at a time by the form check. A list `written` makes the check a
    layout: each line is held to its values' class alone and given to the list as the walk verbs write it, so that
    none is out as rewrite but one no value can be read from, one holding a comment, and an empty list under steps:."""

    def __init__(self, w, written=None):
        self.texts, self.k, self.written = w.texts, 0, written
        self.count = len(w.texts) - 1 if w.texts[-1] == "" else len(w.texts)  # a last \n opens no line
        self.crlf = w.texts[0].endswith("\r")  # the file's line ending, its first line's

    def _text(self, k):
        """Line k's (0-based) text, its line ending set aside, and whether it ends in the file's line ending -- a
        line with none never does."""
        raw = self.texts[k]
        ended = k < len(self.texts) - 1
        cr = ended and raw.endswith("\r")
        return (raw[:-1] if cr else raw), ended and cr == self.crlf

    def take(self, *keys):
        """The next line, (n, text, key, value), its line ending set aside: key and value its mapping's, or, for a
        `- ` line, "-" and its value, or "- " and its first key, and that key's value. _FormOut(0, line) at the file's
        end, and (line) where it is blank, a comment, or none of `keys` -- any `- ` line where `keys` holds "- *" --
        then (rewrite) where its line ending is not the file's."""
        if self.k == self.count:
            raise _FormOut(0, "line")
        n, (text, ended) = self.k + 1, self._text(self.k)
        self.k += 1
        rest = text.lstrip(" ")
        if not rest or rest[0] == "#":
            raise _FormOut(n, "line")
        col, key, value = len(text) - len(rest), None, None
        try:
            if rest == "-" or rest.startswith("- "):
                got = _seq(n, text, col)
                key, value = ("-", got[1]) if got[0] == "value" else ("- " + got[1], got[2])
            else:
                got = _mapping(n, text, col)
                if got is not None:
                    key, value = got
        except Out:  # the shape read this line already, so none raises; a line that would is no key here
            key = None
        if key not in keys and not ("- *" in keys and key is not None and key.startswith("-")):
            raise _FormOut(n, "line")
        if not ended if self.written is None else text[value.end:].strip(" "):  # a layout drops no comment
            raise _FormOut(n, "rewrite")
        return n, text, key, value

    def top(self, key):
        """take(key) for a top-level key, the IGNORE_LINE directly above it passed over: a record an earlier release
        wrote holds none, and is in its form."""
        if self.k < self.count and self._text(self.k)[0] == IGNORE_LINE:
            if not self._text(self.k)[1] and self.written is None:
                raise _FormOut(self.k + 1, "rewrite")
            self.k += 1
        return self.take(key)

    def line(self, n, text, written):
        """_FormOut(rewrite) unless the line is what the walk verbs would write for its values -- as this release
        writes it, or as a release before 1.55.0 wrote it (_older_rendering), with a format character other than a
        bidirectional control raw: both are layouts a walk verb wrote, so a capture an earlier release recorded is
        read in its form."""
        if self.written is not None:
            self.written.append(written)
        elif text != written and text != _older_rendering(written):
            raise _FormOut(n, "rewrite")

    def item(self):
        """Whether a next line stands and opens a `- ` item."""
        if self.k == self.count:
            return False
        rest = self._text(self.k)[0].lstrip(" ")
        return rest == "-" or rest.startswith("- ")

    def end(self):
        """_FormOut(line) where a line is left after the last step."""
        if self.k < self.count:
            raise _FormOut(self.k + 1, "line")


# Unicode's Bidi_Control characters, which every release's walk verbs have written escaped.
BIDI_CONTROLS = frozenset("\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
DQ_ESCAPE_RE = re.compile(r"\\(?:\\|u([0-9A-F]{4})|U([0-9A-F]{8}))")


def _older_rendering(written):
    """`written`, a line as the walk verbs write it, as a release before 1.55.0 wrote it: each format character but a
    bidirectional control, which _dq writes escaped, raw -- those releases escaped only the bidirectional controls
    among the format characters. Every other byte as it stands, a \\\\ among them."""
    def raw(m):
        if m.group(0) == "\\\\":
            return m.group(0)
        ch = chr(int(m.group(1) or m.group(2), 16))
        return ch if unicodedata.category(ch) == "Cf" and ch not in BIDI_CONTROLS else m.group(0)
    return DQ_ESCAPE_RE.sub(raw, written)


def _form_text(n, value, cap, empty_ok=True):
    """The text of a one-line string value, held to the class its writing verb holds it to; _FormOut(class) where it
    is no string -- empty, a collection, or a plain token YAML reads as no string (null, ~, a boolean, a number, a
    date: NON_STRING_RE's) -- or outside that class, and (rewrite) where it is a double-quoted scalar holding an
    escape YAML does not define."""
    if value is None or value.kind not in ("plain", "squote", "dquote") or (
            value.kind == "plain" and (value.text in NULL_WORDS or NON_STRING_RE.fullmatch(value.text))):
        raise _FormOut(n, "class")
    text = _yaml_text(value.kind, value.text)
    if text is None:
        raise _FormOut(n, "rewrite")
    if not _one_line(text, cap, empty_ok) or not (empty_ok or not _blank(text)):
        raise _FormOut(n, "class")
    return text


def _flow_scalar(text, j, end):
    """(value, the index past it) of the scalar at text[j] in a flow collection `_flow` admitted, whose closing bracket
    is text[end], the _Value empty where the item is; None where none stands there: a collection, or a plain scalar
    not every YAML reader takes for one -- opening with an indicator, or holding a `:` that ends it."""
    c = text[j] if j < end else ""
    if c in ("", ","):
        return _Value("empty", j, j, ""), j
    if c in "'\"":
        k = _quoted(text, j)
        return None if k is None or k > end else (_Value("squote" if c == "'" else "dquote", j, k, text[j:k]), k)
    if c in "[]{}#%@`|>&*!?:" or (c == "-" and text[j + 1] in " ,[]{}"):
        return None
    k = j
    while text[k] not in ",[]{}":
        if text[k] == ":" and text[k + 1] in " ,[]{}":
            return None
        k += 1
    body = text[j:k].rstrip(" ")
    return _Value("plain", j, j + len(body), body), k


def _flow_items(text):
    """[_Value] of a one-level flow sequence `_flow` admitted, a comma after its last item taken; None where an item is
    empty, or no scalar (_flow_scalar) -- a collection or a `key: value` pair among them."""
    end, items, j = len(text) - 1, [], 1
    while True:
        while text[j] == " ":
            j += 1
        if j == end:
            return items
        got = _flow_scalar(text, j, end)
        if got is None or got[0].kind == "empty":
            return None
        items.append(got[0])
        j = got[1]
        while text[j] == " ":
            j += 1
        if j < end and text[j] != ",":
            return None
        j = min(j + 1, end)


def _flow_loose(text):
    """[(key, _Value)] of a one-level flow mapping `_flow` admitted that _flow_pairs does not read -- a key quoted, a
    `:` with no space after a quoted key, a trailing comma -- each key as its quotes give it; None where an entry has
    no `:`, a key holds an escape YAML does not define, or a value is no scalar (_flow_scalar)."""
    if not (text.startswith("{") and text.endswith("}")):
        return None
    end, pairs = len(text) - 1, []

    def skip(i):
        while i < end and text[i] == " ":
            i += 1
        return i
    i = skip(1)
    while i < end:
        if text[i] in "'\"":
            j = _quoted(text, i)
            if j is None or j > end:
                return None
            key = _yaml_text("squote" if text[i] == "'" else "dquote", text[i:j])
        else:
            j = i
            while j < end and text[j] not in ",[]{}" and not (text[j] == ":" and text[j + 1:j + 2] in (" ", ",", "}")):
                j += 1
            key = text[i:j].rstrip(" ")
        j = skip(j)
        if key is None or j >= end or text[j] != ":":
            return None
        got = _flow_scalar(text, skip(j + 1), end)
        if got is None:
            return None
        value, j = got
        pairs.append((key, value))
        j = skip(j)
        if j == end:
            return pairs
        if text[j] != ",":
            return None
        i = skip(j + 1)
    return pairs  # {} or a trailing comma


def _form_map(n, value, item):
    """A target's or an expect's mapping, {key: text}, in the file's order, held to walk-new's class: _FormOut(rewrite)
    where it is a block under its key, and (class) where it is null, no mapping walk-new writes, a key outside its
    class, or a value no string in its class."""
    if value.kind == "empty":
        raise _FormOut(n, "rewrite" if item.child is not None else "class")
    # A mapping walk-new would write otherwise -- a key quoted, no space after a `:`, a trailing comma -- is read by
    # _flow_loose, so that it is held to the class first and then, rewritten, does not give the line's bytes.
    pairs = _flow_pairs(value.text) if value.kind == "flow" else None
    if pairs is None and value.kind == "flow":
        pairs = _flow_loose(value.text)
    if pairs is None:
        raise _FormOut(n, "class")
    got = {}
    for key, v in pairs:
        if not JSON_KEY_RE.fullmatch(key) or key in STATUS_RESERVED:
            raise _FormOut(n, "class")
        got[key] = _form_text(n, v, STEP_TEXT_CAP)
    return got


def _record_form(w, values=None, written=None):
    """None where the record `w`, in a record's shape, is in walk-new's form, line for line; otherwise (line, reason),
    its first line out of the form -- line 0 where the file ends before a line the form needs -- and the reason, one
    of FORM_REASONS. Each line is parsed into its values, each value held to its writing verb's class, and the line
    written again as walk-new, walk-append or walk-record would write those values, which must give its bytes. A dict
    `values` is given what those lines hold, decoded, for walk-new to write again, and is read only where the form is
    written: role, environment and preconditions, and steps, each recorded step's n to (its outcome, its action,
    target and expect -- for a blocked step, its target the digest and its expect None, since it holds none). A list
    `written` is given each line as the walk verbs write it (_Form)."""
    f, got = _Form(w, written), {} if values is None else values
    try:
        n, text, _, _ = f.top("walkthrough")
        f.line(n, text, "walkthrough:")
        for name in ("id", "unit"):  # each written plain, so each in --walkthrough's class
            n, text, _, value = f.take(name)
            if value.kind != "plain" or not _walkthrough(value.text):
                raise _FormOut(n, "class")
            f.line(n, text, "  %s: %s" % (name, value.text))
        for name in ("role", "environment"):  # the environment walk-new's class: one line, not blank
            n, text, _, value = f.take(name)
            got[name] = _form_text(n, value, STEP_TEXT_CAP, name == "role")
            f.line(n, text, "  %s: %s" % (name, _dq(got[name])))
        n, text, _, value = f.top("preconditions")
        got["preconditions"] = []
        if value.kind == "flow" and value.text[0] == "[":  # walk-new writes [] alone in flow, and items as a block
            items = _flow_items(value.text)
            if items is None:
                raise _FormOut(n, "rewrite")
            got["preconditions"] = [_form_text(n, v, STEP_TEXT_CAP) for v in items]
            f.line(n, text, "preconditions:" if items else "preconditions: []")
            for item in got["preconditions"]:
                f.line(n, text, "  - " + _dq(item))
        elif value.kind != "empty":
            raise _FormOut(n, "class")
        else:
            f.line(n, text, "preconditions:")
            at = n
            while f.item():
                n, text, key, value = f.take("- *")
                if key != "-":  # a mapping, which no --from's preconditions hold
                    raise _FormOut(n, "class")
                got["preconditions"].append(_form_text(n, value, STEP_TEXT_CAP))
                f.line(n, text, "  - " + _dq(got["preconditions"][-1]))
            if n == at:  # no item: null, which no --from holds
                raise _FormOut(at, "class")
        n, text, _, value = f.top("steps")
        if value.kind != "empty":  # an empty list, which the shape takes and `steps:` alone, null, is not
            raise _FormOut(n, "rewrite")
        f.line(n, text, "steps:")
        got["steps"] = {}
        for k, s in enumerate(w.steps, 1):
            _form_step(f, k, s, got["steps"])
        f.end()
    except _FormOut as e:
        return e.line, e.reason
    return None


def _form_step(f, k, s, steps):
    """The k-th step `s` in walk-new's form, its result as walk-record writes one, a blocked step in the digest form
    and no other step in it; _FormOut at its first line not so. `steps` is given s.n's (outcome, step) once the step
    is in its form: its action, target and expect, decoded -- a blocked step's target its digest, its expect None."""
    n, text, _, _ = f.take("- n")
    if n != s.first:
        raise _FormOut(n, "line")
    f.line(n, text, "  - n: %d" % s.n)
    if s.n != k or k > STEPS_CAP:  # 1 to k, k at most 200, as no walk verb writes more
        raise _FormOut(n, "number")
    if s.result is None:
        raise _FormOut(n, "result")
    blocked = s.result.outcome == "blocked"
    n, text, _, value = f.take("action")
    action = _scalar_text(value)
    f.line(n, text, "    action: " + action)
    n, text, _, value = f.take("target")
    if value.kind == "empty" or (value.kind == "flow" and value.text[0] == "{"):
        target = _form_map(n, value, s.keys["target"])
    else:
        target = _form_text(n, value, STEP_TEXT_CAP)
    digest = isinstance(target, str) and DIGEST_RE.fullmatch(target) is not None
    if blocked and not digest:
        raise _FormOut(n, "digest")
    if digest and not blocked:  # the digest form's target is the blocked step's alone (m14)
        raise _FormOut(n, "class" if "expect" in s.keys else "digest")
    f.line(n, text, "    target: " + (_dq(target) if isinstance(target, str) else _flow_map(target)))
    n, text, key, value = f.take("expect", "result")
    if blocked == (key == "expect"):  # an expect on a blocked step, or none on another
        raise _FormOut(n, "digest")
    expect = None
    if key == "expect":
        expect = _form_map(n, value, s.keys["expect"])
        if "kind" not in expect:
            raise _FormOut(n, "class")
        f.line(n, text, "    expect: " + _flow_map(expect))
        n, text, key, value = f.take("result")
    if value.kind != "flow":  # a result in block form
        raise _FormOut(n, "result")
    if s.result.renamed is not None or s.result.gone is not None:  # a record takes neither: a capture's answers
        raise _FormOut(n, "class")
    answer = {"outcome": s.result.outcome}
    for name, outcome in (("observed", "differs"), ("note", "blocked")):
        if s.result.outcome == outcome:  # walk-record's answer class: required there, a text, not whitespace alone
            answer[name] = _form_text(n, getattr(s.result, name), ANSWER_TEXT_CAP, False)
    f.line(n, text, _result_line(4, answer, ""))
    steps[s.n] = (s.result.outcome, {"action": action, "target": target, "expect": expect})


# ---- the walkthroughs on disk ----

class _Place:
    """Where a walk verb reads and writes, under .dev-workflows: a walkthrough under walkthroughs, or, under --record,
    a record under records -- its directory, its fixed exit-2 texts, and its shape's reader."""
    __slots__ = ("dir", "why_dir", "why_file", "why_read", "why_write", "why_raced", "read")

    def __init__(self, *fields):
        for name, value in zip(self.__slots__, fields):
            setattr(self, name, value)


WALK_PLACE = _Place(WALK_DIR, WHY_WALK_DIR, WHY_WALK_FILE, WHY_WALK_READ, WHY_WALK_WRITE, WHY_WALK_RACED, read_walk)
RECORD_PLACE = _Place(RECORD_DIR, WHY_RECORD_DIR, WHY_RECORD_FILE, WHY_RECORD_READ, WHY_RECORD_WRITE,
                      WHY_RECORD_RACED, read_record)


def _walk_dir(dfd, create=False, place=WALK_PLACE):
    """A descriptor of the place's directory -- walkthroughs, or records -- in the open .dev-workflows `dfd`: a real
    directory by lstat, opened without following a link; with `create`, made first where absent, mode 0777 less the
    umask. NotRun otherwise."""
    try:
        st = os.stat(place.dir, dir_fd=dfd, follow_symlinks=False)
    except FileNotFoundError:
        if not create:
            raise NotRun(place.why_dir)
        try:
            os.mkdir(place.dir, 0o777, dir_fd=dfd)
        except FileExistsError:  # made meanwhile: tested below as any other
            pass
        except OSError:
            raise NotRun(place.why_write)
        try:
            st = os.stat(place.dir, dir_fd=dfd, follow_symlinks=False)
        except OSError:
            raise NotRun(place.why_dir)
    except OSError:
        raise NotRun(place.why_dir)
    if not stat.S_ISDIR(st.st_mode):
        raise NotRun(place.why_dir)
    try:
        wfd = os.open(place.dir, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0),
                      dir_fd=dfd)
    except OSError:
        raise NotRun(place.why_dir)
    fst = os.fstat(wfd)
    if not stat.S_ISDIR(fst.st_mode) or (fst.st_dev, fst.st_ino) != (st.st_dev, st.st_ino):
        os.close(wfd)
        raise NotRun(place.why_dir)
    return wfd


def _walk_probe(dfd, place=WALK_PLACE):
    """NotRun(the place's why_dir) where its directory in the open .dev-workflows `dfd` is there and no real
    directory."""
    try:
        st = os.stat(place.dir, dir_fd=dfd, follow_symlinks=False)
    except FileNotFoundError:
        return
    except OSError:
        raise NotRun(place.why_dir)
    if not stat.S_ISDIR(st.st_mode):
        raise NotRun(place.why_dir)


def _nothing_at(top, wid, place):
    """Whether nothing stands at the place's file <id>.yml, by lstat: its directory absent, or, that a real directory,
    no entry of that name in it. Anything else that stands there -- a link, one to nothing among them, a FIFO, a
    directory, or the directory itself a link or a file -- is the reader's to refuse, with its own line."""
    dfd = _open_dir(top)
    try:
        try:
            st = os.stat(place.dir, dir_fd=dfd, follow_symlinks=False)
        except FileNotFoundError:
            return True
        except OSError:
            return False
        if not stat.S_ISDIR(st.st_mode):
            return False
        wfd = _walk_dir(dfd, False, place)
        try:
            os.stat(wid + ".yml", dir_fd=wfd, follow_symlinks=False)
        except FileNotFoundError:
            return True
        except OSError:
            return False
        finally:
            os.close(wfd)
        return False
    finally:
        os.close(dfd)


def _walk_read_at(wfd, wid, place=WALK_PLACE):
    return _read_file_at(wfd, wid + ".yml", WALK_CAP, place.why_file, place.why_read)


def _walk_read(top, wid, place=WALK_PLACE):
    """(bytes, mode) of <top>'s walkthrough <id>, or its record, as _read_file_at reads a file, to WALK_CAP."""
    dfd = _open_dir(top)
    try:
        wfd = _walk_dir(dfd, False, place)
        try:
            got = _walk_read_at(wfd, wid, place)
        finally:
            os.close(wfd)
    finally:
        os.close(dfd)
    _IO["reads"] += 1
    return got


def _write_walk(top, wid, data, mode, expect, place=WALK_PLACE):
    """Replace the walkthrough, or the record, with `data` by _replace_at, its last look _walk_read_at's. _Changed
    where the file no longer holds `expect`; OSError or NotRun where it cannot write."""
    dfd = _open_dir(top)
    try:
        wfd = _walk_dir(dfd, False, place)
        try:
            _replace_at(wfd, wid + ".yml", data, mode, expect, lambda: _walk_read_at(wfd, wid, place)[0])
        finally:
            with contextlib.suppress(OSError):
                os.close(wfd)
    finally:
        with contextlib.suppress(OSError):
            os.close(dfd)


# What os.link raises where the file system makes no hard link here, as exFAT and some shared folders make none.
NO_HARD_LINK = frozenset(getattr(errno, name) for name in ("EPERM", "ENOTSUP", "EOPNOTSUPP", "ENOSYS", "EXDEV")
                         if hasattr(errno, name))


def _create_walk(top, wid, data, place=WALK_PLACE):
    """Create the walkthrough, or the record, holding `data`, exclusively: a new file beside it, mode 0666 less the
    umask, written and synced, linked to its name -- which fails where any entry has that name -- then removed; or,
    where the file system makes no hard link (NO_HARD_LINK), created under its name by _create_at instead. Makes
    the place's directory where it is absent. False where the name is taken; NotRun where it cannot write."""
    dfd = _open_dir(top)
    tmpname = wfd = None
    try:
        wfd = _walk_dir(dfd, True, place)
        tmpname = ".%s.yml.%d.%s.tmp" % (wid, os.getpid(), os.urandom(4).hex())
        fd = os.open(tmpname, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o666, dir_fd=wfd)
        try:
            view = memoryview(data)
            while view:
                view = view[os.write(fd, view):]
            os.fsync(fd)
        finally:
            os.close(fd)
        try:
            os.link(tmpname, wid + ".yml", src_dir_fd=wfd, dst_dir_fd=wfd, follow_symlinks=False)
        except FileExistsError:
            return False
        except OSError as e:
            if e.errno not in NO_HARD_LINK:
                raise
            try:
                _create_at(wfd, wid + ".yml", data, 0o666, place.why_write)
            except FileExistsError:
                return False
        _IO["writes"] += 1
        _READS.clear()
        with contextlib.suppress(OSError):
            os.fsync(wfd)
        return True
    except OSError:
        raise NotRun(place.why_write)
    finally:
        if tmpname is not None:
            with contextlib.suppress(OSError):
                os.unlink(tmpname, dir_fd=wfd)
        for fd in (wfd, dfd):
            if fd is not None:
                with contextlib.suppress(OSError):
                    os.close(fd)


def _no_dup(pairs):
    keys = [k for k, _ in pairs]
    if len(set(keys)) != len(keys):
        raise ValueError("a key twice")
    return dict(pairs)


def _no_constant(name):
    raise ValueError("not JSON")


def _read_json(path, cap, why):
    """The JSON value in the file `path` names -- a regular file by lstat, opened without following a link and never
    waited on, at most `cap` bytes, UTF-8, strictly, no key twice in an object and no NaN or Infinity; NotRun(why)
    for any of it."""
    try:
        st = os.lstat(path)
        if not stat.S_ISREG(st.st_mode):
            raise NotRun(why)
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    except OSError:
        raise NotRun(why)
    try:
        fst = os.fstat(fd)
        if not stat.S_ISREG(fst.st_mode) or (fst.st_dev, fst.st_ino) != (st.st_dev, st.st_ino):
            raise NotRun(why)
        chunks, left = [], cap + 1
        while left > 0:
            b = os.read(fd, min(left, 1 << 16))
            if not b:
                break
            chunks.append(b)
            left -= len(b)
    except OSError:
        raise NotRun(why)
    finally:
        os.close(fd)
    _IO["reads"] += 1
    data = b"".join(chunks)
    if len(data) > cap:
        raise NotRun(why)
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=_no_dup, parse_constant=_no_constant)
    except Exception:  # a decode, a parse, a key twice, a constant, a nesting too deep: all one answer
        raise NotRun(why)


def _answer(path, record=False, attestation=False):
    """walk-record's answer: {"outcome", "observed"?, "note"?, "renamed"?, "gone"?}, held to its class -- renamed, a
    text as observed is but at most STEP_TEXT_CAP characters, on differs alone, and gone, JSON true, on blocked alone,
    each optional there, and neither where `record`, since a record takes neither; NotRun(WHY_ANSWER) otherwise. With
    `attestation`, walk-record --attestation's: {"outcome", <its one key>}, the outcome one of ATT_OUTCOMES and its key
    ATT_RESULT_ONLY's -- basis on attested, observed on differs, note on blocked -- required, alone beside it, and a
    text on one line of 1 to 2,000 characters that is not blank (_blank). Each text, renamed among them, holds more
    than whitespace and format characters, so an invisible one is none."""
    a = _read_json(path, ANSWER_CAP, WHY_ANSWER)
    if attestation:
        if not isinstance(a, dict) or a.get("outcome") not in ATT_OUTCOMES:
            raise NotRun(WHY_ANSWER)
        key = next(k for k, only in ATT_RESULT_ONLY if only == a["outcome"])
        if set(a) != {"outcome", key} or not (_one_line(a[key], ANSWER_TEXT_CAP, False) and not _blank(a[key])):
            raise NotRun(WHY_ANSWER)
        return a
    if not isinstance(a, dict) or a.get("outcome") not in OUTCOMES:
        raise NotRun(WHY_ANSWER)
    want = {"confirmed": set(), "differs": {"observed"}, "blocked": {"note"}}[a["outcome"]]
    may = set() if record else {"confirmed": set(), "differs": {"renamed"}, "blocked": {"gone"}}[a["outcome"]]
    if not ({"outcome"} | want <= set(a) <= {"outcome"} | want | may) or not all(
            _one_line(a[k], ANSWER_TEXT_CAP, False) and not _blank(a[k])
            for k in want):  # whitespace and format characters alone are no observed text, and no note
        raise NotRun(WHY_ANSWER)
    if "renamed" in a and not (_one_line(a["renamed"], STEP_TEXT_CAP, False) and not _blank(a["renamed"])):
        raise NotRun(WHY_ANSWER)
    if "gone" in a and a["gone"] is not True:
        raise NotRun(WHY_ANSWER)
    return a


def _flow_object(value):
    """Whether `value` is an object walk-new writes as a flow mapping: each key in JSON_KEY_RE, less the words YAML
    reads as no string, and each value a string walk-new writes."""
    return isinstance(value, dict) and all(
        JSON_KEY_RE.fullmatch(k) and k not in STATUS_RESERVED and _one_line(v, STEP_TEXT_CAP)
        for k, v in value.items())


def _step_class(s):
    """Whether `s` is a step walk-new writes: action one of the five, target a string or an object, expect an object
    holding kind, and no other key."""
    return (isinstance(s, dict) and set(s) == {"action", "target", "expect"} and s["action"] in ACTIONS
            and (_one_line(s["target"], STEP_TEXT_CAP) or _flow_object(s["target"]))
            and _flow_object(s["expect"]) and "kind" in s["expect"])


def _record_step(s):
    """Whether `s` is a step a recorded step stands for: {"record_step": <n>}, that key alone, n a JSON integer --
    never a boolean -- in the step-number class. Which step it names, and whether that one may be written, is the
    record's to say (_from_record)."""
    return (isinstance(s, dict) and set(s) == {"record_step"} and type(s["record_step"]) is int
            and STEP_N_RE.fullmatch(str(s["record_step"])) is not None)


def _steps_class(steps, record_step=False):
    """Whether `steps` is a list of 1 to STEPS_CAP steps, each a full step walk-new writes or, where `record_step`,
    a {"record_step": <n>}: walk-new's --from's -- save the [] it takes beside an attestation (_steps_spec) --,
    walk-append's and align's."""
    return isinstance(steps, list) and 1 <= len(steps) <= STEPS_CAP and all(
        _step_class(s) or (record_step and _record_step(s)) for s in steps)


def _head_class(head):
    """Whether walk-new's role, environment and preconditions are in its class: two strings it writes, the environment
    not blank (_blank), and a list of strings it writes."""
    return (_one_line(head["role"], STEP_TEXT_CAP) and _one_line(head["environment"], STEP_TEXT_CAP, False)
            and not _blank(head["environment"])
            and isinstance(head["preconditions"], list)
            and all(_one_line(p, STEP_TEXT_CAP) for p in head["preconditions"]))


def _captures_class(captures, count):
    """Whether --from's captures are in walk-new's class: a list, each entry an object holding CAPTURE_KEYS alone --
    slot in the unit-id class, each slot once; after_step a JSON integer, never a boolean, from 1 to `count`, the
    steps the file will hold; shows a string walk-new writes that is not blank (_blank); image in one of _image_class's
    classes."""
    if not isinstance(captures, list):
        return False
    slots = set()
    for c in captures:
        if not (isinstance(c, dict) and set(c) == set(CAPTURE_KEYS)
                and isinstance(c["slot"], str) and _unit_id(c["slot"]) and c["slot"] not in slots
                and type(c["after_step"]) is int and 1 <= c["after_step"] <= count
                and _one_line(c["shows"], STEP_TEXT_CAP, False) and not _blank(c["shows"])
                and _image_class(c["image"]) is not None):
            return False
        slots.add(c["slot"])
    return True


def _attestation_class(e):
    """Whether `e` is an attestation entry a --from gives: {"claim", "line", "class", "why"}, claim and why each a
    string a walk verb writes, at most STEP_TEXT_CAP characters, that is not blank, line a JSON integer -- never a
    boolean -- from 1 to 999,999,999 (_line_number), and class a string. Whether the class is one ATTEST_CLASSES names
    is the caller's to test: walk-attest refuses another, exit 3 class, and walk-new holds its --from to them."""
    return (isinstance(e, dict) and set(e) == set(ATT_HELD) and isinstance(e["class"], str)
            and _line_number(e["line"])
            and all(_one_line(e[k], STEP_TEXT_CAP, False) and not _blank(e[k]) for k in ("claim", "why")))


def _attestations_class(entries):
    """Whether walk-new's --from attestations are in its class: a list of at most STEPS_CAP entries, [] the same as
    none, each in _attestation_class and its class one of ATTEST_CLASSES."""
    return isinstance(entries, list) and len(entries) <= STEPS_CAP and all(
        _attestation_class(e) and e["class"] in ATTEST_CLASSES for e in entries)


def _steps_spec(path, new, capture=False):
    """walk-new's --from object, `new`, or walk-append's, held to its class; NotRun(WHY_STEPS_FILE) otherwise. With
    `capture` -- walk-new's without --record, and no other verb's -- it also takes captures, [] the same as none;
    attestations, in walk-attest's --from form, [] the same as none, and steps [] where they hold at least one; a
    step {"record_step": <n>}; and "from_record": true in place of role, environment and preconditions. Every test
    here is of --from alone: the record those name is read after it, by _from_record."""
    spec = _read_json(path, STEPS_FILE_CAP, WHY_STEPS_FILE)
    from_record = capture and isinstance(spec, dict) and "from_record" in spec
    keys = ({"unit", "from_record", "steps"} if from_record
            else {"unit", "role", "environment", "preconditions", "steps"} if new else {"steps"})
    for key in ("captures", "attestations"):
        if capture and isinstance(spec, dict) and key in spec:
            keys = keys | {key}
    if not isinstance(spec, dict) or set(spec) != keys or (from_record and spec["from_record"] is not True):
        raise NotRun(WHY_STEPS_FILE)
    steps = spec["steps"]
    if "attestations" in keys:  # 0 steps where --from holds an attestation: a walkthrough of no step
        ok = _attestations_class(spec["attestations"]) and (_steps_class(steps, capture) or (
            isinstance(steps, list) and not steps and bool(spec["attestations"])))
    else:
        ok = _steps_class(steps, capture)
    if ok and new:
        ok = (isinstance(spec["unit"], str) and _walkthrough(spec["unit"])  # written plain, as --id is
              and (from_record or _head_class(spec)))
    if ok and "captures" in keys:
        ok = _captures_class(spec["captures"], len(steps))
    if not ok:
        raise NotRun(WHY_STEPS_FILE)
    return spec


def _record_answer(spec, path):
    """Under --record, the one step --from holds and the answer --answer gives it: --from holding more than one step,
    or a step whose string target is in the digest class, which is the digest form's alone (m14), is outside its class,
    NotRun(WHY_STEPS_FILE); then the answer, held as walk-record holds one."""
    steps = spec["steps"]
    if len(steps) != 1 or (isinstance(steps[0]["target"], str) and DIGEST_RE.fullmatch(steps[0]["target"])):
        raise NotRun(WHY_STEPS_FILE)
    return _answer(path, True)


def _roles_spec(path):
    """walk-check --record's --roles: a JSON list of 1 to 64 strings, each one a walk verb writes, at most 500
    characters on one line; NotRun(WHY_ROLES) otherwise."""
    roles = _read_json(path, STEPS_FILE_CAP, WHY_ROLES)
    if not (isinstance(roles, list) and 1 <= len(roles) <= ROLES_CAP
            and all(_one_line(r, STEP_TEXT_CAP) for r in roles)):
        raise NotRun(WHY_ROLES)
    return roles


def _line_number(v):
    """A line or step number in a JSON file: an integer -- never a boolean -- from 1 to 999,999,999."""
    return type(v) is int and 1 <= v <= 999999999


def _cover_entry(e):
    """Whether `e` is a coverage entry: {"line", "steps"}, the steps 1-based indices, at least one; or {"line",
    "uncoverable"}, the why a text on one line, at most 2,000 characters, not blank (_blank)."""
    if not isinstance(e, dict) or "line" not in e or not _line_number(e["line"]):
        return False
    if set(e) == {"line", "steps"}:
        return isinstance(e["steps"], list) and len(e["steps"]) >= 1 and all(_line_number(k) for k in e["steps"])
    return (set(e) == {"line", "uncoverable"} and _one_line(e["uncoverable"], ANSWER_TEXT_CAP, False)
            and not _blank(e["uncoverable"]))


def _covers_spec(path):
    """walk-check --record's --covers: {"steps": [<a step walk-new writes>...], at most 200, "coverage": [<entry>...]},
    the held composer return's steps and coverage; NotRun(WHY_COVERS) otherwise."""
    spec = _read_json(path, STEPS_FILE_CAP, WHY_COVERS)
    if not (isinstance(spec, dict) and set(spec) == {"steps", "coverage"} and isinstance(spec["steps"], list)
            and len(spec["steps"]) <= STEPS_CAP and all(_step_class(s) for s in spec["steps"])
            and isinstance(spec["coverage"], list) and all(_cover_entry(e) for e in spec["coverage"])):
        raise NotRun(WHY_COVERS)
    return spec


# ---- the walk verbs ----

def _flow_map(obj):
    """A one-line flow mapping of double-quoted values."""
    return "{ " + ", ".join("%s: %s" % (k, _dq(v)) for k, v in obj.items()) + " }" if obj else "{}"


def _result_line(col, answer, eol):
    """A step's result as walk-record writes one, at `col`: `result: { outcome: <o> }`, with `, observed: "<e>"` --
    then `, renamed: "<e>"` where the answer holds one -- or `, note: "<e>"` -- then `, gone: true` where it holds
    one -- before its }. An attestation entry's, walk-record --attestation's: `result: { outcome: <o>, <key>: "<e>" }`,
    its key basis, observed or note."""
    extra = "".join(", %s: %s" % (k, _dq(answer[k])) for k in ("basis", "observed", "note", "renamed") if k in answer)
    extra += ", gone: true" if answer.get("gone") is True else ""
    return " " * col + "result: { outcome: " + answer["outcome"] + extra + " }" + eol


def _step_lines(n, step, dash, col, eol, answer=None):
    """A step's lines, its dash at `dash` and its keys at `col`: `- n: <n>`, then action plain, target double-quoted
    or a flow mapping, and expect a flow mapping. With an `answer` -- a record's step -- its result follows, and a
    blocked step is the digest form: action, its _digest as its target, no expect."""
    pad, target = " " * col, step["target"]
    opener = " " * dash + "-" + " " * (col - dash - 1) + "n: %d" % n + eol
    action = pad + "action: " + step["action"] + eol
    if answer is None:
        return [opener, action,
                pad + "target: " + (_dq(target) if isinstance(target, str) else _flow_map(target)) + eol,
                pad + "expect: " + _flow_map(step["expect"]) + eol]
    if answer["outcome"] == "blocked":
        lines = [opener, action, pad + "target: " + _dq(_digest(step["action"], target)) + eol]
    else:
        lines = _step_lines(n, step, dash, col, eol)
    return lines + [_result_line(col, answer, eol)]


def _att_lines(n, entry, dash, col, eol):
    """An attestation entry's lines as walk-new and walk-attest write one, its dash at `dash` and its keys at `col`:
    `- n: <n>`, then claim as walk-record writes a text, line and class plain, and why as walk-record writes a text --
    no result."""
    pad = " " * col
    return [" " * dash + "-" + " " * (col - dash - 1) + "n: %d" % n + eol, pad + "claim: " + _dq(entry["claim"]) + eol,
            pad + "line: %d" % entry["line"] + eol, pad + "class: " + entry["class"] + eol,
            pad + "why: " + _dq(entry["why"]) + eol]


def _attested(got, entries, numbers):
    """Whether the attestation entries `got`, read back from a walkthrough's lines, are `entries` as _att_lines writes
    them, numbered `numbers`: keys n, claim, line, class and why alone, claim and why decoded to the ones asked, line
    and class plain, no result."""
    if [a.n for a in got] != list(numbers):
        return False
    for a, e in zip(got, entries):
        if set(a.keys) != set(ATT_KEYS[:-1]) or a.result is not None or any(
                (a.keys[k].value.kind, a.keys[k].value.text) != ("plain", str(e[k])) for k in ("line", "class")):
            return False
        if any(a.keys[k].value.kind != "dquote" or _dq_text(a.keys[k].value.text) != e[k] for k in ("claim", "why")):
            return False
    return True


def _answered(w, n, step, answer):
    """Whether the record `w`'s step n holds `step` and `answer` as --record writes them, read back from its lines:
    the outcome, its observed text or note decoded to the answer's, and a blocked step's target its digest, with no
    expect, where every other step holds one."""
    s = next((x for x in w.steps if x.n == n), None)
    if s is None or s.result is None or s.result.outcome != answer["outcome"]:
        return False
    for key in ("observed", "note"):
        value = getattr(s.result, key)
        if (value is None) != (key not in answer):
            return False
        if value is not None and (value.kind != "dquote" or _dq_text(value.text) != answer[key]):
            return False
    if answer["outcome"] != "blocked":
        return "expect" in s.keys
    target = s.keys.get("target")
    return ("expect" not in s.keys and target is not None and target.value.kind == "dquote"
            and _dq_text(target.value.text) == _digest(step["action"], step["target"]))


def _lines_of(texts):
    """The file as lines, each holding its line ending -- \\n, or \\r\\n -- but the last, which may hold none."""
    return [t + "\n" for t in texts[:-1]] + ([texts[-1]] if texts[-1] else [])


def _eol(lines):
    """The file's line ending: its first line's that has one, \\n where none has."""
    for line in lines:
        if line.endswith("\n"):
            return "\r\n" if line.endswith("\r\n") else "\n"
    return "\n"


def _splice(lines, edits, eol):
    """(the new lines, the old lines' indexes it removed, the new lines' indexes it wrote) for `edits`, each (start,
    stop, new lines) replacing the old lines [start, stop), sorted and apart. A kept last line with no line ending
    that a line is written after gains `eol`, and counts as removed and written."""
    gone = set(k for start, stop, _ in edits for k in range(start, stop))
    if lines and not lines[-1].endswith("\n") and len(lines) - 1 not in gone and any(
            start == len(lines) and new for start, _, new in edits):
        edits = sorted(edits + [(len(lines) - 1, len(lines), [lines[-1] + eol])])
        gone.add(len(lines) - 1)
    out, added, at = [], set(), 0
    for start, stop, new in sorted(edits, key=lambda e: (e[0], e[1])):
        assert at <= start <= stop
        out.extend(lines[at:start])
        added.update(range(len(out), len(out) + len(new)))
        out.extend(new)
        at = stop
    out.extend(lines[at:])
    return out, gone, added


def _kept(old, new, gone, added):
    """Whether every old line the edit does not remove stands in the new lines, byte for byte and in order, and no
    new line stands but those it wrote: checked on the lines themselves, apart from how the edit built them."""
    return [old[k] for k in range(len(old)) if k not in gone] == [new[k] for k in range(len(new)) if k not in added]


def _walk_load(top, wid, place=WALK_PLACE):
    """(bytes, mode, _Walk) of the walkthrough, or the record; (bytes, mode, Out) where it is out of its shape."""
    data, mode = _walk_read(top, wid, place)
    try:
        return data, mode, place.read(data)
    except Out as o:
        return data, mode, o


def _bare_tops(w):
    """The lines, in file order, of the top-level keys of `w` that stand directly under no IGNORE_LINE."""
    return sorted(item.line for item in w.top.values() if not _under_ignore(w.texts, item.line))


def _protected(lines, w):
    """`lines`, a walkthrough's or a record's, read as `w`, with an IGNORE_LINE written above each of _bare_tops."""
    eol = _eol(lines)
    return _splice(lines, [(n - 1, n - 1, [IGNORE_LINE + eol]) for n in _bare_tops(w)], eol)


def _walk_write(top, wid, data, mode, lines, edits, check, place=WALK_PLACE, before=None, protect=False):
    """Write the walkthrough's edit, or the record's: the new lines, checked before anything is written -- every line
    the edit does not write kept, and `check(new _Walk)` true -- then `before(new data)`, where given, then written by
    _walk_replace. With `protect`, a verb that writes a walkthrough's steps, stamp or claims also writes the comment
    that keeps Prettier off each top-level key lacking it, whose lines count as the edit's. (new data, new _Walk), or
    the refusal (exit 3) as (code, object)."""
    new, gone, added = _splice(lines, edits, _eol(lines))
    kept = _kept(lines, new, gone, added)
    try:
        if protect:
            edited = new
            new, gone, added = _protected(edited, place.read("".join(edited).encode("utf-8")))
            kept = kept and _kept(edited, new, gone, added)
        new_data = _mark(data) + "".join(new).encode("utf-8")
        if len(new_data) > WALK_CAP:
            return _refuse("too-large")
        after = place.read(new_data)
    except Out as o:
        if o.reason == "too-large":  # the edit alone, before the comments
            return _refuse("too-large")
        raise NotRun(WHY_INTERNAL)
    if not kept or not check(after):
        raise NotRun(WHY_INTERNAL)
    if before is not None:  # walk-retarget's and walk-remove's blob: a git that does not answer leaves nothing written
        before(new_data)
    return _walk_replace(top, wid, new_data, mode, data, place) or (new_data, after)


def _walk_replace(top, wid, new_data, mode, data, place):
    """Write `new_data` over the walkthrough, or the record, that held `data`, by _write_walk, and read it back: None
    once it holds it -- where it held it already, nothing is written -- or the refusal (exit 3) as (code, object)."""
    if new_data == data:
        return None
    try:
        _write_walk(top, wid, new_data, mode, data, place)
    except _Changed:
        return _refuse("changed-while-reading")
    except OSError:
        raise NotRun(place.why_write)
    try:
        landed = _walk_read(top, wid, place)[0]
        place.read(landed)
    except Exception:
        raise NotRun(place.why_raced)
    if landed != new_data:
        raise NotRun(place.why_raced)
    return None


def _attest_report(w):
    """walk-check's four keys of the attestation entries, after R27's four, a walkthrough's alone: their numbers in
    file order, each by its result's outcome -- none, no result: -- each attested one whose basis reads as no text,
    by _no_text's rule, as differs_no_observed reads an observed text, and each differs one whose observed does."""
    outcomes = {o: [] for o in ATT_OUTCOMES + ("none",)}
    no_basis, no_observed = [], []
    for a in w.attestations:
        r = a.result
        outcomes["none" if r is None else r.outcome].append(a.n)
        if r is not None and r.outcome == "attested" and _no_text(r.basis):
            no_basis.append(a.n)
        if r is not None and r.outcome == "differs" and _no_text(r.observed):
            no_observed.append(a.n)
    return {"attestations": [a.n for a in w.attestations], "attestation_outcomes": outcomes,
            "attested_no_basis": no_basis, "attestation_differs_no_observed": no_observed}


def _claims_write(path, w):
    """walk-check --claims: {"attestations": [{"n", "claim", "line"}...]} written to the new file `path`, one JSON
    object in ASCII, in entry order, each claim as YAML reads it -- null where it names no text, empty or a plain null
    word (_names_text), or a double-quoted one holding an escape YAML does not define -- and each line a JSON integer,
    the plain step number the shape holds it to, created by _create_at, mode 0600, relative to its parent's
    descriptor, opened without following a link: NotRun(WHY_CLAIMS) where any entry has its name at the create,
    NotRun(WHY_CLAIMS_WRITE) where the create or a write after it fails."""
    claims = []
    for a in w.attestations:
        v = a.keys["claim"].value
        claims.append({"n": a.n, "claim": _yaml_text(v.kind, v.text) if _names_text(v) else None,
                       "line": int(a.keys["line"].value.text)})
    body = (json.dumps({"attestations": claims}, indent=2, ensure_ascii=True) + "\n").encode("ascii")
    dfd, base = _open_parent(path, WHY_CLAIMS)
    try:
        _create_at(dfd, base, body, 0o600, WHY_CLAIMS_WRITE)
    except FileExistsError:
        raise NotRun(WHY_CLAIMS)
    finally:
        os.close(dfd)


def cmd_walk_check(top, wid, record=False, roles_path=None, covers_path=None, claims_path=None):
    if record:
        return _record_check(top, wid, roles_path, covers_path)
    data, _, w = _walk_load(top, wid)
    if isinstance(w, Out):  # --claims: no file written
        return 0, {"shape": "out", "line": w.line, "reason": w.reason,
                   "mendable": _mended(data, WALK_PLACE) is not None}
    # R27's four keys after today's, then the attestations' four: a walkthrough's alone
    report = dict(_walk_report(w), **_step_moves(w), **_attest_report(w))
    if claims_path is not None:
        _claims_write(claims_path, w)
    return 0, report


def _record_values(target, expect):
    """A step's string values the covers test compares: its target's -- the string, or each value of the mapping --
    and its expect's, `kind` aside."""
    return ([target] if isinstance(target, str) else list(target.values())) + [
        v for k, v in expect.items() if k != "kind"]


def _covers(w, spec):
    """--covers' answer for the record `w`, in its form: the 1-based coverage entries that fail -- whose line is no
    differs step's result: line, or one of whose steps holds a value, `kind` aside, that stands in none of that
    differs step's own target values, expect values (`kind` aside) or decoded observed text, each compared whole as
    its own string -- and each differs step whose result: line no entry names. NotRun(WHY_COVERS_COST) where the
    pairs it compares would pass COVERS_WORK_CAP: each pair counts its recorded step's joined text times the composed
    step's values, before it is compared."""
    differs = {s.result.line: s for s in w.steps if s.result.outcome == "differs"}
    joined, memo, failing, work = {}, {}, [], 0
    for j, entry in enumerate(spec["coverage"], 1):
        s = differs.get(entry["line"])
        ok = s is not None
        for k in entry.get("steps", ()) if ok else ():
            if k > len(spec["steps"]):
                ok = False
                break
            if s.n not in joined:  # each value is one line, so \n joins them without a value standing across two
                target = s.keys["target"].value
                own = ({key: _dq_text(v.text) for key, v in _flow_pairs(target.text)} if target.kind == "flow"
                       else _dq_text(target.text))
                expect = {key: _dq_text(v.text) for key, v in _flow_pairs(s.keys["expect"].value.text)}
                joined[s.n] = "\n".join(_record_values(own, expect) + [_dq_text(s.result.observed.text)])
            if (k, s.n) not in memo:
                step = spec["steps"][k - 1]
                values = _record_values(step["target"], step["expect"])
                work += len(joined[s.n]) * len(values)
                if work > COVERS_WORK_CAP:
                    raise NotRun(WHY_COVERS_COST)
                memo[(k, s.n)] = all(v in joined[s.n] for v in values)
            if not memo[(k, s.n)]:
                ok = False
                break
        if not ok:
            failing.append(j)
    named = {entry["line"] for entry in spec["coverage"]}
    without = [s.n for s in differs.values() if s.result.line not in named]
    return {"state": "ok" if not failing and not without else "fail", "entries": failing,
            "differs_without_entry": without}


def _record_check(top, wid, roles_path, covers_path):
    """walk-check --record: the record's shape, as walk-check prints a walkthrough's; then, in shape, its form, and,
    where that is written, role_in_roles and covers as asked."""
    data, _, w = _walk_load(top, wid, RECORD_PLACE)
    roles = None if roles_path is None else _roles_spec(roles_path)
    covers = None if covers_path is None else _covers_spec(covers_path)
    if isinstance(w, Out):
        return 0, {"shape": "out", "line": w.line, "reason": w.reason,
                   "mendable": _mended(data, RECORD_PLACE) is not None}
    report, form = _walk_report(w), _record_form(w)
    report["form"] = ({"state": "written", "line": None, "reason": None} if form is None
                      else {"state": "out", "line": form[0], "reason": form[1]})
    if form is not None:
        report["mendable"] = _mended(data, RECORD_PLACE) is not None
        return 0, report
    if roles is not None:  # the role whole, as text, never printed
        report["role_in_roles"] = _dq_text(w.wt["role"].value.text) in roles
    if covers is not None:
        report["covers"] = _covers(w, covers)
    return 0, report


def cmd_walk_stamp(top, wid, page, blob, at):
    data, mode, w = _walk_load(top, wid)
    if isinstance(w, Out):
        return _refuse("shape", w.line, w.reason)
    lines = _lines_of(w.texts)
    eol = _eol(lines)
    edits = [(s.result.line - 1, s.result.last, []) for s in w.steps + w.attestations if s.result is not None]
    if "stamp" in w.top:  # with the comment above it, which would else stand twice over the next key
        old = w.top["stamp"]
        edits.append((old.line - 1 - _under_ignore(w.texts, old.line), old.last, []))
    at_k = w.top["walkthrough"].last
    edits.append((at_k, at_k, ["stamp:" + eol, "  page: " + page + eol, "  blob: " + blob + eol,
                               "  at: \"" + at + "\"" + eol]))
    edits.sort(key=lambda e: (e[0], e[1]))
    cleared = [s.n for s in w.steps if s.result is not None]
    cleared_att = [a.n for a in w.attestations if a.result is not None]

    def check(after):
        return (_stamp_state(after) == {"state": "ok", "page": page, "blob": blob, "reason": None}
                and [s.n for s in after.steps] == [s.n for s in w.steps]
                and [a.n for a in after.attestations] == [a.n for a in w.attestations]
                and all(s.result is None for s in after.steps + after.attestations))
    got = _walk_write(top, wid, data, mode, lines, edits, check, protect=True)
    if isinstance(got[0], int):
        return got
    return 0, {"stamp_line": got[1].top["stamp"].line, "cleared": cleared, "cleared_attestations": cleared_att}


def cmd_walk_record(top, wid, n, answer_path, attestation=False):
    data, mode, w = _walk_load(top, wid)
    answer = _answer(answer_path, attestation=attestation)
    if isinstance(w, Out):
        return _refuse("shape", w.line, w.reason)
    if attestation:
        return _attest_record(top, wid, data, mode, w, n, answer)
    step = next((s for s in w.steps if s.n == n), None)
    if step is None:
        return _refuse("step-absent")
    if ("renamed" in answer or "gone" in answer) and n not in _step_moves(w)["retargetable"]:
        return _refuse("result")  # R27: asked, and written, of a step naming a control or a route alone
    lines = _lines_of(w.texts)
    outcome = answer["outcome"]
    line = _result_line(step.col, answer, _eol(lines))
    if step.result is not None:
        edit = (step.result.line - 1, step.result.last, [line])
    else:
        edit = (step.last, step.last, [line])

    def recorded(after):
        """The step's result as the answer gave it, its text decoded from what was written."""
        s = next((x for x in after.steps if x.n == n), None)
        if s is None or s.result is None or s.result.outcome != outcome:
            return False
        for key in ("observed", "note", "renamed"):
            value = getattr(s.result, key)
            if (value is None) != (key not in answer):
                return False
            if value is not None and (value.kind != "dquote" or _dq_text(value.text) != answer[key]):
                return False
        if (s.result.gone is not None) != ("gone" in answer):
            return False
        return [x.n for x in after.steps] == [x.n for x in w.steps]
    got = _walk_write(top, wid, data, mode, lines, [edit], recorded)
    if isinstance(got[0], int):
        return got
    if not recorded(got[1]):  # the read-back, decoded
        raise NotRun(WHY_WALK_RACED)
    return 0, {"n": n, "line": next(x for x in got[1].steps if x.n == n).result.line}


def _attest_record(top, wid, data, mode, w, n, answer):
    """walk-record --attestation <n>: the entry n's answer written as _result_line writes it, at the entry's key
    indent, in place of its result and the lines under it, or else after its last line that is neither blank nor a
    comment; refused, exit 3 attestation, where no entry holds n. Then read back, decoded."""
    entry = next((a for a in w.attestations if a.n == n), None)
    if entry is None:
        return _refuse("attestation")
    lines = _lines_of(w.texts)
    line = _result_line(entry.col, answer, _eol(lines))
    if entry.result is not None:
        edit = (entry.result.line - 1, entry.result.last, [line])
    else:
        edit = (entry.last, entry.last, [line])

    def recorded(after):
        """The entry's result as the answer gave it, its text decoded from what was written."""
        a = next((x for x in after.attestations if x.n == n), None)
        if a is None or a.result is None or a.result.outcome != answer["outcome"]:
            return False
        for key in ATT_RESULT_KEYS[1:]:
            value = getattr(a.result, key)
            if (value is None) != (key not in answer):
                return False
            if value is not None and (value.kind != "dquote" or _dq_text(value.text) != answer[key]):
                return False
        return ([x.n for x in after.attestations] == [x.n for x in w.attestations]
                and [x.n for x in after.steps] == [x.n for x in w.steps])
    got = _walk_write(top, wid, data, mode, lines, [edit], recorded)
    if isinstance(got[0], int):
        return got
    if not recorded(got[1]):  # the read-back, decoded
        raise NotRun(WHY_WALK_RACED)
    return 0, {"n": n, "line": next(x for x in got[1].attestations if x.n == n).result.line}


def _unit_refused(w, unit):
    """record-form, line null and reason unit -- a word no shape or form reason is -- where the record `w`'s unit is
    not `unit`; None where it is. A record's unit is the unit's id, the id that names it; its own id is compared with
    no name, the form holding it to its class alone."""
    return None if w.wt["unit"].value.text == unit else _refuse("record-form", None, "unit")


def _record_in_form(top, wid, unit):
    """The record <id> read as walk-check --record reads it, held to its form and its unit to `unit`: (None, its
    _Walk, the values _record_form read from it), or the refusal (exit 3) as (code, object, None) -- record-absent,
    nothing at the record's path by lstat; record-form, the record out of its shape (walk-check's line and reason) or
    its form (walk-check --record's), or holding another unit (_unit_refused) -- in that order. Anything else standing
    at the path is refused, exit 2, by the reader."""
    if _nothing_at(top, wid, RECORD_PLACE):
        return _refuse("record-absent") + (None,)
    _, _, w = _walk_load(top, wid, RECORD_PLACE)  # anything else standing there is refused, exit 2, by the reader
    if isinstance(w, Out):
        return _refuse("record-form", w.line, w.reason) + (None,)
    values = {}
    form = _record_form(w, values)
    if form is not None:
        return _refuse("record-form", form[0], form[1]) + (None,)
    other = _unit_refused(w, unit)
    if other is not None:
        return other + (None,)
    return None, w, values


def _taken_steps(steps, values):
    """`steps` with each {"record_step": <n>} replaced by the record's step n, from its form's `values` -- its
    action, target and expect, n a confirmed step: (None, the steps), or the refusal (exit 3) record-step, as (code,
    object), where one names no recorded step or one whose outcome is not confirmed."""
    taken = []
    for s in steps:
        if "record_step" in s:
            outcome, s = values["steps"].get(s["record_step"], (None, None))
            if outcome != "confirmed":  # no recorded step, or one differs or blocked
                return _refuse("record-step")
        taken.append(s)
    return None, taken


def _from_record(top, wid, spec):
    """walk-new's --from, `spec`, with each record_step and from_record taken from the record <id>: (None, the spec
    resolved), or the refusal (exit 3) as (code, object) -- record-absent, nothing at the record's path; record-form,
    the record out of its shape (walk-check's line and reason) or its form (walk-check --record's), or holding a unit
    not --from's (line null, reason unit, a word no shape or form reason is); record-step, a record_step naming no
    recorded step, or one whose outcome is not confirmed -- in that order. Each value is the form's own read of the
    record's lines, decoded, never a line copied: from_record's role, environment and preconditions, and a
    record_step's action, target and expect, its result dropped; and each is held to walk-new's class, as though it
    had come in --from, before walk-new's own writer writes it."""
    code, w, values = _record_in_form(top, wid, spec["unit"])  # another unit's record: record-form, unit
    if code is not None:
        return code, w
    code, steps = _taken_steps(spec["steps"], values)
    if code is not None:
        return code, steps
    head = values if spec.get("from_record") else spec
    resolved = {"unit": spec["unit"], "role": head["role"], "environment": head["environment"],
                "preconditions": head["preconditions"], "steps": steps}
    for key in ("captures", "attestations"):
        if key in spec:
            resolved[key] = spec[key]
    if not (_head_class(resolved) and all(_step_class(s) for s in steps)):  # the form's class is walk-new's
        raise NotRun(WHY_INTERNAL)
    return None, resolved


def _capture_line(c):
    """A capture as walk-new writes one: `  - { slot: "<slot>", after_step: <n>, shows: "<shows>", image: "<image>" }`,
    each text as walk-record writes one and after_step plain digits."""
    return "  - { slot: %s, after_step: %d, shows: %s, image: %s }\n" % (
        _dq(c["slot"]), c["after_step"], _dq(c["shows"]), _dq(c["image"]))


def _captured(w, captures):
    """Whether the walkthrough `w` holds exactly `captures`, read back from its lines: each capture's keys
    CAPTURE_KEYS, its slot, shows and image decoded to the ones asked, its after_step their number; and walk-check
    counting no slot and no image outside its class."""
    if len(w.captures) != len(captures):
        return False
    for got, want in zip(w.captures, captures):
        if set(got) != set(CAPTURE_KEYS) or got["after_step"].kind != "plain" or (
                got["after_step"].text != str(want["after_step"])):
            return False
        if any(got[k].kind != "dquote" or _dq_text(got[k].text) != want[k] for k in ("slot", "shows", "image")):
            return False
    report = _walk_report(w)
    return report["slots_outside_class"] == 0 and report.get("images_outside_class", 0) == 0


def cmd_walk_new(top, wid, from_path, record=False, answer_path=None):
    place = RECORD_PLACE if record else WALK_PLACE
    dfd = _open_dir(top)
    try:
        _walk_probe(dfd, place)
    finally:
        os.close(dfd)
    spec = _steps_spec(from_path, True, not record)  # captures, record_step and from_record: not under --record
    answer = _record_answer(spec, answer_path) if record else None
    if record and spec["unit"] != wid:  # a record's unit is the id that names it: none written otherwise
        raise NotRun(WHY_RECORD_UNIT)
    if "from_record" in spec or any("record_step" in s for s in spec["steps"]):  # --from's class held first
        code, got = _from_record(top, wid, spec)
        if code is not None:
            return code, got
        spec = got
    captures, attestations = spec.get("captures", []), spec.get("attestations", [])
    lines = ["walkthrough:\n", "  id: %s\n" % wid, "  unit: %s\n" % spec["unit"],
             "  role: %s\n" % _dq(spec["role"]), "  environment: %s\n" % _dq(spec["environment"])]
    if spec["preconditions"]:
        lines += ["preconditions:\n"] + ["  - %s\n" % _dq(p) for p in spec["preconditions"]]
    else:
        lines.append("preconditions: []\n")
    lines.append("steps:\n" if spec["steps"] else "steps: []\n")  # no step: a walkthrough of no step
    for k, step in enumerate(spec["steps"], 1):
        lines += _step_lines(k, step, 2, 4, "\n", answer)
    if captures:  # after the last step, under one captures:, in --from's order; [] writes none
        lines += ["captures:\n"] + [_capture_line(c) for c in captures]
    if attestations:  # the last key, under one attestations:, numbered from 1 in --from's order; [] writes none
        lines += ["attestations:\n"] + [ln for k, e in enumerate(attestations, 1)
                                        for ln in _att_lines(k, e, 2, 4, "\n")]
    # Each top-level key, the lines at column 0, under the comment that keeps Prettier off it.
    data = "".join(ln if ln[0] == " " else IGNORE_LINE + "\n" + ln for ln in lines).encode("utf-8")
    numbers = list(range(1, len(spec["steps"]) + 1))
    if len(data) > WALK_CAP:
        return _refuse("too-large")
    try:
        w = place.read(data)
    except Out:
        raise NotRun(WHY_INTERNAL)
    if ([s.n for s in w.steps] != numbers or w.wt["id"].value.text != wid
            or w.wt["unit"].value.text != spec["unit"] or not _captured(w, captures) or "stamp" in w.top
            or not _attested(w.attestations, attestations, range(1, len(attestations) + 1))
            or (answer is None and any(s.result is not None for s in w.steps))):
        raise NotRun(WHY_INTERNAL)
    if record and (_record_form(w) is not None or not _answered(w, 1, spec["steps"][0], answer)):
        raise NotRun(WHY_INTERNAL)
    if not _create_walk(top, wid, data, place):
        return _refuse("exists")
    try:
        landed = _walk_read(top, wid, place)[0]
    except Exception:
        raise NotRun(place.why_raced)
    if landed != data:
        raise NotRun(place.why_raced)
    return 0, {"created": True, "steps": numbers}


def cmd_walk_append(top, wid, from_path, record=False, answer_path=None, after=None):
    place = RECORD_PLACE if record else WALK_PLACE
    data, mode, w = _walk_load(top, wid, place)
    spec = _steps_spec(from_path, False)
    answer = _record_answer(spec, answer_path) if record else None
    if isinstance(w, Out):
        return _refuse("shape", w.line, w.reason)
    if record:
        form = _record_form(w)
        if form is not None:  # a record out of its form is refused, never appended to
            return _refuse("record-form", form[0], form[1])
        other = _unit_refused(w, wid)  # another unit's record: its answers are never dropped or added to
        if other is not None:
            return other
    kept = w.steps
    if after is not None:  # --record's alone: the steps after recorded step <after> are dropped
        at = next((k for k, s in enumerate(w.steps) if s.n == after), None)
        if at is None:
            return _refuse("step-absent")
        kept = w.steps[:at + 1]
    elif not w.steps and not (w.attestations and "steps" in w.top):  # a walkthrough of no step takes steps
        return _refuse("no-steps")
    add, dropped = spec["steps"], [s.n for s in w.steps[len(kept):]]
    # After the last kept step, at its indents; onto a walkthrough of no step, numbered from 1 in walk-new's form.
    first, dash, col = (kept[-1].n + 1, kept[-1].dash, kept[-1].col) if kept else (1, 2, 4)
    numbers = list(range(first, first + len(add)))
    if len(kept) + len(add) > STEPS_CAP or not STEP_N_RE.fullmatch(str(numbers[-1])):
        return _refuse("too-many-steps")
    lines = _lines_of(w.texts)
    eol = _eol(lines)
    new = [line for k, step in zip(numbers, add) for line in _step_lines(k, step, dash, col, eol, answer)]
    item = w.top["steps"]
    at_k = item.last
    if not kept and item.value.kind == "flow":  # steps: [] -- the line becomes steps:, the steps under it
        edit = (item.line - 1, item.line, [_emptied(w, item, eol)] + new)
    else:  # in form, the dropped steps run from the last kept one's end to the steps block's end
        edit = (kept[-1].last if dropped else at_k, at_k, new)

    def check(after_w):
        return ([s.n for s in after_w.steps] == [s.n for s in kept] + numbers
                and [a.n for a in after_w.attestations] == [a.n for a in w.attestations] and (answer is None or (
                    _record_form(after_w) is None and _answered(after_w, numbers[0], add[0], answer))))
    got = _walk_write(top, wid, data, mode, lines, [edit], check, place, protect=True)
    if isinstance(got[0], int):
        return got
    if answer is not None and not check(got[1]):  # the read-back, decoded
        raise NotRun(place.why_raced)
    return 0, {"appended": numbers} if after is None else {"appended": numbers, "dropped": dropped}


def _emptied(w, item, eol):
    """The line a top-level key whose value is [] becomes, a block to be written under it: the key and its colon, then,
    where the line holds a comment after the [], a space and that comment as it stands, and the file's line ending."""
    text = w.texts[item.line - 1]
    text = text[:-1] if text.endswith("\r") else text
    comment = text[item.value.end:].lstrip(" ")
    return item.key + ":" + (" " + comment if comment else "") + eol


def _attest_spec(path):
    """walk-attest's --from: {"attestations": [<entry>...]}, 1 to STEPS_CAP entries, each in _attestation_class;
    NotRun(WHY_STEPS_FILE) otherwise. A class outside ATTEST_CLASSES is walk-attest's refusal, class, after the
    walkthrough's shape."""
    spec = _read_json(path, STEPS_FILE_CAP, WHY_STEPS_FILE)
    if not (isinstance(spec, dict) and set(spec) == {"attestations"} and isinstance(spec["attestations"], list)
            and 1 <= len(spec["attestations"]) <= STEPS_CAP
            and all(_attestation_class(e) for e in spec["attestations"])):
        raise NotRun(WHY_STEPS_FILE)
    return spec["attestations"]


def _keep_spec(path):
    """walk-attest --prune's --keep: {"keep": [<n>...]}, each a JSON integer -- never a boolean -- in the step-number
    class, none twice, [] among them; NotRun(WHY_KEEP) otherwise."""
    spec = _read_json(path, STEPS_FILE_CAP, WHY_KEEP)
    keep = spec["keep"] if isinstance(spec, dict) and set(spec) == {"keep"} else None
    if not (isinstance(keep, list) and all(_line_number(k) for k in keep) and len(set(keep)) == len(keep)):
        raise NotRun(WHY_KEEP)
    return keep


def cmd_walk_attest(top, wid, from_path):
    data, mode, w = _walk_load(top, wid)
    entries = _attest_spec(from_path)
    if isinstance(w, Out):
        return _refuse("shape", w.line, w.reason)
    if any(e["class"] not in ATTEST_CLASSES for e in entries):
        return _refuse("class")
    last = w.attestations[-1] if w.attestations else None
    first = last.n + 1 if last is not None else 1  # never renumbered: after the last entry, whatever its number
    numbers = list(range(first, first + len(entries)))
    if not STEP_N_RE.fullmatch(str(numbers[-1])):
        return _refuse("too-many-steps")
    lines = _lines_of(w.texts)
    eol = _eol(lines)
    dash, col = (last.dash, last.col) if last is not None else (2, 4)
    new = [ln for k, e in zip(numbers, entries) for ln in _att_lines(k, e, dash, col, eol)]
    item = w.top.get("attestations")
    if item is None:  # the walkthrough's last key, after its last line
        edit = (len(lines), len(lines), ["attestations:" + eol] + new)
    elif last is None and item.value.kind == "flow":  # attestations: [] -- the line becomes attestations:
        edit = (item.line - 1, item.line, [_emptied(w, item, eol)] + new)
    else:  # after the last entry's last line that is neither blank nor a comment, or after attestations:
        edit = (item.last, item.last, new)

    def check(after):
        got = after.attestations
        return ([a.n for a in got[:len(w.attestations)]] == [a.n for a in w.attestations]
                and _attested(got[len(w.attestations):], entries, numbers)
                and [s.n for s in after.steps] == [s.n for s in w.steps])
    blob = {}
    got = _walk_write(top, wid, data, mode, lines, [edit], check,
                      before=lambda d: blob.update(oid=_hash_blob(top, d)), protect=True)
    if isinstance(got[0], int):
        return got
    return 0, {"appended": numbers, "blob": blob["oid"]}


def cmd_walk_prune(top, wid, keep_path):
    data, mode, w = _walk_load(top, wid)
    keep = _keep_spec(keep_path)
    if isinstance(w, Out):
        return _refuse("shape", w.line, w.reason)
    numbers = [a.n for a in w.attestations]
    if any(k not in numbers for k in keep):
        return _refuse("keep")
    pruned = [a for a in w.attestations if a.n not in keep]
    lines = _lines_of(w.texts)
    edits = [(a.first - 1, a.last, []) for a in pruned]  # each entry from its dash to its last line

    def check(after):
        return ([a.n for a in after.attestations] == [n for n in numbers if n in keep]
                and [s.n for s in after.steps] == [s.n for s in w.steps])
    blob = {}
    got = _walk_write(top, wid, data, mode, lines, edits, check,
                      before=lambda d: blob.update(oid=_hash_blob(top, d)))
    if isinstance(got[0], int):
        return got
    return 0, {"pruned": [a.n for a in pruned], "blob": blob["oid"]}


def _names_text(v):
    """Whether an expect value is one a retarget compares: a scalar on its line, plain or quoted, but no plain null
    word, which denotes no value and names no text (R-d). A plain number, boolean or date compares by its text."""
    return v.kind in ("plain", "squote", "dquote") and not (v.kind == "plain" and v.text in NULL_WORDS)


def _expect_values(o):
    """[(key, text, line, start, end)] of each value of step `o`'s expect a retarget compares: a scalar expect on its
    key's line, key None, or a mapping's values in _map_items' forms, kind aside, each a scalar _names_text admits --
    no plain null word (R-d) -- its text as YAML reads it, None where a double-quoted one holds an escape YAML does
    not define, and its token at [start, end) of its line; [] where it holds none, or has no expect, or one in none of
    these forms."""
    item = o.keys.get("expect")
    if item is None:
        return []
    v = item.value
    if v.kind in ("plain", "squote", "dquote"):  # a scalar expect is a value too (R-a)
        return [(None, _yaml_text(v.kind, v.text), item.line, v.start, v.end)] if _names_text(v) else []
    return [(k, _yaml_text(pv.kind, pv.text), line, a, b) for k, pv, line, a, b in _map_items(item) or ()
            if k != "kind" and _names_text(pv)]


def _expect_map(o):
    """[(key, text)] of step `o`'s expect, each value's text as YAML reads it and None for one _names_text leaves out,
    a scalar expect's key None; None where it is in none of _expect_values' forms."""
    item = o.keys.get("expect")
    if item is None:
        return None
    if item.value.kind in ("plain", "squote", "dquote"):
        v = item.value
        return [(None, _yaml_text(v.kind, v.text) if _names_text(v) else None)]
    items = _map_items(item)
    if items is None:
        return None
    return [(k, _yaml_text(v.kind, v.text) if _names_text(v) else None) for k, v, _, _, _ in items]


def cmd_walk_retarget(top, wid):
    data, mode, w = _walk_load(top, wid)
    if isinstance(w, Out):
        return _refuse("shape", w.line, w.reason)
    moves = _step_moves(w)  # R27: the one test, never re-derived here
    if not moves["renamed"] and not moves["renamed_no_name"]:
        return _refuse("renamed")
    if moves["renamed_no_name"]:  # one bad step refuses the call: nothing written for any
        code, obj = _refuse("name")
        obj["n"] = moves["renamed_no_name"][0]
        return code, obj
    listed = set(moves["renamed"])
    pairs = []  # (step, old, line, start, end, new), in file order
    for s in w.steps:
        if s.n in listed:
            old, at, a, b = _target_name(s)
            pairs.append((s, old, at, a, b, _new_name(s.result.renamed)))
    # Each old name, to the set of new names its steps take and to those steps. A step whose renamed is the name its
    # target holds already -- a second run among them -- changes nothing and lists nothing: a value is compared only
    # with an old name some step changes (moving), though such a step's name counts among that old name's new names.
    to, by = {}, {}
    for s, old, at, a, b, new in pairs:
        to.setdefault(old, set()).add(new)
        by.setdefault(old, []).append(s.n)
    moving = {old for s, old, at, a, b, new in pairs if old != new}
    still = {s.n for s, old, at, a, b, new in pairs if old == new}
    lines = _lines_of(w.texts)
    spans, per, ambiguous, want = {}, {}, [], {}
    for s, old, at, a, b, new in pairs:
        per[s.n] = {"n": s.n, "lines": set(), "expect_retargeted": [], "conflicts": []}
        if old != new:  # each step's target takes its own new name
            spans.setdefault(at, []).append((a, b, _dq(new)))
            per[s.n]["lines"].add(at)
    # Every value is compared with the old names as the walkthrough held them before this call -- one substitution,
    # all at once, so no value a retarget writes is read again by another: a chain or a swap takes each name once.
    for o in w.steps if moving else ():
        if o.result is None or o.result.outcome == "blocked":  # a blocked or unanswered step is left as it stands
            continue
        hits = [(k, t, line, x, y) for k, t, line, x, y in _expect_values(o) if t in moving]
        if not hits:
            continue
        if o.result.outcome == "confirmed":  # its walker saw the old name there: kept, and named for the person
            for k, t, line, x, y in hits:
                for n in by[t]:
                    if n not in still and o.n not in per[n]["conflicts"]:
                        per[n]["conflicts"].append(o.n)
            continue
        for k, t, line, x, y in hits:  # differs, a retargeted step itself among them: its walker saw the new name
            if len(to[t]) == 1:
                spans.setdefault(line, []).append((x, y, _dq(next(iter(to[t])))))
                for n in by[t]:
                    per[n]["lines"].add(line)
                    if o.n not in per[n]["expect_retargeted"]:
                        per[n]["expect_retargeted"].append(o.n)
            else:  # old names taking different new names: no one of them is the value's, so it stands
                ambiguous.append({"n": o.n, "field": k, "steps": list(by[t])})
        want[o.n] = [(k, next(iter(to[t])) if k != "kind" and t in moving and len(to[t]) == 1 else t)
                     for k, t in _expect_map(o)]
    edits = []
    for line in sorted(spans):
        text = lines[line - 1]
        for x, y, token in sorted(spans[line], reverse=True):  # from the right, so each span's offsets still hold
            text = text[:x] + token + text[y:]
        edits.append((line - 1, line, [text]))

    def check(after):
        if [x.n for x in after.steps] != [x.n for x in w.steps]:
            return False
        got = {x.n: x for x in after.steps}
        for s, old, at, a, b, new in pairs:
            name = _target_name(got[s.n])
            if name is None or name[0] != new:
                return False
        return all(_expect_map(got[n]) == want[n] for n in want)
    blob = {}
    got = _walk_write(top, wid, data, mode, lines, edits, check,
                      before=lambda d: blob.update(oid=_hash_blob(top, d)))
    if isinstance(got[0], int):
        return got
    return 0, {"retargets": [dict(per[s.n], lines=sorted(per[s.n]["lines"])) for s, *_ in pairs if s.n not in still],
               "ambiguous": ambiguous, "blob": blob["oid"]}


def _key_lines(lines, item, col, to, eol):
    """Step key `item`'s lines -- its own and the block under it, to its last line that is neither blank nor a
    comment -- each line indented at least `col`, the step's key indent, moved to stand at `to` in its place, and each
    ending in `eol`."""
    out = []
    for line in lines[item.line - 1:item.last]:
        body = line[:-2] if line.endswith("\r\n") else line[:-1] if line.endswith("\n") else line
        lead = len(body) - len(body.lstrip(" "))
        if body.strip(" ") and lead >= col:
            body = " " * (lead - col + to) + body[lead:]
        out.append(body + eol)
    return out


def cmd_walk_remove(top, wid, n):
    data, mode, w = _walk_load(top, wid)
    if isinstance(w, Out):
        return _refuse("shape", w.line, w.reason)
    step = next((s for s in w.steps if s.n == n), None)
    if step is None:
        return _refuse("step")
    moves = _step_moves(w)  # R27: the one test, never re-derived here
    held = next((e for e in moves["gone_kept"] if e["n"] == n), None)
    if n not in moves["gone"] or held is not None:
        code, obj = _refuse("kept")
        obj.update(why=held and held["why"], by=held and held["by"])
        return code, obj
    name = _target_name(step)[0]
    lines = _lines_of(w.texts)
    eol = _eol(lines)
    edits, expect_set = [(step.first - 1, step.last, [])], []
    own = step.keys.get("expect")
    if own is not None and ((own.value.kind == "empty" and own.child is None)
                            or (own.value.kind == "plain" and not _names_text(own.value))):
        own = None  # R-i: an expect that is empty or a plain null word denotes no value, so it is none
    for o in w.steps if own is not None else ():
        item = o.keys.get("expect")
        if o is step or item is None:
            continue
        got = _expect_texts(item)  # a plain null label gives no reach, naming no text (R-g)
        if got is not None and got[1] == name:  # a bare reach expectation naming the gone target
            edits.append((item.line - 1, item.last, _key_lines(lines, own, step.col, o.col, eol)))
            expect_set.append(o.n)
    edits.sort(key=lambda e: (e[0], e[1]))
    def body(texts, item, col):  # the key's lines that are neither blank nor a comment, at its step's key indent
        return [ln for ln in _key_lines(texts, item, col, 0, "\n") if ln.strip(" \n")[:1] not in ("", "#")]
    own_body = body(lines, own, step.col) if own is not None else None

    def check(after):
        if [x.n for x in after.steps] != [x.n for x in w.steps if x.n != n]:
            return False
        texts = _lines_of(after.texts)
        return all(body(texts, x.keys["expect"], x.col) == own_body for x in after.steps if x.n in expect_set)
    blob = {}
    got = _walk_write(top, wid, data, mode, lines, edits, check,
                      before=lambda d: blob.update(oid=_hash_blob(top, d)))
    if isinstance(got[0], int):
        return got
    return 0, {"removed": n, "expect_set": expect_set, "blob": blob["oid"]}


def _opens_key(more):
    """Whether a line inside a flow collection opens with a key: a scalar, quoted or plain, or none, and its `:`."""
    j = _quoted(more, 0) if more[0] in "'\"" else 0
    return j is not None and FLOW_KEY_RE.match(more, j) is not None


def _continued(text, col, nxt):
    """The item at text[col:] with `nxt`, the line below it, put back after it, where Prettier spread the item over the
    two; None where nxt is no part of it. Prettier ends a line inside a flow collection or a quote, puts a value on the
    line below its key, and folds a long plain value; and it writes a comma after a spread collection's last item."""
    more = nxt.strip(" ")
    deeper = len(nxt) - len(nxt.lstrip(" "))
    if not more or deeper <= col:
        return None
    text = text.rstrip(" ")
    seq = text[col:].startswith("- ")
    try:
        got = _seq(1, text, col) if seq else _mapping(1, text, col)
    except Out as o:
        if o.reason == "unclosed-quote":  # YAML folds the line's end to one space; an escaped line end it does not
            return None if (len(text) - len(text.rstrip("\\"))) % 2 else text + " " + more
        if o.reason != "unclosed-flow":
            return None
        # Not every YAML reader takes a key spread over lines, a comma with no item before it, or a `-` alone that no
        # comma follows.
        if text[-1] not in "[{," and _opens_key(more) or more[0] == "," and text[-1] in "[{,":
            return None
        if more[0] in "}]" and text[-1] == ",":
            text = text[:-1].rstrip(" ")
            if text[-1] in "[{,":
                return None
        if text[-1] == "-" and text[-2] in " [{,":
            return None
        return text + ("" if text[-1] == "[" or more[0] == "]" else " ") + more
    if got is None:
        return None
    value = got[1] if len(got) == 2 else got[2]
    if value.kind not in ("empty", "plain") or value.end != len(text) or more[0] == "#" or (
            len(got) == 4 and deeper <= got[3]):
        return None
    try:  # an item of its own is no value
        if more == "-" or more.startswith("- ") or _mapping(1, more, 0) is not None:
            return None
    except Out:
        return None
    return text + " " + more


def _joined_lines(data):
    """The file's lines with each item Prettier spread over lines put back on one (_continued); None where it is not
    UTF-8, where the lines it reads again as items grow count more than MEND_WORK characters, so that a hostile file
    ends, or where more would be dropped than spaces, line ends and commas before a closing bracket."""
    try:
        lines = _lines_of(data[len(_mark(data)):].decode("utf-8").split("\n"))
    except UnicodeDecodeError:
        return None
    out, k, eol, work = [], 0, _eol(lines), 0
    while k < len(lines):
        first, k = k, k + 1
        text = lines[first].rstrip("\r\n")
        col = len(text) - len(text.lstrip(" "))
        while text[col:col + 1] not in ("", "#") and k < len(lines):
            work += len(text)
            if work > MEND_WORK:
                return None
            more = _continued(text, col, lines[k].rstrip("\r\n"))
            if more is None:
                break
            text, k = more, k + 1
        out.append(lines[first] if k == first + 1 else text + eol)

    def bare(ls):
        return re.sub(r",+(?=[}\]])", "", re.sub(r"\s+", "", "".join(ls)))
    return out if bare(out) == bare(lines) else None


def _words(texts):
    """What the lines of a walkthrough or a record in its shape hold, read apart from its form: each key and each value,
    in file order -- a string as YAML reads it, any other scalar as it stands, marked -- each comment but an
    IGNORE_LINE at column 0, and each bracket of a collection but a list's own round its items, which a block list has
    none of. Two layouts of the same values give one answer, and one that drops, cuts or moves a value gives another."""
    got = []

    def scalar(value):
        text = _text_of(value)
        got.append((value.kind, value.text) if text is None else text)

    def flow(text):
        i, open_list = 0, text[0] == "[" and text[1:-1].strip(" ") != ""
        while i < len(text):
            c = text[i]
            if c in " ,":
                i += 1
            elif c in "[]{}:":
                if not (open_list and i in (0, len(text) - 1)):
                    got.append(("", c))
                i += 1
            elif c in "'\"":
                j, i = i, _quoted(text, i)
                scalar(_Value("squote" if c == "'" else "dquote", j, i, text[j:i]))
            else:
                j = i
                while text[i] not in ",[]{}" and not (text[i] == ":" and text[i + 1] in " ,[]{}"):
                    i += 1
                scalar(_Value("plain", j, i, text[j:i].rstrip(" ")))
    for n, raw in enumerate(texts, 1):
        line = raw[:-1] if raw.endswith("\r") else raw
        rest = line.lstrip(" ")
        col = len(line) - len(rest)
        if not rest or line == IGNORE_LINE:
            continue
        if rest[0] == "#" or line == "---":
            got.append(("#", rest))
            continue
        item = _seq(n, line, col) if rest.startswith("- ") else ("map",) + _mapping(n, line, col)
        value = item[1]
        if item[0] == "map":
            got += [item[1], ("", ":")]
            value = item[2]
        if value.kind == "flow":
            flow(value.text)
        elif value.kind != "empty":
            scalar(value)
        if line[value.end:].strip(" "):
            got.append(("#", line[value.end:].strip(" ")))
    return got


def _mended(data, place):
    """The bytes walk-mend writes for `data`: a file out of its shape with each item Prettier spread put back on one
    line, a record out of its form with each line as the walk verbs write it for its values, and an IGNORE_LINE above
    each top-level key lacking one; None where that does not give a file in its shape, and a record in its form."""
    if len(data) > WALK_CAP:
        return None
    try:
        w, lines = place.read(data), None
    except Out:
        lines = _joined_lines(data)
        if lines is None:
            return None
    try:
        if lines is not None:
            w = place.read("".join(lines).encode("utf-8"))
        lines = _lines_of(w.texts)
        if place is RECORD_PLACE and _record_form(w) is not None:
            eol, written, held = _eol(lines), [], w.texts
            if _record_form(w, None, written) is not None:
                return None
            lines = [ln + eol for ln in written]
            w = place.read("".join(lines).encode("utf-8"))
            if _record_form(w) is not None or _words(w.texts) != _words(held):
                return None
        new = _mark(data) + "".join(_protected(lines, w)[0]).encode("utf-8")
        place.read(new)
    except Out:
        return None
    return new


def cmd_walk_mend(top, wid, record=False):
    place = RECORD_PLACE if record else WALK_PLACE
    data, mode, w = _walk_load(top, wid, place)
    new = _mended(data, place)
    if new is None and isinstance(w, Out):
        return _refuse("shape", w.line, w.reason)
    if new is None:
        form = _record_form(w) if record else None
        return _refuse("too-large") if form is None else _refuse("record-form", form[0], form[1])
    return _walk_replace(top, wid, new, mode, data, place) or (0, {"changed": new != data})


def cmd_walk_restore(top, wid, copy_path, blob, was):
    data, mode = _walk_read(top, wid)
    # A walkthrough above the cap holds no blob a walk verb printed, since none writes one: never hashed in part.
    if len(data) > WALK_CAP or _hash_blob(top, data) != blob:
        return _refuse("blob")
    try:  # the copy the caller took held a walkthrough a walk verb had read, so at most WALK_CAP bytes
        copy = _read_abs(copy_path, WALK_CAP, WHY_INTERNAL)
    except NotRun:  # no regular file, a link, unreadable or larger: not the copy that was taken
        return _refuse("copy")
    if _hash_blob(top, copy) != was:
        return _refuse("copy")
    if copy != data:  # both blobs held before anything is opened to write
        try:
            _write_walk(top, wid, copy, mode, data)
        except _Changed:  # read again before the rename, the walkthrough no longer held the bytes whose blob is --blob
            return _refuse("blob")
        except OSError:
            raise NotRun(WHY_WALK_WRITE)
        try:
            landed = _walk_read(top, wid)[0]
        except Exception:
            raise NotRun(WHY_WALK_RACED)
        if landed != copy:
            raise NotRun(WHY_WALK_RACED)
    return 0, {"restored": True, "blob": was}


# ---- align ----

def _align_steps(path, why, record_step=False):
    """One of align's lists: the JSON object the file names, at most STEPS_FILE_CAP bytes, read for its steps member
    alone -- every other key ignored, so walk-new's --from serves unchanged wherever it holds a step, as a capture's
    always does -- held as walk-new holds its steps: 1 to STEPS_CAP, each a full step or, where `record_step` (the left
    list's alone), a {"record_step": <n>}; NotRun(why) otherwise."""
    spec = _read_json(path, STEPS_FILE_CAP, why)
    if not isinstance(spec, dict) or not _steps_class(spec.get("steps"), record_step):
        raise NotRun(why)
    return spec["steps"]


def _alignment(left, right):
    """R6's one answer for two lists of steps, left and right, each step {action, target, expect}: a left step whose
    expect is None is a record's digest step. Two steps pair where their _norm_key bytes are equal; a digest step pairs
    with a right step whose action is its stated action -- a line of its own, which its digest does not hold -- and
    whose _digest is its target. The pairing has the length of a longest common subsequence, d[i][j] for the first i
    left steps and the first j right ones. Its pairs are chosen backwards from the last: at each place, of the pairs
    that can stand there in a longest pairing -- two steps that pair, both before the pair already chosen for the place
    after it, with room before them for a pair at every earlier place -- the one with the earliest right-hand index,
    then the latest left-hand index. No two of those candidates lie one after the other, or the pairing would be
    longer, so the second rule decides only between candidates sharing a right-hand index. Two paired steps' expects
    differ where the mappings of every key, kind included, each value _norm'd, are unequal; a digest pair is never
    compared. Indices are 1-based, and the object holds them and counts alone."""
    m, n = len(left), len(right)
    lkeys = [None if s["expect"] is None else _norm_key(s["action"], s["target"]) for s in left]
    rkeys = [_norm_key(s["action"], s["target"]) for s in right]
    rdigests = [_digest(s["action"], s["target"]) for s in right]

    def pairs_with(i, j):  # 0-based
        if lkeys[i] is None:  # a record's digest step
            return left[i]["action"] == right[j]["action"] and left[i]["target"] == rdigests[j]
        return lkeys[i] == rkeys[j]
    match = [[pairs_with(i, j) for j in range(n)] for i in range(m)]
    d = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            d[i][j] = d[i - 1][j - 1] + 1 if match[i - 1][j - 1] else max(d[i - 1][j], d[i][j - 1])
    # last[i][j]: the latest left index i' <= i that pairs with right index j, 0 where none does (both 1-based)
    last = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            last[i][j] = i if match[i - 1][j - 1] else last[i - 1][j]
    pairs, bi, bj = [], m + 1, n + 1
    for place in range(d[m][n], 0, -1):
        # The earliest right index whose latest pairing left index before bi leaves room for the places before it:
        # d grows with i, so where that latest left index leaves no room, no earlier one does.
        i, j = next((last[bi - 1][j], j) for j in range(1, bj)
                    if last[bi - 1][j] and d[last[bi - 1][j] - 1][j - 1] >= place - 1)
        pairs.append([i, j])
        bi, bj = i, j
    pairs.reverse()
    digest = [p for p in pairs if left[p[0] - 1]["expect"] is None]
    differ = [p for p in pairs if left[p[0] - 1]["expect"] is not None and (
        {k: _norm(v) for k, v in left[p[0] - 1]["expect"].items()}
        != {k: _norm(v) for k, v in right[p[1] - 1]["expect"].items()})]
    lp, rp = {p[0] for p in pairs}, {p[1] for p in pairs}
    return {"pairs": pairs, "expect_differs": differ, "digest_pairs": digest,
            "left_unpaired": [k for k in range(1, m + 1) if k not in lp],
            "right_unpaired": [k for k in range(1, n + 1) if k not in rp],
            "last_pair": pairs[-1] if pairs else None, "left": m, "right": n}


def cmd_align(top, right_path, left_path=None, wid=None, left_record=None):
    """align: --left's list, or the record --left-record names, against --right's, by _alignment. --left is held to
    its class, then --right; then, where --left holds a record_step, --id must be given and the record it names is
    read, or the record --left-record names, its unit held to that id: record-absent, record-form, then record-step,
    as walk-new reads one."""
    left = None if left_path is None else _align_steps(left_path, WHY_LEFT, True)
    right = _align_steps(right_path, WHY_RIGHT)
    if left_record is not None:
        code, got, values = _record_in_form(top, left_record, left_record)
        if code is not None:
            return code, got
        left = [step for _, step in values["steps"].values()]  # by its form, its step numbers run 1 to k in order
    elif any("record_step" in s for s in left):
        if wid is None:
            raise NotRun(WHY_LEFT_ID)
        code, got, values = _record_in_form(top, wid, wid)
        if code is not None:
            return code, got
        code, left = _taken_steps(left, values)
        if code is not None:
            return code, left
    return 0, _alignment(left, right)


def cmd_id_class(value):
    return 0, {"unit_id": _unit_id(value), "walkthrough": _walkthrough(value)}


# ---- what a merge would take away: in-the-way ----

def cmd_in_the_way(top, ref):
    """in-the-way's answer. The disk is asked first, so that git lists nothing where nothing stands in the way, however many
    files an ignore rule hides here. Paths are bytes, as git gives them."""
    _require_top(top)
    to, untold = _oid(_git(top, "rev-parse", "--verify", "--quiet", ref + "^{commit}")), []

    def asked(*args, data=None, no=()):
        """What git answers, NUL set apart; [] where it cannot, which untold then holds."""
        r = _git(top, *args, data=data)
        if r is None or r[0] != 0 and r[0] not in no:
            untold.append(args[0])
            return []
        return [p for p in r[1].split(b"\0") if p]
    puts, lost = {}, {}
    try:
        read = _read(top)
        puts = GR.brings(read, ref, timeout=_slice(8)) if to else untold.append("ref") or {}
        for path, mode in GR.brings(read, ref, merge=True, timeout=_slice(12)).items() if to else ():
            puts[path] = mode if puts.get(path, "160000") == "160000" else puts[path]  # of the two, the one that takes more
        index = GR.index_of(read, timeout=_slice(16))
        lost = GR.less_refused(read, GR.all_lost(read, puts, index, timeout=_slice(16)), index, plain=True, timeout=_slice(16))
        if to:
            lost = {**GR.put_back(read, ref, timeout=_slice(20)), **GR.staged_lost(read, ref, puts, timeout=_slice(20)), **lost}
        lost = {p: x for p, x in lost.items() if not any(p.startswith(y + "/") for y in lost)}
    except (GR.NotRun, OSError, subprocess.SubprocessError):
        untold.append("brings")
    root, kinds = os.fsencode(top), {}

    def kind(path):
        """What stands at `path`: "folder", "other", a link among them, or None."""
        if path not in kinds:
            try:
                kinds[path] = "folder" if stat.S_ISDIR(os.lstat(os.path.join(root, path)).st_mode) else "other"
            except OSError:
                kinds[path] = None
        return kinds[path]
    at, above, folders = [], [], []
    for path, mode in puts.items():
        path = os.fsencode(path)
        parts = path.split(b"/")
        first = next((p for p in (b"/".join(parts[:n]) for n in range(1, len(parts))) if kind(p) != "folder"), None)
        if first is not None:  # no folder leads there: what stands in its place goes for one
            above += [first] if kind(first) else []
        elif kind(path) == "other":
            at.append(path)
        elif kind(path) and not (mode == "160000" and os.path.lexists(os.path.join(root, path, b".git"))):
            folders.append(path)
    first = list(dict.fromkeys(at + above))
    hidden = {p[2:] for p in asked("check-ignore", "-z", "--stdin", data=b"".join(b"./" + p + b"\0" for p in first), no=(1,))} if first else set()
    # a disk that ignores case holds the folder under a name of its own, which a literal path does not find
    case = folders and _git(top, "config", "--type=bool", "--get", "core.ignorecase")
    magic, inside = b":(icase,literal)" if case and case[1].strip() == b"true" else b":(literal)", []
    for folder in folders:
        spec = magic + folder
        files = asked("ls-files", "--others", "--ignored", "--exclude-standard", "-z", "--", spec)
        if len(files) > 1 and not asked("ls-files", "-z", "--", spec) and not asked("ls-files", "--others", "--exclude-standard", "-z", "--", spec):
            files = [folder]
        inside += [p.rstrip(b"/") for p in files]
    way = [p for p in at if p in hidden] + sorted({p for p in above if p in hidden}.union(inside))
    way = [os.fsdecode(p) for p in way]
    # one path is named once: by the command that keeps it, or with the folder that is moved away whole
    way = [p for p in way if not any(p == x or p.startswith(x + "/") for x in lost)]
    taken = [GR.told(read, p, lost[p], ref) for p in sorted(lost, key=os.fsencode) if not any(p.startswith(x + "/") for x in way)]
    return 0, {"in_the_way": way, "taken": [{"why": why, "move": move} for why, move in taken], "untold": bool(untold)}


# ---- the navigation file: nav-test and nav-added ----

def _nav_rel(s):
    """--file's class, and --root's but for .: the relative-path class, at most EXPORT_NAME_CAP bytes, with no empty
    or . segment, so that a path names one file one way."""
    return _rel_path(s) and all(seg not in ("", ".") for seg in s.split("/"))


def _nav_under(path, root):
    """Whether `path` lies under the directory `root`, each in its class: every path lies under ."""
    return root == "." or path.startswith(root + "/")


def _nav_read(top, rel):
    """The bytes of the file `rel` names below <top>, read one segment at a time: each directory opened relative to
    its parent's descriptor without following a link, and the file a regular file by lstat, opened without following
    one and never waited on, at most NAV_FILE_CAP bytes. None where any of it fails -- a link at any segment, a
    segment absent or of another kind, a file above the cap -- so that the file read lies below <top>."""
    try:
        fd = os.open(top, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    except OSError:
        return None
    segs = rel.split("/")
    try:
        for seg in segs[:-1]:
            try:
                nfd = os.open(seg, _DIR_FLAGS, dir_fd=fd)
            except OSError:
                return None
            os.close(fd)
            fd = nfd
        try:
            data, _ = _read_file_at(fd, segs[-1], NAV_FILE_CAP, WHY_INTERNAL, WHY_INTERNAL)
        except NotRun:
            return None
    finally:
        os.close(fd)
    _IO["reads"] += 1
    return data if len(data) <= NAV_FILE_CAP else None


def _read_abs(path, cap, why):
    """The bytes of the file the absolute `path` names: a regular file by lstat, opened without following a link and
    never waited on, at most `cap` bytes; NotRun(why) otherwise. nav-added's --copy, release-page's --body, and
    walk-restore's --from."""
    head, base = os.path.split(path)
    if base in ("", ".", ".."):
        raise NotRun(why)
    try:
        dfd = os.open(head, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    except OSError:
        raise NotRun(why)
    try:
        data, _ = _read_file_at(dfd, base, cap, why, why)
    finally:
        os.close(dfd)
    if len(data) > cap:
        raise NotRun(why)
    _IO["reads"] += 1
    return data


def _nav_copy(path):
    """The bytes of the copy --copy names, as _read_abs reads a file, at most NAV_FILE_CAP bytes; NotRun(WHY_COPY)
    otherwise."""
    return _read_abs(path, NAV_FILE_CAP, WHY_COPY)


def _nav_executed(rel):
    """F4-D3 test 2: a segment but the last opening with ., a file name opening with . but exactly one of
    NAV_DOT_NAMES, or a name a build, a CI service or a host reads as its configuration or manifest -- one opening
    mkdocs, or one of NAV_EXECUTED whole or followed by a dot -- in any case."""
    segs = rel.split("/")
    name = segs[-1]
    if any(seg.startswith(".") for seg in segs[:-1]) or (name.startswith(".") and name not in NAV_DOT_NAMES):
        return True
    low = name.lower()
    return low.startswith("mkdocs") or any(low == s or low.startswith(s + ".") for s in NAV_EXECUTED)


def _nav_json_whole(text):
    """Whether `text` is one JSON value as a strict reader reads it: json.loads, with no key twice in one object and
    no NaN, Infinity or -Infinity, which JSON has not. A JSON reader keeps the last of two equal keys, dropping an
    entry written under the first, as YAML does. nav-test's form test for a .json file, and nav-added's check of a
    JSON target's file with the run, so that a file nav-test passes is one whose held write can be checked."""
    try:
        json.loads(text, object_pairs_hook=_no_dup, parse_constant=_no_constant)
    except Exception:  # a parse, a key twice, a constant, a nesting too deep: all one answer
        return False
    return True


def _nav_text(rel, data):
    """F4-D3 test 3: the file's text, where its name ends in one of NAV_FORMS, or is exactly .pages, its bytes are
    strict UTF-8, and, where its name ends .json, that text is one JSON value as _nav_json_whole reads it; None
    otherwise."""
    name = rel.rsplit("/", 1)[-1]
    if name != ".pages" and not name.endswith(NAV_FORMS):
        return None
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    return None if name.endswith(".json") and not _nav_json_whole(text) else text


def _nav_bare(path):
    """`path` without its last segment's extension."""
    head, base = posixpath.split(path)
    return posixpath.join(head, posixpath.splitext(base)[0])


def _nav_paths(kind, path):
    """A path form as (key, text) pairs: as it is and without its extension, each with and without a leading ./."""
    bare = _nav_bare(path)
    return [((kind, 0), path), ((kind, 1), bare), ((kind, 2), "./" + path), ((kind, 3), "./" + bare)]


def _nav_forms(page, file, root, row):
    """The references by which a navigation file, `file`, under `row` names `page`, a page path under `root`, each a
    (key, text) pair, the key naming the form: NAV_ROWS' kinds -- path, its path relative to the file's directory,
    where it lies under it; permalink, /<p>/ and /<p>.html, <p> its path relative to `root` without its extension;
    docid, that <p>; and root, its path relative to `root` -- each path form by _nav_paths."""
    kinds = NAV_ROWS[row]
    in_root = page if root == "." else page[len(root) + 1:]
    head = posixpath.dirname(file)
    forms = []
    if "path" in kinds and _nav_under(page, head or "."):
        forms += _nav_paths("path", page[len(head) + 1:] if head else page)
    if "permalink" in kinds:
        bare = _nav_bare(in_root)
        forms += [(("permalink", 0), "/" + bare + "/"), (("permalink", 1), "/" + bare + ".html")]
    if "docid" in kinds:
        forms.append((("docid", 0), _nav_bare(in_root)))
    if "root" in kinds:
        forms += _nav_paths("root", in_root)
    return forms


def _nav_tokens(text):
    """The whole tokens of `text` (F4-D3 test 4): each maximal run of characters outside NAV_BOUND, and, on each
    line, what lies between a ( and the next ) and between a quote and the next of the same quote -- a form's own
    delimiters, so that a token holding a space or another bound character is found only between them."""
    tokens = set(NAV_BOUND_RE.split(text))
    for m in NAV_DELIMITED_RE.finditer(text):
        tokens.add(m.group(1) if m.group(1) is not None else m.group(2) if m.group(2) is not None else m.group(3))
    return tokens


def _nav_json_tokens(text):
    """A .json file's tokens for the sibling test (F4-D3 test 4, as amended by the controller's ruling on the batch 2
    final fix wave, concern 3): each string that is an element of an array and stands alone on its line -- the line,
    as nav-added reads one (_nav_text_of), one string literal and a comma or none (_nav_json_literal) -- the one form
    beside which nav-added holds an added entry. A string that is an object's key or value, or shares its line with
    another token, is none, so a file whose entries are objects, or whose lists are written on one line, holds no
    sibling, and is no target rather than a target every write to which is refused. `text` is one JSON value as
    _nav_json_whole reads it, nav-test's form test having passed it, so its tokens are read without a check of their
    order: each string's container is the innermost [ or { still open before it."""
    texts = [_nav_text_of(line) for line in _nav_lines(text.encode("utf-8"))]
    breaks = [i for i, c in enumerate(text) if c == "\n"]
    stack, rows = [], set()
    for m in NAV_JSON_TOKEN_RE.finditer(text):
        t = m.group(0)
        if t in ("[", "{"):
            stack.append(t)
        elif t in ("]", "}"):
            stack.pop()
        elif t[0] == "\"" and stack and stack[-1] == "[":
            rows.add(bisect.bisect_left(breaks, m.start()))
    tokens = set()
    for i in rows:
        value = _nav_json_literal(texts[i]) if i < len(texts) and texts[i] is not None else None
        if value is not None:
            tokens.add(value)
    return tokens


def _nav_pages(top, root, page, file, index):
    """The pages git tracks under `root`, in `git ls-files`' order: each a tracked path ending .md or .mdx, in the
    relative-path class, neither `page` nor `file`, and, unless `index`, whose name without its extension is none of
    NAV_INDEX in any case. NotRun(WHY_NAV_LIST) where git does not list them. :(literal) is defence alone, since
    --root, a prefix of --page, holds no pathspec magic."""
    r = _git(top, "ls-files", "-z", "--", ":(literal)" + root)
    if r is None or r[0] != 0:
        raise NotRun(WHY_NAV_LIST)
    pages = []
    for raw in r[1].split(b"\0"):
        try:
            q = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        stem, ext = posixpath.splitext(posixpath.basename(q))
        if (q in (page, file) or not _rel_path(q) or not _nav_under(q, root) or ext not in NAV_PAGE_EXTS
                or (not index and stem.lower() in NAV_INDEX)):
            continue
        pages.append(q)
    return pages


def _nav_sibling(top, file, page, root, row, text):
    """F4-D3 test 4: the first page _nav_pages gives, index pages left out, one of whose forms under `row` is a whole
    token of `text` (_nav_tokens), or, in a file whose name ends .json, one of _nav_json_tokens' strings; None where
    none is."""
    tokens = _nav_json_tokens(text) if file.endswith(".json") else _nav_tokens(text)
    for q in _nav_pages(top, root, page, file, False):
        if any(form in tokens for _, form in _nav_forms(q, file, root, row)):
            return q
    return None


def cmd_nav_test(top, file, page, root, row, internal):
    _require_top(top)
    data = _nav_read(top, file)
    if data is None or len(data) > NAV_FILE_CAP - NAV_ENTRY_ROOM:  # room for one entry under nav-added's cap
        return 0, {"target": False, "failed": "place"}
    if _nav_executed(file):
        return 0, {"target": False, "failed": "executed"}
    text = _nav_text(file, data)
    if text is None:
        return 0, {"target": False, "failed": "form"}
    sibling = _nav_sibling(top, file, page, root, row, text)
    if sibling is None:
        return 0, {"target": False, "failed": "sibling"}
    if internal and not _nav_under(file, "internal" if root == "." else root + "/internal"):
        return 0, {"target": False, "failed": "visibility"}
    return 0, {"target": True, "sibling": sibling}


def _nav_lines(data):
    """`data` split after each \n, each line keeping its own ending; a last line with none kept as it stands."""
    parts = data.split(b"\n")
    return [part + b"\n" for part in parts[:-1]] + ([parts[-1]] if parts[-1] else [])


def _nav_ending(line):
    return b"\r\n" if line.endswith(b"\r\n") else b"\n" if line.endswith(b"\n") else b""


def _nav_comma(line):
    """`line` with a comma before its own ending."""
    end = _nav_ending(line)
    return line[:len(line) - len(end)] + b"," + end


def _nav_text_of(line):
    """A line's text, its own ending left off, as strict UTF-8; None where it is not."""
    try:
        return line[:len(line) - len(_nav_ending(line))].decode("utf-8")
    except UnicodeDecodeError:
        return None


def _nav_subsequence(old, new):
    """Whether every line of `old` stands in `new`, in order and unchanged."""
    i = 0
    for line in new:
        if i < len(old) and line == old[i]:
            i += 1
    return i == len(old)


def _nav_key(text):
    """A line's key, as R8's denylist reads it: the text before its first colon that a space, a tab or the line's
    end follows, past its indent and any "- " entries, one pair of quotes around it stripped; None where the line
    holds none."""
    s = text.lstrip(" ")
    while s.startswith("- "):
        s = s[2:].lstrip(" ")
    m = NAV_KEY_RE.match(s)
    if m is None:
        return None
    key = m.group(1).strip(" ")
    return key[1:-1] if len(key) >= 2 and key[0] == key[-1] and key[0] in "\"'" else key


def _nav_scan(s):
    """(whether `s`, a line past its indent, holds !, & or * outside a quoted scalar, or opens a quoted scalar it does
    not close; where its comment opens, or len(s)). A quote opens one only where YAML begins a node -- at the start
    of `s`, after a sequence entry's "- " there, or after a mapping's ": " -- and anywhere else is a plain scalar's own
    character, so that no quote hides a tag, an anchor or an alias YAML reads. A comment, from a # a space precedes
    outside a quoted scalar, counts as outside."""
    i, n, start, bad = 0, len(s), True, False
    while i < n:
        c = s[i]
        if start:
            if c == " " or (c == "-" and s[i + 1:i + 2] in ("", " ")):
                i += 1
                continue
            start = False
            if c in "\"'":
                j = _quoted(s, i)
                if j is None:
                    return True, n
                i = j
                continue
        if c in "!&*":
            bad = True
        if c == ":" and s[i + 1:i + 2] in ("", " "):
            start = True
        elif c == "#" and s[i - 1:i] == " ":
            return bad or any(ch in "!&*" for ch in s[i:]), i
        i += 1
    return bad, n


def _nav_node_at(t, ind):
    """(state, c, v, j) of a structural line of a YAML copy: c the column of the key its value is under, or of the dash;
    v where _value reads that value from, and j where its node begins, past spaces, a tag and an anchor -- or, where the
    line leaves no value to read there, state, _nav_line_state's answer for it, None otherwise, and j None."""
    pos, col = ind, ind
    while t[pos:pos + 2] == "- " or t[pos:] == "-":
        col = pos
        if t[pos:] == "-":
            return ("empty", col), col, len(t), None
        pos += 2
        while t[pos:pos + 1] == " ":
            pos += 1
    if pos == len(t) or t[pos] == "#":
        return ("empty", col), col, pos, None
    v = pos
    key = _nav_key_at(t, pos)
    if key is False:
        return ("quote", t[pos], col), col, None, None
    if key is not None:
        col, v = pos, key
    while True:  # a tag or an anchor before the node; v stays before the spaces, as _value reads a comment
        j = v
        while t[j:j + 1] == " ":
            j += 1
        if t[j:j + 1] not in ("!", "&"):
            break
        sp = t.find(" ", j)
        if sp < 0:
            return ("plain", col), col, None, None
        v = sp
    return (("plain", col), col, None, None) if t[j:j + 1] == "*" else (None, col, v, j)


def _nav_line_state(n, t, ind):
    """The state a structural line of a YAML copy leaves (C1), its value read by this script's own value read, _value
    -- block-scalar, unclosed-quote, unclosed-flow and continuation, the backlog's line reasons. It is ("block", c)
    for a block scalar, ("quote", q, c) for a quoted scalar left open, ("plain", c) for any other value on the line, or
    a tag or an alias, which a line indented deeper than c continues, c the column of the key the value is under, or
    of the dash; ("empty", c) for a key, or an entry, whose value is on the lines below, c the key's column or the
    dash's; or "open" for anything else the value read refuses, a flow collection left open among it, which leaves
    every line after it inside."""
    state, col, v, j = _nav_node_at(t, ind)
    if state is not None:
        return state
    try:
        val = _value(n, t, v)
    except Out as e:
        if e.reason == "block-scalar":
            return "block", col
        if e.reason == "unclosed-quote" and t[j:j + 1] in "\"'" and _quoted(t, j) is None:
            return "quote", t[j], col
        return "open"
    return ("empty", col) if val.kind == "empty" else ("plain", col)


def _nav_key_at(t, pos):
    """Where the value of the key that opens at t[pos] begins, just past its colon: a quoted scalar closed before a
    colon a space or the line's end follows, or plain text up to its first such colon, opening with none of
    NAV_NODE_OPENERS and holding no comment before it; None where no key opens there; False where a quote opens there
    and is not closed on the line."""
    if t[pos:pos + 1] in ("\"", "'"):
        end = _quoted(t, pos)
        if end is None:
            return False
        rest = t[end:].lstrip(" ")
        return len(t) - len(rest) + 1 if rest[:1] == ":" and rest[1:2] in ("", " ") else None
    if t[pos:pos + 1] in NAV_NODE_OPENERS:
        return None
    m = NAV_KEY_RE.match(t, pos)
    return m.end(1) + 1 if m is not None and " #" not in m.group(1) else None


def _nav_opens_node(t, ind):
    """Whether a line, at its indent ind, opens a sequence entry or a mapping's key: structure, never a scalar."""
    return t[ind:ind + 2] == "- " or t[ind:] == "-" or bool(_nav_key_at(t, ind))


def _nav_flow(lines, k, text, c, work):
    """(a flow collection on one line, the index of the first line past it): `text`, from its bracket on, and those of a
    YAML copy's `lines` from k on that it is spread over, as Prettier leaves one that is long. walk-mend's _continued
    joins them, behind a key of this function's own, since it reads the backlog's keys alone. A line belongs to it that is
    indented deeper than c, the column of the key or the dash it is under, or that opens with its closing bracket at c, as
    a hand writes one; a blank line in it is passed over, but not in a quoted scalar. None where it does not close, a
    comment inside it among the causes, or more than a comment follows it, or where `work`, a list of the one count the
    copy's collections share, passes MEND_WORK characters read."""
    text = "k: " + text
    while k < len(lines):
        t = _nav_text_of(lines[k])
        if t is None or NAV_BREAK_RE.search(t) is not None:
            break
        work[0] += len(text)
        if work[0] > MEND_WORK:
            return None
        body = t.strip(" ")
        if not body:
            try:
                _value(0, text, 2)
                break
            except Out as o:
                if o.reason != "unclosed-flow":
                    break
            k += 1
            continue
        ind = len(t) - len(t.lstrip(" "))
        if body[0] == "\t" or not (ind > c or (ind == c and body[0] in "]}")):
            break
        more = _continued(text, 0, " " + body)
        if more is None:
            break
        text, k = more, k + 1
    try:
        _value(0, text, 2)
    except Out:
        return None
    return text[3:], k


class _NavLex:
    """A YAML copy, lexed a line at a time (C1): texts, each line's text or None, that of a line whose value is a flow
    collection spread over lines, or on the line below, with that collection on it; struct, whether it is structural --
    it begins outside every multi-line construct and is neither blank nor a comment; inside, whether it lies inside
    one; indent; after, the state after it, _nav_line_state's, carried over the lines the construct holds; top, for
    each k, the last structural line before line k (0-based) at column 0 that opens no sequence entry, or None; stop,
    the first line whose state is open, after which the lexer reads nothing, or None (rule 3); dup, the first
    structural line whose key its mapping already holds, or None (rule 1); and odd, the first structural line holding a
    key this reading cannot read (_nav_key_read), or None (rule 2)."""
    __slots__ = ("texts", "struct", "inside", "indent", "after", "top", "stop", "dup", "odd")


def _nav_key_read(t, ind):
    """(c, key) for a structural line of a YAML copy, or a line of a run, t its text and ind its indent: c the column
    its node opens at, past any "- " entries; and key what YAML reads as the key opening at c -- a plain key's text, its
    trailing spaces and tabs left off; a quoted key's scalar (_nav_unquote); NAV_TYPED for a plain key YAML may read as
    other than a string (NAV_TYPED_RE); False for a key this reading cannot read: one holding a \\, plain or quoted, as
    an escape does, <<, plain or quoted, the plain one YAML's merge key (NAV_MERGE), one after a tag or an anchor, an
    alias a colon follows, a ? key, or a flow collection closed on the line that a colon follows; or None where no key
    opens there, a quoted scalar left open among it, or a flow collection this script's flow read refuses, which
    _nav_line_state reads as open."""
    pos = ind
    while t[pos:pos + 2] == "- ":
        pos += 2
        while t[pos:pos + 1] == " ":
            pos += 1
    j, props = pos, False
    while t[j:j + 1] in ("!", "&"):  # a tag or an anchor; with nothing after it, its node is on the lines below
        sp = t.find(" ", j)
        if sp < 0:
            return pos, None
        props, j = True, sp
        while t[j:j + 1] == " ":
            j += 1
    if t[j:j + 1] == "?" and t[j + 1:j + 2] in ("", " ", "\t"):
        return pos, False
    if t[j:j + 1] == "*":
        cut = t.find(" #", j)
        return pos, (False if NAV_KEY_RE.match(t, j, cut if cut >= 0 else len(t)) else None)
    if t[j:j + 1] in ("[", "{"):
        try:
            rest = t[_flow(0, t, j):].lstrip(" ")
        except Out:
            return pos, None
        return pos, (False if rest[:1] == ":" and rest[1:2] in ("", " ", "\t") else None)
    end = _nav_key_at(t, j)
    if not end:
        return pos, None
    key = t[j:end - 1].rstrip(" \t")
    if props or "\\" in key or key in NAV_MERGE:
        return pos, False
    if key[:1] in ("\"", "'"):
        return pos, _nav_unquote(key)
    return pos, (NAV_TYPED if NAV_TYPED_RE.fullmatch(key) else key)


def _nav_lex(lines):
    """_NavLex of the copy's `lines`. A line not strict UTF-8, or holding a break YAML reads in a line -- a CR not
    ending it before its \n, U+0085, U+2028 or U+2029 -- or a tab in its indent, leaves every line from it on inside, as
    does a document marker, --- or ... at column 0, but a lone --- as the first line (NAV_FIRST_DOC_RE), and a value
    _nav_line_state calls open. After a key, or an entry, whose value is on the lines below, the next line that is
    neither blank nor a comment, where it lies deeper than the key's column and opens no entry and no key, opens that
    value, a scalar, and it and every later line deeper than the key's column are inside (M1), "open" where the line
    reads as no value. A flow collection that a value opens, on its line or on the next, and does not close there, is
    joined with the lines after it (_nav_flow) and read as if it stood on the first line, the others inside; one that
    cannot be joined is open. A block scalar holds each line after its header that is blank or indented deeper than its
    column; a plain value each later line indented deeper than its column, blank lines and comments kept within; a
    quoted scalar each line up to the one its quote closes on, after which nothing may stand but a comment. Each
    structural line's key (_nav_key_read) joins a mapping on a stack of the mappings open: a structural line first pops
    each mapping deeper than its indent; a key at the column of the mapping then on top joins it, the line dup where
    that mapping holds the key already; and any other key opens a new mapping at its column, a key after a "- " entry
    among them, since it lies deeper than every mapping left -- so two equal keys are one mapping's where they stand at
    one column, under one parent, with no shallower structural line between them (rule 1)."""
    lx = _NavLex()
    n = len(lines)
    lx.texts, lx.struct, lx.inside, lx.indent, lx.after = [None] * n, [False] * n, [False] * n, [0] * n, [None] * n
    lx.top, lx.dup, lx.odd = [None] * (n + 1), None, None
    state, top, maps, work = None, None, [], [0]
    opener, past = None, 0  # the line whose value is on the lines below, and where it reads from; the joined lines' end
    for i, raw in enumerate(lines):
        lx.top[i] = top
        t = _nav_text_of(raw)
        if i == 0 and t is not None and t.startswith(NAV_BOM):
            t = t[1:]
        lx.texts[i] = t
        if i < past:  # joined to a line above it
            lx.inside[i], lx.after[i] = True, state
            continue
        if state != "open" and (t is None or NAV_BREAK_RE.search(t) is not None):
            state = "open"
        if state == "open":
            lx.inside[i], lx.after[i] = True, state
            continue
        if isinstance(state, tuple) and state[0] == "quote":
            lx.inside[i] = True
            end = _quoted(state[1] + t, 0)
            if end is not None:
                try:
                    _trailing(i + 1, state[1] + t, end)
                    state = ("plain", state[2])
                except Out:
                    state = "open"
            lx.after[i] = state
            continue
        body = t.lstrip(" ")
        ind = len(t) - len(body)
        lx.indent[i] = ind
        blank = body.strip() == ""
        if state is not None and state[0] == "empty":  # the line after a key whose value is on the lines below
            if blank or body.startswith("#"):
                lx.after[i] = state
                continue
            flow = _nav_flow(lines, i + 1, body, state[1], work) if ind > state[1] and body[0] in "[{" else None
            if flow is not None:
                k, v = opener
                lx.texts[k] = lx.texts[k][:v].rstrip(" ") + " " + flow[0]
                state, past = ("plain", state[1]), flow[1]
                lx.inside[i], lx.after[i] = True, state
                continue
            if ind > state[1] and body[0] != "\t" and not _nav_opens_node(t, ind):  # the value opens: a scalar (M1)
                got = _nav_line_state(i + 1, t, ind)
                state = got[:-1] + (state[1],) if isinstance(got, tuple) and got[0] != "empty" else "open"
                lx.inside[i], lx.after[i] = True, state
                continue
            state = None
        if state is not None:  # a block scalar or a plain value, at its column
            if (blank and state[0] == "block") or (not blank and ind > state[1]):
                lx.inside[i], lx.after[i] = True, state
                continue
            if blank or body.startswith("#"):
                lx.after[i] = state
                continue
            state = None
        if blank or body.startswith("#"):
            lx.after[i] = state
            continue
        if body[0] == "\t":
            state = "open"
            lx.inside[i], lx.after[i] = True, state
            continue
        if ind == 0 and NAV_MARKER_RE.match(t):
            if not (i == 0 and NAV_FIRST_DOC_RE.fullmatch(t)):
                state = "open"
                lx.inside[i] = True
            lx.after[i] = state
            continue
        lx.struct[i] = True
        _, c, v, j = _nav_node_at(t, ind)
        flow = _nav_flow(lines, i + 1, t[j:], c, work) if j is not None and t[j:j + 1] in ("[", "{") else None
        if flow is not None and flow[1] > i + 1:
            t, past = t[:j] + flow[0], flow[1]
            lx.texts[i] = t
        opener = i, v
        if ind == 0 and not (t.startswith("- ") or t == "-"):
            top = i
        while maps and maps[-1][0] > ind:
            maps.pop()
        c, key = _nav_key_read(t, ind)
        if key is False:
            lx.odd = i if lx.odd is None else lx.odd
        elif key is not None:
            if not maps or maps[-1][0] != c:  # past the pop, a key after "- " lies deeper than every mapping left
                maps.append((c, {key}))
            elif key in maps[-1][1]:
                lx.dup = i if lx.dup is None else lx.dup
            else:
                maps[-1][1].add(key)
        state = _nav_line_state(i + 1, t, ind)
        lx.after[i] = state
    lx.top[n] = top
    lx.stop = lx.after.index("open") if n and lx.after[-1] == "open" else None  # open, once reached, holds to the end
    return lx


def _nav_unquote(s):
    """A closed quoted scalar's text: a single-quoted one's '' read as ', a double-quoted one's as written where it
    holds no \\, and otherwise the scalar with its quotes, which equals no reference."""
    inner = s[1:-1]
    if s[0] == "'":
        return inner.replace("''", "'")
    return s if "\\" in inner else inner


def _nav_scalar(s):
    """The text of `s` as one scalar on its line: a quoted scalar closed at its end, or a plain one opening with none
    of NAV_INDICATORS, holding no ": " and not ending with a colon; None otherwise, an empty value among it."""
    s = s.strip(" ")
    if not s:
        return None
    if s[0] in "\"'":
        return _nav_unquote(s) if _quoted(s, 0) == len(s) else None
    if s[0] in NAV_INDICATORS or ": " in s or s.endswith(":"):
        return None
    return s


def _nav_pair(b):
    """(key, the text after its colon) where `b` opens with a key -- a quoted scalar closed before a colon a space
    or the end follows, or plain text up to its first such colon, opening with none of NAV_INDICATORS -- else None."""
    if b[:1] in ("\"", "'"):
        end = _quoted(b, 0)
        if end is None:
            return None
        r = b[end:].lstrip(" ")
        if r[:1] != ":" or r[1:2] not in ("", " "):
            return None
        return _nav_unquote(b[:end]), r[1:]
    m = NAV_KEY_RE.match(b)
    if m is None:
        return None
    key = m.group(1).rstrip(" ")
    if not key or key[0] in NAV_INDICATORS:
        return None
    return key, b[m.end():]


def _nav_entry(texts, comments):
    """(indent, slots) where `texts`, the lines of one list item, are one entry of the shape nav-added holds: its
    first line its indent in spaces, then "- " and either a scalar (_nav_scalar) or a key (_nav_pair), a colon,
    spaces and a scalar; each further line, only after a first line with a key, at that key's column, a key, a colon,
    spaces and a scalar. slots is [(key, value)...], one per line, the first line's key None for a bare scalar. A
    comment after a line is left off where `comments`; otherwise a line holding one is no entry. None where it is
    no such entry."""
    first = texts[0]
    rest = first.lstrip(" ")
    d = len(first) - len(rest)
    if not rest.startswith("- "):
        return None
    b = rest[2:]
    kc = d + 2 + len(b) - len(b.lstrip(" "))
    slots = []
    for i, t in enumerate(texts):
        b = t[kc:] if i else b.lstrip(" ")
        if i and (len(t) - len(t.lstrip(" ")) != kc or not slots[0][0]):
            return None
        cut = _nav_scan(b)[1]
        if cut < len(b) and not comments:
            return None
        b = b[:cut].rstrip(" ")
        pair = _nav_pair(b)
        if pair is None:
            v = _nav_scalar(b) if not i else None
            if v is None or len(texts) > 1:
                return None
            return d, [(None, v)]
        v = _nav_scalar(pair[1])
        if v is None:
            return None
        slots.append((pair[0], v))
    return d, slots


def _nav_same(a, b, free):
    """Whether two entries' slots have one shape: as many lines, the same keys after the first line's, and, unless
    `free`, the same first key -- under nav-config and pages (NAV_TITLED) the first key is the entry's title, and free;
    under every other row it may be structure, as jupyter-toc's file: is."""
    return (len(a) == len(b) and (free or a[0][0] == b[0][0])
            and [k for k, _ in a[1:]] == [k for k, _ in b[1:]])


def _nav_forms_map(forms):
    """{text: {key...}} of (key, text) forms."""
    got = {}
    for key, text in forms:
        got.setdefault(text, set()).add(key)
    return got


def _nav_siblings_map(top, file, page, root, row):
    """{text: {key...}} of every form, under `row`, of every page git tracks under `root` but `page` and `file`, an
    index page among them: a neighbour's value equal to one of them is a sibling's, compared whole."""
    got = {}
    for q in _nav_pages(top, root, page, file, True):
        for key, text in _nav_forms(q, file, root, row):
            got.setdefault(text, set()).add(key)
    return got


def _nav_neighbours(texts, indent, struct, k, d):
    """The indexes of the nearest line at indent d before line k and after it, in `texts`, with no line shallower
    than d between it and k, each None where a shallower line, or the end, comes first. Lines `struct` leaves out
    -- blank, a comment, or inside a construct -- and lines deeper than d are passed over."""
    found = []
    for rng in (range(k - 1, -1, -1), range(k, len(texts))):
        got = None
        for j in rng:
            if not struct(j):
                continue
            if indent(j) > d:
                continue
            if indent(j) == d:
                got = j
            break
        found.append(got)
    return found


def _nav_yaml_item(lx, j, d):
    """The slots of the copy's list item at line j, its indent d, where it is an entry (_nav_entry, comments left
    off) of structural lines alone; None otherwise."""
    lines = [lx.texts[j]]
    for i in range(j + 1, len(lx.texts)):
        if lx.inside[i]:
            return None
        if not lx.struct[i]:
            continue
        if lx.indent[i] <= d:
            break
        lines.append(lx.texts[i])
    got = _nav_entry(lines, True)
    return None if got is None or got[0] != d else got[1]


def _nav_run_yaml(lx, old, k, run, file, page, root, row, sib, deny):
    """None where the run at k passes the YAML rules (C1, I1, I2) under `row`, else its reason: yaml, where the lexer
    stops anywhere in the copy (rule 3), a document marker but a lone --- as its first line among it (N2); changed,
    under every row, where a mapping of the copy holds a key twice (rule 1) or the copy holds a key this reading cannot
    read (rule 2); changed, under nav-config, where the run is not in the top-level nav: block, the last key at column 0
    above it, or an added line's key is in NAV_DENY; yaml, where a line of the run is not strict UTF-8, holds a
    character X_RE or NAV_MARKS names, a tab among them, holds a comment, or !, & or * outside a quoted scalar
    (_nav_scan), or the run is no single entry (_nav_entry), or holds a key twice or one this reading cannot read, its
    keys read as the copy's are (_nav_key_read, N3), where a construct opened before k is open there or holds the
    copy's line k, the run lies deeper than the column of a value it would continue, or the copy's first line after the
    run that is neither blank nor a comment lies deeper than the run's dash; reference, where no slot's value
    equals one of the page's forms; changed, where neither neighbour (_nav_neighbours, over the copy's structural
    lines) is an entry of the run's shape (_nav_same, its first key free under NAV_TITLED alone) whose value in a slot
    holding the page's reference equals a sibling's form of the same key."""
    texts = [_nav_text_of(line) for line in run]
    if lx.stop is not None:
        return "yaml"
    if lx.dup is not None or lx.odd is not None:
        return "changed"
    if row == "nav-config":
        top = lx.top[k]
        if top is None or NAV_TOP_RE.fullmatch(lx.texts[top]) is None:
            return "changed"
        if any(t is not None and _nav_key(t) in deny for t in texts):
            return "changed"
    for t in texts:
        if t is None or X_RE.search(t) is not None or any(c in NAV_MARKS for c in t):
            return "yaml"
        if _nav_scan(t.lstrip(" "))[0]:
            return "yaml"
    entry = _nav_entry(texts, False)
    if entry is None:
        return "yaml"
    keys = [key for _, key in (_nav_key_read(t, len(t) - len(t.lstrip(" "))) for t in texts) if key is not None]
    if False in keys or len(set(keys)) < len(keys):  # the entry's own keys, read as the copy's are (N3)
        return "yaml"
    d, slots = entry
    st = lx.after[k - 1] if k else None
    if st == "open" or (st is not None and (st[0] == "quote" or (st[0] != "empty" and d > st[1]))):
        return "yaml"
    for j in range(k, len(old)):
        if lx.inside[j]:
            return "yaml"
        body = lx.texts[j].strip(" ")
        if body and not body.startswith("#"):
            if lx.indent[j] > d:
                return "yaml"
            break
    page_forms = _nav_forms_map(_nav_forms(page, file, root, row))
    refs = [(s, page_forms[v]) for s, (_, v) in enumerate(slots) if v in page_forms]
    if not refs:
        return "reference"
    for j in _nav_neighbours(lx.texts, lx.indent.__getitem__, lx.struct.__getitem__, k, d):
        if j is None or not lx.texts[j].lstrip(" ").startswith("- "):
            continue
        near = _nav_yaml_item(lx, j, d)
        if near is not None and _nav_same(slots, near, row in NAV_TITLED) and any(
                sib.get(near[s][1], set()) & keys for s, keys in refs):
            return None
    return "changed"


def _nav_chars_ok(t):
    """Whether an added line of a Markdown or JSON target is strict UTF-8 and holds no character X_RE or NAV_MARKS
    names but a tab (I3)."""
    return t is not None and X_RE.search(t.replace("\t", " ")) is None and not any(c in NAV_MARKS for c in t)


def _nav_md_label(t):
    """Whether `t` is a label, or a setext title: it opens with a letter or a digit, no ordered-list marker
    (NAV_MD_ORDERED_RE) at its start, and holds none of NAV_MD_LABEL_BAD."""
    return (t[:1].isalnum() and NAV_MD_ORDERED_RE.match(t) is None
            and not any(c in NAV_MD_LABEL_BAD for c in t))


class _NavMd:
    """A Markdown file read as a plain summary (Ruling A): kind, each line's kind -- blank, heading, setext (a title and
    its underline), break, comment, link0 (a marker-less link line) or list; for a list line its marker, its link's
    target or None for a label, and its parent list line's index or None; block, each line's list block; nexts and
    prevs, each list line's nearest list line after and before it with the same parent in the same block; and
    children, whether a list line is any line's parent."""
    __slots__ = ("kind", "marker", "ref", "parent", "block", "nexts", "prevs", "children")


def _nav_md_plain(texts):
    """(_NavMd, None) where the Markdown lines `texts` are a plain summary, else (None, the first line's index that is
    not). Every line is one of: blank, spaces only; an ATX heading at column 0, # to ######, then a space and text or
    nothing; a thematic break at column 0, exactly ---, *** or ___, never --- directly after a marker-less link line,
    which it would make a setext heading; a whole-line HTML comment at column 0, opening <!-- and holding --> past it;
    a setext level-1 heading, a title line at column 0 in a label's characters directly followed by = alone; a list
    line, <indent><marker> <content>, its marker -, * or + and exactly one space, its content a link with nothing after
    it but spaces, or a label (_nav_md_label); or a marker-less link line at column 0, which, and a setext title too,
    may follow only the file's start, a blank line, a heading, a break, a comment, a setext heading or another
    marker-less link line. A line not strict UTF-8, holding a tab or a CR, is none. A list block runs from its first
    list line to the next heading, break, comment, setext heading or marker-less line, blank lines not ending it; its
    first list line is indented 3 columns or less, and each later one sits at the indent of an item still open on the
    path to the previous list line, its sibling, or from the previous list line's content column (indent + 2) to that
    column + 3, its child; any other indent is not plain."""
    n = len(texts)
    md = _NavMd()
    md.kind, md.marker, md.ref, md.parent, md.block = [None] * n, [None] * n, [None] * n, [None] * n, [0] * n
    md.children = [False] * n
    prev, blk, stack, i = "start", 0, [], 0
    while i < n:
        t = texts[i]
        if t is None or "\t" in t or "\r" in t:
            return None, i
        body = t.rstrip(" ")
        kind = None
        if not body:
            kind = "blank"
        elif NAV_MD_HEAD_RE.fullmatch(t):
            kind = "heading"
        elif t in NAV_MD_BREAKS:
            if t == "---" and prev == "link0":
                return None, i
            kind = "break"
        elif t.startswith("<!--") and "-->" in t[2:]:
            kind = "comment"
        elif t[:1] == "[" and NAV_MD_LINK_RE.fullmatch(body):
            if prev not in ("start", "blank", "heading", "break", "comment", "setext", "link0"):
                return None, i
            kind = "link0"
        elif (prev in ("start", "blank", "heading", "break", "comment", "setext") and _nav_md_label(body)
              and i + 1 < n and texts[i + 1] is not None and NAV_MD_SETEXT_RE.fullmatch(texts[i + 1])):
            md.kind[i] = md.kind[i + 1] = "setext"
            md.block[i] = md.block[i + 1] = blk + 1
            blk, stack, prev, i = blk + 1, [], "setext", i + 2
            continue
        else:
            m = NAV_MD_LIST_RE.fullmatch(body)
            content = m.group(3) if m is not None else ""
            link = NAV_MD_LINK_RE.fullmatch(content) if content[:1] != " " else None
            if m is None or not content or content[0] == " " or (link is None and not _nav_md_label(content)):
                return None, i
            kind, ind = "list", len(m.group(1))
            if not stack:
                if ind > 3:
                    return None, i
                blk += 1
            elif stack[-1][0] + 2 <= ind <= stack[-1][0] + 5:  # a child of the previous list line
                md.parent[i] = stack[-1][1]
                md.children[stack[-1][1]] = True
            else:
                at = [j for j, (lvl, _) in enumerate(stack) if lvl == ind]
                if not at:
                    return None, i
                md.parent[i] = md.parent[stack[at[0]][1]]
                del stack[at[0]:]
            stack.append((ind, i))
            md.marker[i] = m.group(2)
            md.ref[i] = link.group(2) if link is not None else None
        if kind in ("heading", "break", "comment", "link0"):
            blk, stack = blk + 1, []
        md.kind[i], md.block[i] = kind, blk
        if kind != "blank":
            prev = kind
        else:
            prev = "blank"
        i += 1
    md.nexts, md.prevs, last = [None] * n, [None] * n, {}
    for i in range(n):
        if md.kind[i] == "list":
            key = (md.block[i], md.parent[i])
            if key in last:
                md.prevs[i], md.nexts[last[key]] = last[key], i
            last[key] = i
    return md, None


def _nav_json_literal(t):
    """The string a JSON line holds as its one string literal, a comma after it or none; None otherwise."""
    body = t.strip(" \t")
    if body.endswith(","):
        body = body[:-1].rstrip(" \t")
    if not body.startswith("\""):
        return None
    try:
        got = json.loads(body)
    except ValueError:
        return None
    return got if isinstance(got, str) else None


def _nav_run_md(md, k, run, keys_of, sib):
    """None where the run at k passes a Markdown target's rules (Ruling A), else its reason: changed, where the run is
    not one line, the line fails _nav_chars_ok, the file with the run (`md`, _nav_md_plain's, None where it, or the
    copy, is not a plain summary) is no plain summary, the run's line is not a list line opening with a link, or a
    list line is its child; reference, where its target equals none of the page's forms (`keys_of`); changed, where
    neither the list line before it nor the one after it with the same parent in its block is a link line of its
    marker whose target is a sibling's form (`sib`) of the same kind."""
    if len(run) != 1 or not _nav_chars_ok(_nav_text_of(run[0])) or md is None:
        return "changed"
    if md.kind[k] != "list" or md.ref[k] is None or md.children[k]:
        return "changed"
    keys = keys_of.get(md.ref[k])
    if not keys:
        return "reference"
    for j in (md.prevs[k], md.nexts[k]):
        if (j is not None and md.ref[j] is not None and md.marker[j] == md.marker[k]
                and sib.get(md.ref[j], set()) & keys):
            return None
    return "changed"


class _NavJson:
    """A JSON copy, decoded once (Ruling D): texts, indent (its leading spaces and tabs, as written), lit, each line's
    one string literal or None, and before and after, for each k, the nearest line before k, and at or after k, that is
    not blank; and whole, whether the file with the run is one JSON value as _nav_json_whole reads it, read once."""
    __slots__ = ("texts", "indent", "lit", "before", "after", "whole")


def _nav_json(old, new):
    """_NavJson of the copy's lines `old`, and of the file's lines `new` its whole."""
    js = _NavJson()
    try:
        js.whole = _nav_json_whole(b"".join(new).decode("utf-8"))
    except UnicodeDecodeError:
        js.whole = False
    n = len(old)
    js.texts = [_nav_text_of(line) for line in old]
    js.indent = [None if t is None else t[:len(t) - len(t.lstrip(" \t"))] for t in js.texts]
    js.lit = [None if t is None else _nav_json_literal(t) for t in js.texts]
    full = [t is None or t.strip(" \t") != "" for t in js.texts]
    js.before, js.after = [None] * (n + 1), [None] * (n + 1)
    for k in range(1, n + 1):
        js.before[k] = k - 1 if full[k - 1] else js.before[k - 1]
    for k in range(n - 1, -1, -1):
        js.after[k] = k if full[k] else js.after[k + 1]
    return js


def _nav_run_json(js, k, run, keys_of, sib):
    """None where the run at k passes a JSON target's rules (Ruling C), else its reason: changed, where the run is not
    one line, the line fails _nav_chars_ok or is not one string literal and a comma or none, or the copy's first line
    after it that is not blank lies deeper than it; reference, where the literal equals none of the page's forms;
    changed, where neither the copy's line directly before the run nor the one directly after it, blank lines passed
    over and no other line, is a string-literal line at the run's indent whose literal is a sibling's form of the same
    kind; and changed, where the file with the run is not one JSON value as _nav_json_whole reads it (js.whole), as a
    run with no comma before a line of its list, or a comma left before the list's close, leaves it."""
    if len(run) != 1:
        return "changed"
    t = _nav_text_of(run[0])
    if not _nav_chars_ok(t):
        return "changed"
    value = _nav_json_literal(t)
    if value is None:
        return "changed"
    d = t[:len(t) - len(t.lstrip(" \t"))]
    after = js.after[k]
    if after is not None and (js.texts[after] is None or len(js.indent[after]) > len(d)):
        return "changed"
    keys = keys_of.get(value)
    if not keys:
        return "reference"
    for j in (js.before[k], after):
        if j is not None and js.indent[j] == d and js.lit[j] is not None and sib.get(js.lit[j], set()) & keys:
            return None if js.whole else "changed"
    return "changed"


def _nav_compare(top, old, new, file, page, root, row):
    """nav-added's answer for the copy's lines `old` and the file's lines `new`. The file holds one run of n added
    lines at k where new[:k] is old[:k] and new[k + n:] is old[k:], or, for a JSON target alone, the line before the
    run gaining a comma, new[k - 1] is that line with one; every such k is tried, the latest first and the comma's
    last, and the first whose run passes its target's rules -- _nav_run_yaml's, or _nav_run_md's for a .md file and
    _nav_run_json's for a .json one but under nav-config -- is held, since each gives the file's bytes; each target's
    reading of the copy, or of the file, is made once, before the places are tried. Otherwise the reason is changed
    where a line of the copy does not stand, runs where every one stands but no one run is the added lines, long
    where the run is above NAV_RUN_CAP, and else the first k's reason."""
    n = len(new) - len(old)
    if n <= 0:
        return {"held": False, "reason": "reference" if old == new else "changed"}
    p = 0
    while p < len(old) and old[p] == new[p]:
        p += 1
    s = 0
    while s < len(old) and old[-1 - s] == new[-1 - s]:
        s += 1
    places = list(range(p, len(old) - s - 1, -1))
    kind = "yaml" if row == "nav-config" else "json" if file.endswith(".json") else "md" if file.endswith(".md") \
        else "yaml"
    if kind == "json" and p < len(old) and new[p] == _nav_comma(old[p]) and len(old) - p - 1 <= s:
        places.append(p + 1)
    if not places:
        return {"held": False, "reason": "runs" if _nav_subsequence(old, new) else "changed"}
    if n > NAV_RUN_CAP:
        return {"held": False, "reason": "long"}
    sib = _nav_siblings_map(top, file, page, root, row)
    keys_of = _nav_forms_map(_nav_forms(page, file, root, row))
    if kind == "yaml":
        ctx = _nav_lex(old)
    elif kind == "md":
        plain_old = _nav_md_plain([_nav_text_of(line) for line in old])[0]
        ctx = _nav_md_plain([_nav_text_of(line) for line in new])[0] if plain_old is not None else None
    else:
        ctx = _nav_json(old, new)
    reasons = []
    for k in places:
        run = new[k:k + n]
        if kind == "yaml":
            reason = _nav_run_yaml(ctx, old, k, run, file, page, root, row, sib, NAV_DENY)
        elif kind == "md":
            reason = _nav_run_md(ctx, k, run, keys_of, sib)
        else:
            reason = _nav_run_json(ctx, k, run, keys_of, sib)
        if reason is None:
            return {"held": True, "added": [k + 1, k + n]}
        reasons.append(reason)
    return {"held": False, "reason": reasons[0]}


def cmd_nav_added(top, copy, file, page, root, row):
    _require_top(top)
    old = _nav_lines(_nav_copy(copy))
    data = _nav_read(top, file)
    if data is None:
        return 0, {"held": False, "reason": "link"}
    return 0, _nav_compare(top, old, _nav_lines(data), file, page, root, row)


# ---- release-drafts: a release version's drafts ----

class _Outline(Exception):
    """A drafts file out of release-notes' outline: (line, reason), the reason one of OUTLINE_REASONS."""

    def __init__(self, line, reason):
        assert reason in OUTLINE_REASONS, reason
        super().__init__(line, reason)
        self.line, self.reason = line, reason


def _release_path(s):
    """backlog-run.md section 3's release-artifact-path class, the release form of its artifact-path (F6-D1):
    specifications, one folder or more, then release-notes.md, each folder in workflows-core:addressing section 2's
    class of a folder's name -- opening with a letter, a digit or _, holding letters, digits, combining marks and
    . _ @ + - alone, and no .. -- tested as that section's class program tests artifact-path, release-notes.md in
    ard.md's place. Its body after this docstring is that program's release-artifact-path branch after the branch's
    import unicodedata as u, which --selftest holds equal to it by ast: unicodedata written u, the first split's
    receiver v, and the return an assignment to ok."""
    s = s.split("/")
    return len(s) >= 3 and s[0] == "specifications" and s[-1] == "release-notes.md" and all(
        f and ".." not in f and (f[0] == "_" or f[0].isalnum()) and all(
            c.isalnum() or c in "._@+-" or unicodedata.category(c).startswith("M") for c in f) for f in s[1:-1])


def _utf8_arg(arg):
    """An argument read as UTF-8 whatever the locale's codec, os.fsencode(<the argument>).decode("utf-8",
    "surrogateescape") (R-E1), so a folder named in another script reaches git, the print and a page as its UTF-8
    text; None where that text holds a surrogate -- bytes that are not strict UTF-8 -- or the argument is one no
    bytes give. release-drafts' --path, and each argument release-page writes into the page."""
    try:
        text = os.fsencode(arg).decode("utf-8", "surrogateescape")
    except (UnicodeError, ValueError):
        return None
    return None if any(0xD800 <= ord(c) <= 0xDFFF for c in text) else text


def _rd_path(arg):
    """--path read as UTF-8 whatever the locale's codec (_utf8_arg); None where it is not strict UTF-8 or is outside
    _release_path's class."""
    text = _utf8_arg(arg)
    return text if text is not None and _release_path(text) else None


def _rd_text(raw):
    """A line's text: its bytes decoded, less its \\n and a CR before it."""
    text = raw.decode("utf-8")
    if text.endswith("\n"):
        text = text[:-2] if text.endswith("\r\n") else text[:-1]
    return text


def _rd_blank(text):
    return text.strip(" \t") == ""


def _rd_heading_text(text, heading):
    """A heading line's text, as CommonMark 0.31.2 reads an ATX heading's content: the rest of the line after
    `heading`, RN_HEADING_RE's match -- past at most three spaces, its #s and the space or tab after them --, its
    leading and trailing spaces and tabs stripped, and then a closing run of #s, where a space or a tab precedes it or
    it is the whole text, stripped with the spaces and tabs before it."""
    text = text[heading.end():].strip(" \t")
    bare = text.rstrip("#")
    if bare != text and (bare == "" or bare[-1] in " \t"):
        text = bare.rstrip(" \t")
    return text


def _rd_lines(data, start=0, end=None):
    """Each line of data[start:end], split after its \\n, as (its first byte's offset, the offset after its last,
    its text): one line at a time, so no file's lines are held at once."""
    end = len(data) if end is None else end
    while start < end:
        stop = data.find(b"\n", start, end)
        stop = end if stop < 0 else stop + 1
        yield start, stop, _rd_text(data[start:stop])
        start = stop


def _rd_tag(n, text, blocks):
    """A section's line n, read by `blocks`, the section's _RdBlocks, which it moves past the line: its tag, and at
    any depth its refusal. "heading" for an ATX heading at the section's top level, inside no container, which
    _rd_outline reads as a heading of the outline; "scope" for a scope comment's first line and "superseded" for a
    marker's, each where CommonMark opens a comment block with it at the top level; "comment" for a scope comment's
    or a marker's line after its first, to the one holding -->; and "text" for every other line -- a heading inside a
    list item or a block quote, a line of a fence, of indented code or of another raw HTML block, and a line holding
    a whole HTML comment, among them. _Outline, at any depth -- which _rd_drafts, reading a section _rd_outline has
    read, never meets --: html, at the first line of a raw HTML block of another kind than a comment that holds a
    line which, past at most three columns of its container's content, is a heading or a scope comment's or a
    marker's first line, or that, of type 1 or 3 to 5, its list item or block quote ends before its end condition;
    nested, at a scope comment's or a marker's first line where CommonMark opens a comment block with it inside a
    list item or a block quote; and comment, at a line opening another HTML comment whose first line holds no -->,
    a line inside another raw HTML block that opens so past at most three columns of its container's content
    among them -- batch 3's accepted over-refusal, at every depth --, at a scope comment's or a marker's first line
    where a heading falls inside it, before its -->, and at its last where text follows its --> there, which would be on
    no page; and conflict, at a line git leaves at either end of a conflict (RN_CONFLICT_RE), outside a fence."""
    r = blocks.step(n, text)
    if RN_CONFLICT_RE.match(text) and r["kind"] != "fence-in":
        raise _Outline(n, "conflict")
    if blocks.dropped is not None:  # its element would stay open on the page after it
        raise _Outline(blocks.dropped, "html")
    kind, depth = r["kind"], r["depth"]
    if kind == "heading":
        return "text" if depth else "heading"
    if kind == "html-open":
        body = r["body"]  # past its containers' markers and at most three columns: the block's own start
        if r["type"] == 2 and (RN_SCOPE_RE.match(body) or RN_SUPERSEDED_RE.match(body)):
            if depth:  # /release-notes writes each outside every container
                raise _Outline(n, "nested")
            if r["closed"] and not _rd_blank(body.split("-->", 1)[1]):  # text that would be on no page
                raise _Outline(n, "comment")
            return "scope" if RN_SCOPE_RE.match(body) else "superseded"
        if r["type"] == 2 and not r["closed"]:  # a # line inside it would be read as a heading, or its container
            raise _Outline(n, "comment")  # would end it before its -->
        return "text"
    if kind == "html-in":
        line = r["body"] if r["indent"] <= 3 else ""
        if r["type"] == 2:  # a scope comment's or a marker's line after its first, at the top level alone
            if RN_HEADING_RE.match(line):  # a heading inside it: it is not closed before it
                raise _Outline(r["first"], "comment")
            if r["closed"] and not _rd_blank(r["rest"].split("-->", 1)[1]):
                raise _Outline(n, "comment")
            return "comment"
        if RN_HEADING_RE.match(line) or RN_SCOPE_RE.match(line) or RN_SUPERSEDED_RE.match(line):
            raise _Outline(r["first"], "html")  # CommonMark reads it as the block's text
        if RN_COMMENT_RE.match(line) and "-->" not in r["rest"]:
            raise _Outline(n, "comment")
        return "text"
    return "text"


class _RdLine:
    """A line's cursor for _RdBlocks: its offset and column -- columns counted from the line's start, a tab to the
    next multiple of four -- and whether the tab under it is partly consumed. find sets the next character that is
    no space or tab (nns), its column and the indentation to it from the cursor, and whether the rest of the line is
    blank, scanning each run of spaces and tabs once, so a line costs its length however many containers it passes;
    each character a scan reads, the one it stops at included, counts one of its model's steps."""

    def __init__(self, s, blocks):
        self.blocks = blocks
        self.s, self.off, self.col, self.partial = s, 0, 0, False
        self.nns = self.nnscol = self.indent = 0
        self.blank = True
        self._run = (-1, -1, 0)  # the run last scanned: its first offset, its end, the column at its end

    def peek(self, i):
        return self.s[i] if 0 <= i < len(self.s) else ""

    def find(self):
        start, end, endcol = self._run
        if not (start <= self.off <= end):
            # a new run, scanned once from the cursor to its first character that is no space or tab: columns are
            # counted from the line's start, so its end and that end's column hold for every cursor inside it
            s, i, cols = self.s, self.off, self.col
            if self.partial:  # the tab under the cursor, partly consumed: its remaining columns
                cols = self.col + (4 - self.col % 4)
                i += 1
            while i < len(s):
                c = s[i]
                if c == " ":
                    cols += 1
                elif c == "\t":
                    cols += 4 - cols % 4
                else:
                    break
                i += 1
            self.blocks.steps += i - self.off + 1  # the characters this scan read, and its end
            self._run = (self.off, i, cols)
            end, endcol = i, cols
        self.blank = end >= len(self.s)
        self.nns, self.nnscol, self.indent = end, endcol, endcol - self.col

    def adv_nns(self):
        self.off, self.col, self.partial = self.nns, self.nnscol, False

    def adv(self, count, columns):
        """Past `count` columns where `columns`, a tab counting the columns it has left and consumed in part where
        fewer are wanted, else past `count` characters, a tab whole."""
        s = self.s
        while count > 0 and self.off < len(s):
            if s[self.off] == "\t":
                to_tab = 4 - self.col % 4
                if columns:
                    self.partial = to_tab > count
                    k = count if to_tab > count else to_tab
                    self.col += k
                    if not self.partial:
                        self.off += 1
                    count -= k
                else:
                    self.partial = False
                    self.col += to_tab
                    self.off += 1
                    count -= 1
            else:
                self.partial = False
                self.off += 1
                self.col += 1
                count -= 1


def _rd_break_from(s):
    """The first offset from which the rest of `s` could be a thematic break: the start of the longest tail of `s`
    made of one of *, - and _ and of spaces and tabs alone, len(s) where none is. RN_BREAK_RE can match only there,
    so a line of many list item markers is tested for a break once, not once for each marker."""
    i = len(s)
    ch = None
    while i > 0:
        c = s[i - 1]
        if c in " \t":
            i -= 1
            continue
        if c in "*-_" and (ch is None or c == ch):
            ch = c
            i -= 1
            continue
        break
    return i


def _rd_marker(cur, s, ckind):
    """A list item's marker at the cursor's next character that is no space or tab, past at most three columns: (its
    list's kind, ("bullet", -, + or *) or ("ordered", . or )), and the item's content column counted from its
    container's content -- the marker's own indentation, plus its width, plus the 1 to 4 columns of spaces and tabs
    after it, or plus 1 where 5 or more follow or none do, the item empty on its line), the cursor moved past the
    marker and those columns; None where no item opens there: the marker followed by no space, tab or line's end,
    and, where it would interrupt a paragraph (`ckind` "para"), an empty item or an ordered one not numbered 1."""
    if cur.indent >= 4:
        return None
    pos = cur.nns
    if s[pos] in "-+*":
        kind, w = ("bullet", s[pos]), 1
    else:
        m = RN_ORDERED_RE.match(s, pos)
        if not m or (ckind == "para" and int(m.group(1)) != 1):
            return None
        kind, w = ("ordered", m.group(2)), m.end() - pos
    nxt = s[pos + w] if pos + w < len(s) else ""
    if nxt not in ("", " ", "\t"):
        return None
    if ckind == "para" and RN_BLANK_REST_RE.match(s, pos + w):
        return None  # an empty item interrupts no paragraph
    offset = cur.indent
    cur.adv_nns()
    cur.adv(w, True)
    start_col, start_off, start_partial = cur.col, cur.off, cur.partial
    while True:
        cur.adv(1, True)
        if not (cur.col - start_col < 5 and cur.peek(cur.off) in (" ", "\t")):
            break
    blank_item = cur.off >= len(s)
    spaces = cur.col - start_col
    if spaces >= 5 or spaces < 1 or blank_item:
        pad = w + 1
        cur.col, cur.off, cur.partial = start_col, start_off, start_partial
        if cur.peek(cur.off) in (" ", "\t"):
            cur.adv(1, True)
    else:
        pad = w + spaces
    return kind, offset + pad


def _rd_indent(text):
    """The columns of a line's indentation, its leading spaces and tabs, a tab to the next multiple of four."""
    cols = 0
    for c in text:
        if c == " ":
            cols += 1
        elif c == "\t":
            cols += 4 - cols % 4
        else:
            break
    return cols


class _RdBlocks:
    """A section's lines in CommonMark 0.31.2's block structure, the spec's appendix as commonmark.js 0.31.2 reads
    it, one line at a time (F9-D1): `stack`, the open containers from the section's top level down -- ["quote"],
    ["list", its kind] and ["item", its content column counted from its container's content, whether it holds a block
    yet] --, and `leaf`, the deepest one's open leaf: None, ["para"], ["fence", its character, its run's length, its
    first line], ["code", its first line] or ["html", its type, 1 to 7, its end condition or None, its first line].
    `quote` is the index in `stack` of the outermost open block quote, or None, and `quotes` that of every open block
    quote, outermost first; `dropped`, after a line, the first line of a raw HTML block of type 1 or 3 to 5 that the
    line ended, closing its container, before its end condition, else None. Linear, and never recursive: a blank line
    touches no container but the outermost open block quote and the deepest open list item, and a line blank past the
    containers it has continued none but the next open block quote below them and that item; every pattern is
    matched at an offset into the line, past an indentation counted in columns, never " {0,3}" applied to the raw
    line, since a tab a container's marker consumes in part leaves columns no space pattern counts; and a line's text
    is copied out by _cut alone, which counts what it copies. `steps` counts its work: one a line; one an open
    container a line that is not blank tries to continue, the first it fails included; one more on a blank line or
    on a line blank past the containers it has continued; one a pass of the block-start loop; one a character each
    cursor scan reads, the one it stops at included; and one a character a line's text is copied out."""

    def __init__(self):
        self.stack, self.leaf = [], None
        self.quote = None
        self.quotes = []
        self.dropped = None
        self.steps = 0

    def _cut(self, s, i):
        self.steps += max(0, len(s) - i)
        return s[i:]

    def _truncate(self, k):
        del self.stack[k:]
        if self.quote is not None and self.quote >= k:
            self.quote = None
        while self.quotes and self.quotes[-1] >= k:
            self.quotes.pop()

    def _push(self, block):
        if block[0] == "quote" and self.quote is None:
            self.quote = len(self.stack)
        if block[0] == "quote":
            self.quotes.append(len(self.stack))
        self.stack.append(block)

    def _html(self, s, pos):
        """(type, end condition or None) of the raw HTML block opening at s[pos], past its indentation, type 2 a
        comment; None where none opens there."""
        if RN_COMMENT_RE.match(s, pos):
            return 2, RN_COMMENT_END_RE
        for t, (start, end) in zip((1, 3, 4, 5, 6), RN_HTML_STARTS):
            if start.match(s, pos):
                return t, end
        if RN_HTML_TAG_RE.fullmatch(s, pos):
            return 7, None
        return None

    def step(self, n, text):
        """Line n, `text`: the model moved past it, and the line's reading, a dict -- "depth", the containers holding
        its block, and "kind": "blank"; "marker", a line of container markers alone; "para"; "lazy", a paragraph's
        lazy continuation line; "code"; "fence-open", "fence-in" and "fence-close"; "heading", with its "level" and
        "rest"; "setext"; "break"; "html-open", a raw HTML block's first line, with its "type", its "rest" and
        "body", the line from the block's <, its "indent" and whether it "closed" on that line; or "html-in", a later
        line of one, with its "type", its "first" line, its "rest", past its containers' markers, and "body", past
        its indentation too, its "indent" and whether it "closed" the block."""
        s = text
        self.steps += 1
        self.dropped = None
        stack = self.stack
        cur = _RdLine(s, self)
        cur.find()
        if cur.blank:
            # A blank line continues every container but a block quote and an item that holds no block yet. Only the
            # deepest open item can hold none (a container opened inside an item is a block it holds), so the
            # containers continued run to the outermost quote, or to that item: nothing else is walked.
            matched = len(stack)
            if self.quote is not None:
                matched = self.quote
            if stack and stack[-1][0] == "item" and not stack[-1][2]:
                matched = min(matched, len(stack) - 1)
            self.steps += 1
        else:
            matched = 0
            q = 0  # the open block quotes this line has continued: quotes[q] is the next one below them
            for b in stack:
                self.steps += 1
                cur.find()
                if cur.blank:
                    # the line is blank past the containers it has continued: to the rest, a blank line, which
                    # continues them down to the next open block quote, or to the deepest item where it holds no block
                    self.steps += 1
                    matched = self.quotes[q] if q < len(self.quotes) else len(stack)
                    if stack[-1][0] == "item" and not stack[-1][2]:
                        matched = min(matched, len(stack) - 1)
                    break
                if b[0] == "quote":
                    if cur.indent <= 3 and cur.peek(cur.nns) == ">":
                        cur.adv_nns()
                        q += 1
                        cur.adv(1, False)
                        if cur.peek(cur.off) in (" ", "\t"):
                            cur.adv(1, True)
                    else:
                        break
                elif b[0] == "item":
                    if cur.indent >= b[1]:
                        cur.adv(b[1], True)
                    else:
                        break
                matched += 1
        all_matched = matched == len(stack)
        leaf = self.leaf
        if not all_matched and leaf is not None and leaf[0] == "html" and leaf[1] in (1, 3, 4, 5):
            self.dropped = leaf[3]  # its container ends it before its end condition
        para_ok = False
        if all_matched and leaf is not None:
            cur.find()
            k = leaf[0]
            if k == "fence":
                m = RN_FENCE_END_RE.fullmatch(s, cur.nns) if cur.indent <= 3 else None
                if m and m.group(1)[0] == leaf[1] and len(m.group(1)) >= leaf[2]:
                    self.leaf = None
                    return {"depth": len(stack), "kind": "fence-close"}
                return {"depth": len(stack), "kind": "fence-in"}
            if k == "code":
                if cur.indent >= 4 or cur.blank:
                    return {"depth": len(stack), "kind": "code"}
            elif k == "html":
                if not (cur.blank and leaf[1] in (6, 7)):
                    t, first = leaf[1], leaf[3]
                    if leaf[2] is not None and leaf[2].search(s, cur.off):
                        self.leaf = None
                    return {"depth": len(stack), "kind": "html-in", "type": t, "rest": self._cut(s, cur.off),
                            "first": first, "closed": self.leaf is None, "indent": cur.indent,
                            "body": self._cut(s, cur.nns)}
            elif k == "para":
                para_ok = not cur.blank
        ckind = "para" if para_ok else (stack[matched - 1][0] if matched else "document")
        tip_para = leaf is not None and leaf[0] == "para"
        started = False  # a block start fired: the containers the line did not continue are closed
        result = None
        brk = None

        def close():
            nonlocal started
            if not started:
                self._truncate(matched)
                self.leaf = None
                started = True

        def child():  # a block other than an item added to the deepest container: a list holds items alone, so one
            # open there closes, and an item holds a block
            if stack and stack[-1][0] == "list":
                self._truncate(len(stack) - 1)
            if stack and stack[-1][0] == "item":
                stack[-1][2] = True

        while True:
            self.steps += 1
            cur.find()
            pos = cur.nns
            indented = cur.indent >= 4
            if not indented and (cur.blank or s[pos] not in RN_OPENERS):
                break
            if not indented and s[pos] == ">":
                cur.adv_nns()
                cur.adv(1, False)
                if cur.peek(cur.off) in (" ", "\t"):
                    cur.adv(1, True)
                close()
                child()
                self._push(["quote"])
                ckind, tip_para = "quote", False
                continue
            heading = RN_HEADING_RE.match(s, pos) if not indented else None
            if heading:
                close()
                child()
                result = {"kind": "heading", "level": len(heading.group(1)), "rest": self._cut(s, pos)}
                break
            m = RN_FENCE_RE.fullmatch(s, pos) if not indented and s[pos] in "`~" else None
            if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
                close()
                child()
                self.leaf = ["fence", m.group(1)[0], len(m.group(1)), n]
                result = {"kind": "fence-open"}
                break
            if not indented and s[pos] == "<":
                h = self._html(s, pos)
                # type 7 neither interrupts a paragraph nor opens on a lazy line
                if h and (h[0] < 7 or (ckind != "para" and not (not all_matched and not cur.blank and tip_para))):
                    close()
                    child()
                    t, end = h
                    closed = end is not None and bool(end.search(s, pos))
                    self.leaf = None if closed else ["html", t, end, n]
                    rest = self._cut(s, pos)
                    result = {"kind": "html-open", "type": t, "rest": rest, "closed": closed, "indent": cur.indent,
                              "body": rest}
                    break
            if not indented and ckind == "para" and s[pos] in "=-" and RN_SETEXT_RE.fullmatch(s, pos):
                close()
                result = {"kind": "setext"}
                break
            if not indented and s[pos] in "*-_":
                if brk is None:
                    brk = _rd_break_from(s)
                if pos >= brk and RN_BREAK_RE.fullmatch(s, pos):
                    close()
                    child()
                    result = {"kind": "break"}
                    break
            if not indented:
                item = _rd_marker(cur, s, ckind)
                if item is not None:
                    kind, need = item
                    close()
                    if not (stack and stack[-1][0] == "list" and stack[-1][1] == kind):
                        child()  # a list of another kind closes
                        self._push(["list", kind])
                    self._push(["item", need, False])
                    ckind, tip_para = "item", False
                    continue
            if indented and not tip_para and not cur.blank:
                close()
                child()
                self.leaf = ["code", n]
                result = {"kind": "code"}
                break
            break
        if result is not None:
            result["depth"] = len(stack)
            return result
        if not started and not all_matched and not cur.blank and tip_para:
            return {"depth": len(stack), "kind": "lazy"}  # a lazy continuation line: no block is closed
        if not started:  # the containers the line did not continue close; a paragraph it continued stays open
            keep_leaf = para_ok and all_matched
            self._truncate(matched)
            if not keep_leaf:
                self.leaf = None
        cur.find()
        if cur.blank:
            return {"depth": len(stack), "kind": "blank" if not started else "marker"}
        if self.leaf is not None and self.leaf[0] == "para":
            return {"depth": len(stack), "kind": "para"}
        child()
        self.leaf = ["para"]
        return {"depth": len(stack), "kind": "para"}

    def tail(self):
        """The state the lines so far leave for a line one blank line later (F9-D4): ("fence",), where a fence is open
        inside a list item and no block quote is, the blank line being the fence's text; else ("list", the outermost
        open list's kind, its open item's content column where that item holds a block, else None), where the
        outermost open container is a list; ("code",), where no container is open and indented code is; and None
        otherwise. It reads no more of the stack than its first two entries."""
        st = self.stack
        if st and self.quote is None and self.leaf is not None and self.leaf[0] == "fence":
            return ("fence",)
        if st and st[0][0] == "list":
            col = st[1][1] if len(st) > 1 and st[1][0] == "item" and st[1][2] else None
            return ("list", st[0][1], col)
        if not st and self.leaf is not None and self.leaf[0] == "code":
            return ("code",)
        return None


def _rd_outline(data, heads=None):
    """A drafts file read in release-notes' outline (the docstring's release-drafts paragraph): ({each version
    heading it holds, in first-appearance order: an array('q') of its sections, under every part it heads, in file
    order, each three numbers -- its name's place in RN_SECTIONS, the offset of its first line, the offset after its
    last -- or () where it heads none}, the level-1 headings it counts in outside_class). Each line is read once and
    none is held, and a repeated heading adds nothing but its sections' spans, which _rd_drafts reads again. Every
    line of a section passes through _rd_tag, a fresh _RdBlocks at each ## heading, so only a heading it reads at the
    section's top level is one of the outline's. `heads`, a list where it is given, takes the text of each heading
    counted in outside_class. A byte order mark is no part of line 1. _Outline at the first line out of the outline."""
    parts, version, sec, outside, blocks, in_part = {}, None, None, 0, None, False
    for n, (start, stop, text) in enumerate(_rd_lines(data), 1):
        text = text.removeprefix(NAV_BOM) if n == 1 else text
        if sec is not None and _rd_tag(n, text, blocks) != "heading":
            continue  # draft text, a scope comment's or a marker's line, or a line inside a container or a block
        heading = RN_HEADING_RE.match(text)
        if heading:
            level = len(heading.group(1))
            if level <= 2 and sec is not None:
                _rd_span(parts, version, sec, start)
                sec = None
            if level == 1:
                if n == 1 and text.startswith(RN_TITLE):
                    continue  # the file's title, set aside: no part opens
                v = _rd_heading_text(text, heading)
                in_part, version = True, None
                if v.isascii() and v.lower() == RN_UNRELEASED:
                    continue  # Unreleased's part: held to the outline, counted nowhere
                if VERSION_RE.fullmatch(v):
                    version = v
                    parts.setdefault(v, ())
                else:
                    outside += 1
                    if heads is not None:
                        heads.append(v)
                continue
            if not in_part:
                raise _Outline(n, "before-version")
            if level == 2:
                name = _rd_heading_text(text, heading)
                if name not in RN_SECTIONS:
                    raise _Outline(n, "section")
                sec, blocks = (RN_SECTIONS.index(name), stop), _RdBlocks()
                continue
            if sec is None:
                raise _Outline(n, "version-text")
            if level > 3:
                raise _Outline(n, "level")
            continue  # a draft's ### title: text of its section
        if sec is None:
            if not _rd_blank(text):
                raise _Outline(n, "conflict" if RN_CONFLICT_RE.match(text) else
                               "before-version" if not in_part else "version-text")
            continue
    if sec is not None:
        leaf = blocks.leaf
        if leaf is not None and leaf[0] == "html" and leaf[1] in (1, 3, 4, 5):  # it would run on into the page
            raise _Outline(leaf[3], "html")
        if leaf is not None and not blocks.stack:  # inside a container, a fence ends with it
            if leaf[0] == "html" and leaf[1] == 2:  # a scope comment or a marker, any other comment refused at it
                raise _Outline(leaf[3], "comment")
            if leaf[0] == "fence":
                raise _Outline(leaf[3], "fence")
        _rd_span(parts, version, sec, len(data))
    return parts, outside


def _rd_span(parts, version, sec, end):
    """A closed section, `sec` (its name's place, its first line's offset) up to `end`, added to `version`'s spans in
    `parts`, its array made at its first section; nothing where the part it lies in is no version heading's."""
    if version is not None:
        spans = parts[version]
        if not spans:
            spans = parts[version] = array.array("q")
        spans.extend((sec[0], sec[1], end))


def _rd_key(text):
    """A scope comment's key: the first word after its opening on its first line, up to any -->; None where none."""
    words = text[RN_SCOPE_RE.match(text).end():].split("-->", 1)[0].split()
    return words[0] if words else None


def _rd_draft(data, first, last):
    """A draft's bytes: data[first:last], given a \\n where its last line has none."""
    draft = data[first:last]
    return draft if draft.endswith(b"\n") else draft + b"\n"


def _rd_drafts(data, start, end):
    """The drafts of the section data[start:end] covers, each (key or None, bytes, head, tail), yielded in file order
    (F6-D3), its lines read once more by a fresh _RdBlocks, as _rd_outline reads them, and none held. A superseded
    note is left out from its marker -- one line, or a comment running to the line holding --> -- up to the next
    scope comment or marker, or the section's end; save that a scope comment it reaches from the marker's last line
    across blank lines alone is its own, left out with it, the note then running on past it to the next, and one it
    reaches across a line that is not blank ends the note, that scope comment's note standing. Each scope comment left
    opens a draft, its key the comment's, which runs to the next scope comment or marker, or the section's end, and
    the text before the first is a draft too, holding the legacy drafts that carry no scope line: each the span from
    its first line that is not blank to its last, its last line given a \\n where it has none, and a draft of blank
    lines alone none -- save one whose tail is a fence its list item leaves open, ("fence",), which runs on through
    the blank lines after that last line, up to the next scope comment, marker or the section's end, since they are
    that fence's text. head is the draft's first line's text, and tail _RdBlocks.tail() after its last line that is
    not blank (F9-D4). No line of a scope comment or a marker is in any; a line holding a whole HTML comment of any
    other kind is text like any other, as is each line of a raw HTML block of another kind."""
    blocks = _RdBlocks()
    live, key, first, last, upto = True, None, None, None, None  # the draft open: its key, its filled lines' span
    own = done = False  # in a superseded note: whether a scope comment may still be its own, and whether one was
    head = tail = None
    for n, (lo, hi, text) in enumerate(_rd_lines(data, start, end), 1):
        tag = _rd_tag(n, text, blocks)
        if tag == "comment":
            continue  # a comment's line after its first: a marker's own reach counts from its last line
        if tag == "scope" and not live and own and not done:
            own, done = False, True  # the superseded note's own scope comment, left out with it
        elif tag in ("superseded", "scope"):
            if live and first is not None:
                yield key, _rd_draft(data, first, upto if tail == ("fence",) else last), head, tail
            if tag == "superseded":
                live, own, done = False, True, False
            else:
                live, key, first, last = True, _rd_key(text), None, None
        elif not _rd_blank(text):
            if live:
                if first is None:
                    head = text
                first, last = lo if first is None else first, hi
                upto = hi
                tail = blocks.tail()
            else:
                own = False  # a line that is not blank: no scope comment after it is this note's own
        elif live and first is not None:
            upto = hi  # a blank line: a fence's text where the draft's tail is a fence
    if live and first is not None:
        yield key, _rd_draft(data, first, upto if tail == ("fence",) else last), head, tail


def _rd_joins(tail, head):
    """How a draft whose first line's text is `head` meets, one blank line later on the page, the draft before it in
    its section, whose tail is `tail` (F9-D4): "F" where `tail` is ("fence",), whatever `head` is -- None among them,
    the next section's heading --, since the blank line would be that fence's text; "J1" where `tail` is a list whose
    open item's content column is not None and `head` is indented, in columns, at least to it, so it would continue
    that item; "J2" where a fresh _RdBlocks stepped over `head` opens, as its outermost container, a list of `tail`'s
    kind, so it would continue that list; "J3" where `tail` is ("code",) and `head` is indented four columns or more,
    so it would continue that indented code; and None otherwise, and where `head` is None."""
    if tail is None:
        return None
    if tail[0] == "fence":
        return "F"
    if head is None:
        return None
    if tail[0] == "code":
        return "J3" if _rd_indent(head) >= 4 else None
    _, kind, col = tail
    if col is not None and _rd_indent(head) >= col:
        return "J1"
    blocks = _RdBlocks()
    blocks.step(1, head)
    if blocks.stack and blocks.stack[0][0] == "list" and blocks.stack[0][1] == kind:
        return "J2"
    return None


def _rd_entry(read, version):
    """(files, lacking, sections, keys_twice, body) for `version` -- None for none -- over `read`, each file read
    at the commit, in --path's order, and then those --find found, as (its path, its bytes, its parts) (F6-D3, R11): the
    files holding a version heading equal to it, every other file lacking it; each section's drafts, from each file,
    each of its parts under that heading and each of their sections of that name, in that order, each written into its
    section's body as it is read, no draft held apart; each key two or more drafts hold, in the key class, by first
    appearance in the body's order; and the body: each section in RN_SECTIONS' order that holds a draft, its heading `##
    <name>` and a \\n, a blank line before each but the first, then each of its drafts, a blank line before each, and
    after that blank line, before a draft _rd_joins finds would be read on inside what the draft before it in that
    section leaves open, the line <!-- --> and another blank line; and directly after a draft whose tail is a fence its
    list item leaves open, the line <!-- -->, before the next draft's blank line or, after a section's last draft, the
    next section's. Each section keeps its previous draft's tail across parts and files, a superseded note none."""
    files, lacking = [], []
    bodies, counts = [bytearray() for _ in RN_SECTIONS], [0] * len(RN_SECTIONS)
    tails = [None] * len(RN_SECTIONS)  # each section's last draft's tail, in the body's order
    keys = [{} for _ in RN_SECTIONS]  # each section's keys, in first-appearance order, with their counts
    for path, data, parts in read:
        if version not in parts:
            lacking.append(path)
            continue
        files.append(path)
        spans = parts[version]
        for i in range(0, len(spans), 3):
            k = spans[i]
            for key, draft, head, tail in _rd_drafts(data, spans[i + 1], spans[i + 2]):
                joins = _rd_joins(tails[k], head) if counts[k] else None
                if joins == "F":
                    bodies[k] += RN_SEPARATOR  # directly after the draft: a blank line would be its fence's text
                elif joins is not None:
                    bodies[k] += b"\n" + RN_SEPARATOR
                tails[k] = tail
                bodies[k] += b"\n"
                bodies[k] += draft
                counts[k] += 1
                if key is not None:
                    keys[k][key] = keys[k].get(key, 0) + 1
    totals = {}
    for k in range(len(RN_SECTIONS)):
        for key, count in keys[k].items():
            totals[key] = totals.get(key, 0) + count
    present = [k for k in range(len(RN_SECTIONS)) if counts[k]]
    for k in present[:-1]:  # a section's last draft, another section's heading one blank line after it
        if _rd_joins(tails[k], None) == "F":
            bodies[k] += RN_SEPARATOR
    out = []
    for k, name in enumerate(RN_SECTIONS):
        if counts[k]:
            out += ([b"\n"] if out else []) + [b"## " + name.encode("ascii") + b"\n", bodies[k]]
    return (files, lacking, dict(zip(RN_SECTIONS, counts)),
            [key for key, count in totals.items() if count > 1 and RN_KEY_RE.fullmatch(key)], b"".join(out))


def _rd_tree(specs, commit, path):
    """The commit's tree entry at `path`, (mode, type, object id, the path as the tree spells it), by `ls-tree` as moved
    reads a backlog's; None where it holds none, in either spelling (_tree_path). NotRun where git does not list it in
    its form. The path reaches git as its UTF-8 bytes, a literal pathspec, and as spelled (AS_SPELLED)."""
    def listed(at):
        r = _git(specs, "ls-tree", "-z", "--full-tree", commit, "--", b":(literal)" + at.encode("utf-8"),
                 settings=() if path.isascii() else AS_SPELLED)
        if r is None or r[0] != 0 or (r[1] and not r[1].endswith(b"\0")):
            raise NotRun(WHY_DRAFTS_TREE)
        entries = [LS_TREE_RE.fullmatch(record) for record in r[1].split(b"\0")[:-1]]
        if None in entries:
            raise NotRun(WHY_DRAFTS_TREE)
        return entries
    held, entries = path, listed(path)
    if not entries and not path.isascii():
        held = _tree_path(path, lambda folder: [
            m.group(4).rpartition(b"/")[2].decode("utf-8", "surrogateescape") for m in listed(folder)])
        entries = [] if held == path else listed(held)
    if len(entries) > 1 or any(m.group(4) != held.encode("utf-8") for m in entries):
        raise NotRun(WHY_DRAFTS_TREE)
    return (entries[0].group(1), entries[0].group(2), entries[0].group(3).decode("ascii"), held) if entries else None


def _rd_files(specs, commit):
    """Each regular file of the commit's specifications tree, (its path, as bytes, its object id), and each symbolic
    link in it, None in that id's place, in git's order, by one `ls-tree -r`. NotRun where git does not list the whole
    of it in its form: a folder the clone lacks fails the call, so a part of the tree is never read as the whole."""
    r = _git(specs, "ls-tree", "-r", "-z", "--full-tree", commit, "--", ":(literal)specifications/")
    if r is None or r[0] != 0 or (r[1] and not r[1].endswith(b"\0")):
        raise NotRun(WHY_DRAFTS_FIND)
    entries = [LS_TREE_RE.fullmatch(record) for record in r[1].split(b"\0")[:-1]]
    if any(m is None for m in entries):
        raise NotRun(WHY_DRAFTS_FIND)
    return [(m.group(4), m.group(3).decode("ascii") if m.group(1) in FILE_MODES else None) for m in entries
            if m.group(1) in FILE_MODES + (b"120000",) and m.group(2) == b"blob"]


def _rd_blob(specs, oid):
    """A candidate's bytes by its object id, or the word for why they are not read: too-large, sized first, or not-read
    where git does not give them, as in a clone that lacks the blob."""
    size = _blob_size(specs, oid)
    if size is not None and size > DRAFTS_FILE_CAP:
        return "too-large"
    data = None if size is None else _blob_bytes(specs, oid, size)
    return "not-read" if data is None else data


def _rd_candidates(files, named):
    """--find's candidates among `files`, a commit's files and links as _rd_files gives them: (rows, beyond), rows the
    (path, object id) of each release-notes.md under specifications/ in _release_path's class that `named`, the paths
    --path names as the commit spells them, does not hold, and beyond the object id of each outside that class, whose
    path is never printed (_rd_outside counts them)."""
    rows, beyond = [], []
    for raw, oid in files:
        if raw.startswith(b"specifications/") and raw.endswith(b"/release-notes.md"):
            path = raw.decode("utf-8", "replace")  # U+FFFD is in no class: a name that is not UTF-8 is outside it
            if not _release_path(path):
                beyond.append(oid)
            elif path not in named:
                rows.append((path, oid))
    return rows, beyond


def _rd_number(version):
    """A version less a v that opens it before a digit, the one text that # v2.4 and # 2.4 share."""
    return version[1:] if version[0] in "vV" and version[1:2].isdigit() else version


def _rd_holds(data, version):
    """Whether a file's bytes hold the version's number (_rd_number), which is ASCII: as it stands, or with NULs between
    its characters, as UTF-16 writes it -- such a file is no drafts file, and may hold a draft all the same."""
    text = _rd_number(version).encode("ascii")
    return text in data or (b"\0" in data and text in data.replace(b"\0", b""))


def _rd_holding(rows, read, version, room, parse=None):
    """--find's answer over its candidates, or over the files --path names, `rows` as (path, object id, or what `read`
    takes for one): (found, doubtful) -- found each one a heading of `version` stands in, as _rd_entry takes a file
    read, (path, bytes, parts); doubtful {"path", "reason"} for each that may hold a draft of it and is not read as one.
    `read(object id)` gives a candidate's bytes, or too-large or not-read, its reason then, whether or not it holds the
    version's number; link is the reason of one with no object id, a symbolic link; and so is too-large-total the reason
    of one longer than `room`, the bytes left for found files, which a found one alone uses up. Any other that does not
    hold that number (_rd_holds) is passed over. One that does, and that _rd_content refuses, has that refusal's reason;
    and one it reads, no heading of `version` in it, is passed over too, save where a level-1 heading outside the
    version class holds that number as one of its own, as # 2.4 — 2026-12-01 does for 2.4 and # 2.4.1 — 2026-12-20 does
    not, or a version heading is it but for a v, as v2.4 and 2.4 are to each other: heading, since its drafts are likely
    the version's, under a heading that is not it. `parse(object id, path, bytes)` gives what _rd_parsed does, for a
    caller that keeps it. It makes no git call."""
    found, doubtful, number = [], [], _rd_number(version)
    alone = re.compile(r"(?<![0-9])(?<![0-9]\.)" + re.escape(number) + r"(?![0-9]|\.[0-9])")  # 2.4, never in 2.4.1
    for path, oid in rows:
        data = "link" if oid is None else read(oid)
        reason = data if isinstance(data, str) else "too-large-total" if len(data) > room else None
        if reason is None:
            if not _rd_holds(data, version):
                continue
            got, heads = _rd_parsed(path, data) if parse is None else parse(oid, path, data)
            if not isinstance(got, dict):
                if version in got[0]:
                    found.append((path, data, got[0]))
                    room -= len(data)
                    continue
                if not (any(alone.search(head) for head in heads) or got[0].keys() & {number, "v" + number, "V" + number}):
                    continue
                reason = "heading"
            else:
                reason = got["reason"]
        doubtful.append({"path": path, "reason": reason})
    return found, doubtful


def _rd_outside(beyond, read, version):
    """How many of `beyond`, _rd_candidates' object ids of the files at a path never printed, may hold a draft of the
    version: their bytes hold its number (_rd_number), or `read` does not give them, or they are symbolic links."""
    count = 0
    for oid in beyond:  # one file's bytes held at a time
        data = "link" if oid is None else read(oid)
        count += isinstance(data, str) or _rd_holds(data, version)
    return count


def _rd_parsed(path, data):
    """(what _rd_content gives of a drafts file, the text of each heading _rd_outline counts in outside_class)."""
    heads = []
    return _rd_content(path, data, heads), heads


def _rd_content(path, data, heads=None):
    """A drafts file's bytes read: exit 3's object where they are not strict UTF-8 (not-utf8), hold a control
    character RN_CONTROL_RE names (control) or are out of the outline (outline); otherwise _rd_outline's answer, `heads`
    as it takes it."""
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return {"refused": "file", "path": path, "reason": "not-utf8"}
    if RN_CONTROL_RE.search(data):
        return {"refused": "file", "path": path, "reason": "control"}
    try:
        return _rd_outline(data, heads)
    except _Outline as o:
        return {"refused": "outline", "path": path, "line": o.line, "reason": o.reason}


def _rd_write(fd, data):
    """All of `data` written to the descriptor, then synced: release-drafts' one write, which --selftest wraps."""
    view = memoryview(data)
    while view:
        view = view[os.write(fd, view):]
    os.fsync(fd)


def _rd_fstat(fd):
    """os.fstat of the body's descriptor, whose device and inode tell a failed write's removal the file it made:
    release-drafts' one fstat, which --selftest wraps."""
    return os.fstat(fd)


def _create_at(dfd, base, data, mode, why):
    """The file `base` created in the open directory `dfd` holding `data`: exclusively, with `mode` less the umask,
    and through no link -- FileExistsError where any entry has its name at the create, a link naming nothing among
    them. A create failing otherwise, or a write after it, is NotRun(why), the file it made removed where `base`
    still names it, by the device and inode its descriptor gave -- a test that narrows the window in which another
    writer's file, renamed over it, could be removed, to the moment between the test and the removal, and does not
    close it -- and left where that descriptor gave none. release-drafts' --out, and release-page's page."""
    try:
        fd = os.open(base, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW, mode, dir_fd=dfd)
    except FileExistsError:
        raise
    except OSError:
        raise NotRun(why)
    made = None
    try:
        made = _rd_fstat(fd)
        _rd_write(fd, data)
    except OSError:
        with contextlib.suppress(OSError):
            now = os.stat(base, dir_fd=dfd, follow_symlinks=False)
            if made is not None and (now.st_dev, now.st_ino) == (made.st_dev, made.st_ino):
                os.unlink(base, dir_fd=dfd)
        raise NotRun(why)
    finally:
        with contextlib.suppress(OSError):
            os.close(fd)
    _IO["writes"] += 1
    _READS.clear()


def _rd_create(out, body):
    """--out created holding `body` by _create_at, mode 0600, relative to its parent's descriptor, opened without
    following a link -- NotRun(WHY_OUT) where any entry has its name at the create, and NotRun(WHY_BODY_WRITE) where
    the create or a write after it fails, the file removed as _create_at says; a caller never reads --out after an
    exit but 0."""
    dfd, base = _open_parent(out, WHY_OUT)
    try:
        _create_at(dfd, base, body, 0o600, WHY_BODY_WRITE)
    except FileExistsError:
        raise NotRun(WHY_OUT)
    finally:
        os.close(dfd)


def cmd_release_drafts(specs, commit, paths, title=None, index=None, out=None, find=False):
    _require_top(specs, WHY_SPECS_GIT, WHY_SPECS_TOP)
    r = _git(specs, "cat-file", "-e", commit + "^{commit}")
    if r is None:
        raise NotRun(WHY_SPECS_GIT)
    if r[0] != 0:
        raise NotRun(WHY_SPECS_COMMIT)
    absent, sized, total, names = [], [], 0, set()  # names: each file's path as the commit spells it
    for path in paths:  # every entry and size first, before any blob is read
        entry = _rd_tree(specs, commit, path)
        if entry is None or entry[3] in names:  # a file named in two spellings is read by the first
            absent.append(path)
            continue
        names.add(entry[3])
        if entry[0] not in FILE_MODES or entry[1] != b"blob":
            return 3, {"refused": "file", "path": path, "reason": "not-regular"}
        size = _blob_size(specs, entry[2])
        if size is None:
            raise NotRun(WHY_DRAFTS_BLOB)
        total += size
        if size > DRAFTS_FILE_CAP or total > DRAFTS_TOTAL_CAP:
            return 3, {"refused": "file", "path": path,
                       "reason": "too-large" if size > DRAFTS_FILE_CAP else "too-large-total"}
        sized.append((path, entry[2], size))
    read, outside, parsed = [], 0, {}
    for path, oid, size in sized:
        data = _blob_bytes(specs, oid, size)
        if data is None:
            raise NotRun(WHY_DRAFTS_BLOB)
        got, _ = parsed[path] = _rd_parsed(path, data)
        if isinstance(got, dict):
            return 3, got
        read.append((path, data, got[0]))
        outside += got[1]
    more = {}
    if find:
        rows, beyond = _rd_candidates(_rd_files(specs, commit), names)
        found, doubtful = _rd_holding(rows, lambda oid: _rd_blob(specs, oid), title, DRAFTS_TOTAL_CAP - total)
        held = {path: data for path, data, _ in read}  # each read as drafts, so heading is the one doubt there can be
        _, near = _rd_holding(zip(held, held), held.get, title, DRAFTS_TOTAL_CAP, lambda _, path, data: parsed[path])
        more = {"found": [path for path, _, _ in found], "doubtful": near + doubtful,
                "outside": _rd_outside(beyond, lambda oid: _rd_blob(specs, oid), title)}
        read += found  # from here on, each is read as if --path had named it after the others
        outside += sum(_rd_outline(data)[1] for _, data, _ in found)
    versions, places = [], {}  # places: each heading's 1-based place in versions
    for path, _, parts in read:
        for v in parts:
            if v not in places:
                places[v] = len(versions) + 1
                versions.append({"heading": v, "files": [path]})
            elif versions[places[v] - 1]["files"][-1] != path:
                versions[places[v] - 1]["files"].append(path)
    if index is not None:
        if index > len(versions):
            raise NotRun(WHY_VERSION_PAST)
        files, lacking, sections, twice, body = _rd_entry(read, versions[index - 1]["heading"])
        _rd_create(out, body)
        return 0, {"version_index": index, "files": files, "lacking": lacking, "sections": sections,
                   "keys_twice": twice, "sha256": hashlib.sha256(body).hexdigest()}
    obj = {"absent": absent, "outside_class": outside, "versions": versions}
    if title is not None:
        k = places.get(title)
        files, lacking, sections, twice, _ = _rd_entry(read, title if k is not None else None)
        major = MAJOR_RE.match(title)
        obj.update({"title_index": k, "files": files, "lacking": lacking, "sections": sections, "keys_twice": twice,
                    "major": major.group(1) if major else None}, **more)
    return 0, obj


# ---- release-page ----

class _Swapped(Exception):
    """A directory release-page made, or found made after its own test, is a link or no directory once opened, or,
    one it made, is not empty once opened."""


def _close_all(fds):
    for fd in fds:
        with contextlib.suppress(OSError):
            os.close(fd)


def _rp_text(item):
    """A backlog key's value's text as a one-line scalar, for release-page: a plain one's own, a quoted one's with its
    quotes and escapes read (_yaml_text); None where the key is absent, given twice, holds a block under it, or holds a
    flow collection, or a double-quoted escape YAML does not define."""
    if item is None or item.had_child or item.value.kind not in ("plain", "squote", "dquote"):
        return None
    return _yaml_text(item.value.kind, item.value.text)


def _rp_unit(top, uid, version):
    """(type, audience, visibility) of the one entry of the working backlog that --id names, each value's text as a
    one-line scalar (_rp_text) held to its class -- type and audience --status's class, visibility public or internal
    -- else NotRun(WHY_RP_UNIT); or a refusal word. unit where no entry, or two, hold --id, or where the entry names
    no one release surface: the one surface whose id is the text of its surface: and whose kind is release -- the
    entry naming none (null, ~ or empty), no surface or two of that id, or its kind absent, given twice or not release,
    among the causes. version where --version is not, whole, the text of that release surface's title -- absent, given
    twice or not a one-line scalar among the causes. A backlog out of shape
    is NotRun(WHY_WORKING_SHAPE)."""
    data, _ = _read_backlog(top)
    try:
        shape = read_shape(data)
    except Out:
        raise NotRun(WHY_WORKING_SHAPE)
    hits = [e for e in shape.entries if e.id == uid]
    if len(hits) != 1:
        return "unit"
    keys = hits[0].keys
    sid = _rp_text(keys.get("surface"))
    rows = [] if sid in (None, "") or sid in NULL_WORDS else [
        s for s in shape.surfaces if _rp_text(s.keys.get("id")) == sid]
    if len(rows) != 1 or _rp_text(rows[0].keys.get("kind")) != "release":
        return "unit"
    got = tuple(_rp_text(keys.get(k)) for k in ("type", "audience", "visibility"))
    if not (got[0] is not None and _status(got[0]) and got[1] is not None and _status(got[1])
            and got[2] in ("public", "internal")):
        raise NotRun(WHY_RP_UNIT)
    if _rp_text(rows[0].keys.get("title")) != version:
        return "version"
    return got


def _rp_marker():
    """The page-level marker evidence-contract section 3 gives, read from EC_PATH by EC_MARKER_PHRASE as
    backlog-run.md section 10.1's program reads it; None where the file cannot be read as UTF-8 text, gives none, or
    gives one holding a character X_RE names -- a line break or a bidirectional control among them -- which no line
    of a page may hold."""
    try:
        with open(EC_PATH, encoding="utf-8") as fh:
            text = fh.read()
    except (OSError, UnicodeDecodeError):
        return None
    _IO["reads"] += 1
    m = re.search(re.escape(EC_MARKER_PHRASE) + r"`(\[NEEDS CLARIFICATION: [^`]*\])`", text)
    return m.group(1) if m and X_RE.search(m.group(1)) is None else None


def _lstat_at(name, dfd):
    """os.lstat of `name` in the open directory `dfd`: release-page's lstat of each directory on the page's path and
    of each page its convention read reads, which --selftest wraps."""
    return os.stat(name, dir_fd=dfd, follow_symlinks=False)


def _rp_levels(top, segs):
    """Descriptors of <top>, then of each directory on `segs` -- the page's directories below <top>, outermost first
    -- that exists, up to the first that does not: each a directory by lstat, opened relative to its parent's
    descriptor without following a link, and the one that lstat saw, by device and inode, once open. None (place),
    every descriptor closed, where one is a link or anything but a directory, or is swapped for one, or for another
    directory, between the lstat and the open; NotRun(WHY_RP_DIR) where one cannot be read."""
    fds = []
    try:
        fds.append(os.open(top, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)))
        for seg in segs:
            try:
                st = _lstat_at(seg, fds[-1])
            except FileNotFoundError:
                break
            try:
                fd = os.open(seg, _DIR_FLAGS, dir_fd=fds[-1]) if stat.S_ISDIR(st.st_mode) else None
            except OSError as e:
                if e.errno not in (errno.ELOOP, errno.ENOTDIR, errno.ENOENT, errno.EMLINK):
                    raise
                fd = None
            if fd is None:
                _close_all(fds)
                return None
            fds.append(fd)
            fst = os.fstat(fd)
            if (fst.st_dev, fst.st_ino) != (st.st_dev, st.st_ino):
                _close_all(fds)
                return None
    except OSError:
        _close_all(fds)
        raise NotRun(WHY_RP_DIR)
    return fds


def _make_page_dir(name, dfd):
    """mkdir `name` in the open directory `dfd`, mode 0777 less the umask, as a repository's own directories are
    made: release-page's one mkdir, which --selftest wraps."""
    os.mkdir(name, 0o777, dir_fd=dfd)


def _rp_unmake(fds, segs, made):
    """Remove the directories this call made -- `made`, outermost first, each [its level, its device and inode, or
    None where it was not opened as made: a link, anything but a directory, or a directory that is not empty found at
    its name once made] -- deepest first, each only where its parent's descriptor still finds there, by device and
    inode, the directory it opened as made, and only where it is empty, rmdir refusing one that is not: a test that
    narrows the window in which another writer's directory, renamed over it, could be removed, to the moment between
    the test and the removal, and does not close it. Nor does it close the window between the mkdir and the open, in
    which an empty directory another writer put at the name is opened, held and removed as this call's. Whether every
    one was removed."""
    gone = True
    for level, devino in reversed(made):
        removed = False
        if devino is not None:
            with contextlib.suppress(OSError):
                st = os.stat(segs[level - 1], dir_fd=fds[level - 1], follow_symlinks=False)
                if (st.st_dev, st.st_ino) == devino:
                    os.rmdir(segs[level - 1], dir_fd=fds[level - 1])
                    removed = True
        gone = gone and removed
    return gone


def _rp_open_page(name, dfd):
    """A descriptor of the page `name` in the open directory `dfd`, read-only, opened without following a link and
    never waited on: the convention read's one open, which --selftest wraps."""
    return os.open(name, os.O_RDONLY | _NOFOLLOW | getattr(os, "O_NONBLOCK", 0), dir_fd=dfd)


def _rp_conv_page(dfd, name):
    """(published, meta) for one tracked page, `name` in the open directory `dfd`: a regular file by lstat, opened
    only then, without following a link and never waited on, and the one that lstat saw, by device and inode, once
    open -- a link, a FIFO, a device or anything else but a regular file never opened, and every page skipped so, or
    that cannot be read, giving (False, False); read to PAGE_CONV_BYTES, the line the cap cuts read as none, and taken
    only where its first line opens its frontmatter, a byte order mark before it allowed, and a closing line follows
    within its first PAGE_CONV_LINES lines. published where a line before the close is published: at column 0; meta
    where one is meta: at column 0 with no value but a comment, and its block -- the lines after it up to the next
    that is at column 0 and neither blank nor a comment -- holds content-type: at the column of its first key.
    Nothing of the page but those two answers is kept."""
    try:
        st = _lstat_at(name, dfd)
        fd = _rp_open_page(name, dfd) if stat.S_ISREG(st.st_mode) else None
    except OSError:
        return False, False
    if fd is None:
        return False, False
    chunks, left = [], PAGE_CONV_BYTES
    try:
        fst = os.fstat(fd)
        if not stat.S_ISREG(fst.st_mode) or (fst.st_dev, fst.st_ino) != (st.st_dev, st.st_ino):
            return False, False
        while left > 0:
            b = os.read(fd, left)
            if not b:
                break
            chunks.append(b)
            left -= len(b)
    except OSError:
        return False, False
    finally:
        os.close(fd)
    _IO["reads"] += 1
    lines = b"".join(chunks).split(b"\n")
    if left <= 0:
        lines.pop()  # the line the cap cut, read as none
    lines = lines[:PAGE_CONV_LINES]
    if not lines or PAGE_OPEN_RE.fullmatch(lines[0]) is None:
        return False, False
    published = meta = block = False
    child = None
    for line in lines[1:]:
        if PAGE_CLOSE_RE.fullmatch(line):
            return published, meta
        text = line[:-1] if line.endswith(b"\r") else line
        key = text.lstrip(b" ")
        if not key or key.startswith(b"#"):
            continue  # a blank line or a comment: no key, and no block's end
        indent = len(text) - len(key)
        if indent == 0:
            published = published or PAGE_PUBLISHED_RE.match(text) is not None
            block, child = PAGE_META_RE.fullmatch(text) is not None, None
        elif block:
            child = indent if child is None else child
            meta = meta or (indent == child and PAGE_TYPE_RE.match(key) is not None)
    return False, False


def _rp_conventions(top, root, dsegs, fds):
    """The convention read (R12): (published, meta), each true where some tracked Markdown page -- a path `git
    ls-files -z` lists under --root, ending .md -- of the page's directory, or, where it holds none, of the nearest
    directory above it within --root, carries it, read by _rp_conv_page: at most PAGE_CONV_PAGES pages, in the
    listing's order, each through the descriptor _rp_levels opened for its directory, so no directory on the way is a
    link. A directory the listing names that does not exist gives (False, False). NotRun(WHY_NAV_LIST) where git does
    not list the pages."""
    r = _git(top, "ls-files", "-z", "--", ":(literal)" + root)
    if r is None or r[0] != 0 or (r[1] and not r[1].endswith(b"\0")):
        raise NotRun(WHY_NAV_LIST)
    pages = {}
    for raw in r[1].split(b"\0")[:-1]:
        if raw.endswith(b".md"):
            head, _, name = raw.rpartition(b"/")
            pages.setdefault(head, []).append(name)
    floor = 0 if root == "." else root.count("/") + 1
    for level in range(len(dsegs), floor - 1, -1):
        names = pages.get("/".join(dsegs[:level]).encode("utf-8"))
        if names:
            if level >= len(fds):
                return False, False
            got = [_rp_conv_page(fds[level], name) for name in names[:PAGE_CONV_PAGES]]
            return any(g[0] for g in got), any(g[1] for g in got)
    return False, False


def _rp_order(version):
    """order: 1000000 - (minor x 1000 + patch) (F6-D5 step 5): minor and patch the leading ASCII digits of
    --version's second and third dot-separated parts, 0 where a part is absent or opens with no digit, each capped at
    999, so that within one major's directory a newer version sorts first."""
    parts = version.split(".")

    def lead(k):
        m = re.match(r"[0-9]+", parts[k], re.ASCII) if k < len(parts) else None
        return min(int(m.group(0)), 999) if m else 0
    return 1000000 - (lead(1) * 1000 + lead(2))


def _yaml_dq(text):
    """`text` as a YAML double-quoted scalar, \\ written \\\\ and " written \\" (UB section 3.3 step 2)."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _yaml_scalar(text, flow=False):
    """`text` as UB section 3.3 step 2 writes a YAML value: plain where a plain scalar holds it, else double-quoted
    (_yaml_dq) -- a value holding ': ' or ' #', opening with a YAML indicator, or, inside a flow mapping (`flow`),
    holding [, ], {, } or , -- and double-quoted too where a plain scalar would not hold it as this text: empty,
    opening or ending with a space, ending with a colon, or one YAML reads as no string (NON_STRING_RE), as an
    object id of digits alone would be. Every value release-page writes has passed a class test that holds no line
    break, control character or bidirectional control."""
    plain = (text != "" and text[0] not in YAML_INDICATORS and text[0] != " " and text[-1] not in ": "
             and ": " not in text and " #" not in text and not (flow and any(c in text for c in "[]{},"))
             and NON_STRING_RE.fullmatch(text) is None)
    return text if plain else _yaml_dq(text)


def _rp_drafts(body):
    """What a What's new page holds below its page-level marker's line for `body`, the bytes of its drafts: a blank line,
    the first of DRAFTS_KEPT, a blank line, the body, a blank line and the second; and nothing where it holds none."""
    if not body:
        return b""
    return b"\n%s\n\n%s\n%s\n" % (DRAFTS_KEPT[0], body if body.endswith(b"\n") else body + b"\n", DRAFTS_KEPT[1])


def _rp_bytes(version, kind, audience, visibility, commit, paths, review_by, today, published, meta, order, marker,
              body):
    """The page (F6-D5 step 5): its frontmatter, Exact copy F6's keys in their order -- title and description, each
    double-quoted; type, audience and visibility; evidence:, one flow mapping per path; review_by; published and meta
    only by the convention read; order only under --order -- each other value as _yaml_scalar writes it, the dates
    and the order plain; then a blank line; <!-- docs-visibility: internal --> and a blank line on an internal page;
    the page-level marker and a line feed; then, where the body holds any byte, the body's bytes between the two lines
    that keep Prettier off them (_rp_drafts)."""
    lines = ["---", "title: " + _yaml_dq(version), "description: " + _yaml_dq("What changed in %s." % version),
             "type: " + _yaml_scalar(kind), "audience: " + _yaml_scalar(audience),
             "visibility: " + _yaml_scalar(visibility), "evidence:"]
    lines += ["  - { kind: artifact, path: %s, ref: %s }" % (_yaml_scalar(p, True), _yaml_scalar(commit, True))
              for p in paths]
    lines.append("review_by: " + review_by)
    lines += ["published: " + today] if published else []
    lines += ["meta:", "  content-type: release-notes"] if meta else []
    lines += ["order: %d" % order] if order is not None else []
    head = "\n".join(lines) + "\n---\n\n" + (VISIBILITY_MARKER + "\n\n" if visibility == "internal" else "") + marker
    return (head + "\n").encode("utf-8") + _rp_drafts(body)


def cmd_release_page(top, uid, root, page, version, commit, paths, review_by, today, body_path, sha, major):
    _require_top(top)
    body = _read_abs(body_path, PAGE_BODY_CAP, WHY_RP_BODY)
    if hashlib.sha256(body).hexdigest() != sha:
        return 3, {"refused": "hash"}
    marker = _rp_marker()
    if marker is None:
        return 3, {"refused": "marker"}
    unit = _rp_unit(top, uid, version)
    if isinstance(unit, str):
        return 3, {"refused": unit}
    kind, audience, visibility = unit
    if visibility == "internal" and not _nav_under(page, "internal" if root == "." else root + "/internal"):
        return 3, {"refused": "place"}  # an internal unit's page lies under <root>/internal/ (R28)
    segs = page.split("/")
    fds = _rp_levels(top, segs[:-1])
    if fds is None:
        return 3, {"refused": "place"}
    try:
        return _rp_write(top, fds, segs, root, version, (kind, audience, visibility), commit, paths, review_by, today,
                         marker, body, major)
    finally:
        _close_all(fds)


def _rp_write(top, fds, segs, root, version, unit, commit, paths, review_by, today, marker, body, major):
    """release-page from its containment's last test: `fds` the descriptors _rp_levels opened, which this appends
    each directory it makes to; every refusal decided before any directory is made, then each missing directory made
    one segment at a time, then the page created exclusively. A refusal after a directory was made removes what this
    call made (_rp_unmake), and is exit 3 only where every one was removed -- NotRun(WHY_RP_LEFT) otherwise -- as is
    a failed mkdir or write, each exit 2."""
    floor = 0 if root == "." else root.count("/") + 1
    if len(fds) <= floor:  # --root, or a directory on it, absent: no parent that exists lies inside <top>/<root>
        return 3, {"refused": "place"}
    order = None
    if major is not None:
        m = MAJOR_RE.match(version)
        if "/".join(segs[floor:-1]) != "whats-new/v" + major or m is None or m.group(1) != major:
            return 3, {"refused": "order"}
        order = _rp_order(version)
    if len(fds) == len(segs):  # the page's directory exists: any entry at the page's name is one this never replaces
        try:
            os.stat(segs[-1], dir_fd=fds[-1], follow_symlinks=False)
            return 3, {"refused": "exists"}
        except FileNotFoundError:
            pass
        except OSError:
            raise NotRun(WHY_RP_DIR)
    published, meta = _rp_conventions(top, root, segs[:-1], fds)
    data = _rp_bytes(version, *unit, commit, paths, review_by, today, published, meta, order, marker, body)
    made = []
    try:
        for level in range(len(fds), len(segs)):
            name = segs[level - 1]
            try:
                _make_page_dir(name, fds[level - 1])
                made.append([level, None])
            except FileExistsError:
                pass  # another writer made it after the test: opened below, a real directory, or place
            try:
                fds.append(os.open(name, _DIR_FLAGS, dir_fd=fds[level - 1]))
            except OSError:
                raise _Swapped()
            if made and made[-1][0] == level:
                if os.listdir(fds[-1]):  # another writer's, swapped in, or the one just made with their entry in it
                    raise _Swapped()
                st = os.fstat(fds[-1])
                made[-1][1] = (st.st_dev, st.st_ino)
        _create_at(fds[-1], segs[-1], data, 0o666, WHY_RP_WRITE)
    except (FileExistsError, _Swapped) as e:
        if not _rp_unmake(fds, segs, made):
            raise NotRun(WHY_RP_LEFT)
        return 3, {"refused": "exists" if isinstance(e, FileExistsError) else "place"}
    except (OSError, NotRun) as e:
        if not _rp_unmake(fds, segs, made):
            raise NotRun(WHY_RP_LEFT)
        raise NotRun(e.args[0] if isinstance(e, NotRun) else WHY_RP_DIR)
    return 0, {"page": "/".join(segs), "sha256": hashlib.sha256(data).hexdigest(), "published": published,
               "meta": meta, "order": order, "created_dirs": ["/".join(segs[:level]) for level, _ in made]}


# ---- the command line ----

class _Parser(argparse.ArgumentParser):
    """argparse, whose refusal is the one fixed usage line: its own message can echo an argument."""

    def error(self, message):
        raise NotRun(WHY_USAGE)


def _unit_id(s):
    return UNIT_ID_RE.fullmatch(s) is not None


def _status(s):
    """The status class, less the words YAML reads as something other than a string: --status, --from and --block."""
    return STATUS_RE.fullmatch(s) is not None and s not in STATUS_RESERVED


def _walkthrough(s):
    """The unit-id class, less every value YAML reads, written plain, as something other than a string, and a few
    spellings of digits, _ and . that YAML reads as strings: --walkthrough."""
    return _unit_id(s) and NON_STRING_RE.fullmatch(s) is None


def _page_path(s):
    """backlog-run.md section 3's page-path class: PAGE_PATH_RE, with no empty segment and no segment that opens with
    ., . and .. among them -- the class program's page-path, which --selftest holds to the same answers."""
    return PAGE_PATH_RE.fullmatch(s) is not None and all(seg != "" and not seg.startswith(".") for seg in s.split("/"))


def _stamp_page(s):
    """A stamp's page, and walk-stamp's --page: the page-path class, at most STAMP_PAGE_CAP bytes, so walk-check never
    prints a longer one."""
    return _page_path(s) and len(s) <= STAMP_PAGE_CAP  # the class is ASCII: a character is a byte


def _args(argv):
    """(the subcommand's function, its arguments), every flag checked; NotRun names the first that fails, and nothing
    is read or run before every flag has passed."""
    # argparse takes --name=value as the flag and its value, and the last of a repeated flag, so a value a caller
    # lets through after its own could replace it. A value is always its own argument, and never opens with -.
    if any(t.startswith("--") and "=" in t for t in argv) or any(argv.count(f) > 1 for f in SINGLE_FLAGS):
        raise NotRun(WHY_USAGE)
    ap = _Parser(prog="backlog-lines.py", add_help=False, allow_abbrev=False)
    sub = ap.add_subparsers(dest="verb")
    cp = sub.add_parser("check", add_help=False, allow_abbrev=False)
    cp.add_argument("--repo")
    mp = sub.add_parser("moved", add_help=False, allow_abbrev=False)
    mp.add_argument("--repo")
    mp.add_argument("--base")
    mp.add_argument("--id", action="append")
    mp.add_argument("--own-moves", action="store_true")
    mp.add_argument("--records", action="store_true")
    kp = sub.add_parser("reason-marks", add_help=False, allow_abbrev=False)
    kp.add_argument("--repo")
    kp.add_argument("--id", action="append")
    ep = sub.add_parser("edit", add_help=False, allow_abbrev=False)
    ep.add_argument("--repo")
    ep.add_argument("--id", action="append")
    ep.add_argument("--status")
    ep.add_argument("--page-path")
    ep.add_argument("--from", dest="from_status")
    ep.add_argument("--walkthrough")
    ep.add_argument("--block")
    ep.add_argument("--clear-stale-reason", action="store_true")
    xp = sub.add_parser("export", add_help=False, allow_abbrev=False)
    xp.add_argument("--repo")
    xp.add_argument("--commit")
    xp.add_argument("--out")
    xp.add_argument("--manifest")
    xp.add_argument("--whole", action="store_true")
    xp.add_argument("--path", action="append")
    xp.add_argument("--omit", action="append")
    lp = sub.add_parser("align", add_help=False, allow_abbrev=False)
    lp.add_argument("--repo")
    lp.add_argument("--right")
    lp.add_argument("--left")
    lp.add_argument("--left-record", dest="left_record")
    lp.add_argument("--id", action="append")
    for verb, flags in WALK_FLAGS.items():
        wp = sub.add_parser(verb, add_help=False, allow_abbrev=False)
        wp.add_argument("--repo")
        wp.add_argument("--id", action="append")
        for flag in flags:
            wp.add_argument(flag, dest=flag[2:] + "_arg")
        for flag in WALK_CHOICE.get(verb, ()):
            wp.add_argument(flag, dest=flag[2:] + "_arg")
        if verb == "walk-attest":
            wp.add_argument("--prune", action="store_true")
        if verb in RECORD_FLAGS:
            wp.add_argument("--record", action="store_true")
            for flag in RECORD_FLAGS[verb]:
                wp.add_argument(flag, dest=flag[2:] + "_arg")
    tp = sub.add_parser("nav-test", add_help=False, allow_abbrev=False)
    np = sub.add_parser("nav-added", add_help=False, allow_abbrev=False)
    for nav in (tp, np):
        for flag in ("--repo", "--file", "--page", "--root", "--row"):
            nav.add_argument(flag)
    tp.add_argument("--internal", action="store_true")
    np.add_argument("--copy")
    ip = sub.add_parser("id-class", add_help=False, allow_abbrev=False)
    ip.add_argument("--id", action="append")
    yp = sub.add_parser("in-the-way", add_help=False, allow_abbrev=False)
    yp.add_argument("--repo")
    yp.add_argument("--ref")
    rp = sub.add_parser("release-drafts", add_help=False, allow_abbrev=False)
    for flag in ("--specs", "--commit", "--title", "--version-index", "--out"):
        rp.add_argument(flag)
    rp.add_argument("--path", action="append")
    rp.add_argument("--find", action="store_true")
    gp = sub.add_parser("release-page", add_help=False, allow_abbrev=False)
    for flag in ("--repo", "--root", "--page", "--version", "--commit", "--review-by", "--today", "--body", "--sha256",
                 "--major"):
        gp.add_argument(flag)
    for flag in ("--id", "--path"):
        gp.add_argument(flag, action="append")
    gp.add_argument("--order", action="store_true")
    a = ap.parse_args(argv)
    if a.verb == "id-class":  # tests its --id, reading and running nothing
        if not a.id or len(a.id) != 1:
            raise NotRun(WHY_USAGE)
        return cmd_id_class, (a.id[0],)
    if a.verb == "release-drafts":  # takes --specs, not --repo
        return _rd_args(a)
    if a.verb == "release-page":  # its arguments read as UTF-8 before their class tests, an exit 3 among their ends
        return _rp_args(a)
    if a.verb not in ("check", "moved", "reason-marks", "edit", "export", "align", "in-the-way") + tuple(WALK_FLAGS) + NAV_VERBS or not a.repo:
        raise NotRun(WHY_USAGE)
    if a.verb in WALK_FLAGS:
        return _walk_args(a)
    if a.verb in NAV_VERBS:
        return _nav_args(a)
    if a.verb == "check":
        checks = []
    elif a.verb == "moved":
        if a.base is None or not a.id:
            raise NotRun(WHY_USAGE)
        checks = [(all(_unit_id(i) for i in a.id), WHY_ID), (BRANCH_RE.fullmatch(a.base) is not None, WHY_BASE)]
    elif a.verb == "in-the-way":
        if a.ref is None:
            raise NotRun(WHY_USAGE)
        checks = [(a.ref.startswith("refs/") and BRANCH_RE.fullmatch(a.ref) is not None, WHY_REF)]
    elif a.verb == "reason-marks":
        checks = [(all(_unit_id(i) for i in a.id or ()), WHY_ID)]
    elif a.verb == "edit":
        if a.status is None or not a.id or len(a.id) != 1:
            raise NotRun(WHY_USAGE)
        checks = [(_unit_id(a.id[0]), WHY_ID),
                  (_status(a.status), WHY_STATUS),
                  (a.page_path is None or _page_path(a.page_path), WHY_PAGE_PATH),
                  (a.from_status is None or _status(a.from_status), WHY_FROM),
                  (a.walkthrough is None or a.walkthrough == "null" or _walkthrough(a.walkthrough),
                   WHY_WALKTHROUGH),
                  (a.block is None or _status(a.block), WHY_BLOCK)]
    elif a.verb == "align":  # --right, and exactly one of --left and --left-record; --id with --left alone, once
        if a.right is None or (a.left is None) == (a.left_record is None) or (
                a.id is not None and (a.left is None or len(a.id) != 1)):
            raise NotRun(WHY_USAGE)
        checks = [(_abs_path(a.right), WHY_RIGHT_PATH),
                  (a.left is None or _abs_path(a.left), WHY_LEFT_PATH),
                  (a.left_record is None or _unit_id(a.left_record), WHY_LEFT_RECORD),
                  (a.id is None or _unit_id(a.id[0]), WHY_ID)]
    else:
        if a.commit is None or a.out is None or a.manifest is None or not (a.whole or a.path):
            raise NotRun(WHY_USAGE)
        checks = [(_abs_path(a.repo), WHY_REPO_ABS),
                  (OBJECT_ID_RE.fullmatch(a.commit) is not None, WHY_COMMIT),
                  (_abs_path(a.out), WHY_OUT),
                  (_abs_path(a.manifest), WHY_MANIFEST),
                  (all(_rel_path(p) for p in a.path or ()), WHY_PATH),
                  (all(_rel_path(o) and _omit_segs(o) for o in a.omit or ()), WHY_OMIT)]
    for ok, why in checks:
        if not ok:
            raise NotRun(why)
    if not os.path.isdir(a.repo):
        raise NotRun(WHY_REPO)
    if a.verb == "check":
        return cmd_check, (a.repo, True)
    if a.verb == "moved":
        return cmd_moved, (a.repo, a.base, list(dict.fromkeys(a.id)), a.own_moves, a.records)
    if a.verb == "in-the-way":
        return cmd_in_the_way, (a.repo, a.ref)
    if a.verb == "reason-marks":
        return cmd_reason_marks, (a.repo, a.id)
    if a.verb == "edit":
        return cmd_edit, (a.repo, a.id[0], a.status, a.page_path, a.from_status, a.walkthrough, a.block,
                          a.clear_stale_reason)
    if a.verb == "align":
        return cmd_align, (a.repo, a.right, a.left, a.id[0] if a.id else None, a.left_record)
    _fresh(a.out, WHY_OUT)
    _fresh(a.manifest, WHY_MANIFEST)
    if _same_place(a.out, a.manifest):
        raise NotRun(WHY_MANIFEST)
    return cmd_export, (a.repo, a.commit, a.out, a.manifest, a.whole, list(dict.fromkeys(a.path or ())),
                        list(dict.fromkeys(a.omit or ())))


# Each walk verb's flags besides --repo and --id, every one required.
WALK_FLAGS = {"walk-check": (), "walk-stamp": ("--page", "--blob", "--at"), "walk-record": ("--answer",),
              "walk-new": ("--from",), "walk-append": ("--from",), "walk-retarget": (), "walk-remove": ("--n",),
              "walk-restore": ("--from", "--blob", "--was"), "walk-attest": (), "walk-mend": ()}
# The verbs that take one of two flags, or one optional flag: walk-record exactly one of --n and --attestation,
# walk-attest exactly one of --from and --keep, --keep with --prune and --from without it, and walk-check --claims
# without --record.
WALK_CHOICE = {"walk-check": ("--claims",), "walk-record": ("--n", "--attestation"),
               "walk-attest": ("--from", "--keep")}
# The verbs that take the bare --record, and the flags each takes only with it: --answer required under it.
RECORD_FLAGS = {"walk-check": ("--roles", "--covers"), "walk-new": ("--answer",),
                "walk-append": ("--answer", "--after"), "walk-mend": ()}


def _walk_args(a):
    """A walk verb's (function, arguments), every flag checked before anything is read."""
    got = {flag: getattr(a, flag[2:] + "_arg") for flag in WALK_FLAGS[a.verb]}
    if not a.id or len(a.id) != 1 or any(v is None for v in got.values()):
        raise NotRun(WHY_USAGE)
    record = getattr(a, "record", False)
    opt = {flag: getattr(a, flag[2:] + "_arg") for flag in RECORD_FLAGS.get(a.verb, ())}
    if (not record and any(v is not None for v in opt.values())) or (
            record and "--answer" in opt and opt["--answer"] is None):
        raise NotRun(WHY_USAGE)
    choice = {flag: getattr(a, flag[2:] + "_arg") for flag in WALK_CHOICE.get(a.verb, ())}
    given = [flag for flag, v in choice.items() if v is not None]
    if a.verb == "walk-check":
        if record and given:
            raise NotRun(WHY_USAGE)
    elif a.verb in WALK_CHOICE and (len(given) != 1 or (
            a.verb == "walk-attest" and a.prune != (given[0] == "--keep"))):
        raise NotRun(WHY_USAGE)
    wid = a.id[0]
    # walk-new writes the id plain, as edit writes --walkthrough, so it takes that class.
    checks = [(_walkthrough(wid), WHY_WALK_ID) if a.verb == "walk-new" else (_unit_id(wid), WHY_ID)]
    if a.verb == "walk-stamp":
        checks += [(_stamp_page(got["--page"]), WHY_PAGE), (OBJECT_ID_RE.fullmatch(got["--blob"]) is not None,
                                                          WHY_BLOB_ARG),
                   (STAMP_AT_RE.fullmatch(got["--at"]) is not None, WHY_AT)]
    elif a.verb == "walk-record":
        number, why = ((choice["--n"], WHY_N) if choice["--n"] is not None
                       else (choice["--attestation"], WHY_ATTESTATION))
        checks += [(STEP_N_RE.fullmatch(number) is not None, why), (_abs_path(got["--answer"]), WHY_ANSWER_PATH)]
    elif a.verb in ("walk-new", "walk-append"):
        checks.append((_abs_path(got["--from"]), WHY_STEPS_PATH))
    elif a.verb == "walk-attest":
        checks.append((_abs_path(choice["--from"]), WHY_STEPS_PATH) if choice["--from"] is not None else
                      (_abs_path(choice["--keep"]), WHY_KEEP_PATH))
    elif a.verb == "walk-check" and choice["--claims"] is not None:
        checks.append((_abs_path(choice["--claims"]), WHY_CLAIMS))
    elif a.verb == "walk-remove":
        checks.append((STEP_N_RE.fullmatch(got["--n"]) is not None, WHY_N))
    elif a.verb == "walk-restore":
        checks += [(_abs_path(got["--from"]), WHY_STEPS_PATH),
                   (OBJECT_ID_RE.fullmatch(got["--blob"]) is not None, WHY_BLOB_ARG),
                   (OBJECT_ID_RE.fullmatch(got["--was"]) is not None, WHY_WAS)]
    for flag, test, why in (("--answer", _abs_path, WHY_ANSWER_PATH), ("--after", STEP_N_RE.fullmatch, WHY_AFTER),
                            ("--roles", _abs_path, WHY_ROLES_PATH), ("--covers", _abs_path, WHY_COVERS_PATH)):
        if opt.get(flag) is not None:
            checks.append((bool(test(opt[flag])), why))
    for ok, why in checks:
        if not ok:
            raise NotRun(why)
    if not os.path.isdir(a.repo):
        raise NotRun(WHY_REPO)
    if choice.get("--claims") is not None:
        _fresh(choice["--claims"], WHY_CLAIMS)
    verb = {"walk-check": cmd_walk_check, "walk-stamp": cmd_walk_stamp, "walk-record": cmd_walk_record,
            "walk-new": cmd_walk_new, "walk-append": cmd_walk_append, "walk-retarget": cmd_walk_retarget,
            "walk-remove": cmd_walk_remove, "walk-restore": cmd_walk_restore, "walk-mend": cmd_walk_mend,
            "walk-attest": cmd_walk_attest if choice.get("--from") is not None else cmd_walk_prune}[a.verb]
    rest = {"walk-stamp": lambda: (got["--page"], got["--blob"], got["--at"]),
            "walk-record": lambda: ((int(choice["--n"]), got["--answer"]) if choice["--n"] is not None else
                                    (int(choice["--attestation"]), got["--answer"], True)),
            "walk-attest": lambda: (choice["--from"] if choice["--from"] is not None else choice["--keep"],),
            "walk-retarget": lambda: (), "walk-remove": lambda: (int(got["--n"]),),
            "walk-restore": lambda: (got["--from"], got["--blob"], got["--was"])}.get(
                a.verb, lambda: tuple(got.values()))()
    if record:  # --record, then the verb's record flags in its RECORD_FLAGS order, --after a number
        rest += (True,) + tuple(int(v) if f == "--after" and v is not None else v for f, v in opt.items())
    elif choice.get("--claims") is not None:  # walk-check's --claims, in --record's place and its flags'
        rest += (False, None, None, choice["--claims"])
    return verb, (a.repo, wid) + rest


NAV_VERBS = ("nav-test", "nav-added")


def _nav_args(a):
    """nav-test's or nav-added's (function, arguments), every flag checked before anything is read or run."""
    added = a.verb == "nav-added"
    if None in (a.file, a.page, a.root, a.row) or (added and a.copy is None):
        raise NotRun(WHY_USAGE)
    checks = [(not added or _abs_path(a.copy), WHY_COPY_PATH),
              (_nav_rel(a.file), WHY_NAV_FILE),
              (a.root == "." or _nav_rel(a.root), WHY_NAV_ROOT),
              (_stamp_page(a.page) and _nav_under(a.page, a.root), WHY_NAV_PAGE),
              (a.row in NAV_ROWS, WHY_NAV_ROW)]
    for ok, why in checks:
        if not ok:
            raise NotRun(why)
    if not os.path.isdir(a.repo):
        raise NotRun(WHY_REPO)
    if added:
        return cmd_nav_added, (a.repo, a.copy, a.file, a.page, a.root, a.row)
    return cmd_nav_test, (a.repo, a.file, a.page, a.root, a.row, a.internal)


def _rd_args(a):
    """release-drafts' (function, arguments), every flag checked before anything is read or run: each --path read
    as UTF-8 whatever the locale's codec, then held to its class (_rd_path), and no other argument decoded so here,
    each decoded as UTF-8 since the script's start."""
    if (a.specs is None or a.commit is None or not (a.path or a.find) or (a.version_index is None) != (a.out is None)
            or (a.title is not None and a.version_index is not None) or (a.find and a.title is None)):
        raise NotRun(WHY_USAGE)
    if not _abs_path(a.specs):
        raise NotRun(WHY_SPECS)
    if OBJECT_ID_RE.fullmatch(a.commit) is None:
        raise NotRun(WHY_COMMIT)
    paths = [_rd_path(p) for p in a.path or ()]
    if None in paths:
        raise NotRun(WHY_RELEASE_PATH)
    for ok, why in ((a.title is None or VERSION_RE.fullmatch(a.title) is not None, WHY_TITLE),
                    (a.version_index is None or STEP_N_RE.fullmatch(a.version_index) is not None, WHY_VERSION_INDEX),
                    (a.out is None or _abs_path(a.out), WHY_OUT)):
        if not ok:
            raise NotRun(why)
    if not os.path.isdir(a.specs):
        raise NotRun(WHY_SPECS_DIR)
    if a.out is not None:
        _fresh(a.out, WHY_OUT)
    return cmd_release_drafts, (a.specs, a.commit, list(dict.fromkeys(paths)), a.title,
                                None if a.version_index is None else int(a.version_index), a.out, a.find)


def _date(s):
    """--review-by's and --today's class: YYYY-MM-DD, ASCII digits, and a calendar date."""
    if DATE_RE.fullmatch(s) is None:
        return False
    try:
        datetime.date(int(s[:4]), int(s[5:7]), int(s[8:]))
    except ValueError:
        return False
    return True


def _rp_encoding():
    """release-page's refusal of an argument it would write into the page that is not strict UTF-8 (R-E1): exit 3,
    nothing read, run or written."""
    return 3, {"refused": "encoding"}


def _rp_args(a):
    """release-page's (function, arguments), every flag checked before anything is read or run: each argument it
    writes into the page -- --version, --commit, each --path, --review-by and --today -- read as UTF-8 whatever the
    locale's codec (_utf8_arg) before any class test, one that is not strict UTF-8 refusing the run, exit 3 encoding;
    then each flag held to its class, the decoded text for those five, as nav-test's are for --root and --page."""
    if (None in (a.repo, a.root, a.page, a.version, a.commit, a.review_by, a.today, a.body, a.sha256) or not a.id
            or len(a.id) != 1 or not a.path or a.order != (a.major is not None)):
        raise NotRun(WHY_USAGE)
    texts = [_utf8_arg(v) for v in [a.version, a.commit, a.review_by, a.today] + a.path]
    if None in texts:
        return _rp_encoding, ()
    version, commit, review_by, today, paths = texts[0], texts[1], texts[2], texts[3], texts[4:]
    for ok, why in ((_unit_id(a.id[0]), WHY_ID), (a.root == "." or _nav_rel(a.root), WHY_NAV_ROOT),
                    (_stamp_page(a.page) and _nav_under(a.page, a.root), WHY_NAV_PAGE),
                    (VERSION_RE.fullmatch(version) is not None, WHY_RP_VERSION),
                    (OBJECT_ID_RE.fullmatch(commit) is not None, WHY_COMMIT),
                    (all(_release_path(p) for p in paths), WHY_RELEASE_PATH),
                    (_date(review_by) and _date(today), WHY_RP_DATE), (_abs_path(a.body), WHY_RP_BODY_PATH),
                    (SHA256_RE.fullmatch(a.sha256) is not None, WHY_RP_SHA256),
                    (a.major is None or DIGITS_RE.fullmatch(a.major) is not None, WHY_RP_MAJOR)):
        if not ok:
            raise NotRun(why)
    if not os.path.isdir(a.repo):
        raise NotRun(WHY_REPO)
    return cmd_release_page, (a.repo, a.id[0], a.root, a.page, version, commit, list(dict.fromkeys(paths)),
                              review_by, today, a.body, a.sha256, a.major)


def _drop_stdout():
    """Point stdout's descriptor at the null device, so the interpreter's own flush at exit has nothing left to fail
    on and prints nothing of its own."""
    try:
        null = os.open(os.devnull, os.O_WRONLY)
        os.dup2(null, sys.stdout.fileno())
        os.close(null)
    except (OSError, ValueError, AttributeError, io.UnsupportedOperation):
        pass


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    _READS.clear()
    try:
        verb, args = _args(argv)
        code, obj = verb(*args)
        text = json.dumps(obj, indent=2, ensure_ascii=True) + "\n"
    except NotRun as e:
        sys.stderr.write("backlog-lines: not run (%s)\n" % e.args[0])
        return 5 if isinstance(e, _UndoFailed) else 2
    except Exception:  # anything else is a defect here; its text could carry the backlog's, so it is never printed
        sys.stderr.write("backlog-lines: not run (%s)\n" % WHY_INTERNAL)
        return 2
    try:
        sys.stdout.write(text)
        sys.stdout.flush()
    except BrokenPipeError:  # the reader closed stdout first: nobody is left to read it
        _drop_stdout()
        return code
    except Exception:  # a full disk, an I/O error: stdout may hold part of the object, and the line says so
        _drop_stdout()
        sys.stderr.write("backlog-lines: not run (%s)\n" % WHY_INTERNAL)
        return 2
    return code


# ==== the self-test, in a file of its own ====

SELFTEST_PATH = os.path.join(HERE, "backlog-lines-selftest.py")


def _load_selftest():
    """Read the self-test's cases and their helpers into this module, whose names they use and replace as they run."""
    with open(SELFTEST_PATH, encoding="utf-8") as fh:
        exec(compile(fh.read(), SELFTEST_PATH, "exec"), globals())


def selftest():
    _load_selftest()
    return run_cases()  # noqa: F821 -- the self-test's own, which runs each of its cases


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
