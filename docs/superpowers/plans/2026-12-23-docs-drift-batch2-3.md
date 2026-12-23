# `/docs-workflows:docs-drift`, batches 2 and 3: the way back, and *What's new* pages — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A page marked `stale` comes back by `/docs-verify`, or, for a *What's new* page, by `/docs-write`; and `/docs-drift` says when such a page no longer holds its version's drafts.

**Spec:** `docs/superpowers/specs/2026-12-23-docs-drift-design.md`, revision 3, approved: its batches 2 and 3, as one release.

## What this plan decides

The design left these open, or does not hold on the tree.

1. **The report looks at a `drafted` *What's new* page too.** The design's report skips it, so nobody would learn that its drafts changed: RELEASE-PAGE-STALE's very case.
2. **A new verb, `reassemble`**, writes the new page into the run's scratch folder; `/docs-write` copies it over the old one.
3. **A page assembled again keeps its frontmatter**, save `evidence:` and `review_by:`: a person edits a title or a tag too.
4. **An unreadable drafts file that the backlog does not name for the version is named, and never refuses the page**: else one broken file would stop every release page.
5. **`stale_reason` is optional**; `schema_version` stays 1. The script of 1.57.0 reads and keeps the line (run); its commands refuse the status, and its refresh can drop the reason (from the texts).
6. **The apply brief says whether the page carries the unchecked line.** The design misses `unit-brief.md` §3.4, where `doc-writer` returns `BLOCKED` for a page without it.
7. **On a user page the person sets the evidence `ref`s in the commit that marks it**: `/docs-verify` never advances them there, as it does on an engineering page.
8. **`/docs-verify` tells every stale page's person to set `published` again where the page was live.** It never parses the reason.
9. **`workflows-core` is released too, a patch.** Its `docs/family-map.md` says that correcting a page `/docs-drift` lists *is manual too*, no longer true.
10. **Two more to-fix entries close here**: SCHEMA-NO-REMEDY, in four commands, and RELATIVE-SPECS-REMEDY, in three. PROSEWRAP-MARKER stays: four pinned programs read its marker.

**The awkward case of batch 1 ends**: a wrong page at `verified` goes to `stale`, and nobody publishes a page known to be wrong.

## Tasks, files and order

| Task | After | Can run beside |
|---|---|---|
| 1. The lifecycle | | 3 |
| 2. Every drafts file | 1 | 3 |
| 3. `/docs-verify` | its trace: 1 | 1, 2, 4, 5 |
| 4. The report | 2 | 3, 6 |
| 5. `reassemble` | 4 | 3, 6, 7 |
| 6. `/docs-write` | 3; its trace: 5 | 4, 5, 7 |
| 7. `/docs-drift`, the route, the backlog page | 4 | 5, 6 |
| 8. The sweep | all | none |
| 9. The release | 8 | none |

Two lanes, each a worktree: 1, 2, 4, 5, the scripts; 3, 6, 7, the commands.

## Global Constraints

- `<sdd>` is `/home/ihudak/dev/ai-tools/ai-workflows-wt/docs-drift-b2/.superpowers/sdd/2026-12-23-docs-drift-b2`. `<sdd>/implementer-contract.md` binds you, in its worktree or the lane's own that your dispatch names. Paths here without a root are under `plugins/docs-workflows/`. Find each site by its phrase.
- **Names two tasks share**:
  - `stale_reason`, a key of a unit, written under its `status:`. Form: `stale_reason: "<the status it came from>; <path> <from, 7>..<to, 7>; <the sentence>"`, or a person's few words, always in double quotes. **A unit holds the key once**: a new reason replaces the line that stands there, `null` after a clear, since the key twice puts the whole backlog out of shape (run).
  - `backlog-lines.py edit … --clear-stale-reason`, a bare flag: null over the unit's `stale_reason`.
  - `backlog-lines.py release-drafts … --title <version> --find` (Task 2) adds to what `--title` prints `"found": [<path>…]`, `"doubtful": [{"path": <path>, "reason": "<word>"}…]` and `"outside": <n>`; `files` holds the named files first, then the found. At the reasons `not-read`, `too-large` and `too-large-total`, **the unread ones**, nobody knows whether the file holds the version.
  - `drafts` (Task 4), what differs today in a *What's new* page's drafts: `[{"path", "what": "changed"|"new"|"gone", "from": <commit>, "to": <commit>}…]`; and `own`, whether its body is, byte for byte, what its recorded commits assemble.
  - `drift-compare.py reassemble --repo <top> --specs <abs> --commit <oid> --id <id> [--review-by <YYYY-MM-DD> --out <abs>]` (Task 5) assembles the *What's new* page of a unit at `stale` again, from the specs commit `--commit`, a full id.
    - Exit 0 prints one object: `id`, `page`, `version`, `page_sha256` (as read), `own`, `drafts`, `doubtful`, `outside`; `files`, `sections` and `keys_twice` as `release-drafts` prints them for the paths it assembled; `sha256`, the new page's, or null without `--out`. Every specs path in it is in the release-artifact-path class.
    - Exit 3 prints `{"refused": "<word>", "path": <path>|null, "reason": "<word>"|null}`, nothing written, the first that applies: `unit`; `version`; `marker`, `evidence-contract.md` gives no unchecked line; `page-missing`, `page-unreadable`, `page-uncommitted` or `page-id`, `page()`'s; `evidence`, an entry that is no `release-notes.md` with a full commit id, or no entry, or `evidence:` twice; `recorded`, a recorded file this clone cannot read at its commit, `reason` the cause's word; `outline`, a file of the page's evidence that cannot be read as drafts at `--commit`; `nothing`, no draft of the version at `--commit`; and, with `--out`, `unchanged`, no `drafts`, then `edited`, not `own`.
    - Exit 2: it could not run; stdout is empty.
  - `page_marker: true | false`, a top-level field of an apply brief (Task 3).
