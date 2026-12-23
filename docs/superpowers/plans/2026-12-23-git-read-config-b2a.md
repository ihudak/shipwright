# GIT-READ-CONFIG B2a — the copied readers — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `tree-snapshot.py`, `run-folder.py` and `lineage.py` make every git read that can run a program through `git-read.py`'s inert read, with byte-equal copies in every plugin that ships them, and no answer they give turns into "clean", "unchanged" or "absent" where the read was not made.

**Architecture:** Each script loads the `git-read.py` beside it by path, builds one `Inert` per repository and runs its reads through `run()` or `argv()`. `git-read.py` gains one function, `changes()`, a status that lists what a plain one lists where the inert one alone would not, and says which of it is in doubt; the two snapshot scripts are its users. What stays different is said where the result is read: a `note` beside a path in doubt, an error with the command to run where a partial clone lacks what `lineage.py` reads.

**Tech Stack:** Python ≥ 3.11 standard library; git (measured on 2.56.1, 2.43.0 and 2.39.5).

**Spec:** `docs/superpowers/specs/2026-12-23-git-read-config-design.md` §1.2, §5 *Call sites by kind*, §6 P1–P4, §7 item 2; the maintainer's answers D1–D6 at the end of `docs/superpowers/specs/2026-12-23-git-read-config-questions.md`, which are settled. `plugins/workflows-core/scripts/git-read.py`'s docstring supersedes the design where they differ. `docs/superpowers/verification/2026-12-23-git-read-config-b1.md`, *For the later batches*.

## What the plan measured

On 2026-12-23, git 2.56.1 unless said, in throwaway repositories.

| | Case | Today | Under a bare conversion | What this plan does |
|---|---|---|---|---|
| M1 | `in_head` of a tracked file written outside a blobless clone's sparse paths | true, after a fetch | `cat-file -e` exits 1: `created` | `rev-parse --verify -q HEAD:./<p>`, exit 0 |
| M2 | `in_head` of a submodule (its commit is not in this repository) | **false today**: a submodule edited inside is `created`, and `/dev-workflows:implement` offers it for deletion (its `rm -f` removes no folder) | the same | the same `rev-parse`: `clean_before` |
| M3 | A submodule edited, staged or holding a new file inside, at any depth | ` M`, or `M` in the second column of a staged or renamed one, by the submodule's `ignore` setting | no record | `changes()` asks each submodule, as git does: `GIT_DIR=.git`, its `ignore` setting read |
| M4 | A file a filter changes (git-lfs) that git wrote in the same second as its index, as after a clone, a commit or a switch | no record | ` M` until a plain `status` refreshes the index, which then reads as a change | no record: its times and size are the index's |
| M4b | The same file written again with what it held | no record | ` M` | listed, D3's accepted answer, with a `note`; a submodule holding only such files too |
| M5 | `lineage.py check` in a blobless clone whose ref moved | fetches, `changed: [AC#4]` | **`withdrawn: [AC#4], [US#1], [US#2]`, and the document "has no lineage record"** | an error naming the command that fetches it |
| M5b | The same in a clone at the ref's tip, the recorded copy never fetched | fetches, `changed: [AC#4]` | `unavailable`, for which *Stop* is recommended | the same error, where the ref's history holds the copy |
| M6 | M5 in a treeless clone | fetches | `absent`; the ref's history empty | the same error |
| M7 | A capture of a CRLF copy whose index blob was never fetched, `core.autocrlf=true` | the blob `git add` stores | on 2.56.1 **another blob, exit 0** | the same error |
| M8 | A capture of a document a filter covers | runs the filter | another blob, exit 0 | refused (D3) |
| M9 | A driver the operator's own configuration defines, as `git lfs install` leaves one, with a specs tree that is no repository, or an input outside the work tree | captures | `check-attr` fails, so `filtered()` is `NotRun` | asks it only inside a repository; an input `git add` cannot add is hashed, as before |
| M10 | 60,000 untracked paths where such a driver is defined | — | `filtered()`: `Argument list too long` | the paths go on `check-attr`'s stdin |
| M11 | A worktree of a bare repository; a `--separate-git-dir` one | read | read, the same | nothing |
| M12 | A tree `HEAD` names and the clone lacks | fetches | `status` itself fails | exit 2: `in_head` is never asked |
| M13 | A `.gitignore` outside a blobless clone's sparse paths, never fetched, and a file it ignores | no record | 2.56.1: `??`, `created`, **exit 0**; 2.43.0 and 2.39.5: `status` fails | exit 2, naming the file |

**Cost**, medians at a load of about 20: `inert()` 7 ms; listing an index of 50,000 entries for its submodules 118 ms, and asking 10 submodules 201 ms, where a plain status took 72 ms; `filtered()` 0.5 s for 60,000 paths; a whole `tree-snapshot.py snapshot` 164 → 225 ms, `lineage.py check` 379 → 474 ms.

**What a caller does with a read not made**, read from each caller's text: `tree-snapshot.py` exits 2, which `/implement`, `/vuln`, `/upgrade`, `/ready`, `/conformance`, `/epics`, `/document` and `backlog-run` each take as "read nothing", never as clean; `run-folder.py` exits 2 and records nothing, which `workflows-core:run-folder` §2 has the run go on without its folder; `lineage.py` exits 1, which stops the run with `<COMMAND>_LINEAGE_FAILED: <the first stderr line>` (`workflows-core:document-lineage` §5, §6) or is printed (§6 step 6, §8, §9). So the fix a partial clone needs must stand on that first line.

## Rulings

