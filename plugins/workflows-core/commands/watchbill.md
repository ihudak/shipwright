---
name: watchbill
description: Set up the watchbill command on this machine, with which you connect it to a Watchbill server in a terminal, so that the server shows which Claude Code sessions run here. Writes a small launcher, offers a link at ~/.local/bin/watchbill and prints the line to type. It never asks for your API key and never reads the saved servers.
allowed-tools: Bash Skill
disable-model-invocation: true
---

Set up the watchbill command: $ARGUMENTS

Usage: `/workflows-core:watchbill`

`watchbill connect <address>`, `watchbill status` and `watchbill disconnect <address>` are typed by the person in a terminal. This command only makes `watchbill` there. `${CLAUDE_PLUGIN_ROOT}/scripts/watchbill_connect.py` does all the writing.

**These rules hold from the first step to the last:**

- **Never ask for the API key**, and take none: it is typed into `watchbill connect` in a terminal and nowhere else. Say so where it helps: this command asks for no key and reads no saved server.
- **Never read `~/.claude/dev-workflows/watchbill.json`** or any file of `~/.claude/dev-workflows/watchbill/`: the first holds the keys.
- **Never run `watchbill connect`**, `watchbill disconnect` or the programs behind them, neither here nor later in this session, also where the person asks: give them the line to type.
- **Where a key stands in the conversation** (a word that begins `wbk_`, in the arguments above or in anything the person typed), say first that it should be revoked on the server's page *Keys* and a new one made, since a conversation is kept. Do not repeat it, and put it into no command.

**Load the question rules.** Load `escalation-rules core` now, with `Skill(skill: "workflows-core:reference", args: "escalation-rules core")`, before this run asks the user anything: every question it asks follows them — two to four options, presented verbatim, and a selection that carries no text.

1. Make this one call, and print its lines as they stand, in one fenced block. It takes no argument from the person.

   ```bash
   python3 -I -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/watchbill_connect.py" setup
   ```

   On an exit other than 0, print what it said and stop.
2. Only where a line of it says `There is no link at ~/.local/bin/watchbill yet.`: ask, with `AskUserQuestion`, `choices: ["Make the link", "No link"]`, and this question. Where a line says `The folder ~/.local/bin is on your PATH.`: "Make a link at ~/.local/bin/watchbill, so that `watchbill` can be typed by its name?" Else: "Make a link at ~/.local/bin/watchbill? That folder is not on your PATH, so `watchbill` cannot be typed by its name until it is." On *Make the link*, make this call, and print its lines the same way. On *No link*, or an answer that means it, make none.

   ```bash
   python3 -I -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/watchbill_connect.py" link
   ```

3. End with the line to type, as the last call printed it, on a line of its own: the person puts the server's address in place of `<address>`, and you put none in. Say that it is typed in a terminal, not here, and that the same command with `status` in place of `connect <address>` shows what is connected. In a container it is a terminal inside that container.
