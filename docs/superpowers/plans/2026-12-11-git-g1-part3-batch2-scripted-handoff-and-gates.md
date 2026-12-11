# GIT-G1 Part 3, batch 2a — the scripted gates, and the question a command typed mid-run asks — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**This file is the first of batch 2's two plans.** Batch 2 is split by entry point, as the design's §5.2 allows (design questions, P1): this plan, 2a, scripts `require-on-main` and `branch-check` and puts the start's open-run question in; `2026-12-11-git-g1-part3-batch2b-scripted-handoff.md`, beside it, scripts `handoff-to-main` and is planned on this plan's interfaces. Each ships on its own.

**Goal:** Every caller of `phase-handoff`'s two gates runs them through `specs-git.py` and the `specs-git` skill, and a pipeline command typed while another run of the session is open on HEAD's branch asks before it starts — closing ROWB-G1, RESOLVE-BEFORE-FETCH, RO-SIZE with LB18, D15's first three bullets, and MIDRUN-HANDOFF save its reverse order.

**Architecture:** A new module, `plugins/workflows-core/scripts/specs_git_handoff.py`, holds `phase-handoff`'s entry points as code, loaded only by their subcommands, as `specs_git_tail.py` is; `specs-git.py` keeps the open-run test and the start, which gain the question, and gains the parsers. Every line the new code prints is worded in PH or SRG first and pinned in `specs_git_lines.py`. The `reference` loader routes `phase-handoff require-on-main` and `phase-handoff branch-check` to the skill, so every caller switches at once; PH keeps its step-by-step text for a run where the script cannot start.

**Tech Stack:** Python 3 standard library; git ≥ 2.38; `gh` where present (rows D and E); the repository's gate chain.

**Spec:** `docs/superpowers/specs/2026-11-13-git-g1-part3-design.md` (§2's P2, P4, L1, L3, L6, L7, L8; §4; §5.2; §7; §8; §9's *Batch 2*), with its parent `docs/superpowers/specs/2026-11-08-git-g1-shared-specs-git-design.md` (§5.4, §5.5), and the answers in `docs/superpowers/specs/2026-12-11-git-g1-part3-batch2-design-questions.md` (*the questions* below). The `to-fix.md` entries this plan closes: ROWB-G1, RESOLVE-BEFORE-FETCH, RO-SIZE and LB18, D15 (bullets 1–4), MIDRUN-HANDOFF (narrowed to its reverse order). Below, PH is `plugins/workflows-core/references/phase-handoff.md`, SRG `plugins/workflows-core/references/specs-repo-git.md`, the script `plugins/workflows-core/scripts/specs-git.py`, the module `plugins/workflows-core/scripts/specs_git_handoff.py`, the lines `plugins/workflows-core/scripts/specs_git_lines.py`, the state `plugins/workflows-core/scripts/specs_git_state.py`, the selftest `scripts/selftests/specs_git_selftest.py`, the mutants `scripts/selftests/specs-git-mutants.json`, and the skill `plugins/workflows-core/skills/specs-git/SKILL.md`.

