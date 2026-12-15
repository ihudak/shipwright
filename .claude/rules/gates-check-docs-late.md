---
paths:
  - "scripts/**"
  - ".github/**"
---

# Gates — `check-docs.sh`'s checks 22 to 29

Loaded with `.claude/rules/gates.md`, whose `paths:` it shares and whose opening rule binds every gate; the rest of `scripts/check-docs.sh`, its one body across three editions included, is there and in `.claude/rules/gates-2.md`.

### Check 22

**Check 22 holds a vendored copy to its original**: each `<original>:<copy>` pair `VENDORED_COPIES` names must be byte-identical, an absent copy is skipped, and an empty list — this edition's — makes it a no-op. The internal Claude edition lists the two scripts one of its plugins ships as copies of another's.

### Check 23

**Check 23 holds a path question to its rule**: every paragraph of a command under `PLUGIN_RELS` offering *Set <NAME>_PATH (you'll be prompted …)* — a run of non-blank lines, a fenced `choices:` block inside it included — names the rule `PATH_UNSET_RULE` names, *Required path environment variable unset* here, whitespace collapsed; none at all fails as vacuous. The unit is the paragraph, not the file, because `/design`, `/create-ard` and `/specify` cited the rule for `REPOS_PATH` while carrying a typed `SPECS_PATH` locally, which a file-level test passes. ([why](../../docs/maintainers/rationale.md#check-23)) **What it cannot see:** whether a cited paragraph's own prose then contradicts the rule, nor a path asked for in prose with no such option. A numbered list with no blank line between its steps is one paragraph to it, so the rule named in one step passes a sibling step's option — a false pass; and prose separated from its fenced `choices:` block by a blank line fails though it cites the rule — a conservative false fail, fixed by closing the gap.

### Check 24

**Check 24 holds a keyed preload hook to the key grammar, by running it**: each `<hook>:<command>` pair `KEYED_HOOKS` names is piped a JSON payload for the command followed by each of `A-1`, `ACME_X-90`, `ACME-1-2-3` and two whole folder names — each also behind `--skip-costs` and behind `--enforce-model opus`, a run flag's one-token and two-token forms — and must print `KEYED_HOOK_MARKER`, the specs-context line; on a free-text argument, behind either or neither, it must not. Behavioural rather than a regex compare, because a hook may test more loosely than `workflows-core:addressing` §1 (the command validates the address) and never more narrowly — batch B28 found both hooks rejecting `A-1`, `ACME_X-90` and a typed folder name, and D41 every preload hook injecting nothing behind a leading run flag, which the command strips there. An absent hook is skipped with a note, an empty list switches it off, and without `python3`, which the hooks read the prompt with, it does not run. **What it cannot see:** a hook or command `KEYED_HOOKS` does not name — `product-workflows`' `/epics` hook, which tests no key, and the other commands of the two hooks it names, `/vuln`, `/dev-workflows:upgrade` and `/docs-workflows:release-notes`, whose leading-flag skip it never runs, among them — a key shape outside its fixed tokens, and a leading flag other than its two leads, a command's own flag taking a value of its own among them.

### Checks 25 to 29

Check 25 keeps maintainer vocabulary — a `§`, a design-decision id, a `<plugin>:<name>` reference id — off a user's page, save a line carrying `<!-- docs-vocab-ok: <why> -->`; check 26 holds a command page to a link to its plugin's `docs/workflow.md`; check 27 keeps a relative link inside its plugin; check 28 holds a page naming one of its plugin's commands to linking that command's page; check 29 holds a plugin README's Documentation section to listing its pages. What each reads (26 to 29 share one navigation scan), why, its population and vacuity guard, its measurement and what it cannot see are in `scripts/check-docs.sh`'s check-25 to check-29 header comments and the navigation scan's, and are not restated here. Two of those populations were decided, not defaulted, and the headers record each: a measurement keeps commands, agents and references out of check 27, and the user's ruling at B31 keeps reference pages, the plugin README and another plugin's commands out of check 28.

For check 28: where a page links a command's first mention, a code span naming a chain (`` `/idea → /create-prd` ``) is never the one linked.
