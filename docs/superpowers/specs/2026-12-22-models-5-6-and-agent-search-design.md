# Opus 5.6 and Sonnet 5.6, and search for agents that hold Bash — design

Date: 2026-12-22. Status: approved by the maintainer on 2026-12-22.

## Intent

The maintainer asked for three things: route to Opus 5.6 and Sonnet 5.6 ahead of the 5.5s, price both in the cost reports and name them wherever else the current models are named, and check every subagent's tools. A follow-up added: fix the cost figures of any model whose pricing changed. The purpose, as read by the author: runs use the newest models, cost figures are right, and no agent is quietly handicapped.

## Facts this rests on

- **Models** (platform.claude.com, read 2026-12-22). `claude-opus-5-6`: $4 input, $20 output, $0.20 cache read, $5 and $8 cache writes (5m, 1h); fast mode $8 / $40. `claude-sonnet-5-6`: $2, $10, $0.10, $2.50 and $4; no fast mode. No new Haiku: Haiku 5.5 is current.
- **Both ids are mispriced today.** `cost-prices.yaml` has no key for either, so the prefix fallback prices Opus 5.6 as Opus 5 ($5 / $25, cache read $0.50) and Sonnet 5.6 as Sonnet 5 (cache read $0.20), with no warning.
- **No other price is wrong.** All 18 models in the table were compared with the pricing page on 2026-12-22: input, output, cache read and both cache writes match for each, as do Haiku 5.5's long-prompt rates and the US-only multiplier. Fast-mode rates match for every model the page lists. The page no longer lists fast mode for Opus 4.8; the table's $10 / $50 stays, because a transcript from when it was offered still prices from it.
- **Claude Code picks the version.** Its Agent tool takes a family name only. `opus` and `sonnet` mean 5.6 from Claude Code 2.1.354, except that an agent of the session's own family runs on the session's version: a session on Opus 5.5 keeps its Opus agents on 5.5.
- **An agent that lists `Bash` gets no `Glob` or `Grep`** on macOS, Linux and WSL. The Claude Code tools reference says so, and a live probe on 2.1.355 confirmed it: `Read, Glob, Grep, Bash` arrived as `Read, Bash`, and `Read, Glob, Grep` arrived whole. 25 of the 62 agents list both. `design-reviewer`, `ard-reviewer` and `doc-writer` also limit Bash to other uses, so their text leaves them no way to search a working tree.
- **The other names checked are good.** In the same probe `Task` arrived as `Agent`, and `Skill`, `WebFetch` and `WebSearch` arrived as listed.

## Design

### 1. Router

Add `claude-opus-5-6` as row 1 of `classification.md` §2 and `claude-sonnet-5-6` ahead of `claude-sonnet-5-5` in §2 and §2.1. Every existing row stays, one place lower. Follow the checklist in `cost-emission.md` §12, whose step 3 finds every site naming the old head: the commands, agents, handoff example, docs pages and rules file. A site citing 5.5 as history, as a price example or as test data keeps it.

Say in §2 and on the three model-routing docs pages that an agent of the session's own family runs on the session's version, so getting Opus 5.6 agents means starting the session on Opus 5.6.

### 2. Cost reports

Add both keys to `cost-prices.yaml` with the rates above, Opus 5.6 with a `fast:` block, and update its comments, with the date of the full re-check, and the pages that list rates. The comments say Opus 4.8's fast mode is kept for older transcripts. No existing rate changes. Extend `session-cost.py --selftest`, test first: each id prices at its own key, a dated id does too, and Opus 5.6 prices in fast mode while Sonnet 5.6 reports `unpriced-speed:fast`.

### 3. Enforced model

`run-flags.md` §2 names 5.6 as the newest Opus and Sonnet. By its existing rule, `--enforce-model=opus5.5` and `WORKFLOWS_ENFORCE_MODEL=claude-opus-5-5` then stop the run in Claude Code and tell the user to name the family. The changelog says so.

### 4. Search in agents that hold Bash

Each of the agents that searches a working tree gets one rule, worded the same everywhere: where it has no `Glob` or `Grep` tool, it searches with `find` and `grep` through Bash. The rule covers search only: absolute quoted paths, the pattern quoted and placed after `--`, and never `-exec`, `-ok`, `-delete` or an option that writes a file. The path limits an agent already puts on `Glob` and `Grep` bind these commands too, `grounding-verifier`'s blindness rule above all. Each "only use of Bash" sentence is amended to admit it.

`conformance-tracer`, `docs-auditor`, `docs-audit-reviewer` and `diff-summarizer` read repositories only at a git ref and must not search the checkout, so they keep their git reads and do not get the rule. `session-analyst` keeps its own reference's rule, which forbids printing a transcript line whole. That leaves 20 agents. (The approved text named the first two; reading `docs-audit-reviewer` and `diff-summarizer` for the plan showed the same rule in each, and the final review found `session-analyst`'s.) The `tools:` lists do not change.

### 5. Release

Bump the seven plugins touched (all but `acli`), each with a dated changelog section.

## Approaches considered

- **Search: allow it through the shell (chosen).** Keeps every ability. The cost is that a read-only agent is held to search by its instructions, not by its tool list.
- **Search: drop `Bash` where possible.** Brings the two tools back and is stricter, but every agent that reads git or runs a command needs Bash, so most would need the first approach anyway.
- **Router: follow the existing checklist (chosen).** Updates each named site in place.
- **Router: stop naming model ids in the commands.** Would make the next model a much smaller edit, but it rewrites the routing text of most commands for no change in behaviour today.

The maintainer left the search choice to the author, with approach 1 as the default. The router choice is the author's.

## Not in scope

- Rewriting cost entries already saved. A search of `~/dev` found none that names a 5.6 model.
- Removing Sonnet 4.5 from the chain. Anthropic retired it on 2026-11-30, but Amazon Bedrock still serves it.
- Renaming `Task` to `Agent`. The old name works, and check 17 of `check-docs.sh` reads it.
- A gate that stops a new agent from listing `Bash` with `Glob` or `Grep` and no search rule.

## Done when

- `session-cost.py --selftest` passes with the new checks, and both ids price at the rates above.
- No site outside history, examples and test data names a 5.5 model as its family's newest.
- A live run of `design-reviewer` and `ard-reviewer` searches a working tree through Bash.
- Every step of `.github/workflows/validate-catalog.yml` that applies to the change passes.

## Left to the builder

The rule's exact wording, where it sits in each agent, and the order of the work.
