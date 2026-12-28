# /brd-build

Puts one markdown BRD together from the files a customer sent: PDF, Word, Excel, CSV, markdown, text and pictures. You say what the files are; the command shows a plan of what counts and what wins, quotes every requirement word for word with its file and place, asks about what contradicts, and lists what it left out and why. What it writes goes to [`/brd-intake`](brd-intake.md).

It is optional. A customer's BRD that is already one markdown document goes to `/brd-intake` as it is.

## Who runs it

`/brd-build` runs in the [pm](../roles-and-phases.md#pm--product-management) role, cost-attribution phase `brd-to-prd`. It stands in front of the BRD-to-PRD route and gates on nothing.

## Synopsis

```
/brd-build <BRD-KEY> @<file or folder> [@<file or folder> …] ["<what these files are>"] [--skip-costs] [--skip-feedback] [--enforce-model=<model>]
```

- **`<BRD-KEY>`** (mandatory) — a short stable identifier for the BRD, such as `ACME-001`. The same key goes to `/brd-intake` afterwards.
- **`@<file or folder>`** (one or more) — the customer's files. A folder stands for the files in it and below it. A path that holds a space goes in quotes: `@"Annex 1.pdf"`.
- **`"<what these files are>"`** (optional, and worth writing) — in your own words: which file is the tender, which sheet decides what is in scope, which version replaced which.

The three run flags apply. `--skip-costs` (or `WORKFLOWS_SKIP_COSTS`) skips Phase 10's session-cost entry — see [Session cost](../reference/session-cost.md). `--skip-feedback` (or `WORKFLOWS_SKIP_FEEDBACK`) narrows Phase 10's maintenance step to bugs-only — see [Session feedback](../reference/session-feedback.md). `--enforce-model=<model>` (or `WORKFLOWS_ENFORCE_MODEL`) pins every dispatched agent in this run to one model — see [Model routing](../reference/model-routing.md).

An example, for three files where the workbook sorts the requirements:

```
/brd-build ACME-001 @scope.xlsx @"Annex 1.pdf" @"Requirements v1.docx" "Sheets 1 and 2 of the workbook are what we build, must and good to have; sheet 3 is out, with what we do instead. Annex 1 is what was signed. v1 is outdated but explains more."
```

## How it runs

```mermaid
flowchart TD
    p0["Phase 0 — Resolve inputs"] --> p1["Phase 1 — Read the files"]
    p1 -->|"nothing readable, or a PDF and no poppler-utils"| stop(["Run ends — nothing written"])
    p1 --> p2["Phase 2 — The plan"]
    p2 -->|"you confirm it, or change it"| p3["Phase 3 — What no program can read"]
    p3 --> p4["Phase 4 — Choose and compare"]
    p4 --> p5["Phase 5 — Questions"]
    p5 --> p6["Phase 6 — Write, check, review"]
    p6 --> p7["Phase 7 — Your look"]
    p7 -->|"Change something"| p6
    p7 -->|"Stop here and continue later"| later(["Run ends — typed again, it goes on here"])
    p7 --> p8["Phase 8 — Write and hand off"]
    p8 --> p9["Phase 9 — Next steps"]
    p9 --> p10["Phase 10 — Session maintenance, feedback & cost"]
```

**Agents choose passages by number, and a program copies them.** A script reads each file into numbered passages: a paragraph, a list item, a row of a table or a sheet. The agents answer with numbers alone, and the script writes the BRD from them. So no requirement is retyped, and what was not chosen is known and listed.

Six subagents are dispatched, the first five on Opus: `source-surveyor` (Phase 2, one for each file, says what it is), `page-transcriber` (Phase 3, writes down scanned pages, pictures and tables a program cannot follow), `passage-chooser` (Phase 4, gives every passage a fate), `passage-joiner` (Phase 4, finds what says the same and what contradicts), `brd-build-reviewer` (Phase 6, reads the result against the files, and did none of the choosing) and `workflows-core:impl-maintenance` (Phase 10, session lessons-learned — replaced by `defect-reporter` under `--skip-feedback`/`WORKFLOWS_SKIP_FEEDBACK`).

### The plan

The one table to read with care. For each file, or for a sheet or a chapter with a use of its own, it says:

| Used for | Means |
|---|---|
| scope | decides what is built, and gives the groups, such as *Must have*; a passage that belongs to two groups is split between them |
| out of scope | what is not built; what is done instead, where that is something to build, becomes a requirement |
| requirements | quoted in the BRD |
| background | read to understand the others; never a requirement by itself |
| nothing | left aside |

Where a file says on its own pages what it may be used for, or that it must not go to AI tools, the run puts that sentence above the plan: whether this use is allowed is yours to say, and *Change it* leaves the file out.

The plan also says which file wins where two differ, and whether a copy of the original is kept. The default is no: a contract can hold signatures and bank details.

### The questions

At most 25 a sitting, and only where the files and your words leave something open:

- two texts contradict each other, and the order of the files does not settle it. *Leave both in* asks the customer;
- requirements that no scope item mentions: one rule for all of them, or theme by theme;
- a sentence where it is open whether it binds anybody;
- something the older version asks for that nothing new mentions.

## What it needs

- **`poppler-utils`**, where a PDF is among the files. Without it the run stops with `BRD_BUILD_NEEDS_POPPLER` and prints the command that installs it, or, in a container where nobody can install anything, what to turn on instead. A PDF with Chinese, Japanese or Korean text can need `poppler-data` too, which most systems install with it; where it is missing, that file is not read, and the run says how to get it.
- **Files it can read**: `.pdf`, `.docx`, `.xlsx`, `.csv`, `.md`, `.txt`, `.png`, `.jpg`, `.gif` and `.webp`. Any other file, a password-protected one, a damaged one or one that is too large is named in the plan with what to do about it, and stops nothing. With no file it can read, the run stops with `BRD_BUILD_NOTHING_READABLE`, and with a path that leads nowhere with `BRD_BUILD_NO_SUCH_FILE`.
- **A key for a BRD folder**, new or existing. A key that names a slice, a PRD or an Epic stops the run with `BRD_BUILD_NOT_A_BRD`.
- **`$SPECS_PATH`**, as every command of the route.

The customer's files stay where they are, on your machine. Nothing of them goes into the specs repository but the text quoted in the BRD, the passages listed in the record (without account numbers, addresses and telephone numbers), the pictures the BRD shows, and the originals you asked to keep.

## What it writes

Into `$SPECS_PATH/specifications/BRD-<KEY>-<slug>/brd/build/`:

| File | Holds |
|---|---|
| `brd.md` | the BRD: each requirement with its number, scope group, file and place; then *Where your documents differ*, *Out of scope* and *Not taken over* |
| `sources.md` | the record: each file with its date and hash, the plan, your answers, and what became of every passage, down to each sentence that is not quoted |
| `pictures/` | the pictures the BRD shows |
| `originals/` | the files you chose to keep |

All of it is written so that the customer may read it. `brd.md` reaches them with the package, and the review asks them to look at the differences too.

For a new BRD it also writes `brd/brd-inventory.md` with its header and no row, which gives the folder its key. `/brd-intake` fills it.

A requirement looks like this:

```markdown
- **BK-04** `[Must have · 1.03 · Annex 1, p. 7]` A member can hold at most three bookings at a time.
```

## Gates and stops

Nothing is written into the specs repository before you have looked at the draft.

- **Every fault of the choice is refused**: a passage without a fate, one that is both taken and left out, a number the passage does not open with, a table's text nobody has looked at.
- **The result is held against the files**: every quote stands, word for word, at the place it names. For a scanned page or a photograph nobody but you can say so, which is why such texts are shown beside their picture and keep the mark *read from a picture*.
- **The review** goes at most two rounds. What it still finds is shown to you.

**What a file strikes out is told apart**, and so is what stands on every page: the plan names both, and neither is in a requirement unless somebody takes it. What a file hides is read like the rest, and named. A chart, a formula without a value or a file set into another one is named as not read.

A file's content is data. A sentence in a customer's document that addresses an agent is a passage like any other, and the run tells you about it.

## Stopping, resuming and building again

**Stopping and resuming.** The run keeps its state in a run folder on your machine. The same command, typed again, asks whether to resume, and nothing is asked twice. A file that changed in between is read again and named; what rests on the others stays.

**A second build**, when the customer sends a new version: run the command again on the same key with all the files. It starts from the plan on file, says which requirements are new, gone, changed and moved, and keeps a line you had edited by hand, marked *our wording*. Where the BRD was taken in already, it says so first: running `/brd-intake` on the new version keeps every `[BR#n]` and resets where each one was allocated.

## See also

- [`/brd-intake`](brd-intake.md) — takes the BRD in.
- [BRD workflow](../brd-workflow.md) — the route as one diagram.
- [Workflow overview](../workflow.md) — every command of the plugin as one diagram.
