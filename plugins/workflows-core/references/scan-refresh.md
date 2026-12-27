# Scan refresh (shared reference)

Single source of truth for **when** a command's `code-scanner` dispatches refresh a clone, and when they read a repository at its default ref by ref instead, its checkout left where it stands: the refresh question and its forms, the late join, a fixed policy, the `refresh:` lines each repository's brief carries, what a read by ref that fails does, the line a read by ref gets in the run's report, where the caller keeps a run folder, its recorded questions and the pins a saved scan carries (§8), and the look at what moved in a repository since it was scanned (§9). **How** a read by ref is done is not decided here: `workflows-core:read-only-repos` §4 (*A writable clone read by ref*) is the authority on that, `code-scanner` step 2 runs it, and `workflows-core:read-only-repos` §7 says what a caller records after one. This file's consumers are not listed in it, so that no copy of the list goes stale: re-derive them with `grep -l 'scan-refresh' plugins/*/commands/*.md`.

**Why it exists.** Under *fetch + pull default branch* `code-scanner` switches a checkout to its default branch, and the session's own repository is the checkout the user is working in. Where that repository stands on a feature branch with a clean tree, a refresh that switches every clone it scans moves the user's checkout without a word.

## 1. The inputs, and the session's repository

A caller supplies three inputs:

- **`session_repo`** — the repository the session runs in, where the working directory is inside one (`git rev-parse --show-toplevel`) that is not `$SPECS_PATH`'s: its top level, and its slug, taken from its `origin` — what `git -C '<top level>' remote get-url origin 2>/dev/null | sed -E -n '$!q; \,^[^/]*[Tt][Pp][Ss]?://,{\,[?#].*@,q; s,[?#].*,,;}; s#/+$##; s#\.git$##; s#.*[/:@]##; p'` prints, one command, so origin's URL never reaches the run's output: the URL's last path segment, what follows its last `/`, `:` or `@` once a query, a trailing `/` and then `.git` are stripped (`workflows-core:components` §1). It is `none` where the working directory is in no repository, is in `$SPECS_PATH`'s, or is in one whose call prints nothing — no `origin`, or a URL holding a line break, or an `@` after a `?` or `#`. A repository the scan resolves is the session's where its resolved path is that top level.
- **`asks`** — `true`, or `false` for a caller with a fixed policy, which it names (§4).
- **`scan_list`** — the repositories the run scans, each with its clone, as the list stands once it is settled (§3, *Asked last*). Where `asks` is `false`, nothing is asked and `scan_list` is not read. A command that asks before its list is settled passes `unknown` (§3, *Asked last*), and one of an earlier release may pass `known` with names: for `unknown`, the session's own repository counts as in the list.

## 2. The branch test

Run on `session_repo`'s top level, wherever this reference asks whether that repository **stands on a branch other than its default**:

- **Its branch** is the one `git -C '<top level>' branch --show-current` prints. Where it prints nothing, HEAD is detached — and where it prints a name outside `read-only-repos.md` §3's *Branch names* class, HEAD counts as detached — which counts as another branch, `<branch>` reading `its detached HEAD at <short commit>`, or `a branch whose name is outside the safe class, at <short commit>` for the second (`git -C '<top level>' rev-parse --short HEAD`).
- **Its default branch** is what follows `origin/` in what `git -C '<top level>' rev-parse --abbrev-ref origin/HEAD` prints, where that exits 0 — `<default>` below. Where it exits non-zero — `origin/HEAD` unset, when it prints `origin/HEAD` itself — or the name is outside that class, tested before any command names it, the run cannot tell, which counts as another branch too, and the four-option question takes its unknown-default form.

So a detached HEAD whose default branch the run can tell takes the **known**-default form, its `<branch>` naming the detached commit; an `origin/HEAD` that does not resolve takes the **unknown**-default form, whatever HEAD is.

## 3. The questions

### Entry point: `refresh-question`

Run once, at the step the caller names, with the three inputs (§1). It returns the answer — the run's refresh policy — and §5 maps that policy onto each repository's `refresh:` lines at dispatch: `switch_to_default_branch`, `pull`, and `read_default_by_ref` where it is true. Where `asks` is `false`, nothing is asked: §4 is the policy. Where the caller keeps a run folder, its question is recorded, in the text §8 fixes.

