# `/workflows-core:after-merge` — what happens once the pull requests are merged

Status: approved by the user, 2026-12-22.

The text was brought up to date with what was built on 2026-12-23. Three changes to the approved design, each told to the user:

- a run takes the records of one specs repository, the one `$SPECS_PATH` names, not every record on the machine;
- a next command that waits for a merge is printed with that merge first, where the approved text did not offer it;
- the run asks before it uses up work whose missed checks or resume pointers it could not look at.

A final review and a first trial on a copy of a real project changed it again on the same day: the script writes the report; the next step is the unit's own resume pointer's, and no other item of one is copied; nothing is made up where nothing merged; no ref is dropped but one the run is done with. GitLab merge requests reached the family while this was built: *On GitLab*, below, is what the command does there.

## Intent

A Shipwright handoff opens one or more pull requests. The user merges them and tells Claude "merged". No Shipwright rule covers that message, so Claude guesses what to do. This command replaces the guess with fixed steps: check that the pull requests really merged, bring each repository back to its default branch, delete the merged branches, and say what comes next.

## Goals

1. Check, on the hosting service, that every pull request Shipwright opened for this work is merged. The user's word is not evidence.
2. In each repository involved (specs, code, docs, architecture): bring the default branch up to date, switch to it, delete the merged branches.
3. Suggest the context step (`/compact` or `/clear`) and the next command, phase and role.
4. Where a folder holds 20 or more removable resume pointers, offer one pull request that deletes them.

## Non-goals

- Merging or approving a pull request, or resolving conflicts.
- Reacting to the word "merged". The command is typed-only, as the family's commands are, so a session using another framework never triggers it.
- Worktree cleanup and `--worktree` mode (postponed), and per-container clones (a separate design in the container repository).
- Deleting branches on the hosting service. The command deletes local branches only.

## What would make it a failure

- It deletes a commit that is neither in a merged pull request nor on origin's default branch, where the hosting service named the merge, or whose work that branch does not hold, where git alone shows it.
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
| `branch` | the pushed branch |
| `pr`, `url` | the pull request, or null where none was opened or the handoff could not tell |
| `kind` | `specs`, `code`, `docs` or `architecture` |
| `command`, `key` | the command that ran, `/<plugin>:<name>`, and its unit's key, in the key grammar, or null |
| `specs` | which specs repository the key belongs to, `<host>/<slug>` of its `origin`, never a URL, or the repository's own path where it has no hosted `origin`; null where the run had none |
| `head` | the commit that was pushed, or null where the handoff could not tell it |
| `at` | the UTC time |

A key is unique only inside one specs repository, and one machine can hold two, so `specs` says whose the key is. A handoff outside the specs repository takes it from `$SPECS_PATH`, or from the specs repository the run worked in where that is another, and the specs handoff from its own repository. Not being able to tell it leaves null, and never fails the record.

`head` is what makes a merge by hand a fact. The specs handoff that runs in `specs_git_handoff.py` records the commit it pushed, or, where it pushed nothing, the one origin's ref has from an earlier push. Every other handoff, a specs handoff made by hand among them, leaves it to the script, which takes the local branch's commit, since that is what a push sends, or origin's where that one holds it. Origin's ref alone would not do: in a clone of one branch no push moves it.

A record is written after every successful push of a handoff, whether the run opened the pull request, found one open, or opened none (no `gh`, another host, or the user chose push only). The specs handoff writes one, too, where it reused a branch that needed no push and whose pull request is still to merge or to open, or could not be looked up. A number an earlier record held is carried over only where both records name the same commit. A failure to write it is one warning line and never fails the handoff.

**Writers.** Four places push a handoff branch today:

- the specs handoff: `specs_git_handoff.py`, and `workflows-core:phase-handoff` §2.5 and §2.6 for a handoff made by hand;
- the code handoff: `dev-workflows:code-handoff` §2.5 and §2.6 (`/implement`, `/fix`, `/upgrade`, `/vuln`);
- the docs handoff: `docs-workflows:finish-and-handoff` §3, and `/document`'s own copy of its push in Phase 8.5;
- the architecture repository's branch: `workflows-core:architecture-promotion` §11.1 (`/promote-decisions`, `/apply-decisions`, `/init-architecture`).

