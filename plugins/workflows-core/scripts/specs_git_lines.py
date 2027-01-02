"""specs_git_lines.py — every notice and outcome line specs-git.py prints, as its references write it.

Each template in T is the exact text of one line or clause of workflows-core:specs-repo-git, of
workflows-core:addressing §3 or of workflows-core:session-hygiene §7, its <…> placeholders and […] segments as the
source writes them, copied as a literal and never built from pieces of another template. pins() finds each one in
its source, so a reference's wording and the script's cannot drift apart; fill() renders one with the run's values,
and left_behind() renders addressing §3's left-behind line, whose repeated clause no single template holds. Python
standard library only; loaded by specs-git.py only for the subcommands that need it.

Each template in TAIL_T is, in the same way, the exact text of one line a tail call prints (specs_git_tail.py), of
the reference its id's prefix names in TAIL_SOURCES -- save cost.lower-bound, the three lines of that reference's
fenced block, which the call prints as three; tail_pins() finds each one there, and fill() takes an id TAIL_T holds
where T holds none, save one whose count its source writes as a bare N, which fill_count() renders.

Each template in PH_T is, in the same way, the exact text of one line or finding a scripted gate of
workflows-core:phase-handoff prints (specs_git_handoff.py), its id opening with that gate's prefix (rom., bc.), or one
the scripted handoff prints or presents (hand.: §4.3's lines and arrays, consent_choices, §2.1's and §2.2's Gate
failed lines, §4.1's rows, clauses and <downstream-clause>s, §2.6's clauses and reasons, and §4.2's text) -- save
the loc. lines locate prints, workflows-core:addressing §3's; ph_pins() finds each one in its reference, and fill()
takes an id PH_T holds where neither T nor TAIL_T does. sq_path() writes a path inside the single quotes of a command
such a line prints, in B78's form.

A template that is a piece of another line says, in the comment above it, how a renderer puts it in.

A template that names commands to run is its sentences, then a line break and the command for each, in the order its words
name them: "the command beneath", "the second command beneath", "the two commands beneath" (specs-repo-git §5, *A command
stands on a line of its own*; its references write the break as ⏎). fill() renders one, joined() puts finished lines
together, and part() lays them out in a notice or a stop: no other code adds a clause to a line, or takes a command out of
one.
"""

import unicodedata
import posixpath
import re
import shlex

# specs-repo-git §5's notice blocks, compared line for line with its three fenced blocks.
G0 = """⚠ SPECS REPO — THIS RUN'S ARTIFACTS WILL NOT BE COMMITTED

Found:    <SPECS_PATH> is on a detached HEAD (<sha7>), not on a branch.
Not done: this run's feedback, cost, follow-ups, and resume pointer will NOT be
          committed and will NOT reach the plugin maintainer. A commit made here
          would be reachable from no branch and eligible for deletion by git's
          garbage collector, so the plugin refuses to make one.
Fix:
          git -C "<SPECS_PATH>" switch -c rescue/<YYYY-MM-DD>
If ignored: the artifacts stay in your working tree, uncommitted and intact; the
          next run's preflight picks them up once HEAD is on a branch — the one
          Fix creates, or an existing one you rejoin instead with the command
          beneath.
          git -C "<SPECS_PATH>" switch --no-overwrite-ignore <branch>"""

G1 = """⚠ SPECS REPO — UNCOMMITTED FILES THAT ARE NOT THE PLUGIN'S

Found:    <SPECS_PATH> has <N> uncommitted change(s) outside the plugin's
          artifact area: <path list>
Not done: the preflight did not switch branches, and did not commit or push
          these files. They are not this run's to commit, and switching
          branches would carry them along. This run's own artifacts WILL still
          be committed at the end of the run — commit-artifacts stages only
          the §2.1 artifact paths.
Fix:
          git -C "<SPECS_PATH>" status
          git -C "<SPECS_PATH>" update-index --add --remove --replace -- <path list> && git -C "<SPECS_PATH>" commit -- <path list>
If ignored: nothing is lost — those files stay uncommitted, and this run's
          artifacts are committed alongside them. But the preflight ends here
          on EVERY later run too, so the leftover flush and the branch
          settle (stages 2-3) stay skipped until these paths are committed
          or removed. A deliverable whose handoff was declined — "just
          write the files" — is the usual cause, and it is a supported
          state — this is what it costs."""

G2 = """⚠ SPECS REPO — ON A BRANCH THIS PLUGIN DID NOT CREATE

Found:    <SPECS_PATH> is on branch `<branch>`, which is neither the default
          branch (`<default>`) nor a plugin branch (idea/ prd/ ard/ spec/
          epics/ design/ ready/ brd/ frames/ kb/ conformance/).
Not done: the preflight did not switch away from it — the plugin manages only
          branches it created. This run's artifacts WILL be committed on
          `<branch>`, and not pushed — unless this run hands its deliverable
          off: it moves to a branch of its own for that, and the artifacts
          then go where that branch goes.
Fix:
          git -C "<SPECS_PATH>" switch --no-overwrite-ignore <default>
If ignored: the artifacts land on `<branch>` and reach the maintainer when you
          push or merge that branch; run Fix only if that is the wrong place
          for them. Before a handoff the run asks, and says which commits of
          yours on `<branch>` that branch can carry."""

