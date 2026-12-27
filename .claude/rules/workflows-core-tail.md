---
paths:
  - "plugins/workflows-core/scripts/specs_git_tail.py"
  - "plugins/workflows-core/scripts/specs_git_finish.py"
  - "plugins/workflows-core/scripts/specs_git_handoff.py"
  - "plugins/workflows-core/scripts/specs-git.py"
  - "plugins/workflows-core/skills/run-end/**"
  - "plugins/workflows-core/references/feedback-emission.md"
  - "plugins/workflows-core/references/followup-emission.md"
  - "plugins/workflows-core/references/cost-emission.md"
  - "plugins/workflows-core/references/run-flags.md"
  - "plugins/workflows-core/references/session-hygiene.md"
  - "scripts/selftests/specs_git_selftest.py"
---

# workflows-core — the end-of-run tail (TAIL-G1)

A command's last writes into the specs repository: feedback, follow-ups, the cost entry, the resume pointer. Loaded when one of the scripts that make them, the skill `run-end` that calls them, one of the references whose rules they follow, or their selftest is read. The first design is `docs/superpowers/specs/2026-12-08-tail-g1-shared-end-of-run-design.md`, which a bare § below cites; the step that put it to use is `docs/superpowers/specs/2026-12-27-run-end-design.md`; the census of the commands' stops is `docs/superpowers/specs/2026-12-09-tail-g1-census.md`; the decisions cited as PD are in `docs/superpowers/plans/2026-12-09-tail-g1-batch1-census-and-script-core.md`.

## What exists

- **The skill `run-end`** serves each request that writes a run's end, `RUN_END` in `scripts/reference-parts.py`, which gates the routing (*THE RUN'S END* in its docstring). No command's text names the skill: the `reference` loader sends the requests there. `workflows-core`'s own commands (`/feedback`, the three `/prompt*`, `/frames`, `/diagnose-session`) read the references by path and write by hand; `/feedback`, `/prompt`, `/frames` and `/diagnose-session` reach the script under `--skip-costs`, and `/frames` under `--skip-feedback`, which they request through the loader. Each command writes by hand where the script cannot start, so **a rule changed in one of the five references is changed in the script too, and the other way round**. The files beside the skill, `feedback.md` and `followups.md`, and `session-hygiene`'s part `resume-settled` are generated from the references.
- **`specs_git_finish.py`**, a run's end in two calls: `tail look`, which writes nothing, and `tail finish`, which makes each part through the tail's own calls. Its docstrings are the authority for both.
- **`specs_git_tail.py`**, the calls themselves (`maintenance`, `feedback`, `followups`, `cost`, `cost-defer`, `skip-cost`, `resume`, `cost-relocate`): each call's input is `_validate`'s docstring and the checks it names, and its writes, printed lines and JSON are the docstring of the function `_RUN` maps it to. The feedback author's fallback is `specs-git.py`'s `_git_config`, and a new cost file's `prd` is `n/a` outside tier 1 (`_put_costs`' code).
- **What nothing uses yet**: `SCRIPTED`, which is empty, `PROFILES` and `end --profile`. They are for a later batch, in which the commands' own texts would name a stop's profile; whether that is worth it is measured on real runs first (`docs/superpowers/to-fix.md`, TAIL-G1). `/workflows-core:after-merge` runs no start and no tail, so it has no row in the census and no profile.

## Invariants

**Of `look` and `finish`:**

- **The whole input is checked before the first write** (`_options`, `_checked`), the pointer put together and the session's transcript found. A cost entry is appended and never deduped, so a call refused half-way and made again would count a run twice. `tn_usage` puts each wrong part beside three right ones.
- **What a run does not say is settled is carried** (`_pointer`), with the time it has waited, from every pointer the run read, one that another session closed meanwhile too; what it did not see, a pointer written between the two calls, stays open. **All of a pointer that is read, save what the template's own lines say, is an item** (`_items`), whatever form a person or an older release gave it, since its file is closed with it; and each line is an item of its own, since one that is joined to another goes when that is settled. The one thing left out unasked is a *Next step* that the new one repeats in the same words. A new reason to leave an item out needs the run's word for it, never the script's guess.
- **A pointer is redacted line by line**: `redact_text` strips from a `://` through the last `@` before the next, across line breaks, so over the whole text it can take an item or the *Next step* with it while the *Read* line still closes the pointers read (`tn_address`). A line of the run's own that it would change is refused before anything is written.
- **The session's own transcript comes first** (`resolve_transcript`): `CLAUDE_CODE_SESSION_ID` names it. The arguments are compared only where there is no such variable or no such file.
- **A cost step that an earlier session began is never measured again**, and a run folder another session took over, or finished and removed, ends the call (`_made_before`, `_TakenOver`); one that cannot be used costs the run its folder alone.

