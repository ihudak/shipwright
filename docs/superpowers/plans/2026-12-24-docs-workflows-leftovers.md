# The open defects `docs-workflows` alone owns — plan

Eleven entries of `docs/superpowers/to-fix.md`, on main at `a5a7d9ee0`. All are live: JOURNEY-REMOVED and RETITLED-VERSION by their texts, the others measured here (git 2.56.1, Prettier 3.10.3). Paths are under `plugins/docs-workflows/` unless they open with `plugins/` or `.claude/`; a file is named by its last part where that will do. Tasks 1 to 4 are the texts lane and start now; Task 5, the scripts lane, waits.

**Found on the way, and fixed.** (a) `docs-auditor`'s `git log … | wc -l` hides git's exit: where a clone cannot be read, `low` stands for `unknown` (Task 1). (b) Prettier also breaks a *claim's* marker after `[NEEDS`, and `/docs-verify` does not count one: a page with an unresolved claim can land at `verified` (measured, Task 4).

## Decisions

- **D1 — A tutorial that lost a surface takes `[surface-removed]`, no token of its own.** A person mends `journey:` and clears it; over an unmended journey it comes back. *If wrong:* a finished tutorial waits for a person before `/docs-verify` takes it.
- **D2 — The edit that takes a unit out of `stale` leaves a trace** at the end of its `stale_reason:` line, or of its `status:` line where it has no such key: exactly ` # out of stale <YYYY-MM-DDTHH:MM:SSZ>`, UTC, one space before the `#`; after a person's comment, ` # <their words> # out of stale <time>`. git stops where two sides change adjacent lines: WHATSNEW-TWO-BRANCHES then conflicts, and MARK-ROUND-TRIP while the trace survives the second mark (measured; both clean today). It needs no schema change, and 1.59.0 reads it. *If wrong:* a needless conflict.
- **D3 — No read of the base's history**: no run is there at a merge. What is left is an **accepted limit**, for `backlog-format.md` §3 and the documentation route's step 8: *A mark without a reason can still be lost at a merge where no trace stands beside it: a move made by hand without one, or the comment was removed with the mark. Sign: the unit stands at `verified` or `drafted`, while `git log -p -- .dev-workflows/docs-backlog.yml` shows a later `status: stale`. Remedy: mark it again, with a reason.*
- **D4 — Where `origin` still has the branch the clone recorded, or the chain guessed, the run stays on it and says so.** *If wrong:* one command to run; the other way moves a person's pull requests unasked.
- **D5 — The list rule stands in `repo-resolution.md`, not in `backlog-run.md` §5**, which `/docs-init` and `/docs-brand` never open. Both read one path too.
- **D6 — On a read-only mount the lineage is checked too**; `lineage.py check` answers there (measured). That falsifies one sentence of `workflows-core:document-lineage` §6 step 6, **the one edit outside this plugin, at the cost of a `workflows-core` patch**: tell the other session before a version is taken.
- **D7 — The drafts on a *What's new* page stand between `<!-- prettier-ignore-start -->` and `<!-- prettier-ignore-end -->`.** Prettier changes bullets, tables and spaces under its defaults too, so such a page reads as edited wherever it runs. Tried on three versions, with the Markdown and the MDX parser, `preserve` and `always`: every byte between the two stays. **One form is enough: the page is always `.md`**, by the page-path class every writer of it holds. `{/* … */}` keeps nothing there, and a site would print it. Docusaurus reads `.md` as MDX and takes HTML comments by default (known, not run); with `markdown.mdx1Compat.comments` off its build refuses them, as it does the internal marker today. **Accepted limits**, on the pages of `/docs-write` and `/docs-drift`: *(1) Sign: a page is called edited that nobody edited: Prettier reformatted it before it had the two lines, or another formatter did. Remedy: correct it by hand, as step 8 says, the drafts as their files hold them between the two lines; and name the `whats-new/` folder in another formatter's ignore file. (2) Sign: a Docusaurus build stops at `<!--`, and the unit ends there. Remedy: turn that setting on, or set `markdown.format` to `detect`.*

## Global Constraints

