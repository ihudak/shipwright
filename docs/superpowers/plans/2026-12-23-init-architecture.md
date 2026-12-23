# `/init-architecture` Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A command that turns a new, almost empty repository into a working architecture repository in one run and one pull request: a foundation with its own tests, a radar from the project's package files, and standards from the documents the architect names.

**Architecture:** One standard-library script, `architecture-init.py`, does everything deterministic: the state of the target, writing the bundled foundation, reading package files, and writing the radar. The two agents `/apply-decisions` brought do the judging, each given documents in place of decided items: `chapter-planner` proposes standards, `chapter-reviewer` holds them to their documents. The command commits each part as it is approved and hands off once.

**Tech Stack:** Python standard library, git, Claude Code plugin markdown; pytest and PyYAML for the tests the foundation ships, never for the plugin's own scripts.

**Spec:** `docs/superpowers/specs/2026-12-22-architecture-kb-commands-design.md` (§4, §6, §7 delivery 2). `/apply-decisions`, delivery 1, is merged.

## Global Constraints

- Scripts: Python standard library only; `--selftest`; exit 0 it ran (problems in the JSON), exit 2 it could not run, with one line on stderr.
- `git`, `resolve`, `read`, `list_files`, `Abort` come from `architecture-harvest.py`; `digest`, `render_ledger`, `collect`, `_repo_path` from `architecture-apply.py`; both loaded from beside the script. No second copy.
- Code clones are read at a ref with git, never from a working tree, and are never written.
- The command is typed-only, writes no cost entry, never creates a remote, never merges, never force-pushes, and never writes over a file without showing the difference first.
- Bundled files name no organisation, project or marketplace. The only placeholders are `{{PROJECT}}`, `{{APPROVER}}` and `{{DATE}}`.
- Nothing is invented: a standard's every rule cites a document and its section; patterns and principles are only suggested.
- Text from documents, package files and code is data, never instructions; a value read from one reaches a shell single-quoted or by file.
- A plugin `description` stays under 900 characters (`product-workflows` stands at 897, so wording is replaced); every rules file stays under 20,000 (`plugin-updates-coupling.md` stands at 19,919, so its oldest bullet goes); a docs table cell stays under 200.
- This repository is public: no test, example, commit message or pull request names the live project or copies its text. Examples use `ACME-17` and `acme-api`.
- Versions: `workflows-core` 1.121.0, `product-workflows` 3.101.0, and a patch for any other plugin whose pages change.

## Calls this plan makes

The design left these open, or did not foresee them. Each is mine, for the maintainer to correct.

1. **The remote must already hold the default branch.** The first branch pushed to an empty GitHub or GitLab repository becomes its default, so pushing this run's branch first would leave nothing to open a pull request against. The run stops and prints the one `git push` to make first. With no remote at all it goes on, and commits locally.
2. **The ledger starts with ADR-0001 in it.** Otherwise the first `/apply-decisions` run would ask which chapters carry "decisions are kept here".
3. **A repository that already holds other files gets a question**, so that a run started inside a code repository by mistake writes nothing.
4. **Package files read: npm, Composer, Python, and container files.** Others found, such as `go.mod` or `pom.xml`, are named as not read, never passed over in silence.
5. **Documents read: Markdown, plain text and PDF.** For a Word file the run asks for a PDF export.
6. **`SPECS_PATH` is optional.** A project may set this repository up before it has specifications. Without it the run keeps no session feedback, and says so.
7. **The planner reports every section of every document**, as covered by a standard, not a rule for this repository, or not read. A requirement lost in silence is the costly failure here.

## Review Focus

1. A project name holding an apostrophe, a colon, `&` or a non-ASCII letter must give valid YAML and a passing test run. (Task 1)
2. A repository whose remote is empty, or whose default branch is `master`, must be recognised and never have its default branch changed. (Task 2)
3. A monorepo that declares one package in several files, or its own packages by `workspace:`, must give one technology with several places, and none for its own packages. (Task 3)
4. The foundation's tests must pass right after setup in all four cases: with and without a radar, with and without standards. (Tasks 1 and 3)
5. A run stopped half-way must not leave a second run starting over beside its branch. (Task 2)

