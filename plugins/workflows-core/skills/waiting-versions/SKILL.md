---
name: waiting-versions
description: Runs workflows-core's waiting-versions.py for a command — names the branches with a newer version of a document it builds on (look), a folder's first PRD, ARD or specification (first), or a change to a document it writes (pending), and says what it prints and asks. Called by commands only, not by any agent.
user-invocable: false
allowed-tools: Bash, Skill, AskUserQuestion
---

# waiting-versions — a newer version of a document waits on a branch, and the run says so

A run reads a document as the default branch holds it, so it builds on the version before the last while the last one's pull request is open. `look` finds such a version and words what you print, ask and stop on. `first` finds a first document that another branch holds already, `pending` any change to a document that no merge has carried. The sentence that calls this skill names one of the three, right after the call, whose argument stays empty: with another argument this whole text comes again. `${CLAUDE_PLUGIN_ROOT}/scripts/waiting-versions.py` computes each. **Where the call brings no more than a line or a note, this text stands in this conversation already: do again what it says, the asking of `origin` included.**

## Ask `origin` first

Right before your command's `branch-check`, which is where its text loads this skill, unless you have made that call, with all of these prefixes, since your last start: `Skill(skill: "workflows-core:specs-git", args: "")` for `ask-origin`, with `--prefix` for each of `idea`, `prd`, `ard`, `spec`, `epics`, `design`, `ready`, `brd`, `frames`, `kb` and `conformance`. Print every line of its `print`.

## The call

One Bash call, with a timeout of 120000 ms, where your command's text places the look: after `branch-check`, which can move the checkout, and before the first gate.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/waiting-versions.py" look --specs "${SPECS_PATH-}" --default-ref '<default-ref>' --command /<name> --started <stamp> <flags>
```

- `<default-ref>` and `<stamp>` — `default_ref` and `started` of your last `start` JSON. Where you hold no `started`, leave `--started` out. Where there is no `<default-ref>`, make no call and say nothing: nothing can wait.
- `/<name>` — your command, the slash and the name, never the plugin.
- `<flags>` — as your command's text gives them. A document is its path relative to `$SPECS_PATH`, in the `=` form, between single quotes, each `'` in it written `'\''`: `--doc='<path>'`. A `*` in one goes to the script as it stands. One that is not there is named all the same: the script passes over it.
- Where your run took `$SPECS_PATH` from an answer, open the call with `export SPECS_PATH='<the value>';`.

**On exit 2**, print the line it wrote on stderr — save once, where it begins `waiting-versions: not run (usage:`: your call was wrong, so correct it and make it again —; on any other exit but 0, and where the harness stopped the call, `waiting-versions: did not finish`. Behind either stands `: whether a newer version waits on a branch is not known here; look at the open pull requests of the specs repository before you build on this.` Neither stops the run, and that line is its `not_read`.

## What the JSON of `look` asks of you

First, in this order:

1. **`print`** → print every line, verbatim and in order.
2. **`stop`, with `ask` null** → stop at once, by *The stop*, with no question.
3. **`ask`** → **Load the question rules.** Run `Skill(skill: "workflows-core:reference", args: "escalation-rules core")`, unless that text is in this conversation word for word. Then make one `AskUserQuestion` call: `ask.text`, whole, is the question's own text, and `ask.choices` are its options, verbatim and in order, none added. A free-text answer is normalised into one of the two, or the question is asked again.
   - *Stop* → *The stop*.
   - *Go on without it* → the run goes on, and `tips` and `switch_agreed` hold from here on.
4. **Neither** → the run goes on.

Then, for the rest of a run that goes on, whether it asked or not:

- **`not_read`** — the final report, and the `body_facts` of a handoff, carry `Not read: ` and each line, save one whose version the run has taken in since, so that a reviewer sees what the work was done without.
- **`docs`** — each `path` that waits, and its `branch`: `workflows-core:document-lineage` §6 step 3 ends a line by it.
- **`switch_agreed`** — after *Go on without it* alone, the documents whose gate would ask to switch this checkout to the default branch, which the question has said that going on does. The `specs-git` skill's *What a call returns* reads it, so that the user is not asked twice, and prints **`switched`** once such a gate has made the switch. After any other outcome both are empty.
- **`tips`** — after *Go on without it* alone, the commits the user went on without. A later look of the same run, for another Epic, names that Epic's own documents alone, and passes `--answered=<commit>` for each: such a tip is told and not asked about again. Another session asks again. No answer outlives the run.

## The stop

A user halt, so `emit-block` does not fire. It ends the run as your command's *Ending early* ends a stop:

```
<COMMAND>_NEWER_VERSION_WAITS: <lines> This run stops here and writes nothing more[ for <key>]; what is already written stays as it is. <needs> Then re-run '<the command as typed>'. Ignored, this command <asks about it | stops on it> on each run until then.
```

- `<COMMAND>` — your command's name in capitals, `_` for each `-`: `DESIGN`, `BRD_PACKAGE`.
- `<lines>` and `<needs>` — the entries of `stop.lines` and `stop.needs`, verbatim, in order, a blank between two. Keep each line break in an entry, the one at its end too: a command stands on a line of its own there, and a word behind it would be copied with it.
- ` for <key>` — only on a later pass of a loop that has written another folder's document already: this folder's key.
- `stops on it` where `ask` was null.

It has the user act on the specs checkout, so the `specs-git` skill's *`open-runs`* binds it: where that names an open run, its lines stand in place of `<needs>`. The forge makes the merge it names, so that section's *`ignored`* call is due only where there is no `origin`, over the paths of `docs`.

**A run folder that this session opened new, in a run that has finished no unit, goes with the stop**, or the next run would ask whether to resume it: in place of `run-stop-line`, run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/run-folder.py" close '<run_folder>'`, print nothing of it, and carry `run_folder: unavailable`. On exit 9 another session has taken the run over: your command's taken-over stop takes the place of this one. Any other folder takes `run-stop-line`.

## `first`

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/waiting-versions.py" first --specs "${SPECS_PATH-}" --default-ref '<default-ref>' --key <KEY> --path='<folder>/<file>'
```

`<KEY>` is the folder's key, and `--areas` goes behind for the ARD of an Epic. It takes no `--command` and no `--started`. Print nothing of its JSON here: `copies`, `unread` and `unnamed` are read by the text that sent you, `product-workflows:branch-copies` §1, which also says what stands behind the line of an exit other than 0.

## `pending`

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/waiting-versions.py" pending --specs "${SPECS_PATH-}" --default-ref '<default-ref>' --command /<name> --started <stamp> --prefix <prefix> --path='<path>'
```

One `--prefix` for each prefix and one `--path` for each document that the sentence names. Print nothing of its JSON, and of an exit other than 0 the line on stderr alone: the text that sent you says what each means.

- **`pending`** — an entry for each branch and document: `branch`, `ref`, `path`, `line`, which says it, `finished`, whether the copy there carries `upstreams:`, and `at`, where the branch holds it: null where a folder's name there is one no command may hold, and then nothing of it is read from the branch.
- **`unread`** — `branch`, `ref` and `path` of each that git could not read.
- **`unnamed`** — how many branches with such a change, or that git could not read, have a name no line may show; **`more`** — how many entries are left out.