- `implementer-contract.md` binds every task. Each deletes its entries from `to-fix.md` in its commit; Task 4 narrows PROSEWRAP-MARKER to `_below`, and Task 5 deletes it. Where two deletions meet at a merge, both go.
- Sweep each changed claim by its subject. A read that failed is never an absence, no message of git's is shown, a rule stands once and is cited.
- No edit of `backlog-lines.py` or `drift-compare.py` before the other session says B3c has landed; none of `key-discovery.py`.
- `backlog-lines.py --selftest` reads the texts of Tasks 1, 2 and 4. After an edit there run, with `tools/cases.py`: `inline_programs_utf8`, `bf_sample_in_shape` and `formatter_stops_pinned`; for Task 4 also `marker_phrase_pinned`, `visibility_marker_pinned`, `slot_comment_pinned`, `release_drafts_argv_utf8`, `release_page_frontmatter`, `release_page_internal_and_marker` and `quotes_settled`.
- **Tasks 1 to 4 are built side by side, a worktree each.** Where a **Files** line names a part of a file, the task has that part alone; Task 3 has §8 of `backlog-run.md`.

## Task 1 — The audit (AUDIT-PARTIAL-CLONE, JOURNEY-REMOVED)

**Meets it:** an audit over a partial clone whose `origin` is silent; each refresh after a tutorial's surface went. **Cost:** none.

