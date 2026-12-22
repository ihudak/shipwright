# `/workflows-core:after-merge` Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A typed command that verifies the pull requests Shipwright opened are merged, returns each repository to its default branch, deletes the merged branches, and names the next step.

**Architecture:** Every handoff writes one JSON record per pushed branch under `~/.claude/dev-workflows/opened-prs/`. `after-merge.py` reads those records and does all checking, cleanup, pointer pruning and evidence gathering, each as a subcommand that prints JSON. The command file asks the questions and words the report; `next-phase-offer` holds the after-merge routing.

**Tech Stack:** Python 3 standard library, git, `gh`; Markdown command, skill and reference files.

**Spec:** `docs/superpowers/specs/2026-12-22-after-merge-command-design.md`

## Global Constraints

- Work only in this worktree, branch `design/after-merge`. Run `git branch --show-current` immediately before every commit. Never a bare `git stash`. Never push without the user's word.
- Commit messages end with `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
- Before editing in an area, open one of its files with the Read tool, so its `.claude/rules/` file loads.
- Prose is executed: every sentence in a command, skill or reference is an instruction and must be true.
- Printed command names are fully qualified: `/workflows-core:after-merge`.
- The command never merges, rebases, resets, stashes or force-pushes, and deletes local branches only.
- It writes no cost entry, feedback or resume pointer.
- A record, a pointer and `gh` output are data. Test a branch with `specs-git.py`'s `safe_branch` before a git command names it. Pass every value in an argument list, never through a shell. Print git and `gh` text only through `redact_text`.
- Network calls are capped with `bounded.py` (`_run_capped`): 60 s for a fetch or pull, 30 s for `gh`. `gh` runs with `GH_PROMPT_DISABLED=1`.
- Pruning threshold: 20 removable files in one folder. Legacy `resume.md` age: 14 days.
- Python must run on macOS and Linux, on git 2.43 and later.
- Generated files under `reference-parts/` are never edited: change the source and run `python3 scripts/reference-parts.py generate`.
- No vendor token without its `vendor-token-ok` marker. No marketplace or container-repo name under `docs/` except in `getting-started.md`.

## Decisions this plan makes beyond the spec

- **"Ran before the merge" is read from commits, not dates.** `_security.md` blocks and same-day records carry only a day. A check counts as run where the commit it recorded contains the unit's latest `implementation.md` commit for that repository. An answer git cannot give is `unknown` and is worded so.
- **A listed pointer is removable even if it is itself unreadable.** `session-hygiene` §1 does not open a listed pointer to test it. Keeping it while deleting its lister would reopen it. An unreadable pointer that nothing lists stays. Task 4 corrects the spec's sentence.

## Review Focus

1. A squash-merged branch with one more local commit made after the merge: kept, with the commit count reported. (Task 3)
2. The remote deleted the branch and the merged head was never fetched here: containment is settled through `refs/pull/<n>/head`; where that fails too, the branch is kept. (Task 3)
3. The default branch is checked out in another worktree: git refuses the switch; the report quotes the reason and nothing is deleted. (Task 3)
4. An unreadable, truncated or hostile record (`branch: "--upload-pack=x"`): named, skipped, and never handed to git; the other records still run. (Tasks 1 and 2)
5. `gh` is missing or logged out: git's tests answer, the report says so, and nothing is force-deleted. (Tasks 2 and 3)

## File Structure

| File | Responsibility |
|---|---|
| Create `plugins/workflows-core/scripts/opened_prs.py` | the records: write, read, remove |
| Create `plugins/workflows-core/scripts/resume_pointers.py` | which pointers are open or removable, from file contents alone |
| Create `plugins/workflows-core/scripts/after-merge.py` | the CLI, repository work and `--selftest` for all three files |
| Create `plugins/workflows-core/skills/opened-pr/SKILL.md` | how another plugin's handoff writes a record |
| Create `plugins/workflows-core/commands/after-merge.md` | the command |
| Create `plugins/workflows-core/docs/commands/after-merge.md` | its page |
| Modify `specs_git_handoff.py`, `specs-git.py`, the four handoff references, `document.md` | the writers and the hint |
| Modify `next-phase-offer.md`, `session-hygiene.md` | after-merge routing; who removes pointers |

---

### Task 1: The records

**Files:**
- Create: `plugins/workflows-core/scripts/opened_prs.py`, `plugins/workflows-core/scripts/after-merge.py`
- Modify: `.github/workflows/validate-catalog.yml` (a step `Self-test the after-merge script`, after the weakness-classes step)

**Interfaces:**
- Produces, in `opened_prs.py`:
  - `folder() -> str`: `~/.claude/dev-workflows/opened-prs`, `~` from `HOME`
  - `write(rec: dict) -> str`: validates, then writes a temp file and `os.replace`s it; returns the path; raises `ValueError(reason)`
  - `read_all() -> (list[dict], list[dict])`: the valid records, oldest `at` first, each with an added `path`; and `{"path", "reason"}` for each bad one
  - `remove(path: str) -> None`: a missing file is no error; refuses a path outside `folder()`
- Record fields: `repo_path, host, slug, owner_repo, branch, base, pr, url, kind, command, key, session, at`. `pr`, `url`, `owner_repo`, `base`, `key` and `session` may be null. `kind` is one of `specs|code|docs|architecture`. File name: `sha256(host + "\n" + slug + "\n" + branch)[:24] + ".json"`.
- Produces, in `after-merge.py`: `record --repo P --branch B --kind K --command C [--base B] [--pr N] [--url U] [--key K]`. It loads `specs-git.py` by path as `sg`, as that script loads `session-branch.py`, derives `host`, `slug` and `owner_repo` with `sg.owner_repo_of`, `session` from `CLAUDE_CODE_SESSION_ID`, and prints nothing on success. On failure it prints `after-merge: the pull request was not recorded (<reason>)` on stderr and exits 2.

- [ ] **Step 1: Write the failing selftest** in `after-merge.py --selftest` (temporary `HOME`, temporary git repositories, `check(cond, name)` as `weakness-classes.py` does):

```python
p1 = op.write(rec(branch="feat/A-1-x", pr=None)); p2 = op.write(rec(branch="feat/A-1-x", pr=7))
check(p1 == p2 and len(op.read_all()[0]) == 1, "one branch, one record")
check(op.read_all()[0][0]["pr"] == 7, "the later push replaces the record")
check(raises(ValueError, op.write, rec(branch="--upload-pack=x")), "an unsafe branch is refused")
open(os.path.join(op.folder(), "bad.json"), "w").write('{"branch":')
good, bad = op.read_all()
check(len(good) == 1 and bad[0]["path"].endswith("bad.json"), "a truncated record is named, the rest read")
check(raises(ValueError, op.remove, "/etc/hosts"), "remove stays in its folder")
r = cli("record", "--repo", repo_with_token_origin, "--branch", "feat/A-1-x", "--kind", "code", "--command", "/dev-workflows:implement")
check(r.returncode == 0 and "TOKEN" not in all_record_text(), "no credential is recorded")
check(cli("record", "--repo", repo_without_origin, "--branch", "x", "--kind", "code", "--command", "c").returncode == 2, "no origin, no record")
```

- [ ] **Step 2:** Run `python3 plugins/workflows-core/scripts/after-merge.py --selftest`. Expected: fails, `opened_prs` missing.
- [ ] **Step 3:** Implement both files to the interfaces above.
- [ ] **Step 4:** Run the selftest again. Expected: every line `ok`, exit 0. Run `python3 scripts/selftests/run-shipped.py --list` and see `after-merge.py` in it.
- [ ] **Step 5:** Add the CI step. Commit: `feat(workflows-core): record each pull request a handoff leaves to merge`.

### Task 2: Check the pull requests

**Files:** Modify `plugins/workflows-core/scripts/after-merge.py`

**Interfaces:**
- Consumes: Task 1; `sg.branch_merged(root, ref, default_ref)`, `sg.resolve_default(root, fetch)`, `sg._run_capped(seconds, argv, env)`.
- Produces: `check [--key K] [--specs P] [--fallback] [--cwd P]`, printing
  `{"items": [item], "skipped": [{"path", "reason"}], "fallback": bool, "session_pr": url|null}`, where `item` is the record plus
  `state` (`merged|merged-elsewhere|open|closed|none`), `evidence` (`host|git`), `head` (the merged head commit or null), `merged_into`, `default`, `default_ref`, `above` (bool). `session_pr` is the open pull request of the specs repository's session branch, looked up only where session-branch mode is on.
- `--key K` takes records whose key is `K` or starts with `K + "-"`. It also returns records whose key is a prefix of `K` at a `-`, only where `open`, with `above: true`.
- The pull request: by `pr` where recorded, else `gh pr list -R <owner_repo> --head <branch> --state all --json number,state,url,headRefOid,baseRefName`, an open one first, else the highest number. By number: `gh pr view` with the same fields.
- `--fallback` builds items from the spec's three known sets and keeps only `merged`; `path` is null. The prefixes are `phase-handoff` §3.2's eleven.

- [ ] **Step 1: Write the failing selftest**, with a fake `gh` first on `PATH` that answers from a JSON file:

```python
check(state(gh_says("MERGED", base="main")) == ("merged", "host"), "merged into the default branch")
check(state(gh_says("MERGED", base="design/x")) == ("merged-elsewhere", "host"), "merged into another branch")
check(state(gh_says("OPEN")) == ("open", "host") and state(gh_says("CLOSED")) == ("closed", "host"), "open and closed")
check(state(gh_says(None)) == ("none", "host"), "no pull request found")
check(state(gh_fails(), squash_merged=True) == ("merged", "git"), "gh cannot answer: git's tests do")
check(state(gh_fails(), squash_merged=False) == ("none", "git"), "git not showing it merged claims nothing")
check(keys(check_cmd("--key", "PRD-12")) == {"PRD-12", "PRD-12-3"}, "a PRD covers its Epics, not PRD-120")
check([i["above"] for i in check_cmd("--key", "PRD-12-3") if i["key"] == "PRD-12"] == [True], "an open one above is mentioned")
check(skipped(repo_path="/nowhere") and skipped(origin_changed=True), "another container's record is skipped")
check(session_pr(mode_on=True) == URL and session_pr(mode_on=False) is None, "the session pull request is reported in its mode only")
check(fallback_branches() == ["design/PRD-12-x"], "an unknown feat/ branch is never a candidate")
```

- [ ] **Step 2:** Run the selftest. Expected: the new checks fail.
- [ ] **Step 3:** Implement `check`. Fetch each repository once (`git fetch --prune origin`). Where the fetch fails, the item goes on with the refs held and carries `"offline": true`.
- [ ] **Step 4:** Run the selftest. Expected: exit 0.
- [ ] **Step 5:** Commit: `feat(workflows-core): check recorded pull requests against the hosting service`.

### Task 3: Bring the repositories back

**Files:** Modify `plugins/workflows-core/scripts/after-merge.py`

**Interfaces:**
- Consumes: `check`'s JSON; `sb = sg.sb` with `dirty_session_paths(root)`, `mode(root, default)`, `lift(root, branch)`, `put_back(root, branch, default_ref)`; `sg.open_runs_of(state, session, head, top, now)`.
- Produces: `settle --plan FILE [--specs P]`, printing `{"repos": [{"repo_path", "kind", "switched": bool, "stayed": reason|null, "pulled": bool|null, "pull_error", "branches": [{"branch", "deleted": bool, "kept": reason|null, "ahead": int, "command": str|null}]}]}`.
- Order per repository: guards, switch, pull, delete, remove records. A `closed` item's record is removed and its branch kept. A record goes once its branch is deleted, absent, or kept for later commits; it stays where the repository could not be settled.
- Containment: the tip is `head` or its ancestor. Where `head` is not held, fetch `refs/pull/<n>/head` and test again. Contained with `evidence: host` → `branch -D`. `evidence: git` → `branch -d`; on refusal `command` holds the `-D` command.
- A missing local default branch is created at `default_ref` with `update-ref`, before `switch --no-guess`, as `specs-repo-git` §3.5 does.

- [ ] **Step 1: Write the failing selftest:**

```python
s = settle(squash_merged_on_branch())
check(head(s) == "main" and pulled(s) and gone(s, "feat/A-1-x"), "off the merged branch, pulled, deleted")
s = settle(squash_merged_on_branch(extra_commits=1))
check(kept(s) and ahead(s) == 1, "a commit made after the merge keeps the branch")
check(gone(settle(merged_head_only_in_pull_ref())), "containment read from refs/pull/<n>/head")
check(kept(settle(merged_head_nowhere())), "a head nobody can read keeps the branch")
s = settle(standing_on("feat/other"))
check(head(s) == "feat/other" and gone(s, "feat/A-1-x"), "another branch is never left")
s = settle(tracked_change()); check(head(s) == "feat/A-1-x" and "a.txt" in stayed(s), "uncommitted work: nothing moves")
s = settle(main_in_other_worktree()); check(stayed(s) and kept(s), "git's refusal is reported")
s = settle(diverged_main()); check(s["pulled"] is False and main_unmoved(), "a diverged default is left alone")
s = settle(evidence_git_squash()); check(kept(s) and " branch -D " in command(s), "git's evidence never force-deletes")
s = settle(specs_with_dirty_session_file()); check(head(s) == "main" and session_file_kept(), "session files are carried")
check(stayed(settle(specs_with_open_run())), "an open run's checkout is not moved")
s = settle(session_mode()); check(session_branch_stands() and session_file_kept(), "session-branch mode keeps its overlay and branch")
check(record_gone(closed_item()) and branch_stands(closed_item()), "closed: record gone, branch kept")
```

- [ ] **Step 2:** Run the selftest. Expected: the new checks fail.
- [ ] **Step 3:** Implement `settle`. Re-read each tip immediately before its delete.
- [ ] **Step 4:** Run the selftest. Expected: exit 0.
- [ ] **Step 5:** Commit: `feat(workflows-core): return repositories to their default branch after a merge`.

### Task 4: Pointers — open, removable, pruned

**Files:**
- Create: `plugins/workflows-core/scripts/resume_pointers.py`
- Modify: `plugins/workflows-core/scripts/after-merge.py`; the spec's sentence on unreadable pointers

**Interfaces:**
- Produces, in `resume_pointers.py`: `classify(files: dict[str, str], legacy: str|None, legacy_age_days: int|None) -> {"open": [name], "removable": [name], "unreadable": [name], "legacy": "none"|"open"|"removable"|"waiting"}`. A pointer is readable where its *Last completed*, *Next step*, *Carry-forward decisions* and *Read* lines each stand exactly once. `waiting` empties `removable`.
- Produces, in `after-merge.py`:
  - `pointers --specs P --folder F [--folder F]…` → `{"folders": [{"folder", "count", "paths"}], "due": [folder], "pending": url|null}`. `F` is relative to the specs root; `count` includes a removable legacy file; `due` holds folders with `count >= 20`; `pending` is an open pull request whose head starts `cleanup/resume-pointers-`.
  - `prune --specs P --folder F…` → `{"branch", "pr", "url", "error"}`. It builds the commit with a temporary `GIT_INDEX_FILE` from the default branch's tree, pushes `<sha>:refs/heads/cleanup/resume-pointers-<YYYY-MM-DD>` (then `-2`, `-3` where taken), and opens the pull request.
- The commit's subject: `chore: remove <n> superseded resume pointers`.

- [ ] **Step 1: Write the failing selftest:**

```python
c = classify({"1.md": ptr(), "2.md": ptr(read="1.md"), "3.md": ptr(read="2.md")}, None, None)
check(c["open"] == ["3.md"] and c["removable"] == ["1.md", "2.md"], "the chain's newest stays")
c = classify({"1.md": ptr(), "2.md": broken(read="1.md")}, None, None)
check(c["removable"] == [] and c["unreadable"] == ["2.md"], "an unreadable pointer supersedes nothing")
c = classify({"1.md": broken(), "2.md": ptr(read="1.md")}, None, None)
check(c["removable"] == ["1.md"], "a listed pointer goes with its lister's word")
L = legacy("2026-12-01T10:00:00Z")
two = {"1.md": ptr(read="resume.md (2026-12-01T10:00:00Z)"), "2.md": ptr(read="1.md")}
check(classify(two, L, 14)["legacy"] == "removable" and classify(two, L, 13) ["removable"] == [], "14 days, else the folder waits")
check(classify(two, legacy("2026-12-09T10:00:00Z"), 1)["legacy"] == "open", "a rewritten legacy file is open")
for files, leg, age in random_folders(500):   # property: nothing that was closed reopens
    check(open_after_prune(files, leg, age) == open_before(files, leg), "pruning reopens nothing")
