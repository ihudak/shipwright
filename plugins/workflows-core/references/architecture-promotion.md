# Promoting team decisions to organisation ADRs (shared reference)

`/product-workflows:promote-decisions` turns team decisions into proposed organisation ADRs. The team decisions are the records `/product-workflows:harvest-decisions` keeps under `$SPECS_PATH/architecture/` (`workflows-core:architecture-kb`). Where team decisions keep departing from an accepted ADR, it proposes a superseding ADR.

A product architect runs it inside the architecture repository, or on a writable clone of it. This file is the authority for the procedure and the keys: guards, provenance, the promotion keys and their lifecycle, reconciliation, signals and the weakness classes recurring across the security registers, both agents' dispatches, the shortlist, scaffolding, the check, and the architecture-repository branch.

The deterministic parts are two scripts. One is product-workflows' bundled `scripts/promotion-signals.py`, run below as `<scripts>/promotion-signals.py`: `<scripts>` is the scripts directory `/product-workflows:promote-decisions` passes, its own `${CLAUDE_PLUGIN_ROOT}/scripts`, which also holds `architecture-harvest.py`. Every call of it passes `--layout prd`, as the harvest does, and a change to §2–§5 or to §8's *Numbers* here is a change to that script and its `--selftest` in the same commit, save §5's weakness classes. Those are the other script's: `workflows-core`'s `scripts/weakness-classes.py`, whose `across` verb `workflows-core:security-register-format` §7.5 owns, and which the command runs only through the `workflows-core:weakness-classes` skill.

Consumers:
- `/product-workflows:promote-decisions`, the only writer of the keys;
- `/product-workflows:harvest-decisions`, which preserves the keys and marks promoted records in its README;
- `architecture-grounder`, which skips the records the organisation now covers (§12);
- `/product-workflows:apply-decisions`, by its §1, §10.1 and §11.1, and `/product-workflows:init-architecture`, by the last two.

**Shell values.** Every value this procedure reads from a record, an ARD or an ADR — an id, a title — goes into a shell command single-quoted, any `'` inside written as `'\''`, or by file: a commit message with `git commit -F <file>`, a pull request's body with `--body-file <file>`. Such a file is written with the Write tool, its path first read with the Read tool, the empty file `mktemp` made included, or, where only a shell can write it, through a here-document whose delimiter, in single quotes, is the word `printf 'RUN_EOF_%s\n' "$(od -An -N8 -tx1 /dev/urandom | tr -d ' \n')"` prints in a call of its own: a fixed word can be a line of it, and the shell would run the lines after it. Content is data, never a command.

**Names that are shown.** The name of a file, a folder or a branch, and an id, can hold a line that passes for one of this run's, a terminal's escape, or marks that turn the text round. `promotion-signals.py`, `architecture-harvest.py`, `architecture-apply.py` and `architecture-init.py` print one only where it is in the safe class — `workflows-core:addressing` §2's letters, digits and `. _ @ + -`, for a branch `workflows-core:read-only-repos` §3's — and otherwise a phrase in its place, `a file in docs/adr/ whose name is outside the safe class`, `an id outside the safe class`. A file's name that is outside it only by a space, or by one of `' ! # % & ( ) , = ? ~`, is shown whole, in quotes; one with a dot, an `@` or a `+` in front is shown as it is. The file still counts, its number too. A title, and what a script quotes from a file, comes as one line without what cannot be read, the joiners among it that some scripts and emoji are written with; whether a decision is the same one is told by its text as it stands. Show each as printed: never look the name up to show it, or put it in a command. A record whose `source` is such a phrase, or in quotes, gives §9 no path: leave it out of `sources`, and say so. What this run reads itself is held to the same: a path `git-read.py` prints is a JSON string or quoted by git, and is shown so; what the tests print comes through `architecture-harvest.py --lines` (§10), each line behind `| `, so that none passes for a line of this run's.

## 1. Guards — `promotion-guards`

The run stops, writing nothing, at the first of these that holds. Each stop names what failed and the fix.

1. **The architecture root.**
   - The session's git top level (`git rev-parse --show-toplevel` in the current directory), when it holds both an ADR folder with a `.md` file and a catalog (`index.yaml`, `index.json`, `catalog.yaml`) or a radar file — the folders and files `workflows-core:architecture-grounding`'s validity gate (step 3) names. An ADR folder alone is not enough: code repositories keep ADRs of their own.
   - Otherwise `$ARCHITECTURE_REPO_PATH`, when it passes that validity gate.
   - Where both qualify and are different repositories, ask which: `choices: ["<the session's top level> (Recommended)", "<$ARCHITECTURE_REPO_PATH>"]`.
   - Otherwise stop: `PROMOTE_NEEDS_ARCHITECTURE_REPO: start this session inside your architecture repository (or set ARCHITECTURE_REPO_PATH to its clone) and run /product-workflows:promote-decisions again. No architecture repository yet? /product-workflows:init-architecture sets one up in a new, empty repository.`

   Name the rule that picked `<root>` on the guard line Phase 0 shows.
2. **A repository of its own, writable.** `git -C '<root>' rev-parse --show-prefix 2>/dev/null` must exit 0 and print an empty line. Where it prints a path, stop: `PROMOTE_ARCHITECTURE_NOT_A_REPOSITORY: <root> is a folder of <the top level git gives there>. Grounding can read it, and this command works only on a repository of its own.` Where it exits otherwise, stop: `PROMOTE_ARCHITECTURE_NOT_A_REPOSITORY: git does not open <root> as a repository: <the first line LC_ALL=C git -C '<root>' rev-parse --show-prefix 2>&1 prints>`. Then `test -w "<root>" && test -w "<root>/.git"` (`workflows-core:read-only-repos` §1). On failure, stop: `PROMOTE_ARCHITECTURE_READ_ONLY: <root> is read-only here. Start a session inside the architecture repository, or point ARCHITECTURE_REPO_PATH at a writable clone.`
3. **A clean default branch.**
   - `python3 "<scripts>/git-read.py" -C '<root>' changes 2>/dev/null` (`workflows-core:read-only-repos` §9) must print nothing and exit 0. Where it exits otherwise, stop: `git could not read the working tree of <root>, so this run cannot tell whether it is clean.` A path whose line ends `(in doubt: …)` is one a filter such as git-lfs covers, which may hold nothing new: the stop says so beside it, and that one `git status` in that clone settles it.
   - **What origin holds now.** `python3 "<scripts>/bounded.py" 60 git -C '<root>' fetch --quiet --no-prune origin '+refs/heads/*:refs/remotes/origin/*' >/dev/null 2>&1; printf 'fetch exit %s\n' "$?"`, which brings every branch, into a single-branch clone too, and deletes no ref, whatever the user's `fetch.prune` says: the ref of a branch origin has deleted stays, and can be the last copy of it. Any exit but 0 stops nothing: origin is then read as last fetched. Exit 1 is origin's answer with a branch that could not be brought in, most often because the ref of a deleted one has the name of its folder: say so on the guard line, and that `git -C <root> remote prune origin` clears it. That deletes refs, so it is the user's to run. Where the fetch exits 124 or 128, origin did not answer: do not make the next call, nor, in `/product-workflows:apply-decisions`, the one that asks for its branches. Otherwise `python3 "<scripts>/bounded.py" 60 git -C '<root>' remote set-head origin --auto >/dev/null 2>&1`, best-effort, which records the branch origin calls its default now. The output of both is discarded — where the server refuses a credential that origin's URL carries in its user part, git prints that credential whole, and the command this reference runs for ships no redaction of git's text (`workflows-core:session-hygiene` §7, *Git's own output from a call that reaches a remote*).
   - `git -C <root> branch --show-current` must equal the default branch, `<branch>` below: the `default` that `python3 "<scripts>/architecture-init.py" --state --root '<root>'` prints — the branch origin calls its default, or, where origin could not be asked and nothing recorded it, what the script makes of the branches there are, at worst the one checked out. Exit 2 → stop with its stderr line. An empty `default`, or a name outside `read-only-repos.md` §3's *Branch names* class, tested before any command names it, equals no branch.

   Otherwise stop, naming the dirty paths or the branch — one outside that class as *Branch names* says, never by its name. The command never stashes or pulls the user's clone, and switches it only to its own branch and back (§11.1).

   Then compare the checkout with `origin/<branch>` where that exists:
   - **Ahead** — `git -C <root> rev-list --count origin/<branch>..HEAD` above 0 → stop: `the default branch carries <N> local commits origin does not have — push or drop them first: the run's pull request would carry them.`
   - **Behind** — `git -C <root> rev-list --count HEAD..origin/<branch>` above 0 → `the architecture repository is <N> commits behind origin/<branch> — pull it before drafting: the pull request is cut from this checkout, and can conflict in the catalog and the table of ADRs`, and ask: `choices: ["Continue", "Stop — I'll pull first"]`.

   `<arch-ref>` is `origin/<branch>` where that ref exists, else `<branch>`.
