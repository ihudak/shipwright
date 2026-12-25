# A newer version that waits on a branch — the look, and its question

**Core references.** A citation of the form `workflows-core:<name>` names a shared reference in the `workflows-core` plugin. Load it with `Skill(skill: "workflows-core:reference", args: "<name>")` — never by path: `${CLAUDE_PLUGIN_ROOT}` resolves to this plugin, which does not carry it.

These shared references load by part — `escalation-rules`, `finding-triage`, `next-phase-offer` and `session-hygiene`. A citation of one names a rule: before applying it, load the part that holds it, `Skill(skill: "workflows-core:reference", args: "<name> <part>")`, the part its rule index names, unless that part is already in this conversation word for word; never guess a part's name — until you hold the index (every part carries it), load it with `args: "<name> index"`. A citation that names no rule the index holds loads the whole reference, `args: "<name>"`. Never apply a rule of these references from memory.

**The one authority** for what a run does where a document it builds on has a newer version on a branch that no merge has carried: it names that branch and asks before it goes on without it. No gate does that. `require-on-main` compares the checkout's copy with the default branch's, so on the default branch it passes on the older version and says nothing; and from the branch the newer one stands on, its question recommends the switch that leaves it behind. Consumers: `/product-workflows:create-prd` on a BRD slice, `/product-workflows:update-prd`, `/product-workflows:create-ard`, `/product-workflows:specify`, `/product-workflows:update-spec` and `/product-workflows:epics`. The specification `/product-workflows:update-spec` revises is not among the documents meant here: a change waiting on it stops that run, with no way on (its Phase 0 step 5).

**Where there is no branch to read, skip all of it, with no line**: `$SPECS_PATH` is no git repository, `<default-ref>` does not exist, or the PRD folder is outside the specs repository's work tree.

## 1. Ask `origin`, right before the run's branch check

`Skill(skill: "workflows-core:specs-git", args: "ask-origin")` with the `--prefix`es your command's line below gives, printing every line of its `print` (`workflows-core:addressing` §3, *A scan for an open branch asks first*). Keep its `gone`. **It stands before the branch check because a gate that comes after it asks no more**, while this call made after a gate would ask `origin` a second time. It is made once a run: a later step that needs one of these prefixes takes this call's `gone`.

## 2. Look, once the branch check has passed

Before the run reads or gates any document its line names, since the branch check can move the checkout:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/waiting-versions.py" look --specs "$SPECS_PATH" --ref "<default-ref>" <your line's arguments>
```

Each path is relative to `$SPECS_PATH`, in single quotes behind its flag's `=`: `--doc='<path>'`. A document the default branch does not hold may be named all the same: the script passes it over, and the gate that reads it says what it waits for, or, for the document the run writes, the command's own look for one on another branch has answered already. `<PRD>` is the PRD folder, `<Epic>` the Epic's, on an Epic address alone; the arguments under *slice* are for a PRD folder that carries a `brd-link.md`:

- **`/product-workflows:create-prd`**, on a slice alone — `--prefix brd --prefix prd`; `--own prd --doc=<PRD>/decisions.md --landed=<PRD>/coverage-ledger.md`. It writes `the PRD`.
- **`/product-workflows:update-prd`** — `--prefix prd --prefix conformance`, slice `--prefix brd`; `--own prd --base=<PRD>/prd.md`, slice `--landed=<PRD>/decisions.md --landed=<PRD>/coverage-ledger.md`. It writes `the updated PRD`.
- **`/product-workflows:create-ard`** — `--prefix ard --prefix prd --prefix conformance`, slice `--prefix brd`, Epic `--prefix epics`; `--own ard --doc=<PRD>/prd.md`, slice `--doc=<PRD>/decisions.md --landed=<PRD>/coverage-ledger.md`, and `--base=<PRD>/ard.md`, or on an Epic address `--doc=<PRD>/ard.md --doc=<Epic>/epic.md --base=<Epic>/ard.md`. It writes `the ARD`.
- **`/product-workflows:specify`** — `--prefix spec --prefix prd --prefix ard --prefix epics`, slice `--prefix brd`; `--own spec --doc=<PRD>/prd.md --doc=<PRD>/ard.md`, slice `--doc=<PRD>/decisions.md --landed=<PRD>/coverage-ledger.md`, Epic `--doc=<Epic>/epic.md --doc=<Epic>/ard.md`. It writes `the specification`. On a PRD address, once Phase 2 Step A has settled an Epic, make this look and step 3 again with `--own spec` and that Epic's two arguments alone.
- **`/product-workflows:update-spec`** — its own call in Phase 0 step 5, which names every prefix; `--own spec --doc=<PRD>/prd.md --doc=<PRD>/ard.md`, slice `--doc=<PRD>/decisions.md`, Epic `--doc=<Epic>/epic.md --doc=<Epic>/ard.md --landed=<PRD>/specification.md`. It writes `the revised specification`.
- **`/product-workflows:epics`** — `--prefix epics --prefix prd --prefix ard --prefix spec`, Epic `--prefix conformance`; `--own epics --doc=<PRD>/prd.md --doc=<PRD>/ard.md --doc=<PRD>/specification.md`, Epic `--base=<Epic>/epic.md`. It writes `the Epics`, or `the Epic`.

`ard.md` stands for every ARD file of its folder. A `conformance/` branch counts for the document the run writes a new version of, since the notes `/dev-workflows:conformance` leaves there ask for that change; for a document the run only reads, a note changes nothing yet.

The JSON it prints holds `waiting` and `unread`, lists of one entry per branch, and `unnamed`. **Leave out each entry whose every ref `gone` lists**: `origin` has that branch no longer, so its pull request was merged or closed. A branch whose change has merged is in neither list, however it merged and whatever was written over it since, so a merged branch nobody deleted asks nothing. Then print the `line` of each entry left in `unread` — five, and `and <n> more` past them — and `unnamed` where it is not null. On exit 2 print the line on stderr with `: whether a newer version waits on a branch is not known here.` behind it. None of these stops the run.

## 3. Ask, where `waiting` still holds an entry

One question for them all, its own text the `line` of each, then: `This run does not read what waits there, so it would not be in <what your command writes>.` It is fitted by `workflows-core:escalation-rules` *A question's own text has a limit*.

```
choices: ["Stop — merge what waits first, then run this again (Recommended)", "Go on without it"]
```

**Stop** ends the run as its *Ending early* ends a stop, with `<COMMAND>_NEWER_VERSION_WAITS` — `CREATE_PRD_`, `UPDATE_PRD_`, `CREATE_ARD_`, `SPECIFY_`, `UPDATE_SPEC_` or `EPICS_` — a user halt, so `emit-block` does not fire. It names something to do in the specs checkout, so the `specs-git` skill's *`open-runs`* rule binds it:

```
<COMMAND>_NEWER_VERSION_WAITS: <the line of each entry> This run wrote nothing. Merge the branch, through its pull request where `origin` holds it, opening one where there is none; where you no longer want what it holds, or its change went in another way, delete the branch. Then re-run '<the command as typed>'. Ignored, this command asks about it on each run until then.
```

**Go on without it** → the run goes on, and asks about these branches no more. Where the checkout stands on one of them, a gate below may still ask whether to switch to the default branch: that switch leaves behind only what this answer left. The final report and, where the run hands off, its `body_facts` carry `Not read, since no merge has carried it: ` and the line of each entry, so that a reviewer of the pull request sees what the document was written without.