A field that nothing reads is no field: the pull request's target, the session and `gh`'s name for the repository were dropped before the format shipped. One `workflows-core` module, `opened_prs.py`, writes, lists and removes records, for the specs handoff's script and for `after-merge.py`. Other plugins reach it through a `workflows-core` skill, `opened-pr`, as they reach `origin-url`.

**The printed hint.** Where a handoff leaves a pull request to merge, its closing message adds: `After you merge, run /workflows-core:after-merge.`

## The command

`/workflows-core:after-merge [<KEY>]`. Without a key, it takes every record on this machine, whichever session wrote it, save those of another specs repository than the one `$SPECS_PATH` names. With one, it takes the records of that unit and of everything under it: `PRD-12` covers its Epics, `PRD-12-3` only that Epic. An open pull request recorded for a folder above the unit is mentioned, and named beside a next command as the merge that comes first where the command needs what it carries.

**One specs repository, one project.** A record whose `specs` names another specs repository is left alone: not checked, not cleaned up, kept, and counted in one line of the report, with the way on, which is to run the command where `$SPECS_PATH` is that repository. Names are compared without regard to case. A specs repository renamed on its host leaves records under its old name: the page gives the second way on, which is to set its `origin` back to that name for one run, which the host redirects, and the third, for one that is gone, which is to delete its record files. A record of kind `specs` with a null `specs` belongs to its own repository. Any other record with a key and a null `specs` is checked, but nothing says whose its key is, so its unit's folder is not looked for. Without `$SPECS_PATH`, every record is taken.

### 1. Find the pull requests

Read the records. Leave alone, and name, one of another specs repository. Skip, and name, one whose `repo_path` does not exist here or whose `origin` is not the recorded one: most often it belongs to another container. Skip, and name, a record that cannot be read, and one whose repository's default branch cannot be told. In the specs repository a branch with the name of a handoff's is never the default one, whether origin or the clone's `origin/HEAD` names it: a host makes the first branch pushed into an empty repository that, and what merges into it has not landed. `specs-git.py` judges the name, and `main` or `master` on origin stands in for it, as in `resolve_default`, so that every command works from one branch. The clean-up skips and names a repository that git can no longer read, whose configuration may be a file of one it has just moved, and does the others.

**Fallback, where no recorded pull request can be checked.** Candidates come from known sets, never from a branch name's look:

- specs: local branches with one of `phase-handoff`'s prefixes;
- code: branches an `implementation.md` in the specs tree, on its default branch or in the checkout, names for the repository in the current directory;
- docs and architecture: the branch checked out in `$DOCS_PATH`, in the current directory's repository where it holds a docs profile, and in `$ARCHITECTURE_REPO_PATH`, where it is not the default branch.

Only candidates that have merged are kept, by the hosting service's word or by git's, and never a branch whose record is another specs repository's. Where git alone answers, a branch whose tip is on the default branch is passed over, since one with no commit of its own stands so too. The command lists them in the order they merged, with their pull requests' numbers, and asks once before it cleans anything up, since nothing proves Shipwright made them.

### 2. Check each one

Ask the hosting service through `gh`: by number where recorded, else by head branch. A recorded number that was closed is asked about again by the branch's name, since another pull request can have replaced it. Fetch the repository first: the default branch and the recorded branches, in the specs repository also the plugin's own and the session branch, and nothing else, without pruning, since a tracking ref can be the last name of a teammate's commit. Whether a branch still stands on origin is asked of origin. A branch's name can have had a pull request before. One whose head holds the recorded commit is this push's. Of the others, one is passed over where the recorded commit was cut from its merge, or where it had closed when the record was written, give or take five minutes for two clocks.

