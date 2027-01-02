# Environment reference

[Getting started](../getting-started.md) says what each variable is *for* and what to export before your first use of this plugin. This page says what each variable **is** — its default, what happens when it is unset, and what happens when it points somewhere unreadable. The plugin documents 14 user-settable variables.

The fourteen are what the whole family needs. Ten are read by a reference this plugin ships, inside whichever plugin's command is running, `/frames` also checks `$SPECS_PATH` itself and stops on an unset one, and `/after-merge` reads three of them itself: `$SPECS_PATH`, without which it still runs but cannot name the next command, and, where it finds no record it can check, `$DOCS_PATH` and `$ARCHITECTURE_REPO_PATH`, to look for a merged branch there, while `/epic-report` reads `$SPECS_PATH`, and stops without it, and `$REPOS_PATH`, and `/project` reads `$SPECS_PATH` where it is given no path; the eleventh, `$WORKFLOWS_FABLE_ESCALATION`, is documented here and read by `/dev-workflows:implement` alone; the twelfth, `$XDG_STATE_HOME`, is read by `scripts/run-folder.py`, which every plugin whose commands keep a run folder ships; the thirteenth, `$WORKFLOWS_STATUSLINE_PLAN_USAGE`, is read by the status line `/workflows-core:statusline` installs; and the fourteenth, `$WORKFLOWS_ANSWER_RECOMMENDED`, is read by the `answer-recommended` hook before each question. Five of the fourteen are the price-table override and the four run-flag defaults, `$XDG_STATE_HOME` says where a command keeps a run folder, in whichever plugin it runs, `$WORKFLOWS_STATUSLINE_PLAN_USAGE` concerns no command, and `$WORKFLOWS_ANSWER_RECOMMENDED` concerns every one that asks; of the other six, `$WORKFLOWS_FABLE_ESCALATION` among them, the sibling plugins' own commands use these:

- `dev-workflows` uses `$SPECS_PATH`, `$REPOS_PATH`, `$GIT_USER_INITIALS`, since it branches a code repository, `$ARCHITECTURE_REPO_PATH`, through `/design`'s architecture grounding, and `$WORKFLOWS_FABLE_ESCALATION`, through `/implement`'s HIGH-RISK coding — not `$DOCS_PATH`, since it grounds nothing in documentation.
- `product-workflows` uses `$SPECS_PATH`, `$REPOS_PATH`, `$DOCS_PATH` and `$ARCHITECTURE_REPO_PATH`, through `/create-ard`, `/specify`, `/update-spec`, `/promote-decisions` and `/apply-decisions`, and `$GIT_USER_INITIALS`, since those last two and `/init-architecture` branch the architecture repository.
- `docs-workflows` uses `$SPECS_PATH`, `$REPOS_PATH`, `$DOCS_PATH` and `$GIT_USER_INITIALS`, since it branches a docs repository — not `$ARCHITECTURE_REPO_PATH`, since it authors no ARD.
- `security-workflows` uses `$SPECS_PATH` alone of its own.

All four, and this plugin's own commands that commit session files, also read `$GIT_USER_INITIALS` to name your session branch where your specs repository is in session-branch mode (*Session branch*, under `$GIT_USER_INITIALS` below) — `security-workflows` there and nowhere else.

Not among the fourteen are two variables of Claude Code's own:

- `CLAUDE_CONFIG_DIR` is the folder Claude Code keeps its settings, its transcripts, its plugin registry and its login in, `~/.claude` where it is unset. The [status line](../commands/statusline.md), the command that installs it, the [Watchbill reporter](watchbill.md), the [`skill-listing` and `after-compaction` hooks](hooks.md), the cost steps, `/diagnose-session` and the commands that save an agent's answer out of its transcript look for Claude Code's files there. What this family writes for itself stays under `~/.claude/`, wherever the variable points.
- `SLASH_COMMAND_TOOL_CHAR_BUDGET` is read by the `skill-listing` hook, to name what sets the limit on your machine.

