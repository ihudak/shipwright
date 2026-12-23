---
name: opened-pr
description: Records one branch a handoff pushed, and its pull request where there is one, outside every repository, so that /workflows-core:after-merge can check the merge and clean up. Called by a command's code, documentation, architecture or hand-made specs handoff after its push. Takes its flags in one fixed order, prints nothing or one warning line, and never fails the handoff.
user-invocable: false
allowed-tools: Bash
---

# opened-pr — record a pushed branch for /workflows-core:after-merge

The argument is these flags, in this order, each value but a kind and a number between single quotes: `--repo '<path>' --branch '<name>' --kind <kind> --command '<command>' [--base '<name>'] [--pr <n>] [--url '<url>'] [--key '<KEY>']`. A flag in brackets is left out where your handoff has no value for it.

- `--repo` — the absolute path of the checkout the branch was pushed from.
- `--branch`, `--base` — the branch pushed, and the branch its pull request goes into.
- `--kind` — `specs`, `code`, `docs` or `architecture`.
- `--command` — the running command with its plugin: `/dev-workflows:implement`.
- `--pr`, `--url` — the pull request's number and address, where one is open.
- `--key` — the key of the unit the branch is for.

`${CLAUDE_PLUGIN_ROOT}/scripts/after-merge.py` writes the record, one file per branch under `~/.claude/dev-workflows/opened-prs/`: a later record of the same branch of the same origin replaces the earlier one. It reads origin's host and repository from the checkout itself and never keeps its URL. This text is what your run executes: making the call reads nothing more.

## The argument rule

A branch's name, a path and what `gh` printed are data, and one that holds a quote could end its quotes and run what follows. So read the argument in three steps, before any call:

1. **Its words.** Each flag is `--` and the word after it, standing at the argument's start or after a space. Its value is the text after the flag's own space, up to the next ` --` (a space and two hyphens) or the argument's end, with trailing spaces and then one pair of enclosing single quotes taken off.
2. **The order.** The flags come in the order above, each at most once, `--repo`, `--branch`, `--kind` and `--command` always. Where a flag is any other, stands out of that order, comes twice, is missing or has no value, run nothing and print `⚠ the pull request was not recorded for /workflows-core:after-merge (the arguments are not the skill's flags in their order)`.
3. **The characters.** `--kind`'s value is one of the four words, and `--pr`'s is digits alone. Every character of any other value but `--repo`'s is a letter `A`–`Z` or `a`–`z`, a digit, or one of `.` `_` `:` `/` `@` `+` `=` `-`. `--repo`'s value opens with `/`, holds no line break or other control character, and holds a `'` only where it is written `'\''`. Where a value is anything else, run nothing and print `⚠ the pull request was not recorded for /workflows-core:after-merge (an argument holds a character the skill does not pass)`.

Neither line names the value that failed.

## The call

Make one Bash call, with a timeout of 60000 ms, `<flags>` being the argument's flags in their order, each value between single quotes exactly as it was given. The record also says which specs repository the key is of, the one `$SPECS_PATH` names in the call: where this run works in another than its environment's — at a path the user gave when asked, or in the tree of a unit addressed by its path — write `SPECS_PATH='<path>' ` directly after `err=$(`, `<path>` being its top level, and leave that out where it holds a character step 3 does not allow in `--repo`'s value:

```bash
said='after-merge: the pull request was not recorded ('
err=$(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/bounded.py" 30 python3 "${CLAUDE_PLUGIN_ROOT}/scripts/after-merge.py" record <flags> 2>&1 >/dev/null); code=$?
if [ "$code" -ne 0 ]; then
  why="the script exited $code"
  case "$err" in
    *$'\n'*) ;;
    "$said"*')') why=${err#"$said"}; why=${why%")"} ;;
  esac
  printf '⚠ the pull request was not recorded for /workflows-core:after-merge (%s)\n' "$why"
fi
```

## What it prints

- **Nothing** — the branch is recorded.
- **One line beginning `⚠ the pull request was not recorded for /workflows-core:after-merge (`** — it is not. Print that line as it stands, once. Where the call prints nothing because the harness stopped it at its timeout, print it with the reason `the call did not finish`.

Whichever it is, go on with the handoff as it stands: never make the call again, and never push, open or change anything because of it.