- **R1 — `run-folder.py`'s `rev-parse` and `config --get remote.origin.url` stay plain.** They run no program (design §2, T1), and `git_value` reads a failure as "no origin" or "no repository", which would key a run to another folder. *Cost if wrong:* none found.
- **R2 — what a status needs put right goes into `git-read.py`** as `changes()`, not into its two users: one copy of the rule and one test, and B2b's status may want it. *Cost if wrong:* the module holds about 110 lines two scripts use.
- **R3 — `submodule.<name>.ignore` and `diff.ignoreSubmodules` are read** and a submodule is asked as git asks it, so its record is plain git's. *Cost if wrong:* a few more git calls where there are submodules.
- **R4 — the filter caveat is a `note` in the result**, on M4b's case alone, and `/implement` names it beside the path. *Cost if wrong:* a file git-lfs covers that something rewrote with the same content counts as changed, so a docs unit can end on it, or a check's question can name it.
- **R5 — a partial clone stops `lineage.py`**, by P1, where today it fetches. The error line gives one command that fetches every version of the documents under `specifications/`. *Cost if wrong:* a run in such a clone stops at the first call that needs more than the clone holds. That can be `stamp`, in a treeless clone whose ref the run itself fetched: the document is then written and not stamped.
- **R6 — a filtered document fails the whole capture**, by D3. *Cost if wrong:* where the specs repository's own documents are under a filter, each authoring command stops at its capture. Filed, and reported to the maintainer.
- **R7 — P4's gpg marker is in `lineage.py`'s case alone**: the other two make no `log`, so there its marker could never appear and would prove nothing. Theirs take the monitor, the filter, a hook and a submodule's filter. *Cost if wrong:* none.
- **R8 — a recorded copy the clone lacks is `unavailable` only where the ref's history does not hold it** (M5b); where it does, and the clone is a partial one, it is the fetch error. A whole clone that lost an object keeps today's answer, which a test pins. *Cost if wrong:* one more `log` for a recorded copy that was never committed.
- **R9 — no coupling bullet**, in place of B1's R8, which left one to the first batch with a consumer: each plugin runs its own copies, and `lineage.py` and the reference that describes it are both `workflows-core`'s, so no pair of releases can lag. *Cost if wrong:* none found.
 bullet**, in place of B1's R8, which left one to the first batch with a consumer: each plugin runs its own copies, and `lineage.py` and the reference that describes it are both `workflows-core`'s, so no pair of releases can lag. *Cost if wrong:* none found.
- **R10 — `git-read.py`'s own edits** (R2, M10) are in scope, since nothing consumed the file before. *Cost if wrong:* none.
- **R11 — two tests of existence in `lineage.py` stay as they are**, each looked at. `_landed`'s `cat-file -e <commit>`: no `--filter` a clone takes here leaves a commit out. Its listing of a folder whose tree was never fetched: `_blob_at` on that folder's `grounding/` raises in the same loop. *Cost if wrong:* a landed document not named.
- **R12 — no implementer is dispatched for Tasks 2 to 5.** The plan's code was written, and run against three gits and 40 mutants, to answer the review; the maintainer's session asked for few agents. One independent task review reads the four scripts and the reference together, and the final review the whole. *Cost if wrong:* a defect a second writer would have met is left to those two.

### What the plan's review changed

1 Critical, 7 Important and 10 Minor findings, all taken: **C1** the fetch command has `-m`, since `log -p` alone fetches no copy that only a merge commit wrote (`phase-handoff` §4.4, `addressing`, `specs_git_lines.py` and the `specs-git` skill print it without: filed, Task 6); **I1** a submodule is read with `GIT_DIR=.git`, since a search could find another repository or ask who owns it; **I2, I3** M4 and M4b; **I4** M13; **I5** M5b and R8; **I6** R5; **I7** each rule has a mutant that fails a test, or is gone. **Minors:** 1 M9; 2 R3; 3 R11; 4 a self-test's file moved into its own folder; 5 M2; 6 and 10 Task 6; 7 `FILTERED` in `git-read.py`; 8 each task names what it needs; 9 R9.

## Global Constraints

