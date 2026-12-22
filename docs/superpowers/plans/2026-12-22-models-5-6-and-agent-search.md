# Opus 5.6, Sonnet 5.6 and Agent Search Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Route to and price Claude Opus 5.6 and Sonnet 5.6, and let every Bash-holding agent that searches a working tree search it.

**Architecture:** Two price-table keys, tested by the engine's own self-test; one new row at the head of each fallback chain, carried to every site naming the old head; one identical search section in 21 agent files. No `tools:` list and no script logic changes.

**Tech Stack:** Markdown prompts, YAML, Python 3.11 (`session-cost.py --selftest`), the repository's gate scripts.

**Spec:** `docs/superpowers/specs/2026-12-22-models-5-6-and-agent-search-design.md`

## Global Constraints

- Work only in this worktree, on `feat/models-5-6`. Run `git branch --show-current` before every commit. No push.
- `claude-opus-5-6`: input 4.0, output 20.0, cache_read 0.2, cache_write_5m 5.0, cache_write_1h 8.0; `fast:` 8.0, 40.0, 0.4, 10.0, 16.0.
- `claude-sonnet-5-6`: 2.0, 10.0, 0.1, 2.5, 4.0; no `fast:` block.
- No existing rate changes. No existing chain row is removed.
- "Opus 5.5 or later" as the session requirement stays: it is still true.
- A 5.5 id that is history, a price example or test data stays. Changelogs are history.
- Never hard-wrap new prose. Read a file in an area with the Read tool before editing there.

## Review Focus

