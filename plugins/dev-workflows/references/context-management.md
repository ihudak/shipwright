# Long-run context management (embedded — shared reference)

**Core references.** A citation of the form `workflows-core:<name>` names a shared reference in the `workflows-core` plugin. Load it with `Skill(skill: "workflows-core:reference", args: "<name>")` — never by path: `${CLAUDE_PLUGIN_ROOT}` resolves to this plugin, which does not carry it.

These shared references load by part — `escalation-rules`, `finding-triage`, `next-phase-offer` and `session-hygiene`. A citation of one names a rule: before applying it, load the part that holds it, `Skill(skill: "workflows-core:reference", args: "<name> <part>")`, the part its rule index names, unless that part is already in this conversation word for word; never guess a part's name — until you hold the index (every part carries it), load it with `args: "<name> index"`. A citation that names no rule the index holds loads the whole reference, `args: "<name>"`. Never apply a rule of these references from memory.

Strategies for an implementation run whose step list is too long to complete in one context window
without degrading. Apply when the plan/step list is large or the run is nearing its context budget.

- **Scope-to-N** — implement the first N steps, **checkpoint** (commit the working increment + report
  progress), then continue from N+1. The commit history is the durable progress map.
- **Sub-agent-per-`[P]`** — for steps marked parallel-safe (`[P]`) or otherwise independent, dispatch a
  fresh subagent per step so their work never enters the orchestrator's context; the orchestrator only
  integrates the results.
- **Decompose** — if the remaining work is too large even with checkpoints, split it into independently
  shippable units and finish the current unit before starting the next.
- **Hand off by file, not paste** — when dispatching a subagent, write the context it needs (task brief,
  diff, review package, prior-phase summary) to a file and hand the subagent the *path*, not the pasted
  content. Pasted dispatch content stays resident in the orchestrator's context and is re-read on every
  later turn; a file path costs one line. **Where the file goes depends on whether the run keeps a run
  folder** (`workflows-core:run-folder`), and the same rule holds for every other file a later step of
  the run reads — a plan, a claims file, a review package, a diff capture handed to an agent:
  - **In a run that keeps one** — `run_folder` names a folder — the file goes in that folder: under its
    `scratch/`, or as a dispatch's input or result there. `workflows-core:run-folder` §5 says which
    are written with its `put` and read back by a resumed run, never made again, and which may be
    written directly. A file made once the folder is unavailable goes where the next item says.
  - **In a run that keeps none** — a command that keeps no run folder, `/implement` among them, which
    resumes through its own `run-state.py` instead; a run whose `open-run` found none; a run that has
    lost its folder — `command mktemp` the file, `command` for the reason the removal below gives,
    since an alias or a shell function of that name would print its own text into the path the run
    then writes to and hands on.
  - **A file made and read within one step stays a `mktemp` file in either run**: one a single shell
    command makes and removes under its own `trap`, as *The review-diff capture* (below) does with its index
    copy, and one removed right after the one command that reads it, as
    `${CLAUDE_PLUGIN_ROOT}/references/code-handoff.md` §2.3 removes its commit message. So does a file
    that must outlive the run (**Remove every file so handed off**, below).

  **Either way, never inside a repo working tree** (and never in the specs tree): the run folder lies
  outside every repository (`workflows-core:run-folder` §1), and a `mktemp` file lies where
  **Remove every file so handed off** says — so a later *review-diff capture* (below) never picks it up.
- **Remove every file so handed off** — a `mktemp` one once no later step reads it, and at the latest
  before the run ends, whichever way it ends: its final report, or any stop taken after the file was
  made. Remove it as
  `command rm -f -- "<path>"`: `command` because the Bash tool's shell carries the user's aliases and
  shell functions, and an `rm -i` or `rm -I` of theirs would ask before removing the file, be answered
  no from that shell's empty standard input, and leave it behind; `--` ends `rm`'s options. **Nothing
  else removes one** — save on `/implement`, whose `run-state.py` removes such files itself: its `set`
  each `dw-impl-` file a write stops naming, its `init --resume` what is left at each `dw-impl-` path
  it repoints to a durable copy, and its `remove` every `dw-impl-` one its run-state file still names
  at the run's end (`commands/implement.md` Phase 1.4). These files sit in the session's scratchpad
  directory where the session names one, else under the system's temporary directory, outside every
  repository, where no later phase and no later run looks, save an `/implement` that resumes the run
  that made one, which takes it over with that run's state (`commands/implement.md`,
  `## Resuming a stopped run`) — a resume pointer names artifacts, never a handoff file
  (`workflows-core:session-hygiene` §1) — so one a run leaves behind stays until the host clears it,
  or until such a resume removes it. **The command never removes a file in the run folder on its
  own**, since a resumed run reads it: the folder's removal — `close-run`, on a run that finishes — replaces the
  removal of each, and a stop keeps the folder and every file in it for the resume, save a `scratch/`
  subtree of the command's own that a resume makes again rather than reads, which the stop may remove
  (`workflows-core:run-folder` `close-run`, `run-stop-line`, §5). Where a file must outlive its run, it
  is a `mktemp` file, never one in the run folder, which that removal would take with it, and the step
  that keeps it says why and names it to the user. **A file a stop names to the user because it could not
  be read stays where it is**: the run has just told them where to look, and a path reported and
  then removed is worse than either.

