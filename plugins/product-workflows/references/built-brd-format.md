# A BRD put together from a customer's files

`/product-workflows:brd-build` puts one markdown BRD together from the files a customer sent. This file fixes what it writes and the choice it writes it from. `scripts/brd-sources.py` writes and checks all of it; its docstring is the contract of the calls. How `/brd-intake` reads such a BRD is `brd-format.md` §2.4.

**An agent chooses passages by number, and the program copies them.** No agent and no orchestrator types a requirement. A text no program can read off a file is transcribed by `page-transcriber`, marked, and shown to the person before the BRD counts as done.

## 1. What is written

Into `<BRD-dir>/brd/build/`, all of it fit for the customer to read: no command, agent or plugin is named in it, and no numbering of this plugin's.

| File | Holds |
|---|---|
| `brd.md` | the BRD, which `/brd-intake` takes and which reaches the customer with the package |
| `sources.md` | the record: each file with its date, size and hash, what each is used for, what was asked and answered, and what became of every passage: of one quoted only in part, the sentences that are not quoted, and of a scope item, its whole row and how many requirements name it |
| `pictures/` | the pictures `brd.md` shows, named after their places |
| `originals/` | the files the plan says to keep; none by default, since a contract can hold signatures and bank details |

**`brd.md` links nothing but its pictures.** It never links or names `sources.md` or `originals/`: `/brd-intake` follows links, and would take what it finds there for the customer's requirements.

## 2. The marker

The first lines of `brd.md`, by which every reader knows such a BRD. A document without `put_together_from:` in its frontmatter is not one.

```yaml
---
put_together_from: "documents of the customer"
context_line: "Context, not a requirement"
no_requirements_under:
  - "Where your documents differ"
  - "Out of scope"
  - "Not taken over"
scope_groups:
  - "Must have"
  - "Good to have"
---
```

`scope_groups` stands only where a requirement has a group. The values of all but the first are in the language of the documents. The block names no program, no date and no hash, so that the same choice gives the same bytes: a changed byte makes `/brd-intake` take the document for a new version.

## 3. A requirement

```markdown
- **BK-04** `[Must have · 1.03 · Annex 1, p. 7]` A member can hold at most three bookings at a time.
  - *Context, not a requirement (Requirements v1, p. 12):* "Management asked for this limit after members blocked the lathe for weeks."
  - ![Annex 1, p. 7, picture 1](pictures/annex-1-p-7-picture-1.png)
```

- **The number** is the customer's own. A requirement without one gets none.
- **The bracket** is no part of the requirement: its scope group, the number of its scope item, and its place. A requirement torn over two passages names both places. *Read from a picture*, *our wording* and *in none of your documents* stand there where they apply.
- **The text** is the customer's, word for word. `…` between two blanks stands where sentences were left out between two others.
- **A place** is a page in a PDF, a sheet and its row in a workbook, and in a Word or text file the heading it stands under with its paragraph or line, counted from the start of the file.

**What stands under the headings of `no_requirements_under`, and each line that opens with `context_line`, is no requirement.** *Where your documents differ* says which text counts and why, or asks the customer. *Out of scope* gives each item with what is done instead; where that is something to build, it stands above as a requirement too. *Not taken over* sums up what the BRD leaves out.

## 4. The choice

One JSON object. `gather` puts it together from the agents' results and the changes of §6; nobody types it. Every passage of a file used for scope, for what is out of scope or for requirements has exactly one fate: in `take`, in `out`, in `leave`, or named by the `scope` of a requirement. **One row can be two**: what it puts out of scope stands in `out`, and what another of its cells says is done instead, where that is something to build, in `take`. Its group is that of the scope items it names, else the `group` of its part of the plan, else the word for *Instead*; it carries no number, since the row's own is that of the item left out. **A passage can be taken more than once**, each time with other `sentences`: where they belong to different groups, or to scope items that name only some of them. Headings and lines that run on every page need none.

```json
{"title": "Workshop booking – business requirements",
 "words":  {"context": "Kontext, keine Anforderung"},
 "files":  [{"id": "S2", "label": "Annex 1", "what": "Technical specification", "version": "1 Oct 2026", "rank": 2, "keep": false}],
 "plan":   [{"file": "S1", "units": ["sheet 1"], "use": "scope", "group": "Must have"},
            {"file": "S2", "from": "S2-0200", "to": "S2-0260", "use": "ignore", "summary": "terms of payment"},
            {"file": "S2", "use": "requirements"}],
 "themes": [{"id": "T1", "title": "Booking", "under": null}, {"id": "T2", "title": "Making a booking", "under": "T1"}],
 "take":   [{"passage": "S2-0014", "cell": 1, "sentences": [1, 2], "and": [{"passage": "S2-0016"}], "number": "BK-04", "theme": "T2",
             "scope": ["S1-0007"], "group": null, "context": [{"passage": "S4-0101", "sentences": [3]}], "pictures": ["S2-0015"], "doubt": "", "hand": ""}],
 "differ": [{"about": "How long a booking lasts", "counts": {"passage": "S2-0031"}, "against": [{"passage": "S3-0020"}], "because": "order", "why": "Annex 1 is the later document."}],
 "out":    [{"passage": "S1-0061", "cell": 1, "instead": {"passage": "S1-0061", "cell": 2}}],
 "leave":  [{"from": "S2-0100", "to": "S2-0120", "reason": "no-requirement", "of": null, "summary": "delivery and payment terms"}],
 "added":  [{"theme": "T2", "group": "Must have", "text": "A line the person added."}],
 "answers": [{"question": "Which counts for the length of a booking?", "answer": "The later document."}],
 "seen":   ["S2-0070.1"]}
```

