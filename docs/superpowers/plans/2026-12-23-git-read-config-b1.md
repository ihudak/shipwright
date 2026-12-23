# GIT-READ-CONFIG B1 — the shared inert-read file — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship `plugins/workflows-core/scripts/git-read.py` — the inert read, a module scripts load and a command prose runs — with a self-test that builds a hostile configuration, its CI wiring, its statement in `workflows-core:read-only-repos` §9 and the copied-scripts rule naming it, in `workflows-core` alone and with no consumer converted.

**Architecture:** One standard-library Python file. `inert(repo)` builds one repository's read environment: it enumerates the filter, merge-driver and hook keys git reads there, sets each off through `GIT_CONFIG_COUNT`, and reads them back, refusing where git did not apply them. `argv()` and `run()` put a git read under it, with the fixed `-c` pairs and the flags no configuration value can replace. `filtered()` is D3's `check-attr` test. The command form adds an allowlist and the refusals, then becomes git. `--selftest` asserts each vector's marker present under plain git and absent under the inert read.

**Tech Stack:** Python ≥ 3.11 standard library; git (measured here on 2.56.1); bash for the CI step.

**Spec:** `docs/superpowers/specs/2026-12-23-git-read-config-design.md` — §5 *The inert read*, §6 (D1–D6, P1–P6), §7 item 1 and *What the build owes besides the code*, Appendix A — with the maintainer's answers in `docs/superpowers/specs/2026-12-23-git-read-config-questions.md` (last section). The decisions are settled. Where this plan's set differs from §5's, *Rulings* below says why, with the measurement.

## What the plan measured that the design did not

Measured on 2026-12-23, git 2.56.1, in throwaway repositories, each read made under §5's exact set (its four `-c` keys, its enumerated keys, its environment and its flags). Each of these still ran a program:

| | Configuration | Read | Ran | What stops it (measured) |
|---|---|---|---|---|
| M1 | `submodule.<name>.ignore=none`, in `.git/config` or in a **committed `.gitmodules`** | `status` | the submodule's own filter `clean` — the setting overrides `diff.ignoreSubmodules` | `--ignore-submodules=dirty` as a flag |
| M2 | `diff.submodule=diff` | `diff`, `log -p`, `show` where a gitlink changed | the submodule's own `diff.<d>.command`, in a child git the outer `--no-ext-diff` does not reach | `-c diff.submodule=short` |
| M3 | `format.pretty=%G?` | `log`, `show` with no `--format` | `gpg.program`, whatever `log.showSignature` says | `-c format.pretty=medium` |
| M4 | `hook.<name>.command` with `hook.<name>.event=post-index-change` (git's config-defined hooks) | `update-index --refresh` (`status` and `diff` are held by `GIT_OPTIONAL_LOCKS=0`) | the command, whatever `core.hooksPath` says | `hook.<name>.enabled=false` for each name |
| M5 | `core.pager` or `pager.<cmd>`, stdout a terminal | any paged read — the command form run by hand | the pager | `--no-pager` |
| M6 | a driver's or hook's name holding a byte that is not UTF-8, under a UTF-8 locale | every read the design's enumeration serves | the filter, merge driver or hook: git matches `config --get-regexp` in the caller's locale, where `.*` stops at such a byte, so the key is never listed | listing the whole configuration (`config -z --list`) and matching in Python |
| M7 | `core.alternateRefsCommand` | `rev-list` and `log` given `--alternate-refs`, as an argument or on `--stdin` | the command | `-c core.alternateRefsCommand=/dev/null` |
| M8 | the caller's own argument | `log --format=%G?`, or `=<name>` naming the configuration's `pretty.<name>`; `for-each-ref --format='%(signature)'` | gpg | `gpg.program`, `gpg.x509.program` and `gpg.ssh.program` set to `/dev/null` |
| M9 | the caller's own argument | `status -v`; `diff-tree --textconv`; `<subcommand> --help` | the textconv; `man.<tool>.cmd` | a refusal, no setting holding them |

M6 is a defect in what already ships, too: measured, the status line ran a filter so named under `LC_ALL=C.UTF-8` and not under `LC_ALL=C`, and `backlog-lines.py`'s `_filter_overrides` enumerates by the same kind of pattern (read, not run). Task 4 files both.

M3 matters most in the prose batches: 86 prose and script lines in 41 files name a `log` or a `show` with no `--format` (a regex over the commands, agents, references, skills, scripts and hooks). No line names any spelling of M8 or M9.

The design's populations, re-measured after merging `origin/main` at `2e848a580`, which added `product-workflows`' `architecture-init.py` (a `status` and a `log` of a clone): the entry's script recipe gives **30** files (29 at the design's base), of which 25 make a program-running read; Appendix B's classifier gives **456** prose lines in **87** files (454 in 86).

## Global Constraints

