# Verification record: a pull request that should not be merged yet opens as a draft

**Release:** `docs-workflows` 1.65.0. **Entry closed in `docs/superpowers/to-fix.md`:** PUT-OFF-BLOCKER-PR, which the maintainer approved on 2026-12-24 at 21:20. **Branch:** `feat/document-draft-pr`. Written on 2026-12-24. Section 1 is the tree at `76b19ff9f`, before the release files; the checks of section 2 ran with the release files in.

## 1. The tree, at `76b19ff9f`

- **V1.** On `main` at `df5d94fba` (#322): the change, two commits of fixes to it, and the merge of `main`; 18 files, 92 insertions, 56 deletions. No file is new, removed or renamed, and no script changed.
- **V2.** `workflows-core`, `product-workflows`, `dev-workflows` and `security-workflows` are as on `main`. The merge had no conflict.
- **V3.** No `choices:` array changed, and no question is new.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The eight gates | 8 of 8; `check-docs.sh` by its 27 parts, side by side |
| `backlog-lines.py --selftest`, which reads a section of the changed reference | 386 cases |
| `origin_url_selftest.py` | passes: 28 commands, 4 programs, 560 URLs |
| `run-shipped.py --check`, `mutants.py --check`, `check-inline-python.py` | 39 self-tests read; 825 mutants, 0 stale; 146 programs, 45 scripts |
| The diagram gate, on a copy of the tree | 57 blocks |
| The added lines, searched for names, addresses and home folders | none |

The complete CI list and the macOS run follow on the pull request.

## 3. How it was checked

- **Built by one agent, reviewed by another**: no Critical finding, 4 Important, 8 Minor, 2 Nits. All are in but one Nit, which asked for no change. The Important ones: a report that said *a draft* where there was none; a pull request already open on a host the run cannot reach; a comment in the person's name that the question did not mention; and a fork's pull request that could be taken for the repository's own.
- **The `gh` commands, with a stand-in for `gh`**: a title with an apostrophe and a finding with a backtick and `$(…)` arrive whole, the DO NOT MERGE line first; and so in a repository without drafts, and with a `gh` that has no `--undo`.
- **The look for an open pull request, with a stand-in that lists 30 unless told otherwise**, on seven lists: none; one of ours; 30 and 99 of forks with one of ours; 99 of forks; 100 of forks, with and without one of ours. The first call missed ours behind 30. The new one finds it, takes 99 of forks for none, and takes 100 for a look not made.
- **The GitLab push, against `forge.py`'s own stand-in server**: a new request, one a person had marked ready, a push with nothing new, a server without push options, a request closed earlier, and a later clean run.

## 4. Not verified

- **No real GitHub and no real GitLab**, nor the wording of their refusals. The address the run gives where it could not look was not opened.
- **No live run.** No agent has followed the new texts. `docs/superpowers/to-test-on-real-project.md` holds DRAFT-PR-GITHUB, DRAFT-PR-AGAIN, DRAFT-PR-NO-GH, DRAFT-MR-GITLAB and DRAFT-NONE.
- **The edits that answer the review** have been seen by no second reader; the longest are the reviewer's own words.
- **What is left**: the same look for an open pull request in `dev-workflows` and `workflows-core`, which another session is mending; and a later run on a branch whose first run ended in *Skip*, which does not know what was left blocking. The first run says so.
