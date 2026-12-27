# Docs-repo resolution (shared)

**Core references.** A citation of the form `workflows-core:<name>` names a shared reference in the `workflows-core` plugin. Load it with `Skill(skill: "workflows-core:reference", args: "<name>")` — never by path: `${CLAUDE_PLUGIN_ROOT}` resolves to this plugin, which does not carry it.

Single source of truth for **which directory a documentation command works in** — every one but `/document`, whose own Phase 0 step 2 ladder resolves its repository (§3 records where the two signal lists differ). It has two entry points, and they are deliberately opposite:

- **`resolve-docs-repo`** (§1) — the signal-positive form, for a command that needs a docs repo that already exists.
- **`resolve-scaffold-target`** (§2) — the inverted form, for the one command that needs a place to make one.

It also says, once, **how these commands read `$REPOS_PATH`**, one folder or several (§7): each file of theirs that looks for a clone there, or asks whether a path lies there, cites that section, which also says which of the clones there can be the product's code. And it says what a command does with a branch an earlier run of its own cut (§8).

Consumed by `/docs-brand`, `/docs-serve`, `/docs-profile`, `/docs-audit`, `/docs-write`, `/docs-verify`, `/docs-capture` and `/docs-drift` (`resolve-docs-repo`), and by `/docs-init` (`resolve-scaffold-target`).

---

## 0. Why this is one file

Design D23 gives the family one docs-repo default — `${DOCS_PATH:-/workspace/docs}`, already a same-level citizen of `$SPECS_PATH` and `$REPOS_PATH`, and already the grounding root `workflows-core:docs-grounding` *Procedure* step 2 (*Resolve the root*) resolves — and one inversion of the test applied to it. Every command named above needs that ladder. Restating it in each command body is the family's longest-running defect class: four copies of one key grammar drifted apart until a valid key hard-stopped the command its own redirect had sent it to. So the ladder is written once, here, and each command names the entry point it is executing rather than re-deriving the rungs.

The rule the family already states about identifiers applies unchanged to paths: **resolve against a known set, never re-derive by pattern.** Both entry points below test a directory against §3's signal set. Neither guesses from a repository's name, its position in the tree, or the shape of its layout.

---

## 1. `resolve-docs-repo`

The **signal-positive** form. It answers *"which existing docs repository am I working in?"* — so at every rung it is looking for evidence that a directory already is one.

1. **The first positional token**, if the invocation carries one. Taken as given; the operator named it.
2. **Else the current working directory**, *when it carries ≥ 1 signal from §3* — asked about first where that is a script's name alone (below).
3. **Else `${DOCS_PATH:-/workspace/docs}`**, *when it carries ≥ 1 signal from §3*. In a container the docs clone is mounted here, which makes this the common fast path rather than the exotic one.
4. **Else search each folder of `$REPOS_PATH`, one level deep** — the directories §7's listing gives — for a directory carrying ≥ 1 signal that passes `workflows-core:read-only-repos` §0's clone test: it holds a `.git`, which the listing tests before any git call names the directory, and `test "$(git -c safe.bareRepository=explicit -C '<dir>' rev-parse --show-toplevel)" -ef '<dir>'` succeeds, `<dir>` single-quoted, each `'` it holds written `'\''`. A directory that carries a signal and fails the test is no hit: a directory laid out as a git directory and committed inside another repository holds no `.git`, and every command run in the repository this ladder resolves runs git there. The listing is unbounded and so is the hit count, so the choice takes `workflows-core:epic-picker` *The cap*'s shape (`Skill(skill: "workflows-core:reference", args: "epic-picker")`) and never one option per hit, which `AskUserQuestion` rejects past four. Print every hit as prose first, one line each, its absolute path, in the listing's order, then:
   - **One hit** — no picker: take it, with a one-line notice naming it as the only clone in the folders searched that carries a signal — asked about first where that is a script's name alone (below).
   - **Two or three hits** — `choices: ["<hit-1>", "<hit-2>", "Cancel"]` or `choices: ["<hit-1>", "<hit-2>", "<hit-3>", "Cancel"]`, one row per hit.
   - **Four or more hits** — the first two plus the overflow row: `choices: ["<hit-1>", "<hit-2>", "Another directory (you'll be prompted for its name)", "Cancel"]`, the overflow row's `description` naming every hit the array leaves out — its absolute path, in the prose list's order, after `Not shown as an option:` — so each is named in the dialog whether or not the prose list was printed. Choosing the overflow row asks for the name in plain text; the answer, or a free-text answer to the array, is resolved against the hits — the array's and that description's, a hit's name or its path — and never parsed out of the text; one that names none of them is asked again, and *Cancel* or a blank answer there resolves nothing (below).

   No row is marked `(Recommended)`: which of several documentation repositories the operator means is theirs to know, and the listing's order says nothing about it. *Cancel* resolves nothing (below).
