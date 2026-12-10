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

Loaded with `.claude/rules/workflows-core-git.md`, whose `paths:` it shares: every command's tail ends in the specs-repository writes and the commit those rules bind. Split out of that file to keep it under 20,000 characters; repo-wide rules are in `CLAUDE.md`. The design is `docs/superpowers/specs/2026-12-08-tail-g1-shared-end-of-run-design.md`, which the § numbers below cite; the census that fixes the profile set, one row per stop of every command, is `docs/superpowers/specs/2026-12-09-tail-g1-census.md`; the decisions cited as PD are in `docs/superpowers/plans/2026-12-09-tail-g1-batch1-census-and-script-core.md`.

## What exists

- **`plugins/workflows-core/scripts/specs_git_tail.py`**, the third module of `specs-git.py`, loaded only for `specs-git.py --specs "<value>" tail <call> --command /<name> [--started <stamp>] [--input <file> | --input -]`, whose input is one JSON object. Its one entry point is `member()`. It imports nothing from `specs-git.py`, which hands it a host (`_tail_host()`), so a test can pass a fake.
- **`MEMBERS`**, the order every tail runs its members in: `maintenance`, `feedback`, `followups`, `cost`, `resume`, `commit`, the last being `end` itself. A command's own actions may sit between any two.
- **`PROFILES`**, defined there once and copied from the census's *The profile set*: `full`, `no-resume`, `refusal` and `none`, each naming its members in `MEMBERS`' order. A later batch states it in the `specs-git` skill's text (§6.2).
- **`SCRIPTED`**, command → the members it runs through the script, empty until batch 2 routes callers. `missing()` reads it: a member is missing only where the stop's profile requires it, `SCRIPTED` lists it for the command, and the run's record holds no call of it, so a member not yet scripted for a command is never named missing (§6.6).
- **`CALLS`**, call → the member it records, save that `tail feedback` for `emit-block` records none (PD4: it fires mid-run, at a halt, and counting it would hide a tail's dropped `emit-auto`); **`BUILT`**, the calls the module runs.
- **The state record's `tail` field** (`specs_git_state.py`): member → `{at, outcome, call}`, `outcome` `started`, then `done` or `failed`. It is `{}` on a record an earlier version wrote, and a `start --rerun` keeps it.
- **The calls built:**
  - `maintenance` takes an optional `{"agent": "impl-maintenance" | "defect-reporter"}`, records that the run's maintenance step ran, and writes nothing.
  - `feedback` is the writer of `feedback-emission`'s five entry points. Beside the common keys it takes `entry`, the entry point; `entries`, each holding `category` (kebab-case: `feedback-emission` §1's vocabulary, `CATEGORIES`, which a run reuses first, or a value it coined, as §1 lets it), `impact`, `slug`, `friction` and `suggested_improvement`, and on `emit-prompt` `user_prompt` and `resolution`, all composed and redacted by the run; and, optional, `command` (the `--command` where absent; `n/a` on `emit-manual` and `emit-prompt` alone), and `docs_repo_slug` and `repo_slug`, each a single path segment, never dots alone. It walks `feedback-emission` §2's ladder (tier 1 under the PRD directory `prd_dir` gives; tier 2's documentation, security and unfiled files; report-only), a file it cannot read or write giving way to the next, and appends what that reference's §3 id rule leaves, creating the file with its §1 frontmatter. An auto entry whose id the file holds, or a file above it that the ladder read, is skipped, an id being read only in the yaml fence that opens an entry; a manual or prompt one takes `-2`, `-3`, …; `emit-bugs` drops `polish`; `emit-block` writes its one entry as `blocker`. It prints `fb.no-signal` for an `emit-auto` with no entry and `fb.unfiled` where it wrote the unfiled file; every other outcome is JSON: `path`, `tier`, `entries`, `rendered`, `failed`.

## Invariants

