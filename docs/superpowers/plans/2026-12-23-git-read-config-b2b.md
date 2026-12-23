# GIT-READ-CONFIG B2b — the specs repository's scripts — plan

Design: `docs/superpowers/specs/2026-12-23-git-read-config-design.md` (§1.2, §5, §6 P1–P4). The inert read's interface and what it answers otherwise: the docstring of `plugins/workflows-core/scripts/git-read.py`, which this batch does not change. Plugin: `workflows-core` alone.

## Decisions

- **R1 — One router.** `session-branch.py` loads `git-read.py` by path and builds every call through one function, used by `git()` and `git_bounded()`. Two closed sets name every subcommand the family gives them: `READS`, made inert, and `PLAIN`, the writes, the fetches and the calls that run nothing (`config`, `remote`, `symbolic-ref`, `check-ref-format`, `worktree`, `merge-file`). A subcommand in neither is `NotRun`, so a new read cannot be made plain by omission. A call on a scratch index (its `env` sets `GIT_INDEX_FILE`) is inert whatever its subcommand. git's own options go in a `settings` keyword.
- **R2 — The inert read is kept per repository and environment**, built once. Where none can be made, `NotRun` whatever `check` says, since a caller that reads an exit code would take it for an answer; a `root` that is no directory still goes to plain git, which fails before it reads any configuration.
- **R3 — `write-tree --missing-ok` on the scratch index.** Without it a blobless clone fails there on every sibling blob it has not fetched (measured); the entries come from a tree git holds and from blobs just written.
- **R4 — No index write in place of the refresh.** The design's inert `update-index --refresh` is not used: with a filter switched off it records size 0 for a racily clean git-lfs file, which then reads changed until plain git refreshes it. `diff --numstat` under `diff.autoRefreshIndex=false` compares contents, writes no index, and lists neither a file touched and not changed nor a CRLF file under `core.autocrlf=input` (measured). `move_branch`'s own `update-index -q --refresh` is a write and stays (D4).
- **R5 — A filtered path is settled by what the index recorded, else it is unread.** Where a driver applies and the read says the working copy changed, the file's recorded size, times and inode (`ls-files --debug`) are compared to the nanosecond: equal means unchanged since git last read it, so its content is the index's blob. Otherwise it is unread. `status` names such a path in a new list, `unread`, and still in `artifact` or `other`; `handoff-diff` names it in `unread` and in `paths`. Staging and committing go on, since plain git runs the filter and decides, so no file is lost; G1 still stops the switch, and says the path could not be read and that a plain `git status` settles it.
- **R6 — `worktree_blob`, `worktree_form`, `write_from` and `_matches` do not answer for a filtered path** save by R5's equality: `NotRun`, naming the path (`_Unread` in the gate). Each caller already handles `NotRun` from `worktree_blob`, which raises it for a folder that is a link.
- **R7 — Absence in a partial clone.** `_partial` moves to `session-branch.py`, lists the configuration whole and matches outside git, so a remote whose name is not UTF-8 is seen. `blob()` in a partial clone reads each tree on the way before it answers `None`, as `_holds` does, since `write_from` and `put_back` remove a file the commit "lacks". `handoff-stage`'s `cat-file -t HEAD:<path>` becomes an `ls-tree` read, and `_directories_gone` and `_fill` take git's `missing` for unread, never for absent.
- **R8 — One redaction, at the source.** `redact_text` moves to `session-branch.py`, `specs-git.py` keeps the name, and every message of `session-branch.py`'s that quotes git goes through it before it is cut to length.
- **R9 — FORGE-PUSH-PIPE.** `receive-pack` ends without reading the push options where no ref is to change, so git's write of them dies of SIGPIPE: by chance for short ones, always for more than the pipe holds (30 of 30 with 68 KB; 0 of 30 with a new commit). So where origin already holds the branch at our commit, no option is sent; and a push a signal ended is judged by what origin holds, in `forge.py` and in `specs_git_handoff.py`'s `_ha_push`.
- **R10 — `forge.py`'s `ls-remote` and `sibling-epics.py`'s `fetch` are meant transports** (D6, GIT-FETCH-CONFIG) and stay. `sibling-epics.py`'s other reads go through the inert read; `forge.py`'s are of refs, commits and settings, with no signature asked for, and run nothing (measured), so they stay plain.

## Tasks

1. **The reads** — `session-branch.py`, `specs-git.py`, `specs_git_handoff.py`, `specs_git_lines.py`, their self-tests and mutants: R1–R7, `branch_merged` under `diff.external` and `log.showSignature`.
2. **The three defects and the two other scripts** — R8, R9, R10, with self-tests and mutants.
3. **What the change makes false** — references, docs pages, docstrings, `.claude/rules/`, `to-fix.md`, by `.claude/rules/claim-sweep.md`; then the release.

## Tests

- **Hostile configuration** (P4): a repository whose `core.fsmonitor`, a filter driver, `diff.external`, `log.showSignature` with `gpg.program`, a merge driver and a `post-index-change` hook each write a marker: no marker after `status`, `branch-merged`, `push-scope`, `handoff-diff`, `snapshot` and the gate's reads, and each present after the same read by plain git. `sibling-epics.py` gains one of its own.
- **A git-lfs-like driver**: a clean file just checked out, and one touched after it, is never called changed; a changed one is committed as the driver's pointer.
- **Partial clones** `blob:none` and `tree:0`, the latter's remote named with the byte `0xff`: nothing the clone lacks is answered absent.
- **Credentials**: a clone whose `origin` answers 401 with a token in its URL, and git messages fed through a stand-in, over each line that quotes git.
- **The push**: a request asked for with nothing new to push and options longer than a pipe holds, which died every time; and a push that landed and whose git was then ended by a signal.
- Mutants for each of these, each killed before it is added.