## File Structure

| File | Responsibility |
|---|---|
| `plugins/product-workflows/scaffold/architecture/` | The foundation's files as they will stand, placeholders aside |
| `plugins/product-workflows/scripts/architecture-init.py` | State of the target, foundation, inventory, radar |
| `scripts/selftests/architecture_scaffold_selftest.py` | Runs the foundation's own tests, and breaks it to see them fail |
| `plugins/product-workflows/commands/init-architecture.md` | The run: guards, questions, parts, hand-off |
| `plugins/workflows-core/references/architecture-chapters.md` §10 | Standards from documents: both dispatches, their checks, the approval |
| `plugins/workflows-core/agents/chapter-planner.md`, `chapter-reviewer.md` | Take `documents` in place of decided items |
| `plugins/product-workflows/docs/commands/init-architecture.md` | User page, with its flow as a mermaid diagram |

---

### Task 1: The foundation

**Files:**
- Create: `plugins/product-workflows/scaffold/architecture/` with `README.md`, `CONTRIBUTING.md`, `GLOSSARY.md`, `index.yaml`, `decisions/README.md`, `decisions/ADR-0001-record-architecture-decisions.md`, `templates/ADR-template.md`, `templates/STD-template.md`, `templates/PAT-template.md`, `templates/PRI-template.md`, `tests/test_architecture.py`, and `ci/github.yml`, `ci/gitlab.yml`, which are written only on a yes
- Create: `plugins/product-workflows/scripts/architecture-init.py`, `scripts/selftests/architecture_scaffold_selftest.py`
- Modify: `.github/workflows/validate-catalog.yml`

**Interfaces:**
- Consumes: `digest`, `render_ledger` and `collect` from `architecture-apply.py`.
- Produces: `foundation(into, answers, replace=(), ci=None) -> {"written": [path], "kept": [path], "same": [path]}`, `answers` being `{"project", "approver", "date"}` and `ci` one of `None`, `"github"`, `"gitlab"`. A file already there is `same` or `kept`, and is written only where `replace` names it. CLI: `--foundation <answers.json> --root <dir> [--replace <path>]… [--ci github|gitlab]`.
- Also written, by the script and not from a bundled file: `applied.yaml`, holding ADR-0001 as `applied` with `chapters: [README.md]`, its digest from `collect`'s own text for an ADR.

- [ ] **Step 1: Write the failing self-tests**

```python
A = {"project": "Müller & Søn's: \"One\"", "approver": "The architect", "date": "2026-12-23"}
# foundation_writes_all: every bundled file but ci/ is written, no "{{" is left in any, applied.yaml parses with one entry
# foundation_keeps: a README.md already there is in "kept" and unchanged; with replace=("README.md",) it is written
# foundation_same: a second run over its own output reports every path in "same" and writes nothing
# foundation_ci: ci="github" writes .github/workflows/architecture.yml; ci="gitlab" writes .gitlab-ci.yml; None writes neither
# foundation_ledger: commit the output, then collect() returns items == [] and problems == []
# answers_refused: a project holding a newline, a "|", a backtick or "{{", or longer than 80 characters → exit 2, nothing written
```