T = {
    "g0": G0,
    "g1": G1,
    "g2": G2,
    # §5's G0 where HEAD is on a branch whose name is outside §3.2's safe class: each replaces the text after its
    # label ("Found:    ", "Not done: ", "If ignored: ") in G0, rendered on its one line, unwrapped.
    "g0.unsafe.found": "<SPECS_PATH> is on a branch whose name holds a character outside letters, digits and . _ / @ + -, or starts with one other than a letter, a digit or _ (at <sha7>), so this plugin counts it as no branch.",
    "g0.unsafe.not_done": "this run's feedback, cost, follow-ups, and resume pointer will NOT be committed and will NOT reach the plugin maintainer. Git allows $, (, ), ;, a backtick and quotes in a branch name, and a command that named this one would run what the name holds, so the plugin neither commits on it nor names it.",
    # G0's If ignored, in either form, where no branch is there to rejoin: no default branch and no local branch inside
    # §3.2's safe class.
    "g0.if_ignored.no-rejoin": "the artifacts stay in your working tree, uncommitted and intact; the next run's preflight picks them up once HEAD is on a branch — the one Fix creates",
    "g0.unsafe.if_ignored.no-rejoin": "the artifacts stay in your working tree, uncommitted and intact; the next run's preflight picks them up once HEAD is on a branch named inside that class — the one Fix creates",
    "g0.unsafe.if_ignored": "the artifacts stay in your working tree, uncommitted and intact; the next run's preflight picks them up once HEAD is on a branch named inside that class — the one Fix creates, or an existing one you rejoin instead with the command beneath\ngit -C \"<SPECS_PATH>\" switch --no-overwrite-ignore <branch>",
    # §5's G1 on a branch the run would have left (§4 step 1's landing), and under a run typed mid-run: each replaces
    # the text after its label ("Not done: ", "Fix:      ", "If ignored: ") in G1, rendered on its one line, unwrapped;
    # <path list> on the Fix line is the plain block's: shell_paths() for update-index, pathspecs() for commit. The
    # landing form's Not done by the stay's kind (STAY_KINDS, specs-git.py); g1.merged.fix and g1.merged.if_ignored
    # where the stay's merged flag is set, else the plain Fix and g1.landing.if_ignored. Under a run typed mid-run,
    # whatever the kind: the landing form's Not done, its third alternative, where the run stayed, else the plain one;
    # an empty Fix; g1.midrun.if_ignored.
    "g1.landing.not_done": "the preflight did not switch branches, and did not commit or push these files. They are not this run's to commit, and switching branches would carry them along. This run's own artifacts WILL be committed at the end of the run on <default>, not on <branch>, <which no key of this run names | which is merged into <default> | where <command>'s run in this session was open when this run started>, and your checkout is not moved.",
    "g1.landing.if_ignored": "nothing is lost — those files stay uncommitted, and nothing of this run's is committed with them. But the preflight ends here on EVERY later run too, so the leftover flush and the branch settle (stages 2-3) stay skipped until these paths are committed or removed. A deliverable whose handoff was declined — \"just write the files\" — is the usual cause, and it is a supported state — this is what it costs.",
    # At the run's end, after a landing that did not land the run's whole change (held -- an index.lock at the
    # landing's start among the causes --, held-stuck, there, nothing, landed with a path held alone: stuck set, or
    # end.stopped): the landing form's Not done in its place, by the same kind; its Fix and If ignored stand
    # (specs-repo-git §5). The Specs repo: line it names is the run's outcome line, which §6 prints above the
    # repeated block.
    "g1.landing.not_done.unlanded": "the preflight did not switch branches, and did not commit or push these files. They are not this run's to commit, and switching branches would carry them along. This run's own artifacts were to be committed at the end of the run on <default>, not on <branch>, <which no key of this run names | which is merged into <default> | where <command>'s run in this session was open when this run started>, and your checkout is not moved; the Specs repo: line above this notice says what came of them.",
    # At the run's end, after a landing that landed the run's whole change, no path held alone: the landing form's Not
    # done in its place, by the same kind; its Fix and If ignored stand (specs-repo-git §5).
    "g1.landing.not_done.landed": "the preflight did not switch branches, and did not commit or push these files. They are not this run's to commit, and switching branches would carry them along. This run's own artifacts were committed at the end of the run on <default>, not on <branch>, <which no key of this run names | which is merged into <default> | where <command>'s run in this session was open when this run started>, and your checkout is not moved; the Specs repo: line above this notice names that commit.",
    # The not-committed form (specs-repo-git §5): at the run's end where no stay stands, after a line that committed
    # none of the run's files (nothing, locked, in-progress, commit-failed, midrun-kept, no-identity, no-default, session-not-run)
    # or the end.stopped line -- the plain block's Not done and If ignored in their place, the mid-run form's Not done
    # where no stay stands; Fix stands.
    "g1.not_done.uncommitted": "the preflight did not switch branches, and did not commit or push these files. They are not this run's to commit, and switching branches would carry them along. This run's own artifacts were to be committed at the end of the run — commit-artifacts stages only the §2.1 artifact paths; the Specs repo: line above this notice says what came of them.",
    "g1.if_ignored.uncommitted": "nothing is lost — those files stay uncommitted, and the Specs repo: line above this notice says what came of this run's artifacts. But the preflight ends here on EVERY later run too, so the leftover flush and the branch settle (stages 2-3) stay skipped until these paths are committed or removed. A deliverable whose handoff was declined — \"just write the files\" — is the usual cause, and it is a supported state — this is what it costs.",
    "g1.midrun.if_ignored": "nothing is lost — these may be <command>'s files in progress, and nothing is to be run here while that run is open: let it finish, or end it, first; if you stopped that run, /clear, typing <command> again[ with <keys>], or HEAD leaving the branch ends it. Nothing of this run's is committed with them. Until these paths are committed or removed, the preflight ends here on EVERY later run too, so the leftover flush and the branch settle (stages 2-3) stay skipped.",
    "g1.merged.fix": "git -C \"<SPECS_PATH>\" switch --no-overwrite-ignore <default> && git -C \"<SPECS_PATH>\" update-index --add --remove --replace -- <path list> && git -C \"<SPECS_PATH>\" commit -- <path list>",
    # §5: where no listed path is left for the commit -- each is one neither HEAD nor the working tree holds, a staged
    # file since deleted -- the Fix line in G1's every form but the in-progress and mid-run ones, on its one line; and
    # where every listed path is a repository of its own inside the specs repository or a submodule, g1.by-hand.fix in its place.
    "g1.index-only.fix": "git -C \"<SPECS_PATH>\" update-index --add --remove --replace -- <path list>",
    "g1.by-hand.fix": "git -C \"<SPECS_PATH>\" status",
    # §5's *Above eight paths*: the Fix line in place of any that would name each path (_g1_shown has the Found line's list).
    "g1.many.fix": "git -C \"<SPECS_PATH>\" status --short --untracked-files=all",
    # §5: where HEAD's branch is behind origin's copy of it, after whichever Found the block has, on that one line; g1.found is
    # the plain block's own.
    "g1.found": "<SPECS_PATH> has <N> uncommitted change(s) outside the plugin's artifact area: <path list>",
    "g1.behind": "; and <branch> here is behind origin's by <n> commit(s), as last fetched",
    # §5: where a listed path is a repository of its own inside the specs repository (status' ?? <dir>/): replaces the
    # text after "Found:    " in G1, on its one line, <path> each such path, the in-progress form's Found taking
    # precedence.
    "g1.embedded.found": "<SPECS_PATH> has <N> uncommitted change(s) outside the plugin's artifact area: <path list>; a git repository of its own stands at <path>[, …], which this notice stages and commits nothing of, since a commit would record only a link to its commit: move it out of the specs repository, or name it in .git/info/exclude, and the preflight stops ending here for it",
    # §5: where a listed path is one a filter driver applies to and no read could tell it changed (status's unread):
    # g1.unread.found replaces the text after "Found:    " in G1, on its one line, and g1.unread.clause follows
    # g1.embedded.found's after "; " where both are so; the in-progress form's Found takes precedence. <path> is each
    # unread path; where every listed path is one, the Fix line is g1.by-hand.fix.
    "g1.linked.found": "<SPECS_PATH> has <N> uncommitted change(s) outside the plugin's artifact area: <path list>; a symbolic link stands at <path>[, …], where this plugin keeps a file of its own, and this notice stages and commits none: put the file itself in the link's place, or take the link away, and the preflight stops ending here for it",
    "g1.unread.found": "<N> path(s) outside the plugin's artifact area that changed, or may have: <path list>; a filter driver applies to <path>[, …] (git-lfs, say), so a read that runs nothing could not tell whether it changed; the command beneath, run once, settles it\ngit -C \"<SPECS_PATH>\" status",
    "g1.unread.clause": "a filter driver applies to <path>[, …] (git-lfs, say), so it is counted above whether or not it changed: a read that runs nothing could not tell, and the command beneath, run once, settles it\ngit -C \"<SPECS_PATH>\" status",
    # §5: where a rebase, merge, cherry-pick or revert, or an unresolved conflict, is in progress in the checkout
    # (session-branch.py's _in_progress, its path <path>): each replaces the text after its label ("Found:    ",
    # "Fix:      ") in G1, whatever form G1 takes, save that the mid-run form's empty Fix stands; <path list> is the Found
    # line's, as shown_list writes it.
    "g1.in-progress.found": "<SPECS_PATH> has <N> uncommitted change(s) outside the plugin's artifact area: <path list>; a rebase, merge, cherry-pick or revert, or an unresolved conflict, is in progress there (<path>), so this notice gives no commit until it is finished: finish it, or abort it, as git status says, and the next run's notice gives the commands for what is left",
    "g1.in-progress.fix": "git -C \"<SPECS_PATH>\" status",
    # §5: the in-progress form's Not done and If ignored, in the plain block (each on its one line); a stay's landing
    # form and the mid-run form replace them as they replace the plain block's.
    "g1.in-progress.not_done": "the preflight did not switch branches, and did not commit or push these files. They are not this run's to commit, and switching branches would carry them along. This run's own artifacts are committed at the end of the run only where it is finished by then — commit-artifacts stages and commits nothing while one is in progress.",
    "g1.in-progress.if_ignored": "nothing is lost — those files stay uncommitted, and so do this run's artifacts while it is in progress; the first run after it is finished commits them. But the preflight ends here on EVERY later run too, so the leftover flush and the branch settle (stages 2-3) stay skipped until these paths are committed or removed.",
    # §5 part 3: where refs/heads/<default> names no commit and <default-ref> names one, a Fix line that opens with the
    # switch to <default> -- G2's plain and session-branch-itself forms, g1.merged.fix -- has that switch replaced by
    # this, the rest of the line as it stands; judged each time the block is printed.
    "fix.make-default": "git -C \"<SPECS_PATH>\" branch --no-track <default> <default-ref> && git -C \"<SPECS_PATH>\" branch --set-upstream-to=<default-ref> <default>; git -C \"<SPECS_PATH>\" switch --no-guess --no-overwrite-ignore <default>",
    # The line under such a Fix, whichever switch it opens with, where another worktree has <default> checked out
    # (phase-handoff §3.3's *Another worktree that holds <default>*); judged with it.
    "fix.held": "Another worktree, '<worktree>', has <default> checked out, and git will not switch to <default> here while it does: switch that worktree off <default> first, or work there, with SPECS_PATH set to it.",
    "fix.prunable": "Another worktree, '<worktree>', which git cannot find from here and lists as prunable, has <default> checked out, and git will not switch to <default> here until it is pruned. See with the first command beneath, run on its own, what a prune would drop, then prune with the second command beneath: it drops every worktree git cannot find from here, so run it only where those folders are really gone.\ngit -C \"<SPECS_PATH>\" worktree prune --dry-run --verbose\ngit -C \"<SPECS_PATH>\" worktree prune",
    "g1.merged.if_ignored": "nothing is lost — those files stay uncommitted, and nothing of this run's is committed with them. But the preflight ends here on EVERY later run too, so the leftover flush and the branch settle (stages 2-3) stay skipped until these paths are committed or removed. Fix commits them on <default>, not on <branch>, and where git refuses its switch it commits nothing, git naming the files in its way; committed on <branch>, they make it read unmerged, and no later run removes it. A deliverable whose handoff was declined — \"just write the files\" — is the usual cause, and it is a supported state — this is what it costs.",
    # §5's G2 variants: each replaces the text after its label ("Not done: ", "Fix:      ", "If ignored: ") in G2,
    # rendered on its one line, unwrapped; an empty Fix leaves the label alone (§5: nothing to run, or nothing it can
    # give ready to paste).
    "g2.session.not_done": "the preflight did not switch away from it — the plugin manages only branches it created. This run's artifacts WILL be committed on session/<identity>, the session branch this specs repository uses because its default branch takes no push, and not on <branch>.",
    "g2.session.fix": "",
    "g2.session.if_ignored": "nothing changes for the artifacts, and nothing is to be run for them: they reach <default> through session/<identity>'s pull request.",
    "g2.self.not_done": "the preflight did not switch away from it. It is this specs repository's session branch, which the plugin commits to only while nothing stands on it, so this run's artifacts will NOT be committed.",
    "g2.self.fix": "git -C \"<SPECS_PATH>\" switch --no-overwrite-ignore <default>",
    "g2.self.if_ignored": "the artifacts stay in your working tree, and the first run after you switch back commits them, or says why it cannot.",
    # §5: in session-branch mode where §8.1 resolves no identity, nothing is committed in the mode until one is set.
    "g2.no-identity.not_done": "the preflight did not switch away from it — the plugin manages only branches it created. Session-branch mode is on and no identity names its branch, so this run's artifacts will NOT be committed until one is set.",
    "g2.no-identity.fix": "",
    "g2.no-identity.if_ignored": "the artifacts stay in your working tree, and the first run after you set your initials commits them, or says why it cannot. Set GIT_USER_INITIALS to them, or run the command beneath with them in place of <your initials>: lowercase letters, digits and -, a letter or digit first.\ngit -C \"<SPECS_PATH>\" config user.initials '<your initials>'",
    "g2.implement.not_done": "the preflight did not switch away from it — the plugin manages only branches it created. This run changes code here, so its artifacts WILL be committed on the branch it cuts for that, or, if it stops first, on the branch it then stands on — <branch>, or <default> after a fresh start — and not pushed unless that branch is <default> or its name carries one of this plugin's prefixes.",
    "g2.implement.fix": "",
    "g2.implement.if_ignored": "nothing is to be run here: the artifacts stay on that branch until it is pushed or merged, and reach the maintainer then.",
    # The clause naming a stopped run's ends, in g1.midrun.if_ignored, g2.midrun.if_ignored, row.midrun-kept, row.here
    # and row.beside, takes <keys> as the open run's key set, its keys joined by " and ", where its record holds one, and None
    # where it holds none (open_run_keys, specs-git.py).
    # §5, under a run typed mid-run: replaces every G2 variant's If ignored, its Fix left empty. It names the run's
    # Specs repo: outcome line, which §6 prints at the end above the repeated block, never "the line above", which in
    # the block is its empty Fix line, and at the start is no outcome line at all.
    "g2.midrun.if_ignored": "nothing is to be run here while <command>'s run in this session is open on <branch>: let it finish, or end it, first — if you stopped that run, /clear, typing <command> again[ with <keys>], or HEAD leaving the branch ends it; this run's Specs repo: line, at its end, says what came of its artifacts.",

    # §6's rows, in its order (ROWS below); "silent" prints nothing and has none.
    "row.pushed-plugin": "Specs repo: committed <sha7> (<N> files) on <branch> — pushed",
    "row.pushed-default": "Specs repo: committed <sha7> (<N> files) on <default> — pushed straight to <default>, and no pull request was opened: this plugin lands its session files there without review; to land them through a pull request of your own instead, turn on session-branch mode (§8) with the command beneath; where a container mounts this repository's .git/config read-only, run it on the host\ngit -C \"<SPECS_PATH>\" config workflows.sessionBranch true",
    "row.pushed-session": "Specs repo: committed <sha7> (<N> files) on session/<identity> — pushed; <F> session file(s) not on <default> yet: merge its pull request, or open one with the command beneath\ngh pr create --head session/<identity> --base <default>",
    "row.no-identity": "Specs repo: NOT COMMITTED — session-branch mode is on and <no identity names its branch | the value of GIT_USER_INITIALS names no branch | the value of git config user.initials names no branch>; set GIT_USER_INITIALS (or git config user.initials) to your initials, in lowercase letters, digits and -, a letter or digit first, and the next run tries to commit these files",
    "row.no-default": "Specs repo: NOT COMMITTED — no default branch is known here, so where these files belong cannot be told; they stay in your working tree, and the next run commits them once one is known: to record it, run the first command beneath on its own; where origin names none, end that command with the branch's own name in place of --auto; the others are for two cases alone: where origin does not have that branch yet, put it there first with the second command beneath, its own name in place of main; where this repository has none either, make it before that with the third command beneath, which makes it where this checkout stands; a branch a handoff made, and one whose name holds a character outside letters, digits and . _ / @ + -, is never taken for it, so where origin names such a one, give it another default branch\ngit -C '<SPECS_PATH>' fetch origin '+refs/heads/*:refs/remotes/origin/*' && git -C '<SPECS_PATH>' remote set-head origin --auto\ngit -C '<SPECS_PATH>' push -u origin main\ngit -C '<SPECS_PATH>' branch main",
    "row.no-default.local": "Specs repo: NOT COMMITTED — no default branch is known here, so where these files belong cannot be told; they stay in your working tree, and the next run commits them once one is known: this repository has no origin to ask, so <switch to your default branch | make main from <branch> with the command beneath, since no other branch here can be it, after which what <branch> holds counts as approved,> before that run\ngit -C '<SPECS_PATH>' branch main <branch>",
    "row.session-not-run": "Specs repo: NOT COMMITTED — session-branch.py could not run (<the first line of its stderr>); the files stay in your working tree, and the next run tries again",
    "row.not-ours": "Specs repo: committed <sha7> (<N> files) on <branch> — not pushed: this plugin pushes only the default branch and the branches it creates, so <branch> is yours to push; the artifacts reach the maintainer when you push or merge it",
    "row.no-remote": "Specs repo: committed <sha7> (<N> files) on <branch> — not pushed: this specs repo has no origin remote",
    "row.elsewhere": "Specs repo: committed <sha7> (<N> files) on <branch> — not pushed: your git configuration pushes <branch> to <remote>, not to origin, which is the remote this plugin reads; push it where it belongs yourself",
    "row.remote-deleted": "Specs repo: committed <sha7> (<N> files) on <branch> — not pushed: origin has no <branch> any more, so it was renamed or deleted there, and this step does not recreate it; the commit stays on local <branch>",
    # Appended to row.remote-deleted where <branch> is the default branch.
    "row.remote-deleted.default-tail": "; if origin renamed it, the command beneath names the new one\ngit -C '<SPECS_PATH>' fetch origin '+refs/heads/*:refs/remotes/origin/*' && git -C '<SPECS_PATH>' remote set-head origin --auto",
    "row.origin-lacks": "Specs repo: committed <sha7> (<N> files) on <branch> — not pushed: origin has no <branch>, and this plugin puts a branch of its own there only by handing off its deliverable; the commit stays on local <branch> until a later handoff of <branch> pushes the branch, or you do, with the command beneath\ngit -C \"<SPECS_PATH>\" push -u origin refs/heads/<branch>",
    "row.refused-before": "Specs repo: committed <sha7> (<N> files) on <branch> — not pushed: origin refused pushes to <branch> on <date> (<record>), and every commit since stays on local <branch>; <the remedy>",
    "row.push-refused": "Specs repo: committed <sha7> (<N> files) on <branch> — push REFUSED by origin (<the reason in parentheses>): <the refusal>",
    "app.refusal": "a rule there takes no push of <branch>, <so this is recorded and no later run pushes it; <the remedy> | but this could not be recorded (<error>, the configuration write's), so a later run pushes <branch> again>",
    # <the refusal> of row.push-refused and of row.moved is app.refusal, its second alternative where step 6 could record the
    # refusal neither way. <the remedy> of it, of row.refused-before and of pre.refused is remedy.refused, or, on a run that
    # turns the mode on, app.mode-on, or, for the session branch, app.session.refused-remedy (specs-git.py's
    # _refused_remedy); <the record's removal> app.record-rm, or app.record-unset for the older configuration-key record.
    # In place of remedy.refused where another worktree, <path>, has <branch> checked out and the checkout at
    # <SPECS_PATH> does not; <path> as shell_path writes it, and never inside the echo's double quotes.
    "remedy.refused.elsewhere": "to land the commits on local <branch>, run the first command beneath, one line, then open a pull request from session-files-<YYYY-MM-DD>: the line puts the commits on that branch and pushes it, and moves local <branch> back to origin's only after that, and only where that branch holds every commit <branch> has by then; another worktree, <path>, has <branch> checked out, so the reset runs there, and only while it still has it; where the line stops after its push, the commits are on session-files-<YYYY-MM-DD> already, so never run the whole line again: clear what is in the reset's way and run what follows the push on its own; where <path> has moved to another branch, run the line's merge-base call, and only where that exits 0 look with the second command beneath which worktree has <branch> checked out now, and run the third command beneath with that worktree's folder in place of <that worktree>, or, where none has, run the fourth command beneath; where the merge-base call stops it without a word, <branch> has a commit since that session-files-<YYYY-MM-DD> lacks, and the next line a run prints here names a branch for it; once origin takes pushes to <branch> again, and not before, run the fifth command beneath, which removes the record of its refusal\ngit -C \"<SPECS_PATH>\" branch --no-track session-files-<YYYY-MM-DD> refs/heads/<branch> && git -C \"<SPECS_PATH>\" push -u origin session-files-<YYYY-MM-DD> && git -C \"<SPECS_PATH>\" merge-base --is-ancestor refs/heads/<branch> refs/heads/session-files-<YYYY-MM-DD> && { test \"$(git -C <path> branch --show-current)\" = <branch> || { echo \"<branch> is no longer checked out there, so the line stops here\" >&2; false; }; } && git -C <path> reset --keep refs/remotes/origin/<branch>\ngit -C \"<SPECS_PATH>\" worktree list\ngit -C '<that worktree>' reset --keep refs/remotes/origin/<branch>\ngit -C \"<SPECS_PATH>\" switch --no-overwrite-ignore <branch> && git -C \"<SPECS_PATH>\" reset --keep refs/remotes/origin/<branch>\n<the record's removal>",
    # <sha7> names two commits here: pass a list, the run's commit first.
    "row.scope": "Specs repo: committed <sha7> (<N> files) on <branch> — not pushed: the push would also publish commits that are not this plugin's session-file commits, the oldest <sha7> <subject>, which carries <path>; push <branch> once they are ready to go, and the artifacts go with them",
    # Each replaces "which carries <path>" in row.scope.
    "row.scope.merge": "which is a merge commit",
    "row.scope.no-file": "which changes no file",
    # The push-scope row for the session branch where §8.4's test fails with reason branch-path; its bracketed clause
    # only where failed.sha names a merge commit.
    "row.scope.branch-path": "Specs repo: committed <sha7> (<N> files) on session/<identity> — not pushed: its pull request would also change <path>, which is not one of this plugin's session files[, and the branch's newest merge commit is <merge sha7> <subject>]; push session/<identity> once that change is ready to go, and the artifacts go with it",
    "row.scope.hook": "Specs repo: committed <sha7> (<N> files) on <branch> — not pushed: a pre-commit hook added <path>[, and <M-1> more] to this commit, so it carries more than this plugin's session files; check what the hook added before you push <branch>",
    "row.replayed": "Specs repo: committed <sha7> (<N> files) on <branch> — pushed after a replay: origin's <branch> had moved on, so the run replayed its <K> commit(s) onto it[, <D> of them already there and dropped][; <the register clause>]",
    "row.already-there": "Specs repo: committed <sha7> (<N> files) on <branch> — not pushed, and nothing is left to push: origin's <branch> had moved on and already holds every change <branch> carries, so <branch> now stands on it[; <the register clause>]",
    "row.moved": "Specs repo: committed <sha7> (<N> files) on <branch> — origin's <branch> had moved on, so the run replayed its <K> commit(s) onto it[, <D> of them already there and dropped][; <the register clause>] and moved <branch> there, but <<why>; the commits are on local <branch>, and a later run retries the push | push REFUSED by origin (<the reason in parentheses>): <the refusal>>",
    # <the remedy> one of the four below ("The push-rejected remedies"), none where the reason is checkout-moved, and <what comes first>
    # app.rejected.meets or app.rejected.unread, where the pull it names would write over a file, or that could not be read.
    "row.rejected": "Specs repo: committed <sha7> (<N> files) on <branch> — push REJECTED: origin's <branch> has commits this one lacks, and the run could not take them in: <reason clause>[; <what comes first>][; <the remedy>]",
    "row.failed": "Specs repo: committed <sha7> (<N> files) on <branch> — push FAILED (<reason>); the commit is local and a later run retries it",
    "row.nothing": "Specs repo: no session artifacts to commit",
    "row.locked": "Specs repo: skipped — another session holds the repo (index.lock); the next run picks the artifacts up",
    # §4 step 3 and §3.4's flush, where a rebase, merge, cherry-pick or revert, or an unresolved conflict, is in progress
    # in the checkout (session-branch.py's _in_progress, its marker or unmerged path <path>): nothing staged.
    "row.in-progress": "Specs repo: NOT COMMITTED — a rebase, merge, cherry-pick or revert, or an unresolved conflict, is in progress in the checkout (<path>), and this plugin stages and commits nothing in it until that is finished; the session files stay in your working tree, and the first run after it is finished commits them",
    "row.commit-failed": "Specs repo: NOT COMMITTED — the commit failed (<the first line of git's error or the hook's output>); the artifacts stay staged, and a later run commits them once git accepts the commit (a merge concluded, a hook satisfied)",
    # Followed by the G0 block.
    "row.blocked": "Specs repo: NOT COMMITTED — see the notice below",
    # Followed by the notice that set the flag.
    "row.superseded": "Specs repo: NOT COMMITTED — this run's state belongs to another session, which now holds this repository's tree, so this run's end wrote and committed nothing in it; what the run wrote there stays as it stands",
    "row.misrooted": "Specs repo: NOT COMMITTED — SPECS_PATH is misplaced, or the run's environment no longer matches the one it recorded; see the notice below",
    # §4 step 1's landing refused: held for a cause that passes, or for one that will not; the <which no key ...>
    # alternation by the stay's kind (STAY_KINDS, specs-git.py). row.held's tail, like pre.held.failed's, is its second
    # alternative where session-branch mode takes the files from the next run (specs-git.py's mode_takes).
    "row.held": "Specs repo: NOT COMMITTED — this run's preflight stayed on <branch>, <which no key of this run names | which is merged into <default> | where <command>'s run in this session was open when this run started>, and its files could not be committed on <default> without leaving it: <reason clause>; they stay in your working tree, <held for <default>, and the next run tries again | and the next run, in session-branch mode, drops this hold and commits them as that mode commits session files, or says why it cannot>",
    "row.held-stuck": "Specs repo: NOT COMMITTED — this run's preflight stayed on <branch>, <which no key of this run names | which is merged into <default> | where <command>'s run in this session was open when this run started>, and its files cannot be committed on <default> without leaving it: <reason clause>; they stay in your working tree, and no landing takes them; dropping the hold — as a later run on <default> or in session-branch mode does, or as you can — leaves them ordinary uncommitted files, which a later commit takes: see their change with the first command beneath, run on its own, put it on <default> yourself if you want it there, then run the second command beneath, which drops the hold\ngit -C \"<SPECS_PATH>\" show <sha7>\npython3 \"<specs-git.py's path>\" --specs \"<SPECS_PATH>\" land --default-ref <default-ref> --drop-held <sha7>",
    # §6's mid-run row (§3.5): a here form whose apply refused, or an end with no start that found a run open.
    "row.midrun-kept": "Specs repo: NOT COMMITTED — <command>'s run in this session is still open on <branch>, and this run's own changes could not be committed apart from that run's: <reason clause>; they stay in your working tree, and that run's terminal commit takes them with its own; if you stopped that run, /clear, typing <command> again[ with <keys>], or HEAD leaving the branch ends it, and a later run's commit takes them",
    "row.there": "Specs repo: nothing to commit on <default>, which already holds this run's session-file changes; they were taken out of your working tree on <branch>",
    # §4 step 1's here form: its first alternative on the default branch or a plugin branch, the second on a branch
    # this plugin does not push.
    "row.here": "Specs repo: committed <sha7> (<N> files) on <branch> — not pushed yet: <command>'s run in this session is still open on <branch>, so this run committed what changed since it started and moved nothing under that run; <the next push of <branch> this plugin makes, by that run or a later one, carries it | <branch> is yours to push, as the notice above said>, and that run's files are as they were in your working tree; if you stopped that run, /clear, typing <command> again[ with <keys>], or HEAD leaving the branch ends it",
    # An end whose commit is on HEAD's branch while another run of the session is open there, and which pushes nothing.
    "row.beside": "Specs repo: committed <sha7> (<N> files) on <branch> — not pushed yet: <command>'s run in this session is still open on <branch>, so this run pulled and pushed nothing, since either can move the files under that run; <the commit stays on local <branch> until the next push of <branch> this plugin makes, by that run or a later one | the commit stays on local <branch>, and no run pushes it: origin refused pushes to <branch> on <date>, and the next end that commits there names what to run>; if you stopped that run, /clear, typing <command> again[ with <keys>], or HEAD leaving the branch ends it",
    # §6's push-rejected row for the session branch (§8.4); the conflict ending replaces "; a later run takes them
    # in and pushes".
    "row.session-rejected": "Specs repo: committed <sha7> (<N> files) on session/<identity> — push REJECTED: origin's session/<identity> has commits this clone lacks, pushed from another clone under the same identity; a later run takes them in and pushes",
    "row.session-rejected.conflict-ending": ", which a later run takes in only once the two clones' copies agree, as this line says",

    # §6's appends and the pieces its paragraphs substitute.
    "app.hook-line": "Specs repo: <path>[, …] is now committed in <sha7>, put there by a pre-commit hook, and not pushed",
    # The push-refusal record: the command that removes it, and, for the older configuration-key record, the key named in
    # its path's place and the command that unsets it.
    "app.record-key": "branch.<branch>.workflowsPushRefused",
    "app.record-unset": "git -C \"<SPECS_PATH>\" config --unset branch.<branch>.workflowsPushRefused",
    "app.record-rm": "rm \"<record>\"",
    # Once per security/<slug>/ the replay's moves name; each <move> is app.register-move.
    "app.register-clause": "the rebuild of security/<slug>/ renumbered <move>[, <move>…], and the next run that records in that register lists the lines that cite an old number",
    "app.register-move": "[SEC#<from>] → [SEC#<to>] (<origin>, <whose number>)",
    # <whose number> in app.register-move, by the move's side.
    "app.register-move.run": "the local number",
    "app.register-move.remote": "origin's number",
    # On the rejected row, before its remedy: what the pull it names writes over (specs-git.py's _pull_meets).
    "app.rejected.meets": "before the pull: <the copies>",
    "app.rejected.unread": "look first, with the command beneath, run on its own, for a file an ignore rule hides: the pull writes over one without a word, and whether one stands in its way could not be read\ngit -C <path> status --short --ignored",
    "app.upstream-error": "; its upstream could not be set (<upstream_error>)",
    # row.moved's <why>, by the first that holds.
    "app.why.later-refused": "a later attempt could not take origin's newer commits in: <reason clause>",
    "app.why.moved-on": "origin's <branch> moved on again during each of its <attempts> attempts",
    "app.why.failed": "the push FAILED (<the status line's bracketed summary and its reason, or no status line>)",
    # The parenthesis of app.why.failed where the last attempt's push printed no status line.
    "app.why.failed.none": "no status line",
    "app.why.stopped": "session-branch.py stopped (<the first line of its stderr>)",
    # Where a later attempt refused with checkout-moved, an earlier one having moved the branch: replaces
    # "so <branch> was not moved;" in reason.checkout-moved inside app.why.later-refused.
    "app.why.checkout-moved": "so <branch> was not moved again;",
    # Session-branch mode (§8), in §6's order.
    "app.session.created": "; this run created local session/<identity> at <base short sha>",
    "app.session.conflict-default": "; merging <default> into session/<identity> left <path>[, …] unsettled — settle them in its pull request",
    "app.session.conflict-origin": "; origin's copy of session/<identity>, pushed from another clone, was not merged in: on <path>[, …] one clone changed what the other clone's copy still holds unchanged (an entry edited or removed, the header edited, the file deleted) — make the two copies agree, by making the same change on the clone that still holds it (standing on <default> there; a pending cost file the other relocated is relocated there too, never deleted by hand) or by undoing it on the other; the next run on the clone you changed commits it, and once that is pushed, a later run here merges and pushes",
    "app.session.sync-error": "; the merge of <default> into session/<identity> could not run (<sync.error>), and the next run tries again",
    # Once for each path unsettled names, then app.session.unsettled.close once after them; the show's operand is
    # session/<identity>:<path> as shell_path writes it.
    "app.session.unsettled": "; <path> and session/<identity>'s version of it each hold a change the other lacks, so it was left out of this commit and is as it was in your working tree — the command beneath shows the branch's version\ngit -C \"<SPECS_PATH>\" show <session/<identity>:<path>, as one shell word>",
    "app.session.unsettled.close": "; once a copy left out is the branch's version with your own entries added after it, in the line endings your checkout gives the file, the next run commits it, or says why it cannot, and an edit or removal of an entry the branch your specs checkout stands on holds can then be made again; until then lift will not discard it, so each move of the specs checkout is skipped",
    # In place of both where a filter covers the path (sb.commit's filtered): each such path, then the closing clause.
    "app.session.unsettled.filtered": "; git keeps <path> through a filter (git-lfs, say), so nothing here can put your copy and session/<identity>'s version of it together: it was left out of this commit and is as it was in your working tree — the command beneath shows the branch's version\ngit -C \"<SPECS_PATH>\" cat-file --filters <session/<identity>:<path>, as one shell word>",
    "app.session.unsettled.filtered.close": "; make a copy so left out hold what both hold and commit it on <default> by hand, and the next run takes it onto session/<identity>; until then lift will not discard it, so each move of the specs checkout is skipped",
    # In place of them for the paths something else was writing (sb.commit's busy), together.
    "app.session.unsettled.busy": "; not in this commit, since something else was writing it just then: <path>[, …] — your working copy is untouched, and the next run commits it",
    # sb.folders_gone's, once a folder.
    "app.session.folder-gone": "; <default> holds no <folder> any more, renamed or removed there, and session/<identity> still holds <path>[, …] in it, so its pull request would bring the folder back: before you merge that, check session/<identity> out in a worktree of its own (git worktree add), move them to the folder's new place with git mv, or remove them, commit, and remove the worktree, since no run commits session files while it stands",
    "app.session.ahead": "; your local <default> still holds <K> commit(s) origin lacks (<sha7>[, …]), whose files are on session/<identity> now — to drop them, run the command beneath, which looks again before it moves <default>, and moves nothing where a change of theirs is not on that branch\npython3 '<specs-git.py's path>' --specs '<SPECS_PATH>' drop-ahead --default <default> --branch session/<identity>",
    # In its place where the branch does not hold all of it (sb.commit's stays), save where another clause names the path.
    "app.session.stays": "; your local <default> still holds <K> commit(s) origin lacks (<sha7>[, …]), and session/<identity> does not hold <path>[, …] as they have it, so no command that drops them is named here: the command beneath shows them, and what to keep of them is yours to say\ngit -C '<SPECS_PATH>' log -p origin/<default>..<default>",
    "app.session.unsupported": "; session-branch mode is on for this clone, but this git's merge-tree cannot merge without a checkout (it needs --write-tree and -X), so these files stay on <branch> until git is upgraded",
    # What drop-ahead, the command app.session.ahead names, says to the person who runs it: the reason a clause of its own
    # (drop.refused.*), or reason.in-progress, reason.locked or reason.cannot-move.
    "drop.done": "Dropped <K> commit(s) from your local <default>, which stands at origin's now. Their files are on session/<identity>. <default> stood at <sha7> before: while git keeps it, the command beneath shows them.\ngit -C '<SPECS_PATH>' log <sha7>",
    "drop.none": "Nothing to drop: your local <default> holds no commit that origin's lacks.",
    "drop.refused": "Nothing was dropped, and nothing was moved: <reason>.",
    "drop.refused.not-standing": "the checkout at <SPECS_PATH> stands on <branch>, so switch to <default> first, then run this again",
    "drop.refused.detached": "the checkout at <SPECS_PATH> stands on no branch, so switch to <default> first, then run this again",
    "drop.refused.not-session": "<sha7> is no commit of session files alone, so it is yours to push or to keep",
    "drop.refused.no-branch": "there is no session/<identity> here to hold their files",
    "drop.refused.checked-out": "session/<identity> is checked out at <path>, so switch that checkout to another branch first, then run this again",
    "drop.refused.unheld": "session/<identity> does not hold <path>[, …] as your local <default> has it, so its commits stay there: the next run that ends on <default> takes along what it can, and the command beneath shows them\ngit -C '<SPECS_PATH>' log -p origin/<default>..<default>",
    "drop.refused.unpreserved": "<path>[, …] holds something uncommitted that session/<identity> lacks; the next run commits it there, so run this again after one",
    "drop.refused.would-overwrite": "moving the checkout would write over <path>[, …], which you changed, left untracked or ignore, so clear that first, then run this again",
    "drop.refused.branch-moved": "a commit or a switch was made meanwhile, so run this again",
    "drop.put-back": "The session files could not all be put back into your working tree (<reason>); the next run puts them back.",
    # The push-refused and refused-before remedy for the session branch.
    "app.session.refused-remedy": "once origin takes pushes to session/<identity>, run the command beneath, which removes the record of its refusal\n<the record's removal>",
    # The push-refused remedy where it names the default branch and was recorded; app.mode-on.no-identity replaces "session/<identity>" in it where no identity resolves.
    "app.mode-on": "from the next run on, session files go to session/<identity>, a branch of your own whose pull request lands them (session-branch mode), and these commits' files go there too",
    "app.mode-on.no-identity": "a session branch of your own, once GIT_USER_INITIALS names it",
    # D2: on either decline; <path> is artifacts() of the declared paths git status still lists.
    "app.declined": "; the deliverable at <path> remains uncommitted, as you asked",
    # Before the line, once for each --declined-from file end could not read; the end goes on without its paths.
    "end.declined-unreadable": "Specs repo: the declined paths in <file> could not be read (<reason>), so the line below does not name them",
    # Before the line, once for each list of automatic answers end wrote (§4, *The automatic answers*), and once where this session's
    # could not be written.
    "end.answers": "Automatic answers: <N> taken for you in session <session>, listed in <path>",
    "end.answers-kept": "Automatic answers: <N> of session <session> not in the specs repository (<reason>); listed in <file>, and the next run of this session that has a folder there adds what is missing",
    # Before the line, once for each member of the stop's tail profile the run made no call for (end --profile, §6), in the profile's order.
    "end.tail-missing": "NOTE: tail member <member> did not run — the <profile> tail runs it, and this run made no call for it.",
    # §6's *What was taken out of a session file*: lines of their own at the end of a call's print (specs-git.py's
    # looked_lines), <each file> one looked.file, looked.file.held or looked.file.not for each file of the line's kind, joined
    # by "; ", looked.more after eight, or looked.count alone for more than three files that were not looked through; <found>
    # published_text.py's own words.
    "looked.out": "Left out of <each file>. A mark stands in its place in the file. Where it was no secret, write it back there and commit the file yourself: no run takes anything out of a line that a commit holds.",
    "looked.file": "<file>: what looks like <found>",
    "looked.held": "Not committed, since what looks like a secret could not be taken out of <each file>. Take it out yourself, or commit the file yourself where it is none.",
    "looked.file.held": "<file>: <found> (<why>)",
    "looked.not": "Not looked through for passwords: <each file>.",
    "looked.file.not": "<file> (<why>)",
    "looked.count": "<n> files (<why>)",
    "looked.more": "…and <n> more",
    # §6, after a landing: in this order after the row its commit on <default> takes -- app.landed, app.landed.unlisted
    # where the run's start could not list the uncommitted paths, app.start-dirty-kept where the guard left paths out,
    # the register clause, app.held.stuck where a path was held alone -- then app.declined.
    "app.landed": "; this run's preflight stayed on <branch>, <which no key of this run names | which is merged into <default> | where <command>'s run in this session was open when this run started>, so its files were committed on <default> without leaving <branch>, and taken out of your working tree there",
    "app.landed.unlisted": "; its preflight could not list the uncommitted paths, so every session file uncommitted on <branch> went with them",
    # §4 step 1 (1)'s guard (P1): after the here row, after app.landed (and app.landed.unlisted, which never meets it),
    # after the pushed or replayed row of a here form, or after the there and nothing rows of the landing or the here
    # form, the snapshot paths that the guard left out of the run's change -- those of a class that is not appended, and
    # those the snapshot holds at false (a filtered file no read could tell); <branch> the stayed branch, or HEAD's in
    # the here form.
    "app.start-dirty-kept": "; <path>[, …] stayed out, as they stand in your working tree: uncommitted when this run started, they are left for a later commit on <branch>",
    "app.held.stuck": "; <path>[, …] could not go with them: <reason clause>; they stay in your working tree, and no landing takes them; dropping the hold — as a later run on <default> or in session-branch mode does, or as you can — leaves them ordinary uncommitted files, which a later commit takes: see their change with the first command beneath, run on its own, put it on <default> yourself if you want it there, then run the second command beneath, which drops the hold\ngit -C \"<SPECS_PATH>\" show <sha7>\npython3 \"<specs-git.py's path>\" --specs \"<SPECS_PATH>\" land --default-ref <default-ref> --drop-held <sha7>",

    # §6's reason clauses, by refused.reason, and §4 step 6's own three.
    "reason.conflict": "both sides changed <path>, or the folder holding it, and the run cannot settle it",
    "reason.register-rebuild": "both sides changed the security register <path>, which only a rebuild settles, and this command hands the run no register.py to rebuild it",
    # Where the call carried --register-rebuild: replaces reason.register-rebuild from ", which only" on.
    "reason.register-rebuild.failed": ", which only a rebuild settles, and that rebuild failed",
    "reason.would-overwrite": "moving the checkout would write over <path>[ and <M> more], which you changed, left untracked or ignore — once that is clear, the next run that commits session files on <branch> settles the push itself",
    "reason.cannot-replay": "this git cannot replay without a checkout (its merge-tree needs --write-tree and --merge-base, git 2.40 or later)",
    "reason.in-progress": "a rebase, merge, cherry-pick or revert, or an unresolved conflict, is in progress in the checkout (<path>)",
    "reason.locked": "<path> is held by another git process, or was left by one that died, and this plugin never deletes a lock",
    "reason.push-scope": "the push would now also publish <path's first seven characters>, which is not one of this plugin's session-file commits",
    "reason.checked-out": "another worktree, <path>, has <branch> checked out",
    "reason.fetch-failed": "fetching origin's <branch> failed",
    "reason.branch-moved": "<branch> moved while the run was replaying it",
    "reason.cannot-move": "git could not move the checkout onto the replay (a folder it cannot write, say), and nothing moved",
    "reason.checkout-moved": "the checkout switched to or from <branch> while the run was moving it — another session's preflight or handoff, say — so <branch> was not moved; the next run that commits session files on <branch> settles the push itself",
    "reason.not-run": "session-branch.py could not run (<the first line of its stderr>)",
    "reason.timed-out": "session-branch.py did not finish within 420 s, so <branch> may already stand on the replay, which the command beneath shows; the next run whose preflight gets past its guards retries the push where it stands on <branch> or <branch> is a plugin branch\ngit -C \"<SPECS_PATH>\" log -1 <branch>",
    "reason.session-mode": "session-branch mode is on, which replays nothing",

    # §6's landing reason clauses, by the landing's refused reason (LAND_REASONS, specs-git.py; locked reuses
    # reason.locked). <onto> is <default>, or HEAD's branch in the here form, which <default> names there too.
    "reason.land.dropped": "this run's copy of <path> drops a line that <onto> does not hold, which only you can settle",
    "reason.land.edited": "this run's copy of <path> changes or removes an entry, or the file's header, that was there when the run started, which only you can settle",
    "reason.land.forms": "<path> has other line endings on <default> than in your working tree",
    "reason.land.filtered": "<path> is kept in git through a filter (git-lfs, say), and <onto> does not hold the version of it this run started from, so nothing here can put the two together",
    "reason.land.filter-differs": "<onto>'s .gitattributes does not put <path> through the same filter (git-lfs, say) as this checkout's does, so what this run stored of it is not put there",
    "reason.land.deleted": "this run deleted <path>, which <default> holds in another version",
    "reason.land.folder-gone": "<default> does not hold the folder <path> is in",
    # The first where the call carried no --register-rebuild, the second where it did.
    "reason.land.register": "<path> needs its register rebuilt, <and this command hands the run no register.py to rebuild it | and that rebuild failed>",
    "reason.land.moved": "<default> moved twice while the run was committing on it",
    # The alternative by the printed detail (specs-git.py's checked_out_values): a refspec push that failed or was
    # rejected; no-remote; elsewhere; remote-deleted or origin-lacks; a push origin refused, recorded; refused-before,
    # worded as row.refused-before words it; a push origin refused that could be recorded neither way, as
    # app.unrecorded.
    "reason.land.checked-out": "another worktree, <path>, has <default> checked out, and <the push of the commit by refspec failed (<reason>) | there is no origin to push the commit to | your git configuration pushes <default> to <remote>, not to origin | origin has no <default> | origin refuses pushes to <default> (<the refusal>), so from the next run session-branch mode takes these files | origin refused pushes to <default> on <date> (<record>), so from the next run session-branch mode takes these files | origin refuses pushes to <default> (<the refusal>), but this could not be recorded (<error>, the configuration write's), so a later run pushes <default> again>",
    "reason.land.no-preflight": "this run stopped before its preflight, so nothing tells its files from that run's",
    # A run typed mid-run whose start took no snapshot (status could not run, or the start was cut off before taking
    # one), the open run still standing at its end: it commits nothing, by the landing or the here form (specs-repo-git
    # §4 step 1 (1)); on the mid-run row alone.
    "reason.land.no-snapshot": "this run's start took no snapshot of the session files then uncommitted, so nothing tells its files from that run's",
    # An end --resume whose here-form journal could not be finished while the open run still stands; <branch> the
    # journal's, which is HEAD's.
    "reason.land.unfinished": "<branch> moved on without the commit this run was making on it when it was cut off, so that commit was dropped unfinished",

    # The push-rejected remedies, <the remedy> of row.rejected (and of its Specs preflight: form): rejected; not-standing on a branch the run is not standing on, checked-out for that reason, its <path> the worktree's as
    # shell_path writes it, session-wrap around whichever applies in session-branch mode. checkout-moved names none:
    # the line ends at its reason clause.
    "remedy.rejected": "run the two commands beneath, one after the other\ngit -C \"<SPECS_PATH>\" pull --rebase --no-autostash origin refs/heads/<branch>\ngit -C \"<SPECS_PATH>\" push origin refs/heads/<branch>",
    "remedy.refused": "to land the commits on local <branch>, run the first command beneath, one line, then open a pull request from session-files-<YYYY-MM-DD>: the line puts the commits on that branch and pushes it, and moves local <branch> back to origin's only after that, and only where that branch holds every commit <branch> has by then; where git refuses the switch or the reset, a change in the working tree being in its way, the commits are on session-files-<YYYY-MM-DD> already, so never run the whole line again: clear the way and run what follows the push on its own; where that stops without a word, <branch> has a commit since that session-files-<YYYY-MM-DD> lacks, and the next line a run prints here names a branch for it; once origin takes pushes to <branch> again, and not before, run the second command beneath, which removes the record of its refusal\ngit -C \"<SPECS_PATH>\" branch --no-track session-files-<YYYY-MM-DD> refs/heads/<branch> && git -C \"<SPECS_PATH>\" push -u origin session-files-<YYYY-MM-DD> && git -C \"<SPECS_PATH>\" merge-base --is-ancestor refs/heads/<branch> refs/heads/session-files-<YYYY-MM-DD> && git -C \"<SPECS_PATH>\" switch --no-overwrite-ignore <branch> && git -C \"<SPECS_PATH>\" reset --keep refs/remotes/origin/<branch>\n<the record's removal>",
    "remedy.not-standing": "run the three commands beneath, one after the other, then switch back to <the branch the run stands on>\ngit -C \"<SPECS_PATH>\" switch --no-overwrite-ignore <branch>\ngit -C \"<SPECS_PATH>\" pull --rebase --no-autostash origin refs/heads/<branch>\ngit -C \"<SPECS_PATH>\" push origin refs/heads/<branch>",
    "remedy.checked-out": "run the two commands beneath, one after the other\ngit -C <path> pull --rebase --no-autostash origin refs/heads/<branch>\ngit -C <path> push origin refs/heads/<branch>",
    "remedy.session-wrap": "lift the session files out of git's way with the first command beneath, then <the remedy>, then put them back with the second command beneath\npython3 \"<the script's path>\" --specs \"<SPECS_PATH>\" lift --branch session/<identity>\npython3 \"<the script's path>\" --specs \"<SPECS_PATH>\" put-back --branch session/<identity> --default-ref refs/remotes/origin/<default>",

    # The preflight's own lines (§1 rule 5, §3.1, §3.4, §3.5, §4 step 6, §8).
    "pre.nonrepo": "Specs preflight: SPECS_PATH is <value>, which <is not a directory | is not in a git repository> — nothing this run writes there is committed or handed off; set SPECS_PATH to your specs repository's top level, where it is set, and re-run.",
    "pre.below-top": "Specs preflight: SPECS_PATH is <value>, below the top level of its repository (<top>) — a specs tree inside a larger repository is unsupported, because this plugin switches branches and commits in the repository SPECS_PATH belongs to, so this run switches and commits nothing there; set SPECS_PATH to a dedicated specs repository's top level.",
    # <git's first error line> reads text.pull-capped where the cap ended the pull.
    "pre.default-refused": "Specs preflight: origin's default branch <has a name holding a character outside letters, digits and . _ / @ + -, or starting with one other than a letter, a digit or _, which this plugin never writes into a command | is one a handoff made, on which no document has landed>; <default> stands in for it",
    # §3.2's, where origin named another branch in place of origin/HEAD's <old>, and where no default branch is known.
    "pre.default-renamed": "Specs preflight: origin has no <old> any more and names <default> as its default branch, so this run works from <default>; to record that in this clone, run the command beneath\ngit -C '<SPECS_PATH>' remote set-head origin <default>",
    "pre.default-unknown": "Specs preflight: no default branch is known here — this clone holds no main or master, and origin, asked for its own, <gave no answer | names none | names one that is never taken for it> — and <branch>, where this checkout stands, is not taken for it: until one is known, no document passes its gate, and nothing is switched, pulled, committed or handed off here. To record it, run the first command beneath on its own; where origin names none, end that command with the branch's own name in place of --auto; the others are for two cases alone: where origin does not have that branch yet, put it there first with the second command beneath, its own name in place of main; where this repository has none either, make it before that with the third command beneath, which makes it where this checkout stands; a branch a handoff made, and one whose name holds a character outside letters, digits and . _ / @ + -, is never taken for it, so where origin names such a one, give it another default branch\ngit -C '<SPECS_PATH>' fetch origin '+refs/heads/*:refs/remotes/origin/*' && git -C '<SPECS_PATH>' remote set-head origin --auto\ngit -C '<SPECS_PATH>' push -u origin main\ngit -C '<SPECS_PATH>' branch main",
    "pre.default-unknown.local": "Specs preflight: no default branch is known here — this repository has no origin and holds no main or master — and <branch>, where this checkout stands, is not taken for it, since a handoff made it: until one is known, no document passes its gate, and nothing is switched, pulled, committed or handed off here. <Switch to your default branch, then run again | No other branch here can be it, so it was never made: make main from <branch> with the command beneath, after which what <branch> holds counts as approved, then run again>\ngit -C '<SPECS_PATH>' branch main <branch>",
    # §3.2's host-key line, once in the run: <host> and <port> as keyscan_target gives them, [-p <port> ] dropped where
    # <port> is None, and <known-hosts name> the name known_hosts holds the key under (_host_key_line); the unnamed form where it gives no host.
    "pre.host-key": "Specs preflight: the fetch from origin failed host-key verification — ssh could not match <host>'s key to one this machine's known_hosts holds, so nothing can be fetched from origin or pushed to it here until it can, and this run tests merges against the ref it last fetched. To add the key, run the first command beneath on its own, and go no further before you have checked that each fingerprint it prints is one published for <host>, since a key that changed can mean the connection is being intercepted; then, where known_hosts holds a key for <host> that changed, remove that one with the second command beneath, and add the new one with the third command beneath. Where ssh reads this host's keys from elsewhere — a HostKeyAlias or UserKnownHostsFile in its configuration, or an ssh command git runs from core.sshCommand or GIT_SSH_COMMAND — add the key where that setup reads it instead.\nmkdir -p ~/.ssh && chmod 700 ~/.ssh && ssh-keyscan [-p <port> ]<host> > ~/.ssh/<host>.keyscan && ssh-keygen -lf ~/.ssh/<host>.keyscan\nssh-keygen -R <known-hosts name>\ncat ~/.ssh/<host>.keyscan >> ~/.ssh/known_hosts",
    "pre.host-key.unnamed": "Specs preflight: the fetch from origin failed host-key verification — ssh could not match its host's key to one this machine's known_hosts holds, so nothing can be fetched from origin or pushed to it here until it can, and this run tests merges against the ref it last fetched. That host is not named here, since origin's URL or ssh's configuration names it by no plain host name: run ssh-keyscan with that host into a file, print the fingerprint of each key it holds with ssh-keygen -lf, and check that each is one published for that host before you trust it; then, where known_hosts holds a key for it that changed, remove that key with ssh-keygen -R, and append the file to ~/.ssh/known_hosts, in a ~/.ssh of mode 700. Where ssh reads that host's keys from elsewhere — a HostKeyAlias or UserKnownHostsFile in its configuration, or an ssh command git runs from core.sshCommand or GIT_SSH_COMMAND — add the key where that setup reads it instead.",
    # §3.2's *One login question a run*, once in the run, at the end of what the call prints it happened in, or above its
    # question (asked_once).
    "origin.no-login": "Login: origin <asked for a login and got none it takes | had not let this run in when the run stopped waiting for it, as where a login window stays open>, so this run asks for none again. A stored login still works; without one this run goes on by what this clone holds, and what it cannot push stays here, as the line on it says. To be asked by no run, store a login for origin: a git credential helper where its address starts with https, a key in your ssh agent where it goes by ssh.",
    "pre.pull-failed": "Specs preflight: could not fast-forward <default> (<git's first error line>); the run goes on from it as it stands",
    # §3.4's, for row C's repair and branch-check too (submodules_line).
    "pre.submodules": "Submodules: what stands at <path list> is not the commit this checkout names for it, since no switch, pull, merge or replay this plugin makes updates a submodule. The command beneath does; it writes over a file an ignore rule hides in one, without a word, and moves one off a commit no branch there holds, so save such a file or commit first.\ngit -C \"<SPECS_PATH>\" submodule update --init --recursive --checkout -- <path list>",
    # After it, or alone: a submodule the new commit does not hold, whose folder git leaves (submodules_named_after).
    "pre.submodules.gone": "Submodules: a submodule still stands at <path list>, where this checkout holds none any more, since no switch, pull, merge or replay this plugin makes removes one. git status lists its folder as untracked: move it away, or remove it once nothing in it is wanted.",
    # §3's *The line on a project without a name*: the last line of a start, which watchbill_project.py's hint gives.
    "pre.no-name": "This project has no name on your Watchbill server yet: /workflows-core:project gives it one.",
    "pre.leave-failed": "Specs preflight: could not switch from merged <branch> to <default> (<git's first error line>)",
    # In these three, <the first line of its stderr> is the line the entry point's CLI prints on stderr:
    # specs-git: not run (<why>).
    "pre.merged-unknown": "Specs preflight: could not tell whether <branch> is merged (<the first line of its stderr>), so it reads unmerged",
    "pre.status-failed": "Specs preflight: could not list the uncommitted paths (<the first line of its stderr>), so nothing is staged",
    "pre.scope-failed": "Specs preflight: could not measure what a push of <branch> would publish (<the first line of its stderr>), so <branch> is not pushed",
    "pre.merged-flush": "Specs preflight: <branch> is merged, and this flush committed <sha7> on it, which no run pushes; to land it, standing on <default>, run the command beneath\ngit -C \"<SPECS_PATH>\" cherry-pick <sha7>",
    "pre.refused": "Specs preflight: <branch> not pushed — origin refused it (<the reason in parentheses>), and this <is recorded so no later run pushes it; <the remedy> | could not be recorded (<error>), so a later run pushes it again>",
    "pre.created.empty": "Specs preflight: created local session/<identity> at <base short sha>; no session file to commit yet",
    "pre.created.committed": "Specs preflight: created local session/<identity> at <base short sha>, and committed <sha7> on it",
    "pre.deleted": "Specs preflight: deleted merged <branch>",
    "pre.delete-failed": "Specs preflight: could not delete merged <branch> (<git's first error line>)",
    "pre.advisory-D": "Specs preflight: <branch> is merged into <default>, which git branch -d cannot see from here — delete it with the first command beneath, which deletes nothing once <branch> has moved[, then remove the record of origin's refusal of its pushes with the second command beneath]\ntest \"$(git -C \"<SPECS_PATH>\" rev-parse refs/heads/<branch>)\" = <tip> && git -C \"<SPECS_PATH>\" branch -D <branch>\nrm -f \"<record>\"",
    # Follows pre.advisory-D or pre.b2-squash where the branch's push-refusal record stands.
    "pre.pushed-left": "Specs preflight: pushed <N> session-file commit(s) left on <branch>",
    "pre.b2-config": "Specs preflight: <branch> left configuration this container cannot remove — run the command beneath where .git/config is writable\ngit -C \"<SPECS_PATH>\" config --remove-section branch.<branch>",
    "pre.b2-squash": "Specs preflight: <branch> is merged into <default> by a rebase or a squash, which git branch -d cannot see — delete it with the first command beneath, which deletes nothing once <branch> has moved[, then remove the record of origin's refusal of its pushes with the second command beneath]\ntest \"$(git -C \"<SPECS_PATH>\" rev-parse refs/heads/<branch>)\" = <tip> && git -C \"<SPECS_PATH>\" branch -D <branch>\nrm -f \"<record>\"",
    "pre.b4": "Specs preflight: left <branch> for <default>, since no key of this run names it — the branch and its pull request are as they were",
    # Appended to pre.b4 where the branch holds commits a push would publish.
    "pre.b4.count": "; <N> commit(s) on it are not on origin, and a later run's preflight pushes them where §4 step 5 lets it",
    "pre.stay": "Specs preflight: staying on <branch> — specs_git: misrooted, so no branch is switched (it would have <switched to <default> and deleted it, as it is merged | switched to <default>, as no key of this run names it>)",
    # pre.stay's form for a run whose status could not run (specs-repo-git §3.5).
    "pre.stay.unlisted": "Specs preflight: staying on <branch> — the uncommitted paths could not be listed, so no branch is switched (it would have <switched to <default> and deleted it, as it is merged | switched to <default>, as no key of this run names it>)",
    # pre.stay's form under a run typed mid-run (specs-repo-git §3.5), <command> the open run's.
    "pre.stay.midrun": "Specs preflight: staying on <branch> — <command>'s run in this session is still open on it, so no branch is switched (it would have <switched to <default> and deleted it, as it is merged | switched to <default>, as no key of this run names it>)",
    # §3.2's held stage, each held entry by what came of it; <branch> HEAD's.
    "pre.held.landed": "Specs preflight: committed <sha7> (<N> files) on <default>: the session files an earlier run held for it, now committed without leaving <branch> and taken out of your working tree there",
    "pre.held.failed": "Specs preflight: could not commit the session files an earlier run held for <default> (<reason clause>); they stay in your working tree, <and the next run tries again | and the next run, in session-branch mode, drops this hold and commits them as that mode commits session files, or says why it cannot>",
    "pre.held.stuck": "Specs preflight: the session files an earlier run held for <default> cannot be committed there: <reason clause>; they stay in your working tree, and no landing takes them; dropping the hold — as a later run on <default> or in session-branch mode does, or as you can — leaves them ordinary uncommitted files, which a later commit takes: see their change with the first command beneath, run on its own, put it on <default> yourself if you want it there, then run the second command beneath, which drops the hold\ngit -C \"<SPECS_PATH>\" show <sha7>\npython3 \"<specs-git.py's path>\" --specs \"<SPECS_PATH>\" land --default-ref <default-ref> --drop-held <sha7>",
    # §3.2's held stage, for each here-form journal it finishes with its commit on HEAD's branch, <branch> HEAD's.
    "pre.here.finished": "Specs preflight: finished the commit an earlier run was making on <branch> when it was cut off: <sha7> (<N> files), that run's own session files, committed apart from another run's",
    # §3.4's flush, of a held file changed since it was held.
    "pre.held.changed": "Specs preflight: <path> changed after an earlier run held it for <default>, so it is committed here as it stands, and left out of the held commit",
    "pre.rerun-failed": "Specs preflight: could not switch back to <branch> (<git's first error line>); this run goes on from <current>",
    # The re-run's switch back left undone where status could not run earlier in the run (specs-repo-git §3.5).
    "pre.rerun-stay": "Specs preflight: staying on <current> — the uncommitted paths could not be listed, so no branch is switched (it would have switched back to <branch>, as a key of this run names it)",
    # §8.1's, once in a run, by its start, or by the end of a run that ran no preflight.
    "session.waiting": "Session branch: your initials name session/<initials>, and this run still goes on with session/<identity>, the one used so far, so that none of its files is left behind; the first run that finds them all on <default> takes the new name[, and until then the files <that branch> holds are not in this checkout]. To get there, <merge session/<identity>'s pull request, or open one with the command beneath | merge session/<identity> into <default>, once its files are lifted out of this checkout, since git refuses to write over them>\ngh pr create --head session/<identity> --base <default>",
    "pre.session-not-run": "Specs preflight: session-branch.py could not run (<the first line of its stderr>)",
    "pre.stopped": "Specs preflight: stopped early (<the error>) — what it did is above, and the next run's preflight goes on from where this one stands",
    # §8: commit-artifacts' report of a lift or put-back around step 2, or a step 4 commit after a lift's commit made the
    # run's, that could not run; printed before the outcome line.
    "end.session-not-run": "Specs repo: session-branch.py could not run (<the first line of its stderr>)",
    "end.stopped": "Specs repo: NOT FINISHED — the terminal step stopped early (<the error>); what it committed or pushed is as it left it, and the next run's preflight tries the rest again",
    # The reason a push or pull the 60 s cap ended gives in place of git's.
    "text.push-capped": "the push did not finish within 60 s",
    "text.pull-capped": "the pull did not finish within 60 s",
    # §8.3: in place of git's first error line where a second unpreserved skipped a wrapped move.
    "text.lift-unpreserved": "lift found <path>[, …] not yet on session/<identity>",
    # §3.2's offline note: carried as start's offline_clause, never printed by the script.
    "text.offline": "offline — ancestry checked against the last-fetched ref",

    # §3.5's *A pipeline command asks first*: the start's question, which start returns in its JSON's ask and never
    # prints. ask.open-run is the line the skill prints above the array; ask.run renders one open run, and <runs> is
    # each open run's rendering joined by "; "; ask.choice.finished and ask.choice.stop are the start's array, in its
    # order; ask.stopped is the line the run prints on its second option.
    "ask.open-run": "Another run of this session is still open on <branch>: <runs>. <this command> starts nothing beside a run still in progress, so say whether it is.",
    "ask.run": "<command>, started <started>[ with <keys>]",
    "ask.choice.finished": "Finished or abandoned — end its protection and go on",
    "ask.choice.stop": "Still in progress — stop <this command> here",
    "ask.stopped": "Run stopped: <runs> is still in progress on <branch>, so <this command> did not start. Finish that run, then type <this command> again; if you stopped it and will not go back to it, type <this command> again and answer \"Finished or abandoned\".",
    # §3.5's *A re-run asks before it moves*: the moving question, which each scripted move of the checkout returns in
    # its JSON's ask where another run of the session is open on HEAD's branch (specs_git_handoff.others_open) -- a
    # re-run's or a continuation's (ask.rerun.*, both), row C's repair's, branch-check's switch's, and a handoff's at its consent step and before its
    # move. ask.open-run.moving is the line above its array; the array is ask.choice.finished, then ask.choice.wait;
    # ask.wait is the line the run prints on its second option, its <the move> the move's name: one of the ask.rerun.*
    # names below, each filled with its <target>, or rom.repair.move, bc.switch.move or hand.switch.move.
    "ask.open-run.moving": "Another run of this session is still open on <branch>: <runs>. <this command> moves nothing under a run still in progress, so say whether it is.",
    "ask.choice.wait": "Still in progress — move nothing and wait",
    "ask.wait": "Nothing moved: <runs> is still in progress on <branch>, so <the move> waits. Say when to go on, and the run makes it again.",
    "ask.rerun.switch-back": "the preflight's switch back of <target>",
    "ask.rerun.catch-up": "the preflight's catch-up of <target>",
    "ask.rerun.merged-leave": "the preflight's merged-branch leave of <target>",
    "ask.rerun.b2": "the preflight's B2 leave of <target>",
    "ask.rerun.b4": "the preflight's B4 leave of <target>",
    "ask.rerun.replay": "the preflight's replay of <target>",

    # addressing §3 specs-root-check's stop, each form the text inside its label.
    "root.one-line": "SPECS_PATH_INSIDE_TREE: SPECS_PATH is <value>, which <is itself a specifications/ directory | is inside the specifications/ directory | is itself a specs folder, asserting key <key> | holds the specs folder <subdirectory> directly> — every folder lives under $SPECS_PATH/specifications/, so this run would look for and create folders in the wrong place; it wrote nothing under that path, and its cost and feedback are reported here instead. Set SPECS_PATH to <the value the walk found | the directory that holds specifications/> where it is set, and re-run.[ <the value the walk found> is not the top level of its repository (<that repository's top level>), and a specs tree inside a larger repository is unsupported: this plugin switches branches and commits in that repository.]",
    "root.stray": "SPECS_PATH_INSIDE_TREE: SPECS_PATH is <value>, <the top level of its repository | which holds <value>/specifications/>, and holds the specs folder(s) <subdirectory>[, <subdirectory>…] outside <value>/specifications/, where every folder lives. SPECS_PATH names the right directory; move <subdirectory>[, <subdirectory>…] into <value>/specifications/ yourself, commit the move, then re-run — the plugin moves nothing. This run wrote nothing under <value>, and its cost and feedback are reported here instead.[ <value> is not the top level of its repository (<that repository's top level>), and a specs tree inside a larger repository is unsupported: this plugin switches branches and commits in that repository.]",
    "root.two-readings": "SPECS_PATH_INSIDE_TREE: SPECS_PATH is <value>, which holds the specs folder <subdirectory> directly, and nothing on disk says whether <value> is a specs tree under another name or a specs root. If it is a specs tree under another name, its folders belong in a directory named specifications/, and SPECS_PATH names that directory's parent: <move them into <the parent of <value>>/specifications/ yourself, commit the move, and set SPECS_PATH to <the parent of <value>> | set SPECS_PATH to the parent of the specifications/ directory <value> is a mount of, and mount that parent whole rather than the tree alone>, where it is set. If it is a specs root, move <subdirectory> and every other specs folder beside it into <value>/specifications/ yourself and commit the move<, and make <value> the top level of a git repository, which it is not | ; <value> is not the top level of its repository (<that repository's top level>), and a specs tree inside a larger repository is unsupported: this plugin switches branches and commits in that repository>. Then re-run — the plugin moves nothing. This run wrote nothing under that path, and its cost and feedback are reported here instead.",
    # The left-behind line, whole: never filled whole (its clauses repeat); left_behind() renders it from the
    # opening this text holds before root.left-behind.nested, then its pieces.
    "root.left-behind": "<in the two-readings form only: If <value> is a specs tree under another name, m|M>isrooted runs left: <value>/specifications/ (<folder>, …), which belongs in <the value the walk found>/specifications/ | the specs repository's specifications/, and which the first run after SPECS_PATH is fixed searches for keys and commits bookkeeping from, in the wrong place, unless it is moved first; <value>/<bookkeeping directory>/, which belongs at <the value the walk found>/<bookkeeping directory>/ | the same path at the specs repository's top level[, which the first run after SPECS_PATH is fixed commits there in the wrong place unless it is moved first]; …. Move them yourself, commit the move, then re-run — the plugin moves nothing.",
    "root.left-behind.nested": "<value>/specifications/ (<folder>, …), which belongs in <the value the walk found>/specifications/ | the specs repository's specifications/, and which the first run after SPECS_PATH is fixed searches for keys and commits bookkeeping from, in the wrong place, unless it is moved first",
    "root.left-behind.dir": "<value>/<bookkeeping directory>/, which belongs at <the value the walk found>/<bookkeeping directory>/ | the same path at the specs repository's top level[, which the first run after SPECS_PATH is fixed commits there in the wrong place unless it is moved first]",
    "root.left-behind.close": ". Move them yourself, commit the move, then re-run — the plugin moves nothing.",

    # addressing's lines that address.py prints: §3.1's ADDRESS_FOLDER_NAME, its <where> addr.at's or addr.below's text or the
    # bare subject; §3.3's ADDRESS_AMBIGUOUS; §1's and §4's stops; the notes on a reading and on an old layout; §2's position.
    "addr.at": "<subject> — entry <n> of the checkout's listing of <P>'s folders, at depth <d> below SPECS_PATH (<SPECS_PATH>) —",
    "addr.below": "<subject> — a folder below <P> —",
    "addr.name": "ADDRESS_FOLDER_NAME: <where> is named outside workflows-core:addressing §2's class of a folder's name (letters, digits and combining marks of any script and . _ @ + -, first a letter, a digit or _, no ..), so this run reads nothing under it and stops. Rename that folder into the class, or move it out of <P>, then re-run.",
    "addr.unreadable": "ADDRESS_FOLDER_NAME: <where> could not be read, so this run cannot tell what it holds and stops before reading anything under it. Make it readable[, or move it out of <P>], then re-run.",
    "addr.control": "ADDRESS_FOLDER_NAME: <subject> — its path holds a line feed, another control character or a bidirectional control, or is not UTF-8, so this run prints none of it and stops before reading anything under it. Rename each directory on that path whose name holds such a character or is not UTF-8 — setting SPECS_PATH anew where one is in it — then re-run.",
    "addr.link": "ADDRESS_FOLDER_NAME: <subject> is reached through a symbolic link: <link>, below SPECS_PATH (<SPECS_PATH>), is one. Git keeps a link and never what it points to, and one somebody committed can point anywhere on this machine, so this run reads and writes nothing through it. Put the file or the folder itself in its place, then re-run — or, where the link is your own, <remedy>.",
    "addr.link.path": "give this run the path of the folder it points to",
    "addr.link.search": "give this run the path of the folder it points to, or, where it is not that key's folder any more, give the link another name",
    "addr.link.root": "set SPECS_PATH to the folder that holds the specifications/ it points to — or, where that folder has another name, rename it to specifications first",
    "addr.ambiguous": "ADDRESS_AMBIGUOUS: <folder list> each assert the key <KEY>, and a key is one folder's, so this run stops rather than pick one. Correct the key: of the one that is not <KEY>'s — or give this run the path of the one you mean in the key's place, <address list> — then re-run.",
    "addr.ambiguous.name": "ADDRESS_AMBIGUOUS: <folder list> each bear the name <TOKEN>, so this run stops rather than pick one. Rename one of them — or give this run the path of the one you mean in the name's place, <address list> — then re-run.",
    "addr.bare": "ADDRESS_AMBIGUOUS: <folder list> <holds | each hold> no document that asserts a key, and <its name reads | their names read> as <KEY>'s and as a longer key's, so this run stops rather than take one for <KEY>'s. In the frontmatter of the document such a folder is read by — prd.md, epic.md, a slice's brd-link.md or a root's brd/brd-inventory.md, or idea.md where it holds no prd.md — write key: <KEY> and the folder's kind, kind: prd, kind: epic or kind: brd, where the folder is <KEY>'s, and its own key and kind where it is not, a folder named by that key alone taking a slug too; then re-run.",
    "addr.disagrees": "ADDRESS_KEY_DISAGREES: <path> asserts the key <KEY>, and its name does not begin with it, so this run cannot tell which of the two is right and stops. Correct the key: in the folder's document, or rename the folder, then re-run.",
    "addr.kind": "ADDRESS_KIND: <path> asserts kind: <kind>, and this run takes a folder of kind: <KIND>, so it stops.",
    "addr.gone": "ADDRESS_FOLDER_GONE: '<TOKEN>' named a folder when this run read it, on <the branch <branch> | a detached HEAD>, and <this checkout now stands on the branch <branch> | HEAD, detached now>, where that folder is not. Nothing was created. Merge the branch it was read on, then re-run; do not create the folder a second time.",
    "addr.prefix": "'<TOKEN>' names a <prefix>- folder, and this command creates a <its kind>- folder — re-run it with the bare key <key>.",
    "addr.read.colon": "Read '<TOKEN>' as '<bare>' — the colon behind it is no part of a key.",
    "addr.read.name": "Read '<TOKEN>' as the key <key> — the name of its folder, <path below specifications/>.",
    "addr.read.prefix": "Read '<TOKEN>' as the key <key> — <prefix>- is a folder kind prefix, not part of a key.",
    "addr.legacy": "<folder> bears no kind prefix: the layout from before the prefixes, deprecated and still read.",
    "addr.no-directory": "SPECS_PATH is <value>, which is no directory, so no folder can be looked up in it.",
    "addr.position": "entry <n> of the <checkout's | default branch's> listing of <P>'s <folders | files>",
    "addr.remedy": "rename it into workflows-core:addressing §2's class — letters, digits and combining marks of any script and . _ @ + -, first a letter, a digit or _, no .. — or move it out of <P>",
    "addr.unlisted": "<P>, in this checkout, could not be listed, so which <kind> it holds is not known: it is never read as holding none.",
    "addr.unlisted.ref": "<P>, on <ref>, could not be listed, so which <kind> it holds there is not known: it is never read as holding none.",

    # session-hygiene §7's notice, which end's environment comparison prints (D4).
    "env.changed": "Environment changed: started in <the values the line recorded>, now <the values printed now> — nothing more is committed, handed off or recorded here, and what this run already wrote stays where it is. Re-run in the container the run started in.",
}

