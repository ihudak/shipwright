---
paths:
  - "plugins/product-workflows/**"
  - "plugins/dev-workflows/commands/design.md"
  - "plugins/dev-workflows/commands/ready.md"
  - "plugins/dev-workflows/commands/implement.md"
  - "plugins/dev-workflows/commands/conformance.md"
  - "plugins/dev-workflows/commands/fix.md"
  - "plugins/workflows-core/references/addressing.md"
  - "plugins/workflows-core/references/cost-emission.md"
  - "plugins/workflows-core/commands/frames.md"
  - "plugins/docs-workflows/commands/document.md"
  - "plugins/docs-workflows/commands/release-notes.md"
  - "plugins/security-workflows/commands/scan.md"
---

# BRD route — `/brd-interview`'s round choice and `/brd-package`'s rounds gate

Loaded with `.claude/rules/brd-route.md`, whose `paths:` it shares, and split out of it to keep that file under 20,000 characters: the invariant pairing `/brd-interview`'s round choice with `/brd-package`'s rounds gate. Repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

## Invariants

- **`/brd-interview`'s bare round choice and `/brd-package`'s rounds gate are two statements of one test, changed together — save one deliberate difference.** The *Some round is open* bullet of `/brd-interview`'s *Resolve the round* works the lowest open round with something the run can move. Its first case is a question whose last state is a holding state other than *held for the customer*, save a `[V]` deferred only on questions held for the customer — exactly the questions `/brd-package`'s Phase 0 step 7 refuses — stated in `/brd-interview`'s own holding-state vocabulary rather than defer to the gate, so a run need not load `brd-package.md` to apply one bullet. **Its second and third cases are the difference, and it is deliberate**: round 1 owed a question the round-1 test adds, and a held question owed the defect line *One question per row* appends. The gate reads what is asked, and cannot see a question no round holds yet; the bullet also reads what is owed, so a bare run asks it before the gate lets a package out without it; the `BRD_INTERVIEW_ROUND_STILL_OPEN` remedy's *That gate reads every round* carries the difference too, naming an owed round's resume before the package. **A question on what the customer left for us to answer is no further difference**: once a round holds it, it is an ordinary `[V]` to both; before that, the gate asks in Phase 0 step 7a and the bare run raises it once every round is closed. A change to which questions the gate admits is made, in the same commit, to every statement of the test. Each carries the phrase `deferred only on questions held for the customer`; find them by matching it wrap-insensitively over `plugins/product-workflows/commands/*.md` and `plugins/product-workflows/docs/` — `python3 -c 'import glob,re;[print(n,f) for f in sorted(glob.glob("plugins/product-workflows/commands/*.md")+glob.glob("plugins/product-workflows/docs/**/*.md",recursive=True)) for n in [len(re.findall(r"deferred\s+only\s+on\s+questions\s+held\s+for\s+the\s+customer",open(f,encoding="utf-8").read()))] if n]'` — and read each hit, since not every hit is a statement of the test. On 2026-12-07 it printed, each path under `plugins/product-workflows/`, 3 for `commands/brd-interview.md`, 3 for `commands/brd-package.md`, 2 for `commands/brd-reconcile.md`, 5 for `docs/commands/brd-interview.md`, 2 for `docs/commands/brd-package.md` and 1 for `docs/commands/brd-reconcile.md`. Among them are `/brd-interview`'s bullet and its *That gate reads every round* paragraph in the `BRD_INTERVIEW_ROUND_STILL_OPEN` remedy, and `brd-reconcile.md` Phase 14's *Where more than one round is open*, which reads each open round by the gate's test to set `<round-flag>`. Outside that scope, `workflows-core:phase-handoff` §3.4's `/brd-package` row, `workflows-core:next-phase-offer`'s BRD lane and `product-workflows:decision-register-format`'s `- **Blocked-on:**` bullet restate the gate and change with it. A statement left behind sends a bare run to a round holding only questions waiting on the customer while another holds one the package refuses — the defect `product-workflows` 3.98.2 fixed — or past a round the package would refuse.