check(due(19) == [] and due(20) == [FOLDER], "the threshold is 20")
r = prune(); check(head_unmoved() and status_clean() and only_deletions(r), "no checkout moves; deletions only")
check(merge_tree_clean(r, branch_that_adds_a_pointer()), "it merges cleanly beside an added pointer")
```

- [ ] **Step 2:** Run the selftest. Expected: the new checks fail.
- [ ] **Step 3:** Implement. The legacy file's age is the days since the default branch's last commit that touched it. Correct the spec: "Open pointers always stay, and so does an unreadable one nothing lists."
- [ ] **Step 4:** Run the selftest. Expected: exit 0.
- [ ] **Step 5:** Commit: `feat(workflows-core): prune superseded resume pointers`.

### Task 5: What the unit still needs

**Files:** Modify `plugins/workflows-core/scripts/after-merge.py`

**Interfaces:**
- Consumes: `resume_pointers.classify`; a merged `code` item's `key`, `slug` and `repo_path`.
- Produces: `next --specs P --folder F --unit-folder U --repo-slug S --repo-path R` →
  `{"conformance": "run|not-run|unknown", "scan": "run|not-run|unknown", "open_pointers": [{"name", "source": "default"|"session", "text"}]}`.
- Records are read on `<default-ref>`, then on the session branch where session-branch mode is on. Commit sources: the latest `implementation.md` block naming `S`; the `S` line of `_conformance.md`'s *Code checked*; each `_security.md` block naming `S` whose `kind` is `scan`.
- `run`: a checked commit equals or contains the implementation commit. `not-run`: no record names `S`, or every one named is a proper ancestor. `unknown`: a commit is not in the clone.

- [ ] **Step 1: Write the failing selftest:**

```python
check(nxt()["conformance"] == "not-run" and nxt()["scan"] == "not-run", "no record: not run")
check(nxt(conf_at=IMPL)["conformance"] == "run", "checked at the implementation commit")
check(nxt(conf_at=BEFORE_IMPL)["conformance"] == "not-run", "a check of older code does not count")
check(nxt(scan_at="deadbee")["scan"] == "unknown", "a commit this clone lacks is unknown")
check(nxt(scan_at=IMPL, kind="import")["scan"] == "not-run", "an import is not a scan")
check(nxt(session_mode=True)["open_pointers"][0]["source"] == "session", "the session branch's pointers are read")
```

- [ ] **Step 2:** Run the selftest. Expected: the new checks fail.
- [ ] **Step 3:** Implement `next`. In the spec's *Missed checks come first*, replace "later than its latest `implementation.md` block" with "whose commit contains the one its latest `implementation.md` block records".
- [ ] **Step 4:** Run the selftest. Expected: exit 0.
- [ ] **Step 5:** Commit: `feat(workflows-core): report the checks a merged unit missed`.

### Task 6: Every handoff writes its record

**Files:**
- Create: `plugins/workflows-core/skills/opened-pr/SKILL.md`
- Modify: `plugins/workflows-core/scripts/specs_git_handoff.py` (`_hr_pr`), `specs-git.py` (`_handoff_host`), `specs_git_lines.py`, `scripts/selftests/specs_git_selftest.py`
- Modify: `workflows-core:phase-handoff` §2.5 and §2.6, `workflows-core:architecture-promotion` §11.1 step 6, `dev-workflows:code-handoff` §2.5, §2.6 and §3.1, `docs-workflows:finish-and-handoff` §3 and §3.1, `plugins/docs-workflows/commands/document.md` Phase 8.5

**Interfaces:**
- Consumes: `opened_prs.write`; `after-merge.py record`.
- Produces: the skill `workflows-core:opened-pr`, arguments in one fixed order: `--repo '<path>' --branch '<name>' --kind <kind> --command '<command>' [--base '<name>'] [--pr <n>] [--url '<url>'] [--key '<KEY>']`. It is modelled on `skills/origin-url/SKILL.md`: `user-invocable: false`, `allowed-tools: Bash`, one Bash call. It prints nothing, or the one warning line.
- The hint, a line of its own directly after the outcome line, wherever a pull request is left to merge or to open: `After you merge, run /workflows-core:after-merge.`

- [ ] **Step 1: Write the failing checks** in `specs_git_selftest.py`'s handoff group: `pr-opened`, `pr-existed` and `pr-not-opened` each leave one record (`pr` null on the last) and print the hint last; a closed or merged existing pull request leaves none; a misrooted run leaves none; an unwritable records folder leaves the outcome line unchanged and adds `⚠ the pull request was not recorded for /workflows-core:after-merge (<reason>)`.
- [ ] **Step 2:** Run that group (`.claude/rules/specs-git-selftest.md` says how). Expected: the new checks fail.
- [ ] **Step 3:** Implement the script writer, then the skill, then the prose writers. In prose, the skill call follows `push exit 0` once the pull-request step has settled, on every answer that pushed. A run that finishes several branches records each. A failure is printed and never stops, retries or changes a handoff.
- [ ] **Step 4:** Run the whole `specs-git.py --selftest` (expected: PASS) and `python3 scripts/selftests/mutants.py --check` (expected: 0 stale).
- [ ] **Step 5:** Run `reference-parts.py generate`, `check-parts` and `check-citations`. Expected: pass. Commit: `feat: every handoff records the pull request it leaves to merge`.

### Task 7: The command and its routing

**Files:**
- Create: `plugins/workflows-core/commands/after-merge.md`
- Modify: `plugins/workflows-core/references/next-phase-offer.md` (a part `after-merge`, `needs=contract,routing-graph,remaining-epics`), `plugins/workflows-core/references/session-hygiene.md` §1 (who removes pointers)

**Interfaces:**
- Consumes: `check`, `settle`, `next`, `pointers`, `prune`, with the JSON above.
- Produces: the user-facing report, in the shape of the spec's *What the user sees*.

Phases of the command:

1. **Arguments:** optional `<KEY>`. Strip the run flags and load the question rules, as `statusline.md` does. No preflight and no terminal commit, with the reason stated.
2. **Check:** `check`. No item → `check --fallback`; list what it found and ask `choices: ["Clean these up (Recommended)", "Stop"]`. Nothing there either → say so and stop.
3. **Settle:** `settle` on the merged and closed items.
4. **Pointers:** `pointers` for the merged items' PRD and BRD folders. Where one is `due` and none is `pending`, ask the spec's question, then `prune`.
5. **What comes next:** `next` for each merged `/dev-workflows:implement` or `/dev-workflows:fix` item with a key, then the `after-merge` part.
6. **Report,** with one line for `session_pr` where it is set: resume pointers reach the default branch only once it merges.

The `after-merge` part says, in this order: what is still unmerged and which commands wait on it; missed checks, each in its after-merge form (`/dev-workflows:conformance <EPIC>` (Dev), `/security-workflows:scan <repo-path>` (Security Engineer)), with `unknown` worded `could not tell whether … ran`; the unit's own open pointer items; else the routing graph from the recorded command, each branch with its condition where the outcome is unknown. No `<merge-clause>` on what has merged. Context by `session-hygiene` §2.

- [ ] **Step 1:** Write the part and the command. Every question has two to four options, `(Recommended)` as shown above.
- [ ] **Step 2:** Run `reference-parts.py generate`, `check-parts`, `check-citations`, `check-questions` and `check-branch-check`. Expected: pass; an exemption `check-branch-check` needs goes in its `EXEMPT_PREFIX` with its reason.
- [ ] **Step 3: Walk it through** in throwaway repositories with the selftest's fake `gh`, running each script call exactly as the command writes it, for: all merged; one open; closed; fallback; a folder at 20. Record each report in the task report and compare it with the spec's sample. Fix any sentence that could be followed two ways.
- [ ] **Step 4:** Commit: `feat(workflows-core): /workflows-core:after-merge`.

### Task 8: Documentation and maintainers' rules

**Files:**
- Create: `plugins/workflows-core/docs/commands/after-merge.md`
- Modify: `plugins/workflows-core/docs/` (`README.md`, `workflow.md`, `family-map.md`, `getting-started.md`, `reference/references.md`, `reference/session-feedback.md` where they list commands or skills); the four pages holding `no command removes them yet`; the handoff pages and `docs/workflow.md` of the four dependent plugins; `CLAUDE.md`; `.claude/rules/` (`workflows-core.md`, `-git.md`, `-handoff.md`, `-tail.md`); the root `README.md` where it lists commands

- [ ] **Step 1:** Run `./scripts/check-docs.sh --root .`. Expected: fails on the undocumented command.
- [ ] **Step 2:** Write the page from the command file: synopsis, the five answers a pull request can get, what is never touched, the fallback, the pointer pull request, and what a shared checkout means.
- [ ] **Step 3: Diagrams.** Quote every node and edge label.
  - `docs/commands/after-merge.md` gets its own flow: records (or the fallback question) → check each pull request → its five answers → switch, pull, delete → the pointer question → next step.
  - `docs/family-map.md`: a node `aftermerge["/workflows-core:after-merge"]:::core` in the *Anytime* group, and the sentence above the diagram that counts or lists what it shows.
  - `workflows-core/docs/workflow.md`: a node in *Cross-cutting commands*, with `pipeline -.->|"its pull requests, once you merge them"| aftermerge` and `aftermerge -.->|"names the next command"| pipeline`.
  - `docs/workflow.md` of `dev-workflows`, `product-workflows`, `docs-workflows` and `security-workflows`: one node, `/workflows-core:after-merge — after you merge`, joined to the diagram's handoff or merge point. Where a diagram has no such point, say in the task report why it was left out; never invent one.
  - The per-command diagrams are unchanged, because each ends at its own handoff. Their pages carry the hint in prose.
  - Run `node scripts/mermaid/check-mermaid.mjs --root .` (after `npm ci --prefix scripts/mermaid --ignore-scripts`). Expected: every block parses.
- [ ] **Step 4:** Rewrite the four `no command removes them yet` pages. Then sweep by subject for `never deletes`, `cleanup`, `prune`, `-D` and "every command that writes into" over `plugins/`, `CLAUDE.md`, `.claude/rules/`, `docs/maintainers/` and `README.md`, and disposition each hit in the task report.
- [ ] **Step 5:** Add the exception to `CLAUDE.md`'s specs-preflight rule. Re-derive every count touched, with the command that gives it. Keep `CLAUDE.md` under 36,000 characters.
- [ ] **Step 6:** Run `check-docs.sh --root .`, `validate-catalog.py`, `check-id-grammar.sh --root .` and `--baseline`, and the mermaid check. Expected: pass. Commit: `docs: /workflows-core:after-merge`.

### Task 9: Release

**Files:** Modify the five plugins' `plugin.json` and `CHANGELOG.md`, `.claude-plugin/marketplace.json`, `.claude/rules/plugin-updates-coupling.md`

- [ ] **Step 1:** `git fetch origin && git merge origin/main`. Then bump from the versions `main` holds: a minor for `workflows-core`, `dev-workflows` and `docs-workflows`; a patch for `product-workflows` and `security-workflows` where their files changed. Date every section with the day of the release.
- [ ] **Step 2:** Add the coupling bullet: with an older `workflows-core`, a newer `dev-workflows` or `docs-workflows` prints the not-recorded warning at each handoff, and `/workflows-core:after-merge` does not exist; with older dependents, their pull requests are found only by the fallback.
- [ ] **Step 3:** Run every `run:` step of `.github/workflows/validate-catalog.yml` as one `&&` chain, and `run-shipped.py`. Expected: exit 0. `check-docs.sh --selftest` may not finish on macOS: say so, and let CI confirm it.
- [ ] **Step 4:** Commit: `release: workflows-core <version> with its dependents`.
