# Changelog

All notable changes to the **security-workflows** plugin are recorded here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versions follow semver at the plugin level.
A section headed `— Unreleased` has not been published yet; where more than one of them stands, they all ship together in the next release.

## [0.16.9] — 2026-12-28

**A self-test no longer fails by chance.** Nothing changes for a run, and nothing breaks beside an older plugin of the family. The self-test was run, no session was.

### Fixed

- The self-test of `run-folder.py` looked for `p7` in a whole path, and failed when the random name of the temporary folder held it. It now looks only at the part below the run folder.

## [0.16.8] — 2026-12-28

**Each command a message gives you stands on a line of its own, so that you can copy the whole line.** Before, a comma or the rest of the sentence could follow it. The texts were read, no session was run.

### Fixed

- `/scan`, where a submodule has changes.

## [0.16.7] — 2026-12-27

**`/scan` no longer brings a clone up to date over a file you have changed in a clone made with `git clone --filter=tree:0`, which fetches the folders of a commit only when it needs them.** Update the five plugins together, `workflows-core` 1.196.3, `dev-workflows` 4.95.2, `docs-workflows` 1.74.7, `product-workflows` 3.132.6 and `security-workflows` 0.16.7, then restart Claude Code. The scripts were run, no session was.

### Fixed

- **On macOS and Windows, where git ignores case in names, `/scan` says in such a clone that it cannot tell** whether the new commit has the file's name, or its folder's, in another case. Before, it went on. It fetches the folders once and looks again, and where that fails it moves nothing.

## [0.16.6] — 2026-12-27

**One message of `/scan` is mended.** Update the five plugins together, `workflows-core` 1.196.2, `dev-workflows` 4.95.1, `docs-workflows` 1.74.6, `product-workflows` 3.132.5 and `security-workflows` 0.16.6, then restart Claude Code. The scripts were run, no session was.

### Fixed

- Where git refuses a move by itself because another repository of yours stands in the way, `/scan` gives git's words. Before, it said that git would remove that repository.

## [0.16.5] — 2026-12-27

No command of this plugin does anything differently. Update the five plugins together, `workflows-core` 1.195.1, `dev-workflows` 4.94.1, `docs-workflows` 1.74.4, `product-workflows` 3.132.1 and `security-workflows` 0.16.5, then restart Claude Code. The scripts were run, no session was.

### Changed

- `scripts/git-read.py`, the same as `workflows-core`'s, whose changelog says what is new.

## [0.16.4] — 2026-12-27

**Nothing changes for you.** `/scan` moved no checkout that has a staged file before either. Update the five plugins together, `workflows-core` 1.194.1, `dev-workflows` 4.93.2, `docs-workflows` 1.74.3, `product-workflows` 3.131.2 and `security-workflows` 0.16.4, then restart Claude Code. The scripts were run, no session was.

### Changed

- `scripts/git-read.py`, the same as `workflows-core`'s, whose changelog says what is new in it.

## [0.16.3] — 2026-12-27

**`/scan` now looks before it moves your checkout, since git can take files of yours away there without a word.** Such cases are rare. Update the five plugins together, `workflows-core` 1.193.1, `dev-workflows` 4.93.1, `docs-workflows` 1.74.2, `product-workflows` 3.131.1 and `security-workflows` 0.16.3, then restart Claude Code. The scripts were run, no session was.

### Fixed

- **Your work in a submodule stays.** Where the branch has a file or a link in the submodule's place, git removes the submodule's folder without asking, uncommitted and ignored files with it. `/scan` looks first now. It does not make such a switch or fast-forward, it names the submodule, and it prints the command that brings the work to safety.
- **In a sparse checkout, a file git does not track stays too.** git writes over it there without a word, where it refuses in any other checkout.
- Where `/scan` stops on uncommitted changes, it says how to keep those in a submodule, which no stash takes.

## [0.16.2] — 2026-12-27

**Nothing changes for you.** `run-folder.py`, of which this plugin carries a copy, names some of its files otherwise for `/prd-ground`'s independent check. The copies are the same in every plugin that has one.

## [0.16.1] — 2026-12-27

A few rare faults. `security-workflows` can be updated alone; restart Claude Code after it. The scripts were run, no session was.

### Fixed

- **On a Mac, with an accent in a folder's name:** a run no longer stops at a file of the specs repository because the letter can be written in two ways.
- **With git-lfs, git-crypt or another filter:** a resumed run no longer names a file that nobody changed among what an interrupted agent left.
- A path that leads through a folder which is not there is tested to its end.
- A call of the findings register leaves no `__pycache__` folder in the plugin.

## [0.16.0] — 2026-12-27

**`/scan` leaves your checkout as it is, and says where a requirement asks for the very thing a finding objects to.** Real runs showed the need. Update `workflows-core` 1.190.0, `product-workflows` 3.129.0, `dev-workflows` 4.91.0, `docs-workflows` 1.73.0 and `security-workflows` 0.16.0 together, then restart Claude Code. No session was run with it.

### Changed

- **`/scan` offers a separate working copy where the Epic's branch is not checked out**, so that your checkout stays as it is, with uncommitted changes in it too.
- With one to four findings to decide, you are asked about each at once.
- The next step names the PRD's other Epics only where they are built and not merged, and `/workflows-core:epic-report` for the rest.
- The documentation and instructions agents run only where there is a page or a `CLAUDE.md` for them.

### Fixed

- **`/scan`, run with a key, says on a finding's row which requirement or design line asks for what the finding objects to**, and names the run that changes it before `/fix`.
- A scan of an Epic names the findings raised for other units that it did not judge.
- On Python 3.9 and 3.10, with a recent git, `/scan` did not see a fix that was merged by squash with its time in UTC, and listed the finding as one it cannot check. It proposes to close it now.
- On Python 3.9 and 3.10, with a recent git, `/scan` did not see a fix that was merged by squash with its time in UTC, and listed the finding as one it cannot check. It proposes to close it now.

## [0.15.14] — 2026-12-26

### Changed

- `scripts/git-read.py`, the same as `workflows-core`'s.

## [0.15.13] — 2026-12-26

A page and a self-test. No command does anything differently.

### Changed

- **The diagram on `/scan`'s page** shows the stop to clean the scan's files first, where they may still hold a credential.
- `scripts/git-read.py`, the same as `workflows-core`'s.

## [0.15.12] — 2026-12-26

### Changed

- A command that a message asks you to run stands on a line of its own beneath the message.
- `scripts/git-read.py`, the same as `workflows-core`'s.

## [0.15.11] — 2026-12-25

### Fixed

- `/scan` prints each command of a message on a line of its own, so that you copy no comma with it. The lines about the state of the specifications repository do not do so yet. Not run live.
- On Python 3.9 too, a path with a letter such as `é` is read rightly where the system's language setting is not UTF-8.

### Documentation

- The page of `/scan` and *Getting started* say that it needs a session with a window of about 1M tokens, and how to keep a long run in one piece.

## [0.15.10] — 2026-12-25

### Changed

- **The calls of `/scan` for the shared Git instructions are all alike now, so those instructions come into a run once**, also where a run looks on `origin` for a folder it did not find. Nothing else changes. Not run live.

## [0.15.9] — 2026-12-25

**Goes with a security release: update every plugin of the family on every machine**, then restart Claude Code. `workflows-core` 1.159.0 says in its changelog what it is about; this plugin holds no part of it. Not run live.

### Fixed

- **The scan says how many team decisions it could not read**, and names them, under its triage table and in its report. One of them may prevent a weakness that the table shows as open.
- A folder name that two folders bear stops the run and names both. It was called no key.
- A run can be resumed in a tree that holds a file name in an old encoding.

## [0.15.8] — 2026-12-25

With `workflows-core` 1.156.0; nothing breaks where one side lags. Not run live.

### Fixed

- Where a document waits to be merged, `/scan` says that running its command again does not land it. It said that it writes a second one.
- The maintenance agent is told where the plugin is.

## [0.15.7] — 2026-12-25

**A security release: update all seven plugins of the family on every machine**, then restart Claude Code. `workflows-core` 1.155.2 says in its changelog what the release is about and how to look in a repository for the names it concerns. None of it has been run live.

### Security

- **SECURITY: `/scan` shows the repository's path, and every path in the specs repository, in single quotes.** **Exposed:** whoever scanned a repository in a folder whose name holds a command, since 0.1.0 (17 October 2026); a clone does not get such a name by itself. Since 0.14.2 the command was told so in words, while its lines still showed the path bare. Updating is all there is to do, unless you have such a folder: then what stands in its name can have run with your rights, so read it.

### Fixed

- `/scan` works on a repository whose path holds a space.

## [0.15.6] — 2026-12-25

**A security release: update all five plugins of the family on every machine**, then restart Claude Code. `workflows-core` 1.154.0 says in its changelog what the release is about and how to look for links in a repository. None of it has been run live.

### Security

- **SECURITY: `/scan --import` copies the patches of a report and nothing else.** Where the report's `patches` folder, or a file in it, was a symbolic link, the run copied what it pointed to into your specs repository, and committed and pushed it with no question. **Exposed:** whoever imported a report somebody else had made, and had patches built for its findings, in every release since 0.1.0 (17 October 2026). **What to do now:** look through `security/*/scans/*/patches/` in your specs repository for anything that is no patch and no note on one. Treat what you find as disclosed: change the key or the password, and take the file out of the history. The report's *Patches* line now names each file that was not copied.
- `/scan` writes no unit note through a link, and says so in its report (since 0.13.0). The register holds the scan whole.

## [0.15.5] — 2026-12-24

No command changes (`workflows-core` 1.152.0). The pages say where `/workflows-core:after-merge` fits: once an Epic's pull request has merged, it brings the code checkout back to its default branch and says where no scan ran on the merged work.

## [0.15.4] — 2026-12-24

Known defects. It needs nothing from the other plugins' releases. No scan has been run with it yet.

### Security

- **SECURITY: the commands `/scan` prints for committing a maintenance edit write the file's path so that nothing in its name runs.** Every release since 0.9.0 wrote the path between double quotes, where a `$(…)` runs. It took a file of such a name in your specs repository, an edit to it that you agreed to, and the command pasted. Updating is all there is to do. The other commands it prints with a path are written the same way now.

### Fixed

- **`/scan` reads `origin`'s branch where a tag or a local branch is itself named `origin/<name>`.** It scanned the wrong changes there, or could not switch.
- Steps no longer fail in a shell set to protect files (`noclobber`).

## [0.15.3] — 2026-12-24

Documentation only. Needs nothing from the other plugins' releases.

### Changed

- **Getting started opens with the one setting to make first**, in a box: room for Claude Code to list your skills. It was a link at the end of a list. **The value is `0.1`**. The box also says what to do in a container, where `SLASH_COMMAND_TOOL_CHAR_BUDGET` is set and the setting does nothing. That `/scan` starts only when you type it now stands beside the first run.

## [0.15.2] — 2026-12-24

With `workflows-core` 1.147.0; nothing breaks where one side lags.

### Fixed

- The shared script that keeps a run folder tells a further change inside a submodule from no change. `/scan` itself behaves as before.

## [0.15.1] — 2026-12-24

Known defects, batch K5. With `workflows-core` 1.146.0; nothing stops where one side lags. None of it has been run live.

### Security

- **SECURITY: a token in the query of `origin`'s URL is no longer shown as part of a repository's name.** For `https://host/team/api.git?private_token=…` `/scan` printed `api.git?private_token=…`, or the token's last part; the name is `api` now. A `?` or `#` in an SSH address or a path is part of the path, and stays. Where a web URL holds an `@` after its `?`, no name is printed, and the clone is passed over. Such a clone could not be scanned; where the token held a `/`, what follows it became the name of the register's folder, which is committed. Look for one under `security/` in your specs repository, and rotate the token.

### Fixed

- **The scripts read a name that is not ASCII under any locale.** Under one whose encoding is not UTF-8, as `de_DE.ISO-8859-1` or `zh_CN.GBK`, Python before 3.15 took `café` in a path or a title for other text: the register's script then ended with an error on such a name. Each script now starts again in Python's UTF-8 mode there, with the arguments it was given. Under a UTF-8 locale, and on macOS, nothing changes.

## [0.15.0] — 2026-12-24

