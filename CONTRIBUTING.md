# Contributing to Shipwright

This page is for people who fork the marketplace for their own organisation.

## Forking Shipwright for an organisation

### What to change

Set `plugins/workflows-core/edition` to your fork's own label, such as `Shipwright-ACME`. The file holds one line. It changes the first segment of the status line's first line, and nothing else reads it. A missing or empty file reads as `Shipwright`. The label keeps only `A-Z`, `a-z`, `0-9`, the space, `.`, `_`, `+` and `-`, and at most 40 characters: any other character, such as a `/` or an en dash, is dropped.

### Keeping up with upstream

A fork that merges or rebases upstream has nothing more to do. Upstream never edits `plugins/workflows-core/edition` after creating it.

A fork that ports by copying plugin trees across must keep its own `edition` on every port, as it keeps its own `plugin.json` and `CHANGELOG.md`. Copied over, the label reads `Shipwright`, and the fork passes for the original.

### One home, one status line

One Claude home (`~/.claude`) draws one status line: the one from whichever edition last started a session in that home or last ran `/workflows-core:statusline`. Each edition's refresh hook puts its own script in place of an unedited copy at session start, and writes the identity record; installing from another edition overwrites the copy as well.

To see the original and a fork side by side, run them in separate AI-Container groups (`AI_CONTAINER_GROUP`, the AI-Containers launcher variable that selects which dotfile tree, and so which Claude home, a container mounts) or in separate homes. The behind marker (`⚠ <version> available`) is drawn only when the installed copy is the same edition's. It never compares two editions' versions.
