# /after-merge

You merged the pull requests a workflow command opened. This command tidies up after them: it checks that each one really merged, brings each repository back to an up-to-date default branch, deletes the merged branches on your machine, and names the command to run next.

## What it never does

- **It never merges a pull request**, and never rebases, resets, stashes or force-pushes. All it does to your default branch is move it forward to origin's.
- **It never deletes work that is not merged.** A branch stays where it holds work that is neither in the merged pull request nor on origin's default branch, and the report counts those commits.
- **It never deletes a branch on the hosting service.** Only branches on your machine go, and with a deleted one your clone's note of where it stood on origin, once origin no longer has it. It fetches the branches it looks at and no others, and it prunes nothing.
- **It never moves a checkout away from unfinished work**: uncommitted changes to tracked files, a branch that is not merged, or a merge or a rebase half done.
- **It never writes into a submodule, and never has git remove one.** Where the default branch has something else in a submodule's place now, a file, a link or files of its own in that folder, git can remove what stands there, uncommitted work too, and ask nothing. The run looks for that first and stops. Where you have set `submodule.recurse`, git would move your submodules along with the default branch, over an uncommitted edit too. The run leaves each as it stands. Where the default branch names another commit for one, the report says so. Save what stands in that submodule alone before you move it: `git submodule update` can write over a file git ignores there, and leave a commit that no branch has.
- **It prints no command that deletes, moves or overwrites anything of your work.** The report says what stands where. Where the run can do the rest itself, it says `run this command again`: each run looks anew at what is there by then, which a printed command cannot. There are two exceptions, and each says what it takes: `git submodule deinit`, for a submodule that is in the way, and `git worktree remove` for a worktree that is no longer there. `git reset -- '<file>'`, which it names where git staged something and then broke the move off, touches no file: it takes back what is staged of that one.
- **It never takes your word for it.** The hosting service says whether a pull request merged. Where it does not answer, or has no pull request for the branch, git's own tests decide, and the report says so.
- **It leaves no file of its own in a repository**: no cost entry, no feedback, no resume pointer.

## Who runs it

