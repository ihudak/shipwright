#!/usr/bin/env python3
"""specs-git.py — the deterministic git primitives of workflows-core:specs-repo-git and
workflows-core:phase-handoff, one implementation every command reaches through those references.

The rules are the references'; this script is their plumbing, and a change to either is a change to
both. It loads session-branch.py as a module, so the §2.1 classifier, the §4 step 5 push-scope walk,
§8.1's mode and the git helper exist once, and address.py for the rules of workflows-core:addressing that a program settles
(a key, a folder's name, a carrier, resolve-key's filter). Python standard library only.

Every git call goes through session-branch.py's git helper, which makes a read inert (git-read.py): no program the
repository's configuration names is run by it, and in a partial clone nothing is fetched by it: the fetch a run makes brings
what its merges and branch-merged then read (session-branch.py's fetch). Where a filter driver
applies to a file (git-lfs, say), a read cannot run it: status lists under unread, beside artifact or other, each path
it could not tell was changed, and handoff-diff lists such a path under unread and in paths.

  specs-git.py --specs <root> status
  specs-git.py --specs <root> branch-merged --ref <ref> --default-ref <ref>
  specs-git.py --specs <root> branch-key --branch <name> [--key <K>]...
  specs-git.py --specs <root> push-scope --branch <name> [--session-default-ref <ref>]
  specs-git.py --specs <root> mode --default <name>
  specs-git.py owner-repo --repo <path> [--no-alias]
  specs-git.py redact-url [--text | --session-file <file> [--undo] | --profile-file <file>
                          | --env-line-of /<name> [--started <stamp>]]
  specs-git.py declined --command /<name> [--started <stamp>] [--path <p>]... [--paths-from <file>]...
  specs-git.py --specs <root> handoff-stage [--path <p>]... [--paths-from <file>]...
  specs-git.py --specs <root> handoff-commit --message-file <file> [--path <p>]... [--paths-from <file>]...
  specs-git.py --specs <root> handoff-diff --base <ref> [--fork] [--path <p>]... [--paths-from <file>]...
  specs-git.py --specs "<value>" specs-root-check
  specs-git.py --specs "<value>" start --command /<name> [--key <K>]... [--commit-key <K>] [--register-rebuild <path>]
               [--rerun] [--resume] [--budget <seconds>] [--started <stamp>, with --rerun or --resume]
               [--ended <stamp>]...
  specs-git.py --specs "<value>" end --command /<name> [--commit-key <K>] [--register-rebuild <path>] [--no-preflight]
               [--misrooted-stdin] [--session-branch-created <sha7>] [--declined <p>]... [--declined-from <file>]...
               [--resume] [--started <stamp>]
               [--superseded] [--profile full|no-resume|refusal|none]
  specs-git.py --specs "<value>" require-on-main --command /<name> [--started <stamp>] --path=<p> [--prefix <pfx>]...
               [--no-repair | --repair | --repair-declined] [--misrooted-stdin] [--ended <stamp>]...
  specs-git.py --specs "<value>" branch-check --command /<name> [--started <stamp>] --folder=<f>... [--prefix <pfx>]
               [--reuse-later] [--misrooted-stdin] [--ended <stamp>]... [--switch <branch>, with --prefix]
  specs-git.py --specs "<value>" open-runs --command /<name> [--started <stamp>]
  specs-git.py --specs "<value>" ask-origin --command /<name> --prefix <prefix>... [--started <stamp>] [--misrooted-stdin]
  specs-git.py --specs <root> ignored [--path=<p>]... [--paths-from <file>]...
  specs-git.py --specs "<value>" locate --command /<name> (--key <K> [--kind brd|prd|epic] | --path=<p>)
               [--create] [--started <stamp>] [--no-fetch] [--misrooted-stdin]
  specs-git.py --specs "<value>" handoff prepare --command /<name> [--started <stamp>]
               --class gated-stopping|gated-fallback|advisory|unread --prefix <pfx>
               (--folder=<f> | --keyless harvest|promote) [--label=<the handoff>] [--recorded-branch <b>]
               [--path=<p>]... [--paths-from=<file>]... [--inputs-from=<file>] [--not-offered=<reason>] [--misrooted-stdin]
  specs-git.py --specs "<value>" handoff answer --command /<name> [--started <stamp>] [--label=<the handoff>]
               --option 1|2|3 [--path=<p>]... [--paths-from=<file>]... [--later] [--not-run=<reason>]
  specs-git.py --specs "<value>" handoff act --command /<name> [--started <stamp>] --prefix <pfx>
               (--folder=<f> | --keyless harvest|promote) [--label=<the handoff>]
               [--recorded-branch <b>, with --effect-started] [--effect-started] [--path=<p>]... [--paths-from=<file>]...
               [--inputs-from=<file>] --message-file=<file> [--body-file=<file>] [--misrooted-stdin] [--ended <stamp>]...
               [--secret=commit|stop|look] [--answers=<what the question's call gives>]
  specs-git.py --specs "<value>" handoff pr --command /<name> [--started <stamp>] --branch <b>
               --mode new|earlier|reused --title <title> --body-file <file> [--label=<the handoff>] [--misrooted-stdin]
  specs-git.py --specs <root> replay --for start|end --command /<name> --branch <name> [--set-upstream] [--timed-out]
               [--started <stamp>]
  specs-git.py --specs <root> land --branch <name> --default-ref <ref> --command /<name> [--commit-key <K>]
               [--snapshot <file> | --snapshot -] [--register-rebuild <path>] [--here]
  specs-git.py --specs <root> land --default-ref <ref> --retry-held [--register-rebuild <path>]
  specs-git.py --specs <root> land --default-ref <ref> --drop-held <sha7>
  specs-git.py --specs <root> drop-ahead --default <name> --branch session/<identity>
  specs-git.py --specs <root> snapshot
  specs-git.py --specs <root> look-through
  specs-git.py --specs "<value>" tail <call> --command /<name> [--started <stamp>] [--input <file> | --input -]
  specs-git.py --specs "<value>" tail feedback --command /<name> [--started <stamp>] (--input <file> | --input -)
  specs-git.py --specs "<value>" tail followups --command /<name> [--started <stamp>] (--input <file> | --input -)
  specs-git.py --specs "<value>" tail cost --command /<name> [--started <stamp>] (--input <file> | --input -)
  specs-git.py --specs "<value>" tail skip-cost --command /<name> [--started <stamp>] (--input <file> | --input -)
  specs-git.py --specs "<value>" tail cost-defer --command /<name> [--started <stamp>] (--input <file> | --input -)
  specs-git.py --specs "<value>" tail cost-relocate --command /<name> [--started <stamp>] (--input <file> | --input -)
  specs-git.py --selftest [--group <name>]...

redact-url is the one redaction rule a remote's URL takes (redact_url): stdin, one value, printed redacted, none where
it is empty; --text, a whole text (redact_text); --session-file, every specs_origin a session file records written over
redacted, or with --undo, that file written back as HEAD holds it where the redaction is its only change;
--profile-file, every origin a docs profile records written over redacted; --env-line-of, the Environment: line a
run's start recorded, redacted. declined appends paths to the run's state record (specs_git_state.py, one file per session and command, outside
every repository), creating the record where the command's start never ran. handoff-stage, handoff-commit and
handoff-diff are phase-handoff's path work over a handoff's declared paths: §2.3's staging and its account of every
declared path -- one an ignore rule hides staged with add -f, its rule named [M7] -- §2.4's commit by pathspec and its
index restore, and the two-dot or three-dot diff §2.2 and §2.3 test.
Every path command here takes its paths as data -- each --path=<path> (the = form, so a path opening with - is never
read as an option), then each NUL-terminated entry of each --paths-from file -- and hands them to git as :(literal)
pathspecs in an argument list, never in a shell word, so a name a customer or a designer gave a file, holding a space,
$(, a backtick, a quote, a leading - or a line feed, is a path and nothing else; handoff-commit commits only the declared
paths equal, whole, to a path the index lists as staged, and handoff-diff passes over a path outside the repository,
naming it. A path that is not UTF-8 is stored in the run's record as its own bytes. specs-root-check runs addressing §3's
entry point on SPECS_PATH as set, "" meaning unset. start is specs-repo-git §3's specs-preflight for the run of this
session and command: it prints the Environment: line and what §3.1 reports, opens the run's record, then runs §3.2 to
§3.5 in stages saved in that record -- each resumable from its start -- and prints what each does, and last, once, where a
Watchbill server is connected, the line on a project without a name (named_at_last; watchbill_project.py); a push rejected as
non-fast-forward, and a unit of capped calls its budget would not hold, return next, the replay or start --resume, in
a call of its own. end is specs-repo-git §4's commit-artifacts for the run of this
session and command: it reads that record, catches the default branch up, commits the session files and pushes them,
and prints the §6 outcome line with what follows it, removing the record; or it names the replay a rejected push
needs as next, or stops on an error, and keeps the record for what follows. replay is §4 step 6's replay of a push
rejected as non-fast-forward, in a call of its own: it runs session-branch.py's replay in process and prints the §6
row it gives -- for end, end's object, the record removed; for start, the row in its Specs preflight: form and the
next call. In session-branch mode (specs-repo-git §8) start and end run session-branch.py's commit, lift and put-back
in process: start wraps each move of the checkout in lift and put-back and ends the preflight with put-back, end
commits on the session branch and pushes it, and neither hands out a replay. A start's --ended stamps answer its
question: a first start's, asked before it saves anything, and any other start's -- a --rerun's, or a --resume's that
goes on with its run's -- asked before each move of the checkout it makes where another run of the session is open on
HEAD's branch (specs-repo-git §3.5). require-on-main is
phase-handoff §3's gate on one gated path, read for the run whose record --started names (specs_git_handoff.py) --
where it names none, as with no record, a line opening its print saying so (§3.7): the
row of §3.3 that holds, with what it prints and, on row C, the repair's question, which it asks no one; its
--repair call, the question's first option, makes row C's repair -- asking first where another run of the session is
open on HEAD's branch -- and returns the re-test, and its --repair-declined call, the second, row C's stop.
branch-check is phase-handoff §6's check of the branch the run stands on, read for the run whose record --started
names (specs_git_handoff.py) -- where it names none, as with no record, a line opening its print saying so (§6.3):
§6.2's reuse question, which it asks no one, else §6.1's stop for each root its
--folder= values lie under where HEAD's plugin branch is behind the default branch there; its --switch call, the
question's first option, switches to the branch the question named -- asking first where another run of the session
is open on HEAD's branch -- and returns §6.1's read of it. ask-origin is workflows-core:addressing §3's *A scan for an
open branch asks first*: origin asked which branches it has, each of its --prefix values' written to a remote-tracking
ref here, and the refs of branches origin has no longer, which such a scan leaves out. ignored is
phase-handoff §4.4's read of a copy an ignore rule hides: for each path given, a copy of which stands untracked in the
repository at --specs and an ignore rule hides, the rule that does. locate is workflows-core:addressing §3's *A
not-found stop looks on the refs first*: where the folder of --key, or the file at --path, is on the refs -- HEAD's
commit, the default branch at origin, the local default branch, or another branch, origin's as it has them now: it is
asked for them, and what this clone lacks is fetched, both capped -- read by resolve-key's filter on
each ref's tree, and the one line a not-found stop prints; with --create, for a run that creates what is not found, no
line where everything was read and nothing found. handoff prepare is phase-handoff §4.3's consent step for
the run whose record --started names: the flag line, else §2.1's probe and the one no-remote line, the notice on commits of the user's own that the first
option's branch can carry its last, read with the handoff's paths and inputs as act reads them, then the consent
array of --class, in an ask it asks no one -- no question about another open run, which act asks before its move --
and the handoff's entry in the record's handoff_consent under --label; with --not-offered, §4.1's Not offered line
alone. handoff answer records the option the user picked in that entry. handoff act is phase-handoff
§2's handoff-to-main on that answer, 1, for the same run and label: §2.1's gate, §2.2's branch, and the switch or cut
onto it -- asking first where another run of the session is open on HEAD's branch (§2.2's *The move asks first*) --
marking that entry acted and recording the branch in the record's handoff_branches; then §2.3's stage, §2.4's commit
with the run's --message-file and §2.5's push, capped, or §2.3's *Nothing staged*, and §4.1's line of the row it ends
on, save where §2.6 runs, whose call, handoff pr, it names in next, recording beside the branch what that call's line
carries -- or, where the disk refused that record, naming no call there, its reason the line's. handoff pr is phase-handoff §2.6 for that branch: B78's probe, capped, then, where none answers for it, gh auth
status and gh pr create with the run's --title and --body-file, and the one line of §4.1's row it reaches, the
clauses act recorded in it. The sibling modules (state,
lines, tail, handoff) load only where a subcommand needs them, so a copy of this script without them still runs the
primitives above: specs_git_handoff.py only for require-on-main, branch-check, open-runs, ask-origin, ignored, locate, handoff, and where a
start that is not its run's first, or a start's replay of HEAD's branch, reaches a move of the checkout.

Two looks for passwords and tokens go with a commit here. handoff act has secret-scan.py read what the documents' commit adds,
before it moves anything and right before it commits, and returns a find as a question (ask, kind secret; phase-handoff §2.4),
whose answer its calls carry as --secret and --answers. What a commit of session files adds is a run's own words: what looks
like a password is taken out of it by published_text.py without a question, by session-branch.py's Look, wherever such
a commit is made, and the print of the call that made it ends with a line that says so (looked_lines; specs-repo-git §2.1 step
3, §6); look-through is that look alone, for a run that commits by hand.

land is specs-repo-git §4 step 1's landing, and loads the state and lines modules: the run's own session-file
change -- from the snapshot its start took (snapshot prints one, the map --snapshot takes, each path's blob id, null
where no file stood, or false where a filter driver's part leaves it untold) to the working copies now --
committed on the default branch without moving the checkout, by session-branch.py's move_branch, or by a refspec push
where another worktree has the default branch checked out, then lifted out of the working tree; where --branch is the
default branch, or with --here, committed on HEAD's branch instead, its index restored and no file written. A
landing refused is kept as a held commit under refs/workflows/held/, listed in this worktree's held record (rev-parse
--git-path workflows/held.json), which also journals every landing until its lift; --retry-held lands the held commits
again, and --drop-held <sha7> drops one, its files left as they stand.

drop-ahead is the command specs-repo-git §6's line on the local default branch's own commits names, for a person to run: it
moves <name> back to origin's, once each of those commits is one of session files that the session branch holds
(session-branch.py's drop_ahead). It prints sentences, no JSON, and exits 0 where it dropped them or there was nothing to
drop, and 1 where it did not, nothing moved.

tail runs one call of TAIL-G1's end-of-run tail, and loads the state and lines modules and the tail module,
specs_git_tail.py:
<call> is one of its CALLS, run where its BUILT holds it; its input is one JSON object in UTF-8, read from --input's
file or, for -, stdin, and {} where --input is not given. A call that records a member records its attempt, then its
outcome, in the run's state record that --started names, and in no other: with no --started, no session id, or a stamp
that names no record, it records nothing and runs all the same. It runs session-hygiene §7's environment check before
any write into the specs repository, and makes every such write through that module's _write_entry. tail feedback is
feedback-emission's writer for each of its five entry points, its input naming the entry point and the entries the run
composed: it walks that reference's §2 ladder, a file it cannot read or write giving way to the next, skips or
renumbers each entry by that reference's §3 id rule, and appends the rest, creating the file with that reference's §1
frontmatter; for emit-block it records no member. tail followups is followup-emission's writer, its input the items
the user approved at that reference's §7 preview and /conformance's withdrawals: it puts each item in follow-ups.md
in the item's own folder, else unit_folder, else folder, after the last line that is not blank before the file's first
"## " line, or after the file's last such line where it has none, and the item's note at the end, as a section of its
own, skipping an item whose "- [ ] " line the file already holds open; ticks each withdrawal's open line in place; and
writes each file once, a file it cannot read or write failing alone. Given withdrawals and no item, it records no
member. tail cost is cost-emission's emit-cost, its --command a row of that reference's §7 table other than the two
commands that defer: it resolves this run's transcript in the working directory by that reference's §1, printing one
line and measuring nothing where none holds the run's invocation; else it reads that reference's §13.1 deferred file
and runs session-cost.py on the transcript with one --claim per record, a run of it that fails being the error, with
nothing written; and, once measured, builds this run's entry from the labels the run passes or that reference's §7
inference, and one entry per claim that matched and whose record carries no skip from that record's own fields,
walks that reference's §8 ladder with them, a file that is a link or that it cannot read or write giving way to the
next and each file written once, and writes the cost checkpoint under ~/.claude/ in every tier, through the tail
module's _write_local, then deletes the deferred file; a deferred file that is not §13.1's record list is left as it
stands, and claims nothing. tail cost-defer writes that record, for one of the two commands that defer, appending it
to the deferred file through _write_local and never writing over a file that is not the record list. tail skip-cost is
run-flags' skip-cost: session-cost.py --advance-only advances the checkpoint, writing it itself, and the deferred
records are dropped, one line printed for each (one for a file that is not the record list), and the file deleted where
it can be -- a record list it cannot delete being the error; it writes nothing into the specs repository. tail
cost-relocate moves the pending cost files the user chose into the PRD directory's cost files, by cost-emission §9,
each file deleted once its entries stand there; it records no member. tail resume is session-hygiene §1's Location for
the resume pointer, its input the pointer's whole text, which the run composed: it is written, redacted by
redact_text over the whole body, with a final line end where it has none, to a new file of the run's own,
<PRD-dir>/dev-workflows/resume/<stamp>-<id8>.md -- the parent PRD's directory for an Epic -- through the tail module's
_write_entry, created and never overwritten, so a name that already stands is a failed write; no other file there is
changed or removed;
and a line diff names every line the redaction changed or removed, by number, in the result; where the run resolved no folder, or the folder is not
a directory there, it writes and prints nothing, and where SPECS_PATH is unset or not writable, or the write fails or
is refused, it prints that reference's could-not-persist line.

<root> is the specs repository's top level (branch-merged and branch-key also accept a directory below it,
where specs-repo-git §3.5 classifies under specs_git: misrooted); the <value> specs-root-check, start, end, tail,
require-on-main, branch-check, locate and handoff take is never checked first, so empty, a file or a subdirectory each reaches
it.
Nothing here but start, end, replay, land, drop-ahead and tail writes the working tree, the index or a ref -- tail only files,
through the tail module's _write_entry -- save handoff-stage, which writes the index (update-index over the declared
paths, and add -f over a declared path an ignore rule hides), handoff-commit, which commits them on HEAD's branch and restores the index, require-on-main --repair, which
makes row C's repair: a local default branch where there is none, the switch onto it and the pull, and branch-check
--switch, which makes §6.2's switch; locate's capped fetch of the branches this clone lacks, and
require-on-main's for a path the default branch does not hold, write only origin's refs, as handoff prepare's fetch of
the default branch does, where the run's start could not fetch; require-on-main records in the run's record that it
asked origin; handoff prepare and handoff answer write the run's
record; handoff act writes the run's record,
ends the protections its moving question's answer names, makes §2.2's switch or cut of the specs checkout, then
§2.3's stage, §2.4's commit, §2.5's push of the branch to origin, and, where nothing is to commit on a branch it cut,
the switch back and branch -d (§2.3); and handoff pr opens §2.6's pull request and writes, outside every repository, the
record of its branch (opened_prs.py). Output is one JSON object on stdout. Exit 0: it ran, whatever it found.
Exit 2: it could not run (usage, not a repository's top level, a ref that does not resolve, an unexpected git failure,
any other exception), printing one "specs-git: not run (...)" line on stderr; the caller reports it
and the run continues. start exits 2 only before its first write: the first of the writes start's docstring
names immediately before it saves its record, or that save. After it, a failure is exit 0 with error set and the
pre.stopped line, the record saved at the stage it reached: where the failure came before that save, in a file of the
run's own, the writes made standing -- and where the disk refuses that save too, started is null, no record of the run
standing. end exits 2 only before its first write to the repository; after it, a failure is exit 0
with error set and the end.stopped line, and the record stays for end --resume. replay exits 2 only before it finds
its record; after it, a failure is exit 0 with error set and the stopped line, and the record stays as it stood; a
replay a signal ended prints nothing and ends by that signal, the record as it stood for the --timed-out call. land
exits 2 only before its first write to a ref of its own: any held ref's write or removal, whatever makes it, the move
or push of the default branch, or the update-ref of HEAD's branch. The remote-tracking ref a capped fetch refreshes,
to verify a refspec landing's journal, is not one, and objects written before it do not count. After it, a failure is
exit 0 with error set, --retry-held printing beside it what it had done; where a move was under way, the held record
keeps its journal entry for end --resume or the next preflight's held stage, which finish it only where its move is
verified. snapshot exits 2 only before it prints. tail exits 2 only before its first write: on a usage error, an
input it cannot read or one its call does not take among them, or a record its attempt could not be saved in; after
it, a failure is exit 0 with error set. require-on-main writes nothing but with --repair: it exits 2 on a usage error
and where no session id is set, and otherwise 0, its row in its JSON; --repair exits 2 only before its first write --
a protection its answer ends, the run's record, or a move -- and after it returns its row, save where a signal ends
the call, as one ends a capped call: a capped pull it ends, or a read a signal recorded meanwhile ends (exit 2, the
signal named). branch-check writes nothing but with --switch: it exits 2 on a usage error, where no session id is
set, and on a git failure, and otherwise 0, its stops in its JSON; --switch exits 2 only before its first write -- a
protection its answer ends, or the switch -- and after it, the record of the switch included (gate_switched, a
refused one named in a line), returns its JSON, save where a signal ends the call. ignored
writes nothing, and reads no record: it exits 2 on a usage error or a git failure, and otherwise 0. locate writes
nothing but its fetch, needs no session id and reads no record but the one --started names: it exits 2 on a usage
error, and before its fetch where no default branch can be named or git fails; past its fetch a read that fails is
named in its line and it exits 0, save where a signal ends the call. handoff exits 2 on a usage error, where no session
id is set, and where the session holds no record of the run (--started naming none, or none given and none of
--command held), each before it reads anything of the repository; prepare exits 0 past its first write -- its fetch
or the record -- a record the disk refuses named in error; act exits 2 on a usage error -- a label holding no answer 1 among them, and a --paths-from or --inputs-from
file it cannot read -- and past its consent check exits 0, a failure before its move its Gate failed row (R-AC), a
record the disk refuses named in error, save where a failure it did not foresee, or a signal outside its push, ends it
past its acted mark; answer exits 2 on a usage error -- a --paths-from file it cannot read among them -- and 0 past
its record's save.
"""

import argparse
import calendar
import contextlib
import datetime
import importlib.util
import json
import math
import os
import posixpath
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import types

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

HERE = os.path.dirname(os.path.abspath(__file__))
SELFTEST_FILE = os.path.join(HERE, "..", "..", "..", "scripts", "selftests", "specs_git_selftest.py")


def _load_session_branch():
    spec = importlib.util.spec_from_file_location("session_branch", os.path.join(HERE, "session-branch.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


try:
    sb = _load_session_branch()
except Exception as e:  # a missing or broken session-branch.py is "not run" on one line, never a traceback
    print("specs-git: not run (session-branch.py could not be loaded: %s)" % " ".join(str(e).split()), file=sys.stderr)
    sys.exit(2)
NotRun = sb.NotRun
_LOADED = {}


def _load_module(name):
    """A sibling module by file name, loaded the first time a subcommand needs it; a failure is NotRun."""
    if name not in _LOADED:
        try:
            spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        except Exception as e:
            raise NotRun("%s could not be loaded: %s" % (name, " ".join(str(e).split())))
        _LOADED[name] = module
    return _LOADED[name]


try:
    adr = _load_module("address")
except NotRun as e:
    print("specs-git: not run (%s)" % e, file=sys.stderr)
    sys.exit(2)


def _flow():
    """The modules the start/end flow subcommands share: (state, lines) — the run's record and every line it
    prints. Part 1's primitives never call it."""
    return _load_module("specs_git_state"), _load_module("specs_git_lines")


def status(root):
    """specs-repo-git §2.1 staging steps 1-2: every path git status reports, sorted into the ARTIFACT
    paths the terminal commit may stage and every OTHER path. Read with -z, whose records are never
    quoted; a rename or copy record carries its original path as a second field, consumed with it --
    and, where the record is a rename (R in either status column: the index's, or the working tree's for
    an intent-to-add file) and that original is OTHER, listed in OTHER too, so G1 names, and its Fix line
    commits, both halves of the user's rename. A session file's path where a symbolic link stands (session-branch.py's
    linked) is OTHER. A transient path (session-branch.py's transient, §2.1 step 1) is in
    neither list. The records are session-branch.py's status_records; unread lists those paths of either list that a
    filter driver applies to and no read could tell were changed, so each stays in its list too."""
    artifact, other, unread = set(), set(), set()
    for r in sb.status_records(root):
        if r.original and "R" in r.xy and not sb.classify(r.original):
            other.add(r.original)  # its removal, staged or in the working tree, is the user's as much as the new path
        if sb.transient(r.path):
            continue  # a tail write's temporary file, left by a process killed part way: in neither list
        (artifact if sb.classify(r.path) and not sb.linked(root, r.path) else other).add(r.path)
        if r.unread:
            unread.add(r.path)
    return {"artifact": sorted(artifact), "other": sorted(other), "unread": sorted(unread)}


def _commit(root, ref):
    """The commit <ref> names, or NotRun where it names none."""
    r = sb.git(root, "rev-parse", "--verify", "--quiet", ref + "^{commit}", check=False)
    if r.returncode != 0:
        raise NotRun("%s does not resolve to a commit" % ref)
    return sb.text(r)


def _patch_id(root, diff):
    """The first field of git patch-id --stable over <diff>, or None for a diff with no patch id."""
    out = sb.text(sb.git(root, "patch-id", "--stable", data=diff))
    return out.split()[0] if out else None


def branch_merged(root, ref, default_ref, landed=None):
    """specs-repo-git §3.5's branch-merged: whether the work on <ref> is on <default_ref>. The first
    of the four tests that holds answers merged, with its number; none holding answers unmerged. <landed>, a _Landed of
    <default_ref>, answers the third for a caller that asks of several branches, by one read for all of them."""
    _commit(root, default_ref)
    _commit(root, ref)
    if sb.git(root, "merge-base", "--is-ancestor", ref, default_ref, check=False).returncode == 0:
        return {"merged": True, "test": 1}
    cherry = sb.text(sb.git(root, "cherry", default_ref, ref)).splitlines()
    merges = sb.text(sb.git(root, "rev-list", "--merges", "%s..%s" % (default_ref, ref)))
    if cherry and all(line.startswith("-") for line in cherry) and not merges:
        return {"merged": True, "test": 2}
    base = sb.text(sb.git(root, "merge-base", ref, default_ref))
    whole = _patch_id(root, sb.git(root, "diff", "--no-renames", base, ref).stdout)
    if whole and (landed or _Landed(root, default_ref)).holds(whole, base):
        return {"merged": True, "test": 3}
    if sb.git(root, "diff", "--quiet", base, ref, check=False).returncode == 1 \
            and _merged_tree(root, default_ref, ref) == sb.text(sb.git(root, "rev-parse", default_ref + "^{tree}")):
        return {"merged": True, "test": 4}
    return {"merged": False, "test": None}


def folder_of(specs, key):
    """(the folder <key> names in the specs tree, its level), by workflows-core:addressing's resolve-key and §4.1; (None, None) where
    that finds none, or more than one, or one that no run may read."""
    if not specs or not os.path.isdir(specs):
        return None, None
    try:
        got = adr.by_key(os.path.abspath(specs), key)
        placed = adr.level(got["path"], got["rel"], got["kind"], got["key"]) if got["status"] == "found" else None
    except OSError:
        return None, None
    return (got["path"], placed) if placed else (None, None)


def names_branch(text, name):
    """Whether the branch <name> stands in <text> whole, origin/ ahead of it or not."""
    return name in text and re.search(r"(?<![\w./-])(?:origin/)?%s(?![\w/-]|\.\w)" % re.escape(name), text) is not None


def branches_named(text):
    """What <text> writes in the form of a branch of the specs repository (phase-handoff §2.2), origin/ ahead of it or not: a path in that
    form too, so a word here says only that something may be a branch."""
    return {m.rstrip(".") for m in re.findall(r"(?<![\w./-])(?:origin/)?((?:%s)/[A-Za-z0-9][\w.-]*)" % "|".join(PREFIXES), text)}


def refs_here(root):
    """The names of the branches this clone holds a ref of, its own or origin's."""
    refs = sb.text(sb.git(root, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes/origin")).splitlines()
    return {ref[len(lead):] for ref in refs for lead in ("refs/heads/", "refs/remotes/origin/") if ref.startswith(lead)}


def merge_subjects(root, default_ref, since):
    """[(its time, its first line)] of the merge commits <default_ref> itself took since <since>, a datetime, one its branches made aside."""
    said = sb.text(sb.git(root, "log", "--first-parent", "--merges", "--since=" + since.isoformat(), "--format=%cI %s", _commit(root, default_ref), "--"))
    return [(when, subject) for when, _, subject in (line.partition(" ") for line in said.splitlines())]


def landed_in(root, default_ref, texts, quick=False):
    """For each of <texts>, {branch: whether its work is on <default_ref>} of the branches of the repository at <root> that it names,
    by branch-merged (specs-repo-git §3.5), or, where <quick>, by its first test alone, one call for all, which can miss a squash. A
    name counts where it is a branch here, origin's or this clone's own, and stands in the text whole; the ref asked is origin's
    where there is one (phase-handoff §2.2 rule 3). It fetches nothing. A branch no test could be made for is left out."""
    def listed(*more):
        return sb.text(sb.git(root, "for-each-ref", *more, "--format=%(refname)", "refs/heads", "refs/remotes/origin")).splitlines()
    refs = {}
    for ref in listed():
        for lead in ("refs/heads/", "refs/remotes/origin/"):  # origin's comes second, and takes the name
            if ref.startswith(lead) and ref != lead + "HEAD":
                refs[ref[len(lead):]] = ref
    refs = {name: ref for name, ref in refs.items() if ref != default_ref and "refs/remotes/" + default_ref != ref and "/" in name}
    holds = set(listed("--merged=" + _commit(root, default_ref))) if quick and refs else set()
    known, landed, out = {}, None, []
    for text in texts:
        named = {}
        for name, ref in refs.items():
            if not names_branch(text, name):
                continue
            if name not in known:
                try:
                    landed = landed or (None if quick else _Landed(root, default_ref))
                    known[name] = ref in holds if quick else branch_merged(root, ref, default_ref, landed)["merged"]
                except NotRun:
                    known[name] = None
            if known[name] is not None:
                named[name] = known[name]
        out.append(named)
    return out


class _Landed:
    """The patch ids (patch-id --stable) of the commits <default_ref> holds since <oldest>, each with its commit, read at the
    first question and once: what branch_merged's third test looks through. A branch looks only at those after its own
    fork: a commit it was cut after is in its history, and its patch there says nothing of the branch's own work. With no
    <oldest>, and for a fork <oldest> is no ancestor of, the commits since that fork are read, and kept for the next
    branch cut there."""

    def __init__(self, root, default_ref, oldest=None):
        self.root, self.ref, self.oldest, self.read = root, default_ref, oldest, {}

    def _since(self, base):
        if base not in self.read:
            r = sb.git(self.root, "log", "-p", "--format=%H", "--no-renames", "--no-merges", "%s..%s" % (base, self.ref))
            self.read[base] = {}
            for line in sb.text(sb.git(self.root, "patch-id", "--stable", data=r.stdout)).splitlines():
                patch, _, commit = line.partition(" ")
                self.read[base].setdefault(patch, []).append(commit)
        return self.read[base]

    def holds(self, patch, base):
        """Whether a commit of <default_ref>'s that <base> does not hold has the patch id <patch>."""
        if self.oldest is None or not sb.is_ancestor(self.root, self.oldest, base):
            return patch in self._since(base)
        return any(not sb.is_ancestor(self.root, c, base) for c in self._since(self.oldest).get(patch, ()))


def _merge_tree(root, *args, data=None):
    """git merge-tree --write-tree <args>, its CompletedProcess. The merge's objects go to
    a folder of its own, deleted after it, since a read-only mount can store none, not even one it holds already."""
    objects = os.path.join(root, sb.text(sb.git(root, "rev-parse", "--git-path", "objects")))
    if ":" in objects or objects.startswith('"'):  # git parts the list at each colon, and takes a quoted entry whole
        objects = '"%s"' % objects.replace("\\", "\\\\").replace('"', '\\"')
    also = os.environ.get("GIT_ALTERNATE_OBJECT_DIRECTORIES")
    try:
        with tempfile.TemporaryDirectory(prefix="specs-git-") as scratch:
            return sb.git(root, "merge-tree", "--write-tree", *args, data=data, check=False, env={
                "GIT_OBJECT_DIRECTORY": scratch, "GIT_ALTERNATE_OBJECT_DIRECTORIES": objects + (":" + also if also else "")})
    except OSError as e:
        raise NotRun("no temporary folder for a merge: %s" % (e.strerror or e))


def _merged_tree(root, ours, theirs):
    """The tree merging <theirs> into <ours> gives, or None where they conflict and on a git whose merge-tree has no
    --write-tree (before 2.38). NotRun where git compared nothing: that never reads as unmerged."""
    r = _merge_tree(root, ours, theirs)
    first = sb.text(r).splitlines()[:1]
    if r.returncode in (0, 1) and first and re.fullmatch("[0-9a-f]{40,64}", first[0]):
        return first[0] if r.returncode == 0 else None
    if b"--write-tree" in r.stderr or r.returncode == 129:  # taken for a revision, or for no option
        return None
    raise NotRun("git merge-tree: %s%s" % (sb.quoted(r) or "exit %d" % r.returncode, sb.fetch_note(root, ("merge-tree",), r)))


# specs-repo-git §2.2's plugin-branch prefixes, in its order; the selftest fails where they differ.
PREFIXES = ("idea", "prd", "ard", "spec", "epics", "design", "ready", "brd", "frames", "kb", "conformance")


def branch_key(branch, keys):
    """specs-repo-git §3.5's branch-key: the key in the run's own set <keys> the branch was named for.
    Resolved against the keys the run already holds, never read out of the name: a key K is a
    candidate where the rest of the name, past its prefix, is K or begins K- or K_; the longest wins. A name outside
    §3.2's safe class is never a plugin branch, whatever its prefix: the plugin makes none, and every later step that
    named it would run what it holds -- so no settle, delete, advisory or push ever reaches it."""
    prefix, _, rest = branch.partition("/")
    if not _ or prefix not in PREFIXES or not safe_branch(branch):
        return {"plugin_branch": False, "prefix": None, "key": None}
    found = [k for k in keys if rest == k or rest.startswith(k + "-") or rest.startswith(k + "_")]
    return {"plugin_branch": True, "prefix": prefix, "key": max(found, key=len) if found else None}


def _parents(root, sha):
    """How many parents <sha> has: rev-list --parents prints the commit, then each parent."""
    return len(sb.text(sb.git(root, "rev-list", "--parents", "-n", "1", sha)).split()) - 1


def _first_other(root, paths):
    return next((p for p in paths if not sb.classify(p)), None)


def _commit_paths(root, sha):
    return sb.nul_list(sb.git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", "-z", "--root", "--no-renames", sha))


def push_scope(root, branch, session_default_ref=None):
    """specs-repo-git §4 step 5's push-scope: whether every commit a push of <branch> to origin would
    publish is a session-file commit. With <session_default_ref>, §8.4's form for the session branch:
    the default branch counts as published, a merge with exactly two parents passes, and the branch's
    whole change against the default branch must name session files only."""
    _commit(root, "refs/heads/" + branch)
    remote = "refs/remotes/origin/" + branch
    base = remote if sb.git(root, "show-ref", "--verify", "-q", remote, check=False).returncode == 0 else None
    head = "refs/heads/" + branch
    if session_default_ref is None:
        commits, bad = sb.push_scope(root, head, base or "--remotes=origin")
        failed = None
        if bad:
            if _parents(root, bad) == 1:
                failed = {"sha": bad, "reason": "paths", "path": _first_other(root, _commit_paths(root, bad))}
            else:
                failed = {"sha": bad, "reason": "merge", "path": None}
        return {"base": base, "commits": commits, "in_scope": failed is None, "failed": failed}
    _commit(root, session_default_ref)
    nots = [base, session_default_ref] if base else ["--remotes=origin"]
    commits = sb.text(sb.git(root, "rev-list", "--reverse", head, "--not", *nots)).split()
    failed = None
    for c in commits:
        parents = _parents(root, c)
        if parents == 2:
            continue
        paths = _commit_paths(root, c)
        if parents != 1:
            failed = {"sha": c, "reason": "merge", "path": None}
        elif not paths or _first_other(root, paths) is not None:
            failed = {"sha": c, "reason": "paths", "path": _first_other(root, paths)}
        if failed:
            break
    if failed is None:
        whole = sb.nul_list(sb.git(root, "diff", "--name-only", "-z", "--no-renames", "%s...%s" % (session_default_ref, head)))
        other = _first_other(root, whole)
        if other is not None:
            merge = sb.text(sb.git(root, "rev-list", "--merges", "-n", "1", head)) or None
            failed = {"sha": merge, "reason": "branch-path", "path": other}
    return {"base": base, "commits": commits, "in_scope": failed is None, "failed": failed}


def _declared(paths, files=(), unread=None, root=None):
    """The paths a caller hands over: each of <paths> (--path), then each NUL-terminated entry of each of <files>
    (--paths-from), in that order, each once; an empty entry is no path. A file that cannot be read is NotRun -- or,
    where <unread> is a list, appended to it as (file, reason) and passed over, as end's --declined-from is. With <root>,
    each as git there spells it (session-branch.py's as_git), for a call that holds them against the paths git prints."""
    out = []
    for p in paths:
        if p and p not in out:
            out.append(p)
    for f in files:
        try:
            with open(f, "rb") as fh:
                data = fh.read()
        except OSError as e:
            if unread is None:
                raise NotRun("cannot read %s: %s" % (f, e.strerror or e.__class__.__name__))
            unread.append((f, e.strerror or e.__class__.__name__))
            continue
        for raw in data.split(b"\0"):
            p = raw.decode("utf-8", "surrogateescape")
            if p and p not in out:
                out.append(p)
    return list(dict.fromkeys(sb.as_git(root, out)))


def _hidden_rules(root, paths):
    """specs_git_handoff.ignored's read over <paths>, for handoff_stage's step 4: {path: <source>:<line>:<pattern>} for
    each an ignore rule hides. The module is loaded only here, where a declared path is otherwise unaccounted for, so
    a copy of this script without it still stages; where it cannot be loaded, or its read fails, no rule is read and
    each such path stays unaccounted, as before step 4 staged one (phase-handoff §2.3)."""
    try:
        return _load_module("specs_git_handoff").ignored(_handoff_host(), root, paths)
    except NotRun:
        return {}


def refuse_links(root, declared):
    """NotRun where one of <declared>, a path inside the repository, is reached through a symbolic link here
    (session-branch.py's link_on): git would commit the link, or nothing, and never the document. A link HEAD holds just as it
    stands is passed over: nothing of it is staged, it is unaccounted for, and it keeps nothing else from being handed off."""
    for p in declared:
        at = None if _outside(p) else sb.link_on(root, posixpath.normpath(p))
        if at is not None:
            held = sb._tree_entries(root, "HEAD", [at]).get(at) if sb.rev(root, "HEAD") else None
            if held and held[0] == "120000" and held[1] == sb.worktree_blob(root, at):
                continue
            shown = _flow()[1].shown_path
            raise NotRun("%s is a symbolic link, and git keeps a link and never what it points to, so %s is not handed off: "
                         "put the file or the folder itself in the link's place" % (shown(at), shown(p)))


def handoff_stage(root, declared, hidden=None, only_look=False):
    """phase-handoff §2.3 steps 1-4 over <declared>: status -z with every untracked file, each record's path classified
    against the declared paths (a rename's or copy's original consumed with its record, as status() does), the
    declared paths it reports staged with update-index --add --remove --replace, each path passed literally after --,
    which takes a path whose removal is already staged as nothing to do, where add -A refused it, and stages a folder
    become a file and a file become a folder, and every other declared path accounted for only where HEAD holds it as
    a blob (a tree read, _tree_entries, of a path inside the repository, made before anything is staged, so that a tree
    a partial clone lacks is NotRun, never absence) -- save one an ignore rule hides [M7]: the rules of those left, inside the repository, read by
    <hidden>(root, paths) ({path: rule}; _hidden_rules where None), each path a rule hides staged with add -f by
    :(literal) pathspec, in one call after update-index. staged: what update-index was given, then what add -f staged;
    unaccounted: the declared paths neither staged, nor on HEAD as a blob, nor hidden by a rule -- one nothing wrote, a
    directory, an absolute path, a glob; unreadable: each record that is not two status bytes and a space, as it
    stands; ignored: {path, rule} for each declared path a rule hides; ignored_error: add -f's first line where it
    refused, none of those then staged; error: update-index's first line where it failed, nothing then staged. NotRun,
    nothing staged, where a declared path is reached through a symbolic link (refuse_links), and where a merge, a revert, a
    cherry-pick or a rebase stands unfinished in the checkout (sb.IN_PROGRESS's marks), or a declared path is unmerged. With
    <only_look> nothing is staged: staged and ignored are what a call without it would stage and find hidden."""
    if not declared:
        raise NotRun("usage: handoff-stage needs at least one --path or --paths-from entry")
    refuse_links(root, declared)
    held = next((shown for shown, full in sb.git_paths(root, *sb.IN_PROGRESS) if os.path.lexists(full)), None)
    if held:  # the commit would take the user's merge in, or end their revert; an unmerged file alone is in no way of it
        raise NotRun("a merge, a revert, a cherry-pick or a rebase is not finished in the specs repository, as %s shows, so "
                     "nothing was staged there: finish it or abort it first" % _flow()[1].shown_path(held))
    unmerged = {x.split("\t", 1)[1] for x in sb.nul_list(sb.git(root, "ls-files", "-u", "-z"))} & {
        posixpath.normpath(p) for p in declared}
    if unmerged:  # staging it would settle the conflict as it stands, its marks in the document
        raise NotRun("%s holds a conflict that is not settled, so nothing was staged: settle it first"
                     % _flow()[1].shown_path(min(unmerged)))
    records = sb.status_records(root)
    reported, unreadable = {r.path for r in records if not r.bad}, [r.raw for r in records if r.bad]
    staged = [p for p in declared if p in reported]
    left = [p for p in declared if p not in reported]
    stood = [p for p in staged if p in {r.path for r in records if r.xy[1:] != "D" and r.xy != "D "}]
    if not only_look:  # one whose removal is staged was removed by somebody
        stood += _back(root, [r.path for r in records if r.path in staged and r.xy[1:] == "D"])
    held = set()
    if left and sb.rev(root, "HEAD") is not None:  # an unborn HEAD holds nothing
        for p in left:
            norm = posixpath.normpath(p)
            if not _outside(p) and norm not in reported and sb.link_on(root, norm) is None:  # a change under another spelling
                # stays unaccounted, and so does a link HEAD holds, which is no copy of what was declared
                entry = sb._tree_entries(root, "HEAD", [norm]).get(norm)
                if entry and entry[0] in ("100644", "100755", "120000"):
                    held.add(p)
    left = [p for p in left if p not in held]
    out = {"staged": staged, "unaccounted": [], "unreadable": unreadable, "ignored": [], "ignored_error": None,
           "error": None}
    if staged and not only_look:
        r = _stage(root, staged, stood)
        if r.returncode != 0:
            return dict(out, staged=[], error=_first_line(r, error=True))
    inside = [p for p in left if not _outside(p)]
    rules = (hidden or _hidden_rules)(root, inside) if inside else {}
    forced = [p for p in inside if rules.get(p)]
    if forced:  # §2.3 step 4: a deliverable an ignore rule hides is the run's to hand off all the same [M7]
        r = None if only_look else sb.git(root, "add", "-f", "--", *_literal(forced), check=False)
        out["ignored"] = [{"path": p, "rule": rules[p]} for p in forced]
        if r is None or r.returncode == 0:
            out["staged"] = staged + forced
        else:
            out["ignored_error"] = _first_line(r, error=True)
    out["unaccounted"] = [p for p in left if p not in forced]
    return out


def _outside(path):
    """Whether <path>, as a caller declares it, names something outside the repository: absolute, or climbing out."""
    norm = posixpath.normpath(path)
    return path.startswith("/") or norm == ".." or norm.startswith("../")


def _folder(root, path):
    """Whether the working tree at <root> holds <path> as a folder (no link): a file that became one, whose staged removal
    a commit by pathspec carries with the files under it, and which a pathspec naming it would make the commit read as a
    repository of its own and refuse."""
    full = os.path.join(os.fsencode(root), os.fsencode(path))
    return os.path.isdir(full) and not os.path.islink(full)


class _Look:
    """The one way a text a handoff publishes is looked through for passwords and tokens, by published_text.py, right before
    it leaves (phase-handoff §2.7): a net under feedback-emission §1.2, and in no case a reason not to publish. No line and no
    error holds a value."""
    WHAT = ("message", "title", "pull-request", "draft")  # hand.look.not-run's alternatives, in their order

    @staticmethod
    def through(text):
        """(<text> without what looks like a secret, {kind: how many}, None); where it could not look (<text>, {}, why)."""
        try:
            net = _load_module("published_text")
        except NotRun:
            return text, {}, ""
        try:
            return (*net.take_out(text), None)
        except net.CouldNotLook as e:
            return text, {}, str(e)

    @classmethod
    def name(cls, path):
        """<path> as a line may name it: what looks like a secret in the name itself, a folder's in it too, left out, so that what
        is around it still says which file is meant."""
        return cls.through(path)[0]

    @classmethod
    def line(cls, what, found, why=None):
        """The person's line for what through() gave of the text <what> names, or None where it found nothing."""
        if why is None and not found:
            return None
        lines = _flow()[1]
        if why == "":
            return lines.fill("hand.look.not-run", {lines.placeholder("hand.look.not-run", "<the commit"): cls.WHAT.index(what)})
        net = _load_module("published_text")
        return net.not_said(what, why) if why else net.said(what, found)


def staged_entries(root, paths):
    """{path: (mode, object id), or None for one removed} as the index holds it, for each of <paths> whose entry is not HEAD's:
    what a commit of them carries. A path is one whole, so a directory matches nothing under it, and one the working tree holds
    as a folder (_folder) is none: its staged removal the files under it carry."""
    before = sb.both_sides(sb.git(root, "diff", "--cached", *sb.RAW))
    return {p: before[p][1] for p in paths if p in before and not _folder(root, p)}


@contextlib.contextmanager
def index_of(root, entries):
    """An index of its own, for a `with`: HEAD's tree with <entries> (staged_entries') in it and nothing else, which is what a
    commit of them would hold, for a look through what it adds; made of a copy of the one here, which knows the files that have
    not changed."""
    index = sb.git_paths(root, "index")[0][1]
    with tempfile.TemporaryDirectory(prefix="specs-git-") as td:
        scratch = os.path.join(td, "index")
        if os.path.exists(index):
            shutil.copy2(index, scratch)
        alone = {"env": {"GIT_INDEX_FILE": scratch}, "settings": sb._WHOLE_INDEX}
        sb.git(root, "read-tree", *(["--reset", "-i", "HEAD"] if sb.rev(root, "HEAD") else ["--empty"]), **alone)
        lines = ["%s %s\t%s" % (*(e or ("0", sb.ZERO)), p) for p, e in sorted(entries.items(), key=lambda x: x[1] is not None)]
        sb.git(root, "update-index", "--add", "--replace", "-z", "--index-info", **alone,
               data="".join(x + "\0" for x in lines).encode("utf-8", "surrogateescape"))
        yield scratch


def _made_on(root, before):
    """The commit a call has just made on <before>, HEAD's commit until then or None, and whether HEAD still is that one: a hook, or
    somebody, can have made another on top of it since."""
    head = sb.rev(root, "HEAD")
    if sb.rev(root, head + "^") == before:
        return head, True
    return sb.text(sb.git(root, "rev-list", "--first-parent", *(["^" + before] if before else []), "HEAD")).split("\n")[-1], False


def _astray(root, entries, sha):
    """{path: its entry there, None for none} for each of <entries>, what a commit of ours was to hold at each path, of which <sha>,
    just made by pathspec, carries another version, and git had read another one: a commit by pathspec reads the files anew, so
    what somebody saved after they were staged and looked through goes into it. Where git read what was handed over, as the index
    says, which then has it, the other version is a hook's, or a filter's that never makes the same one twice."""
    made, read = _entries_of(root, sha, entries), _index_entries(root, entries)
    return {p: made[p] for p, e in entries.items() if made[p] != e and read[p] != e}


def _entries_of(root, sha, paths):
    """{path: (mode, object id) of the file the commit <sha> holds there, None for none}."""
    held = sb._tree_entries(root, sha, sorted(paths))
    return {p: held[p] if p in held and held[p][0] != "040000" else None for p in paths}


def _take_back(root, before, sha, last, why="a file was saved after it was looked through"):
    """Whether <sha>, the commit that this call has just made on <before> and nobody has seen, is off HEAD's branch, the index and
    the files as they stand. Where another commit stands on it (<last> False), or git, or a hook, does not let the branch go
    back, it stays, kept from every push until it has been looked through (sb.keep_from_push)."""
    r = last and sb.git(root, "update-ref", "-m", "commit taken back: " + why,
                        *(["HEAD", before] if before else ["-d", "HEAD"]), sha, check=False)
    if r and r.returncode == 0:
        return True
    sb.keep_from_push(root, sha)
    return False


GONE = "a file was gone for a moment as git read it"  # _take_back's other reason
AWAY = .5  # how many seconds a file that is gone as a run reads it for a commit is looked for again


def _there(root, path):
    """Whether a file, or a link, stands at <path>, with nothing but folders on the way to it."""
    stood = sb._stands(root, path)
    try:
        return stood is not None and not isinstance(stood, int) and sb._folder_link(root, path) is None
    except OSError:  # a folder that cannot be looked into
        return False


def _back(root, paths):
    """Those of <paths> that stand (_there), once each of them does, or AWAY seconds have gone by: an editor's own save can have a
    file gone for a moment, and a commit made then takes it for removed."""
    until = time.monotonic() + AWAY
    while True:
        there = [p for p in paths if _there(root, p)]
        if len(there) == len(paths) or time.monotonic() >= until:
            return there
        time.sleep(.01)


def _stage(root, paths, stood):
    """The call that stages <paths>, each passed literally, removals among them: update-index, made again for those of <stood>, the
    paths a file was seen at in this call, that it found gone and that stand again (_back). Its CompletedProcess."""
    for more in range(sb.TRIES - 1, -1, -1):
        r = sb.git(root, "update-index", "--add", "--remove", "--replace", "--", *paths, check=False)
        gone = [p for p, e in _index_entries(root, stood).items() if e is None] if more and r.returncode == 0 else []
        paths = _back(root, gone) if gone else []
        if not paths:
            return r


def _came_back(root, handed, sha):
    """Those of <handed>, {path: its entry in the index ahead of the commit <sha>}, that <sha>, just made of them by pathspec, has
    as removed though they stand: git, which reads the files anew, found them gone for a moment (_back), or they were gone as
    they were staged. One that a hook took out of the commit git had read, as the index says, and it is not named."""
    made, read = _entries_of(root, sha, handed), _index_entries(root, handed)
    gone = [p for p in handed if made[p] is None and read[p] is None]
    return _back(root, [p for p in gone if handed[p] is not None or _there(root, p)]) if gone else []


def handoff_commit(root, declared, message_file, entries=None, passes=None):
    """phase-handoff §2.4's commit, by pathspec, never the index: the paths §2.3 staged (step 3, and step 4's add -f)
    that git still lists as staged -- each declared path equal, whole, to a path the index lists as staged, so a declared directory matches
    nothing under it and a path outside the repository reaches no command, save one the working tree holds as a folder
    (_folder), whose staged removal the files under it carry -- committed by :(literal) pathspec with the
    message read from <message_file> (-F), what looks like a password taken out of it first (_Look), the file left as it is,
    then the index restore specs-repo-git §4 step 4 gives (_after_commit). With <entries>, staged_entries' map that the caller has
    had looked through, a commit that git made of files saved since (_astray) is taken back, and <passes>, given the entries that
    commit has, says whether nothing is to be found in them: it is put back then, and stays off otherwise.
    A commit that has a document as removed which was gone for a moment only (_came_back) is made again with it, sb.TRIES times
    in all: in its place, or, where git does not let the branch go back, on top of it, both under the one message.
    status: committed, nothing, unlooked (taken back, the paths staged), or failed with git's or the hook's first line; left_out,
    on a commit, the person's line for what was taken out of its message, or for a message that could not be looked through."""
    if not declared:
        raise NotRun("usage: handoff-commit needs at least one --path or --paths-from entry")
    if not os.path.isfile(message_file):
        raise NotRun("usage: --message-file names no file: %s" % message_file)
    out = {"status": "nothing", "sha": None, "paths": [], "hook_paths": [], "error": None, "left_out": []}
    before = sb.both_sides(sb.git(root, "diff", "--cached", *sb.RAW))
    listed = [p for p in declared if p in before and not _folder(root, p)] if entries is None else list(entries)
    if not listed:
        return out
    try:
        with open(message_file, "rb") as fh:
            given = fh.read().decode("utf-8", "surrogateescape")
    except OSError as e:
        raise NotRun("the commit message's file cannot be read: %s" % type(e).__name__)
    message, found, why = _Look.through(given)
    asis = message == given  # git reads the run's file then, as ever
    earlier = []
    for more in range(sb.TRIES - 1, -1, -1):
        on = sb.rev(root, "HEAD")
        r = sb.git(root, "commit", "-q", "-F", message_file if asis else "-", "--", *_literal(listed), check=False,
                   data=None if asis else message.encode("utf-8", "surrogateescape"))
        if r.returncode != 0:
            return dict(out, status="failed", error=_first_line(r))
        sha, last = _made_on(root, on)
        again = more and _came_back(root, {p: entries[p] if entries is not None else before[p][1] for p in listed}, sha)
        if not again:
            break
        if not _take_back(root, on, sha, last, GONE):  # it stands, so the index follows it, a file a hook added to it too
            earlier += _carries(root, sha)
            _after_commit(root, listed, before)
        r = _stage(root, again, again)
        if r.returncode != 0:
            return dict(out, status="failed", error=_first_line(r, error=True))
        now = staged_entries(root, declared)
        if entries is not None and not passes(now):
            return dict(out, status="unlooked")
        entries, before = now if entries is not None else None, sb.both_sides(sb.git(root, "diff", "--cached", *sb.RAW))
        listed = list(now)
        if not listed:
            return dict(out, status="nothing")
    if entries is not None:
        others = [p for p in declared if p not in entries]
        due = {**(_entries_of(root, on, others) if on else dict.fromkeys(others)), **entries}
    if entries is not None and _astray(root, due, sha) and _take_back(root, on, sha, last):
        if not passes(_entries_of(root, sha, due)):
            return dict(out, status="unlooked")
        sb.git(root, "update-ref", "-m", "commit: looked through", "HEAD", sha, on or "")
    line, done = _Look.line("message", found, why), _after_commit(root, listed, before)
    earlier += [] if last else _carries(root, sha)  # else <done> has the paths of the commit that a hook, or somebody, made on top
    done["paths"] += [p for p in dict.fromkeys(earlier) if p not in done["paths"]]
    return dict(out, status="committed", left_out=[line] if line else [], **done)


def _carries(root, sha):
    """The paths the commit <sha> changes."""
    return list(sb.both_sides(sb.git(root, "diff-tree", "--no-commit-id", "-r", "--root", *sb.RAW, sha)))


def _after_commit(root, listed, before):
    """What git has just committed of <listed>, its pathspecs: {sha, paths, those of them a hook put there}; and the index
    brought into step with it (_into_step). <before> is sb.both_sides of what was staged ahead of it.
    git makes such a commit in an index of its own, which is the one a hook changes, and holds the real index's lock until
    it is done; the real one then has, of each of <listed>, what the working copy held as git began, and of every other path
    what it had. So an entry that is not the new HEAD's is the commit's own leftover only where a hook, or a filter that never
    makes the same version twice, made the commit carry something else than was handed to it, and where the entry is still
    what was handed over. Any other is somebody's, staged since, by a post-commit hook say, and stays; so does what somebody
    had staged before at a path that <listed> does not name. One of <listed> that the commit lacks is a leftover too where a
    hook put a file in the place of its folder: the index cannot hold both.
    Two cases are not told by that. A file written on after it was staged and before git took it, in a commit that a hook
    changed there too, leaves an entry nobody has seen. It is taken for the leftover, unless the file holds that very
    version now, as after a git add; so what somebody stages of that file in these few calls is undone where the file is
    not as they staged it. And for a file as new as the index git runs its filter again, for the real index too: where that
    one never makes the same version twice, the entry reads as somebody's and stays."""
    sha = sb.text(sb.git(root, "rev-parse", "HEAD"))
    made = sb.both_sides(sb.git(root, "diff-tree", "--no-commit-id", "-r", "--root", *sb.RAW, sha))
    now, named, left = sb.both_sides(sb.git(root, "diff", "--cached", *sb.RAW)), set(listed), {}

    def added_since(p, held):
        """Whether <p> stands as its entry has it, as after a git add; not where no folder leads to it any more."""
        try:
            return _copy_is(root, p, held and held[1])
        except NotRun:  # a file or a link on the way
            return False

    def note(p, was, new):
        """<p>'s entry into <left>, where it is the commit's leftover."""
        handed, held = before[p][1] if p in before else was, now[p][1]
        if held == handed or p in named and new != handed and not added_since(p, held):
            left[p] = held
    for p, (was, new) in made.items():
        if p not in now or p in before and p not in named:
            continue
        note(p, was, new)
    added = [p for p in left if left[p] is None]
    for p in listed:
        if p in now and p not in made and any(p.startswith(a + "/") for a in added):
            note(p, None, None)
    _into_step(root, left)
    return {"sha": sha, "paths": list(made), "hook_paths": [p for p in made if p not in named]}


# The object id of an empty file, by SHA-1 and by SHA-256, which `ls-files -s` shows for an entry of git add -N, one that
# holds the name alone.
EMPTY = ("e69de29bb2d1d6434b8b29ae775ad8c2e48c5391", "473a0f4c3be8a93681a267e3b1e9a7dcda1185436fe141f7749120a303721813")
LOCK_WAIT = 3  # how many seconds _into_step waits in all for an index.lock to go


def _lock_stood(e):
    """Whether the git call that <e> is about failed at the index's lock: git's words name the file, in any language."""
    r = getattr(e, "result", None)
    return r is not None and b"index.lock" in r.stderr


def _into_step(root, held):
    """The index entries at the paths of <held>, {path: (mode, object id) as read there, None for none}, brought to HEAD's,
    but each only while the index still holds what was read: whatever somebody stages meanwhile stays. One read-tree does
    it, from the tree that has those entries to HEAD's: it takes the index's lock before it reads the index, leaves every
    entry in which the two trees agree, and writes nothing where one of the others is neither tree's. Then what has changed
    is left out and the rest tried again, sb.TRIES times in all, and after that left as it is. Where somebody else has the
    lock, a git add still running say, it is waited for, LOCK_WAIT seconds in all, and tried again. A lock that stands
    longer, as one that a killed git left does, leaves the entries as they are, without a word, since the commit is made:
    a session file's comes into step as the next run stages it, a file's that a hook added stays as a removal that is
    staged. What is left of <held> is then returned, and else None. Where nothing has changed and no lock stood, git
    refused for another reason, for an unmerged path or a tree that a partial clone lacks, say, and `restore --staged`
    does it, which asks nobody: what is staged in that very moment is undone.
    Otherwise than that command, read-tree keeps a skip-worktree mark, and an entry of somebody's in whose folder's place HEAD
    has a file, so that HEAD's shows as removed (one in whose own place HEAD has a folder goes, with either command); and it
    drops git's record of the conflicts that were resolved, from which `git checkout -m` makes one again."""
    tries, until = 0, None
    while held and tries < sb.TRIES:
        locked = False
        try:
            head = _tree(root, "HEAD")
            read = sb.tree_with(root, head, ["%s %s\t%s" % (*(e or ("0", sb.ZERO)), p) for p, e in held.items()])
            sb.git(root, "read-tree", "-m", "-i", read, head)
            return
        except NotRun as e:
            locked = _lock_stood(e)
        now = _index_entries(root, held)
        still = {p: now[p] for p, e in held.items() if now[p] == e or e is None and now[p][1] in EMPTY}
        if still == held and not locked:
            try:
                sb.git(root, "restore", "--staged", "--", *_literal(held))
                return
            except NotRun as e:
                if not _lock_stood(e):
                    raise
                locked = True
        held = still
        if not locked:
            tries += 1
            continue
        until = until or time.monotonic() + LOCK_WAIT
        if time.monotonic() >= until:
            return held
        time.sleep(.05)


def handoff_diff(root, declared, base, fork=False):
    """git diff --quiet over <declared> by :(literal) pathspec: <base> against the working tree, or, with <fork>,
    <base>...HEAD -- what HEAD's branch changed since it forked from <base>. differ: with <fork>, true where git exits
    1, false where it exits 0; without, true where the comparison names a path. A git failure is NotRun. paths: the
    declared paths the diff names, the first of which phase-handoff §4.1's stacked clause names -- with <fork>,
    --name-only -z; without, session-branch.py's changed_paths, whose unread lists those of them a filter driver
    applies to and no read could tell were changed, each counting as differing; with <fork>, unread is empty.
    ignored: each declared path outside the repository --
    absolute, or climbing out with .. -- which no diff can take and which §2.3 step 4 names as unaccounted; where
    every path is one, the diff runs over none and nothing differs."""
    if not declared:
        raise NotRun("usage: handoff-diff needs at least one --path or --paths-from entry")
    _commit(root, base)
    inside, ignored = [], []
    for p in declared:
        norm = posixpath.normpath(p)
        (ignored if p.startswith("/") or norm == ".." or norm.startswith("../") else inside).append(p)
    if not inside:
        return {"differ": False, "paths": [], "ignored": ignored, "unread": []}
    if not fork:
        try:
            named, unread = sb.changed_paths(root, base, _literal(inside))
        except NotRun as e:
            r = getattr(e, "result", None)
            raise NotRun("git diff: %s%s" % (_first_line(r), sb.fetch_note(root, ("diff",), r))) if r is not None else e
        return {"differ": bool(named), "paths": named, "ignored": ignored, "unread": unread}
    rng = base + "...HEAD"
    r = sb.git(root, "diff", "--quiet", rng, "--", *_literal(inside), check=False)
    if r.returncode not in (0, 1):
        raise NotRun("git diff: %s%s" % (_first_line(r), sb.fetch_note(root, ("diff",), r)))
    named = sb.nul_list(sb.git(root, "diff", "--name-only", "-z", "--no-renames", rng, "--", *_literal(inside)))
    return {"differ": r.returncode == 1, "paths": named, "ignored": ignored, "unread": []}


def declined(command, paths, started=None):
    """The paths the run's user declined to stage, appended (unique, in order: state.add_declined) to the record of this
    session and <command> -- the one <started> names (state.find; specs-repo-git §7's declined --started), else
    <command>.json; a record the command's start never made is created there, marked as not started by the script,
    its started <started> where given (a derived path, P35). A record load() returns None for (another version, or
    unparsable) is overwritten and reported created: it serves no later call."""
    state, _ = _flow()
    if not paths:
        raise NotRun("usage: declined needs at least one --path or --paths-from entry")
    if not state.COMMAND_RE.fullmatch(command):
        raise NotRun("usage: --command is /<name>, got %s" % command)
    session = state.session_id()
    at = _record_at(state, session, command, started)
    rec = state.load(session, command, at=at)
    found = rec is not None
    if rec is None:
        rec = state.new(command, session=session, started_by_script=False)
        if started is not None:
            rec["started"] = started
    added = state.add_declined(rec, paths)  # the rule handoff answer records a decline by too
    state.save(session, command, rec, at=at)
    return {"recorded": added, "record": "found" if found else "created"}


_SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*://")
# The userinfo: the text through the last @ before the first / (greedy), so a password holding an @ leaves no part
# of itself in the host.
_USER = re.compile(r"^[^/]*@")
# A label: letters, digits, dots, underscores and hyphens -- an unresolved ssh Host alias such as gh_work, which is
# no DNS name.
_LABEL = re.compile(r"[A-Za-z0-9._-]+\Z", re.ASCII)


def _local_url(url):
    """Whether remote URL <url> is a local path, which carries no credential: a file:// URL, or one with no scheme
    that starts with /, ./ or ../, or holds no : at all."""
    return url.startswith(("file://", "/", "./", "../")) or (not _SCHEME.match(url) and ":" not in url)


def owner_repo(url, resolve_alias=True, ssh_config=None):
    """phase-handoff §2.6.1's owner-repo: the [HOST/]OWNER/REPO a gh -R call names, from a remote URL.
    The host is kept save github.com; a non-http(s) host other than github.com is resolved through
    ssh -G first, its alias's HostName taken (ssh.github.com is github.com) — skipped where
    <resolve_alias> is false, as specs-repo-git §2.1's <docs-repo-slug> requires. A slug that is not
    OWNER/REPO gives owner_repo null; name is the same derivation unvalidated, null only where the
    slug is empty — specs-repo-git §2.1's <docs-repo-slug> source, which a gh-only check must not
    change. A <scheme>:// URL is read up to its first ? or #, since a query can hold a token. Every field is null, so no text of a credential is printed, where the URL, its scheme
    stripped, holds an @ anywhere after its first / -- failing closed, since a userinfo holding a raw
    /, however many, cannot be told from a path by its text, so an @ in a path, as in
    https://host/acme/repo@v2.git, is refused too, as one in a query is -- and where the host, as resolved, is not empty
    and is outside a class: specs-repo-git §3.2's host class (_KEYSCAN_HOST) where the alias is
    resolved, a label (_LABEL) where it is not. A local path (_local_url) takes neither refusal. Every
    field is null too where the URL holds a line break, which the rule's sed reads line by line.
    <ssh_config> is passed to ssh as -F (the selftest's)."""
    nulls = {"host": None, "slug": None, "name": None, "owner_repo": None}
    if not url or "\n" in url or "\r" in url:
        return nulls
    local = _local_url(url)
    rest = _SCHEME.sub("", url, count=1)
    if not local and "@" in rest.partition("/")[2]:
        return nulls
    if not local and _SCHEME.match(url):  # a query, which can hold a token, is no part of the repository's name
        rest, asked = re.fullmatch(r"([^?#]*)(.*)", rest, re.DOTALL).groups()
        if "@" in asked:  # what stands before it can be a password's own text
            return nulls
    host = re.sub(r"[:/].*$", "", _USER.sub("", rest, count=1), count=1)
    slug = _USER.sub("", rest, count=1)
    slug = re.sub(r"^[^/:]+(:[0-9]+)?[/:]", "", slug, count=1)
    slug = re.sub(r"/+$", "", slug, count=1)
    slug = re.sub(r"\.git$", "", slug, count=1)
    if resolve_alias and not url.startswith(("http://", "https://")) and host != "github.com" \
            and re.match(r"^[A-Za-z0-9]", host) and shutil.which("ssh"):
        cmd = ["ssh"] + (["-F", ssh_config] if ssh_config else []) + ["-G", host]
        try:
            out = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10).stdout
        except (OSError, subprocess.TimeoutExpired):
            out = b""
        real = next((line.split()[1] for line in out.decode("utf-8", "replace").splitlines()
                     if len(line.split()) > 1 and line.split()[0] == "hostname"), "")
        if real == "ssh.github.com":
            host = "github.com"
        elif real:
            host = real
    if not local and host and not (_KEYSCAN_HOST if resolve_alias else _LABEL).match(host):
        return nulls
    value = slug if host == "github.com" else "%s/%s" % (host, slug)
    # The URL itself is never returned: a remote can carry a credential in its userinfo, which
    # the host and slug expressions strip and an echoed URL would print into the transcript.
    return {"host": host, "slug": slug, "name": value if slug else None,
            "owner_repo": value if re.match(r"^[^/]+/[^/]+$", slug) else None}


def owner_repo_of(repo, resolve_alias=True):
    """owner_repo over <repo>'s origin remote; nulls where it has none."""
    sb.git(repo, "rev-parse", "--git-dir")
    r = sb.git(repo, "remote", "get-url", "origin", check=False)
    return owner_repo(sb.text(r) if r.returncode == 0 else None, resolve_alias)


# ssh's own message where it cannot match a host's key to known_hosts -- a key it holds none of, or one other than the
# key the host presented -- which ssh, not git, prints, and never translates (specs-repo-git §3.2, the host-key line).
HOST_KEY_FAILED = b"Host key verification failed."


def host_key_failed(stderr):
    """Whether a fetch's <stderr> holds ssh's HOST_KEY_FAILED as a line of its own, the whitespace around it, a
    carriage return included, aside: never where another line quotes it, as a git:// server's remote error can."""
    return any(line.strip() == HOST_KEY_FAILED for line in (stderr or b"").splitlines())
# specs-repo-git §3.2's host class: DNS labels of letters, digits and inner hyphens, joined by dots, 253 at most.
_KEYSCAN_HOST = re.compile(r"(?=.{1,253}\Z)[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
                           r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*\Z", re.ASCII)
# git's <transport>::<address> form, which hands the address to a remote helper: a letter or digit, then letters,
# digits, + . and -, then "::", as git's transport_get reads it (is_urlschemechar). Its first word is a transport,
# never a host.
_TRANSPORT = re.compile(r"[A-Za-z0-9][A-Za-z0-9+.-]*::", re.ASCII)


def keyscan_target(url, ssh_config=None):
    """specs-repo-git §3.2's host and port for the host-key line, from origin's URL <url>: {host, port}, both null
    where no host can be named. The host is the authority's text after its last @ -- from a <scheme>:// URL the text
    between :// and the next /, a :<port> split off; from an scp-like [<user>@]<host>:<path> URL the text before its
    first : -- then, where it is in the class, the hostname ssh -G prints for it (a Host alias's HostName; ssh -G
    connects to nothing), which must be in the class too; the port is the URL's, else ssh -G's, null where it is 22.
    A <transport>::<address> URL names no host (_TRANSPORT). Nothing before the last @ -- a user, a password, a
    token -- is ever returned. <ssh_config> is passed to ssh as -F (the selftest's)."""
    none = {"host": None, "port": None}
    if not url or _TRANSPORT.match(url):
        return none
    host, port = None, None
    if _SCHEME.match(url):
        hostport = _SCHEME.sub("", url, count=1).split("/", 1)[0].rpartition("@")[2]
        name, colon, digits = hostport.rpartition(":")
        if not colon:
            host = hostport
        elif re.fullmatch(r"[0-9]{1,5}", digits, re.ASCII) and 0 < int(digits) < 65536:
            host, port = name, int(digits)
    elif ":" in url and "/" not in url.split(":", 1)[0]:
        host = url.split(":", 1)[0].rpartition("@")[2]
    if not host or not _KEYSCAN_HOST.match(host):
        return none
    if shutil.which("ssh"):
        cmd = ["ssh"] + (["-F", ssh_config] if ssh_config else []) + ["-G", host]
        try:
            out = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10).stdout
        except (OSError, subprocess.TimeoutExpired):
            out = b""
        conf = {}
        for line in out.decode("utf-8", "replace").splitlines():
            words = line.split()
            if len(words) == 2 and words[0] in ("hostname", "port") and words[0] not in conf:
                conf[words[0]] = words[1]
        host = conf.get("hostname", host)
        if port is None and re.fullmatch(r"[0-9]{1,5}", conf.get("port", ""), re.ASCII) \
                and 0 < int(conf["port"]) < 65536:
            port = int(conf["port"])
    if not _KEYSCAN_HOST.match(host):
        return none
    return {"host": host, "port": None if port == 22 else port}


def redact_url(url):
    """<url>, a remote's URL, with every credential it can carry stripped: the one redaction rule. specs-git.py's
    redact-url prints it; run-folder.py applies it to its identity and dev-workflows' run-state.py to what it keeps and
    prints of origin's URL, each script holding this function byte for byte, as their selftests check. A <scheme>://
    URL loses everything after :// through the last @ it holds: its userinfo, and, failing closed as owner-repo does,
    everything before an @ that follows its first / too, since a userinfo holding a raw / cannot be told from a path by
    its text (https://host/acme/repo@v2.git keeps https://v2.git, and so two repositories whose paths end in the same
    text after an @ give one value, the accepted cost) -- save an ssh:// URL (ASCII case aside) whose one @ follows a
    plain login name, letters, digits, ., _ and -, which keeps it, as an scp-like URL keeps its user, and a file:///
    URL, whose authority is empty, kept whole. Everything from its first ? or # goes too, since a query can hold a token
    (?private_token=…), and where an @ follows that, everything after ://, since the @ can be the token's own. A path -- one opening with /, ./ or ../, one holding no :, or one with a
    / before its first : -- carries no credential and is kept whole. A <transport>::<address> keeps its transport and
    redacts its address. An scp-like [<user>@]<host>:<path> keeps its user, an SSH login name, which authenticates
    nothing, where that is a plain login name and no @ follows its first :, and otherwise loses everything through its
    last @. What it returns holds no text before the @ it stripped through, so redacting it again changes nothing: two
    runs, and two releases, compare equal."""
    scheme = re.match(r"[A-Za-z][A-Za-z0-9+.-]*://", url)
    if scheme and url[:8].lower() != "file:///":
        rest, query = re.fullmatch(r"([^?#]*)(.*)", url[scheme.end():], re.DOTALL).groups()
        if "@" in query:
            return url[:scheme.end()]
        user, at, after = rest.partition("@")
        if url[:6].lower() == "ssh://" and at and "@" not in after and re.fullmatch(r"[A-Za-z0-9._-]+", user):
            return url[:scheme.end()] + rest
        return url[:scheme.end()] + rest.rpartition("@")[2]
    transport = re.match(r"[A-Za-z0-9][A-Za-z0-9+.-]*::", url)
    if transport:
        return url[:transport.end()] + redact_url(url[transport.end():])
    head, colon, tail = url.partition(":")
    if scheme or url.startswith(("/", "./", "../")) or not colon or "/" in head:
        return url
    user, at, _host = head.rpartition("@")
    if "@" not in tail and (not at or re.fullmatch(r"[A-Za-z0-9._-]+", user)):
        return url
    return url.rpartition("@")[2]


# session-branch.py holds it, since that script's own messages quote git.
redact_text = sb.redact_text


# The line a run prints where it finds origin's URL as an earlier release recorded it, user part and all
# (session-hygiene §6's credential line, character for character; the selftest fails where they differ): <file> is the
# file it was found in. run-folder.py and dev-workflows' run-state.py hold the same text.
CREDENTIAL_LINE = ("Credential warning: an earlier release recorded origin's URL with its user part or its query, which can be a "
                   "credential, in <file>, and it may have been printed, committed and pushed: where it is a credential, "
                   "rotate it, and remove it from the history of every repository it was pushed to.")


def _redact_env_line(line):
    """session-hygiene §7's Environment: line with its origin value as redact_url gives it -- the line an earlier
    release printed named origin's URL whole -- every other character kept: the value between the last " (origin "
    before the line's first "), REPOS_PATH=" and that mark, the text around it through redact_text. A line without both
    marks comes back through redact_text, whole, failing closed."""
    head, mark, tail = line.partition("), REPOS_PATH=")
    path, origin, url = head.rpartition(" (origin ")
    if not mark or not origin:
        return redact_text(line)
    return redact_text(path) + origin + redact_url(url) + mark + redact_text(tail)


# The names a recorded origin is written under: a session file's specs_origin (session-hygiene §6) and a docs profile's
# origin (docs-workflows' docs-profile-schema.md, source_repos[]), each as a key, ASCII case aside, with any bullet,
# bold, quotes or spacing around it.
_REDACT_KEYS = {"session": "specs_origin", "profile": "origin"}


def _redact_lines(data, kind):
    """<data>, a session file's or a docs profile's bytes (<kind> "session" or "profile"), with every value its key
    names written over as redact_url gives it, every other byte kept: returns (the new bytes, whether a value
    changed, whether a line naming the key still holds text redact_text strips once its values are set aside). A
    session file's value runs to the line's end; a profile's is quoted, or runs to a , or } of a flow mapping, a #
    after a space, or the line's end. Surrounding whitespace, and backticks, stay as they stood around the value."""
    key = _REDACT_KEYS[kind]
    at = re.compile(r"(?<![A-Za-z0-9_])(?:\*\*|__)?([\"']?)" + key + r"\1(?:\*\*|__)?[ \t]*:(?:\*\*|__)?[ \t]*",
                    re.IGNORECASE)
    lines, changed, left = data.split(b"\n"), False, False
    for n, raw in enumerate(lines):
        line = raw.decode("utf-8", "surrogateescape")
        if key not in line.lower():
            continue
        out, rest, pos = [], [], 0
        for m in at.finditer(line):
            if m.start() < pos:
                continue
            v0 = m.end()
            if kind == "profile" and line[v0:v0 + 1] in ("'", '"'):
                close = line.find(line[v0], v0 + 1)
                v1 = len(line) if close < 0 else close
                v0 += 1
            elif kind == "profile":
                ends = [x for x in (line.find(",", v0), line.find("}", v0), line.find(" #", v0)) if x >= 0]
                v1 = min(ends) if ends else len(line)
            else:
                v1 = len(line)
            value = line[v0:v1]
            core = value.strip().strip("`").strip()
            c0 = value.find(core) if core else len(value)
            fixed = redact_url(core) if core else core
            changed = changed or fixed != core
            out.append(line[pos:v0] + value[:c0] + fixed + value[c0 + len(core):])
            rest.append(line[pos:m.end()])
            pos = v1
        out.append(line[pos:])
        rest.append(line[pos:])
        outside = " ".join(rest)
        left = left or redact_text(outside) != outside
        lines[n] = "".join(out).encode("utf-8", "surrogateescape")
    return b"\n".join(lines), changed, left


def _put_in(target, data, unchanged):
    """<data> in the place of the file <target>, its mode kept, through a temporary file beside it, where <unchanged>()
    says, right before, that the file still holds what was read of it (sb._rewritten's rule); else nothing written, False."""
    mode = os.stat(target).st_mode & 0o7777
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(target), prefix=".redact-")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.chmod(tmp, mode)
        if not unchanged():
            return False
        os.replace(tmp, target)
        sb.forget()  # a configuration can include a session file
        return True
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _redact_file(path, kind):
    """redact-url --session-file and --profile-file: <path> with every recorded origin written over redacted
    (_redact_lines) -- in place, its mode kept, and what somebody adds meanwhile too (sb._rewritten) -- and
    CREDENTIAL_LINE for <path> printed once, where a value changed
    or a line naming the key still holds a user part; nothing printed where the file held none. The value it held is
    never printed. NotRun where the file cannot be read or written, one that is a symbolic link or a docs profile whose
    folder is one among them (read-only-repos section 10), and, after the rewrite and the credential line,
    where a line naming the key still holds text redact_text strips -- "could not be redacted", failing closed."""
    what = "session file" if kind == "session" else "docs profile"
    folder, name = os.path.split(path)
    root, own = os.path.split(folder) if kind == "profile" else (folder, "")
    if sb.link_on(root, posixpath.join(own, name)) is not None:
        raise NotRun("the %s could not be read: %s: a symbolic link stands there, and nothing is read or written through one: "
                     "put the file or the folder itself in its place" % (what, path))
    target, found = os.path.realpath(path), []

    def read():
        try:
            return sb._bytes_of("", target)
        except OSError as e:
            raise NotRun("the %s could not be read: %s: %s" % (what, path, e.strerror or e))

    def make(data):
        found[:] = _redact_lines(data, kind)
        return found[0]
    try:
        sb._rewritten(path, read, make, lambda new, unchanged: _put_in(target, new, unchanged))
    except (OSError, sb.KeptOn) as e:
        raise NotRun("the %s could not be written: %s: %s" % (what, path, getattr(e, "strerror", None) or e))
    _new, changed, left = found
    if changed or left:
        sys.stdout.write(CREDENTIAL_LINE.replace("<file>", path) + "\n")
        sys.stdout.flush()
    if left:
        raise NotRun("the %s could not be redacted: %s: a line naming %s still holds a user part this call does not "
                     "rewrite" % (what, path, _REDACT_KEYS[kind]))
    return 0


def _undo_session_file(path):
    """redact-url --session-file <path> --undo: where <path> is in a git work tree, HEAD holds it, and its bytes are
    exactly what --session-file makes of HEAD's -- the redaction its only change -- write HEAD's bytes back, its mode
    kept, so a run that stops leaves no modified file for specs-repo-git §3.3's G1; otherwise -- a file the run removed, a
    symbolic link, and one that somebody saves or removes meanwhile included -- change nothing. Prints nothing; NotRun where
    the file is there and cannot be read or written."""
    if sb.linked(*os.path.split(path)):  # before it is resolved: the file behind it is no session file of this run's
        return 0
    target = os.path.realpath(path)
    if not os.path.lexists(target):
        return 0
    folder, name = os.path.split(target)  # by its name in that folder, since git can spell the way there otherwise (as_git)
    head = sb.git(folder, "cat-file", "blob", "HEAD:./" + name, check=False)
    if head.returncode != 0:
        return 0
    try:
        now = sb._bytes_of("", target)
    except OSError as e:
        raise NotRun("the session file could not be read: %s: %s" % (path, e.strerror or e))
    if now == head.stdout or now != _redact_lines(head.stdout, "session")[0]:
        return 0
    try:
        _put_in(target, head.stdout, lambda: sb._bytes_of("", target) == now)
    except FileNotFoundError:
        return 0
    except OSError as e:
        raise NotRun("the session file could not be written: %s: %s" % (path, e.strerror or e))
    return 0


def _record_env_line(command, started):
    """redact-url --env-line-of: the Environment: line the start of <command>'s run recorded in its state record --
    the record <started> names (specs_git_state.find), else <command>.json -- redacted (_redact_env_line); None where no
    record holds one. NotRun where there is no session or <command> is not /<name>."""
    state = _load_module("specs_git_state")
    if not state.COMMAND_RE.fullmatch(command):
        raise NotRun("usage: --env-line-of takes /<name>, got %s" % command)
    session = state.session_id()
    rec = state.find(session, command, started)[1] if started else state.load(session, command)
    line = (rec or {}).get("env_line")
    return _redact_env_line(line) if isinstance(line, str) and line else None


def redact_url_cli(a):
    """redact-url: stdin, one value with one trailing newline dropped, printed redacted (redact_url), or none where it
    is empty -- exit 1, printing nothing, where the value still holds a line break, which no caller's URL does and
    which puts a credential out of the rule's reach, so a caller's || printf unknown reads it; with --text, the whole of
    stdin through redact_text, exit 0 whatever it holds; with --session-file, _redact_file over a session file, or,
    with --undo too, _undo_session_file; with --profile-file, _redact_file over a docs profile; with --env-line-of,
    _record_env_line, printed, exit 1 printing nothing where there is none. Bytes come back as they came."""
    if a.undo and a.session_file is None:
        raise NotRun("usage: --undo goes with --session-file")
    if a.session_file is not None:
        return _undo_session_file(a.session_file) if a.undo else _redact_file(a.session_file, "session")
    if a.profile_file is not None:
        return _redact_file(a.profile_file, "profile")
    if a.env_line_of is not None:
        line = _record_env_line(a.env_line_of, a.started)
        if line is None:
            return 1
        sys.stdout.buffer.write((line + "\n").encode("utf-8", "surrogateescape"))
        return 0
    data = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    if a.text:
        sys.stdout.buffer.write(redact_text(data).encode("utf-8", "surrogateescape"))
        return 0
    value = data[:-1] if data.endswith("\n") else data
    if "\n" in value or "\r" in value:
        print("specs-git: redact-url: the value holds a line break, so nothing is printed", file=sys.stderr)
        return 1
    sys.stdout.buffer.write(((redact_url(value) if value else "none") + "\n").encode("utf-8", "surrogateescape"))
    return 0


# session-hygiene §7's The line., character for character; the selftest fails where they differ. Its origin is what
# redact-url prints of git remote get-url's output, so neither a credential in remote.origin.url nor one an insteadOf
# injects is printed -- none where get-url prints nothing, unknown where the helper cannot run;
# ${CLAUDE_PLUGIN_ROOT} is this plugin's root, which env_line sets.
SH7_LINE = r'''printf 'Environment: SPECS_PATH=%s (origin %s), REPOS_PATH=%s\n' \
  "$(if [ -n "${SPECS_PATH-}" ]; then realpath -- "$SPECS_PATH" 2>/dev/null || printf '%s' "$SPECS_PATH"; else printf unset; fi)" \
  "$(if [ -n "${SPECS_PATH-}" ]; then git -C "$SPECS_PATH" remote get-url origin 2>/dev/null | python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" redact-url || printf unknown; else printf none; fi)" \
  "${REPOS_PATH-unset}"'''


def env_line(specs):
    """session-hygiene §7's Environment: line, as its Bash call prints it in the run's own shell: SH7_LINE run by
    bash with SPECS_PATH set to <specs>, or removed where <specs> is empty, CLAUDE_PLUGIN_ROOT set to this script's
    plugin root, whatever the environment held, and every other variable and the working directory inherited; where this
    Python writes no bytecode (-B), neither does the one the line runs. The line is returned without its newline."""
    env = dict(os.environ, CLAUDE_PLUGIN_ROOT=os.path.dirname(HERE))
    if sys.dont_write_bytecode:
        env["PYTHONDONTWRITEBYTECODE"] = "1"
    if specs:
        env["SPECS_PATH"] = specs
    else:
        env.pop("SPECS_PATH", None)
    try:
        r = subprocess.run(["bash", "-c", SH7_LINE], env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           timeout=60)
    except subprocess.TimeoutExpired:
        raise NotRun("the Environment line's Bash call did not finish within 60 s")
    if r.returncode != 0:
        raise NotRun("the Environment line's Bash call failed (exit %d)" % r.returncode)
    out = r.stdout.decode("utf-8", "surrogateescape")
    return out[:-1] if out.endswith("\n") else out


# addressing's rules a program settles stand once, in address.py: §1's grammar (KEY_RE, below), §2's kinds, class and reserved
# names, §4's fields and carrier, §4.1's prefix, and §3.3's filter, which locate runs on a commit's tree.
RESERVED = adr.RESERVED
FOLDER_KINDS = adr.KINDS
_in_class = adr.in_class
carrier_fields = adr.fields


def _names(directory):
    """The entries of <directory> in byte-wise order of name; none where it cannot be listed."""
    try:
        return sorted(os.listdir(directory), key=os.fsencode)
    except OSError:
        return []


def _carrier(folder):
    """addressing §4's carrier of <folder>, (kind, key), None where none: a file that cannot be read is passed over here, since
    what asks for it reports where a folder stands and never says that one is not there."""
    return adr.carrier(folder, lenient=True)


def _prefixed(name, key):
    """addressing §4.1's prefix test, by the key read off the carrier."""
    return adr.prefix_of(name, key) is not None


def _git_line(path, *args):
    """One rev-parse answer for <path>, or None where git fails there."""
    r = sb.git(path, "rev-parse", *args, check=False)
    return sb.text(r) if r.returncode == 0 else None


def _strays(specs):
    """(b)'s second half, lazily: each immediate subdirectory of <specs>, in byte-wise order, not a reserved name and
    not resolving inside <specs>/specifications/, whose carrier passes the prefix test by its own name."""
    tree = os.path.join(specs, "specifications")
    tree = os.path.realpath(tree) if os.path.isdir(tree) else None
    for name in _names(specs):
        path = os.path.join(specs, name)
        if not os.path.isdir(path) or adr.reserved(name):
            continue
        real = os.path.realpath(path)
        if tree and (real == tree or real.startswith(tree.rstrip(os.sep) + os.sep)):
            continue
        carrier = _carrier(path)
        if carrier and _prefixed(name, carrier[1]):
            yield name


def _walk(specs):
    """addressing §3's value to set: from the physical <specs> up at most three levels, the first D whose
    D/../specifications is D and whose top level git prints, the same as D/..'s; the physical D/.., or None."""
    d = os.path.realpath(specs)
    for _ in range(4):
        up = os.path.join(d, "..")
        if sb.same_folder(os.path.join(up, "specifications"), d):
            top = _git_line(d, "--show-toplevel")
            if top is not None and top == _git_line(up, "--show-toplevel"):
                return os.path.realpath(up)
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    return None


def _left_behind(lines, specs, walk, two_readings):
    """addressing §3's left-behind line for <specs>: the folders of a nested specifications/, then whichever of
    dev-workflows-feedback/, dev-workflows-cost/ and documentation/<slug>/dev-workflows/ exist; None where none."""
    nested = os.path.join(specs, "specifications")
    folders = [lines.shown_path(n) for n in _names(nested) if os.path.isdir(os.path.join(nested, n))] if os.path.isdir(nested) else None
    dirs = [d for d in ("dev-workflows-feedback", "dev-workflows-cost") if os.path.isdir(os.path.join(specs, d))]
    docs = os.path.join(specs, "documentation")
    dirs += ["documentation/%s/dev-workflows" % lines.shown_path(slug) for slug in _names(docs)
             if os.path.isdir(os.path.join(docs, slug, "dev-workflows"))]
    return lines.left_behind({"<value>": specs, "<the value the walk found>": walk}, folders, dirs, two_readings)


def specs_root_check(specs):
    """addressing §3's specs-root-check on <specs>, SPECS_PATH as set (empty: unset, which tests nothing).

    signal: the first that holds of (a)'s two tests — a-prefix (--show-prefix begins specifications/), a-ef
    (<specs>/../specifications is <specs>, which is no work tree's top level) — then (b)'s two halves — b-self
    (<specs>, by its physical name, is a carrier-bearing folder that passes the prefix test), b-sub (an immediate
    subdirectory is). form: one-line where the walk found a value or any signal but b-sub held; else stray where
    --show-prefix succeeds and is empty or <specs>/specifications/ exists; else two-readings. value: the value the
    walk found. subdirs: the subdirectories the stop names — the first that qualifies, every one in the stray
    form; [] where b-sub did not fire. lines: the stop, then the left-behind line where one applies (never in the
    stray form); [] where no signal holds."""
    result = {"signal": None, "form": None, "value": None, "subdirs": [], "lines": []}
    if not specs or not os.path.isdir(specs):
        return result
    prefix = _git_line(specs, "--show-prefix")
    key = first = None
    strays = _strays(specs)
    if prefix is not None and prefix.startswith("specifications/"):
        signal, choice = "a-prefix", 0 if prefix == "specifications/" else 1
    elif sb.same_folder(os.path.join(specs, "..", "specifications"), specs) and prefix != "":
        signal, choice = "a-ef", 0
    else:
        carrier = _carrier(specs)
        if carrier and _prefixed(os.path.basename(os.path.realpath(specs)), carrier[1]):
            signal, choice, key = "b-self", 2, carrier[1]
        else:
            first = next(strays, None)
            if first is None:
                return result
            signal, choice = "b-sub", 3
    lines = _load_module("specs_git_lines")
    walk = _walk(specs)
    if walk is not None or signal != "b-sub":
        form = "one-line"
    elif prefix is not None and (prefix == "" or os.path.isdir(os.path.join(specs, "specifications"))):
        form = "stray"
    else:
        form = "two-readings"
    subdirs = [first] if first else []
    top = _git_line(specs, "--show-toplevel") if prefix else None
    if form == "one-line":
        walk_top = _git_line(walk, "--show-toplevel") if walk is not None and _git_line(walk, "--show-prefix") else None
        line = lines.fill("root.one-line", {
            "<value>": specs, lines.placeholder("root.one-line", "<is itself"): choice, "<key>": key,
            "<subdirectory>": first and lines.shown_path(first), "<the value the walk found>": walk,
            lines.placeholder("root.one-line", "<the value the walk found |"): 0 if walk is not None else 1,
            "<that repository's top level>": walk_top})
    elif form == "stray":
        subdirs += list(strays)
        line = lines.fill("root.stray", {
            "<value>": specs, lines.placeholder("root.stray", "<the top level"): 0 if prefix == "" else 1,
            "<subdirectory>": [lines.shown_path(n) for n in subdirs], "<that repository's top level>": top})
    else:
        in_repo = prefix is not None
        line = lines.fill("root.two-readings", {
            "<value>": specs, "<subdirectory>": lines.shown_path(first),
            lines.placeholder("root.two-readings", "<move them"): 0 if in_repo else 1,
            "<the parent of <value>>": os.path.dirname(os.path.realpath(specs)) if in_repo else None,
            lines.placeholder("root.two-readings", "<, and make"): 1 if in_repo else 0,
            "<that repository's top level>": top})
    out = [line]
    if form != "stray":
        behind = _left_behind(lines, specs, walk, form == "two-readings")
        if behind:
            out.append(behind)
    return {"signal": signal, "form": form, "value": walk, "subdirs": subdirs, "lines": out}


def gate(specs, notices=True):
    """specs-repo-git §3.1's gate on <specs>, SPECS_PATH as set (empty: unset). state: unset; not-a-repo (not a
    directory, or rev-parse --git-dir fails there); read-only (its git directory is not writable); or pass. top and
    git_dir where git gives them. With <notices>, also the lines §3.1 prints and whether they set misrooted: on a
    non-repository path its notice — on the same line as specs-root-check's stop where that finds a signal in a
    directory, its left-behind line after — and in a repository, writable or on a read-only mount, specs-root-check's
    lines, else the below-top-level notice where --show-prefix is not empty. With notices off, state, top and git_dir alone."""
    out = {"state": "unset", "top": None, "git_dir": None}
    found = []
    misrooted = False
    if specs:
        r = sb.git(specs, "rev-parse", "--git-dir", check=False) if os.path.isdir(specs) else None
        if r is None or r.returncode != 0:
            out["state"] = "not-a-repo"
        else:
            out["git_dir"] = os.path.realpath(os.path.join(specs, sb.text(r)))
            out["top"] = _git_line(specs, "--show-toplevel")
            out["state"] = "pass" if os.access(out["git_dir"], os.W_OK) else "read-only"
    if not notices:
        return out
    if out["state"] == "not-a-repo":
        lines = _load_module("specs_git_lines")
        notice = lines.fill("pre.nonrepo", {"<value>": specs,
                                            lines.placeholder("pre.nonrepo", "<is not"): 0 if r is None else 1})
        root = specs_root_check(specs) if r is not None else {"lines": []}
        if root["lines"]:
            misrooted = True
            found = [notice + " " + root["lines"][0]] + root["lines"][1:]
        else:
            found = [notice]
    elif out["state"] in ("pass", "read-only"):
        found = specs_root_check(specs)["lines"]
        misrooted = bool(found)
        if not found and _git_line(specs, "--show-prefix"):
            lines = _load_module("specs_git_lines")
            found = [lines.fill("pre.below-top", {"<value>": specs, "<top>": out["top"]})]
            misrooted = True
    return dict(out, misrooted=misrooted, lines=found)


KEY_RE = adr.KEY  # workflows-core:addressing §1's grammar, matched whole with fullmatch; the selftest pins it to §1
SHA_RE = re.compile(r"[0-9a-f]{4,40}")
# specs-repo-git §4 step 6: a reason after [remote rejected] that begins with one of these is a push a concurrent
# update or a server fault broke, which failed and is retried; every other reason is a refusal.
TRANSIENT = ("failed to update ref", "failed to lock", "cannot lock ref", "unpacker error", "missing necessary objects")
# The --porcelain flags of a ref origin now holds the commit on: fast-forward, forced, new, and [up to date] -- the
# last where an earlier call's push landed before the harness cut that call short.
PUSHED_FLAGS = (" ", "+", "*", "=")
CAP = 60  # seconds: the cap on a fetch, a pull and a push (sb.git_bounded, workflows-core:bounded-run's mechanism)
LS_REMOTE_CAP = 30
REPLAY_TIMEOUT_MS = 420000  # specs-repo-git §4 step 6: the replay's own Bash call
START_TIMEOUT_MS = 600000  # the Bash call the skill runs start and end in


def _first_line(r, error=False):
    """The first non-empty line of a git call's stderr, else of its stdout; else how it exited. With <error>, the first
    that opens fatal: or error: where one does, so a pull's or a push's progress lines never stand for its error. Each
    stream, of which only what may be shown is read (sb.streams), is redacted whole (redact_text) before it is split into
    lines: an older git, or a transport helper, can quote origin's URL whole, and a credential a line break splits is
    stripped only across the break. Each character that keeps the line from being a printable value is written as its \\u
    escape, as a path's is (specs_git_lines.shown_path): a hook's or a server's words can hold a bidirectional control."""
    found = [line.strip() for stream in sb.streams(r) for line in redact_text(stream).splitlines() if line.strip()]
    if error:
        found = [line for line in found if line.startswith(("fatal:", "error:"))] or found
    if not found:
        return "git exited %d" % r.returncode
    lines = _load_module("specs_git_lines")
    return "".join("\\u%04x" % ord(c) if lines._unprintable(c) else c for c in found[0])


# specs-repo-git §3.2's safe class: the only branch names this script hands a run, whose text writes them into shell
# commands. Git allows $, (, ), ;, a backtick, quotes, | and & in a branch name, and a command that wrote such a name
# would run what it holds, so a name outside the class counts as none (DEFAULT-REF-INJECT).
SAFE_BRANCH = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._/@+-]*\Z")


def safe_branch(name):
    """Whether <name> is in specs-repo-git §3.2's safe class."""
    return isinstance(name, str) and SAFE_BRANCH.match(name) is not None


def _head_branch(root):
    """The branch HEAD stands on, or None on a detached HEAD -- and on a branch whose name is outside §3.2's safe
    class, which no command may name, so that G0 takes it as it takes a detached HEAD (§3.3). Never symbolic-ref's own
    --short, which gives heads/<branch> where a tag has the branch's name."""
    r = sb.git(root, "symbolic-ref", "-q", "HEAD", check=False)
    ref = sb.text(r) if r.returncode == 0 else ""
    name = ref[len("refs/heads/"):] if ref.startswith("refs/heads/") else None
    return name if safe_branch(name) else None


def _today():
    """<YYYY-MM-DD> in a remedy: today's UTC date."""
    return time.strftime("%Y-%m-%d", time.gmtime())


def _free_day(specs, base):
    """specs-repo-git §5's *The Fix names a free branch* and §6's *The remedy names a free branch*: the <YYYY-MM-DD> of
    the branch <base><YYYY-MM-DD> a line has made, rescue/ or session-files- -- today's UTC date where neither refs/heads/
    nor refs/remotes/origin/ holds that name, else <date>-<m>, <m> the lowest from 2 that neither holds. switch -c and
    branch refuse a name taken here, and a push of one origin has could land on somebody else's branch."""
    day = name = _today()
    m = 2
    while any(sb.git(specs, "show-ref", "--verify", "--quiet", ref + base + name, check=False).returncode == 0
              for ref in ("refs/heads/", "refs/remotes/origin/")):
        name, m = "%s-%d" % (day, m), m + 1
    return name


def _refused_elsewhere(specs, branch):
    """specs-repo-git §6's *Where another worktree has the branch*: the worktree the refused rows' remedy resets
    <branch> in -- the first git lists (sb.checked_out_at) with refs/heads/<branch> checked out, where the checkout
    at <specs> is not one of them -- else None, and the remedy switches to <branch> in <specs> itself. git refuses to
    switch to a branch another worktree has checked out, so a switch there would stop the line with no way to finish.
    None too where git cannot list the worktrees or name <specs>' top level."""
    if not specs or not branch:
        return None
    try:
        where = sb.checked_out_at(specs, branch)
        top = sb.text(sb.git(specs, "rev-parse", "--show-toplevel"))
    except NotRun:
        return None
    if not where or any(sb.same_folder(w, top) for w in where):
        return None
    return where[0]


def _swap(text, old, new):
    """<text> with its one <old> replaced by <new>: how a renderer puts a template's variant in (specs_git_lines'
    comments name each); ValueError where <old> is not there, so a reworded template never renders unchanged."""
    if text.count(old) != 1:
        raise ValueError("render: %r is not once in %r" % (old, text[:80]))
    return text.replace(old, new)


def resolve_default(root, fetch, fetched=None, found=None):
    """specs-repo-git §3.2: the default branch's name, the ref that represents it, and whether a fetch freshened it.
    The name is the one origin/HEAD names, where origin/<name> resolves and the name can be one (_may_be_default); else,
    with <fetch>, the one origin names, asked of it (_asked_default), where that can; else main, then master, where
    either is a local or an origin branch. The branch HEAD stands on (None on a detached HEAD, or on a branch outside the
    class: _head_branch) comes last, held to the same test (_may_be_default), so never a branch a handoff made, and only where
    there is nobody to ask and nothing else to take: there is no origin, HEAD's branch has no commit, or origin said that it
    has no branch. Else the name is None: no default branch is known, and none stands in for it, since a document on the
    branch HEAD stands on would pass every gate, unmerged.
    <default-ref> is
    origin/<default> where `remote get-url origin` prints a URL -- in full, refs/remotes/origin/<default>, where a tag or
    a local branch bears that very name, since git reads the short one as that --, else refs/heads/<default>. With <fetch>, where that
    remote exists, origin's <default> is fetched, capped at 60 s; offline where the fetch fails, or origin, asked, gave no
    answer, after which none is made. The fetch names the ref
    it writes, since `fetch origin <default>` exits 0 and leaves origin/<default> as it stood where the clone's refspecs
    leave that branch out, or where origin has a tag of its name; and it brings no tag, as that form brings none unless
    remote.origin.tagOpt asks for them. None is made where origin/<default> stands at the commit origin's answer gave.
    A fetch that fails because origin has no such branch any more, as after a rename there, has origin asked too, and the
    branch it names fetched in its place. Where <fetched> is a list, the CompletedProcess of each of these calls is
    appended to it, so start can read its stderr (_fetch, the host-key line). Where <found> is a dict, it takes refused,
    whether the name origin/HEAD or origin gave is outside the safe class; passed, whether a name was given that cannot be
    one; and renamed, origin/HEAD's name where origin named another in its place."""
    fetched, found = [] if fetched is None else fetched, {} if found is None else found
    named, said = _origin_head(root), None
    url = sb.git(root, "remote", "get-url", "origin", check=False)
    remote = "origin" if url.returncode == 0 and sb.text(url) else "none"
    fetch = fetch and remote == "origin"
    offline = False
    if fetch and not _may_be_default(named):
        said = _asked_default(root, fetched)
        offline = said is None
        named = said["name"] if said and said["name"] else named
    name = named if _may_be_default(named) else None
    found.update(refused=named is not None and not safe_branch(named), passed=named is not None and name is None, renamed=None)
    for candidate in ("main", "master"):
        if name is None and (sb.rev(root, "refs/heads/" + candidate) or sb.rev(root, "refs/remotes/origin/" + candidate)):
            name = candidate
    if name is None and (remote == "none" or sb.rev(root, "HEAD") is None or said and not said["heads"]):
        here = _head_branch(root)
        name = here if _may_be_default(here) else None

    def bring():  # whether origin/<name> is up to date now
        mine, theirs = "refs/heads/" + name, "refs/remotes/origin/" + name
        if said and name in said["heads"] and said["heads"][name] == sb.rev(root, theirs):
            sb.bring_changed(root, CAP, ("HEAD", mine, theirs))  # as sb.fetch does after a fetch, in a partial clone
            return True
        fetched.append(sb.fetch(root, CAP, "--no-tags", "origin", "+%s:%s" % (mine, theirs), refs=("HEAD", mine, theirs)))
        return fetched[-1].returncode == 0

    if fetch and name is not None and not offline:
        offline = not bring()
        # git names the branch in its message where origin answered without it, in every language; nothing else there does
        if offline and said is None and ("refs/heads/" + name).encode() in fetched[-1].stderr:
            said = _asked_default(root, fetched)
            if said and _may_be_default(said["name"]) and said["name"] != name:
                found["renamed"], name = name, said["name"]
                offline = not bring()
    ref = None if name is None else ("origin/" + name if remote == "origin" else "refs/heads/" + name)
    if name is not None and remote == "origin" and any(sb.rev(root, x + ref) for x in ("refs/tags/", "refs/heads/")):
        ref = "refs/remotes/" + ref
    return {"default": name, "default_ref": ref, "remote": remote, "offline": offline}


def default_elsewhere(root):
    """Whether a local branch stands here that can be the default one (_may_be_default), no session branch: the one a line
    tells the person to switch to, where HEAD stands on a branch a handoff made and there is no origin to ask. With none, the
    repository had no commit when that handoff made its first, and its default branch was never made."""
    return any(_may_be_default(x) and not x.startswith("session/") for x in (
        ref[len("refs/heads/"):] for ref in sb.text(sb.git(root, "for-each-ref", "--format=%(refname)", "refs/heads/")).split()))


def _may_be_default(name):
    """Whether <name>, which origin/HEAD or origin gives, or HEAD's, can be the default branch: in the safe class, and no plugin
    branch, on which a handoff leaves the checkout, and which a host makes the default where a handoff pushed the first branch
    it got (hand.no-remote.no-default)."""
    return safe_branch(name) and not branch_key(name, [])["plugin_branch"]


def _asked_default(root, asked):
    """What origin says of its default branch, asked of it (ls-remote --symref, capped at LS_REMOTE_CAP), which writes
    nothing: {name, the branch its HEAD names, else None; heads, {branch: commit} of each it has}; None where it gives no
    answer. The call's CompletedProcess is appended to <asked>."""
    r = sb.git_bounded(root, LS_REMOTE_CAP, "ls-remote", "--symref", "origin", "HEAD", "refs/heads/*")
    asked.append(r)
    if r.returncode != 0:
        return None
    out = {"name": None, "heads": {}}
    for line in r.stdout.decode("utf-8", "surrogateescape").split("\n"):
        value, _, ref = line.partition("\t")
        if ref == "HEAD" and value.startswith("ref: refs/heads/"):
            out["name"] = value[len("ref: refs/heads/"):]
        elif ref.startswith("refs/heads/"):
            out["heads"][ref[len("refs/heads/"):]] = value
    return out


def _origin_head(root):
    """The name origin/HEAD gives, where origin/<name> resolves (specs-repo-git §3.2), else None."""
    r = sb.git(root, "symbolic-ref", "--quiet", "refs/remotes/origin/HEAD", check=False)
    named = sb.text(r) if r.returncode == 0 else ""
    if named.startswith("refs/remotes/origin/") and sb.rev(root, named):
        return named[len("refs/remotes/origin/"):]
    return None


SB_SCRIPT = os.path.join(HERE, "session-branch.py")  # <the script's path> in specs-repo-git §6's session-branch remedies
SG_SCRIPT = os.path.abspath(__file__)  # <specs-git.py's path> in the held lines' --drop-held command (§3.2, §6)
# A stay's kind (specs-repo-git §4 step 1's landing), the first that holds: mid-run, one kept while another run of the
# session was open there (§3.5), whatever else stayed it; else merged, one branch-merged reads merged (B2's); else
# unkeyed, a branch no key of the run names (B4's). The tuple is in the order of the <which no key of this run names |
# which is merged into <default> | where <command>'s run ...> alternation of g1.landing.not_done, app.landed,
# row.held and row.held-stuck, which is not that precedence.
STAY_KINDS = ("unkeyed", "merged", "mid-run")
# Why the preflight stayed on a branch it would have left (§4 step 1): §3.3 G1, a status that could not run (§2.1),
# a switch git refused (§3.4's merged-branch leave, §3.5's B2 or B4), an early stop before the switch (§1 rule 5),
# another run of the session open on the branch (§3.5).
STAY_REASONS = ("g1", "unlisted", "refused", "stopped", "mid-run")
# The landing's refusal codes -- own_change's and land's own -- each mapped to its reason clause (specs-repo-git §6,
# the landing's reason clause); locked reuses the replay's reason.locked, which names no replay (P15). land's own
# locked status, an index.lock, takes the Locked row in the here form, and on an end --resume whose landing journal is
# left for a later call: a fresh landing that finds one at its start holds the change for reason locked, a cause that
# passes (specs-repo-git §4 step 1 (2)), and end prints the held row with reason.locked. unfinished is an end
# --resume's here-form journal that could not be finished (§4 step 1's here form): on the mid-run row only where HEAD
# still stands on the journal's branch and the open run still stands there; elsewhere the end goes on from step 1 on
# HEAD's branch.
LAND_REASONS = {
    "dropped": "reason.land.dropped", "edited": "reason.land.edited", "forms": "reason.land.forms",
    "filtered": "reason.land.filtered", "filter-differs": "reason.land.filter-differs",
    "deleted": "reason.land.deleted", "folder-gone": "reason.land.folder-gone",
    "register-rebuild": "reason.land.register", "moved": "reason.land.moved",
    "checked-out": "reason.land.checked-out", "locked": "reason.locked", "unfinished": "reason.land.unfinished",
}
# The codes of a held change whose cause will not pass (P22): own_change's. checked-out is permanent only by its
# detail, where the refspec push has nowhere to go (PERMANENT_ROWS) or nothing to build on (origin-lacks: <default-ref>
# names no commit, specs-repo-git §4 step 1 (3)); moved and locked pass. unfinished is no held change's: its journal
# entry is dropped and no run retries it, so, like every refusal of the here form, it is marked permanent
# (specs-repo-git §6), outside this set.
LAND_PERMANENT = frozenset({"dropped", "edited", "forms", "filtered", "filter-differs", "deleted", "folder-gone", "register-rebuild"})


# The detail of a refusal on the landing's remote path (ruling C2's refspec push), a JSON object the held record keeps:
# outcome, the refspec push's (failed, rejected, refused), push_check's row (no-remote, elsewhere, remote-deleted,
# refused-before), or origin-lacks, where <default-ref> names no commit, so there is nothing the push could name alone
# to build on (specs-repo-git §4 step 1 (3)); text, the push's reason for failed and rejected, origin's refusal for refused; remote, the remote
# the user's configuration pushes <default> to, for elsewhere; record and date, the push-refusal record -- the one push
# wrote for refused (None where it could write none), and for refused-before the one that stood, with the date it holds
# (specs-repo-git §1 rule 8: the record holds a date, never the refusal's text); record_error, for refused where push
# could write the record neither way, the configuration write's error. Every key is there, None where unused.
CHECKED_OUT_DETAIL = ("outcome", "text", "remote", "record", "date", "record_error")
# reason.land.checked-out's alternative by the detail's outcome. rejected -- origin's <default> moved on between the
# build on <default-ref> and the push -- is a refspec push that failed, its reason git's [rejected] summary: nothing
# was pushed, and the next run builds on the newer <default-ref> and pushes again. refused-before is worded as §6's
# refused-before row words it, from the record's date and path; a refused push with no record takes the unrecorded
# form, CHECKED_OUT_UNRECORDED, as §6's push-refused row does, since nothing turns session-branch mode on.
# remote-deleted and origin-lacks share the fourth, origin has no <default>, true whether origin never had it or no
# longer has it.
CHECKED_OUT_ALTERNATIVE = {"failed": 0, "rejected": 0, "no-remote": 1, "elsewhere": 2, "remote-deleted": 3,
                           "origin-lacks": 3, "refused": 4, "refused-before": 5}
CHECKED_OUT_UNRECORDED = 6


def _checked_out_detail(outcome, **values):
    return dict(dict.fromkeys(CHECKED_OUT_DETAIL), outcome=outcome, **values)


def _push_detail(pushed):
    """CHECKED_OUT_DETAIL for a refspec push (push(..., src=)) that did not push: failed or rejected with push's reason
    -- the status line's summary, git's first error line, or the capped push's words -- and, where it gave none, the
    words app.why.failed.none gives a status line with none (specs-repo-git §6); refused with origin's refusal, or git's
    own [remote rejected] where it gave none, and the record push wrote, or, where it could write none, the
    configuration write's error. No text is ever empty, so no clause prints an empty ()."""
    outcome, text = pushed["outcome"], pushed.get("reason") or None
    if outcome in ("failed", "rejected") and text is None:
        text = _load_module("specs_git_lines").T["app.why.failed.none"]
    if outcome != "refused":
        return _checked_out_detail(outcome, text=text)
    return _checked_out_detail(outcome, text=text or "[remote rejected]", record=pushed.get("record") or None,
                               record_error=None if pushed.get("record") else pushed.get("record_error"))


def _row_detail(checked):
    """CHECKED_OUT_DETAIL for push_check's row <checked> that left the refspec push nowhere to go, or no push to make:
    elsewhere with the remote it names, refused-before with the record that stood and its date."""
    row = checked["row"]
    if row == "elsewhere":
        return _checked_out_detail(row, remote=checked.get("remote"))
    if row == "refused-before":
        return _checked_out_detail(row, record=checked.get("record"), date=checked.get("date"))
    return _checked_out_detail(row)



def mode_takes(refused):
    """Whether session-branch mode takes a held change's files from the next run on (specs-repo-git §6, the held row,
    and §3.2's could-not-commit line): its refusal is checked-out with checked_out_values' fifth or sixth alternative --
    a refusal origin made and §4 step 6 recorded, or one already recorded -- so the next run's held stage drops the hold
    (P9) and §8.2's commit takes the files, and the line's tail says so in place of the next run's retry."""
    if not isinstance(refused, dict) or refused.get("reason") != "checked-out":
        return False
    detail = refused.get("detail")
    return (isinstance(detail, dict) and detail.get("outcome") in ("refused", "refused-before")
            and bool(detail.get("record")))

def checked_out_values(lines, detail):
    """reason.land.checked-out's values for a refusal's CHECKED_OUT_DETAIL <detail>, to fill beside <path> (the
    refusal's path, the worktree that has <default> checked out) and <default>: the alternation's index by its outcome
    (CHECKED_OUT_ALTERNATIVE) -- a refused one with no record taking CHECKED_OUT_UNRECORDED -- with <reason> and <the
    refusal> from its text, <remote> from its remote, <date> and <record> from the record's, <error> from its
    record_error. Never raises: None where <detail> is not such an object (no push was tried, or an entry held before
    it was)."""
    if not isinstance(detail, dict) or detail.get("outcome") not in CHECKED_OUT_ALTERNATIVE:
        return None
    k = CHECKED_OUT_ALTERNATIVE[detail["outcome"]]
    if detail["outcome"] == "refused" and not detail.get("record"):
        k = CHECKED_OUT_UNRECORDED
    return {lines.placeholder("reason.land.checked-out", "<the push of"): k,
            "<reason>": detail.get("text"), "<remote>": detail.get("remote"), "<the refusal>": detail.get("text"),
            "<date>": detail.get("date"), "<record>": detail.get("record"), "<error>": detail.get("record_error")}


def _identity(session_branch):
    """<identity> in session/<identity>: the session branch's name past its session/ prefix."""
    if session_branch and session_branch.startswith("session/"):
        return session_branch[len("session/"):]
    return session_branch


class _Session:
    """specs-repo-git §8's calls for one start or end call in session-branch mode, on the checkout <specs> and its
    session branch <branch>. Each session-branch.py entry point runs in process, and one that raises is what that
    script's exit 2 would be: (None, the one line its CLI prints on stderr). <report> takes that line where a lift or a
    put-back could not run, which the step reports while the run goes on (§8's opening); <created> takes <base short
    sha> where a commit made here created the session branch -- a creation by any call but §3.4's flush, which reports
    its own (§8.2). <message> is §4 step 4's. commits: every sb.commit result this object made, in order.
    before_commit: called, where set, just before each sb.commit -- end's, which saves the pending end_commit;
    committed: called, where set, with the result of each that made a commit -- a gate's, which records it. raised: the
    exception behind the line <report> was last given, for a caller that says it in its own words, as after-merge.py."""

    def __init__(self, lines, specs, branch, default, default_ref, message, report, created):
        self.lines, self.specs, self.branch, self.default, self.default_ref = lines, specs, branch, default, default_ref
        self.message, self.report, self.created, self.commits = message, report, created, []
        self.before_commit = self.committed = self.raised = None

    def call(self, fn, *args):
        try:
            return fn(*args), None
        except Exception as e:  # session-branch.py's main() prints any exception as its one not-run line
            self.raised = e
            return None, _sb_stderr(e)

    def base(self):
        """<base short sha>: the first seven characters of merge-base HEAD <default-ref>, the commit §8.2 step 1 created
        the branch at -- <default-ref>'s own where they share none, as session-branch.py's create_at takes it."""
        r = sb.git(self.specs, "merge-base", "HEAD", self.default_ref, check=False)
        return ((sb.text(r) if r.returncode == 0 else "") or sb.rev(self.specs, self.default_ref) or "")[:7]

    def commit(self, carry=True):
        """§8.2's commit with §4 step 4's message, --include-ahead where HEAD is the default branch: (its result, None),
        its base set where it created the session branch -- read at once -- and passed to <created> where <carry>;
        (None, the stderr line) where it could not run."""
        include = _head_branch(self.specs) == self.default
        if self.before_commit:
            self.before_commit()
        got, err = self.call(sb.commit, self.specs, self.branch, self.default_ref, self.message, include)
        if got is None:
            return None, err
        if got.get("created"):
            got["base"] = self.base()
            if carry:
                self.created(got["base"])
        self.commits.append(got)
        if self.committed and got.get("committed"):
            self.committed(got)
        return got, None

    def put_back(self):
        _, err = self.call(sb.put_back, self.specs, self.branch, self.default_ref)
        if err is not None:
            self.report(err)

    def wrap(self, move):
        """§8.3 around <move>, one move of the checkout: lift; where it prints unpreserved, the commit, then lift again,
        a second unpreserved skipping the move -- (False, text.lift-unpreserved, which the step reports in place of
        git's first error line), and put-back only where one of the two lifted something before it met a file saved
        meanwhile; otherwise the move, then put-back, which runs
        whether the move succeeded, failed or raised -- (True, <move>()'s result). A lift that could not run is reported
        and the move goes on unwrapped, put back after it all the same. The caller checks its budget before this, so
        no budget stop falls between a lift and its put-back."""
        lifted, err = self.call(sb.lift, self.specs, self.branch)
        if lifted is not None and lifted.get("unpreserved"):
            got, cerr = self.commit()
            if got is None:
                self.report(cerr)
            before = lifted["lifted"]
            lifted, err = self.call(sb.lift, self.specs, self.branch)
            if lifted is not None and lifted.get("unpreserved"):
                if before or lifted["lifted"]:
                    self.put_back()
                return False, self.lines.fill("text.lift-unpreserved", {"<path>": lifted["unpreserved"],
                                                                        "<identity>": _identity(self.branch)})
        if lifted is None:
            self.report(err)
        try:
            return True, move()
        finally:
            self.put_back()


def _at_origin(ref, default):
    """Whether <ref>, a <default-ref>, is origin's <default>, by either of its names (resolve_default)."""
    return bool(default) and ref in ("origin/" + default, "refs/remotes/origin/" + default)


def catch_up(root, default, default_ref, on_write=None, wrap=None):
    """specs-repo-git §3.4's catch-up, which §4 step 2 runs again: where HEAD is on <default>, <default_ref> is
    origin/<default> and HEAD is strictly behind it, `pull --ff-only --no-rebase origin <default>`, capped at 60 s.
    None where it had nothing to do or succeeded; otherwise its pre.pull-failed line, git's first error line in its
    parenthesis, or the capped pull's words. <on_write> is called just before the pull, the call's first write. <wrap>,
    in session-branch mode with a session branch, is _Session.wrap: the pull runs inside lift and put-back (§8.3),
    after <on_write>, so a budget check there comes before the lift; where a second unpreserved skips the pull, the
    pre.pull-failed line names why in place of git's first error line."""
    if not _at_origin(default_ref, default) or _head_branch(root) != default:
        return None
    if sb.git(root, "merge-base", "--is-ancestor", "HEAD", default_ref, check=False).returncode != 0:
        return None
    if sb.rev(root, "HEAD") == sb.rev(root, default_ref):
        return None
    if on_write:
        on_write()
    if wrap is None:
        return _pull_line(root, default)
    done, got = wrap(lambda: _pull_line(root, default))
    if done:
        return got
    return _load_module("specs_git_lines").fill("pre.pull-failed", {"<default>": default, "<git's first error line>": got})


def _pull_line(root, default):
    """`pull --ff-only --no-rebase origin refs/heads/<default>`, made by its two halves (sb._pulled), capped at 60 s,
    standing on <default>: None where it succeeded; else its pre.pull-failed line -- in its parenthesis git's first error
    line, with the files in its way (_switch_refused), an ignored one included, or the capped pull's words.
    The pull the catch-up makes, and B2's and B4's after their switch (specs-repo-git §3.5). The branch is named in full
    where this clone knows it on origin, since git takes origin's tag of that name for the plain one."""
    known = sb.rev(root, "refs/remotes/origin/" + default)
    p = sb.git_bounded(root, CAP, "pull", "--ff-only", "--no-rebase", "origin", "refs/heads/" + default if known else default)
    lines = _load_module("specs_git_lines")
    if p.returncode == 0:
        return None
    why = lines.T["text.pull-capped"] if p.returncode == 124 else _switch_refused(root, p)
    return lines.fill("pre.pull-failed", {"<default>": default, "<git's first error line>": why})


def submodules_line(root, left):
    """specs-repo-git §3.4's line on the submodules at <left>, which a move of the checkout left behind: those of one call
    (submodules_named_after) and, on a later start, those G1 lists (_g1_behind); None where there is none."""
    lines = _load_module("specs_git_lines")
    return lines.fill("pre.submodules", {"<SPECS_PATH>": root, "<path list>": [
        lines.shown_list(left), lines.pathspecs(left)]}) if left else None


LOOKED_SHOWN = 8  # the files a line of looked_lines names; three where it says of each why


def looked_lines():
    """specs-repo-git §6's lines on what the looks through the session files of this call came to (session-branch.py's Look),
    one line for all files of a kind, and forgets it: looked.out for what was taken out of them, looked.held for
    a file it was found in and could not be taken out of, which is then in no commit, looked.not for those not looked through,
    a count of them past three. The words for what was found are published_text.py's, and a file is named as secret-scan.py names
    one, what looks like a secret in its own name left out. No line holds a value. A look that failed
    does not keep a call from its end, and neither does a line on one that cannot be made."""
    looked = dict(sb.LOOKED)
    sb.LOOKED.clear()
    if not looked:
        return []
    lines = _load_module("specs_git_lines")

    def what(found):
        kinds = _load_module("published_text").KINDS
        each = [kinds[k][0] if n == 1 else kinds[k][1] % n for k, n in found.items()]
        return " and ".join(filter(None, [", ".join(each[:-1]), each[-1]]))

    def files(tid, some, values, most):
        some = sorted(some)
        shown = [lines.fill(tid, dict({"<file>": lines.AsIs(_load_module("secret-scan").shown_path(_Look.name(p)))}, **values(looked[p]))) for p in some[:most]]
        return lines.Shown("; ".join(shown + ([lines.fill("looked.more", {"<n>": len(some) - most})] if len(some) > most else [])))

    out, held = ([p for p, x in looked.items() if kind in x] for kind in ("out", "held"))
    unread = [p for p, x in looked.items() if "why" in x and "held" not in x]
    said = []
    if out:
        said.append(lines.fill("looked.out", {"<each file>": files("looked.file", out, lambda x: {"<found>": what(x["out"])}, LOOKED_SHOWN)}))
    if held:
        said.append(lines.fill("looked.held", {"<each file>": files("looked.file.held", held, lambda x: {
            "<found>": what(x["held"]), "<why>": x["why"]}, LOOKED_SHOWN)}))
    if unread:
        whys = list(dict.fromkeys(looked[p]["why"] for p in sorted(unread)))
        said.append(lines.fill("looked.not", {"<each file>": files("looked.file.not", unread, lambda x: {"<why>": x["why"]}, 3) if len(unread) < 4
                                              else lines.Shown(lines.fill("looked.count", {"<n>": len(unread), "<why>": "; ".join(whys[:3])}))}))
    return said


FOLDERS_CAP = 20  # seconds: own_named's fetch, at the end of a call that has done its work


def own_named(specs, printed):
    """phase-handoff §4.4's lines on what git takes away without a word in a move that a command among <printed>, the lines a call
    prints, has a person make: a repository of its own, what is staged, and in a sparse checkout a file git does not track.
    _own_line's for each that git-read.py's taken_by finds, or for a merge that can make a commit its put_back, by every commit a
    word of the command names here: a switch goes to the branch here, or, where there is none, origin's, and a pull to origin's. A move behind a switch starts at the commit that one ends at (session-branch.py's taken_by), and, where words stand
    between the two, which can open another way out, from HEAD's too.
    A line whose command stands among <printed> already is left out. The scripts' own moves are refused instead (WouldTake). A clone
    that lacks the folders of such a commit has git fetch them, until origin once does not answer in FOLDERS_CAP. None
    where git cannot read them: the call has done its work by then."""
    lines, found, switched, answers = _load_module("specs_git_lines"), {}, {}, [True]

    def taken(tree, end, how, start):
        try:
            return sb.taken_by(tree, end, how, start)
        except sb.MayTake:
            answers[:] = [answers[0] and sb.bring_folders(tree, end, FOLDERS_CAP)]
            if not answers[0]:
                raise
            return sb.taken_by(tree, end, how, start)
    rows = [row.strip() for row in "\n".join(printed).split("\n")]
    calls = []  # None for a row of words
    for row in filter(None, rows):
        calls += re.split(r" && | \|\| |; ", row) if lines.COMMAND.match(row) else [None]
    for call in calls:
        if call is None:
            switched = {tree: dict.fromkeys([*starts, None]) for tree, starts in switched.items()}
            continue
        try:
            words = shlex.split(call)
            verb = next((w for w in words[3:6] if w in ("switch", "merge", "pull", "reset")), None)
            if words[:2] != ["git", "-C"] or verb is None:
                continue
            tree, ends = words[2], []
            for word in (w for w in words[4:] if not w.startswith("-")):
                there = "refs/remotes/origin/" + re.sub("^refs/heads/", "", word)
                refs = [there] if verb == "pull" else ["refs/heads/" + word, there, word] if verb == "switch" else [word]
                ends += filter(None, [next(filter(None, (sb.rev(tree, ref) for ref in refs)), None)])
            top = sb.git(tree, "rev-parse", "--show-toplevel").stdout.decode("utf-8", "surrogateescape").removesuffix("\n") if ends else tree
            how = verb if verb in ("switch", "reset") else "ff" if "--ff-only" in words else "rebase" if any(w.startswith("--rebase") for w in words) else "merge"
            for end in dict.fromkeys(ends):
                for start in switched.get(tree, [None]):
                    found.setdefault(tree if sb.same_folder(tree, top) else top, {}).update(taken(tree, end, how, start))
            if verb == "switch" and ends:
                switched[tree] = [ends[-1] if ends[-1] != sb.rev(tree, "HEAD") else None]
        except (NotRun, OSError, ValueError):
            continue
    handoff = _load_module("specs_git_handoff") if found else None
    out = []
    for tree, p, own in ((tree, p, own) for tree, lost in sorted(found.items()) for p, own in sorted(sb.git_read._outermost(lost).items())):
        ctx = types.SimpleNamespace(lines=lines, sb=sb, values={}, read_only=False, root=tree)
        line = handoff._own_line(ctx, p, own, None if sb.same_folder(tree, specs) else tree)
        if not line.cmds or not set(line.cmds) <= set(rows):
            out.append(line.text)
    return out


def submodules_named_after(specs, call):
    """<call>'s JSON, that of a subcommand that can move the checkout at <specs>, or commit session files there, its print ended
    with looked_lines, then with submodules_line over
    what every switch, pull, merge and replay it made left behind, and with pre.submodules.gone over those that still stand
    where the new commit holds none, read off HEAD's commit before the first of them (session-branch.py's _about_to_move) and
    after the call; as it is where nothing moved, with no git call for it, where submodule.recurse is not set, where none is
    left behind, and where git cannot read which, since the call has done its work by then. Last of all come own_named's lines."""
    def read(make):
        try:
            return make()
        except (NotRun, OSError):
            return None
    sb.MOVED = {}
    out = call()
    said = looked_lines()
    if said:
        out["print"] = (out.get("print") or []) + said
    stood, sb.MOVED = next(filter(None, sb.MOVED.values()), None), None
    left, gone = read(lambda: sb.submodules_behind(sb.submodules_named(specs, stood, "HEAD"))) or ([], []) if stood else ([], [])
    lines = _load_module("specs_git_lines")
    for line in (submodules_line(specs, left), lines.fill("pre.submodules.gone", {"<path list>": lines.shown_list(gone)}) if gone else None):
        if line and line not in (out.get("print") or []):
            out["print"] = (out.get("print") or []) + [line]
    named = own_named(specs, out.get("print") or [])
    if named:
        out["print"] = out["print"] + named
    return out


def named_at_last(a, out):
    """<out>, the JSON of the start that <a> asks for, its print ended, behind every other line, with the one that
    watchbill_project.py's hint gives for a project without a name (specs-repo-git §3, *The line on a project without a name*). Only
    the last call of a run's first start asks for it: one that names no next, returns no question and no error, on a well-placed
    repository, and whose record took over none of the run's own (started_before), as a --rerun's has and that of a start made
    again once it had ended. Where no server is connected, this is one look for a file, and nothing is loaded. Whatever goes
    wrong here, <out> is what it was. A signal that ends the process meanwhile loses the output of a start that is complete, as one
    did before while the lines behind it were made: a run that reads none makes its start again."""
    with contextlib.suppress(Exception):
        state = _flow()[0]
        if (os.path.isfile(os.path.join(os.path.dirname(state.root()), "watchbill.json")) and out["gate"] == "pass" and out["specs_git"] != "misrooted"
                and not (out["next"] or out["ask"] or out["error"])):
            rec = state.find(state.session_id(), a.command, out["started"])[1]
            line = None if rec is None or state.earlier(rec) else _load_module("watchbill_project").hint(a.specs, time.time())
            if line:
                out["print"] = out["print"] + [line]
    return out


def asked_once(a, call):
    """<call>'s JSON, that of a subcommand that can ask origin for the run --command and --started name, or, for a start, that
    it opens: specs-repo-git §3.2's *One login question a run*. Where the run's record says that a call of the run to origin
    came back without a login, no question is asked in this one; else its calls may ask until one does
    (session-branch.py's one_question), which the record then keeps (login_unanswered), and the line that says so ends the
    call's print, or its question's, which is all a run prints of a call that asks: once a run. A call with no record of the
    run, as a locate before its start, shuts off its own later questions alone, and says nothing of the run."""
    if getattr(a, "command", None) is None:  # handoff with no call of its own, which it refuses
        return call()
    state, lines = _flow()
    try:
        session = state.session_id()
        main = state.path(session, a.command)
    except (state.NoSession, ValueError):  # nothing to keep it by, or a value the subcommand itself refuses
        session = None

    def record(stamp):  # (its path, the record) of the run, the second None where it has none
        if session is None:
            return None, None
        try:
            if stamp is not None:
                return state.find(session, a.command, stamp)
        except ValueError:  # no stamp: the subcommand refuses it
            return main, None
        ours = a.cmd == "replay" or a.cmd == "end" and not a.no_preflight  # these read <command>.json as their run's own
        return main, state.load(session, a.command) if ours else None

    first = record(a.started)[1]
    held, out, kept = bool((first or {}).get("login_unanswered")), None, False
    with sb.one_question(held) as came:
        try:
            out = call()
        finally:
            if came:
                at, rec = record((out or {}).get("started") if a.cmd == "start" else a.started)
                kept = first is not None  # an end that has removed its record was the run's last call
                if rec is not None and not rec.get("login_unanswered"):
                    try:
                        state.save(session, a.command, dict(rec, login_unanswered=True), at=at)
                        kept = True
                    except OSError:  # the next call asks once more
                        kept = False
    if kept and not held:
        shown = out["ask"] if out.get("ask") else out
        shown["print"] = (shown.get("print") or []) + [lines.fill("origin.no-login", {
            lines.placeholder("origin.no-login", "<asked for"): 0 if came[0] == "none" else 1})]
    return out


class _Forge:
    """forge.py as a handoff calls it: what it asks origin by itself goes by the run's one login question too
    (session-branch.py's under_the_rule)."""

    def __init__(self, module):
        self.module = module

    def __getattr__(self, name):
        found = getattr(self.module, name)
        if isinstance(found, type) or not callable(found):
            return found

        def made(*args, **kw):
            with sb.under_the_rule():
                return found(*args, **kw)
        return made


def _switch_refused(root, r):
    """git's first error line of the refused switch or pull <r> (_first_line), and, where it opens a list of files, those of them
    that are changed or untracked here, an ignored one included, which no git status lists: none is taken out of git's
    words alone."""
    line = _first_line(r, error=True)
    said = {x[1:] for x in r.stderr.decode("utf-8", "surrogateescape").splitlines() if x.startswith("\t")}
    if not said or not line.endswith(":"):
        return line
    try:
        here = {rec.path for rec in sb.status_records(root)} | set(sb.nul_list(sb.git(root, "ls-files", "--others", "-z", "--", ":/")))
    except sb.NotRun:
        return line
    return "%s %s" % (line, _load_module("specs_git_lines").shown_list(sorted(here & said))) if here & said else line


def _literal(paths):
    return [":(literal)" + p for p in paths]


def session_subject(key, command):
    """specs-repo-git §4 step 4's message, which §3.4's flush takes too: `<KEY|NOISSUE> Add dev-workflows session
    artifacts (<command>)`, NOISSUE where the run holds no key."""
    return "%s Add dev-workflows session artifacts (%s)" % (key or "NOISSUE", command)


def _unstage(root, held):
    """_into_step over <held>, on a branch with no commit too, where HEAD has no entry for any path."""
    if held and sb.rev(root, "HEAD") is None:
        sb.git(root, "update-index", "--force-remove", "--", *held)
    else:
        _into_step(root, held)


def commit_session_files(root, message, on_write=None, on_staged=None, exclude=()):
    """specs-repo-git §2.1 steps 1-3 and §4 step 4: stage the ARTIFACT paths status() lists, less <exclude> (the held
    files §3.4's flush and §4 step 2 leave out: _held_unchanged), with update-index --add --remove --replace, which
    takes a path whose removal is already staged as nothing to do, where add -A refused it, and stages a folder become
    a file and a file become a folder, then commit, by pathspec,
    those git still lists as staged, and bring the index back in step with the new HEAD where a pre-commit hook
    changed what the commit carries, leaving a change somebody else staged, before it or since, as they staged it
    (_after_commit). locked where
    index.lock exists, tested before staging; failed where git or a hook refuses (error: the first line of git's error
    or the hook's output). paths: what the commit carries; hook_paths: those of them its pathspecs did not name.
    in-progress, naming the marker or unmerged path as error, where a rebase, merge, cherry-pick or revert, or an
    unresolved conflict, stands (_g1_in_progress), tested before staging, so nothing is staged or committed in it.
    NotRun, nothing staged, where one is git-lfs's pointer with an entry after it (sb.refuse_pointer).
    Each of them has what looks like a password taken out of the lines the commit adds, just before, and what is staged of it is
    what a look has passed (sb.Look); a commit that git made of a file saved since (_astray), with a find in it, is taken back, and
    made again once that is out, sb.TRIES times in all, and so is one that has a file as removed which was gone for a moment only
    (_came_back), or, where git does not let the branch go back, with that file in a commit on top. One it was found in and could not be taken out of is left out, its entry
    HEAD's again.
    <on_write> is called just before that look, the call's first write; <on_staged>, just before `git commit`, with
    {path: the blob the index holds for it, or None for a staged removal} over the paths the commit is about to name."""
    out = {"status": "nothing", "sha": None, "paths": [], "hook_paths": [], "error": None}
    lock = os.path.join(root, sb.text(sb.git(root, "rev-parse", "--git-path", "index.lock")))
    if os.path.lexists(lock):
        return dict(out, status="locked")
    left_out = set(exclude)
    paths = [p for p in status(root)["artifact"] if p not in left_out]
    if not paths:
        return out
    held = _g1_in_progress(root)  # a merge's commit would carry what this stages, and a revert would be committed through
    if held:
        return dict(out, status="in-progress", error=held)
    for p in paths:  # as store_blob does for the session branch and a landing
        if os.path.isfile(os.path.join(root, p)) and not os.path.islink(os.path.join(root, p)):
            with open(os.path.join(root, p), "rb") as fh:
                sb.refuse_pointer(p, fh.read())
    if on_write:
        on_write()
    stood = [p for p in paths if _there(root, p)]
    gone = [p for p in paths if p not in stood]
    if gone:  # one whose removal is staged was removed by somebody
        had, on = _index_entries(root, gone), sb.rev(root, "HEAD")
        at = _entries_of(root, on, gone) if on else dict.fromkeys(gone)
        stood += _back(root, [p for p in gone if had[p] or at[p] is None])
    look, held = sb.Look(root, paths, [sb.rev(root, "HEAD")]), {}
    back = look.through()
    refused, earlier = [], []

    def ended():
        done = _after_commit(root, list(entries), before)
        done["paths"] += [p for p in dict.fromkeys(earlier) if p not in done["paths"]]
        return dict(out, status="committed", **done)

    def store(some):
        r = _stage(root, some, [p for p in some if p in stood])
        if r.returncode != 0:
            refused.append(r)
            return {}
        now = _index_entries(root, some)
        held.update(now)
        return {p: e and e[1] for p, e in now.items()}
    for more in range(sb.TRIES, -1, -1):
        held.clear()
        stored = look.stored([p for p in paths if p not in back], store)
        if refused:
            r = refused[0]
            return dict(out, status="locked") if os.path.lexists(lock) else dict(out, status="failed", error=_first_line(r, error=True))
        _unstage(root, {p: e for p, e in held.items() if p not in stored})
        changed = staged_entries(root, list(stored))
        entries = {p: held[p] for p in stored if p in changed}
        if not entries:
            return out
        on, before = sb.rev(root, "HEAD"), sb.both_sides(sb.git(root, "diff", "--cached", *sb.RAW))
        if on_staged:
            on_staged({p: e and e[1] for p, e in entries.items()})
        r = sb.git(root, "commit", "-q", "-m", message, "--", *_literal(entries), check=False)
        if r.returncode != 0:
            return dict(out, status="failed", error=_first_line(r))
        sha, last = _made_on(root, on)
        if more and _came_back(root, entries, sha):
            if not _take_back(root, on, sha, last, GONE):  # it stands, so the index follows it, a file a hook added to it too
                earlier += _carries(root, sha)
                _after_commit(root, list(entries), before)
            continue
        astray = [p for p, e in _astray(root, entries, sha).items() if e and not look.passes(p, e[1])]
        if not astray:
            return ended()
        if not _take_back(root, on, sha, last):
            for p in astray:  # the push says it
                sb.LOOKED.pop(p, None)
            return ended()
        still = look.through(astray) if more > 1 else astray  # those that stray to the last stay out, and the others go
        _unstage(root, _index_entries(root, still))
        back += still
    return dict(out, status="failed", error="something else writes %s each time it is committed" % astray[0])


def push_check(root, branch, default, session_branch=None, measure=None, default_ref=None):
    """specs-repo-git §4 step 5's three conditions, in its order, before a push of <branch>: row None where all hold,
    else the §6 row of the first that fails -- not-ours (neither the default branch, nor a plugin branch, nor the
    session branch); no-remote; the four states that leave nowhere to push, elsewhere (remote: where the user's
    configuration pushes it), remote-deleted (ls-remote, 30 s, exits 2 for a branch read as pushed; where it names a commit
    this clone holds, origin/<branch> is moved to it, as a fetch would, since a clone whose refspecs leave the branch out
    never moves it), refused-before
    (record and record_kind: the push-refusal file, else the configuration key; date) and origin-lacks (a plugin
    branch read as never pushed); then scope (push_scope's result, whose failed commit the row names). set_upstream:
    -u where the branch has no upstream, or one under another branch's name on a remote. <measure>, where given,
    measures push-scope in push_scope's place, last as step 5 orders it, and returns None where it could not run --
    start's, which reports that itself; the row is then unmeasured, which no §6 line renders, and nothing is
    pushed. Where <branch> is <session_branch>, §8.4's three differences: the first condition holds, a remote that
    deleted it does not stop the push (no ls-remote is asked), and push-scope counts <default_ref> as published."""
    out = {"row": None, "remote": None, "record": None, "record_kind": None, "date": None, "scope": None,
           "set_upstream": False}
    session = session_branch is not None and branch == session_branch
    plugin = branch_key(branch, [])["plugin_branch"] and branch not in (default, session_branch)
    if branch not in (default, session_branch) and not plugin:
        return dict(out, row="not-ours")
    if sb.git(root, "remote", "get-url", "origin", check=False).returncode != 0:
        return dict(out, row="no-remote")
    elsewhere = sb.config(root, "branch.%s.pushRemote" % branch) or sb.config(root, "remote.pushDefault")
    if elsewhere and elsewhere != "origin":
        return dict(out, row="elsewhere", remote=elsewhere)
    own = "refs/remotes/origin/" + branch
    upstream = sb.text(sb.git(root, "for-each-ref", "--format=%(upstream)", "refs/heads/" + branch))
    tracking = sb.git(root, "show-ref", "--verify", "-q", own, check=False).returncode == 0
    if not session and (upstream == own or (not upstream and tracking)):
        gone = sb.git_bounded(root, LS_REMOTE_CAP, "ls-remote", "--exit-code", "--heads", "origin", "refs/heads/" + branch)
        if gone.returncode == 2:
            return dict(out, row="remote-deleted")
        named, _, ref = sb.text(gone).partition("\t")
        was = sb.rev(root, own)
        if gone.returncode == 0 and ref == "refs/heads/" + branch and was and named != was and sb.rev(root, named):
            sb.git(root, "update-ref", own, named, was, check=False)
    date = sb.refusal_record(root, branch)
    if date is not None:
        path = sb.refusal_path(root, branch)
        kind, record = (("file", path) if path and os.path.isfile(path)
                        else ("config", "branch.%s.workflowsPushRefused" % branch))
        return dict(out, row="refused-before", record=record, record_kind=kind, date=date or "an earlier run")
    if plugin and upstream != own and not tracking:
        return dict(out, row="origin-lacks")
    scope = measure(root, branch) if measure else push_scope(root, branch, default_ref if session else None)
    if scope is None:
        return dict(out, row="unmeasured")
    if not scope["in_scope"]:
        return dict(out, row="scope", scope=scope)
    merge, remote = sb.config(root, "branch.%s.merge" % branch), sb.config(root, "branch.%s.remote" % branch)
    return dict(out, set_upstream=not (merge and (remote == "." or merge == "refs/heads/" + branch)))


def _record_refusal(root, branch):
    """specs-repo-git §4 step 6: the push-refusal record, the file holding the date `date +%Y-%m-%d` prints (the local
    date), else the configuration key; where neither can be written, record_error is the configuration write's."""
    path = sb.refusal_path(root, branch)
    today = time.strftime("%Y-%m-%d")
    try:
        if path is None:
            raise OSError("git names no common directory")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(today + "\n")
        return {"recorded": "file", "record": path, "record_error": None}
    except OSError:
        pass
    key = "branch.%s.workflowsPushRefused" % branch
    r = sb.git(root, "config", key, today, check=False)
    if r.returncode == 0:
        return {"recorded": "config", "record": key, "record_error": None}
    return {"recorded": None, "record": None, "record_error": _first_line(r, error=True)}


def push(root, branch, set_upstream, src=None):
    """specs-repo-git §4 steps 5-6: `push --porcelain [-u] origin refs/heads/<branch>` -- in full where the branch is here,
    since git refuses the plain name beside a tag of it -- capped at 60 s, its outcome read from the
    --porcelain status line for refs/heads/<branch> alone, never from the exit status or the server's text: pushed for
    a flag in PUSHED_FLAGS; rejected for [rejected], which the replay settles; refused for [remote rejected] with a
    reason that is not TRANSIENT, which writes the push-refusal record (recorded: file, config or None; record; and
    record_error where neither could be written); failed otherwise -- a transient reason, another status, none, or
    the cap -- reason the status line's summary, git's first error line, or the capped push's words. With <src>, a
    commit, the landing's refspec push (§4 step 1, ruling C2): `push --porcelain origin <src>:refs/heads/<branch>`,
    which moves no local branch, its outcome read the same way."""
    lines = _load_module("specs_git_lines")
    out = {"outcome": "failed", "reason": None, "recorded": None, "record": None, "record_error": None}
    if src is None:
        target = "refs/heads/" + branch if sb.rev(root, "refs/heads/" + branch) else branch
    else:
        target = "%s:refs/heads/%s" % (src, branch)
    was, ours = sb.rev(root, "refs/remotes/origin/" + branch), src or sb.rev(root, "refs/heads/" + branch)  # as it is pushed
    p = sb.git_bounded(root, CAP, "push", "--porcelain", *(["-u"] if set_upstream else []), "origin", target)
    if p.returncode == 124:
        return dict(out, reason=lines.T["text.push-capped"])
    found = sb._porcelain_line(p.stdout, "refs/heads/" + branch)
    if found is None:
        return dict(out, reason=_first_line(p, error=True))
    flag, summary = found.split("\t")[0], _summary(found)
    if flag in PUSHED_FLAGS:
        if was and ours and was != ours:  # git moves no ref the clone's refspecs leave out; one it moved stays (_ha_push)
            sb.git(root, "update-ref", "refs/remotes/origin/" + branch, ours, was, check=False)
        return dict(out, outcome="pushed")
    if summary.startswith("[rejected]"):
        return dict(out, outcome="rejected", reason=summary)
    refused = _remote_refusal(summary)
    if refused is not None:
        return dict(out, outcome="refused", reason=refused, **_record_refusal(root, branch))
    return dict(out, reason=summary)


def _summary(porcelain):
    """A --porcelain status line's bracketed summary and its reason, its third field; None for no line."""
    fields = (porcelain or "").split("\t", 2)
    return fields[2] if len(fields) == 3 else None


def _remote_refusal(summary):
    """specs-repo-git §4 step 6's first bullet over a status line's <summary>: the reason in parentheses where it is a
    refusal -- [remote rejected] with a reason that does not begin with one of TRANSIENT -- else None."""
    if not (summary or "").startswith("[remote rejected]"):
        return None
    why = summary[len("[remote rejected]"):].strip()
    why = why[1:-1] if why.startswith("(") and why.endswith(")") else why
    return None if why.startswith(TRANSIENT) else why


def _row_line(lines, row, f):
    """specs-repo-git §6's line for <row>, from the facts <f>: sha7, files, branch, default and specs (<SPECS_PATH> as
    the run holds it, and the checkout the refused rows' remedy reads its free session-files branch and its worktrees
    in), and as the row needs them -- remote; record, record_kind (file, config, or None for a refusal
    step 6 could not record), record_error and date; reason; error (Commit failed, and session-not-run's stderr line);
    scope (push_check's), subject (its failed commit's) and hook (the paths a pre-commit hook added to this run's own
    commit, naming the hook variant). In session-branch mode (§8): session_branch, where <branch> is the session
    branch, which the refused rows' remedy names in its own form; scope's branch-path failure, in §6's session-branch
    form, naming the merge commit where failed.sha holds one; F, pushed-session's count; and sync, whose
    conflicts give rejected -- here only the session branch's push-rejected row (§8.4; a replay's rows are
    _replay_line's) -- its conflict ending. mode_on and identity: a push refused on the default branch outside the
    mode, whose remedy says the mode turns on, under <identity>'s session branch or, with none, the no-identity
    words."""
    T = lines.T
    v = {"<sha7>": f.get("sha7"), "<N>": f.get("files"), "<branch>": f.get("branch"), "<default>": f.get("default"),
         "<SPECS_PATH>": f.get("specs"), "<identity>": _identity(f.get("session_branch"))}
    t, tail = T["row.session-rejected" if row == "rejected" else "row." + row], ""
    if row == "remote-deleted" and f.get("branch") == f.get("default"):
        tail = lines.fill("row.remote-deleted.default-tail", {"<SPECS_PATH>": lines.sq_path(f.get("specs") or "")})
    elif row == "elsewhere":
        v["<remote>"] = f.get("remote")
    elif row == "failed":
        v["<reason>"] = f.get("reason")
    elif row == "commit-failed":
        v["<the first line of git's error or the hook's output>"] = f.get("error")
    elif row == "in-progress":  # the marker or unmerged path commit_session_files names as its error
        v["<path>"] = f.get("error")
    elif row == "session-not-run":
        v["<the first line of its stderr>"] = f.get("error")
    elif row == "pushed-session":
        v["<F>"] = f.get("F")
    elif row == "rejected":
        origin = "origin/" + (f.get("session_branch") or "")
        if any(c.get("source") == origin for c in (f.get("sync") or {}).get("conflicts") or []):
            t = _swap(t, "; a later run takes them in and pushes", T["row.session-rejected.conflict-ending"])
    elif row in ("refused-before", "push-refused"):
        v.update({"<record>": f.get("record"), "<date>": f.get("date"), "<the reason in parentheses>": f.get("reason")})
        if row == "push-refused":
            v["<the refusal>"] = _refusal(lines, row, f)
        else:
            v["<the remedy>"] = _refused_remedy(lines, row, f)
        if f.get("record_kind") == "config":
            t = t.replace("<record>", T["app.record-key"])
    elif row == "scope":
        failed = f["scope"]["failed"]
        if failed["reason"] == "branch-path":  # §8.4: the session branch's whole change names <path>
            t = T["row.scope.branch-path"]
            v.update({"<path>": failed["path"], "<merge sha7>": (failed["sha"] or "")[:7] or None,
                      "<subject>": f.get("subject")})
        elif f.get("hook"):
            t = T["row.scope.hook"]
            v.update({"<path>": f["hook"][0], "<M-1>": str(len(f["hook"]) - 1) if len(f["hook"]) > 1 else None})
        else:
            if failed["reason"] == "merge":
                t = _swap(t, "which carries <path>", T["row.scope.merge"])
            elif failed["path"] is None:
                t = _swap(t, "which carries <path>", T["row.scope.no-file"])
            v.update({"<sha7>": [f.get("sha7"), failed["sha"][:7]], "<subject>": f.get("subject"), "<path>": failed["path"]})
    return lines.joined(lines.fill(t, v), tail)


def _refused_remedy(lines, row, f):
    """specs-repo-git §6's <the remedy> of a push origin refused, for <row> and <f>, _row_line's: the commits put on a
    branch of their own by one line, whose last steps run in the worktree that has <branch> checked out where that is
    another one (_refused_elsewhere), then the record's removal; for the session branch, never stood on, that removal
    alone, since no reset is named for it; and, on a run that turns the mode on, that the mode takes the files from the next run on."""
    T = lines.T
    v = {"<branch>": f.get("branch"), "<SPECS_PATH>": f.get("specs"), "<record>": f.get("record"),
         "<identity>": _identity(f.get("session_branch"))}
    v["<the record's removal>"] = lines.fill("app.record-unset" if f.get("record_kind") == "config" else "app.record-rm", v)
    if f.get("session_branch"):
        return lines.fill("app.session.refused-remedy", v)
    if row == "push-refused" and f.get("mode_on"):  # this run is the one that turns the mode on
        t = T["app.mode-on"] if f.get("identity") else _swap(T["app.mode-on"], "session/<identity>", T["app.mode-on.no-identity"])
        return lines.fill(t, dict(v, **{"<identity>": f.get("identity")}))
    elsewhere = _refused_elsewhere(f.get("specs"), f.get("branch"))
    v["<path>"] = lines.shell_path(elsewhere) if elsewhere is not None else None
    v["<that worktree>"] = "<that worktree>"  # the person's to put in: as it stands, the command finds no such folder
    v["<YYYY-MM-DD>"] = _free_day(f.get("specs"), "session-files-")  # the lowest free name, read before it prints
    return lines.fill("remedy.refused" if elsewhere is None else "remedy.refused.elsewhere", v)


def _appends(lines, f):
    """specs-repo-git §6's session-branch appends to the outcome line, in §6's order: the created clause
    (f's created, where f names a session branch), sync.conflict by source -- <default-ref>'s paths, then
    origin/<session branch>'s, each in sync.conflicts' order -- sync.error, each unsettled path then the closing clause
    once, those a filter covers (filtered) and those something else was writing (busy) after them in clauses of their own, each folder gone from <default> that the
    session branch would bring back (gone, sb.folders_gone's), the default branch's own commits (ahead, or stays), and unsupported where f's mode is. f: specs, default, default_ref, session_branch, branch (where
    the files stay, for unsupported), mode, and the last sb.commit's sync, unsettled, ahead and stays. The declined append,
    which §6 puts after these, is _declined's, which finish_end and the blocked rows add. The blocked rows and a line on
    a detached HEAD pass the created clause's facts alone, since §6 gives them no other session append; the misrooted
    row takes none, the declined append included."""
    T, out = lines.T, []
    branch = f.get("session_branch")
    v = {"<identity>": _identity(branch), "<default>": f.get("default"), "<SPECS_PATH>": f.get("specs"),
         "<the script's path>": SB_SCRIPT, "<specs-git.py's path>": lines.sq_path(SG_SCRIPT)}
    if branch and f.get("created"):
        out.append(lines.fill("app.session.created", dict(v, **{"<base short sha>": f["created"]})))
    sync = f.get("sync") or {}
    if branch:
        out.append(_conflict_clause(lines, "app.session.conflict-default", f.get("default_ref"), sync, v))
        out.append(_conflict_clause(lines, "app.session.conflict-origin", "origin/" + branch, sync, v))
        if sync.get("error"):
            out.append(lines.fill("app.session.sync-error", dict(v, **{"<sync.error>": " ".join(str(sync["error"]).split())})))
        def left(tid, path):  # the command's operand, pasted as one shell word
            return lines.fill(tid, dict(v, **{"<path>": path, lines.placeholder(tid, "<session/"): lines.shell_path(
                "%s:%s" % (branch, path))}))

        through, busy = f.get("filtered") or [], f.get("busy") or []  # git shows what the filter made of the first, never the file
        plain = [path for path in f.get("unsettled") or [] if path not in through and path not in busy]
        out.extend(left("app.session.unsettled", path) for path in plain)
        if plain:
            out.append(T["app.session.unsettled.close"])
        out.extend(left("app.session.unsettled.filtered", path) for path in through)
        if through:
            out.append(lines.fill("app.session.unsettled.filtered.close", v))
        if busy:
            out.append(lines.fill("app.session.unsettled.busy", dict(v, **{"<path>": busy})))
        for folder, paths in (f.get("gone") or {}).items():
            out.append(lines.fill("app.session.folder-gone", dict(v, **{"<folder>": lines.shown_path(folder), "<path>": paths})))
        if f.get("stays"):
            stays = f["stays"]
            out.append(lines.fill("app.session.stays", dict(v, **{"<K>": len(stays["commits"]), "<sha7>": [c[:7] for c in stays["commits"]],
                                                              "<path>": stays["paths"], "<SPECS_PATH>": lines.sq_path(f.get("specs") or "")})))
        if f.get("ahead"):
            out.append(lines.fill("app.session.ahead", dict(v, **{"<K>": len(f["ahead"]), "<sha7>": [c[:7] for c in f["ahead"]],
                                                              "<SPECS_PATH>": lines.sq_path(f.get("specs") or "")})))
    if f.get("mode") == "unsupported":
        out.append(lines.fill("app.session.unsupported", {"<branch>": f.get("branch")}))
    return lines.joined(*out)


def _conflict_clause(lines, tid, source, sync, v):
    """§6's sync.conflict clause <tid> for the paths <sync>'s conflicts give <source>, in their order; '' where none."""
    paths = _unique([c["path"] for c in (sync or {}).get("conflicts") or [] if c.get("source") == source])
    return lines.fill(tid, dict(v, **{"<path>": paths})) if paths else ""


def _append_facts(specs, rec, branch, session=None):
    """_appends' facts for a line on <branch>: the run's from its record <rec> -- the session branch only where the mode
    is on, the creation a call other than §3.4's flush made -- and <session>, the last sb.commit's sync, unsettled and
    ahead."""
    on = rec.get("mode") == "on"
    return dict({"specs": specs, "default": rec.get("default"), "default_ref": rec.get("default_ref"),
                 "session_branch": rec.get("session_branch") if on else None,
                 "created": rec.get("session_branch_created"), "mode": rec.get("mode"), "branch": branch},
                **(session or {}))


def _waiting(lines, specs, m, d):
    """The values of session.waiting, specs-repo-git §8.1's line, printed where the mode <m>, sb.mode's, goes on with the session
    branch used so far though the initials name another, which waits until that one has landed on <d>'s default branch -- with the
    files it holds itself, where it stands here with some."""
    return {"<identity>": _identity(m["branch"]), "<initials>": _identity(m["waiting"]), "<default>": d["default"],
            "<that branch>": m["waiting"] if sb.unlanded(specs, m["waiting"], d["default"]) else None,
            lines.placeholder("session.waiting", "<merge session"): 0 if d["remote"] == "origin" else 1}


def _mode_on_facts(specs, mode, branch, default):
    """The facts a push refused on <branch> needs for specs-repo-git §6's mode-on remedy: where <branch> is the default
    branch and the mode is off, the refusal's record turns it on from the next run (§8.1), under the identity §8.1
    resolves; else none. Read only where a push was refused."""
    if branch is None or branch != default or mode not in (None, "off"):
        return {}
    return {"mode_on": True, "identity": sb.identity(specs, default)[0]}


def _specs_half(line):
    """The SPECS_PATH half of session-hygiene §7's Environment: line: SPECS_PATH's real path and its origin, the origin
    redacted (_redact_env_line) -- so a line an earlier release recorded, naming origin's URL whole, compares equal to
    the one this release prints of the same origin, and two lines compare by their redacted forms alone."""
    return _redact_env_line(line).partition("), REPOS_PATH=")[0]


def _values(line):
    """An Environment: line's values, as env.changed names them: the line without its label, its origin redacted
    (_redact_env_line), so the notice never names a credential a recorded line held."""
    line = _redact_env_line(line)
    return line[len("Environment: "):] if line.startswith("Environment: ") else line


def _g0_block(lines, specs, default):
    """specs-repo-git §5's G0 block for the checkout at <specs>: its HEAD's sha7, the lowest free rescue branch name,
    and the default branch to rejoin -- where there is none, the first local branch in the safe class; where there is
    neither, the If ignored part names none (g0.if_ignored.no-rejoin). Where HEAD is on a branch, which G0 holds only for
    a name outside §3.2's safe class (_head_branch), its Found, Not done and If ignored parts are the g0.unsafe ones,
    which name no branch."""
    sha = sb.text(sb.git(specs, "rev-parse", "HEAD"))
    # lstrip=2, never :short -- which prints heads/<name> where a tag shares the name: the branch's own name
    heads = sb.text(sb.git(specs, "for-each-ref", "--format=%(refname:lstrip=2)", "refs/heads")).splitlines()
    rejoin = default or next((b for b in heads if safe_branch(b)), None)
    values = {"<SPECS_PATH>": specs, "<sha7>": sha[:7], "<YYYY-MM-DD>": _free_day(specs, "rescue/"), "<branch>": rejoin or ""}
    block = lines.fill("g0", values)
    unsafe = sb.git(specs, "symbolic-ref", "-q", "HEAD", check=False).returncode == 0
    if unsafe:
        block = _block_part(block, "Found:", lines.fill("g0.unsafe.found", values))
        block = _block_part(block, "Not done:", lines.T["g0.unsafe.not_done"])
    if rejoin is None:
        block = _block_part(block, "If ignored:", lines.T["g0.unsafe.if_ignored.no-rejoin" if unsafe
                                                          else "g0.if_ignored.no-rejoin"])
    elif unsafe:
        block = _block_part(block, "If ignored:", lines.fill("g0.unsafe.if_ignored", values))
    return block


def _unique(paths):
    out = []
    for p in paths:
        if p not in out:
            out.append(p)
    return out


def _view(specs, rec, declined=()):
    """What step 7 renders from a record besides the row: the declined paths (the record's, then the call's), each as git at
    <specs> spells it (session-branch.py's as_git), and the §5 block of a guard its start fired (G0's prints with the
    blocked row instead) with the paths that block lists."""
    rec = rec or {}
    return {"declined": _unique(sb.as_git(specs, list(rec.get("declined") or []) + list(declined))),
            "guard_block": None if rec.get("specs_git") == "blocked" else rec.get("guard_block"),
            "guard_paths": list(rec.get("guard_paths") or [])}


def _landed(root, pending):
    """The commit a pending end_commit -- saved just before `git commit` -- is about, where it landed: the tip of its
    branch, whose one parent is the base saved then and which holds, for every path the commit was about to name,
    exactly the blob the index held for it then (a staged removal: no blob at all). Never its message, which a
    prepare-commit-msg or commit-msg hook may rewrite. Its facts as end_commit holds them, hook_paths the paths it
    carries that it was not about to name; None where that commit was not made."""
    tip = sb.rev(root, "refs/heads/" + pending.get("branch", ""))
    staged = pending.get("staged") or {}
    if tip is None or tip == pending.get("base") or not staged:
        return None
    if sb.text(sb.git(root, "rev-list", "--parents", "-n", "1", tip)).split()[1:] != [pending.get("base")]:
        return None
    if any(sb.blob(root, tip, path) != blob for path, blob in staged.items()):
        return None
    carried = _commit_paths(root, tip)
    return {"sha7": tip[:7], "files": len(carried), "branch": pending["branch"], "paths": carried,
            "hook_paths": [p for p in carried if p not in staged]}


def _landed_session(root, rec):
    """In session-branch mode, the run's commits a pending end_commit is about -- {branch, base, session}, saved just
    before the run's first §8.2 commit, base the session branch's tip then, or None where it did not exist -- where any
    landed: the non-merge commits on the branch that neither <base>, the record's <default-ref> nor origin's copy of the
    branch holds (§8.2 step 3's merges bring theirs in). Their facts as end_commit holds them: sha7 the newest, files
    every path they and the record's session_commits change, the session facts empty (the commit's own output is lost), and, where <base> was None,
    created -- the commit the branch was created at, the oldest's parent. None where none landed."""
    pending = rec["end_commit"]
    branch = pending.get("branch") or ""
    tip = sb.rev(root, "refs/heads/" + branch)
    if tip is None or tip == pending.get("base"):
        return None
    nots = [x for x in (pending.get("base"), rec.get("default_ref"), "refs/remotes/origin/" + branch) if x and sb.rev(root, x)]
    commits = sb.text(sb.git(root, "rev-list", "--no-merges", tip, "--not", *nots)).split()
    if not commits:
        return None
    paths = _unique([p for x in rec.get("session_commits") or [] for p in x["paths"]]
                    + [p for c in reversed(commits) for p in _commit_paths(root, c)])
    created = None if pending.get("base") else (sb.rev(root, commits[-1] + "^") or "")[:7] or None
    return {"sha7": commits[0][:7], "files": len(paths), "branch": branch, "paths": paths, "hook_paths": [],
            "session": {}, "created": created}


def _end_result(**kw):
    out = {"print": [], "line": None, "row": None, "sha7": None, "files": None, "branch": None, "pushed": False,
           "next": None, "record": None, "error": None, "tail_missing": []}
    out.update(kw)
    return out


def _replay_next(specs, command, branch, set_upstream, for_="end", started=None):
    """The call a rejected push hands the run (specs-repo-git §4 step 6): the replay, in a Bash call of its own, and
    the same with --timed-out where the harness ends that call at its timeout. <for_>: end, or start for §3.4's.
    <started>, so the replay reads and writes the record the call that hands it over did (P19): for end, the end's
    --started, repeated; for start, the record's own started, whether or not the start call was given one, as every
    start-side next names it (_resume_next)."""
    run = "python3 %s --specs %s replay --for %s --command %s --branch %s%s%s" % (
        shlex.quote(os.path.abspath(__file__)), shlex.quote(specs), for_, shlex.quote(command), shlex.quote(branch),
        " --set-upstream" if set_upstream else "", " --started " + shlex.quote(started) if started else "")
    return {"run": run, "timeout_ms": REPLAY_TIMEOUT_MS, "on_timeout": run + " --timed-out"}


def _resume_next(command, args, budget=None, started=None):
    """The call that goes on with a start the replay or a budget stop interrupted: start --resume, repeating the start
    call's --specs, every --key in order, --commit-key and --register-rebuild as the record's <args> hold them, so the
    resume passes resumable's argument test, and --budget where the record's <budget> holds one (a start call's that
    was not the default) -- how the preflight is split across calls, which no argument test reads -- and --started
    <started>, the record's own, whether or not the call was given one, so the resume goes on with that record
    (state.find, specs-repo-git §3.5) however long after it is made: past resumable's 15 minutes it starts afresh and
    takes that record over, never setting it aside; in a Bash call of its own, start's 600 s, nothing to run on a
    timeout."""
    return {"run": _start_call(command, args, budget, started, resume=True), "timeout_ms": START_TIMEOUT_MS,
            "on_timeout": None}


def _start_call(command, args, budget=None, started=None, rerun=False, resume=False, ended=()):
    """A start call as one line of shell words, every value quoted: --specs, every --key in order, --commit-key and
    --register-rebuild as <args> hold them, --budget where <budget> is not None, --started <started>, then --rerun,
    --resume, and one --ended for each stamp of <ended> (§3.5's answer call), in that order."""
    parts = ["--specs", args.get("specs") or "", "start", "--command", command]
    for key in args.get("keys") or []:
        parts += ["--key", key]
    for flag, field in (("--commit-key", "commit_key"), ("--register-rebuild", "register_rebuild")):
        if args.get(field):
            parts += [flag, args[field]]
    if budget is not None:
        parts += ["--budget", "%g" % budget]
    if started:
        parts += ["--started", started]
    parts += (["--rerun"] if rerun else []) + (["--resume"] if resume else [])
    for stamp in ended:
        parts += ["--ended", stamp]
    return " ".join(["python3", shlex.quote(os.path.abspath(__file__))] + [shlex.quote(p) for p in parts])


def _stop(run, row, printed, line):
    """An outcome of §4 step 1 -- superseded, misrooted, blocked or silent: what it prints, the record removed. A blocked row's
    <line> already carries §6's declined append where it takes one (_declined, _declined_checked); the misrooted row
    takes none, so no git status runs in a path the run has found wrong (§6), and the silent no-op prints no line of its
    own. The lines run["hand_pre"] holds -- [M4]'s Stopped before the handoff ran lines and the Declined by the user
    lines of --later declines no call printed (_owed_lines) -- come first, on every outcome; then a line
    run["pre"] holds by then -- a --declined-from file end could not read --, save on the silent no-op, which prints
    none of them; then the end.tail-missing lines run["tail_pre"] holds (end --profile, specs-repo-git §6), on every
    outcome, the silent no-op's too, which prints those two kinds alone."""
    _remove(run)
    silent = not printed
    printed = _pre(run) + list(printed) if printed else list(run.get("tail_pre") or [])
    if silent:  # [M4]: a handoff's line is owed on the silent no-op too, ahead of the tail's
        printed = list(run.get("hand_pre") or []) + printed
    return _end_result(print=printed, line=line, row=row, record=run["record"])


def _pre(run):
    """The lines a run prints before its outcome line: the lines run["hand_pre"] holds, [M4]'s and the --later
    declines' (_owed_lines), then run["pre"], then the end.tail-missing lines run["tail_pre"] holds."""
    return list(run.get("hand_pre") or []) + list(run.get("pre") or []) + list(run.get("tail_pre") or [])


def _owed_lines(lines, rec):
    """The phase-handoff §4.1 lines end owes the handoffs of <rec>, a record a start of the script made, for each
    handoff_consent entry in the record's order (§4.3's *Where the script records the answer*), and the paths it adds
    to its declined list: (print, declined). [M4]: the Stopped before the handoff ran line for an entry holding the
    answer 1 -- an answer the run did not close with --not-run -- that no handoff act call acted on (acted false),
    <artifacts> the paths handoff answer recorded with that answer (lines.artifacts); an entry acted on prints none,
    whatever row act reached, and so does a closed answer, an entry no answer reached and an entry holding no paths. And
    the Declined by the user line for an entry holding the answer 2 or 3 that handoff answer recorded with --later
    (later true) and no call recorded again without it -- the decline no call printed -- <artifacts> the paths that call
    recorded, <default> the record's default, or main where the run's start resolved none, <next-phase-clause> the
    hand.next. value of the class its prepare call recorded, those paths added to declined as specs-git.py's declined
    adds them; an entry with no later field (an earlier release's) prints none. Nothing here raises, since end calls this
    before its try (specs-repo-git §1 rule 5): an entry this cannot render -- no mapping, paths that are no list of
    paths, a decline's class with no hand.next. template -- is skipped, whichever its answer, and a handoff_consent that
    is no mapping holds none. Each line takes the prefix naming the entry's label where it has one (lines.labelled).
    ([], []) for a record no start of the script made."""
    if not isinstance(rec, dict) or not rec.get("started_by_script"):
        return [], []
    out, declined, consent = [], [], rec.get("handoff_consent")
    for label, entry in consent.items() if isinstance(consent, dict) else ():
        paths = entry.get("paths") if isinstance(entry, dict) else None
        if not paths or not isinstance(paths, list) or not all(isinstance(p, str) for p in paths):
            continue
        try:
            if entry.get("answer") == 1 and not entry.get("acted"):
                out.append(lines.labelled(lines.fill("hand.not-acted", {"<artifacts>": lines.artifacts(paths)}), label))
            elif entry.get("answer") in (2, 3) and entry.get("later") is True:
                out.append(lines.labelled(lines.fill("hand.declined", {
                    "<artifacts>": lines.artifacts(paths), "<default>": rec.get("default") or "main",
                    "<next-phase-clause>": lines.PH_T["hand.next." + str(entry.get("class"))]}), label))
                declined += [p for p in paths if p not in declined]
        except Exception:  # an entry this cannot render
            continue
    return out, declined


def _put(run, rec):
    """<rec> saved as the run's record: at run["record_path"], the file --started named (state.find), else at
    <command>.json (P19). Every save end, its replay and declined make goes through here."""
    run["state"].save(run["session"], run["command"], rec, at=run.get("record_path"))


def _remove(run):
    """The folder of a handoff's answers taken away where the question it was made for was never answered
    (specs_git_handoff.forget_answers_of); the run's record removed, at run["record_path"] (else <command>.json); then, where that was <command>.json,
    the newest record of the same command parked for this run (state.unpark) restored, its protects as it stands, or
    dropped where §3.5's open-run test no longer finds that run on HEAD's branch (_parked_keep)."""
    state, session, command = run["state"], run["session"], run["command"]
    at = run.get("record_path")
    consent = (state.load(session, command, at=at) or {}).get("handoff_consent")
    for entry in consent.values() if isinstance(consent, dict) else ():
        if isinstance(entry, dict) and entry.get("look"):
            _load_module("specs_git_handoff").forget_answers_of(entry)
    state.remove(session, command, at=at)
    if at is None or at == state.path(session, command):
        state.unpark(session, command, keep=_parked_keep)


def _declined(run, view):
    """specs-repo-git §6's declined append, the last of a line's appends: the paths of <view>'s declined list that
    status() still lists, in phase-handoff §4.1's <artifacts> form, less what looks like a secret in a name (_Look.name); ''
    where none was declined or none is listed."""
    if not view["declined"]:
        return ""
    listed = status(run["specs"])
    still = set(listed["artifact"]) | set(listed["other"])
    named = [p for p in view["declined"] if p in still]
    return run["lines"].fill("app.declined", {"<path>": run["lines"].artifacts([_Look.name(p) for p in named])}) if named else ""


def _declined_checked(run, rec, view):
    """_declined on the Blocked (G0) row of a run whose start set specs_git: blocked, where the end tests neither the
    gate nor the run's environment (§4 step 1: the flag is tested first): only where the SPECS_PATH half of the
    Environment: line printed now is the one the record <rec> holds, so git status runs in the repository the start
    checked; '' elsewhere, and where that line or git status cannot run (§6). Wherever it returns '', the row prints as
    it did before the append existed; exit 0 whatever --specs names."""
    try:
        if not rec.get("env_line") or _specs_half(env_line(run["specs"])) != _specs_half(rec["env_line"]):
            return ""
        return _declined(run, view)
    except NotRun:
        return ""


def finish_end(run, row, line, view, commit=None, branch=None, pushed=False, hook=()):
    """specs-repo-git §4 step 7 from a row's <line>: the appends in §6's order -- the declined one last (_declined) --
    then the §5 block a guard's record repeats, then, where the push-scope row's hook variant names <hook>, the hook
    line for those of them the block or the declined paths name; the record removed. <run> holds state, lines, specs,
    session, command, record, and pre (lines printed before the outcome line)."""
    lines = run["lines"]
    line = lines.joined(line, _declined(run, view))
    printed = _pre(run) + [line]
    if view["guard_block"]:
        printed.append(view["guard_block"])
    swept = [p for p in hook if p in set(view["guard_paths"]) | set(view["declined"])]
    if swept:
        printed.append(lines.fill("app.hook-line", {"<path>": swept, "<sha7>": commit["sha7"]}))
    _remove(run)
    commit = commit or {}
    return _end_result(print=printed, line=line, row=row, sha7=commit.get("sha7"), files=commit.get("files"),
                       branch=branch, pushed=pushed, record=run["record"])


def _end_view(lines, rec, view, default, specs, stay, committed):
    """<view> with the G1 block the run's end repeats in the form specs-repo-git §5 gives the end (_g1_landing): the
    landing form where <stay>, the stay the end's landing ran on, stands; the plain block where none does; under a run
    typed mid-run, the mid-run form; its Not done by <committed>, whether the end committed the run's whole change. A
    G2 block in its mid-run form under a run typed mid-run (_g2_midrun), else as it is; none, as it is. G1's is made over
    the start's paths that are still uncommitted, none where none is, and the view keeps the start's list. A G1 or G2
    block's Fix switch to <default> is judged again (_make_default_fix)."""
    rec = rec or {}
    top = rec.get("specs") or specs
    if view.get("guard_block"):
        view = dict(view, guard_block=_fix_alone(lines, view["guard_block"]))
    if view.get("guard_block") and rec.get("guard") == "G2" and rec.get("midrun"):
        return dict(view, guard_block=_g2_midrun(lines, view["guard_block"], rec["midrun"]))
    if view.get("guard_block") and rec.get("guard") == "G2":
        return dict(view, guard_block=_make_default_fix(lines, top, default, rec.get("default_ref"), view["guard_block"]))
    if not view.get("guard_block") or rec.get("guard") != "G1":
        return view
    block, paths, marker, unread = view["guard_block"], view["guard_paths"], rec.get("guard_in_progress"), rec.get("guard_unread") or []
    try:
        now = status(top)
        left = [p for p in paths if p in now["other"]]
    except NotRun:
        left = paths  # git cannot tell what is left, so the block stands as the start made it
    if not left:
        return dict(view, guard_block=None)
    if left != paths:
        paths, marker, unread = left, _g1_in_progress(top), [p for p in now["unread"] if p in left]
        block = _g1_block(lines, top, paths, marker, unread)
    return dict(view, guard_block=_make_default_fix(lines, top, default, rec.get("default_ref"), _g1_landing(
        lines, block, (stay or {}).get("branch"), default, top, paths, stay, rec.get("midrun"), committed, marker, unread)))


def _land_clause(lines, refused, default, onto=None):
    """specs-repo-git §6's landing reason clause for the refusal <refused> ({reason, path, detail}): its LAND_REASONS
    template, <path> the refused path, <default>, and <onto> -- <default>, or, in the here form, HEAD's branch <onto>,
    which <branch> names too; checked-out's alternative and values from its detail (checked_out_values), and
    register-rebuild's alternative from its detail, none or failed."""
    reason = refused.get("reason")
    v = {"<path>": refused.get("path"), "<default>": default, "<onto>": onto or default, "<branch>": onto or default}
    if reason == "checked-out":
        v.update(checked_out_values(lines, refused.get("detail")) or {})
    elif reason == "register-rebuild":
        v[lines.placeholder("reason.land.register", "<and this")] = 1 if refused.get("detail") == "failed" else 0
    return lines.fill(LAND_REASONS[reason], v)


def _kept_append(lines, kept, branch):
    """specs-repo-git §6's app.start-dirty-kept for the paths <kept> the guard of §4 step 1 (1) left out of the run's
    change -- already uncommitted when the run started, left in the working tree for a later commit on <branch>; ''
    where nothing was kept."""
    if not kept:
        return ""
    return lines.fill("app.start-dirty-kept", {"<path>": list(kept), "<branch>": branch})


def _landing_append(lines, commit, rec):
    """specs-repo-git §6's appends after a landing, in its order, for <commit>, which a landing made on <default>
    (its landing: the journal's pending, with moves and stuck): app.landed, naming the stayed branch and the stay's
    kind from <rec>'s stay; app.landed.unlisted where the run's start could not list the uncommitted paths
    (pre.status-failed in the record's reported, P12); app.start-dirty-kept where the guard left paths out (KEPT,
    _kept_append); the register clause for each security/<slug>/ the landing's
    rebuild renumbered; app.held.stuck where a path was held alone. '' for a commit no landing made. The session
    appends follow it (_appends), and the declined append comes last (finish_end)."""
    landing = (commit or {}).get("landing")
    if not isinstance(landing, dict):
        return ""
    stay, default = rec.get("stay") or {}, rec.get("default")
    out = [lines.fill("app.landed", {"<branch>": stay.get("branch"), "<default>": default, "<command>": stay.get("command"),
                                     lines.placeholder("app.landed", "<which no key"): STAY_KINDS.index(stay.get("kind"))})]
    if "pre.status-failed" in (rec.get("reported") or []):
        out.append(lines.fill("app.landed.unlisted", {"<branch>": stay.get("branch")}))
    out.append(_kept_append(lines, landing.get(KEPT), stay.get("branch")))
    clause = _register_clause(lines, landing.get("moves"))
    if clause:
        out.append("; " + clause)
    stuck = landing.get("stuck")
    if stuck:
        out.append(lines.fill("app.held.stuck", {
            "<path>": stuck["paths"], "<reason clause>": _land_clause(lines, stuck["refused"], default),
            "<SPECS_PATH>": rec.get("specs"), "<sha7>": stuck["sha"][:7], "<default>": default,
            "<specs-git.py's path>": SG_SCRIPT, "<default-ref>": rec.get("default_ref")}))
    return lines.joined(*out)


def _push_step(run, rec, commit, default, view):
    """specs-repo-git §4 steps 5-7 for <commit>, saved in <rec> as end_commit: push_check, then push. A rejected push
    keeps the record at stage end-replay and returns next naming the replay; every other outcome renders its row. In
    session-branch mode -- <commit> on the session branch, its session facts set -- push_check takes §8.4's
    differences, a push that lands is pushed-session with <F>, and a rejection is the session branch's push-rejected
    row, never a replay (§4 step 6: in session-branch mode nothing is replayed). Every line carries §6's session
    appends -- after a landing's (_landing_append), where §4 step 1's landing made <commit> on <default> -- and a push
    refused on the default branch outside the mode names the mode it turns on. Outside the mode, with HEAD on <branch>
    and another run of the session open there (_open_there), nothing is pushed: the beside row, since a push origin
    rejects is replayed in the checkout (§4 step 5's *Under an open run*). It stands in place of the push, and of the
    refused-before row, whose remedy moves the checkout; any other row says as ever why nothing is pushed."""
    lines, specs, branch = run["lines"], run["specs"], commit["branch"]
    session = commit.get("session")
    run["commit"] = commit
    sbranch = branch if session is not None else None
    check = push_check(specs, branch, default, session_branch=sbranch, default_ref=rec.get("default_ref"))
    facts = {"sha7": commit["sha7"], "files": commit["files"], "branch": branch, "default": default, "specs": specs,
             "session_branch": sbranch, "sync": (session or {}).get("sync")}
    hook, pushed = (), False
    opened = _open_there(run, branch) if session is None and check["row"] in (None, "refused-before") else None
    if opened is not None:
        return finish_end(run, "beside", _beside_line(run, rec, commit, opened, check["date"]), view, commit=commit,
                          branch=branch)
    if check["row"] is None:
        p = push(specs, branch, check["set_upstream"])
        if p["outcome"] == "rejected" and session is None:
            rec["stage"] = "end-replay"
            _mark_held_shown(run, rec)
            _put(run, rec)
            return _end_result(print=_pre(run), sha7=commit["sha7"], files=commit["files"], branch=branch,
                               next=_replay_next(specs, run["command"], branch, check["set_upstream"],
                                                 started=run.get("started")),
                               record=run["record"])
        row = {"pushed": "pushed-session" if session is not None else "pushed-default" if branch == default
               else "pushed-plugin", "refused": "push-refused", "failed": "failed", "rejected": "rejected"}[p["outcome"]]
        pushed = p["outcome"] == "pushed"
        facts.update(reason=p["reason"], record=p["record"], record_kind=p["recorded"], record_error=p["record_error"])
        if row == "pushed-session":  # what its pull request shows: the session files not on the default branch yet
            facts["F"] = len(sb.nul_list(sb.git(specs, "diff", "--name-only", "-z", "--no-renames",
                                                "%s...refs/heads/%s" % (rec.get("default_ref"), branch))))
        elif row == "push-refused":
            facts.update(_mode_on_facts(specs, rec.get("mode"), branch, default))
    else:
        row = check["row"]
        facts.update(remote=check["remote"], record=check["record"], record_kind=check["record_kind"], date=check["date"])
        if row == "scope":
            failed = check["scope"]["failed"]
            facts["scope"] = check["scope"]
            facts["subject"] = sb.text(sb.git(specs, "log", "-1", "--format=%s", failed["sha"])) if failed["sha"] else None
            if failed["sha"] and failed["sha"][:7] == commit["sha7"]:  # this run's own commit: a hook added the rest
                hook = [path for path in commit["hook_paths"] if not sb.classify(path)]
                facts["hook"] = hook
    line = lines.joined(_row_line(lines, row, facts), _landing_append(lines, commit, rec),
                        _kept_append(lines, commit.get(KEPT), branch),
                        _appends(lines, _append_facts(specs, rec, branch, session)))
    return finish_end(run, row, line, view, commit=commit, branch=branch, pushed=pushed, hook=hook)


def _open_there(run, branch):
    """The oldest run of the session but this one that §3.5's open-run test finds on <branch>, whichever of the two
    started first, where HEAD stands on <branch>: what an end moves nothing under (specs-repo-git §4 steps 2, 5 and 6);
    else None. A read."""
    if branch is None or _head_branch(run["specs"]) != branch:
        return None
    top = gate(run["specs"], notices=False)["top"]
    return next((rec for _, rec in _beside(run, branch, top, time.time())), None)


def _beside_line(run, rec, commit, opened, refused=None):
    """§6's *beside* row for the end's <commit>, which stays on local <branch> while the run <opened> is open there, with
    the appends every row of a commit carries: what becomes of it, the next push, or none where origin refused the
    branch on <refused>, a date."""
    lines, branch = run["lines"], commit["branch"]
    alt = lines.placeholder("row.beside", "<the commit stays")
    line = lines.fill("row.beside", {"<sha7>": commit["sha7"], "<N>": commit["files"], "<branch>": branch,
                                     "<command>": opened.get("command"), "<keys>": open_run_keys(opened),
                                     "<date>": refused, alt: 1 if refused else 0})
    return lines.joined(line, _kept_append(lines, commit.get(KEPT), branch),
                        _appends(lines, _append_facts(run["specs"], rec, branch)))


def _record_at(state, session, command, started):
    """The record file --started names (state.find, P19, P35), or None for <command>.json where none is given; NotRun
    where <started> is not a started stamp."""
    if started is None:
        return None
    if not state.STARTED_RE.fullmatch(started):
        raise NotRun("usage: --started takes the started stamp start returned, got %s" % started)
    return state.find(session, command, started)[0]


def end(specs, command, commit_key=None, register_rebuild=None, no_preflight=False, misrooted_notice=None,
        session_branch_created=None, declined=(), resume=False, started=None, superseded=False, declined_unread=(),
        profile=None):
    """specs-repo-git §4's commit-artifacts for the run of this session and <command>, steps 1-7, on <specs>
    (SPECS_PATH as set, "" meaning unset). <misrooted_notice>: the lines of a notice that set misrooted outside the
    script (--misrooted-stdin), [] for none. <declined>: paths a declined call could not record. <started>: the run's
    start's started (--started), which names its record (state.find): every save and the removal go there (P19), and a
    stamp that names no record names the run's own derived path (P35); without it, <command>.json -- save on a
    --no-preflight end that finds there a record a start of the script made, which saves and removes at a derived path
    under a stamp of its own instead, that stamp then its --started (P37). A failure before the
    run's first write -- the catch-up's pull, else `git update-index`, or, before §4 step 1's landing, the record's save --
    raises, so the caller exits 2 with nothing done; after it, an exception (a signal sb.git_bounded turns into NotRun
    among them) returns error set and the end.stopped line, and the record stays for --resume: a later start replaces
    it, --no-preflight ignores it, and prune removes it after 7 days. <superseded> (--superseded): the run's state
    belongs to another session, which holds this repository's tree -- the end writes nothing in it, removes the run's
    record (restoring one its start parked, by reads alone) and prints the superseded row (specs-repo-git §4 step 1).
    <profile> (--profile): the stop's tail profile, a key of specs_git_tail.PROFILES (an unknown one is a usage error,
    before any write; the tail module is loaded only where --profile is given). Save on an end with <no_preflight> or
    <superseded>, or without the <started> of a start the script made, which checks no profile and says nothing about
    it (specs-repo-git §6), end prints before its outcome line one end.tail-missing line for each member
    specs_git_tail.missing names -- a member the profile runs, that SCRIPTED lists for <command> and that the record's
    tail holds no call for -- in the profile's order, on every outcome that prints a line (kept in run["tail_pre"];
    the silent no-op prints them alone, save the handoff lines below), never fatal; <resume> checks as a first call does. The result's tail_missing
    lists them, [] where nothing was checked. Save on an end with <no_preflight>, end prints first, on every outcome,
    the silent no-op's included, phase-handoff §4.1's Stopped before the handoff ran line for each handoff the run's
    record holds the answer 1 for -- an answer the run did not close with --not-run -- that no handoff act call acted
    on [M4], and the Declined by the user line for each handoff whose answer 2 or 3 handoff answer recorded with
    --later and no call recorded again without it, that call's paths joining those of <declined>, so the Specs repo:
    line's declined append and the record's saved declined carry them -- one line for each, in the record's order
    (_owed_lines, kept in run["hand_pre"]), ahead of its Specs repo: line (phase-handoff §4.3's *Where the script
    records the answer*)."""
    state, lines = _flow()
    if not state.COMMAND_RE.fullmatch(command):
        raise NotRun("usage: --command is /<name>, got %s" % command)
    if commit_key is not None and not KEY_RE.fullmatch(commit_key):
        raise NotRun("usage: --commit-key %s does not match addressing §1's key grammar" % commit_key)
    if session_branch_created is not None and not SHA_RE.fullmatch(session_branch_created):
        raise NotRun("usage: --session-branch-created takes a commit's short sha, got %s" % session_branch_created)
    if profile is not None:  # the tail module is loaded only where --profile is given, so a copy without it runs every primitive
        tail = _load_module("specs_git_tail")
        if profile not in tail.PROFILES:  # never the value: a usage line is printed unredacted (tail._got)
            raise NotRun("usage: --profile takes one of %s, got %s" % (", ".join(tail.PROFILES), tail._got(profile)))
    session = state.session_id()
    run = {"state": state, "lines": lines, "specs": specs, "session": session, "command": command, "record": None,
           "wrote": False, "pre": [], "commit": None, "started": started, "profile": profile, "tail_missing": [],
           "tail_pre": [],
           "record_path": _record_at(state, session, command, started)}
    # a --declined-from file that cannot be read is named, fill escaping its path, and the end goes on
    for f, why in declined_unread:
        run["pre"].append(lines.fill("end.declined-unreadable", {"<file>": f, "<reason>": why}))
    owed = []  # the paths of each --later decline no call printed, which join the declined list (_owed_lines)
    if not no_preflight:  # [M4]: each handoff answered 1, not closed with --not-run and never acted on, first
        run["hand_pre"], owed = _owed_lines(lines, state.load(session, command, at=run["record_path"]))
    if superseded:  # §4 step 1: the tree is another session's now -- nothing written in it, the record removed
        run["record"] = "missing" if state.load(session, command, at=run["record_path"]) is None else "found"
        line = lines.T["row.superseded"]
        return _stop(run, "superseded", [line], line)
    try:
        return dict(_end(run, commit_key, register_rebuild, no_preflight, misrooted_notice, session_branch_created,
                         list(declined) + owed, resume), tail_missing=run["tail_missing"])
    except Exception as e:
        if not run["wrote"]:
            raise
        said = " ".join(str(e).split())
        error = said if isinstance(e, NotRun) else type(e).__name__ + (": " + said if said else "")
        line = lines.fill("end.stopped", {"<the error>": error})
        commit = run["commit"] or {}
        try:  # this output carries any pre.held.changed line, and the record stays for --resume -- save where a signal
            rec = state.load(session, command, at=run["record_path"]) if _signal_of(e) is None else None  # ended the
            if rec is not None and _mark_held_shown(run, rec):  # call: no outcome, its output set aside by the harness
                _put(run, rec)  # that sent it
        except Exception:
            pass
        block = (run.get("view") or {}).get("guard_block")  # §6: a G1 or G2 block follows the outcome line, this one too
        return _end_result(print=_pre(run) + [line] + ([block] if block else []), line=line,
                           sha7=commit.get("sha7"), files=commit.get("files"), branch=commit.get("branch"),
                           record=run["record"], error=error, tail_missing=run["tail_missing"])


def _end(run, commit_key, register_rebuild, no_preflight, misrooted_notice, session_branch_created, declined, resume):
    state, lines, specs, session, command = (run[k] for k in ("state", "lines", "specs", "session", "command"))
    rec = state.load(session, command, at=run["record_path"])
    # P37 (M2): an end with no start and no --started meets at <command>.json a record a start of the script made --
    # another run's, a later run of its command typed while it is open among them: it never writes or removes that file,
    # but keeps a record of its own at a derived path, under a stamp of its own, as P35 does for a --started that names
    # no record, and never takes that record's end_commit for a resume of its own (§3.5's end with no start)
    apart = (no_preflight and run["record_path"] is None and rec is not None and bool(rec.get("started_by_script")))
    if apart:
        stamp = time.strftime(state.STAMP, time.gmtime())
        run["record_path"], run["started"] = state.stamped(session, command, stamp), stamp
    if (run["profile"] is not None and run["started"] and not no_preflight and rec is not None
            and rec.get("started_by_script")):  # the stop's tail profile (§6): the members the run made no call for
        for member in _load_module("specs_git_tail").missing(rec, command, run["profile"]):
            run["tail_missing"].append(member)
            run["tail_pre"].append(lines.fill("end.tail-missing", {"<member>": member, "<profile>": run["profile"]}))
    if resume and not apart and rec is not None and rec.get("end_commit") and state.saved_within(rec):
        pending = rec["end_commit"]
        landing = pending.get("landing")
        here = pending.get("here")
        if isinstance(here, dict) and not pending.get("sha7"):  # §4 step 1's here form, cut off before its row
            view = _view(specs, rec, declined)
            run["view"] = _end_view(lines, rec, view, rec.get("default"), specs, None, False)  # first, as below
            run["wrote"] = True
            run["record"] = "found"
            got = _resume_here(run, rec, view, commit_key, here)
            if got is not None:
                return got
            # the journal dropped: step 1 goes on, from HEAD's branch (§4 step 1's here form)
        elif isinstance(landing, dict) and not pending.get("sha7"):  # §4 step 1's landing, cut off before it was saved
            view = _view(specs, rec, declined)
            # first, so a stop from here on repeats the record's block (§6), in the form for an early stop (§5)
            run["view"] = _end_view(lines, rec, view, rec.get("default"), specs, rec.get("stay"), False)
            run["wrote"] = True
            run["record"] = "found"
            got = _resume_landing(run, rec, view, commit_key, landing)
            if got is not None:
                return got
            # the journal dropped, HEAD off the stay's branch: step 1 goes on as for a HEAD that moved (§4 step 1)
        else:
            commit = (pending if pending.get("sha7") else _landed_session(specs, rec) if "session" in pending
                      else _landed(specs, pending))
            if commit is not None:  # the run's commit is made: what follows is past its first write
                view = _view(specs, rec, declined)
                stay = rec.get("stay") if isinstance(landing, dict) else None
                run["view"] = _end_view(lines, rec, view, rec.get("default"), specs, stay, False)  # first, as above
                run["wrote"] = True
                run["record"] = "found"
                changed = list(pending.get(HELD_CHANGED) or [])
                if commit is not rec["end_commit"]:
                    created = commit.pop("created", None)
                    if created and not rec.get("session_branch_created"):
                        rec["session_branch_created"] = created
                    if changed:  # kept for as long as the record holds that commit, so a resume cut off below finds
                        commit[HELD_CHANGED] = changed  # them again
                    rec["end_commit"] = commit
                    _put(run, rec)
                default = rec.get("default") or resolve_default(specs, False)["default"]
                if changed:  # §4 step 2: the held files the commit took as they stood, saved before it was made
                    held = _held_committed(lines, specs, changed, commit.get("paths") or [], default)
                    if not pending.get(HELD_SHOWN):  # no output that printed them has been returned yet
                        run["pre"].extend(held)
                        run["held_shown"] = bool(held)
                return _push_step(run, rec, commit, default,
                                  _end_view(lines, rec, view, default, specs, stay, not (landing or {}).get("stuck")))

    # Step 1: the record. Each kind but found takes the no-preflight path; an ignored record is replaced or removed.
    if rec is None:
        kind = "missing"
    elif no_preflight:
        kind = "ignored"
    elif rec.get("started_by_script") is False:
        kind = "declined-only"
    else:
        kind = "found"
    run["record"] = kind
    found = kind == "found"
    keep = rec if kind in ("found", "declined-only") else None
    view = run["view"] = _view(specs, keep, declined)

    # Step 1: the flags, in order, the first that holds deciding; a flag's outcome comes before the gate's.
    # A notice is printed redacted (redact_text): one handed on stdin, or recorded, can quote origin's URL whole.
    flag, notice = None, []
    if found and rec.get("specs_git") == "blocked":
        flag = "blocked"
    elif found and rec.get("specs_git") == "misrooted":
        flag, notice = "misrooted", [redact_text(n) for n in rec.get("misrooted_notice") or []]
    if flag is None and misrooted_notice is not None:
        flag, notice = "misrooted", [redact_text(n) for n in misrooted_notice]
    if flag is None and found and rec.get("env_line"):  # D4: the SPECS_PATH half of the line the run's start printed
        now = env_line(specs)
        if _specs_half(now) != _specs_half(rec["env_line"]):
            flag, notice = "misrooted", [lines.fill("env.changed", {
                "<the values the line recorded>": _values(rec["env_line"]), "<the values printed now>": _values(now)})]
    g = None
    if flag is None and not found:  # D3: no preflight recorded its placement tests, so they run here
        g = gate(specs)
        if g["misrooted"]:
            flag, notice = "misrooted", list(g["lines"])
    if flag == "misrooted":
        line = lines.fill("row.misrooted", {})
        return _stop(run, "misrooted", [line] + notice, line)
    if flag == "blocked":  # §6: the created clause, which names no branch the files stay on, then the declined append
        sbranch = rec.get("session_branch") if rec.get("mode") == "on" else None
        line = lines.joined(lines.fill("row.blocked", {}), _appends(lines, {"session_branch": sbranch, "created": (
            session_branch_created or rec.get("session_branch_created"))}), _declined_checked(run, rec, view))
        return _stop(run, "blocked", [line] + ([rec["guard_block"]] if rec.get("guard_block") else []), line)

    # Step 1's gate, then G0's state where no flag stands: a commit on a detached HEAD is reachable from no branch.
    if g is None:
        g = gate(specs, notices=False)
    if g["state"] != "pass":
        return _stop(run, "silent", [], None)
    branch = _head_branch(specs)
    if found and rec.get("default"):
        d = {k: rec.get(k) for k in ("default", "default_ref", "remote")}
    else:
        d = resolve_default(specs, False)
        if d["default"] is None and branch is not None:  # no name here: origin is asked, which may answer now
            d = resolve_default(specs, True)
    # §8.1's mode and session branch: the record's, which start resolved, else resolved here (step 1, on a run that ran
    # no preflight); the session branch is carried only where the mode is on, and is null there with no identity.
    if found and rec.get("mode"):
        mode, session_branch = rec["mode"], rec.get("session_branch")
    elif d["default"]:
        m = sb.mode(specs, d["default"])
        mode, session_branch = m["mode"], m["branch"] if m["mode"] == "on" else None
        if m["mode"] == "on" and m["waiting"]:
            run["pre"].append(lines.fill("session.waiting", _waiting(lines, specs, m, d)))
    else:
        mode, session_branch = "off", None
    if branch is None:
        if status(specs)["artifact"]:
            line = lines.joined(lines.fill("row.blocked", {}), _appends(lines, {"session_branch": session_branch, "created": (
                session_branch_created or (keep or {}).get("session_branch_created"))}), _declined(run, view))
            return _stop(run, "blocked", [line, _g0_block(lines, specs, d["default"])], line)
        line = lines.joined(lines.fill("row.nothing", {}), _appends(lines, {"session_branch": session_branch, "created": (
            session_branch_created or (keep or {}).get("session_branch_created"))}))
        return finish_end(run, "nothing", line, _end_view(lines, keep, view, d["default"], specs, None, False))

    if d["default"] is None:  # §3.2's *No default branch is known*: nothing tells on which branch the files belong
        left = status(specs)["artifact"]
        kept = sb.rev(specs, "refs/heads/session/%s" % sb.identity(specs)[0]) if left else None
        if kept:  # whether session-branch mode is on cannot be told: what its branch holds is committed
            try:
                left = sb.unpreserved(specs, kept)
            except NotRun:  # a filter's file, which no read tells: the whole list stands
                pass
        row = "no-default" if left else "nothing"
        form = ".local" if left and d["remote"] == "none" else ""
        v = {"<SPECS_PATH>": lines.sq_path(specs), "<branch>": branch}
        if form:
            v[lines.placeholder("row." + row + form, "<switch")] = 0 if default_elsewhere(specs) else 1
        line = lines.fill("row." + row + form, v)
        return finish_end(run, row, line, _end_view(lines, keep, view, None, specs, None, False), branch=branch)

    # §3.5's end with no start (P5): with no snapshot to tell this run's files from an open run's, where any record of
    # the session but the one --started names is an open run on HEAD's branch, nothing is written and nothing removed
    created = session_branch_created or (keep or {}).get("session_branch_created")
    if not found:
        opened = _open_beside(run, branch, g["top"])
        if opened is not None:
            return _midrun_kept(run, opened, branch, lines.T["reason.land.no-preflight"], view, {
                "specs": specs, "default": d["default"], "default_ref": d["default_ref"], "mode": mode,
                "session_branch": session_branch, "created": created}, remove=False)

    # Step 1's stay (§4 step 1): outside session-branch mode, the record's stay on the branch HEAD stands on, or, where
    # a start that never finished its preflight holds none for it, the one end asks for (_unfinished_stay). A stay whose
    # merged flag is not set is tested once more against the end's commit key (with the run key set beside it): where
    # that names the branch, the run's own, the stay is dropped and the step goes on as below, committing there. Where a
    # stay stands, the landing runs in place of steps 2-4.
    stay = None
    if found and mode != "on":
        stay = rec["stay"] if _stayed_on(rec, branch) else _unfinished_stay(specs, rec, branch, d, mode, commit_key)
        if stay is not None and not stay.get("merged") and branch_key(branch, _run_keys(rec, (commit_key,)))["key"]:
            stay = None

    # A run typed mid-run (§3.5): the open run tested again (P36), on the branch HEAD is on. While it still stands
    # nothing moves under it -- no catch-up -- and, outside session-branch mode, a start that took no snapshot commits
    # nothing, by the landing or the here form alike, since nothing tells this run's files from that run's (§4 step 1
    # (1)); where it no longer stands, the change is taken against HEAD.
    midrun = rec.get("midrun") if found else None
    standing = bool(midrun) and _midrun_stands(run, midrun, branch, g["top"])
    still = standing or _open_there(run, branch) is not None  # any other run open there: no catch-up under it either
    here = midrun is not None and stay is None and mode != "on" and branch == midrun.get("branch")
    if standing and mode != "on" and (stay is not None or here) and rec.get("start_dirty") is None:
        return _midrun_kept(run, midrun, branch, lines.T["reason.land.no-snapshot"],
                            _end_view(lines, keep, view, d["default"], specs, stay, False),
                            _append_facts(specs, dict(keep, mode=mode, session_branch=session_branch,
                                                      session_branch_created=created, **d), branch))

    # Steps 2-4: the catch-up, then the commit. R2's boundary is the first repository write either makes, and just
    # before it the record is saved at stage end -- the one kept, else a new one in place of whatever stood -- with what
    # this call was given; and again just before the commit, with what it is about to make -- outside the mode, before
    # `git commit`, its branch, its base and each path's staged blob (_landed); in the mode, before the run's first
    # §8.2 commit, the session branch and its tip then (_landed_session) -- so --resume finds the run's commit where a
    # kill comes between it and the save naming it.
    message = session_subject(commit_key or (keep or {}).get("commit_key"), command)
    saved = keep if keep is not None else state.new(command, session=session, started_by_script=False, specs=specs)
    if keep is None and run.get("started"):  # a record at the path --started names is that run's (P35)
        saved["started"] = run["started"]
    saved.update(stage="end", end_commit=None, declined=view["declined"], mode=mode, session_branch=session_branch,
                 default=d["default"], default_ref=d["default_ref"], remote=d["remote"], stay=stay)
    for field, value in (("commit_key", commit_key), ("register_rebuild", register_rebuild),
                         ("session_branch_created", session_branch_created)):
        if value:
            saved[field] = value

    def boundary():
        _put(run, saved)
        run["wrote"] = True

    def about_to_commit(staged):
        saved["end_commit"] = dict({"branch": branch, "base": sb.rev(specs, "HEAD"), "staged": staged},
                                   **({HELD_CHANGED: changed} if changed else {}))
        _put(run, saved)

    # §5's G1 block as the end repeats it: until the outcome is known -- and for an early stop, and a line that
    # commits none of the run's files -- in the form that leaves to the outcome line what came of them
    run["view"] = _end_view(lines, keep, view, d["default"], specs, stay, False)
    _list_answers(run, keep, commit_key, boundary)
    if stay is not None:
        boundary()

        def on_move(pending):  # the landing's journal, saved just before <default> moves or is pushed (§4 step 1)
            saved["end_commit"] = {"branch": d["default"], "landing": pending}
            _put(run, saved)

        got = land(specs, branch, d["default"], d["default_ref"], message, saved.get("start_dirty"),
                   saved.get("register_rebuild"), facts=_land_facts(stay, command), on_move=on_move,
                   retry_remote=False)
        return _landing_end(run, saved, d, stay, got, view)
    shown = _end_view(lines, keep, view, d["default"], specs, None, True)
    if mode == "on":
        return _end_session(run, saved, d, branch, message, shown, boundary, catch=not still)
    if here:  # §4 step 1's here form, in place of steps 2-4; None where its refusal sends the run on to them
        got = _here_end(run, saved, d, branch, message, view, boundary, standing, midrun)
        if got is not None:
            return got
    if not still:  # §4 step 2's catch-up, never while another run of the session is open on HEAD's branch (§3.5)
        pulled = catch_up(specs, d["default"], d["default_ref"], on_write=boundary)
        if pulled:
            run["pre"].append(pulled)
    exclude, changed = _end_held(specs, branch, d["default"], boundary)
    c = commit_session_files(specs, message, on_write=boundary, on_staged=about_to_commit, exclude=exclude)
    if c["status"] != "committed":
        row = {"nothing": "nothing", "locked": "locked", "failed": "commit-failed", "in-progress": "in-progress"}[
            c["status"]]
        line = lines.joined(_row_line(lines, row, {"error": c["error"]}), _appends(lines, _append_facts(specs, saved, branch)))
        return finish_end(run, row, line, run["view"], branch=branch)
    commit = {"sha7": c["sha"][:7], "files": len(c["paths"]), "branch": branch, "paths": c["paths"],
              "hook_paths": c["hook_paths"]}
    run["commit"] = commit
    saved["end_commit"] = dict(commit, **({HELD_CHANGED: changed} if changed else {}))  # for as long as it is held
    _put(run, saved)
    if changed:
        held = _held_committed(lines, specs, changed, c["paths"], d["default"])
        run["pre"].extend(held)
        run["held_shown"] = bool(held)
    return _push_step(run, saved, commit, d["default"], shown)


def _answers_folder(specs, keys, session=None):
    """The folder of the specs tree, relative to <specs>, whose dev-workflows/ takes a run's list of automatic answers
    (specs-repo-git §4, *The automatic answers*): that of the first of <keys> the tree has a folder for, the folder above
    it for an Epic's, or its own where none is above it; with no such key, and <session> given, the one documentation/ or
    security/ area that holds the session's uncommitted cost entry; else None."""
    for key in keys:
        got = adr.by_key(specs, key)
        if got["status"] == "found":
            above = os.path.dirname(got["rel"])
            return above if above != adr.TREE and adr.level(got["path"], got["rel"], got["kind"], got["key"]) == "epic" else got["rel"]
    if session is None:
        return None
    entry = re.compile(r"((?:documentation|security)/[^/]+)/dev-workflows/cost/%s\.md" % re.escape(session[:8]))
    areas = {m[1] for m in map(entry.fullmatch, status(specs)["artifact"]) if m}
    return areas.pop() if len(areas) == 1 else None


def _list_answers(run, rec, commit_key, boundary):
    """specs-repo-git §4's *The automatic answers*: the answers answer-recommended.py took in this session that no list
    holds yet, written to a new file under _answers_folder's dev-workflows/answers/ and marked in its notes as listed, for
    the commit that follows; and those of any other session on this machine whose run on the same folder of this repository
    left its record, so never reached its end. One line for each list, and one where this session's could not be written,
    in run["pre"]; <boundary> is called before the first write. Raises for a signal alone: a list is no reason for an end to
    fail."""
    lines, specs, session = run["lines"], run["specs"], run["session"]
    home = os.path.expanduser("~")
    try:
        ar = _load_module("answer-recommended")
        found = {s: ar.waiting(home, s) for s in ar.noting(home)}
    except Exception:  # no notes that can be read: nothing to list, and nothing to say
        return
    where, why = None, "this run has no folder there"
    for sid in sorted((s for s in found if found[s][1]), key=lambda s: s != session):
        done, entries = found[sid]
        try:
            if where is None:
                where = _answers_folder(specs, [k for k in [commit_key, *_run_keys(rec or {})] if k], session)
            if sid != session and (where is None or not _left_open(run["state"], sid, specs, where)):
                continue
            if where is not None:
                tail, now = _load_module("specs_git_tail"), datetime.datetime.now(datetime.timezone.utc)
                rel = "%s/dev-workflows/answers/%s" % (where, tail._resume_name(sid, now))
                by = " ".join(w for w in (run["command"], commit_key) if w) + now.strftime(", %Y-%m-%dT%H:%M:%SZ")
                if sid != session:
                    by += ", in session %s, as the run that took them had not come to its end" % session
                text = "\n".join(redact_text(row) for row in ar.listing(sid, entries, by).split("\n"))
                boundary()
                wrote = tail._write_entry({"specs": specs, "report_only": False, "reason": None, "host": _tail_host()}, rel, None, text, "create")
                if wrote["ok"]:
                    run["pre"].append(lines.fill("end.answers", {"<N>": len(entries), "<session>": sid[:8], "<path>": rel}))
                    try:
                        ar.listed(home, sid, done + len(entries), rel)
                    except OSError:  # the list stands; the next one repeats these answers
                        pass
                    continue
                why = wrote["error"]
        except Exception as e:
            if _signal_of(e) is not None:  # the harness ends the call
                raise
            why = " ".join(redact_text(str(e)).split()) or type(e).__name__
        if sid == session:
            run["pre"].append(lines.fill("end.answers-kept", {"<N>": len(entries), "<session>": sid[:8], "<reason>": why,
                                                              "<file>": ar.files(home, sid)[1]}))


def _left_open(state, session, specs, where):
    """Whether <session> left the record of a run on <specs> whose key's folder is <where> (_answers_folder)."""
    return any(os.path.realpath(r.get("specs") or "") == os.path.realpath(specs) and _answers_folder(specs, _run_keys(r)) == where
               for _full, r in state.records(session))


def open_run_keys(opened):
    """The <keys> of the clause naming a stopped run's ends (specs-repo-git §3.5, §5, §6): the open run <opened>'s key
    set -- a record's keys, or the keys its midrun carries -- joined by " and "; None where it holds none."""
    keys = [k for k in ((opened or {}).get("keys") or []) if isinstance(k, str) and k]
    return " and ".join(keys) or None


def _midrun_kept(run, opened, branch, clause, view, facts, remove=True):
    """specs-repo-git §6's mid-run row, <opened> the open run (its record, or the midrun naming it: its command, and its
    keys for the clause naming its ends) and <branch> HEAD's, with the reason clause <clause>:
    the session appends of <facts> less the unsupported clause, which the row never takes (P17), then the declined
    append, then the guard's block <view> holds. The record removed, save with <remove> false: an end with no start
    that found a run open writes and removes nothing (P5)."""
    lines = run["lines"]
    line = lines.fill("row.midrun-kept", {"<command>": opened.get("command"), "<keys>": open_run_keys(opened),
                                          "<branch>": branch, "<reason clause>": clause})
    line = lines.joined(line, _appends(lines, dict(facts, mode=None)))
    if remove:
        return finish_end(run, "midrun-kept", line, view, branch=branch)
    line = lines.joined(line, _declined(run, view))
    printed = _pre(run) + [line] + ([view["guard_block"]] if view.get("guard_block") else [])
    return _end_result(print=printed, line=line, row="midrun-kept", branch=branch, record=run["record"])


def _open_beside(run, head, top):
    """P5's test for an end with no start: the oldest record of the session but the one --started names -- every other
    command's (state.others) and this command's own <name>.json and parked ones (state.mine), though one marked
    protects: false, parked by a restart, never passes -- that the open-run test passes on HEAD's branch <head>, at
    <top>; None where none does."""
    state, session, command = run["state"], run["session"], run["command"]
    named = run["record_path"] if run.get("started") else None
    found = list(state.others(session, command)) + [rec for full, rec in state.mine(session, command) if full != named]
    found.sort(key=lambda rec: str(rec.get("started") or ""))
    now = time.time()
    return next((rec for rec in found if _open_run(rec, head, top, now)), None)


def _midrun_stands(run, midrun, head, top):
    """P36: whether the open run <midrun> ({command, started, branch, keys}), which this run was typed under, still stands
    on HEAD's branch <head>: its record, found by its started (state.find, never another run's), passes the open-run
    test (_open_run) at <top>. False where it no longer does -- its end ran, HEAD left the branch, its record was
    replaced, or marked protects: false by a later start of its command with the same run key set (a restart), or it
    is older than OPEN_DAYS."""
    if head is None or not isinstance(midrun, dict):
        return False
    state = run["state"]
    try:
        if not state.STARTED_RE.fullmatch(midrun.get("started") or ""):
            return False
        _path, rec = state.find(run["session"], midrun.get("command"), midrun["started"])
    except ValueError:
        return False
    return rec is not None and _open_run(rec, head, top, time.time())


def _here_end(run, saved, d, branch, message, view, boundary, standing, midrun):
    """specs-repo-git §4 step 1's here form at the end of a run typed mid-run that holds no stay, HEAD still on the
    branch it started on (<branch>), outside session-branch mode: the record saved (boundary), then land's here form,
    its journal saved as end_commit.here just before HEAD's branch moves (on_move); the outcome by _here_outcome."""
    boundary()

    def on_move(pending):
        saved["end_commit"] = {"branch": branch, "here": pending}
        _put(run, saved)

    got = land(run["specs"], branch, d["default"], d["default_ref"], message, saved.get("start_dirty"),
               saved.get("register_rebuild"), here=True,
               facts={"kind": None, "merged": None, "command": run["command"], "stayed": branch}, on_move=on_move)
    return _here_outcome(run, saved, d, branch, got, view, standing, midrun)


def _here_outcome(run, saved, d, branch, got, view, standing, midrun):
    """The here form's outcome, from land's <got>, on HEAD's <branch>. landed: where the open run still stands
    (<standing>), the here row -- its first alternative on the default branch or a plugin branch, its second on a
    branch this plugin does not push -- nothing pushed; where it no longer stands, the commit saved as end_commit and
    steps 5-7 for HEAD's branch (_push_step), its row the one that push gives, with no mid-run wording (P36); the here
    row carries app.start-dirty-kept where land's guard left paths out (_kept_append). there and
    nothing: step 3's nothing-to-commit row; locked: the Locked row; kept: where the open run stands, the mid-run row
    with the refused path's clause, <default> and <onto> both HEAD's branch (§6), and where it no longer stands, None:
    the step goes on to steps 2-4 (§4 step 1's here form). Each row carries §6's appends -- the mid-run row without the
    unsupported clause -- and G1's or G2's block from the plain <view>, in its mid-run form (_end_view), its Not done
    the not-committed one after a row that committed none of the run's files. Any other status raises."""
    lines, specs = run["lines"], run["specs"]
    default, status = d["default"], got["status"]
    if status == "landed":
        commit = {"sha7": got["sha"][:7], "files": got["files"], "branch": branch, "paths": got["paths"],
                  "hook_paths": []}
        if got.get("kept"):  # the guard's paths, for the row steps 5-7 give it (_push_step), a resumed one's too
            commit[KEPT] = list(got["kept"])
        run["commit"] = commit
        shown = _end_view(lines, saved, view, default, specs, None, True)
        if not standing:
            saved["end_commit"] = commit
            _put(run, saved)
            return _push_step(run, saved, commit, default, shown)
        alt = 0 if branch == default or branch_key(branch, [])["plugin_branch"] else 1
        line = lines.fill("row.here", {"<sha7>": commit["sha7"], "<N>": commit["files"], "<branch>": branch,
                                       "<command>": midrun.get("command"), "<keys>": open_run_keys(midrun),
                                       lines.placeholder("row.here", "<the next push"): alt})
        line = lines.joined(line, _kept_append(lines, got.get("kept"), branch),
                            _appends(lines, _append_facts(specs, saved, branch)))
        return finish_end(run, "here", line, shown, commit=commit, branch=branch)
    shown = _end_view(lines, saved, view, default, specs, None, False)
    if status == "kept":
        if not standing:
            return None
        clause = _land_clause(lines, got["refused"], branch, onto=branch)
        return _midrun_kept(run, midrun, branch, clause, shown, _append_facts(specs, saved, branch))
    if status in ("there", "nothing", "locked"):
        row = "locked" if status == "locked" else "nothing"
        line = lines.joined(lines.fill("row." + row, {}), _kept_append(lines, got.get("kept"), branch),
                            _appends(lines, _append_facts(specs, saved, branch)))
        return finish_end(run, row, line, shown, branch=branch)
    raise NotRun("the here form returned %s, for which §4 step 1 gives it no row" % status)


def _resume_here(run, rec, view, commit_key, journal):
    """end --resume of §4 step 1's here form cut off before its row: <journal>, the here journal's pending, which
    on_move saved as end_commit.here just before HEAD's branch moved. With an index.lock standing, nothing is done:
    the journal is left for a later call, the Locked row. With HEAD off the journal's branch, the journal entry is
    dropped -- so no later preflight commits the same change again there -- and None is returned: the end goes on from
    step 1. Otherwise the open run is tested again (P36) and the journal finished as P2 says (land's resume): the
    branch at its tip, or holding it, the restore step; still at its old tip, the here form again -- each outcome as
    the end gives it (_here_outcome); moved elsewhere, the entry dropped, and, where the open run still stands, the
    mid-run row with the unfinished clause, else None: the end goes on from step 1."""
    lines, specs = run["lines"], run["specs"]
    d = {k: rec.get(k) for k in ("default", "default_ref", "remote")}
    head, midrun = _head_branch(specs), rec.get("midrun") or {}
    if os.path.lexists(sb.git_paths(specs, "index.lock")[0][1]):
        line = lines.joined(lines.fill("row.locked", {}), _appends(lines, _append_facts(specs, rec, head)))
        return finish_end(run, "locked", line, run["view"], branch=head)
    if head is None or head != journal.get("onto"):
        _held_remove(specs, [journal["c2"]])
        rec["end_commit"] = None
        return None
    standing = _midrun_stands(run, midrun, head, gate(specs, notices=False)["top"])

    def on_move(pending):
        rec["end_commit"] = {"branch": head, "here": pending}
        _put(run, rec)

    got = land(specs, head, d["default"], d["default_ref"],
               session_subject(commit_key or rec.get("commit_key"), run["command"]), rec.get("start_dirty"),
               rec.get("register_rebuild"), facts={"kind": None, "merged": None, "command": run["command"],
                                                   "stayed": head}, on_move=on_move, resume=journal)
    if got["status"] == "kept" and (got["refused"] or {}).get("reason") == "unfinished":
        if standing:
            return _midrun_kept(run, midrun, head, _land_clause(lines, got["refused"], head, onto=head),
                                _end_view(lines, rec, view, d["default"], specs, None, False),
                                _append_facts(specs, rec, head))
        rec["end_commit"] = None
        return None
    return _here_outcome(run, rec, d, head, got, view, standing, midrun)


def _end_held(specs, branch, default, boundary):
    """§4 step 2's held files (§1 rule 8), outside session-branch mode, where no stay takes the landing: with HEAD on
    <default>, every held entry but a here journal dropped with its ref (P9) -- boundary() first, the drop being a
    write -- and ([], []); on any other branch (exclude, changed): the files the commit leaves out (_held_unchanged),
    and the held files changed since they were held (P8, _p8_gone), less those, which it commits as they stand."""
    entries = held_entries(specs)
    if not entries:
        return [], []
    if branch == default:
        drop = [e["c2"] for e in entries if not e.get("here")]
        if drop:
            boundary()
            _held_remove(specs, drop)
        return [], []
    exclude = _held_unchanged(specs, branch, default)
    gone = _p8_gone(specs)[1]
    return exclude, sorted(set().union(*gone.values()) - set(exclude))


def _mark_held_shown(run, rec):
    """Where this call's output carries §4 step 2's pre.held.changed lines (run["held_shown"]) and <rec> stays -- a
    rejected push's next naming the replay, or an error no signal caused (a signal's stop is no outcome: the caller
    does not ask) -- end_commit marks them shown (HELD_SHOWN), so a later end --resume rebuilds without printing them
    again. True where it marked; the caller saves <rec>."""
    pending = rec.get("end_commit")
    if run.get("held_shown") and isinstance(pending, dict) and pending.get(HELD_CHANGED):
        pending[HELD_SHOWN] = True
        return True
    return False


def _held_committed(lines, specs, changed, carried, default):
    """After a commit that carried <carried> -- §3.4's flush's, or §4 step 4's -- each held entry rebuilt without the
    files changed since it was held (P8, _apply_p8), where <changed> names any; and §3.4's pre.held.changed line for each
    of <changed> the commit carries, in order."""
    if not changed:
        return []
    _apply_p8(specs)
    carried = set(carried)
    return [lines.fill("pre.held.changed", {"<path>": p, "<default>": default}) for p in changed if p in carried]


def _unfinished_stay(specs, rec, branch, d, mode, commit_key):
    """specs-repo-git §4 step 1's stay for a start that never finished its preflight -- its record at one of start's own
    stages (START_STAGES): its last call stopped early, was cut off, or returned a next the run never made, at its
    budget or for a replay, so it ended before B2's or B4's switch and may have ended before G1's test -- or that knew no
    default branch, where <d> does now. Where HEAD stands
    on <branch>, the plugin branch that call returned on (the record's branch), off the default branch and outside
    session-branch mode, ask what G1's test asks: branch-merged HEAD -- read unmerged, with no report, where it cannot
    answer (§3.5) -- then the stay's kind (_stay_kind), against the run key set with the end's <commit_key> beside it;
    return the stay it gives, with the early stop's reason (_stay_record), or None."""
    if (rec.get("stage") not in START_STAGES and rec.get("default") or mode == "on" or branch is None or branch != rec.get("branch")
            or branch == d["default"] or not d["default_ref"] or not branch_key(branch, [])["plugin_branch"]):
        return None
    try:
        merged = branch_merged(specs, "HEAD", d["default_ref"])["merged"]
    except NotRun:
        merged = False
    kind = _stay_kind(dict(rec, default=d["default"], mode=mode), branch, merged, extra_keys=(commit_key,))
    return _stay_record(rec, branch, kind, "stopped", merged) if kind else None


def _land_facts(stay, command):
    """land's facts for a held entry of the run of <command> that holds <stay>: the stay's kind, flag and branch."""
    return {"kind": stay.get("kind"), "merged": stay.get("merged"), "command": command, "stayed": stay.get("branch")}


def drop_ahead(root, default, branch):
    """The drop-ahead subcommand (specs-repo-git §6): sb.drop_ahead's result as {print: the sentences for the person who
    ran it, exit: 0 where the commits are dropped or there was none, 1 where nothing was moved}."""
    lines = _load_module("specs_git_lines")
    if not safe_branch(default) or not re.fullmatch(r"session/[a-z0-9][a-z0-9-]*", branch):
        raise NotRun("usage: drop-ahead takes --default <the default branch> and --branch session/<identity>")
    got = sb.drop_ahead(root, branch, default, "refs/remotes/origin/" + default)
    v, no = {"<default>": default, "<identity>": _identity(branch), "<SPECS_PATH>": lines.shown_path(root)}, got["refused"]
    if no:
        why = no["reason"]
        v.update({"<path>": no.get("paths") or [no["path"]], "<sha7>": (no.get("sha") or "")[:7],
                  "<branch>": no.get("branch")})
        if why in ("in-progress", "locked", "cannot-move"):
            say = lines.fill("reason." + why, dict(v, **{"<path>": no["path"]}))
        else:
            if why == "not-standing" and no["branch"] is None:
                why = "detached"
            if why == "unheld":  # its path stands in a command
                v["<SPECS_PATH>"] = lines.sq_path(root)
            say = lines.fill("drop.refused." + {"checkout-moved": "branch-moved"}.get(why, why), v)
        out = [lines.fill("drop.refused", {"<reason>": lines.Shown(say)})]
    elif not got["dropped"]:
        out = [lines.fill("drop.none", v)]
    else:
        out = [lines.fill("drop.done", dict(v, **{"<K>": len(got["dropped"]), "<sha7>": [
            got["was"][:7], got["was"][:7]], "<SPECS_PATH>": lines.sq_path(root)}))]
    if got["put_back"]:
        out.append(lines.fill("drop.put-back", {"<reason>": " ".join(got["put_back"].split())}))
    return {"print": out, "exit": 1 if no else 0}


def _landing_end(run, saved, d, stay, got, view):
    """specs-repo-git §4 step 1's landing's outcome, from land's <got>, as the end prints it: §3.2's pre.held.landed for
    each held entry it landed first, before the row. landed: the commit saved as end_commit with its landing -- the
    journal's pending, moves and stuck -- then the refspec push's pushed-default row at once, else steps 5-7 on
    <default> (_push_step); held: the held row, its tail by mode_takes, or the held, stuck row where the cause will not
    pass; there, nothing and locked: their rows; any other status raises, so no template id is ever printed. Each row
    carries §6's appends -- the held, held-stuck and there rows, which commit none of the run's files, without the
    unsupported clause -- and is followed by G1's block, from the plain <view>, in the landing form, its Not done the
    not-landed one unless the run's whole change landed (_end_view)."""
    lines, specs = run["lines"], run["specs"]
    default, branch = d["default"], stay["branch"]
    for h in got["held_landed"]:
        run["pre"].append(lines.fill("pre.held.landed", {"<sha7>": h["sha"][:7], "<N>": h["files"],
                                                        "<default>": default, "<branch>": branch}))
    view = _end_view(lines, saved, view, default, specs, stay, got["status"] == "landed" and not got["stuck"])
    if got["status"] == "landed":
        commit = {"sha7": got["sha"][:7], "files": got["files"], "branch": default, "paths": got["paths"],
                  "hook_paths": [], "landing": dict(got["pending"] or {}, moves=got["moves"], stuck=got["stuck"],
                                                    **{KEPT: list(got.get("kept") or [])})}
        run["commit"] = commit
        saved["end_commit"] = commit
        _put(run, saved)
        if not got["pushed"]:
            return _push_step(run, saved, commit, default, view)
        facts = {"sha7": commit["sha7"], "files": commit["files"], "branch": default, "default": default, "specs": specs}
        line = lines.joined(_row_line(lines, "pushed-default", facts), _landing_append(lines, commit, saved),
                            _appends(lines, _append_facts(specs, saved, default)))
        return finish_end(run, "pushed-default", line, view, commit=commit, branch=default, pushed=True)
    if got["status"] == "held":
        refused = got["refused"]
        row = "held-stuck" if refused.get("permanent") else "held"
        v = {"<branch>": branch, "<default>": default, "<command>": stay.get("command"),
             lines.placeholder("row." + row, "<which no key"): STAY_KINDS.index(stay["kind"]),
             "<reason clause>": _land_clause(lines, refused, default), "<SPECS_PATH>": saved.get("specs") or specs,
             "<sha7>": got["sha"][:7], "<specs-git.py's path>": SG_SCRIPT, "<default-ref>": d["default_ref"]}
        if row == "held":
            v[lines.placeholder("row.held", "<held for")] = 1 if mode_takes(refused) else 0
        line = lines.fill("row." + row, v)
    elif got["status"] in ("there", "nothing", "locked"):
        row = got["status"]
        line = lines.joined(lines.fill("row." + row, {"<default>": default, "<branch>": branch}),
                            _kept_append(lines, got.get("kept"), branch))
    else:  # kept is the here form's alone, which no landing's journal takes
        raise NotRun("the landing returned %s, for which §4 step 1 gives the landing no row" % got["status"])
    # §6: the held, held-stuck and there rows, none of which commits the files this run, take no unsupported clause
    facts = _append_facts(specs, saved, branch)
    if row in ("held", "held-stuck", "there"):
        facts["mode"] = None
    line = lines.joined(line, _appends(lines, facts))
    return finish_end(run, row, line, view, branch=branch)


def _resume_landing(run, rec, view, commit_key, landing):
    """end --resume of §4 step 1's landing cut off before its commit was saved: <landing>, the journal's pending, which
    on_move saved as end_commit just before <default> moved or was pushed. With an index.lock standing, nothing is
    applied or lifted: the journal is left for the next preflight's held stage, and the row is Locked. Where the move
    is verified (_verified: <default> holds the journalled commit, or, for a refspec push, origin/<default> does, after
    a fetch), the files are lifted and the journal entry and its ref removed (_finish) -- the paths split off it and
    held alone found again by its c1, the register moves its rebuild made read from the journal (JOURNAL_MOVES) --
    then the landing's outcome as at the end (_landing_end): steps 5-7, or the refspec push's row at once. Otherwise,
    with HEAD still on the stay's branch, the change is landed again from its journal (land's resume), never lifted
    unverified (P6); with HEAD off it -- on <default> or another branch -- the journal entry is dropped, nothing having
    moved and the files still in the working tree, and None is returned: the end goes on from step 1 as one whose HEAD
    moved off the branch it stayed on. A landing's journal is never finished by the here form."""
    lines, specs = run["lines"], run["specs"]
    d = {k: rec.get(k) for k in ("default", "default_ref", "remote")}
    stay, head = rec.get("stay"), _head_branch(specs)
    if os.path.lexists(sb.git_paths(specs, "index.lock")[0][1]):
        line = lines.joined(lines.fill("row.locked", {}), _appends(lines, _append_facts(specs, rec, head)))
        return finish_end(run, "locked", line, run["view"], branch=head)
    if _verified(specs, landing, d["default"]):
        record = held_entries(specs)
        entry = next((e for e in record if e["c2"] == landing["c2"]), None)
        if entry is not None:
            _finish(specs, [entry], [entry["c2"]])
        stuck = next((e for e in record if e["c1"] == landing["c1"] and e["c2"] != landing["c2"]
                      and (e["refused"] or {}).get("permanent")), None)
        paths = _commit_paths(specs, landing["tip"])
        got = {"status": "landed", "sha": landing["tip"], "files": len(paths), "paths": paths, "refused": None,
               "pushed": bool(landing.get("remote_only")), "held_landed": [],
               "moves": list(landing.get(JOURNAL_MOVES) or []), "pending": landing,
               "kept": list(landing.get(KEPT) or []),
               "stuck": None if stuck is None else {"sha": stuck["c2"], "paths": sorted(stuck["paths"]),
                                                    "refused": stuck["refused"]}}
    elif head is None or head != (stay or {}).get("branch"):
        _held_remove(specs, [landing["c2"]])
        rec["end_commit"] = None
        return None
    else:
        def on_move(pending):
            rec["end_commit"] = {"branch": d["default"], "landing": pending}
            _put(run, rec)

        got = land(specs, head, d["default"], d["default_ref"],
                   session_subject(commit_key or rec.get("commit_key"), run["command"]), rec.get("start_dirty"),
                   rec.get("register_rebuild"), facts=_land_facts(stay, run["command"]), on_move=on_move,
                   resume=landing, retry_remote=False)
    return _landing_end(run, rec, d, stay, got, view)


def _end_session(run, saved, d, head, message, view, boundary, catch=True):
    """specs-repo-git §4 steps 2-7 in session-branch mode (§8), on the checkout standing on <head>. With no identity
    (§8.1) the run commits nothing in the mode: the catch-up runs unwrapped, and the row is no-identity where session
    files are dirty (else nothing to commit). Otherwise step 2's catch-up runs inside lift and put-back (§8.3), a lift
    or put-back that could not run printed as end.session-not-run before the outcome line (§8's opening); step 4 is
    §8.2's commit, the session-not-run row where it could not run and nothing else of the run's committed. The run's
    commit is the last that committed among its commits -- those a lift made before a gate's, a branch-check's or a
    handoff's move (the record's session_commits), a lift's unpreserved commit with step 4's message before the
    catch-up, and step 4's -- its file count every path they changed; none committed is nothing to commit, and a step 4
    that could not run after a lift's commit did is reported as end.session-not-run, that commit pushed. Just before the
    first of them the pending end_commit is saved (_landed_session reads it on --resume). A creation by any of them is
    the run's session_branch_created, saved at once; the last commit's sync, unsettled and ahead fill the
    appends. Without <catch> -- another run of the session open on HEAD's branch (§3.5) -- there is no catch-up, which
    would move HEAD's branch under that run; the mode's commit is as always, and its push, which moves nothing here."""
    lines, specs = run["lines"], run["specs"]
    session_branch = saved["session_branch"]

    def ending(row, line, facts=None):  # a row that commits nothing: the block in the form run["view"] holds for it
        return finish_end(run, row, lines.joined(line, _appends(lines, _append_facts(specs, saved, head, facts))),
                          run["view"], branch=head)

    if session_branch is None:
        pulled = catch_up(specs, d["default"], d["default_ref"], on_write=boundary) if catch else None
        if pulled:
            run["pre"].append(pulled)
        if not status(specs)["artifact"]:
            return ending("nothing", lines.fill("row.nothing", {}))
        return ending("no-identity", lines.fill("row.no-identity", {lines.placeholder(
            "row.no-identity", "<no identity"): {"env": 1, "config": 2}.get(sb.identity(specs)[1], 0)}))

    def report(err):
        run["pre"].append(lines.fill("end.session-not-run", {"<the first line of its stderr>": err}))

    def created(base):
        saved["session_branch_created"] = base
        _put(run, saved)

    def pending():
        if not saved.get("end_commit"):
            saved["end_commit"] = {"branch": session_branch, "base": sb.rev(specs, "refs/heads/" + session_branch),
                                   "session": {}}
            _put(run, saved)

    sess = _Session(lines, specs, session_branch, d["default"], d["default_ref"], message, report, created)
    sess.before_commit = pending
    pulled = catch_up(specs, d["default"], d["default_ref"], on_write=boundary, wrap=sess.wrap) if catch else None
    if pulled:
        run["pre"].append(pulled)
    if not run["wrote"]:
        boundary()
    c, err = sess.commit()
    made = [{"committed": x["sha"], "paths": x["paths"]} for x in saved.get("session_commits") or []]
    made += [x for x in sess.commits if x.get("committed")]
    if c is None and not made:
        return ending("session-not-run", lines.fill("row.session-not-run", {"<the first line of its stderr>": err}))
    if c is None:
        report(err)
    last = c or (sess.commits or [{}])[-1]
    facts = {"sync": last.get("sync"), "unsettled": last.get("unsettled"), "filtered": last.get("filtered"), "busy": last.get("busy"),
             "ahead": last.get("ahead"), "stays": last.get("stays"), "gone": sb.folders_gone(specs, session_branch, d["default_ref"])}
    if not made:
        return ending("nothing", lines.fill("row.nothing", {}), facts)
    paths = _unique([p for x in made for p in x.get("paths") or []])
    commit = {"sha7": made[-1]["committed"][:7], "files": len(paths), "branch": session_branch, "paths": paths,
              "hook_paths": [], "session": facts}
    run["commit"] = commit
    saved["end_commit"] = commit
    _put(run, saved)
    return _push_step(run, saved, commit, d["default"], view)


def classify_replay(result, error, partial, timed_out):
    """specs-repo-git §4 step 6's reading of a replay: the §6 row (replayed, already-there, moved or rejected), the
    <why> of a moved one, and reason, the id of the reason clause the row names -- refused.reason, not-run or
    timed-out -- else None. <result>: session-branch.py's JSON, None where it printed none; <error>: the first line
    of its stderr; <partial>: it exited 2 having printed its JSON first; <timed_out>: the harness ended the Bash call
    at its timeout. In step 6's order: a timeout, then an exit 2 with nothing printed, are push rejected, nothing
    said or nothing done; then the four cases -- pushed; not moved and refused; nothing replayed; else moved, its why
    the first that holds: stopped (<partial>, ahead of every other), later-refused (refused set), moved-on
    ([rejected] in porcelain), refused (a refusal in porcelain, as the first bullet of step 6 reads one: the caller
    writes the push-refusal record and renders the row's refused form), failed (any other porcelain, or none)."""
    if timed_out:
        return {"row": "rejected", "why": None, "reason": "timed-out"}
    if result is None:
        return {"row": "rejected", "why": None, "reason": "not-run"}
    refused = result.get("refused")
    if result.get("pushed"):
        return {"row": "replayed", "why": None, "reason": None}
    if not result.get("moved") and refused:
        return {"row": "rejected", "why": None, "reason": refused["reason"]}
    if not result.get("replayed"):
        return {"row": "already-there", "why": None, "reason": None}
    if partial:
        return {"row": "moved", "why": "stopped", "reason": None}
    if refused:
        return {"row": "moved", "why": "later-refused", "reason": refused["reason"]}
    summary = _summary(result.get("porcelain")) or ""
    if summary.startswith("[rejected]"):
        return {"row": "moved", "why": "moved-on", "reason": None}
    return {"row": "moved", "why": "refused" if _remote_refusal(summary) is not None else "failed", "reason": None}


def _reason_clause(lines, reason, refused, f, later=False):
    """specs-repo-git §6's reason clause for <reason>, <path> being <refused>'s path. <later>: inside app.why.later-refused,
    where checkout-moved reads `… so <branch> was not moved again; …`, an earlier attempt having moved it."""
    T, refused = lines.T, refused or {}
    t = T["reason." + reason]
    v = {"<branch>": f["branch"], "<SPECS_PATH>": f["specs"], "<path>": refused.get("path"),
         "<the first line of its stderr>": f.get("error")}
    if reason == "register-rebuild" and f.get("register_rebuild"):
        t = t[:t.index(", which only")] + T["reason.register-rebuild.failed"]
    elif reason == "would-overwrite":
        paths = refused.get("paths") or [refused.get("path")]
        v["<M>"] = len(paths) - 1 if len(paths) > 1 else None
    elif reason == "push-scope":
        v[lines.placeholder("reason.push-scope", "<path's")] = (refused.get("path") or "")[:7] or None
    elif reason == "checkout-moved" and later:
        t = _swap(t, "so <branch> was not moved;", T["app.why.checkout-moved"])
    return lines.fill(t, v)


def _register_clause(lines, moves):
    """specs-repo-git §6's register clause, once for each security/<slug>/ <moves> names, in their order, joined as the
    row's segment joins them; None where there is no move."""
    clauses = []
    for slug in _unique([m["slug"] for m in moves or []]):
        named = [lines.fill("app.register-move", {"<from>": m["from"], "<to>": m["to"], "<origin>": m["origin"],
                                                  "<whose number>": lines.T["app.register-move." + m["side"]]})
                 for m in moves if m["slug"] == slug]
        clauses.append(lines.fill("app.register-clause", {"<slug>": slug, "<move>": named}))
    return "; ".join(clauses) or None


def _why(lines, cls, result, f):
    """row.moved's <why>, as classify_replay named it (all but the refused form, which replaces the row's end)."""
    why = cls["why"]
    if why == "stopped":
        return lines.fill("app.why.stopped", {"<the first line of its stderr>": f.get("error")})
    if why == "later-refused":
        return lines.fill("app.why.later-refused", {
            "<reason clause>": _reason_clause(lines, cls["reason"], result.get("refused"), f, later=True)})
    if why == "moved-on":
        return lines.fill("app.why.moved-on", {"<branch>": f["branch"], "<attempts>": result.get("attempts")})
    return lines.fill("app.why.failed", {lines.placeholder("app.why.failed", "<the status line"):
                                         _summary(result.get("porcelain")) or lines.T["app.why.failed.none"]})


def _replay_sha7(cls, result, sha7):
    """<sha7> in a replay's row: the replay's tip in the three rows of a replay that moved the branch or found nothing
    left to push (specs-repo-git §6), else <sha7>, the run's own commit."""
    tip = (result or {}).get("tip")
    return tip[:7] if tip and cls["row"] != "rejected" else sha7


def _refusal(lines, row, f):
    """specs-repo-git §6's <the refusal>, what follows a push origin refused for <row> and <f>, _row_line's: the refusal
    recorded, with <the remedy> (_refused_remedy), or, where it could be recorded neither way, that a later run pushes
    again."""
    kept = f.get("record_kind") is not None
    return lines.fill("app.refusal", {
        "<branch>": f.get("branch"), "<error>": f.get("record_error"), "<the remedy>": _refused_remedy(lines, row, f) if kept else None,
        lines.placeholder("app.refusal", "<so this is recorded"): 0 if kept else 1})


def _replay_line(lines, cls, result, f):
    """specs-repo-git §6's row for a replay classify_replay read as <cls>, from <result> (None where it printed none) and
    the facts <f>: sha7 and files (the run's commit), branch, specs (<SPECS_PATH> as the run holds it), default,
    standing (the branch the run stands on, whose remedy switches to <branch> first where they differ), register_rebuild
    (whether the call handed the replay one), error (session-branch.py's stderr line), preflight (§3.4's Specs
    preflight: form, by lines.preflight_form, which drops the opening's <sha7> and <N>), and, for the refused form,
    reason, record, record_kind and record_error as _record_refusal wrote the record, with mode_on and identity where
    it names the default branch outside the mode (_row_line). meets: on the rejected row, _pull_meets' lines for what the
    pull it names would write over, None where they could not be read. session_branch: where the reason is reason.session-mode,
    the session branch whose lift and put-back wrap the remedy (§6), the remedy left unwrapped where there is none."""
    T, result, row = lines.T, result or {}, cls["row"]
    t = T["row." + row]
    sha7, files = _replay_sha7(cls, result, f.get("sha7")), f.get("files")
    if f.get("preflight"):  # the opening the Specs preflight: form drops: neither value is printed
        sha7, files = sha7 or "-", 0 if files is None else files
    v = {"<sha7>": sha7, "<N>": files, "<branch>": f["branch"], "<SPECS_PATH>": f["specs"], "<default>": f.get("default")}
    tail = ""
    if row != "rejected":
        replayed, dropped = result.get("replayed") or [], result.get("dropped") or []
        v.update({"<K>": len(replayed) + len(dropped), "<D>": len(dropped) or None,
                  "<the register clause>": _register_clause(lines, result.get("moves"))})
    if row == "replayed" and result.get("upstream_error"):
        tail = lines.fill("app.upstream-error", {"<upstream_error>": result["upstream_error"]})
    elif row == "moved":
        refused = cls["why"] == "refused"  # push-refused's own end, whose <branch>, commits and remedy are this run's
        v[lines.placeholder("row.moved", "<<why>;")] = 1 if refused else 0
        if refused:
            v.update({"<the reason in parentheses>": f["reason"], "<the refusal>": _refusal(lines, "push-refused", f)})
        else:
            v["<why>"] = _why(lines, cls, result, f)
    elif row == "rejected":
        refused = result.get("refused")
        v["<reason clause>"] = _reason_clause(lines, cls["reason"], refused, f)
        if cls["reason"] != "checkout-moved":  # that line ends at its reason clause
            remedy = "remedy.rejected"
            if cls["reason"] == "checked-out":  # run in that worktree, no switch; its path pasted as shell words
                remedy, v["<path>"] = "remedy.checked-out", lines.shell_path(refused["path"])
            elif f.get("standing") != f["branch"]:
                remedy, v["<the branch the run stands on>"] = "remedy.not-standing", f.get("standing")
            v["<the remedy>"] = lines.fill(remedy, v)
            if cls["reason"] == "session-mode" and f.get("session_branch"):  # the overlay's lift and put-back around it
                v["<the remedy>"] = lines.fill("remedy.session-wrap", dict(v, **{
                    "<the script's path>": SB_SCRIPT, "<identity>": _identity(f["session_branch"])}))
            if f.get("meets"):
                v["<what comes first>"] = lines.fill("app.rejected.meets", {"<the copies>": lines.joined(*f["meets"], sep="; ")})
            elif "meets" in f and f["meets"] is None:
                v["<what comes first>"] = lines.fill("app.rejected.unread", {
                    "<path>": v.get("<path>") or lines.AsIs('"%s"' % f["specs"])})
    line = lines.joined(lines.fill(t, v), tail)
    return lines.preflight_form(line) if f.get("preflight") else line


def _sb_stderr(e):
    """The one line session-branch.py's main() prints on stderr for <e>, which specs-repo-git §4 step 6 quotes: the
    replay runs here in process, and its exits are read as that script's would be."""
    said = " ".join(str(e).split())
    if isinstance(e, (NotRun, OSError)):
        return "session-branch: not run (%s)" % said
    return "session-branch: not run (%s: %s)" % (type(e).__name__, said)


# The words session-branch.py raises a replay a signal ended with, matched whole: git_bounded's, for the fetch or push
# it ended, and replay's own, for a signal it acted on between calls (whose _Signalled is also the cause).
_ENDED_BY = re.compile(r"(?:git \S+ )?ended by signal ([0-9]+)")


class _Ended(BaseException):
    """A signal ended the replay this call ran: no outcome. A BaseException, so no handler of an outcome takes it."""

    def __init__(self, signum):
        BaseException.__init__(self, signum)
        self.signum = signum


def _signal_of(e):
    """The signal that ended sb.replay's call, where one did, else None: a _Signalled on <e> or as its cause (replay
    raises it as NotRun, or as Partial once the branch moved, from it); else either of _ENDED_BY's two forms, whole, on
    <e> or on the cause a Partial carries -- git_bounded gives the number in its words alone."""
    for x in (e, e.__cause__):
        if isinstance(x, sb._Signalled):
            return x.args[0]
        m = _ENDED_BY.fullmatch(str(x)) if isinstance(x, NotRun) else None
        if m:
            return int(m.group(1))
    return None


def _exit_by(signum):
    """End this process by <signum>, as that signal's default action would have, printing nothing."""
    sys.stdout.flush()
    signal.signal(signum, signal.SIG_DFL)
    os.kill(os.getpid(), signum)
    sys.exit(128 + signum)  # where the signal did not end it at once


def _run_replay(specs, branch, register_rebuild, set_upstream, timed_out):
    """sb.replay in process, unless the harness ended the call that ran it: (result, error, partial) as classify_replay
    takes them -- a Partial its result and its line, any other exception no result and its line. A replay a signal
    ended is no outcome: the harness that sent it, at its timeout, has already set aside what this call would print,
    and runs the --timed-out call, which needs the record as it stands; so _Ended is raised, and nothing is rendered or
    recorded."""
    if timed_out:
        return None, None, False
    try:
        return sb.replay(specs, branch, register_rebuild, set_upstream), None, False
    except Exception as e:  # session-branch.py's main() prints any exception as its one not-run line
        signum = _signal_of(e)
        if signum is not None:
            raise _Ended(signum)
        if isinstance(e, sb.Partial):
            return e.result, _sb_stderr(e), True
        return None, _sb_stderr(e), False


# §6's reasons with which nothing says that this clone's ref of the branch is what origin rejected the push for: no fetch
# of it was made since, or none that went through.
_UNFETCHED = ("fetch-failed", "not-run", "timed-out", "session-mode")


def _pull_meets(specs, branch, reason, refused=None):
    """For each file an ignore rule hides in the way of a path origin's <branch> changed since the local one left it, which
    the pull --rebase of §6's rejected line writes over, specs_git_handoff.py's line for one (_keep_out): read in the
    checkout that pull runs in, the worktree <refused> names or <specs>. None where git cannot read them, and on a <reason>
    of _UNFETCHED, whose pull brings commits this clone has not seen -- but [] wherever no file is ignored there at all."""
    root = refused["path"] if refused and refused.get("reason") == "checked-out" else specs
    try:
        if not sb.nul_list(sb.git(root, "ls-files", "--others", "--ignored", "--exclude-standard", "-z")):
            return []
        if reason in _UNFETCHED:
            return None
        paths = sb.nul_list(sb.git(root, "diff", "--name-only", "-z", "--no-renames",
                                   "refs/heads/%s...refs/remotes/origin/%s" % (branch, branch)))
        handoff = _load_module("specs_git_handoff")
        hidden = handoff.in_the_way(_handoff_host(), root, paths, ["refs/remotes/origin/" + branch])
        ctx = types.SimpleNamespace(lines=_load_module("specs_git_lines"), values={}, read_only=False, root=root)
        return [handoff._keep_out(ctx, p, rule, None if root is specs else root).text for p, rule in hidden.items()]
    except (NotRun, OSError):
        return None


def _replay_facts(run, rec, cls, result, error, branch, standing, preflight):
    """The facts _replay_line renders from; where classify_replay found a refusal in porcelain, the push-refusal record
    written first, as specs-repo-git §4 step 6's first bullet writes it, and, on the default branch outside the mode,
    the facts of the remedy that says the mode turns on (§6's moved, not pushed row, its variants included)."""
    commit = run.get("commit") or {}
    f = {"sha7": commit.get("sha7"), "files": commit.get("files"), "branch": branch, "specs": run["specs"],
         "default": rec.get("default"), "standing": standing, "register_rebuild": bool(rec.get("register_rebuild")),
         "error": error, "preflight": preflight}
    if cls["row"] == "rejected":
        f["meets"] = _pull_meets(run["specs"], branch, cls["reason"], (result or {}).get("refused"))
    if cls["why"] == "refused":
        written = _record_refusal(run["specs"], branch)
        f.update(reason=_remote_refusal(_summary(result.get("porcelain"))), record=written["record"],
                 record_kind=written["recorded"], record_error=written["record_error"])
        f.update(_mode_on_facts(run["specs"], rec.get("mode"), branch, rec.get("default")))
    return f


def replay(specs, for_, command, branch, set_upstream=False, timed_out=False, started=None):
    """specs-repo-git §4 step 6's replay for the run of this session and <command>, in a call of its own: sb.replay of
    <branch> in process (unless <timed_out>), with the register_rebuild the record holds, read by classify_replay and
    rendered as its §6 row. <for_> end: end's object for the end_commit the record holds, every append end gives, the
    record removed. <for_> start: {print: [the row in its Specs preflight: form], next, error}, the record advanced --
    from flush (the current branch's replay) to settle, next naming start --resume; at settle-done, <branch> dropped
    from pending, next naming the next queued replay, or, none left, start --resume with the record at disposition.
    Exit 2 only before the record is found; after it, an exception is exit-0 JSON with error set and the stopped
    line, the record kept as it stood -- which is how a record with nothing for this call to replay is refused. A
    replay a signal ended prints nothing and leaves the record as it stood for the --timed-out call: the process ends
    by that signal (_exit_by). <started>, the --started the next that names this call carries -- the end's, repeated,
    or the start record's own -- names the record (P19); a next this call returns names the record by its own."""
    state, lines = _flow()
    if not state.COMMAND_RE.fullmatch(command):
        raise NotRun("usage: --command is /<name>, got %s" % command)
    session = state.session_id()
    at = _record_at(state, session, command, started)
    rec = state.load(session, command, at=at)
    if rec is None:
        raise NotRun("no record of %s in this session holds a replay" % command)
    run = {"state": state, "lines": lines, "specs": specs, "session": session, "command": command, "record": "found",
           "pre": [], "commit": None, "started": started, "record_path": at}
    try:
        if for_ == "end":
            return _replay_end(run, rec, branch, set_upstream, timed_out)
        return _replay_start(run, rec, branch, set_upstream, timed_out)
    except _Ended as e:
        _exit_by(e.signum)
    except Exception as e:
        said = " ".join(str(e).split())
        error = said if isinstance(e, NotRun) else type(e).__name__ + (": " + said if said else "")
        if for_ == "start":
            return {"print": [lines.fill("pre.stopped", {"<the error>": error})], "next": None, "error": error}
        line = lines.fill("end.stopped", {"<the error>": error})
        commit = run["commit"] or {}
        landing = (rec.get("end_commit") or {}).get("landing")
        # §6: a G1 or G2 block follows the outcome line, this one too, in the form §5 gives an early stop
        block = _end_view(lines, rec, _view(specs, rec), rec.get("default"), specs, rec.get("stay") if landing else None,
                          False)["guard_block"]
        return _end_result(print=[line] + ([block] if block else []), line=line, sha7=commit.get("sha7"),
                           files=commit.get("files"), branch=commit.get("branch"), record="found", error=error)


def _replay_end(run, rec, branch, set_upstream, timed_out):
    """replay --for end: the replay of the commit end made and saved as end_commit at stage end-replay. A pending
    end_commit (no sha7: end stopped between staging and its commit) is end --resume's, and is refused. A commit §4
    step 1's landing made on <default> takes the landing's appends (_landing_append) and G1's landing form, and the
    branch the run stands on is the stayed one, so the rejected row's remedy switches first. Where another run of the
    session is open on <branch> by now and HEAD stands there, nothing is replayed and the row is the beside one, as the
    end's own (_push_step) -- save under <timed_out>, whose replay can have moved the branch already."""
    lines = run["lines"]
    commit = rec.get("end_commit") or {}
    if rec.get("stage") != "end-replay" or not commit.get("sha7") or commit.get("branch") != branch:
        raise NotRun("the record holds no commit of %s that end handed to a replay; end --resume finishes this run"
                     % branch)
    run["commit"] = commit
    landing = commit.get("landing") if isinstance(commit.get("landing"), dict) else None
    stay = rec.get("stay") if landing else None
    opened = None if timed_out else _open_there(run, branch)  # one can have been typed since end's push was rejected
    if opened is not None:
        view = _end_view(lines, rec, _view(run["specs"], rec), rec.get("default"), run["specs"], None, True)
        return finish_end(run, "beside", _beside_line(run, rec, commit, opened), view, commit=commit, branch=branch)
    result, error, partial = _run_replay(run["specs"], branch, rec.get("register_rebuild"), set_upstream, timed_out)
    cls = classify_replay(result, error, partial, timed_out)
    f = _replay_facts(run, rec, cls, result, error, branch, (stay or {}).get("branch") or branch, False)
    shown = dict(commit, sha7=_replay_sha7(cls, result, commit["sha7"]))
    line = lines.joined(_replay_line(lines, cls, result, f), _landing_append(lines, commit, rec),
                        _kept_append(lines, commit.get(KEPT), branch),
                        _appends(lines, _append_facts(run["specs"], rec, branch)))
    view = _end_view(lines, rec, _view(run["specs"], rec), rec.get("default"), run["specs"], stay, not (landing or {}).get("stuck"))
    return finish_end(run, cls["row"], line, view, commit=shown, branch=branch, pushed=cls["row"] == "replayed")


def _replay_start(run, rec, branch, set_upstream, timed_out):
    """replay --for start: §3.4's replay of the current branch (stage flush, <branch> the one HEAD stands on, which
    the flush pushed -- tested save under <timed_out>, which moves no branch and renders the 420 s row from the record
    alone, so a checkout another session switched during the replay the harness ended still lets start go on), of
    <default>, which §3.2's held stage pushed with HEAD elsewhere (stage held: the replay moves it by update-ref alone,
    and the record goes on at guards), or of a branch the settle loop queued (stage settle-done, <branch> in pending,
    whose standing names the branch the run stands on). The first alone moves the checkout, and a run typed since the
    call that handed it over can be open there, so it asks first (_moving_question; specs-repo-git §3.5's *A re-run
    asks before it moves*): nothing replayed, the question in its JSON's ask, whose answer call is the start --resume
    that goes on from stage flush with --ended, and hands the replay over again. Its next -- the next queued replay, or start --resume -- names
    the record by its own started, whatever --started this call was given, as every start-side next does."""
    stage, pending = rec.get("stage"), list(rec.get("pending") or [])
    if stage == "flush" and (timed_out or branch == _head_branch(run["specs"])):
        standing = branch
    elif stage == "held" and branch == rec.get("default"):
        standing = _head_branch(run["specs"])
    elif stage == "settle-done" and any(p.get("branch") == branch for p in pending):
        standing = next(p for p in pending if p.get("branch") == branch).get("standing")
    else:
        raise NotRun("the record (stage %s) holds no replay of %s" % (stage, branch))
    if stage == "flush" and not timed_out:  # the one replay that moves the checkout, in a call of its own
        ask = _moving_question(dict(run, rec=rec), "ask.rerun.replay", branch, (), lambda stamps: _start_call(
            run["command"], rec.get("args") or {}, rec.get("budget"), rec.get("started"), resume=True, ended=stamps))
        if ask is not None:
            return {"print": [], "next": None, "error": None, "ask": ask}
    result, error, partial = _run_replay(run["specs"], branch, rec.get("register_rebuild"), set_upstream, timed_out)
    cls = classify_replay(result, error, partial, timed_out)
    line = _replay_line(run["lines"], cls, result, _replay_facts(run, rec, cls, result, error, branch, standing, True))
    if stage == "flush":  # the settle loop computes its branches on entering, past the HEAD this replay moved
        rec["stage"], rec["settle_todo"] = "settle", None
    elif stage == "held":  # the push of <default> is the held stage's last step: the guards come next
        rec["stage"], rec["held_attempted"] = "guards", []
    else:
        rec["pending"] = [p for p in pending if p.get("branch") != branch]
        rec["stage"] = "settle-done" if rec["pending"] else "disposition"
    _put(run, rec)
    if stage == "settle-done" and rec["pending"]:
        nxt = _queued_next(run, rec)
    else:
        nxt = _resume_next(run["command"], rec.get("args") or {}, rec.get("budget"), rec.get("started"))
    return {"print": [line], "next": nxt, "error": None}


# start's budget: the seconds one call may spend, inside the 600 s Bash call the skill runs it in, and what each unit of
# capped calls may take -- each call's cap, and the KILL_AFTER seconds git_bounded gives its process group after it.
DEFAULT_BUDGET = 480
FETCH_COST = CAP + sb.KILL_AFTER
PULL_COST = CAP + sb.KILL_AFTER
PUSH_COST = LS_REMOTE_CAP + sb.KILL_AFTER + CAP + sb.KILL_AFTER  # push_check's ls-remote, then the push
FLUSH_COST = PULL_COST + PUSH_COST  # §3.4: the catch-up's pull or the merged-branch leave's, then the current branch's push
# The record's stages start goes on from, in order; done follows the last.
START_STAGES = ("fetch", "held", "guards", "flush", "settle", "settle-done", "disposition")


class _Stop(Exception):
    """start's budget: the next unit of capped calls could cross it, so the call returns next naming start --resume."""


class _Asked(Exception):
    """A re-run's or a continuation's move found another run of the session open (_before_move): the call ends there, nothing
    moved, its record saved, and returns <ask>, the question, in its JSON."""

    def __init__(self, ask):
        Exception.__init__(self, "a move of the checkout asks first")
        self.ask = ask


class _Budget:
    """One start call's budget: a unit of capped calls goes ahead where it is the call's first, or where the time the
    call has spent plus the unit's caps stays inside <seconds>; otherwise _Stop. So every call makes at least one."""

    def __init__(self, seconds):
        self.seconds, self.t0, self.made = seconds, time.monotonic(), False

    def check(self, cost):
        if self.made and time.monotonic() - self.t0 + cost > self.seconds:
            raise _Stop()
        self.made = True

    def spent(self):
        """Whether the call's time is up, for work with no capped call in it."""
        return time.monotonic() - self.t0 > self.seconds


def _emit(run, line):
    run["print"].append(line)


def _save(run):
    run["state"].save(run["session"], run["command"], run["rec"], at=run.get("record_path"))


def _advance(run, stage):
    run["rec"]["stage"] = stage
    _save(run)


def _session_links(specs, paths):
    """Those of <paths> that are a session file's by their shape, where a symbolic link stands."""
    return [p for p in paths if sb.classify(p) and sb.linked(specs, p)]


def _g1_fix_lists(specs, paths):
    """specs-repo-git §5's lists for G1's Fix line over the OTHER <paths>, in their order: (staged, committed, embedded).
    embedded: each path status lists as a directory (?? <dir>/), which --untracked-files=all does only for a repository
    of its own inside the specs repository -- staged and committed by no part of the line, since a commit would record
    only a link to its commit. staged, for update-index: the rest, save a path the working tree holds as a folder and
    the index does not hold, which update-index refuses and which holds nothing of its own to stage, and a submodule
    checked out here, which can stand behind the commit the index names, a pull having left it: staged, it would go back. committed: those
    of them the working tree holds as a file, or holds nothing at and HEAD holds, so the commit's every pathspec matches
    what the index or HEAD knows once update-index has run, and names no folder, which the commit would try to read as a
    repository: a path neither holds -- the new name of a rename since deleted (RD), a staged file since deleted (AD) --
    is left out, and so is a file that became a folder, whose removal the commit carries with the files under it. Where a
    submodule is new at its path, added or moved there, .gitmodules, each path a submodule has left and each file that
    stood under the new one are in neither list, as it is: a commit of those alone would hold half of the change. A symbolic link in a session file's place (session-branch.py's
    linked) is in neither list: committed, it would stand there for every clone. Where HEAD or the index cannot be listed (no repository, say), every path but an embedded one is staged and committed."""
    embedded = [p for p in paths if p.endswith("/")]
    links = _session_links(specs, paths)
    rest = [p for p in paths if not p.endswith("/") and p not in links]
    if not os.path.isdir(specs):
        return rest, list(rest), embedded
    head = sb.git(specs, "ls-tree", "-r", "-z", "HEAD", check=False)
    index = sb.git(specs, "ls-files", "-s", "-z", check=False)
    if head.returncode != 0 or index.returncode != 0:
        return rest, list(rest), embedded
    in_head = {p: mode for mode, _, p in (e.partition("\t") for e in sb.nul_list(head))}
    entries = {p: mode for mode, _, p in (e.partition("\t") for e in sb.nul_list(index))}
    in_index = {p for p, mode in entries.items()
                if not mode.startswith("160000 ")}
    new = [p for p in rest if entries.get(p, "").startswith("160000 ") and not in_head.get(p, "").startswith("160000 ")]
    if new:
        rest = [p for p in rest if p != ".gitmodules" and not p.startswith(tuple(n + "/" for n in new))
                and (p in entries or not in_head.get(p, "").startswith("160000 "))]
    staged, committed = [], []
    for p in rest:
        full = os.path.join(os.fsencode(specs), os.fsencode(p))
        folder = _folder(specs, p)
        if not folder or p in in_index:
            staged.append(p)
        if not folder and (os.path.lexists(full) or p in in_head):
            committed.append(p)
    return staged, committed, embedded


def _g1_behind(specs, paths):
    """Of the OTHER <paths>, the submodules checked out here that stand at an older commit than the index names, as a pull
    leaves one, or at one whose repository lacks the named commit: git status names adding them, which takes them back."""
    listed = sb.git(specs, "ls-files", "-s", "-z", check=False)  # one that fails lists none
    out, paths = [], set(paths)
    for entry in sb.nul_list(listed):
        head, _, p = entry.partition("\t")
        mode, named = head.split(" ")[:2]
        there = os.path.join(specs, p)
        if mode != "160000" or p not in paths or not os.path.lexists(os.path.join(there, ".git")):
            continue
        try:
            stands = sb.rev(there, "HEAD")
            if stands and stands != named and (sb.rev(there, named) is None or sb.is_ancestor(there, stands, named)):
                out.append(p)
        except NotRun:
            pass  # git cannot read it here, so its status says that
    return out


G1_LISTED = 8  # paths: the most G1 names one by one


def _g1_shown(lines, specs, paths, named, unread):
    """specs-repo-git §5's <path list> of G1's Found line: each of <paths>, or, of more than G1_LISTED, first those a person has to
    act on by themselves, one in a conflict, a repository of its own, a link in a session file's place and one of <unread>, less
    <named>, the ones the line's own words name; then the folders the others stand in, or, where that leaves none to list, all of
    them, with how many, each counted in the deepest folder named."""
    if len(paths) <= G1_LISTED:
        return lines.shown_list(paths)
    unmerged = {x.partition("\t")[2] for x in sb.nul_list(sb.git(specs, "ls-files", "-u", "-z", check=False))}
    alone = unmerged | set(unread) | set(_session_links(specs, paths))
    apart = [p for p in paths if p in alone or p.endswith("/")]
    first, folders = [p for p in apart if p not in named], {}
    for p in [p for p in paths if p not in apart] or ([] if first else paths):
        at = posixpath.dirname(p.rstrip("/"))
        folders[at] = folders.get(at, 0) + 1
    while len(folders) > G1_LISTED:
        deep = max(folders, key=lambda f: (bool(f) + f.count("/"), f))
        n, up = folders.pop(deep), posixpath.dirname(deep)
        folders[up] = folders.get(up, 0) + n
    return lines.Shown(", ".join([lines.shown_path(p) for p in first] + [
        "%s %s" % (lines.shown_path(f) + "/" if f else "the top folder", lines.count_files(n)) for f, n in sorted(folders.items())]))


def _behind_origin(specs):
    """(HEAD's branch, how many commits origin's copy of it has, as last fetched, that HEAD lacks); None where that is none, or cannot
    be read."""
    if not os.path.isdir(specs):
        return None
    head = _head_branch(specs)
    r = head and sb.git(specs, "rev-list", "--count", "HEAD..refs/remotes/origin/" + head, check=False)
    return (head, sb.text(r)) if r and r.returncode == 0 and sb.text(r) != "0" else None


def _g1_block(lines, specs, paths, in_progress=None, unread=()):
    """specs-repo-git §5's G1 block for the OTHER <paths>: <path list> on the Found line each path escaped as shown_path
    writes it, comma-separated (shown_list); on the Fix line's update-index each path _g1_fix_lists stages, as it
    stands, shell-quoted (shell_paths), and on its commit each it commits as a :(literal) pathspec (pathspecs), a path
    that is not a printable value in $'…' quoting. Where none is left to commit, the Fix is g1.index-only.fix; where
    none is left to stage, every path a repository of its own or a submodule, g1.by-hand.fix; where any is one, the Found is
    g1.embedded.found, naming it. Where <in_progress> names a merge's, cherry-pick's or revert's marker, or an unmerged
    path (session-branch.py's _in_progress), its Found, Not done, Fix and If ignored are the g1.in-progress.* texts, each
    on its one line: git commits no paths of the user's choosing during one, so the block gives no commit. Where
    <unread> names listed paths a filter driver applies to and no read could tell were changed (status), and no such
    operation is in progress, the Found is g1.unread.found, or, beside a repository of its own, g1.embedded.found with
    g1.unread.clause after it; where every listed path is unread, the Fix is g1.by-hand.fix. Of more than G1_LISTED paths the
    Found line names folders (_g1_shown), and every Fix is g1.many.fix. Where HEAD's branch is behind origin's copy of it, the
    Found line ends with g1.behind."""
    staged, committed, embedded = _g1_fix_lists(specs, paths)
    links, many, behind = _session_links(specs, paths), len(paths) > G1_LISTED, _behind_origin(specs)
    named = [in_progress] if in_progress else embedded + list(unread) if embedded else list(unread) or links
    shown = _g1_shown(lines, specs, paths, named, unread)
    v = {"<SPECS_PATH>": specs, "<N>": len(paths)}
    block = lines.fill("g1", dict(v, **{"<path list>": [shown, *(("", "") if many else (lines.shell_paths(staged), lines.pathspecs(committed)))]}))

    def found(tid, **more):
        """The Found line in the form <tid>, on its one line, with <more> in it."""
        text = lines.fill(tid, dict(v, **{"<path list>": shown}, **more))
        if tid == "g1.embedded.found" and unread:
            text = lines.joined(text, "; ", lines.fill("g1.unread.clause", dict(v, **{"<path>": list(unread)})))
        if behind:
            text = lines.joined(text, lines.fill("g1.behind", {"<branch>": behind[0], "<n>": behind[1]}))
        return _block_part(block, "Found:", text)
    if in_progress:
        block = found("g1.in-progress.found", **{"<path>": in_progress})
        block = _block_part(block, "Not done:", lines.T["g1.in-progress.not_done"])
        block = _block_part(block, "Fix:", lines.fill("g1.many.fix" if many else "g1.in-progress.fix", v))
        return _block_part(block, "If ignored:", lines.T["g1.in-progress.if_ignored"])
    if embedded:
        block = found("g1.embedded.found", **{"<path>": embedded})
    elif unread:
        block = found("g1.unread.found", **{"<path>": list(unread)})
    elif links:
        block = found("g1.linked.found", **{"<path>": links})
    elif behind:
        block = found("g1.found")
    if many:
        block = _block_part(block, "Fix:", lines.fill("g1.many.fix", v))
    elif not staged or set(paths) <= set(unread):
        block = _block_part(block, "Fix:", lines.fill("g1.by-hand.fix", v))
    elif not committed:
        block = _block_part(block, "Fix:", lines.fill("g1.index-only.fix", dict(
            v, **{"<path list>": lines.shell_paths(staged)})))
    return block


def _g1_in_progress(specs):
    """The path session-branch.py's _in_progress names where a merge, cherry-pick or revert, a rebase, or an unmerged
    index stands in the checkout at <specs> (specs-repo-git §5's in-progress form of G1); None where none does, where
    only an index.lock stands, or where the test cannot run."""
    try:
        got = sb._in_progress(specs)
    except Exception:  # a test that cannot run leaves G1 in its form with a commit, as before the test existed
        return None
    return got["path"] if got and got.get("reason") == "in-progress" else None


def _g1_landing(lines, block, branch, default, specs, paths, stay, midrun, committed=None, in_progress=None,
                unread=()):
    """specs-repo-git §5's form of G1's plain <block> -- as rendered for <specs> and the OTHER <paths> -- on a branch
    the run would have left, or under a run typed mid-run, each part replaced unwrapped on its one line, its Found line
    its own. Where <midrun> (the record's: the open run) is set, the mid-run form, whatever the stay's kind and flag
    (P25): Not done g1.landing.not_done's mid-run alternative where the run stays on <branch> (<stay>), else the plain
    block's; an empty Fix, since no switch or commit is to be run while the open run stands there; If ignored
    g1.midrun.if_ignored, naming the open run's command. Otherwise, where <stay> is set, the landing form: Not done
    g1.landing.not_done, the alternative the stay's kind selects (STAY_KINDS); where its merged flag is set,
    g1.merged.fix -- switching to <default> first, so the user's files are not committed on <branch>, which would make
    it read unmerged -- and g1.merged.if_ignored, else the plain Fix and g1.landing.if_ignored. Neither: <block>.
    <committed> is the start's None, or, as the run's end repeats the block (§5), whether the end committed the run's
    whole change -- its landing landed it, no path held alone, or, with no stay, its commit was made: where False, the
    Not done is g1.landing.not_done.unlanded with a stay and g1.not_done.uncommitted without one, the mid-run form's
    included; with neither a stay nor a run typed mid-run, the If ignored is g1.if_ignored.uncommitted too (the
    not-committed form), and otherwise the Fix and If ignored are as they are; where True with a stay, the Not done is
    g1.landing.not_done.landed, which says the artifacts were committed and leaves the commit to the outcome line.
    <in_progress>, the record's guard_in_progress: the plain block holds G1's in-progress Found and Fix, and the merged
    form keeps that Fix, which gives no switch and no commit; so it keeps the plain block's Fix where _g1_fix_lists
    leaves nothing to commit (g1.index-only.fix, g1.by-hand.fix), which commits on no branch; so too where every
    listed path is <unread>, the record's guard_unread, whose Fix is g1.by-hand.fix. Of more than G1_LISTED
    <paths> the merged form's Fix is the switch and g1.many.fix, its If ignored g1.landing.if_ignored."""
    kind = lines.placeholder("g1.landing.not_done", "<which no key")
    staged, to_commit, _ = _g1_fix_lists(specs, paths)
    v = {"<branch>": branch, "<default>": default, "<SPECS_PATH>": specs,
         "<path list>": [lines.shell_paths(staged), lines.pathspecs(to_commit)]}
    landing = {False: "g1.landing.not_done.unlanded", True: "g1.landing.not_done.landed"}.get(committed,
                                                                                          "g1.landing.not_done")
    if midrun:
        v.update({"<command>": midrun.get("command"), "<keys>": open_run_keys(midrun)})
        if stay:
            block = _block_part(block, "Not done:", lines.fill(landing, dict(v, **{kind: STAY_KINDS.index("mid-run")})))
        elif committed is False:
            block = _block_part(block, "Not done:", lines.T["g1.not_done.uncommitted"])
        block = _block_part(block, "Fix:", "")
        return _block_part(block, "If ignored:", lines.fill("g1.midrun.if_ignored", v))
    if not stay:
        if committed is not False:
            return block
        block = _block_part(block, "Not done:", lines.T["g1.not_done.uncommitted"])
        return _block_part(block, "If ignored:", lines.T["g1.if_ignored.uncommitted"])
    v["<command>"] = stay.get("command")
    block = _block_part(block, "Not done:", lines.fill(landing, dict(v, **{kind: STAY_KINDS.index(stay["kind"])})))
    if stay.get("merged") and not in_progress and len(paths) > G1_LISTED:  # nothing that commits them for the person
        block = _block_part(block, "Fix:", lines.fill("g2.self.fix", v) + "\n" + lines.fill("g1.many.fix", v))
    elif stay.get("merged"):
        if not in_progress and to_commit and not set(paths) <= set(unread):
            block = _block_part(block, "Fix:", lines.fill("g1.merged.fix", v))
        return _block_part(block, "If ignored:", lines.fill("g1.merged.if_ignored", v))
    return _block_part(block, "If ignored:", lines.T["g1.landing.if_ignored"])


def _stayed_on(rec, branch):
    """Whether the record <rec> holds a stay on <branch> (specs-repo-git §4 step 1)."""
    return branch is not None and (rec.get("stay") or {}).get("branch") == branch


def _may_stay(rec, head):
    """Whether a stay can name HEAD's branch <head> (specs-repo-git §4 step 1): a plugin branch other than the default
    branch, outside session-branch mode, where the session files never commit on HEAD (§8.2), and never under
    misrooted, where commit-artifacts commits nothing."""
    return (head is not None and head != rec.get("default") and branch_key(head, [])["plugin_branch"]
            and rec.get("mode") != "on" and rec.get("specs_git") != "misrooted")


def _run_keys(rec, extra_keys=()):
    """The keys a branch is resolved against for §3.5's B3 and B4, a re-run's switch back, and a stay's kind: the run
    key set, the start's commit key and <extra_keys> (the end's commit key), none of them None."""
    return [k for k in list(rec.get("keys") or []) + [rec.get("commit_key"), *extra_keys] if k]


def _stay_kind(rec, head, merged, extra_keys=()):
    """The kind (STAY_KINDS) of the stay the record <rec> keeps on HEAD's branch <head>, which branch-merged read
    <merged>, where the preflight stays there though it would have left it (specs-repo-git §4 step 1); None where no
    stay can name it (_may_stay). Where <merged>, B2's branch: mid-run under a run typed mid-run (§3.5), else merged.
    Else None where branch-key resolves <head> to a key of the run key set, the start's commit key or <extra_keys> (the
    end's commit key) -- B3's branch, the run's own -- and otherwise B4's: mid-run under a run typed mid-run, else
    unkeyed. A key that is None is never one."""
    if not _may_stay(rec, head):
        return None
    if merged:
        return "mid-run" if rec.get("midrun") else "merged"
    if branch_key(head, _run_keys(rec, extra_keys))["key"]:
        return None
    return "mid-run" if rec.get("midrun") else "unkeyed"


def _stay_record(rec, branch, kind, reason, merged):
    """A stay's value (specs_git_state's stay): <branch>, <kind> (STAY_KINDS), <reason> (STAY_REASONS), the merged flag
    <merged>, and command, the open run's where the run was typed mid-run (§3.5), else None."""
    return {"branch": branch, "kind": kind, "reason": reason, "merged": bool(merged),
            "command": (rec.get("midrun") or {}).get("command")}


def _stay(run, branch, kind, reason, merged):
    """Keep <branch> as the run's stay (specs-repo-git §4 step 1), of <kind> (_stay_kind's), with <reason>
    (STAY_REASONS) and the merged flag <merged>. Saved at once, so a kill before the record's next save keeps it --
    the flush's commit after a refused leave, among them, which makes the branch read unmerged."""
    run["rec"]["stay"] = _stay_record(run["rec"], branch, kind, reason, merged)
    _save(run)


def _keep_stay(run, branch, merged, reason):
    """Where the preflight stays on <branch>, which branch-merged read <merged>, though it would have left it: the
    stay _stay_kind gives, kept with <reason>; none where it gives none."""
    kind = _stay_kind(run["rec"], branch, merged)
    if kind is not None:
        _stay(run, branch, kind, reason, merged)


def _ask_stay(run, head, reason):
    """specs-repo-git §3.3's G1, and a preflight that stops early (§1 rule 5): where a stay can name HEAD's branch
    <head> (_may_stay), ask branch-merged HEAD -- a read that moves nothing, which _merged reports once where it cannot
    answer, the branch then reading unmerged -- and keep the stay its answer and the run's keys give (_keep_stay), with
    <reason>."""
    if _may_stay(run["rec"], head):
        _keep_stay(run, head, _merged(run, "HEAD", head)["merged"], reason)


# specs-repo-git §3.5's open-run test: how long a record is read as open, and the read of HEAD's reflog for a leave --
# its newest REFLOG_COUNT entries, the call capped at REFLOG_CAP seconds (sb.git_bounded).
OPEN_DAYS = 7
REFLOG_COUNT = 1000
REFLOG_CAP = 30
_REFLOG_ENTRY = re.compile(r"HEAD@\{([0-9]+)\} (.*)")
_CHECKOUT_MOVE = re.compile(r"checkout: moving from (\S+) to (\S+)")


def _started_at(rec):
    """<rec>'s started, in seconds since the epoch; None where it is not a STAMP."""
    try:
        return calendar.timegm(time.strptime(rec.get("started") or "", "%Y-%m-%dT%H:%M:%SZ"))
    except (ValueError, TypeError, AttributeError):
        return None


def _left_since(root, branch, since):
    """Whether HEAD's reflog at <root> shows HEAD leaving <branch> at or after <since> (seconds since the epoch): a
    `checkout: moving from <branch> to <another branch>` entry among the REFLOG_COUNT newest that `reflog show
    --date=unix --format='%gd %gs' HEAD` prints, read newest first and no further back than <since>. A move from a
    branch to itself never counts, nor does a move onto <branch> from another -- an open run's own handoff onto its
    branch. False where the reflog cannot be read -- absent, disabled, or the call fails -- so the protection holds for
    as long as HEAD stands on the branch (specs-repo-git §3.5); a signal that ended the capped call is raised."""
    try:
        r = sb.git_bounded(root, REFLOG_CAP, "reflog", "show", "-n", str(REFLOG_COUNT), "--date=unix",
                           "--format=%gd %gs", "HEAD")
    except (NotRun, OSError) as e:
        if isinstance(e, NotRun) and _signal_of(e) is not None:
            raise
        return False
    if r.returncode != 0:
        return False
    for line in sb.text(r).split("\n"):
        entry = _REFLOG_ENTRY.fullmatch(line)
        if entry is None:
            continue
        if int(entry.group(1)) < since:
            break
        move = _CHECKOUT_MOVE.fullmatch(entry.group(2))
        if move is not None and move.group(1) == branch and move.group(2) != branch:
            return True
    return False


def _on_branch(rec, head):
    """§3.5's branch test: HEAD's branch <head> is the branch the record <rec> recorded, or one branch-key resolves to
    a key of its key set -- an open run that handed off onto its own branch (P13)."""
    return head is not None and (rec.get("branch") == head
                                 or bool(branch_key(head, [k for k in rec.get("keys") or [] if k])["key"]))


def _open_run(rec, head, top, now):
    """specs-repo-git §3.5's open-run test of the record <rec>, against HEAD's branch <head> in the repository whose top
    level is <top>, at <now> (seconds since the epoch): a start of this script made it (started_by_script), and that
    start set no specs_git flag (P34); it stands at done or at one of start's own stages (START_STAGES) and holds no
    end_commit; it is not marked protects: false; its top is <top>; it started within OPEN_DAYS; <head> passes the
    branch test (_on_branch); and HEAD's reflog shows no leave of <head> since its started (_left_since), read last."""
    if not isinstance(rec, dict) or not rec.get("started_by_script") or rec.get("specs_git"):
        return False
    if not (rec.get("stage") == "done" or rec.get("stage") in START_STAGES) or rec.get("end_commit"):
        return False
    if rec.get("protects") is False or not top or not rec.get("top"):
        return False
    if not sb.same_folder(rec["top"], top):
        return False
    since = _started_at(rec)
    if since is None or now - since > OPEN_DAYS * 86400 or not _on_branch(rec, head):
        return False
    return not _left_since(top, head, since)


# specs-repo-git §3.5's *A pipeline command asks first* (L3): the five logging commands, which never ask at their
# start; every other command asks, a new one among them. SRG §3.5's paragraph lists the same five, the list a run by
# hand reads, and the selftest holds the two equal.
ASK_EXEMPT = ("/diagnose-session", "/feedback", "/prompt", "/prompt-brainstorm", "/prompt-grill-me")


def open_runs_of(state, session, head, top, now, own=None):
    """(path, record) for every record of the session <session> -- every command's, parked ones included (state.records)
    -- save the one at the path <own>, that §3.5's open-run test (_open_run) passes on HEAD's branch <head> in the
    repository whose top level is <top>, at <now>: oldest started first."""
    return [(full, rec) for full, rec in state.records(session) if full != own and _open_run(rec, head, top, now)]


def end_protection(state, session, command, found, stamps):
    """§3.5's answer *Finished or abandoned*, given in the call of <command> that carries the stamps <stamps> (--ended)
    -- a first start's, a start --rerun's or --resume's before a move, a require-on-main --repair call's before row C's repair, a
    branch-check call's before its switch or its fast-forward of the run's own branch, or a handoff act call's before its move
    (specs_git_handoff.others_open): for each (path, record) of <found>
    whose started <stamps> names, the run's protection ended, nothing deleted -- a record of this command at
    <command>.json parked, parked: true and protects: false (state.park), since a start of this command saves its own
    record there, and a re-run's, a repair's or a switch's answer parks it alike; any other record, parked or not,
    marked protects: false where it lies (state.stop_protecting) -- each gaining ask_ended_by, {command: <command>,
    at: now}, so the run's own end still finds it by --started (P3). The stamps it ended, in <found>'s order."""
    main = state.path(session, command)
    by = {"command": command, "at": time.strftime(state.STAMP, time.gmtime())}
    ended = []
    for full, rec in found:
        if rec.get("started") not in stamps:
            continue
        if full == main:
            state.park(session, command, protects=False, ended_by=by)
        else:
            state.stop_protecting(full, ended_by=by)
        ended.append(rec.get("started"))
    return ended


def ask_runs(lines, head, found):
    """§3.5's question's runs, for the open runs <found> ((path, record), oldest first) on HEAD's branch <head>: (each
    run's command, started, key set and <head>; <runs>, each rendered by ask.run and joined by "; ") -- the start's
    question's (_ask_start), and the moving question's, a re-run's or a continuation's before a move, row C's repair's before its switch,
    branch-check's before its switch, or a handoff act call's before its move (specs_git_handoff.others_open)."""
    runs = [{"command": rec.get("command"), "started": rec.get("started"),
             "keys": [k for k in rec.get("keys") or [] if k], "branch": head} for _, rec in found]
    shown = "; ".join(lines.fill("ask.run", {"<command>": r["command"], "<started>": r["started"],
                                             "<keys>": open_run_keys(r)}) for r in runs)
    return runs, shown


def _parked_keep(rec):
    """state.unpark's keep for a parked record <rec> (specs-repo-git §3.5): only one marked parked: true (N3), and only
    where the open-run test, applied to it, still finds that run on HEAD's branch -- HEAD, read in the parked record's
    own repository (its top), on the branch it recorded or one a key of it names (_on_branch), and HEAD's reflog
    showing no leave of that branch since its started (_left_since)."""
    top = rec.get("top") if isinstance(rec, dict) else None
    if not rec.get("parked") or not top or not os.path.isdir(top):
        return False
    head, since = _head_branch(top), _started_at(rec)
    if since is None or not _on_branch(rec, head):
        return False
    return not _left_since(top, head, since)


def _keys_differ(rec, keys):
    """M1 (specs-repo-git §3.5): whether the run key set the record <rec>'s start recorded and <keys>, a later start's
    of the same command, differ -- compared as sets, order-insensitive, and only where both hold a key: a second piece
    of work typed while the first stands, which keeps the first run protected. The same set, or either start
    recording none (a keyless command), is a restart, which ends that protection."""
    theirs = {k for k in (rec.get("keys") or []) if k} if isinstance(rec, dict) else set()
    ours = {k for k in keys if k}
    return bool(theirs) and bool(ours) and theirs != ours


def _restarts(state, session, command, keys, head, top, now):
    """The paths of this command's parked records (parked: true) that a plain start with the run key set <keys> ends
    the protection of (specs-repo-git §3.5): each one the open-run test passes on HEAD's branch <head> whose key set is
    not other than <keys> (_keys_differ) -- the same work typed again. A parked record whose key set differs stays
    protecting, as one marked protects: false already protects nothing."""
    return [full for full, o in state.mine(session, command)
            if full != state.path(session, command) and o.get("parked") is True and not _keys_differ(o, keys)
            and _open_run(o, head, top, now)]


def _block_part(block, label, text):
    """<block> with the part <label> opens -- its line from the label on, and the indented lines that continue it --
    replaced by the part <text> makes (specs_git_lines.part): the label and <text>'s sentences, unwrapped on one line, each
    command on a line of its own beneath; an empty <text> (a Fix part with nothing to run, or nothing it can give ready to
    paste, specs-repo-git §5) leaves the label alone. ValueError where <block> has no such part: it is not a block §5
    renders."""
    rows = block.split("\n")
    i = next((k for k, row in enumerate(rows) if row.startswith(label)), None)
    if i is None:
        raise ValueError("_block_part: the block has no %s part" % label)
    j = i + 1
    while j < len(rows) and rows[j].startswith(" "):
        j += 1
    return "\n".join(rows[:i] + _load_module("specs_git_lines").part(label, text) + rows[j:])


def _g2_block(lines, specs, branch, default, variant=None, values=None):
    """specs-repo-git §5's G2 block for <branch>; with <variant> (implement: a direct /implement run from inside the
    specs repository; session and self: session-branch mode, on another branch or on the session branch itself, their
    <identity> in <values>; no-identity: session-branch mode where §8.1 resolves no identity), its Not done, Fix and If
    ignored parts are the g2.<variant>.* prose SRG gives in their place, each unwrapped on its one line. The mode's
    variants take precedence over implement (§5)."""
    block = lines.T["g2"]
    if variant:
        for label, part in (("Not done:", "not_done"), ("Fix:", "fix"), ("If ignored:", "if_ignored")):
            block = _block_part(block, label, lines.T["g2.%s.%s" % (variant, part)])
    return lines.fill(block, dict({"<SPECS_PATH>": specs, "<branch>": branch, "<default>": default,
                                   "<your initials>": "<your initials>"}, **(values or {})))  # the person's to put in


def _g2_midrun(lines, block, midrun):
    """specs-repo-git §5's mid-run form of a rendered G2 <block>, any variant (P25): its Fix emptied, since no switch is
    to be run while the open run <midrun> ({command, started, branch, keys}) stands on the branch, and its If ignored
    g2.midrun.if_ignored, naming that run's command and branch. How the start prints it, and how end repeats the plain
    block the record keeps."""
    block = _block_part(block, "Fix:", "")
    return _block_part(block, "If ignored:", lines.fill("g2.midrun.if_ignored", {
        "<command>": midrun.get("command"), "<keys>": open_run_keys(midrun), "<branch>": midrun.get("branch")}))


def _fix_alone(lines, block):
    """<block>, from a run's record, its Fix: alone on its line: a run that started before the plugin was updated to 1.176.0
    keeps one whose first command stands behind the label, where _make_default_fix would not find it."""
    return re.sub(r"(?m)^Fix: +(?=\S)(?=(.*))", lambda m: "Fix:\n" + lines.INDENT if lines.COMMAND.match(m.group(1)) else m.group(), block)


def _make_default_fix(lines, specs, default, ref, block):
    """specs-repo-git §5 part 3: <block> with its Fix, where its first command opens with the switch to <default>
    (g2.self.fix's text, which G2's plain block and g1.merged.fix open with too), opening with fix.make-default in that
    switch's place where refs/heads/<default> names no commit and <ref>, <default-ref>, names one: the branch made with
    no configuration write, its upstream set best-effort behind a `;`, then `switch --no-guess`, so git's guess, whose
    upstream write half-moves the checkout where .git/config cannot be written (§3.5), is never reached, and the line
    runs again after a refused switch. Judged each time a block is printed: a form an earlier print made is turned back
    into the plain switch first, so the start's block and the end's repeat of it each name what the clone needs then. Under
    it, judged so too, fix.held or fix.prunable where another worktree has <default> checked out, since git refuses the
    switch while it does (specs_git_handoff's _held).
    Any other block, or one with no default to name, is returned as it is."""
    if not block or not default or not ref:
        return block
    values = {"<SPECS_PATH>": specs, "<default>": default, "<default-ref>": ref}
    switch, made = lines.fill("g2.self.fix", values), lines.fill("fix.make-default", values)
    rows = block.split("\n")
    i = rows.index("Fix:") + 1 if "Fix:" in rows else len(rows)  # the Fix's first command, where it holds one
    text = rows[i].strip() if i < len(rows) and rows[i].startswith(" ") else ""
    text = switch + text[len(made):] if text.startswith(made) else text
    if text == switch or text.startswith(switch + " "):
        missing = sb.rev(specs, "refs/heads/" + default) is None and sb.rev(specs, ref) is not None
        rows[i] = lines.INDENT + (made + text[len(switch):] if missing else text)
        held = _load_module("specs_git_handoff").held_by(sb, specs, default)
        if held:  # the record keeps the block without these lines, so no earlier print's stand here
            rows[i + 1:i + 1] = [lines.INDENT + x for x in lines.fill("fix." + held[0], dict(values, **{
                "<worktree>": lines.AsIs(lines.sq_path(held[1]))})).split("\n")]
    return "\n".join(rows)


def _inside(top):
    """Whether the current directory is in the work tree whose top level is <top>: a direct /implement run from inside
    the specs repository (specs-repo-git §5)."""
    try:
        here = _git_line(os.getcwd(), "--show-toplevel")
    except OSError:
        return False
    return bool(here and top) and sb.same_folder(here, top)


def _once(run, key, tid, values):
    """A report specs-repo-git prints once in a run however many asks give it: template <tid> filled with <values>,
    printed unless the record's reported list holds <key>, which it then does -- so neither a resume after a budget
    stop nor a --rerun, which carries the list, prints it again."""
    rec = run["rec"]
    if key not in rec["reported"]:
        rec["reported"].append(key)
        _emit(run, run["lines"].fill(tid, values))


def _stderr(e):
    """The one line an entry point's CLI prints on stderr for <e>, which specs-repo-git's reports quote."""
    return "specs-git: not run (%s)" % " ".join(str(e).split())


def _merged(run, ref, branch, landed=None):
    """branch_merged of <ref>, the branch <branch> or HEAD standing on it, against the record's default ref. Where it
    cannot answer -- a default ref that does not resolve among the causes, as on an origin that holds no default
    branch yet -- specs-repo-git §3.5's report, pre.merged-unknown, once for <branch> in a run; the branch is then
    read unmerged, the answer that never deletes it. tip: the commit <ref> named, read before the test, which a -D line
    names, so that one run once the branch has moved deletes nothing."""
    rec, tip = run["rec"], sb.rev(run["specs"], ref)
    try:
        if not rec["default_ref"]:
            raise NotRun("the default branch has no ref to test against")
        return dict(branch_merged(run["specs"], ref, rec["default_ref"], landed), tip=tip)
    except NotRun as e:
        _once(run, "pre.merged-unknown " + branch, "pre.merged-unknown",
              {"<branch>": branch, "<the first line of its stderr>": _stderr(e)})
        return {"merged": False, "test": None, "tip": tip}


def _status(run):
    """status() of the checkout; where it cannot run, specs-repo-git §2.1's report, pre.status-failed, once in a run,
    and None: G1 then has no path to find and the flush stages nothing, and the preflight goes on."""
    try:
        return status(run["specs"])
    except NotRun as e:
        _once(run, "pre.status-failed", "pre.status-failed", {"<the first line of its stderr>": _stderr(e)})
        return None


def _scope(run, branch):
    """push_scope() of <branch> -- §8.4's form for the session branch in session-branch mode; where it cannot run, §4
    step 5's report, pre.scope-failed, once for <branch> in a run, and None: nothing is pushed, B4 names no count, and
    the preflight goes on."""
    rec = run["rec"]
    session = rec.get("mode") == "on" and branch == rec.get("session_branch")
    try:
        return push_scope(run["specs"], branch, rec["default_ref"] if session else None)
    except NotRun as e:
        _once(run, "pre.scope-failed " + branch, "pre.scope-failed",
              {"<branch>": branch, "<the first line of its stderr>": _stderr(e)})
        return None


def _d_sees(root, branch):
    """specs-repo-git §3.4: whether `branch -d` can see <branch> merged from here -- its upstream, where that ref
    exists, holds its tip; else HEAD does."""
    up = sb.text(sb.git(root, "for-each-ref", "--format=%(upstream)", "refs/heads/" + branch))
    into = up if up and sb.rev(root, up) else "HEAD"
    return sb.git(root, "merge-base", "--is-ancestor", "refs/heads/" + branch, into, check=False).returncode == 0


def _remove_refusal(root, branch):
    """specs-repo-git §1 rule 8: a deleted branch's push-refusal record goes with it -- the file, and the configuration
    key where .git/config can be written (branch -d removed its section there already where it could)."""
    path = sb.refusal_path(root, branch)
    if path:
        try:
            os.remove(path)
        except OSError:
            pass
    key = "branch.%s.workflowsPushRefused" % branch
    if sb.config(root, key) is not None:
        sb.git(root, "config", "--unset", key, check=False)


def _record_file(run, branch):
    """<branch>'s push-refusal record, where that file stands: what the -D line has removed too, since branch -D, unlike
    -d here, does not take the record with it; else None."""
    path = sb.refusal_path(run["specs"], branch)
    return path if path and os.path.isfile(path) else None


def _delete(run, branch, merged):
    """`branch -d <branch>`, never -D (specs-repo-git §3.4, and §3.5's B2), <merged> being _merged's answer for it. Where it deleted the branch -- exit 0, or the branch gone, as git leaves it where it could not write
    .git/config -- the push-refusal record removed, pre.deleted, and pre.b2-config where the branch's configuration
    still stands. Otherwise pre.delete-failed; for B2 on a branch merged by its second, third or fourth test, then
    pre.b2-squash, which names the record's removal too, the branch recorded in advised_D so the run gives the -D line once. Whether
    the branch was deleted."""
    rec, specs, lines = run["rec"], run["specs"], run["lines"]
    r = sb.git(specs, "branch", "-d", branch, check=False)
    if r.returncode != 0 and sb.rev(specs, "refs/heads/" + branch) is not None:
        _emit(run, lines.fill("pre.delete-failed", {"<branch>": branch, "<git's first error line>": _first_line(r, error=True)}))
        if merged["test"] in (2, 3, 4):
            _emit(run, lines.fill("pre.b2-squash", {"<branch>": branch, "<default>": rec["default"], "<SPECS_PATH>": specs,
                                                    "<tip>": merged["tip"], "<record>": _record_file(run, branch)}))
            if branch not in rec["advised_D"]:
                rec["advised_D"].append(branch)
        return False
    _remove_refusal(specs, branch)
    _emit(run, lines.fill("pre.deleted", {"<branch>": branch}))
    if sb.config(specs, "branch.%s.merge" % branch) or sb.config(specs, "branch.%s.workflowsPushRefused" % branch):
        _emit(run, lines.fill("pre.b2-config", {"<branch>": branch, "<SPECS_PATH>": specs}))
    return True


def _refused_line(lines, specs, branch, default, p, extra=None):
    """specs-repo-git §4 step 6's refusal inside §3.4, for push()'s result <p>: pre.refused, with the remedy §6's push
    refused row gives (_refused_remedy), in the form <extra>'s facts give it (the session branch's, or the one that says the
    mode turns on); or, where the refusal could be recorded neither way, that a later run pushes the branch again, with no
    remedy."""
    kept = p["recorded"] is not None
    f = dict({"branch": branch, "default": default, "specs": specs, "record": p["record"], "record_kind": p["recorded"]},
             **(extra or {}))
    return lines.fill("pre.refused", {
        "<branch>": branch, "<the reason in parentheses>": p["reason"], "<error>": p["record_error"],
        "<the remedy>": _refused_remedy(lines, "push-refused", f) if kept else None,
        lines.placeholder("pre.refused", "<is recorded"): 0 if kept else 1})


def _session_rejected_preflight(lines, branch, default, sync):
    """specs-repo-git §3.4: the session branch <branch>'s push-rejected row in its Specs preflight: form, and, where
    <sync> (the flush's commit's) gives a conflict the source origin/<branch> -- where the row takes its conflict
    ending -- §6's clause for those paths after it, the clause that ending points at."""
    row = _row_line(lines, "rejected", {"sha7": "-", "files": 0, "branch": branch, "session_branch": branch, "sync": sync})
    v = {"<identity>": _identity(branch), "<default>": default}
    return lines.joined(lines.preflight_form(row), _conflict_clause(
        lines, "app.session.conflict-origin", "origin/" + branch, sync, v))


def _push(run, branch, sync=None):
    """specs-repo-git §4 steps 5-6 for <branch> inside §3.4: push_check, its conditions in step 5's order and
    push-scope last, measured by _scope, which reports where it cannot run; then the push. A condition that fails,
    and a push that lands, print nothing here; a refusal and a failure print their Specs preflight: forms. The outcome
    (held where a condition failed or push-scope could not run) and set_upstream, which a rejected push's replay
    repeats. In session-branch mode nothing is replayed (§4 step 6): a rejection of the session branch prints its
    push-rejected row in its Specs preflight: form -- with the conflict ending, followed by §6's clause for origin's
    copy, where <sync>, the flush's commit's, names that source (§3.4) -- and one of a plugin branch prints push
    rejected with reason.session-mode and its remedy wrapped
    in the session branch's lift and put-back; either is outcome unreplayed, which queues and names no replay."""
    rec, specs, lines = run["rec"], run["specs"], run["lines"]
    in_mode = rec.get("mode") == "on"
    sbranch = rec.get("session_branch") if in_mode else None
    check = push_check(specs, branch, rec["default"], session_branch=sbranch, default_ref=rec["default_ref"],
                       measure=lambda root, b: _scope(run, b))
    if check["row"] is not None:
        return {"outcome": "held", "set_upstream": False}
    p = push(specs, branch, check["set_upstream"])
    session = sbranch is not None and branch == sbranch
    if p["outcome"] == "refused":
        extra = {"session_branch": branch} if session else _mode_on_facts(specs, rec.get("mode"), branch, rec["default"])
        _emit(run, _refused_line(lines, specs, branch, rec["default"], p, extra))
    elif p["outcome"] == "failed":
        _emit(run, lines.preflight_form(_row_line(lines, "failed", {"sha7": "-", "files": 0, "branch": branch,
                                                                    "reason": p["reason"]})))
    elif p["outcome"] == "rejected" and in_mode:
        f = {"sha7": "-", "files": 0, "branch": branch, "specs": specs, "default": rec["default"],
             "standing": _head_branch(specs), "register_rebuild": False, "error": None, "preflight": True}
        if session:
            _emit(run, _session_rejected_preflight(lines, branch, rec["default"], sync))
        else:
            _emit(run, _replay_line(lines, {"row": "rejected", "why": None, "reason": "session-mode"}, None,
                                    dict(f, session_branch=sbranch, meets=_pull_meets(specs, branch, "session-mode"))))
        return {"outcome": "unreplayed", "set_upstream": check["set_upstream"]}
    return {"outcome": p["outcome"], "set_upstream": check["set_upstream"]}


def _pulls(rec):
    """Whether B2's and B4's move pulls: where <default-ref> is origin/<default> (specs-repo-git §3.5, as the catch-up
    in §3.4 names it); with no origin there is nothing to pull."""
    return _at_origin(rec["default_ref"], rec["default"])


def _session(run):
    """start's _Session where specs-repo-git §8.3 wraps the moves: session-branch mode on with a session branch, never
    under misrooted; else None, every move then unwrapped -- with no identity, as §8.1 says. A call that could not run
    prints pre.session-not-run; a creation by a commit made here is saved as session_branch_created (§8.2)."""
    rec, lines = run["rec"], run["lines"]
    if rec.get("mode") != "on" or not rec.get("session_branch") or rec.get("specs_git") == "misrooted":
        return None

    def report(err):
        _emit(run, lines.fill("pre.session-not-run", {"<the first line of its stderr>": err}))

    def created(base):
        rec["session_branch_created"] = base
        _save(run)

    return _Session(lines, run["specs"], rec["session_branch"], rec["default"], rec["default_ref"],
                    session_subject(rec["commit_key"], run["command"]), report, created)


def _closing_put_back(run):
    """specs-repo-git §8.3: the preflight ends with put-back in session-branch mode, whether or not it moved the
    checkout and where a guard ended it, never under misrooted -- here, where start's stages reach done (a guard
    included) or a call stops on an error. Not at a budget stop: that is a boundary between calls, not the preflight's
    end, and none falls between a lift and its put-back -- the budget is checked before each wrapped move's lift, and
    each lift's put-back runs in the same call -- so at every call's return the overlay stands as the last put-back,
    or the run before it, left it."""
    sess = _session(run)
    if sess is not None and run["rec"].get("gate") == "pass":
        sess.put_back()


def _before_move(run, tid, target):
    """specs-repo-git §3.5's *A re-run asks before it moves*, on a call that is not its run's first start -- a start
    --rerun, or a start --resume that finds its run's record (run["goes_on"]) -- before one of the moves its stages
    make: _fetch's switch back, _flush's catch-up and merged-branch leave and the replay its rejected push of HEAD's
    branch hands out, _disposition's B2 and B4, each before the lift that wraps it in session-branch mode and any
    budget check made for it:
    _moving_question, the only place a start loads specs_git_handoff.py, over every record of the session but this
    run's own, whichever started first, the move named by the template <tid> (ask.rerun.*) filled with <target>. Where
    a run it finds is named by none of the call's --ended stamps (run["ended"]), _Asked, its answer call the same start
    call as given (run["call"]), its record named, with --ended for those stamps and each run it asks about; one they
    name has had its protection ended as the call began (_answered), so the move goes on. Nothing on a first start, which asked
    before it saved anything, or stays under the run it found (rec["midrun"])."""
    if not run.get("goes_on"):
        return
    call = run["call"]
    ask = _moving_question(run, tid, target, run["ended"], lambda stamps: _start_call(
        run["command"], call["args"], call["budget"], call["started"] or run["rec"]["started"], rerun=call["rerun"],
        resume=call["resume"], ended=stamps))
    if ask is not None:
        raise _Asked(ask)


def _moving_question(run, tid, target, ended, call):
    """§3.5's moving question before one move of a start's or of its replay's (specs_git_handoff.others_open), the move
    named by the template <tid> filled with <target>, <ended> the call's --ended and <call> its answer call's builder;
    None where no run is open there that <ended> does not name."""
    move = {"command": run["command"], "the move": run["lines"].fill(tid, {"<target>": target}), "call": call,
            "timeout_ms": START_TIMEOUT_MS}
    return _load_module("specs_git_handoff").others_open(_handoff_host(), run["rec"]["top"], run["session"],
                                                         run["rec"]["started"], ended, move)[0]


def _beside(run, head, top, now):
    """The runs open beside this one on HEAD's branch <head> (open_runs_of), its own record left out."""
    own = run.get("record_path") or run["state"].path(run["session"], run["command"])
    return open_runs_of(run["state"], run["session"], head, top, now, own=own)


def _under(run, head):
    """The open run whose files this start leaves alone, and whose mid-run forms its guards take: the one it was typed
    under (rec["midrun"]), or, on a call that goes on, the oldest open beside it; else None."""
    rec = run["rec"]
    if rec.get("midrun") or not run.get("goes_on") or head is None:
        return rec.get("midrun")
    for _, other in _beside(run, head, rec["top"], time.time()):
        return {"command": other.get("command"), "started": other.get("started"), "branch": head,
                "keys": list(other.get("keys") or [])}
    return None


def _answered(run, head, top, now):
    """The runs whose protection this call's --ended ends before anything else it does, on a call that goes on: every
    run open beside it, where a stamp names each -- the answer then holds however the call goes, a budget stop before
    its move among them -- and none where one is unnamed, since the move will ask about it (_before_move)."""
    found = _beside(run, head, top, now)
    return found if all(o.get("started") in run["ended"] for _, o in found) else []


def _to_default(run, branch, field):
    """B2's and B4's move (specs-repo-git §3.5), which §3.4's merged-branch leave also makes outside session-branch
    mode: switch to the default branch, <field> (b2_left or b4_left) saved as <branch>, then `pull --ff-only --no-rebase
    origin <default>` where _pulls holds, the line it returns printed (_pull_line). git's first error line where
    it refused the switch, nothing moved; else None. In session-branch mode with a session branch this is the one place
    B2's and B4's switch and pull are wrapped in lift and put-back (§8.3, _Session.wrap), the caller's budget checked
    before it; a second unpreserved skips the move, which returns text.lift-unpreserved in place of git's first error
    line, so the step reports it as it would a refused switch (§8.3). With no identity the move runs unwrapped
    (§8.1). A switch that leaves the branch a stay names clears that stay (§4 step 1). Where no local <default>
    exists, _make_default creates it first, and the switch takes --no-guess, so git never makes the branch itself
    (§3.5): its own --guess writes an upstream as it switches, and where .git/config cannot be written it leaves the
    index and files on <default>'s tree with HEAD on the branch and exits 1, which this would read as a refusal."""
    rec, specs = run["rec"], run["specs"]

    def move():
        _make_default(specs, rec)
        r = sb.git(specs, "switch", "--no-guess", rec["default"], check=False)
        if r.returncode != 0:
            return _switch_refused(specs, r)
        rec[field] = branch
        if _stayed_on(rec, branch):
            rec["stay"] = None
        _save(run)
        if _pulls(rec):
            pulled = _pull_line(specs, rec["default"])
            if pulled:
                _emit(run, pulled)
        return None

    sess = _session(run)
    return move() if sess is None else sess.wrap(move)[1]


def _make_default(specs, rec):
    """specs-repo-git §3.5: where no local <default> exists, create it at <default-ref> by update-ref against the null
    id, which writes no configuration, then set its upstream to origin/<default> best-effort -- a configuration write
    that moves nothing, left unset with no word where .git/config cannot be written. Nothing where the branch exists,
    or where <default-ref> names no commit (the switch that follows then refuses). A switch git then refuses leaves
    this branch at <default-ref>, holding nothing a push would publish."""
    default, ref = rec.get("default"), rec.get("default_ref")
    if not default or not ref or sb.rev(specs, "refs/heads/" + default):
        return
    tip = sb.rev(specs, ref)
    if not tip:
        return
    if sb.git(specs, "update-ref", "refs/heads/" + default, tip, "0" * len(tip), check=False).returncode != 0:
        return
    if rec.get("remote") == "origin" and _at_origin(ref, default):
        sb.git(specs, "branch", "--set-upstream-to=" + ref, default, check=False)


def _leave(run, branch, merged, merged_flush=False):
    """B2's action (specs-repo-git §3.5), which §3.4 also runs to leave a merged branch before its flush
    (<merged_flush>, outside session-branch mode only): _to_default, then `branch -d`. Where git refuses the switch,
    the branch, which both read merged, is kept as the run's stay (§4 step 1, _keep_stay), and §3.4's leave prints
    pre.leave-failed and returns False, its flush going on from the branch. In §3.5 a refused
    switch stops the call (rule 5's pre.stopped), SRG wording no line for it. Where §3.5 reaches this, the session files
    are still dirty only where the flush's commit was Locked or failed, and git can then refuse to carry them -- an
    index.lock refuses every switch -- or, in session-branch mode, where the overlay holds them, which _to_default's
    lift returns to HEAD first. §3.5 can also meet them dirty where status could not run, the dirty set unknown, and
    under misrooted, where §3.4 does not run; §3.5 switches nothing in either (_disposition), so neither reaches this."""
    rec, specs, lines = run["rec"], run["specs"], run["lines"]
    default = rec["default"]
    why = _to_default(run, branch, "b2_left")
    if why is not None:
        _keep_stay(run, branch, True, "refused")
        if not merged_flush:
            raise NotRun("git switch %s: %s" % (default, why))
        _emit(run, lines.fill("pre.leave-failed", {"<branch>": branch, "<default>": default,
                                                   "<git's first error line>": why}))
        return False
    _delete(run, branch, merged)
    _save(run)
    return True


def _b4(run, branch):
    """B4's action (specs-repo-git §3.5): _to_default, then the report of the branch left, with the count of commits
    on it a push would publish where there are any. A refused switch stops the call, as in _leave's §3.5 case, the
    branch kept as the run's stay (§4 step 1, _keep_stay) before it does."""
    rec, specs, lines = run["rec"], run["specs"], run["lines"]
    default = rec["default"]
    why = _to_default(run, branch, "b4_left")
    if why is not None:
        _keep_stay(run, branch, False, "refused")
        raise NotRun("git switch %s: %s" % (default, why))
    scope = _scope(run, branch)
    n = len(scope["commits"]) if scope else 0
    _emit(run, lines.fill("pre.b4", {"<branch>": branch, "<default>": default})
          + (lines.fill("pre.b4.count", {"<N>": n}) if n else ""))


def _host_key_line(run):
    """specs-repo-git §3.2's host-key line, once in the run: pre.host-key naming origin's host and port as
    keyscan_target gives them, and <known-hosts name>, the name known_hosts holds the host's key under -- the host,
    or "[<host>]:<port>" where a port is named, double-quoted for the shell since [ is a pattern character there
    -- or pre.host-key.unnamed where it names none."""
    url = sb.git(run["specs"], "remote", "get-url", "origin", check=False)
    target = keyscan_target(sb.text(url) if url.returncode == 0 else None)
    if target["host"]:
        host, port = target["host"], target["port"]
        _once(run, "pre.host-key", "pre.host-key", {
            "<host>": host, "<port>": None if port is None else str(port),
            "<known-hosts name>": host if port is None else '"[%s]:%d"' % (host, port)})
    else:
        _once(run, "pre.host-key", "pre.host-key.unnamed", {})


def _fetch(run):
    """Stage fetch, specs-repo-git §3.2: the default branch's name and ref, and the fetch that freshens it -- a fetch
    that fails host-key verification printing pre.host-key once in the run, or pre.host-key.unnamed where
    keyscan_target names no host; the mode
    (§8.1, never under misrooted), with the session branch where it is on -- null with no identity -- and the second
    fetch, of the session branch alone, best-effort and silent where it fails; and, on a --rerun, §3.5's switch back to
    the branch the earlier start's B4 left, where a key of the new set names it, the commit key among them (_run_keys,
    the keys B3 and B4 read) -- asked first (_before_move), in session-branch mode inside lift
    and put-back (_Session.wrap), a skipped one reported as a refused one -- left undone, pre.rerun-stay printed, where
    status could not run earlier in the run (pre.status-failed in reported, which --rerun carries), the dirty set
    unknown, as _disposition stays then. A run typed mid-run holds no branch B4 left -- its first start switched
    nothing -- so a re-run that carries its open run makes no switch back (specs-repo-git §3.5). A gate that did not pass leaves nothing more to do; otherwise §3.2's held
    stage comes next -- under misrooted, which it never runs under, the disposition. The budget's one unit here covers
    both fetches: this stage is a call's first, whose first unit always goes ahead."""
    rec, specs = run["rec"], run["specs"]
    if rec["gate"] != "pass":
        return _advance(run, "done")
    run["budget"].check(FETCH_COST)
    fetched, found = [], {}
    rec.update(resolve_default(specs, fetch=True, fetched=fetched, found=found))
    if rec["offline"] and any(host_key_failed(call.stderr) for call in fetched):
        _host_key_line(run)
    misrooted = rec["specs_git"] == "misrooted"
    if rec["default"] is None:
        return _no_default(run, found["passed"], misrooted)
    if found["passed"]:
        _once(run, "pre.default-refused", "pre.default-refused", {"<default>": rec["default"], run["lines"].placeholder(
            "pre.default-refused", "<has a name"): 0 if found["refused"] else 1})
    if found["renamed"] and not rec["offline"]:
        _once(run, "pre.default-renamed", "pre.default-renamed", {
            "<old>": found["renamed"], "<default>": rec["default"], "<SPECS_PATH>": run["lines"].sq_path(specs)})
    if not misrooted:
        m = sb.mode(specs, rec["default"])
        rec["mode"], rec["session_branch"] = m["mode"], m["branch"] if m["mode"] == "on" else None
        if rec["session_branch"] and m["waiting"]:
            _once(run, "session.waiting", "session.waiting", _waiting(run["lines"], specs, m, rec))
        if rec["session_branch"] and rec["remote"] == "origin":  # one fetch naming both would fail whole while origin lacks it
            mine, theirs = "refs/heads/" + rec["session_branch"], "refs/remotes/origin/" + rec["session_branch"]
            sb.fetch(specs, CAP, "origin", "+%s:%s" % (mine, theirs), refs=(mine, theirs, rec["default_ref"]))
    left = rec["b4_left"]
    if left and not misrooted and branch_key(left, _run_keys(rec))["key"]:
        def current():
            return _head_branch(specs) or sb.text(sb.git(specs, "rev-parse", "--short", "HEAD"))

        def switch_back():  # --no-guess: a branch deleted since is never made again from origin's copy (§3.5)
            r = sb.git(specs, "switch", "--no-guess", left, check=False)
            if r.returncode != 0:
                return _switch_refused(specs, r)
            return None

        if "pre.status-failed" in rec["reported"]:
            _emit(run, run["lines"].fill("pre.rerun-stay", {"<current>": current(), "<branch>": left}))
        else:
            _before_move(run, "ask.rerun.switch-back", left)
            sess = _session(run)
            why = switch_back() if sess is None else sess.wrap(switch_back)[1]
            if why is None:
                rec["b4_left"] = None
            else:
                _emit(run, run["lines"].fill("pre.rerun-failed", {
                    "<branch>": left, "<git's first error line>": why, "<current>": current()}))
    _advance(run, "disposition" if misrooted else "held")


def _no_default(run, passed, misrooted):
    """specs-repo-git §3.2's *No default branch is known*, the end of the preflight there: pre.default-unknown, once in the
    run, its reason the third where origin gave a name that cannot be one (<passed>), and its .local form with no origin, where
    HEAD stands on a branch a handoff made -- save under misrooted, whose notice says what the run does, and on a detached
    HEAD, which goes on to G0's block."""
    rec, lines, head = run["rec"], run["lines"], _head_branch(run["specs"])
    if head is not None and not misrooted and rec["remote"] == "none":
        _once(run, "pre.default-unknown", "pre.default-unknown.local", {
            "<branch>": head, "<SPECS_PATH>": lines.sq_path(run["specs"]), lines.placeholder(
                "pre.default-unknown.local", "<Switch"): 0 if default_elsewhere(run["specs"]) else 1})
    elif head is not None and not misrooted:
        _once(run, "pre.default-unknown", "pre.default-unknown", {
            "<branch>": head, "<SPECS_PATH>": lines.sq_path(run["specs"]), lines.placeholder("pre.default-unknown", "<gave no answer"): (
                2 if passed else 0 if rec["offline"] else 1)})
    _advance(run, "done" if misrooted or head is not None else "guards")


def _held_stage(run):
    """Stage held, specs-repo-git §3.2's held stage, after the fetch and before the guards (never under misrooted, which
    _fetch skips past; nothing on a detached HEAD, P9): where this worktree's held record or a held ref stands,
    retry_held with start's budget as its check (P28) -- first, off <default> and outside session-branch mode, the
    held files P8 takes out of their entries kept in held_changed for the flush's line (§3.4) -- then its lines
    (_held_lines) and the run's snapshot updated for each path it lifted (P11). A budget stop inside it prints what
    it did before the stop and propagates, the stage left at held for start --resume, which runs it again from its
    start, passing retry_held the entries already tried and reported (held_attempted), which it keeps and reports
    nowhere again; so does an error after its first write, which start reports. held_attempted is cleared as the
    stage ends. Then, outside session-branch mode with HEAD off <default>, <default>'s push: where local <default>
    holds commits a push would publish (_scope, origin being the remote; not measured where origin/<default> already
    holds local <default>, which leaves none), the budget checked, then _push, pre.pushed-left where it went; a
    rejection saves the record at held and returns next naming replay --for start --branch <default>, which
    _replay_start advances to guards (P21)."""
    rec, specs, lines = run["rec"], run["specs"], run["lines"]
    default, head = rec["default"], _head_branch(specs)
    if head is None or not default:
        rec["held_attempted"] = []  # every exit of the stage clears it
        return _advance(run, "guards")
    outside = head != default and rec.get("mode") != "on"
    if held_entries(specs) or sb.text(sb.git(specs, "for-each-ref", "--count=1", "--format=%(refname)", HELD_REF)):
        if outside:
            gone = _p8_gone(specs)[1]
            changed = set().union(*gone.values())
            if changed:
                rec["held_changed"] = sorted(set(rec.get("held_changed") or []) | changed)
                _save(run)
        try:
            got = retry_held(specs, default, rec["default_ref"], rec.get("register_rebuild"),
                             check=lambda cost: run["budget"].check(cost), settled=rec.get("held_attempted") or [])
        except (_Stop, LandStopped) as e:
            _held_lines(run, head, getattr(e, "partial", None))
            raise
        _held_lines(run, head, got)
    local, up = sb.rev(specs, "refs/heads/" + default), sb.rev(specs, "refs/remotes/origin/" + default)
    if outside and rec.get("remote") == "origin" and local is not None \
            and not (up is not None and (local == up or sb.is_ancestor(specs, local, up))):
        commits = (_scope(run, default) or {}).get("commits")
        if commits:
            run["budget"].check(PUSH_COST)
            done = _push(run, default)
            if done["outcome"] == "pushed":
                _emit(run, lines.fill("pre.pushed-left", {"<N>": len(commits), "<branch>": default}))
            elif done["outcome"] == "rejected":
                _save(run)
                return _replay_next(specs, run["command"], default, done["set_upstream"], "start",
                                    started=run.get("started"))
    rec["held_attempted"] = []  # the stage is done: nothing resumes it in this start
    _advance(run, "guards")


def _held_lines(run, head, got):
    """The held stage's lines for retry_held's object <got> (None: nothing to print), in this order: pre.here.finished
    for each here journal it finished with a commit; pre.held.landed for each entry landed, <branch> HEAD's
    <head>; pre.held.failed for each held again, its tail by mode_takes; pre.held.stuck for each that will not
    land, once in a run (reported), so a resume after a budget stop does not print it twice. Each failed and stuck
    entry's c2 goes into held_attempted, which a resumed stage passes retry_held as settled. Then the run's snapshot
    (start_dirty, where the start took one) updated for each path a lift wrote back, landed and finished alike: to
    the blob written back, or out of it where that is HEAD's version (P11), and the record saved."""
    if not got:
        return
    rec, specs, lines = run["rec"], run["specs"], run["lines"]
    default = rec["default"]
    for f in got.get("finished") or []:
        if f.get("here") and f.get("sha"):
            _emit(run, lines.fill("pre.here.finished", {"<branch>": f["branch"], "<sha7>": f["sha"][:7],
                                                         "<N>": f["files"]}))
    for x in got.get("landed") or []:
        _emit(run, lines.fill("pre.held.landed", {"<sha7>": x["sha"][:7], "<N>": x["files"], "<default>": default,
                                                  "<branch>": head}))
    tail = lines.placeholder("pre.held.failed", "<and the next run")
    for x in got.get("failed") or []:
        _emit(run, lines.fill("pre.held.failed", {"<default>": default, "<reason clause>": _land_clause(
            lines, x["refused"], default), tail: 1 if mode_takes(x["refused"]) else 0}))
    for x in got.get("stuck") or []:
        _once(run, "pre.held.stuck " + x["sha"], "pre.held.stuck", {
            "<default>": default, "<reason clause>": _land_clause(lines, x["refused"], default),
            "<SPECS_PATH>": rec.get("specs") or specs, "<sha7>": x["sha"][:7], "<specs-git.py's path>": SG_SCRIPT,
            "<default-ref>": rec["default_ref"]})
    tried = [x["sha"] for kind in ("failed", "stuck") for x in got.get(kind) or []]
    base = got["settled"] if "settled" in got else (rec.get("held_attempted") or [])  # as P8's rebuilds left it
    rec["held_attempted"] = list(dict.fromkeys(list(base) + tried))
    snap = rec.get("start_dirty")
    if isinstance(snap, dict):
        for x in [x for kind in ("landed", "finished") for y in got.get(kind) or [] for x in y.get("lifted") or []]:
            if x["blob"] == sb.blob(specs, "HEAD", x["path"]):
                snap.pop(x["path"], None)
            else:
                snap[x["path"]] = x["blob"]
    _save(run)


def _guards(run):
    """Stage guards, specs-repo-git §3.3: the first of G0, G1 and G2 that holds prints its §5 block, saved for end to
    repeat, and ends the preflight; G0 sets specs_git: blocked. G1 on a plugin branch then asks branch-merged HEAD
    (_ask_stay), once its block is in the record, so the stay's save holds both: on a branch the preflight would have
    left -- merged, or one no key of the run, nor its commit key, names -- outside session-branch mode, the stay is
    kept, reason g1, and G1 prints its landing form (§5, _g1_landing), the plain block saved for end; under a run typed
    mid-run, its mid-run form, stay or none. In session-branch mode
    with a session branch, G2 takes §5's session-branch lines, or, on the session branch itself, its own variant; with
    no identity, its no-identity variant. Under a run typed mid-run, G2 prints its variant's mid-run form (_g2_midrun),
    the variant's block saved for end."""
    rec, specs, lines = run["rec"], run["specs"], run["lines"]
    head, found, shown = _head_branch(specs), None, None
    if head is None:
        rec["specs_git"] = "blocked"
        found = ("G0", _g0_block(lines, specs, rec["default"]), [])
    else:
        listed = _status(run)
        other = listed["other"] if listed else []
        if other:
            rec["guard_in_progress"] = _g1_in_progress(specs)
            rec["guard_unread"] = [p for p in listed["unread"] if p in set(other)]
            found = ("G1", _g1_block(lines, specs, other, rec["guard_in_progress"], rec["guard_unread"]), other)
        elif head != rec["default"] and not branch_key(head, [])["plugin_branch"]:
            values = None
            if rec["mode"] == "on" and rec["session_branch"]:
                variant = "self" if head == rec["session_branch"] else "session"
                values = {"<identity>": _identity(rec["session_branch"])}
            elif rec["mode"] == "on":  # no identity: nothing is committed in the mode until one is set (§8.1)
                variant = "no-identity"
            else:
                variant = "implement" if run["command"] == "/implement" and _inside(rec["top"]) else None
            found = ("G2", _g2_block(lines, specs, head, rec["default"], variant, values), [])
    if found is None:
        return _advance(run, "flush")
    if not (rec["specs_git"] == "blocked" and found[0] != "G0"):  # a run --rerun carries blocked keeps G0's block,
        rec.update(guard=found[0], guard_block=found[1], guard_paths=found[2])  # which end repeats with its row
    if found[0] == "G1":  # after the block is in the record, so the stay's save holds both
        _ask_stay(run, head, "g1")
        shown = _g1_landing(lines, found[1], head, rec["default"], specs, found[2],
                            rec["stay"] if _stayed_on(rec, head) else None, _under(run, head),
                            in_progress=rec.get("guard_in_progress"), unread=rec.get("guard_unread") or [])
    elif found[0] == "G2" and _under(run, head):
        shown = _g2_midrun(lines, found[1], _under(run, head))
    _emit(run, _make_default_fix(lines, specs, rec["default"], rec.get("default_ref"), shown or found[1]))
    if found[0] == "G1" and not rec.get("guard_in_progress") and not _under(run, head):  # either form names nothing to run
        said = submodules_line(specs, _g1_behind(specs, found[2]))
        if said:
            _emit(run, said)
    _advance(run, "done")


def _flush(run):
    """Stage flush, specs-repo-git §3.4: the catch-up; outside session-branch mode, a merged plugin branch left by B2's
    action before a flush would commit on it, then the dirty session files committed on the current branch and
    pushed, or, with none dirty, the retry of its push -- in the mode, _flush_session. The stage's capped calls are one
    budget unit, checked before the first of them -- before the catch-up's lift in the mode: the stage resumes from its
    start, and a resume that repeated a catch-up whose pull failed would never reach the push. A push origin rejects as
    non-fast-forward returns next naming its replay, the stage left at flush, which the replay advances; the settle
    loop then starts on start --resume. Outside the mode, the held files whose working copy is still the version their
    entry holds are left out (_held_unchanged, read before the merged-branch leave and kept past it): only the rest
    count as dirty, and the commit takes only them; pre.held.changed follows the commit for each file the held stage
    took out of its entry as changed (held_changed) that the commit carries. Under a run typed mid-run (the record's
    midrun), nothing moves under the open run (P20): no catch-up, and, outside session-branch mode, no merged-branch
    leave, no commit on HEAD and no retry of HEAD's push -- the dirty files may be that run's work in progress; in the
    mode, whose commit never lands on HEAD, the mode's commit and push as always. On a call that goes on the catch-up's
    pull and the merged-branch leave each ask first (_before_move), before the stage's budget check, and so does the
    replay of HEAD's branch, which sb.replay makes by moving the branch and the checkout with it (read-tree -m -u):
    tested where the push was rejected, before next names that replay, which tests again itself (_replay_start). Where
    a run is open beside such a call (_under), the dirty files are left to it: no commit on HEAD, and no push of it."""
    rec, specs, lines = run["rec"], run["specs"], run["lines"]
    rec["settle_todo"] = None  # computed on entering the settle loop, after this branch's replay, if any
    checked = []

    def unit():
        if not checked:
            run["budget"].check(FLUSH_COST)
            checked.append(True)

    default = rec["default"]
    sess = _session(run)
    midrun = rec.get("midrun")

    def catching_up():  # just before the pull: a call that goes on asks first, then the budget
        _before_move(run, "ask.rerun.catch-up", default)
        unit()

    if not midrun:
        pulled = catch_up(specs, default, rec["default_ref"], on_write=catching_up, wrap=sess.wrap if sess else None)
        if pulled:
            _emit(run, pulled)
    if rec["mode"] == "on":
        return _flush_session(run, sess, unit)
    if midrun:
        return _advance(run, "settle")
    head = _head_branch(specs)
    listed = _status(run)
    exclude = _held_unchanged(specs, head, default) if listed else []
    left_out = set(exclude)
    dirty = [p for p in listed["artifact"] if p not in left_out] if listed else []
    refused = False
    if dirty and head != default and branch_key(head, [])["plugin_branch"]:
        merged = _merged(run, "HEAD", head)
        if merged["merged"]:
            _before_move(run, "ask.rerun.merged-leave", head)
            unit()
            refused = not _leave(run, head, merged, merged_flush=True)
            head = _head_branch(specs)
    if dirty and _under(run, head):  # they may be that run's work in progress, as under a run typed mid-run (above)
        return _advance(run, "settle")
    if dirty:
        c = commit_session_files(specs, session_subject(rec["commit_key"], run["command"]), exclude=exclude)
        if c["status"] == "locked":
            _emit(run, lines.preflight_form(lines.T["row.locked"]))
        elif c["status"] == "failed":
            _emit(run, lines.preflight_form(_row_line(lines, "commit-failed", {"error": c["error"]})))
        elif c["status"] == "in-progress":
            _emit(run, lines.preflight_form(_row_line(lines, "in-progress", {"error": c["error"]})))
        if c["status"] != "committed":
            return _advance(run, "settle")
        for line in _held_committed(lines, specs, list(rec.get("held_changed") or []), c["paths"], default):
            _emit(run, line)
        rec["held_changed"] = []
        if refused:
            _emit(run, lines.fill("pre.merged-flush", {"<branch>": head, "<sha7>": c["sha"][:7], "<default>": default,
                                                       "<SPECS_PATH>": specs}))
    elif not (_scope(run, head) or {}).get("commits"):
        return _advance(run, "settle")
    unit()
    done = _push(run, head)
    if done["outcome"] == "rejected":
        _before_move(run, "ask.rerun.replay", head)  # the replay moves HEAD's branch, and the checkout with it
        _save(run)
        return _replay_next(specs, run["command"], head, done["set_upstream"], "start", started=run.get("started"))
    _advance(run, "settle")


def _flush_session(run, sess, unit):
    """§3.4's flush in session-branch mode, past the catch-up, where the two cases are one: §8.2's commit, never on
    HEAD -- so no merged-branch leave comes first -- whose creation of the session branch, where it printed created:
    true, is reported here as pre.created.*; then the session branch pushed where it holds commits a push would publish
    and §4 step 5's conditions hold as §8.4 states them (_push: a rejection names no replay). A commit that could not
    run prints pre.session-not-run, and the push of what an earlier run left still goes ahead. With no identity (<sess>
    None) nothing is committed or pushed (§8.1). Nothing else is printed, save step 6's failure lines -- the session
    branch's rejection among them, followed by the conflict clause its ending points at (_session_rejected_preflight)."""
    rec, specs, lines = run["rec"], run["specs"], run["lines"]
    if sess is None:
        return _advance(run, "settle")
    c, err = sess.commit(carry=False)
    if c is None:
        _emit(run, lines.fill("pre.session-not-run", {"<the first line of its stderr>": err}))
    elif c["created"]:
        values = {"<identity>": _identity(sess.branch), "<base short sha>": c["base"]}
        if c["committed"]:
            _emit(run, lines.fill("pre.created.committed", dict(values, **{"<sha7>": c["committed"][:7]})))
        else:
            _emit(run, lines.fill("pre.created.empty", values))
    if sb.rev(specs, "refs/heads/" + sess.branch) is not None and (_scope(run, sess.branch) or {}).get("commits"):
        unit()
        _push(run, sess.branch, sync=(c or {}).get("sync"))
    _advance(run, "settle")


def _entries(root, lines):
    """What `diff-tree --stdin --raw` lists for each of <lines>, a commit, compared with its parent, or a commit and the
    one to compare it with: {the first commit of the line: [(path, as it was, as it is)]}, each of the two a (mode, blob
    id), None where no file stood. A commit that changes nothing is not in it."""
    if not lines:
        return {}
    out, at, fields = {}, None, iter(sb.nul_list(sb.git(
        root, "diff-tree", "--stdin", "-r", "-z", "--raw", "--no-abbrev", "--no-renames", "--root", data="".join(x + "\n" for x in lines).encode())))
    for field in fields:
        if field.startswith(":"):
            mode, now, blob, new = field[1:].split(" ")[:4]
            out[at].append((next(fields), None if mode == "000000" else (mode, blob), None if now == "000000" else (now, new)))
        else:
            at = field
            out[at] = []
    return out


def _nets(root, lines):
    """For each of <lines>, as _entries takes them, how often it adds each line of text more than it removes it, white space
    left out: {the first commit of the line: frozenset of (line, count)}. Any two diffs of the same two versions agree on
    that, whatever algorithm, context or function lines they were made with, so two changes that differ in it have
    neither of git's patch ids in common."""
    out, net, old, new = {}, {}, 0, 0
    for line in sb.git(root, "diff-tree", "--stdin", "-r", "-p", "-U0", "--no-renames", "--root",
                       data="".join(x + "\n" for x in lines).encode()).stdout.split(b"\n") if lines else ():
        if (old or new) and line[:1] in (b"+", b"-", b" "):
            old, new = old - (line[:1] != b"+"), new - (line[:1] != b"-")
            if line[:1] != b" ":
                text = b"".join(line[1:].split())
                net[text] = net.get(text, 0) + (1 if line[:1] == b"+" else -1)
        elif line.startswith(b"@@ -"):
            old, new = (int(x.partition(b",")[2] or 1) for x in line.split(b" ")[1:3])
        elif re.fullmatch(rb"[0-9a-f]{40}|[0-9a-f]{64}", line):
            net = out[line.decode()] = {}
    return {c: frozenset((text, n) for text, n in found.items() if n) for c, found in out.items()}


def _settle_look(root, names, default_ref):
    """(those of the local plugin branches <names> that _settle_branch has nothing to do on; the _Landed the others are asked
    with): one look over all of them, in a few git calls however many they are, where that function makes some fifteen for
    each. A branch is passed over where a push of it from here would take nothing -- origin's copy holds all of it, or this
    clone knows of none and it was never pushed, a branch push_check holds back -- and none of branch_merged's four tests can
    hold: the look only ever rules one out, by something the test needs, and never finds a branch merged. The second and
    the third need a commit of the default branch's that changes the same files, and the same lines in them (_nets); the
    fourth, a merge that leaves the default branch as it is (merge-tree --stdin, one call), and none does where the branch
    changed a file the default branch still has as it was at the fork, or added one it has not, in a folder it has not
    moved away. Whatever is not so plain goes to _settle_branch: a branch with a commit that has no
    parent, as an unrelated or a shallow history has, one with several merge bases, one that changes a submodule, and every
    one a call here fails on."""
    at, tips, copies, ups = _commit(root, default_ref), {}, {}, {}
    for line in sb.text(sb.git(root, "for-each-ref", "--format=%(objectname)%00%(refname)%00%(upstream)", "refs/heads/",
                               "refs/remotes/origin/")).split("\n"):
        oid, ref, up = line.split("\0")
        own = ref.startswith("refs/heads/")
        (tips if own else copies)[ref[len("refs/heads/" if own else "refs/remotes/origin/"):]] = oid
        ups[ref] = up
    asked = {b: tips[b] for b in names if b in tips and (b in copies or ups["refs/heads/" + b] != "refs/remotes/origin/" + b)}
    parents = {}
    if asked:
        for line in sb.text(sb.git(root, "rev-list", "--parents", "--stdin", data="".join(x + "\n" for x in (
                "^" + at, *asked.values(), *(copies[b] for b in asked if b in copies))).encode())).splitlines():
            commit, *of = line.split(" ")
            parents[commit] = of

    def held(tip):  # the commits of <tip>'s the default branch lacks, and those of its own they stand on
        mine, stand, todo = set(), set(), [tip]
        while todo:
            c = todo.pop()
            if c not in parents:
                stand.add(c)
            elif c not in mine:
                mine.add(c)
                todo += parents[c]
        return mine, stand

    looks, bases, shared = {}, set(), {}
    for b, tip in asked.items():
        mine, stand = held(tip)
        if not mine or not all(parents[c] for c in mine) or b in copies and copies[b] != tip and tip not in held(copies[b])[0]:
            continue
        if len(stand) > 1:  # the default branch was merged into it
            key = frozenset(stand)
            if key not in shared:
                shared[key] = set(sb.text(sb.git(root, "merge-base", "--all", tip, at)).split())
            stand = shared[key]
            if len(stand) > 1:
                continue
        base = min(stand)
        bases.add(base)
        looks[b] = types.SimpleNamespace(tip=tip, base=base, pair="%s %s" % (tip, base), mine=[c for c in mine if len(parents[c]) == 1],
                                         merges=any(len(parents[c]) > 1 for c in mine))
    if not looks:
        return set(), _Landed(root, default_ref)
    oldest = sb.git(root, "merge-base", "--octopus", *sorted(bases), check=False)
    oldest = sb.text(oldest) if oldest.returncode == 0 else None
    theirs = sb.text(sb.git(root, "rev-list", "--no-merges", at, *(["--not", oldest] if oldest else []))).splitlines()
    changed = _entries(root, theirs + sorted({c for x in looks.values() for c in x.mine}))
    whole = _entries(root, sorted({x.pair for x in looks.values()}))

    def modules(entries):
        return any(side and side[0] == "160000" for _, was, now in entries for side in (was, now))

    def paths(entries):  # as git's patch ids take a name, white space left out; no submodule, which a setting can hide from them
        return frozenset("".join(p.split()) for p, was, now in entries if not modules([(p, was, now)]))

    looks = {b: x for b, x in looks.items() if not modules(whole.get(x.tip, ())) and not any(modules(changed.get(c, ())) for c in x.mine)}
    names_of = {c: paths(changed.get(c, ())) for c in {*theirs, *(c for x in looks.values() for c in x.mine)}}
    ours = {names_of[c] for x in looks.values() for c in x.mine} | {paths(whole.get(x.tip, ())) for x in looks.values()}
    alike = {names_of[c] for c in theirs} & ours
    nets = _nets(root, sorted(c for c, of in names_of.items() if of in alike))
    pairs = _nets(root, sorted({x.pair for x in looks.values() if paths(whole.get(x.tip, ())) in alike}))
    landed = {(names_of[c], None if modules(changed.get(c, ())) else nets.get(c, frozenset())) for c in theirs if names_of[c] in alike}

    def matched(of, net):  # whether a commit of the default branch's can have the patch id of such a change
        return (of, net) in landed or (of, None) in landed

    tree, folders = {}, set()
    for line in sb.nul_list(sb.git(root, "ls-tree", "-r", "-z", at)):
        head, _, p = line.partition("\t")
        tree[p] = (head.split(" ")[0], head.split(" ")[2])
        while posixpath.dirname(p) and posixpath.dirname(p) not in folders:
            p = posixpath.dirname(p)
            folders.add(p)
    over, open_, moved = set(), {}, {}
    for b, x in looks.items():
        x.diff = whole.get(x.tip, [])
        if not x.merges and all(matched(names_of[c], nets.get(c, frozenset())) for c in x.mine) or x.diff and matched(
                paths(x.diff), pairs.get(x.tip, frozenset())):
            continue
        x.new = []  # the files it added that the default branch has not, each with the folders above it that branch has not either
        for p, was, now in x.diff:
            if was is not None and tree.get(p) == was:
                break
            if was is None and p not in tree:
                above, d = [], posixpath.dirname(p)
                while d:
                    above += [d] if d not in folders else []
                    d = posixpath.dirname(d)
                if not above:
                    break
                x.new.append(["%s:%s" % (x.base, d) for d in above])
        else:
            if x.diff:
                open_[b] = x
                moved.update((q, None) for of in x.new for q in of)
                continue
        over.add(b)
    if moved:  # one the fork has not either is a folder of the branch's own, which nobody moved
        plain = [q for q in moved if "\n" not in q]
        said = sb.git(root, "cat-file", "--batch-check", data="".join(q + "\n" for q in plain).encode("utf-8", "surrogateescape"))
        none = {q for q, line in zip(plain, said.stdout.split(b"\n")) if line.endswith(b" missing")}
        over |= {b for b, x in open_.items() if any(none.issuperset(of) for of in x.new)}
    left = [b for b in open_ if b not in over]
    if left:
        r = _merge_tree(root, "--stdin", "-z", "--no-messages", data="".join("%s %s\n" % (at, open_[b].tip) for b in left).encode())
        fields = iter(r.stdout.decode("utf-8", "surrogateescape").split("\0") if r.returncode == 0 else ())
        want = sb.text(sb.git(root, "rev-parse", at + "^{tree}"))
        for b, clean, got in zip(left, fields, fields):
            if clean not in ("0", "1") or not re.fullmatch("[0-9a-f]{40,64}", got):
                break
            for entry in fields:  # each file in conflict, then an empty one
                if not entry:
                    break
            if clean == "0" or got != want:
                over.add(b)
    return over, _Landed(root, default_ref, oldest)


def _settle(run):
    """Stage settle, specs-repo-git §3.4's loop over every other local plugin branch, less the current one and the one
    the merged-branch leave reported, computed on entering it -- past the current branch's replay, if any, so -d's
    test reads the HEAD that replay moved. Those _settle_look finds nothing to do on leave settle_todo at once; where it
    cannot be made, none does. A branch whose push origin rejects as non-fast-forward is queued in
    pending, {branch, set_upstream, standing}, and replayed after the loop, each replay in a call of its own: where
    any is queued, the stage moves to settle-done and next names the first. Each branch leaves settle_todo, and the
    record is saved, once it is settled, so a resume goes on from the next: a call whose budget is spent stops before
    one, and next is that resume."""
    rec, specs = run["rec"], run["specs"]
    if rec["settle_todo"] is None:
        head = _head_branch(specs)
        names = sb.text(sb.git(specs, "for-each-ref", "--format=%(refname:lstrip=2)", "refs/heads/")).splitlines()
        rec["settle_todo"] = [b for b in names if b and branch_key(b, [])["plugin_branch"] and b not in (head, rec["b2_left"])]
        _save(run)
    landed = None
    if rec["settle_todo"] and rec["default_ref"]:
        try:
            over, landed = _settle_look(specs, rec["settle_todo"], rec["default_ref"])
        except (NotRun, OSError, ValueError):  # each branch is then asked by itself, and says what it cannot tell
            over = ()
        rec["settle_todo"] = [b for b in rec["settle_todo"] if b not in over]
        _save(run)
    settled = False  # a call settles one branch at least, so each resume gets on
    while rec["settle_todo"]:
        if settled and run["budget"].spent():
            raise _Stop()
        _settle_branch(run, rec["settle_todo"][0], landed)
        rec["settle_todo"] = rec["settle_todo"][1:]
        _save(run)
        settled = True
    if rec["pending"]:
        _advance(run, "settle-done")
        return _queued_next(run, rec)
    _advance(run, "disposition")


def _settle_branch(run, branch, landed=None):
    """One branch of §3.4's loop: merged by ancestry -d can see, deleted as B2 deletes; merged otherwise, the -D
    advisory, once a run; unmerged, its commits a push would publish pushed where step 5's conditions hold. <landed>:
    branch_merged's."""
    rec, specs, lines = run["rec"], run["specs"], run["lines"]
    if sb.rev(specs, "refs/heads/" + branch) is None:  # gone since the loop listed it
        return
    merged = _merged(run, "refs/heads/" + branch, branch, landed)
    if merged["merged"]:
        if merged["test"] == 1 and _d_sees(specs, branch):
            _delete(run, branch, merged)
        elif branch not in rec["advised_D"]:
            _emit(run, lines.fill("pre.advisory-D", {"<branch>": branch, "<default>": rec["default"], "<SPECS_PATH>": specs,
                                                     "<tip>": merged["tip"], "<record>": _record_file(run, branch)}))
            rec["advised_D"].append(branch)
        return
    commits = (_scope(run, branch) or {}).get("commits")
    if not commits:
        return
    run["budget"].check(PUSH_COST)
    done = _push(run, branch)
    if done["outcome"] == "pushed":
        _emit(run, lines.fill("pre.pushed-left", {"<N>": len(commits), "<branch>": branch}))
    elif done["outcome"] == "rejected":
        rec["pending"].append({"branch": branch, "set_upstream": done["set_upstream"], "standing": _head_branch(specs)})


def _disposition(run):
    """Stage disposition, specs-repo-git §3.5: the first row that applies to the branch HEAD stands on. B1, B3 and a
    branch no row names stay where they are; B2 and B4 switch to the default branch -- under misrooted, they stay and
    print pre.stay instead, and where status could not run in this run (pre.status-failed in reported, which --rerun
    carries), the dirty set unknown, they stay and print pre.stay.unlisted -- the branch then kept as the run's stay
    (§4 step 1, _keep_stay), reason unlisted, B2's and B4's alike -- and under a run typed mid-run (the record's
    midrun), they stay and print pre.stay.midrun, naming the open run's command -- the branch kept as a mid-run stay,
    reason mid-run, outside session-branch mode (_stay_kind). One line where more than one holds (P14): the misrooted
    one, else the unlisted one, else the mid-run one. B2's and B4's refused switch keeps the branch too (_leave,
    _b4). On a call that goes on B2 and B4 each ask first (_before_move), before the pull's budget check. B3 and B4
    resolve the branch against the run key set with the start's commit key beside it (_run_keys), the keys a stay's
    kind is read by, so a branch B4 leaves or would have left is always one an unkeyed stay names."""
    rec, specs, lines = run["rec"], run["specs"], run["lines"]
    head, default = _head_branch(specs), rec["default"]
    if head is not None and head != default and branch_key(head, [])["plugin_branch"]:
        merged = _merged(run, "HEAD", head)
        if merged["merged"] or not branch_key(head, _run_keys(rec))["key"]:
            midrun = rec.get("midrun")
            stay = ("pre.stay" if rec["specs_git"] == "misrooted"
                    else "pre.stay.unlisted" if "pre.status-failed" in rec["reported"]
                    else "pre.stay.midrun" if midrun else None)
            if stay:
                _emit(run, lines.fill(stay, {"<branch>": head, "<default>": default,
                                             "<command>": (midrun or {}).get("command"),
                                             lines.placeholder(stay, "<switched"): 0 if merged["merged"] else 1}))
                if stay == "pre.stay.unlisted":
                    _keep_stay(run, head, merged["merged"], "unlisted")
                elif stay == "pre.stay.midrun":
                    _keep_stay(run, head, merged["merged"], "mid-run")
            else:
                _before_move(run, "ask.rerun.b2" if merged["merged"] else "ask.rerun.b4", head)
                if _pulls(rec):
                    run["budget"].check(PULL_COST)
                if merged["merged"]:
                    _leave(run, head, merged)
                else:
                    _b4(run, head)
    _advance(run, "done")


def _start_stages(run):
    """start's stages from the record's own, each saving the next as it ends: the call the run makes next where a
    stage hands one over -- <default>'s replay at held, the current branch's at flush, the first queued one at
    settle-done -- else None."""
    rec = run["rec"]
    while rec["stage"] != "done":
        stage = rec["stage"]
        if stage == "fetch":
            _fetch(run)
        elif stage == "held":
            nxt = _held_stage(run)
            if nxt:
                return nxt
        elif stage == "guards":
            _guards(run)
        elif stage == "flush":
            nxt = _flush(run)
            if nxt:
                return nxt
        elif stage == "settle":
            nxt = _settle(run)
            if nxt:
                return nxt
        elif stage == "settle-done":
            if rec["pending"]:
                return _queued_next(run, rec)
            _advance(run, "disposition")
        elif stage == "disposition":
            _disposition(run)
        else:
            raise NotRun("the record's stage %s is none of start's" % stage)
    return None


def _carry(rec, old):
    """--rerun: what the run's earlier start, the record <old>, set that a second preflight in the same run keeps in
    <rec> -- specs_git where this one sets none, with what set it (the misrooted notice; G0's block, which _guards then
    keeps beside a block the re-run prints), the -D advisories given and the once-a-run reports printed, the branch B2
    or the merged-branch leave reported (which §3.4's loop skips for the whole run), the branch B4 left, the declined
    paths, the session branch's creation by a call other than the flush, which the run carries to its end (§8.2),
    the commits a lift made on it before a gate's move, which the end reports (session_commits, §8.3), and
    the run's snapshot (§7), since a re-run takes none of its own and _close only narrows the one it carries, and the
    open run the earlier start was typed under (midrun), which start then tests again (specs-repo-git §3.5), the
    members of the tail the run has called (tail, specs_git_tail.py), and the run's earlier stamps (started_before,
    _earlier_stamps), so that any stamp its starts returned names the new record (state.find). Never the stay: each
    preflight derives its own (§4 step 1), so a stay's reason is always one this preflight met -- an early stop asks
    branch-merged afresh (_stop_stay) -- and none survives where this one would no longer leave the branch or has left
    it."""
    if rec["specs_git"] is None and old.get("specs_git"):
        rec["specs_git"] = old["specs_git"]
        if old["specs_git"] == "misrooted":
            rec["misrooted_notice"] = old.get("misrooted_notice")
        else:
            rec.update(guard=old.get("guard"), guard_block=old.get("guard_block"),
                       guard_paths=list(old.get("guard_paths") or []), guard_in_progress=old.get("guard_in_progress"),
                       guard_unread=list(old.get("guard_unread") or []))
    snap = old.get("start_dirty")
    rec.update(advised_D=list(old.get("advised_D") or []), reported=list(old.get("reported") or []),
               b2_left=old.get("b2_left"), b4_left=old.get("b4_left"), declined=list(old.get("declined") or []),
               session_branch_created=old.get("session_branch_created"),
               session_commits=list(old.get("session_commits") or []),
               start_dirty=dict(snap) if isinstance(snap, dict) else None,
               midrun=dict(old["midrun"]) if isinstance(old.get("midrun"), dict) else None,
               tail=dict(old["tail"]) if isinstance(old.get("tail"), dict) else {},
               started_before=_earlier_stamps(old))


def _earlier_stamps(old):
    """The started_before of a record that takes over <old>, a record of the same run (specs-repo-git §7): <old>'s
    own, then <old>'s started -- each stamp once, oldest first."""
    out = []
    for stamp in _load_module("specs_git_state").earlier(old) + [old.get("started")]:
        if isinstance(stamp, str) and stamp and stamp not in out:
            out.append(stamp)
    return out


def _queued_next(run, rec):
    """The call that replays the first branch <rec>'s pending queue holds (specs-repo-git §3.4, after the loop), naming
    <rec> by its own started, as every start-side next does (_resume_next)."""
    queued = rec["pending"][0]
    return _replay_next(run["specs"], run["command"], queued["branch"], bool(queued.get("set_upstream")), "start",
                        started=rec.get("started"))


def _start_result(run, nxt, replaced, error, ask=None):
    """start's JSON: what this call printed and hands over next, then the run's facts as the record now holds them --
    stay among them, which an end run by hand reads (specs-repo-git §3.3), the run's snapshot (start_dirty), the open
    run it was typed under (midrun), and started, the record's, which names the run's own record (§7); and ask: <ask>,
    the question a re-run's or a continuation's move returned (_before_move), next then null, and null on every other call -- a
    first start's question has a JSON of its own, holding print, [], and ask alone (_ask_start)."""
    rec = run["rec"]
    offline = bool(rec.get("offline"))
    return {"print": run["print"], "next": nxt, "specs_git": rec.get("specs_git"), "gate": rec.get("gate"),
            "default": rec.get("default"), "default_ref": rec.get("default_ref"), "remote": rec.get("remote"),
            "offline": offline, "offline_clause": run["lines"].T["text.offline"] if offline else None,
            "session_branch": rec.get("session_branch"), "mode": rec.get("mode"), "guard": rec.get("guard"),
            "branch": rec.get("branch"), "b2_left": rec.get("b2_left"), "b4_left": rec.get("b4_left"),
            "stay": rec.get("stay"), "start_dirty": rec.get("start_dirty"), "midrun": rec.get("midrun"),
            "started": rec.get("started"), "replaced": replaced, "error": error, "ask": ask}


def _start_error(e):
    """start's error for the exception <e>, on one line: a NotRun's reason, any other's type and text."""
    said = " ".join(str(e).split())
    return said if isinstance(e, NotRun) else type(e).__name__ + (": " + said if said else "")


def _partial_result(run, e, replaced):
    """start's JSON where the exception <e> -- a write the disk refused, say -- stopped it once it had made one of the
    writes just before its first save, at one of them or at that save: error set and the pre.stopped line, as after
    that save (specs-repo-git §1 rule 5), no next, and the writes made standing, each a write the by-hand start takes
    as made (§3.5's *By hand*). The record is then saved as _close saves one -- branch where HEAD stands,
    call_returned true -- at its stage, fetch, but in a file of the run's own, <name>.<stamp>.json (state.stamped),
    never at <command>.json, which, where the park was refused, still holds the record the park was to move aside: the
    started it returns names that record (state.find), so the run's end meets a start that never finished its
    preflight (§4 step 1) and its gates read its flags. Where the disk refuses that save too, started is null: no
    record of the run stands, so its end and its gates run by hand (the specs-git skill's *Where the script cannot
    start*). replaced is <replaced> where it says parked and <command>.json no longer holds the record it names --
    that park made, by the question's answer (end_protection) or by the park -- and null otherwise, since a record is
    set aside only by the first save, and one whose park was not made stands where it stood."""
    state, lines, rec = run["state"], run["lines"], run["rec"]
    error = _start_error(e)
    _emit(run, lines.fill("pre.stopped", {"<the error>": error}))
    there = state.load(run["session"], run["command"]) if (replaced or {}).get("parked") else None
    if not (replaced or {}).get("parked") or (there is not None and there.get("started") == replaced.get("started")):
        replaced = None
    try:
        rec["branch"] = _head_branch(run["specs"]) if rec.get("gate") == "pass" else None
        rec["call_returned"] = True
        run["record_path"] = run["record_path"] or state.stamped(run["session"], run["command"], rec["started"])
        state.save(run["session"], run["command"], rec, at=run["record_path"])
        saved = True
    except Exception:  # no record of the run stands: started null, its end and gates by hand
        saved = False
    out = _start_result(run, None, replaced, error)
    if not saved:
        out["started"] = None
    return out


def _ask_start(lines, command, head, found, args, budget, started, rerun, resume, ended):
    """§3.5's *A pipeline command asks first*: start's JSON where a first start of <command> found the runs <found>
    ((path, record), oldest first) open on HEAD's branch <head> and named by none of the stamps <ended> -- nothing done,
    nothing printed, every field null save print, [], and ask: kind open-run; runs, each found run's command, started,
    key set and HEAD's branch; print, ask.open-run, the line above the array; choices, the start's array; and on, what
    each option leads to -- "1" the same start call (_start_call: <args>, <budget>, <started>, <rerun>, <resume> as this
    call was given them) with --ended for every stamp of <ended> and for each run of this ask, in start's 600 s, and "2"
    the stop, ask.stopped and stop: true."""
    runs, shown = ask_runs(lines, head, found)
    pins = {"<branch>": head, "<runs>": shown, "<this command>": command}
    stamps = []
    for stamp in list(ended) + [r["started"] for r in runs]:
        if stamp not in stamps:
            stamps.append(stamp)
    ask = {"kind": "open-run", "runs": runs, "print": [lines.fill("ask.open-run", pins)],
           "choices": [lines.T["ask.choice.finished"], lines.fill("ask.choice.stop", {"<this command>": command})],
           "on": {"1": {"run": _start_call(command, args, budget, started, rerun, resume, stamps),
                        "timeout_ms": START_TIMEOUT_MS},
                  "2": {"print": [lines.fill("ask.stopped", pins)], "stop": True}}}
    out = dict.fromkeys(_start_result({"print": [], "rec": {}, "lines": lines}, None, None, None))
    out.update(print=[], ask=ask)
    return out


def _stop_stay(run):
    """specs-repo-git §1 rule 5's early stop, before the switch §3.4's leave or §3.5's B2 or B4 would make: where
    the gate passed, the default ref is known and HEAD stands on a plugin branch no stay names yet, ask branch-merged
    HEAD (_ask_stay), so a branch the preflight would have left -- merged, or one no key names -- is kept as the run's
    stay (§4 step 1), reason stopped. A stay this preflight already kept for HEAD -- B2's or B4's refused switch,
    which stops the call -- stands as it is; a re-run's preflight starts with none (_carry), so its own stop asks
    afresh."""
    rec = run["rec"]
    head = _head_branch(run["specs"]) if rec.get("gate") == "pass" and rec.get("default_ref") else None
    if head is not None and not _stayed_on(rec, head):
        _ask_stay(run, head, "stopped")


def _close(run, asked=False):
    """The record saved as the call returns, branch naming where HEAD then stands, and, where the gate passed, the
    run's snapshot narrowed to the paths status() still lists, each keeping its blob (§7) -- left as it stands where
    status cannot run, and where the gate did not pass, since a status there would read another directory. <asked>, a
    continuation given no --started that returned a question, leaves call_returned false: the call made again on *Still
    in progress* may carry no --started either, and takes only a record so marked for its own."""
    rec = run["rec"]
    passed = rec.get("gate") == "pass"
    rec["branch"] = _head_branch(run["specs"]) if passed else None
    snap = rec.get("start_dirty")
    if snap and passed:
        try:
            dirty = set(status(run["specs"])["artifact"])
        except NotRun:
            dirty = None
        if dirty is not None:
            rec["start_dirty"] = {p: b for p, b in snap.items() if p in dirty}
    rec["call_returned"] = not asked
    _save(run)


def _take_snapshot(run):
    """The run's snapshot (P11; specs-repo-git §7, §4 step 1), taken by a fresh start that is not a --rerun right
    after its first save: where the gate passed and no misrooted flag stands, <default> resolved without a fetch and
    the mode read; outside session-branch mode -- whose commit takes every session file the overlay holds, keeping no
    snapshot apart (§3.5) -- snapshot() of the session files dirty now, each path's blob written, saved at once so a
    kill in the fetch that follows keeps it. Where status cannot run, _status reports it, once in the run (§2.1), and
    no snapshot is taken; where git cannot read the default branch, the mode or a blob, none either: start_dirty stays
    null. Where the clone names no default branch, the mode is not known yet: one is taken, which the mode leaves unread. Any other exception is a fault, and reaches start's error, as one in a stage does."""
    rec, specs = run["rec"], run["specs"]
    if rec.get("gate") != "pass" or rec.get("specs_git") == "misrooted":
        return
    try:
        default = resolve_default(specs, False)["default"]
        if default and sb.mode(specs, default)["mode"] == "on":
            return
    except (NotRun, OSError):
        return
    if _status(run) is not None:
        try:
            rec["start_dirty"] = snapshot(specs)
        except (NotRun, OSError):
            rec["start_dirty"] = None
    _save(run)


def start(specs, command, keys=(), commit_key=None, register_rebuild=None, rerun=False, resume=False,
          budget=DEFAULT_BUDGET, started=None, ended=()):
    """specs-repo-git §3's specs-preflight for the run of this session and <command>, on <specs> (SPECS_PATH as set,
    "" meaning unset), with the run key set <keys>. A call that is not a resume prints the Environment: line and §3.1's
    notices (reads only), then saves a fresh record at stage fetch -- its first save -- takes the run's snapshot
    (_take_snapshot), save on a --rerun, and prunes -- having read, before that save, the open run this one is typed
    under, if any (rec["midrun"]), and parked this command's own record where it is an open run (replaced's parked:
    true), save on a --rerun or on a resume that does not meet the record as a plain start does (below). Every read
    that decides what it writes is made before its first write, and the writes it makes before that save -- the
    protection a question's answer ends (end_protection), the park, a restart's stop_protecting -- come immediately
    before it, one after another: a failure before the first write is made -- the first of them, or that save where
    none comes before it, refused among them -- raises, so the caller exits 2 with nothing done; after it every
    outcome is returned, an exception as error and the pre.stopped line: one at a later write among them, or at that
    save, with the writes made before it standing, each a write the by-hand start takes as made (specs-repo-git §3.5's
    *By hand*), and the record saved at its stage in a file of the run's own, or, where the disk refuses that too,
    started null (_partial_result); one after that save with the record saved at the stage it reached, after
    _stop_stay's ask on a plugin branch (§4 step 1's stay). On a
    first start -- a plain start, or a --rerun or --resume that finds no record of its own, the skill's remake of a
    first start the harness stopped among them (L8) -- of a command outside ASK_EXEMPT, the open-run test runs over
    every record of the session but the run's own (open_runs_of) before anything is saved; where a run it finds is
    named by none of the stamps <ended> (--ended), the call does nothing, saves nothing and prints nothing, and returns
    the question (_ask_start); where every one is named, it ends their protection (end_protection), after every read and
    immediately before its first save, and starts as a plain start, typed mid-run under none of them, its replaced
    naming a record of this command it parked so (§3.5's *A pipeline command asks first*). A --rerun or a
    --resume that finds its run's record is never asked at its start; it asks before each move of the checkout its
    stages make instead, after its first save (_before_move, §3.5's *A re-run asks before it moves*), and its <ended>
    answer that question: at each move, where every run the test finds is named, their protection is ended there and
    the move made; where one is not, the call ends with nothing moved, its record saved, the question in its JSON's ask
    (_start_result). The stages (START_STAGES) then run from the record's own, each saved on entering it and resumable from
    its start. <resume> goes on with the saved stage only where state.resumable holds for this call's arguments;
    otherwise the call runs fresh. A resume with no <started> or <rerun> uses <command>.json only where that record is
    marked call_returned false with this call's arguments; any other, marked true or lacking the mark, it meets as a
    plain start does. <rerun> opens on this command's record, keeping what _carry
    keeps -- the open run its first start was typed under among them, tested again as end tests it (_midrun_stands),
    and dropped where it no longer stands; a re-run reads no other record for one, save where it finds no record of its
    own (dropped, or a session id changed since), when it reads them as a first start does, taking no snapshot as no
    re-run does: its first start's reading is lost, and the reading now only protects more -- and saves this call's
    arguments,
    its key set among them. <started>, with <rerun> or <resume> alone (--started, any stamp the run's starts
    returned): the record is the one state.find names, by its started or its started_before; where that is not
    <command>.json -- a parked run's -- a fresh call saves its record under a stamp of its own (state.stamped), parked
    and protects as that record was, and removes the file it replaced, <command>.json untouched; a fresh call keeps the
    record's stamps in started_before (_carry on a re-run; a resume started afresh on its own record likewise), so the
    run's earlier stamps still name the new record, as a re-run the harness stopped before its JSON needs; a resume
    goes on with it in place. A resume with no <started> that starts afresh takes <command>.json as its own record,
    marked call_returned false with this call's arguments -- the harness's stop of this run's own start, which
    returned no next. A plain start or a resume with no <started> writes the
    mark false at its first write, and its JSON, through _close or, on an error, apart from it, writes it true; a named
    call or a re-run, whose run holds a stamp already, never writes it false. A plain
    start parks this command's own open record, and so does a resume with no <started> that meets it as a plain start
    does; any other resume never does, even one that runs fresh, the record being its own run's. A stage that hands a replay over, and a unit of
    capped calls <budget> would not hold, return next: the replay, or start --resume with the record's args. Every
    next names the record by --started, its own started, whether or not this call was given one, so the call it leads
    to reaches that record however long after it is made, and a resume past resumable's 15 minutes takes it over
    rather than setting it aside. In
    session-branch mode the budget is checked before a wrapped move's lift, never between it and its put-back, so every
    call returns with the overlay in place; the closing put-back runs where the stages reach done or the call stops on
    an error (_closing_put_back), never at a budget stop."""
    state, lines = _flow()
    if not state.COMMAND_RE.fullmatch(command):
        raise NotRun("usage: --command is /<name>, got %s" % command)
    for key in list(keys) + ([] if commit_key is None else [commit_key]):
        if not KEY_RE.fullmatch(key):
            raise NotRun("usage: the key %s does not match addressing §1's key grammar" % key)
    if isinstance(budget, bool) or not isinstance(budget, (int, float)) or not math.isfinite(budget) or budget < 0:
        raise NotRun("usage: --budget takes seconds, 0 or more, got %s" % budget)
    if started is not None and not (rerun or resume):
        raise NotRun("usage: --started goes with --rerun or --resume, naming the run whose preflight runs again")
    for stamp in ended:
        if not state.STARTED_RE.fullmatch(stamp):
            raise NotRun("usage: --ended takes the started stamp of a run a start's question named, got %s" % stamp)
    session = state.session_id()
    args = {"specs": specs, "keys": list(keys), "commit_key": commit_key, "register_rebuild": register_rebuild}
    main = state.path(session, command)
    at = _record_at(state, session, command, started) or main
    old = state.load(session, command, at=at)
    run = {"state": state, "lines": lines, "specs": specs, "session": session, "command": command, "print": [],
           "budget": _Budget(budget), "rec": old, "record_path": None if at == main else at, "started": started,
           # the moves of a call that is no first start ask first (_before_move): its --ended, and the call as given,
           # which the answer repeats; goes_on, whether this is such a call, is set below
           "ended": list(ended),
           "call": {"args": args, "budget": None if budget == DEFAULT_BUDGET else budget, "started": started,
                    "rerun": rerun, "resume": resume}}
    replaced, park, apart, restarts = None, False, None, []
    asked_rerun, asked_resume = rerun, resume  # the call as given, which the question's answer call repeats
    # A continuation given no --started is only ever the skill's remake of a first start the harness stopped before
    # it returned its JSON -- every next names the record (_resume_next) -- and that first start, a plain one, marked
    # its record call_returned false at its first write. So it uses <command>.json only where the record is marked so,
    # with this call's arguments; any other record, marked true or lacking the mark, it meets as a plain start does --
    # parked where it is an open run, else set aside (specs-repo-git §3.5). A record an end restored from parked is
    # marked true (state.unpark): the start that left it false was overtaken by the later one that parked it
    if resume and started is None and not rerun:
        resume = old is not None and old.get("call_returned") is False and old.get("args") == args
    # §3.5's *A re-run asks before it moves*: a --rerun, or a --resume that finds its run's record. A first start asked
    # before it began, or, for one of the five logging commands, stays under the run it found
    run["goes_on"] = rerun or (resume and old is not None)
    fresh = not (resume and old is not None and old.get("stage") in START_STAGES and state.resumable(old, args))
    if fresh:
        env = env_line(specs)
        g = gate(specs)
        head = _head_branch(specs) if g["state"] == "pass" else None
        plain = not rerun and not resume
        now = time.time()
        # §3.5's *A pipeline command asks first*, before anything is saved: on a run's first start -- every call but a
        # --rerun or a --resume that finds its run's record (L8) -- of a command outside ASK_EXEMPT, every record of
        # the session but the run's own that the open-run test passes on HEAD's branch, any command's, this one's
        # whatever its key set. One named by no --ended: nothing done, the question returned. All named: each one's
        # protection is to end (end_protection, <ending>) -- this command's <command>.json parked, so <old> is gone
        # from there -- and the start goes on as a plain start, the midrun search and _restarts below passing over
        # each of them; end_protection runs after every read, beside the park, immediately before the first save
        ended_main, ending = None, []
        if head is not None and not ((rerun or resume) and old is not None) and command not in ASK_EXEMPT:
            found = open_runs_of(state, session, head, g["top"], now, own=None if plain else at)
            unnamed = [(full, o) for full, o in found if o.get("started") not in ended]
            if unnamed:
                return _ask_start(lines, command, head, unnamed, args, None if budget == DEFAULT_BUDGET else budget,
                                  started, asked_rerun, asked_resume, ended)
            ending = found
            ended_main = next((o for full, o in found if full == main), None)
            if ended_main is not None and at == main:
                old = None
        elif head is not None and run["goes_on"] and ended:
            ending = _answered(run, head, g["top"], now)
        ending_at = {full for full, _ in ending}
        rec = state.new(command, session=session, specs=specs, env_line=env, gate=g["state"], top=g["top"],
                        keys=list(keys), commit_key=commit_key, register_rebuild=register_rebuild, args=args,
                        stage="fetch")
        if g["misrooted"]:
            rec.update(specs_git="misrooted", misrooted_notice=list(g["lines"]))
        # A continuation's own record, started afresh: the one --started names, or, named by none, the only record a
        # continuation given no --started uses, marked call_returned false with this call's arguments (above) -- left
        # by a plain start or a continuation given no --started, whose run learns the stamp only from the JSON that
        # call never returned, as the harness's stop of this run's own start leaves it. Taken over, never set aside
        # (replaced)
        own = resume and not rerun and old is not None
        if rerun and old is not None:
            _carry(rec, old)
        elif old is not None and at == main and not own:
            replaced = {"command": command, "started": old.get("started"), "parked": False}
        if ended_main is not None:  # parked by the question's answer (end_protection)
            replaced = {"command": command, "started": ended_main.get("started"), "parked": True}
        if own:  # taken over, never set aside (replaced)
            rec["started_before"] = _earlier_stamps(old)
        # §3.5, read before the first save: on the first start of one of the five logging commands, or a continuation of
        # it that starts afresh -- every other command asks at its first start, and before a later call's moves, so it
        # is typed under no run -- the open run this one is typed under: the oldest record the open-run test passes on
        # HEAD's branch, of another command, or of this one where the two starts' run key sets differ (_keys_differ),
        # but never the run's own; one marked protects: false never passes; and none is read on an answer call, whose
        # moves ask about any run its stamps do not name -- on a re-run, the one its first start found (_carry), tested again as end tests it, never one that started since --
        # save a re-run that finds no record of its own, which reads them as a first start does -- and, on a plain
        # start, this command's own record where it is an open run, parked rather than replaced (the same command typed
        # twice, P4): still protecting where the key sets differ, and marked protects: false where they do not -- the
        # same set, or either empty, a restart -- as is each parked record of this command that is open and holds the
        # same set (_restarts)
        if head is not None:
            if rerun and old is not None:
                if rec["midrun"] and not _midrun_stands(run, rec["midrun"], head, g["top"]):
                    rec["midrun"] = None
            elif command in ASK_EXEMPT and not ended:
                own_path = None if plain else at  # a plain start's run has no record yet: every one is another run's
                mine = {full for full, _ in state.mine(session, command)}
                found = [(full, o) for full, o in open_runs_of(state, session, head, g["top"], now, own=own_path)
                         if full not in mine or _keys_differ(o, keys)]
                # every other command's before this one's where two started together, as 1.84.0 read them
                found.sort(key=lambda pair: (str(pair[1].get("started") or ""), pair[0] in mine))
                opened = found[0][1] if found else None
                if opened is not None:
                    rec["midrun"] = {"command": opened.get("command"), "started": opened.get("started"),
                                     "branch": head, "keys": list(opened.get("keys") or [])}
            park = plain and old is not None and at == main and _open_run(old, head, g["top"], now)
            if plain:
                restarts = [full for full in _restarts(state, session, command, keys, head, g["top"], now)
                            if full not in ending_at]
        if at != main:  # the run --started names keeps its record apart from <command>.json, under a stamp of its own
            rec.update(parked=(old or {}).get("parked") is True, protects=(old or {}).get("protects") is not False)
            apart = at  # its stamp of its own is taken beside the writes below, once end_protection has parked
        run["rec"], run["print"] = rec, [env] + list(g["lines"])
    # Every next this call returns names the record by its own started, named by this call or not (_resume_next)
    run["started"] = run["rec"]["started"]
    # This call's budget where it is not the default, outside args: how the preflight is split across calls, which the
    # start --resume a budget stop or a replay names repeats, and resumable's argument test never reads.
    run["rec"]["budget"] = None if budget == DEFAULT_BUDGET else budget
    # False from the first write of a plain start or a continuation given no --started -- calls whose run learns the
    # stamp only from their JSON -- until that JSON returns (_close, or the error path apart from it): a call the
    # harness stops leaves it so (own, above). Such a continuation goes on only with a record marked so already
    # (above), so only a fresh one writes it here, in its first save. A named call or a re-run, whose run holds a stamp
    # already, never writes it false: it leaves it as the record holds it, a fresh one's new record true
    if started is None and not rerun:
        run["rec"]["call_returned"] = False
    if fresh:
        # the writes, each read that decides them made above: the question's answer, then the park, then a restart's,
        # then the first save. The first of them refused raises, so the caller exits 2 with nothing done; one refused
        # once an earlier one is made -- state.WRITES counts them -- is returned, as every failure after the first
        # write is, the writes made standing and the record saved in a file of the run's own (_partial_result)
        written = state.WRITES[0]
        try:
            end_protection(state, session, command, ending, ended)
            if apart is not None:
                run["record_path"] = state.stamped(session, command, run["rec"]["started"])
            if park and state.park(session, command, protects=_keys_differ(old, keys)):  # just before the first save
                replaced["parked"] = True
            for full in restarts:  # each parked open run of this command with the same key set: a restart (§3.5)
                state.stop_protecting(full)
            state.save(session, command, run["rec"], at=run["record_path"])  # the first save, the writes just before it
        except Exception as e:
            if state.WRITES[0] == written:
                raise
            return _partial_result(run, e, replaced)
    nxt = error = asked = None
    try:
        try:
            if not fresh and run["goes_on"] and ended:
                head = _head_branch(specs) if run["rec"].get("gate") == "pass" else None
                end_protection(state, session, command, _answered(run, head, run["rec"]["top"], time.time()), ended)
            if fresh:
                # the parked file a re-run re-ran from, removed after the first save: a refusal is returned as error,
                # as every later failure is, the file left behind as a re-run cut off there leaves it (§3.5)
                if apart and old is not None and apart != run["record_path"]:
                    state.remove(session, command, at=apart)
                if not rerun:
                    _take_snapshot(run)
                state.prune(keep_session=session)
            nxt = _start_stages(run)
            if nxt is None:
                _closing_put_back(run)
        except _Stop:
            nxt = _resume_next(command, run["rec"]["args"], run["rec"]["budget"], run["started"])
        except _Asked as e:  # a move asked first: nothing moved, the record saved below; as at a budget stop,
            asked = e.ask    # no closing put-back, the test coming before its move's lift
            if run["rec"]["stage"] == "disposition":  # the flush may have left files to a run the answer now ends
                run["rec"]["stage"] = "flush"
        _close(run, asked is not None and started is None and not rerun)
    except Exception as e:
        error = _start_error(e)
        nxt = asked = None
        try:
            _closing_put_back(run)
        except Exception:
            pass
        try:
            _stop_stay(run)
        except Exception:
            pass
        _emit(run, lines.fill("pre.stopped", {"<the error>": error}))
        try:
            _close(run)
        except Exception:  # the JSON still returns, the record's stamp in it: the mark is saved true apart from _close
            run["rec"]["call_returned"] = True
            try:
                _save(run)
            except Exception:
                pass
    return _start_result(run, nxt, replaced, error, asked)


# ---- the landing (specs-repo-git §4 step 1): a run's own session-file change on <default>, the checkout unmoved ------

HELD_REF = "refs/workflows/held/"
# A held entry's fields. One whose refused is None is a journal entry (P6): a landing written before its move.
HELD_FIELDS = ("c1", "c2", "old", "tip", "onto", "branch", "remote_only", "kind", "merged", "command", "refused", "date",
               "paths", "here", "index_before")
PENDING_FIELDS = ("c1", "c2", "old", "tip", "onto", "paths", "remote_only", "here", "index_before")
# A landing journal's own extra field: moves, the renumbering its rebuild of a security register made (sb._moves), so
# a resumed landing prints the register clause the end would have (specs-repo-git §6). An entry with none -- a held
# entry, a here journal, or one an earlier version wrote -- reads as no move.
JOURNAL_MOVES = "moves"
# A change's own extra field (specs-repo-git §4 step 1 (1)'s guard): kept, the snapshot paths _own_commits left out of
# the change -- those of a class that is not appended, each changed since the snapshot, and those the snapshot holds at
# False that status still lists. Already uncommitted when the run started, they stay in the working tree for a later
# commit on the branch -- carried with the entry into its
# journal (_pending), so the run's row, a resumed one's included, names them (app.start-dirty-kept). Absent: none.
KEPT = "kept"
# end_commit's field for §4 step 2's held files changed since they were held, which its commit takes as they stand:
# saved before the commit is made (about_to_commit) and kept with it for as long as the record holds that commit, as a
# landing's moves are, so every end --resume that finds the commit made rebuilds their entries (_held_committed,
# idempotent) and prints pre.held.changed for them -- save where HELD_SHOWN is set: a call that printed the line
# returned its output and the record stayed (a replay's next, an error no signal caused), so a later resume does not
# print it again. An end that runs from step 1 on the record (a plain end, or --resume past 15 minutes) replaces that
# commit with end_commit None and prints no such line; its own commit, or the next held stage, settles the entry. A
# record without either field reads as none and not shown.
HELD_CHANGED = "held_changed"
HELD_SHOWN = "held_changed_shown"
SNAPSHOT_MESSAGE = "specs-git: the session files as the run found them\n"
# push_check's rows that leave the refspec push nowhere to go for good (P22); its refused-before, and a refspec push
# that failed, was rejected or was refused, are transient.
PERMANENT_ROWS = ("no-remote", "elsewhere", "remote-deleted")
_OBJECT_ID = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
_WRITES = [0]  # the ref writes the landing has made: land and retry_held exit 2 only before their first
_PENDING = [None]  # the journal's pending of the move under way, which LandStopped carries


class LandStopped(Exception):
    """land or retry_held stopped by an exception after its first ref write -- the move or push of <default>, the
    update-ref of HEAD's branch, or a held ref's write or removal: the CLI prints its JSON, exit 0, error set. <pending>
    is the run's own change's journal, where its move was under way, and never a held entry's, whose journal stays in
    its record; the held record keeps that journal entry for land's resume (end --resume) or the next preflight's held
    stage (retry_held), which finish it only where the move is verified. <partial> is retry_held's report of what it
    landed, finished, failed and found stuck before the error, where retry_held raised it."""

    def __init__(self, message, pending=None, partial=None):
        Exception.__init__(self, message)
        self.pending, self.partial = pending, partial


def _wrote():
    _WRITES[0] += 1


def _write_bounded(fn, *args):
    """<fn>(*args) inside the landing's exit-2 boundary: an exception after its first ref write is LandStopped,
    carrying the journal's pending; _Stop, a LandStopped, and an exception before that write go on as they are."""
    before = _WRITES[0]
    _PENDING[0] = None
    try:
        return fn(*args)
    except (_Stop, LandStopped):
        raise
    except Exception as e:
        if _WRITES[0] == before:
            raise
        raise LandStopped(str(e) if isinstance(e, NotRun) else "%s: %s" % (type(e).__name__, e), _PENDING[0],
                          getattr(e, "partial", None)) from e


def held_path(root):
    """This worktree's held record, `rev-parse --git-path workflows/held.json`: per worktree, as session-branch.py's
    placed record is, since the working copies a held entry was taken from are this worktree's alone."""
    path = sb.text(sb.git(root, "rev-parse", "--git-path", "workflows/held.json"))
    return path if os.path.isabs(path) else os.path.join(root, path)


def _entry_ok(e):
    return (isinstance(e, dict) and all(k in e for k in HELD_FIELDS)
            and all(isinstance(e[k], str) and _OBJECT_ID.fullmatch(e[k]) for k in ("c1", "c2"))
            and isinstance(e["paths"], dict) and (e["refused"] is None or isinstance(e["refused"], dict))
            and isinstance(e.get("lift", {}), dict) and isinstance(e.get(JOURNAL_MOVES) or [], list))


def _read_held(path):
    """The entries of the held record at <path>, oldest first: [] where none stands, None where one stands that cannot
    be read. An entry missing a field is left out."""
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except FileNotFoundError:
        return []
    except (OSError, ValueError):
        return None
    entries = data.get("entries") if isinstance(data, dict) else None
    return [e for e in entries if _entry_ok(e)] if isinstance(entries, list) else None


def held_entries(root):
    """This worktree's held entries, oldest first; [] where its record is absent or unreadable."""
    return _read_held(held_path(root)) or []


def _held_write(root, entries):
    path = held_path(root)
    if not entries:
        if os.path.lexists(path):
            os.remove(path)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as fh:
        json.dump({"entries": entries}, fh, indent=1, sort_keys=True)
    os.replace(path + ".tmp", path)


def _held_put(root, entry, replace=None):
    """<entry> into the held record, in the place of the entry whose c2 is <replace> (else of its own c2), else last.
    Its ref, refs/workflows/held/<c2>, is written first, so no entry names a commit no ref keeps; a replaced entry's
    ref is removed after. A held entry -- refused set -- keeps no journal moves (JOURNAL_MOVES): it is no journal."""
    if entry.get("refused") is not None and JOURNAL_MOVES in entry:
        entry = {k: v for k, v in entry.items() if k != JOURNAL_MOVES}
    _wrote()
    sb.git(root, "update-ref", HELD_REF + entry["c2"], entry["c2"])
    entries = held_entries(root)
    key = replace or entry["c2"]
    at = next((i for i, e in enumerate(entries) if e["c2"] == key), None)
    if at is None:
        entries.append(entry)
    else:
        entries[at] = entry
    _held_write(root, entries)
    if replace and replace != entry["c2"]:
        sb.git(root, "update-ref", "-d", HELD_REF + replace, check=False)


def _held_remove(root, c2s):
    """Each entry whose c2 is in <c2s> out of the held record, then its ref."""
    c2s = set(c2s)
    if not c2s:
        return
    _wrote()
    _held_write(root, [e for e in held_entries(root) if e["c2"] not in c2s])
    for c in sorted(c2s):
        sb.git(root, "update-ref", "-d", HELD_REF + c, check=False)


def held_drop(root, sha7):
    """`land --drop-held <sha7>` (P22): the held entry whose c2 begins <sha7>, and its ref, removed; its files are left
    as they stand, ordinary uncommitted files from then on. False where no entry matches; NotRun where several do."""
    found = [e for e in held_entries(root) if e["c2"].startswith(sha7)]
    if len(found) > 1:
        raise NotRun("%s names more than one held entry" % sha7)
    if not found:
        return False
    _held_remove(root, [found[0]["c2"]])
    return True


def _tree(root, commit):
    return sb.text(sb.git(root, "rev-parse", commit + "^{tree}"))


def _at(root, commit, paths):
    """An index-info line for each of <paths> as <commit> holds it, mode 0 (removed) where it lacks it."""
    held = sb._tree_entries(root, commit, paths)
    return ["%s %s\t%s" % (held[p][0], held[p][1], p) if p in held else "0 %s\t%s" % (sb.ZERO, p) for p in paths]


def _message(root, commit):
    """<commit>'s message, byte for byte."""
    return sb._commit_parts(root, commit)[1]


def held_rebuild(root, entry, drop):
    """P8: <entry> rebuilt without the paths of <drop> -- its held commit made again on its c1 with those paths at c1's
    versions, the record and the ref following -- or, where no path is left, removed with its ref: None."""
    drop = set(drop) & set(entry["paths"])
    if not drop:
        return entry
    keep = {p: b for p, b in entry["paths"].items() if p not in drop}
    if not keep:
        _held_remove(root, [entry["c2"]])
        return None
    tree = sb.tree_with(root, _tree(root, entry["c2"]), _at(root, entry["c1"], sorted(drop)))
    new = _with_lift(dict(entry, c2=sb.commit_tree(root, tree, [entry["c1"]], _message(root, entry["c2"])), paths=keep))
    _held_put(root, new, replace=entry["c2"])
    return new


def _with_lift(entry):
    """<entry> with its lift overrides (P7 across calls) narrowed to the paths it holds, the field gone where none is
    left."""
    lift = {p: b for p, b in (entry.get("lift") or {}).items() if p in entry["paths"]}
    out = {k: v for k, v in entry.items() if k != "lift"}
    if lift:
        out["lift"] = lift
    return out


ORPHAN_AGE = 3600  # seconds: a held ref whose commit is younger may be one another worktree has not yet listed


def _held_orphans(root):
    """P31: each refs/workflows/held/ ref that no live worktree's held record lists (sb.worktree_fields, each
    worktree's rev-parse --git-path workflows/held.json). The refs are listed first and the records read after, so a
    ref another worktree writes meanwhile is not among those judged; and a ref is taken only where its commit's
    committer date is over ORPHAN_AGE old, since a worktree writes an entry's ref before its record, and a held commit
    is made just before its ref. None where a worktree's record cannot be read, so no ref is ever taken for an orphan
    on a guess."""
    refs = []
    for line in sb.text(sb.git(root, "for-each-ref", "--format=%(refname) %(committerdate:raw)", HELD_REF)).split("\n"):
        fields = line.split()
        if len(fields) >= 2 and fields[1].isdigit():  # a ref naming no commit has no date, and is never taken
            refs.append((fields[0], int(fields[1])))
    if not refs:
        return []
    listed = set()
    for field in sb.worktree_fields(root):
        if not field.startswith("worktree "):
            continue
        where = field[len("worktree "):]
        r = sb.git(where, "rev-parse", "--git-path", "workflows/held.json", check=False)
        path = sb.text(r)
        got = _read_held(path if os.path.isabs(path) else os.path.join(where, path)) if r.returncode == 0 else None
        if got is None:
            return []
        listed.update(e["c2"] for e in got)
    now = time.time()
    return [ref for ref, when in refs if ref[len(HELD_REF):] not in listed and now - when > ORPHAN_AGE]


def _held_info(e):
    return {"refused": e["refused"], "branch": e["branch"], "kind": e["kind"], "command": e["command"], "sha": e["c2"]}


def snapshot(root):
    """P11, P24: the snapshot a run's start takes -- every ARTIFACT path status() lists, mapped to its working copy's
    blob (written, so a later land reads it), None for a path absent from the working tree, False for one a filter
    driver applies to whose blob cannot be told (no filter is run). NotRun where status cannot run, or where a folder
    on an artifact path is a symbolic link (session-branch.py's worktree_blob reads nothing through one)."""
    out = {}
    for p in status(root)["artifact"]:
        try:
            out[p] = sb.worktree_blob(root, p, write=True)
        except sb.Filtered:
            out[p] = False
    return out


def _copy_is(root, path, blob):
    """Whether the working copy of <path> is <blob> (None: absent). One a filter driver applies to that no read can tell
    is not: it was written since anything stored it."""
    try:
        return sb.worktree_blob(root, path) == blob
    except sb.Filtered:
        return False


def _changed(root, a, b):
    return sorted(sb.nul_list(sb.git(root, "diff-tree", "-r", "-z", "--no-renames", "--name-only", a, b)))


def _own_commits(root, snap, message):
    """The run's own change, as the landing and the here form (specs-repo-git §4 step 1) take it: c1, HEAD's tree with
    each <snap> path at its blob (None: removed), committed on HEAD; c2, c1's tree with each ARTIFACT path status() lists
    now at its working copy (written; its mode from the file; removed where no file stands), committed on c1 with
    <message>. §4 step 1 (1)'s guard (P1): a <snap> path whose class is not appended (sb.merge_class outside
    sb.SETTLED: a whole file, a record or a register) keeps c1's version in c2: already uncommitted when the run
    started, it is the branch's (S1), left out of the change -- neither landed, lifted nor committed here -- and stays
    in the working tree for a later commit on the branch; an appended file's entries added since the start go with the
    change. Each path of the change has what looks like a password taken out of the lines it adds to HEAD's version and to
    <snap>'s, just before, and what is stored of it is what a look has passed (sb.Look); one it could not be taken out of is
    left out, and looked_lines names it. A <snap> path at False, of any class, whose version at the start no read could tell, is in neither c1 nor
    c2 and is kept while status lists it. A file that is not there, or changes as it is stored, is looked for again once all
    others are taken, AWAY seconds in all, since an editor's own save can have it gone for a moment, and landed as removed it
    would stay so: at the next run's start it counts as the branch's. Not so one that was gone at the start. NotRun where one
    still changes after that. Returns (c1, c2, kept): c2 None where the two trees are
    one, nothing of the run's; kept the paths the guard left out whose working copy differs from the snapshot's version,
    and each path at False that status lists, sorted."""
    head = _commit(root, "HEAD")
    base = _tree(root, head)
    snap = snap or {}
    modes = {p: m for p, (m, _sha) in sb._tree_entries(root, head, sorted(snap)).items()} if snap else {}
    taken = ["%s %s\t%s" % (modes.get(p, "100644"), b, p) if b else "0 %s\t%s" % (sb.ZERO, p)
             for p, b in sorted(snap.items()) if b is not False]
    t1 = sb.tree_with(root, base, taken) if taken else base
    c1 = sb.commit_tree(root, t1, [head], SNAPSHOT_MESSAGE)
    own, kept = [], []

    def now(p):
        """<p>'s entry by its working copy, stored; None where the file is gone, or changed as it was stored; False where what was
        found in it could not be taken out."""
        full = os.path.join(root, p)
        if not os.path.isfile(full) or os.path.islink(full):
            return "0 %s\t%s" % (sb.ZERO, p) if os.path.lexists(full) or snap.get(p, "") is None else None
        try:
            mode, stored = "100755" if os.stat(full).st_mode & 0o100 else "100644", look.stored([p], lambda _: {p: sb.store_blob(root, p)})
        except (sb.KeptOn, FileNotFoundError):
            return None
        return p in stored and stored[p] and "%s %s\t%s" % (mode, stored[p], p)
    listed = status(root)["artifact"]
    sb.refuse_undefined(root, [p for p in listed if snap.get(p) is not False and os.path.isfile(os.path.join(root, p))])
    for p in listed:
        if snap.get(p) is False:
            kept.append(p)
            continue
        if p in snap and sb.merge_class(p) not in sb.SETTLED:
            if not _copy_is(root, p, snap[p]):
                kept.append(p)
            continue
        own.append(p)
    look = sb.Look(root, own, [head], snap)
    back = look.through()
    entries, until = {p: now(p) for p in own if p not in back}, None
    while None in entries.values():
        until = until or time.monotonic() + AWAY
        late = time.monotonic() >= until
        for p in [p for p in entries if entries[p] is None]:
            entries[p] = now(p)
            if late and entries[p] is None:
                if os.path.lexists(os.path.join(root, p)):
                    raise NotRun("%s: something else writes it each time it is stored" % p)
                entries[p] = "0 %s\t%s" % (sb.ZERO, p)
        time.sleep(.01)
    lines = [e for e in entries.values() if e]
    t2 = sb.tree_with(root, t1, lines) if lines else t1
    if t2 == t1:
        return c1, None, sorted(kept)
    return c1, sb.commit_tree(root, t2, [c1], message if message.endswith("\n") else message + "\n"), sorted(kept)


def _entry(root, c1, c2, default, branch, facts, here):
    """A held entry for the change <c1> to <c2>, not yet journalled: refused None, no tip. Its branch is the stayed
    branch (facts' stayed, else <branch>), or HEAD's for a here entry, whose onto is HEAD's branch too."""
    facts = facts or {}
    stayed = facts.get("stayed")
    return {"c1": c1, "c2": c2, "old": None, "tip": None, "onto": branch if here else default,
            "branch": branch if here or not isinstance(stayed, str) or not stayed else stayed, "remote_only": False,
            "kind": facts.get("kind"), "merged": facts.get("merged"), "command": facts.get("command"), "refused": None,
            "date": _today(), "paths": {p: sb.blob(root, c2, p) for p in _changed(root, c1, c2)}, "here": here,
            "index_before": None}


def _pending(entry):
    """The journal's pending of <entry>: its PENDING_FIELDS, the moves a landing journal carries ([] for none), and the
    paths the guard left out of the change (KEPT, [] for none)."""
    return dict({k: entry[k] for k in PENDING_FIELDS}, **{JOURNAL_MOVES: list(entry.get(JOURNAL_MOVES) or []),
                                                          KEPT: list(entry.get(KEPT) or [])})


def _split(root, entry, refused):
    """P29: <entry>'s change split at the paths own_change refused -- (the stuck entry, a commit on c1 holding only those
    paths at c2's versions, refused with the first refusal and permanent; <entry> narrowed to the rest, its c2 made
    again on c1 with the refused paths at c1's versions, or None where nothing is left)."""
    paths = sorted({x["path"] for x in refused})
    msg, first = _message(root, entry["c2"]), refused[0]
    tree = sb.tree_with(root, _tree(root, entry["c1"]), _at(root, entry["c2"], paths))
    stuck = _with_lift(dict(entry, c2=sb.commit_tree(root, tree, [entry["c1"]], msg), old=None, tip=None,
                            remote_only=False, paths={p: entry["paths"].get(p) for p in paths},
                            refused={"reason": first["reason"], "path": first["path"], "detail": first["detail"],
                                     "permanent": True}))
    rest = {p: b for p, b in entry["paths"].items() if p not in paths}
    if not rest:
        return stuck, None
    tree = sb.tree_with(root, _tree(root, entry["c2"]), _at(root, entry["c1"], paths))
    return stuck, _with_lift(dict(entry, c2=sb.commit_tree(root, tree, [entry["c1"]], msg), paths=rest))


def _verified(root, entry, default, check=None, fetch=True):
    """P6: a landing journal's move is verified where <default> holds its tip -- or, for a remote_only one,
    origin/<default>, fetched (capped; <check>(cost) first) where it does not already, unless <fetch> is false: the
    local refs alone, as the held stage reads them under an index.lock (specs-repo-git §3.2)."""
    tip = entry.get("tip")
    if not tip:
        return False
    ref = ("refs/remotes/origin/" if entry.get("remote_only") else "refs/heads/") + default

    def holds():
        at = sb.rev(root, ref)
        return at is not None and (at == tip or sb.is_ancestor(root, tip, at))
    if holds():
        return True
    if not (fetch and entry.get("remote_only")) \
            or sb.git(root, "remote", "get-url", "origin", check=False).returncode != 0:
        return False
    if check:
        check(FETCH_COST)
    sb.git_bounded(root, CAP, "fetch", "--no-tags", "origin", "+refs/heads/%s:%s" % (default, ref))
    return holds()


_NO_LINK = object()  # _still_held's "no later entry started from this one here"


def _from_snapshot(root, e, p):
    """Whether <e>'s c1 took <p> from its run's snapshot: c1's blob there differs from c1's parent's. That parent is
    HEAD as land read it when it made c1, at the landing -- not when the run started -- so a version the user commits on
    the stayed branch mid-run, after the run took its snapshot, reads as HEAD's too and makes no chain link. Only a path
    taken from the snapshot can have started from another landing's version (P7's chain, step 6's "snapshot blob"); one
    at HEAD's version is the stayed branch's own, committed there, whatever blob it shares with a held entry's c2."""
    return sb.blob(root, e["c1"] + "^", p) != sb.blob(root, e["c1"], p)


def _started_from(root, later, earlier):
    """Whether the change <later> started from <earlier>'s version on a path: one it changes, took from its snapshot,
    and holds in c1 at earlier's c2 blob."""
    return any(p in later["paths"] and _from_snapshot(root, later, p) and sb.blob(root, later["c1"], p) == b
               for p, b in earlier["paths"].items())


def _place(root, chain, landing):
    """<landing> placed in <chain>: before the first landing there that started from it, so a resumed change is the
    oldest of the chain it starts; else last."""
    k = next((k for k, c in enumerate(chain) if _started_from(root, c, landing)), len(chain))
    return chain[:k] + [landing] + chain[k:]


def _lift_source(root, e, p):
    """Where a lift of the landing <e> on <p> takes its version from: (None, its lift override) where it has one (P7
    across calls), else (its c1, c1's blob)."""
    lift = e.get("lift") or {}
    if p in lift:
        return None, lift[p]
    return e["c1"], sb.blob(root, e["c1"], p)


def _write_version(root, e, p, source, want, free=lambda _want: True):
    """<p> written back as <want>: from <source>, a commit, by sb.write_from; from <e>'s lift override (<source> None)
    through a tree holding <want> at <p>, or none (removed). An override whose blob git no longer holds -- an entry held
    past gc's pruning -- falls back to <e>'s c1. Returns (the blob written, None where the path was removed), or None where
    <free>(want), asked right before, says that the path is to be left. Where a
    filter driver applies to a file to write, which sb.write_from does not answer for, plain git writes it, by its own
    rules (sb.write_through), so a lift is left half done only where a filter marked required fails."""
    if source is None and want is not None and sb.git(root, "cat-file", "-e", want, check=False).returncode != 0:
        source, want = e["c1"], sb.blob(root, e["c1"], p)
    if source is None:
        line = "100644 %s\t%s" % (want, p) if want else "0 %s\t%s" % (sb.ZERO, p)
        source = sb.tree_with(root, _tree(root, e["c1"]), [line])
    if want is not None and sb.filtered_paths(root, [p]):
        wrote = sb.write_through(root, source, p, strict=False, free=lambda: free(want))
    else:
        wrote = sb.write_from(root, source, p, free=lambda: free(want))
    return (want,) if wrote else None


def _lift(root, chain):
    """The landing's lift (P7): for each path of the landed changes <chain> (oldest first, each {c1, paths: {path: c2's
    blob}, lift}) whose working copy is still the newest landing's c2 blob, write back the version where the chain
    began: that landing's lift override for the path -- where the chain began, which ends the walk -- else its c1's,
    walked back, only where that c1 took the path from its snapshot (_from_snapshot), through each earlier landing whose
    c2 blob is that version, each step taken the same way. So the stayed branch's checkout shows none of what landed,
    and never less than HEAD. A path whose working copy changed since is left as it stands, one saved after it was read
    here too (sb._Look). Returns [(the landing's
    index in <chain>, {path, blob})], blob the version written back, None where the path was removed."""
    out, seen, look = [], set(), sb._Look(root)
    for i in range(len(chain) - 1, -1, -1):
        for p in sorted(chain[i]["paths"]):
            if p in seen:
                continue
            seen.add(p)
            look.note([p])
            if not _copy_is(root, p, chain[i]["paths"][p]):
                continue
            at = i
            source, want = _lift_source(root, chain[i], p)
            for j in range(i - 1, -1, -1):
                if source and p in chain[j]["paths"] and chain[j]["paths"][p] == want \
                        and _from_snapshot(root, chain[at], p):
                    at = j
                    source, want = _lift_source(root, chain[j], p)
            wrote = _write_version(root, chain[at], p, source, want, lambda had: look.free(p, had is not None))
            if wrote:
                out.append((i, {"path": p, "blob": wrote[0]}))
    return out


def _carry_lift(root, landed):
    """P7 across calls: after <landed> landed, each entry of the record that started from it on a path -- its c1 took
    the path from its snapshot (_from_snapshot), at landed's c2 blob: one still held, or one this call landed after it,
    whose own carry passes the override on -- takes, as its lift override there, the version landed's own lift goes back
    to (its override, else its c1's), so that entry's later lift returns the path to where the chain began, not to
    <landed>'s version. Its c1 stays as it is, so own_change's input never changes: a deletion chained behind an edit is
    still applied where onto holds the edit."""
    own = landed.get("lift") or {}
    for e in held_entries(root):
        if e.get("here") or e["c2"] == landed["c2"]:
            continue
        lift = dict(e.get("lift") or {})
        for p, b2 in landed["paths"].items():
            if p in e["paths"] and sb.blob(root, e["c1"], p) == b2 and _from_snapshot(root, e, p):
                lift[p] = own[p] if p in own else sb.blob(root, landed["c1"], p)
        if lift != (e.get("lift") or {}):
            _held_put(root, dict(e, lift=lift))


def _finish(root, chain, done):
    """The end of a call that landed <chain> (oldest first): each landing's lift override carried, in order, to the
    entries still held that started from it (_carry_lift, each landing read again from the record, where an earlier
    one's carry may have set its own); then the lift over the chain as the record now holds it (_lift); then <done>'s
    entries and refs removed. Run before a _Stop propagates too, so the overrides are written for every landing made.
    Returns _lift's list."""
    fresh = []
    for c in chain:
        c = next((e for e in held_entries(root) if e["c2"] == c["c2"]), c)
        _carry_lift(root, c)
        fresh.append(c)
    lifted = _lift(root, fresh)
    _held_remove(root, done)
    return lifted


def _still_held(root, entries):
    """P8 over held <entries> (oldest first): c2 -> the set of its paths still held -- each whose working copy is still
    its c2 blob, or the c2 blob of a later entry that started from this one's version (its c1 took the path from its
    snapshot at this one's c2 blob), and is no longer HEAD's. A path edited, committed, removed or restored since leaves
    the entry: a later change that starts from a version committed on the stayed branch starts from HEAD's, and keeps no
    earlier entry's path."""
    keep = {e["c2"]: set() for e in entries}
    for p in sorted({p for e in entries for p in e["paths"]}):
        if sb.linked(root, p):  # nobody's edit of the file
            for e in entries:
                if e["paths"].get(p, sb.ZERO) not in (sb.ZERO, sb.blob(root, "HEAD", p)):
                    keep[e["c2"]].add(p)
            continue
        try:
            wc = sb.worktree_blob(root, p)
        except sb.Filtered:
            wc = False  # changed since it was stored, or no record tells: it leaves the entry
        head = sb.blob(root, "HEAD", p)
        ok, later_c1 = False, None
        for e in reversed([e for e in entries if p in e["paths"]]):
            mine = e["paths"][p]
            ok = (wc == mine and wc != head) or (ok and later_c1 == mine)
            if ok:
                keep[e["c2"]].add(p)
            later_c1 = sb.blob(root, e["c1"], p) if _from_snapshot(root, e, p) else _NO_LINK
    return keep


def _p8_gone(root, also=()):
    """P8's reading of the held record: (the held entries it covers -- refused set, no here journal, none of <also>'s --
    oldest first, {c2: the set of its paths changed since it was held}), each path read as _still_held reads it, with
    <also> as the newest link a held entry's path may chain to. Nothing is written: the held stage reads the paths
    here before retry_held's _apply_p8 rebuilds their entries, for the flush's line (specs-repo-git §3.4)."""
    skip = {x["c2"] for x in also}
    held = [e for e in held_entries(root) if e["refused"] is not None and not e.get("here") and e["c2"] not in skip]
    keep = _still_held(root, held + list(also))
    return held, {e["c2"]: set(e["paths"]) - keep[e["c2"]] for e in held}


def _apply_p8(root, also=(), moved=None):
    """P8, the step land's retries and retry_held share before their oldest-first walk, which a commit that carried
    held files changed since they were held repeats after it (_held_committed): over the held entries of the
    record (refused set), each path changed since it was held -- edited, committed, removed or restored, as
    _still_held reads it (_p8_gone), with <also> (the run's own change, in land; in no record, or in it under its own
    c2, and never rebuilt here) as the newest link a held entry's path may chain to -- leaves its entry, rebuilt without
    it (held_rebuild); an entry left with no file is dropped. <moved>, a dict where given, takes each rebuilt entry's
    old c2 -> its new c2, or None where it was dropped, so retry_held's settled list follows it. Returns how many were
    dropped."""
    held, gone = _p8_gone(root, also)
    dropped = 0
    for e in held:
        if gone[e["c2"]]:
            new = held_rebuild(root, e, gone[e["c2"]])
            if moved is not None:
                moved[e["c2"]] = new["c2"] if new is not None else None
            if new is None:
                dropped += 1
    return dropped


def _held_unchanged(root, head, default):
    """The held files §3.4's flush and §4 step 2 leave out (specs-repo-git §3.4, §4 step 2): [] with HEAD on
    <default>, where the held entries are dropped (P9); on any other branch, each path of an entry of this worktree's
    held record whose working copy is still the version that entry holds -- its c2 blob, None for a removal the working
    tree still lacks -- sorted. A held file changed since is not among them: it is committed as it stands (P8)."""
    if head == default:
        return []
    out = set()
    for e in held_entries(root):
        for p, b in e["paths"].items():
            if p not in out and _copy_is(root, p, b):
                out.add(p)
    return sorted(out)


def _land_change(root, entry, default, default_ref, register_rebuild, in_record, remote=True, check=None,
                 on_move=None, own=False):
    """The landing's apply and move for one change -- a held entry retried, or the run's own (<entry>, c1 to c2): applied
    onto <default> by sb.own_change, the paths it refuses split off as one permanent held entry (P29), the rest
    committed on the result, journalled, then moved. C2's test first: where another worktree has <default> checked out,
    the result is built on <default-ref> and pushed by refspec where push_check leaves no row but scope (the push names
    one commit on <default-ref>, so push-scope does not apply), the local branch never moved (ruling C2); <remote> False
    keeps the change off that path (P28), as it stands, and <check>(cost) comes before its capped calls; where an
    origin exists, that path never builds on local <default>, whose own commits the push would publish unmeasured, so
    where <default-ref> names no commit -- an origin with no <default>, never or no longer -- the change is held,
    checked-out with the detail origin-lacks, permanent (P22). With no origin, <default-ref> is local <default> itself
    (specs-repo-git §3.2): the result is built there and then held as no-remote, permanent, nothing being pushable.
    Otherwise onto is <default-ref>'s commit where local <default> is absent or strictly behind it, else local
    <default> -- <default-ref> naming no commit counting as neither -- which
    sb.move_branch(here=False) moves -- created where it is absent -- and a branch-moved or checkout-moved refusal is
    tried once more on the new tip. <in_record>: the entry stands in the held record, where each change to it replaces
    it. Lifts nothing. Returns status landed (its journal entry standing for the caller's lift), there (onto already
    holds the change), stuck-only (onto already holds every path accepted, and some path was refused), or held (the
    entry in the record, refused set); entry, the change as narrowed (None where nothing is left); stuck, the entry
    split off. A refusal on the remote path is {reason: checked-out, path: that worktree, detail, permanent}, its detail
    the CHECKED_OUT_DETAIL object (_push_detail, _row_detail) -- JSON, so the held record keeps it whole -- which
    checked_out_values turns into reason.land.checked-out's values; held with <remote> False, its detail is the entry's
    own refusal's, or None where it had none (no push was tried)."""
    out = {"status": None, "sha": None, "files": 0, "paths": [], "pushed": False, "refused": None, "stuck": None,
           "numbers": None, "entry": entry, "in_record": in_record, "pending": None}
    moved = 0
    for _attempt in range(4):
        elsewhere = sb.checked_out_at(root, default)
        if elsewhere and not remote:
            refused = entry["refused"] or {"reason": "checked-out", "path": elsewhere[0], "detail": None,
                                           "permanent": False}
            return dict(out, status="held", refused=refused)
        local, upstream = sb.rev(root, "refs/heads/" + default), sb.rev(root, default_ref)
        if elsewhere and upstream is None:  # (3): never built on local <default>, whose commits a push would publish
            refused = {"reason": "checked-out", "path": elsewhere[0], "detail": _checked_out_detail("origin-lacks"),
                       "permanent": True}
            break
        if elsewhere and check:
            check(PUSH_COST)
        if local is None and upstream is None:
            raise NotRun("neither %s nor %s names a commit" % (default, default_ref))
        behind = upstream is not None and (local is None or (local != upstream and sb.is_ancestor(root, local, upstream)))
        onto = upstream if upstream is not None and (elsewhere or behind) else local
        got = sb.own_change(root, onto, entry["c1"], entry["c2"], register_rebuild)
        if got["refused"]:
            stuck, rest = _split(root, entry, got["refused"])
            if in_record and rest is None:
                # the entry becomes its stuck half, in its place: their commits share tree, parent and message, so
                # one made in the same second is the same commit, and removing the entry would remove the stuck one
                _held_put(root, stuck, replace=entry["c2"])
            else:
                _held_put(root, stuck)
                if in_record:
                    _held_put(root, rest, replace=entry["c2"])
            out["stuck"] = out["stuck"] or stuck
            if rest is None:
                return dict(out, status="stuck-only", entry=None, in_record=False)
            entry = rest
        out.update(entry=entry, in_record=in_record)
        if got["tree"] == _tree(root, onto):
            return dict(out, status="stuck-only" if out["stuck"] else "there")
        tip = sb.commit_tree(root, got["tree"], [onto], _message(root, entry["c2"]))
        entry = dict(entry, refused=None, old=onto if elsewhere else local, tip=tip, remote_only=bool(elsewhere),
                     onto=default, **{JOURNAL_MOVES: sb._moves([got["numbers"]]) if got["numbers"] else []})
        _held_put(root, entry, replace=entry["c2"] if in_record else None)
        in_record = True
        out.update(entry=entry, in_record=True, pending=_pending(entry))
        if own:  # LandStopped's pending is the run's own change's; a held entry's journal stays in its record
            _PENDING[0] = out["pending"]
        if on_move:
            on_move(_pending(entry))
        paths = _commit_paths(root, tip)
        landed = dict(out, status="landed", sha=tip, paths=paths, files=len(paths), numbers=got["numbers"])
        message = "specs-git: landed " + tip[:7]
        if elsewhere:
            checked = push_check(root, default, default)
            row = checked["row"]
            if row in (None, "scope"):  # one commit on <default-ref>: push-scope does not apply to it
                _wrote()
                pushed = push(root, default, False, src=tip)
                if pushed["outcome"] == "pushed":
                    return dict(landed, pushed=True)
                detail, permanent = _push_detail(pushed), False
            else:
                detail, permanent = _row_detail(checked), row in PERMANENT_ROWS
            refused = {"reason": "checked-out", "path": elsewhere[0], "detail": detail, "permanent": permanent}
            break
        _wrote()
        if local is None:
            made = sb.git(root, "update-ref", "-m", message, "refs/heads/" + default, tip, sb.ZERO, check=False)
            why = None if made.returncode == 0 else {"reason": "branch-moved", "path": None}
        else:
            why = sb.move_branch(root, default, local, tip, here=False, message=message)
        if why is None:
            return landed
        if why["reason"] in ("branch-moved", "checkout-moved"):
            moved += 1
            if moved < 2:
                continue
            refused = {"reason": "moved", "path": None, "detail": why["reason"], "permanent": False}
        elif why["reason"] == "checked-out":
            continue  # a worktree came between: C2's test, again, takes the refspec push
        else:
            refused = {"reason": why["reason"], "path": why.get("path"), "detail": None, "permanent": False}
        break
    else:
        refused = {"reason": "moved", "path": None, "detail": None, "permanent": False}
    entry = dict(entry, refused=refused, old=None, tip=None, remote_only=False)
    _held_put(root, entry, replace=entry["c2"] if in_record else None)
    return dict(out, status="held", refused=refused, entry=entry, in_record=True)


def _waited_on(entries, paths):
    """Of transient held <entries> (oldest first), those a change on <paths> waits for (P7): each sharing a path with
    it, or with a later one that does."""
    want, out = set(paths), []
    for e in reversed(entries):
        if want & set(e["paths"]):
            out.append(e)
            want |= set(e["paths"])
    return out[::-1]


def _on(root, branch):
    """HEAD names refs/heads/<branch> (symbolic-ref -q HEAD)."""
    head = sb.git(root, "symbolic-ref", "-q", "HEAD", check=False).stdout.strip()
    return head == ("refs/heads/" + branch).encode("utf-8", "surrogateescape")


def _index_entries(root, paths):
    """path -> (mode, object id) as the index holds it at stage 0, None where it holds none."""
    out = dict.fromkeys(paths)
    if paths:
        for rec in sb.nul_list(sb.git(root, "ls-files", "-s", "-z", "--", *_literal(paths))):
            meta, _, p = rec.partition("\t")
            fields = meta.split()
            if len(fields) == 3 and fields[2] == "0" and p in out:
                out[p] = (fields[0], fields[1])
    return out


def _index_blobs(root, paths):
    """path -> the blob the index holds for it at stage 0, None where it holds none."""
    return {p: e and e[1] for p, e in _index_entries(root, paths).items()}


def _restore_index(root, entry):
    """The here form's last step: over each path the move's tip carries whose index entry before
    the move was the old tip's (both absent counting as equal) and still is -- one staged since is the user's, and
    stays -- the index follows HEAD (_into_step). False where a lock stood too long for that, else True."""
    before = entry.get("index_before") or {}
    now = _index_entries(root, sorted(before))
    return not _into_step(root, {p: now[p] for p in sorted(before) if before[p] == sb.blob(root, entry["old"], p) and (now[p] and now[p][1]) == before[p]})


def _here_move(root, e, in_record, register_rebuild, on_move, own=True):
    """The here form (P2) for the change <e> on HEAD's branch e["branch"]: own_change onto HEAD, given
    <register_rebuild> as the landing on <default> is, so a register the run changed is rebuilt rather than refusing the
    whole change; any refusal: kept, nothing committed and nothing held; nothing to add: there; else the commit on HEAD,
    the journal entry (here, with index_before), <on_move>, HEAD and index.lock rechecked, `update-ref
    refs/heads/<branch> <tip> <old>`, both rechecked again, the index restored (_restore_index), the entry removed. No
    file is written and nothing lifted. A failed recheck before the move removes the entry, nothing moved: with
    index.lock standing, status locked; with HEAD off the branch, LandStopped carrying no pending, there being no move
    to finish. A failed recheck after it: LandStopped carrying pending, the entry kept for the resume or the held stage.
    """
    branch = e["branch"]
    ref = "refs/heads/" + branch
    head = _commit(root, "HEAD")
    got = sb.own_change(root, head, e["c1"], e["c2"], register_rebuild)
    if got["refused"] or got["tree"] == _tree(root, head):
        if in_record:
            _held_remove(root, [e["c2"]])
        if got["refused"]:
            return {"status": "kept", "refused": dict(got["refused"][0], permanent=True)}
        return {"status": "there"}
    tip = sb.commit_tree(root, got["tree"], [head], _message(root, e["c2"]))
    paths = _commit_paths(root, tip)
    journal = dict(e, old=head, tip=tip, refused=None, here=True, onto=branch, remote_only=False,
                   index_before=_index_blobs(root, paths))
    _held_put(root, journal, replace=e["c2"] if in_record else None)
    pending = _pending(journal)
    if own:  # LandStopped's pending is the run's own change's alone
        _PENDING[0] = pending
    if on_move:
        on_move(dict(pending))
    shown, lock = sb.git_paths(root, "index.lock")[0]
    if not _on(root, branch) or os.path.lexists(lock):
        _held_remove(root, [journal["c2"]])
        if os.path.lexists(lock):
            return {"status": "locked", "refused": {"reason": "locked", "path": shown, "detail": None,
                                                    "permanent": False}}
        raise LandStopped("HEAD left %s before the here form moved it; nothing moved" % branch)
    _wrote()
    moved = sb.git(root, "update-ref", "-m", "specs-git: landed " + tip[:7], ref, tip, head, check=False)
    if moved.returncode != 0:
        _held_remove(root, [journal["c2"]])
        raise LandStopped("%s did not move to %s (%s); nothing moved" % (branch, tip[:7], _first_line(moved, error=True)))
    on = _on(root, branch)
    if not on or os.path.lexists(lock) or not _restore_index(root, journal):
        raise LandStopped("%s moved to %s, but %s before its index was restored; end --resume or the next preflight "
                          "restores it" % (branch, tip[:7], "%s stands" % shown if on or os.path.lexists(lock)
                                           else "HEAD left it"), pending if own else None)
    _held_remove(root, [journal["c2"]])
    return {"status": "landed", "sha": tip, "files": len(paths), "paths": paths, "pending": pending}


def _finish_here(root, e, register_rebuild, on_move=None, own=False):
    """P2's here journal finished, only where its move is verified: where HEAD names e's branch and it stands at the
    journalled tip, or has it as an ancestor (the open run's end may have committed on top), the index restored;
    where it stands at the journalled old, the here form again; otherwise the entry removed and the files left as they
    stand. (how, result): finished with _here_move's result, dropped, or locked where index.lock stands, the entry
    left for a later call."""
    branch = e["branch"]
    if os.path.lexists(sb.git_paths(root, "index.lock")[0][1]):
        return "locked", None
    at, on = sb.rev(root, "refs/heads/" + branch), _on(root, branch)
    if on and at is not None and e.get("tip") and (at == e["tip"] or sb.is_ancestor(root, e["tip"], at)):
        if not _restore_index(root, e):
            return "locked", None
        _held_remove(root, [e["c2"]])
        paths = _commit_paths(root, e["tip"])
        return "finished", {"status": "landed", "sha": e["tip"], "files": len(paths), "paths": paths}
    if on and at is not None and at == e.get("old"):
        return "finished", _here_move(root, e, True, register_rebuild, on_move, own)
    _held_remove(root, [e["c2"]])
    return "dropped", None


def _default_base(root, default, default_ref):
    """The landing's base must exist: local <default>, or <default-ref>'s commit. Where <default-ref> names no commit --
    an origin with no <default> -- local <default> is the only base left (specs-repo-git §4 step 1 (2)); with another
    worktree on <default>, (3) holds the change instead (_land_change). NotRun where neither names a commit."""
    if sb.rev(root, "refs/heads/" + default) is None:
        _commit(root, default_ref)


def land(root, branch, default, default_ref, message, snap, register_rebuild=None, here=False, facts=None,
         on_move=None, resume=None, retry_remote=True, check=None):
    """specs-repo-git §4 step 1's landing for the checkout standing on <branch> (NotRun otherwise): the run's own
    session-file change -- c1, HEAD with the start's snapshot <snap>, to c2, the working copies now -- committed on
    <default> without moving the checkout, then lifted out of the working tree. In order: index.lock standing, in the
    here form or for a resumed journal, locked, nothing written -- the journal left for a later call; c1 and c2
    (_own_commits), nothing where they are one; index.lock standing, the change held for that cause, refused locked, a
    cause that passes (specs-repo-git §4 step 1 (2)) -- built through a temporary index, and neither the held ref nor
    the held record takes the index's lock -- nothing else applied, retried or lifted; P8 over the held entries, as retry_held
    applies it (_apply_p8, the run's own change their newest link); the transient held entries it waits for retried
    first (P7; locally only where <retry_remote> is false, <check>(cost) before their capped calls), one that stays held
    holding this change, and any held entry behind it, with its refused, which the record takes too; then _land_change;
    then _finish: each landing's lift override carried to the entries still held that started from it, the lift over
    every landing, the journal entries removed. The run's own landing takes its place in the chain before any landing
    that started from it (_place): a resumed change is the oldest of the chain it starts. <here>, forced where <branch>
    is <default>: the here form instead (_here_move). <facts> {kind, merged, command, stayed} go into a held entry;
    <on_move>(pending) is called just before the move or the refspec push, once the journal entry is written; a landing's
    pending carries the moves its register rebuild made (JOURNAL_MOVES), which a resumed landing reports, and the
    paths _own_commits' guard left out of the change ride the entry and its pending as KEPT. <resume>,
    an earlier call's pending, is landed again from its c1 and c2 -- lifted only where its move is verified (P6) -- and
    its own journal entry is never retried as a held one. LandStopped's pending is the run's own change's journal alone.
    Returns {status: landed, there, nothing, held, kept or locked (the here form, or a resumed journal, under an
    index.lock); sha: the landed commit, or the held one's c2; files;
    paths; lifted; onto: <default>, or <branch> in the here form; pushed: true only on the refspec push; refused; stuck:
    the paths held alone beside a landing; held_landed: [{sha, files, paths, branch}]; moves (sb._moves); pending;
    kept: the paths left out for the open run, a resumed journal's as its pending holds them}."""
    if _head_branch(root) != branch:
        raise NotRun("HEAD is not on %s" % branch)
    _default_base(root, default, default_ref)
    if resume:  # a journal is finished in its own form: a landing's never by the here form
        here = bool(resume.get("here"))
        if not here and branch == default:
            raise NotRun("a landing's journal is not finished with HEAD on %s" % default)
    else:
        here = bool(here or branch == default)
    return _write_bounded(_land, root, branch, default, default_ref, message, snap, register_rebuild, here, facts,
                          on_move, resume, retry_remote, check)


def _land(root, branch, default, default_ref, message, snap, register_rebuild, here, facts, on_move, resume,
          retry_remote, check):
    out = {"status": None, "sha": None, "files": 0, "paths": [], "lifted": [], "onto": branch if here else default,
           "pushed": False, "refused": None, "stuck": None, "held_landed": [], "moves": [], "pending": None,
           "kept": []}
    shown, lock = sb.git_paths(root, "index.lock")[0]
    locked = {"reason": "locked", "path": shown, "detail": None, "permanent": False} if os.path.lexists(lock) else None
    if locked and (here or resume):  # nothing moved; a resumed journal is left for a later call
        return dict(out, status="locked", refused=locked)
    record = held_entries(root)
    if resume:
        own = next((e for e in record if e["c2"] == resume["c2"]), None)
        in_record = own is not None
        if own is None:
            own = dict(_entry(root, resume["c1"], resume["c2"], default, branch, facts, here),
                       **{k: resume[k] for k in ("old", "tip", "remote_only", "index_before", JOURNAL_MOVES, KEPT)
                          if k in resume})
        out["kept"] = list(resume.get(KEPT) or [])
    else:
        c1, c2, kept = _own_commits(root, snap, message)
        if c2 is None:
            return dict(out, status="nothing", kept=kept)
        own, in_record = _entry(root, c1, c2, default, branch, facts, here), False
        if kept:
            own[KEPT] = kept
        out["kept"] = kept
    if locked:  # held for a cause that passes: nothing applied or lifted, and the held ref takes no index lock
        held = dict(own, refused=locked)
        _held_put(root, held)
        return dict(out, status="held", sha=held["c2"], files=len(held["paths"]), paths=sorted(held["paths"]),
                    refused=locked)
    if here:
        if resume and own.get("tip"):
            how, got = _finish_here(root, own, register_rebuild, on_move, own=True)
            if how == "locked":
                return dict(out, status="locked", refused={"reason": "locked", "path": shown, "detail": None,
                                                           "permanent": False})
            got = got or {"status": "kept", "refused": {"reason": "unfinished", "path": None, "detail": None,
                                                        "permanent": True}}
        else:
            got = _here_move(root, own, in_record, register_rebuild, on_move)
        return dict(out, **{k: got[k] for k in ("status", "sha", "files", "paths", "refused", "pending") if k in got})
    _apply_p8(root, also=[own])  # as retry_held: one answer for one record
    record = held_entries(root)
    chain, done = [], []
    try:
        waiting = [e for e in record if e["refused"] is not None and not e["refused"].get("permanent")
                   and not e.get("here") and e["c2"] != own["c2"]]
        blocked = {}
        for e in _waited_on(waiting, own["paths"]):
            waits = next((blocked[p] for p in sorted(e["paths"]) if p in blocked), None)
            if waits is None:
                got = _land_change(root, e, default, default_ref, register_rebuild, True, remote=retry_remote,
                                   check=check)
                if got["status"] != "held":
                    if got["entry"] is not None:
                        chain.append(got["entry"])
                        done.append(got["entry"]["c2"])
                    if got["status"] == "landed":
                        out["held_landed"].append({"sha": got["sha"], "files": got["files"], "paths": got["paths"],
                                                   "branch": e["branch"]})
                    continue
                waits = got["refused"]
            elif e["refused"] != waits:  # held behind the entry it waits for, with that entry's refusal
                _held_put(root, dict(e, refused=waits, old=None, tip=None, remote_only=False))
            for p in e["paths"]:
                blocked.setdefault(p, waits)
        hold = next((blocked[p] for p in sorted(own["paths"]) if p in blocked), None)
        if hold is not None:  # held behind the entry it waits for (P7), with its refused
            held = dict(own, refused=hold, old=None, tip=None, remote_only=False)
            _held_put(root, held, replace=own["c2"] if in_record else None)
            out.update(status="held", sha=held["c2"], files=len(held["paths"]), paths=sorted(held["paths"]), refused=hold)
        elif resume and own["refused"] is None and _verified(root, own, default):
            chain = _place(root, chain, own)
            done.append(own["c2"])
            paths = _commit_paths(root, own["tip"])
            out.update(status="landed", sha=own["tip"], files=len(paths), paths=paths, pushed=bool(own["remote_only"]),
                       moves=list(own.get(JOURNAL_MOVES) or []))
        else:
            got = _land_change(root, own, default, default_ref, register_rebuild, in_record, on_move=on_move, own=True)
            out["pending"] = got["pending"]
            stuck = got["stuck"]
            if stuck is not None:
                out["stuck"] = {"sha": stuck["c2"], "paths": sorted(stuck["paths"]), "refused": stuck["refused"]}
            if got["status"] == "held":
                out.update(status="held", sha=got["entry"]["c2"], files=len(got["entry"]["paths"]),
                           paths=sorted(got["entry"]["paths"]), refused=got["refused"])
            else:
                if got["entry"] is not None:
                    chain = _place(root, chain, got["entry"])
                    if got["in_record"]:
                        done.append(got["entry"]["c2"])
                if got["status"] == "landed":
                    out.update(status="landed", sha=got["sha"], files=got["files"], paths=got["paths"],
                               pushed=got["pushed"], moves=sb._moves([got["numbers"]]) if got["numbers"] else [])
                elif got["status"] == "there":
                    out["status"] = "there"
                else:  # stuck-only: only refused paths would have changed onto
                    out.update(status="held", sha=stuck["c2"], files=len(stuck["paths"]), paths=sorted(stuck["paths"]),
                               refused=stuck["refused"])
    except _Stop:
        _finish(root, chain, done)
        raise
    out["lifted"] = sorted({x["path"] for _i, x in _finish(root, chain, done)})
    return out


def retry_held(root, default, default_ref, register_rebuild=None, check=None, retry_remote=True, settled=()):
    """The held stage's primitive (P6, P7, P9, P28, P31). On a detached HEAD nothing at all (P9). Else orphaned held
    refs removed (_held_orphans: none younger than an hour). Each here journal finished where its move is verified
    (_finish_here) -- never dropped for HEAD's place. With HEAD on <default>, or in session-branch mode (sb.mode,
    read here, so the primitive drops them whether or not its caller tested the mode first), every other entry
    dropped with its ref, its files left to the flush, end's commit or §8.2's, an index.lock or none, a drop touching
    no index. Otherwise, where an index.lock stands, nothing more: every other entry kept as it is -- none rebuilt,
    landed or lifted, since the process holding the lock may be committing on the branch HEAD stands on, which a lift
    would race -- each permanent one reported stuck, a landing journal verified from the local refs alone (_verified,
    no fetch) reported nowhere, its lift waiting as a here journal's does, every other reported failed with a locked
    refusal naming the lock (the record keeps its own). <settled>: the c2 of each entry this start has already tried
    and reported failed or stuck (the held stage's held_attempted), kept and reported nowhere again -- one P8
    rebuilds under a new c2 following it there, the list as followed returned as settled where one was given; a
    failed one still holding back, with its own refusal, the later entries that share a path with it -- so a resumed
    stage spends no budget on it. Where none stands: P8 first (_apply_p8, which land's retries share); then, oldest
    first, each landing journal lifted where its move is verified (_verified), else landed again as a held entry;
    each permanent entry reported stuck; each transient one landed by _land_change (C2's test and the refspec push
    included; locally only where <retry_remote> is false; <check>(cost) before its capped calls, whose _Stop is
    raised after the landings so far are lifted), unless an earlier one that stays held shares a path with it -- then
    it is reported failed, and recorded, with that entry's refusal. Then _finish: each landing's lift override
    carried to the entries still held that started from it, the lift over every landing, their entries removed.
    Returns {landed: [{sha, files, paths, branch, lifted}], finished: [{sha, here, files, branch, lifted}], failed
    and stuck: [{refused, branch, kind, command, sha}], dropped: count}; lifted: [{path, blob}], the blob written
    back (None where removed), for P11's snapshot; a finished entry's sha is the commit it finished -- a here
    journal's on its branch, a verified landing journal's tip -- or None where it committed nothing (there), files
    that commit's count, and branch the entry's: HEAD's for a here journal, which pre.here.finished names. An error
    after its first ref write is LandStopped carrying that object as far as it got (_retry_report); a _Stop from
    <check> carries it too, as partial, once the landings before it are lifted."""
    _default_base(root, default, default_ref)
    return _write_bounded(_retry_held, root, default, default_ref, register_rebuild, check, retry_remote, settled)


def _retry_held(root, default, default_ref, register_rebuild, check, retry_remote, settled):
    out = {"landed": [], "finished": [], "failed": [], "stuck": [], "dropped": 0}
    info = []
    try:
        return _retry_body(root, default, default_ref, register_rebuild, check, retry_remote, out, info, settled)
    except _Stop:
        raise
    except Exception as e:  # what was done before the error goes with it: land --retry-held reports it
        e.partial = _retry_report(out, info, {})
        raise


def _retry_report(out, info, per):
    """retry_held's object: <out>, with each landing of <info> after the entries reported already -- landed ones with
    their sha, files, paths and branch, finished ones with the commit they finished (a verified journal's tip; None
    for one already there), its file count and their branch -- each with its lifted paths from <per>."""
    rep = dict(out, landed=list(out["landed"]), finished=list(out["finished"]))
    for i, (kind, e, got) in enumerate(info):
        if kind == "landed":
            rep["landed"].append({"sha": got["sha"], "files": got["files"], "paths": got["paths"], "branch": e["branch"],
                                  "lifted": per.get(i, [])})
        else:
            rep["finished"].append({"sha": got["sha"], "here": False, "files": got["files"], "branch": e["branch"],
                                    "lifted": per.get(i, [])})
    return rep


def _retry_body(root, default, default_ref, register_rebuild, check, retry_remote, out, info, settled=()):
    tried, settled = list(settled), set(settled)
    if tried:  # returned on every return where one was given, as P8 below may leave it
        out["settled"] = tried
    head = _head_branch(root)
    if head is None:  # P9: nothing is done on a detached HEAD, the orphan sweep included
        return out
    for orphan in _held_orphans(root):
        _wrote()
        sb.git(root, "update-ref", "-d", orphan)
    for e in [e for e in held_entries(root) if e.get("here")]:
        how, got = _finish_here(root, e, register_rebuild)
        if how == "finished" and got["status"] in ("landed", "there"):
            out["finished"].append({"sha": got.get("sha"), "here": True, "files": got.get("files", 0),
                                    "branch": e["branch"], "lifted": []})
        elif how != "locked":
            out["dropped"] += 1
    rest = [e for e in held_entries(root) if not e.get("here")]
    if head == default or sb.mode(root, default)["mode"] == "on":  # whatever the lock: a drop touches no index
        _held_remove(root, [e["c2"] for e in rest])
        out["dropped"] += len(rest)
        return out
    shown, lock = sb.git_paths(root, "index.lock")[0]
    if rest and os.path.lexists(lock):  # specs-repo-git §3.2: under the lock every entry is kept as it is
        locked = {"reason": "locked", "path": shown, "detail": None, "permanent": False}
        for e in rest:
            if e["c2"] in settled:
                continue
            if e["refused"] is not None and e["refused"].get("permanent"):
                out["stuck"].append(_held_info(e))
            elif e["refused"] is None and _verified(root, e, default, fetch=False):
                continue  # its commit is on <default>: only its lift waits, as a here journal's does
            else:
                out["failed"].append(dict(_held_info(e), refused=locked))
        return out
    moved = {}
    out["dropped"] += _apply_p8(root, moved=moved)
    if tried:  # a settled entry P8 rebuilt keeps its place under its new c2, which the caller keeps (held_attempted)
        tried = list(dict.fromkeys(c for c in (moved.get(c, c) for c in tried) if c))
        settled, out["settled"] = set(tried), tried
    chain, done, blocked = [], [], {}
    try:
        for e in held_entries(root):
            if e.get("here"):
                continue
            if e["c2"] in settled:  # tried by this start already: kept and reported once; one held again still holds
                if e["refused"] is not None and not e["refused"].get("permanent"):  # back, with its cause, the later
                    for p in e["paths"]:  # entries that share a path with it, as on the first pass; a stuck one, none
                        blocked.setdefault(p, e["refused"])
                continue
            if e["refused"] is None and _verified(root, e, default, check):
                chain.append(e)
                done.append(e["c2"])
                info.append(("finished", e, {"sha": e["tip"], "files": len(_commit_paths(root, e["tip"]))}))
                continue
            if e["refused"] is not None and e["refused"].get("permanent"):
                out["stuck"].append(_held_info(e))
                continue
            waits = next((blocked[p] for p in sorted(e["paths"]) if p in blocked), None)
            if waits is None:
                got = _land_change(root, e, default, default_ref, register_rebuild, True, remote=retry_remote,
                                   check=check)
                if got["stuck"] is not None:
                    out["stuck"].append(_held_info(got["stuck"]))
                if got["status"] != "held":
                    if got["entry"] is not None:
                        chain.append(got["entry"])
                        done.append(got["entry"]["c2"])
                        info.append(("landed" if got["status"] == "landed" else "finished", got["entry"], got))
                    continue
                if got["refused"].get("permanent"):
                    out["stuck"].append(_held_info(got["entry"]))
                    continue
                e, waits = got["entry"], got["refused"]
            elif e["refused"] != waits:  # held behind the entry it waits for, with that entry's refusal
                e = dict(e, refused=waits, old=None, tip=None, remote_only=False)
                _held_put(root, e)
            out["failed"].append(_held_info(e))
            for p in e["paths"]:
                blocked.setdefault(p, waits)
    except _Stop as stop:  # the landings so far lifted, and reported with the stop, for the held stage's lines
        per = {}
        for i, x in _finish(root, chain, done):
            per.setdefault(i, []).append(x)
        stop.partial = _retry_report(out, info, per)
        raise
    per = {}
    for i, x in _finish(root, chain, done):
        per.setdefault(i, []).append(x)
    return _retry_report(out, info, per)


def _default_of(ref):
    """<default>: --default-ref less origin/ (or refs/remotes/origin/) or refs/heads/."""
    for prefix in ("refs/remotes/origin/", "origin/", "refs/heads/"):
        if ref.startswith(prefix) and len(ref) > len(prefix):
            return ref[len(prefix):]
    raise NotRun("usage: --default-ref is origin/<default> or refs/heads/<default>, got %s" % ref)


def _snapshot_arg(root, value):
    """--snapshot's map, from the file it names or, for -, stdin: {path: blob id, null or false}, each blob one this
    repository holds; NotRun otherwise."""
    try:
        if value == "-":
            data = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
        else:
            with open(value, encoding="utf-8", errors="surrogateescape") as fh:
                data = fh.read()
        snap = json.loads(data)
    except (OSError, ValueError) as e:
        raise NotRun("--snapshot could not be read: %s" % " ".join(str(e).split()))
    if not isinstance(snap, dict) or not all(isinstance(p, str) and p and (b is None or b is False or
                                                                        (isinstance(b, str) and _OBJECT_ID.fullmatch(b)))
                                             for p, b in snap.items()):
        raise NotRun("--snapshot is not a map of paths to blob ids, null or false")
    blobs = sorted({b for b in snap.values() if b})
    if blobs:
        asked = "".join(b + "\n" for b in blobs).encode()
        kinds = sb.text(sb.git(root, "cat-file", "--batch-check=%(objecttype)", data=asked))
        if any(k != "blob" for k in kinds.split("\n")):
            raise NotRun("--snapshot names a blob this repository does not hold")
    return snap


def land_cli(a):
    """The land subcommand (P10): a landing, --retry-held or --drop-held, each printing its JSON object. A landing's
    object carries the refusal it ends on as reason, detail, path and permanent: detail is the refusal's own --
    for checked-out the CHECKED_OUT_DETAIL object {outcome, text, remote, record, date, record_error}, from which
    reason.land.checked-out is worded (checked_out_values); for moved, the move's last refusal (branch-moved or
    checkout-moved) or null; for register-rebuild, none or failed; else null. kept names the paths §4 step 1 (1)'s guard
    left out of the change (specs-repo-git), [] for none. looked holds looked_lines' lines, to print as they stand."""
    default = _default_of(a.default_ref)
    _default_base(a.specs, default, a.default_ref)
    if a.retry_held or a.drop_held:
        if (a.retry_held and a.drop_held) or a.branch or a.command or a.commit_key or a.snapshot or a.here \
                or (a.drop_held and a.register_rebuild):
            raise NotRun("usage: --retry-held takes --default-ref and --register-rebuild alone, --drop-held "
                         "--default-ref alone")
        if a.drop_held:
            if not re.fullmatch(r"[0-9a-f]{4,64}", a.drop_held):
                raise NotRun("usage: --drop-held takes a held commit's short sha, got %s" % a.drop_held)
            return {"dropped": held_drop(a.specs, a.drop_held), "sha7": a.drop_held, "error": None}
        try:
            return dict(retry_held(a.specs, default, a.default_ref, a.register_rebuild), error=None)
        except LandStopped as e:  # what retry_held did before the error is reported with it
            return dict(e.partial or {"landed": [], "finished": [], "failed": [], "stuck": [], "dropped": 0},
                        error=str(e))
    if not a.branch or not a.command:
        raise NotRun("usage: land needs --branch and --command, or --retry-held, or --drop-held")
    if not _load_module("specs_git_state").COMMAND_RE.fullmatch(a.command):
        raise NotRun("usage: --command is /<name>, got %s" % a.command)
    if a.commit_key is not None and not KEY_RE.fullmatch(a.commit_key):
        raise NotRun("usage: --commit-key is a key of addressing §1's grammar, got %s" % a.commit_key)
    snap = None if a.snapshot is None else _snapshot_arg(a.specs, a.snapshot)
    out = {"status": None, "sha7": None, "files": 0, "paths": [], "lifted": [], "default": default, "pushed": False,
           "reason": None, "detail": None, "path": None, "permanent": None, "stuck": None, "kept": [], "looked": [], "error": None}
    try:
        got = land(a.specs, a.branch, default, a.default_ref, session_subject(a.commit_key, a.command), snap,
                   a.register_rebuild, a.here, {"kind": None, "merged": None, "command": a.command, "stayed": a.branch},
                   retry_remote=False)  # as end's: earlier held entries land locally only (§4 step 1)
    except LandStopped as e:
        return dict(out, looked=looked_lines(), error=str(e))
    refused, stuck = got["refused"] or {}, got["stuck"]
    return dict(out, status=got["status"], sha7=got["sha"][:7] if got["sha"] else None, files=got["files"],
                paths=got["paths"], lifted=got["lifted"], pushed=got["pushed"], kept=got["kept"], looked=looked_lines(),
                reason=refused.get("reason"),
                detail=refused.get("detail"), path=refused.get("path"), permanent=refused.get("permanent"),
                stuck=None if stuck is None else {"sha7": stuck["sha"][:7], "paths": stuck["paths"],
                                                  "reason": stuck["refused"]["reason"], "path": stuck["refused"]["path"]})


def _git_config(root, name):
    """git -C <root> config <name>'s value, which git resolves through the repository's configuration and then the
    user's global one, or None where it is unset, empty, or git fails there. Where <root> is no directory -- no
    specs repository: SPECS_PATH is unset or names none -- the global configuration alone, git config --global, since
    git -C "" would read the working directory's repository instead."""
    if not root or not os.path.isdir(root):
        r = sb.git(os.sep, "config", "--global", name, check=False)
    else:
        r = sb.git(root, "config", name, check=False)
    return (sb.text(r) or None) if r.returncode == 0 else None


def _tail_host():
    """What specs_git_tail.member needs of this script (PD11), handed over so that the module imports nothing from it
    and a test can pass a fake: the state and lines modules; env_line, gate, carrier (_carrier) and redact_text;
    redact_env_line (_redact_env_line) and env_values (_values), the form two Environment: lines compare in and the
    values env.changed names, as end builds them; today (_today); stamp, UTC now as the state module's STAMP writes it;
    here (HERE); not_run (NotRun); key_re (KEY_RE); git_config (_git_config); folder_kinds, addressing §2's three
    folder kind prefixes (FOLDER_KINDS); and session_cost, session-cost.py loaded as a module (_load_module), whose
    envelope markers, timestamp parser and command-namespace manifest loader the tail module reads; landed_in, names_branch, branches_named, refs_here and merge_subjects, which tail look asks; folder_of, which tail finish asks; and forget
    (session-branch.py's), which the tail calls after a write into the specs repository."""
    state, lines = _flow()
    return types.SimpleNamespace(state=state, lines=lines, env_line=env_line, gate=gate, carrier=_carrier,
                                 redact_text=redact_text, redact_env_line=_redact_env_line, env_values=_values,
                                 today=_today, stamp=lambda: time.strftime(state.STAMP, time.gmtime()), here=HERE,
                                 not_run=NotRun, key_re=KEY_RE, git_config=_git_config, forget=sb.forget,
                                 folder_kinds=tuple(FOLDER_KINDS.values()), landed_in=landed_in, folder_of=folder_of,
                                 names_branch=names_branch, branches_named=branches_named, refs_here=refs_here, merge_subjects=merge_subjects,
                                 session_cost=lambda: _load_module("session-cost"))


def _record_opened(repo, origin, command, run, label=None, keep=False, **fields):
    """The record of a branch the handoff of /<name> <command> left to merge or to open (opened_prs.py, which says where
    and in what shape), for /workflows-core:after-merge: <repo>'s top level, <origin> as owner_repo_of gives it, the
    command as command-namespaces.json qualifies it, <origin>'s name as the specs repository the key is of, <fields> --
    branch, pr, url and head, the commit that was pushed, null where that is no commit's full id -- and the key
    the branch is named for: of <label>, which is an Epic's key where a run
    hands off one Epic after another, and the keys of <run>, the run's record; else that record's commit key; else null,
    a value there that is no key being passed over. With <keep>, a null pr takes the pr and url of the record already
    held for that branch where it names the same head: another commit's number can be a merged one's. None, or, whatever
    stopped it, the reason on one line: a handoff never fails on its record."""
    def is_key(value):
        return isinstance(value, str) and KEY_RE.fullmatch(value) is not None

    try:
        opened, state = _load_module("opened_prs"), _load_module("specs_git_state")
        with open(os.path.join(HERE, "command-namespaces.json"), encoding="utf-8") as fh:
            plugin = next((p for p, names in json.load(fh).items() if command[1:] in names), None)
        if not origin.get("slug"):
            raise ValueError("origin names no repository")
        keys, last = run.get("keys"), run.get("commit_key")
        named = [k for k in [label] + (keys if isinstance(keys, list) else []) if is_key(k)]
        fields.update(head=fields["head"] if opened.is_commit(fields["head"]) else None)
        old = opened.held(origin["host"], origin["slug"], fields["branch"]) if keep and fields["pr"] is None else None
        if old and old["head"] and old["head"] == fields["head"]:
            fields.update(pr=old["pr"], url=old["url"])
        opened.write(dict(fields, key=branch_key(fields["branch"], named)["key"] or (last if is_key(last) else None),
                          repo_path=sb.text(sb.git(repo, "rev-parse", "--show-toplevel")), kind="specs",
                          host=origin["host"], slug=origin["slug"], specs=opened.specs_name(origin),
                          url=redact_url(fields["url"]) if fields["url"] else None,
                          command="/%s:%s" % (plugin, command[1:]) if plugin else command,
                          at=time.strftime(state.STAMP, time.gmtime())))
    except Exception as e:
        return " ".join(redact_text(str(e)).split()) or type(e).__name__
    return None


def _handoff_host():
    """What specs_git_handoff.py's functions take as host, as _tail_host() is the tail's, so that the module imports
    nothing from this script and a test can pass a fake: the state and lines modules; prefixes, specs-repo-git §2.2's eleven, and safe_branch, its §3.2's test of a name; open_runs_of, end_protection and
    ask_runs, §3.5's open-run test, its answer and its question's runs; open_run (_open_run); head_branch
    (_head_branch), branch_key, branch_merged and owner_repo_of; gate, §3.1's, and resolve_default, §3.2's; env_line,
    specs_half (_specs_half) and env_values (_values), the Environment: line, the half two compare by and the values
    env.changed names, as end reads them; redact_text and first_line (_first_line); run_capped (_run_capped), a call
    capped by bounded.py; script, this script's path, which a call a gate hands out names; sb, session-branch.py, and
    session_branch_script, its path, which a stop's lift names; session (_Session) and session_subject, §8.3's lift
    and put-back around row C's repair's moves and branch-check's switch, and §4 step 4's message; signal_of
    (_signal_of), the signal that ended a call, where one did; today (_today), a remedy's <YYYY-MM-DD>; carrier
    (_carrier) and folder_kinds (FOLDER_KINDS), addressing §4's carrier of a folder and §2's three kind prefixes, by
    which branch-check reads a folder's <KEY>-<slug>, and reserved, whether a name is one of addressing §2's reserved
    subdirectory names (RESERVED), never a unit's folder; in_class (_in_class) and key_re (KEY_RE), addressing §2's class
    of a name and §1's grammar, and carrier_fields, a file's kind: and key:, by which locate reads a carrier off a ref's
    tree; record_opened (_record_opened), the
    record of a branch left to merge, which phase-handoff §2.6 writes; handoff_diff, phase-handoff §2.2's
    three-dot test of the branch a cut leaves and §2.3's two tests that place a deliverable, handoff_stage and
    handoff_commit, §2.3's stage and §2.4's commit, refuse_links, §2.3's test of the declared paths for a symbolic link,
    and g0_block (_g0_block), the G0 block a handoff re-emits where HEAD
    is one no command may name; forge, the module that tells a GitLab origin and opens its merge request by the push
    (§2.6.2); look (_Look), the look for passwords over a text a handoff publishes (§2.7); scan, secret-scan.py, which reads the
    lines a handoff's commit adds (§2.4); and not_run (NotRun)."""
    state, lines = _flow()
    return types.SimpleNamespace(state=state, lines=lines, prefixes=PREFIXES, safe_branch=safe_branch, open_runs_of=open_runs_of, end_protection=end_protection,
                                 ask_runs=ask_runs, open_run=_open_run, head_branch=_head_branch, branch_key=branch_key,
                                 branch_merged=branch_merged, owner_repo_of=owner_repo_of, gate=gate,
                                 resolve_default=resolve_default, default_elsewhere=default_elsewhere, env_line=env_line, specs_half=_specs_half,
                                 env_values=_values, redact_text=redact_text, first_line=_first_line,
                                 run_capped=_run_capped, script=SG_SCRIPT, sb=sb,
                                 session_branch_script=os.path.join(HERE, "session-branch.py"), session=_Session,
                                 session_subject=session_subject, signal_of=_signal_of, today=_today,
                                 carrier=_carrier, folder_kinds=tuple(FOLDER_KINDS.values()),
                                 reserved=adr.reserved, in_class=_in_class, survivors=adr.survivors, lost=adr.lost,
                                 key_re=KEY_RE, carrier_fields=carrier_fields, record_opened=_record_opened, handoff_diff=handoff_diff,
                                 handoff_stage=handoff_stage, handoff_commit=handoff_commit, staged_entries=staged_entries, index_of=index_of, refuse_links=refuse_links,
                                 forge=lambda: _Forge(_load_module("forge")), look=_Look, scan=lambda: _load_module("secret-scan"),
                                 g0_block=lambda specs, default: _g0_block(lines, specs, default), not_run=NotRun)


def _run_capped(seconds, argv, env):
    """<argv> run by bounded.py, capped at <seconds> as workflows-core:bounded-run caps a call, with <env> added to the
    environment, its output captured: a CompletedProcess, 124 where the cap ended it, 127 where its program is not
    found. gh runs git, so whatever session-branch.py keeps of the configuration is dropped after it (forget)."""
    try:
        return subprocess.run([sys.executable, os.path.join(HERE, "bounded.py"), str(seconds), *argv],
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              env=dict(os.environ, **env))
    finally:
        sb.forget()


def require_on_main_cli(a):
    """The require-on-main subcommand (phase-handoff §3): its flags checked, then specs_git_handoff.require_on_main,
    whose JSON it returns, the --path= value handed on normalised (posixpath.normpath) and as git spells it
    (session-branch.py's as_git). Before anything is read, each is
    a usage error: a --command outside /<name>; a --path= not given once, empty, absolute, or leaving SPECS_PATH; a
    --prefix outside specs-repo-git §2.2's eleven; --own-branch, which is retired, row B reading the branches the run's
    handoffs stood on from its record (phase-handoff §3.3); a --started or --ended that is no started stamp; a call with
    no --started where the session holds a record of --command, so a run that lost its stamp never reads its own record
    as no one's; two of --no-repair, --repair and --repair-declined; and a --repair call for a path the run's record
    holds in gate_repaired, whose repair the run has made (phase-handoff §3.3's *Row C's repair*, once per gated path)
    -- another path's is no usage error. With no session id it does not run (exit 2): row B and the open-run test need
    the run's record, so the run follows the reference by hand. A --started that names no record is no usage error: the
    gate runs as with none, and its line says so (phase-handoff §3.7's *A --started that names no record*).
    --misrooted-stdin: the notice that set misrooted outside the script, read from stdin and redacted whole, as end
    reads it."""
    state = _load_module("specs_git_state")
    if not state.COMMAND_RE.fullmatch(a.command):
        raise NotRun("usage: --command is /<name>, got %s" % a.command)
    norm = posixpath.normpath(a.path[0]) if len(a.path) == 1 and a.path[0] else ""
    if not norm or norm.startswith("/") or norm == ".." or norm.startswith("../") or "\0" in a.path[0]:
        raise NotRun("usage: require-on-main takes one --path=<path>, relative to SPECS_PATH and inside it")
    norm = sb.as_git(a.specs, [norm])[0]
    for prefix in a.prefix:
        if prefix not in PREFIXES:
            raise NotRun("usage: --prefix takes one of %s" % ", ".join(PREFIXES))
    if a.own_branch is not None:
        raise NotRun("usage: --own-branch is retired: row B reads the branches this run's handoffs stood on from its "
                     "record (workflows-core:phase-handoff §3.3), so make the call again without it")
    for stamp in ([a.started] if a.started is not None else []) + a.ended:
        if not state.STARTED_RE.fullmatch(stamp):
            raise NotRun("usage: --started and --ended take a started stamp start returned, got %s" % stamp)
    try:
        session = state.session_id()
    except state.NoSession:
        raise NotRun("no session id: run this entry point by hand from its reference")
    if a.started is None and state.mine(session, a.command):
        raise NotRun("usage: --started is required where this session holds a record of %s: pass the started field of "
                     "the JSON your run's start call printed; a run whose start ran by hand runs this gate by hand, "
                     "from workflows-core:phase-handoff §3" % a.command)
    if a.no_repair + a.repair + a.repair_declined > 1:
        raise NotRun("usage: --no-repair, --repair and --repair-declined are one choice; give one of them at most")
    held = (state.find(session, a.command, a.started)[1] or {}).get("gate_repaired") if a.started else None
    if a.repair and norm in (held or []):
        raise NotRun("usage: --repair: this run has made row C's repair of that path already, and makes it once for "
                     "each path (workflows-core:phase-handoff §3.3's *Row C's repair*)")
    notice = None
    if a.misrooted_stdin:
        notice = [line for line in redact_text(sys.stdin.buffer.read().decode("utf-8", "replace")).splitlines()
                  if line.strip()]  # redacted whole, so a credential a line break splits is stripped
    return _load_module("specs_git_handoff").require_on_main(
        _handoff_host(), a.specs, a.command, norm, a.prefix, a.started, a.no_repair, notice, a.ended,
        "repair" if a.repair else "declined" if a.repair_declined else None)


def branch_check_cli(a):
    """The branch-check subcommand (phase-handoff §6): its flags checked, then specs_git_handoff.branch_check, or, with
    --switch, branch_switch, whose JSON it returns. Before anything is read, each is a usage error: a --command outside
    /<name>; no --folder=, or one that is empty or holds a NUL; a --prefix outside specs-repo-git §2.2's eleven; a
    --started or --ended that is no started stamp; --switch without --prefix, beside --reuse-later, or naming no plugin
    branch of --prefix inside §3.2's safe class; and a call with no --started where the session holds a record of
    --command. With no session id it does not run (exit 2): the open-run test needs the run's record, so the run
    follows the reference by hand. A --started that names no record is no usage error: the check runs as with none,
    and its line says so (phase-handoff §6.3's *A --started that names no record*). --misrooted-stdin: the notice that
    set misrooted outside the script, read from stdin and redacted whole, as end reads it."""
    state = _load_module("specs_git_state")
    if not state.COMMAND_RE.fullmatch(a.command):
        raise NotRun("usage: --command is /<name>, got %s" % a.command)
    if not a.folder or any(not f or "\0" in f for f in a.folder):
        raise NotRun("usage: branch-check takes one --folder=<folder> or more, each absolute or relative to SPECS_PATH")
    if a.prefix is not None and a.prefix not in PREFIXES:
        raise NotRun("usage: --prefix takes one of %s" % ", ".join(PREFIXES))
    for stamp in ([a.started] if a.started is not None else []) + a.ended:
        if not state.STARTED_RE.fullmatch(stamp):
            raise NotRun("usage: --started and --ended take a started stamp start returned, got %s" % stamp)
    if a.switch is not None and (a.prefix is None or a.reuse_later
                                 or branch_key(a.switch, [])["prefix"] != a.prefix):
        raise NotRun("usage: --switch goes with --prefix and without --reuse-later, and takes a plugin branch of that "
                     "prefix inside specs-repo-git §3.2's safe class")
    try:
        session = state.session_id()
    except state.NoSession:
        raise NotRun("no session id: run this entry point by hand from its reference")
    if a.started is None and state.mine(session, a.command):
        raise NotRun("usage: --started is required where this session holds a record of %s: pass the started field of "
                     "the JSON your run's start call printed; a run whose start ran by hand runs this check by hand, "
                     "from workflows-core:phase-handoff §6" % a.command)
    notice = None
    if a.misrooted_stdin:
        notice = [line for line in redact_text(sys.stdin.buffer.read().decode("utf-8", "replace")).splitlines()
                  if line.strip()]  # redacted whole, so a credential a line break splits is stripped
    handoff = _load_module("specs_git_handoff")
    if a.switch is not None:
        return handoff.branch_switch(_handoff_host(), a.specs, a.command, a.folder, a.started, a.prefix, a.switch,
                                     notice, a.ended)
    return handoff.branch_check(_handoff_host(), a.specs, a.command, a.folder, a.started, a.prefix, a.reuse_later,
                                notice, a.ended)


def open_runs_cli(a):
    """The open-runs subcommand (phase-handoff §4.4's *A stop or a landing a caller words itself*): its flags checked,
    then specs_git_handoff.open_runs, whose JSON it returns. Before anything is read, each is a usage error: a --command
    outside /<name>; a --started that is no started stamp; and a call with no --started where the session holds a record
    of --command, which would read the run's own record as another's. With no session id it does not run (exit 2): the
    test needs the session's records, so the run makes it by hand."""
    state = _load_module("specs_git_state")
    if not state.COMMAND_RE.fullmatch(a.command):
        raise NotRun("usage: --command is /<name>, got %s" % a.command)
    if a.started is not None and not state.STARTED_RE.fullmatch(a.started):
        raise NotRun("usage: --started takes a started stamp start returned, got %s" % a.started)
    try:
        session = state.session_id()
    except state.NoSession:
        raise NotRun("no session id: make this read by hand, from workflows-core:phase-handoff §4.4")
    if a.started is None and state.mine(session, a.command):
        raise NotRun("usage: --started is required where this session holds a record of %s: pass the started field of "
                     "the JSON your run's start call printed; a run whose start ran by hand makes this read by hand, "
                     "from workflows-core:phase-handoff §4.4" % a.command)
    return _load_module("specs_git_handoff").open_runs(_handoff_host(), a.specs, a.command, a.started)


def ask_origin_cli(a):
    """The ask-origin subcommand (workflows-core:addressing §3's *A scan for an open branch asks first*): its flags
    checked, then specs_git_handoff.ask_origin, whose JSON it returns. Before anything is read, each is a usage error: a
    --command outside /<name>, no --prefix or one outside specs-repo-git §2.2's eleven, and a --started that is no
    started stamp. It needs no session id, as locate needs none."""
    state = _load_module("specs_git_state")
    if not state.COMMAND_RE.fullmatch(a.command):
        raise NotRun("usage: --command is /<name>, got %s" % a.command)
    if not a.prefix or any(p not in PREFIXES for p in a.prefix):
        raise NotRun("usage: ask-origin takes one --prefix or more, each one of %s" % ", ".join(PREFIXES))
    if a.started is not None and not state.STARTED_RE.fullmatch(a.started):
        raise NotRun("usage: --started takes a started stamp start returned, got %s" % a.started)
    notice = None
    if a.misrooted_stdin:
        notice = [line for line in redact_text(sys.stdin.buffer.read().decode("utf-8", "replace")).splitlines()
                  if line.strip()]  # redacted whole, so a credential a line break splits is stripped
    return _load_module("specs_git_handoff").ask_origin(_handoff_host(), a.specs, a.command, a.prefix, a.started, notice)


def ignored_cli(a):
    """The ignored subcommand (phase-handoff §4.4, *An ignored copy before a switch, a merge or a pull*): its paths --
    each --path=, then each NUL-terminated entry of each --paths-from file (_declared) -- each normalised
    (posixpath.normpath), then specs_git_handoff.ignored over them in the repository whose top level is --specs:
    {"ignored": {path: "<source>:<line>:<pattern>"}}, the paths a copy of which stands there, untracked, and an ignore
    rule hides. It reads no run's record and writes nothing, so it takes no --started and no misrooted flag: its callers
    apply theirs to what they do with its answer. No path, or one that is empty, absolute or leaves --specs, is a usage
    error."""
    paths = []
    for p in _declared(a.path, a.paths_from, root=a.specs):
        norm = posixpath.normpath(p)
        if norm.startswith("/") or norm == ".." or norm.startswith("../") or norm == "." or "\0" in p:
            raise NotRun("usage: ignored takes --path=<path> or --paths-from entries, each relative to --specs and "
                         "inside it")
        paths.append(norm)
    if not paths:
        raise NotRun("usage: ignored needs at least one --path=<path> or --paths-from entry")
    return {"ignored": _load_module("specs_git_handoff").ignored(_handoff_host(), a.specs, paths)}


def locate_cli(a):
    """The locate subcommand (workflows-core:addressing §3's *A not-found stop looks on the refs first*): its flags
    checked, then specs_git_handoff.locate, whose JSON it returns. Before anything is read, each is a usage error: a
    --command outside /<name>; neither of --key and --path=, or both; a --key addressing §1's grammar does not hold; a
    --path= that is empty, absolute or leaves SPECS_PATH, handed on normalised, or one beside a --kind; a --kind other than brd, prd or epic (the
    parser's); and a --started that is no started stamp. It needs neither a session id nor --started: it runs at a
    not-found stop, often before the run's start, and reads the record --started names only where it is given and a
    session id is set -- where it names none, a line opening its print says so (addressing §3's *What it reads*).
    --misrooted-stdin: the notice that set misrooted outside the script, read from stdin and redacted whole, as end
    reads it. --no-fetch: origin is not asked. --create: the run creates what is not found (addressing §3's *When a run may
    say that something is not there*)."""
    state = _load_module("specs_git_state")
    if not state.COMMAND_RE.fullmatch(a.command):
        raise NotRun("usage: --command is /<name>, got %s" % a.command)
    if (a.key is None) == (a.path is None):
        raise NotRun("usage: locate takes one of --key <K> and --path=<path>")
    if a.key is not None and not KEY_RE.fullmatch(a.key):
        raise NotRun("usage: --key takes a key workflows-core:addressing §1's grammar holds")
    path = posixpath.normpath(a.path) if a.path else None
    if a.path is not None and (path in (None, ".", "..") or path.startswith(("/", "../")) or "\0" in path or a.kind):
        raise NotRun("usage: --path=<path> is a file relative to SPECS_PATH and inside it, with no --kind")
    if a.started is not None and not state.STARTED_RE.fullmatch(a.started):
        raise NotRun("usage: --started takes a started stamp start returned, got %s" % a.started)
    notice = None
    if a.misrooted_stdin:
        notice = [line for line in redact_text(sys.stdin.buffer.read().decode("utf-8", "replace")).splitlines()
                  if line.strip()]  # redacted whole, so a credential a line break splits is stripped
    return _load_module("specs_git_handoff").locate(_handoff_host(), a.specs, a.command, a.key, a.kind,
                                                     not a.no_fetch, a.started, notice, path, a.create)


def _one_line(value, limit=200):
    """Whether <value>, a label, a reason or a title a handoff call takes, is one printable line: not empty, at most
    <limit> characters (no limit where None), no space at either end, and holding no character that keeps a path from
    being addressing §3's printable value."""
    lines = _load_module("specs_git_lines")
    return (bool(value) and (limit is None or len(value) <= limit) and value.strip() == value
            and not any(lines._unprintable(c) for c in value))


def handoff_cli(a):
    """The handoff subcommand (phase-handoff §4.3, §2): its flags checked, then specs_git_handoff.handoff_prepare,
    handoff_answer, handoff_act or handoff_pr, whose JSON it returns. Before anything is read, each is a usage error: no
    prepare, answer, act or pr; a --command outside /<name>; a --started, or act's --ended, that is no started stamp; a --label that is not
    one printable line of at most 200 characters; for prepare and act, a --prefix outside specs-repo-git §2.2's eleven,
    a --folder= not given exactly once beside no --keyless, or empty, holding a NUL, or lying outside SPECS_PATH where
    it is set, a --keyless with a --folder= or with any --prefix but kb, and a --recorded-branch outside specs-repo-git
    §3.2's safe class or the eleven prefixes, so a call built wrong fails at the consent
    step, before the user is asked; for prepare, a --not-offered reason or --words that are not one printable line, --said without
    --words or beside --not-offered, and a --later
    or --ended, which its parser refuses (prepare asks nothing about another open run and defers nothing; answer takes
    --later); for act, a --recorded-branch without --effect-started (phase-handoff §2.2 tests the branch an earlier
    session recorded only where the caller found the effect guarding the handoff started), no declared path (--path= or
    a --paths-from entry), a --message-file that names no file; for both, a --paths-from or --inputs-from file that cannot be read -- the
    call built wrong, made again once the file is written, never a by-hand handoff beside a recorded answer 1; for
    answer, no declared path (--path= or a --paths-from entry, the handoff's deliverable paths, which its Declined by
    the user line -- or end's, for a decline it recorded under --later and no call recorded again -- and end's line
    for an answer 1 it did not close and act never acted on name), a --paths-from file
    that cannot be read, as on act, and a --not-run beside any --option but 1, beside --later, or that is not one
    printable line; for pr, an empty --specs (git -C "" would read the working directory's repository), a --branch
    outside §3.2's safe class or the eleven prefixes, a --title that is not one
    printable line, and a --body-file that names no file; and a call with no --started where the session holds a
    record of --command. With no session id it does not run (exit 2), and with no record of the run -- --started naming none in the
    session, or none given where the session holds no record of --command -- it does not run either (exit 2, R-C): the
    run follows the reference by hand. For answer, the label no prepare call recorded is a usage error too
    (handoff_answer); for act, a label whose entry holds no answer 1 (handoff_act, phase-handoff §1 rule 7), past which
    check every failure before its move is an outcome, its Gate failed row, never an exit 2 (R-AC); for pr, a
    --branch or --mode the record's entry for the label does not name (handoff_pr, phase-handoff §2.6).
    --misrooted-stdin (prepare, act, pr): the notice that set misrooted outside the script, read from stdin and redacted
    whole, as end reads it. answer takes none and makes no environment comparison: it reads no repository and writes
    the run's record alone, so misrooted changes nothing it does (phase-handoff §4.3's *Where the script records the
    answer*). --later (answer): a handoff whose execution comes phases after its consent, marked later in its entry.
    --not-run (answer):
    the reason that closes an answer 1 the run will not act on. A usage error never echoes a label, a reason or a path
    the caller composed."""
    state = _load_module("specs_git_state")
    if a.handoff_cmd not in ("prepare", "answer", "act", "pr"):
        raise NotRun("usage: handoff takes prepare, answer, act or pr")
    if not state.COMMAND_RE.fullmatch(a.command):
        raise NotRun("usage: --command is /<name>, got %s" % a.command)
    for stamp in ([a.started] if a.started is not None else []) + list(getattr(a, "ended", []) or []):
        if not state.STARTED_RE.fullmatch(stamp):
            raise NotRun("usage: --started and --ended take a started stamp start returned, got %s" % stamp)
    if a.label is not None and not _one_line(a.label):
        raise NotRun("usage: --label takes one printable line of at most 200 characters, no space at either end")
    folder, declared, inputs = None, [], []
    if a.handoff_cmd in ("prepare", "act"):
        if a.prefix not in PREFIXES:
            raise NotRun("usage: --prefix takes one of %s" % ", ".join(PREFIXES))
        if a.keyless is not None:
            if a.folder or a.prefix != "kb":
                raise NotRun("usage: --keyless goes with --prefix kb and no --folder= (workflows-core:phase-handoff "
                             "§2.2's keyless form)")
        else:
            if len(a.folder) != 1 or not a.folder[0] or "\0" in a.folder[0]:
                raise NotRun("usage: handoff %s takes one --folder=<folder>, absolute or relative to SPECS_PATH, "
                             "or --keyless harvest|promote" % a.handoff_cmd)
            folder = a.folder[0]
            handoff = _load_module("specs_git_handoff")
            if a.specs and handoff._bc_rel(sb, a.specs, folder) is None:
                raise NotRun("usage: --folder= lies outside SPECS_PATH")
        if a.recorded_branch is not None and not branch_key(a.recorded_branch, [])["plugin_branch"]:
            raise NotRun("usage: --recorded-branch takes a plugin branch inside specs-repo-git §3.2's safe class")
        if a.handoff_cmd == "prepare" and a.not_offered is not None and not _one_line(a.not_offered):
            raise NotRun("usage: --not-offered takes one printable line of at most 200 characters, no space at either "
                         "end")
        if a.handoff_cmd == "prepare" and (a.said is None) != (a.words is None) or a.handoff_cmd == "prepare" and a.said and a.not_offered is not None:
            raise NotRun("usage: --said and --words go together, and without --not-offered: what the user has said of this handoff, "
                         "and their own words for it (workflows-core:phase-handoff §4.3)")
        if a.handoff_cmd == "prepare" and a.words is not None and not _one_line(a.words):
            raise NotRun("usage: --words takes one printable line of at most 200 characters, no space at either end")
        try:  # a file the call names that cannot be read is the call built wrong, never a by-hand handoff
            declared = _declared(a.path, a.paths_from, root=a.specs)
            inputs = _declared([], [a.inputs_from]) if a.inputs_from else []
        except NotRun as e:
            raise NotRun("usage: handoff %s: a --paths-from or --inputs-from file cannot be read (%s); write it "
                         "again and make the call again" % (a.handoff_cmd, str(e).rsplit(": ", 1)[-1]))
        if a.handoff_cmd == "act":
            if a.recorded_branch is not None and not a.effect_started:
                raise NotRun("usage: --recorded-branch goes with --effect-started: the branch an earlier session "
                             "recorded is tested first only where the effect guarding this handoff was found started "
                             "(workflows-core:phase-handoff §2.2)")
            if not os.path.isfile(a.message_file):
                raise NotRun("usage: --message-file names no file: handoff act takes the file the run wrote its "
                             "commit message into")
            if a.body_file is not None and not os.path.isfile(a.body_file):
                raise NotRun("usage: --body-file names no file: handoff act takes the file the run wrote the merge "
                             "request's body into (workflows-core:phase-handoff §2.6.2)")
            if a.secret == "commit" and a.answers is None:
                raise NotRun("usage: --secret=commit goes with the --answers= of the question it answers: run the call the "
                             "question's JSON gives, as it stands")
            if a.answers is not None and not _load_module("specs_git_handoff").answers_named(a.answers):
                raise NotRun("usage: --answers takes what the question's JSON gives: run its call as it stands")
            if not declared:
                raise NotRun("usage: handoff act needs at least one declared path, --path=<path> or a --paths-from "
                             "entry (workflows-core:phase-handoff §2.9)")
    if a.handoff_cmd == "answer":
        if a.not_run is not None and (a.option != "1" or a.later or not _one_line(a.not_run, None)):
            raise NotRun("usage: --not-run goes with --option 1 and without --later, and takes one printable line, no "
                         "space at either end: the reason the run's text names to close an answer 1 it will not act on "
                         "(workflows-core:phase-handoff §4.3's *Where the script records the answer*)")
        try:  # a file the call names that cannot be read is the call built wrong, as on act
            declared = _declared(a.path, a.paths_from)
        except NotRun as e:  # answer's
            raise NotRun("usage: handoff answer: a --paths-from file cannot be read (%s); write it again and make the "
                         "call again" % str(e).rsplit(": ", 1)[-1])
        if not declared:
            raise NotRun("usage: handoff answer needs at least one declared path, --path=<path> or a --paths-from "
                         "entry: the handoff's deliverable_paths and deliverable_paths_file (workflows-core:phase-handoff "
                         "§4.3's *Where the script records the answer*)")
    if a.handoff_cmd == "pr":
        if not a.specs:
            raise NotRun("usage: handoff pr needs --specs, the repository handoff act ran in")
        if not branch_key(a.branch, [])["plugin_branch"]:
            raise NotRun("usage: --branch takes a plugin branch inside specs-repo-git §3.2's safe class")
        if not _one_line(a.title, None):
            raise NotRun("usage: --title takes one printable line, no space at either end")
        if not os.path.isfile(a.body_file):
            raise NotRun("usage: --body-file names no file: handoff pr takes the file the run wrote the pull "
                         "request's body into (workflows-core:phase-handoff §2.7)")
    try:
        session = state.session_id()
    except state.NoSession:
        raise NotRun("no session id: run this entry point by hand from its reference")
    if a.started is None and state.mine(session, a.command):
        raise NotRun("usage: --started is required where this session holds a record of %s: pass the started field of "
                     "the JSON your run's start call printed; a run whose start ran by hand runs its handoff by hand, "
                     "from workflows-core:phase-handoff §4.3 and §2" % a.command)
    if a.started is None or state.find(session, a.command, a.started)[1] is None:
        raise NotRun("no record of this run: %s, so run this handoff by hand from workflows-core:phase-handoff §4.3 "
                     "and §2" % ("--started names none in this session" if a.started is not None
                                 else "this session holds none of %s" % a.command))
    handoff = _load_module("specs_git_handoff")
    if a.handoff_cmd == "answer":
        return handoff.handoff_answer(_handoff_host(), a.specs, a.command, a.started, a.label, int(a.option), declared,
                                      a.later, a.not_run)
    notice = None
    if a.misrooted_stdin:
        notice = [line for line in redact_text(sys.stdin.buffer.read().decode("utf-8", "replace")).splitlines()
                  if line.strip()]  # redacted whole, so a credential a line break splits is stripped
    if a.handoff_cmd == "pr":
        return handoff.handoff_pr(_handoff_host(), a.specs, a.command, a.started, a.branch, a.mode, a.title,
                                  os.path.abspath(a.body_file), a.label, notice)
    if a.handoff_cmd == "act":
        given = {"path": list(a.path), "paths_from": [os.path.abspath(f) for f in a.paths_from],
                 "inputs_from": os.path.abspath(a.inputs_from) if a.inputs_from else None,
                 "message_file": os.path.abspath(a.message_file),
                 "body_file": os.path.abspath(a.body_file) if a.body_file else None}
        return handoff.handoff_act(_handoff_host(), a.specs, a.command, a.started, a.prefix, folder, a.keyless,
                                   a.label, a.recorded_branch, a.effect_started, declared, inputs, given, notice,
                                   a.ended, a.secret, a.answers)
    return handoff.handoff_prepare(_handoff_host(), a.specs, a.command, a.started, a.cls, a.prefix, folder, a.keyless,
                                   a.label, a.not_offered, notice, a.recorded_branch, declared, inputs, a.said, a.words)


def tail_cli(a):
    """The tail subcommand (TAIL-G1): <call>'s input read -- --input's file, or stdin for -, one JSON object in UTF-8,
    {} where --input is not given -- and handed with this script's host to specs_git_tail.member, whose JSON it
    returns, or, for look and finish, a run's end in two calls, to specs_git_finish. An input that cannot be read, is not UTF-8 or is not JSON is a usage error, before anything is written."""
    tail = _load_module("specs_git_tail")
    data = {}
    if a.input is not None:
        try:
            if a.input == "-":
                raw = sys.stdin.buffer.read()
            else:
                with open(a.input, "rb") as fh:
                    raw = fh.read()
        except OSError as e:
            raise NotRun("usage: --input could not be read: %s" % " ".join(str(e).split()))
        try:
            data = json.loads(raw.decode("utf-8"))
        except ValueError as e:  # UnicodeDecodeError among them
            raise NotRun("usage: --input is not one JSON object in UTF-8: %s" % " ".join(str(e).split()))
    if a.call in ("look", "finish"):
        both = getattr(_load_module("specs_git_finish"), a.call)
        return both(_tail_host(), tail, _load_module("resume_pointers"), a.specs, a.command, a.started, data)
    return tail.member(_tail_host(), a.call, a.specs, a.command, a.started, data)


class Parser(argparse.ArgumentParser):
    """A usage error is one "not run" line, as every exit 2 is."""

    def error(self, message):
        print("specs-git: not run (usage: %s)" % message, file=sys.stderr)
        sys.exit(2)


def main():
    ap = Parser(description="The deterministic git primitives of specs-repo-git and phase-handoff.")
    ap.add_argument("--specs", help="the specs repository's top level; for specs-root-check, start, end, tail, "
                                    "require-on-main, branch-check, open-runs, ask-origin, locate and handoff, SPECS_PATH as set, "
                                    "empty where it is unset")
    ap.add_argument("--selftest", action="store_true", help="run the selftest, which the repository keeps under scripts/selftests, and exit")
    ap.add_argument("--group", action="append", metavar="NAME", help="with --selftest: run only this group; repeatable")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("status")
    p = sub.add_parser("branch-merged")
    p.add_argument("--ref", required=True)
    p.add_argument("--default-ref", required=True)
    p = sub.add_parser("branch-key")
    p.add_argument("--branch", required=True)
    p.add_argument("--key", action="append", default=[])
    p = sub.add_parser("push-scope")
    p.add_argument("--branch", required=True)
    p.add_argument("--session-default-ref")
    p = sub.add_parser("owner-repo")
    p.add_argument("--repo", required=True)
    p.add_argument("--no-alias", action="store_true")
    p = sub.add_parser("redact-url")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--text", action="store_true")
    g.add_argument("--session-file")
    g.add_argument("--profile-file")
    g.add_argument("--env-line-of", metavar="COMMAND")
    p.add_argument("--undo", action="store_true")
    p.add_argument("--started")
    p = sub.add_parser("mode")
    p.add_argument("--default", required=True)
    p = sub.add_parser("declined")
    p.add_argument("--command", required=True)
    p.add_argument("--path", action="append", default=[])
    p.add_argument("--paths-from", action="append", default=[])
    p.add_argument("--started")
    for name in ("handoff-stage", "handoff-commit", "handoff-diff"):
        p = sub.add_parser(name)
        p.add_argument("--path", action="append", default=[])
        p.add_argument("--paths-from", action="append", default=[])
        if name == "handoff-commit":
            p.add_argument("--message-file", required=True)
        if name == "handoff-diff":
            p.add_argument("--base", required=True)
            p.add_argument("--fork", action="store_true")
    sub.add_parser("specs-root-check")
    p = sub.add_parser("end")
    p.add_argument("--command", required=True)
    p.add_argument("--commit-key")
    p.add_argument("--register-rebuild")
    p.add_argument("--no-preflight", action="store_true")
    p.add_argument("--misrooted-stdin", action="store_true")
    p.add_argument("--superseded", action="store_true")
    p.add_argument("--session-branch-created")
    p.add_argument("--declined", action="append", default=[])
    p.add_argument("--declined-from", action="append", default=[])
    p.add_argument("--resume", action="store_true")
    p.add_argument("--started")
    p.add_argument("--profile")
    p = sub.add_parser("start")
    p.add_argument("--command", required=True)
    p.add_argument("--key", action="append", default=[])
    p.add_argument("--commit-key")
    p.add_argument("--register-rebuild")
    p.add_argument("--rerun", action="store_true")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--budget", type=float, default=DEFAULT_BUDGET)
    p.add_argument("--started")
    p.add_argument("--ended", action="append", default=[])
    p = sub.add_parser("replay")
    p.add_argument("--for", dest="for_", required=True, choices=("start", "end"))
    p.add_argument("--command", required=True)
    p.add_argument("--branch", required=True)
    p.add_argument("--set-upstream", action="store_true")
    p.add_argument("--timed-out", action="store_true")
    p.add_argument("--started")
    p = sub.add_parser("land")
    p.add_argument("--branch")
    p.add_argument("--default-ref", required=True)
    p.add_argument("--command")
    p.add_argument("--commit-key")
    p.add_argument("--snapshot")
    p.add_argument("--register-rebuild")
    p.add_argument("--here", action="store_true")
    p.add_argument("--retry-held", action="store_true")
    p.add_argument("--drop-held")
    p = sub.add_parser("drop-ahead")
    p.add_argument("--default", required=True)
    p.add_argument("--branch", required=True)
    sub.add_parser("snapshot")
    sub.add_parser("look-through")
    p = sub.add_parser("require-on-main")
    p.add_argument("--command", required=True)
    p.add_argument("--started")
    p.add_argument("--path", action="append", default=[])
    p.add_argument("--prefix", action="append", default=[])
    p.add_argument("--own-branch", help=argparse.SUPPRESS)  # retired (R3): a usage error, require_on_main_cli
    p.add_argument("--no-repair", action="store_true")
    p.add_argument("--repair", action="store_true")
    p.add_argument("--repair-declined", action="store_true")
    p.add_argument("--misrooted-stdin", action="store_true")
    p.add_argument("--ended", action="append", default=[])
    p = sub.add_parser("branch-check")
    p.add_argument("--command", required=True)
    p.add_argument("--started")
    p.add_argument("--folder", action="append", default=[])
    p.add_argument("--prefix")
    p.add_argument("--reuse-later", action="store_true")
    p.add_argument("--switch")
    p.add_argument("--misrooted-stdin", action="store_true")
    p.add_argument("--ended", action="append", default=[])
    p = sub.add_parser("open-runs")
    p.add_argument("--command", required=True)
    p.add_argument("--started")
    p = sub.add_parser("ask-origin")
    p.add_argument("--command", required=True)
    p.add_argument("--prefix", action="append", default=[])
    p.add_argument("--started")
    p.add_argument("--misrooted-stdin", action="store_true")
    p = sub.add_parser("ignored")
    p.add_argument("--path", action="append", default=[])
    p.add_argument("--paths-from", action="append", default=[])
    p = sub.add_parser("locate")
    p.add_argument("--command", required=True)
    p.add_argument("--key")
    p.add_argument("--path")
    p.add_argument("--create", action="store_true")
    p.add_argument("--kind", choices=("brd", "prd", "epic"))
    p.add_argument("--started")
    p.add_argument("--no-fetch", action="store_true")
    p.add_argument("--misrooted-stdin", action="store_true")
    p = sub.add_parser("handoff")
    hsub = p.add_subparsers(dest="handoff_cmd")
    q = hsub.add_parser("prepare")
    q.add_argument("--command", required=True)
    q.add_argument("--started")
    q.add_argument("--class", dest="cls", required=True, choices=("gated-stopping", "gated-fallback", "advisory",
                                                                 "unread"))
    q.add_argument("--prefix", required=True)
    q.add_argument("--folder", action="append", default=[])
    q.add_argument("--keyless", choices=("harvest", "promote"))
    q.add_argument("--label")
    q.add_argument("--recorded-branch")
    q.add_argument("--path", action="append", default=[])
    q.add_argument("--paths-from", action="append", default=[])
    q.add_argument("--inputs-from")
    q.add_argument("--not-offered")
    q.add_argument("--said", choices=("push", "commit", "files", "cancel"))
    q.add_argument("--words")
    q.add_argument("--misrooted-stdin", action="store_true")
    q = hsub.add_parser("answer")
    q.add_argument("--command", required=True)
    q.add_argument("--started")
    q.add_argument("--label")
    q.add_argument("--option", required=True, choices=("1", "2", "3"))
    q.add_argument("--path", action="append", default=[])
    q.add_argument("--paths-from", action="append", default=[])
    q.add_argument("--later", action="store_true")
    q.add_argument("--not-run")
    q = hsub.add_parser("act")
    q.add_argument("--command", required=True)
    q.add_argument("--started")
    q.add_argument("--prefix", required=True)
    q.add_argument("--folder", action="append", default=[])
    q.add_argument("--keyless", choices=("harvest", "promote"))
    q.add_argument("--label")
    q.add_argument("--recorded-branch")
    q.add_argument("--effect-started", action="store_true")
    q.add_argument("--path", action="append", default=[])
    q.add_argument("--paths-from", action="append", default=[])
    q.add_argument("--inputs-from")
    q.add_argument("--message-file", required=True)
    q.add_argument("--body-file")
    q.add_argument("--misrooted-stdin", action="store_true")
    q.add_argument("--ended", action="append", default=[])
    q.add_argument("--secret", choices=("commit", "stop", "look"))
    q.add_argument("--answers")
    q = hsub.add_parser("pr")
    q.add_argument("--command", required=True)
    q.add_argument("--started")
    q.add_argument("--branch", required=True)
    q.add_argument("--mode", required=True, choices=("new", "earlier", "reused"))
    q.add_argument("--title", required=True)
    q.add_argument("--body-file", required=True)
    q.add_argument("--label")
    q.add_argument("--misrooted-stdin", action="store_true")
    p = sub.add_parser("tail")
    p.add_argument("call")
    p.add_argument("--command", required=True)
    p.add_argument("--started")
    p.add_argument("--input")
    a = ap.parse_args()
    try:  # a path comes back as git's -z record gave it, a byte that is no UTF-8 included
        sys.stdout.reconfigure(encoding="utf-8", errors="surrogateescape")
    except AttributeError:
        pass
    if a.group and not a.selftest:
        ap.error("--group needs --selftest")
    if a.selftest:
        return _run_selftest(a.group)
    if not a.cmd:
        print("specs-git: not run (a subcommand is required)", file=sys.stderr)
        return 2
    try:
        if a.cmd == "owner-repo":
            print(json.dumps(owner_repo_of(a.repo, not a.no_alias), indent=2, ensure_ascii=False))
            return 0
        if a.cmd == "redact-url":
            if a.started is not None and a.env_line_of is None:
                raise NotRun("usage: --started goes with --env-line-of")
            return redact_url_cli(a)
        if a.cmd == "declined":
            print(json.dumps(declined(a.command, _declared(a.path, a.paths_from), a.started), indent=2,
                             ensure_ascii=False))
            return 0
        if a.cmd == "specs-root-check":  # the --specs exception: SPECS_PATH as set, never checked first
            if a.specs is None:
                raise NotRun("usage: specs-root-check needs --specs, empty where SPECS_PATH is unset")
            print(json.dumps(specs_root_check(a.specs), indent=2, ensure_ascii=False))
            return 0
        if a.cmd == "start":  # the --specs exception, as specs-root-check's
            if a.specs is None:
                raise NotRun("usage: start needs --specs, empty where SPECS_PATH is unset")
            print(json.dumps(named_at_last(a, asked_once(a, lambda: submodules_named_after(a.specs, lambda: start(
                a.specs, a.command, a.key, a.commit_key, a.register_rebuild, a.rerun, a.resume, a.budget, a.started,
                a.ended)))), indent=2, ensure_ascii=False))
            return 0
        if a.cmd == "end":  # the --specs exception, as specs-root-check's
            if a.specs is None:
                raise NotRun("usage: end needs --specs, empty where SPECS_PATH is unset")
            notice = None
            if a.misrooted_stdin:
                notice = [line for line in redact_text(sys.stdin.buffer.read().decode("utf-8", "replace")).splitlines()
                          if line.strip()]  # redacted whole, so a credential a line break splits is stripped
            unread = []
            declined_paths = _declared(a.declined, a.declined_from, unread)
            print(json.dumps(asked_once(a, lambda: submodules_named_after(a.specs, lambda: end(
                a.specs, a.command, a.commit_key, a.register_rebuild, a.no_preflight, notice, a.session_branch_created,
                declined_paths, a.resume, a.started, a.superseded, unread, a.profile))), indent=2, ensure_ascii=False))
            return 0
        if a.cmd == "require-on-main":  # the --specs exception, as start's: SPECS_PATH as set, row H where no repository
            if a.specs is None:
                raise NotRun("usage: require-on-main needs --specs, empty where SPECS_PATH is unset")
            print(json.dumps(asked_once(a, lambda: submodules_named_after(a.specs, lambda: require_on_main_cli(a))), indent=2, ensure_ascii=False))
            return 0
        if a.cmd == "branch-check":  # the --specs exception, as require-on-main's: SPECS_PATH as set
            if a.specs is None:
                raise NotRun("usage: branch-check needs --specs, empty where SPECS_PATH is unset")
            print(json.dumps(asked_once(a, lambda: submodules_named_after(a.specs, lambda: branch_check_cli(a))), indent=2, ensure_ascii=False))
            return 0
        if a.cmd == "open-runs":  # the --specs exception, as branch-check's: SPECS_PATH as set
            if a.specs is None:
                raise NotRun("usage: open-runs needs --specs, empty where SPECS_PATH is unset")
            print(json.dumps(open_runs_cli(a), indent=2, ensure_ascii=False))
            return 0
        if a.cmd == "ask-origin":  # the --specs exception, as branch-check's: SPECS_PATH as set
            if a.specs is None:
                raise NotRun("usage: ask-origin needs --specs, empty where SPECS_PATH is unset")
            print(json.dumps(asked_once(a, lambda: ask_origin_cli(a)), indent=2, ensure_ascii=False))
            return 0
        if a.cmd == "locate":  # the --specs exception, as branch-check's: SPECS_PATH as set
            if a.specs is None:
                raise NotRun("usage: locate needs --specs, empty where SPECS_PATH is unset")
            print(json.dumps(asked_once(a, lambda: submodules_named_after(a.specs, lambda: locate_cli(a))), indent=2, ensure_ascii=False))
            return 0
        if a.cmd == "handoff":  # the --specs exception, as branch-check's: SPECS_PATH as set
            if a.specs is None:
                raise NotRun("usage: handoff needs --specs, empty where SPECS_PATH is unset")
            print(json.dumps(asked_once(a, lambda: submodules_named_after(a.specs, lambda: handoff_cli(a))), indent=2, ensure_ascii=False))
            return 0
        if a.cmd == "tail":  # the --specs exception, as start's and end's
            if a.specs is None:
                raise NotRun("usage: tail needs --specs, empty where SPECS_PATH is unset")
            print(json.dumps(tail_cli(a), indent=2, ensure_ascii=False))
            return 0
        if not a.specs:
            raise NotRun("--specs is required")
        top = sb.text(sb.git(a.specs, "rev-parse", "--show-toplevel"))
        # branch-merged reads refs and branch-key no repository at all, so both run where
        # $SPECS_PATH sits below the top level: specs-repo-git §3.5 classifies under misrooted.
        if a.cmd not in ("branch-merged", "branch-key") and not sb.same_folder(top, a.specs):
            raise NotRun("%s is not its repository's top level (%s)" % (a.specs, top))
        if a.cmd == "drop-ahead":  # run by a person, who reads sentences
            got = submodules_named_after(a.specs, lambda: drop_ahead(a.specs, a.default, a.branch))
            print("\n".join(got["print"]))
            return got["exit"]
        result = dispatch(a)
    except (NotRun, OSError) as e:
        return _not_run(str(e))
    except Exception as e:  # anything unexpected is "not run" on one line, never a traceback
        st = _LOADED.get("specs_git_state")
        if st is not None and isinstance(e, st.NoSession):
            return _not_run(str(e))
        return _not_run("%s: %s" % (type(e).__name__, e))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


def _not_run(why):
    """The not-run line on stderr, and beneath it looked_lines' own, since the files that a call had taken something out of by then
    differ from what the run wrote, and no later call finds that anew; exit 2."""
    print("specs-git: not run (%s)" % " ".join(why.split()), file=sys.stderr)
    with contextlib.suppress(Exception):
        print("".join(x + "\n" for x in looked_lines()), end="", file=sys.stderr)
    return 2


def dispatch(a):
    if a.cmd == "status":
        return status(a.specs)
    if a.cmd == "branch-merged":
        return branch_merged(a.specs, a.ref, a.default_ref)
    if a.cmd == "branch-key":
        return branch_key(a.branch, a.key)
    if a.cmd == "push-scope":
        return push_scope(a.specs, a.branch, a.session_default_ref)
    if a.cmd == "mode":
        return sb.mode(a.specs, a.default)
    if a.cmd == "replay":
        return asked_once(a, lambda: submodules_named_after(a.specs, lambda: replay(
            a.specs, a.for_, a.command, a.branch, a.set_upstream, a.timed_out, a.started)))
    if a.cmd == "land":
        return land_cli(a)
    if a.cmd == "snapshot":
        return snapshot(a.specs)
    if a.cmd == "look-through":  # §2.1 step 3's look, for a run that commits by hand
        look = sb.Look(a.specs, status(a.specs)["artifact"], [sb.rev(a.specs, "HEAD")])
        return {"held": look.through(alone=True), "looked": looked_lines()}
    if a.cmd == "handoff-stage":
        return handoff_stage(a.specs, _declared(a.path, a.paths_from, root=a.specs))
    if a.cmd == "handoff-commit":
        return handoff_commit(a.specs, _declared(a.path, a.paths_from, root=a.specs), a.message_file)
    if a.cmd == "handoff-diff":
        return handoff_diff(a.specs, _declared(a.path, a.paths_from), a.base, a.fork)
    if a.cmd == "ignored":
        return ignored_cli(a)
    raise NotRun("unknown subcommand %s" % a.cmd)


def _run_selftest(groups):
    """The selftest, which lives outside the plugin (SELFTEST_FILE): executed in this module's namespace, since
    its tests reach this script through globals() and __file__; groups, from --group, is None for every group or
    the names of the groups to run. Exit 2 where the file is not there to run, cannot be read, or rebinds a name this
    module already held, since the script's own code would then meet the file's object under that name."""
    path = os.path.normpath(SELFTEST_FILE)
    try:
        with open(path, encoding="utf-8") as fh:
            source = fh.read()
    except (FileNotFoundError, NotADirectoryError):
        print("specs-git: not run (the selftest is not shipped with the plugin; run it from the repository: "
              "%s is not there)" % path, file=sys.stderr)
        return 2
    except OSError as e:
        print("specs-git: not run (the selftest could not be read: %s: %s)" % (path, e.strerror), file=sys.stderr)
        return 2
    scope = globals()
    before = dict(scope)
    exec(compile(source, path, "exec"), scope)
    rebound = sorted(name for name, value in before.items() if scope.get(name, value) is not value)
    if rebound:
        print("specs-git: not run (the selftest file redefines a name of the script: %s)" % ", ".join(rebound),
              file=sys.stderr)
        return 2
    return scope["selftest"](groups)


if __name__ == "__main__":
    sys.exit(main())
