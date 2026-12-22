# One Resume Pointer per Run Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the one shared `<PRD-dir>/dev-workflows/resume.md`, overwritten by every run, with one pointer file per run, written once and never changed, so the resume pointer never causes a merge conflict.

**Architecture:** Every command writes its pointer by following `workflows-core:session-hygiene` §1 by hand — no command routes to the scripted writer yet (`SPECS_TAIL.SCRIPTED` is `{}`) — so §1's text is the primary change, and `specs_git_tail.py`'s `tail resume` is changed in step so the TAIL-G1 routing finds it already right. Every caller's sentence naming the file is swept to the new path and noun. Session-branch mode needs no change; a characterization test pins that.

**Tech Stack:** Markdown prose executed by agents; Python 3 (`specs_git_tail.py`, `session-branch.py`) with their built-in selftests; `scripts/reference-parts.py` to regenerate parts.

**Spec:** `docs/superpowers/specs/2026-12-22-resume-pointer-per-run-design.md`

## Global Constraints

- New pointer path: `<PRD-dir>/dev-workflows/resume/<stamp>-<id8>.md` (`<BRD-dir>/…` on the BRD route; an Epic's run writes its parent PRD's folder, as today).
- `<stamp>`: UTC, `YYYYMMDDTHHMMSSZ`. `<id8>`: the first eight characters of `CLAUDE_CODE_SESSION_ID` after removing every character outside `[a-z0-9]` (lowercased first); where that leaves fewer than eight, eight random lowercase hex characters.
- A pointer is created, never overwritten; a name that already stands is a failed write.
- A run reads every `dev-workflows/resume/*.md` and the legacy `dev-workflows/resume.md`; carries each unsettled item once, keeping the **earliest** waiting datetime; writes its pointer; then removes each per-run pointer it carried from.
- The legacy `resume.md` is never written, and is removed only where its working-tree copy equals `<default-ref>`'s and its *Last completed* datetime is more than **7 days** before the run's clock reading.
- Never removed: this run's own pointer, a pointer the run could not read, anything under report-only or `misrooted`, any link.
- Nouns, used everywhere the sweep rewrites: **"the resume pointer"** for the step and the artifact; **"`<PRD-dir>/dev-workflows/resume/<stamp>-<id8>.md`"** where a sentence names the file; **"the legacy `resume.md`"** for the old file.
- Every edit to a rules file or a reference follows `workflows-core:instruction-file-maintenance`; every number written in `CLAUDE.md` or `.claude/rules/` is re-derived with its command beside it.
- Before every commit: `git branch --show-current` prints `design/resume-per-session`. Commit by path. Commit messages end `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Read a file of an area with the Read tool before editing there, so its rules file loads (`CLAUDE.md`, *Where the rest of the guidance lives*). Before editing the selftest, Read part of `plugins/workflows-core/scripts/specs-git.py` with `offset`/`limit` (`.claude/rules/specs-git-selftest.md`).

## Review Focus

1. **Two runs of one session in the same second** — the second write must fail and remove nothing, never overwrite the first. Test `tr_once` (Task 2).
2. **A `remove` entry that escapes the folder** (`../`, an absolute path, a nested `resume/a/b.md`, another PRD's folder) — kept and reported, never deleted. Test `tr_remove_refused` (Task 2).
3. **A legacy pointer whose *Last completed* has no UTC offset, or a date alone** — read as UTC / end of its UTC day, as §1's existing rule says, so it errs toward keeping. Test `tr_legacy` (Task 2).
4. **A run under report-only or `misrooted`** — writes and removes nothing. Test `tr_misrooted` (Task 2, extended).
5. **A session-branch replay where one side removed a per-run pointer the other left unchanged** — settles clean, the removal standing, no refusal. Test in Task 1.

---

### Task 1: Pin session-branch mode for per-run pointers

**Files:**
- Test: `plugins/workflows-core/scripts/session-branch.py` (its `selftest()`, beside the existing `dev-workflows/resume.md` replay cases near line 4000)

**Interfaces:**
- Consumes: `merge_class(path)` and `replay_commits(root, onto, commits, register_rebuild)` as they stand.
- Produces: nothing new; a characterization test only. The code needs no change: `replay_commits` skips a path where `b0 in (b1, b2)` (one side's change alone), so a delete on one side over an unchanged file, or an add on one side, is merge-tree's result.

- [ ] **Step 1: Write the tests.** Three checks, using the selftest's existing two-clone fixture:
  - `merge_class("specifications/PRD-A-1-x/dev-workflows/resume/20261222T100812Z-ab12cd34.md") == "block"`, message `per-run pointer: falls in the block class (%r)`.
  - One side removes `…/resume/20261201T000000Z-aaaaaaaa.md`, the other side leaves it unchanged and adds `…/resume/20261222T100812Z-bbbbbbbb.md`; the replay returns `refused is None`, the tip lacks the removed file and holds the added one. Message `per-run pointer: a removal on one side over an unchanged file replays clean (%r)`.
  - Both sides remove the same per-run pointer; the replay returns `refused is None` and the tip lacks it. Message `per-run pointer: a removal on both sides replays clean (%r)`.
- [ ] **Step 2: Run** `python3 plugins/workflows-core/scripts/session-branch.py --selftest`. Expected: PASS, the three new messages absent from any failure line. (A characterization test passes on first run; where one fails, stop and report — the design's session-branch claim is then wrong.)
- [ ] **Step 3: Commit** `session-branch.py`: `test(session-branch): pin the replay of per-run resume pointers`.

### Task 2: `tail resume` writes a per-run pointer and removes what the run carried

**Files:**
- Modify: `plugins/workflows-core/scripts/specs_git_tail.py` (`_resume_input`, `_resume`, the `tail resume` row of the input-key table near line 95, the module docstring's `tail resume` lines)
- Modify: `plugins/workflows-core/scripts/specs-git.py` (usage docstring lines ~112–115 naming `resume.md`)
- Test: `scripts/selftests/specs_git_selftest.py` (`scenarios_tail_resume`, from line ~28082)
- Modify: `scripts/selftests/specs-git-mutants.json` (one new mutant)
- Modify: `.claude/rules/workflows-core-tail-calls.md` (the `resume` bullet)

**Interfaces:**
- Consumes: `_write_entry(ctx, path, entry_id, text, mode)` with modes `"create"` and `"delete"` (already in `MODES`); `prd_dir`; `_redacted`; `_usage`; `_got`; `ctx["session"]`.
- Produces — `tail resume` input: `body` (unchanged); `remove`, optional, a list of strings, each a path relative to `<PRD-dir>/dev-workflows/`, either `resume.md` or `resume/<name>.md` with `<name>` matching `[A-Za-z0-9._-]+`; `default_ref`, optional, a string in the safe class `^[A-Za-z0-9_][A-Za-z0-9._/@+-]*$` (`read-only-repos` §3). A `remove` that is not a list of strings, or a `default_ref` outside the class, is a usage error by `_got`.
- Produces — JSON: `path` (this run's pointer, null where untried), `written`, `paths` (the written file, then each removed one — what `commit-artifacts` stages), `removed` (list of repo-relative paths), `kept` (list of `{"path", "reason"}`, reason one of `own`, `outside`, `link`, `absent`, `differs-from-default`, `recent`, `no-date`, `no-default-ref`), `error`, `redacted_lines`.
- Produces — constants: `RESUME_DIR = "resume"`, `LEGACY_RESUME = "resume.md"`, `LEGACY_AGE = datetime.timedelta(days=7)`.

- [ ] **Step 1: Update the failing tests** in `scenarios_tail_resume`. `FILE` stops being the target; add `NAME_RE = r"^specifications/PRD-A-1-x/dev-workflows/resume/\d{8}T\d{6}Z-[0-9a-z]{8}\.md$"`. New and changed checks (labels are the failure-line prefixes):
  - `tr_write:` the pointer lands at a path matching `NAME_RE`, holding the body; `<id8>` is `s-tr` stripped to `str` and so fewer than eight characters, hence random hex — add a case with `CLAUDE_CODE_SESSION_ID=AB12-cd34-ef56` whose name ends `-ab12cd34.md`.
  - `tr_once:` two calls in a row, the session id unset, write two distinct files. Then, with `CLAUDE_CODE_SESSION_ID=AB12-cd34-ef56`, pre-place a file at `resume/<stamp>-ab12cd34.md` for each of the current UTC second and the two after it, and call once: `written` is false, `error` set, `removed == []` though `remove` named an older pointer (which still stands), and every pre-placed file's bytes are unchanged.
  - `tr_remove:` with two older per-run pointers and `remove` naming both, both are gone after the call, `removed` lists both, `paths` lists the new file first then both.
  - `tr_remove_refused:` a `remove` entry of the wrong shape — `../PRD-B-1-z/dev-workflows/resume/x.md`, `/etc/passwd`, `resume/a/b.md`, `resume/x.txt` — is a usage error naming `remove` and never echoing the value, nothing written. A well-shaped entry that is a link is kept `link` and its target untouched; one that does not stand is kept `absent`; in both cases the pointer is still written.
  - `tr_remove_after_write:` where the write fails (a `dev-workflows` that is a file), nothing is removed, `removed == []`.
  - `tr_legacy:` the legacy `resume.md`, committed and pushed, its *Last completed* 10 days before now, `default_ref` `origin/main`: removed. Kept `recent` at 3 days; `differs-from-default` when the working copy was edited after the push; `no-date` when its *Last completed* line holds no readable datetime; `no-default-ref` when `default_ref` is absent. A *Last completed* of `2026-12-01T10:00:00` (no offset) is read as UTC; a date alone as the end of its UTC day.
  - `tr_misrooted:` (extend) under misrooted, a `remove` list removes nothing.
  - `tr_bounded:` (update) the new file and each removed one are paths `specs-repo-git` §2.1 stages.
- [ ] **Step 2: Run** `python3 plugins/workflows-core/scripts/specs-git.py --selftest --group tail_resume` from the worktree root. Expected: FAIL, partial, with `tr_write:`, `tr_once:`, `tr_remove:` and `tr_legacy:` lines.
- [ ] **Step 3: Implement** in `specs_git_tail.py`:
  - `_resume_input(host, data) -> dict` returns `{"body", "remove", "default_ref"}`, validating as the Interfaces block says (`remove` default `[]`, `default_ref` default `None`).
  - `_resume_name(session: str | None, now: datetime.datetime) -> str` — `"%s-%s.md" % (now.strftime("%Y%m%dT%H%M%SZ"), id8)`, `id8` per Global Constraints, random from `secrets.token_hex(4)`.
  - `_last_completed(text: str) -> datetime.datetime | None` — the datetime in parentheses closing the `- **Last completed:**` line, read as `session-hygiene` §1's comparison program reads a value (offset honoured; none → UTC; a date alone → `23:59:59.999999` UTC); `None` where unreadable.
  - `_resume(ctx, data)`: report-only and no-folder branches as today (also removing nothing); write the new file with mode `"create"`; on success, for each `remove` entry in order, keep or delete per the reasons above, the legacy file only via `git -C <specs> diff --quiet <default_ref> -- <rel>` exiting 0 and `_last_completed` older than `now - LEGACY_AGE`; delete with `_write_entry(ctx, rel, None, "", "delete")`.
  - Update the docstrings and the `specs-git.py` usage text to name the new path.
- [ ] **Step 4: Run** the group again. Expected: `specs-git selftest: PASS (<n> checks; partial: tail_resume)`.
- [ ] **Step 5: Add the mutant** to `specs-git-mutants.json`: `id` `tail_resume_legacy_age`, `group` `tail_resume`, `file` `plugins/workflows-core/scripts/specs_git_tail.py`, `old` `LEGACY_AGE = datetime.timedelta(days=7)`, `new` `LEGACY_AGE = datetime.timedelta(days=0)`, `fails` `tr_legacy:` (extended into the message far enough to name the 3-day case, per `.claude/rules/specs-git-selftest.md` *The mutants*). Run `python3 scripts/selftests/mutants.py --only tail_resume_legacy_age`. Expected: `killed tail_resume_legacy_age`. Run `python3 scripts/selftests/mutants.py --check`. Expected: `0 stale`.
- [ ] **Step 6: Update** `.claude/rules/workflows-core-tail-calls.md`'s `resume` bullet to the new path, inputs, `removed`/`kept` and the create-only write; re-derive any number it states.
- [ ] **Step 7: Commit** the five files: `feat(specs-git): tail resume writes one pointer per run and removes what it carried`.

### Task 3: Rewrite `session-hygiene` §1 and regenerate its parts

**Files:**
- Modify: `plugins/workflows-core/references/session-hygiene.md` (§1: the opening's ownership sentence, *Guarded, on a run that keeps a run folder*, *Location*, the template's intro paragraph, *Read the pointer you overwrite first*, *Where no pointer stands yet*)
- Regenerate: `plugins/workflows-core/reference-parts/session-hygiene/*` (never hand-edited)

**Interfaces:**
- Consumes: the vocabulary in Global Constraints; Task 2's behaviour, which the prose must match step for step (the run passes the same `remove` list it would pass to `tail resume`).
- Produces: the text every command follows by hand.

- [ ] **Step 1: Count before** — record `grep -c 'resume\.md' plugins/workflows-core/references/session-hygiene.md` (14 on `origin/main` a92764081) and the wrap-insensitive count of `OVERWRITTEN by each run that writes it` (claim-sweep refinement 7).
- [ ] **Step 2: Rewrite §1** to say, in this order:
  - *Location* tier 1 → `<PRD-dir>/dev-workflows/resume/<stamp>-<id8>.md`, with `<stamp>` from the clock reading §1 already takes (`date -u +%Y%m%dT%H%M%SZ`) and `<id8>` from `printf %s "${CLAUDE_CODE_SESSION_ID:-}" | tr 'A-Z' 'a-z' | tr -cd 'a-z0-9' | cut -c1-8`, or `python3 -I -c 'import secrets;print(secrets.token_hex(4))'` where that prints fewer than eight; created, never overwritten (`set -o noclobber` or a `test ! -e` before the write; a name that stands is a failed write, reported as tier 3's line).
  - The template intro: each pointer is a last-known-position record written once by one run and never changed; the folder holds one per run not yet carried forward.
  - *Read every pointer first* (replacing *Read the pointer you overwrite first*): each `dev-workflows/resume/*.md` and the legacy `dev-workflows/resume.md`; the settle checks unchanged; an item two pointers carry is carried once with the earliest waiting datetime; an unreadable pointer contributes nothing, is kept and named in the report.
  - *Remove what was carried*, after the write and only where it succeeded: `test ! -L` then `rm -f --` each per-run pointer read; the legacy file only where `git -C "$SPECS_PATH" diff --quiet '<default-ref>' -- '<path>'` exits 0 and its *Last completed* is more than 7 days before the clock reading, compared with §1's existing program; never under `misrooted`; `commit-artifacts` stages the removals.
  - *Guarded*: on `started`, the earlier attempt's pointer, where it wrote one, stands in the folder; this write reads it, carries it and removes it like any other — replacing "the pointer is overwritten, never appended to".
  - A pointer the run finds named `resume.md` is the legacy one; nothing writes it.
- [ ] **Step 3: Regenerate** `python3 scripts/reference-parts.py generate`, then `python3 scripts/reference-parts.py check-parts && python3 scripts/reference-parts.py check-citations`. Expected: both exit 0.
- [ ] **Step 4: Count after** — the `OVERWRITTEN by each run` count is 0; every remaining `resume.md` in §1 names the legacy file. Read §1 end to end once (claim-sweep refinement 2).
- [ ] **Step 5: Commit** `session-hygiene.md` and the regenerated parts: `docs(session-hygiene): one resume pointer per run, carried and removed`.

### Task 4: Sweep every caller and reference that names the file

**Files:** every non-generated file the recipe lists, CHANGELOGs excluded:
`grep -rl 'resume\.md' plugins .claude/rules docs/maintainers README.md CLAUDE.md | grep -v CHANGELOG | grep -v reference-parts/ | grep -v '/docs/'` (the `docs/` pages are Task 5's) — on `origin/main` a92764081: 37 files under `plugins/` beside `session-hygiene.md` (scripts included: `specs_git_tail.py` and `specs-git.py` are Task 2's, `session-branch.py`'s legacy entries stay), 3 under `.claude/rules/`, `docs/maintainers/rationale.md`. Re-run it: `/fix` (`plugins/dev-workflows/commands/fix.md`) has landed since the spec was written and is in the set.

**Interfaces:**
- Consumes: Task 3's §1 and its nouns.
- Produces: no sentence anywhere tells a run to write, overwrite or read the single `resume.md`.

- [ ] **Step 1: Count before**, per file and in total, `resume\.md` across the set, and the phrase count `write/overwrite \`<[A-Z]+-dir>/dev-workflows/resume\.md\`` (13 on `origin/main`: 6 `<PRD-dir>`, 7 `<BRD-dir>`).
- [ ] **Step 2: Rewrite by disposition**, reading each hit's paragraph (refinement 1):
  - *Names the write* — `write/overwrite \`<X-dir>/dev-workflows/resume.md\` now` → `write this run's resume pointer, \`<X-dir>/dev-workflows/resume/<stamp>-<id8>.md\`, now`.
  - *Names the step* — `no \`resume.md\``, `cost → \`resume.md\` → \`commit-artifacts\``, `after \`resume.md\` is written` → the same with "the resume pointer".
  - *Names the path class* — `specs-repo-git` §2.1's comment `# tier 1: feedback, cost, resume.md` → `# tier 1: feedback, cost, resume pointers`; `phase-handoff`'s session-file list → "the resume pointers".
  - *History* (rationale entries describing what once happened) — keep, adding nothing.
  - `.claude/rules/*` — the same nouns; `CLAUDE.md` has no hit.
- [ ] **Step 3: Exclusivity probe and subject sweep** (refinements 3 and 6): search the set for `the pointer`, `one pointer`, `overwritten`, `overwrites`, `last known position` and read each hit against the new design; rewrite any that states one pointer per folder.
- [ ] **Step 4: Count after** — the write-phrase count is 0; each remaining `resume\.md` is a history line or names "the legacy `resume.md`"; list them in the commit body.
- [ ] **Step 5: Regenerate parts** (a reference changed): `python3 scripts/reference-parts.py generate && python3 scripts/reference-parts.py check-parts && python3 scripts/reference-parts.py check-citations && python3 scripts/reference-parts.py check-questions`. Expected: exit 0.
- [ ] **Step 6: Commit** the swept files by path: `docs: every caller writes the per-run resume pointer`.

### Task 5: The user-facing pages

**Files:**
- Modify: `plugins/{dev,product,docs}-workflows/docs/reference/resume-and-checkpoints.md`, `plugins/{workflows-core,dev,product,docs}-workflows/docs/reference/environment.md`, `plugins/dev-workflows/docs/commands/{ready,upgrade,vuln}.md`, `plugins/security-workflows/docs/reference/session-feedback.md` — re-derive the set with `grep -rl 'resume\.md' plugins/*/docs`

**Interfaces:**
- Consumes: Task 3's §1.
- Produces: the user's instruction — *open the last file by name in `dev-workflows/resume/`; it carries everything still open as of its run* — and the note that an older plugin version writes the legacy `resume.md`, which a current run reads and removes once it has gone 7 days untouched and matches the default branch.

- [ ] **Step 1: Rewrite** each page's *What `resume.md` is for* / *Where it lands* passages to the per-run file, the reading rule and the removal rule, deriving each claim from §1 (`CLAUDE.md`: the docs tree's facts come from the thing that runs it).
- [ ] **Step 2: Run** `./scripts/check-docs.sh --root .`. Expected: exit 0.
- [ ] **Step 3: Commit** the pages: `docs: resume pointers are one file per run`.

### Task 6: Release, coupling and the gates

**Files:**
- Modify: `plugins/*/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` for each plugin whose files changed (`git diff --name-only origin/main -- plugins | cut -d/ -f2 | sort -u`); `plugins/*/CHANGELOG.md`; `.claude/rules/plugin-updates-coupling.md`

**Interfaces:**
- Consumes: Tasks 1–5.
- Produces: a releasable branch.

- [ ] **Step 1: Bump** — first `git fetch origin && git merge-base --is-ancestor origin/main HEAD || git merge origin/main` (resolve, re-run Tasks 3 and 4's counts if a merge touched their files). `workflows-core`: next minor of `origin/main`'s version (behaviour change). Each other plugin with changed files: next patch. `plugin.json` and the `marketplace.json` entry agree.
- [ ] **Step 2: CHANGELOG** — one dated section per bumped plugin (today's date, never `— Unreleased`): `workflows-core` states the per-run pointer, the read-every-pointer rule, the removal rule and the legacy file's two tests; each other states that its commands write the per-run pointer.
- [ ] **Step 3: Coupling bullet** at the top of `.claude/rules/plugin-updates-coupling.md`'s list: update `workflows-core` <new> with each bumped plugin; no run breaks in either direction; an older side's runs keep writing the legacy `resume.md`, which conflicts between older instances as before, and which a current run reads and removes only under its two tests.
- [ ] **Step 4: Run the gates** as one chain, in `validate-catalog.yml`'s order, and read the chain's own exit:
  ```bash
  python3 scripts/validate-catalog.py --selftest && python3 scripts/validate-catalog.py && ./scripts/check-id-grammar.sh --selftest && ./scripts/check-id-grammar.sh --root . && ./scripts/check-id-grammar.sh --baseline && ./scripts/check-docs.sh --root . && python3 scripts/reference-parts.py --selftest && python3 scripts/reference-parts.py check-parts && python3 scripts/reference-parts.py check-citations && python3 scripts/reference-parts.py check-questions && python3 scripts/reference-parts.py check-branch-check && node scripts/mermaid/check-mermaid.mjs --root . && python3 plugins/workflows-core/scripts/session-branch.py --selftest && python3 plugins/workflows-core/scripts/specs-git.py --selftest && python3 scripts/selftests/mutants.py --check; echo "EXIT=$?"
  ```
  Expected: `EXIT=0`. (`npm ci --prefix scripts/mermaid --ignore-scripts --no-audit --no-fund` first where `jsdom` is missing.) `./scripts/check-docs.sh --selftest` ran over 66 minutes locally on 2026-12-13 without finishing: run it in the background; where it has not finished in 20 minutes, stop it and report it unrun, CI being the run that counts.
- [ ] **Step 5: Commit** the release files: `release: workflows-core <new> — one resume pointer per run`.
