# ARD resolution (embedded — shared reference)

Given a resolved item, resolve any applicable **Architecture Requirements/Decision Document(s)** produced by
`/create-ard` and return a normalized **ARD context** — or **`none`**. Run by `/create-ard`, `/design`,
`/implement`, `/fix`, `/specify`, `/update-spec`, `/epics`, `/ready`, and `/conformance` — the commands *Consumers (informative)* below lists — so the resolution logic, the **optional/no-regression** rule, and the deviation-record
convention live in ONE place.

## Inputs

`prd` (PRD key), `epic` (or `null`), `area` (or `null`), `$SPECS_PATH`, and `folder` (or `null`): the folder of the call's deepest key — `epic`'s where it is set, else `prd`'s — passed by `/product-workflows:specify`, `/product-workflows:create-ard`, `/product-workflows:epics`, `/dev-workflows:implement` and `workflows-core:components` §3 only where it lies outside the work tree of the repository `$SPECS_PATH` stands in, the test `phase-handoff.md` §4.4's *The first missing document* makes (*A folder outside the work tree*, below).

## Resolution (most-specific first)

1. Resolve the PRD folder by calling `resolve-address <PRD>` — `Skill(skill: "workflows-core:address", args: "")` for `resolve-address`, the entry point
   `workflows-core:addressing` §3 defines. It searches every level §3 bounds and
   carries §5's legacy fallback, so this step states no matching rule of its own: a key-number match
   tolerating a stray `-`/`_` and a human-adjusted slug is exactly what §5 does, and a second copy of
   it here is the drift `workflows-core:addressing` §1 warns about. `status: absent`, or `needs-tree`, with no specs tree to look in → no ARD exists; return
   `none`. `status: misrooted` is `workflows-core:addressing` §3's hard stop and stops the run here with
   its `SPECS_PATH_INSIDE_TREE` message, and `status: misnamed` its stop with the `ADDRESS_FOLDER_NAME`
   message — never `none`, which would let the caller go on without an ARD it should have enforced.

   **This step is the only route by which that resolution reaches an ARD**, save where a caller passes
   `folder` (*A folder outside the work tree*, below). Every command *Consumers (informative)*
   below lists delegates its ARD lookup here, so none of them finds an ARD by resolving its *own* folder —
   `/implement` included, which resolves its own folder on a keyed run and still reaches an ARD
   solely by citing this file.
2. Collect candidate ARD files **inside the folder step 1 resolved**, by filename — never a path
   re-derived from the key (`workflows-core:addressing` §4):
   - **Epic-level** (`epic` set): the Epic folder's `ard.md` and any `ard-<area>.md` (the area-scoped
     file when `area` is given, else every per-area ARD) **plus** the PRD folder's own `ard.md` for
     inherited invariants.
   - **PRD-level** (`epic` null): only the PRD folder's `ard.md`.

   Collect them **in the working tree and on `<default-ref>`** — the ref `specs-repo-git.md` §3.2
   resolves for the run's preflight, which `require-on-main` reads too — listing each folder there
   with `git -C "$SPECS_PATH" -c core.quotePath=false ls-tree --name-only "<default-ref>" -- './<folder>/' 2>/dev/null`,
   `<folder>` relative to `$SPECS_PATH`: a filename above that the ref holds and the working tree
   does not is a candidate too. **A candidate is found by its name, compared as text** — `ard.md`,
   or a name that begins `ard-` and ends `.md` and is not `ard-seed.md` (the seed
   `/product-workflows:brd-intake --sort-existing` writes, never an ARD: `/product-workflows:create-ard`
   Phase 0 step 4), read off a line of that listing that is, whole,
   `<folder>/` followed by one path component, or off the working tree's listing of the folder's
   files, `(builtin cd "$SPECS_PATH" >/dev/null && find './<folder>' -mindepth 1 -maxdepth 1 -type f -print0) 2>/dev/null | LC_ALL=C sort -z | tr '\n\0' '?\n'`,
   `workflows-core:addressing` §2's listing of a folder's files, a line feed inside a name printed as `?`.
   A name of the second kind is held to `workflows-core:addressing` §2's class of a folder's name before any
   command is built from it, `require-on-main`'s and every read below among them: checked as text
   for a `'`, then handed, as one single-quoted argument, to that section's program (`Skill(skill: "workflows-core:address", args: "")` for `class`),
   in the class only where it exits 0. One outside it is no candidate and is never read,
   and the run prints, once for each, `ARD: a file of <the folder's key> named outside workflows-core:addressing §2's class is not read — entry <n> of <the default branch's | the checkout's> listing of that folder's files; rename it into that class — letters, digits and combining marks of any script and . _ @ + -, first a letter, a digit or _, no ..`,
   `<n>` its place among the lines that listing prints, counting from 1 — the checkout's where the
   working tree holds it, else the default branch's. A listing that fails — `$SPECS_PATH` no git repository, or no
   `<default-ref>`, the states `require-on-main` meets as its rows H and G — adds none. An
   ARD that reached the default branch after the run's own branch was cut is in no working-tree
   listing, so without the ref's the run would resolve `none` and never ask the gate, which stops
   there on row B′. A ref-only candidate goes through `require-on-main` like any other: row B′
   stops on it; row C's repair, where it is taken, brings the file into the working tree, and it is
   read as any found ARD is; and only row B passes it with nothing to read — the run's own branch
   deleted the file — where it is not used.
