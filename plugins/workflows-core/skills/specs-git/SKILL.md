---
name: specs-git
description: Runs a command's specs-repository start and end (specs-preflight, commit-artifacts), its gates (require-on-main, branch-check, a not-found stop's locate, a scan's asking of origin, the open-run and ignored-copy reads) and its handoff (handoff-to-main) through specs-git.py, and says which of its lines to print and where.
user-invocable: false
allowed-tools: Bash, Skill, AskUserQuestion, Read, Write
---

# specs-git — a run's specs-repository start, gates, handoff and end

**The sentence that calls this skill names the entry point**, right after the call, whose argument stays empty: `Skill(skill: "workflows-core:specs-git", args: "")` for `<name>`. Never write the name, or anything else, into the argument: every call with another argument brings this whole text again. A command whose text names the entry point in the argument instead works the same way. The names are `start` (or `specs-repo-git specs-preflight`), `end` (or `specs-repo-git commit-artifacts`) and `declined`, a run's start and end; `require-on-main` and `branch-check` (each also with `phase-handoff` before it), `locate`, `open-runs`, `ask-origin` and `ignored` (*Gates*); and `phase-handoff handoff-to-main`, a producer's handoff, or `handoff`, one call of it alone (*Handoff*). An argument, or a name, of an earlier call is that call's alone.

**A call of this skill only brings this text; it runs nothing.** Where it brings no more than a line or a note in place of the text (`Launching skill: workflows-core:specs-git`, or that the skill was loaded earlier), the text stands in this conversation already, from an earlier call, in whatever phase or command that was made: work from it, for the entry point your sentence names now. A note that nothing was run (`Reload of …`) comes with the text and means no more than that. In every case make the Bash call your entry point's section gives, each time your command's text asks for it: no line and no note is its result, and no earlier call's result stands in for it. Where a section you need is not in front of you whole — the copy was cut, or a summary stands in its place — read it from this file, `${CLAUDE_PLUGIN_ROOT}/skills/specs-git/SKILL.md`, with the Read tool, before you act. A variable stands for the plugin's root wherever that file writes a path or a command, and nothing fills it in there: put the part of the path just named before `/skills/` in its place.

`workflows-core:specs-repo-git` §3 to §8 are the start's and the end's rules; `workflows-core:phase-handoff` §3 and §6 are `require-on-main`'s and `branch-check`'s, its §2 and §4.3 the handoff's, `workflows-core:addressing` §3's *A not-found stop looks on the refs first* is `locate`'s and its *A scan for an open branch asks first* `ask-origin`'s, and phase-handoff §4.4's *A stop or a landing a caller words itself* and *An ignored copy before a switch, a merge or a pull* are `open-runs`' and `ignored`'s. `${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py` runs them and asks nothing. This text is what your run executes; it reads none of those references to run an entry point the script runs, and *Where the script cannot start*, *Gates* and *Handoff* say where a run follows one by hand. Before you open either reference for a citation, by its name or by its file's path, *Citations* says what serves it. A run that another command started `--inline` (`/docs-brand` under `/docs-init`) calls none of this.

## The call