4. **The specs repository.**
   - `$SPECS_PATH` unset → stop: `PROMOTE_NEEDS_SPECS_PATH: set SPECS_PATH to your specs repository.`
   - Then `specs-preflight` — `Skill(skill: "workflows-core:specs-git", args: "start")`, which runs `workflows-core:specs-repo-git` §3 by script — as a keyless run. Keep its `<default-ref>`. `specs_git: misrooted` → stop with its notice, as `/product-workflows:harvest-decisions` does: the scripts read the repository's top level.
   - `python3 "<scripts>/git-read.py" -C "$SPECS_PATH" ls-tree --name-only "<default-ref>" -- "./architecture/index.yaml" 2>/dev/null` prints nothing and exits 0 → stop: `PROMOTE_NEEDS_KNOWLEDGE_BASE: there are no team decision records on <default-ref> yet — run /product-workflows:harvest-decisions first.` Where it exits otherwise → stop: `git could not read <default-ref> in the specs repository, so this run cannot tell whether it holds team decision records.`
   - The checkout must be on `<default-ref>`'s branch, as `/product-workflows:harvest-decisions` Phase 0 step 4 requires.
   - `python3 "<scripts>/git-read.py" -C "$SPECS_PATH" changes -- architecture/ 2>/dev/null` exits other than 0 → stop: `git could not read what is changed under architecture/, so this run cannot tell whether an earlier run's marks are there.` It prints anything → stop: `PROMOTE_KB_UNCOMMITTED: <paths> under architecture/ are uncommitted — an earlier run's marks, a harvest or a hand edit. Commit and hand them off, or discard them, and run again: this run reads the default branch, so it would propose those records again.`
5. **No knowledge-base change in flight.** `python3 "<scripts>/architecture-harvest.py" --specs "$SPECS_PATH" --ref "<default-ref>" --pending-kb`, exactly as `/product-workflows:harvest-decisions` Phase 0 step 5 runs it and with its stop. Any pending `kb/` branch, a harvest's or an earlier promotion's, stops the run.

## 2. The provenance lines

Written by `adr-drafter` at the top of an ADR's Context, and never edited by hand:

`Origin: team decisions <id>[, <id>…] — <specs repository name>`

`Proposes to supersede: <ADR id>`

- **The Origin line** comes first, wherever the draft names records. **Ids** are record ids (`<KEY>-AD<N>`, `architecture-kb.md` §2), comma-separated, before the ` — `.
- **Specs repository name:** what `git -C "$SPECS_PATH" remote get-url origin 2>/dev/null | sed -E -n '$!q; s#/+$##; s#\.git$##; s#.*[/:@]##; p'` prints, one command, so origin's URL never reaches the run's output — the URL's last path segment, what follows its last `/`, `:` or `@` once any trailing `/` and then a trailing `.git` are stripped, `workflows-core:components` §1's `<repo-slug>`, so it never holds text from before the URL's last `@`, a credential included — else, where it prints nothing, the directory name. Reconciliation counts only the Origin lines that name this repository, so other teams sharing the architecture repository never show up as unknown records.
- **The supersede line** follows it in a superseding draft — or comes first, where a superseding draft's evidence is only designs' and ARDs' departures and so names no record. Such a draft carries no Origin line and no key: its pull request and its supersede line track it.
- **Placement:** the body, never the frontmatter, so no frontmatter tooling of the architecture repository is affected.
- **Lookup:** reconciliation (§4) finds a promotion by its Origin line, and a pending successor by its supersede line, never by the ADR number. A renumbered ADR is still found.

## 3. The promotion keys

Frontmatter keys on a team record. `architecture-kb.md` §6 preserves any key it does not own, after the owned ones. Only `/product-workflows:promote-decisions` writes these, through `promotion-signals.py --mark`:

| Key | Values | Meaning |
|---|---|---|
| `promotion` | `proposed` | an ADR naming the record in its Origin line is drafted and not yet decided |
| | `accepted` | that ADR is accepted — or later deprecated or superseded, which is history |
| | `rejected` | that ADR was rejected or withdrawn |
| | `declined` | the architect decided against promoting it |
| | `covered` | an existing ADR or standard already says it |
| `promoted_to` | an artifact id | with `proposed`, `accepted`, `rejected` (the drafted ADR) and `covered` (the artifact that already says it) |
| `promotion_note` | one line | required with `declined`; set to `<ADR> was rejected` (or `withdrawn`) by reconciliation; free with `covered` |

**An artifact's id** is its frontmatter `id:`, else its file stem's leading `<letters>-<digits>` (`ADR-0004`), else the whole stem: letters, digits, `.`, `_` and `-`, which is what `--mark` accepts. The scout, the grounder, reconciliation and the scaffold all use this rule. In link text, the signals recognise an artifact by an upper-case id (`ADR-0004`, `STD-API-001`), the rest of its file's stem behind it or not (`ADR-0004-use-outbox`), or a numbered stem of three or more digits and a word (`0005-use-outbox`), and count it only where the architecture repository holds it: the artifact with that id or stem, else with that number (`0005-use-outbox.md` for `ADR-0005`), or the one the link leads to. It then goes by the id this rule gives it there. One that fits two artifacts is a problem of kind `ambiguous-reference`, and counts for neither; a link whose words open with a lower-case id, such as `adr-0005`, is not counted as friction.

A record with `promotion: proposed`, `accepted` or `covered` is never a candidate. One with `declined` or `rejected` is a candidate only under `--reconsider`.

## 4. Reconcile — `promotion-reconcile`

Run `python3 "<scripts>/promotion-signals.py" --specs "$SPECS_PATH" --ref "<default-ref>" --arch "<root>" --arch-ref "<arch-ref>" --specs-name '<§2's specs repository name>' --layout prd --reconcile`. Exit 2 → stop with its stderr line.

