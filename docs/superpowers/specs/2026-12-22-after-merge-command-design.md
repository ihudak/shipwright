# `/workflows-core:after-merge` — what happens once the pull requests are merged

Status: approved by the user, 2026-12-22.

## Intent

A Shipwright handoff opens one or more pull requests. The user merges them and tells Claude "merged". No Shipwright rule covers that message, so Claude guesses what to do. This command replaces the guess with fixed steps: check that the pull requests really merged, bring each repository back to its default branch, delete the merged branches, and say what comes next.

## Goals

1. Check, on the hosting service, that every pull request Shipwright opened for this work is merged. The user's word is not evidence.
2. In each repository involved (specs, code, docs, architecture): switch to the default branch, pull, delete the merged branches.
3. Suggest the context step (`/compact` or `/clear`) and the next command, phase and role.
4. Where a folder holds 20 or more removable resume pointers, open one pull request that deletes them.

## Non-goals

- Merging or approving a pull request, or resolving conflicts.
- Reacting to the word "merged". The command is typed-only, as the family's commands are, so a session using another framework never triggers it.
- Worktree cleanup and `--worktree` mode (postponed), and per-container clones (a separate design in the container repository).
- Deleting branches on the hosting service. The command deletes local branches only.

## What would make it a failure

- It deletes a commit that is in no merged pull request.
- It says "merged" when the hosting service did not answer, without saying so.
- It moves a checkout off work that is not finished.
- Running it leaves a repository dirty.

## Approaches considered

How the command knows which pull requests to check:

- **A. Handoffs record what they push.** Exact, and it survives `/clear`, compaction and restarts. Every place that opens a pull request has to write a record.
- **B. Work it out from git and the hosting service.** Handoffs do not change, but it cannot tell the pull requests just opened from older ones, or from another container's.
- **C. Read the conversation.** No new machinery, but lost on `/clear`, compaction or restart.

**Picked by the user: A, with B as the fallback** where no record is found.

How often to open the pointer-cleanup pull request: on every find, at a threshold, or never. **Picked by the user: at a threshold**, 20 in one folder.

## The record

One JSON file per pushed branch, under `~/.claude/dev-workflows/opened-prs/`, outside every repository. One file each, so parallel sessions never write the same file, and a later push of the same branch replaces its own record. The file name derives from the repository's host and slug and the branch.

| Field | Holds |
|---|---|
| `repo_path` | the checkout's top level |
| `host`, `slug` | the `origin` they were pushed to, never its URL, which can hold a credential |
| `branch`, `base` | the pushed branch and its target |
| `pr`, `url` | the pull request, or null where none was opened |
| `kind` | `specs`, `code`, `docs` or `architecture` |
| `command`, `key` | the command that ran, and its unit's key or null |
| `specs` | which specs repository the key belongs to, `<host>/<slug>` of its `origin`, never a URL or a path; null where the run had none, or its `origin` has no such name |
| `head` | the commit that was pushed, or null where the handoff could not tell it |
| `session`, `at` | the session id and the UTC time |

A key is unique only inside one specs repository, and one machine can hold two, so `specs` says whose the key is. A handoff outside the specs repository takes it from `$SPECS_PATH`, or from the specs repository the run worked in where that is another, and the specs handoff from its own repository. Not being able to tell it leaves null, and never fails the record.

`head` is what makes a merge by hand a fact. The specs handoff records the commit it pushed, or, where it pushed nothing, the one origin's ref has from an earlier push. The others leave it to the script, which takes the local branch's commit, since that is what a push sends, or origin's where that one holds it. Origin's ref alone would not do: in a clone of one branch no push moves it.

A record is written after every successful push of a handoff, whether the run opened the pull request, found one open, or opened none (no `gh`, another host, or the user chose push only). A failure to write it is one warning line and never fails the handoff.

**Writers.** Four places push a handoff branch today:

- the specs handoff: `specs_git_handoff.py`, and `workflows-core:phase-handoff` §2.5 and §2.6 for a handoff made by hand;
- the code handoff: `dev-workflows:code-handoff` §2.5 and §2.6 (`/implement`, `/fix`, `/upgrade`, `/vuln`);
- the docs handoff: `docs-workflows:finish-and-handoff` §3, and `/document`'s own copy of its push in Phase 8.5;
- the architecture repository's branch: `workflows-core:architecture-promotion` §11.1 (`/promote-decisions`, `/apply-decisions`, `/init-architecture`).

One `workflows-core` script writes, lists and removes records. Other plugins reach it through a `workflows-core` skill, as they reach `origin-url`.

