# Read-only repository mounts (shared reference)

The AI container mounts repositories from the host, and some arrive **read-only** — verified 2026-08-11, 2 of 12 clones under `/workspace` are (`docs` and a requirements repository). Every agent that prepares a clone before reading it must work on those mounts rather than fail on them.

This file is the single source of truth for that behavior; in §0, for the test that admits a repository taken from committed data or a workspace listing as a clone before any git call names it; in §9, for the inert read, a git read that runs no program the repository's configuration names; and, in §10, for the test of a symbolic link somebody else made, before a copy or a write of a fixed name. Its consumers are not listed here, so that no copy of the list goes stale: re-derive them with `grep -l 'read-only-repos' plugins/*/agents/*.md plugins/*/commands/*.md plugins/*/references/*.md plugins/*/references/*/*.md`, less this file — and the files that make §9's call or §10's test, which need not name this one, with those sections' own recipes. Two of the consumers, `code-scanner` and `diff-summarizer`, also emit the §6 `prep` block; the other agents return a digest or a finding instead, and `docs-grounder` consumes §1–§4 only. §3 also defines, for these callers, the default branch they switch onto or cut a branch from (**A switch takes the name**), and how a missing local copy of it is made before the switch (**A switch never makes the branch**): `code-scanner`'s and `diff-summarizer`'s writable refresh, and `/document`, `/docs-profile`, `/docs-brand`, `/docs-init`, `/docs-write`, `/docs-verify` and `/docs-capture` where each bases a branch in a docs repository. Two ladders stay outside it, each with its own reason: `dev-workflows:code-handoff` §2.8 adds `develop` for the code-changing commands, and `specs-repo-git.md` §3.2 serves the specs repository.

**Nothing here restricts a writable mount.** `git switch` and `git pull --ff-only` remain sanctioned prep on a writable clone — they change which committed revision is present, not the content of it. §2's skips and §5's escalation are for a read-only mount. A writable run reaches more of this file than §1's detection: §3's chain, which a writable caller that switches onto the default branch follows for that branch's name; §3's three recorded facts and §6's `prep` block, which `code-scanner` and `diff-summarizer` report on every run, `read_only: false` included; §7's caller contract, which binds a caller on any mount; and §9's inert read, made on any mount wherever a read's own text makes its call. **And §4's reading at the ref serves a writable clone too**: its primitives write nothing, so a reader of a pinned commit may use them on any mount, and `code-scanner` uses them on a writable clone where its brief sets `refresh.read_default_by_ref` — a **read by ref** of the default branch's tip, for a checkout that must stay where it is: after one capped fetch and a capped `git remote set-head origin --auto`, it follows §3's chain for the ref and reads through §4's ref primitives, never the working tree (§4, *A writable clone read by ref*).

## 0. The clone test

**A repository a run takes from committed data, or from a listing of `${REPOS_PATH:-/workspace}`, is a clone only where it passes the clone test**: `test -e '<path>/.git'` succeeds — made before any git call names the path — and `git -c safe.bareRepository=explicit -C '<path>' rev-parse --show-toplevel` then exits 0, printing the path's resolved path. Committed data is a path a committed file records — a docs profile's `source_repos[].path`, a resume pointer's repository; a listing is the directories one level under each entry of `${REPOS_PATH:-/workspace}` that a run reads for code repositories, or for the documentation repository its command works in. **A slug→clone map makes the first part of the test before its one git call per directory**: a directory where `test -e '<dir>/.git'` fails is skipped before any git call names it, and the call that reads its slug is written `git -c safe.bareRepository=explicit -C '<dir>' remote get-url origin`, piped in the same command into `workflows-core:components` §1's `sed`, so origin's URL, which can carry a credential, never reaches the run's output. **Every path these forms write is single-quoted, each `'` it holds written `'\''`** — here and at every caller that writes them — so a quote, a `$(…)` or a backtick in a path a committed file records, or in a directory's name, ends no quoting and runs nothing. The specs repository, `${DOCS_PATH:-/workspace/docs}`, the session's own repository and a path the operator typed are resolved by their commands' own rules, not by this test.

**Why `.git` first.** A directory laid out as a repository's git directory — `HEAD`, `objects/`, `refs/`, and a `config` naming the directory as its own work tree — can be committed into any repository, and git run in it reads that committed `config`: a `git status` there runs the command its `core.fsmonitor` names, and `remote get-url origin` prints whatever URL it records, so it matches any slug (measured on git 2.53, in a clone of a repository that commits one). Git tracks no path named `.git`, so no committed tree supplies one; and `-c safe.bareRepository=explicit` refuses to read such a directory as a repository — git exits 128, `cannot use bare repository`, and runs nothing. A git older than 2.38, which has no such setting, ignores it, and the `.git` test alone holds there.

