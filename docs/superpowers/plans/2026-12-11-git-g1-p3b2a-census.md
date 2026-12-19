# GIT-G1 Part 3 batch 2a — the base, B78's lines and the two censuses (Task 1)

Measured on branch `feat/git-g1-p3-batch2a` at `8585d8752` (origin/main `2c2de5b4f` with the plan branch merged in), 2026-12-15. Every later task of the batch reads its line numbers, counts and sizes against this base. Every number below stands beside the command that gives it, run from the worktree's top level; where a number differs from the plan's (measured at `77c8145fc`), the plan's is given beside it and the difference is named.

Abbreviations as in the plan: PH `plugins/workflows-core/references/phase-handoff.md`, SRG `plugins/workflows-core/references/specs-repo-git.md`, the skill `plugins/workflows-core/skills/specs-git/SKILL.md`.

## 1. The merge (Step 1)

`git fetch -q origin && git log --oneline -1 origin/main` prints `2c2de5b4f`, and `git merge-base --is-ancestor origin/main HEAD` exits 0: origin/main has not moved past the worktree's base, which already holds B78 (PR #270, merge `8f9de219c`). **No merge was made** (ruling R-B).

## 2. B78's lines (Step 2)

Each is found by a `grep -F` of its words; all 18 checks pass (none missing). The recipe, re-runnable:

```bash
PH=plugins/workflows-core/references/phase-handoff.md; SK=plugins/workflows-core/skills/specs-git/SKILL.md; TF=docs/superpowers/to-fix.md
chk() { h=$(grep -nF -- "$3" "$2" | cut -d: -f1 | tr '\n' ',' | sed 's/,$//'); if [ -z "$h" ]; then echo "MISSING $1"; else echo "ok $1 $2:$h"; fi; }
chk 1a $PH "**An untracked copy that holds the default branch's bytes.** git refuses to cut or switch onto a commit that holds a path where an untracked copy stands"
chk 1b $PH "git -C \"\$SPECS_PATH\" hash-object --no-filters -- '<path>'"
chk 1c $PH "removing it (rm -- \"<SPECS_PATH>\"/'<path>') loses nothing"
chk 2a $PH "<remove it (rm -- \"<SPECS_PATH>/<path>\"), which loses nothing, or commit it \\| commit it>"
chk 2b $PH "the first form where §2.2's *An untracked copy that holds the default branch's bytes* finds the copy holding"
chk 3  $PH "On C′, an untracked file among them that §2.2's *An untracked copy that holds the default branch's bytes* finds holding"
chk 4  $PH "**Where git refused the repair's switch or its pull**, the stop names, ahead of those commands, each copy"
chk 5  $PH "followed, before the stop's closing period, by \`; \` and the words §2.2's *An untracked copy that holds the default branch's bytes* gives for each copy it names, the ref the switch named the target."
chk 6  $PH "\"Stop — merge <branch>'s pull request, opening one where it has none, or close it and delete <branch>, first\""
chk 7  $PH "| Untracked default copy (§2.2) | append \`; \` and the words §2.2's *An untracked copy that holds the default branch's bytes* gives, one clause per copy it names"
chk 8a $SK "## Where python3 cannot run the script"
chk 8b $SK "- **Your start**: print \`Specs preflight: NOT RUN (specs-git.py exited <N>: <reason>) — this run stops here, having written nothing;"
chk 8c $SK "- **Your end, a call \`next\` names, or the \`land\` call *Where the script cannot start* names**: print \`Specs repo: NOT COMMITTED (specs-git.py exited <N>: <reason>)"
chk 8d $SK "- **\`declined\`**: print \`Declined paths not recorded (specs-git.py exited <N>: <reason>); this run's end takes them instead.\` and go on."
chk 9  $TF "- **PASTE-QUOTING — a path git lists, substituted into a double-quoted command the run executes or prints.**"
```

| # | Line | Quoted (verbatim) | Implemented by |
|---|---|---|---|
| 1 | PH:91, §2.2 | **An untracked copy that holds the default branch's bytes.** … "Such a path holds `<default-ref>`'s bytes where `test -h "$SPECS_PATH"/'<path>'` exits non-zero and `git -C "$SPECS_PATH" hash-object --no-filters -- '<path>'` prints what `git -C "$SPECS_PATH" rev-parse --verify --quiet '<default-ref>:./<path>'` prints, each exiting 0." … "Each copy that holds `<default-ref>`'s bytes is named `<path> is untracked here and holds <default>'s own copy byte for byte, so removing it (rm -- "<SPECS_PATH>"/'<path>') loses nothing`" | Task 5 (`--no-filters` for row A's form choice), Task 6 (`rom_stop_cprime_default_copy`), Task 8 (`rr_refused_default_copy`), Task 9 (`bc_switch_refused_default_copy`); the handoff's own cut and rule 3's switch: batch 2b |
| 2 | PH:305, §3.3 row A | "`<remove it (rm -- "<SPECS_PATH>/<path>"), which loses nothing, or commit it \| commit it> (git -C "<SPECS_PATH>" add -- "<path>", then git -C "<SPECS_PATH>" commit -m "Add <path>" -- "<path>").` — the first form where §2.2's *An untracked copy that holds the default branch's bytes* finds the copy holding `<default-ref>`'s bytes, `<default-ref>` the target, and the second where git's filters alone make it identical, its bytes on disk differing." | Task 5 (`rom_a_untracked_line_default_bytes`, `rom_a_untracked_line_filtered`); its double-quoted paths rewritten to B78's form by Task 6 (part of §3.3's 10). **Note:** this cell's `rm` still double-quotes the whole path, `"<SPECS_PATH>/<path>"`, where §2.2's clause it cites (row 1) prints `"<SPECS_PATH>"/'<path>'` — PH must be reworded before Task 5's pin of this line can hold B78's single-quoted `rm` |
| 3 | PH:694, §4.4 C′/C″ | "On C′, an untracked file among them that §2.2's *An untracked copy that holds the default branch's bytes* finds holding `<default-ref>`'s bytes, `<default-ref>` the target, is named in that paragraph's words too, since removing it loses nothing." | Task 6 (`rom_stop_cprime_default_copy`) |
| 4 | PH:695, §4.4 C | "**Where git refused the repair's switch or its pull**, the stop names, ahead of those commands, each copy §2.2's *An untracked copy that holds the default branch's bytes* names, `<default-ref>` the target, in that paragraph's words, so its `rm` runs before the switch." | Task 8 (`rr_refused_default_copy`) |
| 5 | PH:770, §6.2 *Switch*'s refusal stop | "…followed, before the stop's closing period, by `; ` and the words §2.2's *An untracked copy that holds the default branch's bytes* gives for each copy it names, the ref the switch named the target." | Task 9 (`bc_switch_refused_default_copy`) |
| 6 | PH:764, §6.2's array; PH:772, its *Stop* line | `choices: ["Switch to <branch> and continue there (Recommended)", "Stop — merge <branch>'s pull request, opening one where it has none, or close it and delete <branch>, first"]`; *Stop*: "merge its pull request, opening one from <branch> into <default> where it has none, or close it and delete <branch> from this clone and from origin, then re-run." | Task 9 (`bc_reuse_ask`; `on["2"]`, §6.2's *Stop* line) |
| 7 | PH:570, §4.1 | "\| Untracked default copy (§2.2) \| append `; ` and the words §2.2's *An untracked copy that holds the default branch's bytes* gives, one clause per copy it names — only to a *Switch refused* line, and to a line carrying the *Stacked on another phase's branch* clause's `git refused the switch to <default-ref>` form \|" | batch 2b (a `handoff-to-main` outcome line); no 2a task prints it |
| 8 | the skill, lines 44, 48, 54–60 | §*When the JSON names `next`*: "Where such a call exits with no JSON on an exit other than 2, *Where python3 cannot run the script* says what follows."; §*Declined*: "On any other exit with no JSON, *Where python3 cannot run the script* gives the line to print; keep and pass them the same way."; §*Where python3 cannot run the script*: start — "print `Specs preflight: NOT RUN (specs-git.py exited <N>: <reason>) — this run stops here, having written nothing; install or fix python3, then run this command again.` … and stop the run there"; end, `next` and `land` — "print `Specs repo: NOT COMMITTED (specs-git.py exited <N>: <reason>) — this run's files stay written and uncommitted in your specs checkout; install or fix python3, and the next run commits them.`"; `declined` — "print `Declined paths not recorded (specs-git.py exited <N>: <reason>); this run's end takes them instead.` and go on." | Task 3 (keeps them as merged beside *The question at the start*), Task 12 (`k_b78_exit_rules`) |
| 9 | `docs/superpowers/to-fix.md`:334 | "- **PASTE-QUOTING — a path git lists, substituted into a double-quoted command the run executes or prints.** Owner: GIT-G1 Part 3 batch 2 — 2a for `require-on-main` and `branch-check`, 2b for the handoff — `workflows-core`: `phase-handoff`. Open." | Task 6 (narrowed: §3.2, §3.3, §4.4, §5), Task 9 (`branch-check`'s printed lines), batch 2b (the rest). Its count, "52 at `77c8145fc` by `grep -o '"[^"]*<path>[^"]*"' … \| wc -l`", reads 56 at this base by that command (§3.5 below) |

## 3. The base, re-derived (Step 3)

### 3.1 The selftest and the mutants

| What | Command | Result |
|---|---|---|
| Full selftest | `TMPDIR=<scratch> python3 plugins/workflows-core/scripts/specs-git.py --selftest 2>&1 \| tail -3` (run as gate step 40 of the chain, §7) | `specs-git selftest: PASS (2265 checks)` — no `partial:` |
| Mutants, stale check | `python3 scripts/selftests/mutants.py --check 2>&1 \| tail -3` (gate step 41) | `mutants: 195 checked, 0 stale` |
| Mutants listed | `python3 -c "import json,collections;m=json.load(open('scripts/selftests/specs-git-mutants.json'));print(len(m),collections.Counter(x['file'].rsplit('/',1)[-1] for x in m))"` | 195; 109 `specs-git.py`, 75 `specs_git_tail.py`, 9 `specs_git_lines.py`, 1 `specs_git_state.py`, 1 `run-folder.py` — as the questions' 195/109 |
| `gh` in the script | `grep -n 'gh pr' plugins/workflows-core/scripts/specs-git.py` | nothing — as the questions say |

### 3.2 Sizes

`wc -c <file>` (bytes) and `wc -l`:

| File | Bytes | Lines | Plan / questions (at `77c8145fc`) |
|---|---|---|---|
| PH | 343,157 | 783 | 333,358 bytes, 772 lines |
| SRG | 305,204 | 1,593 | 303,369 |
| `plugins/workflows-core/references/read-only-repos.md` | 23,138 | 148 | — |
| `plugins/workflows-core/reference-parts/phase-handoff/require-on-main.md` | 191,863 | 276 | 187,451 |
| `plugins/workflows-core/reference-parts/phase-handoff/handoff-to-main.md` | 119,370 | 422 | 112,137 |
| `plugins/workflows-core/reference-parts/phase-handoff/branch-check.md` | 39,194 | 110 | 36,018 |
| `plugins/workflows-core/scripts/specs-git.py` | 379,391 | 6,169 | — |
| `scripts/selftests/specs_git_selftest.py` | 1,279,614 | 19,175 | — |
| the skill | 11,383 | 64 | — |

PH's section headings at this base (`grep -n '^#' plugins/workflows-core/references/phase-handoff.md`): §1 26, §2 43, §2.1 47, §2.2 70, §2.3 97, §2.4 127, §2.5 133, §2.6 147, §2.6.1 191, §2.7 217, §2.7.1 223, §2.8 248, §2.9 252, §3 268, §3.1 272, §3.2 276, §3.3 294, §3.4 352, §3.5 408, §3.6 416, §3.7 422, §4 439, §4.0 442, §4.1 510, §4.2 600, §4.3 612, §4.4 685, §5 712, §6 725, §6.1 737, §6.2 756, §6.3 774.

### 3.3 Callers — the questions' *What was measured*, by the same commands

| What | Command | Here | Plan |
|---|---|---|---|
| request `phase-handoff handoff-to-main` | `grep -lE 'phase-handoff handoff-to-main' plugins/*/commands/*.md \| wc -l` | 22 (+ `/promote-decisions` through `architecture-promotion` §11.2: 23 producers) | 22 / 23 |
| request `phase-handoff require-on-main` (the consumers) | `grep -lE 'phase-handoff require-on-main' plugins/*/commands/*.md \| wc -l` | **16** — `/conformance`, `/design`, `/implement`, `/ready`, `/brd-interview`, `/brd-package`, `/brd-proposal`, `/brd-reconcile`, `/brd-split`, `/create-ard`, `/create-prd`, `/epics`, `/prd-ground`, `/prd-proposal`, `/specify`, `/update-spec`; `comm -13` of the two sorted lists prints nothing; `workflows-core:ard-resolution` requests it too | 16 |
| request `phase-handoff branch-check` | `grep -lE 'phase-handoff branch-check' plugins/*/commands/*.md \| wc -l` | **25 — differs (+1)**: `/dev-workflows:fix` joined (its file did not exist at `77c8145fc`) | 24 |
| … passing a prefix | `python3 scripts/reference-parts.py check-branch-check` | `25 command(s) run branch-check, 19 producer(s) pass a prefix`; no producer, so no prefix owed: `/vuln`, `/document`, `/scan` and **`/fix`** (4, the plan's 3 + `/fix`); exempt: `/implement`, `/update-spec` | 24 / 19 |
| make a start call | `grep -lE 'args: "specs-repo-git specs-preflight\|workflows-core:specs-git", args: "start' plugins/*/commands/*.md \| wc -l` | **39 — differs (+1, `/fix`)** | 38 |
| ask (not a logging command), the **Load the question rules.** step above the first start request | the loop below | **34 of 34 — differs (+1, `/fix`)**; the five logging commands apart, `/diagnose-session` holding no load step | 33 of 33 |

The askers loop (prints the counts and every non-asker):

```bash
python3 - <<'EOF'
import glob, re
START = re.compile(r'args: "specs-repo-git specs-preflight|workflows-core:specs-git", args: "start')
LOAD = re.compile(r'\*\*Load the question rules\.\*\*')
LOGGING = {"feedback", "prompt", "prompt-brainstorm", "prompt-grill-me", "diagnose-session"}
rows = []
for f in sorted(glob.glob("plugins/*/commands/*.md")):
    L = open(f, encoding="utf-8").read().split("\n")
    s = next((i for i, l in enumerate(L, 1) if START.search(l)), None)
    if s is None: continue
    q = next((i for i, l in enumerate(L, 1) if LOAD.search(l)), None)
    rows.append((f, s, q, f.rsplit("/", 1)[1][:-3] in LOGGING))
nonlog = [r for r in rows if not r[3]]
print("start callers:", len(rows), "| not logging:", len(nonlog), "| load step above first start:",
      sum(1 for r in nonlog if r[2] and r[2] < r[1]))
for r in nonlog:
    if not (r[2] and r[2] < r[1]): print("  NOT ABOVE:", r)
EOF
```

### 3.4 `check-citations`

`python3 scripts/reference-parts.py check-citations 2>&1 | tail -4`:

| Entry point | Request sections | Citations checked | Plan |
|---|---|---|---|
| `phase-handoff require-on-main` | 21 | 333 | 21 |
| `phase-handoff branch-check` | **29 — differs (+1, `/fix`'s Phase 0)** | 383 | 28 |
| `phase-handoff handoff-to-main` | 25 | 147 | — |

A list of the request sections (a `##` section of a file outside PH that requests the entry point; a file's text before its first `##` counts as one) re-derives 21 and 29 exactly, and 24 for `handoff-to-main` against `check-citations`' 25 (batch 2b's to settle):

```bash
python3 - -v <<'EOF'
import glob, re, sys
files = sorted(set(glob.glob("plugins/*/commands/*.md") + glob.glob("plugins/*/agents/*.md")
                   + glob.glob("plugins/*/references/**/*.md", recursive=True)))
