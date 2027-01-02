# /watchbill

You run several Claude Code sessions, on several machines, and lose track of which one waits for you. [Watchbill](https://github.com/ihudak/shipwright-watchbill) is a server that you host yourself, with one page that shows which sessions run, where they are, and which one needs you. The **reporter** is a small program of this plugin that runs on your machine and tells your servers about your sessions.

`/workflows-core:watchbill` sets up the terminal command `watchbill`, with which you connect this machine to a server. Until you connect one, no reporter runs and nothing is sent.

## What you see afterwards

On the server's page every Claude Code session of the machine has a card, with its state:

- **Working**: Claude is at work.
- **Needs you**: a question or a permission waits for your answer.
- **Done**: it waits for your next prompt.
- **Stopped**: an error or a usage limit ended its last turn, or it crashed.
- **No signal**: the server hears nothing from the machine.

Your own server also shows the machine's load, and, with the [status line](statusline.md), each session's branch, context, cost, model and limits. A session that you start shows up after about 15 seconds. A run that a program starts, by `claude -p` or an SDK, such as a plugin's review after a commit, is not shown, unless it runs a Shipwright command.

## Connect a machine

You need a running server ([how to install one](https://github.com/ihudak/shipwright-watchbill/blob/main/docs/install.md)) and, on the machine, Linux or macOS with `python3` 3.9 or newer, `bash` 5 or newer and `jq`. After you [install](../getting-started.md) or update this plugin, restart Claude Code.

**1. Set up the command.** Type this in Claude Code:

```
/workflows-core:watchbill
```

It writes `~/.claude/dev-workflows/bin/watchbill` and offers a link at `~/.local/bin/watchbill`, so that you can type `watchbill` where that folder is on your `PATH`. It asks for no key. It ends with the line to type.

**2. Make a key.** On the server's page, open **Keys** and make one for this machine. It is shown once.

**3. Connect, in a terminal, not in Claude:**

```bash
watchbill connect http://homeserver:8080
```

Where the terminal does not find `watchbill`, type `~/.claude/dev-workflows/bin/watchbill` in its place. Put your server's address in place of `http://homeserver:8080`: `http` or `https`, host and port, nothing behind them.

```
What should this server receive?
  1  Everything, for your own server
  2  Only projects that name this server, for a team's
Type 1 or 2: 1
API key of this server (it is not shown): 
Trying the key…
The key is good. Waiting for the first report, up to 15 seconds…
Connected. 2 sessions stand there now.
```

Paste the key at the prompt. Never give it on the command line, and never paste it into Claude: a shell keeps its history, and a conversation is kept.

**Over `http`** the program first says this, and asks (it does not ask where the address is this machine itself):

```
The key crosses your network unencrypted, and a laptop in another network would offer it to whatever has this address there. https:// avoids both.
Connect all the same? [y/N] 
```

`http` works only for this machine and a home network. Any other address has to be `https`. The reporter uses no proxy, whatever `HTTP_PROXY` or `HTTPS_PROXY` say.

Later, see what is connected:

```bash
watchbill status
```

```
http://homeserver:8080
  Receives everything
  Last answered at 22:01

The reporter runs, version 1.x.x. It sees 2 sessions, 1 needs you.
```

## Name your sessions, with their places

The page can show each session where it sits on your desk. Start a session with a name, or rename it with `/rename`:

```bash
claude -n "S1D2P1 fix the login"
```

`S1D2` is the place: screen 1, virtual desktop 2. What follows it only sorts the sessions on that desktop from left to right, so `S1D2P1` stands before `S1D2P2`. Upper and lower case count the same. The card's summary is what you typed after the place, here `fix the login`. Of a name without a place, the whole name is the summary.

Names are optional: a session without a place is shown too. **A team's server shows the summary** to the others in the project, so type nothing private into a session's name.

## Several machines, one server

Say you have four machines, `workstation`, `macbook`, `mini` and `homeserver`, a server at home for all of them, and your team's server beside it. On **each** machine:

1. Type `/workflows-core:watchbill` once.
2. Connect your own server, and answer `1`:

   ```bash
   watchbill connect http://homeserver:8080
   ```

3. Connect the team's server, and answer `2`:

   ```bash
   watchbill connect https://watch.example.com
   ```

Use the same address on every machine, and **a key of its own for each machine and server**, so that you can revoke one machine alone. A machine reports to three servers at most. One home folder that two machines share, as over NFS, is not supported.

**Several Claude accounts** on one machine need no further connect. The servers and keys stand in `~/.claude/dev-workflows/watchbill.json`, which does not move with `CLAUDE_CONFIG_DIR`. Install the plugin for each account. An account with a config folder of its own gets a reporter of its own from its next session on, and all of them land on the machine's one card. `watchbill status` tells of the reporter of the account whose `CLAUDE_CONFIG_DIR` your terminal has.

Your own server is told which account a session works with, where that is certain, so that it can tell two subscriptions of one name apart. Where you sign in with another account while sessions are open, one that goes over to it has no account on the page until a session that you start afterwards has answered: then the end of its seven-day limit tells. A session without that limit, as on an Enterprise seat, has none after its next answer, until you close and resume it.

## Containers

A container has its own processes, so it has its own reporter. With AI-Containers, one group of containers has a home of its own: connect **once for the group**, in a terminal inside one of its containers, with a key for the group. Run `/workflows-core:watchbill` in that group first.

- **The machine's name.** AI-Containers passes your host's short name into the container as `AI_MACHINE_NAME`. To change it, set it in `sandbox.local.env`. All reporters that give the same name share one card. In another kind of container, set `AI_MACHINE_NAME` yourself.
- **A restricted container reaches only what is allowed.** Put the server's name into your project's `allowlist-domains.d/custom.txt`, or its address into `allowlist-cidrs.d/custom.txt`, and rebuild.
- **A name such as `homeserver` may not resolve inside a container.** Connect with the server's IP address there. `localhost` in a container is the container itself.
- **The session of a stopped container** stands there as **No signal** until another container of the group has had a session for 10 minutes, else for 3 days.
- **A session at work that Claude Code does not list** is missing on the page: another container that shares its home can have taken its place in the list. Update AI-Containers and start the container again.
- **On a Mac**, a container sees only the load of Docker's virtual machine. The Mac's own load needs a session that runs on the Mac itself.

## What each server gets

You choose for each server:

- **Everything**, for your own server: every session, what its status line shows, its Claude account and organization, and the machine's load.
- **Only the work of projects that name this server**, for a team's: for each such session the person, project, Epic, command, repository (its name alone, no path), state, summary and since when. No folder, branch, cost, limits, account, machine, reason for waiting or title that Claude made up.

[What is sent to whom](https://github.com/ihudak/shipwright-watchbill/blob/main/docs/what-is-sent.md) has every field. On your own server, others who are in the same project still see your session only as a team gets it.

A team's server gets a session only where `.dev-workflows/project.yml` in the specs repository names that server. [`/project`](project.md) writes that file.

### Which repository a team sees

What you do beside a Shipwright command can be private. So the others read only a repository of the command that gave the session its project, and only one of its family:

- the repository of its specs;
- of a command that writes code, the first other repository in which it makes a change, whoever owns it;
- and each repository that has the owner of one of these two.

Where in doubt they read none. When the command is over, the name stays. A command that you broke off looks like one that still runs. **Before private work, type `/clear` or start a new session.**

## When something is missing

Start with `watchbill status`.

| What you see | What to do |
|---|---|
| `The reporter does not run.` | It starts with your next session. It ends by itself after 5 minutes without one, so this is normal on an idle machine. |
| `Not reporting: The server cannot be reached.` | Check that the server runs and that this machine reaches it. The reporter tries again by itself, and no session waits for it. |
| `Not reporting: The server does not take this key.` | The key was revoked or mistyped. Make a new one and connect again. For a team's server this shows only once there is something to send it. |
| No branch, context, cost or limits on a card | Install the [status line](statusline.md). Where you edited yours, it is never replaced: `/workflows-core:statusline` installs the new one and keeps a backup. |
| `1 session runs here that Claude Code itself does not list` | If it waits at a first question, such as the trust in its folder or the sign-in, answer that. In a container see *Containers* too. |
| A session in a container is missing | Connect inside that container group, and see *Containers* above: the allowlist, the server's name and `AI_MACHINE_NAME`. |
| The Mac shows no load, or that of a virtual machine | Run a session on the Mac itself, outside any container. |
| `Nothing to send yet: no session is on a project that names this server.` | A team's server. This is expected until a project's `project.yml` names it. |
| **No signal** on the page | The server heard nothing for 2 minutes: the machine sleeps, is offline or was switched off. It comes back with the machine, or goes after 3 days. For a container see *Containers*. |

- **Status line missing.** `watchbill status` says `Install Shipwright's status line for cost, context and limits: /workflows-core:statusline` where sessions run and none has drawn it.
- **A container without a name.** It says `This container has no machine name.` and what to set.
- **A key on the screen.** Where you typed a key as an argument, into Claude, or saw `That looks like a key`, revoke it under **Keys** and make a new one.

## Take it away again

**Disconnect before you remove the plugin.** Without the plugin nobody tells the server, and your key stays in `~/.claude/dev-workflows/watchbill.json`. Where the plugin is gone already, delete that file and the folder `watchbill` beside it, and revoke the key on the server's page **Keys**.

```bash
watchbill disconnect http://homeserver:8080
```

```
Disconnected http://homeserver:8080
Telling the server…
What Watchbill kept in ~/.claude/dev-workflows/watchbill is removed.
```

The last line comes after the last server. Then revoke the key under **Keys**. Where the server could not be told, it says so, and your sessions stand there as **No signal** and go after 3 days. The command and its link stay.

## See also

- [Workflow overview](../workflow.md#cross-cutting-commands): where this command sits among the others.
- [Watchbill reference](../reference/watchbill.md): the files on your machine, how long they stay, and what runs when.
- [Hooks](../reference/hooks.md): the two hooks that serve the reporter.
- [`/project`](project.md): give a project its name.
- [`/statusline`](statusline.md): what the cards' details come from.
