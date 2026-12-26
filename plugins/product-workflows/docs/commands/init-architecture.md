# /init-architecture

Sets up an architecture repository for a project that has none: a foundation with its own checks, a technology radar from the project's package files, and standards from the documents you name. You approve each part before it is written, and the run opens one pull request. Run it again in a repository that is set up to add standards from new documents.

## Who runs it

The product architect, at the start of a project or when its team decisions have outgrown the ARDs they stand in, and again whenever a document with new rules arrives. For the first run, start it in a session whose project is a new git repository holding at least one commit. To make one:

```bash
mkdir acme-architecture && cd acme-architecture
git init -b main && git commit --allow-empty -m "Initial commit"
```

Where the repository has a remote, push `main` before you run the command: the first branch a new remote receives becomes its default.

## Synopsis

```
/product-workflows:init-architecture [--skip-feedback] [--enforce-model=<model>]
```

- It takes no other argument: everything else is asked.
- Run flags: `--skip-feedback` and `--enforce-model`. The command emits no cost entry, so `--skip-costs` does not apply.

## How it runs

```mermaid
flowchart TD
    repo["a new repository, with one commit"] --> guards["Phase 0 — Guards: is it empty, clean and pushed?"]
    guards -->|"it is set up already"| already["asks: add standards from documents, or stop"]
    already -->|"the model gate, then documents and clones"| standards
    guards --> gate["Phase 1 — Classify + model gate"]
    gate --> ask["Phase 2 — Three questions: project and approver, code clones, documents"]
    ask --> found["Phase 3 — Foundation: guides, catalog, glossary, templates, ADR-0001, tests"]
    found -->|"Go ahead — first commit"| radar["Phase 4 — Radar: package and container files, languages and pipeline, read by a bundled script"]
    radar -->|"you name what goes to hold or retire — second commit"| standards["Phase 5 — Standards: chapter-planner drafts them, each rule with its section"]
    standards -->|"active, draft or left out, then chapter-reviewer — third commit"| handoff["Phase 6 — Hand off: one pull request"]
    handoff --> maint["Phase 7 — Session maintenance and feedback"]
    maint --> next["merge it, then set ARCHITECTURE_REPO_PATH"]
```

1. **Three questions, once.** The project's name and who approves its decisions; which code clones under `$REPOS_PATH` belong to it; and which documents state its rules — a contract, a technical specification, a security policy. *None* is an answer to the last two, and leaves the radar or the standards out.
2. **Foundation.** `README.md` and `CONTRIBUTING.md`, a catalog (`index.yaml`), a glossary, a template each for an ADR, a standard, a pattern, a principle and a radar kept by hand, ADR-0001, which records that decisions are kept here, and tests that hold all of these to one another. On GitHub or GitLab it offers a pipeline file that runs them. A file you already have is shown beside the new one, and you choose; a `.gitignore` only gets the lines it lacks.
3. **Radar.** A bundled script lists what the clones' package and container files declare, with each version and the line that says so, and what no package file says: the languages of the source files, Docker, the pipeline and Claude Code plugins, each with its number of files. You see the technologies grouped, with those that do the same job side by side, and name any to put in `hold`, `retire`, `trial` or `assess`. The rest are `adopt`, meaning in use. Supporting packages, the project's own and those only a test's fixture asks for are left out, and named in a file.
4. **Standards.** `workflows-core:chapter-planner` (Opus, read-only) reads your documents from start to end and drafts one standard per area, each rule citing its section. You decide for each: `active`, binding from the day it merges; `draft`, kept and binding nobody; or left out. Two sections that cannot both be followed are put to you first. `workflows-core:chapter-reviewer` (Opus, read-only) then holds the standards to the documents.
5. **Hand off.** One pull request, with a commit for each part, so that each can be reviewed alone.

**Adding standards later.** In a repository that is set up, the command asks whether to add standards. It then asks for the documents, and for the clones in which it looks for what is not built yet, drafts and reviews as in step 4, and opens a pull request with the new standards alone. Those already there are never changed: a rule one of them states is not written twice, and a rule that contradicts one, or an accepted ADR, is left out and shown with both sides quoted. It needs an `index.yaml` and a `templates/STD-template.md`, which every repository this command set up has.

**Patterns and principles are never written.** On the first run the report lists up to ten candidates with their evidence, for you to write or ignore.

## What it needs

- **A git repository**, new or set up by this command, clean, on its default branch, with nothing its remote lacks.
- **`python3`** — the foundation, the inventory and the radar are the bundled script `scripts/architecture-init.py`'s. `uv` is optional: it runs the repository's own tests, on your machine, after each part is written, and once before anything is proposed where the repository has tests already; without it the run says they did not run.
- **`$REPOS_PATH`** (optional): the code clones the radar is read from, each at its default branch as last fetched. The bundled script reads them, running no program a clone's own git configuration names and fetching nothing: in a partial clone, made with `--filter`, a package file that was never fetched is listed as one it could not read, YAML files that may be Compose files together in one line, and a clone that lacks a whole folder stops the run.
- **`$SPECS_PATH`** (optional): only the session's feedback goes there. A project may set this repository up before it has any specification.
- **`gh`** (optional): it opens the pull request. On GitLab the push opens the merge request itself; on another host `gh` does not serve, the branch is pushed and you open the request yourself; with no remote, the result stays a local branch.

