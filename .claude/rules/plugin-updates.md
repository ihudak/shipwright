---
paths:
  - "**"
---

# Plugin updates

Loaded when any file is read (`paths: "**"`), as near to always-on as a rules file comes: it was always-on in `CLAUDE.md`. Moved out of `CLAUDE.md` to keep it under its 36,000-character warning; evidence is in `docs/maintainers/rationale.md`.

## Updating installed plugins after editing

After pushing an edit, update every family plugin installed on each machine so Claude Code picks up the new content:

```bash
claude plugin update dev-workflows@shipwright
claude plugin update product-workflows@shipwright
claude plugin update docs-workflows@shipwright
claude plugin update workflows-core@shipwright
claude plugin update security-workflows@shipwright
claude plugin update prose-style@shipwright          # where installed
claude plugin update guideline-reviewers@shipwright  # where installed
claude plugin update acli@shipwright                 # where installed
```

- **`claude plugin update` requires a restart to apply** — the CLI says so itself.
- **There is no `claude plugin reinstall`.** The verb is `update`. Verify a command against `claude plugin --help` before writing it into `CLAUDE.md` or `.claude/rules/` — agents run what those files say, and a command that does not exist fails in a way that looks like a broken plugin. ([why](../../docs/maintainers/rationale.md#plugin-update-cli))
- **An update command written for someone to run names every family plugin installed on that machine** — `workflows-core`, `dev-workflows`, `product-workflows`, `docs-workflows` and `security-workflows`, and `prose-style`, `guideline-reviewers` and `acli` where installed — never only the plugins one edit touched. Updating all of them together is always safe. What breaks between recent releases when one side lags is in `.claude/rules/plugin-updates-coupling.md`, which loads when a `plugin.json`, `.claude-plugin/marketplace.json` or plugin `CHANGELOG.md` is read, where a version is bumped and its bullet written. ([why](../../docs/maintainers/rationale.md#update-all))
- **The plugin that holds the file you edited is the one that must be updated — not the one whose workflow you were thinking about**; naming every installed family plugin, as the bullet before this one says, updates the rest with it. An update re-fetches exactly one plugin: the shared references, shared agents and family-meta commands are `workflows-core`'s, the product-definition commands and their agents and references `product-workflows`'s, the documentation commands `docs-workflows`'s, the security scan and its `register.py` `security-workflows`'s. Left out, that plugin keeps the run on the old content, and the change looks like it did not land.
- **`claude plugin marketplace update <marketplace>` does NOT update installed plugins.** It refreshes the *catalogue* — what the marketplace advertises — which is what makes a newly added plugin installable. An already-installed plugin stays at the version it was installed at. Use `claude plugin update` per plugin, or the `/plugins` interface (next bullet). ([why](../../docs/maintainers/rationale.md#plugin-update-cli))
- **The `/plugins` interface inside Claude Code upgrades what is already installed**, and **AutoUpdate** is settable per plugin there, after which nothing above is needed. This is a human step: an agent cannot drive that interface, so it uses the per-plugin `update` command.
- **A renamed plugin blocks marketplace update entirely** — not just its own, but every plugin from that marketplace. The remedy is to remove the marketplace and its plugins and reinstall from scratch (`claude plugin marketplace remove`, then `add`, then install each plugin), and the cost lands on every user, so weigh it before renaming one.
- `claude plugin validate <path>` validates a plugin or marketplace manifest, or the skills, agents and commands in a directory — a local pre-flight cheaper than a failed install. `claude plugin tag [path]` creates a `{name}--v{version}` git tag for a plugin release, **validating that `plugin.json` and any enclosing marketplace entry agree**, as `scripts/validate-catalog.py` also asserts — the last place to catch a disagreement.
