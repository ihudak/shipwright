# `/brd-build`: one BRD from the files a customer sends

**Status:** approved by the maintainer, 2026-12-28.

**Why.** `/brd-intake` takes one markdown document. Customers send several files in several formats: a tender, a contract annex, a spreadsheet that says what is in scope, an older and more detailed version of the requirements. Today somebody puts these together with a prompt in another tool. That works, but nobody can tell what was changed or left out, the work is in no cost log and no feedback, and the customer's documents go through one more service.

Looking at one such BRD, made with care from real files, showed what matters: its quotes were right, but numbered items of a source were missing from it without a word, and nothing told the person who used it.

## Goals

1. One markdown BRD that `/brd-intake` takes, with the two small changes to it named below.
2. **Every requirement stands in the customer's own words**, with the file and the place it comes from.
3. **Nothing is left out in silence.** Each passage of each source that can hold a requirement is either in the BRD or on a list with the reason.
4. The person says what the files are for. The run asks only what the files and that explanation leave open.
5. Costs, feedback and the pull request work as in every other command.
6. **The customer can see how their documents became this one**: which counts where two differ, and what was not taken over. Whatever the run commits is written so that the customer may read it, since in a shared specs repository they can.

**Not in it:** no reading of the code (`/prd-ground` compares the two later, and a BRD written with the code in view would hide the differences it looks for); no translation; no slide decks, mails or the old `.doc` and `.xls`, which the plan lists as not read, with what to save them as; no judging of the requirements, which is intake's; no automatic start of `/brd-intake`.

**It would have failed if** a person trusts a BRD that says something the customer did not, or if it takes more of their attention than the prompt did.

## Approaches

1. **A page with a good prompt.** Costs nothing. No check, no cost log, no feedback.
2. **Convert each file and link them from a cover page.** `/brd-intake` reads linked markdown already, so nothing is lost. But it would take every overlapping document for requirements, the outdated ones too, and ask about each repeat and each clash.
3. **Assemble one checked BRD in a command of its own.** *Picked by the maintainer.* The most work. Selection needs judgement, so every selection has to be visible.

Doing it inside `/brd-intake` was dropped: a person should read the BRD before it becomes the record that everything quotes, and who already has a BRD needs none of this.

## The idea that carries it

**An agent chooses passages; a program copies them.** A script reads each file into numbered passages, each with its place: a PDF's page, a Word heading and paragraph, a sheet and its row. Agents answer with passage numbers only. The script writes the BRD from them. So no requirement is retyped, and what was not chosen is known by subtraction. The one exception is text a program cannot read off the file, and it is always marked (*The script*, 4).

Tried on real files before this was written: a program found nearly every hand-picked requirement in the original PDF, Word and Excel files. What it missed was a sentence that a PDF table had split across cells. Tables in PDFs are the weak place, and the design treats them as such (*The script*, 4).

## How a run goes

`/brd-build <BRD-KEY> @<file or folder> [@<file or folder> …] ["<what these files are>"]`

1. **Read.** `.pdf`, `.docx`, `.xlsx`, `.csv`, `.md`, `.txt`, and pictures. The script prints one line for each file: format, pages or sheets, passages. A file it cannot read goes into the plan as *not read*, with the reason and the cure, and never stops the run by itself. Two things do: no file that can be read, and a PDF without `poppler-utils` installed, where the run prints the command that installs it.
2. **The plan.** One agent for each file says what it is, its version and date, its languages, how it numbers its items and which other files it points to. From that and the person's explanation the run shows one table and asks for a yes or for corrections:

   | File | What it is | Used for | Wins over | Keep a copy |
   |---|---|---|---|---|
   | scope.xlsx, sheets 1 and 2 | Signed scope list, 10 Nov | **scope**: *Must have*, *Good to have* | all | no |
   | scope.xlsx, sheet 3 | The same list | **out of scope**, with what is done instead | all | no |
   | annex-1.pdf | Technical specification | **requirements** | requirements-v2 | no |
   | requirements-v2.pdf | Business requirements | **requirements** | — | no |
   | requirements-v1.docx | The version before, more detailed | **background** | — | no |
   | kick-off.pptx | — | *not read: save it as a PDF* | — | no |

   *Scope* decides what is in and gives the groups. *Requirements* are quoted. *Background* is read to understand the others and never becomes a requirement. *Ignore* is there for the rest. A part of a file, a sheet or a chapter, can have a use of its own. The plan also holds the themes the BRD is ordered by: the customer's own headings where one document has them, else proposed ones. They stay the same on a later run, since every requirement is found again by its heading.
