# Watchbill reference

The facts behind [`/watchbill`](../commands/watchbill.md), which says how to connect a machine. What a server receives, field by field, is in [What is sent to whom](https://github.com/ihudak/shipwright-watchbill/blob/main/docs/what-is-sent.md).

## The terminal command

| Command | What it does |
|---|---|
| `watchbill connect <address>` | Asks what the server gets and for its API key, tries the key, saves both. Run it again to change either. |
| `watchbill status` | Shows the servers, and whether the reporter runs and what it sees. |
| `watchbill disconnect <address>` | Takes the server and its key off this machine, and tells the server. With one server the address can be left out. |

It runs in a terminal alone: `connect` refuses where there is none, so that no key passes through Claude. Three servers at most.

## The reporter

One process for each home, container and `CLAUDE_CONFIG_DIR` of its own. A session start starts it, and so does a draw of the status line, which also brings it back where it is gone. It reads what runs about every 5 seconds, from `claude agents --json`, and tells each server on a change, and about once a minute else. It ends after 5 minutes without a session, and says goodbye to its servers.

A container that is stopped leaves its reporter no time for that. Its sessions stand there as **No signal** until another container that shares its home has had a session for 10 minutes, whose reporter then says goodbye for it, else for 3 days. A container that was only paused comes back by itself.

A session that `claude agents --json` does not list is missing on the page. On Linux, `watchbill status` says so where one has run in a terminal for over a minute.

Where a server receives everything, the reporter also looks at Claude Code's own `.claude.json` in each of its rounds, and reads who is signed in where that file has changed. It sends a hash of the ids of the account and its organization, the organization's name, your display name and the plan. Your e-mail address and your tokens are never kept or sent, and a name that holds an address is left out.

A session is told under an account only where that is certain:

- It began while that account was signed in, or started the reporter itself, and nobody had signed in with another one when its status line was last drawn. Around a sign-in 15 seconds are left out on both sides, since it takes its time.
- Or its seven-day limit ends at the same time as that of such a session.
- Or this reporter has never seen a sign of a second account.

The plan usage is sent only for the account that it was fetched for.

Of each usage limit your own server gets its name, how much of it is used and when it starts again. Where the reporter knows them, it also gets what the limit is of (five hours, seven days or a month), the model that it is for, and the amounts of a budget with their currency. A limit that has started again is sent for another 24 hours.

No session, hook or draw of the status line waits for the network. Calls have 10 seconds. A server that is away is tried again after 5 seconds, then after longer and longer waits, up to 5 minutes.

**Network.** `https` is checked against the name of the address. `http` goes only to this machine and to home-network addresses. No redirect is followed, and no proxy is used. The key goes to its own server alone.

## What is kept on your machine

Everything is below `~/.claude/dev-workflows/`, which does not move with `CLAUDE_CONFIG_DIR`. The files are readable by you alone. With no server connected and the command not set up, none of this is written and nothing runs, save an answer that you give [`/project`](../commands/project.md).

| File or folder | What it holds | How long |
|---|---|---|
| `watchbill.json` | Each server's address, its API key and what it receives. | Until you disconnect the server. |
| `watchbill/status/` | For each session, all that Claude Code hands the status line, with the branch, changed lines, account, plan, usage limits with their time, and the size at which Claude compacts the conversation. | A day after it was written last; those of a running session stay, and those of a stopped container for about 7 days. |
| `watchbill/edits/` | For each session, the time and folder of each change of a file: no file's name, no content. The last 1,000 to 2,000. | A day after it was written last; those of a session that runs, or can be resumed with an open command, stay, and those of a stopped container for about 7 days. |
| `watchbill/marks/` | When a session started and ended, and what kind of failure stopped it. | A day after it was written last; those of a running session stay, and those of a stopped container for about 7 days. |
| `watchbill/state`, `watchbill/health` | The sessions and projects the reporter has seen, which Claude account was signed in when and when its limits start again, what each server has, and how it answers. No key. | A container's or Claude folder's go after 7 days with nothing written; the running one's stay until you disconnect the last server. |
| `watchbill/hints/` | For a specs repository without a name: when a command last told you so, and whether you chose *Leave it without a name* in [`/project`](../commands/project.md). | Until the last server is disconnected. |
| `watchbill/root`, `watchbill/asked/` | Where the plugin is, and when the status line last started the reporter. | Until the last server is disconnected; `root` stays. |
| `bin/watchbill` | The command, which [`/watchbill`](../commands/watchbill.md) writes. | Until you remove it. |

The snapshot in `watchbill/status/` is written at each draw once any server is connected, also where only a team's is, as long as the plugin is there, and none of it is sent to a team. A usage limit can hold amounts of money. Old files are removed by a running reporter. After you disconnect the last server, all of `watchbill/` but `root` is removed.

The reporter also keeps two lock files in `/tmp`.

## What the hooks do

[Hooks](hooks.md) describes the two: `watchbill-start` at a session's start, and `watchbill-mark`, which notes changes of files, prompts, ends and failures. Where no server is connected they do nothing, save that a set-up command has `watchbill-start` note where the plugin is.

## Variables

- `AI_MACHINE_NAME`: the machine's name on the page. Without it the reporter uses the short host name, and in a container no name at all.
- `CLAUDE_CONFIG_DIR`: a session of a config folder of its own gets a reporter of its own. The files above stay under `~/.claude/`.