- Worktree `/home/ihudak/dev/ai-tools/shipwright/.worktrees/git-read-config-b2a`, branch `fix/git-read-config-b2a`. Run `git branch --show-current` before every commit; it must print `fix/git-read-config-b2a`. Never `git checkout` or `git switch` there, never a bare `git stash`, never push, merge to `main` or open a pull request.
- Every commit message ends with exactly this one trailer line: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`
- `.claude/` is globally gitignored: stage a rules file with `git add -f`.
- Scratch under `/tmp/claude-1000/s/143791347704/scratchpad/gitg1/grc/b2a/`, `TMPDIR` set to its `tmp/`. Hostile-config repositories exist only in temporary directories.
- Python 3.11 or newer, standard library only; no GNU-only tool in a self-test (`run-shipped.py` runs them on macOS).
- `workflows-core`'s copy of a script is edited, and every other plugin's copy is `cp`'d from it in the same commit. `tree-snapshot.py`: `dev-workflows`, `docs-workflows`, `product-workflows`. `run-folder.py`: `dev-workflows`, `product-workflows`, `security-workflows`. `git-read.py`: all four.
- Out of scope: `session-branch.py`, `specs-git.py` and its modules, `sibling-epics.py`, every other script and hook, `statusline-command.sh`, writes, fetches. A read a self-test makes of its own scratch repository stays plain (D2).
- A docstring sentence about what a read answers is written from a run. Every number written into the tree comes from a command run in this batch.
- Prose is never hard-wrapped. User pages under `plugins/*/docs/` carry no `§` and no `<plugin>:<name>` reference id. In a `references/` file, no `$NAME` form of an uppercase variable but `${CLAUDE_PLUGIN_ROOT}`.
- Never name the organisation the plugin was extracted from; never the user's name, email or hostname; no `claude plugin update` command. A generated file is never edited by hand.

## Review Focus

1. **An operator with git-lfs set up globally**, in a repository with none of its files, or with files nobody touched since the clone: every answer as before — `test_a_driver_elsewhere_changes_no_capture`, `changes_under_a_filter`.
2. **A snapshot an earlier release saved**, compared by this one (`/implement` keeps them across sessions) — *an earlier release's snapshots compare*.
3. **A work tree of a bare repository**, under `safe.bareRepository=explicit` — *a worktree of a bare repository*.
4. **More paths than an argument list takes** — `filtered`.
5. **An index entry whose folder leads back into the repository, or whose `.git` is broken**: the read must end — `changes_in_submodules`.

---

### Task 1: Baseline (measurement only, no commit)

**Files:** none in the repository; `baseline.md` and `census-before.txt` in the scratch directory.

- [ ] **Step 1:** Run, side by side, the self-tests of `git-read.py`, `tree-snapshot.py`, `run-folder.py` and `lineage.py` and the quick gates (`validate-catalog.py`; `check-id-grammar.sh --root .` and `--baseline`; `check-mermaid.mjs --root .`; `check-docs.sh --root .`; `reference-parts.py check-parts`). Record each tally, time and exit code in `baseline.md`.
- [ ] **Step 2:** Run `census.py pats-b2a.txt -v` (wrap-insensitive, over `plugins/`, `README.md`, `CLAUDE.md`, `.claude/rules/`, `docs/maintainers/`, `.github/`, `scripts/`) into `census-before.txt`. `CHANGELOG.md` hits are history. The claims, and what each count must become outside it:
  - C1 `` with `--no-optional-locks`, so the read takes no lock `` — the four command files → 0
  - C2 `` every git call is `git --no-optional-locks `` — four copies → 0
  - C3 `the path's clean filter and line-ending conversion` — `document-lineage.md` and `lineage.py` → 0
  - C4 `that path's clean filter and line-ending` — `lineage.py` → 0
  - C5 `ships three scripts` and `and three scripts:` — `security-workflows.md`, `security-workflows/docs/README.md` → 0
  - C6 `another plugin ships it once one of its own files uses it` — the bounded-run rule → 0
  - C7 `` moved no read onto it `` — `to-fix.md` (outside the census's scope: `grep -c`) → 0
  - C8, by subject: `tree-snapshot|tree read` with `git status`; `lineage.py` with `filter`; `run-folder.py` with `` asks `git` `` — each hit read, and listed in `baseline.md` as true or false after the batch.

### Task 2: `git-read.py` — `changes()`, and `filtered()` on stdin

**Files:** Modify and test: `plugins/workflows-core/scripts/git-read.py`.

**Interfaces — Produces:** `changes(read: Inert, *pathspecs: str, untracked: "str | None" = None, timeout: "float | None" = None) -> tuple[list[tuple[str, list[str]]], set[str]]`: the records a plain `status --porcelain` lists, as `(XY, paths)`, a rename's paths the new one and the old one, each spelled from the work tree's top level; and the paths among them in doubt. `FILTERED`, what to say beside one: `"a filter driver applies to it and was not run, so it can be listed though its content did not change"`. `filtered()`'s signature is unchanged. Both raise `NotRun`.

- [ ] **Step 1: The failing cases** in `_other_cases`:
  - `changes_in_submodules`: a repository in a repository in a repository, with two index entries that are no submodule here (no work tree; a path through a link back to the outermost). In each of 15 states the records equal those of plain git's `status`, with nothing in doubt and no filter run: clean; a file edited in the innermost; hidden by `.gitmodules`; the configuration's setting winning over it; asked for alone, and not asked for; owned by another, `safe.directory` naming the outermost alone; `ignore = untracked`; a new file; the same under the caller's `status.showUntrackedFiles=no`; `diff.ignoreSubmodules`; at another commit; that commit staged; moved away and back; marked skip-worktree. Then a dangling `.git` link in the submodule: no record, and no search for another repository.
  - `changes_under_a_filter`: a file whose `clean` changes it and whose time is no older than the index, in a repository and in its submodule: an inert status alone lists it, `changes()` does not. Written again: listed, in doubt. A submodule holding that file alone is in doubt, and one with another change is not.
  - `rules_never_fetched`: a blobless clone whose `.gitignore` and `.gitattributes` are neither here nor fetched: `changes()` and `filtered()` raise; once fetched, both answer.
  - `filtered`: 40,000 paths, the covered one last.
- [ ] **Step 2:** `python3 plugins/workflows-core/scripts/git-read.py --selftest`: those four FAIL before the code, PASS after, on the three gits.
- [ ] **Step 3: Implement.** The status, then: where it lists an untracked file, `NotRun` for a `.gitignore` the index holds that is neither in the work tree nor fetched; a filtered file's `M` dropped where its change time, modification time and size are those `ls-files --debug` prints; each gitlink of the index with a work tree asked by `changes()` itself, under `inert()` with the environment git gives a submodule and `GIT_DIR=.git`, by its `ignore` setting.
- [ ] **Step 4: Commit** — `feat(workflows-core): git-read.py -- changes(), a status that lists what a plain one does; filtered() takes any number of paths (GIT-READ-CONFIG B2a)`.

### Task 3: `tree-snapshot.py`

**Files:** Modify and test: `plugins/workflows-core/scripts/tree-snapshot.py`. Copy to `dev-workflows`, `docs-workflows`, `product-workflows`. Create their `scripts/git-read.py`.

**Interfaces — Produces:** the snapshot's new key `"notes": {path: FILTERED}`, for each path in doubt; a compare entry's `"note"`, where either snapshot has one for its path.

- [ ] **Step 1: The failing checks** in `selftest()`: with a submodule, `core.fsmonitor`, a filter, a `post-index-change` hook and a filter of the submodule's own, each leaving a marker, `snapshot()` leaves none, and a stand-in for the module that runs plain git leaves `clean`, `fsmonitor`, `post-index-change` and `sub-clean`; a submodule changed inside is ` M`, `clean_before` and not `created`; the note, from the snapshot before or after, on a file whose filter changes it, written again, and none on another; snapshots of an earlier release, with no `notes`, compare; in a blobless clone, `in_head` is true of a tracked file written outside the sparse paths and false of a new one; a worktree of a bare repository; a copy of the script with no `git-read.py` beside it exits 2 with one line naming the file.
- [ ] **Step 2: Implement.** Every git call goes through `gr.run()`, the status through `gr.changes()`; `NotRun` and a module that cannot be loaded are `CannotRun`, exit 2; `in_head` asks `rev-parse --verify -q HEAD:./<p>`.
- [ ] **Step 3:** Self-test on the three gits; copy; the workflow's *copied scripts* step exits 0. **Commit** — `fix(workflows-core,dev-workflows,docs-workflows,product-workflows): tree-snapshot.py reads through the inert read; a submodule or an unfetched file is never "created" (GIT-READ-CONFIG B2a)`.

### Task 4: `run-folder.py`

**Files:** Modify and test: `plugins/workflows-core/scripts/run-folder.py`. Copy to `dev-workflows`, `product-workflows`, `security-workflows`. Create `plugins/security-workflows/scripts/git-read.py`.

**Interfaces — Produces:** a writer's record holds `"notes"`; an `interrupted` answer's `left` entry holds `"note"` where the snapshot before or the one now has one for its path.

- [ ] **Step 1: The failing cases**, through the command line: `writer-runs-nothing-the-tree-names` (the markers `clean`, `fsmonitor`, `post-index-change`, `sub-clean`; the second call by a copy of the script beside a `git-read.py` that is plain git); `writer-submodule` (a file edited inside a submodule → `left` is `[{"path": "sub", "before": "clean", "now": "dir"}]`, `done` → `wrote` is `{"sub": "dir"}`, and `--scope f` leaves it out); `writer-filtered-note`; `without-git-read-beside-it` (`open` exits 0; `writer` exits 2, one line naming the file, `run.json` unchanged).
- [ ] **Step 2: Implement.** `snapshot_scope()` returns `({path: hash}, {path: note})` from `gr.changes()`, each git call capped at `GIT_TIMEOUT * 6`; the module is loaded there and nowhere else; `git_value()` and `tree_root()` stay plain (R1).
- [ ] **Step 3:** Self-test; copy; the *copied scripts* step; `scripts/selftests/specs-git-mutants.json`'s `redact_url` text still occurs once. **Commit** — `fix(workflows-core,dev-workflows,product-workflows,security-workflows): run-folder.py's writer snapshot reads through the inert read (GIT-READ-CONFIG B2a)`.

### Task 5: `lineage.py` and its reference

**Files:** Modify and test: `plugins/workflows-core/scripts/lineage.py`. Modify: `plugins/workflows-core/references/document-lineage.md` §2 step 5 and §5 step 1.

**Interfaces — Produces:** two stderr lines, each a `LineageError`:
- `<path>: this clone has not fetched it; run this, which fetches every version of the documents, and start again: git -C <specs> log -p -m --format= --output=/dev/null --branches --remotes=origin HEAD -- ':(literal)./specifications'` (the path's own folder where it is not under `specifications/`);
- `<path>: a filter driver applies to it, and the blob a commit would store for it cannot be told without running that driver`.

- [ ] **Step 1: The failing tests:** `test_no_read_runs_what_the_configuration_names` (`core.fsmonitor`, a filter for one document, a `post-index-change` hook, `log.showSignature` with `gpg.program` and a signed commit: no marker from `capture`, `check` and `moved`, the filtered document refused, and `clean`, `fsmonitor`, `gpg`, `hook` from a stand-in that runs plain git); `test_a_driver_elsewhere_changes_no_capture` (M9); `test_what_a_partial_clone_lacks_is_never_absent` (blobless and treeless clones, behind the ref and at its tip, with a copy a merge commit alone wrote: the error, its command run once, then the whole repository's answer); `test_each_read_of_a_document_never_fetched_is_an_error` (one document at a time, a case for each read that took a missing text for an empty one); `test_a_crlf_copy_whose_index_blob_was_never_fetched` (M7); `test_without_git_read_beside_it`. *`*.md filter=x`, a clean filter* leaves `_SETTINGS` for the same attribute with no driver defined.
- [ ] **Step 2: Implement.** `_git()` runs through one `Inert` per `specs`, loaded at the first git call; `_Adder` runs its `add` by `argv()` with its own index and object directory, and asks `filtered()` first; `_blob_at()` tells an absent path from an unread folder by `ls-tree`; `_text_at()` reads a blob a ref names, `_recorded()` one a record names (R8).
- [ ] **Step 3:** Self-test on the three gits. **The reference:** §2 step 5 and §5 step 1 say that the script reads through the inert read, what it refuses and what a partial clone's error is; the clean filter leaves the sentence on what decides the blob.
- [ ] **Step 4: Commit** — `fix(workflows-core): lineage.py reads through the inert read; a filtered document is refused and an unfetched one is an error, never absent (GIT-READ-CONFIG B2a)`.

### Task 6: The claims, `to-fix.md`

**Files:** `plugins/dev-workflows/commands/conformance.md`, `ready.md`, `implement.md`; `plugins/docs-workflows/commands/document.md`; `plugins/product-workflows/commands/epics.md`; `plugins/workflows-core/references/read-only-repos.md` §9, `run-folder.md`; `plugins/dev-workflows/docs/commands/implement.md`; `plugins/security-workflows/docs/README.md`; `.claude/rules/workflows-core-bounded-run.md`, `.claude/rules/security-workflows.md`; `docs/superpowers/to-fix.md`.

- [ ] **Step 1:** The four commands' sentence on `--no-optional-locks` says the read is the inert read (`workflows-core:read-only-repos` §9), so it runs no program the repository's configuration names, takes no lock on its index and never rewrites it. The script's name is not written there: §9's recipe takes a file that names it for a caller.
- [ ] **Step 2:** `/implement`, *A check run's files*: an entry that holds a `note` is named with it wherever its path is, in a question or on a line of its own; its page says so.
- [ ] **Step 3:** `read-only-repos` §9: the submodule and filter bullets name `changes()`, and the filter bullet's "reports each path as unreadable" is said of `hash-object`. `run-folder.md`: a submodule changed inside is listed; a `left` entry can hold a `note`, which the question repeats. The security page and rule: four scripts. The bounded-run rule: the four plugins ship `git-read.py`, and a change to it is copied into all four in the same commit.
- [ ] **Step 4:** `to-fix.md`'s GIT-READ-CONFIG narrowed to what is left, each figure re-derived by its own recipe; filed there or beside it: a specs repository whose own documents a filter covers stops each command at its capture (R6); the fetch command without `-m` (C1); a further change inside a submodule already changed does not show.
- [ ] **Step 5:** The census again; C1 to C7 at their counts. The quick gates. **Commit** — `docs: what the three converted scripts read and run, said as they now do; GIT-READ-CONFIG narrowed (B2a)`.

### Task 7: The release

**Files:** `plugins/{workflows-core,dev-workflows,docs-workflows,product-workflows,security-workflows}/.claude-plugin/plugin.json` and `CHANGELOG.md`; `.claude-plugin/marketplace.json`.

- [ ] **Step 1:** `git fetch -q origin`; where `origin/main` moved, merge it. Take each version above what it holds: `workflows-core` the next minor, the other four the next patch.
- [ ] **Step 2:** One section per plugin, dated the UTC day it lands, saying what changes for a person: no program a repository's configuration names is run by these reads; a submodule changed inside is no longer offered for deletion; what a git-lfs user, a partial clone's user and, where the configuration names a filter, a user of a git before 2.31 will see.
- [ ] **Step 3:** The quick gates. **Commit** — `release: … (GIT-READ-CONFIG B2a)`, naming each version.

### Task 8: The verification record (written last)

**Files:** Create: `docs/superpowers/verification/2026-12-23-git-read-config-b2a.md`.

- [ ] After the final review, its fix wave and the one full run: what shipped and at which head; each self-test's tally on each git; the mutants; the census before and after; the figures in `to-fix.md` with their recipes; the run's `RESULT` line and which steps ran; what the reviews found; the rulings with their costs; what is left open; what B2b and B3 should know. Every value re-derived at the head it speaks of. **Commit** — `docs(verification): GIT-READ-CONFIG B2a`.

## Global Constraints

- Worktree `/home/ihudak/dev/ai-tools/shipwright/.worktrees/git-read-config-b2a`, branch `fix/git-read-config-b2a`. Run `git branch --show-current` before every commit; it must print `fix/git-read-config-b2a`. Never `git checkout` or `git switch` there, never a bare `git stash`, never push, merge to `main` or open a pull request.
- Every commit message ends with exactly this one trailer line: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`
- `.claude/` is globally gitignored: stage a rules file with `git add -f`.
- Scratch under `/tmp/claude-1000/s/143791347704/scratchpad/gitg1/grc/b2a/`, `TMPDIR` set to its `tmp/`. Hostile-config repositories exist only in temporary directories.
- Python 3.11 or newer, standard library only; no GNU-only tool in a self-test (`run-shipped.py` runs them on macOS).
- `workflows-core`'s copy of a script is edited, and every other plugin's copy is `cp`'d from it in the same commit. `tree-snapshot.py`: `dev-workflows`, `docs-workflows`, `product-workflows`. `run-folder.py`: `dev-workflows`, `product-workflows`, `security-workflows`. `git-read.py`: all four.
- Out of scope: `session-branch.py`, `specs-git.py` and its modules, `sibling-epics.py`, every other script and hook, `statusline-command.sh`, writes, fetches. A read a self-test makes of its own scratch repository stays plain (D2).
- A docstring sentence about what a read answers is written from a run. Every number written into the tree comes from a command run in this batch.
- Prose is never hard-wrapped. User pages under `plugins/*/docs/` carry no `§` and no `<plugin>:<name>` reference id. In a `references/` file, no `$NAME` form of an uppercase variable but `${CLAUDE_PLUGIN_ROOT}`.
- Never name the organisation the plugin was extracted from; never the user's name, email or hostname; no `claude plugin update` command. A generated file is never edited by hand.

## Review Focus

1. **An operator with git-lfs set up globally and no LFS file in the repository**: every answer as before — `test_a_driver_elsewhere_changes_no_capture`, and `tree-snapshot.py`'s *another has none*.
2. **A snapshot an earlier release saved**, compared by this one (`/implement` keeps them across sessions): `filtered` is absent there and must not be needed — *an earlier release's snapshots compare*.
3. **A work tree of a bare repository**, under `safe.bareRepository=explicit` — *a worktree of a bare repository*.
4. **More paths than an argument list takes** — `filtered`'s case in `git-read.py`.
5. **An index entry whose directory is a link back into the repository**: `changed_inside()` must end — `changed_submodules`.

---

### Task 1: Baseline (measurement only, no commit)

**Files:** none in the repository; `baseline.md` and `census-before.txt` in the scratch directory.

- [ ] **Step 1:** Run, side by side, the self-tests of `git-read.py`, `tree-snapshot.py`, `run-folder.py` and `lineage.py` and the quick gates (`validate-catalog.py`; `check-id-grammar.sh --root .` and `--baseline`; `check-mermaid.mjs --root .`; `check-docs.sh --root .`; `reference-parts.py check-parts`). Record each tally, time and exit code in `baseline.md`.
- [ ] **Step 2:** Run `census.py pats-b2a.txt -v` (wrap-insensitive, over `plugins/`, `README.md`, `CLAUDE.md`, `.claude/rules/`, `docs/maintainers/`, `.github/`, `scripts/`) into `census-before.txt`. `CHANGELOG.md` hits are history. The claims, and what each count must become outside it:
  - C1 `` with `--no-optional-locks`, so the read takes no lock `` — the four command files → 0
  - C2 `` every git call is `git --no-optional-locks `` — four copies → 0
  - C3 `the path's clean filter and line-ending conversion` — `document-lineage.md` and `lineage.py` → 0
  - C4 `that path's clean filter and line-ending` — `lineage.py` → 0
  - C5 `ships three scripts` and `and three scripts:` — `security-workflows.md`, `security-workflows/docs/README.md` → 0
  - C6 `another plugin ships it once one of its own files uses it` — the bounded-run rule → 0
  - C7 `` moved no read onto it `` — `to-fix.md` (outside the census's scope: `grep -c`) → 0
  - C8, by subject: `tree-snapshot|tree read` with `git status`; `lineage.py` with `filter`; `run-folder.py` with `` asks `git` `` — each hit read, and listed in `baseline.md` as true or false after the batch.

### Task 2: `git-read.py` — `changed_inside()`, and `filtered()` on stdin

**Files:** Modify and test: `plugins/workflows-core/scripts/git-read.py`.

**Interfaces — Produces:** `changed_inside(read: Inert, *pathspecs: str, timeout: "float | None" = None) -> list[str]`: the submodules, by path from `read.repo`, among the index entries the pathspecs name (all, where none is given), in which a status shows a change, a submodule of their own at any depth included. Raises `NotRun`. `filtered()`'s signature is unchanged.

- [ ] **Step 1: Write the failing cases** in `_other_cases`. `changed_submodules`: nested repositories `nest`, `nest/outer`, `nest/outer/inner`, each with one committed file, `filter.sub.clean = mark-sub-clean` and `* filter=sub` in `.git/info/attributes`; `nest`'s index also holds the gitlinks `gone` (no work tree) and `loop/nest`, `nest/loop` being a link to `..`. Under a caller's environment whose `GIT_INDEX_FILE` names `nest/.git/index`, `changed_inside(inert(nest, env), *spec)` and the marks it left are: clean → `[]`; `inner`'s file edited → `["outer"]`; a new file in `outer` → `["outer"]`; the same with the pathspec `outer` → `["outer"]`, with `f.txt` → `[]`; and no mark in any. Add to `filtered`'s case a list of 40,000 paths of 80 characters with `clean.txt` last → `["clean.txt"]`.
- [ ] **Step 2:** Run `python3 plugins/workflows-core/scripts/git-read.py --selftest`. Expected: `changed_submodules` and `filtered` FAIL.
- [ ] **Step 3: Implement.** `filtered()` gives `check-attr -z --stdin filter` its paths NUL-terminated on stdin; `_answer()` takes `input=None`. `changed_inside()` takes the mode-160000 entries of `ls-files -s -z -- <pathspecs>`; skips one whose `realpath` is not its path under the repository's own, or that holds no `.git`; builds `inert(<sub>, env, timeout)`, `env` being `read.env` less what `rev-parse --local-env-vars` prints, `GIT_CONFIG_PARAMETERS` and `GIT_CONFIG_COUNT` kept, as git keeps them for a submodule; and names it where `status --porcelain -z` prints anything (no `--untracked-files`, so the submodule's own setting holds, as in plain git) or `changed_inside()` of it is not empty. The module docstring's interface list gains it, and its line on submodules says that this function names those the read leaves out.
- [ ] **Step 4:** Run the self-test, on git 2.56.1 and with `b1/gits/2.43.0/inst/bin` and `b1/gits/2.39.5/inst/bin` ahead on `PATH`. Expected: PASS on each. Three mutants of a scratch copy must each fail a case that names what was removed: the `realpath` test, the environment's stripping, the recursion.
- [ ] **Step 5: Commit** — `feat(workflows-core): git-read.py -- changed_inside() names the submodules an inert status leaves out; filtered() takes any number of paths (GIT-READ-CONFIG B2a)`.