- Worktree `/home/ihudak/dev/ai-tools/shipwright/.worktrees/git-read-config`, branch `fix/git-read-config`. Run `git branch --show-current` before every commit; it must print `fix/git-read-config`. Never `git checkout` or `git switch` there, never a bare `git stash`, never push, merge to `main` or open a pull request.
- Every commit message ends with exactly this one trailer line: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`
- `.claude/` is globally gitignored: stage a rules file with `git add -f`.
- Scratch files under `/tmp/claude-1000/s/143791347704/scratchpad/gitg1/grc/b1/`, `TMPDIR` set to its `tmp/`. Hostile-config repositories exist only in temporary directories, removed at the end.
- Python 3.11 or newer, standard library only. Nothing runs at import: a script loads the file by path (`importlib.util.spec_from_file_location("git_read", …)`), since `python3 -I` puts no script directory on `sys.path`.
- The file holds the literal `"--selftest"` (`scripts/selftests/run-shipped.py` finds it by that and runs it on macOS), so the self-test uses no GNU-only tool.
- In a `references/` file, no `$NAME` form of an uppercase variable but `${CLAUDE_PLUGIN_ROOT}` (check 5): `GIT_CONFIG_COUNT`, never `$GIT_CONFIG_COUNT`. User pages under `plugins/*/docs/` carry no `§` and no `<plugin>:<name>` reference id (check 25).
- Never name the organisation the plugin was extracted from; never the user's name, email or hostname. No `claude plugin update` command is written for anyone. A generated file is never edited by hand.
- Prose is never hard-wrapped. Every number written into the tree comes from a command run in this batch.

## Review Focus

1. **A repository with nothing hostile in it**: `status`, `log`, `show` and a two-revision `diff` must answer byte for byte as plain git does — `plain_answers`.
2. **A caller that already set `GIT_CONFIG_COUNT`**, or whose `GIT_CONFIG_PARAMETERS` sets a filter: its entries must survive and still apply; one that beats an override must stop the read, not be read past — `caller_count_kept`, `caller_parameters_refused`.
3. **A driver, merge-driver or hook name holding `=`, a space or a byte that is not UTF-8**: `-c` cannot carry the first, a regex misses the last — `odd_names`.
4. **A git that reads no `GIT_CONFIG_COUNT`** (before 2.31): no read where a key was enumerated, naming git's version; the read where none was — `old_git_refused`, `old_git_runs`.
5. **A path a legitimate filter covers** (git-lfs): `hash-object` must say the path cannot be read, never hash it unfiltered, `--path <p>` as two arguments included; a driver only attributes name is no filter; and the family's own `hash-object -t tree /dev/null` and `hash-object --path=<page> -- <a file outside the repository>` must still answer — `filtered`, `cli_hash_object`.

---

### Task 1: Baseline (measurement only, no commit)

**Files:** none in the repository. `census.py`, `census-before.txt` and `baseline.md` in the scratch directory.

- [ ] **Step 1: Run the chain** (without the docs self-test) in a detached snapshot of the merge commit. Expected: `CHAIN_EXIT=0`.
- [ ] **Step 2: Run the census** — `python3 census.py <worktree>`: seven strings `C1`–`C7` the batch makes false, counted wrap-insensitively over claim-sweep refinement 4's scope plus `.github/` and `scripts/`, and the subject probes. Expected: `C1`–`C4`, `C6`, `C7` 1 each; `C5` 2, one of them `workflows-core-run-folder.md`'s own `paths:`, which stays; `git-read` and `inert read` 0.
- [ ] **Step 3: Measure the import trigger's population** — for each of the four script names, the files under a plugin's `scripts/` or `hooks/`, other than that script, that name it, and whether the plugin ships it. Measured: `workflows-core` (`bounded.py` in `session-branch.py`, `specs-git.py` and `specs_git_handoff.py`; `run-folder.py` in `specs-git.py`) and `dev-workflows` (`run-folder.py` in `run-state.py`), each shipping its copy, so the wider trigger fails nothing today.

### Task 2: `git-read.py` — the module, the command and the self-test

**Files:**
- Create: `plugins/workflows-core/scripts/git-read.py` (mode 755, `#!/usr/bin/env python3`)

**Interfaces — produces.** The module, whose docstring is its reference:

- `FIXED: tuple[str, ...]` — `--no-pager`, then `-c` before each of `core.fsmonitor=false`, `core.hooksPath=/dev/null`, `log.showSignature=false`, `format.pretty=medium`, `gpg.program=/dev/null`, `gpg.x509.program=/dev/null`, `gpg.ssh.program=/dev/null`, `diff.submodule=short`, `core.alternateRefsCommand=/dev/null`, `safe.bareRepository=explicit`.
- `ENV: dict[str, str]` — `GIT_OPTIONAL_LOCKS=0`, `GIT_NO_LAZY_FETCH=1`, `GIT_ALLOW_PROTOCOL=none`, `GIT_TERMINAL_PROMPT=0`.
- `class NotRun(Exception)` — `str(e)` is the reason, one printable line.
- `@dataclass(frozen=True) class Inert` — `repo: str`, `env: dict[str, str]`, `drivers: frozenset[str]` (the filter drivers the configuration gives a `clean`, `smudge` or `process`).
- `inert(repo: str, env: Mapping[str, str] | None = None, timeout: float | None = None) -> Inert` — raises `NotRun`. `env` defaults to `os.environ`; every variable of it is kept (`GIT_INDEX_FILE`, `GIT_OBJECT_DIRECTORY` among them) but two, dropped: `GIT_EXTERNAL_DIFF`, and `GIT_CONFIG`, which points `git config` alone at another file, so the enumeration would read one configuration and the read another. Built once per repository and reused while its configuration stands.
- `flags(sub: str) -> tuple[str, ...]` — `diff`: `--no-ext-diff --no-textconv --ignore-submodules=dirty`; `log`, `show`: `--no-ext-diff --no-textconv`; `blame`: `--no-textconv`; `status`, `diff-files`, `diff-index`: `--ignore-submodules=dirty`; any other: none.
- `argv(read: Inert, sub: str, *args: str) -> list[str]` — `["git", "-C", read.repo, *FIXED, sub, *flags(sub), *args]`.
- `run(read: Inert, sub: str, *args: str, **kw) -> subprocess.CompletedProcess` — `subprocess.run` of `argv(…)` under `read.env`, stdin `DEVNULL` unless the caller passes `stdin` or `input`.
- `filtered(read: Inert, paths: Sequence[str], timeout: float | None = None) -> list[str]` — the paths, in order, that a driver in `read.drivers` applies to; raises `NotRun` where `check-attr` does not answer in its form, as for a path outside the repository; makes no git call where `paths` or `read.drivers` is empty.

**Interfaces — produces.** The command: `git-read.py -C <repo> <subcommand> [<arg>…]`, and `git-read.py --selftest`. Where the read is made, the process becomes git (`os.execvpe`), so its output, exit code and signals are git's own. Where nothing is read, it exits **125** with one line on stderr per reason: `git-read: usage: <why>`, `git-read: not run (<reason>)` or `git-read: unreadable (a filter driver applies): <path, as json.dumps writes it>`.

The lab's pieces are in `probe/probe.py`, `probe/probe2.py` and `probe/gpg.py` under the scratch directory: the scripts that measured the table above, to take fixtures from.

- [ ] **Step 1: Write the self-test first**, with the module's functions and `main` raising `NotImplementedError`. `selftest() -> int` prints `ok <case>`, `FAIL <case>: <detail>` or `SKIP <case>: <why>` per case, then `SELFTEST PASS (<n> cases, <s> skipped)` or `SELFTEST FAIL (<f> of <n> cases)`; exit 0 only on PASS. Every subprocess runs with every inherited `GIT_*` removed, `HOME` in the temporary directory, `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_CONFIG_NOSYSTEM=1`, stdin `/dev/null`. Work-tree files are touched and the marker file removed before each read.
  - **Vectors.** Table-driven. For each row: `<v>.plain` asserts plain `git -C <repo> <read>` leaves the marker; `<v>.inert` asserts `run(inert(repo), …)` leaves no marker at all and holds the row's *also*; `<v>.cli` asserts the same of the command, on every row not marked *module*.

    | `<v>` | Read | Marker | Also, under the inert read |
    |---|---|---|---|
    | `t1_fsmonitor` | `status --porcelain` | `fsmonitor` | |
    | `t2_clean` | `diff --quiet` | `clean` | |
    | `t2_process` | `status --porcelain`, a path routed to a `process` driver | `process` | |
    | `t3_smudge` *module* | `cat-file --filters HEAD:<file>` | `smudge` | |
    | `t4_external` | `diff` of two revisions, a path with no diff driver | `external` | |
    | `t4_command` | `diff` of two revisions, a path with `diff.<d>.command` | `command` | |
    | `t5_diff`, `t5_log`, `t5_show`, `t5_blame` | `diff` of two revisions, `log -p -1`, `show`, `blame`, on a path with `diff.<d>.textconv` | `textconv` | |
    | `t6_log` | `log --format=%H -1` of a signed commit, `log.showSignature=true` | `gpg` | stdout is `<id>\n`, stderr empty |
    | `t6_pretty` | `log -1` of it, `format.pretty=%G?` | `gpg` | stdout begins `commit <id>\n`, stderr empty |
    | `t6_asked_openpgp`, `t6_asked_x509`, `t6_asked_ssh` *module* | `log -1 --format=%G?` of a commit signed in each format | `gpg` | |
    | `t7_hooks_path` *module* | `update-index -q --refresh` | `hook-dir` | |
    | `t7_config_hook` *module* | the same; SKIP where `git hook list post-index-change` does not name the hook | `hook-config` | |
    | `t8_ext`, `t8_uploadpack` | `cat-file -p <missing blob>` in a blobless clone, its remote an `ext::` command, or a local path with `remote.origin.uploadpack` | `ext`, `uploadpack` | exit 128 |
    | `t9_merge` | `merge-tree --write-tree` of two conflicting branches, `merge.<d>.driver`; SKIP before git 2.38 | `merge` | exit 1 |
    | `sub_status`, `sub_diff`, `sub_diff_files`, `sub_diff_index` | `status --porcelain`, `diff`, `diff-files`, `diff-index HEAD` in a superproject whose committed `.gitmodules` sets the submodule's `ignore = none`, the submodule's own config naming a filter, its HEAD the recorded commit | `sub-clean` | |
    | `sub_inline` | `diff` of two revisions whose gitlink differs, `diff.submodule=diff`, the submodule's own config naming a `diff.<d>.command` | `sub-command` | |
    | `bare_dir` | `status --porcelain` in a directory laid out as a git directory, its `config` naming `core.fsmonitor` and `core.worktree` (`read-only-repos` §0's case); SKIP before git 2.38 | `bare-fsmonitor` | exit 128 |
    | `alternates` | `rev-list --stdin`, fed `--alternate-refs`, in a `clone --shared` | `alternates` | |
    | `odd_filter`, `odd_merge`, and `odd_hook` *module*, SKIP as `t7_config_hook` | `status --porcelain`, `merge-tree`, `update-index -q --refresh`, each driver or hook named `ev<byte 0xff>il`, under `LC_ALL=C.UTF-8` | `odd-clean`, `odd-merge`, `odd-hook` | |
    | `pager` | `log -1`, stdout a pseudo-terminal (`pty.openpty`), `core.pager` | `pager` | |

  - **The rest:**
    - `plain_answers` — in a clean clone, `status --porcelain`, `log -3`, `show HEAD` and `diff HEAD~2 HEAD~1`: stdout and exit code equal plain git's.
    - `index_unwritten` — after touching a file, plain `status` changes `.git/index`'s bytes; the inert `status` does not.
    - `env_set` — `inert(r, env)` for an `env` holding `GIT_EXTERNAL_DIFF`, `GIT_CONFIG` (an empty file) and `GIT_INDEX_FILE`: `.env` holds `ENV`'s four values and the caller's `GIT_INDEX_FILE`, and neither of the other two; and `t2_clean`'s read under that caller's `GIT_CONFIG` leaves no marker.
    - `caller_count_kept` — a caller's `GIT_CONFIG_COUNT=1` entry `user.name=caller`: `run(read, "config", "--get", "user.name")` prints `caller`, and `t2_clean`'s read leaves no marker.
    - `caller_parameters_refused` — a caller's `GIT_CONFIG_PARAMETERS` setting the filter's `clean`: `inert` raises `NotRun`.
    - `odd_names` — a driver named `we ird=x` with a `process` and `required = true`: `.env` carries `filter.we ird=x.process` with `""` and `filter.we ird=x.required` with `false`, each as one whole key.
    - `no_keys` — `inert(clean clone).env` holds no `GIT_CONFIG_COUNT` where the caller set none.
    - `config_unreadable` — a `.git/config` that does not parse: `inert` raises `NotRun`; the command exits 125 with a line beginning `git-read: not run (`.
    - `old_git_refused`, `old_git_runs` — a stub `git` first on `PATH` that unsets `GIT_CONFIG_COUNT` and execs the real git: in `r`, `inert` raises `NotRun` naming `git version …` and the command exits 125 with no marker left; in the clean clone, both run.
    - `filtered` — a path a defined driver covers is returned; one an undefined driver covers, and one no driver covers, are not.
    - `cli_hash_object` — exit 125, `git-read: unreadable` and no marker for each of `<covered>`, `-- <covered>`, `--path=<covered> --stdin`, `--path <covered> --stdin`, `--pat=<covered> --stdin`; exit 0 and an object id for each of `<uncovered>`, `--no-filters <covered>`, `--stdin`, `-t blob --stdin`, `-t tree /dev/null` and `--path=<uncovered> -- <a file outside the repository>`; and, in the clean clone, for `<a file outside the repository>`.
    - `cli_refused` — exit 125, a line beginning `git-read: usage:` and no marker for each of: no arguments; `status` with no `-C`; `-C <repo>` alone; the subcommands `commit`, `config`, `update-index`, `fetch`, `symbolic-ref`, `reflog`; each refused argument of Step 4's list, an abbreviation of each among them; `ls-files --help` with `man.viewer` and `man.<tool>.cmd` set; and `log --decorate-refs -- --textconv -p`, whose `--` is an option's value.
    - `cli_accepted` — `ls-files -- ./--textconv`, `grep %GOPATH%`, `diff --text`, `rev-list --objects --filter=blob:none HEAD`, `status --ignore-submodules=all`, `grep -v x` and `log -p -O<an order file that exists>` exit with git's own code, never 125.
    - `cli_becomes_git` — `grep <absent word>` exits 1; `cat-file --batch-check` reads the command's stdin.
- [ ] **Step 2: Run it to see it fail** — `python3 plugins/workflows-core/scripts/git-read.py --selftest`. Expected: every `.plain` case `ok` (a `.plain` failure is a broken fixture: fix it before going on), every other case `FAIL`, exit 1.
- [ ] **Step 3: Implement the module.**
  - **Enumerate**: `git -C <repo> <FIXED> config -z --name-only --list` under the base environment, the keys matched in Python: `filter.<d>.clean|smudge|process|required`, `merge.<d>.driver`, `hook.<n>.command`, `<d>` and `<n>` anything at all. Never `--get-regexp` (M6). A failure is `NotRun` with git's exit code and the first line of its stderr, unprintable characters replaced.
  - **Override**: each filter command and merge driver with an empty value; each `required` with `false`; each `hook.<n>.command` by `hook.<n>.enabled=false`. Keys are carried whole, once each, numbered after the caller's `GIT_CONFIG_COUNT` — an empty or absent one is 0, and one git cannot parse has already failed the enumeration.
  - **Read back** (P3, wider: every key, not one): under the final environment, `config -z --list` must give each overridden key its override as its **last** value; otherwise `NotRun`, naming `git --version`'s line and the first key that did not take, never a value (the listing holds the whole configuration, a remote's URL among it). No read-back where nothing was enumerated.
  - Decode git's output with `os.fsdecode`. A `git` that cannot be run and a timeout are `NotRun`.
  - `filtered`: `check-attr -z filter -- <paths>` through `run`; the answer must be exactly one `<path> NUL filter NUL <value> NUL` per path, read by position.
- [ ] **Step 4: Implement the command.** The first two arguments are `-C <repo>`, the third a subcommand of `status diff diff-files diff-index diff-tree log show blame grep ls-files ls-tree check-attr check-ignore cat-file hash-object rev-parse rev-list merge-base for-each-ref show-ref merge-tree`. Refuse, wherever it stands — a `--` can be the value of the option before it, so it ends no scan, and a path so named is written `./--textconv`:
  - `--help`, `--ext-diff`, `--textconv`, `--filters` and `--stdin-paths`, by any abbreviation git would take. `--text`, `--stdin` and `--filter=<spec>` are options of their own and pass, save on `cat-file`, where `--text` abbreviates `--textconv`; a `--filter` with no `=` is refused.
  - `--submodule=diff`, and `--ignore-submodules=<v>`, by any abbreviation, with a `<v>` other than `all` or `dirty`.
  - on `status`, `--verbose`, by any abbreviation, and a short-option group holding `v`.

  Then `inert(repo)`. Then, for a `hash-object` with no `--no-filters` and no `-t` but `blob`, `filtered()` of the path git looks attributes up at: `--path`'s value where one is given (`--path=<p>` or `--path <p>`, by any abbreviation), else each operand; none under `--stdin` alone. Restore `SIGPIPE`'s default before `os.execvpe`, since Python ignores it and git would inherit that.
- [ ] **Step 5: Run the self-test to see it pass.** Expected: `SELFTEST PASS`, 0 skipped on git 2.56.1. Record the line and the run time. Then load the file by path from `python3 -I -c …` and call `inert(".")` in the worktree: no output, no error.
- [ ] **Step 6: Prove each override is what stops its vector** (scratch copies only). A mutant per element, removed from a copy whose `--selftest` is then run: each `FIXED` element; each `ENV` entry; the `GIT_EXTERNAL_DIFF` and the `GIT_CONFIG` drop; `--list` turned back into `--get-regexp`; each enumerated kind (`clean`, `smudge`, `process`, `required`, merge driver, hook); the read-back; each flag of each subcommand. Every mutant must fail a case that names its vector, save these, recorded with their reason: `--no-ext-diff` on `log` and `show`, which run no external diff unless asked, so it fails nothing; `GIT_TERMINAL_PROMPT` and the `GIT_EXTERNAL_DIFF` drop, which fail `env_set` alone; and `GIT_NO_LAZY_FETCH` and `GIT_ALLOW_PROTOCOL`, each of which holds `t8_*` alone, so each single mutant fails `env_set` and the pair together fails `t8_*`. Any other survivor is a missing case: add it. Save the script as `mutants.py` and its table as `mutants.md` in the scratch directory.
- [ ] **Step 7: Commit** — `git add plugins/workflows-core/scripts/git-read.py`; subject `feat(workflows-core): git-read.py, the inert read — module, command and hostile-config self-test (GIT-READ-CONFIG B1)`.

### Task 3: CI and the copied-scripts rule

**Files:**
- Modify: `.github/workflows/validate-catalog.yml` (a step after *Self-test the run folder*; the step *Every plugin's copied scripts are the same*)
- Modify: `.claude/rules/workflows-core-bounded-run.md` (`paths:`, *Loaded when*, *Authority*)
- Modify: `CLAUDE.md` (the rules table's `workflows-core-bounded-run.md` row)

**Interfaces — consumes:** `python3 plugins/workflows-core/scripts/git-read.py --selftest`, exit 0 on pass.

- [ ] **Step 1: The self-test step**, named `Self-test the inert git read`, its comment in the file's style: what reads through it, and its silent failure modes — a program the repository's configuration names runs on a read, and a fixture that runs nothing passes every case, which is why each vector is first run with plain git.
- [ ] **Step 2: The copied-scripts step.** The loop gains `git-read.py`. A plugin needs its own copy where its commands, agents or references name `scripts/<name>`, as now, **or** a file under its `scripts/` or `hooks/`, other than `<name>` itself, names `<name>`; the second fails with `a script or hook names <name> but the plugin ships none`. The comment names the four scripts and both triggers, and says that a script loads `git-read.py` by path.
- [ ] **Step 3: Prove the step both ways** in a detached snapshot under the scratch directory, the step's `run:` body extracted to a scratch script: as committed, exit 0; `git-read.py` named in a comment of `plugins/docs-workflows/scripts/key-discovery.py`, exit 1 with the new error; the file copied there with one byte added, exit 1 with *differs*; an exact copy, exit 0; `git-read.py` named in `plugins/dev-workflows/hooks/preload-context.sh`, exit 1. Remove the snapshot. Record the five exits.
- [ ] **Step 4: The rule.** `workflows-core-bounded-run.md`: `paths:` gains `"plugins/*/scripts/git-read.py"`; *Loaded when* names it; *Authority* gains one sentence — `workflows-core` ships `scripts/git-read.py`, the inert read that `workflows-core:read-only-repos` §9 states, and no other plugin does until its first consumer lands — and the sentence stating what CI fails gains the second trigger. `CLAUDE.md`'s row gains `git-read.py` in its `paths:` cell.
- [ ] **Step 5: Regenerate both chains** (`mkchain.py`); each holds `git-read.py --selftest` once. Run `python3 scripts/validate-catalog.py` and `./scripts/check-docs.sh --root .`: exit 0 each.
- [ ] **Step 6: Commit** the three files (`git add -f` for the rule); subject `ci: the copied-scripts step names git-read.py and reads scripts and hooks; its self-test runs (GIT-READ-CONFIG B1)`.

