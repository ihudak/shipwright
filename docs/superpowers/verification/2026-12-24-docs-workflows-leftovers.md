# Verification record: the eleven open defects `docs-workflows` alone owned

**Release:** `docs-workflows` 1.60.0, `workflows-core` 1.134.2. **Plan:** `docs/superpowers/plans/2026-12-24-docs-workflows-leftovers.md`, revision 2. **Branch:** `fix/docs-workflows-leftovers`. Written on 2026-12-24, after the last fix; every figure is measured on the tree it names.

## 1. The tree, at `241f026d0`

- **V1.** Clean, on `main` at `a78a68685`: 40 commits over it, 10 of them merges; 64 files, 1,601 insertions, 504 deletions. `backlog-lines.py` +559 −43, `drift-compare.py` +234 −48.
- **V2.** `plugin.json` and `marketplace.json` agree on both versions.
- **V3.** Outside `docs-workflows`: three texts of `workflows-core` (`document-lineage` §6 step 6, `bounded-run`'s list, its page on the references) with its version and changelog. No script of another plugin.
- **V4.** The eleven entries are out of `to-fix.md`: AUDIT-PARTIAL-CLONE, JOURNEY-REMOVED, RENAMED-DEFAULT, NARROWED-BASE, REPOS-PATH-LIST, MOUNT-WORKING-COPY, PROSEWRAP-MARKER, NAV-FLOW-SPREAD, MARK-ROUND-TRIP, WHATSNEW-TWO-BRANCHES, RETITLED-VERSION. What is left of two of them, and two limits of git's own, stand under *Accepted*, each with its sign and its remedy.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| `backlog-lines.py --selftest`, whole | 361 passed |
| `drift-compare.py --selftest`, whole | 116 passed |
| `lineage.py --selftest`, whole | 118 passed |
| `specs-git.py --selftest --group skill` | 166 checks passed |
| `check-inline-python`, `mutants.py --check` | 138 programs, 0 without `-I -X utf8`; 551 mutants, 0 stale |
| The eight gates | 8 of 8, at `241f026d0` |

The self-tests ran at `b28aa29e6`. After it six texts changed and no script; the cases that read those texts ran again. The first full run of the gates found three problems that the quick ones cannot see: two citations of a section that was not loaded there, and `$PATH` counted as a setting. The complete CI list runs on the pull request. After these runs `main` was merged in once more, at `54819c39c` (`product-workflows` 3.108.0, no file of this plugin): two conflicts, in `to-fix.md` and the coupling rules, both sides kept, and the quick gates and `citations` run again.

## 3. Run on scratch, from the committed text

- **The base:** clones made before a rename (full, pruned, `--depth 1`, `--single-branch`), narrowed, with a guessed name, without `origin`, with one that is silent, gone or a fork; each with its base, its printed line, and that line's command run. Connections to `origin`: ordinary 3, `--depth 1` 4, silent 1.
- **The switch and the pull:** 17 states. An ignored file in the way is named and kept in each; a made-up token in `origin`'s address was printed by none.
- **A unit merged on `origin` while the person answers** is seen by the check after the pull.
- **Read-only specs folders:** real bind mounts, the whole tree or `.git` alone read-only, with the PRD on the default branch, on another branch, and landed between two runs.
- **The merges:** 8,999 pairs of histories of one unit, both directions. 8,951 conflict; the other 48 end on the right status.
- **`mkdocs.yml`:** 6,155 files as Prettier writes them, each beside its one-line form, one answer in every pair; about 200,000 placements compared with two YAML parsers, none wrong.
- **The markers:** 57,150 pages through Prettier 2.0.5, 2.8.8, 3.0.0 and 3.10.3, one to three passes; none with an open question passes.
- **The drafts of a *What's new* page:** 30,720 formatted pages, none with a changed draft; 360,000 edits, none of which leads to an overwritten sentence.

## 4. The reviews

Each task was built by one agent and reviewed by another, up to three rounds; then the whole branch; then the fixes that followed, by an agent of their own, checked by another. What the reviews found that the plan had not:

- a quoted question's marker that a second formatting hid again (Critical, never released);
- a refresh that marked the pages of a repository it could not read as gone;
- a credential in git's message after a failed switch, and in reads of a treeless clone;
- a pull that overwrites an ignored file;
- a draft lost at the end of a run where the PRD folder cannot be written;
- `--depth` clones, which the first cure of a rename did not reach.

Two rulings of the controller's were wrong and were taken back: that a repository's surfaces are kept without its name being settled first, and that a backlog run need not fetch twice.

## 5. Not verified

- **No command was run as installed**, and no agent read these texts in a live run. `docs/superpowers/to-test-on-real-project.md` holds six runs for that.
- git other than 2.56.1; a real `http` or `ssh` server; a real Mac but for the self-tests in CI.
- A Docusaurus or MkDocs build of a page with the two comment lines. What is said of Docusaurus is from its documentation (3.10.2).
- **Known and elsewhere:** `workflows-core`'s `code-scanner` still overwrites an ignored file in a code clone, and shows git's message after a failed switch; both are the other session's, under D15 and in its prose batch.