files = [f for f in files if not f.endswith("references/phase-handoff.md")]
for ep in ["require-on-main", "branch-check", "handoff-to-main"]:
    req = re.compile(r'args: "phase-handoff ' + ep + r'"'); secs = []
    for f in files:
        sec, fence, hit = "(top)", False, set()
        for l in open(f, encoding="utf-8").read().split("\n"):
            if l.lstrip().startswith("`" * 3): fence = not fence
            if not fence and l.startswith("## "): sec = l[3:].strip()
            if req.search(l): hit.add(sec)
        secs += [(f, s) for s in sorted(hit)]
    print(f"{ep}: {len(secs)} request section(s)")
    if "-v" in sys.argv:
        for f, s in secs: print(f"   {f} :: {s}")
EOF
```

At this base the 21 `require-on-main` sections are Phase 0 of `/conformance`, `/design`, `/implement`, `/brd-interview`, `/brd-package`, `/brd-reconcile`, `/brd-split`, `/create-ard`, `/create-prd`, `/epics`, `/prd-ground`, `/prd-proposal`, `/specify`, `/update-spec`; `/design` Phase 2.5; `/ready` Phase 1; `/brd-proposal` Phase 4; `/brd-reconcile`'s *Contract mode* and *The cross-BRD write guard*; `/epics` Phase 2.6; and `ard-resolution`'s *Output*. The 29 `branch-check` sections are Phase 0 (or Step 1, or *Phase 0 — Setup*) of each of the 25 callers, plus `/design` Phase 7, `/specify` Phase 2 and Phase 7, and `/brd-reconcile`'s *The cross-BRD write guard*.

### 3.5 PH's double-quoted forms that hold `<path>`, per section

**Recipe A — the plan's**, a `python3` count over PH's `##` and `###` headings of the matches of `"[^"\n]*<path>[^"\n]*"` on each line (a heading inside a ``` fence is no heading; PH holds no fence):

```bash
python3 - <<'EOF'
import re
FORM = re.compile(r'"[^"\n]*<path>[^"\n]*"'); HEAD = re.compile(r'^(##|###) (\S+)')
sec, fence, counts, total = "(before §1)", False, {}, 0
for line in open("plugins/workflows-core/references/phase-handoff.md", encoding="utf-8").read().split("\n"):
    if line.lstrip().startswith("`" * 3): fence = not fence
    m = None if fence else HEAD.match(line)
    if m: sec = "§" + m.group(2).rstrip("."); continue
    n = len(FORM.findall(line))
    if n: counts[sec] = counts.get(sec, 0) + n; total += n
print(", ".join(f"{s} {n}" for s, n in counts.items()), "| total", total)
EOF
```

It prints `§2.2 4, §2.3 2, §3.2 7, §3.3 10, §4.1 1, §4.4 31, §5 1 | total 56` — **equal to the plan's 56 and its per-section split**.

**But 7 of the 56 are not double-quoted forms.** The regex pairs a closing `"` with the next opening one, so between `"$SPECS_PATH"` and a later `"` on the same line it matches the text in between, a single-quoted `'<path>'` included: all four of §2.2's are B78's own single-quoted reads (PH:91: `" cat-file -e '<target>:./<path>' …`, `"/'<path>'` …, `" hash-object --no-filters -- '<path>'` …, `" rev-parse --verify --quiet '<default-ref>:./<path>'` …), one of §2.3's is `--path='<path>'` (PH:99), and two of §4.4's span from one code span into the next (PH:698 and PH:708). **Recipe A therefore cannot test a rewrite**: every form Tasks 5, 6 and 9 rewrite to `"$SPECS_PATH"/'<path>'` or `git -C "$SPECS_PATH" … '<ref>:./<path>'` on a line holding another `"` after it is counted again, as §2.2's four are now, so Task 6's "expected after: 0 in §3.2, §3.3, §4.4 and §5" is unreachable by it. **Recipe B is the one to count with**, before and after: within each code span of each line it pairs the double quotes left to right and counts the pairs that hold `<path>`, and it lists every recipe-A match that is no such pair, and every code span holding an odd number of `"`:

```bash
python3 - <<'EOF'
# add --list after the dash (python3 - --list <<'EOF') to print each form with its line
import re, sys
FORM = re.compile(r'"[^"\n]*<path>[^"\n]*"'); HEAD = re.compile(r'^(##|###) (\S+)')
sec, pairs, spurious, odd, listed = "(before §1)", {}, [], [], []
for i, line in enumerate(open("plugins/workflows-core/references/phase-handoff.md", encoding="utf-8").read().split("\n"), 1):
    m = HEAD.match(line)
    if m: sec = "§" + m.group(2).rstrip("."); continue
    real, pos = set(), 0
    for k, part in enumerate(line.split("`")):
        if k % 2 == 1:
            q = [j for j, c in enumerate(part) if c == '"']
            if len(q) % 2: odd.append((sec, i))
            for a, b in zip(q[0::2], q[1::2]):
                if "<path>" in part[a:b + 1]:
                    pairs[sec] = pairs.get(sec, 0) + 1; real.add(pos + a); listed.append((sec, i, part[a:b + 1]))
        pos += len(part) + 1
    spurious += [(sec, i, x.group(0)[:60]) for x in FORM.finditer(line) if x.start() not in real]
print("pairs:", ", ".join(f"{s} {n}" for s, n in pairs.items()), "| total", sum(pairs.values()))
print("recipe-A matches that are no pair:", len(spurious)); [print("  ", x) for x in spurious]
print("code spans with an odd number of double quotes:", odd)
if "--list" in sys.argv: [print("  ", x) for x in listed]
EOF
```

It prints `pairs: §2.3 1, §3.2 7, §3.3 10, §4.1 1, §4.4 29, §5 1 | total 49`, the 7 spurious matches above, and one odd code span (PH:106, a lone `` `"` `` naming the character). So at this base:

| Section | Recipe A | Recipe B (real forms) | Owner |
|---|---|---|---|
| §2.2 | 4 | **0** — B78 single-quoted all of them | — |
| §2.3 | 2 | 1 (PH:104, `"HEAD:<path>"`) | batch 2b |
| §3.2 | 7 | 7 (PH:287–289) | Task 5 Step 0a |
| §3.3 | 10 | 10 | Task 6 |
| §4.1 | 1 | 1 (PH:590, `"<default-ref>:./<path>"`) | batch 2b |
| §4.4 | 31 | **29** | Task 6 |
| §5 | 1 | 1 | Task 6 |
| total | 56 | 49 | 2a: 47; 2b: 2 |

So the plan's "49 in §3.2 (7), §3.3 (10), §4.4 (31) and §5 (1)" is 47 real forms, and its "7 of §2.2, §2.3 and §4.1" left for batch 2b is 2. Task 6's `to-fix.md` narrowing should name 2, by section and line.

### 3.6 `CLAUDE.md` and the rules files Task 2 touches

`len(open(f, encoding='utf-8').read())` (`python3 -c "import sys;[print(len(open(f,encoding='utf-8').read()),f) for f in sys.argv[1:]]" CLAUDE.md .claude/rules/<file>…`). Ruling R-A's set: `CLAUDE.md`, the six rules files `grep -l 'specs_git_tail.py' .claude/rules/*.md` lists, and `gates-reference-parts.md`.

| File | Characters | Plan (Task 2 at `77c8145fc`) |
|---|---|---|
| `CLAUDE.md` | 34,345 | 35,926 (cap kept at 35,926) |
| `.claude/rules/workflows-core.md` | 14,247 | 19,560 |
| `.claude/rules/workflows-core-git.md` | 12,257 | 19,947 |
| `.claude/rules/gates-reference-parts.md` | 6,261 | 18,978 |
| `.claude/rules/specs-git-selftest.md` | 11,707 | — |
| `.claude/rules/workflows-core-handoff.md` | 4,017 | — |
| `.claude/rules/workflows-core-read-only.md` | 3,975 | — |
| `.claude/rules/workflows-core-tail.md` | 6,314 | — |