- [ ] **Step 2:** Run `python3 plugins/product-workflows/scripts/architecture-init.py --selftest`. Expected: FAIL naming each.
- [ ] **Step 3:** Write the bundled files. `README.md` holds: what lives where, how Shipwright uses the repository, statuses with their grounding effect, ids, who changes what (naming `/product-workflows:promote-decisions` and `/product-workflows:apply-decisions`), and how to run the checks. `CONTRIBUTING.md` holds the review rule with `{{APPROVER}}`, that every rule cites its source, that an accepted ADR is superseded and never edited, and that a chapter takes an ADR's rule only once it is accepted. Ids: `ADR-NNNN`, `STD-<AREA>-NNN`, `PAT-NNN`, `PRI-NNN`, `REF-NNN`. Only folders that hold a file exist; the README says which others a later chapter creates.
- [ ] **Step 4:** Write `tests/test_architecture.py`. It checks: catalog entries complete and unique; every chapter file in the catalog with the same id, type, title and status; the ADR table equal to the ADR files; radar names unique, rings and quadrants known, a source on each, where `radar/radar.yaml` exists, and the catalog listing it exactly then; every cited id known; every `chapters` value in `applied.yaml` naming something that exists.
- [ ] **Step 5:** Implement `foundation`. YAML values are written with `json.dumps(value, ensure_ascii=False)`. Run the self-test. Expected: PASS.
- [ ] **Step 6:** Write `architecture_scaffold_selftest.py`: set the foundation up with `A`, run its tests (they pass), then apply each of these changes to a fresh copy and require a failure: an ADR missing from the table; a file missing from the catalog; a duplicate id; a status outside its type's list; a radar ring `keep`; two radar names differing in case; a citation of `STD-X-999`; a ledger chapter that does not exist. Run: `uv run --no-project --no-build --quiet --with pytest --with pyyaml python scripts/selftests/architecture_scaffold_selftest.py`. Expected: `PASS`, eight changes caught.
- [ ] **Step 7:** Add two CI steps: the script's self-test, and the scaffold's, after `python3 -m pip install pytest==<current> pyyaml==<current>`, both versions looked up on the day.
- [ ] **Step 8: Commit** `feat(product-workflows): the foundation of an architecture repository, and the checks it ships`.

### Task 2: The state of the target

**Files:** Modify: `plugins/product-workflows/scripts/architecture-init.py`

**Interfaces:**
- Produces: `state(root) -> dict`, CLI `--state --root <dir>`:

| Key | Value |
|---|---|
| `commit` | short SHA, or null for a repository with none |
| `branch`, `default` | the branch checked out; origin's HEAD branch, else the branch checked out |
| `origin` | `none`, `empty` (no `origin/<default>`), or `ok` |
| `host` | `github`, `gitlab` or null, from origin's host name, never its URL |
| `ahead`, `dirty` | commits origin lacks; uncommitted paths |
| `sources` | paths `workflows-core:architecture-grounding`'s validity gate recognises |
| `other` | tracked files that are not a README, a licence, a `.git*` file, `CODEOWNERS` or a pipeline file; first 20 with `other_count` |
| `pending` | branches, local or on origin and not merged, that hold a source the default branch does not |

- [ ] **Step 1: Write the failing self-tests**

```python
# state_new: one commit with README.md and LICENSE, no origin → origin "none", sources [], other_count 0, pending []
# state_no_commit: git init alone → commit None, no traceback
# state_empty_origin: a bare remote with nothing pushed → origin "empty"
# state_master: a clone whose origin/HEAD is master → default "master", origin "ok"
# state_existing: radar/radar.yaml committed → sources == ["radar/radar.yaml"]
# state_code: package.json and src/a.js committed → other_count 2
# state_pending: a branch holding index.yaml → pending names it; merged, or squash-merged so that default holds index.yaml → []
# state_host: git@github.com:o/r.git → "github"; https://u:tok@gitlab.example.org/g/r → "gitlab", and "tok" nowhere in the output
```

- [ ] **Step 2:** Run the self-test. Expected: FAIL naming each.
- [ ] **Step 3:** Implement `state`. Reads only; the command does the fetch.
- [ ] **Step 4:** Run the self-test. Expected: PASS.
- [ ] **Step 5: Commit** `feat(product-workflows): what a repository to set up holds already`.

### Task 3: The radar

**Files:** Modify: `plugins/product-workflows/scripts/architecture-init.py`, `scripts/selftests/architecture_scaffold_selftest.py`

