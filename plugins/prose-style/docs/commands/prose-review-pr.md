# /prose-review-pr

Reviews the markdown files a pull request changed against the active prose style rules — the bundled baseline, plus your organization's overlay where one is configured — and shows each violation in the diff context that introduced it. It reads the files as the pull request has them, whatever branch you stand on.

## Who runs it

You do, by typing it; it is typed-only. It needs no other plugin and no workflow artifact. [Workflow](../workflow.md) shows where it sits beside [`/prose-review-docs`](prose-review-docs.md), which reviews files you name rather than a pull request's changes.

## Synopsis

```
/prose-review-pr <PR number | branch name> [--repo <path>] [--doc-type <type>] [--rules <path>]
```

| Argument | What it does |
|---|---|
| `<PR number>` | All digits, with or without a `#` before them: finds the pull request's head on the git host, or the commit that merged it |
| `<branch name>` | Anything else that is not a flag: diffs the branch against the default branch |
| `--repo <path>` | The repository to read; default, the current working directory |
| `--doc-type <type>` | Severity calibration — `product-docs` (default), `epic`, `prd`, `ard` or `general` |
| `--rules <path>` | An overlay directory to use for this run, in place of the discovered one |

With no target, it asks for a pull-request number or a branch name.

## What it needs

- A clone of the repository, with `origin` the host the pull request is on. You need not check the branch out; a shallow clone may lack the history the diff needs, and the run then says to run `git fetch --unshallow`.
- Optionally, `vale` and a Vale configuration in the repository. Without either the review still runs, and the report says Vale was not available.
- Nothing else: no configuration and no environment variable.

## What it does

1. Fetches, and finds what the pull request changed. A number is looked up as the head GitHub, GitLab or Bitbucket Server keeps for the pull request, open or merged, a fork's included; where the host gives none, as the commit whose subject names it (`Merge pull request #<N> …`, `Pull request #<N>: …` or `… (#<N>)`). Where neither names it, the run asks you for the source branch; it never picks one because its name holds the number. A branch name is diffed against the default branch; one that branch already holds whole leaves nothing to compare, and the run says so. An open pull request into another branch, or a GitLab merge request merged into one, is compared with the default branch too, and no option names another, so the report then also lists what only that other branch holds. The report says which commit it read, what it compared it with, and whether a fetch failed.
2. Copies the changed `.md` files, as the pull request has them, into a scratch folder that it removes at the end, leaving out `CHANGELOG.md`, `README.md`, `CONTRIBUTING.md`, `RELEASING.md` and anything under `node_modules/`, `vendor/`, `build/` or `dist/`. Your checkout is neither read for them nor changed. A file the pull request deleted is skipped and listed, and so is one git cannot read, or whose path holds a line break or a `..`.
3. Runs `prose-style-checker` on those copies, under the rules of the repository.
4. Runs Vale where `vale` is installed and your checkout carries a Vale configuration at or above a changed file — on that configuration alone, never merged with your global one; one that only the pull request holds is not used — and lists its findings in a section of their own.
5. Reports the violations by file, each beside the diff hunk it falls in.
6. Offers to fix the safe ones through `prose-fixer`, in the files your checkout holds exactly as reviewed. It names the others: check out the version you want fixed and run [`/prose-review-docs`](prose-review-docs.md) on them with `--fix`.

## What it produces

A report opening with a summary — the commit reviewed and what it was compared with, the files changed, the `Rules:` line naming the rule set and the dialect the checker used, and the counts by severity — then the violations by file in diff context, Vale's findings where it ran, the deleted files it skipped, any file it could not review, and the three fixes worth making first. **It changes no file during the review.** Only when you accept its fix offer does `prose-fixer` edit the files in your checkout, applying the mechanical fixes and leaving the rest for you.

## See also

- [`/prose-review-docs`](prose-review-docs.md) — the same review over files or directories you name, with `--fix`.
- [The overlay](../reference/overlay.md) — what the `Rules:` line reports, and how to add your own rules.
- [Agents](../reference/agents.md) — the checker and the fixer, and the violation schema.
