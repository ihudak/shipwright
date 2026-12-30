---
name: waiting-versions
description: Runs workflows-core's waiting-versions.py for a command — names the branches with a newer version of a document it builds on (look), a folder's first PRD, ARD or specification (first), or a change to a document it writes (pending), says what it prints and asks, and lists what other runs left for this one (asked). Called by commands only, not by any agent.
user-invocable: false
allowed-tools: Bash, Skill, AskUserQuestion, Read
---

# waiting-versions — a newer version of a document waits on a branch, and the run says so

A run reads a document as the default branch holds it, so it builds on the version before the last while the last one's pull request is open. `look` finds such a version and words what you print, ask and stop on. `first` finds a first document that another branch holds already, `pending` any change to a document that no merge has carried, and `asked` what other runs left for yours. The sentence that calls this skill names one of the four, right after the call, whose argument stays empty: with another argument this whole text comes again. `${CLAUDE_PLUGIN_ROOT}/scripts/waiting-versions.py` computes each. **Where the call brings no more than a line or a note, this text stands in this conversation already: do again what it says, the asking of `origin` included.**

## Ask `origin` first

Right before your command's `branch-check`, which is where its text loads this skill, unless you have made that call, with all of these prefixes, since your last start: `Skill(skill: "workflows-core:specs-git", args: "")` for `ask-origin`, with `--prefix` for each of `idea`, `prd`, `ard`, `spec`, `epics`, `design`, `ready`, `brd`, `frames`, `kb` and `conformance`. Print every line of its `print`.

## The call

One Bash call, with a timeout of 120000 ms, where your command's text places the look: after `branch-check`, which can move the checkout, and before the first gate.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/waiting-versions.py" look --specs "${SPECS_PATH-}" --default-ref '<default-ref>' --command /<name> --started <stamp> <flags>
```

- `<default-ref>` and `<stamp>` — `default_ref` and `started` of your last `start` JSON. Where you hold no `started`, leave `--started` out. Where there is no `<default-ref>`, make no call and say nothing: nothing can wait.
- `/<name>` — your command, the slash and the name, never the plugin.
- `<flags>` — as your command's text gives them. A document is its path relative to `$SPECS_PATH`, in the `=` form, between single quotes, each `'` in it written `'\''`: `--doc='<path>'`. A `*` in one goes to the script as it stands. One that is not there is named all the same: the script passes over it. `--answered=<commit>`, which a command names for a later look of the same run: once for each of the `tips` of a look the user answered *Go on without it*, and left out where you hold none.
- Where your run took `$SPECS_PATH` from an answer, open the call with `export SPECS_PATH='<the value>';`.

**On exit 2**, print the line it wrote on stderr — save once, where it begins `waiting-versions: not run (usage:`: your call was wrong, so correct it and make it again —; on any other exit but 0, and where the harness stopped the call, `waiting-versions: did not finish`. Behind either stands `: whether a newer version waits on a branch is not known here; look at the open pull requests of the specs repository before you build on this.` Neither stops the run, and that line is its `not_read`.

## What the JSON of `look` asks of you

1. **`read`** is not null → a version waits that this run asks about, or stops on. **Before you print, ask or do anything else, read the file it names, whole**: `${CLAUDE_PLUGIN_ROOT}/skills/waiting-versions/ask-and-stop.md`, which holds the steps, `switch_agreed`, `tips` and *The stop*. Read it unless its text is in this conversation word for word, and do what it says. The steps stand there alone: a run that goes on without them builds on the older version, and nobody was asked.
2. **`read`** is null → print every line of `print`, verbatim and in order. Nothing is asked, and the run goes on.

Then, for the rest of a run that goes on, whether it asked or not:

- **`not_read`** — the final report, and the `body_facts` of a handoff, carry `Not read: ` and each line, save one whose version the run has taken in since, so that a reviewer sees what the work was done without.
- **`docs`** — each `path` that waits, and its `branch`: `workflows-core:document-lineage` §6 step 3 ends a line by it.

**Where no such file is there**, that stops nothing: print each line of `print`, put `ask.text` with `ask.choices` to the user in one `AskUserQuestion` call, each word for word, and on *Stop*, or where `ask` is null, print the entries of `stop.lines` and `stop.needs` and end the run as your command's *Ending early* ends a stop; on *Go on without it* the run goes on.

## `asked`

What other runs left for this one, where none of the documents it writes from says it: in the folder's open resume pointers, the notes of an Epic, the open questions of an ARD. It reads the checkout alone.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/waiting-versions.py" asked --specs "${SPECS_PATH-}" --command /<name> --key <KEY> <flags>
```

`<KEY>` and `<flags>` are as your command's text gives them, a path as in *The call*. `items` holds each find: `in`, the file, `line`, null for a pointer's, and `text`; `more`, how many it leaves out; `unread`, each file it could not read: say both where there are any. On an exit other than 0 print the line on stderr and go on.

**A request between Epics, an answer to one and a need are no item here**, though they stand in the documents of an Epic: `workflows-core:epic-requests` §3 says what a run does with them. An item that only points to one, as a resume pointer can, is dropped.

**Hold each item against the document your run writes**, as it reads now, **and sort it before anybody is asked**; where your command's text says what becomes of one, that holds:

- **Met already** — that document states, delivers, declines or puts out of scope what is asked, in words you can quote. Print one line for each, `Met already: <what>, asked by <who, or which file> — "<the words that meet it>", <document>`, there and in the final report, since nobody else sees that something asked for was passed over; past six, print how many there are and the path of a file that lists them so, one your run leaves among its temporary ones. Record each where your run records its decisions. An item that names your run and no work for it is dropped, and so is one whose work is another key's.
- **Clear** — it does not stand on an unmerged branch alone; a line of the document your run writes, or of one it is written from, already takes that kind of work on, as a scope line, a story, a criterion or a Rule does, and the item only adds a detail to what that line does, such as what a record holds; one that forbids or limits something, or changes who does it, when or whether, is in doubt, however near the line stands; and nothing you have read gives the work to another or speaks against it. It is taken in with no question, and shown, `Taken in: <in>: <text> — under "<that line's words>"`, there and wherever your run plays back or reports what it settles. An item for which you cannot quote such a line is not clear.
- **In doubt** — every other one. Each is a question of its own, save that those one document gives for one reason are one: what is asked, by which document, and why it is in doubt. Unless your command's text gives another array: `choices: ["It belongs here — take it in<recommended>", "It does not belong here (you'll be prompted for whose it is)<recommended>"]`, `<recommended>` being ` (Recommended — <why>)` on the answer your run would give, and nothing on either where it has none, nor where the item stands on an unmerged branch alone or is given to another too.

## `pending` and `first`

Read `${CLAUDE_PLUGIN_ROOT}/skills/waiting-versions/first-and-pending.md` before you make either call, unless its text is in this conversation word for word: it holds the two commands and what comes of them. Where your command has such a call ahead, make this read in one turn with a call that stands before it, `ask-origin` or the look, never in a turn of its own. Where it is not there, the call did not run.