3. Parse each file's `## Architecture decisions` into `AD#N {id, binds, prevents, rule, source, file}` where
   `source` ∈ `prd | epic | area`, and `file` is the basename, whole, of the file of `ard_paths` the decision was read in — `ard.md` or `ard-<area>.md` — never a path, and never derived from the id. **A basename alone names no decision**, since an Epic folder's `ard.md` and the inherited PRD folder's each number from `[AD#1]`: `source` says which folder.
   PRD-level `AD#N` are the inherited base; Epic/area `AD#N` layer on top
   (Epic/area wins on any conflict — contradictions were already blocked by `ard-reviewer` at authoring).
   **Skip a decision carrying `**Superseded by:**` or `**Withdrawn:**`** — it binds nothing (`product-workflows`'
   `ard-format.md` § Superseding a decision), and emitting it would have consumers enforce a rule the ARD itself
   replaced or dropped. A replacement is a decision of its own and is emitted as one.
   Accept **both** `### [AD#N]:` and the legacy `### [AD-N]:`, and ALWAYS emit the `#` form in `id`. <!-- id-grammar-ok: legacy reader tolerance -->
   This resolver is a **reader**, and an ARD has no `/update-ard` to convert it the way `/update-prd`
   converts a PRD, so a dash-form ARD authored by a pre-2.53.0 install on another machine would never
   drain. Failing to parse it is silent in the worst way: the file still resolves `status: found`, but
   with an empty `invariants` list every consumer's ARD-conformance dimension is skipped exactly as if
   no ARD existed — a binding architecture document enforcing nothing, under a run that reports success.
