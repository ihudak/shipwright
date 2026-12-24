---
name: sibling-epics
description: Runs workflows-core's sibling-epics.py for a command on one Epic — what the other Epics of its PRD, merged or on a branch, say about it, which files their designs and its own both change, and which threats their designs have taken — and prints the path of the index it wrote, or one line saying why it did not run. Fetches the siblings' branches, then reads git objects only, never the working tree. Called by commands only, never by an agent.
user-invocable: false
allowed-tools: Bash
---

# sibling-epics — what the other Epics of a PRD say about one of them

The argument is flags, each value between single quotes, in this order: `--ref '<default-ref>'`, `--epic '<the Epic's key>'`, `--epic-folder '<the Epic's folder, relative to $SPECS_PATH>'`, then, where the caller gives them, `--draft '<absolute path of its design.md>'` and `--since '<index.json of an earlier call>'`. The skill adds `--specs` and `--out` itself. `workflows-core:sibling-epics` is the rule and `${CLAUDE_PLUGIN_ROOT}/scripts/sibling-epics.py` computes it. This text is what your run executes: making the call reads nothing more.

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

Print the call's one line, verbatim, as your last line: the absolute path of `index.json`, or the line opening `sibling-epics: not run (`. Where the call prints nothing — the harness stopped it — print `sibling-epics: not run (the call did not finish)`. The folder is a temporary one: what it holds is a copy, never edited and never committed.
