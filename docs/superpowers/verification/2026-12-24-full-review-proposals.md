# Verification record: the full review, effort proposals, and departures in `/epics` and `/implement`

**Releases:** `product-workflows` 3.113.0, `workflows-core` 1.149.0, `dev-workflows` 4.81.0. **Findings:** P10-1 to P10-29 and CE2-1 of `docs/superpowers/reviews/2026-12-24-full-review-wave1.md`; DEPARTURE-UNASKED and PROPOSAL-INCONCLUSIVE of `docs/superpowers/to-fix.md`. **Design and plan:** `docs/superpowers/specs/2026-12-24-proposal-totals-design.md`, `docs/superpowers/plans/2026-12-24-proposal-totals-batch1-2.md`. **Branch:** `feat/proposal-coverage`. Written on 2026-12-24. Section 1 is the tree at `f40024632`, before the release files; the checks of section 2 ran with the release files in.

## 1. The tree, at `f40024632`

- **V1.** On `main` at `ee7e4d0c7`: 67 commits, 12 of them merges; 43 files, 7,054 insertions, 896 deletions.
- **V2.** Two new files, the design and the plan. No command, agent, reference, hook, skill, script or page of a plugin was added, removed or renamed.
- **V3.** The one script changed is `proposal-record.py`: two commands more, `figures` and `coverage`, a `stamp` that writes whole or not at all, and a `check` that knows a draft; 135 cases, 70 before.
- **V4.** The copies of `git-read.py` (5), `bounded.py` (5), `tree-snapshot.py` (4) and `run-folder.py` (4) are equal byte for byte, by their object ids.
- **V5.** Of the 392 findings of the first wave, 358 were fixed before this release and 387 are with it: `grep -cE '^- \*\*[A-Z][0-9]+-[0-9]+\*\* .*\*Fixed: [^*]*\*$'` over the record. One is fixed in part (P6-4), two are in `to-fix.md` (P3-6, P7-10), and two are left as their lines say (P6-8, S1-11).
- **V6.** `phase-handoff.md` changed in §3.7, §4.0 (three rows), §4.3 (one class loses two members) and §5 rule 2; `specs-repo-git.md` in §2.1 step 1. No line this branch adds reads `origin`'s address: `git diff ee7e4d0c7 HEAD | grep '^+' | grep -c 'get-url\|remote\.origin'` prints 0.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The eight gates | 8 of 8, and again with this record in the tree; `check-docs.sh` by its 27 parts, side by side |
| `proposal-record.py --selftest`, plain and with names that differ only in case refused, as on macOS | 135 of 135, both |
| `specs-git.py --selftest`, the group `skill`, which holds the words of §3.7 | 168 checks, pass |
| `run-shipped.py --check`, `mutants.py --check`, `check-inline-python.py`, `origin_url_selftest.py` | 38 self-tests read; 773 mutants, 0 stale; 146 programs and 44 scripts; 28 commands on 560 URLs |
| The lines added since `main`, searched for names, addresses and home paths | four paths in the plan, taken out; nothing else |
| The diagram gate, on a copy of the tree | 57 blocks parse |

The complete CI list, the self-tests no change touched among them, and the macOS run follow on the pull request.

## 3. How it was checked