- **The edges of `stale`**, and no other: `published`, `verified` and, for a *What's new* page alone, `drafted` → `stale`, by a person; `stale` → `verified`, by `/docs-verify`, or a person who checked the page by hand or takes back a mark; `stale` → `drafted`, by `/docs-write` for a *What's new* page, or a person who rewrote a page and leaves its check for later, or takes back the mark of a drafted *What's new* page. No command writes `stale`.
- No command puts the unchecked line on a page while its unit stays `stale`: it is live, and mostly right.
- **The two remedies.** In `DOCS_<RUN>_UNKNOWN_SCHEMA` of `/docs-verify`, `/docs-write`, `/docs-capture` and `/docs-audit`, after `this release reads 1`: ` — update the docs-workflows plugin where a later release wrote the file, or write schema_version: 1 again where a hand edit changed that line`. In `DOCS_<RUN>_EVIDENCE` of the first three, the alternative on a recorded path that is not absolute ends `re-run /docs-workflows:docs-audit --refresh, with $SPECS_PATH set where that path is the specs repository's`.
- Other tracks: nothing of TAIL-G1's files (`cost-`, `feedback-` and `followup-emission.md`, the end-of-run phases); in GIT-G1's (`specs-repo-git.md`, `specs_git_tail.py`) a plainly false sentence only, named in your report.
- No shipped file names a batch or this plan.
- **A self-test case writes no file whose name is not UTF-8, and no two whose names differ only in case**: a Mac takes neither name. It goes into git's index alone, `update-index --add --cacheinfo 100644,<blob>,<path>`, as in `case_folder` of `drift-compare.py` on `main`.
- **The self-tests read commands and references.** Tasks 3, 6 and 7 run the cases that read theirs, once, at the end, never the whole self-test: `python3 -I -B <sdd>/tools/cases.py <the script in your worktree> <case> …`. Of `backlog-lines.py`:
  - all three: `formatter_stops_pinned walk_mend_stops_pinned marker_phrase_pinned top_return_filtered top_return_filter_dir_pinned blank_text_copies_pinned inline_programs_utf8`
  - 3 and 6: `visibility_marker_pinned slot_comment_pinned quotes_settled edit_undo_failed`
  - 3: `export_blob_line_pinned states_definition_pinned`
  - 6: `release_drafts_outline_refused release_drafts_heading_class release_drafts_argv_utf8 page_path_hidden_segment root_form_program`
  - 7: `capture_export_line_pinned capture_image_path_pinned`
  - of `drift-compare.py`, 3: `front_same_as_verify`; 6: `quotes_after_settle`

## Review Focus

1. **A stale page whose walkthrough holds its last walk's answers**: none counts. Task 3, trace row 2.
2. **An image slot that holds a picture of the old screen**: the walk asks nothing, so the run says to look. Task 3.
3. **A *What's new* page a formatter rewrapped, or that lost its last line feed**: never replaced. Task 5, `case_reassemble_refused`.
4. **A reason with a quote, a backslash, ` #`, a control or a bidirectional character**: it reads back. Task 4, `case_report_mark_lines`.
5. **A drafts file that is broken, or that a partial clone lacks**: named, the page still drafted. Task 2, `case_release_drafts_doubtful`.

---

### Task 1: the lifecycle, in the format and the script

**Files:** `scripts/backlog-lines.py`, `references/docs-audit/backlog-format.md`, in one commit: the self-test reads the format.

**Produces:** the flag `--clear-stale-reason`; `AFTER_STALE = ("drafted", "verified", "published")`.