Files the plan names that no longer exist (the removal batches): `workflows-core-git-2.md` (merged into `workflows-core-git.md`, `a837e7e57`), `workflows-core-tail-calls.md` (deleted, its calls cited to `specs_git_tail.py`'s docstrings from `workflows-core-tail.md`, `c4c0fa1ca`), `gates-branch-check.md` (folded into `gates-reference-parts.md`, `b47a22b9c`); each is measured above as the file its content moved to. `grep -l 'specs_git_tail.py' .claude/rules/*.md` lists six files (the questions: the git rules file "and six other rules files" at `77c8145fc`). The largest rules file at this base is `docs-workflows-backlog.md`, 19,206. Sentences counting the script's modules (`grep -rn 'three modules\|its three modules' .claude/rules plugins/workflows-core/scripts/specs-git.py`): `workflows-core-git.md:21`, `workflows-core.md:16`, `specs-git.py:82`.

### 3.7 Versions

`python3 -c "import json;print(json.load(open('plugins/<p>/.claude-plugin/plugin.json'))['version'])"`, each equal to its `.claude-plugin/marketplace.json` entry: `workflows-core` **1.114.5**; `dev-workflows` 4.73.4; `product-workflows` 3.99.11; `docs-workflows` 1.55.1; `security-workflows` 0.13.19.

### 3.8 Not-found stop ids

`grep -ohE '[A-Z_]+_NOT_FOUND' plugins/*/commands/*.md | sort -u | wc -l` → **19** distinct ids, as the questions; `grep -lE '[A-Z_]+_NOT_FOUND' plugins/*/commands/*.md | wc -l` → **18** files — **differs (+1, `/fix`'s `COMMAND_NOT_FOUND`)** from the questions' 17. §6 reads every one.

## 4. The "before" bytes (Step 4, for Task 15)

What a gate reads by the loader's rules at this base, per file (`wc -c`): the loader skill `plugins/workflows-core/skills/reference/SKILL.md` 6,922, which arrives with each `Skill(skill: "workflows-core:reference", …)` call; its entry-point rules `entry-files.md` 4,179, read once in a run (with or before the first request, unless in the conversation); `branch-check.md` 39,194 and `require-on-main.md` 191,863, each read once per `##` section that requests its entry point (the loader's bound on reuse to execute an entry point); and the lookups — SRG 305,204, whole, since the script's preflight makes no read of it and a step of another reference that cites it reads it whole (the loader's paragraph on `specs-repo-git`), and `read-only-repos.md` 23,138, whole, for `require-on-main` (PH §3's opening paragraph). `branch-check`'s file cites SRG (§2.1's session-file shapes, §3.1's read-only test, §3.2, §3.5 and others) and never `read-only-repos`. Each run below is assumed to hold no earlier read of SRG, `read-only-repos` or either entry file.

| Run (its ordinary path, every gate passing) | Gate requests | Bytes read for the gates |
|---|---|---|
| `/specify` on an Epic address, idea route, no ARD (Phase 0: `branch-check`, then `require-on-main` on `prd.md` and on `epic.md`) | 3 | **584,344** = 3 × 6,922 + 4,179 + 39,194 + 191,863 + 305,204 + 23,138 |
| `/specify`, as above, with an ARD (Phase 2.5's `ard-resolution` executes `require-on-main` again, in a new `##` section) | 4 | **783,129** = the above + 6,922 + 191,863 |
| `/create-prd` from an idea, idea route (Phase 0: `branch-check`, then `require-on-main` on `idea.md`) | 2 | **577,422** = 2 × 6,922 + 4,179 + 39,194 + 191,863 + 305,204 + 23,138 |
| `/vuln` (Step 1's `branch-check`; no consumer) | 1 | **355,499** = 6,922 + 4,179 + 39,194 + 305,204 |

A PRD address to `/specify` adds Phase 2 Step A's second `branch-check` (6,922 + 39,194, a new `##` section). The recipe: `wc -c plugins/workflows-core/skills/reference/SKILL.md plugins/workflows-core/skills/reference/entry-files.md plugins/workflows-core/reference-parts/phase-handoff/{branch-check,require-on-main}.md plugins/workflows-core/references/{specs-repo-git,read-only-repos}.md`, summed per row.

## 5. Commands that start another command (Step 5, P21, the design's §4.3)

**No command starts another command as a complete run while its own record is open. No MAINTAINER finding.**

How it was read: every `skill: "<plugin>:<name>"` naming a command, across every command, reference, agent and skill file (`grep -ohE 'skill: "[a-z0-9-]+:[a-z0-9-]+"' plugins/*/commands/*.md plugins/*/references/*.md plugins/*/references/*/*.md plugins/*/skills/*/*.md | sort | uniq -c` — three name a command: `product-workflows:prd-ground`, `docs-workflows:docs-brand`, `docs-workflows:docs-profile`, the three command files without `disable-model-invocation: true`); every prose phrase that runs, invokes or starts a command now or itself (a regex over `plugins/*/commands/*.md`: one hit, `/diagnose-session`'s "The run never invokes `/feedback` itself"); every choice array offering to run or continue (`/brd-split`'s two *Ground now* arrays, `/specify`'s and `/design`'s *Next Epic*, `/brd-intake`'s and `/brd-interview`'s *Continue with the next sitting now*); and `workflows-core:next-phase-offer`'s rule 1 — "the offer NAMES the next command(s); it NEVER auto-invokes anything", with *Ground now* its one exception.

| Starting run | What it starts | Its record at that point | Verdict |
|---|---|---|---|
| `/brd-split`, *Ground now — the operator-elected continuation* (brd-split.md:2104–2167) | `/product-workflows:prd-ground`, once per chosen child, each through the Skill tool (`Skill(skill: "product-workflows:prd-ground", args: "<CHILD-KEY> --repos … --from-split <BRD-KEY> …")`, l.2145), each "a complete run, never an `--inline` one" | **Removed**: the continuation "runs … only once Phase 8 and the final report are done" (l.2106); Phase 8 step 5, `commit-artifacts` (l.2027), is "the last before the continuation, which cedes control", and a run's own `end` removes its record (SRG §3.5, *The open run's protection ends*). Each `/prd-ground` run ends with its own Phase 11 `commit-artifacts` before the next starts | OK |
| `/docs-init`, Phase 5 — Branding (docs-init.md:146) | `/docs-workflows:docs-brand --inline` (`skill: "docs-workflows:docs-brand"`) | Open, but an `--inline` run is a phase of its caller, not a run of its own: `/docs-brand`'s preflight and end run "standalone only" (docs-brand.md:43–45, 380), and the skill says "A run that another command started `--inline` (`/docs-brand` under `/docs-init`) calls none of this" — no start call, so nothing is asked | OK (not a complete run) |
| `/document`, Mode A Phase 0 (document.md:298) | `/docs-workflows:docs-profile --inline` | Open; `/docs-profile` makes no start call at all (`grep -c 'specs-preflight\|specs-git", args: "start' plugins/docs-workflows/commands/docs-profile.md` → 0) | OK (no start, no question) |
| `/specify` *Next Epic* (specify.md:1388–1394), `/design` *Next Epic* (design.md:801–806) | nothing: the same run loops back over its own phases for the next Epic | Open, and its own — no second start | OK (same run) |
| `/brd-intake` (brd-intake.md:1878), `/brd-interview` (brd-interview.md:3146), *Continue with the next sitting now* | nothing: the next sitting of the same run | Open, its own | OK (same run) |
| `/prompt-brainstorm`, `/prompt-grill-me` Phase 3 | cede the session to a skill outside the family (`superpowers:brainstorming`, grilling), never a family command | Removed: their `commit-artifacts` (Phase 2) runs before Phase 3 cedes | OK |

**Every next-step offer**, guidance only (next-phase-offer rule 1): it names the command for the user to type. The table gives where each start-calling command presents its offer and where its `commit-artifacts` runs (`python3` over each file's `## ` headings, matching a `next-phase-offer` request or a *Next step* marker outside *Invariants*, and the end request). Where the offer comes first, its question is asked while the record is open: a command the user types in answer is a run typed mid-run, which P4's question is for; the run itself starts nothing.

| Command | Offer | `commit-artifacts` | Order |
|---|---|---|---|
| `/conformance` | Phase 7 (l.882) | Phase 9 (l.985) | offer first |
| `/design` | Final report (l.935) | Phase 9 (l.892) | end first |
| `/fix` | Phase 10 `### Next step` (l.338–341) | Phase 10 (l.351) | offer first |
| `/implement` | Phase 5 (l.1672) | Phase 7 (l.1738) | offer first |
| `/ready` | Phase 5 (l.883) | Phase 8 (l.1063) | offer first |
| `/upgrade`, `/vuln` | none | Phase 2 (l.346); Step 4 (l.455) | — |
| `/docs-audit` | Phase 6 (l.363) | Phase 9 (l.415) | offer first |
| `/docs-brand` | Phase 11 (l.328) | Phase 14 (l.380), standalone only | offer first |
| `/docs-capture` | Phase 11 (l.1999) | Phase 14 (l.2051) | offer first |
| `/docs-init` | Phase 8.5 (l.299) | Phase 11 (l.351) | offer first |
| `/docs-verify` | Phase 12 (l.1316) | Phase 15 (l.1368) | offer first |
| `/docs-write` | Phase 11 (l.805) | Phase 14 (l.857) | offer first |
| `/document` | Phase 9 (l.2238) | Phase 11 (l.2294); Mode B Phase 7 (l.2771) | offer first |
| `/release-notes` | Phase 8 (l.861) | Phase 11 (l.969) | offer first |
| `/brd-intake` | Phase 8 (l.2219) | Phase 9 (l.2291) | offer first |
| `/brd-interview` | Phase 11 (l.4638) | Phase 12 (l.4749) | offer first |
| `/brd-package` | Phase 10 (l.2607) | Phase 11 (l.2739) | offer first |
| `/brd-proposal` | Phase 12 (l.1105) | Phase 13 (l.1164) | offer first |
| `/brd-reconcile` | Phase 14 (l.4773) | Phase 15 (l.4849) | offer first |
| `/brd-split` | Phase 7 (l.1799) | Phase 8 (l.2027) | offer first; *Ground now* above |
| `/create-ard` | Phase 7 (l.1145) | Phase 8 (l.1189) | offer first |
| `/create-prd` | Phase 6 (l.1002) | Phase 7 (l.1040) | offer first |
| `/epics` | Phase 9 (l.1263) | Phase 11 (l.1317) | offer first |
| `/harvest-decisions` | none | Phase 4 (l.58) | — |
| `/idea` | Phase 5 (l.679) | Phase 6 (l.845) | offer first |
| `/prd-ground` | Phase 10 (l.3902) | Phase 11 (l.4084) | offer first |
| `/prd-proposal` | Phase 11 (l.985) | Phase 12 (l.1040) | offer first |
| `/promote-decisions` | a prose next step after the report (l.124) | Phase 7 (l.103) | end first |
| `/specify` | Final report (l.1575) | Phase 9 (l.1495) | end first |
| `/update-prd` | Phase 6 (l.230) | Phase 7 (l.300) | offer first |
| `/update-spec` | Phase 8 (l.163) | Phase 9 (l.189) | offer first |
| `/scan` | Phase 7 (l.678) | Phase 7 (l.768) | offer first |
| `/frames`, `/feedback`, `/prompt`, `/prompt-brainstorm`, `/prompt-grill-me`, `/diagnose-session` | none (`/diagnose-session` prints a `/feedback` line to type, l.78) | their last phase | — |

## 6. The not-found stops (Step 6, P10, `[M2]`)

Read: every `*_NOT_FOUND` id of §3.8; `/update-prd`'s `absent` branch; and every stop on `resolve-address`'s `status: absent` in the 25 callers `grep -l resolve-address plugins/*/commands/*.md` lists, each caller's resolution read for its `absent` disposition and for where its preflight stands.

### 6.1 The new text, in Task 10's form

Every *changes* row below takes, in place of its present `absent` disposition, this clause and then its own stop — `<K>` the key the address read, `<kind>` only where the row names one (no caller passes `<KIND>` to `resolve-address`, so a kind is named only where the stop itself knows it), and `--started` only where the row says the run's start came first (Global Constraints: `locate` takes `--started` only where the run has one):

> On a key address, first call `locate` (`Skill(skill: "workflows-core:specs-git", args: "locate")`) with `--key <K>`[ and `--kind <kind>`][ and `--started`, as that skill's *The call* gives it], and print its line. Where it found the folder — `where: default` or `where: branch` — stop with `<ID>: <K>'s folder is not in this checkout but exists where the line above says — do what that line says, then re-run this command; do not create the folder again.`, that line's action standing in place of <the runs the stop names today>. Where it found none, or on an `@<path>` address that names nothing, stop as before:

followed by the stop as it stands. For a row whose stop is the `key dir not found` question (no id of its own), the found case stops after the line and asks nothing — "re-entering a key that resolved cannot help", as `workflows-core:escalation-rules` *key dir not found* says of a folder that is there — and names that line's action in place of the creators the stop names; the none case asks the question as today.

### 6.2 Changes — 24 stops (22 in 20 files Task 10 edits; 2 requests)

"Fetched before the stop" is whether the run's preflight, with its best-effort fetch, comes before the resolution whose `absent` the stop is (yes: `--started` exists; no: the stop runs before the start).

| # | File:line | Stop | Fetched before? | Names today | Key / kind | Found-case text |
|---|---|---|---|---|---|---|
| 1 | product-workflows/commands/brd-interview.md:217 (Phase 0 step 5) | `BRD_INTERVIEW_NOT_FOUND` | yes (step 4 before step 5) | `/brd-intake <BRD-KEY> @<brd-file>`, `/brd-split` on its parent | `<BRD-KEY>`, none; `--started` | §6.1's, in place of `/brd-intake` and `/brd-split` |
| 2 | product-workflows/commands/brd-package.md:167 (step 5) | `BRD_PACKAGE_NOT_FOUND` | yes (step 4) | same two | `<BRD-KEY>`, none; `--started` | as 1 |
| 3 | product-workflows/commands/brd-reconcile.md:280 (step 5) | `BRD_RECONCILE_NOT_FOUND` | yes (step 4) | same two | `<BRD-KEY>`, none; `--started` | as 1 |
| 4 | product-workflows/commands/brd-split.md:110 (step 4) | `BRD_SPLIT_NOT_FOUND` | yes (step 3) | same two | `<BRD-KEY>`, none; `--started` | as 1 |
| 5 | product-workflows/commands/prd-ground.md:154 (step 5) | `PRD_GROUND_NOT_FOUND` | yes (step 4) | `/brd-intake`, `/brd-split`, `/create-prd <KEY>` | `<BRD-KEY>`, none; `--started` | §6.1's, in place of the three |
| 6 | product-workflows/commands/brd-proposal.md:94 (step 2) | `BRD_PROPOSAL_NOT_FOUND` | **no** (step 3 runs on `found` only) | no run ("prices an existing BRD container and creates none") | `<KEY>`, none | §6.1's |
| 7 | product-workflows/commands/prd-proposal.md:103 (step 2) | `PRD_PROPOSAL_NOT_FOUND` | **no** (step 3 on `found`) | no run | `<KEY>`, none | §6.1's |
| 8 | product-workflows/commands/update-spec.md:42 (step 3) | `UPDATE_SPEC_NOT_FOUND` | **no** (preflight on `found`) | no run ("check the address") | `<ADDRESS>`'s key, none | §6.1's |
| 9 | product-workflows/commands/create-ard.md:218 (step 3) | `CREATE_ARD_NOT_FOUND` | **no** ("`absent` runs no preflight at all", l.78) | `/create-prd <KEY>`, `/idea`, `/brd-split`, `/epics`, and by hand the open-pull-request and not-pulled cases `locate` now tells apart | `<KEY>`, none | §6.1's, in place of the runs and of the by-hand clause "where a /product-workflows:create-prd <KEY> run created the folder … rather than run /product-workflows:create-prd again" |
| 10 | product-workflows/commands/epics.md:45 (step 1) | `EPICS_NOT_FOUND` | **no** (preflight "at the end of step 1") | as 9, and the `epics/` branch case for an Epic address | `<ADDRESS>`'s key, none | as 9 |
| 11 | product-workflows/commands/specify.md:299 (step 3) | `SPECIFY_BRD_NOT_FOUND` | **no** ("`absent` runs no preflight at all", l.215) | as 9, plus `/brd-intake` | `<ADDRESS>`'s key, none | as 9 |
| 12 | product-workflows/commands/specify.md:250 (step 3) | `SPECIFY_EPIC_NOT_FOUND` | yes (the address resolved; the preflight ran before step 3) | "Run '/product-workflows:epics <PRD>' to draft this PRD's Epics" — wrong where the Epic is on an unmerged `epics/` branch | `<EPIC>`, `epic`; `--started` | §6.1's, in place of `/epics` |
| 13 | product-workflows/commands/create-prd.md:107 (step 2a, the `--from-prd` seed) | `CREATE_PRD_SEED_NOT_FOUND`, its `resolves to no folder` slot | yes (the seed is read only once step 2b's preflight has run, l.80–82) | "name a PRD that exists, or drop --from-prd" | `<seed>`, none — amended by ruling R-AG: a slice's carrier, `brd-link.md`, asserts `brd`, so `prd` would drop a slice's `prd.md`; `--started` | a stop of its own, where `locate` found the folder or could not tell: `resolves to no folder in this checkout, and the line above says where it is, or what could not be read to tell — do what that line says, then re-run, or drop --from-prd` (Task 10's fix round 1, minor 5: the slot's fixed tail read as if the PRD did not exist) |
| 14 | dev-workflows/commands/ready.md:437 (Phase 2) | `READY_FOCUS_NOT_FOUND` (a question) | yes (Phase 2 runs after the preflight, step 3 and `branch-check`, which may have moved the checkout off the Epic step 1 resolved) | no run; its three options | `<focus_key>`, `epic`; `--started` | `locate`'s line printed above the question, the question unchanged |
| 15 | dev-workflows/commands/conformance.md:48 (step 1) | `key dir not found` | **no** (preflight "at the end of step 1's address resolution") | no run | `<KEY>`, none | §6.1's question form |
| 16 | dev-workflows/commands/design.md:45 (step 1) | `key dir not found` | **no** | `/idea`, `/create-prd`, `/brd-split`, `/epics` | `<KEY>`, none | §6.1's question form, in place of the creators |
| 17 | dev-workflows/commands/fix.md:67 | `key dir not found` | **no** (preflight after resolution and placement) | no run | `<KEY>`, none | §6.1's question form |
| 18 | dev-workflows/commands/implement.md:152–158 | `key dir not found` | **no** (preflight l.178, after resolution l.143) | `/idea`, `/create-prd`, `/brd-split`, `/epics` | `<KEY>`, none | as 16 |
| 19 | dev-workflows/commands/ready.md:47 (step 1) | `key dir not found` | **no** | `/idea`, `/create-prd`, `/brd-split`, `/epics` | `<KEY>`, none | as 16 |
| 20 | product-workflows/commands/update-prd.md:35 (step 3), its `absent` branch | `key dir not found` | **no** (preflight on `found` only) | `/create-prd <ADDRESS>` | `<KEY>`, none | §6.1's question form, in place of `/create-prd` |
| 21 | security-workflows/commands/scan.md:93 (step 4) | `key dir not found` | **no** (preflight once the run key set is fixed, after resolution) | no run | `<KEY>`, none | §6.1's question form |
| 22 | workflows-core/commands/frames.md:70 (step 1) | `FRAMES_NO_FOLDER` | **no** (preflight on `found`) | "Re-run with '@<path>' to the folder, or with the key of one that exists" | `<KEY>`, none | §6.1's |
| 23 | docs-workflows/commands/document.md:34 (*Mode detection*) — **off-limits** | `key dir not found` | **no** (the run key set and preflight follow resolution) | `/idea`, `/create-prd`, `/brd-split`, `/epics` | `<KEY>`, none | request R1 |
| 24 | docs-workflows/commands/release-notes.md:59 (step 1) — **off-limits** | `key dir not found` | **no** (preflight l.197: "A run that stops on its address … stops before this") | `/idea`, `/create-prd`, `/brd-split`, `/epics` | `<KEY>`, none | request R2 |

Population, for Task 10's `to-fix.md`: 24 not-found stops, 8 of which run after the preflight's fetch (rows 1–5, 12–14) and 16 before it. M2's option A estimated "about 19 stops … two of them in `docs-workflows` files": the two are rows 23 and 24.

### 6.3 No change — and why

| Where | What | Why |
|---|---|---|
| `COMMAND_NOT_FOUND` — dev-workflows/commands/fix.md:133, 290; implement.md:1050, 1058, 1172, 1205, 1535, 1653, 1908–1909; upgrade.md:205, 215, 383, 440; vuln.md:194, 204, 548 | a test command the run cannot find | not a folder |
| `DIAGNOSE_SESSION_NOT_FOUND` — workflows-core/commands/diagnose-session.md:30, 32 | a session's transcripts | not a folder |
| `EPICS_FOCUS_NOT_FOUND` — product-workflows/commands/epics.md:653 | a retired check, named in prose ("there is nothing left to validate here and no stop to raise") | no stop |
| product-workflows/commands/create-prd.md:159–165 | `CREATE_PRD_BRD_NOT_FOUND` and `CREATE_ARD_BRD_NOT_FOUND` named as retired; `CREATE_ARD_NOT_FOUND`, `SPECIFY_BRD_NOT_FOUND`, `EPICS_NOT_FOUND`, `PRD_GROUND_NOT_FOUND` named as stops that "each name `/product-workflows:create-prd` as the run that **creates** a `PRD-` folder where none exists" | no stop here; the sentence stays true of their `where: none` case after Task 10, which Task 10's end-to-end read and Task 14's sweep re-read |
| Lists of a command's stops (brd-proposal.md:1131, prd-proposal.md:1011, create-ard.md:58, 78, 228, 1165, brd-split.md:1988, create-prd.md:1023, specify.md:202, 215, 338, 1419, epics.md:33, 195, ready.md:33, 114, 141) | mentions of stops above | the stop is edited where it stands; Task 10 re-reads each mention against it |
| The creating commands: `/idea` (idea.md:56–58), `/create-prd` (create-prd.md:168, step 5), `/brd-intake` (brd-intake.md:84, step 7, off-limits) | `absent` creates the folder | M2's option C, a creating command's `absent` on a folder `locate` would find elsewhere — filed in `to-fix.md` by Task 10 Step 7, not built |
| A whole name or an `@<path>` that resolves `absent` after the preflight moved the checkout — brd-interview.md:182, brd-package.md:140, brd-reconcile.md:219, brd-split.md:75, create-prd.md:49, 168, idea.md:44, 58, prd-ground.md:68, update-prd.md:32, vuln.md:48, brd-intake.md:44 | `workflows-core:addressing` §1's stop | its text is `addressing` §1's, and it already names the token, the branch it was read on and the branch the run stands on, and says to merge that branch: the preflight knew where the folder was |
| `absent` dispositions that are no stop — design.md:145 (a fresh PRD-dir name), ready.md:202 (records "not found — no specs-repo footprint yet"), epics.md:553, 559 (`vi_spec_present: false`), release-notes.md:216 (a signal), brd-package.md:853/864 and brd-reconcile.md:1317 (a decision left unread, "which is no stop"), the ledger reads of brd-interview.md:4856, brd-package.md:2822, brd-reconcile.md:4914, brd-split.md:2071, prd-ground.md:4289 (`unresolved`) | no stop | outside the census |
| `/vuln` on a plain key that resolves `absent` (vuln.md:48; `addressing` §1: "a caller that goes on keyless on `absent` (`/dev-workflows:vuln`)") | goes on keyless | no stop; RESOLVE-BEFORE-FETCH reaches it silently — a key whose folder is only on an unmerged branch runs keyless. Raised as a concern, for the same `to-fix.md` entry as option C |
| `key dir not found` for a folder gone mid-run — specify.md:745, 876 | a folder that resolved earlier in the run | not `resolve-address`'s `absent`: the folder was found; outside M2 |

### 6.4 Requests — off-limits files

**R1.** File: `plugins/docs-workflows/commands/document.md`. Content anchor: *Mode detection*, the Keyed mode (Mode A) bullet, the sentence opening "**`status: absent` is a stop, not a folder to create**".

Before:

```text
**`status: absent` is a stop, not a folder to create** — it surfaces the `key dir not found` rule in `Skill(skill: "workflows-core:reference", args: "escalation-rules stops")` (`choices: ["Re-enter key (you'll be prompted)", "Cancel"]`; *Cancel* ends the run) and names what creates a folder this command reads — **all three creators, not one**:
```

After:

```text
**`status: absent` is a stop, not a folder to create** — on a key address it first calls `locate` (`Skill(skill: "workflows-core:specs-git", args: "locate")`) with `--key <KEY>` and no `--kind` or `--started`, since it comes before the run's start, and prints its line. Where it found the folder — `where: default` or `where: branch` — the run stops there, naming that line's action in place of a creator, and asks for no key: re-entering a key that names an existing folder cannot help. Where it found none, or on an `@<path>` address that names nothing, it surfaces the `key dir not found` rule in `Skill(skill: "workflows-core:reference", args: "escalation-rules stops")` (`choices: ["Re-enter key (you'll be prompted)", "Cancel"]`; *Cancel* ends the run) and names what creates a folder this command reads — **all three creators, not one**:
```

**R2.** File: `plugins/docs-workflows/commands/release-notes.md`. Content anchor: Phase 0 step 1, the sentence opening "**`absent` is a stop, not a folder to create** — this command creates no folder in the specs tree."

Before:

```text
**`absent` is a stop, not a folder to create** — this command creates no folder in the specs tree. Surface the `key dir not found` rule in `Skill(skill: "workflows-core:reference", args: "escalation-rules stops")` (`choices: ["Re-enter key (you'll be prompted)", "Cancel"]`; *Cancel* ends the run) and name what does create one:
```

After:

```text
**`absent` is a stop, not a folder to create** — this command creates no folder in the specs tree. On a key address, first call `locate` (`Skill(skill: "workflows-core:specs-git", args: "locate")`) with `--key <KEY>` and no `--kind` or `--started`, since the stop comes before the run's start, and print its line. Where it found the folder — `where: default` or `where: branch` — stop there, naming that line's action in place of a creator, and ask for no key: re-entering a key that names an existing folder cannot help. Where it found none, or on an `@<path>` address that names nothing, surface the `key dir not found` rule in `Skill(skill: "workflows-core:reference", args: "escalation-rules stops")` (`choices: ["Re-enter key (you'll be prompted)", "Cancel"]`; *Cancel* ends the run) and name what does create one:
```

Both requests take effect only once Task 12's skill section names `locate`; until then the `Skill(skill: "workflows-core:specs-git", args: "locate")` call has no section to follow.

## 7. Gates (Step 8)

`SPECS_GIT=1 bash <scratch>/gates-noself.sh > <scratch>/gates-T1.log 2>&1; echo "EXIT=$?" >> <scratch>/gates-T1.log`, from the worktree's top level (41 steps, `check-docs.sh --selftest` left out: this branch changes nothing under `scripts/`, `.github/` or `.gitattributes`). On this base, before the census file existed: **`EXIT=0`**, every step green, `validate-catalog` at `0 error(s), 0 warning(s)`; step 40 `specs-git selftest: PASS (2265 checks)`, step 41 `mutants: 195 checked, 0 stale`. The three conditions for leaving the self-test out (`CLAUDE.md` § Running the gates) each print nothing.

## 8. The stop under each *Ending early* (Task 3 Step 8, `[M3]`)

Read on Task 3's tree: the `**Ending early.**` paragraph of each of the 34 commands that ask (§3.3's askers loop, its 34 non-logging start callers), for whether `ask.stopped` — the stop a first start takes on its question's *Still in progress* (`workflows-core:specs-repo-git` §3.5, *A pipeline command asks first*), before its preflight — falls under a phrase the paragraph already has: a stop a shared reference's return leads the run to take, a universal stop route, a phase's every stop or any answer that ends the run. Where the paragraph names its stops by list and leaves this one out, the edit adds it, as the same words in every file, `the start's *Still in progress* (\`workflows-core:specs-repo-git\` §3.5)`, to the list that sends it down the refusal tail and skips the preflight: the run-ending answers' list where the paragraph's stop-before-the-preflight sentence is general; that sentence's own list where it enumerates (`/ready`, `/upgrade`, `/vuln`, `/frames`); both in `/scan`, whose pre-preflight sentence enumerates too. Counted after the edits: `grep -rc "the start's \*Still in progress\* (\`workflows-core:specs-repo-git\` §3.5)" plugins --include=*.md` — 14 in 13 files (`scan.md` 2).

| Command | Phrase it already has | Result |
|---|---|---|
| `/conformance` | none — a list (Phase 0's, (b)'s, (c)'s stops; the run-ending answers) | **edited**: run-ending answers, "which skips only the preflight" |
| `/design` | "every stop a shared reference's return leads the run to" | covered |
| `/fix` | "every stop a shared reference's return leads the run to"; "A stop before the specs-repo preflight takes it too" | covered |
| `/implement` | "every stop a shared reference's return leads the run to"; "every other stop this command names" | covered |
| `/ready` | none — a list, and a list of stops before the preflight | **edited**: the before-the-preflight list |
| `/upgrade` | none — every stop after the preflight, by list, and "A run-flag stop before the preflight" | **edited**: the before-the-preflight sentence |
| `/vuln` | as `/upgrade` | **edited**: the before-the-preflight sentence |
| `/docs-audit` | "Every stop in this command takes the same route"; exceptions end before step 2, the preflight is step 3 | covered (stop route) |
| `/docs-brand` | "On a standalone run each stop takes the stop route" | covered (stop route) |
| `/docs-capture` | "Every stop in this command takes the same route"; its five no-tail ends are listed and this is none | covered (stop route) |
| `/docs-init` | "Every stop in this command takes the same route"; exceptions end before step 1, the preflight is step 2 | covered (stop route) |
| `/docs-verify` | as `/docs-capture` | covered (stop route) |
| `/docs-write` | as `/docs-capture` (six no-tail ends) | covered (stop route) |
| `/document` | none — a list; "A stop before the preflight skips only the preflight" | **request** (Task 3 report, *Open requests*) |
| `/release-notes` | none — a list, and a list of stops before the preflight | **request** (Task 3 report, *Open requests*) |
| `/brd-intake` | "every stop a shared reference's return leads it to take" | covered (off-limits file; no request needed) |
| `/brd-interview` | "every stop a shared reference's return leads it to take" | covered |
| `/brd-package` | "every stop a shared reference's return leads it to take" | covered |
| `/brd-proposal` | "every stop a shared reference's return leads it to take" | covered |
| `/brd-reconcile` | "every stop a shared reference's return leads it to take" | covered |
| `/brd-split` | "every stop a shared reference's return leads it to take" | covered |
| `/create-ard` | none — a list; "A stop before step 1's preflight skips only the preflight" | **edited**: run-ending answers |
| `/create-prd` | none — a list; "A stop before step 2b's preflight skips only the preflight" | **edited**: run-ending answers |
| `/epics` | none — a list; "A stop before step 1's preflight skips only the preflight" | **edited**: run-ending answers |
| `/harvest-decisions` | "each Phase 0 stop" — its preflight is Phase 0 step 3 | covered |
| `/idea` | none — a list; "A stop before step 1's preflight skips only the preflight" | **edited**: run-ending answers |
| `/prd-ground` | "each Phase 0 stop … every stop a shared reference's return leads it to take"; "any other answer that ends the run" | covered |
| `/prd-proposal` | "every stop a shared reference's return leads it to take" | covered |
| `/promote-decisions` | "each other Phase 0 and `promotion-guards` stop" (its preflight is `promotion-guards` step 4, Phase 0 step 3); "any other answer that ends the run" | covered |
| `/specify` | none — a list; "A stop before the preflight skips only the preflight" | **edited**: run-ending answers |
| `/update-prd` | none — a list; "A stop before step 3's preflight skips only the preflight" | **edited**: run-ending answers |
| `/update-spec` | none — a list; "A stop before step 3's preflight skips only the preflight" | **edited**: run-ending answers |
| `/scan` | none — a list, and a list of stops before the preflight | **edited**: both lists |
| `/frames` | none — every stop after the preflight, by list, and Phase 0's stops before it, by list | **edited**: the before-the-preflight list |

**Totals:** 34 read; 19 covered by a phrase they already hold; 13 edited in this batch's files; 2 requests (`document.md`, `release-notes.md`, both `plugins/docs-workflows/`), listed for Task 16's step to DOC-D-G1 and open until that session lands them.

## 9. The citations the routed requests reach (Task 13, I13)

Measured on Task 13's tree — `ca91eb10b` with Task 13's edits and its fix rounds 1 to 3's — from the worktree's top level. Task 12 routed `phase-handoff require-on-main` and `phase-handoff branch-check` to the `specs-git` skill; this section lists every citation of PH that `check-citations` counts for those two entry points, with the text that serves it after routing, and the check that holds the list to the tree. **Re-derived on 2026-12-19 on the merge of `origin/main` `43d95e635` into the branch** (the docs-workflows to-fix release: docs-workflows 1.56.0, workflows-core 1.114.6, product-workflows 3.99.12), by §9.6's recipe: main's edits to `docs-workflows/commands/document.md` and `release-notes.md` moved their counted sentences' lines and added four `branch-check` citations there (two of §4.4, two of §3.2), main's Phase 6 edit to `product-workflows/commands/create-prd.md` added two sentences counted `la` for both gates, and main's §4.0 and §5 edits to PH changed three serving texts' bytes; §9.1's citation counts, §9.3's line numbers, §9.4's `H`, `R` and `W` bytes, §9.5's `B`, `H` and `W` rows and one line number in its notes, §9.6's output and §9.7's list are this tree's. The sections, the callers and §9.5's second table did not move.

### 9.1 The counts

| What | Command | Here | Brief (ruling R-K) |
|---|---|---|---|
| `require-on-main` request sections / citations | `python3 scripts/reference-parts.py check-citations \| grep 'entry-point file'` | 21 / 335 | 21 |
| `branch-check` request sections / citations | the same line | 29 / 389 | 28 (R-K: 29) |
| routed request sections | the two above, 21 + 29 | 50, in 35 distinct `##` sections, 15 of which request both | 49 (R-K: 50) |
| `branch-check` callers | `grep -lE 'phase-handoff branch-check' plugins/*/commands/*.md \| wc -l` | 25 | 24 (R-K: 25) |
| `require-on-main` consumers | `grep -lE 'phase-handoff require-on-main' plugins/*/commands/*.md \| wc -l` | 16 (and `workflows-core:ard-resolution`, whose *Output* is the 21st request section) | 16 |

`check-citations` counts one citation for each sentence and each entry-point file it judges that sentence against: inside a `##` section requesting the entry point (`in` below); inside a section requesting another entry point of PH, the entry point having been requested in an earlier section of the file (`ie`); and outside every requesting section, after the file's first one and before its first load of the whole reference (`la`). So one sentence in a section requesting both gates is two citations, as in `check-citations`. Of the 335 `require-on-main` citations, 187 stand in its 21 request sections, 101 are `ie` and 47 `la`; of the 389 `branch-check` citations, 216, 120 and 53. The list below holds 390 sentences, 335 marked `rom` and 389 marked `bc` — `check-citations`' own totals, which §9.6's check compares.

### 9.2 The routed set

The loader's paragraph on `phase-handoff` (`plugins/workflows-core/skills/reference/SKILL.md`) now states it, and the entry-point rules (`skills/reference/entry-files.md`) defer to it. A citation of PH — by name, by a request with no second argument, or by its file's path — reads neither the reference nor an entry point's file in two cases:

1. **The request's own sentence.** A citation, in the sentence that makes either request, of that entry point's own section itself — §3 for `require-on-main`, §6 for `branch-check`, never one of its subsections — is served by the skill's text and the script's output (`S`): the script runs that section, and the skill says how to call it and read what it returns.
2. **The files beside the skill.** In a `##` section making the `require-on-main` request, a citation that `gates.md`, `stops.md` or `stops-missing.md` holds, by the line under its title — which the loader's paragraph defers to, naming no section of its own — is served by that file (`G`, `T`, `M`), read for it unless its text is in the conversation word for word. `gates.md` always is once the section's request has run, since the skill reads it before it acts on any `require-on-main` return. A section held in part is held for a citation only where its sentence names a phrase that line quotes for it, as the entry-point rules read a held part. The case is scoped to sections requesting `require-on-main` because those files are what that request's skill reads; a `branch-check` request reads none of them.

Every other citation is served as the entry-point rules say: from any text this run has already read that holds it (an entry-point file, a file beside the skill, or the whole reference); else from the file of an entry point its section requests (`handoff-to-main`'s file, read by that request); else, for `branch-check`'s file or `require-on-main`'s, the file of one the citing file requested in an earlier section — new in this task, since those two requests read no file, so a later citation of a section their files hold would otherwise read the whole reference; else the whole reference.

**§4.4's row F is not one of case 2's phrases.** `stops.md` holds the row-F bullet, under its own phrase *a caller's own stop on a file in the folder*, but a citation naming only "§4.4's row F" names no phrase of the file's held-sections line, so neither the loader nor the skill, which reads `stops.md` and `stops-missing.md` for a stop citing a phrase their held-sections lines quote, serves it from that file: it is served by the entry-point rules, from `require-on-main.md`. A `row F` phrase would also take `dev-workflows/commands/conformance.md:114/3` and `dev-workflows/commands/ready.md:867/3`, whose sentences name rows D's and E's commands beside row F's, which `stops.md` did not hold at Task 13. **Since the final review's fix wave** (its I1) `stops.md` holds rows C″, D and E too and `stops-missing.md` row G, each under a phrase of its own that no counted sentence names, and `stops-missing.md` is read with `stops.md`, which holds the rows and *Naming a landing* its paragraphs name; §9.4's bytes are that wave's, and §9.6's check, run on its tree, still prints PASS, the classification unchanged.

### 9.3 The off-limits files

Read against the routed set before it was written into the loader, the three off-limits `branch-check` callers change in one place only: each request sentence's §6 — `docs-workflows/commands/document.md:219/1`, `docs-workflows/commands/release-notes.md:232/1` and `product-workflows/commands/brd-intake.md:178/1` — is served by the skill's text and the script's output, which run §6, where Task 12's rules had the citation itself read `branch-check.md` (`brd-intake.md`) or look it up in the whole reference its section had loaded (`document.md`, `release-notes.md`). No file of theirs requests `require-on-main`, so case 2 never reaches them, and every other citation they hold is served as before: *The first missing document* in `document.md` and `release-notes.md` by the whole reference their own sentences load (`args: "phase-handoff"`, which `document.md:313` calls the whole reference), and their handoff citations by `handoff-to-main.md`. Nothing fails, `check-citations` passes with the three files unedited, and no request is needed.

### 9.4 The serving texts

| Code | Text | Bytes (`wc -c`) |
|---|---|---|
| `S` | the skill's text, `plugins/workflows-core/skills/specs-git/SKILL.md`, and the script's output | 29,462 (the output is printed, not read) |
| `G` | `plugins/workflows-core/skills/specs-git/gates.md` | 13,836 |
| `T` | `plugins/workflows-core/skills/specs-git/stops.md` | 27,008 |
| `M` | `plugins/workflows-core/skills/specs-git/stops-missing.md` | 27,882 |
| `B` | `plugins/workflows-core/reference-parts/phase-handoff/branch-check.md` | 54,759 |
| `H` | `plugins/workflows-core/reference-parts/phase-handoff/handoff-to-main.md` | 119,385 |
| `R` | `plugins/workflows-core/reference-parts/phase-handoff/require-on-main.md` | 234,980 |
| `W` | the whole reference, `plugins/workflows-core/references/phase-handoff.md` | 401,235 |

### 9.5 What serves them

Citations by the texts that serve them (a citation naming several §s counts once under each text it names):

| Text | `rom` citations | read for one of them | `bc` citations | read for one of them |
|---|---|---|---|---|
| `S` | 56 | — | 66 | — |
| `G` | 24 | 1 | 24 | 1 |
| `T` | 0 | 0 | 0 | 0 |
| `M` | 10 | 3 | 10 | 3 |
| `B` | 16 | 7 | 19 | 9 |
| `H` | 96 | 13 | 116 | 15 |
| `R` | 169 | 16 | 169 | 16 |
| `W` | 7 | 3 | 28 | 8 |

"Read for one of them" counts the citations at which the text is read: for that citation (no suffix in the list), or, for `H`, by its section's `handoff-to-main` request (`/q`); every other citation of that text finds it in the conversation already (`/c`). `T` serves none: every sentence naming one of its held phrases is reached with `require-on-main.md` already in the conversation — *Naming a landing* at `dev-workflows/commands/design.md:178/1` and `/2`, *On a read-only specs mount* at `dev-workflows/commands/conformance.md:114/5` and `product-workflows/commands/brd-reconcile.md:752/1` among them — or, at `product-workflows/commands/update-prd.md:125/1`, outside every section requesting `require-on-main`, the whole reference loaded. Every `W` read is a whole load a command's own sentence makes (`args: "phase-handoff"`) for a section no file the rules name holds there: §4.0's register (`dev-workflows/commands/conformance.md:733/1`, `dev-workflows/commands/ready.md:735/1`, `product-workflows/commands/epics.md:1034/1`); §3.2's *Worktree matches the ref* in a section requesting `branch-check` alone (`product-workflows/commands/idea.md:101/1`, `product-workflows/commands/update-prd.md:102/1`); and *The first missing document* outside every section requesting `require-on-main` (`docs-workflows/commands/document.md:153/1`, `docs-workflows/commands/release-notes.md:148/1`, `security-workflows/commands/scan.md:569/1`).

The request sections, by what they read after routing — for Task 15's measure. Like `check-citations`, the classification reads each file in the order of its text, so a definition section standing above the phases that invoke it is read first: `/brd-reconcile`'s Phase 0 reads nothing by that order alone — `require-on-main.md` having been read for a citation between it and *The cross-BRD write guard* above it, which a run executes later — so a run that executes Phase 0 first reads `require-on-main.md` there:

| Entry point | Sections | Read nothing | Read `R` | Read `B` | Read `M` | Read `G` | Read `H` | Read `W` |
|---|---|---|---|---|---|---|---|---|
| `require-on-main` | 21 | 5 | 14 | 5 | 3 | 1 | 0 | 0 |
| `branch-check` | 29 | 7 | 12 | 8 | 3 | 0 | 2 | 4 |

The five `require-on-main` sections that read nothing are `ard-resolution.md`'s *Output*, `/brd-reconcile`'s Phase 0 and *Contract mode*, `/design` Phase 2.5 and `/epics` Phase 2.6; the seven `branch-check` sections are the Phase 0 of `/brd-intake`, `/brd-proposal`, `/fix`, `/frames`, `/scan`, `/vuln` and `/brd-reconcile`. `/brd-reconcile`'s Phase 0 reads nothing because the list reads a file in the order of its text, and *The cross-BRD write guard* (line 112), a definition its later phases invoke, stands above it and reads `branch-check.md`, and a citation between the two, outside every section requesting a gate (line 185), reads `require-on-main.md`; `check-citations` judges a file in that order too. The four that read `W` are `/document`'s, `/release-notes`', `/idea`'s and `/update-prd`'s Phase 0, each by a whole load its own sentence makes.

### 9.6 The list's own check

Run from the worktree's top level; it prints `t13 list check: PASS` on this tree. It runs `check-citations` with a line logging each citation its census counts, and serves each counted sentence again, in the order `check-citations` reads it, by the loader's paragraph on `phase-handoff` and its entry-point rules, tried in this order: case 1, the request's own section itself (`S`); a lookup from a text this run has already read (`/c`), the smallest that holds it — the skill reading `gates.md` before it acts on any `require-on-main` return, and a `handoff-to-main` request reading its file; case 2, in a section requesting `require-on-main`, the smallest file beside the skill that holds it; `handoff-to-main.md`, read by its section's request (`/q`); the smaller of `branch-check.md` and `require-on-main.md` that holds it, where its section — or, for those two, an earlier section of the citing file — requests that entry point; and the whole reference. It fails where a counted sentence is not listed, is listed twice, or is listed under any row but the one it derives — section, `rom` and `bc` columns, and each § with its code and suffix; where a row omits a § its sentence cites; where the list's marks differ from `check-citations`' printed counts; where `G`, `T` or `M` serves a § that file's held-sections line does not hold for the sentence — held whole, or held in part with one of its quoted phrases in the sentence, each normalised as `check-citations` normalises a rule name; and where §9.4's bytes or a row of §9.5's two tables differ from what it derives. With `T13_PRINT=1` in its environment it prints the list's table instead, the one §9.7 holds.

```bash
python3 - <<'PYEOF'
import contextlib, io, os, re
from collections import Counter, OrderedDict, defaultdict
from pathlib import Path

CENSUS = "docs/superpowers/plans/2026-12-11-git-g1-p3b2a-census.md"
SK, EF = "plugins/workflows-core/skills/specs-git/", "plugins/workflows-core/reference-parts/phase-handoff/"
PH, ROM, BC, H2M = "phase-handoff", "require-on-main", "branch-check", "handoff-to-main"
# 1. check-citations, with a line logging each citation its census counts for an entry-point file.
src = open("scripts/reference-parts.py", encoding="utf-8").read()
A = "                        for e in early:\n                            entry_census[(r, e)][1] += 1\n"
B = "                    for e in holders:\n                        entry_census[(r, e)][1] += 1\n"
assert src.count(A) == 1 and src.count(B) == 1, "check-citations' census lines moved: update this recipe"
src = src.replace(A, A + "                            LOG.append((rel, bi, a, e, 'early', here_sec, line_at(at, a), "
                                  "joined[a:b], [], [t for _, t in calls], []))\n")
src = src.replace(B, B + "                        LOG.append((rel, bi, a, e, ('in' if e in (inside or ()) else 'ie' if inside "
                                  "else 'la'), here_sec, line_at(at, a), joined[a:b], [n for _, n in numbers], "
                                  "[t for _, t in calls], sorted(asked[r].get(here_sec, ()))))\n")
rp = {"__name__": "rp", "__file__": "scripts/reference-parts.py", "LOG": []}
exec(compile(src, "reference-parts.py", "exec"), rp)
out = io.StringIO()
with contextlib.redirect_stdout(out):
    rc = rp["cmd_check_citations"](Path(".").resolve(), False)
census = {m.group(1): (int(m.group(2)), int(m.group(3))) for m in re.finditer(
    r"entry-point file phase-handoff (\S+): (\d+) request section\(s\), (\d+) citation\(s\) checked", out.getvalue())}
# 2. Each counted sentence, in the order check-citations reads them, served as the loader's paragraph on
# phase-handoff and its entry-point rules say.
PATH = {"S": SK + "SKILL.md", "G": SK + "gates.md", "T": SK + "stops.md", "M": SK + "stops-missing.md",
        "B": EF + "branch-check.md", "H": EF + "handoff-to-main.md", "R": EF + "require-on-main.md",
        "W": "plugins/workflows-core/references/phase-handoff.md"}
SIZE = {c: os.path.getsize(p) for c, p in PATH.items()}
ent = rp["load_entries"](Path(".").resolve())[PH]
DECL = {"R": ent.entries[ROM], "B": ent.entries[BC], "H": ent.entries[H2M], "G": ent.skills["gates"],
        "T": ent.skills["stops"], "M": ent.skills["stops-missing"]}
FILE = {ROM: "R", BC: "B", H2M: "H"}
holds = lambda c, n, text: c == "W" or rp["holds_cited"](DECL[c], n, text)
sent, first = OrderedDict(), defaultdict(dict)
for rel, bi, a, e, mode, sec, line, text, nums, calls, secreq in rp["LOG"]:
    s = sent.setdefault((rel, bi, a), {"rel": rel, "sec": sec, "line": line, "text": text, "nums": nums,
                                       "calls": calls, "secreq": set(secreq), "modes": {}})
    s["modes"][e] = mode
    if mode == "in" and e in (ROM, BC):
        first[rel][e] = min(first[rel].get(e, sec), sec)
conv = defaultdict(set)   # per file, the texts a run has read so far
for s in sent.values():
    C, t = conv[s["rel"]], " ".join(s["text"].split())
    req = {c[1] for c in s["calls"] if len(c) == 2 and c[0] == PH}
    whole = any(c == [PH] for c in s["calls"])
    after = lambda e: e in first[s["rel"]] and (s["sec"] is None or first[s["rel"]][e] < s["sec"])
    served = []
    for n in list(dict.fromkeys(s["nums"])) or ["-"]:
        if n == "-":
            code = "S" if req & {ROM, BC} else "H" if H2M in req else "W" if whole else "?"
            served.append((n, code, "" if code == "S" else "c" if code in C else ""))
        elif (n == "3" and ROM in req) or (n == "6" and BC in req):   # case 1: the request's own sentence
            served.append((n, "S", ""))
        elif [c for c in "GTMBHRW" if c in C and holds(c, n, t)]:     # a lookup, from a text already read
            served.append((n, min((c for c in "GTMBHRW" if c in C and holds(c, n, t)), key=SIZE.get), "c"))
        elif ROM in s["secreq"] and [c for c in "GTM" if holds(c, n, t)]:   # case 2: a file beside the skill
            served.append((n, min((c for c in "GTM" if holds(c, n, t)), key=SIZE.get), ""))
        elif H2M in s["secreq"] and holds("H", n, t):                 # handoff-to-main's file, read by its request
            served.append((n, "H", "q"))
        elif [FILE[e] for e in (BC, ROM) if (e in s["secreq"] or after(e)) and holds(FILE[e], n, t)]:
            served.append((n, min((FILE[e] for e in (BC, ROM) if (e in s["secreq"] or after(e))
                                   and holds(FILE[e], n, t)), key=SIZE.get), ""))
        else:                                                         # anywhere else: the whole reference
            served.append((n, "W", ""))
    for n, code, how in served:
        if code != "S" and how in ("", "q"):
            C.add(code)
    C |= {"H"} if H2M in req else set()
    C |= {"G"} if ROM in req else set()   # the skill reads gates.md before it acts on the return
    s["served"] = served
MODE = {"in": "in", "ie": "ie", "la": "la"}
rows, n = OrderedDict(), Counter()
for s in sent.values():
    if not set(s["modes"]) & {ROM, BC}:
        continue
    key = (s["rel"][len("plugins/"):], s["line"])
    n[key] += 1
    cell = " ".join("%s:%s%s" % ("§" + m if m != "-" else "–", c, "/" + h if h else "") for m, c, h in s["served"])
    rows["%s:%d/%d" % (key + (n[key],))] = (s, "| `%s:%d/%d` | %s | %s | %s | %s |" % (
        key + (n[key],) + ("–" if s["sec"] is None else s["sec"], s["modes"].get(ROM, ""), s["modes"].get(BC, ""), cell)))
if os.environ.get("T13_PRINT"):
    print("| Citation | Section | rom | bc | Cited → served by |\n|---|---|---|---|---|")
    print("\n".join(r for _, r in rows.values()))
    raise SystemExit(0)
# 3. The list, row by row: each counted sentence once, with the code and suffix of each § it cites.
body = open(CENSUS, encoding="utf-8").read()
START, END = "<!-- t13-list:" + "start -->", "<!-- t13-list:" + "end -->"   # split, so this recipe holds neither
listed = {}
problems = []
for line in body[body.index(START):body.index(END)].splitlines():
    m = re.match(r"^\| `([^`]+)` \|", line)
    if m:
        if m.group(1) in listed:
            problems.append("listed twice: " + m.group(1))
        listed[m.group(1)] = line
for cid in sorted(set(rows) - set(listed)):
    problems.append("counted, not listed: " + cid)
for cid in sorted(set(listed) - set(rows)):
    problems.append("listed, not counted: " + cid)
for cid in sorted(set(rows) & set(listed)):
    s, want = rows[cid]
    if listed[cid] != want:
        problems.append("%s: listed %r, derived %r" % (cid, listed[cid], want))
    cited = set(re.findall(r"§([\d.]+):", listed[cid]))
    for num in sorted(set(s["nums"]) - cited):
        problems.append("%s: its sentence cites §%s, which the row omits" % (cid, num))
marks = Counter(e for s, _ in rows.values() for e in s["modes"] if e in (ROM, BC))
for e in (ROM, BC):
    if marks[e] != census[e][1]:
        problems.append("%s: the list marks %d, check-citations counts %d" % (e, marks[e], census[e][1]))
# 4. Each § served from a file beside the skill, checked against that file's held-sections line.
held = {}
for code in "GTM":
    line = next(l for l in open(PATH[code], encoding="utf-8") if l.startswith("This file holds "))
    line = line[len("This file holds "):line.index(" of `phase-handoff`")]
    part = {x: re.findall(r'"([^"]+)"', p) for x, p in re.findall(r"§(\d+(?:\.\d+)*) \(([^)]*)\)", line)}
    held[code] = ([x for x in re.findall(r"§(\d+(?:\.\d+)*)", re.sub(r"\([^)]*\)", "", line)) if x not in part], part)
checked = Counter()
for cid, (s, _) in rows.items():
    for num, code, how in s["served"]:
        if code in held:
            whole, part = held[code]
            checked[code] += 1
            if not (any(num == w or num.startswith(w + ".") for w in whole)
                    or any(rp["norm"](p) in rp["norm"](s["text"]) for p in part.get(num, ()))):
                problems.append("%s: serves §%s from %s, whose held-sections line does not hold it" % (cid, num, code))
# 5. §9.4's bytes and §9.5's tables, derived again.
for code, size in SIZE.items():
    if not re.search(r"^\| `%s` \| [^|]+ \| %s\b" % (code, format(size, ",")), body, re.M):
        problems.append("§9.4 does not give %s's bytes as %s" % (code, format(size, ",")))
for code in "SGTMBHRW":
    cols = []
    for e in (ROM, BC):
        mine = [s for s, _ in rows.values() if e in s["modes"] and code in {c for _, c, _ in s["served"]}]
        cols += [str(len(mine)), "—" if code == "S" else
                 str(sum(1 for s in mine if any(c == code and h in ("", "q") for _, c, h in s["served"])))]
    want = "| `%s` | %s |" % (code, " | ".join(cols))
    if want not in body:
        problems.append("§9.5 lacks the row %r" % want)
reads = defaultdict(set)
for s, _ in rows.values():
    reads[(s["rel"], s["sec"])] |= {c for _, c, h in s["served"] if c != "S" and h in ("", "q")}
for e in (ROM, BC):
    secs = {(s["rel"], s["sec"]) for s, _ in rows.values() if s["modes"].get(e) == "in"}
    cells = [len(secs), sum(1 for k in secs if not reads[k])] + [sum(1 for k in secs if c in reads[k]) for c in "RBMGHW"]
    want = "| `%s` | %s |" % (e, " | ".join(map(str, cells)))
    if want not in body:
        problems.append("§9.5 lacks the row %r" % want)
print("check-citations exit %d; sections/citations: %s" % (rc, census))
print("listed %d, counted %d; marked rom %d, bc %d; skill-file citations checked: %s"
      % (len(listed), len(rows), marks[ROM], marks[BC], dict(sorted(checked.items()))))
for p in problems:
    print("FAIL " + p)
print("t13 list check: " + ("FAIL" if problems or rc else "PASS"))
PYEOF
```

**Re-derived by Task 15's review round on `1c91ba4c3`** (Task 14's edits to PH and the skill's files had moved six of §9.4's byte figures — `S`, `T`, `M`, `B`, `R` and `W` — so the recipe failed on them; they are corrected above, and §9.5 and §9.7 did not change). Its output on this tree:

```text
check-citations exit 0; sections/citations: {'require-on-main': (21, 335), 'branch-check': (29, 389), 'handoff-to-main': (25, 149)}
listed 390, counted 390; marked rom 335, bc 389; skill-file citations checked: {'G': 24, 'M': 10}
t13 list check: PASS
```

### 9.7 The list

One row for each sentence `check-citations` counts for either routed entry point, in the order it reads them. `Citation` is `<file under plugins/>:<line>/<n>`, the `n`th counted sentence beginning on that line. `Section` is the line of its `##` heading. `rom` and `bc` give how the sentence is counted for `require-on-main` and for `branch-check` — `in`, `ie` or `la` (§9.1), blank where it is not. `Cited → served by` gives each § of PH its sentence cites, by `check-citations`' reading, and the text that serves it (§9.4's codes), `–` standing for a citation naming no §: a request, or a whole load. A code alone is read for that citation, or, for `S`, served by the request's own run; `/c` is in the conversation already, read earlier in the run; `/q` is `handoff-to-main.md`, read by its section's `handoff-to-main` request.

<!-- t13-list:start -->
| Citation | Section | rom | bc | Cited → served by |
|---|---|---|---|---|
| `dev-workflows/commands/conformance.md:59/1` | 37 | in | in | §4.4:M |
| `dev-workflows/commands/conformance.md:110/1` | 37 | in | in | §6:S |
| `dev-workflows/commands/conformance.md:112/1` | 37 | in | in | §5:R §3:S |
| `dev-workflows/commands/conformance.md:112/2` | 37 | in | in | §3.4:R/c |
| `dev-workflows/commands/conformance.md:114/1` | 37 | in | in | §4.4:M/c |
| `dev-workflows/commands/conformance.md:114/2` | 37 | in | in | §3.2:R/c |
| `dev-workflows/commands/conformance.md:114/3` | 37 | in | in | §4.4:R/c §3.5:R/c |
| `dev-workflows/commands/conformance.md:114/4` | 37 | in | in | §4.4:M/c |
| `dev-workflows/commands/conformance.md:114/5` | 37 | in | in | §4.4:R/c |
| `dev-workflows/commands/conformance.md:116/1` | 37 | in | in | §2.2:R/c |
| `dev-workflows/commands/conformance.md:118/1` | 37 | in | in | §3.2:R/c |
| `dev-workflows/commands/conformance.md:118/2` | 37 | in | in | §3.2:R/c |
| `dev-workflows/commands/conformance.md:131/1` | 37 | in | in | §2.2:R/c |
| `dev-workflows/commands/conformance.md:131/2` | 37 | in | in | §3.5:R/c |
| `dev-workflows/commands/conformance.md:165/1` | 142 | la | la | §3.2:R/c |
| `dev-workflows/commands/conformance.md:168/1` | 142 | la | la | §5:R/c |
| `dev-workflows/commands/conformance.md:175/1` | 142 | la | la | §3.7:G/c |
| `dev-workflows/commands/conformance.md:733/1` | 704 | la | la | §4.0:W |
| `dev-workflows/commands/conformance.md:746/1` | 744 | ie | ie | §4.3:W/c |
| `dev-workflows/commands/conformance.md:749/1` | 744 | ie | ie | §4.0:H/c §4.3:H/c |
| `dev-workflows/commands/conformance.md:790/1` | 744 | ie | ie | §2:H/c §2.9:H/c §2.2:H/c |
| `dev-workflows/commands/conformance.md:795/1` | 744 | ie | ie | §4.1:H/c |
| `dev-workflows/commands/design.md:64/1` | 36 | in | in | §4.4:M |
| `dev-workflows/commands/design.md:142/1` | 36 | in | in | §6:S |
| `dev-workflows/commands/design.md:149/1` | 36 | in | in | §3.2:R |
| `dev-workflows/commands/design.md:149/2` | 36 | in | in | §3:S §3.7:R/c §4.4:M/c §3.3:R/c |
| `dev-workflows/commands/design.md:150/1` | 36 | in | in | §4.4:M/c |
| `dev-workflows/commands/design.md:158/1` | 36 | in | in | §4.4:R/c |
| `dev-workflows/commands/design.md:165/1` | 36 | in | in | §3:S §3.4:R/c §3.7:G/c |
| `dev-workflows/commands/design.md:178/1` | 36 | in | in | §4.4:R/c |
| `dev-workflows/commands/design.md:178/2` | 36 | in | in | §4.4:R/c |
| `dev-workflows/commands/design.md:181/1` | 36 | in | in | §3.3:R/c §3.2:R/c §4.4:R/c |
| `dev-workflows/commands/design.md:185/1` | 36 | in | in | §4.4:M/c |
| `dev-workflows/commands/design.md:191/1` | 36 | in | in | §3.2:R/c |
| `dev-workflows/commands/design.md:201/1` | 36 | in | in | §6:S |
| `dev-workflows/commands/design.md:313/1` | 306 | in | ie | §3:S §3.7:G/c |
| `dev-workflows/commands/design.md:319/1` | 306 | in | ie | §3.4:R/c §3.7:G/c |
| `dev-workflows/commands/design.md:321/1` | 306 | in | ie | §5:R/c |
| `dev-workflows/commands/design.md:332/1` | 306 | in | ie | §4.4:M/c |
| `dev-workflows/commands/design.md:351/1` | 340 | la | la | §4.4:M/c |
| `dev-workflows/commands/design.md:790/1` | 782 | ie | in | §4.3:H/q |
| `dev-workflows/commands/design.md:793/1` | 782 | ie | in | §2:H/c §2.2:H/c |
| `dev-workflows/commands/design.md:795/1` | 782 | ie | in | §4.1:H/c §4.3:H/c |
| `dev-workflows/commands/design.md:795/2` | 782 | ie | in | §4.3:H/c |
| `dev-workflows/commands/design.md:797/1` | 782 | ie | in | §2.2:H/c §2.3:H/c §2.6:H/c |
| `dev-workflows/commands/design.md:808/1` | 782 | ie | in | §6:S §6.2:B |
| `dev-workflows/commands/design.md:935/1` | 910 | la | la | §3.3:R/c §3.4:R/c |
| `dev-workflows/commands/fix.md:71/1` | 26 |  | in | §6:S |
| `dev-workflows/commands/implement.md:93/1` | 20 | in | in | §6:B |
| `dev-workflows/commands/implement.md:94/1` | 20 | in | in | §4.4:R §3.3:R |
| `dev-workflows/commands/implement.md:195/1` | 20 | in | in | §4.4:R/c |
| `dev-workflows/commands/implement.md:208/1` | 20 | in | in | §6:S |
| `dev-workflows/commands/implement.md:227/1` | 20 | in | in | §3.3:R/c |
| `dev-workflows/commands/implement.md:233/1` | 20 | in | in | §4.4:R/c |
| `dev-workflows/commands/implement.md:234/1` | 20 | in | in | §4.4:R/c |
| `dev-workflows/commands/implement.md:333/1` | 20 | in | in | §3.4:R/c |
| `dev-workflows/commands/implement.md:370/1` | 20 | in | in | §5:R/c |
| `dev-workflows/commands/implement.md:370/2` | 20 | in | in | §5:R/c |
| `dev-workflows/commands/implement.md:370/3` | 20 | in | in | §3:S §3.7:G/c |
| `dev-workflows/commands/implement.md:375/1` | 20 | in | in | §4.4:R/c |
| `dev-workflows/commands/implement.md:378/1` | 20 | in | in | §4.4:R/c |
| `dev-workflows/commands/implement.md:432/1` | 20 | in | in | §4.4:R/c |
| `dev-workflows/commands/implement.md:445/1` | 20 | in | in | §4.4:R/c |
| `dev-workflows/commands/implement.md:453/1` | 20 | in | in | §3:S §3.3:R/c |
| `dev-workflows/commands/implement.md:782/1` | 765 | la | la | §3.2:R/c |
| `dev-workflows/commands/implement.md:1331/1` | 1234 | la | la | §4.4:R/c |
| `dev-workflows/commands/implement.md:1370/1` | 1234 | la | la | §3.2:R/c |
| `dev-workflows/commands/implement.md:1496/1` | 1490 | ie | ie | §4.3:H/q §4.1:H/q §3.4:R/c |
| `dev-workflows/commands/implement.md:1500/1` | 1490 | ie | ie | §2:H/c |
| `dev-workflows/commands/implement.md:1625/1` | 1577 | la | la | §4.1:H/c |
| `dev-workflows/commands/implement.md:1752/1` | 1707 | la | la | §2:H/c |
| `dev-workflows/commands/implement.md:1796/1` | 1759 | la | la | §2.2:B/c §2.3:H/c §2.6:H/c |
| `dev-workflows/commands/implement.md:1925/1` | 1898 | la | la | §4.4:R/c |
| `dev-workflows/commands/ready.md:197/1` | 37 |  | in | §6:S |
| `dev-workflows/commands/ready.md:197/2` | 37 |  | in | §6.1:B §6.3:B §6.2:B |
| `dev-workflows/commands/ready.md:197/3` | 37 |  | in | §6.2:B/c |
| `dev-workflows/commands/ready.md:230/1` | 216 | in | ie | §3:S §3.2:R §3.7:G §3.4:R §3.3:R §3.6:R |
| `dev-workflows/commands/ready.md:230/2` | 216 | in | ie | §3.3:R/c |
| `dev-workflows/commands/ready.md:371/1` | 330 | la | la | §3.2:R/c |
| `dev-workflows/commands/ready.md:391/1` | 330 | la | la | §4.4:R/c |
| `dev-workflows/commands/ready.md:735/1` | 652 | ie | ie | §4.0:W |
| `dev-workflows/commands/ready.md:763/1` | 652 | ie | ie | §4.3:W/c §4.0:W/c |
| `dev-workflows/commands/ready.md:763/2` | 652 | ie | ie | §4.0:W/c |
| `dev-workflows/commands/ready.md:763/3` | 652 | ie | ie | §3.4:R/c |
| `dev-workflows/commands/ready.md:763/4` | 652 | ie | ie | §4.3:H/c |
| `dev-workflows/commands/ready.md:766/1` | 652 | ie | ie | §2:H/c §2.9:H/c §2.2:H/c |
| `dev-workflows/commands/ready.md:769/1` | 652 | ie | ie | §2.2:H/c §4.1:H/c |
| `dev-workflows/commands/ready.md:774/1` | 652 | ie | ie | §4.1:H/c §4.3:H/c |
| `dev-workflows/commands/ready.md:776/1` | 652 | ie | ie | §2.2:B/c §2.3:H/c §2.6:H/c |
| `dev-workflows/commands/ready.md:867/1` | 652 | ie | ie | §4.4:R/c |
| `dev-workflows/commands/ready.md:867/2` | 652 | ie | ie | §3.2:R/c |
| `dev-workflows/commands/ready.md:867/3` | 652 | ie | ie | §4.4:R/c §3.5:R/c |
| `dev-workflows/commands/ready.md:867/4` | 652 | ie | ie | §4.4:R/c |
| `dev-workflows/commands/ready.md:889/1` | 652 | ie | ie | §2.4:H/c §2.7:H/c |
| `dev-workflows/commands/ready.md:895/1` | 652 | ie | ie | §4.3:H/c |
| `dev-workflows/commands/vuln.md:49/1` | 46 |  | in | §6:S |
| `docs-workflows/commands/document.md:153/1` | 66 |  | in | §4.4:W |
| `docs-workflows/commands/document.md:161/1` | 66 |  | in | §4.4:W/c |
| `docs-workflows/commands/document.md:169/1` | 66 |  | in | §4.4:W/c |
| `docs-workflows/commands/document.md:203/1` | 66 |  | in | §3.2:W/c |
| `docs-workflows/commands/document.md:219/1` | 66 |  | in | §6:S |
| `docs-workflows/commands/document.md:219/2` | 66 |  | in | §6:W/c |
| `docs-workflows/commands/document.md:313/1` | 66 |  | in | §4.4:W/c |
| `docs-workflows/commands/release-notes.md:148/1` | 38 |  | in | §4.4:W |
| `docs-workflows/commands/release-notes.md:156/1` | 38 |  | in | §4.4:W/c |
| `docs-workflows/commands/release-notes.md:164/1` | 38 |  | in | §4.4:W/c |
| `docs-workflows/commands/release-notes.md:198/1` | 38 |  | in | §3.2:W/c |
| `docs-workflows/commands/release-notes.md:232/1` | 38 |  | in | §6:S |
| `docs-workflows/commands/release-notes.md:816/1` | 787 |  | ie | §4.3:W/c |
| `docs-workflows/commands/release-notes.md:820/1` | 787 |  | ie | §4.1:H/c §4.3:H/c |
| `docs-workflows/commands/release-notes.md:830/1` | 787 |  | ie | §2:H/c |
| `docs-workflows/commands/release-notes.md:898/1` | 787 |  | ie | §4.4:W/c |
| `docs-workflows/commands/release-notes.md:898/2` | 787 |  | ie | –:W/c |
| `docs-workflows/commands/release-notes.md:903/1` | 787 |  | ie | §4.4:W/c |
| `product-workflows/commands/brd-intake.md:178/1` | 29 |  | in | §6:S |
| `product-workflows/commands/brd-intake.md:2070/1` | 2068 |  | ie | §4.3:H/q |
| `product-workflows/commands/brd-intake.md:2088/1` | 2068 |  | ie | §4.1:H/c |
| `product-workflows/commands/brd-intake.md:2092/1` | 2068 |  | ie | §2.2:H/c §2.6:H/c |
| `product-workflows/commands/brd-intake.md:2103/1` | 2068 |  | ie | §2:H/c §2.3:H/c §4.1:H/c |
| `product-workflows/commands/brd-intake.md:2113/1` | 2068 |  | ie | §2.9:H/c §2.2:H/c §4.1:H/c |
| `product-workflows/commands/brd-intake.md:2123/1` | 2068 |  | ie | §4.1:H/c §4.3:H/c |
| `product-workflows/commands/brd-intake.md:2136/1` | 2068 |  | ie | §2.9:H/c §1:H/c |
| `product-workflows/commands/brd-intake.md:2307/1` | 2303 |  | la | §4.1:H/c |
| `product-workflows/commands/brd-interview.md:205/1` | 172 | in | in | §3.2:R |
| `product-workflows/commands/brd-interview.md:287/1` | 172 | in | in | §6:S |
| `product-workflows/commands/brd-interview.md:289/1` | 172 | in | in | §5:R/c §3:S |
| `product-workflows/commands/brd-interview.md:299/1` | 172 | in | in | §3.7:G/c §3.3:R/c |
| `product-workflows/commands/brd-interview.md:312/1` | 172 | in | in | §3.4:R/c |
| `product-workflows/commands/brd-interview.md:352/1` | 172 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-interview.md:365/1` | 172 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-interview.md:432/1` | 172 | in | in | §3.7:G/c §3.3:R/c §5:R/c |
| `product-workflows/commands/brd-interview.md:466/1` | 172 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-interview.md:548/1` | 172 | in | in | §3:S |
| `product-workflows/commands/brd-interview.md:558/1` | 172 | in | in | §3.7:G/c |
| `product-workflows/commands/brd-interview.md:4237/1` | 4148 | ie | ie | §4.3:H/q §2.1:H/q |
| `product-workflows/commands/brd-interview.md:4239/1` | 4148 | ie | ie | §4.3:H/c §4.1:H/c §3.4:R/c |
| `product-workflows/commands/brd-interview.md:4247/1` | 4148 | ie | ie | §2.1:H/c |
| `product-workflows/commands/brd-interview.md:4250/1` | 4148 | ie | ie | §2.1:H/c |
| `product-workflows/commands/brd-interview.md:4260/1` | 4148 | ie | ie | §4.1:H/c |
| `product-workflows/commands/brd-interview.md:4264/1` | 4148 | ie | ie | §2.2:H/c §2.6:H/c |
| `product-workflows/commands/brd-interview.md:4276/1` | 4148 | ie | ie | §2:H/c §2.9:H/c §2.2:H/c |
| `product-workflows/commands/brd-interview.md:4311/1` | 4148 | ie | ie | §4.1:H/c |
| `product-workflows/commands/brd-interview.md:4327/1` | 4148 | ie | ie | §4.1:H/c §2.4:H/c |
| `product-workflows/commands/brd-interview.md:4339/1` | 4148 | ie | ie | §2.3:H/c §2.6:H/c |
| `product-workflows/commands/brd-interview.md:4624/1` | 4353 | la | la | §2.3:H/c §2.6:H/c |
| `product-workflows/commands/brd-interview.md:4633/1` | 4353 | la | la | §3.4:R/c §3.7:G/c |
| `product-workflows/commands/brd-interview.md:4766/1` | 4762 | la | la | §4.1:H/c |
| `product-workflows/commands/brd-package.md:156/1` | 130 | in | in | §3.2:R |
| `product-workflows/commands/brd-package.md:158/1` | 130 | in | in | §2.2:R/c |
| `product-workflows/commands/brd-package.md:236/1` | 130 | in | in | §6:S |
| `product-workflows/commands/brd-package.md:245/1` | 130 | in | in | §6:B §6.2:B |
| `product-workflows/commands/brd-package.md:275/1` | 130 | in | in | §5:R/c §3:S |
| `product-workflows/commands/brd-package.md:279/1` | 130 | in | in | §4.0:R/c |
| `product-workflows/commands/brd-package.md:287/1` | 130 | in | in | §3.7:G/c §4.4:R/c §3.3:R/c |
| `product-workflows/commands/brd-package.md:323/1` | 130 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-package.md:337/1` | 130 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-package.md:355/1` | 130 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-package.md:357/1` | 130 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-package.md:386/1` | 130 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-package.md:390/1` | 130 | in | in | §3.2:R/c |
| `product-workflows/commands/brd-package.md:398/1` | 130 | in | in | §3:S §3.7:G/c §4.4:R/c |
| `product-workflows/commands/brd-package.md:455/1` | 130 | in | in | §3:S |
| `product-workflows/commands/brd-package.md:457/1` | 130 | in | in | §3.7:G/c |
| `product-workflows/commands/brd-package.md:524/1` | 130 | in | in | §4.0:R/c |
| `product-workflows/commands/brd-package.md:683/1` | 130 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-package.md:737/1` | 130 | in | in | §3.2:R/c |
| `product-workflows/commands/brd-package.md:743/1` | 130 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-package.md:787/1` | 130 | in | in | §3.2:R/c |
| `product-workflows/commands/brd-package.md:1940/1` | 1926 | ie | ie | §2.1:H/q §4.3:H/q |
| `product-workflows/commands/brd-package.md:1943/1` | 1926 | ie | ie | §4.3:H/c |
| `product-workflows/commands/brd-package.md:2542/1` | 2540 | ie | ie | §4.3:H/c |
| `product-workflows/commands/brd-package.md:2547/1` | 2540 | ie | ie | §2:H/c §2.9:H/c |
| `product-workflows/commands/brd-package.md:2560/1` | 2540 | ie | ie | §2.1:H/c |
| `product-workflows/commands/brd-package.md:2561/1` | 2540 | ie | ie | §4.1:H/c |
| `product-workflows/commands/brd-package.md:2562/1` | 2540 | ie | ie | §4.3:H/c |
| `product-workflows/commands/brd-package.md:2565/1` | 2540 | ie | ie | §2.8:H/c |
| `product-workflows/commands/brd-package.md:2569/1` | 2540 | ie | ie | §4.1:H/c §4.3:H/c |
| `product-workflows/commands/brd-package.md:2573/1` | 2540 | ie | ie | §4.3:H/c |
| `product-workflows/commands/brd-package.md:2762/1` | 2758 | la | la | §4.1:H/c |
| `product-workflows/commands/brd-proposal.md:169/1` | 72 |  | in | §6:S |
| `product-workflows/commands/brd-proposal.md:314/1` | 229 |  | la | §6.1:B |
| `product-workflows/commands/brd-proposal.md:578/1` | 576 | in | ie | §3:S |
| `product-workflows/commands/brd-proposal.md:590/1` | 576 | in | ie | §4.4:R |
| `product-workflows/commands/brd-proposal.md:631/1` | 576 | in | ie | §3.4:R/c |
| `product-workflows/commands/brd-proposal.md:1042/1` | 1035 | ie | ie | §4.3:H/q |
| `product-workflows/commands/brd-proposal.md:1058/1` | 1035 | ie | ie | §2:H/c §2.9:H/c §1:B/c |
| `product-workflows/commands/brd-proposal.md:1213/1` | 1179 | la | la | §4.1:H/c |
| `product-workflows/commands/brd-reconcile.md:124/1` | 112 | in | in | §6:S §6.3:B |
| `product-workflows/commands/brd-reconcile.md:124/2` | 112 | in | in | §3:S |
| `product-workflows/commands/brd-reconcile.md:145/1` | 112 | in | in | §2.2:B/c |
| `product-workflows/commands/brd-reconcile.md:185/1` | 172 | la | la | §3.3:R |
| `product-workflows/commands/brd-reconcile.md:269/1` | 208 | in | in | §3.2:R/c |
| `product-workflows/commands/brd-reconcile.md:352/1` | 208 | in | in | §6:S |
| `product-workflows/commands/brd-reconcile.md:402/1` | 208 | in | in | §5:R/c §3:S |
| `product-workflows/commands/brd-reconcile.md:446/1` | 208 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-reconcile.md:459/1` | 208 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-reconcile.md:670/1` | 208 | in | in | §3:S |
| `product-workflows/commands/brd-reconcile.md:697/1` | 208 | in | in | §3:S |
| `product-workflows/commands/brd-reconcile.md:703/1` | 208 | in | in | §3.3:R/c §5:R/c |
| `product-workflows/commands/brd-reconcile.md:720/1` | 208 | in | in | §3:S |
| `product-workflows/commands/brd-reconcile.md:725/1` | 208 | in | in | §3.3:R/c |
| `product-workflows/commands/brd-reconcile.md:731/1` | 208 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-reconcile.md:744/1` | 208 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-reconcile.md:752/1` | 208 | in | in | §3.6:R/c §4.4:R/c |
| `product-workflows/commands/brd-reconcile.md:798/1` | 208 | in | in | §5:R/c |
| `product-workflows/commands/brd-reconcile.md:811/1` | 208 | in | in | §3.2:R/c |
| `product-workflows/commands/brd-reconcile.md:954/1` | 948 | in | ie | §5:R/c |
| `product-workflows/commands/brd-reconcile.md:961/1` | 948 | in | ie | §3:S §3.3:R/c |
| `product-workflows/commands/brd-reconcile.md:1165/1` | 1025 | ie | ie | §4.3:H/q |
| `product-workflows/commands/brd-reconcile.md:1169/1` | 1025 | ie | ie | §2:H/c §2.9:H/c §2.3:H/c §2.2:B/c |
| `product-workflows/commands/brd-reconcile.md:1178/1` | 1025 | ie | ie | §2.3:H/c |
| `product-workflows/commands/brd-reconcile.md:1185/1` | 1025 | ie | ie | §4.1:H/c |
| `product-workflows/commands/brd-reconcile.md:3899/1` | 3886 | la | la | §5:R/c |
| `product-workflows/commands/brd-reconcile.md:4353/1` | 4345 | ie | ie | §4.3:H/c |
| `product-workflows/commands/brd-reconcile.md:4359/1` | 4345 | ie | ie | §2:H/c §2.9:H/c |
| `product-workflows/commands/brd-reconcile.md:4384/1` | 4345 | ie | ie | §4.1:H/c |
| `product-workflows/commands/brd-reconcile.md:4718/1` | 4395 | la | la | §3.4:R/c |
| `product-workflows/commands/brd-split.md:179/1` | 65 | in | in | §6:S |
| `product-workflows/commands/brd-split.md:181/1` | 65 | in | in | §5:R §3:S |
| `product-workflows/commands/brd-split.md:187/1` | 65 | in | in | §3.7:G/c §3.3:R/c |
| `product-workflows/commands/brd-split.md:197/1` | 65 | in | in | §3.4:R/c |
| `product-workflows/commands/brd-split.md:238/1` | 65 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-split.md:251/1` | 65 | in | in | §4.4:R/c |
| `product-workflows/commands/brd-split.md:323/1` | 65 | in | in | §5:R/c §3.4:R/c |
| `product-workflows/commands/brd-split.md:337/1` | 65 | in | in | §3:S |
| `product-workflows/commands/brd-split.md:345/1` | 65 | in | in | §3.7:G/c §3.3:R/c |
| `product-workflows/commands/brd-split.md:394/1` | 65 | in | in | §3.7:G/c §3.3:R/c §5:R/c |
| `product-workflows/commands/brd-split.md:463/1` | 65 | in | in | §4.4:R/c §3.2:R/c |
| `product-workflows/commands/brd-split.md:1733/1` | 1731 | ie | ie | §4.3:H/q |
| `product-workflows/commands/brd-split.md:1733/2` | 1731 | ie | ie | §4.0:H/c |
| `product-workflows/commands/brd-split.md:1733/3` | 1731 | ie | ie | §4.3:H/c §4.1:H/c |
| `product-workflows/commands/brd-split.md:1747/1` | 1731 | ie | ie | §2:H/c §2.9:H/c |
| `product-workflows/commands/brd-split.md:1782/1` | 1731 | ie | ie | §2.3:H/c §2.6:H/c |
| `product-workflows/commands/brd-split.md:1791/1` | 1731 | ie | ie | §2.3:H/c §2.6:H/c |
| `product-workflows/commands/brd-split.md:1920/1` | 1796 | la | la | §2.3:H/c §2.6:H/c |
| `product-workflows/commands/brd-split.md:2060/1` | 2039 | la | la | §4.1:H/c |
| `product-workflows/commands/brd-split.md:2112/1` | 2104 | la | la | §1:H/c |
| `product-workflows/commands/brd-split.md:2127/1` | 2104 | la | la | §3.5:R/c |
| `product-workflows/commands/create-ard.md:235/1` | 40 | in | in | §6:S |
| `product-workflows/commands/create-ard.md:259/1` | 40 | in | in | §5:R |
| `product-workflows/commands/create-ard.md:262/1` | 40 | in | in | §3.2:R/c |
| `product-workflows/commands/create-ard.md:293/1` | 40 | in | in | §4.4:R/c |
| `product-workflows/commands/create-ard.md:315/1` | 40 | in | in | §4.4:R/c |
| `product-workflows/commands/create-ard.md:339/1` | 40 | in | in | §3:S |
| `product-workflows/commands/create-ard.md:394/1` | 40 | in | in | §5:R/c |
| `product-workflows/commands/create-ard.md:400/1` | 40 | in | in | §3.4:R/c |
| `product-workflows/commands/create-ard.md:406/1` | 40 | in | in | §3.4:R/c |
| `product-workflows/commands/create-ard.md:416/1` | 40 | in | in | §3.4:R/c |
| `product-workflows/commands/create-ard.md:419/1` | 40 | in | in | §3:S |
| `product-workflows/commands/create-ard.md:424/1` | 40 | in | in | §3.7:G/c |
| `product-workflows/commands/create-ard.md:493/1` | 40 | in | in | §3:S §3.7:G/c |
| `product-workflows/commands/create-ard.md:495/1` | 40 | in | in | §4.4:R/c |
| `product-workflows/commands/create-ard.md:517/1` | 512 | la | la | §3:R/c |
| `product-workflows/commands/create-ard.md:517/2` | 512 | la | la | §3:R/c |
| `product-workflows/commands/create-ard.md:519/1` | 512 | la | la | §3.2:R/c |
| `product-workflows/commands/create-ard.md:575/1` | 547 | la | la | §5:R/c |
| `product-workflows/commands/create-ard.md:590/1` | 547 | la | la | §3.4:R/c |
| `product-workflows/commands/create-ard.md:633/1` | 547 | la | la | §5:R/c |
| `product-workflows/commands/create-ard.md:998/1` | 981 | ie | ie | §2.3:H/q |
| `product-workflows/commands/create-ard.md:1023/1` | 981 | ie | ie | §4.3:H/c §4.1:H/c |
| `product-workflows/commands/create-ard.md:1023/2` | 981 | ie | ie | §4.0:H/c §4.3:H/c §4.1:H/c |
| `product-workflows/commands/create-ard.md:1023/3` | 981 | ie | ie | §3.4:R/c |
| `product-workflows/commands/create-ard.md:1023/4` | 981 | ie | ie | §3.7:G/c §4.1:H/c §4.3:H/c |
| `product-workflows/commands/create-ard.md:1023/5` | 981 | ie | ie | §2:H/c §2.2:H/c |
| `product-workflows/commands/create-ard.md:1201/1` | 1195 | la | la | §4.1:H/c |
| `product-workflows/commands/create-ard.md:1211/1` | 1195 | la | la | §5:R/c |
| `product-workflows/commands/create-prd.md:87/1` | 26 | in | in | §3.2:R |
| `product-workflows/commands/create-prd.md:115/1` | 26 | in | in | §3:R/c |
| `product-workflows/commands/create-prd.md:126/1` | 26 | in | in | §6:S |
| `product-workflows/commands/create-prd.md:126/2` | 26 | in | in | §6:B |
| `product-workflows/commands/create-prd.md:126/3` | 26 | in | in | §6.1:B/c §6.2:B/c |
| `product-workflows/commands/create-prd.md:126/4` | 26 | in | in | §2.2:B/c |
| `product-workflows/commands/create-prd.md:136/1` | 26 | in | in | §3:S §3.7:R/c |
| `product-workflows/commands/create-prd.md:136/2` | 26 | in | in | §4.4:R/c |
| `product-workflows/commands/create-prd.md:136/3` | 26 | in | in | §3.4:R/c |
| `product-workflows/commands/create-prd.md:136/4` | 26 | in | in | §3.1:R/c |
| `product-workflows/commands/create-prd.md:404/1` | 26 | in | in | §3.4:R/c |
| `product-workflows/commands/create-prd.md:423/1` | 26 | in | in | §5:R/c |
| `product-workflows/commands/create-prd.md:425/1` | 26 | in | in | §3:S §3.7:G/c |
| `product-workflows/commands/create-prd.md:954/1` | 923 | ie | ie | §4.3:H/q |
| `product-workflows/commands/create-prd.md:960/1` | 923 | ie | ie | §2:H/c |
| `product-workflows/commands/create-prd.md:984/1` | 964 | la | la | §4.1:H/c |
| `product-workflows/commands/create-prd.md:984/2` | 964 | la | la | §4.1:H/c §2.2:B/c |
| `product-workflows/commands/create-prd.md:1050/1` | 1046 | la | la | §4.1:H/c |
| `product-workflows/commands/epics.md:194/1` | 28 | in | in | §6:S |
| `product-workflows/commands/epics.md:196/1` | 28 | in | in | §3:S |
| `product-workflows/commands/epics.md:196/2` | 28 | in | in | §3.3:R |
| `product-workflows/commands/epics.md:204/1` | 28 | in | in | §4.4:R/c |
| `product-workflows/commands/epics.md:253/1` | 28 | in | in | §3.2:R/c |
| `product-workflows/commands/epics.md:560/1` | 545 | in | ie | §3:S §3.7:G/c |
| `product-workflows/commands/epics.md:560/2` | 545 | in | ie | §4.4:R/c §3.3:R/c |
| `product-workflows/commands/epics.md:560/3` | 545 | in | ie | §3.2:R/c |
| `product-workflows/commands/epics.md:560/4` | 545 | in | ie | §3.3:R/c |
| `product-workflows/commands/epics.md:1034/1` | 1000 | la | la | §4.0:W |
| `product-workflows/commands/epics.md:1064/1` | 1062 | ie | ie | §4.3:W/c |
| `product-workflows/commands/epics.md:1064/2` | 1062 | ie | ie | §4.1:H/c |
| `product-workflows/commands/epics.md:1064/3` | 1062 | ie | ie | §4.0:H/c |
| `product-workflows/commands/epics.md:1064/4` | 1062 | ie | ie | §4.3:H/c |
| `product-workflows/commands/epics.md:1064/5` | 1062 | ie | ie | §4.3:H/c §3.3:R/c §4.1:H/c |
| `product-workflows/commands/epics.md:1069/1` | 1062 | ie | ie | §2:H/c §2.2:H/c §2.9:H/c |
| `product-workflows/commands/epics.md:1069/2` | 1062 | ie | ie | §4.1:H/c |
| `product-workflows/commands/idea.md:101/1` | 33 |  | in | §3.2:W |
| `product-workflows/commands/idea.md:168/1` | 33 |  | in | §6:S |
| `product-workflows/commands/idea.md:686/1` | 676 |  | ie | §4.3:W/c §4.1:W/c |
| `product-workflows/commands/idea.md:696/1` | 676 |  | ie | §4.1:H/c |
| `product-workflows/commands/idea.md:701/1` | 676 |  | ie | §2:H/c §2.9:H/c |
| `product-workflows/commands/idea.md:713/1` | 676 |  | ie | §2.4:H/c §2.7:H/c §2.6:H/c §2.2:H/c |
| `product-workflows/commands/prd-ground.md:142/1` | 43 | in | in | §3.2:R |
| `product-workflows/commands/prd-ground.md:144/1` | 43 | in | in | §3.2:R/c |
| `product-workflows/commands/prd-ground.md:144/2` | 43 | in | in | §3:R/c |
| `product-workflows/commands/prd-ground.md:144/3` | 43 | in | in | §3.1:R/c |
| `product-workflows/commands/prd-ground.md:144/4` | 43 | in | in | §3.3:R/c §3.1:R/c |
| `product-workflows/commands/prd-ground.md:275/1` | 43 | in | in | §6:S |
| `product-workflows/commands/prd-ground.md:292/1` | 43 | in | in | §3:S |
| `product-workflows/commands/prd-ground.md:292/2` | 43 | in | in | §3:R/c |
| `product-workflows/commands/prd-ground.md:294/1` | 43 | in | in | §4.0:R/c |
| `product-workflows/commands/prd-ground.md:297/1` | 43 | in | in | §3.4:R/c |
| `product-workflows/commands/prd-ground.md:308/1` | 43 | in | in | §3.3:R/c |
| `product-workflows/commands/prd-ground.md:383/1` | 43 | in | in | §3.3:R/c |
| `product-workflows/commands/prd-ground.md:490/1` | 43 | in | in | §4.4:R/c |
| `product-workflows/commands/prd-ground.md:544/1` | 43 | in | in | §3.3:R/c |
| `product-workflows/commands/prd-ground.md:611/1` | 43 | in | in | §3:S |
| `product-workflows/commands/prd-ground.md:612/1` | 43 | in | in | §3.7:G/c §3.3:R/c |
| `product-workflows/commands/prd-ground.md:1377/1` | 1363 | la | la | §3.2:R/c |
| `product-workflows/commands/prd-ground.md:3695/1` | 3693 | ie | ie | §4.3:H/q §4.1:H/q |
| `product-workflows/commands/prd-ground.md:3703/1` | 3693 | ie | ie | §4.1:H/c |
| `product-workflows/commands/prd-ground.md:3703/2` | 3693 | ie | ie | §2.2:H/c §2.6:H/c |
| `product-workflows/commands/prd-ground.md:3707/1` | 3693 | ie | ie | §2:H/c §2.9:H/c §1:H/c |
| `product-workflows/commands/prd-ground.md:3720/1` | 3693 | ie | ie | §2.2:H/c |
| `product-workflows/commands/prd-ground.md:3724/1` | 3693 | ie | ie | §2.9:H/c |
| `product-workflows/commands/prd-ground.md:3759/1` | 3693 | ie | ie | §2.9:H/c §2.2:H/c §4.1:H/c |
| `product-workflows/commands/prd-ground.md:4209/1` | 4096 | la | la | §4.1:H/c |
| `product-workflows/commands/prd-proposal.md:106/1` | 80 | in | in | §3.2:R |
| `product-workflows/commands/prd-proposal.md:198/1` | 80 | in | in | §6:S |
| `product-workflows/commands/prd-proposal.md:200/1` | 80 | in | in | §3:S |
| `product-workflows/commands/prd-proposal.md:260/1` | 80 | in | in | §3.2:R/c |
| `product-workflows/commands/prd-proposal.md:346/1` | 80 | in | in | §3.2:R/c |
| `product-workflows/commands/prd-proposal.md:875/1` | 868 | ie | ie | §4.3:H/q |
| `product-workflows/commands/prd-proposal.md:898/1` | 868 | ie | ie | §2:H/c §2.9:H/c §1:H/c §2.3:H/c |
| `product-workflows/commands/prd-proposal.md:1059/1` | 1055 | la | la | §4.1:H/c |
| `product-workflows/commands/specify.md:307/1` | 36 | in | in | §6:S |
| `product-workflows/commands/specify.md:331/1` | 36 | in | in | §4.4:M |
| `product-workflows/commands/specify.md:353/1` | 36 | in | in | §4.4:R |
| `product-workflows/commands/specify.md:377/1` | 36 | in | in | §3:S |
| `product-workflows/commands/specify.md:432/1` | 36 | in | in | §5:R/c |
| `product-workflows/commands/specify.md:436/1` | 36 | in | in | §3.4:R/c |
| `product-workflows/commands/specify.md:442/1` | 36 | in | in | §3.4:R/c |
| `product-workflows/commands/specify.md:451/1` | 36 | in | in | §3.4:R/c |
| `product-workflows/commands/specify.md:454/1` | 36 | in | in | §3:S |
| `product-workflows/commands/specify.md:459/1` | 36 | in | in | §3.7:G/c |
| `product-workflows/commands/specify.md:535/1` | 36 | in | in | §3:S §3.7:G/c |
| `product-workflows/commands/specify.md:537/1` | 36 | in | in | §4.4:R/c |
| `product-workflows/commands/specify.md:698/1` | 631 | ie | in | §4.4:R/c |
| `product-workflows/commands/specify.md:721/1` | 631 | ie | in | §6.1:B |
| `product-workflows/commands/specify.md:724/1` | 631 | ie | in | §3.3:R/c |
| `product-workflows/commands/specify.md:735/1` | 631 | ie | in | §3.4:R/c |
| `product-workflows/commands/specify.md:847/1` | 631 | ie | in | §6:S |
| `product-workflows/commands/specify.md:850/1` | 631 | ie | in | §6:S |
| `product-workflows/commands/specify.md:861/1` | 631 | ie | in | §5:R/c |
| `product-workflows/commands/specify.md:895/1` | 631 | ie | in | §3.2:R/c |
| `product-workflows/commands/specify.md:943/1` | 631 | ie | in | §5:R/c |
| `product-workflows/commands/specify.md:1381/1` | 1352 | ie | in | §4.3:H/q |
| `product-workflows/commands/specify.md:1386/1` | 1352 | ie | in | §2:H/c §2.2:H/c |
| `product-workflows/commands/specify.md:1394/1` | 1352 | ie | in | §6:S |
| `product-workflows/commands/specify.md:1536/1` | 1510 | la | la | §4.1:H/c |
| `product-workflows/commands/specify.md:1545/1` | 1510 | la | la | §5:R/c |
| `product-workflows/commands/specify.md:1575/1` | 1510 | la | la | §3.4:R/c §3.3:R/c |
| `product-workflows/commands/update-prd.md:44/1` | 25 |  | in | §6:S |
| `product-workflows/commands/update-prd.md:102/1` | 25 |  | in | §3.2:W |
| `product-workflows/commands/update-prd.md:123/1` | 25 |  | in | §4.0:W/c |
| `product-workflows/commands/update-prd.md:125/1` | 25 |  | in | §4.4:W/c |
| `product-workflows/commands/update-prd.md:224/1` | 219 |  | ie | §4.3:W/c |
| `product-workflows/commands/update-prd.md:224/2` | 219 |  | ie | §2:H/c |
| `product-workflows/commands/update-spec.md:44/1` | 35 | in | in | §6:S §6.2:B |
| `product-workflows/commands/update-spec.md:46/1` | 35 | in | in | §3:S |
| `product-workflows/commands/update-spec.md:68/1` | 66 | la | la | §2.2:B/c |
| `product-workflows/commands/update-spec.md:82/1` | 78 | la | la | §3.2:R |
| `product-workflows/commands/update-spec.md:155/1` | 151 | ie | ie | §4.3:H/q |
| `product-workflows/commands/update-spec.md:159/1` | 151 | ie | ie | §2:H/c |
| `product-workflows/commands/update-spec.md:159/2` | 151 | ie | ie | §4.1:H/c |
| `security-workflows/commands/scan.md:99/1` | 73 |  | in | §6:S |
| `security-workflows/commands/scan.md:569/1` | 480 |  | la | §4.4:W |
| `workflows-core/commands/frames.md:148/1` | 37 |  | in | §6:S |
| `workflows-core/commands/frames.md:374/1` | 345 |  | ie | §4.3:H/q |
| `workflows-core/commands/frames.md:375/1` | 345 |  | ie | §4.3:H/c |
| `workflows-core/commands/frames.md:375/2` | 345 |  | ie | §2:H/c §2.9:H/c |
| `workflows-core/commands/frames.md:472/1` | 427 |  | la | §2:H/c §4.3:H/c |
| `workflows-core/commands/frames.md:509/1` | 479 |  | la | §4.1:H/c §4.3:H/c |
| `workflows-core/commands/frames.md:516/1` | 479 |  | la | §4.1:H/c |
| `workflows-core/references/ard-resolution.md:109/1` | 77 | in |  | §3:S |
<!-- t13-list:end -->
