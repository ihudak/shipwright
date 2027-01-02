#!/usr/bin/env python3
"""run-state.py -- /implement's run-state file: create, resume or peek at it, open a phase, set,
append, persist, read, remove.

The file is `$(git rev-parse --git-path dev-workflows/implement-run.json)` in the code repository
the run works in: per worktree, inside the git directory, never staged. `/implement` Phase 1.4
creates it and every later phase opens with `open`; commands/implement.md says what each key holds
and where it is written. Run every call from the working directory (or pass --repo <dir>). One
`/implement` run per worktree at a time is the precondition; the lock below serialises one run's own
calls, never two runs, and the session guard below stops a run that another has taken over. Beside
the file, in the same directory, are the durable directory, `implement-run.d/`, which holds the
copies `persist` makes, and the tombstone, `implement-run.done`, which `remove` leaves.

The session is the environment's CLAUDE_CODE_SESSION_ID, null where it is unset or empty. `init`
writes `session` and `started`, `init --resume` writes `session`, nothing else touches `session`, and
every call that changes the file stamps `updated`; both times are UTC YYYY-MM-DDTHH:MM:SSZ. The
session guard: `open`, `set`, `append`, `persist`, `remove` and `init --recover` exit 9, nothing
written, where the file's `session` and the caller's are both non-null and differ. `read`, `peek`,
plain `init` and `init --resume` are not guarded. `session`, `started`, `updated`, `durable` and
`tree.snapshot` are the script's own: `set`, `append` and `init` refuse each with exit 3,
`tree.snapshot` also as a member of an object given for `tree`.

  run-state.py init [--recover]      a JSON object on stdin, merged over KEYS' defaults: every key or
                                     member it omits takes the default KEYS gives it, and it may hold
                                     no key or member KEYS lacks, nor one of the wrong type, nor one
                                     of the script's own -- all checked before anything is moved; it
                                     writes `format` 2. A file already there is moved
                                     aside, as implement-run.json.stale-<UTC stamp>, none of it carried
                                     into the new file -- plain init never reads it, and --recover
                                     only for its `session` -- after any
                                     older such file is removed, so at most one is kept; the move is
                                     printed. Plain init first deletes the durable directory, printed
                                     `removed: <it>` where there was one, and the tombstone, so a
                                     failure there leaves the file where it was; and it
                                     appends to `assumptions` that a file an earlier run left was not
                                     resumed and was moved aside, saying its durable copies were
                                     deleted where the directory held any. Under --recover the
                                     directory and the tombstone stay, `durable` starts empty, and the
                                     line appended names the file as this run's own, written again,
                                     and says whether one was moved aside; --recover exits 9 where the
                                     tombstone's session and the caller's are both non-null and differ.
  run-state.py init --resume         take over in place the file an earlier run left, never moving it:
                                     exit 1 with no file, 5 where it does not parse, 8 where its
                                     format is not 2 -- the file checked before stdin is read, so a
                                     missing file exits 1 whatever stdin holds. Stdin is a JSON object holding only specs_git,
                                     specs_merged_branch, lineage, routing, coding_model, run_flags,
                                     inputs_read and report.notices -- any other key, or a value of
                                     the wrong type, exits 3, nothing written: inputs_read's and
                                     report.notices' values are appended to the file's lists, and the
                                     others written as set writes them -- `routing`, an object, merged
                                     over the file's own members. Then each path location --
                                     every `files` member, each `step_groups` report, each `reviews`
                                     diff and return file, each `patches` path, and
                                     `lineage.check_file` (never `tree.snapshot`, which names its own
                                     copy) -- is, the first that applies: left, where a file is at
                                     its path; repointed to the copy, where `durable[<its key path>]`
                                     has `of` naming its path (compared as absolute paths) and that
                                     copy is a file -- the original deleted, once, where something not
                                     a directory is left at its name and the name begins `dw-impl-` --
                                     printed `repointed:`;
                                     else set to null, printed `cleared:`. No other location is
                                     touched. It appends `Resumed at <phase> step <step> after session
                                     <id> stopped at <updated>` to `assumptions` (` step <step>` left
                                     out where `step` is null, a null session or time as `unknown`),
                                     and writes `session`.
  run-state.py peek                  print the file, changing, moving and locking nothing: exit 1 with
                                     no file, 5 where it does not parse, 8 where its format is not 2,
                                     printing nothing. Where the file holds
                                     `run_environment.specs_origin` with a part redact_url strips --
                                     an earlier release's record of origin's URL, user part and all
                                     -- it also prints CREDENTIAL_LINE, naming the file, on stderr.
  run-state.py open <phase>          set `phase`, reset `step` to null, and print the file.
  run-state.py read [<key>]          print the file, or one key, changing nothing.

  What peek, open and read print is redacted: `run_environment.specs_origin`, origin's URL, through
  redact_url, and every other string through strip_userinfo, which strips the userinfo of a URL's
  authority -- through the last @ before the first / after its :// -- and keeps an @ in a URL's
  path. Every write stores `run_environment.specs_origin` as redact_url gives it.
  --from <file>                      for init, init --recover, init --resume, set and append: the JSON
                                     object is read from that file in place of stdin, and set and
                                     append then take no pairs. `/implement` writes the file with the
                                     Write tool, so no text of it is typed into a command. A file that
                                     cannot be read exits 2, nothing written.
  run-state.py redact-text           stdin, as one text, printed through redact_text -- git's output,
                                     which can quote origin's URL with a credential in it -- bytes
                                     that are no UTF-8 coming back as they came; it reads no file and
                                     needs no repository. dev-workflows:code-handoff runs a push
                                     through it, since this plugin cannot reach workflows-core's
                                     specs-git.py redact-url.
  run-state.py set <key> <json> [<key> <json> ...]
                                     set each key to the JSON value after it, the key written again
                                     before each value; with no pairs, a JSON object of key: value on
                                     stdin. Several keys are written in one replace. Every value is
                                     checked against KEYS as init's are: a key or member KEYS lacks,
                                     or a top-level key or a <key>.<member> of an object key given a
                                     value of another type than its default fixes, exits 3 -- every
                                     such slip in the call named at once, nothing written. A top-level
                                     key whose default is an object, given an object, takes its
                                     members over the ones the file holds: a member it leaves out
                                     keeps its value. A deeper path or a list entry is not checked.
                                     Each `durable` entry whose label is a key path that names neither
                                     its `of` nor its copy after the write, compared as absolute
                                     paths, is dropped; a `note:` entry and the `tree.snapshot` entry
                                     never are.
                                     Once the write lands, each path the file named before the call --
                                     a `files` member, a `step_groups` report, a `reviews` diff or
                                     return file or a `patches` path --
                                     that none of them names after it is removed, where it is a
                                     regular file, not a symlink, whose name begins `dw-impl-`, and
                                     lies outside the durable directory, and
                                     printed `removed: <path>`; then each dropped entry's copy inside
                                     the durable directory, where no path location, `tree.snapshot`
                                     or other entry names it, printed the same way; one whose
                                     removal fails is printed
                                     `left: <path> -- <error>`, and the call still exits 0.
  run-state.py append <key> <json> [<key> <json> ...]
                                     append each value to its key's list, the key written again
                                     before each value -- append assumptions '"a"' assumptions '"b"'
                                     -- or a JSON object on stdin; a key that is null becomes a
                                     one-element list. Each value is one entry, so a value that is a
                                     JSON array, in either form, exits 2, nothing written: give one
                                     value per pair, or write the whole list with set. An object
                                     appended to `step_groups` is stamped `started`, the UTC time.
  run-state.py persist <label> <file>
                                     copy <file> into the durable directory, print the copy's absolute
                                     path, and set durable[<label>] to {"copy": <that path>, "of":
                                     <file as given>}. The label is a key path naming one of the
                                     path locations init --resume walks, or `tree.snapshot` -- a
                                     negative list index (step_groups.-1.report) written as its
                                     absolute index -- or note:<path>, for a note's working copy. A
                                     label has one copy, which its next persist replaces in place --
                                     save where a location other than the label's own key, or another
                                     entry, names that copy: then the copy is written under a fresh
                                     name, and the one it supersedes is deleted once nothing names
                                     it. `persist
                                     tree.snapshot` also writes `tree.snapshot`, the copy's path: it
                                     is that key's only writer. A file that is not there exits 2, and
                                     a label naming no path location exits 3.
             [--from-agent <id>] ... first adds to <file>, after what it holds, what the subagent <id>
                                     of this session returned, word for word, out of its own
                                     transcript -- several in the order given, a blank line between
                                     two, and none twice where the call is made again -- and prints
                                     after the copy's path one line for each: its id, its length and
                                     its first line. <file>'s name begins `dw-impl-`, or it is a
                                     durable copy. A return that is not there exits 2, nothing
                                     written: no session id, no transcript of that id, an agent still
                                     running or one that ended in an error. run-folder.py, beside this
                                     script, reads the transcript (its last_return says how); a shape
                                     it does not know is no return.
  run-state.py tree-record "<when>" [--snapshot <file>]
                                     the tree record: a snapshot of the work tree by tree-snapshot.py,
                                     beside this script, or the one <file> holds, kept as `persist
                                     tree.snapshot` keeps it, then `tree`'s `head`, HEAD's id, and
                                     `when`, `before <action>` or `after <action>` as WHEN has them.
                                     Where no snapshot can be made, a second look included, it writes no
                                     record, appends a line that says so to `assumptions`, prints it and
                                     exits 0: a missing record stops no run.
  run-state.py before-dispatch code-writer --steps '<json list>' | --attempt <n>|directed
                                     [--tmp <dir>] [--resume-note]
                                     all that goes before one dispatch of code-writer, for a group of the
                                     plan's steps or for a fix attempt: the diff so far, by
                                     review-diff.py, where the run has made an edit
                                     (`files.partial_diff_file`; one that cannot be captured is left out
                                     and named); an empty report file; the tree record `before
                                     dispatch:code-writer`; the entry in `step_groups`, its `model` the
                                     run's `coding_model`, an entry still without a status first written
                                     `failed`; and the request, every field of
                                     references/handoff/code-writer.md read off the file, in a file of
                                     its own. The files go to <dir>, else the system's temporary
                                     directory. Prints a JSON object: request, report, model, left_out.
                                     Exits 10, nothing written, where /implement's Fable escalation guard
                                     has to settle first, printing what it reads, and 6 where a path the
                                     request names is not there, printing it.
  run-state.py after-dispatch code-writer --status <word>|none
                                     all that goes after it, <word> the reply's status and none a reply
                                     with no such line: the tree record `after dispatch:code-writer`; the
                                     report read and held to what its status needs; where it is readable,
                                     the report persisted, the entry's status written, and its `### Settled
                                     by the run` and **Degraded inputs** lines appended to `assumptions`,
                                     its `### Runs` and `### Tool runs` lines to `report.commands_run`;
                                     where it is not, the status `failed`. The request file goes. Prints a
                                     JSON object: status, readable, why, and each part of the report the
                                     run still acts on. An entry that has a status exits 2.
  run-state.py remove [--keep <path>] ...
                                     the end-of-run removal: every temp file `files` names, each
                                     `step_groups` report, each `reviews` diff and return file, each
                                     `patches` path marked `temp` and `lineage.check_file`
                                     -- only a regular file whose name begins `dw-impl-`, and never
                                     a --keep path; a path inside the durable directory is skipped,
                                     unprinted -- then the file itself, only at the git path, leaving
                                     the tombstone, {"session": <the removed file's session, or the
                                     caller's where it holds none>, "at": <UTC time>}; then the
                                     durable directory, whole, printed `removed: <it>`. A --keep path
                                     inside the durable directory is first moved out, beside the file,
                                     as implement-run.kept-<its name>, printed `kept: <that path>`,
                                     where it stays. With no file it deletes the durable directory
                                     alone, under the lock, the same --keep paths moved out first, and
                                     writes no tombstone. Wherever the file or the directory is there,
                                     the lock is taken first and the file tested again under it, so a
                                     file another call wrote while this one waited is guarded.

A key is a top-level name or a dotted path into one (`files.plan_file`); a list entry is named by
its index (`triage.-1.followed_by`, the last entry's). `set`, `append`, `read` and `persist` refuse a
key the file does not hold, and `set` a path through a null value: write that key whole. A file
lacking a key of FILLED (one an earlier format-2 release wrote), or lacking in an object it holds a
member that FILLED_MEMBERS names there, reads as holding that key's or member's default, which `read`
and `peek` print and the next call that writes the file saves into it; any other key or member it
lacks is still exit 3, and the fill itself writes nothing. Every
read-modify-write holds an exclusive lock (fcntl.flock on .implement-run.lock beside the file) and
replaces the file whole (a temp file beside it, then os.replace), so a write is never half done and
parallel calls lose nothing; a value that does not parse changes nothing. Input -- stdin and argv --
is read as UTF-8 whatever the locale, and the file is UTF-8 with non-ASCII written as itself
(ensure_ascii=False), so a path comes back as git's -z record gave it. A byte of a file's name that is
no UTF-8 is kept as the \\udcXX escape tree-snapshot.py prints it by, given so or raw. JSON escapes `"`, `\\` and
control characters -- `\\t`, `\\n`, `\\r` and the like -- in what `open`, `read` and `peek` print, and each
escape reads back as one character. A call other than `init` that finds no file creates nothing: it
checks for the file before it makes the lock beside it -- save `remove`, which, finding a durable
directory there, takes the lock to delete it. The lock file, like a stale file, is never removed.

Exit codes:
  0  done
  1  there is no run-state file (and nothing was created)
  2  usage: bad arguments -- set's or append's among them an odd count, or a key opening with `"`,
     `[` or `{`, a value written where its key belongs, and append's a JSON array value -- a value
     that does not parse, a path through null, no such list entry, and persist's file, or an agent's
     return it is to take, not there
  3  a key the file does not hold (set, append, read, persist), or an init object or a set call adding
     a key or member KEYS lacks, or giving one the wrong type; a script-owned key written (set,
     append, init); a persist label naming no path location; an init --resume key outside its list
  4  the file could not be reached: an OSError reading or writing it -- an unreadable directory on
     its path included -- or git failing to name it
  5  the run-state file is there and does not parse, one that is not UTF-8 among them
  8  the run-state file's format is not 2 (peek, init --resume)
  6  before-dispatch: a path the request names is not there, as commands/implement.md's own `test -e`
     exits
  9  the session guard: the file belongs to another session; or, from init --recover, the tombstone
     names another session
  10 before-dispatch: the Fable escalation guard settles first
No call exits 7.
Standard library only; `python3 run-state.py --selftest` runs the tests.
"""
import copy
import hashlib
import importlib.util
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time

# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is

try:
    import fcntl
except ImportError:  # no flock on this host: one run's calls are sequential anyway
    fcntl = None

REL = "dev-workflows/implement-run.json"
STALE_RE = re.compile(r"^implement-run\.json\.stale-\d{8}T\d{6}Z$")
TEMP_PREFIX = "dw-impl-"
LOCK = ".implement-run.lock"
DURABLE = "implement-run.d"  # beside the file: git's own `--git-path dev-workflows/implement-run.d`
TOMBSTONE = "implement-run.done"
OWNED = ("session", "started", "updated", "durable")  # and tree.snapshot: the script's own keys
NOTE = "note:"
RESUME_KEYS = ("specs_git", "specs_merged_branch", "lineage", "routing", "coding_model", "run_flags",
               "inputs_read", "report.notices")
RESUME_APPENDED = ("inputs_read", "report.notices")

# Every key the file holds, and no other, each beside the default init gives it where the caller's
# object omits it. A key whose default is an object holds exactly that object's members -- the ones
# a call may name -- each beside its own default. The default fixes the type: a key or member whose
# default is an object, a list, a boolean, an integer or a string must be given as one; one whose
# default is null takes any JSON value. `init` and `set` both hold what they are given to this list, and
# `set` merges an object given for an object key over the members the file holds.
# List shapes, for the entries KEYS does not check (a list entry is not):
#   pieces   {"name", "files": [], "contract": []}
#   reviews  {"round": "first"|"re-review", "scope": "piece:<name>"|"overall", "paths": [],
#             "diff_file", "return_file", "verdict"} -- one per review a split round dispatches;
#            "paths" a piece's matched paths, or for "overall" the paths no piece matched;
#            the two files temp files
#   check_run_answers  {"path", "answer"} -- one per path a check run touched, as its answer settles it
#   step_groups  each entry stamped "started", the UTC time, by `append step_groups`; each carries
#            "model", the coding_model its dispatch passed -- the run writes it
#   report.maintenance  each entry carries "agent": docs, knowledge, instructions, impl-maintenance or
#            defect-reporter -- the run writes it
#   report.missing_code  {"line", "entry"} -- one per entry of the question about missing code that the
#            run went on past: its line in assumptions, and the entry as the question showed it
# Two objects whose members are not fixed: `durable` -- {<label>: {"copy", "of"}}, written by persist
# alone -- and `conformance.note_blobs` -- {<annotated path>: <its blob on <default-ref>, or null>}.
# commands/implement.md quotes this list (KEYS_LINE); the selftest holds the two equal.
KEYS = [
    ("format", 2), ("session", None), ("started", None), ("updated", None),
    ("phase", "Phase 1.4"), ("step", None), ("stopping", None),
    ("mode", None), ("key", None), ("source", None),
    ("focus_key", None), ("unit_key", None), ("workitem_key", None), ("unit_folder", None),
    ("address", {"path": None, "outside": None}),
    ("run_flags", None), ("run_environment", None), ("specs_git", None), ("specs_merged_branch", None),
    ("lineage", None),
    ("inputs_read", []),
    ("spec_context", {"spec_paths": [], "in_scope_ids": None, "applicable_spec": None,
                      "applicable_ard": None, "ard_paths": [], "companion_run": None,
                      "tasks_only": None}),
    ("task_shape", None), ("clarifications", {"settled": [], "answers": []}),
    ("routing", {"block": None, "history": []}), ("class", None), ("coding_model", None),
    ("fable_escalation", {"source": None, "choice": None}),
    ("branch_answer", {"answer": None, "moves": [], "lines": []}), ("branch", None),
    ("stash_before", None), ("stash_ref", None), ("pre_existing_dirty", None), ("check_run_answers", []),
    ("pre_edit_tree", None), ("checked_tree", None),
    ("session_branch_lift", False),
    ("session_branch_created", None), ("test_decision", None), ("test_typechecks", []),
    ("clean_finish", True),
    ("files", {"task_description_file": None, "plan_file": None, "pending_plan_file": None,
               "summary_file": None, "baseline_file": None, "test_diff_file": None,
               "test_report_file": None, "typecheck_file": None, "review_diff_file": None, "partial_diff_file": None, "review_return_file": None,
               "review_file": None, "claims_file": None, "failure_file": None,
               "snapshot_before": None, "snapshot_after": None}),
    ("tree", {"head": None, "snapshot": None, "when": None}),
    ("step_groups", []), ("pieces", []), ("reviews", []), ("review_in_hand", None), ("patches", []),
    ("triage", []),
    ("conformance", {"summary": None, "annotated": [], "gaps": [], "handoff_line": None, "note_blobs": {}}),
    ("other_repo_changes", []), ("assumptions", []), ("deferred", []),
    ("report", {"commands_run": [], "maintenance": [], "notices": [], "phase1_tasks": [],
                "confirmed_cause": None, "missing_code": []}),
    ("phase46_head", None), ("code_repo_outcome", None), ("replans_used", 0),
    ("durable", {}),
]
KEYS_LINE = " ".join(k + ("{%s}" % " ".join(d) if isinstance(d, dict) else "") for k, d in KEYS)
# The keys added since format 2, which a file an earlier format-2 release wrote can lack: load gives
# each one it lacks its KEYS default. No other key is filled -- `format` least of all.
FILLED = ("fable_escalation", "address", "pre_edit_tree", "checked_tree")
# The members added since to an object key that such a file already holds: load fills each the same way.
FILLED_MEMBERS = {"report": ("missing_code",)}


# The one redaction rule, and the credential line, as workflows-core's scripts hold them -- redact_url and the line
# specs-git.py, redact_text session-branch.py: this plugin cannot reach those scripts, so it carries the text byte for
# byte, as its selftest checks in a checkout of the repository. CREDENTIAL_LINE is workflows-core:session-hygiene §6's credential line; <file> is the file it was found in.
CREDENTIAL_LINE = ("Credential warning: an earlier release recorded origin's URL with its user part or its query, which can be a "
                   "credential, in <file>, and it may have been printed, committed and pushed: where it is a credential, "
                   "rotate it, and remove it from the history of every repository it was pushed to.")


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


def redact_text(text):
    """<text> -- git's output, which an older git, a transport helper or git's own message about a URL it cannot
    parse can print with origin's URL whole, or a notice handed on -- with every credential a URL in it can carry
    stripped, failing closed wherever its text cannot tell where a userinfo ends, since one can hold a quote, a
    bracket, a /, whitespace, a control character, a line break or a :// of its own. A run, below, is a stretch of
    characters other than a space: control characters and line breaks belong to it. Linear in the text's length.

    A URL is found by its ://, whatever comes before it: a scheme of letters, digits, +, . and -, or none. Each ://,
    from the first, loses everything after it through the last @ before the next run holding a :// -- or the text's
    end -- whatever lies between, line breaks included; where the run's text before the :// is no such scheme, from
    its first character that is no quote or opening bracket. An ssh:// URL (ASCII case aside) whose user is a plain
    login name -- letters, digits, ., _ and - -- with no @ after it before the next ://, or the text's end, keeps it,
    as redact_url does. So a line naming an https URL and then an scp-like one loses the text between, and a
    userinfo holding a space and, after it, a run holding a :// keeps what lies before that run -- the costs of
    reading each URL apart from the next.

    Before the first :// that rule acts on, and in the text before the :// of every run holding one, each @ is a
    user part's: everything from its run's first character that is no quote or opening bracket through the run's
    last @ goes, unless what lies between is a plain login name, an scp-like URL's SSH login name, which authenticates
    nothing and which redact_url keeps. A plain login name is kept unless the run before it holds a :, a / or an @,
    or -- past runs that are plain words alone -- a run holding a / or an @, or a : before its last character, comes
    before any other run: then everything from that run's first character that is no quote or opening bracket, and
    from the plain words alone just before it, through the @ goes. So a password that opens with a space and holds
    another, or that holds a space and, after it, a run of other characters holding none of :, / and @, keeps what
    lies before its last space -- the cost of keeping an SSH login name readable, since git prints an scp-like URL
    only as transport_anonymize_url gives it, stripped through its first @, and such a text reaches here only from a
    remote helper or a notice.

    A text above 65536 characters is read up to the length that leaves room for a fixed note, which stands for the
    rest and quotes none of it; where that head holds a :// the rule acts on, it ends with the last one -- or before
    its run, where the rule strips from the run's start -- and otherwise before the run its last run would be
    stripped back to were an @ to follow, so no text past the cut decides what of the head is kept.

    Before all of that, a URL's query goes, from the first ? after its :// to its run's end, less the quotes, brackets and
    stops that close it, since one can hold a token; and where an @ follows that ? in the run, everything after the ://,
    since the @ can be the token's own. The one query kept is a GitLab page's for a new merge request, which holds
    parameters named merge_request[…] alone: the run prints that page for the user to open. What follows a # stays, since
    git sends no such part, so no token works there, and it is a page's anchor in a notice.

    The rules are applied again to what they return until that changes nothing, at most four times in all, and
    where it still would, everything through the last @ goes, so what this returns, redacted again, is unchanged."""
    cap, note = 65536, "\n[the rest of this output, past 65536 characters, is not shown]\n"
    cut = len(text) > cap
    if cut:
        text = text[:cap - len(note)]
    plain = re.compile(r"[A-Za-z0-9._-]+\Z")
    login = re.compile(r"[A-Za-z0-9._-]+@")
    scheme_word = re.compile(r"[A-Za-z0-9+.-]*\Z")

    def lead(t):
        return len(t) - len(t.lstrip("'\"`<([{"))

    def once(text, cut):
        def scheme(i, name):
            s = i - len(name)
            return s >= 0 and text[s:i].lower() == name and (
                s == 0 or not (text[s - 1].isascii() and (text[s - 1].isalnum() or text[s - 1] in "+.-")))

        runs, s = [], 0
        while s < len(text):
            e = text.find(" ", s)
            e = len(text) if e < 0 else e
            if e > s:
                runs.append((s, text[s:e]))
            s = e + 1
        occ, of_run, r = [], [], 0
        i = text.find("://")
        while i >= 0:
            while runs[r][0] + len(runs[r][1]) <= i:
                r += 1
            occ.append(i)
            of_run.append(r)
            i = text.find("://", i + 3)
        nxt = [len(occ)] * len(occ)
        for k in range(len(occ) - 2, -1, -1):
            nxt[k] = nxt[k + 1] if of_run[k + 1] == of_run[k] else k + 1
        strips, first, keep_end, done = [], None, None, 0
        at_from, at_next = -1, -1
        k = 0
        while k < len(occ):
            i = occ[k]
            if i < done:
                k += 1
                continue
            m = login.match(text, i + 3) if scheme(i, "ssh") else None
            if m:
                if at_from < 0 or at_from > m.end() or 0 <= at_next < m.end():
                    at_from, at_next = m.end(), text.find("@", m.end())
                more = text.find("://", m.end())
                if (more >= 0 and (at_next < 0 or more < at_next)) or (at_next < 0 and more < 0 and not cut):
                    k += 1
                    continue
            if first is None:
                first = i
            start, run = runs[of_run[k]]
            s0 = start + lead(run[:i - start])
            begin = i + 3 if scheme_word.match(text, s0, i) else s0
            if cut and nxt[k] >= len(occ):
                keep_end = begin
                break
            horizon = runs[of_run[nxt[k]]][0] if nxt[k] < len(occ) else len(text)
            last = text.rfind("@", begin, horizon)
            if last >= 0:
                strips.append((begin, last + 1))
                done = last + 1
            k = nxt[k]

        def reach(k):
            """Where the strip of a plain login name in run <k> starts, or None where it is kept."""
            j, first_step = k - 1, True
            while j >= 0:
                pt = runs[j][1]
                if plain.match(pt):
                    j, first_step = j - 1, False
                    continue
                colon = ":" in pt if first_step else ":" in pt[:-1]
                if not (colon or "/" in pt or "@" in pt):
                    return None
                while not lead(runs[j][1]) and j and plain.match(runs[j - 1][1][lead(runs[j - 1][1]):]):
                    j -= 1
                return runs[j][0] + lead(runs[j][1])
            return None

        end_p = len(text) if first is None else first
        for k, (start, run) in enumerate(runs):
            if start >= end_p and "://" not in run:
                continue
            seg = run.split("://", 1)[0]
            at = seg.rfind("@")
            if at < 0:
                continue
            ld = lead(seg[:at])
            if not plain.match(seg[ld:at]):
                strips.append((start + ld, start + at + 1))
                continue
            back = reach(k)
            if back is not None:
                strips.append((back, start + at + 1))

        if cut and first is None:
            if text.endswith(" ") or not runs:
                keep_end = len(text)
            else:
                back = reach(len(runs) - 1)
                keep_end = runs[-1][0] if back is None else min(back, runs[-1][0])
        out, pos = [], 0
        for a, b in sorted(strips):
            if keep_end is not None and a >= keep_end:
                break
            if a > pos:
                out.append(text[pos:a])
            pos = max(pos, b)
        stop = len(text) if keep_end is None else keep_end
        if pos < stop:
            out.append(text[pos:stop])
        return "".join(out)

    parameter = re.compile(r"merge_request(?:\[|%5B)[a-z_]+(?:\]|%5D)=", re.IGNORECASE)

    def query(m):
        run = m[0]
        i = run.find("://") + 3
        q = run.find("?", i)
        if i < 3 or q < 0:
            return run
        kept = run[len(run.rstrip("'\"`>)]}.,:;")):]
        asked = run[q:len(run) - len(kept)]
        if "@" in asked:
            return run[:i] + kept
        return run if all(map(parameter.match, asked[1:].split("&"))) else run[:q] + kept

    out = once(re.sub(r"\S+", query, text), cut)
    for _ in range(3):
        again = once(out, False)
        if again == out:
            break
        out = again
    else:
        out = out[out.rfind("@") + 1:]
    return out + (note if cut else "")