Each call this text names — a start, an end, `declined`, a gate's — is one Bash call, with a timeout of 600000 ms, and a call a JSON names (`next.run`, an `ask`'s) takes the timeout given beside it. A start or an end call takes this form:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" --specs "${SPECS_PATH-}" <start|end> --command /<name> …
```

Where your run took `$SPECS_PATH` from the *Set SPECS_PATH* answer, open the call with `export SPECS_PATH='<the value>';`. Pass:

- `--command /<name>` — the command now running, as its commit message names it: `/create-ard`, `/scan`, `/feedback` — the slash and the name, never the plugin.
- `--key <K>` (start), once for each key of the run key set, as `${CLAUDE_PLUGIN_ROOT}/skills/specs-git/run-key-set.md` defines it — read that file before your first start call, unless its text is in this conversation word for word. Where your command's start paragraph names its key set, take its words.
- `--commit-key <K>` (start and end) — the one key the run addressed: an Epic run's own key, never its parent's; a slice's key; where several, the first resolved. At start, only where it is already resolved. At end, the key your command's commit paragraph names for `<KEY>`. Omit it for none; the commit then reads `NOISSUE`.
- `--register-rebuild <path>` (start and end) — only where your command hands `register_rebuild`: that path.
- `--rerun` (start) — only on a second start in one run with a changed key set: `/document` and `/release-notes`, after the operator entered a slice key at their BRD-container stop.
- `--started <stamp>` (end, and start with `--rerun` or `--resume`) — the `started` field of your last `start` JSON (*Start*), so that the call reads and writes your run's own record; *Declined*'s call takes it too, and *Gates* and *Handoff* say which of theirs do. Omit it where no `start` call of yours has printed JSON, or where your run stopped at *The question at the start*, whose start call printed no `started`, and on a start that carries neither `--rerun` nor `--resume`, where it is a usage error. Where your last `start` JSON holds `started` null — a start that could not save your run's record (*Where the script cannot start*) — you hold no stamp, and `--started null` is a usage error no correction mends: make no end, `declined`, `require-on-main`, `branch-check` or `handoff` call, run your end, those gates and your handoff by hand as that section says — your end naming by hand what a declined handoff left uncommitted, which no `declined` call recorded — and pass `locate` no `--started`.
- `--no-preflight` (end) — where your run stopped before its start call, or at *The question at the start*.
- `--misrooted-stdin` (end) — where your run carries `specs_git: misrooted` from anything but this skill's start — `specs-root-check`'s `SPECS_PATH_INSIDE_TREE:` stop, `env-check`'s `Environment changed:` line, or `session-hygiene` §6's `RESUME_ENVIRONMENT_CHANGED:` line — with that notice, verbatim, on stdin: `<<'EOF'`, the notice, `EOF`.
- `--superseded` (end) — only where your command's text says to pass it: `/dev-workflows:implement`'s stop on its run-state file's exit `9`, on a direct run from inside the specs repository, whose tree another session now holds. The end writes nothing there, commits nothing and prints one `Specs repo: NOT COMMITTED` line.
- `--session-branch-created <sha7>` (end) — where a session-branch `commit` or `lift` that your command, or its handoff, ran printed `created: true` (`/implement` keeps it as run-state `session_branch_created`): the `<base short sha>` taken then.
- `--declined='<path>'` (end), once for each path, each `'` it holds written `'\''` — the `=` form, so a path opening with `-` is never read as an option — and `--declined-from='<file>'` for a handoff's `deliverable_paths_file` — only where a `declined` call below could not run. A `--declined-from` file the end cannot read is named in a line before its `Specs repo:` line, and the end goes on without its paths.

## Start

Make the call where your command's start step stands, once its run key set is known. Where its JSON holds an `ask` that is not null, *The question at the start* comes first. Otherwise **print every entry of the JSON's `print`, verbatim and in order, as your next output** — the `Environment:` line first, then each notice or line, an entry of several lines inside a `text` fence. These are the lines your command's text tells you to emit at its preflight: print each once. For the rest of the run, read the preflight's results from the last `start` JSON — the first call's, or that of the last `start --rerun` or `start --resume` made since: `specs_git` (`blocked` or `misrooted`), `default`, `default_ref`, `remote`, `offline` and `offline_clause`, `session_branch`, `branch`, `b2_left`, `stay`, `start_dirty`, `midrun` and `started` — wherever your command's text reads them, `started` as the `--started` your later calls carry (*The call*), and `stay`, `start_dirty` and `midrun` wherever you run your end by hand (below); a gate you run by hand tests for an open run as `workflows-core:phase-handoff` words that test by hand, never by `midrun`. A `replaced` field names a record of this command in this session that your start did not take as its own — set aside, or, with `parked: true`, kept for that run's own end: protecting nothing where your answer to *The question at the start* ended it, and otherwise, for one of the five logging commands, whose first start never asks, still protecting its branch where its run key set differs from yours, your run then being typed mid-run under the oldest run open on that branch, which `midrun` names; `replaced` changes nothing you do.

## The question at the start

Where a call's JSON holds an `ask` that is not null, the call moved nothing and asks a question before your run goes on (`workflows-core:specs-repo-git` §3.5; a gate's, `workflows-core:phase-handoff` §3.3 and §6.2). A start's question, `ask.kind` `open-run`, did nothing else either — nothing saved, nothing printed. A later start call's question before a move, `ask.kind` `moving` on the JSON of a `start --rerun`, a `start --resume` or a `replay` call, kept its record, and its JSON's `print` holds what it did before that move: print every entry of that `print` first, as *Start* says. A gate's or a handoff's question — `ask.kind` `repair` or `reuse`, or `moving` on a gate's answer call, a `branch-check` or a `handoff act` call — saved nothing either, but what came of its calls to `origin`, and *Gates* or *Handoff* says what of its JSON to print. **Load the question rules.** Run `Skill(skill: "workflows-core:reference", args: "escalation-rules core")`, unless that text is in this conversation word for word. Then print every entry of `ask.print`, verbatim and in order, as your next output, and present `ask.choices` verbatim as one `AskUserQuestion` call: its options in their order and wording, none added and none marked. A free-text answer is normalised into one of the two options, or the question is asked again; it is never acted on as written. On the first option, run `ask.on["1"].run` exactly as given, as a Bash call of its own with `ask.on["1"].timeout_ms` as its timeout, and treat what it returns as the call it answers would have returned: its `print` as *Start* says — a gate's as *Gates* says, a `handoff` call's as *Handoff* says — and an `ask` of its own by this section again. On the second, where `ask.on["2"]` holds `run` — row C's *Cancel* — run it the same way, and treat what it returns the same way. On the second, where `ask.on["2"]` holds `stop` on a start's question, print every entry of `ask.on["2"].print`, verbatim, as your next output, then end the run as your command's *Ending early* ends a stop a shared reference leads it to take — its refusal tail — with its end call made as `end --no-preflight` with no `--started`, since no start of your run has printed one; on a gate's question, *Gates* says how the run ends. On the second, where `ask.on["2"]` holds `wait`, print every entry of `ask.on["2"].print`, verbatim, as your next output, and end your turn there, moving nothing; on the user's next message, make the call that returned the `ask` again, exactly as it was made — save a `start --resume` that carried no `--started`, which takes the `started` field of the JSON that asked — which tests again and asks again where that run is still open.

## End

Make the call where your command's commit step stands: its last action, or the step before a phase that hands the session elsewhere. Its `print` is any line that comes before the run's `Specs repo:` line, then that line, then any notice it repeats, then any line that follows it. Put them where your command says — in its final report, or here as the run's last output — verbatim, in order and once; nothing after them restates the report.

## When the JSON names `next`

`handoff act`'s is *Handoff*'s. Otherwise print that call's `print` first. Then run `next.run` exactly as given, as a Bash call of its own with `next.timeout_ms` as its timeout, and treat what it returns the same way, until `next` is null. Where such a call ends with no exit status of its own — the harness stopped it at its timeout — run `next.on_timeout`, or, where that is null, the same call again. Where a first `start` or `end` call ends that way, make it again with `--resume` added. Where such a call exits with no JSON on an exit other than 2, *Where python3 cannot run the script* says what follows.

## Declined

Where a handoff's consent choice is answered with its second or third option, and no `handoff answer` call records that decline (*Handoff*), run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" declined --command /<name> --started <stamp> --path='<path>'`, `--started` as *The call* gives it, one `--path=` for each path of that handoff's `deliverable_paths`, each `'` it holds written `'\''`, and `--paths-from='<file>'` for its `deliverable_paths_file`, where it has one — a file of NUL-terminated paths a program wrote, whose names are never typed into a command, and which its command keeps until this end has run. It prints nothing for you to show. Where it exits 2 on a line that does not begin `specs-git: not run (usage:`, keep the paths and the file and pass them to your end as `--declined` and `--declined-from`. On any other exit with no JSON, *Where python3 cannot run the script* gives the line to print; keep and pass them the same way. Make none for a handoff executed phases after its consent, save one taken by hand: its later answer call, or your end if your run stops first, records the decline.

## Gates

Your command calls each gate by this skill's name, as the opening of this text says; `require-on-main` and `branch-check` reach this section through the `reference` loader too, which hands on a request `args: "phase-handoff require-on-main"` or `args: "phase-handoff branch-check"`. Make each call where your command's text makes the request, as one Bash call with a timeout of 600000 ms, opened with `export SPECS_PATH='<the value>';` where *The call* opens yours with it, with the flags its subsection below gives — each path single-quoted in the `=` form, each `'` it holds written `'\''`, so a path opening with `-` is never read as an option. A subsection's `--misrooted-stdin` is passed as *The call* passes it to an end: where your run carries `specs_git: misrooted` from anything but this skill's start, with that notice, verbatim, on stdin.

**A run whose start ran by hand runs its gates by hand too.** Where your run's start ran by hand — *Where the script cannot start* sent it to the reference, so no `start` JSON of yours holds `started` — make no `require-on-main` or `branch-check` call: read `workflows-core:phase-handoff`'s file for that entry point, `${CLAUDE_PLUGIN_ROOT}/reference-parts/phase-handoff/<the entry point>.md`, and execute the entry point from it, unless its text is in this conversation word for word from a read made in your command's current `##` section. Read it whole: where one read cannot hold it, in consecutive ranges from its first line to its last, its length from the line under its title. Run a gate by hand that way too where its call exits 2 on a line that does not begin `specs-git: not run (usage:` — with no session id, or where a read the call makes fails — printing that line first; an answer call that exits so (`--repair`, `--repair-declined` or `--switch`, or a `branch-check` with `--ended`) is run by hand on the answer already given, and the question that answer settled is not asked again. `locate`, `ask-origin` and `ignored` need no record of your run's, so a run whose start ran by hand still calls them.

**Every later `require-on-main` of your run runs by hand too** once your run stands on a branch no record names as its own — its handoff went by hand or found no record of your run (*Handoff*), a `handoff act` or `branch-check --switch` line said your record could not hold that branch, or a `branch-check` you ran by hand switched — row B (`workflows-core:phase-handoff` §3.3) knowing it from that move's line.

**What a call returns.** Where its JSON holds an `ask` that is not null, present it by *The question at the start* before you act on anything else the JSON holds, whatever its `stopped` reads, and print nothing of its `print` here: the call an answer runs returns every line to print, and what that call returns is this call's return, read by its subsection again. Where the second option's `ask.on["2"]` holds `stop` — `branch-check`'s `reuse` question — print every entry of `ask.on["2"].print`, verbatim, as your next output, and end the run as your command's *Ending early* ends a `branch-check` stop, its end call carrying `--started` as *The call* gives it. Otherwise print every entry of `print`, verbatim and in order, as your next output — a stop's frame, its heading and the lines under it, inside one `text` fence, so its alignment holds — and act on the fields its subsection names, where your command's text reads them — save a stop your command's text goes on past, at a site that reads a stop without stopping: a `require-on-main` stop at one of `workflows-core:phase-handoff` §3.7's eight, or a `branch-check` stop at one of its §6.3's two; and a `require-on-main` stop your command's text makes in its own words, after writing a file of its own in the run (§4.4 there). There print every entry of `print` but that stop's own — `require-on-main`'s frame, from its heading through its `If ignored:` line, which says your run stopped before reading its input and did nothing, or `branch-check`'s `Branch check: stopped` line, which says the check stopped and, in its plain and `lift` forms, names a merge or a switch of your run's own checkout, and in its read-only forms one to make where the repository can be written — and print what your command's text names, from the fields, an own stop quoting the frame's `Fix:` part as the return words it; where your command's text later stops, in the same phase, on a return it went on past, before it writes a file of its own and with no row C repair taken since that return, print the stop you withheld then, from that return's JSON — where one was taken since, its switch can have moved your checkout, so make that return's call again and act on what it returns, as your command's text says. A usage error, exit 2 on a line beginning `specs-git: not run (usage:`, is your call's to correct and make again — save on a call your command makes before its start: there the usage error that `--started` is required, met where this session holds an earlier record of your command, leaves nothing to correct, so take that gate by hand, as *A run whose start ran by hand* says. Where the harness stops a call at its timeout, make it again exactly as it was made; where that call was a `--repair` call that had recorded its repair first, the call made again is a usage error saying so, and the `require-on-main` call that asked, made again as it was made, reads the gate and offers no repair now.

### `require-on-main`

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" --specs "${SPECS_PATH-}" require-on-main --command /<name> --started <stamp> --path='<path>' …
```

- `--command /<name>` — as *The call* gives it.
- `--started <stamp>` — the `started` field of your last `start` JSON, as *The call* gives it, where a `start` call of your run has printed one; a call your command makes before its start passes none.
- `--path='<path>'` — the path your command's text gates, relative to `$SPECS_PATH`, once.
- `--prefix <prefix>` — once for each prefix your command's own `handoff-to-main` names for its deliverable (`workflows-core:phase-handoff` §2.9's `prefix`), which row B's ownership test reads; never one it hands off on only for another purpose, as `/dev-workflows:implement`'s escalation onto `spec` and `design`; none where it hands nothing off in the specs repository.
- `--no-repair` — only where your command's text, or a reference it follows for this gate, says the gate puts no repair offer on row C there: the call reads the rows and offers no repair.
- `--misrooted-stdin` — as above.
- `--repair`, `--repair-declined` and `--ended <stamp>` — never yours to add: row C's question's answer calls, `ask.on["1"].run` and `ask.on["2"].run`, carry the first two, and a moving question's answer call carries `--ended`.

Its JSON: before you act on it, read `${CLAUDE_PLUGIN_ROOT}/skills/specs-git/gates.md`, which holds §3.7 and §3.4's opening rule — what each field means, and which callers read a stopping row without stopping — unless its text is in this conversation word for word. Act on `stopped` before `on_main` (`workflows-core:phase-handoff` §3.7). Where `stopped` is true, your command's text for a stopping row says what follows, the frame its `print` held being that stop's, withheld at a site that goes on past it and at a stop your command's text words itself, and printed later only where *What a call returns* says; row C's question, `stopped` true with its finding in `ask.print`, comes first (above). Where it is false, `on_main` — `pass`, `pass_amending`, `absent` or `unmanaged` — is read as your command's text maps it, `absent` by §3.4's row F. Beside them: `row`, the §3.3 row; `branch` and `pr`, the carrying plugin branch and its pull request, where a row names them; `degraded`, the clause its `print` ends with; `files`, the paths the stop names; `finding`, the row's finding; `remedy`, every command the stop's `Fix:` names, in order, and `rerun`, its re-run clause, apart; and `repair` — `made`, `failed`, `declined` or null — what became of row C's repair; `open_runs`, a line for each other run of this session open on HEAD's branch, which sends you to *`open-runs`* (below) before a text of your own; and `default_held`, the line to print just before a switch onto the default branch that a text of your own names, where another worktree has that branch. Where your command then stops citing a part of §4.4 that `${CLAUDE_PLUGIN_ROOT}/skills/specs-git/stops.md` or `${CLAUDE_PLUGIN_ROOT}/skills/specs-git/stops-missing.md` holds — the citation's sentence naming a phrase the line under that file's title quotes for §4.4 — read that file, unless its text is in this conversation word for word; `stops-missing.md` is read with `stops.md`, which holds the parts of §4.4 that `stops-missing.md`'s paragraphs name and `stops-missing.md` does not.

### `branch-check`

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" --specs "${SPECS_PATH-}" branch-check --command /<name> --started <stamp> --folder='<folder>' …
```

- `--command /<name>` and `--started <stamp>` — as for `require-on-main`.
- `--folder='<folder>'` — once for each folder your command's text names for the check, in its order (`workflows-core:phase-handoff` §6's `folder`), absolute or relative to `$SPECS_PATH`.
- `--prefix <prefix>` — the prefix your command's text passes (§6's `prefix`), once at most.
- `--reuse-later` — where your command's text passes `reuse: later`.
- `--misrooted-stdin` — as above.
- `--switch <branch>` and `--ended <stamp>` — never yours to add: §6.2's question's first option, `ask.on["1"].run`, carries `--switch`, and a moving question's answer call carries `--ended`.