4. From the PRD-level ARD alone — the PRD folder's `ard.md`, or, where `epic` names a `PRD-` folder (a BRD-route slice, `workflows-core:addressing` §4.1), that slice's own `ard.md`, which `/create-ard <SLICE>` writes as the slice's PRD-level ARD; on an Epic-level resolution too, since an Epic's ARD carries neither (the ARD format's `components:` rule) — read the frontmatter `components:` list into `components`, and the `## Contracts` section into `contracts`: one row per line of its interface table (`| AD | Producer | Consumers | Kind | Status | Artifact |`, the `Consumers` cell split on commas, an `Artifact` of `—` read as null) and the ids of its `### Landing order` list, in order. Accept `[AD#N]` and the legacy dash form in the `AD` column exactly as step 3 does, emitting the `#` form. This step runs on `status: found` and `unmerged` alike — `/ready` reads both. An ARD with no `components:` key yields `components: []`; one with no `## Contracts` heading yields `contracts: null`.

**A folder outside the work tree** (`folder` passed). Step 1 resolves no key, since `resolve-address` finds a folder by its key under `$SPECS_PATH` and would collect another tree's ARD, or none: the folder of the deepest key is `folder`, and, where `epic` is set, the folder `prd` names is the one directly containing `folder`, taken only where its own `key:`, read as `workflows-core:addressing` §4 reads one, is `prd` — otherwise no PRD-level file is collected. Step 2 lists those folders in the working tree alone, since no ref of that repository holds them, and puts no candidate through `require-on-main`: each file found is read as on a specs tree that is no git repository, so the status is `found` or `none`, never `unmerged`. Steps 3 and 4 run unchanged.

## Output — the ARD context, or `none`

```yaml
status: found | none | unmerged
ard_paths: [ <absolute paths of the ARD files used> ]
branch: <carrying branch> | null   # present only when status: unmerged
pr: <open pull request number> | null   # present only when status: unmerged
invariants:
  - id: AD#1
    source: prd | epic | area
    file: <basename of the ARD file that holds the decision>
    binds: <text>
    prevents: <text>
    rule: <testable statement>
guidance_summary: <short prose: the ARD's non-AD#N architecture guidance the consumer should heed>
components:          # the PRD-level ARD's `components:` (step 4), or []
  - id: <component id>
    kind: code | deploy
    paths: [ <path>, ... ]
contracts:           # the PRD-level ARD's `## Contracts` (step 4), or null
  rows:
    - ad: AD#N
      producer: <component id>
      consumers: [ <component id>, ... ]
      kind: REST | message | shared schema | shared library | generated client
      status: new | changed | exists
      artifact: <path in the producer> | null
  landing_order: [ <component id>, ... ]
```

`status: none` when no ARD file resolves (the common case — `/create-ard` is optional), and `components` is then `[]` and `contracts` `null`.

`status: unmerged` when an ARD file resolves but is **not on the specs repo's default branch** — verified by `require-on-main` (§3), executed with `Skill(skill: "workflows-core:specs-git", args: "")` for `phase-handoff require-on-main`, which runs it in a script. The gate's rows D and E find the ARD file on a plugin branch and return the carrying `branch` and any open `pr`; both are passed through to the caller.

**An ARD file no plugin branch carries is not `unmerged`.** There `require-on-main` returns row F — `on_main: absent`, with no branch to pass through — which is the state a declined handoff of a new ARD leaves, or that an ARD committed only on a branch of the person's own leaves, and it is `status: none`, exactly as `phase-handoff.md` §3.4's ARD row records it: the file is not read, and the no-regression rule below applies unchanged. Reading it as `unmerged` would stop every consumer's call but `/ready`'s, `/dev-workflows:conformance`'s one PRD-level call for a threat model and `/dev-workflows:fix`'s call at its one site (the no-regression rule below), naming no branch, in a state §3.4 lets them proceed past.

**Any other stopping state of that gate stops the caller as `unmerged` does.** `require-on-main` also stops on an ARD the default branch already carries whose working copy differs from it — §3.3's rows C′ and C″, and row C once its repair offer is declined or fails, or where none is put — which is what a declined `/create-ard` refinement of a merged ARD leaves, and what a hand edit leaves; and row B′, where the run stands on a branch of its own that lacks a change the default branch made to the ARD since that branch was cut — holding the copy it was cut with, none where the default branch added the ARD since, or its own change made without the default branch's (step 2's ref listing is what brings an added one to the gate). An untracked copy identical to the default branch's reaches none of these rows: §3.2 reads it as matching, and row A passes it. There is no status for it here and none is owed: the caller stops on that row's own §4.4 message, naming the files, save three: `/ready` records it as a readiness finding capping the verdict at `PARTIAL`, as it records `unmerged`; `/dev-workflows:conformance`'s one PRD-level call for a threat model, on a PRD with no Epic folder, leaves the model unused, says so in one line, puts no repair offer on row C — the switch and pull would move the checkout, and `<default-ref>`, under records and a model the run has already read — and continues, as it does on `unmerged` (`phase-handoff.md` §3.7's fifth caller); and `/dev-workflows:fix`'s call at its one site, made read-only for the context of its fix and its review, takes no ARD into its brief or its review, names the state under `### Assumptions & limitations`, puts no repair offer on row C — the switch and pull would move the specs repository's checkout, whose branch the preflight has already settled — and continues, as it does on `unmerged` (§3.7's sixth caller). Reading that copy as `found` would ground the run on an edit nobody landed, or on B′'s copy the default branch has superseded, or on a branch behind the default one where B′'s copy is the default branch's own, and reading it as `none` would drop a decision the default branch holds.

**`unmerged` is reachable only when an ARD file resolves.** An absent ARD is `none`, unchanged — see the no-regression rule below. This status does not make `/create-ard` a prerequisite for anything.

## No-regression rule (central)

A caller that gets `status: none` **MUST behave exactly as it did before this feature** — no prompt, no
extra phase output, no reviewer dimension. The ARD steps are strictly additive and guarded on
`status: found`.

**One stated exception: a multi-component PRD.** Where `${CLAUDE_PLUGIN_ROOT}/references/components.md` §3 finds two or more `kind: code` components — from an ARD's `components:`, or, with `none` here, from an `/epics` run's confirmed set or the targets the PRD's Epics carry — an ARD without `## Contracts`, `none` included, leaves the Epics with no contract to fit together by. So `/epics` (Phases 2.7 and 5.5) and `/implement` (Phase 1) ask whether to stop and author it first (`components.md` §6), each offering to continue without it; `/design <PRD>` and `/implement <PRD>` take a flat PRD-level specification as a requirements source rather than a unit, save by their override; and `/ready` asks nothing and caps its verdict. Continuing without the ARD proceeds exactly as `none` does here: it is still never a prerequisite. **This rule binds the ARD's steps, not another input's**: what an Epic's `target:` drives — `/specify`'s and `/design`'s narrowing to it, `/design`'s re-split question, `/implement`'s target-repository question, `/ready`'s target repositories — runs on a one-component PRD with no ARD too, because the target, not the ARD, is its input.

A caller that gets `status: unmerged` **stops**, naming the branch and any open pull request, except `/ready` — which is a read-only verifier and records it as a readiness finding capping the verdict at `PARTIAL` — and `/dev-workflows:conformance`'s one PRD-level call for a threat model, on a PRD with no Epic folder, which leaves the model unused, says so in one line and continues (`phase-handoff.md` §3.7's fifth caller), and `/dev-workflows:fix`'s call at its one site, which takes no ARD into its brief or its review, names the state under `### Assumptions & limitations` and continues (§3.7's sixth caller). For `/ready` the distinction matters: reporting a phase as complete while its ARD sits unmerged is exactly the claim `/ready` exists to check. For `/dev-workflows:conformance` the model is an optional input, and a run that makes no such call where no model stands must not stop because one does; every other `ard-resolution` call of that command stops as before. For `/dev-workflows:fix` the ARD is context alone — its brief's `## Out of scope` and its reviewer's `applicable_ard`: the fix is briefed and reviewed without it, and the report says so.

