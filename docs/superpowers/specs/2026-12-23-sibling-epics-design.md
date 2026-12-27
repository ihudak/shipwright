# Sibling Epics: a design and a specification read what their siblings say — design

Approved by the maintainer on 2026-12-23. Closes SIBLING-EPICS of `docs/superpowers/to-fix.md`.

## Why

Epics under one PRD are specified and designed in separate runs, and no run reads another Epic's documents. Reported: two sibling designs each claimed one port in the same file, which cannot be started so, and both passed review; a sibling's merged design gave a check to an Epic whose specification put it out of scope with no owner; a contract line said a sibling builds a part its merged design does not hold; and the threat review proposed returning to the architect threats a sibling's design had already placed.

## What it does

On an Epic-level run of `/dev-workflows:design` or `/product-workflows:specify` whose PRD folder holds another Epic with a specification or a design, the run learns three things and asks the user about each conflict. It is advisory: nothing stops a run, nothing is written in a sibling's folder, and a sibling's document is no upstream of this one.

1. **What siblings say about this Epic** — work they give it, and what they say it provides or they provide to it. Before the grill.
2. **Threats a sibling's design has answered** — handed to the threat review beside the deferred threats.
3. **Files both designs name** — read for a claim only one of them can hold: a default server, a route, a configuration key, a migration's name or order, a scheduled command. After the design is written, before its whole-artifact gate; and again before the handoff, for what siblings pushed meanwhile.

## Measured first

On a PRD with some dozens of Epics, about a third of them designed (2026-12-23, read only): a design shares some twenty files at most with all its siblings together, and several share none; the siblings' lines name an Epic some dozens of times as a rule, and are never more text than an agent reads at once. The file of the reported clash is named in both designs. So passages are few enough to read whole, and exact paths are enough to find them; no similarity search is needed.

## Parts

- **`workflows-core`'s `scripts/sibling-epics.py`** finds the siblings and their documents, merged ones at the default ref and ones on an unmerged `design/`, `spec/` or `epics/` branch, by git objects alone; writes each sibling document as a file in a folder it is given; and prints JSON: the documents with their state, the lines that name this Epic, the files both name with each side's lines, and each threat entry with what it answers. It judges nothing. Bounded, and it says what it left out.
- **The `workflows-core:sibling-epics` skill** runs it for a command in another plugin, as `weakness-classes` does.
- **`workflows-core:sibling-reader`**, a read-only Opus agent, reads the JSON and the files and returns `assigned`, `claims` and `clashes`, each with both sides quoted and where they stand. It settles nothing.
- **`workflows-core:sibling-epics`**, a reference: when it applies, the two entry points, how a finding is asked about, and the rules.

## Alternatives

- *Give the siblings to `overlap-reader`.* It reads one draft against its own sources; five designs more would drown its five kinds, and `/specify` needs the first read before a draft exists.
- *Read merged documents only.* The simpler rule, but the reported clash had one design merged and one open, and two open ones are the ordinary case with several people. A branch's copy is marked as not merged instead.
- *A gate.* A sibling's document can be wrong or abandoned, so a run never stops on it.

## Not in it

`/update-spec` and `/create-ard`; comparing two siblings neither of which is this run's; a design's interfaces matched by name rather than by file.

## Changed after the independent review

- The script fetches origin's `design/`, `spec/` and `epics/` branches first; without that, a design pushed since the user's last fetch was not seen.
- Keys come from the caller and from each folder's carrier; a folder's name is read only where no carrier in it has a key.
- The agent reads wherever a sibling has a document, also where none names this Epic: a claim starts from this Epic's own text.
- The comparison runs before the overlap read, so an edit it brings is read like any other; `--since` is passed only after a comparison that ended in an answer.
- A sibling's threat answer counts only where its Where covers this Epic's component.
