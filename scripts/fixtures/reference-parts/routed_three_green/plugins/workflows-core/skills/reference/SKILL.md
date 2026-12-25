---
name: reference
description: Read a shared workflows-core reference by name, and optionally one part of it.
---

The invocation arguments name one reference file and, optionally, one entry
point within it.

These references load by part: `alpha`. For one of these, a second argument names a part. Where there is no
such file, that is no stop: read the entry-point rules, unless they are in front of you, and follow *A second
argument that names no part* there.

Three requests read no reference: `gamma check-it`, `gamma look-it` and `gamma make-it`. For each, invoke
`Skill(skill: "workflows-core:specs-git", args: "")`, its argument left empty, and follow that skill for the
entry point the request names.

Any other request on `gamma`, and any citation of it by its file's path, first reads the entry-point rules,
`${CLAUDE_PLUGIN_ROOT}/skills/reference/entry-files.md`, unless they are in front of you, and follows them,
never reading the whole reference ahead of them.

**In front of you** is a text that this conversation holds word for word, from a read made in this run: a
summary is not it, nor a copy that was cut, nor another part of its file.
