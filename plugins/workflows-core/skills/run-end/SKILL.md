---
name: run-end
description: Writes what a command's run leaves in the specs repository at its end (its session feedback, follow-ups, cost entry and resume pointer) in one call of specs-git.py, and says what the run has to word, ask and print.
user-invocable: false
allowed-tools: Bash, Read, Skill, AskUserQuestion
---

# run-end — a run's feedback, follow-ups, cost entry and resume pointer

A script makes these four writes. You word what goes into them, put the questions, and print what the script gives back. It finds each file, leaves out what is logged already, measures the cost, checks that the run still stands in the environment it started in, and keeps your run folder's effects. So read no reference for these steps but what this text names, and load no `session-hygiene env-check` for them.

**The steps it serves**, by the request your command's text makes: `feedback-emission emit-auto`, `emit-bugs` and `emit-block`; any request on `followup-emission` that has you execute its steps; `cost-emission emit-cost`; `run-flags skip-cost`; and `session-hygiene resume-pointer`. **Once this text is in front of you, each later request of one of them is served from it**: call neither the loader nor this skill again, unless a compaction took the text away. A request that only points ahead to a write, as beside a *Context hygiene* block, runs nothing.

**One call for all that is due.** Your command's text says which of the steps this run takes: a run that ends early often takes the cost entry alone, and some commands write no pointer. Take those and no others. Where nothing of your command's own stands between two of them, make them in one call, even where its text gives each a phase of its own. Where something does — a report it prints, a handoff, a folder it closes — make one call for what comes before it and one for what comes after. The end of the specs repository, `commit-artifacts`, is no part of this: it follows as your command says.

## 1. Look first

Make this call where your run resolved a folder and a resume pointer or a follow-up is due, or where it keeps a run folder. In the same turn, read what you need below: `feedback.md` where feedback is due, `followups.md` where the run found something to follow up; where that is only a decision that an Epic relies on, what §2 says of it is enough. Both can be made while the maintenance agent still works.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" --specs "${SPECS_PATH-}" tail look --command /<name> --started <stamp> --input - <<'EOF'
{"key": "<KEY>", "folder": "<the folder>", "level": "<its level>"}
EOF
```

Give it `"misrooted": true` where your run carries that, as below. It writes nothing. Print each entry of its `print`. **Where its `report_only` is `true`, this run may write nothing into the specs repository**: ask nothing below, and make the second call all the same, with all your follow-ups in it; it says what stays in the report. Of the rest of its JSON:

- `items` — what earlier runs left open in their resume pointers and this run has to judge: an earlier *next step*, what names your key or your command, and what waited for a merge that is made, whichever unit it is about. Each has an `id`, its `text`, whether it was that pointer's `next step` or was `carried`, `waiting`, since when, `branches`: each branch of the specs repository that it names, `merged` or `not merged`, and `done`: what speaks for it that it is made. That is the *Last completed* line of later runs of a command it names, on the unit it names, as each run wrote it, five at most, and, for a branch that is gone, the day of its merge. `more` is how many others are open: the script carries them, and you need not see them (`"all": true` shows every one). `read` goes back into the second call as it is.
- `followups` — for each folder, the lines its `follow-ups.md` holds, `open` and `ticked`, and whether it is `writable`. Give `"folders": ["<folder>", …]` beside `folder` where your items go into others.
- `made` — a step that an earlier session of this run made, with its line: leave it out, and print its line where your command prints that step's. Give `"run_folder"` for it, as below. What stands in `begun` needs nothing from you.

## 2. The call

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" --specs "${SPECS_PATH-}" tail finish --command /<name> --started <stamp> --input - <<'EOF'
{"key": "<KEY>", "folder": "<the folder>", "level": "<its level>", "source": "<source>", "plugin_root": "<root>",
 "feedback": {…}, "followups": {…}, "cost": {…}, "resume": {…}}
EOF
```

