---
name: statusline
description: Install the plugin family's multi-line status line (edition, machine, container and account; session identity, git, context bar, cost, tokens, rate limits) into your Claude Code settings. Vendors the script to a stable per-user path, backs up anything it would overwrite, and — given jq — writes the cost snapshot behind session cost reporting's status-line cross-check.
allowed-tools: Read Write Edit Bash Skill
disable-model-invocation: true
---

Install the plugin family's status line: $ARGUMENTS

`/workflows-core:statusline` installs the plugin's multi-line, truecolor status
line and wires it into your Claude Code `settings.json` (Phase 1). Given `jq` on the `PATH` it runs
with — which Phase 2 can test only in this run's shell (Phase 5) — the shipped
script also writes the per-session **cost snapshot** that enables session cost reporting's
status-line cross-check (see `${CLAUDE_PLUGIN_ROOT}/references/cost-emission.md` §5).
Installation is **idempotent** and **backs up** anything it would overwrite.
This is the only change the command makes; it changes no workflow-command
behavior.

Note: Claude Code ships its own built-in `/statusline` command (backed by the
`statusline-setup` agent), so the bare `/statusline` resolves to Claude Code's
built-in flow. This is one instance of the general rule — see *rule 6* of
`${CLAUDE_PLUGIN_ROOT}/references/next-phase-offer.md`: printed command names
are always fully qualified. Direct users to `/workflows-core:statusline`.

---

## Phase 1 — Resolve paths

**Strip the run flags first.** Execute `strip-run-flags` (`Skill(skill: "workflows-core:reference", args: "run-flags strip-run-flags")`) on `$ARGUMENTS` before anything else reads a token: it removes `--skip-costs`, `--skip-feedback` and `--enforce-model` (with any `=value`), resolves each against its environment default, and returns the `run_flags` record this run carries to its maintenance, cost and routing steps — or stops with `RUN_FLAGS_BAD_MODEL` / `RUN_FLAGS_MODEL_UNAVAILABLE` before any write. Every later step parses only what it leaves. No run flag applies to this command; `strip-run-flags` reports an explicit one as ignored. It takes no positional arguments to protect, but a stray flag must not be misread.

**Load the question rules.** Load `escalation-rules core` now, with `Skill(skill: "workflows-core:reference", args: "escalation-rules core")`, before this run asks the user anything: every question it asks follows them — two to four options, presented verbatim with the `(Recommended)` marker where one is recommended, and a selection that carries no text.

1. Source script: `${CLAUDE_PLUGIN_ROOT}/scripts/statusline-command.sh`.
2. Stable install path: `~/.claude/dev-workflows/statusline-command.sh`
   (per-user, survives plugin re-installs; the `statusline-refresh` hook keeps it
   current, Phase 3).
3. Settings file, `<settings>` below — the `settings.json` Claude Code reads, which is in the
   folder the `CLAUDE_CONFIG_DIR` variable names where it is set, and in `~/.claude` otherwise. Where that
   file is a symbolic link, as into a dotfiles repository, `<settings>` is the file it leads to,
   so that the link stays: `python3 -I -X utf8 -c 'import os; print(os.path.realpath(os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "settings.json")))'` prints it.
   Only this file moves with the variable: the plugin family's own `~/.claude/dev-workflows/`
   never does. In a command, `<settings>` stands in single quotes, each `'` it holds written `'\''`. (`run-flags`' rule that a symbolic link is not written through is about a link in
   a repository, which anyone who commits there can plant. This one is in the user's own
   configuration folder, and Phase 2 shows the file it leads to before they agree.)

## Phase 2 — Preflight & confirm

1. Read `<settings>` (treat a missing file as `{}`), and print the `statusLine` block
   it holds, if any.
2. Verify `bash` and `jq` are available (`command -v`); if `jq` is missing, do
   the Phase 4 JSON merge with `python3` instead — never hand-edit
   `settings.json` blindly — and carry `jq_missing: true` to Phase 5.