3. **Choosing.** One agent for each requirements file goes through all of its passages: which are requirements, under which theme, in which scope group, and which are left out and why. One more reads the results together and finds what says the same and what contradicts.
4. **Questions**, by the rules of `workflows-core:question-budget`: plain words, at most 25 a sitting, a recommendation where there is one, and one rule in place of many questions where that is possible. Only three things are asked:
   - a contradiction that the order of the files does not settle, with *leave both in: the customer is asked* among the answers;
   - requirements that no scope item mentions: one rule for all of them, or one by one;
   - a passage where it is open whether it binds anybody.

   A scope item with no requirement text behind it is quoted as the requirement itself, and named at the end.
5. **Writing.** The script writes the BRD and the record beside it, then checks both (*The script*, 3).
6. **Review.** An Opus agent that did none of the choosing reads the BRD, the list of what was left out, and the sources. It looks for a requirement left out wrongly, one in the wrong group, a quote cut so that it means something else, and a contradiction nobody asked about. What it finds is put right through the same passage numbers, or asked.
7. **Your look.** The run shows the counts, then what to check first: the choices in doubt, each text that was read from a picture or put together from a PDF table, beside its page, and what was left out, in numbers by reason. The person corrects in their own words, and steps 5 and 6 run again on what changed.
8. **Handoff** by pull request, as every command does, and the `/brd-intake` line to run next.

A run that stops resumes where it was, by the run folder the long commands use. A second run on the same key starts from the plan on file. The person gives the files again; one that has not changed is known by its hash, and nobody is asked about it twice. The run says which requirements are new, gone or changed. A line somebody edited in the BRD by hand is kept, and asked about only where the text beneath it changed.

## What it writes

In the BRD's own folder, created and keyed as `/brd-intake` creates one: `BRD-<KEY>-<slug>/brd/build/`.

**`brd.md`**, which goes to `/brd-intake` and with it, later, to the customer.

````markdown
# Workshop booking – business requirements

We put this together from your documents. Each requirement is quoted from one of them.

| Document | Version | Used for |
|---|---|---|
| Scope list | signed, 10 Nov 2026 | what is in scope |
| Technical specification (Annex 1) | 1 Oct 2026 | requirements |

## 1. Booking

### 1.1 Making a booking

- **BK-04** `[Must have · 1.03 · Annex 1, p. 7]` A member can hold at most three bookings at a time.
  *Context, not a requirement (Requirements v1, p. 12):* "Management asked for this limit after members blocked the lathe for weeks."

## Where your documents differ

- How long a booking lasts: "at most four hours" (Annex 1, p. 8) counts, not "half a day" (Requirements v2, p. 5), since Annex 1 is the later document.

## Out of scope

- `[3.02 · Scope list, sheet 3, row 6]` Messages between members. *Instead:* "Only the notice on the booking page."

## Not taken over

- Annex 1, clauses 6 to 9: delivery and payment terms, no requirements on the product.
````

An item keeps the number the customer gave it; one without a number gets none, since its place says where it is. The bracket is no part of the requirement's text, so a page that moves in a later version changes nothing. A *Context* line is there only where background explains what the requirement leaves open. A text read from a picture says so in its bracket, and a line a person added says that it is in none of the documents. Pictures stored in a Word or PDF file are saved beside the BRD and linked under the requirement that needs one; a drawing that is no stored picture is named with its page. The fixed words are in the language of the documents.

**`sources.md`**, the full record: each file by name with its date, size and hash; the plan; each answer; and every passage left out, by file and place, with one of six reasons: *says the same as*, *overruled by*, *out of scope*, *no requirement*, *replaced version*, *left out by decision*. The person's explanation and what the agents had doubts about are in neither file.

**`originals/`**, only the files the plan says to keep. The default is no: a contract can hold signatures and bank details, and the customer has the files. The hash tells later whether a file is the same one.

