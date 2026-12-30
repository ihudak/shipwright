---
name: sibling-epics
description: Runs workflows-core's sibling-epics.py for a command on one Epic — what the other Epics of its PRD, merged or on a branch, say about it, which files their designs and its own both change, and which threats their designs have taken — and prints the path of the index it wrote, or one line saying why it did not run. Lays the threats a run takes for another design's beside that design's words, reads the check of them, and looks up what sibling-reader quotes. Fetches the siblings' branches, then reads git objects only. Called by commands only, never by an agent.
user-invocable: false
allowed-tools: Bash
---

# sibling-epics — what the other Epics of a PRD say about one of them

The argument is flags, each value between single quotes, in this order: `--ref '<default-ref>'`, `--epic '<the Epic's key>'`, `--epic-folder '<the Epic's folder, relative to $SPECS_PATH>'`, then, where the caller gives them, `--draft '<absolute path of its design.md>'` and `--since '<index.json of an earlier call>'`. The skill adds `--specs` and `--out` itself. `workflows-core:sibling-epics` is the rule and `${CLAUDE_PLUGIN_ROOT}/scripts/sibling-epics.py` computes it. A request between Epics, an answer to one and a need are no entry of its lists: those come from the `epic-requests` skill (`workflows-core:epic-requests`). This text is what your run executes: making the call reads nothing more.

**A value that holds a single quote or a line break is never passed.** Where one does, or a flag is any other, stands out of that order or comes twice, or `--ref`, `--epic` or `--epic-folder` is missing, run nothing: print `sibling-epics: not run (usage: the argument is not the flags the skill takes)`, and no path.

Make one Bash call, with a timeout of 120000 ms:

```bash
(
out=$(command mktemp -d "<scratchpad>/dw-sibling-epics-XXXXXX" 2>/dev/null) || { echo 'sibling-epics: not run (no temporary folder could be made)'; exit; }
err=$(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sibling-epics.py" collect --specs "${SPECS_PATH-}" <flags> --out "$out" 2>&1 >/dev/null); code=$?
if [ "$code" -eq 0 ] && [ -s "$out/index.json" ]; then printf '%s\n' "$out/index.json"
else command rm -rf -- "$out"; case "$err" in 'sibling-epics: not run ('*')') printf '%s\n' "$err" | head -n 1 ;; *) printf 'sibling-epics: not run (the script exited %s)\n' "$code" ;; esac
fi
)
```

- `<flags>` is each flag as the argument gave it, its value between single quotes.
- `<scratchpad>` is the scratchpad directory your session names. Where it names none, or one that does not exist, write `command mktemp -d -t dw-sibling-epics-XXXXXX` where the call has `command mktemp -d "<scratchpad>/dw-sibling-epics-XXXXXX"`.
- Where your run took `$SPECS_PATH` from an answer rather than from the environment, open the call with `export SPECS_PATH='<the value>';`.

**Three more forms work on an index already written**, and take the argument's first word and its flags in this order: `pair --index '<index.json>' --sorted '<file>' --interfaces '<file>' --model '<KEY>=<threat-model.md>'`, the last once for each model, `judge --index '<index.json>' --reply '<file>'`, and `quotes --index '<index.json>' --reply '<file>' --own '<file>'`, the last once for each document of the Epic, every path absolute. A document that `--sorted` names to rule a threat out is known by its file's name, so a copy of it keeps that name, `specification.md` or `ard.md` say, in a folder of its own. `<file>` behind `--reply` holds the agent's answer, or is that agent's own transcript, a `.jsonl` file, of which the script reads the last report alone. A design that has no such index gives `pair` and `judge` `--folder '<an empty folder>'` in place of `--index`, the same one for both, and `pair`, on an Epic's design, `--epic '<its key>'` behind it. The same values are refused. Make one Bash call instead of the one above, and print its output, one JSON object, or its line opening `sibling-epics: not run (`, verbatim, as your last lines:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sibling-epics.py" <pair, judge or quotes> <flags> 2>&1
```

For the first form, print the call's one line, verbatim, as your last line: the absolute path of `index.json`, or the line opening `sibling-epics: not run (`. Where the call prints nothing — the harness stopped it — print `sibling-epics: not run (the call did not finish)`. The folder is a temporary one: what it holds is a copy, never edited and never committed.