# The rows of specs-repo-git §6's table that commit-artifacts may end on, in its order.
ROWS = (
    "pushed-plugin", "pushed-default", "pushed-session", "no-identity", "no-default", "session-not-run", "not-ours", "no-remote",
    "elsewhere", "remote-deleted", "origin-lacks", "refused-before", "push-refused", "scope", "replayed",
    "already-there", "moved", "rejected", "failed", "nothing", "locked", "in-progress", "commit-failed", "blocked",
    "misrooted",
    "superseded", "held", "held-stuck", "midrun-kept", "there", "here", "beside", "silent",
)

BLOCKS = ("g0", "g1", "g2")
SOURCE_NAMES = {"srg": "specs-repo-git.md", "addressing": "addressing.md", "hygiene": "session-hygiene.md"}

# The lines a tail call prints (specs_git_tail.py), each the exact text of one line of the reference its id's prefix
# names in TAIL_SOURCES -- cost.lower-bound, of three -- its <…> placeholders and […] segments as that source writes
# them; tail_pins() finds each one there. A call prints only these and T's env.changed; every other outcome is a field
# of its JSON.
TAIL_T = {
    # feedback-emission §5 and §6 emit-auto: tail feedback's line for an emit-auto call with no entry to write.
    "fb.no-signal": "no plugin-facing signal — nothing persisted",
    # feedback-emission §2 tier 2's notice, printed where tail feedback wrote the unfiled file.
    "fb.unfiled": "unfiled — move under the PRD dir if it belongs to one.",
    # feedback-emission §6 *In a script*: tail finish's line for the entries it wrote, for those that no file took, and for a step
    # of the end that failed, whichever it is.
    "fb.logged": "session feedback: <n> logged[, <m> logged before] — <file>",
    "fb.kept": "session feedback not written (<reason>) — <n> kept in this report only",
    "fb.step-failed": "a step of this run's end failed, <step>: <reason>",
    # followup-emission §2's report-only notice where no folder resolved, printed by tail followups with the number of
    # its items that have none. Its source writes that count as a bare N, which fill_count() renders.
    "fu.no-folder": "⚠ No resolved folder — N follow-up(s) kept in this report only.",
    # followup-emission §2's report-only notice under specs_git: misrooted, whether or not a folder resolved, printed by
    # tail followups with the number of its items; its N rendered by fill_count(), as fu.no-folder's is.
    "fu.misrooted": "⚠ SPECS_PATH is misplaced, or the run's environment changed (specs_git: misrooted) — N "
                    "follow-up(s) kept in this report only.",
    # followup-emission §5's report of a match, printed by tail followups once for each item it skipped as the repeat
    # of an open line.
    "fu.skip": "SKIP — already exists",
    # followup-emission §8 Guarded's outcome for one file written; tail followups prints one line, each file's
    # rendering joined by "; ", as §8 joins them.
    "fu.written": "<N> follow-up(s) written to <file>",
    # followup-emission §2's report-only notice for a folder whose follow-ups.md cannot be written, printed by tail followups.
    "fu.unwritable": "⚠ <folder> cannot be written here — <n> follow-up(s) kept in this report only.",
    # followup-emission §8 Guarded's two outcomes where nothing was written, printed by tail finish.
    "fu.none": "follow-ups: none written",
    "fu.cancelled": "follow-ups: none written — the preview was cancelled",
    # cost-emission §1's line where no transcript holds the run's invocation, printed by tail cost with the cwd's slug.
    "cost.no-transcript": "cost not measured — no transcript under ~/.claude/projects/<cwd-slug>/ holds this run's "
                          "invocation",
    # cost-emission §6.1's warning, its three lines as the fenced block writes them; tail cost prints each as a line.
    "cost.lower-bound": "⚠ Cost estimate is a lower bound — <model-id> is unpriced (<reason>) and\n"
                        "accounts for the most tokens in this run; its cost is recorded as null and\n"
                        "excluded from cost_computed_usd. See the maintainer checklist (§12) to price it.",
    # cost-emission §11 step 8, §13.4 and §9, printed by tail finish: where the entry stands, or that no file took it; a claim that
    # matched nothing; a deferred file that is no record list; this session's pending file, above its question; and the others.
    "cost.wrote": "session cost: entry in <file>",
    "cost.kept": "session cost: entry not written (<reason>) — kept in this report only",
    "cost.lost": "cost attribution for <command> lost — this session's transcript does not show where it began",
    "cost.unreadable": "deferred cost records unreadable — left as they are",
    "cost.pending": "pending cost file of this session: <date>, <commands>, $<total>",
    "cost.others": "Pending cost files not moved: <n> in <SPECS_PATH>/dev-workflows-cost/ — where you know the PRD of one, move its "
                   "entries by hand into that PRD folder's dev-workflows/cost/.",
    # cost-emission §11 Guarded's line for a cost step that an earlier session of the run began.
    "cost.begun": "NOTE: cost not measured — an earlier session of this run began its cost entry and never recorded its end, and "
                  "measuring again could count the same spend twice. That entry may be missing. This session's cost checkpoint is "
                  "not advanced either, so the next command's cost entry in this session also counts this run's spend since the "
                  "last checkpoint.",
    # §6.1's <reason>, the row's note in words, for each note it gives words to: pieces of cost.lower-bound, each put
    # in its <reason>.
    "cost.why-model": "absent from cost-prices.yaml",
    "cost.why-fast": "no fast-mode rates for this model in cost-prices.yaml",
    "cost.why-geo": "no multiplier for inference_geo <value> in cost-prices.yaml",
    "cost.why-long": "no prompt-length threshold for this model in cost-prices.yaml",
    # run-flags §5 step 1's line where no transcript holds the run's invocation, printed by tail skip-cost.
    "flags.no-transcript": "cost checkpoint not advanced — no transcript holds this run's invocation",
    # run-flags §5 step 3's line, printed by tail skip-cost once for each deferred record it drops, with the record's
    # command.
    "flags.dropped": "cost attribution for <command> dropped (--skip-costs)",
    # run-flags §5 step 3's line where the deferred file cannot be read or is not cost-emission §13.1's record list,
    # printed by tail skip-cost once.
    "flags.unreadable": "deferred cost records unreadable — dropped (--skip-costs)",
    # run-flags §6's report lines, printed by tail finish: under --skip-costs by what set it, and under --skip-feedback.
    "flags.skipped": "Session cost: skipped (--skip-costs)",
    "flags.skipped-env": "Session cost: skipped (WORKFLOWS_SKIP_COSTS)",
    "flags.bugs": "Session feedback: bugs-only (--skip-feedback) — N defect(s) persisted",
    # session-hygiene §1's *Location*, third rung: the line where the resume pointer cannot be persisted, printed by
    # tail resume where SPECS_PATH is unset or not writable, or its write fails for any reason but rp.taken's.
    "rp.no-specs": "⚠ could not persist a resume pointer — set $SPECS_PATH",
    # session-hygiene §1's *Location*, first rung: the line where the pointer's name already stands, printed by tail
    # resume in place of rp.no-specs, whose remedy does not apply to it.
    "rp.taken": "⚠ could not persist a resume pointer — its name is already taken, and nothing was overwritten; "
                "write it again in the next second",
    # session-hygiene §1's line for a pointer an earlier run left that cannot be read, printed by tail finish.
    "rp.unreadable": "resume pointer left as it is, unreadable: <file>",
    # run-folder §2's line for a run folder a call could not use, printed by tail look and tail finish, which go on without it.
    "rf.gone": "NOTE: run folder no longer usable (<the script's stderr line>); continuing without it — this run cannot be "
               "resumed from here",
}

