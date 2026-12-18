# Task 11 report — generated skill files (`skillfile`)

## Implemented
- `scripts/reference-parts.py`: new declaration kind `<!-- reference-skill-files` (directly after the entry block, or the H1 line where there is none): `skillfile <name> path=skills/<dir>/<file>.md holds=[<§>,...]` plus `partial` lines. Regions reuse `<!-- entry: ... -->` markers (one namespace; a region may name an entry beside a skill file). `generate` writes each file (marker line, title `# <H1> — skill file <name>`, held-sections line with its own line count) and deletes nothing under `skills/`. `check-parts` fails stale/missing files and a marked file in a declared directory that no declaration names; unmarked files are left alone. Entry-point loader/citation logic is untouched (skill files live in `ref.skills`, not `ref.entries`). `joined()` now joins two regions that touch (only a closing and an opening marker between) with one line break, so cutting a region inside a list leaves `require-on-main.md` byte-identical (verified: `generate` rewrote it once mid-work, then left it unchanged).
- PH: `reference-skill-files` block after the entry block; regions split only to add `gates`/`stops` names (no §4.0 touch). `gates.md` = §3.7 whole + §3.4 heading to the table (`holds=3.7`, partial 3.4). `stops.md` = §4.4 in part: row F's bullet, *Naming a landing* (paragraph, two bullets, the continuation paragraph), *The first missing document* (`holds=` empty, partial 4.4). The §4.4 closing "On a read-only specs mount" paragraph is left out (not in the brief's list) — a judgement call.
- Rules: paragraph added to `.claude/rules/gates-reference-parts.md` (835 chars).
- Six fixtures `skillfile_*` + CASES; docstring updated.

## TDD
RED: `python3 scripts/reference-parts.py --selftest` after adding fixtures/cases only: 6 FAIL (`region 'notes' names no declared entry`; the not_entry fixture failed on declaration position), `SELFTEST FAIL`. GREEN: same command, `SELFTEST PASS`.

## Results
selftest PASS; generate `0 written, 0 removed` (after the final); check-parts PASS (38 files fresh); check-citations PASS; check-questions PASS; check-branch-check PASS; validate-catalog 0 errors 0 warnings; check-docs.sh --root . PASS; check-id-grammar PASS; `specs-git.py --selftest --group skill --group lines`: PASS (213 checks).

## Sizes
`wc -c`: gates.md 11,578; stops.md 37,889 (both <= 40,000; stops is close — a later growth of §4.4's held text would need a split). Rules file: `python3 -c "print(len(open('.claude/rules/gates-reference-parts.md',encoding='utf-8').read()))"` = 7,097 (< 20,000); the paragraph is 835 (<= 1,000).

## Files changed
scripts/reference-parts.py; scripts/fixtures/reference-parts/skillfile_{green,stale,missing,orphan_generated,handwritten_left,not_entry}/; plugins/workflows-core/references/phase-handoff.md; plugins/workflows-core/skills/specs-git/{gates,stops}.md; .claude/rules/gates-reference-parts.md (git add -f).

## Self-review / concerns
- The held-line wording reads "holds the text before §1 and §1, ..." in fixtures (as the loader's ENTRY_HOLDS form) and "holds in part §4.4 (...) of `phase-handoff`" for stops.md — slightly stiff, not wrong.
- The parallel branch's edits to PH §4.0 are untouched; the marker lines I added sit in §3.4, §3.7, §4.4 and the declaration, so the landing merge should only conflict textually if it touches those spots.
- The selftest `--selftest` of check-docs.sh and the full chain were not run (per ruling).

## Open requests
none