## Deviation-record convention

When an artifact must NOT honor an `AD#N`, the consumer records — in its **own** artifact, NEVER in the
ARD (role separation: the ARD is the architect's) — a line:

`- ARD deviation: [<AD#N id>] — <what deviates> — <why> — flag: architect`

and surfaces it in the run's final report. A reviewer treats a violating artifact **with** a matching
deviation record as *allowed-but-flagged* (the architect adjudicates), **without** one as a **BLOCKER**.

**A binding line of the ARD that carries no id**, such as one of its `## Stack & invariants`, is departed from in the same way and recorded in the same form, its section and opening words standing in the id's place: `- ARD deviation: [Stack & invariants: Prices are whole cents] — <what deviates> — <why> — flag: architect`. Citing the nearest `[AD#N]` instead sends the architect to a Rule nobody departed from. **No brief can name such a line, so its reader looks for it**: whoever holds an artifact against `applicable_ard`, `overlap-reader`, a reviewer or the run itself, also reads, in each file of `ard_paths`, every line under `## Stack & invariants`, and every other line outside the decisions that says what has to hold, and holds what the artifact says about the same thing against it, as against a Rule. In a live run a scope departed from such a line, and nobody had said so until a brief asked for them in so many words.

**One form, in every artifact**: a plain list line, a decision and no open question, so never a `- [ ]` item. An older
specification can hold it as a checkbox item, and every reader takes it so: `- [ ] ARD deviation: …`, or a ticked one
ending ` — adopted in Version <N>`, is the same record; any other ticked one is a departure that has ended, and records
none.

**A departure is a person's choice, never the run's.** In `/design`, `/implement`, `/specify`, `/update-spec` and `/epics`, one nobody has chosen
yet, a review's finding among them save in `/implement` (below), is put to the user, the question's own text quoting the Rule and what departs from it, and saying why, and what keeping the Rule would change:
`choices: ["Keep the Rule<recommended>", "Depart from it for the reason above — recorded for the architect<recommended>", "Depart from it for another reason — recorded for the architect (you'll be prompted for why)"]`
**The text gives the reason as the line will hold it**, in one sentence, so that the second answer needs no further question: in one live run a person was asked for the reason in plain text six times, and typed *as proposed* each time.
**The run always says which it would take, and why**: `<recommended>` is ` (Recommended — <why>)` on one of the first two and nothing on the other. It is *Keep the Rule*, save where the run itself argues for the departure, as where the Rule is too narrow for a case its author did not see: the text then says so plainly. Where keeping the Rule would reverse an answer the user gave, in this run or an earlier one, the text quotes that answer, with its place, and offers a form that keeps both where there is one, and a mark on *Keep the Rule* reads ` (Recommended — reverses your answer: <why>)`. `/workflows-core:answer-recommended` leaves both a departure and a mark in these words to the user.
**Look for such an answer before the question is put**: another command's run can have settled the departing behaviour with the user and never said that it departs from a Rule. It stands as a decision in the unit's `_session.md` or `_design-session.md`, as a proposal, a ticked question or a note in its `specification.md`, `design.md` or `epic.md`, or in the request the text comes from; a sentence that only states the behaviour is none. A session file of another run is read as `workflows-core:session-hygiene` §6's *A session file a run only looks into* says. An answer marked `(auto)` was taken by a hook and is none of the user's. Where nothing says who took it, look for it in the PRD folder's `dev-workflows/answers/`, which lists the automatic ones: one that is not there counts as theirs.
Where it is asked, only an answer that departs writes the line, with the reason it was given for; on the first, the artifact is changed to keep the Rule. A free-text answer is read onto one of the three or asked again.
A slip of text this run wrote itself is no departure anybody wants: it is corrected to keep the Rule, and the next summary the user confirms names it; a departure its writer returned as one, with a reason, is no slip.
One question stands for one departure, its text naming every place that makes it. `/implement` asks it of its plan,
before the plan's approval; once code is being written, a departure reaches the user as `code-writer`'s question or as a
plan conflict's (its Phase 3A step 1 and Phase 3B step 7), and a review's finding on one nobody chose is fixed by keeping the Rule.

## Consumers (informative)

- `/create-ard` — reads the inherited PRD-level ARD on an Epic-level run (`epic: null` maps to PRD-level-only); `AD#N` = the invariants the newly-authored Epic-level `AD#N` must not contradict; `ard-reviewer` checks non-contradiction directly against the drafted file — no separate deviation-record path.
- `/design` — Epic-level ARD = design guidance; PRD-level `AD#N` = inherited invariants; deviations → a line under `## ARD deviations` in `design.md`, a decision and no open question, so the design hands off with it.
- `/implement` — keyed runs only; `AD#N` = implementation guardrails; deviations the user chose → a line in the plan, in the Phase 5 report and in the pull request; it writes none into a document, so the report and the pull request say of one no document of the unit records that it is not on file yet, and the report's next step prints the line to add to `design.md` by hand and names `/dev-workflows:design`, which records it too. Direct mode → `none`.
- `/fix` — keyed runs only, at one site, its Phase 5's *Keyed review context*, read-only, before it writes its fix brief, for the context of its fix and its review: on `found`, `AD#N` = the invariants its brief's `## Out of scope` keeps and that are passed to `code-review` as `applicable_ard`, beside each deviation line the unit's documents on the default branch record, as `ard_deviations`. It stops on nothing — where it resolves `none`, or `unmerged` or any other stopping state of `require-on-main`, no ARD is passed, and a state another consumer would stop on is named under `### Assumptions & limitations`; on row C it puts no repair offer, since the switch and pull would move the specs repository's checkout, whose branch the preflight has already settled (`phase-handoff.md` §3.7's sixth caller). It records no deviation, which is a design decision: a fix the review finds breaking an `AD#N` Rule with no deviation recorded there (a dimension-9 `BLOCKER`) is not small, and is handed to `/implement` (its *When a fix is not small*). A keyless run makes no call.
- `/specify` and `/update-spec` — keep user stories + scope consistent with `AD#N` + scope (`/update-spec` the items it revises); deviations → a line under the spec's `Open questions` sub-heading of the stage, story or criterion concerned, and the final report.
- `/epics` — PRD-level only (`epic: null` on a re-refine run as on a draft one, `prd` the PRD folder's key either way); `AD#N` = inherited invariants the drafted Epics must respect; deviations the user chose → a `- ARD deviation: …` line in the Epic draft + the Phase 9 report and the pull request.
- `/ready` — PRD-level + Epic-level `AD#N` = inherited invariants passed to `readiness-reviewer` as `applicable_ard`; read-only — it never authors a deviation record, only checks the artifacts it reads for an existing one.
- `/conformance` — Epic-level resolution on either run — an Epic run's own, and on a PRD run each Epic's (its Phase 1 (b)); the `Rule` of each returned `AD#N` is a requirement to trace against the code, and `status: unmerged` stops the run. And one PRD-level call for a threat model, on a PRD run of a PRD with no Epic folder whose folder holds a `threat-model.md` (its Phase 1 (b)): no stopping state of `require-on-main` stops the run there — `unmerged`, like every other, leaves the model unused (both above) — and the call's Rules join the requirements only where it returns `found`. On an Epic run it also reads each `AD#N`'s `binds`, and the `components` field for its tracers (its Phase 1 (b) and Phase 2). On either run it reads each `AD#N`'s `source` and `file`, so that each decision is keyed by its folder and two ARD files' decisions of one number are told apart, and, where a threat model stands, `components` and `contracts`, for that model's component set and for which of its threats land on the unit (its Phase 1 (b)). Read-only — it never authors a deviation record.

`components` and `contracts` are read by `${CLAUDE_PLUGIN_ROOT}/references/components.md` §3 and §6, read directly by `/specify`, `/design`, `/ready` and `/conformance`, and passed on by `/epics` to `epic-writer` and `epic-reviewer`, and by `/design` to `design-reviewer` (its interface rows); a caller that reads neither field behaves exactly as it did before they existed. Each invariant's `file` is read by `/conformance` (above); a caller that reads no `file` behaves exactly as it did before the field existed.

Of the consumers listed above, `/design`, `/implement`, `/fix`, `/specify`, `/update-spec`, `/epics` and `/ready` pass the ids of `invariants` to their reviewer as `applicable_ard`, under each path of `ard_paths`, and the reviewer reads each Rule in its file; the reviewer's ARD-conformance dimension is skipped entirely when it is absent. `/create-ard` does not: it inherits PRD-level `AD#N` read-only straight into its own grill and drafting (Phase 4), and `ard-reviewer` checks non-contradiction directly against the drafted file, never via that field. `/conformance` passes them to no reviewer, since it traces each `Rule` itself.
