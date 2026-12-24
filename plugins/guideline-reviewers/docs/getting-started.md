# Getting started

> **Do this first, once per machine: give Claude Code room to list your skills.** Claude picks a skill by its description. With many plugins installed, Claude Code cuts descriptions or leaves them out to save room, and Claude then misses the skill that fits. Put this top-level key in `~/.claude/settings.json`, then start a new session:
>
> ```json
> "skillListingBudgetFraction": 0.1
> ```
>
> **In a container, set a variable instead.** Where the environment variable `SLASH_COMMAND_TOOL_CHAR_BUDGET` is set, as [ai-containers](https://github.com/ihudak/ai-containers) always sets it, the key above does nothing. Put `export SLASH_COMMAND_TOOL_CHAR_BUDGET=80000` in your shell profile on the host, then start the container again from a new terminal.
>
> [Why, and how to check that it is enough](https://github.com/ihudak/shipwright#4-raise-claude-codes-skill-listing-budget).

Add the marketplace, then install this plugin:

```bash
claude plugin marketplace add ihudak/shipwright
claude plugin install guideline-reviewers@shipwright
```

To pick up later changes:

```bash
claude plugin marketplace update shipwright
claude plugin update guideline-reviewers@shipwright
```

**Both steps are needed, and the second is the one that changes what runs.** `marketplace update` refreshes the catalogue — what the marketplace advertises — while an already-installed plugin stays at the version you installed. `claude plugin update` upgrades it, and **requires restarting Claude Code to apply.** The interactive `/plugins` interface does the same with a picker. The first line alone is not enough, and the symptom is quiet — `claude plugins list` keeps reporting the old version while the catalogue advertises the new one.

This plugin is standalone — it depends on no other plugin, consumes no workflow artifact, and produces none. It ships two commands, [`/api-guideline-reviewer`](commands/api-guideline-reviewer.md) and [`/guideline-reviewer`](commands/guideline-reviewer.md); neither needs any configuration before its first run, though `/api-guideline-reviewer`'s bundled Spectral ruleset pins five organization-wide values as placeholders you will want to replace before reviewing a real specification ([Before your first real run](commands/api-guideline-reviewer.md#before-your-first-real-run)). It runs in Claude Code only — no other agent runs it — and `/guideline-reviewer`'s automated checks need `python3` 3.11 on your `PATH`; the repo-root [Prerequisites](https://github.com/ihudak/shipwright#prerequisites) list what the rest of the marketplace needs.

## What you can set on your machine

Both variables below are optional. Unset is the normal case for most readers — each degrades silently to the bundled baseline.

### `UI_GUIDELINES_PATH`

Your organization's own UI rules, as a **flat** directory of `.md` files — files at its top level, matched to the baseline by name. The bundled guidelines are a vendor-neutral baseline distilled from public standards (Apple HIG, Material Design 3, Fluent 2, WCAG 2.2, the ARIA APG); rules specific to your design system have no public equivalent and should not ship in a public plugin, so `/guideline-reviewer` layers this directory over the baseline instead. Unset is the normal case and degrades silently to the baseline alone.

### `API_GUIDELINES_PATH`

The same idea for `/api-guideline-reviewer` — your own scope grammar, header spellings, or error-envelope contract, layered over the bundled public-source baseline. Flat here too, even though the subtree it overlays is nested: put the files at the top level. This governs the *prose* rules; the executable half is separate, where your repo's own Spectral ruleset, such as a `.spectral.yaml`, takes precedence over the bundled Spectral ruleset. Unset degrades silently.

See [Environment](reference/environment.md) for the exact resolution order, the layout each variable expects, and what an unreadable path — or a readable one holding no `.md` file — does.

## Run it

```
/guideline-reviewers:api-guideline-reviewer specs/openapi.yaml
/guideline-reviewers:guideline-reviewer app/src/pages/SettingsPage.tsx
```

Type them: both are typed-only (`disable-model-invocation: true`), which keeps them out of the list of skills the model picks from, so asking in prose does not start them. Both commands are standalone reviewers — neither reads nor writes `$SPECS_PATH`, opens a branch, or expects a prior workflow artifact; each prints its subagent's verdict directly. See the [documentation index](README.md) for everything else, including [Workflow overview](workflow.md).
