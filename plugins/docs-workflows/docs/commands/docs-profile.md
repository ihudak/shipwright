# /docs-profile

Scans a documentation repository and writes or refreshes its machine-readable `.dev-workflows/docs-profile.yml` plus complementary CLAUDE.md guidance, as a reviewable PR.

## Who runs it

`/docs-profile` runs outside the role pipeline — no role, no cost-attribution phase (the shared cost rules give it no attribution row, and name it only as a command that emits no cost entry). [Workflow overview](../workflow.md) draws it outside the documentation spine, as the setup utility `/document` reads the output of. It is also one of the two commands here that emit no cost entry, with [`/docs-serve`](docs-serve.md). It does run the shared model-routing classification, though, and classifies itself `SIGNIFICANT`, since a wrong profile steers every later [`/document`](document.md) run.

## Synopsis

```
/docs-profile [<repo-path>] [--inline] [--enforce-model=<model>]
```

`--inline` is stripped from the arguments before the remaining token is read as the optional docs-repo path (Phase 0). `--inline` is the flag `/document` (keyed mode) passes when it invokes this flow itself, from its own Phase 0 — it takes a deterministic branch name in place of the one a standalone run builds from the repository's convention, and, instead of drafting a pull request, asking to push it and reporting, hands `/document` the branch and commit it made, any stash record, and the fixed-port and dev-server command defect lists its own report would carry (below); `/document` drafts the single pull request and shows you those lists. Where a branch of that name is already there, left by an earlier inline run that stopped after profiling, it stops with `DOCS_PROFILE_BOOTSTRAP_BRANCH_EXISTS`, naming the branch, its base and where it forked, rather than switch onto it — at once, before it scans the repository or asks anything; delete or merge that branch, then re-run.

Only one of the three run flags applies to a **standalone** run: `--enforce-model=<model>` (or `WORKFLOWS_ENFORCE_MODEL`) pins both the Phase 2 detection dispatch and the Phase 3 synthesis dispatch to one model, bypassing the Sonnet-detection / Opus-synthesis split described below. `--skip-costs` and `--skip-feedback` do not apply — this command emits no cost entry and dispatches no `impl-maintenance` — so either, given explicitly, is reported ignored rather than acted on. **`--inline` never re-strips these from its own arguments**: `/document` (keyed mode) Phase 0 constructs that run's whole argument list itself (the resolved docs-repo directory and `--inline`), which never carries a run-flag token, so this run instead inherits the flag settings `/document` already resolved at its own Mode detection — its enforced model, where set, reaches this run's Phase 2 detection and Phase 3 synthesis dispatches the same way.

## How it runs

A dotted edge is a stop, a Cancel, or a refresh that writes nothing but the profile's redaction. The run has no emitter tail: it records no cost entry and dispatches no maintenance agent.

```mermaid
flowchart TD
    p0["Phase 0 — Resolve and validate: the docs repo and its rung, a writable git work tree"]
    p0 -.->|"NOT_A_GIT_WORKTREE, REPO_NOT_WRITEABLE, or DOCS_PROFILE_BOOTSTRAP_BRANCH_EXISTS under --inline"| halt["Stop and report — no profile written, save its redaction where that rewrote it"]
    p0 -.->|"standalone: RUN_FLAGS_BAD_MODEL or RUN_FLAGS_MODEL_UNAVAILABLE, or Cancel at the repository question"| halt
    p0 --> d0{"A docs-repo signal in the repo or at its top level?"}
    d0 -.->|"none — Cancel at Profile it anyway?"| halt
    d0 -->|"yes, or Proceed"| p1["Phase 1 — Model routing: SIGNIFICANT"]
    p1 --> p2["Phase 2 — Detect: a read-only general-purpose agent @Sonnet"]
    p2 --> p3["Phase 3 — Synthesize the draft profile: a general-purpose agent @Opus, then a program measures where the pages keep their images"]
    p3 --> p4["Phase 4 — Confirm and fill gaps, and on a refresh a field-level diff against the existing profile"]
    p4 --> d4{"Anything to write?"}
    d4 -->|"a new profile, or Apply the diff"| p5["Phase 5 — Write as a reviewable PR: branch, profile and CLAUDE.md additions, format, commit, and on a standalone run the PR draft and one question: push and, on GitHub or GitLab, open the PR — never merged"]
    d4 -.->|"Keep existing, write nothing — or the diff lists no change"| mode{"Standalone or --inline?"}
    p4 -.->|"standalone: Cancel at the question that shows a first profile with its CLAUDE.md lines"| halt
    p5 -.->|"standalone: Cancel at the dirty-tree question or at the question after a failed pull, or a switch git refuses"| halt
    p5 -.->|"--inline: the same Cancels — /document stops, naming any stash and the branch to go back to"| ret
    p5 --> mode
    mode -->|"standalone"| p6["Phase 6 — Final report"]
    mode -->|"--inline, from /document"| ret["Back to /document, which reports — the branch and commit where Phase 5 made one, any stash record, the fixed-port and command-defect lists"]
```