### Task 3: `tree-snapshot.py`

**Files:** Modify and test: `plugins/workflows-core/scripts/tree-snapshot.py`. Copy to `dev-workflows`, `docs-workflows`, `product-workflows`. Create their `scripts/git-read.py`.

**Interfaces — Consumes:** Task 2's. **Produces:** the snapshot's new key `"filtered": [path]`; a compare entry's `"note": FILTERED`, only for a path either snapshot lists there; `FILTERED = "a filter driver applies to this file and was not run, so it can be listed though its content did not change"`; `load_git_read()`; `read_tree(gr, read, directory, path)`, which `snapshot()` calls with the loaded module and its `inert(directory)`.

- [ ] **Step 1: Write the failing checks** in `selftest()`:
  - *nothing the configuration names runs*, and *each program runs under plain git*: a repository with a submodule, `core.fsmonitor`, a filter, a `post-index-change` hook under `core.hooksPath`, and a filter of the submodule's own, each leaving a marker, every file's times changed before each read. `snapshot()` leaves none; `read_tree()` given a stand-in for the module that runs plain git leaves exactly `clean`, `fsmonitor`, `post-index-change`, `sub-clean`.
  - *a submodule changed inside*: its record's `xy` equals plain git's, ` M`; staged at a new commit and changed inside, `MM`; compared with the clean snapshot, `changed` and `clean_before`, not `created`; `--path plain.txt` lists nothing.
  - *the filtered entry has a note*; *another has none*; *an earlier release's snapshots compare*: a file whose `clean` is `tr a-z A-Z`, committed, the index refreshed by a plain status, then touched.
  - *a file never fetched is in HEAD*: M1's clone; `{"tracked.txt": True, "made.txt": False}`, or `CannotRun` on a git that makes no status there.
  - *a worktree of a bare repository*: `clone --bare`, `worktree add`, one untracked file → `??`.
  - *no git-read.py exits 2*: a copy of the script alone in a directory; one stderr line naming the missing file's path, nothing on stdout.
