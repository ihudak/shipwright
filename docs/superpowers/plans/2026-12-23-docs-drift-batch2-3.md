# `/docs-workflows:docs-drift`, batches 2 and 3: the way back, and *What's new* pages — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A page marked `stale` comes back by `/docs-verify`, or, for a *What's new* page, by `/docs-write`; and `/docs-drift` says when a *What's new* page no longer holds its version's drafts.

**Architecture:** A person writes the mark, two lines the report prints. `backlog-lines.py` learns the edges, clears the mark's reason and finds every drafts file of a version. `drift-compare.py` compares a *What's new* page's drafts, and assembles the page again.

**Tech Stack:** Python 3 standard library; git; Markdown; the gates in `.github/workflows/validate-catalog.yml`.

**Spec:** `docs/superpowers/specs/2026-12-23-docs-drift-design.md`, revision 3, approved. Its batches 2 and 3 are the scope, as one release, `docs-workflows` 1.58.0. Batch 4 is not.

## What this plan decides

The design left these open, or does not hold on the tree. A builder does not reopen them.

1. **The report looks at a `drafted` *What's new* page too.** The design gives it an edge to `stale` and has the report skip every `drafted` page, so nobody would learn that its drafts changed: RELEASE-PAGE-STALE's very case.
2. **A new verb of `drift-compare.py`, `reassemble`**, reads the page's evidence as the report does and writes the new page into the run's scratch folder; `/docs-write` copies it over the old one.
3. **A page assembled again keeps its frontmatter**, save `evidence:` and `review_by:`. The design protects the body alone, and a person edits a title or a tag too.
4. **An unreadable drafts file that the backlog does not name for the version is named, and never refuses the page.** Else one broken file of another product area would stop every release page.
5. **`stale_reason` is optional**, one line, only on a unit at `stale`, and `schema_version` stays 1. The script of 1.57.0 reads and keeps the line (run); its commands refuse the status, and its refresh can drop the reason (from the texts).
6. **The apply brief says whether the page carries the unchecked line.** The design's list of what `/docs-verify` touches misses `unit-brief.md` §3.4, where `doc-writer` returns `BLOCKED` for a page without it.
7. **On a user page the person sets the evidence `ref`s in the commit that marks it**, since `/docs-verify` never advances them there. On an engineering page it compares with them and advances them.
8. **`/docs-verify` tells every stale page's person to set `published` again where the page was live.** It never parses the reason, which a person may word freely.
9. **`workflows-core` is not released.** Its pages say what `/docs-verify` does with a drafted unit, which stays true.
10. **Two more to-fix entries close here**, one line each in three commands: SCHEMA-NO-REMEDY and RELATIVE-SPECS-REMEDY. PROSEWRAP-MARKER stays: its marker is read by four programs pinned byte for byte.

**The awkward case of batch 1 ends.** A wrong page at `verified` goes to `stale` like a published one; nobody publishes a page known to be wrong.

## Tasks, files and order

| Task | Owns | Can run beside |
|---|---|---|
| 1. The lifecycle, in the format and the script | `scripts/backlog-lines.py`, `references/docs-audit/backlog-format.md` | 3 |
| 2. Every drafts file of a version | `scripts/backlog-lines.py`, after 1 | 3 |
| 3. `/docs-verify` takes `stale` | `commands/docs-verify.md`, `docs/commands/docs-verify.md`, `references/docs-iteration/unit-brief.md`, `references/finish-and-handoff.md`, `references/docs-audit/evidence-contract.md` | 1, 2, 4, 5 |
| 4. The report: the mark to paste, and *What's new* pages | `scripts/drift-compare.py`, after 2 | 3, 6 |
| 5. `reassemble` | `scripts/drift-compare.py`, after 4 | 3, 6, 7 |
| 6. `/docs-write`: every drafts file, and a stale *What's new* page | `commands/docs-write.md`, `docs/commands/docs-write.md`, `references/docs-iteration/backlog-run.md`; its trace after 5 | 4, 5, 7 |
| 7. `/docs-drift`'s command, the route and the backlog page | `commands/docs-drift.md`, `docs/commands/docs-drift.md`, `docs/docs-workflow.md`, `docs/reference/docs-backlog.md`, `commands/docs-audit.md`, `docs/commands/docs-audit.md`, `commands/docs-capture.md`; after 4 | 5, 6 |
| 8. The sweep | `.claude/rules/docs-workflows*.md`, `docs/maintainers/rationale.md`, every other file of `plugins/docs-workflows/` | none |
| 9. The release | manifests, `CHANGELOG.md`, registers, the coupling rule | none |

Two lanes, each a worktree: 1, 2, 4, 5 are the scripts; 3, 6, 7 the commands.

## Global Constraints