**Files:** `agents/docs-auditor.md`, `agents/docs-audit-reviewer.md`, `references/handoff/docs-auditor.md`, `commands/docs-audit.md` (Phase 5 step 4, the reviewer's brief, `blocked_by added`), `references/docs-audit/backlog-format.md` §1, §4 and §8's NEVER line, `references/docs-audit/coverage-model.md` §6; pages `docs-workflow.md`, `docs-backlog.md`, `docs-audit.md`.

1. **The test**, in both agents: `rev-parse --verify --quiet '<ref>:./<path>' >/dev/null 2>&1` exits 0, *there*; else `ls-tree '<ref>' -- './<path>' 2>/dev/null` exits 0 printing nothing, *missing*; else *could not be checked*. The reviewer's loop prints `OK`, `MISSING` or `UNREAD`, dimension 1's third value and never its BLOCKER.
2. **The auditor** enumerates nothing from a path that could not be checked or whose `show` fails, and names it in `notes` as that; a theme with no readable path left goes to `unresolved[]`.
3. **Volatility**, there and in the handoff: `l=$(git … log … 2>/dev/null) && { printf '%s' "$l" | grep -c . || :; } || echo failed`; `failed` is `unknown`.
4. **The journey** (D1): a `surface: null` unit takes the token where an id in its `journey` names a surface the refresh neither enumerated nor kept; the report and the reviewer's brief name each such id. Dimension 4 treats it as it treats a marked surface unit, the MINOR *the surface is back* included, once every id resolves. An empty `journey` is never marked.

**Holds it:** a script over a full, a `blob:none` and a `tree:0` clone, `origin` moved away, a path that is there and one that is not. Today `MISSING` for the landed file in both partial clones, and a count of 0; after, `UNREAD` and `failed` in the treeless one, the others right. The journey: both texts read over four: whole, one id gone, one of a kept surface, empty.

## Task 2 — The base and the clones' folders (RENAMED-DEFAULT, NARROWED-BASE, REPOS-PATH-LIST)

**Meets it:** a clone older than a rename, or narrowed by hand; clones under two folders. **Cost:** one more connection to `origin` a run.

**Files:** `backlog-run.md` §4 and §5 steps 4 and 5; `finish-and-handoff.md` §6's opening and §6.2 step 1; `repo-resolution.md`; `docs-profile-schema.md` (`source_repos[].path`); the commands `docs-drift` Phase 2, `docs-write`, `docs-verify` and `docs-capture` (*The base*), `docs-audit` Phase 0 step 5, `docs-init` Phase 2, `docs-brand` Phase 2; pages `docs-workflow.md` (the fetch, in steps 4 and 6), `environment.md` (`$REPOS_PATH`; Task 3 has the rest), `docs-verify.md` (*The fetch*, *Outputs*) and those of the other six commands; `.claude/rules/docs-workflows-backlog-map.md` and `workflows-core-read-only.md`, which gives the question to `/docs-drift` alone.

1. **The question to `origin`** moves from `docs-drift.md` Phase 2 step 3 to `backlog-run.md` §4, between the origin test and the fetch, its program ending `|| printf 'no answer %s\n' "$?"`. §4's step numbers stay. It is asked wherever the origin test printed `origin test 0`, with the name the chain gave, recorded or guessed, or with nothing where it is exhausted, as after a prune, where today's run cuts from the old local `main`. `/docs-drift` cites it, and still passes a recorded name alone. After `no answer 124` no fetch is made, as though the cap had ended it: a silent `origin` costs one wait.
2. **The base.** `branch <name>` gives it: the name asked with where `origin` has it, else the branch its HEAD names, taken once `refs/remotes/origin/<name>` resolves after the fetch. On any other answer the chain's name stands, the local fallback, or none. `<old>` is the name it replaced. §4 prints the line itself, once, after the fetch, so no consent changes. `<record>` is `To record that in this clone: git -C '<top>' remote set-head origin '<new>'`.

| State | The line |
|---|---|
| `<old>` was recorded, and `origin` has it no more | `Base: origin has renamed its default branch: <old> is gone there, so this run works from <new>. <record>` |
| the answer was `branch <base> default <other>` | `Base: this run works from <base>, which origin has; origin's default branch is <other>. Where your pages go to <other>: git -C '<top>' fetch origin '+refs/heads/<other>:refs/remotes/origin/<other>' && git -C '<top>' remote set-head origin '<other>', then run again.` |
| `<old>` was a guess `origin` lacks, or the chain was exhausted, and `<new>` is not `<old>` | `Base: this clone records no default branch for origin, which names <new>: this run works from <new>. <record>` |

   Any other state prints no line.
3. **The fetch** gains `-c 'remote.origin.fetch=+refs/heads/<name>:refs/remotes/origin/<name>'` before `-C`, only after an answer `branch <name>`: where `origin` lacks the branch named, the fetch fails whole and moves no ref.
4. **§6.2 step 1 of the finish.** HEAD on `<old>` cuts from `<base>` where `git -C '<top>' rev-list --count 'origin/<base>..HEAD'` prints 0. Otherwise it asks the adopt question with no choice recommended, its text saying that `origin`'s default branch is `<base>`, that a cut leaves that many commits of `<old>` behind, and that continuing pushes `<old>` to `origin`, making it there again (measured).
5. **The list** (D5): a new last section of `repo-resolution.md`, two programs that take `"${REPOS_PATH:-/workspace}"` as one argument and split it at `:`, empty entries dropped. *The place test* prints `equal`, `inside` or `outside` for a path against any entry; *the listing* prints as JSON, once each, the directories one level under an entry that hold a `.git`. Rungs 4 and 5 and the files above cite it; §3's containment test stays.

**Holds it:** scratch clones, each with its base and line: renamed (first line); renamed and pruned, by a fetch under `fetch.prune=true` (third); renamed, the old branch kept (second); no `origin/HEAD`, `origin` holding the guess beside its default (second) and lacking it (third); narrowed (the true tip, none); ordinary (none); an `origin` whose HEAD names nothing (fetch exit 0, none); `origin` gone (`no answer 128`); an ssh stand-in that outsleeps a 5-second cap (`no answer 124`). Then 4: HEAD on the old `main`, level with `origin` and one commit ahead. The list: a clone in each of two folders and a path outside both; today all `outside`.

## Task 3 — `/document` and `/release-notes` on a read-only specs mount (MOUNT-WORKING-COPY)

**Meets it:** a container whose specs mount stands on another branch: that branch's draft of the PRD is what it reads (measured). **Cost:** one `Specs:` line; a PRD that has not landed is named, not read, as on any other tree.

**Files:** `commands/document.md` Phase 0 steps 1 and 3a, Phase 3; `commands/release-notes.md` Phases 0, 3 and 8; `references/docs-iteration/backlog-run.md` §8 (who takes the rule); `plugins/workflows-core/references/document-lineage.md` §6 step 6 (D6); pages `document.md`, `release-notes.md`, `environment.md`; `.claude/rules/docs-workflows.md` and `docs-workflows-backlog-2.md`.

1. **One definition in each command**, right after `branch-check`: `<default-ref>` and `<default>` are the start JSON's, or, where its `gate` is `read-only`, what §8 gives. The run reads `backlog-run.md` §3 and §8 there, and prints §8's line.
2. **Each use, read again under it.** *Where there is no other copy*, and the lineage's *no default branch to check against*, hold only where §8 gave none; each read of a commit opens with `GIT_NO_LAZY_FETCH=1` on the mount; `/release-notes` settles `own_branch` there; step 3a and Phase 8 take the same ref.
3. **Each remedy on the mount**, the commands of rows 1 to 4 included, takes the form `workflows-core:phase-handoff` §4.4 gives one there: one sentence, at *On either stop*.
4. **The entry's second half needs no edit**: `/dev-workflows:conformance`'s two offers name a merge these commands then need.

**Holds it:** a clone with an unwritable `.git`, `specs-git.py start` on it, each read made by hand: HEAD on another branch with another `prd.md`; `prd.md` on the default branch alone; HEAD on the PRD's `prd/` branch; no `origin`; a detached HEAD, no `main` or `master` (as today); a `blob:none` clone without the text (a stop, never *absent*); the first two on a writable tree.

## Task 4 — A marker a formatter has wrapped (PROSEWRAP-MARKER)

**Meets it:** a documentation repository with `proseWrap: always`. **Cost:** none.

**Files:** `backlog-run.md` §10.2; `commands/docs-verify.md` (the marker program, `marked()` in Phase 5's return test, `DOCS_VERIFY_NO_PAGE_MARKER`); `unit-brief.md` (§3.3 step 7, *Entry validation*, the reviewer's rows on the marker); `evidence-contract.md` §3; `commands/docs-audit.md` (Phase 5 step 4's count of claims; Task 1 has the rest of that step); `walkthrough-composer.md` and `claim-reader.md`; pages `docs-evidence.md`, `docs-verify.md` (*Failure modes*), `docs-workflow.md` (step 8; Task 1 has the token in steps 4 and 7).

1. **The rule, once, in `evidence-contract.md` §3**: a marker broken over lines is the same marker; a reader takes one line end, with the spaces beside it, as a space. **And a blank line stands under the page-level marker**: without one, `always` joins the text below to it (measured). `unit-brief.md` step 7, step 8's *leave the check for later* and `DOCS_VERIFY_NO_PAGE_MARKER`'s remedy say so too.
2. **The page-level marker**: its words joined by `(?:[ \t]+|[ \t]*\r?\n[ \t]*)`, matched at the first non-blank body line, unindented, and ending at a line's end. `remove` deletes all its lines. The self-test pins two texts, so they stay: the expression that finds the marker in §3, and `"<!-- docs-visibility: internal -->"`, once in `backlog-run.md` and twice in `docs-verify.md`.
3. **A claim's marker** counts at the line holding `[NEEDS`, also where `CLARIFICATION:` opens the next line past spaces, tabs and `>`: in both modes of the marker program, in `marked()`, in the audit's count. The two agents quote a marked claim on that line: the return test wants an entry for each line `marked()` returns.

**Holds it:** a page through Prettier under `always` and `preserve` (the scratchpad's `prettier3.*/p3.10.3`), then §10.2, `remove` and `check`, a claim's marker broken in a paragraph, a list item, one under `useTabs` too, and a quote, in LF and CRLF. Today §10.2 exits 1, and `check` 0. A page with no blank line there, through `always`: §10.2 exits 1, now and after, and the stop names the cure.

## Task 5 — The scripts, after B3c (NAV-FLOW-SPREAD, MARK-ROUND-TRIP, WHATSNEW-TWO-BRANCHES, RETITLED-VERSION, PROSEWRAP-MARKER's rest)

**Meets it:** an `mkdocs.yml` or a *What's new* page Prettier has formatted; two people on one page; a surface retitled. **Cost:** a comment in the backlog, two on a page.

**Files:** both scripts; `backlog-format.md` §1 and §3; `commands/docs-write.md` (Phase 9 step 3; the `own` row of `DOCS_WRITE_RELEASE_AGAIN`; Phase 5, what `release-page` writes), `docs-verify.md` Phase 10 step 2, `docs-audit.md` (a comment at a line's end stays there); pages `docs-workflow.md` steps 6 and 8, `docs-backlog.md`, `docs-write.md`, `docs-drift.md`; `.claude/rules/docs-workflows-backlog-2.md`.

1. **The trace** (D2), in `_clear_reason` and `cmd_edit`: it replaces an earlier trace and keeps a person's comment; the clock is one function a case can replace. `moved`'s docstring and §3 give D3's limit. §3's *A mark carries its reason* and step 8's *Mark it* say that the comment stays when the unit is marked again, and that a mark with no new reason changes the `status:` word alone. *By hand instead* and *Marked by mistake* give the hand move its trace: `stale_reason: null # out of stale <today's date and time>`. **At the conflict** step 8 says: keep the earliest of `stale`, `drafted`, `verified`, `published`; where both hold one status, either side whole. Leave one line of each key: two make the backlog unreadable. With `stale`, keep its side's reason; with `drafted`, put the page-level marker back. The cases: `edit_clear_stale_reason`, extended; and real branches merged, both entries' histories, with and without the key, the second mark keeping the comment (a conflict) or removing it (clean, the limit).
2. **The spread flow**, in `_nav_lex`: where a value opens a flow collection it does not close, or one opens on the line below its key, join the lines, up to `MEND_WORK`, read the joined text as the first line, and hold the others as inside. The value's column comes from `_nav_key_at`, and `_continued` joins the text from there on, behind a stand-in key: its own reading knows the backlog's keys alone (tried: six forms of six join so, two otherwise). One that does not close, or holds a comment, stays `open`. The case: a file and its one-line form get one answer, for a plain key, a dotted (`pymdownx.tasklist`), a quoted and one with a space, each with its flow on the line below; an entry inside a spread collection, or a `nav:` that is a flow, is refused. `/docs-write`'s page drops *or spread over lines*.
3. **The two lines round the drafts** (D7): `_rp_bytes` and `_written_again` write them below the page-level marker, a blank line inside and outside each, where the body holds anything. `_below` takes off the pair, where both stand and the second is the page's last text, and takes the page-level marker by Task 4's pattern; a page without them reads as today. No other reader changes: the release tests hash the page, §10.2 reads its first line, `/docs-verify` refuses it. Step 6 says to take off the marker alone. The case holds Prettier's output for `preserve` and `always` as text: no edit with the lines, an edit without; §10.2's text runs on the wrapped one.
4. **The title**: `compare` keeps the page's `title:`; where it lacks the version's number as a whole token (on either side no letter, no digit, no `.` followed by a digit), `cmd_report` lists the page in a block of its own, whatever its state, like the review dates: `titled <title>, compared by the drafts of <version>`. The cure: the version in the page's title, or the surface's title put back. The case: `2.4` and `2.30` under `2.3`, listed; `What's new in 2.4` under `2.4`, not; a hostile title, shown safely.

**Holds it:** those cases, failing first; a mutant for each rule; each `--selftest` once.

## Task 6 — Release

`docs-workflows` **1.60.0**, a minor; `workflows-core` the next free patch (D6). Changelogs (1.59.0's limit on two branches is withdrawn), a coupling bullet (1.59.0 writes no trace, keeps an old one, and calls a page with the two lines edited), `to-test-on-real-project.md` (WHATSNEW-TWO-BRANCHES now expects a conflict), the verification record last; the eight gates, the CI list. **If B3c is late**, Tasks 1 to 4 go out as 1.60.0, and Task 5 as 1.61.0.

## For the session that moves the prose onto `git-read.py`

Take last: the agents `docs-auditor`, `docs-audit-reviewer`, `walkthrough-composer`, `claim-reader`; `references/docs-audit/`, `references/docs-iteration/`, `handoff/docs-auditor.md`, `finish-and-handoff.md`, `repo-resolution.md`, `docs-profile-schema.md`; every command but `docs-serve` and `docs-profile`. The rest is free.