1. **The run keeps the judgement; the script makes the writes** (§6.3, and §4's anti-goal). The run keeps the maintenance report, which feedback entries it yields, which follow-ups to offer and the user's answer to `followup-emission` §7's preview, the pointer's body, and the cost labels, and passes them as input. The script guesses none of them.
2. **A failed call counts as made** (§6.6). Where the record stands and the call records a member, `member()` saves the attempt, `{at, outcome: "started", call}`, before the environment check and any other write, and the outcome last, in a `finally` that never raises. So `missing()` never names a member whose call failed.
3. **A call records only into the record its `--started` names** (`state.find`, PD5). It never records into `<command>.json` unnamed, which can be another run's. Where no session id is set, no `--started` is given, or the stamp names no record, it records nothing, runs all the same, and exits 0: a missing session id never becomes exit 2.
4. **The seam** (§6.7). Every write into `$SPECS_PATH` goes through `_write_entry`, which refuses, writing nothing, a path whose real path is not under `$SPECS_PATH`'s, a run with `$SPECS_PATH` unset, a report-only call, and a text UTF-8 cannot write, which `_apply` refuses before it makes or opens anything. Every other file under `~/.claude/`, the cost checkpoint and the deferred-cost file, is written through `_write_local`, and the run's state record through the state module. `_write_entry` and `_write_local` both write through `_apply`, which nothing else calls; `tl_seam_only` holds that by parsing the module. A `folder` input outside `realpath($SPECS_PATH)/specifications/` is a usage error (PD6), and so is one at level `epic` with no folder above it there, whose PRD directory would be `specifications/` itself. The tail writes only paths `specs-repo-git` §2.1 already stages.
5. **The environment check runs before any write into the specs repository** (§6.3, PD16), and each reason it finds makes the call report-only. The input's `misrooted`, with the record left as it stands: the run carries that flag from outside the script and hands its notice to `end` on `--misrooted-stdin`, which a record marked `misrooted` would keep `end` from reading. Else, where the record stands: its `specs_git: misrooted`; or an `Environment:` line that differs, compared whole in `_redact_env_line`'s form, from the one the run's start recorded, which prints `session-hygiene` §7's `Environment changed:` notice and saves it there with `specs_git: misrooted`, so later calls print it no more and `end` repeats it. Then, whether a record stands or not, `$SPECS_PATH` unset (`unset`), or not a directory or not writable (`unwritable`); and, where no record a start made stands (none, or one only `declined` wrote), `gate`'s misrooted. `specs_git: blocked` changes nothing here: the files are written, and `end` refuses the commit.
6. **Never fatal** (§4, §8). Exit 2 (`specs-git: not run (…)`) only before the call's first write: a usage error, or a record its attempt could not be saved in. After it, a failure is exit 0 with `error` set, and the run goes on.
7. **Lines are pinned to their references** (PD8). A call prints only `T`'s `env.changed` and the `TAIL_T` templates of `specs_git_lines.py`, each the verbatim text of a line of the reference its id's prefix names in `TAIL_SOURCES`: `fb.` `feedback-emission.md`, `fu.` `followup-emission.md`, `cost.` `cost-emission.md`, `flags.` `run-flags.md`, `rp.` `session-hygiene.md`. `tail_pins()` finds each there, whitespace collapsed, as `pins()` finds `T`'s. Every other outcome is a field of the call's JSON.

## Tests

The `tail` group of `scripts/selftests/specs_git_selftest.py` runs between `midrun` and `skill`, and labels its checks `tl_`; the `tail_feedback` group runs after it, and labels its checks `tf_`. The prefixes `tu_`, `tc_`, `tr_` and `te_` are reserved, in that order, for the groups `tail_followups`, `tail_cost`, `tail_resume` and `tail_end`, each joining after the one before it and ahead of `skill`; `t_` is `start`'s. Each tail group carries at least one mutant of its own (`.claude/rules/specs-git-selftest.md`, *The mutants*).
