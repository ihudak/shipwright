---
paths:
  - "scripts/**"
  - ".github/**"
---

# Gates — what each check enforces and cannot see

Loaded when a file under `scripts/` or `.github/` is read. Repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

Split out to keep this file under 20,000 characters, into files beside it that share its `paths:` and are bound by its opening rule: `gates-id-grammar.md` (the ID-grammar gate), `gates-validate-catalog.md` (`scripts/validate-catalog.py`), `gates-mermaid.md` (the mermaid gate), `gates-inline-python.md` (the inline-Python gate, `scripts/check-inline-python.py`), `gates-reference-parts.md` (`scripts/reference-parts.py`, its `check-branch-check` included) and `gates-check-docs-late.md` (`check-docs.sh`'s checks 22 to 29). `check-docs.sh`'s checks 17 to 21 are in `.claude/rules/gates-2.md`, which continues this file.

**A gate widening or a scope change is measured before it is taken, and one that would fire only on correct content is refused.** Each refused widening below, and in `.claude/rules/gates-2.md`, records that result; do not re-propose one without new evidence.

## `scripts/check-docs.sh`

`scripts/check-docs.sh` iterates every plugin in its `PLUGIN_RELS` list, so every tree in it is gated identically. It runs on every push via `.github/workflows/validate-catalog.yml`, preceded there by `--selftest`, which copies a fixture tree per case and asserts both the exit code and *which* check fired: a red case runs that check alone, a green one the whole gate — a case for each failure a check can report, plus the fixture-growing cases that assert the gate still **passes**, which is the only way to prove a number word newly taught to check 9 converts correctly rather than merely being rejected. **No case count is stated in `CLAUDE.md` or the rules files, deliberately**: `--selftest` prints one `ok` line per case, so the number is a `grep -c` away and needs no copy. ([why](../../docs/maintainers/rationale.md#docs-tree))

**One body, three editions.** Everything from the script's `FAILURES=0` line down is byte-identical here, in the internal Claude edition and in the Copilot edition; only the config block above it and `scripts/fixtures/docs/fixture.env` — the fixture's own configuration, which every selftest run reads with `--config` — differ. A fix ports by `cp` of the body, and `cmp` of the three bodies is the proof they agree. A check an edition has no use for is switched off in its config block, never cut from the body: 13 by `VENDOR_NEUTRAL=0`, 16 by an empty `LOADER_SKILL`, 19 by an empty `EDITION_FORBIDDEN_B64`, 22 by an empty `VENDORED_COPIES` (empty here), 23 by an empty `PATH_UNSET_RULE`, 24 by an empty `KEYED_HOOKS` — and each says so when it runs. **Every config name is a plain assignment**, never `${NAME:-default}`, so nothing a shell exports changes what a real run checks; only `ASSERT_PUBLISHED` is read from the environment, and a selftest case sources each edition's block with every name exported as a sentinel to hold that. The body names no organisation, because check 19 reads it here. ([why](../../docs/maintainers/rationale.md#check-docs-one-body))

### Check 1

Links resolve — under each gated plugin, and in the instruction tiers `INSTRUCTION_TIERS` names: `CLAUDE.md`, `.claude/rules/*.md` and `docs/maintainers/*.md` here. What a link is, for this check and check 3, is said above `page_links` in the script. An inline link is read inside a code span too, so never write a closing bracket followed directly by an opening parenthesis inside backticks in those files.

### Check 2

Anchors resolve, including a why-link's `#<slug>` into `docs/maintainers/rationale.md`.

### Check 3

No page is unreachable from `docs/README.md` or the plugin README, by the links check 1 reads.

### Check 4

The command / agent / reference-file / hook / skill inventories match the shipped tree in both directions.

### Check 5

Every plugin-read environment variable is documented and every documented one is actually read. In a plugin's `scripts/`, only the names `SCRIPT_VARS` in the config block takes count as settings; a script's other capitals are its own.

### Check 6

No table cell exceeds 200 characters.

### Check 7

`getting-started.md`'s install commands match the repo-root README verbatim.

### Check 8

Every command handing `emit-cost` a fixed `phase`/`role` pair has a matching `workflows-core:cost-emission` §7 row, with no §7 row naming a command that emits no fixed pair.

### Check 9

Every prose count matches the tree — six inventories (commands, agents, reference files, hooks, skills, environment variables) plus the size of the cost-emitting set.

### Check 10

No page under `docs/` names the marketplace this plugin ships from or the repository that contains it, with the token set derived from the repo-root README's own install block so a fork re-derives its own. The rule it enforces is in `CLAUDE.md` § Hard constraints. The check covers the marketplace and the containing repository and nothing else — a dev-environment or container-image repository a page might name is outside it, because nothing in the tree marks which third-party slug that is. Check 10 matches its tokens on word boundaries, not as substrings. ([why](../../docs/maintainers/rationale.md#check-10))

### Check 11

Every `choices:` option in the `/brd-*` and `/prd-*` families — the families check 11 derives (`CHECK11_FAMILY=glob`; the single-plugin editions read the scope paragraph's adopting-commands sentence instead) from **every** such glob in `workflows-core:next-phase-offer`'s scope paragraph, not only the first, which binds the `<merge-clause>` rule itself to every offer the plugin prints, not only to those two families — carries the placeholder wherever the offering run writes the artifact the offered command's `require-on-main` gate targets, with the families, the gate targets (`workflows-core:phase-handoff`'s row-F table) and the written paths (each command's own `deliverable_paths`) all derived, and every one of those relations coming up empty failing rather than passing — `writers` per family command, so a reworded handoff sentence turns the build red instead of silently dropping that command's offers out of the check.

**What check 11 excludes:** it gates the *presence* of the placeholder, never which row of the resolution table a run resolves it to (naming a branch on a declined handoff, where nothing was committed, satisfies it); it sees `choices:` options only — every array in a family command (`CHECK11_OFFER_SCOPE=file`; the internal editions read the next-step section) — never a prose `### Next step` offer (`CHECK11_PROSE=0` here, on that reference's measurement; the internal editions set 1 and read prose offers too); a caller and an offer are matched as whole names, never as substrings; and its writer relation is what a command *declares*, so an undeclared path is invisible. `workflows-core:next-phase-offer` states these three where someone reworking the offer convention will meet them.

**Check 11 is not widened past the `/brd-*` and `/prd-*` families to cover the rest of `product-workflows`, and that is evidence, not inertia** — `workflows-core:next-phase-offer` records it, so it is not re-proposed without new evidence. **The widening census itself lives in exactly one place, `workflows-core:next-phase-offer`'s own scope-paragraph section, and is not restated in `CLAUDE.md` or the rules files**: re-measure in one place, cite it everywhere else. ([why](../../docs/maintainers/rationale.md#check-11))

### Check 12

**Check 12 gates the arity rule in `CLAUDE.md` § Hard constraints**, in two halves under two switches, both on here: the 2–4 cap (`HAS_CHOICE_CAP`, off in the Copilot edition, whose prompt tool takes any number) and no authored "Other" (`HAS_AUTO_OTHER`). **A third part, under no switch, gates `workflows-core:escalation-rules` §0's *A selection carries no text***, because every edition's prompt tool returns the chosen label and nothing else: a literal option opening by asking for text (`ASKS`) fails without `(you'll be prompted`, and one promising text (`PROMISES`) fails even with it. It reads each label lowercased, a typographic apostrophe as a straight one and every whitespace run as one space, against both lists' regex families, measured on the labels the rule's introduction relabelled. A bare `I'll` is no phrase: *Just write the files — I'll handle git* promises an action, not text, and passes. Without `python3` none of the three runs, and it says so. Its parser is **bracket-matched and quote-aware, not a non-greedy regex**, and that is the whole point: `choices:\s*\[(.*?)\]` stops at a `]` inside an option string and silently skips that array. ([why](../../docs/maintainers/rationale.md#check-12))

**What check 12 cannot see, stated because green is not safe here:** an array built at runtime from a directory listing has no literal options to count or read. The Epic picker `/specify`, `/design` and `/implement` share is exactly that, and it overflows at four Epics where the run appends its own option and at five where it does not — `/specify` on a run's first picker, `/design` never, `/implement` only where the PRD folder holds its spec and design; its cap lives in `workflows-core:epic-picker` *The cap* and is held by review alone. **The promised-text part reads a label, never the prose after its array**: an option that needs text without asking for or promising it in words a family matches — *Revise plan*, *Choose a different value*, *Confirm with an edited reason* — is review's to catch, as is a run that never asks for the text a marked option names.

### No stop-routing check

**Stop routing has no check, deliberately.** The obvious next one — for every `BRD_*` stop naming exactly one command, assert that command's Phase 0 does not itself refuse the described state — was designed and rejected on evidence, and should not be re-proposed without new evidence. Nothing in a stop's text says what state the named command refuses; every proxy tried was either wrong on the live tree or inert on the history it was built for. The two checks that did ship gate the halves that are written down: an artifact's writer, and a gate's target. ([why](../../docs/maintainers/rationale.md#stop-routing-no-check))

### Check 13

**Check 13 gates vendor neutrality**, the rule in `CLAUDE.md` § Hard constraints. It runs where `VENDOR_NEUTRAL=1` — this edition; the internal ones name their tracker on purpose — and scans every text file under any plugin in `PLUGIN_RELS` (the script's config block lists them) plus the `INSTRUCTION_TIERS` files, `CLAUDE.md`, `.claude/rules/*.md` and `docs/maintainers/*.md`, which are scanned once a run (binaries never reach it). The sanctioned markers are audited by kind in the check's own comment and re-derived with `grep -rn --exclude=CHANGELOG.md 'vendor-token-ok:' plugins CLAUDE.md .claude/rules docs/maintainers`, never adjusted as a number. **Widen the scope, not the count, when the corpus moves.** It excludes the changelog by *filename*, never by a filter on line content.

**The token set is tracker names only, and is not widened to the git-forge names**; do not re-propose the widening without new evidence. **The scope stops at `PLUGIN_RELS` and the repo-root instruction tiers**: `acli`, outside it, is a plugin whose *subject* is a tracker CLI, which the repo-root README documents, check 10's reason for leaving that file alone; adding `acli` to `PLUGIN_RELS` needs a decision on its tracker names first. **Its scope is every text file, not just markdown.** Two **paired** selftest cases per surface, red and green in one file: an implementation that widened the file set but dropped the marker logic outside markdown passes every red case and fails every green one. ([why](../../docs/maintainers/rationale.md#check-13))

**What check 13 cannot see:** it matches names, so a tracker-shaped *concept* under a neutral name — a `team:` field on an Epic, an import ladder — is invisible to it; that half is review's. Its fence rule is proven by a **pair** of selftest cases, marked and unmarked: an implementation that simply skipped fenced code would pass the marked one for the wrong reason, and templates and handoff blocks are exactly where a tracker-shaped field would hide.

### Check 14

**Check 14 is a different constraint from check 13**: it enforces the organisation-identity half of the identity quarantine (`CLAUDE.md` § Hard constraints) over the **whole repository**, with no marker, its token list stored base64-encoded, never in clear text. What git ignores is left out, and an untracked page is read, as in check 19: both take their files from `repo_grep`. Why it is not check 13, its scope and the encoding are in `scripts/check-docs.sh`'s check-14 header. ([why](../../docs/maintainers/rationale.md#check-14))

### Check 15

**Check 15 gates index membership** — every command must appear in `docs/README.md`, in the plugin README, and inside `docs/workflow.md`'s **mermaid diagram**, asserted separately from the page. Why, the forms a command is listed in (`CMD_FORM`) and the diagram exemption are in `scripts/check-docs.sh`'s check-15 header, and how checks 11 and 15 name a command in their messages in `CMD_FORM`'s comment in its config block. ([why](../../docs/maintainers/rationale.md#check-15))

### Check 16

**Check 16 gates the loader contract.** Five relations, all derived: every real `args:` string resolves to a file in the corpus (on its **first whitespace token**, because a second token is an entry point *within* the reference, or on a split reference a part — how many of the tree's real invocations carry one is in the census the check prints as it runs, and in no text); every markdown file in the corpus is reached by at least one citation, counting **three forms** — a loader `args:` string, a `${CLAUDE_PLUGIN_ROOT}/references/<name>` path inside core, and a bare backticked `` `references/<name>` `` inside core, each of which is load-bearing for a different file; every consuming file that cites a core reference carries the loader preamble; no loader call sits inside a fenced block, which a run prints rather than executes; and no file outside core cites a core reference by path in either of the two forms that resolve to the reading plugin — the defect the loader exists to prevent, gated only over `commands/`, `agents/` and `references/`; it is not widened to the whole plugin. ([why](../../docs/maintainers/rationale.md#check-16))

**The bracketed documentation placeholder is not an argument** — the preamble quotes `args: "<name>"` on scores of files, so a forward direction that resolves every `args:` string it meets reports one defect per file on correct content, and it is the placeholder that relation 3 looks for. **Scope is `commands/`, `agents/` and `references/`, measured rather than chosen**: `scripts/check-docs.sh`'s check-16 header says how.

**What check 16 cannot see:** the bare-basename class — an unqualified `<name>.md` inside core — which is undecidable by pattern, because `design.md`, `idea.md`, `epics.md` and `ready.md` are artifact filenames in the specs tree as well as command basenames; that is `CLAUDE.md`'s own *Resolve an identifier against a known set; never parse one out of free text* rule met in the wild, and it is left to review.

## macOS self-tests (`.github/workflows/macos.yml`)

It runs the self-test of every script a plugin ships, and the self-tests beside it that its `SHELL` and `PYTHON` name, the status line's two, `dev-workflows`' `preload-context` hook's and the one of what `watchbill_project.py` writes, on macOS, side by side in one job, on a pull request that touches a plugin's `scripts/`, `hooks/` or a `.py` file under its `references/`, `scripts/selftests/` or the workflow itself, and on `main` every night, whatever changed; `gh workflow run macos.yml` starts it by hand. `scripts/selftests/run-shipped.py` finds the scripts, so a new one needs no edit there; its docstring says what it finds and how it fails, and its own `--selftest`, on tests made for it, runs first there and in `validate-catalog.yml`, which also runs `--check`: a self-test that makes a commit switches git's automatic maintenance off (`maintenance.auto=false`), and its docstring says why and what it does not see. The gates over the repository's text stay on Linux alone, since they read the same on every system. A job cancelled with *The job was not acquired by Runner of type hosted* never ran, for want of a free macOS runner: re-run it.

**The same self-tests run on each Linux system the plugins support** (`.github/workflows/linux.yml`): Ubuntu 24.04 and 26.04 and openSUSE Tumbleweed, each with its own git, bash and Python, every night, by hand with `gh workflow run linux.yml`, and on a pull request that touches the workflow or `scripts/selftests/in-distro.sh`, which it runs in a container and which runs the same way on any machine with docker; the hook isolation test runs there too. A job of its own runs both on Python 3.9, the oldest a person has, on the runner's own system with its newer git: every other job has Python 3.11 or a distribution's, so a fault that takes an old Python shows there alone. `run-shipped.py` leaves out, by name and with its reason, a script whose docstring says that it needs a newer Python than the one it runs on (`Python 3.11 or newer`), and no other: such a sentence takes the script out of that job, so write it only where it is true. `validate-catalog.yml`, `acli-drift.yml` and `scan-format.yml` run on one fixed image, `ubuntu-24.04`, never `ubuntu-latest`: its git is newer than that system's own, so a tool that is too old shows in the nightly run alone. The list is the architecture repository's STD-PLAT-001's too: change both together.

**A self-test case macOS cannot set up is skipped by what the file system does, never by the system's name**, and prints a line saying so: it folds case and Unicode forms, and refuses a name that is not UTF-8. Where the name can go into git's index alone, stage it there and keep the check. **What this cannot see:** a command's own shell steps on macOS, and a hook but the two `SHELL` covers `skill-listing.sh` and `answer-recommended.sh`, which the self-tests of `skill-listing.py` and `answer-recommended.py` run: no self-test runs the others.