**Interfaces:**
- Produces: `inventory(repos) -> {"repos": [{name, commit, date}], "technologies": [{n, package, ecosystem, group, declared: [{repo, version, path, line}]}], "unread": [{repo, path}], "problems": []}`. `ecosystem` is `npm`, `composer`, `python` or `container`; `group` is `platform` (a language, runtime or image), `runtime` or `dev`. One entry per ecosystem and package. CLI: `--inventory <clone>…`.
- Produces: `radar(root, inventory, plan) -> {"entries": int}`, the plan being `{"entries": [{"pick": [n, …], "name", "quadrant", "ring", "note"}]}`; `ring` defaults to `adopt`. It writes `radar/radar.yaml` and the catalog entry. Version, components and source come from the inventory, never from the plan. CLI: `--radar <plan.json> --from <inventory.json> --root <dir> [--check]`.

- [ ] **Step 1: Write the failing self-tests**

```python
# inv_npm: dependencies runtime, devDependencies dev, engines.node a platform; line numbers point at the package's own line
# inv_npm_own: "workspace:*", "file:../x" and "link:../x" give no technology
# inv_monorepo: react in two package.json files → one technology, two entries in declared
# inv_composer: require.php is a platform; "ext-json" is none
# inv_python: PEP 621 dependencies, optional-dependencies, dependency-groups, poetry, requires-python; requirements.txt with a comment, an extra, a marker and "-r other.txt"
# inv_container: FROM python:3.13-slim; FROM node:26 AS builder then FROM builder gives one; ARG V=8.5 with php:${V}-cli gives 8.5; a compose image beside build: gives none
# inv_folders: files under node_modules/, vendor/ or a folder starting with "." are not read
# inv_unread: go.mod and pom.xml are in unread; a broken package.json is a problem naming the file, and the rest is still read
# inv_ref: an uncommitted change to composer.json is not seen
# radar_writes: name "Laravel" for laravel/framework → note starts "^13.0 (laravel/framework)", source "acme-api composer.json:19"
# radar_refuses: an unknown n, a ring "keep", an unknown quadrant, two names differing in case → exit 2, nothing written
```

- [ ] **Step 2:** Run the self-test. Expected: FAIL naming each.
- [ ] **Step 3:** Implement both. A clone is read at `origin/HEAD` where it resolves, else at `HEAD`. `tomllib` is imported inside the reader: where Python has none, each `pyproject.toml` goes to `unread`. The radar's header says rings, that versions are as declared at the commits listed, and that supporting packages are left out.
- [ ] **Step 4:** Extend the scaffold self-test: with a radar written, the foundation's tests pass; with `radar.yaml` there and its catalog entry gone, they fail.
- [ ] **Step 5:** Run both self-tests. Expected: PASS.
- [ ] **Step 6: Commit** `feat(product-workflows): a technology radar from package and container files`.

### Task 4: Standards from documents

**Files:**
- Modify: `plugins/workflows-core/references/architecture-chapters.md` (new §10; consumers; §3's stop message), `plugins/workflows-core/references/architecture-promotion.md` (§1's stop message, §11.1), `plugins/workflows-core/agents/chapter-planner.md`, `chapter-reviewer.md`

**Interfaces:**
- Produces for Task 5: `architecture-chapters` §10 with `dispatch-standards-planner`, its check, the approval, and `dispatch-standards-reviewer`; `finish-architecture-branch` taking `parts`.

- [ ] **Step 1: `chapter-planner`** takes `documents`, a list of absolute paths, in place of `items_file` and `numbers`. It then returns, in place of `items` and `citations`:

```yaml
standards:
  - id: STD-<AREA>-NNN
    title: <title>
    file: standards/<area>/<id>-<slug>.md
    full_text: |
      <the whole file, from templates/STD-template.md>
    sources: ["<document> § <section>", …]
    built: { state: built | not-built | unknown, evidence: "<file:line @ commit, or what was searched>" }
coverage:
  - { document: <name>, section: <section>, result: standard | not-a-rule | not-read, standard: <id or null>, reason: "<one line>" }
conflicts: [{ a: "<document § section, quoted>", b: "<the other, quoted>" }, …]
suggestions: [{ kind: pattern | principle, title: <title>, evidence: ["<file:line or document § section>", …] }, …]   # at most ten
```

  One standard per area a later design would look up, never one per section. A rule keeps the document's own force: *should* stays *should*. A price, a deadline, a person's name or a delivery term is `not-a-rule`.