- The worktree is `/home/ihudak/dev/ai-tools/ai-workflows-wt/docs-drift-b2`, or the lane's own that your dispatch names. Name its path in every command; never write to `/home/ihudak/dev/ai-tools/ai-workflows`. Paths here without a root are under `plugins/docs-workflows/`. Find each site by its phrase.
- **Names two tasks share**, exactly so:
  - `stale_reason`, a key of a unit, written under its `status:`. Form: `stale_reason: "<the status it came from>; <path> <from, 7>..<to, 7>; <the sentence>"`. A person may write a few words instead, always in double quotes.
  - `backlog-lines.py edit … --clear-stale-reason`, a bare flag: null over the unit's `stale_reason`.
  - `backlog-lines.py release-drafts … --title <version> --find`, which adds `found`, `doubtful` and `outside` to what `--title` prints (Task 2).
  - `drift-compare.py reassemble`, which writes a *What's new* page anew into the run's scratch folder (Task 5).
  - `page_marker: true | false`, a top-level field of an apply brief (Task 3).
- **The edges of `stale`**, and no other: `published`, `verified` → `stale`, by a person; `drafted` → `stale`, by a person, a *What's new* page alone; `stale` → `verified`, by `/docs-verify`, or a person who checked the page by hand or takes back a mark; `stale` → `drafted`, by `/docs-write` for a *What's new* page, or a person who rewrote a page and leaves its check for later. No command writes `stale`.
- A page at `stale` keeps the text it has, live and mostly right. No command puts the unchecked line on it.
- **The two remedies**, word for word, in `/docs-verify`, `/docs-write` and `/docs-capture`: the line `DOCS_<RUN>_UNKNOWN_SCHEMA` ends ` — update the docs-workflows plugin where a later release wrote the file, or write schema_version: 1 again where a hand edit changed that line.`; and in `DOCS_<RUN>_EVIDENCE` the alternative on a recorded path that is not absolute ends `re-run /docs-workflows:docs-audit --refresh, with $SPECS_PATH set where that path is the specs repository's`.
- `/docs-drift` records nothing, as before. No shipped file names a batch or this plan.
- Other tracks: nothing of TAIL-G1's files (`cost-emission.md`, `feedback-emission.md`, `followup-emission.md`, the end-of-run phases); in GIT-G1's (`specs-repo-git.md`, `specs_git_tail.py`) a plainly false sentence only, named in your report.
- A rule is stated once and cited elsewhere. Each remedy a stop prints is run once and cures that state. A sentence your change makes false is yours, wherever it stands.
- git's messages are never printed; every git call of a program goes through its own wrapper (`git()` in `drift-compare.py`, `_git` in `backlog-lines.py`), which asks nobody and reaches no remote.
- `.superpowers/sdd/2026-12-23-docs-drift-b2/implementer-contract.md` binds you: scratch git, commits, the report. **Checks: only what your change can break.** A script: the one case you write, while you write it, and its `--selftest` once at the end. Markdown: `gates.sh <worktree> check-docs citations` from the scratchpad. The eight gates run twice in the batch, by the controller; the CI list once, on the pull request.

## Review Focus

1. **A stale page whose walkthrough still holds its last walk's answers**: none counts, since its stamp names the page before the unchecked line left. Task 3, trace row 2.
2. **A stale user page whose image slot is filled with a picture of the old screen**: the walk asks nothing for a filled slot, so the run says to look at each. Task 3.
3. **A *What's new* page a formatter rewrapped, or that lost its last line feed**: never replaced, and the run says what to do by hand. Task 5, `case_reassemble_refused`.
4. **A reason holding a quote, a backslash, ` #`, a control or a bidirectional character**: the printed line is in shape and reads back. Task 4, `case_report_mark_lines`.
5. **A drafts file of another area that is broken, or that a partial clone lacks**: named, and the page still drafted. Task 2, `case_release_drafts_doubtful`.

---

### Task 1: the lifecycle, in the format and the script

**Files:** Modify `scripts/backlog-lines.py`, `references/docs-audit/backlog-format.md`. Both change in one commit: the self-test reads the format.

**Produces:** the flag `--clear-stale-reason`; `AFTER_STALE = ("drafted", "verified", "published")`.

- [ ] **Step 1: the failing cases.**
  - `case_moved_presumed_status_outside_five`, its last check: with no merge base, a base at each of `AFTER_STALE` over a working `stale` is **presumed**, its `why` `merge-base`, nothing unreadable. `missing` and `captured` over `stale` stay untold. Today all five print `unreadable: ["main"]`, `presumed: {}` (run).
  - `case_moved_lifecycle_order_pinned`: the table's rows that hold `stale` are the five of the Global Constraints, and the statuses reached from `stale` along the table, less `stale`, are `AFTER_STALE`'s. The table holds two of the five today.
  - `case_moved_stale_edges`, new: for each of the five edges a → b, `main` moved it after HEAD's branch left: named; HEAD's branch moved it: not. And the round trip `stale → verified → stale` on `main`: not named, a limit. It passes today (run); it pins.
  - `case_edit_clear_stale_reason`, new: with `--from stale --status verified`, a plain, a single-quoted and a double-quoted reason, one with `\"`, `\\` and ` #` inside, one with a comment after it, and a CRLF line each become `null`, every other byte kept; an unset one and an absent key change nothing and are no refusal; a block under the key refuses, `stale-reason-block`, its line, nothing written.
