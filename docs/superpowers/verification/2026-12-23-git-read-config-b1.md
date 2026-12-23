# GIT-READ-CONFIG B1 — the shared inert-read file — `workflows-core` 1.127.0 — verification record

**Plan:** `docs/superpowers/plans/2026-12-23-git-read-config-b1.md`, six tasks, with rulings R1 to R10. **Spec:** `docs/superpowers/specs/2026-12-23-git-read-config-design.md`, with the maintainer's answers in the `-questions.md` beside it.

## 1. What shipped

`plugins/workflows-core/scripts/git-read.py`, a git read that runs no program the repository's own configuration names, as a module and a command, with a `--selftest` that builds hostile configurations; a CI step running that self-test; the copied-scripts step and its rule naming the file and reading `scripts/` and `hooks/`; `workflows-core:read-only-repos` §9, *The inert read*; and `to-fix.md`'s GIT-READ-CONFIG narrowed, with GIT-FETCH-CONFIG filed. **No read in the family goes through it yet.**

**Heads.** `b91670c37` is the head the full chain ran on. `35bfab1a1` is the head that lands, before this record's own commit, which touches `docs/superpowers/` only. Two commits' worth separates them: `a2eff8af1`, which touches `docs/superpowers/to-fix.md` alone, and `35bfab1a1`, the merge of `origin/main` at `511745ce8` (`workflows-core` 1.124.2, `product-workflows` 3.103.1, `/update-spec`'s prose). `git diff --name-only b91670c37 35bfab1a1` names 11 files and nothing under `scripts/`, `.github/`, `.claude/`, `CLAUDE.md`, `.gitattributes` or any plugin's `scripts/`, `hooks/` or `skills/`, which is why the self-tests' results, and the CI step's probes, stand on the landing head. **Base:** `origin/main` at `511745ce8`; `git ls-remote origin refs/heads/main` printed `511745ce8fdb6b9460ee58f182e5674a3c545e46` when this record was brought to this head, and `git merge-base origin/main HEAD` printed the same. **Version:** 1.125.0, still the next minor above the 1.124.2 that `git show origin/main:plugins/workflows-core/.claude-plugin/plugin.json` holds; `plugin.json` and the `marketplace.json` entry both hold 1.125.0, and the `CHANGELOG.md` section is dated 2026-12-23. The batch was first released as 1.123.0 above `9a0da2ddc` (`d8bbb11a3`, `origin/main` merged at `9d9b9f3ab`); it was renumbered (`f210e9758`, `b91670c37`) because `main` moved while the chain ran on `6951a995f` and had by then published 1.123.0, 1.124.0 and 1.124.1 itself. No other plugin's files change. `git diff --stat origin/main..HEAD`: 15 files.

The batch's commits, `git log --oneline origin/main..HEAD` (20):

```
35bfab1a1 Merge origin/main (511745ce8) into fix/git-read-config
a2eff8af1 docs(to-fix): GIT-READ-CONFIG -- the third setting beside the two, and what architecture-init.py reads (B1)
b91670c37 release(workflows-core): 1.125.0 — the inert read, renumbered above main (GIT-READ-CONFIG B1)
f210e9758 Merge origin/main (e892d3296) into fix/git-read-config
6951a995f docs(workflows-core): git-read.py -- what a partial clone and a merge driver answer, true on every git tried (GIT-READ-CONFIG B1)
978322277 docs(workflows-core): 1.123.0's text says what the script now does and what B1 did not close (GIT-READ-CONFIG B1)
1cf5d84eb fix(workflows-core): git-read.py -- settings go in a parameter of their own, a merge driver is off on git 2.39 too, and a name Python misreads stops the read (GIT-READ-CONFIG B1)
d8bbb11a3 release(workflows-core): 1.123.0 — the inert read (GIT-READ-CONFIG B1)
9d9b9f3ab Merge origin/main (9a0da2ddc) into fix/git-read-config
f5602f038 docs(workflows-core): read-only-repos §9 -- where a read's own setting goes, and what a script asks first; the status line's second defect filed (B1)
d36d9a276 docs(workflows-core): read-only-repos §9 states the inert read; GIT-READ-CONFIG narrowed, GIT-FETCH-CONFIG filed (B1)
7f35736f5 ci: the copied-scripts step names git-read.py and reads scripts and hooks; its self-test runs (GIT-READ-CONFIG B1)
a3f69cf1c docs(workflows-core): git-read.py -- the submodule and merge-driver lines name the reads they are true of (GIT-READ-CONFIG B1)
4ece72237 fix(workflows-core): git-read.py -- the list of changed answers holds in every setup, and diff's index write is pinned (GIT-READ-CONFIG B1)
ee6e2f413 fix(workflows-core): git-read.py -- a relative repository is held absolute, and the list of changed answers is true (GIT-READ-CONFIG B1)
228749bcf feat(workflows-core): git-read.py, the inert read — module, command and hostile-config self-test (GIT-READ-CONFIG B1)
12b47e0b9 docs(plan): GIT-READ-CONFIG B1 -- the shared inert-read file, with the plan review folded in
62624ae9e Merge origin/main (2e848a580) into fix/git-read-config
872aeea3b docs(specs): GIT-READ-CONFIG -- the maintainer's answers to D1-D6 and the landing question
428fd1163 docs(specs): GIT-READ-CONFIG design and the maintainer's questions
```

**Where measured.** Linux 6.18.67, git 2.56.1, Python 3.15.2 as `python3`, 12 cores, with a gate chain running beside (load average 2.5 to 11). Every figure below is from a command run for this record, save where a sentence says whose it is. §2 to §4's runs, the cost timings and the reproductions under *For the later batches* were first made at `6951a995f`; §4 and the two defects in §10 were run again at `b91670c37`, §5 and §6 at `b91670c37` and again at `35bfab1a1`, and each section says which head it speaks of.

## 2. The contract, per vector

`git diff 6951a995f b91670c37 -- plugins/workflows-core/scripts/git-read.py .github/workflows/validate-catalog.yml` prints nothing: the merge and the re-release touched neither the script nor the workflow, so this section and §3 stand as measured at `6951a995f`. At `b91670c37`, on git 2.56.1, the self-test was run again, `SELFTEST PASS (123 cases, 0 skipped)`, exit 0, and, since `main` changed `scripts/selftests/run-shipped.py`, so was `python3 scripts/selftests/run-shipped.py --only git-read.py`: `1 of 1 self-tests passed`, exit 0.

`python3 plugins/workflows-core/scripts/git-read.py --selftest`: **`SELFTEST PASS (123 cases, 0 skipped)`**, exit 0. `.plain` asserts plain git runs the vector's program; `.inert`, the module's read, that it does not; `.cli`, the same of the command. A dash is a vector the table does not run through the command.

| Vector | `.plain` | `.inert` | `.cli` |
|---|---|---|---|
| `t1_fsmonitor` | ok | ok | ok |
| `t2_clean` | ok | ok | ok |
| `t2_process` | ok | ok | ok |
| `t3_smudge` | ok | ok | — |
| `t4_external` | ok | ok | ok |
| `t4_command` | ok | ok | ok |
| `t5_diff` | ok | ok | ok |
| `t5_log` | ok | ok | ok |
| `t5_show` | ok | ok | ok |
| `t5_blame` | ok | ok | ok |
| `t6_log` | ok | ok | ok |
| `t6_pretty` | ok | ok | ok |
| `t6_asked_openpgp` | ok | ok | — |
| `t6_asked_x509` | ok | ok | — |
| `t6_asked_ssh` | ok | ok | — |
| `t7_hooks_path` | ok | ok | — |
| `t7_config_hook` | ok | ok | — |
| `t8_ext` | ok | ok | ok |
| `t8_uploadpack` | ok | ok | ok |
| `t8_remote_info` | ok | ok | ok |
| `t8_exists` | ok | ok | ok |
| `t8_batch` | ok | ok | ok |
| `t9_merge` | ok | ok | ok |
| `t9_remerge` | ok | ok | ok |
| `t9_three` | ok | ok | ok |
| `sub_status` | ok | ok | ok |
| `sub_diff` | ok | ok | ok |
| `sub_diff_files` | ok | ok | ok |
| `sub_diff_index` | ok | ok | ok |
| `sub_inline` | ok | ok | ok |
| `bare_dir` | ok | ok | ok |
| `alternates` | ok | ok | ok |
| `odd_filter` | ok | ok | ok |
| `odd_merge` | ok | ok | ok |
| `odd_hook` | ok | ok | — |
| `pager` | ok | ok | ok |

36 vectors, 29 of them run through the command too: 101 cases, with 22 more below.

The other cases, each `ok`: `settings_ahead`, `starts_on_python_3_9`, `plain_answers`, `index_unwritten`, `index_written_by_diff`, `env_set`, `caller_count_kept`, `caller_parameters_refused`, `odd_names`, `no_keys`, `config_unreadable`, `git_not_answering`, `old_git_refused`, `old_git_runs`, `repo_held_absolute`, `module_by_path`, `cli_hash_object`, `cli_refused`, `cli_accepted`, `cli_becomes_git`, `filtered`, `two_codes_one_character`.

**Other gits**, each built from its release sources by the fix wave (which reports checking the tarballs against upstream's `sha256sums.asc`; not re-checked here) and put first on `PATH`:

| git | Tally | exit |
|---|---|---|
| 2.56.1 | `SELFTEST PASS (123 cases, 0 skipped)` | 0 |
| 2.43.0 | `SELFTEST PASS (123 cases, 13 skipped)` | 0 |
| 2.39.5 | `SELFTEST PASS (123 cases, 13 skipped)` | 0 |
| 2.30.9 | `SELFTEST FAIL (43 of 123 cases)`, 25 skipped | 1 |

The 13 skips, the same on 2.43.0 and 2.39.5: `t7_config_hook` and `odd_hook` (no configured hooks), `t8_remote_info` (no `remote-object-info`), `t8_exists` and `t8_batch` (before git 2.45, which the skip says may exit 128). **Why 2.30.9 does not pass:** a git before 2.31 reads no `GIT_CONFIG_COUNT`, so 40 of the 43 failures are the script refusing (`did not take the override of …`, `NotRun` or exit 125). The other three are `t6_asked_ssh.plain` (that git aborts on an SSH signature), `caller_parameters_refused` (it words the failure otherwise) and `git_not_answering` (it does not reject a `GIT_CONFIG_COUNT` that is no number).

**Other Pythons**, on git 2.56.1: 3.11.17 and 3.13.18 each `SELFTEST PASS (123 cases, 0 skipped)`; 3.9.25 `SELFTEST FAIL (1 of 123 cases)`, `repo_held_absolute`, which uses `contextlib.chdir`, new in 3.11. The file's stated floor is 3.11; it is quoted to import on 3.9.

## 3. The mutants

The fix wave's `mutants.py`, run once on the committed file: each mutant removes or changes one element of a scratch copy and runs that copy's self-test. **81 mutants, 0 not as expected.** Two survive, both expected: `--no-ext-diff` removed from `log`'s flags and from `show`'s, since git runs no external diff there unless asked, so there is no case for it to fail. Every other mutant failed a case that names what was removed.

## 4. The CI step's probes

The `run:` body of *Every plugin's copied scripts are the same*, cut from the committed workflow file and run with `bash -e` in a detached worktree of `b91670c37`, removed afterwards:

| Probe | exit |
|---|---|
| as committed | 0 |
| `git-read.py` named in a comment of `plugins/docs-workflows/scripts/key-discovery.py` | 1, `a script or hook names git-read.py but the plugin ships none` |
| that plugin given a copy with one byte added | 1, `differs from plugins/workflows-core/scripts/git-read.py` |
| given an exact copy | 0 |
| comment and copy removed, `git-read.py` named in `plugins/dev-workflows/hooks/preload-context.sh` | 1, `a script or hook names git-read.py but the plugin ships none` |

## 5. The claim census

Seven strings the batch makes false, counted wrap-insensitively over `plugins/`, `README.md`, `.claude/rules/`, `CLAUDE.md`, `docs/maintainers/`, `.github/` and `scripts/`, before (the baseline's file, taken at the merge of the then `main`, `62624ae9e`) and at `35bfab1a1`:

| Claim | before | now |
|---|---|---|
| C1, the workflow comment's three-script list | 1 | 0 |
| C2, the workflow's `for name in` three-script loop | 1 | 0 |
| C3, the `CLAUDE.md` rules-table row's three-script `paths:` | 1 | 0 |
| C4, the bounded-run rule's *Loaded when* list | 1 | 0 |
| C5, `run-folder.py`'s `paths:` run, in two rules files | 2 | 1, in `workflows-core-run-folder.md`'s own `paths:`, which stays |
| C6, `workflows-core`'s list of its scripts | 1 | 0 |
| C7, the `read-only-repos` line of *Shared authorities* | 1 | 0 |

The subject probes `git-read` and `inert read` counted 0 before, and 33 and 29 now.

## 6. The figures in `to-fix.md`

Each re-counted at `35bfab1a1` by the recipe the entry gives, or the one it cites; the `to-fix.md` column is the entry at that head. Neither `a2eff8af1`, which changed two sentences, nor the last merge moved a figure.

| Figure | `to-fix.md` | counted now | How |
|---|---|---|---|
| files the script recipe lists | 31 | 31 | the entry's `git grep -l -E … \| wc -l` |
| script files that make a program-running read | 25 | 25 by arithmetic | 31, less `git-read.py` and the six the design's §1.1 names, plus `changelog-owners-reminder.py`. The call sites were not read again |
| prose lines, files | 464, 87 | 464, 87 | the design's Appendix B classifier, extracted and run |
| per plugin: `workflows-core`, `docs-workflows`, `product-workflows`, `dev-workflows`, `security-workflows`, `prose-style` | 131, 128, 103, 90, 7, 5 | the same | the same run |
| `-c diff.relative=false diff` | 16 | 16 | the entry's `git grep -hoE … \| wc -l` |
| `-c core.quotePath=false ls-tree` | 23 | 23 | the same, that pattern |
| fetch, pull or `ls-remote` lines, files (GIT-FETCH-CONFIG) | 86, 37 | 86, 37 | the entry's `git grep -c -E …`, summed |

The entry also names a third setting a prose read gives git with `-c`, with no count: `architecture-promotion` §11.1's `status` under `-c core.precomposeunicode=true` and again under `=false`, which the reference holds.

## 7. The full chain

**On `b91670c37`,** the full chain, the controller's log: `CHAIN_EXIT=0 SECONDS=3773`, 46 steps of 46.

**On `35bfab1a1`**, the head that lands, **no full chain ran**, by the maintainer's lighter rule of 2026-12-23: where a piece has passed the full gates and a later merge of `main` conflicts with it only in version numbers, changelogs or `to-fix.md`, the quick gates and the self-test of every script either side changed since are run again before the push, and CI runs the full set on `main`. This batch meets it:

- **The conflicts** of the merge of `511745ce8` were in `.claude-plugin/marketplace.json`, `plugins/workflows-core/.claude-plugin/plugin.json` and `plugins/workflows-core/CHANGELOG.md`, and nowhere else.
- **What changed since the chain's head**, `git diff --name-only b91670c37 35bfab1a1`, is 11 files, no script among them, so the rule asks for no self-test: `.claude-plugin/marketplace.json`; `docs/superpowers/to-fix.md` (by `a2eff8af1` too); `plugins/product-workflows/`: `.claude-plugin/plugin.json`, `CHANGELOG.md`, `agents/spec-reviewer.md`, `commands/update-spec.md`, `docs/commands/update-spec.md`, `references/ard-format.md` and `references/specification-format.md`; `plugins/workflows-core/`: `CHANGELOG.md` and `references/prd-format.md`.
- **A reduced chain was started there and stopped unfinished**, by the controller, once the rule was given: 43 of the 46 steps, all but the docs gate's self-test and those of the session branch and the specs-git primitives. Steps 1 to 33 but step 6, which it left out, had passed; it was stopped in step 34, the backlog line reader's self-test. Among those passed are `validate-catalog.py`, both ID-grammar modes, `check-docs.sh --root .`, the four `reference-parts.py` checks and the mermaid gate, run without this record in the tree. Steps 35 to 46 did not run on this head, `git-read.py`'s self-test and the copied-scripts step among them; both passed on `b91670c37`.
- **The quick gates on the tree that lands**, this record included, are the landing's to run.

**Earlier heads**, the controller's, from its logs. On `6951a995f`: `CHAIN_EXIT=0 SECONDS=3577`, 46 steps. On `d8bbb11a3`: steps 1 to 44 of 46 passed before the controller stopped it, superseded.

**The baseline**, the controller's, from its own log and not re-run here: the chain without the docs self-test at the merge `62624ae9e` (`origin/main` `2e848a580`), `CHAIN_EXIT=0 SECONDS=3458`.

## 8. What the reviews found

| Review | Found | Closed |
|---|---|---|
| Plan, before Task 1 | 1 Critical, 6 Important, 7 Minor | all taken into the plan; the ones that changed the shipped set re-measured first |
| Task 2, the script (`228749bcf`) | spec not met on the docstring's list of changed answers: 1 Important, 5 Minor. Re-reviews then found 3 and 2 further Important, each in the docstring | `ee6e2f413`, `4ece72237`, `a3f69cf1c`; 0 open |
| Task 3, CI (`7f35736f5`) | clean; 4 Minor deferred | two fixed in the fix wave, two left (§10) |
| Task 4, the statement (`d36d9a276`) | 4 Important, 5 Minor; then 3 Minor deferred, and one more of Task 3's | `f5602f038`, 9 addressed; the 3 and the one fixed or filed in the fix wave |
| Task 5, the release (`d8bbb11a3`) | 3 Important, 2 Minor, all `CHANGELOG.md` wording | the fix wave |
| Final, whole branch (`d8bbb11a3`) | 0 Critical, 3 Important (a git option in the subcommand's place dropped the read's flags; under a Big5 locale a filter still ran; an empty merge driver failed on git 2.39), 3 Minor | `1cf5d84eb`, `978322277` |
| Fix wave, scoped re-review | every item addressed; no Critical or Important; 3 Minor, wording | `6951a995f`, the re-reviewer's measured text, with no further round |
| Second merge and re-release (`f210e9758`, `b91670c37`) | approved both: 0 Critical, 0 Important, 2 Minor, both in `to-fix.md` | `a2eff8af1` |
| Third merge (`35bfab1a1`), checked by the controller, with no separate review | no conflict beyond the two manifests and the `CHANGELOG.md`; the files `main` alone changed equal `main`'s, and its `CHANGELOG.md` text stands word for word (both re-checked for this record) | nothing to close |

## 9. Rulings

27 lines in all: 17 `Ruling:` lines in the batch's ledger, one of which only confirms the plan's ten, and the plan's R1 to R10.

The plan's:

- **R1 — The set is wider than §5's list: M1–M8 join it.** §5 defines the inert read as one that "runs nothing a repository's configuration names"; the plan's table shows its list falling short of that, and §5 itself says the self-test is where the next vector goes. M6–M8 join on the plan review's measurements. *Cost if wrong:* settings that change nothing in a repository that does not use them, save that `log` and `show` with no `--format` ignore an operator's own `format.pretty`, and a `diff` ignores their `diff.submodule`.
- **R2 — `--ignore-submodules=dirty` as a flag replaces `-c diff.ignoreSubmodules=dirty`.** The flag covers the same two commands and holds where the key does not (M1); the key kept beside it would be an override no test could tell apart. *Cost if wrong:* a repository, or an operator, that ignores a submodule altogether (`ignore = all`) sees it listed once it moves to another commit; a caller's own `--ignore-submodules=all` still wins.
- **R3 — `safe.bareRepository=explicit` joins.** The command takes no `-c` of its caller's, so `code-scanner` and `diff-summarizer`, which `read-only-repos` §0 has write that setting on every call, would lose it when a later batch moves them. *Cost if wrong:* a read made inside a bare repository found without `GIT_DIR` fails loudly, exit 128.
- **R4 — The read-back checks every overridden key**, where §5 asks for one. The same single call; it also catches a caller's `GIT_CONFIG_PARAMETERS`, which git reads after `GIT_CONFIG_COUNT`. *Cost if wrong:* none.
- **R5 — The command refuses only what no setting holds** (the list in the plan's Task 2, Step 4): what would switch a program back on, or, for `--filters` and `--stdin-paths`, ask for the filtered answer D3 rules out. Signature formats, `--alternate-refs` and `grep -O` are not refused, since `FIXED` holds each. No present line asks for a refused form. *Cost if wrong:* a prose batch that needs one adds it in one place.
- **R6 — One exit code, 125, for every read not made.** git's own reads use 1, 2 (`show-ref --exists`, `diff --check`), 128 and 129, so the family's usual 2 would be ambiguous here; 125 is what GNU `timeout` uses for its own failure, and `bounded.py` never returns it of itself. *Cost if wrong:* a caller that must tell the three reasons apart reads the line on stderr.
- **R7 — The import trigger covers all four scripts**, not `git-read.py` alone: one rule, and Task 1 measured no plugin it would fail. *Cost if wrong:* a script that names one of them in a comment must ship a copy.
- **R8 — No `plugin-updates-coupling.md` bullet.** No other plugin reads the new file, so no pair of releases can lag. The first batch with a consumer writes one. *Cost if wrong:* none.
- **R9 — The status line's defect (M6) is filed, not fixed here.** The brief leaves the status line out of B1 and P5 leaves it as it is; P5's reason, that it already carries the set its reads need, is false for a name no regex matches, so the maintainer is told. *Cost if wrong:* the status line runs such a filter until its batch lands, as it does today.
- **R10 — No docs page of its own.** `check-docs.sh` inventories commands, agents, references, hooks, skills and variables, not scripts; the script's docs entry is the bullet of the reference that states it. *Cost if wrong:* the plan states none.

The ledger's, in its order:

1. **The refusals of signature formats, `--show-signature`, `--alternate-refs` and `grep -O` are not made**, since `FIXED` holds each. *Cost if wrong:* a caller asking `%G?` gets `N` or `B` with git's `cannot exec '/dev/null'` on stderr.
2. **The refusals scan every argument, `--` or not.** *Cost if wrong:* a path or pattern spelled exactly like a refused option must be written `./--textconv` or `[-]-textconv`.
3. **The status line's defect (a filter name that is not UTF-8) is filed, not fixed in B1.** *Cost if wrong:* it stands until its own batch. The design's P5 reason is false; the maintainer's to know.
4. **The plan's R1 to R10 stand as written**, each with its cost.
5. **Task 2's five Minors join its first fix round**, one of them (a relative repository re-resolved per read) running a filter. *Cost if wrong:* one slightly larger round.
6. **`GIT_NO_LAZY_FETCH=1` stays beside `GIT_ALLOW_PROTOCOL=none`**, though it makes `cat-file -e` on an unfetched blob read as absent (exit 1, silent): the design's P1 is settled, six places already set it, and two layers hold where one git ignores the other. *Cost if wrong:* an existence probe in a partial clone converted without a second look reads "not fetched" as "absent"; B2b and B3 check each `cat-file -e`.
7. **An inert `diff` keeps git's own index refresh**, since turning `diff.autoRefreshIndex` off makes a touched, unchanged file read as changed and no program runs either way. *Cost if wrong:* an inert `diff` takes `index.lock` for a moment, as plain `diff` does.
8. **Task 4's five Minors join its round.** *Cost if wrong:* a slightly larger round.
9. **The command takes no `-c` of its caller's in B1**; §9 names the two routes that work, and `to-fix.md` gives the prose batches the 37-read population (39 at `b91670c37`, 16 and 23). *Cost if wrong:* a prose batch extends the command by one option in one file.
10. **The status line's second defect (a configuration-defined hook) is filed, not fixed.** *Cost if wrong:* the shipped status line runs such a hook in any locale, on any repository, with no command typed, until its batch. The maintainer's to know.
11. **Task 5's review runs beside the final review**, both on `d8bbb11a3`. *Cost if wrong:* none.
12. **Every finding of both is fixed in one wave**, the Minors included, since five plugins will hold copies after B2a. *Cost if wrong:* a few lines nobody needed.
13. **Of the deferred Minors**, the fix wave fixes five and leaves the trigger's substring match, the bounded-run rule's `paths:` and, filed for the prose batches, skills in the copied-scripts step. *Cost if wrong:* a spurious CI failure, or a missing copy found at run time by a skill outside `workflows-core`.
14. **The reviews' notes for later batches go into this record, and `to-fix.md` points here.** *Cost if wrong:* a planner reads one more file.
15. **The fix wave's three wording edits are made with the re-reviewer's text and no further review round.** *Cost if wrong:* a docstring sentence.
16. **The full chain runs again on the merged head before the report**, though it takes an hour in which `main` can move again, the batch's brief asking for it on the final code head. *Cost if wrong:* an hour; if `main` moves once more, the landing merges and re-releases by the same steps.
17. **The third move of `main` is merged, 1.125.0 kept, and every chain step the merge can change is run again, not a third full chain**: all but the docs gate's self-test and those of the session branch and the specs-git primitives, since `git diff e892d3296 511745ce8` names nothing under `scripts/`, `.github/`, `.claude/`, `CLAUDE.md`, `.gitattributes` or any plugin's `scripts/`, `hooks/` or `skills/`; the brief's rule is to re-run what a merge touches, and `main` moves about as often as a chain takes. **Superseded the same day by the maintainer's lighter rule (§7)**, which asks for less, and the reduced chain was stopped. *Cost if wrong*, of either: a self-test that reads a prose file the merge changed fails on `main`'s own CI run, which runs them all.

## 10. Left open, and not checked

- **No full chain ran on `35bfab1a1`**, by the maintainer's lighter rule (§7).
- **Deferred by ruling:** the copied-scripts step's second trigger matches a substring (`unbounded.py` would match `bounded.py`), which errs toward a visible failure; the bounded-run rule does not load for other scripts and hooks, where that trigger applies (CI names the omission); the step reads no `plugins/*/skills` (filed in `to-fix.md`).
- **The self-test has not run on macOS**, and no CI run has seen this branch: nothing is pushed. Windows and WSL2 were not tried, nor any git but the four above.
- **The Big5 case** (`two_codes_one_character`) skips where the `zh_TW` locale is not installed. It ran here. Whether the CI runners have the locale was not checked; where they do not, CI does not cover it.
- **Two defects in the status line and one in `backlog-lines.py` ship unfixed**, filed in `to-fix.md` under GIT-READ-CONFIG. Re-run at `b91670c37` on git 2.56.1: with a driver named with a `0xff` byte under `LC_ALL=C.UTF-8`, the status line ran the filter (twice) and `backlog-lines.py`'s guarded `status` ran it (once), and neither did under `LC_ALL=C` or with an ASCII name; the status line ran a configuration-defined `post-index-change` hook under `C`, `C.UTF-8` and `en_US.UTF-8`, and not with `hook.<name>.enabled=false`.
- **The design's P5 gives a reason those defects make false** — that the status line already carries the set its reads need. That is the maintainer's to know, and the status line's batch is the maintainer's to schedule.
- **Task 2's own notes**, at `228749bcf` and not re-run: a configuration whose overrides outgrow the environment gets `not run`; and with git-lfs in the global configuration, `hash-object` of a file outside the repository with no `--path` is `not run`.
- **Not measured by anyone:** `core.sshCommand` and `credential.helper` on a fetch (no network); whether a session that auto-approves a plain `git status` prompts for the command.

## For the later batches

From the final review at `d8bbb11a3` and the task reviews, each checked against `6951a995f` unless it says who measured it. `git diff 6951a995f b91670c37` shows no change to `git-read.py`, `tree-snapshot.py`, `lineage.py`, `session-branch.py`, `backlog-lines.py`, `preload-context.sh`, the changelog hook or `/dev-workflows:implement`'s command file, so the points on them hold at `b91670c37`; the merge after it changed none of them either.

**B2a** (`tree-snapshot.py`, `run-folder.py`, `lineage.py`)

- `tree-snapshot.py`'s `in_head` asks `cat-file -e HEAD:./<p>`. Re-run here under the inert read's two transport variables, in a blobless sparse clone with three tracked files written outside the sparse paths: `in_head` false and `created` true for all three, and `cat-file -e` exits 1 where `rev-parse --verify -q HEAD:./<p>` exits 0. That `/dev-workflows:implement` then offers *Delete them* is read off its text, not run. Use `rev-parse --verify -q`. The case is rare; its cost is a deleted tracked file.
- Submodules: a submodule with edits inside it shows as ` M x` under plain `status` and not at all under the inert one (run here). Decide whether a check run's writes there may go unseen.
- Map `NotRun` to each script's own error. An `Inert` cannot be hashed (`unhashable type: 'dict'`), so cache by the repository string.
- `lineage.py` passes `-c core.precomposeunicode=false` on some calls and `-c core.fsmonitor=false` on another: they go in `settings`, which `run()` and `argv()` take since the fix wave.
- Each script converts in about ten lines, and scratch conversions passed their own self-tests: the final review's measurement at `d8bbb11a3`, not repeated.

**B2b** (`session-branch.py`, `specs-git.py` and its modules)

- `run(read, …, env=…)` raises `TypeError`. A call with its own `GIT_INDEX_FILE` uses `argv()` with `{**read.env, …}`.
- `GIT_NO_LAZY_FETCH=1` is what makes `cat-file -e` silent on an unfetched blob: exit 1 with nothing printed under both variables, exit 128 under `GIT_ALLOW_PROTOCOL=none` alone (run here, `cat-file -e` only). P1 keeps both.

**B3** (the other scripts and the hooks)

- `preload-context.sh` runs `git status --short 2>/dev/null | head -20`. With the command in its place, exit 125 prints `Status:` and nothing, which reads as a clean tree (run here). Test the exit code and say the status was not read.
- `changelog-owners-reminder.py` caps its one git call at 10 s. `inert(timeout=…)` caps each call it makes, so the same number becomes a cap on each of up to three (listing, read-back, the read). Keep one deadline, and put the module load inside the `try`.
- `architecture-init.py`, which came after the design and which `main` changed again (at `b91670c37` it makes a `status`, a `log`, a `show` and a `grep` among its reads), joins `product-workflows`' batch; `backlog-lines.py`'s `_filter_overrides` defect is this batch's.

**Any batch: cost.** Medians of 40 runs in a one-file repository at load about 10: the command 77.5 ms (minimum 68.6), plain `git status` 2.2 ms, `inert()` 2.0 ms with no key to override and 4.2 ms with one. The final review measured 45 to 65 ms for the command, and put about 15 ms of its start-up down to importing `dataclasses`; a bare `import dataclasses` here takes 7.5 ms on 3.15.2, 17 ms on 3.11 and 26 ms on 3.13 (`-X importtime`, cumulative).

**The prose batches**

- Whether a session that auto-approves `git status` prompts for `python3 …/git-read.py` is untested. Check before moving 464 lines.
- 16 reads carry `-c diff.relative=false` and 23 `-c core.quotePath=false`, `architecture-promotion` §11.1 has a `status` under `-c core.precomposeunicode=true` and `=false`, and the command takes no `-c` (`to-fix.md`, with the recipes).

**The status line** has two defects (§10). Its batch is the maintainer's to schedule.

## 11. For the landing

- **Confirm `main` is still at `511745ce8`.** If it has moved, merge it, re-derive the version from `main`'s `plugin.json`, date the section, re-count `to-fix.md`'s two entries by their recipes, and re-run what the lighter rule asks for (§7), or the full chain where the merge conflicts in anything else.
- **Run the quick gates on the tree that lands** and commit this record with it: `to-fix.md` points to its section *For the later batches*.
- **Every `CHANGELOG.md` section is dated**: `grep '^## .*Unreleased' plugins/*/CHANGELOG.md` matched nothing here.
- **A push to `main` starts no macOS run.** `.github/workflows/macos.yml` has no `push` trigger: it runs nightly (`17 3 * * *`, UTC), by hand (`workflow_dispatch`), and on a pull request that touches a plugin's `scripts/` or `hooks/`, `scripts/selftests/` or the workflow; its comment says the nightly run covers what no pull request ran. It runs every shipped script's self-test on `macos-latest` with Python 3.11. So the first macOS run of this self-test is the first nightly or hand run after the landing, or earlier if a pull request is opened for the branch. Its outcome is unknown.

## The landing (2026-12-23)

Written last, by the main controller, before the push. **It supersedes every version, head, base and figure above that the merges it describes moved**: above, `workflows-core` 1.125.0 is this batch's number before them.

- **`main` moved twice more**, each time during a landing try, and nothing was pushed: to `5ec234de6` (PR #293, the lineage advice), then to `b73f57dcc` (PR #294, `sibling-epics`). They released `workflows-core` 1.125.0 and 1.126.0, so this batch is **1.127.0**, in `plugin.json`, `marketplace.json`, the `CHANGELOG.md` heading and `to-fix.md`.
- **The conflicts:** `plugins/workflows-core/CHANGELOG.md`, where every section stands, this one on top; `CLAUDE.md`, neighbouring lines of *Shared authorities*, each side's change kept; and, in the second merge, one line of `.claude/rules/workflows-core.md`, whose list of scripts now names `git-read` and `sibling-epics`. The last two are files the lighter rule (§7) does not name, so more than the rule asks for is run, as below.
- **`to-fix.md` re-counted by its recipes on the merged tree:** 26 script files make a program-running read, since `sibling-epics.py`'s `log --find-object` ran a configured `gpg.program` in a throwaway repository, and did not with `log.showSignature=false`; the script recipe gives 32; the fetch lines are 87 in 37 files; 464 prose lines in 87 files, 16 and 23 are as before. `sibling-epics.py` joins B2b, and GIT-FETCH-CONFIG's scripts.
- **The second try ran 44 of the then 46 steps** on `f5a8493a0`, the head before the second merge: every one exited 0. `main` had moved meanwhile, so the push was refused.
- **What runs on the tree that lands**, this record in it, before the push: every `run:` step of `validate-catalog.yml` except two self-tests, the docs gate's (`check-docs.sh --selftest`) and the specs-repo git primitives' (`specs-git.py --selftest`), with `ASSERT_PUBLISHED=1` on `check-docs.sh --root .`. Both passed in the full chain on `b91670c37`. Since then no file under `scripts/` has changed, nor `specs-git.py`, a `specs_git_*.py` module or `session-branch.py`; the workflow gained PR #294's step alone. The steps run side by side, each in a shell of its own as in CI. The push is made only if each exits 0 and a fetch just before it still finds `main` at the commit merged; their output is not copied here, since writing it here would change the tree they read.
- **Left to CI:** the full set on `main` after the push. No macOS run has seen the self-test (§11).