5. **Else ask**, printing the directories rungs 2–4 tested — the working directory, `${DOCS_PATH:-/workspace/docs}` and each folder of `${REPOS_PATH:-/workspace}` — and that none carried a signal from §3, in a folder of `$REPOS_PATH` none in a clone that passed rung 4's test; a folder §7's listing could not read is named as that:
   ```
   choices: ["Enter the documentation repository's path (you'll be prompted)", "Cancel"]
   ```
   *Enter the documentation repository's path* asks at once, in plain text, for an absolute path; a free-text answer to the array that is a path is taken the same way. The answer is **taken as given, as rung 1 takes a positional token** — rung 5 asks where to look and does not test what comes back — so long as it names an existing directory; a path that names none is asked for again. *Cancel*, or a blank answer, resolves nothing (below).

**A script's name alone asks.** Where rung 2's directory, or rung 4's one hit, carries no signal but a script's name alone (§3), ask before taking it, the question's own text naming the directory and those scripts, and saying that nothing else there marks it as documentation:

```
choices: ["Use <the directory found>", "Use $DOCS_PATH — <path>", "Enter the documentation repository's path (you'll be prompted)", "Cancel"]
```

No row is marked `(Recommended)`. The second stands only where `${DOCS_PATH:-/workspace/docs}` passes rung 3's test, `<path>` being its value. **Nothing is asked where `$DOCS_PATH` is set and names a directory of the same repository**, `git -C '<dir>' rev-parse --show-toplevel` printing one path for both, so that a submodule or a clone inside the directory found counts as another: the variable says which repository holds the documentation. The answer is then `$DOCS_PATH` where it passes rung 3's test, as that rung would take it, and otherwise the directory found. *Use …* takes that directory as its rung would; *Enter the documentation repository's path* asks as rung 5 does; *Cancel* resolves nothing (next).

