# Gamma steps

<!-- reference-entry-files
entry check-it holds=1,3
partial check-it 4.0 "never infer"
-->

<!-- reference-skill-files
skillfile notes path=skills/demo/notes.md holds=1
partial notes 4.0 "never infer"
skillfile handoff path=skills/demo/handoff.md holds=2
partial handoff 4.0 "never infer"
skillfile handoff-register path=skills/demo/handoff-register.md holds=
partial handoff-register 4.0 "register"
-->

<!-- entry: check-it notes -->
Scope: the steps a run takes before it reads a deliverable.

**The principle.** A run reads only what is merged.

## 1. Hard rules

1. Never push to the default branch.
<!-- /entry -->
<!-- entry: check-it notes -->
2. `check-it` is fatal by design.
<!-- /entry -->

<!-- entry: handoff -->
## 2. `make-it` — the producer entry point

Make the deliverable and hand it off, as described below.
<!-- /entry -->

<!-- entry: check-it -->
## 3. `check-it` — the entry point

### 3.1 Gate

Run before any expensive work, and after the rule above.

### 3.2 The state table

| Row | State |
|---|---|
| A | merged |

```text
## 4. Not a heading — a fenced line
```
<!-- /entry -->

## 4. Reporting

<!-- entry: check-it notes handoff handoff-register -->
### 4.0 The downstream classes
<!-- /entry -->

<!-- entry: check-it notes handoff -->
*Never infer an artifact's merged-ness from a sibling's gate.* Check each one.
<!-- /entry -->

<!-- entry: handoff-register -->
Each artifact is in one class, and a class is advisory where nothing gates it: the register names each.
<!-- /entry -->

### 4.1 Outcome line

Print one line.
