# code-scanner Handoff Format

## Input

```yaml
repo_path: <absolute, e.g. /workspace/<repo-name>>
repo_url_slug: <repo slug from source URL; optional, enables upstream cross-check>
capability_themes:
  - <short phrase>
context: |
  <3–5 sentences>
search_hints:
  symbols:  [<optional>]
  paths:    [<optional directory globs>]
  keywords: [<optional>]
do_not_read: [<optional: what the person said this run must not read>]
refresh:
  switch_to_default_branch: true
  pull: true
  read_default_by_ref: false   # optional, default false; true reads the default branch's tip by ref
                               # after one capped fetch, checkout unmoved — the other two are then ignored
dependency_coupling: false   # optional; true asks for the coupling list below
```

**No `model_routing:` block is passed.** The caller pins this agent's tier with `model:` on the dispatch, and nothing in the agent reads a field of that block.

## Output

```yaml
status: OK | PARTIAL | REPO_MISSING | DIRTY_TREE | REFRESH_BLOCKED | EMPTY

repo:       <repo name (last segment of repo_path)>
repo_path:  <absolute path>

prep:
  branch_at_scan:   <branch name | "HEAD" where §3's third fact names none — HEAD detached, or on a branch outside §3's *Branch names* class | "unknown">
  refreshed:        true | false
  refresh_note:     <e.g. "switched to main, pulled 12 commits" | "read-only mount; scanned at origin/main" | "read origin/main by ref; checkout left on feat/x" | "skipped per user">
  read_only:        true | false
  scanned_ref:      <ref name, e.g. "origin/main"; on a writable mount read by ref, the default ref it read, e.g. "origin/main"; on any other writable mount, the branch the prep left checked out — the default branch where it switched onto it, else the one it found — or HEAD's commit where HEAD is detached, or on a branch outside `read-only-repos.md` §3's *Branch names* class>
  ref_committed_at: <ISO-8601 timestamp of the ref's newest commit>
  head_divergence:  { branch: <working-tree branch>, ahead: <n>, behind: <n> }

capability_map:
  - theme:          <theme text>
    classification: present | partial | absent | error
    evidence:
      - path:    <file path relative to repo root>
        lines:   [<1-based line numbers>]   # optional — present when the match came from a grep hit
        symbols: [<class/function names found>]
        note:    <one-line characterisation of what this file provides>
    gap_summary: |
      <required when classification is partial or absent>
      <2–4 sentences: what is missing or needs to be implemented>
    error: <only when classification == error — one-line reason>

dependency_coupling:            # present only where the brief set dependency_coupling: true
  - entry_point: <endpoint, handler or public symbol>
    path:        <file path relative to repo root>
    on_read:     [{ calls: <service or module>, path: <file>, lines: [<n>] }]
    on_write:    [{ calls: <service or module>, path: <file>, lines: [<n>] }]

reusable_components: |
  <1–2 paragraphs: what existing code the new Epic can build on>

gap_summary: |
  <1–2 paragraphs: what needs to be implemented from scratch>
```

`prep.read_only`, `prep.scanned_ref`, `prep.ref_committed_at`, and `prep.head_divergence` are always present, so a caller never branches on absence. Every `evidence.path` is relative to the repo root and denotes content **at `scanned_ref`** — on a writable mount read by ref (`refresh.read_default_by_ref`), and on a read-only mount, open one through `read-only-repos.md` §9's call, with `show '<scanned_ref>:<path>'` (a read git did not make is not an absent file); on any other writable mount, it is the working tree of that branch, uncommitted changes included. A caller that records the ref records its commit, per `read-only-repos.md` §7. See `${CLAUDE_PLUGIN_ROOT}/references/read-only-repos.md`. `evidence.lines` is optional — present when the entry came from a grep hit, absent for a path glob or a whole-file read — and is meaningful only together with `scanned_ref`, because a line number moves with the ref it was read at. Every value lies within its file's line count at `scanned_ref`, a `dependency_coupling` call's `lines` included, and holds the word its hit was found by: the agent drops any that does not and says so in a `note`. `(unverified: no line read shows it)` after a claim in a `note`, a `gap_summary` or `reusable_components` says what it says: read the code for it before anything rests on it, and keep the mark wherever the claim is copied.

## Status codes

**On `REPO_MISSING`, `DIRTY_TREE` and `REFRESH_BLOCKED`, `prep.refresh_note` holds the reason and the note**, whole: what the caller quotes to the person.

| Status            | Meaning                                                                        |
|-------------------|--------------------------------------------------------------------------------|
| `OK`              | Every theme was scanned and classified (including `absent`, a legitimate scan result, not a failure). |
| `PARTIAL`         | Scan completed but at least one theme has `classification: error`. Failing themes do NOT abort the scan; mirrors `diff-summarizer`'s `PARTIAL` status. |
| `REPO_MISSING`    | `repo_path` is not a directory, or holds no `.git` of its own, or — where the brief gave `repo_url_slug` — its `origin` slug differs from it or it has no `origin`. The note says which; in the second and third cases the directory exists. |
| `DIRTY_TREE`      | Working tree is dirty, beyond a walkthrough or record under `.dev-workflows/` that is not committed, and `refresh.pull` was requested, on a **writable** mount not read by ref; orchestrator must escalate. The note names each file a filter such as git-lfs covers that may hold nothing new. A read-only mount, and a read by ref, never return this. |
| `REFRESH_BLOCKED` | Ref resolution or a writable-mount refresh genuinely failed (no resolvable default branch, a working tree git could not read, network, auth, non-fast-forward); orchestrator escalates. A read-only mount is no cause by itself: that scan proceeds at `prep.scanned_ref` with `prep.read_only: true`, and is refused only where the mount's default branch cannot be told or git cannot read its files. Nor is a read by ref whose fetch failed: it reads the default ref as last fetched, with `prep.refreshed: false`. |
| `EMPTY`           | Repo exists but every theme classified as absent and no relevant files found. Emit instead of `OK` when `capability_map` would contain only `absent` entries. |
