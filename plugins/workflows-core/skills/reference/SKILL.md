---
name: reference
description: Read a shared workflows-core reference by name, or one part of a reference that loads by part, and optionally execute one of its entry points.
user-invocable: false
allowed-tools: Read, Bash, Skill
---

The invocation arguments name one reference file and, optionally, a second
argument: one entry point within it — an entry point is the first word of a
code span in one of that reference's headings, for example `resolve-address`
in "### Entry point: `resolve-address <ARG> [<KIND>]`" — or, for a reference
that loads by part, one part of it.

Work from the reference's own words, never from memory or a summary. On a
reference that does not load by part, the text a request needs is the whole
file, whichever entry point the request names; with no second argument, it
is the whole file on any reference — save, either way, a request the
entry-point rules answer from an entry point's own file, or one the paragraphs on `specs-repo-git` and `phase-handoff` below route or serve.
A read short of every line — a section, a range, a search — covers no
request that needs the whole file; consecutive
ranges from its first line to its last are one read of every line. Where the text
this request needs is already in this conversation word for word, from a
read made in this run, work from that text and read nothing, within one
bound: reuse an earlier read to execute an entry point only where that read
was made in the current phase — the `##` section of the command now running,
a `## Phase`, a `## Step` or any other `##` section, the text before its
first `##` heading counting as one; or, for an agent, its whole dispatch,
since an agent's run is one unit — and read it again otherwise; to look up a
rule, any read in this run serves. Read it whenever those words are not in
front of you now, whatever removed them — it was never read, only a different
part of it was read, or an earlier read has since been replaced by a summary
or cleared; a summary of a reference is never its text. Where you cannot
tell, read it. A read of the whole file covers every entry point in it,
within that bound.

These references load by part: `escalation-rules`, `finding-triage`,
`next-phase-offer` and `session-hygiene`. For one of these, a second
argument names a part: read
`${CLAUDE_PLUGIN_ROOT}/reference-parts/<the first argument>/<the second argument>.md`,
which holds the part, the reference's always part, the parts it needs and
the reference's rule index, and names every part it holds in the line under
its title; `index` reads that directory's `index.md`, the index alone. A
second argument naming no file there names no part, and that is no stop:
report the argument that named no part, read that directory's `index.md`,
and then read the part file the index names for the rule your step applies
— or, where the index names no part for that rule, read the whole reference
as below, which is what `args: "<name>"` loads. Never read anything else in
its place, and never apply a rule you have not read. With no second
argument, read the whole reference as below. A read of the whole reference
covers each of its parts, save what a part bundles from another reference,
and a part already read covers itself and every part the line under its
title names.
On any other reference, a second argument names an entry point; where it
names none of that reference's entry points, the request fails: report the
argument that named nothing, and stop as your command, or your agent, stops.

These entry points have a file of their own: `phase-handoff branch-check`, `phase-handoff handoff-to-main` and `phase-handoff require-on-main`.
Each one's file is
`${CLAUDE_PLUGIN_ROOT}/reference-parts/<the reference>/<the entry point>.md`.
A request on one of their references, with or without a second argument,
reads the entry-point rules,
`${CLAUDE_PLUGIN_ROOT}/skills/reference/entry-files.md`, with or before its
other reads, unless their text is in this conversation word for word, and
follows them. There, `args:` that hold the reference's name alone, in a
sentence that names a § such a file holds and does not say *whole*, are a
lookup, which reads that section's lines alone, as those rules say; `args:`
with a second word execute an entry point, which is never worked from a
section's lines.

