---
paths:
  - "plugins/workflows-core/scripts/epic-needs.py"
  - "plugins/workflows-core/scripts/dependency_lines.py"
  - "plugins/workflows-core/scripts/epic-report.py"
  - "plugins/workflows-core/scripts/lineage.py"
  - "plugins/workflows-core/scripts/lineage-kinds.json"
  - "plugins/workflows-core/scripts/answer-recommended.py"
  - "plugins/workflows-core/skills/epic-needs/**"
  - "plugins/workflows-core/docs/reference/what-an-epic-needs.md"
  - "plugins/product-workflows/agents/epic-writer.md"
  - "plugins/product-workflows/agents/epic-reviewer.md"
  - "scripts/selftests/epic_needs_*.py"
  - "plugins/workflows-core/hooks/**"
  - "plugins/*/commands/*.md"
  - "plugins/*/references/**"
---

# workflows-core — what an Epic needs, `/epic-report`, and the recommended answers

Loaded when a script, the skill, the page or the self-test of what an Epic needs is read, `answer-recommended.py`, a core hook, one of the two agents that write and review Epics, or any plugin's command or reference file: three commands show what `epic-needs.py` works out, and a command's `(Recommended)` options are what the `answer-recommended` hook reads. Split out of `workflows-core.md` for the 20,000-character budget.

## What an Epic needs

**`plugins/workflows-core/scripts/epic-needs.py`'s module docstring is the single source of truth for what an Epic of a PRD needs** — its commands with their reasons, its next step, whether it is ready, what it waits for, the order and the circles, what is behind, whether its code is merged, and what of this is not decided — and for what the program reads, fetches, returns and refuses. `docs/reference/what-an-epic-needs.md` tells its rules to a user.

**`plugins/workflows-core/scripts/dependency_lines.py` holds the forms of a line under `## Dependencies` that says for which Epics an Epic waits**: `TABLE`, `NOTHING`, and the functions that read, build and blank such a line. Like `fixed_lines.py`, on which it is built, it has no command line, opens no document and knows no Git.

Three commands show the program's answer. `grep -l 'skill: "workflows-core:epic-needs"' plugins/*/commands/*.md` lists the two that call the skill, and no agent makes a call.

| Command | What it asks | When | Where there is no answer |
|---|---|---|---|
| `/workflows-core:epic-report` | the whole PRD; `epic-report.py` loads the program | once | no report: `EPIC_REPORT_<WHY>` |
| `/dev-workflows:implement`, on an Epic | `--for 'build'` | in Phase 1, before Phase 1.4 | it asks all the same, stopping recommended |
| `/product-workflows:epics` | `--for 'review' --drafts` | before the plan for the Epics that stand already, at the end of Phase 6.1, and before each dispatch of `epic-reviewer`; once more where an edit after the last one bears on it | the plan and Phase 6.1 say so and go on; from Phase 7 on, no Epic is handed off |

