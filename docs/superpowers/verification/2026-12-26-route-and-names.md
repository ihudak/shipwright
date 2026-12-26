# Verification record: the look on the BRD route, Ground now after a compaction, code clones, and names with accents

**Releases:** `workflows-core` 1.177.0, `product-workflows` 3.125.0, `dev-workflows` 4.87.0, `docs-workflows` 1.68.3. **What:** WAITING-BRD-ROUTE, WAITING-HAND-SCANS, WAITING-NEWER-PRD, GROUND-NOW-COMPACTED, DESIGN-NO-REPOSITORY and REPOSITORY-QUESTIONS-EARLY of `docs/superpowers/to-fix.md`; names whose accents a Mac's disk and git spell in two ways; and the lines under *Security* in three changelogs. **Branch:** `release/route-and-names`, one commit. Written on 2026-12-26, after the last check.

## 1. The tree

- **V1.** On `main` at `f9c804b66`, without the release files and this one: 59 files, 1,636 lines added and 394 removed; no file is new and none was removed.
- **V2.** Several parts, joined over the evening of 2026-12-25. Where two parts changed one passage, `/update-spec` Phase 1 and the BRD route's map in the rules, a program compared the words and none was lost. `main` brought `workflows-core` 1.175.0 to 1.176.0 meanwhile. Its 1.175.1 and 1.175.2 mend names with accents in three of the same scripts; there `main`'s text is the base, and only what it lacks was added.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all ten pass, on the tree with the release files; no warning |
| Every other step of the workflow, but those of the rows below | all pass on Python 3.11, the sample Antora site, `after-merge.py` (1,570 checks), `session-branch.py` and the self-test of `check-docs.sh` among them. They ran over the evening; each was run again after a merge or a change that touched what it reads |
| The scripts whose work changed, on Python 3.9, 3.11 and 3.15 | all pass: `waiting-versions.py` 635, `open-copies.py` 99, `frame-pictures.py` 117, `after-compaction.py` 484, `sibling-epics.py` 348, `lineage.py` 148, `bundle-scan.py` 286, `split-rows.py` 42, `run-state.py` 300, `test-reports.py`, `key-discovery.py` 87, and the backlog's 389 |
| `specs-git.py --selftest`, by group | nine groups pass, 1,300 checks: `ask` 325, `locate` 277, `lines` 223, `skill` 201, `tail_resume` 94, `undo` 74, `gate` 69, `handoff` 25, `selftest` 12 |
| The mutants of `specs-git.py` | none is stale |
| The mermaid gate, by its own pinned version | its self-test passes, and all 58 diagrams parse |
| Not run | the other groups of `specs-git.py`, whose scripts are `main`'s; GitHub runs them on this pull request |

## 3. How it was checked

- **The ordinary BRD route**, 24 runs of the four commands with everything merged before the next, in three ways of merging: no question, no line. What can really wait was played in nine states.
- **The old looks by hand** beside the new one, eight states for each of three commands: the same answer in seven; the eighth, a branch squashed beside another change and written over since, was named wrongly before.
- **Accents**, on a Linux file system that takes both spellings for one file, with a `git` that composes names as Apple's does: `waiting-versions.py` 633 checks, `open-copies.py` 96, `frame-pictures.py` 105. Two rows of the last had failed there at first, in `main`'s own version too: the stand-in for a Mac was wrong, and was corrected.
- **Faults planted on purpose** in the look: twelve, each found; and thirteen in what stands beyond `main`'s own mends of names with accents, each found.
- **Ground now**, on a made case of two slices with the real run folder, the shipped command files and the hook: named before the merge, during the first slice and between the two; silent after the end. The hook's program was broken on purpose in eight places; each break is found now, or was in a condition nobody needed, which is gone.
- **The question on clones**, by reading the text of each command that asks it. None was run.
- **Each part was reviewed by agents that had not built it**, and the whole once more. Its findings, words alone, are in.

## 4. Not verified

- **No live run.** `docs/superpowers/to-test-on-real-project.md` holds WAIT-ROUTE, WAIT-SQUASHED-NOTES, GROUND-NOW-LIST, NO-CLONE, REFRESH-LAST, REFRESH-LAST-PRODUCT and MAC-ACCENTS.
- The hook's new sentence was not tried on a real compaction.
- No Mac: what git prints there for a clone that lies in a folder with an accent, and which programs write such names, only a Mac can show. Two answers change there against `main` and are worth a look: `open-copies.py` finds a document that only a branch holds also where it is asked for in the other spelling, and `waiting-versions.py` names the paths of a switch as the gate prints them.