**An agent handed a clone.** `code-scanner` and `diff-summarizer` make the test's first part themselves: where `repo_path` holds no `.git` of its own, each returns `REPO_MISSING` before any git call names the path. They write every plain git call they make there — the calls §1–§4 of this file name among them — as `git -c safe.bareRepository=explicit -C '<repo_path>'`, and §9's call sets the same for each read it makes, so a directory a caller admitted without this test runs nothing its committed `config` names.

## 1. Detection

Before any git call that writes:

```
test -w '<repo_path>' && test -w '<repo_path>/.git'
```

Either test failing ⇒ **read-only mode**. Secondary trigger: any git command failing with an error containing `Read-only file system` ⇒ enter read-only mode and retry there, rather than returning `REFRESH_BLOCKED`.

A false positive is benign: the agent then reads at `origin/<default-branch>`, which is what a caller passing `switch_to_default_branch: true` or `refresh.pull: true` asked for anyway.

## 2. What read-only mode skips

- `git fetch`, `git pull`, `git switch` and the `git branch` calls that make a missing local branch before it (§3, *A switch never makes the branch*), `git remote set-head` — all write.
- **The dirty-tree gate.** A dirty working tree is irrelevant when the working tree is never mutated, so read-only mode NEVER returns `DIRTY_TREE`.

Read-only mode is not a failure. It NEVER returns `REFRESH_BLOCKED` on its own; that status stays reserved for a genuine failure — §3's chain exhausted, or §4's read primitives all failing.

## 3. Resolving the ref without writing

In order, stopping at the first that succeeds:

1. `git -C '<repo_path>' symbolic-ref --quiet --short refs/remotes/origin/HEAD` — `--quiet` is
   required, or a clone whose `origin/HEAD` is unset leaks `fatal: ref refs/remotes/origin/HEAD is not
   a symbolic ref` into the run's output. **Before any command names it, the name must be in the safe
   class**, `^[A-Za-z0-9_][A-Za-z0-9._/@+-]*$` — the class `specs-repo-git.md` §3.2 holds the specs
   repository's branch names to: git allows `$`, `(`, `)`, `;`, a backtick, a quote, `|` and `&` in a
   branch name, and every command that wrote this one, the probe below first, would run what it holds.
   Test it with a program handed the name as one single-quoted argument, each `'` it holds written
   `'\''`, `<name>` being what follows the first `origin/` in what it printed, `remotes/origin/<name>` where a tag, or a
   local branch, is itself named `origin/<name>`:
   `python3 -I -X utf8 -c 'import re, sys; sys.exit(0 if re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._/@+-]*", sys.argv[1], re.ASCII) else 1)' '<name>'`, which exits 0
   where the name is in the class — never with a here-document, which a line of a name a person typed,
   or one a pattern built, could end, running the lines after it. Where it fails, rung 1 has failed —
   go on to rung 2, and never print the name. **It succeeds only where the ref it prints exists:**
   `git -C '<repo_path>' rev-parse --verify --quiet refs/remotes/origin/<name> >/dev/null`, the branch
   it named. Where that probe fails, rung 1 has failed; go on to rung 2. A remote that renames
   its default branch — `master` to `main` — and a clone that then fetches with `--prune` leave
   `origin/HEAD` naming a branch the remote deleted: rung 1 still prints `origin/master` and exits 0,
   while `origin/master` is gone and `origin/main` is what rung 2 finds.
2. `git -C '<repo_path>' rev-parse --verify --quiet refs/remotes/origin/main >/dev/null`
3. `git -C '<repo_path>' rev-parse --verify --quiet refs/remotes/origin/master >/dev/null`

**A command names the ref in full; a text shows it short.** `<ref>`, in each command below and in §4, is
`refs/remotes/origin/<name>`, and `origin/<name>` is how it is shown and what §6 returns: beside a tag, or a
local branch, itself named `origin/<name>`, git reads the short name as that one, and a scan would
describe a tree nobody asked for.

**Rungs 2–3 are existence probes, not name sources.** `rev-parse` prints a 40-character SHA, so a
caller that takes its stdout records a SHA where §6 defines a read-only `scanned_ref` as a ref *name* (`origin/main`).
Redirect the output and use the literal name you probed — the same rule
`dev-workflows:code-handoff` §2.8 states for its own ladder.

