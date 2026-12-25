# Epic coverage (shared reference)

**The one authority** for which Epic of a PRD takes which requirement, and for `_coverage.md`, the table that says so. Consumer: `/product-workflows:epics`. `scripts/epic-coverage.py` reads, compares and writes; it judges nothing. Whether a requirement fits an Epic, and whether a gap matters, is the caller's to say. A run used to build all three by hand: with several hundred requirements it wrote programs of its own for it, whose first versions missed replaced items and use cases, and two runs on one PRD left a table that conflicted.

Every `--out` file is a temporary file of the caller's (`workflows-core:run-flags` §7). A path stands in single quotes, each `'` it holds written `'\''`. **Exit 2 means that nothing was read or written**, and stderr says why in one line: correct the call and make it once more; where it exits 2 again, the caller says that line and stops, save at `write-table`, where it leaves the table as it stands and names the line in its report.

## 1. What is a requirement, and who takes it

- **A requirement** is a live `[US#n]`, `[AC#n]`, `[SM#n]`, `[SMC#n]`, `[UC#n]` or `[FR#n]` of the PRD (`workflows-core:prd-format` § Changing a requirement) and, where the PRD folder has a `specification.md`, a live story `[Uxx]` of it and each live criterion `[Uxx/ACxx]` under one. One marked `Superseded by` or `Withdrawn` is none, and a test case is none.
- **An Epic takes** each id its `## Covers` names, and each criterion of a specification's story it names there while naming none of that story's criteria. **A specification's story** is taken by each Epic that takes a criterion of it: its criteria's rows show what is left.
- **An Epic whose ids cannot be told takes nothing**, and is named with the reason: no key, no `## Covers`, or an id in a form that cannot be read, such as a range, with its line.

## 2. `_coverage.md`

It stands beside the `prd.md`, one row per requirement: `| Req | Type | Text (short) | Covered by | Status |`, the roll-up line and its source above. *Covered by* holds, separated by `; `:

- each Epic that takes the requirement, with `(new)`, `(refined)` or `(exist)`, what it was to the run that last changed its place in the row, and any words a run wrote around it;
- `to add by refining <KEY>`, with any words after it: an Epic that still has to take the requirement, or its part of it.

**A row is covered (`✅`) where an Epic takes it and nothing in it is still to add; else it is a `❌ gap`.** So a requirement that two Epics each build a part of stays a gap until both have it. The roll-up is `READY` with no gap, else `NEEDS WORK`; `NOT READY`, a person's judgement that a gap is fundamental, stands until the last gap closes. **A row nobody changed keeps its bytes, and so does the text around the table**, whoever wrote it: notes belong there.

Nobody edits a row by hand, a run included: change an Epic's `## Covers`, or name who has to take the requirement (`--later`), and write the table again.

## 3. Entry point: `take-inventory`

`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/epic-coverage.py" inventory --prd '<prd.md>' [--spec '<specification.md>'] --out '<file>'`

`<file>` then holds `source`; `requirements`, each `{id, type, title, text}`, in the documents' order; and `replaced`, each id that binds nothing any more with the one that replaces it, or `null`. Types: `story`, `criterion`, `metric`, `use-case`, `functional`, `spec-story`, `spec-criterion`.

## 4. Entry point: `compare-covers`

`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/epic-coverage.py" compare --dir '<PRD folder>' --inventory '<file>' --out '<other file>'`

It holds `epics`, each `{key, title, path, criteria, stories, covers, kept_whole, unreadable}`, the first two counts being the top-level items under `## Acceptance criteria` and `## Suggested stories`; `uncovered`, the ids no Epic takes; `replaced`, per Epic, each id its `## Covers` names that binds nothing any more, with what replaces it; `unknown`, per Epic, each id neither document ever held; and `counts`. It reads the working tree, and passes over a folder whose name is outside `workflows-core:addressing` §2's class.

## 5. Entry point: `write-table`

`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/epic-coverage.py" write --dir '<PRD folder>' --inventory '<file>' --key <PRD-KEY> [--new <KEY>]… [--refined <KEY>]… [--later '[<ID>]=<KEY>']… --out '<other file>'`

`--new` and `--refined` name every Epic the run has written so far, on every call of the run; `--later` each requirement the run leaves to another Epic, once. It writes `_coverage.md` and says in `<other file>`: `counts`, from which every number the caller prints is taken; `changed`, `added` and `dropped`; `gaps`, per Epic that still has to take them, and `unowned`, the gaps nobody is named for; `kept_gap`, rows an Epic takes that a run left open in words of its own, which stay open; and `unreadable`.

## 6. Two runs on one PRD

Both write this table, so before its handoff a run makes `write-table` once more with `--specs "$SPECS_PATH" --onto '<default-ref>'`, `<default-ref>` just fetched, always and in the same words: the script tells by git whether another run has changed the table since this branch left the default one. Where one has, it takes that table, lays this run's rows on it, keeps the notes of both, and reads each Epic only the other run changed as the default branch holds it; where none has, it changes nothing. **A merge conflict in the file is settled the same way**: take either side whole, bring the branch up to date, and write the table again.