- [ ] **Step 1: the failing cases.**
  - `case_moved_presumed_status_outside_five`, its last check: with no merge base, a base at each of `AFTER_STALE` over a working `stale` is **presumed**, its `why` `merge-base`; `missing` and `captured` stay untold. Today all five are `unreadable` (run).
  - `case_moved_lifecycle_order_pinned`: the table's rows that hold `stale` are the five edges, two of them there today; what it reaches from `stale`, less `stale`, is `AFTER_STALE`.
  - `case_moved_stale_edges`, new, which passes today (run): each edge is named where `main` moved it after HEAD's branch left, and not where HEAD's branch did; nor is the round trip `stale → verified → stale` on `main`, a limit.
  - `case_edit_clear_stale_reason`, new: a plain, a single-quoted and a double-quoted reason, one with `\"`, `\\` and ` #` inside, one with a comment after it, and a CRLF line each become `null`, every other byte kept; an unset or absent one is no refusal; a block under the key refuses, `stale-reason-block` and its line, nothing written.
- [ ] **Step 2: the script.** `_by_order` presumes `AFTER_STALE` over `stale`. The clear is a function of its own, writing null over whatever stands on the line: `_clear` refuses a double-quoted value with a backslash (run). The read-back covers the key.
- [ ] **Step 3: `backlog-format.md`.**
  - §1: in the schema, under `status:`, the comment line `# stale_reason: "…"   # only on a unit marked stale: why, on one line (§3)`; and a `--refresh` preserves it, writing it only where the unit has it.
  - §3's table: `published → stale` and `stale → drafted` reworded to the edges above; three new rows: `verified → stale`, `drafted → stale` (*a* What's new *page alone: its version's drafts changed since it was assembled*), `stale → verified` (**`/docs-verify`, in the commit that holds the resolved page**; or a person).
  - §3's prose: *Five values have a command writing them* stays, `/docs-verify` from `stale` too, and `/docs-write` for a *What's new* page. *No command writes `stale` or moves a unit out of it* ends at *`stale`*. One new paragraph, **A mark carries its reason.**: the key, its form, that a unit holds it once, who writes it, that whoever takes the unit out of `stale` sets it to null in the same edit, and why always to write one: where two branches mark one unit, it makes git stop at the merge, and without it the later mark is lost.
  - §4's `[claims-unresolved]`: the unit *stays at the status it had*. Commit.

### Task 2: every drafts file of a version

**Files:** `scripts/backlog-lines.py`.

**Produces:**
- `--find`, as the Global Constraints give it: with `--title` alone; `--path` may then be left out. `title_index` holds for a body call given the same paths, then `found`.
- `_rd_holding(rows, read, version, room)`, which makes no git call, for `drift-compare.py`: `rows` is `[(path, object id)]`; `read(object id)` gives bytes, or `too-large` or `not-read`; `room` is what `DRAFTS_TOTAL_CAP` leaves. It gives `([(path, bytes, parts)…], doubtful)`, `parts` as `_rd_entry` takes it.

**The rule.** A candidate is a regular file named `release-notes.md` under `specifications/` at `--commit`, in git's order, that no `--path` names.
- One whose bytes are not read is doubtful without the text test: `not-read`, the clone does not give them; `too-large`; `too-large-total`, past `room`, which only a found file uses up.
- One whose bytes do not hold the version's text is passed over.
- One that holds it is found where a heading of the version stands in it, and doubtful, never a refusal, where it cannot be read as a drafts file, by a word of `OUTLINE_REASONS` or `FILE_REASONS`.
- A path outside the release-artifact-path class is counted in `outside`, where its bytes hold the text, and never printed.

A named file refuses as today; a folder git cannot list, as in a clone made without folders, exits 2.

- [ ] **Step 1: the failing cases.** Files A (named, holds 2.4), B (`# 2.4`), C (2.3 alone), D (`# 9.9`, `## Notes`, its text naming 2.4). Today `--find` is a usage error, and `--path` D refuses, `outline`, `section` (run).
  - `case_release_drafts_find`: `found` is [B], `files` [A, B], and C is nowhere; with no `--path`, `found` is [A, B]; a body call given A, B holds both files' drafts, 2.4 at `title_index`.
  - `case_release_drafts_doubtful`: D is doubtful, `section`, exit 0; with 2.4 out of its text, it is not named; a blob the clone lacks is `not-read` and one above 1 MiB `too-large`, 2.4 in it or not; a file passed over uses no `room`; a folder outside the class counts 1.
  - `case_release_drafts_find_args`: `--find` without `--title`, twice, or with `--version-index` exits 2.
- [ ] **Step 2: implement**, the docstring with it. Commit.

### Task 3: `/docs-verify` takes `stale`

**Files:** `commands/docs-verify.md`, `docs/commands/docs-verify.md`, `references/docs-iteration/unit-brief.md`, `references/finish-and-handoff.md` §6.6, `references/docs-audit/evidence-contract.md`. **Consumes:** `edit --clear-stale-reason`.

`<unit status>` is new in *Classes and tests*: `drafted` or `stale`, as test 1 found it.

- [ ] **Step 1: the reproduction.** On a page without the unchecked line, `backlog-run.md` §10.2's program exits 1, so test 5 refuses it; the marker program exits 1 in `remove` mode and 0 in `check` mode (run).
- [ ] **Step 2: phase by phase.**

