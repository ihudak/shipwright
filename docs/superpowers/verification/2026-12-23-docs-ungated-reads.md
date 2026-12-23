# The small docs-workflows batch, the ungated reads — verification record

**Design:** `docs/superpowers/specs/2026-12-15-docs-ungated-reads-design.md`, approved by the maintainer 2026-12-23, narrowed the same day by its revision 5 to L1 to L7, since other sessions had shipped the rest. **Plan:** `docs/superpowers/plans/2026-12-23-docs-ungated-reads.md`, revision 3. **Release:** `docs-workflows` 1.56.9, `workflows-core` 1.124.1, `dev-workflows` 4.73.15.

**Measured at `a820319cf`**, the branch's head, against its merge base with `origin/main`, `9a0da2ddc`, on 2026-12-23, after the whole-branch review's fix wave and the check of that wave. Every value below was taken on that tree for this record, save where a line names another commit or a review. The workspace `.superpowers/sdd/2026-12-15-docs-ungated-reads/` is git-ignored; its files are cited by name.

## 1. The tree

- **V1.** `feat/docs-ungated-reads` at `a820319cf`, clean; `git rev-list --count HEAD..origin/main` prints 0 as of a fetch at 11:50 CET.
- **V2.** 34 commits over the base, 5 of them merges: one of `main` before the build, one after it (`9a0da2ddc`, PR #288), and three of the batch's own fix-round branches. 61 files changed, 1,269 insertions and 313 deletions; 2 files added, none deleted. This record is one more.
- **V3. No code.** `git diff --name-only 9a0da2ddc HEAD -- scripts .github 'plugins/*/scripts' 'plugins/*/hooks'` prints nothing.
- **V4. The other tracks' files.** `phase-handoff.md` has two changed lines: §4.4's sentence on the two no-PRD stops, a truth edit, and one clause in §5 rule 2, approved by name as Q1. `specs-repo-git.md`, the session-hygiene, feedback, follow-up and cost references have none, and no *Ending early* paragraph changed. Two lines of `/release-notes` on `/rename` were re-worded, in its *Context hygiene* text: the lane is Phase 0's `run_phase`.
- **V5. The versions.** Each of the three is one patch above `main`'s (1.56.7, 1.122.0, 4.73.13) in `plugin.json`, the catalog and its CHANGELOG's first section, dated 2026-12-23. `product-workflows` stays at 3.101.1.
- **V6. Sizes.** `CLAUDE.md` 34,622 characters; the largest rules file 19,272.

## 2. The traces

`tools/vr.sh` in the workspace, on throwaway repositories, with git 2.56.1 and Python 3.15.2:

| | State | Result |
|---|---|---|
| L6 | A specs repository whose `.git` cannot be written | `start` gives `gate: read-only`, `default_ref: null`; `backlog-run.md` §8's chain gives `origin/main`, which resolves |
| L6 | §5 step 3's placement test, cut from the file | exit 0 at the repository's top; 1 inside `specifications/`; 1 in a folder holding none |
| L7 | A PRD committed on its own branch, the file deleted | HEAD holds it, and row 1's `restore` brings it back |
| L7 | HEAD on `main`, the PRD on its unmerged branch | the branch alone holds it: row 3 |
| L7 | A PRD merged, then reverted | row 5's read prints the reverting commit |
| L4 | `attachments/design.md` landed, `specification.md` uncommitted | nothing counted: `pm` |
| L4 | An Epic's `specification.md` landed | counted: `dev` |
| L6, L7 | A partial clone whose `origin` answers 401, a token in its URL | a bare `git show` prints the token; as the text writes the read, nothing; `rev-parse` still finds the file |
| L1 | A docs profile: untracked and identical, the same with CRLF, untracked with none on `origin`, tracked and changed, a symbolic link, ignored | step 1's old exits 1, 1, 0, 1, 1, 1; its new ones 0, 0, 1, 1, 1, 0; after the first two, `add` and the pull exit 0 on a clean tree |

**L2, L3 and L5 were traced by their reviewers, not again for this record**: L2 on `lineage.py` over more than twenty states (`review-t5.md`, `review-t5-r1.md`), L3 against every row of the resolution table (`task-6-report.md`, `review-t1-t6.md`), L5 on both commands' scans (`review-t4.md`). So were L7's 29 states (`review-t3-r1.md`) and L6's 19 mounts and ten clones (`review-t2.md`, `review-t2-r1.md`).

## 3. The counts

Fixed strings, over `plugins/`, `.claude/rules/`, `docs/maintainers/`, `CLAUDE.md` and `README.md`, the CHANGELOGs aside, at the base and at the head:

| String | Base | Head |
|---|---|---|
| `changed on this checkout` | 2 | 0 |
| `read from this checkout or the PRD's branch` | 0 | 4 |
| `the two documentation commands gate none` | 1 | 0 |
| `each read off a folder this run resolved or listed;` | 3 | 0 |
| `may be what stopped the pull` | 6 | 4 |
| `DOCS_AUDIT_SPECS_UNREADABLE` | 0 | 4 |

## 4. The gates

- **The per-task gates**, all eight, pass at `a820319cf`.
- **The CI list.** Every `run:` step of `.github/workflows/validate-catalog.yml` at `79b36579a`: 45 found, 44 run, 0 failed, in 869 s. The commit above it changes three markdown files and has the eight gates. The docs gate's own self-test was left out by `CLAUDE.md`'s rule for a branch that changes nothing under `scripts/` or `.github/`; GitHub runs it on the pull request.
- **How they ran.** The gates and the list ran side by side, by `tools/gates.sh` and `tools/ci.py`. `check-docs.sh` ran as its own parts, and the specs-git self-test by group. Each split was held to the whole first: `check-docs.sh` gave the same lines and exit on a clean tree, on trees with planted defects and on one with nothing for check 21 to examine; the 32 groups count 3,041 checks, as the whole run did at `e249a9d78`.

## 5. The reviews

- The plan: a Fable review (12 Important, all taken) and an Opus re-check (4 Important, all taken).
- Each build task: an independent Opus review and, where it found anything but wording, a re-review. In all, 10 Important findings, every one fixed or, for one, logged (`lineage.py` in a clone that cannot fetch a text: LINEAGE-UNREADABLE).
- The whole branch: a Fable review, *Ready with fixes*, 7 Minor and 7 Nits, all fixed; then a check of that wave by a reviewer new to the branch: *Ship*, its two lines taken.

## 6. Not verified

- **No command was run live.** The live checks are in `docs/superpowers/to-test-on-real-project.md`, *The small docs-workflows batch, the ungated reads*.
- The mounts were a `.git` made unwritable, never a real read-only mount. No trace had a pull request open.
- Twelve entries went to `docs/superpowers/to-fix.md`, two of them SECURITY: a failed git read outside these commands can still print `origin`'s credential.

## 7. After this record was written

`main` moved twice while the pull request's checks ran, and took this release's numbers: PR #289 (`b4e5005d5`: `workflows-core` 1.123.0, `product-workflows` 3.102.0), then PR #291 (`30c32d429`: `workflows-core` 1.124.0, `docs-workflows` 1.56.8, `dev-workflows` 4.73.14 and three more). The branch merged both. **The release is `docs-workflows` 1.56.9, `workflows-core` 1.124.1 and `dev-workflows` 4.73.15**; sections 1 to 6 were measured when it was 1.56.8, 1.122.1 and 4.73.14, and the name of the release at this record's head and in the registers was changed with it. The release files alone conflicted: the catalog, the plugins' `plugin.json` and CHANGELOGs, and the coupling file, whose oldest bullet (1.114.6) went at the first merge to keep it under 20,000 characters. Each CHANGELOG was rebuilt as this release's section above `main`'s file, byte for byte. No command or reference of this batch was changed by either pull request, save `specs-repo-git.md` outside §3.2, which `backlog-run.md` §8 restates. The eight gates and the self-tests of `backlog-lines.py`, `lineage.py` and `key-discovery.py` pass on the merged tree.