TAIL_SOURCES = {"fb.": "feedback-emission.md", "fu.": "followup-emission.md", "cost.": "cost-emission.md",
                "flags.": "run-flags.md", "rp.": "session-hygiene.md", "rf.": "run-folder.md"}

# The lines a scripted gate of workflows-core:phase-handoff prints (specs_git_handoff.py), and the lines and arrays its
# scripted handoff prints or presents (hand.), each the exact text of one line, option or finding of that reference, as it writes it (a table cell's \| read as |) -- save the loc. lines, the exact
# text of workflows-core:addressing §3's; ph_pins() finds each one in its reference. A
# <path> a line shows is written by shown_path; one inside single quotes in a command is written by sq_path, given as
# its occurrence of <path> in a list, in the template's order (fill), so a path holding $(, a backtick, a quote or a
# space is one word where the line is pasted.
PH_T = {
    # §3.3 row B's pass line, and the line row B prints where the branch is the run's own by G1's ending alone and
    # <path> holds an uncommitted change on it [M1].
    "rom.pass.amending": "reading <path> from your in-progress <branch>, which amends the approved version on <default>",
    "rom.pass.amending-g1": "reading <path> from your in-progress <branch>, which amends the approved version on <default>; <path> holds uncommitted changes this run did not make, which it reads as part of that amendment",
    # §3.3 row A's untracked-copy line, in B78's two forms: the first alternative where §2.2's *An untracked copy that
    # holds the default branch's bytes* finds the copy holding <default-ref>'s bytes, the second where git's filters
    # alone make it identical. <path>: shown twice, then sq_path in every command.
    "rom.untracked": "Untracked copy: <path> is identical to <default>'s copy, but git does not track it here, so git can refuse a switch or a merge onto a branch that holds <path> while it stands. Before one, <remove it with the first command beneath, which loses nothing, or commit it with the second and third commands beneath | commit it with the second and third commands beneath>.\ngit -C \"<SPECS_PATH>\" cat-file blob <blob>|cmp -s - \"<SPECS_PATH>\"/'<path>' && rm -- \"<SPECS_PATH>\"/'<path>'\ngit -C \"<SPECS_PATH>\" add -f -- ':(literal)<path>'\ngit -C \"<SPECS_PATH>\" commit -m 'Add <path>' -- ':(literal)<path>'",
    # §3.6's degraded clause, printed where the preflight could not fetch (the record's offline) or on a read-only mount
    # with origin.
    "rom.degraded": "offline — ancestry checked against the last-fetched ref",
    # §3.7's *A --started that names no record* (GATE-STARTED-NONE): opening the call's print -- or row C's question's,
    # above its finding -- where its --started names no record of <command> in this session; never on row H, nor on the
    # --repair and --repair-declined calls.
    "rom.started-none": "Phase handoff: --started <stamp> names no record of <command> in this session, so require-on-main read none of what that record holds: the run key set and the branches this run's handoffs stood on, its preflight kept and its branch-check switched it to, so no branch here reads as this run's own (row B), and row C's repair, where it is offered, can switch off a branch this run amends; the run's specs_git: blocked or misrooted flag, its Environment: line and its offline mark; the paths whose row C repair it has made; and its session-branch mode, read from the checkout instead.",
    # §3.3's finding of each stopping row: what its stop names as found.
    "rom.finding.i": "HEAD is detached, or on a branch whose name no command may name, so <path> is not checked",
    "rom.finding.g": "<default-ref> does not exist here, so <path> cannot be checked against <default>",
    "rom.finding.g.unknown": "no default branch is known here, so <path> cannot be checked against it",
    "rom.finding.g.unread": "git could not read <path> here (<git's first line>), so it cannot be checked against <default>",
    "rom.finding.g.link": "<link> is a symbolic link <in this checkout | on <ref>>, so <path> is not read: git keeps a link and never what it points to, and one somebody committed can point anywhere on this machine",
    "rom.finding.bprime.no-base": "<path> differs from <default>'s copy, and this clone holds no commit <branch> and <default> share, so whether <default> changed <path> after <branch> was cut cannot be told",
    "rom.finding.bprime.first": "<path> changed on <default> after <branch> was cut, and <branch> has not changed it",
    "rom.finding.bprime.last": "<path> changed on <default> after <branch> was cut, and <branch> changed it too, so its copy lacks what <default> changed",
    "rom.finding.cprime": "<path> differs from <default>'s copy, and the switch to <default>, or the pull after it where origin exists, would not carry these files, or would carry them unsettled: <path list>",
    "rom.finding.cdoubleprime": "<path> differs from <default-ref>'s copy by a change made here on <default> — not committed, or committed and not pushed — which no switch or pull settles",
    # C″'s, where no commit <default> here holds that <default-ref> lacks touches <path>, and its working copy is HEAD's.
    "rom.finding.cdoubleprime.diverged": "<path> differs from <default-ref>'s copy by a change <default> here lacks, and <default> here holds commits <default-ref> lacks, so no fast-forward pull brings it level",
    "rom.finding.c": "<path> here differs from <default-ref>'s copy",
    "rom.finding.c.misrooted": "<path> here differs from <default-ref>'s copy, and this run carries specs_git: misrooted (<that notice's first line>), so no switch or pull is offered",
    "rom.finding.c.read-only": "<path> here differs from <default-ref>'s copy, and $SPECS_PATH is mounted read-only here, so no switch or pull is offered",
    # §3.3's *Row C's repair*: row C's finding where the --repair call stopped at its switch -- git's first line, or
    # specs-repo-git §8.3's lift found line where a second unpreserved skipped it -- or at its pull, its cap ending it or
    # the local <default> holding no commit <default-ref> lacks; where it holds one, the repair re-tests instead.
    "rom.finding.c.refused": "<path> here differs from <default-ref>'s copy, and the repair could not switch to <default> (<git's first line>)",
    "rom.finding.c.pull": "<path> here differs from <default-ref>'s copy, and the repair's pull of <default> failed (<git's first line>)",
    "rom.finding.d": "<path> is on branch <branch> with PR #<n> open, not merged",
    "rom.finding.e": "<path> is on branch <branch> and was never handed off",
    # §3.5: row E's wording plus its note, where the pull-request probe could not answer.
    # Where origin was asked and no longer has the branch, and where the only branch that holds the path is one whose name
    # no command may hold, named by its commit.
    "rom.finding.e.gone": "<path> is on branch <branch>, which origin had and has no longer, and which is not merged into <default>, so this clone holds the last copy it knows of",
    "rom.finding.e.unnamed": "<path> is on a branch whose name this plugin writes into no command, at commit <commit>, and not on <default>",
    # Ends the finding of row D or E where the clone is shallow and shares no commit between the branch and <default-ref>.
    "rom.finding.shallow": " — this clone is shallow, so whether <default> has removed it since that branch was cut cannot be told",
    "rom.finding.e.unchecked": "<path> is on branch <branch> and was never handed off, as far as this run can tell — whether a pull request is open from <branch> could not be checked",
    # §3.3's repair offer, by remote: origin's array, then none's, each presented verbatim.
    "rom.choice.repair": "Switch to <default> and pull --ff-only, then continue (Recommended)",
    "rom.choice.repair.no-remote": "Switch to <default>, then continue (Recommended)",
    "rom.choice.cancel": "Cancel",
    # §3.3's *Row C's repair*: <the move> in ask.wait where the --repair call asks before it moves (specs-repo-git
    # §3.5's moving question, specs_git_handoff.others_open); and its line where a session-branch.py call around its
    # moves cannot run; and, above a stop's frame, the line saying its switch moved HEAD off another branch, which a
    # caller that withholds the frame (§3.7) still prints.
    "rom.repair.move": "row C's repair",
    "rom.repair.session-not-run": "Phase handoff: session-branch.py could not run (<the first line of its stderr>)",
    "rom.repair.moved": "Phase handoff: row C's repair switched HEAD to <default>, and nothing moved it back.",
    # §4.4's frame, which a stop on a stopping row prints (specs_git_handoff._stop): its heading, then one line per
    # part, each filled with the part's text; a Fix: line after the first stands under it, indented to <fix>.
    "rom.stop.heading": "⚠ PHASE HANDOFF — THIS RUN STOPPED BEFORE READING ITS INPUT",
    "rom.stop.found": "Found:    <finding>",
    "rom.stop.not-done": "Not done: <not done>",
    "rom.stop.fix": "Fix:      <fix>",
    "rom.stop.if-ignored": "If ignored: <if ignored>",
    # The Fix: part's last line, the re-run clause (rerun), and its first on a read-only mount where it names a command.
    "rom.stop.rerun": "Then re-run <command>.",
    "rom.stop.read-only": "$SPECS_PATH is mounted read-only here, so run this where the repository it shows can be written:",
    # §4.4's *Under an open run, the Fix: names nothing to run* (R4): the whole Fix: where another run of the session is
    # open on HEAD's branch, one line per run -- <command> that run's, <keys> its key set joined by " and ".
    "rom.midrun": "<command>'s run in this session is still open on <branch>, so nothing is named here to run: finish or end that run first; if you stopped that run, /clear, typing <command> again[ with <keys>], or HEAD leaving the branch ends it.",
    # §4.4's *An ignored copy before a switch, a merge or a pull* (D15, L7): the line that opens the Fix: where a
    # command of WARNS would meet a copy of <path> an ignore rule hides, and its two commands; <rule> the
    # rule check-ignore names; in another worktree's form, '<worktree>' in place of "<SPECS_PATH>".
    "rom.ignored": "An ignore rule (<rule>) hides a copy of <path> here, in the way of the switch, pull or merge named below: git stops at it in a switch or a fast-forward, and writes over it without a word in any other merge. Commit it first, with the two commands beneath.\ngit -C \"<SPECS_PATH>\" add -f -- ':(literal)<path>'\ngit -C \"<SPECS_PATH>\" commit -m 'Keep the copy an ignore rule hides' -- ':(literal)<path>'",
    # Of any other file an ignore rule hides in a move's way, which file being for another branch to decide: no command
    # that puts what it holds into a git object, which the handoff's push would publish. One text for every place.
    "rom.hidden": "<path> stands here, hidden by an ignore rule (<rule>), where git stops at it in a switch or a fast-forward and writes over it without a word in any other merge: commit it nowhere, since it can hold a secret, and move it out of the repository first with the command beneath\nd=$(mktemp -d ~/kept-XXXXXX) && mv -n -- \"<SPECS_PATH>\"/'<path>' \"$d\"/ && printf 'kept in %s\\n' \"$d\"",
    "rom.hidden.move": "d=$(mktemp -d ~/kept-XXXXXX) && mv -n -- \"<SPECS_PATH>\"/'<path>' \"$d\"/ && printf 'kept in %s\\n' \"$d\"",
    # §3.3's *What it returns*, above what the repair's call prints.
    "rom.repair.as-fetched": "Phase handoff: the pull of <default> from origin failed (<why>), so <default> was brought up to origin's as this clone last fetched it; a later commit there is not here.",
    # §4.4's *A repository of its own in the way*: on row C′, and after a call's lines, each command a line prints looked at
    # (specs-git.py's own_named). The words for what it holds are git-read.py's HOLDS.
    "rom.own": "Before any switch, merge or pull here, move <path> out of the repository with the command beneath, which leaves an empty folder in its place: a file or a link comes where it stands, <a submodule | a repository of its own>, and git removes its folder without a word, with <work no commit holds | the repository in it, its commits too | files of yours | what it holds, which could not be read>\nd=$(mktemp -d ~/kept-XXXXXX) && mv -n -- \"<SPECS_PATH>\"/'<path>' \"$d\"/ && mkdir -- \"<SPECS_PATH>\"/'<path>' && printf 'kept in %s\\n' \"$d\"",
    "rom.own.in": "Before any switch, merge or pull here, move <path> out of <folder>, <a submodule | a repository of its own>, with the command beneath: a file comes in its place there, and git can write over it or remove it without a word\nd=$(mktemp -d ~/kept-XXXXXX) && mv -n -- \"<SPECS_PATH>\"/'<path>' \"$d\"/ && printf 'kept in %s\\n' \"$d\"",
    "rom.own.instead": "Before any switch, merge or pull here, move <path> out of the repository with the command beneath, which leaves an empty folder in its place: a file or a link stands where this checkout has a submodule, and git writes over it without a word\nd=$(mktemp -d ~/kept-XXXXXX) && mv -n -- \"<SPECS_PATH>\"/'<path>' \"$d\"/ && mkdir -- \"<SPECS_PATH>\"/'<path>' && printf 'kept in %s\\n' \"$d\"",
    "rom.own.sparse": "Before any switch, merge or pull here, move <path> out of the repository with the command beneath: git does not track it, a file or a folder comes where it stands, and in a sparse checkout, as this one is, git writes over it without a word\nd=$(mktemp -d ~/kept-XXXXXX) && mv -n -- \"<SPECS_PATH>\"/'<path>' \"$d\"/ && printf 'kept in %s\\n' \"$d\"",
    "rom.own.refused": "Before any merge or pull here, move <path> out of the repository with the command beneath: where git refuses that merge, it takes away without a word what stands there, <which git does not track | a changed file that the patterns of this sparse checkout leave out>\nd=$(mktemp -d ~/kept-XXXXXX) && mv -n -- \"<SPECS_PATH>\"/'<path>' \"$d\"/ && printf 'kept in %s\\n' \"$d\"",
    "rom.own.staged": "Before any switch, merge, pull or reset here, put what is staged or changed at <path> into a stash with the command beneath: no commit holds it, and git removes it without a word, or refuses; git stash pop --index brings it back on the branch you are on now\ngit -C \"<SPECS_PATH>\" stash push -- ':(literal)<path>'",
    "rom.own.staged.stash": "git -C \"<SPECS_PATH>\" stash push -- ':(literal)<path>'",
    "rom.own.staged.gone": "Before any switch, merge, pull or reset here, put what is staged at <path> into a stash with the command beneath, which first writes it to the disk, where no copy of it stands: no commit holds it, and git removes it without a word, or refuses; git stash pop --index brings it back on the branch you are on now\ngit -C \"<SPECS_PATH>\" checkout-index -- '<path>' && git -C \"<SPECS_PATH>\" stash push -- ':(literal)<path>'",
    "rom.own.staged.gone.stash": "git -C \"<SPECS_PATH>\" checkout-index -- '<path>' && git -C \"<SPECS_PATH>\" stash push -- ':(literal)<path>'",
    "rom.own.staged.hand": "Before any switch, merge, pull or reset here, commit what is staged or changed at <path>, or move it out of the repository by hand: no commit holds it, git removes it without a word, or refuses, and here it can put it into no stash",
    "rom.own.move": "d=$(mktemp -d ~/kept-XXXXXX) && mv -n -- \"<SPECS_PATH>\"/'<path>' \"$d\"/ && mkdir -- \"<SPECS_PATH>\"/'<path>' && printf 'kept in %s\\n' \"$d\"",
    "rom.ignored.add": "git -C \"<SPECS_PATH>\" add -f -- ':(literal)<path>'",
    "rom.ignored.commit": "git -C \"<SPECS_PATH>\" commit -m 'Keep the copy an ignore rule hides' -- ':(literal)<path>'",
    # §4.4's Not done and If ignored, by row: pieces of the frame, put in its <not done> and <if ignored>.
    "rom.stop.not-done.i": "<command> did not check <path> and did not go on: the phase that reads it did not start, and nothing was switched or committed.",
    "rom.stop.if-ignored.i": "the next run of <command> stops here again, until HEAD is on a branch a command may name.",
    "rom.stop.not-done.g": "<command> did not check <path> against <default> and did not go on: the phase that reads it did not start, and nothing was fetched, pushed or committed.",
    "rom.stop.if-ignored.g": "the next run of <command> stops here again, until <path> can be checked against <default> here.",
    "rom.stop.not-done.bprime": "<command> did not read <path> from <branch> and did not go on: the phase that reads it did not start, and nothing was merged.",
    "rom.stop.if-ignored.bprime": "the next run of <command> stops here again, until <branch> holds what <default> changed in <path>.",
    "rom.stop.not-done.cprime": "<command> did not read <path> and did not go on: the phase that reads it did not start, and no switch or pull was offered, since git would refuse it or carry these files unsettled.",
    "rom.stop.if-ignored.cprime": "the next run of <command> stops here again, until none of these files stands in the way.",
    "rom.stop.not-done.cdoubleprime": "<command> did not read <path> and did not go on: the phase that reads it did not start, and nothing was committed, pushed or discarded.",
    "rom.stop.if-ignored.cdoubleprime": "the next run of <command> stops here again, until <path> here is <default-ref>'s copy.",
    "rom.stop.not-done.c": "<command> did not read <path> and did not go on: the phase that reads it did not start, and nothing was switched or pulled.",
    # Every row's, in place of its own, where row C's repair's switch moved HEAD off another branch and the call then
    # stopped: on row C where its pull failed, or on whatever row its re-test read.
    "rom.stop.not-done.moved": "<command> did not read <path> and did not go on: the phase that reads it did not start, and HEAD was not moved back from <default>, where the repair's switch left it.",
    "rom.stop.if-ignored.c": "the next run of <command> stops here again, offering the repair where it can, until <path> here is <default-ref>'s copy.",
    "rom.stop.not-done.de": "<command> did not read <path> from <branch> and did not go on: the phase that reads it did not start, and nothing was pushed or merged.",
    "rom.stop.if-ignored.d": "the next run of <command> stops here again, until pull request #<n> is merged into <default>.",
    "rom.stop.if-ignored.e": "the next run of <command> stops here again, until <branch> is merged into <default>.",
    # §4.4's commands and the prose lines among them, each a Fix: line of its own (_render: each "$SPECS_PATH" the
    # resolved path, or <writable path>, double-quoted; a <path>, <file> or <worktree> in single quotes in B78's form,
    # a pathspec's with :(literal) inside the quotes, as phase-handoff §3.2 writes it).
    # The switch onto <default> in §3.3's two forms (*A switch onto <default> that a stop names*), and the lift.
    "rom.stop.switch": "git -C \"$SPECS_PATH\" switch --no-overwrite-ignore <default>",
    "rom.stop.switch.make": "git -C \"$SPECS_PATH\" branch --no-track <default> <default-ref> && git -C \"$SPECS_PATH\" branch --set-upstream-to=<default-ref> <default>; git -C \"$SPECS_PATH\" switch --no-guess --no-overwrite-ignore <default>",
    "rom.stop.lift": "python3 \"<script>\" --specs \"$SPECS_PATH\" lift --branch <session branch>",
    # §3.3's *Another worktree that holds <default>* (specs_git_handoff._held): the line before the switch where a
    # worktree other than this checkout holds <default>, and, where each that holds it is prunable -- git cannot find
    # it from here -- the line that names the prune's dry run, then the prune; also row D's, <the branch> its
    # <branch> (§4.4's D). <worktree> single-quoted in B78's form.
    "rom.stop.switch.held": "Another worktree, '<worktree>', has <default> checked out, and git will not switch to <default> here while it does: switch that worktree off <default> before the switch, or run <command> in that worktree instead, with SPECS_PATH set to it.",
    "rom.stop.switch.prunable": "Another worktree, '<worktree>', which git cannot find from here and lists as prunable, has <the branch> checked out, and git will not switch to <the branch> here until it is pruned. See with the first command beneath, run on its own, what a prune would drop, then prune with the second command beneath: it drops every worktree git cannot find from here, so run it only where those folders are really gone.\ngit -C \"<SPECS_PATH>\" worktree prune --dry-run --verbose\ngit -C \"<SPECS_PATH>\" worktree prune",
    "rom.stop.switch.prune-dry": "git -C \"<SPECS_PATH>\" worktree prune --dry-run --verbose",
    "rom.stop.switch.prune": "git -C \"<SPECS_PATH>\" worktree prune",
    # §2.2's words for an untracked copy that holds the default branch's bytes, and their rm (C′).
    "rom.stop.default-copy": "<path> is untracked here and holds <default>'s own copy byte for byte, so removing it with the command beneath loses nothing\ngit -C \"<SPECS_PATH>\" cat-file blob <blob>|cmp -s - \"<SPECS_PATH>\"/'<path>' && rm -- \"<SPECS_PATH>\"/'<path>'",
    "rom.stop.rm-copy": "git -C \"<SPECS_PATH>\" cat-file blob <blob>|cmp -s - \"<SPECS_PATH>\"/'<path>' && rm -- \"<SPECS_PATH>\"/'<path>'",
    # I
    "rom.stop.i.rescue": "git -C \"$SPECS_PATH\" switch -c rescue/<YYYY-MM-DD>",
    # G: a read that failed in a partial clone; then each cause of a <default-ref> that does not exist.
    "rom.stop.g.read.say": "This clone lacks what that read needs, and its reads fetch nothing; this has git fetch every version of every file under <folder>, on every branch, local and origin's, and on HEAD:",
    "rom.stop.g.read": "python3 \"<script dir>/lineage.py\" fetch --specs \"$SPECS_PATH\" --folder '<folder>'",
    # row G's other unread form: a filter driver applies to the path, so the gate compared nothing
    "rom.stop.g.filter.say": "A filter driver applies to <path> (git-lfs, say), and the gate runs none; the command below runs it: where it lists <path>, the copy is changed or untracked, so commit it, restore it or move it out of the way first; where it lists nothing, the copy is unchanged and the re-run reads it:",
    "rom.stop.g.filter": "git -C \"$SPECS_PATH\" status --short --untracked-files=all --ignored -- ':(literal)./<path>'",
    # row G on a symbolic link: no command, since each would act on the link, and never what it points to.
    "rom.stop.g.link": "Put the file or the folder itself at <link>, in the link's place, then commit it and land it on <default><, or bring <default>'s own copy here where it holds one | >.",
    "rom.stop.g.commit": "git -C \"$SPECS_PATH\" commit --allow-empty --only -m 'Start the specs repository'",
    "rom.stop.g.fetch": "git -C \"$SPECS_PATH\" fetch origin",
    "rom.stop.g.fetch-all": "git -C \"$SPECS_PATH\" fetch origin '+refs/heads/*:refs/remotes/origin/*'",
    "rom.stop.g.set-head": "git -C \"$SPECS_PATH\" remote set-head origin --auto",
    "rom.stop.g.set-head.say": "Where the second command above says that it cannot determine origin's HEAD, end it with the default branch's own name in place of --auto; where origin's default branch is one a handoff made, give origin another first; the commands beneath are for two cases alone: where origin does not have that branch yet, put it there first with the first command beneath, its own name in place of main; where this repository has none either, make it before that with the second command beneath, which makes it where this checkout stands.\ngit -C \"<SPECS_PATH>\" push -u origin main\ngit -C \"<SPECS_PATH>\" branch main",
    "rom.stop.g.switch.say": "This repository has no origin to name its default branch, and <branch> was made by a handoff, so <switch it to your default branch, where it can be written. | make main from it, where it can be written, since no other branch here can be the default one; what <branch> holds then counts as approved:>",
    "rom.stop.g.make-main": "git -C \"$SPECS_PATH\" branch main <branch>",
    "rom.stop.g.push": "git -C \"$SPECS_PATH\" push -u origin refs/heads/<default>",
    # B′: *Row B′'s remedy*'s forms, each its text after `<finding> — `, its commands beneath it -- the commands after them -- and
    # the lines §4.4 puts around it.
    "rom.stop.bprime.plain": "merge <default> into <branch> with the first command beneath; where git stops on a conflict in a file the plugin commits beside the documents, keep every line either side holds — a line one side changed in place, such as a ticked follow-up, in its changed form, and a heading both sides wrote, once — and either side of the legacy dev-workflows/resume.md, which only an earlier release still rewrites whole, then commit the merge, before the re-run. You push the merge with the second command beneath, where <branch> is on origin, or the next handoff of <branch> does; this plugin pushes only commits of its own, so the session commits later runs make on <branch> stay unpushed until then.\ngit -C \"$SPECS_PATH\" merge --no-overwrite-ignore <default-ref>\ngit -C \"$SPECS_PATH\" push origin refs/heads/<branch>",
    "rom.stop.bprime.lift": "lift the session files with the first command beneath, since git will not merge over them, then merge <default> into <branch> with the second command beneath; the re-run puts them back. You push the merge with the third command beneath, where <branch> is on origin, or the next handoff of <branch> does; this plugin pushes only commits of its own, and session files go to <session branch>, not to <branch>.\npython3 \"<script>\" --specs \"$SPECS_PATH\" lift --branch <session branch>\ngit -C \"$SPECS_PATH\" merge --no-overwrite-ignore <default-ref>\ngit -C \"$SPECS_PATH\" push origin refs/heads/<branch>",
    "rom.stop.bprime.misrooted": "this run carries specs_git: misrooted, so no merge is named here: set SPECS_PATH as this run's misplaced-SPECS_PATH notice says.",
    "rom.stop.merge": "git -C \"$SPECS_PATH\" merge --no-overwrite-ignore <default-ref>",
    "rom.stop.push-merge": "git -C \"$SPECS_PATH\" push origin refs/heads/<branch>",
    "rom.stop.bprime.deepen": "git -C \"$SPECS_PATH\" fetch --unshallow origin",
    "rom.stop.bprime.keep": "Commit what <branch> holds uncommitted at <path> first, since git will not merge over any other uncommitted copy and overwrites an ignored one without a word — add -f takes it where an ignore rule hides it:",
    "rom.stop.add": "git -C \"$SPECS_PATH\" add -f -- ':(literal)<path>'",
    "rom.stop.bprime.commit": "git -C \"$SPECS_PATH\" commit -m 'Keep the uncommitted work before merging <default>' -- ':(literal)<path>'",
    "rom.stop.bprime.settle": "Where the merge stops on <path> itself, settle it by hand: it is a document both sides changed.",
    # §3.3's *No merge is named where the histories share no commit*: on *No fork point* in a complete clone, in place
    # of the plain, lift and read-only forms (specs_git_handoff._unrelated), the opening, then -- where the run carries
    # session_branch -- the lift's words and a space, then the switch's words: row B′'s, naming rom.stop.bprime.list
    # as <the list> and rom.stop.bprime.read as <the read>, or branch-check's (bc.unrelated.switch), naming bc.read;
    # <the switch> rom.stop.switch or rom.stop.switch.make rendered.
    "rom.stop.bprime.unrelated": "<branch> shares no commit with <default>, so git will not merge them:",
    "rom.stop.bprime.unrelated.lift": "lift the session files with the command beneath, since git will not switch over them, and the re-run puts them back; then\npython3 \"<script>\" --specs \"$SPECS_PATH\" lift --branch <session branch>",
    "rom.stop.bprime.unrelated.switch": "switch to <default> with the first command beneath and re-run there, carrying across by hand what <branch> holds, which the other two commands show without changing anything: the second command beneath each path where it differs from <default>, the third command beneath how <path> differs; the re-run's handoff cuts this run's own branch from <default>, and never reuses <branch>, which shares no commit with it.\n<the switch>\n<the list>\n<the read>",
    "rom.stop.bprime.list": "git -C \"$SPECS_PATH\" diff --name-status <default-ref> refs/heads/<branch>",
    "rom.stop.bprime.read": "git -C \"$SPECS_PATH\" diff <default-ref> refs/heads/<branch> -- ':(literal)./<path>'",
    # C′: the three ways, all printed; <file> every file a command takes.
    "rom.stop.cprime.commit.say": "Either commit them:",
    "rom.stop.cprime.add": "git -C \"$SPECS_PATH\" add -f -- ':(literal)<file>'",
    "rom.stop.cprime.commit": "git -C \"$SPECS_PATH\" commit -m 'Save work before switching to <default>' -- ':(literal)<file>'",
    "rom.stop.cprime.stash.say": "or set them aside:",
    "rom.stop.cprime.stash": "git -C \"$SPECS_PATH\" stash push -a -- ':(literal)<file>'",
    "rom.stop.cprime.discard.say": "or discard them — restore reverts a tracked file, staged or not, and rm removes an untracked one:",
    "rom.stop.cprime.restore": "git -C \"$SPECS_PATH\" restore --staged --worktree -- ':(literal)<file>'",
    "rom.stop.rm": "rm -- \"$SPECS_PATH\"/'<file>'",
    # C″
    "rom.stop.cdoubleprime.commit": "git -C \"$SPECS_PATH\" commit -m 'Commit the change made here on <default>' -- ':(literal)<path>'",
    "rom.stop.cdoubleprime.pull.say": "origin holds commits your <default> lacks, so it refuses the push until they are merged in; settle any conflict and commit the merge before the push:",
    "rom.stop.cdoubleprime.pull": "git -C \"$SPECS_PATH\" pull --no-rebase --no-autostash origin refs/heads/<default>",
    # C″'s second finding (ruling R-AB): the merge alone, before the pull above, and the line after it.
    "rom.stop.cdoubleprime.merge.say": "origin holds a change to <path> your <default> lacks, and your <default> holds commits origin lacks, so no fast-forward brings it in; merge origin's commits in, settling any conflict and committing the merge:",
    "rom.stop.cdoubleprime.own": "That brings <path> level; your own commits stay on your <default>, unpushed, and pushing them, or opening a pull request for them, is yours to choose and no part of this fix.",
    "rom.stop.cdoubleprime.publishes": "The push, or the pull request below, publishes these commits of your <default> too: <commits>",
    "rom.stop.cdoubleprime.push": "git -C \"$SPECS_PATH\" push origin refs/heads/<default>",
    "rom.stop.cdoubleprime.protected.say": "Or, where <default> is protected, put the commit on a branch of its own and open a pull request from it into <default>, in the forge — that needs no pull:",
    "rom.stop.cdoubleprime.branch": "git -C \"$SPECS_PATH\" switch --no-track -c <new-branch>",
    "rom.stop.cdoubleprime.push-new": "git -C \"$SPECS_PATH\" push -u origin refs/heads/<new-branch>",
    # C
    "rom.stop.c.misrooted": "this run carries specs_git: misrooted, so no switch or pull is named here: set SPECS_PATH as this run's misplaced-SPECS_PATH notice says.",
    "rom.stop.c.pull": "git -C \"$SPECS_PATH\" fetch origin \"+refs/heads/<default>:refs/remotes/origin/<default>\" && git -C \"$SPECS_PATH\" merge --ff-only --no-overwrite-ignore refs/remotes/origin/<default>",
    # D and E
    "rom.stop.push-branch": "git -C \"$SPECS_PATH\" push -u origin refs/heads/<branch>",
    "rom.stop.d.switch": "git -C \"$SPECS_PATH\" switch --no-overwrite-ignore <branch>",
    "rom.stop.d.pull": "git -C \"$SPECS_PATH\" pull --no-rebase --no-autostash origin refs/heads/<branch>",
    "rom.stop.d.settle": "Where the pull stops on a conflict, settle it and commit the merge before going on.",
    "rom.stop.d.back": "git -C \"$SPECS_PATH\" switch --no-overwrite-ignore <the branch the run stands on>",
    "rom.stop.d.wt.pull": "git -C '<worktree>' pull --no-rebase --no-autostash origin refs/heads/<branch>",
    "rom.stop.d.wt.push": "git -C '<worktree>' push -u origin refs/heads/<branch>",
    "rom.stop.de.unfinished": "<path> is marked unfinished on that branch, as a run that stopped leaves one: before you merge it, switch to that branch and go on with it by the command that writes it.",
    "rom.stop.d.forge": "Then merge pull request #<n> in the forge.",
    "rom.stop.e.forge": "Then open a pull request from <branch> into <default> and merge it, in the forge.",
    "rom.stop.e.gone.say": "Where <path> is still wanted, push that branch again:",
    "rom.stop.e.gone.push": "git -C \"$SPECS_PATH\" push origin <ref>:refs/heads/<branch>",
    "rom.stop.e.gone.apart": "Your local <branch> and this clone's copy of origin's differ, and a push of either would leave out commits or <path> itself, so none is named here: merge the two on your local <branch> first, with <path> in it. This lists what they differ in:",
    "rom.stop.e.gone.look.say": "Your local <branch> holds commits this clone's copy of origin's lacks, so no command that deletes it is named here; this lists what the two differ in:",
    "rom.stop.e.gone.look": "git -C \"$SPECS_PATH\" log --oneline --left-right refs/remotes/origin/<branch>...refs/heads/<branch>",
    "rom.stop.e.gone.drop.say": "Where the branch was deleted on purpose, delete it here too, in place of those:",
    "rom.stop.e.gone.local": "test \"$(git -C \"$SPECS_PATH\" rev-parse refs/heads/<branch>)\" = <tip> && git -C \"$SPECS_PATH\" branch -D <branch>",
    "rom.stop.e.gone.tracking": "git -C \"$SPECS_PATH\" branch -d -r origin/<branch>",
    "rom.stop.e.unnamed.say": "This finds that branch, by its commit; merge it into <default> in the forge, or by hand:",
    "rom.stop.e.unnamed.gone.say": "Origin had that branch and has it no longer. This finds it here; push it again and merge it into <default> where <path> is still wanted, or delete it where it was deleted on purpose:",
    "rom.stop.e.unnamed": "git -C \"$SPECS_PATH\" branch --all --points-at <commit>",
    "rom.stop.e.unnamed.origin": "git -C \"$SPECS_PATH\" ls-remote --heads origin",
    # On a read-only mount alone, after the forge's step or the protected branch's pull request, before row C's commands
    "rom.stop.once-merged": "Once the pull request is merged, bring the repository this mount shows up to date, since a run on the mount fetches nothing:",
    "rom.stop.e.merge": "git -C \"$SPECS_PATH\" merge --no-overwrite-ignore refs/heads/<branch>",
    # phase-handoff §6's branch-check (specs_git_handoff.branch_check, branch_switch). A stop is bc.stop, <the stop>
    # its finding, " — ", the form's words and, after a space, rom.stop.rerun; a §6.1 form that names a merge is
    # *Row B′'s remedy*'s (rom.stop.bprime.*, its read-only opening rom.stop.read-only), and one that names a switch is
    # bc.nobuild's. <the switch> is rom.stop.switch or rom.stop.switch.make, rendered.
    "bc.stop": "Branch check: stopped — <the stop>",
    "bc.finding": "<n> path(s) under <root> changed on <default> after <branch> was cut: <path list>[ and <m> more]",
    # §6.1's *No fork point*: its finding, and the deepening a form naming a merge opens with, then "; then ".
    "bc.finding.no-base": "this clone holds no commit <branch> and <default> share, so whether <default> changed anything under <root> after <branch> was cut cannot be told",
    "bc.deepen": "deepen this clone first with the command beneath, since git refuses to merge histories that share no commit\n<the deepening>",
    # In a complete clone, the switch's words *Row B′'s remedy*'s forms for histories that share no commit take here,
    # and the read they name (<the read>): what HEAD's branch holds under <root>, <root> single-quoted.
    "bc.unrelated.switch": "switch to <default> with the first command beneath and re-run there, carrying across by hand what <branch> holds under <root>, which the second command beneath shows without changing anything; the re-run's handoff cuts this run's own branch from <default>, and never reuses <branch>, which shares no commit with it.\n<the switch>\n<the read>",
    "bc.read": "git -C \"$SPECS_PATH\" diff <default-ref> refs/heads/<branch> -- ':(literal)./<root>/'",
    # §6.1's mid-run forms, one sentence per open run, oldest first: <command> and <keys> that run's.
    "bc.midrun.merge": "<command>'s run in this session is still open on <branch>, so no merge is named here: finish or end that run first; if you stopped that run, /clear, typing <command> again[ with <keys>], or HEAD leaving the branch ends it.",
    "bc.midrun.switch": "<command>'s run in this session is still open on <branch>, so no switch is named here: finish or end that run first; if you stopped that run, /clear, typing <command> again[ with <keys>], or HEAD leaving the branch ends it.",
    # §6.1's second bullet: its opening, then its plain, lift, misrooted and read-only forms.
    "bc.nobuild": "this run builds nothing on <branch>:",
    "bc.nobuild.switch": "switch to <default> with the command beneath; the re-run's preflight brings <default> up to date, and its handoff cuts this run's own branch from it.\n<the switch>",
    "bc.nobuild.lift": "lift the session files with the first command beneath, since git will not switch over them, then switch to <default> with the second command beneath; the re-run puts them back.\npython3 \"<script>\" --specs \"$SPECS_PATH\" lift --branch <session branch>\n<the switch>",
    "bc.nobuild.misrooted": "this run carries specs_git: misrooted, so no switch is named here: set SPECS_PATH as this run's misplaced-SPECS_PATH notice says.",
    "bc.nobuild.read-only": "$SPECS_PATH is mounted read-only here, so no switch can run in it:",
    "bc.nobuild.read-only.switch": "switch the repository it shows to <default> with the command beneath, where it can be written.\n<the switch>",
    # §6.1's *An ignored copy the merge or the switch would meet* (D15): one per copy, joined by "; ", then "; then "
    # before a form's words -- or, in §6.2's switch's stop (bc.switch.ignored), then "." and the re-run clause.
    # §6.1's *Another worktree that holds <default>*: before a form's words that name the switch onto <default>, after
    # the ignored copies' words, then "; then " -- bc.prunable quoting rom.stop.switch.prune-dry, then
    # rom.stop.switch.prune.
    "bc.held": "another worktree, '<worktree>', has <default> checked out, and git will not switch to <default> here while it does, so switch that worktree off <default> before the switch, or run <command> in that worktree instead, with SPECS_PATH set to it",
    "bc.prunable": "another worktree, '<worktree>', which git cannot find from here and lists as prunable, has <default> checked out, and git will not switch to <default> here until it is pruned, so see with the first command beneath, run on its own, what a prune would drop, then prune with the second command beneath, which drops every worktree git cannot find from here, so run it only where those folders are really gone\ngit -C \"<SPECS_PATH>\" worktree prune --dry-run --verbose\ngit -C \"<SPECS_PATH>\" worktree prune",
    # §6.2's question (kind reuse), presented verbatim, its offline line above it and its Stop option's line.
    "bc.choice.switch": "Switch to <branch> and continue there (Recommended)",
    "bc.choice.stop": "Stop — merge <branch>'s pull request, opening one where it has none, or close it and delete <branch>, first",
    "bc.offline": "Branch check: origin <could not be fetched at this run's start | did not answer, or not in full, when this run asked which branches it has>, so <branch> may already be merged there — check its pull request before you switch to it.",
    # §6.2's lines where origin did not say what it holds: no question to print above, and a branch that did not come in.
    "bc.unasked": "Branch check: origin <could not be fetched at this run's start | did not answer, or not in full, when this run asked which branches it has>, so whether another clone has pushed <branch> cannot be seen: this run goes on by what this clone holds.",
    "bc.gone": "Branch check: origin had <branch> and has it no longer: its pull request was closed, or merged in a way this clone cannot see, so check it before you switch to it.",
    "bc.shallow": "Branch check: this run's handoff would switch onto <branch>, but this clone is shallow and holds no commit <branch> and <default> share, so whether <branch> is still open, and what it changed, cannot be told, and you are not asked about it. To be asked where it is, deepen this clone with the command beneath, then re-run.\n<the deepening>",
    "bc.unfetched": "Branch check: origin has a branch <branch>, which could not be fetched here, so this run goes on without the work open on it, and a push of this run's own <branch> can be refused.",
    # §6.3's *A --started that names no record* (GATE-STARTED-NONE): opening the call's print -- or §6.2's question's,
    # in the offline line's place -- where its --started names no record of <command> in this session; never where
    # §6's gate fails, nor on the --switch call.
    # §6.2's *Switch*: after bc.switched, where the disk refuses the record of the switch (gate_switched), so no
    # later require-on-main of the run can read <branch> as its own (§3.3 row B).
    "bc.record.refused": "Branch check: the switch to <branch> could not be recorded in the run's record (<the reason>), so no later require-on-main of this run reads <branch> as its own: this run runs each of them by hand, where row B knows <branch> from the line above.",
    "bc.started-none": "Branch check: --started <stamp> names no record of <command> in this session, so this check read none of what that record holds: the run key set, so no branch of this run's name with a numeric suffix such as -2 reads as its own, and the branch its handoff would reuse is resolved by that name alone; the run's specs_git: blocked or misrooted flag, its Environment: line and its offline mark; and its session-branch mode, read from the checkout instead.",
    "bc.reuse.stop": "Branch check: stopped — <branch> holds open work under <root>, which this run's handoff would switch onto: merge its pull request, opening one from <branch> into <default> where it has none, or close it and delete <branch> from this clone and from origin, then re-run.",
    # §6.2's *Switch*, the --switch call: <the move> in ask.wait; its lines, and its stops' words after bc.stop's lead.
    "bc.switch.move": "the switch to <branch>",
    "bc.already": "Branch check: <branch> is checked out already, so nothing was switched",
    "bc.switch.ignored": "the switch to <branch> would write over a copy an ignore rule hides here, so nothing was switched:",
    "bc.refused": "git would not switch to <branch> (<git's first line>), and nothing was moved or removed<: clear what git names out of the way yourself, committing nothing an ignore rule hides, then re-run | ; re-run once the cause is fixed>.",
    "bc.own.move": "the fast-forward of <branch> to origin's",
    "bc.switch.skipped": "<the switch to <branch> | the fast-forward of <branch> to origin's> was skipped (<the lift's line>), and nothing was moved or removed; re-run once the cause is fixed.",
    "bc.session-not-run": "Branch check: session-branch.py could not run (<the first line of its stderr>)",
    "bc.switched": "Branch check: switched to <branch>, which holds open work under <root>",
    "bc.brought": "Branch check: your <branch> here was behind origin's, so it was brought up to this clone's copy of origin's (<sha7>)",
    "bc.own.way": "it would write over <path list>",
    "bc.apart.midrun": "<branch> is checked out here, and <it and origin's <branch> each hold commits the other lacks | its fast-forward to origin's would write over <path list>>, so a push of this run's work would be refused.",
    "bc.apart": "<switched to <branch> | <branch> is checked out here>, but origin's <branch> holds commits the one here lacks, and no fast-forward brought them in (<the reason>), so a push of this run's work would be refused.[ First lift the session files with the first command beneath, since git will not merge over them; the re-run puts them back.][ Before that merge: <the copies>.] Merge origin's in with the second command beneath, settling any conflict and committing the merge.\n<the lift>\n<the merge>",
    "bc.apart.each": "each holds commits the other lacks",
    "bc.apart.capped": "the merge did not finish within 60 s",
    "bc.apart.dirty": "commit or remove what stands uncommitted at <path list>",
    "bc.apart.cause": "put right what stopped git here",
    "bc.parted": "Branch check: <your <branch> here and this clone's copy of origin's each hold commits the other lacks | your <branch> here is behind this clone's copy of origin's, and no fast-forward brought it up (<the reason>)>, and origin did not answer, so this run goes on from yours: merge origin's in before its handoff, whose push is refused otherwise",
    "bc.apart.unread": "look with the command beneath, run on its own, for a file an ignore rule hides, which the merge would write over without a word: whether one stands in its way could not be read here\ngit -C \"$SPECS_PATH\" status --short --ignored",
    "bc.unread": "<switched to <branch> | brought <branch> up to origin's>, but git could not read what <default> changed under <root> after <branch> was cut (<git's first line>), so whether <branch> is behind <default> there is not known.",
    # §4.3's consent step (handoff prepare, specs_git_handoff.handoff_prepare): the flag line, above the array in place
    # of the no-remote line, its two alternations picked together (blocked's, or misrooted's).
    "hand.no-default": "No default branch is known in the specs repository, so the first option will be refused: nothing is committed, pushed or opened, and the deliverable stays written and uncommitted — unless, before you pick it, you have recorded one: run the first command beneath on its own; where origin names none, end that command with the branch's own name in place of --auto; the others are for two cases alone: where origin does not have that branch yet, put it there first with the second command beneath, its own name in place of main; where this repository has none either, make it before that with the third command beneath, which makes it where this checkout stands; a branch a handoff made, and one whose name holds a character outside letters, digits and . _ / @ + -, is never taken for it, so where origin names such a one, give it another default branch.\ngit -C '<SPECS_PATH>' fetch origin '+refs/heads/*:refs/remotes/origin/*' && git -C '<SPECS_PATH>' remote set-head origin --auto\ngit -C '<SPECS_PATH>' push -u origin main\ngit -C '<SPECS_PATH>' branch main",
    "hand.no-default.local": "No default branch is known in the specs repository, so the first option will be refused: nothing is committed, pushed or opened, and the deliverable stays written and uncommitted — unless, before you pick it, you have <switched that repository, which has no origin to ask, to your default branch | made main from <branch> in that repository, which has no origin to ask and no other branch that can be it, with the command beneath: what <branch> holds then counts as approved>.\ngit -C '<SPECS_PATH>' branch main <branch>",
    "hand.flags": "This run carries specs_git: <blocked | misrooted> (<a detached HEAD, or a branch name it will not write into a command, in the specs repository | a misplaced SPECS_PATH>), so the first option will be refused: nothing is committed, pushed or opened, and the deliverable stays written and uncommitted whichever option you pick.",
    # §4.3's no-remote line: the notices that apply, in this order, each after the one before and a space (_hp_line).
    "hand.no-remote.none": "This specs repo has no `origin` remote: the first option will branch and commit locally, and the push and pull request cannot run.",
    "hand.no-remote.unreachable": "This specs repo's origin could not be fetched at this run's start, and did not answer now: the first option will branch and commit locally and print the push for you to run once origin can be reached, but it will not push or open a pull request — and a branch it reuses may already be merged on origin, since it tests that against origin/<default> as last fetched.",
    "hand.no-remote.fetch-failed": "This specs repo's origin answers, but could not be fetched at this run's start or now: the first option will push as ever, and a branch it reuses may already be merged on origin, since it tests that against origin/<default> as last fetched.",
    "hand.no-remote.no-default": "This specs repo's origin holds no <default> for a pull request to go into: before you pick the first option, run the command beneath, since that option pushes its own branch, which can otherwise become origin's default, as GitHub makes the first branch pushed to an empty repository; where <default> is not on origin by then, the pull request is opened by hand once it is.\ngit -C \"<SPECS_PATH>\" push -u origin refs/heads/<default>",
    "hand.no-remote.no-slug": "This specs repo's origin names no repository gh can address: the first option will branch, commit and push, then print how to open the pull request by hand.",
    "hand.no-remote.not-github": "This specs repo's origin is not on github.com: the first option will branch, commit and push, and opens the pull request only where gh is logged in to origin's host, as on GitHub Enterprise; otherwise it prints how to open it by hand.",
    # ... and the notice, the last of them, on commits of the user's own that the branch this run cuts can carry (_hp_own).
    "hand.own": "<Your <branch> holds commits that <default-ref> lacks: <commits> | Whether your <branch> holds commits that <default-ref> lacks could not be read (<why>)>. The first option <cuts this run's branch from <branch>, so a push and a pull request of it carry such commits too: <it changed <path>, which this run builds on | the test of what it changed could not run (<why not>)> | cuts this run's branch from <default-ref>, which leaves such commits out[, and with them <n> commit(s) of this plugin's session files that stand on <branch>], unless one of them changed a file this run builds on, or git refuses that cut: it then cuts from <branch>, and a push and a pull request of that branch carry them too>.",
    # ... and in its place where the first option goes on from a branch of the run's own that is there already (_hp_held).
    "hand.held.notice": "<This run's open branch <branch> holds commits that origin lacks: <commits> | Whether this run's open branch <branch> holds commits that origin lacks could not be read (<why>)>. The first option goes on from it, so a push and a pull request of it carry such commits too.",
    # §4.1's Not offered row [M5]: <reason> the words the producer's text names.
    "hand.not-offered": "Phase handoff: not offered — <reason>",
    # §4.3's *Where the user has already said how the handoff ends*, in the choice's place; its last alternation in SAID's order.
    "hand.said": "Not asked: how this run's files are handed off[ (<label>)] — \"<words>\": <Branch + commit + push + open PR to main | branch and commit, with no push and no pull request | Just write the files, and you handle git | Cancel>",
    # §2.2's *The move asks first*: <the move> in ask.wait.
    "hand.switch.move": "the handoff's switch to <branch>",
    # §4.3's four arrays (consent_choices): the first and the third option shared, the second by class.
    "hand.choice.go": "Branch + commit + push + open PR to main (Recommended)",
    "hand.choice.gated-stopping": "Just write the files — I'll handle git (the next phase will stop until this is on main)",
    "hand.choice.gated-fallback": "Just write the files — I'll handle git (the next phase does not stop on this, but until this is on main it might not read your copy)",
    "hand.choice.advisory": "Just write the files — I'll handle git (no command stops on this; what reads it reads your working copy)",
    "hand.choice.unread": "Just write the files — I'll handle git (nothing downstream reads this, so no command stops on it)",
    "hand.choice.cancel": "Cancel",
    # handoff act (specs_git_handoff.handoff_act): §2.1's Gate failed lines, by the condition that failed -- the flags
    # first, blocked then misrooted, each after the notice that set it, then the path, repository and permission tests
    # -- <SPECS_PATH> the path as set, shown; and the Gate failed line of a cut git refuses at HEAD (§2.2).
    "hand.gate.unset": "Phase handoff: NOT handed off — SPECS_PATH is unset",
    "hand.gate.not-a-repo": "Phase handoff: NOT handed off — <SPECS_PATH> is not a git repository",
    "hand.gate.read-only": "Phase handoff: NOT handed off — <SPECS_PATH>'s git directory is not writable",
    "hand.gate.no-default": "Phase handoff: NOT handed off — no default branch is known in the specs repository, so there is none to cut a branch from or to open a pull request into",
    "hand.gate.blocked": "Phase handoff: NOT handed off — specs_git: blocked (<that notice's first line>)",
    "hand.gate.misrooted": "Phase handoff: NOT handed off — specs_git: misrooted (<that notice's first line>)",
    "hand.cut.refused": "Phase handoff: NOT handed off — git would not create <branch> (<git's first line>)",
    # §4.1's Switch refused row: git's refusal of rule 3's switch, or of a reused suffixed branch's, or a lift that
    # skips the move (its lift found line in place of git's); <paths> each shown and joined by ", ", hand.more after
    # the eighth, the slot's second alternative empty; each Untracked default copy clause before its closing period.
    "hand.switch.refused": "Phase handoff: refused — git would not switch to <branch> (<git's first line>)<, naming <paths>, which this run changed and <branch> changed too | >. Nothing was committed, pushed or opened, and nothing was moved or removed: the deliverable stays written and uncommitted on <current>. <Merge <branch>'s pull request, opening one from <branch> into <default> where it has none, or close it and delete <branch> from this clone and from origin, then re-run this command | Another worktree, '<worktree>', has <branch> checked out, and git will not switch to <branch> here while it does: switch that worktree off <branch>, then re-run this command, or run this command in that worktree instead, with SPECS_PATH set to it | Another worktree, '<worktree>', which git cannot find from here and lists as prunable, has <branch> checked out, and git will not switch to <branch> here until it is pruned: see with the first command beneath, run on its own, what a prune would drop, then prune with the second command beneath, which drops every worktree git cannot find from here, so run it only where those folders are really gone, then re-run this command | Put right what stopped it, then re-run this command>.\ngit -C \"<SPECS_PATH>\" worktree prune --dry-run --verbose\ngit -C \"<SPECS_PATH>\" worktree prune",
    "hand.more": "…and <n> more",
    # §4.1's *Every committed path is named*: a path the commit carries that this run did not stage.
    # Above the committed paths where the line they stand beneath names a command.
    "hand.in-commit": "In that commit:",
    "hand.hook-path": "<path> — added by a commit hook of this repository",
    # §4.1's Stacked on another branch clause, which the outcome line appends (handoff act's clauses).
    "hand.stacked": "; cut from <HEAD's branch>, whose unmerged commits this pull request carries[: <commits>] — <it changed <path>, which this run builds on | git refused the switch to <default-ref>: <git's first line> | the test of what it changed could not run (<why>)>",
    # handoff act past the move (§2.3-§2.5): §4.1's rows it prints -- Gate failed, its reason one of §2.3's two; Nothing
    # to commit, its two alternations picked by what became of the branch the run cut and where §2.3's two tests place
    # the deliverable; Commit failed; Push failed and Push refused for access (§2.5's script form); No remote and
    # Origin unreachable -- the committed paths beneath each that committed, two spaces in; and the clauses §4.1
    # appends, each opening "; ", before the period the line's sentences end in, in *Where the appended clauses go*'s order.
    "hand.gate.failed": "Phase handoff: NOT handed off — <reason>",
    # The Gate failed reason of a failure handoff act meets past its consent check and before its move (§2.2, R-AC).
    "hand.act.stopped": "handoff act stopped before its move (<the first line of its error>) — nothing was moved, committed or pushed",
    "hand.stage.not-run": "the staging could not run (<the first line of its stderr>)",
    "hand.stage.refused": "git would not stage the deliverable on <branch> (<git's first line>)",
    "hand.nothing": "Phase handoff: no deliverable changes to commit on <branch><, which this run cut and has removed | , which this run cut and left in place, holding no commit of its own, since git would not delete it (<git's first line>) — a later run standing on <default> deletes it | , which this run cut and stays on, since git refused the switch back (<git's first line>) | >. Nothing was pushed, and no pull request was opened; the deliverable <is already on <default> | sits on <current>, unmerged | changed on <default> after <current> was cut, and <current> has not changed it | changed on <default-ref>, which your local <default> is behind | could not be placed, since the test that places it failed (<the first line of its stderr>)>.",
    "hand.commit.failed": "Phase handoff: NOT handed off — the commit failed (<the first line of git's error or the hook's output>). The deliverable is staged on <branch>, not committed. Nothing was pushed, and no pull request was opened.",
    # §2.4's *The scan before the commit*: its question's two options (kind secret; its text is secret-scan.py's own), the
    # commands of *Stopped at the scan*'s row, <the switch> hand.secret.switch, .origin or .cut, hand.secret.unread behind the finds where both stand, and the lines on a commit that
    # was made: <finds> one hand.scan.place, or one hand.scan.file, for each, joined by "; ", or hand.scan.count alone.
    "hand.secret.stop": "Stop — leave it uncommitted so I can remove it (Recommended)",
    "hand.secret.commit": "Not a secret — commit it",
    "hand.secret.stopped": "Phase handoff: NOT handed off — stopped before the commit<: <finds> | , and what looked like a secret is there no more | , since what looked like a secret could not be looked for again (<why>)>. Nothing was pushed, and no pull request was opened; the deliverable is <written and uncommitted on <current> | staged on <branch>, not committed | staged on <branch>, not committed, save each file that had a find, in it or in its name, which is written and staged no longer>. To go on, <take it out of the file, or leave it there if it is no secret | give <files> another name, since the name itself holds what looks like a secret, or keep it if it is none, and take any other find out of its file, or leave it there if it is no secret>; then[ lift the session files with the first command beneath, since git will not switch over them, and the next run puts them back;][ go to this run's branch with the second command beneath;] commit with the third command beneath< | , once you have written that name, from the top of the repository, for NAME in it, since no line and no command here shows it>[; push with the fourth command beneath, and open its pull request into <default>].\n<the lift>\n<the switch>\ngit -C \"<SPECS_PATH>\" update-index --add --remove --replace -- <path list> && git -C \"<SPECS_PATH>\" commit -m '<title>' -- <path list>\n<the push>",
    "hand.secret.unread": "what looked like a secret could not be looked for again (<why>)",
    "hand.secret.switch": "git -C \"<SPECS_PATH>\" switch --no-overwrite-ignore <branch>",
    "hand.secret.switch.origin": "git -C \"<SPECS_PATH>\" switch --no-track --no-overwrite-ignore -c <branch> refs/remotes/origin/<branch>",
    "hand.secret.switch.cut": "git -C \"<SPECS_PATH>\" switch --no-track --no-overwrite-ignore -c <branch>[ <default-ref>]",
    "hand.secret.push": "git -C \"<SPECS_PATH>\" push -u origin refs/heads/<branch>",
    "hand.scan.answered": "Committed after your answer, though it looks like a secret: <finds>.",
    "hand.scan.place": "<path>[, line <n>]",
    "hand.scan.unread": "Not looked through for secrets: <finds>.",
    "hand.scan.file": "<path> (<why>)",
    "hand.scan.count": "<n> files (<why>)",
    "hand.scan.not-run": "The scan for secrets did not run: <why>.",
    "hand.push.failed": "Phase handoff: committed <sha7> on <branch> — push FAILED (<reason>). The phase is NOT handed off; <sha7> stays on local <branch>. <Origin's <branch> holds commits yours lacks: look first, with the first command beneath, run on its own, for a file an ignore rule hides here, which a merge writes over without a word; merge origin's in with the second command beneath, settling any conflict and committing the merge; then push with the third command beneath | Once the cause is fixed, push with the third command beneath>, and open its pull request into <default>; a later handoff of <branch> re-publishes it too (§2.3).\ngit -C \"<SPECS_PATH>\" status --short --ignored\ngit -C \"<SPECS_PATH>\" pull --no-rebase --no-autostash origin refs/heads/<branch>\ngit -C \"<SPECS_PATH>\" push -u origin refs/heads/<branch>",
    "hand.push.refused": "Phase handoff: committed <sha7> on <branch> — push REFUSED: this identity may not push to origin (<git's first error line>). The phase is NOT handed off; <sha7> stays on local <branch>. Once you have push access, run the command beneath, then open its pull request into <default>.\ngit -C \"<SPECS_PATH>\" push -u origin refs/heads/<branch>",
    "hand.remote.none": "Phase handoff: committed <sha7> on <branch> — this specs repo has no origin remote, so nothing was pushed and no PR was opened. The phase is NOT handed off.",
    "hand.remote.kept": "Phase handoff: committed <sha7> on <branch> and no more, as you said: nothing was pushed and no PR was opened. The phase is not handed off until that is done; <sha7> stays on local <branch>. When you want it, run the command beneath, then open its pull request into <default>.\ngit -C \"<SPECS_PATH>\" push -u origin refs/heads/<branch>",
    "hand.remote.unreachable": "Phase handoff: committed <sha7> on <branch> — origin could not be fetched at this run's start, and did not answer before this offer, so nothing was pushed and no PR was opened. The phase is NOT handed off; <sha7> stays on local <branch>. Once origin can be reached, run the command beneath, then open its pull request into <default>.\ngit -C \"<SPECS_PATH>\" push -u origin refs/heads/<branch>",
    "hand.substituted": "; branch name <intended> was taken, used <actual>",
    "hand.substituted.open": "; used <actual>, this document's open branch, not <intended>",
    "hand.held": "; <this branch held commits that origin lacked, which its push carries too: <commits> | whether this branch held commits that origin lacked could not be read (<why>), and its push carries any it did>",
    "hand.unfetched": "; <branch> was reused on a merge test against origin/<default> as last fetched, and may already be merged on origin — check its pull request< before you push it | >",
    "hand.ignored": "; an ignore rule (<rule>) hides <path> here, so <this run staged it with git add -f | git would not stage it with git add -f (<git's first line>), and this run put nothing on <branch> for it>",
    "hand.unaccounted": "; <path> was declared but staged by nothing — this run put nothing on <branch> for it",
    "hand.unreadable": "; a status record could not be read as a path (<record>) — nothing was staged for it",
    # handoff pr (specs_git_handoff.handoff_pr, §2.6's *Where the script runs §2.6*): §4.1's three pull-request rows,
    # the clauses act recorded before the period its sentences end in and §2.6's after them; §2.6's three appends; the
    # <reason>s the call gives; the <downstream-clause>, by the class the consent step recorded (§4.1); and §4.2's
    # text, its lines in order, each printed after the PR not opened line and the paths beneath it.
    "hand.pr.opened": "Phase handoff: <branch> pushed — PR #<n> open (<url>). <downstream-clause>",
    "hand.pr.existed": "Phase handoff: <branch> pushed to existing PR #<n> (<url>). <downstream-clause>",
    "hand.pr.not-opened": "Phase handoff: <branch> pushed — PR NOT opened (<reason>). Open it manually. <downstream-clause>",
    "hand.pr.not-opened.no-default": "Phase handoff: <branch> pushed — PR NOT opened (<reason>); origin held no <default> when this run probed it. Where it still holds none, run the command beneath; where origin made <branch> its default, as GitHub does with the first branch pushed to an empty repository, make <default> its default. Then open the pull request from <branch> into <default>. <downstream-clause>\ngit -C \"<SPECS_PATH>\" push -u origin refs/heads/<default>",
    "hand.pr.closed": "; its pull request #<n> is <merged | closed — no re-run opens another for this commit: reopen it, or open one from <branch> into <default>>",
    "hand.pr.other-head": "; pull request #<n>, opened for another commit of <branch>, is <closed | merged>",
    "hand.pr.unchecked": "; whether <branch> has a pull request could not be checked (<reason>) — where it has none, open one from <branch> into <default>",
    "hand.pr.no-target": "no gh target for origin",
    "hand.pr.capped": "gh did not finish within 30 s",
    "hand.push.capped": "the push did not finish within 300 s",
    "hand.pr.unread": "gh's answer could not be read",
    "hand.pr.full": "gh gave as many pull requests as were asked for, so one of this repository's own can stand behind them",
    "hand.pr.no-url": "gh pr create printed no pull request URL",
    "hand.pr.unconfirmed": "gh pr create named #<n> under another name than origin's, and it could not be confirmed as this branch's, so look for one from this branch before you open another",
    # §2.6.2, a GitLab origin's <reason>s: a merge request git shows but not the state of, and none.
    "hand.mr.note": "Merge request: <note>.",
    "hand.mr.texts": "Merge request: its title or text was changed after the push that opened it, and GitLab takes them with that push alone, so it has the earlier ones. To have the new ones there, change them on its page: the title is <title>, and the text is in <body-path>.",
    "hand.mr.held": "merge request !<n> was opened for this commit, <url>, and git cannot tell whether it is still open",
    "hand.mr.ended": "merge request !<n> is <merged | closed>, <url>",
    "hand.mr.none": "<reason>; <url> opens one, its title filled in",
    "hand.mr.not-asked": "GitLab opens a merge request with a push, and this run pushed nothing that asked for one",
    "hand.pr.misrooted": "specs_git: misrooted (<that notice's first line>)",
    # §2.6's *Record the branch*: a line of its own after the outcome line and what stands under it, and the one before
    # it where the record could not be written.
    "hand.pr.after-merge": "After you merge, run /workflows-core:after-merge.",
    "hand.pr.not-recorded": "⚠ the pull request was not recorded for /workflows-core:after-merge (<reason>)",
    "hand.downstream.gated": "The next phase runs once it is merged.",
    "hand.downstream.gated.not-opened": "The next phase will stop until it is merged.",
    "hand.downstream.advisory": "No command waits on this.",
    "hand.downstream.unread": "Nothing downstream reads it, so no command waits on this.",
    "hand.look.unwritten": "its text holds what looks like a password or a token, and no file without it could be written (<reason>)",
    "hand.look.kept": "The file at <body-path> still holds what looks like a password or a token, since no file without it could be written (<reason>): take it out before you use it.",
    "hand.look.not-run": "Not looked through for passwords (the look did not run): <the commit message | the pull request's title | the pull request's text | the pull request's draft>. Read it before you share it.",
    "hand.nogh.lead": "The branch is pushed but no pull request was opened (<reason>).",
    "hand.nogh.no-default": "Origin held no <default> when this run probed it: where it still holds none, run the command beneath first.\ngit -C \"<SPECS_PATH>\" push -u origin refs/heads/<default>",
    "hand.nogh.open": "Open one from <branch> into <default> in the web UI, using this title:",
    "hand.nogh.title": "  <title>",
    "hand.nogh.body": "The body is at <body-path>.",
    # handoff answer on option 2 or 3 (specs_git_handoff.handoff_answer, §4.3's *Where the script records the answer*):
    # §4.1's Declined by the user row, <artifacts> the declared paths (artifacts), <next-phase-clause> the value §4.1's
    # bullets pair with the class the prepare call recorded -- which end prints too, before its Specs repo: line, for
    # an answer 2 or 3 recorded with --later that no call recorded again, <artifacts> the paths that call recorded; and
    # the row end prints there for an answer 1 no handoff act acted on [M4], <artifacts> the paths that answer recorded
    # (specs-git.py _owed_lines, both). Each takes labelled()'s prefix where the handoff carries a label.
    "hand.declined": "Phase handoff: skipped at your request — this run's deliverable (<artifacts>) is written but not on <default>. <next-phase-clause>",
    "hand.next.gated-stopping": "The next phase will stop until it is.",
    "hand.next.gated-fallback": "The next phase does not stop on that: it falls back to what it does when the deliverable is missing, and that might not read your copy.",
    "hand.next.advisory": "Nothing stops on this; whatever reads it next reads your working copy, so it still sees this run's result.",
    "hand.next.unread": "Nothing downstream reads it, so no command stops on this.",
    "hand.not-acted": "Phase handoff: NOT handed off — the run stopped before its handoff ran; it left <artifacts> written and uncommitted.",
    # §2.2's *Where the script runs the handoff*: where the disk refuses the record of the branch the handoff stands on
    # (handoff_branches), before the row's line -- the call's whole print where §2.6 would have run; and the reason its
    # next then gives in place of the handoff pr call it names no more, the <reason> of the line the run prints for it.
    "hand.pr.unrecorded": "this handoff's branch could not be recorded in the run's record, so handoff pr could not run",
    "hand.record.refused": "Phase handoff: this handoff's branch <branch> could not be recorded in the run's record (<the reason>), so no later require-on-main of this run reads <branch> as its own: this run runs each of them by hand, where row B knows <branch> from this handoff's line.",
    # §2.2's *Where the disk refuses that record of its outcome*: the reason next gives in place of the handoff pr call it
    # names no more where the disk refuses the outcome act records beside the branch, which handoff pr reads.
    "hand.pr.outcome-unrecorded": "this handoff's outcome could not be recorded in the run's record, so handoff pr could not run",
    # workflows-core:addressing §3's *A not-found stop looks on the refs first* (specs_git_handoff.locate), pinned to
    # addressing.md, not to phase-handoff.md (ph_pins): one line by where the folder was found. <folder> the folder's
    # path relative to SPECS_PATH, <the switch> rom.stop.switch or rom.stop.switch.make rendered, <ref list> the refs
    # that could not be read.
    # addressing §3's *What it reads*: opening the print where --started names no record of <command> in this session.
    "loc.started-none": "locate: --started <stamp> names no record of <command> in this session, so this look on the refs read none of what that record holds: the run's specs_git: misrooted flag and its Environment: line; and its session-branch mode, read from the checkout instead.",
    "loc.head": "Not found here: <folder> is in this checkout's last commit, but its working tree no longer holds it as that commit does: it was removed or changed here, and that is not committed. Bring it back from that commit, then re-run; do not author <folder> again.",
    "loc.link": "Not read here: <link> is a symbolic link <in this checkout | on <ref>>, and git keeps a link and never what it points to, so no branch is named here to merge or to pull for <folder>. Put the file or the folder itself in the link's place, then re-run.",
    "loc.default": "Not found here: <folder> is on <default> at origin, which this checkout has not pulled. Bring <default> up to date, on <default>, with the command beneath, then re-run.\ngit -C \"<SPECS_PATH>\" fetch origin \"+refs/heads/<default>:refs/remotes/origin/<default>\" && git -C \"<SPECS_PATH>\" merge --ff-only --no-overwrite-ignore refs/remotes/origin/<default>",
    "loc.default.switch": "Not found here: <folder> is on <default> at origin, which this checkout has not pulled, and this checkout is not on <default>. Switch to <default> with the first command beneath, bring it up to date with the second command beneath, then re-run.\n<the switch>\ngit -C \"<SPECS_PATH>\" fetch origin \"+refs/heads/<default>:refs/remotes/origin/<default>\" && git -C \"<SPECS_PATH>\" merge --ff-only --no-overwrite-ignore refs/remotes/origin/<default>",
    "loc.default.merge": "Not found here: <folder> is on <default> at origin, which this checkout has not pulled, and your <default> holds commits origin's lacks, so no fast-forward brings it in. On <default>[, which the first command beneath switches to], merge origin's in with the second command beneath, settling any conflict and committing the merge, then re-run.\n<the switch>\ngit -C \"<SPECS_PATH>\" pull --no-rebase --no-autostash origin refs/heads/<default>",
    "loc.default.here": "Not found here: <folder> is on your <default> here, which this checkout is not on. Switch to it with the command beneath, then re-run.\n<the switch>",
    # Where the local <default> is ahead of <default-ref> and lacks the folder: commits of its own took it out.
    "loc.default.removed": "Not found here: <folder> is on <default> at origin, but commits on your <default> here that origin's lacks removed it. Bring it back on your <default> — from <default-ref>, or by dropping those commits — and re-run from there; do not author <folder> again.",
    # The first sentence of loc.default and of loc.default.here, which stands alone before the mid-run line
    # (rom.midrun, one per open run) or loc.misrooted, in place of the line's second; and loc.default.removed's, which
    # stands alone before the mid-run line.
    "loc.default.found": "Not found here: <folder> is on <default> at origin, which this checkout has not pulled.",
    "loc.default.here.found": "Not found here: <folder> is on your <default> here, which this checkout is not on.",
    "loc.default.removed.found": "Not found here: <folder> is on <default> at origin, but commits on your <default> here that origin's lacks removed it.",
    # The first sentence of loc.none.unasked and of loc.unread, which stands alone before loc.misrooted.
    "loc.none.unasked.found": "Not found on <default> or on any branch this clone holds: <what>.",
    "loc.unread.found": "Not found here, and not on any ref this clone could read: it could not read <ref list> (<git's first line>), and its reads fetch nothing, so whether <what> is there cannot be told.",
    # Where a read after the fetch that guards or chooses a loc.default form fails: the ignored-copy read's line, above
    # the form, and the line after loc.default.found where the read of how the local <default> stands fails.
    "loc.ignored.unread": "Whether an ignore rule hides a copy in the way of the switch, pull or merge named below could not be read here (<git's first line>); git stops at such a copy in a switch or a fast-forward, and writes over it without a word in any other merge, so look first with the command beneath, run on its own.\ngit -C \"<SPECS_PATH>\" status --short --ignored",
    "loc.move.unread": "Which move brings it in could not be read here (<git's first line>), so none is named: bring <default> into this checkout as origin holds it, then re-run.",
    # The line above a loc.default form in session-branch mode; <the lift> rom.stop.lift rendered.
    "loc.lift": "First lift the session files with the command beneath, since git will not switch or pull over them; the re-run puts them back.\n<the lift>",
    "loc.misrooted": "This run carries specs_git: misrooted, so nothing is named here to run: do what its misrooted notice says, then re-run.",
    # In its place where the run creates what was not found, and so goes on.
    "loc.misrooted.create": "This run carries specs_git: misrooted, so origin was not asked, and a branch pushed from another clone cannot be seen.",
    # Its first bracket holds no placeholder: the renderer keeps it where origin was not asked, or did not answer, so that
    # nothing here says what the branch holds now, and drops it where origin was (R-AH, narrowed), before fill().
    "loc.branch": "Not found here: <folder> is on <branch>[ (as far as this clone knows)][, with pull request #<n> open], which is not merged into <default>[ — this clone is shallow, so whether <default> has removed it since that branch was cut cannot be told]. Merge it, then re-run; do not author <folder> again.",
    # After either line of a branch, where a second branch that ranks with it holds the file too (_loc_rank).
    "loc.branch.also": "<branch> holds <folder> too: which of the two to merge first is yours to say.",
    "loc.branch.mount": "Not found here: <folder> is on <branch>[ (as far as this clone knows)][, with pull request #<n> open], which is not merged into <default>[ — this clone is shallow, so whether <default> has removed it since that branch was cut cannot be told]. Merge it, then bring <default> up to date in the repository this mount shows, since a run on the mount fetches nothing: switch to it there with the first command beneath, and bring it up to date with the second command beneath. Then re-run; do not author <folder> again.\n<the switch>\ngit -C \"<SPECS_PATH>\" fetch origin \"+refs/heads/<default>:refs/remotes/origin/<default>\" && git -C \"<SPECS_PATH>\" merge --ff-only --no-overwrite-ignore refs/remotes/origin/<default>",
    # Where origin was asked and no longer has the branch: <the push> and <the delete> rom.stop.e.gone.push and the
    # rom.stop.e.gone.local and .tracking rendered; .unnamed for a name outside the safe class.
    "loc.branch.gone": "Not found here: <folder> is on <branch>, which origin had and has no longer, and which is not merged into <default>[ — this clone is shallow, so whether <default> has removed it since that branch was cut cannot be told]: this clone holds the last copy it knows of.[ Your local branch of that name holds commits this clone's copy of origin's lacks, so look, with the first command beneath, run on its own, at what the two differ in before you push or delete either.] Where <folder> is still wanted, push that branch again with the second command beneath, merge it, then re-run[; where the branch was deleted on purpose, delete it here too with the third command beneath, then re-run].\n<the look>\n<the push>\n<the delete>",
    "loc.branch.gone.apart": "Not found here: <folder> is on <branch>, which origin had and has no longer, and which is not merged into <default>[ — this clone is shallow, so whether <default> has removed it since that branch was cut cannot be told]. Your local branch of that name and this clone's copy of origin's differ, and a push of either would leave out commits or <folder> itself, so none is named here: merge the two on your local branch first, with <folder> in it, then re-run. The command beneath lists what they differ in.\n<the look>",
    "loc.branch.gone.unnamed": "Not found here: <folder> is on <branch>, which origin had and has no longer, and which is not merged into <default>[ — this clone is shallow, so whether <default> has removed it since that branch was cut cannot be told]: this clone holds the last copy it knows of. This plugin writes that branch's name into no command: push it again and merge it yourself where <folder> is still wanted, delete it here where it was deleted on purpose, then re-run.",
    # <what> _loc_what's: a folder for the key, of the kind given, or the path.
    "loc.none": "Not found on <default>, on any other branch this clone holds or on any branch origin has now: <what>.",
    "loc.here.keyless": "<folder> stands in this checkout under <KEY>'s name, and no document in it asserts both a key and a folder's kind, so no key finds it, and whether it is <KEY>'s folder cannot be told. Where it is, write key: <KEY> and its kind, kind: prd, kind: epic or kind: brd, in the frontmatter of the document it is read by — prd.md, epic.md, a slice's brd-link.md or a root's brd/brd-inventory.md, or idea.md where it holds no prd.md, or, where it holds none of them, a README.md you add to it[ — and rename the folder to its kind's prefix, the key and a slug, as PRD-<KEY>-<slug>]. Where it is not, give it another name, or move it out of specifications/. Then re-run; create no folder for <KEY> beside it.",
    "loc.here.name": "<folder> stands in this checkout, and its document asserts the key <KEY>, but no key finds a folder of that name. Rename the folder to its kind's prefix, the key and a slug, as PRD-<KEY>-<slug>, or, where it is not <KEY>'s, correct the key in that document. Then re-run; create no folder for <KEY> beside it.",
    "loc.here.key": "<folder> stands in this checkout under <KEY>'s name, and its document asserts the key <key>, which its name does not hold, so no key finds it, and whether it is <KEY>'s folder cannot be told. Correct the key in that document, or the folder's name, then re-run; create no folder for <KEY> beside it.",
    "loc.here.unread": "<folder> stands in this checkout under <KEY>'s name, and a document in it could not be read, so whether it is <KEY>'s folder cannot be told. Make it readable, then re-run; create no folder for <KEY> beside it.",
    "loc.none.unasked": "Not found on <default> or on any branch this clone holds: <what>. Origin was not asked, or did not answer, so a branch pushed from another clone, or a merge into origin's <default>, since this clone last fetched cannot be seen; where one may exist, fetch with the command beneath and re-run.\ngit -C \"<SPECS_PATH>\" fetch --no-prune origin '+refs/heads/*:refs/remotes/origin/*'",
    # addressing §3's *A scan for an open branch asks first* (specs_git_handoff.ask_origin), above what the scan finds.
    "loc.scan.unasked": "Open branches: origin <could not be fetched at this run's start | did not answer when this run asked which branches it has | was not asked, since SPECS_PATH is read-only here | was not asked, since this run carries specs_git: misrooted>, so a branch another clone has pushed since this one last fetched cannot be seen, and one deleted there since still counts: this run goes on by what this clone holds.",
    "loc.scan.unfetched": "Open branches: origin has <branch list>, which could not be fetched here, so what is open there cannot be told: this run goes on by what this clone holds.",
    "loc.none.no-origin": "Not found on <default> or on any branch this clone holds: <what>. This specs repository has no origin, so no other clone's branch can hold it.",
    "loc.unfetched": "Not found on any branch this clone could read: origin has <n> branches it could not fetch, <branch> the first of them, so whether <what> is there cannot be told. Fetch them with the command beneath, then re-run.\ngit -C \"<SPECS_PATH>\" fetch --no-prune origin '+refs/heads/*:refs/remotes/origin/*'",
    "loc.unread": "Not found here, and not on any ref this clone could read: it could not read <ref list> (<git's first line>), and its reads fetch nothing, so whether <what> is there cannot be told. The command beneath fetches every version of specifications/ on every branch, local and origin's, and on HEAD; then re-run.\npython3 \"<script dir>/lineage.py\" fetch --specs \"<SPECS_PATH>\" --folder specifications",
}