- [ ] **Step 2:** Run `python3 plugins/workflows-core/scripts/tree-snapshot.py --selftest`. Expected: FAIL.
- [ ] **Step 3: Implement.** Every git call of `snapshot()` and `fingerprint()` goes through one `git(*args, **kw)` over `gr.run(read, …)`; `NotRun` and a module that cannot be loaded are `CannotRun`. `in_head` asks `rev-parse --verify -q HEAD:./<p>`. After the status, for each path of `changed_inside(read, <the pathspec>)`: no record → `{"xy": " M", "paths": [p]}`; a record whose second column is a space → `M` there. `filtered` is `gr.filtered(read, <the fingerprinted paths>)`. `load()` accepts a snapshot with no `filtered` and refuses one whose `filtered` is no list. The docstring says what is read and how, that a submodule's fingerprint is `-`, so a further change inside one already changed does not show, and what `filtered` and `note` mean.
- [ ] **Step 4:** Run the self-test on the three gits. Expected: PASS. Mutants that must fail: `cat-file -e` back in `in_head`; `changed_inside` not called; the status run by plain git.
- [ ] **Step 5:** `cp` the script and `git-read.py` into the three plugins; run the workflow's *copied scripts* step's body (exit 0). **Commit** — `fix(workflows-core,dev-workflows,docs-workflows,product-workflows): tree-snapshot.py reads through the inert read; a submodule or an unfetched file is never "created" (GIT-READ-CONFIG B2a)`.

