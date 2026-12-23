# GIT-READ-CONFIG — design

**Date:** 2026-12-23. **Status:** draft, for the maintainer's answers to D1–D6 (`2026-12-23-git-read-config-questions.md`, beside this file). **Base:** `main` at `8e6fc1a46`. **Entry:** `docs/superpowers/to-fix.md`, *From an automated security review of DOC-D-G1 batch 4*, GIT-READ-CONFIG. **git:** every measurement below ran on git 2.56.1, in throwaway repositories under the session's scratch directory, with `GIT_CONFIG_GLOBAL=/dev/null` and `GIT_CONFIG_NOSYSTEM=1`, so no configuration but the one each case wrote was read (Appendix A rebuilds the lab).

## Intent

A git read in a repository runs whatever programs the configuration git reads there names. The status line stopped doing so in `workflows-core` 1.114.5; every other read the family makes still does. This design measures which reads run what, in which repositories, and proposes one form of read that runs none of it, with the order in which the family's scripts and prose move onto it.

Two findings change the entry's framing, and the design rests on both:

- **The vectors are wider than the entry names.** Besides `core.fsmonitor`, filter drivers, external diff, textconv and a partial clone's promisor fetch, a read also runs `gpg.program` wherever `log.showSignature` is true (every `git log`, `show` or `reflog show` that shows a signed commit, whatever `--format`), the `post-index-change` hook (a `git status` or porcelain `diff` that writes back its refreshed index), a submodule's own filter drivers (through the child `git` a superproject's `status` or `diff` runs), and a merge driver (`merge-tree`). An empty value does not switch external diff, textconv or a merge driver off: git tries to run the empty command and fails the read (for a merge driver, it reports the path as a conflict).
- **Two of these already break scripted reads in the operator's own repositories, with no hostile config at all.** An operator's own `diff.external` (a diff renderer set globally) leaves `specs-git.py`'s `branch_merged` test 3 reading no patch, so it never holds; an operator's own `log.showSignature=true` puts gpg's verification text on stdout ahead of the record in every scripted `git log --format=…`, `show -s` and `reflog show` (§2, T4 and T6). So the overrides are a correctness fix in the repositories the family works in, not only a defence for repositories it did not create.

## 1. The population, re-measured at `8e6fc1a46`

### 1.1 The entry's own recipes

- **Scripts:** the entry's `git grep -l -E '"(status|diff|diff-files|diff-index|add|update-index|checkout|switch|read-tree|stash|restore)"|git [^|]*\b(status|diff|switch|checkout)\b' -- 'plugins/*/scripts/*.py' 'plugins/*/scripts/*.sh' 'plugins/*/hooks/*.sh' | wc -l` gives **29** (27 on 2026-12-15; the same recipe at `3bc9713e1` lists 27, and the two added since are `architecture-apply.py` and `specs_git_handoff.py`). It is an upper bound in both directions: **6 of the 29 run no program-running read at all** — `bundle-scan.py`, `question-registry.py` and `pieces.py` run no git call of that kind (the pattern matches a `"status"` or `"add"` string literal), `run-state.py` runs `rev-parse --git-path` only, `weakness-classes.py` reads objects only (`rev-parse`, `ls-tree`, `cat-file`, already under `GIT_NO_LAZY_FETCH=1` and `GIT_OPTIONAL_LOCKS=0`), and `specs_git_lines.py` runs no git call (`grep -c 'sb\.git' plugins/workflows-core/scripts/specs_git_lines.py` prints 0) — and it **misses one**: `plugins/docs-workflows/hooks/changelog-owners-reminder.py`, a `.py` under `hooks/`, which runs `git status` (§1.2). So 24 script files run a program-running read.
- **Prose:** the entry's `git grep -c -E 'git (-C [^ ]+ )?(status|diff)\b' -- 'plugins/*/commands/*.md' 'plugins/*/agents/*.md' 'plugins/*/references/**'` gives **215 lines in 57 files** (203 in 54 on 2026-12-15). A git pathspec's `*` crosses `/`, so `plugins/*/commands/*.md` also matches `plugins/<p>/docs/commands/*.md`: 3 of the 57 are docs pages (`dev-workflows/docs/commands/design.md`, `docs-workflows/docs/commands/docs-serve.md`, `product-workflows/docs/commands/prd-ground.md`), and 3 of the entry's 54 at `3bc9713e1` were too (the same recipe there). With `:(glob)` magic on each pathspec the same pattern gives **212 lines in 54 files**. The pattern counts `status` and `diff` only, which §2 shows is a minority of the reads that run a program.

### 1.2 Scripts, per call site

Read by hand from each script's git wrapper and its callers; each line number is the call site at `8e6fc1a46`. The classes are §2's: T1 `core.fsmonitor`, T2 filter `clean`/`process` (and a submodule's own drivers), T3 `smudge`, T4 external diff, T5 textconv, T6 `gpg.program` via `log.showSignature`, T7 hooks on a read, T8 promisor fetch, T9 merge drivers. *Write* is a ref, index or work-tree write the script means to make.

**`workflows-core`** — five files to change, one more fixed through `session-branch.py`'s wrapper, the status line done.

| File | Repository | Reads that run a program | Already set |
|---|---|---|---|
| `session-branch.py` — `git()` :117, `git_bounded()` :1646, the wrapper every `specs-git.py` and `specs_git_handoff.py` call also goes through (`sb.git`) | `$SPECS_PATH` | T1+T2+T7: `status` :371, :1738; `diff-files --quiet` :360; `update-index -q --refresh` :1907 (an index write). T1: `ls-files` :361, :1073, :1965; `diff-tree` :960, :1050, :1297, :1368, :1442, :1737, :1776, :1926; `diff-index --cached` :1927; `read-tree`/`write-tree` on a scratch index :771, :775. T2 by design: `hash-object --path` :365 (`worktree_blob`, "the blob id git would store"). T3 by design: `cat-file --filters` :668, :741. T9: `merge-tree` :920, :1308. Write: `update-ref` ×4, `restore` :1077, `read-tree -m -u` :1921, :1928, :1941, `fetch` :2061, `push` :2108 | `core.quotePath=false` only |
| `specs-git.py` (through `sb.git`) | `$SPECS_PATH` | T1+T2: `status` :295, :478; `diff --quiet <base> -- <paths>` :578 and `--name-only` :581 where no fork (work tree against a revision). T1: `ls-files` :1808, :3569, :5820; `diff --cached` :543, :553, :1801, :1805, :1817; `diff-tree` :383, :5412. T4+T5: `branch_merged`'s `diff --no-renames <base> <ref>` :342 and `log -p` :345, both fed to `patch-id`. T6: `log -1 --format=%s` :2462. T9: `merge-tree` :349. Write: `update-index`, `add -f`, `commit`, `restore`, `switch`, `update-ref`, `branch`, `fetch`, `push` | — |
| `specs_git_handoff.py` (through `sb.git`; fixed with the wrapper) | `$SPECS_PATH` | T1: `ls-files` :216, :775, :1126; `diff-tree` :2833. T6: `log -1 --format=%T` :143 (partial clones only, its tree id parsed), `log --oneline -1` :1171 | `GIT_NO_LAZY_FETCH=1` on the gates' reads (`_no_lazy_fetch` :90) |
| `lineage.py` — `_git` :216, the capture's `base` :311 | `$SPECS_PATH` | T2+T7 by design: `add -f` into a scratch index :313 (the blob `git add` would store; measured: runs `clean` and `post-index-change`). T6: `log --format= --raw` :870 | `core.fsmonitor=false` on :313, :315 |
| `tree-snapshot.py` (also copied, identical, in `dev-workflows`, `docs-workflows`, `product-workflows`) | the code repository (`/implement`, `/fix`, `/upgrade`, `/vuln`, `/conformance`, `/ready`, `code-handoff`), the docs repository (`/document`, `backlog-run`), `$SPECS_PATH` and the session's working folder (`/epics`) | T1+T2, submodule: `status` :101 | `--no-optional-locks`; `hash-object --no-filters` :71 and `--stdin` :69 |
| `run-folder.py` (also copied in `dev-workflows`, `product-workflows`, `security-workflows`) | the tree a `--scope` names | T1+T2, submodule, T7: `status` in `snapshot_scope` :873 | — |
| `statusline-command.sh` | the session's working folder | done in 1.114.5 | (§3) |

**`dev-workflows`** — two files.

| File | Repository | Reads that run a program | Already set |
|---|---|---|---|
| `scripts/secret-scan.py` | the code repository (`code-handoff`) | T1+T2, submodule: `diff <HEAD> -- <paths>` :221, :227; T1: `diff --cached` | `--no-ext-diff --no-textconv` |
| `hooks/preload-context.sh` (UserPromptSubmit, on `/implement <arg>`, `/vuln <arg>`, `/dev-workflows:upgrade <arg>`) | the session's working folder | T1+T2+T7, submodule: `git status --short` :106. T6: `git log --oneline -5` :108 | — |

**`docs-workflows`** — three files.

| File | Repository | Reads that run a program | Already set |
|---|---|---|---|
| `scripts/backlog-lines.py` | the docs repository | T1+T2: `diff -U0 --no-color --no-ext-diff --no-textconv -- <backlog>` :3265 | the worktree `status` :2722 carries the whole set (`core.fsmonitor=false`, `_filter_overrides`, `--ignore-submodules=dirty`); `ls-files` :6585, :8483 `core.fsmonitor=false`; `reflog show` :2516 `--no-show-signature`; every call `GIT_OPTIONAL_LOCKS=0`, `GIT_NO_LAZY_FETCH=1`, every caller `GIT_*` stripped |
| `scripts/key-discovery.py` | `$REPOS_PATH` clones, the docs root | T6: `log` in `_log` :1725, and :1812, :1985; `show -s` :2121 (gpg's text lands inside the `-z` records the script splits) | `GIT_NO_LAZY_FETCH=1` |
| `hooks/changelog-owners-reminder.py` (PostToolUse on every Edit or Write of an `.md` file under a docs profile's space) | the docs repository | T1+T2+T7, submodule: `git status --porcelain -- <path>` :207 | — |

**`product-workflows`** — four files, one more fixed through them.

| File | Repository | Reads that run a program | Already set |
|---|---|---|---|
| `scripts/proposal-record.py` | `$SPECS_PATH` | T2: `hash-object -- <paths>` :1608. T1+T2, submodule: `diff --name-only --relative <commit> -- <paths>` :1819 (work tree against a commit). T1: `ls-files --others` :1815 | `--literal-pathspecs` |
| `scripts/evidence-check.py` | `$REPOS_PATH` clones | T1: `check-attr` :389 (`--source`), :391 (`--cached`); measured: both run the fsmonitor | `safe.bareRepository=explicit`, `GIT_OPTIONAL_LOCKS=0`, `GIT_NO_LAZY_FETCH=1` |
| `scripts/architecture-harvest.py` — `git()` :77 | the root it is given (`/harvest-decisions`) | T6: `log --format=%H` :669; T8 only: `show <sha>:<path>` :108 | `core.quotePath=false`, `core.precomposeunicode=false` |
| `scripts/architecture-apply.py` (through `architecture-harvest.py`'s `git()`) | the architecture repository | T1: `ls-files -z -co --exclude-standard` :204. T6: `log --format=%H` :490 | — |
| `scripts/promotion-signals.py` | — | no git call of its own: it reads through `architecture-harvest.py`'s `read`, `list_files` and `harvest`, so it is fixed with that file | — |

**`security-workflows`** — one file.

| File | Repository | Reads that run a program | Already set |
|---|---|---|---|
| `scripts/register.py` — `_git` :230 | `$SPECS_PATH`, a code clone | T6: `show -s --format=%cI` :281, `log --format=…` :330 | `GIT_OPTIONAL_LOCKS=0`, `GIT_LITERAL_PATHSPECS=1` |

**Population zero** (no read of §2's classes at run time, measured by reading each): `bounded.py` (five copies), `pieces.py`, `run-state.py`, `session-cost.py`, `weakness-classes.py`, `specs_git_lines.py`, `specs_git_state.py`, `specs_git_tail.py` (it runs `session-cost.py`, no git), `bundle-scan.py`, `ledger-evidence.py`, `split-rows.py`, `question-registry.py`, `guideline-reviewers`' `check_guidelines.py`, and the hooks `statusline-refresh.sh`, `notify-done.sh`, `test-notify.sh`, `changelog-owners-reminder.sh` (it runs the `.py`), and `docs-workflows`' and `product-workflows`' `preload-context.sh`, whose `git rev-parse --git-dir` and `git branch --show-current` run nothing (measured).

**Totals.** 24 files: 15 to change by hand (five in `workflows-core`, two in `dev-workflows`, three in `docs-workflows`, four in `product-workflows`, one in `security-workflows`), 6 copies that follow `workflows-core`'s `tree-snapshot.py` and `run-folder.py`, 2 fixed through another file's wrapper (`specs_git_handoff.py`, `promotion-signals.py`), and the status line, done. The script work releases `workflows-core`, `dev-workflows`, `docs-workflows`, `product-workflows` and `security-workflows`; the prose work (D5) adds `prose-style`, whose one command (`prose-review-pr`, 5 lines) would then ship its own copy of the shared file, since it does not depend on `workflows-core`.

### 1.3 Prose

Counted with Appendix B's classifier over `git ls-files -z -- ':(glob)plugins/*/commands/*.md' ':(glob)plugins/*/agents/*.md' ':(glob)plugins/*/references/**' ':(glob)plugins/*/skills/**'` (generated `reference-parts/` and the docs pages excluded): every `git [-c …|-C …|--no-optional-locks|--literal-pathspecs|--no-pager]… <subcommand>` occurrence, classed by its subcommand as §2 measured it, a line counted once per class.

| Class (§2) | Lines | Files |
|---|---|---|
| Work-tree reads — `status`, `diff-files`, `update-index`, `stash`, `blame` (T1, T2, T7) | 149 | 54 |
| Porcelain `diff`, work tree or two revisions (T1, T2 or T4, T5) | 109 | 42 |
| Index reads — `ls-files`, `diff-tree`, `check-ignore`, `check-attr`, `grep`, `read-tree`, `write-tree` (T1) | 102 | 50 |
| `diff --cached` (T1, T4, T5) | 11 | 5 |
| `log`, and `show` of a commit (T6; with a patch T5) | 121 | 49 |
| `hash-object` of a path (T2) | 37 | 22 |
| **Any of the above** | **454** | **86** |
| `cat-file` and `show <rev>:<path>` — T8 only | 220 | 73 |
| Object-only reads (`rev-parse`, `ls-tree`, `merge-base`, `rev-list`, `for-each-ref`, …) — T8 at most | 573 | 88 |
| `hash-object --stdin` or `--no-filters` — none | 40 | 13 |
| Writes and transports (`git add`, `fetch`, `ls-remote` among them) | 571 | 81 |

The 454 lines by plugin: `workflows-core` 129 in 24 files, `docs-workflows` 123 in 22, `product-workflows` 100 in 19, `dev-workflows` 90 in 19, `security-workflows` 7 in 1, `prose-style` 5 in 1. It is an upper bound on what an agent executes: a sentence that names `git status` without telling anyone to run it matches too, and so does a *Fix* line printed for the operator to run. The heaviest files: `specs-repo-git.md` (30 lines), `phase-handoff.md` (26), `/implement` (24), `/docs-verify` (20), `/brd-reconcile` (19), `/document` (17), `/docs-capture` (16). `specs-repo-git` and `phase-handoff` state what `specs-git.py` does, so most of their lines are the hand-run text of reads the scripts make.

Two prose sites carry most of the exposure in repositories the operator did not open with git: the clean-tree `status --porcelain` made in each clone a scan reads — `code-scanner` :71 (with no `--no-optional-locks`, so T7 too) and :76, `code-grounder` :75, `scan-refresh` :103 and :108, and `workflows-core:read-only-repos` §4's test, which they apply (T1, T2, submodule); and `dev-workflows`' review-diff capture (`/implement`, `/fix`, `/upgrade`, `/vuln`, `test-writer`, `context-management`), whose `git add -N` into a scratch index and `git diff --no-ext-diff` against `HEAD` measured T1, T2, T7 and T5 (it passes no `--no-textconv`).

### 1.4 Which repositories

Of the 454 prose lines (a line naming two repositories counts under each): the working folder, no `-C`, 160 lines in 59 files; `$SPECS_PATH` 152 in 32; a code clone or a repository a path names (`<repo_path>`, `<repo>`, `<top>`, `<clone>`, …) 144 in 48; a docs repository 11 in 4; the architecture repository 1 in 1. The scripts' repositories are §1.2's column. By how each arrives:

- **The session's working folder** — any folder the session opened. Read with no command typed by the status line (done); with one of three commands typed, by `dev-workflows`' preload hook; on any Markdown edit inside a docs profile's space, by the changelog hook.
- **Clones under `$REPOS_PATH`** (default `/workspace`) — enumerated by `code-scanner`, `diff-summarizer`, `key-discovery.py`, `evidence-check.py` and `/docs-init`, so the family runs git in folders the operator never opened with git themselves. This is the class an unpacked archive or a copied colleague's folder reaches.
- **`$SPECS_PATH`, `$DOCS_PATH`, `$ARCHITECTURE_REPO_PATH`** — named by the operator; the family writes and commits in the first two.
- **Throwaway repositories the family creates** — every selftest's fixtures, `lineage.py`'s scratch index and object directory: population zero, the family wrote their config.

**No script can tell a repository the family did not create from one the operator cloned.** There is no known set to resolve a repository against (`CLAUDE.md`, *Resolve an identifier against a known set*): a clone and an unpacked archive look alike. git's own ownership check (`safe.directory`) refuses a repository another user owns, which covers the shared-folder case unless `safe.directory` admits it, and does nothing for an archive the operator's own user unpacked. So a scope of "repositories the family did not create" is not implementable as stated; D2 offers the scopes that are.

### 1.5 The population statement

- **The threat's population** — a repository whose configuration the operator did not write, at the moment a family read runs there — cannot be counted from the tree, and no case has been observed. It is reachable on any machine where such a folder is the session's working folder or sits under `$REPOS_PATH`, `$DOCS_PATH` or the architecture path.
- **The correctness population is live and concrete in kind** (not countable from here): every operator with a global `diff.external` (test 3 of `branch_merged` never holds) or a global `log.showSignature=true` whose repositories hold signed commits (every scripted `git log`/`show -s`/`reflog show` read of a signed commit carries gpg's text; at `specs_git_handoff.py` :143 that breaks a tree-id parse, at `key-discovery.py` a record).
- **Reads with no fetch meant** are the population read hardening alone protects. Where the family also runs a meant `git fetch` or `pull` in the same repository, that fetch runs the configuration's transport programs (§2, *Meant fetches*), so hardening that repository's reads does not close it; reads with no fetch beside them — read-only mounts, `docs-grounder`, `architecture-grounder`, `evidence-check.py`, `key-discovery.py`, the hooks, the status line — are protected by this sweep alone.

## 2. The threat, re-measured

The entry's three 2026-12-15 measurements reproduce on 2.56.1: `git diff --shortstat HEAD` ran the fsmonitor hook and the filter's `clean`; with `-c core.fsmonitor=false` it ran the `clean`; with the driver's `clean` and `process` set empty through `GIT_CONFIG_COUNT` it ran neither. Each program below writes a marker; "ran" means its marker appeared.

| | Config key | Ran on (measured) | Did not run on (measured) | What stops it (measured) | What does not |
|---|---|---|---|---|---|
| T1 | `core.fsmonitor` | every read of the index: `status`; `diff` against the work tree; `diff-files`; `diff-index`, `--cached` included; **`diff-tree` of two commits**; `ls-files` (`-s`, `-m`, `-u`, `--others`, `--error-unmatch`); `write-tree`; `check-attr` (`--source` and `--cached` included); `check-ignore` without `--no-index`; `grep`; `blame`; `update-index --refresh`; and the writers `read-tree -m -u`, `restore`, `reset`, `worktree add`, `commit`, `fetch` | `rev-parse`, `symbolic-ref`, `branch --show-current`, `for-each-ref`, `merge-base`, `rev-list`, `ls-tree`, `cat-file`, `show <rev>:<path>`, `log` without a patch, `worktree list`, `config --get`, `show-ref`, `cherry`, `merge-tree`, `hash-object`, porcelain `diff` of two revisions, `check-ignore --no-index --stdin` | `-c core.fsmonitor=false`; it reaches a submodule's child git too | — |
| T2 | `filter.<d>.clean`, `.process` | `status`; `diff` against the work tree (`--shortstat`, `--name-only`, `--quiet` included); `diff-files -p`; `diff-index HEAD`; `ls-files -m`; `hash-object <path>` with or without `--path`; `update-index --refresh`; `blame`; `add`, into a scratch index too; `commit`. **A superproject's `status`, `diff`, `diff-files` and `diff-index` ran a submodule's own driver**, named in the submodule's config | `hash-object --no-filters`, `hash-object --stdin`, `diff-files --quiet` (ran T1 only) | each driver's `clean` and `process` set empty (`required` false) through `GIT_CONFIG_COUNT`; for a submodule's driver, `--ignore-submodules=dirty` or `=all` (`status`, `diff`, `diff-files`, `diff-index`), or `-c diff.ignoreSubmodules=dirty` (`status` and porcelain `diff` only) | the outer repository's driver overrides, for a submodule's driver; `-c diff.ignoreSubmodules=dirty` for `diff-files`; `GIT_ATTR_SOURCE=<the empty tree>` (`.git/info/attributes` still routes the path) |
| T3 | `filter.<d>.smudge`, `.process` | `cat-file --filters`, `cat-file --textconv`; porcelain `diff` patches where an external diff or a textconv prepares its files; `log -p`, `show <commit>`; `restore`, `worktree add` | `diff --no-ext-diff --no-textconv` | `--no-ext-diff --no-textconv`; for `cat-file --filters`, `smudge` set empty, which then returns the stored form | — |
| T4 | `diff.external`, `diff.<d>.command` | porcelain `diff` with a patch, against the work tree or between two revisions | `diff --stat`, `--name-only`, `--quiet` between revisions; `log -p` and `show`, which take no external diff by default | `--no-ext-diff` | **an empty value**: git runs the empty command and fails the read (`error: cannot run`, exit 128) |
| T5 | `diff.<d>.textconv` | porcelain `diff` patches (with `--no-ext-diff`), `log -p`, `show <commit>`, `blame`, `grep --textconv`, `cat-file --textconv`, the review-diff capture | `diff --stat` between revisions, `show <rev>:<path>`, `--name-only` | `--no-textconv` | **an empty value**: exit 128, as above |
| T6 | `gpg.program` (and `gpg.ssh.program`, `gpg.x509.program`) where `log.showSignature` is true | every `log` that shows a signed commit — `--oneline`, `--format=%H`, `--format= --raw` alike — `show -s`, `show <commit>`, `reflog show`, `verify-commit`, `%G?`. **The program's text appears on stdout, ahead of the record** | `rev-list`; a path-limited `log` that shows no signed commit | `-c log.showSignature=false`, or `--no-show-signature` | — |
| T7 | `core.hooksPath` (or `.git/hooks`): `post-index-change` | `status` taking its optional lock; a porcelain `diff` that writes back its refreshed index (not every run); `update-index --refresh`; `add -N` and `add -f` into a scratch index (`GIT_INDEX_FILE`) | — | `-c core.hooksPath=/dev/null`; `GIT_OPTIONAL_LOCKS=0` for `status` and `diff` only — the scratch-index `add` and `update-index --refresh` take the lock whatever it says | — |
| T7′ | hooks on writes | `reference-transaction` on `update-ref`, `symbolic-ref HEAD`, `branch -f`, `commit`, `reset`, `fetch`, `worktree add`; `post-checkout` on `restore`, `worktree add`; the commit hooks on `commit` | `commit-tree` | `-c core.hooksPath=/dev/null` | — |
| T8 | a partial clone's promisor remote (`extensions.partialClone` or `remote.<r>.promisor`, either alone) | a read that needs a missing blob — `diff --stat` between revisions, `cat-file blob`, `cat-file -e`, `show <rev>:<path>` — ran an `ext::` remote's command (with `protocol.ext.allow` in the config) and a local-path remote's `remote.<r>.uploadpack` (no `protocol.ext.allow` needed) | `diff --name-only --no-renames` between revisions, `ls-tree`, `rev-parse <rev>:<path>`, `log --raw`, `status` | `GIT_NO_LAZY_FETCH=1`, or `GIT_ALLOW_PROTOCOL=none`; the read then fails (exit 128; `cat-file -e` exits 1, as for an absent object) | — |
| T9 | `merge.<d>.driver` | `merge-tree --write-tree` on a conflicting path that attributes route to the driver (measured through `.git/info/attributes`) | `merge-file` | the driver set empty: git cannot run it and reports the path as a conflict (exit 1) | — |

**Not run in any measurement:** `core.pager` (stdout is not a terminal in a script or a Bash tool call); `core.editor` (no read takes it).

**Meant fetches** (outside the entry's scope, measured for D6): a plain `git fetch origin` ran a local-path remote's `remote.origin.uploadpack`, and an `ext::` command that `url.<base>.insteadOf` substituted for an `https` `remote.origin.url` (with `protocol.ext.allow`); `GIT_ALLOW_PROTOCOL=https:ssh` stopped both. `core.sshCommand` and `credential.helper` were not measured (no network here); git's documentation has both run on a fetch over their transports.

**What blanking changes in a repository that uses filters legitimately.** In a repository whose own driver transforms content (a stand-in for git-lfs: `clean` uppercases, `smudge` lowercases), with `clean` set empty a touched, unchanged file reads `M` in `status` and `diff --quiet` exits 1, and `cat-file --filters` returns the stored form instead of the work-tree form. So every read that blanks a driver answers *changed* for a touched filtered file, and a read whose answer is by definition what the filter produces — `worktree_blob`, `cat-file --filters`, `lineage.py`'s capture — answers differently for a filtered path (D3).

**What `GIT_OPTIONAL_LOCKS=0` changes.** `git diff-files --quiet -- <file>` on a touched, unchanged file exits 1 until something refreshes the index; a `status` taking its optional lock refreshes it, a `status` under `--no-optional-locks` does not (measured). `session-branch.py`'s `worktree_blob` takes `diff-files --quiet` as its fast path and falls back to `hash-object --path`, which its own docstring says reads a CRLF file under `core.autocrlf=input` as a different blob; so a status that stops refreshing the index can change that function's answer (P2).

## 3. What already exists

- **`backlog-lines.py`'s `_filter_overrides`** (`plugins/docs-workflows/scripts/backlog-lines.py` :2659, with `FILTER_KEYS` :2640): `git config -z --name-only --get-regexp '^filter\..*\.(clean|process|required)$'` at the repository, then `GIT_CONFIG_COUNT` with each key's value empty (`required` false), carried whole, which `-c` cannot do where a driver's name holds `=` or a space. Used on one call, the worktree status of F3-D3's `_worktree_held` (:2722), beside `-c core.fsmonitor=false` and `--ignore-submodules=dirty`. Its `smudge` is not in the set, rightly for a status. The script's `_git_env` strips every `GIT_*` variable of the caller and sets `GIT_OPTIONAL_LOCKS=0`, `GIT_NO_LAZY_FETCH=1`, `GIT_TERMINAL_PROMPT=0`. Its other work-tree read, the backlog `diff` at :3265, carries `--no-ext-diff --no-textconv` and none of the rest.
- **The status line** (`plugins/workflows-core/scripts/statusline-command.sh`, `workflows-core` 1.114.5): `-c core.fsmonitor=false -c core.hooksPath=/dev/null` on every call; `GIT_NO_LAZY_FETCH=1 GIT_ALLOW_PROTOCOL=none GIT_OPTIONAL_LOCKS=0`; the filter keys in any scope set empty through `GIT_CONFIG_COUNT`, numbered after any entries the caller set; **the version check**: where a key is overridden, it asks `git config --get <key>` under the override and makes no diff unless git answers with nothing, since a git before 2.31 reads no `GIT_CONFIG_COUNT`; no diff where the keys cannot be read; `diff --no-ext-diff --no-textconv --ignore-submodules=all`. It runs no `log`, so T6 does not arise there. `scripts/selftests/statusline_selftest.sh` tests it.
- **`lineage.py`'s `core.fsmonitor=false`** on the capture's scratch-index `add -f` and `ls-files` (:311–:315); `clean` and `post-index-change` still run there.
- **Elsewhere, partial sets**: `tree-snapshot.py` `--no-optional-locks` and `hash-object --no-filters`; `secret-scan.py` `--no-ext-diff --no-textconv`; `evidence-check.py`, `weakness-classes.py` and `register.py` `GIT_OPTIONAL_LOCKS=0` (the first two `GIT_NO_LAZY_FETCH=1` too); `key-discovery.py` and the gates of `specs_git_handoff.py` `GIT_NO_LAZY_FETCH=1`; in prose, `read-only-repos` §4's and `code-grounder`'s `--no-optional-locks`, `bug-diagnosis`' `core.hooksPath=/dev/null` on its checkout, and `backlog-run`'s `GIT_NO_LAZY_FETCH=1`. No prose read passes `core.fsmonitor`: six prose files name the key (`git grep -c 'core\.fsmonitor' -- ':(glob)plugins/*/commands/*.md' ':(glob)plugins/*/agents/*.md' ':(glob)plugins/*/references/**' ':(glob)plugins/*/skills/**'`), each in `read-only-repos` §0's reason, none on a git call.
- **`read-only-repos` §0's clone test** already closes a neighbouring case: a directory laid out as a git directory and committed into a tree, whose committed `config` git would read and whose `core.fsmonitor` a `git status` there would run. A path taken from committed data or a `$REPOS_PATH` listing is a clone only where `test -e '<path>/.git'` passes before any git call names it, and `code-scanner` and `diff-summarizer` write every call `git -c safe.bareRepository=explicit -C …`, which refuses such a directory. It says nothing about a real `.git` whose `config` the operator did not write, which is this entry.
- **Three implementations, three subsets.** The status line, `backlog-lines.py` and `lineage.py` each carry a different part of the set, and nothing holds them together.
- **The copied-scripts rule** (`.claude/rules/workflows-core-bounded-run.md`; `.github/workflows/validate-catalog.yml`, *Every plugin's copied scripts are the same*): for each of `bounded.py`, `tree-snapshot.py` and `run-folder.py`, a plugin whose commands, agents or references name `scripts/<name>` must ship a copy, and every copy must `cmp` equal to `workflows-core`'s, which alone is self-tested. Its trigger is a prose mention; a module a script imports is not seen by it. `bounded-run.md` states that `${CLAUDE_PLUGIN_ROOT}` is the calling file's plugin, `workflows-core` for that plugin's references and agents, and that every bundled script needs Python 3.11 or newer — under which `python3 -I` implies `-P` and puts no script directory on `sys.path`, so a sibling module is loaded by path (`importlib.util.spec_from_file_location`), as `specs-git.py` already loads `session-branch.py` and its four modules.

## 4. Approaches

### Scripts

- **S-A: one shared file, copied by the rule.** `workflows-core/scripts/git-read.py` (name open, P6) builds the environment and `-c` pairs of §5's inert read for a repository — the fixed keys, the enumerated driver keys, the version check — and names the diff flags; each script's git wrapper loads it by path and runs its reads under it. Copied verbatim into every plugin whose script imports it or whose prose calls it, `cmp`-equal to `workflows-core`'s, self-tested once against a hostile-config fixture. *Gains:* one implementation and one test for 15 call-site files; the next vector found is one edit. *Costs:* a fourth copied script in five plugins; the CI step gains an import trigger; a script that was one file loads a second; each of the 15 files still changes, at its wrapper.
- **S-B: the overrides written into each script.** Each wrapper carries the env and flags in place, as `backlog-lines.py` and the status line do, each script's selftest gains a hostile-config case. *Gains:* no new file, no import, each script lands alone. *Costs:* about fifteen copies of the same forty lines with nothing holding them equal, where the three that exist already disagree (§3).
- **S-C: a wrapper executable in place of `git`.** Scripts call `python3 git-read.py -C <repo> …` per call. *Costs:* a Python start per git call — `session-branch.py` alone makes dozens a run — and the same copying as S-A.

### Prose

- **P-A: one named form, run through the shared file.** The same file is also a command: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<repo>' <subcommand> <args…>` runs the read under the inert set, inserting the diff flags after `diff`, `log` and `show`, and `--ignore-submodules=dirty` after `diff-files` and `diff-index`, and refusing any subcommand outside a read allowlist. A workflows-core reference section states it once; each site cites it. It is `bounded.py`'s pattern exactly, and the existing CI trigger already covers a prose call.
- **P-B: per-call flags at each site.** The fixed keys inline at all 454 lines. *Costs:* the filter drivers cannot be enumerated inline, so T2 stays; every site drifts on its own.
- **P-C: no prose change.** Prose keeps its reads; `read-only-repos` states the residual. *Costs:* `code-scanner`'s clean-tree test, the review-diff capture and every agent's read in a clone keep running T1, T2 and T6 in the repositories the operator did not open with git.

**Recommendation: S-A with P-A** — one file that is both the module the scripts load and the command prose runs, under the copied-scripts rule. The status line stays as it is: it is bash, latency-bound, already carries the set, and runs no `log`.

## 5. The design, on the recommended answers

### The inert read

A read that runs nothing a repository's configuration names. For a repository `<repo>`:

- **Fixed keys, as `-c`** (any git the family supports): `core.fsmonitor=false`, `core.hooksPath=/dev/null`, `log.showSignature=false`, `diff.ignoreSubmodules=dirty`.
- **Enumerated keys, through `GIT_CONFIG_COUNT`**, numbered after any entries the caller set: every `filter.<d>.clean`, `.smudge` and `.process` the configuration git reads at `<repo>` holds, in any scope, set empty, and every `filter.<d>.required` set false (`_filter_overrides`' set plus `smudge`, for `cat-file --filters` and the work-tree forms); every `merge.<d>.driver` set empty, for the `merge-tree` callers (a path routed to one then reports a conflict).
- **The version check**, the status line's: where any key was enumerated, `git config --get <one of them>` under the environment must print nothing; otherwise the read is not made and the caller reports it not run (P3).
- **Environment**: `GIT_OPTIONAL_LOCKS=0`, `GIT_NO_LAZY_FETCH=1`, `GIT_ALLOW_PROTOCOL=none`, `GIT_TERMINAL_PROMPT=0`; the caller's `GIT_EXTERNAL_DIFF` removed. A caller that sets `GIT_INDEX_FILE` or `GIT_OBJECT_DIRECTORY` on purpose (`lineage.py`'s capture, the review-diff capture) keeps them.
- **Flags no configuration value can replace** (§2, T4 and T5): `--no-ext-diff --no-textconv` on every `diff`, `log -p`, `show <commit>`; `--no-textconv` on `blame`; `--ignore-submodules=dirty` on `diff-files` and `diff-index`.

### Call sites by kind

- **Plain reads** (most of §1.2): run under the inert read; their answers do not change in a repository with no filter, merge driver, `diff.external` or `log.showSignature`, and become right where the operator's own `diff.external` or `log.showSignature` broke them.
- **Filter-semantic reads** — `session-branch.py`'s `worktree_blob` (`diff-files` fast path, then `hash-object --path`) and `cat-file --filters` :668, :741; `lineage.py`'s capture; `proposal-record.py`'s `hash-object -- <paths>`. Their answer is by definition what a filter produces. On D3's recommended answer each first asks `check-attr -z filter -- <path>` under the inert read (as `evidence-check.py` :389 already asks), and where a driver the configuration defines applies to the path, reports the path unreadable rather than running the driver or answering without it.
- **Refresh-dependent reads** — `worktree_blob`'s `diff-files --quiet`, after `status` stops refreshing the index (P2): it runs `update-index -q --refresh` under the inert read first, an index write in the specs repository the family writes anyway, with hooks off.
- **Writes** stay as they are on D4's recommended answer.

### What stays outside

A meant fetch's transport programs (D6); a write's hooks and filters (D4); a submodule's own configuration on the paths `--ignore-submodules=dirty` still reads (a gitlink's commit, read by ref resolution, which runs nothing); and any vector git adds after this measurement — the module's selftest is where the next one is added.

## 6. Decisions

### The maintainer's (each in the questions file)

- **D1 — How the fix is built.** (A) S-A with P-A, one shared file copied by the rule, module and command at once **(recommended)**; (B) S-B with P-B, the overrides written into each script and each prose site; (C) S-A for scripts only, prose left to D5's residual. *A:* a fourth copied script in five plugins and an import trigger in CI; one test. *B:* no new file; fifteen script copies and 454 prose sites to keep equal by hand, and no filter override in prose. *C:* as A, without the prose wrapper.
- **D2 — Which repositories.** (A) every read the family makes in every repository, the throwaway ones it creates aside **(recommended)**: the hostile case cannot be told from a clone (§1.4), and the operator's own `diff.external` and `log.showSignature` already break scripted reads in the specs repository; (B) only repositories the family reads without working in — `$REPOS_PATH` clones, docs and architecture repositories read for grounding, the hooks' working folder — leaving `$SPECS_PATH` and a command's code repository as they are, where the family's meant fetches already run the configuration's transport; (C) only the automatic reads (the two hooks) and the clones enumerated under `$REPOS_PATH`. *B* and *C* leave the correctness findings unfixed unless their two flags are added on their own.
- **D3 — Repositories that use filters legitimately (git-lfs).** (A) blank every driver in every scope on every inert read; a filter-semantic read tests `check-attr` first and reports a filtered path unreadable **(recommended)**; (B) blank every driver with no test: those reads answer as if the path had no filter (a touched LFS file reads changed; a captured blob differs from what `git add` stores); (C) blank only drivers defined in the repository's own configuration and keep the operator's global ones — git-lfs then still runs the `lfs.*` programs the repository's configuration names, which is why the status line rejected it. Under every option a plain status in an LFS tree reads a touched, unchanged LFS file as changed — failing toward *changed*.
- **D4 — Writes.** (A) reads only **(recommended)**: the family's commits, ref updates, switches and restores keep the repository's hooks and filters — the operator's own `pre-commit` and git-lfs's `clean` on a commit stay in force, and a hostile configuration's hooks still run on the family's writes there, as on the operator's own; (B) also `core.hooksPath=/dev/null` on the internal plumbing writes no operator expects a hook from (`session-branch.py`'s `update-ref`, `read-tree -m -u`, `restore` in the landing and the lift), commit and push hooks kept; (C) every write too, which skips the operator's commit hooks and stores an LFS file's content where git-lfs would store a pointer.
- **D5 — Prose.** (A) every program-running read line (§1.3's 454, less narration) moves to the named form, after the scripts, clones and the working folder first, then the specs-repository reads **(recommended)**; (B) scripts only in this sweep, prose filed as an entry of its own with the residual stated in `read-only-repos`; (C) only the reads in clones and the working folder (`read-only-repos` §4, `code-scanner`, `code-grounder`, `grounding-verifier`, `scan-refresh`, `diff-summarizer`, `docs-auditor`, `docs-grounder`, the review-diff capture), the specs-repository reads left to the scripts that already make them.
- **D6 — Meant fetches.** (A) filed as an entry of its own, GIT-FETCH-CONFIG, with §2's measurement **(recommended)**; (B) joined to this sweep: `GIT_ALLOW_PROTOCOL` limited to the transports a remote may use, `GIT_SSH_COMMAND` set over `core.sshCommand`, a credential helper left (an empty `credential.helper` also drops the operator's own); (C) neither — *Until then*'s advice to read a foreign `.git/config` first stands for it. Prose names `git fetch`, `pull` or `ls-remote` on 82 lines in 36 files (`git grep -c -E '\bgit( -c [^ `]+| -C [^ `]+)* (fetch|pull|ls-remote)\b' -- ':(glob)plugins/*/commands/*.md' ':(glob)plugins/*/agents/*.md' ':(glob)plugins/*/references/**'`); `session-branch.py`, `specs-git.py` and `specs_git_handoff.py` fetch and push through `git_bounded`.

### The planner's (rulings the plans take; the maintainer may overturn any)

- **P1 — Partial clones: no lazy fetch.** Every inert read carries `GIT_NO_LAZY_FETCH=1` and `GIT_ALLOW_PROTOCOL=none`; a read that needs a missing blob fails, and its caller reports the path unreadable. Six places already rule so — `phase-handoff` §3.6 for the gates, `backlog-lines.py`, `weakness-classes.py`, `evidence-check.py`, `key-discovery.py`, the status line — so this extends a rule rather than making one.
- **P2 — `--no-optional-locks` joins, by construction.** `GIT_OPTIONAL_LOCKS=0` is in the set because it also stops `post-index-change` on a `status`; the lead in *Until then* is closed by the same edit at the same sites. A caller that relied on a status refreshing the index refreshes explicitly (§5, *Refresh-dependent reads*).
- **P3 — A git before 2.31.** The status line's rule: the fixed keys go by `-c`, which every git reads; where an enumerated key exists and git does not read `GIT_CONFIG_COUNT`, the read is not made and the caller reports it not run, naming the git version. Where none exists, the read runs. The population was not measured; the family already feature-detects git 2.40 for `merge-tree --merge-base` (`session-branch.py`'s `replay_ok`) and states no lower floor, so a git before 2.31 is reachable in principle.
- **P4 — Tests.** The shared file's `--selftest` builds Appendix A's hostile configuration in a temporary directory and asserts, for each of T1–T9 and the submodule case, that the marker is absent under the inert read and present without it (so a fixture that runs nothing fails the test); the version check is tested with a stub git that ignores `GIT_CONFIG_COUNT`. Each converted script's own selftest gains one case: its read in a repository whose `core.fsmonitor`, a filter driver and `log.showSignature` with `gpg.program` write markers. `session-branch.py`'s wrapper is reached by `specs-git.py`'s selftest, so mutants in `scripts/selftests/specs-git-mutants.json` name the wrapper's lines that pass the set (each killed by a hostile-config check before it is added). CI gains the module's selftest step and the import trigger.
- **P5 — The status line is left as it is.** It already carries the set its reads need.
- **P6 — Names and home.** The file `scripts/git-read.py`; the form "the inert read"; its statement a new section of `workflows-core:read-only-repos` (§9), which already owns write-free reading for writable clones as well as read-only mounts and is cited by the clone readers; the copied-scripts rule in `.claude/rules/workflows-core-bounded-run.md` names the fourth script.

## 7. Batch shape

Other sessions merge to `main` often, and GIT-G1's follow-ups are in flight in `specs-git.py` and its modules, so the sweep lands in small pieces, each releasing as few plugins as it can. On the recommended answers:

1. **B1 — the shared file** (`workflows-core` alone): `scripts/git-read.py` with its selftest; `validate-catalog.yml`'s copied-scripts step (the fourth name, the import trigger) and a selftest step; `read-only-repos` §9; the rules file; its docs entry; CHANGELOG and version. About 7 files, no consumer yet, so nothing else moves.
2. **B2a — the copied readers** (`workflows-core`, and the copies in `dev-workflows`, `docs-workflows`, `product-workflows`, `security-workflows`): `tree-snapshot.py`, `run-folder.py` and `lineage.py` onto the inert read, with `git-read.py` copied into each plugin that now imports it. 3 hand-edited files, 6 copies, 4 module copies; five plugins release.
3. **B2b — the specs repository's scripts** (`workflows-core`): `session-branch.py`'s `git()` routes reads through the inert read by a subcommand allowlist, writes untouched; `specs-git.py`'s `branch_merged` flags; the filter-semantic and refresh-dependent sites; selftest cases and mutants. Scheduled after GIT-G1's follow-ups land, since it edits their files. About 3 files plus the selftest and mutants file.
4. **B3 — one batch per plugin** for the rest of the scripts and hooks: `dev-workflows` (`secret-scan.py`, `preload-context.sh`, which calls `git-read.py` as a command); `docs-workflows` (`backlog-lines.py` :3265, `key-discovery.py`, `changelog-owners-reminder.py`); `product-workflows` (`proposal-record.py`, `evidence-check.py`, `architecture-harvest.py`, `architecture-apply.py`); `security-workflows` (`register.py`). 1–4 files each, one plugin each.
5. **B4… — prose, per plugin**, the reads in repositories the operator did not open first: `workflows-core` (`read-only-repos` §4, `code-scanner`, `scan-refresh`, `grounding-format`, `docs-grounding`, `architecture-grounder`, `docs-grounder`), `product-workflows` (`code-grounder`, `grounding-verifier`), `docs-workflows` (`diff-summarizer`, `docs-auditor`), `dev-workflows` (the review-diff capture: `/implement`, `/fix`, `/upgrade`, `/vuln`, `test-writer`, `context-management`); then each plugin's specs-repository and working-folder reads, a plugin per batch, sized by §1.3's per-file list (Appendix B prints it).

### What the build owes besides the code

- **Claim sweeps** (`.claude/rules/claim-sweep.md`): `to-fix.md`'s *Until then* (a clone copies no config; read a foreign `.git/config` first) and the entry itself as each batch lands; `bounded-run.md`'s and the rules file's "three" copied scripts; `read-only-repos` §4's clean-tree test; any sentence that says a read "writes nothing" or "runs nothing" where it did — searched by subject (each script and reference named in §1.2 and §1.3), counted before and after.
- **New entries** on the recommended answers: GIT-FETCH-CONFIG (D6), and the correctness findings recorded in the batch that fixes them (`branch_merged` test 3 under a global `diff.external`; scripted log reads under `log.showSignature`).

## Appendix A — the lab

Run in an empty scratch directory; every path is under it, and `HOME`, `GIT_CONFIG_GLOBAL=/dev/null` and `GIT_CONFIG_NOSYSTEM=1` keep the operator's own configuration out.

- `bin/mark <tag>` appends `<tag>` to `marks` and passes stdin through (`exit 1` for the fsmonitor, so git falls back to a full scan); `bin/gpg-mark` and `bin/ext-mark` the same with no argument, since git runs `gpg.program` and an `ext::` command without a shell; a `hooks/` directory with every hook writing `hook:<name>`.
- `src`: three commits — `a.txt` and a binary file under `.gitattributes` `* filter=evil diff=evil`, then a change, then a commit whose object carries a `gpgsig` header (made with `hash-object -t commit -w`), so a signature-verifying `log` asks `gpg.program`.
- `r`: a clone of `src` with a local change, then a `.git/config` the operator did not write: `core.fsmonitor`, `core.hooksPath`, `filter.evil.clean`/`smudge`, `diff.external`, `diff.evil.textconv`, `log.showSignature=true`, `gpg.program`, `core.pager`, `merge.evil.driver`.
- `pc`: a blobless clone (`--filter=blob:none`, `uploadpack.allowFilter` on `src`) whose `remote.origin.url` is then `ext::<bin/ext-mark>` with `protocol.ext.allow=always`, or `src`'s path with `remote.origin.uploadpack` naming a marker.
- `sup`: a superproject with one submodule whose own config (`.git/modules/sub/config`) names a fsmonitor and a filter its own `.gitattributes` routes to.
- Each case: `touch` the work-tree files (so a work-tree read must hash again), remove `marks`, run one git command with stdin from `/dev/null` (a hook reading stdin otherwise eats the case list), print the sorted markers.

## Appendix B — the prose classifier

Python, run from the repository's top level; it prints §1.3's class totals, then the program-running read lines per plugin and per file.

```python
import re, subprocess, collections
files = [f for f in subprocess.run(["git", "ls-files", "-z", "--",
         ":(glob)plugins/*/commands/*.md", ":(glob)plugins/*/agents/*.md",
         ":(glob)plugins/*/references/**", ":(glob)plugins/*/skills/**"],
         capture_output=True, text=True).stdout.split("\0") if f]
SUB = ("status|diff|diff-files|diff-index|diff-tree|log|show|blame|grep|ls-files|add|update-index|hash-object|"
       "check-ignore|check-attr|cat-file|stash|restore|checkout|switch|read-tree|write-tree|merge-tree|merge|commit|"
       "reset|worktree|fetch|pull|push|rev-parse|ls-tree|for-each-ref|merge-base|rev-list|symbolic-ref|branch|config|"
       "remote|show-ref|update-ref|rm|mv|apply|rebase|cherry-pick|tag|clone|init|gc|patch-id|cherry|archive|"
       "commit-tree|ls-remote")
pat = re.compile(r'\bgit((?:\s+(?:-c\s+\S+|-C\s+(?:"[^"]*"|\'[^\']*\'|\S+)|--no-optional-locks|--literal-pathspecs'
                 r'|--no-pager))*)\s+(' + SUB + r')\b([^`\n]{0,160})')
def cls(sub, rest):
    if sub in ("status", "diff-files", "update-index", "blame", "stash"): return "worktree"
    if sub == "diff": return "diff-cached" if re.search(r"--cached|--staged", rest) else "diff"
    if sub in ("diff-index", "ls-files", "check-ignore", "check-attr", "write-tree", "diff-tree", "grep", "read-tree"):
        return "index"
    if sub == "show":
        first = rest.strip().split()[0] if rest.strip() else ""
        return "blob" if re.match(r'^[\'"`]?\S*:\S*', first) and not first.startswith("--") else "log/show"
    if sub == "log": return "log/show"
    if sub == "hash-object": return "none" if "--stdin" in rest or "--no-filters" in rest else "hash-path"
    if sub == "cat-file": return "filters" if "--filters" in rest or "--textconv" in rest else "blob"
    if sub in ("rev-parse", "ls-tree", "for-each-ref", "merge-base", "rev-list", "symbolic-ref", "config", "remote",
               "show-ref", "patch-id", "cherry"): return "objects"
    return "write"
READ = {"worktree", "diff", "diff-cached", "index", "log/show", "hash-path", "filters"}
lines = collections.defaultdict(set)
for f in files:
    try: text = open(f, encoding="utf-8", errors="replace").read()
    except IsADirectoryError: continue
    for n, line in enumerate(text.split("\n"), 1):
        for m in pat.finditer(line):
            c = "write" if m.group(2) == "add" else cls(m.group(2), m.group(3))
            lines[c].add((f, n))
for c, s in sorted(lines.items()): print(c, len(s), "lines", len({f for f, _ in s}), "files")
any_read = set().union(*(lines[c] for c in READ))
print("any program-running read:", len(any_read), "lines", len({f for f, _ in any_read}), "files")
per_file = collections.Counter(f for f, _ in any_read)
for p in sorted({f.split("/")[1] for f in per_file}):
    mine = {f: k for f, k in per_file.items() if f.split("/")[1] == p}
    print(p, sum(mine.values()), "lines in", len(mine), "files")
for f, k in sorted(per_file.items()): print(k, f)
```