Nor is `AI_MACHINE_NAME`, which the [status line](../commands/statusline.md) reads for the machine name its first line shows ([*Identity line*](../commands/statusline.md#identity-line)), and the [Watchbill reporter](watchbill.md#variables) for the name of the machine on its server's page.

## `$SPECS_PATH`

- **`$SPECS_PATH`** — the shared, team-visible store the whole family writes its artifacts and bookkeeping into. It is the one write root with no default: nothing is guessed.

**Resolution.** Used verbatim as a directory path. The specs-repository preflight and the terminal commit run every git call as `git -C "$SPECS_PATH"` and never change the working directory.

**When unset.** Cost, feedback and follow-up entries fall through to their report-only tier — the run says what it would have written and writes nothing. Nothing is ever written into the current working directory instead, since it may be a code repository. **[`/project`](../commands/project.md), given no path, stops too**, and says to give one. **`/frames` does not degrade — it stops.** *"Every path this command reads or writes is under it"*, so before it reads the address it stops and asks you to choose *Set SPECS_PATH*, which then asks for the path and uses it for the rest of the run, or *Cancel*, which ends the run — there is no option to continue without it.

**When it points somewhere unreadable or unwritable.** The same degradation, never fatal. A `.git` that resolves but is not writable is a read-only specs mount, a normal state, and degrades silently — save where it is a folder of a larger repository, or one inside the specs tree: `specs-preflight` names that in the same notice as in a clone that can be written, and the run treats `$SPECS_PATH` as misplaced (below). A path that is not a directory, or not a git repository at all, is never supported, so `specs-preflight` reports it in a notice, one line naming the variable and the path. Where that path is a `specifications/` directory mounted on its own, the line also names which of the two signals under *When it points inside the specs tree* below it matches, and the notice adds the stop's second line where it has one.

**The default branch of a clone that does not record it.** A clone made with `--branch` and `--depth` or `--single-branch`, or one whose `origin` you added by hand, does not say which branch is `origin`'s default. A run's start then asks `origin`. Where `origin` cannot say either, and the clone holds no `main` or `master`, the start says that no default branch is known: until one is, no document passes its gate, a handoff is refused, and the session files stay uncommitted in your working tree. The line names the command that records the branch. A repository with no `origin` has nobody to ask: with no `main` or `master`, the branch it stands on counts, but never one a handoff made, so the start then asks you to switch to your default branch and run again, or gives the command that makes one where the repository has no other branch.

**When it points inside the specs tree.** `$SPECS_PATH` must name the root of a dedicated specs repository — the directory that holds `specifications/` — never `specifications/` itself, nor a folder inside it. Two layouts are unsupported: a specs tree inside a larger repository, and a specs root that is itself a subdirectory named `specifications`. Pointed inside the tree, a run that resolves an address stops with `SPECS_PATH_INSIDE_TREE`, and any other run prints a `specs-preflight` notice and goes on — save on a checkout whose `.git` is read-only, where the preflight does nothing and prints none; a specs tree inside a larger repository draws a notice too, and either way the run commits nothing to the specs repository. To fix it, point `SPECS_PATH` at the root of a dedicated specs repository where the variable is set — the stop names the value to set, or the folders to move — and re-run.

- **A specs tree inside a larger repository** is unsupported because the plugin switches branches and commits in the repository `$SPECS_PATH` belongs to, which there would move the checkout of everything else that repository holds. A `$SPECS_PATH` below its repository's top level that the inside-tree check (below) does not stop draws a `specs-preflight` notice naming the top level, and the run goes on, treated as misplaced (below).
- **A specs root that is itself a subdirectory named `specifications`**, holding its tree at `specifications/specifications/`, is unsupported for detection rather than git: it cannot be told from the damage a misrooted run leaves (below), so it stops on every run. Set `SPECS_PATH` to the repository root and move the tree up a level, as the stop says.
- **The check.** Where `$SPECS_PATH` is set, `resolve-address` first tests, for every command that resolves an address, `/frames` among them, two signals, on a `<KEY>` and an `@<path>` address alike. An `@<path>` address is tested too, because a run that passed its own resolution on one would otherwise meet the same stop at a later lookup by key, of an ARD or a specification, after its expensive work.
- **The two signals.** `$SPECS_PATH` is, or is inside, a `specifications/` directory rather than a repository root; or it is, or directly holds, a specs folder — one whose artifacts assert a `key:` and a folder kind and whose name begins with that kind and key (for `$SPECS_PATH` itself, its physical name; a subfolder that is a link back into its own `specifications/` is skipped). So a root's templates, `README.md` or `docs/` never count, fresh or populated, and a specs repository nothing has been written into yet matches neither signal and is not stopped.
- **What neither signal sees** is a `$SPECS_PATH` outside any repository's top-level `specifications/` that is, or holds only, folders not named `<KIND>-<key>-`, such as a mount of a legacy unprefixed folder.
- **The stop.** Either signal stops the run with `SPECS_PATH_INSIDE_TREE` where it resolves its address, naming the variable, its value, the signal and the value to set: the directory that physically holds that `specifications/`, symlinks resolved, where it lies in the same git work tree, and otherwise *the directory that holds `specifications/`*. Where that directory is not its repository's top level, the stop adds that the layout is unsupported. It stops before any folder is searched or created, since every key would otherwise resolve to nothing and a creating command would create its folder at `specifications/specifications/…`. There is no option to enter a path for the one run: fix the variable where it is set.
- **Stray specs folders.** Where `$SPECS_PATH` names the right directory — a repository's top level, or a directory in a repository holding `specifications/` — but holds stray specs folders beside `specifications/`, the stop says so, names every stray folder and `specifications/` as where they belong, and adds the unsupported-layout clause where that directory is below its repository's top level.
- **When nothing on disk can tell.** Where nothing on disk says whether `$SPECS_PATH` is a specs root or a specs tree under another name — a path that is no repository, or one below its repository's top level holding no `specifications/` — the stop states both readings and what each needs, and you choose. Under the specs-tree reading, the folders belong in a directory named `specifications/`, and the stop names that directory and tells you to set `SPECS_PATH` to its parent.
- **Damage an earlier run left.** Where `$SPECS_PATH` is the `specifications/` directory directly under a repository root or anything inside it, or is itself a specs folder, or holds specs folders directly, the run stops whether or not a nested `specifications/` exists. Where one does, or where misrooted runs left bookkeeping under `$SPECS_PATH`, the stop adds one more line naming each, where it belongs, and which of these applies to it. Move them yourself, commit the move, then re-run: the plugin moves nothing and gives no commands.
  - Feedback and pending cost under `dev-workflows-feedback/` and `dev-workflows-cost/` there are never committed.
  - A `documentation/<slug>/dev-workflows/` there, and the bookkeeping and any `implementation.md` in a nested `specifications/`, are not committed while the variable stays wrong, but the first run after it is fixed commits them in the wrong place unless they are moved first.
  - A nested `specifications/` left in place is also searched for keys once the variable is fixed, so a key whose folder only it holds resolves there.
- **A run that resolves no address** is not stopped: `specs-preflight` tests the same signals at run start — on a checkout whose `.git` is writable, and on a path that is not a git repository at all, such as a `specifications/` directory mounted on its own — and prints a notice naming the variable, its value, the signal and the value to set, with every addition the stop would make, then runs on. On a checkout whose `.git` is read-only the preflight does nothing, so no notice is printed there. A command that runs its preflight before it resolves its address — `/product-workflows:idea`, and `/dev-workflows:vuln` on an address — prints that notice first and then stops, both naming the same cause.
- **What a stopped or noticed run does.** A stopped run and a noticed one alike — the notice for a specs tree inside a larger repository included — treat `$SPECS_PATH` as misplaced for the rest of the run: cost, feedback and follow-ups stay in the printed output, no resume pointer is written, and the specs-repository steps commit nothing, hand nothing off and switch no branch. Where `$SPECS_PATH` is a git repository with a writable `.git`, the preflight still fetches, and names any branch it stayed on where it would otherwise have switched. A stopped run writes nothing under `$SPECS_PATH`. A noticed run that goes on writes what the command itself writes — its deliverable, and any draft or record it keeps beside it, such as `implementation.md` — where the command puts it, and leaves it there uncommitted. That bound is the specs-repository steps' alone: a command that changes code or documentation still branches and commits in the repository it changed, and where that repository also holds the specs tree, its branch moves the specs checkout too, which is one more reason that layout is unsupported.

**When a folder in the tree is named outside the folder-name class.** Every folder name a run reads from the specs tree is held to one class before any command is built from it: letters, digits and combining marks of any script and `. _ @ + -`, its first character a letter, a digit or `_`, and no `..` anywhere — so `PRD-X-1-zahlungsauslösung` is in it, and a name holding a space, a quote, a `$` or a backtick is not. A run that resolves an address tests each folder on the resolved path below `$SPECS_PATH` — the folder itself, the PRD folder above an Epic, a slice's BRD folder — and stops with `ADDRESS_FOLDER_NAME`, which names the folder by its place in a listing of the folder above it, never by its name, and reads nothing under it. A key's search reads every folder it matches itself, building no command from a name, so a folder named outside the class stops only a run on its own key, and a run on its PRD or a sibling meets it in a listing instead. A folder the search cannot read, or one holding a file it cannot read where it looks for the folder's key, stops the run the same way, and is never taken for one that is not there. A folder a listing finds under a folder the run works in is named by its position in that listing instead, with the same remedy, and left out — or, where leaving it out could hide what the run must read whole, such as a BRD's slices that a split, an umbrella proposal or a flag sweep reads every one of, the run stops there. Either way, rename the folder into the class, or move it out of the tree, and re-run. An `@<path>` to a folder outside `$SPECS_PATH` is your own typed path, and is not tested against the class; but a path holding a line break, another control character or a bidirectional control — one that reorders how text shows — stops the run wherever it lies, with `ADDRESS_FOLDER_NAME` naming none of it, since resolution never prints one. A folder that an `@<path>` below `$SPECS_PATH` reaches through a symbolic link stops the run with `ADDRESS_FOLDER_NAME` too, and so does a `specifications/` that is one, and a link that stands where the folder of the key you gave would: a link somebody committed can point anywhere on your machine, and git would keep nothing written through it. The message names the link; put the folder itself in its place, or, where the link is your own, name the folder it points to. A run also tests each file it names itself there, or in a documentation or an architecture repository, before it reads, writes or passes it on, and does not follow a link that leads out of the repository: it names the link, and goes on as with a file it could not read or write. `$SPECS_PATH` itself may be a link.

**When it changes under a resumed conversation.** Each run of `specs-preflight` first prints one line, `Environment: SPECS_PATH=<real path> (origin <url|none|unknown>), REPOS_PATH=<value|unset>`, its `<url>` the specs repository's `origin` with every credential stripped — a token in the URL, or one an `insteadOf` setting injects, is never printed, and the line reads `unknown`, never `none`, where the helper that strips it cannot run — and the conversation carries it wherever it is resumed. Before the run hands its deliverable off, and before each write of its tail — feedback, cost, follow-ups, the resume pointer — the run compares the environment it now stands in with that line, and once more at its terminal commit where the record the run's start made stands — the file that start keeps under `~/.claude/dev-workflows/specs-git/`, which a run whose session id changed before its end does not find — comparing there only `$SPECS_PATH`'s real path and its `origin`, the one check a run that hands nothing off and writes nothing in its tail meets. Where they differ — a conversation resumed in another container, with `claude --resume` or a continuation — it prints `Environment changed: …` once, naming both, and from there commits, hands off and records nothing more in the specs repository, without asking, as it does for a misplaced `$SPECS_PATH`: its bookkeeping stays in the printed output, and what it already wrote stays where it is. Re-run in the container the run started in. A deliverable a command writes before its handoff is not covered — it lands where `$SPECS_PATH` names at that moment — save on `/dev-workflows:design` and `/product-workflows:specify`, the two commands that compare their session file's recorded environment before that write too.

### Two commands at the same time

Do not run two commands in one checkout of your specs repository at the same time, in two sessions say. Each switches branches and commits there, so the branch and the pull request of the second can carry the documents of the first, and the first goes on, now standing on the branch of the second. Give the second session a checkout of its own, a second clone or a `git worktree`, and set `SPECS_PATH` to it before you start Claude Code there:

```bash
git clone git@example.com:acme/specs.git ~/specs-2
export SPECS_PATH=~/specs-2
```

`git@example.com:acme/specs.git` stands for the address you cloned your specs repository from. A second clone is the simpler of the two. A worktree takes less space; in place of the `git clone`, make it on a branch of its own:

```bash
git -C "$SPECS_PATH" worktree add --no-track -b second-checkout ~/specs-2 origin/main
```

`main` stands for your default branch. Without such a branch, no document passes its gate and nothing is committed. A run's start there says that the plugin did not create the branch, and goes on; the feedback, cost and follow-ups of a run that hands nothing off are committed on that branch, which is yours to push. While another worktree stands on the default branch, a run cannot switch to it, and says so. A document of the one reaches the other once its pull request is merged.

### An `origin` that asks for a login

A run calls your specs repository's `origin` at its start, at some of its gates, at a handoff and at its end. Where git or ssh then asks for a login, by a window say, answer it and the run goes on. Where nobody answers, or `origin` refuses the login, the run prints one line that starts `Login: origin`, asks for none again, and goes on by what your clone holds. An ssh connection that stays silent for as long as a run waits, 30 seconds to five minutes by what it does, counts as not answered, since a run cannot see whether a window stands open. What it could not push stays in your clone: a session file for a later run to push, a handoff's branch with the command that pushes it. The next run may ask again, and a command that looks for its folder before its start can ask there too.

A stored login works all the way through, so store one and no run asks: a git credential helper where `origin`'s address starts with `https`, a key in your ssh agent where it goes by ssh.

### What you have said about git counts

A command that writes a document asks near its end what to do with it: branch, commit, push and open a pull request, just write the files, or cancel. If you have said it already in this run, in the line you started it with or since, in so many words, it does not ask again. It prints one line that starts `Not asked: how this run's files are handed off`, with your words and the answer it took, and names that answer in the next summary you confirm, or in its report, where you can take it back. What you said before you typed the command does not count.

- **The push needs its own word.** *Commit, push and open the pull request at the end* names it. *Finish it by yourself* or *I agree to everything* does not, so the run asks.
- **Commit only** is an end of its own: the run makes the branch and the commit, pushes nothing, and gives you the command for the push.
- What you say of one Epic, or of one document's handoff, counts for that one. Of two answers, the later one counts.
- It asks all the same where it finds what you could not know and what changes your answer: no `origin`, one it cannot reach, commits of your own that the push would carry, a specs repository in which nothing can be committed. The question about a possible secret, and the one before your checkout changes its branch under another open run, always come.

### A question about what a commit adds

Before a run commits your documents to the specs repository, on the way to a pull request, it looks through the lines the commit adds for what looks like a secret: a private key, a token of a known form, a password in an address, a password or a key given a value, with quotes or without, also in the cell beside its name in a table. It also asks about an added `.env`, keystore or key file, which it knows by its name, and about a token of a known form in the name of a new file or folder, of which it shows the first four characters. Where it finds one, it names each place, never the value, and asks once for all of them:

- **Stop — leave it uncommitted so I can remove it (Recommended).** Nothing is committed or pushed, and your documents stay as they are, the ones with a find not staged. The run's `Phase handoff:` line names each find and gives the commands that bring the documents to a branch and to `origin`: take the value out first, or run them as they are where it was no secret. Where a new file's own name looks like a secret, no line and no command shows it: the command has `NAME` there, for you to write the file's name in.
- **Not a secret — commit it.** The run goes on and says which place it committed after your answer. It looks once more right before it commits, and asks about what has changed since.

If you have taken the value out meanwhile, say so, and the run looks again. The question reaches you also where [`/answer-recommended`](../commands/answer-recommended.md) is switched on. Where nobody can answer, as in a run started with `claude -p`, *Stop* holds. A line that a document already held is no find, also in a document you renamed.

**A document can show a login on purpose.** Samples such as `<token>`, `YOUR_API_KEY`, `changeme` or `user:pass@localhost` pass. One that could be real is asked about: a password with digits, a whole token or key. Write the sample as `<password>`, or put `gitleaks:allow` in its line, and the question does not come.

**The files a run writes about itself bring no question**: feedback, follow-ups, cost entries, the implementation record, the resume pointer, the lists of automatic answers and the security register. What looks like a password or a token in a line the run adds to one of them is taken out as the file is committed, `[left out: looks like a password]` stands in its place, and a line that starts `Left out of` names the file. If it was no secret, write it back there and commit the file yourself: no run touches a line that is committed already. A file in which something was found that the run could not take out, because you saved it again each time or a git filter covers it, or because it is a patch or a picture, which a mark would break, stays out of the commit, and a line says so. If you saved it in the very moment in which git made the commit, that commit is taken back; where it cannot be, no run pushes it, and the line that says so names the commit, and the file to remove where the find was no secret.

Where the look cannot run, or cannot read a file, the run commits and says so. What a commit hook of the repository writes into the commit is not looked at. The look knows a secret by its shape alone, and it finds many, not all. A password made of plain words passes; and, in a document, one of digits alone, one under a table's heading, on the line after its name or in a sentence with no sign beside it, one in the shape of an Epic's key that a sentence leads up to, *the root password: ROOT-12-34*, one in brackets like an id, and the token of a badge or another picture, a private picture's too. So go on reading what you commit.

### A specs repository whose default branch takes no push

Where your specs repository protects its default branch, the plugin cannot push the session files it commits there — feedback, cost, follow-ups, the implementation record, the resume pointer and the security register. The first push the server refuses switches that clone to **session-branch mode**; you can switch it on in advance with `git -C "$SPECS_PATH" config workflows.sessionBranch true` — where a container mounts `.git/config` read-only, run it on the host instead, since the write fails there. In the mode, those files go to a branch of your own, `session/<identity>` — your identity from `$GIT_USER_INITIALS`, `git config user.initials`, the session branch your clone already uses, or the prefix your branches already share (see `$GIT_USER_INITIALS` below) — which the plugin keeps merged with the default branch and pushes; merge its pull request to land them. A run that finds no `session/<identity>` in your clone, the first in the mode among them, creates it there and says so: in its `Specs preflight:` line where the preflight's flush created it, and otherwise in its `Specs repo:` line. The run's `Specs repo:` line gives the `gh pr create` command that opens it.

Until that pull request merges, your specs checkout shows those files as modified or untracked: that is where every command reads and appends them. A file you remove (`rm`, `git clean`, `git stash -u`) or restore to its committed version is simply put back at the next run — save a pending cost file under `dev-workflows-cost/`, whose removal reads as its relocation and leaves your session branch. An entry only your session branch holds cannot be removed or rewritten by hand until that pull request merges: the next run puts it back, beside your edit. If git refuses a switch, a pull or a merge you make by hand because of them, run `python3 ~/.claude/plugins/cache/<marketplace>/workflows-core/<version>/scripts/session-branch.py --specs "$SPECS_PATH" lift --branch session/<identity>` first, and the same with `put-back --branch session/<identity> --default-ref refs/remotes/origin/<default>` after; the next plugin run puts them back on its own too. A session file that git-lfs or another filter covers is put back through that filter; where the filter fails, or hands back only what git stores, as git-lfs does where it is told to download nothing, `put-back` names the file and leaves the copy that stood there. Where `lift` prints a non-empty `unpreserved` list, it has changed nothing: those files hold entries not yet on your session branch, so run any plugin command first, which commits them, then lift — save a file the run's `Specs repo:` line says holds a change your session branch's version lacks, or the other way round: no run commits that file until your copy is the branch's version, which `git -C "$SPECS_PATH" show 'session/<identity>:<path>'` shows, with your own entries added after it, in the line endings your checkout gives the file; an edit or removal of an entry the branch your specs checkout stands on holds can then be made again. Once that pull request has merged, you can leave the mode: `git -C "$SPECS_PATH" config --unset workflows.sessionBranch`, and remove the push-refusal record: `(cd "$SPECS_PATH" && rm -f "$(git rev-parse --git-common-dir)/workflows/push-refused/<default>")`, and `git -C "$SPECS_PATH" config --unset branch.<default>.workflowsPushRefused`, where the record is that configuration key instead — on a clone whose record an older release of this plugin wrote, or where the file could not be written. The record is a file because some containers mount `.git/config` read-only; there, also run the `config --unset` on the host. In such a container every `git push -u` the commands run ends with `error: could not write config file` (or `could not lock config file`), sometimes after git has said the branch is "set up to track": the branch **is** pushed, and only its upstream is not recorded, which no command needs. If your identity changes (you set `GIT_USER_INITIALS` later), the runs go on with the branch used so far until its pull request has merged (*Session branch*, under `$GIT_USER_INITIALS` below).

**Commits of session files your local default branch still holds.** One that the server refused, or that nobody pushed, stays there, and a run on that branch takes its files to your session branch. Where the session branch holds them all, the run's `Specs repo:` line names those commits and the command that drops them, `python3 '…/scripts/specs-git.py' --specs '<your specs repository>' drop-ahead --default <default> --branch session/<identity>`. You can run it whenever you like: it looks again as it runs. Where the session branch does not hold a file as they have it, where a commit of another kind is among them, where the checkout stands on another branch, or where a file of yours is in the way, it says so and moves nothing. Where the session branch does not hold a file as they have it at a run's end, since a later run has changed it, say, the line names that file and no command: look at the commits, and keep what you want of them.

### Session files that an encryption filter covers

Where a filter such as one that encrypts covers the files a run keeps in your specs repository — feedback, cost, follow-ups, the implementation record — write it so that a failure shows: it exits with an error, and `git config 'filter.<name>.required' true` is set in every clone. In a clone without the key, git then refuses the checkout. A filter that hides its failure, one that ends in `|| cat` for example, leaves the encrypted text in the file's place; the next run adds its entry to that text and pushes it, and the entries written before it are then only in the history. git-lfs is not affected: a run refuses the pointer git-lfs leaves.

## `$REPOS_PATH`

- **`$REPOS_PATH`** — where your code clones live; one directory, or a colon-separated list. Defaults to `/workspace`.

**Resolution.** The **command** resolves a repository under it and hands the agent the repository's absolute path — no agent reads `$REPOS_PATH` itself. A directory counts as a clone only where it holds a `.git` entry of its own, tested before git runs there: a directory committed inside another repository and laid out as a git directory holds none, and git run in it would read the configuration committed with it. `code-scanner` and `diff-summarizer` return such a directory as `REPO_MISSING` before running git there, whatever path they are handed. The match is by `git remote get-url origin` slug where the command was handed the slug; where it lists candidates to offer you instead, your answer is resolved against that listing rather than matched against a directory name, so a rename changes the name a clone is offered under, never whether it is offered.

**When unset.** The default applies. A repository that is simply not mounted is reported as unresolvable rather than guessed at.

**When a clone has work in a submodule.** A run that brings a clone up to date before it reads it makes no switch and no pull that would take that work away, as git does without a word where the default branch has a file or a link in the submodule's place. It names the submodule, gives the command that brings the work to safety, and asks how to go on. In a sparse checkout, where git writes over a file it does not track, the same holds of such a file. It holds too of a file you have staged where the default branch has a file in its folder's place, and, on macOS and Windows, of one you have staged or changed where that branch has its name, or its folder's, in another case.

**When it points somewhere unreadable.** The scan reports the miss; a mount that is readable but not writable is a narrower case and is scanned at a pinned ref rather than refused.

### A repository that came with its `.git` folder

A repository can name programs for git to run, in its `.git/config` and in its `.git/hooks`. `git clone` copies neither; an unpacked archive, a shared folder or a copy from someone else's disk brings both. The reads this family makes run none of them. A fetch, a pull, a push, a commit or a switch is ordinary git and runs them, whichever repository it is: a code clone, your specs repository, a documentation or an architecture repository. Nothing asks you first. Read the two before you point a plugin at such a folder, or clone the repository from its server and use the clone.

## `$DOCS_PATH`

- **`$DOCS_PATH`** — your shipped product documentation's clone, **read-only** in its role as a docs-grounding root — the role this plugin's docs grounding and `docs-grounder` give it. Defaults to `/workspace/docs`. (`docs-workflows`' docs commands also use it as a write target for a docs repository — a different role, not a contradiction.)

**Resolution.** Docs grounding gates on it being a readable directory holding at least one markdown file — `.md`, `.mdx` or `.markdown`, outside any `node_modules/` — and a path that is a symbolic link to such a directory counts as one, while the specs repository, or a folder in it, does not; `docs-grounder` reads it and never writes to it.

**When unset.** The default is tried, and every miss — unset, missing, or no markdown found — is a silent, non-blocking skip. Grounding is advisory, never a gate.

**When it points somewhere unreadable.** The same silent skip.

## `$ARCHITECTURE_REPO_PATH`

- **`$ARCHITECTURE_REPO_PATH`** — a local clone of your organisation's architecture repository (technology radar, standards, principles, patterns, ADRs). No default.

**Resolution.** `--no-arch` turns off all three architecture sources — this variable's repository, the team decision records and the security registers; otherwise the variable when set. A validity gate then has to pass: a readable directory holding a catalog (`index.yaml`, `index.json`, `catalog.yaml`), a radar file (`radar.{yaml,yml,json,csv}` at the root or under `radar/`), or an ADR folder with a markdown file. Nothing scans for a clone — no repository name is common enough to search for.

**When unset.** Architecture grounding is `OFF` with a line naming this variable, and the run proceeds exactly as without it; the team knowledge base under `$SPECS_PATH/architecture/` and the security registers under `$SPECS_PATH/security/` are resolved separately, and still read where they exist.

**When it points somewhere invalid.** `OFF` with a reason naming the variable and what failed — never an error, never a gate or reviewer finding.

**Directory layout.** The layouts `architecture-grounder` recognises — catalog, radar, decision, standards, principles, patterns and reference-architecture folders — are listed in that agent. Grounding never writes or switches the clone: it fetches it, and pulls it only where you say so. Only `/product-workflows:init-architecture`, `/product-workflows:promote-decisions` and `/product-workflows:apply-decisions` write an architecture repository, each on a branch of its own, and `/after-merge` brings its checkout back to an up-to-date default branch once such a branch has merged; `/product-workflows:create-ard`, `/product-workflows:specify`, `/product-workflows:update-spec` and `/dev-workflows:design` report its branch, commit, date, uncommitted changes and how many commits it is behind.

## `$GIT_USER_INITIALS`

- **`$GIT_USER_INITIALS`** — your branch identity string: lowercase letters, digits and `-`, starting with a letter or a digit, such as `ig`; no default, and nothing fails when it is absent.

**Resolution.** It is rung 1 of the identity ladder every command applies wherever it creates a git branch. The rungs run in order, stopping at the first non-empty result: this variable, then `git config user.initials`, then inference from existing branch names, then a prompt.

**When unset.** The ladder falls through — there is no error, only degradation to a less certain source. Where the target repo's documented convention has no name-or-initials segment, the variable is simply unused for that repo.

**Session branch.** In session-branch mode (see `$SPECS_PATH` above) the same ladder names your session branch, `session/<identity>`, but stops before its prompt, since the steps that commit those files ask you nothing but whether another run of this session is still open: with no identity, or with a value of another form, such as `IG`, the run leaves its session files uncommitted and its `Specs repo:` line says what to set. With neither this variable nor `git config user.initials` set, a clone that already has a session branch goes on with it, however many branches others make. Set your initials, or change them, and they take effect once everything on the session branch you used so far is on the default branch: until then each run goes on with that branch, so that none of its files leaves your checkout, and says so in one line, with the command that opens its pull request. A merge commit, a squash and a rebase all count, and the next run then uses the branch your new initials name; only where somebody has edited one of those files' entries there in the meantime does it take one more pull request. If somebody else commits to the old branch too, as when the plugin had guessed a colleague's name before you set yours, your initials take effect at once, and the files you had there come back once that branch has merged. Where the files on the old branch are not to land at all, delete that branch in your clone (`git -C "$SPECS_PATH" branch -D session/<old initials>`): they leave your checkout with it, and the next run takes the new name.

**When it points somewhere unreadable.** Not applicable — this variable holds a literal string, not a path.

## `$DEV_WORKFLOWS_COST_PRICES`

- **`$DEV_WORKFLOWS_COST_PRICES`** — optional override path for the token-price table session-cost reporting prices against; this plugin ships its own default table, so setting it is never required.

**Resolution.** First-found-wins, two tiers: `$DEV_WORKFLOWS_COST_PRICES` (a path) → the bundled `${CLAUDE_PLUGIN_ROOT}/references/cost-prices.yaml`. Whichever file resolves must carry a top-level `models:` map keyed by model id — a file missing that wrapper, override or default, prices every model as `cost_usd: null` rather than raising an error.

**When unset.** Resolution falls straight through to the bundled default; a `cost-prices.yaml` dropped into a repository is read by nothing. Of the variables the family itself defines, this is the one most users never touch.

**When it points somewhere unreadable.** Treated the same as "not set at this tier" — resolution continues to the bundled table rather than failing the run.

**Its name keeps the `DEV_WORKFLOWS_` prefix deliberately**: renaming it would silently ignore every setting already exported on a working machine. See [Session cost](session-cost.md) for what the table prices.

## `$WORKFLOWS_FABLE_ESCALATION`

- **`$WORKFLOWS_FABLE_ESCALATION`** — whether `/dev-workflows:implement` writes the code of a HIGH-RISK change on Fable rather than on the model it would otherwise write it on: `ask`, `always` or `never`. `/implement` alone reads it. It is no run flag and has no command-line form, so it is not among the three under Run flags, below.

**Resolution.** Matched case-insensitively, after trimming surrounding whitespace. `ask` asks you before the run's first HIGH-RISK coding step, stating how Fable's per-token price compares with the other model's, with Fable recommended; `always` takes Fable without asking, and `never` keeps the other model, each saying so in one line as it decides a HIGH-RISK run's coding. The answer, or the setting, covers every step that writes or fixes the run's code while the run is HIGH-RISK: the plan's steps, the fixes for a failing test, lint or build, and the fixes after review. A run re-classified below HIGH-RISK codes as its new class says from then on, and one that rises back applies a choice it already made, without asking again; only a resume, below, can ask again. Where a Fable step fails outright before any Fable step group has come back with a readable return, the run retries it once on the other model and codes on that model from then on, printing `HIGH-RISK coding on <model> — a Fable dispatch failed outright (fallback)` as it falls back, so that a run that stops before its report has said so too. Nothing is escalated, whatever the value, where any of these holds:

- the run enforces a model with `--enforce-model`, which decides every step's model itself;
- the session already runs on Fable or Mythos, which writes the code on its own model;
- the run fixes a security finding, or cannot rule one out, since Fable's safety filters would re-run such requests on Opus and the run would pay twice;
- Fable is not reachable from the session; under `always`, the run says so in one line.

A stopped run you resume on a session on Fable or Mythos, or under `--enforce-model`, keeps the earlier choice as it stands. Otherwise it keeps an answer you gave it, an answer for Fable taking the Fable model the session reaches now, and keeps the other model where a fallback or a security finding chose it; a choice of Fable gives way to the other model where Fable is no longer reachable; a choice the setting made follows the setting's value when you resume; and one made because Fable was not reachable is tested again. Under `ask`, either of the last two can then be asked again, at the run's next HIGH-RISK coding step. A resume prints its lines about the choice only where the run is HIGH-RISK, save the line a bad value prints, which it prints wherever it reads the variable.

**Where it is set.** In the environment the session runs in, as the other variables on this page are. No command writes it, and an answer to the question decides only the run it was given in.

**When unset.** `ask`: the run asks. A value that is empty, or only spaces, reads the same.

**When the value is bad.** Any value but the three reads as `ask`, and the run prints one line saying so; nothing stops.

**When it points somewhere unreadable.** Not applicable — this variable holds a literal value, not a path.

**A one-run route to Fable**, whatever the variable says, is `--enforce-model=fable` (Run flags, below). It runs every subagent the run dispatches on Fable — the planner, the reviewer and the scanners too, not only the steps that write code — and asks nothing.

## `$XDG_STATE_HOME`

- **`$XDG_STATE_HOME`** — where programs keep state that should outlive a session, from the XDG Base Directory specification; not a variable of this family's own. A command that keeps a **run folder** — its working state for one run, so that a run stopped mid-way (a crash, a container restart, usage limits) continues when you run the same command again on the same machine — keeps it under this directory. A command's own page says whether it keeps one.

**Resolution.** Where it is set to an absolute path, runs keep their state in one directory under it, a folder per run, readable by you alone; a run that stops names its folder. The family writes nothing else under it.

**When unset.** The specification's default, `~/.local/state`, takes its place. A value that is empty reads the same, and so does a relative path, which the specification says to ignore.

**When it points somewhere unwritable.** The run goes on exactly as it would without a run folder, after one line, `NOTE: no run folder (<reason>); continuing without one`, and cannot then be resumed. A command never fails because of its run folder, and the same holds for a folder that stops being writable mid-run.

**Where to point it.** At a directory that survives what you want a run to survive: on a host, the default survives a reboot; in a container, the default survives a restart only where the container keeps `~/.local/state`, so point this variable at a directory it keeps, or keep that one. A run folder may hold what the run handed its agents and what it showed you — code, diffs and a customer's words among them. One that finishes is removed at its end; one that stops is kept, so that running the same command again can resume it, and is removed by a later run of any command that keeps one once no session has written it for 30 days.

## `$WORKFLOWS_STATUSLINE_PLAN_USAGE`

- **`$WORKFLOWS_STATUSLINE_PLAN_USAGE`** — whether the status line also shows the usage limits Claude Code does not pass to it: an Enterprise seat's monthly usage budget and the per-model weekly windows. Only the status line reads it.

**Resolution.** `1` turns it on; any other value reads as unset. It is off until you ask for it because the status line then sends your Claude Code login token to Anthropic's usage endpoint, at most once every five minutes. [The status line's page](../commands/statusline.md#usage-limits) says where the token comes from and what each figure is.

**Where to set it.** In the `env` block of your `settings.json`, in the folder `CLAUDE_CONFIG_DIR` names or, where it is unset, in `~/.claude`, so that the status line inherits it.

**When unset.** Nothing is sent, and the status line shows the limits Claude Code passes to it.

**When it points somewhere unreadable.** Not applicable — this variable holds a literal value, not a path.

## `$WORKFLOWS_ANSWER_RECOMMENDED`

- **`$WORKFLOWS_ANSWER_RECOMMENDED`** — whether each session answers a question with its recommended option by itself: `on`, or `threats`, which does so for what becomes of a threat too, and where the recommendation is that an Epic relies on another one that holds the work already. It is what [`/workflows-core:answer-recommended`](../commands/answer-recommended.md) does for one session, for every session that has the variable.

**Resolution.** What was typed in the session comes first: `on`, `threats` and `off` each win over the variable there, also after a resume. Then the variable, matched case-insensitively, without the spaces or quotes round it. `1`, `true` and `yes` read as `on`; `0`, `false` and `no` as `off`.

**Where it is set.** In the file a container takes its environment from, for everybody who starts one from it, or in the `env` block of one project's `.claude/settings.local.json`, for you alone. Not in your shell's profile: every session of the machine would take it, and background sessions share the environment of the one that started their service. A session reads it as it starts.

**When unset.** Off: each session asks until `/workflows-core:answer-recommended` is typed in it. An empty value reads the same.

**When the value is bad.** It counts as `off`. The hook shows a line at each question that names the value, until it is mended or a level is typed in the session; `status` says it too.

**When it points somewhere unreadable.** Not applicable — this variable holds a literal value, not a path.

## Run flags

Three flags change what a run does around its work, and each has an environment variable, below, as its persistent default; `$WORKFLOWS_FABLE_ESCALATION`, above, is no flag's default. A flag on the command line always wins over its variable; with neither, the flag is off. A flag may stand anywhere in a command's arguments — save inside the free-text request of a command that takes one, such as `/implement` or `/feedback`, where only the flags before the request starts and those it ends with are read.

| Flag | What it does | Its default |
|---|---|---|
| `--skip-costs` | The run writes no cost entry. The session's cost checkpoint still advances, so the next run's window starts where it should. | `$WORKFLOWS_SKIP_COSTS` |
| `--skip-feedback` | The maintenance phase records bugs in the plugin only, and drops the in-session Lessons Learned report. | `$WORKFLOWS_SKIP_FEEDBACK` |
| `--enforce-model=<model>` | Every subagent the run dispatches runs on one model, in place of model routing's choice for each step. | `$WORKFLOWS_ENFORCE_MODEL` |

A fourth flag, `--checks-first`, belongs to `/dev-workflows:implement` and `/dev-workflows:fix` alone. Both run nothing of a change, its tests included, before an Opus review has read it. With this flag you say that they may: lint, build, type-check and tests, and the fixes of what fails, come before the review, so that no fix follows its verdict only because a check failed, and they run again after it only where the review changed a file. Its default is `$WORKFLOWS_CHECKS_FIRST`, and like the first two it is on when given bare and off with `=false`.

`--skip-costs` and `--skip-feedback` are on when given bare, and `=false` turns one off for a single run against its variable. `--enforce-model` takes its model after `=` or as the next argument, and accepts:

- a family — `opus`, `sonnet`, `haiku` or `fable` — which runs every dispatch on that family's model;
- a family's newest model named by version, such as `opus5.6` or `claude-opus-5-6`, which runs as the family, since Claude Code's agent tool chooses models by family only; an older version, `opus5.5` among them, stops the run and says to name the family instead, so set `opus` to stay current when a new model arrives;
- `routing`, which turns enforcement off, as an unset variable does.

Any other value, or a model the session cannot reach, stops the run before it writes anything. A command a flag does not apply to ignores it. For example, `/dev-workflows:implement ACME-77-01 --enforce-model=opus --skip-feedback` runs every dispatch on Opus and writes no Lessons Learned report. The Model routing pages of `dev-workflows` and `product-workflows` say what enforcing one model changes for their commands.

## `$WORKFLOWS_SKIP_COSTS`

- **`$WORKFLOWS_SKIP_COSTS`** — the persistent default for the `--skip-costs` run flag; a command it applies to still advances the session-cost checkpoint (pricing nothing), but never writes a cost entry into `$SPECS_PATH`.

**Resolution.** Read as a boolean: `1`, `true` or `yes`, matched case-insensitively, is on; any other value, and an unset variable, is off. A `--skip-costs` flag on the command line always overrides it.

**When unset.** Off — the command's cost phase runs exactly as if the variable did not exist.

**When it points somewhere unreadable.** Not applicable — this variable holds a literal value, not a path.

## `$WORKFLOWS_SKIP_FEEDBACK`

- **`$WORKFLOWS_SKIP_FEEDBACK`** — the persistent default for the `--skip-feedback` run flag; narrows a command's maintenance phase to bug capture only.

**Resolution.** Same boolean grammar as `$WORKFLOWS_SKIP_COSTS` above; a `--skip-feedback` flag on the command line always overrides it.

**When unset.** Off — the maintenance phase dispatches `impl-maintenance` exactly as if the variable did not exist.

**When it points somewhere unreadable.** Not applicable — this variable holds a literal value, not a path.

## `$WORKFLOWS_CHECKS_FIRST`

- **`$WORKFLOWS_CHECKS_FIRST`** — the persistent default for the `--checks-first` flag: `/dev-workflows:implement` and `/dev-workflows:fix` run their checks before the review ([Run flags](#run-flags)).

**Resolution.** Same boolean grammar as `$WORKFLOWS_SKIP_COSTS` above; a `--checks-first` flag on the command line always overrides it.

**When unset.** Off — nothing of a change runs before its review.

**When it points somewhere unreadable.** Not applicable — this variable holds a literal value, not a path.

## `$WORKFLOWS_ENFORCE_MODEL`

- **`$WORKFLOWS_ENFORCE_MODEL`** — the persistent default for the `--enforce-model` run flag; pins every subagent a command dispatches to one model, bypassing model-routing's own per-step selection.

**Resolution.** An alias, a full model id, or `routing`; resolved against the run flags' alias table and reachability check. Unset, set but empty, or set to `routing` (matched case-insensitively, as the aliases are) means no enforcement. An `--enforce-model=<value>` flag on the command line always overrides it. Where the agent tool's `model` parameter accepts only family names (`opus`, `sonnet`, `haiku`, `fable`), as Claude Code's does today, a family alias enforces that family and the harness picks its version, and a version-specific value (`opus5.6`, `claude-opus-5-6`) is honoured only when it is its family's newest row (in the model-routing chain, or for Haiku in the run flags' Haiku rows), and is then passed as the family name, so `opus5.6` runs on whatever Opus the harness selects — while any other version-specific value (an older row such as `opus5.5` or `opus5`, an id on no chain, or a Fable id) stops `RUN_FLAGS_MODEL_UNAVAILABLE` with a message suggesting the bare family.

**When the value is bad.** On a run whose command line gives no `--enforce-model` of its own, a value matching none of these forms stops every command `--enforce-model` applies to with `RUN_FLAGS_BAD_MODEL`, and a value that resolves to an unreachable model stops it with `RUN_FLAGS_MODEL_UNAVAILABLE` — both before any write, when the run flags are stripped, each message tagging the value `(from WORKFLOWS_ENFORCE_MODEL)` so the environment, not the command line, is the thing to fix. A command it does not apply to ignores it silently, bad value or not.

**When unset.** No enforcement — model routing selects each step's model exactly as if the variable did not exist.

**When it points somewhere unreadable.** Not applicable — this variable holds a literal value, not a path.