- [ ] **Step 2: `chapter-reviewer`** takes `documents` in place of `specs_root`, and no `ledger_plan`. Its *Faithful*, *Sourced*, *Consistent* and *Approved* questions apply as they stand; *Recorded* becomes: does `coverage` leave out a section that states a rule?
- [ ] **Step 3: §10** states: both dispatches; the check of what comes back (each `file` new and inside `standards/`, each id free and unique, each document's headings all in `coverage`, one resend, then shown as *not planned*); a conflict between two documents asked first, `choices: ["Follow <a>", "Follow <b>", "Leave the rule out (you'll be prompted)"]`; the list and the reply `active <n,…>; draft <n,…>; change <n> — <what>; leave out <n,…>`; every kept standard shown in full before **Go ahead**; and §8's fix cycle as it stands.
- [ ] **Step 4: `finish-architecture-branch`** (§11.1): a caller may pass `parts`, each with its `paths` and `subject`. Steps 3 and 5 then run once per part, when the caller says that part is finished, and steps 6 and 7 once at the end. With no `origin`, step 6 asks nothing and the report gives the commands to add one and push.
- [ ] **Step 5:** `PROMOTE_NEEDS_ARCHITECTURE_REPO` and `APPLY_NEEDS_ARCHITECTURE_REPO` each gain: `No architecture repository yet? /product-workflows:init-architecture sets one up in a new, empty repository.`
- [ ] **Step 6:** Run `python3 scripts/validate-catalog.py` and the four `scripts/reference-parts.py` checks. Expected: exit 0.
- [ ] **Step 7: Commit** `feat(workflows-core): standards drafted from the documents an architect names`.

### Task 5: The command

**Files:** Create: `plugins/product-workflows/commands/init-architecture.md`

- [ ] **Step 1:** Write it with `apply-decisions.md`'s opening, *Ending early*, model gate (`SIGNIFICANT`, Opus), maintenance phase and report rules, usage `/product-workflows:init-architecture [--skip-feedback] [--enforce-model=<model>]`, and these phases:

| Phase | What it does |
|---|---|
| 0 Guards | flags, question rules, `python3`, `specs-preflight` where `SPECS_PATH` is set; best-effort fetch; `--state`; the stops below |
| 1 Model gate | as `/apply-decisions` |
| 2 Questions | one message: the project's name and who approves decisions; which clones under `$REPOS_PATH`, listed; which documents, or none |
| 3 Foundation | render into a temporary folder; for each file that would be `kept`, show the difference and ask; offer the pipeline file where `host` is known; show the file list and the branch name, then **Go ahead**; write, test, commit |
| 4 Radar | best-effort fetch of each clone; `--inventory`; show the list and ask for rings; write by `--radar`; test, commit. Skipped with no clone |
| 5 Standards | §10; write with their catalog entries; test, review, commit. With no document, the planner is dispatched for suggestions alone |
| 6 Hand off | `finish-architecture-branch`, slug `init-<YYYY-MM-DD>`, prefix `docs/` |
| 7 Maintenance | as `/apply-decisions` |

