# Epic coverage (shared reference)

**The one authority** for which Epic of a PRD takes which requirement, and for `_coverage.md`, the table that says so. Consumers: `/product-workflows:epics`, and `/product-workflows:specify` on one Epic, which reads what `waiting` holds for it (§3, §4); `/workflows-core:epic-report` names the requirements without an Epic, beside each the Epic that the table says is still to take it, where it says one, and those of which an Epic has still to take its part, as `scripts/epic-needs.py` works them out. `scripts/epic-coverage.py` reads, compares and writes; it judges nothing. Whether a requirement fits an Epic, and whether a gap matters, is the caller's to say. A run used to build all three by hand: with several hundred requirements it wrote programs of its own for it, whose first versions missed replaced items and use cases, and two runs on one PRD left a table that conflicted.

Every `--out` file is a temporary file of the caller's (`workflows-core:run-flags` §7). A path stands in single quotes, each `'` it holds written `'\''`. **Exit 2 means that nothing was read or written**, and stderr says why in one line: correct the call and make it once more; where it exits 2 again, the caller says that line and stops, save at `write-table`: there it leaves the table as it stands, names the line in its report, and takes the `uncovered` of a `compare-covers` made then in place of `unowned`.

## 1. What is a requirement, and who takes it

- **A requirement** is a live `[US#n]`, `[AC#n]`, `[SM#n]`, `[SMC#n]`, `[UC#n]` or `[FR#n]` of the PRD (`workflows-core:prd-format` § Changing a requirement) and, where the PRD folder has a `specification.md`, a live story `[Uxx]` of it and each live criterion `[Uxx/ACxx]` under one. One marked `Superseded by` or `Withdrawn` is none, and a test case is none. Where an id opens several places of the PRD, the requirement is the one in a section of requirements (stories, criteria, requirements, metrics or use cases), else one outside: the first heading there, else the first list item, else a table's row. Its text and its mark are read there alone.
- **An Epic takes** each id its `## Covers` names, and each criterion of a specification's story it names there while naming none of that story's criteria. **A specification's story** is taken by each Epic that takes a criterion of it: its criteria's rows show what is left.
- **An Epic whose ids cannot be told takes nothing**, and is named with the reason: no key, no `## Covers`, a set taken in words such as *all except*, or an id in a form that cannot be read, such as a range, with its line. Only the `## Covers` is read: what another section says of a requirement is no claim to it.

## 2. `_coverage.md`

It stands beside the `prd.md`: a roll-up line, its source, and one table headed `| Req | Type | Text (short) | Covered by | Status |`, one row per requirement. *Covered by* holds, separated by `; `:

- each Epic that takes the requirement, with `(new)`, `(refined)` or `(exist)`, what it was to the run that last changed its place in the row, and any words a run wrote around it;
- `to add by refining <KEY>`, with any words after it: an Epic that still has to take the requirement, or its part of it;
- any other words, somebody's note. A key inside one is a word of it.

**A row is covered (`✅`) where an Epic takes it and nothing in it is still to add; else it is a `❌ gap`.** So a requirement that two Epics each build a part of stays a gap until both have it. Words beside a gap may say that a part of it is left, so such a row stays open when an Epic takes it, until `--settled` ends it. The roll-up is `READY` with no gap, else `NEEDS WORK`; `NOT READY`, a person's judgement that a gap is fundamental, stands until the last gap closes.

**A row nobody changed keeps its bytes, and so does every line around the table**: notes belong there. Nobody edits a row by hand, a run included: change an Epic's `## Covers`, or say who has to take the requirement (`--later`) or that nothing of it is left (`--settled`), and write the table again. **The one exception is a table the script refuses**, exit 2: a second table of this kind, a column more or less, a second row for one id, a row that opens with none or stands apart from the table, the mark of a merge conflict. It names the line, writes nothing, and a person puts that line right.

## 3. Entry point: `take-inventory`

`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/epic-coverage.py" inventory --prd '<prd.md>' [--spec '<specification.md>'] --out '<file>'`

`<file>` then holds `source`; `requirements`, each `{id, type, title, text}`, in the documents' order; `replaced`, each id that binds nothing any more with the live one at the end of its replacements, or `null`; and `unplaced`, each id the PRD names that opens no requirement this can read. Types: `story`, `criterion`, `metric`, `use-case`, `functional`, `spec-story`, `spec-criterion`.

## 4. Entry point: `compare-covers`

`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/epic-coverage.py" compare --dir '<PRD folder>' --inventory '<file>' --out '<other file>'`

It holds `epics`, each `{key, title, path, criteria, stories, covers, kept_whole, unreadable}`, the first two counts being the top-level items under `## Acceptance criteria` and `## Suggested stories`; `uncovered`, the ids no Epic takes; `waiting`, per Epic, each id whose row says that it still has to take its part, while another Epic takes the rest; `replaced`, per Epic, each id its `## Covers` names that binds nothing any more, with what replaces it; `unknown`, per Epic, each id neither document ever held; `table`, why the table that stands there cannot be read, else `null`, `waiting` then being empty; and `counts`. It reads the working tree, and passes over a folder whose name is outside `workflows-core:addressing` §2's class.

## 5. Entry point: `write-table`

`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/epic-coverage.py" write --dir '<PRD folder>' --inventory '<file>' --key <PRD-KEY> [--new <KEY>]… [--refined <KEY>]… [--later '[<ID>]=<KEY>']… [--settled '[<ID>]']… [--settled-file '<list>'] --out '<other file>'`

`--new` and `--refined` name every Epic the run has written so far, on every call of the run; `--later` names, once, an Epic that still has to take a requirement or its part; `--settled`, once, a requirement an Epic of the run now takes whole, and takes out of its row whatever said that something is left; where none of them takes it, nothing is taken out, and the id stands under `not_settled`. **More than five such ids go into a file**, one on each line, in brackets, that `--settled-file` names, a temporary file as an `--out` one is: a run that rebuilt a PRD's Epics had 67 to pass. **Neither flag, nor `--later`, is given again on a later call of the run**: what they changed stands in the table, and given again beside `--onto` it would also take out what another run has left open since (§6). A line that is no live requirement's id is refused, exit 2. An Epic `--later` names that takes the requirement already stands under `not_later`, and nothing waits for it. It writes `_coverage.md` and says in `<other file>`: `roll_up` and `counts`, from which every number the caller prints is taken; `changed`, `added` and `dropped`; `gaps`, per Epic that still has to take them; `gone`, the same for a key no Epic has any more; `unowned`, the gaps no Epic is named for; `kept_gap`, rows left open in words; `removed`, per row, the words that went with an Epic, with a part now taken or by `--settled`; `laid_on` and `newer` (§6); and `unreadable`.

## 6. Two runs on one PRD

Both write this table, so before its handoff a run makes `write-table` once more with `--specs "$SPECS_PATH" --onto '<default-ref>'`, `<default-ref>` just fetched, always and in the same words: the script tells by git whether another run has changed the table since this branch left the default one. Where none has, it changes nothing it would not change without `--onto`. Where one has, `laid_on` is true: it takes that table and lays on it what this run did since, its rows, the notes in them and the lines around the table, and what it took out stays out; it reads each Epic only the other run changed as the default branch holds it, one that run took away included; and it keeps the rows of requirements a newer PRD brought, `newer`. It writes nothing, exit 2, in a clone that lacks the commit the two share, and says how to fetch it; where two runs gave one key to an Epic each, and names both folders; and where the PRD's folder was renamed or taken away on the default branch.

**The merge can show a conflict in the file all the same**, since the branch was cut before the other run's table landed. Then this branch's side, whole, is the right one: it holds both runs' rows. A conflict between two tables neither of which was laid on the other is settled so: take either side whole, bring the branch up to date, and write the table again.