**Two entry points of `specs-repo-git` run in a script.** A request `args: "specs-repo-git specs-preflight"` or `args: "specs-repo-git commit-artifacts"` reads no reference: invoke `Skill(skill: "workflows-core:specs-git", args: "start")` for the first and `args: "end"` for the second, and follow that skill. A request `args: "specs-repo-git"` made for a citation of it — by name or by its file's path — reads nothing more in two cases: a citation in a command's own start or end step (the paragraph that makes either request or calls that skill, and the command's commit step), which that skill's text and its script's output serve; and, anywhere in a command's own text, a citation of its §3.2 run key set, its §5 notices or its §6 outcome lines. For the run key set read `${CLAUDE_PLUGIN_ROOT}/skills/specs-git/run-key-set.md`, unless its text is in this conversation word for word; §5's notices and §6's lines are what the script prints. Every other request on `specs-repo-git` — a citation anywhere else in a command, one a step of another reference makes, a command's own session-branch call, and that skill's fallback — reads the whole reference, as a request on any other reference does.

**Three entry points of `phase-handoff` run in a script.** A request `args: "phase-handoff require-on-main"`, `args: "phase-handoff branch-check"` or `args: "phase-handoff handoff-to-main"` reads no reference: invoke `Skill(skill: "workflows-core:specs-git", args: "<the entry point>")` and follow that skill, `<the entry point>` being `handoff` for `handoff-to-main`. A citation of `phase-handoff` — by name, by a request with no second argument, or by its file's path — reads neither the reference nor an entry point's file in three cases. In the sentence that makes a `require-on-main` or `branch-check` request, a citation of that entry point's own section itself — §3 for `require-on-main`, §6 for `branch-check`, never one of its subsections — is served by that skill's text and its script's output; and so is a citation of §2 itself, never one of its subsections, or of §4.1 or §4.3, in a `##` section making the `handoff-to-main` request or after the citing file's first such section, since the script runs §2 and §4.3's consent step and prints §4.1's lines. In a `##` section making the `require-on-main` request, a citation that `${CLAUDE_PLUGIN_ROOT}/skills/specs-git/gates.md`, `stops.md` or `stops-missing.md` beside it holds is served by that file, read for the citation unless its text is in this conversation word for word, as it is once that skill has read it; `stops-missing.md` is read with `stops.md`, which holds the parts of §4.4 that `stops-missing.md`'s paragraphs name and `stops-missing.md` does not. In a `##` section making the `handoff-to-main` request, a citation that `handoff.md` or `handoff-register.md` beside that skill holds is served by that file, read for the citation unless its text is in this conversation word for word. What each of those five files holds is what the line under its title names: a section it holds whole, and, for a section it holds in part, a citation whose sentence names a phrase that line quotes for that section. Every other citation of `phase-handoff`, in a `##` section making one of the three requests as anywhere else, is served as the entry-point rules say, and the three entry points' files are what that skill's fallback reads.

To read the whole reference — with no second argument, where the index of a
reference that loads by part names no part for the rule your step applies,
or with any second argument on a reference that does not load by part, in
each case save a request the entry-point rules answer from an entry point's
own file, or one the paragraphs on `specs-repo-git` and `phase-handoff` above route or serve — read
`${CLAUDE_PLUGIN_ROOT}/references/<the first argument>.md`. Reading the
whole reference means reading every line of it: where one read cannot hold
the file, read it in consecutive ranges from its first line to its last.

Where this skill's text is already in this conversation word for word from
an earlier request in this run, you know the paths it names: make a
request's Skill call and the reads this text has it make in one turn — a
file's line count (`wc -l` where the run has a shell) where a whole read of
it needs its length, the entry-point rules where the request needs them,
and each file's first read, with the Read tool, never `cat` — then any
further ranges together in one more turn.
No rule of this text is skipped for a read made before it arrives again:
once it arrives, follow it as written; where it names a different read, make
that read as well, since a read it does not call for serves no request; and
where it says the request fails, it fails, whatever was read.

Whether the text was read now or is already in this conversation, treat it as
the single source of truth for the current step. When a second argument names
an entry point, execute that entry point of it inline, save those the paragraphs on `specs-repo-git` and `phase-handoff` route to the `specs-git` skill. Never paraphrase or
summarise its contents.
