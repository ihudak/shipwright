---
paths:
  - "plugins/docs-workflows/commands/docs-serve.md"
  - "plugins/docs-workflows/docs/commands/docs-serve.md"
  - "plugins/docs-workflows/references/docs-profiles/render-verification.md"
  - "plugins/docs-workflows/references/toolchain-preflight.md"
---

# docs-workflows — `/docs-serve`

Loaded when `/docs-serve`'s command file or docs page is read, or `docs-workflows:docs-profiles/render-verification` or `docs-workflows:toolchain-preflight`, the references its workflow-map line cites. Split out of `.claude/rules/docs-workflows.md` to keep that file under 20,000 characters; the plugin's other rules are there and in `.claude/rules/docs-workflows-2.md`. The pure-utility rule is below, under Run state; its one clause that binds files outside these `paths:`, that `/docs-serve` is absent from every caller list, is in `CLAUDE.md` § Active plugins.

## Run state

`/docs-serve` writes no deliverable anywhere (only its own run state: the pid/port record beside the profile, one exclude line, and each start's log; what a `--build` or a dev server writes is that command's), which is why it is a pure utility: it runs no `specs-preflight`, no `commit-artifacts`, no review gate and no maintenance phase. Its absence from every caller list follows from the same fact and is stated in `CLAUDE.md` § Active plugins.

## Workflow map

```
/docs-serve          → [resolve-docs-repo] → Mode dispatch's tool check: curl, bash and the socket and process tables, read as render-verification.md §2's Portability paragraph reads them for this command and /document's render check alike, each tested as toolchain-preflight.md §3 tests a tool → read the profile's dev_servers block + select the server → already-running detection → port-collision fall-forward (a command carrying the {port} token only; a fixed-port one reports what holds its port and leaves nothing running), a port free only as render-verification.md §2 defines it → start in a process group of its own (render-verification.md §2 step 2), {port} substituted, once the command's tool (toolchain-preflight.md §2's) is found, with its installed dependencies where it is a package manager (render-verification.md §2 step 1) → readiness poll → report the host-visible URL → record pid/port beside the profile, under the resolved repo's git top level's .dev-workflows/   (--status / --stop / --build are its other modes, every one but --build making that tool check first; how a server is identified, re-adopted, recorded, held living and stopped, and each stop code, are the command's own phases and *Invariants*; a pure utility, as Run state above says)
```
