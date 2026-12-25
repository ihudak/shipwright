# /docs-serve

Starts, stops, or checks a profiled documentation repository's dev server, and reports a URL that actually opens from the host.

## Who runs it

`/docs-serve` runs [outside the role pipeline](../roles-and-phases.md#outside-the-roles-docs-profile-and-docs-serve), the same way `/docs-profile` does — no role, no cost-attribution phase (it is one of the commands [Session cost](../reference/session-cost.md) names as emitting nothing), and no model-routing classification: it starts a process and reports a URL rather than reasoning about anything. [Workflow overview](../workflow.md) draws it beside `/docs-profile` in the setup-utility row, reached at any point rather than as a pipeline stage. It writes no documentation and no artefact — only its own run state — which is also why it carries no review gate. The rule that an artefact-writing command passes a high-tier review binds the portal-building set — [`/docs-init`](docs-init.md), [`/docs-brand`](docs-brand.md), `/docs-audit` and this command — not every command in this plugin, and this is the one of the four it exempts: `/docs-audit` passes `docs-audit-reviewer` at Opus, and `/docs-init` and `/docs-brand` `docs-scaffold-reviewer`, while this command writes nothing for a reviewer to check.

## Synopsis

```
/docs-serve [<docs-repo-path>] [--internal] [--stop] [--status] [--build] [--port <n>]
```

None of the three run flags apply to this command — it dispatches no `impl-maintenance`, writes no cost entry, and runs no model-routing classification — but Phase 0 still strips run flags first, so an explicit `--skip-costs`, `--skip-feedback` or `--enforce-model` is recognized and reported ignored rather than misread as the docs-repo path or one of this command's own flags.

Every recognized flag is stripped from the arguments before the remaining token is read as the optional docs-repo path (Phase 0). `--status`, `--stop`, and `--build` each select a short-circuit mode (Mode dispatch); with none of the three, the command resolves the repo's `dev_servers` profile and serves it. `--internal` selects the internal build's server where the profile distinguishes one, and stops where the profile tags a public server but no internal one — a `--public-only` scaffold — rather than serving the public build in its place; `--port <n>` serves on `<n>`: the port reaches the server only through the `{port}` token in the profile's recorded command, which every run replaces with the port it serves on and which is the only part of a command ever rewritten. On a command without the token — a fixed-port one — `--port` stops rather than start a server that binds elsewhere.

## What it needs

- **A profiled docs repository** — resolved by the same signal-positive ladder `/docs-profile`, `/docs-brand`, `/docs-audit`, [`/docs-write`](docs-write.md), [`/docs-capture`](docs-capture.md), [`/docs-verify`](docs-verify.md) and [`/docs-drift`](docs-drift.md) use: the given path, else the working directory, else `$DOCS_PATH`, else a search under `$REPOS_PATH` — which counts only a directory holding a `.git` of its own — else a question — only a path you type can hand back a directory carrying no docs signal: the one given with the command, taken as given, or one typed at one of the ladder's questions. Every other answer is tested against a docs-repo signal first, and the rung that gave it is reported.
- **A written `dev_servers` block** — `.dev-workflows/docs-profile.yml` at the resolved repo's git top level (not in the plugin, and not in a site directory below that top level), specifically its `dev_servers.servers[]` list, whose commands run from that top level, keep their server in the foreground — a command that detaches it (`setsid`, `nohup … &`, a trailing `&`, `docker run -d`) is a profile defect, since this command follows the server it starts through the process group it starts it in, and a server detached out of that group is out of its reach; a foreground `docker run -p` or `docker compose up` keeps to the rule, but Docker's forwarding holds its port, not the command's process, so this command cannot identify its server, and you stop it with Docker — and bind the port they are given or fail: a command that moves to another port when its own is busy is a profile defect too, so VitePress's command passes `--strictPort`, and an Astro site, whose command line cannot pin its port, sets `vite: { server: { strictPort: true } }` in its configuration. An `astro dev` command also sets `ASTRO_DEV_BACKGROUND=0` ahead of the tool: Astro 7 detaches its server wherever it detects an agent, Claude Code among them, unless that variable is set; and an `astro preview` command sets `ASTRO_PREVIEW_BACKGROUND=0`, since Astro 7.2 detaches the preview server the same way. A repo that has never been profiled, or whose profile predates `dev_servers`, stops with `DOCS_SERVE_NO_DEV_SERVER` and points at `/docs-workflows:docs-profile` to write one.
- **`curl` and `bash` — and, off Linux, `lsof` and `ps`** — every mode but `--build` judges ports with `curl`, starts, tests and signals the process group it follows each server through with an explicit `bash`, and reads which process holds a port, and that process's working directory, parents and command line, from the socket and process tables. On Linux it reads them from the kernel's own tables under `/proc`, which need nothing installed and no root for your own processes, so it runs in a slim container that ships neither `lsof` nor `ss` nor `ps`, and in one that drops root before you can install anything; elsewhere it reads them with `lsof` and `ps`, both of which macOS ships. Where one it needs is missing, it stops before it probes, starts or stops anything (`DOCS_SERVE_NO_PROBE`, `DOCS_SERVE_NO_BASH`, `DOCS_SERVE_NO_SOCKET_TOOL`, `DOCS_SERVE_NO_PS`). Each is tested by asking the child shell that runs it, rather than by a bare `command -v` in your own, which an alias or a shell function of its name passes. `bash` is tested first and reported alone when it is missing, since that test runs through it and every other tool would otherwise read missing with it. None has a fallback: without a socket table nothing can say which process holds a port, so every identity the command gave it would be a guess. The server's own tool — `mkdocs`, `pnpm`, `node_modules/.bin/vitepress`, whatever its command runs — is checked before it is started, and so are a package manager's installed dependencies (`DOCS_SERVE_NO_SERVER_TOOL`).
- **Nothing from `$SPECS_PATH`** — this command runs no `specs-preflight` and no `commit-artifacts`. The only state it records lives beside the profile, under the resolved repo's git top level's `.dev-workflows/` — plus, where no rule ignores that file yet, one line naming it in the repository's local `.git/info/exclude`.

## What it produces

A running server, and the URL to open. The URL is the profile's `public_base_url` where one is recorded. Otherwise it is the address inside the container, with a warning that your browser may need another one. The server binds `0.0.0.0`, so a port your container publishes reaches it.

### Which server it starts

The one the profile tags `public`, or `internal` under `--internal`; the only one, where the profile records one; and otherwise the one you pick. It never starts a second copy: a server of this repository that already runs is found, reported and recorded, whoever started it, and one that is still coming up is reported as starting. Where the profile sets `dev_servers.concurrent: false`, nothing starts while another of the repository's servers runs, and the run names that one and how to stop it.

If the command exits before its port answers, the run says so at once, with the last lines of its log. If the server is only slow, the run stops waiting after `dev_servers.readiness_timeout_seconds` (120 by default), leaves it running, and `--status` follows it from there.

### When the port is taken

A port is free only where nothing answers on it, nothing is listening on it, and no other server of the repository is still starting there.

- **The command carries `{port}`**: the run moves on to the next free port, up to twenty further, and says so. First it looks whether an earlier run moved the same server up there already. With `--port <n>` it starts from `<n>` and does not look.
- **The command carries no `{port}`**: it binds its own port wherever it starts, so nothing is started. The report names what holds the port, with its process id where the system shows it.

### How it knows whose server that is

By evidence, never by the port alone.

- **The process comes first.** A server started from another checkout, a sibling `git worktree` among them, is never taken for yours: it is left running and named. Outside git, any process that stands in the docs directory or below it counts as yours.
- **Then the command it was started with**, compared with the profile's: through `npx`, with a leading `cd <dir> &&` or `VAR=value`, or with other quotes, it is still recognised.
- **Then the page's title**, only where the two builds of one site carry different names and the command says nothing.
- **Where nothing tells whose server answers**, and it does look like this site, the run says that it cannot tell and starts nothing. Stop that process by hand and run again, or, where the command carries `{port}`, pass `--port <n>`.

### What it records

One entry for each port, in `.dev-workflows/docs-serve.state.json` beside the profile: the server, its process, its URL and its log. The log lies outside the repository. The file is never committed: where no rule ignores it, the run adds that one path to the repository's local `.git/info/exclude`, which is not committed either. If somebody committed a copy, git goes on reporting it until `git rm --cached` takes it out. A `.gitignore` line should name that file and not `.dev-workflows/`, which also holds the committed profile.

What the file says is checked before it is used. A value that is not the plain number it should be counts as not recorded, and the report names the field.

### What `--status` and `--stop` do

`--status` reports each recorded server as *running*, *starting* or *stale*. A stale one is an entry whose server is gone.

`--stop` ends one recorded server, with the wrappers it was started through, such as `npm run`. It ends one that is still starting, too. It stops nothing that it cannot show to be yours: a process id or a group that the system has given to something else since is never signalled, and a server you started by hand is ended only once a serve run has found and recorded it.

- It says *stopped* only when no server of the repository is left on that port. If something still runs after the hardest signal, it says so and keeps the entry, so that you can try again.
- A stale entry is removed without ending anything.
- The log goes with the entry. Only a file named `dw-serve-…` is ever deleted.

With either, `--port <n>` names the server bound to port `<n>`: the one recorded there, never one a collision moved off it. `--internal` names the internal build's server. With neither, `--status` reports all, and `--stop` takes the only one or asks.

### `--build`

Runs the profile's build command and exits without serving: from `builds[]`, else `commands.per_space.<space>.build`, else `commands.build`. The report gives the command's exit code and output.

**On an Antora site, run this first, and again after each edit**: the server the profile records there shows the site as it was last built. Where the profile records no server, which is the usual case since Antora brings none, the run without `--build` stops with `DOCS_SERVE_NO_DEV_SERVER`: open the built files, or record a server your project already holds. The build downloads no Antora: where the copy it asks for is neither in the repository nor installed for the whole machine, the run stops with `DOCS_SERVE_NO_ANTORA` and says what brings it.

## Gates

**No review gate, by design.** This command writes no documentation and no other artefact — a start/stop/status/build run against a repo's own dev-server process — so there is nothing for a reviewer to check before it is trusted. Its closing report carries a `### Next step` line rather than a `choices` next-phase offer, and that offer states explicitly that it carries no `<merge-clause>`: nothing downstream ever waits on a pull request this run might have opened, because this run opens none.

## Failure modes

- `DOCS_SERVE_NO_DEV_SERVER` — the resolved repo's profile is absent, or present but records no `dev_servers` block. Run `/docs-workflows:docs-profile` against the repo first. Where that found no dev server, write the block by hand: the message shows one for MkDocs.
- `DOCS_SERVE_NO_PROBE` — `curl` is not installed (or not on `PATH`). Every mode but `--build` judges ports with it, and without it a port that answers and a free one look the same, so the run stops before it probes, starts or stops anything.
- `DOCS_SERVE_NO_BASH` — `bash` is not installed (or not on `PATH`). Every mode but `--build` starts, tests and signals a process group with an explicit `bash`, and a group call that cannot run would read a group that still runs as gone, so the run stops before it probes, starts or stops anything. A group call whose `bash` could not run later in a run stops it the same way.
- `DOCS_SERVE_NO_SOCKET_TOOL` — off Linux only: the host has no `/proc/net/tcp` to read and no `lsof` installed. Every mode but `--build` reads which process holds a port from one of them, and without either nothing can say whose server answers there or which process `--stop` would end, so the run stops before it probes, starts or stops anything. Install `lsof`.
- `DOCS_SERVE_NO_PS` — off Linux only: `ps` is not installed. Every mode but `--build` can need to match the process holding a port to a server, which on a host with no `/proc/net/tcp` means reading its parents and command lines with `ps`, so the run stops the same way. Where more than one of these is missing, the run prints each of their messages at once — except a missing `bash`, which is reported on its own, since the test for every other tool here runs through `bash` and would report each of them missing too.
- `DOCS_SERVE_NO_BUILD_COMMAND` (`--build` only) — none of `builds[]`, `commands.per_space.<space>.build`, or `commands.build` resolves a command to run.
- `DOCS_SERVE_NO_INTERNAL_BUILD` — `--internal` on a profile that tags its servers or builds but records no internal one, which is what a `/docs-init --public-only` scaffold writes. Drop `--internal` to serve the public build; an internal build needs its own build config and a server entry tagged `internal`. Under `--build` the message names the missing `builds[]` entry instead, since that is what `--build` reads. `DOCS_SERVE_NO_PUBLIC_BUILD` is the same stop the other way round.
- `DOCS_SERVE_NO_SERVER_TOOL` — the tool the selected server's command runs cannot be found: `pnpm` not installed, say, or a `node_modules/.bin/…` path with no `node_modules` behind it — or it is a `pnpm`, `npm` or `yarn` whose dependencies are not installed: its lockfile has no `node_modules/` beside it, nor, for Yarn, the `.pnp.cjs` a Plug'n'Play install keeps instead. Nothing starts, so the run does not wait out the readiness timeout for a server that could never start; install the tool, or record a command whose tool is present.
- `DOCS_SERVE_NO_ANTORA` (`--build` only) — the build runs Antora, and the copy it asks for is not here: none in the repository or on the machine, one of another version than the command names, or, for a container, no such image. Nothing is run. The message says what brings it: your project's own install where `package.json` names Antora, so that its version stays.
- `DOCS_SERVE_NOT_CONCURRENT` — the profile sets `dev_servers.concurrent: false` and another of its servers is already running or still starting, recorded and alive, recorded and still starting, or identified on a port this run checked — every other server's configured port among them. Nothing starts; the message names that server and how to stop it — `--stop --port <its port>` where it is recorded, its process by hand where it is not.
- `DOCS_SERVE_FIXED_PORT` — `--port <n>` on a server whose command carries no `{port}` token. Such a command binds its own port, so nothing starts; drop `--port`, or add the token where the command's tool takes a port argument.
- `DOCS_SERVE_PORT_HELD` — the configured port of a server whose command carries no `{port}` token is held by something else: another checkout, another of the repository's servers — one still starting on that port included — a process that is not this site, or a listener the probe cannot reach. Nothing is left running for it, and the report names what holds the port, with its pid where the socket table names one, so you can stop it and re-run. A start that exits before its port answers reports the same way wherever something is listening on that port; where nothing is listening and only its log names an address-in-use failure, the report quotes the line of the log that matched in place of a holder, since that line names none. Whether a socket standing on a port refuses a bind is in no table, so it is not predicted.
- A port collision on a command that carries `{port}`, or a `dev_servers.readiness_timeout_seconds` timeout, is reported rather than treated as a stop — the collision moves the server to the next free port and says so, and after a timeout the server may still come up or the operator may need to look at what else is bound to the expected port, which a hard stop would foreclose. A command that exits before its port answers is reported as soon as its process group is gone, with the last lines of its log, and nothing is recorded — save an exit at a port something is listening on, or whose log names an address-in-use failure, which is the collision above.
- **A record that would go through a symbolic link is not made.** Where `.dev-workflows/`, or `docs-serve.state.json` in it, is a link, the server runs and the report says `Not recorded:`, naming the link: git keeps a link and never what it points to, and one somebody committed can point anywhere on your machine. `--status` and `--stop` do not know that server until the folder or the file itself stands there, so the report gives the `kill` line that ends it.

## Example

```
/docs-workflows:docs-serve ~/repos/example-docs
```

Resolves the repo, reads its `dev_servers` block, starts (or finds already running) the public server, and prints the host-visible URL — `public_base_url` when the profile records one, otherwise the in-container address with a caveat.

```
/docs-workflows:docs-serve --stop
```

Resolves the repo the same way, then stops the server this command has a record of running for it — or, where it has records for several ports, lists them and asks which.

## See also

- [`/docs-profile`](docs-profile.md) — writes the `dev_servers` block this command reads, and is what `DOCS_SERVE_NO_DEV_SERVER` points at.
- [`/docs-audit`](docs-audit.md) — the next step once the served site looks right, where the repository has no backlog yet: it finds what the portal is missing. Where it has one, the next step is step 4 of [The documentation route](../docs-workflow.md), [`/docs-write`](docs-write.md) `--next`, which drafts the highest-priority unit it can draft and commits it on a branch once the backlog and the profile are committed; a page it does not draft you write by hand, as that route describes, with [`/document`](document.md) in direct mode as an aid for the prose.
- [Workflow overview](../workflow.md) — where this command sits among the setup utilities.
- [Session cost](../reference/session-cost.md) — why this command, like `/docs-profile`, emits no cost entry.