Prefer the cheapest strategy that fits: checkpoint first; offload parallel steps only when they are
genuinely independent; decompose only when a single unit still overflows. `/implement` is the
exception, and its own Phase 3B names its strategies: it codes every step group through
`code-writer`, one dispatch at a time — *Sub-agent-per-`[P]`* applied to every step, in plan order —
and decomposes a step list past one run's reach; it never checkpoints by *Scope-to-N*, since it
commits only at its Phase 4.6, after Phase 4. "Hand off by file" is
orthogonal — apply it whenever you dispatch a sub-agent, whichever offload strategy you chose.

At each **checkpoint**, a long-run command may additionally suggest **`/compact`** to free
context before continuing the next scope/Epic (mid-command → `/compact` only, never `/clear`;
guidance-only). `/implement`, which has no checkpoint, suggests none: its step groups are
dispatched back to back, with no user turn between them, and its run-state file carries the run
across an automatic compaction — see `workflows-core:session-hygiene` §3.

## The review-diff capture

The one way a diff of the run's uncommitted work is captured for an agent to read: `code-review`'s and `test-writer`'s **Diff**, `code-writer`'s `diff_so_far`, and the lists `/implement` takes from the same read. From anywhere inside the repository, as one Bash call, `<git diff arguments>` replaced by what the caller's text gives, or by nothing:

```
( i=$(command mktemp -t dw-index-XXXXXX) && trap 'command rm -f -- "$i"' EXIT && python3 -I -X utf8 -c '
import importlib.util as u, json, os, shutil, subprocess as p, sys
s = u.spec_from_file_location("g", sys.argv[1]); g = u.module_from_spec(s); s.loader.exec_module(g)
i, a = sys.argv[2], sys.argv[3:]
def git(*c, none=()):
    q = g.run(r, *c, stdout=p.PIPE)
    return q.stdout if q.returncode in (0, *none) else sys.exit(q.returncode)
line = lambda *c, **k: os.fsdecode(git(*c, **k)).removesuffix("\n")
items = lambda *c: [os.fsdecode(n) for n in git(*c).split(b"\0") if n]
try:
    r = g.inert(".")
    x, top = line("rev-parse", "--git-path", "index"), line("rev-parse", "--show-toplevel")
    local = set(line("rev-parse", "--local-env-vars").split("\n")) - {"GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT"}
    shutil.copy2(x, i) if os.path.exists(x) else os.remove(i)  # its time with it, or git misses an edit made as it was written
    r.env["GIT_INDEX_FILE"] = i
    under = lambda n: os.path.join(top, n)
    # Whether the folder above it is in this work tree, not one a symbolic link leads to.
    here = lambda n: os.path.realpath(os.path.dirname(under(n))) == os.path.normpath(os.path.join(os.path.realpath(top), os.path.dirname(n)))
    subs = [e.split("\t", 1)[1] for e in items("ls-files", "-s", "-z", "--full-name", "--", ":/") if e.startswith("160000 ")]
    # The add looks into each submodule it is given, under that one configuration of its own.
    git("add", "-N", "--ignore-removal", "--", ":/", *(":(top,exclude,literal)" + n for n in subs if here(n)))
    h = line("rev-parse", "-q", "--verify", "HEAD", none=(1,)) or line("hash-object", "-t", "tree", "--stdin")
    d = git("diff", "--no-relative", "--no-color", h, *a)
    w = a[a.index("--"):] if "--" in a else ["--"]
    names = items("diff", "--no-relative", "--name-only", "--no-renames", "-z", h, *w)
except g.NotRun as e:
    sys.exit("git-read: not run (%s)" % e)
notes, inside, listed = [], [], set(names)
hidden = lambda n, unsure: (n, "a submodule with uncommitted changes inside it, which this diff does not show" + ("; " + g.FILTERED if unsure else ""))
try:
    seen, doubt = g.changes(r, *w[1:], untracked="no")
    inside = [q[0] for xy, q in seen if xy[1] == "M" and q[0] not in listed and os.path.isdir(under(q[0]))]
    notes += [hidden(n, n in doubt) for n in inside]
    doubt |= set(g.filtered(g.Inert(top, r.env, r.drivers), [q[0] for xy, q in seen if xy[1] == "A"]))
    notes += [(n, g.FILTERED + "; what stands below is the file as it is on disk, so read the file itself") for n in names if n in doubt]
    for n in names:  # one at another commit, or new, can hold uncommitted changes as well
        if os.path.lexists(under(n + "/.git")) and here(n) and not os.path.islink(under(n)):
            own = dict([kv for kv in os.environ.items() if kv[0] not in local], GIT_DIR=".git")
            edits, unsure = g.changes(g.inert(under(n), own), untracked="no")
            notes += [hidden(n, all(q[0] in unsure for xy, q in edits))] if edits else []
except g.NotRun as e:
    notes.append(("", "which other files a filter covers, or which submodules hold uncommitted changes, could not be read: %s" % e))
text = b"".join(b"# %s: %s\n" % (os.fsencode(json.dumps(q, ensure_ascii=False)), os.fsencode(why)) for q, why in notes)
form = b"%s\0" if "--name-only" in a else b"1\t1\t%s\0" if "--numstat" in a else None
if form is None:
    d = text + d
else:
    sys.stderr.buffer.write(text)
    d += b"".join(form % os.fsencode(q) for q in inside)
sys.stdout.buffer.write(d)' "${CLAUDE_PLUGIN_ROOT}/scripts/git-read.py" "$i" <git diff arguments> )
```