Its JSON: where `stopped` is true, the run ends before its work, as your command's *Ending early* ends a `branch-check` stop, save where your command's text reads the stop without stopping (§6.3), which then prints no stop line of it (*What a call returns*); `finding`, each stop's text, a line for each root that stops; `state`, the finding of each stop §6.1 made, alone, with no remedy and no re-run clause, a line for each root that stops, which a site reading the stop without stopping records in place of `finding` where its text says so; `switched`, the branch §6.2's switch moved HEAD to, or null; and `remedy` and `rerun`, as for `require-on-main`.

### `locate`

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" --specs "${SPECS_PATH-}" locate --command /<name> <--key <K> | --path='<path>'> …
```

- `--command /<name>` — as *The call* gives it.
- `--key <K>` — the key your command's text names, as `read-key` read it; or
- `--path='<path>'` — the file its text names, relative to `$SPECS_PATH`, in place of a key.
- `--create` — only where your command's text passes it: your run creates what is not found, and the call then prints nothing where every branch was read and none holds it.
- `--kind <kind>` — `brd`, `prd` or `epic`, only where your stop's text names one.
- `--started <stamp>` — only where your stop's text says to pass it, since your run's start came before the stop: the `started` field of your last `start` JSON. A stop before your start passes none.
- `--no-fetch` — only where your stop's text says so: the call then fetches nothing.
- `--misrooted-stdin` — as above.

It needs no session id, writes nothing but its fetch of the branches this clone lacks, asks nothing and moves nothing. Its JSON: `where` — `head`, `default`, `branch`, `link` (a symbolic link stands in the file's place, here or on a ref) or `none`; `folder`, the folder, or the file, relative to `$SPECS_PATH`; `branch` and `pr`, the branch it found the folder on and the pull request open from it; `fetched`, whether origin answered and this clone holds every branch it named; `unread`, the refs it could not read; and `print`, the lines to print, each in order. Your stop reads `where` and `unread`: where `where` is not `none`, or `unread` is not empty, it names no run that authors the folder or the file, and a run that would create it stops, as `workflows-core:addressing` §3 says. On an exit 2 that is not a usage error, print that line and take your stop, or, under `--create`, go on, as your command writes it where `locate` finds none: no by-hand path serves it.

### `open-runs`

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" --specs "${SPECS_PATH-}" open-runs --command /<name> --started <stamp>
```