def strip_userinfo(text):
    """<text> with the userinfo of every URL's authority stripped -- the text after a :// through the last @ before
    the first / after it, or before the text's end where no / follows -- as git reads a URL's authority, so an @ in a
    URL's path, as in https://www.npmjs.com/package/@angular/core, is kept. What can carry a credential, by git's
    reading of a URL, goes: a userinfo holding a raw / reads as a host and a path there, and is kept with them."""
    out, pos = [], 0
    i = text.find("://")
    while i >= 0:
        slash = text.find("/", i + 3)
        end = len(text) if slash < 0 else slash
        at = text.rfind("@", i + 3, end)
        if at >= 0:
            out.append(text[pos:i + 3])
            pos = at + 1
        i = text.find("://", i + 3)
    out.append(text[pos:])
    return "".join(out)


class Fail(Exception):
    def __init__(self, code, msg):
        Exception.__init__(self, msg)
        self.code = code


def state_path(repo):
    try:
        out = subprocess.run(["git", "-C", repo, "rev-parse", "--git-path", REL],
                             capture_output=True, encoding="utf-8", errors="surrogateescape")
    except OSError as e:
        raise Fail(4, "git could not run: %s" % e)
    if out.returncode != 0:
        raise Fail(4, "git rev-parse --git-path failed: %s" % out.stderr.strip())
    p = out.stdout.rstrip("\n")
    return p if os.path.isabs(p) else os.path.join(os.path.abspath(repo), p)


def guarded(path):
    """True only for the run-state file's own path, as git names it."""
    return (os.path.basename(path) == "implement-run.json"
            and os.path.basename(os.path.dirname(path)) == "dev-workflows")


def durable_dir(f):
    return os.path.join(os.path.dirname(f), DURABLE)


def tombstone_path(f):
    return os.path.join(os.path.dirname(f), TOMBSTONE)


def inside(p, d):
    """True where path p lies inside directory d."""
    return os.path.abspath(p).startswith(os.path.abspath(d) + os.sep)


def same(a, b):
    """True where a and b are both paths naming the same absolute path."""
    return isinstance(a, str) and isinstance(b, str) and os.path.abspath(a) == os.path.abspath(b)


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def guard(d, session, verb):
    """The session guard: exit 9 where the file's session and the caller's are both non-null and differ."""
    held = d.get("session") if isinstance(d, dict) else None
    if held is not None and session is not None and held != session:
        raise Fail(9, "%s: the run-state file belongs to session %s, not this call's session %s -- another "
                      "/implement took this run over; nothing written" % (verb, held, session))


def clear(d):
    """Delete the durable directory whole; True where there was one."""
    if not os.path.lexists(d):
        return False
    if os.path.isdir(d) and not os.path.islink(d):
        shutil.rmtree(d)
    else:
        os.unlink(d)
    return True


def format2(d):
    v = d.get("format")
    return isinstance(v, int) and not isinstance(v, bool) and v == 2


class locked(object):
    """An exclusive flock on the lock file beside the run-state file, for one read-modify-write."""

    def __init__(self, f):
        self.path = os.path.join(os.path.dirname(f), LOCK)
        self.fd = None

    def __enter__(self):
        if fcntl is not None:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            self.fd = os.open(self.path, os.O_RDWR | os.O_CREAT, 0o600)
            fcntl.flock(self.fd, fcntl.LOCK_EX)
        return self

    def __exit__(self, *exc):
        if self.fd is not None:
            fcntl.flock(self.fd, fcntl.LOCK_UN)
            os.close(self.fd)
        return False


def require(f):
    """The file is there: missing is 1, unreachable (any other OSError, or not a regular file) is 4."""
    try:
        st = os.stat(f)
    except FileNotFoundError:
        raise Fail(1, "no run-state file at %s" % f)
    except OSError as e:
        raise Fail(4, "cannot reach the run-state file at %s: %s" % (f, e))
    if not stat.S_ISREG(st.st_mode):
        raise Fail(4, "%s is not a regular file" % f)


def load(f):
    require(f)
    try:
        with open(f, encoding="utf-8") as r:
            d = json.load(r)
    except ValueError as e:  # a byte that is no UTF-8 among them
        raise Fail(5, "the run-state file at %s does not parse: %s" % (f, e))
    if not isinstance(d, dict):
        raise Fail(5, "the run-state file at %s is not a JSON object" % f)
    want = dict(KEYS)
    for k in FILLED:  # in memory only: the file changes when a call writes it
        if k not in d:
            d[k] = copy.deepcopy(want[k])
    for k, members in FILLED_MEMBERS.items():
        for m in members if isinstance(d.get(k), dict) else ():  # a key the file lacks, or holds as no object, is left as it is
            if m not in d[k]:
                d[k][m] = copy.deepcopy(want[k][m])
    return d


def held_origin(d):
    """Whether d's run_environment.specs_origin is origin's URL with a part redact_url strips -- a user part, which can
    be a credential -- as a release before workflows-core 1.108.0's origin-url skill recorded it."""
    env = d.get("run_environment") if isinstance(d, dict) else None
    v = env.get("specs_origin") if isinstance(env, dict) else None
    return isinstance(v, str) and redact_url(v) != v


def shown(d):
    """What a call prints of the file, or of a value in it: run_environment.specs_origin, the one key that holds
    origin's URL, through redact_url, and every other string through strip_userinfo, so no userinfo of a URL's
    authority is printed and an @ in a URL's path is."""
    def each(v):
        if isinstance(v, str):
            return strip_userinfo(v)
        if isinstance(v, list):
            return [each(x) for x in v]
        if isinstance(v, dict):
            return dict((k, each(x)) for k, x in v.items())
        return v
    out = each(d)
    env = d.get("run_environment") if isinstance(d, dict) else None
    if isinstance(env, dict) and isinstance(env.get("specs_origin"), str):
        out["run_environment"]["specs_origin"] = redact_url(env["specs_origin"])
    return out


def save(f, d):
    env = d.get("run_environment")
    if isinstance(env, dict) and isinstance(env.get("specs_origin"), str):  # every write stores it redacted
        env["specs_origin"] = redact_url(env["specs_origin"])
    fd, t = tempfile.mkstemp(dir=os.path.dirname(f), prefix=".implement-run.")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", errors="backslashreplace") as w:  # as say() prints one
            json.dump(d, w, indent=1, ensure_ascii=False)
            w.write("\n")
        os.replace(t, f)
    except BaseException:
        if os.path.exists(t):
            os.unlink(t)
        raise


def parse(text, what):
    try:
        return json.loads(text)
    except ValueError as e:
        raise Fail(2, "%s does not parse as JSON: %s" % (what, e))


def show(s):
    """A key as the caller typed it, for a message: an argv byte that was not UTF-8 shows as \\xNN."""
    try:
        return s.encode("utf-8", "surrogateescape").decode("utf-8", "backslashreplace")
    except UnicodeError:
        return s.encode("utf-8", "backslashreplace").decode("utf-8")


def type_of(default):
    """The JSON type a default fixes, as (python types, name), or None where any value is taken."""
    if isinstance(default, bool):
        return (bool,), "a boolean"
    if isinstance(default, int):
        return (int,), "an integer"
    for t, name in ((str, "a string"), (list, "a list"), (dict, "an object")):
        if isinstance(default, t):
            return (t,), name
    return None


def typed(name, value, default, wrong):
    """value, or note in `wrong` that it is not of the type default fixes."""
    t = type_of(default)
    if t and (not isinstance(value, t[0]) or (t[0] == (int,) and isinstance(value, bool))):
        wrong.append("%s must be %s" % (show(name), t[1]))
    return value


def refuse(what, extra, wrong, own=()):
    """Exit 3 naming every key or member KEYS lacks, every wrong type and every script-owned key
    written at once, where there is any."""
    if extra or wrong or own:
        raise Fail(3, "%s %s" % (what, "; ".join(
            x for x in ("holds unknown " + ", ".join(extra) if extra else "",
                        "; ".join(wrong),
                        "writes %s, which the script alone writes" % ", ".join(own) if own else "") if x)))


def owned(todo):
    """The script-owned keys among (key, value) pairs: session, started, updated and durable, a path
    into one, and tree.snapshot -- dotted, or as a member of an object given for tree."""
    out = []
    for key, v in todo:
        parts = key.split(".")
        if parts[0] in OWNED or parts[:2] == ["tree", "snapshot"]:
            out.append(show(key))
        elif key == "tree" and isinstance(v, dict) and "snapshot" in v:
            out.append("tree.snapshot")
    return out


def merged(d):
    """The init object over KEYS' defaults: each key or member it omits takes its default. Exits 3 on a
    key or member KEYS lacks, one given with the wrong type, or a script-owned one, before anything is
    written."""
    want = dict(KEYS)
    extra = [show(k) for k in d if k not in want]
    wrong = []
    out = {}
    for k, default in KEYS:
        if k not in d:
            out[k] = copy.deepcopy(default)
            continue
        v = typed(k, d[k], default, wrong)
        if isinstance(default, dict) and isinstance(v, dict):
            extra += ["%s.%s" % (k, show(m)) for m in v if m not in default]
            v = dict((m, typed("%s.%s" % (k, m), v[m], md, wrong) if m in v else copy.deepcopy(md))
                     for m, md in default.items())
        out[k] = v
    refuse("init: the object", extra, wrong, owned(list(d.items())))
    return out


def checked(todo, what="set: the call"):
    """set's pairs held to KEYS as init's object is: exits 3 on a key or member KEYS lacks, a top-level
    key or an object key's <key>.<member> given a value of another type than its default fixes, or a
    script-owned key -- every slip in the call named at once, before anything is written. A deeper
    path or a list entry is not checked."""
    want = dict(KEYS)
    extra, wrong = [], []
    for key, v in todo:
        parts = key.split(".")
        if parts[0] not in want:
            extra.append(show(key))
            continue
        default = want[parts[0]]
        if len(parts) == 1:
            typed(key, v, default, wrong)
            if isinstance(default, dict) and isinstance(v, dict):
                for m in v:
                    if m in default:
                        typed("%s.%s" % (key, m), v[m], default[m], wrong)
                    else:
                        extra.append("%s.%s" % (show(key), show(m)))
        elif len(parts) == 2 and isinstance(default, dict):
            if parts[1] in default:
                typed(key, v, default[parts[1]], wrong)
            else:
                extra.append(show(key))
    refuse(what, extra, wrong, owned(todo))


def resolve(d, key):
    """(container, final key) for a dotted key the file holds."""
    parts = key.split(".")
    o = d
    for i, u in enumerate(parts):
        last = i == len(parts) - 1
        here = ".".join(parts[:i + 1])
        if isinstance(o, list):
            try:
                idx = int(u)
                o[idx]
            except (ValueError, IndexError):
                raise Fail(2, "%s: no list entry %s" % (show(key), show(u)))
            if last:
                return o, idx
            o = o[idx]
        elif isinstance(o, dict):
            if u not in o:
                raise Fail(3, "%s: the run-state file holds no key %s" % (show(key), show(here)))
            if last:
                return o, u
            o = o[u]
        else:
            raise Fail(2, "%s: %s is %s -- write that key whole" % (show(key), show(".".join(parts[:i])),
                                                                     json.dumps(o)))
        if o is None:
            raise Fail(2, "%s: %s is null -- write that key whole" % (show(key), show(here)))


def absolute(d, key):
    """A dotted key the file holds, each list index in it written as its absolute index (-1 the last
    entry's); resolve's exits where the file does not hold it."""
    resolve(d, key)
    o, out = d, []
    for u in key.split("."):
        if isinstance(o, list):
            i = int(u)
            i = i + len(o) if i < 0 else i
            out.append(str(i))
            o = o[i]
        else:
            out.append(u)
            o = o[u]
    return ".".join(out)


PAIRS =("takes <key> '<json>' [<key> '<json>' ...], the key written again before each value, "
         "as in: append assumptions '\"a\"' assumptions '\"b\"'")


def pairs(args, stdin, verb):
    if args:
        if len(args) % 2:
            raise Fail(2, "%s: an odd number of arguments -- %s %s; with the value on stdin or in a file the call names no "
                          "key: %s, or %s --from <file>, reads the object {%s: <json>}"
                       % (verb, verb, PAIRS, verb, verb, json.dumps(args[0] if len(args) == 1 else "<key>")))
        for i in range(0, len(args), 2):
            if args[i][:1] in ('"', "[", "{"):
                raise Fail(2, "%s: %s is a JSON value where a key belongs -- %s %s"
                           % (verb, show(args[i]), verb, PAIRS))
        return [(args[i], parse(args[i + 1], "the value for %s" % show(args[i])))
                for i in range(0, len(args), 2)]
    obj = parse(stdin.read(), "the object handed")
    if not isinstance(obj, dict) or not obj:
        raise Fail(2, "%s with no pairs reads a non-empty JSON object of key: value, from the file --from names" % verb)
    return list(obj.items())


def say(out, line):
    """Print <line> as UTF-8, a byte of a file's name that is none as the \\udcXX escape that JSON reads back to it."""
    out.write(line.encode("utf-8", "backslashreplace"))


def emit(out, value):
    say(out, json.dumps(value, indent=1, ensure_ascii=False) + "\n")


def read_tombstone(f):
    """The tombstone's object, or None where there is none or it does not parse."""
    try:
        with open(tombstone_path(f), encoding="utf-8") as r:
            t = json.load(r)
    except FileNotFoundError:
        return None
    except ValueError:
        return None
    return t if isinstance(t, dict) else None


