---
paths:
  - "plugins/workflows-core/references/specs-repo-git.md"
  - "plugins/workflows-core/references/phase-handoff.md"
  - "plugins/workflows-core/references/read-only-repos.md"
  - "plugins/workflows-core/references/grounding-format.md"
  - "plugins/dev-workflows/references/code-handoff.md"
  - "plugins/workflows-core/scripts/session-branch.py"
  - "plugins/workflows-core/scripts/specs-git.py"
  - "plugins/workflows-core/scripts/specs_git_state.py"
  - "plugins/workflows-core/scripts/specs_git_lines.py"
  - "plugins/workflows-core/scripts/specs_git_tail.py"
  - "plugins/workflows-core/skills/specs-git/**"
  - "plugins/*/commands/*.md"
  - "plugins/*/references/**"
  - "plugins/*/agents/*.md"
---

# workflows-core — the end-of-run tail (TAIL-G1)

Loaded with `.claude/rules/workflows-core-git.md`, whose `paths:` it shares: every command's tail ends in the specs-repository writes and the commit those rules bind. Split out of that file to keep it under 20,000 characters. The design is `docs/superpowers/specs/2026-12-08-tail-g1-shared-end-of-run-design.md`, which the § numbers below cite; the census that fixes the profile set, one row per stop of every command, is `docs/superpowers/specs/2026-12-09-tail-g1-census.md`; the decisions cited as PD are in `docs/superpowers/plans/2026-12-09-tail-g1-batch1-census-and-script-core.md`.

## What exists

- **`plugins/workflows-core/scripts/specs_git_tail.py`**, `specs-git.py`'s third module, loaded for `tail <call>` and `end --profile`: its module docstring and tables state `member()`, `MEMBERS`, `PROFILES` (copied from the census's *The profile set*), `SCRIPTED`, `CALLS`, `BUILT` and `missing()`; the state record's `tail` field is `specs_git_state.py`'s, and `end --profile` is `specs-git.py`'s `end` docstring. A command's own actions may sit between any two members of `MEMBERS`. `SCRIPTED` stays empty until batch 2 routes callers, and a later batch states `PROFILES` in the `specs-git` skill's text (§6.2).
- **The calls built** (`maintenance`, `feedback`, `followups`, `cost`, `cost-defer`, `skip-cost`, `resume`, `cost-relocate`): each call's input, writes, printed lines and JSON are in `.claude/rules/workflows-core-tail-calls.md`, which loads with this file.

## Invariants

1. **The run keeps the judgement; the script makes the writes** (§6.3, and §4's anti-goal) — `specs_git_tail.py`'s module docstring.
2. **A failed call counts as made** (§6.6) — `member()`'s and `missing()`'s docstrings.
3. **A call records only into the record its `--started` names** (`state.find`, PD5; `specs_git_tail.py`'s module docstring): a missing session id never becomes exit 2.
4. **The seam** (§6.7). Every write into `$SPECS_PATH` goes through `_write_entry`, which refuses, writing nothing, a path whose real path is not under `$SPECS_PATH`'s, one with a directory below `$SPECS_PATH` that is a link (`_linked_dir`; `$SPECS_PATH` itself may be), one whose own last component is a link (`a link, not a file`), in every mode and a dangling link too, since a write there lands in the file the link names, not the one the call meant to stage (`tl_seam_final_link`), a run with `$SPECS_PATH` unset, a report-only call, and a text UTF-8 cannot write, which `_apply` refuses before it opens anything. Every other file the module writes under `~/.claude/`, the cost checkpoint and the deferred-cost file, is written through `_write_local`, the run's state record through the state module, and `skip-cost`'s checkpoint by `session-cost.py --advance-only` itself, as `run-flags` §5 step 2 runs it. `_read`, the one reader of the specs repository's files, refuses the same two links, so a file read through one is never taken for the file it stands at; the calls that decide a link's fall-through themselves (`resume`, `followups`, `cost`, `cost-relocate`) keep their own checks beside the seam's. `_write_entry` and `_write_local` both write through `_apply`, which nothing else calls; `tl_seam_only` parses the module to hold that. A `folder` input outside `realpath($SPECS_PATH)/specifications/` is a usage error (PD6), and so is one at level `epic` with no folder above it there, whose PRD directory would be `specifications/`. The tail writes only paths `specs-repo-git` §2.1 already stages.
5. **The environment check runs before any write into the specs repository** (§6.3, PD16), each reason it finds making the call report-only: the reasons and their order are `_environment`'s docstring, and `end` repeats its `Environment changed:` notice.
6. **A usage error never echoes the input** (`_got`): it names the property that failed and the value's type and length, since `main()` prints it unredacted and a field the run composed can hold a credential; `tl_no_echo` holds each call's to it. That covers an input key the call does not take and a pending file named twice, each a value the caller chose: a refused key is named by the set it was held to, never by its own text, and a repeated file by the position of its first. A value checked against a closed set is refused the same way, the set given and never the refused value.
7. **Never fatal** (§4, §8) — `member()`'s docstring.
8. **Lines are pinned to their references** (PD8): a call prints only `T`'s `env.changed` and `TAIL_T`'s templates, each pinned to the reference `TAIL_SOURCES` names — `specs_git_lines.py`'s docstring and its `TAIL_T` comment.

## Tests

The `tail` group of `scripts/selftests/specs_git_selftest.py` runs between `midrun` and `skill`, and labels its checks `tl_`; the `tail_feedback` group runs after it, and labels its checks `tf_`; the `tail_followups` group after that, labelling its checks `tu_`; the `tail_cost` group after that, labelling its checks `tc_` and running the real `session-cost.py` on fixture transcripts under a `HOME` of each case's own; and the `tail_resume` group after that, labelling its checks `tr_`. The group `tail_end` runs after `tail_resume` and ahead of `skill`, labelling its checks `te_` (`end --profile`); `t_` is `start`'s. Each tail group carries at least one mutant of its own (`.claude/rules/specs-git-selftest.md`, *The mutants*).