| Answer | What happens |
|---|---|
| Merged into the default branch | Goes to step 3 |
| Merged into another branch, and the default branch holds the merged head, by ancestry or by its exact content | Goes to step 3, reported as `merged into <that branch>, and its work is on <default>` |
| Merged into another branch, and git does not show it there | Reported with that branch's name; record and branch kept |
| Open | Reported as not merged, with its link; record and branch kept |
| Closed without merging | Asked about once more by the branch's name; where that has no answer, the report says that a replacement could not be told, and the record stays. Reported, with what to do by hand should it be reopened and merged later; branch kept; record removed, so it is not reported again. For an ADR pull request of `/promote-decisions`, the report adds that running that command again, once its `kb/` pull request has merged, unmarks its team records |
| No pull request found, and the recorded branch was merged by hand: the default branch holds the commit that was pushed, or its exact content, whether the branch still stands or not | Goes to step 3, reported as `merged, as git shows it: there is no pull request` |
| No pull request found, the fetch succeeded, and the branch stands neither here nor on origin | Reported: nothing is left to check; record removed. Nothing shows that it was merged, and the report says so where the unit's next step rests on it |
| No pull request found, the fetch succeeded, and the branch holds no commit the default branch lacks | Reported as that: git cannot tell whether what was pushed was merged or given up. The way on is to delete the branch here and on origin, which loses no commit; record and branch kept |
| No pull request found, otherwise | Reported, with the two ways on: open one, or delete the branch here and on origin where its work is not wanted; record and branch kept |
| `gh` cannot answer | Falls back to the family's git tests for a merged branch, or for the recorded commit where the branch stands nowhere, and the report says `merged, as git shows it`, and once that the hosting service did not answer. Where they show no merge, it says `git does not show it merged`; record and branch kept |

One unmerged pull request does not stop the others' cleanup.