def cmd_init(f, args, stdin, out, session):
    if args == ["--resume"]:
        return cmd_resume(f, stdin, out, session)
    if args not in ([], ["--recover"]):
        raise Fail(2, "init takes only --recover or --resume")
    recover = args == ["--recover"]
    d = parse(stdin.read(), "the object handed")
    if not isinstance(d, dict) or d.get("format", 2) != 2:
        raise Fail(2, "init reads one JSON object, from the file --from names, its format 2 where it gives one")
    d = merged(d)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    dd = durable_dir(f)
    removed_dir = False
    with locked(f):
        if recover:
            t = read_tombstone(f)
            if t is not None and t.get("session") is not None and session is not None \
                    and t.get("session") != session:
                raise Fail(9, "init --recover: session %s finished this run at %s and removed its state (%s); "
                              "nothing written" % (t.get("session"), t.get("at"), tombstone_path(f)))
            try:
                old = load(f)
            except (Fail, OSError, ValueError):  # missing, unreadable or unparseable: no session to compare
                old = None
            if old is not None:
                guard(old, session, "init --recover")
        held = False
        if not recover:  # before the file is moved aside, so a failure here leaves it where it was
            held = os.path.isdir(dd) and not os.path.islink(dd) and bool(os.listdir(dd))
            removed_dir = clear(dd)
            if os.path.lexists(tombstone_path(f)):
                os.unlink(tombstone_path(f))
        s = None
        if os.path.lexists(f):
            here = os.path.dirname(f)
            for name in os.listdir(here):
                old = os.path.join(here, name)
                if STALE_RE.match(name) and os.path.isfile(old) and not os.path.islink(old):
                    os.unlink(old)
            s = "%s.stale-%s" % (f, time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
            os.replace(f, s)
            say(out, "moved aside: %s\n" % s)
        if recover:
            d["assumptions"].append(
                "This run's run-state file could not be read back, and was written again from what the run "
                "still held: " + ("the file there, none of it carried over, was moved aside as %s" % s if s else
                                  "no file was there, so none was moved aside"))
        elif s:
            d["assumptions"].append("Run-state file an earlier run left, not resumed, moved aside%s: %s"
                                    % (" and its durable copies deleted" if held else "", s))
        d["session"] = session
        d["started"] = d["updated"] = now()
        save(f, d)
    if removed_dir:
        say(out, "removed: %s\n" % dd)
    say(out, "created: %s\n" % f)


def append_to(d, key, v, verb):
    """Append v to the list at key; a null key becomes a one-element list."""
    o, k = resolve(d, key)
    if o[k] is None:
        o[k] = [v]
    elif isinstance(o[k], list):
        o[k].append(v)
    else:
        raise Fail(2, "%s: %s is not a list or null" % (verb, show(key)))


def resumable(f):
    """The file, loaded: exit 1 with none, 5 where it does not parse, 8 where its format is not 2."""
    d = load(f)
    if not format2(d):
        raise Fail(8, "the run-state file at %s is format %s, not 2 -- no resume takes it"
                   % (f, json.dumps(d.get("format"))))
    return d


def cmd_resume(f, stdin, out, session):
    resumable(f)  # the file first: no file exits 1 whatever stdin holds
    given = parse(stdin.read(), "the object handed")
    if not isinstance(given, dict):
        raise Fail(2, "init --resume reads one JSON object, from the file --from names, holding only %s" % ", ".join(RESUME_KEYS))
    refuse("init --resume: the object", [show(k) for k in given if k not in RESUME_KEYS], [])
    checked(list(given.items()), "init --resume: the object")
    want = dict(KEYS)
    lines, originals = [], []
    with locked(f):
        d = resumable(f)
        was, stopped = d.get("session"), d.get("updated")
        for key, v in given.items():
            if key in RESUME_APPENDED:
                for x in v:
                    append_to(d, key, x, "init --resume")
                continue
            o, k = resolve(d, key)
            if isinstance(want.get(key), dict) and isinstance(v, dict) and isinstance(o[k], dict):
                o[k] = dict(o[k])
                o[k].update(v)
            else:
                o[k] = v
        durable = d.get("durable") if isinstance(d.get("durable"), dict) else {}
        for kp, p in walk(d):
            if not isinstance(p, str) or os.path.isfile(p):
                continue
            o, k = resolve(d, kp)
            e = durable.get(kp)
            if (isinstance(e, dict) and same(e.get("of"), p) and isinstance(e.get("copy"), str)
                    and os.path.isfile(e["copy"])):
                o[k] = e["copy"]
                lines.append("repointed: %s: %s -> %s" % (kp, p, e["copy"]))
                if (os.path.basename(p).startswith(TEMP_PREFIX) and os.path.lexists(p)
                        and not os.path.isdir(p) and not any(same(p, q) for q in originals)):
                    originals.append(p)
            else:
                o[k] = None
                lines.append("cleared: %s: %s" % (kp, p))
        step = d.get("step")
        append_to(d, "assumptions", "Resumed at %s%s after session %s stopped at %s" % (
            d.get("phase"), "" if step is None else " step %s" % step,
            "unknown" if was is None else was, "unknown" if stopped is None else stopped), "init --resume")
        d["session"] = session
        d["updated"] = now()
        save(f, d)
        for p in originals:
            try:
                os.unlink(p)
                lines.append("removed: %s" % p)
            except OSError as e:
                lines.append("left: %s -- %s" % (p, e))
    for line in lines:
        say(out, line + "\n")
    say(out, "resumed: %s\n" % f)


def cmd_peek(f, args, out):
    if args:
        raise Fail(2, "peek takes no argument")
    d = resumable(f)
    emit(out, shown(d))
    if held_origin(d):  # beside the file, never in it: step 9's chained peek reads its stdout as JSON
        sys.stderr.write(CREDENTIAL_LINE.replace("<file>", f) + "\n")


def cmd_open(f, args, out, session):
    if len(args) != 1:
        raise Fail(2, "open takes the phase's name, as its heading names it")
    require(f)
    with locked(f):
        d = load(f)
        guard(d, session, "open")
        d["phase"] = args[0]
        d["step"] = None
        d["updated"] = now()
        save(f, d)
    emit(out, shown(d))


def cmd_read(f, args, out):
    d = shown(load(f))
    if not args:
        emit(out, d)
    elif len(args) == 1:
        o, k = resolve(d, args[0])
        emit(out, o[k])
    else:
        raise Fail(2, "read takes at most one key")


def walk(d):
    """Each path location the file holds, as (key path, value), whatever the value: every `files`
    member, each `step_groups` entry's report, each `reviews` entry's diff and return file and each
    `patches` entry's path, in that order, then `lineage.check_file` -- a list entry by its absolute
    index, each where its container holds it."""
    out = []
    files = d.get("files")
    if isinstance(files, dict):
        out += [("files.%s" % m, v) for m, v in files.items()]
    for name, members in (("step_groups", ("report",)), ("reviews", ("diff_file", "return_file")),
                          ("patches", ("path",))):
        entries = d.get(name)
        for i, e in enumerate(entries if isinstance(entries, list) else []):
            if isinstance(e, dict):
                out += [("%s.%d.%s" % (name, i, m), e[m]) for m in members if m in e]
    lineage = d.get("lineage")
    if isinstance(lineage, dict) and "check_file" in lineage:
        out.append(("lineage.check_file", lineage["check_file"]))
    return out


def named(d):
    """Each path the file names that a set may stop naming: every `files` member's, each `step_groups`
    entry's report, each `reviews` entry's diff and return file and each `patches` entry's path, in that
    order, each once -- walk()'s locations but `lineage.check_file`."""
    seen, once = set(), []
    for k, p in walk(d):
        if k != "lineage.check_file" and isinstance(p, str) and os.path.abspath(p) not in seen:
            seen.add(os.path.abspath(p))
            once.append(p)
    return once


def copies_named(d):
    """Every path a path location, tree.snapshot or a durable entry's copy names."""
    out = set(os.path.abspath(p) for _, p in walk(d) if isinstance(p, str))
    tree = d.get("tree")
    if isinstance(tree, dict) and isinstance(tree.get("snapshot"), str):
        out.add(os.path.abspath(tree["snapshot"]))
    durable = d.get("durable")
    for e in durable.values() if isinstance(durable, dict) else []:
        if isinstance(e, dict) and isinstance(e.get("copy"), str):
            out.add(os.path.abspath(e["copy"]))
    return out


def drop(d):
    """Drop each durable entry whose label is a key path that names neither its `of` nor its copy any
    more -- never a note: entry or the tree.snapshot entry -- and return the dropped copies no path
    location and no other entry still names, to delete once the write lands."""
    durable = d.get("durable")
    if not isinstance(durable, dict):
        return []
    gone = []
    for label in list(durable):
        if label.startswith(NOTE) or label == "tree.snapshot":
            continue
        e = durable[label]
        try:
            o, k = resolve(d, label)
            v = o[k]
        except Fail:
            v = None
        if isinstance(e, dict) and (same(v, e.get("of")) or same(v, e.get("copy"))):
            continue
        del durable[label]
        if isinstance(e, dict) and isinstance(e.get("copy"), str):
            gone.append(e["copy"])
    still = copies_named(d)
    return [c for c in gone if os.path.abspath(c) not in still]


def unlink_each(paths, out):
    for p in paths:
        try:
            os.unlink(p)
            say(out, "removed: %s\n" % p)
        except FileNotFoundError:
            pass
        except OSError as e:
            say(out, "left: %s -- %s\n" % (p, e))


def cmd_set(f, args, stdin, out, session):
    todo = pairs(args, stdin, "set")
    checked(todo)
    require(f)
    want = dict(KEYS)
    dd = durable_dir(f)
    with locked(f):
        d = load(f)
        guard(d, session, "set")
        before = named(d)
        for key, v in todo:
            o, k = resolve(d, key)
            if isinstance(want.get(key), dict) and isinstance(v, dict) and isinstance(o[k], dict):
                o[k] = dict(o[k])
                o[k].update(v)
            else:
                o[k] = v
        gone = drop(d)
        d["updated"] = now()
        save(f, d)
        after = set(os.path.abspath(p) for p in named(d))
        for p in before:
            a = os.path.abspath(p)
            if (a in after or not os.path.basename(a).startswith(TEMP_PREFIX) or not os.path.isfile(a)
                    or os.path.islink(a) or inside(a, dd)):
                continue
            try:
                os.unlink(a)
                say(out, "removed: %s\n" % p)
            except OSError as e:
                say(out, "left: %s -- %s\n" % (p, e))
        unlink_each([c for c in gone if inside(c, dd)], out)


def cmd_append(f, args, stdin, session):
    todo = pairs(args, stdin, "append")
    lists = [show(key) for key, v in todo if isinstance(v, list)]
    if lists:
        raise Fail(2, "append: the value for %s is a JSON array, which append would add as one entry -- "
                   "give one value per pair (append %s '<a>' %s '<b>'), or write the whole list with "
                   "set %s '<json>'" % (", ".join(lists), lists[0], lists[0], lists[0]))
    refuse("append: the call", [], [], owned(todo))
    require(f)
    with locked(f):
        d = load(f)
        guard(d, session, "append")
        stamp = now()
        for key, v in todo:
            if key == "step_groups" and isinstance(v, dict):
                v = dict(v, started=stamp)
            append_to(d, key, v, "append")
        d["updated"] = stamp
        save(f, d)


def copy_name(label):
    """The copy file name a label has in the durable directory: the label made safe, then a hash of it,
    so two labels never share one. It never begins `dw-impl-`, so no temp-file removal takes it."""
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", label).strip("._-")[:60] or "copy"
    return "%s-%s" % (safe, hashlib.sha256(label.encode("utf-8", "surrogateescape")).hexdigest()[:12])


def named_elsewhere(d, label):
    """Every path a location other than the label's own key names: each other path location,
    tree.snapshot unless it is the label, and each other durable entry's copy."""
    out = set(os.path.abspath(p) for k, p in walk(d) if k != label and isinstance(p, str))
    tree = d.get("tree")
    if label != "tree.snapshot" and isinstance(tree, dict) and isinstance(tree.get("snapshot"), str):
        out.add(os.path.abspath(tree["snapshot"]))
    durable = d.get("durable")
    for other, e in durable.items() if isinstance(durable, dict) else []:
        if other != label and isinstance(e, dict) and isinstance(e.get("copy"), str):
            out.add(os.path.abspath(e["copy"]))
    return out


def load_run_folder():
    """run-folder.py, the copy beside this script, as a module: it holds the one reader of an agent's transcript."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run-folder.py")
    spec = importlib.util.spec_from_file_location("run_folder", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def agent_return(agent, session, reader):
    """The return of this session's subagent <agent>, as run-folder.py reads it. Fail(2) where there is none to take."""
    try:
        return reader.agent_return(agent, session)
    except reader.MissingResult as e:
        raise Fail(2, "persist: %s" % e)


def take_returns(src, agents, session, dd):
    """Add the returns of <agents> to <src>, after what it holds and not twice, and give the lines persist prints."""
    if os.path.islink(src) or not (os.path.basename(src).startswith(TEMP_PREFIX) or inside(src, dd)):
        raise Fail(2, "persist: --from-agent writes only into a file of the run's own, named %s... or in %s"
                   % (TEMP_PREFIX, dd))
    reader = load_run_folder()
    texts = [agent_return(a, session, reader) for a in agents]  # each one there before any is written
    new = ("\n\n".join(t.rstrip("\n") for t in texts) + "\n").encode("utf-8", "replace")
    try:
        with open(src, "rb") as r:
            held = r.read()
        if not held.strip():
            held = b""
        elif not held.endswith(new):
            held = held.rstrip(b"\n") + b"\n\n"
        else:
            new = b""
        with open(src, "wb") as w:
            w.write(held + new)
    except OSError as e:
        raise Fail(2, "persist: cannot write %s: %s" % (show(src), e))
    return ["%s: %d characters, opening: %s%s\n" % (a, len(t), strip_userinfo(t.strip().split("\n", 1)[0][:120]),
                                                    "" if new else " (already in the file)") for a, t in zip(agents, texts)]


def cmd_persist(f, args, out, session):
    agents = args[3::2]
    if len(args) < 2 or args[2::2] != ["--from-agent"] * len(agents):
        raise Fail(2, "persist takes <label> <file> [--from-agent <id>] ...: a key path, or note:<path>, then the file "
                      "to copy")
    label, src = args[:2]
    note = label.startswith(NOTE)
    if note and label == NOTE:
        raise Fail(2, "persist: note: takes the note's path, as note:<path>")
    if not os.path.isfile(src):
        raise Fail(2, "persist: %s is no file to copy" % show(src))
    require(f)
    dd = durable_dir(f)
    took = []
    if agents:
        guard(load(f), session, "persist")
        took = take_returns(src, agents, session, dd)
    with locked(f):
        d = load(f)
        guard(d, session, "persist")
        durable = d.get("durable")
        if not isinstance(durable, dict):
            raise Fail(3, "persist: the run-state file holds no durable object")
        if not note:
            label = absolute(d, label)
            if label != "tree.snapshot" and label not in dict(walk(d)):
                raise Fail(3, "persist: %s names no path location -- a files member, a step_groups report, a "
                              "reviews diff or return file, a patches path, lineage.check_file or tree.snapshot"
                           % show(label))
        os.makedirs(dd, exist_ok=True)
        base = copy_name(label)
        target, elsewhere, n = os.path.join(dd, base), named_elsewhere(d, label), 0
        while os.path.abspath(target) in elsewhere:  # never overwrite a copy another location reads
            n += 1
            target = os.path.join(dd, "%s-%d" % (base, n))
        try:
            r = open(src, "rb")
        except OSError as e:
            raise Fail(2, "persist: cannot read %s: %s" % (show(src), e))
        fd, t = tempfile.mkstemp(dir=dd, prefix=".persist.")
        try:
            with r, os.fdopen(fd, "wb") as w:
                shutil.copyfileobj(r, w)
            os.replace(t, target)
        except BaseException:
            if os.path.exists(t):
                os.unlink(t)
            raise
        old = durable.get(label)
        durable[label] = {"copy": target, "of": src}
        if label == "tree.snapshot":
            d["tree"]["snapshot"] = target
        d["updated"] = now()
        save(f, d)
        if (isinstance(old, dict) and isinstance(old.get("copy"), str) and old["copy"] != target
                and inside(old["copy"], dd) and os.path.abspath(old["copy"]) not in copies_named(d)):
            try:  # silent: persist prints the copy's path alone
                os.unlink(old["copy"])
            except OSError:
                pass
    say(out, "%s\n%s" % (target, "".join(took)))


ACTIONS = (r"dispatch:(?:code-writer|test-writer|review-fixer|maintenance)|patch-apply|probe-strip|note|lift|"
           r"put-back|commit|check-run:(?:lint|build|verify|typecheck|repro|install)")
WHEN = re.compile(r"(?:before|after) (?:%s)" % ACTIONS)
RE_PLAN = "## Re-plan \u2014 the rest"  # the heading Approve gives a re-plan in plan_file


class _Quiet:
    """An output for the calls a composed call makes, whose lines it does not pass on."""

    def write(self, data):
        pass


def beside(name, *args, cwd):
    """The script <name> beside this one, run in <cwd>: (its exit code, its output, its message in one line)."""
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), name), *args], cwd=cwd,
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return r.returncode, r.stdout, " ".join(redact_text(r.stderr.decode("utf-8", "replace")).split())[:300]


def git_line(repo, *args):
    """What git prints in <repo>, without its last line break; "" where it fails."""
    r = subprocess.run(["git", "-C", repo, *args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return "" if r.returncode else os.fsdecode(r.stdout).rstrip("\n")


def temp_file(kind, folder, data=b""):
    """A new file of the run's own, named dw-impl-<kind>-..., in <folder>."""
    try:
        fd, path = tempfile.mkstemp(prefix="%s%s-" % (TEMP_PREFIX, kind), dir=folder)
        with os.fdopen(fd, "wb") as w:
            w.write(data)
    except OSError as e:
        raise Fail(2, "no temporary file could be made: %s" % e)
    return path


def tree_record(f, repo, when, out, session, given=None):
    guard(load(f), session, "tree-record")
    top, own, why = git_line(repo, "rev-parse", "--show-toplevel"), None, ""
    if given is None:
        for _ in (1, 2):
            code, data, why = beside("tree-snapshot.py", "snapshot", "--dir", top or repo, cwd=repo)
            if code == 0:
                os.makedirs(durable_dir(f), exist_ok=True)
                own = given = temp_file("tree", durable_dir(f), data)
                break
    try:
        if given is None:
            line = "No tree record could be made %s: %s. A later resume compares the tree with the record before it." % (when, why)
            cmd_append(f, ["assumptions", json.dumps(line)], None, session)
            say(out, line + "\n")
            return
        cmd_persist(f, ["tree.snapshot", given], _Quiet(), session)
        head = git_line(repo, "rev-parse", "-q", "--verify", "HEAD")
        cmd_set(f, ["tree", json.dumps({"head": head, "when": when})], None, _Quiet(), session)
    finally:
        if own:
            os.unlink(own)


def cmd_tree_record(f, repo, args, out, session):
    if len(args) not in (1, 3) or args[1:2] not in ([], ["--snapshot"]) or not WHEN.fullmatch(args[0]):
        raise Fail(2, 'tree-record takes "before <action>" or "after <action>" and, if any, --snapshot <file>; an action is '
                      "one of " + ACTIONS.replace("(?:", "(").replace("|", " | "))
    tree_record(f, repo, args[0], out, session, args[2] if args[1:] else None)


def guard_first(d):
    """What /implement's Fable escalation guard reads, where it has to settle before a dispatch; else None."""
    block = ((d.get("routing") or {}).get("block")) or {}
    escalation = d.get("fable_escalation") or {}
    if (d.get("class") != "HIGH-RISK" or escalation.get("choice") is not None or (d.get("run_flags") or {}).get("enforced_model")
            or re.match(r"claude-(fable|mythos)-", str(block.get("current_model")))):
        return None
    return {"class": d.get("class"), "fable_escalation": escalation, "run_flags": d.get("run_flags"), "routing.block": block}


def options(args, takes, flags=()):
    """{option: value} of <args>, each of <takes> with a value, each of <flags> alone; Fail(2) otherwise."""
    got, i = {}, 0
    while i < len(args):
        if args[i] in flags:
            got[args[i]], i = True, i + 1
        elif args[i] in takes and i + 1 < len(args):
            got[args[i]], i = args[i + 1], i + 2
        else:
            raise Fail(2, "%s does not belong here -- it takes %s" % (show(args[i]), ", ".join([*takes, *flags]) or "no option"))
    return got


def scalar(v):
    """<v> for the request: a plain word or path as it stands, anything else as JSON."""
    return v if isinstance(v, str) and re.fullmatch(r"[^\s\"'#\[{:,&*!|>%@`-][^\n\r\t\"#:]*(?<! )", v) else json.dumps(v, ensure_ascii=False)


def request(d, top, mode, steps, diff, failure, two, report, note):
    """The `## Code Writer Request` of references/handoff/code-writer.md, filled from the file."""
    spec, block, files = d.get("spec_context") or {}, (d.get("routing") or {}).get("block") or {}, d.get("files") or {}
    lines = ["## Code Writer Request", "mode: " + mode, "plan_file: " + scalar(files.get("plan_file") or "none"),
             "steps: " + ("none" if mode == "fix" else json.dumps(steps))]

    def many(name, entries):
        lines.append("%s:%s" % (name, "" if entries else " none"))
        for first, *more in entries:
            lines.append("  - " + first)
            lines.extend("    " + m for m in more)

    many("spec_paths", [[scalar(p)] for p in [*(spec.get("spec_paths") or []), *(spec.get("ard_paths") or [])]])
    lines += ["summary_file: " + scalar(files.get("summary_file") or "none"), "repo_root: " + scalar(top),
              "diff_so_far: " + scalar(diff or "none")]
    many("earlier_reports", [["report: " + scalar(e["report"]), *(["plan: " + e["plan"]] if two and e.get("plan") else []),
                              *(["answer: " + json.dumps(e["answer"], ensure_ascii=False)] if e.get("answer") is not None else [])]
                             for e in d.get("step_groups") or [] if e.get("status") not in (None, "failed") and e.get("report")])
    many("patches", [["patch: " + scalar(p.get("patch")), "outcome: " + str(p.get("outcome")),
                      *(["files: " + json.dumps(p.get("files"), ensure_ascii=False)] if p.get("outcome") == "applied" else [])]
                     for p in d.get("patches") or []])
    bug = d.get("task_shape") == "bug"
    dirty = [e.get("path") if isinstance(e, dict) else e for e in d.get("pre_existing_dirty") or []]
    lines += ["task_shape: " + ("bug" if bug else "none"), "class: " + str(d.get("class")),
              "scratch_checkout: " + ("HEAD" if bug and mode == "step" else "none"),
              "pre_existing_dirty: " + (json.dumps(dirty, ensure_ascii=False) if dirty else "none"),
              "failure_input: " + scalar(failure or "none"), "model_routing:"]
    lines += ["  %s: %s" % (k, scalar(block[k])) for k in ("classification", "implementation_model", "enforced_model", "routing")
              if block.get(k) is not None]
    lines.append("report_file: " + scalar(report))
    if note:
        lines.append("Resume note: An earlier attempt may have partly edited the files this task covers; read them as they stand "
                     "and complete the work.")
    return ("\n".join(lines) + "\n").encode("utf-8", "surrogateescape")


def request_file(report):
    """The path of the request that goes with <report>: the two differ in one word."""
    folder, name = os.path.split(report)
    return os.path.join(folder, name.replace(TEMP_PREFIX + "code-", TEMP_PREFIX + "request-", 1))


def cmd_before(f, repo, args, out, session):
    if args[:1] != ["code-writer"]:
        raise Fail(2, "before-dispatch takes code-writer, then its options; another agent's dispatch takes a tree-record")
    o = options(args[1:], ("--steps", "--attempt", "--tmp"), ("--resume-note",))
    if ("--steps" in o) == ("--attempt" in o):
        raise Fail(2, "before-dispatch code-writer takes one of --steps '<json list>' and --attempt <n>|directed")
    mode, steps, attempt = "step", [], None
    if "--steps" in o:
        steps = parse(o["--steps"], "the value for --steps")
        if not isinstance(steps, list) or not steps:
            raise Fail(2, "--steps takes a JSON list of the plan's step numbers, as [3, 4]")
    else:
        mode, attempt = "fix", o["--attempt"]
        if attempt != "directed" and not re.fullmatch(r"[1-9][0-9]*", attempt):
            raise Fail(2, "--attempt takes the attempt's number, or directed")
        attempt = attempt if attempt == "directed" else int(attempt)
    d = load(f)
    guard(d, session, "before-dispatch")
    first = guard_first(d)
    if first:
        emit(out, first)
        raise Fail(10, "the Fable escalation guard settles first -- nothing was written; make this call again once it has")
    files, spec = d.get("files") or {}, d.get("spec_context") or {}
    if not d.get("coding_model") or not files.get("plan_file"):
        raise Fail(2, "the file holds no %s yet" % ("plan_file" if d.get("coding_model") else "coding_model"))
    failure = files.get("failure_file") if mode == "fix" else None
    if mode == "fix" and not failure:
        raise Fail(2, "a fix attempt needs files.failure_file: write what broke, and record its path, first")
    named_here = [files["plan_file"], failure, files.get("summary_file"), *(spec.get("spec_paths") or []), *(spec.get("ard_paths") or []),
                  *(e["report"] for e in d.get("step_groups") or [] if e.get("status") not in (None, "failed") and e.get("report"))]
    for p in named_here:
        if p and not os.path.exists(p):
            say(out, "%s\n" % p)
            raise Fail(6, "a path the request names is not there: %s" % show(p))
    top = git_line(repo, "rev-parse", "--show-toplevel")
    folder, left_out, diff = o.get("--tmp"), [], None
    if d.get("step_groups") or any(p.get("outcome") == "applied" for p in d.get("patches") or []):
        base = d.get("pre_edit_tree")
        code, data, why = beside("review-diff.py", *(["--base", base] if base else []), cwd=top)
        if code == 0:
            diff = temp_file("partial", folder, data)
            cmd_set(f, ["files.partial_diff_file", json.dumps(diff)], None, _Quiet(), session)
        else:
            left_out.append("diff_so_far: it could not be captured: " + why)
    with open(files["plan_file"], encoding="utf-8", errors="replace") as r:
        two = any(line.rstrip() == RE_PLAN for line in r)
    report = temp_file("code", folder)
    tree_record(f, repo, "before dispatch:code-writer", _Quiet(), session)
    if d.get("step_groups") and d["step_groups"][-1].get("status") is None:
        cmd_set(f, ["step_groups.-1.status", '"failed"'], None, _Quiet(), session)
    cmd_append(f, ["step_groups", json.dumps({
        "steps": steps, "plan": None if mode == "fix" else "re-plan" if two else "first", "attempt": attempt, "status": None,
        "report": report, "answer": None, "left_to_caller": [], "model": d["coding_model"]})], None, session)
    path = request_file(report)
    with open(path, "xb") as w:
        w.write(request(d, top, mode, steps, diff, failure, two, report, "--resume-note" in o))
    emit(out, {"request": path, "report": report, "model": d["coding_model"], "left_out": left_out})


def uncommented(text):
    """<text> without the HTML comments that open and close in one line, outside a code span. One that only opens there can
    be an item's own words, as in a project of templates, and what follows it is still the report."""
    return re.sub(r"(`+[^`\n]*`+)|<!--[^\n]*?-->", lambda m: m.group(1) or "", text)


def section(text, name):
    """What stands under `### <name>` of a report, None where it has no such heading; an HTML comment is no text."""
    m = re.search(r"(?ms)^### %s[ \t]*$\n?(.*?)(?=^#{2,3} |\Z)" % re.escape(name), uncommented(text))
    return m and m.group(1).strip()


def is_none(item):
    return re.sub(r"[_*.`]", "", item).strip().lower() in ("", "none", "or none")


def listed(text, name):
    """The items under `### <name>`, a line that goes on below its item joined to it; none where it says none."""
    items = []
    for line in (section(text, name) or "").split("\n"):
        if line.startswith("- "):
            items.append(line[2:].strip())
        elif line.strip() and items:
            items[-1] += " " + line.strip()
    return [i for i in items if not is_none(i)]


def field(text, name):
    """The value of a report's `- **<name>**:` line, None where there is no such line."""
    m = re.search(r"(?m)^- \*\*%s\*\*:[ \t]*(.*)$" % re.escape(name), uncommented(text))
    return m and m.group(1).strip()


def unreadable(text, status, entry, risk):
    """Why the report is no answer with <status>, by references/handoff/code-writer.md; "" where it is one."""
    fix = entry.get("attempt") is not None
    if status not in ("done", "needs_decision", "trigger", "blocked"):
        return "the reply carries none of the four statuses"
    if not re.search(r"(?m)^## Code Writer Report[ \t]*$", text):
        return "the report file holds no ## Code Writer Report"
    if (field(text, "Status") or "").split(" ")[0] != status:
        return "the report's Status is not the reply's %s" % status
    if status == "done" and fix and section(text, "Not fixed") is None:
        return "a fix attempt's report has no ### Not fixed"
    if status == "done" and not fix:
        steps = field(text, "Steps") or ""
        missing = [n for n in entry.get("steps") or [] if not re.search(r"(?<![\w.])%s(?![\w.])" % re.escape(str(n)), steps)]
        if not re.search(r"coded|left to the caller", steps):
            return "its Steps line marks no step"
        if missing and not re.search(r"\d\s*(?:-|\u2013|to)\s*\d|\ball\b", steps):
            return "its Steps line leaves out step %s" % ", ".join(map(str, missing))
    if status == "needs_decision" and not 2 <= len(re.findall(r"(?m)^\d+\. ", section(text, "Decision") or "")) <= 4:
        return "its ### Decision has no two to four options"
    if status == "trigger" and (fix or risk or not section(text, "Trigger")):
        return "a trigger does not belong here" if fix or risk else "it has no ### Trigger"
    if status == "blocked" and not section(text, "Blocked"):
        return "it has no ### Blocked"
    if status == "blocked" and fix and not section(text, "Blocked").startswith("Unreadable:"):
        return "a fix attempt is blocked by an unreadable input alone"
    return ""


def cmd_after(f, repo, args, out, session):
    if args[:1] != ["code-writer"]:
        raise Fail(2, "after-dispatch takes code-writer, then --status; another agent's dispatch takes a tree-record")
    status = options(args[1:], ("--status",)).get("--status")
    if status is None:
        raise Fail(2, "after-dispatch code-writer takes --status <the reply's word>, or --status none")
    d = load(f)
    guard(d, session, "after-dispatch")
    entry = (d.get("step_groups") or [{}])[-1]
    if not entry or entry.get("status") is not None:
        raise Fail(2, "no dispatch waits for its return: the last step_groups entry %s" % (
            "has the status %s" % entry["status"] if entry else "is missing"))
    tree_record(f, repo, "after dispatch:code-writer", _Quiet(), session)
    try:
        with open(entry["report"], encoding="utf-8", errors="replace") as r:
            text = r.read()
    except OSError as e:
        text, why = "", "the report file cannot be read: %s" % e.strerror
    else:
        why = unreadable(text, status, entry, d.get("class") in ("SIGNIFICANT", "HIGH-RISK"))
    who = "attempt %s" % entry["attempt"] if entry.get("attempt") is not None else "steps %s" % ", ".join(
        map(str, entry.get("steps") or []))
    if why:
        cmd_set(f, ["step_groups.-1.status", '"failed"'], None, _Quiet(), session)
        got = {"status": "failed", "readable": False, "why": why}
    else:
        cmd_persist(f, ["step_groups.-1.report", entry["report"]], _Quiet(), session)
        lacked = field(text, "Degraded inputs") or "none"
        notes = ["Known limit, accepted: %s" % x for x in listed(text, "Known limits")] + listed(text, "Settled by the run") + ([] if is_none(lacked) else [
            "code-writer (%s) worked without %s, which it could not read" % (who, lacked)])
        runs = ["%s (in the scratch checkout of HEAD)" % r for r in listed(text, "Runs")]
        more = [w for key, items in (("assumptions", notes), ("report.commands_run", runs + listed(text, "Tool runs")))
                for item in items for w in (key, json.dumps(item))]
        if more:
            cmd_append(f, more, None, session)
        cmd_set(f, ["step_groups.-1.status", json.dumps(status)], None, _Quiet(), session)
        got = {"status": status, "readable": True, "steps": field(text, "Steps"),
               "install_scripts": field(text, "Install scripts left to the caller")}
        got.update((key, listed(text, name)) for key, name in (
            ("out_of_scope", "Out of scope"), ("tool_runs", "Tool runs"), ("duplicates", "Duplicates"), ("not_fixed", "Not fixed")))
        got.update((name.lower(), section(text, name)) for name in ("Decision", "Trigger", "Blocked") if section(text, name))
    try:
        os.unlink(request_file(entry["report"]))
    except OSError:
        pass  # it goes with the run's other files, or was never made
    emit(out, got)


def cmd_remove(f, args, out, session):
    keep = set()
    i = 0
    while i < len(args):
        if args[i] == "--keep" and i + 1 < len(args):
            keep.add(os.path.abspath(args[i + 1]))
            i += 2
        else:
            raise Fail(2, "remove takes only --keep <path> options")
    if not guarded(f):
        raise Fail(4, "refusing to remove %s: not the run-state file's path" % f)
    dd = durable_dir(f)
    if not there(f) and not os.path.lexists(dd):  # nothing to remove: no lock made, nothing created
        say(out, "no run-state file at %s -- nothing else to remove\n" % f)
        return
    removed_file = False
    with locked(f):
        # the file tested again under the lock: one another call wrote while this one waited is guarded
        if there(f):
            removed_file = True
            remove_file(f, dd, keep, out, session)
        rescue(keep, f, dd, out)
        removed_dir = clear(dd)
    if removed_dir:
        say(out, "removed: %s\n" % dd)
    if removed_file:
        say(out, "removed: %s\n" % f)
    else:
        say(out, "no run-state file at %s -- nothing else to remove\n" % f)


def there(f):
    """True where something is at the file's path; 4 where it cannot be reached."""
    try:
        os.lstat(f)
        return True
    except FileNotFoundError:
        return False
    except OSError as e:
        raise Fail(4, "cannot reach the run-state file at %s: %s" % (f, e))


def remove_file(f, dd, keep, out, session):
    """Under the lock: the guard, the temp files the file names, then the file, leaving the tombstone."""
    try:
        d = load(f)
    except Fail:
        d = {}
    guard(d, session, "remove")
    paths = []
    files = d.get("files")
    if isinstance(files, dict):
        paths += [p for p in files.values() if isinstance(p, str)]
    for g in d.get("step_groups") or []:
        if isinstance(g, dict) and isinstance(g.get("report"), str):
            paths.append(g["report"])
    for v in d.get("reviews") or []:
        if isinstance(v, dict):
            paths += [v[k] for k in ("diff_file", "return_file") if isinstance(v.get(k), str)]
    for p in d.get("patches") or []:
        if isinstance(p, dict) and p.get("temp") is True and isinstance(p.get("path"), str):
            paths.append(p["path"])
    lineage = d.get("lineage")
    if isinstance(lineage, dict) and isinstance(lineage.get("check_file"), str):
        paths.append(lineage["check_file"])
    for p in paths:
        a = os.path.abspath(p)
        if inside(a, dd):
            continue  # the durable directory goes whole once cmd_remove has moved a --keep path in it out
        if a in keep:
            say(out, "kept: %s\n" % p)
        elif (os.path.basename(a).startswith(TEMP_PREFIX) and os.path.isfile(a)
              and not os.path.islink(a)):
            os.unlink(a)
            say(out, "removed: %s\n" % p)
        elif os.path.lexists(a):
            say(out, "left: %s -- not a %s* temp file\n" % (p, TEMP_PREFIX))
    held = d.get("session") if isinstance(d, dict) else None
    os.unlink(f)
    save(tombstone_path(f), {"session": session if held is None else held, "at": now()})


def rescue(keep, f, dd, out):
    """Move each --keep path inside the durable directory out beside the file, as
    implement-run.kept-<its name>, before the directory goes, printing `kept: <that path>`."""
    for a in sorted(keep):
        if inside(a, dd) and os.path.lexists(a) and not os.path.isdir(a):
            moved = os.path.join(os.path.dirname(f), "implement-run.kept-" + os.path.basename(a))
            os.replace(a, moved)
            say(out, "kept: %s\n" % moved)


VERBS = ("init", "open", "read", "peek", "set", "append", "persist", "tree-record", "before-dispatch", "after-dispatch", "remove",
         "redact-text")


class given_in:
    """The file --from names, read as stdin is: as UTF-8, a byte that is none kept."""

    def __init__(self, path):
        self.path = path

    def read(self):
        try:
            with open(self.path, encoding="utf-8", errors="surrogateescape") as r:
                return r.read()
        except (OSError, ValueError) as e:
            raise Fail(2, "the file --from names cannot be read: %s" % type(e).__name__)


def run(argv, stdin, out, repo=".", session=None):
    """One call; session is the caller's CLAUDE_CODE_SESSION_ID, None where it has none."""
    if argv[:1] == ["--repo"]:
        if len(argv) < 2:
            raise Fail(2, "--repo takes a directory")
        repo, argv = argv[1], argv[2:]
    if not argv:
        raise Fail(2, "usage: run-state.py [--repo <dir>] %s ..." % "|".join(VERBS))
    verb, args = argv[0], argv[1:]
    if verb not in VERBS:
        raise Fail(2, "unknown subcommand %s" % verb)
    if verb == "redact-text":
        if args:
            raise Fail(2, "usage: redact-text takes no argument")
        data = stdin.buffer.read().decode("utf-8", "surrogateescape") if hasattr(stdin, "buffer") else stdin.read()
        out.write(redact_text(data).encode("utf-8", "surrogateescape"))
        return
    if verb in ("init", "set", "append") and "--from" in (args if verb == "init" else args[:1]):
        i = args.index("--from")
        if len(args) != i + 2:
            raise Fail(2, "%s: --from takes one file, last in the call, and no pairs beside it" % verb)
        stdin, args = given_in(args[i + 1]), args[:i]
    f = state_path(repo)
    try:
        if verb == "init":
            cmd_init(f, args, stdin, out, session)
        elif verb == "open":
            cmd_open(f, args, out, session)
        elif verb == "read":
            cmd_read(f, args, out)
        elif verb == "peek":
            cmd_peek(f, args, out)
        elif verb == "set":
            cmd_set(f, args, stdin, out, session)
        elif verb == "append":
            cmd_append(f, args, stdin, session)
        elif verb == "persist":
            cmd_persist(f, args, out, session)
        elif verb == "tree-record":
            cmd_tree_record(f, repo, args, out, session)
        elif verb == "before-dispatch":
            cmd_before(f, repo, args, out, session)
        elif verb == "after-dispatch":
            cmd_after(f, repo, args, out, session)
        else:
            cmd_remove(f, args, out, session)
    except OSError as e:
        raise Fail(4, "%s: %s" % (f, e))


def utf8_argv(argv):
    """argv as UTF-8 whatever the locale: undo a locale decode back to bytes, then decode as UTF-8."""
    return [os.fsencode(a).decode("utf-8", "surrogateescape") for a in argv]


def install_step(check, text, plugin):
    """The two commands test-environment.md has a run put around an install, taken out of its text and run: what an install did to a
    tracked file is named, a submodule's among them, and what it made new, or only looked at, is not."""
    calls = [c for c in re.findall(r"`([^`]*)`", text) if "tree-snapshot.py" in c and "--tracked" in c]
    check("test-environment.md holds the two commands around an install", len(calls) == 2 and "compare" in calls[1])
    if len(calls) != 2:
        return
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, CLAUDE_PLUGIN_ROOT=plugin, TMPDIR=tmp, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

        def git(at, *args):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "maintenance.auto=false", "-C", at, *args],
                           env=env, check=True, capture_output=True)

        def write(at, name, text):
            with open(os.path.join(at, name), "w", encoding="utf-8") as fh:
                fh.write(text)

        def made(at):
            git(tmp, "init", "-q", at)
            for key, value in (("clean", "tr a-z A-Z"), ("smudge", "tr A-Z a-z")):
                git(at, "config", "filter.up." + key, value)
            write(at, ".gitattributes", "*.bin filter=up\n")
            for name in ("a.bin", "b.txt"):
                write(at, name, "one\n")

        def touch(at):
            os.utime(os.path.join(at, "a.bin"), ns=(10**18 + 1,) * 2)

        nothing = lambda top, sub: None
        for name, before, install, want in (
                ("new files alone", nothing, lambda top, sub: (write(top, "new", "x"), write(sub, "new", "x")), []),
                ("your edits, left as they were", lambda top, sub: (write(top, "b.txt", "mine\n"), write(sub, "a.bin", "mine\n")), nothing, []),
                ("a git status of its own, over a touched file", lambda top, sub: (touch(top), touch(sub)), lambda top, sub: git(top, "status"), []),
                ("an edit", nothing, lambda top, sub: write(top, "b.txt", "its\n"), ["b.txt"]),
                ("your edit put back", lambda top, sub: write(top, "a.bin", "mine\n"), lambda top, sub: git(top, "checkout", "--", "a.bin"), ["a.bin"]),
                ("your edit committed", lambda top, sub: write(top, "a.bin", "mine\n"), lambda top, sub: git(top, "commit", "-qam", "x"), ["a.bin", "HEAD"]),
                ("a commit of its own", nothing, lambda top, sub: (write(top, "b.txt", "its\n"), git(top, "commit", "-qam", "x")), ["HEAD"]),
                ("your edit marked", lambda top, sub: write(top, "a.bin", "mine\n"), lambda top, sub: git(top, "update-index", "--assume-unchanged", "a.bin"), ["a.bin"]),
                ("a submodule reset over your edit", lambda top, sub: write(sub, "a.bin", "mine\n"), lambda top, sub: git(sub, "reset", "-q", "--hard"), ["sub"])):
            top = os.path.join(tmp, "it's " + name)
            sub = os.path.join(top, "sub")
            made(top)
            made(sub)
            for at in (sub, top):
                git(at, "add", "-A")
                git(at, "commit", "-qm", "one")
            before(top, sub)
            at = top.replace("'", "'\\''")
            first = subprocess.run(["bash", "-c", calls[0].replace("<repo>", at)], env=env, capture_output=True, text=True)
            install(top, sub)
            second = subprocess.run(["bash", "-c", calls[1].replace("<repo>", at).replace("<the first file>", first.stdout.strip())],
                                    env=env, capture_output=True, text=True)
            got = json.loads(second.stdout) if second.returncode == 0 else second.stderr
            got = [e["path"] for e in got["paths"] if e["changed"]] + ["HEAD"] * ("head" in got) if second.returncode == 0 else got
            check("around an install, %s: %s" % (name, got), first.returncode == 0 and got == want)
            os.unlink(first.stdout.strip())  # which the run does by the text's third command
        gone = subprocess.run(["bash", "-c", calls[0].replace("<repo>", os.path.join(tmp, "nowhere"))], env=env, capture_output=True, text=True)
        check("around an install, no snapshot leaves no file", gone.returncode != 0 and not gone.stdout and not [
            n for n in os.listdir(tmp) if n.startswith("dw-env-tracked-")])