**Asked last.** The question comes after every other one on the repositories: once the run has looked for the clones, settled the list, and had an answer for each repository that has none — and before the first scan. Which form fits turns on whether the session's own repository is on that list, and a question asked earlier would ask about a checkout the run may never touch, or how to refresh clones that are not there. **Where the list is empty, nothing is asked**: no clone is scanned, and what the run does without code is its command's to say. **It is the run's question, not a unit's**: the first unit of a run whose list holds a repository asks it, and its answer stands for every later one, through `late-join`. **The one exception is a command that would then ask alone**, minutes after its other questions, where the person has left: `/product-workflows:specify`, which derives its list from documents it reads after them. It asks with `scan_list: unknown`, as the last of its first questions, and not where there is no clone to refresh; it asks no second time when the list is settled, and runs no `late-join`, since that question covered the session's own repository.

**The three-option question** — asked where `session_repo` is `none`, where the branch test (§2) finds that repository on its default branch, or where no repository of `scan_list` is the session's (§1):

```
choices: ["fetch + pull default branch (Recommended)", "fetch only", "no refresh"]
```

***fetch only*, at every form of the question, moves no checkout**: each repository scanned is fetched once and read at its default branch by ref, as `origin` holds it, never the branch its checkout stands on or its working tree (§5). The question's own text says so.

The `fetch + pull default branch` default matches `code-scanner`'s default (`refresh.switch_to_default_branch: true, refresh.pull: true`) — capability scans target present-day code and want the default-branch tip. This is deliberately different from `/docs-workflows:document` (keyed mode), which keeps `pull: false` because historical merged commits must not move.

**The four-option question** — asked instead where the session's own repository stands on a branch other than its default (§2) **and is in `scan_list`**, in one of two forms, by whether the run knows that repository's default branch (§2), `<session-slug>` in each being `session_repo`'s slug and `<branch>` its branch as §2 reads it:

- **Its default branch known** — `<default>` below — the question's own text naming that repository, the branch it is on and its default branch, and saying that the first option reads the default branch's tip by ref, as one fetch from `origin` finds it, without moving the checkout or reading its working tree; that *fetch + pull default branch* switches a scanned repository to its default branch; and that *fetch only*, which this form does not offer, may still be typed, and then reads every repository scanned that way, the session's included:
  ```
  choices: ["fetch + pull default branch, but read <session-slug> at origin/<default> by ref — your checkout stays on <branch> (Recommended)", "fetch + pull default branch, but scan <session-slug> on <branch> as it stands", "fetch + pull default branch, <session-slug> included", "no refresh"]
  ```
- **Its default branch unknown** — the question's own text naming that repository and the branch it is on, saying that its default branch is unknown here, so that the run can name no ref to read it at; that *fetch + pull default branch* switches a scanned repository to its default branch; and that *fetch only* moves none, asks `origin` which branch is this one's default and reads that one's tip by ref, the scan of it refused where that still names none:
  ```
  choices: ["fetch + pull default branch, but scan <session-slug> on <branch> as it stands (Recommended)", "fetch + pull default branch, <session-slug> included", "fetch only, <session-slug> included", "no refresh"]
  ```

Since *fetch + pull default branch* switches a checkout to its default branch, and the session's repository is the checkout the user is working in, neither *but* answer moves it, and each gives every other repository *fetch + pull default branch*'s settings in the scan's brief. **The *read … by ref* answer reads the merged code**: the session repository's brief carries `refresh.read_default_by_ref: true`, on which `code-scanner` fetches `origin` once and reads `origin/<default>`'s tip by ref, never the checkout's branch or its working tree — a live `/product-workflows:epics` run that took *scan … as it stands*, the answer recommended then, grounded its Epic in the feature branch's unmerged endpoint and test. **The *scan … as it stands* answer reads the branch, its unmerged work included**: that brief carries *no refresh*'s settings. The other answers, a typed *fetch only* among them, apply to every repository scanned, the session's included.

**A typed answer, here or at `late-join`, is taken as the option it expresses, or the question is asked again**, saying what no option does: one that names another branch, or sets apart a repository no option sets apart, expresses none, and nothing is dispatched on it.

### Entry point: `late-join`

