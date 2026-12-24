# Changelog

## 0.1.7 — 2026-12-24

### Security

- **SECURITY: the skill passes every text in single quotes.** Backticks or `$(…)` in a comment could run as a command, and a `$word` was lost (Q1-31).
- **SECURITY: a longer comment is written to its file with the Write tool.** A line of the comment could end the shell text that wrote it, and the lines after it ran (final review).

### Fixed

- **Sign in to Confluence on its own when you use a token.** A Jira login does not sign you in there. The skill and the README give the command for each product (Q1-30).
- The skill no longer offers `--editor`, which an agent cannot use (Q1-32).

## 0.1.6 — 2026-12-12

### Fixed

- **The comment example by JQL failed: `jira workitem comment create` takes no `--yes`.** acli
  1.3.42, the latest release on this date, rejects it as an unknown flag, so the example stopped
  with an error before posting anything. 0.1.3 had added the flag on the belief that every multi-item
  command confirms before running; this one has no confirmation flag at all. The example now runs
  the `--count` check first and posts without `--yes`, after the user's approval. Safety, Selectors
  and Tips now say that most multi-item commands confirm, and that `comment create` does not: treat
  a `--jql` or `--filter` comment as posting to every match the moment it runs, so the approval in
  the conversation is its only gate. The skill is now checked against the latest `acli` every
  week, and that check reports this flag on 0.1.5.

## 0.1.5 — 2026-12-06

### Changed — the repository is now `ihudak/shipwright`

The repository moved from `ihudak/ai-workflows` to `ihudak/shipwright`. The marketplace's name, `shipwright`, is unchanged, and so is every install key (`<plugin>@shipwright`). GitHub redirects the old repository URL, so a marketplace added from `ihudak/ai-workflows` keeps working, and nothing needs reinstalling. A new install adds it as `claude plugin marketplace add ihudak/shipwright`. This release changes the manifest's `homepage` and `repository` and its README's install line; nothing a run does or prints changes.

## 0.1.4 — 2026-10-26

### Fixed

- **The README says how to use and authenticate the skill.** A *Use* section says there is no slash command — ask in prose and the skill loads — with example requests and what it asks approval for, and an *Authenticate* section gives the headless form, an API token on standard input, which the README had only described as a change from upstream. The update commands are there too (DQW-B15, DQS-B12).

## 0.1.3 — 2026-10-04

### Fixed

- **Safety said never to add `--yes`, while seven examples and two tips added it.** The rule is now
  stated as what it always meant: an agent's shell cannot answer `acli`'s confirmation prompt, so the
  user approves the exact set in the conversation first, and `--yes` carries that approval. Every
  `--yes` example is marked as running after approval, and the Selectors and Tips sections say the
  same instead of "add `--yes` to skip".
- **Safety listed some writes and left others out** — `create` and `create-bulk`, `comment update`
  and `--edit-last`, `filter update`, `sprint update --state closed`, `link delete`, Confluence blog
  creates. It now defines a write as every command that is not a read, names the reads, and groups
  the writes that matter most by consequence.
- **Multi-item examples that would stall.** Six `--jql` and multi-key examples, which `acli` confirms
  before running, carried no `--yes`, so an agent copying them would hang on a prompt its shell
  cannot answer; each now carries `--yes` marked as running after approval. The plugin description
  said the policy "forbids the agent from adding --yes"; it now says `--yes` carries the user's
  approval.

## 0.1.2 — 2026-09-24

### Changed — the marketplace is now `shipwright`, and the repository `ihudak/ai-workflows`

The marketplace was `ihudak-plugins`, at `ihudak/ihudak-claude-plugins`. GitHub redirects the old repository URL, but the marketplace name is part of every install key (`<plugin>@ihudak-plugins`), so moving to the new name means registering the marketplace again. Removing a marketplace uninstalls the plugins installed from it, so reinstall each one you had:

```bash
claude plugin marketplace remove ihudak-plugins
claude plugin marketplace add ihudak/ai-workflows
claude plugin install <plugin>@shipwright
```

Run the last line once per plugin you use, then restart Claude Code. Environment variables and your specs, docs and code repositories are not touched. This plugin's `homepage` and `repository` now point at the new repository.

## 0.1.1

### Fixed

- **Redundant `skills` manifest key.** `.claude-plugin/plugin.json` declared
  `"skills": ["./skills"]`, but per the Claude Code plugin reference the default `skills/`
  directory is *always* scanned and the `skills` field only *adds* to that scan — so the entry
  registered the same directory twice and diverged from the sibling plugins in this marketplace,
  which omit the key. Removed; `skills/acli/SKILL.md` is still discovered by the default scan.

## 0.1.0

- Initial release. Skill body derived from `ziegenberg/pi-skill-acli` (MIT © Daniel Ziegenberg),
  vendored as a first-party plugin. Adds headless-container authentication guidance and a
  destructive-operation Safety policy on top of upstream.