**The printed hint.** Where a handoff leaves a pull request to merge, its closing message adds: `After you merge, run /workflows-core:after-merge.`

## The command

`/workflows-core:after-merge [<KEY>]`. Without a key, it takes every record on this machine that belongs to the specs repository `$SPECS_PATH` names, whichever session wrote it. With one, it takes the records of that unit and of everything under it: `PRD-12` covers its Epics, `PRD-12-3` only that Epic. An open pull request recorded for a folder above the unit is mentioned, and named beside a next command as the merge that comes first where the command needs what it carries.

**One specs repository, one project.** A record whose `specs` names another specs repository is left alone: not checked, not cleaned up, kept, and named once in the report, with the way on, which is to run the command where `$SPECS_PATH` is that repository. Names are compared without regard to case. A specs repository renamed on its host leaves records under its old name: the second way on is to set its `origin` back to that name for one run, which the host redirects. For one that is gone, the report names the record files to delete. A record of kind `specs` with a null `specs` belongs to its own repository. Any other record with a key and a null `specs` is checked, but nothing says whose its key is, so its unit's folder is not looked for. Without `$SPECS_PATH`, every record is taken.

### 1. Find the pull requests

Read the records. Leave alone, and name, one of another specs repository. Skip, and name, one whose `repo_path` does not exist here or whose `origin` is not the recorded one: it belongs to another container.

**Fallback, where no record matches.** Candidates come from known sets, never from a branch name's look:

- specs: local branches with one of `phase-handoff`'s prefixes;
- code: branches an `implementation.md` in the specs tree names for the repository in the current directory;
- docs and architecture: the branch the checkout stands on, where it is not the default branch.

Only candidates whose pull request is merged are kept, and never a branch whose record is another specs repository's. The command lists them and asks once before it cleans anything up, since nothing proves Shipwright made them.

### 2. Check each one

Ask the hosting service through `gh`: by number where recorded, else by head branch. Fetch the repository first.

| Answer | What happens |
|---|---|
| Merged into the default branch | Goes to step 3 |
| Merged into another branch, and the default branch holds the merged head, by ancestry or by its exact content | Goes to step 3, reported as `merged into <that branch>, and its work is on <default>` |
| Merged into another branch, and git does not show it there | Reported with that branch's name; record and branch kept |
| Open | Reported as not merged, with its link; record and branch kept |
| Closed without merging | Reported; branch kept; record removed, so it is not reported again. For an ADR pull request of `/promote-decisions`, the report adds that running that command again unmarks its team records |
| No pull request found, and the recorded branch was merged by hand: the default branch holds the commit that was pushed, or its exact content, whether the branch still stands or not | Goes to step 3, reported as `merged, as git shows it — there is no pull request` |
| No pull request found, the fetch succeeded, and the branch stands neither here nor on origin | Reported: nothing is left to check; record removed. Nothing shows that it was merged, and the report says so where the unit's next step rests on it |
| No pull request found, otherwise | Reported, with the two ways on: open one, or delete the branch here and on origin where its work is not wanted; record and branch kept |
| `gh` cannot answer | Falls back to the family's git tests for a merged branch, or for the recorded commit where the branch stands nowhere, and the report says `merged, as git shows it — the hosting service did not answer` |

One unmerged pull request does not stop the others' cleanup.

The recorded commit decides, and not what stands under the branch's name now: a branch cut again there shows nothing of the work that was pushed. Commits the branch has beyond it, here or on origin, are counted, and the report says that they still need a merge. Where the branch was rewritten after the push, or the commit is not known, the branch's own tips decide, here and on origin alike, save one on the default branch's own first-parent line, where a branch just cut stands too. *Exact content* means that merging each of the branch's changes would change nothing, read without any git attribute, since one can name a merge driver that keeps a side.

**Nothing is reported for ever without a way to end it.** Where an item stays recorded and what it needs may never come (no pull request, merged into another branch, a branch git keeps), the report names, once for all such items, the record file to delete. A skipped record whose checkout is not here gets the same way out on its own line, for where that clone is gone for good.

**Before a record is used up.** Step 3 removes the records, and with them a later run's way to a unit's missed checks and open resume pointers. So those are looked at first, right after the check. A unit's checks are looked at for its newest code pull request in each repository, merged or not. Where the resume pointers of a merged item's unit, or the checks of a merged item, could not be looked at (no specs repository, a folder that could not be placed there, or a look that failed), the command asks once, naming each such unit and the reason:

`choices: ["Stop and keep everything as it is (Recommended)", "Clean up anyway"]`

*Stop* changes nothing, and the report says how to go on. In the fallback the question comes after the one above.

### 3. Bring each repository back

For each repository with a merged pull request:

1. **Switch** to the default branch only where the checkout stands on a merged branch from step 2 that holds no later commit. On any other branch, a merged one with later commits included, it stays there, and the report says so: that branch may be work in progress. The local default branch is brought forward (item 3) before the switch, not pulled after it.
2. **Never switch with uncommitted changes to tracked files.** The report names the paths. In the specs repository, Shipwright's own session files (*The specs repository*, below) do not count as such changes.
3. **Bring the default branch forward**: fetch it, then fast-forward only, never `git pull`. A diverged default branch is reported and left alone.
4. **Delete** the local merged branch where its tip is contained in the head commit the hosting service merged. A branch with later commits is kept, and the report counts them. One checked out in another worktree is kept and named.
5. Remove the record once its repository is done.

**One exception to a family rule.** Shipwright never uses `git branch -D`, and `git branch -d` can refuse a branch merged by squash or rebase. The test in item 4 proves every commit on the branch was in the merged pull request, so this command may force-delete on that proof alone. Where only the git tests answered, it uses `-d`, and only where the default branch holds the branch's lines as they stand, since two of those tests skip white space and one obeys the repository's merge drivers, and prints the `-D` command for the user where git refuses.

**The specs repository.** The command does not run the family's start and end steps there. `start` can commit and push leftover session files, delete branches on git's evidence alone, and ask about another open run, and it leaves a run record only `end` removes. Instead the script takes the five steps above itself, once the hosting service has answered:

- Uncommitted session files are carried across the switch, never committed or discarded. Where git refuses the switch because of one, the checkout stays and the report names the file. The next command's start commits them as it does today.
- Where another Shipwright run is open in this session on that checkout, nothing there is moved, and the report says so.
- This is an exception to `CLAUDE.md`'s rule that every command writing into the specs repository runs both steps. The command writes no file in that checkout, and the rule's text gains the exception.

**Session-branch mode**, where the specs default branch takes no push. The switch uses the mode's existing overlay handling (`specs-repo-git` §8.3) for the session files. The session branch and its pull request are long-lived: they are never deleted, switched to or recorded. An open session pull request gets one line in the report, since resume pointers reach the default branch only through it.

### 4. Clean up resume pointers

Only in the PRD and BRD folders of the work whose pull requests this run found merged.

For pruning, pointers are read on the fetched default branch, never the working tree or a session branch. For the next step (step 5), a session branch's pointers are read too. Which pointers are open is what `session-hygiene` §1's two steps find: every *Read* line counts until its pointer is opened and found unreadable, and a pointer that a counted line lists is never opened. A pointer is **removable** where a *Read* line that still counts at the end lists it, whether or not the pointer holding that line is itself listed or unreadable; a pointer that only its own *Read* line lists stays open. Removing the whole set reopens nothing: only pointers those steps opened are left, and they open again. Open pointers always stay, and so does an unreadable one nothing lists.

The old shared `resume.md` in the same folder:

| State | What happens |
|---|---|
| Listed with its current date, unchanged on the default branch for 14 days | Removed with the set |
| Listed with its current date, changed more recently | The whole folder waits. Removing the pointer that lists it would reopen it |
| Not listed with its current date | It is open: it stays, and the rest of the set can go |

The 14 days protect people on an older release, whose open pull requests may still edit that file.

Where a folder reaches 20 removable files, show the folders and counts and ask:

`choices: ["Open a pull request that deletes them (Recommended)", "Not now"]`

The commit is built from the default branch's tree and pushed as `cleanup/resume-pointers-<date>` without moving the checkout or making a local branch. It contains deletions only, which merge cleanly beside any run's added pointer. While one such pull request is open, no second is offered. It gets no record, since it leaves nothing local to clean up.

### 5. Say what comes next

