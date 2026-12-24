# Verification record: the small known defects of the BRD route

**Releases:** `product-workflows` 3.114.0, `workflows-core` 1.150.0. **Defects:** nine entries of `docs/superpowers/to-fix.md` — HARVEST-READERS, QUOTED-DEVIATION, REGISTRY-EDGES, INTAKE-EDGES, IDEA-PICTURES, DRAFT-BESIDE-BRANCH, STOP-NAMES-KEY, DELIVERY-DROP-KEEPS-MARK, QUOTED-SECTION-SIGN — and eight of DEMO-REVIEW-LEADS' ten leads: five were true and are fixed, two were none, one stands as PREREQ-SCAN-LATE. **Branch:** `fix/product-small`. Written on 2026-12-24. Section 1 is the tree at `2af0d3f33`, the join with `main`, before the release files; the checks of section 2 ran with them and this record in.

## 1. The tree, at `2af0d3f33`

- **V1.** On `main` at `57aa3c3f6`: 18 commits, one of them the merge; 44 files, 340 insertions, 150 deletions. No file was added, removed or renamed.
- **V2.** Three scripts changed, `architecture-harvest.py`, `question-registry.py` and `split-rows.py`; and `lineage-kinds.json`, a table `lineage.py` reads, with one test there.
- **V3.** `phase-handoff.md` is as on `main`. `specs-repo-git.md` changed in one sentence of §3.5, the list of who asks `branch-merged`, which `/create-prd` joins. No line this branch adds reads `origin`'s address: `git diff 57aa3c3f6 HEAD | grep '^+' | grep -c 'get-url\|remote\.origin'` prints 0.
- **V4.** The copies of `git-read.py` (5), `bounded.py` (5), `tree-snapshot.py` (4) and `run-folder.py` (4) are equal byte for byte, by their object ids.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The eight gates | 8 of 8; `check-docs.sh` by its 27 parts, side by side |
| `architecture-harvest.py`, `question-registry.py`, `split-rows.py` and `lineage.py`, each `--selftest`, plain and with names that differ only in case refused, as on macOS | pass, all eight |
| `promotion-signals.py --selftest`, which loads the harvest | pass |
| `specs-git.py --selftest`, the groups `skill` and `lines`, which hold the words of `addressing.md` | pass |
| `run-shipped.py --check`, `mutants.py --check`, `check-inline-python.py`, `origin_url_selftest.py` | 39 self-tests read; 825 mutants, 0 stale; 146 programs and 45 scripts; 28 commands on 560 URLs |
| The lines added since `main`, searched for names, addresses and home paths | nothing |
| The diagram gate, on a copy of the tree | 57 blocks parse |

The complete CI list, the self-tests no change touched among them, and the macOS run follow on the pull request.

## 3. How it was checked

- **Built by one agent and reviewed by another, in two rounds.** The first: 2 Important, 7 Minor, 3 Nits. The second, over the fixes and the question on a section sign: 6 Minor, 3 Nits, and *approve with these edits*. All are in; the last, a `§` in a file's own name, is EVIDENCE-PATH-SIGN in `to-fix.md`.
- **A note on a repeated requirement**, with the old and the new script on one tree: before the review the new script made the slice's grounding read as out of date, and the run recommended grounding it again. With the lineage table of this release: nothing stale after a first note, a second one and a lost one.
- **A requirement the team gave up**, traced on a scratch parent and slice by both routes: rejected in a new walk of the parent, and rejected in the slice's own walk after a review taken in with `--sent`.
- **A finished PRD beside a draft**: the git reads in a scratch repository with a teammate's clone, a squash-merged branch and one deleted on `origin` among them; and what the message tells a person to do, which failed at its first step before the review.
- **A quoted departure**: 17 forms by hand, and 8,000 fences in 0.3 s. **The section sign**: the scanner's two passes on one bundle, once with `§` and once with `Sec.`, with the same result.
- **Changes to the rules, one at a time:** 19, all caught by a self-test; three lived until the review and have their own case since.
- **The join with `main`**, which brought the rebuilt effort proposals: two conflicts, one in `addressing.md` and one in `to-fix.md`. Every text both sides changed was read, and the four commands `main` brought new text for were held against this branch's two rules. Four sentences had become false or stood against each other, and are fixed in the merge: the names of the key a printed `@<path>` takes the place of; the same rule against the sentence on a folder outside the specs repository, which is about the key; `/specify`'s *never a typed `@<path>`*; and ARD-FRESH-BESIDE-BRANCH, which left out the two proposal commands.

## 4. What the reviews found that the entries had not

- A decision could leave its mark standing by a second route, through the slice's own ledger.
- A note renewed alone would have sent people to a paid grounding run that changes nothing.
- The advice beside another branch's PRD could not be carried out: git refuses the merge while the draft is there.

## 5. Not verified

- **No live run.** No agent has followed the new texts. `docs/superpowers/to-test-on-real-project.md` holds nine items: SECTION-SIGN, DRAFT-MATE, DRAFT-OVER-WHOLE, UNQUOTED, SEEDS-ASK, PATH-STOP, REINTAKE-DROP, SENT-THEN-REJECT and NOTE-NO-STALE.
- **No host, no macOS, no zsh.** Of `specs-git.py`'s self-test two groups ran, not the whole.
- **The edits of the review's second round, and the four of the join**, were read by nobody but their author.
- **Known limits.** Which `§` is the customer's is told by where it stands, and where the line does not show it the run stops: the person who answers the question is the guard. `/create-ard`, `/specify` and the two proposal commands do not look for a finished document on a branch of another name (ARD-FRESH-BESIDE-BRANCH). An evidence path with a `§` in it stops the package for good (EVIDENCE-PATH-SIGN).