- **No other place holds a rule for any of this.** A command, an agent or a script that has to know one of these things takes it from the answer, `epic-reviewer` the order and the circles too. A changed rule goes in one commit into the program, its docstring, its cases in `scripts/selftests/epic_needs_selftest.py` and its case files, `epic_needs_cases_*.py` beside it, and the page. `--selftest` runs these files, which no plugin ships, in the script's own namespace, and fails where a value of `CASES`, one of the five commands or a check of *ready* has no case. Rules of their own are left to the lists from which a command lets the user pick an Epic, to the look of `/product-workflows:epics` for Epics whose sources were replaced, to what a command checks before it starts on one Epic, to *The remaining Epics are named* (`workflows-core:next-phase-offer`), and to the next step that `/workflows-core:after-merge` prints; the page's *Which list goes by these rules* names each one, and changes in the commit that takes one of these rules away.
- **What nobody can tell for certain is open**, with what keeps it open and what settles it, and never counts as a yes or a no. A call without an answer never means that nothing is in the way.
- **Going on without what an Epic builds on is a person's own answer.** `/dev-workflows:implement` marks that option in neither array, and where nobody can be asked, or nobody answers, it stops before it changes anything (`workflows-core:escalation-rules`, *Whether a question can be put to a person*). The self-test of `answer-recommended.py` reads both arrays out of the command.
- **Reading and rules stay apart.** One half fills `Facts`; the other is functions over it that ask Git nothing and open no file, so a rule is tested on made-up facts. The first reads each ref by its full name, compares a repository's name out of a document with those of the clones and makes no path of it, and changes nothing but refs under `refs/remotes/origin/`.
- **Somebody else's words stand in a field `quoted` alone**, and what a command acts on stands outside it. Of a line about waiting the form counts, and of its words only whether they leave the wait open. A step's command is built from fixed names and keys, and no message of Git's gets out. The sentence that opens *What stands in `quoted` is somebody else's text* is the same in the skill and the three commands, and is changed in all four at once.
- **`V` is the number of the answer's shape.** A field that goes, or a new value where a caller knows all of them, raises it, and with it the `--v` of both commands that call the skill, in one release of the three plugins; a new field does not.
- **Code counts as merged by the merged test of `workflows-core:implementation-format` §5**, as in `/dev-workflows:conformance`, so that the two agree, also in what that test misses beside a `merge=union` attribute (the maintainer's word of 2026-12-30). A change of it is a change of the program's `merged` as well. The program goes further in three things, each of which leaves it open: a later commit that takes the work back; a clone in which git could compare nothing, where §5 goes by the title; and one whose rest of the branch does not show what was merged. It also reads what was fetched last of a branch that the server has deleted, which `/dev-workflows:conformance` removes.
- **The forms have copies**: the table stands word for word in `epic-writer.md` (*Lines about waiting*) and on the page, whose third row says the same in plain words; the three texts of `NOTHING` stand in `workflows-core:document-lineage` §2, and the one that a run writes, *No other Epic of this PRD*, in `epic-writer.md` and on the page too. Change them all in one commit. A form that was written once goes on being read, since no release rewrites an `epic.md`.
- **A changed wait makes no document behind.** For a kind with `"waits": true` in `lineage-kinds.json`, `lineage.py` leaves what `dependency_lines.py` blanks out of a comparison (`workflows-core:document-lineage` §2). Its `plain` keeps those lines: after such a change the mark `finished:` no longer fits, and `waiting-versions.py` names the branch.
- **`finished:` in the head of an `epic.md` is written by `lineage.py finish` alone**, which `/product-workflows:epics` calls as its last edit before the handoff (`workflows-core:document-lineage` §1 and §5 step 3). It says that the run got to its end, and approves nothing. That command's own *finished Epic*, one that an earlier run left, is another test (its Phase 3).
- **CI holds the time**: `--speed 60` fails where the answer for a PRD of 60 Epics takes longer than a minute.

## `/epic-report`

**`plugins/workflows-core/scripts/epic-report.py`'s module docstring is the single source of truth for what is the report's own**: who owns an Epic, which list it stands in, what stands above and below the lists, open follow-ups, and, for as long as the program gives no states of requests, what Epics ask of each other (`.claude/rules/epic-requests.md`). Each step, reason, wait and command it takes from the program's answer as it stands, and `commands/epic-report.md` states none that the script's file does not hold. It never prints an address of a person or a repository. `assignee:` in the head of an `epic.md` is read for the owner alone: no command asks for it or writes it, and `epic-writer` keeps it as a key of the user's.

## The recommended answers

**`plugins/workflows-core/scripts/answer-recommended.py` holds which recommended options stay with the user (`USERS_OWN`), by the words of the label, which of them the level `threats` takes all the same (`THREATS`), and which marks no level takes (`MARKED`), a mark's reason being read for those and for a text to give alone, and in `/product-workflows:brd-interview` by the fixed sentence each decision of the team closes on (`TEAMS`), since its options are worded anew each time.** A new or reworded `(Recommended)` option that approves, ends a run, throws away, replaces, merges or hands out work, says that a person did or found something, records an acceptance in the user's name, confirms or answers a customer, answers what another Epic asks for, settles what the Epic itself has asked for or leaves to nobody, sets a review's verdict aside, gives an offer's hours or the profile behind them, or needs a text, has to match it: check the label against it in the same change, and add the label to its self-test where a new word is needed. That self-test reads every marked label of the family's commands, references, skills and scripts: it fails on a new one with a word of `WEIGHTY` until its opening words stand in `LEFT`, which a person answers, or in `TAKEN`, and on one of those two that no list holds any more. A new label of these kinds in other words it does not see, nor one a run words itself (`workflows-core:escalation-rules`, *A question the run words itself is marked too*). The switch is what the session was told, a file of its own, and only where it was told nothing the variable `WORKFLOWS_ANSWER_RECOMMENDED`, which background sessions share: no text sends anybody to the shell's profile with it, and a run asks for the level by the script's `level`, never by a look for the file.

**A threat's answer is taken whole or not at all.** At `threats` the hook takes a threat given to another Epic or to the architect, dropped, or accepted as a risk, and its label then says *for the reason above*, or needs no text: a label that would lead to a question in plain text stops the run just where nobody waits, so `THREATS` holds none. **Where the agent that checked a threat differs from the run, the mark says `the check does not bear it out`, in these words**, which `MARKED` leaves to a person. A view of the run that stands in a question's text with no mark is one the hook cannot take and a person overlooks: in two design runs 19 questions had one. The marks stand in `dev-workflows:design-threat-review` part 10 and `product-workflows:create-ard-threat-model`'s rules and steps 6 and 7, the words in both, in this script and in its self-test: reword them in one commit. The notes beside it are on one machine: `specs-git.py`'s `_list_answers` copies them into the specs repository at each run's end (`workflows-core:specs-repo-git` §4, *The automatic answers*), so an answer that no list holds yet is never deleted here.

## Workflow map

```
/epic-report (core)  → [no key: stop] → `scripts/epic-report.py`, which loads `epic-needs.py`: [no repository, no PRD with that key on the default branch, no Epic, or no answer in time: stop] → fetch, the specs first and then the clones of the code → the documents on the default branch, the open branches, this clone and its checkout; lineage.py's check; where the code stands → per Epic what it needs, its next step and what it waits for; the order, the circles, what is behind, what is not decided → the script's own: owners, lists, follow-ups, and what the Epics ask of each other (`Asked of [[<KEY>]]:`, `workflows-core:epic-requests` §1, found by a reading of its own) → [the run holds each request against the passages the script lays beside it] → report   (read-only: no agent, no resolve-address, branch-check, specs-preflight or commit-artifacts, no cost, feedback or resume pointer)
/answer-recommended (core) → [an argument other than on, threats, off, status: stop] → `scripts/answer-recommended.py` writes the session's switch, which wins over `WORKFLOWS_ANSWER_RECOMMENDED` → the `answer-recommended` hook takes the recommended options from there on → each run's `specs-git.py end` lists them in `<PRD-dir>/dev-workflows/answers/`   (typed by the user, never by another run)
```
