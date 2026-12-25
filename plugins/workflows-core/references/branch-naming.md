# Branch Naming (shared)

Single source of truth for how a command that creates a git branch in a **code or docs repository** decides the branch name. A branch the family creates in `$SPECS_PATH` is outside it: `phase-handoff.md` §2.2 names that one, under the prefix authority of its §1 rule 3.

**The repository's own documented convention always wins.** This doc's job is to find that convention, fill its placeholders, and supply a name only when the repo documents none.

Commands that consume this: `/implement`, `/fix`, `/document` (keyed mode only — a direct-mode run creates no branch), `/docs-profile`, `/docs-init`, `/docs-brand` (standalone only — an `--inline` run writes on its caller's branch and creates none), `/docs-write`, `/docs-verify` and `/docs-capture` (each once per run, where it cuts rather than continues on a branch), `/upgrade`, `/vuln` (applied by the orchestrator, once per CVE in its Step 1, per the `/vuln` "Git Workflow" spec — `vuln-fixer` creates the branch it is handed and never derives a name), and `/promote-decisions`, `/apply-decisions` and `/init-architecture` (each its branch in the architecture repository).

---

## 1. Resolution order

### 1.1 Read the repo's documented convention (always first)

In priority order, look at the **target repo's** root for `CONTRIBUTING.md`, `CONTRIBUTION.md`, `README.md`, `DOCUMENTATION-GUIDELINES.md`, and `CLAUDE.md` (plus `.claude/`), the first four also as `.adoc`. Grep each for a branch-naming section — case-insensitive, patterns like "Branch name", "Branch naming", "naming your branch".

Extract both the **pattern** and any surrounding **guide** prose; real conventions often state the rule in prose the pattern alone does not capture.

**Every pattern below is quoted from a repository's own file, not written by this plugin.** A real
convention frequently names the tracker its team uses, and this file's job is to *recognise* what it
finds — so a token like `<JIRA-ISSUE-KEY>` appears here as foreign text being matched, never as this <!-- vendor-token-ok: quoted from a repository's own convention file, not this plugin's vocabulary -->
plugin's own vocabulary, and never as something a run emits on its own. The rule this file supplies
when a repository documents nothing (§1.4) names no vendor at all. Example, quoted verbatim from one
repository's `CONTRIBUTING.md`:

```text <!-- vendor-token-ok: verbatim quote of one repository's own CONTRIBUTING.md -->
<your-name-or-initials>/<JIRA-ISSUE-KEY>-<short-branch-name>
<your-name-or-initials>/noissue-<short-branch-name>
```

> Start the branch name with your name or initials. Choose an identifier and stick to it for all branch names.

If a convention is found it defines the name's **shape**. Do not reshape it — save for the one `/` §3's *A taken name* writes as `-`, where git cannot hold the name otherwise — do not add segments it does not have, and do not drop segments it requires. If several patterns are documented, offer them all to the user.

### 1.2 Classify the pattern's segments

For each placeholder in the documented pattern, decide where its value comes from:

**The tokens below are quoted, not used** — the same rule §1.1 states, applied to the recognition
table. They are what a repository's own `CONTRIBUTING.md` may literally write, including a tracker's
name, and this file's job is to match them. Genericising the list would not make the plugin more
vendor-neutral; it would stop the reference recognising the files it reads, and a repo whose
convention says `<JIRA-ISSUE-KEY>` would silently fall through to §1.4's no-convention branch and <!-- vendor-token-ok: quoted from a repository's own convention file, not this plugin's vocabulary -->
get a branch name its team does not use.

| Segment kind | Recognised as | Filled from |
|---|---|---|
| **Identity** | `<your-name-or-initials>`, `<user>`, `<username>`, `<name>`, `<initials>`, `<prefix>` — or guide prose telling you to start with your name/initials | the **identity ladder** in §2 |
| **Issue key** | `<JIRA-ISSUE-KEY>`, `<JIRA-TICKET-KEY>`, `<KEY>`, `<TICKET>`, or a literal `noissue` / `NOISSUE` alternative |  <!-- vendor-token-ok: these are tokens a repo's OWN convention file may literally contain, not this plugin's vocabulary --> the run's already-resolved key; its no-issue literal (matching the documented capitalisation) when the run has no key |
| **Description** | `<short-branch-name>`, `<slug>`, `<name>`, `<rest>` | this command's own slug rule (§3) |
| **Literal** | anything not a placeholder (`feat/`, `docs/`, separators) | used verbatim |

**A pattern with no identity segment gets no identity segment.** Never inject initials into a convention that does not ask for one — a repo documenting `feat/<slug>` must produce `feat/add-oauth`, not `iv-gu/add-oauth`. The identity ladder runs **only** to fill an identity placeholder, or in the §1.4 no-convention case.

### 1.3 Assemble, then confirm or name it

Fill every segment, then confirm the result with the user. Identity strings and slugs are subjective, so the user sees the name before the branch is cut even when it came straight from a documented convention — by this confirmation, or, for a caller *Named in the caller's own question* (below) covers, in a question of that caller's own or a one-line announcement:

```
choices: ["Use proposed name: <name>", "Edit name (you'll be prompted)", "Cancel"]
```

*Edit name* asks for the branch name in plain text and puts the edited name back to this same confirmation.

**The name stays inside `read-only-repos.md` §3's *Branch names* class**, since every later step — the commit's branch, the push, the pull request — writes it into a command. Test it as that section's rung 1 does, with a program handed the name as one single-quoted argument, each `'` it holds written `'\''` — never with a here-document, which a line of an edited name, or of one a pattern built, could end, running the lines after it — before a proposed name is presented and again on each name typed or edited. Before presenting a proposed name, write each letter of a slug made of a description's words without its marks (`ö` as `o`, `ß` as `ss`), as a handoff's branch has it (`phase-handoff.md` §2.2), then drop from it, or from a unit id, every character outside `a-z`, `0-9` and `-`. Where a description in another script leaves nothing, the slug is `change`: git refuses a name that ends in `/`, though it is in the class. A key, a CVE id, a component and a version keep their capitals and dots, each `/` and each character outside the class written `-`: `ACME-77-01-add-oauth`, `CVE-2023-46604`, `upgrade-spring-boot-to-3.2.5`. A proposed name still outside the class — a documented pattern's own text, or an identity §2 read, can put one there — is neither presented nor printed: the run says why and asks `choices: ["Type a branch name (you'll be prompted)", "Cancel"]`, *Type a branch name* asking for one in plain text and putting it to the confirmation above as a proposed name. An edited or typed name outside the class is refused and never printed: the run says why and asks again — the confirmation, with the last name it presented, where it presented one, and otherwise the two-option question — never anything that shows the refused name. That question's *Cancel* does what the confirmation's *Cancel* does; a caller whose own confirmation offers none ends the run there as a *Cancel* at its branch step does, with nothing written, since no branch is cut yet.

**Named in the caller's own question.** Eleven callers put no name to the confirmation above: `/document` (keyed mode), `/docs-profile`, `/docs-init`, `/docs-brand` (standalone), `/docs-write`, `/docs-verify`, `/docs-capture`, `/promote-decisions`, `/apply-decisions`, `/init-architecture` and `/fix`. Each builds the name before a question of its own that it already asks before it cuts the branch — a consent, or an approval of what it will write — and names it there; where it asks no such question before the cut (a question about a dirty working tree is none), it announces the name in one line, `Branch: <name>`, and cuts it. Each caller's text says which it does. A taken name is renamed first, by a suffix or a `-` (§3, *A taken name*), save where the caller resumes a branch of its own by that name. A free-text answer at that question naming a branch in place of the one shown is accepted where it passes the class above and is not taken; otherwise it is refused, never printed, and the question asked again with the reason said. Whether a name so accepted is shown again before the cut is the caller's text to say. The class test above binds these callers too: a built name outside the class is neither shown nor printed, and the run asks the two-option question above, a name typed there accepted where it passes the class and is not taken, in place of being put to the confirmation, which these callers never ask. `/implement` and `/upgrade` confirm the name with the confirmation above, and `/vuln` confirms the names of all its CVEs in one question of its own, once its research has said which it can fix.

### 1.4 No documented convention

Only when §1.1 finds nothing: build **`<prefix>/<key>-<slug>`** on a keyed run — the key the run resolved, so the branch name carries the key for a **person** reading the log or the branch list (`references/implementation-format.md` §3); it is no recovery path for that file's §4 commit scan, which matches a token only as a whole key and so never reads one out of a branch name — or `<prefix>/<slug>` where there is no key. `<prefix>` comes from the identity ladder in §2 (falling back to this command's default in §2.4), exactly one `/` standing after it (`-` where §3's *A taken name* says so), and `<slug>` from §3.

---

## 2. Identity ladder

Used to fill an identity placeholder (§1.2) or the whole prefix (§1.4). Apply in order; **stop at the first check that yields a non-empty value.**

### 2.1 `$GIT_USER_INITIALS`

```bash
echo "$GIT_USER_INITIALS"
```

If set and non-empty, use it **verbatim** (never append a trailing `/` — the caller inserts separators). This is the recommended way to lock one identifier across every workflow and every repository, which is exactly what conventions like example-docs' "choose an identifier and stick to it" ask for. Examples: `GIT_USER_INITIALS=iv-gu` → `iv-gu`; `GIT_USER_INITIALS=ivgu` → `ivgu`.

### 2.2 `git config user.initials`

```bash
git -C '<repo_path>' config --get user.initials
```

Same semantics as §2.1. Set once per repo, or globally with `git config --global user.initials <initials>`.

### 2.3 Inferred from existing branches

```bash
{ git -C '<repo_path>' for-each-ref --format='%(refname:lstrip=2)' refs/heads
  git -C '<repo_path>' for-each-ref --format='%(refname:lstrip=3)' refs/remotes; } 2>/dev/null \
  | grep -vx 'HEAD' | sort -u
```

Local branches as they are, and remote ones with the remote's name taken off, so `origin/iv-gu/x` counts as `iv-gu/x`, once — `sort -u` makes a branch that is both local and pushed one branch of the sample, not two. The sample is every branch: cut to the first 200, it held the first names of the alphabet alone. The specs repository's session branch goes by a name of its own first: where this clone has one in use, `scripts/session-branch.py` goes on with it and guesses nothing, so that a guess that comes out otherwise once others have made branches never leaves session files behind on it (`specs-repo-git.md` §8.1). It goes on with that one ahead of §2.1 and §2.2 too, where they name another, until all it holds is on the default branch, save where somebody else commits to it too (*Initials that change while files wait* there). `branch -a --format='%(refname:short)'`, which this listing replaced, printed `origin/…` for every remote branch and `origin` for the remote's `HEAD`, so a repository with many pushed branches adopted `origin` as an identity.

Scan for `<identity>/<rest>` where `<identity>` is **2–8 characters matching `[a-z0-9][a-z0-9-]*`** — so hyphenated forms (`iv-gu/`, `john-smith/`, `a-hue/`) count alongside unhyphenated ones (`ivgu/`, `jdoe/`, `mz23/`) and the generic prefixes (`feat/`, `docs/`, `fix/`, `chore/`, `feature/`, `bugfix/`, `hotfix/`, `release/`, `story/`).

**The eleven prefixes of the plugin's own specs-repository branches — `idea`, `prd`, `ard`, `spec`, `epics`, `design`, `ready`, `brd`, `frames`, `kb` and `conformance` (`specs-repo-git.md` §2.2) — and `session`, its session branches (`specs-repo-git.md` §8), are never a candidate.** They name branches the plugin cuts for its deliverables, not a person or a team's convention. Counted, they gave a code branch cut inside the specs repository — a direct `/implement` run from there — one of those prefixes, and the plugin then treated the user's code branch as its own.

Adopt a candidate when it accounts for **≥ 30 %** of the sample **and** occurs **≥ 3** times.

Tie-breaking:

- When filling an **identity** placeholder, ignore the generic prefixes entirely — they are not identities.
- Otherwise prefer a **short non-generic** candidate (≤ 6 chars) with ≥ 3 occurrences over a generic one; that is the team convention, and generic prefixes are usually older or external contributions.
- Among equally-ranked candidates of the same kind, prefer the **alphabetically first** for determinism.

### 2.4 Per-command fallback (§1.4 case only)

| Command | Fallback prefix |
|---|---|
| `/implement` | `feat/` |
| `/document` (keyed mode) | `docs/` |
| `/docs-profile` | `docs/` |
| `/docs-init` | `docs/` |
| `/docs-brand` (standalone) | `docs/` |
| `/docs-write` | `docs/` |
| `/docs-verify` | `docs/` |
| `/docs-capture` | `docs/` |
| `/vuln` | `fix/` |
| `/fix` | `fix/` |
| `/upgrade` | `chore/` |
| `/promote-decisions` | `feat/` |
| `/apply-decisions` | `docs/` |
| `/init-architecture` | `docs/` |

A fallback is never valid for an **identity** placeholder — `feat/` is not a name. When §2.1–§2.3 yield nothing and an identity is required, go straight to §2.5.

### 2.5 Mandatory escalation

When the ladder yields nothing, the command MUST ask before creating the branch (canonical wording in `workflows-core:escalation-rules`' *Branch prefix undetected*):

```
"I couldn't infer a branch prefix from $GIT_USER_INITIALS, `git config user.initials`, or existing branches. This command's default is `<fallback>`. What prefix should I use?"
choices: ["Use `<fallback>` (default for this command)", "Use my initials (you'll be prompted for them)"]
```

When an **identity** placeholder is being filled, the fallback choice is omitted — the documented convention requires a real identity, so ask for it directly, in plain text and in one prompt whose opening line names the convention:

```
"This repo's documented convention starts the branch with your name or initials, and I couldn't infer one. Enter your initials (lowercase; 2–8 characters from [a-z0-9-], starting with a letter or digit, e.g. `iv-gu` or `ivgu`), or type `cancel`:"
```

A `cancel` answer — or a blank one, where the host sends it — ends the run before any branch is created. After *Use my initials*, prompt for the value with:

```
"Enter your initials (lowercase; 2–8 characters from [a-z0-9-], starting with a letter or digit, e.g. `iv-gu` or `ivgu`):"
```

Then surface, once, without persisting anything:

> Tip: set `GIT_USER_INITIALS=<initials>` in your shell profile, or run `git config --global user.initials <initials>`, to skip this prompt next time.

---

## 3. Slug (owned by each command)

Used for the description segment (§1.2) or the §1.4 `<slug>`, each written in ASCII by §1.3's rule before anything tests the name, also where a command announces it and asks nothing:

- `/implement` — derived from the description: lowercase kebab-case, max 40 chars, punctuation and special characters stripped
- `/document` (keyed mode) — first 4–6 content words of the PRD summary, kebab-case
- `/docs-profile` — `docs-profile`
- `/docs-init` — `docs-init`
- `/docs-brand` (standalone) — `docs-brand`
- `/docs-write` — `docs-write-<id>` for one unit, or `docs-write-<first id>-and-<n>-more` for a batch, `<n>` the number of its other units, each unit id lowercased with every character outside `a-z`, `0-9` and `-` dropped (§1.3); it never prepends a key, since a unit id is none
- `/docs-verify` — `docs-verify-<id>`, the unit id lowercased with every character outside `a-z`, `0-9` and `-` dropped (§1.3); it never prepends a key, since a unit id is none
- `/docs-capture` — `docs-capture-<id>`, the unit id lowercased with every character outside `a-z`, `0-9` and `-` dropped (§1.3); it never prepends a key, since a unit id is none
- `/vuln` — `<CVE-ID>`
- `/fix` — derived from the ticket's summary where `--ticket` gave one, else from the description, else, on a keyed run taking only fix items, from its first item's symptom, as `/implement`'s is: lowercase kebab-case, max 40 chars, punctuation and special characters stripped; the ticket id never enters it
- `/upgrade` — `upgrade-<component>-to-<version>`, or `upgrade-<first>-and-<N>-more` for a batch
- `/promote-decisions` — `promote-<YYYY-MM-DD>` where the pattern carries an ADR marker of its own (`feat/adr-<slug>`), else `adr-promote-<YYYY-MM-DD>`
- `/apply-decisions` — `apply-<YYYY-MM-DD>`
- `/init-architecture` — `init-<YYYY-MM-DD>`, or `standards-<YYYY-MM-DD>` where it adds standards to a repository that is set up

When the documented pattern has **no** issue-key segment but the run has a key, the commands that are keyed (`/document` keyed mode, `/implement` and `/fix` with a resolved key) prepend it to the slug — `<KEY>-<slug>` — matching `/document`'s and `/implement`'s pre-existing behaviour. In the §1.4 no-convention case the same applies.

**A taken name.** A name is taken where this clone holds a branch of it, its own or one of `origin`'s, or one that git lets no branch of that name stand beside: a branch below the name (`<name>/x`), or one that bears its first part (`fix` for `fix/x`). This prints the full ref of each:

```bash
( set -o pipefail; git -C '<repo>' for-each-ref --format='%(refname)' refs/heads refs/remotes/origin | awk -v name='<name>' '{ r = $0; sub(/^refs\/(heads|remotes\/origin)\//, "", r) } index(name "/", r "/") == 1 || index(r "/", name "/") == 1' )
```

Only exit `0` with nothing printed is a free name: any other exit tested nothing. **Where a branch it prints bears the name's first part, no suffix frees the name**: the suffixed one lies below that branch too, so git refuses the cut, or the host the push. A built name is then written with `-` for the `/` after that part — `fix-x` where `fix` is a branch — and tested again; that is the name from there on, and the confirmation, the question or the line that shows it (§1.3) names the branch in the way. A branch of the specs repository never takes that `-`, since its prefix says whose it is: `phase-handoff.md` §2.2 says where such a cut ends. A name `origin` alone has is as taken as a local one, since the push of a branch cut under it goes to that branch, and lands on it wherever the push is a fast-forward, with every commit the base holds beyond it. `origin`'s branches are the ones this clone last fetched: the test makes no fetch of its own, comes after the one its command makes, and where that failed, or the command makes none, reads what the clone holds and stops nothing. It is one test for every caller, made each time a name is built, typed or edited, and what follows is:

- **A built name that is taken in any other way gets a suffix**: the first 7 chars of HEAD's SHA, `<name>-<short-sha>`, and, where that name is taken too, the lowest free `-<n>` from `-2` after it. The user sees the name with its suffix, in the confirmation, the question or the line §1.3 has the caller show it in.
- **A typed or edited name that is taken** gets the same suffix, or the same `-`, at `/implement`'s and `/upgrade`'s confirmation, which is then put again with it; every caller with a question of its own refuses it and asks again (§1.3).
- **`/vuln` gives no suffix**: a branch by a CVE's name is somebody's work on that CVE already. The `-` above it does write, since a branch named `fix` is work on no CVE. Its one question marks a built name that is taken, saying what becomes of it, and refuses a typed one.

---

## 4. Identity-resolution snippet

```bash
# Resolve the identity / prefix per §2
identity="${GIT_USER_INITIALS:-}"
if [ -z "$identity" ]; then
  identity="$(git -C '<repo>' config --get user.initials 2>/dev/null || true)"
fi
if [ -z "$identity" ]; then
  identity="$( { git -C '<repo>' for-each-ref --format='%(refname:lstrip=2)' refs/heads
                 git -C '<repo>' for-each-ref --format='%(refname:lstrip=3)' refs/remotes; } 2>/dev/null \
    | grep -vx 'HEAD' | sort -u \
    | awk -F/ -v skip='^(feat|feature|fix|bugfix|hotfix|docs|chore|release|story|idea|prd|ard|spec|epics|design|ready|brd|frames|kb|conformance|session)$' '
        { total++ }
        NF>=2 && length($1)>=2 && length($1)<=8 && $1 ~ /^[a-z0-9][a-z0-9-]*$/ && $1 !~ skip { n[$1]++ }
        END { for (c in n) if (n[c] >= 3 && n[c] * 10 >= total * 3) print n[c], c }' \
    | sort -k1,1nr -k2,2 | head -1 | awk '{print $2}')"
