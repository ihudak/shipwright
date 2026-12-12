# Contributing to Shipwright

This page is for people who fork the marketplace for their own organisation.

## Forking Shipwright for an organisation

### What to change

Set `plugins/workflows-core/edition` to your fork's own label, such as `Shipwright-ACME`. The file holds one line. It changes the first segment of the status line's first line, and nothing else reads it. A missing or empty file reads as `Shipwright`.

### Keeping up with upstream

A fork that merges or rebases upstream has nothing more to do. Upstream never edits `plugins/workflows-core/edition` after creating it.

A fork that ports by copying plugin trees across must keep its own `edition` on every port, as it keeps its own `plugin.json` and `CHANGELOG.md`. Copied over, the label reads `Shipwright`, and the fork passes for the original.

### One home, one status line

One Claude home (`~/.claude`) draws one status line: the one from whichever edition last ran `/workflows-core:statusline`. Installing from another edition overwrites it.

To see the original and a fork side by side, run them in separate AI-Container groups (`AI_CONTAINER_GROUP`) or in separate homes. The behind marker (`⚠ <version> available`) is drawn only when the installed copy is the same edition's. It never compares two editions' versions.
