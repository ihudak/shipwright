# Verification record: a customer's wish turned down later, and what went out with it

**Releases:** `product-workflows` 3.123.0, `workflows-core` 1.169.0, `dev-workflows` 4.85.3, `docs-workflows` 1.68.1, `security-workflows` 0.15.10. **What:** WISH-TAKEN-IN and IDEA-COPY-PATHS; REJECTION-STILL-ASKED, INTERVIEW-LEFT-QUESTIONS and a part of HOME-PATH-UNSEEN; PRD-GROUND-SETTLES-NOTHING, SLUG-UNSEEN-MARK, LINK-LOG-ABSOLUTE-TARGET, FRAMES-ANSWER-UNREAD and FRAME-INDEX-OLD-ROWS, all of `docs/superpowers/to-fix.md`; and the places beside the handoff that took a folder's name and its branch's for one word. **Branch:** `release/customer-round`, one commit. Written on 2026-12-25, after the last check.

## 1. The tree

- **V1.** On `main` at `f370e14bb`, without the release files and this one: 79 files, 922 lines added and 477 removed. No file is new and none was removed.
- **V2.** Scripts of a plugin that changed: `bundle-scan.py` and `proposal-record.py` in `product-workflows`, `frame-pictures.py` and the self-test of `weakness-classes.py`, and `open-copies.py`, in `workflows-core`.
- **V3.** Four parts, two of them on one branch. They joined with no conflict. Where two of them changed one section, they changed other sentences of it: Phase 4 of `/idea`, which was read whole, and Phase 0 of `/brd-package`, `/brd-reconcile` and `/create-prd`, where the changed sentences were read beside each other. Main brought `workflows-core` 1.167.0 and 1.168.0, with one conflict, in `/frames`: the new form of its call and this release's clause on what reads the index both stand.

## 2. The self-tests and the gates

On Python 3.11.17, as GitHub's run has it, by the workflow file's own lines, `.github/workflows/validate-catalog.yml`.

| What | Result |
|---|---|
| The gates | all nine pass, on the tree with the release files; one warning, that `CLAUDE.md` holds 36,049 characters, as on `main` |
| Every other step of the workflow, but those of the rows below | all pass, 64 jobs with the gates among them, the sample Antora site too; on the tree before the release files |
| `bundle-scan.py`, `proposal-record.py`, `weakness-classes.py` and `frame-pictures.py`, on Python 3.9, 3.11 and 3.15 | all pass: 237, 135, 65 and 89 cases; and `open-copies.py`, 79, on the same three. Some ran on an earlier state of the branch; no file they read has changed since |
| `specs-git.py --selftest`, by group | 17 groups pass, 1,960 checks: `end` 320, `skill` 201, `bcheck` 174, `lines` 174, `rom_stop` 160, `hpr` 141, `hact` 129, `hprep` 128, `locate` 120, `replay` 119, `rom` 77, `gate` 69, `tail_resume` 55, `rom_repair` 38, `handoff` 25, `tail_end` 18, `selftest` 12 |
| The mermaid gate, by its own pinned version | its self-test passes, and all 58 diagrams parse |
| Not run | the other groups of `specs-git.py`, and the self-tests of `check-docs.sh`, `after-merge.py` and `session-branch.py`: no script of theirs differs from `main`, where GitHub runs them, as it does on this pull request |

## 3. How it was checked

- **The orders in which a customer and a team can decide**, by small programs that follow the text's rules: nine for a rejected requirement, before and after the change, with a late "leave it out" as the customer's newest word; nine for a requirement turned down after it was taken in.
- **The package's scan** found the folder of a clone in five forms where it had found none. Nine rules of the new search were broken once each, and a case went red each time.
- **`--turn-down`**: its spellings in twelve orders, its stops over twelve records. The command without the flag was compared word by word with the one before.
- **The rule for a folder's name** was run out of the text, and the self-test of `weakness-classes.py` runs it so and holds its list of signs to its own.
- **`open-copies.py`**, with the change taken out, fails its new cases on a folder named in letters outside ASCII.
- **The calls of the `specs-git` skill** were changed by a script: 229 in 38 files. The old form, put back by a second program, gives each file as it was, but for one call that had wrapped over a line end. None is left, none stands in a code fence, and each names its entry point. `/design` and `/brd-reconcile` were read at every such call, and each sentence still says which entry point runs, and on what.
- **What the calls bring into a run**, counted from the texts for a plain run, in characters, before `workflows-core` 1.168.0, with it alone, and now: `/design` 679,000, 223,000, 191,000; `/specify` 685,000, 382,000, 163,000; `/implement` 501,000, 174,000, 156,000.
- **`/brd-intake`'s test of a link target**, out of the text: 29 targets, a quote, a `$(…)` and a backquote among them. Nothing ran.
- **Each part was reviewed by an agent that had not built it.** What it asked for is in, and the same reviewer read that too and approved each part. On the two parts about the customer's review it still asked for a few sentences, all Minor. They went in afterwards in the reviewer's words, with three small additions of the builder's, and no reviewer has read them again.

## 4. Not verified

- **No live run, and no agent has followed the new texts.** `docs/superpowers/to-test-on-real-project.md` holds the runs to make; TURN-DOWN-LATER, REJECTION-SETTLED and INTERVIEW-CUT-OFF come first.
- What an answer does in `/brd-reconcile`, `/brd-interview` and `/idea` is a rule a model follows.
- **No whole command has run with the new calls.** The form was run on the skill alone, with `workflows-core` 1.168.0.
- No macOS, no Windows, no zsh.