Install with `dev-workflows` 4.79.0 and `workflows-core` 1.143.0, on every machine that shares your specs repository. The ids in brackets are those of `docs/superpowers/reviews/2026-12-24-full-review-wave1.md` in the repository, where "review" is explained too. No scan has been run with it yet.

### Security

- **SECURITY: a run record in the specs repository can no longer hand git anything but a commit or file id.** A crafted one could make a judged finding look unchanged (review of S1).
- **SECURITY: a file name in an imported report that holds a line break or a control character is shown escaped**, so it cannot pass for a line of the run (review of S1).

### Changed

- **A scan that still reports a finding after its fix asks for the fix again**, and names that `/fix` before the merge. It used to ask nothing and send you to merge. You may see such rows for older fixes at your next scan (S1-2, question 15).
- **Where the fix waits in an open pull request, answer *Decide later*.** `--verify-fixes` closes the finding once the pull request has merged (S1-2).
- **A finding that comes back after its fix gets a follow-up that names the commit it was found at.** It used to equal the old, ticked one, so `/fix` said that nothing was queued (S1-4).
- Before it asks for patches of a report outside your session's folder, the run says that Claude Security will ask for approval (review of S1).
- **Where `/scan` removes the reference of a branch the remote has deleted, it prints the commit it stood at** and the command that brings the branch back. Its fetch of the specs repository's session branches deletes no branch reference in your clone (review of the join).
- `/scan` no longer prints the commands that merge a PRD a stopped `/create-prd` left half-written. It names `/create-prd`, which starts it again (P7-3).

## [0.14.2] — 2026-12-24

With `workflows-core` 1.141.0; nothing breaks where one side lags.

### Fixed

- `/scan`'s switch to an Epic's branch, and its fast-forward, no longer write over a file the repository ignores: git refuses, names it, and the run stops as *Cancel* does. Its fetches of the Epic's branch and of the specs repository's default branch name the branch in full, since the short name brings a tag of that name in its place.

## [0.14.1] — 2026-12-24

With `workflows-core` 1.139.0; nothing breaks where one side lags.

### Changed

- `/scan` names no commands to commit an applied maintenance edit while another command of the session is open on the branch: it names that command.

## [0.14.0] — 2026-12-24

Install with `workflows-core` 1.138.0, on every machine that shares your specs repository. The ids in brackets are those of `docs/superpowers/reviews/2026-12-24-full-review-wave1.md` in the repository.

### Security

- **SECURITY: a file path in a recorded decision can no longer run a command** when the Security Engineer reviews it (review of S1).
- **SECURITY: the register is never written through a symbolic link.** Anyone who can push to the specs repository can commit one. A run stops before it scans where a folder of the register is a link (S1-9).
- **SECURITY: a real password put on the line of an accepted test password is no longer accepted with it**, and neither is a copy of code you accepted (review of S1).
- **SECURITY: a report someone else made can no longer run a command on your machine.** A commit or a finding's id in it could hold shell text that a run wrote into its own commands. `/security-workflows:scan` now tests the whole report before it copies or writes anything of it (last review).
- **SECURITY: a link in a report folder is refused.** The file it leads to would have been copied into the specs repository, and pushed with it (last review).

### Changed

- **Update every machine that shares your specs repository.** An older version stops on a register written by this one, and its message says to update the plugin and to delete no record (CE1-1).
- **Run `--verify-fixes` once more if you ran it with Claude Security 0.13.1.** With that version, no such run and no whole-repository scan closed a finding whose file is still there. Fixes close again (S1-1).
- **You may find some accepted risks and false positives open again.** Your decision covers the code you judged. When a scan reports such a finding, git is asked whether that code is still the same: the line, the three lines on either side, what it stands in, such as its function's head, a decorator or a guard, and what the function did before it, such as an early return. For a false positive, the line you named as evidence counts too. If any of it was edited, moved or taken out, the scan asks you again, shows your old decision with its reason, and says in one line why it asks. Until you decide, the finding is `open`. Changes elsewhere in the file ask nothing, and the old decision stays in the finding's history (review of S1).
- **Expect more questions at the first scan after this update.** It asks again about each false positive or accepted risk whose code changed since you judged it, or whose judged version your clone does not hold. Later scans ask only about new changes (review of S1).
- **Expect new findings that are other places of a flaw you know.** Where Claude Security lists several places of one flaw, each place now has its own number, decision and follow-up. Only the first used to be recorded, and the others came back as new later (CE1-1).
- **A fix is no longer closed by itself while the scans report something in that file that may be the same flaw**, however many scans later. The scan proposes the closure and names the finding to look at (review of S1).
- **A flaw that moved to another file is no longer closed by itself** where its function left the file, or where the flagged line newly stands in another one. The scan names the place and asks, and `--verify-fixes` reads that file too. A fix that changes the first line of its function is asked about for the same reason (review of S1).
- **The run tells you before a scan that Claude Security will ask for one more approval**: on `--verify-fixes`, and on a repository other than the one your session is open in. Claude Security 0.13.1 asks before it runs git in a folder outside your session's. Approve it, or no scan runs (last review).
- **`--verify-fixes` leaves out a file whose name holds a space, a comma or anything else but letters, digits and `. _ / @ + -`**, and names its finding. A comma used to split the name, so that the file was never read. A scan of the whole repository reads such a file and closes the fix (last review).
- Where one of several copies of the same code is fixed, `/security-workflows:scan` asks you which one, unless git shows it (review of S1).
- The report names each open finding the scan could not judge, and why (S1-5).
- When the Security Engineer confirms a false positive, the run shows its evidence line as it stood when it was named, and goes on watching that line. `register.json` names the commit as `evidence_commit`, so the next run changes that file once where it holds a false positive. A triage in a clone that lacks the finding's last commit records the commit it read the evidence at (review of S1).

### Fixed

- A scan that finds the same block of code vulnerable twice in one file is recorded. It used to be refused (S1-3).
- `--verify-fixes` reads a renamed file under its new name. Where a scan did not read that file, its row says so and no longer suggests *confirm fixed* (review of S1).
- A repository name the register cannot hold, or a register that cannot be read, stops the run before the scan, not after it (S1-8).
- `--import` takes a report from any folder: run it from the repository, or give the repository's path (S1-6).
- `--import` of another repository's report stops at once, names the commit and keeps nothing. It used to stop only after the report was in the register, where the end of the run committed it (last review).
- A report's CWE that is none reads `CWE unknown` in the triage and in the register; its text used to be shown (last review).
- Patches are offered also where you have committed since the scan (S1-6).
- Cancelling a follow-up in a `--verify-fixes` run no longer drops a `--triage` offer that waits (S1-10).
- A file with a `%` in its name is no longer proposed as gone. The next run corrects such a name in `register.json` and `register.md`, so you may see that change in the specs repository (S1-7).
- A repository in a folder whose name holds a space or a quote is scanned as any other (S1-12).
- `/security-workflows:scan` sees that a branch was deleted on origin in every language of git, and never proposes an edit to a threat model (D4-11, D4-12).
- The pages say when a scan counts as unverified, and hold the whole table of statuses (S1-13, S1-14).

## [0.13.34] — 2026-12-24

With `workflows-core` 1.136.0; nothing breaks where one side lags. The review's findings in this plugin come with a later release.

### Security

- **SECURITY: no document can end the shell text in which a run saves an answer.** The end mark was a fixed word that a line of a scanned source or of a report could hold; it is now random for each session (HEREDOC).

## [0.13.33] — 2026-12-24

Self-tests alone; no command changes. Needs nothing from the other plugins' releases.

### Fixed

- **`git-read.py`'s self-test can no longer fail at random.** On a recent git, 2.56 among them, a commit, a fetch or a push leaves git's own clean-up running for a moment beside the test. Its lock file could disappear while the test copied the repository. The self-test's git no longer starts that clean-up; nor does the self-test of `register.py` or `run-folder.py`.

## [0.13.32] — 2026-12-24

With `workflows-core` 1.135.0; nothing breaks where one side lags.

### Fixed

- **SECURITY: `git-read.py`, the shared reader of git, no longer writes a file or runs a pager an argument names.** `--output=<file>` made a read write its output over that file, and grep's `-O` ran the program it names. Both are refused now.
- A file that git-lfs or another filter covers, whose mode alone was changed in git's index, counts as changed.

## [0.13.31] — 2026-12-24

### Security

- **SECURITY: `/scan`'s own git reads run no program the repository's configuration names**: the test that a branch's tree is clean, and the reads of the specs repository's changes. Each goes through `scripts/git-read.py`.
- **SECURITY: no message of git's about the specs repository is printed or left on screen**, since in a partial clone one can hold `origin`'s URL with a credential in it.

### Fixed

- **A session branch's run record that git could not read no longer leaves an empty file among the reservations**, and the report names the branch whose records were not reserved.
- A tree whose state git could not read stops a change scan; it no longer passes as clean. A file git-lfs covers that was written since git last looked at it counts as changed there, and the page says how to settle it.

## [0.13.30] — 2026-12-24

With `workflows-core` 1.134.1; nothing breaks where one side lags.

### Fixed

- **SECURITY: a token in the query of origin's URL is no longer kept in a run folder's record**, where the specs repository's origin names the folder's run. `run-folder.py` strips it as it strips a user part; a record an earlier release wrote is found and rewritten.

## [0.13.29] — 2026-12-24

With `workflows-core` 1.134.0; nothing breaks where one side lags.

### Fixed

- `/scan`'s Python programs read their arguments as UTF-8 under any locale, and the test of the Python version runs isolated from the folder you work in, as the others did.

### Changed

- `git-read.py`, the shared script `register.py` reads git through, gains a `changes` form that no command uses yet, and shows no credential in its own messages.

## [0.13.28] — 2026-12-24

### Changed

- `/scan --verify-fixes` says that its temporary worktree stays out of the session's scratchpad, where a later session could not find what a crash left.

## [0.13.27] — 2026-12-23

### Fixed

- **On a Mac, `/security-workflows:scan` no longer takes a finding's file for deleted where its accented name is stored in the decomposed spelling.** On macOS, git changes the spelling of an accented letter in some of the names it is given, and then finds nothing at a name that a repository holds spelled the other way (`e` and an accent as two characters). Such a name comes from some Mac and archive tools; an ordinary one, typed or created by git, was read rightly before.

## [0.13.26] — 2026-12-23

### Changed

- **SECURITY: `register.py` reads the code repository without running a program its `.git/config` names, and fetches nothing**: a signature check, a textconv or a remote's helper ran before.
- **In a partial clone that lacks a folder at one of the commits compared, a finding there is reported as unverifiable**, with what settles it: the clone fetched the folder before. A clone made with `--filter=blob:none` lacks no folder, and answers as a full one.

### Fixed

- **A changed file no longer counts as unchanged under your own textconv or external diff**, which could leave a fixed finding open.
- **A clone set to show signatures in its log (`log.showSignature`) no longer puts the signature check's text in a scan's date.**
- **`/security-workflows:scan --verify-fixes` names a finding whose file it cannot tell changed**, which no list held before, so the run said that nothing had changed.

## [0.13.25] — 2026-12-23

### Fixed

- **SECURITY: `scripts/git-read.py`, the same fix as `workflows-core` 1.129.1's**: `run-folder.py` no longer runs a filter driver where a submodule's own configuration sets its work tree inside another repository, whose configuration names the driver. In 0.13.24 alone.

## [0.13.24] — 2026-12-23

No command changes (`workflows-core` 1.129.0).

### Changed

- **`run-folder.py` takes the snapshots a command may ask of it without running a program the repository's `.git/config` names**, and this plugin ships the script it reads git through, `git-read.py`. `/security-workflows:scan` asks for none, so its runs are as before.

## [0.13.23] — 2026-12-22

Pages only; no command changes (`workflows-core` 1.118.1).

### Fixed

- **The *Session feedback* page** says a pointer reopens the legacy `resume.md` only where it is readable, which it left out.

## [0.13.22] — 2026-12-22

### Changed

- **`/security-workflows:scan` writes this run's own resume pointer**, `<PRD-dir>/dev-workflows/resume/<stamp>-<id8>.md`, created once and never overwritten, where it wrote the shared `resume.md` (`workflows-core` 1.118.0, `session-hygiene` §1). The *Session feedback* page says one folder of pointers serves the PRD folder, that a run reads its open pointers before it writes, that it deletes and changes none, and that an open legacy `resume.md` can hold the latest position.