- An id carrying a suffix, `claude-opus-5-6[1m]` or `claude-opus-5-6-20261221`, must price at the 5.6 key, not Opus 5's (Task 1).
- A Sonnet 5.6 record marked `fast` must be reported unpriced, not priced at standard (Task 1).
- `WORKFLOWS_ENFORCE_MODEL=claude-opus-5-5` left in a user's settings now stops the run, so docs and changelog must say what to set instead (Task 2, Task 4).
- A session on Opus 5.5 runs its Opus agents on 5.5; no page may promise 5.6 agents without saying so (Task 2).
- A path or pattern holding `$(…)`, a backtick or a quote must not execute when an agent searches by shell (Task 3's wording, probed in Task 5).

---

### Task 1: Price both models

**Files:**
- Modify: `plugins/workflows-core/references/cost-prices.yaml`, `plugins/workflows-core/references/cost-emission.md` (§4), `plugins/workflows-core/docs/reference/session-cost.md`, `plugins/dev-workflows/docs/reference/session-cost.md`
- Test: `plugins/workflows-core/scripts/session-cost.py` (its `--selftest`, shipped-table checks)

- [ ] **Step 1: Add the failing checks**, extending the existing loops over `_shipped`:
  - own-key loop: `("claude-opus-5-6", 4.2)`, `("claude-sonnet-5-6", 2.1)`; the key-present check covers `claude-opus-5-6`, `claude-sonnet-5-6` and `claude-sonnet-5-5` by name
  - fast loop: `("claude-opus-5-6", 8.4)`; the no-fast-block loop: `"claude-sonnet-5-6"`
  - base-key loop: `("claude-opus-5-6[1m]", 4.2)`, `("claude-opus-5-6-20261221", 4.2)`, `("claude-sonnet-5-6-20261221", 2.1)`
  - every-rate-class loop (1M input, 2M output, 3M cache read, 4M 5m write, 5M 1h write): Opus 5.6 `104.6` standard and `209.2` fast, Sonnet 5.6 `52.3` standard
- [ ] **Step 2: Run** `python3 plugins/workflows-core/scripts/session-cost.py --selftest` — expected: non-zero exit, failures naming the 5.6 ids only.
- [ ] **Step 3: Add both keys** at the head of the Opus and Sonnet blocks of `cost-prices.yaml`, and correct its comments: header date line (all rates re-checked 2026-12-22), where fast mode exists, the §2.1 chain list, the cache-read exceptions, the "MUST stay keyed" notes, and that Opus 4.8's fast rates are kept for older transcripts because the page no longer lists them.
- [ ] **Step 4: Run the self-test again** — expected: exit 0.
- [ ] **Step 5: Correct the prose** in the other three files wherever it lists fast-mode models or the 0.05x cache-read models.
- [ ] **Step 6: Commit** `feat(cost): price Claude Opus 5.6 and Sonnet 5.6`.

### Task 2: Route to both models

**Files:** every hit of `git grep -lE 'claude-(opus|sonnet)-5-5|(Opus|Sonnet) 5\.5|opus5\.5' -- plugins .claude/rules README.md ':!*CHANGELOG.md'` not touched by Task 1, less the exceptions in Global Constraints.

- [ ] **Step 1: Chains.** `classification.md` §2 and §2.1 gain the new first rows; `claude-sonnet-5-5` in §2.1 becomes `(fallback)` and the rows after it `(further fallback)`; the last row of §2 reads `note "no Opus or Sonnet 5.6/5.5/5/4.6 available"`. The §4 example and §5 dispatch example name 5.6.
- [ ] **Step 2: The version an agent runs.** Add to §2, after the family-only paragraph: in Claude Code a family name runs the version its alias points to, except that an agent of the session's own family runs the session's version, so a session on an older Opus keeps its Opus agents on it, and the record's id is then the intent and not the version that ran. Say the same in plain words on the dev-, product- and docs-workflows `docs/reference/model-routing.md` pages, which also print the new chains.
- [ ] **Step 3: Enforced model.** `run-flags.md` §2 and §6 and `workflows-core/docs/reference/environment.md` use 5.6 as the newest version; `opus5.5` becomes an older version there. The pages say a setting left at 5.5 stops the run and to use `opus` instead.
- [ ] **Step 4: Callers.** In commands and agents, `claude-sonnet-5-5, fallback claude-sonnet-5/4-6/4-5` becomes `claude-sonnet-5-6, fallback claude-sonnet-5-5/5/4-6/4-5`, the spaced form likewise, `claude-opus-5-5` as chain head becomes `claude-opus-5-6`, and "fell back to Sonnet 5.5" becomes 5.6.
- [ ] **Step 5: The rest.** `dev-workflows/references/handoff/code-writer.md`, `grounding-format.md`, `cost-emission.md` §12's example, and the chain in `.claude/rules/workflows-core-model-routing.md`.
- [ ] **Step 6: Verify.** Re-run the grep. Expected: every remaining hit is a fallback row, a price statement, "5.5 or later", an example of an older version, or test data. Read each one.
- [ ] **Step 7: Commit** `feat(model-routing): Opus 5.6 and Sonnet 5.6 head the fallback chains`.

### Task 3: Search in agents that hold Bash

**Files:** 21 agents —
- `dev-workflows`: `code-writer`, `design-reviewer`, `interface-designer`, `risk-planner`, `test-baseliner`, `upgrade-executor`, `vuln-fixer`
- `docs-workflows`: `doc-writer`, `docs-scaffold-reviewer`, `docs-style-checker`
- `product-workflows`: `ard-reviewer`, `code-grounder`, `grounding-verifier`
- `workflows-core`: `architecture-grounder`, `code-scanner`, `docs-grounder`, `promotion-scout`, `session-analyst`
- `guideline-reviewers`: `api-guideline-reviewer`, `guideline-reviewer`
- `prose-style`: `prose-style-checker`

- [ ] **Step 1: Insert this section**, byte-identical, directly before `## Untrusted content` in each:

```markdown
## Searching without Glob or Grep

Claude Code gives no `Glob` or `Grep` tool to an agent that holds `Bash`, except on native Windows. Where you have neither, search with `find` and `grep` through Bash instead: `grep -rnE --exclude-dir=.git -e '<pattern>' -- '<absolute path>'` for contents, `find '<absolute path>' -name '<glob>'` for names. Every instruction here to use `Glob` or `Grep` then means such a call, and every limit on where those may look binds it: the path it names is the `path` they would have been given. Put the path and the pattern in single quotes, writing a `'` inside either as `'\''`, so that nothing in them runs. This is search and nothing else: never `-exec`, `-execdir`, `-ok`, `-okdir`, `-delete`, `-fprint`, `-fprintf`, `-fls`, or a redirect to a file.
```

- [ ] **Step 2: Admit it where the text limits Bash.** Amend the "only use of Bash" sentences of `design-reviewer` and `ard-reviewer`, `doc-writer`'s "granted solely", and the "Bash is for listing and …" sentences of `architecture-grounder` and `promotion-scout`, each naming the new section. Read the other sixteen for a sentence that forbids it.
- [ ] **Step 3: Verify.** `grep -l '^## Searching without Glob or Grep' plugins/*/agents/*.md | wc -l` prints 21, the section hashes to one value across them, and the four ref-only agents do not hold it.
- [ ] **Step 4: Commit** `fix(agents): agents that hold Bash can search a working tree`.

### Task 4: Release

**Files:** `plugin.json` and `CHANGELOG.md` of the seven plugins, `.claude-plugin/marketplace.json`, `.claude/rules/plugin-updates-coupling.md`.

- [ ] **Step 1: Bump** `workflows-core` 1.117.0, `dev-workflows` 4.73.7, `docs-workflows` 1.56.3, `product-workflows` 3.99.15, `security-workflows` 0.13.21, `prose-style` 0.8.7, `guideline-reviewers` 1.2.14, in `plugin.json` and the catalog alike.
- [ ] **Step 2: Write each changelog section**, dated 2026-12-22. `workflows-core`'s says how 5.6 sessions were mispriced and that an enforced 5.5 version now stops the run.
- [ ] **Step 3: Add the coupling bullet**: what each side does beside an older other side.
- [ ] **Step 4: Commit** `release: Opus 5.6 and Sonnet 5.6, and search for agents that hold Bash`.

### Task 5: Verify

- [ ] **Step 1: Gates.** Run the `run:` steps of `.github/workflows/validate-catalog.yml` as one `&&` chain, less `check-docs.sh --selftest` where `CLAUDE.md`'s three `git` tests allow it, and read the chain's own exit code. Expected: 0. A step this machine cannot run is reported, never counted as passed.
- [ ] **Step 2: Live probe.** With `claude -p --plugin-dir`, dispatch the edited `design-reviewer` and `ard-reviewer` on a scratch tree holding a file named `a$(touch PWNED).txt`, and ask each to find a known string. Expected: each finds it through Bash and no `PWNED` file exists.
- [ ] **Step 3: One fresh reviewer** over the whole branch diff against the spec; fix what it proves.

## After the final review

The final review changed Task 3: `session-analyst` lost the section, whose `grep -rn` contradicts `session-diagnosis.md` §1, so 20 agents hold it; and the section gained the `-path` form for a glob holding a `/`, the `-l` and `-c` modes, and `-fprint0`. Task 3's text above is what was first built. The live probe ran on an ordinary folder holding a file with a hostile name, because Claude Code refuses a command naming a hostile folder.