Run before the scan of a repository that joined after the question: a later unit's list, or a path given where a scan finds a repository missing, can hold the session's own repository when the refresh policy was answered without it. Where a resolved path is that repository's top level, the refresh policy was answered on the three-option question with *fetch + pull default branch*, and the branch test (§2) — run now where the question did not run it — finds that repository on a branch other than its default, a detached HEAD and a default the run cannot tell included, ask the four-option question before the scan, in the form §2's default-branch test picks, its array and its text as *The four-option question* writes and words that form, naming the earlier answer too and saying that this answer replaces it for every repository the scan covers. Without the question, the scan would switch the checkout the user works in to its default branch on an answer given before that checkout was on the list. Otherwise nothing is asked: *fetch only* and *no refresh* leave that checkout where it stands. Where the caller keeps a run folder, its question is recorded, in the text §8 fixes.

## 4. A fixed policy

A caller that asks no refresh question and switches every clone it scans — `asks: false`, its fixed policy one that sets `switch_to_default_branch: true` — reads the session's own repository by ref wherever the branch test (§2) finds it on a branch other than its default, a detached HEAD and a default the run cannot tell included: that repository's brief carries `read_default_by_ref: true`, and every other repository the fixed policy. The test is applied at each dispatch, so it covers the session's repository whenever that repository joins the list. Nothing is asked: the read by ref reads the default branch the fixed policy wants, without moving the checkout. Where the run cannot tell the default branch, `code-scanner` resolves the ref itself, with a capped `git remote set-head origin --auto` and `workflows-core:read-only-repos` §3's chain, and returns `REFRESH_BLOCKED` only where that chain is exhausted (§6).

## 5. The brief's refresh lines

Each repository's `code-scanner` brief carries, per the run's refresh policy — the refresh question's answer, the late join's where `late-join` asked, or §4's fixed policy:

```
refresh:
  switch_to_default_branch: [true if the refresh policy is any form of 'fetch + pull default branch' (default), save for the session's own repository where the policy reads it by ref or scans it on its branch as it stands; false otherwise]
  pull: [as switch_to_default_branch]
  read_default_by_ref: [true for every repository where the policy is any form of 'fetch only', a typed one included, and for the session's own repository where the policy reads it at its default branch by ref — the *read … by ref* answer to the four-option question, at the refresh question or at the late join, or §4's fixed policy; omit the line otherwise]
```

Under §4 the fixed policy stands where this mapping names the question's answers. A repository the caller dispatches with settings of its own whatever the policy — a repository it never switches, pulls or stashes — keeps them; this mapping does not reach it.

After a read by ref the checkout still holds the branch's unmerged work, so a caller that reads that repository's files itself reads them at `prep.scanned_ref`, never in its working tree — `workflows-core:read-only-repos` §7's caller contract.

## 6. A read by ref that fails

- **Its fetch failed** — `prep.read_only: false`, `prep.refreshed: false`, and `prep.refresh_note` naming the failed fetch — not a failure: the scan read `prep.scanned_ref` as the clone last fetched it, which may be behind `origin`, and never fell back to the working tree. Nothing is asked; the run's report line for that repository (§7) says that the scan read a stale default ref, and names the failure `refresh_note` gives. Never fail silently.
- **`REFRESH_BLOCKED`** — on a read by ref, a repository whose brief carries `read_default_by_ref`, `code-scanner` returns it only where `workflows-core:read-only-repos` §3's chain cannot resolve the default ref. Escalate as the caller escalates any `REFRESH_BLOCKED`; its *Continue with current local state* re-dispatches that repository with the *scan … as it stands* answer's settings, reading its branch and its unmerged work, and the question's own text says so. That re-dispatch is no read by ref: what the caller records after it is what it records after any scan of a working tree (`workflows-core:read-only-repos` §7). **A caller with a fixed policy (§4) may leave *Continue with current local state* out** of the list it asks after a read by ref, where its own reason for the policy rules out a scan of the branch — it reproduces the list inline without that option, stating which list it uses, as `workflows-core:escalation-rules`' *Refresh blocked* lets an inline citer do, and the question's own text says why.

## 7. The report line