An entry of `leave` with `sentences` leaves out these alone, of a passage whose others are taken.

- **A quote** is a passage, and where wanted one of its cells, counted from 0, and some of its sentences, counted from 1. Without them it is the whole passage.
- **`plan`**: an entry with `units` (sheets) or `from` and `to` goes before the entry of its file that has neither. `use` is `scope`, `out`, `requirements`, `background` or `ignore`. `background` is quoted as context and named in `differ`; a requirement is taken from it only where a person decided that it still holds, and the BRD then says of the file that it was used for requirements too. A part to `ignore` that the customer will look for, such as a chapter of commercial terms, has a `summary`, as in §5.
- **`rank`** orders the files: 1 stands above the others where two differ, and the BRD follows the same order.
- **`scope`** gives a requirement its group. Where the plan has a scope and no item of it names the requirement, `group` holds the group the person decided.
- **`and`** joins further passages to a requirement that a page or a table's row tears apart.
- **`doubt`** is what the choosing agent was unsure about. It is shown to the person and written into neither file.
- **`hand`** is a wording a person wrote over the customer's. It is kept, and the bracket says so.
- **`differ`**: `because` is `order` (the files' order settles it), `decision` (a person did) or `open`: then `counts` is null, both texts are requirements, and the BRD asks the customer which one counts.
- **`words`** replaces a fixed word or sentence of `brd.md` where the documents are in another language; the names and the English wording are `WORDS` in the script.

## 5. The six reasons to leave a passage out

| `reason` | Means | Needs |
|---|---|---|
| `same` | says the same as a requirement or an out-of-scope item | `of`, that passage |
| `overruled` | another document says otherwise, and that one counts | `of`, that passage, and an entry in `differ` |
| `out-of-scope` | the scope leaves it out | |
| `no-requirement` | binds nobody to anything in the product | |
| `replaced` | stands in a version that a later one replaced | |
| `decision` | a person decided to leave it out | |

`summary` is one short phrase in the language of the documents. Give it where a stretch has a subject the customer will look for, such as payment terms; the BRD then names the stretch and the phrase under *Not taken over*. A stretch left out by a `decision` has one too, since the customer once asked for it, unless the person wants it only counted.

## 6. The changes

What a person answers, and what a review finds, is written as a list of small changes, one JSON file for each answer or round, in one folder. `gather` applies the files in the order of their names, every time anew, on top of the agents' results, so that a later change can take back an earlier one, and a file is never edited afterwards.

| Change | Does |
|---|---|
| `{"take": {…}}` | takes a passage, in the shape of §4, in place of whatever became of it before; with `sentences`, only those move to it, and the others stay with the requirement they are in |
| `{"set": "S2-0014", "group": "Must have"}` | changes fields of a requirement; `set` names one, a list of them, or `"unscoped"`: every one that names no scope item and has no group |
| `{"leave": {"from": "S2-0100", "to": "S2-0120", "reason": "decision"}}` | leaves a stretch out; `"from": "unscoped"` as above; `"from": "S2-0100", "sentences": [2]` leaves out these sentences alone |
| `{"settle": {"about": "…", "counts": "S2-0031", "against": ["S3-0020"], "because": "order", "why": "…"}}` | settles a contradiction: the first stays, the others are left out as `overruled`, or only the sentences a quote names, and `differ` gets its entry. With `because` `open` and no `counts`, both stay |
| `{"out": {…}}`, `{"added": {…}}`, `{"answer": {…}}` | adds an entry of §4 |
| `{"clear": ["S2-0031"]}` | marks an unclear passage as answered, its fate unchanged |
| `{"seen": "all"}` | says that a person has looked at every text that was read from a picture or put together from a table and is in the choice at that point; a list of passages says it for those |

**Where a passage stands as several requirements**, `set`, `settle` and `leave` name the one they mean as a quote, `{"passage": "S3-0020", "sentences": [1]}`. A bare number is refused there: it would reach the part nobody spoke of. The sentences are counted as the requirement's own quote counts them: within its cell where it names one, else over the whole passage.