`git remote set-head origin --auto` is **not** part of this chain — it writes. An exhausted chain is a genuine `REFRESH_BLOCKED` with reason `cannot resolve default branch on a read-only mount`.

Then record three facts, all pure reads:

- `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<repo_path>' log -1 --format=%cI <ref>` → `ref_committed_at` (§9: a plain `log` runs `gpg.program` where the configuration sets `log.showSignature`, and prints its text ahead of the date)
- `git -C '<repo_path>' rev-list --left-right --count <ref>...HEAD` → `behind` then `ahead`, tab-separated
- `git -C '<repo_path>' branch --show-current` → the working-tree branch name — recorded as `HEAD` on a detached HEAD, where it prints nothing, and where the name is outside the safe class (*Branch names*, below)

**Branch names.** Every branch name a run reads from a repository is held to the safe class rung 1 gives, `^[A-Za-z0-9_][A-Za-z0-9._/@+-]*$`: a default branch's, wherever it is resolved; HEAD's, wherever a command, agent or reference reads it — with `branch --show-current`, never `symbolic-ref --short HEAD` or `rev-parse --abbrev-ref HEAD`, which print `heads/<name>` where a tag has the branch's name; and each name a listing of branches prints, wherever a command, agent or reference reads one. **A listing prints each ref whole**, `git for-each-ref --format='%(refname)'` over `refs/heads` or `refs/remotes`, or with `%(refname:lstrip=<n>)`, never with `%(refname:short)`, which prints `heads/<name>` or `remotes/origin/<name>` wherever a tag or another ref shares the short name, nor as `git branch --list` or `git branch -r` print by default, each name indented and decorated (`* `, `+ `, `origin/HEAD -> origin/main`); each name is tested on its own, any `refs/heads/` or `refs/remotes/origin/` the listing printed taken off first, the rest being the name. Test it as rung 1 does, with the program handed the name as one argument, before any command names it. A default branch's name outside the class counts as unresolved, and the reader's own fallback goes on, as rung 1's does. HEAD on a branch whose name is outside the class counts as detached: where the reader records or switches back to a detached HEAD's commit, `git -C '<repo_path>' rev-parse HEAD`, it does so here, and where it records `HEAD` or `detached`, so here. A listed name outside the class is passed over, as if the listing had not printed it, and no command names it. Such a name is never printed, nor written into a stop or a report: a field or record that would hold HEAD's holds the detached form its reader already uses — the commit, `HEAD` or `detached` — and text that would name any of them reads `a branch whose name is outside the safe class` in its place, a reader that says what a listing held counting each listed name passed over that way.