**Of every call of the tail:**

1. **The run keeps the judgement; the script makes the writes** (§6.3, and §4's anti-goal) — `specs_git_tail.py`'s module docstring.
2. **A failed call counts as made** (§6.6) — `member()`'s and `missing()`'s docstrings.
3. **A call records only into the record its `--started` names** (`state.find`, PD5; `specs_git_tail.py`'s module docstring): a missing session id never becomes exit 2.
4. **The seam** (§6.7). Every write into `$SPECS_PATH` goes through `_write_entry`, which refuses, writing nothing, a path whose real path is not under `$SPECS_PATH`'s, one with a directory below `$SPECS_PATH` that is a link (`_linked_dir`; `$SPECS_PATH` itself may be), one whose own last component is a link (`a link, not a file`), in every mode and a dangling link too, since a write there lands in the file the link names, not the one the call meant to stage (`tl_seam_final_link`), a run with `$SPECS_PATH` unset, a report-only call, and a text UTF-8 cannot write, which `_apply` refuses before it opens anything. Every other file the module writes under `~/.claude/`, the cost checkpoint, the deferred-cost file and the note that a session was asked about its pending file, is written through `_write_local`, the run's state record through the state module, and `skip-cost`'s checkpoint by `session-cost.py --advance-only` itself, as `run-flags` §5 step 2 runs it. `_read`, the one reader of the specs repository's files, refuses the same two links, so a file read through one is never taken for the file it stands at. `_write_entry` and `_write_local` both write through `_apply`, which nothing else calls; `tl_seam_only` parses the module to hold that. `_apply`'s `create` writes a temporary file beside the target and publishes it with `os.link`, which never replaces a file standing there, so a write cut off part way leaves no file at the target; where the file system makes no hard link, or refuses one as crossing devices, it opens the target exclusively and removes it again if the write fails (`tl_seam_atomic`). A temporary file a killed process leaves, its name starting `TMP_PREFIX`, `.tmp-`, is passed over by `specs-repo-git` §2.1 step 1 (`session-branch.py`'s `transient`), so it is never staged and never among G1's paths. A `folder` input outside `realpath($SPECS_PATH)/specifications/` is a usage error (PD6), and so is one at level `epic` with no folder above it there, whose PRD directory would be `specifications/`. The tail writes only paths `specs-repo-git` §2.1 already stages.
5. **The environment check runs before any write into the specs repository** (§6.3, PD16), each reason it finds making the call report-only: the reasons and their order are `_environment`'s docstring, and `end` repeats its `Environment changed:` notice.
6. **A usage error never echoes the input** (`_got`): it names the property that failed and the value's type and length, since `main()` prints it unredacted and a field the run composed can hold a credential; `tl_no_echo` holds each call's to it. That covers an input key the call does not take and a pending file named twice, each a value the caller chose: a refused key is named by the set it was held to, never by its own text, and a repeated file by the position of its first. A value checked against a closed set is refused the same way, the set given and never the refused value.
7. **Never fatal** (§4, §8) — `member()`'s docstring.
8. **Lines are pinned to their references** (PD8): a call prints only `T`'s `env.changed` and `TAIL_T`'s templates, each pinned to the reference `TAIL_SOURCES` names — `specs_git_lines.py`'s docstring and its `TAIL_T` comment.

## Tests

The `tail` group of `scripts/selftests/specs_git_selftest.py` runs between `midrun` and `skill`, and labels its checks `tl_`; the `tail_feedback` group runs after it, and labels its checks `tf_`; the `tail_followups` group after that, labelling its checks `tu_`; the `tail_cost` group after that, labelling its checks `tc_` and running the real `session-cost.py` on fixture transcripts under a `HOME` of each case's own; and the `tail_resume` group after that, labelling its checks `tr_`. The group `tail_finish` (`look` and `finish`) runs after `tail_resume`, labelling its checks `tn_`, and `tail_end` (`end --profile`) after it and ahead of `skill`, labelling its checks `te_`; `t_` is `start`'s. Each tail group carries at least one mutant of its own (`.claude/rules/specs-git-selftest.md`, *The mutants*).
