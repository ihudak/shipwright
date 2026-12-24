# Verification record: the known defects of the documentation commands and the scan

**Releases:** `docs-workflows` 1.64.0, `security-workflows` 0.15.4. **Entries closed in `docs/superpowers/to-fix.md`:** SLUG-CALL (E1-22 of `docs/superpowers/reviews/2026-12-24-full-review-wave2-docs.md`), TREELESS-CODE-CLONE, AUDIT-READS-PAGES, SKIPPED-LINT-UNSAID, SCAN-FORMAT-WATCH, eleven of the twelve lines of DOCS-REVIEW-LEADS, two of them as limits the pages now state, and these two plugins' parts of ORIGIN-NAMED-TAG and NOCLOBBER-PLAIN. **Branch:** `fix/docs-small`. Written on 2026-12-24. Section 1 is the tree at `38082be71`, before the release files; the checks of section 2 ran with the release files in.

## 1. The tree, at `38082be71`

- **V1.** On `main` at `57aa3c3f6` (#317): 18 commits of fixes, one with the review's findings, and the merge of `main`; 41 files, 751 insertions, 151 deletions. Two files are new, `scripts/check-scan-format.py` and `.github/workflows/scan-format.yml`; none was removed or renamed.
- **V2.** `workflows-core`, `product-workflows` and `dev-workflows` are as on `main`, and so is every shared reference. `reference-parts.py generate` writes nothing.
- **V3.** The copies of `git-read.py` (5), `bounded.py` (5), `tree-snapshot.py` (4) and `run-folder.py` (4) are equal byte for byte, by their object ids.
- **V4.** One file conflicted in the merge, `docs/superpowers/to-fix.md`: `main` had rewritten the entry beside NOCLOBBER-PLAIN, and this branch NOCLOBBER-PLAIN itself. Both changes stand.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The eight gates | 8 of 8; `check-docs.sh` by its 27 parts, side by side |
| `backlog-lines.py --selftest`, plain and with names that differ only in case refused, as on macOS | 386 cases, 386 cases |
| `drift-compare.py --selftest`, which loads it, the same two ways | 116, 116 |
| `key-discovery.py --selftest`, the same two ways | 84, 84 |
| `check-scan-format.py --selftest`, the same two ways | 17 lines, 17 lines, all `ok` |
| `check-scan-format.py --plugin` on Claude Security 0.13.1, an installed copy | reads both reports |
| `origin_url_selftest.py`, `hook_isolation_selftest.py` | pass, pass |
| `run-shipped.py --check`, `mutants.py --check`, `check-inline-python.py` | 39 self-tests read; 825 mutants, 0 stale; 146 programs, 45 scripts |
| The diagram gate, on a copy of the tree | 57 blocks |
| The added lines, searched for names, addresses and home folders | none but the self-test's `check@example.invalid` |

The complete CI list, the self-tests no change touched among them, and the macOS run follow on the pull request.

## 3. How it was checked

- **The fixes.** Built by one agent, one commit an entry, and reviewed by another over all 18: no Critical finding, 1 Important, 7 Minor, 2 Nits. All are in. The Important one: five texts still said that a refresh keeps a surface while one of its files shows it, where that file can now be a documentation page.
- **SLUG-CALL**, with the old line and the new on eleven folder names: `$(touch …)`, a backtick and `"; touch …; "` ran with the old one and printed no name; nothing runs with the new one, and each prints the repository's name.
- **TREELESS-CODE-CLONE**, on ten kinds of clone with git 2.56.1, four of them with 2.43.0 too: the four that lack folders alone and reach `origin` are served, and the configuration, the refs and the names in `.git` are the same after.
- **The scan beside a tag named `origin/<name>`**: before, the switch failed and the base was three commits too old; both are right after, and Claude Security 0.13.1 takes the form of the base.
- **The report check**, with eight single changes to it: each fails its self-test. Five of them passed it before the review.
- **Two clean-ups of the hard-link code**, taken out one at a time: each fails the case that now holds it.

## 4. Found while the release was put together

- **The two new cases for a file system without hard links were in no list, so no self-test ran them**: `walk_new_no_hard_link` and `image_place_link_fallback`. The count the builder and the reviewer gave, 384, was right for the cases that ran. Both are in the list, and pass.
- `backlog-format.md`'s own hard rule on what a refresh keeps held the same claim as the five texts, and so did the first sentence of the page's paragraph on it. Both say it now.

## 5. Not verified

- **No live run.** No agent has followed the new texts. `docs/superpowers/to-test-on-real-project.md` holds AUDIT-PAGES, TREELESS-SUMMARY, DRAFT-REPLACED, PROFILE-BEHIND and SCAN-FORMAT-FIRST.
- **The weekly check has never run on GitHub.** The maintainer approved it on 2026-12-24. Its download step ran against a local copy only.
- **No file system without hard links, no zsh, no macOS**: the errors a link gives there were made in the test; `>|` is known to both bash and zsh.
- **The edits that answer the review**, and the two of section 4, have been seen by no second reader.
- **What is left** stands in `docs/superpowers/to-fix.md`: PUT-OFF-BLOCKER-PR, approved and not built; ASCIIDOC-ANTORA, a design being written; LINK-LABEL-TWICE and SELF-GROUND-DV-DC, accepted.