**On GitLab** the push opens the merge request. `forge.py` says which origin is one, by what its server says, once for each repository, and `gh` is not called for it; where a ref alone says so, over https, `gh` is asked first. Since `workflows-core` 1.180.0 GitLab is asked there through `glab`, its own client, and what it says of a merge request counts as what `gh` says of a pull request, by the same rules: open, a draft, closed or merged, the commit that merged and when. That commit is fetched by its own name, since the server drops its ref 14 days after the merge and keeps the commit (tried on a public project on 2026-12-26, ten weeks after a squash whose branch was deleted). One rule is GitLab's alone: where it says that the request merged, a branch that git's own evidence would let go goes too, because the *Rebase* button of a project that merges by fast-forward gives the request new commits. The rest of this section is what happens where `glab` gives no answer, as before that release. The tests of a branch with no pull request decide, on the recorded commit, the branch's tips, and the request's own last commit, which the server keeps at `refs/merge-requests/<n>/head` once the branch is gone, for 14 days after the merge (read off a real one with about 5,000 requests on 2026-12-23: it stood on the very commit the request ended on, for squash and other merges alike). After that the pushed commit is all there is, and a request changed in review and then squashed can read as not shown. So a merge commit, a squash, a rebase and a fast-forward each read `merged, as git shows it`, with the source branch deleted or not. Where neither commit's name nor exact content is on the default branch, nor that of the branch as it stands, the family's own tests by patch id are made of the two, as for any service that is silent (its last test, a merge of the two, obeys the repository's merge drivers and is left out), since a later merge that touches the same lines, or a revert, hides a squash for good. They show that the change is in the default branch's history, not that its lines still stand there: such a branch reads merged and always stays, with no command offered. Whether a request is open or closed git cannot tell, and the report never says either: it says that git does not show the work on the default branch, gives the link, and says what to do in each case: merge it, or delete the branch where the request merged with all the user's commits, since a review can drop one, or was closed and they are no longer needed. Its record stays, with the way out below, until the branch stands neither here nor on origin: then nothing is left to do, and it is named once. Deleting follows the rule for git's evidence alone.

The recorded commit decides, and not what stands under the branch's name now: a branch cut again there shows nothing of the work that was pushed. Commits the branch has beyond it, here or on origin, that the default branch holds neither by name nor by content are counted, and the report says that they still need a merge. Where the branch was rewritten after the push, or the commit is not known, the branch's own tips decide, here and on origin alike, save one on the default branch's own first-parent line, where a branch just cut stands too. *Exact content* means that merging each of the branch's changes would change nothing, read without any git attribute, since one can name a merge driver that keeps a side.

**Nothing is reported for ever without a way to end it.** Where an item stays recorded and what it needs may never come (no pull request, merged into another branch, a branch git keeps), the report names, once for all such items, the record file to delete. A skipped record whose checkout is not here gets the same way out on its own line, for where that clone is gone for good.

**Before a record is used up.** Step 3 removes the records, and with them a later run's way to a unit's missed checks and open resume pointers. So the check looks at those in the same call. A unit's checks are looked at for its newest code pull request in each repository, merged or not. Where the resume pointers of a merged item's unit, or the checks of a merged item, could not be looked at (no specs repository, a record that does not say whose its key is, a folder that could not be placed there, or a look that failed), the command asks once, naming each such unit and the reason:

`choices: ["Stop and keep everything as it is (Recommended)", "Clean up anyway"]`

*Stop* changes nothing, and the report says how to go on. In the fallback the question comes after the one above. Where no later run could tell either, since the record does not say whose its key is, the question says so and recommends going on.

### 3. Bring each repository back

For each repository with a merged pull request:

1. **Switch** to the default branch only where the checkout stands on a merged branch from step 2 that item 4 lets go. On any other branch, a merged one that item 4 keeps included, it stays there, and the report says so: that branch may be work in progress. The local default branch is then left as it is. Otherwise the local default branch is brought forward (item 3) before the switch, not pulled after it.
2. **Never switch with uncommitted changes to tracked files.** The report names the paths. A submodule's own changes count as the repository's settings show them, since nothing here touches a submodule: each git call that writes files of the checkout runs with `submodule.recurse` off. With it on, git writes over an uncommitted edit there that the new commit does not touch, and moves the submodule off a commit nothing else names. What that leaves behind is said for a user who has the setting on: each submodule for which the default branch names another commit, and that what stands there alone has to be saved before it is moved. No command is given for that: `git submodule update` writes over what git ignores there and leaves a commit that no branch has. Turning that setting off is not enough where the default branch has anything else at a submodule's path, above it or below it: git looks into no submodule, so there it removes a folder that is a file or a link now, new, changed and ignored files with it, with default settings and without a word, on a switch and on a fast-forward alike. So the rule is about the submodule and not about one path more: where its folder holds anything, checked out or not, the checkout moves only to a commit that has a submodule there, or nothing there, above it or below it. That stops some states git would leave whole, such as another file of the default branch's beside the submodule's; the user takes the submodule away first, and the way on is the same. A tracked folder that is a repository of its own goes the same way for a file or a link at its path or above it, its history with it; the default branch's files below it are the ordinary case. No status names any of these. So before the checkout moves, on the default branch too, the run asks the commit it is about to stand on, which a treeless clone has origin give it first, and stops where a folder could go. Where the user is to leave a branch that stays, the same look is made first, and the report says what to save. (Git refuses by itself where a folder holds a plain new or ignored file, or is a repository that it does not track.) A read runs no filter, so for a file that git-lfs, say, covers and that was written since git last looked at it nothing tells whether it changed: it counts as a change, and the report names the `git status` that tells. So does one whose time is not older than git's index: the disk's clock goes in ticks, of some milliseconds on Linux, and a file written again within one keeps its time. In the specs repository, Shipwright's own session files (*The specs repository*, below) do not count as such changes.
3. **Bring the default branch forward**: fetch it, then fast-forward only, never `git pull`. A diverged default branch is left alone, and the report counts its own commits and names the two ways on, in words. A move that git breaks off half way, as where a required filter fails, leaves files changed, missing or new. `session-branch.py`'s `git` puts back what git alone can have left so: of a switch since `workflows-core` 1.135.0, of a fast-forward since 1.141.0. It writes or removes a path only while what stands there, and on the way to it, is what it looked at and took for git's; any other it leaves and names. The report names those that are left, five of each kind at the most and with the `git status` that lists the rest, and says in words what has to be done: also for the default branch's new files, one in a folder's place among them, for a folder that stands in a file's place, and for what git staged alone, a submodule's entry or a file that a sparse checkout leaves out. What `session-branch.py` leaves and names in its result's `left`, since somebody may have written or staged it meanwhile, is told in a line of its own, each path once beside the others. Where something stands now in the place of a folder, the line says to move it out of there before the files of that folder are brought back, since that would remove it. Whatever no `git status` shows it names in full. What git left is told by content: of the paths the two commits hold otherwise, looked at before the move, those that are gone since or hold the other commit's version, as git writes it out: its line ends, an `$Id$` and whether it can be run included. No time is read. Never one the user had changed, nor what stood there before; where git refused before it wrote anything, nothing is said; and of a file that a filter covers, of which no read tells whose it is, that is said instead. Of what git printed it quotes git's own words alone, without a command they name: a filter's, a hook's or a helper's command line can hold a password.
4. **Delete** the local merged branch where each of its commits is in the head commit the hosting service merged, or on origin's default branch as this run fetched it. A delete that rests on that branch waits for one more fetch of it by the clean-up itself, once for each repository: where that fails, or shows it rewritten, the branch and its record stay. The local default branch counts for nothing, since it can hold work nobody pushed. A branch with any other commit is kept, and the report counts them. One that holds nothing but what was pushed, while the pull request got other commits before it merged, has no later work, but it can hold a commit that was dropped in review and stands nowhere else. Git cannot tell that from one that was amended. So where the default branch lacks any of its commits as they were pushed, the report counts them. Where the default branch holds the content of the later commits, as after a squash, or where these cancel out, as an idea and its revert do, the branch is kept all the same, and the report asks for no pull request. In each of these cases it says where no other branch or tag holds the commits, and gives the `git log -p --cc` that shows them, a merge commit's own changes among them. The user reads them and deletes the branch, or not. Where the default branch could not be fetched, the merged head counts alone, and a branch with more on it is kept, its record too. A branch checked out in another worktree is kept and named. In a partial clone git can lack files that it takes to tell whether the default branch holds a branch's work: then the branch and its record stay, nothing is said of its commits, and the report has the command that fetches them. With a branch that goes, or is gone, goes its tracking ref, where origin has no such branch and the ref's commit is held by the same two.
5. **Remove the record** of a merged branch that was deleted, is not here, or is kept for commits neither of the two holds. One of which neither the branch nor the recorded commit is here stays: the record can be of another container's clone at the same path. One whose commits the user is to read first keeps it while it is checked out, since the next run has to find the branch again. Where something stopped the move in that repository (item 2, an operation in progress, an open run, git's refusal), nothing there is deleted, and every record of a merged branch stays. The report gives each such reason its own way on. Where the default branch is checked out in another worktree, no later run can switch either. The report says that the branch has to leave this worktree, and what goes with it where the user removes it: the files git ignores there, what no `git status` shows, submodules' repositories among it, and what was committed there on no branch. Each record that names this worktree, an open request's too, goes on to another one that is here, so that the next run starts there and deletes the branch itself. A worktree that git lists is taken to be there only where the `.git` at its path and git's own entry for it lead to one another. One that was deleted or moved by hand is said not to be here, with git's command for each. What stands at such a path otherwise is told by where its `.git` leads, and the run does not go into it. Where it leads to a place that is not there, while the entry of that name here leads to it, the repository itself was moved: the report says so, and `git worktree repair`, without a path, puts all of its worktrees right. Where it leads to an entry of another repository that leads back, most often of the one that this was copied from, the report says that and asks for nothing. Anything else, a new clone or another worktree, it asks to have moved first. Beside either of the last two no `git worktree repair` is named, since that writes this repository's entry into each `.git` at a path it lists. One that cannot be read counts as here.

