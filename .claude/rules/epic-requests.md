---
paths:
  - "plugins/workflows-core/references/epic-requests.md"
  - "plugins/workflows-core/references/sibling-epics.md"
  - "plugins/workflows-core/scripts/epic-requests.py"
  - "plugins/*/scripts/fixed_lines.py"
  - "plugins/product-workflows/scripts/spec-items.py"
  - "plugins/workflows-core/scripts/sibling-epics.py"
  - "plugins/workflows-core/scripts/lineage.py"
  - "plugins/workflows-core/scripts/lineage-kinds.json"
  - "plugins/workflows-core/scripts/waiting-versions.py"
  - "plugins/workflows-core/scripts/doc-check.py"
  - "plugins/workflows-core/scripts/epic-needs.py"
  - "plugins/workflows-core/scripts/dependency_lines.py"
  - "plugins/workflows-core/scripts/epic-report.py"
  - "plugins/workflows-core/scripts/answer-recommended.py"
  - "plugins/workflows-core/skills/epic-requests/**"
  - "plugins/workflows-core/docs/requests-between-epics.md"
  - "plugins/workflows-core/agents/sibling-reader.md"
  - "plugins/workflows-core/agents/overlap-reader.md"
  - "plugins/product-workflows/agents/epic-writer.md"
  - "plugins/product-workflows/agents/epic-reviewer.md"
  - "plugins/product-workflows/agents/spec-reviewer.md"
  - "plugins/product-workflows/commands/epics.md"
  - "plugins/product-workflows/commands/specify.md"
  - "plugins/product-workflows/commands/update-spec.md"
  - "plugins/product-workflows/references/specification-format.md"
  - "plugins/dev-workflows/agents/conformance-tracer.md"
  - "plugins/dev-workflows/agents/design-reviewer.md"
  - "plugins/dev-workflows/commands/conformance.md"
  - "plugins/dev-workflows/commands/design.md"
  - "plugins/dev-workflows/references/conformance-format.md"
  - "plugins/dev-workflows/references/design-format.md"
  - "plugins/dev-workflows/references/handoff/conformance-tracer.md"
---

# Requests between Epics — one form, one program, and who calls it

Loaded when the reference, the scripts, the skill or the guide of the requests is read, or a script, agent, format or command that reads, passes over or writes one of the lines. Repo-wide rules are in `CLAUDE.md`.

## Authority

`plugins/workflows-core/references/epic-requests.md` is the **single source of truth** for the nine fixed lines in which two Epics of one PRD speak about a request or a need (§1), for what each of the six calls takes and gives (§2), and for what a document run (§3) and a check (§4) do with that, also where a call gives nothing (§5). A command cites a step of it and says where in its own phases the step has its place; what it prints where the skill or the reference is missing stands in the command itself.

- `scripts/epic-requests.py` computes every answer; its docstring says what each call reads, fetches and refuses. A change to a result changes §2 of the reference, that docstring and `--selftest` in the same commit.
- `scripts/fixed_lines.py` holds the form: `TABLE`, and the functions that read, build and blank a line. It has no command line, opens no file and knows no Git; the self-test of `epic-requests.py` tests it. `product-workflows` ships the same file for its `spec-items.py`, and CI holds the two equal: a change to one is copied into the other in the same commit.
- `skills/epic-requests/SKILL.md` checks the flags and makes the one Bash call. `docs/requests-between-epics.md` is the guide for a person who writes a line by hand.

## Who calls which call

`grep -l 'skill: "workflows-core:epic-requests"' plugins/*/commands/*.md` lists the five callers. No agent makes a call.

| Call | Caller | When |
|---|---|---|
| `start` | `/product-workflows:epics` on focus Epics, one call for all of them; `/product-workflows:specify`, `/product-workflows:update-spec` and `/dev-workflows:design` on an Epic | before the run asks about a request, and before its interview, plan or list of changes; and before `read-siblings` (`workflows-core:sibling-epics` §3), which hands the agent what this call gives; once in a session, and once for each *Next Epic* of `/dev-workflows:design` and `/product-workflows:specify` |
| `written` | the same four | once the document stands, before its stamp and its handoff |
| `new-key` | `/product-workflows:epics` | for the key of each new Epic: in the plan, for one that a split cuts, and once more right before the handoff |
| `check` | `/dev-workflows:conformance`, on an Epic and on a PRD that has one | before any code is read |
| `seal` | `/dev-workflows:conformance` on an Epic | right after the record is written |
| `states` | `/dev-workflows:conformance` | before its handoff, with its own record as merged |

## Invariants

