# The open defects `docs-workflows` alone owns — plan

Eleven entries of `docs/superpowers/to-fix.md`, on main at `a5a7d9ee0`. All are live: JOURNEY-REMOVED and RETITLED-VERSION by their texts, the others measured here (git 2.56.1, Prettier 3.10.3). Paths are under `plugins/docs-workflows/` unless they open with `plugins/` or `.claude/`. Tasks 1 to 4 are the texts lane and can start now; Task 5 is the scripts lane and waits.

**Found on the way, fixed beside them.** (a) `docs-auditor` counts commits with `git log … | wc -l`, which hides git's exit: in a treeless clone with a silent `origin`, `low` stands for `unknown` (Task 1). (b) Prettier also breaks a *claim's* marker after `[NEEDS`, and `/docs-verify`'s marker program does not count one: a page with an unresolved claim passes `check` (measured) and can land at `verified` (Task 4).

## Decisions

- **D1 — A tutorial that lost a surface takes `[surface-removed]`, no token of its own.** A person mends `journey:` and clears it; over an unmended journey it comes back. *If wrong:* a finished tutorial waits for a person before `/docs-verify` takes it.
- **D2 — The edit that takes a unit out of `stale` leaves a trace**, the comment `# out of stale <UTC time to the second>`, at the end of its `stale_reason:` line, or of its `status:` line where it has no such key. It cures MARK-ROUND-TRIP and WHATSNEW-TWO-BRANCHES alike: git stops where two sides change adjacent lines (measured; today both merge clean). A comment needs no schema change, and 1.59.0 reads it; a time, as two branches can start from one commit. *If wrong:* a conflict nobody needed.
- **D3 — No read of the base's history**: no run is there at a merge. What is left is an **accepted limit**, for `backlog-format.md` §3 and step 8 of the documentation route: *A mark without a reason can still be lost at a merge where no trace stands beside it: a move made by hand leaves none. Sign: the unit stands at `verified` or `drafted`, while `git log -p -- .dev-workflows/docs-backlog.yml` shows a later `status: stale`. Remedy: mark it again, with a reason.*
- **D4 — Where `origin` keeps the recorded branch and calls another its default, the run stays on the recorded one and says so**, as `/docs-drift` does. *If wrong:* one command to run, where the other way moves a person's pull requests unasked.
- **D5 — The list rule stands in `repo-resolution.md`, not in `backlog-run.md` §5**, which `/docs-init` and `/docs-brand` never open. Those two read one path too.
- **D6 — On a read-only mount the lineage is checked too**; `lineage.py check` answers there (measured). That falsifies one sentence of `workflows-core:document-lineage` §6 step 6, **the one edit outside this plugin, at the cost of a `workflows-core` patch**: tell the other session before a version is taken.
- **D7 — What Prettier does to a *What's new* page's drafts is not undone.** It rewraps their long lines; a comparison blind to white space could overwrite a person's edit to a code block. **Accepted limit**, on `/docs-drift`'s page: *Sign: a page is called edited that nobody edited. Remedy: name its `whats-new/` folder in `.prettierignore`.*

## Global Constraints

- `implementer-contract.md` binds every task. Each deletes its entries from `to-fix.md` in its commit.
- Sweep each changed claim by its subject, from the files named. A read that failed is never an absence, no message of git's is shown, and a rule stands once and is cited.
- No edit of `backlog-lines.py` or `drift-compare.py` before the other session says B3c has landed; none of `key-discovery.py`.
- `backlog-lines.py --selftest` reads the texts of Tasks 1, 2 and 4. After an edit there run, with `tools/cases.py`: `inline_programs_utf8`, `bf_sample_in_shape` and `formatter_stops_pinned`; for Task 4 also `marker_phrase_pinned`, `release_page_frontmatter`, `release_page_internal_and_marker` and `quotes_settled`.

## Task 1 — The audit (AUDIT-PARTIAL-CLONE, JOURNEY-REMOVED)

