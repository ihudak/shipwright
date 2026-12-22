# One Resume Pointer per Run Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the one shared `<PRD-dir>/dev-workflows/resume.md`, overwritten by every run, with one pointer file per run, written once and never changed or deleted by any run, so the resume pointer never causes a merge conflict. Cleanup is the after-merge command's, designed separately.

**Architecture:** Every command writes its pointer by following `workflows-core:session-hygiene` §1 by hand — no command routes to the scripted writer yet (`SPECS_TAIL.SCRIPTED` is `{}`) — so §1's text is the primary change, and `specs_git_tail.py`'s `tail resume` is changed in step so the TAIL-G1 routing finds it already right. Every caller's sentence naming the file is swept to the new path and noun. Session-branch mode needs no change; a characterization test pins that.

**Tech Stack:** Markdown prose executed by agents; Python 3 (`specs_git_tail.py`, `session-branch.py`) with their built-in selftests; `scripts/reference-parts.py` to regenerate parts.

**Spec:** `docs/superpowers/specs/2026-12-22-resume-pointer-per-run-design.md`

## Global Constraints

- New pointer path: `<PRD-dir>/dev-workflows/resume/<stamp>-<id8>.md` (`<BRD-dir>/…` on the BRD route; an Epic's run writes its parent PRD's folder, as today).
- `<stamp>`: UTC, `YYYYMMDDTHHMMSSZ`. `<id8>`: the first eight characters of `CLAUDE_CODE_SESSION_ID` after removing every character outside `[a-z0-9]` (lowercased first); where that leaves fewer than eight, eight random lowercase hex characters.
- A pointer is created, never overwritten; a name that already stands is a failed write.
- A run reads every `dev-workflows/resume/*.md` and the legacy `dev-workflows/resume.md`; carries each unsettled item once, keeping the **earliest** waiting datetime; writes its pointer.
- **A run never deletes or modifies a pointer** — not a per-run one, not the legacy `resume.md`. Two branches that each delete a pointer and add a near-copy of it conflict as `rename/rename` (reproduced 2026-12-22 with `git merge-tree`); add-only on both sides, and delete-only against add-only, merge clean. Pruning belongs to the after-merge command, which writes no pointer.
- The legacy `resume.md` is read, never written.
- Nouns, used everywhere the sweep rewrites: **"the resume pointer"** for the step and the artifact; **"`<PRD-dir>/dev-workflows/resume/<stamp>-<id8>.md`"** where a sentence names the file; **"the legacy `resume.md`"** for the old file.
- Every edit to a rules file or a reference follows `workflows-core:instruction-file-maintenance`; every number written in `CLAUDE.md` or `.claude/rules/` is re-derived with its command beside it.
- Before every commit: `git branch --show-current` prints `design/resume-per-session`. Commit by path. Commit messages end `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Read a file of an area with the Read tool before editing there, so its rules file loads (`CLAUDE.md`, *Where the rest of the guidance lives*). Before editing the selftest, Read part of `plugins/workflows-core/scripts/specs-git.py` with `offset`/`limit` (`.claude/rules/specs-git-selftest.md`).

## Review Focus

1. **Two runs of one session in the same second** — the second write must fail and remove nothing, never overwrite the first. Test `tr_once` (Task 2).
2. **A run with older pointers and the legacy `resume.md` in the folder** — writes its own and leaves every other file byte-for-byte as it was. Test `tr_keeps` (Task 2).
3. **Two branches each adding a near-copy of the same pointer's items** — merges and replays clean, no rename pairing, since nothing was deleted. Test in Task 1 (Step 4).
4. **A run under report-only or `misrooted`** — writes nothing. Test `tr_misrooted` (Task 2, as it stands).
5. **The pruning a later command does** — a deletion on one side over an unchanged file, and on both sides, replays clean. Test in Task 1 (done).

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
- [x] **Step 3: Commit** `session-branch.py`: `test(session-branch): pin the replay of per-run resume pointers` (f1c49f237).
- [ ] **Step 4 (added after review): the add-only case.** From a base holding one pointer `…/resume/20261201T000000Z-aaaaaaaa.md` with six carry-forward lines, each side adds its own near-copy (`…-bbbbbbbb.md`, `…-cccccccc.md`, differing only in the *Last completed* line) and deletes nothing: the replay returns `refused is None` and the tip holds all three files. Message `per-run pointer: two sides adding near-copies, deleting nothing, replay clean (%r)`. Also the mirror of Step 1's one-side case (the run adds, origin removes). Run the selftest; expected PASS. Commit: `test(session-branch): per-run pointers added on both sides replay clean`.

### Task 2: `tail resume` writes a per-run pointer, create-only

**Files:**
- Modify: `plugins/workflows-core/scripts/specs_git_tail.py` (`_resume_input`, `_resume`, the `tail resume` row of the input-key table near line 95, the module docstring's `tail resume` lines)
- Modify: `plugins/workflows-core/scripts/specs-git.py` (usage docstring lines ~112–115 naming `resume.md`)
- Test: `scripts/selftests/specs_git_selftest.py` (`scenarios_tail_resume`, from line ~28082)
- Modify: `scripts/selftests/specs-git-mutants.json` (one new mutant)
- Modify: `.claude/rules/workflows-core-tail-calls.md` (the `resume` bullet)

**Interfaces:**
- Consumes: `_write_entry(ctx, path, entry_id, text, mode)` with mode `"create"` (already in `MODES`, opens with `"x"`); `prd_dir`; `_redacted`; `ctx["session"]`.
- Produces — `tail resume` input: `body`, unchanged; no new key.
- Produces — JSON: unchanged fields (`path` now the per-run file, `written`, `paths`, `error`, `redacted_lines`).
- Produces — constant: `RESUME_DIR = "resume"`; function `_resume_name(session: str | None, now: datetime.datetime) -> str`.

- [ ] **Step 1: Update the failing tests** in `scenarios_tail_resume`. `FILE` stops being the target; add `NAME_RE = r"^specifications/PRD-A-1-x/dev-workflows/resume/\d{8}T\d{6}Z-[0-9a-z]{8}\.md$"`. New and changed checks (labels are the failure-line prefixes):
  - `tr_write:` the pointer lands at a path matching `NAME_RE`, holding the body; `<id8>` is `s-tr` stripped to `str` and so fewer than eight characters, hence random hex — add a case with `CLAUDE_CODE_SESSION_ID=AB12-cd34-ef56` whose name ends `-ab12cd34.md`.
  - `tr_once:` two calls in a row, the session id unset, write two distinct files. Then, with `CLAUDE_CODE_SESSION_ID=AB12-cd34-ef56`, pre-place a file at `resume/<stamp>-ab12cd34.md` for the current UTC second and each of the next five (ledger ruling 2), and call once: `written` is false, `error` set, the could-not-persist line printed, every pre-placed file's bytes unchanged.
  - `tr_keeps:` a folder holding two older per-run pointers and a legacy `resume.md`: after the call, all three stand byte-for-byte, and the new file is the only path in `paths`.
  - `tr_link:` (update) a `resume/` directory that is a link is refused; a link standing at the new name cannot occur (fresh name), so the existing link cases move to `resume/` and `dev-workflows/`.
  - `tr_bounded:` (update) the new file is a path `specs-repo-git` §2.1 stages.
- [ ] **Step 2: Run** `python3 plugins/workflows-core/scripts/specs-git.py --selftest --group tail_resume` from the worktree root. Expected: FAIL, partial, with `tr_write:` and `tr_once:` lines.
- [ ] **Step 3: Implement** in `specs_git_tail.py`:
  - `_resume_name(session, now)` — `"%s-%s.md" % (now.strftime("%Y%m%dT%H%M%SZ"), id8)`, `id8` per Global Constraints, random from `secrets.token_hex(4)`.
  - `_resume(ctx, data)`: report-only and no-folder branches as today; the target is `<PRD-dir>/dev-workflows/resume/<_resume_name(...)>`, written with mode `"create"`; `_resume_input` unchanged. Nothing else in the folder is touched.
  - Update the docstrings and the `specs-git.py` usage text to name the new path.
- [ ] **Step 4: Run** the group again. Expected: `specs-git selftest: PASS (<n> checks; partial: tail_resume)`.
- [ ] **Step 5: Add the mutant** to `specs-git-mutants.json`: `id` `tail_resume_create_only`, `group` `tail_resume`, `file` `plugins/workflows-core/scripts/specs_git_tail.py`, `old` the `_write_entry(...)` call in `_resume` exactly as you wrote it (unique in the file), `new` the same with `"replace"` for `"create"`, `fails` `tr_once:` extended into the message far enough to name the pre-placed case (`.claude/rules/specs-git-selftest.md`, *The mutants*). Run `python3 scripts/selftests/mutants.py --only tail_resume_create_only`. Expected: `killed tail_resume_create_only`. Run `python3 scripts/selftests/mutants.py --check`. Expected: `0 stale`.
- [ ] **Step 6: Update** `.claude/rules/workflows-core-tail-calls.md`'s `resume` bullet to the new path and the create-only write; re-derive any number it states.
- [ ] **Step 7: Commit** the five files: `feat(specs-git): tail resume writes one pointer per run, create-only`.

### Task 3: Rewrite `session-hygiene` §1 and regenerate its parts

**Files:**
- Modify: `plugins/workflows-core/references/session-hygiene.md` (§1: the opening's ownership sentence, *Guarded, on a run that keeps a run folder*, *Location*, the template's intro paragraph, *Read the pointer you overwrite first*, *Where no pointer stands yet*)
- Regenerate: `plugins/workflows-core/reference-parts/session-hygiene/*` (never hand-edited)

**Interfaces:**
- Consumes: the vocabulary in Global Constraints; Task 2's behaviour, which the prose must match (new name, create-only, nothing else touched).
- Produces: the text every command follows by hand.

- [ ] **Step 1: Count before** — record `grep -c 'resume\.md' plugins/workflows-core/references/session-hygiene.md` (14 on `origin/main` a92764081) and the wrap-insensitive count of `OVERWRITTEN by each run that writes it` (claim-sweep refinement 7).
- [ ] **Step 2: Rewrite §1** to say, in this order:
  - *Location* tier 1 → `<PRD-dir>/dev-workflows/resume/<stamp>-<id8>.md`, with `<stamp>` from the clock reading §1 already takes (`date -u +%Y%m%dT%H%M%SZ`) and `<id8>` from `printf %s "${CLAUDE_CODE_SESSION_ID:-}" | tr 'A-Z' 'a-z' | tr -cd 'a-z0-9' | cut -c1-8`, or `python3 -I -c 'import secrets;print(secrets.token_hex(4))'` where that prints fewer than eight; created, never overwritten (`set -o noclobber` or a `test ! -e` before the write; a name that stands is a failed write, reported as tier 3's line).
  - The template intro: each pointer is a last-known-position record written once by one run and never changed or deleted by a run; the folder holds one per run since the last cleanup, the newest carrying everything open as of its run.
  - *Read every pointer first* (replacing *Read the pointer you overwrite first*): each `dev-workflows/resume/*.md` and the legacy `dev-workflows/resume.md`; the settle checks unchanged; an item two pointers carry is carried once with the earliest waiting datetime; an unreadable pointer contributes nothing, is kept and named in the report.
  - *A run removes nothing*: it never deletes or edits another pointer or the legacy file, with the reason in one sentence (two branches each deleting a pointer and adding a near-copy conflict as a rename); cleanup is a later command's.
  - *Guarded*: on `started`, the earlier attempt's pointer, where it wrote one, stands in the folder; this write reads it and carries it like any other — replacing "the pointer is overwritten, never appended to".
  - A pointer the run finds named `resume.md` is the legacy one; nothing writes it.
- [ ] **Step 3: Regenerate** `python3 scripts/reference-parts.py generate`, then `python3 scripts/reference-parts.py check-parts && python3 scripts/reference-parts.py check-citations`. Expected: both exit 0.
- [ ] **Step 4: Count after** — the `OVERWRITTEN by each run` count is 0; every remaining `resume.md` in §1 names the legacy file. Read §1 end to end once (claim-sweep refinement 2).
- [ ] **Step 5: Commit** `session-hygiene.md` and the regenerated parts: `docs(session-hygiene): one resume pointer per run, add-only`.

### Task 4: Sweep every caller and reference that names the file

**Files:** every non-generated file the recipe lists, CHANGELOGs excluded:
`grep -rl 'resume\.md' plugins .claude/rules docs/maintainers README.md CLAUDE.md | grep -v CHANGELOG | grep -v reference-parts/ | grep -v '/docs/'` (the `docs/` pages are Task 5's) — on `origin/main` a92764081: 37 files under `plugins/` beside `session-hygiene.md` (scripts included: `specs_git_tail.py` and `specs-git.py` are Task 2's, `session-branch.py`'s legacy entries stay), 3 under `.claude/rules/`, `docs/maintainers/rationale.md`. Re-run it: `/fix` (`plugins/dev-workflows/commands/fix.md`) has landed since the spec was written and is in the set.

**Interfaces:**
- Consumes: Task 3's §1 and its nouns.
- Produces: no sentence anywhere tells a run to write, overwrite or delete a single `resume.md`, or to delete any pointer.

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
- Produces: the user's instruction — *open the last file by name in `dev-workflows/resume/`; it carries everything still open as of its run* — and the notes that pointers accumulate until a cleanup command removes them (none ships yet; say so as a claim with an expiry date, by phrase, so the after-merge command's sweep finds it), and that an older plugin version writes the legacy `resume.md`, which a current run reads and never writes.

- [ ] **Step 1: Rewrite** each page's *What `resume.md` is for* / *Where it lands* passages to the per-run file and the reading rule, deriving each claim from §1 (`CLAUDE.md`: the docs tree's facts come from the thing that runs it).
- [ ] **Step 2: Run** `./scripts/check-docs.sh --root .`. Expected: exit 0.
- [ ] **Step 3: Commit** the pages: `docs: resume pointers are one file per run`.

### Task 6: Release, coupling and the gates

**Files:**
- Modify: `plugins/*/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` for each plugin whose files changed (`git diff --name-only origin/main -- plugins | cut -d/ -f2 | sort -u`); `plugins/*/CHANGELOG.md`; `.claude/rules/plugin-updates-coupling.md`

**Interfaces:**
- Consumes: Tasks 1–5.
- Produces: a releasable branch.

- [ ] **Step 1: Bump** — first `git fetch origin && git merge-base --is-ancestor origin/main HEAD || git merge origin/main` (resolve, re-run Tasks 3 and 4's counts if a merge touched their files). `workflows-core`: next minor of `origin/main`'s version (behaviour change). Each other plugin with changed files: next patch. `plugin.json` and the `marketplace.json` entry agree.
- [ ] **Step 2: CHANGELOG** — one dated section per bumped plugin (today's date, never `— Unreleased`): `workflows-core` states the per-run pointer, the read-every-pointer rule, that runs delete nothing, and that the legacy file is read and never written; each other states that its commands write the per-run pointer.
- [ ] **Step 3: Coupling bullet** at the top of `.claude/rules/plugin-updates-coupling.md`'s list: update `workflows-core` <new> with each bumped plugin; no run breaks in either direction; an older side's runs keep writing the legacy `resume.md`, which conflicts between older instances as before, and which a current run reads and never writes; pointers accumulate until the after-merge command ships.
- [ ] **Step 4: Run the gates** as one chain, in `validate-catalog.yml`'s order, and read the chain's own exit:
  ```bash
  python3 scripts/validate-catalog.py --selftest && python3 scripts/validate-catalog.py && ./scripts/check-id-grammar.sh --selftest && ./scripts/check-id-grammar.sh --root . && ./scripts/check-id-grammar.sh --baseline && ./scripts/check-docs.sh --root . && python3 scripts/reference-parts.py --selftest && python3 scripts/reference-parts.py check-parts && python3 scripts/reference-parts.py check-citations && python3 scripts/reference-parts.py check-questions && python3 scripts/reference-parts.py check-branch-check && node scripts/mermaid/check-mermaid.mjs --root . && python3 plugins/workflows-core/scripts/session-branch.py --selftest && python3 plugins/workflows-core/scripts/specs-git.py --selftest && python3 scripts/selftests/mutants.py --check; echo "EXIT=$?"
  ```
  Expected: `EXIT=0`. (`npm ci --prefix scripts/mermaid --ignore-scripts --no-audit --no-fund` first where `jsdom` is missing.) `./scripts/check-docs.sh --selftest` ran over 66 minutes locally on 2026-12-13 without finishing: run it in the background; where it has not finished in 20 minutes, stop it and report it unrun, CI being the run that counts.
- [ ] **Step 5: Commit** the release files: `release: workflows-core <new> — one resume pointer per run`.