One Bash call, with a timeout of 300000 ms. The input is one JSON object; a part that is not due is left out.

- `--command` is the command now running, the slash and the name alone. `--started` is the `started` of your last `start` JSON; leave the option out where your run holds none. Where your run took `$SPECS_PATH` from a question, open the call with `export SPECS_PATH='<the value>';`.
- `key` is the run's own, the one its address gave, and `null` only where the run holds none. `folder` and `level` are the `path` and the `level` of the folder that address names, as it stands now, one this run has made included; both are `null` where there is none. `source` is the one your command gives.
- `plugin_root` is the root of the plugin whose command runs, the `${CLAUDE_PLUGIN_ROOT}` of your command's own text, never of this one. It stands for the `plugin_version` your command's text has you pass: read none.
- `"run_folder": "<path>"`, only on a run that keeps one and has finished: the steps before `close-run`, never a stop's.
- `"misrooted": true`, only where your run carries `specs_git: misrooted` from anything but its start.
- `"entry_command": "/<name> (<mode>)"`, only where your command's text gives `command:` with a mode.
- `"docs_repo_slug"` or `"repo_slug"`, only where your command names the documentation or the code repository its entries are filed under.

### `feedback`

`{"entry": "emit-auto", "entries": [{"category": …, "impact": …, "slug": …, "friction": …, "suggested_improvement": …, "redacted": {…}}]}`

Word one entry for each signal of the maintenance agent's report that is about this plugin family: `feedback.md` says which are, what each entry holds, and what has to be taken out of it first. Read it before you word one. The report is the one your command's maintenance step saved, where it saves one. `entry` is `emit-bugs` for the list of defects `--skip-feedback` gives, and `emit-block` for the gap a run halts on, in a call of its own at the halt.

- `category`: `missing-capability`, `wrong-output`, `ambiguous-prompt`, `missing-reference-doc`, `model-routing`, `manual-workaround`, `false-positive`, `docs-ux`, `environment-defect`, `unfollowed-rule` or `other`. Another in the same form only where none fits.
- `impact`: `blocker`, `friction` or `polish`; none on `emit-block`.
- `slug`: two to four words for what went wrong, joined by hyphens, never a value. The same signal has to get the same slug in another run.
- `redacted`: how many values you took out, by kind — `secret`, `email`, `path`, `host` — or left out for none.

With no such signal, `entries` is `[]`. Under `--skip-feedback` with no defect, leave the part out and print the line your command gives for it.

### `followups`

`{"items": [{"line": "<the task line, without its box>", "note": {"heading": …, "body": …}, "folder": …, "level": …}]}`

`followups.md` says what becomes a follow-up, how a line reads, when one stands there already, and how to ask. Compare with what `look` gave, ask its question over the items of the folders that are `writable`, and pass what the user approved. Items of a folder that is not `writable`, and all of them on a run with no folder, go in without being asked about: the script writes none, says so, and hands them back for the report. `note`, `folder` and `level` are left out where an item has none of its own; `"unit_folder"` and `"unit_level"` stand beside `items` where your command names one folder for all. Where the user cancels, the part is `{"items": [], "cancelled": true}`, save where a decision of the next paragraph goes in all the same. Where nothing qualifies, there is no part and no word about it.

**A decision that an Epic relies on, for the architect to make, goes in without a question**, as `{"line": …, "folder": …, "level": "epic", "key": …}`: `line` as it stands in an entry of `architect` that your run's `brief` gave, `folder` and `key` those of that Epic. Leave it out only where an open line that `look` gave for that folder asks for the same decision, for the same PRD and the same document; a ticked line never counts. It is no row of the question: where it is all there is, ask nothing, and where the user picks some of the others, it goes in with them. Where the user cancels the others, `items` holds these decisions alone, without `cancelled`, which the script takes only with no item, and you print `follow-ups: the others were not written — the preview was cancelled` right behind what the call's `print` holds.

### `cost`

`{"phase": "<phase>", "role": "<role>"}`, the two your command gives, `inferred` among them.