| Phase | Change |
|---|---|
| Head, `description`, *Two backends* | a `drafted` or `stale` unit; `description` within its 600 characters |
| 1, the `release` refusal | also at `stale`, the whole line then: `DOCS_VERIFY_RELEASE_UNIT: <id> is a What's new page for a release version, which this command does not verify, and it is marked stale — /docs-workflows:docs-write <id> assembles it again from that version's drafts; then verify it by hand, as the documentation route's step 6 says, and move its unit to verified by hand.` |
| 1, test 1 | `drafted` or `stale`; `this command verifies a drafted or a stale unit only`. A `stale` unit's `stale_reason` is absent, unset or on one line; else `DOCS_VERIFY_STATUS` says *put the reason on one line, commit, run again* |
| 1, test 5's marker bullet | for a `stale` unit §10.2's exit is kept as `<marked>`, 0 yes and 1 no, and never refuses |
| 1, the base read | `still holds it as drafted` and `which is not drafted` take `<unit status>`; the presumed line gains, after `<status>, `, a third alternative, `which a stale unit moves on to; the backlog here holds it as stale`, where the base's status is in the lifecycle |
| 1, `--next` | candidates at `drafted` or `stale`, in the one order by priority; the pass-over reason for a presumed base gains `which a stale unit moves on to; this branch holds it at stale`; the rest stands |
| 3 | for a `stale` unit, first: that it is marked stale and why (`stale_reason` as `backlog-run.md` §2 writes free text, or that none was recorded); that the page stands as it is until this branch merges; for a user page, that a filled slot is asked nothing |
| 4 | the status Phase 1 read, not `drafted`; `<marked>` read again |
| 5, 10: every `edit --from drafted --status drafted` | `<unit status>` for both |
| 6, step 3 | the brief's `page_marker` is `true` for a `drafted` unit, else `<marked>` |
| 6, step 6 | the marker program in `remove` mode where `page_marker` is true, else in `check` mode; exit 1 ends the unit as today |
| 10, step 2 | `edit --from <unit status> --status verified`, `--clear-stale-reason` with it for a `stale` unit; its refusal `stale-reason-block` is a unit-level end with test 1's remedy, a walk's answers recorded |
| 12, *Unit* and *Next step* | for a `stale` unit that committed: `Where this page was live, set its unit to published again once this branch is merged and deployed.`; for a user page, that its evidence `ref`s were not advanced, and each image a slot already held, to replace by hand where it shows the old screen |
| everywhere else | `the unit stays drafted` becomes `the unit stays as it was` |

- [ ] **Step 3: what a run that ends half way leaves**, in *Units and their ends*: the status and the reason stand until the verify commit, which alone changes either; the unresolved exit adds `claims-unresolved` to a unit that stays `stale`; the page is restored.
- [ ] **Step 4: the references.** `unit-brief.md` §2.1 gives `page_marker`, and §3.4's *Entry validation* asks for the unchecked line only where it is `true`, and blocks where the field is absent; §1's list is re-read. `finish-and-handoff.md` §6.6: *left it `drafted`* and *still `drafted`* become *left it as it was*. `evidence-contract.md`: `/docs-verify` tests a drafted page for the unchecked line.
- [ ] **Step 5: the two remedies; and the page**: who runs it, the selectors, what it needs, the failure modes, and a limit on filled slots.
- [ ] **Step 6: the trace**, once Task 1 is in this worktree, each call from the file: (1) a stale engineering page to `verified`, its reason null, one commit; (2) a stale user page whose walkthrough holds confirmed results behind the old stamp: none counts; (3) one left with the unchecked line on it: removed; (4) one with a claim marker left in its text: ended, page, unit and reason as they were; (5) the unresolved exit; (6) a refused verify commit; (7) `verified` on the default branch, with and without a merge base; (8) a *What's new* page at `stale`. Commit.

### Task 4: the report: the mark to paste, and *What's new* pages

**Files:** `scripts/drift-compare.py`. **Consumes:** `BL._rd_holding`, `BL._rd_content`, `BL._rd_entry`, `BL.DRAFTS_TOTAL_CAP`, `BL.DRAFTS_FILE_CAP`, `BL._release_path`, `BL._rp_marker`, `BL.VISIBILITY_MARKER`.

**Produces**, in the docstring:
- *A What's new page* is a unit's whose surface's `kind` is `release`; its *version* is that surface's `title`, which `_surfaces` gives now, in `backlog-run.md` §3's `VERSION` class and not `Unreleased` in any case.
- `pages` and `compare` look at the finished pages **and at a *What's new* page at `drafted`**. A new key beside `finished`, `drafted_release`, counts these, whose ids are not in `other_status`. `specs` is true for any *What's new* page too. A row gains `blocked`, true where the unit's `blocked_by` is neither unset nor `[]`, and `reason_line`, true where it holds a `stale_reason:` line.
- `drafts_of(repo, version, entries, commit)`, for `reassemble` too: the body its entries' recorded commits assemble; the body `commit` assembles, from the same paths in the page's order and then the found; and what differs. Each file is read by the object id a tree gives; one whose two ids are equal is opened only where another file differs, for `own`.
- Such a page's row has `drafts` and `own` too. `what` is `new` for a file the evidence does not name, `gone` for one that holds no draft of the version any more, else `changed`, also where it held none then. `from` is the entry's `ref`, and a new file's the first entry's.