- `--command /<name>` and `--started <stamp>` — as for `require-on-main`.

Make it before your run prints a text of its own that has the user act on the specs checkout — a stop, a line or an offer your command words, never a line a script printed for you — only where your run's last `require-on-main` return's `open_runs` holds a line, whose run can have ended since, or where another command was typed in this conversation since that call, or, where your run made none, since its start; where neither holds, none is open. It writes nothing. Its JSON: `open_runs`, as that gate's return holds it.

**Where this call's `open_runs` is not empty, the text names nothing to do there, whatever form your command's text gives it** (`workflows-core:phase-handoff` §4.4): its lines, in order, take the place of every command for the specs checkout and of every sentence that has the user switch, merge, pull, commit, push or restore there, or open or merge a pull request. The text keeps its name, the state it found, its re-run clause and any slash command it names.

With none open, a text of your own that names a merge that can make a commit, or a pull that merges, needs the *`ignored`* call (below) first, over each document the text itself names that the merge brings in, one its own `add -f` puts in a commit aside: git writes over a copy an ignore rule hides there, whatever the command is given. Never put another file through this: another branch decides which others stand in the way, and the commit below, made of a `.env` among them, would be pushed. For each path that call names, the text opens with `An ignore rule (<rule>) hides the copy of <path> these commands meet: git stops at it in a switch or a fast-forward, and writes over it without a word in any other merge; commit it first (git -C "<SPECS_PATH>" add -f -- ':(literal)<path>', then git -C "<SPECS_PATH>" commit -m 'Keep the copy an ignore rule hides' -- ':(literal)<path>').`