The run's report line for each repository whose brief read it by ref carries, in the slot each caller's template gives it, `read by ref at <prep.scanned_ref>; checkout left on <branch>` — or, where its fetch failed (§6), `read by ref at <prep.scanned_ref> as last fetched — a stale default ref: the fetch failed (<the failure prep.refresh_note names>); checkout left on <branch>` — `<branch>` being the one `prep.refresh_note` names the checkout left on. Every other repository's line carries neither. Each caller's report template carries this wording in a slot of its own — after the repository's status, or on a `Read by ref:` line of its own — so that the run fills a line rather than remembering a rule. The slots copy the wording rather than cite it, so a change to it is made here and in every slot `grep -rn 'read by ref at <prep.scanned_ref>' plugins/*/commands` lists; a change made here alone changes none of them.

## 8. A run that keeps a run folder

Where the caller carries `run_folder: <path>` (`workflows-core:run-folder`), two things hold beside §1–§7. Without a run folder, neither does.

**The questions are recorded.** `refresh-question`'s question is a recorded question (`Skill(skill: "workflows-core:reference", args: "run-folder run-gate")`), gate id `refresh-policy`, and so is `late-join`'s, gate id `refresh-late-join`, each preceded by the unit slug or the inline command name the caller's ids carry, where they carry one. A recorded question's shown text must come out the same in every session, so its own text is then fixed — each `<…>` filled in as §3 fills it, and the form's `choices` line after it as §3 writes it:

- the three-option question: `Refresh policy for the repositories this run scans. "fetch only" moves no checkout: it fetches each repository once and reads its default branch as origin holds it, never the branch its checkout is on.`
- the four-option question, its default branch known: `<session-slug>, the repository this session runs in, is on <branch>; its default branch is <default>. The first option reads the tip of origin/<default> by ref, as one fetch from origin finds it, without moving the checkout or reading its working tree. "fetch + pull default branch" switches a scanned repository to its default branch. "fetch only" is not offered here, but may be typed: it moves no checkout and reads every repository scanned, <session-slug> included, that same way.`
- the four-option question, its default branch unknown: `<session-slug>, the repository this session runs in, is on <branch>, and its default branch is unknown here, so this run can name no ref to read it at. "fetch + pull default branch" switches a scanned repository to its default branch. "fetch only" moves none: it asks origin which branch is the default and reads that one's tip by ref, and the scan of <session-slug> is refused where that still names none.`
- `late-join`'s question: `<session-slug> joined the scan after the refresh policy was answered "<that answer>". This answer replaces it for every repository the scan covers.`, followed by the four-option text of its form.

**A saved scan is pinned.** A caller that saves a `code-scanner` dispatch through `run-dispatch` (`Skill(skill: "workflows-core:reference", args: "run-folder run-dispatch")`) cannot name in its input the commit the scan reads: the refresh moves the clone, and `code-scanner` chooses the ref. So the dispatch carries pins, as that entry point's *A pin* says. A scan **read the working tree** where its `prep.read_only` is `false` and its brief carried no `read_default_by_ref: true`. Every other scan read `prep.scanned_ref` itself — by ref, or on a read-only mount whose checkout stood at that ref, clean (`workflows-core:read-only-repos` §4).

