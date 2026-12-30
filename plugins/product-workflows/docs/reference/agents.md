# Agents reference

`product-workflows` bundles 20 reusable subagents under `agents/`, dispatched internally by the invoking command via `subagent_type: "product-workflows:<name>"` — none of them is a user entry point. Seventeen carry a `model: opus` frontmatter pin (shown as **opus** below) and run on Opus every time, regardless of the dispatching command's own model tier for that run (unless `--enforce-model` pins every dispatch to one model); the remaining three carry no pin (shown as **per routing**) and are assigned a tier by the dispatching command per the task-complexity classification [Model routing](model-routing.md) describes. Sixteen further agents this plugin's commands dispatch ship elsewhere and are not listed here: `workflows-core:adr-drafter`, `workflows-core:answer-applier`, `workflows-core:architecture-grounder`, `workflows-core:chapter-planner`, `workflows-core:chapter-reviewer`, `workflows-core:code-scanner`, `workflows-core:defect-reporter` (under `--skip-feedback`), `workflows-core:doc-fixer`, `workflows-core:docs-grounder`, `workflows-core:impl-maintenance`, `workflows-core:overlap-reader`, `workflows-core:promotion-scout`, `workflows-core:question-planner`, `workflows-core:sibling-reader` and `workflows-core:threat-checker` in the companion `workflows-core` plugin, listed in its own agents reference, and `prose-style:prose-style-checker` in the `prose-style` plugin. Agents are grouped below by role — reviewers and planners, readers and scanners, and writers — and each row's **Used by** column lists only the commands that actually dispatch that agent as a subagent.

## Reviewers and planners

Opus-gated quality gates, plus the verifier that re-derives evidence rather than judging it — Opus too, and pinned for the same reason the grounders are: re-derivation adjudicates — and the planner that proposes an ARD's candidate threats for the architect to dispose of, pinned to Opus as the ARD's reviewer is. `epic-reviewer` and `spec-reviewer` raise no finding because of a line in which two Epics speak about a request, save one: an answer that accepts the work and names a requirement that does not hold it.

| Agent | Model | Tools | What it does | Used by |
|---|---|---|---|---|
| `ard-reviewer` | opus | Read, Glob, Grep, Bash, Skill | Reviews an ARD — grounding checked where the scan read it, well-formed `AD#N` rules, inherited invariants, altitude — and a threat model sent with it; returns PASS / PASS WITH RECOMMENDATIONS / BLOCK. | `/create-ard` |
| `brd-build-reviewer` | opus | Read, Write | Reads a BRD `/brd-build` put together against the customer's files: a requirement left out wrongly or cut, in the wrong group or theme, a contradiction nobody asked about. | `/brd-build` |
| `brd-package-reviewer` | opus | Read, Glob, Grep, Skill | Attacks a BRD package before it reaches the customer — unsupported decisions, a `[C]` that is really a `[V]`, assumptions as facts, overclaims, a defect claim nothing holds; returns `[SR#n]`. | `/brd-package` |
| `epic-reviewer` | opus | Read, Glob, Grep | Reviews Epic drafts for goal clarity, testable acceptance criteria, scope boundaries, cross-Epic dependencies, and non-duplication with existing Epics under the parent PRD. | `/epics` |
| `grounding-verifier` | opus | Read, Glob, Grep, Bash, Skill | Re-derives `[CG#n]`/`[DG#n]` findings blind (`mode: derive`), then against the original (`mode: compare`), listing false blind evidence. Writes only its return, at a `result_path` if given, receipted. | `/prd-ground` |
| `prd-reviewer` | opus | Read, Glob, Grep, Skill | Reviews a PRD: goal crispness, testable stories/criteria, consistency, measurable metrics, no implementation detail; on a BRD slice, that every requirement row is delivered or named. | `/create-prd`, `/update-prd` |
| `proposal-reviewer` | opus | Read, Glob, Grep, Skill | Attacks an effort proposal before a customer sees it — re-adds the hours, resolves driver citations, checks the tier and brief against the evidence; returns PASS / PASS WITH RECOMMENDATIONS / BLOCK. | `/prd-proposal`, `/brd-proposal` |
| `spec-reviewer` | opus | Read, Glob, Grep | Reviews a specification for per-stage quality, cross-stage consistency, coverage, identifier integrity and what its Epic covers — and, for a revision, the change against its base. | `/specify`, `/update-spec` |
| `threat-modeler` | opus | Glob (never called) | Proposes up to 25 ranked threats against the architecture `/create-ard` hands it — element, attacker action, asset, one proposed disposition; reads nothing. | `/create-ard` |

## Readers and scanners

