---
paths:
  - "plugins/*/.claude-plugin/plugin.json"
  - ".claude-plugin/marketplace.json"
  - "plugins/*/CHANGELOG.md"
---

# Plugin updates — which plugins to update together (continued, 1.109.6)

This file continues `.claude/rules/plugin-updates-coupling.md`, whose `paths:` it shares and whose rules bind it: the bullet for `workflows-core` 1.109.6 — with `dev-workflows` 4.72.10 — moved here on 2026-12-08, when that file took the bullet for `workflows-core` 1.109.14 — with `docs-workflows` 1.51.0: with it kept there that file would have been 20,619 characters, above its 20,000-character warning, measured as `scripts/validate-catalog.py` measures a rules file, Python's `len` of its text; `.claude/rules/plugin-updates-coupling-history-9.md`, which holds the bullets before it, stood at 19,138 and would have passed its own warning with it. New bullets go to `plugin-updates-coupling.md`.

## Releases to update together

- **Update `workflows-core` 1.109.6 with `dev-workflows` 4.72.10**: 4.72.10's `/design` and `/conformance` cite `threat-model-format` §10 and §6's pair reading and `threat-intake` §3 and §4, which they stated in their own words before. Beside a `workflows-core` older than 1.95.0, `/design` offers no threat review, printing `Threat review: not offered — the installed workflows-core's threat-model-format has no section 10 (the threats that land on a unit) — update workflows-core`; beside 1.95.0 to 1.101.1, an `Accepted — ` faulted for its review date alone is put to the Dev as deferred, where 4.72.9 classed it `accepted`. Beside one older than 1.96.0, `/conformance` traces no threat, printing `Threats: not traced — update workflows-core` (new on 1.95.x), and its Phase 6 `/product-workflows:create-ard` line counts every entry on a Rule a threat rests on as nominating, so it prints more often. Those three fail closed. **Beside 1.96.0 to 1.100.2 one fails open**: that release's `threat-intake` §4 admits an area file only by `^ard-[A-Za-z0-9._-]+\.md$`, so a pair such as `ard-données.md [AD#2]` joins no requirement, and its Rule, no longer a mitigation, is offered *Accept as shipped*, where 4.72.9 joined it — install 1.100.3 or later, as the 1.100.3 and 1.108.0 bullets already require. The reverse is wording: beside 4.72.9, 1.109.6's openings say both commands cite while 4.72.9 keeps copies, and its `next-phase-offer` Dev lane and format §11 route the architect for `open` on a decision only where a record entry nominates, while 4.72.9 routes for any entry not `fix-code` — the command's text deciding. 1.109.6 carries 1.109.5 and 4.72.10 carries 4.72.9. `product-workflows`, `docs-workflows` and `security-workflows` need neither release, nor they it.