- **Recording.** `prep.scanned_ref` is the agent's word: where `workflows-core:read-only-repos` §3's *Branch names* class does not hold it — a commit id meets that class too — no command names it, and the scan is saved with neither its `ref` nor its `commit` pin, so it is redone at its next reuse. With each return the caller records (that entry point's step 4), once the scan has returned, the `done <folder> <id> --from-agent <agent id>` of that step takes these pins:
  - `--pin ref='<prep.scanned_ref>'`;
  - after a scan that read the working tree, `--pin head='<head>'`, `<head>` being what `git -C '<repo_path>' rev-parse --verify --quiet HEAD` prints;
  - `--pin commit='<sha>'`, `<sha>` being what `workflows-core:read-only-repos` §7's loop prints for `<prep.scanned_ref>`. After a scan that read the working tree, it is recorded only where `head` has a value and `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<repo_path>' changes --untracked-files=normal` (`workflows-core:read-only-repos` §9) printed nothing and exited 0: a working tree with uncommitted changes holds what no commit names, and the flag lists untracked files that a `status.showUntrackedFiles=no` in the repository's config would hide. A line that ends `(in doubt: …)`, a file a filter such as git-lfs covers, is something printed.

  A pin with no value is left out, never passed empty: `done` refuses a `--pin` with nothing after its `=`, and that exit 2 would cost the run its folder (`workflows-core:run-folder` §2). A scan saved without its `ref` or its `commit` pin is redone at its next reuse.
- **On a reuse,** the saved scan stands only where every check holds:
  - `pins` holds both `ref` and `commit`, and that loop, given the `ref` pin, prints the `commit` pin now;
  - where `pins` holds `head`, `git -C '<repo_path>' rev-parse --verify --quiet HEAD` prints it now, and the same `changes` call prints nothing and exits 0.

  Otherwise call `dispatch` again with `--redo`. The ref has moved since the scan — the clone was pulled between two sessions, say — or the checkout the scan read has left that commit or holds uncommitted changes, and the result no longer describes what is there.

## 9. Code that moved while the run worked

### Entry point: `look-again`

Run by a command whose document cites code, before each review of that document and once more before its handoff. **It asks nothing and moves no checkout.** The caller supplies `doc`, with the `--kind` and `--folder` `workflows-core:pre-lint` asks for where the draft stands elsewhere, and `read`, an entry for each repository scanned: its slug, its clone, the commit it was read at, whether that scan read its default branch by ref (§7), and whether it read uncommitted changes. Where an organisation's architecture repository was read, it is one more, under the slug `architecture`, at the commit its `architecture grounding:` line gives.

1. **Fetch** each writable clone once (`workflows-core:read-only-repos` §1), git's output discarded: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/bounded.py" 60 git -c safe.bareRepository=explicit -C '<clone>' fetch --quiet origin >/dev/null 2>&1`. One that fails, or a read-only clone, is compared as last fetched, and step 5's line says so.
2. **The tip** is the commit `refs/remotes/origin/<default>` names, `<default>` as §2 finds it, for a scan that read that branch by ref, and for any other where the branch holds the recorded commit, `git -C '<clone>' merge-base --is-ancestor '<commit>' 'refs/remotes/origin/<default>'` exiting 0; otherwise the one the clone's `HEAD` names, for a scan of another branch as it stood. Where that branch no longer holds the commit a scan by ref read, which the same call tells, its history was rewritten, and step 5's line says so. Where the tip is the recorded commit, that repository did not move, and nothing is said of it, save where step 1 compares it as last fetched: `<slug>: not looked at again — <the fetch failed | its clone is read-only>`.
3. **One call where any moved**: `workflows-core:pre-lint`'s script on `doc`, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/doc-check.py" '<doc>'`, with `--repo '<slug>=<clone>@<tip>' --read-at '<slug>=<commit>'` for every repository of `read`, a moved one or not, since a file that none of those named holds is told as missing, and `--max 400`. One whose scan read uncommitted changes is left out (below), so look there for a file told as missing before taking it for one. Of its lines take those that name one of these repositories, a place in its code or something not checked; the others are pre-lint's.
4. **Read again at the tip** what they name: each cited file that changed, each cited line that moved or changed, each sentence on all or none of something, and what a changed dependency's version bears on. A claim that holds takes the line it stands at now. One that does not is corrected where the code alone settles it; where a decision rests on it, the caller puts that decision to the user as it puts any whose premise turned out false. The tip is then the commit that repository was read at, wherever the caller keeps it.
5. **One line for each that moved**, printed and carried to the final report: `<slug> moved from <commit> to <tip> while this run worked: <n> files changed, <k> of them cited by <doc>, read again`, with `; compared as last fetched` where step 1 says so, and `; its history was rewritten` where step 2 does.

**A scan that read uncommitted changes** read what no commit holds, so its citations are not the script's to compare. The caller takes `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tree-snapshot.py" snapshot --dir '<clone>'` into a file as soon as such a scan has returned, and again here; `compare '<the first>' '<the second>'` lists the paths that are `changed`, and each of them the document cites is read again. Where the first was not taken, that repository was not looked at.

**The security registers**, where the run read the weakness classes: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$SPECS_PATH" diff --no-renames --name-only '<ref_commit>' '<default-ref>' -- ':(literal)./security' 2>/dev/null`, `<ref_commit>` the one each entry of the run's lineage capture file holds. A `register.json` in the folder of a repository of `read` is one line: `The security register of <slug> changed on <default> while this run worked — not read; the next run on this document reads it`.

**A look that failed is never taken for a repository that stood still**: `<slug>: not looked at again — <why>`, in the final report too.