- `"target_command"`, `"run_role"` and `"report_only": true`, only where your command passes them.
- Under `--skip-costs` the part is `{"skip": "flag"}`, or `{"skip": "env"}` where the environment set it.

### `resume`

No part on a run that resolved no folder: it writes no pointer.

`{"role": "dev", "completed": "/<plugin>:<name> <args> — command complete", "artifact": "<path in the specs repository>", "next": "<the next command>", "session_name": "<name>", "carry": ["…"], "settled": ["<id>"], "read": [<look's read>]}`

- `role` is the lane of your command: `pm`, `pa`, `pe`, `dev` or `sec`. `completed` names the phase in place of `command complete` where the run stopped in one. An `artifact` that is not on the default branch yet names its branch behind its path, one in another repository names that repository before it, and a run that made none gives `none (read-only)`. `next` is the command your *Next step* names, or `PRD fully processed`. `session_name` only where your own *Context hygiene* block suggests a `/rename`.
- **`settled` holds the ids of the items that are done. Every other item is carried by the script**, with the time it has waited, so you neither copy one nor say that it is still open. What this very run did is done: an earlier *next step* that asked for this command on this unit, in this mode and for the same repository, correction or defect, where it names one; a question it answered. One that waits on the merge of branches alone is done where `branches` holds each of them as `merged`, or `done` names its merge; leave both aside for an item that names another repository, where a branch can have the same name. **`done` proves what it names, and nothing beyond it.** Hold the item's text against it: another unit, a repository, a flag, a correction or a defect in words that the line does not hold, and anything still to be decided, answered, changed or removed, each keeps the item open. For any other, make the check for its kind in `${CLAUDE_PLUGIN_ROOT}/reference-parts/session-hygiene/resume-settled.md`, read before the first such check. An item you cannot show to be settled is left alone.
- `carry` holds what the next phase needs and the document does not say: a decision, an open question, a branch to merge. One line each. A pull request is named by its branch and its repository, a path by its repository and the path in it, and no path of this machine alone.
- No line of yours holds a secret, a person's address, or an address with a login name in it.

## 3. What comes back

- **`print`**: print each entry, in order, as it stands, as your next output, and nothing else for these steps but the one line that §2 gives for a cancelled preview. Where your command's report repeats one of these lines, take it from here.
- **`report`**: text that no file took. Put each into your run's output, whole, in a fence.
- **`ask`**, where it is not `null`: this session left cost entries without a unit. Print `ask.print`, and ask whether they belong to this one, with `ask.choices`. On *Move it*, make the same call with `tail cost-relocate` in place of `tail finish` and `ask.move` as its input; where its `kept` is not empty, say of each file that it stays, and why.
- **`failed`** needs nothing: its lines are in `print`. No step here ever ends a run.
- **`stop`**, of either call, holds a line where another session has taken your run folder over: it is `run-folder.py`'s own. Your run ends there as `workflows-core:run-folder` §2 says of exit 9, and writes nothing more, not even the rest of these steps.
- A line that opens `NOTE: run folder no longer usable` says that the run goes on without its folder: `workflows-core:run-folder` §2, exit 2.

**A line that opens `specs-git: not run (usage: `** names the part and what is wrong with it. Nothing was written, so correct that and make the whole call again. One asks for `invocation`: put it into `cost` as the line writes it, with your command's full name and its arguments as they were typed.

**Where the script cannot start** — no `python3`, any other `not run` line, no JSON — make the steps that are due by hand, each by its own text, read whole: `${CLAUDE_PLUGIN_ROOT}/references/feedback-emission.md`, `followup-emission.md`, `cost-emission.md` and `run-flags.md` §5 beside it, and `${CLAUDE_PLUGIN_ROOT}/reference-parts/session-hygiene/resume-pointer.md`.

A citation of a section of one of these references that this text and the files beside it do not hold is read in the reference itself, by the path above.