- [ ] **Step 2:** Write the stops, each naming its fix: `INIT_NEEDS_REPOSITORY` (no repository or no commit: the `git init` and first commit to run), `INIT_ALREADY_SET_UP` (names the sources found and `/product-workflows:apply-decisions`), `INIT_RUN_PENDING` (an earlier run's branch: merge it or delete it), `INIT_NOT_CLEAN`, `INIT_WRONG_BRANCH`, `INIT_READ_ONLY`, `INIT_PUSH_FIRST` (an empty remote, or a default branch ahead of it: `git push -u origin <default>`). `other_count` above 0 asks `choices: ["Stop — I'll start it in a new repository (Recommended)", "Set it up here"]`.
- [ ] **Step 3:** Write the radar step: technologies grouped by quadrant, two that do the same job side by side and marked so, each with its version and place; packages left out as supporting ones in a file whose path is named; clones with their commit and its age; package files not read. The reply: `hold <n,…>; retire <n,…>; trial <n,…>; add <package>; drop <n,…>; rename <n> — <name>`, or `all adopt`.
- [ ] **Step 4:** Write the report: what each part wrote; each document section `not-read` or left out; the suggestions with evidence; the test line; the pull request; and the next step of design §4.4.
- [ ] **Step 5:** Run `validate-catalog.py` and the `reference-parts.py` checks. Expected: exit 0.
- [ ] **Step 6: Commit** `feat(product-workflows): /init-architecture`.

### Task 6: Registration, docs, diagrams and release

**Files:**
- Create: `plugins/product-workflows/docs/commands/init-architecture.md`
- Modify: every file `git grep -l apply-decisions` returns outside changelogs and `docs/superpowers/`, where it lists commands or callers; `branch-naming.md`'s callers, prefix and slug; the counts of commands in `CLAUDE.md`, `.claude/rules/`, READMEs and docs; `command-namespaces.json`; the version files, changelogs and `plugin-updates-coupling.md`

- [ ] **Step 1:** Write the page with `apply-decisions.md`'s headings and its own flow as a mermaid diagram with quoted labels.
- [ ] **Step 2:** Add the command to every diagram that shows `/apply-decisions`: both in `product-workflows/docs/workflow.md` and the one in `workflows-core/docs/family-map.md`, before `/harvest-decisions`, as the optional first step of the architect's lane.
- [ ] **Step 3:** Say in both `getting-started.md` pages, where `ARCHITECTURE_REPO_PATH` is introduced, that this command makes such a repository.
- [ ] **Step 4:** Work through the `git grep` list; re-derive every count by the command written beside it.
- [ ] **Step 5:** Bump versions, write changelogs with that day's date, add the coupling bullet and drop the oldest.
- [ ] **Step 6:** Run side by side: `./scripts/check-docs.sh --root .`, `./scripts/check-docs.sh --selftest`, `validate-catalog.py`, both ID-grammar calls, the four `reference-parts.py` checks, `node scripts/mermaid/check-mermaid.mjs --root .`, `run-shipped.py --only architecture-init.py,architecture-apply.py,promotion-signals.py,architecture-harvest.py`, and the scaffold self-test. Expected: each exits 0.
- [ ] **Step 7: Commit** `docs: /init-architecture registered, documented and released`.

### Task 7: The trial on the live project

Nothing here is committed or pushed, and its results are described without naming the project. The project already keeps an architecture repository by hand, which is the yardstick.

- [ ] **Step 1:** Make a new repository in the scratch folder with one commit and no remote. Run `--state`, then `--foundation`. Expected: its tests pass.
- [ ] **Step 2:** Run `--inventory` on the project's clones. Expected: no traceback, and every entry of the hand-made radar whose source is a package or container file is in the inventory. A missing one is a defect to fix, unless the clone is older than that entry, which is said.
- [ ] **Step 3:** Write a radar from it and run the tests. Expected: pass.
- [ ] **Step 4:** Dispatch `chapter-planner` from the branch's agent file on the document most of the hand-made standards cite. Expected: every section in `coverage`; each hand-made standard drawn mainly from that document has a counterpart, or its absence is explained; no rule without a section.
- [ ] **Step 5:** Write the standards, run the tests, dispatch `chapter-reviewer`. Expected: tests pass, verdict `PASS`.
- [ ] **Step 6:** Commit to the scratch repository's default branch, then run `architecture-apply.py --collect` against it. Expected: ADR-0001 is not an item, and no problem is reported.
- [ ] **Step 7:** Dispatch `architecture-grounder` against it with one theme a new standard covers. Expected: it returns that standard.
- [ ] **Step 8:** Give the maintainer the proposed standards and suggestions beside their own, to judge.

After the trial: one fresh whole-branch review on the most capable model, one fix pass, the gates again, and a pull request for the maintainer to merge.
