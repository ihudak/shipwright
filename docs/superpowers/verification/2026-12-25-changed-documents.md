# Verification record: changed documents, and a customer's wish

**Releases:** `workflows-core` 1.162.0, `product-workflows` 3.120.0, `dev-workflows` 4.85.0, `docs-workflows` 1.67.0. **What:** the check of changed documents, its answers and what it did not see; a requirement the customer added and the team turns down (WISH-DECLINE); no folder of the machine in `idea.md`, `prd.md` and `ard.md`; and the two sentences of `phase-handoff.md` on the pictures `/frames` hands off. **Branch:** `release/changed-documents`, one commit. Written on 2026-12-25, after the last check. The checks of section 2 ran on the same tree without this file.

## 1. The tree

- **V1.** On `main` at `92a2d3236`, without the release files and this one: 58 files, 2,534 insertions, 481 deletions. No file is new and none was removed.
- **V2.** Scripts of a plugin that changed: `lineage.py` with its table `lineage-kinds.json`, and `sibling-epics.py`, in `workflows-core`; the header of `bundle-scan.py` in `product-workflows`.
- **V3.** Two parts, each built on a branch of its own, and `main` in both at `416a25de8`. They joined `main` at `92a2d3236` with no conflict. Four sections changed on both sides, each in other lines. In `phase-handoff.md` §4.0 the row on the session files is from one part, the row on a frame set from the other.

## 2. The self-tests and the gates

On Python 3.11.17, as GitHub's run has it, by the workflow file's own lines, `.github/workflows/validate-catalog.yml`, three at a time.

| What | Result |
|---|---|
| The eight gates | 8 of 8, no warning |
| Every other step of the workflow, but those of the rows below | 48 steps, all pass |
| `check-docs.sh --selftest`, whole | 484 cases, pass |
| The diagram gate and its self-test, on a copy of the tree | 58 blocks in 1,613 files parse |
| `lineage.py --selftest` and `sibling-epics.py --selftest`, also with names that differ only in case refused, as on macOS | 148 tests and 334 checks, pass, both ways |
| `after-merge.py --selftest`, whole | 1,570 checks in 42 groups, pass. It ran on the joined tree before the last commit of the first part, the release files and this one, none of which it loads or reads |
| `session-branch.py --selftest`, whole | pass, on the same tree as `after-merge.py` |
| `specs-git.py --selftest`, by group | the 13 groups that read a text or a script that changes, 2,026 checks, pass: `skill` 168, `lines` 174, `links` 108, `hprep` 103, `replay` 119, `rom` 77, `hact` 128, `hpr` 141, `bcheck` 174, `end` 320, `ask` 68, `locate` 120, `inert` 326. The last three, `skill` and `links` ran on the last tree, the others on the one `after-merge.py` ran on |
| `mutants.py --check` | 1,072 mutants, 0 stale |

## 3. How it was checked

- **Every pair of commands on one piece of work**, with the real script on scratch repositories, the released version beside the new one: 288 ordered pairs, on a PRD of the idea route, a BRD slice and an Epic. The second command repeated what the first had been answered on in 119 pairs before, and in 28 then; `document-lineage.md` §6 step 1 gives the reason for those. This count and the builder's sequences were made on `48703efa7`; the last commit of that part, `fd9fa33fe`, after which an answer covers only what its command looked at, was measured by the documents each command walks beside those its answer is taken for: the same for all but two, which ask once more or are said in the reference.
- **Random sequences** of commands, changes, late documents and waiting pull requests: 240 by the builder and 282 by the reviewer, each with a judge for a question that comes twice and for a change nobody was told of. The reviewer met one case of the second kind: an answer to `/conformance <PRD>` taken for a design that run had not looked at. It is fixed, with a row of its own.
- **Records between versions**: an answer written by the released script is read by the new one with no new question on the tested route, and the other way round without an error.
- **Each new rule was broken once**, and the self-test caught it.
- **The next package's lines** on a request turned down: eleven courses over three reviews, by a program that follows the text's rules, and the package's own checks of words, citations and numbers over each.
- **`/idea`'s question about a copy**: its programs, taken out of the text, on seven cases, on Python 3.11 and 3.15.
- **Each part was reviewed by an agent that had not built it**, in three and in four rounds.

## 4. Not verified

- **No live run, and no agent has followed the new texts.** `docs/superpowers/to-test-on-real-project.md` holds eight items; LATE-ARD, WISH-TURNED-DOWN and IDEA-SAME-NAME come first.
- **Two limits of the check of changed documents** are stated in `document-lineage.md` §6 and not built for: a document put back byte for byte to a copy once accepted, and one that joined the chain, or landed beside it, after the answer.
- **The other 27 of the 40 groups of `specs-git.py --selftest`** were not run here: `status`, `branch_merged`, `settle`, `login`, `branch_key`, `push_scope`, `owner_repo`, `handoff`, `mode`, `state`, `gate`, `land`, `start`, `midrun`, `rom_stop`, `rom_repair`, `ahead`, `tail`, `tail_feedback`, `tail_followups`, `tail_cost`, `tail_resume`, `tail_end`, `undo`, `leak`, `leak_table`, `selftest`. No script of the specs repository's git changes against `main`, nor a text these groups read. GitHub runs them.
- No macOS. Python 3.9 ran for the two scripts of the first part alone.