### Task 4: `run-folder.py`

**Files:** Modify and test: `plugins/workflows-core/scripts/run-folder.py`. Copy to `dev-workflows`, `product-workflows`, `security-workflows`. Create `plugins/security-workflows/scripts/git-read.py`.

**Interfaces — Consumes:** Task 2's. **Produces:** `"note": FILTERED`, Task 3's text, in an `interrupted` answer's `left` entry for a path a driver applies to.

- [ ] **Step 1: Write the failing cases**, through the script's command line, as its other writer cases are: `writer-runs-nothing-the-tree-names` (Task 3's four markers; the second `writer` call by a copy of the script beside a `git-read.py` that is plain git); `writer-submodule` (a file edited inside a submodule → `left` is `[{"path": "sub", "before": "clean", "now": "dir"}]`; `done` → `wrote` is `{"sub": "dir"}`; under `--scope f`, `before` is `{}`); `writer-filtered-note` (a touched `x.bin` has the note, an edited `f` has none); `without-git-read-beside-it` (`open` exits 0; `writer` exits 2 with one stderr line naming the missing file, `run.json` unchanged).
- [ ] **Step 2:** Run `python3 plugins/workflows-core/scripts/run-folder.py --selftest` in the background (minutes). Expected: those four FAIL.
- [ ] **Step 3: Implement.** `snapshot_scope()` makes its status and `changed_inside(read, *scope)` through one `Inert` of the top level, each git call capped at `GIT_TIMEOUT * 6`; `NotRun` is `CannotRun`. The module is loaded there and nowhere else. `git_value()` and `tree_root()` stay plain (R1). The docstring says which calls are plain and why, that a submodule changed inside is listed as `dir`, which shows no further change in it, and what the note means.
- [ ] **Step 4:** Run the self-test. Expected: PASS. Mutants that must fail: the status run by plain git; `changed_inside` not called.
- [ ] **Step 5:** `cp` into the three plugins; run the *copied scripts* step's body. `scripts/selftests/specs-git-mutants.json` breaks `run-folder.py`'s `redact_url`, which this task does not touch: check its `find` text still occurs once. **Commit** — `fix(workflows-core,dev-workflows,product-workflows,security-workflows): run-folder.py's writer snapshot reads through the inert read (GIT-READ-CONFIG B2a)`.

