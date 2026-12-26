---
paths:
  - "plugins/workflows-core/scripts/address.py"
  - "plugins/workflows-core/skills/address/**"
  - "plugins/workflows-core/references/addressing.md"
  - "scripts/selftests/address_selftest.py"
---

# workflows-core — how an address is resolved: one reference, one script, one skill

Loaded when `workflows-core:addressing`, the script or the skill that serve it, or the script's self-test is read. Repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md` ([why](../../docs/maintainers/rationale.md#address-script)).

## Authority

`plugins/workflows-core/references/addressing.md` is the **single source of truth** for the key grammar, a folder's name and its class, what an address may be, the stops, a carrier, a folder's place and the old layout. **`scripts/address.py` is the one program of it**, and its docstring says what each call takes and returns. `skills/address/SKILL.md` says how a run makes the calls and what it does with an answer, in 8,000 characters at most; the six files beside it hold the reference's text between them, generated from it and never edited.

## Invariants

- **No run opens `addressing.md` for one of its rules.** That is the whole gain: one read of it put 60,000 tokens into a conversation. `scripts/reference-parts.py check-parts` fails a line of it that no file beside the skill holds; `check-citations` fails a loader without the sentence that sends its requests to the skill, a skill that names a file or an entry point wrongly, and a text of `workflows-core` that names the reference by its path, which a run would open. A citation is `workflows-core:addressing` §N; a step to carry out is `Skill(skill: "workflows-core:address", args: "")` for `<name>`.
- **The program stands once.** `specs-git.py` loads `address.py` for the grammar, the class, the reserved names, a document's fields, a carrier, the prefix test and `resolve-key`'s filter, which `locate` runs on a commit's tree; `address.py` loads `specs-git.py` for `specs-root-check`. Never a second copy in either, nor in the reference. The other scripts' readings are their own (`addressing` §3.4 names some): a change to a rule is a change to each that states it.
- **A folder that could not be read is never one that is not there.** Every read of `address.py` that can fail raises, and `absent` is said only where each folder that could hide the key was listed. A new reading keeps that, and its case goes into the self-test's `refused`.
- **A folder no key finds is named before a second one is made.** `resolve` answers `absent` for a folder whose name or whose document alone has the key; `lost` finds it, and `locate` names it (`where: here`) once no ref holds the key's folder. So `/product-workflows:idea`, `/product-workflows:create-prd` and `/product-workflows:brd-intake`, which create the folder of a key they were given, call `locate --create` first, as a new command that does so must, and a change to what `resolve-key` keeps is a change to `lost`, whose docstring says what it leaves out.
- **Nothing is read through a symbolic link, and no name outside the class is printed.** A stop names a folder by its position; `answer` tests every path before it is printed.
- **A line is a template of `specs_git_lines.py`** (`addr.`), found word for word in the reference by its `pins`. A stop is whole: a command prints `stop` and adds nothing.
- **The commands of the other plugins ask through the loader** and are left so: a call of the skill itself would fail beside an older `workflows-core`, and saves the loader's text once for each different request a run makes, one or two (`wc -m plugins/workflows-core/skills/reference/SKILL.md`: 3,729 characters on 2026-12-25).
- The self-test (`address.py --selftest`, which runs `scripts/selftests/address_selftest.py`) breaks the script one line at a time besides (`MUTANTS`): a new rule brings its case and its mutant.