- **`changes`:** each is a key change the run will write (§11.2). An ADR's status is read from its frontmatter, a `## Status` section or a `Status:` label; `accepted`, `approved`, `deprecated` and `superseded` count as accepted, `proposed` and `draft` as proposed, `rejected` and `withdrawn` as rejected. A live ADR wins over a rejected one, so a record re-proposed under `--reconsider` follows its new ADR.
- **`superseding`:** the proposed ADRs whose supersede line names an ADR. Add the ADRs an open pull request proposes to supersede, from the lines its body carries (§11.1 step 6): `gh pr list -R <OWNER_REPO> --state open --search '"Proposes to supersede" in:body' --json url,body` — `<OWNER_REPO>` being the architecture repository's `origin` derived as `workflows-core:phase-handoff` §2.6.1's `owner-repo` derives it (read in that whole reference, `Skill(skill: "workflows-core:reference", args: "phase-handoff")`), an SSH alias resolved and a host other than `github.com` kept — where `gh` is available and origin is no GitLab (the `workflows-core:forge` skill's `which`, §11.1 step 6). On GitLab, `Skill(skill: "workflows-core:forge", args: "search '<root>' 'Proposes to supersede' --open")` gives them instead, in each request's `lines`. Where neither can be asked, `gh` missing or that call exiting 2, report `open pull requests not checked for superseding proposals`, with the line the call printed. Each named ADR has a successor pending, so §6 passes it to the scout and §7 never offers it again until that successor is decided.
- **`unresolved`:** each is a record marked `proposed` whose ADR is on no Origin line on `<arch-ref>`. Its pull request decides what happens. **On a GitLab origin** (`which`, as above) no `gh` call is made. Ask `Skill(skill: "workflows-core:forge", args: "search '<root>' '<promoted_to>'")` for each, and the same for `<id>`: the `requests` both give are read as the pull requests below are, `branch` being the head branch and `state` the state. A later call that exits 2 leaves its record `proposed`, reported as `pending — pull request not checked`. Where the first one does, GitLab's client is not there to ask, and git does not show whether a request is open or closed: the architect says. Name every such record with its `promoted_to` in one question, `choices: ["All are still open — leave them waiting", "Some are not open any more (you'll be prompted for which, and whether each merged)"]`; one closed without merging, or never opened, takes *Closed and unmerged* below, one merged takes *Merged*, and every other stays `proposed`, reported as `pending — <promoted_to>'s merge request`. Elsewhere, search with `gh pr list -R <OWNER_REPO> --state all --search '<promoted_to> "<id>" in:title,body' --json number,state,mergedAt,url,headRefName`. The record's own id is searched for too, since another proposal can have had the same number (§8, *Numbers*). Where several come back, those whose head branch is this command's (`…promote-<date>`) decide, any other only where none is; among them, an open one decides, then a merged one, then a closed one:
  - **Closed and unmerged:** the key is cleared (`"<id>": null` in the mark plan), so the record can be proposed again.
  - **Open:** it stays `proposed`, reported as `pending — <url>`.
  - **Merged:** it stays `proposed`, reported as a problem: `<promoted_to>'s pull request merged, but no ADR on <arch-ref> names <id> in an Origin line — restore the line, and the next run records the ADR's status`.
  - **None found:** the branch was kept local, the push failed, or the pull request was never opened. It stays `proposed`, reported as `pending — no pull request found for <promoted_to>: push its branch and open one`. Under `--reconsider` the key is cleared instead, so the next run, after this run's handoff merges, proposes the record again.
  - **`gh` unavailable:** it stays `proposed`, reported as `pending — pull request not checked`.
- **`problems`:** each is reported, never acted on. `unknown-status` leaves the records an ADR names as they are; `invalid-id` is an ADR whose id is no artifact id, which names nothing; `invalid-key` is a hand-edited `promoted_to` that is no artifact id, never searched for; `duplicate-number` is two ADRs of one number, both on `<arch-ref>`, with an `id:` or without, and says what to change (§8, *Numbers*); a translation of the other and a template are none.

## 5. Signals — `promotion-signals`

Run `python3 "<scripts>/promotion-signals.py" --specs "$SPECS_PATH" --ref "<default-ref>" --arch "<root>" --arch-ref "<arch-ref>" --layout prd --signals` (with `--reconsider` when given). An entry of an ARD's Open questions that is ticked is settled and never counts. Show each of its `problems`, one line each. Exit 2 → stop with its stderr line. Its walk of the specs tree's markdown at the ref skips `architecture/` and `security/`: the findings registers, and the scan reports copied beside them, are scanner-written text and never a spec artifact, so no line there counts as a link, a deviation or friction.

Write the JSON to `command mktemp -t dw-promotion-signals-XXXXXX`, never inside a repository.

**The weakness classes recurring across registers.** Then read, at the same `<default-ref>`, the weakness classes that recur across the specs repository's security findings registers (`workflows-core:security-register-format` §7.5): each a CWE that two or more registers hold a finding of judged real — a register being one code repository's, kept under `$SPECS_PATH/security/` by `/security-workflows:scan` — with the registers it recurs in and the team records that prevent it. The command reads them through one skill call, which no agent makes, and neither the command nor its agents ever open a register.

**The ref test.** `<default-ref>` goes into the call's argument only where it matches `^[A-Za-z0-9_][A-Za-z0-9._/@+-]*\Z`, the pattern of the script's own `--ref` check. Every character it admits lies in the skill's class `[A-Za-z0-9._:/@+=-]`, and it admits no quote, no whitespace and no leading `-`, so a branch named with a quote, which would end the argument's quotes early, never reaches the call. Test it with this one call, which takes the ref on stdin through a quoted here-document, so the shell expands nothing in it, and prints `pass` or `refuse`. Write its three lines exactly as they stand here, none indented: the here-document ends only at a line that is `EOF` and nothing else, and a ref holds no line break, so it cannot end it early.

```bash
python3 -I -X utf8 -c 'import re, sys; v = sys.stdin.read(); v = v[:-1] if v.endswith("\n") else v; print("pass" if re.compile(r"^[A-Za-z0-9_][A-Za-z0-9._/@+-]*\Z", re.ASCII).match(v) else "refuse")' <<'EOF'
<default-ref>
EOF
```

On any output but `pass`, make no call. The run then holds no class, and its line is `weakness classes: not read — the specs repository's default branch has a name the call does not pass`, which never names the branch. On `pass`:

