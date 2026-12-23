# GIT-READ-CONFIG B2b — the specs repository's scripts — `workflows-core` 1.132.0 — verification record

Written last, on 2026-12-23. Plan: `docs/superpowers/plans/2026-12-23-git-read-config-b2b.md`. Branch `fix/git-read-config-b2b`, code head `9913ed8c5`, which holds `main` at `a34cb2112`. With `dev-workflows` 4.76.1, whose `run-state.py` self-test names the script that now holds `redact_text`.

## 1. The final run

`RESULT ok: 51 run (51 steps in the workflow, 0 left out, 0 added), 2542 s` — every `run:` step of `validate-catalog.yml`, none left out, in a detached worktree of that head, five side by side, on git 2.56.1. `specs-git.py --selftest`: `PASS (3204 checks)`.

The branch then gained this record and `main` at `8bbe02e19` (batch B3b, `product-workflows` 3.106.1), whose one clash was `to-fix.md`'s GIT-READ-CONFIG entry. It changed nothing under `plugins/workflows-core/` and no copied script, so by the maintainer's lighter rule no full run was made on the merged head: the quick gates and the self-tests of the six scripts B3b changed run there, on this record too, and their output is not copied here. The entry's counts were taken again on the merged tree by its own recipes: 3 scripts left, 38 files by the recipe, 465 prose lines in 86 files, 16 and 23.

Before it, `RESULT ok: 51 run (51 steps in the workflow, 0 left out, 0 added)` on `c2e0e9a12`; `main` then moved, with changes to `forge.py`, `specs_git_handoff.py` and the self-test, so everything ran again.

## 2. Before and after, per defect

"Before" is `eca9e8a7c`, the commit the branch was cut from; "now" is the code head. Measured in throwaway repositories.

| Defect | Before | Now |
|---|---|---|
| A read runs what the configuration names (fsmonitor, filter, external diff, gpg, merge driver, hook) | 100 runs in the log of the reviewer's flow over start, end, the gates, handoff, replay, land and the session branch (`main`'s scripts at `423f720d1`) | none; group `inert` first shows each program run by plain git |
| `branch-merged` of a squash-merged branch under a global `diff.external` | `merged: false` | `merged: true`, test 3 |
| the same under `log.showSignature=true` | right already: `patch-id` passes over gpg's text. The brief and the design say it was broken; it was not in this case | right, and gpg is not run |
| BRANCH-MERGED-SHOWS-URL: a `blob:none` clone whose origin answers 401, a token in its URL | exit 2, the token printed | exit 2, no token. Every line that quotes git takes one path, which redacts the whole text and then cuts it |
| A promisor remote named with the byte `0xff` | a partial clone taken for a complete one | known for one |
| FORGE-PUSH-PIPE: a push with options and nothing new | 4 of 60 with a short option; 30 of 30 with 68 KB | no option is sent, and git exits 0. With a new commit it never died (0 of 30) |

**The cause of FORGE-PUSH-PIPE:** `receive-pack` reads no push option where no ref is to change, and ends; git is still writing them. The self-test asks for more than a pipe holds, so git's death there does not depend on chance, and checks first that plain git dies.

## 3. What a git-lfs user meets

With a stand-in driver over `*.png`, `*.bin` or `*.md`; git-lfs itself was not run.

- **A file just checked out is never called changed**: its recorded size, times and inode equal the file's. An inert `status` alone lists it (measured).
- **A file something wrote again** cannot be told from a changed one without the filter: `status` and `handoff-diff` name it in `unread`, G1 still ends the preflight and says so, and one `git status` settles it. A commit takes it as before, by plain git, as the pointer.
- **Where the filter covers the session files**, landing and the session branch's commit stop and name the file; the plain commit takes it.

## 4. What stops in a partial clone

A `blob:none` clone where a teammate changed the same session file. Each stop names `lineage.py fetch`, after which `land` and `replay` succeed (group `inert`), and `branch-merged` and `handoff-diff` answer (run by hand).