It reads npm, Composer and Python package files, Dockerfiles and Compose files. Compose files are known by their content, whatever their name. Others, such as `go.mod`, `pom.xml` or Terraform files, and those in hidden folders, are named as not read, one line for each kind; a project with no file it reads still gets its languages, its containers and its pipeline listed. A script whose name has no ending, such as `bin/deploy`, is not counted. Packages copied into a `vendor` folder are not the project's own and are left out. You can name a technology no file declares, such as a managed database. A package asked for by a URL is listed without the URL, which can hold a password. Documents are read as Markdown, plain text or PDF; for a Word file it asks for a PDF export.

## What it produces

A branch in the new repository with the files above, `radar/radar.yaml`, `standards/<area>/STD-<AREA>-NNN-<slug>.md` for each standard you kept, and `applied.yaml`, the ledger [`/apply-decisions`](apply-decisions.md) goes on with. A run that adds standards writes the new standards and their catalog entries alone. The standards quote your documents, so name only those that everybody who can read the repository may see.

The report accounts for every section of every document: covered by a standard, left out by you, not a rule for this repository, or not read. A long document is read on its own, and one that cannot be read costs only itself.

What looks like a password or a token is taken out of the commit message and the pull request before they go out, `[left out: looks like a password]` in its place; [what that does not see](promote-decisions.md#what-is-taken-out-of-a-text-before-it-goes-out). What looks like a secret in the lines a commit adds is [asked about first](promote-decisions.md#a-question-about-what-a-commit-adds).

## Gates

Each of these stops the run before anything is written, and says what to do:
- `INIT_NEEDS_REPOSITORY`, `INIT_READ_ONLY` — no repository, one with no commit, or one it cannot write;
- `INIT_ALREADY_SET_UP` — the repository was set up in another way, and standards cannot be added to it: it has no `index.yaml`, or no `templates/STD-template.md`;
- `INIT_HAS_DECISIONS` — it holds ADRs, and neither a catalog nor a radar: a code repository, or decisions kept by hand;
- `INIT_RUN_PENDING` — an earlier run's branch, or one with new standards, is not merged: merge it, or delete it;
- `INIT_NOT_CLEAN`, `INIT_WRONG_BRANCH` — uncommitted files, or a checkout off the default branch. A file that git-lfs or another filter covers counts where it was written since git last looked at it, even if its content is the same, and the stop says so: your own `git status` settles it;
- `INIT_PUSH_FIRST`, `INIT_PULL_FIRST` — the remote is empty or lacks commits of the default branch, or holds some this clone lacks;
- `INIT_NEEDS_ORIGIN` — the remote has another name than `origin`;
- a session not on Opus, Fable or Mythos, unless you override.

A repository that holds other files, such as code, asks first and recommends a new one. When you add standards to a repository that is set up, or set one up that holds tests already, those tests run first. One that fails already is named, and the run asks whether to go on, stopping recommended (`ARCHITECTURE_TESTS_FAILING`): such a test cannot check what the run writes. Tests that leave files in the clone stop the run too (`ARCHITECTURE_TESTS_WRITE`). A test that fails once the run has written something stops it on its branch, with the parts already committed left there, and says how to finish or drop them; a file of your own in the repository is never among what it tells you to delete. The reviewer's `BLOCK` takes one round of fixes; whatever it still finds is shown before you are asked to push.

## Example

```
/product-workflows:init-architecture
```

You name the project, two code clones and the contract's technical annex. The radar lists 34 technologies, and you put one of the two form libraries in `hold`. Of nine standards drafted from the annex you make seven `active`, keep one as `draft` and leave one out. The pull request holds three commits.

## What it offers next

It asks no next-step question. The report names what follows: merge the pull request, then run `/workflows-core:after-merge`, which pulls the clone, or pull it yourself; after a set-up, also set `ARCHITECTURE_REPO_PATH` to it. That command also checks the merge, deletes the merged branch, and names the commands below and, where it is not set, the variable. Where the run did not push the branch, that command has nothing to go by, and the report names the pull alone. Where the specs repository holds ARDs already, run [`/harvest-decisions`](harvest-decisions.md), [`/promote-decisions`](promote-decisions.md) and [`/apply-decisions`](apply-decisions.md), in that order, to bring their decisions in.

## See also

- [`/apply-decisions`](apply-decisions.md) — carries accepted decisions into the repository this command sets up.
- [`/create-ard`](create-ard.md) — grounds on it.
- [Workflow overview](../workflow.md#architecture-knowledge-base) — where it stands.