### Task 5: `lineage.py` and its reference

**Files:** Modify and test: `plugins/workflows-core/scripts/lineage.py`. Modify: `plugins/workflows-core/references/document-lineage.md` §2 step 5 and §5 step 1.

**Interfaces — Consumes:** Task 2's `filtered()`. **Produces:** two stderr lines, each a `LineageError`:
- `<path>: this clone has not fetched it; fetch what its folder holds, then run this again: git -C <specs> log -p --format= --output=/dev/null --branches --remotes=origin HEAD -- <':(literal)./<folder>'>`, each value `shlex.quote`d;
- `<path>: a filter driver applies to it, and the blob a commit would store for it cannot be told without running that driver`.

- [ ] **Step 1: Write the failing tests:**
  - `test_no_read_runs_what_the_configuration_names`: `core.fsmonitor`, a filter for `*.lfs.md`, a `post-index-change` hook, `log.showSignature=true` with `gpg.program`, a commit with a `gpgsig` header. `capture`, `check` and `moved` leave no marker; the capture of a plain document gives the blob git stores; a capture that names the `.lfs.md` one is refused, its filter not run; with the module replaced by a plain-git stand-in, exactly `clean`, `fsmonitor`, `gpg`, `hook` appear.
  - `test_a_driver_elsewhere_changes_no_capture`: M9, in a repository and in a directory that is none; both blobs the committed one.
  - `test_what_a_partial_clone_lacks_is_never_absent`: `blob:none` and `tree:0` clones whose origin . `check`, `moved` and `capture --from-ref` at `origin/main` are each refused with the fetch command; the command, run by `sh -c`, exits 0, after which `check` answers as in the whole repository; a path no ref holds is `None` before and after.
  - `test_a_crlf_copy_whose_index_blob_was_never_fetched`: M7, refused; once the blob is fetched, the blob `_git_add_oracle` gives.
  - `test_without_git_read_beside_it`: `check` exits 1 with one line naming the missing file; `accept`, which reads no git, exits 0.
  - In `_SETTINGS`, *`*.md filter=x`, a clean filter* becomes the same attribute with no driver defined, under `core.autocrlf=true`. `_Repo.run` clears the script's cached reads, since a test changes the configuration between calls.