Where the call exits other than 0, or your run's start ran by hand, make the read yourself: a run is open where another command typed in this conversation has printed its preflight's `Environment:` line and no `Specs repo:` line since, and its line is `<command>'s run in this session is still open on <branch>, so nothing is named here to run: finish or end that run first; if you stopped that run, /clear, typing <command> again[ with <keys>], or HEAD leaving the branch ends it.`, `<branch>` HEAD's, `<keys>` its key set joined by `and`, the bracketed part dropped where it holds none.

### `ask-origin`

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" --specs "${SPECS_PATH-}" ask-origin --command /<name> --started <stamp> --prefix <prefix> …
```

- `--command /<name>` and `--started <stamp>` — as for `require-on-main`; a run whose start ran by hand passes no `--started`.
- `--prefix <prefix>` — once for each prefix your command's text names.
- `--misrooted-stdin` — as above.

It needs no session id, asks nothing of the user, moves nothing and deletes no ref; it writes only its fetch, and what came of it in your run's record, so that a later gate of your run asks `origin` no more. Its JSON: `gone`, the full refs of branches of those prefixes that origin has no longer, which your command's scan leaves out; and `print`, the lines to print. On an exit 2 that is not a usage error, print that line and take `gone` as empty: your command's scan goes on by what this clone holds.

### `ignored`

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" --specs "$SPECS_PATH" ignored --path='<path>' …
```

- `--path='<path>'` — once for each path to read, relative to `$SPECS_PATH`.
- `--paths-from='<file>'` — for a file of NUL-terminated paths a program wrote, whose names are never typed into a command.