- [ ] **Step 2: the script.** `_by_order` presumes `AFTER_STALE` over `stale`. The clear has a function of its own: `_clear` refuses a value `_scalar_text` cannot read, and that is any double-quoted one with a backslash (run: `None`). It writes null over whatever value stands on the line. The read-back covers the key. `cmd_edit` takes `clear_reason=False` last; the docstring, the usage lines and `SINGLE_FLAGS` follow, and the comment on `LIFECYCLE`.
- [ ] **Step 3: `backlog-format.md`.**
  - §1: in the schema, under `status:`, the comment line `# stale_reason: "…"                 # only on a unit marked stale: why, on one line (§3)`. In *What a `--refresh` re-derives and what it preserves*, a unit's `stale_reason` is preserved, written only where the unit has one.
  - §3's table: `published → stale` and `stale → drafted` as they stand, reworded to the edges above; three new rows: `verified → stale`, `drafted → stale` (*a* What's new *page alone: its version's drafts changed since it was assembled*), `stale → verified` (**`/docs-verify`, in the commit that holds the resolved page**; or a person).
  - §3's prose: *Five values have a command writing them* stays, with `/docs-verify` from `drafted` or `stale`, and `/docs-write` from `stale` too for a *What's new* page. *No command writes `stale` or moves a unit out of it* becomes *No command writes `stale`*. One new paragraph, **A mark carries its reason.**: the key, its form, who writes it, that a command that takes the unit out of `stale` sets it to null in the same edit and a person does the same by hand, and why always to write one: where two branches mark one unit, a reason makes git stop at the merge; without one the later mark is lost.
  - §4's `[claims-unresolved]`: the unit *stays at the status it had*, `drafted` or `stale`.
- [ ] **Step 4:** `--selftest` once. Break each new rule once, against its case. Commit.

### Task 2: every drafts file of a version

**Files:** Modify `scripts/backlog-lines.py`.

**Produces:**
- `release-drafts --specs <abs> --commit <oid> [--path <rel> …] --title <version> --find`. `--find` goes with `--title` alone, and with it `--path` may be left out. The object gains, after its other keys, `"found": [<path>…]`, `"doubtful": [{"path": <path>, "reason": "<word>"}…]`, `"outside": <n>`. `files` holds the named files first, then the found ones, so `title_index` holds for a body call given the same paths and then `found`.
- `_rd_holding(rows, read, version, room)`, which makes no git call, for `drift-compare.py`: `rows` is `[(path, object id)]`; `read(object id)` gives bytes, or the word `too-large` or `not-read`; `room` is what `DRAFTS_TOTAL_CAP` leaves. It gives `([(path, bytes, parts)…], doubtful)`, `parts` as `_rd_content` gives it and `_rd_entry` takes it.

**The rule.** A candidate is a regular file named `release-notes.md` under `specifications/` at `--commit`, in git's order, that no `--path` names. One whose bytes do not hold the version's text cannot hold its heading and is passed over. One that holds the text is found where a heading of the version stands in it. One that cannot be read as a drafts file is doubtful, never a refusal: its reason a word of `OUTLINE_REASONS` or `FILE_REASONS`, or `not-read` where the clone does not give its bytes. A path outside the release-artifact-path class is counted in `outside`, where its bytes hold the text, and never printed. A named file refuses as today, and a folder git cannot list, as in a clone made without folders, exits 2.

- [ ] **Step 1: the failing cases.** Files A (named, holds 2.4), B (`# 2.4`), C (2.3 alone), D (`# 9.9`, then `## Notes`, its text naming 2.4). Today `--find` is a usage error, and with `--path` D the call refuses, `outline`, `section` (run).
  - `case_release_drafts_find`: `found` is [B], `files` [A, B], and C is nowhere; with no `--path` at all, `found` is [A, B]; a body call given A, B gives both files' drafts, and `title_index` names 2.4 there.
  - `case_release_drafts_doubtful`: D is doubtful, `section`, and the call exits 0; with 2.4 out of D's text, it is not named; a blob the clone lacks is `not-read`; a folder outside the class counts 1.
  - `case_release_drafts_find_args`: `--find` without `--title`, twice, or with `--version-index` exits 2.
- [ ] **Step 2: implement**, the docstring with it. `--selftest` once. Commit.

### Task 3: `/docs-verify` takes `stale`

