---
name: reference
description: Read a shared workflows-core reference by name, or one part of a reference that loads by part, and optionally execute one of its entry points.
user-invocable: false
allowed-tools: Read, Bash, Skill
---

The arguments name one reference and, optionally, one of its entry points or parts. Work from its own words, the single source of truth for the current step: never from memory, never paraphrased or summarised.

Five requests read no reference: `phase-handoff branch-check`, `phase-handoff handoff-to-main`, `phase-handoff require-on-main`, `specs-repo-git commit-artifacts` and `specs-repo-git specs-preflight`. For each, invoke `Skill(skill: "workflows-core:specs-git", args: "")`, its argument left empty, and follow that skill for the entry point the request names.

Every request on `addressing`, with a second argument or with none, and any citation of it by its file's path, reads no reference either: invoke `Skill(skill: "workflows-core:address", args: "")` the same way, for the entry point, the call or the section named.

Any other request on `phase-handoff` or `specs-repo-git`, and any citation of either by its file's path, first reads the entry-point rules, `${CLAUDE_PLUGIN_ROOT}/skills/reference/entry-files.md`, unless they are in front of you, and follows them, never reading the whole reference ahead of them.

These references load by part: `escalation-rules`, `finding-triage`, `next-phase-offer` and `session-hygiene`. There a second argument names a part, or `index`: read `${CLAUDE_PLUGIN_ROOT}/reference-parts/<the first argument>/<the second argument>.md`, which holds the part, those it needs and the reference's rule index. Where there is no such file, that is no stop: read the entry-point rules, unless they are in front of you, and follow *A second argument that names no part* there.

Every other request reads the whole reference, `${CLAUDE_PLUGIN_ROOT}/references/<the first argument>.md`: every line, in consecutive ranges from the first to the last where one read cannot hold it; a section, a range or a search alone serves none. A second argument names an entry point of it, the first word of a code span in one of the reference's headings (`open-run` in "### Entry point: `open-run`"): execute it inline. Where it names none, the request fails: report it, and stop as your command or agent stops.

**In front of you** is a text that this conversation holds word for word, from a read made in this run: a summary is not it, nor a copy that was cut, nor another part of its file. Where the text a request needs is in front of you, work from it and read nothing; where it is not, whatever removed it, or where you cannot tell, read it. To look up a rule, any read of the run serves, as for the entry-point rules. To execute an entry point, only a read of it made in the current phase does: in the command's current `##` section, the text before its first `##` heading counting as one, or, for an agent, in its dispatch. A read of the whole reference covers each of its entry points and parts, save what a part bundles from another reference; a read of a part covers it and every part the line under its title names.

**One turn.** Where this text is here already, you know the paths: make the Skill call and the request's reads in one turn — the line count of a file you read whole (`wc -l`, given a shell) and each file's first read, with the Read tool, never `cat` — and any further ranges together in one more. Then follow this text as it arrives, or as it stands here where the call brings one line in its place: a read it does not call for serves no request, one it calls for is made even so, and a request it says fails has failed, whatever was read.