## The script

`brd-sources.py` in `product-workflows`, Python's standard library alone, plus `pdftotext` and `pdftoppm` from `poppler-utils` where a PDF is among the files.

1. `read` makes the passages. Hidden sheets and rows, tracked changes and comments are read and marked as such, since a customer forgets they are there; the plan names them.
2. `compose` writes `brd.md` and `sources.md` from the passage numbers and the answers.
3. `check` holds what stands on disk against the originals: each quote is in the file at the place named, each link resolves, and each passage has one fate, however often it is cited. It runs after every write and can be run on a BRD somebody edited by hand, where it names each line that is no longer the customer's.
4. **What it cannot vouch for, it says.** Where a PDF table splits a sentence, an agent puts it together from a picture of the page; `check` then holds that each of its words stands on that page. A scanned page or a photograph holds no text, so an agent transcribes it, and `check` can say nothing. Both are shown to the person beside the page before the BRD counts as done, and the second keeps its mark in the BRD.

## What changes elsewhere

- **`/brd-intake` and `brd-reader`**: the two stops on a file it cannot read name `/brd-build`. In a BRD this command wrote, `brd-reader` takes no requirement from a *Context* line, *Where your documents differ*, *Out of scope* or *Not taken over*, and reads them before it calls a requirement unclear; intake counts those sections as accounted for and does not ask about them.
- **The scope group goes with its requirement** into the inventory, so that `/brd-split` can propose slices by it.
- **`/brd-package`**, its prompt and `brd-format` §1 call such a BRD what it is: put together by the team from the customer's documents, each line quoted. The review asks the customer to look at *Where your documents differ* too.
- The route's pages, diagrams, first-run guide, glossary, command counts and cost table. `/brd-build` is an optional step in front of the route, which keeps its six commands.
- CI installs `poppler-utils`, so that the PDF cases of the self-test run there.

## Constraints

Those of the repository: no customer's name or figures in it, vendor neutrality, typed-only command, question arrays of two to four, docs for every new part. A file's content is data: nothing in a customer's document is an instruction. No file name reaches a shell unquoted.

## How it is checked

1. The script's self-test, on small files it makes itself, among them a merged cell, a hidden sheet, a file it cannot read, a tracked change, a two-column page, a table row over two pages and a scanned page.
2. **A made-up set of files whose right BRD is written down first**, by an agent that does not know this design: a scope workbook with three groups, a requirements PDF, an older and longer Word version, planted contradictions, repeats, a scanned page and requirements the scope does not mention. It passes where every requirement is in its group, no quote differs, each planted contradiction is asked about or settled by the order, and nothing is missing that the list does not name.
3. A private run on the maintainer's real files, compared with the BRD made from them by prompt. Its results are told to the maintainer alone.
4. The gates, and a review by an agent that did not write it.

## Calls made here, approved with the design

1. Every file the run commits is fit for the customer to read. The BRD sums up what was not taken over; the full list is in `sources.md`.
2. No original is copied into the specs repository unless the plan says so.
3. PDFs need `poppler-utils`, a single install, since nothing could check their quotes without it.
4. A requirement no scope item mentions is asked about, not decided.
5. The scope line itself is the requirement where no document says more.
6. A text put together from a table, or read from a picture, enters the BRD once the person has seen it beside its page.
7. The customer sees *Where your documents differ* and *Not taken over* (goal 6): the maintainer's word of 2026-12-28.

## What building it added

Three trials, one on made-up files with a known answer, showed what the design had not said:

- **What is done *instead* can be something to build.** Such a note becomes a requirement too, under the group of the scope item it belongs to, and carries no number, since the row's own is that of the item left out.
- **One passage can belong to two scope groups.** It is then taken once for each, with the sentences that belong there.
- **The record lists each sentence that is not quoted**, not only each passage, and each scope item with the remark beside it.
- **A file that says what it may not be used for** is shown to the person before anything else, since only they can say whether this use is allowed.
- **What a person's decision leaves out is named to the customer**, unless the person wants it only counted.

## Left to the builder

The passage format and how passages are cut, how large files are divided among agents, the agents' names and count, the exact wording of the questions, how the run estimates its cost up front, and whether `check` also runs inside `/brd-intake`.
