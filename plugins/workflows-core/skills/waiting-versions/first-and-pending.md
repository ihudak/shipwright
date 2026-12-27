# waiting-versions — the calls `first` and `pending`

`${CLAUDE_PLUGIN_ROOT}` below is not filled in: it is `workflows-core`'s root, the folder that holds `scripts/` and `skills/`, whichever plugin's run reads this: write it out in a command.

`<default-ref>`, `/<name>`, `<stamp>`, the quoting of a path, the timeout and an answered `$SPECS_PATH` are as in the skill's *The call*.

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

- **`pending`** — an entry for each branch and document: `branch`, `ref`, `path`, `line`, which says it, `finished`, whether the copy there carries `upstreams:`, `unfinished`, whether it carries `unfinished: true` and no `upstreams:`, as a run that stopped leaves one, and `at`, where the branch holds it: null where a folder's name there is one no command may hold, and then nothing of it is read from the branch.
- **`unread`** — `branch`, `ref` and `path` of each that git could not read.
- **`unnamed`** — how many branches with such a change, or that git could not read, have a name no line may show; **`more`** — how many entries are left out.