**One exception to a family rule.** Shipwright never uses `git branch -D`, and `git branch -d` can refuse a branch merged by squash or rebase. The test in item 4 proves that every commit on the branch is in the merged pull request, which the hosting service keeps, or on origin's default branch, so this command may force-delete on that proof alone. Content is never enough for it. Where only the git tests answered, it uses `-d`, after the same fetch, and only where the default branch holds the branch's lines as they stand, since two of those tests skip white space and one obeys the repository's merge drivers. Where origin's default branch holds each commit of the branch by name, it needs no other proof, so there it forces too. Where git refuses otherwise, the report gives the commits to read, and the delete is the user's.

**The specs repository.** The command does not run the family's start and end steps there. The first acts before the hosting service is asked and marks the checkout as held by an open run, and both commit and push session files. Instead the script takes the five steps above itself, once the pull requests have been checked:

- Uncommitted session files are carried across the switch, never discarded, and never committed outside session-branch mode. Where git refuses the switch because of one, the checkout stays and the report names the file. The next command's start commits them as it does today.
- Where another Shipwright run is open in this session on that checkout, nothing there is moved, and the report says so.
- This is an exception to `CLAUDE.md`'s rule that every command writing into the specs repository runs both steps. The command writes no file of its own in that checkout, and the rule's text holds the exception.

**Session-branch mode**, where the specs default branch takes no push. The moves of the checkout use the mode's existing overlay handling (`specs-repo-git` §8.3) for the session files: those the session branch lacks are committed to it first, on this machine alone, with no push. The session branch and its pull request are long-lived: they are never deleted, switched to or recorded. An open session pull request gets one line in the report, since resume pointers reach the default branch only through it.