- [ ] **Step 2:** Run `python3 plugins/workflows-core/scripts/lineage.py --selftest`. Expected: FAIL.
- [ ] **Step 3: Implement.** `_git(specs, *args, data=None, settings=())` runs through one `Inert` per `specs` string, cached in the module and loaded at the first git call; `NotRun` and a module that cannot be loaded are `LineageError`. The `-c core.precomposeunicode=false` of two calls goes in `settings`. `_Adder` runs its `add` and `ls-files` by `argv()` under the read's environment with its own `GIT_INDEX_FILE`, `GIT_OBJECT_DIRECTORY` and `GIT_ALTERNATE_OBJECT_DIRECTORIES`; `blob(path, data)`, once `_setup()` finds a repository, asks `filtered()` first, and, where `data` holds a CR, that the index's blob for the path is here. `_blob_at()`, where no form resolves and the path holds no `..`, tells an absent path from an unread one by `ls-tree <ref> -- ./<form>…`, which exits 0 for the first and fails on a folder it cannot read, where the ref is a commit. `_held()` raises where the `log` fails and the ref is a commit. `_text_at(specs, blob, path)` reads a blob a ref holds at a path, and raises where the clone lacks it; it takes the place of each `_cat_blob(…) or ""` on such a blob: `capture`, `_above`, `check` (twice), `_skip_set`, `_link`'s current copy, `_judge`. `_cat_blob` stays for a recorded blob, which may stand nowhere.
- [ ] **Step 4:** Run the self-test on the three gits. Expected: PASS. Mutants that must fail: `filtered` not asked; `ls-tree` not asked; one `_text_at` back to `_cat_blob(…) or ""` in `check`'s walk; the CR test removed; `add` run by plain git.
- [ ] **Step 5: The reference.** §2 step 5's list of why the clone lacks a recorded blob gains a partial clone that never fetched it. §5 step 1's sentence on what decides the blob loses the clean filter, and says: the script reads through the inert read (`workflows-core:read-only-repos` §9), so it runs no filter driver, and a `--from-disk` input one applies to, as git-lfs's does, fails the capture; and in a partial clone a document `<default-ref>` names and the clone never fetched fails the call, here and in §6, §8 and §9, with the command that fetches it in the error's line, and is never taken for an absent document or one without a record.
- [ ] **Step 6: Commit** — `fix(workflows-core): lineage.py reads through the inert read; a filtered document is refused and an unfetched one is an error, never absent (GIT-READ-CONFIG B2a)`.

### Task 6: The claims, `to-fix.md`

**Files:** Modify: `plugins/dev-workflows/commands/conformance.md`, `ready.md`; `plugins/docs-workflows/commands/document.md`; `plugins/product-workflows/commands/epics.md`; `plugins/workflows-core/references/read-only-repos.md` §9, `run-folder.md` *run-writer* steps 1 and 5; `plugins/dev-workflows/docs/commands/implement.md`; `plugins/security-workflows/docs/README.md`; `.claude/rules/workflows-core-bounded-run.md`, `.claude/rules/security-workflows.md`; `docs/superpowers/to-fix.md`; what C8 found.

- [ ] **Step 1:** The four commands' sentence: `` with `--no-optional-locks`, so the read takes no lock on <a|that> repository's index and never rewrites it, whoever else is working in it `` → `` by the inert read (`workflows-core:read-only-repos` §9), so the read runs no program <a|that> repository's configuration names, takes no lock on its index and never rewrites it, whoever else is working in it ``. The script's name is not written there: §9's recipe takes a file that names it for a caller.
- [ ] **Step 2:** `read-only-repos` §9's submodule bullet: a script asks `changed_inside()`, which names them. `run-folder.md`: step 1's snapshot lists each path `git status` lists and each submodule changed inside; step 5's `left` entry can carry a `note`, which the question repeats.
- [ ] **Step 3:** `implement.md`'s page, beside the sentence on what the run reads: a file git-lfs or another filter covers can be listed though only its timestamp changed, and the run says so beside it. The security page and rule: four scripts, `git-read.py` the third copy, its count's command re-run. The bounded-run rule: `dev-workflows`, `docs-workflows`, `product-workflows` and `security-workflows` ship `git-read.py`, which their copies of the two scripts load; a change to it is copied into all four in the same commit.
- [ ] **Step 4:** `to-fix.md`'s GIT-READ-CONFIG, narrowed to what is left: B2a landed, its three scripts out of the lists; each figure re-derived by its own recipe; B2a's bullets in *What would fix it* gone, B2b's and B3's kept. New sub-bullets: a specs repository whose own documents a filter covers stops each command at its capture (R6), with the index's own blob for an unmodified file as the lead; a further change inside a submodule already changed does not show in `tree-snapshot.py` or `run-folder.py`, before this batch either.
- [ ] **Step 5:** Run the census again into `census-after.txt`; each of C1–C7 at its stated count. Run the quick gates. **Commit** — `docs: what the three converted scripts read and run, said as they now do; GIT-READ-CONFIG narrowed (B2a)`.

### Task 7: The release

**Files:** `plugins/{workflows-core,dev-workflows,docs-workflows,product-workflows,security-workflows}/.claude-plugin/plugin.json` and `CHANGELOG.md`; `.claude-plugin/marketplace.json`.

- [ ] **Step 1:** `git fetch -q origin`; where `origin/main` moved, merge it. Take each version above what `origin/main` and the merged branch hold: `workflows-core` the next minor, the other four the next patch.
- [ ] **Step 2:** One section per plugin, dated the UTC day it lands, saying what changes for a person: no program a repository's configuration names is run by these reads; a submodule changed inside is no longer offered for deletion; what a git-lfs user, a partial clone's user and, where the configuration names a filter, a user of a git before 2.31 will see. The four others say theirs is a copy of `workflows-core`'s and name what in them reads through it.
- [ ] **Step 3:** The quick gates. **Commit** — `release: … (GIT-READ-CONFIG B2a)`, naming each version.

### Task 8: The verification record (written last)

**Files:** Create: `docs/superpowers/verification/2026-12-23-git-read-config-b2a.md`.

- [ ] After the final review, its fix wave and the one full run: what shipped and at which head; each self-test's tally on each git; the mutants; the census before and after; the figures in `to-fix.md` with their recipes; the run's `RESULT` line and which steps ran; what the reviews found; the rulings with their costs; what is left open; what B2b and B3 should know. Every value re-derived at the head it speaks of. **Commit** — `docs(verification): GIT-READ-CONFIG B2a`.