## [0.13.21] — 2026-12-22

### Changed

- **`/security-workflows:scan` names Sonnet 5.6 first** in its routing record, with Sonnet 5.5 as the first fallback (`workflows-core` 1.117.0, which holds the chains and the prices).

## [0.13.20] — 2026-12-20

GIT-G1 Part 3's batch 2a, "the scripted gates and the start's question", its share in this plugin (`workflows-core` 1.115.0, `product-workflows` 3.99.13, `dev-workflows` 4.73.5, `docs-workflows` 1.56.1): `/security-workflows:scan`'s not-found stop looks on the refs first, and the scan names the start's question where it says how it ends. It narrows `docs/superpowers/to-fix.md`'s RESOLVE-BEFORE-FETCH for that stop. **What changes for you.** With `workflows-core` 1.115.0, `/security-workflows:scan` typed while another run of this session is still open on the branch your specs checkout stands on first asks whether that run is finished or abandoned, and scans nothing beside one still in progress. Its branch check runs in `workflows-core`'s script: each path in its stop's commands is single-quoted, so that it pastes as one word, and the stop names no merge or switch while another run of this session is open on HEAD's branch. And where a key names no folder in your checkout, the scan looks for it on the refs first — in your checkout's last commit, on another branch, or on the default branch at origin — and, where it finds it or cannot tell, says where it is and what brings it in, or what could not be read, and stops there.

### Changed

- **The not-found stop looks on the refs first** (`commands/scan.md`, Phase 0's *Resolve the address*): `absent` on a key address first calls `locate` through `workflows-core`'s `specs-git` skill, with no `--started`, since the stop comes before the run's start, and prints its lines; where it found the folder, or could not tell, the run stops there, asking for no key; where it found none, or on an `@<path>` address, it stops with the `key dir not found` rule as before.
- **The start's *Still in progress*** is named among the run-ending answers that take the tail, and among the stops before the preflight, which skip the preflight too.

### Known limits

- **MIDRUN-HANDOFF's stops and landings a caller words itself**: the scan's missing-document form, in its *Next step*, prints the landings `phase-handoff` §4.4's *The first missing document* words — a row's commands, a switch and a commit among them — and still names them while another run of this session is open on HEAD's branch, since that form reads no open run.

Released with `workflows-core` 1.115.0, whose `specs-git` skill runs the `locate` this command calls, and `product-workflows` 3.99.13, `dev-workflows` 4.73.5 and `docs-workflows` 1.56.1; see `.claude/rules/plugin-updates-coupling.md`.

## [0.13.19] — 2026-12-13

A comment in `register.py` says what its replay does to a finding's follow-up line. **What changes for you.** Nothing a run does.

### Fixed

- **`scripts/register.py`'s replay comment** says the follow-up line is built again from the structured fields, in today's `/dev-workflows:fix` form, so a line an earlier release built as a `/dev-workflows:implement` line comes back in `/fix` form; it said the line was built again as it was first built. No behaviour changes; the selftest passes.

Released with `workflows-core` 1.114.1 — see `.claude/rules/plugin-updates-coupling.md`.

## [0.13.18] — 2026-12-13

`/security-workflows:scan` hands a finding you mark fix to `/dev-workflows:fix`. **What changes for you.** A finding's follow-up line reads `` Run `/dev-workflows:fix <KEY>` from repository `<repo-slug>`: … ``, and the report's *Next step* names `/dev-workflows:fix <KEY>` — or, after a scan of a path, `/dev-workflows:fix` with the prompt lines — where it named `/dev-workflows:implement`. `/dev-workflows:fix` continues on the Epic's branch while its pull request is open and starts from the scan's patch. Update `dev-workflows` to 4.73.0 with it, the first release that ships that command.

### Changed

- **`scripts/register.py`** builds each finding's follow-up line, and each prompt line on a path, for `/dev-workflows:fix`; its selftest pins the new line.
- **`commands/scan.md`** names `/dev-workflows:fix` in its description, its patch step, its *Next step* and its NEVER bullets. Since `/fix` needs neither of the unit's documents, its *Next step* names it whether or not the unit's `specification.md` and `design.md` are on the default branch, and the missing-document form now stands as its own paragraph beside the PA's line.
- **The plugin description, README and pages** say a fix goes to `/dev-workflows:fix`; `docs/getting-started.md` says to update `dev-workflows` to 4.73.0 with it.

Released with `workflows-core` 1.114.0 and `dev-workflows` 4.73.0 — see `.claude/rules/plugin-updates-coupling.md`.

## [0.13.17] — 2026-12-12

`/security-workflows:scan` routes a finding's code fix to `/dev-workflows:implement` and never makes it in the session. **What changes for you.** Once a scan reports a finding you mark fix, or later confirm in conversation as a defect in the code, the session names the `/dev-workflows:implement` run its *Next step* gives — `<KEY>` from the repository on a key run, a direct run with the prompt lines on a path — for you to type, and edits no code itself, nor offers to.

### Changed

- **`commands/scan.md`** adds a NEVER bullet routing a finding marked fix, or one confirmed as a code defect after the report, to `/dev-workflows:implement` as the report's *Next step* names it, citing `workflows-core:next-phase-offer`'s *A reported code defect's fix is routed* through the `dev` part it loads.
- **`docs/commands/scan.md`** says the same under *No code fix in the session*.

Released with `workflows-core` 1.113.0 — see `.claude/rules/plugin-updates-coupling.md`.

## [0.13.16] — 2026-12-12

B79: the start `python3` cannot run is excepted where `/security-workflows:scan` says every stop takes the tail. **What changes for you.** Nothing a run does. The command and its pages now say that a run whose start `python3` cannot run stops there, having written nothing. The page also says every run needs `python3`; only the 3.9 check skips `--triage`.

### Fixed

- **`commands/scan.md`.** *Ending early* says a start `python3` cannot run, or any other stop `workflows-core`'s `specs-repo-git` §4 names as taking no tail, takes none. The invariant "`commit-artifacts` as the run's last action" excepts it, with the run-folder takeover the next paragraph names.
- **`docs/commands/scan.md`.** The `python3` entry under *What it needs* said "3.9 or newer, for every run but `--triage`". It now says:
  - every run needs `python3`, for its start and end, `register.py` and the cost entry;
  - a run whose start it cannot run stops there;
  - the family's scripts want 3.11;
  - only the 3.9 check, the floor Claude Security needs, skips `--triage`.
- **Reference pages.**
  - The *Session cost* page names the start stop.
  - The *Environment* page no longer says every run commits its bookkeeping.
  - The workflow page no longer says every run's cost step advances the checkpoint.
  - The *Session feedback* page says the resume pointer is written and overwritten by each run that writes one.

Released with `workflows-core` 1.110.3 — see `.claude/rules/plugin-updates-coupling.md`.

## [0.13.15] — 2026-12-10

B74, a self-test runner that missed `SystemExit` (`register.py`'s self-test runner, and `run-folder.py`). **What changes for you.** Nothing a command does. A `register.py --selftest` case that ends in an argparse exit (`register.py`'s own usage error exits 2) is now reported as that case failing, where it aborted the run with exit 2, no summary line and every later case unrun.

### Fixed

- **`scripts/register.py`, `selftest`** and **`scripts/run-folder.py`, `case`**: the per-case loop caught `Exception` only; it now catches `(Exception, SystemExit)`. `register.py` stays at 121/121 and `run-folder.py` at 71 `PASS`. `run-folder.py` is a copy and changes byte for byte with `workflows-core`'s.

## [0.13.14] — 2026-12-08

B73, fix pass 1. **What changes for you.** A resumed `/security-workflows:scan` whose `--skip-feedback` setting differs from the session that saved Agent 4's report — the flag typed, or `WORKFLOWS_SKIP_FEEDBACK` changed — no longer reads a Lessons Learned report as a Defects list, or the reverse. It dispatches Agent 4, or `defect-reporter`, again where the feedback is not yet written, and says so where it is.

### Fixed

- **`commands/scan.md` 7.6, the maintenance step's *Guarded* paragraph** (pre-existing since the step was guarded as `tail-maintenance`):
  - **Recording.** It records `report.md`'s kind, `fact <run folder> tail-maintenance-kind`, before `done`.
  - **The check.** Where it found the step `done`, or `started` with `report.md` standing, it reads that kind before anything reads the file. Where the kind is not the one its flag needs, it acts as `workflows-core` 1.109.15's `feedback-emission` *The report's kind* says.
  - **Exceptions named.** Its `done` bullet names the exception, and the `emit-bugs` read is made once the kind is `defects`. Its `--skip-feedback` paragraph, which said a run whose `defect-reporter` returns no defect loads nothing, names the load of `workflows-core:feedback-emission` *Guarded* makes for the report's kind.
- **Pages.** The `/scan` page's *Steps made once*, which said a resumed run skips the maintenance agents and feedback an earlier session finished, now says that the agent is dispatched again where a changed `--skip-feedback` setting, or a report whose agent the run does not know, needs the other report.

Needs `workflows-core` 1.109.15 (`.claude/rules/plugin-updates-coupling.md`, its 1.109.15 bullet).

## [0.13.13] — 2026-12-08

B70. **What changes for you.** Where `/security-workflows:scan`'s report names, in place of `/dev-workflows:implement` or of the architect's `/product-workflows:create-ard`, what a BRD slice needs first, it now names the two states `workflows-core`'s `phase-handoff` §4.4 gave that rung in 1.109.11: a slice whose `brd-link.md` or coverage ledger is in its folder and not on the specs repository's default branch is named with each file's state and the commands that land it, where the report named the specification's or the ARD's command, whose run then stopped on the slice; and a failing ledger test read past a working copy that differs is followed by the landing line.

### Fixed

- **`commands/scan.md`, the report's *findings went to fix* and *7.2 kept a sentence for the PA* lines** (B70's fix pass 2 review): each restated the rung's no-`parent:` line and a failing outcome and nothing else, so a slice whose allocation was unmerged fell through to the run that stops on it. Both name the *not landed* state and the landing line, in `<specs-default-ref>`'s terms.

Released with `workflows-core` 1.109.11, `product-workflows` 3.98.7 and `dev-workflows` 4.72.12; see `.claude/rules/plugin-updates-coupling.md`.

## [0.13.12] — 2026-12-07

### Fixed

- **`docs/README.md`** *Status* said this plugin ships two scripts, `register.py` and the capped-call helper. It ships three (`ls plugins/security-workflows/scripts/*.py`): the page now names its copy of `workflows-core`'s run-folder helper too, which its scan calls. Page only; nothing a run does or prints changes, and this release needs no other plugin's, nor any other plugin's it.

## [0.13.11] — 2026-12-06

### Changed — the repository is now `ihudak/shipwright`

The repository moved from `ihudak/ai-workflows` to `ihudak/shipwright`. The marketplace's name, `shipwright`, is unchanged, and so is every install key (`<plugin>@shipwright`). GitHub redirects the old repository URL, so a marketplace added from `ihudak/ai-workflows` keeps working, and nothing needs reinstalling. A new install adds it as `claude plugin marketplace add ihudak/shipwright`. This release changes the manifest's `homepage` and `repository` and the getting-started page's install line and its links to the repository's README; nothing a run does or prints changes.

## [0.13.10] — 2026-12-04

B59c, this plugin's part of the last B59b (ORIGIN-CREDENTIAL) fixes. **What changes for you.** `/security-workflows:scan`'s fetches no longer show git's output, which can print a credential origin's URL carries: a failed fetch is reported as `git exited <n>`, or as timed out.

### Fixed

- **`commands/scan.md`** Phase 0 steps 5 and 6 and Phase 7.1: every fetch discards git's output, this plugin shipping no redaction of git's text, and prints its exit status alone; the Epic branch's fetch reads git's output with a `case` test alone, printing `origin has no such branch` for its `couldn't find remote ref`. The `--verify-fixes` message quotes `git exited <n>` where it quoted git's error.

## [0.13.9] — 2026-12-01

A self-test that stopped passing on 2026-12-01. **What changes for you.** Nothing a run does changes; `scripts/run-folder.py --selftest` passes again, in this plugin's copy.