**The rules.** A file differs by what `_rd_entry` makes of it alone at each commit, so another version reworded there is no change (run). The body is what follows the frontmatter less, in this order, blank lines, `BL.VISIBILITY_MARKER`, blank lines, the unchecked line (`BL._rp_marker()`) where it stands, and blank lines.

A *What's new* page's state is the first of: `unread`; `not-compared`; `no-evidence`; `drafts`, a new state, something differs; `part`; the two *unchanged*. No reader takes it and the cap of 20 passes it over. New words of `SAYS`, in place of `release-page`, the last two in `PART`:

| Word | Sentence |
|---|---|
| `version` | `its surface's title is no release version` |
| `not-drafts` | `{path}: a What's new page rests on release-notes.md files alone` |
| `drafts-form` | `{repo}: {path} cannot be read as release notes ({reason}) at commit {at}` |
| `drafts-doubtful` | `{path} holds the text {version} and cannot be read as release notes ({reason}), so a draft may be missing here` |
| `drafts-unread`, at an unread reason | `{path} could not be read in this clone ({reason}), so a draft of {version} may be missing here` |

An entry's other causes are an `ard.md`'s: `form`, the specs words, `no-commit`, `no-answer`, `older`, `unreadable`, `no-file`, `link`, `absent-then`; and `contents`, with its fetch command, where the clone lacks the blob of a file the evidence names, which puts the page at `unread`.

**The report.** The group stands after *Needs a look*; its count reads `1 What's new page whose drafts changed`, `2 What's new pages whose …`:

```
What's new pages whose drafts changed
  U-020  docs/whats-new/v2/2.4.md  priority 3, published; specifications/PRD-7/release-notes.md changed, specifications/PRD-9/release-notes.md new
    to mark it, in place of its status: line:
      status: stale
      stale_reason: "published; specifications/PRD-7/release-notes.md 3f6c2a7..9b1d0e4; its drafts changed (and 1 more)"
  U-023  docs/whats-new/v2/2.3.md  priority 3, drafted; specifications/PRD-7/release-notes.md changed; edited since it was assembled: put the changes on it by hand
```

- Where `reason_line` is true, the lead reads `to mark it, in place of its status: and stale_reason: lines:`.
- A page that is not `own` gets no mark, and the specs repository's commit joins the report's last lines, for a person to set. A blocked page of either group says `blocked` after its status: no command takes it.
- Each page of *Needs a look* has the same three lines after its findings. The reason takes the first finding, or changed file; more add ` (and <n> more)` inside the quotes. In it each character of `ODD_RE`, U+FFFE and U+FFFF becomes a space, then a run of blanks one, the sentence is cut after 120 characters with an ellipsis, and `\` and `"` are written `\\` and `\"`.
- The first line: `26 finished pages and 1 drafted What's new page`, where there is one.

- [ ] **Step 1: the failing cases.**
  - `case_release_compared`: a page of 2.4 resting on A. A's 2.3 part reworded: unchanged. Its 2.4 part: `drafts`, A changed. `# 2.4` added to B, which the page does not name: B new. The heading gone from A: A gone. A clone not fetched: *unchanged as last fetched*. Today each is `not-compared`, `release-page`.
  - `case_release_own`: as `release-page` wrote it; with `unit:` added; without the unchecked line; an internal page: all `own`. A word edited, a paragraph above the first section, the last line feed gone: not.
  - `case_release_states`: each new word, each specs word, `absent-then`, and `contents`, whose command, run, cures it.
  - `case_pages_drafted_release`: a drafted *What's new* page is looked at, a drafted how-to is not, also by `--id`; a blocked unit.
  - `case_report_mark_lines`: the lines above, whole; and, for the hostile sentences of `case_report_hostile_text`, both lines pasted into a unit, one that holds `stale_reason: null` too, each by its lead, give a backlog `BL.read_shape` takes, whose reason `BL._yaml_text` reads back.
  - `REPORT`, `case_specs_states` and `case_docstring_words` follow.
- [ ] **Step 2: implement.** Commit.

### Task 5: `reassemble`

**Files:** `scripts/drift-compare.py`.

**Produces:** `reassemble`, whole as the Global Constraints give it; `--review-by` and `--out` go together.

