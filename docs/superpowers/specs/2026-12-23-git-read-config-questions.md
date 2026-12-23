# GIT-READ-CONFIG — the maintainer's questions

**Date:** 2026-12-23. **Status:** for the maintainer's answers. **Base:** `main` at `8e6fc1a46`. **Design:** `2026-12-23-git-read-config-design.md`, beside this file; each question below is its §6 D-number, and its §2 holds the measurements the options cite. The planner's rulings (its P1–P6: no lazy fetch on a read, `--no-optional-locks` joining, a git before 2.31, the tests, the status line left alone, the names) are not asked here; any of them may be overturned.

**What every question rests on.** A git read runs programs the repository's configuration names: the fsmonitor, filter drivers (a submodule's own too), an external diff, a textconv, `gpg.program` wherever `log.showSignature` is true, the `post-index-change` hook, a merge driver, and a partial clone's fetch. Measured on git 2.56.1. 24 script files and up to 454 prose lines (86 files) make such reads. Two of these already break scripted reads in the operator's own repositories with no hostile config: a global `diff.external` stops `branch_merged`'s test 3, and a global `log.showSignature=true` puts gpg's text into scripted `git log` output.

## D1 — How is the fix built?

Three partial copies of the overrides exist (the status line, `backlog-lines.py`, `lineage.py`), and they disagree. The family already copies three scripts into the plugins that call them (`bounded.py`, `tree-snapshot.py`, `run-folder.py`), and CI holds each copy equal to `workflows-core`'s.

- **One shared file, both a module scripts load and a command prose runs, copied by the existing rule (Recommended).** It adds a fourth copied script to five plugins, and CI gains a check that a plugin whose script imports it ships it. One implementation and one hostile-config test. Prose writes `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<repo>' …` instead of `git -C '<repo>' …`.
- **The overrides written into each script and each prose line.** No new file, but about fifteen script copies and up to 454 prose sites kept equal by hand. A prose line cannot list the filter drivers, so prose keeps running them.
- **The shared file for scripts only.** As the first option, but prose is left out of this fix (see D5).

## D2 — Which repositories does it cover?

No script can tell a repository the family did not create from one the operator cloned: they look the same. The family reads the session's working folder, every clone under `$REPOS_PATH`, the specs, docs and architecture repositories, and throwaway repositories it creates itself.

- **Every read in every repository except the family's own throwaway ones (Recommended).** It also fixes the two correctness defects in the specs repository.
- **Only repositories the family reads but does not work in** ($REPOS_PATH clones, docs and architecture repositories read for grounding, the hooks' working folder). `$SPECS_PATH` and a command's code repository stay as they are. The two correctness defects stay unless their two flags are added separately.
- **Only the automatic reads and the enumerated clones** (the two hooks and the clones under `$REPOS_PATH`). The narrowest option. Everything else stays as it is.

## D3 — What about repositories that use filters legitimately, such as git-lfs?

Turning a filter driver off on a read is the only way to stop a hostile one. git-lfs, installed globally, also runs programs the repository's own config names. In a repository that uses a filter, a touched, unchanged file then reads as changed, and a read defined as "what the filter produces" gives a different answer. That covers `session-branch.py`'s working-copy blob and `cat-file --filters`, `lineage.py`'s capture and `proposal-record.py`'s ids.

- **Turn off every driver in every scope; a filter-defined read checks `check-attr` first and reports a filtered path as unreadable (Recommended).** No filter runs, and no answer is silently wrong. A filtered path in those four reads gets a "cannot read" line.
- **Turn off every driver, with no check.** Those four reads answer as if the path had no filter. For an LFS file, the blob they record differs from what `git add` stores.
- **Turn off only drivers defined in the repository's own config, keeping the operator's global ones.** git-lfs keeps working, but it still runs the `lfs.*` programs a hostile repository config names. The status line rejected this option.

## D4 — Do the family's writes change too?

The family commits, updates refs, switches and restores in the specs repository and in the code and docs repositories it works in. Those writes run the repository's hooks and filters: the operator's own `pre-commit`, and git-lfs's `clean` on a commit.

- **Reads only (Recommended).** Writes keep running hooks and filters, the operator's included. In a repository with a hostile config, the family's writes run its hooks, as the operator's own git does.
- **Also turn off hooks on internal plumbing writes.** This covers `session-branch.py`'s `update-ref`, `read-tree -m -u` and `restore` in the landing and the lift, where no operator expects a hook. Commit and push hooks are kept.
- **Every write too.** This skips the operator's commit hooks. On a commit, an LFS file's content is stored where git-lfs would store a pointer.

## D5 — Does the prose move to the new form, and when?

Up to 454 prose lines in 86 files name a read that runs a program. That is an upper bound, since narration matches the search too. The heaviest exposure in clones is the clean-tree `status` that `code-scanner`, `code-grounder` and `scan-refresh` run in each clone they read. Next is `dev-workflows`' review-diff capture in the working folder.

- **All of it, after the scripts: clones and the working folder first, then the specs-repository reads, one plugin per batch (Recommended).**
- **Scripts only in this fix.** Prose gets an entry of its own, and the residual is stated in `read-only-repos`.
- **Only the reads in clones and the working folder.** The specs-repository reads in `specs-repo-git` and `phase-handoff` are left to the scripts, which already make them.

## D6 — Do the family's intended fetches join?

When the family runs `git fetch` or `pull` on purpose in a repository, it runs that config's transport programs. Measured: a local-path remote's `uploadpack`, and an `ext::` command substituted for an `https` URL by `url.<base>.insteadOf`. So hardening the reads in a repository the family also fetches in does not close that repository. The family fetches in the specs repository, in clones it fast-forwards, and in docs repositories. Prose names a fetch, pull or `ls-remote` on 82 lines in 36 files.

- **File it as an entry of its own, GIT-FETCH-CONFIG, with the measurement (Recommended).** This fix stays about reads.
- **Join this fix.** The allowed transports are limited to those a remote may use, and `GIT_SSH_COMMAND` replaces `core.sshCommand`. A repository's credential helper still runs: clearing it would also clear the operator's own.
- **Neither.** The entry's advice stands for it: read a foreign `.git/config` before opening the repository.

## The maintainer's answers (2026-12-23)

Asked by the main controller in two pickers, each question standing on its own; every answer is the recommended option.

- **D1:** one shared `git-read.py`, a module scripts import and a command prose runs, copied under the copied-scripts rule.
- **D2:** every read in every repository, the family's own throwaway repositories aside.
- **D3:** every filter driver off on every read; a filter-defined read checks `check-attr` first and reports a filtered path as unreadable.
- **D4:** reads only; writes keep the repository's hooks and filters.
- **D5:** all of the prose, after the scripts: clones and the working folder first, then the specs-repository reads, one plugin per batch.
- **D6:** a separate entry, GIT-FETCH-CONFIG.
- **Landing (asked with D5 and D6):** small pieces, each pushed straight to `main` as soon as its checks pass, and only if `main` has not moved since; fewer files per piece, fewer collisions with other sessions' merges.

The planner's rulings P1–P6 (the design's §6) stand; the maintainer overturned none.