### Task 4: The statement — `read-only-repos` §9, the docs entry, the claim sweep, `to-fix.md`

**Files:**
- Modify: `plugins/workflows-core/references/read-only-repos.md` (its second and third paragraphs; `## 9. The inert read`, after §8)
- Modify: `plugins/workflows-core/docs/reference/references.md` (the `read-only-repos.md` bullet)
- Modify: `.claude/rules/workflows-core-read-only.md` (*Authority*), `.claude/rules/workflows-core.md` (the list of scripts), `CLAUDE.md` (*Shared authorities*, the `read-only-repos` line)
- Modify: `docs/superpowers/to-fix.md`

**Interfaces — consumes:** the command's form, exit code, allowlist and refusals, `FIXED`, `ENV` and `flags()`, read from `git-read.py` **as committed**, never from this plan; Task 3's two triggers; `census.py` and `census-before.txt`.

- [ ] **Step 1: §9, *The inert read*.** Cited form for prose (P6), kept short, since every reader of the file loads it. It says:
  - what it is: a git read that runs no program the repository's configuration names; in which repositories: any, whatever its mount, the family's own throwaway ones aside (D2);
  - the call, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<repo>' <subcommand> <args…>`, with §0's quoting rule for the path, `-C .` for the working folder, and `${CLAUDE_PLUGIN_ROOT}` the plugin whose file makes the call, so that plugin ships its copy; a script loads the same file by path, its docstring naming the functions;
  - what it switches off, by kind, with the file named as the authority for the exact keys, so that the two cannot drift;
  - what it refuses, by kind, and exit 125 with its `git-read:` line — a caller treats it as a read that was not made, never as an empty answer;
  - what it answers differently, each line measured: a file under a filter the repository uses (git-lfs) reads as changed once touched, and `hash-object` of it is refused (D3); **a submodule's uncommitted edits do not show** in `status` or a `diff`, so a clean-tree test passes over them, and a submodule moved to another commit shows even where the configuration ignores it; a blob a partial clone lacks is never fetched (P1) — the read fails, save three that answer: `cat-file -e` exits 1 as for an absent path, `cat-file --batch-check` prints `missing`, and `ls-tree -l` prints `BAD` for the size; a `status` does not refresh the index (P2); a path both sides changed and a configured merge driver covers is a conflict in `merge-tree`, even where the driver or git would merge it; `log` and `show` with no `--format` print git's own default format; a signature is never checked, so a format that asks about one (`%G?`) answers `N` or `B` whatever the signature is;
  - what stays outside: a fetch, pull or push made on purpose, a write's hooks and filters (D4), a program git learns to run later;
  - that a read none of the callers has moved onto it yet still runs those programs, and that a reader who follows §1–§8 changes nothing until its own text writes this call; the callers are what `grep -rl 'git-read\.py' plugins/*/commands plugins/*/agents plugins/*/references plugins/*/scripts plugins/*/hooks` lists, this file and the script itself aside.