**Files:** those of the table. **Consumes:** `edit --clear-stale-reason`.

`<unit status>` is new in *Classes and tests*: `drafted` or `stale`, the status test 1 found, a word of a known set.

- [ ] **Step 1: the reproduction.** On a scratch documentation repository with a committed page that carries no unchecked line: `backlog-run.md` §10.2's program exits 1, so test 5 refuses the page with `DOCS_VERIFY_NO_PAGE_MARKER`; the marker program exits 1 in `remove` mode and 0 in `check` mode (run).
- [ ] **Step 2: phase by phase.**

| Phase | Change |
|---|---|
| Head, `description`, *Two backends* | takes one `drafted` or `stale` unit; `description` stays under 600 characters |
| 1, the `release` refusal | also at `stale`, its text then: `— it is marked stale: /docs-workflows:docs-write <id> assembles it again from that version's drafts.` |
| 1, test 1 | `drafted` or `stale`; `this command verifies a drafted or a stale unit only` |
| 1, test 5's marker bullet | for a `drafted` unit as today; for a `stale` one §10.2's exit is kept as `<marked>`, 0 yes and 1 no, and never refuses |
| 1, the base read | `still holds it as drafted` and `which is not drafted` take `<unit status>`; the presumed line gains the alternative `<status>, which a stale unit moves on to; the backlog here holds it as stale`, taken where this backlog holds `stale` and the base `drafted`, `verified` or `published` |
| 1, `--next` | candidates at `drafted` or `stale`, in the one order by priority; the unit tests and the unmerged-branch read are unchanged |
| 3 | for a `stale` unit, first: that it is marked stale and why (`stale_reason` as `backlog-run.md` §2 writes free text, or that no reason was recorded); that the page stands as it is until this run's branch merges; and, for a user page, that a slot already holding an image is asked nothing |
| 4 | the status Phase 1 read, not `drafted`; `<marked>` read again |
| 5, 10: every `edit --from drafted --status drafted` | `--from <unit status> --status <unit status>`, at the unresolved exit, the walk's record and the prepare |
| 6, step 3 | the brief's `page_marker` is `true` for a `drafted` unit, else `<marked>` |
| 6, step 6 | the marker program in `remove` mode where `page_marker` is true, else in `check` mode; exit 1 of either is the end it is today |
| 10, step 2 | `edit --from <unit status> --status verified`, with `--clear-stale-reason` for a `stale` unit; its new refusal, `stale-reason-block`, is a unit-level end: *put the reason on one line, commit, run again*; a walk's answers stand recorded |
| 12, *Unit* and *Next step* | for a `stale` unit that committed: `Where this page was live, set its unit to published again once this branch is merged and deployed.`; for a user page, that its evidence `ref`s were not advanced, and each image a slot already held, to look at and replace by hand where it shows the old screen |
| everywhere else | `the unit stays drafted` becomes `the unit stays as it was`; the invariants follow |

- [ ] **Step 3: what a run that ends half way leaves**, stated once, in *Units and their ends*: the status and the reason stand until the verify commit, and only that commit changes either. A walk's record may name the walkthrough; the unresolved exit adds `claims-unresolved` to a unit that stays `stale`. The page is restored from its copy.
- [ ] **Step 4: the references.** `unit-brief.md` §2.1 gives `page_marker`, and §3.4's *Entry validation* asks for the unchecked line only where it is `true`, and blocks where the field is absent; §1's list is re-read, as its rule asks. `finish-and-handoff.md` §6.6: *left it `drafted`* and *still `drafted`* become *left it as it was*. `evidence-contract.md`: `/docs-verify` tests a drafted page for the unchecked line.
- [ ] **Step 5: the two remedies** of the Global Constraints.
- [ ] **Step 6: the page**, `docs/commands/docs-verify.md`: who runs it, the synopsis's selectors, what it needs, the failure modes, and a limit on filled slots.
- [ ] **Step 7: the trace**, each call taken from the file, on scratch repositories: (1) a stale engineering page to `verified`, its reason null, one commit; (2) a stale user page whose walkthrough holds confirmed results behind the old stamp: none counts; (3) a stale page that a person left with the unchecked line on it: removed; (4) a stale page with a claim marker left in its text: ended, page restored, unit and reason as they were; (5) the unresolved exit; (6) a refused verify commit; (7) `stale` here and `verified` on the default branch, with and without a merge base; (8) a *What's new* page at `stale`. Commit.

### Task 4: the report: the mark to paste, and *What's new* pages

**Files:** Modify `scripts/drift-compare.py`. **Consumes:** `BL._rd_holding`, `BL._rd_content`, `BL._rd_entry`, `BL.DRAFTS_TOTAL_CAP`, `BL.DRAFTS_FILE_CAP`, `BL._release_path`.