# The rom.stop. templates whose command is a switch, a merge or a pull -- a git -C, its path quoted either way, then
# one of the three -- before which a stop reads whether a copy of the gated path an ignore rule hides would meet it
# (phase-handoff §4.4, *An ignored copy before a switch, a merge or a pull*; the design's L7, ruling R-C). Computed
# from the pins when this module loads, never listed, so a template added later is in the set by what it says; prose
# that only says "pull request" is not.
WARNS = frozenset(tid for tid, text in PH_T.items()
                  if tid.startswith("rom.stop.") and re.search(r"""git -C ["'][^"']*["'] (switch|merge|pull)\b""", text))

# A count a TAIL_T template's source writes as a capital N standing alone, never as a <N> placeholder.
_BARE_N = re.compile(r"(?<![\w<])N(?![\w>])")


def consent_choices(cls):
    """phase-handoff §4.3's array for the class <cls> -- gated-stopping, gated-fallback, advisory or unread -- as the
    consent step returns it, verbatim: hand.choice.go, the class's second option, hand.choice.cancel. KeyError for any
    other class."""
    return [PH_T["hand.choice.go"], PH_T["hand.choice." + cls], PH_T["hand.choice.cancel"]]


def source_of(tid):
    """Which reference holds template <tid>: addressing for root.* (§3.2) and addr.*, session-hygiene §7 for env.*, else SRG."""
    if tid.startswith(("root.", "addr.")):
        return "addressing"
    if tid.startswith("env."):
        return "hygiene"
    return "srg"


