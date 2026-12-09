# SH-AT — the resume pointer dates a record by its instant

A short design. `docs/superpowers/to-fix.md`'s SH-AT, found by D50 (`docs/superpowers/specs/2026-11-12-d50-same-day-ordering-design.md` §2, a non-goal there). The maintainer approved designing it on 2026-12-08, and approved this design, approach A, the same day.

## Intent

`workflows-core:session-hygiene` §1's resume pointer carries an item that asks for a command to run until a record that command writes is later than the item's waiting datetime. Today a block of an append-only record is dated by its heading's day, and a block of the same day as the waiting datetime by the `author-time` of the commit `git blame` names for its heading line. That same-day route dates nothing for a block not yet committed, one on a session branch, one a squash merge carried on a later day, and one whose run crossed midnight UTC, and an item it cannot date is carried. Since D50, two of those records carry a UTC instant: an `implementation.md` entry's `at:` and a `_conformance.md` record's `- **At:**`. Dating those two by their instant settles items the blame route leaves carried, and needs no git call.

## Goals, non-goals, anti-goals

- **Goal.** Where an `implementation.md` block or a `_conformance.md` record carries an instant, the pointer compares that instant with the waiting datetime, in UTC, mechanically. Every other record is dated as today.
- **Non-goal.** Adding an instant to the records that carry a day alone: a `_security.md` block (`## <YYYY-MM-DD> — /security-workflows:scan`) and `/prd-ground`'s run headings in `grounding/baselines.md` and `grounding/design-grounding.md`. That would change `/security-workflows:scan`, `/prd-ground` and their formats. It is approach B below, which the maintainer did not take.
- **Anti-goal.** An instant that drops an item the old rule would have carried, where the instant is untrustworthy. Dropping a still-open item is the harmful direction, and carrying one the cheap one.

## Approaches

- **A. Read the instants that exist (chosen by the maintainer, 2026-12-08).** One paragraph of `session-hygiene` §1 changes, with its generated part and the two docs pages that restate it.
- **B. A, and add an instant to the three day-only records (not taken).** Every record the pointer dates by blame today would then carry one. It costs edits to `/security-workflows:scan`, `/prd-ground`, `workflows-core:grounding-format` and `workflows-core:security-register-format`, and old blocks still need the blame route, so the fallback stays either way.
- **C. A script that dates a record.** No script owns `session-hygiene` today. A `python3 -c` comparison is enough for one comparison, the same tool D50 uses.

## The design

1. **Which value is an instant.** The pointer cites the authority for each, never restating its tests:
   - an `implementation.md` block: `workflows-core:implementation-format` §1's tests on `at:`, and its rule for a block carrying several entries (an instant only where every entry carries the same valid `at:`);
   - a `_conformance.md` record: `workflows-core:source-truth` §7.8's *When a record's run started* tests, its one-day guard against `Run:` included.
2. **One more test, the pointer's own: not later than now.** An instant later than the instant the pointer step takes (`date -u +%Y-%m-%dT%H:%M:%SZ`, read once) is no instant for this purpose. In `/ready`, D50 trusted a block's future `at:` because a later block only asks for a re-run. Here a later record drops an item. So a clock running ahead falls back to today's rule rather than settling the item.
3. **The comparison.** The waiting datetime carries its UTC offset, and an older one is read as today's text says (no offset as UTC, no time as the end of its UTC day). It is converted to UTC and compared with the instant by one `python3 -c` call that prints `later` or `not-later`. A value either side cannot parse settles nothing, and the item is carried. An instant equal to the waiting datetime is not later.
4. **The fallback is unchanged.** A record with no instant (an older block, a hand edit, a failed test) is dated by today's day-then-blame rule, word for word.
5. **The limit, stated.** Each instant comes from its writer's clock. The blame route's `author-time` has the same exposure, so this adds no new class of error. Point 2 removes the one direction a skewed clock could harm.

*Amended 2026-12-09 by the build's ruling 3 and fix pass 1's review (findings 1, 2, 3 and 6). Point 2: an instant from a clock running ahead never settles an item, but the record is then dated by its day and then by blame, a route with its own exposure to the same clock, so it can still settle one. Point 3: where the program cannot read the waiting datetime, that record is dated as one with no instant, rather than the item being carried, so the outcome never turns on which record is read first; the program also reads a waiting datetime to the minute. Point 4: the fallback's sentences now say "with no instant" where they name a block of an append-only record, a `_conformance.md` or a block of the same day, which changes no outcome for a record with no instant. Point 5: point 2 does not remove every direction a skewed clock could harm — a writer's clock ahead of the clock that wrote the waiting datetime, by less than the test against the pointer's own clock catches, can still make a record written before the waiting datetime read as later, a case `session-hygiene` §1 lists among those that leave sooner, and no class of error the blame route lacked, since an `author-time` comes from a clock too; and `session-hygiene` §1 lists two cases an instant carries where blame settled: a stale `At:` that a re-run by a `dev-workflows` older than 4.63.0 kept within a day of its `Run:` date, and a `/dev-workflows:conformance` run that started before the waiting datetime and wrote its record after it.*

## Files

- `plugins/workflows-core/references/session-hygiene.md` §1, the dating paragraph; `plugins/workflows-core/reference-parts/session-hygiene/resume-pointer.md`, regenerated by `scripts/reference-parts.py`, never edited by hand.
- The two pages that restate the blame rule: `plugins/product-workflows/docs/reference/resume-and-checkpoints.md` and `plugins/dev-workflows/docs/reference/resume-and-checkpoints.md`.
- Releases: `workflows-core` (1.109.15 or later; 1.109.14 is taken), `product-workflows` and `dev-workflows` for their pages, dated `CHANGELOG.md` sections, and a coupling bullet if the coupling file's own test calls for one. `to-fix.md`'s SH-AT entry deleted in the closing commit.

*Amended 2026-12-09 by the build's ruling 4 and fix pass 1's review (findings 5 and 7). The build also changed `plugins/workflows-core/references/implementation-format.md`, whose opening and §1 name the pointer among the `at:` field's readers, with its one extra test. Fix pass 1 also changed `plugins/workflows-core/references/source-truth.md` (§7.8's *When a record's run started* names the pointer), `plugins/dev-workflows/references/conformance-format.md` (§2 and §6 name it among `At:`'s readers), `plugins/dev-workflows/docs/commands/conformance.md`, `.claude/rules/dev-workflows-conformance.md`, `.claude/rules/workflows-core.md` and `to-fix.md`'s *Accepted* entry on the settle rule, and, to make room for the longer 1.109.16 coupling bullet, moved the 1.109.8 bullet to `.claude/rules/plugin-updates-coupling-history-10.md`, with the ranges `plugin-updates.md` and the coupling files state.*

## Constraints

- **The two `session-hygiene` files belonged to the DOC-D-G1 session's do-not-touch list.** Nothing is built until that session or the maintainer releases them, and the lead tells the maintainer before the build starts (the maintainer's condition, 2026-12-08). That session's PR #259 merged on 2026-12-08 and touched §7 only.
- The claim-expiry sweep (`.claude/rules/claim-sweep.md`) runs on the subject, the dating of a record by blame, across refinement 4's scope.

## Left to the builder

- The exact `python3 -c` text and where in the paragraph it stands.
- A probe with fixtures for the verification record: offset forms, the end-of-day reading, a malformed instant, a future instant, a multi-entry block with differing `at:`, an `At:` the one-day guard drops. Each must reach its expected `later`, `not-later` or fallback.