def clone_places(check, text):
    """The command implement.md has a run make before its question about missing code, taken out of its text and run: it prints
    the value and the folder that holds this repository where the value does not list that folder, and nothing where it does."""
    calls = [c for c in re.findall(r"`([^`]*)`", text) if "--show-toplevel" in c and "REPOS_PATH:-/workspace" in c]
    check("implement.md holds the one command on where the clones are", len(calls) == 1)
    if len(calls) != 1:
        return
    with tempfile.TemporaryDirectory() as tmp:
        here = os.path.join(os.path.realpath(tmp), "it's here")
        inside = os.path.join(here, "shop", "src")
        os.makedirs(inside)
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        env.pop("REPOS_PATH", None)
        subprocess.run(["git", "init", "-q", os.path.join(here, "shop")], env=env, check=True, capture_output=True)
        for name, value, want in (
                ("the one folder listed", here, []),
                ("listed between two others", "/a:%s:/b" % here, []),
                ("not listed", "/a:/b", ["/a:/b", here]),
                ("a longer path that opens the same", here + "/shop", [here + "/shop", here]),
                ("REPOS_PATH empty", "", ["/workspace", here]),
                ("REPOS_PATH unset", None, ["/workspace", here])):
            got = subprocess.run(["bash", "-c", calls[0]], cwd=inside, env=env if value is None else dict(env, REPOS_PATH=value),
                                 capture_output=True, text=True)
            check("where the clones are, %s: %s" % (name, got.stdout or got.stderr), got.returncode == 0 and got.stdout.splitlines() == want)