**Produces**, in the docstring:
- *A What's new page* is the page of a unit whose surface's `kind` is `release`; its *version* is that surface's `title`, in `backlog-run.md` §3's `VERSION` class and not `Unreleased` in any case. `_surfaces` gives `title` too.
- `pages` and `compare` look at the finished pages **and at a *What's new* page at `drafted`**. `finished` still counts `verified` and `published`; a new key beside it, `drafted_release`, counts the others. Such an id is not in `other_status`. `specs` is true where a page looked at rests on an `ard.md` or is a *What's new* page. A row gains `blocked`, true where the unit's `blocked_by` is neither unset nor `[]`.
- `drafts_of(repo, version, entries, commit)`, for `reassemble` too: the body its entries' recorded commits assemble, the body `commit` assembles from the same paths in the page's order and then the found ones, and what differs. Each file is read by the object id a tree gives, through `git()`.
- A row of a *What's new* page has two more keys: `drafts`, `[{"path", "what": "changed"|"new"|"gone", "from": <commit>, "to": <commit>}…]`, and `own`, whether the page's body is, byte for byte, what its recorded commits assemble. `from` is the entry's `ref`, and a new file's the first entry's.

**The rules.** `what` is told file by file by what `_rd_entry` makes of that file alone at each commit, so another version reworded in the same file is no change (run: equal bodies). The body is what follows the frontmatter, less, in this order, blank lines, the visibility marker, blank lines, the unchecked line where it stands, and blank lines. A page that was verified has lost that line and is still `own`.

A *What's new* page's state is the first of: `not-compared`; `no-evidence`; `drafts`, a new state, something differs; `part`; the two *unchanged*. No reader takes it and the cap of 20 does not count it. New words of `SAYS`, in place of `release-page`:

| Word | Sentence |
|---|---|
| `version` | `its surface's title is no release version` |
| `not-drafts` | `{path}: a What's new page rests on release-notes.md files alone` |
| `drafts-form` | `{repo}: {path} cannot be read as release notes ({reason}) at commit {at}` |
| `drafts-doubtful`, one of `PART` | `{path} holds the text {version} and cannot be read as release notes ({reason}), so a draft may be missing here` |

An entry's other causes are an `ard.md`'s: `form`, the specs words, `no-commit`, `no-answer`, `older`, `unreadable`, `no-file`, `link`.

**The report.** The group stands after *Needs a look*; its count reads `1 What's new page whose drafts changed`, or `2 What's new pages whose drafts changed`:

```
What's new pages whose drafts changed
  U-020  docs/whats-new/v2/2.4.md  priority 3, published; specifications/PRD-7/release-notes.md changed, specifications/PRD-9/release-notes.md new
    to mark it:  status: stale
                 stale_reason: "published; specifications/PRD-7/release-notes.md 3f6c2a7..9b1d0e4; its drafts changed"
  U-023  docs/whats-new/v2/2.3.md  priority 3, drafted; specifications/PRD-7/release-notes.md changed; edited since it was assembled: put the changes on it by hand
```

- A page that is not `own` gets no mark, and the specs repository's commit joins the report's last lines, for the entries a person sets by hand. A `blocked` page of these two groups says `blocked` after its status: no command takes it until its `blocked_by` is settled.
- Under each page of *Needs a look*, after its findings, the same two lines, `to mark it:` in the column of `changed:`. The reason takes the first finding: its file, its two commits and the sentence. More findings add ` (and <n> more)` inside the quotes.
- The reason is one line: each character of `ODD_RE`, and U+FFFE and U+FFFF, becomes a space, runs of blanks one space, the sentence is cut after 120 characters with an ellipsis, and `\` and `"` are written `\\` and `\"`.
- The first line: `26 finished pages and 1 drafted What's new page`, the second part only where there is one.

- [ ] **Step 1: the failing cases.**
  - `case_release_compared`: one page resting on A at c1. The 2.3 part of A reworded: unchanged. Its 2.4 part reworded: `drafts`, A changed. `# 2.4` added to B, which the page does not name: B new. The heading gone from A: A gone. A clone not fetched: *unchanged as last fetched*. Today each is `not-compared`, `release-page`.
  - `case_release_own`: as `release-page` wrote it; with `unit:` added; with the unchecked line taken off by hand; an internal page: all `own`. One word edited, a paragraph above the first section, the last line feed gone: not.
  - `case_release_states`: each new word once, and each specs word.
  - `case_pages_drafted_release`: a drafted *What's new* page is looked at, a drafted how-to is not, and an `--id` of each; a blocked unit.
  - `case_report_mark_lines`: the lines above, whole; and, for the hostile sentences of `case_report_hostile_text`, both lines pasted into a unit give a backlog that `BL.read_shape` takes, whose reason `BL._yaml_text` reads back as the text it was made from.
  - `REPORT` and `case_specs_states` follow, and `case_docstring_words` holds the new words.