### Fixed

- **`scripts/run-folder.py`'s self-test** (this plugin's copy of `workflows-core` 1.108.1's, which every plugin ships byte for byte, as CI's copied-scripts check requires): two cases, `identity-earlier-raw` and `identity-earlier-newest`, wrote run folders stamped 2026-11-01 and 2026-11-20. `open` prunes a folder whose `run.json` was last updated more than `STALE_DAYS` (30) days before the run, so from 2026-12-01 the first case's folder was pruned before it was opened, `identity-earlier-raw` failed, and so did CI's "Self-test the run folder" step on every branch; the second case passed only because the folder it pruned was not the one it wanted, and would have failed from 2026-12-20. `identity-earlier-raw` now stamps its folder one day before the self-test runs, and `identity-earlier-newest` its two folders one and two days before. The script's own code is unchanged.

## [0.13.8] — 2026-11-29

B59b (ORIGIN-CREDENTIAL), this plugin's part. **What changes for you.** The register's directory, `security/<repo-slug>/`, which this command commits, takes what follows the code repository's `origin` URL's last `/`, `:` or `@`, so an origin with no path, `https://<user>:<token>@host`, names `security/host/` where it named `security/<token>@host/`: **if a code repository's `origin` had no path and held a credential, a register an earlier release committed holds it in its directory's name — rotate that credential, and remove it from the specs repository's history if it must not stay there.** Its copy of `scripts/run-folder.py` takes `workflows-core` 1.108.0's bytes, as CI requires, so a run folder is keyed, and its `run.json` records the specs repository, by `origin`'s URL with every credential stripped, and a folder an earlier release keyed on the URL whole is still found, with the credential line printed while its `run.json` still records that URL. The slug is now what one command prints, so the URL never reaches the run's output, and a repository whose `origin` URL holds a line break has no slug, and so no register.

### Fixed

- **`commands/scan.md` Phase 0**: `<repo-slug>` is what follows the origin URL's last `/`, `:` or `@`, so the committed directory never holds text from before its last `@`, and is what one command prints, `get-url` piped into `workflows-core:components` §1's `sed`, where the run read the URL first; its stop names a repository with no `origin` a slug can be read from. **The session branches' fetch** tests for an `origin` with a `test -n` that prints nothing, where it ran `get-url` and read the URL.
- **`scripts/run-folder.py`**: `workflows-core` 1.108.0's copy, which every plugin ships byte for byte.
- **`docs/reference/environment.md`**: the `Environment:` line's `<url>` is the specs repository's `origin` with every credential stripped, or `unknown` where the helper that strips it cannot run.
- **`docs/reference/security-register.md`**: `<repo-slug>` is what follows the origin URL's last `/`, `:` or `@`, and a repository whose `origin` URL holds a line break has none.

## [0.13.7] — 2026-11-29

Fix batch B56b (KEEP-STALE-PROMPT). **What changes for you.** Nothing in how `/security-workflows:scan` runs: `/scan` does not offer to keep a changed agent's results. Its copy of `scripts/run-folder.py` takes `workflows-core` 1.107.2's bytes, as CI requires.

### Changed

- **`scripts/run-folder.py`'s selftest pins that a kept result dispatched again leaves the list `kept` reads**: the same selftest change as `workflows-core` 1.107.2's copy, which every plugin ships byte for byte. No call of the script behaves differently.

## [0.13.6] — 2026-11-27

Fix batch B51 (RECORDED-BRANCH-CLASS). **What changes for you.** A change scan tests the branch and the base an `implementation.md` block records before any command names them: a branch outside the safe class is read as naming no branch, and a base outside it gives way to the default branch, which the report says. Needs `workflows-core` 1.101.3 (`.claude/rules/plugin-updates-coupling.md`, its 1.101.3 bullet).

### Fixed

- **`/scan` Phase 0 step 5** takes `<branch>` only where `workflows-core:implementation-format` §5's *A recorded branch name* holds it in the class, before the fetch by refspec; **Phase 1**'s change scan takes `<default ref>` for a null `base` and says so in `### Scope`.
- **`docs/commands/scan.md`** says so.

### Fixed — the review pass

- **`/scan`** reads a null `base` as the block recording none, or one outside the class, and says which; prints no command naming an out-of-class recorded branch; and names a null recorded commit as `a recorded commit outside a commit's shape` in its confirmation.

## [0.13.5] — 2026-11-27

**What changes for you.** `/scan`'s reservation of run records on other session branches no longer drops, or misreads, a session branch that shares its name with a tag. It stands alone: it needs no other plugin's release.

### Fixed

- **`/scan` Phase 0 step 6, the reservations.** The session branches are listed with `%(refname)`, the full ref, and each command names the full ref; `%(refname:short)` printed `heads/session/<name>` where a tag shared the name, so the branch the checkout stands on was not left out as the step says, and a bare name read as a revision could resolve to the tag. Each name tested against `workflows-core:specs-repo-git` §3.2's safe class is the ref with its `refs/heads/` or `refs/remotes/origin/` taken off.

## [0.13.4] — 2026-11-27

**What changes for you.** `docs/reference/environment.md` says that a path holding a bidirectional control — a character that reorders how text shows — stops a run at resolution, as a line break or another control character does, which `workflows-core` 1.101.1 now does. Update with `workflows-core` 1.101.1 (`.claude/rules/plugin-updates-coupling.md`, its 1.101.1 bullet).

### Fixed

- **`docs/reference/environment.md`** names a bidirectional control beside a line break and another control character among what stops a run on a path `ADDRESS_FOLDER_NAME` prints none of.

## [0.13.3] — 2026-11-27

**What changes for you.** `/scan` stops with `ADDRESS_FOLDER_NAME` where a unit's folder, or a folder above it, is named outside the folder-name class — letters, digits and combining marks of any script and `. _ @ + -`, first a letter, a digit or `_`, no `..` — naming it by its place in a listing of the folder above it, never by its name, and for an `@<path>` before any command names it. Needs `workflows-core` 1.100.6 (`.claude/rules/plugin-updates-coupling.md`, its 1.100.6 bullet).

### Fixed

- **`/scan` Phase 0 steps 2 and 4** hold an `@<path>` unit folder's path to `workflows-core:addressing` §3's test before the directory test or the carrier read names it, and map `read-key`'s and `resolve-address`'s `misnamed` to its stop, beside `ambiguous` and `misrooted`.
- **`docs/commands/scan.md`**'s *Other stops* and **`docs/reference/environment.md`** name it.

## [0.13.2] — 2026-11-26

**What changes for you.** `/scan`'s reservations test each run record's file name before they copy it from another branch, so a file name holding a command substitution no longer runs it. Needs `workflows-core` 1.100.2 (`.claude/rules/plugin-updates-coupling.md`, its 1.100.2 bullet).

### Fixed

- **`/scan` Phase 0 step 6, the reservations.** Its listing of a `session/*` branch's `security/<repo-slug>/runs/` pins `-c core.quotePath=false`, and each record's file name is held to `workflows-core:addressing` §2's class — checked for a `'`, then handed to that section's `python3 -I -c` program — before the test of its path or the `git show` that copies it; that `git show`'s object is now double-quoted. A name outside the class, or a line in git's quoted form, is not copied, and the report's `### Register` names it by its position in that branch's listing, never by its name.

## [0.13.1] — 2026-11-26

**What changes for you.** Nothing in a scan's behaviour: `/scan` reads its repository's slug with the command `workflows-core` 1.100.1's `components` §1 now gives, `git -c safe.bareRepository=explicit -C '<repo root>' remote get-url origin`, its path single-quoted. Update with `workflows-core` 1.100.1 (`.claude/rules/plugin-updates-coupling.md`, its 1.100.1 bullet).

### Fixed

- **`commands/scan.md` Phase 0 step 5.** The `<repo-slug>` line quoted `components` §1's command without the setting and the quoting that section now gives; it now carries both, and says that the top level `git rev-parse --show-toplevel` printed holds the `.git` §1 asks of a directory.

## [0.13.0] — 2026-11-25

`/scan` resumes a stopped run. **What changes for you.** `/scan` keeps its working state in a run folder outside every repository, and running it again on the same machine offers to continue it or start over. A resumed run records a scan report already written without scanning again, reuses your triage answers, and makes each later step once: the copy into the register, the patch request, the register commit, the unit note, the maintenance proposals, the follow-ups, the cost entry and the resume pointer. Needs `workflows-core` 1.100.0 (`.claude/rules/plugin-updates-coupling.md`, its 1.100.0 bullet). The page has a *Stopping and resuming* section.

### Added

- **Resuming.** The run writes down the commit, the effort and the moment the scan started before it calls Claude Security, and the report directory once it finds it; a resumed run that finds the report records it, whatever `--effort` you type then, and asks before scanning again where the scan left none. A change or codebase scan, `--verify-fixes`, a triage and an `--import` are each their own run, named by `--command`, so one key scanned in two modes resumes each separately.
- **`scripts/run-folder.py`**, the copy of `workflows-core` 1.100.0's, held byte-identical by CI.

### Changed

- **`/scan`'s *Start over*** removes the run's copy of its report in the register only where every run record in the register reads and none names that copy, and a resume stops where the report and the register copy are both gone. The command's prerequisites are checked before the run folder opens, and a stop keeps the scan folder its resume records.
- **`.claude/rules/security-workflows.md`** lists the third script and the command's order.
- **Pages.** The scan page says what a resume reuses, redoes and asks.

### Known limits

- Claude Security's scan and its patches are its own runs, which no session resumes: work cut off inside either is done again.
- A run you never resume keeps its copy of the report in the register, since the 30-day removal of old run folders never touches the specs repository; it stays there, unrecorded, until an `--import` of the same report records it, or you remove it.
- On a resumed run the specs-repo preflight may name a maintenance proposal an earlier session applied in its dirty-tree notice, an advisory.
- The command saves no agent result, its plugin shipping no agent.

## [0.12.8] — 2026-11-18

A page LADDER-ORDER batch 4 left open, and a slice whose `brd-link.md` names no `parent:`. **What changes for you.** On such a slice — one on which `product-workflows` 3.86.0 stops every command that would read through that line — `/scan` no longer writes the architect's `/product-workflows:create-ard` follow-up into the slice, or names a run beside the report's sentence: it prints the line `workflows-core` 1.98.1's `phase-handoff` §4.4 prints there, saying the line is missing and to restore it or report it. Update with `workflows-core` 1.98.1 (`.claude/rules/plugin-updates-coupling.md`, its 1.98.1 bullet).

### Fixed

- **A slice whose `brd-link.md` names no `parent:`.** The PRD key `/scan` passes for the architect's follow-up, and its next step's first missing document, read a slice's ledger tests as the rung does but had no case for this state, so on such a slice whose `prd.md` was on the default branch the run wrote a follow-up naming `/product-workflows:create-ard`, or named `/product-workflows:specify`, each a run that stops there. The slice now passes no PRD key, the follow-up stays a sentence in the report, and the line the rung prints there stands beside it and in place of the run the next step would name. The scan page and the pages that describe the follow-up say the same.
- **The scan page's follow-up for the product architect.** It said what follows the sentence for the PA — a line on a slice that fails its ledger tests, or on a PRD written and not yet merged — without the case the command makes first: on a specs tree that is a git repository whose default branch does not exist, nothing is read and no line follows the sentence. The page now says so.

## [0.12.7] — 2026-11-17

LADDER-ORDER batch 4, the BRD route. **What changes for you.** `product-workflows` 3.85.0's `/create-ard` and `/specify` stop on a BRD-route slice that fails the slice's ledger tests — a claimed row still `unallocated`, or none `covered-here` — whatever its `prd.md`'s state. So the scan no longer leaves the product architect's follow-up line in the folder of such a slice, and its next step no longer offers `/product-workflows:create-ard` or `/product-workflows:specify` as a run to take for it: after the architect's sentence, which leaves the key for you to fill, it names what `workflows-core` 1.98.0's `phase-handoff` §4.4 *The first missing document* names at its `prd.md` rung. The register, `register.py` and what the scan records are unchanged. Update with `workflows-core` 1.98.0, whose rung the scan reads; `product-workflows` 3.85.0, `dev-workflows` 4.70.3 and `docs-workflows` 1.43.1 are released with them.