fi
# Empty here → §2.4 fallback (prefix case only) AND the §2.5 escalation before branching.
```

`skip` drops the generic prefixes, per §2.3's identity rule, and the plugin's eleven and `session`, which are never a candidate. When resolving a §1.4 prefix rather than an identity, take the generic names out of `skip` and keep the rest. The `END` block is §2.3's threshold — at least 3 occurrences and at least 30 % of the sample — and the `sort` is §2.3's tie-break for an identity, the most frequent first and then alphabetical; a §1.4 prefix also takes §2.3's preference for a short non-generic candidate, which this snippet does not apply. A snippet that printed the most frequent name with no threshold adopted a name seen once.

---

## 5. Hard rules

- ALWAYS run §1.1 before anything else. NEVER hard-code `docs/`, `feat/`, `fix/`, `chore/` or any other prefix as the only option.
- NEVER add an identity segment to a documented pattern that has none, and never drop one the pattern requires.
- NEVER append a trailing `/` to a `$GIT_USER_INITIALS` or `user.initials` value; the caller inserts separators.
- An identity §2.3 infers, or a person types at §2.5, is lowercase and holds `[a-z0-9-]` alone, its first character a letter or digit. One set in `$GIT_USER_INITIALS` or `user.initials` is the user's own, taken as it stands (§2.1): only §1.3's class binds the name it goes into — save on the specs repository's session branch, which takes a set one of that same form alone (`specs-repo-git.md` §8.1). Issue keys keep the documented capitalisation — usually upper-case.
- NEVER silently persist initials supplied through the §2.5 escalation — suggest the env var or git config instead.
- ALWAYS show the assembled name to the user before the branch is cut, even when it came from a documented convention: by §1.3's confirmation, or, for a caller its *Named in the caller's own question* covers, in a question that caller already asks before the cut, or announced in one line where it asks none — never in a second question of its own.