## What it needs

- **A docs repository** — resolved by the same signal-positive ladder `/docs-workflows:docs-serve`, [`/docs-workflows:docs-brand`](docs-brand.md), [`/docs-workflows:docs-audit`](docs-audit.md), [`/docs-workflows:docs-write`](docs-write.md), [`/docs-workflows:docs-capture`](docs-capture.md), [`/docs-workflows:docs-verify`](docs-verify.md) and [`/docs-workflows:docs-drift`](docs-drift.md) use: the given path, else the working directory when it carries a docs signal, else `$DOCS_PATH` when it carries one, else a search under `$REPOS_PATH` — which counts only a directory holding a `.git` of its own — else a question — each conditional rung tested against a docs-repo signal; the first rung takes an explicit path as given, with no signal test. It must additionally be a writeable git work tree; not a work tree, or not writeable, stops with a named error. The profile is read and written at that work tree's top level — its one home, where every path it records is rooted and every command it records runs — even where the resolved path is a site below it. A resolved target that still carries zero signals — reachable only through that first, untested rung, or through a path typed at one of the resolver's own questions — is not refused: this command asks its own, narrower question, specifically whether to profile it anyway, since a repo the resolver would never have found on its own is exactly the case `/docs-profile` still needs to serve.
- Nothing from `$SPECS_PATH` — the scan and the write both happen inside the target repo itself, and this command runs no specs-preflight and no `commit-artifacts` step.
- **`$GIT_USER_INITIALS`** (optional) — used in standalone mode's branch-naming ladder, both to fill an identity placeholder in a convention the repo already documents, and as the fallback prefix when the repo documents no convention at all.

## What it produces

`<repo-root>/.dev-workflows/docs-profile.yml`, and, where you agree, a few lines in the repository's `CLAUDE.md`, as one commit on a new branch. It then drafts a pull request and asks once whether to push the branch and open it: on GitHub through `gh`, on GitLab with the push itself, on any other host, or where `gh` is missing or not logged in, by printing the draft for you to paste. *Skip* pushes nothing. **It never merges.** After you merge the pull request, run `/workflows-core:after-merge`, which the run names once it has pushed: it checks the merge, brings the documentation checkout back to its default branch and deletes the merged branch. The branch name comes from the repository's convention and is announced in one line, `Branch: <name>`.

Before the commit, the repository's formatter and linter run on the written files, where they take file names. One that names files of its own, as `prettier --write .` does, is not run, and the report says so.