It prints what `git diff` against `HEAD` shows — against the empty tree before a first commit — of every tracked and every untracked file git does not ignore, over the whole repository wherever it is run, a rename shown as one, save of a file a filter covers (below), which can show as a deletion and a new file. It writes no index and no file of the user's: its `add -N` runs on a copy of the index, removed when the subshell exits, and over everything but the submodules git tracks, which the diff compares by their commit; on the index itself, the intent-to-add marks it needs to list new files would stay on the user's own untracked files after the run, and a later `git commit -a` of theirs would commit those files. And it runs no program the repository's configuration names (`workflows-core:read-only-repos` §9), `git-read.py` loaded as a module because its command makes no `add`: no filter, no external diff and no text conversion.

**What it cannot show, it names**, on lines ahead of the first `diff --git`, each opening `# ` and the path as a JSON string: a submodule holding uncommitted changes, which a plain diff marks `-dirty`, whether or not the diff shows the submodule at another commit as well; and a file a filter covers, git-lfs's among them, which is new or was written since git last looked at it — shown as it stands on disk, not in the form git stores, so as `Binary files … differ`, or whole, though perhaps nothing in it changed. The agent that reads the diff reads those files in the working tree instead. A line whose path is empty, `# "": `, says that some of these could not be found out, and why: the diff still shows every changed file outside the submodules, and each `Binary files … differ` in it, and each submodule of the repository, whether the diff shows it or not, is read in the working tree. Under `--name-only` and `--numstat` the lines go to standard error, and the submodule's path joins the list.

**Exit `0` alone is a capture.** Any other exit printed nothing: git's error, or a line opening `git-read:`, on standard error says why. The file it was sent to is then empty, which is never *no change*: dispatch nothing on it, and act as on that agent's `Diff: unreadable at <path>`, with the error as the reason — save for `code-writer`'s `diff_so_far`, a context input (below), which is then left out of the dispatch and named as left out.

## The read-failure contract

A handed-over path is only useful if it can be read. Every agent that accepts an input "inline or as an
absolute file path" MUST state what happens when that read fails, and every such failure resolves into
exactly one of two tiers.

**Evidence inputs** — the artifact the agent's judgement rests on (a diff, a review report, a research
report, an upgrade plan). An unreadable evidence path is a **hard stop**: return the agent's structured
gap/blocked shape, naming the path that could not be read. **Never regenerate the artifact by any other
means** — not by re-running *The review-diff capture* or any `git diff`, not by re-running a test suite, not by reconstructing it from
memory. Evidence you could not read is not evidence that does not exist, and regenerating what you
failed to read is not verification: it silently substitutes a different artifact (a diff at the wrong
base, a suite at the wrong commit) and then reports success over it.

**Context inputs** — optional grounding that sharpens the work but is not the work (a plan, an ARD
invariant set, a spec-scope block). An unreadable context path **degrades to absent**: proceed exactly
as if the input had not been passed — any dimension or section conditional on it stands down as it
already does — and **record the degradation in the output** so the skip is attributed rather than
silent. This matches `workflows-core:phase-handoff` §3.4 (an absent optional input
falls back to pre-existing behaviour, never becomes a new prerequisite) and
`docs-workflows:gate-ledger` (no skip goes unattributed).

Which tier an input belongs to is fixed by the consuming agent and stated **where that agent takes the
input** — its `## Inputs` section, or the `## Process` step that receives the brief for an agent that has
no `## Inputs` section (`vuln-fixer`, `upgrade-executor`) — never decided at runtime.
