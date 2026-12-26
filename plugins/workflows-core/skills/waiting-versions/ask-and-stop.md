# waiting-versions — the run asks about a version that waits, or stops on it

Read where the JSON of a look names this file in `read`. `${CLAUDE_PLUGIN_ROOT}` below is not filled in: it is `workflows-core`'s root, the folder that holds `scripts/` and `skills/`, whichever plugin's run reads this: write it out in a command.

In this order:

1. **`print`** → print every line, verbatim and in order.
2. **`stop`, with `ask` null** → stop at once, by *The stop*, with no question.
3. **`ask`** → **Load the question rules.** Run `Skill(skill: "workflows-core:reference", args: "escalation-rules core")`, unless that text is in this conversation word for word. Then make one `AskUserQuestion` call: `ask.text`, whole, is the question's own text, and `ask.choices` are its options, verbatim and in order, none added. A free-text answer is normalised into one of the two, or the question is asked again.
   - *Stop* → *The stop*.
   - *Go on without it* → the run goes on, and `tips` and `switch_agreed` hold from here on.

What the answer leaves for the rest of the run, beside `not_read` and `docs`, which the skill explains:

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