### 4. Clean up resume pointers

Only in the PRD and BRD folders of the work whose pull requests this run found merged.

For pruning, pointers are read on origin's default branch, fetched again before anything is pushed, never the working tree or a session branch. For the next step (step 5), a session branch's pointers are read too. Which pointers are open is what `session-hygiene` §1's two steps find: every *Read* line counts until its pointer is opened and found unreadable, and a pointer that a counted line lists is never opened. A pointer is **removable** where a *Read* line that still counts at the end lists it, whether or not the pointer holding that line is itself listed or unreadable; a pointer that only its own *Read* line lists stays open. Removing the whole set reopens nothing: only pointers those steps opened are left, and they open again. Open pointers always stay, and so does an unreadable one nothing lists.

The old shared `resume.md` in the same folder:

| State | What happens |
|---|---|
| Listed with its current date, unchanged on the default branch for 14 days | Removed with the set |
| Listed with its current date, changed more recently | The whole folder waits. Removing the pointer that lists it would reopen it |
| Not listed with its current date | It is open: it stays, and the rest of the set can go |

The 14 days protect people on an older release, whose open pull requests may still edit that file.

Where a folder reaches 20 removable files, show the folders and counts and ask:

`choices: ["Open a pull request that deletes them (Recommended)", "Not now"]`

The commit is built from the default branch's tree and pushed as `cleanup/resume-pointers-<date>`, with `-2`, `-3` and on after it where that name is taken, without moving the checkout or making a local branch. It contains deletions only, which merge cleanly beside any run's added pointer. While one such pull request is open, no second is offered, and none where the hosting service does not say whether one is. It gets no record, since it leaves nothing local to clean up. On GitLab the push that brings it asks for the merge request, as every push of the family does there; and where `glab` does not say whether an earlier one is open, git cannot tell either, so that a cleanup branch that stands on origin with work the default branch lacks stops a second.

### 5. Say what comes next

- **Something of this work is still unmerged:** its own line in the report has its link, and one line says when to run the command again. Each command gates its own inputs, so the report says only which merge comes first: an unmerged specs pull request on a next command's own key is named before it (`merge #51, then <command>`), and one on a key above it after it (`merge #50 first where it needs what that carries`). One that was closed adds no merge. A branch with nothing left to merge is no merge that comes first.
- **Nothing newly merged:** no next step is made up. A unit whose code has still to merge gets what comes before that merge, as under *Missed checks*. Where no unit has such a step, `Next:` says what an unmerged item needs, or that nothing newly merged was found. The open resume pointers of such a unit's folder are named, or, where a key was given, those of its folder.
- **Missed checks** (picked by the user). `next-phase-offer` routes an Epic through `/dev-workflows:conformance` and then `/security-workflows:scan` before its pull request merges. The script reads both for the unit's newest code pull request of `/implement` or `/fix` in each repository, leaving out closed ones. A check has not run where no conformance or scan record of the unit for that repository, a PRD run's and the security register's included, names a commit that holds the work its latest `implementation.md` block records. Where git cannot tell, the report says that instead, and so it does where the scan at such a commit read a part of the repository or that one commit alone, or is unverified. Where the unit has no code pull request here, and its `implementation.md` names a repository, one line says so, that its checks, conformance and the security scan, were not looked at. That is the state after every clean-up of its code, whose record is gone then, so the line sends to that repository's checkout only where a merged branch of the unit still stands there.
  - **That pull request has merged:** `/dev-workflows:conformance <EPIC>`, which traces merged work too, and `/security-workflows:scan <repo-path>` (Security Engineer), since a scan of the Epic refuses once its work has merged. The scan reads the checkout as it stands, so where the checkout was not brought to an up-to-date default branch, the line says to do that first. The step forward follows, and nothing is blocked.
  - **It has not:** the checks belong before its merge, as `/dev-workflows:conformance <EPIC>`, once however many repositories the Epic has, and `/security-workflows:scan <EPIC>` (Dev) from each. A PRD built whole gets the scan alone there, and no word on conformance, since its conformance run traces what has merged. The unit's next step is the first of them that has not run, or else that merge, save where the unit's own newest open pointer opens with other work on its key that has not run since, such as the `/dev-workflows:fix` a conformance run asked for: that comes first, since the code is not ready to merge. So does a check in a mode of its own, `/security-workflows:scan <EPIC> --triage` after a fix that did not hold, which no check that has run answers. Any run in the PRD's folder takes the unit's pointer over and carries such work on as a note, so the notes of every open pointer there are read for it too: one that says since when it waits is the step, and any other stands in place of the bare merge alone, with its condition, since it can speak of a run that is over. A pointer older than the code's last recorded push says nothing of it: a run has pushed since. Nothing else of the unit need have merged for any of this: a user who follows a bare `merge #97` loses the scan of the change for good. Where git cannot tell whether a check has run, the step says so (`where it has not run yet: …`), and where nobody could look, it is what makes the look possible, before the merge. Where nothing on that branch is left to merge, no check is listed, and the step is what the item needs.
