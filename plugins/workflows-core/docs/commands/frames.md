# /frames

(Re)builds the frame-set index of one resolved folder — for every `design/<frame-set>/` subdirectory it holds, it lists the images, reads the index already there, describes the frames no row accounts for, writes the index, and offers the indexes and their pictures in one pull request.

## Who runs it

Anyone who put frames in the specs tree, at any point in the pipeline. `design/` is a reserved subdirectory of **any** folder under `specifications/` — a BRD folder, a PRD folder, or an Epic folder alike — so `/frames` resolves all three, with no kind narrowing. **Only one command reads what it indexes**: `/product-workflows:prd-ground`, on the frames of a BRD-route slice or of an idea-route PRD folder. No other command reads the frames of a BRD's own folder or of an Epic, so on either the run says so before it describes one: put frames meant for a slice into that slice's `design/`. [Workflow overview](../workflow.md#cross-cutting-commands) groups it under the anytime commands: it advances no phase and belongs to no role's step.

It emits a session-cost entry all the same, with `phase`/`role` inferred from the resolved folder's own `kind` — a frame set in a folder asserting `kind: brd`, a BRD container or a BRD-route slice, is [`brd-to-prd`](../roles-and-phases.md#brd-to-prd)/`pm` spend; one in a folder asserting `prd` or `epic` is [`prd-creation`](../roles-and-phases.md#prd-creation)/`pm`, an Epic folder under a slice included. Describing a screen flow is real work, and a run that measured nothing would not be free — its spend would roll into whatever command ran next.

## Why it exists

A frame set's index is **mandatory, and a set without one a refusal**: `design-grounder` returns `NO_INDEX` rather than reading a set without one, because a filename is not a reliable statement of what a frame shows.

That is strict on purpose, and without a command that writes the index it would leave the obvious workflow with no way out: a human exports the frames of a screen flow, drops the folder into `design/`, and has a set the plugin refuses to read — recoverable only by hand-authoring an index, since `/idea` writes one only for the images it vendors. `/frames` is the repair.

## Synopsis

```
/frames <KEY>|@<path> [--skip-costs] [--skip-feedback] [--enforce-model=<model>]
```

One address, resolved with the same resolver every keyed command uses: a key, or `@<path>` to the folder or to a file inside it. No kind is passed, because `design/` is reserved at every level.

All three run flags apply to this command ([`environment.md`](../reference/environment.md)). `--skip-costs` (or `$WORKFLOWS_SKIP_COSTS`) skips this run's session-cost entry, still advancing the checkpoint and dropping any deferred cost record a [ceded](../reference/session-cost.md#ceded-runs) [`/prompt-brainstorm`](prompt-brainstorm.md) or [`/prompt-grill-me`](prompt-grill-me.md) run left pending in this session. `--skip-feedback` (or `$WORKFLOWS_SKIP_FEEDBACK`) narrows Phase 4's maintenance step to bugs-only, dispatching `defect-reporter` in place of `impl-maintenance`. `--enforce-model=<model>` (or `$WORKFLOWS_ENFORCE_MODEL`) pins every dispatched agent in this run — `frame-describer`, `impl-maintenance`, and, under `--skip-feedback`, `defect-reporter` in its place — to one model, bypassing the routing this page's [How it runs](#how-it-runs) section otherwise selects.

## How it runs

```mermaid
flowchart TD
    p0["Phase 0 — Resolve the address + model routing"] --> p1["Phase 1 — Enumerate the frame sets"]
    p1 --> p2["Phase 2 — Ask above 200 pictures, describe (frame-describer), write each index"]
    p2 --> p3["Phase 3 — Handoff (only where an index, or a picture it lists, is not on the default branch as it stands)"]
    p3 --> p4["Phase 4 — Session maintenance, feedback & cost"]
```

## What it needs

- **A folder that already exists, of one of the three kinds.** This command indexes; it creates no folder and refuses an address that resolves to none. An ambiguous key is a hard stop naming every match; a folder on the resolved path named outside the folder-name class — letters, digits and combining marks of any script and `. _ @ + -`, first a letter, a digit or `_`, no `..` — is a hard stop naming it by its place in a listing of the folder above it; a frame set named outside that class is not indexed, and is named by its position; and an address that resolves to something other than a BRD, PRD or Epic folder is refused by name — pointing `@<path>` at a frame *inside* a set resolves to the set, not to the folder that holds it, so the refusal says which folder to pass instead. A spec folder written before the carrier rule — one whose `prd.md`, `idea.md`, `epic.md`, `brd-link.md` or `brd/brd-inventory.md` asserts no `kind:` or `key:`, or, addressed by key, one holding none of those files — is refused separately, with its own remedy: give one of those files the folder's `key:` and the folder `kind` it should assert — `kind: prd` on `prd.md`, or on `idea.md` where the folder holds no `prd.md`; `kind: epic` on `epic.md`; `kind: brd` on a slice's `brd-link.md` or a root's `brd/brd-inventory.md` — where the folder holds none of them, and its PRD still carries a pre-rename name such as `<KEY>_<slug>.md`, rename that to `prd.md` and give it `kind: prd` and the key — or, where the folder holds an `idea.md` and no `prd.md`, run `/product-workflows:create-prd <KEY>`, whose `prd.md` gives it one; that last is offered on an `@<path>` only where the folder's name carries no kind prefix, since a prefixed folder asserting no key is one `/create-prd <KEY>` cannot find, and it would create a second. Where the folder holds an `idea.md` beside its PRD under that pre-rename name, and no `prd.md`, a run addressed by key prints the rename of that file to `prd.md` — the commands, and the frontmatter fields it then takes, with the ARD's own rename where that file is under its old name too — in place of `/create-prd`, which reads `prd.md` alone and would write a second PRD; on an `@<path>`, which gives no key to test that file's name with, the `/create-prd` it offers carries that warning in words.
- **One address, and no flags of its own.** `/frames` defines none; the three run flags above are stripped before the address is read, and a second address or any other `--flag` is a stop rather than a silent discard, because a discarded second address is a folder you believe was indexed and was not.
- **An address is mandatory.** Absent or malformed, the run stops before anything is read.
- **`$SPECS_PATH`** — the specs-preflight step at Phase 0 settles the branch once the address resolves, before the folder is read or anything is written. Typed while another run in this session is still open on the branch your specs checkout stands on, `/frames` first asks whether that run is finished or abandoned, and stops before its start where you say it is still in progress. The preflight prints one `Environment:` line naming `$SPECS_PATH`, its `origin` and `$REPOS_PATH`, and is otherwise silent when the repo is already clean and on its default branch, no other plugin branch holds a session-file commit it tries to push or is one it finds merged, nothing it attempts fails, `$SPECS_PATH` names the root of a dedicated specs repository, and, in session-branch mode, your clone already has its `session/<identity>` branch, whose creation the preflight reports. Where a Watchbill server is connected, its last line can name [`/project`](project.md), once a week at most, for a project without a name.
- **A specs checkout not behind for the folder.** Once the preflight has run, the run checks the branch the specs checkout stands on, before it enumerates the frame sets: where it is a plugin branch the default branch has moved past under the address's top-level folder in `specifications/` — a document there added, changed or removed since that branch was cut, session files aside — it stops, naming the paths and what to run: merge the default branch in, where this run builds on that branch — its own `frames/` branch, or an earlier phase's open branch it stacks on, with a deepening of the clone first where a shallow clone holds no commit the two share, and the switch to the default branch in its place where a complete clone holds none, since git will not merge them — or switch to the default branch, where it does not. Where the `frames/` branch this run's handoff would reuse is open and has changed something there, it asks first whether to switch to that branch and continue there, or stop until its pull request, opened first where it has none, is merged, or closed and the branch deleted.
- **Nothing else.** No PRD, no BRD, no code repo, no docs repo, and no Opus.

## What it produces

One `index.md` per frame set, in the one format `/frames` and `/product-workflows:idea` (its Phase 4.5) both follow, with the same reconciliation contract — that command ships in the sibling pipeline plugin, and this is the one file the two write in common, so two writers never leave one directory holding an index neither would have written. The index is rebuilt from the set **as it stands on disk**: every existing row whose image is still there is preserved verbatim, with two exceptions. A row carrying `_no description on record_` holds no description to preserve, so the next writer that can obtain one fills it. And a row whose picture was exported again under its own name describes the picture that stood there before: where that earlier picture was committed with its index, `/frames` sees that it changed and describes the new one afresh. It shows the words it replaced beside the new ones, before the handoff's question and in the report, so that you can put a correction of yours back: once the new picture is committed, no run replaces the row until you export the picture again. A picture you committed again yourself is only named, with its row kept. Where the earlier picture was never committed, delete the row from `index.md` and re-run. A *Linked from* that names a full path on somebody's machine, as versions up to 1.7.0 wrote one, becomes `—` in whichever row it stands. Then a row is appended for each frame this run described, a row whose image is gone is dropped and reported, and a frame the run could not account for gets a placeholder row and is reported. There are **two** placeholders, and which one a row gets turns on whether a re-run would do anything different: `_no description on record_` where the run never looked (you left the frame for a later run, or its agent failed), which the next run retries; and `_could not be read: <reason>_` where the describer looked at that file and could not read it, which it does not. In a cell, a `|` is written `\|` and a line break `<br>`, so a tab bar on a screen does not split its row.

**What the describers noticed about the export stays with it**, such as a picture that stands in the set twice, or one that is cut off: each such note stands in a list below the table, `## Notes on the export`, so that whoever exported the set can mend it. A note goes once a frame it names is gone or has been exported again.

**A row that goes says where its picture went.** Where a file of the same name stands elsewhere in the folder, the report names it, so that you can tell a frame you moved from one that is lost. It gives the words the row held, too.

**What you wrote yourself is never written over.** A row of yours keeps its words, however you set the picture's name, and so does a line that names no picture. An `index.md` in another form, prose or a list, is left as it is, and its set is not described: rename it, to `captions.md` for instance, and run again.

Descriptions come from the `frame-describer` agent, which looks at the frames and returns one plain-language description each — an agent whose whole tool list is `Read`, `Glob`, `Grep`, so it cannot write the index it describes into. The command hands the frames to it rather than opening them itself, so every description in an index is one that something which actually saw the frame produced, and "transcribed, never inferred" is a rule about copying rather than a hope about restraint.

**The pictures go with their index.** An index and the pictures it lists reach the default branch together, through the phase handoff: one pull request, behind the handoff's consent choice — the **advisory** variant, whose second option says no command stops on these and that what reads them reads your working copy. In a BRD's own folder or an Epic's, that is the next `/frames` run alone, which keeps their rows, and a line above the question says so. You need not commit exported pictures yourself, although the notice at the start of the run lists them as uncommitted: `/frames` says there that it will offer them. Before you choose, the run says how many pictures the default branch does not hold as they stand, new ones and ones you exported again, and how large they are together, since git keeps every version of a picture in every clone for good. A picture that a colleague changed on the default branch since your checkout was last up to date is not counted: you have nothing of it to hand off. It names, with what to do about each, the ones it leaves out:

- a picture **above 10 MiB** — a hosting service refuses the whole push for one file above its own limit, 100 MiB on github.com and gitlab.com, and an export of one screen is far smaller. Export it smaller and run `/frames` again. Until then every command in this specs repository goes on listing it as uncommitted;
- a file that has a picture's name and that the run found to be **no image**;
- a picture **git ignores** in your specs repository, with the rule that hides it;
- a **symbolic link**, since git would keep the link and not the picture.

Nobody else's clone has a picture that was left out: a grounding run there skips its row, or reads the earlier picture where the default branch holds one under that name. A picture you deleted from a set, and that git still holds, is named too: `/frames` removes no picture, so commit its removal yourself, on the pull request's branch ([Taking frames out of a set](#taking-frames-out-of-a-set)).

After you merge the pull request, run [`/workflows-core:after-merge`](after-merge.md), which the run names once it has pushed: it checks the merge, brings the checkout back to the default branch and deletes the merged branch. No gate consumes a frame-set index, but the design-grounding pass does read one, and refuses to reconcile a frame set that has none. The handoff is offered only where at least one index the run wrote, or one picture it lists, is absent from the default branch or differs from it there: a re-run over an unchanged frame set from the default branch rebuilds each index byte for byte, has nothing to commit, and instead prints `Phase handoff: not offered — every index this run wrote is already on <default> as written`, naming why it asked nothing. Where nothing in the sets changed on your side and the default branch has moved on, it offers nothing either and says that your checkout is behind. An index or a picture committed on a plugin branch that was never pushed is absent from the default branch, so it still gets the offer. Declining leaves the indexes and the pictures on your disk, committed nowhere, and that is an unshared repair rather than a blocked one: your own grounding runs read the frame set from the working tree and see it, and nobody else's do.

## How many pictures one run describes

**All of them, forty to an agent and four agents at a time**, over every set the run touches. Where more than 200 have no description yet, the run asks first, naming the sets with their numbers: describe them all, describe about the first 200 and leave the rest for a later run, or stop. One run opens one pull request, however many pictures it describes. The index is written after each group of agents, so a run that is cut off keeps what it has.

**What counts as a frame** is a fixed extension set — `.png`, `.jpg`, `.jpeg`, `.gif`, `.svg`, `.webp`. A symbolic link is no frame, and a set that is one is no set: each is named in the report and not indexed. Where `design/` itself is one, nothing in it is read, and the run says to put the folder itself in its place. One vocabulary, shared with `/idea`, because two writers of one index listing by two different sets would each drop the other's rows as frames that had gone missing. Anything else in the directory is not a frame, gets no row, and is named once in the report so it is visibly not indexed rather than invisibly absent.

**Where nothing is written, nothing is created.** A folder with no `design/`, a `design/` holding no subdirectory, and a frame set holding no frames are all clean outcomes reported as such — no directory is created, no index is written, and no handoff is offered, because there would be nothing to open a pull request for. Images dropped *directly* into `design/` rather than into a set are called out with the fix: a set is a subdirectory of `design/`. So are images one level too low: a design tool can turn a `/` in a layer's name into a folder on export, and pictures in a folder inside a set are in no index, so the run counts them and says to move that folder up into `design/`, as a set of its own, or its pictures into the set. **A set whose pictures are all gone while its index still stands is reported as stale**, with the index and its number of rows, and nothing in it is changed: put the pictures back, or delete the set.

**An index under another name** — a manifest, a captions file, a README enumerating the frames — is **read and adopted**, and still left byte-for-byte alone. Every row whose image is actually in the set, and which `index.md` does not describe already, carries across into `index.md` with its description preserved verbatim, so a row you corrected in `index.md` stands on every later run; a row naming an image the set does not hold is reported and not adopted, and a file that cannot be parsed into rows at all is reported with nothing taken from it. The original is never rewritten — this command did not author that file's shape and will not impose one — so the report names both files and how many rows carried across, and retiring the older one stays your decision.

A frame left for a later run still gets a row, `_no description on record_`, and the index is **valid and complete** all the same. The next run describes it: a row carrying that placeholder holds no description to preserve.

**A frame the describer could not read is a different case, and it is not retried.** An oversized export, a file with a frame extension that is not an image — the describer looked at it and failed, so re-running would reproduce the identical failure. Those rows read `_could not be read: <reason>_`, are preserved like any real description, and are reported **individually with the remedy**: fix the file — an oversized export exported smaller, a mislabelled one taken out, an `.svg` whose text is drawn as paths exported as `.png` in its place — then delete that row from `index.md`: the frame then has no row at all and the next run describes it. A fixed file whose earlier copy was committed needs no row deleted, as long as you have not committed the fix yourself: the run sees that it changed.

## Gates

No reviewer, and nothing to review — an index states what a directory holds. The checkpoints are the specs-repo git guards (`specs-preflight` at the start, `commit-artifacts` at the end), the branch check after the preflight, and the handoff's own consent choice. **Nothing in the indexing pass is fatal**: a frame that will not open, a set that could not be described, an index that could not be written — each is recorded and the run moves to the next set. Phase 0 is the exception and is where every hard stop lives (`FRAMES_NEEDS_ADDRESS`, `FRAMES_EXTRA_ARGUMENT`, `FRAMES_NO_FOLDER`, `FRAMES_NO_CARRIER`, `FRAMES_NOT_A_SPEC_FOLDER`, an ambiguous key, a folder on the resolved path named outside the folder-name class (`ADDRESS_FOLDER_NAME`), an unset `SPECS_PATH` whose question you answer with *Cancel*, a `SPECS_PATH` set inside the specs tree (`SPECS_PATH_INSIDE_TREE`), an `--enforce-model` naming no model or one that is not available (`RUN_FLAGS_BAD_MODEL`, `RUN_FLAGS_MODEL_UNAVAILABLE`), your answer that another run open on the branch is still in progress, and the branch check's stop) — the run refuses before it has resolved anything to index. Every one of these stops still writes the session-cost entry and ends with the terminal commit of the specs repository and its `Specs repo:` line, with no session maintenance or feedback; where `SPECS_PATH` is unset or misplaced, the entry stays in the run's output and nothing is committed. A stop at the run's start where `python3` cannot run the specs-repository script is a hard stop too, and writes nothing.

## Where the pictures come from

`/frames` opens no design tool. Export the frames as images into `design/<set>/`, by hand or with your design tool's own export, `<set>` being a name in the folder-name class above: no space and no `/`. Leave out a frame the design has replaced: whatever stands in the set is described, and grounded like the rest. You write no index for them; that is this command's part.

## Taking frames out of a set

`/frames` never deletes a picture, so taking one out for everybody needs a commit of yours. In this order, one pull request carries all of it:

1. **Delete the pictures** from `design/<set>/` on your disk, and commit nothing yet. The notice at the start of the next run lists them as uncommitted and prints a command that commits them: do not run it.
2. **Run `/frames <KEY>`** and choose its first option. It takes the row of each deleted picture out of the index, describes no other picture again, names each deleted one as still in git, and opens the pull request with the shorter index.
3. **Commit the removal on the pull request's own branch**, which is where the run leaves your specs checkout, and push it. For the set of the example below:

```
git -C "$SPECS_PATH" commit -m "ACME-77 Take frames out of checkout-flow" -- 'specifications/PRD-ACME-77-<slug>/design/checkout-flow'
git -C "$SPECS_PATH" push
```

**Do not commit the removal on the default branch first.** The run cuts its branch from the default branch as `origin` has it, so your commit stays out of the pull request, as a line above the question says. The pictures are then back in the folder with no row, and the next run describes them again.

To take out a whole set, delete its folder and commit that on a branch of your own. No index is left to rewrite, so `/frames` has no part in it.

**Where the set was ground already**, run `/product-workflows:prd-ground <KEY> --no-code` once the pull request is merged. It checks the set as it stands now and retires the set's earlier design findings. One that rests on removed pictures alone is retired too, as long as every set in the folder could be ground.

## What it is not

**Indexing makes frames readable; grounding makes them `[DG#n]` findings.** `/frames` dispatches no `design-grounder`, produces no finding, cites no requirement, and never reaches `grounding-verifier`, on either route — both of those agents ship in the sibling `product-workflows` plugin and are dispatched only by its `/product-workflows:prd-ground`. That is the one command that grounds a frame set, and it does so on both routes: a BRD-route slice's frame sets against the requirements in its inventory, and an idea-route PRD folder's against the PRD's own requirements. `/frames` reconciles nothing on either route, only ever building the index a grounding pass then reads.

It is also not `/design-index`, deliberately. `/dev-workflows:design` is the engineering-design workflow, and a name adjacent to it would send an operator who wanted an index into the wrong command. *Frame set* and *frame* are the grounding format's own vocabulary.

## Example

```
/workflows-core:frames ACME-77
```

Resolves `PRD-ACME-77-<slug>/`, finds `design/checkout-flow/` holding eleven PNGs and no index, describes all eleven, and writes `design/checkout-flow/index.md` with eleven rows — then says that 11 pictures, 6.3 MiB together, and one index are not on the default branch yet, and offers to open a pull request for the twelve files.

## See also

- [References](../reference/references.md) — the shared grounding-format reference, which reserves `design/`, makes each set's index mandatory and fixes the index format and the reconciliation contract both writers execute, and the addressing reference, the resolver that turns one address into a folder of any kind.
- `/idea` (in the `product-workflows` plugin) — the other writer: it indexes the images it vendors into `design/idea-sources/`, and leaves a placeholder row for any frame it cannot speak for.
- `/prd-ground` (in the `product-workflows` plugin) — the one command that *reads* a frame set as evidence, through `design-grounder`.
- [Agents](../reference/agents.md) — `frame-describer`, the bounded read this command dispatches once for each forty pictures of a set.
