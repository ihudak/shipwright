# /statusline

Installs the plugin's multi-line status line into your Claude Code settings, enabling — given `jq` — the per-session cost snapshot session-cost reporting reads.

## Who runs it

`/statusline` runs outside the role pipeline — no role, no cost-attribution phase. [Workflow overview](../workflow.md#cross-cutting-commands) groups it under Setup, and recommends running it first: install it once, right after installing the plugin, so the cost snapshot it enables (given `jq`) is already in place before your first pipeline command runs.

**Claude Code ships its own built-in `/statusline` command** (backed by its own `statusline-setup` agent). The bare `/statusline` always resolves to that built-in, never to this one — **always type the qualified form, `/workflows-core:statusline`.** Three other commands in this family collide with a Claude Code built-in the same way — this plugin's [`/feedback`](feedback.md), the companion `dev-workflows` plugin's `/upgrade` and the companion `docs-workflows` plugin's `/release-notes` — and are qualified for the same reason; `dev-workflows`' `/design` collides with Claude Code's own `/design`, which makes a Design artifact, on the accounts that command is switched on for. No other command in this plugin is known to collide.

## Synopsis

```
/workflows-core:statusline
```

Takes no arguments. None of the three run flags apply to this command ([`environment.md`](../reference/environment.md)) — `strip-run-flags` still runs first, so an explicit `--skip-costs`, `--skip-feedback` or `--enforce-model` is recognized and reported ignored rather than misread as a positional argument. Before it writes anything, it shows the exact settings change and asks you to confirm: *Install* or *Cancel*. *Cancel* leaves everything as it was.

## What it needs

- **Local access to your Claude Code `settings.json`** — in `$CLAUDE_CONFIG_DIR` where you set that variable, else in `~/.claude` — which it reads and writes, first backing the file up to `settings.json.dev-workflows.bak` beside it where it already holds a `statusLine` block. Where the file is a symbolic link, as into a dotfiles repository, the file it leads to is changed and the link stays. It needs write access too under `~/.claude/dev-workflows/` — nothing else. This command reads no `$SPECS_PATH`, runs no specs-repo preflight, and creates no branch.
- **`bash` and `jq`** — the installed script reads every field Claude Code hands it with `jq`. Without `jq` on the `PATH` it runs with — the one Claude Code started with, which need not be your shell's — it draws only the identity line — its edition, machine and container, and an account only where a route variable names one — none of the four lines below, and no cost snapshot. Where the command's own shell finds no `jq` it says so above the confirmation question and again in its report, still installs on confirm — the rest of the line works from its next render once `jq` is installed — and does the settings merge with `python3` rather than hand-editing the JSON.

## What it produces

Installs the vendored script to a stable per-user path (`~/.claude/dev-workflows/statusline-command.sh`, `chmod +x`'d) and merges a `statusLine` block into that `settings.json`, preserving every other key. **It is idempotent and backs up anything it would overwrite** — an existing `statusLine` block, or an existing installed script — suffixing `-2`, `-3`, … rather than clobbering a prior backup. It also writes the status line's identity record, `~/.claude/dev-workflows/statusline-identity`, by running the plugin's refresh hook once (see *Updates*). Installing it also enables — given `jq`, as *What it needs* says — the per-session **cost snapshot** behind the [status-line cross-check](../reference/session-cost.md#status-line-cross-check), the `cost_statusline_usd` figure a cost entry carries beside the computed one. **This is the only settings change the command makes**, and it never commits anything; every write stays under `~/.claude/dev-workflows/`, in that `settings.json` and in its backup — though enabling the cost snapshot does change what every cost-emitting command's Session cost line reports.

**A long session draws as fast as a new one.** Every value on the four lines below the identity line is one Claude Code hands the script, or comes from `git` in the working folder or, where you switch it on, from your account (*Usage limits*, below); a value Claude Code does not hand over leaves its segment out. Of the session's transcript, which can grow to hundreds of megabytes, a render reads the first 256 KB alone, for the time the session started. `✏️ +120 -30 lines` counts the lines Claude added and removed in the session, as Claude Code counts them, and is left out while both are 0; the `+`/`-` pair without the pencil is what `git diff` shows in the working folder.

Where a [Watchbill server is connected](watchbill.md), each draw also keeps a snapshot of what Claude Code handed over, for the reporter, and starts it where it may be missing ([what is kept](../reference/watchbill.md#what-is-kept-on-your-machine)).

## Updates

The installed script is a copy, so a plugin update does not change it by itself. The plugin's [`statusline-refresh` hook](../reference/hooks.md) closes that gap: at every session start it compares the installed copy with the script the installed plugin version ships, and where they differ, and nobody edited the installed one, it puts the new one in place, keeping the old one as `statusline-command.sh.prev`. So after a `claude plugin update` of `workflows-core` and a restart, the new status line arrives with nothing to re-run.

**No restart is needed either.** No hook fires on `/reload-plugins` or on `claude plugin update`, so the status line checks for itself: on each render, where Claude Code's plugin registry, `installed_plugins.json` in its config directory, is newer than the identity record, it looks up `workflows-core`'s install path there, and where that is not the one the hook last ran from, it runs that install's own refresh hook. The new script and version take over from that render on, or from the next where the script is what changed. A status line from before the release that brings this makes the check only near the end of a render, which a session with a long transcript may never reach, since Claude Code stops a slow render when the next one is due; and its hook, run by a `/clear` or a compaction in a session older than the update, keeps the check from finding it. Restart Claude Code there once. The check costs a file-date comparison on a render with nothing new, and needs `jq`. It finds the install only where one `workflows-core` entry in the registry is this one — the entry naming the folder the hook last ran from, else the only one; with two marketplaces shipping `workflows-core` and an update that moved this one, it does nothing, and the next session start brings the update as before.

The hook also writes the identity record at each session start, and on the status line's own run of it after an update, whether or not it replaced the script, once `/workflows-core:statusline` has installed one, for the identity line's edition and version. A status line installed before 1.111.0 shows no edition until the first session start after the update, since that is when the record is first written.

**It replaces only a copy it can prove is unedited.** The install records the installed script's SHA-256 in `~/.claude/dev-workflows/statusline-command.sh.sha256`, and the hook replaces the script only while it still matches that record, then records the new one. A copy you edit by hand stops matching, and from then on the hook leaves it alone; run `/workflows-core:statusline` again to go back to the shipped script and to updates.

**An install made before 1.89.0 has no record.** The hook knows it all the same where nobody edited it: it carries the SHA-256 of every script shipped up to 1.121.0, replaces a copy that matches one, and records the new one, so updates follow from then on. With a record, only the record counts: an older script you put back by hand stays. A session started before an update still holds the older version's hook, and that hook puts nothing back over what a newer version wrote. Without `shasum` or `sha256sum` the hook replaces nothing, and the status line stays at the version last installed.

## Identity line

The identity line is drawn above the other four. It is for telling sessions apart at a glance: the original from a fork, and the host from a container. Each segment drops out, with its separator, when its source is absent.

```
⚓ Shipwright 1.112.0 (2026-12-12) | 🖥️ workstation | 📦 webshop-48213 v0.11.0+2 🔒 restricted 4cpu 8g · Debian 12 arm64 | 👤 Ada · Ultra
⚓ Shipwright-ACME 1.42.0 (2026-12-01) | 🖥️ workstation | 📦 webshop-50122 v0.11.0+2 🌐 open 4cpu 8g · Debian 12 arm64 | 👤 Ada · Enterprise
⚓ Shipwright 1.112.0 (2026-12-12) | 🖥️ workstation (host) · macOS 15.4.1 arm64 | 👤 Ada · Ultra
⚓ Shipwright 1.105.0 ⚠ 1.112.0 available | 🖥️ workstation (host) · macOS 15.4.1 arm64 | 👤 Ada · Ultra
```

The first line is an AI-Container running the original, the second a second container of the same project running a fork, the third a session on the host, and the fourth a host whose installed status line is behind the plugin.

| Segment | Shows | From | Drops out when |
|---|---|---|---|
| Edition and version | The edition label, the installed script's version and, dimmed, its release date; where the installed script is another edition's, this edition's own version and date. | The identity record the refresh hook writes. | There is no record, or it holds no edition. |
| Behind marker | `⚠` and the plugin version, in place of the date, where the installed script is older than the plugin or the record holds no installed version. | The record's installed and plugin versions. | The installed script is the same version or newer, or another edition's, or a version is not dotted numbers. |
| Machine | The machine name; on the host, `(host)` follows it, then, dimmed, the host's OS with its version and its CPU architecture. | A machine name set by you, else `hostname -s`, else `uname -n`, each cut at its first dot. | In a container with no machine name set. |
| Container | The container name, the engine version, the mode, any CPU and memory limit, then, dimmed, the container's own OS with its version and its CPU architecture. | The AI-Containers launcher's variables and the container's cgroup limits. | You are on the host. |
| Account | Your display name and plan, or the route Claude Code is configured to use. | The route variables, else the profile in the Claude config file, read with `jq`. | No route variable is set, and there is no profile, no `jq`, or no readable account. |

How the fields are read:

- `AI_MACHINE_NAME` names the machine. Set in the AI-Containers launcher's machine-local `sandbox.local.env`, it reaches only the launcher and, through it, the container; on the host the status line sees it only where your shell exports it, and otherwise reads the host name, as the table says. In a container it is the only source of the machine name.
- `AI_CONTAINER_NAME`, `AI_CONTAINER_VERSION` and `DEV_CONTAINER_MODE` are set by the AI-Containers launcher; a container with either of the first or last set counts as an AI-Container, and another container is recognised by Docker's or Podman's marker file. The trailing `-ai-container` of the name is dropped, and a container with an empty or absent `AI_CONTAINER_NAME` is drawn `container`. An engine version such as `v0.11.0-2-g1a2b3c4` is drawn `v0.11.0+2`, and one of `unknown` drops out. The mode is drawn `🔒 restricted` in green, `🔍 discovery` in yellow and `🌐 open` in red, and any other value plain.
- The container fields need a launcher that passes the name, version and machine name. Without one, an AI-Container still draws its mode and limits.
- The OS and CPU architecture are those of wherever the session runs: the host's on the host, the container's own in a container, since a container cannot see its host's OS. The OS and its version come from macOS's version file or `/etc/os-release`, else `uname -s` names the OS alone; the architecture comes from `uname -m`, with `aarch64` drawn `arm64` and `amd64` drawn `x86_64`. A value of any other shape drops out, and the whole part drops out where neither is known.
- The route variables are `CLAUDE_CODE_USE_BEDROCK`, `CLAUDE_CODE_USE_VERTEX`, `CLAUDE_CODE_USE_FOUNDRY`, `ANTHROPIC_API_KEY` and `ANTHROPIC_AUTH_TOKEN`. They override the profile in that order, so a cloud provider wins over a key, and draw `Bedrock`, `Vertex`, `Foundry` or `API key`. A `CLAUDE_CODE_USE_*` variable counts as set when it is non-empty and neither `0` nor `false`.
- `CLAUDE_CONFIG_DIR` selects which `.claude.json` the profile is read from, else the one in your home directory. The account shows the display name, never the email, and the plan from the profile's plan name, else from its organization type (`Pro`, `Max`, `Team`, `Enterprise`; any other organization type is shown as given).
- **The limit:** an `apiKeyHelper` setting and a gateway's base URL are not detected. There, the plan shown is the last claude.ai login's. And an `ANTHROPIC_API_KEY` in the environment that you declined in Claude Code still shows `👤 API key`.
- **Editions:** the label comes from the plugin's `edition` file, `Shipwright` where the file is missing or empty. A fork sets its own, and the repository's contributing guide says how. One home draws one status line, the one from whichever edition last started a session in that home or last ran `/workflows-core:statusline`: each edition's refresh hook puts its own script in place of an unedited copy at session start, and writes the identity record. The behind marker never compares two editions.

## Where the conversation is compacted

Behind the tokens in the conversation and the size of the model's window, the line with the effort level shows the size near which Claude Code summarizes the conversation by itself:

| Drawn | Means |
|---|---|
| `compact:1.0M` | The auto-compact window in force is 1,000,000 tokens. |
| `compact:~600.0k` | About that many: less than 20% of the window is used, or all of it, so it cannot be told exactly, or no size that is set, nor a usual one, fits what Claude Code reports. |
| `compact:400.0k ⚠ set:1.0M` | 1,000,000 is set, and about 400,000 is in force. |
| `compact:off` | Automatic compaction is switched off, by `DISABLE_AUTO_COMPACT`, `DISABLE_COMPACT` or the `autoCompactEnabled` setting. |

- **It is measured.** Claude Code hands the status line no such figure, only the tokens in the conversation and the rounded percentage of the auto-compact window that they are. The script works the window out from the two and holds it against the size you set: `CLAUDE_CODE_AUTO_COMPACT_WINDOW`, else `autoCompactWindow` in the settings files, the one for the model before the one for all. Without a size of yours it looks for 400,000, the usual default of a model with a window of 1,000,000, and for the model's whole window. Once 20% is used, a size a few percent off the one in force can still pass for it; a larger difference is shown.
- **Compaction comes a little before that size.** With a window of 400,000, sessions were compacted at 350,000 to 385,000 tokens. `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` can make it come earlier still; the line shows the window, and not that point.
- **The bar and its percentage** show how full that window is, and the model's whole window only where automatic compaction is off.
- **A `⚠` can be right as it is**: a session started with `claude --autocompact <size>` or `--settings`, or one under settings your organization's server sends, goes by a size the status line cannot see.
- Nothing is drawn before the first response, right after a compaction until the next one, or on a Claude Code older than 2.1.336, whose percentage is of the whole window.

Set the size for every model with `"autoCompactWindow": 1000000` in your `settings.json`, or for one model with `/autocompact`. A model with a smaller window goes by its own.

## Usage limits

The status line's last line shows your usage limits, as far as Claude Code or your account tells it:

- **`5h` and `7d`**: your rolling five-hour and weekly windows. Claude Code hands them to the status line itself, only for claude.ai Pro, Max and Ultra subscribers, and only after the session's first response.
- **`spend`**: your spend against a limit a Claude apps gateway sets for you — the percentage, and the dollar amounts and period once Claude Code has them. You set nothing: it appears only where your Claude Code is routed through such a gateway, which Claude Code reports by itself.
- **Plan usage, opt-in.** Claude Code passes no other limit to the status line, so an Enterprise seat's monthly usage budget and the per-model weekly windows (`7d-opus`, `7d-sonnet`, `7d-fable`, and any other a plan carries) show nothing by default. Set `WORKFLOWS_STATUSLINE_PLAN_USAGE=1` — in the `env` block of your `settings.json`, so the status line inherits it — and the script reads them from your account's usage endpoint, the one Claude Code's own `/usage` and the desktop app read: `usage` with your spend against the monthly budget, and one bar per per-model window that has a value — a weekly one too where the endpoint lists it only among its limits, as it has listed a Fable limit. A window named alike in both forms is drawn once. To do so it reads your Claude Code login token from the macOS Keychain, or, where the Keychain has none, from `.credentials.json` in your Claude config directory (`$CLAUDE_CONFIG_DIR`, else `~/.claude`), and sends it to Anthropic only. For a `CLAUDE_CONFIG_DIR` of its own it reads that folder's `.credentials.json` alone, since the Keychain's entry is that of `~/.claude`; the token is never printed, never written to disk and never put on a command line, and an expired one is skipped, never refreshed. The call runs in the background, at most once every five minutes, into `~/.claude/dev-workflows/plan-usage.json`, or a file beside it for each other Claude config directory, `plan-usage-` and eight digits, so a render never waits on the network; a cache more than an hour old is not drawn. The endpoint is not a public API: a field it stops sending drops out of the line, and a field it sends only under an internal name is not shown. It needs `curl`.

A window Claude Code already passed is never drawn twice.

## Gates

No reviewer, no branch, no commit. The one checkpoint is the explicit confirmation question, shown against the exact settings diff, before anything is written.

## Example

```
/workflows-core:statusline
```

Run this once, first, right after installing the plugin. It backs up any existing `statusLine` block or installed script, installs the script, merges the new block into your `settings.json`, all on your confirmation, and reports the paths touched. The status line takes effect on the next render or new session.

## See also

- [Workflow overview](../workflow.md) — where this command sits among the cross-cutting commands, and why its qualified form is the only one that reaches it.
- [Session cost](../reference/session-cost.md#status-line-cross-check) — the status-line cross-check this command's cost snapshot enables, given `jq`.
- [`/feedback`](feedback.md), in this plugin, `/release-notes`, in the `docs-workflows` plugin, and `/upgrade`, in `dev-workflows` — the other three commands whose bare form also reaches a Claude Code built-in; `/design`, in `dev-workflows`, can reach one on the accounts Claude Code's own `/design` is switched on for.