### Changed

- **The PRD test for the product architect's line** (7.2). A BRD-route slice — a candidate folder carrying a `brd-link.md` — passes only where its ledger tests pass, read as §4.4's rung reads them for an offer of `/create-ard`. Where they fail, no `--prd-key` is passed, so `weakness-classes` gives the architect's follow-up as a sentence for the report and no line goes into that slice's `follow-ups.md`.
- **The next step for the product architect.** After each sentence for the architect, where the candidate folder is a slice whose ledger tests fail, the report prints `<PRD> is a BRD-route slice that does not pass the slice's ledger tests, and /product-workflows:create-ard stops on those first:` and what the failing outcome names — that alone, in place of the `prd.md` landing it prints for a PRD not yet on the default branch.
- **The next step after findings went to fix**, where the unit `/dev-workflows:implement <KEY>` would build is on a slice whose ledger tests fail, names what the failing outcome names — that alone, in place of the `prd.md` landing or the `/product-workflows:specify` run it named there: the run it names, typed out with its key; no command, saying why none applies; or, for a `coverage-ledger.md` missing or unreadable while `claims:` names rows, that file by path and `/product-workflows:prd-ground <SLICE-KEY>`, saying that it stops there by design.
- **Pages.** The scan page says all three; it, the workflow page, *Roles and phases*, the security register page and the session feedback page say where the architect's line lands — the folder that holds the PRD on the specs repository's default branch, on a slice only where it passes the slice's ledger tests, and otherwise the report.

## [0.12.6] — 2026-11-16

Docs only: SEC-G2 D. The roles page says what `dev-workflows` 4.69.0's `/conformance` checks of a threat model before the scan, and what it leaves to the scan. It describes that release, and needs nothing of the other plugins' releases, nor they of it.

### Changed

- **Roles and phases.** The Security Engineer's *Reviews a threat model in its ARD's pull request* gains: `/dev-workflows:conformance` traces each mitigation to the code — each Rule of a design's threat review and each architecture decision a threat's `Mitigated by` names — on the Epic's branch before the scan, and again on the PRD once every Epic has merged, and records where each threat stands, accepting no risk. It confirms that a mitigation's lines exist and, where the mitigation is a check, that code calls it — never that the attack fails: what the code still lets through is the scan's to find. `/security-workflows:scan` itself changes in nothing, and still reads no threat model.

## [0.12.5] — 2026-11-15

LADDER-ORDER batch 2: `/security-workflows:scan` names `/dev-workflows:implement <KEY>` only where that run can go on, since `dev-workflows` 4.68.0's keyed `/implement` stops where the unit's `specification.md` or `design.md` is not on the specs repository's default branch; and the PRD test of its line for the product architect reads `prd.md` from that branch. Update with `workflows-core` 1.94.0, whose `phase-handoff` §4.4 *The first missing document* and `next-phase-offer` *`/dev-workflows:implement` precondition* the next step cites; `dev-workflows` 4.68.0 and `product-workflows` 3.83.1 are released with it. The register, `register.py` and what the scan records are unchanged.

### Changed