Whoever merged the pull requests, in any role, whenever there is something to clean up. It belongs to no phase of the pipeline; [Workflow overview](../workflow.md#cross-cutting-commands) lists it with the other commands that stand beside one. Type it: telling Claude "merged" does not start it.

You do not have to remember the name. Every command that pushes a branch for you to merge prints this line near its end:

```
After you merge, run /workflows-core:after-merge.
```

## Synopsis

```
/workflows-core:after-merge [<KEY>]
```

- **Without a key** it takes every pull request recorded on this machine, whichever session opened it, save those of another specs repository than the one `$SPECS_PATH` names.
- **With a key** it takes that unit's and those of everything under it: `PRD-12` covers its Epics, `PRD-12-3` that Epic alone. An open pull request of a folder above the unit is mentioned too.
- A key is the key alone, not its folder's name. Anything else stops the run with `AFTER_MERGE_BAD_KEY`, before anything is checked.
- It takes no flag, and says so of one you type, a [run flag](../reference/environment.md#run-flags) included.

You can run it as often as you like, and before everything has merged: a pull request that is still open does not hold up the others.

## How it runs

```mermaid
flowchart TD
    merged["You merge the pull requests"] --> found{"Is there a recorded pull request it can check?"}
    found -->|"yes"| check["Check each one — the hosting service first, git where that cannot say"]
    found -->|"no"| search["Look for merged branches in the places these commands work in"]
    check --> look["Read what the merged work, and code still to merge, left open: checks that did not run, resume pointers"]
    search --> look
    look --> ask{"Anything to ask? Branches no record names, or work it could not look at"}
    ask -->|"you choose to stop"| kept["Report: nothing was changed"]
    ask -->|"no, or you choose to clean up"| settle["In each repository: bring the default branch up to date, switch to it, delete the merged branches"]
    settle --> pointers{"20 or more superseded resume pointers in one folder?"}
    pointers -->|"yes, and you agree"| prune["Open one pull request that deletes them"]
    pointers -->|"no, or not now"| report["Report, with the next command"]
    prune --> report
```

## What the report says

It has one line for each repository, saying what was done with the checkout, and under it one for each pull request:

| What the line says | What it means, and what the run does |
|---|---|
| `merged` | The hosting service says so. The run cleans up. |
| `merged into <branch>, and its work is on <default>` | It merged into another branch, whose work the default branch has by now. The run cleans up. |
| `merged, as git shows it` | The hosting service did not answer, or has no pull request for the branch, and git finds the work on the default branch. The run cleans up. |
| `OPEN` | Not merged yet. The run leaves it, and gives you the link. |
| `OPEN, a draft` | Not ready to merge. Where a command opened it as a draft, a DO NOT MERGE line on it says why: settle that, mark it ready, then merge it. |
| `closed without merging` | Its branch stays, and the run names it once, saying what to do if its work is still wanted. Where nobody could say whether another pull request replaced it, a later run asks again. |
| `merged into <branch>, but its work is not on <default> yet` | The run leaves it until the work arrives there. |
| `no pull request` | Nobody opened one, and git does not find the work. Open one, or delete the branch here and on origin. |
| `no pull request, and no commit that <default> lacks` | Git cannot tell whether the work was merged or given up. Delete the branch here and on origin: no commit is lost. |
| `stands neither here nor on origin` | Nothing of the branch is left to clean up. The run says so once. On GitLab, where `glab` gave no answer, it adds the link, since it may have merged. |
| `git does not show it merged` | The hosting service did not answer, or lists too many to tell (*Limits*), and git finds no merge. Look at the pull request yourself. |
| `git does not show its work on <default>` | On GitLab, where `glab` gave no answer: the merge request is open, was closed, or has merged where git does not show it, and git cannot tell which. The line has its link, and what to do in each case. |

**You merged by hand, without a pull request?** That counts. The record holds the commit that was pushed, so the run looks for that commit, or for exactly its changes, on the default branch. It works even where the branch is already gone.

**A pull request was closed, and another one replaced it?** The one that is open or merged now counts, where it comes from the same branch.

**Clean up** means, in each repository:

1. The default branch is fetched and moved forward. A default branch of yours that has grown apart from origin's is left alone. The report counts the commits origin lacks: rebase the branch onto origin's, or move them to a branch of their own. In a specs repository whose default branch takes no push, they are mostly session files that no command could push there: [session-branch mode](../reference/environment.md#a-specs-repository-whose-default-branch-takes-no-push) keeps later ones off it.
2. The checkout switches to it, where it stood on one of the merged branches.
3. Each merged branch is deleted, where all of it is in the merged pull request or on origin's default branch. One that needs origin's default branch for that stays for a later run where that branch cannot be fetched just before the delete, or was rewritten since the check.

Where the checkout stands on another branch, or on a merged one that stays, it stays there too, and your default branch is left as it is. The merged branches beside it still go. Session files in the specs repository, such as cost entries and feedback, do not count as uncommitted changes: they stay in your checkout across the switch.

**Something can be in the way.** Nothing is deleted in that repository then, and the report says why and what to do about it:

- **uncommitted changes** — put them aside, or commit them on another branch, since the one they stand on has merged;
- **a file that git-lfs or another filter covers, written again since git last looked at it, or in the same instant** — the run runs no filter, so it cannot tell whether the file changed, and it does not guess. It names the `git status` that tells, which also settles a file that did not change;
- **something of the default branch's where a submodule stands**: a file, a link, or files of its own in that folder, as when the submodule's code was taken into the repository — git can remove what is yours there without asking. The report says what to save and how to take the submodule out of the way. A file or a link where you have a folder that is a repository of its own stops the run too;
- **a merge, a rebase or a bisect half done** — finish it or abort it;
- **another run of this session still open there**, in the specs repository — let it finish, or, where you stopped it, run this command in a new session;
- **the default branch checked out in another worktree** — see *Limits* below.

Where a hook of yours refuses something, the report says so in git's words. It leaves out what the hook itself printed, save a line worded as git's own, since that can hold a password: to read all of it, make the same step with git yourself.

Git itself can break the move off half way, most often because a filter failed. The run then puts back what it can. The report names what is left: the files that are still changed or missing, the default branch's new files, which stop the next move while they stand, one that stands where you had a folder among them, a folder that now stands where you had a file, a file that now stands where you had a folder, and what git staged without writing a file: a submodule's entry, or a file that a sparse checkout leaves out. Once the filter works again, bring the changed and missing files back; look first whether you have put anything in their place since. Of more than five files the report names five and leaves the rest to `git status`, which lists your own changes beside them. What you or anybody else wrote or staged while git was at it stays as it is, and the report names it. It names every file that `git status` does not show, and says so where it cannot tell whether git wrote a file or you.

Where one of these kept the run from cleaning up anywhere, and a later run can, the report is short: what is in the way, and `Next:` with what to do before you run the command again. The checks, the resume pointers and the next command come with that run.

**A merged branch can stay.** You made more commits on it after the merge: the report counts them, says so where they are only session files, and asks you to push them and open a pull request. Or its later commits, taken together, change nothing the default branch lacks: an idea you committed and took back is two such commits. Or git shows it merged but will not delete it. Or the pull request got other commits before it merged, and your branch still has the ones you pushed: git cannot tell a commit that was amended in review from one that was dropped there. In each of these the report says so, says where no other branch or tag holds the commits, and gives the command that shows them. If you need none of them, delete the branch yourself. While the branch is checked out, here or in another worktree, the report also says what the next run needs: that it no longer is. On GitLab, where `glab` gave no answer, a later merge can touch the same lines, or a revert take them back: the run still calls the branch merged, but it keeps it, and you delete it once you have seen that the request merged with all your commits, or you no longer need them.

**One question can come first.** Where a unit's checks or resume pointers could not be looked at, the run asks whether to stop and keep everything, or to clean up anyway, which can remove the record and the branch by which a later run would find them. It recommends stopping where something you can put right is in the way: `$SPECS_PATH` is not usable, the unit's folder is not found on the default branch, or the look itself failed. It recommends going on where the record does not say which specs repository its key belongs to, since no later run can tell either. Stopping changes nothing.

## Where there is no record

A record is a small file for each pushed branch, under `~/.claude/dev-workflows/opened-prs/`: the checkout, the branch, the commit, the pull request, the command that pushed it and its key. A branch pushed by an older version of these plugins has none, and nor has one pushed on another machine.

Where the run finds no record it can check, it looks for merged branches in the places these commands work in:

- **the specs repository** — your local branches with one of the plugin's own prefixes, such as `design/` or `prd/`;
- **the repository you are standing in** — your local branches that an implementation record names for it;
- **the documentation and the architecture repository** — the branch checked out in `$DOCS_PATH` (`/workspace/docs` where that is unset), in `$ARCHITECTURE_REPO_PATH`, and in the repository you are standing in, where that one holds a docs profile.

It lists those that have merged, with their pull requests, and asks once: *Clean these up*, or *Stop*. Nothing proves that a workflow command made them, so nothing happens before you answer. Where none has merged, the report says that there is nothing to clean up: if you expected a code branch, run the command again from that repository's directory.

It looks for such branches only where no recorded pull request could be checked, so one record is enough to hide the older ones. Give it the older work's key then: only that unit's records count.

## Resume pointers

Many commands end by leaving a small pointer file in the PRD or BRD folder: what was done, and what comes next. A later run reads the open ones and carries over what is not settled yet, and its own pointer then supersedes them. This command is the only one that removes the superseded ones.

Where a folder of the work you merged holds 20 or more of them, the run asks: *Open a pull request that deletes them*, or *Not now*. The pull request comes from a branch named `cleanup/resume-pointers-<date>`, deletes those files and changes nothing else. It touches no checkout, and nothing waits for it, so merge it when you like. While one is open, no second is offered. A pointer that is still open always stays. The single `resume.md` that earlier releases wrote goes only once a later pointer has taken it over and nobody has changed it for 14 days.

## What comes next

The last part of the report names the next command, with its role. It runs none of them.

- **Checks that did not run.** For each unit whose work has merged, or whose code has still to merge, the run says whether `/dev-workflows:conformance` and `/security-workflows:scan` have run on its latest recorded work. `Could not tell whether these ran on …` stands there where git or a record leaves it open: a scan of a part of the repository or of a single commit, for one, or a scan that Claude Security calls unverified.
- **Checks come before the merge of the code.** Where a code pull request of a unit has still to merge, whatever else of it has merged, its next step is the first check that has not run, and the merge only once both have, or the scan alone for a PRD built whole. Once the code has merged, a scan of the unit's own change is refused. A step that opens `where it has not run yet:` is a check git cannot tell of. Where the run could not look, the step is what to put right before you merge.
- **A fix comes before both checks**, where the unit's own newest pointer asks for it, or for another look at one that did not hold (`/security-workflows:scan <KEY> --triage`). It counts too where a note of another open pointer still asks for it: a run on anything else of that PRD takes the unit's pointer over. A step that opens `where … still asks for it:` rests on a note that can speak of a run that is over, so read it. No pointer counts that is older than the code's last recorded push.
- **Without `security-workflows`** you have no scan to run. The report cannot see which plugins you have, so the line of the scan says to pass over it then.
- **The open resume pointers**, one line each: whose it is, its date, the next step it names, and how many notes it carries: decisions the next step needs, and what is still open. The notes are not copied, since they lean on each other: read them in the pointer before you act on it.
- **`Next:`** is the next step of your unit's own newest pointer, where that opens with a command, as every command of the family writes it: that command, or the first check that has not run, where it is a check. What such a command writes behind it, that its own pull request has to merge first, is left out where the run knows that this very one has merged; any other condition stays, with the date it was written and what merged since. It can stay though you have met it: on a GitLab project that merges by fast-forward, where `glab` gave no answer, git shows no time of the merge. A step in any other words can ask for the very merge you just made, so `Next:` sends you to it instead, and says which pull request it names has merged by now. Where a pull request recorded here or a later pointer of that folder shows that the command has been run since, or only other pointers are open there, the line sends you to them. Where none is open there at all, it is what the pipeline puts after the command that made the pull request. Where another pull request has to merge first, the line says so.
- **Work with no key** — an architecture repository's, a decision harvest, or a documentation portal's — gets the step that follows the command that made it. After `/product-workflows:init-architecture`, for one, that is setting `ARCHITECTURE_REPO_PATH`, where it is not set yet.
- **`Context:`** says whether to `/compact`, for the same role, or to `/clear`, for another one.

A unit whose code is in a repository no pull request is recorded for gets a line that says so, since its checks, conformance and the security scan, were not looked at there. Every later run on a unit says it once its code was cleaned up, since that takes the record, and the run that cleaned up has named what was missing. You need to run the command in that repository's checkout only where a merged branch of the unit still stands there.

With nothing newly merged, `Next:` is what comes before the merge of a unit's code, as above, or else the merge itself, or whatever an unmerged branch needs. No other step is made up. The open pointers of such a unit's folder are named, or, given a key, those of its folder.

## What it needs

- **`$SPECS_PATH`**, the top level of your specs repository. Without it the run still checks and cleans up, and it then takes the records of every specs repository. It cannot read a unit's checks and resume pointers, or tell the next command.
- **`gh`, logged in to the host** *(recommended)*. Without it, and on a host that neither it nor GitLab's client serves, git decides alone, and the report says why. An open one, a draft, a closed and a never-opened pull request then all read `git does not show it merged`, more branches are left for you to delete, and no clean-up of resume pointers is offered.
- **On GitLab, `glab` in place of `gh`, logged in to that host** *(recommended)*: `glab auth login --hostname <your GitLab>`. It is GitLab's own client, and the run only reads with it. With it a merge request reads as a pull request does on GitHub: open, a draft, closed or merged, however long ago. A token in `GITLAB_TOKEN` counts for the server that `GITLAB_HOST` names, or gitlab.com, and goes to no other: for a second GitLab, log in with the command above. Without `glab`, git decides alone, and the report says so. See *Limits* below for what git can tell there.
- **`git` 2.41 or newer**, to recognise work that was squashed or rebased where the hosting service cannot say that it merged. With an older one such a branch stays, and the report says so.
- **The checkout the branch was pushed from.** A record whose checkout is not here, or whose origin is another repository by now, is skipped and named.

## Limits, and the way out of each

- **One specs repository at a time.** The run takes the one `$SPECS_PATH` names. Those of another get one line, `Left for another project`. Run the command again where `$SPECS_PATH` is that one. Where that repository is gone for good, delete the records it left: each file under `~/.claude/dev-workflows/opened-prs/` names its own in `specs`.
- **A GitLab origin, where `glab` gives no answer**: it is not installed, not logged in to that host, did not answer in time, or gave an answer that does not settle it, as where 100 or more merge requests, most often forks', come from branches of that name. Git shows whether the work has reached the default branch, however it was merged and though GitLab deleted the branch: as a merge commit, a squash, a rebase or a fast-forward. Run the command within two weeks of the merge: GitLab drops a merge request's last commit 14 days after it, and the run then has the pushed commit alone to go by, so one that was changed in review and squashed can read as not shown on the default branch. Git cannot tell an open merge request from a closed one, nor a draft from one that is ready, so the report never says which: it gives the link and what to do in each case. Delete such a branch only where its request merged with all your commits, since a review can drop one, or where it was closed and you no longer need them. After a squash or a rebase git itself may refuse to delete your branch. The report then gives the command that shows its commits, and you delete the branch yourself. The clean-up of resume pointers is offered without `glab` too, save while an earlier clean-up branch stands on origin unmerged.
- **A GitLab of your own with an https address.** The address does not say what the server is. The run knows it by the merge requests whose refs it still has: those that are open, or ended within the last 14 days. Where a project has none, the run takes the server for another host, and git decides. An ssh address has no such limit, since the server says there that it is a GitLab.
- **A branch name that 100 or more pull requests have**, most often forks' of a public repository. The run reads the newest 100. Where none of them is yours and open or merged, yours can stand behind them, so git decides, as where the hosting service does not answer. The report says so.
- **A partial clone** (`git clone --filter=…`). The run fetches the branches it looks at, and no file such a clone lacks. Where the hosting service does not answer, squashed or rebased work can then read as not merged, and on any host a merged branch stays where it has later commits that git cannot compare. The report says so, with the command that fetches what git needs; run that, then this command again. Resume pointers that cannot be read there are named as not counted. In a treeless clone (`--filter=tree:0`) with a submodule, the run asks origin for the folders of the default branch's last commit before it moves your checkout, as the move itself would, and stops where it does not get them.
- **A branch made in a linked worktree.** Where your main checkout stands on the default branch, that worktree can never switch to it. The report says so, and that the branch has to leave the worktree: check out another branch there, or remove the worktree. Then run this command again, from anywhere: it starts from your main checkout and deletes the branch itself. If you remove the worktree, look into it first. With it go the files git ignores there, such as an `.env`, what `git status` does not show, and what you committed there on no branch. Where it has submodules, git removes it by force alone, and all that is in them goes too, their repositories with their stashes and with branches you never pushed. In a container, the report can tell you not to remove it: where something is mounted in the worktree, or in the folder where git keeps it, `git worktree remove` would delete your files there, the ignored ones too, and then fail, most often with the branch still held. The report names `git switch --detach` for that worktree instead, which takes the branch off it and changes no file; the folder stays, on the commit it had. Every record that names the worktree goes on to one that stays. The run cannot start from your main checkout where git does not say where that is, as in a clone made with `--separate-git-dir`, and no other worktree of it is there: the record then stays, and you delete the branch and the record yourself. Where your main checkout stands on work of its own instead, the run switches the worktree to the default branch and says so. Git lets one checkout alone stand on a branch, so your main checkout can switch to it again once you have checked out another branch in the worktree, or have removed it where it can be removed.
- **A worktree whose folder is gone.** Git goes on listing one you deleted or moved by hand, and with it holds the branch it had. The report has a command for each of the two; run it, then this command again. The one for a worktree you deleted makes git forget what it still has of it: what was staged there, its commits on no branch, and its submodules' own repositories. Where something else stands at the path by now, a new clone, say, the run does not go into it, and the report asks you to move it first. From inside a container, a worktree you made outside it looks gone as well. Where something is mounted in the folder in which git keeps that worktree, neither command could work. The report then names one `git update-ref` instead: it takes the branch off that worktree, wherever it stands, and changes no file in it. If you still use that worktree, check out a branch there afterwards.
- **A repository whose own folder you moved or copied.** After a move, its linked worktrees stand where they stood, but look for the repository at its old place. The report says so and has the one command that puts them right; run it, then this command again. In a copy, git lists the worktrees of the repository it was copied from. The report says that they are another repository's and asks you to move nothing: a repair from the copy would take them away from the original. A branch that such a worktree has stays in the copy. Use the original, or a new clone, in its place.
- **A deleted branch's settings go with it**, its description among them, as git does whenever a branch is deleted.
- **A specs repository renamed on its host.** Its older records still have the old name, so they count as another repository's. In that clone, set origin back to the old name with `git remote set-url origin '<old address>'`, which the host redirects. Run the command, then set the new name again.
- **A default branch renamed on the host, while the old one still exists.** Your clone goes on believing the old name, so a merge into the new one reads as `merged into <new>, but its work is not on <old> yet`, and one into the old one reads as `merged`. Run `git fetch --refmap= --no-prune origin '+refs/heads/*:refs/remotes/origin/*' && git remote set-head origin -a` in that clone, then the command again. The fetch brings a name the clone never had, without which the second command fails.
- **A specs repository whose default branch has the name of a handoff's**, such as `prd/PRD-12-orders`. A host makes the first branch pushed into an empty repository the default one. What merges into that branch has not landed. Where origin has a `main`, or else a `master`, beside it, the run works from that one, as the commands that write there do. Where it has neither, the run counts nothing there as merged, says so, and asks you to give the repository another default branch where it is hosted. Push that branch first where origin does not have it. A default branch you named so yourself, such as `spec/main`, reads the same: with no `main` or `master` beside it, the run cleans up nothing there until the default has another name.
- **A branch you amended after the push, then merged by hand with a fast-forward.** Git cannot tell it from a branch that was just cut, so the report says `no pull request, and no commit that <default> lacks`. Delete the branch here and on origin: the next run mentions it once and is done with it.
- **A branch you cut again under a merged name, with no commit on it yet.** It holds nothing, so the run deletes it and switches your checkout to the default branch. Look where you stand before you commit.
- **A checkout several containers share is one checkout.** Switching it to the default branch switches it for all of them. In the specs repository the run sees another open run of its own session, and then moves nothing. It never sees another session's, and in a code or documentation repository it sees none. Run it when nobody works in that checkout, or give each container a clone of its own: see [Several containers at once](../getting-started.md#several-containers-at-once).
- **Two containers that share `~/.claude`, each with a clone of its own at the same path**, read each other's records. The run keeps a record where neither the branch nor the commit that was pushed is in its own clone, and says so. A merge commit or a fast-forward brings that commit into every clone, though, and the first run then uses the record up. In the other clone, run the command from its directory: without a record it looks for merged branches itself.
- **Two containers that share no records**, where your specs repository takes no push to its default branch: if both ran the same command on one unit and both pull requests are open, `Next:` can leave out that the later one still has to merge, once the earlier one has.
- **Something the report goes on naming.** The report gives the record's file for each such line. Delete that file, and the run stops naming it.

## Example

```
/workflows-core:after-merge PRD-12-3
```

You merged the design and the code of Epic `PRD-12-3`, and the documentation is still in review:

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

## See also

- [Family map](../family-map.md) — every command of the family, and what each hands the next.
- [Skills](../reference/references.md#skills) — `opened-pr`, which records a pushed branch for this command.
- [Session-branch mode](../reference/environment.md#specs_path) — where your specs repository takes no push to its default branch. This command never deletes your session branch or switches to it. Before it moves the checkout, it commits to that branch the session files it lacks, on your machine alone. The report names the branch's open pull request, since your resume pointers reach the default branch only through it.
