---
paths:
  - "plugins/workflows-core/hooks/**"
  - "plugins/workflows-core/scripts/after-compaction.py"
  - "plugins/workflows-core/scripts/session-cost.py"
  - "plugins/workflows-core/scripts/command-namespaces.json"
---

# workflows-core — the note after a compaction

Loaded when one of `workflows-core`'s hooks, `scripts/after-compaction.py`, or one of the two files it reads commands by is read. Repo-wide rules are in `CLAUDE.md`; the plugin's facts are in `.claude/rules/workflows-core.md`.

**`after-compaction` gives a run its command's text back**, since a compaction keeps at most the start of a typed command and nothing calls one again. `scripts/after-compaction.py`'s docstring is the authority on what it reads, prints and keeps silent about; a change keeps these ([why](../../docs/maintainers/rationale.md#after-compaction)):
- **`agent_id` is tested before the transcript is opened**, and a Claude Code below `MIN_VERSION` gets no note: a subagent's event names the main session's transcript, and the note would tell the subagent that it runs its parent's command.
- **A command counts by its name in `command-namespaces.json` and by the text Claude Code loaded for it**, never by a name in a text; a path is printed only where the plugin registry or the cache holds the folder.
- **Of the transcript the note repeats one quoted line**, what the user typed. Anything more would put text somebody else wrote where Claude trusts it.
- **The note opens with its condition**: the script cannot tell a run the user stopped from one that goes on. Its words stand in one place, `WORDS`; a change to them, other than a word that keeps a sentence true, is tried on real compactions first (`docs/superpowers/to-test-on-real-project.md`).
- **An end is what the family records**: the `specs-git.py … end` call, or the run's own record with `protects: false`, the user's *Finished or abandoned*. A record started before the command was typed is an earlier run's, which comes back once the later one ends. A run that goes on after its end call says so in its run folder, by the fact `after-end` (`/product-workflows:brd-split`'s *Ground now*): the `##` heading of its own file that it goes on in, without the `## `. It counts as open in the session that owns the folder, and the note names that section and the folder. A command sets the fact last, once the folder holds what that section reads, and `close`s the folder where that section ends: one left standing keeps an ended run open for the hook.
- **It relies on the shape of a command file**: `##` headings that open *Phase* or *Step*; closing rules under one that opens *Invariants* or *Hard rules*; a second `#` heading only for a mode, whose closing rules hold in that mode alone; and `skill: "<plugin>:<name>"` in a command that calls another. The self-test holds every shipped command over 20,000 characters to the first three.
