# /after-merge

You merged the pull requests a workflow command opened. This command tidies up after them: it checks that each one really merged, brings each repository back to an up-to-date default branch, deletes the merged branches on your machine, and names the command to run next.

## What it never does

- **It never merges a pull request**, and never rebases, resets, stashes or force-pushes. All it does to your default branch is move it forward to origin's.
- **It never deletes work that is not merged.** A branch stays where it holds work that is neither in the merged pull request nor on origin's default branch, and the report counts those commits.
- **It never deletes a branch on the hosting service.** Only branches on your machine go.
- **It never moves a checkout away from unfinished work**: uncommitted changes to tracked files, a branch that is not merged, or a merge or a rebase half done.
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
- None of the [run flags](../reference/environment.md#run-flags) applies: one you type is reported as ignored.

You can run it as often as you like, and before everything has merged: a pull request that is still open does not hold up the others.

## How it runs

```mermaid
flowchart TD
    merged["You merge the pull requests"] --> found{"Is there a recorded pull request it can check?"}
    found -->|"yes"| check["Check each one — the hosting service first, git where that cannot say"]
    found -->|"no"| fallback{"Merged branches that no record names: clean these up?"}
    fallback -->|"you say yes"| look
    fallback -->|"you say stop, or there are none"| report
    check --> state{"What became of it?"}
    state -->|"merged"| look["Read what the merged work left open: checks that did not run, resume pointers"]
    state -->|"closed without merging"| closed["Keep the branch, stop tracking the pull request"]
    state -->|"open, merged into another branch, or nothing shows a merge"| left["Leave it alone, and say what it needs"]
    look --> seen{"Could everything be read? If not: stop, or clean up anyway?"}
    seen -->|"you choose to stop"| report
    seen -->|"yes, or you choose to clean up anyway"| settle["In each repository: bring the default branch up to date, switch to it, delete the merged branches"]
    settle --> pointers{"20 or more superseded resume pointers in one folder?"}
    pointers -->|"yes, and you agree"| prune["Open one pull request that deletes them"]
    pointers -->|"no, or not now"| next
    prune --> next["Work out the next command, and its role"]
    next --> report["Report"]
    closed --> report
    left --> report
```

## What each pull request can get

| What the report says | What it means | What the run does |
|---|---|---|
| `merged` | The hosting service says it merged into the default branch. | Cleans up. |
| `merged into <branch>, and its work is on <default>` | It merged into another branch, and the default branch has that work by now. | Cleans up. |
| `merged, as git shows it` | The hosting service did not answer, or has no pull request for the branch, and git finds the work on the default branch. | Cleans up. |
| `OPEN` | It is not merged yet. | Leaves it, and gives you the link. |
| `closed without merging` | Somebody closed it. | Keeps the branch, and does not mention it again. Reopen it, or open a new one, if its work is still wanted. |
| `merged into <branch>, which git does not show on <default>` | Its work is on another branch and not yet on the default one. | Leaves it until the work arrives there. |
| `no pull request found` | Nobody opened one, and git does not find the work on the default branch. | Leaves it. Open one, or delete the branch here and on origin. |
| `no pull request found, and <branch> holds no commit <default> lacks` | Git cannot tell whether the work was merged or given up. | Leaves it. Delete the branch here and on origin: no commit is lost. |
| `no pull request for <branch>, and no branch of that name here or on origin` | The branch was given up. | Says so once, and does not mention it again. |
| `git does not show it merged` | The hosting service did not answer, and git finds no merge. | Leaves it. Look at the pull request yourself, or run the command again. |

**You merged by hand, without a pull request?** That counts. The record holds the commit that was pushed, so the run looks for that commit, or for exactly its changes, on the default branch. It works even where the branch is already gone.

**Clean up** means, in each repository:

1. The default branch is fetched and moved forward. A default branch of yours that has grown apart from origin's is reported and left alone.
2. The checkout switches to it, where it stood on one of the merged branches.
3. Each merged branch is deleted, where all of it is in the merged pull request or on origin's default branch. Where that branch could not be fetched, one with more on it than its pull request stays for a later run.

Where the checkout stands on another branch, or on a merged one that stays, it stays there too, and your default branch is left as it is. The merged branches beside it still go. Where something is in the way — uncommitted changes, git refusing the switch, or, in the specs repository, another run of this session still open — nothing is deleted in that repository, and the report says what to settle before you run the command again. Session files in the specs repository, such as cost entries and feedback, do not count as uncommitted changes: they stay in your checkout across the switch.

A branch that git shows merged but will not delete is left to you: the report prints the command.

**One question can come first.** Where a unit's checks or resume pointers could not be looked at, the run asks: *Stop and keep everything as it is*, which it recommends, or *Clean up anyway*. That is so where `$SPECS_PATH` is not usable, the record does not say which specs repository its key belongs to, the unit's folder is not found on the default branch, or the look itself failed. Cleaning up anyway can remove the record and the branch by which a later run would find a missed check or an open pointer. Stopping changes nothing, and the report says what to put right.

## Where there is no record

A record is a small file for each pushed branch, under `~/.claude/dev-workflows/opened-prs/`: the checkout, the branch, the commit, the pull request, the command that pushed it and its key. A branch pushed by an older version of these plugins has none, and nor has one pushed on another machine.

Where the run finds no record it can check, it looks for merged branches in the places these commands work in:

- **the specs repository** — your local branches with one of the plugin's own prefixes, such as `design/` or `prd/`;
- **the repository you are standing in** — your local branches that an implementation record names for it;
- **the documentation and the architecture repository** — the branch checked out in `$DOCS_PATH` (`/workspace/docs` where that is unset), in `$ARCHITECTURE_REPO_PATH`, and in the repository you are standing in, where that one holds a docs profile.

It lists those that have merged and asks once: *Clean these up*, or *Stop*. Nothing proves that a workflow command made them, so nothing happens before you answer. Where none has merged, the report says `Nothing to clean up`: if you expected a code branch, run the command again from that repository's directory.

It looks for such branches only where no recorded pull request could be checked, so one record is enough to hide the older ones. Give it the older work's key then: only that unit's records count.

## Resume pointers

Many commands end by leaving a small pointer file in the PRD or BRD folder: what was done, and what comes next. A later run reads the open ones and carries over what is not settled yet, and its own pointer then supersedes them. This command is the only one that removes the superseded ones.

Where a folder of the work you merged holds 20 or more of them, the run asks: *Open a pull request that deletes them*, or *Not now*. The pull request comes from a branch named `cleanup/resume-pointers-<date>`, deletes those files and changes nothing else. It touches no checkout, and nothing waits for it, so merge it when you like. While one is open, no second is offered. A pointer that is still open always stays. The single `resume.md` that earlier releases wrote goes only once a later pointer has taken it over and nobody has changed it for 14 days.

## What comes next

The last part of the report names the next command, with its role. It runs none of them.

- **Checks that did not run come first.** For each unit and repository, the run reads whether `/dev-workflows:conformance` and `/security-workflows:scan` have run on the unit's latest recorded work. It goes by the unit's newest code pull request. Where that one is not merged yet, the checks belong before its merge, and the unit's next step is one of them, or the merge.
- **Then the unit's next step**: what its open resume pointers name, or else what the pipeline puts after the command that made the pull request.
- **Where another pull request has to merge first**, the line says so.
- **Work with no key** — an architecture repository's, or a decision harvest — gets the step that follows the command that made it. After `/product-workflows:init-architecture`, for one, that is setting `ARCHITECTURE_REPO_PATH`.
- **`Context:`** says whether to `/compact`, for the same role, or to `/clear`, for another one.

## What it needs

- **`$SPECS_PATH`**, the top level of your specs repository. Without it the run still checks and cleans up, and it then takes the records of every specs repository. It cannot read a unit's checks and resume pointers, or tell the next command.
- **`gh`, logged in to the host** *(recommended)*. Without it, and always on a host it does not serve, git decides alone, and the report says why. An open, a closed and a never-opened pull request then all read `git does not show it merged`, git may leave more branches for you to delete, and no clean-up of resume pointers is offered.
- **`git` 2.41 or newer**, to recognise work that was squashed or rebased where the hosting service cannot say that it merged. With an older one such a branch stays, and the report says so.
- **The checkout the branch was pushed from.** A record whose checkout is not here, or whose origin is another repository by now, is skipped and named.

## Limits, and the way out of each

- **One specs repository at a time.** The run takes the one `$SPECS_PATH` names. Pull requests of another are named as `left for another specs repository`. Run the command again where `$SPECS_PATH` is that one.
- **A specs repository renamed on its host.** Its older records still have the old name, so they count as another repository's. In that clone, set origin back to the old name with `git remote set-url origin <old address>`, which the host redirects. Run the command, then set the new name again.
- **A default branch renamed on the host, while the old one still exists.** Your clone goes on believing the old name, so a merge into the new one reads as `merged into <new>, which git does not show on <old>`, and one into the old one reads as `merged`. Run `git remote set-head origin -a` in that clone, then the command again.
- **A branch you amended after the push, then merged by hand with a fast-forward.** Git cannot tell it from a branch that was just cut, so the report says `no pull request found, and <branch> holds no commit <default> lacks`. Delete the branch here and on origin: the next run mentions it once and is done with it.
- **A checkout several containers share is one checkout.** Switching it to the default branch switches it for all of them. In the specs repository the run sees another open run of its own session, and then moves nothing. It never sees another session's, and in a code or documentation repository it sees none. Run it when nobody works in that checkout, or give each container a clone of its own.
- **A merged branch that stays though its work is on the default branch.** A second pull request squashed your later commits, or you merged the default branch into the branch: git then holds the same work under other commits. The branch's line in the report ends `though <default> holds their content`. Delete it yourself, with `git branch -D <branch>`.
- **Something the report goes on naming.** Under such lines the report gives the record's file. Delete that file, and the run stops mentioning it.

## Example

```
/workflows-core:after-merge PRD-12-3
```

You merged the design and the code of Epic `PRD-12-3`, and the documentation is still in review:

```
After merge — PRD-12-3

  specs   #481  merged   on main, main up to date, deleted design/PRD-12-3-order-intake
  code    #97   merged   on main, main up to date, deleted feat/PRD-12-3-order-intake
  docs    #22   OPEN — merge https://…/pull/22, then run /workflows-core:after-merge again

Resume pointers: 7 removable in specifications/PRD-PRD-12-orders, below 20 — nothing to do

Not run on PRD-12-3's latest recorded work in api:
  conformance  → /dev-workflows:conformance PRD-12-3 (Dev)
  security     → /security-workflows:scan /workspace/api (Security Engineer)
Next: /dev-workflows:implement PRD-12-4 (Dev) — no implementation record; next in the ARD's landing order
  once every Epic has merged: /dev-workflows:conformance PRD-12 (PE), then /docs-workflows:document PRD-12 (Dev), then /docs-workflows:release-notes PRD-12 (Dev)
Context: staying Dev → /compact; handing to the Security Engineer or the PE → /clear
```

## See also

- [Family map](../family-map.md) — every command of the family, and what each hands the next.
- [Skills](../reference/references.md#skills) — `opened-pr`, which records a pushed branch for this command.
- [Session-branch mode](../reference/environment.md#specs_path) — where your specs repository takes no push to its default branch. This command never deletes your session branch or switches to it. Before it moves the checkout, it commits to that branch the session files it lacks, on your machine alone. The report names the branch's open pull request, since your resume pointers reach the default branch only through it.