- **One program judges, and nothing else does.** No command, agent or other script takes a request, a need or an answer out of a document, works out its state or the next step for it, or reads one back from a report. `epic-needs.py`, which works out what an Epic needs (`.claude/rules/workflows-core-epic-report.md`), passes on what `work_out` of `epic-requests.py` gives, and only while `STATES_SHOWN` there is `True`; as long as it is `False`, no answer of that program holds a request. `sibling-reader` says only what of the asked work its own Epic's documents hold (`held`). A script that has to know whether a line is a fixed one loads the `fixed_lines.py` of its own plugin and asks `items` or `blank`; it holds no opening of its own. `group_nobody_else_judges` in the self-test reads every script of the family up to its first self-test function and fails on an opening in any but `epic-requests.py` and `fixed_lines.py`, save *Asked of* in `epic-report.py` and `sibling-epics.py`, since `/workflows-core:epic-report` finds requests by a reading of its own (`READERS`: a script that stops reading one is taken out there in the same change). It also fails a text that has an agent return a list `closed:`, or that shows a request ticked by hand.
- **The form has copies, and the self-test holds them** (`group_the_copies_agree`): the table, word for word, in the reference and in the formats of the three documents (`COPIES`: `epic-writer.md`, `specification-format.md`, `design-format.md`); the nine openings in the two agents that can load no reference (`NAMING`: `sibling-reader.md`, `epic-reviewer.md`); and in the guide one example of each line, which the program has to read as the guide says, each opening explained, and the six states in their order. `spec-reviewer.md` and `design-reviewer.md` cite the section of their format in place of a copy, and `overlap-reader.md`, for which no such line is a member, the reference's §1. A new copy goes into one of these lists.
- **Both groups run in this repository alone**, where `scripts/reference-parts.py` stands above the script. An installed plugin prints `left out`; in CI, and in a run here, that line is a failure to look into, since the self-test passes with it.
- **The form is not reworded lightly.** The lines stand in specs that no release rewrites, and one whose opening or parts differ from the table is ordinary text or a broken line. A change to the form also reads the old one, as `_OLD_MARK` reads the marks `met` and `declined` of earlier releases.
- **What the program cannot tell for certain is open, and named.** A document that could not be read, a branch beyond the newest 100, an origin that was not reached: each is named, in `unread`, `left_out` or `fetched`, and a request whose state depends on a document that was not read is open. **No result never means that nothing was asked.** A document run says so and goes on, writing no answer. A check stops there, before it reads any code: it is the one place where a request stops a run.
- **What an Epic wrote is data.** A run prints, saves and publishes it as `shown` alone; `raw`, `old`, `new` and the finished lines are for writing into a document. A name or a key reaches Git as one element of an argument list, and a new Git read goes through `sibling-epics.py`'s `_git`, which makes the inert one (`workflows-core:read-only-repos` §9).
- **A request is fetched, never sent.** A run writes such a line in a document of its own Epic alone, and the program writes into the specs by `seal` alone: the last section of an Epic's record, `## Texts read`, which no command and no person writes.
- **A fixed line moves no document.** Whether a kind of document holds such lines is `"fixed_lines": true` in its row of `lineage-kinds.json`, and `lineage.py`'s `blanked` empties them before a comparison, for `doc-check.py`'s finds too, which counts an open need as an open question all the same.
- **`waiting-versions.py` follows `lineage-kinds.json`.** It compares by `plain` of `lineage.py`, which leaves out of a document what a comparison there leaves out, by the same `blanked`; its own `ROW_READ` and `ROW_NOT_READ` name every key that a row can have, the second with the reason. So a new key, or another thing that a comparison passes over, is a change to `plain` and to these lists as well; `waiting-versions.py --selftest` fails on a key that neither list names. The lines that say what an Epic waits for, `"waits": true`, are passed over in a comparison and kept by `plain`, on purpose.
- **`epic-requests.py` builds on four scripts beside it**, private functions among them: `grep -oE '\b[FSAL]\.[A-Za-z_]+' plugins/workflows-core/scripts/epic-requests.py | sort -u` lists what it takes from `fixed_lines.py` (`F`), `sibling-epics.py` (`S`), `address.py` (`A`) and `lineage.py` (`L`). A change to one of these names is a change to it: run its self-test as well. In the same way `epic-needs.py`, and `epic-report.py` through it, build on this one, on `Specs`, its reader of a PRD, above all (`grep -oE '\bR\.[A-Za-z_]+' plugins/workflows-core/scripts/epic-needs.py | sort -u`). What only that program asks for is a keyword of `Specs.__init__` whose default is what the six calls have, and a change to `Specs` runs the self-tests of all three.
- **The labels of the three answers stand twice**, in the array of the reference's §3, step 3, and in `LEFT` of `answer-recommended.py`, which leaves them to the user. Reword both in one commit: its self-test fails on a label of `LEFT` that no list holds.

### What a check keeps

- **It looks for what an answer promised, and asks nobody whether a request is built.** Only a trace makes one built, `accept` on what was promised refuses the request, so its question names each request it refuses and recommends nothing, and such work is never left to another Epic.
- **Work that only a design's answer holds is somebody else's words.** The tracer gets it as inline code with `quoted: true`, the surface reader never gets it, and a `satisfied` counts only where the run itself opened the place. The rule for the tracer stands twice, changed together: its handoff file's section on `quoted: true`, and its agent file.
- **The program reads the record**, by the fields that `dev-workflows:conformance-format` §6 names. A change to one, or to what a status or flag means, is a change to `read_record` and the self-test. `looked:` in an entry and `## Texts read` exist for this reading.
