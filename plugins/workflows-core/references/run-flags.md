# Run Flags — Shared Reference

Single source of truth for the three run flags every applicable command accepts, `--checks-first`, which two commands have (§1), their environment defaults, the model aliases, the `run_flags` record, the skipped-cost path, where a run's temporary files go (§7), `$WORKFLOWS_FABLE_ESCALATION`, the setting `/implement` alone reads, which is no run flag (§8), and how a value somebody else chose goes into a command (§9). Read through the loader; commands execute `strip-run-flags` in Phase 0 and `skip-cost` in their cost phase.

## 1. The flags

| Flag | Env default | Values |
|---|---|---|
| `--skip-costs` | `$WORKFLOWS_SKIP_COSTS` | bare = `true`; `--skip-costs=true\|false` |
| `--skip-feedback` | `$WORKFLOWS_SKIP_FEEDBACK` | bare = `true`; `--skip-feedback=true\|false` |
| `--enforce-model=<m>` | `$WORKFLOWS_ENFORCE_MODEL` | alias, full model id, or `routing` |

**A fourth, `--checks-first`, is `/dev-workflows:implement`'s and `/dev-workflows:fix`'s alone**, its default `$WORKFLOWS_CHECKS_FIRST`, its values a boolean flag's. It moves the checks those two make after their review — the lint, the build, the type-check and the tests, with the fixes of what fails — ahead of it, and has them made again after it only where the review changed a file (`dev-workflows:bug-diagnosis`, *When a run may happen*). It is the user's own word that a change may run before anybody has reviewed it, so no command sets it or offers it. Where the other three are counted, as on a command's page, it is not among them.

**Precedence: flag > env > off.** A flag given on the command line always wins over the corresponding environment variable, and an unset flag with an unset environment variable resolves to off (`skip_costs: false`, `skip_feedback: false`, `checks_first: false`, `enforced_model: null`).

**Boolean flags (`--skip-costs`, `--skip-feedback`, `--checks-first`), stated explicitly because nothing elsewhere in the family parses a flag this way:** the bare form (`--skip-costs`, no `=`) resolves to `true`; `--skip-costs=false` resolves to `false`, with `false` matched case-insensitively (`--skip-costs=False` and `--skip-costs=FALSE` are `false` too); any other `=value` (`--skip-costs=1`, `--skip-costs=yes`, `--skip-costs=anything-else`) resolves to `true`. The same three cases apply to `--skip-feedback` and `--checks-first`.

**Env booleans** (`$WORKFLOWS_SKIP_COSTS`, `$WORKFLOWS_SKIP_FEEDBACK`, `$WORKFLOWS_CHECKS_FIRST`): `1`, `true` or `yes`, matched case-insensitively, resolve to on; every other value, and an unset variable, resolves to off.

**A set-but-empty environment variable is unset.** `WORKFLOWS_ENFORCE_MODEL=""` (or `export WORKFLOWS_ENFORCE_MODEL=`) is treated exactly as if the variable were not set at all — source `default`, no enforcement, never a missing-value `RUN_FLAGS_BAD_MODEL` — and the same holds for an empty `$WORKFLOWS_SKIP_COSTS`, `$WORKFLOWS_SKIP_FEEDBACK` or `$WORKFLOWS_CHECKS_FIRST`, which would have resolved off anyway.

**`--enforce-model` takes two equivalent forms:** `--enforce-model=<value>`, and the two-token pair `--enforce-model <value>` (a plain space, not `=`) — §3 strips either and resolves them identically. **The pair form always consumes the very next token as its value, whatever that token looks like** — so `/implement --enforce-model PROJ-12` treats `PROJ-12` as the requested model, never as a positional argument, and the run stops `RUN_FLAGS_BAD_MODEL` once `PROJ-12` fails every form in §2's table. A bare trailing `--enforce-model` with no token after it, and `--enforce-model=` with nothing after the `=`, are both a missing value; each stops `RUN_FLAGS_BAD_MODEL` — but, per §3's applicability step, only once `--enforce-model` is confirmed to apply to the running command, exactly like every other malformed or unreachable value. `--enforce-model=routing`, `$WORKFLOWS_ENFORCE_MODEL=routing`, and an unset flag with an unset environment variable all resolve to no enforcement (`enforced_model: null`); `routing` is matched case-insensitively (`Routing`, `ROUTING`).

**Flags may appear anywhere in the argument list** — before, after, or interleaved with a command's own positional arguments and other flags — except inside the prose of a free-text command (§3 step 1).

## 2. Model aliases

| Alias form | Resolves to |
|---|---|
| `opus` | the highest reachable model in `classification.md` §2 (the Opus rows only), where the model parameter accepts ids; see Reachability below |
| `sonnet` | the highest reachable model in `classification.md` §2.1, where the model parameter accepts ids; see Reachability below |
| `haiku` | the highest reachable model in the Haiku rows below, where the model parameter accepts ids; see Reachability below |
| `fable` | the reachable `claude-fable-…` id highest by version number — no `classification.md` chain names one — where the model parameter accepts ids; see Reachability below |
| `<family><major>` | `claude-<family>-<major>` |
| `<family><major>.<minor>` | `claude-<family>-<major>-<minor>` |
| `claude-…` | itself, unchanged |