def tail_source_of(tid):
    """The file name of the reference that holds TAIL_T template <tid>, by its id's prefix (TAIL_SOURCES); None where
    no prefix there begins it."""
    for prefix, name in TAIL_SOURCES.items():
        if tid.startswith(prefix):
            return name
    return None


def count_files(n):
    """specs-repo-git §6's file count, singular at one."""
    n = int(n)
    return "(1 file)" if n == 1 else "(%d files)" % n


_UNPRINTABLE_EXTRA = set("\u2028\u2029\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")


def _unprintable(c):
    """Whether <c> keeps a path from being workflows-core:addressing §3's printable value: a control character (Cc),
    U+2028 or U+2029, a bidirectional control, or a byte that is not UTF-8 (a surrogate)."""
    return unicodedata.category(c) in ("Cc", "Cs") or c in _UNPRINTABLE_EXTRA


def shown_path(path):
    """A path as a line may hold it (phase-handoff §2.3): each backslash written as \\\\, a comma followed by a space as
    \\, (the comma alone escaped), and each character that keeps it from being a printable value written as an escape
    -- a line feed as \\n, any other as \\u and its four hex digits, a byte that is not UTF-8 as its \\udcXX -- so the
    path can neither break the line nor show as another: a name holding a backslash and an n shows as \\\\n, never as
    the \\n of a name holding a line feed, and a list of paths joined by ", " reads one way."""
    out = []
    for k, c in enumerate(path):
        if c == "\\":
            out.append("\\\\")
        elif c == "," and path[k + 1:k + 2] == " ":
            out.append("\\,")
        elif c == "\n":
            out.append("\\n")
        elif _unprintable(c):  # every such character is in the BMP, so four hex digits name it
            out.append("\\u%04x" % ord(c))
        else:
            out.append(c)
    return "".join(out)