**Open questions this plan rests on.** Lines that rest on a maintainer's question carry its id: `[M1]` (ROWB-G1, option A), `[M2]` (RESOLVE-BEFORE-FETCH, option A), `[M3]` (the stop's tail, option A), `[M6]` (the release waits for the DOC-D-G1 session's word). An answer other than the recommended one changes those lines only.

**Base:** branch `feat/git-g1-p3-batch2a`, cut from `origin/main` after bug batch B78 (`fix/b78-handoff-nopr-untracked`) has merged, in a worktree of its own under the session's scratchpad; never `git checkout` in the shared checkout. Line numbers in this plan are at `77c8145fc` and are re-derived after Task 1's merge.

## Global Constraints

Carried from Part 2a's plan and Part 3 batch 1's:

- Python 3 standard library only. One JSON object on stdout per call; exit 0 when it ran, whatever it found; exit 2 only before its first write, with exactly one `specs-git: not run (<reason on one line>)` line on stderr, never a traceback; a usage error's line begins `specs-git: not run (usage: `.
- `--specs <root>` is the repository's top level for every new subcommand, as for Part 1's primitives.
- **The script asks nothing.** A call that needs an answer returns the lines to print above the question and the array, in an `ask` object, and changes nothing; a later call carries the answer.
- **Every line the new code prints is a template** in the lines module, worded in PH (or, for the start's question, SRG §3.5) first, and found there verbatim by a pin check in the `lines` group. A line the reference leaves unworded is worded there in the same task, before the code that prints it.
- **Bounded calls.** Every `fetch`, `pull`, `ls-remote` and `gh` call runs through `sb.git_bounded` or `bounded.py`'s mechanism: fetch and pull 60 s, `ls-remote` and `gh` 30 s. `gh` runs with `GH_PROMPT_DISABLED=1` and `-R <owner/repo>` from `owner_repo_of`.
- **Paths are data.** Every path a new subcommand takes is `--path=<p>` (the `=` form) or a NUL-terminated `--paths-from` file, handed to git as `:(literal)` pathspecs in an argument list, and shown through `shown_path`, as `handoff-stage` does.
- **The selftest touches no real home and no real session**: every case sets `HOME` and `CLAUDE_CODE_SESSION_ID` under its temporary directory (`world`), and a fake `gh` on `PATH` where `gh` is reached.
- **Record identity is not rewritten** (the design's P2): no new call infers which run it belongs to; every call that reads or writes the run's record names it by `--started`.
- **The exempt set is held once**, in the script (`ASK_EXEMPT`); nothing else lists it (L3).
- **Budgets**, measured as `len(open(f, encoding='utf-8').read())`: every `.claude/rules/*.md` under 20,000, `CLAUDE.md` under 36,000, after every task that touches either; `CLAUDE.md` gains nothing in this batch. Re-derive every number written into a rules file against the tree, with the command beside it.
- **Off-limits files** (`common-constraints.md`): `plugins/product-workflows/commands/brd-intake.md`, both `question-budget.md`, `question-planner.md`, `answer-applier.md`, everything under `plugins/docs-workflows/`, `plugins/workflows-core/references/bounded-run.md`, `session-hygiene.md` and its `reference-parts/session-hygiene/`, and `to-fix.md`'s DOC-D-G1 entries. A change one of them needs is written as a request in the task's report and the batch's record, with the exact change, and listed as open.
- **`plugins/workflows-core/reference-parts/` is generated** by `python3 scripts/reference-parts.py generate`, never edited.
- **Prose is never hard-wrapped** in new text; a reference's existing hard-wrapped block keeps its style where edited in place.
- **Identity quarantine and vendor neutrality**: no text names a tracker, the organisation this plugin came from, or, on a `docs/` page, a marketplace; no `§`, decision id or `<plugin>:<reference>` token on a `docs/` page (check 25).
- **Scratch:** `TMPDIR` is a folder under the session's scratchpad for every command; never `/tmp`. Throwaway repositories for probes are made there, with `GIT_CONFIG_GLOBAL=/dev/null` and invented data.
- **Commits.** Immediately before each, `git branch --show-current` prints `feat/git-g1-p3-batch2a`. Subjects `feat(git-g1-p3b2a): …`, `docs(…)` or `release(…)`; each message ends with the `Co-Authored-By` line of the model that wrote it. A new file under `.claude/` is added with `git add -f`. Implementers never push; pushing the branch and opening its pull request are the controller's, after the final whole-branch review's fix wave, and the merge is the maintainer's, which waits on M6 `[M6]`.
- **Gates**, from the worktree root, in the background, read by the printed `EXIT=` line: `SPECS_GIT=1 bash <scratchpad>/gates-noself.sh > <scratch>/gates.log 2>&1; echo "EXIT=$?" >> <scratch>/gates.log`. It must end `EXIT=0` with `validate-catalog` at `0 error(s), 0 warning(s)`. A task that changes `scripts/check-docs.sh` also runs `./scripts/check-docs.sh --selftest`.
- **Versions are derived at release time** (Task 13), never taken from this plan. **The verification record is written last** (Task 14).

## Review Focus

1. **A run the user abandoned with Esc, then a pipeline command typed in the same session.** The question names the abandoned run, with its command and its `started`; *Finished or abandoned* lets the new command start as a plain start, and the abandoned run's record stays where its own end, should the user go back to it, finds it. Test: Task 3's `ask_finished_end_finds_record`.
2. **Several open runs at once — another command's record and this command's own parked one.** One question names both; one answer covers both; a run that opened between the question and the answer is asked about again, never ended unseen. Test: Task 3's `ask_several` and `ask_new_open_between`.
3. **A gate on a read-only mount, under `misrooted`, offline, or on a specs tree inside a larger repository.** Eleven of the twelve rows reach the verdict the prose gives, row C stops naming the mount, and every object name is `<ref>:./<path>`. Test: Task 5's `rom_read_only`, `rom_misrooted`, `rom_offline`, `rom_nested_tree`.
4. **A gated path holding a space, a quote, a backtick, `$(`, a leading `-`, a line feed or bytes that are not UTF-8.** It is a path and nothing else: no shell word is built from it, and every line shows it as `shown_path` does. Test: Task 5's `rom_hostile_paths`.
5. **A gate that runs a phase or more after the preflight (`/ready`, `/epics`, `/specify` Step A, `/brd-proposal`), after a compaction, with no session id, or twice in one run.** It names its record by `--started`; with no session id it classifies every row that needs no record, as the prose does; a second call in one run neither asks again about a run the user already ended nor repeats the untracked-copy line's side effects. Test: Task 5's `rom_no_record`, Task 7's `rom_repair_twice`.

---

## Rulings this plan takes

The questions' P1 to P22 are this plan's rulings. Four more, made writing it:

- **R1 — one module for the whole reference.** The gates go in `specs_git_handoff.py`, which batch 2b extends with the handoff (P11). *Cost if wrong:* a later split.
- **R2 — no gate-results field yet.** The design's §5.2 lists "the gate results a later step reads"; no step reads one in this batch or in 2b's plan, so no field is added (YAGNI). The first reader adds it. *Cost if wrong:* a field added later.
- **R3 — the stop's four parts get a fixed frame.** Today a run composes each `require-on-main` stop from PH §4.4's four parts; scripted, PH words one frame for every stopping row and the script fills it (Task 6). *Cost if wrong:* wording, reviewed in Task 6.
- **R4 — under an open run, every `require-on-main` remedy names nothing to run**, not only those naming a switch, a merge or a pull: row C′'s commit, set-aside and discard commands would act on files that may be the open run's work in progress (the design's §4.4, *Remedies*, read by its class). *Cost if wrong:* a C′ stop under an open run names less than it could.

## File map

- Create `plugins/workflows-core/scripts/specs_git_handoff.py` — the gates (`require_on_main`, `repair`, `branch_check`, `branch_switch`), the open-run read every moving call makes (`others_open`), `ignored`, `locate`.
- Modify `plugins/workflows-core/scripts/specs-git.py` — `ASK_EXEMPT`; the start's question and `--ended`; the re-run's test; the parsers of `require-on-main`, `branch-check`, `locate`, `ignored`, `ask-exempt`; `_handoff_host()`.
- Modify `plugins/workflows-core/scripts/specs_git_lines.py` — `PH_T` with `ph_pins()`, and the question's templates in `T`.
- Modify `plugins/workflows-core/scripts/specs_git_state.py` — `ended_by` on a record a question ended (Task 3), and the docstring.
- Modify `scripts/selftests/specs_git_selftest.py` — groups `ask`, `rom`, `rom_repair`, `bcheck`, `locate`; checks in `lines`, `skill`, `midrun`.
- Modify `scripts/selftests/specs-git-mutants.json` — one mutant per new group and per Task's named check families; stale ones rewritten.
- Modify PH (§3, §4.4, §6, the `reference-entry-files` block), SRG (§3.5, §7), the skill, `plugins/workflows-core/skills/specs-git/gates.md` (new: the few lines a run reads to act on a gate's JSON), the loader `plugins/workflows-core/skills/reference/SKILL.md` and `entry-files.md`.
- Modify `scripts/reference-parts.py` (`check-citations`' loader paragraph, `check-questions`' start-call test) and its fixtures.
- Modify `workflows-core:addressing` §3 (the not-found stops' `locate` call), and each command file the census (Task 9) lists, save off-limits ones.
- Modify `plugins/product-workflows/commands/update-spec.md` (D15's read in its pending-change test).
- Modify `.claude/rules/workflows-core-git.md`; create `.claude/rules/workflows-core-git-callers.md`; modify the six other rules files whose `paths:` name `specs_git_tail.py`, and `workflows-core-handoff.md`'s authority paragraph.
- Modify `docs/maintainers/rationale.md` (`stay-landing`), `docs/superpowers/to-fix.md`, `docs/superpowers/to-test-on-real-project.md`, the `docs/` pages the sweep lists.
- Modify `plugins/workflows-core/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, the CHANGELOGs of every plugin whose shipped file changed.
- Create `docs/superpowers/verification/<release day>-git-g1-part3-batch2a.md`, with its rulings and ledger files.

## The pins — the start's question and the wait line, as SRG §3.5 will word them

Written into SRG §3.5 in Task 3 before any code prints them, exactly so, and pinned. `<runs>` renders each open run as `<command>, started <started>[ with <keys>]`, `<keys>` its key set joined by ` and `, the bracketed part dropped where it holds none, the runs joined by `; `. `<this command>` is the command now starting, `<branch>` HEAD's.

- `ask.open-run`, printed immediately above the array: `Another run of this session is still open on <branch>: <runs>. <this command> starts nothing beside a run still in progress, so say whether it is.`
- The array, a fenced `choices:` line in SRG §3.5, presented verbatim; neither option carries `(Recommended)` (P12): `choices: ["Finished or abandoned — end its protection and go on", "Still in progress — stop <this command> here"]`
- `ask.stopped`, the stop on the second option: `Run stopped: <runs> is still in progress on <branch>, so <this command> did not start. Finish that run, then type <this command> again; if you stopped it and will not go back to it, type <this command> again and answer "Finished or abandoned".`
- `ask.wait`, a moving call's line on the second option (P8): `Nothing moved: <runs> is still in progress on <branch>, so <the move> waits. Say when to go on, and the run makes it again.` `<the move>` is one of `row C's repair`, `the switch to <target>`, `the re-run's switch back to <target>`; batch 2b adds `the handoff's switch to <target>`.

---

### Task 1: Merge `main`, and re-baseline

**Files:** none of the tree's own; the merge commit.

**Interfaces:**
- Produces: the base every later task's line numbers, counts and sizes are read against, recorded in the task report.

- [ ] **Step 1: Merge.** Once B78 has merged, `git merge origin/main` (never a rebase). Where TAIL-G1's batch 2 or a DOC-D-G1 release has also merged, the same merge takes it.
- [ ] **Step 2: Re-derive, and record in the report.** The full selftest's PASS line (`python3 plugins/workflows-core/scripts/specs-git.py --selftest | tail -1`); `python3 scripts/selftests/mutants.py --check`'s last line; `wc -c` of PH, SRG and the three files under `plugins/workflows-core/reference-parts/phase-handoff/`; the three caller counts of the questions' *What was measured*, by the same commands; the character counts of `CLAUDE.md` and every rules file Task 2 touches; `workflows-core`'s version. Read B78's diff of PH (§2.2, §2.3, §2.6, §4.1, §3.3's row C) and of the loader, and say in the report which of this plan's tasks it touches and how.
- [ ] **Step 3: Read, with the Read tool, so the rules load:** `CLAUDE.md`; PH (one range); SRG (one range); `specs-git.py` (one range, `offset` and `limit`); `scripts/selftests/specs_git_selftest.py` (one range); `.claude/rules/plugin-updates-coupling.md`.
- [ ] **Step 4: Run the gates** (Global Constraints). Expected: `EXIT=0`. A red gate on the merged base is reported and stops the task.

---

### Task 2: Room in the rules files, and the module's place

**Files:**
- Create: `.claude/rules/workflows-core-git-callers.md`
- Modify: `.claude/rules/workflows-core-git.md` (line 33's bullet moves out; the *Split out* sentence names the new file; `paths:` gains the module)
- Modify: the `paths:` of `.claude/rules/specs-git-selftest.md`, `workflows-core-handoff.md`, `workflows-core-read-only.md`, `workflows-core-tail.md`, `workflows-core-tail-calls.md`, `workflows-core.md`
- Create: `plugins/workflows-core/scripts/specs_git_handoff.py` (its docstring and `VERSION = 1` only)

**Interfaces:**
- Produces: `specs_git_handoff.py`, loaded by `_load_module("specs_git_handoff")`; every rules file that loads with the script's modules loads with it.

- [ ] **Step 1: Measure.** `python3 -c "print(len(open('.claude/rules/workflows-core-git.md',encoding='utf-8').read()))"` and the same for the six others. Record each.
- [ ] **Step 2: Move the bullet.** The *Invariants* bullet opening ``Every git invocation is `git -C "$SPECS_PATH"` `` moves word for word into the new file, under a heading and an opening sentence saying it was split out of `workflows-core-git.md` for room; its frontmatter is `workflows-core-git.md`'s `paths:`, byte for byte, plus the new module. `workflows-core-git.md` keeps a one-line pointer bullet in its place and names the new file in its *Split out* sentence. (Questions, P18.)
- [ ] **Step 3: Add the module's path** — `  - "plugins/workflows-core/scripts/specs_git_handoff.py"` — after the `specs_git_tail.py` line of every rules file whose `paths:` names that file (`grep -l 'specs_git_tail.py' .claude/rules/*.md` lists them). Write the module's docstring: it holds `workflows-core:phase-handoff`'s entry points as code, loaded only by their subcommands, every line it prints a template of `specs_git_lines.PH_T`; Python standard library only.
- [ ] **Step 4: Verify.** Re-measure all eight rules files: each under 20,000, `workflows-core-git.md` at least 1,500 below its Step 1 count. `python3 scripts/validate-catalog.py`: `0 error(s), 0 warning(s)` (it fails a `paths:` glob matching no file, which the new module now satisfies).
- [ ] **Step 5: Commit.** `git branch --show-current`, then `git add -f .claude/rules/workflows-core-git-callers.md` with the other files, and `git commit -m "docs(git-g1-p3b2a): room in the git rules file; the handoff module's place"`.

---

### Task 3: The start's question (P4, L3, L8)

**Files:**
- Modify: SRG §3.5 (the question, its array, its two answers, the stop and the three ends; §7's record fields), the script (`ASK_EXEMPT`, `start`, `ask-exempt`), the lines (`T`'s `ask.*`), the state (`ended_by`), the skill (`## The question at the start`), the selftest (group `ask`), the mutants.

**Interfaces:**
- Consumes: `_open_run(rec, head, top, now)`, `state.others`, `state.mine`, `state.park(session, command, protects)`, `state.stop_protecting(path)`, `state.records(session)`.
- Produces: `ASK_EXEMPT = ("/diagnose-session", "/feedback", "/prompt", "/prompt-brainstorm", "/prompt-grill-me")` in the script.
- Produces: `open_runs_of(state, session, head, top, now, own=None) -> list[(path, rec)]` in the script — every record of the session, every command's, parked ones included, save the one at `own`, that `_open_run` passes, oldest `started` first.
- Produces: `end_protection(state, session, command, found, stamps) -> list[str]` in the script — for each `(path, rec)` of `found` whose `started` or a `started_before` entry is in `stamps`: this command's record at `state.path(session, command)` is parked with `protects=False`; any other record, parked or not, is marked by `state.stop_protecting(path)`; each such record gains `ended_by: {"command": <command>, "at": <now STAMP>}`. Returns the stamps it ended.
- Produces: every start JSON gains `ask`, null on every call that does not ask.
- Produces: `start(…, ended=())` — a first start (a plain start; a `--resume` or `--rerun` that finds no record of its own) of a command outside `ASK_EXEMPT`, where `open_runs_of` finds a run not named in `ended`, saves nothing and returns `{"ask": {"kind": "open-run", "runs": [{"command", "started", "keys", "branch"}…], "print": [<ask.open-run>], "choices": [<the two options>], "on": {"1": {"run": "<the same start call, with --ended <stamp> for each run>", "timeout_ms": 600000}, "2": {"print": [<ask.stopped>], "stop": true}}}, "print": [], "started": null}`, every other field of the start JSON null. `on["1"].run` is built as `next.run` is (`_resume_next`), every value quoted. Where every run it finds is named in `ended`, it calls `end_protection` first, then starts as a plain start.
- Produces: the CLI `start … [--ended <stamp>]...`; `--ended` with `--resume --started` is a usage error (Task 4 gives it to `--rerun`). And `specs-git.py ask-exempt`, printing `{"exempt": [ASK_EXEMPT, sorted]}`, which needs no `--specs`.
- Produces: the record field `ended_by` (null, or `{command, at}`), in `state.FIELDS` and its docstring.

- [ ] **Step 1: Word it in SRG first.** In SRG §3.5, after *A run typed mid-run*'s opening paragraph, a paragraph *A pipeline command asks first*: the rule (the design's §4.1), the exempt five by name, L8's first-start rule, the line, the array and the stop exactly as *The pins* give them, the answer's effect on records (P3), that a free-text answer is normalised into one of the two or asked again, and that on *Still in progress* the command takes its *Ending early*'s refusal tail, its end writing nothing under the open run `[M3]`. Where the script cannot start, or the session has no id, the run asks the same question on §3.5's existing prose trigger (another run of this conversation has printed its preflight's `Environment:` line and no `Specs repo:` line since) before it runs its start by hand, and on its first answer goes on with no record to mark (the questions' P6). Rewrite the paragraph's neighbours whose premise moves (sweep in Task 11): *A run typed mid-run* now opens "A logging command typed while …", since no other command is typed mid-run after the question; *The same command typed twice* keeps M1's key-set rule for the five alone. §7's field list gains `ended_by`.

- [ ] **Step 2: Write the failing checks** in a new group `ask`, its function `scenarios_ask(tmp)`, built on `world`, `seed` and `start_` as `scenarios_midrun` builds them, every expected line rendered from the pins (`lines.fill`), never by the code under test:

The first world: `/specify --key ACME-1` started and left open on `main` (`spec_started` its `started`), then `/create-ard --key ACME-1` started (`got`). `CHOICES` is the fenced array read out of SRG §3.5 by the test, its `<this command>` filled with `/create-ard`.

```python
runs = "/specify, started %s with ACME-1" % spec_started
check(got["ask"]["kind"] == "open-run" and got["started"] is None and record(env, "/create-ard") is None,
      "ask_asks: a pipeline command typed under an open run saves nothing and asks (%r)" % got)
check(got["ask"]["print"] == [lines.fill("ask.open-run", {"<branch>": "main", "<runs>": runs,
                                                          "<this command>": "/create-ard"})]
      and got["ask"]["choices"] == CHOICES,
      "ask_line: the line above the array and the array are the pins' (%r)" % got)
check(again["started"] and rec_spec.get("protects") is False and rec_spec.get("ended_by", {}).get("command") == "/create-ard",
      "ask_finished: --ended marks the other command's record unprotecting in place and starts (%r)" % again)
check(run_end(env, "/specify", "--started", spec_started)["print"][-1].startswith("Specs repo:"),
      "ask_finished_end_finds_record: the ended run's own end still finds its record (%r)" % end)
check(got["ask"]["on"]["2"] == {"print": [lines.fill("ask.stopped", {"<branch>": "main", "<runs>": runs,
                                                                     "<this command>": "/create-ard"})], "stop": True},
      "ask_in_progress: the second option's stop line and stop flag (%r)" % got)
check(len(got["ask"]["runs"]) == 2, "ask_several: one question names both open runs (%r)" % got)
check(third["ask"] and [r["started"] for r in third["ask"]["runs"]] == [newer],
      "ask_new_open_between: a run opened after the question is asked about, never ended unseen (%r)" % third)
check(parked["parked"] is True and parked["protects"] is False and again["started"],
      "ask_same_command: the same command typed again is asked, and its earlier record is parked unprotecting (%r)" % parked)
check(rerun_got["ask"] is None,
      "ask_rerun_not_asked: a --rerun that finds its record is not asked at its start (%r)" % rerun_got)
check(resumed["ask"] is None,
      "ask_resume_not_asked: a --resume that finds its record is not asked (%r)" % resumed)
check(remade["ask"]["kind"] == "open-run",
      "ask_remade_first_start: a --resume that finds no record of its own is a first start, and asks (%r)" % remade)
check(fb["ask"] is None and fb["midrun"]["command"] == "/specify",
      "ask_logging_unchanged: /feedback typed mid-run is not asked and is typed mid-run as 1.84.0 ships (%r)" % fb)
check(all(os.path.isfile(cmd_file(c)) for c in ASK_EXEMPT),
      "ask_exempt_exist: every name in ASK_EXEMPT is a command the tree holds (%r)" % ASK_EXEMPT)
check(cli("ask-exempt")["exempt"] == sorted(ASK_EXEMPT), "ask_exempt_cli: ask-exempt prints the set")
check(one_not_run_line(bad) and bad["_err"].startswith("specs-git: not run (usage: "),
      "ask_ended_usage: --ended with --resume --started is a usage error (%r)" % bad)
```

`bad` is `start_(env, "/specify", "--resume", "--started", spec_started, "--ended", spec_started)` on a world where `/specify`'s record stands.

`cmd_file(c)` finds `plugins/*/commands/<name>.md` under the repository three levels above `HERE`. Register the group after `midrun` in `GROUPS`.

- [ ] **Step 3: Run it to see it fail.** `GITHUB_ACTIONS= python3 plugins/workflows-core/scripts/specs-git.py --selftest --group ask | head -20`. Expected: `specs-git selftest: FAIL (partial: ask)`, every `ask_` label but `ask_logging_unchanged` among the failures.

- [ ] **Step 4: Implement** `ASK_EXEMPT`, `open_runs_of`, `end_protection`, the `ended` parameter and the CLI flag, the templates in `T` and their pins, and the skill's `## The question at the start`: where the start JSON holds `ask`, print `ask.print` verbatim, present `ask.choices` verbatim as an `AskUserQuestion` call, normalise a free-text answer into one of the two or ask again, and on the first make `ask.on["1"].run` as the start call, with `timeout_ms` as its timeout; on the second print `ask.on["2"].print` and end the run as the command's *Ending early* ends a stop a shared reference leads it to take `[M3]`. `open_runs_of` replaces the inline search in `start` for the first start's `midrun` too, which must keep finding, for a logging command, exactly what 1.84.0 finds (the `midrun` group must stay green).

- [ ] **Step 5: Run the groups.** `--group ask --group midrun --group start --group state --group lines --group skill`. Expected: PASS for each, `partial:` naming all six.

- [ ] **Step 6: Mutants.** Add `ask_ask_finished` (in `end_protection`, keep `protects` true), `ask_ask_new_open_between` (in `start`, end every run found rather than those named), `ask_ask_logging_unchanged` (drop one name from `ASK_EXEMPT`), each with `fails` its check's label and enough of its message to tell it apart. Run `python3 scripts/selftests/mutants.py --only <id>` for each new one and for every mutant `--check` reports stale; rewrite each stale one against the new text. Expected: `killed` for each.

- [ ] **Step 7: MIDRUN-HANDOFF, narrowed.** In `to-fix.md`, rewrite MIDRUN-HANDOFF's *The case* and *The shared-key case* as closed by the start's question (workflows-core release to be derived), and keep the entry open for its remedies (Task 6) and its reverse order (batch 2b). A rewrite counts as a fix of the claim it replaces.

- [ ] **Step 8: Commit.** `git branch --show-current`; `git commit -m "feat(git-g1-p3b2a): a pipeline command typed under an open run asks first"`.

---

### Task 4: Every call that moves the checkout tests the other runs — the shared read, and the re-run (L6, P5)

**Files:**
- Modify: the script (`_disposition` on a `--rerun`; `others_open`), the module, SRG §3.5's *A re-run in the same run switches back first*, the lines (`ask.wait`), the selftest (group `ask`), the mutants.

**Interfaces:**
- Consumes: Task 3's `open_runs_of`, `end_protection`, the `ask` object's shape.
- Produces: `others_open(host, specs, session, own_started, ended) -> (ask_or_None, ended_list)` in the module — the open-run read every moving call makes: `open_runs_of` over every record of the session but the run's own (named by `own_started`, or none where the call has no record), whichever started first; where every run it finds is in `ended`, `end_protection` on them and `(None, ended)`; else `(ask, [])`, `ask` as Task 3's but `kind: "moving"`, `on["1"]` the same call with `--ended` for each, and `on["2"]` `{"print": [<ask.wait>], "wait": true}`.
- Produces: `start --rerun --started <s> [--ended <stamp>]...` — `--ended` is valid here too; where the re-run's disposition would switch, it calls `others_open` first and, on an `ask`, switches nothing and returns `{"ask": …}` with the record saved as it stands, its stage left at `disposition`, so `on["1"].run` (the same re-run with `--ended`) goes on from there.

- [ ] **Step 1: Word it in SRG §3.5** (the re-run paragraph) and the wait line in the same section, exactly as *The pins* give it; the move's name is `the re-run's switch back to <target>`.
- [ ] **Step 2: Write the failing checks** in `scenarios_ask`: `ask_rerun_other_before` (a `/feedback` started before the re-run's first start, still open: the re-run asks, moves nothing), `ask_rerun_other_after` (a `/feedback` started after it: the same), `ask_rerun_finished` (the re-run with `--ended` switches back, and the `/feedback` record reads `protects: false`), `ask_rerun_wait` (`on["2"]` is the wait line, `wait: true`, and HEAD has not moved), `ask_rerun_no_identity_change` (the re-run's own record keeps its `started`, `started_before`, `parked` and `protects` exactly as 1.84.0 leaves them).
- [ ] **Step 3: Run it to see it fail** (`--group ask`).
- [ ] **Step 4: Implement** `others_open` and the re-run's call. **Stop and report** where `ask_rerun_no_identity_change` cannot pass without changing `_carry`, `state.find`, parking or `resumable`: then the re-run is stated in SRG §3.5 as not covered, filed in `to-fix.md` as a new entry naming the identity rule in the way, and this task's other checks are dropped (the design's §4.4, P5).
- [ ] **Step 5: Run** `--group ask --group midrun --group start`. Expected: PASS.
- [ ] **Step 6: Mutant** `ask_rerun_other_after` (`others_open` reads only records started before the run's own). Run it and any stale ones. Expected: killed.
- [ ] **Step 7: Commit** — `feat(git-g1-p3b2a): a re-run's switch back asks first where another run of the session is open`.

---

### Task 5: `require-on-main` — the twelve rows, the return value, and row B's ownership

**Files:**
- Modify: the module (`require_on_main`), the script (the `require-on-main` parser, `_handoff_host()`), PH §3.2–§3.7 (only where a line the script prints is not yet worded), the lines (`PH_T`'s `rom.*` pass lines and `ph_pins()`), the selftest (group `rom`), the mutants.

**Interfaces:**
- Consumes: `branch_merged`, `branch_key`, `owner_repo_of`, `safe_branch`, `_head_branch`, `gate`-style reads, the state record by `--started`.
- Produces: the CLI `specs-git.py --specs <root> require-on-main --command /<name> [--started <stamp>] --path=<p> [--prefix <pfx>]... [--own-branch <b>] [--no-repair] [--ended <stamp>]...`.
- Produces: `require_on_main(host, root, command, path, prefixes, started=None, own_branch=None, no_repair=False, ended=()) -> dict` returning `{"row": "H"|"I"|"G"|"A"|"B′"|"B"|"C′"|"C″"|"C"|"D"|"E"|"F", "stopped": bool, "on_main": "pass"|"pass_amending"|"absent"|"unmanaged"|None, "branch": str|None, "pr": int|None, "degraded": str|None, "files": [str], "finding": str|None, "print": [str], "ask": dict|None, "repair": None}`; `on_main` null on every stopping row (PH §3.7).
- Produces: `PH_T`, a dict of templates, each found verbatim in PH by `ph_pins()`; `rom.pass.amending` (row B's line), `rom.pass.amending-g1` `[M1]` (worded in PH §3.3's row B as the questions' M1, option A, gives it), `rom.untracked-copy` (row A's line), the degraded clause.

- [ ] **Step 1: Write the failing checks** in group `rom`, one world per case (a bare origin, a clone with the gated file on `main`), each row reached by its own state and each asserting `row`, `stopped`, `on_main` and the line it prints: `rom_h` (no git repo: `unmanaged`, silent), `rom_i_flag` and `rom_i_state` (a run carrying `blocked`; a detached HEAD with no flag), `rom_g` (no `<default-ref>`), `rom_a`, `rom_a_untracked_line` (an untracked identical copy no ignore rule hides: the pinned line; one an ignore rule hides: no line), `rom_b_own_branch` (HEAD on `spec/ACME-1-01-x` passed as `--own-branch`, the file amended there: `pass_amending` and the pinned line), `rom_b_b3` (the record shows the preflight's B3 kept HEAD's branch), `rom_b_g1_widened` `[M1]` (the record's `guard: "G1"` on HEAD's unmerged branch, key-resolved, prefix the caller's, the file dirty there: `pass_amending` and `rom.pass.amending-g1`), `rom_b_g1_merged_not_widened` `[M1]` (the same, the branch merged: not row B), `rom_b_g1_no_record` `[M1]` (no `--started`: not widened), `rom_bprime_first` and `rom_bprime_last` (each finding), `rom_cprime_switch`, `rom_cprime_pull`, `rom_cprime_gated_edit`, `rom_cdoubleprime_uncommitted`, `rom_cdoubleprime_unpushed`, `rom_c_offer` (row C's `ask`: kind `repair`, the two arrays of PH §3.3 by `remote`), `rom_c_no_repair` (`--no-repair`: row C, `stopped`, no `ask`), `rom_c_misrooted` (no offer: stop naming the flag), `rom_d_pr_open` (a fake `gh` printing one open pull request: row D, `pr` set), `rom_e_no_pr`, `rom_e_gh_fails` (row E's wording with PH §3.5's note), `rom_f`, `rom_read_only`, `rom_misrooted`, `rom_offline` (the degraded clause, the verdict unchanged), `rom_nested_tree` (a specs tree inside a larger repository: the `./` object names), `rom_hostile_paths`, `rom_no_record` (no session id: every row that needs no record classifies as with one).
- [ ] **Step 2: Run it to see it fail** (`--group rom`).
- [ ] **Step 3: Implement.** The rows in PH §3.3's order, first match wins, each primitive as PH §3.2 writes it (`<ref>:./<path>`, `hash-object` for an untracked copy, the plugin-branch scan over `refs/remotes/origin` and `refs/heads`, the remote ref preferred, the bare name carried forward). Row B's ownership `[M1]`: HEAD's branch, its prefix one of `prefixes`, `branch_key` resolving it to a key of the record's `keys` or `commit_key`, unmerged by `branch_merged`, and one of — `own_branch` names it; the record's `guard` is null and its `branch` is HEAD, the state in which the preflight's B3 kept it (B2 and B4 would have switched, and a stay they keep is on a branch no key names or a merged one); the record's `guard` is `G1` and its `branch` is HEAD (the widening, its own line). Rows D and E's probe is `gh pr list -R <owner/repo> --head <branch> --state open --json number,url`, bounded, skipped where `owner_repo_of` does not validate. Row C on an `origin` returns `ask` with PH §3.3's first array, on `remote: none` its second, `on["1"]` the `--repair` call (Task 7) and `on["2"]` the `--repair-declined` call (Task 7); under `--no-repair`, on a read-only mount or under `misrooted`, no `ask`.
- [ ] **Step 4: Run** `--group rom --group lines`. Expected: PASS.
- [ ] **Step 5: Mutants** `rom_rom_b_g1_widened` (drop the merged test from the widening) `[M1]`, `rom_rom_bprime_first` (swap B′'s two findings), `rom_rom_nested_tree` (drop the `./`). Run them and any stale. Expected: killed.
- [ ] **Step 6: Commit** — `feat(git-g1-p3b2a): require-on-main runs in specs-git.py`.

---

### Task 6: `require-on-main`'s stops — the four parts, the remedies, the mid-run form, and D15's read

**Files:**
- Modify: PH §4.4 (the frame, R3; each row's *Not done* and *If ignored*), PH §3.3's *Row B′'s remedy* (the sentence "Only row B′ says so" and its neighbours, which D15's read makes false), the module (`_stop`, `ignored`), the script (`ignored`'s parser), the lines (`rom.stop.*`, `rom.midrun`, `rom.ignored`), the selftest (group `rom`), the mutants, `to-fix.md` (D15, MIDRUN-HANDOFF, ROWB-G1).

**Interfaces:**
- Consumes: Task 5's `require_on_main` and its JSON; Task 4's `others_open`.
- Produces: `ignored(host, root, paths) -> {path: "<source>:<line>:<pattern>"}` — for each path a copy of which stands in the working tree and an ignore rule hides (`git check-ignore -v --no-index -- <path>`, and `ls-files --others --ignored --exclude-standard`), the rule; the CLI `specs-git.py --specs <root> ignored --path=<p>... [--paths-from <file>]...` printing `{"ignored": {…}}`.
- Produces: every stopping row's `print` as the frame of R3 — one heading line, then `Found:`, `Not done:`, `Fix:` and `If ignored:` — its `Fix:` the commands PH §4.4 gives the row, with `$SPECS_PATH` substituted and the switch onto `<default>` in the form *A switch onto `<default>` that a stop names* selects; B′'s in the form *Row B′'s remedy* selects (plain, `lift`, misrooted, read-only).
- Produces: the mid-run form `rom.midrun` (R4): where `others_open` finds a run of the session open on HEAD's branch, every stopping row's `Fix:` is that form, naming that run's command, branch and keys, in place of every other form.
- Produces: D15's warning: where a stop's `Fix:` names a switch, a merge or a pull, and `ignored` finds a copy at the gated path, the `Fix:` opens with `rom.ignored` — commit it first, `git -C "<SPECS_PATH>" add -f -- "<path>"`, then commit — naming the rule.

- [ ] **Step 1: Word it in PH first.** §4.4 gains the frame and, per stopping row (I, G, B′, C′, C″, C, D, E), its *Not done* and *If ignored* sentences: *Not done* names the phase that did not start; *If ignored* says the next run of the command stops on the same row. §4.4 gains `rom.midrun`, in §6.1's mid-run form's words with `nothing is named here to run`, and `rom.ignored`. §3.3's *Row B′'s remedy* paragraph and the *Row B′ is not row B* paragraph: rewrite the sentence that says only row B′ warns of an ignored copy, by its class: every stop and repair that names or runs a switch, a merge or a pull now warns.
- [ ] **Step 2: Write the failing checks** in group `rom`: one `rom_stop_<row>` per stopping row asserting the whole `print` against the pins; `rom_bprime_lift` and `rom_bprime_read_only` (the remedy's forms); `rom_midrun_<row>` for B′, C′ and C, each with a `/feedback` record open on HEAD's branch, started once before and once after the gate's own run (`_before`, `_after`), asserting the mid-run form and no other command in `Fix:`; `rom_ignored_c` and `rom_ignored_bprime` (an ignored copy at the gated path: `rom.ignored` opens `Fix:`, with the rule); `rom_ignored_none` (no ignored copy: no warning); `ignored_cli` (the subcommand's JSON for a hidden, a tracked and an absent path).
- [ ] **Step 3: Run it to see it fail.**
- [ ] **Step 4: Implement**, deriving the set of rows that warn, never listing it (L7): the module computes, when it loads, `WARNS = {tid for tid in PH_T if tid.startswith("rom.stop.") and re.search(r"\b(switch|merge|pull)\b", PH_T[tid])}`, and `_stop` adds the warning to a stop whose template id is in `WARNS`; the repair (Task 7) and the switch (Task 8) make the read because they run the move. A check `rom_ignored_class` builds, for every id in `WARNS`, the state that reaches its row with an ignored copy at the gated path, and asserts the warning opens its `Fix:`; and asserts `WARNS` is not empty.
- [ ] **Step 5: Run** `--group rom --group lines`. Expected: PASS.
- [ ] **Step 6: Mutants** `rom_rom_midrun_c_after` (`others_open` skips records started after the gate's run), `rom_rom_ignored_c` (`ignored` reads `--exclude-standard`), each killed; stale ones rewritten.
- [ ] **Step 7: `to-fix.md`, in this commit.** ROWB-G1 deleted `[M1]`. D15's first bullet stays for Task 8, its second for Task 7, its third for Task 10; nothing deleted yet. MIDRUN-HANDOFF's *The `require-on-main` remedies* bullet rewritten as closed by this task; the entry keeps only the reverse order, owned by batch 2b.
- [ ] **Step 8: Commit** — `feat(git-g1-p3b2a): require-on-main's stops, their remedies under an open run, and the ignored-copy read`.

---

### Task 7: Row C's repair — a call of its own, that asks first, and what *Cancel* returns

**Files:**
- Modify: PH §3.3's repair paragraph and §4.4's C bullet (the `repair` field, P7; the move asks, L6), the module (`repair`), the script (`--repair`, `--repair-declined`), the lines, the selftest (group `rom_repair`), the mutants, `to-fix.md` (D15's second bullet).

**Interfaces:**
- Consumes: Task 5's JSON and `ask`, Task 4's `others_open`, Task 6's `ignored` and stops, `sb.lift`/`sb.put_back` in session-branch mode.
- Produces: `require-on-main … --repair` — `others_open` first (an `ask` of kind `moving` where another run is open, nothing moved, `<the move>` `row C's repair`); then D15's read (an ignored copy at the gated path stops before the switch, with `rom.ignored`); then, where no local `<default>` exists and `<default-ref>` names a commit, `branch --no-track` and the best-effort `--set-upstream-to`; `switch --no-guess <default>`; where `origin` exists, `pull --ff-only --no-rebase origin <default>`, its output shown only redacted (`redact_text`); in session-branch mode wrapped in `lift` and `put-back`; then the classification once more, returned as Task 5's JSON with `repair: "made"`, or `repair: "failed"` and row C's stop where the switch or the pull failed or the re-test still differs. Never a second repair.
- Produces: `require-on-main … --repair-declined` — row C's stop, `stopped: true`, `repair: "declined"`, nothing moved (gap (iii), P7).

- [ ] **Step 1: Word it in PH** — the repair's `ask` of kind `moving`, its wait line, `repair`'s three values in §3.7, and that §3.7's readers that do not stop (`/brd-interview`, `/design`) read `repair: "declined"` as their fallback, as their text says of *Cancel* today. The by-hand repair, where the script cannot start, asks the same question first on SRG §3.5's prose trigger.
- [ ] **Step 2: Write the failing checks** in a new group `rom_repair`: `rr_made` (a stale `main`: switched, pulled, re-tested, `row` A); `rr_no_origin` (the switch alone); `rr_makes_default` (no local `<default>`: made first, no upstream write needed); `rr_config_read_only` (a `.git/config` that cannot be written: the switch still runs); `rr_failed_pull` (a dirty file the pull refuses: `repair: "failed"`, row C's stop, nothing merged or reset); `rr_declined`; `rr_other_open_before` and `rr_other_open_after` (an `ask` of kind `moving`, its `on["2"]` the wait line naming `row C's repair` with `wait: true`; HEAD unmoved); `rr_ended` (`--ended`: the repair runs, the other record unprotecting); `rr_ignored` (an ignored copy at the gated path: stopped before the switch); `rr_session_branch` (in session-branch mode, `lift` before and `put-back` after); `rom_repair_twice` (a second `--repair` in one run, after a failed one: refused as usage, never a loop).
- [ ] **Step 3–5:** run to fail; implement; run `--group rom_repair --group rom --group mode`. Expected: PASS.
- [ ] **Step 6: Mutants** `rom_repair_rr_other_open_after`, `rom_repair_rr_ignored`; killed; stale rewritten.
- [ ] **Step 7: `to-fix.md`** — D15's second bullet (row C's repair) deleted, in this commit.
- [ ] **Step 8: Commit** — `feat(git-g1-p3b2a): row C's repair is a call of its own that asks first`.

---

### Task 8: `branch-check` — behind, reuse, and the switch that asks

**Files:**
- Modify: PH §6 (the lines the script prints that §6 has not worded; §6.1's mid-run forms keyed on the open-run read, not on `midrun`; D15's warning in §6.1's stops), the module (`branch_check`, `branch_switch`), the script (the parser), the lines (`bc.*`), the selftest (group `bcheck`), the mutants, `to-fix.md` (D15's first bullet).

**Interfaces:**
- Consumes: Task 4's `others_open`, Task 6's `ignored` and *Row B′'s remedy*'s forms, `branch_merged`, `branch_key`, PH §2.2's rule 1 (the `ls-remote` confirmation) and rule 3's merge test.
- Produces: the CLI `specs-git.py --specs <root> branch-check --command /<name> [--started <stamp>] --folder=<f>... [--prefix <pfx>] [--reuse-later] [--ended <stamp>]...` and `… branch-check … --switch <branch>`.
- Produces: `branch_check(host, root, command, folders, prefix=None, reuse_later=False, started=None, ended=()) -> {"stopped": bool, "finding": str|None, "switched": str|None, "print": [str], "ask": dict|None}` (PH §6.3's three fields, with `print` and `ask`): §6's gate; per distinct root, §6.1's paths less SRG §2.1's session-file shapes, its "builds on" test (the name test; the stack test over `<default-ref>...HEAD`), and the stop in the form the state selects — plain, `lift`, misrooted, read-only, or, where `others_open` finds another run open on HEAD's branch, the mid-run form, whichever started first; §6.2 where `prefix` is passed and not `reuse_later`: the branch's refs as rule 1 tests them, rule 3's merge test, and, where it holds open work under the root and is not HEAD, an `ask` of kind `reuse` with §6.2's array, the offline line above it where the start said `offline: true`, `on["1"]` the `--switch` call and `on["2"]` §6.2's *Stop* line with `stop: true`.
- Produces: `branch_switch(…)` — `others_open` first (kind `moving`, `<the move>` `the switch to <branch>`); D15's read on the paths the switch brings; `switch`, or `switch --no-track -c <branch> origin/<branch>`, wrapped in session-branch mode; then §6.1 on the new HEAD; on git's refusal, §6.2's refusal stop.

- [ ] **Step 1: Word in PH** any line not yet worded; re-key §6.1's two mid-run forms on "where another run of this session is open on HEAD's branch, by the test the call makes", for the script, and keep the `midrun`-field wording, with SRG §3.5's prose trigger, only for the by-hand path (P6); §6.2's by-hand *Switch* asks the start's question first on that trigger.
- [ ] **Step 2: Write the failing checks** in a new group `bcheck`: `bc_behind_builds` and `bc_behind_not_builds` (each form, plain), `bc_behind_lift`, `bc_behind_misrooted`, `bc_behind_read_only`, `bc_behind_midrun_before`, `bc_behind_midrun_after`, `bc_session_files_ignored` (only session-file paths changed: passes), `bc_two_roots` (one stop per root), `bc_no_root` (an `@<path>` folder outside `specifications/`: passes), `bc_reuse_ask`, `bc_reuse_offline_line`, `bc_reuse_later` (no §6.2), `bc_switch` (switched, §6.1 on it), `bc_switch_refused`, `bc_switch_other_open_before` and `bc_switch_other_open_after` (kind `moving`, its `on["2"]` the wait line naming `the switch to <branch>`; nothing moved), `bc_switch_ended`, `bc_ignored_stop` (D15's first bullet: §6.1's stop opens with the warning where an ignored copy stands at a path the named merge or switch would bring), `bc_ignored_switch`.
- [ ] **Step 3–5:** fail; implement; run `--group bcheck --group lines`. Expected: PASS.
- [ ] **Step 6: Mutants** `bcheck_bc_behind_midrun_after`, `bcheck_bc_ignored_stop`, `bcheck_bc_switch_other_open_after`; killed; stale rewritten.
- [ ] **Step 7: `to-fix.md`** — D15's first bullet deleted, in this commit.
- [ ] **Step 8: Commit** — `feat(git-g1-p3b2a): branch-check runs in specs-git.py, its switch asks first`.

---

### Task 9: RESOLVE-BEFORE-FETCH — the census, `locate`, and the stops `[M2]`

**Files:**
- Create: `docs/superpowers/plans/2026-12-11-git-g1-p3b2a-not-found-census.md` (the census, kept beside the plan)
- Modify: the module (`locate`), the script (the parser), `workflows-core:addressing` §3 (one paragraph: what a not-found stop does with `locate`), the lines (`loc.*`, worded in that paragraph first and pinned to `addressing.md` through `T`'s existing pin source), each command file the census lists save off-limits ones, the selftest (group `locate`), the mutants, `to-fix.md`.

**Interfaces:**
- Consumes: the plugin-branch scan of Task 5, `_fetch`'s bounded fetch, `owner_repo_of`, `gh`.
- Produces: the CLI `specs-git.py --specs <root> locate --key <K> [--kind brd|prd|epic] [--no-fetch]` and `locate(host, root, key, kind=None, fetch=True) -> {"where": "default"|"branch"|"none", "folder": str|None, "branch": str|None, "pr": int|None, "fetched": bool, "print": [str]}`: a bounded fetch of `<default>` (none on a read-only mount, under `misrooted`, or with `--no-fetch`); then `git ls-tree -d --name-only` of `specifications/` (and one level below for an Epic) on `<default-ref>` and on each plugin ref, newest first, matching folder names by `addressing` §2's grammar for the key and kind — prefixed first, then §5's legacy unprefixed form; one line: `loc.default`, `loc.branch` (with `PR #<n> open` where `gh` finds one) or nothing.
- Produces: the census file: every not-found stop of every command (the 19 `*_NOT_FOUND` ids, `/update-prd`'s `absent` branch, any other stop on `status: absent` the reading finds), each with its file and line, whether its run has fetched before it (its preflight before or after its resolution), what it names today, and its new text.

- [ ] **Step 1: The census.** Read every stop above; write the census file. For each stop reached before a fetch, or naming the authoring run, mark it *changes*. Confirm in the same file that `/brd-split`'s *Ground now* starts `/prd-ground` only after `commit-artifacts` has removed `/brd-split`'s record (P21); a command found starting another with its record open stops this task and goes to the maintainer.
- [ ] **Step 2: Word it in `addressing` §3** — after `resolve-address`'s outcomes: a stop on `absent` that a command's text marks as a not-found stop first calls the skill's `locate` with the key and kind, prints its line, and, where it found the folder, names that line's action in place of the run that authors the folder. The two lines, exactly: `loc.default` — `Not found here: <folder> is on <default> at origin, which this checkout has not pulled. Bring <default> up to date (git -C "<SPECS_PATH>" pull --ff-only origin <default>, on <default>), then re-run.`; `loc.branch` — `Not found here: <folder> is on <branch>[ (as far as this clone knows)][, with pull request #<n> open], which is not merged into <default>. Merge it, then re-run; do not author <folder> again.` The first bracketed part stands only where `fetched` is false, the second only where `gh` found an open pull request.
- [ ] **Step 3: Write the failing checks** in a new group `locate`: `loc_default` (the folder on `origin/main` only, after the fetch), `loc_branch_local`, `loc_branch_remote`, `loc_branch_pr` (a fake `gh`), `loc_none`, `loc_legacy` (an unprefixed folder), `loc_epic` (an Epic folder below a PRD folder), `loc_kind_mismatch` (a `PRD-` folder for kind `brd`: none), `loc_no_fetch_clause`, `loc_read_only`, `loc_key_prefix_boundary` (`ACME-1` never matches `ACME-10-x`).
- [ ] **Step 4–5:** fail; implement; run `--group locate`. Expected: PASS.
- [ ] **Step 6: The stops.** Edit each *changes* stop of the census in its command file to call the skill's `locate` before it prints and to name its line's action in place of the authoring run where it found the folder. A stop in an off-limits file is a request (the questions, *Requests to other sessions*), written into the census with its exact change and listed as open.
- [ ] **Step 7: Mutants** `locate_loc_key_prefix_boundary`, `locate_loc_default`; killed.
- [ ] **Step 8: `to-fix.md`** — RESOLVE-BEFORE-FETCH deleted, in this commit; where the census has open requests, a new section *From GIT-G1 Part 3 batch 2a* holds one entry naming each open site, its owner and its exact change. File the widening of M2's option C as a new entry: a creating command's `absent` on a folder `locate` finds elsewhere.
- [ ] **Step 9: Commit** — `feat(git-g1-p3b2a): a not-found stop tests the refs before it says not found`.

---

### Task 10: The skill, the loader's routing, the generated files, the checks, and `/update-spec`

**Files:**
- Modify: the skill (`## Gates`: `require-on-main` and `branch-check`; `## Citations`), create `plugins/workflows-core/skills/specs-git/gates.md`, the loader `plugins/workflows-core/skills/reference/SKILL.md` and `entry-files.md`, PH's `reference-entry-files` block (a new generated file for P14), `plugins/workflows-core/reference-parts/` (regenerated), `scripts/reference-parts.py` and its fixtures, `plugins/product-workflows/commands/update-spec.md`, the selftest (group `skill`), `to-fix.md` (D15's third and fourth bullets; RO-SIZE; LB18).

**Interfaces:**
- Consumes: every subcommand above.
- Produces: the skill's two gate entry points — `Skill(skill: "workflows-core:specs-git", args: "require-on-main")` and `args: "branch-check"` — each one Bash call with a 600000 ms timeout; the call's flags as Tasks 5 and 8 give them; `--own-branch` from the run's own `Phase handoff:` line of this run, where its handoff created or reused HEAD's branch (P9); `--no-repair` only where the command's text says so (P22); print `print` verbatim; on `ask`, present it as Task 3's section says, kinds `repair`, `reuse` and `moving` alike, and on `wait` print the line and end the turn (P8); act on `stopped` before `on_main` (PH §3.7).
- Produces: `gates.md`, beside the skill, generated from PH: §3.7 and §3.4's opening rule, declared as a new entry in PH's `reference-entry-files` block and named by the skill as the one file it reads after a gate, unless its text is in the conversation word for word.
- Produces: the loader paragraph, after the one on `specs-repo-git`: **Two entry points of `phase-handoff` run in a script.** A request `args: "phase-handoff require-on-main"` or `args: "phase-handoff branch-check"` reads no reference: invoke `Skill(skill: "workflows-core:specs-git", args: "<the entry point>")` and follow that skill; the citations that skill's text and its script's output serve, and those that still read a file, as Task 10 step 3 settles them. `entry-files.md`'s sentences on the two files say they are what that skill's fallback reads.
- Produces: `reference-parts.py check-citations` accepting that paragraph and its routed set; `check-questions` failing a command whose first start request stands above its **Load the question rules.** step, unless `specs-git.py ask-exempt` names it (P13); fixtures for each.

- [ ] **Step 1: Write the failing checks.** In the selftest's `skill` group: `k_gate_sections` (the skill holds `## Gates` naming both entry points and every flag of their parsers, and no flag the parsers lack, as `k_skill_options` checks the start's), `k_gates_md_generated` (the file equals `reference-parts.py generate`'s output). In `scripts/reference-parts.py --selftest`: a red fixture whose loader routes a `phase-handoff` entry point without the paragraph's sentence, and one whose command's start request precedes its question-rules step; a green fixture for each.
- [ ] **Step 2: Run to see them fail** (`--group skill`; `python3 scripts/reference-parts.py --selftest`).
- [ ] **Step 3: Settle the citations.** For each of the 16 consumers, list every citation of PH (`grep -nE 'phase-handoff[^)]*§|§[0-9.]+' ` over the file, read by hand) with the text that serves it after routing: the skill's text, the script's output, `gates.md`, or the whole reference by the loader's lookup rule. Write the routed set into the loader paragraph. Keep the list for Task 12.
- [ ] **Step 4: Implement** the skill sections, `gates.md`'s declaration and regeneration, the loader paragraph, `entry-files.md`, and the two checks.
- [ ] **Step 5: `/update-spec`.** Its pending-change test (`update-spec.md`, Phase 0, rows C, C′ and C″) counts a path `ignored` names as pending, through `Skill(skill: "workflows-core:specs-git", args: "ignored")` — an entry point the skill gains in this step for that one read.
- [ ] **Step 6: Run** `--group skill`, `python3 scripts/reference-parts.py --selftest && python3 scripts/reference-parts.py check-parts && python3 scripts/reference-parts.py check-citations && python3 scripts/reference-parts.py check-questions && python3 scripts/reference-parts.py check-branch-check`. Expected: PASS on each.
- [ ] **Step 7: `to-fix.md`, in this commit.** D15's third bullet deleted; its fourth moved to *Accepted* with its reason (no run can reach it); its fifth kept, owned by batch 2b. RO-SIZE and LB18 deleted: the gate request reads no entry file (Task 12 measures it, the record shows it). Any PH citation Step 3 found served only by a whole-reference read stays listed in a new entry, owned by Part 3's last batch, with its bytes.
- [ ] **Step 8: Commit** — `feat(git-g1-p3b2a): the loader sends both gates to the specs-git skill`.

---

### Task 11: The claim sweep by subject, the docs pages, the rules files and the live tests

**Files:**
- Modify: SRG (§3.5, §4 step 1, §5's mid-run lines, §6's *mid-run* and *here* rows), PH (§6.1, §3.3, §4.4), the skill, `.claude/rules/workflows-core-git.md`, `workflows-core-handoff.md`, `workflows-core-git-callers.md`, `docs/maintainers/rationale.md` (`stay-landing`), the `docs/` pages the sweep lists (save `plugins/docs-workflows/docs/`), `docs/superpowers/to-test-on-real-project.md`; CHANGELOG text waits for Task 13.

**Interfaces:**
- Consumes: the behaviour of Tasks 3 to 10, read from their code and their reference text, never from this plan.

- [ ] **Step 1: Read `.claude/rules/claim-sweep.md` with the Read tool.** Then count, before any edit, wrap-insensitively, across refinement 4's scope (`plugins/` with every `CHANGELOG.md`, the repo-root `README.md`, `CLAUDE.md`, `.claude/rules/`, `docs/maintainers/`, and `docs/superpowers/to-test-on-real-project.md`), each subject's strings, and save the counts to the task's scratch: `typed mid-run`; `run typed mid-run`; `own handoff`; `whose HEAD moved`; `HEAD moved`; `still open on`; `typing <command> again`; `midrun`; `read their own file`; `reads its own file`; `require-on-main`'s entry file; `entry-point file`; `Only row B′ says so`; `unwarned`; `would be overwritten`; and the exclusivity probe's starting set (refinement 3) over each paragraph a hit lands in.
- [ ] **Step 2: Sweep by subject** (refinement 6): (a) every statement of what a run typed mid-run does, now true of the five logging commands alone (the design's §4.2); (b) every statement that such a run hands off, moves HEAD by its own handoff, or commits as any run's whose HEAD moved — unreachable now for a pipeline command, still reachable for a run the user reported finished that goes on (the design's §4.4, closed by batch 2b for the handoff), which the rewrite says; (c) the three ends of an open run's protection (SRG §3.5), where typing the same command again now asks; (d) every statement that a gate reads its entry file, or that RO-SIZE stands; (e) every statement that only row B′ warns of an ignored copy; (f) PH §6.1's mid-run forms keyed on `midrun`. Read each hit's whole paragraph (refinement 1), and each phase the change touches end to end (refinement 2).
- [ ] **Step 3: Count again** with Step 1's strings, and record before and after for each, with the intended after-count beside it (refinement 7); the copies of each claim on `docs/` pages included (refinement 8).
- [ ] **Step 4: Rules files.** `workflows-core-handoff.md`'s authority paragraph: `require-on-main` and `branch-check` run in `specs-git.py` through the skill, with the by-hand path from their files; its caller counts re-derived with the commands beside them. Every rules file under 20,000.
- [ ] **Step 5: `rationale.md`'s `stay-landing`:** a dated paragraph saying what P4 changed and why, the 1.84.0 history left as dated history.
- [ ] **Step 6: Live tests.** A new section in `to-test-on-real-project.md`, headed with the release Task 13 derives (filled in there): (1) `/specify` typed while `/create-ard` waits on a question for the same key — asked; each answer; (2) `/feedback` typed mid-run — unchanged; (3) a run abandoned with Esc, then `/epics` — asked, *Finished*, and the abandoned run's own end later; (4) row C's repair with `/prompt` open on the branch — asked before the switch; (5) `/brd-reconcile`'s ROWB-G1 re-run `[M1]`; (6) `/epics` on a PRD whose folder is on an open `prd/` branch — the `loc.branch` line `[M2]`; (7) an ignored copy at a gated path — the warning; (8) a gate after a compaction. Each with its setup and its expected line.
- [ ] **Step 7: Run the gates.** Expected: `EXIT=0`.
- [ ] **Step 8: Commit** — `docs(git-g1-p3b2a): the claim sweep, the rules and the live tests`.

---

### Task 12: RO-SIZE measured, and every mutant run

**Files:** none of the tree's; the measurements go into Task 14's record.

- [ ] **Step 1: Bytes a consumer reads for its gates.** `/specify` at the base (`77c8145fc`'s tree, `git show <base>:<path> | wc -c`) and at the branch tip: the loader skill, `entry-files.md`, `branch-check.md` and `require-on-main.md` before; the loader skill, the `specs-git` skill, `gates.md` and the JSON the two calls print on a selftest-shaped world (row A, §6.1 passing) after. A producer, `/create-prd`: its `branch-check` read before and after, and its handoff's read unchanged (batch 2b's). Write both tables.
- [ ] **Step 2: Task 10's citation list**, each with its serving text and that text's bytes; every whole-reference lookup named.
- [ ] **Step 3: The full selftest** — its PASS line, no `partial:`; the per-group times by the rules file's loop.
- [ ] **Step 4: Every mutant** — `python3 scripts/selftests/mutants.py`. Expected: every one killed. A survivor is a check that asserts too little: fix the check, never the mutant.

---

### Task 13: Release

**Files:** `plugins/workflows-core/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, the CHANGELOG of every plugin whose shipped file changed (`workflows-core`; `product-workflows` for its commands; `dev-workflows` only where Task 9 or 11 changed one of its files), the coupling rules.

- [ ] **Step 1: Merge `origin/main`** if it has moved; re-run the full selftest and `mutants.py --check`.
- [ ] **Step 2: Derive each version** from `main` as it stands: `workflows-core` a minor (new subcommands), each other plugin a patch. Both manifests.
- [ ] **Step 3: CHANGELOG sections**, dated the release day, never `— Unreleased`, each opening with what changes for the user: a pipeline command typed under an open run asks first; the gates run in the script; a not-found stop names the branch or the pull `[M2]`; row B reads a re-run's own uncommitted work `[M1]`.
- [ ] **Step 4: Coupling.** Read every `.claude/rules/plugin-updates-coupling*.md` with the Read tool; write a bullet only where the file's own test is met (a `product-workflows` stop calling the skill's `locate` breaks beside an older `workflows-core`, so that pair needs one). Rotate the oldest bullet out where the file would pass 20,000, updating every range statement (`CLAUDE.md`'s table, `plugin-updates.md`) — `CLAUDE.md` takes no net growth.
- [ ] **Step 5: Fill the release** into Task 11's live-test heading.
- [ ] **Step 6: The merge waits** for the DOC-D-G1 session's word, or the maintainer's, on the runtime switch of `/document`'s and `/release-notes`' `branch-check` `[M6]`; the branch is built, reviewed, pushed and opened as a pull request by the controller meanwhile, and the pull request's body says what it waits for.
- [ ] **Step 7: Gates**, then commit — `release(workflows-core): the scripted gates and the start's question`.

---

### Task 14: The verification record — written last

**Files:** create `docs/superpowers/verification/<release day>-git-g1-part3-batch2a.md`, and beside it the rulings and the ledger, verbatim, before the workspace goes.

- [ ] **Step 1: After the final whole-branch review and its one fix wave**, re-derive on the final tree, each with the command beside it: the versions; the selftest's PASS line and count at the base and at the tip; each new group's count and time; every mutant's outcome, the new ones named against the check families of the questions' P20; Task 12's tables; the claim sweep's counts before and after; each `to-fix.md` entry closed, with the commit that closed it; each open request to another session, with its file and line; the gate chain's `EXIT=0`; the reviews and what became of each finding; what the batch does not show — no live run, the by-hand path's reads (P6), and the reverse order MIDRUN-HANDOFF keeps for batch 2b.
- [ ] **Step 2: Commit** the record, its rulings and its ledger — `docs: verification record for GIT-G1 Part 3 batch 2a`.

---

## Self-review notes

- **Spec coverage.** Design §5.2's items for the gates: prepare-ask-act for row C's repair and §6.2's reuse question (Tasks 5, 7, 8) and §4's question (Tasks 3, 4); judgment text beside the skill (`gates.md`, Task 10); the record (P9's bridge; R2); §4's question with L3's set (Task 3) and at every moving call this batch scripts (Tasks 4, 7, 8); the loader's routing and the entry files' fate (Task 10); D15 (Tasks 6–8, 10); RO-SIZE (Tasks 10, 12); the references stay executable (every task words in PH or SRG first and keeps the by-hand text); room in the rules file first (Task 2); the claim sweep (Task 11); `to-fix.md` and the live tests (Tasks 3, 6–11). Left to batch 2b: the handoff, its consent, its outcome line, `/brd-package`'s preparation, gaps (i) and (ii), D15's fifth bullet, MIDRUN-HANDOFF's reverse order, and the handoff's half of RO-SIZE's measurement.
- **Design §9's batch-2 checks, this half:** each answer (`ask_finished`, `ask_in_progress`), several open runs (`ask_several`), the same command typed again with the earlier end still finding its record (`ask_same_command`, `ask_finished_end_finds_record`), a re-run and a continuation not asked (`ask_rerun_not_asked`, `ask_resume_not_asked`), a remade first start asked (`ask_remade_first_start`), a logging command unchanged (`ask_logging_unchanged`), each moving call for each answer with the other run before and after (`ask_rerun_*`, `rr_*`, `bc_switch_*`), each remedy's mid-run form (`rom_midrun_*`, `bc_behind_midrun_*`), D15's read per row (`rom_ignored_*`, `rr_ignored`, `bc_ignored_*`).
- **Proportion.** About 14 tasks, the size of Part 2a's batch: roughly 1,800 to 2,600 lines of module code and 4,000 to 6,000 of tests, by Part 2a's and TAIL-G1 batch 1's ratios; several working days of subagent-driven execution, most of it in Tasks 5 to 8.