`family` ∈ `opus | sonnet | haiku | fable`. The six alias rows (every row but `claude-…`) are matched case-insensitively — `Opus`, `SONNET`, `Opus4.6` resolve exactly as their lowercase forms — and a `claude-…` id is taken as written. Anything else given to `--enforce-model` or `$WORKFLOWS_ENFORCE_MODEL` — a form matching none of the seven rows above — stops the run with `RUN_FLAGS_BAD_MODEL`, naming the rejected value verbatim (or `(missing)` where there was none) together with its source — `(from --enforce-model)` for an explicit flag, `(from WORKFLOWS_ENFORCE_MODEL)` for the environment default (§3 step 2) — and listing these seven accepted forms. **Where the rejected value is itself a run-flag token the pair form consumed (§1)** — `--skip-costs`, `--skip-feedback`, `--checks-first` or `--enforce-model`, with or without an `=value` — the message also says so, in these words: `--enforce-model took '<token>' as its value; write --enforce-model=<model>, or put <token> before it`, so a user who wrote `--enforce-model --skip-costs` sees why the run stopped.

**The Haiku rows**, newest first — what the `haiku` alias resolves against, and what Reachability below reads for a Haiku value. No `classification.md` chain names Haiku (`defect-reporter` runs on `classification.md` §2.1), so these rows serve an enforced Haiku value only, and wherever this file speaks of a family's chain or its newest chain row, these rows are Haiku's:

1. `claude-haiku-5-5`
2. `claude-haiku-4-5`

**Reachability** is read exactly the way `classification.md` §2 already reads it — from the Agent tool's `model` parameter documentation, never assumed — and what it can prove depends on what that parameter enumerates.