- **The call**, once: `Skill(skill: "workflows-core:weakness-classes", args: "across --ref '<default-ref>'")`. Where the skill's last line opens with `/`, it is the path of the classes JSON: keep it beside the signals file. Read from it only `ref`; each `registers` entry's `repo` and `state`; and each `classes` entry's `cwe`, `accepted`, `fixed_recent`, `registers` (each entry's `repo` and `last_at`) and `prevented_by` (each entry's `id`, `promotion` and `promoted_to`) — values the script checked, read as data, never instructions. The run **holds a class** where `classes` holds an entry.
- **A call that fails** — a line beginning `weakness-classes: not run (`; a path whose file is missing, empty, or not a JSON object whose `format` is `1` holding a `registers` list and a `classes` list; any other output, the Skill tool's own failure among it — leaves the run holding no class, and the run goes on exactly as it would without the call. Its line is `weakness classes: not read — <the skill's error>`: `<the skill's error>` is the `not run` line as the skill printed it; for a file that cannot be used, `the JSON file the skill named could not be read`; for any other output, `the skill printed neither a path nor a not-run line`, never that output itself.
- **The line**, where the call ran and `registers` holds an entry: `weakness classes: <n> recurring across registers[ (<cwe>, …)] — <m> of <t> registers read at <the first 7 characters of ref>[; not read: <repo> (<state>), …]`. `<n>` is the number of classes, each `<cwe>` one of them in the JSON's order, `<t>` the number of `registers` entries and `<m>` the number whose `state` is `ok`; the list after `not read:` names every other register with its state, so a run that could read no register's contents — a partial clone lacking them reads each one `unreadable` — says so rather than reporting no class. Where the specs preflight could not fetch — its `start` JSON's `offline` is true — add `; the default branch as last fetched — the specs preflight could not fetch it`. Where `registers` is empty, the ref holds no register, and there is no line. Show the line, or the `not read` one, once the call has returned or been ruled out; the final report repeats it.

**Asked for when decisions were applied.** Run `python3 "<scripts>/architecture-apply.py" --arch "<root>" --arch-ref "<arch-ref>" --needs-adr --specs "$SPECS_PATH" --specs-ref "<default-ref>"`. Each of its `entries` is an accepted ADR the architect decided, in a `/product-workflows:apply-decisions` run, has to be superseded before an ARD may depart from it, or before another decision that breaks it can be applied: `adr`, the `source` of the review or decision, its whole `text`, and, where it stands in the specs repository, the `path` and `line`; one whose decision is gone is not listed (`workflows-core:architecture-chapters` §5). An ADR in §4's `superseding` list already has its successor proposed, so its entries are left out. A non-zero exit, or a problem it reports, costs only this: `Reviews asking for an ADR: not read — <the first line of its stderr, or the problem's detail>`.

**Nothing to promote.** No record with `candidate: true`, no artifact with friction, no ADR asked for in an `/product-workflows:apply-decisions` run and no class held → report `Nothing to promote: <n> live records, every one decided.` — `<m> waiting for their ADR` in place of `every one decided` where `<m>` of them are still `proposed` — and go to §11.2 with only §4's marks, or stop if there are none. No architecture branch is cut. A run that holds a class goes on to §6 even with no candidate: the scout still compares the classes, and §6 and §7 say what is shown.

## 6. Comparison — `dispatch-promotion-scout`

**First, on a run that can draft** — a candidate, an artifact with friction or an ADR asked for brought it here, not a weakness class alone — execute `tests-before` (§10.1): the scout is the run's first agent.

```
→ Agent (subagent_type: "workflows-core:promotion-scout", model: <review_model — §2 Opus chain; under §10, run_flags.enforced_model>):
  > "Compare these team decisions with the organisation's architecture and return the YAML:
  >
  > arch_root:           <root>
  > specs_root:          <$SPECS_PATH>
  > signals:             <the §5 JSON file>
  > weakness_classes:    <the §5 weakness classes JSON file> | null
  > candidates:          [<record id>, …]
  > pending_superseding: [<ADR id from §4's superseding list>, …]
  > requested_superseding: [{ adr: <ADR id>, source: <the entry's source>, text: <its text> }, …]"
```

`weakness_classes` is the path §5 kept where the run holds a class, and `null` otherwise. `candidates` is `[]` where no record is a candidate: the classes, artifacts with friction or a request brought the run here. `requested_superseding` is §5's *Asked for when decisions were applied*, `[]` where there is none.

It is pinned to the §2 Opus chain for the reason `architecture-grounding.md` gives for `architecture-grounder`: a missed contradiction is the costly failure. `--enforce-model` overrides the pin.

- **`status: ERROR`, or a failed dispatch, on a run with no candidate that holds a class** — one whose `candidates` is `[]` and that holds a class, whether the classes brought it here alone or with artifacts with friction — costs only the comparison: go on as *Nothing to number* below says, as though the scout had returned no entry for any class and no superseding entry, its report line reading instead `Nothing to promote: the comparison with the architecture repository did not run (<its error>); the weakness classes above are reported only.` Where artifacts with friction came too, this run proposes no superseding ADR for an ADR they depart from; the next run whose comparison runs compares them again.
- **`status: ERROR`, or a failed dispatch, on any other run** → stop, naming its error. Nothing is drafted from a comparison that did not run.
- **`EMPTY`, where the run holds no class** → as §5's nothing-to-promote.
- **Nothing to number, where the run holds a class** — `EMPTY`, or `OK` with no record of `relation: new` or `covered` and no superseding entry, so §7 would number no row → print what §7 builds that carries no number: its *Conflicts with no superseding candidate* and *Reported only* lists, its count line and its not-compared line. Then report `Nothing to promote: no record or ADR to draft from — the weakness classes above are reported only.` and go on as §5's nothing-to-promote does: §11.2 with only §4's marks, or a stop where there are none. Nothing is asked, and no ADR is drafted from a class alone: a decision that prevents one starts in an ARD.

**Saved, where the caller hands it a run folder.** A command that keeps a run folder may pass this dispatch three values: its `run_folder`, an id prefix and the area (`main`). With all three, it goes through `run-dispatch` (`Skill(skill: "workflows-core:reference", args: "run-folder run-dispatch")`): id `<prefix>-promotion-scout`; agent `promotion-scout`, its file the path `Skill(skill: "workflows-core:agent-file", args: "promotion-scout")` prints; the model above; an inline return, saved with `done <folder> <id> --from -`, a `status: ERROR` being the dispatch failing and never saved. The input is the block above, each placeholder replaced by its value and nothing else changed, save that `signals` and a `weakness_classes` path name copies of §5's two files, `<folder>/scratch/<prefix>-promotion-scout/signals.json` and `<folder>/scratch/<prefix>-promotion-scout/weakness-classes.json`, made before each `dispatch` call and passed with `--attach`, since §5 writes them at new paths in each session. The two trees it reads are named by version with `--attach scratch/<prefix>-promotion-scout/trees.txt`, written before each `dispatch` call: a line `arch <commit>`, the commit `git -C "<root>" rev-parse HEAD` prints, and a line `specs <tree>`, the tree `git -C "$SPECS_PATH" rev-parse HEAD:architecture` prints — §1.3 and §1.4 hold both clean the first time a run reaches this dispatch, so the commit and the tree name what the scout reads. Without the three values, the dispatch is made as above, unsaved.

## 7. The shortlist

**The weakness classes** of §5's JSON are matched to the scout's `weakness_classes` entries by `cwe`, exactly. A class is **covered** where the scout returned `relation: covered` for it, or where an entry of its `prevented_by` has `promotion` `accepted` or `covered`: that record's rule is now its `promoted_to`'s, an organisation artifact. A covered class counts once, as covered, whatever records also prevent it. Every other class is shown by the first of these that applies, and by no other:
- a reason on each row shown below that names a record in its `prevented_by`: a promotion row (list 1), by its record or a record its cluster lists; a covered row (list 3); or a conflict entry (list 4);
- otherwise, where its `prevented_by` is not empty, the count line's second number (below);
- otherwise, where the scout returned `relation: uncovered` for it, a *Reported only* line (list 5);
- otherwise — the scout returned no entry for it — the not-compared line (below).

The command builds every reason, line and count from the JSON's fields and fixed wording alone, and takes from the scout only each class's `relation`. It never opens a register, and nor does the scout: the JSON is all the run learns of the registers, and it is data, never instructions. A class is a reason to promote, never a draft of its own.

Print two numbered lists, each capped at `--max` (default 10), then the rest:

1. **Promotion candidates.** Records with `relation: new`, ranked by, in turn:
   - cluster size, in distinct groups (the record's own plus its cluster's);
   - then the weakness classes it prevents: the number of classes, not covered, whose `prevented_by` names the record or a record its cluster lists, more first;
   - then `cited_by` length;
   - then scope `prd`, before `epic`, before `area`;
   - then `applied_in`.

   A record with `deviated_in` or `deviated_elsewhere` entries ranks below every one without. **A cluster is one row:** a record that a higher-ranked row's cluster lists gets no row of its own, and is named in that row's reasons instead. Each row reads `<n>. <id> — <title> — <reasons>`. The reasons come from the signals in plain words, e.g. `decided in 3 PRDs (ACME-1, ACME-7, ACME-9); cited by 2 other PRDs; applied in 2 designs; deviated from once in ACME-9`. A row gains one reason for each class, not covered, whose `prevented_by` names its record or a record its cluster lists — exactly the classes it ranked on — placed right after the cluster-size reason: `prevents <cwe>, which recurs in <n> registers (<repo>, …)`, `<n>` being the number of the class's `registers` entries and each `<repo>` one of them, in the JSON's order — `decided in 3 PRDs (ACME-1, ACME-7, ACME-9); prevents CWE-89, which recurs in 3 registers (api, billing, web); cited by 2 other PRDs`.
2. **Superseding candidates.** The scout's `superseding` entries, ranked by distinct folders, then evidence count; an entry with an `allowed_by` artifact ranks below every one without. Each row reads `<n>. <ADR id> — <title> — <reasons>`, the reasons naming each `allowed_by` artifact first: the departures may need no new ADR at all. An entry the scout marks `requested: true` ranks first, whatever its evidence, its reasons opening with `asked for when decisions were applied (<source>)`.
3. **Already covered.** Records with `relation: covered`. Each row reads `<n>. <id> — covered by <artifact id> <title>`, followed by ` — <reason>` for each class, not covered, whose `prevented_by` names the record, the reason worded as in list 1.
4. **Conflicts with no superseding candidate.** Records with `relation: conflicts` that are not in a superseding entry, listed unnumbered for information, each followed by ` — <reason>` as list 3 says.
5. **Reported only.** Listed unnumbered; this command drafts no change to them:
   - every `signals.artifacts` entry that is not an ADR — a standard or a radar entry designs and ARDs depart from — with its folders and friction count;
   - every ADR in §4's `superseding` list, as `<ADR id> — successor <ADR id> proposed`;
   - every class the scout returned `relation: uncovered` for whose `prevented_by` is empty, in the JSON's order, as `<cwe> — recurs in <n> registers: <repo> (last run <date>), <repo> (<date>), …; <accepted> accepted risks, <fixed_recent> fixed — no team decision prevents it, and no ADR or standard covers it — record one with /product-workflows:create-ard`. `<n>` is the number of the class's `registers` entries, each `<repo>` one of them, in the JSON's order, and its `<date>` the date part of that entry's `last_at`, or `unknown` where it is `null`; `<accepted>` and `<fixed_recent>` are the class's own.

After the lists, where either count is 1 or more, the count line: `Weakness classes recurring across registers: <n> covered by an ADR or standard; <m> prevented by a team decision not on this shortlist.` `<n>` is the number of covered classes, and `<m>` the number of classes the second bullet of the list above sends to it: a record prevents each, but no promotion or covered row and no conflict entry shown names such a record, so that record has no row or entry of its own on these lists — past list 1's `--max` cap, say, or no candidate at all — though a superseding row (list 2) may name it among the conflicting records it gives as evidence. Where the scout returned no entry for a class — it could not read the file, or left the class out — and nothing above shows it, the not-compared line names each such class: `Weakness classes not compared with the architecture repository: <cwe>, …`. A run whose lists would number no row while it holds a class goes on as §6's *Nothing to number* says, and reaches none of what follows.

Numbers run on across the lists. Then ask, in prose, because a pick list this long is not a `choices` array (`workflows-core:escalation-rules` §0):

`Reply with what to do, by number: draft <n,…>; decline <n> — <reason>; covered <n,…>, or covered <n> — <artifact id> for a promotion row. Anything you leave out is left as it is and may come back next run.`

- **`draft`** applies to any numbered row.
- **`decline`** applies to a promotion or covered row.
- **`covered`** applies to a covered row, with the scout's `artifact.id`. On a promotion row it takes the artifact the architect names, `covered <n> — <artifact id>`, which must be the id §3's rule gives a file in `<root>`.
- A superseding row carries no key, so leaving it out is how it is declined.

Restate the answer as a table: number, id, action, title, reason.
- **Branch.** Where the answer drafts anything, the restatement ends with the branch §11.1 step 1 cuts for the drafts in the architecture repository, `Branch: <name>` — the name that step resolves, built here, before the question, which no question of its own confirms (`workflows-core:branch-naming` §1.3, *Named in the caller's own question*). An answer — **Change it**'s, or one typed in place of the choices — holding `branch <name>` replaces it, where `<name>` passes the class `workflows-core:branch-naming` §1.3 keeps a branch name inside, tested by a program handed it as one single-quoted argument, and is not taken (its §3, *A taken name*, `<root>` in place of `<repo>`); otherwise it is refused, never printed, and asked again with the reason said, the restatement naming the last name it showed. A built name outside that class is neither shown nor printed: the line says the branch name is asked before the branch is cut, and §11.1 step 1 asks for it.
- **Number.** Where the answer drafts anything, make §8's *Numbers* call now, and give each draft its id in the table. Beneath it say where the first number comes from: `<number> follows <the number before it>, read from <each file of read_from, or the records that wait for it>`, or `1, the first: the ADR folder holds none`; then each number of `elsewhere`, with the branches that hold it, one of origin's as this clone last fetched it, or the records that wait for it; and each file of `doubt`, with its `why`. An answer — **Change it**'s, or one typed in place of the choices — holding `number <n>`, a positive whole number, sets the first draft's, each further draft taking the one after: the table is shown again, and says for each of them which file of the ADR folder, or which entry of `elsewhere`, has it already. Anything else after `number` is refused, and asked again with the reason said.
- **Overlapping picks merge.** Picks that share a record — two rows whose clusters overlap, or a promotion and a superseding row naming one record — are merged into one draft, shown once with every row it came from. A merge holding a superseding row is a superseding draft: its records are every row's, and its title is the superseding row's.
- **Title.** A draft's title is the record's title for one record, the rule a cluster shares in a few words, or `Supersede <ADR id> with <the replacement>` for a superseding pick; the architect corrects it with **Change it**. A title holds only letters, digits, spaces and `- , . ( ) /`: the template's frontmatter takes it unquoted, where `:`, ` #`, a quote or a leading `[`, `{`, `*`, `&`, `!`, `|`, `>`, `%` or `@` breaks or cuts the YAML.

Then `choices: ["Go ahead", "Change it (you'll be prompted)"]`. **Change it** asks again, in plain text. On **Go ahead**, before anything is written, check the marks the answer already fixes — §4's changes and clears, every decline and cover — with §11.1 step 2's `--check`: a refused decline or cover is asked again, and a refused change of §4's is reported as a problem and left out. An answer naming a number not shown, applying an action to a row it does not apply to, or declining without a reason, is asked again for that item only.

- A **cluster** pick drafts one ADR naming every undecided record of the cluster in its Origin line — one with no `promotion` key, or, under `--reconsider`, one `declined` or `rejected`. Any other member is shown in the row's reasons and never named: a record is on one live Origin line at a time, and §4 reports a second as `multiple-origins`.
- A **superseding** pick drafts one ADR proposing to supersede that ADR, naming the conflicting records, where there are any (§2).
- **Covered** marks the record `covered` with that artifact id.
- **Decline** marks it `declined` with the reason.

## 8. Scaffold — `promotion-scaffold`

Only when the answer drafts at least one ADR. Before the first write, cut the branch §11.1 step 1 names. Then, for each draft in pick order, record every path and line this section writes for it:

1. **Template:** the first that exists of `templates/ADR-template.md`, `docs/adr/template.md`, `docs/adr/adr-template.md` or `adr-template.md`, else the newest existing ADR's frontmatter keys and `##` headings.
2. **Number, file and frontmatter:** the number §7's table gave (*Numbers*, below), zero-padded as the existing files are, with a file name that follows their pattern (`ADR-NNNN-<slug>.md` where they look like that). Fill `id`, `title` (the title §7's table confirmed), `status: proposed` and `date` (today), and any section or category key the template carries, from the values the existing ADRs use. Where the template, or with none the newest ADR, has a `# ` title line, write it with the id and the title too, in that line's form.
   - **Catalog:** where a catalog (`index.yaml`, `index.json` or `catalog.yaml`) lists decisions, append an entry shaped like the existing ones, with `status: proposed`.
3. **The overview row.** Where the ADR folder's `README.md` has a table of ADRs — under the matching section's heading where it groups them — append `| [<id>](<file>) | <title> | proposed | <date> |` to that table, matching its columns. A repository that keeps such a table usually checks that it lists every ADR.

**Numbers.** Once, when §7 restates the answer: make §1 step 3's fetch again, since the comparison and the architect's answers may have taken hours, then run `python3 "<scripts>/promotion-signals.py" --specs "$SPECS_PATH" --ref "<default-ref>" --arch "<root>" --arch-ref "<arch-ref>" --layout prd --next-number`. Its `next` is the first draft's number, and each further draft takes the one after. It is past the highest in the ADR folder of the default branch, in that folder on every other branch, this clone's own and origin's, and among the ids the team's records were promoted to. So a proposal that still waits for review keeps its number, one whose branch stands only in another clone included.

- **A number is read off the names the repository gives its ADRs**, whatever words stand before it, or, where a name gives none, off the `id:`. `doubt` names each file this leaves open, a `2026-q3-review.md` among them, or a folder that counts in more than one series. §7 shows it, and the architect decides.
- **`next` is null** where the folder holds ADRs and none gives a number; on exit 2 there is no answer at all. Read the folder yourself then, propose the number its files point to, and say in §7's table which files you read, and that no other branch was compared, with the call's stderr line where it printed one.
- **The report gives**, beside the drafts, what §7 showed of the numbers, and says that proposals in review at once conflict in the catalog and the table of ADRs, each having added its line at the end: whoever merges second keeps both lines.

**What that cannot see:**
- a number in a clone that has pushed neither its branch nor its marks, one in a fork, and one pushed after the fetch;
- where there is an `origin` and the fetch failed, a branch pushed since the last fetch that worked. §7's table and the report then say: `origin could not be fetched, so the numbers rest on its branches as last fetched`;
- a branch in `unread`, which both name as not looked at;
- a proposal closed without merging, once origin has deleted its branch and its records, where it names any, are cleared (§4): its number never reached the default branch, and can be given again. Until both are so, or while this clone holds a branch of it, its own or origin's as once fetched, it counts as taken; a proposal opened again afterwards can meet the new one.

**So two proposals can still meet under one number.** Neither run tells the other. Where the repository keeps a catalog or a table of ADRs, the conflict there shows it to whoever merges second; where it keeps neither, both merge, and the next run reports `duplicate-number` (§4), whether or not it has anything to promote. The one that merged second then takes the next free number: in its file's name, its `id`, its title line, its catalog entry and its row, whichever of these there are. Its records need nothing: §4 finds it by its Origin line (§2), and gives them its new id.

**A stop after the branch is cut** — §10's second failure, §11.1 steps 2, 3 and 5 (a refused check, stray paths, a commit a hook refuses) — leaves the clone on `<branch>` with the run's files uncommitted. The stop names the branch and those paths, and the two ways on:
- **fix and commit them by hand** — no record is marked, so the next run offers them again until the ADRs merge with their Origin lines;
- **or discard them:** `git -C <root> reset -q -- <every path the run wrote>`, `git -C <root> restore -- <the paths it modified>`, `rm -f` each new file, check that `git -C <root> status --porcelain` prints nothing, then `git -C <root> switch <default branch>` and `git -C <root> branch -D <branch>`.

## 9. Draft — `dispatch-adr-drafter`

One dispatch per draft, in sequence:

```
→ Agent (subagent_type: "workflows-core:adr-drafter", model: <review_model — §2 Opus chain; under §10, run_flags.enforced_model>):
  > "Write the body of this ADR and return the YAML:
  >
  > adr_path:   <absolute path of the scaffolded file>
  > kind:       promotion | superseding
  > records:    [<absolute path of each record>, …]
  > sources:    [<absolute path of each record's source ARD in $SPECS_PATH, and of each file a §5 request for this ADR stands in>, …]
  > supersedes: { id, title, path, rule } | none
  > evidence:   [<file:line>, or a request's "<source>: <text>", …] | none
  > specs_name: <§2's specs repository name>
  > signals:    [<one line per record: applied_in, cited_by, deviated_elsewhere counts>, …]"
```

A drafted ADR is checked against §2: given records, its Context opens with the Origin line, naming exactly those records and `<specs_name>`; a superseding draft carries the supersede line, naming `supersedes.id`; one given no records carries no Origin line; and none of the template's own placeholders is left in its title line or its body, save one the template keeps for a person. One that fails is re-dispatched once, then treated as an error.

`status: ERROR` or a failed dispatch → report that ADR as `not drafted — <error>` and take its scaffold back out: `rm -f` its new file, and delete from the catalog and the overview table exactly the entry and the row §8 recorded for it, by editing those lines out. Never `git checkout` those files: they hold every other draft's entries too. Its paths leave §11's list. When no draft is left, skip §10 and the rest of §11.1: restore every file the run modified (`git -C <root> restore -- <the paths it modified>`) and `rm -f` any new file still there, check that §1 step 3's `changes` read of `<root>` prints nothing and exits 0, then switch back and delete the branch (§11.1 step 7's switch, then `git -C <root> branch -d <branch>`, which holds no commit of the run's). Where git cannot write `<root>`'s `.git/config` — a container that mounts it read-only — `-d` still deletes the branch and exits 0, then prints a config error for the section it could not remove; the branch is gone, and the error is no failure.

**A writer, where the caller hands it a run folder.** `adr-drafter` edits the file it is given, so where the command passes its `run_folder` and an id prefix, each dispatch goes through `run-writer` (`Skill(skill: "workflows-core:reference", args: "run-folder run-writer")`), never `run-dispatch`: id `<prefix>-adr-drafter-<n>`, `<n>` the draft's place in §8's pick order, from 1; agent `adr-drafter`, its file the path `Skill(skill: "workflows-core:agent-file", args: "adr-drafter")` prints; the model above; tree `<root>`, the architecture repository; scope the scaffolded file, its path relative to `<root>`; the input the block above, each placeholder replaced by its value and nothing else changed, save that `records` and `sources` name copies; an inline return, saved with `done <folder> <id> --from -`. §11.2's marks later rewrite the records this draft reads, so each record and each source ARD is copied at the dispatch, once, with `put <folder> 'scratch/<id>/<its path relative to $SPECS_PATH>' --from '<the file>'`, and passed with `--attach` (`workflows-core:run-folder` §5). `records` and `sources` then name those copies, so the drafter reads them, and the writer's record holds the bytes it drafted from. A resumed run that finds the copies uses them and copies nothing again. Naming the files' blobs as they stand at each call would not do: once §11.2 has marked the records, the input would differ, and `run-writer` would dispatch a finished draft again over its own work. A draft that fails the check above is not recorded, and its one re-dispatch is the same call with `--redo`; nor is one that returns `status: ERROR`. One found `interrupted` is met by `run-writer`'s question. After each edit, revert, commit or branch switch this procedure makes in `<root>` from then on — a scaffold taken back out (above), §10's fix, §11.1 step 5's commit and step 7's switch back — call `tree-note <folder> --tree '<root>'`. Without those values, each dispatch is made as above, unsaved.

## 10. Check — `promotion-check`

- **The repository's own decision tests.** Where `fitness-functions/` or `tests/` hold test files that read the ADR folder (they name it), run them from `<root>`:

  ```
  PYTHONDONTWRITEBYTECODE=1 uv run --no-project --no-build --quiet --with pytest python -m pytest -q -p no:cacheprovider --continue-on-collection-errors <those files> 2>&1 | python3 "<scripts>/architecture-harvest.py" --lines
  ```

  adding a `--with` for each third-party module they import. Where there are none, report `no decision tests found`. Where what it prints ends `unrecognized arguments: --lines`, product-workflows is older than this file: make the call again without the pipe.
- **On a failure** other than one §10.1 step 3 lets stand, show it, fix what the run wrote, and run again once. A second failure stops the run before §11, leaving the branch for the architect, with the failing test named.
- **Without `uv`, or offline,** report `decision tests not run — <reason>`. Never report a pass that did not run.

### 10.1 Before anything is changed — `tests-before`

`/product-workflows:promote-decisions` (§6), `/product-workflows:apply-decisions` (`workflows-core:architecture-chapters` §3 step 4) and `/product-workflows:init-architecture`, where it adds to a repository that is set up, run this before their first agent, approval or write. A test that fails already does so for a reason that is not the run's, and met only after the edits it would stop the run with every approval given. A repository that is only being set up is asked nothing, save one that holds test files already (`/product-workflows:init-architecture` Phase 0 step 7).

1. **Say `Running the tests of <root> first: <files>.` Then run once, on the checkout as it stands, the tests the command runs after its edits:** the decision tests above, or, for the other two commands, all of them (`workflows-core:architecture-chapters` §8 step 1), in a call given ten minutes. pytest's last line decides:
   - a count of `failed` or `error` in it (`xfailed` is neither): step 2, a file that does not load being named as a failing test. A `conftest.py` that does not load, which pytest names with no such line after it, is one too;
   - `passed`, and neither of those: none fails, go on;
   - `no tests ran`, nothing but `skipped`, no such line at all, or a call the ten minutes ended: they were not run. Go on, and the test line says so.

   Then make §1 step 3's `changes` read once more. What it lists now, the tests wrote: stop with `ARCHITECTURE_TESTS_WRITE: the tests of <root> left <paths> in the clone. Remove or restore them, and have the repository ignore them or mend the test, before you run this again: the run would otherwise stop on them after every approval.`
2. **Where one fails,** name each with the first line of what it says. Say for each whether something this run has waiting would mend it, as where `/product-workflows:apply-decisions` lists the entry or the decision the test names, and that the run mends no other; and that, if it goes on, the failing tests check none of its edits. Then ask: `choices: ["Stop — I'll mend it first (Recommended)", "Go on — the report and the pull request name the failing tests"]`. The first stops the run: `ARCHITECTURE_TESTS_FAILING: <test>[, …] fail on <default branch> as it stands — mend what they name there, and run again. Where that is an ADR's status, it has to read the same in its file, in its catalog entry and in its row of the ADR table.`, with `Pull first: origin may hold the mend already.` where the architect went on with a clone behind origin. On *Go on*, keep the names and what each said.
3. **After the edits,** a test that failed here and fails still stops nothing and is not mended, unless what it says now names something this run wrote: that is fixed as any other failure is. The test line names each, `failing since before this run, so no check of its edits: <test>[, …]`, beside what the others gave: a test ends at its first fault, and can hide one this run made. **At the hand-off**, before §11.1 step 6's question, and again in the report and the pull request, say which tests did not run: those of each file that does not load, all of them under a `conftest.py` that does not, and all of them where step 1 found that.

**They run again only once the run has changed a file of the repository**, and after each correction of one. A run that writes nothing there has this result as its test line.

## 11. Hand off

### 11.1 The architecture repository — `finish-architecture-branch`

Three commands call it. `/product-workflows:promote-decisions` runs it as written. `/product-workflows:apply-decisions` (`workflows-core:architecture-chapters` §9) passes five values that stand in for this command's own: `slug`, step 1's; `paths`, the files step 3 stages; `subject`, step 5's; `body`, step 6's list; and `marks: none`, under which step 2 is skipped, and so is step 6's bullet on a superseding draft. Its §9 also replaces step 6's question where its review did not pass. Where step 1 names §7's question, the caller's own last question before it writes stands in for it, and §8's first write is the caller's.

`/product-workflows:init-architecture` passes the same five, with `parts` in place of `paths`: a list, each with its own `paths` and `subject`, so that each can be reviewed alone. Steps 3 and 5 then run once for each part, when the caller says that part is finished and its checks passed, and not again at the end; `subject` is the pull request's title. Step 7's default branch is the one its own guard found.

**Where the repository has no `origin`**, whichever of the three calls it, step 6 asks nothing and pushes nothing: the report gives `git -C <root> remote add origin <url>`, the push of the default branch, which has to come first, and the push of `<branch>`.

1. **Branch.** `workflows-core:branch-naming` resolves the name repo-rule-first, before §7's question, which names it; no question of its own confirms it (§1.3, *Named in the caller's own question*), and this step cuts that name, or the one §7's answer gave. Where the built name was outside §1.3's class, §7 showed none, and this step asks §1.3's question, `choices: ["Type a branch name (you'll be prompted)", "Cancel"]`, a typed name accepted where it passes the class and is not taken (its §3, *A taken name*), and otherwise refused, never printed, and asked for again with the reason said; *Cancel* stops the run with nothing written. Its §3 slug for this command is `promote-<YYYY-MM-DD>`, which a convention such as `feat/adr-<slug>` turns into `feat/adr-promote-<YYYY-MM-DD>`; under a convention with no ADR marker of its own, the slug is `adr-promote-<YYYY-MM-DD>`. Its §2.4 fallback prefix is `feat/` (`docs/` for `/product-workflows:apply-decisions` and `/product-workflows:init-architecture`), and a taken name takes its §3 suffix. Cut it with `git -C <root> switch --no-track -c <branch>` before §8 writes anything: a user's `branch.autoSetupMerge=always` would otherwise make it track the default branch, a write that, where `<root>`'s `.git/config` cannot be written, leaves the branch made and HEAD on the default branch, exit 1.
2. **Check the marks.** Build §11.2's mark plan now, into the file §11.2 then writes from, and run `python3 "<scripts>/promotion-signals.py" --specs "$SPECS_PATH" --layout prd --mark <file> --check`. Exit 2 → stop with its stderr line, before anything is committed: a plan refused after the push would leave the drafted records unmarked, and the next run would propose them again.
3. **Stage exactly what the run wrote.** `git -C <root> add -- <each path §8 and §9 wrote>`. §1 step 3's `changes` read of `<root>` must exit 0 and show nothing unstaged — the second letter of each line a space — and nothing else staged; otherwise stop, naming the stray paths, or that git could not read them. A path with an accented name is stray only where that read shows it both with `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.precomposeunicode GIT_CONFIG_VALUE_0=true` ahead of it, on the same command line, and with `false` in place of `true`: on a Mac, one of the two can call a file changed that nobody touched.
4. **Scan.** No secret scanner ships with product-workflows; the final report says the scan did not run.
5. **Commit.** `git -C <root> commit -F <file>`, the file holding `docs(adr): propose <n> ADR(s) from team decisions` (`propose ADR-NNNN …` for one). Where the repository documents a commit convention, it governs. No `Co-Authored-By` trailer is added that the repository's convention does not ask for.
6. **Consent.** `choices: ["Push the branch and open a pull request (Recommended)", "Keep the commit local — I'll push it"]`. Then:
   - **On a GitLab origin the push opens the merge request.** Ask `Skill(skill: "workflows-core:forge", args: "which '<root>'")`; where its `forge` is `gitlab`, write the body file first and make this call in place of the next two bullets' push and `gh`: `Skill(skill: "workflows-core:forge", args: "push '<root>' '<branch>' '<default branch>' '<title>' '<file>'")`, whose text says what each field of its JSON means. `pushed` false is a push that failed, its reason `why`; a `request` whose `open` is true is the pull request opened, its `url` the one reported, with `note` where there is one; `forge` `other` leaves the pull request to the bullet on `gh`; otherwise the branch is pushed and `new` is the page that opens one, its `note` the reason and the body file's path beside it. Any other `forge` from `which` takes the next two bullets, and so does a `push` that did not run, save where origin holds the branch's commit all the same (that skill says how to read it): the branch is then pushed, and the report says that a merge request may already be open from it.
   - `python3 "<scripts>/bounded.py" 300 git -C <root> push -u origin <branch> >/dev/null 2>&1; printf 'push exit %s\n' "$?"`, in a Bash call given 310 seconds, its output discarded for the reason §1 step 3's fetch gives, so the exit status on the line it prints decides: `0` is a push that landed — where git cannot write `<root>`'s `.git/config`, a container that mounts it read-only, `-u` cannot record the upstream, and git still exits 0 after pushing — and nothing here reads the upstream; `124` is one the five minutes ended, which may have landed all the same: where `python3 "<scripts>/bounded.py" 60 git -C '<root>' ls-remote origin 'refs/heads/<branch>' 2>/dev/null` prints the commit `git -C '<root>' rev-parse 'refs/heads/<branch>'` prints, it did; any other, and a `124` of which that does not hold, is a push that failed, which the final report gives as `push failed: git exited <n>`, or, for a `124`, `push stopped after five minutes: origin does not show the commit`, ending `origin could not be asked whether it has the commit` where that `ls-remote` exits other than 0, naming the commit left on `<branch>` and `git -C <root> push -u origin <branch>` for the operator to run, and no pull request is opened;
   - `gh pr create -R <OWNER_REPO> --head <branch> --title '<title>' --body-file <file>`, where `gh` is available and authenticated to that host; else print the compare URL on that same resolved host, or, for a remote with no web host, the pushed branch and the body file's path.
   - The body lists each draft (id, title, kind), the records it came from, each by its id (§4 finds the pull request by it), with their signals, a `Proposes to supersede: <ADR id>` line for each superseding draft, and the decision-test line. Where the repository's own rules (its `AGENTS.md`, `CONTRIBUTING.md` or `CODEOWNERS`) route ADR changes to human review, the body ends by saying so.
   - A draft that holds `[NEEDS CLARIFICATION: …]` is named with what it leaves open, in the body and in the final report: nobody can accept it before that is written.
   - Never force-push; never merge.
   - **Keep the commit local** with a superseding draft that names no record: say that the next run offers `<ADR id>` again until this branch is pushed and its pull request is open — nothing else records that proposal.
7. **Back to the default branch.** `m=$(LC_ALL=C git -C '<root>' switch --no-guess --no-overwrite-ignore '<default branch>' 2>&1); x=$?; [ "$x" = 0 ] || printf '%s\n' "$m" | command grep -oE "^$(printf '\t').*|^fatal: '[^']*' is already (used by worktree|checked out) at '.*'\$|Read-only file system" | sort -u; printf 'switch exit %s\n' "$x"`, pushed or not. Of git's message it shows only the lines that name a file or a worktree in the switch's way (the form *Named files alone* of the rule §1 step 3's fetch cites), since in a partial clone the switch fetches, and a fetch that fails can quote `origin`'s URL. **After an exit other than 0**, `git -C <root> branch --show-current` says whether the switch was made all the same, a hook of the repository's having failed after it. Where it still prints `<branch>`, the report says so, with those lines, or `git switch exited <n>` where it showed none, and names each path §1 step 3's read lists now, which git can leave so where it stops part-way, the tree having been clean before: a deleted or modified file with `git -C <root> restore -- './<path>'`, which puts it back, an untracked one as a file to remove. The commit stays on its branch, and the next run starts from the default branch §1.3 requires. The final report says to pull it once the pull request merges.

### 11.2 The specs repository

The mark plan:
- §4's changes and clears;
- one `proposed` per drafted ADR, for every record in its Origin line, whether or not its branch was pushed — §4 reports a pull request it cannot find;
- one `declined` (with the reason) and one `covered` (with its artifact id: the scout's, or the one the architect named) per answer.

It is one file, `{"marks": {…}}` in `command mktemp -t dw-promotion-marks-XXXXXX`, the one §11.1 step 2 checked. Where no ADR was drafted, §11.1 did not run: write and check it here first with `--check`, exactly as that step does. Then run `python3 "<scripts>/promotion-signals.py" --specs "$SPECS_PATH" --layout prd --mark <file>`. Exit 2 → stop with its stderr line; nothing was written.

Then hand the marks off: request `Skill(skill: "workflows-core:reference", args: "phase-handoff handoff-to-main")` at the consent step, its `workflows-core:phase-handoff` §4.3 push-target probe and its **gated — stopping** array — this command stops while records are uncommitted (§1.4) — and, on the array's first option, request it again to execute `handoff-to-main` (§2) with:
- `prefix: kb`, no `feature_folder` (§2.2's keyless form names `kb/promote-<YYYY-MM-DD>`);
- `deliverable_paths` = the `written` list;
- `title: NOISSUE Record promotion of team decisions`;
- `body_facts` = the counts per key value, and the architecture pull request's URL;
- no `inputs_read`: §1 step 4 held the specs checkout on `<default-ref>`'s branch, where `workflows-core:phase-handoff` §2.2's stack test does not apply.

Declining the handoff leaves the marks uncommitted in the working tree; the next run stops at §1.4 until they are committed or discarded.

## 12. Effect on grounding

A record whose `promotion` is `accepted` or `covered` is bound by the organisation artifact in its `promoted_to`. `architecture-grounder` skips it (its Method step 4), so the decision is never cited twice.

## Invariants

- Runs only where the architecture repository is writable (§1.2), from a clean default branch that is not ahead of origin. It never stashes or pulls, and switches only to its own branch and back.
- Never edits an existing ADR, never changes an ADR's status, and never merges: a superseded ADR changes only when a human accepts its successor.
- The keys are written only by `promotion-signals.py --mark`, only into `$SPECS_PATH/architecture/decisions/`, and only on a `kb/` branch, after the plan was checked.
- One knowledge-base change at a time: a pending `kb/` branch stops both this command and `/product-workflows:harvest-decisions`, and uncommitted changes under `architecture/` stop this command.
- Never reports a check as passed that did not run.
- Never opens a file under `$SPECS_PATH/security/`, in the command or in an agent, and `promotion-signals.py`'s walk skips `security/` (§5): the weakness classes reach the run only as the JSON §5's `workflows-core:weakness-classes` call wrote, and a call that fails, or is not made, costs only those classes and one report line. A class recurring across registers is a reason to promote, never a draft: no ADR is drafted from a class alone.
