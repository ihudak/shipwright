---
name: reference
description: Read a shared workflows-core reference by name, and optionally one part of it.
---

The invocation arguments name one reference file and, optionally, one entry
point within it.

These references load by part: `alpha`. For one of these, a second argument names a part. Where there is no
such file, that is no stop: read the entry-point rules, unless they are in front of you, and follow *A second
argument that names no part* there.

The rules of `gamma` are `${CLAUDE_PLUGIN_ROOT}/skills/reference/entry-files.md`.

**In front of you** is a text that this conversation holds word for word, from a read made in this run: a
summary is not it, nor a copy that was cut, nor another part of its file.
