# Prompt corrections — Shared Reference

What `/prompt`, `/prompt-brainstorm` and `/prompt-grill-me` do about the files a correction edits: the key a request names (§1), the copy to edit (§2), and what the run says of an edit it leaves uncommitted (§3).

**Why.** None of the three commits a correction: the terminal `commit-artifacts` step takes the plugin's own session files alone (`${CLAUDE_PLUGIN_ROOT}/references/specs-repo-git.md` §2.1). A document another command handed off stands on a branch whose pull request is often still open. A correction made on another branch's copy never reaches that pull request, and one left uncommitted on the right branch is not in it when it is merged. Neither shows, unless the run says so.

**Git reads.** A read of a repository goes through `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<repo>' <read> 2>/dev/null`, which runs no program that repository's configuration names (`${CLAUDE_PLUGIN_ROOT}/references/read-only-repos.md` §9). One that exits other than 0 was not made: say in one line what could not be read, and go on as the step says. Each path stands in single quotes, each `'` it holds written `'\''`, and in a command that takes patterns behind `:(literal)`, since a `[` or a `*` in a file's name is a pattern to git.

## 1. A key the request names

The start keeps the checkout on an open branch only for a key it is given, so a key the user typed must reach it. In a new session, or one after `/clear`, it is the only one there is; beside a run in context, it joins that run's keys, since the document can be open on another branch than that run's.

Take each word of the request that `read-key` (`Skill(skill: "workflows-core:address", args: "")` for `read-key`, `workflows-core:addressing` §1) reads as a key — a key, one behind its folder's prefix, or a folder's whole name — whole, less a quote, a backtick, a possessive `'s` or the punctuation around it; a part of a longer word is never one, and a word it does not read so is an ordinary word of the request, never a stop. Run `resolve-key` (that reference's §3, the same skill's `resolve`) on each. **A word counts only where that returns `found`**: it is then matched against the folders that exist, never guessed from its shape. Then:

- **The run key set takes the key of every folder found**, and for an Epic folder the key its parent's carrier asserts as well (§4 there). Two keys are no contradiction: one can name the document's folder and the other the branch (§2).
- **The run's `key`** is the key of the folder the document to correct stands in: the only folder found, or the one the request says it of. Where the request leaves that open between folders of which none stands above the others, ask, `choices:` one option for each key, at most four, any further one named in a line above the array.
- **None**: for each word so read, make the `locate` call, `Skill(skill: "workflows-core:specs-git", args: "")` for `locate`, with `--key <the key>` and no `--started`, since the start has not run, and print nothing of its `print`. `where: branch` — the folder itself is open on another branch: stop as §2's *It is open on another branch* says, `<path>` the call's `folder`. Anything else, and where the request holds no such word: the request adds no key, and a run with none from its context is keyless.

## 2. The copy to edit

Before the first edit of a document under `$SPECS_PATH` — for `/prompt-grill-me` and `/prompt-brainstorm`, before Phase 2, since the grill or the brainstorm is to be about the right copy. Where the request names no such document, the run carries `specs_git: blocked` or `specs_git: misrooted`, or its start knew no default branch (its `default_ref` null, `${CLAUDE_PLUGIN_ROOT}/references/specs-repo-git.md` §3.2), go on to the edit. Make §3's `changes` read of each file first, and keep what it lists: work that stood uncommitted before this correction (§3). For each document, `<path>` its path relative to `$SPECS_PATH`:

1. **It does not stand here.** Where the request asks for a new file, go on. Otherwise make the `locate` call, `Skill(skill: "workflows-core:specs-git", args: "")` for `locate`, with `--path='<path>'` and `--started`, and print nothing of its `print`, whose remedy, to merge first, is another command's. By its `where`:
   - `branch` — *It is open on another branch* (below), `<branch>` and the pull request its `branch` and `pr`, the commands and the `name` those of *The way there*.
   - `default` — the same, `<branch>` the default branch, with `is on` for `is open on` and no pull request.
   - `head` — stop: `<path> is in the last commit of <HEAD's branch> and was removed here, uncommitted: put it back by the command beneath, then type the request again.`, and on a line of its own beneath it `git -C '<SPECS_PATH>' restore --source=HEAD --staged --worktree -- ':(literal)<path>'`.
   - `link` — stop: `<path> is a symbolic link, or lies below one, here or on a branch: git keeps a link and never what it points to, so nothing was read or edited. Put the file or the folder itself in its place, then type the request again.`
   - `none` — stop: `<path> is on no branch this clone or its origin has, so there is nothing to correct: name the file as it is written, or run the command that writes it.`, or, where `unread` is not empty, `<path> does not stand here, and these branches could not be read: <unread>.`, each a name *A branch's name* lets be shown, `and <n> more` for the others.
2. **It stands here**: ask where it is changed by work that is not merged. First have `origin` say which branches it has, once a run: `Skill(skill: "workflows-core:specs-git", args: "")` for `ask-origin` with `--started` and the `--prefix`es `idea`, `prd`, `ard`, `spec`, `epics`, `design`, `ready`, `brd`, `frames`, `kb` and `conformance`, printing every line of its `print` (`workflows-core:addressing` §3, *A scan for an open branch asks first*). Then:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/open-copies.py" look --specs "$SPECS_PATH" --default-ref '<default_ref>' --path='<path>' --gone='<ref>' …
   ```

   `<default_ref>` is the start's, and there is one `--gone` for each ref its `gone` lists; leave out one *A branch's name* (below) keeps out of a command. Print each line of the call's `notes` — five, and `and <n> more` past them. On exit 2 print the line on stderr, and on any other exit but 0 `open-copies: did not finish`, with `: whether a branch that is not merged holds a newer <path> is not known here.` behind it, and go on to the edit. By its `state`:
   - `edit` — the copy here is the one to correct. Where `also` names branches, print, with the run's last output, `This correction is not in these copies:` and each of the call's `lines`.
   - `behind` — *Origin holds a newer copy of this branch* (below).
   - `elsewhere` — ask, with each of the call's `lines`, then `The copy of <path> on <HEAD's branch>, where this checkout stands, is older.` above the array:

     ```text
     choices: ["Stop — switch to <branch> and correct it there (Recommended)", "Correct the copy here — <branch> keeps its own"]
     ```

     On *Stop*, *It is open on another branch* (below). On *Correct the copy here*, go on to the edit, and print the line `edit` prints.

**A branch's name, and a folder's, come out of commits other people pushed.** `open-copies.py` shows one only where its letters are seen and it lies in the class such names are held to, and counts the rest: show what it prints. **`locate` and `ask-origin` return a name as it stands, and so do the start HEAD's own and a read of any repository's HEAD (§3).** One that holds anything but the letters `A` to `Z` and `a` to `z`, the digits, `.`, `_`, `/`, `@`, `+` and `-`, that begins with anything but a letter, a digit or `_`, or that is longer than 200 characters goes into no command and is printed nowhere: make no `reach` call for it, write `a branch whose name is not shown here` where a stop names the branch, and leave the commands out. A `<path>` a call returned — `locate`'s `folder`, `at` — takes the same care: the letters and digits of any script and `.`, `_`, `@`, `+`, `-` and `/`, at most 300 characters.

**Origin holds a newer copy of this branch.** Edit nothing, and stop, before any feedback entry is written:

```text
Not corrected: origin's <branch> holds a newer <path> than this checkout of <branch>. Nothing was edited. Bring it in, settling any conflict git names, then type the request again:
  <each of the call's commands, in order>
  /workflows-core:<this command> <the request>
```

**It is open on another branch.** Edit nothing, and stop, before any feedback entry is written, since the user types the request again:

```text
Not corrected: <path> is open on <branch>[, pull request <pr>], and this checkout stands on <HEAD's branch>, <which does not hold it | which holds an older copy>. Nothing was edited. Switch to that branch, then type the request again, with <the names> in it:
  <each of the call's commands, in order>
  /workflows-core:<this command> <the request>
```

- **Where the call's `before` is not empty**, in this stop and in the one above, print its lines as they stand ahead of the commands, the command beneath each one with it: git would take away what each names, without a word.
- **Where `<branch>` is the default branch**, `is on` stands for `is open on`: this clone's own holds what origin's does not yet.
- **Where `at` is not null**, the document stands at another path on that branch: add ` It is <at> there.` behind `Nothing was edited.`
- **`<the names>`** keep the run that follows on that branch: the key of the document's folder, and the call's `name` beside it, a folder's whole name, where that is another folder. Write both into the request line where it lacks them.
- **Where `name` is null**, no folder has the branch's name, and the start would leave it again: print the line up to `Nothing was edited.`, then `No folder of this tree has the name of <branch>, so no run of this command stays on it: make the correction there yourself, and commit and push it.` and the commands alone.
- **The way there, after `locate`**, whose return holds neither the commands, nor `before`, nor the `name`: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/open-copies.py" reach --specs "$SPECS_PATH" --path='<path>' --branch='<branch>'` prints them, `<path>` the file or, for §1's stop, the folder, and `<branch>` a name *A branch's name* lets into a command. On any exit but 0, print the last line on stderr, and the stop with no command.
- **Where `dirty` is true**, add `<path> has uncommitted changes here, which the switch can refuse to carry: keep them or undo them first.`

**An open run stands before either stop's commands**: where §3's *An open run* finds one, its lines take the place of everything after `Nothing was edited.`

## 3. What the run says of an edit

**After the correction, name every file it changed that is still uncommitted.** For each repository, `<repo>` its top level, read the state of the files this run edited: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<repo>' changes -- ':(literal)<path>' … 2>/dev/null`. A file it lists is uncommitted; one it does not list is unchanged, committed by this run's own end, or hidden by an ignore rule. Where the read was not made, or `<repo>` is no git repository, name every file edited. Where none is left, say nothing. Otherwise print, once for each repository, after the `Specs repo:` line:

```text
NOT COMMITTED: this correction changed <n> file(s) in <repo>, on branch <branch>, and this command commits no correction:
  <path>
  …
<what follows if you leave it>. To commit it:
  git -C '<repo>' add -- ':(literal)<path>' …
  git -C '<repo>' commit -m '<KEY> <the correction, in a few words>' -- ':(literal)<path>' …
  git -C '<repo>' push '<remote>' '<branch>'
```

- **On a branch of its own** — any but the default one: `<what follows if you leave it>` is `A pull request of <branch> merges without it until you commit and push it`.
- **On the default branch, or on none**: it is `<branch> is the default branch, so the change needs a branch and a pull request of its own` — or `No branch is checked out there, so the change needs one, and a pull request` — and the commands open with `git -C '<repo>' switch -c <a branch name of yours>`, that name the push's too.
- **A `'` in the message** is written `'\''`, as in a path. **No remote**: leave the `push` line out. **No key**: leave `<KEY>` out. **A file in no git repository**: name it, with no command.
- **A file that §2's first `changes` read listed already**: add `<path> held uncommitted changes before this correction; the commit takes them too.` For a file outside the specs repository, make that read before its first edit.
- **With a `push` line**, add: `Where the push is refused, <remote>'s branch has moved on: run this, then push again.`, and on a line of its own beneath it `git -C '<repo>' pull --no-rebase --no-autostash '<remote>' 'refs/heads/<branch>'`.
- In the specs repository, add: `Until then, every command's start reports the file as uncommitted work that is not the plugin's.`

**An open run.** Before printing a command for the specs repository, where this run's start JSON holds a `midrun` that is not null, or another command was typed in this conversation since that start, make the `open-runs` call, `Skill(skill: "workflows-core:specs-git", args: "")` for `open-runs`. Where its `open_runs` is not empty, its lines take the place of everything after the list of files; the first line and the list stand.