- [ ] **Step 2: implement.** `--selftest` once. `drift-reader.md` does not change: the reader never sees these pages. Commit.

### Task 5: `reassemble`

**Files:** Modify `scripts/drift-compare.py`.

**Produces:**

```
drift-compare.py reassemble --repo <top> --specs <abs> --commit <oid> --id <id> [--review-by <YYYY-MM-DD> --out <abs>]
```

It takes one unit: at `stale`, its page a *What's new* page. `--commit` is the full id of the specs commit to assemble from; `--review-by` and `--out` go together. Exit 0 prints one object: `id`, `page`, `version`, `page_sha256` (the page as read), `own` and `drafts` as Task 4 gives them, `files`, `doubtful`, `outside`, `sections` and `keys_twice` as `release-drafts` prints them for the paths it assembled, and `sha256`, the new page's, or null without `--out`. Every path it prints is in the release-artifact-path class.

With `--out` it writes the new page there, created exclusively, mode 0600, through no link: the page's own frontmatter lines, with `evidence:` and its entries replaced by one `{ kind: artifact, path, ref }` for each of `files`, `ref` being `--commit`, and `review_by:` by the date, added last where the page has none; `---`; a blank line; the visibility marker and a blank line where the page has it; the unchecked line; a blank line; the body. Entries and values are written as `release-page` writes them.

Exit 3 prints `{"refused": "<word>", "path": <path>|null, "reason": "<word>"|null}`, the first that applies: `unit`; `version`; a word of `page()`; `evidence`, an entry that is no `release-notes.md` with a full commit id, or no entry, or `evidence:` twice; `recorded`, a recorded file this clone cannot read at its commit, `reason` the cause's word; `outline`, a file the page or `--commit` names that is not readable as drafts; `nothing`, no draft of the version at `--commit`; and, with `--out`, `unchanged`, no `drafts`, then `edited`, not `own`. Nothing is written then.

- [ ] **Step 1: the failing cases.** `case_reassemble_says`: the object, for a file changed and one new. `case_reassemble_writes`: a title and a `tags:` key a person edited, and `unit:`, stand byte for byte; `evidence` holds both files at the new commit; the body equals the body file `release-drafts --version-index` writes for the same paths; the unchecked line stands once, on a page that had lost it too; an internal page. `case_reassemble_refused`: each word, and `edited` for a page rewrapped by a formatter and for one that lost its last line feed. `case_reassemble_writes_nothing_else`: neither repository changes, nor does an `--out` that exists.
- [ ] **Step 2: implement**; the docstring's *copies alone writes* follows. `--selftest` once. Commit.

### Task 6: `/docs-write`: every drafts file, and a stale *What's new* page

**Files:** those of the table. **Consumes:** Tasks 2 and 5, as the Global Constraints and these steps give them.

- [ ] **Step 1: every drafts file** (RELEASE-EVIDENCE-STALE). In *A `release` unit*:
  - Step 3's call gains `--find`. A unit whose surface names no drafts file is no refusal of its own any more: the call is made with no `--path`.
  - Step 4's program takes `found`, `doubtful` and `outside`: `found` a list of texts in no argument's place, each in the release-artifact-path class by `backlog-run.md` §3's expression; `files` within the arguments and `found`, all of `found` in it; each `doubtful` a path in that class and a reason in `[a-z][a-z-]*`; `outside` a whole number. Its two lines on `outline` and `file` stay byte for byte, since `backlog-lines.py --selftest` reads them.
  - Phase 5's body call, its program and `release-page` take the same paths and then `found`.
  - The release clause says `<path> — which the backlog does not name for this version` beside each found file; after the absent and lacking files, `its drafts are left out of this page; once they are on the default branch, mark the unit stale and run /docs-write <id>`; and for each doubtful file, ten at most and the count of the rest: `<path> holds the text <version> and could not be read as release notes (<reason>): a draft of this version in it is left out.` For `not-read` the line adds the `cat-file -e` command `DOCS_WRITE_RELEASE_READ` gives; that stop's own cure, for a partial clone, gains first `git -C "$SPECS_PATH" ls-tree -r -t '<the held commit>' -- specifications >/dev/null`, which fetches the folders.
  - `DOCS_WRITE_RELEASE_SOURCE`: its last alternative becomes `no drafts file there holds the version`.
