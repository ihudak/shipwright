# `/docs-drift`, batches 2 and 3, the way back for a finished page — verification record

**Design:** `docs/superpowers/specs/2026-12-23-docs-drift-design.md`, approved by the maintainer 2026-12-23. **Plan:** `docs/superpowers/plans/2026-12-23-docs-drift-batch2-3.md`, revision 2. The design's two batches were built, reviewed and released as one, by the controller's ruling, told to the maintainer. **Release:** `docs-workflows` 1.59.0, `workflows-core` 1.132.3, `dev-workflows` 4.76.3.

**Measured at `dae1f46af`**, the branch's head, against its merge base with `origin/main`, `72465a5e3`, on 2026-12-24, after the whole-branch review's fix wave, the check of that wave, the merge of `main` and what that merge asked for. Every value below was taken on that tree for this record, save where a line names another commit or a review. The workspace `.superpowers/sdd/2026-12-23-docs-drift-b2/` is git-ignored; its files are cited by name.

## 1. The tree

- **V1.** `feat/docs-drift-b2` at `dae1f46af`, clean; `git rev-list --count HEAD..origin/main` printed 0 at 23:57 CET; pull request #303 landed while this was measured (section 6).
- **V2.** 39 commits over the base, 7 of them merges. 65 files changed, 3,561 insertions and 722 deletions; one file added, the plan. This record is one more.
- **V3. Code.** `drift-compare.py`, +1,877 and −238; `backlog-lines.py`, +723 and −109; no other script, hook or workflow.
- **V4. The other tracks' files.** In `workflows-core`, texts alone: `phase-handoff.md`, two lines on what reads a `release-notes.md` on the default branch, with its generated copies; the family map, the page on code grounding and `code-scanner`'s description. No file of TAIL-G1's changed.
- **V5. The versions.** `docs-workflows` a minor, the two others a patch, each the next free above `main`'s (1.58.1, 1.132.2, 4.76.2), the same in `plugin.json`, the catalog and each CHANGELOG's first section, dated 2026-12-23.
- **V6. Sizes.** The largest rules file 19,979 characters; `docs-verify.md` 365,539, `docs-write.md` 238,075, `docs-drift.md` 40,856.

## 2. The self-tests and the gates, at `dae1f46af`

| | Result |
|---|---|
| `drift-compare.py --selftest` | 113 passed |
| `backlog-lines.py --selftest` | 348 passed |
| The eight gates, at `e18206e3f` | 8 of 8; six of them again here |

The gates ran on the merged tree twice, by the maintainer's rule: at `4c0a76ca0`, before the final review, and at `e18206e3f`, after it. The complete CI list runs once, on the pull request.

## 3. The whole loop, at `dae1f46af`

`loop.py` of Task 7's trace (`task-7-report.md`), on a copy of this tree's plugin, on scratch repositories whose origins are paths, with a right answer put in each agent's place: 78 of 78 checks held.

- Six pages: a `verified` engineering page, a `published` user page that is walked, a `published` and a `drafted` *What's new* page, one whose source changed harmlessly, and one whose source did not change. Each of the first four held a `stale_reason:` line already, so this is each one's second mark; one run was made to fail half way, and left the committed page in place.
- The report's two lines are pasted into the backlog as printed; the commands' own calls correct or assemble each page, clear the reason and move the unit; everything is merged; the last report reads `6 unchanged`.
- No report changed anything in any of the three repositories but `origin`'s refs.

The final review ran two longer ones with the head's own scripts: a user page through two cycles, and a *What's new* page through five, a hand edit and a dated heading among them (`review-final.md`).

## 4. The scripts against generated input, by the reviewers

- **The clear changes nothing but the reason**: about 5,600 backlogs, byte for byte and by a YAML reader (`review-t12.md`).
- **`moved`**: all 343 combinations of merge-base, default-branch and working status (`review-t12.md`).
- **`reassemble` never replaces a body a person touched**: 1,333 kinds of edit, every one refused; 359 changes of frontmatter kept byte for byte (`review-t45.md`).
- **The comparison of a *What's new* page**: 1,511 trees, then 1,779 after the fixes, against an independent answer, no difference (`review-t45.md`, `review-t45-r1.md`).
- **Accented folder names**, brought by `main`'s #302: 184 trees and 254 clones, each under Linux's git and under one that composes names as a Mac's does, against an independent answer, no difference (`review-accent.md` and its last run). Before the fix, 16 of 24 spelling combinations took one drafts file for two, or for none.
- **The printed lines**: 6,000 hostile reasons pasted, the backlog in shape each time (`review-t45.md`).

## 5. The reviews

- The plan: a Fable review, 9 Important and 14 Minor, all taken.
- Each build task: an independent Opus review and a re-review. The findings that mattered most: a second mark that put the whole backlog out of shape; a merge advice that lost a person's mark; an older walk's answers recommended for a page marked since; a team's notes dropped where a heading had been given a date; a clean-up command that could remove a person's own stash.
- The whole branch: a Fable review, *merge after fixes*, no Critical and no Important, 7 Minor and 2 Nits, all fixed. Then a check of that wave and of the merge, *ready once two sentences change*, which they have.

## 6. After this record

Pull request #303 took `workflows-core` 1.132.2 while this was measured. `main` was merged in at `4f3247fdb`: one changelog conflicted, both sides kept, and this batch's `workflows-core` became 1.132.3. No text or script of the batch changed.

## 7. Not verified

- **No run of any of the four commands as installed, on a real project.** The live checks are in `docs/superpowers/to-test-on-real-project.md`.
- **No agent took part**: how the reader, composer, writer and reviewer behave on a `stale` page is read from their prompts.
- An older plugin beside a marked page: its script was run on such a backlog, its commands were not.
- **A real Mac**, but for the self-tests in CI, which run on the pull request; any git but 2.56.1; a real server as `origin`.
