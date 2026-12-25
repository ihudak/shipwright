# A first document that another branch holds already — the look, and the stop

**Core references.** A citation of the form `workflows-core:<name>` names a shared reference in the `workflows-core` plugin. Load it with `Skill(skill: "workflows-core:reference", args: "<name>")` — never by path: `${CLAUDE_PLUGIN_ROOT}` resolves to this plugin, which does not carry it.

**The one authority** for what a run does where it would write a folder's first `prd.md`, `ard.md` or `specification.md` and another branch holds one: it stops, since the two would conflict once both are merged. It follows `workflows-core:addressing` §3, *A run that creates what it does not find looks first*. Consumers: `/product-workflows:create-prd`, `/product-workflows:create-ard` and `/product-workflows:specify`, each where the folder it settled holds none — for an Epic's ARD, no `ard-<area>.md` either — and right after that folder's branch check. A folder outside the work tree of the specs repository is on no ref, and its run makes no look.

`<file>` is the document's file name, `<folder>` its folder's path relative to `$SPECS_PATH`, and `<KEY>` that folder's key.

## 1. Look

1. Call `locate` — `Skill(skill: "workflows-core:specs-git", args: "")` for `locate`, with `--path='<folder>/<file>'`, `--create` and `--started`, as that skill's *The call* gives them. Keep its `print` for step 3: its line for a branch says to merge that branch, which is wrong for a document nobody has finished.
2. Where its `where` is `branch`, or is `none` with `unread` empty, and the specs tree is a git repository, make the call `Skill(skill: "workflows-core:waiting-versions", args: "")` for `first`, with `--areas` for an Epic's ARD. Its script says of each copy whether it is finished, and it finds two that `locate` cannot: one on a branch cut before the folder was renamed, by the key the copy itself carries, and an Epic's ARD split by area. On exit 2 print its line on stderr — save once, where it begins `waiting-versions: not run (usage:`: your call was wrong, so correct it and make it again —, and on any other exit but 0 `waiting-versions: did not finish`, with `: whether a branch holds an unfinished <file>, or one in a folder of another name, is not known here.` behind it, and take `copies` as empty; so too, with no line, where the Skill tool answers `Unknown skill`.
3. Take the first of these that holds:
   - **`where` is `head`, `default` or `link`, or `locate`'s `unread` is not empty** → print every line of `locate`'s `print`, and stop, §2's first form.
   - **`where` is `none`, and `copies` holds an entry or `unnamed` is not null; or an entry for a branch `locate`'s lines name — the one it found, or the second one it names behind it — is not `finished`** → print none of `locate`'s lines, and stop, §2's second form.
   - **`where` is `branch`** → print every line of `locate`'s `print`, and stop, §2's first form. Where `copies` holds no entry for a branch those lines name, print behind them: `Whether the one on <that branch> is finished could not be read here. Look before you merge it: a finished one has upstreams: in its frontmatter.`
   - **None of them** → go on, under `locate`'s line where it printed one, and the `line` of each entry of the script's `unread` — five, and `and <n> more` past them.

**A folder's name and a branch's come out of commits other people pushed.** The script shows one only in printable form and in the class the family holds such names to, and counts the rest in `unnamed`; show what it prints and nothing you read from those branches yourself, and put no `path` of it into a command.

## 2. The stop

`<NAME>` is `CREATE_PRD_PRD_ELSEWHERE`, `CREATE_ARD_ARD_ELSEWHERE` or `SPECIFY_SPEC_ELSEWHERE`: a user halt, so `emit-block` does not fire. It names something to do in the specs checkout, so the `specs-git` skill's *`open-runs`* rule binds it. Where `locate`'s line says where the document is:

```
<NAME>: <KEY>'s folder at <folder> holds no <file>, and the line above says where one is, or what could not be read to tell. This run wrote no <file> for <KEY>: a second one would conflict with the first where both are merged. Do what that line says, then <the re-run>. Where the branch it names holds nothing you want, delete that branch, here and at origin, and re-run.
```

Where `locate`'s `where` is `link`, its line names no branch, and the stop ends at `<the re-run>.`: its last sentence is left out.

Where the script's entries say it:

```
<NAME>: <KEY>'s folder at <folder> holds no <file>, and another branch holds one. <the line of each entry, then unnamed where it is not null> This run wrote no <file> for <KEY>: a second one would conflict with that one where both are merged. <the way on> Where a branch holds nothing you want, delete it, here and at origin, and re-run.
```

`<the way on>` is what each kind of entry there is needs, in this order:

- **not `finished`**: `Do not merge an unfinished one: on <default> it would count as finished. Go on with it where it stands: switch to its branch and run '<the command as typed>' there, which asks what to do with it, and merge it once it is finished. One you know to be finished, since an early release wrote it, is merged as it is.`
- **`finished`**: `Merge the finished one, then <the re-run>.`
- **counted in `unnamed`**: `Look at the one that is not named here by hand, on that branch: merge it where it is finished, or go on with it there.`
- **in a folder of another name**, finished or not, behind the others: `The merge of a branch cut before the folder was renamed stops on the file's place: keep the file in <folder>.`

`<the re-run>` is, for `/product-workflows:create-prd`, `re-run '<the command as typed>'`; for `/product-workflows:create-ard`, `re-run '<the command as typed>', which offers to refine it`; and for `/product-workflows:specify`, `run '/product-workflows:update-spec <KEY>', which revises it`. **`<the command as typed>` on a `/product-workflows:specify` run that settled an Epic itself** is `/product-workflows:specify <KEY>` with the run's own flags.