- **The open resume pointers** of the folder, the PRD's among them, one line each: whose, its date and its next step. A pointer's carry-forward items lean on each other: copied out one by one they misled the first trial, and counting those that name the unit hid the one that mattered most in the second. So none is copied and all are counted, as notes, since some only say what was decided: `3 notes: read them before you act on it`. A pointer's step stands whole up to 600 characters: cut shorter, the third trial's lost the only command it had.
- **Then the step forward:** the *Next step* line of the unit's own newest open pointer, as it is written there, with the pointer's date, where it opens with a command, as `session-hygiene` §1 has it written. Most such lines end on the merge clause of `next-phase-offer`, `(once the pull request above is merged)`: one that waits for nothing but a pull request is left out where the run knows that this very one has merged, or names it in front, by a list of that table's values which the selftest holds against the table. A pull request of the unit that merged is not enough, since the clause can wait for a later one: the default branch has to have got the pointer in one commit with work, which only the branch that its own run handed off brings, or else the unit's newest record from before the pointer has to be of the same command, and its merge later than the pointer. On GitLab without `glab`'s word, where git has no time of a merge, the default branch as it stood when the pointer was written must lack that work. A clause that waits for a push is dropped by the first of the two alone: its run pushed nothing, so a record of that branch is an earlier run's. What stays then, though the user has met it: a fast-forward there. Any other condition stays, and the source says when it was written: `from the resume pointer of 2026-12-21, written before #481 merged`. Any other line can ask for the very merge this run found, as one did in the third trial. It stands in the pointer's own line, and `Next:` says `what the resume pointer above still leaves to do`, and which pull request it names has merged. `Context:` then goes by the checks alone, since which of its commands comes next is a guess. Where the step is a check of work that has merged, the first check that has not run stands for it, in the form that still works.
- **Where that has run since, or only other pointers are open in the folder**, `Next:` says that the resume pointers above say where the work stands. That it has run is read off the records this run holds and off every pointer of the folder, the superseded ones too: the record goes once its pull request has merged, and the pointer stays. Every command of the family leaves a pointer, so an open one knows more than any routing table: in the second trial the table named a step done long ago, right under the PRD's pointer that named another.
- **Only in a folder with no open pointer at all**: `next-phase-offer`'s routing for the unit's newest merged command, as it stands after the merge. An Epic implemented earlier gets no command: it goes into the condition of the PRD's step. Where the routing depends on an outcome the record does not hold, print each branch with its condition ("where the verdict was SUPPORTED: …") rather than guess one.
- **Work with no key:** the pull requests of `/init-architecture`, `/harvest-decisions`, `/promote-decisions` and `/apply-decisions`, and of the documentation commands that work through a portal or its backlog. What follows is by the recorded command, as each command's own report says it. After a promotion: `/promote-decisions` again, which records what became of its ADRs, then `/apply-decisions`; where this run holds no ADR pull request of that command, `/apply-decisions` first. Each branch that rests on what only that run's report holds is printed with its condition. It leads only where no unit has a next step.
- **`next-phase-offer` has an after-merge section** for what takes judgement, the last two, so the routing keeps one home. The script does the rest, and where it finds every step itself, that section is not read.
- **Context:** `session-hygiene` §2's rule, comparing the recorded command's role with those of the commands after `Next:` and of the checks: same role `/compact`, different role `/clear`.
- **Several units:** the most recent that has a next step leads, and the others get one line each, save one whose step is the lead's.
- **The report always has a `Next:` line.** Where the pipeline is done, it says so, and where the next command cannot be told, that and why.
- **Where nothing could be cleaned up**, each repository of merged work having been stopped, `Next:` is what unblocks the first of them, and the command again. That run says the rest, so this one leaves out the checks, the pointers and what else is waiting. In a linked worktree that is the run after the branch has left it. A run that stops at a question is as short.
- Each line that says to run the command again carries the key the user typed.
- A folder is named by its last component, save in the line that heads its resume pointers, which gives its path in the specs repository: that is where the user goes to read one.

