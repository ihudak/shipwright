# `/docs-drift`, batch 1, the report — verification record

**Design:** `docs/superpowers/specs/2026-12-23-docs-drift-design.md`, approved by the maintainer 2026-12-23 with all seven recommendations. **Plan:** `docs/superpowers/plans/2026-12-23-docs-drift-batch1.md`, revision 2 and its re-check's seven edits. **Release:** `docs-workflows` 1.57.0, `workflows-core` 1.130.1, `dev-workflows` 4.75.5, `product-workflows` 3.105.1; the last three were renumbered after this record was measured (section 9).

**Measured at `b448ee39f`**, the branch's head, against its merge base with `origin/main`, `423f720d1`, on 2026-12-23, after the whole-branch review's fix wave and the check of that wave. Every value below was taken on that tree for this record, save where a line names another commit or a review. The workspace `.superpowers/sdd/2026-12-23-docs-drift/` is git-ignored; its files are cited by name.

## 1. The tree

- **V1.** `feat/docs-drift` at `b448ee39f`, clean; `git rev-list --count HEAD..origin/main` prints 0 as of a fetch at 20:18 CET.
- **V2.** 58 commits over the base, 8 of them merges. 98 files changed, 9,009 insertions and 649 deletions; 6 files added, none deleted: the design, the plan, the program, the reader, the command and its page. This record is one more.
- **V3. Code.** `scripts/drift-compare.py`, new, 5,917 lines, more than half of them its self-test; `scripts/backlog-lines.py`, +1,297 and −379, the formatter fix; one row each in `command-namespaces.json` and `specs_git_tail.py`; one CI step.
- **V4. The other tracks' files.** By the approval of the design's question 7, names, rows and counts alone, read word by word in the diff: `cost-emission.md`, `feedback-emission.md`, `followup-emission.md`, `specs-repo-git.md`, `specs_git_tail.py`. Beside them three truth edits: `specs-repo-git.md` §4's list also gains `/docs-write`, `/docs-verify` and `/docs-capture`; `followup-emission.md`'s callers gain `/fix`; `phase-handoff.md` §5 rule 2 excepts `/docs-drift`.
- **V5. The versions.** `docs-workflows` a minor and the three others a patch above `main`'s (1.56.11, 1.129.1, 4.75.3, 3.104.4), the same in `plugin.json`, the catalog and each CHANGELOG's first section, dated 2026-12-23.
- **V6. Sizes.** `CLAUDE.md` 34,822 characters; the largest rules file 19,814; the command 38,808; the reader 2,433 words.

## 2. The self-tests

| Script | At | Result |
|---|---|---|
| `drift-compare.py` | `91667fb1d` | 92 passed |
| `backlog-lines.py` | `bdb0372ce` | 339 passed |
| `specs-git.py --group tail_cost` | `91667fb1d` | 227 checks |

No script changed after `bdb0372ce`.

## 3. The program against git

By the reviewers, on repositories they generated, each answer held to git's own in the full source:

- **`unchanged` is never false** in about 44,000 comparisons over some 100 histories and 27 kinds of clone (`review-t3.md`), nor in 29,500 more over 30 kinds after the fixes (`review-t3-r1.md`). The first run found the one exception, a replace ref, since closed.
- **A difference is whole**: 9,353 generated pairs, each shown difference applied to the old text giving the new, under 493 configurations (`review-t4.md`).
- **An answer that does not hold is refused**: 4,140 random answers near the truth, then 1,320 (`review-t6.md`, `review-t6-r1.md`).
- **A credential in an origin's address** reaches no output of any verb, and no request leaves: the self-test's `origin_token_never_shown` and `specs_token_never_shown`, each seen failing with the protection taken away.
- **No program a repository's configuration names runs**: the five verbs over git-read.py's own hostile lab.

## 4. The reader, live

Opus readers, each given one page of the planted project and not its answer. The answers are in `live-reader-1/` to `live-reader-4/`.

| Run | Prompt at | Right |
|---|---|---|
| 1, four plain pages | `2bd9c5339` | 4 of 4 |
| 2, those and four hard ones | `d0483237a` | 8 of 8 |
| 3, a harmless page by three readers, two pages again | `c9cbb5b12` | 2 of 5: the harmless page came back *cannot tell* three times |
| 4, that page and its opposite, after one sentence was added | `008329500` | 4 of 4 |

For this record the last answer to each of the nine pages was tested again by the program at `b448ee39f`: all nine hold, and the report gives `5 need a look · 1 cannot tell · 3 read, the change does not touch the page · 1 not compared`, `1 unchanged`, the planted answers. HEAD and `git status` of both repositories were equal before and after.

**These pages are small and made up, and the hard ones were built from faults already found.** They show that the chain works. They do not measure how often the reader is right on real documentation.

## 5. The command

Traced from Phase 0 to its end on the planted project and on scratch copies, each call taken from the file (`task-8-report.md`, *Part 2*, at `0541d48ff`): 28 rows of runs, each ending where it should, every repository equal before and after but for the profile's redaction. The fix wave's two changed calls, the fetch and the question to `origin`, ran through `bounded.py` on 24 more clones (`review-wave.md`).

## 6. The gates

- **All eight**, on `91667fb1d`: pass. The commit above it changes four Markdown files; six of the eight ran on it, and pass.
- **How often.** By the maintainer's rule of 2026-12-23, a change ran only what it could break, and the eight gates ran on the merged tree, twice; the first of these found an over-long table cell and an incomplete list, both fixed.
- **The CI list was not run here.** GitHub runs it on the pull request, the docs gate's own self-test included, since this branch changes `.github/`.

## 7. The reviews

- The design: a Fable review and an Opus re-check. The plan: a Fable review (8 Important, all taken) and an Opus re-check (seven edits, all taken).
- Each build task: an independent Opus review and, where it found anything but wording, a re-review. The findings that mattered most: a repair that dropped a person's words and said it had not (`walk-mend`), four readings of the prompt that led to a wrong *not touched*, an answer that passed for another page, and two states in which a page was compared at the wrong branch. All are fixed.
- The whole branch: a Fable review, *merge after fixes*, 3 Important, 9 Minor, 4 Nits; all fixed but two Nits left with their grounds. Then a check of that wave by a reviewer new to the branch: *ready for the pull request*, three Minors, taken or logged.

## 8. Not verified

- **No run of `/docs-drift` as an installed command**, nor of `/docs-audit --refresh`, `/docs-write`, `/docs-verify` or `/docs-capture` with this batch's changes. The live checks are in `docs/superpowers/to-test-on-real-project.md`.
- **The reader on real pages**: its misses, its false alarms and its cost. Batch 4's decision rests on them.
- macOS, any git but 2.56.1, a real server as `origin`, and speed on a large repository.
- The formatter fix through a real lint-staged hook, and formatters other than Prettier.

## 9. After this record: `main` at `290d82597`

Pull request #297 merged while this one's checks ran, and took the numbers 1.129.2, 4.75.4 and 3.104.5. `main` was merged in at 20:55 CET. Seven files conflicted, release files all: each CHANGELOG is `main`'s with this batch's section on top, and the three releases moved to 1.130.1, 4.75.5 and 3.105.1. No text or script of the batch changed. The eight gates pass on the merged tree, and so does `main`'s new `scripts/selftests/hook_isolation_selftest.py`. Sections 1 to 8 stand for the tree they were measured on.