- [ ] **Step 2: The two opening paragraphs.** *Single source of truth* gains §9; *Nothing here restricts a writable mount* gains §9 among what a writable run reaches. Re-read both whole (the extent face), then §4's sentence on `--no-optional-locks` and §0's *Why `.git` first*: each must stay true beside §9.
- [ ] **Step 3: The docs bullet**: one or two sentences in a user's words on what the inert read is and what it answers differently, a submodule's uncommitted edits among it.
- [ ] **Step 4: The rules and `CLAUDE.md`.** `workflows-core-read-only.md`'s *Authority* names §9 and its citers' recipe; `workflows-core.md`'s list of scripts gains `git-read`; `CLAUDE.md`'s line gains *the inert read*. Each file stays under its size limit (`python3 scripts/validate-catalog.py` prints no new warning).
- [ ] **Step 5: The sweep.** Read each probe hit of `census-before.txt` with its whole paragraph, and record in `sweep.md` (scratch) what was edited or why it stays true: B1 converts nobody, so a sentence saying a read runs a program is still true. Re-run the census. Expected: `C1`–`C4`, `C6`, `C7` 0; `C5` 1 (the run-folder rule's own); each new form counted 1.
- [ ] **Step 6: `to-fix.md`.**
  - **GIT-READ-CONFIG** stays **Open**, narrowed to what is left: *The case* gains a sentence naming the design's §2 and this plan's table for the vectors beyond the three it lists; *The population* takes the re-measured figures; a new sub-bullet, **A defect in what ships**, records M6 for the status line and for `backlog-lines.py`'s `_filter_overrides`, each re-measured on the tree by running it, with its fix (list the configuration and match outside git, or `LC_ALL=C` on that one call) and who fixes it (the status line, which the design's P5 leaves alone, needs a batch of its own; `backlog-lines.py` B3); *What would fix it* becomes B2a, B2b, B3 (with `architecture-init.py`, which the design predates) and the prose batches in D5's order, each onto `scripts/git-read.py`, citing the design's §7; *Until then* stays, with one added sentence that a read can be made by hand through §9's call. Its owner line says that B1 shipped the shared file in `workflows-core` `@B1-VERSION@`, which Task 5 fills in.
  - **GIT-FETCH-CONFIG**, new, beside it, **Open** (D6): the case and measurement from the design's §2 *Meant fetches*, what was not measured there, the population by D6's recipe re-run now (85 lines in 37 files at the plan's review), D6 (B) as what would fix it and why a credential helper is left alone, and *Until then*.
  - The section's opening paragraph names the split.
- [ ] **Step 7: Run** `./scripts/check-docs.sh --root .`, `python3 scripts/validate-catalog.py`, `./scripts/check-id-grammar.sh --root .` and `python3 scripts/reference-parts.py check-parts`: exit 0 each.
- [ ] **Step 8: Commit** (`git add -f` for the rules); subject `docs(workflows-core): read-only-repos §9 states the inert read; GIT-READ-CONFIG narrowed, GIT-FETCH-CONFIG filed (B1)`.

### Task 5: Release

**Files:** `plugins/workflows-core/.claude-plugin/plugin.json` and the `workflows-core` entry of `.claude-plugin/marketplace.json` (`version` only; never reformat), `plugins/workflows-core/CHANGELOG.md`, `docs/superpowers/to-fix.md` (`@B1-VERSION@`).

- [ ] **Step 1: Sync.** `git fetch -q origin`; where `origin/main` moved, merge it, and re-run what the merge touches.
- [ ] **Step 2: The version**: the next minor above what `git show origin/main:plugins/workflows-core/.claude-plugin/plugin.json` holds.
- [ ] **Step 3: The CHANGELOG section**, dated, in the file's form: *Added* (the script, §9), *Changed* (the reference's opening, the docs bullet), *Changed — the repository's instruction files (not shipped in any plugin)*, *Known limits* (nothing reads through it yet). No bullet in `plugin-updates-coupling.md` (R8).
- [ ] **Step 4: Fill `@B1-VERSION@`**: 1 hit before, 0 after, over the whole repository, this plan aside.
- [ ] **Step 5: Commit**, subject `release(workflows-core): <version> — the inert read (GIT-READ-CONFIG B1)`, then run the **full** chain in a detached snapshot. Expected: `CHAIN_EXIT=0`.

