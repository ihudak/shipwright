# Entry-point rules

## A second argument that names no part

Read the reference's index.

These entry points have a file of their own: `gamma check-it`, `gamma look-it` and `gamma make-it`. Each one's
file is `${CLAUDE_PLUGIN_ROOT}/reference-parts/<the reference>/<the entry point>.md`.

**Three entry points of `gamma` run in a script.** A request `args: "gamma check-it"`, `args: "gamma make-it"`
or `args: "gamma look-it"` reads no reference: it runs the `specs-git` skill, as the loader says. A citation
of `gamma` is a lookup.

The file for `gamma check-it` holds the text
before §1, §1 and §3, and in part §4.0 ("never infer").
The file for `gamma check-it` is what the `specs-git` skill's fallback reads.
The file for `gamma look-it` holds §4.1.
The file for `gamma look-it` is what the `specs-git` skill's fallback reads.
The file for `gamma make-it` holds §2.
The file for `gamma make-it` is what the `specs-git` skill's fallback reads.
A request whose second argument names `check-it` or `look-it` reads no entry point's file. A request whose second argument names `make-it` reads its file and executes the entry point from it.