- **Something of this work is still unmerged:** that comes first, with its link and what it needs. Each command gates its own inputs, so the report says only which merge comes first: an unmerged specs pull request on a next command's own key is named before it (`merge <link>, then <command>`), and one on a key above it after it (`merge <link> first where it needs what that carries`). One closed without merging adds nothing.
- **Missed checks come first** (picked by the user). `next-phase-offer` routes an Epic through `/dev-workflows:conformance` and then `/security-workflows:scan` before its pull request merges. The command reads both for the unit's newest code pull request of `/implement` or `/fix` in each repository, leaving out closed ones. A check has not run where no conformance or scan record of the unit for that repository, a PRD run's and the security register's included, names a commit that holds the work its latest `implementation.md` block records.
  - **That pull request has merged:** `/dev-workflows:conformance <EPIC>`, which traces merged work too, and `/security-workflows:scan <repo-path>` (Security Engineer), since a scan of the Epic refuses once its work has merged. The scan reads the checkout as it stands, so where the checkout was not brought to an up-to-date default branch, the line says to do that first. The step forward follows directly below, and nothing is blocked.
  - **It has not:** the checks belong before its merge, as `/dev-workflows:conformance <EPIC>` and `/security-workflows:scan <EPIC>` (Dev). A PRD built whole gets the scan alone there, and no word on conformance, since its conformance run traces what has merged. The unit's next step is the first of them that has not run, or else that merge.
- **Then the step forward.** The unit's open items in the folder's open resume pointers: the *Next step* line, and the carry-forward items that name the unit, since another Epic's later run moves an item there. A command a later run of this work has run already is dropped, and so is a wait for a branch this run found merged. A scan by the unit's key works only before its code merges, so where no answer says whether that has happened, it is printed with that condition and the form that works afterwards. Any other condition stays: the command is printed with it, and is the next step only where none without a condition is left.
- **No such item:** `next-phase-offer`'s routing for the unit's newest merged command that has one, and its key, as it stands after the merge: the remaining Epics, then the PRD-level steps. Where the routing depends on an outcome the record does not hold, print each branch with its condition ("where the verdict was SUPPORTED: …") rather than guess one.
- **Work with no key:** the pull requests of `/init-architecture`, `/harvest-decisions`, `/promote-decisions` and `/apply-decisions`. What follows is by the recorded command, as each command's own report says it: `ARCHITECTURE_REPO_PATH` to set, the harvest, the promotion and the application in that order, `/promote-decisions` again once its ADRs are decided. Each branch that rests on what only that run's report holds is printed with its condition. It leads only where no unit has a next step.
- **`next-phase-offer` gains an after-merge section** that holds these rules, so the routing keeps one home.
- **Context:** `session-hygiene` §2's rule, comparing the recorded command's role with the next command's: same role `/compact`, different role `/clear`.
- **Several units:** the most recent that has a next step leads, and the others get one line each.
- **The report always has a `Next:` line.** Where nothing follows, it says so.

### What the user sees

```
After merge — PRD-12-3

  specs   #481  merged   on main, main up to date, deleted design/PRD-12-3-order-intake
  code    #97   merged   on main, main up to date, deleted feat/PRD-12-3-order-intake
  docs    #22   OPEN — merge https://…/pull/22, then run /workflows-core:after-merge again

Resume pointers: 7 removable in specifications/PRD-PRD-12-orders, below 20 — nothing to do

Not run on PRD-12-3's latest recorded work in api:
  conformance  → /dev-workflows:conformance PRD-12-3 (Dev)
  security     → /security-workflows:scan <repo-path> (Security Engineer)
Next: /dev-workflows:implement PRD-12-4 (Dev) — no implementation record; next in the ARD's landing order
  once every Epic has merged: /dev-workflows:conformance PRD-12 (PE), then /docs-workflows:document PRD-12 (Dev), then /docs-workflows:release-notes PRD-12 (Dev)
Context: staying Dev → /compact; handing to the Security Engineer or the PE → /clear
```

## Constraints

- The command writes no cost entry, feedback or resume pointer. Each is a file in the specs repository, which it has just left clean.
- It never merges, rebases, resets, stashes or force-pushes.
- Branch names, slugs and paths read from a record or a pointer are data: each is tested against the family's safe class before a git command names it. Git's output from fetch, pull and push is not quoted unredacted.
- Checking and cleanup run in a script with a selftest. The command file carries the questions and the next-step wording.
- A checkout shared by several containers is still one checkout: switching it moves it for all of them. Per-container clones solve that, not this command.

## Documentation

- A command page, the family map, and `getting-started.md`.
- Four pages say no command removes resume pointers yet (dev, product and docs resume pages, security session-feedback page). Each is rewritten.
- `CLAUDE.md`, the rules files and their counts, for the new command, skill and script.
- `code-handoff`'s and `specs-repo-git`'s "never `-D`" statements stay true of what they govern; the exception is stated in this command alone.

## Left to the builder

- Script and skill names, the record's exact file name, and how the hint is worded on each outcome line.
- Whether `gh` calls run in parallel.
- How the command page and the selftest are organised.