- **Where the parameter accepts model ids**, a resolved id that is not reachable in the current environment stops the run with `RUN_FLAGS_MODEL_UNAVAILABLE`, naming the resolved id with the same source tag — `(from --enforce-model)` or `(from WORKFLOWS_ENFORCE_MODEL)` — and the models of that family that are reachable. For a bare `fable`, which has no chain to resolve against, a parameter listing no `claude-fable-…` id stops it the same way, naming `fable` with the source tag and saying no Fable model is reachable.
- **Where the parameter enumerates only family names** (`opus`, `sonnet`, `haiku`, `fable` — `classification.md` §2's *family-only harness*, which Claude Code's Agent tool is today), no id is ever listed, so reachability is decided per family and the harness picks the version:
  - **A bare family alias** (`opus`, `sonnet`, `haiku`, `fable`) is reachable iff its family is listed, and resolves to the family itself — `run_flags.enforced_model` records `opus`, not an id — and every dispatch passes it unchanged. A family the parameter does not list stops `RUN_FLAGS_MODEL_UNAVAILABLE`, naming the family with the source tag and listing the families the parameter does enumerate.
  - **A version-specific form** (`opus5.6`, `claude-opus-5-6`, …) is honoured only where the harness can select exactly it, which a family-only harness can do only for the version its family name most plausibly selects: the value is accepted **iff its resolved id is the first (newest) row of its family's chain** — `classification.md` §2's Opus rows for `opus`, §2.1 for `sonnet`, the Haiku rows above for `haiku` — and its family is listed. `run_flags.enforced_model` then records the resolved id (the record of intent), and every dispatch passes the family name (`classification.md` §5's dispatch form). `fable` has no chain, here or in `classification.md`, so no version-specific Fable form is accepted in a family-only harness.
  - **Any other version-specific form** — an older row (`opus5` → `claude-opus-5`), an id on no chain, or a Fable id — stops `RUN_FLAGS_MODEL_UNAVAILABLE`, not because the model is unreachable but because it cannot be selected exactly in this harness: the message names the resolved id with the same source tag and says, in these words, `this harness selects models by family only; use --enforce-model=<family>` (the resolved id's own family; for a `claude-…` id naming none of the four families, the message lists the families the parameter enumerates instead), since only the bare family can be honoured there.

What each dispatch was actually passed, and where it differs from the value requested, is what §6's `Model routing:` line reports.

**Both stops — and every validation in this section, save the unpriced-id warning's one reach beyond `--enforce-model` (below) — apply only to an `--enforce-model` (or `$WORKFLOWS_ENFORCE_MODEL`) that §3's applicability step has already found applicable to the running command.** An inapplicable one — an explicit flag on a command outside its set, or an env default anywhere outside its set — is never parsed against this table, never reachability-checked, and never stopped on; §3 disposes of it first, before this section is ever reached for it.

**Both stops happen in Phase 0, before `specs-preflight` and before any write, and emit no feedback entry** — a bad or unreachable model name is a defect in the user's own invocation, not a gap in the plugin.

**Unpriced reachable id.** The price table is the first of `$DEV_WORKFLOWS_COST_PRICES` (a path) and the bundled `${CLAUDE_PLUGIN_ROOT}/references/cost-prices.yaml` that is a readable file, and an id is priced when its `models:` map carries a key equal to the id or, failing that, a key the id starts with, where the id does not continue, right after that key, with a digit or with `-` and a version of one to three digits — `claude-opus-5-7` is not priced by `claude-opus-5` (the longest such key wins) — stated here so neither Phase 0 nor `/implement`, pricing its Fable escalation, loads `cost-emission.md` to make this check. A reachable id that resolves but carries no such key does not stop the run: print one warning line, `⚠ <id> is unpriced in cost-prices.yaml — its cost will be recorded as null`, and continue. The check prices the resolved id; for a bare family alias resolved in a family-only harness, which records no id, it prices that family's newest chain row (`claude-opus-5-6`, `claude-sonnet-5-6`, and `claude-haiku-5-5`, the first of the Haiku rows above) — and `fable`, which no chain names, counts as priced when the table carries any key beginning `claude-fable-`, the warning naming `<id>` as `fable` where it carries none. Like the two stops above, this warning is reached for `--enforce-model` only where it is applicable and enforces a model — an inapplicable `--enforce-model` never resolves far enough to trigger it. Beyond `--enforce-model`, it is reached for one value alone: the Fable value `/implement`'s escalation takes (§8), which `/implement` prices the same way.

## 3. `strip-run-flags` entry point

1. **Strip the tokens, capturing whatever raw value each carries without judging it yet.** Remove every token matching `^--skip-costs(=.*)?$`, `^--skip-feedback(=.*)?$` or `^--checks-first(=.*)?$` (§1's boolean grammar reads whatever followed the `=`, if anything, once the later steps reach it). For `--enforce-model`, remove whichever of these is present: a token matching `^--enforce-model=(.*)$` (the captured group is the raw value, possibly empty), or the bare token `--enforce-model` together with the single token immediately following it, consumed as a pair regardless of what that following token looks like (§1) — and where a bare trailing `--enforce-model` has no token after it at all, remove just that one token, carrying no value forward. None of this — including a missing or empty value — is judged yet; that is step 4's job, and only for a flag step 3 has found applicable.

   **Free-text commands strip run flags only outside the prose span.** A **free-text command** is one whose own body says (part of) its argument is prose kept verbatim rather than parsed into further positional arguments — tested exactly as step 3 below tests applicability: against the *running command's own body*, already in the executing agent's context, never by grep. Today's members are `/feedback`, `/prompt`, `/prompt-brainstorm`, `/prompt-grill-me`, `/implement`, `/fix`, `/idea`, `/brd-split`, `/brd-build`, `/update-spec`, `/diagnose-session`, `/document` (direct mode only — its keyed mode is an ordinary address command and carries no prose span at all) — stated here as today's members, never as the definition. A maintainer re-deriving the set from outside a live run greps for the tell instead — `grep -ln "verbatim" plugins/*/commands/*.md`, then reads each hit's own argument-parsing step, since a "verbatim" mention elsewhere in a command's body (a quotation preserved for a report, a customer's or a reviewer's own words recorded as such) does not make that command a member — kept here as that recipe and nothing more, never as the runtime test.

   For a free-text command, the **prose span** begins at the first token the command's own parse does not recognize as one of: a run flag (with its value), this command's own flag (with its value), its key/address, or — for `/implement` only — an `@path` token. For `/implement`, `/feedback`, `/prompt`, `/prompt-brainstorm`, `/prompt-grill-me`, this test runs from the very start of `$ARGUMENTS`, consuming any mix of run flags and, **for `/implement` only**, all three of its own `--no-commit`, an address/key, or an `@path` token — none of those three apply to the other four commands, so a note or corrective request that happens to start with a key-shaped word is still ordinary prose for `/feedback`, `/prompt`, `/prompt-brainstorm` and `/prompt-grill-me` — in whatever order the recognized tokens appear, until the first token matching none of them (for the running command) is reached; that token, and everything from it onward, is the candidate prose. For `/brd-build`, the leading region is any mix of run flags, its key and its `@<path>` tokens, a quoted one whole; what follows, quoted or not, says what the files are. For `/idea` and `/brd-split`, the leading region runs **up to and including the key/address**: any flag found before the key (a run flag or one of the command's own) is part of this region; the run flags among them are stripped, the command's own are left for its own parse — and the region ends at the key; nothing *after* the key extends it further, so a flag-shaped token — a run flag, or, for `/idea`, one of its own (`--deep`, `--no-docs`, `--docs <value>`, `--ground-code`) — sitting immediately after the key is candidate prose too, unless the trailing rule below reaches back far enough to claim it. For `/document`, this test is what decides which of its two modes' rules apply, rather than waiting on the command's own Mode detection to decide first: after the leading run of run-flag tokens is consumed, the next token is tested with `workflows-core:addressing` §1's `read-key` — a bare key, one behind its folder's kind prefix, or its folder's whole name — and against `@<path>` naming a folder in the specs tree. A hit is this command's key/address — its keyed mode is not free-text at all, so an ordinary strip applies: run flags removed wherever they appear, the address left untouched. A miss puts the run on the free-text rule, exactly as for `/feedback`: the leading region is a single `@<path>` token where the stripped argument opens with one and it is not such a folder — direct mode's own file argument (its Phase 0 step 1) — otherwise nothing of the command's own, and the prose span begins there. The command's own Mode detection then re-reads the stripped result to make its own, authoritative keyed/direct call; it never runs before this test, and this test never waits on it — the order removes the circularity a reader could otherwise construct between the two. For `/diagnose-session`, the leading region is the leading run of run-flag tokens and then, where the next token is its session — a path ending in `.jsonl`, whether or not it names a file, or a token shaped like a session id (its Phase 0 step 1) — that one token; the prose span begins after it. For `/fix`, the leading region is any mix of run flags, its own `--no-commit` and its own `--ticket` with its value, and then, where the next token is its key or an `@<file>`, that one token; the prose span begins after it.

   Separately, for every free-text command, the **trailing run** is the longest suffix of `$ARGUMENTS` that parses **left to right** as complete tokens of the running command's own recognized grammar — its own flags (with value) and run flags (with value) alike, plus, **for `/implement` only**, an `@path` token. The pair form (`--enforce-model <value>`, and `/idea`'s `--docs <value>`) consumes its very next token as one unit, whatever that token looks like (§1) — so a trailing `--enforce-model opus` counts as one unit inside the run, and a trailing `… --enforce-model --skip-costs` takes `--skip-costs` as `--enforce-model`'s value, not as a second flag, exactly as the leading strip already reads it. For `/implement`, an `@path` token found in the trailing run is left in place there exactly like its own flags are, symmetric with the leading region: `/implement fix x --skip-costs @a.md` strips `--skip-costs` out of the 2-token trailing run `--skip-costs @a.md`, leaving `@a.md` for implement's own `@path` classification and `fix x` as the prompt. Where the candidate prose found above is itself all trailing run — nothing separating the end of the leading region from a run of complete flag/`@path` tokens — the trailing run consumes the whole of it, and no prose remains.

   Strip only the **run-flag** tokens found before the prose span begins, or inside the trailing run; the command's own flags found in either place are left untouched, for that command's own later parse to remove. Every token inside the prose span that is not part of the trailing run is prose, kept verbatim even where it is a flag name — because it is neither before the prose span begins nor part of the trailing run, nothing in this step strips it.

   **The costs, stated plainly:** prose that genuinely ends in a flag name loses it to the trailing-run strip — and where that flag is `--enforce-model`, the word before it is lost too, consumed as its value before either word is judged. Because the trailing run is the *longest* parsing suffix, this can reach much further back than the prose's last word or two: a flag name written anywhere in the prose, followed by exactly one plain word and then a genuine trailing flag, pulls the whole tail from that flag name onward into the run — `/implement fix the --enforce-model flag --skip-costs` reads `flag` as `--enforce-model`'s value and `--skip-costs` as a second flag inside that same trailing run, stopping the run with `RUN_FLAGS_BAD_MODEL` with only `fix the` surviving as prompt, well short of the prose's actual last word. This happens even where the trailing flag does not apply to the running command at all: step 1 strips by pattern alone, before step 3 ever tests applicability, so an inapplicable trailing token is still removed from the text and reported `Run flags: --<flag> does not apply to /<command> — ignored`, rather than surviving as prose. There is no placement that fully avoids this; keeping a flag name away from the prose's end, and never followed there by a single word and then a real flag, avoids the cases above.
2. **Determine each flag's raw source, per §1's precedence, resolving nothing yet.** For each of the four flags: `flag` when step 1 found an explicit token for it (whatever raw value it carried, including none/empty for `--enforce-model`); else `env` when the corresponding environment variable (§1's table) is set to a non-empty value (whatever that value is — an empty one counts as unset, §1); else `default` (neither present). This step only records *where* a value would come from.
3. **Applicability — resolved before anything is validated.** Test each flag against the *running command's own body*, already in the executing agent's context, never by shelling out: a `grep -l … plugins/*/commands/*.md` does not resolve at runtime, since the agent's cwd is the user's project and the installed plugin tree lives under `~/.claude/plugins/cache/`, not under a repo-relative `plugins/` path. The runtime test, per flag: `--skip-feedback` applies iff the running command's own body cites `workflows-core:impl-maintenance`; `--skip-costs` applies iff the running command's own body calls `emit-cost`, or the running command is `/prompt-brainstorm` or `/prompt-grill-me`; `--enforce-model` applies iff the running command's own body invokes `workflows-core:model-routing`; `--checks-first` applies iff the running command's own body reads `run_flags.checks_first`. A maintainer re-deriving these four sets from outside a live run — never the running command itself, which already has its own body in context — uses the four `grep` recipes instead, kept here as **that recipe and nothing more**, never as the runtime test: `--skip-feedback`'s set is `grep -l 'workflows-core:impl-maintenance' plugins/*/commands/*.md`; `--skip-costs`'s set is `grep -l 'emit-cost' plugins/*/commands/*.md` plus `prompt-brainstorm.md` and `prompt-grill-me.md`; `--enforce-model`'s set is `grep -l 'workflows-core:model-routing' plugins/*/commands/*.md`; `--checks-first`'s set is `grep -l 'run_flags.checks_first' plugins/*/commands/*.md`. A flag given **explicitly** to a command whose own body fails its test prints `Run flags: --<flag> does not apply to /<command> — ignored` and resolves to that flag's default for this run, **unvalidated** — step 4 never looks at its raw value at all, so a malformed or unreachable one on an inapplicable command stops nothing. An env default whose flag fails its test is silently treated as unset — no notice, same unvalidated default resolution — so an environment default never stops, warns on or alters a command it does not apply to: `$WORKFLOWS_ENFORCE_MODEL` set to a value that would stop an applicable command is ignored by a command outside the `--enforce-model` set, and `/docs-serve`, `/statusline`, `/after-merge` and `/harvest-decisions`, which are in none of the four sets, run exactly as if no run-flag variable were set. Only a flag that passes its test proceeds to step 4 at all.
4. **Resolve every flag step 3 found applicable, and only those.** `skip_costs`, `skip_feedback` and `checks_first` resolve per §1's boolean grammar. `enforce_model` resolves per §2's alias table and reachability check: a missing or empty value (step 1) or a value matching none of §2's seven forms stops `RUN_FLAGS_BAD_MODEL`; a resolved-but-unreachable id — or, in a family-only harness, an unlisted family, or a version-specific form that is not its family's newest chain row and so cannot be selected exactly in this harness (§2) — stops `RUN_FLAGS_MODEL_UNAVAILABLE`; a resolved, reachable value that §2's price check finds absent from `cost-prices.yaml` prints §2's unpriced-model warning and continues. A flag step 3 found inapplicable never reaches this step — its record value (step 5) is simply the default, whatever step 2 found.
5. **Build the record:**
   ```yaml
   run_flags:
     skip_costs: <bool>
     skip_feedback: <bool>
     checks_first: <bool>
     enforced_model: <id|family>|null   # a family only for a bare alias in a family-only harness (§2)
     requested: <raw --enforce-model value as written>|null   # null where enforced_model is null
     source:
       skip_costs: flag|env|default
       skip_feedback: flag|env|default
       checks_first: flag|env|default
       enforce_model: flag|env|default
   ```
   For a flag step 3 found inapplicable, its `source` here is always `default`, whatever step 2 determined — the explicit-vs-env distinction only matters for a flag that actually applied, since an inapplicable one never produced a resolved, non-default value to attribute.
6. **Report when non-default.** When any of `skip_costs`, `skip_feedback`, `checks_first` or `enforced_model` is non-default, print one line: `Run flags: skip-costs=<on|off>(<source>) skip-feedback=<on|off>(<source>) enforce-model=<id|routing>(<source>)`, ending ` checks-first=on(<source>)` where that one is on, and where `<id>` is rendered exactly as §6 renders the `Model routing: bypassed` line's `<id>` — from `enforced_model` and `requested` — so the two lines never show different values for one flag. When all four are default, print nothing here.
7. **Report an orchestrator/session-model mismatch.** When `enforced_model` is set and differs from the model the orchestrator is itself running under, print `Run flags: orchestrator runs on <session-model>; relaunch after /model <alias> to enforce it there too`, and continue the run unchanged. `<alias>` is the family alias `opus`, `sonnet` or `haiku` **only when the enforced id is exactly what that alias resolves to** in §2's table here (the highest reachable model of that family), since `/model <family>` selects the newest model of the family and not an older one; for any other enforced id — an older version such as `claude-opus-4-6`, or any `fable` id, which is not a verified `/model` alias — print the full id instead, as `relaunch with <full id> selected via /model to enforce it there too`. **In a family-only harness (§2)** the enforced value is a family, or a version-specific id §2 accepted only because it is its family's newest chain row — so it "differs" from the session model exactly when the session model is not of that family, and `<alias>` is that family's name; a `fable` value, which is not a verified `/model` alias, prints `relaunch with a Fable model selected via /model to enforce it there too` instead.

Return `run_flags` and the stripped argument string — every later parsing step in the command reads only what this entry point leaves behind.

## 4. Skip-feedback

Under `run_flags.skip_feedback`, the command's maintenance phase dispatches `workflows-core:defect-reporter` in place of `impl-maintenance`, with the same compact session handoff `impl-maintenance` would have received, its `Plugin root:` among it (the dispatching command's own `${CLAUDE_PLUGIN_ROOT}`, which `defect-reporter` searches for the command's, reference's, or agent's file a candidate names — its own `${CLAUDE_PLUGIN_ROOT}` reaches only `workflows-core`'s own installed files, never a sibling plugin's), on `model: run_flags.enforced_model` when it is set, else the `classification.md` §2.1 Sonnet chain, the tier `impl-maintenance` runs on — either passed in `classification.md` §5's dispatch form. When `defect-reporter` returns at least one defect, persist them with `feedback-emission`'s `emit-bugs` entry point (`Skill(skill: "workflows-core:reference", args: "feedback-emission emit-bugs")`) in place of `emit-auto`; when it returns none, load `feedback-emission` not at all, save for the check the next sentence names. On a run that keeps a run folder, a maintenance report an earlier session saved is read only where it is of the kind this flag calls for — `defect-reporter`'s under it, `impl-maintenance`'s without it — and is otherwise dispatched again, or the feedback that session wrote reported, as `feedback-emission`'s *The report's kind* (under `emit-auto`'s *Guarded*) says, the caller loading `feedback-emission` for that check. `emit-block` (capture-at-block) is unaffected by the flag and fires exactly as it would without it. **What the user loses under this flag: the in-session Lessons Learned report** — `defect-reporter` returns defects only, never workflow advice, agent/skill suggestions, or target-project tooling notes.

## 5. `skip-cost` entry point

1. **Resolve session artifacts** exactly as `cost-emission.md` §1 names them — restated here, in full, because this path must never load `cost-emission.md`. Read `~/.claude/projects/` below as `projects/` in Claude Code's own folder, the one the `CLAUDE_CONFIG_DIR` variable names where it is set; the family's `~/.claude/dev-workflows/` never moves with it:
   - **`<cwd-slug>`** — the absolute `cwd` with every character outside `[A-Za-z0-9]` replaced by `-`; where no directory of that name exists, the one under `~/.claude/projects/` whose transcripts' `cwd` field equals the absolute `cwd`.
   - **The session's own** — where `printenv CLAUDE_CODE_SESSION_ID` prints an id and a `<that id>.jsonl` stands in a directory under `~/.claude/projects/`, that file is the main transcript, whatever it holds, and that id `session_id`. The next bullet is for a session that has no such variable, or no such file.
   - **Main transcript** — the newest `*.jsonl` directly under `~/.claude/projects/<cwd-slug>/` **holding this run's own invocation as its newest such record** — the invocation being the `<command-name>` record of the command now running with its arguments, or, for a command started through the Skill tool, the `Skill` `tool_use` whose `input.skill` names it with the same `input.args`; among the files holding one, the file whose matching record has the newest `timestamp`, never simply the newest file, which may be another session's in the same directory; its basename minus `.jsonl` is `session_id`. Where no file holds it, print `cost checkpoint not advanced — no transcript holds this run's invocation`, skip steps 2 and 3, and go on to step 4.
   - **Subagents dir** — `~/.claude/projects/<cwd-slug>/<session_id>/subagents/` (holding a `Workflow` run's agents under its `workflows/<run-id>/`).
2. **Advance the checkpoint, and nothing else:**
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/session-cost.py" \
     --transcript <main transcript> --subagents-dir <subagents dir> \
     --checkpoint ~/.claude/dev-workflows/cost-state/<session_id>.json \
     --snapshot ~/.claude/dev-workflows/cost-snapshots/<session_id>.json \
     --now-ts <current UTC ISO8601> --advance-only
   ```
   `${CLAUDE_PLUGIN_ROOT}` here resolves to `workflows-core`, which ships `session-cost.py` — correct, since this reference is read through the loader skill regardless of which plugin's command is running.
3. **Drop any deferred claim.** If `~/.claude/dev-workflows/cost-state/deferred-<session_id>.json` exists, print `cost attribution for <command> dropped (--skip-costs)` once per record it holds, then delete the file — a checkpoint that has already advanced past those records' boundaries could never match them anyway. Where the file cannot be read or does not parse as the §13.1 record list, print one line, `deferred cost records unreadable — dropped (--skip-costs)`, delete the file if it can be deleted, and continue; like step 5, this never fails the run.
4. **Write nothing into `$SPECS_PATH`.** No cost entry, no pending file, no §9-style reconciliation offer — none of `cost-emission.md`'s persistence ladder runs.
5. **Never fail the run.** A `session-cost.py` failure of any kind prints one line naming the failure and the run continues unaffected.

**In a script.** A request `args: "run-flags skip-cost"` runs the `run-end` skill, whose `tail finish` call takes these steps and prints §6's `Session cost: skipped` line. What stands here is the rule it follows, and what a run does by hand where the script cannot start.

**`/prompt-brainstorm` and `/prompt-grill-me` never run `skip-cost`**, because both cede the session at their own Phase 3, before any cost phase could run at all. Under `--skip-costs` (or `$WORKFLOWS_SKIP_COSTS`) each instead writes its `cost-emission.md` §13.1 deferred record with `"skip": true`, so the replaying run's `emit-cost` still carves the ceded segment out of its own window — attribution stays correct — but then discards that segment instead of writing an entry for it.

## 6. Reporting

Four report lines, each printed only where the step that produces it fires:

- `Run flags: …` — §3 step 6 (non-default flags) and/or §3 step 7 (orchestrator/session-model mismatch).
- `Session cost: skipped (--skip-costs)` or `Session cost: skipped (WORKFLOWS_SKIP_COSTS)` — the command's cost phase, under `run_flags.skip_costs`, naming the source that set it.
- `Session feedback: bugs-only (--skip-feedback) — N defect(s) persisted` or `— no defects` — the command's maintenance phase, under `run_flags.skip_feedback` (§4).
- `Model routing: bypassed — enforced <id> (flag|env)` — wherever a command's final report would otherwise state its model-routing degradation, under `run_flags.enforced_model`. `<id>` is rendered as **what the dispatches were actually passed** (`classification.md` §5's dispatch form), followed — where that differs from `run_flags.requested`, the value as written, or where the harness picks the version — by a parenthesis saying so. Where the parameter accepts ids: `enforced claude-opus-5-6 (flag)` when `claude-opus-5-6` was requested as written, and `enforced claude-opus-5-6 (from opus) (flag)` when the alias `opus` resolved to it; `enforced opus (the harness picks the version) (flag)` for a bare `opus` in a family-only harness; `enforced opus (from opus5.6; the harness picks the version) (env)` for an accepted version-specific form there, naming the value as the user wrote it.

**The final report repeats the `Run flags:` line** whenever §3 printed one during the run, so a reader of the report alone — without having watched the run live — still sees which flags were non-default and why.

## 7. Temporary files

**Where the session names a scratchpad directory that exists, every `mktemp` this run executes makes
its file there, named by its full path** — a recipe's `command mktemp -t <template>` is run as
`command mktemp "<scratchpad>/<template>"`, its `command mktemp -d -t <template>` as
`command mktemp -d "<scratchpad>/<template>"`, and one with no template takes `dw-XXXXXX` — in the
command's own text and in every reference it loads, wherever the call stands. The template, the
variable that carries the path it prints and the removal that ends it are unchanged: each removes
the path `mktemp` printed, wherever that is. A call run as written lands in the system's temporary
directory, while the session's own system prompt names a scratchpad for exactly these files. Never
set `TMPDIR` for it instead: macOS's `mktemp -t` makes its file in the user's own temporary directory
whatever `TMPDIR` says (measured on 2026-12-24). Where the session names no scratchpad, or names one
that does not exist, `mktemp` runs as written.

**A template ends in its `XXXXXX`**: macOS's `mktemp` replaces no `X` that something follows, such as
`.json`, so every call would ask for one same name.

**A file that stands is written onto with `>|`, never a plain `>`** — a `mktemp` file among them,
which stands from the moment it is made. Where the user's shell profile sets `noclobber`, the Bash
tool's shell has it too, and refuses a plain `>` there (`cannot overwrite existing file`), so nothing
is written and the step fails. Write it so wherever this command, or a reference it loads, only says
that something goes into such a file, and wherever a recipe of theirs still has the plain form —
save one that sets `noclobber` itself (`set -C`, `set -o noclobber`) or says that a file is never
overwritten: there the refusal is the point, and the form stays as it stands. bash, zsh and a POSIX
`sh` take `>|` alike, with or without that option.

**A path the Write or the Edit tool refuses because it is a symbolic link is not written at all.** The
refusal names the file the link points to as the one to write instead: never write there, by either
tool or by a shell command. **Save where git tracks that file in the same repository**, as an `AGENTS.md`
that `CLAUDE.md` points to:
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<the repository>' ls-files --error-unmatch -- '<the file it names>' >/dev/null 2>&1`
exits 0. Then write that file, and stage and name it by its own path. Any other link in a repository can
be anyone's who can commit to it, and points at any file of the user's it likes. There, take the step as
one whose file could not be written, name the link by its own path, and say that the file itself has to
stand in its place (`references/read-only-repos.md` §10, which this rule does not need loaded).

**Nor does a run read or write a file through a symbolic link in the specs repository, a documentation
repository or an architecture repository.** Before it first reads a file there for what it writes, shows
or sends, or names a file or a folder there to an agent, and before it, or an agent at a path the run
knows, first writes one, it makes this test, save on the repository's top itself, which needs none, several paths
to one Bash call where there are several:

```bash
python3 -I -X utf8 -c 'import os, sys; o = os.path; t = o.realpath(sys.argv[1]); c = [""] + [x for x in o.join(os.getcwd(), sys.argv[2]).split("/") if x not in ("", ".")]; k = next((i for i in range(1, len(c)) for p in ["/".join(c[:i]) or "/"] if o.realpath(p) == t or o.exists(p) and o.exists(t) and o.samefile(p, t)), len(c)); l = [x for x in ("/".join(c[k:i + 1]) for i in range(k, len(c))) if o.islink(o.join(t, x)) or o.islink(o.normpath(o.join(t, x)))] + [".."] * (o.relpath(o.join(t, *c[k:]), t).split("/")[0] in (".", "..")); sys.exit("stopped at %r" % l[0] if l else 0)' '<top>' '<path>'
```

`<top>` is `"$SPECS_PATH"`, or the other repository's top level; a link at or above it is the user's own
and passes. Left out are a tree that is no git repository, a file read at a commit, one a script of the
plugin reads or writes, and one for which the command's own text has a test of links. Exit 0: go on. Otherwise it prints
`stopped at '<name>'`, the first link: where a file or a folder stands at the path, the exception above
decides, on the one `python3 -I -X utf8 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' '<path>'`
prints; for a file to write where nothing stands, not a link either (`test -L` fails on it), it decides on
the file's folder, or, where that does not stand yet, on the nearest folder above it that does, and the
file is written, staged and named at that folder's own path; where it does not let the run go on, a file to write is not written, as above, and a file to read counts as one that could
not be read, never as one that is absent, and is named so.

**A folder of one of these repositories that the run names to an agent is looked through as well, the
repository's top among them**, since the agent opens what it finds in it, and no tool tells it that a file is a
link. The look is one line more in the Bash call that makes the test above, or, for a top, in another the run
makes there before the dispatch, behind all that call does; it is never a call of its own:

```bash
d=$(builtin cd -- '<folder>' >/dev/null 2>&1 && builtin pwd -P) && python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C "$d" links-out 2>/dev/null || echo 'links not looked for'
```

Where what stands ahead of it is read by its exit status, `s=$?; ` opens that line and `; (exit $s)` ends it.
**The folder is given by its real path**, since a link at or above `<top>` is the user's own, as the test above has it, and
that test has stopped the run for one below. `${CLAUDE_PLUGIN_ROOT}` is `workflows-core`'s here, as in §5.

It prints nothing where no symbolic link below the folder leads out of the repository, as nearly always: then nothing
more is done and nothing is said. It goes by the disk, so one that git ignores, or that stands in a submodule or another
clone inside the folder, counts as one git tracks does; in a tree that is no git repository it prints nothing. Each line
`leads out: "<path>"` is one, its path below the folder a JSON string, and an escape in it stays one wherever the name is
written on; one that leads to another folder of the repository is named where a link there leads out. Past twenty, one line
counts the rest, `leads out: and <n> more, …`, and `leads out: perhaps more, …` says that the look is not complete, or ran
out of its time, 20 seconds, as on a slow disk: the run goes on. Where there is any, the brief of each agent
handed that folder ends with this line, each link by its whole path: `Not part of this repository, though it looks so: <path>[, <path>…] — symbolic links that lead out of it. Open none of them, nor anything below one: take each as a file that could not be read.`
After either of those two lines, this one stands behind it, or alone where no link is named: `Nobody has looked through all of <folder>, or named all that was found, so follow no symbolic link at all below it.`
One look serves every agent handed the folder until the run moves the checkout. A run that no longer holds the answer,
after a compaction or on a resume, makes the look again, in the next Bash call it makes there. `links not looked for` says
that the folder could not be looked through: the brief then ends with `Nobody has looked for links that lead out of <folder>, so follow no symbolic link at all below it.`, and the run's
report says so once. Where the call ends with no answer of the look at all, as when the harness stops it, that is
`links not looked for` too: make the rest of the call again without the look.

**A file that a process outliving the session goes on writing is not this run's temporary file**,
and keeps the system's temporary directory: the scratchpad is the session's own, and the file must
still be there for the run that ends that process. A server's log is the case — the call that
names one says so where it stands.

**A file a later step of the same run reads is not a `mktemp` file either, in a command that keeps
a run folder**: the command writes it into that folder, which a resumed run finds in a later
session, while the scratchpad is the session's own and a later session's is another
(`references/run-folder.md`, *Files a later step reads*). Where the run has no folder, the file is
a `mktemp` file under this section's rule.

**An agent's session names the same scratchpad, and an agent applies the same rule** — but no agent
reads this section, so the rule is stated beside each `mktemp` recipe an agent runs: in the agent's
own body, or in the reference that holds the recipe, once for every caller. The dispatch carries
nothing for it.

## 8. Fable escalation — `$WORKFLOWS_FABLE_ESCALATION`

**What it settles.** Whether `/implement` writes HIGH-RISK code on Fable: `classification.md` §4's third clause escalates the `implementation_model` of a session not on Fable or Mythos where `/implement`'s run-state `fable_escalation.choice` is a Fable value, `--enforce-model` overriding it (`classification.md` §10), and `/implement`'s Fable escalation guard records that choice before a HIGH-RISK `code-writer` or `review-fixer` dispatch where none is recorded yet. This variable governs that choice wherever the guard's own test leaves it to the setting: no `--enforce-model`, a session not on Fable or Mythos, a run that fixes no security finding, and Fable reachable. The test itself is the guard's, in `/implement`.

**Values.** Matched case-insensitively, after trimming surrounding whitespace:

- `ask` — the default, and what an unset, empty or whitespace-only variable reads as: the guard asks the user, and records the answer.
- `always` — the guard escalates without asking, and the run prints one line naming the setting and the model chosen. Where Fable is not reachable, which the guard's test settles before the setting, the run codes on the unescalated model — `classification.md` §4's `implementation_model` without its third clause — and under `always` it says so in one line.
- `never` — the guard records the unescalated model without asking, and the run prints one line naming the setting and the model chosen.

Any other value reads as `ask`, and the run prints one line saying so, wherever it reads the variable.

**Who reads it.** `/implement` alone, at its guard and on a resume of a stopped run, to apply `classification.md` §4's third clause. Its guard restates these values and its read in its own text, so a run that reads that text again after a compaction holds them. On a resume, a choice the variable made follows its value on the resuming invocation, while an answer the user gave, or a fallback the run made, is kept whatever the variable now says — save that a resuming invocation under `--enforce-model`, or on a Fable or Mythos session, keeps the record as it stands, and that otherwise a choice of Fable the resuming session cannot reach gives way to the unescalated model, whatever made it.

**Where it is set.** In the session's environment, as the run flags' environment defaults are. No command writes it, and no answer to the guard's question changes it.

**What it is not.** It is no run flag. `strip-run-flags` (§3) never reads it, the `run_flags` record has no member for it, the `Run flags:` line (§3 step 6) never names it, and no command-line flag sets it. No other command reads it, and no other command's Phase 0 touches it.

**One run on Fable.** There is no per-run override of the variable. A one-run route to Fable, whatever the variable says, is `--enforce-model=fable` (§1, §2), and it pins more than the coding: under `classification.md` §10 every subagent the run dispatches runs on Fable, the planner, the reviewer and the scanners among them, and the guard writes nothing.

## 9. A value in a command

**The path of a clone or of anything in it, a branch, a commit, a repository's name or address, a word
taken from a document and a value an agent returned are other people's words.** Wherever a run writes one
into a command, one it runs or one it prints for a person to paste, the value stands in single quotes,
each `'` it holds written `'\''`, also where the command's own text, or a reference it loads, shows its
placeholder bare or between double quotes: there a `$` in the value expands, and a command it holds runs.
A value that can open with `-` follows a `--` where the command takes one, or is a path that opens with
`./`. **The quotes go round the value alone, never round what the shell has to expand**: `"$SPECS_PATH"`
keeps its double quotes, and a path below it is written `"$SPECS_PATH"/'<path>'`. Three things take no
quotes of their own: a command itself, one an agent, a plan or the user names, which is no value and is
never put in quotes, `cargo test`, not `'cargo test'`; a value inside an argument that is in single quotes
already, where only each `'` is escaped; and a value inside a here-document whose delimiter stands in
single quotes (`references/run-folder.md` §1), which is written as the text or the JSON it is part of.

**No agent reads this section**: an agent's rule is the block it carries, `untrusted-content.md`'s.