- **The findings.** A second reader had checked each before its fix was built. The maintainer approved the design with its three questions, and answered questions 32 to 34, on 2026-12-24 at 11:07; the four further questions on the same day at 18:39, and `/prd-proposal`'s second entry in `phase-handoff.md` §3.7 at 19:55.
- **The fixes.** The design was reviewed twice, the plan once. Eight parts, each built by one agent and reviewed by another in one to three rounds: no Critical finding, 23 Important, 70 Minor, 31 Nits. The departures: 11 Minor, 4 Nits. All are in, or left by the reviewer's own word.
- **The sums.** A second adder, without a line of the script's: 1,161 random proposals and 1,164 random programmes of one to six slices, with 1,965 deductions, no difference in any total. 9,070 times one to three figures were changed: the script named what the second program's own rules name. What it cannot see is in its docstring: changes that cancel out, one ruling taken off twice, a ruling forgotten. The reviewer agent holds the last two.
- **The counts.** Two second counters, written from the text alone: the builder's over 433 random programmes with 3,464 requirements, the reviewer's over 47 programmes of its own. Both agree with the script, whose counting has not changed since.
- **Changes to the rules, one at a time:** 24 of the builder's in the counting, all caught; 12 of the reviewer's, one lives, a heading that no proposal has.
- **Older proposals:** one in the form of each of three periods (3.3.3, 3.27 and October's), followed through two runs, October's through one. The hours of October's do not move by the rules alone.
- **A shared specs repository:** `proposal-record.py` of 3.112.0 on a new programme proposal: out of date, `removed` naming each slice's `coverage-ledger.md`.
- **What waits on a branch, which version the customer has, the offer to stop:** walked with the shipped scripts in scratch repositories, two pull requests that add one profile merged in both orders among them. A branch deleted without a merge, one that holds a newer version, one merged by a squash and one replaced since were walked too. Row D, an open pull request, needs a host and was not reached; the look for the next slice in `/prd-proposal` was followed by the text, its commands being those of `/brd-proposal`.
- **The join** of five branches, #314 among them, and of `main` with batches K5 and K8: read from start to end where two had changed one text. One conflict in `/brd-proposal` Phase 7, one in `ard-resolution.md`, one on the page of `/implement`, one in the map of `product-workflows`; two sentences of one side that the other, or its own last round, had made false. The joined text was then read by the two last readers.
- **The last read**, by two readers. One walked a story of twelve steps over three slices with the shipped script, from the first slice to `--redo`: no Critical finding, 4 Important, 7 Minor, 4 Nits. The four stood at its edges: a stale slice included as it stands, a run cut off after the document was written, proposals of an older release. The other read everything else: 3 Minor, 8 Nits. All are in but one, PROPOSAL-REJECTED-DEFECT in `docs/superpowers/to-fix.md`. Both then read the result and say publish; the five Minor points one of them still had are in.
- **Which version the customer has**, with real files and both scripts, after the last read: a version written and never merged, a second one, a run cut off on top of either, a tree without git; each answer to its end.
- **The look for a newer version, by `ask-origin`** of batch K8 in place of a fetch and an `ls-remote` of its own: a branch the clone had never heard of, a clone of one branch, `origin` away, a branch deleted there with this clone's copy level with it and one commit ahead, one merged by a squash, no `origin`. A copy that holds a commit `origin` never had counts as waiting; so does a deleted branch while `origin` is away, and the run says that it could not ask.
- **A draft beside the older release:** `proposal-record.py` of 3.112.2 reads a document with `draft: true` as current, in the checkout, merged, and beside a merged one; this one never does.
- **October's proposal** carries its tier at the top, though no release asked for it, and one table the script cannot read.

## 4. What the reviews of the fixes found that the review had not

- A requirement could be called priced though its slice's proposal left it out, and one named as left out while its hours were in the total.
- A correction the person made could be lost, or added twice, on a later revision.
- An older proposal would have been cut into new packages for the same work, and the customer told that eight had been withdrawn.
- The programme's short document left out the total's range.
- `/epics` recorded a departure before anybody was asked, so a run cut off there left it standing as chosen.

## 5. Not verified

- **No live run.** No agent has followed the new texts, and no customer has read a new proposal. `docs/superpowers/to-test-on-real-project.md` holds twelve items: PROPOSAL-HOURS, PROPOSAL-SENT, PROPOSAL-DRAFT, PROPOSAL-CURRENT, PROPOSAL-WAITS, PROPOSAL-TOTAL, PROPOSAL-COVERAGE, PROPOSAL-READER, PROPOSAL-OLD, PROPOSAL-SHARE, EPICS-DEPARTS and IMPLEMENT-DEPARTS.
- **The command that deletes an Epic taken back** (`rm`, then `rmdir`, in `/epics` Phase 6.1) was read for what it can delete at worst, one file and one empty folder, and has never been run. EPICS-DEPARTS is its first run.
- **The edits of the last round** (five Minor points on a draft, and the change to `ask-origin`) were walked in scratch by their builder, and then read and run again by the last reader, who says publish. The six wording edits that read asked for were made after it and read by nobody but their author.
- **No host, no macOS, no zsh, no git-lfs, no partial clone, no read-only mount.**
- **Known limits.** Work that no slice's proposal names is not found as shared. A departure chosen in `/implement` stands in no document (IMPLEMENT-DEPARTURE-NOT-ON-FILE in `docs/superpowers/to-fix.md`).