**Where *Cancel* is chosen at rung 2, 4 or 5, no repository is resolved, and the calling command takes its own stop route for that case** — the one its text states for a Cancel at this ladder (`/docs-audit` Phase 0 step 2 and `/docs-brand`'s stop route do), else its ordinary stop, its message `No documentation repository resolved.` A run handed its repository as rung 1 — as an `--inline` caller's contract requires of it — never reaches rungs 2 to 5, so never meets this Cancel.

Resolve the answer to an absolute path, and **print which rung answered**. A command that quietly works in an unexpected directory is expensive to unpick afterwards.

A rung that finds a directory but no signal is not an error — it is a rung that did not answer, and the ladder continues. Only rung 5 is reached with nothing found, and rung 5 asks rather than defaulting.

---

## 2. `resolve-scaffold-target`

The **inverted** form, used by `/docs-init` alone. It answers *"where do I create a docs repository?"* — so the acceptance test on the same expression is reversed.

1. **The first positional token**, if the invocation carries one.
2. **Else `${DOCS_PATH:-/workspace/docs}`**, *when it is absent, or exists and carries no signal from §3* — the default, where `$DOCS_PATH` is unset or empty, only where `/workspace` exists: elsewhere it names a folder few users may create.
3. **Else the current working directory**, as it stands where it is empty or holds nothing but a `.git`. Otherwise ask, the question's own text naming that directory, saying that it already holds files, and naming the documentation repository rung 2 found, where it found one, with `/docs-profile` as the command for that one:
   ```
   choices: ["Scaffold into <the working directory>", "Enter another directory (you'll be prompted)", "Cancel"]
   ```
   No row is marked `(Recommended)`: only the operator knows whether the files there are the notes this portal starts from or a product's source. *Enter another directory* asks in plain text for a path, taken as rung 1 takes a positional token. *Cancel*, or a blank answer, resolves nothing, and the calling command ends the run as its text says.

Resolve to absolute and print which rung answered, exactly as §1 does.

**A `$DOCS_PATH` carrying a signal is never skipped silently at rung 2.** It is reported, together with the redirect to `/docs-profile`, because it is almost certainly the repository the operator meant: they pointed the variable at a docs repo and then asked to scaffold one. Falling through to the working directory without saying so is how a scaffold lands in a source tree.

---

## 3. The signal set

One list, tested by both entry points. **It is the docs-signal list `/document` Phase 0 step 2 applies, plus two entries, of which one is a difference in what the two accept.** The in-repo `.dev-workflows/docs-profile.yml` is none: `/document` accepts it too, in a signal's place, at each of its signal-tested rungs, and this list carries it as a signal because a profiled repository is a documentation repository however it builds. A profiled Sphinx repository carries none of the other entries below, and without this one `resolve-docs-repo`'s signal-tested rungs would pass over it and `/docs-init` would scaffold over it. **The difference is any `*/_content/` directory**, which this list accepts and `/document`'s does not, so a directory whose only signal is a `_content/` tree resolves as a docs repository here and not there. It is recorded here rather than reconciled; closing it changes which directories `/document` adopts, which is a behaviour change to be made deliberately in `/document`, not by a sentence claiming the two already agree. A directory carries a signal when any of these is present:

- a `*:start`, `*:build`, `*:lint`, or `docs:*` script in `package.json`;
- a `.docstack/` directory;
- `mkdocs.yml` or `mkdocs.yaml`;
- `docusaurus.config` with any of its extensions, `.js`, `.ts`, `.mjs`, `.cjs`, `.mts` or `.cts`;
- `antora.yml`;
- an Antora playbook, `antora-playbook.yml` or `antora-playbook.yaml`: a site's components can all lie in folders below the top level, and an `antora.yml` in such a folder is no signal, since a product's own repository can hold one;
- a Vale configuration file, under any of the five names Vale reads one from — `.vale`, `_vale`, `vale.ini`, `.vale.ini` or `_vale.ini` (`${CLAUDE_PLUGIN_ROOT}/references/toolchain-preflight.md` §2, source 2, is where this plugin defines them) — since a site configured through any of them is linted by Vale all the same;
- `DOCUMENTATION-GUIDELINES.md`;
- an in-repo `.dev-workflows/docs-profile.yml`;
- any `*/_content/` directory;
- any `_snippets/` directory.

**Signal-based, never keyed to a repository's name or its file layout.** A repository called `docs` with none of the above is not a docs repo, and one called `handbook` with `mkdocs.yml` is.

**A script's name alone** is the one signal that says little: a directory whose only signal is a `package.json` script matching `*:start`, `*:build` or `*:lint` that does not open with `docs:`, such as an application's `web:build`. §1 asks about it at rungs 2 and 4.

The set is deliberately generous. A false positive costs a question where it is a script's name alone, and otherwise shows in the line that says which rung answered, and at `/docs-init` it costs a refusal; a false negative sends a command to the wrong directory, which costs a scaffold or an edit in a source tree.

---

## 4. Why the two forms are opposite

Every consumer but one wants a docs repository that **exists** — to profile it, to brand it, to serve it, to audit it. `/docs-init` wants a place to **make** one, and its Phase 0 step 4 refuses to scaffold over an existing docs repo. Same variable, same default, opposite predicate.

This is spelled out rather than left implicit because an implementer copying `/document`'s ladder into `/docs-init` gets it exactly backwards, and the scaffold then refuses the one directory it was pointed at. The mistake is invisible in review — the ladder *looks* right, because it is the ladder every sibling uses — and it only shows up as a command that will not run where the operator expects it to.

The inversion is not a special case bolted onto one ladder. It is what distinguishes an **adopting** command from a **creating** one, and any later command that creates a docs repository takes §2, not §1.

---

## 5. What this file does not do

§1 and §2 resolve a path and report which rung answered, and §7 says where clones lie. That is all.

- It **never creates a directory** and never runs `git init`. `/docs-init` offers that at its own Phase 0 step 3, because the offer is that command's alone.
- It **never validates writability**, and never checks that the resolved path is a git work tree. Those are preconditions each caller states for itself, and the right response to a failure differs per command — a stop for one, a prompt for another.
- It **never refuses**. §2's rung-2 report is a report, not a stop; `/docs-init`'s own step 4 owns the refusal to scaffold over an existing docs repo, and owns the exit code that goes with it.

Keeping resolution free of policy is what lets every command named at the head of this file share it. A ladder that also enforced one command's preconditions would be a ladder a command again within two releases.

---

## 6. Hard rules

- NEVER re-derive the signal set in a command body. Cite §3 and test against it.
- NEVER take a rung's directory without the signal test the rung states — rungs 2 and 3 of §1, and rung 2 of §2, are conditional rungs, not defaults.
- NEVER resolve silently. Print the rung that answered, every run.
- NEVER infer a docs repository from its name or its path. §3 is the whole test.
- NEVER let `resolve-scaffold-target` fall through a signal-carrying `$DOCS_PATH` without reporting it and naming `/docs-profile`, nor take a working directory that holds files without asking (§2 rung 3).
- NEVER hand `${REPOS_PATH:-/workspace}` to a command or a test as one path. It can be a list: take its folders by §7.

---

## 7. The folders of `$REPOS_PATH`

`$REPOS_PATH` names the folder clones lie in, or several, joined by `:` as `PATH` joins its own; unset or empty, it is `/workspace`. A list is the name of no directory, so a command handed one whole finds no clone in it and takes every clone to lie outside it. These two programs read it, one folder or several, for every command named at the head of this file; `/document` and `/release-notes` read the same list in the loop that builds their slug→clone map. Each takes the value as one argument, `"${REPOS_PATH:-/workspace}"`, double-quoted, which the shell expands, splits it at `:` and drops an empty entry; a value that is left with none, `:` alone among them, names no folder, as an unset one names none, and is `/workspace` too.

**The place test** prints where `<path>` lies against every folder, each path resolved: `inside` where it lies under one, else `equal` where it is one, else `outside`. An empty path is no answer: it exits 2, printing nothing.

```bash
python3 -I -X utf8 -c 'import os, sys
def below(p, top):  # the path of p below top, "" for top itself, None elsewhere: the disk says which folder on the way is top,
    way = [""] + [x for x in p.split("/") if x]  # since a Mac finds one folder under either spelling of its accents
    for n in range(1, len(way) + 1):
        at = "/".join(way[:n]) or "/"
        if at == top or os.path.exists(at) and os.path.exists(top) and os.path.samefile(at, top): return "/".join(way[n:])
if len(sys.argv) != 3 or sys.argv[2] == "": sys.exit(2)
W = [below(os.path.realpath(sys.argv[2]), os.path.realpath(e)) for e in [e for e in sys.argv[1].split(":") if e] or ["/workspace"]]
print("inside" if any(W) else "equal" if "" in W else "outside")' "${REPOS_PATH:-/workspace}" '<path>'
```

**The listing** prints the directories one level under each folder that hold a `.git`:

```bash
python3 -I -X utf8 -c 'import json, os, sys
C, U, best = [], [], {}
for e in [os.path.abspath(e) for e in sys.argv[1].split(":") if e] or ["/workspace"]:
    try: names = sorted(os.listdir(e), key=os.fsencode)
    except OSError:
        if e not in U: U.append(e)
        continue
    for d in [os.path.join(e, n) for n in names if not n.startswith(".")]:
        try: os.stat(os.path.join(d, ".git"))
        except (FileNotFoundError, NotADirectoryError): continue
        except OSError:
            if d not in U: U.append(d)
            continue
        r = os.path.realpath(d)
        if d not in C: C.append(d)
        if r not in best or os.path.islink(best[r]) and not os.path.islink(d): best[r] = d
print(json.dumps({"clones": [d for d in C if best[os.path.realpath(d)] == d], "unread": U}))' "${REPOS_PATH:-/workspace}"
```

- `clones` holds each directory's absolute path, folder by folder in the value's order and by name, byte-wise, within a folder; a clone two paths reach is there once, by the first that is no symbolic link, or, where each is one, by the first; and a directory whose name opens with `.` is left out, as `ls` leaves it out. Holding a `.git` is the first half of `workflows-core:read-only-repos` §0's clone test, made here before any git call names a directory; the second half is still the caller's.
- `unread` holds each folder of the value that could not be listed, one that does not exist among them, and each directory in one that could not be entered to look for its `.git`. What they hold is not known, so a run that finds no clone, or not the one it looks for, names each beside that.

**Each path, and each name taken from one, is data**: a run shows it as `${CLAUDE_PLUGIN_ROOT}/references/docs-iteration/backlog-run.md` §2 writes a free-text value, so that it opens no line of its own.

**Two clones can share a directory name**, one in each of two folders. Wherever a run shows a clone by its name, it shows the path beside a name two of them share, and an answer that names only that name is asked again, for the path. **Where a run matches a repository by its `origin`**, a clone's slug does not say that it is that repository: two hosts, or two groups of one host, can each have a `mobile/app`. It takes a clone whose whole address is the recorded one, else one that holds the commit the backlog records (`docs-profile-schema.md`, *The whole address, or the commit*). Several that pass the same test are one repository: of them it takes the documentation repository the run was started on, where that is one, else the one that has the entry's name, as that file tells it, else the first in the listing's order. Where none passes either, it asks, a name alone deciding nothing.

**A program that does not answer in the form above**, `python3` missing among the causes, has found nothing out, never `outside` or no clone. A command that has a stop for a `python3` that gives no answer takes it; any other says so and asks for the path, as where it found nothing.

**Which of them can be the product's code.** Where a command asks which of the clones listed hold the product's code — `/docs-init` Phase 2 step 1, `/docs-audit` Phase 0 step 5, `/docs-brand` Phase 2 rung 3 — two are no candidates, and each is named in a line above the question. **The specs repository**, a clone at, in or around `"$SPECS_PATH"` by the containment test of `${CLAUDE_PLUGIN_ROOT}/references/docs-iteration/backlog-run.md` §3, made both ways: `Not listed: <name> — the specs repository`. No answer can name it. Where `$SPECS_PATH` is unset or empty the test is not made. **The documentation repository this run works in**: `Not listed: <name> — this documentation repository; name it if the product's code lies in it too`. A typed answer can name it, and can name a clone that lies elsewhere by its absolute path, held to the clone test and to the test for the specs repository. Where no candidate is left, the command asks for paths, as where the listing is empty.

---

## 8. A branch an earlier run cut

`/docs-profile`, `/docs-brand` and `/docs-init` each cut their branch under one name of their own, `<name>` — written with `-` for a `/` where a branch bears its first part (`workflows-core:branch-naming` §3, *A taken name*) — so a later run can meet the branch of an earlier one. What it does there turns on one question: did the default branch, `<base>`, ever hold all of that branch's work? It is asked once `<base>` has been brought up to date.

**The branches it is asked of** are `<name>`, and each that a run cut beside it under `workflows-core:branch-naming` §3's suffix: `<name>-` and seven hexadecimal digits, with or without `-<n>` after them. `git -C '<top>' for-each-ref --sort=-committerdate --format='%(refname:lstrip=2)' 'refs/heads/<name>' 'refs/heads/<name>-*'` lists them, the newest first; a name of any other form it prints is none of them.

**The test**, `<branch>` one of those, `<top>` the repository, and `<plugin root>` what `${CLAUDE_PLUGIN_ROOT}` arrives as in the body of the command that makes it:

```bash
s=1; for c in $(git -C '<top>' rev-list --first-parent -n 200 'refs/heads/<branch>..refs/heads/<base>') 'refs/heads/<base>'; do m=$(python3 '<plugin root>/scripts/git-read.py' -C '<top>' merge-tree --write-tree "$c" 'refs/heads/<branch>' 2>/dev/null) && [ "$m" = "$(git -C '<top>' rev-parse "$c^{tree}")" ] && { s=0; break; }; done; printf 'adds nothing exit %s\n' "$s"
```

One Bash call a branch, with a timeout of 600000 ms. A call that prints no such line has found nothing out, and the branch counts as one that adds work.

`0` means that `<base>` held all of the branch's work at some commit since the two parted, merged, squashed or rebased, whatever `<base>` has changed since. Any other number means that the branch **adds work**. So does what the test cannot see: a merge more than 200 commits back, one that settled a conflict on `<base>` itself, or a squash of a pull request that got commits on the host this clone never had.

- **`/docs-profile` and `/docs-brand`** go on with the first branch of the list that adds work, since its pull request may be open. Where none does, they cut a new one from `<base>`, under `<name>` where it is not taken (`workflows-core:branch-naming` §3, *A taken name*) and with that section's suffix otherwise. Whichever it is, that branch is the command's `<name>` from there on: the one it commits on, pushes and reports.
- **`/docs-init`** stops where one adds work: that is a scaffold nobody has merged yet.