- [ ] **Step 2: a stale *What's new* page.** Named by its id only; `--next` and `--batch` take candidates as today, so never this one.
  - **Test 1** takes `stale` for a `release` unit under `<unit-id>`. Its line: `this command drafts a missing or captured unit, and assembles a stale What's new page again, named by its id[ — a stale page is checked again by /docs-workflows:docs-verify <id>]`, the bracket for any other `stale` unit.
  - Tests 2, 4 to 6 and 8 stand. **Test 3** is turned round: the page-tag read must find the unit's own page *equal*, and no other. **The base read** says `<missing | captured | stale>`, with the presumed line's alternative `<status>, which a stale unit moves on to; the backlog here holds it as stale` where the base holds `drafted`, `verified` or `published`.
  - **Test 9** takes *A `release` unit*'s steps 1 and 2 and the held commit of step 3; then `reassemble` without `--out`, in place of the rest. Exit 3 or a state below stops the run, each by one line, `DOCS_WRITE_RELEASE_AGAIN: <id>'s page is not assembled again — <reason>`:

| Where | Reason and remedy |
|---|---|
| no `drafts` | `its drafts make the page they made when it was assembled: where a draft is wrong, correct it in the specs repository, merge it and run again; where the mark was a mistake, set the unit back to verified, or to drafted where it was never verified, with stale_reason: null` |
| not `own` | `somebody has edited its text since it was assembled, and this command never overwrites that. Since then: <each path — changed, new or gone>. Put those changes on the page by hand, set each evidence entry's ref to <commit>, with an entry for each new file and none for one that is gone, then set the unit to drafted, or to verified once you have checked the page, with stale_reason: null` |
| `recorded` | `this clone cannot read what it was made from, <path> at its recorded commit: fetch that commit and run again, or write the changes by hand as above` |
| `nothing` | `the default branch holds no draft of the version any more: what becomes of the page is yours to decide` |
| `outline`, `version`, `evidence`, `unit`, a page word | what to correct, as this command's line for that state says today; for `evidence`, one entry for each `release-notes.md`, each with a full commit id |

  - **Phase 2** places nothing: the page and its navigation entry stand. The consent gives the reason of the mark, each changed file, the files, counts and keys read, that the frontmatter stays but for `evidence` and `review_by`, and that the page takes the unchecked line and its unit goes to `drafted`. Choices: `["Assemble it again (Recommended)", "Cancel"]`.
  - **Phase 3's re-check**: the unit at `stale`, and `page_sha256` the one shown.
  - **Phase 5**: the page's copy (*Copies*); `reassemble` with `--out '<scratch>/<unit id>/release-page.md'` at the held commit, its `drafts`, `files`, `sections` and `keys_twice` equal to Phase 1's; §6.4 step 4's tests on the page's path; the page test against `page_sha256`; `command cp --` of the file over the page; the release tests, against `sha256`. No writer is dispatched. Each failure is a unit-level end, the page restored from its copy.
  - **Phases 6 to 8** as for any `release` unit, nothing regenerated. **Phase 9**: no `unit:` line is written, since the page has it; `edit --from stale --status drafted --clear-stale-reason`; one commit, the page and the backlog; no `Hub:` line.
  - The invariants and the report's *Units* line follow.
- [ ] **Step 3: `backlog-run.md`** §3's release form, §5 steps 1 and 3 and §8: for a `release` unit, `release-drafts` reads every drafts file at the held commit that holds the version. Then the two remedies of the Global Constraints.
- [ ] **Step 4: the page**: the selectors, the consent, the failure modes, and three limits that are false now (*no command drafts a drafted page again*, *a drafts file the backlog does not name is not read*, and the refresh both send the person to).
- [ ] **Step 5: the trace**, once Task 5 is merged, each call from the file: a missing unit with a second file the backlog does not name; one with a broken file elsewhere; a stale page from mark to commit, `git show --stat` naming two files; each row of the table; a page edited between the consent and the copy. Commit.

### Task 7: `/docs-drift`'s command, the route and the backlog page

**Files:** those of the table. **Consumes:** Task 4's words and report, from the docstring of `drift-compare.py`.