3. **Ask, before anything is written.** Show the user `<settings>` and the exact change to
   it (Phase 4's block), and ask to confirm: `choices: ["Install", "Cancel"]`. Where `jq_missing`
   is true, print this line above the choice, so it is read before the answer:
   `jq is not on your PATH — the status line reads every field Claude Code hands it with jq, so until you install jq it draws only its first line — the edition, machine and container, and an account only where a route variable names one — none of the lines below, and no cost snapshot. Install jq and the rest works from its next render, with nothing to re-run.`
   *Install* still goes ahead then: nothing about the install changes once `jq` arrives.
   On *Cancel*, or an answer that means it, say `Nothing was installed and no setting was changed.` and
   end the run there: Phases 3 to 5 do not run.

## Phase 3 — Back up & install the script

1. Where `<settings>` holds a `statusLine` block, **back the file up** to
   `<settings>.dev-workflows.bak` (do NOT overwrite an existing
   backup — suffix `-2`, `-3`, … ).
2. Where `~/.claude/dev-workflows/statusline-command.sh` already exists, back it up
   the same way (`.bak`, then `-2`, … ) before overwriting.
3. Create `~/.claude/dev-workflows/` if missing, copy the source script to the stable install path and `chmod +x` it. Verify it is
   non-empty and begins with a `#!` shebang.

Then record its fingerprint: write the SHA-256 of the installed script
(`shasum -a 256`, or `sha256sum` where that is absent) as one line to
`~/.claude/dev-workflows/statusline-command.sh.sha256`. The plugin's
`statusline-refresh` hook replaces the installed script after a plugin update — at
session start, or, where the session did not restart, when the status line itself
runs the new version's hook at its next render — only while it still matches this fingerprint, or, with none recorded, is, byte for byte, a script an earlier version
shipped — so a copy the user later edits by hand is never overwritten. Where neither tool is present, skip the
record and say in Phase 5 that the status line will not follow plugin updates.

Then write the status line's identity record by running the plugin's `statusline-refresh` hook once: `CLAUDE_PLUGIN_ROOT="${CLAUDE_PLUGIN_ROOT}" bash "${CLAUDE_PLUGIN_ROOT}/hooks/statusline-refresh.sh"`. It prints nothing and always exits 0. It writes `~/.claude/dev-workflows/statusline-identity`, from which the status line's first line reads the edition and version. Where it writes nothing, the next session start writes it.

## Phase 4 — Merge the settings block

MERGE into `<settings>` (never clobber sibling keys) so that:

```json
{
  "statusLine": {
    "type": "command",
    "command": "bash ~/.claude/dev-workflows/statusline-command.sh"
  }
}
```

Use `jq '. + {statusLine: {type:"command", command:"bash ~/.claude/dev-workflows/statusline-command.sh"}}'`
(or the `python3` `json` equivalent), writing to a temp file beside `<settings>`, first made with `cp -p` of it where it exists so that it keeps that file's permissions, and moving it over
`<settings>`, so a failed merge never truncates it. Preserve all other keys.

## Phase 5 — Report

Confirm the install path, the settings change and the file it is in, any backups created, and that the status line now follows plugin updates: after a `claude plugin update` of `workflows-core`, the status line's next render installs the new script where `jq` is on its `PATH`, else the next session start does, until the user edits the installed copy. Where
`jq_missing` is not set, tell the user the status line takes effect on the next
render / new session, and that the per-session cost snapshot behind the status-line cross-check is now
enabled — both given `jq` on the `PATH` the status line runs with, which is the
one Claude Code started with and not necessarily the one Phase 2 found `jq` on,
since this run's shell loads the user's profile. Where it is set, say neither: print Phase 2's `jq` line again, since
until `jq` is installed the status line draws only its first line and no snapshot is
written, and both work in full from the first render after it is. This command NEVER commits
and writes only under `~/.claude/dev-workflows/`, `<settings>` and its backup.
