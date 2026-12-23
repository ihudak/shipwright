# GIT-READ-CONFIG B2a — the copied readers — verification record

**Plan:** `docs/superpowers/plans/2026-12-23-git-read-config-b2a.md`, rulings R1 to R12 and *What changed while it was built*. **Spec:** `docs/superpowers/specs/2026-12-23-git-read-config-design.md` §7 item 2.

## 1. What shipped

`tree-snapshot.py`, `run-folder.py` and `lineage.py` read git through `git-read.py`'s inert read, with byte-equal copies: `git-read.py` in all five plugins, `tree-snapshot.py` in four, `run-folder.py` in four. `git-read.py` gained `changes()`, a status that lists what a plain one lists; `lineage.py` gained `fetch`. `run-folder.py`'s `rev-parse` and `config --get remote.origin.url` stay plain: they run no program (R1).

**Code head:** `452cc0c87`; what follows it is this record alone. **Base:** `origin/main` at `a688b17d9`, merged. **Versions:** `workflows-core` 1.129.0, `dev-workflows` 4.75.2, `docs-workflows` 1.56.10, `product-workflows` 3.104.3, `security-workflows` 0.13.24, each section dated 2026-12-23. `main` moved three times during the batch (`98103e75c`, `eca9e8a7c`, `a688b17d9`); each was merged.

**Where measured:** Linux 6.18.67, git 2.56.1, Python 3.15.2, 12 cores at a load of 8 to 21.

## 2. The self-tests, at `452cc0c87`

| | git 2.56.1 | 2.43.0 | 2.39.5 |
|---|---|---|---|
| `git-read.py` | 126 cases, 0 skipped | 126, 13 skipped | 126, 13 skipped |
| `tree-snapshot.py` | PASS | PASS | PASS |
| `lineage.py` | 116 passed | 116 passed | 116 passed |
| `run-folder.py` | 75 PASS lines | not run | not run |

On Python 3.11, `tree-snapshot.py` and `lineage.py` pass too. The 13 skips are B1's own, for features those gits lack. Under load, B1's `t8_ext.inert` failed once on 2.43.0 (`exit -13`, a closed pipe) and passed in each later run.

**P4's case, per script** — each marker absent under the inert read and present with it taken away: `tree-snapshot.py` and `run-folder.py`: `clean`, `fsmonitor`, `post-index-change`, and a submodule's own `clean`; `lineage.py`: `clean`, `fsmonitor`, `gpg`, `hook`; `lineage.py fetch`: `gpg`, `merge`, `textconv`, with a hook the configuration defines and `gc.recentObjectsHook` configured beside them.

**The mutants:** 59, each removing or changing one element of a scratch copy, run at `da7a231e5`: 0 survive. The two commits of code after it change how one setting's spelling is read, one test's value and a docstring.

## 3. What the batch measured

The plan's table, M1 to M13, holds the cases. The ones a later batch meets:

- In a partial clone a bare conversion of `lineage.py` did not fail; it answered. It listed withdrawals nobody made, called a document one without a lineage record, or called it absent.
- A sparse, blobless clone lacks most ignore files of its index. The first form of the check for them made every tree read there fail; the final review found it. Only one whose folder stands in the work tree, or above a path asked about, matters.
- A `git log -p` printed for the user ran the textconv, the filter's `smudge`, gpg, a merge driver under `log.diffMerges=remerge`, and on 2.56.1 a hook the configuration defines. With `git-read.py`'s fixed settings and flags in it, the last two still ran.
- A fetch ends in git's own maintenance, whose gc runs `gc.recentObjectsHook` (2.56.1 and 2.43.0, the final review's run).
- `changes()` against a plain `status`: equal in each state of the self-test on three gits, and in the re-review's 2,088 combinations of the settings that hide a submodule.

**Cost**, medians at a load of about 20, of the code before the reviews: `tree-snapshot.py snapshot` 164 → 225 ms, `lineage.py check` 379 → 474 ms, `lineage.py capture` 386 → 419 ms.

## 4. The claim census

Counted wrap-insensitively over `plugins/`, `README.md`, `CLAUDE.md`, `.claude/rules/`, `docs/maintainers/`, `.github/` and `scripts/`, outside `CHANGELOG.md`:

| Claim | before | at `452cc0c87` |
|---|---|---|
| C1, a tree read is made with `--no-optional-locks` | 4 | 0 |
| C2, every git call of `tree-snapshot.py` is `git --no-optional-locks` | 4 | 0 |
| C3 and C4, the capture applies the path's clean filter | 2 and 1 | 0 and 0 |
| C5, `security-workflows` ships three scripts | 2 | 0 |
| C6, another plugin ships `git-read.py` once a file of its own uses it | 1 | 0 |
| C7, no read has moved onto it (`to-fix.md`) | 1 | 0 |

`to-fix.md`'s figures at that head, by its own recipes: 37 files list a read, 17 of them still to move; 464 prose lines in 87 files; 90 fetch lines in 37 files.

## 5. The final run

`runsteps.py` on `452cc0c87` in a detached snapshot, six steps at once: every `run:` step of `validate-catalog.yml` but `check-docs.sh --selftest`. The three commands of `CLAUDE.md`'s *Running the gates* print nothing here, so that step is left out. Its last line: `RESULT ok: 47 run (48 steps in the workflow, 1 left out, 0 added), 1919 s, HEAD=452cc0c87d9ed2d3bc0cd6583aa47cee9cd51bb6`.

## 6. What the reviews found

| Review | Found | Closed |
|---|---|---|
| Plan (opus) | 1 Critical, 7 Important, 10 Minor | all in the plan |
| Code, Tasks 2 to 5, at `636b81eb4` (sonnet) | 5 Important, 5 Minor | `56c608410` |
| An automated security review, through the coordinating session, on `636b81eb4` | 1: the printed fetch command runs a textconv | `56c608410` |
| Final, whole branch, at `08a6e7d17` (opus) | 1 Critical, 4 Important, 9 Minor | `da7a231e5`, `6700eedf3` |
| Re-review of that wave's script changes (sonnet) | every finding addressed; 3 Minor | two in `665842355`; one left (§8) |

## 7. Rulings

The plan's R1 to R12, each with its cost there. The ledger's:

1. **Task 1 ran beside the plan review.** *Cost if wrong:* a repeated baseline.
2. **No implementer was dispatched for Tasks 2 to 5** (R12), and one task review covers them. *Cost if wrong:* a defect a second writer would have met is left to the reviews.
3. **The printed command is `lineage.py fetch`**, not a `git log` line built from `git-read.py`'s settings, since a hook's name cannot always be written in a line. *Cost if wrong:* one more subcommand.
4. **`56c608410` got no re-review of its own**; the final review read it. *Cost if wrong:* a defect found one step later.
5. **The line for an ignore file never fetched gives words, not a git command**, where the final review proposed `git show`. *Cost if wrong:* a user who has to know `git show :<path>`.
6. **The re-review read the scripts alone**; the prose took the reviewer's text. *Cost if wrong:* a sentence.

## 8. Left open, and not checked

- **Filed in `to-fix.md`, under GIT-READ-CONFIG:** a specs repository whose own documents a filter covers can capture no lineage; the fetch command the gates print runs programs and misses a merge's own copy; a further change inside a submodule already changed does not show.
- **Parked:** `_here()` does not match an absolute path spelled through a link to the repository. No caller passes an absolute path.
- **Not run:** macOS, real git-lfs (a stand-in filter was used), a repository another user owns (git's test variable was used), and a fetch over a network.

## For the later batches

**B2b** (`session-branch.py`, `specs-git.py` and its modules, `sibling-epics.py`)

- A `status` goes through `changes()`. It calls a file stored before its driver covered it clean where a plain status calls it changed once touched; decide what a clean-tree test says of it.
- Each `NotRun` reaches a user as one printed line, so its remedy belongs in `git-read.py`. A git before 2.31 then stops every command whose configuration defines a filter or merge driver; the README says so since this batch.
- Never print a plain git command for the user to run. The gates' own can become `lineage.py fetch`.
- Build one `Inert` per repository, and another after the script writes configuration.
- Turning a missing object into an error needs a look at each caller that read it as empty: five of the seven in `lineage.py` had no test until a mutant showed it.

**B3 and GIT-FETCH-CONFIG**

- Automatic maintenance ends a fetch, a commit, a merge and a rebase, and runs `gc.recentObjectsHook`: `-c maintenance.auto=false -c gc.auto=0`.
- `filtered()` takes paths that are not on disk; what decides is whether an unfetched attributes file stands above one.
- The CHANGELOG sections of 4.75.2, 1.56.10 and 3.104.3 say the commands' other git calls still run what the configuration names. Sweep for that as the prose moves.