What looks like a password or a token is taken out of the commit message and the pull request before they go out, `[left out: looks like a password]` in its place; [what that does not see](document.md#what-is-taken-out-of-a-text-before-it-goes-out). What looks like a secret in the lines a commit adds is [asked about first](document.md#a-question-about-what-a-commit-adds).

### What it detects

A Sonnet-tier scan reads the repository, and an Opus-tier synthesis turns its report into a draft. The scan looks for:

- the content roots: every `_content` folder, and what the configuration of an MkDocs, Docusaurus, VitePress or Antora site names;
- the scripts of `package.json` that build, serve, lint or format, and, for an MkDocs site without such scripts, MkDocs' own commands;
- for an Antora site, each component and its playbook, by a program (below);
- templating tokens, conventions for branches and links, a rule for images, prerequisites, and announcement pages.

What it could not settle it asks you, and what it built itself from a site's configuration it asks you to confirm. It writes no `builds[]`: which of two configurations is the public one, you say. Where it finds no dev server, the report says so, since [`/docs-serve`](docs-serve.md) then has nothing to start; the profile schema, listed on the [References](../reference/references.md) page, shows the block to write by hand.

### An Antora site

- **Each component is one content root**, the folder that holds its `antora.yml`. Where a playbook in the repository takes folders of it as content sources, by a path or by the repository's own address, only those get an entry. Any other `antora.yml` is named: the run cannot tell a test's or an example's from a component that a playbook in another repository builds. For one of those, add an entry to `spaces` in the profile yourself, with an `id` of its own and its folder as the `content_root`: it counts as a component from then on, and [`/document`](document.md#on-an-antora-site) writes pages there. Where the profile holds such an entry already, the run asks whether to take it out or to keep it. Which branches the playbook reads makes no difference. Where no playbook here takes a folder of this repository, as in one that only holds content, or where one is written in TOML, which the run does not read, each `antora.yml` counts, but for a test's that has a playbook of its own. A component at the repository's top holds its `modules/`, or `pages/`, and its navigation files, and nothing else there. The run prints its name, its version and where its images go, and records none of that, since every run reads it again. You are not asked for a folder for its screenshots.
- **The build it proposes** is `npx antora --log-failure-level=error --asciidoc-sourcemap antora-playbook.yml`. A broken link then fails the build and is named with its line. One that stands on your site today fails it too. It holds back no pull request of `/document`, where the run can prove that it stood there before ([On an Antora site](document.md#on-an-antora-site)). Where a script of yours runs Antora, you see both and choose. A script that passes `--fetch` is proposed without it.
- **What the build runs** is what the playbook names. Where that includes JavaScript of its extensions, or sources on a server, the question says so.
- **No build is recorded, and the report says why**, where no playbook is found in the repository, where its path holds anything but ASCII letters, digits, `.`, `_`, `-` and `/`, or opens with a `.`, and for Antora 2. Where there are several playbooks, you are asked which.
- **A preview server** is recorded only where `package.json` holds its package. It shows the site as it was last built.
- Antora 3.1 leaves out a component that has `pages/` beside its `antora.yml` and no `modules/`, and says nothing of it. Antora 3.2 builds it.

### Where images go

This is measured, not judged. A program reads the last commit and finds which committed images each content root's public pages reference by relative path. It sets `images.root`, the folder new screenshots go to, under `images.policy: in-repo` alone:

- **All in one folder that holds no page**, such as `docs/img` or a Docusaurus site's `static/img`: that folder is recorded.
- **Beside the pages, or in several folders**: you are asked. A content root as the answer puts each page's screenshots in a folder named after the page, beside it. Where `docs/assets` lies in no content root and one folder is all there is, *Leave images.root unset* is offered too; every public image is then refused until you set it.
- **No image yet**: nothing is recorded, and `docs/assets` applies where a content root holds it. Otherwise each command that would place a public image names `images.root` as the field to set.

Only a folder with a plain path is recorded: ASCII letters, digits, `.`, `_`, `-` and `/`, opening with a letter, a digit or `_`, as [`/docs-capture`](docs-capture.md) requires. GitBook's `.gitbook/assets`, or a folder with a space in its name, never is. The report gives the counts.

### What a refresh changes

An existing profile is never silently overwritten. You see a field-level diff and confirm it.

- A change is proposed only where the scan found a value that differs. A field it found nothing for is kept and listed as kept, and nothing is ever deleted for not being found.
- A code repository's `path` goes with the next change you apply, and its `origin` takes the form a run writes now: a repository is found by its name and its `origin`.
- A space is recognised by its content root, so the name you gave it stays. Another wording of a rule, a link convention or a prerequisite is no change.
- *Keep existing, write nothing* ends the run with no branch, no stash and no commit. So does a diff with no change, without asking.
- An `images.policy` that is still a sentence, from before it became one of three values, is replaced, or asked for.
- A change that would strand units already captured names them first, says which of them [`/docs-write`](docs-write.md) would refuse, and how to capture them again.
- The profile is read again after the run has brought the default branch up to date. Where a colleague's version came in, the diff is made again over that one and you are asked again.

### The lines for CLAUDE.md

They steer every later session in that repository, so you see them before they are written: with the whole new profile on a first run, and at the end of the diff on a refresh. A first run lets you write the profile alone. What `CLAUDE.md` already says is left out.

### Fields that are yours

**`documentation_paths`** names documentation the other fields do not locate: navigation data, data files a site generator renders, code samples. Nothing the scan detects says where those are, so it never writes the field, and a refresh keeps yours as written.

- The commit scan of `/document` and [`/release-notes`](release-notes.md) takes a commit that touches only those paths as documentation, never as built work.
- [`/docs-write`](docs-write.md) tries the files it names when it places a new page in the navigation, and keeps every file under it out of what it takes for the product's code, as [`/docs-verify`](docs-verify.md), [`/docs-capture`](docs-capture.md) and [`/docs-audit`](docs-audit.md) do.
- It never decides where a page is written. Where [`/document`](document.md)'s own commit touches a path outside the documentation the scan knows, that run names the path and this field.

`builds[]`, `generator`, a server's `visibility` and its `public_base_url` are yours too: no scan looks for them.

### The `{port}` token

A dev server's `command` gets the `{port}` token only where the detected command already names that server's port as a literal number, which the token then replaces, or where the run wrote MkDocs' own serve command itself. The token is how [`/docs-serve`](docs-serve.md) serves on a port other than the configured one. Where the port lives inside a script instead, as in `pnpm cloud:start`, the command is written as detected, and the report lists it as **fixed-port**: `/docs-serve` cannot fall forward from a collision on it, and `--port` cannot move it. This command never invents a flag or an argument-forwarding form to pass the port through. Whether a tool accepts one depends on the tool, and the schema's field rule shows how to add the token by hand where it does. A token you add by hand survives a refresh, whether it stands in place of a port the command already names or in arguments you forward after the detected command, as in `pnpm docs:start -- --port {port}` where the scan finds `pnpm docs:start`: the refresh treats either as the command it detected, keeps yours, and lists it in the diff as kept. A command you rewrote in any other way is compared as written, so the diff proposes the detected form in its place — shown, never applied unconfirmed.

### Commands the report warns about

The report also lists the dev-server commands that break the schema's field rules in the ways it checks — one that binds only the loopback; one that detaches its server, `astro dev` without `ASTRO_DEV_BACKGROUND` set and `astro preview` without `ASTRO_PREVIEW_BACKGROUND` among them, since Astro 7 detaches its dev server wherever it detects an agent, and Astro 7.2 its preview server; and a VitePress or Astro command that moves off a busy port instead of failing, as VitePress does without `--strictPort` and Astro does without `vite.server.strictPort` in its configuration, its command line having no such flag — each with the rule it breaks and how to fix it. VitePress and Astro are the two tools whose pinning it checks: whether a command running another tool moves off a busy port, and what would pin it, is that tool's own behaviour, which the command has no verified form to judge, so the report neither lists nor clears such a command. It fixes none of them itself: which flag or setting a tool takes is the tool's business, so the command stays as detected and you edit it, or the tool's configuration, by hand.

## Gates

There is no reviewer agent, and nothing reviews the profile once it is written: every checkpoint is a question to you. The run asks, where it applies:

- whether to go on when the repository shows no sign of being documentation;
- each field the scan could not settle, and the folder for screenshots;
- a field-level diff before an existing profile changes, or the profile and the lines for `CLAUDE.md` on a first run;
- on an Antora site, which command builds it, which playbook, where there are several, and whether to take out or keep an entry whose component no playbook in the repository takes;
- a prefix for the branch, where none is found in `$GIT_USER_INITIALS`, in git's `user.initials` or among your branches: `docs/`, or your initials;
- what to do with uncommitted changes, before anything is written;
- after the commit, whether to push.

### Cancel, and what stays

- **At the question on uncommitted changes**, nothing more is written and nothing is committed. Where the run had taken a credential out of the profile, that rewrite stays in your checkout for you to commit.
- **After a pull that failed**, the repository stands on its default branch. The run names the branch you were on and the command that goes back; where the name of that branch holds characters the plugin will not write into a command, it gives the commit instead.
- **A stash you chose** is never applied. It is named with the commands that restore it. It never takes a walkthrough or a capture's record that is not committed yet: those stay where they are, and the report names them.

Run inline, all of this goes back to `/document`, which stops with `PROFILE_REQUIRED` and says it there.

### Bringing the default branch up to date

The profile's branch is cut from the default branch, which the run first switches to and pulls. A branch of its own from an earlier run that was never merged is gone on with; where each was merged, squashed or not, the run takes a new name and starts from the default branch.

- **The pull never waits for you.** One that would need a password, a passphrase or a host key, or that takes more than 60 seconds, fails, and the run asks whether to go on from the branch as it stands. The question gives git's exit status and each file in the way, never git's own message, which can quote the remote's address with a credential in it.
- **A file your repository ignores is never replaced.** Where the default branch now tracks one, the question says so: move the file away and run again. **Nor is work in a submodule taken away**, which git does without a word where the default branch has a file or a link in the submodule's place: the run does not make that switch or pull, names the submodule, and gives the command that brings the work to safety.
- **Commits of your own on the default branch**, not on the remote, are counted in the question, since the pull request would carry them.
- **A profile the run has just rewritten** can stop the pull too. Where a teammate committed the same rewrite, the run settles that itself; otherwise the question says so, and recommends nothing.
- **A switch git refuses** leaves you on your branch. The run stops and says, for each file in the way, whether to commit it, stash it or move it away, or which worktree holds the branch.

## Example

```
/docs-workflows:docs-profile ~/repos/example-docs
```

Detects its content roots, drafts `spaces[]` and `dev_servers` from the Sonnet-tier scan, synthesises the full profile on Opus, asks about any field the synthesis flagged as unconfirmed, writes `.dev-workflows/docs-profile.yml` plus CLAUDE.md additions on a new branch, commits, prints the drafted PR title and body, and asks whether to push the branch and open the pull request.

## See also

- [`/document`](document.md) — keyed mode's Phase 0 consumes this profile, and can invoke this command inline (`--inline`) when none exists yet.
- The model-routing `classification` reference (shipped in `workflows-core`, listed on its References page) — the `SIGNIFICANT` classification and the Sonnet-detection / Opus-synthesis model split this command applies.
- [Workflow overview](../workflow.md) — where this command sits among the setup utilities.