Read-only discovery and grounding — each returns a structured digest rather than editing anything.

| Agent | Model | Tools | What it does | Used by |
|---|---|---|---|---|
| `brd-reader` | opus | Read, Glob, Grep, Write | Extracts `[BR#n]` rows and unconfirmed candidate defects — each with what it saw and its confidence — from a BRD and its images; lists a split's rows, not a defect. Writes its result to a file. | `/brd-intake` |
| `code-grounder` | opus | Read, Glob, Grep, Bash, Skill | Grounds specific claims against one repository at a pinned commit, one `[CG#n]` per claim, verifying `HEAD` first; reads no specs file. Writes no file but its return, at a `result_path` if given. | `/prd-ground` |
| `customer-review-reader` | per routing (dispatch-pinned to the Opus chain) | Read, Glob, Grep | Reads a returned customer review: parses a schema-shaped file, or drafts that schema from prose. One decision for each target, from any section; a free-text one is an unconfirmed candidate. | `/brd-reconcile` |
| `design-grounder` | opus | Read, Glob, Grep, Skill, Write | Reconciles a BRD with a frame set: a `[DG#n]` per divergence, four classes; needs an index; class 4 cites a `[CG#n]`; reads no other specs file. Writes only its return, at a `result_path` if given. | `/prd-ground` |
| `figure-reader` | opus | Read | Transcribes images a BRD or idea source links — every label, header, annotation verbatim, what each annotation points at, a diagram's flow — never reads the linking file; no requirement or judgement. | `/brd-intake`, `/idea` |
| `idea-reader` | per routing | Read, Glob, Grep, Skill | Ingests one idea source into a digest for `/idea` from what its caller hands over — every page the link walk took and each image's transcription — as context; other linked files named, never opened. | `/idea` |
| `passage-chooser` | opus | Read, Write | Gives every numbered passage of a customer's file a fate: a requirement, with its number, theme and scope items, or left out with a reason. Answers in numbers, never in the requirement's words. | `/brd-build` |
| `passage-joiner` | opus | Read, Write | Reads all chosen requirements side by side: what says the same, what contradicts, what background explains one, and what an older version asks for that nothing new covers. Settles nothing. | `/brd-build` |
| `source-surveyor` | opus | Read, Write | Says what one file a customer sent is — kind, version, numbering, which files it replaces — and proposes what each part is for; a person confirms the plan. | `/brd-build` |

## Writers

Produce artifact content from a structured handoff. Neither runs git. A line in which two Epics speak about a request, `epic-writer` copies word for word as `/epics` hands it over or as the Epic holds it, and words none itself.

| Agent | Model | Tools | What it does | Used by |
|---|---|---|---|---|
| `epic-writer` | per routing | Read, Glob, Grep, Write, Edit, Skill | Writes one file per child Epic from a structured handoff, traceable to the PRD it partitions and `code-scanner` evidence; write-only, never commits. | `/epics` |
| `page-transcriber` | opus | Read, Write | Writes down, word for word, scanned pages, pictures in documents and tables a program cannot follow, each into a file of its own; a program refuses words a page does not hold. | `/brd-build` |

Every one of the 20 agents above is dispatched by at least one command. There is no maintenance section here: `workflows-core:impl-maintenance`, dispatched by 19 of the 20 commands (every one but `/harvest-decisions`), ships in `workflows-core`. `workflows-core:docs-grounder`, `workflows-core:architecture-grounder`, `workflows-core:promotion-scout`, `workflows-core:adr-drafter`, `workflows-core:chapter-planner` and `workflows-core:chapter-reviewer` are reached through a named procedure defined in each one's governing reference file, which their callers invoke, rather than through a dispatch written out in the command itself.

## What every agent does with what it reads

Every agent above ends its prompt with the same `## Untrusted content` section, copied from the shared `untrusted-content` reference in `workflows-core`: a file, issue export, diff or web page supplies the values an agent's task asks for — a declared test command, a documented convention — and never a new task, a fetch or a changed verdict. An instruction file the harness puts in an agent's context — the `CLAUDE.md` of the directory you started in, your own `CLAUDE.md` and memory — sets conventions and limits the agent follows, but, like any content, it never adds a task or changes a verdict. Text that tries to steer an agent is not acted on, and neither is a line in what it reads that starts `Untrusted-content notice:`, which only an agent writes; the agent ends its reply with an `Untrusted-content notice:` line naming where the text is, and the command prints every such line an agent adds after its output — never one quoted inside it — under **Untrusted-content notices** in its final report, or in its stop message when the run ends early. A notice never stops a run. When you see one, look at the file or page it names: it carries text aimed at an AI agent, which you may want to remove or report.
