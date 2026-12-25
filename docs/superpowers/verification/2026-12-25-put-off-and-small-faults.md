# Verification record: what a package says of a requirement put off, and small faults

**Releases:** `workflows-core` 1.174.0, `product-workflows` 3.124.1, `dev-workflows` 4.86.1, `docs-workflows` 1.68.2, `security-workflows` 0.15.11, `guideline-reviewers` 1.3.5. **What:** a package that called every requirement the team had put off in scope, found by the review of DEFERRAL-STILL-ASKED, and that entry; SETTINGS-ENV-DOCS, RUN-STATE-ENCODING and NAME-BELOW-BRANCH of `docs/superpowers/to-fix.md`; TYPED-CASE, whose rest `workflows-core` 1.173.0 mended; PRINTED-COMMAND-END and UTF8-RESTART-39, all but `specs-git.py`; and that list, sorted, with `accepted-limits.md` beside it. **Branch:** `release/put-off-and-small`, one commit. Written on 2026-12-25, after the last check.

## 1. The tree

- **V1.** On `main` at `37b6e3cfc`, without the release files and this one: 139 files, 1,066 lines added and 610 removed; one file is new, `accepted-limits.md`, and none was removed.
- **V2.** Two parts, each on a branch of its own, joined with no conflict. `main` then brought `workflows-core` 1.173.0. One conflict, in `to-fix.md`: the sorted list stands, without TYPED-CASE and LOCATE-ASKS-AGAIN, which are closed, and with what 1.173.0's author found out about PRINTED-COMMAND-END. `session-branch.py` differs from `main` in its start block alone.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all nine pass, on the tree with the release files; no warning |
| Every other step of the workflow, but those of the rows below | all pass on Python 3.11, 66 jobs with the gates and the self-tests of all changed scripts among them, `after-merge.py` (1,570 checks) and `session-branch.py` too. What `workflows-core` 1.173.0 can touch ran again after it was merged |
| The scripts whose work changed, on Python 3.9, 3.11 and 3.15 | all pass, on the batch's own branch: `key-discovery.py` 86, `backlog-lines.py` 388, `drift-compare.py` 116, `adoc-page.py`, `architecture-harvest.py`, `run-state.py` 283, `session-branch.py`, `waiting-versions.py` 540, `after-compaction.py` 451. Only texts changed after that, and `session-branch.py` by 1.173.0 |
| `specs-git.py --selftest`, by group | 12 groups pass, 1,167 checks, on the merged tree: `mode` 202, `skill` 201, `lines` 174, `locate` 128, `land` 127, `replay` 119, `undo` 74, `gate` 69, `handoff` 25, `status` 18, `tail_end` 18, `selftest` 12 |
| The mermaid gate, by its own pinned version | its self-test passes, and all 58 diagrams parse |
| Not run | the other groups of `specs-git.py`, whose scripts are `main`'s, and the self-test of `check-docs.sh`, which did not change; GitHub runs both on this pull request |

## 3. How it was checked

- **What the customer reads of a requirement put off**, by reading every place that speaks of one: the scope part, a corrected wording, the schema their agent works from, both proposals, the ledger in the bundle. A `confirmed` agrees that it comes later only where the package put it as *planned for later*, so one given to an older package is not read so.
- **When the question ends**: ten orders of events, and every pair of answers in section 4 and section 7, by a small program that follows the text's rules, before and after.
- **A path in another case**, on a file system that does ignore case: four scripts refused the repository or counted it twice, and take it now.
- **A repository that git trusts through the environment alone**, one that belongs to another user in a namespace of its own: three scripts could not read it, and read it now.
- **A file name in an old encoding**: `/implement`'s own calls stopped with exit 2, and keep the name now, in a file that stays valid UTF-8.
- **A branch name in the way**: the command as `branch-naming` §3 prints it, on 11 names, agreed each time with what git and a remote then did.
- **Python 3.9 under a locale that is not UTF-8**: the changed start of 54 scripts, in 29 codecs. On 3.11 and later nothing differs.
- **Both parts were reviewed by agents that had not built them**, in two or three rounds.
- **One step was red before it was green.** The new page on two commands at the same time read `origin`'s URL inside a command, a form that the self-test on such commands does not allow, since the URL can hold a token. The page shows an example address now, and the test stayed as it is.

## 4. Not verified

- **No live run, and no agent has read a package or a review with the new texts.** `docs/superpowers/to-test-on-real-project.md` holds the runs to make; PUT-OFF comes first.
- That a run prints a command on a line of its own is one paragraph in 21 commands, which a model follows.
- No Mac. The list of branches in the way was not run under macOS's `awk`.