class AsIs(str):
    """Text fill() writes as it stands, never through shown_path: a path value already shown, or shell words."""


class Shown(AsIs):
    """Paths already written as shown_path writes them, joined where a list: artifacts() and shown_list() give one, so
    fill() never escapes their escapes again."""


class ShellWords(AsIs):
    """Text that is already shell words, each path in it written by shell_path, so every character it holds is
    printable: fill() writes it as it stands, where shown_path would double its backslashes and name other files."""


def shown_list(paths):
    """<paths> as a line lists them: each written by shown_path, joined by ", ". A Shown."""
    return Shown(", ".join(shown_path(p) for p in paths))


def shell_path(path):
    """A path as a line pastes it into a command (specs-repo-git §5): shell-quoted where it is a printable value;
    otherwise in the $'…' quoting bash and zsh read, each character that keeps it from being one written as \\xHH for
    each byte of its UTF-8 -- or for the byte it stands for, where it stands for a byte that is not UTF-8 -- so the
    line can neither break nor show as another, and the shell reads back the path itself. A ShellWords."""
    if not any(_unprintable(c) for c in path):
        return ShellWords(shlex.quote(path))
    out = []
    for c in path:
        if 0xDC80 <= ord(c) <= 0xDCFF:  # os.fsdecode's stand-in for a byte that is not UTF-8
            out.append("\\x%02x" % (ord(c) - 0xDC00))
        elif _unprintable(c):
            out.append("".join("\\x%02x" % b for b in c.encode("utf-8", "surrogatepass")))
        elif c in "\\'":
            out.append("\\" + c)
        else:
            out.append(c)
    return ShellWords("$'" + "".join(out) + "'")