It takes at least one path, and its `--specs` is the specs repository's top level, `$SPECS_PATH` itself. It reads no run's record and writes nothing, so it takes no `--command`, `--started` or `--misrooted-stdin`: your command applies its own misrooted flag to what it does with the answer. Its JSON: `ignored`, which maps each path a copy of which stands there untracked and hidden by an ignore rule to that rule, `<source>:<line>:<pattern>`; a path it does not name has no such copy. It prints nothing. On an exit 2 that is not a usage error, print that line and make the read by hand, as phase-handoff §4.4's *An ignored copy before a switch, a merge or a pull* words it, from `${CLAUDE_PLUGIN_ROOT}/reference-parts/phase-handoff/branch-check.md`, which holds that paragraph, unless its text is in this conversation word for word.

## Handoff

A request for `phase-handoff handoff-to-main` is made at your command's consent step or after it, as this paragraph says, by this skill's name or through the `reference` loader, `args: "phase-handoff handoff-to-main"`; a call made for `handoff` is the one call your command's sentence names, made alone. A request at your command's consent step makes `handoff prepare`, presents its question and records the answer by `handoff answer`; one after that choice was answered — the step executing `handoff-to-main` on its first option, or a later phase carrying the answer — asks nothing again: it makes `handoff act`, then the call its `next` names. A choice the user reopens is the consent step made again (`workflows-core:phase-handoff` §4.1's *A consent choice asked again*), its last answer's line alone printed and reported; a second handoff of one run presents its own choice at its own consent step, and the first one's answer never stands for it; the inputs are those your command's text gives the handoff (§2.9 there). Make each call as *Gates* makes a gate's; print every entry of its `print`, verbatim and in order, where your command's text puts its `Phase handoff:` line, already labelled where it carried `--label` — save the line `After you merge, run /workflows-core:after-merge.`, which a run that finishes several branches prints once, after the last of their outcome lines (§2.6's *The line that follows it*). Each file you write for a call is a `command mktemp -t dw-handoff-<msg|inputs|body>-XXXXXX` file, written `command mktemp "<scratchpad>/dw-handoff-<msg|inputs|body>-XXXXXX"` where the session names a scratchpad directory that exists (§2.4). A usage error of `prepare`, `answer` or `act`, exit 2 on a line beginning `specs-git: not run (usage:`, is your call's to correct and make again, a paths or inputs file it could not read written again first.

**The handoff by hand.** Where your run's start ran by hand, or your last `start` JSON holds `started` null, make no `handoff` call; where `prepare` or `answer` exits 2 on any other line, or `act` on one beginning `specs-git: not run (no session id` or `specs-git: not run (no record of this run`, print that line and make no more of this handoff's calls; and where `prepare`'s JSON has `error` set, present its question, then make none. Take the handoff from there by hand, a question already answered never asked again: read `${CLAUDE_PLUGIN_ROOT}/reference-parts/phase-handoff/handoff-to-main.md` whole, as *Gates* reads an entry point's file, and execute the entry point from it, *Declined*'s call on a decline. Your later `require-on-main` then runs by hand too (*Gates*).

### `handoff prepare`

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" --specs "${SPECS_PATH-}" handoff prepare …
```

- `--command /<name>` and `--started <stamp>` — as for `require-on-main`.
- `--class <class>` — the array your command's text presents (§4.3): `gated-stopping`, `gated-fallback`, `advisory` or `unread`.
- `--prefix <prefix>` and `--folder='<folder>'` — the handoff's `prefix` and `feature_folder`; for a `kb` handoff, which has no folder, `--prefix kb` with `--keyless harvest` or `--keyless promote` (`/harvest-decisions`, `/promote-decisions`).
- `--label='<the handoff>'` — where your command can offer more than one handoff in a run — `/brd-reconcile`'s two, and each Epic's of the *Next Epic* loops of `/design` and `/specify`, the Epic's key — the name its lines give this one, on every call of it, from its first offer on.
- `--recorded-branch <branch>` — where your command found the effect guarding this handoff `started` and its `branch_fact` names a branch: that branch, which `handoff act` tests first.
- `--path='<path>'`, `--paths-from='<file>'` and `--inputs-from='<file>'` — as for `handoff act`, as far as your run knows them now: they decide what the question says of commits of the user's own that the branch would carry.
- `--not-offered='<reason>'` — where your command's text names a reason to make no offer: its `print` is that line, and no other call follows.
- `--misrooted-stdin` — as *Gates* passes it.

Its JSON: `ask`, the consent question, kind `consent`, whose `on` names no call — its answer goes to `handoff answer` — and `print`, `offered`, `remote`, `noted`, `forge`, `label` and `error`. **Present the consent question** as *The question at the start* does, the question rules loaded: your command's own lines above its array, then `ask.print`, then `ask.choices` verbatim, three options, a free-text answer normalised into one or asked again. Where your command puts it through `run-gate`, its shown text is those lines and that array, and the answer it returns, asked or recorded, is the one you record.

### `handoff answer`

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" --specs "${SPECS_PATH-}" handoff answer …
```

- `--command /<name>`, `--started <stamp>` and `--label='<the handoff>'` — as for `handoff prepare`.
- `--later` — where your command's text executes the handoff phases after its consent (`/brd-package`).
- `--option <n>` — the option picked: `1`, `2` or `3`.
- `--path='<path>'` — once for each path of the handoff's `deliverable_paths`, and `--paths-from='<file>'` for its `deliverable_paths_file`: at least one path in all.
- `--not-run='<reason>'` — only the fixed reason your command's text gives to close an answer `1` it will not act on, each `'` written `'\''`.

Its JSON: `print` — on the second or third option the *Declined by the user* line, the decline recorded with it, so make no `declined` call, nor with `--later`, which prints and records nothing: the call made again without it does both, or your end; with `--not-run`, its *Gate failed* line; on the first, nothing — and `label`, `answer`, `replaced` (the earlier answer, its line void), `declined` and `undeclined`.

### `handoff act`

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" --specs "${SPECS_PATH-}" handoff act …
```

- `--command /<name>`, `--started <stamp>`, `--prefix <prefix>`, `--folder='<folder>'` or `--keyless`, `--label='<the handoff>'` and `--recorded-branch <branch>` — as for `handoff prepare`.
- `--effect-started` — where your command found the effect guarding this handoff `started`: beside `--recorded-branch`, which needs it, and alone where the fact names no branch.
- `--path='<path>'` and `--paths-from='<file>'` — as for `handoff answer`.
- `--inputs-from='<file>'` — a file of the handoff's `inputs_read`, each path ended by a NUL byte: `printf '%s\0' '<path>' …`, each `'` a path holds written `'\''`.
- `--message-file='<file>'` — a file holding the handoff's `title`, a blank line and `Co-Authored-By: <the session model's name> <noreply@anthropic.com>` (§2.4).
- `--body-file='<file>'` — where `prepare`'s `forge` is `gitlab`: *`handoff pr`*'s body, written before this call.
- `--misrooted-stdin` — as *Gates* passes it; `--ended <stamp>`, never yours to add.

Its JSON: `ask`, the moving question, by *The question at the start* — on *Still in progress* nothing moves, and your end prints the handoff's line, §4.1's *Stopped before the handoff ran*; `print`; `branch`; `next`, null or the call below; `asked`, GitLab's answer; and `row`, `committed`, `pushed`, `sha`, `paths`, `hook_paths`, `clauses`, `nothing_at`, `acted` and `error`.

Once `act` returns no `ask`, set your command's branch fact, where it passes one, to a non-null `branch` (`run-folder.md`), and `command rm -f --` the message and inputs files, which an `ask`'s answer call reads. Where `act` exits 2 on a line that is neither a usage error nor one naming `no session id` or `no record of this run`, exits 128 or more, or the harness stops it at its timeout, it stopped part-way: print `Phase handoff: NOT handed off — handoff act stopped part-way (<the first line of its stderr>) — what it did stands as it left it`, `handoff act did not finish` where it printed none, labelled as the call was, and neither make it again nor undo anything. Its other exits are *Where python3 cannot run the script*'s.

### `handoff pr`

Where `act`'s `next` is not null, write the body, unless `act` took it — by §2.7 and §2.7.1's template fill, which `${CLAUDE_PLUGIN_ROOT}/skills/specs-git/handoff.md` holds, read unless its text is in this conversation word for word — to a file, with the Write tool, or as §2.7 there says where it cannot, and, where `next.run` is not null, make the call `next.run` with these added, one Bash call, `next.timeout_ms` its timeout:

- `--title '<title>'` — the handoff's `title`, each `'` written `'\''`.
- `--body-file '<file>'` — that file.
- `--misrooted-stdin` — as *Gates* passes it.
- `--command`, `--started`, `--branch`, `--mode`, `--label` — `next.run`'s, never yours to add.

Its JSON: `print`, printed as for `handoff act`, and `row`, `pr` and `url`. Remove the body file after it, save where a printed line names it. Where `next.run` is null, or the call exits other than 0 — save a usage error naming `--title` or `--body-file`, which you correct and make again — or the harness stops it, print the line §2.6's *Where `handoff pr` exits other than 0, or is never made* builds from the `handoff act` JSON, `next.line`, `next.reason` and GitLab's answer among it, read with the §4.1 and §4.2 texts it names from `${CLAUDE_PLUGIN_ROOT}/reference-parts/phase-handoff/handoff-to-main.md` as *The handoff by hand* reads it, unless in this conversation word for word; then record the branch as §2.6's *Record the branch left to merge* says. A `handoff pr` call that exits 0 has recorded it: make no record of your own.

## Where the script cannot start

Exit 2 means it did nothing, save where *Handoff* says otherwise: one `specs-git: not run (…)` line on stderr. Where that line begins `specs-git: not run (usage:`, your call was wrong: correct it and make it again, save a `handoff pr` call's, which *Handoff* scopes. Otherwise print the line and run this entry point by hand from its reference — for a start or an end, `Skill(skill: "workflows-core:reference", args: "specs-repo-git")`, then its §3 for start or its §4 for end; for `require-on-main`, `branch-check`, `open-runs` or `ignored`, as *Gates* says; for a `handoff` call, as *Handoff* says; `locate` and `ask-origin` have no by-hand path, and your stop, or your scan, is then as *Gates* says — and, where this is your start, run your end by hand too, and your `require-on-main` and `branch-check` (*Gates*). JSON with `error` set did part of its work and says so in `print`: print it and go on; never run that entry point again by hand. Where a `start` JSON has `error` set and `started` null, it could not save your run's record either: go on as a run whose start ran by hand — run your end by hand, §4 step 1's ask for a start that never finished its preflight yours on that JSON's `branch`, and your `require-on-main` and `branch-check` (*Gates*) — without running your start again. Where the call that exited 2 is your end and the script ran your start, the stay §4 step 1 reads is your last `start` call's `stay` field, the snapshot that call's `start_dirty` field, and the open run your run was typed under (§3.5) that call's `midrun` field; where that call named a `next` your run never made, or made only for the harness to stop it, §4 step 1's ask for a start that never finished its preflight is yours, on that call's `branch`. Where §4 step 1 then takes the landing or the here form, save where its (1) says neither the landing nor the here form commits anything, make in place of its steps 2 to 4 the call `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" --specs "${SPECS_PATH-}" land --branch <branch> --default-ref <default_ref> --command /<name>` — one Bash call with a timeout of 600000 ms, opened with `export SPECS_PATH='<the value>';` where *The call* opens your end call with it; `<branch>` the branch HEAD stands on, `<default_ref>` your last `start` call's `default_ref` field — with `--commit-key <K>` and `--register-rebuild <path>` as your `end` call carries them, `--snapshot -` where `start_dirty` is not null, with it, as JSON, on stdin (`<<'EOF'`, the JSON, `EOF`), and `--here` for the here form. Then do what §4 step 1's *By hand* paragraph, which names this call, says its `status` leads to; where it exits 2 on a line that does not begin `specs-git: not run (usage:`, or its JSON has `error` set, do what that paragraph says of that, in place of this section's own exit-2 rule.

## Where python3 cannot run the script

Any other exit with no JSON — neither 0 nor 2, and not the harness stopping the call at its timeout, which *When the JSON names `next`*, *Gates* and *Handoff* cover — means `python3` could not run the script at all, save where *Handoff* says otherwise. `workflows-core:specs-repo-git`'s by-hand steps call this same script, so *Where the script cannot start* does not serve a start, an end, a `next`, `land` or `declined`; `workflows-core:phase-handoff`'s by-hand steps for `require-on-main`, `branch-check` and `ignored` run git — `open-runs`' read this conversation alone — and call this script only for two reads, each with a fallback where it prints nothing — `owner-repo`, before a `gh` call, which then takes `$OWNER_REPO` as unset (§2.6.1 there), and `redact-url`, on row C's repair's pull, which then shows no pull output — so a gate's by-hand path still serves (below). Name the exit's `<reason>` by its number: 127 `python3 was not found`; 126 `python3 was found and could not be run`; 1 `python3 failed before the script could report — a module it needs did not load, or, on macOS, /usr/bin/python3 wants the Command Line Tools`; 128 or more `killed by signal <N − 128>`, an out-of-memory kill's 137 among them; any other `an exit the script never makes`. Then, by the call that exited:

- **Your start**: print `Specs preflight: NOT RUN (specs-git.py exited <N>: <reason>) — this run stops here, having written nothing; install or fix python3, then run this command again.` as your next output, and stop the run there: no later step, no tail and no end call. A run that cannot start the script cannot commit at its end either, so going on would leave work it cannot commit.
- **Your end, a call `next` names, or the `land` call *Where the script cannot start* names**: print `Specs repo: NOT COMMITTED (specs-git.py exited <N>: <reason>) — this run's files stay written and uncommitted in your specs checkout; install or fix python3, and the next run tries again.` as the run's `Specs repo:` line, where *End* says that line goes, and go on to whatever your command prints after it.
- **`declined`**: print `Declined paths not recorded (specs-git.py exited <N>: <reason>); this run's end takes them instead.` and go on.
- **`require-on-main`, `branch-check`, an answer call of either, `open-runs` or `ignored`**: print `<the entry point> runs by hand (specs-git.py exited <N>: <reason>).` as your next output, `<the entry point>` the one the call ran, and run it by hand as *Gates* says of its exit 2.
- **A `handoff` call**: an `act` call a signal ended, 128 or more, stopped part-way, and any `pr` exit gives §2.6's line (*Handoff*); otherwise print `Phase handoff: NOT handed off — specs-git.py exited <N>: <reason>` as the handoff's line, labelled as the call was, its by-hand steps calling this script too.
- **`locate`**: print `locate did not run (specs-git.py exited <N>: <reason>), so this stop is as its command writes it.` as your next output — or, in a run that creates what is not found, `locate did not run (specs-git.py exited <N>: <reason>), so no other branch was read for it, and this run goes on.` — and take your stop, or go on, as your command writes it where `locate` finds none, as on its exit 2.
- **`ask-origin`**: print `Open branches: origin was not asked (specs-git.py exited <N>: <reason>), so a branch another clone has pushed cannot be seen: this run goes on by what this clone holds.` and go on as on its exit 2.

## Citations

Which citations of `workflows-core:specs-repo-git`, by name or by its file's path, this text and the script's output serve, and which still read the reference, is the paragraph on `specs-repo-git` in the `reference` loader's entry-point rules, `${CLAUDE_PLUGIN_ROOT}/skills/reference/entry-files.md`; how one of `workflows-core:phase-handoff` is served is their paragraph on `phase-handoff` and their *Lookups*. The other files here but `run-key-set.md` hold `workflows-core:phase-handoff`'s text word for word, each naming under its title what it holds; never edit them.