**A switch takes the name; a read may take the ref.** The chain yields a **ref**: rung 1 prints
`origin/<name>` — `origin/main` — and rungs 2–3 probe `origin/main` and `origin/master`. A caller that
only **reads** a tree, a file or a log may use that ref, in full, as §4 does. A caller that
**switches to** the default branch, or **cuts a branch from** it, uses the branch's **name**: rung 1's
output with its leading `origin/` removed, or the literal `main` or `master` whose ref rung 2 or 3
found. The ref will not do in its place: `git switch origin/main` exits 128 (*"fatal: a branch is
expected, got remote branch 'origin/main'"*), and `git switch -c <new> origin/main` sets `<new>` to
track `origin/main`, where a branch cut from `main` tracks nothing under git's default `branch.autoSetupMerge`. Such a caller is on a writable
clone — read-only mode switches nothing (§2) — so it may go further than this chain: where rung 1
fails, run `git remote set-head origin --auto` and retry rung 1 before rungs 2–3 — it resets an unset
`origin/HEAD` and a dangling one alike to the branch the remote names now — or fall back past rung 3
when the chain is exhausted. Neither is part of the chain, and a caller that does either says so where
it cites this rule. A read by ref on a writable clone (§4, *A writable clone read by ref*) runs that `git remote set-head
origin --auto` too, capped, before the chain rather than where rung 1 fails, and reads at the ref the
chain then yields.

**A switch never makes the branch.** Where no local `<name>` exists — `git -C '<repo_path>' rev-parse --verify --quiet refs/heads/<name>` prints nothing — a caller that switches to the default branch makes it first, from the ref the chain found, with no configuration write: `git -C '<repo_path>' branch --no-track <name> refs/remotes/origin/<name>`. It then sets the upstream best-effort, `git -C '<repo_path>' branch --set-upstream-to=refs/remotes/origin/<name> <name>`, whose failure — a `.git/config` that cannot be written — moves nothing and stops nothing, and only then switches, `git -C '<repo_path>' switch --no-guess --no-overwrite-ignore <name>`. Where it then brings the branch up to date, it names the source, in a fetch and a merge, since `git pull` writes over a file the repository ignores without a word and takes no `--no-overwrite-ignore`: `git -C '<repo_path>' fetch --no-tags origin '+refs/heads/<name>:refs/remotes/origin/<name>'`, then `git -C '<repo_path>' merge --ff-only --no-overwrite-ignore refs/remotes/origin/<name>`; a branch made where `.git/config` cannot be written has no upstream for a bare `git pull` to read either, which exits 1 there for want of tracking information. A switch left to make the branch itself takes git's `--guess`, which writes the upstream as it switches, and where `.git/config` cannot be written — a container that mounts it read-only — git creates the branch, moves the index and the working tree onto its tree, then fails on that write and exits 1 with HEAD where it was: a staged reversal of the branch HEAD stands on, which reads as a switch refused with nothing moved (measured on git 2.43, with `.git/config` held locked). `git switch -c <new> origin/main` fails the same way there, its tracking being a write too. Under this form a switch git refuses moves nothing; the local `<name>` made for it stays at `origin/<name>`, holding nothing of anyone's. **A switch git starts and cannot finish is another case: HEAD stays, and files can be gone or changed.** In a partial clone whose `origin` does not answer, git removes the files the branch it goes to lacks and only then fetches those that branch adds; in any clone, a filter marked required that fails, as git-lfs's does where its server does not answer, or a folder git cannot write, stops it after it wrote others (measured on git 2.56.1; a merge and a pull do the same). **And a hook that fails makes a switch exit non-zero after it went through.** So around a switch, a merge or a pull a caller reads what is changed before it, and after a switch that exited non-zero first where HEAD stands: on the branch it went to, where it did not stand there before, the switch was made. Otherwise it reads again what is changed, and names each path listed now that was not before: a file listed as deleted with `git -C '<repo_path>' restore -- './<path>'`, which puts it back and needs no `origin`, its content being in the clone; one listed as modified with the same command, to be looked at first, since another session can have written it meanwhile; and an untracked one as a file the move may have left, which the next move would stop at. **Nor does the cut that follows make an upstream**: a caller cuts its branch from the default branch with `git -C '<repo_path>' switch --no-track -c <new>`, since a user's `branch.autoSetupMerge=always` makes even a branch cut at HEAD track the branch HEAD stands on, and that write, where `.git/config` cannot be written, leaves the new branch made — and, from a local start whose tree differs, the index and the working tree moved — with HEAD where it was and exit 1. `--no-track` changes nothing under git's default setting.

**Git's output from the calls that reach `origin` is read redacted, or not at all.** `git remote set-head origin --auto`, `git fetch` and `git pull` reach `origin`, and **so does a `git switch` in a partial clone**, which fetches there the files it writes and the clone lacks — a `checkout`, a `merge` and a `restore` do the same; and where such a call fails, git can print `origin`'s URL with the credential it carries. So a caller runs each in a form `workflows-core:session-hygiene` §7 opens to its plugin (*Git's own output from a call that reaches a remote*) — its output discarded, held in a shell variable and printed only through a copy of `redact_text`, or, for a call that moves a checkout, cut to the lines that name files — the exit status read apart from it — and every error line of such a call that a caller quotes or returns, `REFRESH_BLOCKED`'s included, is a line of that redacted output, or `git exited <n>` where the call shows none of git's text.

## 4. Reading at the ref

Two write-free scan targets:

- **The working tree**, with the native `Grep` / `Glob` / `Read` tools.
- **The ref**, via git plumbing that never consults or writes the index, each through §9's call, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<repo_path>'`:
  - enumerate — `ls-tree -r --name-only <ref>`
  - search — `grep -n -e'<pattern>' <ref> -- ':(glob)<glob>'`, which exits 1 where nothing matches. There `**/` also stands for no folder and a glob without a `/` names the top folder alone, so `*.ts` is `**/*.ts`; git knows no braces, so `*.{ts,tsx}` is two such pathspecs.
  - read — `show '<ref>:<path>'`

  Each prints a name as it stands, letters outside ASCII included, so it goes into the next call, and into evidence, as printed. One in double quotes holds a `"`, a `\` or a control character, which git escapes there: undo the escapes, and the quotes, first. One that shows a `�` holds a byte that is no UTF-8, which no call can be typed with: count that file as one git could not read.

**When HEAD is already at the ref and the working tree is clean — `git -C '<repo_path>' rev-parse HEAD` equals `git -C '<repo_path>' rev-parse <ref>`, and `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<repo_path>' changes --untracked-files=normal` prints nothing and exits 0 — scan the working tree natively.** The content is identical and the native tools are better, so the common read-only case costs nothing extra. **HEAD at the ref is not enough on its own**: a read-only mount still carries whatever the host left uncommitted, and a line read from the working tree there is one no commit holds, cited as if it were at the ref. The flag lists untracked files that a `status.showUntrackedFiles=no` in the repository's configuration would hide, and the read writes no index, which a read-only mount refuses. **A non-zero exit counts as dirty**, and so does a line that ends `(in doubt: …)`: an index the mount does not let git read makes the read fail with nothing on its standard output, which an emptiness test alone would take for a clean tree.

Otherwise — HEAD elsewhere, or a dirty tree — read at the ref. If that `grep` is unavailable or fails — any exit but 0 and 1 — fall back to `show` per file over an `ls-tree` shortlist. **A file that fails there too costs only what depends on it**: `code-scanner` marks the theme `error` (its step 5) and scans the others. Where git can read no file at the ref, a scan of a read-only mount returns `REFRESH_BLOCKED`, and a read by ref every theme as `error`, since the choice that refusal offers would read the branch. Say what git could not read in your own words, never git's message (§9, *What a caller shows*). **In a partial clone** — `git -C '<repo_path>' config --get-regexp '^(extensions\.partialclone|remote\..*\.promisor)$' >/dev/null 2>&1` exits 0, its output never shown, since a remote can be named by its URL, credential included — these reads fail on a file the clone never fetched, since none of them fetches it: say so, and that `git fetch --refetch --no-filter origin`, run where the clone can be written, brings every file.

**A writable clone read by ref.** The ref primitives write nothing, so they read a writable clone as well as a read-only one. `code-scanner` reads one that way where its brief sets `refresh.read_default_by_ref` — the session's own repository on a feature branch, say, whose checkout is someone's work in progress — and its step 2 says how: one capped `git fetch --quiet origin`, whose failure leaves the ref as last fetched rather than stopping the scan, and a capped `git remote set-head origin --auto` before §3's chain, whose failure only leaves the chain to resolve the ref without it — the two writes, which move only remote-tracking refs; §3's chain for the ref; no `git switch`, no `git pull` and no dirty-tree gate; and every read through the ref primitives above, never the working tree — not even where HEAD is at the ref and the tree is clean, a shortcut this read does not take, since a working tree someone is editing can change while the scan reads it. §5's escalation does not apply: a writable clone can fetch, so a ref the fetch could not refresh shows as `prep.refreshed: false` with the failure named in `prep.refresh_note`, and `head_divergence.ahead > 0` is the work in progress the read exists to leave out.

## 5. When to escalate

Escalate to the caller — which prompts the user per the `Read-only mount — ref stale or diverged` entry in `escalation-rules.md` — when **either** holds:

- `ref_committed_at` is more than **14 days** old — the host has not fetched recently, so the ref itself is stale; or
- `head_divergence.ahead > 0` — the working tree carries commits the ref does not, so local work is invisible at the scanned ref.

`head_divergence.behind > 0` alone is **silent**: the scan reads the ref, so being behind locally changes nothing. On a read-only mount sitting at the default branch with a recent ref, the run proceeds with no prompt.

## 6. Output contract

`code-scanner` and `diff-summarizer` report these four fields in their `prep` block, always present so a caller never branches on absence:

```yaml
prep:
  read_only:        true | false
  scanned_ref:      <ref name, e.g. "origin/main"; on a writable mount read by ref, the default ref it read, e.g. "origin/main"; on any other writable mount, the branch the prep left checked out — the default branch where it switched onto it, else the one it found — or HEAD's commit where HEAD is detached, or on a branch outside §3's *Branch names* class>
  ref_committed_at: <ISO-8601 timestamp of the ref's newest commit>
  head_divergence:  { branch: <working-tree branch>, ahead: <n>, behind: <n> }
```

`docs-grounder` follows §1–§4 (read-only detection, what to skip, ref resolution, reading at the ref) but returns a digest — `status` / `retrieval` / `docs_references` / `docs_challenges` / `notes` — not a `prep` block; its staleness signal is the 14-day clause in `docs-grounding.md` instead.

Every path an agent returns keeps its documented meaning — relative to the repo root — and denotes content **at `scanned_ref`**, save the uncommitted changes of a writable working tree `code-scanner` read, which no ref holds; §7 says how a caller records them. A read by ref (§4, *A writable clone read by ref*) reads no working tree, so every path it returns is at `scanned_ref` exactly. **`diff-summarizer` reads no working tree** — it diffs the refs it is given — so on a writable mount its `scanned_ref` says only where HEAD stood, and no caller reads it there.

## 7. Caller contract

A caller that reads repository files directly, rather than through one of these agents, must first confirm `HEAD` is at the remote default ref — or cite the content at the commit the next paragraph takes from `scanned_ref` (§9's call with `show '<commit>:<path>'`) where `scanned_ref` is the default ref: on a read-only mount, after a read by ref, or after a prep that switched onto the default branch. On a writable mount whose prep neither switched nor read by ref, `scanned_ref` names whatever branch was checked out, which may be unmerged too. A working tree on an unmerged branch is not released behavior, and citing it as current is the failure this reference exists to prevent.

**A caller that records the ref a scan read — to cite it later, or to measure drift from it — records the commit, never the name.** `scanned_ref` names a branch or a remote ref, and both move: a month later the name points somewhere else, and the claim made against it can no longer be checked. Take it as soon as the agent returns, each value single-quoted, each `'` it holds written `'\''`, and record that: `for p in refs/remotes/ refs/heads/ ''; do git -C '<repo_path>' rev-parse --verify --quiet "$p"'<scanned_ref>^{commit}' && break; done`, which prints the commit and exits 0, or prints nothing and exits 1. The branches are asked for first, origin's before a local one's, since git takes a bare name for a tag's before a branch's, and a local branch can be named `origin/main`: where a tag is named `main` too, `'main^{commit}'` is the tag's commit, which the scan never read. `scanned_ref` is the agent's word: it goes into a command only where §3's *Branch names* class holds it, which a commit id meets too; where it does not, or the loop prints nothing, the commit is recorded as `not recorded`. **And on a writable mount whose working tree the agent read — every writable `code-scanner` scan but a read by ref, which reads none — record what the commit does not hold**: where `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<repo_path>' changes` prints anything or exits non-zero, the working tree the agent read may have carried uncommitted changes, so `with uncommitted changes` goes beside the commit. After a read by ref, the commit is the whole record, whatever the working tree holds.

## 8. Hard rules

- NEVER edit, create, or delete files under `repo_path`. NEVER commit, cherry-pick, reset, rebase, or force.
- NEVER write to `.git` in read-only mode — that includes `git remote set-head`, `git fetch`, `git pull`, and `git switch`.
- NEVER delete an `index.lock`.
- NEVER make HTTPS / REST calls to any git host. All work is on the local clone.
- Read-only mode is never fatal: it degrades to reading at the ref and reports what it did.

## 9. The inert read

**The inert read is a git read that runs no program the repository's configuration names.** A plain `status`, `diff`, `log` or `blame` runs those the configuration names for it — a file-system monitor, a filter, an external diff, a textconv, a hook or gpg among them. The inert read serves any repository but a bare one, read-only or writable; a repository a run makes for its own use needs none. **It binds a read only where that read's own text makes the call below, or names it**: any other read is made as written, and a plain one runs what the configuration names for it. `grep -rlI 'git-read\.py' plugins/*/commands plugins/*/agents plugins/*/references plugins/*/skills plugins/*/scripts plugins/*/hooks` lists the files that name the script; less this file and each plugin's own copy of the script, each is a caller unless it says otherwise.

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<repo>' <subcommand> [<argument>…]
```

Each path is quoted as §0 quotes one, and `.` as `<repo>` is the working folder. `<subcommand>` is one the script's `_READS` lists, or `changes`, the status below; `symbolic-ref`, `branch --show-current` and `remote get-url`, which are neither, run none of the programs above off a terminal and stay plain. No git option goes before the subcommand. The script sets its own, `safe.bareRepository=explicit` among them, and makes no `.git` test, so §0's clone test still comes first where §0 asks for it. **A setting the read itself needs is moved, never dropped**: into an option after the subcommand, as `diff --no-relative` for `-c diff.relative=false`, or into the environment, which the script keeps — `GIT_LITERAL_PATHSPECS=1`, or, from git 2.31 on, `GIT_CONFIG_COUNT` with its `GIT_CONFIG_KEY_<n>` and `GIT_CONFIG_VALUE_<n>`. **Such a setting goes after those the caller gives git the same way, never in their place**: `GIT_CONFIG_COUNT=1` drops every one of them — a `safe.directory` a container or a CI runner sets there among them, without which git refuses the repository — so a call opens `n=$(printenv GIT_CONFIG_COUNT); n=${n:-0}; env "GIT_CONFIG_COUNT=$((n + 1))" "GIT_CONFIG_KEY_$n=<setting>" "GIT_CONFIG_VALUE_$n=<value>"`, then a space and the `python3` above. `${CLAUDE_PLUGIN_ROOT}` is the plugin whose file makes the call, `workflows-core` for this plugin's references and agents, so each plugin that makes it ships its own copy of the script; a Python script loads that copy by path, as its docstring says, and passes the git options its read needs as `settings`. What the script sets is stated in the script alone.

**Exit 125 is a read that was not made, never an empty answer.** Nothing is on its standard output, and a line beginning `git-read:` on its standard error gives each reason, such as a subcommand the script does not serve, an argument that would switch a program back on or write git's output to a file, a configuration git cannot list or override, or a `hash-object` of a path a filter driver applies to. Where the read is made, its output and its exit code are git's own, and `changes` exits 0. git's own messages, unlike a `git-read:` line, can quote a setting git could not read, so where one holds a URL with a credential, a caller that shows git's standard error shows the credential.

**What a caller shows.** No message of git's about a read is printed, quoted, returned or left on the screen: a read of the specs repository takes `2>/dev/null`, one of another repository takes it too or has its message left unquoted, and the run says what git could not read in its own words, `git could not read <what> here`. The same holds for a read left plain: in a partial clone it fetches what the clone lacks, and where that fetch fails git's message can quote `origin`'s URL, any credential in it included. **A read that failed is not an absent file.** Where a `show`, a `cat-file -e` or a `rev-parse` of `<ref>:./<path>` fails, §9's call with `ls-tree --name-only '<ref>' -- './<path>'` tells which it was: a line printed, and the ref holds the file, which git could not read; nothing printed and exit 0, and the ref holds none; any other exit, and git could not look.

**`changes` is the status to act on**: it lists what a plain `git status --porcelain` lists, where the inert `status` answers otherwise, as the first and third bullets below say.

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" -C '<repo>' changes [--untracked-files=no|normal|all] [--] ['<pathspec>'…]
```

Exit 0 with nothing printed is a clean tree, or nothing changed under the pathspecs, save in one state that a plain status lists: a file git stored before a filter covered it, and written again since with the same bytes, which that filter would change. Otherwise each line is one entry: the two status letters, a space, and the path from the work tree's top level as a JSON string in UTF-8, whatever folder `<repo>` is, so ` M "docs/a.md"`, or `R  "<old path>" -> "<new path>"` for a renamed or copied file. A path with a space, a quote or a line break in it is therefore one string on one line; decode it before using it. A line that ends `(in doubt: …)` names a file a filter driver covers that was written since git last looked at it, or a submodule with no other change than such files, and may hold nothing new: say so beside the path, and never count it as certainly changed or as unchanged. `changes` takes no other option. Without `--untracked-files`, the repository's own `status.showUntrackedFiles` decides, as for a plain status, so a test that must see every new file passes `=all`.

**Where an inert read answers otherwise than a plain one**, the script's docstring lists each case. A caller acts on these:

- **A submodule's uncommitted edits do not show** in `status`, `diff`, `diff-files` or `diff-index`, so a clean-tree test made with one of those passes over them. A submodule at another commit shows, even where the configuration ignores it. `changes` lists what a plain status lists, such a submodule included; a script asks the module's `changes()`.
- **In a partial clone, a failed test of existence does not show that something is absent.** An object the clone never fetched stays unfetched: a read of its content fails, and `cat-file -e`, `cat-file --batch-check`, `rev-parse --verify <rev>:<path>` or git's own error can answer as for one that does not exist.
- **An unchanged file under a filter driver can read as changed**, since the read goes without the driver, the operator's own git-lfs included. `changes`, and the module's `changes()`, list such a file only where something wrote it since git last looked at it, and say that it is in doubt; the caller says so beside the path. The command refuses a `hash-object` of its path; the module checks no argument and can return an id git would not record, so a script that wants the id git would store asks `filtered()` first and reports each path it returns as unreadable.
- **`status` leaves the index as it is, but `diff` can write a refreshed one**, as a plain `diff` can, though no hook runs. A caller that must not write uses `diff-files` or `diff-index`, which can list a file that was touched and not changed.
- **`rev-parse --git-path hooks` names `/dev/null`**, never the hooks directory. A plain `git rev-parse --git-path hooks` names it, and runs no program.

**What stays outside**: a fetch, pull or push made on purpose, whose transport the configuration names; a write, which keeps the repository's hooks and filters; and a program a later git learns to run, until the script switches it off.

## 10. A link somebody else made

**Before a run copies a file it was handed, or writes a fixed name in a repository by a shell command, `test -L` fails on the source, on the target, and on each folder of the target below the repository's top, right before the command.** Each name is written with no `/` at its end: with one, `test -L` answers for the folder behind the link. A clone holds whatever links its committers made, and a file a customer sends back can be one. A copy follows a link: it puts what the link names, a key or a token file of the user's, where the run commits and pushes it. A redirection follows one too, and writes wherever it points, creating the file where none stands yet. So do `test -f`, `test -r` and `test -e`: a link to a key file is "a readable file", and a link to nothing is "nothing there". **So a name is free only where `test -e` and `test -L` both fail on it.**

**The path test** makes that test on a path, its last name and every folder between it and the top alike:

```
python3 -I -X utf8 -c 'import os, sys; o = os.path; t = o.realpath(sys.argv[1]); c = [""] + [x for x in o.join(os.getcwd(), sys.argv[2]).split("/") if x not in ("", ".")]; k = next((i for i in range(1, len(c)) if o.realpath("/".join(c[:i]) or "/") == t), len(c)); l = [x for x in ("/".join(c[k:i + 1]) for i in range(k, len(c))) if o.islink(o.join(t, x))] + [".."] * (o.relpath(o.join(t, *c[k:]), t).split("/")[0] in (".", "..")); sys.exit("stopped at %r" % l[0] if l else 0)' '<top>' '<path>'
```

It exits 0 where `<path>` lies below `<top>` and no name of it there is a link, whether or not anything stands at it yet. Otherwise it exits 1 and prints `stopped at '<name>'` on standard error: the first link, by its path below `<top>`, any character that could deceive a reader escaped, or `..` where `<path>` lies outside. `<top>` is the repository's top, `$SPECS_PATH`, or the folder a handed file came in; a link in or above `<top>` is the user's own and is not looked at. Where every folder is a fixed name, a site may write the tests out instead, `[ ! -L '<top>/<folder>' ] && [ ! -L '<top>/<folder>/<file>' ] && …`. Either stands in the same call as the command it guards, before it. **A site carries its own test, and no run reads this section for it**: it is where the rule is stated, and `grep -rnE 'stopped at %r|\[ ! -L|test -L' plugins/*/commands plugins/*/agents plugins/*/references plugins/*/skills` lists the texts that make one.

**A folder below `$SPECS_PATH` that an address resolved to is reached through no link** (`workflows-core:addressing` §3, `reason: link`), so a test written out names only what lies below it. The path test still starts at `$SPECS_PATH`, at no cost, since a switch or a pull made after the address was resolved can put a link where the folder stood.

**In a git repository, a document `require-on-main` let a run read is reached through none either**: that gate stops on a link at the path or on the way to it, and on one the default branch, or the branch it would name for landing, holds there (`workflows-core:phase-handoff` §3.3, row G).

**What the test leaves out**: a hard link, which git does not keep, and the moment between the test and the command, which is one call long and open only to a process on the same machine.

**The Write and the Edit tool** refuse a path whose last name is a link and name the file it points to as the one to write instead. **A run never writes to the file such a refusal names**, save one git tracks in the same repository, which `workflows-core:run-flags` §7 lets it write: it takes the refusal as this section's test having failed. **Every command that loads `workflows-core:run-flags` makes the path test itself**, by its §7, on each file it names itself in the specs repository, a documentation repository or an architecture repository, to read it, to write it or to pass it on, where no test of the command's own, no script and no read at a commit covers it.

**Where the test fails**, and, for a test made by `workflows-core:run-flags` §7, that section's exception for a file or a folder git tracks in the same repository does not let the run go on, the run copies and writes nothing there, and removes neither the link nor what it points to. It names the link by its own path, the one the path test printed, never by what it points to, which is its maker's text, and says what to do: put the file, or the folder, itself in its place, since git keeps a link and never what it points to, so nothing written through one would be in any commit. Nobody's answers are lost to such a stop: a run that keeps a run folder takes them up once the link is gone, and any other tests a place it knows of before its interview begins.
