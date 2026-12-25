---
paths:
  - "scripts/**"
  - ".github/**"
---

# Gates — `check-docs.sh`'s checks 17 to 21

Loaded with `.claude/rules/gates.md`, whose `paths:` it shares and which it continues: `scripts/check-docs.sh`'s checks 17 to 21, split out to keep that file under 20,000 characters.

## `scripts/check-docs.sh`

### Check 17

**Check 17 gates agent dispatch authority (PS15)**. What the check gates is the **structural precondition**, not the behaviour: every agent granted the subagent tool, by its name `Agent` or its older one, `Task`, must also carry the rule, matched on the exact anchor sentence ("NEVER dispatch any subagent other than `<name>`. That one dispatch is your entire `Task` authority.") not on the bare word "dispatch", which ordinary prose would satisfy. It fires the moment another agent gains the tool without the rule, which is the realistic way this decays; it cannot catch a dispatch outside the sanctioned set from an agent that already states the rule, because that is behaviour, not structure, and no static check reaches behaviour. ([why](../../docs/maintainers/rationale.md#check-17))

**The reverse direction is asserted too**, the same call checks 8 and 11 already made for their own declared-vs-observed pairs: an agent carrying the rule but not the tool declares a dispatch authority the harness would refuse, which is stale and misleading. **Its vacuity guard is check 11's shape**: no agent under `PLUGIN_RELS` granted the tool, or no `agents/` directory at all means the scan stopped matching, not a tree with nothing left to dispatch, so it fails. **What it cannot see:** an agent with no tool list at all, which inherits every tool.

### Check 18

**Check 18 gates the one claim a changelog makes about itself**, enforcing `CLAUDE.md` § Hard constraints' dating rule for `— Unreleased` sections, and it is the only check in `check-docs.sh` that is off by default: `ASSERT_PUBLISHED=1` — which `.github/workflows/validate-catalog.yml` sets on a push to the default branch and nowhere else — is what arms it. **Off a publishing ref the same section is correct authoring state**, which is why the gate is conditional rather than universal and why its selftest carries a red case and a green twin over the *identical* mutation. ([why](../../docs/maintainers/rationale.md#check-18))

**What it deliberately does not match**: the bare Keep-a-Changelog `## [Unreleased]` form, whose one instance is a labelled pre-split historical section — matching it would fire on correct content and nothing else; it is not widened to that form. What it does match is every heading holding a dash (em, en or hyphen) and then the word `Unreleased`, in any case and whatever follows it, the version bracketed or bare — `acli` and `prose-style` write theirs bare. Its scope is every changelog `CHANGELOG_GLOB` matches (`plugins/*/CHANGELOG.md` here) rather than `PLUGIN_RELS`, because every plugin in the catalog publishes from the same ref.

### Check 19

**Check 19 gates the edition's own denylist**, and it is the one check whose subject is edition config rather than body: `EDITION_FORBIDDEN_B64`, in the script's config block, is base64 of one extended regex naming what this edition must never print — in this edition, the organisation the internal edition is written inside and that organisation's internal repositories. It cannot be body, as check 14's list is, because the script body is byte-identical across the three editions and the internal ones legitimately name exactly what this one forbids; so that edition sets the variable **empty**, and an empty value passes without opening a file. Every edition must still *define* it, empty where nothing is forbidden, because `set -u` aborts on a missing name. It is encoded, never in clear text, for check 14's reason ([why](../../docs/maintainers/rationale.md#check-14)), and it reads every text file under the root outside `.git` **except files named `CHANGELOG.md`**, the only exemption, because history keeps what it shipped with. At the work tree's top level it reads `git ls-files -co --exclude-standard` — an untracked page is read, an ignored `.worktrees/` copy is not — and elsewhere walks the directory. ([why](../../docs/maintainers/rationale.md#check-19))

### Check 20

**Check 20 gates the untrusted-content guard**: every agent in `GUARD_PLUGIN_RELS` — the docs-gated plugins, `prose-style` among them — carries `workflows-core`'s `references/untrusted-content.md` block byte for byte, every agent granted the subagent tool its pass-on sentence with its sanctioned child, every dispatching command its relay sentence as its own paragraph, word for word, each also in reverse; a listed plugin that does not exist, or a plugin that ships agents without being listed, fails too. ([why](../../docs/maintainers/rationale.md#check-20))

### Check 21

**Check 21 gates install-time code**: every install command in `ITC_PLUGIN_REL`'s three install references, two agents and two commands — each code span and each command of a chained line on its own, prose included — carries its ecosystem's flag — npm, pnpm, yarn, pip, pipenv, uv and Composer, each named with its flag in check 21's header comment in `scripts/check-docs.sh`, npm's install and its ci with two: `--ignore-scripts` and `--allow-git=none` — and never `:all:` for no-binary; none at all fails as vacuous.

### Checks 22 to 29

In `gates-check-docs-late.md`.