def sq_path(path):
    """A path as B78's form writes it inside single quotes, in a command a line prints for the operator to paste
    (phase-handoff §3.2): each ' written '\\'' -- the quote closed, an escaped quote, the quote opened again -- so a
    path holding $(, a backtick, a " or a space is one word that runs nothing. A character that keeps the path from
    being a printable value is spliced in as a $'…' word, each byte \\xHH, between two single-quoted ones -- '…'$'\\x0a''…'
    -- so the line never breaks and bash and zsh read back the path itself. An AsIs: the text between the template's
    own two quotes."""
    out = []
    for c in path:
        if c == "'":
            out.append("'\\''")
        elif 0xDC80 <= ord(c) <= 0xDCFF:  # os.fsdecode's stand-in for a byte that is not UTF-8
            out.append("'$'\\x%02x''" % (ord(c) - 0xDC00))
        elif _unprintable(c):
            out.append("'$'%s''" % "".join("\\x%02x" % b for b in c.encode("utf-8", "surrogatepass")))
        else:
            out.append(c)
    return AsIs("".join(out))


def shell_paths(paths):
    """G1's <path list> for its Fix line's update-index (specs-repo-git §5): each path as it stands, written by
    shell_path, space-separated, after the line's --, so git reads no name opening with - as an option and, update-index
    reading no pattern, takes a name holding * or [ as itself. A ShellWords."""
    return ShellWords(" ".join(shell_path(p) for p in paths))


def pathspecs(paths):
    """G1's <path list> for its Fix line's commit (specs-repo-git §5): each path as the literal pathspec
    :(literal)<path>, written by shell_path, space-separated -- so git takes a name holding * or [ as itself, every
    argument opens with : and none is read as an option, and the commit commits those paths alone. A ShellWords."""
    return ShellWords(" ".join(shell_path(":(literal)" + p) for p in paths))


# The placeholders that name a path: fill() writes each value given for one as shown_path writes it, save an AsIs.
_PATH_SPANS = ("<path>", "<path list>", "<file>")


def _shown(span, value):
    """<value> as fill() writes it for <span>: an AsIs as it stands, else a path placeholder's by shown_path."""
    if isinstance(value, AsIs):
        return str(value)
    return shown_path(str(value)) if span in _PATH_SPANS else str(value)


def artifacts(paths):
    """phase-handoff §4.1's <artifacts>: the paths comma-separated where three or fewer, else '<n> files under
    <dir>', <dir> the nearest directory holding every path, repo-relative ('.' where that is the top level, or
    where a path climbs out of it, against §2.9) -- or comma-separated too where no directory holds them, one path being absolute against §2.9; each path written by
    shown_path. A Shown, which fill() writes as it stands."""
    paths = [shown_path(p) for p in paths]
    try:
        common = posixpath.commonpath([posixpath.dirname(p) for p in paths]) if len(paths) > 3 else None
    except ValueError:  # an absolute path beside a relative one
        common = None
    if common is None:
        return Shown(", ".join(paths))
    return Shown("%d files under %s" % (len(paths), common or "."))


def labelled(line, label):
    """phase-handoff §4.1's line of a producer that offers more than one handoff: <line>'s opening "Phase handoff: "
    written "Phase handoff (<label>): " where <label> -- the handoff's --label, one printable line -- is not empty;
    <line> as it stands otherwise."""
    lead = "Phase handoff: "
    if label and line.startswith(lead):
        return "Phase handoff (%s): %s" % (label, line[len(lead):])
    return line


_COMMITTED = re.compile(r"Specs repo: committed \S+ \((?:1 file|\d+ files)\) on (\S+)")


def preflight_form(row_line):
    """specs-repo-git §6, Inside §3.4's flush and retry: a rendered row as the preflight prints it."""
    m = _COMMITTED.match(row_line)
    if m:
        return "Specs preflight: " + m.group(1) + row_line[m.end():]
    if row_line.startswith("Specs repo: "):
        return "Specs preflight: " + row_line[len("Specs repo: "):]
    raise ValueError("preflight_form: not a Specs repo: line: %r" % row_line[:80])


def _close(s, i, opening, closing):
    """The index of the bracket that closes the one at s[i], nested pairs counted."""
    depth = 0
    for j in range(i, len(s)):
        if s[j] == opening:
            depth += 1
        elif s[j] == closing:
            depth -= 1
            if depth == 0:
                return j
    raise ValueError("fill: an unbalanced %s at %r" % (opening, s[i:i + 60]))


def _alternatives(inner):
    """The alternatives of a placeholder's inside, split at each ' | ' at its own level."""
    parts, depth, start, k = [], 0, 0, 0
    while k < len(inner):
        ch = inner[k]
        if ch in "<[":
            depth += 1
        elif ch in ">]":
            depth -= 1
        elif depth == 0 and inner.startswith(" | ", k):
            parts.append(inner[start:k])
            k += 3
            start = k
            continue
        k += 1
    parts.append(inner[start:])
    return parts


def _placeholders(text):
    """The placeholders of <text> outside any optional segment nested in it, each a whole balanced <…>."""
    found, i = [], 0
    while i < len(text):
        if text[i] == "<":
            j = _close(text, i, "<", ">")
            found.append(text[i:j + 1])
            i = j + 1
        elif text[i] == "[" and not text.startswith("[SEC#", i):
            i = _close(text, i, "[", "]") + 1
        else:
            i += 1
    return found


def _spans(text):
    """Every key fill() takes in <text>, in order: each placeholder at its own level, optional segments included,
    and, inside an alternation, the placeholders of each alternative, which fill() renders in turn."""
    found, i = [], 0
    while i < len(text):
        if text[i] == "<":
            j = _close(text, i, "<", ">")
            span = text[i:j + 1]
            found.append(span)
            alternatives = _alternatives(span[1:-1])
            if len(alternatives) > 1:
                for alternative in alternatives:
                    found.extend(_spans(alternative))
            i = j + 1
        else:
            i += 1
    return found


def placeholder(tid, start):
    """The placeholder of T[tid] -- or of TAIL_T[tid], else PH_T[tid], where T holds no <tid> -- that is <start>, or the
    one placeholder it begins — any key fill() takes for that template, an alternation's whole text and the
    placeholders inside its alternatives included. ValueError where none, or more than one, matches."""
    spans = _spans(T[tid] if tid in T else TAIL_T[tid] if tid in TAIL_T else PH_T[tid])
    if start in spans:
        return start
    found = sorted({s for s in spans if s.startswith(start)})
    if len(found) != 1:
        raise ValueError("placeholder: %s has %d placeholders beginning %r" % (tid, len(found), start))
    return found[0]


# What a line after a break opens with: a program this plugin names to a person, or, in a template, one placeholder that
# stands for whole commands. Prose that only opens with a program's name (git could not read …) is none.
COMMAND = re.compile(r"""git -C |python3 ["'/]|rm (?:-f |-- )?["']|test "\$\(|gh pr create --|mkdir -p |"""
                     r"""ssh-keygen -R |cat ~/|d=\$\(mktemp |\{ test |<the [a-z' ]+>\Z""")
# How a line's sentences name the commands beneath them: "the command beneath", "the second command beneath", "the second
# and third commands beneath", "the second to fourth commands beneath", "the two commands beneath" (all there are).
_NTH = ("first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth")
_COUNT = ("two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")
_ONE = r"(?:%s|\d+(?:st|nd|rd|th))" % "|".join(_NTH)
NAMING = re.compile(r"\b([Tt])he (?:(%s(?:(?:, | and | to )%s)*) commands?|(%s|\d+) commands|command) beneath\b"
                    % (_ONE, _ONE, "|".join(_COUNT)))
# What stands for such words while a line is put together: the commands they name, by their place in a list, and the words.
_MARK = re.compile("\0([Ttx])([0-9,]+):([^\0]*)\0")
INDENT = " " * 10  # what a line of a notice's or a stop's part, after its first, stands behind (specs-repo-git §5)


def parted(line):
    """(the sentences, [each command]) of a finished line, or of a template: what stands before its first break, and each
    line after it. (<line>, []) where a line after a break is no command, as in a notice's block."""
    text, *rest = line.split("\n")
    return (text, rest) if rest and all(COMMAND.match(c) for c in rest) else (line, [])


def named(words, count):
    """The numbers, from 1, of the commands <words> names, a match of NAMING, in a line of <count> commands."""
    if words.group(2):
        found = [_NTH.index(w) + 1 if w in _NTH else int(re.match(r"\d+", w).group()) for w in re.findall(_ONE, words.group(2))]
        return list(range(found[0], found[-1] + 1)) if " to " in words.group(2) else found
    return list(range(1, count + 1)) if words.group(3) else [1]


def _nth(n):
    if n <= len(_NTH):
        return _NTH[n - 1]
    return "%d%s" % (n, "th" if n % 100 in (11, 12, 13) else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))


def _held(line, held):
    """<line>'s sentences, the words that name its commands replaced by marks, its commands added to <held>, each a list of
    its own. A command no words name keeps a silent mark at the end, so that none is ever left out."""
    text, commands = parted(line)
    if not commands:
        return line
    text = _marked(text, len(commands), len(held))
    held.extend([c] for c in commands)
    return text


def _marked(text, count, base):
    """<text>, its words that name one of its <count> commands replaced by marks, counted from <base>. Every such word is
    read as the line's own, one that git or a hook wrote into a message quoted there too: what it then says stays true to
    the commands beneath, though no longer to the message."""
    seen = set()

    def mark(m):
        numbers = named(m, count)
        if max(numbers) > count:
            return m.group()
        seen.update(numbers)
        return "\0%s%s:%s\0" % (m.group(1), ",".join(str(base + n - 1) for n in numbers), m.group())

    text = NAMING.sub(mark, text)
    return text + "".join("\0x%d:\0" % (base + n - 1) for n in range(1, count + 1) if n not in seen)


def _numbered(text, held):
    """The finished line of <text>, its marks turned back into words: the commands of <held> beneath it, each on a line of
    its own, in the order the sentences name them first, and the words counting them so."""
    at, count = {}, 0
    for m in _MARK.finditer(text):
        for i in map(int, m.group(2).split(",")):
            if i not in at:
                at[i], count = count, count + len(held[i])

    def words(m):
        if m.group(1) == "x":
            return ""
        ranks = sorted({at[i] + k + 1 for i in map(int, m.group(2).split(",")) for k in range(len(held[i]))})
        if len(ranks) == 1:
            which = "command" if count == 1 else _nth(ranks[0]) + " command"
        elif len(ranks) == count:
            which = "%s commands" % (_COUNT[count - 2] if count - 2 < len(_COUNT) else count)
        elif len(ranks) > 2 and ranks[-1] - ranks[0] == len(ranks) - 1:
            which = "%s to %s commands" % (_nth(ranks[0]), _nth(ranks[-1]))
        else:
            which = "%s and %s commands" % (", ".join(map(_nth, ranks[:-1])), _nth(ranks[-1]))
        return "%she %s beneath" % (m.group(1), which)

    return "\n".join([_MARK.sub(words, text)] + [c for i in sorted(at, key=at.get) for c in held[i]])


def joined(*pieces, sep="", stop=False):
    """The one place that puts a finished line together (specs-repo-git §5, *A command stands on a line of its own*): the
    sentences of <pieces> as they stand, one after the other, then each piece's commands, each on a line of its own, in the
    order the sentences name them, which count them through. Each piece is a finished line, a clause, or the text between
    two; an empty one is left out, and <sep> stands between the others. With <stop>, the pieces after the first go before
    the period the first one's sentences end in, where they do."""
    held = []
    texts = [_held(p, held) for p in pieces if p]
    if stop and len(texts) > 1 and texts[0].endswith("."):
        texts = [texts[0][:-1]] + texts[1:] + ["."]
    return _numbered(sep.join(texts), held)


def part(label, *entries):
    """The lines of a notice's or a stop's part (specs-repo-git §5): <label>, the first of <entries>, each a finished line
    or a command, behind it, and what follows under it, every command on a line of its own; the label alone on its line
    where the part opens with a command, or holds nothing."""
    rows = [row for entry in entries if entry for row in entry.split("\n")]
    if not rows or COMMAND.match(rows[0]):
        return [label] + [INDENT + row for row in rows]
    return [(label + " ").ljust(len(INDENT)) + rows[0]] + [INDENT + row for row in rows[1:]]


class _Filling:
    """One fill(): its <values>, the template <root>, how many values of each list were used, the commands the template
    ends in (<own>), and <held>, the lists of commands its line can name: one for each of <own>, then those the values
    bring along."""

    def __init__(self, values, root, own):
        self.values, self.root, self.own = values, root, own
        self.used, self.held = {}, [None] * len(own)

    def has(self, inner):
        """Whether every placeholder of <inner>, an optional segment, and of each command its words name, has a value."""
        named_here = [self.own[int(i)] for m in _MARK.finditer(inner) for i in m.group(2).split(",")]
        return all(self.values.get(p) is not None for text in [inner] + named_here for p in _placeholders(text))

    def command(self, i):
        """The commands the template's <i>th, from 0, stands for: itself, filled -- a list value's item the one its place
        in the template gives it -- or each of the list its one placeholder stands for."""
        text = self.own[i]
        if isinstance(self.values.get(text), (list, tuple)):
            return [str(v) for v in self.values[text]]
        before = "\n".join(self.root.split("\n")[:i + 1])
        self.used = {span: before.count(span) for span, v in self.values.items() if isinstance(v, (list, tuple))}
        return [_render(text, self)]


def _value(span, f, joined):
    key = _MARK.sub(lambda m: m.group(3), span)  # as the template writes it
    value = f.values.get(key)
    if value is None:
        raise ValueError("fill: no value for %s" % key)
    alternatives = _alternatives(span[1:-1])
    if len(alternatives) > 1:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("fill: %s is an alternation, whose value is the int of an alternative, not %r" % (key, value))
        if not 0 <= value < len(alternatives):
            raise ValueError("fill: %s has no alternative %d" % (key, value))
        one = "<%s>" % alternatives[value]
        if one in f.root:  # an alternative that names a placeholder of the same template is that placeholder
            return _value(one, f, False)
        return _render(alternatives[value], f)
    if isinstance(value, (list, tuple)):
        if joined:
            return ", ".join(_held(_shown(span, v), f.held) for v in value)
        k = f.used.get(span, 0)
        if k >= len(value):
            raise ValueError("fill: no value for occurrence %d of %s" % (k + 1, span))
        f.used[span] = k + 1
        return _held(_shown(span, value[k]), f.held)
    return _held(_shown(span, value), f.held)


def _render(t, f):
    out, i = [], 0
    while i < len(t):
        ch = t[i]
        if ch == "<":
            j = _close(t, i, "<", ">")
            span = t[i:j + 1]
            i = j + 1
            joined = False
            for marker in ("[, …]", "[, %s…]" % span, ", …"):
                if t.startswith(marker, i):
                    i += len(marker)
                    joined = True
                    break
            out.append(_value(span, f, joined))
        elif ch == "[" and not t.startswith("[SEC#", i):
            j = _close(t, i, "[", "]")
            inner = t[i + 1:j]
            i = j + 1
            if f.has(inner):
                out.append(_render(inner, f))
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def fill(template_or_id, values):
    """Render a template (or the one T, else TAIL_T, else PH_T, names by that id) with <values>, keyed by placeholder as the
    template writes it ("<branch>"). In order: (<N> files) by count_files; a list marker — "[, …]", "<P>[, <P>…]", or
    ", …" straight after <P> — dropped, <P> taking its whole list joined by ", "; an optional segment, any balanced […]
    not opening "[SEC#", kept without its brackets where every placeholder in it has a value that is not None and
    dropped whole otherwise; then every placeholder replaced by its value — a list value, with no list marker after
    it, one item per occurrence in order; an alternation (one holding " | " at its own level) by the alternative an
    int picks, itself filled from the same values — an alternative that names a placeholder of the same template
    (root.one-line's "the value the walk found") taking that placeholder's value. A value of a path placeholder --
    <path>, <path list>, <file> -- is written as shown_path writes it, save an AsIs, written as it stands: a Shown,
    already escaped (artifacts, shown_list), or ShellWords, the shell words a command line pastes (shell_path,
    shell_paths, pathspecs). A placeholder left with no value,
    and an alternation given anything but an int naming one of its alternatives, raises ValueError naming it, so no
    placeholder reaches a user; so does a TAIL_T id whose template holds a bare N, which fill_count() renders. A
    template holding a repeated clause ("; …") is never filled whole: left_behind() renders addressing §3's.

    A template that names a command holds its sentences first, then a break and the command, for each one (specs-repo-git
    §5, *A command stands on a line of its own*), and so does the line this returns. A command goes with the words that
    name it: where an alternative or an optional segment that holds them is left out, so is the command, whose
    placeholders then need no value, and the words left count what is left; an optional segment that names one is kept
    where that command's placeholders have their values too. A placeholder that stands for whole commands takes one, or a
    list of them. A value that is a finished line, a clause with a command of its own say, gives its sentences to the
    place and its commands to the line's."""
    t = T.get(template_or_id, TAIL_T.get(template_or_id, PH_T.get(template_or_id, template_or_id)))
    if template_or_id not in T and template_or_id in TAIL_T and _BARE_N.search(t):
        raise ValueError("fill: %s's count is a bare N; render it with fill_count" % template_or_id)
    if "; …" in t:
        raise ValueError("fill: %s repeats a clause; render its pieces" % (
            template_or_id if template_or_id in T or template_or_id in TAIL_T else "the template"))
    if "(<N> files)" in t:
        if values.get("<N>") is None:
            raise ValueError("fill: no value for <N>")
        t = t.replace("(<N> files)", count_files(values["<N>"]))
    text, own = parted(t)
    f = _Filling(values, t, own)
    line = _render(_marked(text, len(own), 0), f)
    for i in {int(i) for m in _MARK.finditer(line) for i in m.group(2).split(",")}:
        if i < len(own):
            f.held[i] = f.command(i)
    return _numbered(line, f.held)


def fill_count(tid, n):
    """TAIL_T template <tid> with its count -- the one capital N standing alone that its source writes where another
    line would write <N> -- given as the int <n>. ValueError where <n> is no int, or where the template holds no such
    N, more than one, or a placeholder fill() would need: none of those is a line this renders."""
    t = TAIL_T[tid]
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError("fill_count: %s's count is an int, not %r" % (tid, n))
    found = _BARE_N.findall(t)
    if len(found) != 1 or _placeholders(t):
        raise ValueError("fill_count: %s holds %d bare N and %d placeholders" % (tid, len(found), len(_placeholders(t))))
    return _BARE_N.sub(str(n), t)


# addressing §3's left-behind line names where each item belongs by an alternation its source leaves unbracketed:
# from the words after "which belongs in" or "which belongs at" to the next ", " or "[".
_BELONGS = re.compile(r"(which belongs (?:in|at) )(.+?) \| (.+?)(?=, |\[|$)")


def left_behind(values, folders, dirs, two_readings):
    """addressing §3's left-behind line: the opening (in the two-readings form, under its first reading), the
    nested specifications/ clause where <folders> is not None (the folders it holds), one bookkeeping-directory
    clause per entry of <dirs> (each a path under <value>, no trailing slash), joined by "; ", and the closing
    sentence, which the source writes after its "; …". <values> holds <value>
    and <the value the walk found> (None where the walk found none, which names where each item belongs instead).
    The clause that a directory is committed in the wrong place is kept for one under documentation/ alone: addressing
    §3 says specs-repo-git §2.1's classifier never stages dev-workflows-feedback/ or dev-workflows-cost/ where a
    misrooted run left them. An empty <folders> is no nested clause, as None is. None where nothing is left."""
    folders = list(folders) if folders else None
    if folders is None and not dirs:
        return None
    whole = T["root.left-behind"]
    opening = whole[:whole.index(T["root.left-behind.nested"])]
    cond = opening[:_close(opening, 0, "<", ">") + 1]
    first, _, other = cond[1:-1].split(": ", 1)[1].rpartition("|")
    vals = dict(values)
    vals[cond] = fill(first, vals) if two_readings else other
    walk = vals.get("<the value the walk found>") is not None

    def belongs(piece):
        return _BELONGS.sub(lambda m: m.group(1) + (m.group(2) if walk else m.group(3)), piece, count=1)

    clauses = []
    if folders is not None:
        clauses.append(fill(belongs(T["root.left-behind.nested"]), dict(vals, **{"<folder>": folders})))
    for d in dirs or []:
        piece = belongs(T["root.left-behind.dir"])
        if not d.startswith("documentation/"):
            piece = piece[:piece.index("[")] + piece[_close(piece, piece.index("["), "[", "]") + 1:]
        clauses.append(fill(piece, dict(vals, **{"<bookkeeping directory>": d})))
    return fill(opening, vals) + "; ".join(clauses) + T["root.left-behind.close"]


BREAK = "⏎"  # how a reference writes the break before a command, in a table's cell say, which holds none itself


def _collapse(text):
    return re.sub(" ?%s ?" % BREAK, BREAK, " ".join(text.split()))


def _written(text):
    """A template as its reference writes it, collapsed: each break before a command a BREAK, never a blank, so a
    reference that lacks one does not hold the template."""
    return _collapse(BREAK.join([parted(text)[0]] + parted(text)[1]))


def section5_blocks(srg):
    """The fenced blocks of specs-repo-git §5, in order, each as its lines joined by newlines."""
    start = srg.index("\n## 5. ")
    end = srg.index("\n## 6. ", start)
    blocks, cur = [], None
    for line in srg[start:end].split("\n"):
        if line.startswith("```"):
            if cur is None:
                cur = []
            else:
                blocks.append("\n".join(cur))
                cur = None
        elif cur is not None:
            cur.append(line)
    return blocks


def pins(srg, addressing, hygiene):
    """One failure per template its source does not hold: each compared whitespace-collapsed on both sides, a table
    cell's \\| read as | and the break before a command written BREAK, save §5's three blocks, compared line for line with specs-repo-git §5's fenced blocks."""
    failures = []
    try:
        blocks = section5_blocks(srg)
    except ValueError:
        blocks = []
    for k, tid in enumerate(BLOCKS):
        if k >= len(blocks) or blocks[k] != T[tid]:
            failures.append("%s: not specs-repo-git.md §5's fenced block %d, line for line" % (tid, k + 1))
    sources = {"srg": _collapse(srg.replace("\\|", "|")), "addressing": _collapse(addressing), "hygiene": _collapse(hygiene)}
    for tid, text in T.items():
        if tid in BLOCKS:
            continue
        src = source_of(tid)
        if _written(text) not in sources[src]:
            failures.append("%s: not found in %s" % (tid, SOURCE_NAMES[src]))
    return failures


def tail_pins(texts):
    """One failure per TAIL_T template its source does not hold, each compared whitespace-collapsed on both sides, as
    pins() compares T's: <texts> maps each reference's file name (TAIL_SOURCES) to its text, a file it lacks holding
    no text. A template whose id no prefix of TAIL_SOURCES begins fails too, and so does one whose id T also holds,
    since fill() takes T's."""
    failures = []
    sources = {name: _collapse(text) for name, text in texts.items()}
    for tid, text in TAIL_T.items():
        name = tail_source_of(tid)
        if tid in T:
            failures.append("%s: T holds this id too, and fill() takes T's" % tid)
        elif name is None:
            failures.append("%s: no prefix of TAIL_SOURCES begins this id" % tid)
        elif _collapse(text) not in sources.get(name, ""):
            failures.append("%s: not found in %s" % (tid, name))
    return failures


def ph_pins(ph, addressing=""):
    """One failure per PH_T template its reference does not hold -- workflows-core:phase-handoff, <ph>'s text, for a
    rom., bc. or hand. id; workflows-core:addressing, <addressing>'s, for a loc. id (§3's *A not-found stop looks on the refs
    first*) -- each compared whitespace-collapsed on both sides, as pins() compares T's, a table cell's \\| read as |.
    A template whose id T or TAIL_T holds too fails, since fill() takes theirs, and so does one whose id opens with none
    of the gates' and the handoff's prefixes (rom., bc., loc., hand.)."""
    failures = []
    source = _collapse(ph.replace("\\|", "|"))
    loc = _collapse(addressing or "")
    for tid, text in PH_T.items():
        if tid in T or tid in TAIL_T:
            failures.append("%s: T or TAIL_T holds this id too, and fill() takes theirs" % tid)
        elif not tid.startswith(("rom.", "bc.", "loc.", "hand.")):
            failures.append("%s: no gate's prefix begins this id" % tid)
        elif tid.startswith("loc."):
            if _written(text) not in loc:
                failures.append("%s: not found in addressing.md" % tid)
        elif _written(text) not in source:
            failures.append("%s: not found in phase-handoff.md" % tid)
    return failures
