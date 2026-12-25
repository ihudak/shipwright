---
paths:
  - "scripts/**"
  - ".github/**"
---

# Gates — the mermaid gate

Loaded with `.claude/rules/gates.md`, whose `paths:` it shares and whose opening rule binds every gate.

## Mermaid gate (`scripts/mermaid/check-mermaid.mjs`)

The gate's lexer (`marked`) and mermaid's own parser, their exact-version pins and committed lockfile, its scope (each file git tracks or would add, its own fixture tree excluded), how a failure names its source-file line, the unclosed-fence rule and what it does not check — it parses and never renders, and a fence inside a raw HTML block is outside it — are in `scripts/mermaid/check-mermaid.mjs`'s header comment, and what each selftest case asserts in its `--selftest` comment. Do not replace the lexer with a regex: the selftest runs it over a fixture for each of the four constructs a hand-rolled fence scanner got wrong, so an extractor that misses them again fails it. It never runs the old scanner. ([why](../../docs/maintainers/rationale.md#mermaid-gate))

It runs on every push after its `--selftest`, every fixture case of which asserts the block count as well as the exit code, and each red case what the gate reported. Two cases are red/green pairs, named in the script's selftest comment; every other green case pins a construct the lexer must find or leave alone. Run it locally as `.github/workflows/validate-catalog.yml` does.