- **The next step after findings went to fix, with a key** (Phase 7's `### Next step`) names `/dev-workflows:implement <KEY>` only where the unit it builds has its `specification.md` and `design.md` on the specs repository's default branch — in the unit's folder, on a specs tree that is no git repository. Otherwise it names, in its place, what the unit's first missing document needs — on a PRD's key with Epic folders, each Epic's, on a line of its own beginning with its key: a document written and not merged with its path, its state and the commands that land it, each on a line of its own, then the pull request to open and merge, and that re-running its producing command would write a second one; one written nowhere with the command that writes it — on a multi-component PRD with no Epic folder, for a missing `design.md`, `/product-workflows:epics <PRD>` first, with `/dev-workflows:design <PRD>` answered *Design across components anyway* as the alternative, as `phase-handoff` §4.4 names it there; and says that the follow-ups wait in the unit's `follow-ups.md` for the `/implement` run that builds it. Where the specs repository has no default branch to read, it says so and names the commands that give it one, in place of either, and the line after the architect's sentences names no landing. With a repository path the next step is unchanged.
- **`SECURITY_BRANCH_MISSING`** says that the `/dev-workflows:implement <KEY>` re-run it names needs the unit's `specification.md` and `design.md` on the specs repository's default branch.
- **Pages.** The scan page says both, and that the PRD for the product architect's line is read from the default branch.

### Fixed

- **The line for the product architect names a `/product-workflows:create-ard` run that can go on.** Its PRD test — which folder's PRD key is passed to `weakness-classes`, so that the line goes into that PRD folder's `follow-ups.md` — read the candidate folder's `prd.md` from the working tree, so a PRD written and not yet on the default branch passed it, and the line named `/product-workflows:create-ard <PRD-KEY>`, which stops on that PRD. The test now reads `prd.md` as the specs repository's default branch holds it (`git show <specs-default-ref>:…`; the folder's own file on a specs tree that is no git repository). Where that branch does not hold it, no PRD key is passed, and the same follow-up is the report's sentence for the architect, as for a slice whose PRD is not written yet; where the candidate folder holds a `prd.md` that branch lacks — in the folder or on a plugin branch — a line after the sentences says `/product-workflows:create-ard` stops until it is there, and prints its landing.

## [0.12.4] — 2026-11-15

Docs only: SEC-G2 C. The roles page says what a design's threat review puts in front of the Security Engineer. It describes `dev-workflows` 4.67.0's `/design`, and needs nothing of the other plugins' releases, nor they of it.

### Changed

- **Roles and phases.** The Security Engineer's *Reviews a threat model in its ARD's pull request* gains what follows from a design: where the Dev takes `/dev-workflows:design`'s optional threat review, the design's pull request names each threat the Dev returned to the architect, and the design's `## Threat review` records how each threat deferred to design that lands on it, and is not stale, was answered. `/security-workflows:scan` still reads none of it.

## [0.12.3] — 2026-11-15

`/scan` takes a unit's branch from the block `implementation-format` §5 names latest: batch B41. Update with `workflows-core` 1.91.1.

### Fixed

- **The change scan's branch comes from the latest block by `workflows-core:implementation-format` §5's *Latest, earlier and earliest*** — by instant where a block carries one — never by its place in the file alone.

## [0.12.2] — 2026-11-14

`/security-workflows:scan` never lists or names a branch whose name holds characters outside the safe class: batch B40. Update with `workflows-core` 1.90.2.

### Fixed

- **The `session/*` branches the reserve copy lists skip one outside `workflows-core:specs-repo-git` §3.2's safe class**, before `ls-tree` or `show` names it, and the stop on a refused switch names such a checkout branch as `a branch whose name is outside the safe class`.

## [0.12.1] — 2026-11-14

Docs only: SEC-G2 B. The roles page says the Security Engineer reviews a threat model in its ARD's pull request. It describes `product-workflows` 3.81.0's `/create-ard`, and needs nothing of the other plugins' releases, nor they of it.

### Changed

- **Roles and phases.** The Security Engineer's role gains *Reviews a threat model in its ARD's pull request*: where a product architect adds one with `/product-workflows:create-ard`, `threat-model.md` rides in that pull request, whose description names each risk accepted, with its owner and review date, and the Security Engineer checks every threat's disposition and each risk the architect alone records. `/security-workflows:scan` reads none of it.

## [0.12.0] — 2026-11-14

SEC-G1, the architecture feedback loop: `/security-workflows:scan` raises a follow-up for the product architect (PA) where the risks a run accepts recur in one **weakness class** of the repository's register — one CWE — and no team decision for the repository prevents it, and a review-due row at triage names the team decision that now prevents its class. The scan reads the classes through `workflows-core`'s new `weakness-classes` skill, which hands it counts and checked values, never a finding's text. Update with `workflows-core` 1.87.0, which carries the skill, its script, the line's exact copy and the follow-up rules the scan cites; `product-workflows` 3.80.0 and `dev-workflows` 4.66.0 are released with it. `register.py` is unchanged, and no plugin comes to depend on this one; beside it, `/product-workflows:create-ard`, `/product-workflows:specify`, `/product-workflows:update-spec`, `/dev-workflows:design` and `/product-workflows:promote-decisions` now read the classes the registers hold.

### Added

- **The line for the PA.** On a run that committed its decisions and recorded at least one accepted risk, the scan reads the weakness classes of the scanned repository's register for the findings it accepted, named by their origins, never by their numbers, which can move. Where such a finding's class holds risks accepted in two or more runs — one run that accepts two being one judgement — and no team decision for the repository prevents it — a record `/product-workflows:harvest-decisions` keeps of an `[AD#N]` whose Prevents names the CWE — the script prints one line: run `/product-workflows:create-ard <PRD-KEY>` to record an `[AD#N]` whose Prevents names the CWE, built from the CWE and its link, the repository's slug, the register's path, the counts and the PRD key. The PRD is the one whose folder — the Epic's parent on an Epic run, else the folder the key names — holds a `prd.md` whose frontmatter says `kind: prd`, read from the file and never from a folder's name, its prefix or the kind it asserts. The line is written into that folder's `follow-ups.md` after the report, behind the same preview as the run's other follow-ups, exactly as the script printed it; an open line for the same PRD, CWE and register stands for it, so a re-run writes it once, while a ticked one does not; and leaving it out at the preview records nothing and returns no finding to `fix`, so the class's next accepted risk raises it again. Where no folder holds the PRD — a run on a repository path, a BRD folder, or a slice whose PRD is not written yet — the same follow-up is a sentence in the report's `### Next step`.
- **A review-due row names the decision that prevents its class.** Where the triage holds a review-due row, the run first reads the classes for those rows' findings alone, and a row whose class a team decision for the repository prevents shows `prevented by <id>` wherever the triage shows it, so accepting the risk again is a choice made against that decision, in the open. Its suggested decision is unchanged.
- **The report's `Weakness classes:` line** lists each PA line pending the preview and each sentence for the PA, or `none`, or `not read — <why>`, and, where the review-due read failed, `review-due rows not annotated — <why>`. On an Epic run that wrote a PA line, the follow-ups output names both files written.

### Changed

- **What reaches the skill.** A finding's origin is text the scanner wrote, so the scan writes into the call only an origin, slug or PRD key made of letters, digits and `.`, `_`, `:`, `/`, `@`, `+`, `=` and `-`, holding no quote or whitespace and not opening with `-`, and tests the origins with a command that reads them from the run's own files, so no origin is ever written into a shell command. An origin that fails is left out, and its class waits for the next accepted risk of that class; a slug that fails makes neither read. A read that fails changes nothing in the run: no line is raised, no row is annotated, and the report says so.
- **The invariants.** `register.py commit` builds each finding's follow-up and prompt line, and `weakness-classes.py` the PA line and sentence, each from structured fields only.
- **Pages.** The command page, the workflow, roles and phases, session feedback, README and Security register pages describe the line for the PA, the review-due note and the scan's reads; the README names `product-workflows` as the second plugin whose output the scan reads without depending on it; the Security register page gains *What the registers feed*, the four uses the registers now have; the derived files are still never read back as the register's state, save a Security Engineer's *Confirm*, while `workflows-core`'s read-only script reads `register.json` without changing it; and the workflow page names the JSON file each read leaves in the scratchpad.

## [0.11.3] — 2026-11-12

The scan's switch onto a branch only `origin` has no longer half-moves a checkout whose `.git/config` cannot be written. Needs nothing of the other plugins' releases.

### Fixed

- **`/security-workflows:scan`'s *Switch* onto a branch only `origin` has let git create it by implicit tracking.** It ran `git switch --track origin/<branch>`, whose upstream write, where `.git/config` cannot be written — a hardened container that mounts it read-only — comes after git has created the branch and moved the index and the working tree onto it, so the switch exited 1 with HEAD where it was, and the scan reported a refused switch over a staged reversal of HEAD's branch. It now makes the branch with `git switch --no-track -c <branch> origin/<branch>`, with no configuration write, then sets its upstream best-effort with `git branch --set-upstream-to=origin/<branch> <branch>`, whose failure moves nothing and stops nothing. The command page, which describes the switch without naming its git command, stays as it was.

## [0.11.2] — 2026-11-12

`/security-workflows:scan` handles a Mythos session. Needs nothing of the other plugins' releases.

### Fixed

- **A scan on a Mythos session matched none of Phase 0's model cases** — Opus, Sonnet or lower, Fable — so what it asked was left to the running agent. On Mythos it now asks nothing, as on Fable, since the user chose the model and so approved its cost, and Phase 3 asks its one confirmation. The scan never escalates to Fable or Mythos. The command page, the getting-started page and the rules say so.

## [0.11.1] — 2026-11-10

Docs only: GIT-G1 Part 2, batch 2a. Needs nothing from the other plugins' releases to run; the two pages describe `workflows-core` 1.82.0.

### Fixed

- **The workflow page names the run's state record among what a scan writes under `~/.claude/`**: the file under `~/.claude/dev-workflows/specs-git/` that `workflows-core` 1.82.0's preflight writes and its terminal commit step removes once it has finished, or, where it did not, a start in a later session removes after seven days. The page listed what a run writes there and ended "Nowhere else.", which the record made false.
- **The environment page** says that a run also compares its environment at its terminal commit — `$SPECS_PATH`'s real path and its `origin` — where the record its start made stands, as `workflows-core` 1.82.0 does.

## [0.11.0] — 2026-11-09

Needs nothing from the other plugins' releases.

### Fixed

- **`/scan`'s report line *False positives decided* carries the evidence line (LC29).** Each finding recorded false-positive appears under its `[SEC#n]` with the evidence `<path>:<line>` at its commit and the line quoted as code, as read by the check's `git show`; a cited line in another file, or more than 10 lines from the finding's, says so. The page says the same.

## [0.10.11] — 2026-11-08

Docs only: follow-up to batches B33 and B34. Needs nothing from the other plugins' releases.

### Fixed

- **Getting started and the environment page name `GIT_USER_INITIALS`.** The plugin reads only `SPECS_PATH` itself, but where the specs repository takes no direct push, `workflows-core` names your session branch from `GIT_USER_INITIALS`, and with no identifier a run commits none of its session files; the pages said one variable was all there was.

## [0.10.10] — 2026-11-08

User pages only: batch B35. Update with `workflows-core` 1.78.14.

### Fixed

- **Session feedback, follow-ups and resume: a scan on a repository path files its feedback per repository.** It goes to `security/<repo-slug>/dev-workflows/feedback/<date>.md`, beside the register and the run's cost entry. The page said it went unfiled to `dev-workflows-feedback/`, which `workflows-core` 1.78.14 no longer does.
- **Security register: the layout lists that feedback folder** beside the cost folder, outside the register.

## [0.10.9] — 2026-11-08

User pages only: batch B33. Needs nothing from the other plugins' releases.

### Fixed

- **New Session feedback page**: where `/security-workflows:scan`'s feedback lands, what `--skip-feedback` keeps, where its follow-ups go, and its resume pointer. The scan page's tail links it; the index and the README list it.

## [0.10.8] — 2026-11-07

User pages only: batch B32, the family's entry points. Needs nothing from the other plugins' releases.

### Fixed

- **The getting-started page has an "Install the status line" section**: what it adds, the status-line cross-check it enables for a scan's cost entry, and the qualified form to type.

## [0.10.7] — 2026-11-07

User pages only: batch B31, the links a reader navigates by. Needs nothing from the other plugins' releases.

### Fixed

- The README links this plugin's own getting-started page for install and prerequisites, and the getting-started page links the repository README's prerequisites and its skill-listing step by the repository's URL: a relative link out of the plugin breaks in the installed copy.
- The Roles and phases page links `/security-workflows:scan`'s page.

## [0.10.6] — 2026-11-07

User pages only, a second pass on batch B30 laid on the first. Needs nothing from the other plugins' releases.

### Fixed
- **The pages drop the internal names the first pass left**: `specs_git: blocked` and `misrooted`, phase step numbers and the register's field names (`reserved_moves`, `held_by`) are said in plain words on Session cost, Environment, Roles and phases and the register page, and Session cost states the role rule once.
- **`/security-workflows:scan`'s page** says a change scan looks up its branch's state, without the entry point's name.

## [0.10.5] — 2026-11-07

User pages only, batch B30. Needs nothing from the other plugins' releases.

### Fixed
- **The user pages speak to users.** No page carries a `§` section citation or a bare reference citation; the scan page's `choices:` arrays read as prose options; the Environment page drops the inventory-check internals; Roles and phases and Session cost say what the run records in plain words rather than in the cost reference's field names.
- **Session cost defines a *ceded* run once**, under *Ceded runs*.

## [0.10.4] — 2026-11-04

Needs nothing from the other plugins' releases.

### Fixed
- **`scripts/bounded.py` reports a command's own exit code after a signal passed on to it**, as GNU timeout does: a command that catches the SIGTERM, SIGHUP or SIGINT `bounded.py` passes on and exits by itself now returns its own code, where `bounded.py` used to return 128 + N whatever the command did. A command the signal ends still returns 128 + N, and one that ignores it, which `bounded.py` kills two seconds later, now returns 137 (128 + 9), as under GNU `timeout -k`, where it too used to return 128 + N. A new selftest case traps the signal and exits 5. The same fix as `workflows-core` 1.78.5's copy, which every plugin ships byte for byte.

## [0.10.3] — 2026-11-04

Needs nothing from the other plugins' releases.

### Fixed
- **`scripts/bounded.py` can no longer hang when a signal reaches it**: the same fix as `workflows-core` 1.78.4's copy, which every plugin ships byte for byte. Its signal handler raised an exception, which could leave `subprocess`'s wait lock held and the final wait blocked for good. It now records the signal and the run loop acts on it, and a signal that arrives while the command is starting is passed on once it has started.

## [0.10.2] — 2026-11-04

The fix from the live checks of 2026-10-29 that reaches `/scan` (to-fix LC12). Independent of the other plugins' releases.

### Fixed
- `/scan --triage`: a false positive's evidence line is shown in a step of its own — the quoted line and the finding's `file:line` in the next question's text, or in the reply where no question follows — never only in a command's output; two live runs had shown it nowhere else. The move check is printed verbatim, its "or each replay that brings `origin`'s records in" kept.

## [0.10.1] — 2026-11-03

Batch B28: DQP-B8.

### Fixed
- **Example keys**: the getting-started and `/security-workflows:scan` pages use `ACME-77-01`, the family's example Epic key (the first Epic of PRD `ACME-77`), in place of `ACME-7-01`.

## [0.10.0] — 2026-10-30

Take with `workflows-core` 1.71.0 — to-fix D18, D24 and D26.

### Added
- **`/security-workflows:scan` runs `workflows-core:phase-handoff`'s `branch-check`** on a unit's folder, after the preflight and the resolution, with no prefix: a plugin branch behind the default branch under the folder's root stops the run before it records anything (D24). A repository path resolves no folder and skips it.

### Changed
- `/security-workflows:scan`'s *Ending early* names the stop `branch-check` makes; the docs pages say where it checks its branch, and the environment page what a resumed conversation in another container writes.

## [0.9.0] — 2026-10-29

Needs nothing newer than `workflows-core` 1.69.0 — to-fix D30.

### Fixed
- **`/security-workflows:scan`'s Documentation and Instructions agents propose, and write nothing** (D30). Step 7.6's agents, told the project root is `$SPECS_PATH`, edited any internal documentation index in the specs repository that lists security registers or per-repository records, its `CLAUDE.md` and `~/.claude/CLAUDE.md` — none of which the security shape of `specs-repo-git` §2.1 stages, so no run ever committed them, while the step said the terminal `commit-artifacts` did: each edit sat uncommitted, firing §3.3's G1 advisory on every later run, and a `~/.claude/` edit landed unreviewed. The run hands nothing off by pull request, so it now takes the shape `/docs-workflows:document`'s keyed mode takes in its Phase 8.6: each agent returns `{file, anchor, replacement, reason}`, and after the register commit and the follow-ups, before the cost entry, the run refuses a proposal outside its agent's set — for Agent 1, an existing file in `$SPECS_PATH` that is none of the family's artifacts, lies under none of §2.1's shapes (the register's own files among them, which `register.py` alone writes), is no `CLAUDE.md` and is named by no row of `phase-handoff` §4.0's register of declared artifacts, matched by path — `architecture/**` and a BRD folder's bundle and sent-package files among them; for Agent 3, the specs repository's or the global `CLAUDE.md` — and, where any proposal is left, puts the rest to the operator (*Skip — report only*, *Apply all*, *Choose per proposal*) in a question that says what applying costs, and applies only those accepted, re-dispatching the agent with its own proposal. An applied edit is left uncommitted and named in the step's output with the `git -C "<SPECS_PATH>"` `add` and `commit` commands that commit it; until it is committed or removed, every later preflight ends at G1's advisory and skips its leftover flush and branch settle. One to `~/.claude/CLAUDE.md` is named as applied outside every repository. The proposals come before the terminal commit, which stages §2.1's shapes alone and so never carries one, keeping `commit-artifacts` the run's last action.
- **The Knowledge base agent writes only under `~/.claude/memory/`**: the project root's `.claude/memory/` was the specs repository's, where no commit of the run reached it. A project-specific entry is proposed in the step's output instead.
- Step 7.6's closing line says what the terminal commit carries — the feedback and the follow-ups — and what it does not, and its heading names the proposals; the docs page's tail, its phase table and diagram name the proposals step. The workflow page's *Where the command writes* no longer calls every `$SPECS_PATH` write bookkeeping, and names what the run writes under `~/.claude/` and in its scratch directory before saying *Nowhere else*; the getting-started page says the maintenance agents write nothing on their own in the specs repository.

## [0.8.0] — 2026-10-29

Needs nothing newer than `workflows-core` 1.69.0 — to-fix D28.

### Added
- **`/security-workflows:scan` takes an `@<path>` address to a unit's folder**, the way through `resolve-address`'s `ambiguous` stop, which names `@<path>`: a key was read with `read-key`, which reads no path. An `@` token naming an existing folder under `$SPECS_PATH/specifications/` is now a key run in every respect, its key read off the folder's carrier and the token handed to `resolve-address` as typed; it is classified before the rule that an existing directory is a repository path, and with `$SPECS_PATH` unset the run asks for it first. An `@` token is never a repository path. The post-scan `--import` line prints the `@<path>` as typed where the run was given one, since its key may match more than one folder.

## [0.7.0] — 2026-10-28

**Update `workflows-core` to 1.67.0 with this release**: its `specs-repo-git` reads the `register_rebuild` input this release's scan passes, and replays a rejected push. Fixes to-fix LC11 (live checks of 2026-10-26, run 6).

### Changed
- **A scan whose closing push is rejected because another clone pushed first settles it itself**, outside session-branch mode. Phase 0's `specs-preflight` and 7.6's `commit-artifacts` — and the one *Ending early* runs — pass `register_rebuild: ${CLAUDE_PLUGIN_ROOT}/scripts/register.py`, so `workflows-core:specs-repo-git` §4 step 6's replay takes `origin`'s commits in, rebuilds `register.json` and `register.md` from both sides' run records where both sides changed the register, keeps both sides' blocks in a unit's `_security.md` and both sides' lines in its `follow-ups.md`, and pushes, with nothing for you to run. In run 6 the run printed `pull --rebase`, the push and the `register.py rebuild` lines instead, and the only conflicts were the two register files.
- **The renumbering a replay's rebuild makes is reported in the `Specs repo:` line**, each move `[SEC#<from>] → [SEC#<to>]` with its origin and whose number it was, and nothing more is printed for it: no record holds such a move, so the next run that records in the register reports it again, with the follow-up lines that cite the old number. The check under each move in the report's `### Register` also runs after each replay that brings `origin`'s records in, not only after each pull.
- **The settle line follows only the *push rejected* row that advises `git pull --rebase --no-autostash`** — printed where the replay refused or could not run, so nothing moved — where the commit holds a file of the register, as before. The row no longer advises `--autostash`.
- The command page and the security register page describe the replay, its report of the moves, and the settle line's narrower place.

## [0.6.0] — 2026-10-27

Take with `workflows-core` 1.65.0, whose `implementation-format` §5 adds the left-behind case this release's change scan names (to-fix C10).

### Changed
- A change scan's `### Scope` says that the tip conflicts and `origin/<branch>` is gone, so the merge state rests on the commit subject alone, where `unit-branch`'s merged test passed in the subject leg's left-behind case — beside its existing *tip not compared* line for an older git or a comparison that compared nothing.

## [0.5.0] — 2026-10-27

**Update `workflows-core` to 1.60.0 with this release**: its `security-register-format` §2 states the `reserved_moves` key this release's `register.py plan` prints. Fixes to-fix LC10 (live checks of 2026-10-26), and LC6's instance in this command.

### Fixed
- **A move a reserved record's merge will make is reported before the push.** `register.py plan --reserve-dir` numbered new findings past the run records other branches hold, but its `origins` and `renumbered` stay the checkout's, so it never said that a reserved record sorting earlier would move one of the checkout's own findings, while 7.1 said "a reserved record can renumber an existing finding" and ran `register.py rebase` for it, which had nothing to move. In run 6 a reserved record gave `[SEC#1]` to another finding, `plan` printed `"renumbered": []`, and the report named the move only from a dry rebuild no step asks for; on a *Fix* answer the follow-up line would have cited `[SEC#1]`, which after the merge is the other finding. `plan` now lists each such move as `reserved_moves`, `{origin, from, to, run, held_by}` — from the checkout's number to the number once the records merge, numbered with the record this run's `commit` writes, which holds the checkout's moves no record holds yet and sorts last, so a finding that walked keeps its number unless a reserved record published it first; `run` the reserved record the move waits on: the one that takes the old number from another finding, else the earliest-sorting one that gives the moved finding its new number (moving one of its allocations off the old one, else publishing the new one), else the earliest-sorting one that publishes any number for it, else `null`; and `held_by` the reserved record that already holds the move in its own `renumbered`, so that no run will ever report it, as `workflows-core:security-register-format` §2 states — and leaves the checkout's own numbering as it was, so the answers keep their numbers. 7.1 says its `rebase` moves an answer only where the checkout itself gained a record, as on 7.2's `REGISTER_MOVED` path, and the report's `### Register` names each such move on a new *Moves on merge* line, provisional, once the record it waits on merges, with each line this run built that cites the old number — and the older lines that cite it, where `held_by` names a record — or, on a run that records nothing, its last plan's moves, with no line of its own to correct. No line is corrected on the plan's word, since the new number holds only once every reserved record has merged: under each move the report gives a check to run after each pull into the specs checkout, `register.py rebuild`, which now also prints `numbers`, every origin's `[SEC#n]`, another name for a finding included; it says whether the first run that records reports the move with its lines, or the move is held and each line is corrected by hand, and it stops once the record the move waits on and the `held_by` record, where it names one, are both in `runs/` and the finding stands under the new number or a run that records has run since both arrived — where `run` is `null`, once the finding stands under the new number or a run that records has run since this one (to-fix LC10, live checks of 2026-10-26).
- **The false positive's evidence line is shown where the person reads it.** Phase 5 step 5 said to show the cited line, and in run 6 it appeared only in a command's output and the run's thinking; it now goes in the text of the reply before the next question, or in that question's own text (to-fix LC6, its `/security-workflows:scan` instance).
- **A possibly-same question with more than three candidates names the others in its own text**, after `Not shown as an option:`, never only in the prose printed before it, as `workflows-core:next-phase-offer`'s *overflow rule* now says; the command's restatement of the rule said only that the prose lists them.
- **Every question that approves or acts on a set the run produced names it where the dialog shows it**, as `workflows-core:epic-picker` *The cap* says. Phase 5's batch — *Accept the suggestions* records `fix` and `fixed` across the rows, and *Decide each row* or *Decide all later* acts on every one — named its rows only in the preview table printed before the prompt; its question now lists each row, `[SEC#n]` or `new`, severity, CWE, `file:line` and suggested decision, never a title, which stays under *Scan output*. Phase 0's *Remove them* names each idle worktree's path and the report folder it holds in its `description`; Phase 3's *Start the scan* question carries the repository, commit, kind, scope and effort; Phase 4's *Record as they are* question names the three results files it copies unchecked.

## [0.4.0] — 2026-10-26

**Update `workflows-core` to 1.47.0 with this release**: its `security-register-format` states the checks and the follow-up clause `register.py` now applies. Fixes batch B04 of the 2026-10-26 review (`docs/superpowers/reviews/2026-10-26-fix-batches.md`).

### Fixed
- **A moved register never puts an answer on another finding.** On `REGISTER_MOVED` the run re-planned and committed the same decisions file, whose `id:<n>` and `matches[].id` are the numbers the person saw; where the records that moved the register renumbered an existing finding, the answer landed on whichever finding now held that number. Phase 5 keeps the plan the person answered as `answered-plan.json`, `register.py commit --answered-plan` translates every number through that plan's origins, and the new `register.py rebase` moves the decisions file to a re-plan's numbering — after 7.1's re-plan for reservations as after 7.2's `REGISTER_MOVED` — and the re-plan becomes the answered plan, so a row asked again is answered in the numbering it is shown in (SEC-B1).
- **`register.py commit` refuses what no person decides**: `fixing` or `reopened`, `fixed` on a finding the plan does not propose closed, and, in a `dev` run, a closure marked `via: moved` — checked on the `commit` subcommand, the path the command takes (SEC-B2) — and an empty `--by`; the run asks for the name where the specs repository has no `user.name` (SEC-B3).
- **Phase 3 finds the report in the session's working directory too**, where the session is open in a subdirectory of the repository: Claude Security makes the report folder with a relative path (SEC-B4; from the recipes, not yet from a live run).
- The roles page says a fix nobody queued is offered again unless the scan closes it **or proposes it fixed** (SEC-B5); the workflow diagram draws `/dev-workflows:conformance` as a node, before the scan and as the PE's PRD check after the merge (DQD-B9).

### Added
- **A follow-up line says when its patch was verified on review only**, where the patch's own record in Claude Security's `patches.jsonl` says `untested: true` — a boolean read, written as a fixed clause, never text (SEC-G5).
- **False-positive evidence is shown beside the finding's own `file:line`**, with one plain sentence where the cited line is in another file or more than 10 lines away — a fact about the two locations, never a verdict (SEC-G4).

## [0.3.0] — 2026-10-24

Needs `workflows-core` 1.45.0: its next step after a change scan names the remaining Epics by key in the ARD's landing order, citing `next-phase-offer`'s *The remaining Epics are named*, which 1.44.0 does not have, while 1.44.0's lane line for this command writes "the remaining Epics" bare, after this Epic's merge — two instructions that disagree. It no longer names a worktree it failed to remove in the resume pointer, which needs nothing of 1.45.0; the reverse pairing is the one that disagrees, since 1.45.0's `session-hygiene` §1 never writes into the pointer a path outside every repository the pointer's readers share, where 0.2.0's `/security-workflows:scan` names that worktree — so take this release with 1.45.0. Its Security Engineer offers name their register's slug beside the repository path, which 1.45.0's §1 reads to settle such an offer a resume pointer carries, and which 1.44.0's §1, overwriting the pointer outright, never read; beside 0.2.0, whose offers name none, 1.45.0's §1 carries such an offer until a run on a machine where its path is that repository derives the slug. Its question-rules step requests `escalation-rules core`, which 1.44.0 serves too.

### Changed
- **`/security-workflows:scan` loads the question rules before its first question.** Its step 1 carries a **Load the question rules.** step — `Skill(skill: "workflows-core:reference", args: "escalation-rules core")`, §0's array shape, choice lists presented verbatim, the `(Recommended)` marker and a selection that carries no text, about 9.9k characters — after its run flags are stripped. Its citation of that part sat inside its **Rule: Ask, don't guess.** statement, which a run reads as a source note: in lean context part 1's live run of the command, as before part 1, the run asked its questions without ever loading it. The citation stays where it was.

### Fixed
- **`/security-workflows:scan`'s next step after a change scan names the remaining Epics.** Where no finding went to fix, it said to take this Epic's pull request through review and merge and *then* finish "the remaining Epics" — and a run, copying that, told the Dev to merge the storefront Epic before the ratings Epic it consumes, which the ARD's landing order puts first and which was unmerged. It now names each other Epic of the PRD by key, with the state the run can see and its next step, ordered with this Epic's pull request by the ARD's landing order, as `workflows-core:next-phase-offer`'s *The remaining Epics are named* says; the command page says so.
- **`/security-workflows:scan` names a worktree it failed to remove in its report and its feedback, never in the resume pointer.** Where Phase 7.4's removal fails, the report's `### Scope` names the worktree's path on a new *Worktree left* line — the stop message does, on a run that ends early — and, where the tail runs, so does Agent 4's *Key events*, the session-maintenance agent's handoff; 0.2.0 also named it in the pointer's *Carry-forward decisions* line. The pointer is pushed and shared, while a temporary worktree belongs to one machine, so a run on another machine could not tell its removal from its absence: `workflows-core` 1.45.0's `session-hygiene` §1 writes no path outside every repository the pointer's readers share, and settles at once the worktree item an older `/scan` wrote. The next run's Phase 0 step 7 still finds the worktree by its prefix and offers to remove it once it is idle.
- **`/security-workflows:scan`'s Security Engineer offers name their register.** `/security-workflows:scan <repo-path> --verify-fixes` and `--triage` in the report's `### Next step`, and in the resume pointer that takes them from it, name `security/<repo-slug>/` beside the path. A key run's pointer carries such an offer until the Security Engineer runs it — where that run records in the register and its record reaches the specs checkout of a later run; one that records nothing, or whose record is still on another clone or on a session branch whose pull request has not merged, leaves the offer carried — and `workflows-core` 1.45.0's `session-hygiene` §1 settles it only by a Security Engineer run record of the offer's own mode in that register — `role` `sec`, and `kind` `verify` for `--verify-fixes` or `triage` for `--triage` — so neither the Dev's next change scan of the unit nor a run of the other mode settles a pending offer, and it reads the slug from the item: `<repo-path>` is the writing machine's path to the repository, and the pointer is shared across machines, so on one where the path is no repository a run could not derive the slug from it, and the item would never settle there. The record settles the offer where it is later than the offer's waiting datetime, which §1 keeps beside a carried item for as long as it carries it, so a record that reaches the checkout only after a later run wrote its pointer still settles it. An offer that names none — one 0.2.0 wrote — §1 carries until a run on a machine where its path is that repository derives the slug as this command does. The command page says why the offers name it.

## [0.2.0] — 2026-10-22

Needs `workflows-core` 1.44.0, whose `reference` loader serves the parts of `escalation-rules`, `next-phase-offer` and `session-hygiene` that `/security-workflows:scan` requests, from the generated files under `reference-parts/`; an older loader reads a part's name as an entry point of the whole reference, which no heading names as one, and may run a section whose heading merely contains that word.

### Changed
- **`/security-workflows:scan` loads the rulebooks it cites by part.** It carries, after its **Core references.** paragraph, the paragraph saying that `escalation-rules`, `finding-triage`, `next-phase-offer` and `session-hygiene` load by part: a citation of one names a rule, and before applying it the run loads the part that holds it — the part the reference's rule index names — unless that part is already in the conversation word for word, never guessing a part's name: until the run holds the index, which every part carries, it loads the index first; a citation that names no rule the index holds loads the whole reference; and no rule of these is applied from memory. Each step then requests the part it applies, each figure the part's own size: `escalation-rules`' `core` for §0, about 9.9k characters; `next-phase-offer`'s `overflow` for Phase 5's possibly-same picker, about 4.6k, and its `dev` lane for the report's `### Next step`, about 21.3k; and `session-hygiene`'s `resume-pointer` for the resume pointer, about 6.7k. Its report template, its Invariants and the sentence that requests the `dev` lane name the *Dev — build, verify & deliver* lane they follow.

## [0.1.1] — 2026-10-19

### Changed
- **The knowledge-base maintenance agent writes one entry per lesson**, each titled by its own lesson and appended to the most fitting existing file, where it appended one entry. Before, a live `/dev-workflows:implement` run's agent, under the brief this one condenses, wrote four lessons into one entry under a heading that named three.

## [0.1.0] — 2026-10-17

Install it with `claude plugin install security-workflows@shipwright` — in a script that runs before any interactive Claude Code session has registered Anthropic's official marketplace, such as a container launcher or CI, after `claude plugin marketplace add anthropics/claude-plugins-official`, without which Claude Security is not installed and the plugin cannot load. Needs `workflows-core` 1.42.0, which carries the register format, `unit-branch`, the `/scan` cost row and the `[SEC#n]` match of `followup-emission` §5 this plugin relies on. The plugin hands its fixes to `dev-workflows` 4.28.0's `/implement`, which continues on the Epic's branch and starts from the scan's patch.

### Added — the family's security audit, built on Claude Security

- **`/security-workflows:scan <KEY | repo-path> [--import <dir> | --triage | --verify-fixes] [--effort medium|high]`**, one typed-only command that records Claude Security's scans in the specs repository. It never scans by itself: Claude Security's own skill reads the code, puts each finding to its verification panel and writes the report, and the command records, triages and routes what that skill reports. It never runs anything against a deployed system and never writes exploit code.
- **Its modes.** A key alone is a **change scan** of the Epic's branch before its pull request merges — the branch `workflows-core:implementation-format` §5's `unit-branch` finds, scanned in place over the block's base, at `high` effort by default; it is the only mode that runs `unit-branch`, and a checkout standing on another branch is switched only on the user's answer — tracking `origin`'s branch where only the remote has it — while a switch or fast-forward git refuses stops the run as a *Cancel* does. A repository path is a **codebase scan** of the whole repository, at `medium`. `--verify-fixes` scans the changed files of the findings being fixed, in a temporary worktree at the default branch's head, removed on every path, and names each finding whose last sighting the default branch's head is not later than — stopping before the scan where no file is left to read, and saying so where the run's fetch of the repository failed or timed out. `--triage` scans nothing and puts the open findings, the findings to fix whose follow-up is unwritten, the accepted risks past their review-by date and the decisions awaiting security review to a person. `--import <dir>` records a Claude Security report a run did not record. The command never asks for a `low`-effort scan, which keeps no coverage account and so could never close a fix.
- **Two roles, and a Dev is never blocked.** A key run without `--triage` or `--verify-fixes` is the Dev's (`dev`); every other run is the Security Engineer's (`sec`). The findings are triaged in one batch — fix, decide later, a false positive with the `file:line` of the guard that defeats it, or an accepted risk with an owner and a review-by date — and a possibly-same match is always asked; where no row's suggestion would record a decision, the batch asks only *Decide each row* or *Decide all later*. A false positive's cited line must be a line of the scanned commit's tree: the run shows it and records the evidence as given, judging nothing, and a Security Engineer reviewing the decision sees that line beside it. The batch also offers each fixed finding the scan reports again, which it reopens, and each finding to fix whose follow-up was never written — its line cancelled at a preview, or its run cut off before the write — unless the scan closes it or proposes it fixed, and an accepted risk past its date that also awaits security review is one row, which one *Accept the risk* re-dates and, in a `sec` run, confirms. A Dev's false positive or accepted risk takes effect at once, recorded *awaiting security review*; a `sec` run confirms or overrules it, and nothing the Dev does waits on that review.
- **Fixes go to `/dev-workflows:implement`.** A `fix` decision becomes a follow-up line on a key run, or an `/implement` prompt line on a path, built from structured fields only — the `[SEC#n]`, a CWE, a plain `path:line` and the patch path — never from a finding's text, which is scan output and is quoted under its own heading wherever it is shown. Where the scan ran in the session's own repository over a clean stamp at its HEAD, the run asks Claude Security to suggest patches and copies them into the register; it never applies one. On a key run `/dev-workflows:implement` reads each patch a follow-up names under `$SPECS_PATH` and starts from it where it still applies; on a path the report prints each patch's absolute path beside its prompt line; and a finding marked fix again names the patch an earlier run recorded for it, where this scan made none — never one this run reopens, whose recorded patch is the fix that regressed, so its line says it has no patch. Follow-ups are previewed and written after the report, and a line the preview cancels returns its finding to `fix` with a second, small run record, which clears its follow-up link, so the next run offers it again. `followup-emission` §5 skips a `[SEC#n]` line only for an open line carrying the same `[SEC#n]`, so a finding reopened after its fix is queued again.
- **Closure on evidence only.** A change scan never closes a finding. A covering codebase scan, later than a finding's last sighting and over a changed file, closes a `fixing` finding by itself; one the scan reaches only through a squash merge, which names the unit and not the fix, is proposed fixed and closes on a person's confirmation, as an `open`, `fix`, `reopened` or `accepted-risk` one does. A finding raised for no unit — a scan of a repository path records one — has no key a squash's subject could carry, so, where it was last seen off the default branch, a later commit of the default branch outside its sighting's base stands in for the squash: once the default branch has moved on past the sighting, the finding can be proposed fixed rather than staying open for good. That commit says nothing about whether the fix merged, so such a proposal is marked `via: moved`, its row suggests *decide later* — which *Accept the suggestions* records nothing for — and it closes only on a Security Engineer's explicit *Confirm fixed*: a Dev's run offers no row for it. A finding whose file is gone is proposed fixed only by a scan later than its last sighting, never by a parallel Epic's or by the default branch's before its work merged, save that, for a finding raised for no unit and last seen off the default branch, any scan holding a later commit of the default branch proposes it the same marked way.
- **The session model is the scan's model.** Claude Security's agents inherit it. On Opus nothing is asked; on Sonnet or below the run asks before scanning, recommending a re-run after `/model opus`; on Fable nothing is asked, and the confirmation says Fable's filters re-run some of the scan's requests on Opus. `--enforce-model` reaches only the run's own maintenance agents, and under it the Sonnet question does not fire. One confirmation precedes every scan and states that it may take a while and use a significant number of tokens. Whether a scan is verified is read from its revision stamp, never from the workflow's journal, whose *empty result* for a researcher that found nothing is a clean answer, and the report says how many researchers did not return where some did not.
- **Twelve stops, all `SECURITY_*`:** `SECURITY_USAGE`, `SECURITY_SPECS_MISROOTED`, `SECURITY_NO_IMPLEMENTATION`, `SECURITY_PREREQ_PYTHON` (a `python3` older than 3.9), `SECURITY_PREREQ_WORKFLOWS` (no `Workflow` tool: turn on *Dynamic workflows* in `/config`), `SECURITY_TREE_DIRTY`, `SECURITY_EPIC_MERGED`, `SECURITY_BRANCH_MISSING`, `SECURITY_NOTHING_TO_VERIFY`, `SECURITY_NOTHING_TO_TRIAGE`, `SECURITY_ALL_SKIPPED` and `SECURITY_NO_REPORT`. A stop writes no run record, unit note or follow-up, and a stop after the scan's report directory was found names it and the `--import` line that records it without scanning again — by the repository's path on a `sec` run, so the import keeps that role.
- **A report that may still hold a credential is not copied without asking.** Where Claude Security says the report's files may still hold a credential value, the run asks before copying anything into the specs repository: *Stop to clean the files, then record them with --import (Recommended)*, which names the files to check and the command that records them once clean, or *Record as they are*, after which the report says they were recorded unchecked. On `--import`, which cannot see whether Claude Security reported a redaction failure, the run says instead that the redaction is best effort. The command page and the getting-started page say what that leaves: a credential the redaction missed without saying so is copied into the specs repository and pushed with the run's session files, unreviewed, so keep that repository's access no wider than the code repository's and rotate any credential found in a scan folder.
- **The register is bookkeeping, and nothing waits.** The register's own paths in `$SPECS_PATH/security/<repo-slug>/` — `runs/`, `scans/`, `dev-workflows/`, `register.json` and `register.md`, so never a team's own document under `security/` — and the unit's `_security.md` note are committed and pushed by `commit-artifacts` with the run's session files, never handed off by pull request, and no run stops because another run's register changes are unmerged. A scan that another branch's run record holds already records nothing, and the run deletes the scan folder it copied; one a run on the same checkout recorded meanwhile records nothing either and keeps its folder, which that run's record names, and either way the run lists its decisions for a `--triage`. A report imported again copies nothing where its files are identical to the scan folder's, and where they differ keeps the recorded copy, naming the files that differ; only a folder no record names, left by a run that broke off, takes the new files — at once, without planning first, where it lacks the stamp or the JSONL, which no record can name — and a folder a record names is never rewritten. The run records that other `session/*` branches hold are reserved before numbering, and a temporary worktree a crashed run left is offered for removal once nothing under it has changed for six hours. Where the terminal push is rejected because another clone pushed first, and the rejected commit holds a file of the register — on a run that recorded, or one whose rebuild rewrote a stale `register.json` or `register.md` — the run, one that ends early included, prints after its `Specs repo:` line how to settle the conflicts the advised `git pull --rebase` stops on: `register.json` and `register.md` by `register.py rebuild` and `git add`; a unit's `_security.md`, which is append-only, by keeping both sides' blocks; its `follow-ups.md`, whose lines are ticked in place, by keeping both sides' new lines and, where both sides hold one line, its ticked form; then `git rebase --continue`. A run that recorded nothing dispatches only the session-maintenance agent. The run's scratch directory is removed on every path.
- **`scripts/register.py`, the register's one writer** — `plan`, `ids`, `commit`, `rebuild`, `verify-scope` and `--selftest`, Python standard library only — implementing `workflows-core:security-register-format`. A finding is named by a permanent origin, `<scan_id>:<plugin_id>`, so a renumbering never points a record's decisions at another finding. A number is never reused, and a published one stays: where two records published one number, the earlier-sorting one keeps it and the other finding moves — onto the number another of its own allocations was last published under, where that number is its own, and otherwise to the lowest number above it nobody published — never back to one it held, and a new finding numbers past every published number, a move's target included. A move is reported from every number the finding was published under until a record holds it: the recording run writes it into its own record and names the follow-up lines to correct: the moved finding's own line under the old number, and those whose CWE and file, as far as a line names them, match the moved finding, a line naming neither only where it is that own line; `plan` and `rebuild`, which record nothing, mark it provisional. Ancestry is judged finding by finding — a sighting at a commit that comes before a finding's last one moves nothing and reopens nothing — and each record says so per sighting, so the replay needs no git. A changed `ID_VERSION` is judged per finding, never as a mass event. `plan --default-ref` anchors each sighting's base on the default branch, and an empty one stops as an unresolvable ref does. `plan` reads the revision stamp's `scan_prefix`, so a scan run from a subdirectory records paths and scope relative to the repository's top level, and refuses a finding whose file lies outside it. `plan` and `verify-scope` list as unverifiable each finding whose last sighting this clone cannot place, and propose a gone file's finding fixed only at a later commit; `verify-scope` lists a file only at a head later than its finding's last sighting, and as unreachable each finding whose last sighting that head is not later than. `plan` marks `via: moved` each closure and each gone file that only the default branch moving on past a sighting raised for no unit, made off it, reaches, and `verify-scope` each such gone file; without `--default-ref`, `plan` counts no commit for that leg. `plan` offers every `fix` finding again as `pending_fix`, and, given `--followups <the unit's follow-ups.md>`, every `fixing` one no line there carries under a number held for it or as its own line, as its run wrote it, so a finding a collision moved is not offered again while its own uncorrected line stands, save a finding the scan closes or proposes fixed; a `fix` decision clears the finding's follow-up link. A squash merge counts as "later" only through a `[<key>]` commit dated no earlier than the last sighting and outside the base the sighting shares with the default branch, and "changed" compares the file's blob at the scan's commit with the one last seen. `register.md` opens with each count in its own number — one scan, one accepted risk, one false positive. CI runs its self-test.
- **Packaging.** `plugin.json` declares `workflows-core` and `claude-security@claude-plugins-official`, neither pinned to a version, and the marketplace allowlists `claude-plugins-official` (`allowCrossMarketplaceDependenciesOn`), so installing this plugin installs Claude Security too. It ships no agent, hook, skill or reference file; a docs tree of eight pages; and the family's `scripts/bounded.py`, which CI holds identical to `workflows-core`'s.
- **Not built yet.** This release is sub-project A of the security roadmap in `docs/superpowers/specs/2026-10-15-security-workflows-scan-design.md`. Not in it: E, the architecture feedback loop, which would carry what the registers record into `/create-ard`, `/specify` and `/design`; the threat models, B in the ARD and C in the design; and D, security conformance, which would trace each threat model's mitigations to merged code.
