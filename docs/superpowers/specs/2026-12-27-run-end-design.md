# The end of a run, written by a script

The small step of TAIL-G1 (`docs/superpowers/to-fix.md`). The maintainer chose it on 2026-12-27 over rewriting the end of every command and over dropping the script. It builds on `docs/superpowers/specs/2026-12-08-tail-g1-shared-end-of-run-design.md` (below: the first design) and on what its batch 1 released, `plugins/workflows-core/scripts/specs_git_tail.py`.

## What and why

A command that is done writes four things into the specs repository: feedback, follow-ups, its cost entry and a resume pointer. Today the run reads the rules for each, 39,000 to 78,000 characters apiece, and makes the writes by hand, one step after another. Two things cost: the text it reads, and above all the turns, since every turn reads the whole conversation again.

Now a script makes the four writes in one call, and the run reads one short text. The run keeps what needs judgement: what the feedback says, which follow-ups to offer, which open item of an earlier run is settled.

**Goals.** Fewer turns and less text at the end of every command that asks for these steps through the `reference` loader. No write, line or question of today is lost.

**Not goals.** No command's text changes. No tail profile, no use of `end --profile`, no record of which run wrote which entry. The commands of `workflows-core` that read these references by their path (`/feedback`, the three `/prompt*`, `/frames`, `/diagnose-session`) go on writing by hand; `/feedback`, `/prompt`, `/frames` and `/diagnose-session` reach the script under `--skip-costs`, and `/frames` under `--skip-feedback`, which they ask the loader for.

**What would make it a failure.** A cost entry counted twice; an open item of a pointer lost; a run that stops because of its end.

## Approaches

- **One skill of its own, one call for all the steps that are due (chosen).** The skill `run-end` says what to compose and gives one call, `specs-git.py tail finish`.
- **The `specs-git` skill gains the entry points,** as the first design had it. That text is full (51,996 of 52,000 characters), and every start would carry the end's text.
- **One script call for each step.** Less to build, but it repeats the shared input four times and keeps the turns.

## The design

### The routing

The loader sends these requests to `run-end` and reads no reference for them: `feedback-emission emit-auto`, `emit-bugs` and `emit-block`; `cost-emission emit-cost`; `run-flags skip-cost`; `session-hygiene resume-pointer`; and every request on `followup-emission`. Any other citation of the five references reads what it reads today. Once the skill's text is in the conversation, a later request of these is served from it with no call.

`scripts/reference-parts.py check-citations` holds that the loader names exactly these requests, that each exists, and that the skill speaks of each.

### The two calls

- **`tail look`** writes nothing in the repository. It returns what the run has to judge: the items of the folder's open pointers that concern it, each with an id and the time it has waited since, and how many others there are; the lines `follow-ups.md` holds, and whether it can be written; and, on a run that keeps a run folder, which of the steps an earlier session made already.
- **`tail finish`** takes one JSON object: what the steps share, and a part for each step that is due: `feedback`, `followups`, `cost`, `resume`. It checks the whole input before it writes anything, so a wrong input never leaves half an end behind. Then it makes the parts in the order of the first design. One that fails is said, and the next is made. It returns the lines to print, in order, and a question where one is due.

### Decisions

1. **The script carries, the run settles.** The run names the items that are settled; every other open item goes into the new pointer by itself, its waiting time with it, equal items once, with the time since when it was last asked for (until 1.196.0 the earliest). A run that names nothing loses nothing. The list can be long, so a run is shown only what concerns it: an earlier *Next step*, what names its key, what names its command and no key, and what waited for a merge that is made; it fits one call's output.
2. **Each line of a pointer is redacted by itself.** `redact_text` can cut from an address through an `@` further on, across lines, and could take an item, or the *Next step*, with it. By line it cannot. A line of the run's own that the redaction would change is refused before anything is written, and the run words it without the address; an item that an earlier pointer holds is carried as the redaction leaves it.
3. **The transcript is the session's own**, found by `CLAUDE_CODE_SESSION_ID` in any project folder of Claude Code's own folder (`CLAUDE_CONFIG_DIR`, else `~/.claude`). Comparing the typed arguments stays for a session with no such variable. `cost-emission` §1 says the same from now on.
4. **A claim carries its time**, `--claim /name@<ceded_at>`, as `cost-emission` §13.3 has had it since 2026-12-25.
5. **Pending cost files follow §9 of today**: only this session's own is offered, once a session; every other is counted in one line.
6. **The run folder's guard is the script's.** Each step's effect and fact are read and recorded by the call, through `run-folder.py`. A cost step an earlier session began is not measured again. Where another session took the folder over (exit 9), the call writes nothing and says that the run stops.
7. **The environment check** of the first design stands before each write, so nobody loads `session-hygiene env-check` for the end.
8. **Where the script cannot start, the run does it by hand** from the reference, as today.

### What a run reads

The skill's own text, at most 16,000 characters, with the call and the common case. Beside it, generated by `reference-parts.py` from the references, so that no rule stands twice:

- `feedback.md`: `feedback-emission` §1.1 (what is taken out of an entry), §4 and §4.1 (what is worth an entry);
- `followups.md`: `followup-emission` §1, §3, §5, §6 and §7, read only where the run has something to offer;
- `session-hygiene`'s new part `resume-settled`: when an item is settled, read only where `look` returned an open item.

### What closes with it

- A cost entry, a pointer or feedback written after the pull request of the deliverable is open stays as it is: the run's last commit goes into the next request, or the session branch's.
- MIDRUN-LATEWRITE moves to `docs/superpowers/accepted-limits.md`: it is rare and loses nothing.
- TAIL-G1 narrows to its later batches, with CENSUS-ROWS in it: whether the commands' own texts are worth rewriting is measured on real runs with this step first.

## The build

1. **The script** (`specs_git_tail.py`, `specs_git_lines.py`, `specs-git.py`'s command line): decisions 1 to 7, the two calls; each with its checks in the `tail_*` groups and at least one mutant in a new group `tail_finish`.
2. **The texts**: the skill, the two generated files, the new part of `session-hygiene`, the loader and its rules; the five references each say that these entry points run in a script and what a run does by hand.
3. **The gate**: `reference-parts.py`, with its own cases.
4. **The rest**: rules files, documentation pages, changelog, `to-fix.md`, `accepted-limits.md`.

**Input most likely to bite a person, each with a check:** an item with an address in it; two sessions that write a pointer in the same folder; a run resumed after its cost step began; a specs folder that is read-only; an input with one wrong part beside three right ones.

## Done when

Every text that requests one of these entry points is served; a played run of each kind (finished, stopped early, resumed, `--skip-costs`, `--skip-feedback`, no key, read-only) leaves the same files as the text by hand asks for; every gate is green. What it saves is measured afterwards on real runs, and only then is a word said about the commands' texts.