**The final whole-branch review and its fix wave come here, before Task 6.**

### Task 6: The verification record — written last

**Files:** Create `docs/superpowers/verification/2026-12-23-git-read-config-b1.md`

- [ ] **Step 1: Sync** as in Task 5; where `main` moved, re-derive the version.
- [ ] **Step 2: Re-derive every value** against the head being verified, never from this plan: the commits; the self-test's cases and tally, and the vectors plain git ran; the mutant table; the CI step's five probes; the census before and after; the version; the full chain's exit code and time.
- [ ] **Step 3: Write the record** — what shipped, the evidence, the rulings with their cost if wrong, the parked findings, what the landing must confirm — and commit it, subject `docs(verification): GIT-READ-CONFIG B1, written last`.

## Rulings

- **R1 — The set is wider than §5's list: M1–M8 join it.** §5 defines the inert read as one that "runs nothing a repository's configuration names"; the plan's table shows its list falling short of that, and §5 itself says the self-test is where the next vector goes. M6–M8 join on the plan review's measurements. *Cost if wrong:* settings that change nothing in a repository that does not use them, save that `log` and `show` with no `--format` ignore an operator's own `format.pretty`, and a `diff` ignores their `diff.submodule`.
- **R2 — `--ignore-submodules=dirty` as a flag replaces `-c diff.ignoreSubmodules=dirty`.** The flag covers the same two commands and holds where the key does not (M1); the key kept beside it would be an override no test could tell apart. *Cost if wrong:* a repository, or an operator, that ignores a submodule altogether (`ignore = all`) sees it listed once it moves to another commit; a caller's own `--ignore-submodules=all` still wins.
- **R3 — `safe.bareRepository=explicit` joins.** The command takes no `-c` of its caller's, so `code-scanner` and `diff-summarizer`, which `read-only-repos` §0 has write that setting on every call, would lose it when a later batch moves them. *Cost if wrong:* a read made inside a bare repository found without `GIT_DIR` fails loudly, exit 128.
- **R4 — The read-back checks every overridden key**, where §5 asks for one. The same single call; it also catches a caller's `GIT_CONFIG_PARAMETERS`, which git reads after `GIT_CONFIG_COUNT`. *Cost if wrong:* none.
- **R5 — The command refuses only what no setting holds** (Step 4's list): what would switch a program back on, or, for `--filters` and `--stdin-paths`, ask for the filtered answer D3 rules out. Signature formats, `--alternate-refs` and `grep -O` are not refused, since `FIXED` holds each. No present line asks for a refused form. *Cost if wrong:* a prose batch that needs one adds it in one place.
- **R6 — One exit code, 125, for every read not made.** git's own reads use 1, 2 (`show-ref --exists`, `diff --check`), 128 and 129, so the family's usual 2 would be ambiguous here; 125 is what GNU `timeout` uses for its own failure, and `bounded.py` never returns it of itself. *Cost if wrong:* a caller that must tell the three reasons apart reads the line on stderr.
- **R7 — The import trigger covers all four scripts**, not `git-read.py` alone: one rule, and Task 1 measured no plugin it would fail. *Cost if wrong:* a script that names one of them in a comment must ship a copy.
- **R8 — No `plugin-updates-coupling.md` bullet.** No other plugin reads the new file, so no pair of releases can lag. The first batch with a consumer writes one. *Cost if wrong:* none.
- **R9 — The status line's defect (M6) is filed, not fixed here.** The brief leaves the status line out of B1 and P5 leaves it as it is; P5's reason, that it already carries the set its reads need, is false for a name no regex matches, so the maintainer is told. *Cost if wrong:* the status line runs such a filter until its batch lands, as it does today.
- **R10 — No docs page of its own.** `check-docs.sh` inventories commands, agents, references, hooks, skills and variables, not scripts; the script's docs entry is the bullet of the reference that states it.

## Plan review (2026-12-23, one fresh reviewer, before Task 1)

One Critical, six Important and seven Minor findings, all taken; the ones that changed the shipped set were re-measured before they were folded in.

- **C1, I2, I3**: M6, M7 and the `GIT_CONFIG` drop above. **I1**: `--help` refused.
- **I4**: `hash-object`'s filter test narrowed to the path git looks attributes up at, so the review-diff capture's `hash-object -t tree /dev/null` and three prose sites' `--path=<page> -- <file outside>` still answer.
- **I5**: §9's list of changed answers corrected (submodules, the partial clone's three answering reads, merge drivers). **I6**: R9.
- **M1**: ruled further than asked — the signature refusals are dropped, `FIXED` holding them. **M2**: the refusals scan every argument, `--` or not, which is simpler than telling a real `--` from an option's value; the cost is a path or pattern spelled like a refused option, written `./--textconv` or `[-]-textconv`. **M3–M7**: folded in where they fall.
