# The status line's identity line — design

Status: approved by the maintainer, 2026-12-12; the plan is `docs/superpowers/plans/2026-12-12-statusline-identity-line.md`. Spans two repositories: this one (`workflows-core`'s status line, its refresh hook, their docs, and a new forking guide) and the AI-Container launcher, `ai-containers`, a separate repository with the same maintainer.

## 1. Intent

People run several Claude Code sessions at once, often in two AI-Containers side by side: one running the original Shipwright, and one running a company fork built from it. Today nothing on screen tells those sessions apart. The status line gets a new **first line** that answers at a glance:

- which Shipwright (the original or a named fork) and which version, and whether the installed status line has fallen behind the plugin;
- which machine;
- whether the session runs on the host or in an AI-Container — and for a container, its name, engine version, network mode, CPUs and memory;
- which Claude account: the user's display name and plan.

Sources: the maintainer's request of 2026-12-11, and two backlog items — *the status line should have a version (and date) that tells whether it is up to date*, and *the status line should show the edition (the original or a fork), and if possible the account type and user name*.

## 2. What it looks like

The four existing lines follow, unchanged.

```
⚓ Shipwright 1.110.0 (2026-12-11) │ 🖥 workstation │ 📦 webshop-48213 v0.11.0+2 🔒restricted 4cpu 8g │ 👤 Ada · Ultra
⚓ Shipwright-ACME 1.42.0 (2026-12-01) │ 🖥 workstation │ 📦 webshop-50122 v0.11.0+2 🌐open 4cpu 8g │ 👤 Ada · Enterprise
⚓ Shipwright 1.110.0 (2026-12-11) │ 🖥 workstation (host) │ 👤 Ada · Ultra
⚓ Shipwright 1.105.0 ⚠ 1.110.0 available │ 🖥 workstation (host) │ 👤 Ada · Ultra
```

Line 1: an AI-Container running the original. Line 2: a second container of the same project running a fork. Line 3: a session on the host. Line 4: a host whose installed status line is behind the plugin.

## 3. Decisions

**The maintainer's, 2026-12-11.**

| # | Decision |
|---|---|
| M1 | **Purpose: tell sessions apart at a glance**, above all two AI-Containers side by side, one running the original Shipwright and one a company fork. |
| M2 | **The original's edition label is the bare name, `Shipwright`**, never a suffix such as `-oss`: it is the original. A fork sets its own label (`Shipwright-<company>`), and a forking guide says how. |
| M3 | **The version shown is the `workflows-core` plugin version, with that release's date.** The status line changes only in a release that bumps it. |
| M4 | **Machine name: in a container, a variable the user sets on the host, which the launcher passes in**; where it is unset, the launcher passes the host's hostname. |
| M5 | **Container name: from a launcher variable, defaulting to the container's own name.** Strip a trailing `-ai-container` where a name has one — a default name, `<project>-<pid>`, has none, since that suffix belongs to the default *image* name, so the strip matters only for a `CONTAINER_NAME` the user set — and keep the PID (`<project>-<pid>`), which tells two containers of one project apart. Shorter wherever that loses no value. |
| M6 | **Account type and user name come from the local Claude profile.** |
| M7 | **The approved layout is §2's**: one new line, above the existing four. |
| M8 | **Approach A: the `statusline-refresh` hook writes a sidecar file beside the installed script (§5), and the status line reads it.** Refused: *B*, writing the version and edition into the script as constants; *C*, reading Claude Code's plugin registry when the line is drawn. Why: the installed script is a copy outside the plugin, so when it draws it cannot know which plugin it came from, while the hook runs with `${CLAUDE_PLUGIN_ROOT}` and can. A needs no release-time step and can see a copy that has fallen behind. B needs a bump in every release and a gate to enforce it, and a stale copy cannot know it is stale. C finds no entry for a directory-source install, and knows nothing of editions. |
| M9 | **One sidecar per home (`~/.claude`), not one per session.** Why: only one status line can be installed per home. Installing it from another edition overwrites the previous one, so a home draws one edition's line whatever plugins it has enabled. Two editions can be enabled in one home only on purpose, by enabling each at project or local scope. The forking guide states the consequence (§7), and the behind marker never compares two editions' versions (§4). Refused: one sidecar per session, keyed by the session id Claude Code hands both the hook and the status line. It is correct even in a mixed home, but it costs a folder of per-session files to prune, for a setup nobody reaches by accident (settled after the builder check). |

**The lead's calls**, shown to the maintainer with the approaches or in §2's sketch and not corrected, except where marked *new in this document*.

| # | Call | Why |
|---|---|---|
| L1 | **The edition label lives in its own one-line file, `plugins/workflows-core/edition`**, holding `Shipwright`. The forking guide covers both ways a fork takes upstream changes. A fork that merges or rebases has nothing to do. A fork that ports by copying plugin trees across keeps its own `edition` on every port, as it already keeps its own `plugin.json` and `CHANGELOG.md` (settled after the builder check). | A fork changes one file that upstream never edits after creating it, so a merge never conflicts on it. A port by copy would otherwise reset the label to `Shipwright` without a word, and the fork would pass for the original: the failure M1 exists to prevent. |
| L2 | **The container facts come from launcher variables (§6); CPUs and memory from the container's cgroup limits.** | Nothing inside the container holds its name. Reading the project's `.ai-containers/` folder would tie the line to one mount layout. The cgroup limits are what the container actually got, whatever was asked for. |
| L3 | **Every field drops out when its source is absent**, and the separators drop out with it. | Either repository can land first, and a container launched by something else still draws a sensible line. |
| L4 | **Mode marks: 🔒 `restricted` in green, 🔍 `discovery` in yellow, 🌐 `open` in red.** An unknown value is drawn plain and dim. | The mode is the safety-relevant field; open egress should stand out. |
| L5 | **An engine version in `git describe` form, `vX.Y.Z-N-g<sha>`, is drawn as `vX.Y.Z+N`** (*new in this document*). Any other value is drawn as given, and `unknown` drops out. | The commit hash adds little at a glance; the count says that the copy is ahead of its tag. |
| L6 | **Account: the profile's display name, never the email; the plan from `planDisplayName`, else `organizationType` mapped** (`claude_pro` → `Pro`, `claude_max` → `Max`, `claude_team` → `Team`, `claude_enterprise` → `Enterprise`, any other value as given). The profile outlives a login: `.claude.json` keeps `oauthAccount` after the session moves to another route. So where `ANTHROPIC_API_KEY` or `ANTHROPIC_AUTH_TOKEN` is set, the segment shows `👤 API key` and nothing from the profile. Likewise `CLAUDE_CODE_USE_BEDROCK`, `CLAUDE_CODE_USE_VERTEX` or `CLAUDE_CODE_USE_FOUNDRY` shows `👤 Bedrock`, `👤 Vertex` or `👤 Foundry`. An `apiKeyHelper` setting and a gateway's base URL are not detected, and there the plan shown is the last claude.ai login's, which the command page says. No profile and no route variable drops the segment (*new in this document*, settled after the builder check). | The email is long and personal on a screen others see. The plan name already says personal, team or enterprise. A container group shares one `.claude.json`, and an API key can arrive through `container.env`, so a stale plan there is the common case, not a corner. |
| L7 | **Host or container.** An AI-Container is detected when `AI_CONTAINER_NAME` or `DEV_CONTAINER_MODE` is set. Another container is detected when `/.dockerenv` or `/run/.containerenv` exists, and is drawn as `📦 container` with its CPU and memory limits. Anything else is the host, drawn with `(host)` (*new in this document*). | A devcontainer or a CI runner must not claim to be the host. |
| L8 | **Machine name.** On the host it is `AI_MACHINE_NAME` where set, else the short hostname. In an AI-Container it is `AI_MACHINE_NAME` as the launcher passed it. In another container with no `AI_MACHINE_NAME`, it drops out (*new in this document*). | One variable names the machine everywhere, so a label the user sets on the host reads the same inside and out. A container's own hostname is its ID, which says nothing. |
| L9 | **The line is always drawn; no switch turns it off** (*new in this document*). | The maintainer asked for it on every session. A switch can follow if anyone asks. |
| L10 | **The launcher change is built in a git worktree of `ai-containers` on a new branch from `origin/main`**, never in its main checkout, where another agent works. | A worktree gives a separate working tree with no second clone. Never touch the other agent's branch, and never use a bare `git stash`, whose stack every worktree shares. |

## 4. Where each field comes from

| Field | Source | Drawn as | Absent |
|---|---|---|---|
| Edition | sidecar `edition` (§5) | `Shipwright`, `Shipwright-ACME` | segment drops out (no sidecar yet) |
| Version, date | sidecar `installed_version`, `installed_date` | `1.110.0 (2026-12-11)`; `(unreleased)` for a working tree | version and date drop out; edition stays |
| Behind marker | sidecar `installed_edition` equals `edition`, and `installed_version` is older than `plugin_version` (dotted numbers compared field by field); or no `installed_version` at all | `⚠ 1.110.0 available`, in yellow | not drawn; nor where the installed copy is another edition's, whose numbering is its own (M9) |
| Machine | `$AI_MACHINE_NAME`; on the host, else `hostname -s` (else `uname -n` up to its first dot) | `🖥 workstation`, plus `(host)` on the host | drops out (L8) |
| Container name | `$AI_CONTAINER_NAME`, trailing `-ai-container` stripped | `📦 webshop-48213` | `📦 container` in another container (L7); nothing on the host |
| Engine version | `$AI_CONTAINER_VERSION` | `v0.11.0+2` (L5) | drops out, as does `unknown` |
| Mode | `$DEV_CONTAINER_MODE` | L4 | drops out |
| CPUs | cgroup v2 `/sys/fs/cgroup/cpu.max` (`<quota> <period>`); v1 `cpu/cpu.cfs_quota_us` ÷ `cpu.cfs_period_us` | `4cpu`, `1.5cpu` | `max` or `-1` (no limit) drops out |
| Memory | cgroup v2 `/sys/fs/cgroup/memory.max`; v1 `memory/memory.limit_in_bytes` | `8g`, `1.5g`, `512m` | `max`, or a v1 value of 2^60 or more (no limit), drops out |
| Account | the global Claude config file (`.claude.json` in `$CLAUDE_CONFIG_DIR` where it is set, else `~/.claude.json`): `.oauthAccount.displayName`, plan per L6; a route variable (L6) in the environment overrides both | `👤 Ada · Ultra`; `👤 API key`, `👤 Bedrock` | each part drops out alone; both absent, with no route variable, drop the segment |

The container fields — name, engine version, mode, CPUs, memory — are drawn only in a container, never on the host, where the host's own limits say nothing useful.

## 5. The sidecar and the hook

**The file.** `~/.claude/dev-workflows/statusline-identity`, beside the installed script, one `key=value` per line:

```
edition=Shipwright
plugin_version=1.110.0
plugin_date=2026-12-11
installed_edition=Shipwright
installed_version=1.110.0
installed_date=2026-12-11
```

`edition` and `plugin_*` describe the plugin that ran the hook last; `installed_*` describe the copy actually installed. The status line reads the file line by line and never `source`s it.

**The hook** (`plugins/workflows-core/hooks/statusline-refresh.sh`), at every session start, under its existing guard — it does nothing unless the status line is installed:

1. Runs its existing refresh logic unchanged.
2. Reads the plugin's version from `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json`, and that version's date from `${CLAUDE_PLUGIN_ROOT}/CHANGELOG.md`'s `## [<version>] — <date>` heading — `unreleased` where there is no such heading, or the heading says `Unreleased`. It reads the edition from `${CLAUDE_PLUGIN_ROOT}/edition`'s first line, and uses `Shipwright` where that file is missing or empty.
3. Writes `edition` and `plugin_*` every time. Where the installed script now equals the shipped one (`cmp`), it also writes `installed_edition` as `edition` and `installed_version`, `installed_date` as `plugin_*`. Otherwise it keeps whatever `installed_*` the file already held — none where it held none. That happens with a copy edited by hand, or one installed before fingerprints existed.
4. Keeps from each value only letters, digits, space, `.`, `_`, `+` and `-`, at most 40 characters. It writes the file atomically (a temporary file, then `mv`), prints nothing and exits 0. A failure leaves the previous file in place.

The hook keeps today's contract: it needs no `jq` (it reads `plugin.json` and the changelog with `sed`/`grep`), and it reads no new environment variable. Check 5 scans hooks, and a variable read there would have to be documented in `reference/environment.md` and `getting-started.md`.

**The install.** `/workflows-core:statusline` Phase 3 runs the hook once after it installs the script and records the fingerprint, with `CLAUDE_PLUGIN_ROOT` set explicitly in the hook's environment. That way the line is right from the first render, not from the next session start.

## 6. The launcher's contract (`ai-containers`)

Inside an AI-Container, the agent's environment carries:

| Variable | Today | Value |
|---|---|---|
| `DEV_CONTAINER_MODE` | exists | `open`, `restricted` or `discovery` |
| `AI_CONTAINER_NAME` | new | the name the launcher passed to `docker run --name`: `CONTAINER_NAME` where the user set it, else `<project>-<pid>` |
| `AI_CONTAINER_VERSION` | new | the engine version the launcher already reports for the project's copy (`version.sh`: its `engine-version` file, `unknown` where it was never told) |
| `AI_MACHINE_NAME` | new | the host's `AI_MACHINE_NAME` where set, else the host's short hostname |

**Launcher changes.**

- Add three `-e` entries to `sandbox.sh`'s `launcher_env` array. Every name there is refused from `container.env` (`container_env_filter`), so a project cannot override them.
- `AI_MACHINE_NAME` is a per-machine setting, read from the user's shell environment or from `sandbox.local.env`, and never from the portable `sandbox.env`, since it names one machine (`env_key_machine_only`).
- Its documentation, changelog entry and version bump follow that repository's `AGENTS.md`.
- Built per L10.

The entrypoint already passes the launcher's environment through to the agent's login shell (`exec env "$@" /bin/bash -l`), and Claude Code hands it on to the status line.

## 7. Documentation

- **`plugins/workflows-core/docs/commands/statusline.md`** gets a new section on the identity line: each field, where it comes from, when it drops out, and the variables. The route variables of L6 are listed there too, with the limit that an `apiKeyHelper` or a gateway is not detected. All of them are documented on this page, as `WORKFLOWS_STATUSLINE_PLAN_USAGE` is, and not in `reference/environment.md`. Check 5 fails a variable documented there that no command, agent, reference, hook or skill reads, and only the script reads these. The page may name AI-Containers: the identity quarantine covers the marketplace and the repository that holds this plugin, and other pages already name `ai-containers`.
- **`plugins/workflows-core/docs/reference/hooks.md`**'s `statusline-refresh` entry describes the sidecar.
- **`CONTRIBUTING.md`** (new, at the repository root, linked from the root `README.md`) gets a section on forking Shipwright for an organisation. At minimum it says to set `plugins/workflows-core/edition` to the fork's own label, such as `Shipwright-<company>`, and what that changes. It also says that a fork porting upstream by copying plugin trees keeps its own `edition` on every port (L1). It also says that one home draws one status line, whichever edition installed it last (M9): to see the original and a fork side by side, run them in separate container groups or homes. It names no company.
- **`workflows-core`'s `CHANGELOG.md` and a minor version bump.** Coupling with other plugins follows `.claude/rules/plugin-updates-coupling.md`.

## 8. Goals, non-goals, anti-goals

**Goals.** §1's questions answered on one line, on the host and in any container; a fork distinguishable from the original by one file it changes; a status line that says when it is behind.

**Non-goals.**

- A machine-readable feed for the planned monitoring UI, a separate backlog item. The sidecar is not a public interface.
- Any change to the four existing lines.
- An off switch (L9).
- Telling container runtimes apart beyond L7.

**Anti-goals** — a failure even if everything else works:

- **A render that waits.** No network call and no new `git` call. The line adds only reads of a few small files, `hostname`, and one `jq` over the Claude config file, measured at about 15 ms on a 200 KB file.
- **A hook that blocks, prints anything, or needs `jq`.**
- **The organisation any fork is built for, named anywhere in this repository.** Check 14 and check 19 scan it whole, this design and the forking guide included.
- **An email, a token or any credential on the line.**
- **A value from the environment or a file reaching the terminal with a control character in it.** The script strips control characters from every value it draws, as the hook does from what it writes.

## 9. Testing

**`scripts/selftests/statusline_selftest.sh`** (CI runs it in `validate-catalog.yml`) gains cases for:

- the host;
- an AI-Container with every variable, and with each optional one missing;
- another container;
- cgroup v2 and v1 limits, and no limit in each;
- the sidecar current, behind, with no `installed_version`, and absent;
- an installed copy of another edition, which draws no behind marker;
- a profile with `planDisplayName`, with only `organizationType`, and none;
- each route variable of L6 overriding a profile that is present;
- suffix stripping, and L5's shortening;
- a control character in a variable.

The cgroup files and the container markers sit at fixed paths, so the script needs a seam that points them at a fixture; the seam is the builder's choice.

**The hook** gets cases of its own:

- the sidecar written;
- `installed_*` following the `cmp` result;
- values sanitised;
- an `Unreleased` heading;
- a missing `edition` file;
- a run with no `jq` on `PATH`.

**`ai-containers`** tests its launcher change by its own conventions (`tests/`).

## 10. Left to the builder

- Icons and colours beyond those named, and the separator (the script's existing `PIPE`).
- The test seams, and whether the hook's cases extend the existing selftest or get a file of their own.
- How the hook parses `plugin.json` and the changelog heading without `jq`.
- In `ai-containers`: which function yields the engine version, and which of its pages document the new variables.
- Any further `organizationType` values seen in the wild.