def selftest():
    import io
    failures = []
    checks = [0]

    def check(name, cond):
        checks[0] += 1
        if not cond:
            failures.append(name)

    said = [""]  # the last call's error message, "" where it succeeded

    def call(argv, stdin="", repo=None, session=None):
        # the session is passed, never read from the environment
        out = io.BytesIO()
        said[0] = ""
        try:
            run((["--repo", repo] if repo else []) + argv, io.StringIO(stdin), out, session=session)
            code = 0
        except Fail as e:
            code = e.code
            said[0] = str(e)
        return code, out.getvalue().decode("utf-8")

    def fresh(**over):
        # only what a caller holds: init gives every other key its default
        d = {"format": 2, "assumptions": ["seeded"]}
        d.update(over)
        return d

    def clean_env(**over):
        # a child's environment with no session in it, so main() writes as a null session unless told
        env = dict(os.environ)
        env.pop("CLAUDE_CODE_SESSION_ID", None)
        env.update(over)
        return env

    me = os.path.abspath(__file__)
    impl = os.path.join(os.path.dirname(os.path.dirname(me)), "commands", "implement.md")
    if os.path.isfile(impl):
        quoted = re.findall(r"which `run-state\.py`'s `KEYS` defines, and no other: `([^`]+)`",
                            open(impl, encoding="utf-8").read())
        check("implement.md quotes KEYS exactly", quoted == [KEYS_LINE])
        plugin = os.path.dirname(os.path.dirname(me))
        install_step(check, open(os.path.join(plugin, "references", "test-environment.md"), encoding="utf-8").read(), plugin)
        clone_places(check, open(impl, encoding="utf-8").read())

    with tempfile.TemporaryDirectory() as tmp:
        repo = os.path.join(tmp, "r [x] q")
        subprocess.run(["git", "init", "-q", repo], check=True)
        subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t",
                        "-c", "commit.gpgsign=false", "-c", "maintenance.auto=false", "commit", "-q", "--no-verify",
                        "--allow-empty", "-m", "x"], check=True)
        f = state_path(repo)
        here = os.path.dirname(f)
        check("path is the git path", f.endswith(os.path.join(".git", "dev-workflows", "implement-run.json")))

        check("open with no file exits 1", call(["open", "Phase 1.5"], repo=repo)[0] == 1)
        code, out = call(["init"], json.dumps(fresh()), repo)
        check("init creates", code == 0 and os.path.isfile(f) and "moved aside" not in out)
        d = json.load(open(f, encoding="utf-8"))
        check("init keeps the seeded assumptions", d["assumptions"] == ["seeded"])
        check("init holds every key in KEYS, and no other", list(d) == [k for k, _ in KEYS])
        check("init gives an omitted key its default", d["deferred"] == [] and d["step_groups"] == []
              and d["clean_finish"] is True and d["replans_used"] == 0 and d["phase"] == "Phase 1.4"
              and d["session_branch_lift"] is False and d["test_decision"] is None)
        check("init gives an omitted object its members' defaults",
              d["files"] == dict((m, None) for m in dict(KEYS)["files"])
              and d["report"] == {"commands_run": [], "maintenance": [], "notices": [], "phase1_tasks": [],
                                  "confirmed_cause": None, "missing_code": []})
        check("init defaults pieces and reviews to empty lists", d["pieces"] == [] and d["reviews"] == [])
        check("init defaults check_run_answers to an empty list", d.get("check_run_answers") == [])
        cra = {"path": "core dump.log", "answer": "Commit them with the change"}
        code, _ = call(["append", "check_run_answers", json.dumps(cra)], repo=repo)
        check("append records a check run's answer for a later stop", code == 0
              and json.load(open(f, encoding="utf-8")).get("check_run_answers") == [cra])
        pe = {"name": "p", "files": ["a.py"], "contract": ["c"]}
        re_ = {"round": "first", "scope": "piece:p", "paths": ["a.py"], "diff_file": None,
               "return_file": None, "verdict": None}
        code, _ = call(["init"], json.dumps(fresh(pieces=[pe], reviews=[re_])), repo)
        d2 = json.load(open(f, encoding="utf-8"))
        check("init accepts a pieces entry and a reviews entry", code == 0 and d2["pieces"] == [pe]
              and d2["reviews"] == [re_])
        check("init refuses pieces given as a string", call(["init"], json.dumps(fresh(pieces="x")), repo)[0] == 3)
        check("init refuses a non-object", call(["init"], "[1]", repo)[0] == 2)
        check("init refuses a format other than 2", call(["init"], json.dumps(fresh(format=1)), repo)[0] == 2)

        # a nested member default: a given object keeps its members and takes the rest's defaults
        task_x = os.path.join(tmp, "dw-impl-task-x")
        code, _ = call(["init"], json.dumps(fresh(files={"task_description_file": task_x},
                                                  report={"phase1_tasks": ["t"]})), repo)
        d = json.load(open(f, encoding="utf-8"))
        check("init gives an omitted member its default", code == 0
              and d["files"]["task_description_file"] == task_x and d["files"]["plan_file"] is None
              and d["report"]["phase1_tasks"] == ["t"] and d["report"]["notices"] == []
              and d["report"]["confirmed_cause"] is None and d["report"]["missing_code"] == [])

        # init validates before it moves anything aside: an unknown key or member, or a wrong type, exits 3
        before = sorted(os.listdir(here))
        code, _ = call(["init"], json.dumps(fresh(defered=[])), repo)
        check("init refuses an unknown key, moving nothing", code == 3 and sorted(os.listdir(here)) == before)
        check("init refuses an unknown member", call(["init"], json.dumps(fresh(files={"plan": "x"})), repo)[0] == 3)
        code, _ = call(["init"], json.dumps(fresh(deferred="x")), repo)
        check("init refuses a list given as a string, moving nothing", code == 3
              and sorted(os.listdir(here)) == before)
        check("init refuses an object given as a list", call(["init"], json.dumps(fresh(files=[])), repo)[0] == 3)
        check("init refuses a member of the wrong type",
              call(["init"], json.dumps(fresh(clarifications={"settled": "x"})), repo)[0] == 3)
        check("init refuses a boolean given as a string",
              call(["init"], json.dumps(fresh(clean_finish="true")), repo)[0] == 3)
        check("init refuses an integer given as a boolean",
              call(["init"], json.dumps(fresh(replans_used=True)), repo)[0] == 3)
        check("init takes any value where the default is null",
              call(["init"], json.dumps(fresh(run_flags={"skip_costs": False}, mode="direct")), repo)[0] == 0)

        # stale move-aside: at most one kept, and an unrelated name left alone
        open(os.path.join(here, "implement-run.json.stale-notes.txt"), "w").close()
        olds = ("implement-run.json.stale-20200101T000000Z", "implement-run.json.stale-20210101T000000Z")
        for old in olds:
            open(os.path.join(here, old), "w").close()
        code, out = call(["init"], json.dumps(fresh()), repo)
        stale = sorted(n for n in os.listdir(here) if STALE_RE.match(n))
        check("init moves the file aside", code == 0 and "moved aside: " in out)
        check("one stale file kept, the older ones removed", len(stale) == 1 and stale[0] not in olds)
        check("unrelated stale-named file left", os.path.exists(os.path.join(here, "implement-run.json.stale-notes.txt")))
        a = json.load(open(f, encoding="utf-8"))["assumptions"]
        check("move-aside named once, as an earlier run's, not resumed", len(a) == 2 and a[0] == "seeded"
              and a[1] == "Run-state file an earlier run left, not resumed, moved aside: %s"
              % os.path.join(here, stale[0]))

        # an unparseable file: its own code, and --recover names it as this run's own
        with open(f, "w", encoding="utf-8") as w:
            w.write("{broken")
        check("an unparseable file exits 5", call(["open", "Phase 2A"], repo=repo)[0] == 5)
        code, out = call(["init", "--recover"], json.dumps(fresh()), repo)
        a = json.load(open(f, encoding="utf-8"))["assumptions"]
        moved = [n for n in os.listdir(here) if STALE_RE.match(n)]
        check("--recover names this run's own file", code == 0 and "This run's run-state file" in a[-1]
              and "earlier run" not in a[-1])
        check("--recover names the file it moved aside", len(a) == 2 and len(moved) == 1
              and "none of it carried over, was moved aside as" in a[-1] and a[-1].endswith(moved[0]))

        # open sets phase and prints
        code, out = call(["open", "Phase 1.5"], repo=repo)
        check("open sets phase", code == 0 and json.loads(out)["phase"] == "Phase 1.5"
              and json.load(open(f, encoding="utf-8"))["phase"] == "Phase 1.5")

        # non-ASCII and a path holding " and \ round-trip; the file and the printed output unescaped
        weird = 'dir/ünï cöde "q" b\\c\tt.txt'
        entry = [{"path": weird, "fingerprint": "abc", "status": "??"}]
        code, _ = call(["set", "pre_existing_dirty", json.dumps(entry, ensure_ascii=False)], repo=repo)
        raw = open(f, encoding="utf-8").read()
        check("non-ASCII written as itself", code == 0 and "ünï cöde" in raw and "\\u00fc" not in raw)
        check("quote, backslash and tab escaped in the file", '\\"q\\" b\\\\c\\tt' in raw)
        code, out = call(["read", "pre_existing_dirty"], repo=repo)
        check("read prints non-ASCII unescaped", code == 0 and "ünï cöde" in out and "\\u00fc" not in out)
        check("path reads back unchanged", json.loads(out)[0]["path"] == weird)
        code, out = call(["open", "Phase 1.6"], repo=repo)
        check("open prints non-ASCII unescaped", code == 0 and "ünï cöde" in out and "\\u00fc" not in out)

        # the object in a file, --from, in place of stdin, for each verb that takes one
        held = os.path.join(tmp, "held")
        subprocess.run(["git", "init", "-q", held], check=True)
        given, kept = os.path.join(tmp, "given.json"), state_path(held)

        def put(text):
            with open(given, "w", encoding="utf-8") as w:
                w.write(text)
            return given

        def now_held():
            with open(kept, encoding="utf-8") as r:
                return json.load(r)
        code, _ = call(["init", "--from", put(json.dumps(fresh(**{"class": "MODERATE"})))], repo=held)
        check("init --from reads the object from a file (%s)" % said[0], code == 0 and now_held()["class"] == "MODERATE")
        if code:  # so that the rows below stand on a file
            call(["init"], json.dumps(fresh()), held)
        code, _ = call(["set", "--from", put('{"class": "HIGH-RISK", "assumptions": ["a\\nb"]}')], repo=held)
        check("set --from reads the object from a file, a line break in a text kept", code == 0 and now_held()["class"] == "HIGH-RISK"
              and now_held()["assumptions"] == ["a\nb"])
        code, _ = call(["append", "--from", put('{"assumptions": "c"}')], repo=held)
        check("append --from reads the object from a file", code == 0 and now_held()["assumptions"] == ["a\nb", "c"])
        code, _ = call(["init", "--resume", "--from", put('{"specs_git": null}')], repo=held)
        check("init --resume --from reads the object from a file", code == 0)
        for argv, text in ((["set", "--from", given], "[1]"), (["init", "--from", given], "no JSON"), (["set", "--from", given + ".gone"], "{}"),
                           (["set", "--from"], "{}"), (["set", "--from", given, "class", '"X"'], '{"class": "X"}')):
            before = now_held()
            put(text)
            code, _ = call(argv, repo=held)
            check("--from: %r over %r changes nothing and exits 2 (%d)" % (argv[:2], text, code), code == 2 and now_held() == before)
        call(["set", "--from", given + ".gone"], repo=held)
        check("a file --from cannot read is named by the reason alone (%s)" % said[0], "FileNotFoundError" in said[0] and "gone" not in said[0])
        # what an error says to correct is the file handed over, never standard input
        for argv, text in ((["init"], "no JSON"), (["init"], "[1]"), (["init", "--resume"], "no JSON"), (["init", "--resume"], "[1]"),
                           (["set"], "no JSON"), (["set"], "[1]"), (["append"], "[1]")):
            call(argv + ["--from", put(text)], repo=held)
            check("--from: %r over %r names the object handed (%s)" % (argv, text, said[0]), said[0] and "stdin" not in said[0]
                  and ("the object handed" in said[0] or "from the file --from names" in said[0]))
        # multi-key set: argv pairs and a stdin object, dotted keys
        plan_x = os.path.join(tmp, "dw-impl-plan-x")
        code, _ = call(["set", "class", '"SIGNIFICANT"', "files.plan_file", json.dumps(plan_x)], repo=repo)
        d = json.load(open(f, encoding="utf-8"))
        check("set takes several pairs", code == 0 and d["class"] == "SIGNIFICANT"
              and d["files"]["plan_file"] == plan_x)
        code, _ = call(["set"], json.dumps({"routing": {"block": {"classification": "HIGH-RISK"}, "history": ["a"]},
                                             "class": "HIGH-RISK", "coding_model": "m"}), repo)
        d = json.load(open(f, encoding="utf-8"))
        check("set takes a stdin object", code == 0 and d["class"] == "HIGH-RISK" and d["coding_model"] == "m"
              and d["routing"]["history"] == ["a"])
        check("set refuses a path through null", call(["set", "test_decision.command_hint", '"x"'], repo=repo)[0] == 2)
        before = open(f, encoding="utf-8").read()
        check("a bad value changes nothing", call(["set", "class", "not json"], repo=repo)[0] == 2
              and open(f, encoding="utf-8").read() == before)
        check("an odd pair list is refused", call(["set", "class"], repo=repo)[0] == 2)
        code, _ = call(["set", "clas", '"x"', "class", '"SIMPLE"'], repo=repo)
        check("set refuses an unknown key, changing nothing", code == 3
              and json.load(open(f, encoding="utf-8"))["class"] == "HIGH-RISK")
        check("set refuses an unknown member", call(["set", "files.plan", '"x"'], repo=repo)[0] == 3)

        # session_branch_created: null until a session-branch commit this run makes prints
        # created: true, then the <base short sha> specs-repo-git §8.2 says to carry, read for §6's line
        d = json.load(open(f, encoding="utf-8"))
        check("session_branch_created defaults to null", "session_branch_created" in d
              and d["session_branch_created"] is None)
        code, _ = call(["set", "session_branch_created", '"abc1234"'], repo=repo)
        rcode, out = call(["read", "session_branch_created"], repo=repo)
        check("session_branch_created is set and read back", code == 0 and rcode == 0
              and json.loads(out) == "abc1234"
              and json.load(open(f, encoding="utf-8"))["session_branch_created"] == "abc1234")

        # append: onto a list, onto null, into a list entry; an unknown key refused
        code, _ = call(["append", "deferred", '"one"', "deferred", '"two"'], repo=repo)
        d = json.load(open(f, encoding="utf-8"))
        check("append onto a list", code == 0 and d["deferred"] == ["one", "two"])
        code, _ = call(["append", "defered", '"three"'], repo=repo)
        check("append refuses a missing key", code == 3
              and json.load(open(f, encoding="utf-8"))["deferred"] == ["one", "two"])
        code, _ = call(["append", "code_repo_outcome", '"line"'], repo=repo)
        check("append onto null makes a one-element list", code == 0
              and json.load(open(f, encoding="utf-8"))["code_repo_outcome"] == ["line"])
        call(["append", "triage", json.dumps({"pass": "first", "followed_by": None})], repo=repo)
        code, _ = call(["append", "triage.-1.followed_by", '"review-fixer pass"'], repo=repo)
        d = json.load(open(f, encoding="utf-8"))
        check("append into the last list entry", code == 0 and d["triage"][-1]["followed_by"] == ["review-fixer pass"])
        check("append refuses a non-list", call(["append", "class", '"x"'], repo=repo)[0] == 2)
        # an array value is refused, never taken as one entry: argv and the stdin object alike
        two = [{"pass": "a", "followed_by": None}, {"pass": "b", "followed_by": None}]
        before = open(f, encoding="utf-8").read()
        code, _ = call(["append", "triage", json.dumps(two)], repo=repo)
        check("append refuses an array value, naming set and one value per pair, writing nothing", code == 2
              and "set triage" in said[0] and "one value per pair" in said[0]
              and open(f, encoding="utf-8").read() == before)
        code, _ = call(["append"], json.dumps({"triage": two}), repo)
        check("append's stdin object refuses an array value the same way", code == 2
              and "set triage" in said[0] and "one value per pair" in said[0]
              and open(f, encoding="utf-8").read() == before)
        code, _ = call(["append", "deferred", '"d"', "triage", json.dumps(two)], repo=repo)
        check("an array value in a later pair writes neither pair", code == 2
              and open(f, encoding="utf-8").read() == before)
        code, out = call(["read", "triage.0.pass"], repo=repo)
        check("read a list entry's member", code == 0 and json.loads(out) == "first")
        check("read refuses an unknown key", call(["read", "phasee"], repo=repo)[0] == 3)

        # set holds every value to KEYS, as init does: an object key's members merge, a slip changes nothing
        code, _ = call(["set", "files", '{"baseline_file": "x"}'], repo=repo)
        d = json.load(open(f, encoding="utf-8"))
        check("set merges an object key's members, the rest kept", code == 0 and d["files"]["baseline_file"] == "x"
              and d["files"]["plan_file"] == plan_x and list(d["files"]) == list(dict(KEYS)["files"]))
        call(["set", "files.baseline_file", "null", "deferred", "[]"], repo=repo)
        code, _ = call(["set"], json.dumps({"files": {"baseline_file": "x"}, "deferred": ["d"]}), repo)
        d = json.load(open(f, encoding="utf-8"))
        check("set's stdin object merges the same way", code == 0 and d["files"]["baseline_file"] == "x"
              and d["files"]["plan_file"] == plan_x and d["deferred"] == ["d"])
        before = open(f, encoding="utf-8").read()
        check("set refuses a member the key lacks, writing nothing",
              call(["set", "files", '{"bogus": 1}'], repo=repo)[0] == 3 and open(f, encoding="utf-8").read() == before)
        check("set refuses an object key given a string", call(["set", "files", '"x"'], repo=repo)[0] == 3)
        check("set refuses a boolean given as a string", call(["set", "clean_finish", '"no"'], repo=repo)[0] == 3)
        check("set refuses an integer given as a boolean", call(["set", "replans_used", "true"], repo=repo)[0] == 3)
        check("set refuses a member of the wrong type", call(["set", "spec_context.spec_paths", '"x"'], repo=repo)[0] == 3)
        code, _ = call(["set", "routing.block", '{"anything": 1}'], repo=repo)
        d = json.load(open(f, encoding="utf-8"))
        check("set takes any value where the default is null", code == 0 and d["routing"]["block"] == {"anything": 1}
              and d["routing"]["history"] == ["a"])
        before = open(f, encoding="utf-8").read()
        code, _ = call(["set", "class", '"MODERATE"', "replans_used", '"1"'], repo=repo)
        check("a wrong type in a later pair writes neither pair", code == 3 and open(f, encoding="utf-8").read() == before)
        code, _ = call(["set", "clean_finish", '"no"', "files.bogus", "1"], repo=repo)
        check("set names every slip in the call at once", code == 3 and "files.bogus" in said[0]
              and "clean_finish must be a boolean" in said[0])

        # the pairs form: the key written again before each value
        before = open(f, encoding="utf-8").read()
        code, _ = call(["append", "assumptions", '"a"', '"b"', '"c"'], repo=repo)
        check("a value where a key belongs exits 2, naming the repeat-the-key form, writing nothing", code == 2
              and "append assumptions '\"a\"' assumptions '\"b\"'" in said[0] and open(f, encoding="utf-8").read() == before)
        code, _ = call(["append", "assumptions", '"a"', '"b"'], repo=repo)
        check("an odd count exits 2, naming the repeat-the-key form", code == 2
              and "append assumptions '\"a\"' assumptions '\"b\"'" in said[0])
        check("a key opening with [ or { exits 2 before any lookup",
              call(["set", "[1]", '"x"'], repo=repo)[0] == 2 and call(["set", '{"class": 1}', '"x"'], repo=repo)[0] == 2)
        code, _ = call(["append", "assumptions", '"a"', "assumptions", '"b"'], repo=repo)
        check("append takes the key again before each value", code == 0
              and json.load(open(f, encoding="utf-8"))["assumptions"][-2:] == ["a", "b"])

        # a temp file a set stops naming is removed: dw-impl-, regular, named by none of the three after it
        def mk(name, where=tmp):
            p = os.path.join(where, name)
            open(p, "w").close()
            return p
        ra, rb = mk("dw-impl-return-a"), mk("dw-impl-return-b")
        call(["set", "files.review_return_file", json.dumps(ra)], repo=repo)
        code, out = call(["set", "files.review_return_file", json.dumps(rb)], repo=repo)
        check("a replaced file is removed, its replacement kept", code == 0 and not os.path.exists(ra)
              and os.path.exists(rb) and "removed: %s" % ra in out)
        pp = mk("dw-impl-plan-p")
        call(["set", "files.pending_plan_file", json.dumps(pp)], repo=repo)
        code, out = call(["set", "files.plan_file", json.dumps(pp), "files.pending_plan_file", "null"], repo=repo)
        check("plan promotion keeps the plan, now plan_file's", code == 0 and os.path.exists(pp) and out == "")
        pq = mk("dw-impl-plan-q")
        call(["set", "files.pending_plan_file", json.dumps(pq)], repo=repo)
        code, out = call(["set", "files.pending_plan_file", "null"], repo=repo)
        check("a file nulled that nothing else names is removed", code == 0 and not os.path.exists(pq)
              and "removed: %s" % pq in out)
        notes = mk("notes-n")
        call(["set", "files.summary_file", json.dumps(notes)], repo=repo)
        code, out = call(["set", "files.summary_file", "null"], repo=repo)
        check("a replaced file not named dw-impl- is left", code == 0 and os.path.exists(notes) and out == "")
        rep = mk("dw-impl-code-r")
        call(["set", "step_groups", json.dumps([{"steps": [1], "report": rep}]), "files.failure_file", json.dumps(rep)],
             repo=repo)
        code, out = call(["set", "files.failure_file", "null"], repo=repo)
        check("a file a step_groups report still names is kept", code == 0 and os.path.exists(rep) and out == "")
        target, link = mk("target-t"), os.path.join(tmp, "dw-impl-link-l")
        os.symlink(target, link)
        call(["set", "files.claims_file", json.dumps(link)], repo=repo)
        code, out = call(["set", "files.claims_file", "null"], repo=repo)
        check("a symlink is left", code == 0 and os.path.islink(link) and os.path.exists(target) and out == "")
        if hasattr(os, "geteuid") and os.geteuid() != 0:
            ro = os.path.join(tmp, "ro")
            os.mkdir(ro)
            stuck = mk("dw-impl-stuck-s", ro)
            call(["set", "files.failure_file", json.dumps(stuck)], repo=repo)
            os.chmod(ro, 0o500)
            try:
                code, out = call(["set", "files.failure_file", "null"], repo=repo)
            finally:
                os.chmod(ro, 0o700)
            check("a removal that fails is printed left:, the call exiting 0", code == 0 and os.path.exists(stuck)
                  and out.startswith("left: %s -- " % stuck)
                  and json.load(open(f, encoding="utf-8"))["files"]["failure_file"] is None)

        # the lock: parallel appends keep every entry
        procs = [subprocess.Popen([sys.executable, me, "--repo", repo, "append", "report.notices", json.dumps("n%d" % i)],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=clean_env())
                 for i in range(24)]
        codes = [p.wait() for p in procs]
        notices = json.load(open(f, encoding="utf-8"))["report"]["notices"]
        check("parallel appends keep every entry", codes == [0] * 24
              and sorted(notices) == sorted("n%d" % i for i in range(24)))

        # input as UTF-8 under a C locale, UTF-8 mode off: argv and stdin
        env = clean_env(LC_ALL="C", LANG="C", PYTHONUTF8="0", PYTHONIOENCODING="")
        env.pop("PYTHONIOENCODING")
        r1 = subprocess.run([sys.executable, me, "--repo", repo, "set", "branch", json.dumps("feat/ünï", ensure_ascii=False)],
                            env=env, capture_output=True)
        r2 = subprocess.run([sys.executable, me, "--repo", repo, "set"], env=env, capture_output=True,
                            input=json.dumps({"stash_ref": "stash ünï"}, ensure_ascii=False).encode("utf-8"))
        r3 = subprocess.run([sys.executable, me, "--repo", repo, "read", "branch"], env=env, capture_output=True)
        d = json.load(open(f, encoding="utf-8"))
        check("argv read as UTF-8 under LC_ALL=C", r1.returncode == 0 and d["branch"] == "feat/ünï")
        check("stdin read as UTF-8 under LC_ALL=C", r2.returncode == 0 and d["stash_ref"] == "stash ünï")
        check("output written as UTF-8 under LC_ALL=C", r3.returncode == 0 and "feat/ünï".encode("utf-8") in r3.stdout)

        # OSError: its own code, never 1
        os.chmod(f, 0)
        unreadable = not os.access(f, os.R_OK)
        if unreadable:
            check("an unreadable file exits 4, not 1", call(["read"], repo=repo)[0] == 4)
        os.chmod(f, 0o600)

        # a byte of a file's name that is no UTF-8: kept, whichever way it is given -- raw in argv and on stdin, and as
        # the \udcXX escape tree-snapshot.py prints it by -- and printed as that escape by every call after it
        path = "caf\udce9.txt"
        for how, argv, given in (
                ("raw in argv", ["set", "pre_existing_dirty", b'[{"path": "caf\xe9.txt"}]'], b""),
                ("escaped in argv", ["set", "pre_existing_dirty", '[{"path": "caf\\udce9.txt"}]'], b""),
                ("raw on stdin", ["set"], b'{"pre_existing_dirty": [{"path": "caf\xe9.txt"}]}'),
                ("escaped on stdin", ["set"], b'{"pre_existing_dirty": [{"path": "caf\\udce9.txt"}]}')):
            for env in (clean_env(), dict(clean_env(), LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")):
                call(["set", "pre_existing_dirty", "null"], repo=repo)
                r = subprocess.run([sys.executable, me, "--repo", repo] + argv, input=given, capture_output=True, env=env)
                r2 = subprocess.run([sys.executable, me, "--repo", repo, "open", "Phase 1.5"], capture_output=True, env=env)
                check("a name that is no UTF-8, %s, is kept" % how, (r.returncode, r2.returncode) == (0, 0)
                      and json.loads(r2.stdout.decode("utf-8"))["pre_existing_dirty"] == [{"path": path}]
                      and json.load(open(f, encoding="utf-8"))["pre_existing_dirty"] == [{"path": path}])
        r = subprocess.run([sys.executable, me, "--repo", repo, "append", "deferred", b'"caf\xe9"'], capture_output=True, env=clean_env())
        check("append keeps one too", r.returncode == 0 and json.load(open(f, encoding="utf-8"))["deferred"][-1] == "caf\udce9")
        note = os.path.join(repo, path)
        try:
            open(note, "w").close()
        except OSError:  # a file system that takes no such name, as macOS's
            note = None
        if note:
            r = subprocess.run([sys.executable, me, "--repo", repo, "persist", b"note:" + os.fsencode(note), os.fsencode(note)],
                               capture_output=True, env=clean_env())
            held = json.load(open(f, encoding="utf-8"))["durable"].get("note:" + note) or {}
            check("persist copies a note of such a name", r.returncode == 0 and held.get("of") == note and os.path.isfile(held["copy"]))
            os.unlink(note)
            linked = os.path.join(os.path.dirname(repo), "w\udce9")  # git names a linked worktree's file by its whole path
            subprocess.run(["git", "-C", repo, "worktree", "add", "-q", "--detach", linked], check=True, capture_output=True)
            inner = subprocess.run([sys.executable, me, "--repo", os.fsencode(linked), "init"], input=b"{}", capture_output=True, env=clean_env())
            outer = subprocess.run([sys.executable, me, "--repo", os.fsencode(linked), "peek"], capture_output=True, env=clean_env())
            check("a worktree in a folder of such a name has its file", (inner.returncode, outer.returncode) == (0, 0))
            subprocess.run(["git", "-C", repo, "worktree", "remove", "--force", linked], check=True, capture_output=True)
        call(["set", "pre_existing_dirty", "null"], repo=repo)
        r = subprocess.run([sys.executable, me, "--repo", repo, "read", b"files.\xff"], capture_output=True,
                           env=clean_env())
        check("an invalid-UTF-8 key exits 3, shown as \\xff", r.returncode == 3
              and b"files.\\xff" in r.stderr and b"udcff" not in r.stderr)

        # an unreadable directory on the path: 4, never 1
        if hasattr(os, "geteuid") and os.geteuid() != 0:
            os.chmod(here, 0o600)
            try:
                code_open = call(["open", "Phase 2A"], repo=repo)[0]
                code_read = call(["read"], repo=repo)[0]
                code_rm = call(["remove"], repo=repo)[0]
            finally:
                os.chmod(here, 0o700)
            check("an unreachable file exits 4, not 1", (code_open, code_read, code_rm) == (4, 4, 4))
            check("the file survives an unreachable remove", os.path.isfile(f))

        # a call with no file creates nothing
        repo2 = os.path.join(tmp, "bare")
        subprocess.run(["git", "init", "-q", repo2], check=True)
        f2 = state_path(repo2)
        codes = [call(c, s, repo2)[0] for c, s in ((["open", "Phase 2A"], ""), (["read"], ""),
                                                    (["set", "class", '"X"'], ""), (["append", "deferred", '"x"'], ""),
                                                    (["set"], '{"class": "X"}'), (["remove"], ""))]
        check("a call with no file exits 1, remove 0", codes == [1, 1, 1, 1, 1, 0])
        check("a call with no file creates nothing", not os.path.exists(os.path.dirname(f2)))

        # guarded remove: temp files named, a --keep path, a non-temp path left, then the file
        def mk(name):
            p = os.path.join(tmp, name)
            open(p, "w").close()
            return p
        plan, summ, kept = mk("dw-impl-plan-1"), mk("dw-impl-summary-1"), mk("dw-impl-diff-1")
        report, patch, user = mk("dw-impl-step-1"), mk("dw-impl-patch-1"), mk("notes.md")
        lineage_check = mk("dw-impl-lineage-1")
        call(["set", "lineage", json.dumps({"check_file": lineage_check, "line": "Lineage: current"})], repo=repo)
        files = {m: None for m in dict(KEYS)["files"]}
        files.update({"plan_file": plan, "summary_file": summ, "test_diff_file": kept, "review_file": user})
        call(["set", "files", json.dumps(files),
              "step_groups", json.dumps([{"steps": [1], "status": "done", "report": report}]),
              "patches", json.dumps([{"path": patch, "temp": True, "outcome": "applied"},
                                     {"path": user, "temp": False, "outcome": "refused"}])], repo=repo)
        code, out = call(["remove", "--keep", kept], repo=repo)
        check("remove succeeds", code == 0 and not os.path.exists(f))
        check("remove takes the temp files", not any(os.path.exists(p) for p in (plan, summ, report, patch)))
        check("remove takes lineage.check_file", not os.path.exists(lineage_check))
        check("remove keeps a --keep path", os.path.exists(kept))
        check("remove leaves a non-temp path", os.path.exists(user) and "left: %s" % user in out)
        check("stale file survives remove", len([n for n in os.listdir(here) if STALE_RE.match(n)]) == 1)
        check("remove with no file is a no-op", call(["remove"], repo=repo)[0] == 0)

        # the check run's two snapshot files: files members, a fresh one replacing the last
        sb1, sa1, sb2 = mk("dw-impl-snapshot-1"), mk("dw-impl-snapshot-2"), mk("dw-impl-snapshot-3")
        check("files holds snapshot_before and snapshot_after",
              {"snapshot_before", "snapshot_after"} <= set(dict(KEYS)["files"]))
        call(["init"], json.dumps(fresh()), repo)
        code, _ = call(["set", "files.snapshot_before", json.dumps(sb1),
                        "files.snapshot_after", json.dumps(sa1)], repo=repo)
        check("set takes the snapshot paths", code == 0)
        code, out = call(["set", "files.snapshot_before", json.dumps(sb2)], repo=repo)
        check("a fresh snapshot_before removes the one it replaces", code == 0 and not os.path.exists(sb1)
              and "removed: %s" % sb1 in out and os.path.exists(sa1))
        code, out = call(["remove"], repo=repo)
        check("remove takes both snapshot files", code == 0 and not os.path.exists(sb2)
              and not os.path.exists(sa1))

        # reviews' diff and return files: set and remove take them like a files member
        rd1, rr1, rd2, rr2 = (mk("dw-impl-diff-1"), mk("dw-impl-return-1"),
                              mk("dw-impl-diff-2"), mk("dw-impl-return-2"))
        call(["init"], json.dumps(fresh()), repo)
        call(["set", "reviews", json.dumps([
            {"round": "first", "scope": "piece:p", "paths": ["a.py"], "diff_file": rd1, "return_file": rr1,
             "verdict": None},
            {"round": "first", "scope": "overall", "paths": [], "diff_file": rd2, "return_file": rr2,
             "verdict": None}])], repo=repo)
        code, out = call(["set", "reviews", json.dumps([
            {"round": "first", "scope": "overall", "paths": [], "diff_file": rd2, "return_file": rr2,
             "verdict": None}])], repo=repo)
        check("a set of reviews that drops an entry removes its diff and return files", code == 0
              and not os.path.exists(rd1) and not os.path.exists(rr1)
              and "removed: %s" % rd1 in out and "removed: %s" % rr1 in out)
        check("a set of reviews keeps the files of the entry it keeps", os.path.exists(rd2)
              and os.path.exists(rr2))
        code, out = call(["remove"], repo=repo)
        check("remove takes a review's files", code == 0 and not os.path.exists(rd2)
              and not os.path.exists(rr2) and "removed: %s" % rd2 in out and "removed: %s" % rr2 in out)

        # init --recover with no file: the line it appends says so, and that nothing was moved aside
        code, out = call(["init", "--recover"], json.dumps(fresh()), repo)
        a = json.load(open(f, encoding="utf-8"))["assumptions"]
        check("--recover with no file names the rebuild, nothing moved aside", code == 0
              and "moved aside:" not in out and len(a) == 2 and "This run's run-state file" in a[-1]
              and "none was moved aside" in a[-1])

        # set into a list entry's member
        call(["set", "step_groups", json.dumps([{"steps": [1], "status": None}, {"steps": [2], "status": None}])],
             repo=repo)
        code, _ = call(["set", "step_groups.-1.status", '"done"'], repo=repo)
        d = json.load(open(f, encoding="utf-8"))
        check("set into the last list entry's member", code == 0 and d["step_groups"][-1]["status"] == "done"
              and d["step_groups"][0]["status"] is None)
        check("set refuses a list entry the file lacks", call(["set", "step_groups.5.status", '"x"'], repo=repo)[0] == 2)

        # remove on an unparseable file: the file still goes
        with open(f, "w", encoding="utf-8") as w:
            w.write("{broken")
        code, out = call(["remove"], repo=repo)
        check("remove on an unparseable file removes it", code == 0 and not os.path.exists(f)
              and "removed: %s" % f in out)
        check("guard refuses another path", not guarded(os.path.join(tmp, "implement-run.json"))
              and not guarded(os.path.join(tmp, "dev-workflows", "other.json"))
              and guarded(f))
        check("unknown subcommand", call(["frob"], repo=repo)[0] == 2)

        # a linked worktree has its own file
        wt = os.path.join(tmp, "w t")
        subprocess.run(["git", "-C", repo, "worktree", "add", "-q", "-b", "wt", wt], check=True,
                       capture_output=True)
        check("a worktree's file is its own", state_path(wt) != f and guarded(state_path(wt)))

        # ---- format 2: the stamps, the session guard, peek, persist, the tombstone, init --resume ----
        g = os.path.join(tmp, "g5 [r] q")
        subprocess.run(["git", "init", "-q", g], check=True)
        gf = state_path(g)
        gd = os.path.dirname(gf)
        dd = os.path.join(gd, "implement-run.d")
        tomb_p = os.path.join(gd, "implement-run.done")
        stamp_re = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        OLD = "2000-01-01T00:00:00Z"

        def st():
            with open(gf, encoding="utf-8") as r:
                return json.load(r)

        def poke(**kv):
            # the file written directly, as a dead run or another session left it
            d = st()
            d.update(kv)
            with open(gf, "w", encoding="utf-8") as w:
                json.dump(d, w)

        def mkf(name, text):
            p = os.path.join(tmp, name)
            with open(p, "w", encoding="utf-8") as w:
                w.write(text)
            return p

        def stamped(v):
            return isinstance(v, str) and bool(stamp_re.match(v))

        def git_path(rel):
            p = subprocess.run(["git", "-C", g, "rev-parse", "--git-path", rel], capture_output=True, text=True,
                               check=True).stdout.rstrip("\n")
            return p if os.path.isabs(p) else os.path.join(os.path.abspath(g), p)

        check("the durable directory and the tombstone are git's own paths",
              git_path("dev-workflows/implement-run.d") == dd and git_path("dev-workflows/implement-run.done") == tomb_p)
        check("KEYS_LINE names every format-2 key", dict(KEYS)["format"] == 2
              and all(" %s " % k in " %s " % KEYS_LINE for k in ("session", "started", "updated", "step",
                                                                 "review_in_hand", "phase46_head", "run_environment",
                                                                 "stash_before", "stopping"))
              and " tree{head snapshot when} " in KEYS_LINE and " durable{}" in KEYS_LINE
              and " note_blobs}" in KEYS_LINE and "code_handoff_choice" not in KEYS_LINE)

        # peek: 1, 5 and 8; on a format-2 file, the file printed and nothing changed, moved or locked
        code, out = call(["peek"], repo=g)
        check("peek with no file exits 1, creating nothing", code == 1 and not os.path.exists(gd))
        os.makedirs(gd)
        with open(gf, "w", encoding="utf-8") as w:
            w.write("{broken")
        check("peek on a file that does not parse exits 5", call(["peek"], repo=g)[0] == 5)
        with open(gf, "wb") as w:
            w.write(b'{"format": 2, "phase": "Phase \xff"}')
        try:  # main() turns the decode error into exit 2, which names no file
            code, _ = call(["peek"], repo=g)
        except UnicodeError:
            code, said[0] = 2, ""
        check("peek on a file that is not UTF-8 exits 5, naming the file", code == 5 and gf in said[0])
        with open(gf, "w", encoding="utf-8") as w:
            json.dump({"format": 1, "phase": "Phase 3B"}, w)
        code, out = call(["peek"], repo=g)
        check("peek on a format-1 file exits 8, printing nothing", code == 8 and out == "")
        check("peek takes no argument", call(["peek", "phase"], repo=g)[0] == 2)
        os.unlink(gf)

        # init: format 2, session and started stamped, every format-2 key at its default
        code, _ = call(["init"], json.dumps(fresh()), g)
        check("init with a null session writes session null", code == 0 and st()["session"] is None)
        code, _ = call(["init"], json.dumps(fresh()), g, session="A")
        d = st()
        started0 = d["started"]
        check("init writes format 2", code == 0 and d["format"] == 2)
        check("init stamps session, started and updated", d["session"] == "A" and stamped(d["started"])
              and d["updated"] == d["started"])
        check("init gives the format-2 keys their defaults", d["step"] is None and d["review_in_hand"] is None
              and d["tree"] == {"head": None, "snapshot": None, "when": None} and d["phase46_head"] is None
              and d["durable"] == {} and d["run_environment"] is None and d["stash_before"] is None
              and d["stopping"] is None and d["conformance"]["note_blobs"] == {})
        check("tree is never null", call(["set", "tree", "null"], repo=g, session="A")[0] == 3)
        lock = os.path.join(gd, LOCK)
        os.unlink(lock)
        raw, mtime = open(gf, "rb").read(), os.stat(gf).st_mtime_ns
        code, out = call(["peek"], repo=g, session="B")
        check("peek prints a format-2 file, unguarded, changing and locking nothing", code == 0
              and json.loads(out) == json.loads(raw.decode("utf-8")) and open(gf, "rb").read() == raw
              and os.stat(gf).st_mtime_ns == mtime and not os.path.exists(lock))

        # every call that changes the file stamps updated; only init touches session and started
        for verb, argv in (("set", ["set", "class", '"SIMPLE"']), ("open", ["open", "Phase 1.5"]),
                           ("append", ["append", "deferred", '"x"'])):
            poke(updated=OLD)
            code, _ = call(argv, repo=g, session="A")
            d = st()
            check("%s stamps updated, leaving session and started" % verb, code == 0 and stamped(d["updated"])
                  and d["updated"] != OLD and d["session"] == "A" and d["started"] == started0)
        poke(updated=OLD)
        code, _ = call(["set", "class", '"MODERATE"'], repo=g)
        d = st()
        check("a null-session write passes the guard, leaving session as it was", code == 0
              and d["class"] == "MODERATE" and d["session"] == "A" and d["updated"] != OLD)
        poke(session=None)
        code, _ = call(["set", "class", '"SIMPLE"'], repo=g, session="B")
        check("a file whose session is null takes another caller's write, its session left null", code == 0
              and st()["session"] is None)
        poke(session="A")

        # the guard: each guarded call exits 9 on "A" against "B", changing nothing
        src = mkf("dw-impl-src-g", "source")
        call(["set", "files.summary_file", json.dumps(src)], repo=g, session="A")
        before, names = open(gf, "rb").read(), sorted(os.listdir(gd))
        for name, argv, stdin in (("open", ["open", "Phase 2A"], ""), ("set", ["set", "class", '"X"'], ""),
                                  ("append", ["append", "deferred", '"y"'], ""),
                                  ("persist", ["persist", "files.summary_file", src], ""),
                                  ("remove", ["remove"], ""),
                                  ("init --recover", ["init", "--recover"], json.dumps(fresh()))):
            code, _ = call(argv, stdin, g, session="B")
            check("%s exits 9 against another session's file, naming it" % name, code == 9 and "session A" in said[0])
        check("a call the guard refuses changes nothing", open(gf, "rb").read() == before
              and sorted(os.listdir(gd)) == names and os.path.isfile(src))
        check("read is not guarded", call(["read", "class"], repo=g, session="B")[0] == 0)
        code, _ = call(["init"], json.dumps(fresh()), g, session="C")
        check("plain init is not guarded", code == 0 and st()["session"] == "C")

        # the script's own keys: set, append and init refuse each, tree.snapshot in both forms
        before = open(gf, "rb").read()
        for argv in (["set", "session", '"C"'], ["set", "started", json.dumps(OLD)], ["set", "updated", json.dumps(OLD)],
                     ["set", "durable", "{}"], ["set", "tree.snapshot", '"x"'], ["set", "tree", '{"snapshot": "x"}']):
            code, _ = call(argv, repo=g, session="C")
            check("set refuses %s %s, the script's own" % (argv[1], argv[2]), code == 3
                  and "the script alone writes" in said[0])
        code, _ = call(["set"], json.dumps({"tree": {"head": "h", "snapshot": "x"}}), g, session="C")
        check("set's stdin object refuses tree.snapshot as a member of tree", code == 3)
        check("append refuses a script-owned key", call(["append", "session", '"x"'], repo=g, session="C")[0] == 3)
        check("init refuses a script-owned key in its object",
              call(["init"], json.dumps(fresh(session="X")), g, session="C")[0] == 3
              and call(["init"], json.dumps(fresh(tree={"snapshot": "x"})), g, session="C")[0] == 3)
        check("a refused script-owned write changes nothing", open(gf, "rb").read() == before)

        # open resets step; append step_groups stamps started
        call(["set", "step", '"3B.6"'], repo=g, session="C")
        code, out = call(["open", "Phase 3.5"], repo=g, session="C")
        d = st()
        check("open sets phase and resets step to null", code == 0 and json.loads(out)["step"] is None
              and d["step"] is None and d["phase"] == "Phase 3.5")
        code, _ = call(["append", "step_groups", json.dumps({"steps": [1], "status": None, "report": None})],
                       repo=g, session="C")
        call(["append"], json.dumps({"step_groups": {"steps": [2], "status": None, "report": None}}), g, session="C")
        sg = st()["step_groups"]
        check("append step_groups stamps each entry's started", code == 0 and len(sg) == 2
              and all(stamped(e.get("started")) for e in sg) and sg[0]["steps"] == [1])

        # persist: the copy's path printed, {copy, of} recorded, a -1 normalised
        rep = mkf("dw-impl-code-g1", "report one")
        call(["set", "step_groups.-1.report", json.dumps(rep)], repo=g, session="C")
        poke(updated=OLD)
        code, out = call(["persist", "step_groups.-1.report", rep], repo=g, session="C")
        rc = out.rstrip("\n")
        d = st()
        check("persist prints the copy's absolute path, in the durable directory", code == 0 and out == rc + "\n"
              and os.path.isabs(rc) and os.path.dirname(rc) == dd and open(rc, encoding="utf-8").read() == "report one")
        check("persist records {copy, of} under the label, its -1 normalised to the absolute index",
              d["durable"] == {"step_groups.1.report": {"copy": rc, "of": rep}})
        check("persist stamps updated", stamped(d["updated"]) and d["updated"] != OLD)
        s1 = mkf("dw-impl-snap-g1", "snap one")
        code, out = call(["persist", "tree.snapshot", s1], repo=g, session="C")
        sc = out.rstrip("\n")
        d = st()
        check("persist tree.snapshot writes tree.snapshot, to the copy's path", code == 0
              and d["tree"]["snapshot"] == sc and d["durable"]["tree.snapshot"] == {"copy": sc, "of": s1})
        code, _ = call(["set", "tree", json.dumps({"head": "abc", "when": "before commit"})], repo=g, session="C")
        d = st()
        check("set tree's head and when keeps tree.snapshot, its entry and its copy", code == 0
              and d["tree"] == {"head": "abc", "snapshot": sc, "when": "before commit"}
              and d["durable"]["tree.snapshot"]["copy"] == sc and os.path.isfile(sc))
        s2 = mkf("dw-impl-snap-g2", "snap two")
        code, out = call(["persist", "tree.snapshot", s2], repo=g, session="C")
        d = st()
        check("the next persist tree.snapshot replaces the copy", code == 0 and d["tree"]["snapshot"] == out.rstrip("\n")
              and open(d["tree"]["snapshot"], encoding="utf-8").read() == "snap two"
              and d["durable"]["tree.snapshot"]["of"] == s2 and len(os.listdir(dd)) == 2)
        check("persist refuses a file that is not there",
              call(["persist", "files.plan_file", os.path.join(tmp, "absent-g")], repo=g, session="C")[0] == 2)
        check("persist refuses a key the file does not hold",
              call(["persist", "files.plan", s2], repo=g, session="C")[0] == 3)
        check("persist refuses a key that names no path", call(["persist", "class", s2], repo=g, session="C")[0] == 3)
        check("persist refuses a list entry the file lacks",
              call(["persist", "step_groups.9.report", s2], repo=g, session="C")[0] == 2)
        check("persist takes a label and a file", call(["persist", "files.plan_file"], repo=g, session="C")[0] == 2)

        # --from-agent: the return is taken from the agent's own transcript, or nothing is written
        conf = os.path.join(tmp, "conf")
        subs = os.path.join(conf, "projects", "-w", "C", "subagents")
        os.makedirs(subs)

        def said_by(name, *records):
            with open(os.path.join(subs, "agent-%s.jsonl" % name), "w", encoding="utf-8") as w:
                w.write("".join(json.dumps(x) + "\n" if isinstance(x, dict) else x for x in records))

        def turn(mid, stop, *blocks, **over):
            return dict({"type": "assistant", "message": {"id": mid, "stop_reason": stop, "content": list(blocks)}}, **over)

        def text(t):
            return {"type": "text", "text": t}

        def used(i, name, **given):
            return {"type": "tool_use", "id": i, "name": name, "input": given}

        def result(i, **over):
            return {"type": "user", "message": {"content": [dict({"type": "tool_result", "tool_use_id": i}, **over)]}}

        asked = {"type": "user", "message": {"content": "the brief"}}
        said_by("plain", asked, turn("m1", "tool_use", text("I look first.")), turn("m1", "tool_use", used("t1", "Read")),
                result("t1"), turn("m2", "end_turn", {"type": "thinking", "thinking": "h"}),
                turn("m2", "end_turn", text("## Plan \u2014 one\n\n1. `a`  \n")), {"type": "api-request"})
        reader = load_run_folder()  # it has rows of its own for the shapes; these hold what this script makes of them
        HANDBACK = reader.HANDBACK
        back = (asked, turn("m1", "tool_use", text("Done.")),
                turn("m1", "tool_use", used("t1", HANDBACK, message="## Report\nbody")), result("t1"))
        woken = {"type": "user", "origin": {"kind": "task-notification"}, "message": {"content": "a task ended"}}
        said_by("back", *back)
        said_by("woken", *back, woken, turn("m2", "end_turn", text("That was the leftover test command.")))
        said_by("closing", *back, turn("m2", "end_turn", text("Report delivered.")))
        said_by("resumed", *back, asked, turn("m3", "tool_use", used("t3", HANDBACK, message="## Report\nbody")), result("t3"))
        said_by("asked-after", *back, asked, turn("m3", "end_turn", text("Yes.")))
        said_by("torn", *back, "{not json\n")
        said_by("open", asked, turn("m1", "tool_use", text("I look first.")), turn("m1", "tool_use", used("t1", "Read")))
        said_by("cut", asked, turn("m1", "tool_use", used("t1", HANDBACK, message="late")))
        said_by("refused", asked, turn("m1", "tool_use", used("t1", HANDBACK, message="late")), result("t1", is_error=True))
        said_by("error", asked, turn("m1", "stop_sequence", text("API Error"), isApiErrorMessage=True))
        said_by("asked-on", asked, turn("m1", "end_turn", text("first")), asked)
        said_by("stopless", asked, turn("m1", None, text("perhaps more")))
        keep_env = {k: os.environ.get(k) for k in ("CLAUDE_CONFIG_DIR",)}
        load, reader.RETURN_WAIT = load_run_folder, (0,)
        globals()["load_run_folder"] = lambda: reader
        os.environ["CLAUDE_CONFIG_DIR"] = conf
        try:
            ag = mkf("dw-impl-return-g1", "")
            call(["set", "files.review_return_file", json.dumps(ag)], repo=g, session="C")
            persist = ["persist", "files.review_return_file", ag]
            code, out = call(persist + ["--from-agent", "plain"], repo=g, session="C")
            lines = out.splitlines()
            check("persist --from-agent writes the return, word for word, into the file and its copy", code == 0
                  and open(ag, encoding="utf-8").read() == "## Plan \u2014 one\n\n1. `a`  \n"
                  and open(lines[0], encoding="utf-8").read() == open(ag, encoding="utf-8").read())
            check("persist --from-agent says what it took",
                  lines[1:] == ["plain: 24 characters, opening: ## Plan \u2014 one"])
            code, out = call(persist + ["--from-agent", "back", "--from-agent", "open"], repo=g, session="C")
            check("persist --from-agent writes none of several where one is missing", code == 2
                  and open(ag, encoding="utf-8").read() == "## Plan \u2014 one\n\n1. `a`  \n")
            for _ in (1, 2):  # the same call made again adds nothing
                code, out = call(persist + ["--from-agent", "back", "--from-agent", "plain"], repo=g, session="C")
                check("persist --from-agent adds after what the file holds, several in the order given, once", code == 0
                      and open(ag, encoding="utf-8").read() == "## Plan \u2014 one\n\n1. `a`  \n\n## Report\nbody\n\n"
                                                               "## Plan \u2014 one\n\n1. `a`  \n"
                      and len(out.splitlines()) == 3 and out.count("(already in the file)") == (0 if _ == 1 else 2))
            for name in ("woken", "closing", "resumed"):
                other = mkf("dw-impl-return-" + name, "")
                code, out = call(["persist", "note:" + other, other, "--from-agent", name], repo=g, session="C")
                check("persist --from-agent takes the report, whatever the agent says after it: " + name, code == 0
                      and open(other, encoding="utf-8").read() == "## Report\nbody\n")
            held = open(ag, "rb").read()
            for name in ("open", "cut", "refused", "error", "asked-on", "asked-after", "torn", "stopless", "absent", "../plain", "plai?"):
                code, out = call(persist + ["--from-agent", "plain", "--from-agent", name], repo=g, session="C")
                check("persist --from-agent refuses where there is no return: " + name,
                      code == 2 and out == "" and open(ag, "rb").read() == held)
            check("persist --from-agent refuses another session's agent and a call with no session",
                  call(persist + ["--from-agent", "plain"], repo=g, session="D")[0] == 9
                  and call(persist + ["--from-agent", "plain"], repo=g)[0] == 2)
            alien = mkf("notes-g1", "mine")
            check("persist --from-agent writes into no file but the run's own",
                  call(["persist", "files.review_return_file", alien, "--from-agent", "plain"], repo=g, session="C")[0] == 2
                  and open(alien, encoding="utf-8").read() == "mine")
            check("persist refuses an --from-agent without an id",
                  call(persist + ["--from-agent"], repo=g, session="C")[0] == 2)
            copied = call(persist, repo=g, session="C")[1].splitlines()[0]  # what a resumed run's key names
            call(["set", "files.review_return_file", json.dumps(copied)], repo=g, session="C")
            code, out = call(["persist", "files.review_return_file", copied, "--from-agent", "back"], repo=g, session="C")
            check("persist --from-agent adds to a durable copy a resumed run reads", code == 0
                  and open(out.splitlines()[0], encoding="utf-8").read().endswith("`a`  \n\n## Report\nbody\n"))
        finally:
            globals()["load_run_folder"] = load
            for k, v in keep_env.items():
                os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        call(["set", "files.review_return_file", "null"], repo=g, session="C")

        # set drops a copy whose key has moved on; a note: entry and tree.snapshot's stay
        pp = mkf("dw-impl-plan-g1", "plan")
        call(["set", "files.pending_plan_file", json.dumps(pp)], repo=g, session="C")
        pc = call(["persist", "files.pending_plan_file", pp], repo=g, session="C")[1].rstrip("\n")
        note = mkf("note g.md", "a note")
        nc = call(["persist", "note:" + note, note], repo=g, session="C")[1].rstrip("\n")
        code, _ = call(["set", "class", '"SIGNIFICANT"'], repo=g, session="C")
        d = st()
        check("a set that leaves a key naming its of keeps its entry and copy", code == 0
              and "files.pending_plan_file" in d["durable"] and os.path.isfile(pc))
        code, out = call(["set", "files.pending_plan_file", "null"], repo=g, session="C")
        d = st()
        check("pending_plan_file set to null drops its entry and deletes its copy", code == 0
              and "files.pending_plan_file" not in d["durable"] and not os.path.exists(pc)
              and "removed: %s" % pc in out)
        check("a note: entry survives set", d["durable"].get("note:" + note) == {"copy": nc, "of": note}
              and os.path.isfile(nc))
        check("tree.snapshot's entry survives set", d["durable"]["tree.snapshot"]["copy"] == sc and os.path.isfile(sc))
        sm1, sm2 = mkf("dw-impl-sum-g1", "a"), mkf("dw-impl-sum-g2", "b")
        call(["set", "files.summary_file", json.dumps(sm1)], repo=g, session="C")
        smc = call(["persist", "files.summary_file", sm1], repo=g, session="C")[1].rstrip("\n")
        code, out = call(["set", "files.summary_file", json.dumps(sm2)], repo=g, session="C")
        check("a key set to another path drops its entry and deletes its copy", code == 0
              and "files.summary_file" not in st()["durable"] and not os.path.exists(smc))
        cf = mkf("dw-impl-claims-g1", "claims")
        call(["set", "files.claims_file", json.dumps(cf)], repo=g, session="C")
        cc = call(["persist", "files.claims_file", cf], repo=g, session="C")[1].rstrip("\n")
        call(["set", "files.review_file", json.dumps(cc)], repo=g, session="C")
        code, out = call(["set", "files.claims_file", "null"], repo=g, session="C")
        check("a dropped entry's copy that another key still names is kept", code == 0
              and "files.claims_file" not in st()["durable"] and os.path.isfile(cc))

        # the tombstone: init --recover exits 9 where it names another session; --recover keeps the directory
        held = sorted(os.listdir(dd))
        with open(tomb_p, "w", encoding="utf-8") as w:
            json.dump({"session": "Z", "at": OLD}, w)
        before = open(gf, "rb").read()
        code, _ = call(["init", "--recover"], json.dumps(fresh()), g, session="C")
        check("init --recover exits 9 against a tombstone from another session, naming it", code == 9
              and "session Z" in said[0] and open(gf, "rb").read() == before)
        check("init --recover with a null session passes a tombstone naming one, as the guard does",
              call(["init", "--recover"], json.dumps(fresh()), g)[0] == 0)
        with open(tomb_p, "w", encoding="utf-8") as w:
            json.dump({"session": None, "at": OLD}, w)
        code, _ = call(["init", "--recover"], json.dumps(fresh()), g, session="C")
        d = st()
        check("init --recover passes a tombstone whose session is null, leaving it", code == 0
              and os.path.isfile(tomb_p))
        check("init --recover keeps the durable directory, and durable starts empty",
              sorted(os.listdir(dd)) == held and d["durable"] == {} and d["session"] == "C")
        with open(tomb_p, "w", encoding="utf-8") as w:
            json.dump({"session": "C", "at": OLD}, w)
        check("init --recover passes a tombstone of its own session",
              call(["init", "--recover"], json.dumps(fresh()), g, session="C")[0] == 0)

        # plain init empties the durable directory and removes the tombstone
        code, out = call(["init"], json.dumps(fresh()), g, session="C")
        a = st()["assumptions"]
        moved = sorted(n for n in os.listdir(gd) if STALE_RE.match(n))
        check("plain init empties the durable directory and removes the tombstone", code == 0
              and (not os.path.exists(dd) or os.listdir(dd) == []) and not os.path.lexists(tomb_p)
              and "removed: %s" % dd in out)
        check("plain init's line says the earlier run's durable copies were deleted", len(moved) == 1 and len(a) == 2
              and a[-1] == "Run-state file an earlier run left, not resumed, moved aside and its durable copies "
                           "deleted: %s" % os.path.join(gd, moved[0]))

        # remove: the durable directory goes whole, a path inside it skipped unprinted, a tombstone left
        pf = mkf("dw-impl-plan-g2", "plan two")
        call(["set", "files.plan_file", json.dumps(pf)], repo=g, session="C")
        pfc = call(["persist", "files.plan_file", pf], repo=g, session="C")[1].rstrip("\n")
        call(["set", "files.review_file", json.dumps(pfc)], repo=g, session="C")
        code, out = call(["remove"], repo=g, session="C")
        t = json.load(open(tomb_p, encoding="utf-8")) if os.path.isfile(tomb_p) else None
        check("remove takes the file, its temp files and the durable directory", code == 0 and not os.path.exists(gf)
              and not os.path.exists(dd) and not os.path.exists(pf) and "removed: %s" % dd in out)
        check("remove skips a path inside the durable directory, unprinted", pfc not in out)
        check("remove leaves a tombstone naming its session and when", isinstance(t, dict)
              and sorted(t) == ["at", "session"] and t["session"] == "C" and stamped(t["at"]))
        os.unlink(tomb_p)
        os.makedirs(dd)
        open(os.path.join(dd, "orphan"), "w").close()
        code, out = call(["remove"], repo=g, session="C")
        check("remove with no file deletes the durable directory and writes no tombstone", code == 0
              and not os.path.exists(dd) and not os.path.lexists(tomb_p))

        # init --resume: 1, 5 and 8
        code, _ = call(["init", "--resume"], "{}", g, session="E")
        check("init --resume with no file exits 1, creating nothing", code == 1 and not os.path.exists(gf))
        with open(gf, "w", encoding="utf-8") as w:
            w.write("{broken")
        check("init --resume on a file that does not parse exits 5",
              call(["init", "--resume"], "{}", g, session="E")[0] == 5)
        with open(gf, "w", encoding="utf-8") as w:
            json.dump(dict(fresh(format=1), phase="Phase 3B"), w)
        check("init --resume on a format-1 file exits 8", call(["init", "--resume"], "{}", g, session="E")[0] == 8)
        os.unlink(gf)

        # init --resume: in place; its stdin merged; each path location left, repointed or nulled
        lin = os.path.join(tmp, "dw-impl-lineage-g")  # named, never made
        call(["init"], json.dumps(fresh(
            unit_folder=os.path.join(tmp, "no such unit"),
            pre_existing_dirty=[{"path": "gone/file.txt", "fingerprint": "f", "status": " M"}],
            lineage={"check_file": lin, "line": "Lineage: current"}, inputs_read=["a.md"],
            report={"notices": ["n0"]}, routing={"block": {"classification": "MODERATE"}, "history": ["h"]},
            coding_model="m1")), g, session="D")
        live, rep, ret = mkf("dw-impl-plan-g3", "live"), mkf("dw-impl-code-g2", "group"), mkf("dw-impl-ret-g1", "ret")
        gone = os.path.join(tmp, "dw-impl-summary-g9")  # named, never made, no copy
        old_c, new_c = mkf("dw-impl-claims-g2", "old claims"), os.path.join(tmp, "dw-impl-claims-g3")
        call(["set", "files.plan_file", json.dumps(live), "files.review_return_file", json.dumps(ret),
              "files.summary_file", json.dumps(gone), "files.claims_file", json.dumps(new_c),
              "phase", '"Phase 3B"', "step", '"3B.6"'], repo=g, session="D")
        call(["append", "step_groups", json.dumps({"steps": [1], "status": "done", "report": rep})], repo=g, session="D")
        live_c = call(["persist", "files.plan_file", live], repo=g, session="D")[1].rstrip("\n")
        rep_c = call(["persist", "step_groups.-1.report", rep], repo=g, session="D")[1].rstrip("\n")
        ret_c = call(["persist", "files.review_return_file", ret], repo=g, session="D")[1].rstrip("\n")
        snap = mkf("dw-impl-snap-g3", "snap three")
        snap_c = call(["persist", "tree.snapshot", snap], repo=g, session="D")[1].rstrip("\n")
        call(["set", "tree", json.dumps({"head": "abc", "when": "after commit"})], repo=g, session="D")
        call(["persist", "files.claims_file", old_c], repo=g, session="D")  # a copy of another file than the key names
        os.unlink(rep)  # Review Focus 4: the report's temp is gone
        os.unlink(ret)
        os.symlink(os.path.join(tmp, "no-target-g"), ret)  # something left at the name, no file
        os.unlink(snap)
        poke(updated="2026-01-02T03:04:05Z")
        d0 = st()
        stale0, held = sorted(n for n in os.listdir(gd) if STALE_RE.match(n)), sorted(os.listdir(dd))
        code, out = call(["init", "--resume"], json.dumps({
            "coding_model": "m2", "routing": {"block": {"classification": "SIGNIFICANT"}}, "inputs_read": ["b.md"],
            "report.notices": ["n1"], "specs_git": "blocked"}), g, session="E")
        d = st()
        check("init --resume takes the file over in place, moving nothing aside", code == 0
              and "resumed: %s" % gf in out and sorted(n for n in os.listdir(gd) if STALE_RE.match(n)) == stale0
              and sorted(os.listdir(dd)) == held)
        check("init --resume writes session, keeps started and stamps updated", d["session"] == "E"
              and d["started"] == d0["started"] and stamped(d["updated"]) and d["updated"] != d0["updated"])
        check("init --resume appends its line to assumptions",
              d["assumptions"][-1] == "Resumed at Phase 3B step 3B.6 after session D stopped at 2026-01-02T03:04:05Z")
        check("init --resume appends inputs_read and report.notices", d["inputs_read"] == ["a.md", "b.md"]
              and d["report"]["notices"] == ["n0", "n1"])
        check("init --resume writes its other keys as set writes them", d["coding_model"] == "m2"
              and d["specs_git"] == "blocked"
              and d["routing"] == {"block": {"classification": "SIGNIFICANT"}, "history": ["h"]})
        check("init --resume leaves a path whose file is there, though a copy exists",
              d["files"]["plan_file"] == live and os.path.isfile(live_c))
        check("init --resume repoints a step group's missing report to its copy (Review Focus 4)",
              d["step_groups"][0]["report"] == rep_c and os.path.isfile(rep_c))
        check("init --resume repoints a missing path whose of matches, deleting its dw-impl- original",
              d["files"]["review_return_file"] == ret_c and not os.path.lexists(ret) and "removed: %s" % ret in out)
        check("init --resume nulls a missing path with no copy", d["files"]["summary_file"] is None
              and d["lineage"]["check_file"] is None)
        check("init --resume nulls a missing path whose copy is of another file", d["files"]["claims_file"] is None)
        check("init --resume leaves pre_existing_dirty and unit_folder alone",
              d["pre_existing_dirty"][0]["path"] == "gone/file.txt" and d["unit_folder"] == os.path.join(tmp, "no such unit"))
        check("init --resume leaves tree.snapshot, which names its copy", d["tree"]["snapshot"] == snap_c
              and os.path.isfile(snap_c))
        code, _ = call(["set", "step", '"3B.7"'], repo=g, session="E")
        d = st()
        check("a repointed report keeps its key and its copy through a later set", code == 0
              and d["step_groups"][0]["report"] == rep_c and os.path.isfile(rep_c) and "step_groups.0.report" in d["durable"])
        check("the session that was taken over is refused", call(["set", "class", '"X"'], repo=g, session="D")[0] == 9)
        before = open(gf, "rb").read()
        check("init --resume refuses a stdin key outside its list",
              call(["init", "--resume"], '{"class": "X"}', g, session="E")[0] == 3
              and call(["init", "--resume"], json.dumps({"report": {"notices": []}}), g, session="E")[0] == 3)
        check("init --resume refuses a value of the wrong type",
              call(["init", "--resume"], '{"inputs_read": "x"}', g, session="E")[0] == 3)
        check("init --resume refuses a non-object", call(["init", "--resume"], "[1]", g, session="E")[0] == 2)
        check("a refused init --resume changes nothing", open(gf, "rb").read() == before)
        call(["open", "Phase 4"], repo=g, session="E")
        upd = st()["updated"]
        code, _ = call(["init", "--resume"], "{}", g, session="F")
        check("init --resume names the phase alone where step is null", code == 0 and st()["session"] == "F"
              and st()["assumptions"][-1] == "Resumed at Phase 4 after session E stopped at %s" % upd)

        # the new calls, with no file, create nothing
        nf = mkf("dw-impl-plan-g4", "x")
        codes = [call(c, s, repo2, session="A")[0] for c, s in ((["peek"], ""), (["persist", "files.plan_file", nf], ""),
                                                               (["init", "--resume"], "{}"))]
        check("peek, persist and init --resume with no file exit 1, creating nothing", codes == [1, 1, 1]
              and not os.path.exists(os.path.dirname(state_path(repo2))))

        # main() takes the session from CLAUDE_CODE_SESSION_ID, an empty one as null
        def main_call(argv, stdin="", **env):
            return subprocess.run([sys.executable, me, "--repo", g] + argv, input=stdin.encode("utf-8"),
                                  capture_output=True, env=clean_env(**env))
        r = main_call(["init"], json.dumps(fresh()), CLAUDE_CODE_SESSION_ID="S1")
        check("main takes the session from CLAUDE_CODE_SESSION_ID", r.returncode == 0 and st()["session"] == "S1")
        r = main_call(["set", "class", '"X"'], CLAUDE_CODE_SESSION_ID="S2")
        check("main's guard exits 9 for another session", r.returncode == 9 and b"session S1" in r.stderr)
        r = main_call(["set", "class", '"Y"'])
        check("main with the variable unset writes as a null session", r.returncode == 0 and st()["class"] == "Y"
              and st()["session"] == "S1")
        r = main_call(["init"], json.dumps(fresh()), CLAUDE_CODE_SESSION_ID="")
        check("main takes an empty CLAUDE_CODE_SESSION_ID as null", r.returncode == 0 and st()["session"] is None)

        # ---- the review's cases ----
        # persist never overwrites a copy another location names: a resumed pending plan, approved, then a re-plan
        call(["init"], json.dumps(fresh()), g, session="D")
        ap = mkf("dw-impl-plan-g5", "APPROVED")
        call(["set", "files.pending_plan_file", json.dumps(ap)], repo=g, session="D")
        call(["persist", "files.pending_plan_file", ap], repo=g, session="D")
        os.unlink(ap)
        call(["init", "--resume"], "{}", g, session="E")
        cp = st()["files"]["pending_plan_file"]
        call(["set", "files.plan_file", json.dumps(cp), "files.pending_plan_file", "null"], repo=g, session="E")
        call(["persist", "files.plan_file", cp], repo=g, session="E")
        rp = mkf("dw-impl-plan-g6", "UNAPPROVED")
        call(["set", "files.pending_plan_file", json.dumps(rp)], repo=g, session="E")
        code, out = call(["persist", "files.pending_plan_file", rp], repo=g, session="E")
        np_c = out.rstrip("\n")
        d = st()
        check("persist writes a fresh copy where another location names the label's own", code == 0
              and np_c != cp and d["files"]["plan_file"] == cp and open(cp, encoding="utf-8").read() == "APPROVED"
              and open(np_c, encoding="utf-8").read() == "UNAPPROVED"
              and d["durable"]["files.pending_plan_file"] == {"copy": np_c, "of": rp})
        rp2 = mkf("dw-impl-plan-g7", "UNAPPROVED TWO")
        call(["set", "files.pending_plan_file", json.dumps(rp2)], repo=g, session="E")
        code, out = call(["persist", "files.pending_plan_file", rp2], repo=g, session="E")
        check("a later persist of that label still leaves the copy another location names", code == 0
              and out.rstrip("\n") != cp and open(cp, encoding="utf-8").read() == "APPROVED"
              and open(out.rstrip("\n"), encoding="utf-8").read() == "UNAPPROVED TWO")

        # remove --keep: a kept path inside the durable directory is moved out, never deleted
        call(["init"], json.dumps(fresh()), g, session="D")
        kr = mkf("dw-impl-ret-g2", "RET")
        call(["set", "files.review_return_file", json.dumps(kr)], repo=g, session="D")
        call(["persist", "files.review_return_file", kr], repo=g, session="D")
        os.unlink(kr)
        call(["init", "--resume"], "{}", g, session="E")
        kc = st()["files"]["review_return_file"]
        kept_p = os.path.join(gd, "implement-run.kept-" + os.path.basename(kc))
        code, out = call(["remove", "--keep", kc], repo=g, session="E")
        check("remove --keep moves a kept path inside the durable directory out, and names it", code == 0
              and os.path.isfile(kept_p) and open(kept_p, encoding="utf-8").read() == "RET"
              and "kept: %s" % kept_p in out and not os.path.exists(dd) and not os.path.exists(gf))
        if os.path.exists(kept_p):
            os.unlink(kept_p)
        os.makedirs(dd)
        orphan = os.path.join(dd, "orphan-g")
        with open(orphan, "w", encoding="utf-8") as w:
            w.write("O")
        code, out = call(["remove", "--keep", orphan], repo=g, session="E")
        kept_o = os.path.join(gd, "implement-run.kept-orphan-g")
        check("remove --keep with no file moves a kept path out of the durable directory too", code == 0
              and os.path.isfile(kept_o) and "kept: %s" % kept_o in out and not os.path.exists(dd))
        if os.path.exists(kept_o):
            os.unlink(kept_o)

        # of is compared by its absolute path: a relative path, or a persist before its own set, keeps its copy
        call(["init"], json.dumps(fresh()), g, session="E")
        sa = mkf("dw-impl-sum-g5", "S")
        call(["set", "files.summary_file", json.dumps(sa)], repo=g, session="E")
        sa_c = call(["persist", "files.summary_file", os.path.relpath(sa)], repo=g, session="E")[1].rstrip("\n")
        code, _ = call(["set", "class", '"SIMPLE"'], repo=g, session="E")
        check("set keeps an entry whose of names the key's path relatively", code == 0
              and "files.summary_file" in st()["durable"] and os.path.isfile(sa_c))
        cl = mkf("dw-impl-claims-g5", "C")
        cl_c = call(["persist", "files.claims_file", cl], repo=g, session="E")[1].rstrip("\n")
        code, _ = call(["set", "files.claims_file", json.dumps(os.path.relpath(cl))], repo=g, session="E")
        check("a persist before its own set, the set naming the path relatively, keeps its copy", code == 0
              and st()["durable"].get("files.claims_file", {}).get("copy") == cl_c and os.path.isfile(cl_c))
        os.unlink(sa)
        code, out = call(["init", "--resume"], "{}", g, session="F")
        check("init --resume matches of by its absolute path", code == 0
              and st()["files"]["summary_file"] == sa_c)

        # the tombstone names the removed file's session, the caller's only where the file holds none
        call(["init"], json.dumps(fresh()), g, session="D")
        call(["remove"], repo=g)
        t = json.load(open(tomb_p, encoding="utf-8"))
        check("the tombstone names the removed file's session", t["session"] == "D")
        call(["init"], json.dumps(fresh()), g)
        call(["remove"], repo=g, session="C")
        t = json.load(open(tomb_p, encoding="utf-8"))
        check("the tombstone names the caller's session where the file holds none", t["session"] == "C")

        # init --resume checks the file before stdin: no file exits 1 whatever stdin holds
        check("init --resume with no file exits 1 whatever stdin holds",
              [call(["init", "--resume"], s, g, session="E")[0] for s in ("[1]", '{"class": "X"}', "not json")]
              == [1, 1, 1])

        # plain init clears the durable directory before it moves the file aside: a failure leaves the file
        if hasattr(os, "geteuid") and os.geteuid() != 0:
            call(["init"], json.dumps(fresh()), g, session="E")
            stuck = os.path.join(dd, "stuck")
            os.makedirs(stuck)
            open(os.path.join(stuck, "x"), "w").close()
            os.chmod(stuck, 0o500)
            try:
                code, _ = call(["init"], json.dumps(fresh()), g, session="E")
            finally:
                os.chmod(stuck, 0o700)
            check("a plain init that cannot empty the durable directory leaves the file in place", code == 4
                  and os.path.isfile(gf))
            clear(dd)

        # remove with no file takes the lock before it deletes the durable directory
        if fcntl is not None:
            if os.path.exists(gf):
                os.unlink(gf)
            os.makedirs(dd, exist_ok=True)
            lk = os.open(os.path.join(gd, LOCK), os.O_RDWR | os.O_CREAT, 0o600)
            fcntl.flock(lk, fcntl.LOCK_EX)
            p = subprocess.Popen([sys.executable, me, "--repo", g, "remove"], stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL, env=clean_env())
            time.sleep(1.0)
            waited = p.poll() is None and os.path.isdir(dd)
            fcntl.flock(lk, fcntl.LOCK_UN)
            os.close(lk)
            check("remove with no file waits for the lock before deleting the durable directory", waited
                  and p.wait() == 0 and not os.path.exists(dd))
            # a remove that found no file before the lock re-tests under it: a file written meanwhile is
            # guarded, so a superseded session is refused and the new file's directory stays
            os.makedirs(dd)
            with open(os.path.join(dd, "files.plan_file-b"), "w", encoding="utf-8") as w:
                w.write("B's copy")
            lk = os.open(os.path.join(gd, LOCK), os.O_RDWR | os.O_CREAT, 0o600)
            fcntl.flock(lk, fcntl.LOCK_EX)
            p = subprocess.Popen([sys.executable, me, "--repo", g, "remove"], stdout=subprocess.DEVNULL,
                                 stderr=subprocess.PIPE, env=clean_env(CLAUDE_CODE_SESSION_ID="A"))
            time.sleep(1.0)
            with open(gf, "w", encoding="utf-8") as w:  # B's init --recover lands while A waits on the lock
                json.dump(dict(merged(fresh()), session="B"), w)
            fcntl.flock(lk, fcntl.LOCK_UN)
            os.close(lk)
            err = p.communicate()[1]
            check("a remove that found no file re-tests under the lock, refusing another session's new file",
                  p.returncode == 9 and b"session B" in err and os.path.isfile(gf)
                  and os.path.isfile(os.path.join(dd, "files.plan_file-b")))
            os.unlink(gf)
            clear(dd)

        # two locations repointed from one missing original: the original removed once, no left: line
        call(["init"], json.dumps(fresh()), g, session="D")
        two = mkf("dw-impl-plan-g8", "P")
        call(["set", "files.plan_file", json.dumps(two), "files.pending_plan_file", json.dumps(two)], repo=g, session="D")
        call(["persist", "files.plan_file", two], repo=g, session="D")
        call(["persist", "files.pending_plan_file", two], repo=g, session="D")
        os.unlink(two)
        os.symlink(os.path.join(tmp, "no-target-g2"), two)
        code, out = call(["init", "--resume"], "{}", g, session="E")
        check("an original two locations repoint from is removed once, never reported left", code == 0
              and out.count("removed: %s" % two) == 1 and "left: " not in out and not os.path.lexists(two))

        # init --resume: a missing copy is never repointed to; a non-dw-impl- original is never deleted;
        # tree.snapshot is never walked, even where its copy is gone
        call(["init"], json.dumps(fresh()), g, session="D")
        mc, nd = mkf("dw-impl-ret-g3", "R"), mkf("notes-g", "N")
        sn = mkf("dw-impl-snap-g4", "SN")
        call(["set", "files.review_return_file", json.dumps(mc), "files.review_file", json.dumps(nd)], repo=g, session="D")
        mc_c = call(["persist", "files.review_return_file", mc], repo=g, session="D")[1].rstrip("\n")
        nd_c = call(["persist", "files.review_file", nd], repo=g, session="D")[1].rstrip("\n")
        sn_c = call(["persist", "tree.snapshot", sn], repo=g, session="D")[1].rstrip("\n")
        os.unlink(mc)
        os.unlink(mc_c)
        os.unlink(nd)
        os.symlink(os.path.join(tmp, "no-target-g3"), nd)
        os.unlink(sn_c)
        code, out = call(["init", "--resume"], "{}", g, session="E")
        d = st()
        check("init --resume nulls a path whose copy is gone, never repointing to it", code == 0
              and d["files"]["review_return_file"] is None)
        check("init --resume repoints, but never deletes, an original not named dw-impl-",
              d["files"]["review_file"] == nd_c and os.path.lexists(nd))
        check("init --resume leaves tree.snapshot alone though its copy is gone", d["tree"]["snapshot"] == sn_c)

        # a null on either side passes the guard, on every guarded call
        for held, caller in ((None, "B"), ("A", None)):
            for name, argv, stdin in (("open", ["open", "Phase 2A"], ""), ("set", ["set", "class", '"X"'], ""),
                                      ("append", ["append", "deferred", '"y"'], ""),
                                      ("persist", ["persist", "files.summary_file", sn], ""),
                                      ("remove", ["remove"], ""),
                                      ("init --recover", ["init", "--recover"], json.dumps(fresh()))):
                call(["init"], json.dumps(fresh()), g, session=held)
                code, _ = call(argv, stdin, g, session=caller)
                check("%s passes the guard where the %s session is null" % (
                    name, "file's" if held is None else "caller's"), code == 0)

        # ---- fable_escalation, and load's fill of a FILLED key an earlier format-2 release's file lacks ----
        FE0 = {"source": None, "choice": None}
        ks = [k for k, _ in KEYS]
        check("KEYS holds fable_escalation after coding_model", "fable_escalation" in ks
              and ks.index("fable_escalation") == ks.index("coding_model") + 1
              and dict(KEYS)["fable_escalation"] == FE0)
        check("KEYS_LINE names fable_escalation{source choice}",
              " coding_model fable_escalation{source choice} " in " %s " % KEYS_LINE)
        check("FILLED holds only keys KEYS holds, never format", "fable_escalation" in FILLED
              and all(k in dict(KEYS) for k in FILLED) and "format" not in FILLED)
        call(["init"], json.dumps(fresh()), g, session="H")
        check("init gives fable_escalation its default", st().get("fable_escalation") == FE0)
        fe = {"source": "answer", "choice": "fable"}
        code, _ = call(["set", "fable_escalation", json.dumps(fe)], repo=g, session="H")
        rcode, out = call(["read", "fable_escalation"], repo=g, session="H")
        check("set fable_escalation takes {source, choice}, and it reads back equal", code == 0 and rcode == 0
              and json.loads(out) == fe)
        code, _ = call(["set", "fable_escalation.choice", '"claude-fable-5-2"'], repo=g, session="H")
        check("set fable_escalation.choice keeps source", code == 0
              and st().get("fable_escalation") == {"source": "answer", "choice": "claude-fable-5-2"})
        before = open(gf, "rb").read()
        code, _ = call(["set", "fable_escalation", '{"model": "x"}'], repo=g, session="H")
        check("set refuses a fable_escalation member KEYS lacks, writing nothing", code == 3
              and "fable_escalation.model" in said[0] and open(gf, "rb").read() == before)
        code, _ = call(["set", "fable_escalation", '"fable"'], repo=g, session="H")
        check("set refuses fable_escalation given as a string, writing nothing", code == 3
              and "fable_escalation must be an object" in said[0] and open(gf, "rb").read() == before)
        code, _ = call(["init", "--resume"], json.dumps({"fable_escalation": fe}), g, session="I")
        check("init --resume refuses fable_escalation on its stdin, outside its list, writing nothing", code == 3
              and "fable_escalation" in said[0] and open(gf, "rb").read() == before)
        code, _ = call(["init", "--resume"], json.dumps({"routing": {"block": {}}, "coding_model": "opus"}), g,
                       session="I")
        d = st()
        check("a recorded fable_escalation survives init --resume", code == 0 and d["coding_model"] == "opus"
              and d.get("fable_escalation") == {"source": "answer", "choice": "claude-fable-5-2"})

        def lacking(*keys):
            # a file init wrote, the keys deleted from its JSON on disk: an earlier release's file, or a damaged one
            call(["init"], json.dumps(fresh()), g, session="H")
            d = st()
            for k in keys:
                d.pop(k, None)
            with open(gf, "w", encoding="utf-8") as w:
                json.dump(d, w)
            return open(gf, "rb").read()

        raw = lacking("fable_escalation")
        code, out = call(["read", "fable_escalation"], repo=g, session="H")
        check("read of a FILLED key the file lacks prints its default, writing nothing", code == 0
              and json.loads(out) == FE0 and open(gf, "rb").read() == raw)
        code, out = call(["peek"], repo=g, session="H")
        check("peek of a file lacking a FILLED key prints its default, the file's bytes unchanged", code == 0
              and json.loads(out).get("fable_escalation") == FE0 and open(gf, "rb").read() == raw)
        code, _ = call(["set", "fable_escalation.choice", '"fable"'], repo=g, session="H")
        check("set into a FILLED key the file lacks saves the key, its other member at its default", code == 0
              and st().get("fable_escalation") == {"source": None, "choice": "fable"})
        check("the fill hands out a copy, KEYS' default left as it was", dict(KEYS).get("fable_escalation") == FE0)
        lacking("fable_escalation")
        code, _ = call(["set", "class", '"HIGH-RISK"'], repo=g, session="H")
        d = st()
        check("a set of another key saves the FILLED key the file lacked, at its default", code == 0
              and d["class"] == "HIGH-RISK" and d.get("fable_escalation") == FE0)
        lacking("fable_escalation")
        code, _ = call(["append", "deferred", '"x"'], repo=g, session="H")
        d = st()
        check("an append saves the FILLED key the file lacked, at its default", code == 0
              and d["deferred"] == ["x"] and d.get("fable_escalation") == FE0)
        lacking("fable_escalation")
        code, _ = call(["init", "--resume"], "{}", g, session="I")
        check("init --resume on a file lacking a FILLED key writes its default", code == 0
              and st().get("fable_escalation") == FE0)
        lacking("format")
        code, out = call(["peek"], repo=g, session="H")
        check("peek on a file lacking format exits 8: format is never filled", code == 8 and out == "")
        raw = open(gf, "rb").read()
        code, _ = call(["init", "--resume"], "{}", g, session="I")
        check("init --resume on a file lacking format exits 8, writing nothing", code == 8
              and open(gf, "rb").read() == raw)
        lacking("phase", "clean_finish")
        codes = [call(["read", k], repo=g, session="H")[0] for k in ("phase", "clean_finish")]
        code, out = call(["peek"], repo=g, session="H")
        check("no fill outside FILLED: read of another key the file lacks still exits 3", codes == [3, 3]
              and code == 0 and "phase" not in json.loads(out) and "clean_finish" not in json.loads(out))
        # ---- address: how a keyed run was addressed, filled for a file an earlier format-2 release wrote ----
        AD0 = {"path": None, "outside": None}
        check("KEYS holds address after unit_folder", "address" in ks
              and ks.index("address") == ks.index("unit_folder") + 1 and dict(KEYS)["address"] == AD0)
        check("KEYS_LINE names address{path outside}", " unit_folder address{path outside} " in " %s " % KEYS_LINE)
        check("FILLED holds address", "address" in FILLED)
        ad = {"path": "/elsewhere/specifications/PRD-ACME-1-x", "outside": True}
        code, _ = call(["init"], json.dumps(dict(fresh(), address=ad)), g, session="H")
        check("init takes address {path, outside}, and it reads back equal", code == 0 and st().get("address") == ad)
        before = open(gf, "rb").read()
        code, _ = call(["set", "address", '"/elsewhere"'], repo=g, session="H")
        check("set refuses address given as a string, writing nothing", code == 3 and open(gf, "rb").read() == before)
        raw = lacking("address")
        code, out = call(["read", "address"], repo=g, session="H")
        check("read of address a file lacks prints its default, writing nothing", code == 0
              and json.loads(out) == AD0 and open(gf, "rb").read() == raw)
        # ---- pre_edit_tree: the tree each review diff is read against, filled the same way ----
        raw = lacking("pre_edit_tree")
        code, out = call(["read", "pre_edit_tree"], repo=g, session="H")
        check("read of pre_edit_tree a file lacks prints null, writing nothing", code == 0
              and json.loads(out) is None and open(gf, "rb").read() == raw)
        code, _ = call(["set", "pre_edit_tree", json.dumps("a" * 40)], repo=g, session="H")
        check("set into it saves the id", code == 0 and st().get("pre_edit_tree") == "a" * 40)
        # ---- report.missing_code: a member added to a key that every earlier format-2 release's file holds ----
        check("KEYS holds report.missing_code, a list, as report's last member", list(dict(KEYS)["report"])[-1] == "missing_code"
              and dict(KEYS)["report"]["missing_code"] == [])
        check("KEYS_LINE names it last in report", " confirmed_cause missing_code} phase46_head " in KEYS_LINE)
        check("FILLED_MEMBERS holds only members KEYS holds, of keys FILLED does not name",
              all(k not in FILLED and isinstance(dict(KEYS)[k], dict) and all(m in dict(KEYS)[k] for m in ms) for k, ms in FILLED_MEMBERS.items()))
        mc = {"line": "Built without the code of ACME-7-01", "entry": 'ACME-7-01, "Save the \u00e4lert": designed'}
        code, _ = call(["init"], json.dumps(fresh(assumptions=[mc["line"]], report={"missing_code": [mc]})), g, session="H")
        check("init takes report.missing_code, and it reads back equal", code == 0 and st()["report"]["missing_code"] == [mc])
        code, _ = call(["init"], json.dumps(fresh(report={"missing_code": "x"})), g, session="H")
        check("init refuses report.missing_code given as a string", code == 3)

        def without_member():
            # a file init wrote, the member deleted from its report on disk: an earlier release's file
            call(["init"], json.dumps(fresh(report={"commands_run": ["make"]})), g, session="H")
            d = st()
            del d["report"]["missing_code"]
            with open(gf, "w", encoding="utf-8") as w:
                json.dump(d, w)
            return open(gf, "rb").read()

        raw = without_member()
        code, out = call(["read", "report.missing_code"], repo=g, session="H")
        check("read of report.missing_code a file lacks prints its default, writing nothing", code == 0
              and json.loads(out) == [] and open(gf, "rb").read() == raw)
        code, out = call(["peek"], repo=g, session="H")
        check("peek prints it too, the file's bytes unchanged", code == 0
              and json.loads(out)["report"].get("missing_code") == [] and open(gf, "rb").read() == raw)
        code, _ = call(["set", "report.missing_code", json.dumps([mc])], repo=g, session="H")
        check("set into it saves the member, the others as they were", code == 0
              and st()["report"].get("missing_code") == [mc] and st()["report"]["commands_run"] == ["make"])
        without_member()
        code, _ = call(["append", "report.missing_code", json.dumps(mc)], repo=g, session="H")
        check("append adds to it", code == 0 and st()["report"].get("missing_code") == [mc])
        without_member()
        code, _ = call(["append", "deferred", '"x"'], repo=g, session="H")
        check("a write of another key saves the member at its default", code == 0 and st()["report"].get("missing_code") == [])
        check("the fill hands out a copy, KEYS' default left as it was", dict(KEYS)["report"]["missing_code"] == [])
        without_member()
        code, _ = call(["init", "--resume"], "{}", g, session="I")
        check("init --resume writes its default", code == 0 and st()["report"].get("missing_code") == [])
        held = []
        for stored in (None, "x", {"missing_code": None}):
            call(["init"], json.dumps(fresh()), g, session="H")
            poke(report=stored)
            code, out = call(["read", "report"], repo=g, session="H")
            held.append(code == 0 and json.loads(out) == stored)
        check("no fill where report is no object, and none over a stored value", held == [True, True, True])
        call(["init"], json.dumps(fresh()), g, session="H")
        poke(report={"commands_run": []})
        check("no fill of a member FILLED_MEMBERS does not name", call(["read", "report.notices"], repo=g, session="H")[0] == 3)
        # the fill acts on an absent key alone: a stored value -- null, an object lacking a member, a wrong
        # type -- is returned as the file holds it, never filled over, so a damaged record still shows
        kept = []
        for stored, choice_exit in ((None, 2), ({"source": "answer"}, 3), ("fable", 2)):
            call(["init"], json.dumps(fresh()), g, session="H")
            poke(fable_escalation=stored)
            raw = open(gf, "rb").read()
            rcode, rout = call(["read", "fable_escalation"], repo=g, session="H")
            pcode, pout = call(["peek"], repo=g, session="H")
            ccode = call(["read", "fable_escalation.choice"], repo=g, session="H")[0]
            kept.append(rcode == 0 and json.loads(rout) == stored and pcode == 0
                        and json.loads(pout).get("fable_escalation", FE0) == stored
                        and ccode == choice_exit and open(gf, "rb").read() == raw)
        check("the fill overwrites no stored fable_escalation: null, a partial object and a string read as stored",
              kept == [True, True, True])

        # origin's URL as an earlier release kept it, user part and all: peek, open and read print it redacted -- every
        # string through strip_userinfo, run_environment.specs_origin through redact_url -- writing nothing; init --resume
        # and every other write store it redacted, init --resume printing the credential line; every credential here is
        # invented
        cred = "https://x-access-token:FAKE0000@git.example.com/o/s.git"
        env0 = {"specs_path": "/specs", "specs_origin": cred, "repos_path": "unresolved",
                "reference_loader": "unobserved"}
        call(["init"], json.dumps(fresh()), g, session="H")
        held = json.load(open(gf, encoding="utf-8"))
        held["run_environment"] = dict(env0)
        held["report"]["commands_run"] = ["git push https://usr7:FAKE1111@git.example.com/o/c.git main"]
        held["assumptions"].append("ran from git@github.com:acme/app.git")
        held["assumptions"].append("read https://www.npmjs.com/package/@angular/core and https://medium.com/@a/p")
        held["assumptions"].append("cloned https://usr7:FAKE2222@git.example.com and ssh://usr7:FAKE3333@h.example/x")
        with open(gf, "w", encoding="utf-8") as fh:
            json.dump(held, fh)
        raw = open(gf, "rb").read()
        held_err, sys.stderr = sys.stderr, io.StringIO()
        try:
            pcode, pout = call(["peek"], repo=g, session="H")
            perr = sys.stderr.getvalue()
        finally:
            sys.stderr = held_err
        check("peek prints the credential line on stderr, naming the file, never the credential",
              perr == CREDENTIAL_LINE.replace("<file>", gf) + "\n")
        rcode, rout = call(["read", "run_environment.specs_origin"], repo=g, session="H")
        acode, aout = call(["read"], repo=g, session="H")
        check("peek and read print origin's URL redacted, every other URL's credential stripped, writing nothing",
              pcode == 0 and rcode == 0 and acode == 0 and "FAKE" not in pout + rout + aout
              and json.loads(pout)["run_environment"]["specs_origin"] == "https://git.example.com/o/s.git"
              and json.loads(rout) == "https://git.example.com/o/s.git"
              and json.loads(pout)["report"]["commands_run"] == ["git push https://git.example.com/o/c.git main"]
              and json.loads(aout)["assumptions"][-3] == "ran from git@github.com:acme/app.git"
              and open(gf, "rb").read() == raw)
        check("read keeps an @ in a URL's path, and strips a userinfo from a URL's authority alone",
              json.loads(aout)["assumptions"][-2]
              == "read https://www.npmjs.com/package/@angular/core and https://medium.com/@a/p"
              and json.loads(aout)["assumptions"][-1] == "cloned https://git.example.com and ssh://h.example/x")
        code, out = call(["init", "--resume"], "{}", g, session="H2")
        stored = json.load(open(gf, encoding="utf-8"))
        check("init --resume stores specs_origin redacted, printing no credential",
              code == 0 and stored["run_environment"]["specs_origin"] == "https://git.example.com/o/s.git"
              and "FAKE" not in out)
        held_err, sys.stderr = sys.stderr, io.StringIO()
        try:
            call(["peek"], repo=g, session="H3")
            perr = sys.stderr.getvalue()
        finally:
            sys.stderr = held_err
        check("peek over a redacted specs_origin prints no credential line", perr == "")
        code, out = call(["set", "run_environment", json.dumps(dict(env0, specs_origin="usr7:FAKE0000@h.example:o/s.git"))],
                         repo=g, session="H2")
        check("set stores run_environment.specs_origin redacted",
              code == 0 and json.load(open(gf, encoding="utf-8"))["run_environment"]["specs_origin"] == "h.example:o/s.git")
        code, out = call(["open", "Phase 2A"], repo=g, session="H2")
        check("open prints the file redacted", code == 0 and "FAKE" not in out)
        # specs_origin is printed by the rule origin-url records by, so a resume compares equal values: an scp-like
        # user that is no plain login name goes, as redact_url takes it, where strip_userinfo would keep it
        held = json.load(open(gf, encoding="utf-8"))
        held["run_environment"]["specs_origin"] = "us%72@git.example.com:o/s.git"
        with open(gf, "w", encoding="utf-8") as fh:
            json.dump(held, fh)
        code, out = call(["read", "run_environment.specs_origin"], repo=g, session="H2")
        check("read prints specs_origin by redact_url", code == 0 and json.loads(out) == "git.example.com:o/s.git")
        # redact-text: stdin, git's output, through redact_text -- needing no repository and no file, bytes coming back
        # as they came -- for dev-workflows:code-handoff's push, which no script of workflows-core's can reach from here
        pushed = ("To https://usr7:pa ss@git.example.com/o/c.git\n ! [rejected] main -> main (fetch first)\n"
                  "error: failed to push some refs to 'https://usr7:pa ss@git.example.com/o/c.git'\npush exit 1\n")
        code, out = call(["redact-text"], pushed, repo=os.path.join(tmp, "no-such-repo"))
        check("redact-text prints git's output redacted, with no repository or file",
              code == 0 and out == ("To https://git.example.com/o/c.git\n ! [rejected] main -> main (fetch first)\n"
                                    "error: failed to push some refs to 'https://git.example.com/o/c.git'\n"
                                    "push exit 1\n"))
        r = subprocess.run([sys.executable, me, "redact-text"], input=b"x https://u:FAKE\xff0@h/x \xfe\n",
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=tmp, env=clean_env())
        check("redact-text gives back a byte that is no UTF-8 as it came",
              r.returncode == 0 and r.stdout == b"x https://h/x \xfe\n" and r.stderr == b"")
        code, out = call(["redact-text", "extra"], "")
        check("redact-text takes no argument", code == 2 and out == "")
        sg = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(me))), "workflows-core", "scripts",
                          "specs-git.py")
        if os.path.isfile(sg):  # a checkout of the repository: the two scripts hold what this one copies
            mine, theirs = open(me, encoding="utf-8").read(), open(sg, encoding="utf-8").read()
            quoting = open(os.path.join(os.path.dirname(sg), "session-branch.py"), encoding="utf-8").read()

            def text_of(source, name):
                at = source.find("\ndef %s(" % name)
                return source[at:source.index("\n\n\n", at)] if at >= 0 else None

            def line_of(source):
                at = source.find("\nCREDENTIAL_LINE = (")
                return source[at:source.index(")\n", at)] if at >= 0 else None

            check("redact_url and CREDENTIAL_LINE are specs-git.py's and redact_text session-branch.py's, byte for byte",
                  all(text_of(mine, n) is not None and text_of(mine, n) == text_of(source, n)
                      for n, source in (("redact_url", theirs), ("redact_text", quoting))) and line_of(mine) is not None
                  and line_of(mine) == line_of(theirs))

    selftest_dispatch(check, call)
    if failures:
        for n in failures:
            print("FAIL %s" % n)
        print("run-state selftest: FAIL")
        return 1
    print("run-state selftest: PASS (%d checks)" % checks[0])
    return 0


