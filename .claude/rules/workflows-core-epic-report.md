---
paths:
  - "plugins/workflows-core/scripts/epic-report.py"
  - "plugins/workflows-core/scripts/answer-recommended.py"
  - "plugins/workflows-core/hooks/**"
  - "plugins/*/commands/*.md"
  - "plugins/*/references/**"
---

# workflows-core — `/epic-report`, and the recommended answers

Loaded when one of the two scripts, a core hook, or any plugin's command or reference file is read: a command's `(Recommended)` options are what the `answer-recommended` hook reads. Split out of `workflows-core.md` for the 20,000-character budget.

**`plugins/workflows-core/scripts/epic-report.py`'s module docstring is the single source of truth for what `/workflows-core:epic-report` reads and how it tells a step, an owner and the next command.** It reads refs by their full names and never a checkout, save the answers `lineage.py` takes from one, and never prints an address of a person or a repository. `assignee:` in the head of an `epic.md` is read there alone: no command asks for it or writes it, and `epic-writer` keeps it as a key of the user's.

**`plugins/workflows-core/scripts/answer-recommended.py` holds which recommended options stay with the user (`USERS_OWN`), by the words of the label, which of them the level `threats` takes all the same (`THREATS`), and which marks no level takes (`MARKED`), a mark's reason being read for those and for a text to give alone, and in `/product-workflows:brd-interview` by the fixed sentence each decision of the team closes on (`TEAMS`), since its options are worded anew each time.** A new or reworded `(Recommended)` option that approves, ends a run, throws away, replaces, merges or hands out work, says that a person did or found something, records an acceptance in the user's name, confirms or answers a customer, answers what another Epic asks for, sets a review's verdict aside, gives an offer's hours or the profile behind them, or needs a text, has to match it: check the label against it in the same change, and add the label to its self-test where a new word is needed. That self-test reads every marked label of the family's commands, references, skills and scripts: it fails on a new one with a word of `WEIGHTY` until its opening words stand in `LEFT`, which a person answers, or in `TAKEN`, and on one of those two that no list holds any more. A new label of these kinds in other words it does not see, nor one a run words itself (`workflows-core:escalation-rules`, *A question the run words itself is marked too*). The switch is what the session was told, a file of its own, and only where it was told nothing the variable `WORKFLOWS_ANSWER_RECOMMENDED`, which background sessions share: no text sends anybody to the shell's profile with it, and a run asks for the level by the script's `level`, never by a look for the file.

**A threat's answer is taken whole or not at all.** At `threats` the hook takes a threat given to another Epic or to the architect, dropped, or accepted as a risk, and its label then says *for the reason above*, or needs no text: a label that would lead to a question in plain text stops the run just where nobody waits, so `THREATS` holds none. **Where the agent that checked a threat differs from the run, the mark says `the check does not bear it out`, in these words**, which `MARKED` leaves to a person. A view of the run that stands in a question's text with no mark is one the hook cannot take and a person overlooks: in two design runs 19 questions had one. The marks stand in `dev-workflows:design-threat-review` part 10 and `product-workflows:create-ard-threat-model`'s rules and steps 6 and 7, the words in both, in this script and in its self-test: reword them in one commit. The notes beside it are on one machine: `specs-git.py`'s `_list_answers` copies them into the specs repository at each run's end (`workflows-core:specs-repo-git` §4, *The automatic answers*), so an answer that no list holds yet is never deleted here.

## Workflow map

```
/epic-report (core)  → [no key, or none the default branch holds as a PRD's: stop] → `scripts/epic-report.py`: fetch, then the Epics, their steps, owners, open branches, dependencies, gaps and what they ask of each other (`Asked of [[<KEY>]]:`, `workflows-core:epic-requests` §1, found by a reading of its own), read off the default branches as git objects → [lineage.py check×1 per unbuilt Epic, four at a time] → [the run holds each request against the passages the script lays beside it] → report   (read-only: no agent, no resolve-address, branch-check, specs-preflight or commit-artifacts, no cost, feedback or resume pointer)
/answer-recommended (core) → [an argument other than on, threats, off, status: stop] → `scripts/answer-recommended.py` writes the session's switch, which wins over `WORKFLOWS_ANSWER_RECOMMENDED` → the `answer-recommended` hook takes the recommended options from there on → each run's `specs-git.py end` lists them in `<PRD-dir>/dev-workflows/answers/`   (typed by the user, never by another run)
```
