# Entry-point rules

## A second argument that names no part

Read the reference's index.

These entry points have a file of their own: `gamma check-it`. Each one's file is
`${CLAUDE_PLUGIN_ROOT}/reference-parts/<the reference>/<the entry point>.md`.

**One entry point of `gamma` runs in a script.** A request `args: "gamma check-it"` reads no reference: it
runs the `specs-git` skill, as the loader says. A citation of `gamma` is a lookup.

The file for `gamma check-it` holds the text
before §1, §1 and §3, and in part §4.0 ("never infer").
The file for `gamma check-it` is what the `specs-git` skill's fallback reads.