def selftest_dispatch(check, call):
    """tree-record, before-dispatch and after-dispatch in a repository of their own."""
    def go(*argv):
        code, out = call(list(argv), repo=repo, session="S")
        return code, out

    def got(key):
        return json.loads(go("read", key)[1])

    def put(name, text):
        path = os.path.join(tmp, name)
        with open(path, "w", encoding="utf-8") as w:
            w.write(text)
        return path

    def git(*args):
        subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True, stdout=subprocess.DEVNULL)

    def report(status, *more, steps="3 coded; 4 left to the caller \u2014 it runs the suite", degraded="none"):
        with open(got("step_groups.-1.report"), "w", encoding="utf-8") as w:
            w.write("## Code Writer Report\n- **Status**: %s\n- **Mode**: step\n- **Steps**: %s\n- **Install scripts left to the "
                    "caller**: none\n- **Degraded inputs**: %s\n\n%s\n" % (status, steps, degraded, "\n\n".join(more)))

    with tempfile.TemporaryDirectory() as tmp:
        repo, folder = os.path.join(tmp, "a repo"), os.path.join(tmp, "scratch pad")
        os.mkdir(folder)
        subprocess.run(["git", "init", "-q", repo], check=True)
        with open(os.path.join(repo, "a.txt"), "w") as w:
            w.write("one\n")
        git("add", ".")
        git("commit", "-qm", "one")
        plan, spec = put("plan.md", "### Steps\n3. x\n"), put("a spec.md", "s")
        check("init starts the state the dispatch rows work on", call(["init"], "{}", repo=repo, session="S")[0] == 0)
        state = {"class": "HIGH-RISK", "files": {"plan_file": plan}, "spec_context": {"spec_paths": [spec]}, "task_shape": "bug",
                 "routing": {"block": {"classification": "HIGH-RISK", "implementation_model": "opus", "current_model": "claude-opus-5-6"}},
                 "coding_model": "opus", "pre_existing_dirty": [{"path": "my notes.txt"}],
                 "patches": [{"path": "/p", "patch": "s/p.patch", "temp": False, "outcome": "refused", "files": None}]}
        for key, value in state.items():
            go("set", key, json.dumps(value))

        code, out = go("tree-record", "before patch-apply")
        tree = got("tree")
        check("tree-record keeps the snapshot, HEAD and when", code == 0 and tree["when"] == "before patch-apply"
              and len(tree["head"]) == 40 and os.path.isfile(tree["snapshot"]) and out == "")
        check("tree-record refuses an action it does not know", go("tree-record", "before lunch")[0] == 2
              and go("tree-record", "after check-run:tests")[0] == 2)
        check("nor a bisect, which runs in a clone of its own and changes no tree of the run's", go("tree-record", "before bisect")[0] == 2)
        shot = put("shot.json", "{}")
        go("tree-record", "after check-run:lint", "--snapshot", shot)
        with open(got("tree")["snapshot"], encoding="utf-8") as r:
            check("tree-record takes a snapshot handed to it, and leaves the file", r.read() == "{}" and os.path.isfile(shot))
        real, globals()["beside"] = beside, lambda *a, **k: (2, b"", "no git here")
        try:
            before = got("tree")
            code, out = go("tree-record", "before note")
        finally:
            globals()["beside"] = real
        check("a tree-record that cannot be made stops nothing and says so", code == 0 and got("tree") == before
              and "before note: no git here" in out and got("assumptions")[-1] + "\n" == out)

        code, out = go("before-dispatch", "code-writer", "--steps", "[3, 4]", "--tmp", folder)
        check("before-dispatch waits for the Fable guard, writing nothing", code == 10 and got("step_groups") == []
              and json.loads(out)["class"] == "HIGH-RISK" and os.listdir(folder) == [])
        go("set", "fable_escalation", json.dumps({"source": "answer", "choice": "opus"}))
        code, out = go("before-dispatch", "code-writer", "--steps", "[3, 4]", "--tmp", folder)
        made = json.loads(out)
        with open(made["request"], encoding="utf-8") as r:
            asked = r.read()
        entry = got("step_groups.-1")
        check("before-dispatch records the dispatch", code == 0 and entry["steps"] == [3, 4] and entry["plan"] == "first"
              and entry["attempt"] is None and entry["status"] is None and entry["model"] == made["model"] == "opus"
              and entry["report"] == made["report"] and os.path.dirname(made["report"]) == folder
              and got("tree.when") == "before dispatch:code-writer" and stamped_at(entry.get("started")))
        check("before-dispatch fills the request", asked == "\n".join((
            "## Code Writer Request", "mode: step", "plan_file: " + plan, "steps: [3, 4]", "spec_paths:", "  - " + spec,
            "summary_file: none", "repo_root: " + os.path.realpath(repo), "diff_so_far: none", "earlier_reports: none", "patches:",
            "  - patch: s/p.patch", "    outcome: refused", "task_shape: bug", "class: HIGH-RISK", "scratch_checkout: HEAD",
            'pre_existing_dirty: ["my notes.txt"]', "failure_input: none", "model_routing:", "  classification: HIGH-RISK",
            "  implementation_model: opus", "report_file: " + made["report"])) + "\n")

        report("needs_decision", "### Settled by the run\n- kept the name \u2014 as the plan has it\n  and as the code has it\n- _or_ none",
               "### Runs\n- `npm test x` \u2014 red \u2014 decides 1", "### Tool runs\n- none", "### Out of scope\n- repository `b` \u2014 y",
               "### Known limits\n- an empty list is refused \u2014 `a.py:3` \u2014 no caller sends one\n- _or_ none",
               "### Decision\nQuestion: which?\nOptions:\n1. this\n2. that\nAlready coded: 3", degraded="summary_file at /s")
        code, out = go("after-dispatch", "code-writer", "--status", "needs_decision")
        back = json.loads(out)
        check("after-dispatch folds a readable report", code == 0 and back["readable"] and got("step_groups.-1.status") == "needs_decision"
              and got("assumptions")[-2:] == ["kept the name \u2014 as the plan has it and as the code has it",
                                              "code-writer (steps 3, 4) worked without summary_file at /s, which it could not read"]
              and got("report.commands_run") == ["`npm test x` \u2014 red \u2014 decides 1 (in the scratch checkout of HEAD)"])
        check("after-dispatch gives what the run acts on", back["out_of_scope"] == ["repository `b` \u2014 y"] and "1. this" in back["decision"]
              and back["steps"].startswith("3 coded") and back["tool_runs"] == [] and "blocked" not in back)
        check("after-dispatch records each known limit as accepted", "Known limit, accepted: an empty list is refused \u2014 `a.py:3` \u2014 no caller sends one"
              in got("assumptions") and "known_limits" not in back)
        check("after-dispatch persists the report, takes its record, and removes the request", not os.path.exists(made["request"])
              and got("tree.when") == "after dispatch:code-writer" and "step_groups.0.report" in got("durable"))
        check("after-dispatch refuses a dispatch that has returned", go("after-dispatch", "code-writer", "--status", "done")[0] == 2)

        go("set", "step_groups.-1.answer", '"this: \\"one\\""')
        with open(os.path.join(repo, "a.txt"), "a") as w:
            w.write("two\n")
        with open(plan, "a") as w:
            w.write("## Re-plan \u2014 the rest\n")
        made = json.loads(go("before-dispatch", "code-writer", "--steps", "[4]", "--tmp", folder, "--resume-note")[1])
        with open(made["request"], encoding="utf-8") as r:
            asked = r.read()
        with open(got("files.partial_diff_file"), encoding="utf-8") as r:
            check("a later request carries the diff, the reports and the answer", "+two" in r.read()
                  and "  - report: %s\n    plan: first\n    answer: \"this: \\\"one\\\"\"\n" % got("step_groups.0.report") in asked
                  and got("step_groups.-1.plan") == "re-plan" and asked.endswith("complete the work.\n") and made["left_out"] == [])
        report("done", steps="4 coded")
        for status, text, why in (("none", None, "none of the four"), ("done", "nothing", "no ## Code Writer Report")):
            if text is not None:
                go("set", "step_groups.-1.status", "null")
                with open(got("step_groups.-1.report"), "w") as w:
                    w.write(text)
            back = json.loads(go("after-dispatch", "code-writer", "--status", status)[1])
            check("after-dispatch writes failed where there is no answer: " + why, not back["readable"] and why in back["why"]
                  and got("step_groups.-1.status") == "failed")
        go("before-dispatch", "code-writer", "--steps", "[4, 5]", "--tmp", folder)
        report("done", steps="4 coded")
        back = json.loads(go("after-dispatch", "code-writer", "--status", "done")[1])
        check("a step the report does not mark is no answer", not back["readable"] and "leaves out step 5" in back["why"])

        check("a fix attempt needs what broke", go("before-dispatch", "code-writer", "--attempt", "1", "--tmp", folder)[0] == 2)
        go("set", "files.failure_file", json.dumps(put("fail.md", "x")))
        made = json.loads(go("before-dispatch", "code-writer", "--attempt", "1", "--tmp", folder)[1])
        with open(made["request"], encoding="utf-8") as r:
            asked = r.read()
        entry = got("step_groups.-1")
        check("a fix attempt's request and entry", "mode: fix" in asked and "steps: none" in asked and "scratch_checkout: none" in asked
              and "failure_input: " + os.path.join(tmp, "fail.md") in asked and entry["attempt"] == 1 and entry["plan"] is None)
        go("before-dispatch", "code-writer", "--attempt", "directed", "--tmp", folder)
        check("a dispatch the run died in is written failed first", [e["status"] for e in got("step_groups")][-2:] == ["failed", None])
        report("blocked", "### Blocked\nthe step names a file that is not there")
        check("a fix attempt is blocked by an unreadable input alone",
              not json.loads(go("after-dispatch", "code-writer", "--status", "blocked")[1])["readable"])
        go("before-dispatch", "code-writer", "--attempt", "2", "--tmp", folder)
        report("done", "### Not fixed\n- _or_ none", steps="n/a")
        back = json.loads(go("after-dispatch", "code-writer", "--status", "done")[1])
        check("a fix attempt's done is read by its Not fixed", back["readable"] and back["not_fixed"] == [])
        go("before-dispatch", "code-writer", "--attempt", "3", "--tmp", folder)
        with open(request_file(got("step_groups.-1.report")), encoding="utf-8") as r:
            asked = r.read()
        check("an earlier fix attempt's report names no plan", "plan: None" not in asked and asked.count("    plan: ") == 1)
        report("done", "### Settled by the run\n- the marker opens with <!-- and ends elsewhere\n- `<!-- x -->` stays <!-- a note -->",
               "### Not fixed   <!-- mode: fix only -->\n- x \u2014 none found", "### Duplicates\n- it closes with -->", steps="n/a")
        back = json.loads(go("after-dispatch", "code-writer", "--status", "done")[1])
        check("a comment mark in an item takes nothing of the report", back["readable"] and back["not_fixed"] == ["x \u2014 none found"]
              and back["duplicates"] == ["it closes with -->"]
              and got("assumptions")[-2:] == ["the marker opens with <!-- and ends elsewhere", "`<!-- x -->` stays"])
        check("a tree record leaves no file of its own", not [n for n in os.listdir(durable_dir(state_path(repo))) if n.startswith(TEMP_PREFIX)])

        os.unlink(spec)
        held = got("step_groups")
        code, out = go("before-dispatch", "code-writer", "--steps", "[5]", "--tmp", folder)
        check("before-dispatch names a path that is gone, writing nothing", code == 6 and out == spec + "\n" and got("step_groups") == held)
        check("the two dispatch calls are code-writer's alone", go("before-dispatch", "review-fixer")[0] == 2
              and go("after-dispatch", "test-writer", "--status", "done")[0] == 2)
        check("the three calls are guarded", all(call(list(a), repo=repo, session="T")[0] == 9 for a in (
            ("tree-record", "before note"), ("before-dispatch", "code-writer", "--steps", "[5]"),
            ("after-dispatch", "code-writer", "--status", "done"))))


def stamped_at(v):
    return isinstance(v, str) and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", v) is not None


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    try:
        sys.stdin.reconfigure(encoding="utf-8", errors="surrogateescape")
    except (AttributeError, ValueError):
        pass
    session = os.environ.get("CLAUDE_CODE_SESSION_ID") or None
    try:
        run(utf8_argv(argv), sys.stdin, sys.stdout.buffer,
            session=utf8_argv([session])[0] if session else None)
        return 0
    except Fail as e:
        sys.stderr.write("run-state.py: %s\n" % e)
        return e.code
    except UnicodeError as e:  # a traceback's exit 1 would read as no file
        sys.stderr.write("run-state.py: a character in the input cannot stand in a file's name: %s\n" % e)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