With `--out` it writes the new page there, created exclusively, mode 0600, through no link: the page's own frontmatter lines, but `evidence:`, one `{ kind: artifact, path, ref }` for each of `files`, `ref` being `--commit`, and `review_by:`, the date, added last where the page has none; `---`; a blank line; `BL.VISIBILITY_MARKER` and a blank line where the page has it; the unchecked line, `BL._rp_marker()`; a blank line; the body. All is written as `release-page` writes it.

- [ ] **Step 1: the failing cases.** `case_reassemble_says`: the object, for a file changed and one new. `case_reassemble_writes`: an edited title and `tags:`, and `unit:`, stand byte for byte; `evidence` holds both files at the new commit; the body is what `release-drafts --version-index` writes for them; the unchecked line stands once, on a page that had lost it too; an internal page. `case_reassemble_refused`: each word, and `edited` for a page rewrapped and for one that lost its last line feed. `case_reassemble_writes_nothing_else`: not in a repository, nor over an `--out` that exists.
- [ ] **Step 2: implement**; the docstring's *copies alone writes* follows. Commit.

### Task 6: `/docs-write`: every drafts file, and a stale *What's new* page

**Files:** `commands/docs-write.md`, `docs/commands/docs-write.md`, `references/docs-iteration/backlog-run.md`, `references/finish-and-handoff.md` §6.4. **Consumes:** `--find` and `reassemble`.

- [ ] **Step 1: every drafts file.** In *A `release` unit*:
  - Step 3's call gains `--find`. A surface that names no drafts file is no refusal any more: the call has no `--path`.
  - Step 4's program takes `found`, `doubtful` and `outside`: each path of `found`, no argument, and of `doubtful` in the release-artifact-path class by `backlog-run.md` §3's expression; `files` within the arguments and `found`, all of `found` in it; each `reason` in `[a-z][a-z-]*`; `outside` a whole number. Its two lines on `outline` and `file` stay byte for byte, as pinned.
  - Phase 5's body call and its program take the same paths, then `found`; `release-page` takes `files`, the found ones among them.
  - The release clause says `<path> — which the backlog does not name for this version` beside each found file; after the absent and lacking files, `its drafts are left out; once they are on the default branch, mark the unit stale and run /docs-write <id>`; and, for ten doubtful files at most and the count of the rest, `<path> holds the text <version> and could not be read as release notes (<reason>): a draft of it there is left out.`, or, at an unread reason, `<path> could not be read in this clone (<reason>): a draft of <version> there is left out.` For `not-read` that adds the `cat-file -e` command `DOCS_WRITE_RELEASE_READ` gives; that stop's own cure gains first `git -C "$SPECS_PATH" ls-tree -r -t '<the held commit>' -- specifications >/dev/null`, which fetches the folders.
  - `DOCS_WRITE_RELEASE_SOURCE`'s last alternative becomes `no drafts file there holds the version`.
- [ ] **Step 2: a stale *What's new* page.** By its id only, never by `--next` or `--batch`.
  - **Test 1** takes `stale` for a `release` unit. Its line: `this command drafts a missing or captured unit, and assembles a stale What's new page again, by its id[ — a stale page is checked again by /docs-workflows:docs-verify <id> | — mark it stale first, as the documentation route's step 8 says]`, the first for any other `stale` unit, the second for a `release` unit past `captured`.
  - Tests 2 and 4 to 8 stand. **Test 3** holds every page but the unit's own, whose tag `reassemble` tests. **The base read** says `<missing | captured | stale>`; the presumed line gains, after `<status>, `, the alternative `which a stale unit moves on to; the backlog here holds it as stale`, where the base's status is in the lifecycle.
  - **Test 9** takes *A `release` unit*'s steps 1 and 2 and the held commit of step 3; then `reassemble` without `--out`, in place of the rest. Its print holds no draft's text, and no program reads it. Exit 2, or no such object, is `DOCS_WRITE_RELEASE_READ`, that call named. Exit 3 or a state below stops the run by one line, `DOCS_WRITE_RELEASE_AGAIN: <id>'s page is not assembled again — <reason>`:

| Where | Reason and remedy |
|---|---|
| no `drafts` | `that version's drafts have not changed: where one is wrong, correct it in the specs repository, merge it and run again; where the mark was a mistake, set the unit back to verified, or to drafted where it was never verified, with stale_reason: null` |
| not `own` | `somebody has edited its text, and this command never overwrites that. Since it was assembled: <each path — changed, new or gone>. Put those changes on it by hand, set each evidence entry's ref to <commit>, with an entry for each new file and none for one gone, then set the unit to drafted, with the unchecked line put back, or to verified once you have checked the page, with stale_reason: null` |
| `recorded` | `this clone cannot read <path> at its recorded commit: fetch that commit and run again, or correct the page by hand, as the documentation route's step 8 says` |
| `nothing` | `the default branch holds no draft of the version any more: what becomes of the page is yours to decide` |
| `outline` | `<path> cannot be read as release notes (<reason>) at the specs default branch: correct it there, merge it and run again` |
| `evidence` | `its evidence is out of form: give it one entry for each release-notes.md, with a full commit id, commit and run again` |
| `page-missing`, `page-id` | `no file stands at its page_path: put it back, or correct the path`; `it does not carry unit: <id>: put that line back`; each ends `, commit, and run again` |
| `page-uncommitted` | `it has changes not committed: commit them, or discard them, and run again` |
| `page-unreadable` | `it could not be read, or git did not answer for it: run git status in this repository, then run again` |
| `marker` | `the plugin's evidence-contract reference gives no unchecked line: update the plugin` |
| `unit`, `version`, which earlier tests passed | `the backlog changed while this run read it: run again` |

  - **Phase 2** places nothing. The consent gives the mark's reason, `drafts`, the files, counts and keys read, that the frontmatter stays but for `evidence` and `review_by`, and that the page takes the unchecked line, its unit `drafted`. Choices: `["Assemble it again (Recommended)", "Cancel"]`.
  - **Phase 3's re-check**: the unit at `stale`, `page_sha256` the one shown.
  - **Phase 5**: the page's copy (*Copies*); `reassemble` with `--out '<scratch>/<unit id>/release-page.md'` at the held commit, its object equal to Phase 1's but for `sha256`; §6.4 step 4's tests on the page's path; the page test, against `page_sha256`; `command cp --` of the file over the page; the release tests, against `sha256`. Each failure is a unit-level end.
  - **Phases 6 to 8** as for any `release` unit, nothing regenerated. **Phase 9** writes no `unit:` line, which the page has; `edit --from stale --status drafted --clear-stale-reason`; one commit, the page and the backlog; no `Hub:` line.
  - **`finish-and-handoff.md` §6.4**: for a stale *What's new* page, `/docs-write` hands the page as `/docs-verify` does: among the edited paths, and, as it stands where it differs from the run's copy, among the created, so that step 3 moves it before step 4 restores that copy. Step 1 removes no `unit:` line there: the run wrote none. *A page `/docs-write` wrote that did not commit carries none* narrows to a page the run created.
  - *Units and their ends*, the invariants, the report's *Units* line and the `description`, at 598 of its 600 characters, follow.
- [ ] **Step 3: `backlog-run.md`** §3's release form, §5 steps 1 and 3 and §8: for a `release` unit, every drafts file at the held commit that holds the version is read. And the two remedies.
- [ ] **Step 4: the page**: the selectors, the consent, the failure modes, and two limits now false: *no command drafts a drafted page again*, *a drafts file the backlog does not name is not read*.
- [ ] **Step 5: the trace**, once Task 5 is merged, each call from the file: a missing unit with a file the backlog does not name, and one with a broken file elsewhere; a stale page from mark to commit; each row of the table; a page edited between the consent and the copy; a build that fails after the copy: the page is byte for byte the committed one, the assembled one under `unfinished/`. Commit.

### Task 7: `/docs-drift`'s command, the route and the backlog page

**Files:** `docs-drift.md` and `docs-audit.md`, in `commands/` and `docs/commands/`; `commands/docs-capture.md`, `docs/docs-workflow.md`, `docs/reference/docs-backlog.md`. **Consumes:** Task 4's words and report, from `drift-compare.py`'s docstring.

- [ ] **Step 1: `commands/docs-drift.md`.** The head: also a drafted *What's new* page. `DOCS_DRIFT_NOT_FINISHED`: `drafted` names `/docs-verify` alone, `stale` reads `/docs-workflows:docs-verify <id> checks it again; a release version's What's new page, /docs-workflows:docs-write <id> assembles again`. Phase 2 step 4: a *What's new* page needs the specs repository too. *Next step*, for a wrong page: paste the report's two lines, on a user page set the `ref`s in the same commit, and run `/docs-verify <id>`, or `/docs-write <id>` for a *What's new* page; the coverage figures wait for the next refresh. The clause *a `verified` page is published before a word of it changes* goes.
- [ ] **Step 2: its page**: *Who runs it*, *What it needs*, the Phases table, `DOCS_DRIFT_NOT_FINISHED`, *See also*; the sample report, the groups, *What to do with a page that needs a look*, with *blocked* and the coverage figures' wait, and *Limits*.
- [ ] **Step 3: step 8 of `docs/docs-workflow.md`.** In place of its list by status, what to do with a page that is not right:
  - **Mark it.** In the backlog, `status: stale`, and under it `stale_reason:` in double quotes: the two lines the report prints, or a few words of your own. Where the unit already has a `stale_reason:` line, replace it: the key twice puts the whole backlog out of shape, and so can a colon outside quotes. Always give a reason: it makes git stop where two branches mark one page.
  - **A user page**: in the same commit set the `ref` of each entry the report names to the full commit its last lines give, path and `ref` together where the path is gone, or every run reads the page again. **An engineering page**: correct only an entry whose path is gone; `/docs-verify` compares with the `ref`s, then sets them.
  - **Then** `/docs-verify <id>`, step 6. It asks nothing for a slot that holds an image: look at each yourself. Where the page was live, set the unit to `published` once the branch ships.
  - **A *What's new* page**: `/docs-write <id>`, which replaces an unedited page and names what to add to an edited one; then step 6 by hand.
  - **By hand instead**: mark it in the commit that corrects the page, check every claim as step 6 says, then `verified`, with `stale_reason: null`. To leave the check for later, `drafted`, with the unchecked line put back. **Marked by mistake**: back to `verified`, or `drafted` for a page nobody has checked, the reason null.
  - What it says of `review_by`, a `drafted` page and one still right stays; the coverage figures wait for the next refresh.

  In the same file: the diagram's `ROT` node and edge (*mark it stale — verify it again*); step 4's *What's new* paragraph, on a later draft and on a file the audit has not named; step 6, which takes a `stale` unit too; the opening, on what step 8 only lists.
