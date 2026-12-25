# Verification record: a failure told in the run's own words

**Releases:** `workflows-core` 1.160.1, `dev-workflows` 4.84.5, `docs-workflows` 1.66.8. **What:** a pull request, a commit message and a committed file no longer repeat what a tool printed; `/ready` and `/document` name no folder of the machine there; a feedback entry leaves out more. **Branch:** `release/build-words`, one commit. Written on 2026-12-25, after the last check. The checks of section 2 ran on the same tree without this file.

## 1. The tree

- **V1.** On `main` at `e4fc8a7a8`, without the release files and this one: 22 files, 60 insertions, 31 deletions. `main` was merged in, with 1.160.0 of the core, and no file conflicted. Texts alone: no script changed, no file is new, none was removed.
- **V2.** The rule stands once, in `feedback-emission.md` §1.2. Its short form stands where a text is composed: `code-handoff.md` §2.7, `finish-and-handoff.md` §5, `followup-emission.md` §1 and `architecture-promotion.md` §10.
- **V3.** No line changed holds a diagram. No generated part of a reference changed: `reference-parts.py check-parts` finds all 42 fresh.

## 2. The self-tests and the gates

On Python 3.11, as GitHub runs them, by the lines of `.github/workflows/validate-catalog.yml`.

| What | Result |
|---|---|
| The eight gates | 8 of 8, no warning |
| Every other step of the workflow, but those of the rows below and of section 4 | 52 steps, all pass |
| `validate-catalog.py --selftest`, `check-id-grammar.sh --selftest` | pass |
| `specs-git.py --selftest`, the five groups that read these texts: `lines` 174, `skill` 168, `tail` 76, `tail_feedback` 86, `tail_followups` 97 | 601 checks, pass |
| The same, two groups on the handoff that `main` changed last: `ahead` 44, `hprep` 103 | 147 checks, pass |

## 3. How it was checked

- **One agent built it, another reviewed it.** The review found five Important and five Minor points. The rule became stricter by them: it lets no line of a tool's stand. Those on the texts of this release are in.
- **Each place where a text is composed was read** from the step that captures an output to the text that leaves the machine, in the commands of the five family plugins.
- **A second look for a path of the machine** in a file that is handed off: the lines of the commands, agents and references that ask for a whole path, and where the value goes. Two places were mended by it, in `/ready` and in `/document`.
- **Beside an older plugin**, by reading: each short form is whole without §1.2, so no combination allows more than the releases before.

## 4. Not verified

- **No live run, and no agent has followed the new texts.** `docs/superpowers/to-test-on-real-project.md` holds two runs, FAILURE-TOLD and READINESS-NAMES.
- **It is a rule and no filter.** Nothing checks a text before it is published: PUBLISHED-TEXT-NET in `docs/superpowers/to-fix.md`.
- The dates since when each command was exposed come from the history of the sentences (`git log -S`) and from the changelogs.
- Not run here, and left to GitHub: the self-test of the documentation gate, which reads its script and its fixtures alone, neither changed; the diagram gate; the self-test that installs packages; `after-merge.py`, `session-branch.py` and the other 31 groups of `specs-git.py`, none of whose scripts changed against `main`.
- This release is about what a tool printed, and about `_readiness.md` and `/document`'s draft. It promises nothing about paths in other files.