- [ ] **Step 1: `commands/docs-drift.md`.** The head: also a drafted *What's new* page. `DOCS_DRIFT_NOT_FINISHED`: `drafted` names `/docs-verify` alone; `stale` reads `/docs-workflows:docs-verify <id> checks it again; a release version's What's new page, /docs-workflows:docs-write <id> assembles again`. Phase 2 step 4: the specs repository is needed for a *What's new* page too. *Next step*: a page that needs a look is still right, as today; or wrong: paste the two lines the report prints, on a user page set the `ref`s in the same commit, commit, and run `/docs-verify <id>`, or `/docs-write <id>` for a *What's new* page. The clause *a `verified` page is published before a word of it changes* goes.
- [ ] **Step 2: its page**: the sample report, the groups, *What to do with a page that needs a look*, with what *blocked* means and that the coverage figures wait for the next refresh, and *Limits*, where a *What's new* page is compared now.
- [ ] **Step 3: step 8 of `docs/docs-workflow.md`.** Its list by status and *published first, wrong as it is* go. In their place, once, what to do with a page that is not right:
  - **Mark it.** In the backlog, `status: stale`, and under it `stale_reason:` in double quotes: the two lines the report prints, or a few words of your own. Without the quotes a colon can put the whole backlog out of shape. Always give a reason: it is what makes git stop where two branches mark one page.
  - **A user page**: in the same commit set the `ref` of each entry the report names to the full commit its last lines give, path and `ref` together where the path is gone, or every later run reads the page again. **An engineering page**: leave the `ref`s, which `/docs-verify` compares with and then sets; correct only an entry whose path is gone.
  - **Then** `/docs-verify <id>`, which walks or reads the page as step 6 says, rewrites what differs and moves the unit to `verified`. It asks nothing for a slot that holds an image: look at each yourself. Where the page was live, set the unit to `published` once the branch ships.
  - **A *What's new* page**: `/docs-write <id>`, which replaces a page nobody has edited and names what to add to one somebody has; then step 6 by hand.
  - **By hand instead**: mark it in the commit that corrects the page, check every claim as step 6 says, then `verified`, with `stale_reason: null`. Only where you leave the check for later does the unit go to `drafted`, with the unchecked line put back. **Marked by mistake**: back to `verified`, the reason null.
  - `review_by`, the `drafted` page and the page that is still right keep their text; the coverage figures are old until the next refresh.

  In the same file: the diagram's `ROT` node and edge (*mark it stale — verify it again*); step 4's *What's new* paragraph, where a later draft and a file the audit has not named are read; step 6, which takes a `drafted` or `stale` unit; and the opening's sentence on what step 6 cannot verify and step 8 only lists.
- [ ] **Step 4: `docs/reference/docs-backlog.md`.** Three more arrows, `verified --> stale`, `drafted --> stale` and `stale --> verified`; ten of fourteen have a command, counted again on the page; `stale_reason` in the table of blocks and under the diagram; the sentence that there is no arrow from `verified` to `stale` goes.
- [ ] **Step 5:** `docs-audit.md` Phase 5 step 3 and its page keep a unit's `stale_reason`. `docs-capture.md` takes the two remedies. Commit.

### Task 8: the sweep

- [ ] **Step 1: by subject**, over `.claude/rules/claim-sweep.md` refinement 4's scope, each count before and after: `stale`; `drafted` beside `/docs-verify`; *publish* beside a wrong page; `re-draft`, *drafts a page twice*; *What's new* beside `/docs-drift` and beside `/docs-audit --refresh`; *the drafts files* beside `/docs-write`; *no command* and *the only* beside a status; `unchecked line` and *page-level marker* beside `/docs-verify`. A false sentence in `workflows-core` is fixed only by the controller's word: name it.
- [ ] **Step 2: the rules files**, each under 20,000 characters: `docs-workflows-backlog.md` stands at 19,814 and `-map.md` at 19,622, so text there is replaced, and a new rule goes to `-2.md`. The invariant on the specs documents: for a `release` unit, every `release-notes.md` at `<default-ref>` that holds its version, the approved widening. `/docs-verify`'s move: from `drafted` or `stale`, and the unchecked line left out of a stale page. `/docs-drift`'s program: `reassemble` writes its `--out` alone, and a page a person edited is never replaced. The map lines of the three commands. Reasons go to `rationale.md`.
- [ ] **Step 3: the pages**: `README.md` of the repository and of the plugin, `docs/README.md`, `workflow.md`, `roles-and-phases.md`, `docs/reference/`, `coverage-model.md`. Commit. The controller runs the eight gates on the merged tree.

### Task 9: the release

- [ ] **Step 1: the registers.** `to-fix.md`: delete VERIFIED-NO-DRAFTED, RELEASE-PAGE-STALE, RELEASE-EVIDENCE-STALE, SCHEMA-NO-REMEDY and RELATIVE-SPECS-REMEDY, and correct the paragraph that names the first; log what was found and left, a round trip of a mark on the default branch among it. The feature-gaps review's DOC-D-G2 row: batches 2 and 3 shipped.
- [ ] **Step 2: live checks**, a section of `to-test-on-real-project.md`: a published user page marked with the report's two lines, walked, merged, published, and quiet on the next run; an engineering page the same, its `ref`s advanced by the run; a *What's new* page whose version gains a draft in a second PRD folder, from the report to the merged page; the same after a word of it was edited; two branches marking one page, merged; an older plugin beside a marked page.
- [ ] **Step 3: `docs-workflows` 1.58.0**, a minor above `main`'s, dated the landing day; no other plugin. The changelog leads with *update on every machine that works on your documentation repository*: an older version refuses a page marked `stale`, and its refresh can drop the reason. The coupling bullet says the same; that file stands at 19,385 characters, so its oldest bullets go.
- [ ] **Step 4: after the whole-branch review and its fix wave**, `docs/superpowers/verification/2026-12-23-docs-drift-batch2-3.md`, every value measured on the tree being verified. The CI list runs once, on the pull request.