- [ ] **Step 4: `docs/reference/docs-backlog.md`.** Three more arrows, by the edges; ten of fourteen have a command, counted again; `stale_reason` in the table of blocks and under the diagram; the sentence on no arrow from `verified` to `stale` goes.
- [ ] **Step 5:** `docs-audit.md` Phase 5 step 3 and its page keep a unit's `stale_reason`; the first alternative of its `DOCS_AUDIT_UNKNOWN_SCHEMA` takes the schema's remedy. `docs-capture.md` takes both. Commit.

### Task 8: the sweep

**Files:** `.claude/rules/docs-workflows*.md`, `docs/maintainers/rationale.md`, all of `plugins/docs-workflows/`, two texts of `workflows-core`.

- [ ] **Step 1: by subject**, over `.claude/rules/claim-sweep.md` refinement 4's scope: `stale`; `drafted` beside `/docs-verify`; *publish* beside a wrong page; *drafts a page twice*; *What's new* beside `/docs-drift` and `/docs-audit --refresh`; *the drafts files* beside `/docs-write`; `release-notes.md` beside *read on the default branch*; *no command* and *the only* beside a status; `unchecked line` and *page-level marker* beside `/docs-verify`. In `workflows-core`: `docs/family-map.md`'s paragraph that opens *The audit backlog's units*, on what `/docs-verify` and `/docs-write` take and what *is manual too*; and `references/phase-handoff.md`, on who reads which `release-notes.md` on the default branch, whose copies `scripts/reference-parts.py generate` writes. Name any other false one.
- [ ] **Step 2: the rules files**, each under 20,000 characters: in `docs-workflows-backlog.md`, at 19,814, and `-map.md`, at 19,622, text is replaced, and a new rule goes to `-2.md`. The invariant on the specs documents widens, as approved: for a `release` unit, every `release-notes.md` at `<default-ref>` that holds its version. `/docs-verify`'s move, from `stale` too. `/docs-drift`'s program: `reassemble` writes its `--out` alone, and an edited page is never replaced. The three commands' map lines. Reasons go to `rationale.md`.
- [ ] **Step 3: the pages** the sweep finds. Commit.
- [ ] **Step 4: the whole loop, on scratch, the lanes merged**, for an engineering page, a user page and a *What's new* page: `report`; its two lines pasted and committed; `/docs-verify`'s or `/docs-write`'s calls to the commit, the reason null; merged; and the next `compare` finds each unchanged. Then the eight gates.

### Task 9: the release

- [ ] **Step 1: the registers.** `to-fix.md`: delete VERIFIED-NO-DRAFTED, RELEASE-PAGE-STALE, RELEASE-EVIDENCE-STALE, SCHEMA-NO-REMEDY and RELATIVE-SPECS-REMEDY, and correct the paragraph that names the first. Log what was found and left, two round trips among it: a mark's on the default branch; and a `drafted` *What's new* page assembled again on one branch and verified by hand on another, where, with `stale_reason: null` on the unit before, the merge is clean (run) and the page `verified` with drafts nobody checked. The feature-gaps review's DOC-D-G2 row: shipped.
- [ ] **Step 2: live checks**, a section of `to-test-on-real-project.md`: a published user page, from the report's lines to a quiet next run; an engineering page the same; a *What's new* page whose version gains a draft in a second PRD folder, and again once edited; the second round trip above; two branches marking one page, merged; an older plugin beside a marked page.
- [ ] **Step 3: the release**: `docs-workflows` a minor, `workflows-core` a patch, each the next free above `origin/main` as the controller fetches it then, dated the landing day. The first's changelog leads with *update on every machine that works on your documentation repository*: an older version refuses a page marked `stale`, and its refresh can drop the reason. The coupling bullet says the same, and that an older `workflows-core` lags in two texts alone; at 19,385 characters, that file's oldest bullets go.
- [ ] **Step 4: after the whole-branch review and its fix wave**, `docs/superpowers/verification/2026-12-23-docs-drift-batch2-3.md`, measured on the tree being verified.