### What the user sees

The script writes the report, each line of it under test, and the command prints it in one fenced block, which keeps its breaks and indents. It is read in ten seconds: a repository is said once, with its pull requests under it; no line states a zero or repeats another. This is its output for an Epic whose design and code have merged:

```
After merge — PRD-12-3

specs  ~/specs — on main, up to date
  #481  merged — deleted design/PRD-12-3-order-intake
code  ~/api — on main, up to date
  #97  merged — deleted feat/PRD-12-3-order-intake
docs  ~/docs
  #22  OPEN — https://github.com/acme/docs/pull/22

Run /workflows-core:after-merge PRD-12-3 again once #22 has merged.

Not run on PRD-12-3's latest recorded work:
  /security-workflows:scan /home/ana/api (Security Engineer)

Open resume pointers in specifications/PRD-PRD-12-orders/dev-workflows:
  resume/20261222T154210Z-3f9c21d0.md — PRD-12 / PRD-12-3 (dev), 2026-12-22: its next step stands below
  resume/20261221T091500Z-77b0e4aa.md — PRD-12 (pm), 2026-12-21: next step: /docs-workflows:release-notes PRD-12 (PM); 1 note: read it before you act on it

Next: /dev-workflows:implement PRD-12-4 (Dev), next in the landing order — from the resume pointer of 2026-12-22
Context: staying Dev → /compact; handing to the Security Engineer → /clear
```

## Constraints

- The command writes no cost entry, feedback or resume pointer. Each is a file in the specs repository, which it has just left clean.
- It merges nothing but origin's default branch into the local one, by a fast-forward. It never rebases, resets, stashes or force-pushes.
- What a record, a pointer or `gh` holds is data. A branch name is tested against the family's safe class before a git command names it, any other field against a rule of its own, and each value goes to git and `gh` in an argument list, never through a shell.
- Of what a git call prints, the report, the plan and the records hold git's own words and the usual messages of ssh, a forge and gpg alone, and no hook's, which can hold a password: git's own record of the call tells them apart (`session-branch.py`'s `ran`), and an address is stripped of its credential. What a hook words as git words a refused ref, as a server words its answer, or as one of the usual messages, and what a git that the hook itself starts says, is taken for git's all the same. Where git keeps no record, as before 2.22, so is each line that opens with `error:`, `fatal:` or `warning:`. Where `gh` refuses, its own words are shown, of which addresses alone are cleaned.
- The report prints no command that deletes, moves or overwrites anything of the user's work, with or without a condition: what such a command does is settled when it is typed, and no line knows what the user has done by then. It says what stands where, and where the run can finish the work, to run this command again, since each run judges anew. The commands it may name are a closed list, `FORMS` in `after_merge_report.py`, and the self-test holds each line that its groups print against it. Two on it take something, each behind the words that say what: `git submodule deinit`, and `git worktree remove` for a worktree that is no longer there. `git reset -- <file>` touches no file, and takes back what git staged of that one before it broke a move off.
- Checking, cleanup and the words run in a script with a selftest. The command file carries the calls and the questions' options, and `next-phase-offer` the next step where the script leaves it open.
- A checkout shared by several containers is still one checkout: switching it moves it for all of them. Per-container clones solve that, not this command.

## Documentation

- A command page, the family map, the workflow diagram of each family plugin, and `getting-started.md`. The page of each command that pushes a branch for review names this one.
- Four pages said that no command removes resume pointers (dev, product and docs resume pages, security session-feedback page). Each now names this command.
- `CLAUDE.md`, the rules files and their counts, for the new command, skill and script.
- `code-handoff`'s and `specs-repo-git`'s "never `-D`" statements stay true of what they govern; the exception is this command's alone.

## Left to the builder

- Script and skill names, the record's exact file name, and how the hint is worded on each outcome line.
- Whether `gh` calls run in parallel.
- How the command page and the selftest are organised.