| Call | Before | Now, until the fetch |
|---|---|---|
| `replay` | replayed and pushed | exit 2 |
| `land` | landed | exit 2 |
| `session-branch.py commit` | committed, `main` merged in | committed, the merge left with its reason |
| `branch-merged`, not merged | `merged: false` | exit 2 |
| `handoff-diff` of that file | `differ: true` | exit 2 |

## 5. The reviews

- **The final review**, at `acb61c727`: 1 Critical, 5 Important, 5 Minor, all closed. The Critical: in a `blob:none` clone in session-branch mode, a stopped put-back recorded a teammate's cost file as placed, and the next commit deleted it from the session branch and pushed that.
- **Found by the controller while merging**: `diff --numstat` lists a touched binary file that holds what it held, so a gate could have offered to discard a clean image. Fixed in `bf3f2fbc9`, and compared with plain `git diff` in 40 random repositories: no difference, and the index unwritten.
- **The re-review of the fixes**, at `51b5370aa`: 4 medium, 7 low. Nine are fixed in `8bd31c16b`, one is stated in a docstring (§7, the second point), and one is left as on `main` (§7, the first). Those nine had no review of their own: each has a test and a killed mutant, but for a docstring and the empty folder an undo left, and five of the reviewer's reproductions were run again on them, clean.
- **The coordinator's finding**, that a kept read outlived the configuration it was built from: every read kept is dropped after any call or file write that can change it. Both reported cases are tests, with a mutant that keeps the cache.

The mutants file holds 497, from 436; `mutants.py --check` finds none stale. Each new one was seen killed by `--only`.

## 6. Rulings, with their cost if wrong

- **No index refresh in place of `status`'s**, against the design's §5: under a switched-off filter it would record size 0 for a clean git-lfs file. *Cost:* a touched file is compared again at each read until the user's own git refreshes the index.
- **G1 still stops for a file it cannot tell.** *Cost:* a git-lfs user who touched a file and changed nothing runs `git status` once.
- **The gate's row C′ leaves such a file out**, since git's own switch refuses a changed one. *Cost:* the refusal comes one step later; it names the files.
- **`write-tree --missing-ok` on the scratch index.** *Cost:* an object lost from a complete clone is noticed later than it was.
- **`forge.py` stays on plain git**: a missing parent commit made `rev-list` fail and fetched nothing, and its logs ask for no signature. *Cost:* a read added there later must be looked at again.
- **No `plugin-updates-coupling.md` bullet**: `status` and `handoff-diff` gained keys and lost none. *Cost:* none known.
- **Git before 2.31 with a filter or merge driver configured: not supported**, for every command. The maintainer's decision of 2026-12-23, stated in the README alone.

## 7. Left open, and not checked

- A first session-branch commit stopped by something other than a filter (no user identity, a linked folder) leaves the branch it made behind, as before this batch.
- A filtered file whose bytes on disk are the index's blob reads as unchanged where the filter would make another blob of them. A git-lfs pointer left in place is not such a case.
- Three printed lines, and one of a held change, still promise the next run's commit for a session file a filter covers (`to-fix.md`).
- `git-read.py`'s own command prints git's error line unredacted. It fetches nothing, so no case that shows a credential is known.
- Not run: git-lfs and git-crypt themselves, macOS, any git but 2.56.1 on this batch's code.

## For the later batches

- `diff --numstat` lists a touched binary file whatever it holds, and ignores `--text`; `diff --name-only` compares contents only while it may write the index. `session-branch.py`'s `_differ` runs it on a copy.
- A scratch index under `core.splitIndex` writes a shared index into the repository: pass `core.splitIndex=false`.
- A read that can now stop needs a look at what was recorded or written before it: the Critical above was a record made one line too early.
- A kept `Inert` ends at every file write too, since a configuration can include a tracked file.