**Meets it:** an audit over a partial clone whose `origin` is silent; each refresh after a tutorial's surface went. **Cost:** none.

**Files:** `agents/docs-auditor.md`, `agents/docs-audit-reviewer.md`, `references/handoff/docs-auditor.md`, `commands/docs-audit.md` (Phase 5 step 4, the reviewer's brief, `blocked_by added`), `references/docs-audit/backlog-format.md` §1 and §4, `references/docs-audit/coverage-model.md` §6, and the pages.

1. **The test**, in both agents: `rev-parse --verify --quiet '<ref>:./<path>' >/dev/null 2>&1` exits 0, *there*; else `ls-tree '<ref>' -- './<path>' 2>/dev/null` exits 0 printing nothing, *missing*; else *could not be checked*. The reviewer's loop prints `OK`, `MISSING` or `UNREAD`, dimension 1's third value and never its BLOCKER.
2. **The auditor** enumerates nothing from a path that could not be checked or whose `show` fails, and names it in `notes` as that; a theme with no readable path left goes to `unresolved[]`.
3. **Volatility**, there and in the handoff: `l=$(git … log … 2>/dev/null) && { printf '%s' "$l" | grep -c . || :; } || echo failed`; `failed` is `unknown`.
4. **The journey** (D1): a `surface: null` unit takes the token where an id in its `journey` names a surface the refresh neither enumerated nor kept; the report and the reviewer's brief name each such id. Dimension 4 treats it as it treats a marked surface unit, the MINOR *the surface is back* included, once every id resolves. An empty `journey` is never marked.

**Holds it:** a script over a full, a `blob:none` and a `tree:0` clone, `origin` moved away, a path that is there and one that is not. Today `MISSING` for the landed file in both partial clones, and a count of 0; after, `UNREAD` and `failed` in the treeless one, the others right. The journey: both texts read over four: whole, one id gone, one of a kept surface, empty.

## Task 2 — The base and the clones' folders (RENAMED-DEFAULT, NARROWED-BASE, REPOS-PATH-LIST)

**Meets it:** a clone made before a rename, or narrowed by hand; clones under two folders. **Cost:** one more connection to `origin` a run.

**Files:** `references/docs-iteration/backlog-run.md` §4 and §5 steps 4 and 5; `references/finish-and-handoff.md` §6's opening and §6.2 step 1; `references/docs-workflow/repo-resolution.md`; `references/docs-profiles/docs-profile-schema.md` (`source_repos[].path`); the commands `docs-drift` Phase 2, `docs-write`, `docs-verify` and `docs-capture` (*The base*), `docs-audit` Phase 0 step 5, `docs-init` Phase 2, `docs-brand` Phase 2; the pages; `.claude/rules/docs-workflows-backlog-map.md`.

1. **The question to `origin`** moves from `docs-drift.md` Phase 2 step 3 to `backlog-run.md` §4, between the origin test and the fetch, its program ending `|| printf 'no answer %s\n' "$?"`; `/docs-drift` cites it. §4's step numbers stay. It is asked once the chain gave a `<base>`. After `no answer 124` no fetch is made, its outcome a fetch the cap ended: a silent `origin` costs one wait. After any other answer that names no branch, the chain's name stands.
2. **The base** is the recorded name where `origin` has it, else the branch its HEAD names, taken once `refs/remotes/origin/<name>` resolves after the fetch. A name the chain guessed (rungs 2 and 3) is passed as nothing. §4 prints one line itself, so no consent changes: `Base: origin has renamed its default branch: <old> is gone there, so this run works from <new>. To record that in this clone: git -C '<top>' remote set-head origin '<new>'`; or D4's, with the command of `/docs-drift`'s *Not origin's default*.
3. **The fetch** gains `-c 'remote.origin.fetch=+refs/heads/<base>:refs/remotes/origin/<base>'` before `-C`. It needs 1 first: where `origin` lacks that branch it fails whole.
4. **§6.2 step 1 of the finish**: HEAD on the old name counts as standing on `<base>`, so the run cuts. Else it offers *Continue on main*, whose push makes the old branch again on `origin` (measured).
5. **The list** (D5): a new last section of `repo-resolution.md`, two programs that take `"${REPOS_PATH:-/workspace}"` as one argument and split it at `:`, empty entries dropped. *The place test* prints `equal`, `inside` or `outside` for a path against any entry; *the listing* prints as JSON, once each, the directories one level under an entry that hold a `.git`. Rungs 4 and 5 and the files above cite it; §3's containment test stays: `:` is legal in its paths.

**Holds it:** scratch clones: renamed (`trunk`); renamed, the old branch kept (`main`, D4's line); narrowed (the true tip); ordinary (no change); `origin` moved away (`no answer 128`); an ssh stand-in that sleeps past a cap of 5 seconds (`no answer 124`, no fetch). Today the fetch exits 0 with `origin/main` stale in the first and third. Then 4, HEAD on the old `main`. The list: a clone in each of two folders and a path outside both; today all `outside`.

## Task 3 — `/document` and `/release-notes` on a read-only specs mount (MOUNT-WORKING-COPY)

**Meets it:** a container whose specs mount stands on another branch: that branch's draft of the PRD is what it reads (measured). **Cost:** one `Specs:` line; a PRD that has not landed is named, not read, as on any other tree.

**Files:** `commands/document.md` Phase 0 steps 1 and 3a, Phase 3; `commands/release-notes.md` Phases 0, 3 and 8; `references/docs-iteration/backlog-run.md` §8 (who takes the rule); `plugins/workflows-core/references/document-lineage.md` §6 step 6 (D6); the pages; `.claude/rules/docs-workflows.md` and `docs-workflows-backlog-2.md`.

1. **One definition in each command**, right after `branch-check`: `<default-ref>` and `<default>` are the start JSON's, or, where its `gate` is `read-only`, what §8 gives. The run reads `backlog-run.md` §3 and §8 there, and prints §8's line.
2. **Each use, read again under it.** *Where there is no other copy*, and the lineage's *no default branch to check against*, hold only where §8 gave none; each read of a commit opens with `GIT_NO_LAZY_FETCH=1` on the mount; `/release-notes` settles `own_branch` there; step 3a and Phase 8 take the same ref.
3. **Each remedy on the mount**, the commands of rows 1 to 4 included, takes the form `workflows-core:phase-handoff` §4.4 gives one there: one sentence, at *On either stop*.
4. **The entry's second half needs no edit**: `/dev-workflows:conformance`'s two offers name a merge these commands then need.

**Holds it:** a clone with an unwritable `.git`, `specs-git.py start` on it, each read made by hand: HEAD on another branch with another `prd.md`; `prd.md` on the default branch alone; HEAD on the PRD's `prd/` branch; no `origin`; a detached HEAD, no `main` or `master` (as today); a `blob:none` clone without the text (a stop, never *absent*); the first two on a writable tree.

## Task 4 — A marker a formatter has wrapped (PROSEWRAP-MARKER)

**Meets it:** a documentation repository with `proseWrap: always`. **Cost:** none.

**Files:** `references/docs-iteration/backlog-run.md` §10.2; `commands/docs-verify.md` (the marker program, and `marked()` in Phase 5's return test); `references/docs-iteration/unit-brief.md` (*Entry validation* and the reviewer's rows on the marker); `references/docs-audit/evidence-contract.md` §3; `commands/docs-audit.md` Phase 5 step 4; the pages.

1. **The rule, once, in `evidence-contract.md` §3**: a marker broken over lines is the same marker; a reader takes one line end, with the spaces beside it, as a space.
2. **The page-level marker**: its words joined by `(?:[ \t]+|[ \t]*\r?\n[ \t]*)`, matched at the first non-blank body line, unindented, and ending at a line's end (tried on eleven forms). `remove` deletes all its lines. The self-test pins the expression that finds it in §3: leave that.
3. **A claim's marker** counts at the line holding `[NEEDS`, also where `CLARIFICATION:` opens the next line past spaces and `>`: in both modes of the marker program, in `marked()`, in the audit's count.

**Holds it:** a page through Prettier under `always` and `preserve` (a copy is in the scratchpad, `prettier3.*/p3.10.3`), then §10.2, `remove` and `check`, a claim's marker broken in a paragraph, a list item and a quote, in LF and CRLF. Today §10.2 exits 1, and `check` 0.

## Task 5 — The scripts, after B3c (NAV-FLOW-SPREAD, MARK-ROUND-TRIP, WHATSNEW-TWO-BRANCHES, RETITLED-VERSION, PROSEWRAP-MARKER's rest)

**Meets it:** an `mkdocs.yml` Prettier has spread; two people on one page; a surface retitled. **Cost:** a comment in the backlog, a line in the report.

**Files:** both scripts; `references/docs-audit/backlog-format.md` §1 and §3; `commands/docs-write.md` Phase 9 step 3, `docs-verify.md` Phase 10 step 2, `docs-audit.md` (a comment at a line's end stays there); the pages, step 8 of `docs/docs-workflow.md` first; `.claude/rules/docs-workflows-backlog-2.md`.

1. **The trace** (D2), in `_clear_reason` and `cmd_edit`: it replaces an earlier trace and keeps a person's comment; the clock is one function a case can replace. Extend `edit_clear_stale_reason`; a new case merges real branches: both entries' histories, with and without the key. `moved`'s docstring and §3 give D3's limit. Step 8 says what to do at that conflict: keep the status that claims least, `stale`, else `drafted`, and there put the page-level marker back.
2. **The spread flow**, in `_nav_lex`: where a value opens a flow collection it does not close, or one opens on the line below its key, join the lines with `_continued`, as `walk-mend` does, up to `MEND_WORK`; read the joined text as the first line, the others as inside. One that does not close, or holds a comment, stays `open`. The case: a file and its one-line form get one answer; an entry inside a spread collection, or in a `nav:` that is a flow, is refused. `/docs-write`'s page drops *or spread over lines*.
3. **The wrapped marker**, in `_below`, by Task 4's pattern; its case also runs §10.2's text on a wrapped page. D7's limit goes on the page.
4. **The title**: `compare` keeps the page's `title:`; where it lacks the version's number, `cmd_report` lists the page in a block of its own, whatever its state, as it does review dates: `titled <title>, compared by the drafts of <version>`. The cure it gives: the version in the page's title, or the title back on the surface. The case: `2.4` under `2.3`, listed; `What's new in 2.4` under `2.4`, not; a hostile title, shown safely.

**Holds it:** those cases, seen to fail first; a mutant for each rule; each `--selftest` once.

## Task 6 — Release

`docs-workflows` **1.60.0**, a minor: runs read other branches, folders and copies. `workflows-core` takes the next free patch (D6). Changelogs (1.59.0's limit on two branches is withdrawn), a coupling bullet (an older version leaves no trace), `to-test-on-real-project.md` (WHATSNEW-TWO-BRANCHES now expects a conflict), the verification record last; the eight gates once, then the CI list. **If B3c is late**, Tasks 1 to 4 go out as 1.60.0, PROSEWRAP-MARKER's entry narrowed to `_below`, and Task 5 as 1.61.0.

## For the session that moves the prose onto `git-read.py`

Take last: `agents/docs-auditor.md`, `agents/docs-audit-reviewer.md`; `references/docs-audit/`, `references/docs-iteration/`, `handoff/docs-auditor.md`, `finish-and-handoff.md`, `repo-resolution.md`, `docs-profile-schema.md`; every command but `docs-serve` and `docs-profile`. The rest is free now.
