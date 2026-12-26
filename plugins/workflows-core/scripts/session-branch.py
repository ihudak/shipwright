#!/usr/bin/env python3
"""session-branch.py — keep a specs repository's session files on a per-user session branch
where its default branch takes no direct push.

Run by workflows-core:specs-repo-git §8 (session-branch mode), and around each move of the
specs checkout by that reference and by workflows-core:phase-handoff; and, as replay, by
workflows-core:specs-repo-git §4 step 6 where origin rejected a push of the run's session-file
commits. Its own_change is run by workflows-core:specs-repo-git §4 step 1's landing, through
specs-git.py, which imports it: a run's own change to its session files, applied per path onto
another commit. The rules are that reference's; this script is their plumbing, and a change to
either is a change to both.
Python standard library only.

Every git call is built in one place, _command. A read (READS) is made inert by git-read.py, loaded from beside this
file: no program the repository's configuration names is run by it -- no filter, file-system monitor, external diff,
gpg, merge driver or hook. A call on a scratch index (its env sets GIT_INDEX_FILE) is inert whatever it asks, save one:
storing a session file for a commit is a write, and runs the filter that applies to it, as git add does (store_blob);
so is writing one back into the work tree, as a checkout does (write_through).
The writes, the fetches and the calls that run nothing (PLAIN) are plain git, and a subcommand in neither set is not run.
Where the inert read can give only the unfiltered form of a file -- a filter driver applies to it, git-lfs say -- what
is asked of it is answered from what the index, or store_blob, recorded of the file, or not at all (changed_paths,
status_records, worktree_blob, worktree_form, write_from); and two versions of such a file are never merged
(filter_named). In a partial clone an object the clone lacks is never fetched by a read and
never read as absent (partial, blob); a fetch made on purpose brings what the reads after it need (fetch).
Of what a git call prints only what is known to be safe is quoted, since a program the configuration names can say a
password: git's own messages, by its log of the call, and a hook's words (_watched, without_commands).

  session-branch.py --specs <root> mode --default <name>
  session-branch.py --specs <root> sync --branch <b> --default-ref <ref>
  session-branch.py --specs <root> commit --branch <b> --default-ref <ref> --message <m> [--include-ahead]
  session-branch.py --specs <root> lift --branch <b>
  session-branch.py --specs <root> put-back --branch <b> --default-ref <ref>
  session-branch.py --specs <root> replay --branch <b> [--register-rebuild <path>] [--set-upstream]
                    [--attempts 3] [--fetch-seconds 60] [--push-seconds 60]
  session-branch.py --selftest

<root> is the specs repository's top level. Nothing here switches a branch, moves HEAD,
pushes, or writes a working-tree path outside specs-repo-git §2.1's session-file shapes,
save replay (specs-repo-git §4 step 6, outside session-branch mode): it moves the default or
a plugin branch onto the run's commits replayed onto origin's, in one locked transaction --
where the checkout stands on that branch, HEAD moves with it, and read-tree -m -u carries the
checkout's index and files to the new tip, refusing before anything moves where that would
write over a path the user changed, left untracked or ignores -- and only then pushes that tip.
Its time is one figure with the reference's Bash timeout for the call, 420 s: the CLI defaults'
3 attempts x (fetch 60 s + push 60 s, each with the 2 s from SIGTERM to SIGKILL) = 372 s of
capped git at most, leaving 48 s for the replays and register rebuilds, under the Bash tool's
600 s ceiling.
The session branch moves only by update-ref with its old value, so a concurrent run fails
instead of overwriting. Output is one JSON object on stdout.
Exit 0: it ran, whatever it found. Exit 2: it could not run (usage, not a repository's top
level, an unexpected git failure, any other exception), printing one "session-branch: not run
(...)" line on stderr; the caller reports it and the run continues. A replay that exits 2
after it moved a branch first prints its partial result -- moved true -- on stdout, so the
caller can say what stands.
"""

import argparse
import collections
import contextlib
import errno
import hashlib
import importlib.util
import io
import json
import os
import posixpath
import re
import shlex
import shutil
import signal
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

HERE = os.path.dirname(os.path.abspath(__file__))
SPECS_REPO_GIT = os.path.join(HERE, "..", "references", "specs-repo-git.md")
BRANCH_NAMING = os.path.join(HERE, "..", "references", "branch-naming.md")

# specs-repo-git §2.1's classifier, character for character; the selftest fails where they differ.
ARTIFACT = [
    r"^(specs|specifications|vis)/.+/dev-workflows/",
    r"^documentation/[^/]+/dev-workflows/",
    r"^dev-workflows-feedback/",
    r"^dev-workflows-cost/",
    r"^security/[^/]+/(runs/|scans/|dev-workflows/|register\.(json|md)$)",
    r"^(specs|specifications|vis)/.+/(implementation|follow-ups|pr-draft|[^/]+-implementation-gaps|_security)\.md$",
]
EXCLUDED = (r"^(specs|specifications|vis)/(.+/)?(brd|grounding|interview|design|attachments|revisions"
            r"|bundle-[0-9]{8}|customer-sent-[0-9]{8}|Doc screenshots)/")
_ARTIFACT_RE = [re.compile(p) for p in ARTIFACT]
_EXCLUDED_RE = re.compile(EXCLUDED)
# specs-repo-git §2.1 step 1's passed-over name: a temporary file specs_git_tail.py's create or replace writes beside
# its target (its TMP_PREFIX), which a process killed part way leaves there; never staged, and never OTHER.
TRANSIENT = r"(^|/)\.tmp-[^/]*$"
_TRANSIENT_RE = re.compile(TRANSIENT)

# branch-naming §4's skip list; the selftest fails where they differ.
IDENTITY_SKIP = frozenset(("feat", "feature", "fix", "bugfix", "hotfix", "docs", "chore", "release", "story",
                           "idea", "prd", "ard", "spec", "epics", "design", "ready", "brd", "frames", "kb", "conformance",
                           "session"))

# follow-ups.md, one task per line, merges with git's union driver. The overwritten shapes and the
# register files are unset (-merge), so a merge keeps the session branch's version whole
# (merge-tree -X ours) rather than splicing two versions line by line. No block-shaped file is
# named: union matches lines, not entries, and fuses two entries that share lines, so sync settles
# such a file from its three blobs (entry_set_merge), and a user's own merge of one stops on a
# conflict rather than fusing two entries silently.
ATTR_BEGIN = "# BEGIN workflows-core session-branch: written by session-branch.py, do not edit"
ATTR_END = "# END workflows-core session-branch"
ATTRIBUTES = [
    "**/follow-ups.md merge=union",
    "**/dev-workflows/resume.md -merge",
    "**/pr-draft.md -merge",
    "**/*-implementation-gaps.md -merge",
    "security/*/register.json -merge",
    "security/*/register.md -merge",
]
ZERO = "0" * 40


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


QUOTE_CAP = 300  # characters of a git message a message of this script quotes


# Of what a git call printed only what is known to be safe is shown (without_commands): a program the configuration names can
# say anything, a password on its command line too, and in any words, git's among them. What a call did is in git's own event
# log (GIT_TRACE2_EVENT, from 2.22 on). Of one call, as a CompletedProcess's `ran`:
#   messages  {the first line of a message git printed: [(the message, what is shown of it)]}
#   lines     the command lines that ran, in each form a text can hold; words, the words of them that no line but git's own may repeat
#   hooks     the hooks that ran; hidden, whether their words cannot be told from another program's
#   failed    whether another program than a hook's file failed; ours, what this script says of that itself
#   asked     what git was asked for, a branch by its short name
#   logins    [(what git started to log in with: askpass, helper or ssh; its exit code, None where git did not see it end, as of an ssh)]
#   answered  whether the server spoke git's protocol, which it does once it has let this machine in
Ran = collections.namedtuple("Ran", "messages lines words hooks hidden failed ours asked logins answered")
_PLAIN = re.compile(r"[\w./+~-]+")  # one plain word: a program's name or its path, which holds no argument
_QUESTION = re.compile(r"(?:User|Pass)\w+ for '")  # how git's question to an askpass program opens, in every language
_QUOTED = r"'(?:[^']|'\\'')*'"  # one word as git quotes it for a shell
# Command lines that hold no secret, whole: the credential helper two forges' own clients set up, which nearly each https push
# there runs, and git's own for the other end of a push or a fetch, whose path git prints itself.
_NO_SECRET = re.compile(r"(?:[\w./+~-]*/)?(?:gh|glab) auth git-credential|git-(?:receive|upload)-pack " + _QUOTED)
# What git prints and does not log, each in a form of its own: a ref a push did not move, what the server said over the
# connection, advice. A program can take the form, so none is shown where one failed, or where it repeats a word of a command;
# save a ref line, of refs git was asked to push, with a reason that is git's, a server's git's or a forge's own.
_UNLOGGED = re.compile(r" ! \[[a-z ]+\] |remote: |hint: ")
_REFUSED = re.compile(r"( ! \[(?:remote )?rejected\] +(\S+) -> (\S+) \()(.*)\)")
_REASON = re.compile(r"fetch first|non-fast-forward|already exists|needs force|stale info|remote ref updated since checkout|atomic (?:push|transaction) failed|"
                     r"(?:(?:pre-receive|protected branch) )?hook declined|push declined due to (?:repository rule violations|email privacy restrictions)|"
                     r"branch is currently checked out|deletion prohibited|(?:new shallow roots|shallow update) not allowed|failed to (?:update ref|lock)|unpacker error")
# Terminal codes: a title, a colour or a move, a letter struck over, and what a terminal does not show.
_CODES = re.compile(r"\x1b\][^\x07\x1b\n]*(?:\x07|\x1b\\)|\x1b\[[0-?]*[ -/]*[@-~]|\x1b[ -/]*[0-~]|[^\n]\x08|[\0-\x08\x0b\x0c\x0e-\x1f\x7f]")
_CONTROL = re.compile(r"[\0-\x08\x0b-\x1f\x7f]")  # for which git prints a ?
_VALUE = re.compile(r"%(?:\d+\$)?[-+ #0]*[\d*]*(?:\.[\d*]*)?(?:hh?|ll?|[jzt])?[A-Za-z]")  # where a message's form, as git logs it, takes a value
# ssh's, a forge's and a signing program's fixed messages: what varies in one is a host, a port, a user, a login method, a path, a
# repository's name with its owner's, a kind of key, a signing key's name or a git command's, and a reason out of a list.
_HOST, _NET = r"[\w.:%\[\]-]+", r"(?:Connection|Operation) timed out|Connection (?:refused|reset by peer)|No route to host|Network is unreachable|Host is down"
_FIXED = re.compile("|".join((
    r"(?:\S+@)?%s: Permission denied \([\w,-]+\)\." % _HOST, r"ssh: connect to host %s port \d+: (?:%s)" % (_HOST, _NET),
    r"ssh: Could not resolve hostname %s: (?:nodename nor servname provided, or not known|Name or service not known|Temporary "
    r"failure in name resolution|No address associated with hostname)" % _HOST,
    r"(?:kex_exchange_identification|client_loop): (?:%s|Connection closed by remote host)" % _NET,
    r"@ +WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED! +@", r"Host key verification failed\.",
    r"(?:Host key for %s has changed|No [\w-]+ host key is known for %s) and you have requested strict checking\." % (_HOST, _HOST),
    r"(?:ERROR|remote): (?:Repository not found|Permission to [\w.-]+(?:/[\w.-]+)+ denied to (?:deploy key|[\w.\[\]-]+)|Write access to repository not granted)\.? *",
    r"(?:ERROR|remote: (?:ERROR|GitLab)): (?:You are not allowed to (?:(?:push|upload|download) code(?: (?:to|from) this project| to protected branches on this project)?|"
    r"force push code to a protected branch on this project|(?:create|delete) protected branches (?:on|from) this project)|The project you were looking for could "
    r"not be found or you don't have permission to view it|This project was archived, so it is read-only|You can't push code to an archived project|"
    r"This deploy key does not have write access to this project)\. *",
    r"ERROR: You're using an? (?:RSA|DSA|ECDSA|Ed25519) key(?: with SHA-1)?, which is no longer allowed\.(?: Please use a newer client or a different key type\.)?",
    r"fatal: '[^']+' does not appear to be a git repository", r"git: '[\w-]+' is not a git command\. See 'git --help'\.",
    r"gpg: (?:signing failed|skipped \"[^\"]+\"): (?:(?:No|Unusable) secret key|Inappropriate ioctl for device|Operation cancelled|"
    r"Timeout|Bad passphrase|No pinentry)", r"\(no gpg output\)", r"(?:Couldn't load|No private key found for) public key \"?[^\s\"]+\"?(?:: No such file or directory)?\??")))
# Of git's messages those that hold what a program said, and are shown without: a signing key's command, a credential helper,
# a filter that speaks git's protocol, an ssh command that does, a remote helper.
_SAID_AT = r"gpg\.ssh\.defaultKeyCommand |invalid credential line|url has no scheme|credential url cannot|[Uu]nexpected line|protocol error: |invalid ls-refs response"
_SAID_ON = r" for 'quit'$|helper said"  # further on in the message
_REPEATS = re.compile(r"%s|.*(?:%s)|subprocess .* unsupported capability|external filter .* signaled that" % (_SAID_AT, _SAID_ON), re.DOTALL)
# A shell's message about a command opens with that command, zsh's with its own name; a line's number or the reason follows.
_SHELL_LINE = re.compile(r"(.*?): (?:(?:line )?\d+: |syntax error |[^:]+: (?:(?:command )?not found|No such file or directory|[Pp]ermission denied|"
                         r"[Ii]s a directory|cannot execute.*)$)|z?sh:\d+: ")
# What a git says of a program that failed or did not start, which no log holds where a hook started that git without the variable;
# the hook can print it with something ahead. By family, as git 2.56.1's source has them, since one failure has many wordings and
# which one comes can be chance: _REPEATS' and others that hold a program's words; a filter, and what speaks git's protocol with
# it; the connection, and what came over it that is not the protocol; a program's start and its end; a login; a signature. What
# compilers and linters say is none of them. In pairs: what stands first, and what stands anywhere behind the first place that has
# it, looked for once, since a hook's line can be a whole report and hold a prefix thousands of times.
_FAILS, _TELLS = r"(?:fatal|error): ", r"(?:fatal|error|warning): "
_FAILED_THERE = tuple((re.compile(first), re.compile(then)) for first, then in (
    (_TELLS + r"(?:%s|url contains |ignoring capabilities after |remote (?:advertised|reported) )" % _SAID_AT, ""),
    (_TELLS, _SAID_ON + "| unexpectedly said"),
    (_TELLS + "subprocess ", " unsupported capability"),
    (_TELLS + "external filter ", " signaled that"),
    (_FAILS + r"(?:Could not write (?:client identification|requested |flush packet)|Version \d+ not supported|(?:flush )?packet write |read error: |"
     r"remote error: |the remote end hung up|Could not read from remote|RPC failed|(?:git )?(?:fetch|send|upload)-pack: |remote-curl: |helper |"
     r"(?:expected |invalid (?:un)?)shallow|unexpected (?:flush packet|'ready')|expected (?:flush after |response end packet|DELIM|packfile to be sent|no other sections)|"
     r"invalid (?:server response|(?:ref )?status (?:line )?from remote)|remote (?:unpack failed|did not send)|error (?:on bundle-uri response|processing (?:acks|shallow|wanted))|"
     r"mismatched algorithms|(?:the )?server does(?: not|n't) support|unknown response to connect|malformed response in ref list|"
     r"unable to |cannot (?:run|exec|spawn|fork|start|create (?:standard|pipe|async))|exec '|fork \(async\) failed|Execution of '|waitpid |external diff died|"
     r"could(?: not|n't) run |error while running |while expanding alias |(?:failed to run|running trailer) command '|there was a problem with the editor|"
     r"could not read (?:User|Pass)|Authentication failed|credential |refusing to work with credential|"
     r"gpg failed |ssh-keygen |failed to (?:write commit object|sign |get the ssh fingerprint))", ""),
    (_FAILS + "expected '", "', received "),
    (_FAILS, r"(?:external|clean|smudge) filter | was not filtered properly|subprocess '|remote[ -]helper | specified by server$|wanted-ref|acknowledgment line|ACK/NAK|"
     r"\(\) in child failed| died of signal |textconv command '")))


def _fails_there(line):
    """Whether <line>, one of a hook's, holds git's word that a program failed (_FAILED_THERE)."""
    return any(at and then.search(line, at.end()) for first, then in _FAILED_THERE for at in (first.search(line),))


def _words(line, root, given=()):
    """The words of the command line <line> no line but git's own may repeat: each as it is written and as the shell reads it,
    and each part of it a =, a :, a comma, an @ or an & ends or that is glued to a one-letter option; save its program's name,
    a single character, what git gave the command (<given>) and a file of <root>, as a filter's %f. So a hook's own words can
    still repeat a password changed in form, or one that is also a file's name there."""
    line = re.sub(_QUOTED, lambda m: " " if os.path.lexists(os.path.join(root, m[0][1:-1])) else m[0], line)
    try:
        read = shlex.split(line)
    except ValueError:  # a quote left open
        read = []
    parts = lambda words: {x.strip() for w in words for x in (w, *re.split(r"[=:,@&]", w), *re.findall(r"(?s)^-\w(.+)", w))}
    program = (read or line.split() or [""])[0]
    return {w for w in parts(re.split(r"[\s'\"`;|&()<>{}\\]+", line) + read) - parts(given)
            if (len(w) > 2 or re.fullmatch(r"\w\w", w)) and not (w == program and _PLAIN.fullmatch(w))}


def _forms(lines):
    """<lines>, each as it is, as git prints it, and as it stands in a text whose terminal codes are gone (without_commands)."""
    return list(dict.fromkeys(y for x in lines for y in (x, _CONTROL.sub("?", x), _CODES.sub("", x)) if y))


def _configured(lines, values):
    """Those of <values>, what git's messages were given, that are one of the command lines <lines> as the configuration has it: with
    %f for a file's path, whatever its name and wherever it is, and %% for %. Each part between two paths is taken where it first
    stands, and not looked for again, since a file's name or a server's answer can hold any number of %f."""
    def fits(line, first, *rest):
        at = len(first) if line.startswith(first) else -1
        for x in rest[:-1]:
            found = line.find(x, at) if at >= 0 else -1
            at = found + len(x) if found >= 0 else -1
        return 0 <= at <= len(line) - len(rest[-1]) and line.endswith(rest[-1])

    known, out = set(lines), []
    for v in dict.fromkeys(values):
        parts = [x.replace("%%", "%") for x in v.split("%f")]
        if any(fits(line, *parts) for line in known) if parts[1:] else parts[0] in known:
            out.append(v)
    return out


def _child(e):
    """Of a program a git started, as its log has it (<e>): (its kind, its command lines, what git gave it)."""
    argv, kind = e["argv"], e.get("child_class") or ""
    lines, given = [argv[0]], argv[1:]
    if kind == "transport/ssh" or argv[1:2] == ["-G"]:
        kind = "ssh command"
        lines += argv[-1:] if e["child_class"] == "transport/ssh" else []  # what the shell at the other end is given
        given = argv[1:-1]
    elif e["use_shell"]:
        helper = re.fullmatch(r"(?s)(?:git credential-)?(.*) (?:get|store|erase|capability)", argv[0])
        kind = "hook" if kind == "hook" else "filter" if kind == "subprocess" else "credential helper" if helper else \
            "file-system monitor" if len(argv) == 3 and argv[1] in "12" else "program"
        lines += [helper[1]] if helper else []  # as the configuration has it, and git's messages
    elif not _QUESTION.match(argv[-1]) and kind != "hook":  # else an askpass program, given git's question
        kind = "signing program"
        if argv[1:3] not in (["--status-fd=2", "-bsau"], ["-Y", "sign"]):  # its arguments are the user's own
            lines, given = [argv[0], shlex.join(argv), " ".join(argv)], ()
    return kind, [x for x in dict.fromkeys(lines) if not (_PLAIN.fullmatch(x) or _NO_SECRET.fullmatch(x))], given


def _ran(told, said, root):
    """The Ran of a call, from <told>, the events of git, of each git it started and of each a hook started with its environment;
    <said>, what the call printed, tells of a git started without. None where the events do not say."""
    messages, lines, values, words, hooks, ours, signs, logins = {}, [], [], set(), set(), {}, set(), []
    try:
        events = [json.loads(x) for x in told.decode("utf-8", "replace").split("\n") if x]
        begun = next((e for e in events if e["event"] == "start"), None)
        asked = {x[len("refs/heads/"):] if x.startswith("refs/heads/") else x for a in begun["argv"] for x in a.split(":")}
        # a log that breaks off, for a full disk or a git that was ended, can lack the program that failed
        hidden = failed = not any(e["event"] == "exit" and e["sid"] == begun["sid"] for e in events)
        codes = {(e["sid"], e["child_id"]): e["code"] for e in events if e["event"] == "child_exit"}
        for e in events:
            if e["event"] == "error":
                text, form = _CONTROL.sub("?", e["msg"]), e["fmt"]  # as git prints it
                filled = re.fullmatch("(.*)".join(map(re.escape, _VALUE.split(form))), e["msg"], re.DOTALL)
                values += filled.groups() if filled else ()
                unlogged = re.match(r"cannot create standard \w+ pipe for (.*): ", e["msg"], re.DOTALL)  # it logs no start of such a one
                lines += _child({"argv": [unlogged[1]], "use_shell": True})[1] if unlogged else []
                # an ssh command can speak for the server: git ends without waiting for it, so it counts as failed
                shown = re.sub(r"%[.\d*]*\w", "...", form) if _REPEATS.match(text) or failed and text.startswith("remote error: ") else text
                if e["sid"] in signs and form.split("\n")[-1] == "%s":  # what the signing program said
                    own, rows = form.count("\n"), text.split("\n")
                    shown = "\n".join(rows[:own] + [x for x in rows[own:] if _FIXED.fullmatch(x)])
                messages.setdefault(text.split("\n")[0], []).append((text, shown))
            elif e["event"] == "child_start" and (e["use_shell"] or e["argv"][0] != "git" and e.get("child_class") != "dashed"):
                (kind, held, given), code = _child(e), codes.get((e["sid"], e["child_id"]))
                probe = e["argv"][1:2] == ["-G"]  # git asks an ssh for its settings first, and goes on whatever it says
                login = ("ssh" if e.get("child_class") == "transport/ssh" else "helper" if kind == "credential helper" and e["argv"][0].endswith(" get")
                         else "askpass" if not e["use_shell"] and _QUESTION.match(e["argv"][-1]) and kind != "hook" else None)
                logins += [(login, code)] if login else []
                if kind == "hook":
                    hooks.add(e["argv"][0])
                signs |= {e["sid"]} if kind == "signing program" else set()
                lines += held
                words.update(*(_words(x, root, given) for x in _forms(held)))
                bad = code != 0 and not probe and (kind != "hook" or e["use_shell"])
                failed |= bad
                # A program that ran and failed can have said anything, a key it holds itself too; one that did not start leaves
                # the shell's line alone. And a word the shell makes as it runs is not known: from a backtick or a $, but for
                # git's arguments and the home folder.
                hidden |= bad and kind != "hook" and code not in (126, 127)
                hidden |= any(re.search(r"`|\$(?![@*0-9]|HOME\b|\{HOME\})", x) for x in held) and (bad or kind == "hook")
                if code in (126, 127) and e["use_shell"] and (probe or kind != "ssh command"):  # else it can be the far shell's
                    name = re.match(r"(?:git credential-)?(?!(?:\S*/)?(?:env|exec|nice|sudo|sh|bash) )([\w./+~-]+)(?: [^;&|<>(){}`\n]*)?$", e["argv"][0])
                    ours["%s: the %s git ran %s%s" % ("warning" if kind == "file-system monitor" else "error", kind,
                         "was not found" if code == 127 else "could not be run", ": " + name[1] if name else "")] = None
    except (ValueError, KeyError, TypeError, AttributeError, IndexError):
        return None
    if hooks and any(_fails_there(x) and x.partition(": ")[2] not in messages for x in said.split("\n")):
        hidden = failed = True
    lines = _forms(lines + _configured(lines, values))
    return Ran(messages, sorted(lines, key=len, reverse=True), words, hooks, hidden, failed, tuple(ours), asked, logins,
               any(e["event"] == "data" and e.get("key") == "negotiated-version" for e in events))


_LOG, _swept = "session-branch-log-", []  # how a log's folder's name starts; whether this process has looked for old ones


@contextlib.contextmanager
def _log_folder():
    """A new folder for git's log, which only this user can read; None where none can be made. It is gone when the block ends, by
    SIGTERM or SIGHUP too, which else end Python with nothing removed. A SIGKILL leaves it, until the first such call of a later
    process: that removes each folder of this user's with such a name whose process, its number in the name, is gone."""
    def end(signum, _frame):
        shutil.rmtree(folder, ignore_errors=True)
        signal.signal(signum, signal.SIG_DFL)
        os.kill(os.getpid(), signum)

    folder, mine = None, []
    with contextlib.suppress(OSError):
        for left in () if _swept else os.scandir(tempfile.gettempdir()):
            pid = re.fullmatch(_LOG + r"([1-9]\d{0,8})-\w+", left.name)
            if pid and left.is_dir(follow_symlinks=False) and left.stat(follow_symlinks=False).st_uid == os.getuid():
                try:
                    os.kill(int(pid[1]), 0)
                except ProcessLookupError:
                    shutil.rmtree(left.path, ignore_errors=True)
                except PermissionError:
                    pass
        _swept.append(True)
    with contextlib.suppress(OSError):
        folder = os.path.abspath(tempfile.mkdtemp(prefix="%s%d-" % (_LOG, os.getpid())))
    try:
        for s in (signal.SIGTERM, signal.SIGHUP) if folder else ():
            with contextlib.suppress(ValueError):  # not the main thread
                if signal.getsignal(s) is signal.SIG_DFL:
                    signal.signal(s, end)
                    mine.append(s)
        yield folder
    finally:
        shutil.rmtree(folder, ignore_errors=True) if folder else None
        for s in mine:
            signal.signal(s, signal.SIG_DFL)


def _watched(run, env, root):
    """<run>(<env>), a call of git at <root> that may run a program the configuration names; its CompletedProcess, given a `ran`
    (Ran), None where git kept no log. The log holds command lines (_log_folder), and stands in the place of a
    GIT_TRACE2_EVENT of the user's. A file-system monitor of git's own that a git starts in the call, here or in a hook's other
    repository, would write on to it for as long as it lives, so that one is stopped, and started again without it."""
    with _log_folder() as folder:
        log = os.path.join(folder or "", "log")
        r = run(dict(os.environ if env is None else env, GIT_TRACE2_EVENT=log, GIT_TRACE2_EVENT_NESTING="1", GIT_TRACE2_EVENT_BRIEF="1",
                     GIT_TRACE2_REDACT="0") if folder else env)
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            with open(log, "rb") as fh:
                told = fh.read()
            r.ran = _ran(told, _CODES.sub("", (r.stderr or b"").decode("utf-8", "replace")), root)
            for top in _monitored(told):
                for step in ("stop", "start"):
                    subprocess.run(["git", "-C", top, "fsmonitor--daemon", step], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                   env={k: v for k, v in (os.environ if env is None else env).items() if k not in ("GIT_DIR", "GIT_WORK_TREE")}, timeout=10)
        return r


def _monitored(told):
    """The work tree of each git that, by the log <told>, started a file-system monitor."""
    if b'"fsmonitor--daemon","start"' not in told:
        return []
    with contextlib.suppress(ValueError, KeyError):
        events = [json.loads(x) for x in told.decode("utf-8", "replace").split("\n") if x]
        by = {e["sid"] for e in events if e["event"] == "child_start" and e["argv"][1:3] == ["fsmonitor--daemon", "start"]}
        return list(dict.fromkeys(e["worktree"] for e in events if e["event"] == "def_repo" and e["sid"] in by))
    return []


def _masked(text, ran):
    for line in ran.lines:
        text = text.replace(line, "\0")  # stands for a command line, over as many lines as it has
    return text


def _gits(text, at, ran):
    """(where the message of git's that opens at <at> in <text> ends, what is shown of it), or None: one git logged, whole, or its
    first line, where no more of it was printed, a line that is cut off only once no command line runs over its end; behind one
    word such as error, or its translation, for which error stands."""
    row = text[at:text.find("\n", at)]
    for m in re.finditer(r": |：", row[:40]):
        found = ran.messages.get(row[m.end():])
        if found:
            said, shown = next((x for x in found if text.startswith(x[0] + "\n", at + m.end())), (row[m.end():], _masked(found[0][1], ran).split("\n")[0]))
            word = row[:m.start()] if row[:m.start()] in ("fatal", "error", "warning") else "error"
            return at + m.end() + len(said) + 1, shown and "%s: %s\n" % (word, re.sub("'?\0'?", "'...'", _masked(shown, ran)))
    return None


def _others(text, ran, hooks):
    """Of <text>, which holds no message git logged, the lines that may be shown: _FIXED's; _UNLOGGED's and _REFUSED's; and, with
    <hooks>, a hook's, where one ran. A hook's text loses what stands ahead of a shell's message about a command, which can be the rest of
    that command, save where the message opens with the hook's file, or with one plain word and nothing is ahead of it."""
    rows, start = _masked(text, ran).split("\n"), 0
    for n, m in enumerate(map(_SHELL_LINE.match, rows)):
        if m and m[1] not in ran.hooks and (any(rows[:n]) or not m[1] or not (_PLAIN.fullmatch(m[1]) or os.path.isfile(m[1]))):
            start = n + 1
    repeats = re.compile(r"(?<!\w)(?:%s)(?!\w)" % "|".join(map(re.escape, sorted(ran.words, key=len, reverse=True))) if ran.words else r"(?!)")
    out = []
    for n, row in enumerate(rows):
        m = _REFUSED.fullmatch(row)
        if _FIXED.fullmatch(row) or row and not ("\0" in row or repeats.search(row)) and (
                not ran.failed and _UNLOGGED.match(row) or hooks and ran.hooks and not ran.hidden and n >= start):
            out.append(row + "\n")
        elif m and {m[2], m[3]} <= ran.asked:
            out.append("%s%s)\n" % (m[1], m[4] if _REASON.fullmatch(m[4]) else "the reason is not shown"))
    return "".join(out)


def _by_first_word(text):
    """What may be shown of <text> where nobody said what ran: a line is taken for git's by its first word, so a program that
    words its own so, and repeats a password there, is not caught. A command one names goes, by the words ahead of it, to
    the text's end where no quote closes it or the text is longer than the 4,095 bytes git prints of a message: a longer command
    line that a signal ended stays, since the words that tell of it are cut off."""
    def masked(m):
        return m[1] + (m[2] if re.fullmatch(r"'?[\w./+-]+'?(?:: .*)?", m[2], re.DOTALL) else "'...'")

    out = []
    for said in re.split(r"^(?=(?:fatal|error|warning|hint|remote): )", "\n" + text, flags=re.MULTILINE):
        whole = "" if len(said.encode("utf-8", "replace")) > 4095 else "'.*'|"
        for shape in (r"((?:filter|subprocess|exec|helper|command|from) )(%s'.*)" % whole, r"((?:cannot (?:run|spawn|fork\(\) for|start proxy|create standard \w+ pipe for)|waitpid "
                      r"for) |waitpid is confused \()(.*)", r"\A((?:(?!: ).)*: )(.*)(?= died of signal \d+)"):  # the last from the first colon alone, once
            said = re.sub(shape, masked, said, flags=re.DOTALL)
        first, *rest = said.split("\n")
        out += [first] * bool(first) + [x for x in rest if _FIXED.fullmatch(x) or x.startswith(" ! [")]
    return "\n".join(out)


def without_commands(text, ran=None, hooks=True):
    """Of <text>, what git and the programs it ran printed in one call, what may be shown, by <ran>, that call's: what this script
    says of the call itself, git's messages as git logged them, with '...' for a command line one quotes, and _others' lines, a
    hook's among them unless <hooks> is false, for a caller that wants git's own words alone, as after-merge.py does. All of it where <ran>
    is (), for a call that runs no program; _by_first_word's where it is None, for one nobody can tell of. Terminal codes go."""
    if ran == ():
        return text
    text = _CODES.sub("", text)
    if ran is None:
        return _by_first_word(text)
    text, at, since, out = text + "\n", 0, 0, []
    while at < len(text):
        found = _gits(text, at, ran)
        if found:
            out += [_others(text[since:at], ran, hooks), found[1]]
            at = since = found[0]
        else:
            at = text.index("\n", at) + 1
    out = "".join(out) + _others(text[since:], ran, hooks)
    if hooks and ran.hooks and text.strip() and (ran.hidden or not out):
        out += "a hook ran; what it may have said is not shown, since that can hold a command line\n"
    errors = [x for x in ran.ours if x.startswith("error")]
    return "\n".join((*errors, *out.split("\n")[:-1], *(x for x in ran.ours if x not in errors)))


def streams(r, hooks=True):
    """What may be shown of a git call <r>: (its stderr, its stdout). A pre-push hook, a merge driver and an ssh signing program
    write on git's stdout too: it is git's alone where no hook ran and no program failed, and not shown of a push nobody can tell of."""
    ran = getattr(r, "ran", None)
    err, out = ((x or b"").decode("utf-8", "replace") for x in (r.stderr, r.stdout))
    if ran is None and "push" in r.args:
        out = ""
    return without_commands(err, ran, hooks), _others(_CODES.sub("", out), ran, hooks) if ran and (ran.hooks or ran.failed) else out


def said(r, hooks=True):
    """streams' two as one text."""
    return "\n".join(streams(r, hooks))


def quoted(said, ran=None, hooks=True):
    """<said>, what git printed, as a message of this script quotes it: a CompletedProcess, git's stderr by the call's `ran`, or
    bytes or text with <ran>. What may be shown (without_commands), redacted (redact_text) and only then cut to QUOTE_CAP, so
    no cut takes away the @ a credential is found by."""
    if isinstance(said, subprocess.CompletedProcess):
        said, ran = said.stderr, getattr(said, "ran", None)
    if isinstance(said, bytes):
        said = said.decode("utf-8", "replace")
    return redact_text(without_commands(said, ran, hooks)).strip()[:QUOTE_CAP]


def _read_reason(e):
    """git-read's reason <e>, as a message of this script quotes it. One can end with the first line git printed, and a line
    that opens with none of git's words is another program's, one the configuration has named since the read was built."""
    return quoted(re.sub(r"( exited \d+): (?!(?:fatal|error|warning|hint): ).*", r"\1", str(e), flags=re.DOTALL), ())


class NotRun(Exception):
    """Something this script cannot do here; main() reports it and exits 2."""


def _refused(r, before, after="", said=None):
    """The NotRun on the git call <r> that failed: <before>, <said> or else what git printed (quoted), <after>. It carries <r>
    as `result` and the two others as `around`, so that a caller can put git's words between them in its own way: after-merge.py
    leaves out what a hook said."""
    e = NotRun(before + (quoted(r) if said is None else said) + after)
    e.result, e.around = r, (before, after)
    return e


def _within(before, e, after=""):
    """The NotRun <e> between <before> and <after>, still with the git call it carries, if it does (_refused)."""
    out = NotRun("%s%s%s" % (before, e, after))
    if hasattr(e, "around"):
        out.result, out.around = e.result, (before + e.around[0], e.around[1] + after)
    return out


class Partial(NotRun):
    """A replay that could not go on after it moved a branch: main() prints <result> -- moved true --
    on stdout before its one "not run" line, and exits 2, so the caller says what stands."""

    def __init__(self, message, result):
        NotRun.__init__(self, message)
        self.result = result


def _load_git_read():
    """git-read.py, beside this file: loaded by path, since `python3 -I` puts no script directory on sys.path, and
    registered before it runs, since it defines a dataclass."""
    name = "_session_branch_git_read"
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "git-read.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


try:
    git_read = _load_git_read()
except Exception as e:  # a missing or broken git-read.py is "not run" on one line, never a traceback
    _why = "git-read.py could not be loaded: %s" % " ".join(str(e).split())
    if __name__ != "__main__":
        raise NotRun(_why) from None
    print("session-branch: not run (%s)" % _why, file=sys.stderr)
    sys.exit(2)

# Every subcommand the family hands git() and git_bounded(), in one of two sets; one in neither is not run, so a new
# read is never made plain by omission. READS are made inert. reflog is a read only as `reflog show`.
READS = frozenset((
    "status", "diff", "diff-files", "diff-index", "diff-tree", "log", "show", "cat-file", "ls-files", "ls-tree",
    "check-attr", "check-ignore", "rev-parse", "rev-list", "merge-base", "merge-tree", "for-each-ref", "show-ref",
    "cherry", "patch-id", "hash-object", "reflog"))
# The writes, the fetches and the calls that run nothing: plain git. read-tree and write-tree on a scratch index are
# inert all the same (_command); read-tree stands here for the one that moves the checkout. pull is in neither: git's own
# writes over a file the repository ignores, so git_bounded makes one by its two halves (_pulled). merge is after-merge.py's
# fast-forward too, and init its empty repository to merge in.
PLAIN = frozenset((
    "config", "remote", "symbolic-ref", "check-ref-format", "worktree", "merge-file", "branch", "update-ref",
    "update-index", "add", "commit", "commit-tree", "restore", "switch", "fetch", "merge", "push", "ls-remote",
    "read-tree", "init"))

# One inert read per repository and environment: the environment decides what the configuration holds. An entry here
# and in _PARTIAL holds until this process may have changed what the configuration says -- the checkout's branch, an
# includeIf and every file an include names among it, a tracked or a session file included -- and forget() ends every
# entry at once, since worktrees share a configuration: after each plain call of git() and git_bounded() that is not
# one of _reads_only's forms, after each step of a ref transaction, and after each file this process writes or removes
# in the repository. Another process that changes the configuration between two calls stays outside.
_INERT = {}
_PARTIAL = {}


def forget():
    """Drop every inert read and partial-clone answer kept, each to be built again at its next use."""
    _INERT.clear()
    _PARTIAL.clear()


def _reads_only(args):
    """Whether the plain call `git <args>` is of a form that changes nothing: config with --get or --list, remote
    get-url, a symbolic-ref that only reads, check-ref-format, worktree list, merge-file -p, ls-remote; and init, whose one
    caller makes a repository of its own. A closed list, matched by form, so any other form of these subcommands counts as
    a change."""
    sub, rest = args[0], list(args[1:])
    if sub == "config":
        while rest and rest[0] in ("-z", "--bool", "--global", "--local", "--includes"):
            rest = rest[1:]
        return rest[:1] in (["--get"], ["--list"])
    if sub == "symbolic-ref":
        names = [a for a in rest if not a.startswith("-")]
        return len(names) == 1 and all(a in ("-q", "--quiet", "--short") for a in rest if a.startswith("-"))
    if sub == "remote":
        return rest[:1] == ["get-url"]
    if sub == "worktree":
        return rest[:1] == ["list"]
    if sub == "merge-file":
        return rest[:1] == ["-p"]
    return sub in ("check-ref-format", "ls-remote", "init")


def _may_change(args, env):
    """Whether the call `git <args>`, run under <env>, may change what the configuration says: a plain one (_command)
    that is not of _reads_only's forms. A call on a scratch index writes that index alone."""
    return args[0] in PLAIN and not (env and "GIT_INDEX_FILE" in env) and not _reads_only(args)


def _inert(root):
    """git-read's inert read of <root> under this process's environment; NotRun where none can be made. What it returns is
    never read back from _INERT, which another thread's forget() may have emptied: after-merge.py looks at several
    repositories at once, and a KeyError would show the key, the environment and every secret in it."""
    key = (root, tuple(sorted(os.environ.items())))
    read = _INERT.get(key)
    if read is None:
        try:
            read = _INERT[key] = git_read.inert(root)
        except git_read.NotRun as e:
            raise NotRun(_read_reason(e)) from None
    return read


def _command(root, args, env, settings):
    """(argv, env) for `git -C <root> <settings> <args>`, core.quotePath off: an inert read for a subcommand of READS,
    and for any on a scratch index (<env> sets GIT_INDEX_FILE); plain for one of PLAIN; NotRun for any other, and for
    an option in the subcommand's place. <env> is added to the process's environment, or to the read's; None is the
    process's own. Where the inert read cannot be made, NotRun whatever the caller's `check` says, since a caller that
    reads an exit code would take it for an answer. Where <root> is no directory the call is plain: git fails there
    before it reads any configuration."""
    sub = args[0] if args else ""
    scratch = bool(env) and "GIT_INDEX_FILE" in env
    if sub.startswith("-") or not (scratch or sub in PLAIN or sub in READS and (sub != "reflog" or args[1:2] == ("show",))):
        raise NotRun("git %s: no call of this family, so it is not run" % " ".join(args[:2]))
    settings = ("-c", "core.quotePath=false", *settings)
    if (scratch or sub in READS) and os.path.isdir(root):
        read = _inert(root)
        return git_read.argv(read, sub, *args[1:], settings=settings), {**read.env, **(env or {})}
    if sub in ("switch", "read-tree"):  # under submodule.recurse git would check each submodule out too, over a file ignored in it
        settings = (*settings, "-c", "submodule.recurse=false")
    if sub == "switch":  # git would write over a file the repository ignores without a word: it refuses, and names it
        args = (sub, "--no-overwrite-ignore", *args[1:])
    if sub == "fetch":  # under submodule.recurse git would fetch in each submodule too, and fail with one it cannot reach
        args = (sub, "--no-recurse-submodules", *args[1:])
    return ["git", "-C", root, *settings, *args], dict(os.environ, **env) if env else None


def _called(root, args, env, full, run):
    """<run>(<full>), the call `git <args>` at <root> as _command built it under <env>; its CompletedProcess, with the `ran`
    without_commands reads: git's log where the call may run a program (_watched); () for a plain call that only reads
    (_reads_only), whose words are git's own; None for an inert read, which runs none of the programs the configuration named
    when it was built, though it can run one named since."""
    inert = args[0] in READS or env is not None and "GIT_INDEX_FILE" in env
    if not inert and (args[0] == "ls-remote" or not _reads_only(args)):
        return _watched(run, full, root)
    r = run(full)
    r.ran = None if inert else ()
    return r


def fetch_note(root, args, r):
    """What a message about the failed git call `git <args>`, its CompletedProcess <r>, ends with in a partial clone:
    where the call is a read (READS) that git ended with 128 or more, the command that fetches what the clone may lack,
    since no read here fetches. git's words are not read. "" otherwise, and where the clone cannot be told partial:
    partial() reads with `config`, a plain call, so this is never reached from it."""
    if args[0] not in READS or r.returncode < 128:
        return ""
    try:
        if not partial(root):
            return ""
    except NotRun:
        return ""
    return "; this is a partial clone, and no read here fetches: where it lacks an object, " + _fetch_command(root)


def _fetch_command(root):
    """The words that name the command which fetches every version of every file a partial clone at <root> lacks: from
    where it can be written, where <root> is mounted read-only and a fetch could store nothing."""
    try:
        here = os.access(os.path.join(root, text(git(root, "rev-parse", "--git-path", "objects"))), os.W_OK)
    except NotRun:
        here = True
    return ('python3 "%s" fetch --specs %s --folder . fetches every version%s, and the command can be run again'
            % (os.path.join(HERE, "lineage.py"), shlex.quote(root) if here else '"<writable path>"',
               "" if here else " where this clone can be written, since nothing can be stored here"))


MOVED = None  # while specs-git.py's submodules_named_after waits for a call: {root: _about_to_move's}


def _about_to_move(root, args, env=None):
    """Right before the first switch, merge, pull or read-tree of the checkout at <root>, where MOVED is kept: HEAD's commit,
    or None where submodule.recurse is not set or git cannot say. So a call that moves nothing asks git for neither. A
    read-tree on an index of the caller's own moves nothing."""
    if MOVED is None or root in MOVED or args[0] not in ("switch", "merge", "pull", "read-tree") or env and "GIT_INDEX_FILE" in env:
        return
    try:
        MOVED[root] = rev(root, "HEAD") if config(root, "submodule.recurse", as_bool=True) == "true" else None
    except (NotRun, OSError):
        MOVED[root] = None


# What a switch or a merge starts from (_move_from), for _move_ended: the checkout's top level; HEAD's commit, and the ref it
# names or None; the commit the move goes to, None where git cannot say; _sides' of the two, None where they cannot be read
# before the move, as in a clone that lacks the folders of one, whose move fetches them; the paths to leave alone, whatever
# becomes of them; and {path: _stands'} of each submodule and each path the index hides from git status.
_Before = collections.namedtuple("_Before", "root head ref to sides leave unseen")


def _goes_to(root, args):
    """The commit `git <args>`, a switch, a merge or a read-tree, takes the checkout to; None where git cannot say."""
    if args[0] == "switch" and args[-2:-1] == ("-c",):  # a new branch, where HEAD stands
        return rev(root, "HEAD")
    return args[0] == "switch" and rev(root, "refs/heads/" + args[-1]) or rev(root, args[-1])


def _move_from(root, args):
    """What `git <args>` at <root> starts from, where it is a switch or a merge: a _Before, whose `leave` holds, of the paths
    the two commits hold otherwise and the folders above them, each that was changed, missing or untracked before it, an
    ignored file and a repository of its own too, and besides each path the index hides from git status, assume-unchanged or
    skip-worktree, and each submodule: git writes at no other path, so no other is looked for. None for any other call, on
    a HEAD with no commit, and where one of these cannot be read, so that _move_ended then puts nothing back. WouldTake
    where the move, a read-tree's too, would take what a repository of its own holds (own_lost)."""
    if args[0] not in ("switch", "merge") and (args[0] != "read-tree" or "-u" not in args) or not os.path.isdir(root):
        return None
    try:
        root = git(root, "rev-parse", "--show-toplevel").stdout.decode("utf-8", "surrogateescape").removesuffix("\n")  # a blank can end it
        head, to = rev(root, args[-2] if args[0] == "read-tree" else "HEAD"), _goes_to(root, args)
        if not head:
            return None
        still = args[0] == "merge" and to and is_ancestor(root, to, head)  # it has nothing to bring, and moves nothing
        index = _index(root)
    except NotRun:
        return None
    try:
        sides = _sides(root, head, head if still else to or head)
    except NotRun as e:
        sides = _sides_brought(root, args, head, to, index, e)
    if sides:
        _refuse_own(root, args, {p: at[0] for p, at in sides[1].items() if at}, index)
    if args[0] == "read-tree":
        return None
    try:
        unseen = {p: _stands(root, p) for p, (tag, mode) in index.items() if tag != "H" or mode == "160000"}
        leave = {p for r in status_records(root, untracked="no") for p in (r.path, r.original) if p}
        leave.update(nul_list(git(root, "ls-files", "--others", "-z", "--", ":/")) if sides is None else _untracked(root, sides[0], index))
        return _Before(root, head, _head_ref(root), to, sides, leave | set(unseen), unseen)
    except NotRun:
        return None


def _index(root):
    """{path: (its tag in ls-files -v, "H" but where the index hides it from git status, its mode)} of the index."""
    out = {}
    for entry in nul_list(git(root, "ls-files", "-s", "-v", "-z")):  # <tag> <mode> <id> <stage>\t<path>
        meta, _tab, p = entry.partition("\t")
        out[p] = (meta[:1], meta[2:8])
    return out


def _untracked(root, paths, index):
    """What git does not track, ignored or not, at <paths> and at the folders above them, a repository of its own with a slash
    after it: as ls-files --others lists it, asked only of what stands there on disk under a name <index>, _index's, has
    not. So a folder of many ignored files costs nothing where no path of <paths> lies in it. On a disk that takes two names
    that differ in case for one, git lists a tracked file asked for by the other name too, which is none of these."""
    kinds, ask, out = {}, set(), set()
    for p in paths:
        names = p.split("/")
        for n in range(1, len(names) + 1):
            at = "/".join(names[:n])
            if at not in kinds:
                kinds[at] = _stands(root, at)
            if kinds[at] is None:
                break
            repository = n < len(names) and os.path.lexists(os.path.join(root, at, ".git"))
            if repository or not isinstance(kinds[at], int):  # an int: a folder's kind alone
                if at not in index:
                    ask.add(at)
                break
    ask = sorted(ask)
    for i in range(0, len(ask), 500):
        out.update(nul_list(git(root, "ls-files", "--others", "-z", "--", *_literals(ask[i:i + 500]))))
    if out and config(root, "core.ignorecase", as_bool=True) == "true":
        held = {}
        for p in index:
            held.setdefault(p.casefold(), []).append(p)
        out = {p for p in out if not any(_one_file(root, p, x) for x in held.get(p.casefold(), ()))}
    return out


def _one_file(root, a, b):
    """Whether the paths <a> and <b> lead to one file, as on a disk that ignores case, by its number there."""
    try:
        a, b = (os.lstat(os.path.join(root, p)) for p in (a, b))
    except OSError:
        return False
    return (a.st_dev, a.st_ino) == (b.st_dev, b.st_ino)


class WouldTake(NotRun):
    """A move that is not made, since git would take away without a word what a repository of its own holds (own_lost)."""


# What goes with the folder of a repository of its own, by _only_here; and what own_lost says of a path: the repository it is
# or stands in, whether that is a submodule, and a place in HOLDS, None for a path in one, and INSTEAD for a file or a link that
# stands where the index has a submodule.
INSTEAD = -1
HOLDS = ("work no commit holds", "the repository in it, its commits too", "files of yours", "what it holds, which could not be read")
Own = collections.namedtuple("Own", "within module holds")


def _only_here(root, path, part=None):
    """What would be lost with the folder of the repository of its own at <path>, a submodule's too, as a place in HOLDS, or, given
    <part>, a path in it, with what stands there; None where nothing would: git keeps a submodule's commits under the outer
    .git, and what stands beside them nowhere. What cannot be read counts, and so does a file git status is told to pass over."""
    at = os.path.join(root, path)
    dot = os.path.join(at, ".git")

    def meant(p):
        p = p.rstrip("/")  # a repository of its own has a slash behind it
        return part is None or (p + "/").startswith(part + "/") or (part + "/").startswith(p + "/")
    try:
        if not os.path.lexists(dot):
            return 2 if os.listdir(at) else None
        if part is None and os.path.isdir(dot) and not os.path.islink(dot):
            return 1  # its commits too, and those nobody has
        if any(meant(p) for r in status_records(at) for p in (r.path, r.original) if p):
            return 0
        if any(map(meant, nul_list(git(at, "ls-files", "--others", "--ignored", "--exclude-standard", "-z")))):
            return 0
        for p, (tag, mode) in _index(at).items():
            if meant(p) and os.path.lexists(os.path.join(at, p)) and (_only_here(at, p) is not None if mode == "160000" else tag != "H"):
                return 0
    except (NotRun, OSError):
        return 3  # not told is no none
    return None


def own_lost(root, paths, ends=None, index=None):
    """What git takes away without a word where a move of the checkout changes <paths>, relative to <root>, each one the commit it
    goes to holds something at: {path: its mode there}, or, given <ends>, commits, any paths, and what one of these holds
    counts: {path: Own}. git looks into no repository of its own that stands in the checkout, a submodule or not: for a file
    or a link at its path, or at a folder above it, it removes its folder with all in it, and for a file inside it, writes
    there. Nor does it look at a file or a link somebody has put in the place of a submodule's folder: whatever comes there, or
    beneath, another commit of the submodule too, and a file above it, takes its place. So a path is one of these: a
    repository of its own that holds something nothing else does (_only_here); inside one, what stands at a path or in its way
    that neither that repository has committed nor the index here, <index> (_index's, read where None), holds; or such a
    file. The disk is asked, so a name counts as it takes one, and git only of what stands so."""
    index, folders, met = _index(root) if index is None else index, {}, []

    def folder(at):
        if at not in folders:
            folders[at] = isinstance(_stands(root, at), int)
        return folders[at]

    def own(at):
        return folder(at) and (index.get(at, " ")[1:] == ("160000",) or os.path.lexists(os.path.join(root, at, ".git")))

    for p in paths:
        names = p.split("/")
        above = ["/".join(names[:n]) for n in range(1, len(names))]
        bar = next((n for n, at in enumerate(above) if not folder(at) or own(at)), None)
        there = p if bar is None else above[bar]
        if not folder(there):
            if index.get(there, " ")[1:] == ("160000",) and _stands(root, there) is not None:
                met.append((p, there, None))
        elif bar is not None:
            stood = next((at for at in above[bar + 1:] if not folder(at)), p)
            if stood not in index and p not in index and _stands(root, stood) is not None:
                met.append((p, stood, there))
        else:
            met += [(p, at, None) for at, (_, mode) in index.items() if mode == "160000" and at.startswith(p + "/")
                    and not folder(at) and _stands(root, at) is not None]
            for at, inner, _files in os.walk(os.path.join(root, p)):
                at = os.path.relpath(at, root)
                if own(at):
                    inner.clear()
                    met.append((p, at, at))
    puts = paths if ends is None else {}
    for end in ends or () if met else ():
        for i in range(0, len(met), 500):
            for x in nul_list(git(root, "ls-tree", "-z", end, "--", *[":(literal)./" + p for p, _, _ in met[i:i + 500]])):
                mode, p = x[:6], x.partition("\t")[2]
                puts[p] = mode if puts.get(p, "160000") == "160000" else puts[p]  # of several, the one that takes more
    out = {}
    for p, stood, within in met:
        if puts.get(p) in (None, "040000") or puts[p] == "160000" and (stood == within or stood.startswith(p + "/")):  # a folder stays for a submodule
            continue
        if within is None:
            out[stood] = Own(stood, True, INSTEAD)
            continue
        inside = stood != within
        holds = _only_here(root, within, stood[len(within) + 1:] if inside else None)
        if holds is not None:
            out[stood] = Own(within, index.get(within, " ")[1:] == ("160000",), None if inside else holds)
    return out


def _refuse_own(root, args, puts, index):
    """WouldTake where `git <args>` would take what own_lost finds for <puts>, {path: the mode it puts there}."""
    lost = own_lost(root, puts, index=index)
    for path, (within, module, holds) in sorted(lost.items())[:1]:
        what = "%s, %s," % (within, "a submodule" if module else "a repository of its own")
        raise WouldTake(("%s changes the submodule %s, in whose place a file or a link stands here, and git would write over that" % (
            _shown_end(args), path) if holds == INSTEAD else "%s has a file or a link where %s stands, and git would remove that folder with %s" % (
            _shown_end(args), what, HOLDS[holds]) if holds is not None else "%s has a file that takes the place of %s in the folder of %s and git "
            "would write there" % (_shown_end(args), path, what)) + ("; and %d more" % (len(lost) - 1) if len(lost) > 1 else ""))


BRING_CAP = 60  # seconds: _sides_brought's fetch, a move's own being next


def _sides_brought(root, args, head, to, index, e):
    """_sides of <head> and <to>, whose reading <e> ended, as in a clone that lacks the folders of the commit `git <args>` goes to:
    None where no submodule here holds a thing, nor a file stands for one, since the move fetches them itself, and else once
    git has fetched them. WouldTake where that fails too: nothing says then that no file comes in that submodule's place."""
    modules = [(p, _stands(root, p)) for p, (_, mode) in sorted(index.items()) if mode == "160000"]
    held = next(((p, holds) for p, holds in ((p, _only_here(root, p) if isinstance(at, int) else INSTEAD) for p, at in modules if at)
                 if holds is not None), None)
    if held is None:
        return None
    try:
        _git_bounded(root, BRING_CAP, "diff-tree", "-r", *RAW, head, to or head, bring=True)
        return _sides(root, head, to or head)
    except NotRun:
        raise WouldTake(("whether %s changes the submodule %s, in whose place a file or a link stands here" % (_shown_end(args), held[0])
                         if held[1] == INSTEAD else "whether %s has a file where %s, a submodule, stands, with %s" % (
                             _shown_end(args), held[0], HOLDS[held[1]])) + ", cannot be read: " + " ".join(str(e).split())) from None


def _shown_end(args):
    """How a message names what `git <args>` goes to: a branch by its name, a commit by seven characters."""
    return "what origin gave" if args[-1] == "FETCH_HEAD" else args[-1][:7] if re.fullmatch("[0-9a-f]{40,64}", args[-1]) else re.sub(
        "^refs/(?:heads|remotes)/", "", args[-1])


def _stands(root, path):
    """What tells that <path> was written since: its kind, size and time, a folder's kind alone; None where it is gone."""
    try:
        st = os.lstat(os.path.join(root, path))
    except OSError:
        return None
    return st.st_mode if stat.S_ISDIR(st.st_mode) else (st.st_mode, st.st_size, st.st_mtime_ns)


def _head_ref(root):
    r = git(root, "symbolic-ref", "-q", "HEAD", check=False)
    return text(r) if r.returncode == 0 else None


def _as_ended(r, code, ours=()):
    """The call <r> with another exit code, and <ours>, lines of this script's own, ahead of its stderr; what git ran in it stays
    known."""
    made = subprocess.CompletedProcess(r.args, code, r.stdout, "".join(x + "\n" for x in ours).encode("utf-8", "surrogateescape") + r.stderr)
    made.ran = getattr(r, "ran", None)
    if made.ran:
        made.ran = made.ran._replace(ours=(*ours, *made.ran.ours))
    return made


def _move_ended(root, args, before, r):
    """A switch or a merge that ended other than 0, or by a signal (<r> None): its CompletedProcess. A switch
    whose hook failed after HEAD had moved went through, so it is 0, and so is a fast-forward merge ended after that. Else HEAD stands where it was, and git can have stopped part-way:
    in a partial clone it removes the files the commit it goes to lacks and only then fetches those that commit adds; and
    a required filter that fails, or a folder it cannot write, stops it after it wrote others (measured on git 2.56.1). A
    commit of the session files could take a file so lost for deleted. So of the paths the two commits hold otherwise --
    git writes no other -- one that is changed now and is none of <before>'s to leave alone is put back where git alone can
    have left it so (_took_back); any other is left and named: another session can have written or staged it meanwhile, and
    what a filter makes of a file no read here tells. All within WRITE_BACK seconds, since a filter can wait for a network.
    The first line of the message then names the first path that is left, says why, and counts the rest. For a caller that
    says it in its own words the result has `left`, [(each path that is left, the words that name it and say why)], the path
    None where a read failed and nothing more is known; `hidden`, those of them that no git status shows; and `gits`, the
    call's own result, with its `ran` and without this script's line ahead of git's."""
    if before is None or r is not None and r.returncode == 0:
        return r
    root, head, ref, unseen = before.root, before.head, before.ref, before.unseen
    until = time.monotonic() + WRITE_BACK
    to = _goes_to(root, args)
    if args[0] == "merge":
        if to and head != to == rev(root, "HEAD"):
            return r and _as_ended(r, 0)
    elif ref != "refs/heads/" + (args[args.index("-c") + 1] if "-c" in args else args[-1]) == _head_ref(root):
        return r and _as_ended(r, 0)
    left, hidden = [], []
    try:
        if (rev(root, "HEAD"), _head_ref(root)) == (head, ref):
            if to != before.to:  # what stood where it writes was looked at for another commit
                raise NotRun("%s was moved meanwhile, so what git wrote on the way to it is not known" % _shown_end(args))
            left = _took_back(root, head, to or head, before.leave, until, before.sides)
            hidden = [p for p in sorted(unseen) if _stands(root, p) != unseen[p]]
            left += [(p, "%s, a submodule or hidden from git status, is not as it was" % p) for p in hidden]
    except (NotRun, OSError) as e:
        left = [(None, " ".join(str(e).split()))]
    if left and r is not None:
        done = _as_ended(r, r.returncode, ("error: it can have stopped part-way: %s%s" % (
            left[0][1], "; and %d more" % (len(left) - 1) if left[1:] else ""),))
        done.gits, done.hidden, done.left = r, hidden, left
        return done
    return r


class _Look:
    """What stood at each path when it was looked at, and the one test ahead of each write and each removal by which a file is
    taken from a commit or put back to one: what git left of a move (_took_back, _undo_partial) or of a restore (_restore),
    and the session files' overlay (lift, align, put_back; specs-git.py's _lift). **A path is written or removed only where,
    right before that, there stands what the look found there and took for git's, or for a version git holds, and on the way
    to it nothing but folders**. Somebody can save a file while the others are looked at and written; what they saved is
    left, and named by the caller. A file that is read, changed and written again goes by _rewritten instead.
    What is left, for both: a save between the last comparison and the write, or the moment the git call that writes comes to
    the file, is lost; and a save within one tick of the disk's clock after another write, at the same size, is not told by
    a look, which goes by kind, size and time."""

    def __init__(self, root):
        self.root, self.found = root, {}  # path -> _stands' at the look, None where something on the way is no folder

    def _blocked(self, path):
        try:
            return _folder_link(self.root, path) is not None
        except OSError:  # a folder that cannot be looked into: what stands there cannot be written over either
            return False

    def note(self, paths):
        """Before anything reads <paths>, so that what is saved after this is not what the reading judges."""
        for p in paths:
            self.found.setdefault(p, None if self._blocked(p) else _stands(self.root, p))

    def has_mode(self, path, mode):
        """Whether the file the look found at <path> has <mode>, a tree's, as far as the repository says that its disk keeps
        one: an executable bit somebody set is theirs, the content git's or not."""
        stood = self.found[path][0]
        if stat.S_ISLNK(stood) or mode == "120000":
            return stat.S_ISLNK(stood) == (mode == "120000") or (
                not stat.S_ISLNK(stood) and config(self.root, "core.symlinks", as_bool=True) == "false")
        return (stood & 0o100 != 0) == (mode == "100755") or config(self.root, "core.fileMode", as_bool=True) == "false"

    def missing(self, path):
        """Whether the look found no file at <path>, but nothing, or a folder, whose files are looked at themselves."""
        return self.found[path] is None or isinstance(self.found[path], int)

    def barred(self, path, had):
        """None where <path>, which the commit that is put back holds where <had>, may be written or removed. Else (why
        not, whether what somebody made of it stands there itself), the first empty where it is gone already, as wanted."""
        now = _stands(self.root, path)
        if self._blocked(path):
            return "%s: something stands where its folder was" % path, False
        if not self.missing(path):
            if now == self.found[path]:
                return None
            return "%s was changed meanwhile" % path if now or had else "", True
        if isinstance(now, int):  # an empty folder is nothing, as it is to git, and this takes no other
            try:
                os.rmdir(os.path.join(self.root, path))
            except OSError:
                full = os.path.join(self.root, path)
                held, unread = any(names or any(os.path.islink(os.path.join(at, x)) for x in inner)
                                   for at, inner, names in os.walk(full)), not os.access(full, os.R_OK | os.X_OK)
                return "a folder stands in the place of %s%s" % (path, "" if held or unread else ", with no file in it"), False
        elif now is not None:
            return "%s was changed meanwhile" % path, True
        return None

    def free(self, path, had=True):
        """Whether barred lets <path> be written, or, where <had> is false, removed."""
        return self.barred(path, had) is None


TRIES = 3  # how often _rewritten reads a file that something else keeps writing


class KeptOn(NotRun):
    """A file that something else is writing: another one each time it was to be written (_rewritten), or gone, or another one
    by the end, as git read it (worktree_blob, _filter_stores)."""


def _rewritten(name, read, make, write):
    """A file read, changed and written again -- entries merged, a block kept, a credential taken out: what somebody puts into
    it in between has to be in what is written. <read>() gives what it holds, None where it is gone, and <make>(that) what is
    to stand there, None for nothing. <write>(new, unchanged) writes it where <unchanged>() says, right before, that the file
    still holds what was read, and returns false where it does not: then all of it is done again, TRIES times in all, and
    after that KeptOn, the file, <name>, as somebody left it. What <make> gave last; nothing is written where that is what
    was read, or None."""
    for _ in range(TRIES):
        had = read()
        new = make(had)
        if new is None or new == had or write(new, lambda: read() == had):
            return new
    raise KeptOn("something else wrote %s each of the %d times it was to be written, so it is left as it stands" % (name, TRIES))


RAW = ("-z", "--raw", "--no-renames", "--no-abbrev")  # a diff in the form both_sides reads


def both_sides(r):
    """{path: (its entry on the one side, on the other)}, in git's order, of a diff made with RAW: each (mode, object id), or
    None where that side has none."""
    out, fields = {}, iter(nul_list(r))
    for meta in fields:  # :<mode> <mode> <id> <id> <letter>, then the path
        mode, mode_to, sha, sha_to, _letter = meta[1:].split()
        out[next(fields)] = tuple((m, s) if int(m, 8) else None for m, s in ((mode, sha), (mode_to, sha_to)))
    return out


def _sides(root, a, b):
    """({path: (mode, object id) at <a>, None where it has none}, the same at <b>) for the paths the two commits hold
    otherwise, but for one git writes nowhere (ordinary): what stands there is none of its doing."""
    both = {p: two for p, two in both_sides(git(root, "diff-tree", "-r", *RAW, a, b)).items() if ordinary(p)}
    return {p: was for p, (was, _) in both.items()}, {p: now for p, (_, now) in both.items()}


def _index_moved(root, had, goes):
    """({path: its entry in the index, (mode, object id), its stage third where that is not 0} for the paths of <had> that
    have one, those of <had> whose entry a move from <had> to <goes>, _sides', has written or taken away). An entry is
    git's only where it is <goes>'s: whatever else is staged somebody staged meanwhile. And git keeps none beside one in
    its folder's place: where somebody staged a file at a folder above a path, or below the path, that took the path's own
    entry out, and to put it back would throw theirs away."""
    index, staged = {}, set()
    for entry in nul_list(git(root, "ls-files", "-s", "-z", "--", ":/")):
        meta, _tab, p = entry.partition("\t")
        mode, sha, stage = meta.split()
        index[p] = (mode, sha) if stage == "0" else (mode, sha, stage)
    moved = {p for p in had if index.get(p) != had[p] and index.get(p) == goes[p]}
    if any(goes[p] is None for p in moved):
        staged = {p for p, at in index.items() if at not in (had.get(p), goes.get(p))}  # each file no move touches too
        above = {"/".join(p.split("/")[:i]) for p in staged for i in range(1, p.count("/") + 1)}
        moved = {p for p in moved if goes[p] or p not in above and not _under(p, staged)}
    return {p: index[p] for p in had if p in index}, moved


def _took_back(root, head, to, leave, until, sides=None):
    """_move_ended's putting back, HEAD still at <head> after a move to <to>: why for each path left. Of the paths the two
    commits hold otherwise, a missing one comes back from the index; one whose content is <to>'s, by its blob where no
    filter covers it or by the index git itself wrote, and whose mode is, is written as <head> has it, or removed where
    <head> lacks it. The index goes back only where git moved it (_index_moved), and no path is touched that _Look bars.
    Two windows are left. Up to 500 files are written by one call and looked at again right before it: what is saved
    after that and before git comes to the file is lost, within 0.1 to 0.2 s where 300 small ones are written and up to
    1.0 s where 500 are (measured); git takes away what stands there then, before a filter runs, and writes no file over
    one made after that. And what is staged between the index's reading and its writing is unstaged, the file as it is:
    0.02 s with 300 files, 0.23 s with 3,000. <sides>: _sides' of the two commits, read where None."""
    had, goes = ({p: at for p, at in side.items() if p not in leave and not _under(p, leave)}  # what stands in a submodule too
                 for side in sides or _sides(root, head, to))
    look, left = _Look(root), []  # left: (path, the words that name it and say why)

    def changed():
        now = {p for x in status_records(root, untracked="no") for p in (x.path, x.original) if p}
        now.update(_untracked(root, had, set(nul_list(git(root, "ls-files", "-z")))))  # an ignored one too
        now = sorted(now & set(had))
        look.note(now)
        return now

    def free(p):
        why = look.barred(p, had[p])
        if why and why[0]:
            left.append((p, why[0]))
        return why is None

    paths = changed() if had else []
    if not paths:
        return []
    index, moved = _index_moved(root, had, goes)
    wrote, took = set(), [p for p in paths if p in moved]
    if took:  # git wrote its index and could not move HEAD, its lock held
        wrote = _as_recorded(root, [p for p in took if goes[p] and not look.missing(p)])
        lines = ["0 %s\t%s" % (ZERO, p) for p in took] + ["%s %s\t%s" % (*had[p], p) for p in took if had[p]]
        git(root, "update-index", "-z", "--index-info", data=("\0".join(lines) + "\0").encode("utf-8", "surrogateescape"))
        index.update((p, had[p]) for p in took)
        paths = changed()
    covered = set(filtered_paths(root, paths))
    wrote |= _written_as(root, {p: goes[p][1] for p in paths if goes[p] and p not in covered and not look.missing(p)})
    gone, new = [], []  # to write as <head> has it, to remove
    for p in paths:
        if index.get(p) != had[p]:
            left.append((p, "%s is staged%s" % (p, "" if index.get(p) else " as deleted")))
        elif look.missing(p):
            if had[p]:
                gone.append(p)
            elif look.found[p] is not None:
                left.append((p, "%s stands there" % p))
        else:
            try:
                gits = goes[p] and look.has_mode(p, goes[p][0]) and (
                    p in wrote or p not in covered and _link_aware_blob(root, p) == goes[p][1])
            except (NotRun, OSError) as e:  # one that cannot be read keeps no other from being put back
                left.append((p, "%s could not be read (%s)" % (p, " ".join(str(e).split()))))
                continue
            if gits:
                (gone if had[p] else new).append(p)
            else:
                left.append((p, "%s stands %s" % (p, "changed" if had[p] else "there")))
    r = git(root, "ls-tree", "-r", "-d", "-z", "--name-only", head, check=False) if new else None
    folders = set(nul_list(r)) if new and r.returncode == 0 else None  # None: a partial clone lacks one, so each is asked for
    for p in new:
        if free(p):
            try:
                _put_back(root, head, p, None, folders)
            except (NotRun, OSError) as e:
                left.append((p, "%s could not be removed (%s)" % (p, " ".join(str(e).split()))))
    plain = [p for p in gone if p not in covered]  # first: a filter can take the time every other file needs
    batches = [plain[i:i + 500] for i in range(0, len(plain), 500)] + [[p] for p in gone if p in covered]
    while batches:
        batch = [p for p in batches.pop(0) if free(p)]
        why = batch and _written_back(root, until, "--worktree", "--", *_literals(batch))[0]
        if why and len(batch) > 1:  # one that fails keeps no other from being put back
            still = set(changed())
            look.found.update((p, None) for p in batch if _stands(root, p) is None)  # taken away by that call, to be written
            batches[:0] = [[p] for p in batch if p in still]
        elif why:
            left.append((batch[0], "%s could not be put back (%s)" % (batch[0], why)))
    return left


def _written_as(root, wanted):
    """Those of <wanted>, {path: blob}, that are files whose content git would store as that blob, by one call for them all:
    a move can have written thousands, and _link_aware_blob, which the caller asks of every other, takes several calls a
    file. No filter may apply to them. A file that call cannot open ends it, so it is left out, for the caller to ask of,
    and the rest are asked again. So is a name git would read otherwise there: it takes a line that opens with a quote for
    a quoted name, and drops a carriage return at a line's end."""
    files = [p for p in wanted if "\n" not in p and p[:1] != '"' and p[-1:] != "\r" and os.path.isfile(os.path.join(root, p))
             and not os.path.islink(os.path.join(root, p)) and _folder_link(root, p) is None]
    out = set()
    while files:
        r = git(root, "hash-object", "--stdin-paths", data="".join(p + "\n" for p in files).encode("utf-8", "surrogateescape"),
                check=False)
        ids = text(r).split()  # one for each file ahead of the one that ended it
        out.update(p for p, blob_id in zip(files, ids) if blob_id == wanted[p])
        files = files[len(ids) + 1:] if r.returncode else []
    return out


def _literals(paths):
    return [":(literal)" + p for p in paths]


def _under(path, folders):
    """Whether a folder <path> is in is one of <folders>, each written with a slash after it or without."""
    parts = path.split("/")
    return any("/".join(parts[:i]) + end in folders for i in range(1, len(parts)) for end in ("", "/"))


WRITE_BACK = 30  # seconds for the files one step writes back, together: a filter can wait for a network, as git-lfs's does


def _written_back(root, until, *how):
    """`git restore <how>`, which runs the filters, by <until>, time.monotonic()'s: ("" where it went through, else why
    not; whether git, or a filter, printed anything; the call, None where the time was over)."""
    left = until - time.monotonic()
    r = _git_bounded(root, left, "restore", *how) if left > 0 else None
    if r is None or r.returncode == 124:
        return "the %d seconds for writing files back were over, a filter among them perhaps still waiting" % WRITE_BACK, True, None
    return "" if r.returncode == 0 else quoted(r) or "git restore exited %d" % r.returncode, bool(r.stderr.strip()), r


def git(root, *args, env=None, data=None, check=True, settings=()):
    """git <args> at <root> as _command builds it, git's own options <settings> ahead of the subcommand; its
    CompletedProcess. NotRun where <check> and it does not exit 0, carrying the CompletedProcess (_refused). On macOS git
    composes a path ls-tree and cat-file are given: a tree can hold it decomposed, and a disk one the tree holds composed. So
    such a path is asked for as spelled, and where that finds nothing as the clone's own setting has it. What a
    switch that failed left is put back (_move_ended), and one that would take what a repository of its own holds is not made,
    and reads as one git refused (WouldTake)."""
    _about_to_move(root, args, env)
    try:
        before = None if env and "GIT_INDEX_FILE" in env else _move_from(root, args)
    except WouldTake as e:
        if check:
            raise
        return _not_made(args, e)
    twice = args[:1] in (("ls-tree",), ("cat-file",)) and not all(a.isascii() for a in args)
    try:
        for spelled in (("-c", "core.precomposeunicode=false"), ()) if twice else ((),):
            argv, full = _command(root, args, env, (*spelled, *settings))
            r = _called(root, args, env, full, lambda e: subprocess.run(argv, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=e))
            _act_on_signal()  # one replay recorded while git ran is raised now that it has returned
            if r.returncode == 0 and (r.stdout or args[0] != "ls-tree"):
                break
    finally:
        if _may_change(args, env):
            forget()
    r = _move_ended(root, args, before, r)
    if check and r.returncode != 0:
        raise _refused(r, "git %s: " % " ".join(args[:2]), fetch_note(root, args, r))
    return r


def _not_made(args, why):
    """What git would have answered had it refused `git <args>` itself for <why>: exit 1, and that on its first line of stderr."""
    r = subprocess.CompletedProcess(["git", *args], 1, b"", ("error: %s\n" % why).encode("utf-8", "surrogateescape"))
    r.ran = ()
    return r


def text(r):
    return r.stdout.decode("utf-8", "surrogateescape").strip()


def nul_list(r):
    return [x for x in r.stdout.decode("utf-8", "surrogateescape").split("\0") if x]


# The names a disk can take for ".git", as git's own verify_path tells them: HFS+ passes over the first set, exFAT over the
# last of it; a Windows disk drops the dots and blanks at a name's end, ends it at a colon, splits it at a backslash, and has
# git~1 for it.
_UNSEEN = re.compile("[\u200c-\u200f\u202a-\u202e\u206a-\u206f\ufeff]")
_DOT_GIT = re.compile(r"(?:\.git|git~1)[. ]*(?::.*)?", re.IGNORECASE | re.ASCII | re.DOTALL)


def ordinary(path):
    """Whether every part of <path> is an ordinary name: none is empty, "." or "..", so it is no absolute path either, none
    is ".git" as any disk reads it (_DOT_GIT), and there is no NUL. git checks out no other path, but a commit can hold one,
    and ls-tree and diff print it as it stands. So a path out of a commit is asked this ahead of every join to a folder in
    which something is written or removed; one that is not ordinary is left out, as if the commit did not have it."""
    return ("\0" not in path and not {"", ".", ".."}.intersection(path.split("/"))
            and not any(map(_DOT_GIT.fullmatch, re.split(r"[/\\]", _UNSEEN.sub("", path)))))


def classify(path):
    """specs-repo-git §2.1: a session-file shape, and under none of the reserved subdirectories. The shapes tell how a path
    begins and ends, so one that leaves the repository on the way is none (ordinary). A slash at its end is git status's mark
    for a repository of its own."""
    return (any(p.search(path) for p in _ARTIFACT_RE) and not _EXCLUDED_RE.search(path)
            and ordinary(path[:-1] if path.endswith("/") else path))


def transient(path):
    """specs-repo-git §2.1 step 1: a path whose last component starts with .tmp-, a temporary file a tail write left
    beside its target, which every reading of git status passes over: neither a session file nor OTHER."""
    return _TRANSIENT_RE.search(path) is not None


# The heading that opens an entry of every block-shaped appended format, pinned from the references
# that define them: implementation-format §1 "## <YYYY-MM-DD> — /implement" or "— /fix", feedback-emission §1
# "## <YYYY-MM-DD> — <command> — <category>", /security-workflows:scan §7.3
# "## <YYYY-MM-DD> — /security-workflows:scan", cost-emission §6
# "## <YYYY-MM-DDTHH:MM:SSZ> — <command> — <phase>" (the em dash in UTF-8). A "## " line of any other
# shape inside an entry's body stays in that entry. Never loosened to make a test pass.
ENTRY_HEAD = re.compile(rb"^## \d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2}Z)? \xe2\x80\x94 ", re.M)

# How a session file both sides changed is settled (spec §3.3), by path and never by check-attr: a
# repository .gitattributes outranks any block this script passes. A runs/ or scans/ record has no
# class: where it conflicts, it is refused as anything else is.
_RECORD_RE = re.compile(r"^security/[^/]+/(runs|scans)/")
_REGISTER_RE = re.compile(r"^security/[^/]+/register\.(json|md)$")
_LINES_RE = re.compile(r"(^|/)follow-ups\.md$")
_WHOLE_RE = re.compile(r"(^|/)(dev-workflows/resume|pr-draft|[^/]+-implementation-gaps)\.md$")
_BLOCK_RE = re.compile(r"(^|/)(implementation|_security)\.md$|(^|/)dev-workflows/|^dev-workflows-(feedback|cost)/")


def merge_class(path):
    """The class of a session file: "block" (an appended file, settled as a set of entries), "lines"
    (follow-ups.md, one task per line: git's union), "whole" (an overwritten file: one side's version
    whole), "register" (a security register, rebuilt), or None (not a session file, or a runs/ or
    scans/ record)."""
    if not classify(path) or _RECORD_RE.search(path):
        return None
    if _REGISTER_RE.search(path):
        return "register"
    if _LINES_RE.search(path):
        return "lines"
    if _WHOLE_RE.search(path):
        return "whole"
    if _BLOCK_RE.search(path):
        return "block"
    return None


def split_entries(data):
    """The header (the bytes before the first ENTRY_HEAD line) and the entries, each from an
    ENTRY_HEAD line to the next one or the end."""
    starts = [m.start() for m in ENTRY_HEAD.finditer(data)]
    if not starts:
        return data, []
    return data[:starts[0]], [data[a:b] for a, b in zip(starts, starts[1:] + [len(data)])]


def entry_key(chunk):
    """What a header or an entry is compared by: its bytes with every trailing space, tab and line
    ending removed (its trailing blank lines with them), so an entry last on one side, with or without
    a newline or a blank line after it, matches itself on the other."""
    return chunk.rstrip(b" \t\r\n")


def _line_ending(chunk, last=False):
    """\\r\\n where the chunk's first line ending (with last, its last one) is \\r\\n, else \\n."""
    i = chunk.rfind(b"\n") if last else chunk.find(b"\n")
    return b"\r\n" if i > 0 and chunk[i - 1:i] == b"\r" else b"\n"


def _line_ending_form(data):
    """Whether the bytes hold a \\r\\n, and whether they hold a \\n with no \\r before it. Bytes with
    no line ending at all (one line, its final newline stripped) read as the LF form: a merge that
    adds a line after that one completes it with \\n (_line_ending; git's merge-file too, where no
    other line tells it \\r\\n), so it merges with LF versions and is refused beside CRLF ones."""
    return b"\r\n" in data, b"\n" not in data or re.search(rb"(?<!\r)\n", data) is not None


def _forms_differ(*versions):
    """True where the non-empty <versions> (None or empty ones aside) are not all in one line-ending
    form (_line_ending_form): a line in \\r\\n never matches its copy in \\n, so a merge of them would
    keep it twice. The refusal entry_set_merge, keep_branch_only and union_lines share."""
    return len({_line_ending_form(x) for x in versions if x}) > 1


def _ends_blank(data):
    """True where the last line of <data>, which ends with a line ending, is empty or whitespace-only."""
    body = data[:-1]
    if body.endswith(b"\r"):
        body = body[:-1]
    return not body[body.rfind(b"\n") + 1:].strip(b" \t")


def entry_set_merge(base, ours, theirs):
    """Spec §3.3's settlement of a block-shaped appended file both sides changed, from three
    versions; base is None where both sides created it. None (refuse) where the non-empty versions
    are not all in one line-ending form (_line_ending_form: an entry in \\r\\n never matches its copy
    in \\n, so it would be added twice), where the two headers differ, or where an entry of base is
    missing from one side while the other still holds it: an edit, a removal, or an addition to the
    last entry, made on one side alone. An entry of base missing from both sides is an agreed change,
    as a three-way merge takes one: removed on both, it stays removed; edited alike, it is kept once;
    edited differently, both edited versions stay -- a visible duplicate, never a lost edit. Otherwise
    ours, given a final line ending where it lacks one, then each entry of theirs that ours lacks,
    once, in theirs' order, after one empty line (none where ours already ends with a blank line, or
    is empty), with its trailing blank lines dropped and one line ending, its own lines unchanged.
    Each line ending added is \\r\\n where the entry's first line ends \\r\\n (for the one added to
    ours, where ours' last line ending is \\r\\n), else \\n. Base decides only the refusal; it need not
    be a prefix of either side. A caller decides a deleted side."""
    if _forms_differ(base, ours, theirs):
        return None
    head_o, ents_o = split_entries(ours)
    head_t, ents_t = split_entries(theirs)
    if entry_key(head_o) != entry_key(head_t):
        return None
    have_o = {entry_key(e) for e in ents_o}
    if base is not None:
        have_t = {entry_key(e) for e in ents_t}
        if any((entry_key(e) in have_o) != (entry_key(e) in have_t) for e in split_entries(base)[1]):
            return None
    out = ours
    if out and not out.endswith(b"\n"):
        out += _line_ending(out, last=True)
    return _append_entries(out, ents_t, have_o)


def _append_entries(out, entries, have):
    """<out>, which ends with a line ending or is empty, followed by each of <entries> whose key
    <have> lacks, once, in order: after one empty line (none where <out> already ends with a blank
    line, or is empty), with its trailing blank lines dropped and one line ending, its own lines
    unchanged. Each line ending added is \\r\\n where the entry's first line ends \\r\\n, else \\n.
    entry_set_merge's tail, shared with keep_branch_only; <have> gains each key added."""
    for e in entries:
        k = entry_key(e)
        if k in have:
            continue
        end = len(k)
        while e[end:end + 1] in (b" ", b"\t"):  # the last line's own trailing spaces are the entry's
            end += 1
        eol = _line_ending(e)
        out += (eol if out and not _ends_blank(out) else b"") + e[:end] + eol
        have.add(k)
    return out


def keep_branch_only(head, given, working):
    """A block-shaped working copy that commit takes as it is, where the branch still holds the
    version this worktree was last given (<given>), followed by every entry of <given> that neither
    <working> nor HEAD's version (<head>, None where HEAD lacks the file) holds, in <given>'s order,
    as entry_set_merge appends one. An entry HEAD holds that the working copy dropped is a deliberate
    removal (implementation-format §1's move of a block) and stays removed; an entry only the session
    branch holds is put back whatever dropped it -- a restore of HEAD's version, a removal by hand, or
    an edit, whose old version then stays beside the edited one -- so no working copy removes or
    replaces one until the session pull request merges: a visible duplicate, never a lost entry.
    Entries are compared with their line endings taken as \\n, so a copy an editor
    saved in CRLF over LF blobs (core.autocrlf=input smudges nothing) misses nothing. <working>
    unchanged where nothing is missing; None (refuse) where something is, and the non-empty versions
    are not all in one line-ending form, as entry_set_merge refuses."""
    def key(e):
        return entry_key(e).replace(b"\r\n", b"\n")
    held = {key(e) for e in split_entries(working)[1]}
    if head is not None:
        held |= {key(e) for e in split_entries(head)[1]}
    missing = [e for e in split_entries(given)[1] if key(e) not in held]
    if not missing:
        return working
    if _forms_differ(head, given, working):
        return None
    out = working
    if out and not out.endswith(b"\n"):
        out += _line_ending(out, last=True)
    return _append_entries(out, missing, set())


def rev(root, ref):
    """The commit <ref> names, or None where it names none."""
    r = git(root, "rev-parse", "--verify", "--quiet", ref + "^{commit}", check=False)
    return text(r) if r.returncode == 0 else None


def blob(root, commit, path):
    """The blob id of <path>, from the repository's top level, at <commit>, or None where the commit lacks it. In a
    partial clone, where rev-parse finds nothing the trees on the way are read, and one the clone lacks is NotRun,
    never absence: callers remove a file the commit lacks."""
    if commit is None:
        return None
    r = git(root, "rev-parse", "--verify", "--quiet", "%s:%s" % (commit, path), check=False)
    if r.returncode == 0:
        return text(r)
    if partial(root) and git(root, "rev-parse", "--verify", "--quiet", commit, check=False).returncode == 0:
        failed = missing_tree(root, commit, path)
        if failed is not None:
            raise NotRun("%s: this partial clone lacks a tree on the way to it at %s, and no read here fetches: %s"
                         % (path, commit, _fetch_command(root)))
    return None


def blobs(root, commit, paths):
    """{path: what blob() answers for it at the commit id <commit>, but None too where the commit holds a folder there, of
    which blob() gives the tree}, read by one call for every 500 of <paths>. In a partial clone, where a tree can be
    missing, blob() is asked for each first: it says so, and the trees on the way to what it finds are there."""
    out = dict.fromkeys(paths)
    if commit is None:
        return out
    paths = [p for p in out if blob(root, commit, p) is not None] if partial(root) else list(out)
    for i in range(0, len(paths), 500):
        out.update((p, sha) for p, (mode, sha) in _tree_entries(root, commit, paths[i:i + 500]).items() if mode != "040000")
    return out


def partial(root):
    """Whether the repository at <root> is a partial clone, which holds not every object its commits name:
    extensions.partialClone set, or a remote's promisor or partialclonefilter key. The configuration is listed whole
    and matched here, since git matches --get-regexp in the caller's locale and would not list a remote whose name is
    not UTF-8. Read once per <root> until forget(), and never read back from _PARTIAL (_inert)."""
    told = _PARTIAL.get(root)
    if told is None:
        r = git(root, "config", "-z", "--list", check=False)
        if r.returncode != 0:
            raise NotRun("git config: the configuration cannot be listed")
        keys = [x.partition("\n")[0] for x in r.stdout.decode("utf-8", "surrogateescape").split("\0")]
        told = _PARTIAL[root] = any(
            k == "extensions.partialclone" or k.startswith("remote.") and k.count(".") > 1
            and k.rpartition(".")[2] in ("promisor", "partialclonefilter") for k in keys)
    return told


def missing_tree(root, ref, path):
    """Whether "<ref> holds nothing at <path>" (from the repository's top level) is sound in a partial clone: None
    where every tree from <ref>'s down to the one that would hold the path's last part is here, so an entry rev-parse
    did not find is absent; else the CompletedProcess of the read that failed, whose stderr says why."""
    dirs = path.split("/")[:-1]
    if git(root, "rev-parse", "--verify", "--quiet", ref + "^{commit}", check=False).returncode == 0:
        r = git(root, "log", "-1", "--format=%T", ref, "--", check=False)  # the tree's id, the tree not read
    else:
        r = git(root, "rev-parse", "--verify", ref + "^{tree}", check=False)
    if r.returncode != 0:
        return r
    tree = text(r)
    for k in range(len(dirs) + 1):
        if git(root, "cat-file", "-e", tree, check=False).returncode != 0:
            return git(root, "cat-file", "-t", tree, check=False)
        if k == len(dirs):
            break
        r = git(root, "rev-parse", "--verify", "--quiet", "%s:%s" % (ref, "/".join(dirs[:k + 1])), check=False)
        if r.returncode != 0:
            break  # the tree above is here, and holds no such entry: absent
        tree = text(r)
    return None


def _folder_link(root, path):
    """The first folder on <path>, under <root>, that is a symbolic link or no folder, or None where each
    is a real folder or missing. A working copy reached through such a folder lies outside the
    repository: reading it would commit what the link points at, writing it would write there."""
    here, done = root, []
    for seg in path.split("/")[:-1]:
        here = os.path.join(here, seg)
        done.append(seg)
        try:
            if not stat.S_ISDIR(os.lstat(here).st_mode):
                return "/".join(done)
        except FileNotFoundError:
            return None
    return None


def link_on(root, path):
    """workflows-core:read-only-repos §10's path test: the first name on <path>, its last one included, that is a symbolic
    link here, by its path under <root>; None where none is one. <path> is relative to <root> and normalised; one that comes
    out of a commit is asked ordinary() first. A link in or above <root> is the user's own and not looked at, and nothing is
    read of what a link points to."""
    names = path.split("/")
    return next((at for at in ("/".join(names[:n]) for n in range(1, len(names) + 1))
                 if os.path.islink(os.path.join(root, at))), None)


def _refuse_folder_link(root, path):
    """NotRun where a folder on <path> is a symbolic link (_folder_link): nothing is read through it."""
    bad = _folder_link(root, path)
    if bad is not None:
        raise NotRun("%s: %s is a symbolic link or no folder, so nothing is read, written or removed through it"
                     % (path, bad))


# What a filter driver's part in a file leaves unknown to a read that runs none.
UNREAD = "%s: a filter driver applies to it, so what git would store for it was not read"
# Appended to UNREAD for a session file, which no run's commit takes while that holds.
FILTERED_REMEDY = "; commit it by hand, or take session files out of that filter in .gitattributes"


def filtered_paths(root, paths):
    """Those of <paths>, each relative to <root>, that a filter driver the configuration gives a clean, a smudge or a
    process applies to, in order: the inert read cannot give their filtered form. No git call where it gives none."""
    out = []
    paths = list(paths)
    if paths:
        read = _inert(root)
        try:
            for i in range(0, len(paths), 500):
                out += git_read.filtered(read, paths[i:i + 500])
        except git_read.NotRun as e:
            raise NotRun(_read_reason(e)) from None
    return out


def _filters_at(root, paths, commit=None):
    """{path: the filter its attributes name, or None} for <paths>, each relative to the repository's top level, by the
    work tree's attributes files, or by those <commit> holds: another branch can put a file through a filter this
    checkout does not know of. `filter` with no name is none, as git takes it. NotRun where the clone lacks one of the
    commit's attributes files in a folder above one of <paths>, which git passes over without a word."""
    paths = list(paths)
    if not paths:
        return {}
    data = "".join(p + "\0" for p in paths).encode("utf-8", "surrogateescape")
    if commit is None:
        said = git(root, "check-attr", "-z", "--stdin", "filter", data=data)
    else:
        with tempfile.TemporaryDirectory(prefix="session-branch-") as td:
            env = {"GIT_INDEX_FILE": os.path.join(td, "index")}
            git(root, "read-tree", commit, env=env, settings=_WHOLE_INDEX)
            if partial(root):
                above = {"/".join([*p.split("/")[:i], ".gitattributes"]) for p in paths for i in range(p.count("/") + 1)}
                for entry in nul_list(git(root, "ls-files", "-s", "-z", "--", ":(top,glob)**/.gitattributes", env=env)):
                    head, _, name = entry.partition("\t")
                    if name in above and git(root, "cat-file", "-e", head.split()[1], check=False).returncode != 0:
                        raise NotRun("%s at %s: this partial clone lacks it, and no read here fetches: %s"
                                     % (name, commit, _fetch_command(root)))
            said = git(root, "check-attr", "--cached", "-z", "--stdin", "filter", data=data, env=env)
    values = said.stdout.decode("utf-8", "surrogateescape").split("\0")[2::3]
    if len(values) != len(paths):
        raise NotRun("git check-attr did not answer for each path")
    return {p: None if value in ("unspecified", "unset", "set") else value for p, value in zip(paths, values)}


def filter_named(root, paths, *commits):
    """Those of <paths> whose attributes name a filter, here or in one of <commits> (_filters_at), whether the
    configuration defines it here or not, as a set: what git holds of one is what that filter made of the file -- a
    git-lfs pointer, an encrypted text -- and a merge of two of those is no version of the file, so none is ever made."""
    return {p for commit in (None, *commits) for p, value in _filters_at(root, paths, commit).items() if value}


def filter_crossed(root, paths, onto, *made, either=False):
    """Those of <paths> that <onto>'s attributes put through a filter, where one of <made> (a commit, None for the work
    tree), whose attributes a blob for it was stored by, names another or none: stored there, a text meant to be
    encrypted would be published as it is. With <either>, those too that one of <made> names a filter for and <onto>
    none: stored there, a pointer or an encrypted text would stand in a readable file's place."""
    there = _filters_at(root, paths, onto)
    asked = [p for p in paths if either or there[p]]
    made = [_filters_at(root, asked, commit) for commit in made]
    return {p for p in asked if any(by[p] != there[p] for by in made)}


def refuse_undefined(root, paths):
    """NotRun where the attributes of one of <paths>, files a commit is about to store, name a filter this clone's
    configuration does not define, as git-crypt's before it is unlocked, or git-lfs's where it is not installed: git add
    stores such a file as it stands, and this commit is pushed with nobody looking."""
    for path, name in sorted(_filters_at(root, paths).items()):
        if name and name not in _inert(root).drivers:
            raise NotRun("%s: its attributes name a filter, %s, that this clone's configuration does not define, so it "
                         "would be stored as it stands; set that filter up here, as git lfs install or git-crypt unlock "
                         "does, or take session files out of it in .gitattributes" % (path, quoted(name, ())))


class Filtered(NotRun):
    """A read that answered nothing because a filter driver applies to the file."""


def _refuse_filtered(root, path):
    """Filtered where a filter driver applies to <path> (filtered_paths), for a session file with what to do."""
    if filtered_paths(root, [path]):
        raise Filtered((UNREAD % path) + (FILTERED_REMEDY if classify(path) else ""))


# One entry of ls-files --stage --debug -z: the entry, its path, then what the index recorded of the file.
_DEBUG_RE = re.compile(rb"\d+ [0-9a-f]+ (\d)\t([^\0]*)\0  ctime: (\d+):(\d+)\n  mtime: (\d+):(\d+)\n  dev: \d+\tino: (\d+)\n"
                       rb"  uid: \d+\tgid: \d+\n  size: (\d+)\tflags: [0-9a-f]+\n")


def _stat_equal(root, paths):
    """Those of <paths>, each relative to <root>, whose file is as the index recorded it: one entry, at stage 0, whose
    ctime and mtime (seconds and nanoseconds), inode and size are the file's, the seconds, inode and size each modulo
    2**32 as the index holds them. A file so recorded has not changed since git last read it, so what git would store
    for it is the index's blob. Anything that does not parse, a file that cannot be stat'ed and one whose mtime holds
    no fraction of a second (git-read's rule) is not equal."""
    out, seen = set(), {}
    paths = list(paths)
    for i in range(0, len(paths), 500):
        raw = git(root, "ls-files", "--stage", "--debug", "-z", "--",
                  *[":(literal)" + p for p in paths[i:i + 500]]).stdout
        at = 0
        while at < len(raw):
            m = _DEBUG_RE.match(raw, at)
            if m is None:
                break
            at = m.end()
            seen.setdefault(m.group(2).decode("utf-8", "surrogateescape"), []).append(m)
    for p in paths:
        entries = seen.get(p, [])
        if len(entries) != 1 or entries[0].group(1) != b"0":
            continue
        try:
            st = os.lstat(os.path.join(root, p))
        except OSError:
            continue
        ctime_s, ctime_ns, mtime_s, mtime_ns, ino, size = (int(x) for x in entries[0].groups()[2:])
        wrap = 2 ** 32
        # a time with no fraction of a second may be all the file system keeps, which could not tell a write in it
        if (st.st_mtime_ns % 10 ** 9 and (ctime_s, ctime_ns) == (st.st_ctime_ns // 10 ** 9 % wrap, st.st_ctime_ns % 10 ** 9)
                and (mtime_s, mtime_ns) == (st.st_mtime_ns // 10 ** 9 % wrap, st.st_mtime_ns % 10 ** 9)
                and (ino, size) == (st.st_ino % wrap, st.st_size % wrap)):
            out.add(p)
    return out


def _as_recorded(root, paths):
    """Those of <paths>, each relative to <root>, whose working copy is as the index recorded it: _stat_equal's, or
    one with a plain entry (ls-files -v's H: at stage 0, not assume-unchanged or skip-worktree) that diff-files does
    not list against the index -- not racily clean, its recorded stat matching as git compares it (core.checkStat,
    core.trustctime, a time with no fraction of a second)."""
    out = _stat_equal(root, paths)
    rest = [p for p in paths if p not in out]
    for i in range(0, len(rest), 500):
        batch = rest[i:i + 500]
        specs = [":(literal)" + p for p in batch]
        plain = {r[2:] for r in nul_list(git(root, "ls-files", "-v", "-z", "--", *specs)) if r.startswith("H ")}
        listed = set(nul_list(git(root, "diff-files", "--name-only", "-z", "--relative", "--", *specs)))
        out |= {p for p in batch if p in plain and p not in listed}
    return out


def _from_top(root):
    """A function from a path relative to the repository's top level to the same path relative to <root>."""
    prefix = text(git(root, "rev-parse", "--show-prefix"))
    return (lambda p: posixpath.relpath(p, prefix)) if prefix else (lambda p: p)


# One record of status --porcelain: its two status columns, its path from the repository's top level, the original path
# of a rename or copy (else None), whether it is not two columns and a space (bad, its field then in raw), and whether
# what its path holds could not be read (unread).
Status = collections.namedtuple("Status", "raw xy path original bad unread")


def status_records(root, *flags, untracked="all"):
    """git status --porcelain -z --untracked-files=<untracked> at <root>, one Status per record. With no <flags> the answer is
    git-read's changes(): what a plain status lists, a submodule changed inside and one its `ignore` setting hides
    included, unread the paths it has in doubt -- a file a filter driver applies to that was written since git last
    looked at it, or a submodule in which only such files changed. A filter driver is not run. With <flags>
    (--ignored) it is this function's own parse of an inert status, whose M on a file a driver applies to may be
    wrong; no caller of that form reads the column."""
    if not flags:
        read = _inert(root)
        try:
            listed, doubt = git_read.changes(read, untracked=untracked)
        except git_read.NotRun as e:
            raise NotRun(_read_reason(e)) from None
        return [Status("%s %s" % (xy, paths[0]), xy, paths[0], paths[1] if len(paths) > 1 else None,
                       not paths[0] or len(xy) != 2 or xy.strip(" ") == "" or any(c not in " MTADRCU?!" for c in xy),
                       paths[0] in doubt) for xy, paths in listed]
    fields = git(root, "status", "--porcelain", "-z", "--untracked-files=" + untracked, *flags).stdout.decode(
        "utf-8", "surrogateescape").split("\0")
    records, i = [], 0
    while i < len(fields):
        raw = fields[i]
        i += 1
        if not raw:
            continue
        bad, original = len(raw) < 4 or raw[2] != " ", None
        if not bad and ("R" in raw[:2] or "C" in raw[:2]):
            original = fields[i] if i < len(fields) else ""
            i += 1  # the original path of a rename or copy rides in the next field
        records.append(Status(raw, raw[:2], raw[3:], original, bad, False))
    return records


# A diff that compares contents and writes no refreshed index: a refresh made with a filter switched off would record a
# wrong size for a file the filter changes, which then reads as changed until plain git refreshes it.
_NO_REFRESH = ("-c", "diff.autoRefreshIndex=false")


# For a scratch index: under core.splitIndex git would write, and could expire, a shared index file in the repository.
_WHOLE_INDEX = ("-c", "core.splitIndex=false")


def _differ(root, ref, paths, *flags):
    """Those of <paths>, each relative to <root>, that a plain diff --name-only <flags> against <ref> lists: it compares
    what a touched file holds, binary or not, and then writes a refreshed index -- here a copy of the index, in the
    system's temporary folder, its times kept, since git reads a file again by them."""
    index = os.path.join(root, text(git(root, "rev-parse", "--git-path", "index")))
    with tempfile.TemporaryDirectory(prefix="session-branch-") as td:
        copy = os.path.join(td, "index")
        try:
            shutil.copy2(index, copy)
        except FileNotFoundError:  # no index yet: git takes the missing copy for an empty one, as it does the index
            pass
        except OSError as e:
            raise NotRun("the index could not be copied: %s" % (e.strerror or e))
        out = set()
        for i in range(0, len(paths), 500):
            out |= set(nul_list(git(root, "diff", "--name-only", "-z", "--no-renames", *flags, *([ref] if ref else []), "--",
                                    *[":(literal)" + p for p in paths[i:i + 500]], env={"GIT_INDEX_FILE": copy},
                                    settings=("-c", "diff.autoRefreshIndex=true", *_WHOLE_INDEX))))
        return out


def changed_paths(root, ref, specs, relative=False):
    """(changed, unread): the paths the pathspecs <specs> name at which the working tree differs from <ref>, or from the
    index where <ref> is None, as diff --numstat --no-renames compares them -- from the repository's top level, or, with
    <relative>, from <root> and none outside it. A file git takes for binary it lists once the file was touched, whatever
    it holds, so what such a file holds is compared apart (_differ). For a path a filter driver applies to, the comparison is of the
    unfiltered file: where the working copy is as the index recorded it (_as_recorded) it is compared through the index
    (diff --cached; with no <ref>, unchanged); any other such file that comparison lists is unread, and counts as
    changed. One whose bytes are the index's blob, unfiltered, it does not list, though a filter might make another of
    them."""
    rel = ("--relative",) if relative else ()
    records = [x.split("\t", 2) for x in nul_list(git(root, "diff", "--numstat", "-z", "--no-renames", *rel,
                                                     *([ref] if ref else []), "--", *specs, settings=_NO_REFRESH))]
    found = {path: added != "-" for added, _deleted, path in records}  # whether git counts its lines
    if not found or all(found.values()) and not _inert(root).drivers:
        return list(found), []
    at = (lambda p: p) if relative else _from_top(root)
    names = {p: at(p) for p in found}
    filtered = set(filtered_paths(root, [q for q in names.values() if not os.path.isdir(os.path.join(root, q))]))
    binary = {p for p, counted in found.items() if not counted and names[p] not in filtered}
    if binary:
        binary -= _differ(root, ref, [names[p] for p in sorted(binary)], *rel)
    paths = [p for p in found if p not in binary]
    equal = _as_recorded(root, sorted(filtered)) if filtered else set()
    kept = set()
    if equal and ref:
        kept = set(nul_list(git(root, "diff", "--cached", "--name-only", "-z", "--no-renames", *rel, ref, "--",
                                *[":(literal)" + q for q in sorted(equal)])))
    unread = {q for q in filtered - equal if os.path.lexists(os.path.join(root, q))}
    return ([p for p in paths if names[p] not in equal or p in kept],
            sorted(p for p in paths if names[p] in unread))


STORED_KEPT = 32  # versions kept for one path: enough for the one the branch holds to outlast stores no commit followed


def _stored_file(root):
    """This worktree's record of the working copies store_blob stored through a filter: {"stored": {path: [{blob, size,
    sha256, made}, ...], the newest last}, "told": {path: [blob, blob]}}: the blob git stored, the size and hash of the bytes it
    was made from, and _made_with's answer then; and, of a path a commit left out, the session branch's version of it and
    HEAD's when it first did."""
    path = text(git(root, "rev-parse", "--git-path", "session-branch-stored.json"))
    return path if os.path.isabs(path) else os.path.join(root, path)


def _read_stored(root):
    try:
        with open(_stored_file(root), encoding="utf-8") as fh:
            value = json.load(fh)
    except (OSError, ValueError):
        value = None
    held = {k: v if isinstance(v, dict) else {} for k in ("stored", "told")
            for v in ((value or {}).get(k) if isinstance(value, dict) else {},)}
    held["stored"] = {p: [e for e in entries if isinstance(e, dict) and isinstance(e.get("size"), int)
                          and all(isinstance(e.get(k), str) for k in ("blob", "sha256", "made"))]
                      for p, entries in held["stored"].items() if isinstance(entries, list)}
    held["told"] = {p: two for p, two in held["told"].items() if isinstance(two, list) and len(two) == 2}
    return held


def _write_stored(root, held):
    held = {kind: {p: v for p, v in by.items() if os.path.lexists(os.path.join(root, p))} for kind, by in held.items()}
    where = _stored_file(root)
    with open(where + ".tmp", "w", encoding="utf-8") as fh:
        json.dump(held, fh, sort_keys=True)
    os.replace(where + ".tmp", where)


def _bytes_of(root, path):
    with open(os.path.join(root, path), "rb") as fh:
        return fh.read()


def _filters(root, way="clean"):
    """({name: (<way>, process)} for each filter driver the configuration gives either, <way> being clean or smudge,
    {core.autocrlf and core.eol, as set}), the last value of each key, as git takes them."""
    last = {}
    for entry in git(root, "config", "-z", "--list").stdout.decode("utf-8", "surrogateescape").split("\0"):
        key, _, value = entry.partition("\n")
        last[key] = value
    names = {key[len("filter."):key.rindex(".")] for key in last if key.startswith("filter.") and key.count(".") > 1}
    drivers = {n: tuple(last.get("filter.%s.%s" % (n, k), "") for k in (way, "process")) for n in names}
    return {n: d for n, d in drivers.items() if any(d)}, {k: last.get(k) for k in ("core.autocrlf", "core.eol")}


# What decides, with the filter's own work, the bytes git stores for a file.
_CONVERSIONS = ("filter", "text", "crlf", "eol", "ident", "working-tree-encoding")


def _made_with(root, path):
    """What git would store <path> with now, as a hash: its attributes of _CONVERSIONS, core.autocrlf and core.eol, and
    the clean and the process the configuration gives its filter driver. A program changed behind the same command is not
    seen, as git's own index does not see it."""
    said = git(root, "check-attr", "-z", *_CONVERSIONS, "--", path).stdout.decode("utf-8", "surrogateescape").split("\0")[2::3]
    drivers, core = _filters(root)
    return hashlib.sha256(json.dumps([said, core, drivers.get(said[0] if said else "")], sort_keys=True).encode()).hexdigest()


def _known(root, path, sha, data, made):
    """Record that git holds the working copy of <path>, the bytes <data>, as the blob <sha>, <made> being _made_with's
    answer then."""
    held = _read_stored(root)
    new = {"blob": sha, "size": len(data), "sha256": hashlib.sha256(data).hexdigest(), "made": made}
    kept = [e for e in held["stored"].get(path, []) if e["blob"] != sha]
    held["stored"][path] = kept[1 - STORED_KEPT:] + [new]
    _write_stored(root, held)


def _made_from(root, path, data, blob=None):
    """The blob recorded (_known: store_blob's, write_through's) for <path> with bytes that are <data> -- or, given <blob>, that blob where it was recorded
    with bytes <data> begins with -- while git would store the file with the same filter and conversions now (_made_with)
    and holds the blob; else None. No filter is run."""
    made = None
    for held in reversed(_read_stored(root)["stored"].get(path, [])):
        if blob not in (None, held["blob"]):
            continue
        same = data if blob is None else data[:held["size"]]
        if len(same) != held["size"] or hashlib.sha256(same).hexdigest() != held["sha256"]:
            continue
        made = made or _made_with(root, path)
        if held["made"] == made and git(root, "cat-file", "-e", held["blob"], check=False).returncode == 0:
            return held["blob"]
    return None


def _opens_with(root, path, commit):
    """Whether <path>'s working copy begins with the bytes what <commit> holds of it was stored from, by store_blob's
    record of them, so that taking the copy loses nothing of that version."""
    return _made_from(root, path, _bytes_of(root, path), blob(root, commit, path)) is not None


# What a checkout leaves in a file's place where git-lfs downloads nothing.
_LFS_POINTER = re.compile(rb"version https://git-lfs\.github\.com/spec/v1\r?\n(?:ext-[^\r\n]*\r?\n)*"
                          rb"oid sha256:[0-9a-f]{64}\r?\nsize [0-9]+(?:\r?\n|\Z)")


def refuse_pointer(path, data):
    """NotRun where <data>, the working copy of <path>, is git-lfs's pointer with text after it, as a run leaves one it
    appended to: stored, it would replace the file the pointer stands for by the pointer's own text."""
    pointer = _LFS_POINTER.match(data)
    if pointer and data[pointer.end():].strip():
        raise NotRun("%s holds git-lfs's pointer in place of the file, with text after it: storing it would drop what the "
                     "pointer stands for; run git lfs pull, put that text into the file, and run again" % path)


def store_blob(root, path):
    """The blob of <path>'s working copy, stored for a commit or a landing: worktree_blob's, or, where a filter driver
    applies to a copy no record tells, the one that driver makes of it (_filter_stores), since storing a file for a commit
    is a write."""
    try:
        return worktree_blob(root, path, write=True)
    except Filtered:
        return _filter_stores(root, path)


def _with_filters(env, *settings):
    """<env>, an inert read's, with the filter drivers the configuration gives on again and every other program off, and
    <settings>, (key, value) each, after the caller's own, which come first and all stay."""
    env, given = dict(env), int(os.environ.get("GIT_CONFIG_COUNT") or 0)
    kept = [(env.pop("GIT_CONFIG_KEY_%d" % i), env.pop("GIT_CONFIG_VALUE_%d" % i))
            for i in range(int(env.get("GIT_CONFIG_COUNT") or 0))]
    kept = [kv for i, kv in enumerate(kept) if i < given or not kv[0].startswith("filter.")] + list(settings)
    for i, (key, value) in enumerate(kept):
        env["GIT_CONFIG_KEY_%d" % i], env["GIT_CONFIG_VALUE_%d" % i] = key, value
    env["GIT_CONFIG_COUNT"] = str(len(kept))
    return env


def _filter_stores(root, path):
    """The blob `git add -- <path>` stores for the working copy, the filter driver that applies to it run on its bytes,
    whatever the index or an earlier record says of them. It is that add, into a copy of the index in which the path's
    entry has no recorded time or size, or git would take a file it has just written for unchanged and run nothing; the
    entry itself stays, since git keeps the \\r\\n of a file whose indexed version has them. So git's own rules
    decide, end-of-line conversion included; every other program the configuration names stays off. It is stricter than a
    git add by hand in one thing: each driver with a clean or a process is taken as required, since git stores the file
    as it stands where one that is not required fails or is missing, and this copy is then committed and pushed with
    nobody looking. What it stored is recorded (_known), so that a later read knows the copy without the filter.
    NotRun where git add fails, the filter among the causes, where the copy is git-lfs's pointer with text after it
    (refuse_pointer), or, KeptOn, where the file changed or went meanwhile: nothing but objects is
    then written, no record either."""
    def refuse_changed():
        try:
            same = _bytes_of(root, path) == data
        except OSError:
            same = False
        if not same:
            raise KeptOn("%s changed while it was stored for the commit" % path)

    data, spec, read = _bytes_of(root, path), ":(literal)" + path, _inert(root)
    refuse_pointer(path, data)
    must = ["filter.%s.required" % name for name in sorted(_filters(root)[0])]
    env = _with_filters(_unstopped(read.env), *((key, "true") for key in must))
    # A caller's GIT_CONFIG_PARAMETERS is read after these settings: what git takes is read back first, as inert() does.
    took = subprocess.run(["git", "-C", root, "config", "-z", "--list"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, env=env).stdout.decode("utf-8", "surrogateescape").split("\0")
    took = dict(entry.partition("\n")[::2] for entry in took)
    if any(took.get(key) != "true" for key in must):
        raise NotRun("%s: git does not take the filter that applies to it as required, so it is not stored" % path)
    made = _made_with(root, path)
    index = os.path.join(root, text(git(root, "rev-parse", "--git-path", "index")))
    with tempfile.TemporaryDirectory(prefix="session-branch-") as td:
        scratch = os.path.join(td, "index")
        if os.path.exists(index):
            shutil.copy2(index, scratch)
        for entry in nul_list(git(root, "ls-files", "-s", "-z", "--", spec)):
            mode, sha, stage = entry.split("\t", 1)[0].split()
            if stage == "0" and subprocess.run(
                    git_read.argv(read, "update-index", "-z", "--index-info", settings=_WHOLE_INDEX),
                    input=("%s %s\t%s\0" % (mode, sha, path)).encode("utf-8", "surrogateescape"), stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL, env=dict(env, GIT_INDEX_FILE=scratch)).returncode != 0:
                raise NotRun("%s: git update-index could not prepare the index it is stored through" % path)
        argv = git_read.argv(read, "add", "-f", "--", spec, settings=("-c", "core.quotePath=false", *_WHOLE_INDEX))
        r = _watched(lambda env: subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env),
                     dict(env, GIT_INDEX_FILE=scratch), root)
        _act_on_signal()
        if r.returncode != 0:
            refuse_changed()
            ours = getattr(r, "ran", None) and r.ran.ours or ()  # that a program was not found, say; then git's last word
            said = [line for line in streams(r)[0].splitlines() if line.startswith("fatal: ") and line not in ours]
            raise _refused(r, "%s: git add, which runs the filter that applies to it, could not store it: " % path,
                           said=quoted("; ".join((*ours, *said[-1:])), ()) or "exit %d" % r.returncode)
        entries = nul_list(git(root, "ls-files", "-s", "-z", "--", spec, env={"GIT_INDEX_FILE": scratch}))
    fields = entries[0].split("\t", 1)[0].split() if len(entries) == 1 else []
    refuse_changed()
    if len(fields) != 3 or fields[2] != "0":
        raise NotRun("%s changed while it was stored for the commit" % path)
    _known(root, path, fields[1], data, made)
    return fields[1]


@contextlib.contextmanager
def index_ahead(root, paths):
    """An index of its own, for a `with`: a copy of the one here in which each file of <paths> that git does not track stands as one
    to come (add -N), an ignored one too, so that a diff against HEAD by it says what a commit of <paths> will add, a rename as
    a rename, before anything is staged. That add stores nothing of a file."""
    index = os.path.join(root, text(git(root, "rev-parse", "--git-path", "index")))
    here = [p for p in paths if os.path.lexists(os.path.join(root, p)) and (linked(root, p) or not os.path.isdir(os.path.join(root, p)))]
    with tempfile.TemporaryDirectory(prefix="session-branch-") as td:
        scratch = os.path.join(td, "index")
        if os.path.exists(index):
            shutil.copy2(index, scratch)
        for i in range(0, len(here), 500):
            git(root, "add", "-N", "-f", "--", *[":(literal)" + p for p in here[i:i + 500]], env={"GIT_INDEX_FILE": scratch}, settings=_WHOLE_INDEX)
        yield scratch


def worktree_blob(root, path, write=False):
    """The blob id git would store for the working copy of <path>, or None; with write, the blob is stored. Where the
    path is tracked and its working copy is unchanged against the index (changed_paths), it is the
    index's blob: hash-object reads no index, so under
    core.autocrlf=input it turns a CRLF file's line endings into LF even where the index holds the
    CRLF blob the clean checkout came from, which then read as a copy of its own. An index entry
    marked assume-unchanged or skip-worktree, or not at stage 0, is hashed as before. Where a filter
    driver applies to a file that would be hashed, it is the blob recorded for the same bytes, stored or
    written here (_made_from), else Filtered: no filter is run, so what git would store is not known. A folder on
    <path> that is a symbolic link raises NotRun (_refuse_folder_link), before anything is read: what
    it points at lies outside the repository, and a commit would carry it onto a branch that is
    pushed. Where <path> itself is one, the blob is its link text's, as git stores a link: nothing is read of what it
    points to, whether that is there or not. KeptOn where the file is gone as it is read, as one is for a moment that an
    editor saves; one that is back by then is read again."""
    _refuse_folder_link(root, path)
    full = os.path.join(root, path)
    if os.path.islink(full):
        return text(git(root, "hash-object", *(["-w"] if write else []), "--stdin", data=os.fsencode(os.readlink(full))))
    if not os.path.isfile(full):
        return None
    spec = ":(literal)" + path
    recs = nul_list(git(root, "ls-files", "-s", "-v", "-z", "--", spec))
    fields = recs[0].split("\t", 1)[0].split() if len(recs) == 1 else []
    if len(fields) == 4 and fields[0] == "H" and fields[3] == "0" and not changed_paths(root, None, [spec])[0]:
        return fields[2]
    try:
        _refuse_filtered(root, path)  # what the index recorded could not tell
    except Filtered:
        try:
            known = _made_from(root, path, _bytes_of(root, path))
        except FileNotFoundError:
            raise KeptOn("%s was gone as it was read" % path) from None
        if known is None:
            raise
        return known
    for last in (False, True):
        try:
            return text(git(root, "hash-object", *(["-w"] if write else []), "--path", path, "--", path))
        except NotRun:
            if not os.path.isfile(full):
                raise KeptOn("%s was gone as git read it" % path) from None
            if last:
                raise


def linked(root, path):
    """Whether a symbolic link stands at a session file's <path> here. No run writes one, so it is no session file (§2.1 step 2):
    it is neither stored, nor read as the file's removal, nor taken away, and stops no lift."""
    return os.path.islink(os.path.join(root, path))


def dirty_session_paths(root):
    """Every session-file path git status reports: modified, deleted, staged or untracked; a transient one (§2.1 step
    1) passed over, one where a symbolic link stands (linked), and a repository of its own in a session folder, which
    status lists as one path with a slash at its end: nothing here can store it, and git carries it along."""
    return sorted({r.path for r in status_records(root) if classify(r.path) and r.path[-1:] != "/"
                   and not transient(r.path) and not linked(root, r.path)})


def config(root, key, as_bool=False):
    """A configuration value, or None where it is unset or unreadable."""
    r = git(root, "config", *(["--bool"] if as_bool else []), "--get", key, check=False)
    return text(r) if r.returncode == 0 else None


def valid_identity(root, ident):
    """branch-naming §5: lowercase, [a-z0-9-], a letter or digit first; and a valid branch name."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", ident or ""):
        return False
    return git(root, "check-ref-format", "--branch", "session/" + ident, check=False).returncode == 0


def inferred_identity(root, first=None):
    """branch-naming §2.3: local branches, and remote ones without the remote's name, each once; of the names in their order
    the <first> ones alone, where given."""
    heads = text(git(root, "for-each-ref", "--format=%(refname:lstrip=2)", "refs/heads")).splitlines()
    remotes = text(git(root, "for-each-ref", "--format=%(refname:lstrip=3)", "refs/remotes")).splitlines()
    sample = sorted({n for n in heads + remotes if n and n != "HEAD"})[:first]
    counts = {}
    for name in sample:
        first, sep, _ = name.partition("/")
        if sep and 2 <= len(first) <= 8 and re.fullmatch(r"[a-z0-9][a-z0-9-]*", first) and first not in IDENTITY_SKIP:
            counts[first] = counts.get(first, 0) + 1
    ranked = sorted((-n, c) for c, n in counts.items() if n >= 3 and n * 10 >= len(sample) * 3)
    return ranked[0][1] if ranked else None


def _address(root):
    """The address this clone commits with, by git's own order, "" where none is set."""
    return (os.environ.get("GIT_COMMITTER_EMAIL") or config(root, "committer.email") or config(root, "user.email")
            or os.environ.get("EMAIL") or "")


def _used_file(root):
    """Which session branch each address used last in this clone: {address: identity}, in the common git directory,
    beside the push-refusal records (refusal_path)."""
    path = refusal_path(root, "x")
    return path and os.path.join(os.path.dirname(os.path.dirname(path)), "session-branch.json")


def _read_used(root):
    try:
        with open(_used_file(root), encoding="utf-8") as fh:
            value = json.load(fh)
    except (OSError, ValueError, TypeError):
        return {}
    return value if isinstance(value, dict) else {}


def note_used(root, branch):
    """<branch>, a session branch commit has just worked on, noted as the one this clone's address used last. Best effort:
    where it cannot be written, used_identity goes by the branches."""
    held, me, ident = _read_used(root), _address(root), branch[len("session/"):]
    if held.get(me) == ident:
        return
    path = _used_file(root)
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".tmp", "w", encoding="utf-8") as fh:
            json.dump(dict(held, **{me: ident}), fh)
        os.replace(path + ".tmp", path)
    except (OSError, TypeError):
        pass


def used_identity(root):
    """The identity of the session branch this clone has in use, for a run that would else guess one: the guess counts
    branches, which others make and delete, and under another name the files that branch holds would stay behind on it. It is
    the one the address this clone commits with used last (note_used), where the branch still stands here: two people who
    share a clone each have their own. Where nothing is noted yet, since an earlier version noted nothing, it is the one
    that version used: its guess, from the first 200 names of the alphabet, where this clone has that branch. None where
    there is none."""
    noted = _read_used(root).get(_address(root))
    for ident in (noted, None if noted else inferred_identity(root, 200)):
        if isinstance(ident, str) and valid_identity(root, ident) and rev(root, "refs/heads/session/" + ident):
            return ident
    return None


def unlanded(root, branch, default):
    """Whether the local session branch <branch> holds a change to a session file, made since it last shared a commit with the
    default branch, that the default branch lacks -- origin's, as last fetched, where there is an origin. It lacks none it holds
    as the branch does, nor one to an appended file of which it has every entry, or task, the branch added and none it removed
    (_change_kept): so a squash and a rebase count as a merge does, whatever others have added to that file since. What cannot be
    told counts as lacking: a read that fails, a default branch this clone does not hold, a file a filter covers, any other file
    the default branch has in another version."""
    try:
        tip, onto = rev(root, "refs/heads/" + branch), _default_tip(root, default)
        if tip is None or not onto:
            return tip is not None
        was = ahead_files(root, onto, tip)
        ours, theirs = blobs(root, tip, was), blobs(root, onto, was)
        left = [p for p in was if ours[p] != theirs[p]]
        if any(merge_class(p) not in SETTLED for p in left):
            return True

        def content(sha):
            return None if sha is None else git(root, "cat-file", "blob", sha).stdout

        return bool(left) and (bool(filter_named(root, left, tip, onto)) or not all(
            _change_kept(p, content(was[p]), content(ours[p]), content(theirs[p])) for p in left))
    except NotRun:
        return True


def _default_tip(root, default):
    """The commit <default> stands at on origin, as last fetched, or here where there is no origin; None where there is none."""
    origin = git(root, "remote", "get-url", "origin", check=False)
    return default and rev(root, ("refs/remotes/origin/" if origin.returncode == 0 and text(origin) else "refs/heads/") + default)


def _own(root, branch, default):
    """Whether each commit of <branch>, here and as last fetched from origin, that <default> lacks was made or committed by this
    clone's address, merges left out. One another address made says that somebody else uses the branch too: a colleague's, which
    a run guessed before the initials were set. So too where no default branch is known, and nothing is committed at all; not so
    where a read fails."""
    onto, there = _default_tip(root, default), "refs/remotes/origin/" + branch
    if not onto:
        return True
    try:
        said = text(git(root, "log", "--no-merges", "--format=%ae%x00%ce", "refs/heads/" + branch, *([there] if rev(root, there) else []),
                        "--not", onto, "--")).splitlines()
        return all(_address(root) in line.split("\0") for line in said)
    except NotRun:
        return False


def identity(root, default=None):
    """(the identity, its rung, the one that waits): _named's, save where the initials name another branch than the one this
    clone's address used last (note_used), and that one holds what <default> lacks (unlanded) and no other address's work
    (_own). That one then stays, or its files would leave the checkout: the rung is unlanded, and the name the initials
    give waits until it has landed."""
    value, rung = _named(root)
    used = _read_used(root).get(_address(root)) if value and rung in ("env", "config") else None
    if isinstance(used, str) and used != value and valid_identity(root, used) and _own(root, "session/" + used, default) \
            and unlanded(root, "session/" + used, default):
        return used, "unlanded", value
    return value, rung, None


def _named(root):
    """branch-naming §2's first three rungs, in order; the first non-empty one decides, never the prompt. Ahead of the third,
    which guesses, the session branch in use here (used_identity)."""
    for rung, value in (("env", lambda: os.environ.get("GIT_USER_INITIALS", "")), ("config", lambda: config(root, "user.initials")),
                        ("used", lambda: used_identity(root)), ("inferred", lambda: inferred_identity(root))):
        value = value()
        if value:
            return (value if valid_identity(root, value) else None), rung
    return None, None


def refusal_path(root, branch):
    """specs-repo-git §1 rule 8's <record>: <git-common-dir>/workflows/push-refused/<branch>, the
    directory joined to <root> where git prints it relative, a / in the branch name a directory
    level; None where git names no common directory. Resolved as placed_file resolves its own, so
    no git newer than the rest of this script needs is assumed."""
    r = git(root, "rev-parse", "--git-common-dir", check=False)
    if r.returncode != 0 or not text(r):
        return None
    common = text(r) if os.path.isabs(text(r)) else os.path.join(root, text(r))
    return os.path.join(common, "workflows", "push-refused", branch)


def refusal_record(root, branch):
    """specs-repo-git §1 rule 8: the date §4 step 6 recorded when origin refused a push to this
    branch -- a file in the common git directory (refusal_path), which a hardened container's
    read-only .git/config does not stop, standing wherever it exists -- else the config key an
    older run, or a run that could not write the file, recorded; else None."""
    path = refusal_path(root, branch)
    if path is not None:
        if os.path.isfile(path):
            try:
                with open(path, encoding="utf-8") as fh:
                    return fh.read().strip() or "an earlier run"
            except (OSError, ValueError):
                return "an earlier run"
    return config(root, "branch.%s.workflowsPushRefused" % branch)


def _unlooked_folder(root):
    """Where keep_from_push's records stand, beside the push refusals (refusal_path)."""
    refusals = refusal_path(root, "")
    return refusals and os.path.join(os.path.dirname(os.path.dirname(refusals)), "not-looked-through")


def keep_from_push(root, sha):
    """The commit <sha>, one of ours that holds a file as somebody saved it past the look, and that could not be taken back, written
    down so that no push of the family takes it out, in this run or a later one, until a look over it finds nothing (unlooked).
    NotRun where that cannot be written."""
    folder = _unlooked_folder(root)
    try:
        if folder is None:
            raise OSError("git names no common directory")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, sha), "w", encoding="utf-8") as fh:
            fh.write(time.strftime("%Y-%m-%d") + "\n")
    except OSError as e:
        raise NotRun("commit %s holds a file saved past the look for secrets, and that could not be written down (%s): look at it "
                     "before a push of its branch, by hand or by a later run" % (sha[:7], e.strerror or e))


def _kept_from_push(root, tip):
    """[(commit, its record)] of keep_from_push's that <tip> holds and no branch of origin does. The record of a commit that origin
    has, or that is not here any more, is taken away."""
    folder, out = _unlooked_folder(root), []
    for sha in sorted(os.listdir(folder)) if folder and tip and os.path.isdir(folder) else ():
        at = os.path.join(folder, sha)
        if rev(root, sha) is None or text(git(root, "for-each-ref", "--count=1", "--contains", sha, "refs/remotes/origin")):
            os.unlink(at)
        elif is_ancestor(root, sha, tip):
            out.append((sha, at))
    return out


def unlooked(root, tip):
    """Why no push may take <tip> out, or None: it holds a commit that nobody has looked through (keep_from_push), and a look over
    what that commit adds finds something, or cannot be made. One that finds nothing takes the record away."""
    for sha, at in _kept_from_push(root, tip):
        adds = {p: new for p, (_, new) in both_sides(git(root, "diff-tree", "--no-commit-id", "-r", "--root", *RAW, sha)).items() if new and new[0] != "160000"}
        look = Look(root, list(adds), [rev(root, sha + "^")])
        seen = {p: look.seen(p, new[1]) for p, new in adds.items()}
        found, blind = [p for p, (kinds, _) in seen.items() if kinds], [p for p, (_, why) in seen.items() if why]
        if not found and not blind:
            os.unlink(at)
            continue
        return ("commit %s holds %s in %s, saved while git committed: take the commit off the branch, or, where it is no secret, "
                "remove the file %s" % (sha[:7], "what looks like a secret" if found else "what could not be looked through for secrets",
                                        (found or blind)[0], at))
    return None


def _pushed(root, args):
    """The commits that `git push <args>` takes out."""
    specs, it = [], iter(args[1:])
    for a in it:
        if a == "-o":
            next(it, None)
        elif not a.startswith("-"):
            specs.append(a)
    return [sha for sha in (rev(root, x.lstrip("+").partition(":")[0]) for x in specs[1:] if not x.startswith(":")) if sha]


def mode(root, default):
    on = config(root, "workflows.sessionBranch", as_bool=True) == "true"
    refused = refusal_record(root, default)
    source = "config" if on else ("refused" if refused else None)
    ident, rung, waits = identity(root, default) if source else (*_named(root), None)  # off, no run uses a session branch
    state = "off"
    if source:
        state = "on" if merge_tree_ok(root) else "unsupported"
    return {"mode": state, "source": source, "identity": ident, "identity_rung": rung,
            "branch": ("session/" + ident) if ident else None, "waiting": ("session/" + waits) if waits else None}


def ensure_attributes(root):
    """Keep exactly one marked block of ATTRIBUTES in the repository's info/attributes, other lines untouched, byte for
    byte: their line ends, text that is not UTF-8, and a line somebody adds meanwhile (_rewritten)."""
    path = text(git(root, "rev-parse", "--git-path", "info/attributes"))
    if not os.path.isabs(path):
        path = os.path.join(root, path)

    def read():
        try:
            with open(path, encoding="utf-8", errors="surrogateescape", newline="") as fh:
                return fh.read()
        except FileNotFoundError:
            return None

    def make(old):
        old = old or ""
        block = "\n".join([ATTR_BEGIN, *ATTRIBUTES, ATTR_END]) + "\n"
        if ATTR_BEGIN in old and ATTR_END in old:
            a = old.index(ATTR_BEGIN)
            b = old.index(ATTR_END) + len(ATTR_END)
            return old[:a] + block + re.sub(r"\A\r?\n", "", old[b:])
        return old + ("\n" if old and not old.endswith("\n") else "") + block

    def write(new, unchanged):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if not unchanged():
            return False
        with open(path, "w", encoding="utf-8", errors="surrogateescape", newline="") as fh:
            fh.write(new)
        return True
    _rewritten(path, read, make, write)


def merge_tree_ok(root):
    """This git can merge without a checkout and take a side (merge-tree --write-tree -X)."""
    r = git(root, "merge-tree", "-h", check=False)
    usage = (r.stdout + r.stderr).decode("utf-8", "replace")
    return "--write-tree" in usage and "-X" in usage


def overlay_paths(root, tip):
    """Every session-file path the overlay can hold: the ones git status reports, and the ones where the
    branch differs from HEAD. The second set is what catches an overlay file a run deleted: it was never
    in the index, so git status no longer reports it once it is gone."""
    paths = set(dirty_session_paths(root))
    if tip is not None:
        paths.update(p for p in nul_list(git(root, "diff", "--name-only", "-z", "--no-renames", "HEAD", tip))
                     if classify(p))
    return sorted(paths)


def placed_file(root):
    """This worktree's record of the session files the overlay put in it: path -> the blob it last
    wrote there or committed from there. Per worktree, since a second worktree of the same repository
    holds a copy of its own, or none."""
    path = text(git(root, "rev-parse", "--git-path", "session-branch-placed.json"))
    return path if os.path.isabs(path) else os.path.join(root, path)


def read_placed(root, path=None):
    try:
        with open(path or placed_file(root), encoding="utf-8") as fh:
            value = json.load(fh)
    except (OSError, ValueError):
        return {}
    return value if isinstance(value, dict) else {}


def mark(root, put=None, drop=(), clear=False):
    path = placed_file(root)
    placed = read_placed(root, path)
    new = {} if clear else dict(placed)
    new.update(put or {})
    for p in drop:
        new.pop(p, None)
    if new != placed:
        with open(path + ".tmp", "w", encoding="utf-8") as fh:
            json.dump(new, fh, sort_keys=True)
        os.replace(path + ".tmp", path)


# The one session-file shape a run deletes: cost-emission §9 relocates a pending cost file into its
# PRD's folder, then deletes it. Any other absent session file is an overlay not in place.
RUN_DELETES = re.compile(r"^dev-workflows-cost/")


def not_in_place(w, h, path, pv):
    """True where the working copy holds nothing of the run's own: it is HEAD's version, or the
    version this worktree was last given (pv) — the overlay is not in place here (a lift, a second
    worktree, a switch back, a hand removal) or another worktree moved the branch on. An absent file
    is the run's own deletion only in RUN_DELETES' shape, and only where HEAD holds it or this
    worktree held it; any other absent session file is put back."""
    if w is not None:
        return w == h or w == pv
    if RUN_DELETES.search(path):
        return h is None and pv is None
    return True


def _own_work(root, path, t, h, given):
    """Whether the working copy of <path>, or its absence, holds something that <t>, the branch tip's version, does not;
    <h> and <given>: not_in_place's."""
    w = worktree_blob(root, path)
    return w != t and not not_in_place(w, h, path, given)


def unpreserved(root, tip, look=None):
    """Overlay paths whose working copy (or its absence) holds something the branch tip does not.
    With no branch yet nothing is preserved: a deleted session file would otherwise compare equal. <look>, a _Look, notes
    each path before it is read."""
    if tip is None:
        return dirty_session_paths(root)
    placed = read_placed(root)
    paths = [p for p in overlay_paths(root, tip) if not linked(root, p)]
    if look is not None:
        look.note(paths)
    at_tip, at_head = blobs(root, tip, paths), blobs(root, rev(root, "HEAD"), paths)
    return [p for p in paths if _own_work(root, p, at_tip[p], at_head[p], placed.get(p))]


_DIR_FLAGS = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
_NOLINK = getattr(os, "O_NOFOLLOW", 0)


def _parent_fd(root, path, create):
    """A file descriptor on <path>'s folder under <root>, reached one segment at a time without
    following a symbolic link, so a working-tree file this script writes -- a session file, or a path
    the replay's undo puts back -- is never written, removed or linked through a folder that is a link
    (one an operator made, or one a tip put at that folder's path, which a checkout writes), and
    nothing outside the repository is touched. So a <path> that is not ordinary raises NotRun: "..", which is no
    link, would go up. A folder missing on the way is
    made where <create>; else None. A folder that is a link, or is no folder, raises NotRun. The caller
    closes the descriptor. Where os.open takes no dir_fd, each segment is tested with lstat instead."""
    if not ordinary(path):
        raise NotRun("%s: no path inside the repository, so nothing is written or removed there" % path)
    segs = path.split("/")[:-1]
    if os.open not in os.supports_dir_fd or not _NOLINK:
        here = root
        for seg in segs:
            here = os.path.join(here, seg)
            try:
                st = os.lstat(here)
            except FileNotFoundError:
                if not create:
                    return None
                os.mkdir(here)
                continue
            if not stat.S_ISDIR(st.st_mode):
                raise NotRun("%s: %s is %s, so nothing is written or removed through it"
                             % (path, here[len(root) + 1:], "a symbolic link" if stat.S_ISLNK(st.st_mode) else "no folder"))
        return os.open(here, _DIR_FLAGS)
    fd = os.open(root, _DIR_FLAGS)
    try:
        done = []
        for seg in segs:
            done.append(seg)
            try:
                nfd = os.open(seg, _DIR_FLAGS | _NOLINK, dir_fd=fd)
            except FileNotFoundError:
                if not create:
                    os.close(fd)
                    return None
                os.mkdir(seg, dir_fd=fd)
                nfd = os.open(seg, _DIR_FLAGS | _NOLINK, dir_fd=fd)
            except OSError as e:
                if e.errno not in (errno.ELOOP, errno.ENOTDIR):
                    raise
                # Linux gives ENOTDIR for a link to a folder under O_DIRECTORY: the kind is read, never the errno
                link = stat.S_ISLNK(os.stat(seg, dir_fd=fd, follow_symlinks=False).st_mode)
                raise NotRun("%s: %s is %s, so nothing is written or removed through it"
                             % (path, "/".join(done), "a symbolic link" if link else "no folder"))
            os.close(fd)
            fd = nfd
        return fd
    except BaseException:
        os.close(fd)
        raise


def _remove_file(root, path):
    """Remove the working copy of <path> where it stands -- a symbolic link at <path> itself is removed,
    never what it points at -- and never through a folder that is a link (_parent_fd)."""
    fd = _parent_fd(root, path, create=False)
    if fd is None:
        return
    try:
        os.unlink(path.rsplit("/", 1)[-1], dir_fd=fd) if os.unlink in os.supports_dir_fd \
            else os.unlink(os.path.join(root, path))
    except FileNotFoundError:
        pass
    finally:
        os.close(fd)
        forget()


def _write_over(fh, data):
    """<data> as all that the file open at <fh>, unbuffered, holds."""
    fh.seek(0)
    fh.truncate()
    left = memoryview(data)
    while left:
        left = left[fh.write(left):]


def _write_file(root, path, data, executable=None):
    """Write <data> as the working copy of <path>, never through a symbolic link: a folder on the path
    that is a link raises NotRun (_parent_fd), and a link at <path> itself is removed first, so the
    file written is a new one in its place. <executable> True or False sets or clears the execute bits
    where read is set, as git checks a file out; None leaves the mode the file had, or the default. Where the write fails,
    the disk full say, what the file held is written back in its place, which had room there, or a new file is removed: a
    part of it would pass for a change of the user's, and be committed."""
    fd = _parent_fd(root, path, create=True)
    try:
        name = path.rsplit("/", 1)[-1]
        dirfd = os.open in os.supports_dir_fd and _NOLINK
        target = name if dirfd else os.path.join(root, path)
        kw, new = {"dir_fd": fd} if dirfd else {}, False
        try:
            if stat.S_ISLNK(os.stat(target, follow_symlinks=False, **kw).st_mode):
                os.unlink(target, **kw)
        except FileNotFoundError:
            new = True
        wfd = os.open(target, os.O_RDWR | os.O_CREAT | _NOLINK, 0o666, **kw)
        with os.fdopen(wfd, "r+b", buffering=0) as fh:
            stood = fh.readall()
            try:
                _write_over(fh, data)
            except OSError:
                if new:
                    os.unlink(target, **kw)
                else:
                    _write_over(fh, stood)
                raise
            if executable is not None:
                bits = os.fstat(fh.fileno()).st_mode & 0o7777
                os.fchmod(fh.fileno(), bits | (bits & 0o444) >> 2 if executable else bits & ~0o111)
    finally:
        os.close(fd)
        forget()  # a configuration can include the file written


def write_from(root, commit, path, executable=None, free=None, gone=False):
    """Write <path> as <commit> holds it, its end-of-line and ident conversions applied, or remove it where the commit
    lacks it, never through a symbolic link (_write_file, _remove_file). <gone>: the caller knows that it lacks it, a folder
    of that name included, for which blob() would answer. <executable>: _write_file's. Where a filter
    driver applies to a file to write, NotRun with nothing written or removed: no filter is run. <free>, where given, is
    asked right before the write or the removal, after the calls that read what to write, and one that says no leaves the
    path alone: False, else True."""
    data = None
    if not gone and blob(root, commit, path) is not None:
        _refuse_filtered(root, path)  # before anything is written
        data = git(root, "cat-file", "--filters", "%s:%s" % (commit, path)).stdout
    if not (free is None or free()):
        return False
    if data is None:
        _remove_file(root, path)
    else:
        _write_file(root, path, data, executable)
    return True


def _restore(root, path, *how, strict=None, until=None):
    """`git restore <how> -- <path>`: a checkout of that file, a write, so a filter driver that applies to it runs. Where
    git fails, the regular file that stood at <path> is written back before NotRun is raised: git removes it before a
    required filter fails, and leaves an empty one where it cannot read the content, and either can read as a run's own
    change. That is done only over what git left (_left_by_git), since a filter can take WRITE_BACK seconds to fail: a file
    somebody saved meanwhile stays, and the message says so. The old copy goes over the other in its place, since the disk
    can be full.
    <strict>, "<commit>:<path>", is for a file a run then reads and appends to: the call has until <until>
    (_written_back), and one that left something else than the file counts as failed: git-lfs's pointer, which it hands
    back, exit 0, where it is told to download nothing; and what git stores, end-of-line conversion aside, where git or the
    filter said something, as it does where a filter that is not required fails, or where the filter would store that
    otherwise than the commit holds it, as one does that gives back in silence what it could not decrypt: recorded as the
    commit's version, such a copy with an entry after it would replace that version. Returns, where <strict>, what was
    judged to be the file, and whether a hook ran after git wrote it, by git's log; else None."""
    full = os.path.join(root, path)
    stood = _bytes_of(root, path) if os.path.isfile(full) and not os.path.islink(full) else None
    runs = stood is not None and os.stat(full).st_mode & 0o100 != 0
    got, until = None, until or time.monotonic() + WRITE_BACK
    try:
        if strict is None:
            git(root, "restore", *how, "--", ":(literal)" + path)
            return None
        why, said, r = _written_back(root, until, *how, "--", ":(literal)" + path)
        if why:
            raise _refused(r, "git restore: ", said=why) if r else NotRun("git restore: " + why)
        got = _bytes_of(root, path)
        if _LFS_POINTER.match(got):
            raise NotRun("git-lfs left its pointer in place of the file, whose content it did not download")
        if got and got == git(root, "cat-file", "--filters", strict).stdout:  # inert: every conversion but the filter's
            if said:
                raise NotRun("the filter that applies to it failed, and git left what it stores in place of the file")
            if _filter_stores(root, path) != blob(root, *strict.split(":", 1)):  # store_blob's answer can be the index's
                raise NotRun("the filter that applies to it gave back what git stores, and would store that otherwise")
        return got, bool(r.ran and r.ran.hooks)
    except NotRun as e:
        look = _Look(root)
        look.note([path])
        now = _bytes_of(root, path) if os.path.isfile(full) and not os.path.islink(full) else None
        if now == stood:
            raise
        commit = next((x[len("--source="):] for x in how if x.startswith("--source=")), "")
        gits = look.missing(path) or now is not None and (now == got or _left_by_git(root, commit, path, now, until))
        if gits and look.free(path, stood is not None):
            if stood is None:
                _remove_file(root, path)
            else:
                _write_file(root, path, stood, runs)
            raise
        raise _within("", e, "; %s was changed meanwhile, and is left as it stands" % path) from None


def _smudged(root, sha, path, until):
    """The bytes a checkout writes for <path> of the blob <sha>, the filter that applies to it run, or None where git or that
    filter fails or is not done in time: WRITE_BACK seconds after <until>, by which the write itself had to be done, so that
    all a step writes back, and all that is asked of it here, is over within twice WRITE_BACK. They are held in memory and go
    through no file, since the disk can be full. Nothing is fetched, and no other program the configuration names runs."""
    left, args = until + WRITE_BACK - time.monotonic(), ("cat-file", "--filters", "--path=" + path, sha)
    if left <= 0:
        return None
    read = _inert(root)
    r = _bounded(git_read.argv(read, *args), _with_filters(read.env), left, args)
    return r.stdout if r.returncode == 0 else None


def _left_by_git(root, commit, path, data, until):
    """Whether <data>, what stands at <path> after a git restore of <commit>'s version, the index's where that is empty, that
    did not go through, is git's: nothing at all, or that version up to where git stopped, on a full disk say; all of it,
    where a post-checkout hook failed after it. Where a filter driver applies to the file, the filter is run once more to
    tell (_smudged, <until> its), and where that tells nothing the file is taken for somebody's."""
    if not data:
        return True
    try:
        if git(root, "cat-file", "--filters", "%s:%s" % (commit, path)).stdout.startswith(data):
            return True
        whole = _smudged(root, blob(root, commit, path), path, until) if filtered_paths(root, [path]) else None
        return whole is not None and whole.startswith(data)
    except NotRun:
        return False


def write_through(root, commit, path, strict=True, until=None, free=None):
    """Write <path> as <commit>, or a tree, holds it where a filter driver applies to it, that driver run (_restore), and
    record what was written, so that a later read knows the copy without the filter. Where a hook ran after git wrote the
    file, which can take its time, somebody can have saved it by then: it is recorded only where the filter, run once more,
    gives the same (_smudged), and else reads as a file no read can tell, as one does that such a hook changes. From the
    index where that holds the
    same version: git then records the file as looked at, which a restore from a commit does not. NotRun, the regular file
    that stood there still there, where the filter fails, where a partial clone lacks the content, which nothing here
    fetches, and where a folder on <path> is a symbolic link. <strict>: _restore's, save for a landing's lift, which takes
    what git writes, as before a run a checkout did, and records nothing. <free>: write_from's, and so is what this returns."""
    _refuse_folder_link(root, path)
    want, full = blob(root, commit, path), os.path.join(root, path)
    git(root, "cat-file", "-s", want)
    held = nul_list(git(root, "ls-files", "-s", "-z", "--", ":(literal)" + path))
    same = [entry.split()[1:3] for entry in held] == [[want, "0"]]
    made, until = _made_with(root, path), until or time.monotonic() + WRITE_BACK
    if free is not None and not free():
        return False
    if same and os.path.isfile(full):
        # A git that compares times by whole seconds leaves alone a copy that passes for the index's by them: two seconds
        # back, it is written (_undo_partial's restore meets the same).
        st = os.lstat(full)
        os.utime(full, ns=(st.st_atime_ns, st.st_mtime_ns - 2 * 10 ** 9), follow_symlinks=False)
    wrote = _restore(root, path, *([] if same else ["--source=" + commit]), "--worktree", "--ignore-skip-worktree-bits",
                     strict="%s:%s" % (commit, path) if strict else None, until=until)
    if strict and not same:
        data, hooked = wrote  # what was judged, not what stands by now
        if not hooked or _smudged(root, want, path, until) == data:
            _known(root, path, want, data, made)
    return True


SETTLED = ("block", "lines")  # the classes settle() merges; any other is one side's version whole


def union_lines(root, path, base, ours, theirs):
    """git's union of a one-task-per-line file (follow-ups.md) from three versions, ours' lines first.
    Each line is one whole task, so union cannot fuse two; base None is an empty base. None (refuse)
    where the non-empty versions are not all in one line-ending form (_forms_differ): union matches
    lines byte for byte, so every task in \\r\\n would stand beside its copy in \\n. A version whose
    last line has no line ending is given one first, in its own form (_line_ending): git's merge-file
    matches such a line with neither its \\n nor its \\r\\n copy, and would keep it twice."""
    if _forms_differ(base, ours, theirs):
        return None
    with tempfile.TemporaryDirectory() as td:
        names = []
        for name, data in (("ours", ours), ("base", base or b""), ("theirs", theirs)):
            if data and not data.endswith(b"\n"):
                data += _line_ending(data, last=True)
            names.append(os.path.join(td, name))
            with open(names[-1], "wb") as fh:
                fh.write(data)
        r = git(root, "merge-file", "-p", "--union", *names, check=False)
        if r.returncode < 0 or r.returncode > 127:
            raise _refused(r, "merge-file %s: " % path)
        return r.stdout


def _task_lines(data):
    """The lines of <data>, each without its line ending, a \\r before the \\n counted as part of it."""
    lines = data.split(b"\n") if data else []
    if lines and not lines[-1]:
        lines.pop()  # the end of the last line, not a line of its own
    return [line[:-1] if line.endswith(b"\r") else line for line in lines]


def keep_branch_only_lines(root, path, head, given, working):
    """keep_branch_only for follow-ups.md: a working copy that commit takes as it is, where the branch
    still holds the version this worktree was last given (<given>), with every line of <given> that
    neither <working> nor HEAD's version (<head>, None where HEAD lacks the file) holds brought back
    by git's union of <given> and <working> over <head> (union_lines), so a HEAD line the copy dropped
    stays dropped. Lines are compared with their line endings taken as \\n, so a copy an editor saved
    in CRLF over LF blobs (core.autocrlf=input smudges nothing) misses nothing. <working> unchanged
    where nothing is missing; None (refuse) where something is, and the non-empty versions are not
    all in one line-ending form, as union_lines refuses."""
    held = set(_task_lines(working)) | set(_task_lines(head))
    if all(line in held for line in _task_lines(given)):
        return working
    return union_lines(root, path, head, given, working)


def settle(root, path, base, ours, theirs):
    """A session file both sides changed, settled from three versions by its class: a block-shaped
    file as a set of entries (entry_set_merge), follow-ups.md by git's union (union_lines). None
    (refuse) where either refuses (the entry-set rule, or versions in two line-ending forms), where
    ours or theirs lacks the file, or for any other class. base is None where neither side's history
    holds it."""
    if ours is None or theirs is None:
        return None
    cls = merge_class(path)
    if cls == "block":
        return entry_set_merge(base, ours, theirs)
    if cls == "lines":
        return union_lines(root, path, base, ours, theirs)
    return None


def worktree_form(root, commit, path):
    """<path> as <commit> holds it, its end-of-line and ident conversions applied as a checkout would, or None where
    the commit lacks it. NotRun where a filter driver applies to it: no filter is run."""
    if blob(root, commit, path) is None:
        return None
    _refuse_filtered(root, path)
    return git(root, "cat-file", "--filters", "%s:%s" % (commit, path)).stdout


def rewrite_copy(root, path, make):
    """The working copy of <path>, a regular file, written over with <make>(its bytes), by _rewritten's rule: what <make>
    gave last, None where it gave none or no such file stands there. NotRun where a folder on <path> is a symbolic link."""
    full = os.path.join(root, path)

    def read():
        _refuse_folder_link(root, path)
        return _bytes_of(root, path) if os.path.isfile(full) and not os.path.islink(full) else None

    def write(new, unchanged):
        if not unchanged():
            return False
        _write_file(root, path, new)
        return True
    return _rewritten(path, read, lambda had: None if had is None else make(had), write)


LOOK_SECONDS = 60  # for all the files of one Look; published_text.py gives one text 20 of its own at most
LOOKED = {}  # what the looks of this call came to (Look), path by path, for the lines that say it (specs-git.py's looked_lines)
_NET = []


def _published_text():
    """published_text.py, the copy beside this script, as a module, loaded at the first look."""
    if not _NET:
        spec = importlib.util.spec_from_file_location("published_text", os.path.join(HERE, "published_text.py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _NET.append(module)
    return _NET[0]


def _as_held(line):
    """A line as a Look compares one: neither its indent nor its line end nor a comma behind it makes it a new one."""
    return line.strip().rstrip(",")


# In a file of JSON a line break inside a text is written as two signs, whose second reads as a letter of the word behind it. The
# look has a sign there that no file of JSON holds and that a rule reads as a blank.
_JSON_BREAKS = {"\\n": "\x1e", "\\r": "\x1d", "\\t": "\x1f"}


# What a run writes in the place of a secret it left out itself (feedback-emission §1.1). The look would take one behind a name for
# the secret, so it sees a stand-in of a form it passes, `<SECRET-1>`, which is turned back. Never the mark of a host or of a mail
# address: a password in an address is known by the host behind it, and `[HOST-1]` reads as one where `<HOST-1>` does not.
_LEFT_OUT = re.compile(r"\[(SECRET-[0-9]+)\]")


def _less_json(path, was, now):
    """Whether <now>, what a look has made of <was>, a file of JSON by its name <path>, reads as less JSON than that did: the whole
    of a .json or a .sarif, and each line of a .jsonl, of which a run or a killed program can have left one that is broken already."""
    def reads(text):
        out = []
        for part in text.split("\n") if path.endswith(".jsonl") else [text]:
            try:
                json.loads(part)
                out.append(True)
            except ValueError:
                out.append(False)
        return out
    then, since = reads(was), reads(now)
    return len(then) != len(since) or any(a and not b for a, b in zip(then, since))


_ENTRIES = re.compile(r"(?m)^(?=## \d{4}-\d{2}-\d{2})")  # where an entry of an appended file begins (ENTRY_HEAD)


def _added(one, two):
    return {k: one.get(k, 0) + two.get(k, 0) for k in {**one, **two}}


def take_out_new(net, text, held, as_json=False):
    """(<text> without what looks like a password or a token on a line that is not among <held>, lines as _as_held gives them,
    {kind: how many}), by <net>, published_text.py. Every line of <held> stays as it is, whatever it holds: a commit has it
    already. The look sees a line of ours in its place, so that nothing can be read out of it, save that its name for a secret
    still stands before a value on the next line. A private key goes whole where one line of its body is new, since the first
    line of every key reads the same. net.CouldNotLook where the look was not made."""
    given, own = text, next(x for x in ("", "A-", "THE-", "ONE-" * 9) if "<%sSECRET-" % x not in text)
    text = _LEFT_OUT.sub(r"<%s\1>" % own, text)
    if text != given:
        held = {_LEFT_OUT.sub(r"<%s\1>" % own, x) for x in held}
    if as_json and not any(c in text for c in _JSON_BREAKS.values()):
        text, held = (re.sub(r"\\.", lambda m: _JSON_BREAKS.get(m[0], m[0]), x) for x in (text, "\n".join(held)))
        held = set(held.split("\n"))
    else:
        as_json = False
    lines = text.split("\n")
    old = [_as_held(x) in held for x in lines]
    if all(o or not x.strip() for x, o in zip(lines, old)):
        return given, {}
    keys = []
    net._key_blocks(text, keys, time.monotonic() + net.SECONDS)
    for a, b, _kind in keys:
        first, last = text.count("\n", 0, a), text.count("\n", 0, b)
        if not all(old[i] for i in range(first, last + 1) if lines[i].strip() and "PRIVATE KEY" not in lines[i] or first == last):
            old[first:last + 1] = [False] * (last + 1 - first)
    sign = next(c for c in map(chr, range(0xE000, 0xF8FF)) if c not in text)
    seen, stands, i = [], [], 0
    while i < len(lines):
        if not (old[i] and lines[i].strip()):
            seen.append(lines[i])
            i += 1
            continue
        end = i
        while end < len(lines) and old[end] and lines[end].strip():
            end += 1
        # A long run of them reads as eight, more than the look passes over on its way from a key's first line to its body.
        for k in range(i, min(end, i + 8)):
            stands.append("\n".join(lines[k:end if k == i + 7 else k + 1]))
            names = net._NAME_ENDS_LINE.search(lines[end - 1][-120:]) if k == min(end, i + 8) - 1 else None
            seen.append("%s%d%s%s" % (sign, len(stands) - 1, sign, " password:" if names else ""))
        i = end
    parts, found, until = [], {}, time.monotonic() + net.SECONDS
    for part in _ENTRIES.split("\n".join(seen)):  # a key that is cut off goes on to the last line that can be one: never past its entry
        if time.monotonic() > until:
            raise net.CouldNotLook("it took longer than %d s" % net.SECONDS)
        part, got = net.take_out(part)
        parts.append(part)
        found = _added(found, got)
    new = "".join(parts)
    if not found:
        return given, {}
    ours, order, out = re.compile("%s([0-9]+)%s(?: password:)?" % (sign, sign)), [], []
    for line in new.split("\n"):
        m = ours.fullmatch(line)
        order += [int(m[1])] if m else []
        out.append(stands[int(m[1])] if m else line)
    if order != list(range(len(stands))):  # never a line of somebody's lost, whatever a rule comes to
        raise net.CouldNotLook("a line that stood there before was not found again")
    new = "\n".join(out)
    if as_json:
        for pair, one in _JSON_BREAKS.items():
            new = new.replace(one, pair)
    return re.sub("<%s(SECRET-[0-9]+)>" % own, r"[\1]", new), found


_JSON_TEXT = r'"(?:[^"\\]|\\.)*"'
_JSON_TEXTS, _JSON_PAIR = re.compile(_JSON_TEXT), re.compile(r"(%s)(\s*:\s*)(%s)" % (_JSON_TEXT, _JSON_TEXT))


def _take_out_of_json(net, text, held, found):
    """take_out_new's answer for a file of JSON whose quotes or brackets its look over whole lines would take along, as with a key
    that is cut off, which goes to the end of its line, or a value behind an escaped quote: each text of a new line is looked
    through as what it says, and written as JSON again where something goes; then each behind its name. <found> is that look's
    own, given back where this one finds nothing."""
    mine, until = {}, time.monotonic() + net.SECONDS

    def looked(said):
        if time.monotonic() > until:
            raise net.CouldNotLook("it took longer than %d s" % net.SECONDS)
        new, got = net.take_out(said)
        mine.update(_added(mine, got))
        return new if got else None

    def one(m):
        try:
            new = looked(json.loads(m[0], strict=False))
        except ValueError:  # no text of JSON after all, in a line that is none
            new = None
        return m[0] if new is None else json.dumps(new, ensure_ascii=m[0].isascii())

    def pair(m):
        name, value = (json.loads(m[i], strict=False).replace("\n", " ").replace('"', "'") for i in (1, 3))
        new = looked('%s: "%s"' % (name, value))
        return m[0] if new is None else m[1] + m[2] + json.dumps(new[len(name) + 3:-1], ensure_ascii=m[3].isascii())
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if _as_held(line) not in held:
            lines[i] = _JSON_PAIR.sub(pair, _JSON_TEXTS.sub(one, line))
    return "\n".join(lines), mine or found


_NO_TEXT = re.compile(rb"[\x00-\x07\x0e-\x1a\x1c-\x1f\x7f]")


def _is_text(data):
    """Whether <data> is text, whatever its encoding: no picture, archive or UTF-16 file, in whose bytes a rule finds what is none
    and a mark would destroy the file."""
    if b"\0" in data:
        return False
    try:
        data.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return _NO_TEXT.search(data) is None


_RUNS = re.compile(rb"[\x20-\x7e\t]{8,}")


def _words_of(data):
    """(the text of <data>, whether that is all of it as it stands). Of a file that is no text, as a picture, an archive or one in
    UTF-16: the text it is without its NUL bytes, or else each run of eight printable signs or more, a line each. A rule reads
    noise as a secret in a picture's other bytes; in these runs 1 of 1,500 pictures, fonts and archives held a find."""
    if _is_text(data):
        return data.decode("utf-8", "surrogateescape"), True
    bare = data.replace(b"\0", b"")
    return (bare if _is_text(bare) else b"\n".join(_RUNS.findall(bare))).decode("utf-8", "surrogateescape"), False


def _looked_at(root, commit):
    """<commit>, or the one before the first of keep_from_push's that it holds: what such a commit adds is no old line yet."""
    kept = _kept_from_push(root, commit)
    while kept:
        commit = rev(root, kept[0][0] + "^")
        kept = _kept_from_push(root, commit)
    return commit


class Look:
    """specs-repo-git §2.1 step 3's look over the session files one commit takes, <paths>, whichever way it is made. It asks
    nothing. A line stays that <commits>, the versions the commit builds on, or <had>, {path: a blob the file was made from}, hold
    at that path, and in a file none of them has, one that a file held which the commit removes, as where a folder was renamed
    (_as_held says what makes two lines one).
    **What is committed is what was looked at**: through() takes what looks like a password or a token out of the working tree, in
    its place, and stored() gives a caller the blob it commits only once a look has passed that very blob, whatever somebody has
    saved between the two.
    **What was found stays found until a look through the whole file has been made**: in the version somebody has saved over
    since, in an earlier look of this call, and where a step behind the find fails. A file in which something is held is no part
    of the commit. One that could not be looked through, and in which nothing was ever found, is committed as it stands, since a
    look that fails is no reason not to commit.
    What the looks came to goes into LOOKED, for the lines that say it, by path: out, {kind: how many} of what was taken out;
    held, the same of what is known to stand in the file and could not be taken out; and why it could not, or why the file was
    not looked through."""

    def __init__(self, root, paths, commits, had=None):
        self.root, self.paths, self.had, self.net, self.at = root, list(paths), had or {}, None, []
        self.passed, self.moved, self.until, self.filtered = {}, None, time.monotonic() + LOOK_SECONDS, set()
        try:
            commits = [c for c in dict.fromkeys(_looked_at(root, c) for c in commits) if c]
            self.filtered = set(filtered_paths(root, self.paths))
            self.at = [blobs(root, c, self.paths) for c in commits] if self.paths else []
            self.net = _published_text()
        except _Signalled:
            raise
        except Exception:  # its own words can quote what was read
            pass

    def _files(self, paths):
        return [p for p in paths if os.path.isfile(os.path.join(self.root, p)) and not linked(self.root, p)]

    def _held(self, *ps):
        """The lines the versions hold of <ps>, as _as_held gives them; a blob of <had> that git holds no more has none."""
        shas = {by[p] for by in self.at for p in ps if by.get(p)}
        shas = [(sha, True) for sha in shas] + [(sha, False) for sha in {self.had.get(p) for p in ps} - shas if sha]
        return {_as_held(x) for sha, must in shas for x in _words_of(git(self.root, "cat-file", "blob", sha, check=must).stdout)[0].split("\n")}

    def _stays(self, p):
        stays = self._held(p)
        if not stays:
            if self.moved is None:
                self.moved = self._held(*set(self.paths).difference(self._files(self.paths)))
            stays = self.moved
        return stays

    def _look(self, p, over):
        """(what <over>(make) found with it in <p>, None), or (what is known to stand there, why it could not be taken out or
        looked for). make(bytes) gives them without what looks like a secret."""
        found, stage = {}, "the version it was made from could not be read"
        if self.net is None:
            return found, "the look did not run"
        if time.monotonic() > self.until:
            return found, "the look took longer than %d s" % LOOK_SECONDS
        try:
            stays = self._stays(p)
            stage = None

            def make(data):
                (was, whole), as_json = _words_of(data), p.endswith((".json", ".jsonl", ".sarif"))
                new, got = take_out_new(self.net, was, stays, as_json)
                found.clear()  # here alone, once this version is looked through; whatever fails from here on, its finds are known
                found.update(got)
                if got and not whole:
                    raise self.net.CouldNotLook("it is no text, so that a mark would break it")
                if got and as_json and _less_json(p, was, new):
                    new, more = _take_out_of_json(self.net, was, stays, got)
                    if _less_json(p, was, new) or take_out_new(self.net, new, stays, True)[1]:
                        raise self.net.CouldNotLook("without it the file would be no JSON any more")
                    found.clear()
                    found.update(more)
                return new.encode("utf-8", "surrogateescape") if got else data
            over(make)
            return found, None
        except self.net.CouldNotLook as e:  # whose words name no part of the text
            return found, str(e)
        except KeptOn:
            return found, "something else was writing it"
        except _Signalled:
            raise
        except Exception as e:
            return found, stage or "it could not be %s: %s" % ("written" if found else "read", getattr(e, "strerror", None) or type(e).__name__)

    def _note(self, p, out, found, why):
        """<p>'s entry in LOOKED: <out> taken out of it, and <found> standing in it, which is held where there is a <why>; whether
        something is held in it, and then that alone is said of it, since somebody can have saved over the marks."""
        before = LOOKED.pop(p, {})
        held = (found or before.get("held")) if why else None
        now = {"out": {} if held else _added(before.get("out", {}), out), "held": held, "why": why}
        now = {k: v for k, v in now.items() if v}
        if now:
            LOOKED[p] = now
        return "held" in now

    def through(self, paths=None, alone=False):
        """Each file of <paths>, the commit's where none are given, looked through and written over without what was found, by
        rewrite_copy, so that what somebody saves meanwhile is not lost and the file's mode stays; those of them in which
        something is held, for the caller to leave out. One a filter driver applies to waits for stored(), since no read here
        gives its own form of it; <alone>, no such call follows, and it was not looked through. It raises for a signal alone."""
        kept = []
        for p in self._files(self.paths if paths is None else paths):
            if p in self.filtered:
                if alone:
                    self._note(p, {}, {}, "a filter driver applies to it")
                continue

            def over(make):
                if p.endswith((".patch", ".diff")):  # one with a mark in it applies no more, and here can stand the only copy
                    data = _bytes_of(self.root, p)
                    if make(data) != data:
                        raise self.net.CouldNotLook("a patch applies no more once something is taken out of it")
                else:
                    data = rewrite_copy(self.root, p, make)
                self.passed[p] = data
            found, why = self._look(p, over)
            if self._note(p, {} if why else found, found, why):
                kept.append(p)
        return kept

    def seen(self, p, sha):
        """_look's answer over the blob <sha>, stored for <p>."""
        read = []

        def over(make):
            read.append(git(self.root, "cat-file", "blob", sha).stdout)
            make(read[0])
        found, why = self._look(p, over)
        if found:
            why = why or ("a filter driver applies to it" if p in self.filtered else "something else was writing it")
        elif not why and p in self.filtered and _LFS_POINTER.match(read[0]):
            why = "git-lfs keeps what it holds"
        return found, why

    def passes(self, p, sha):
        """Whether the blob <sha>, stored for <p>, is what a look has passed: the bytes through() left, or, where they are others --
        saved since, there only now, or made by git or a filter driver of what the working tree holds -- ones in which a look
        finds nothing, or that none can look through and in which nothing is held."""
        if self.passed.get(p) is not None and blob_id(self.passed[p], len(sha)) == sha:
            return True
        found, why = self.seen(p, sha)
        return not self._note(p, {}, found, why)

    def stored(self, paths, store):
        """{path: the blob of it that goes into the commit, None for a file that is gone}, for each of <paths> of which <store>(some
        paths), which gives such a map of the working copies it stores, came to a blob that passes(). Where one does not, the file
        is looked through and stored again, TRIES times in all. A path that is not among them is held, and no part of the commit."""
        out, left = {}, list(paths)
        for more in range(TRIES - 1, -1, -1):
            got = store(left) if left else {}
            out.update((p, sha) for p, sha in got.items() if sha is None or self.passes(p, sha))
            left = [p for p in got if p not in out and p not in self.filtered]
            if more:
                back = self.through(left)
                left = [p for p in left if p not in back]
        return out


def blob_id(data, size):
    """The object id git gives a blob of <data>, in the format whose ids have <size> digits."""
    return (hashlib.sha1 if size == 40 else hashlib.sha256)(b"blob %d\0" % len(data) + data).hexdigest()


def settle_copy(root, path, tip, theirs):
    """<theirs>, the bytes of <path>'s working copy, settled with <tip>'s version (settle(), the tip's side first, its
    entries being the older), so an entry only the branch holds survives a working copy that lacks it
    (a lift nobody put back, another worktree's commit). All three in working-tree form, as the working
    copy is, so their line endings agree wherever the checkout gives the file its line endings. The
    base is the version at merge-base HEAD <tip>, not HEAD's: HEAD can hold what the branch never had
    (a stranded commit), and the tip would then read as deleting it. None where settle() refuses (an
    entry edited or removed, the headers differing, or line endings that differ, as a copy saved in
    CRLF over LF blobs under core.autocrlf=input does), or where the tip lacks the
    file: the caller leaves the working copy as it is. NotRun where a filter driver applies to <path> (worktree_form),
    so a caller tests that first."""
    if merge_class(path) not in SETTLED:
        return None
    r = git(root, "merge-base", "HEAD", tip, check=False)
    base = worktree_form(root, text(r), path) if r.returncode == 0 and text(r) else None
    return settle(root, path, base, worktree_form(root, tip, path), theirs)


def ahead_files(root, default_ref, head="HEAD"):
    """{path: its blob where <head> left <default-ref>, None where it was not there}: each session file that commits of <head>
    which <default-ref> lacks changed -- one origin refused, one nobody pushed, one of a deliverable's branch, one of a session
    branch (unlanded)."""
    head = rev(root, head)
    r = git(root, "merge-base", head or "HEAD", default_ref, check=False)
    base = text(r) if r.returncode == 0 and text(r) else None
    if head is None or head == base:
        return {}
    return blobs(root, base, [p for p in nul_list(git(root, "diff", "--name-only", "-z", "--no-renames", base, head) if base else
                                                  git(root, "ls-tree", "-r", "--name-only", "-z", head)) if classify(p)])


def _change_kept(path, base, ahead, held):
    """Whether <held>, a version of the block-shaped file or follow-ups.md <path>, has what <ahead> changed against <base>,
    each the bytes of a version, None where there is none: every entry, or task line, <ahead> added, none it removed, each
    as often as it stands in a version; and a block-shaped file's header where <ahead> changed that."""
    def parts(data):
        if merge_class(path) == "lines":
            return b"", collections.Counter(_task_lines(data))
        head, entries = split_entries((data or b"").replace(b"\r\n", b"\n"))
        return entry_key(head), collections.Counter(entry_key(e) for e in entries)
    (head_b, was), (head_a, now), (head_h, has) = parts(base), parts(ahead), parts(held)
    same = base is not None and head_a == head_b
    return ((same or head_h == head_a) and all(has[e] >= now[e] for e in now - was)
            and all(has[e] <= now[e] for e in was - now))


def ahead_unheld(root, tip, default_ref):
    """Of the files of ahead_files, sorted, those whose change <tip>, the session branch, cannot be shown to hold: held is
    one <tip> has as HEAD has it, and an appended one of which <tip> has every entry, or task, HEAD's commits added, and
    none they removed (_change_kept). What the branch had before, or made of it since, is not asked, and a read that fails shows nothing:
    what drops those commits asks this first, and where it is not shown the line says so."""
    files = ahead_files(root, default_ref)
    at_head, at_tip = blobs(root, rev(root, "HEAD"), files), blobs(root, tip, files)
    left = [p for p in files if at_head[p] != at_tip[p]]
    named = filter_named(root, left, tip, "HEAD") if left else set()
    commits = text(git(root, "rev-list", "HEAD", "--not", default_ref)).split() if left else []

    def content(sha):
        return None if sha is None else git(root, "cat-file", "blob", sha).stdout

    def held(p):
        try:
            return (at_head[p] is not None and at_tip[p] is not None and p not in named and merge_class(p) in SETTLED
                    # against each version those commits passed through: one can take away what one before it added
                    and all(_change_kept(p, content(v), content(at_head[p]), content(at_tip[p]))
                            for v in {files[p], *(blob(root, c, p) for c in commits)} - {at_head[p]}))
        except NotRun:
            return False
    return sorted(p for p in left if not held(p))


def tree_with(root, tree, entries):
    """<tree> with each of <entries> ("<mode> <sha>\\t<path>", mode 0 removing the path) written over
    it, through a temporary index: the checkout's own index is never touched."""
    gitdir = text(git(root, "rev-parse", "--absolute-git-dir"))
    with tempfile.TemporaryDirectory(dir=gitdir, prefix="session-branch-") as td:
        env = {"GIT_INDEX_FILE": os.path.join(td, "index")}
        git(root, "read-tree", tree, env=env, settings=_WHOLE_INDEX)
        if entries:
            git(root, "update-index", "-z", "--index-info",
                data=("\0".join(entries) + "\0").encode("utf-8", "surrogateescape"), env=env, settings=_WHOLE_INDEX)
        # --missing-ok: the entries come from a tree git holds and from blobs just written, and a partial clone lacks
        # the sibling blobs write-tree would otherwise ask after
        return text(git(root, "write-tree", "--missing-ok", env=env, settings=_WHOLE_INDEX))


def settle_merge(root, tree, tip, c, conflicted):
    """§8.2 step 3: every block-shaped file and follow-ups.md that the merge base, <tip> and <c> each
    hold differently, settled from those three blobs by settle() and written over merge-tree's <tree>,
    whatever merge-tree wrote for it: -X ours alone keeps only this side's entries, and the marked
    block names no block-shaped file, so a repository .gitattributes picks git's driver for one. The
    merge base is the one git merge-base prints. Returns the tree, and the paths that stop this merge:
    each one settle() refuses, each one a filter covers in any of the three (filter_named), each one the branch
    changed that <c> puts through another filter (filter_crossed), and each other path merge-tree reported conflicted
    (<conflicted>)."""
    r = git(root, "merge-base", tip, c, check=False)
    mb = text(r) if r.returncode == 0 and text(r) else None

    def changed(a, b):
        out = nul_list(git(root, "diff", "--name-only", "-z", "--no-renames", a, b))
        return {p for p in out if merge_class(p) in SETTLED}

    def read(sha):
        return None if sha is None else git(root, "cat-file", "blob", sha).stdout

    settled, refused = {}, []
    both = sorted(changed(tip, c) if mb is None else changed(mb, tip) & changed(mb, c))
    named = filter_named(root, both, *filter(None, (mb, tip, c)))
    mine = [p for p in nul_list(git(root, "diff", "--name-only", "-z", "--no-renames", "--diff-filter=d", mb, tip)) if classify(p)] if mb else []
    refused += sorted(filter_crossed(root, mine, c, tip))
    for p in both:
        b0, b1, b2 = blob(root, mb, p), blob(root, tip, p), blob(root, c, p)
        if b0 in (b1, b2) or b1 == b2:
            continue  # one side's change alone, or the same change on both, which merge-tree took
        data = None if p in named else settle(root, p, read(b0), read(b1), read(b2))
        if data is None:
            refused.append(p)
        else:
            settled[p] = data
    entries = []
    if settled:
        recs = nul_list(git(root, "ls-tree", "-z", tree, "--", *settled))
        modes = {rec.split("\t", 1)[1]: rec.split(" ", 1)[0] for rec in recs}
        for p, data in sorted(settled.items()):
            if p not in modes:  # merge-tree placed it elsewhere: nothing to write it over
                refused.append(p)
                continue
            sha = text(git(root, "hash-object", "-w", "--stdin", data=data))
            entries.append("%s %s\t%s" % (modes[p], sha, p))
    refused = sorted(set(refused) | (set(conflicted) - set(settled)))
    if refused:
        return tree, refused
    return tree_with(root, tree, entries), []


def write_bytes(root, path, data):
    """Write <data> as the working copy of <path>, never through a symbolic link (_write_file)."""
    _write_file(root, path, data)


def align(root, old_tip, new_tip):
    """After the branch moved, bring each session file whose working copy still equals the old tip's
    version, or the one this worktree was last given, to the new tip's. A working copy that differs
    holds entries of its own and is left, one saved meanwhile too (_Look), as is one a filter driver applies to that
    cannot be read, or that the filter could not write: the branch has moved, so nothing here stops the run, and put_back
    says so of the last."""
    changed = [p for p in nul_list(git(root, "diff", "--name-only", "-z", "--no-renames", old_tip, new_tip))
               if classify(p)]
    placed = read_placed(root)
    filtered, until = set(filtered_paths(root, changed)), time.monotonic() + WRITE_BACK
    look, done, before, after = _Look(root), [], blobs(root, old_tip, changed), blobs(root, new_tip, changed)
    for p in changed:
        look.note([p])
        try:
            w = worktree_blob(root, p)
        except NotRun as e:
            if not (p in filtered or isinstance(e, KeptOn)):
                raise
            continue
        if w == before[p] or (w is not None and w == placed.get(p)):
            new = after[p]
            if new is not None and p in filtered:
                try:
                    if not write_through(root, new_tip, p, until=until, free=lambda: look.free(p)):
                        continue
                except NotRun:  # left as it stood: the next put_back tries it, and says why
                    continue
            else:
                if new is None:
                    mark(root, drop=[p])
                if not write_from(root, new_tip, p, free=lambda: look.free(p, new is not None), gone=new is None):
                    mark(root, put={p: placed[p]} if p in placed else None)
                    continue
            if new is not None:  # recorded as placed only once it is there
                mark(root, put={p: new})
            done.append(p)
    return done


def commit_tree(root, tree, parents, message, env=None):
    """commit-tree reads no commit.gpgSign, so a user who signs their commits would push unsigned
    session commits; sign them as git commit would. The message (bytes, or str written as UTF-8) is
    passed byte for byte through -F -, never -m, which completes its last line; a caller that wants
    a final newline writes it. env carries GIT_AUTHOR_NAME, GIT_AUTHOR_EMAIL and GIT_AUTHOR_DATE where
    the commit keeps another commit's authorship (the replay); the committer is always now."""
    sign = ["-S"] if config(root, "commit.gpgSign", as_bool=True) == "true" else []
    parent_args = [x for p in parents for x in ("-p", p)]
    data = message if isinstance(message, bytes) else message.encode("utf-8", "surrogateescape")
    return text(git(root, "commit-tree", *sign, tree, *parent_args, "-F", "-", data=data, env=env))


def worktree_fields(root):
    """The lines git worktree list --porcelain prints for <root>'s repository, in git's order, read with -z. A git before
    2.36, which has no -z there, exits 129 on it, as on any switch it does not know: there, and only there, the list is asked
    for again without it and read line by line, where only a path that holds a line break reads wrong. NotRun where git
    cannot list them."""
    r = git(root, "worktree", "list", "--porcelain", "-z", check=False)
    if r.returncode == 129:
        return [x for x in git(root, "worktree", "list", "--porcelain").stdout.decode("utf-8", "surrogateescape").split("\n") if x]
    if r.returncode != 0:
        raise _refused(r, "git worktree list: ")
    return nul_list(r)


def same_folder(a, b):
    """Whether two paths name one folder, however each spells it: in another case, on a file system that takes both for
    one. False where either is gone."""
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def as_git(root, paths):
    """<paths>, which a caller, a file of its or a run's record gives, each spelled as git at <root> prints it: asked once,
    where a path comes in, so that every later comparison with a path git printed is one of two equal texts. On macOS one
    file can be named by an accent composed and decomposed. The Finder saves it decomposed, and git, where
    core.precomposeUnicode is set, as its init and clone set it there, composes the names it is given and those it finds on
    the disk, save that rev-parse and hash-object take a name as it is: <ref>:./<path> names nothing then. So git is asked,
    by check-attr, which prints each name as it took it. Anywhere else, where the two are two files, that is the name as it
    was given. A path the index holds as given, or one with files under it, stays, since git prints that one so; and so does
    one that is ASCII or no path inside the repository, and each one where git cannot be asked."""
    asked = [p for p in dict.fromkeys(paths) if root and not p.isascii() and ordinary(posixpath.normpath(p))]
    spelled = {}
    try:
        for i in range(0, len(asked), 500):
            batch = asked[i:i + 500]
            said = git(root, "check-attr", "-z", "filter", "--", *batch).stdout.decode("utf-8", "surrogateescape").split("\0")[0:-1:3]
            other = {p: q for p, q in zip(batch, said) if p != q} if len(said) == len(batch) else {}
            held = nul_list(git(root, "ls-files", "-z", "--", *[":(literal)" + posixpath.normpath(p) for p in other],
                                settings=("-c", "core.precomposeunicode=false"))) if other else []
            spelled.update((p, q) for p, q in other.items() if not any((h + "/").startswith(posixpath.normpath(p) + "/") for h in held))
    except (NotRun, OSError, ValueError):
        pass
    return [spelled.get(p, p) for p in paths]


def checked_out_at(root, branch):
    """Every worktree path that holds refs/heads/<branch> checked out, as git lists it (worktree_fields), in its order. The
    checkout at <root> holds it where one of them is the same_folder as rev-parse --show-toplevel."""
    where, want, out = None, "branch refs/heads/" + branch, []
    for field in worktree_fields(root):
        if field.startswith("worktree "):
            where = field[len("worktree "):]
        elif field == want:
            out.append(where)
    return out


def refuse_checked_out(root, branch):
    """The session branch is never stood on; moving it under a checkout would leave that checkout's
    index and files behind its HEAD. Refuse while any worktree has it checked out."""
    where = checked_out_at(root, branch)
    if where:
        raise NotRun("%s is checked out at %s; switch that checkout back to the default branch" % (branch, where[0]))


def is_ancestor(root, a, b):
    return git(root, "merge-base", "--is-ancestor", a, b, check=False).returncode == 0


def sync(root, branch, default_ref):
    """Bring <default-ref>, and the session branch's own copy on origin where one exists (pushed from
    another clone), into the session branch without a checkout: a fast-forward where the branch holds
    nothing of its own, else merge-tree -X ours with the block-shaped files and follow-ups.md settled
    from their three blobs (settle_merge); then align the overlay. A file the branch added in a folder the source
    renamed stays in it: moved along, git would report it as a conflict, and the source would never be merged
    (folders_gone says so). A source that cannot be settled so
    is not merged at all: its paths are listed in conflict, and each with that source -- <default-ref>
    or origin/<branch>, as given -- in conflicts."""
    refuse_checked_out(root, branch)
    ensure_attributes(root)
    ref = "refs/heads/" + branch
    base = rev(root, default_ref)
    if base is None:
        raise NotRun("no such ref: %s" % default_ref)
    tip = rev(root, ref)
    result = {"created": False, "merged": False, "fast_forward": False, "tip": tip, "conflict": [],
              "conflicts": [], "deferred": [], "aligned": []}
    if tip is None:
        raise NotRun("no such branch: %s" % branch)
    sources = [(default_ref, base)]
    upstream = rev(root, "refs/remotes/origin/" + branch)
    if upstream is not None:
        sources.append(("origin/" + branch, upstream))
    if all(is_ancestor(root, c, tip) for _, c in sources):
        return result
    held = unpreserved(root, tip)
    if held:
        result["deferred"] = held
        return result
    start = tip
    for name, c in sources:
        if is_ancestor(root, c, tip):
            continue
        if is_ancestor(root, tip, c):
            git(root, "update-ref", ref, c, tip)
            tip = c
            result["fast_forward"] = True
            continue
        if not merge_tree_ok(root):
            raise NotRun("this git cannot merge without a checkout (merge-tree --write-tree -X)")
        r = git(root, "merge-tree", "--write-tree", "-z", "--name-only", "--no-messages", "-X", "ours", tip, c,
                check=False, settings=("-c", "merge.directoryRenames=false"))
        out = nul_list(r)
        if r.returncode not in (0, 1) or not out:
            raise _refused(r, "merge-tree: ", fetch_note(root, ("merge-tree",), r))
        tree, refused = settle_merge(root, out[0], tip, c, out[1:] if r.returncode == 1 else [])
        if refused:  # no merge commit for this source; the next run tries again
            result["conflict"] = sorted(set(result["conflict"]) | set(refused))
            result["conflicts"] += [{"path": p, "source": name} for p in refused]
            continue
        merge = commit_tree(root, tree, [tip, c], "NOISSUE Merge %s into %s\n" % (name, branch))
        git(root, "update-ref", ref, merge, tip)
        tip = merge
        result["merged"] = True
    result["tip"] = tip
    if tip != start:
        result["aligned"] = align(root, start, tip)
    return result


def folders_gone(root, branch, default_ref):
    """{folder: the session files <branch> would add there} for each specification folder <default-ref> held once and holds
    no more, a teammate having renamed or removed it: merged, <branch> would bring it back. A folder <default-ref> never
    held is a run's own, whose pull request is open. Empty too where a read fails, since this only informs."""
    out = {}
    try:
        tip, onto = rev(root, "refs/heads/" + branch), rev(root, default_ref)
        base = git(root, "merge-base", tip or "", onto or "", check=False)
        added = [p for p in nul_list(git(root, "diff", "--name-only", "-z", "--no-renames", "--diff-filter=d", text(base), tip))
                 if classify(p)] if base.returncode == 0 else []
        held = {}
        for p in _directories_gone(root, tip, onto, added):
            parts = p.split("/")
            for d in ("/".join(parts[:i]) for i in range(2, len(parts))):
                if d not in held:
                    held[d] = ("there" if text(git(root, "ls-tree", onto, "--", d)) else
                               "gone" if text(git(root, "log", "-1", "--format=%H", onto, "--", ":(top,literal)" + d)) else "never")
                if held[d] != "there":
                    break
            if held[d] == "gone":
                out.setdefault(d, []).append(p)
    except NotRun:
        return {}
    return out


def create_at(root, branch, default_ref):
    """A new session branch starts where the checkout's files come from: merge-base HEAD <default-ref>."""
    r = git(root, "merge-base", "HEAD", default_ref, check=False)
    start = text(r) if r.returncode == 0 and text(r) else rev(root, default_ref)
    if start is None:
        raise NotRun("no commit to start %s from" % branch)
    git(root, "update-ref", "refs/heads/" + branch, start, ZERO)
    return start


def push_scope(root, head, base, paths=None):
    """specs-repo-git §4 step 5's push-scope test over the commits <head> holds and <base> lacks
    (rev-list --reverse <head> --not <base>, oldest first): each must have exactly one parent -- a
    merge fails, and so does a root commit -- and touch session files only, at least one. Returns
    that list and the first commit that fails, or None where none does. Where a set <paths> is given,
    the files of the commits that pass are added to it."""
    commits = text(git(root, "rev-list", "--reverse", head, "--not", base)).split()
    for c in commits:
        if len(text(git(root, "rev-list", "--parents", "-n", "1", c)).split()) != 2:
            return commits, c
        files = nul_list(git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", "-z", "--root", "--no-renames", c))
        if not files or not all(classify(f) for f in files):
            return commits, c
        if paths is not None:
            paths.update(files)
    return commits, None


def ahead_paths(root, default_ref):
    """The files of the commits HEAD holds and <default-ref> lacks, where every one of them passes
    push_scope (specs-repo-git §4 step 5's push-scope test)."""
    paths = set()
    commits, failed = push_scope(root, "HEAD", default_ref, paths)
    if failed:
        return [], commits, True
    return sorted(paths), commits, False


def _ours_to_take(root, tip, path, w, t, h, was, placed):
    """Whether commit takes the working copy <w> of <path>, a file commits of HEAD's changed that <default-ref> lacks, onto
    <tip>: <t>, <h> and <was> are the tip's version, HEAD's and the one HEAD's commits started from. A copy that is gone is
    a removal only where HEAD's commits made it and the tip has that file as they found it, or where it is a pending cost
    file, which a run moves (RUN_DELETES). HEAD's own copy of one is not taken a second time once the branch has had it
    and has it no more; nor does HEAD's version of a file overwritten whole replace one of the tip's own, unless this
    worktree's record says that the copy was made from that."""
    if w is None:
        return t in (None, was) if h is None else RUN_DELETES.search(path) is not None
    if w != h:
        return True
    if t is None and RUN_DELETES.search(path):
        return not text(git(root, "log", "-1", "--format=%H", tip, "--", ":(top,literal)" + path))
    return t in (None, was) or merge_class(path) != "whole" or placed.get(path) == t


def commit(root, branch, default_ref, message, include_ahead=False):
    """Commit every dirty session file onto <branch> through a temporary index, then merge
    <default-ref> in and align the overlay. Never touches the checkout, the index or HEAD.
    A block-shaped working copy, or follow-ups.md, that differs from the tip's version is committed
    as it is where the tip still holds the version this worktree was last given (its record, else
    HEAD's), so a hand edit goes through -- a block-shaped one with every entry of that version that
    neither it nor HEAD's version holds put back after it (keep_branch_only), follow-ups.md, where a
    line of that version is missing from both it and HEAD's, united with that version over HEAD's
    (keep_branch_only_lines), so a line only the session branch held returns while a HEAD line the
    copy dropped stays dropped; where the tip holds another version, the working copy is first
    settled with it (settle_copy). Either is written back, or, where it refuses, the file is left out
    of the commit and as it is in the working tree, and listed in unsettled. A file the tip has no
    version of, any other shape, and a deletion are committed as they are. A copy a filter driver applies
    to is stored through it before anything else is done (store_blob); one whose attributes name a filter is
    never settled: it goes as it is where nothing of the tip's version can be lost by it, else it is in unsettled
    and in filtered. A file that something else is writing as this runs -- saved each time it is to be written (_rewritten),
    saved or gone as git or a filter reads it, or gone since it was judged, as an editor's own save has it for a moment -- is
    in unsettled and in busy, and is no removal;
    the others are committed. With <include_ahead>, the files of the commits HEAD holds and <default-ref> lacks go too, where each
    of those is one of session files alone: as the working copy has them, unless the tip has a version of its own that
    copy was not made from (_ours_to_take). ahead lists those commits, oldest first, where the branch, as it stands when
    this returns, can be shown to hold every change of theirs (ahead_unheld); else it is empty, since what drops them could
    drop the only copy, and stays holds them, and the files no other list here names. NotRun where <default-ref>'s
    attributes put a file through a filter this checkout's do not name (filter_crossed), and where the filter
    they name is not defined here (refuse_undefined)."""
    refuse_checked_out(root, branch)
    ensure_attributes(root)
    ref = "refs/heads/" + branch
    created = False
    tip = rev(root, ref)
    # what a filter must store is stored first: where it cannot be, no branch is made yet and no file written
    dirty = dirty_session_paths(root)
    extra, ahead, not_session = ahead_paths(root, default_ref) if include_ahead else ([], [], [])
    files = [p for p in sorted(set(dirty) | set(extra)) if os.path.isfile(os.path.join(root, p))]
    # Judged by <default-ref>, which the branch follows: its own attributes can be older than either.
    crossed = filter_crossed(root, files, default_ref, None)
    if crossed:
        raise NotRun("%s: %s puts it through a filter that this checkout's attributes do not name, so it would be stored "
                     "without it; bring the checkout up to date first" % (min(crossed), default_ref))
    refuse_undefined(root, files)
    stored, busy = filtered_paths(root, dirty), []
    for p in stored:
        try:
            store_blob(root, p)
        except (KeptOn, FileNotFoundError):
            busy.append(p)
    if tip is None:
        tip = create_at(root, branch, default_ref)
        created = True
    was = ahead_files(root, default_ref) if extra else {}
    paths = sorted({*overlay_paths(root, tip), *extra})
    placed = read_placed(root)
    judged, links, at_tip, at_head = {}, [p for p in paths if linked(root, p)], blobs(root, tip, paths), blobs(root, rev(root, "HEAD"), paths)
    for p in paths:
        if p in links or p in busy:
            continue
        try:
            w, t, h = worktree_blob(root, p), at_tip[p], at_head[p]
        except (KeptOn, Filtered, FileNotFoundError) as e:
            if isinstance(e, Filtered) and p not in stored:  # nobody has saved it since: no read here can tell it
                raise
            busy.append(p)
            continue
        if (_ours_to_take(root, tip, p, w, t, h, was.get(p), placed) if p in extra else
                w != t and not not_in_place(w, h, p, placed.get(p))):
            judged[p] = w
    look = Look(root, list(judged), [tip, rev(root, "HEAD"), rev(root, default_ref)], placed)
    back = look.through()
    judged = {p: w for p, w in judged.items() if p not in back}
    paths = list(judged)
    added, dropped, unsettled, through = {}, [], list(busy), []
    committed, changed = None, []
    named = filter_named(root, [p for p in paths if merge_class(p) in SETTLED], tip)
    told = dict(_read_stored(root)["told"]) if named else {}
    shared = text(git(root, "merge-base", "HEAD", tip, check=False)) if named else ""
    if paths:
        entries = []
        for p in paths:
            try:
                full = os.path.join(root, p)
                if os.path.isfile(full):
                    t = at_tip[p]
                    given = placed[p] if p in placed else at_head[p]
                    cls = merge_class(p)
                    if cls in SETTLED and t not in (None, worktree_blob(root, p)):
                        if p in named:
                            # What the branch holds is a filter's work, and none is run to read, so nothing is merged with it:
                            # the copy goes as it is where no entry of the branch's can be lost by it -- it opens with that
                            # version, or started from HEAD's, which the branch's is or adds nothing to, or is the one the
                            # user has committed since a run first named that version.
                            head = at_head[p]
                            if not (_opens_with(root, p, tip) or given == head and t in (head, shared and blob(root, shared, p))
                                    or told.get(p, [None])[0] == t and head != told[p][1] and worktree_blob(root, p) == head):
                                unsettled.append(p)
                                through.append(p)
                                if told.get(p, [None])[0] != t:
                                    told[p] = [t, head]
                                continue
                            told.pop(p, None)
                        else:
                            def settled(working):
                                if p in was and t == was[p]:  # nothing of the branch's own is in it: the copy goes as it is
                                    return working
                                if t != given:  # the tip holds another version than this worktree was given
                                    return settle_copy(root, p, tip, working)
                                if cls == "block":  # as it is, with any entry only the session branch held
                                    head = worktree_form(root, "HEAD", p)
                                    return keep_branch_only(head, worktree_form(root, tip, p), working)
                                # follow-ups.md: a HEAD line the copy dropped stays dropped, a session-only one returns
                                return keep_branch_only_lines(root, p, worktree_form(root, "HEAD", p),
                                                              worktree_form(root, tip, p), working)
                            if rewrite_copy(root, p, settled) is None:
                                if not os.path.isfile(full):
                                    raise FileNotFoundError(p)
                                unsettled.append(p)
                                continue
                    stored = look.stored([p], lambda _: {p: worktree_blob(root, p, write=True)})
                    if p not in stored:  # held, and LOOKED says it
                        continue
                    sha = stored[p]
                    mode_bits = "100755" if os.stat(full).st_mode & stat.S_IXUSR else "100644"
                    if sha is None:
                        raise FileNotFoundError(p)
                    entries.append("%s %s\t%s" % (mode_bits, sha, p))
                    if sha != at_head[p]:  # a stranded file HEAD holds is not the overlay's
                        added[p] = sha
                else:
                    if judged[p] is not None and not_in_place(None, at_head[p], p, placed.get(p)):
                        raise FileNotFoundError(p)  # it stood there a moment ago: no removal, save of a pending cost file a run moved
                    entries.append("0 %s\t%s" % (ZERO, p))
                    dropped.append(p)
            except (KeptOn, Filtered, FileNotFoundError):  # Filtered: it could be read when it was judged
                unsettled.append(p)
                busy.append(p)
        tree = tree_with(root, tip, entries)
        if tree != text(git(root, "rev-parse", tip + "^{tree}")):
            committed = commit_tree(root, tree, [tip], message if message.endswith("\n") else message + "\n")
            git(root, "update-ref", ref, committed, tip)
            changed = nul_list(git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", "-z", tip, committed))
        mark(root, put=added, drop=dropped)
    if named and told != _read_stored(root)["told"]:
        _write_stored(root, dict(_read_stored(root), told=told))
    try:
        synced = sync(root, branch, default_ref)
    except NotRun as e:  # the commit stands; the merge waits for a run that can make it
        synced = {"error": str(e)}
    ahead = [] if not_session else ahead
    lost = {*(ahead_unheld(root, rev(root, ref), default_ref) if ahead else []), *({*unsettled, *links} & set(extra))}
    stay = sorted(lost - {*unsettled, *links})
    note_used(root, branch)
    return {"committed": committed, "files": len(changed), "paths": changed, "created": created,
            "ahead": [] if lost else ahead, "stays": {"commits": ahead, "paths": stay} if stay else None, "ahead_not_session": not_session, "unsettled": sorted(unsettled), "filtered": through, "busy": sorted(busy), "sync": synced}


def lift(root, branch):
    """Return every dirty session file to HEAD, but only once each is preserved on <branch>: its
    working copy is the tip's version. Otherwise list the ones that are not and discard nothing.
    Each path leaves the record just before it is touched, and the rest once all are done, so a
    lift that stops partway (a lock) leaves no removed file recorded as held and every untouched one
    still recorded; every restore runs before any removal. A file that is not as that found it (_Look) is judged once more,
    since a hook can touch it and change nothing: one that holds something of its own by now is not preserved
    either: the lift stops there and lists it, and lifted then names those it had returned, which a put_back brings
    again. A file in whose place a folder stands is passed over, the folder left: nothing of it is here to lift, and
    put_back names it."""
    tip, look = rev(root, "refs/heads/" + branch), _Look(root)
    held = unpreserved(root, tip, look)
    if held:
        return {"lifted": [], "unpreserved": held}
    dirty = dirty_session_paths(root)
    filtered, until = set(filtered_paths(root, dirty)), time.monotonic() + WRITE_BACK
    restore, remove, at_head = [], [], blobs(root, rev(root, "HEAD"), dirty)
    for p in dirty:
        tracked = at_head[p] is not None or git(root, "ls-files", "--error-unmatch", "--", ":(literal)" + p, check=False).returncode == 0
        (restore if tracked else remove).append(p)
    placed, done = read_placed(root), []

    def met(p):
        """What <p>, which is not as it was found, is by now: "own", it holds something of its own, or no read can tell;
        "over", to be passed over, a folder standing in its place; or "touched", which can be lifted all the same."""
        look.found.pop(p, None)
        look.note([p])
        try:
            if _own_work(root, p, blobs(root, tip, [p])[p], at_head[p], placed.get(p)):
                return "own"
        except NotRun:
            return "own"
        why = look.barred(p, p in restore)
        return "touched" if why is None else "own" if all(why) else "over"

    for p in restore + remove:
        mark(root, drop=[p])
        if p not in look.found or not look.free(p, p in restore):
            now = met(p)
            if now == "own":
                mark(root, put={p: placed[p]} if p in placed else None)
                return {"lifted": sorted(done), "unpreserved": [p]}
            if now == "over":
                continue
        if p in restore:
            _restore(root, p, "--source=HEAD", "--staged", "--worktree", strict="HEAD:" + p if p in filtered else None, until=until)
        else:
            _remove_file(root, p)
        done.append(p)
    mark(root, clear=True)
    return {"lifted": sorted(done), "unpreserved": []}


def put_back(root, branch, default_ref):
    """Merge <default-ref> into <branch>, then write each session file where the branch differs from
    HEAD, or remove it where the branch lacks it, wherever the working copy is HEAD's version or the
    one this worktree was last given. Any other working copy holds entries of its own: a block-shaped
    file or follow-ups.md is settled with the branch's (settle_copy) and listed in merged; where that
    refuses, and for any other shape, it is left as it is and listed in skipped. So is a file a filter
    driver applies to whose working copy cannot be read, and one that somebody saves as it is read or after it (_Look). One such a
    driver applies to is written through it (write_through); where the filter fails, where a file that is settled is saved
    again and again (_rewritten), or where a folder stands in a file's place, that is left as it
    stood, the others are put back all the same, and NotRun then names it. A file that stands as HEAD has it is not
    removed because the branch lacks it where a commit of HEAD's changed it that <default-ref> lacks, since that commit
    can hold its only copy: it is listed in ahead. A pending cost file is removed all the same, since a run may have
    moved it."""
    refuse_checked_out(root, branch)
    ref = "refs/heads/" + branch
    if rev(root, ref) is None:
        return {"written": [], "removed": [], "merged": [], "skipped": [], "ahead": [], "sync": None}
    try:
        synced = sync(root, branch, default_ref)
    except NotRun as e:  # put the overlay back over the branch as it stands
        synced = {"error": str(e)}
    tip = rev(root, ref)
    heads = {p for p in ahead_files(root, default_ref) if not RUN_DELETES.search(p)}
    placed = read_placed(root)
    written, removed, skipped, merged, failed, ahead = [], [], [], [], [], []
    paths = set(nul_list(git(root, "diff", "--name-only", "-z", "--no-renames", "HEAD", tip))) | set(placed)
    paths = [p for p in sorted(paths) if classify(p) and not linked(root, p)]  # the recorded ones too: a stale copy of a file neither HEAD nor the tip has
    filtered, until = set(filtered_paths(root, paths)), time.monotonic() + WRITE_BACK
    at_tip, at_head, look, why = blobs(root, tip, paths), blobs(root, rev(root, "HEAD"), paths), _Look(root), []

    def free(p, had=True):
        why[:] = look.barred(p, had) or ()
        return not why

    for p in paths:
        look.note([p])
        try:
            have = worktree_blob(root, p)
        except NotRun as e:
            if p not in filtered and not isinstance(e, KeptOn):
                raise
            skipped.append(p)
            continue
        want, head, pv = at_tip[p], at_head[p], placed.get(p)
        if want is None and have is not None and have == head and p in heads:
            mark(root, drop=[p])
            ahead.append(p)
            continue
        if have == want:
            if want is not None and want != head and want != pv:
                mark(root, put={p: want})  # in place already, so record it: a later relocation is then a deletion
            continue
        if have is None and not not_in_place(have, head, p, pv):
            skipped.append(p)  # a pending cost file a run relocated: §8.2's commit records the deletion
            continue
        if not not_in_place(have, head, p, pv):
            try:
                settled = None if filter_named(root, [p], tip) else rewrite_copy(root, p, lambda had: settle_copy(root, p, tip, had))
            except KeptOn as e:
                failed.append(("%s could not be put back: " % p, e))
                continue
            (skipped if settled is None else merged).append(p)  # unrecorded: it holds entries of its own for the next commit
            continue
        if want is None:
            mark(root, drop=[p])
        if want is not None and p in filtered:
            try:
                wrote = write_through(root, tip, p, until=until, free=lambda: free(p))
            except NotRun as e:
                failed.append(("%s could not be put back through the filter that applies to it: " % p, e))
                continue
        else:
            wrote = write_from(root, tip, p, free=lambda: free(p, want is not None), gone=want is None)
        if not wrote:
            mark(root, put={p: pv} if pv else None)
            if why[1]:
                skipped.append(p)
            else:
                failed.append(("%s could not be put back: " % p, NotRun(why[0])))
            continue
        if want is not None:  # recorded as placed only once it is there: a write that fails leaves no record of it
            mark(root, put={p: want})
        (removed if want is None else written).append(p)
    if failed:
        raise _within(*failed[0], "; nor could %d more" % (len(failed) - 1) if failed[1:] else "")
    return {"written": written, "removed": removed, "merged": merged, "skipped": skipped, "ahead": ahead, "sync": synced}


# ---- the replay (spec §3.2, §3.3) ---------------------------------------------------------------------

# The attributes the replay passes to its merge-tree call as -c core.attributesFile=<a temporary file>
# (spec §3.2 step 1), and never writes into info/attributes outside session-branch mode: §8's block,
# line for line -- union for follow-ups.md, -merge for the overwritten shapes and the register files,
# nothing for a block-shaped file. It is the lowest-precedence attribute source, so a repository
# .gitattributes outranks it: replay_commits settles every path both sides changed from its three
# blobs itself, whatever git's merge of that path produced.
REPLAY_BLOCK = "".join(line + "\n" for line in ATTRIBUTES)
_SLUG_RE = re.compile(r"^security/([^/]+)/")


def replay_ok(root):
    """This git can replay without a checkout (spec §3.1 condition 3): merge-tree takes --write-tree
    and a merge base the caller names. Its usage prints --merge-base on git 2.40 and --[no-]merge-base
    from 2.41 on, so "merge-base" alone is looked for."""
    r = git(root, "merge-tree", "-h", check=False)
    usage = (r.stdout + r.stderr).decode("utf-8", "replace")
    return "--write-tree" in usage and "merge-base" in usage


def _tree_entries(root, tree, paths):
    """path -> (mode, object id) for each of <paths> that <tree> holds, each path read as that name."""
    out = {}
    if paths:
        for rec in nul_list(git(root, "ls-tree", "-z", tree, "--", *[":(literal)" + p for p in paths])):
            meta, path = rec.split("\t", 1)
            mode, _kind, sha = meta.split()
            out[path] = (mode, sha)
    return out


def _commit_parts(root, c):
    """<c>'s author as commit-tree's environment takes it, and its message byte for byte, read from
    the commit object itself, so no log.showSignature, mailmap or re-encoding reaches either."""
    head, _, message = git(root, "cat-file", "commit", c).stdout.partition(b"\n\n")
    author = next((line[len(b"author "):] for line in head.split(b"\n") if line.startswith(b"author ")), b"")
    lt, gt = author.rfind(b" <"), author.rfind(b"> ")
    if lt < 0 or gt < lt:
        raise NotRun("%s has no author line commit-tree can take" % c)
    name, email, date = (x.decode("utf-8", "surrogateescape") for x in (author[:lt], author[lt + 2:gt], author[gt + 2:]))
    return {"GIT_AUTHOR_NAME": name, "GIT_AUTHOR_EMAIL": email, "GIT_AUTHOR_DATE": date}, message


def _fill(root, tree, prefix, dest):
    """Write each file <tree> holds under <prefix> into <dest> at its own path, read by ls-tree and
    cat-file -- never git archive, which honours a repository's export-ignore. Returns how many. NotRun
    where a blob or a tree is not in the repository, as a partial clone can lack it."""
    blobs = []
    for rec in nul_list(git(root, "ls-tree", "-r", "-z", tree, "--", prefix)):
        meta, path = rec.split("\t", 1)
        _mode, kind, sha = meta.split()
        if kind != "blob":
            continue
        if not ordinary(path):
            raise NotRun("%s holds a path outside its tree: %s" % (tree, path))
        blobs.append((path, sha))
    if not blobs:
        return 0
    out = git(root, "cat-file", "--batch", data="".join(sha + "\n" for _, sha in blobs).encode("ascii")).stdout
    pos = 0
    for path, sha in blobs:  # each answer: "<id> blob <size>\n<content>\n", in the order asked
        nl = out.index(b"\n", pos)
        if out[pos:nl].endswith(b" missing"):
            raise NotRun("%s: its blob %s is not in this repository%s"
                         % (path, sha, "" if not partial(root) else ", and no read here fetches: " + _fetch_command(root)))
        size = int(out[pos:nl].split()[2])
        full = os.path.join(dest, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as fh:
            fh.write(out[nl + 1:nl + 1 + size])
        pos = nl + 1 + size + 1
    return len(blobs)


# A specification folder, the one population a removal or rename of which the replay must not follow
# blindly: a directory below specs/, specifications/ or vis/ that is not a dev-workflows/ directory or
# below one. A folder holding session files only (dev-workflows-cost/, dev-workflows-feedback/,
# documentation/<slug>/..., security/<slug>/..., a dev-workflows/ folder) is emptied by a teammate's
# run in the ordinary course -- cost-emission §9 relocates a pending cost file -- and is no rename.
_SPEC_DIR_RE = re.compile(r"^(specs|specifications|vis)/")


def _directories_gone(root, p, onto, paths):
    """Of <paths> -- the paths a commit on <p> adds, for replay_commits; every path a run's change writes,
    added or changed, for own_change -- sorted, each with an ancestor specification folder (_SPEC_DIR_RE,
    outside any dev-workflows/) that <p> holds and <onto> does not: a folder the other side removed, or
    renamed away, or one <onto> never had. One cat-file --batch-check per commit answers every folder at
    once. In a partial clone its `missing` can be a tree the clone lacks, which is NotRun, never absence."""
    dirs = sorted({d for d in (x.rsplit("/", i)[0] for x in paths for i in range(1, x.count("/") + 1))
                   if _SPEC_DIR_RE.match(d) and "dev-workflows" not in d.split("/")})
    if not dirs:
        return []

    def trees(commit):
        r = git(root, "cat-file", "--batch-check=%(objecttype)",
                data="".join("%s:%s\n" % (commit, d) for d in dirs).encode("utf-8", "surrogateescape"))
        found = set()
        for d, kind in zip(dirs, r.stdout.decode("utf-8", "surrogateescape").split("\n")):
            if kind == "tree":
                found.add(d)
            elif kind.endswith(" missing") and partial(root):
                entry = None
                if missing_tree(root, commit, d) is None:
                    entry = text(git(root, "ls-tree", commit, "--", d))
                if entry is None or entry.startswith("040000 "):
                    raise NotRun("%s: this partial clone lacks a tree of %s, and no read here fetches: %s"
                                 % (d, commit, _fetch_command(root)))
        return found
    gone = trees(p) - trees(onto)
    return sorted(x for x in paths if any(x.startswith(d + "/") for d in gone))


def _rebuild(root, tree, slug, register_rebuild):
    """`<register_rebuild> rebuild` over <tree>'s security/<slug>/, copied into a temporary root
    (spec §3.3): (the numbers map it printed, {"register.json": bytes, "register.md": bytes}); None
    where it exits non-zero, prints no JSON object, or leaves either file unwritten, and where a filter covers any
    file there (filter_named), since the records are then a filter's work and the two files would be stored without
    it; ({}, None) where <tree> holds nothing under security/<slug>/, so there is nothing to rebuild."""
    with tempfile.TemporaryDirectory(prefix="session-branch-rebuild-") as td:
        if not _fill(root, tree, "security/%s/" % slug, td):
            return {}, None
        held = [os.path.relpath(os.path.join(at, name), td) for at, _, names in os.walk(td) for name in names]
        if filter_named(root, held + ["security/%s/register.%s" % (slug, x) for x in ("json", "md")], tree):
            return None
        r = subprocess.run([sys.executable, "-I", register_rebuild, "rebuild", "--specs", td, "--slug", slug],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        _act_on_signal()  # one recorded while it ran: it has run to its end
        try:
            printed = json.loads(r.stdout.decode("utf-8"))
        except ValueError:
            printed = None
        numbers = printed.get("numbers", {}) if isinstance(printed, dict) else None
        if r.returncode != 0 or not isinstance(numbers, dict):
            return None
        files = {}
        for name in ("register.json", "register.md"):
            full = os.path.join(td, "security", slug, name)
            if not os.path.isfile(full):
                return None
            with open(full, "rb") as fh:
                files[name] = fh.read()
        return numbers, files


def replay_commits(root, onto, commits, register_rebuild):
    """Spec §3.2 and §3.3: <commits> -- a run's own session-file commits, oldest first, one parent
    each -- replayed onto <onto> with no checkout. Only objects are written: nothing in the checkout,
    the index or any ref moves. Each commit c, on its parent p, goes through merge-tree --write-tree
    --merge-base=p onto c with REPLAY_BLOCK, never -X. The paths settled are those whose blobs at p,
    onto and c all differ (diff-tree --no-renames of p..onto and p..c); a path onto and c hold alike
    keeps that content. Each is settled by merge_class: "block" (entry_set_merge) and "lines" (git's
    union) by settle(), onto's side first, from the three blobs as stored, refused where either side
    lacks the file or the rule refuses; "whole" is c's version, a deletion included, refused where
    onto deleted the file (a modify/delete); "register" is rebuilt; any other class is refused, as is
    any other path merge-tree reports conflicted. A register is rebuilt wherever both sides changed
    something under security/<slug>/ that the other side does not hold alike: <register_rebuild>'s
    rebuild over the merged tree's security/<slug>/, its two files written back through a temporary
    index; refused where no script was handed over or it fails. A merged tree that changes, against
    onto, any path c did not change but a rebuilt register's two files is refused (measured before
    the rebuild, which writes those two and nothing else): merge-tree follows renames, so a
    teammate's folder rename would otherwise publish c's content at a path c never wrote. So is a
    file c adds under a specification folder (below specs/, specifications/ or vis/, outside any
    dev-workflows/) that p held and onto holds nothing under (removed, or renamed away), where git
    moves nothing and the old folder would come back holding that file. A merged tree equal to
    onto's drops c, its change being there already; otherwise c is committed on onto with its
    author, author date and message byte for byte (commit_tree), each file in the mode the merged
    tree gives it, and onto becomes that commit.
    Returns {tip, replayed: the new commits, dropped: the commits already there, numbers:
    {before_remote, before_run, after}, each slug -> the numbers map rebuild printed on the first
    onto, on the last of <commits> and on the tip, for every register rebuilt, refused: None}. On a
    refusal, refused is {reason: "conflict" or "register-rebuild", path: the first path refused, or
    security/<slug>/}, tip is None, so nothing can be moved onto a partial replay, and numbers are
    empty."""
    tip = rev(root, onto)
    if tip is None:
        raise NotRun("no such commit: %s" % onto)
    first, replayed, dropped, rebuilt = tip, [], [], set()

    def refusal(reason, path):
        return {"tip": None, "replayed": replayed, "dropped": dropped,
                "numbers": {"before_remote": {}, "before_run": {}, "after": {}},
                "refused": {"reason": reason, "path": path}}

    def read(sha):
        return None if sha is None else git(root, "cat-file", "blob", sha).stdout

    def changed(a, b):
        return set(nul_list(git(root, "diff-tree", "-r", "-z", "--no-renames", "--name-only", a, b)))

    with tempfile.TemporaryDirectory(prefix="session-branch-replay-") as td:
        block = os.path.join(td, "attributes")
        with open(block, "w", encoding="utf-8") as fh:
            fh.write(REPLAY_BLOCK)
        for c in commits:
            ids = text(git(root, "rev-list", "--parents", "-n", "1", c)).split()
            if len(ids) != 2:
                raise NotRun("%s is a root or a merge commit, which the replay never takes" % c)
            c, p = ids
            r = git(root, "merge-tree", "--write-tree", "-z", "--name-only", "--no-messages", "--merge-base=" + p,
                    tip, c, check=False, settings=("-c", "core.attributesFile=" + block))
            out = nul_list(r)
            if r.returncode not in (0, 1) or not out:
                raise _refused(r, "merge-tree: ", fetch_note(root, ("merge-tree",), r))
            tree, conflicted = out[0], set(out[1:]) if r.returncode == 1 else set()
            ours, theirs = changed(p, tip), changed(p, c)
            both = sorted(ours & theirs)
            at_p, at_o, at_c = (_tree_entries(root, t, sorted(set(both) | {x for x in ours | theirs if _SLUG_RE.match(x)}))
                                for t in (p, tip, c))

            def sha(held, x):
                return held[x][1] if x in held else None

            def slugs(side):
                return {_SLUG_RE.match(x).group(1) for x in side if _SLUG_RE.match(x) and sha(at_o, x) != sha(at_c, x)}
            regs = sorted(slugs(ours) & slugs(theirs))
            merged = _tree_entries(root, tree, both)
            named = filter_named(root, both, p, tip, c)
            entries, settled = [], set()
            refused = sorted(filter_crossed(root, sorted(x for x in theirs if blob(root, c, x) is not None), tip, c, either=True))
            for x in both:
                b0, b1, b2 = sha(at_p, x), sha(at_o, x), sha(at_c, x)
                cls = merge_class(x)
                if b1 == b2 or b0 in (b1, b2) or cls == "register":
                    continue  # one side's change alone, or the same on both: merge-tree's stands; a register is rebuilt
                if cls == "whole" and b1 is None:
                    refused.append(x)  # deleted on onto, changed by c: a modify/delete, never restored
                    continue
                if cls == "whole" and b2 is None:
                    entries.append("0 %s\t%s" % (ZERO, x))
                elif cls == "whole":
                    entries.append("%s %s\t%s" % (merged.get(x, at_c[x])[0], b2, x))
                elif cls in SETTLED:
                    data = None if x in named else settle(root, x, read(b0), read(b1), read(b2))
                    if data is None:
                        refused.append(x)
                        continue
                    new = text(git(root, "hash-object", "-w", "--stdin", data=data))
                    entries.append("%s %s\t%s" % (merged.get(x, at_c[x])[0], new, x))
                else:
                    refused.append(x)
                    continue
                settled.add(x)
            rebuilt_paths = {x for x in conflicted if merge_class(x) == "register" and _SLUG_RE.match(x).group(1) in regs}
            refused += sorted(conflicted - settled - rebuilt_paths)
            if refused:
                return refusal("conflict", sorted(refused)[0])
            if entries:
                tree = tree_with(root, tree, entries)
            # merge-tree follows a rename (a teammate's folder rename, and with merge.directoryRenames=true
            # a file c added there) and no option turns that off: a path the tree changes that c never
            # changed is refused rather than published. Measured before the register rebuild below, which
            # writes a rebuilt register's two files and nothing else: until then a path c never changed
            # holds onto's version wherever merge-tree followed no rename, the register's files included
            stray = changed(tip, tree) - theirs
            if stray:
                return refusal("conflict", sorted(stray)[0])
            # …and where git moves nothing (a file c added in a subfolder of a renamed folder), the old
            # folder would come back holding it: a file c adds under a specification folder p held and
            # onto holds nothing under -- removed, or renamed away -- is refused, by no rename heuristic
            # of git's (_directories_gone)
            gone = _directories_gone(root, p, tip, nul_list(git(root, "diff-tree", "-r", "-z", "--no-renames",
                                                               "--name-only", "--diff-filter=A", p, c)))
            if gone:
                return refusal("conflict", gone[0])
            if regs and not register_rebuild:
                return refusal("register-rebuild", "security/%s/" % regs[0])
            reg_entries = []
            for s in regs:
                got = _rebuild(root, tree, s, register_rebuild)
                if got is None:
                    return refusal("register-rebuild", "security/%s/" % s)
                names = ["security/%s/%s" % (s, n) for n in sorted(got[1] or {})]
                held = _tree_entries(root, tree, names)
                for path in names:
                    new = text(git(root, "hash-object", "-w", "--stdin", data=got[1][path.rsplit("/", 1)[1]]))
                    reg_entries.append("%s %s\t%s" % (held.get(path, ("100644",))[0], new, path))
                rebuilt.add(s)
            if reg_entries:
                tree = tree_with(root, tree, reg_entries)
            if tree == text(git(root, "rev-parse", tip + "^{tree}")):
                dropped.append(c)
                continue
            env, message = _commit_parts(root, c)
            tip = commit_tree(root, tree, [tip], message, env=env)
            replayed.append(tip)
    numbers = {"before_remote": {}, "before_run": {}, "after": {}}
    for s in sorted(rebuilt):
        for key, commit in (("before_remote", first), ("before_run", commits[-1]), ("after", tip)):
            got = _rebuild(root, commit, s, register_rebuild)
            if got is None:
                return refusal("register-rebuild", "security/%s/" % s)
            numbers[key][s] = got[0]
    return {"tip": tip, "replayed": replayed, "dropped": dropped, "numbers": numbers, "refused": None}


def own_change(root, onto, c1, c2, register_rebuild=None):
    """A run's own change to its session files -- <c1>, the files as they stood when it started, to <c2>,
    as it ends -- applied per path onto <onto> with no checkout: only objects are written, and nothing in
    the checkout, the index or any ref moves. Never a three-way merge, and never merge-tree: a merge on c1
    carries into the result what c1 holds and onto lacks, which is not the run's own. For each path
    diff-tree -r --no-renames lists for c1..c2, from onto's version:
      - a deletion (c2 lacks the path): removed where onto holds c1's blob; nothing where onto lacks it;
        refused "deleted" where onto holds another;
      - a path c2 adds or changes under a specification folder that c1 holds and onto holds nothing
        under (_directories_gone) -- a folder a teammate removed or renamed away, or one only the
        stayed branch has: refused "folder-gone", since writing it would bring that folder back on onto;
      - a "block" or "lines" file a filter covers (filter_named), whose content no blob gives: c2's version where
        onto holds c1's, or neither holds one; onto's as it is where that is c2's; refused "filtered" otherwise;
      - any path onto's attributes put through another filter than the one its blob was stored by, or through none
        (filter_crossed):
        refused "filter-differs";
      - "block": refused "edited" where any entry of c1 (entry_key) is missing from c2, whoever holds it --
        an edit, a removal, or an addition to its last entry -- and where c1 holds the file and c2
        changed its header (by entry_key), which onto's version would not carry and the landing's lift
        would then discard; refused "forms" where onto's version and
        c2's are not in one line-ending form (_forms_differ); otherwise onto's version (where onto lacks
        the file, c2's header: the bytes before its first entry, written even where no entry follows),
        followed by each entry of c2 that neither c1 nor onto holds, as _append_entries appends one;
      - "lines" (follow-ups.md): refused "dropped" where a line of c1 (_task_lines) that onto lacks is
        missing from c2; refused "forms" as above; otherwise onto's version, given a final line ending
        where it lacks one, followed by each line of c2 that neither c1 nor onto holds, in c2's order,
        each with the line ending c2's version uses; where there is no such line, onto's version as it
        is, absent where onto lacks the file. A line onto holds that c2 dropped stays; its edited copy
        (a ticked task) is a line c1 lacks, and is added beside it;
      - "whole", and any other path (a runs/ or scans/ record): c2's version;
      - "register": deleted or not, the rebuild's. Every security/<slug>/ whose register.json or
        register.md the change touches is rebuilt by <register_rebuild> over the result's
        security/<slug>/ (_rebuild), and its two files written, as replay_commits writes them; where no
        script was handed over, or a rebuild fails, every path of the change under that security/<slug>/
        is refused "register-rebuild" (detail "none" or "failed") and none of them is applied.
    A block-shaped file onto holds that gains no entry keeps onto's version as it is.
    Returns {tree: onto's tree with every accepted path applied (onto's own where none changed it),
    paths: the accepted paths, refused: [{reason, path, detail}], one per refused path in path order,
    detail None but for "register-rebuild", numbers: {before_remote, before_run, after}, each slug -> the
    numbers map rebuild printed over onto, over c2 and over the result, for every register rebuilt}."""
    tip = rev(root, onto)
    if tip is None:
        raise NotRun("no such commit: %s" % onto)
    base = text(git(root, "rev-parse", tip + "^{tree}"))
    changed = sorted(nul_list(git(root, "diff-tree", "-r", "-z", "--no-renames", "--name-only", c1, c2)))
    at_o, at_1, at_2 = (_tree_entries(root, t, changed) for t in (tip, c1, c2))
    gone = set(_directories_gone(root, c1, tip, [p for p in changed if p in at_2]))
    slugs = sorted({_SLUG_RE.match(p).group(1) for p in changed if merge_class(p) == "register"})
    entries, refused = {}, {}
    named = filter_named(root, [p for p in changed if p in at_2 and merge_class(p) in SETTLED], c1, c2, tip)
    crossed = filter_crossed(root, [p for p in changed if p in at_2], tip, c2, None, either=True)

    def read(held, p):
        return git(root, "cat-file", "blob", held[p][1]).stdout if p in held else None

    def sha(held, p):
        return held[p][1] if p in held else None

    for p in changed:
        cls = merge_class(p)
        if cls == "register":
            continue  # the rebuild's, below
        o, b1 = sha(at_o, p), sha(at_1, p)
        if p not in at_2:
            if o is not None and o == b1:
                entries[p] = "0 %s\t%s" % (ZERO, p)
            elif o is not None:
                refused[p] = ("deleted", None)
            continue
        if p in gone:
            refused[p] = ("folder-gone", None)
            continue
        if p in crossed:
            refused[p] = ("filter-differs", None)
            continue
        if p in named:  # a filter's work, never read or merged as text: this run's version, where onto's is the one it started from
            if o not in (b1, at_2[p][1]):
                refused[p] = ("filtered", None)
            elif o == b1:
                entries[p] = "%s %s\t%s" % (*at_2[p], p)
            continue
        mode, mine, ons = at_2[p][0], read(at_2, p), read(at_o, p)
        if cls == "block":
            head1, ents1 = split_entries(read(at_1, p) or b"")
            first = {entry_key(e) for e in ents1}
            head, ents = split_entries(mine)
            if first - {entry_key(e) for e in ents} or (p in at_1 and entry_key(head1) != entry_key(head)):
                refused[p] = ("edited", None)
                continue
            if _forms_differ(ons, mine):
                refused[p] = ("forms", None)
                continue
            have = {entry_key(e) for e in split_entries(ons or b"")[1]}
            known = first | have
            new = [e for e in ents if entry_key(e) not in known]
            if ons is not None and not new:
                continue  # nothing of the run's own to add: onto's version stands as it is
            out = head if ons is None else ons
            if out and not out.endswith(b"\n"):
                out += _line_ending(out, last=True)
            data = _append_entries(out, new, have)
        elif cls == "lines":
            first, held, lines = set(_task_lines(read(at_1, p))), set(_task_lines(ons)), _task_lines(mine)
            kept = set(lines)
            if any(x not in held and x not in kept for x in first):
                refused[p] = ("dropped", None)
                continue
            if _forms_differ(ons, mine):
                refused[p] = ("forms", None)
                continue
            new = [x for x in lines if x not in first and x not in held]
            if not new:
                continue  # nothing of the run's own to add: onto's version stands
            out = ons or b""
            if out and not out.endswith(b"\n"):
                out += _line_ending(out, last=True)
            eol = _line_ending(mine)
            data = out + b"".join(x + eol for x in new)
        else:
            entries[p] = "%s %s\t%s" % (mode, at_2[p][1], p)
            continue
        entries[p] = "%s %s\t%s" % (mode, text(git(root, "hash-object", "-w", "--stdin", data=data)), p)
    numbers = {"before_remote": {}, "before_run": {}, "after": {}}
    if slugs:
        # each rebuild reads its own security/<slug>/ alone, so one tree serves every slug's
        tree = tree_with(root, base, [entries[p] for p in sorted(entries)])
        for s in slugs:
            group = [p for p in changed if p.startswith("security/%s/" % s) and p not in refused]
            # the result's first: the two files it writes, and the numbers after; then onto's and c2's
            rebuilt = [_rebuild(root, tree, s, register_rebuild)] if register_rebuild else [None]
            if rebuilt[0] is not None:
                rebuilt += [_rebuild(root, c, s, register_rebuild) for c in (tip, c2)]
            if None in rebuilt:
                for p in group:
                    refused[p] = ("register-rebuild", "failed" if register_rebuild else "none")
                    entries.pop(p, None)
                continue
            for key, got in zip(("after", "before_remote", "before_run"), rebuilt):
                numbers[key][s] = got[0]
            files = rebuilt[0][1] or {}
            names = ["security/%s/%s" % (s, n) for n in sorted(files)]
            held = _tree_entries(root, tree, names)
            for path in names:
                written = text(git(root, "hash-object", "-w", "--stdin", data=files[path.rsplit("/", 1)[1]]))
                entries[path] = "%s %s\t%s" % (held.get(path, ("100644",))[0], written, path)
    tree = tree_with(root, base, [entries[p] for p in sorted(entries)]) if entries else base
    return {"tree": tree, "paths": [p for p in changed if p not in refused],
            "refused": [{"reason": refused[p][0], "path": p, "detail": refused[p][1]} for p in sorted(refused)],
            "numbers": numbers}


# ---- the move and the push (spec §3.1, §3.4, §3.5): the replay subcommand ------------------------------

# Every refused.reason replay prints: replay_commits' two, then the move's, the conditions' and the
# fetch's. A closed set: the caller's outcome lines are written against it. cannot-move: read-tree could
# not carry the checkout to the tip for a reason no file shows -- no lock stands and no path is in its
# way (a read-only folder, say); whatever it wrote before it stopped is put back, so nothing moved.
# checkout-moved: the checkout at <root> switched to or from the branch while the move was under way --
# another session's preflight or handoff, say -- so the branch was not moved, under a checkout that no
# longer stood on it or onto one that had just come to stand on it.
REFUSALS = ("conflict", "register-rebuild", "would-overwrite", "cannot-replay", "in-progress", "locked",
            "push-scope", "checked-out", "fetch-failed", "branch-moved", "cannot-move", "checkout-moved")

# The markers of a rebase, merge, cherry-pick or revert in progress (spec §3.1 condition 5), each found
# where rev-parse --git-path puts it, so a linked worktree's own are the ones read (Review Focus 9).
IN_PROGRESS = ("rebase-merge", "rebase-apply", "MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "sequencer")
KILL_AFTER = 2  # seconds from git_bounded's SIGTERM to its SIGKILL, as workflows-core:bounded-run's
POLL = 0.05  # the longest wait between two looks for a signal while git_bounded's git runs, as bounded.py's


def git_paths(root, *names):
    """Each of <names> where rev-parse --git-path puts it for the worktree at <root>, as (shown, full):
    full joined to <root>; shown relative to <root> where it lies inside the checkout
    (".git/index.lock"), else absolute -- a linked worktree's own git directory, or the common one,
    lies outside it."""
    out = []
    for p in text(git(root, "rev-parse", *[x for n in names for x in ("--git-path", n)])).split("\n"):
        full = os.path.normpath(os.path.join(root, p))
        rel = os.path.relpath(full, root)
        out.append((full if rel == os.pardir or rel.startswith(os.pardir + os.sep) else rel, full))
    return out


class _Signalled(Exception):
    pass


# replay's own handling of SIGTERM, SIGHUP and SIGINT, installed for the whole call. The handler only
# records the signal and never raises: an exception raised from a handler lands wherever the main thread
# happens to be, and inside subprocess's wait it can leave the wait lock held, so the next wait on that
# process blocks for good -- bounded.py hung that way in CI. A recorded signal is acted on between calls:
# git_bounded passes it on at once to the fetch or push it runs; any other call runs to its end, and
# _act_on_signal raises _Signalled once it has returned, which replay turns into its partial result once
# a branch moved -- except while a step that takes a lock runs (_signals_held), which raises it once the
# step is done, since a git killed there leaves a lock, or the checkout's index and files on the tip
# while the branch stays on the old commit.
_SIGNALS = (signal.SIGTERM, signal.SIGHUP, signal.SIGINT)
_held, _pending = [0], []


def _on_signal(signum, _frame):
    """Note the signal and return, never raising (above)."""
    _pending.append(signum)


def _act_on_signal():
    """Raise the first signal recorded as _Signalled, unless a held step runs: each call the replay makes
    runs this once it has returned."""
    if _pending and not _held[0]:
        raise _Signalled(_pending.pop(0))


@contextlib.contextmanager
def _signals_held():
    """Hold replay's signals while the block runs; a signal that came meanwhile is raised once it is done
    (not where it raised an exception of its own, which goes on instead)."""
    _held[0] += 1
    try:
        yield
    finally:
        _held[0] -= 1
    _act_on_signal()


def _group_alive(pgid):
    try:
        os.killpg(pgid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _end_group(p, signum):
    """<signum> to <p>'s whole process group, then SIGKILL KILL_AFTER seconds later to whatever of the
    group is left -- git having exited is not enough, a transport child of its may not have; reaps <p>
    and returns its output."""
    try:
        os.killpg(p.pid, signum)
    except (ProcessLookupError, PermissionError):
        pass
    deadline = time.monotonic() + KILL_AFTER
    try:
        out, err = p.communicate(timeout=KILL_AFTER)
    except subprocess.TimeoutExpired:
        out = err = None
    while _group_alive(p.pid) and time.monotonic() < deadline:
        time.sleep(0.05)
    if _group_alive(p.pid):
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
    if out is None:
        out, err = p.communicate()
    return out or b"", err or b""


# lineage.py's fetch makes its log with the same four, by the same names; the selftest fails where they differ.
_EACH_PARENT = ("-c", "log.diffMerges=separate")
_NO_MAINTENANCE = ("-c", "maintenance.auto=false", "-c", "gc.auto=0")
_STOPS_A_FETCH = ("GIT_NO_LAZY_FETCH", "GIT_ALLOW_PROTOCOL", "GIT_TERMINAL_PROMPT")
_DOCUMENTS = (".md", ".json", ".gitattributes")
BRING = 1000  # ids in one request: well under the shortest command line a system takes
TREE_CAP = 15  # seconds, where git has to ask a tree at a time
# As git asks for an object a read lacks: by id, no ref, no FETCH_HEAD, no submodule. --no-filter, since each id is a
# file's and a --filter given here would be written into the configuration.
_BY_ID = ("--no-tags", "--no-write-fetch-head", "--recurse-submodules=no", "--no-auto-maintenance", "--no-filter")
_NO_HAVES = ("-c", "fetch.negotiationAlgorithm=noop")  # told what the clone has, a server leaves out what it takes to be there


def _bringing(root, args):
    """(argv, env) for the read `git <args>` that has git fetch what a partial clone lacks of what it reads: the inert
    read less what stops a fetch, each variable as this process holds it, so the remote's transport alone runs, as under
    a plain fetch; git's own maintenance, which ends a fetch and can run a hook, is off."""
    read = _inert(root)
    return git_read.argv(read, *args, settings=(*_EACH_PARENT, *_NO_MAINTENANCE)), _unstopped(read.env)


def _unstopped(env):
    """<env>, an inert read's, less what stops a fetch: each such variable as this process holds it."""
    env = {k: v for k, v in env.items() if k not in _STOPS_A_FETCH}
    env.update((k, os.environ[k]) for k in _STOPS_A_FETCH if k in os.environ)
    return env


def _missing(root, base, held):
    """The ids of what the clone lacks of each file the commits <held> changed since <base>, before and after each
    change: [the documents', the others'], in the log's order. From the trees alone, so NotRun where one is missing."""
    lacks = set()
    for what in ((*held, "--not", base), ("--no-walk", base)):
        lacks |= {x[1:] for x in text(git(root, "rev-list", "--objects", "--missing=print", *what)).splitlines() if x[:1] == "?"}
    out = {True: {}, False: {}}
    fields = nul_list(git(root, "log", "-z", "--format=", "--raw", "--no-abbrev", "--no-renames", "-m", *held, "--not", base, "--",
                          settings=_EACH_PARENT)) if lacks else []
    for head, path in zip(fields[::2], fields[1::2]):
        for oid in head.split()[2:4]:
            if oid in lacks:
                out[path.endswith(_DOCUMENTS)][oid] = None
    return [list(out[True]), list(out[False])]


def fetch(root, seconds, *args, refs):
    """git fetch <args>, a fetch made on purpose, capped at <seconds> (git_bounded); its CompletedProcess. In a partial
    clone, once it has succeeded and under what is left of the cap, git then fetches what the clone lacks of <refs>
    (bring_changed)."""
    started = time.monotonic()
    done = git_bounded(root, seconds, "fetch", *args)
    if done.returncode == 0:
        bring_changed(root, seconds - (time.monotonic() - started), refs)
    return done


def bring_changed(root, seconds, refs):
    """In a partial clone, git fetches what the clone lacks of each file <refs> changed since the commit they share, every
    version of it, in at most <seconds>, since no read here fetches: a merge of them and
    branch-merged read those. Only from an origin the clone takes its missing objects from (its promisor). The documents
    come first, up to BRING ids a request. Where the clone lacks folders too (a
    tree filter), so that nothing can be listed, git finds out by itself, in at most TREE_CAP seconds. A ref that does not
    resolve is left out, and refs that share no commit bring nothing. All of that is best-effort: where it fails or the
    cap ends it, what came stays, and a read that lacks an object fails as before, naming the command that fetches the rest."""
    started = time.monotonic()
    try:
        if seconds <= 0 or not partial(root) or config(root, "extensions.partialClone") != "origin" \
                and config(root, "remote.origin.promisor", as_bool=True) != "true":
            return
        held = list(dict.fromkeys(tip for tip in (rev(root, ref) for ref in refs) if tip))
        shared = git(root, "merge-base", "--octopus", *held, check=False) if len(held) > 1 else None
        if shared is None or shared.returncode != 0:
            return
        base = text(shared)
    except NotRun:
        return
    show = ("-p", "--output=/dev/null")
    try:
        steps = [(False, ("fetch", *_BY_ID, "origin", *ids[i:i + BRING])) for ids in _missing(root, base, held) for i in range(0, len(ids), BRING)]
    except NotRun:
        seconds = min(seconds, time.monotonic() - started + TREE_CAP)
        steps = [*((True, ("diff", *show, base, tip)) for tip in held if tip != base),
                 (True, ("log", *show, "-m", "--format=", *held, "--not", base, "--"))]
    for bring, step in steps:
        left = seconds - (time.monotonic() - started)
        if left <= 0 or git_bounded(root, left, *step, bring=bring, settings=() if bring else _NO_HAVES).returncode != 0:
            break


def git_bounded(root, seconds, *args, bring=False, settings=()):
    """_git_bounded's call, or, for `pull --ff-only --no-rebase origin <branch>`, the pull's two halves (_pulled); what a
    pull or a merge that ended other than 0 left, at the cap or by a signal too, is put back (_move_ended)."""
    for tip in _pushed(root, args) if args[0] == "push" else ():  # every push of the family comes by here
        why = unlooked(root, tip)
        if why:
            return _not_made(args, why)
    _about_to_move(root, args)
    if args[0] == "pull":
        return _pulled(root, seconds, args[-1])
    try:
        before = _move_from(root, args)
    except WouldTake as e:
        return _not_made(args, e)
    try:
        r = _git_bounded(root, seconds, *args, bring=bring, settings=settings)
    except NotRun:
        _move_ended(root, args, before, None)
        raise
    return _move_ended(root, args, before, r)


def _pulled(root, seconds, name):
    """A fast-forward pull of origin's <name>, capped at <seconds> as one call: the fetch, then the merge, since `git pull`
    writes over a file the repository ignores without a word and takes no option that keeps it, where the merge refuses and
    names the file. With merge.autoStash set, git would stash an uncommitted change origin's commits touch too, merge, and
    leave its conflict in the file, exit 0; the setting, which an older git ignores where it refuses --no-autostash, has it
    refuse that as well. A <name> in full is fetched into the ref it is then merged from, so no other fetch of this clone can
    come between the two; a plain one is merged as FETCH_HEAD has it. No tag comes along, as none comes with `git pull origin
    <name>`: one named like the branch would stand here from then on. No submodule comes along either (submodules_named).
    What stands in the checkout is looked at between the two (git_bounded), once the commit is known, and not in the <seconds>.
    The CompletedProcess of the half that ended it."""
    ref = re.sub("^refs/heads/", "refs/remotes/origin/", name)
    until = time.monotonic() + seconds
    try:
        r = _git_bounded(root, seconds, "fetch", "--no-tags", "origin", name if ref == name else "+%s:%s" % (name, ref))
        if r.returncode == 0:
            r = git_bounded(root, max(0.0, until - time.monotonic()), "merge", "--ff-only", "--no-overwrite-ignore",
                            "FETCH_HEAD" if ref == name else ref, settings=("-c", "merge.autoStash=false"))
    except NotRun as e:
        raise NotRun(re.sub("^git (?:fetch|merge) ", "git pull ", str(e))) from None
    return r


def submodules_named(root, old, new):
    """What submodules_behind reads after a move of the checkout from commit <old> to <new>, or one that ends so: for each
    submodule <new> names otherwise than <old> does, whatever its `ignore` setting, (its path from the top level, where it
    stands on disk, <new>'s commit of it, None where <new> holds none, whether <old> names one there). Where submodule.recurse is set, git's own switch
    and pull bring them along. No switch, pull, merge or replay here does, and specs-git.py names them then
    (submodules_named_after): git writes over a file an ignore rule hides in one, and takes no option that keeps it."""
    raw = nul_list(git(root, "diff-tree", "-r", "-z", "--raw", "--no-renames", "--no-abbrev", "--ignore-submodules=none", old, new))
    top, out = text(git(root, "rev-parse", "--show-toplevel")), []
    for entry, p in zip(raw[::2], raw[1::2]):
        before, after, _, wanted = entry.split(" ")[:4]
        if "160000" in (before[1:], after):
            out.append((p, os.path.join(top, p), wanted if after == "160000" else None, before == ":160000"))
    return out


def submodules_behind(named):
    """Two lists of paths of <named>, submodules_named's: those that do not stand at the commit named for them, one whose own
    cannot be read among them, and not one <old> names too that nobody has checked out here; and those that still stand
    where <new> holds none. It raises nothing."""
    out, gone = [], []
    for p, there, wanted, known in named:
        if not os.path.lexists(os.path.join(there, ".git")):
            if not known:
                out.append(p)
        else:
            try:
                stands = rev(there, "HEAD")
            except NotRun:
                stands = None
            if wanted is None:
                gone.append(p)
            elif stands != wanted:
                out.append(p)
    return out, gone


# One login question a run (workflows-core:specs-repo-git §3.2's *One login question a run*). git and ssh ask for a login by a
# window of whatever program the machine names, each call to origin again, and nobody may be there to answer. So while a call
# of a run is watched (one_question), the calls to origin may ask, as ever, until one comes back without a login; from then
# on every question is shut off, and a login that is stored still works, since each credential helper and each ssh key is
# still tried. It is decided here alone, where every call to origin passes, and never by a caller; and the settings go to
# those calls alone, never into this process's environment, since a commit signed with an ssh key asks for its passphrase too.
ASKING = None  # while one_question's block runs: [] while its calls may ask, then [how one came back without a login]
WAITED = 30  # seconds: the shortest cap of a call to origin made for itself; a call given less had the rest of another's
# What tells of it in git's own words, those git never translates, and in ssh's; of a login that was given and refused,
# git's, in English alone, so that in another language the next call asks once more, as it did before.
_NO_LOGIN = re.compile(rb"^fatal: (?:could not read (?:Username|Password) for '|unable to get password from user|credential helper ')"
                       rb"|^(?!remote: )(?:\S+: )?Permission denied \([\w,-]+\)\.\r?$", re.MULTILINE)
_LOGIN_REFUSED = re.compile(rb"^fatal: Authentication failed for '", re.MULTILINE)


def _without_login(r, seconds, bring):
    """How the call to origin <r>, given <seconds>, came back without a login, or None. "none": git or ssh was given none, or
    git was given one, by an askpass program it asked in this very call, that origin refused; a stored one refused is no
    question, and the first is still to come. "cap": the cap ended the call while a question can have stood open -- by git's log (Ran) an askpass program or a credential
    helper was still running, or an ssh, which asks by itself, had not been let in yet -- or git kept no log; not where the
    call had only the rest of another's cap (WAITED), or <bring>, a read git may fetch for, whose cap is always such a rest.
    Never what a call says in which a hook ran, since the hook can call another git: it runs once origin has let this machine
    in, save at a server that asks at the push itself. Nothing else counts: a network that is gone, a host nobody knows, a
    host key that is not known, for which a start says what to do and after which a login can work, a branch or a repository
    that is not there, a refused push. An ssh that is silent until the cap cannot be told from one whose window
    stands open, so it counts."""
    ran = getattr(r, "ran", None)
    if r.returncode == 0:
        return None
    if r.returncode == 124:
        waits = {what for what, code in ran.logins if code is None} - ({"ssh"} if ran.answered else set()) if ran else {"unknown"}
        return "cap" if waits and seconds >= WAITED and not bring else None
    if ran and ran.hooks:
        return None
    refused = _LOGIN_REFUSED.search(r.stderr) and ran and any(what == "askpass" for what, _ in ran.logins)
    return "none" if refused or _NO_LOGIN.search(r.stderr) else None


def _unasked(env):
    """<env>, None being this process's own, with git's questions and ssh's shut off: on a terminal, by an askpass program, by a
    credential helper that asks, and by ssh's own askpass program (OpenSSH 8.4 or newer)."""
    env = dict(os.environ if env is None else env, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="", SSH_ASKPASS_REQUIRE="never")
    n = env.get("GIT_CONFIG_COUNT") or "0"
    if n.isdigit():  # git runs with no other
        env.update({"GIT_CONFIG_COUNT": str(int(n) + 1), "GIT_CONFIG_KEY_" + n: "credential.interactive", "GIT_CONFIG_VALUE_" + n: "false"})
    return env


@contextlib.contextmanager
def one_question(shut=False):
    """While the block runs, a call to origin that comes back without a login (_without_login) shuts every question off for
    the calls after it; with <shut>, since an earlier call of the run came back so, they are off from the start. Yields a list:
    empty, or how that call came back, "none" or "cap", or "before"."""
    global ASKING
    before, ASKING = ASKING, ["before"] if shut else []
    try:
        yield ASKING
    finally:
        ASKING = before


@contextlib.contextmanager
def under_the_rule():
    """While the block runs, what another module of the family asks origin by itself, forge.py, asks as the run's own calls do:
    where questions are shut off, this process's environment says so, and is put back after it."""
    was, quiet = dict(os.environ), _unasked(None) if ASKING else {}
    os.environ.update(quiet)
    try:
        yield
    finally:
        for k in quiet:
            os.environ.pop(k, None) if k not in was else os.environ.update({k: was[k]})


def _git_bounded(root, seconds, *args, bring=False, settings=()):
    """git <args> at <root> as _command builds it, or as _bringing does with <bring>, capped at <seconds>, as
    workflows-core:bounded-run caps a call (spec §3.1 condition 4, §3.4 step 3, for the replay's). git runs in
    a session of its own -- a process group of its own -- with no stdin and its output captured; at
    the cap the whole group gets SIGTERM, and SIGKILL KILL_AFTER seconds later where any of it is left.
    Never subprocess.run(timeout=), whose kill reaches git alone and leaves its transport child, and
    any lock that child holds, behind. A SIGTERM, SIGHUP or SIGINT sent to this script meanwhile is
    recorded (_on_signal), never raised inside the wait: the loop looks for it between waits of 1 ms,
    doubled up to POLL, passes it on to the group the same way, and raises NotRun -- at the cap too,
    where it comes while the group is being ended. One sent while git starts is passed on once it has
    started, and one recorded before git starts raises NotRun with git never started. One that comes as
    git exits by itself, before the loop looks again, is left recorded and git's own result returned:
    the call has run to its end, and a push that landed is never reported as not pushed. Returns a
    CompletedProcess, its returncode 124 where the cap ended git, with a `ran` as git()'s has one (_called). Every call of
    the scripts' to origin is made here, so here a run stops asking for a login (one_question)."""
    cmd, env = _bringing(root, args) if bring else _command(root, args, None, settings)
    origin = bring or args[0] in ("fetch", "push", "ls-remote")
    if origin and ASKING:
        env = _unasked(env)
    r = _called(root, args, None, env, lambda e: _bounded(cmd, e, seconds, args))
    how = _without_login(r, seconds, bring) if origin and ASKING == [] else None
    if how:
        ASKING.append(how)
    return r


def _bounded(cmd, env, seconds, args):
    """git_bounded's wait on <cmd>, its `git <args>`, under <env>."""
    mine = {}
    for s in _SIGNALS:
        try:
            if signal.getsignal(s) is not _on_signal:  # inside replay, its handler records them already
                mine[s] = signal.signal(s, _on_signal)
        except ValueError:  # not the main thread: there is nothing to pass on
            pass

    def recorded():
        return _pending.pop(0) if _pending and not _held[0] else None

    def ended(signum):
        return "git %s ended by signal %d" % (args[0], signum)
    try:
        signum = recorded()
        if signum:
            raise NotRun(ended(signum))
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             start_new_session=True, env=env)
        deadline, pause = time.monotonic() + seconds, 0.001
        while True:
            signum = recorded()
            if signum:
                _end_group(p, signum)
                raise NotRun(ended(signum))
            try:
                out, err = p.communicate(timeout=max(0.0, min(pause, deadline - time.monotonic())))
            except subprocess.TimeoutExpired:
                if time.monotonic() >= deadline:
                    out, err = _end_group(p, signal.SIGTERM)
                    signum = recorded()
                    if signum:  # one that came while the group was being ended: the call ends by it
                        raise NotRun(ended(signum))
                    return subprocess.CompletedProcess(cmd, 124, out, err)
                pause = min(pause * 2, POLL)
                continue
            # git exited by itself: one recorded meanwhile stays recorded for the replay's next check
            return subprocess.CompletedProcess(cmd, p.returncode, out, err)
    finally:
        if _may_change(args, None):  # however the call ended: a pull the cap cut off may have written
            forget()
        for s, h in mine.items():
            signal.signal(s, signal.SIG_DFL if h is None else h)
        if mine:  # outside replay nothing else reads what was recorded
            del _pending[:]


def ref_transaction(root, branch, message=None):
    """git update-ref --stdin, one transaction on <branch> whose reflog entry is <message>, or names the
    replay where it is None, which move_branch drives line by line -- start, update, prepare, then commit
    or abort. start, prepare, commit and abort are each answered "<verb>: ok" on stdout; update draws no
    answer. Its stderr is never read: no reason is taken from git's text. Where the driver goes away
    while prepared, stdin closes and git aborts, releasing both locks."""
    return subprocess.Popen(["git", "-C", root, "-c", "core.quotePath=false", "update-ref", "--stdin", "-m",
                             "session-branch: replayed onto origin/" + branch if message is None else message],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)


def _tell(txn, lines):
    """<lines> to the transaction; the one answer they draw, or "" where it has ended."""
    try:
        txn.stdin.write(lines.encode("utf-8", "surrogateescape") + b"\n")
        txn.stdin.flush()
        return txn.stdout.readline().decode("utf-8", "replace").strip()
    except OSError:
        return ""
    finally:
        forget()  # a step can move a ref, and runs the reference-transaction hook


def _would_overwrite(root, old, tip):
    """The paths of the checkout at <root> that the move from <old> to <tip> must not write over, found
    from status_records with --ignored (every modified, staged, untracked and
    ignored path, a rename's original too) and diff-tree <old> <tip>, never from git's text: each such
    path the tip changes, each that stands where the tip needs a directory, and each inside a directory
    where the tip changes a file of that name. Sorted. read-tree -m -u refuses a modified or untracked
    path, but writes over an ignored file at a path the tip adds (git 2.43, measured): this check
    refuses ignored files too, on purpose, before anything moves, and is the only guard there. Added are what no status
    lists and read-tree takes all the same: what a repository of its own holds (own_lost), and a file whose name the disk takes
    for the tip's, though git spells it otherwise (_come_between). It is
    stricter than read-tree in one place, conservatively: a path whose staged or unstaged change
    already equals the tip's is refused too. One record is not counted: a change in the working tree alone to a file a
    filter driver applies to whose stat is what the index recorded (_stat_equal) -- a racily clean file, which the
    inert status compares without the filter: a file just put back, say."""
    changed = set(nul_list(git(root, "diff-tree", "-r", "-z", "--name-only", "--no-renames", old, tip)))
    dirty = set()
    records = list(status_records(root, "--ignored"))
    at = _from_top(root)
    maybe = filtered_paths(root, [at(r.path) for r in records if r.xy == " M"])
    recorded = _stat_equal(root, maybe) if maybe else set()
    for r in records:
        if r.xy == " M" and at(r.path) in recorded:
            continue
        dirty.add(r.path.rstrip("/"))
        if r.original:
            dirty.add(r.original.rstrip("/"))

    def above(path):
        return {path.rsplit("/", n)[0] for n in range(1, path.count("/") + 1)}
    needed = set().union(*(above(c) for c in changed))
    named = {d for d in dirty if d in changed or d in needed or above(d) & changed}
    more = [*own_lost(root, sorted(changed), [tip]), *_come_between(root, *_sides(root, old, tip))]
    return sorted(named | {p for p in more if not (above(p) | {p}) & named})


def _come_between(root, has, goes):
    """Right before read-tree carries the checkout from one commit to another (<has>, <goes>: _sides'), the files that stand
    where the move writes over or takes away without a word what an ignore rule hides, git refusing any other: at a path
    <goes> alone has, on the way to one, or in a folder in its place. None is there but by somebody's hand, since every
    change was refused before anything moved (_would_overwrite), save a file of <has>, which the move itself takes away,
    under this name or, on a disk that takes upper and lower case for one, another. A submodule's folder is git's to leave
    as it is. Sorted; no git call."""
    def files(p):
        full = os.path.join(root, p)
        try:
            on_way = _folder_link(root, p)
        except OSError:  # a folder that cannot be looked into: nothing in it can be written over either
            return []
        if on_way is not None:
            return [on_way]
        if not os.path.isdir(full) or os.path.islink(full):
            return [p] if os.path.lexists(full) else []
        return [os.path.relpath(os.path.join(at, x), root) for at, inner, names in os.walk(full)
                for x in names + [i for i in inner if os.path.islink(os.path.join(at, i))]]

    def one(p):
        try:
            st = os.lstat(os.path.join(root, p))
        except OSError:
            return None
        return st.st_dev, st.st_ino
    there = {x for p, at in goes.items() if at and at[0] != "160000" and not has[p] for x in files(p) if not has.get(x)}
    known = {one(p) for p in has if has[p]} if there else ()
    return sorted(x for x in there if one(x) not in known)


def _ref_refusal(root, branch, old, here):
    """Why a move of <branch> from <old> failed, read from refs and files: "branch-moved" where the branch
    no longer holds <old>; else "locked" naming the first that stands of HEAD.lock (where the checkout
    stands on the branch, the move locks HEAD too) and refs/heads/<branch>.lock -- the locks a driver
    killed outright leaves (spec §3.4); else "branch-moved"."""
    if rev(root, "refs/heads/" + branch) == old:
        for shown, full in git_paths(root, *(["HEAD.lock"] if here else []), "refs/heads/%s.lock" % branch):
            if os.path.lexists(full):
                return {"reason": "locked", "path": shown}
    return {"reason": "branch-moved", "path": None}


def _undo_partial(root, old, tip):
    """After read-tree -m -u <old> <tip> failed, put back what it wrote before it stopped: it checks every
    path before it writes one, but a write can still fail midway -- a read-only folder -- after others
    were written (measured), and it writes the index only where it succeeds, so the index still holds
    <old>'s entries. Every path <old> and <tip> differ on was clean before it ran (_would_overwrite named
    none), so each whose working copy is now <tip>'s version -- or now missing, where <tip> lacks it --
    was written there by read-tree, and is put back as <old> holds it (_put_back); a working copy
    holding anything else is left as it is, for _would_overwrite to name, and so is one somebody changed
    after that look: no path is touched that _Look bars. A path the index marks skip-worktree and that is
    not on disk was not written, and is passed over. Every other path is tried before a failure is raised:
    NotRun, naming the first that could not be put back and how many more -- one in whose way or place
    something else stands, and one left though a mark hides it from status, among them. Only where read-tree
    stopped before it wrote the index: move_branch tells the two apart. A path a filter driver applies to
    cannot be read without it: one whose file is not as the index recorded it (_as_recorded) was written by
    read-tree where it is gone, or where the filter makes <tip>'s version of it (_filter_stores, which runs
    it, as putting the file back does); where the filter fails, that is not told, and is a failure. Plain git
    puts it back (restore, which runs the filter) once each attributes file is <old>'s again. The index is not
    touched, so what somebody staged stays. The window left is the instant before a file is opened, or the
    start of the git restore that writes a filtered one."""
    had, goes = _sides(root, old, tip)
    paths, tags = sorted(had), {}
    for i in range(0, len(paths), 500):
        tags.update((r[2:], r[:1]) for r in nul_list(git(root, "ls-files", "-v", "-z", "--", *_literals(paths[i:i + 500]))))
    paths = [p for p in paths if tags.get(p) not in ("S", "s") or os.path.lexists(os.path.join(root, p))]
    look, failed, back = _Look(root), [], []
    look.note(paths)

    def tried(path, step):
        try:
            step()
        except (OSError, NotRun) as e:
            failed.append((path, (e.strerror or str(e)) if isinstance(e, OSError) else str(e)))

    def written(path):
        """Whether what the look found at <path> is read-tree's doing."""
        if path in recorded:
            return False
        if look.missing(path):  # a filter that fails stops git once it has taken the old file away
            return goes[path] is None or path in filtered
        if goes[path] is None or not look.has_mode(path, goes[path][0]):
            return False
        ask = _filter_stores if path in filtered and not os.path.islink(os.path.join(root, path)) else _link_aware_blob
        return ask(root, path) == goes[path][1]

    def free(path):
        why = look.barred(path, had[path])
        if why and why[0] and (not why[1] or tags.get(path, "H") != "H"):  # what _would_overwrite does not name, or not why
            raise NotRun(why[0])
        return why is None

    def put(path):
        if had[path] and (path in filtered or filtered_paths(root, [path])):  # by an attributes file put back before it
            restore(path)
        else:
            _put_back(root, old, path, had[path] and had[path][0], free=lambda: free(path))

    def restore(path):
        if not free(path):
            return
        r = git(root, "restore", "--source=" + old, "--worktree", "--ignore-skip-worktree-bits", "--", ":(literal)" + path,
                check=False)
        if r.returncode != 0:
            raise _refused(r, "")
        # Many a git, Debian's and Ubuntu's among them, compares times by whole seconds: a file put back within the
        # second of the one its index entry records, with that one's size and inode, passes for it, and the refresh
        # that follows leaves the entry its old times, by which _stat_equal calls the file changed. Two seconds
        # back, it is read again.
        full = os.path.join(root, path)
        st = os.lstat(full)
        os.utime(full, ns=(st.st_atime_ns, st.st_mtime_ns - 2 * 10 ** 9), follow_symlinks=False)

    filtered = set(filtered_paths(root, paths))
    recorded = _as_recorded(root, sorted(filtered))
    for p in paths:
        tried(p, lambda: written(p) and back.append(p))
    # What <old> lacks first, since it can stand in the way; then the attributes files, and the filtered ones last: which
    # driver runs on a file is theirs to say.
    for p in sorted(back, key=lambda p: (had[p] is not None, p in filtered, posixpath.basename(p) != ".gitattributes")):
        tried(p, lambda: put(p))
    if failed:
        path, why = failed[0]
        raise NotRun("read-tree stopped partway from %s to %s, and %s could not be put back (%s)%s"
                     % (old, tip, path, why, ", nor could %d more" % (len(failed) - 1) if failed[1:] else ""))


def _link_aware_blob(root, path):
    """The blob id git would store for the working copy of <path>, a symbolic link's its own text's (worktree_blob), or
    None where nothing stands there, and None where a folder on <path> is a link (_folder_link) -- a link the tip put
    there, which the undo removes before it puts <path> back under a real folder."""
    return worktree_blob(root, path) if _folder_link(root, path) is None else None


def _put_back(root, old, path, mode, folders=None, free=None):
    """<path> as <old> holds it, in <mode> (<old>'s, as ls-tree prints it): a symbolic link as a link, a
    file executable exactly where its mode is 100755 -- write_from writes the default mode, and an
    executable put back without its bit reads as the user's change. <mode> None: <old> lacks the path,
    so it is removed, and with it each folder <old> lacks that it leaves empty: <folders>, where given, are those it has,
    since asking git of each takes a call. <free> is write_from's, asked right before a removal too."""
    if mode in (None, "120000"):  # never write through a link the tip made: _remove_file removes a link
        if free is not None and not free():
            return
        _remove_file(root, path)
    if mode is None:
        d = os.path.dirname(path)
        while (d and (blob(root, old, d) is None if folders is None else d not in folders) and _real_dir(root, d)
               and not os.listdir(os.path.join(root, d))):
            try:
                os.rmdir(os.path.join(root, d))
            except OSError:  # not empty any more
                break
            d = os.path.dirname(d)
        return
    if mode == "120000":
        fd = _parent_fd(root, path, create=True)
        try:
            target = os.fsdecode(git(root, "cat-file", "blob", "%s:%s" % (old, path)).stdout)
            if os.symlink in os.supports_dir_fd:
                os.symlink(target, path.rsplit("/", 1)[-1], dir_fd=fd)
            else:
                os.symlink(target, os.path.join(root, path))
        finally:
            os.close(fd)
            forget()
        return
    write_from(root, old, path, executable=(mode == "100755"), free=free)


def _real_dir(root, path):
    """True where <path> and every folder above it under <root> is a folder and none is a symbolic link."""
    here = root
    for seg in path.split("/"):
        here = os.path.join(here, seg)
        try:
            if not stat.S_ISDIR(os.lstat(here).st_mode):
                return False
        except OSError:
            return False
    return True


def move_branch(root, branch, old, tip, here, message=None):
    """Spec §3.4 steps 1 and 2: move refs/heads/<branch> from <old> to <tip>. None where it moved, else
    the refusal, with nothing moved -- its reason read from exit codes, refs and files, never from git's
    text (Review Focus 8). A path named is given as git_paths shows it. <message> is the reflog's
    (ref_transaction): the replay's where None.
    <here>, the checkout at <root> standing on the branch: update-index -q --refresh first, so a file
    rewritten with the same bytes does not fail read-tree as not up to date (a failure: "locked", the
    index.lock named); then "would-overwrite" where _would_overwrite names any path, before anything
    moves -- the one guard of an ignored file, which read-tree -m -u would write over; then one
    transaction (ref_transaction): start, update <tip> <old>, prepare, which takes HEAD's and the
    branch's locks and fails where the branch is no longer <old> or a lock stands (_ref_refusal); then,
    where something came between that look and here (_come_between), the look again, and its answer; then
    read-tree -m -u <old> <tip>, the two-tree merge that carries the checkout's index and files to <tip>
    and keeps the user's staged, unstaged and untracked changes as they are, then commit. Where read-tree
    exits non-zero, what it wrote is put back while the transaction still holds its locks -- by
    read-tree -m -u <tip> <old> where the index already moved on a path the move changes (diff-index
    --cached <old>: read-tree killed after its index write), else by _undo_partial -- then abort, and
    the reason is what the checkout shows: "locked" where the index.lock stands,
    "would-overwrite" where a path is in the way, else "cannot-move". Where commit fails after read-tree
    succeeded -- its answer is not "ok" and the branch does not hold <tip> -- read-tree -m -u <tip> <old>
    puts the index and files back: "branch-moved". Neither way back is taken where a file came between
    (_come_between), as where git refuses it: NotRun, naming it, and the file stays.
    <here> is the caller's word that the checkout stands on the branch, which it checks twice: HEAD must
    be refs/heads/<branch> (symbolic-ref -q HEAD) before anything is looked at, and again once prepare
    succeeded -- which locks HEAD exactly where HEAD names the branch, so that second look cannot race
    a switch. Where either look finds another branch or a detached HEAD: "checkout-moved", aborted with
    nothing moved, never read-tree on a checkout the branch is not under.
    Not <here>: refused "checked-out" where a worktree has the branch checked out, naming it; else the
    same transaction without read-tree -- start, update, prepare (its failure read by _ref_refusal), then
    checked_out_at once more, under the branch's lock, before commit: where a worktree now has the
    branch checked out, abort, "checkout-moved" where that worktree is this checkout, else
    "checked-out" naming it. What remains is the window between that last look and commit, one pipe
    write wide, in which a switch onto the branch would leave that checkout's HEAD on <tip> with its
    index and files on <old>: a switch takes HEAD's lock, never the branch's, so nothing here can hold
    it off."""
    ref = "refs/heads/" + branch
    if not here:
        where = checked_out_at(root, branch)
        if where:
            return {"reason": "checked-out", "path": where[0]}
        top = text(git(root, "rev-parse", "--show-toplevel"))
        txn = ref_transaction(root, branch, message)
        try:
            if _tell(txn, "start") != "start: ok" or _tell(txn, "update %s %s %s\nprepare" % (ref, tip, old)) != "prepare: ok":
                txn.stdin.close()
                txn.wait()  # its locks released before they are looked for
                return _ref_refusal(root, branch, old, here)
            where = checked_out_at(root, branch)
            if where:
                _tell(txn, "abort")
                if any(same_folder(w, top) for w in where):
                    return {"reason": "checkout-moved", "path": None}
                return {"reason": "checked-out", "path": where[0]}
            if _tell(txn, "commit") != "commit: ok" and rev(root, ref) != tip:
                txn.stdin.close()
                txn.wait()
                return _ref_refusal(root, branch, old, here)
            return None
        finally:
            try:
                txn.stdin.close()
            except OSError:
                pass
            txn.wait()
    if git(root, "symbolic-ref", "-q", "HEAD", check=False).stdout.strip() != ref.encode():
        return {"reason": "checkout-moved", "path": None}
    lock, lock_full = git_paths(root, "index.lock")[0]
    if git(root, "update-index", "-q", "--refresh", check=False).returncode != 0:
        return {"reason": "locked", "path": lock}
    paths = _would_overwrite(root, old, tip)
    if paths:
        return {"reason": "would-overwrite", "path": paths[0], "paths": paths}
    had, goes = _sides(root, old, tip)

    def back():
        """The checkout, which read-tree carried to <tip>, taken back to <old>."""
        came = _come_between(root, goes, had)
        if came or git(root, "read-tree", "-m", "-u", tip, old, check=False).returncode != 0:
            raise NotRun("%s stays at %s, but the checkout's index and files moved to %s and could not be put back%s"
                         % (branch, old, tip, ": %s was made meanwhile, and is left as it stands" % came[0] if came else ""))
    txn = ref_transaction(root, branch, message)
    try:
        if _tell(txn, "start") != "start: ok" or _tell(txn, "update %s %s %s\nprepare" % (ref, tip, old)) != "prepare: ok":
            txn.stdin.close()
            txn.wait()  # its locks released before they are looked for
            return _ref_refusal(root, branch, old, here)
        if git(root, "symbolic-ref", "-q", "HEAD", check=False).stdout.strip() != ref.encode():
            _tell(txn, "abort")  # HEAD names another branch, or none: prepare locked no HEAD, nothing is moved
            return {"reason": "checkout-moved", "path": None}
        paths = _would_overwrite(root, old, tip) if _come_between(root, had, goes) else []
        if paths:
            _tell(txn, "abort")
            return {"reason": "would-overwrite", "path": paths[0], "paths": paths}
        if git(root, "read-tree", "-m", "-u", old, tip, check=False).returncode != 0:
            # under the transaction's locks, so no commit lands meanwhile; by evidence, not the exit code:
            # a read-tree killed just after it wrote the index (it writes the files first) has carried
            # both to <tip>, and only the reverse merge puts both back -- _undo_partial alone would leave
            # the files on <old> and the index on <tip>. What somebody staged meanwhile is no such evidence
            if _index_moved(root, had, goes)[1]:
                back()
            else:
                _undo_partial(root, old, tip)
                # a file put back carries new times: refreshed, so it does not read as in the way of the move
                git(root, "update-index", "-q", "--refresh", check=False)
            _tell(txn, "abort")
            if os.path.lexists(lock_full):
                return {"reason": "locked", "path": lock}
            paths = _would_overwrite(root, old, tip)
            if paths:
                return {"reason": "would-overwrite", "path": paths[0], "paths": paths}
            return {"reason": "cannot-move", "path": None}
        if _tell(txn, "commit") != "commit: ok" and rev(root, ref) != tip:  # the ref decides, not an answer lost
            back()
            return {"reason": "branch-moved", "path": None}
        return None
    finally:
        try:
            txn.stdin.close()
        except OSError:
            pass
        txn.wait()


def drop_ahead(root, branch, default, default_ref):
    """specs-repo-git §6's drop-ahead, which a person runs by the line an end printed: the local default branch <default>,
    which the checkout stands on, moved back to <default-ref>, where every commit that drops is one of session files alone
    and the session branch <branch> holds each change of theirs (ahead_unheld) -- read here, since what the line rested on
    can be an hour old and other runs have made commits since. Inside §8.3's lift and put-back, and by move_branch, so a
    commit made meanwhile, and a file the move would write over, stop it with nothing moved.
    {dropped: the commits, oldest first, was: <default>'s old tip, refused: None, or {reason, path, paths, sha, branch} and
    nothing moved, put_back: None, or why the session files could not be put back}."""
    out = {"dropped": [], "was": None, "refused": None, "put_back": None}

    def refuse(reason, **more):
        return dict(out, refused=dict({"reason": reason, "path": None}, **more))
    r = git(root, "symbolic-ref", "-q", "HEAD", check=False)
    if text(r) != "refs/heads/" + default:
        return refuse("not-standing", branch=text(r)[len("refs/heads/"):] or None)
    onto, old, tip = rev(root, default_ref), rev(root, "HEAD"), rev(root, "refs/heads/" + branch)
    if onto is None or old is None:
        raise NotRun("no such ref: %s" % (default_ref if onto is None else "refs/heads/" + default))
    commits, other = push_scope(root, old, onto)
    if not commits:
        return out
    if other:
        return refuse("not-session", sha=other)
    if tip is None:
        return refuse("no-branch")
    stands = _in_progress(root) or next(({"reason": "checked-out", "path": w} for w in checked_out_at(root, branch)), None)
    if stands:
        return refuse(**stands)
    unheld = ahead_unheld(root, tip, default_ref)
    if unheld:
        return refuse("unheld", paths=sorted(unheld))
    lifted, refused = lift(root, branch), None
    held = lifted["unpreserved"]
    try:
        if not held:
            refused = move_branch(root, default, old, onto, True, "session-branch: dropped %d commit(s) whose files are on %s" % (
                len(commits), branch))
    finally:
        if lifted["lifted"] or not held:  # one saved while the others were lifted: those come back
            try:
                put_back(root, branch, default_ref)
            except (NotRun, OSError) as e:
                out["put_back"] = str(e)
    if held:
        return refuse("unpreserved", paths=held)
    return dict(out, refused=refused) if refused else dict(out, dropped=commits, was=old)


def _in_progress(root):
    """Spec §3.1 condition 5 for the worktree at <root>: "in-progress" naming the first marker of a
    rebase, merge, cherry-pick or revert that stands (IN_PROGRESS), or the first path an unmerged index
    holds -- a stash pop that stopped on a conflict leaves no marker, and its unmerged index fails the
    refresh as no lock does; "locked" naming the index.lock where one stands; else None. Each path is
    relative to the checkout's top level where it lies inside it (".git/MERGE_HEAD", an unmerged
    file's own path), else absolute (git_paths)."""
    *markers, (lock, lock_full) = git_paths(root, *IN_PROGRESS, "index.lock")
    for shown, full in markers:
        if os.path.lexists(full):
            return {"reason": "in-progress", "path": shown}
    unmerged = nul_list(git(root, "ls-files", "-u", "-z"))
    if unmerged:
        return {"reason": "in-progress", "path": unmerged[0].split("\t", 1)[1]}
    if os.path.lexists(lock_full):
        return {"reason": "locked", "path": lock}
    return None


def _porcelain_line(out, ref):
    """The status line push --porcelain printed for <ref> -- "<flag>\\t<from>:<to>\\t<summary>", the summary, which can
    hold a server's own text, as quoted() gives it -- or None."""
    for line in out.decode("utf-8", "surrogateescape").split("\n"):
        fields = line.split("\t")
        if len(fields) >= 3 and fields[1].rpartition(":")[2] == ref:
            return "\t".join(fields[:2] + [quoted("\t".join(fields[2:]), ())])
    return None


def _moves(recorded):
    """Spec §3.7's register moves, from the numbers maps of each attempt that moved the branch, oldest
    first: for each slug those maps rebuilt, each origin whose number on the last of their tips
    (after) differs from the one it had on origin's branch in the first of them that holds it there
    (side "remote": a number a teammate already saw) or in the run's own commits in the first of them
    that rebuilt the slug (side "run": a number this run's report already cites). The run's side is
    left out where its number is the remote's, which already says so. Ordered by slug, origin and side."""
    out = []
    for slug in sorted({s for n in recorded for s in n["after"]}):
        held = [n for n in recorded if slug in n["after"]]
        first_run = held[0]["before_run"].get(slug, {})
        for origin, to in sorted(held[-1]["after"][slug].items()):
            remote = next((n["before_remote"][slug][origin] for n in held
                           if origin in n["before_remote"].get(slug, {})), None)
            for side, number in (("remote", remote), ("run", first_run.get(origin))):
                if number is not None and number != to and not (side == "run" and number == remote):
                    out.append({"slug": slug, "origin": origin, "side": side, "from": number, "to": to})
    return out


def replay(root, branch, register_rebuild=None, set_upstream=False, attempts=3, fetch_seconds=60, push_seconds=60):
    """Spec §3.1, §3.4 and §3.5: settle a rejected session-file push of <branch>, the default branch or
    a plugin branch, in session-branch mode off (the caller's conditions 1 and 2). At most <attempts>
    attempts, each: fetch origin's <branch> into refs/remotes/origin/<branch>, no tags (git_bounded,
    <fetch_seconds>; "fetch-failed"); refuse "cannot-replay" where replay_ok says no, as _in_progress
    says, "push-scope" naming the first commit push_scope fails among those the branch holds and
    origin's lacks, and "checked-out" naming another worktree that has the branch checked out. Where
    origin's holds every commit of the branch, a branch strictly behind is moved onto origin's and
    nothing is pushed. Otherwise the commits are replayed onto origin's (replay_commits; its refusal
    stands) and the branch moved onto the tip (move_branch; the checkout with it where it stands on
    the branch, which is read again just before the move, never trusted from before the replay); where
    every commit was dropped, that tip is origin's and nothing is pushed; else,
    only then, the tip is pushed (git_bounded, <push_seconds>): pushed where push exits 0; a
    "[rejected]" status line, origin having moved on meanwhile, starts the next attempt from the moved
    branch; anything else -- "[remote rejected]" included (Review Focus 7) -- ends the run, its line
    left for specs-repo-git §4 step 6 to classify. After a push, <set_upstream> sets the upstream a
    push from a commit id does not set; a failure is reported and changes nothing else.
    Returns {moved: an attempt moved the branch; pushed; attempts: how many began; replayed, dropped:
    those of the replay the branch was last moved onto; tip: the commit it was last moved onto, or the
    one it stood on where origin's already held it, else None; porcelain: the status line the last
    attempt's push printed for the branch, or None where that attempt made no push or its push printed
    none -- each attempt starts it at None, so an earlier attempt's "[rejected]" never outlives a later
    attempt that found nothing left to push; moves; upstream_error: None or git's first line; refused: None, or {reason
    (REFUSALS), path} and for would-overwrite paths}.
    refused.path: for would-overwrite, a path of the checkout; for in-progress and locked, a marker,
    lock or unmerged file, relative to the checkout's top level where it lies inside it
    (".git/MERGE_HEAD", ".git/index.lock", ".git/refs/heads/<b>.lock") and absolute where it does not (a
    linked worktree's own git directory, or the common one); for push-scope the commit; for checked-out
    the other worktree's path; for conflict and register-rebuild what replay_commits names; None for
    fetch-failed, cannot-replay, branch-moved, cannot-move and checkout-moved.
    moves: one entry {slug, origin, side, from, to} per finding a register rebuild renumbered (spec
    §3.7, _moves). Across a race, from is the number the finding had when this run first met it, never
    a later attempt's: a teammate's ("remote") as origin's register numbered it at the first attempt
    whose fetch brought it, and this run's own ("run") as its own commits numbered it before any replay
    -- the number this run's report already cites; to is its number on the tip the branch stands on.
    SIGTERM, SIGHUP and SIGINT are recorded for the whole call (_on_signal) and acted on between calls:
    the fetch or push running is ended at once (git_bounded), any other call runs to its end first, and
    a move or the upstream's configuration write is held until it is done (_signals_held); one no later
    call acts on is dropped, the result standing. Any exception once the branch moved, a signal included,
    is raised as Partial carrying that result; a signal before any move as NotRun."""
    previous = {}
    for s in _SIGNALS:
        try:
            previous[s] = signal.signal(s, _on_signal)
        except ValueError:  # not the main thread: the caller's own handling stands
            pass
    del _pending[:]
    ref, remote = "refs/heads/" + branch, "refs/remotes/origin/" + branch
    result = {"moved": False, "pushed": False, "attempts": 0, "replayed": [], "dropped": [], "tip": None,
              "porcelain": None, "moves": [], "upstream_error": None, "refused": None}
    recorded = []
    try:
        try:
            if rev(root, ref) is None:
                raise NotRun("no such branch: %s" % branch)
            top = text(git(root, "rev-parse", "--show-toplevel"))
            for attempt in range(1, attempts + 1):
                result["attempts"] = attempt
                result["porcelain"] = None  # the last attempt's push alone: see the docstring
                fetched = fetch(root, fetch_seconds, "--no-tags", "origin", "+%s:%s" % (ref, remote), refs=(ref, remote))
                if fetched.returncode != 0:
                    result["refused"] = {"reason": "fetch-failed", "path": None}
                    break
                refused = None if replay_ok(root) else {"reason": "cannot-replay", "path": None}
                refused = refused or _in_progress(root)
                old, onto = rev(root, ref), rev(root, remote)
                if refused is None:
                    why = unlooked(root, old)  # ahead of the replay, whose commits have other names
                    if why:
                        raise NotRun(why)
                    commits, failed = push_scope(root, old, onto)
                    if failed:
                        refused = {"reason": "push-scope", "path": failed}
                if refused is None:
                    where = checked_out_at(root, branch)
                    here = any(same_folder(w, top) for w in where)
                    others = [w for w in where if not same_folder(w, top)]
                    if others:
                        refused = {"reason": "checked-out", "path": others[0]}
                if refused:
                    result["refused"] = refused
                    break
                if commits:
                    got = replay_commits(root, onto, commits, register_rebuild)
                    if got["refused"]:
                        result["refused"] = got["refused"]
                        break
                else:  # origin's holds every commit the branch does
                    got = {"tip": onto, "replayed": [], "dropped": [], "numbers": None}
                tip = got["tip"]
                _act_on_signal()  # one recorded since the last call returned: nothing moves
                with _signals_held():  # a signal waits until the branch and the checkout agree, and the result says so
                    if tip != old:
                        # where the checkout stands is read again here, not trusted from before the replay,
                        # which a register rebuild can stretch to seconds: a checkout another session switched
                        # off the branch meanwhile leaves it to update-ref alone (move_branch checks HEAD too)
                        here = any(same_folder(w, top) for w in checked_out_at(root, branch))
                        refused = move_branch(root, branch, old, tip, here)
                        if refused is None:
                            result["moved"] = True
                            if got["numbers"]:
                                recorded.append(got["numbers"])
                    if refused is None:
                        result.update(tip=tip, replayed=got["replayed"], dropped=got["dropped"])
                if refused:
                    result["refused"] = refused
                    break
                if tip == onto:  # nothing is left that origin's lacks
                    break
                p = git_bounded(root, push_seconds, "push", "--porcelain", "origin", "%s:%s" % (tip, ref))
                result["porcelain"] = _porcelain_line(p.stdout, ref)
                if p.returncode == 0:
                    result["pushed"] = True
                    break
                fields = (result["porcelain"] or "").split("\t")
                if len(fields) < 3 or not fields[2].startswith("[rejected]"):
                    break
            if result["pushed"] and set_upstream:
                with _signals_held():  # a configuration write: a git killed midway leaves config.lock
                    r = git(root, "branch", "--set-upstream-to=origin/" + branch, branch, check=False)
                    if r.returncode != 0:
                        lines = quoted(r).splitlines()
                        result["upstream_error"] = lines[0] if lines else "git branch exited %d" % r.returncode
            result["moves"] = _moves(recorded)
        except Exception as e:
            with _signals_held():  # the partial result is built whole; the exception raised goes on
                if isinstance(e, _Signalled):
                    message = "ended by signal %d" % e.args[0]
                else:
                    message = str(e) if isinstance(e, NotRun) else "%s: %s" % (type(e).__name__, e)
                if not result["moved"]:
                    if isinstance(e, _Signalled):
                        raise NotRun(message) from e
                    raise
                try:
                    result["moves"] = _moves(recorded)
                except Exception:
                    pass
                raise Partial(message, result) from e
    finally:
        for s, h in previous.items():
            signal.signal(s, signal.SIG_DFL if h is None else h)
        # what is left recorded is dropped: a second signal, or one no later call acted on -- it came after the
        # last call returned, or as the push exited by itself with no call after it. The result stands, since
        # all it reports has happened; a signal after this meets the caller's own handling
        del _pending[:]
    return result


def selftest():
    """Every rule this script carries, on repositories built at run time."""
    failures = []
    me = os.path.abspath(__file__)
    os.environ["GIT_CONFIG_GLOBAL"] = os.devnull
    os.environ["GIT_CONFIG_NOSYSTEM"] = "1"
    os.environ.pop("GIT_USER_INITIALS", None)
    devnull = subprocess.DEVNULL

    def check(ok, what):
        if not ok:
            failures.append(what)

    class Repo:
        def __init__(self, path):
            self.path = path

        def git(self, *args, check=True, env=None):
            r = subprocess.run(["git", "-C", self.path, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               env=dict(os.environ, **(env or {})))
            if check and r.returncode != 0:
                raise AssertionError("git %s: %s" % (" ".join(args), r.stderr.decode("utf-8", "replace")))
            return r.stdout.decode("utf-8", "surrogateescape").strip()

        def configure(self):
            self.git("config", "user.email", "t@example.invalid")
            self.git("config", "user.name", "t")
            self.git("config", "commit.gpgsign", "false")
            self.git("config", "maintenance.auto", "false")

        def write(self, rel, body, append=False):
            full = os.path.join(self.path, rel)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "a" if append else "w", encoding="utf-8", newline="") as fh:
                fh.write(body)

        def add(self, rel, e, eol="\n"):
            """Append an entry as a run appends it: after one empty line, in the file's line endings."""
            self.write(rel, ("\n" + e).replace("\n", eol), append=True)

        def read(self, rel):
            full = os.path.join(self.path, rel)
            if not os.path.exists(full):
                return None
            with open(full, encoding="utf-8", newline="") as fh:
                return fh.read()

        def commit_all(self, message):
            self.git("add", "-A")
            self.git("commit", "-q", "-m", message)

        def run(self, *args, env=None):
            r = subprocess.run([sys.executable, me, "--specs", self.path, *args], stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, env=dict(os.environ, **(env or {})))
            if r.returncode != 0:
                return {"_rc": r.returncode, "_err": r.stderr.decode("utf-8", "replace")}
            return json.loads(r.stdout)

        def state(self):
            return (self.git("status", "--porcelain", "-z", "--untracked-files=all"), self.git("ls-files", "-s"),
                    self.git("rev-parse", "HEAD"), self.git("symbolic-ref", "-q", "HEAD", check=False))

    FB = "specifications/PRD-A-1-x/dev-workflows/A-1-feedback.md"

    def entry(date, command, body):
        """A feedback-emission §1 entry, as a run appends it to FB. Two of one day and one command
        share every line but their id and their prose, as two real ones do: the shape git's union
        driver fused into one."""
        slug = re.sub(r"[^a-z0-9]+", "-", body.lower()).strip("-")
        return ("## %s — %s — missing-capability\n"
                "\n"
                "```yaml\n"
                "id: A-1-%s-%s\n"
                "date: %s\n"
                "command: %s\n"
                "plugin_version: 4.40.0\n"
                "origin: auto\n"
                "author: t@example.invalid\n"
                "category: missing-capability\n"
                "impact: friction\n"
                "```\n"
                "\n"
                "**Friction:** %s\n" % (date, command, command.lstrip("/"), slug, date, command, body))

    def today(body):
        """An entry a /implement run appends to FB today."""
        return entry("2026-10-28", "/implement", body)

    def count(text, e):
        """How often the entry <e> stands whole in <text>; git show drops a file's final newline."""
        return (text or "").count(e.rstrip("\n"))

    SEED = ("---\ntype: dev-workflows-feedback\nprd: A-1\nslug: x\n---\n\n"
            + entry("2026-10-01", "/implement", "e0 first"))

    def world(tmp):
        """A bare remote whose pre-receive hook refuses main unless ALLOW_MAIN is set, and two clones."""
        seed = Repo(os.path.join(tmp, "seed"))
        subprocess.run(["git", "init", "-q", "-b", "main", seed.path], check=True)
        seed.configure()
        seed.write("specifications/PRD-A-1-x/prd.md", "# PRD\n")
        seed.write(FB, SEED)
        seed.commit_all("base")
        remote = os.path.join(tmp, "remote.git")
        subprocess.run(["git", "clone", "-q", "--bare", "-c", "maintenance.auto=false", seed.path, remote], check=True, stdout=devnull, stderr=devnull)
        hook = os.path.join(remote, "hooks", "pre-receive")
        with open(hook, "w") as fh:
            fh.write('#!/bin/sh\nwhile read o n r; do\n'
                     '  if [ "$r" = refs/heads/main ] && [ -z "$ALLOW_MAIN" ]; then echo "protected" >&2; exit 1; fi\n'
                     'done\nexit 0\n')
        os.chmod(hook, 0o755)
        clones = []
        for name in ("a", "b"):
            path = os.path.join(tmp, name)
            subprocess.run(["git", "clone", "-q", remote, path], check=True, stdout=devnull, stderr=devnull)
            r = Repo(path)
            r.configure()
            clones.append(r)
        return remote, clones[0], clones[1]

    def merge_on_remote(tmp, remote, branch, how):
        """Land <branch> on the remote's main as a merged pull request would: 'merge' or 'squash'."""
        m = Repo(os.path.join(tmp, "maint"))
        if not os.path.exists(m.path):
            subprocess.run(["git", "clone", "-q", remote, m.path], check=True, stdout=devnull, stderr=devnull)
            m.configure()
        m.git("fetch", "-q", "origin")
        m.git("checkout", "-q", "-B", "main", "origin/main")
        if how == "merge":
            m.git("merge", "-q", "--no-ff", "origin/" + branch, "-m", "Merge pull request")
        else:
            m.git("merge", "-q", "--squash", "origin/" + branch)
            m.git("commit", "-q", "-m", "Squashed pull request")
        m.git("push", "-q", "origin", "main", env={"ALLOW_MAIN": "1"})

    def scenarios():
        # ---- an accented name, which git on macOS composes where a read of trees is given it: held decomposed, or on disk so
        with tempfile.TemporaryDirectory() as tmp:
            r, rel = Repo(tmp), "specifications/PRD-A-1-a\u0304da\u030ci/prd.md"
            r.git("init", "-q", "-b", "main"), r.configure(), r.git("config", "core.precomposeunicode", "true")
            r.write("x.txt", "x\n"), r.commit_all("one")
            r.git("-c", "core.precomposeunicode=false", "update-index", "--add", "--cacheinfo", "100644,%s,%s" % (r.git("rev-parse", "HEAD:x.txt"), rel)), r.git("commit", "-q", "-m", "two")
            check([x.split("\t")[1] for x in nul_list(git(tmp, "ls-tree", "-z", "HEAD", "--", rel))] == [rel], "decomposed: ls-tree finds it")
            check(git(tmp, "cat-file", "blob", "HEAD:" + rel, check=False).stdout == b"x\n" and git(tmp, "cat-file", "-t", "HEAD:" + rel, check=False).returncode == 0, "decomposed: cat-file reads it")
            composed, asked = "docs/\u00e9.md", "docs/e\u0301.md"
            r.git("-c", "core.precomposeunicode=false", "update-index", "--add", "--cacheinfo", "100644,%s,%s" % (r.git("rev-parse", "HEAD:x.txt"), composed)), r.git("commit", "-q", "-m", "three")
            if r.git("ls-tree", "HEAD", "--", asked):  # a git that composes, as macOS's does
                check(len(nul_list(git(tmp, "ls-tree", "-z", "HEAD", "--", asked))) == 1 and git(tmp, "cat-file", "blob", "HEAD:" + asked, check=False).stdout == b"x\n", "composed in the tree, decomposed on disk: found as before")
            check(nul_list(git(tmp, "ls-tree", "-z", "HEAD", "--", "docs/o\u0308.md")) == [] and git(tmp, "cat-file", "-t", "HEAD:docs/o\u0308.md", check=False).returncode != 0, "neither spelling there: nothing")

        # ---- the classifier, and its parity with specs-repo-git §2.1 --------------------------
        CLASSIFIED = [
            ("specifications/PRD-A-1-x/dev-workflows/A-1-feedback.md", True),
            ("specifications/PRD-A-1-x/EPIC-A-1-1-y/implementation.md", True),
            ("specifications/PRD-A-1-x/follow-ups.md", True),
            ("specifications/PRD-A-1-x/PRD-A-1-implementation-gaps.md", True),
            ("documentation/acme-docs/dev-workflows/cost/s.md", True),
            ("dev-workflows-cost/pending-2026-10-06-abcd1234.md", True),
            ("security/acme-api/runs/0001-20261016T091200Z.json", True),
            ("security/acme-api/scans/20261016T091200Z-eb694d0/patches/F1.patch", True),
            ("security/acme-api/register.json", True),
            ("security/acme-api/dev-workflows/cost/s.md", True),
            ("security/threat-models/policy.md", False),
            ("security/acme-api/register.json.orig", False),
            ("specifications/PRD-A-1-x/EPIC-A-1-1-y/_security.md", True),
            ("specifications/BRD-B-1-y/brd/source/implementation.md", False),
            ("specifications/PRD-A-1-x/release-notes.md", False),
            ("specifications/PRD-A-1-x/attachments/release-notes.md", False),
            ("specifications/PRD-A-1-x/Doc screenshots/release-notes.md", False),
            ("specifications/PRD-A-1-x/prd.md", False),
            ("README.md", False),
            ("dev-workflows-cost/nested/", True),  # as git status names a repository of its own
            ("dev-workflows-cost/../../x", False),
            ("specifications/../../x/dev-workflows/y.md", False),
            ("specifications/PRD-A-1-x/./dev-workflows/y.md", False),
            ("security/a//register.json", False),
            ("security/a/runs//", False),
            ("dev-workflows-cost/.git/config", False),
            ("dev-workflows-cost/.Git", False),
            ("dev-workflows-cost/.gitignore", True),
            ("dev-workflows-cost/..x/...", True),
        ]
        for path, want in CLASSIFIED:
            check(classify(path) == want, "classify(%r) should be %s" % (path, want))
        with open(SPECS_REPO_GIT, encoding="utf-8") as fh:
            ref_text = fh.read()
        start = ref_text.index("2. Classify each reported path")
        pats = re.findall(r"`(\^[^`]+)`", ref_text[start:ref_text.index("**OTHER** otherwise.", start)])
        check(pats[:-1] == ARTIFACT, "the script's ARTIFACT patterns equal specs-repo-git §2.1's (%r)" % pats[:-1])
        check(pats[-1:] == [EXCLUDED], "the script's EXCLUDED pattern equals specs-repo-git §2.1's (%r)" % pats[-1:])

        # ---- entry_set_merge -------------------------------------------------------------------
        # Spec §3.3's entry-set rule, on the real formats: implementation-format §1's two example
        # blocks, without the `at:` line a block carries from dev-workflows 4.63.0 (the cases that
        # carry it are below), feedback-emission §1's entry, /security-workflows:scan §7.3's
        # _security.md block and a cost-emission §6 entry, each as its reference writes it.
        IMPL_HEAD = "# Implementation — ACME-77-01 order intake\n\n"
        IMPL_1 = ("## 2026-08-31 — /implement\n"
                  "- repo:    orders-service\n"
                  "  branch:  feat/ACME-77-01-order-intake\n"
                  "  base:    main\n"
                  "  commit:  a3f91c2\n"
                  "  pushed:  true\n")
        IMPL_2 = ("## 2026-09-02 — /implement\n"
                  "- repo:    billing-api\n"
                  "  branch:  feat/ACME-77-01-order-intake\n"
                  "  base:    main\n"
                  "  commit:  7be0d41\n"
                  "  pushed:  false            # local only — resolvable on this machine\n")
        # The same day's run recorded again, differing in one line: git's union fuses these two.
        IMPL_2P = IMPL_2.replace("  pushed:  false            # local only — resolvable on this machine\n",
                                 "  pushed:  true\n")
        FB_HEAD = "---\ntype: dev-workflows-feedback\nprd: ACME-77\nslug: env-ag-update-window\n---\n\n"
        FB_1 = ("## 2026-07-09 — /document — missing-capability\n"
                "\n"
                "```yaml\n"
                "id: ACME-77-document-cloud-self-hosted-split\n"
                "date: 2026-07-09\n"
                "command: /document           # controlled: exact command name, or n/a\n"
                "plugin_version: 2.9.0\n"
                "origin: auto                 # auto | manual | prompt\n"
                "author: jane.doe@example.com\n"
                "category: missing-capability # controlled, extensible, reuse-first\n"
                "impact: friction             # blocker | friction | polish\n"
                "```\n"
                "\n"
                "**Friction:** One page covered both Cloud and Self-hosted; the Cloud half got pushed\n"
                "back in review because the two products differ here.\n"
                "\n"
                "**Suggested improvement:** Add an optional `cloud|self-hosted` parameter to\n"
                "`/document` so the run scopes to one product.\n")
        FB_2 = (FB_1.replace("— missing-capability\n", "— docs-ux\n")
                .replace("cloud-self-hosted-split", "docs-ux-split-page")
                .replace("category: missing-capability #", "category: docs-ux            #"))
        SEC_HEAD = "# Security — ACME-77-01 order intake\n\n"
        SEC_1 = ("## 2026-10-16 — /security-workflows:scan\n"
                 "- repo:     orders-service\n"
                 "  commit:   eb694d0\n"
                 "  scan:     change scan, effort medium — security/orders-service/scans/20261016T091200Z-eb694d0/\n"
                 "  kind:     scan, role dev\n"
                 "  findings: 0 CRITICAL · 1 HIGH · 1 MEDIUM · 0 LOW\n"
                 "  raised:   [SEC#1], [SEC#2]\n"
                 "  again:    none\n"
                 "  closed:   none\n"
                 "  register: security/orders-service/register.md\n")
        SEC_2 = (SEC_1.replace("eb694d0", "1c0ffee").replace("20261016T091200Z", "20261016T143000Z")
                 .replace("kind:     scan,", "kind:     verify,").replace("1 HIGH · 1 MEDIUM", "0 HIGH · 1 MEDIUM")
                 .replace("raised:   [SEC#1], [SEC#2]", "raised:   none").replace("closed:   none", "closed:   [SEC#1]"))
        SEC_3 = SEC_2.replace("1c0ffee", "d15ea5e").replace("20261016T143000Z", "20261016T170500Z")
        COST_HEAD = "---\ntype: dev-workflows-cost\nprd: ACME-77\nsession: 5e55a0d1\n---\n\n"
        COST = ("## 2026-07-09T14:22:33Z — /implement — implementation\n"
                "\n"
                "```yaml\n"
                "id: ACME-77-01-implement-2026-07-09T14:22:33Z   # timestamp => unique\n"
                "date: 2026-07-09T14:22:33Z\n"
                "command: /implement\n"
                "phase: implementation\n"
                "role: dev\n"
                "prd: ACME-77\n"
                "epic: ACME-77-01            # present only when an Epic key is in scope\n"
                "plugin_version: 2.10.0\n"
                "duration_s: 1284\n"
                "cost_computed_usd: 3.4821\n"
                "cost_statusline_usd: 3.5102   # present only when the plugin statusline is installed\n"
                "compactions: 1               # present only when the window held a compaction (§2)\n"
                "models:\n"
                "  - {model: claude-opus-5, cost_usd: 2.9114, input_tokens: 12043, output_tokens: 88210,"
                " cache_read_tokens: 2109887, cache_write_tokens: 145002}\n"
                "  - {model: claude-sonnet-5, cost_usd: 0.5707, input_tokens: 45120, output_tokens: 210334,"
                " cache_read_tokens: 880122, cache_write_tokens: 42011}\n"
                "```\n")

        def cost(ts):
            return COST.replace("2026-07-09T14:22:33Z", ts)

        def esm(base, ours, theirs):
            got = entry_set_merge(None if base is None else base.encode(), ours.encode(), theirs.encode())
            return None if got is None else got.decode()

        # split_entries and entry_key
        head, ents = split_entries((IMPL_HEAD + IMPL_1 + "\n" + IMPL_2).encode())
        check(head == IMPL_HEAD.encode() and ents == [(IMPL_1 + "\n").encode(), IMPL_2.encode()],
              "split_entries cuts implementation-format §1's example, without its at: lines, into its header and two blocks (%r, %r)"
              % (head, ents))
        for fmt, head, first in (("feedback", FB_HEAD, FB_1), ("_security.md", SEC_HEAD, SEC_1),
                                 ("cost", COST_HEAD, COST)):
            got = split_entries((head + first).encode())
            check(got == (head.encode(), [first.encode()]), "split_entries finds the %s entry's heading (%r)" % (fmt, got))
        check(entry_key(b"## x\r\n  a  \r\n\r\n \t\n\n") == b"## x\r\n  a",
              "entry_key drops trailing blank lines and line endings, and nothing before them")
        noted = IMPL_2P + "\n## Notes\nThe billing half waits on the ledger change.\n## 2026-09-03 - retro, not an entry\n"
        head, ents = split_entries((IMPL_HEAD + IMPL_1 + "\n" + noted).encode())
        check(ents == [(IMPL_1 + "\n").encode(), noted.encode()],
              "a ## Notes line, or a dated ## line of another shape, stays inside its entry (%r)" % (ents,))

        # two same-day /implement entries differing in one line stay two, in order, under one header
        base = IMPL_HEAD + IMPL_1
        ours, theirs = base + "\n" + IMPL_2P, base + "\n" + IMPL_2
        got = esm(base, ours, theirs)
        check(got == ours + "\n" + IMPL_2,
              "two same-day /implement entries differing in one line are kept as two, in order (%r)" % got)
        check(got is not None and got.count("# Implementation —") == 1, "…under one header (%r)" % got)
        got = esm(base, base + "\n" + IMPL_2, base + "\n" + noted)
        check(got == base + "\n" + IMPL_2 + "\n" + noted, "an entry holding a ## Notes line is carried whole (%r)" % got)

        # implementation-format §1's `at:` line, after `pushed:`, splits no heading: two same-day
        # blocks that differ only in their instants are two entries, and a merge keeps each whole
        IMPL_2A = IMPL_2 + "  at:      2026-09-02T09:15:00Z\n"
        IMPL_2B = IMPL_2 + "  at:      2026-09-02T16:40:00Z\n"
        head, ents = split_entries((IMPL_HEAD + IMPL_2A + "\n" + IMPL_2B).encode())
        check(head == IMPL_HEAD.encode() and ents == [(IMPL_2A + "\n").encode(), IMPL_2B.encode()],
              "two same-day /implement blocks differing only in their at: lines are two entries (%r)" % (ents,))
        got = esm(base, base + "\n" + IMPL_2A, base + "\n" + IMPL_2B)
        check(got == base + "\n" + IMPL_2A + "\n" + IMPL_2B,
              "a block added on each side, the two differing only in at:, is kept whole, each with its at: line (%r)"
              % got)

        # an entry both sides hold is kept once
        base = FB_HEAD + FB_1
        ours = base + "\n" + FB_2
        got = esm(base, ours, ours)
        check(got == ours, "an entry both sides appended leaves ours byte-unchanged (%r)" % got)

        # base need not be a prefix of either side: a merge that reordered them still settles
        C0, E1, B1, E2 = (cost(t) for t in ("2026-07-09T14:22:33Z", "2026-07-10T08:00:00Z",
                                            "2026-07-10T09:30:00Z", "2026-07-11T16:45:10Z"))
        base = COST_HEAD + C0
        ours = base + "\n" + E1 + "\n" + B1
        got = esm(base, ours, base + "\n" + B1)
        check(got == ours, "E1 B1 against B1 leaves ours unchanged (%r)" % got)
        got = esm(base, ours, base + "\n" + B1 + "\n" + E2)
        check(got == ours + "\n" + E2, "E1 B1 against B1 E2 is ours, a blank line, then E2 (%r)" % got)

        # Review Focus 1: an entry with and without its final newline is one entry; ours' last line
        # is never glued to an appended entry
        base = IMPL_HEAD + IMPL_1
        bare = base + "\n" + IMPL_2.rstrip("\n")
        for other in (base + "\n" + IMPL_2, base + "\n" + IMPL_2 + "\n", base + "\n" + IMPL_2 + "\n \n\n"):
            got = esm(base, bare, other)
            check(got == bare + "\n",
                  "an entry last without a final newline matches its copy with one: ours given a newline (%r)" % got)
            got = esm(base, other, bare)
            check(got == other, "…and from the other side, ours unchanged (%r)" % got)
        got = esm(IMPL_HEAD + IMPL_1.rstrip("\n"), IMPL_HEAD + IMPL_1 + "\n" + IMPL_2,
                  IMPL_HEAD + IMPL_1 + "\n" + IMPL_2P)
        check(got == IMPL_HEAD + IMPL_1 + "\n" + IMPL_2 + "\n" + IMPL_2P,
              "a base entry that lacked a final newline is not read as edited (%r)" % got)
        got = esm(base, bare, base + "\n" + IMPL_2P)
        check(got == bare + "\n\n" + IMPL_2P,
              "ours ending without a newline keeps its last line whole: a newline, an empty line, the entry (%r)" % got)
        got = esm(base, base + "\n" + IMPL_2, base + "\n" + IMPL_2P.rstrip("\n"))
        check(got == base + "\n" + IMPL_2 + "\n" + IMPL_2P, "an appended entry lacking a final newline is given one (%r)" % got)
        got = esm(base, base + "\n" + IMPL_2, base + "\n" + IMPL_2P + "\n \n\n")
        check(got == base + "\n" + IMPL_2 + "\n" + IMPL_2P, "an appended entry's trailing blank lines are dropped (%r)" % got)
        hard = IMPL_2P.rstrip("\n") + "  \n"
        got = esm(base, base + "\n" + IMPL_2, base + "\n" + hard + "\n")
        check(got == base + "\n" + IMPL_2 + "\n" + hard,
              "…but its last line's own trailing spaces are its bytes, and kept (%r)" % got)

        # Review Focus 2: CRLF content merges in CRLF, with no bare \n added
        def crlf(s):
            return s.replace("\n", "\r\n")

        def bare_lf(s):
            return s is not None and re.search(r"(?<!\r)\n", s) is not None
        base = crlf(SEC_HEAD + SEC_1)
        ours, theirs = base + crlf("\n" + SEC_2), base + crlf("\n" + SEC_3)
        got = esm(base, ours, theirs)
        check(got == crlf(SEC_HEAD + SEC_1 + "\n" + SEC_2 + "\n" + SEC_3) and not bare_lf(got),
              "CRLF sides merge with \\r\\n endings throughout (%r)" % got)
        got = esm(base, ours[:-2], theirs)
        check(got == ours[:-2] + "\r\n\r\n" + crlf(SEC_3) and not bare_lf(got),
              "a CRLF ours lacking its final ending is given \\r\\n, then an empty line, then the entry (%r)" % got)
        got = esm(base, ours, base + crlf("\n" + SEC_3)[:-2])
        check(got == ours + "\r\n" + crlf(SEC_3) and not bare_lf(got),
              "an appended CRLF entry lacking its final ending is given \\r\\n (%r)" % got)

        # both sides created the file: the headers decide
        got = esm(None, FB_HEAD + FB_1, FB_HEAD + FB_2)
        check(got == FB_HEAD + FB_1 + "\n" + FB_2, "add/add with identical headers merges (%r)" % got)
        got = esm(None, FB_HEAD + FB_1, FB_HEAD.rstrip("\n") + "\n" + FB_2)
        check(got == FB_HEAD + FB_1 + "\n" + FB_2, "headers differing only in trailing blank lines match (%r)" % got)
        keyless = "---\ntype: dev-workflows-feedback\nprd: n/a\nslug: 2026-07-09\n---\n\n"
        got = esm(None, FB_HEAD + FB_1, keyless + FB_2)
        check(got is None, "add/add with different headers refuses (%r)" % got)
        got = esm(None, "", COST), esm(None, "", "")
        check(got == (COST, ""), "an empty ours gains no leading empty line and no line ending of its own (%r)" % (got,))
        both = IMPL_HEAD + IMPL_1 + "\n" + IMPL_2
        got = esm(None, both, IMPL_HEAD + IMPL_1), esm(None, IMPL_HEAD + IMPL_1, both)
        check(got == (both, both), "add/add where both sides hold an entry keeps it once, from either side (%r)" % (got,))
        got = esm(None, crlf(IMPL_HEAD + IMPL_1), crlf(both))
        check(got == crlf(both) and not bare_lf(got), "add/add of two CRLF sides still merges (%r)" % got)

        # sides in different line-ending forms refuse: no entry of one matches its copy in the other
        got = esm(None, crlf(IMPL_HEAD + IMPL_1), both)
        check(got is None, "add/add of a CRLF side and an LF side refuses (%r)" % got)
        base = IMPL_HEAD + IMPL_1
        for b_, o_, t_ in ((crlf(base), crlf(both), base + "\n" + IMPL_2P),
                           (base, crlf(both), crlf(base + "\n" + IMPL_2P)),
                           (base, both, both.replace("\n", "\r\n", 1)),
                           (IMPL_HEAD, crlf(base), crlf(IMPL_HEAD + IMPL_2))):
            got = esm(b_, o_, t_)
            check(got is None, "three versions not all in one line-ending form refuse (%r)" % got)
        # a version with no line ending at all reads as LF, the ending its last line is completed with
        top = IMPL_HEAD.rstrip("\n")
        got = esm(None, top, IMPL_HEAD + IMPL_1)
        check(got == IMPL_HEAD + IMPL_1, "a header with no line ending at all merges with an LF side, in LF (%r)" % got)
        got = esm(top, IMPL_HEAD + IMPL_1, IMPL_HEAD + IMPL_2)
        check(got == IMPL_HEAD + IMPL_1 + "\n" + IMPL_2, "…as a base too (%r)" % got)
        got = esm(None, top, crlf(IMPL_HEAD + IMPL_1)), esm(top, crlf(base), crlf(both))
        check(got == (None, None), "…and refuses beside a CRLF one (%r)" % (got,))

        # each entry is kept once, and an empty line already ending ours is the separator
        got = esm(base, base + "\n" + IMPL_2, base + "\n" + IMPL_2P + "\n" + IMPL_2P)
        check(got == base + "\n" + IMPL_2 + "\n" + IMPL_2P, "a new entry theirs holds twice is added once (%r)" % got)
        for ours in (base + "\n" + IMPL_2 + "\n", base + "\n" + IMPL_2 + "\n \n"):
            got = esm(base, ours, base + "\n" + IMPL_2P)
            check(got == ours + IMPL_2P, "ours ending in a blank line gains no second one before the entry (%r)" % got)
        ours = crlf(base + "\n" + IMPL_2 + "\n")
        got = esm(crlf(base), ours, crlf(base + "\n" + IMPL_2P))
        check(got == ours + crlf(IMPL_2P), "…in CRLF too (%r)" % got)

        # an edit, an addition to the last base entry, a removal, a header edit: each refuses
        base = IMPL_HEAD + IMPL_1 + "\n" + IMPL_2
        grown = base + "\n" + IMPL_2P
        for what, changed in (
                ("an edit inside a base entry", base.replace("commit:  a3f91c2", "commit:  a3f91c3")),
                ("an addition to the last base entry", base + "  note:    amended by hand\n"),
                ("a removal of a base entry", IMPL_HEAD + IMPL_2),
                ("an edit of the header", base.replace("order intake", "order intake (renamed)"))):
            for ours, theirs in ((grown, changed), (changed, grown)):
                got = esm(base, ours, theirs)
                check(got is None, "%s refuses (%r)" % (what, got))

        # a base entry missing from both sides is an agreed removal or edit, as a three-way merge
        # takes one: it stays removed, an identical edit is kept once, two different edits both stay
        B3 = IMPL_2P.replace("7be0d41", "b3b3b3b")
        got = esm(base, IMPL_HEAD + IMPL_2 + "\n" + IMPL_2P, IMPL_HEAD + IMPL_2 + "\n" + B3)
        check(got == IMPL_HEAD + IMPL_2 + "\n" + IMPL_2P + "\n" + B3,
              "an entry both sides removed stays removed, and each side's addition is kept (%r)" % got)
        fixed = base.replace("commit:  a3f91c2", "commit:  a3f91c3")
        got = esm(base, fixed + "\n" + IMPL_2P, fixed + "\n" + B3)
        check(got == fixed + "\n" + IMPL_2P + "\n" + B3, "the same edit on both sides is kept once (%r)" % got)
        other = base.replace("commit:  a3f91c2", "commit:  a3f91c4")
        got = esm(base, fixed, other)
        check(got == fixed + "\n" + IMPL_1.replace("commit:  a3f91c2", "commit:  a3f91c4"),
              "two different edits of one entry both stay, a visible duplicate rather than a lost edit (%r)" % got)
        # …and the two consequences §8.2 step 3 and spec §3.3 name: a removal on one side against an
        # edit on the other keeps the edit; both sides extending the last entry keep it twice
        got = esm(base, IMPL_HEAD + IMPL_2, fixed)
        check(got == IMPL_HEAD + IMPL_2 + "\n" + IMPL_1.replace("commit:  a3f91c2", "commit:  a3f91c3"),
              "a removal against an edit of one entry keeps the edit, the removal lost (%r)" % got)
        got = esm(base, base + "  note:    ours\n", base + "  note:    theirs\n")
        check(got == base + "  note:    ours\n\n" + IMPL_2 + "  note:    theirs\n",
              "both sides extending the last entry keep it twice, once with each tail (%r)" % got)

        # merge_class: by path, for every path the classifier table holds and the shapes it lacks
        want_class = {
            "specifications/PRD-A-1-x/dev-workflows/A-1-feedback.md": "block",
            "specifications/PRD-A-1-x/EPIC-A-1-1-y/implementation.md": "block",
            "specifications/PRD-A-1-x/follow-ups.md": "lines",
            "specifications/PRD-A-1-x/PRD-A-1-implementation-gaps.md": "whole",
            "documentation/acme-docs/dev-workflows/cost/s.md": "block",
            "dev-workflows-cost/pending-2026-10-06-abcd1234.md": "block",
            "security/acme-api/runs/0001-20261016T091200Z.json": None,
            "security/acme-api/scans/20261016T091200Z-eb694d0/patches/F1.patch": None,
            "security/acme-api/register.json": "register",
            "security/acme-api/dev-workflows/cost/s.md": "block",
            "security/threat-models/policy.md": None,
            "security/acme-api/register.json.orig": None,
            "specifications/PRD-A-1-x/EPIC-A-1-1-y/_security.md": "block",
            "specifications/BRD-B-1-y/brd/source/implementation.md": None,
            "specifications/PRD-A-1-x/release-notes.md": None,
            "specifications/PRD-A-1-x/attachments/release-notes.md": None,
            "specifications/PRD-A-1-x/Doc screenshots/release-notes.md": None,
            "specifications/PRD-A-1-x/prd.md": None,
            "README.md": None,
            "specifications/PRD-A-1-x/dev-workflows/resume.md": "whole",
            "specifications/BRD-B-1-y/dev-workflows/resume.md": "whole",
            "specifications/PRD-A-1-x/pr-draft.md": "whole",
            "specifications/PRD-A-1-x/dev-workflows/cost/5e55a0d1.md": "block",
            "dev-workflows-feedback/2026-07-09.md": "block",
            "security/acme/register.md": "register",
            "security/acme/runs/0001-x.json": None,
            "security/acme/scans/20261016T091200Z-eb694d0/implementation.md": None,
            "dev-workflows-cost/nested/": "block",
            "dev-workflows-cost/.gitignore": "block",
            "dev-workflows-cost/..x/...": "block",
            # no session file, though its beginning or its end is one's
            "dev-workflows-cost/../../x": None,
            "specifications/../../x/dev-workflows/y.md": None,
            "specifications/PRD-A-1-x/./dev-workflows/y.md": None,
            "security/a//register.json": None,
            "security/a/runs//": None,
            "dev-workflows-cost/.git/config": None,
            "dev-workflows-cost/.Git": None,
        }
        missing = [p for p, _ in CLASSIFIED if p not in want_class]
        check(not missing, "merge_class is checked for every path the classifier table holds (%r)" % missing)
        for path, want in want_class.items():
            check(merge_class(path) == want, "merge_class(%r) should be %r" % (path, want))

        # ---- dirty_session_paths -----------------------------------------------------------
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, _ = world(tmp)
            a.add(FB, today("a1 mine"))
            a.write("specifications/PRD-A-1-zahlungsauslösung/dev-workflows/cost/s 1.md", "cost\n")
            a.write("specifications/PRD-A-1-x/notes.md", "not a session file\n")
            got = dirty_session_paths(a.path)
            check(got == sorted([FB, "specifications/PRD-A-1-zahlungsauslösung/dev-workflows/cost/s 1.md"]),
                  "dirty_session_paths lists modified and untracked session files, odd names included (%r)" % (got,))

        # ---- mode and identity ---------------------------------------------------------------
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, _ = world(tmp)
            got = a.run("mode", "--default", "main")
            check(got.get("mode") == "off" and got.get("source") is None, "mode is off by default (%r)" % got)
            check(got.get("identity") is None and got.get("branch") is None, "no identity without a rung (%r)" % got)
            a.git("config", "workflows.sessionBranch", "true")
            got = a.run("mode", "--default", "main", env={"GIT_USER_INITIALS": "ab"})
            check(got.get("mode") == "on" and got.get("source") == "config", "the opt-in key turns it on (%r)" % got)
            check(got.get("branch") == "session/ab" and got.get("identity_rung") == "env", "the env rung names it (%r)" % got)
            a.git("config", "--unset", "workflows.sessionBranch")
            a.git("config", "branch.main.workflowsPushRefused", "2026-10-06")
            a.git("config", "user.initials", "cd")
            got = a.run("mode", "--default", "main")
            check(got.get("mode") == "on" and got.get("source") == "refused", "a refusal record turns it on (%r)" % got)
            check(got.get("branch") == "session/cd" and got.get("identity_rung") == "config", "user.initials names it (%r)" % got)
            got = a.run("mode", "--default", "main", env={"GIT_USER_INITIALS": "Not Valid"})
            check(got.get("identity") is None and got.get("identity_rung") == "env",
                  "an invalid first rung names nothing and does not fall through (%r)" % got)
            # The record is a file in the common git directory, so a clone whose .git/config is
            # read-only (a hardened container) can still keep it; the config key above is read
            # for clones that recorded a refusal before the file existed.
            a.git("config", "--unset", "branch.main.workflowsPushRefused")
            got = a.run("mode", "--default", "main")
            check(got.get("mode") == "off", "with no record the mode is off again (%r)" % got)
            records = os.path.join(a.path, a.git("rev-parse", "--git-common-dir"), "workflows", "push-refused")
            os.makedirs(os.path.join(records, "session"))
            with open(os.path.join(records, "session", "cd"), "w", encoding="utf-8") as fh:
                fh.write("2026-10-07\n")
            got = a.run("mode", "--default", "main")
            check(got.get("mode") == "off", "a record for another branch does not turn it on (%r)" % got)
            with open(os.path.join(records, "main"), "w", encoding="utf-8") as fh:
                fh.write("2026-10-07\n")
            got = a.run("mode", "--default", "main")
            check(got.get("mode") == "on" and got.get("source") == "refused",
                  "a refusal record file turns it on (%r)" % got)
            # The record stands where the file exists, whatever it holds -- an empty or undecodable
            # file too, which must never stop the run.
            with open(os.path.join(records, "main"), "wb") as fh:
                fh.write(b"\xff\xfe")
            got = a.run("mode", "--default", "main")
            check(got.get("mode") == "on" and got.get("source") == "refused",
                  "an undecodable record file still turns it on (%r)" % got)
            open(os.path.join(records, "main"), "w").close()
            got = a.run("mode", "--default", "main")
            check(got.get("mode") == "on" and got.get("source") == "refused",
                  "an empty record file still turns it on (%r)" % got)
            a.git("config", "--unset", "user.initials")
            for b in ("iv-gu/a", "iv-gu/b", "iv-gu/c", "prd/A-1-x", "spec/A-1-x", "session/zz", "session/yy"):
                a.git("branch", b)
            got = a.run("mode", "--default", "main")
            check(got.get("identity") == "iv-gu" and got.get("identity_rung") == "inferred",
                  "the guess counts iv-gu and never prd, spec or session (%r)" % got)
            # The guess counts every branch, those past the 200th too, whatever the first 200 say; the session branch in use
            # decides ahead of it: the one noted for this address, or, with none noted, the one the first 200 named, as an
            # earlier version took it.
            for prefix, n in (("aa", 120), ("zz", 300)):
                for i in range(n):
                    a.git("update-ref", "refs/remotes/origin/%s/%03d" % (prefix, i), "main")

            def named(**env):
                got = a.run("mode", "--default", "main", env=env)
                return got.get("branch"), got.get("identity_rung")

            NEW = {"GIT_COMMITTER_EMAIL": "new@example.invalid"}
            check(named() == ("session/zz", "inferred"), "the guess counts every branch (%r)" % (named(),))
            a.git("branch", "session/aa")
            check(named() == ("session/aa", "used"), "the branch an earlier version used goes on (%r)" % (named(),))
            check(named(GIT_USER_INITIALS="ab") == ("session/ab", "env"), "initials that are set decide ahead of it (%r)" % (named(GIT_USER_INITIALS="ab"),))
            note_used(a.path, "session/yy")
            check(named() == ("session/yy", "used"), "the one used last is noted (%r)" % (named(),))
            check(named(**NEW) == ("session/aa", "used"), "and not for another address (%r)" % (named(**NEW),))
            a.git("branch", "-D", "session/yy")
            check(named() == ("session/zz", "inferred"), "and is in use no longer once it is gone (%r)" % (named(),))
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, _ = world(tmp)
            for b in ("prd/A-1-x", "prd/A-2-y", "prd/A-3-z", "session/a", "session/b", "session/c"):
                a.git("branch", b)
            got = a.run("mode", "--default", "main")
            check(got.get("identity") is None, "plugin and session prefixes never become an identity (%r)" % got)
        with open(BRANCH_NAMING, encoding="utf-8") as fh:
            m = re.search(r"skip='\^\(([^)]*)\)\$'", fh.read())
        check(m is not None and frozenset(m.group(1).split("|")) == IDENTITY_SKIP,
              "IDENTITY_SKIP equals branch-naming §4's skip list (%r)" % (m.group(1) if m else None))

        # ---- sync ------------------------------------------------------------------------------
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            base = a.git("rev-parse", "HEAD")
            a.git("branch", "session/aa", base)
            # b moves main on the remote (a teammate's merged pull request)
            TEAM, A1, TEAM2 = today("team from b"), today("a1 mine"), today("team2 again")
            b.add(FB, TEAM)
            b.write("specifications/PRD-A-1-x/dev-workflows/resume.md", "pos: team\n")
            b.commit_all("team")
            b.git("push", "-q", "origin", "main", env={"ALLOW_MAIN": "1"})
            a.git("fetch", "-q", "origin")
            got = a.run("sync", "--branch", "session/aa", "--default-ref", "origin/main")
            check(got.get("fast_forward") is True and got.get("merged") is False,
                  "a branch with nothing of its own is fast-forwarded, not merged (%r)" % got)
            check(a.git("rev-parse", "session/aa") == a.git("rev-parse", "origin/main"), "…to the default ref")
            # a's own commit on the session branch, then the teammate moves main again
            a.git("branch", "-f", "session/aa", "origin/main")
            tmpidx = os.path.join(tmp, "idx")
            env = {"GIT_INDEX_FILE": tmpidx}
            a.git("read-tree", "session/aa", env=env)
            mine = SEED + "\n" + TEAM + "\n" + A1
            sha = subprocess.run(["git", "-C", a.path, "hash-object", "-w", "--stdin"], input=mine.encode(),
                                 stdout=subprocess.PIPE, check=True).stdout.decode().strip()
            a.git("update-index", "--cacheinfo", "100644,%s,%s" % (sha, FB), env=env)
            rsha = subprocess.run(["git", "-C", a.path, "hash-object", "-w", "--stdin"], input=b"pos: mine\n",
                                  stdout=subprocess.PIPE, check=True).stdout.decode().strip()
            a.git("update-index", "--cacheinfo", "100644,%s,%s" % (rsha, "specifications/PRD-A-1-x/dev-workflows/resume.md"), env=env)
            tree = a.git("write-tree", env=env)
            c = a.git("commit-tree", tree, "-p", "session/aa", "-m", "mine")
            a.git("update-ref", "refs/heads/session/aa", c)
            a.write(FB, mine)  # the working copies a real commit leaves preserved
            a.write("specifications/PRD-A-1-x/dev-workflows/resume.md", "pos: mine\n")
            b.add(FB, TEAM2)
            b.write("specifications/PRD-A-1-x/dev-workflows/resume.md", "pos: team2\n")
            b.commit_all("team2")
            b.git("push", "-q", "origin", "main", env={"ALLOW_MAIN": "1"})
            a.git("fetch", "-q", "origin")
            before = a.state()
            got = a.run("sync", "--branch", "session/aa", "--default-ref", "origin/main")
            check(got.get("merged") is True and not got.get("conflict"), "a moved main is merged in (%r)" % got)
            merged = a.git("show", "session/aa:" + FB)
            check(merged == (mine + "\n" + TEAM2).rstrip("\n"),
                  "both sides' appended entries survive the merge, each once and whole, the branch's first (%r)" % merged)
            check(a.read(FB) == merged + "\n" and got.get("aligned") == [FB],
                  "the working copy that equalled the old tip now holds the merge (%r)" % got.get("aligned"))
            check(a.git("show", "session/aa:specifications/PRD-A-1-x/dev-workflows/resume.md") == "pos: mine",
                  "an overwritten resume.md keeps the session side")
            check(len(a.git("rev-list", "--parents", "-n", "1", "session/aa").split()) == 3, "the merge has two parents")
            check(a.state() == before, "sync moves no checkout, index or HEAD")
            attrs = a.read(".git/info/attributes")
            check(attrs is not None and attrs.count(ATTR_BEGIN) == 1
                  and "\n".join([ATTR_BEGIN, *ATTRIBUTES, ATTR_END]) + "\n" in attrs,
                  "the attributes block is written once (%r)" % attrs)
            a.run("sync", "--branch", "session/aa", "--default-ref", "origin/main")
            check(a.read(".git/info/attributes").count(ATTR_BEGIN) == 1, "and stays one block on a second sync")
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.git("branch", "session/aa")
            a.write("specifications/PRD-A-1-x/follow-ups.md", "- [ ] x\n")  # dirty, and not on the branch
            b.add(FB, today("team"))
            b.commit_all("team")
            b.git("push", "-q", "origin", "main", env={"ALLOW_MAIN": "1"})
            a.git("fetch", "-q", "origin")
            tip = a.git("rev-parse", "session/aa")
            got = a.run("sync", "--branch", "session/aa", "--default-ref", "origin/main")
            check(got.get("deferred") == ["specifications/PRD-A-1-x/follow-ups.md"] and a.git("rev-parse", "session/aa") == tip,
                  "sync defers, moving nothing, while a dirty session file is not on the branch (%r)" % got)
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.git("branch", "session/aa")
            env = {"GIT_INDEX_FILE": os.path.join(tmp, "i2")}
            a.git("read-tree", "session/aa", env=env)
            changed = SEED + "\n" + today("a1 mine")
            sha = subprocess.run(["git", "-C", a.path, "hash-object", "-w", "--stdin"], input=changed.encode(),
                                 stdout=subprocess.PIPE, check=True).stdout.decode().strip()
            a.git("update-index", "--cacheinfo", "100644,%s,%s" % (sha, FB), env=env)
            c = a.git("commit-tree", a.git("write-tree", env=env), "-p", "session/aa", "-m", "mod")
            a.git("update-ref", "refs/heads/session/aa", c)
            a.write(FB, changed)
            b.git("rm", "-q", FB)
            b.git("commit", "-q", "-m", "delete feedback")
            b.git("push", "-q", "origin", "main", env={"ALLOW_MAIN": "1"})
            a.git("fetch", "-q", "origin")
            got = a.run("sync", "--branch", "session/aa", "--default-ref", "origin/main")
            check(got.get("conflict") == [FB] and a.git("rev-parse", "session/aa") == c,
                  "a modify/delete merge is reported and moves nothing (%r)" % got)
            check(got.get("conflicts") == [{"path": FB, "source": "origin/main"}],
                  "…naming the default ref as its source (%r)" % got.get("conflicts"))

        # ---- commit ----------------------------------------------------------------------------
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            odd = "dev-workflows-cost/:odd pending ü.md"  # the shape a run deletes (cost-emission §9)
            A1, A2 = today("a1 mine"), today("a2 more")
            a.add(FB, A1)
            a.write(odd, "cost\n")
            before = a.state()
            got = a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            check(got.get("created") is True and got.get("committed"), "the first commit creates the branch (%r)" % got)
            check(sorted(got.get("paths", [])) == sorted([FB, odd]), "it carries both files (%r)" % got)
            check(a.state() == before, "commit moves no checkout, index or HEAD")
            check(a.git("show", "session/aa:" + FB) == (SEED + "\n" + A1).rstrip("\n"), "the branch holds the appended entry")
            check(a.git("merge-base", "session/aa", "main") == a.git("rev-parse", "main"), "the branch starts from the checkout's base")
            again = a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            check(again.get("committed") is None and again.get("files") == 0, "an unchanged tree commits nothing (%r)" % again)
            a.add(FB, A2)
            tip = a.git("rev-parse", "session/aa")
            got = a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            check(a.git("rev-parse", "session/aa^") == tip, "a second commit stacks on the first (%r)" % got)
            check(a.git("show", "session/aa:" + FB) == (SEED + "\n" + A1 + "\n" + A2).rstrip("\n"),
                  "…holding each entry once (%r)" % a.git("show", "session/aa:" + FB))
            os.remove(os.path.join(a.path, odd))  # an overlay-only file: never in the index, so git status forgets it
            got = a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Remove pending")
            check(odd in got.get("paths", []), "a removed overlay file is committed as a deletion (%r)" % got)
            check(subprocess.run(["git", "-C", a.path, "cat-file", "-e", "session/aa:" + odd], stderr=devnull).returncode != 0,
                  "…and the branch no longer has it")
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            # main moves on the remote during the run, appending to the same file
            A1, TEAM = today("a1 mine"), today("team from b")
            a.add(FB, A1)
            b.add(FB, TEAM)
            b.commit_all("team")
            b.git("push", "-q", "origin", "main", env={"ALLOW_MAIN": "1"})
            a.git("fetch", "-q", "origin")
            got = a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            content = a.git("show", "session/aa:" + FB)
            check(content == (SEED + "\n" + A1 + "\n" + TEAM).rstrip("\n") and got["sync"].get("merged") is True,
                  "the commit is built first and main merged second, so no entry is lost (%r)" % content)
            check(a.read(FB) == content + "\n", "the working copy is aligned to the merged version (%r)" % a.read(FB))
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            # the interim left a session-file commit on local main that origin refused
            STRANDED = today("stranded old")
            a.add(FB, STRANDED)
            a.commit_all("A-1 Add dev-workflows session artifacts (implement)")
            head = a.git("rev-parse", "HEAD")
            got = a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session",
                        "--include-ahead")
            check(got.get("ahead") == [head] and count(a.git("show", "session/aa:" + FB), STRANDED) == 1,
                  "--include-ahead carries a stranded commit's files (%r)" % got)
            check(a.git("rev-parse", "HEAD") == head, "…and never moves the local default branch")
            a.write("specifications/PRD-A-1-x/prd.md", "# PRD changed\n")
            a.commit_all("a deliverable commit of the user's own")
            got = a.run("commit", "--branch", "session/bb", "--default-ref", "origin/main", "--message", "A-1 Add session",
                        "--include-ahead")
            check(got.get("ahead") == [] and got.get("ahead_not_session") is True,
                  "commits ahead that are not all session-file commits are left alone (%r)" % got)
        # a commit with nothing to commit still creates an absent branch, at merge-base HEAD <default-ref>,
        # and says so in created: specs-repo-git §3.4's and §6's lines report it, naming that commit
        # from a checkout whose HEAD is behind origin/main, so the base (merge-base HEAD origin/main, the commit
        # the caller reports as <base short sha>) is not origin/main's tip; the branch's final position is not
        # asserted, since sync fast-forwards it to origin/main, and its creation is read off the reflog instead
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            b.add(FB, today("team moved main on"))
            b.commit_all("team")
            b.git("push", "-q", "origin", "main", env={"ALLOW_MAIN": "1"})
            a.git("fetch", "-q", "origin")
            behind = a.git("rev-parse", "HEAD")
            check(behind != a.git("rev-parse", "origin/main") and a.git("merge-base", "HEAD", "origin/main") == behind,
                  "(setup) HEAD is behind origin/main, so the base is not origin/main's tip")
            got = a.run("commit", "--branch", "session/zz", "--default-ref", "origin/main", "--message", "A-1 Add session")
            made = a.git("reflog", "show", "--format=%H", "session/zz").split("\n")[-1]
            check(got.get("created") is True and got.get("committed") is None and made == behind,
                  "a no-op commit creates the absent branch at the base, not at origin/main, and reports it (%r, created at %s)"
                  % (got, made))
            got = a.run("commit", "--branch", "session/zz", "--default-ref", "origin/main", "--message", "A-1 Add session")
            check(got.get("created") is False and got.get("committed") is None,
                  "…and a later no-op commit reports no creation (%r)" % got)

        # ---- lift and put-back -----------------------------------------------------------------
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            fu = "specifications/PRD-A-1-x/follow-ups.md"
            A1 = today("a1 mine")
            a.add(FB, A1)
            got = a.run("lift", "--branch", "session/aa")
            check(got.get("unpreserved") == [FB] and not got.get("lifted") and count(a.read(FB), A1) == 1,
                  "lift refuses, and discards nothing, where a session file is not on the branch (%r)" % got)
            a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            a.write(fu, "- [ ] task\n")
            a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            got = a.run("lift", "--branch", "session/aa")
            check(sorted(got.get("lifted", [])) == sorted([FB, fu]) and not got.get("unpreserved"),
                  "lift returns preserved files to HEAD (%r)" % got)
            check(a.read(fu) is None and count(a.read(FB), A1) == 0 and a.git("status", "--porcelain") == "",
                  "an untracked one is removed and a tracked one restored: the checkout is clean")
            got = a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(sorted(got.get("written", [])) == sorted([FB, fu]) and count(a.read(FB), A1) == 1 and a.read(fu),
                  "put-back writes the branch's versions back (%r)" % got)
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            os.remove(os.path.join(a.path, FB))  # a run deleted a tracked session file; no session branch yet
            got = a.run("lift", "--branch", "session/aa")
            check(got.get("unpreserved") == [FB] and a.read(FB) is None,
                  "with no session branch, nothing dirty is preserved, a deletion included (%r)" % got)
        # the whole loop: two users, a merged pull request, a catch-up through lift and put-back
        for how in ("merge", "squash"):
            with tempfile.TemporaryDirectory() as tmp:
                remote, a, b = world(tmp)
                A1, B1 = today("a1 from a"), today("b1 from b")
                a.add(FB, A1)
                a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
                a.git("push", "-q", "-u", "origin", "session/aa")
                merge_on_remote(tmp, remote, "session/aa", how)
                b.add(FB, B1)
                b.git("fetch", "-q", "origin")
                got = b.run("lift", "--branch", "session/bb")
                if got.get("unpreserved"):
                    b.run("commit", "--branch", "session/bb", "--default-ref", "origin/main", "--message", "A-1 Add session")
                    got = b.run("lift", "--branch", "session/bb")
                check(not got.get("unpreserved"), "[%s] b lifts once its files are on its branch (%r)" % (how, got))
                b.git("pull", "-q", "--ff-only", "--no-rebase", "origin", "main")
                got = b.run("put-back", "--branch", "session/bb", "--default-ref", "origin/main")
                fb = b.read(FB)
                check(count(fb, A1) == 1 and count(fb, B1) == 1,
                      "[%s] b's checkout holds a's merged entry and its own, each once (%r)" % (how, fb))
                on_branch = b.git("show", "session/bb:" + FB)
                check(count(on_branch, A1) == 1 and count(on_branch, B1) == 1, "[%s] …and so does b's session branch" % how)
                a.git("fetch", "-q", "origin")
                got = a.run("lift", "--branch", "session/aa")
                check(not got.get("unpreserved"), "[%s] a lifts (%r)" % (how, got))
                a.git("pull", "-q", "--ff-only", "--no-rebase", "origin", "main")
                got = a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
                check(a.git("diff", "--name-only", "HEAD", "session/aa", "--", FB) == "",
                      "[%s] once its pull request merged, a's branch holds nothing for that file main lacks (%r)" % (how, got))
                check(count(a.git("show", "session/aa:" + FB), A1) == 1, "[%s] …its entry once" % how)
                check(a.git("status", "--porcelain", "--", FB) == "", "[%s] …so a's checkout shows it clean" % how)
        # the same identity on a second clone: the session branch already on origin is merged in
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            A1, A2 = today("a1 from clone a"), today("a2 from clone b")
            a.add(FB, A1)
            a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            a.git("push", "-q", "-u", "origin", "session/aa")
            b.git("fetch", "-q", "origin")
            b.add(FB, A2)
            got = b.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            on_branch = b.git("show", "session/aa:" + FB)
            check(count(on_branch, A1) == 1 and count(on_branch, A2) == 1 and got["sync"].get("merged") is True,
                  "a session branch already on origin is merged into the new local one (%r)" % on_branch)
            check(b.git("push", "--porcelain", "origin", "session/aa", check=False).find("[rejected]") < 0
                  and b.git("rev-parse", "session/aa") == b.git("ls-remote", "origin", "refs/heads/session/aa").split()[0],
                  "…so its push is a fast-forward")
            check(count(b.read(FB), A1) == 1, "…and the working copy holds the other clone's entry")
        # a session branch someone checked out is never moved under that checkout
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.add(FB, today("a1"))
            a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            a.run("lift", "--branch", "session/aa")
            a.git("switch", "-q", "session/aa")
            tip = a.git("rev-parse", "session/aa")
            a.add(FB, today("a2"))
            got = a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            check(got.get("_rc") == 2 and "checked out" in got.get("_err", "") and a.git("rev-parse", "session/aa") == tip,
                  "commit refuses, moving nothing, while the session branch is checked out (%r)" % got)
            got = a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(got.get("_rc") == 2 and "checked out" in got.get("_err", ""), "…and so does put-back (%r)" % got)
        # a user who signs commits gets signed session commits: commit-tree reads no commit.gpgSign
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.git("config", "commit.gpgSign", "true")
            a.git("config", "gpg.program", "false")  # a signer that always fails, so an attempt is visible
            a.add(FB, today("a1"))
            got = a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            check(got.get("_rc") == 2 and "commit-tree" in got.get("_err", ""),
                  "commit.gpgSign makes the session commit a signed one, so a signer that fails stops it (%r)" % got)
            check(len(got.get("_err", "").splitlines()) == 1 and "gpg failed to sign" in got.get("_err", ""),
                  "git's multi-line error is one 'not run' line, its whole reason on it (%r)" % got)
        # the overlay not in place: a commit never takes that for the run's own deletions or reverts
        CM = ("--default-ref", "origin/main", "--message", "A-1 Add session")
        cost1 = "specifications/PRD-A-1-x/dev-workflows/cost/s1.md"
        rs = "specifications/PRD-A-1-x/dev-workflows/resume.md"
        pr = "specifications/PRD-A-1-x/pr-draft.md"
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.add(FB, today("a1"))
            a.write(cost1, "cost one\n")
            a.write(rs, "pos: one\n")
            a.write(pr, "draft one\n")
            a.write("dev-workflows-cost/pending-2026-10-06-00000001.md", "pending\n")
            a.run("commit", "--branch", "session/aa", *CM)
            tip = a.git("rev-parse", "session/aa")
            a.run("lift", "--branch", "session/aa")
            got = a.run("commit", "--branch", "session/aa", *CM)
            check(got.get("committed") is None and a.git("rev-parse", "session/aa") == tip,
                  "a commit between a lift and its put-back records nothing (%r)" % got)
            a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(a.read(cost1) == "cost one\n" and a.read(rs) == "pos: one\n" and a.read(pr) == "draft one\n"
                  and count(a.read(FB), today("a1")) == 1, "…and put-back brings every file back")
            pend = "dev-workflows-cost/pending-2026-10-06-abcd1234.md"
            a.write(pend, "pending\n")
            a.run("commit", "--branch", "session/aa", *CM)
            os.remove(os.path.join(a.path, pend))  # a run relocated it: a deletion of a file this worktree held
            got = a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(a.read(pend) is None, "put-back never brings back a held file a run deleted (%r)" % got)
            got = a.run("commit", "--branch", "session/aa", *CM)
            check(pend in got.get("paths", []) and subprocess.run(["git", "-C", a.path, "cat-file", "-e",
                  "session/aa:" + pend], stderr=devnull).returncode != 0, "…and the next commit records it (%r)" % got)
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.add(FB, today("a1"))
            a.write(cost1, "cost one\n")
            a.run("commit", "--branch", "session/aa", *CM)
            wt = Repo(os.path.join(tmp, "wt"))
            a.git("worktree", "add", "-q", "-b", "prd/A-1-x", wt.path)
            wt.write("specifications/PRD-A-1-x/dev-workflows/cost/s2.md", "cost two\n")
            got = wt.run("commit", "--branch", "session/aa", *CM)
            check(got.get("paths") == ["specifications/PRD-A-1-x/dev-workflows/cost/s2.md"]
                  and count(a.git("show", "session/aa:" + FB), today("a1")) == 1 and a.git("show", "session/aa:" + cost1) == "cost one",
                  "a commit from a worktree the overlay never reached deletes and reverts nothing (%r)" % got)
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.add(FB, today("stranded"))
            a.commit_all("A-1 Add dev-workflows session artifacts (implement)")
            a.write(cost1, "cost one\n")
            a.run("commit", "--branch", "session/aa", *CM, "--include-ahead")
            a.run("lift", "--branch", "session/aa")
            a.git("reset", "-q", "--keep", "origin/main")  # the remedy §6 names for the stranded commits
            got = a.run("commit", "--branch", "session/aa", *CM)
            check(count(a.git("show", "session/aa:" + FB), today("stranded")) == 1 and a.git("show", "session/aa:" + cost1) == "cost one",
                  "after the stranded-commit remedy a commit keeps the stranded entry and the cost file (%r)" % got)
            a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(count(a.read(FB), today("stranded")) == 1 and a.read(cost1) == "cost one\n", "…and put-back restores both")
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            tp = "dev-workflows-cost/pending-2026-10-04-00000003.md"
            a.write(tp, "pending\n")
            a.commit_all("on main")
            a.git("push", "-q", "origin", "main", env={"ALLOW_MAIN": "1"})
            a.git("fetch", "-q", "origin")
            os.remove(os.path.join(a.path, tp))  # a run relocates a pending file main already holds
            a.run("commit", "--branch", "session/aa", *CM)
            got = a.run("lift", "--branch", "session/aa")
            check(got.get("lifted") == [tp] and a.read(tp) is not None and a.git("status", "--porcelain") == "",
                  "lift restores a tracked deleted session file once its deletion is on the branch (%r)" % got)
            a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(a.read(tp) is None, "…and put-back removes it again")
        # a file a stranded commit added survives the remedy and a switch onto an older branch
        s0 = "specifications/PRD-A-1-x/dev-workflows/cost/s0.md"
        for how in ("remedy", "switch"):
            with tempfile.TemporaryDirectory() as tmp:
                remote, a, b = world(tmp)
                a.git("branch", "prd/A-1-x")
                a.write(s0, "cost zero\n")
                a.commit_all("A-1 Add dev-workflows session artifacts (implement)")
                a.run("commit", "--branch", "session/aa", *CM, "--include-ahead")
                a.run("lift", "--branch", "session/aa")
                if how == "remedy":
                    a.git("reset", "-q", "--keep", "origin/main")
                else:
                    a.git("switch", "-q", "prd/A-1-x")
                a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
                a.run("commit", "--branch", "session/aa", *CM)
                check(a.read(s0) == "cost zero\n" and a.git("show", "session/aa:" + s0) == "cost zero",
                      "[%s] a file a stranded commit added stays on the branch and in the tree" % how)
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            sp = "dev-workflows-cost/pending-2026-10-05-00000002.md"
            a.write(sp, "pending\n")
            a.commit_all("NOISSUE Add dev-workflows session artifacts (feedback)")
            a.run("commit", "--branch", "session/aa", *CM, "--include-ahead")
            a.git("reset", "-q", "--keep", "origin/main")  # the remedy run without its lift
            got = a.run("commit", "--branch", "session/aa", *CM)
            check(a.git("show", "session/aa:" + sp) == "pending",
                  "a stranded pending file the checkout dropped is never read as the run's relocation (%r)" % got)
        # a lift a lock interrupts leaves nothing to be read as a deletion
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            pend = "dev-workflows-cost/pending-2026-10-06-abcd1234.md"
            a.write(pend, "pending\n")
            a.add(FB, today("a1"))
            a.run("commit", "--branch", "session/aa", *CM)
            lock = os.path.join(a.path, ".git", "index.lock")
            open(lock, "w").close()
            got = a.run("lift", "--branch", "session/aa")
            os.remove(lock)
            a.run("commit", "--branch", "session/aa", *CM)
            a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(got.get("_rc") == 2 and a.git("show", "session/aa:" + pend) == "pending" and a.read(pend) == "pending\n",
                  "a lift a lock interrupts loses no file (%r)" % got)
            os.remove(os.path.join(a.path, pend))  # a later run relocates it
            a.run("commit", "--branch", "session/aa", *CM)
            a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(a.read(pend) is None and subprocess.run(["git", "-C", a.path, "cat-file", "-e", "session/aa:" + pend],
                  stderr=devnull).returncode != 0, "…and a relocation after it is recorded, never undone")
        # two worktrees holding the overlay: one's relocation is not undone by the other
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            pend = "dev-workflows-cost/pending-2026-10-06-abcd1234.md"
            a.write(pend, "pending\n")
            a.write(rs, "pos: a\n")
            a.run("commit", "--branch", "session/aa", *CM)
            w2 = Repo(os.path.join(tmp, "w2"))
            a.git("worktree", "add", "-q", "-b", "prd/A-1-x", w2.path)
            w2.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            os.remove(os.path.join(w2.path, pend))  # w2's run relocates the pending file
            w2.write(rs, "pos: w2\n")
            w2.run("commit", "--branch", "session/aa", *CM)
            got = a.run("commit", "--branch", "session/aa", *CM)
            check(subprocess.run(["git", "-C", a.path, "cat-file", "-e", "session/aa:" + pend], stderr=devnull).returncode != 0
                  and a.git("show", "session/aa:" + rs) == "pos: w2",
                  "another worktree's stale copies undo neither a relocation nor a newer resume.md (%r)" % got)
            a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(a.read(pend) is None and a.read(rs) == "pos: w2\n", "…and put-back brings that worktree up to date")
        # a session file removed by hand is put back, never deleted from the branch — a tracked one too
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.add(FB, today("a1"))
            a.run("commit", "--branch", "session/aa", *CM)
            os.remove(os.path.join(a.path, FB))
            got = a.run("commit", "--branch", "session/aa", *CM)
            a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(got.get("committed") is None and count(a.read(FB), today("a1")) == 1 and count(a.git("show", "session/aa:" + FB), today("a1")) == 1,
                  "a tracked session file removed by hand is put back, not deleted (%r)" % got)
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.write(cost1, "cost one\n")
            a.run("commit", "--branch", "session/aa", *CM)
            os.remove(os.path.join(a.path, cost1))  # rm, git clean, git stash -u
            got = a.run("commit", "--branch", "session/aa", *CM)
            a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(got.get("committed") is None and a.read(cost1) == "cost one\n",
                  "a session file removed by hand is put back, not deleted from the branch (%r)" % got)
        # a catch-up that brings a teammate's new file: put-back merges rather than defers, and keeps it
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            im = "specifications/PRD-A-1-x/implementation.md"
            a.add(FB, today("a1"))
            a.run("commit", "--branch", "session/aa", *CM)
            b.write(im, IMPL_HEAD + IMPL_1)
            b.commit_all("team")
            b.git("push", "-q", "origin", "main", env={"ALLOW_MAIN": "1"})
            a.git("fetch", "-q", "origin")
            a.run("lift", "--branch", "session/aa")
            a.git("pull", "-q", "--ff-only", "--no-rebase", "origin", "main")
            got = a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(got.get("sync", {}).get("merged") is True and not got["sync"].get("deferred")
                  and a.read(im) == IMPL_HEAD + IMPL_1 and count(a.read(FB), today("a1")) == 1,
                  "put-back after a catch-up merges the new default branch and keeps a teammate's file (%r)" % got)
        # a hand-edited log keeps the branch's older entries first
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            PREV, RUN = today("e-prev"), today("e-run")
            a.add(FB, PREV)
            a.run("commit", "--branch", "session/aa", *CM)
            a.run("lift", "--branch", "session/aa")
            a.add(FB, RUN)  # appended to HEAD's version: the lift was never put back
            got = a.run("commit", "--branch", "session/aa", *CM)
            on = a.git("show", "session/aa:" + FB)
            check(on == (SEED + "\n" + PREV + "\n" + RUN).rstrip("\n") and got.get("unsettled") == [],
                  "the entry-set merge puts the branch's entries before the working copy's, each once (%r)" % on)
        # a concurrent session that moves the branch mid-commit wins, and this run's files stay
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.add(FB, today("a1"))
            a.run("commit", "--branch", "session/aa", *CM)
            other = a.git("rev-parse", "origin/main")
            stub = os.path.join(tmp, "gpg-stub")
            with open(stub, "w") as fh:
                fh.write('#!/bin/sh\ncat >/dev/null\ngit -C "$SB_REPO" update-ref refs/heads/session/aa "$SB_OTHER"\n'
                         'echo "[GNUPG:] SIG_CREATED D 1 8 00 1 X" >&2\n'
                         'printf -- "-----BEGIN PGP SIGNATURE-----\\n\\nstub\\n-----END PGP SIGNATURE-----\\n"\n')
            os.chmod(stub, 0o755)
            a.git("config", "commit.gpgSign", "true")
            a.git("config", "gpg.program", stub)
            a.add(FB, today("a2"))
            got = a.run("commit", "--branch", "session/aa", *CM, env={"SB_REPO": a.path, "SB_OTHER": other})
            check(got.get("_rc") == 2 and a.git("rev-parse", "session/aa") == other and count(a.read(FB), today("a2")) == 1,
                  "a branch moved under a commit is left as moved, exit 2, the files kept (%r)" % got)
        # only follow-ups.md merges by union; the overwritten and register shapes are unset; no
        # block-shaped file is named, and a clone's older block is rewritten in place
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            info = os.path.join(a.path, ".git", "info", "attributes")
            older = "\n".join([ATTR_BEGIN, "**/dev-workflows/** merge=union", "**/implementation.md merge=union",
                               "**/*-implementation-gaps.md merge=union", ATTR_END]) + "\n"
            with open(info, "w", encoding="utf-8") as fh:
                fh.write("*.bin binary\n" + older + "*.png -diff\n")
            a.run("commit", "--branch", "session/aa", *CM)
            with open(info, encoding="utf-8") as fh:
                got = fh.read()
            check(got == "*.bin binary\n" + "\n".join([ATTR_BEGIN, *ATTRIBUTES, ATTR_END]) + "\n*.png -diff\n",
                  "an older block is rewritten in place, the user's own lines kept (%r)" % got)
            for path, want in [(FB, "unspecified"), (cost1, "unspecified"), ("dev-workflows-feedback/x.md", "unspecified"),
                               ("dev-workflows-cost/pending-x.md", "unspecified"),
                               ("documentation/acme/dev-workflows/feedback/x.md", "unspecified"),
                               ("specifications/PRD-A-1-x/implementation.md", "unspecified"),
                               ("specifications/PRD-A-1-x/release-notes.md", "unspecified"),
                               ("specifications/PRD-A-1-x/follow-ups.md", "union"),
                               ("specifications/PRD-A-1-x/PRD-A-1-implementation-gaps.md", "unset"),
                               ("specifications/PRD-A-1-x/EPIC-A-1-1-y/_security.md", "unspecified"),
                               (rs, "unset"), (pr, "unset"),
                               ("security/acme-api/register.json", "unset"), ("security/acme-api/register.md", "unset")]:
                got = a.git("check-attr", "merge", "--", path).rsplit(": ", 1)[-1]
                check(got == want, "%s merges as %s, not %s" % (path, want, got))
        # an OS error is "could not run" (exit 2), never a traceback
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.write(cost1, "cost one\n")
            a.run("commit", "--branch", "session/aa", *CM)
            a.run("lift", "--branch", "session/aa")
            costdir = os.path.dirname(os.path.join(a.path, cost1))
            os.rmdir(costdir)
            a.write("specifications/PRD-A-1-x/dev-workflows/cost", "a file where a directory goes\n")
            got = a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(got.get("_rc") == 2 and "Traceback" not in got.get("_err", ""), "an OSError exits 2 (%r)" % got)
        # a git whose merge-tree cannot merge without a checkout
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            fake = os.path.join(tmp, "oldgit")
            os.makedirs(fake)
            with open(os.path.join(fake, "git"), "w") as fh:
                fh.write('#!/bin/sh\nfor x in "$@"; do [ "$x" = merge-tree ] && '
                         '{ echo "usage: git merge-tree <branch1> <branch2>" >&2; exit 129; }; done\n'
                         'exec "%s" "$@"\n' % shutil.which("git"))
            os.chmod(os.path.join(fake, "git"), 0o755)
            old = {"PATH": fake + os.pathsep + os.environ.get("PATH", "")}
            a.git("config", "workflows.sessionBranch", "true")
            got = a.run("mode", "--default", "main", env=dict(old, GIT_USER_INITIALS="aa"))
            check(got.get("mode") == "unsupported", "mode says unsupported where merge-tree cannot merge (%r)" % got)
            a.add(FB, today("a1"))
            a.run("commit", "--branch", "session/aa", *CM)
            b.add(FB, today("team"))
            b.commit_all("team")
            b.git("push", "-q", "origin", "main", env={"ALLOW_MAIN": "1"})
            a.git("fetch", "-q", "origin")
            a.add(FB, today("a2"))
            got = a.run("commit", "--branch", "session/aa", *CM, env=old)
            check(got.get("committed") and got.get("sync", {}).get("error"),
                  "a commit that lands reports a merge it could not make, rather than exit 2 (%r)" % got)
        # a switch to a deliverable branch cut from an older main, with the overlay present
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.git("branch", "prd/A-1-x")
            b.add(FB, today("team"))
            b.commit_all("team")
            b.git("push", "-q", "origin", "main", env={"ALLOW_MAIN": "1"})
            a.git("pull", "-q", "--ff-only", "--no-rebase", "origin", "main")
            a.add(FB, today("a1"))
            a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            check(subprocess.run(["git", "-C", a.path, "switch", "-q", "prd/A-1-x"], stdout=devnull,
                                 stderr=devnull).returncode != 0, "git refuses the switch over the overlay (the reason for lift)")
            a.run("lift", "--branch", "session/aa")
            a.git("switch", "-q", "prd/A-1-x")
            got = a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            fb = a.read(FB)
            check(count(fb, today("a1")) == 1 and count(fb, today("team")) == 1,
                  "lift, switch, put-back: nothing lost (%r)" % fb)
        # a working copy that is neither HEAD's nor the branch's is never overwritten
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.add(FB, today("a1"))
            a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            a.git("checkout", "--", FB)
            TYPED = today("typed by hand")
            a.add(FB, TYPED)
            a.write("specifications/PRD-A-1-x/dev-workflows/resume.md", "pos: typed\n")
            got = a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            fb = a.read(FB) or ""
            check(got.get("merged") == [FB] and fb == SEED + "\n" + today("a1") + "\n" + TYPED,
                  "put-back merges a foreign copy of an appended file with the branch's (%r, %r)" % (got, fb))
            check(got.get("skipped") == [], "…and skips none of the appended shapes (%r)" % got)
        # a hand edit after a manual lift never drops what only the branch holds
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            fu = "specifications/PRD-A-1-x/follow-ups.md"
            a.write(fu, "- [ ] one\n")
            a.commit_all("follow-ups on main")
            a.write(fu, "- [ ] two\n", append=True)
            a.add(FB, today("a1"))
            a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            a.run("lift", "--branch", "session/aa")
            a.write(fu, "- [x] one\n")  # ticked by hand, on HEAD's version
            os.remove(os.path.join(a.path, ".git", "info", "attributes"))  # as on a fresh clone
            got = a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            on_branch = a.git("show", "session/aa:" + fu)
            check("- [x] one" in on_branch and "- [ ] two" in on_branch,
                  "commit unions a hand edit with what only the branch held, losing neither (%r)" % on_branch)
            check(a.read(fu) == on_branch + "\n" and count(a.git("show", "session/aa:" + FB), today("a1")) == 1,
                  "…writes the merged copy back, and keeps the other file (%r)" % a.read(fu))
        # an overwritten shape is the working copy's, as before
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            rs = "specifications/PRD-A-1-x/dev-workflows/resume.md"
            a.write(rs, "pos: one\n")
            a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            a.run("lift", "--branch", "session/aa")
            a.write(rs, "pos: two\n")
            got = a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(got.get("skipped") == [rs] and a.read(rs) == "pos: two\n", "put-back leaves a foreign resume.md (%r)" % got)
            a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            check(a.git("show", "session/aa:" + rs) == "pos: two", "commit takes an overwritten file as it stands")
        # line endings: an eol=crlf session file is preserved as its LF blob, and put back in CRLF
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.write(".gitattributes", "*.md text eol=crlf\n")
            a.commit_all("crlf")
            os.remove(os.path.join(a.path, FB))
            a.git("checkout", "--", FB)  # checked out again, now in CRLF
            a.add(FB, today("a1"), eol="\r\n")
            a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "A-1 Add session")
            got = a.run("lift", "--branch", "session/aa")
            check(not got.get("unpreserved"), "a CRLF working copy of an LF blob counts as preserved (%r)" % got)
            a.run("put-back", "--branch", "session/aa", "--default-ref", "origin/main")
            check(today("a1").replace("\n", "\r\n") in (a.read(FB) or ""), "put-back writes the smudged, CRLF form")

        # ---- §8's merges keep entries whole: the entry-set rule in commit, sync and put-back ----
        IM = "specifications/PRD-A-1-x/EPIC-A-1-1-y/implementation.md"
        PB = ("put-back", "--branch", "session/aa", "--default-ref", "origin/main")

        def block(sha):
            """A same-day /implement block, differing from IMPL_2P only in its commit: git's union fuses two."""
            return IMPL_2P.replace("7be0d41", sha)

        def push_main(r, message="team"):
            """<r> commits everything and lands it on main, as a merged pull request would."""
            r.commit_all(message)
            r.git("push", "-q", "origin", "main", env={"ALLOW_MAIN": "1"})

        def placed_paths(r):
            with open(os.path.join(r.path, r.git("rev-parse", "--git-path", "session-branch-placed.json")),
                      encoding="utf-8") as fh:
                return set(json.load(fh))

        # two commit calls in a row on one implementation.md
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.write(IM, IMPL_HEAD + IMPL_1)
            push_main(a, "record")
            a.add(IM, IMPL_2)
            a.run("commit", "--branch", "session/aa", *CM)
            a.add(IM, IMPL_2P)
            got = a.run("commit", "--branch", "session/aa", *CM)
            on = a.git("show", "session/aa:" + IM)
            check(on == (IMPL_HEAD + IMPL_1 + "\n" + IMPL_2 + "\n" + IMPL_2P).rstrip("\n") and got.get("unsettled") == [],
                  "two commit calls in a row leave each entry once on the session branch (%r, %r)" % (got, on))
        # a commit after a sync merged a teammate's entry: E1 B1 on the branch, B1 at HEAD; with this
        # worktree's record, and without it (HEAD's version then stands for what it was given)
        for record in ("record", "no record"):
            with tempfile.TemporaryDirectory() as tmp:
                remote, a, b = world(tmp)
                E1, B1, E2 = block("e1e1e1e"), block("b1b1b1b"), block("e2e2e2e")
                a.write(IM, IMPL_HEAD + IMPL_1)
                push_main(a, "record")
                b.git("pull", "-q", "--ff-only", "--no-rebase", "origin", "main")
                a.add(IM, E1)
                a.run("commit", "--branch", "session/aa", *CM)
                b.add(IM, B1)
                push_main(b)
                a.git("fetch", "-q", "origin")
                a.run("lift", "--branch", "session/aa")
                a.git("pull", "-q", "--ff-only", "--no-rebase", "origin", "main")
                a.run(*PB)
                merged = IMPL_HEAD + IMPL_1 + "\n" + E1 + "\n" + B1
                check(a.read(IM) == merged and a.git("show", "HEAD:" + IM) == (IMPL_HEAD + IMPL_1 + "\n" + B1).rstrip("\n"),
                      "[%s] the catch-up's sync puts E1 B1 on the branch and in the tree, B1 at HEAD (%r)" % (record, a.read(IM)))
                if record == "no record":
                    os.remove(os.path.join(a.path, a.git("rev-parse", "--git-path", "session-branch-placed.json")))
                a.add(IM, E2)
                got = a.run("commit", "--branch", "session/aa", *CM)
                on = a.git("show", "session/aa:" + IM)
                check(on == (merged + "\n" + E2).rstrip("\n") and got.get("unsettled") == [],
                      "[%s] the next commit adds E2 and doubles nothing (%r, %r)" % (record, got, on))
        # a squash-merged session pull request, then a sync; then a second sync
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            A1, B1, A2, B2, A3 = (block(s) for s in ("a1a1a1a", "b1b1b1b", "a2a2a2a", "b2b2b2b", "a3a3a3a"))
            a.write(IM, IMPL_HEAD + IMPL_1)
            push_main(a, "record")
            a.add(IM, A1)
            a.run("commit", "--branch", "session/aa", *CM)
            a.git("push", "-q", "-u", "origin", "session/aa")
            merge_on_remote(tmp, remote, "session/aa", "squash")
            b.git("pull", "-q", "--ff-only", "--no-rebase", "origin", "main")
            b.add(IM, B1)
            push_main(b)
            a.git("fetch", "-q", "origin")
            a.add(IM, A2)
            got = a.run("commit", "--branch", "session/aa", *CM)
            want = IMPL_HEAD + IMPL_1 + "\n" + A1 + "\n" + A2 + "\n" + B1
            on = a.git("show", "session/aa:" + IM)
            check(got["sync"].get("merged") is True and on == want.rstrip("\n"),
                  "a sync after a squash-merged session pull request doubles nothing (%r, %r)" % (got, on))
            b.git("pull", "-q", "--ff-only", "--no-rebase", "origin", "main")
            b.add(IM, B2)
            push_main(b)
            a.git("fetch", "-q", "origin")
            a.add(IM, A3)
            got = a.run("commit", "--branch", "session/aa", *CM)
            on = a.git("show", "session/aa:" + IM)
            check(got["sync"].get("merged") is True and on == (want + "\n" + A3 + "\n" + B2).rstrip("\n"),
                  "…and a second sync doubles nothing (%r, %r)" % (got, on))
            check(a.read(IM) == on + "\n", "…the working copy aligned to it")
        # both sides appended to one implementation.md: both entries, not -X ours' version; and
        # Review Focus 5: a repository .gitattributes changes no outcome
        outcomes = {}
        for attrs in (None, "* merge=text\n", "* -merge\n", "* merge=union\n"):
            with tempfile.TemporaryDirectory() as tmp:
                remote, a, b = world(tmp)
                fu = "specifications/PRD-A-1-x/follow-ups.md"
                if attrs:
                    a.write(".gitattributes", attrs)
                a.write(IM, IMPL_HEAD + IMPL_1)
                a.write(fu, "- [ ] one\n")
                push_main(a, "record")
                b.git("pull", "-q", "--ff-only", "--no-rebase", "origin", "main")
                a.add(IM, IMPL_2)
                a.write(fu, "- [ ] mine\n", append=True)
                a.write(rs, "pos: mine\n")
                a.run("commit", "--branch", "session/aa", *CM)
                b.add(IM, IMPL_2P)
                b.write(fu, "- [ ] team\n", append=True)
                b.write(rs, "pos: team\n")
                push_main(b)
                a.git("fetch", "-q", "origin")
                got = a.run("sync", "--branch", "session/aa", "--default-ref", "origin/main")
                outcomes[attrs] = (got.get("merged"), got.get("conflict"), a.git("show", "session/aa:" + IM),
                                   a.git("show", "session/aa:" + fu), a.git("show", "session/aa:" + rs))
        want = (True, [], (IMPL_HEAD + IMPL_1 + "\n" + IMPL_2 + "\n" + IMPL_2P).rstrip("\n"),
                "- [ ] one\n- [ ] mine\n- [ ] team", "pos: mine")
        check(outcomes[None] == want,
              "a sync keeps both sides' appended entries and tasks whole, and this run's resume.md (%r)" % (outcomes[None],))
        for attrs, got in outcomes.items():
            check(got == outcomes[None], "a repository .gitattributes of %r changes no outcome (%r)" % (attrs, got))
        # the default side edited an entry both sides hold: no merge commit, the path in conflict
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.write(IM, IMPL_HEAD + IMPL_1)
            push_main(a, "record")
            b.git("pull", "-q", "--ff-only", "--no-rebase", "origin", "main")
            a.add(IM, IMPL_2)
            a.run("commit", "--branch", "session/aa", *CM)
            b.write(IM, IMPL_HEAD + IMPL_1.replace("commit:  a3f91c2", "commit:  a3f91c3"))
            push_main(b)
            a.git("fetch", "-q", "origin")
            tip, before = a.git("rev-parse", "session/aa"), a.read(IM)
            got = a.run("sync", "--branch", "session/aa", "--default-ref", "origin/main")
            check(got.get("conflict") == [IM] and got.get("merged") is False and a.git("rev-parse", "session/aa") == tip
                  and a.read(IM) == before, "an edited entry on the default side makes no merge commit (%r)" % got)
            check(got.get("conflicts") == [{"path": IM, "source": "origin/main"}],
                  "…and names the default ref as the source (%r)" % got.get("conflicts"))
        # the same identity on two clones: one removed an entry the other's copy still holds and added
        # to; the merge of origin's copy is refused, and its source is named
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.add(FB, today("a1 from clone a"))
            a.run("commit", "--branch", "session/aa", *CM)
            a.git("push", "-q", "-u", "origin", "session/aa")
            b.git("fetch", "-q", "origin")
            mine = SEED[:SEED.index("## ")] + today("b1 from clone b")  # e0, an entry main holds, removed by hand
            b.write(FB, mine)
            got = b.run("commit", "--branch", "session/aa", *CM)
            check(got["sync"].get("conflict") == [FB] and got["sync"].get("merged") is False
                  and got["sync"].get("conflicts") == [{"path": FB, "source": "origin/session/aa"}],
                  "a refused merge of origin's copy of the session branch names that copy as its source (%r)" % got)
            check(b.read(FB) == mine and b.git("show", "session/aa:" + FB) == mine.rstrip("\n"),
                  "…the removal committed as it is and the working copy left as it was (%r)" % b.read(FB))
            check("[rejected]" in b.git("push", "--porcelain", "origin", "session/aa", check=False),
                  "…so the push of the session branch is rejected")
            # §6's remedy: the same removal on the other clone; both then merge and push
            a.write(FB, SEED[:SEED.index("## ")] + today("a1 from clone a"))
            got = a.run("commit", "--branch", "session/aa", *CM)
            check(got.get("committed") and got.get("unsettled") == [], "clone a commits the same removal (%r)" % got)
            a.git("push", "-q", "origin", "session/aa")
            b.git("fetch", "-q", "origin")
            got = b.run("commit", "--branch", "session/aa", *CM)
            check(got["sync"].get("merged") is True and got["sync"].get("conflicts") == []
                  and b.git("show", "session/aa:" + FB) == (mine + "\n" + today("a1 from clone a")).rstrip("\n"),
                  "with the same removal on both clones, clone b merges clone a's copy, the entry gone (%r)" % got)
            out = b.git("push", "--porcelain", "origin", "session/aa", check=False)
            check("[rejected]" not in out and b.git("rev-parse", "session/aa")
                  == b.git("ls-remote", "origin", "refs/heads/session/aa").split()[0],
                  "…and its push goes through (%r)" % out)
        # Review Focus 3: implementation-format §1's block move, a removal, is committed as it is where
        # the branch has not moved since this worktree was given its version -- by its record, or after
        # a lift cleared the records -- and left out, in unsettled, where another worktree moved it on
        prd_im = "specifications/PRD-A-1-x/implementation.md"
        PRD_TOP, EPIC_TOP = "# Implementation — A-1 x\n\n", "# Implementation — A-1-1 y\n\n"
        LATER, OTHER = block("1a7e2b0"), block("0712e4d")
        for how in ("record", "lifted", "moved on"):
            with tempfile.TemporaryDirectory() as tmp:
                remote, a, b = world(tmp)
                a.write(prd_im, PRD_TOP + IMPL_1 + "\n" + IMPL_2)  # IMPL_2 is the Epic's, written before 4.1.2
                push_main(a, "record")
                a.add(prd_im, LATER)
                a.run("commit", "--branch", "session/aa", *CM)
                if how == "lifted":
                    a.git("push", "-q", "-u", "origin", "session/aa")
                    merge_on_remote(tmp, remote, "session/aa", "merge")
                    a.git("fetch", "-q", "origin")
                    a.run("lift", "--branch", "session/aa")
                    a.git("pull", "-q", "--ff-only", "--no-rebase", "origin", "main")
                    a.run(*PB)
                    check(prd_im not in placed_paths(a), "[lifted] no record holds the file (%r)" % placed_paths(a))
                elif how == "moved on":
                    w2 = Repo(os.path.join(tmp, "w2"))
                    a.git("worktree", "add", "-q", "-b", "prd/A-1-x", w2.path)
                    w2.run(*PB)
                    w2.add(prd_im, OTHER)
                    w2.run("commit", "--branch", "session/aa", *CM)
                on_before = a.git("show", "session/aa:" + prd_im)
                cut = PRD_TOP + IMPL_1 + "\n" + LATER
                a.write(prd_im, cut)
                a.write(IM, EPIC_TOP + IMPL_2)
                got = a.run("commit", "--branch", "session/aa", *CM)
                if how != "moved on":
                    check(got.get("unsettled") == [] and a.git("show", "session/aa:" + prd_im) == cut.rstrip("\n")
                          and a.git("show", "session/aa:" + IM) == (EPIC_TOP + IMPL_2).rstrip("\n"),
                          "[%s] the block move is committed as it is (%r)" % (how, got))
                else:
                    check(got.get("unsettled") == [prd_im] and got.get("paths") == [IM] and a.read(prd_im) == cut
                          and a.git("show", "session/aa:" + prd_im) == on_before,
                          "[moved on] the move is left out, in unsettled, the working copy untouched (%r)" % got)
                    got = a.run("lift", "--branch", "session/aa")
                    check(got.get("unpreserved") == [prd_im] and a.read(prd_im) == cut,
                          "[moved on] …and lift counts it unpreserved, discarding nothing (%r)" % got)
        # settle_copy: another worktree appended to the branch, this one to its working copy; in LF,
        # and in a CRLF working copy of an LF blob, by eol=crlf and by core.autocrlf=true (Review
        # Focus 2): the three versions are read in working-tree form, so their line endings agree
        for form in ("lf", "eol=crlf", "autocrlf=true"):
            with tempfile.TemporaryDirectory() as tmp:
                remote, a, b = world(tmp)
                eol = "\n" if form == "lf" else "\r\n"
                if form == "eol=crlf":
                    a.write(".gitattributes", "*.md text eol=crlf\n")
                    push_main(a, "crlf")
                elif form == "autocrlf=true":
                    a.git("config", "core.autocrlf", "true")
                if form != "lf":
                    os.remove(os.path.join(a.path, FB))
                    a.git("checkout", "--", FB)  # checked out again, now in CRLF
                    check(a.read(FB) == SEED.replace("\n", "\r\n"), "[%s] the working copy is CRLF" % form)
                A1, W1, A2 = today("a1 mine"), today("w1 from another worktree"), today("a2 mine again")
                a.add(FB, A1, eol=eol)
                a.run("commit", "--branch", "session/aa", *CM)
                w2 = Repo(os.path.join(tmp, "w2"))
                a.git("worktree", "add", "-q", "-b", "prd/A-1-x", w2.path)
                w2.run(*PB)
                w2.add(FB, W1, eol=eol)
                w2.run("commit", "--branch", "session/aa", *CM)
                a.add(FB, A2, eol=eol)
                got = a.run("commit", "--branch", "session/aa", *CM)
                want = SEED + "\n" + A1 + "\n" + W1 + "\n" + A2
                check(got.get("unsettled") == [] and a.read(FB) == want.replace("\n", eol),
                      "[%s] commit settles the working copy with the branch's, in its own line endings (%r, %r)"
                      % (form, got, a.read(FB)))
                stored = subprocess.run(["git", "-C", a.path, "cat-file", "blob", "session/aa:" + FB],
                                        stdout=subprocess.PIPE).stdout.decode("utf-8")
                check(stored == want, "[%s] …and commits both entries as an LF blob (%r)" % (form, stored))
        # put-back over a foreign working copy the entry-set rule refuses: skipped, untouched
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.add(FB, today("a1"))
            a.run("commit", "--branch", "session/aa", *CM)
            a.git("checkout", "--", FB)
            edited = SEED.replace("**Friction:** e0 first", "**Friction:** e0 first, reworded") + "\n" + today("typed")
            a.write(FB, edited)
            got = a.run(*PB)
            check(got.get("skipped") == [FB] and got.get("merged") == [] and a.read(FB) == edited,
                  "put-back leaves a foreign copy the entry-set rule refuses as it is, in skipped (%r)" % got)
        # where the branch has not moved, an entry only the session branch held is never lost: a copy
        # restored by hand, then appended to, gets it back; a session-only entry edited by hand keeps
        # its old version beside the edited one, the visible cost of that rule
        for how in ("restored, then appended to", "a session-only entry edited by hand"):
            with tempfile.TemporaryDirectory() as tmp:
                remote, a, b = world(tmp)
                A1, NEW = today("a1 mine"), today("new after the restore")
                a.add(FB, A1)
                a.run("commit", "--branch", "session/aa", *CM)
                if how.startswith("restored"):
                    a.git("checkout", "--", FB)
                    a.add(FB, NEW)
                    want = SEED + "\n" + NEW + "\n" + A1
                else:
                    edited = A1.replace("**Friction:** a1 mine", "**Friction:** a1 mine, corrected")
                    a.write(FB, SEED + "\n" + edited)
                    want = SEED + "\n" + edited + "\n" + A1
                got = a.run("commit", "--branch", "session/aa", *CM)
                check(got.get("unsettled") == [] and a.git("show", "session/aa:" + FB) == want.rstrip("\n")
                      and a.read(FB) == want, "[%s] the branch-only entry is put back after the copy (%r, %r)"
                      % (how, got, a.read(FB)))
        # keep_branch_only itself: nothing missing leaves the copy's bytes; entries HEAD holds stay
        # removed; branch-only ones follow in the given version's order, each once; mixed line endings refuse
        given = IMPL_HEAD + IMPL_1 + "\n" + IMPL_2 + "\n" + IMPL_2P
        kbo = keep_branch_only
        check(kbo(b"", given.encode(), given.encode()) == given.encode(),
              "keep_branch_only leaves a copy that holds every entry as it is")
        got = kbo(IMPL_HEAD.encode(), given.encode(), crlf(given + "\n" + B3).encode())
        check(got == crlf(given + "\n" + B3).encode(),
              "…a CRLF copy holding every entry of an LF version too: nothing to put back, no refusal (%r)" % got)
        got = kbo((IMPL_HEAD + IMPL_1).encode(), given.encode(), (IMPL_HEAD + "\n").encode())
        check(got == (IMPL_HEAD + "\n" + IMPL_2 + "\n" + IMPL_2P).encode(),
              "keep_branch_only keeps HEAD's dropped entry removed and puts back the branch-only ones (%r)" % got)
        got = kbo(None, (given + "\n" + IMPL_2).encode(), IMPL_HEAD.encode())
        check(got == (IMPL_HEAD + IMPL_1 + "\n" + IMPL_2 + "\n" + IMPL_2P).encode(),
              "…with HEAD lacking the file, each entry once (%r)" % got)
        check(kbo(None, given.encode(), crlf(IMPL_HEAD + IMPL_1).encode()) is None,
              "keep_branch_only refuses versions in different line-ending forms")
        # an assume-unchanged entry is hashed, never taken from the index
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.git("update-index", "--assume-unchanged", FB)
            a.add(FB, today("a1"))
            check(worktree_blob(a.path, FB) != a.git("rev-parse", "HEAD:" + FB),
                  "an assume-unchanged working copy that changed is hashed, not read from the index")
        # LF blobs under core.autocrlf=input, which smudges nothing: an editor saves the copy in CRLF and
        # a run appends; the branch has not moved and nothing needs putting back, so it is committed
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.git("config", "core.autocrlf", "input")
            a.write(IM, IMPL_HEAD + IMPL_1)
            push_main(a, "record")
            a.add(IM, IMPL_2)
            a.run("commit", "--branch", "session/aa", *CM)
            a.write(IM, crlf(IMPL_HEAD + IMPL_1 + "\n" + IMPL_2))
            a.add(IM, IMPL_2P, eol="\r\n")
            got = a.run("commit", "--branch", "session/aa", *CM)
            check(got.get("committed") and got.get("unsettled") == []
                  and a.git("show", "session/aa:" + IM) == (IMPL_HEAD + IMPL_1 + "\n" + IMPL_2 + "\n" + IMPL_2P).rstrip("\n"),
                  "a CRLF copy of LF blobs, appended to, is committed with every entry (%r)" % got)
            got = a.run("lift", "--branch", "session/aa")
            check(got.get("unpreserved") == [] and IM in got.get("lifted", []), "…and lift then moves on (%r)" % got)
        # follow-ups.md restored by hand, then edited, where the branch has not moved: a session-only
        # task comes back; a HEAD task the copy dropped stays dropped; a ticked HEAD task next to a
        # session-only one the copy dropped comes back beside its open copy, as git's union keeps an
        # adjacent pair; where the copy still holds the session-only task, nothing is put back and
        # the tick is committed as it is
        fu = "specifications/PRD-A-1-x/follow-ups.md"
        for top, edit, want in (
                ("- [ ] zero\n- [ ] one\n- [ ] mid\n", "- [ ] one\n- [ ] mid\n",
                 "- [ ] one\n- [ ] mid\n- [ ] two (session only)"),
                ("- [ ] one\n", "- [x] one\n", "- [ ] one\n- [ ] two (session only)\n- [x] one"),
                ("- [ ] one\n", "- [x] one\n- [ ] two (session only)\n", "- [x] one\n- [ ] two (session only)"),
                ("- [ ] one\n", "- [ ] zero\n- [ ] one",  # its last line's newline stripped: still one task
                 "- [ ] zero\n- [ ] one\n- [ ] two (session only)")):
            with tempfile.TemporaryDirectory() as tmp:
                remote, a, b = world(tmp)
                a.write(fu, top)
                push_main(a, "follow-ups")
                a.write(fu, "- [ ] two (session only)\n", append=True)
                a.run("commit", "--branch", "session/aa", *CM)
                a.git("checkout", "--", fu)
                a.write(fu, edit)
                got = a.run("commit", "--branch", "session/aa", *CM)
                check(got.get("unsettled") == [] and a.git("show", "session/aa:" + fu) == want and a.read(fu) == want + "\n",
                      "a restored follow-ups.md keeps the session-only task (%r, %r)" % (edit, a.git("show", "session/aa:" + fu)))
        # §6's unsettled remedy: the branch's version dropped an entry of the merge base (a teammate's
        # removal another worktree synced in) that the copy still holds; once the copy is the branch's
        # version with this run's entry after it, the next run commits it
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.write(IM, IMPL_HEAD + IMPL_1 + "\n" + IMPL_2)
            push_main(a, "record")
            a.add(FB, today("a1"))
            a.run("commit", "--branch", "session/aa", *CM)
            b.git("pull", "-q", "--ff-only", "--no-rebase", "origin", "main")
            b.write(IM, IMPL_HEAD + IMPL_1)  # implementation-format §1's move, made on main
            push_main(b, "move")
            a.git("fetch", "-q", "origin")
            w2 = Repo(os.path.join(tmp, "w2"))
            a.git("worktree", "add", "-q", "-b", "prd/A-1-x", w2.path)
            w2.run(*PB)  # merges the move into the session branch
            mine = block("d4d4d4d")
            a.add(IM, mine)
            got = a.run("commit", "--branch", "session/aa", *CM)
            check(got.get("unsettled") == [IM], "the copy the move left behind is unsettled (%r)" % got)
            a.write(IM, IMPL_HEAD + IMPL_1 + "\n" + mine)  # the branch's version, this run's entry after it
            got = a.run("commit", "--branch", "session/aa", *CM)
            check(got.get("unsettled") == [] and a.git("show", "session/aa:" + IM)
                  == (IMPL_HEAD + IMPL_1 + "\n" + mine).rstrip("\n"), "…and the remedy §6 names commits it (%r)" % got)
        # both sides changed a file identically (here a renormalisation to CRLF): git's merge stands
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.write(FB, SEED.replace("\n", "\r\n"))
            got = a.run("commit", "--branch", "session/aa", *CM)
            b.write(FB, SEED.replace("\n", "\r\n"))
            push_main(b, "crlf")
            a.git("fetch", "-q", "origin")
            got = a.run("sync", "--branch", "session/aa", "--default-ref", "origin/main")
            check(got.get("merged") is True and got.get("conflicts") == [],
                  "an identical change on both sides merges, never refused (%r)" % got)
        # a CRLF blob under core.autocrlf=input: a clean checkout is the index's blob, never a foreign copy
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.write(FB, SEED.replace("\n", "\r\n"))
            push_main(a, "crlf")  # committed with no autocrlf set: the blob holds CRLF
            a.git("config", "core.autocrlf", "input")
            check(worktree_blob(a.path, FB) == a.git("rev-parse", "HEAD:" + FB),
                  "a clean CRLF checkout under autocrlf=input is the index's blob (%r)" % worktree_blob(a.path, FB))
            a.add(FB, today("a1"), eol="\r\n")
            a.run("commit", "--branch", "session/aa", *CM)
            got = a.run("lift", "--branch", "session/aa")
            check(got.get("lifted") == [FB] and a.git("status", "--porcelain") == "", "…it lifts (%r)" % got)
            got = a.run("commit", "--branch", "session/aa", *CM)
            check(got.get("committed") is None and got.get("unsettled") == [],
                  "…a commit between the lift and its put-back reads the clean checkout as not in place (%r)" % got)
            got = a.run(*PB)
            check(got.get("written") == [FB] and got.get("skipped") == [] and count(a.read(FB).replace("\r\n", "\n"),
                  today("a1")) == 1, "…and put-back writes the branch's version over it (%r)" % got)
        # follow-ups.md of LF blobs under core.autocrlf=input, which smudges nothing, its copy saved in
        # CRLF by an editor: git's union matches lines byte for byte, so each CRLF line would stand
        # beside its LF copy. Where the branch has not moved and no task is missing, the copy is
        # committed as it is (stored in LF); where a task must be put back, where the branch moved on,
        # and in put-back, versions in two line-ending forms refuse, and the copy is left as it is
        for how in ("appended", "dropped a session-only task", "moved on", "put-back"):
            with tempfile.TemporaryDirectory() as tmp:
                remote, a, b = world(tmp)
                a.git("config", "core.autocrlf", "input")
                a.write(fu, "- [ ] one\n")
                push_main(a, "follow-ups")
                a.write(fu, "- [ ] two\n", append=True)
                a.run("commit", "--branch", "session/aa", *CM)
                if how == "moved on":
                    w2 = Repo(os.path.join(tmp, "w2"))
                    a.git("worktree", "add", "-q", "-b", "prd/A-1-x", w2.path)
                    w2.run(*PB)
                    w2.write(fu, "- [ ] w2\n", append=True)
                    w2.run("commit", "--branch", "session/aa", *CM)
                on_before = a.git("show", "session/aa:" + fu)
                copy = ("- [ ] one\r\n- [ ] three\r\n" if how.startswith("dropped")
                        else "- [ ] one\r\n- [ ] two\r\n- [ ] three\r\n")
                a.write(fu, copy)
                if how == "put-back":
                    got = a.run(*PB)
                    check(got.get("skipped") == [fu] and got.get("merged") == [] and a.read(fu) == copy,
                          "[crlf follow-ups, %s] the copy is left as it is, in skipped (%r, %r)" % (how, got, a.read(fu)))
                    continue
                got = a.run("commit", "--branch", "session/aa", *CM)
                on = a.git("show", "session/aa:" + fu)
                if how == "appended":
                    check(got.get("committed") and got.get("unsettled") == [] and a.read(fu) == copy
                          and on == "- [ ] one\n- [ ] two\n- [ ] three",
                          "[crlf follow-ups, %s] committed as it is, each task once (%r, %r)" % (how, got, on))
                    got = a.run("lift", "--branch", "session/aa")
                    check(got.get("unpreserved") == [] and fu in got.get("lifted", []),
                          "[crlf follow-ups, %s] …and lift then moves on (%r)" % (how, got))
                else:
                    check(got.get("unsettled") == [fu] and a.read(fu) == copy and on == on_before,
                          "[crlf follow-ups, %s] left out, in unsettled, the copy untouched (%r, %r)" % (how, got, on))
        # the guard itself: three follow-ups.md versions in two line-ending forms are never united
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q", tmp], check=True)
            head, given, cr = b"- [ ] one\n", b"- [ ] one\n- [ ] two\n", b"- [ ] one\r\n- [ ] two\r\n- [ ] three\r\n"
            check(settle(tmp, fu, head, given, cr) is None, "settle() refuses follow-ups.md versions in two forms")
            got = union_lines(tmp, fu, None, crlf("- [ ] one\n- [ ] two\n").encode(), cr)
            check(got == cr, "…and unites versions in one form, an absent base aside (%r)" % got)
            klo = keep_branch_only_lines
            check(klo(tmp, fu, head, given, cr) == cr,
                  "keep_branch_only_lines leaves a CRLF copy holding every task of LF versions as it is")
            check(klo(tmp, fu, head, given, b"- [ ] one\r\n- [ ] three\r\n") is None,
                  "…and refuses one that must have a task put back")
            # a version with no line ending at all (an editor that strips the final newline) reads as
            # LF: it unites with LF versions and still refuses beside CRLF ones
            got = union_lines(tmp, fu, b"- [ ] one", given, b"- [ ] one\n- [ ] team\n")
            check(got == b"- [ ] one\n- [ ] two\n- [ ] team\n",
                  "a base with no line ending unites with LF versions (%r)" % got)
            got = settle(tmp, fu, b"- [ ] one", crlf("- [ ] one\n- [ ] two\n").encode(), cr)
            check(got is None, "…and is refused beside CRLF ones (%r)" % got)
        # …and in a sync: main's follow-ups.md held one task with no final newline
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.write(fu, "- [ ] one")
            push_main(a, "follow-ups")
            b.git("pull", "-q", "--ff-only", "--no-rebase", "origin", "main")
            a.write(fu, "- [ ] one\n- [ ] mine\n")
            a.run("commit", "--branch", "session/aa", *CM)
            b.write(fu, "- [ ] one\n- [ ] team\n")
            push_main(b)
            a.git("fetch", "-q", "origin")
            got = a.run("sync", "--branch", "session/aa", "--default-ref", "origin/main")
            on = a.git("show", "session/aa:" + fu)
            check(got.get("merged") is True and got.get("conflict") == [] and on == "- [ ] one\n- [ ] mine\n- [ ] team",
                  "a sync settles follow-ups.md whose merge base has no final newline (%r, %r)" % (got, on))
        # a last line with no newline matches its copy on the other sides: union_lines ends each
        # version with a line ending in its own form first, where git's merge-file matches it with
        # neither its LF nor its CRLF copy and keeps it twice
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q", tmp], check=True)
            for form, eol in (("LF", "\n"), ("CRLF", "\r\n")):
                for b_, o_, t_, want in (("p\nx\n", "a\np\nx", "p\nx\nb\n", "a\np\nx\nb\n"),
                                         ("p\nx", "p\na\nx\n", "p\nx\nb\n", "p\na\nx\nb\n")):
                    got = union_lines(tmp, fu, *(s.replace("\n", eol).encode() for s in (b_, o_, t_)))
                    check(got == want.replace("\n", eol).encode(),
                          "[%s] a last line with no newline, in ours or in base, is kept once by union_lines (%r)"
                          % (form, got))
            got = keep_branch_only_lines(tmp, fu, b"- [ ] one\n", b"- [ ] one\n- [ ] two\n", b"- [ ] zero\n- [ ] one")
            check(got == b"- [ ] zero\n- [ ] one\n- [ ] two\n",
                  "keep_branch_only_lines puts a task back after a last line with no newline, each once (%r)" % got)
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            a.write(fu, "- [ ] one\n")
            push_main(a, "follow-ups")
            b.git("pull", "-q", "--ff-only", "--no-rebase", "origin", "main")
            a.write(fu, "- [ ] zero\n- [ ] one")
            a.run("commit", "--branch", "session/aa", *CM)
            b.write(fu, "- [ ] one\n- [ ] team\n")
            push_main(b)
            a.git("fetch", "-q", "origin")
            got = a.run("sync", "--branch", "session/aa", "--default-ref", "origin/main")
            on = a.git("show", "session/aa:" + fu)
            check(got.get("merged") is True and on == "- [ ] zero\n- [ ] one\n- [ ] team",
                  "a sync keeps a session-side last line with no newline once (%r, %r)" % (got, on))

        # ---- the replay (spec §3.2, §3.3): a run's session-file commits onto a remote that moved on ----
        def guarded(name, fn):
            """Run one replay case; a crash fails that case alone, so the rest still run."""
            try:
                fn()
            except Exception as e:
                check(False, "[replay: %s] crashed: %s: %s" % (name, type(e).__name__, str(e).strip()[:300]))

        R_SECF = "specifications/PRD-A-1-x/EPIC-A-1-1-y/_security.md"
        R_FU = "specifications/PRD-A-1-x/follow-ups.md"
        R_RS = "specifications/PRD-A-1-x/dev-workflows/resume.md"
        R_PTR = "specifications/PRD-A-1-x/dev-workflows/resume/20261201T000000Z-aaaaaaaa.md"  # per-run pointers
        R_PTR_NEW = "specifications/PRD-A-1-x/dev-workflows/resume/20261222T100812Z-bbbbbbbb.md"
        R_PTR_TOO = "specifications/PRD-A-1-x/dev-workflows/resume/20261222T100900Z-cccccccc.md"
        R_PEND = "dev-workflows-cost/pending-2026-10-28-abcd1234.md"
        R_ACC = "specifications/PRD-A-2-café/dev-workflows/A-2-feedback.md"
        R_COST = "specifications/PRD-A-2-café/dev-workflows/cost/5e55a0d1.md"  # PRD-A-1-x holds no cost/ at p
        R_DOCS = "documentation/acme-docs/dev-workflows/feedback/2026-10-28.md"
        DOCS_HEAD = "---\ntype: dev-workflows-feedback\nprd: n/a\nslug: 2026-10-28\n---\n\n"
        SLUG = "acme-api"
        REG = "security/%s/" % SLUG
        RUN1 = REG + "runs/0001-20261016T091200Z-0a0a0a0a.json"
        RUN2T = REG + "runs/0002-20261028T110000Z-7e7e7e7e.json"  # a teammate's record
        RUN2M = REG + "runs/0002-20261028T100000Z-3a3a3a3a.json"  # this run's, sorting first
        SCAN2 = REG + "scans/20261028T100000Z-eb694d0/report.md"
        AUTHOR = {"GIT_AUTHOR_NAME": "Zoë Writer", "GIT_AUTHOR_EMAIL": "zoe@example.invalid",
                  "GIT_AUTHOR_DATE": "2026-10-28T09:15:00+05:30"}
        MSG = b"A-1 Add dev-workflows session artifacts (implement %d)\n\n  kept as typed, its trailing spaces too  \n\n"
        STUB = (
            "import json, os, sys\n"
            "a = sys.argv[1:]\n"
            "root, slug = a[a.index('--specs') + 1], a[a.index('--slug') + 1]\n"
            "runs = os.path.join(root, 'security', slug, 'runs')\n"
            "names = sorted(n for n in os.listdir(runs) if n.endswith('.json')) if os.path.isdir(runs) else []\n"
            "for n in names:\n"
            "    with open(os.path.join(runs, n), encoding='utf-8') as fh:\n"
            "        json.load(fh)  # a record with conflict markers fails, as register.py's replay does\n"
            "body = {'register.json': json.dumps({'runs': names}, indent=2, sort_keys=True) + '\\n',\n"
            "        'register.md': '<!-- Generated by the stub. -->\\n\\n# Security register: %s\\n\\n' % slug\n"
            "        + ''.join('- [SEC#%d] %s\\n' % (i + 1, n) for i, n in enumerate(names))}\n"
            "for name, text in body.items():\n"
            "    with open(os.path.join(root, 'security', slug, name), 'w', encoding='utf-8', newline='\\n') as fh:\n"
            "        fh.write(text)\n"
            "print(json.dumps({'rebuilt': slug, 'numbers': {'origin-' + n[:-5]: i + 1 for i, n in enumerate(names)}}))\n")

        def stub_register(paths):
            """What STUB writes and prints for a security/<slug>/ holding these run records."""
            names = sorted(os.path.basename(p) for p in paths)
            return (json.dumps({"runs": names}, indent=2, sort_keys=True) + "\n",
                    "<!-- Generated by the stub. -->\n\n# Security register: %s\n\n" % SLUG
                    + "".join("- [SEC#%d] %s\n" % (i + 1, n) for i, n in enumerate(names)),
                    {"origin-" + n[:-5]: i + 1 for i, n in enumerate(names)})

        def run_record(seq, at, origin):
            return json.dumps({"seq": seq, "at": at, "findings": [{"origin": origin, "status": "open"}]},
                              indent=2, sort_keys=True) + "\n"

        def write_register(r, runs):
            js, md, _ = stub_register(runs)
            r.write(REG + "register.json", js)
            r.write(REG + "register.md", md)

        def pointer(done):
            """A per-run pointer; two of them differ only in the *Last completed* line."""
            return "**Last completed:** %s\n" % done + "".join("- carried forward: item %d\n" % i for i in range(1, 7))

        def rworld(tmp, attrs):
            """A bare origin (no hook) and two clones of a seed holding every session-file shape the
            replay settles, under the repository .gitattributes <attrs>, where one is given."""
            seed = Repo(os.path.join(tmp, "seed"))
            subprocess.run(["git", "init", "-q", "-b", "main", seed.path], check=True)
            seed.configure()
            if attrs:
                seed.write(".gitattributes", attrs)
            seed.write("specifications/PRD-A-1-x/prd.md", "# PRD\n")
            seed.write(FB, SEED)
            seed.write(IM, IMPL_HEAD + IMPL_1)
            seed.write(R_SECF, SEC_HEAD + SEC_1)
            seed.write(R_FU, "- [ ] one\n")
            seed.write(R_RS, "pos: base\n")
            seed.write(R_PTR, pointer("2026-12-01T00:00:00Z"))
            seed.write(R_PEND, COST_HEAD + cost("2026-10-27T08:00:00Z"))
            seed.write(R_COST, COST_HEAD + cost("2026-10-26T15:00:00Z"))
            seed.write(R_ACC, SEED)
            seed.write(RUN1, run_record(1, "2026-10-16T09:12:00Z", "s1:v3:aa"))
            write_register(seed, [RUN1])
            seed.commit_all("base")
            remote = os.path.join(tmp, "remote.git")
            subprocess.run(["git", "clone", "-q", "--bare", "-c", "maintenance.auto=false", seed.path, remote], check=True, stdout=devnull, stderr=devnull)
            clones = []
            for name in ("a", "b"):
                r = Repo(os.path.join(tmp, name))
                subprocess.run(["git", "clone", "-q", remote, r.path], check=True, stdout=devnull, stderr=devnull)
                r.configure()
                clones.append(r)
            stub, failing = os.path.join(tmp, "stub-register.py"), os.path.join(tmp, "failing-register.py")
            with open(stub, "w", encoding="utf-8") as fh:
                fh.write(STUB)
            with open(failing, "w", encoding="utf-8") as fh:
                fh.write(STUB + "sys.exit(3)  # it wrote both files and printed its numbers, then failed\n")
            return clones[0], clones[1], {"stub": stub, "failing": failing, None: None}

        def raw(r, *args):
            return subprocess.run(["git", "-C", r.path, "-c", "core.quotePath=false", *args], stdout=subprocess.PIPE,
                                  stderr=devnull).stdout

        def at(r, commit, path):
            """<path> as <commit> holds it, byte for byte, or None."""
            p = subprocess.run(["git", "-C", r.path, "cat-file", "blob", "%s:%s" % (commit, path)],
                               stdout=subprocess.PIPE, stderr=devnull)
            return p.stdout.decode("utf-8") if p.returncode == 0 else None

        def frozen(r):
            return r.state() + (r.git("for-each-ref"),)

        def replay_run(label, tmp, attrs, team, mine, rebuilds=("stub",)):
            """b lands <team>'s edits on origin's main; a commits each of <mine>'s edits, one commit
            each, as a run commits session files, and fetches. With a staged and further edited file
            and an untracked one of the user's own in a's checkout, a's commits are replayed onto
            origin/main once per entry of <rebuilds> (the stub, a failing script, or None). Checks,
            for every call: nothing in the checkout, the index or any ref moved; each replayed commit
            keeps its author, author date and message byte for byte on the one before it; and the
            replay lands no path the run's commits did not carry but the register's two files."""
            a, b, scripts = rworld(tmp, attrs)
            team(b)
            b.commit_all("team")
            b.git("push", "-q", "origin", "main")
            for i, edit in enumerate(mine):
                edit(a)
                a.git("add", "-A")
                with open(os.path.join(tmp, "msg"), "wb") as fh:
                    fh.write(MSG % (i + 1))
                a.git("commit", "-q", "--cleanup=verbatim", "-F", os.path.join(tmp, "msg"), env=AUTHOR)
            a.git("fetch", "-q", "origin")
            a.write("specifications/PRD-A-1-x/prd.md", "# PRD, staged\n")
            a.git("add", "specifications/PRD-A-1-x/prd.md")
            a.write("specifications/PRD-A-1-x/prd.md", "# PRD, staged, then edited again\n")
            a.write("notes.txt", "the user's own, untracked\n")
            commits = a.git("rev-list", "--reverse", "main", "--not", "origin/main").split()
            onto = a.git("rev-parse", "origin/main")
            carried = set()
            for c in commits:
                carried |= set(nul_list(subprocess.run(["git", "-C", a.path, "diff-tree", "--no-commit-id", "-r", "-z",
                                                        "--name-only", c], stdout=subprocess.PIPE)))
            before = frozen(a)
            results = []
            for rb in rebuilds:
                got = replay_commits(a.path, "refs/remotes/origin/main", commits, scripts[rb])
                check(frozen(a) == before, "[replay: %s, %s] nothing in the checkout, the index or any ref moved" % (label, rb))
                if got.get("refused") is None:
                    kept = [c for c in commits if c not in got.get("dropped", [])]
                    check(len(kept) == len(got.get("replayed", [])),
                          "[replay: %s] one new commit per commit not dropped (%r)" % (label, got))
                    parent = onto
                    for old, new in zip(kept, got.get("replayed", [])):
                        show = ("log", "-1", "--date=raw", "--format=%P%x00%an%x00%ae%x00%ad%x00%B")
                        check(raw(a, *show, new).split(b"\0", 1) == [parent.encode()] + raw(a, *show, old).split(b"\0", 1)[1:],
                              "[replay: %s] %s is replayed on %s with its author, date and message byte for byte (%r)"
                              % (label, old[:7], parent[:7], raw(a, *show, new)))
                        parent = new
                    check(got.get("tip") == parent, "[replay: %s] the tip is the last commit made, or onto (%r)" % (label, got))
                    landed = set(nul_list(subprocess.run(["git", "-C", a.path, "diff", "--name-only", "-z", "--no-renames",
                                                          onto, parent], stdout=subprocess.PIPE)))
                    check(landed <= carried | {REG + "register.json", REG + "register.md"},
                          "[replay: %s] it lands only what the run's commits carried (%r)" % (label, landed - carried))
                results.append(got)
            return a, results

        git_version = re.search(r"(\d+)\.(\d+)", subprocess.run(["git", "--version"], stdout=subprocess.PIPE)
                                .stdout.decode("utf-8", "replace"))
        can_replay = git_version is not None and (int(git_version.group(1)), int(git_version.group(2))) >= (2, 40)

        def replay_ok_cases():
            with tempfile.TemporaryDirectory() as tmp:
                subprocess.run(["git", "init", "-q", tmp], check=True)
                check(replay_ok(tmp) is can_replay,
                      "replay_ok answers yes exactly where git --version is 2.40 or later (%r, %r)"
                      % (replay_ok(tmp), git_version.group(0) if git_version else None))
                # git 2.40 prints --merge-base <commit>; 2.41 and later --[no-]merge-base (Review Focus 6)
                fake = os.path.join(tmp, "fake")
                os.makedirs(fake)
                path = os.environ.get("PATH", "")
                for line, want in (("    --merge-base <commit>", True), ("    --[no-]merge-base <commit>", True),
                                   ("    --[no-]messages", False)):
                    with open(os.path.join(fake, "git"), "w") as fh:
                        fh.write('#!/bin/sh\nfor x in "$@"; do\n  if [ "$x" = merge-tree ]; then\n    cat <<\'EOF\'\n'
                                 "usage: git merge-tree [--write-tree] [<options>] <branch1> <branch2>\n\n"
                                 "    --write-tree          do a real merge instead of a trivial merge\n"
                                 "%s\nEOF\n    exit 129\n  fi\ndone\nexec \"%s\" \"$@\"\n" % (line, shutil.which("git")))
                    os.chmod(os.path.join(fake, "git"), 0o755)
                    os.environ["PATH"] = fake + os.pathsep + path
                    try:
                        got = replay_ok(tmp)
                    finally:
                        os.environ["PATH"] = path
                    check(got is want, "replay_ok reads %r as %s (%r)" % (line.strip(), want, got))
                # the block: union for follow-ups.md, -merge for the overwritten and register shapes,
                # nothing for a block-shaped file
                block = os.path.join(tmp, "replay-attributes")
                with open(block, "w", encoding="utf-8") as fh:
                    fh.write(REPLAY_BLOCK)
                for p, want in ((R_FU, "union"), (R_RS, "unset"), ("specifications/PRD-A-1-x/pr-draft.md", "unset"),
                                ("specifications/PRD-A-1-x/PRD-A-1-implementation-gaps.md", "unset"),
                                (REG + "register.json", "unset"), (REG + "register.md", "unset"), (IM, "unspecified"),
                                (FB, "unspecified"), (R_SECF, "unspecified"), (R_PEND, "unspecified"),
                                (R_DOCS, "unspecified"), (RUN1, "unspecified")):
                    got = subprocess.run(["git", "-C", tmp, "-c", "core.attributesFile=" + block, "check-attr", "merge",
                                          "--", p], stdout=subprocess.PIPE).stdout.decode("utf-8").strip().rsplit(": ", 1)[-1]
                    check(got == want, "REPLAY_BLOCK gives %s merge: %s, not %s" % (p, want, got))
        guarded("replay_ok and REPLAY_BLOCK", replay_ok_cases)
        got = merge_class("specifications/PRD-A-1-x/dev-workflows/resume/20261222T100812Z-ab12cd34.md")
        check(got == "block", "per-run pointer: falls in the block class (%r)" % got)

        def replay_cases(attrs):
            tag = attrs.strip() if attrs else "no .gitattributes"
            with tempfile.TemporaryDirectory() as tmp:
                def where(name):
                    os.makedirs(os.path.join(tmp, name))
                    return os.path.join(tmp, name)

                # two same-day entries in each block-shaped format: both kept, the teammate's first
                def same_day():
                    TEAM_FB, MINE_FB = today("team, same day"), today("mine, same day")

                    def team(r):
                        r.add(IM, IMPL_2)
                        r.add(FB, TEAM_FB)
                        r.add(R_SECF, SEC_2)

                    def mine(r):
                        r.add(IM, IMPL_2P)
                        r.add(FB, MINE_FB)
                        r.add(R_SECF, SEC_3)
                    a, (got,) = replay_run("same day, " + tag, where("same-day"), attrs, team, [mine])
                    tip = got.get("tip")
                    check(got.get("refused") is None and len(got.get("replayed", [])) == 1 and got.get("dropped") == []
                          and at(a, tip, IM) == IMPL_HEAD + IMPL_1 + "\n" + IMPL_2 + "\n" + IMPL_2P
                          and at(a, tip, FB) == SEED + "\n" + TEAM_FB + "\n" + MINE_FB
                          and at(a, tip, R_SECF) == SEC_HEAD + SEC_1 + "\n" + SEC_2 + "\n" + SEC_3,
                          "[replay: same day, %s] implementation.md, feedback and _security.md keep both same-day "
                          "entries, the teammate's first (%r, %r)" % (tag, got, tip and at(a, tip, IM)))
                guarded("same day, " + tag, same_day)

                # a byte-identical append on both sides: the commit is already there, and dropped
                def identical():
                    SAME = today("the same entry, appended on both sides")
                    a, (got,) = replay_run("identical, " + tag, where("identical"), attrs,
                                           lambda r: r.add(FB, SAME), [lambda r: r.add(FB, SAME)])
                    check(got.get("refused") is None and got.get("replayed") == [] and len(got.get("dropped", [])) == 1
                          and got.get("tip") == a.git("rev-parse", "origin/main"),
                          "[replay: identical, %s] a commit whose change origin already holds is dropped (%r)" % (tag, got))
                guarded("identical, " + tag, identical)

                # Review Focus 4: a scan commit whose runs/ and scans/ files (and so its register) origin
                # already holds byte for byte, plus a new entry: replayed, the shared files untouched, and no
                # rebuild needed -- none is handed over
                def shared_scan():
                    def shared(r):
                        r.write(RUN2M, run_record(2, "2026-10-28T10:00:00Z", "s2:v3:bb"))
                        r.write(SCAN2, "# Scan report\n\nOne HIGH finding.\n")
                        write_register(r, [RUN1, RUN2M])

                    def team(r):
                        shared(r)
                        r.add(R_SECF, SEC_2)

                    def mine(r):
                        shared(r)
                        r.add(R_SECF, SEC_3)
                    a, (got,) = replay_run("shared scan, " + tag, where("shared-scan"), attrs, team, [mine], rebuilds=(None,))
                    tip = got.get("tip")
                    check(got.get("refused") is None and len(got.get("replayed", [])) == 1
                          and at(a, tip, R_SECF) == SEC_HEAD + SEC_1 + "\n" + SEC_2 + "\n" + SEC_3
                          and all(a.git("rev-parse", "%s:%s" % (tip, p)) == a.git("rev-parse", "origin/main:" + p)
                                  for p in (RUN2M, SCAN2, REG + "register.json", REG + "register.md")),
                          "[replay: shared scan, %s] files both sides hold alike are kept as they are (%r)" % (tag, got))
                guarded("shared scan, " + tag, shared_scan)

                # an overwritten shape both sides changed: c's version whole, a deletion included
                def resume_both():
                    a, (got,) = replay_run("resume.md, " + tag, where("resume"), attrs,
                                           lambda r: r.write(R_RS, "pos: team\n"), [lambda r: r.write(R_RS, "pos: mine\n")])
                    check(got.get("refused") is None and at(a, got.get("tip"), R_RS) == "pos: mine\n",
                          "[replay: resume.md, %s] both sides changed it: c's version (%r)" % (tag, got))
                guarded("resume.md, " + tag, resume_both)

                def resume_deleted():
                    a, (got,) = replay_run("resume.md deleted, " + tag, where("resume-deleted"), attrs,
                                           lambda r: r.write(R_RS, "pos: team\n"),
                                           [lambda r: os.remove(os.path.join(r.path, R_RS))])
                    check(got.get("refused") is None and len(got.get("replayed", [])) == 1
                          and at(a, got.get("tip"), R_RS) is None,
                          "[replay: resume.md deleted, %s] c's deletion stands over the teammate's change (%r)" % (tag, got))
                guarded("resume.md deleted, " + tag, resume_deleted)

                # …but an overwritten shape the teammate deleted and c changed is a modify/delete: refused,
                # never restored over the teammate's removal
                def resume_removed():
                    a, (got,) = replay_run("resume.md removed by the teammate, " + tag, where("resume-removed"), attrs,
                                           lambda r: os.remove(os.path.join(r.path, R_RS)),
                                           [lambda r: r.write(R_RS, "pos: mine\n")])
                    check(got.get("refused") == {"reason": "conflict", "path": R_RS},
                          "[replay: resume.md removed by the teammate, %s] c's change to it refuses (%r)" % (tag, got))
                guarded("resume.md removed by the teammate, " + tag, resume_removed)

                # one pointer per run: written once, never changed, removed later by the after-merge cleanup
                def pointer_removed():
                    a, (got,) = replay_run("per-run pointer removed, " + tag, where("pointer-removed"), attrs,
                                           lambda r: r.write(R_PTR_NEW, "pos: team\n"),
                                           [lambda r: os.remove(os.path.join(r.path, R_PTR))])
                    tip = got.get("tip")
                    check(got.get("refused") is None and at(a, tip, R_PTR) is None
                          and at(a, tip, R_PTR_NEW) == "pos: team\n",
                          "per-run pointer: a removal on one side over an unchanged file replays clean (%r)" % (got,))
                guarded("per-run pointer removed, " + tag, pointer_removed)

                def pointer_removed_by_origin():
                    a, (got,) = replay_run("per-run pointer removed by origin, " + tag, where("pointer-removed-origin"),
                                           attrs, lambda r: os.remove(os.path.join(r.path, R_PTR)),
                                           [lambda r: r.write(R_PTR_NEW, "pos: mine\n")])
                    tip = got.get("tip")
                    check(got.get("refused") is None and at(a, tip, R_PTR) is None
                          and at(a, tip, R_PTR_NEW) == "pos: mine\n",
                          "per-run pointer: a removal on one side over an unchanged file replays clean (origin removes) (%r)" % (got,))
                guarded("per-run pointer removed by origin, " + tag, pointer_removed_by_origin)

                # two runs each carry the same items into a pointer of their own; with nothing deleted,
                # git has no deleted file to pair either near-copy with as a rename
                def pointers_added():
                    team, mine = pointer("2026-12-22T10:08:12Z"), pointer("2026-12-22T10:09:00Z")
                    a, (got,) = replay_run("per-run pointers added, " + tag, where("pointers-added"), attrs,
                                           lambda r: r.write(R_PTR_NEW, team),
                                           [lambda r: r.write(R_PTR_TOO, mine)])
                    tip = got.get("tip")
                    check(got.get("refused") is None and at(a, tip, R_PTR) == pointer("2026-12-01T00:00:00Z")
                          and at(a, tip, R_PTR_NEW) == team and at(a, tip, R_PTR_TOO) == mine,
                          "per-run pointer: two sides adding near-copies, deleting nothing, replay clean (%r)" % (got,))
                guarded("per-run pointers added, " + tag, pointers_added)

                def pointer_removed_both():
                    def remove(r):
                        os.remove(os.path.join(r.path, R_PTR))
                    a, (got,) = replay_run("per-run pointer removed on both sides, " + tag, where("pointer-removed-both"),
                                           attrs, remove, [remove])
                    check(got.get("refused") is None and at(a, got.get("tip"), R_PTR) is None,
                          "per-run pointer: a removal on both sides replays clean (%r)" % (got,))
                guarded("per-run pointer removed on both sides, " + tag, pointer_removed_both)

                # a teammate renamed the PRD folder: merge-tree follows the rename and would publish the
                # run's content at a path the run never wrote -- c's resume.md under both folders, or a
                # new file the run added directly in the old folder silently moved there
                # (merge.directoryRenames=true; unset, git reports it conflicted). Refused, whatever
                # git's own rename settings. (git moves no file that sits in a subfolder the run created.)
                RENAMED = "specifications/PRD-A-1-renamed"
                NEW_GAPS = "specifications/PRD-A-1-x/PRD-A-1-implementation-gaps.md"

                def folder_rename(r):
                    r.git("mv", "specifications/PRD-A-1-x", RENAMED)

                def renamed_resume():
                    a, (got,) = replay_run("folder renamed, resume.md, " + tag, where("renamed-resume"), attrs,
                                           folder_rename, [lambda r: r.write(R_RS, "pos: mine\n")])
                    check(got.get("refused") == {"reason": "conflict", "path": R_RS},
                          "[replay: folder renamed, resume.md, %s] the run's resume.md under the old folder refuses "
                          "(%r)" % (tag, got))
                guarded("folder renamed, resume.md, " + tag, renamed_resume)

                for dir_renames in (None, "true"):
                    def renamed_new_file(dir_renames=dir_renames):
                        def mine(r):
                            if dir_renames:
                                r.git("config", "merge.directoryRenames", dir_renames)
                            r.write(NEW_GAPS, "# Implementation gaps — A-1\n\n- none found\n")
                        label = "folder renamed, a new file, merge.directoryRenames=%s, %s" % (dir_renames or "unset", tag)
                        a, (got,) = replay_run(label, where("renamed-new-" + (dir_renames or "unset")), attrs,
                                               folder_rename, [mine])
                        check(got.get("refused") == {"reason": "conflict", "path": RENAMED + "/PRD-A-1-implementation-gaps.md"},
                              "[replay: %s] a file the run added under the old folder refuses, never relocated (%r)"
                              % (label, got))
                    guarded("folder renamed, a new file, " + tag, renamed_new_file)

                # git moves no file the run added in a subfolder it created under the renamed folder, and
                # reports none, so the tree would bring the old folder back holding that one file: a file
                # c adds under a directory p held and onto holds nothing under (removed, or renamed away)
                # is refused, whatever git's rename heuristics found. A directory onto still holds, and
                # one the run created, are not
                NEW_COST = "specifications/PRD-A-1-x/dev-workflows/cost/s9.md"
                NEW_PRD = "specifications/PRD-A-9-new/dev-workflows/cost/s1.md"
                COST_NEW = COST_HEAD + cost("2026-10-28T09:00:00Z")

                def renamed_subfolder():
                    a, (got,) = replay_run("folder renamed, a new subfolder, " + tag, where("renamed-subfolder"), attrs,
                                           folder_rename, [lambda r: r.write(NEW_COST, COST_NEW)])
                    check(got.get("refused") == {"reason": "conflict", "path": NEW_COST},
                          "[replay: folder renamed, a new subfolder, %s] a file the run added in a subfolder of the "
                          "renamed folder refuses (%r)" % (tag, got))
                guarded("folder renamed, a new subfolder, " + tag, renamed_subfolder)

                def folder_still_held():
                    a, (got,) = replay_run("a folder onto still holds, " + tag, where("still-held"), attrs,
                                           lambda r: os.remove(os.path.join(r.path, R_RS)),
                                           [lambda r: r.write(NEW_COST, COST_NEW)])
                    check(got.get("refused") is None and at(a, got.get("tip"), NEW_COST) == COST_NEW
                          and at(a, got.get("tip"), R_RS) is None,
                          "[replay: a folder onto still holds, %s] a file added where the teammate removed another "
                          "is replayed (%r)" % (tag, got))
                guarded("a folder onto still holds, " + tag, folder_still_held)

                def folder_the_run_made():
                    a, (got,) = replay_run("a folder the run created, " + tag, where("run-made"), attrs,
                                           lambda r: r.add(FB, today("team, elsewhere")),
                                           [lambda r: r.write(NEW_PRD, COST_NEW)])
                    check(got.get("refused") is None and at(a, got.get("tip"), NEW_PRD) == COST_NEW,
                          "[replay: a folder the run created, %s] a file in folders neither p nor onto holds is "
                          "replayed (%r)" % (tag, got))
                guarded("a folder the run created, " + tag, folder_the_run_made)

                # the rule is for renamed or removed specification folders alone: a folder that holds
                # session files only, emptied by a teammate's run, is no rename to follow
                def pending_relocated():
                    NEW_PEND = "dev-workflows-cost/pending-2026-10-28-feedbeef.md"

                    def team(r):  # cost-emission §9: the last pending file moved into its PRD's folder
                        r.add(R_COST, cost("2026-10-27T08:00:00Z"))
                        os.remove(os.path.join(r.path, R_PEND))
                    a, (got,) = replay_run("pending file relocated, " + tag, where("pending-relocated"), attrs, team,
                                           [lambda r: r.write(NEW_PEND, COST_NEW)])
                    tip = got.get("tip")
                    check(got.get("refused") is None and at(a, tip, NEW_PEND) == COST_NEW and at(a, tip, R_PEND) is None,
                          "[replay: pending file relocated, %s] a new pending file after a teammate relocated the last "
                          "one is replayed (%r)" % (tag, got))
                guarded("pending file relocated, " + tag, pending_relocated)

                def cost_folder_emptied():
                    added = R_COST.rsplit("/", 1)[0] + "/s9.md"
                    a, (got,) = replay_run("dev-workflows/cost/ emptied, " + tag, where("cost-emptied"), attrs,
                                           lambda r: os.remove(os.path.join(r.path, R_COST)),
                                           [lambda r: r.write(added, COST_NEW)])
                    tip = got.get("tip")
                    check(got.get("refused") is None and at(a, tip, added) == COST_NEW and at(a, tip, R_COST) is None,
                          "[replay: dev-workflows/cost/ emptied, %s] a cost file added where a teammate emptied the PRD "
                          "folder's cost/ is replayed (%r)" % (tag, got))
                guarded("dev-workflows/cost/ emptied, " + tag, cost_folder_emptied)

                # follow-ups.md appended on both sides: git's union, onto's lines first
                def follow_ups():
                    a, (got,) = replay_run("follow-ups.md, " + tag, where("follow-ups"), attrs,
                                           lambda r: r.write(R_FU, "- [ ] team\n", append=True),
                                           [lambda r: r.write(R_FU, "- [ ] mine\n", append=True)])
                    check(got.get("refused") is None and at(a, got.get("tip"), R_FU) == "- [ ] one\n- [ ] team\n- [ ] mine\n",
                          "[replay: follow-ups.md, %s] both tasks, onto's first (%r)" % (tag, got))
                guarded("follow-ups.md, " + tag, follow_ups)

                # both sides created the same per-date docs feedback file: one header, both entries
                def add_add():
                    TEAM_D = entry("2026-10-28", "/document", "team docs run")
                    MINE_D = entry("2026-10-28", "/document", "mine docs run")
                    a, (got,) = replay_run("add/add, " + tag, where("add-add"), attrs,
                                           lambda r: r.write(R_DOCS, DOCS_HEAD + TEAM_D),
                                           [lambda r: r.write(R_DOCS, DOCS_HEAD + MINE_D)])
                    check(got.get("refused") is None and at(a, got.get("tip"), R_DOCS) == DOCS_HEAD + TEAM_D + "\n" + MINE_D,
                          "[replay: add/add, %s] a per-date file both sides created merges under one header (%r, %r)"
                          % (tag, got, got.get("tip") and at(a, got.get("tip"), R_DOCS)))
                guarded("add/add, " + tag, add_add)

                # a register both sides changed: rebuilt by the handed-over script over the merged
                # security/<slug>/; without one, or where it fails, refused
                def register():
                    def team(r):
                        r.write(RUN2T, run_record(2, "2026-10-28T11:00:00Z", "s2:v3:tt"))
                        write_register(r, [RUN1, RUN2T])

                    def mine(r):
                        r.write(RUN2M, run_record(2, "2026-10-28T10:00:00Z", "s2:v3:mm"))
                        write_register(r, [RUN1, RUN2M])
                    a, (got, none, failing) = replay_run("register, " + tag, where("register"), attrs, team, [mine],
                                                         rebuilds=("stub", None, "failing"))
                    tip = got.get("tip")
                    js, md, after = stub_register([RUN1, RUN2T, RUN2M])
                    check(got.get("refused") is None and at(a, tip, REG + "register.json") == js
                          and at(a, tip, REG + "register.md") == md and at(a, tip, RUN2T) and at(a, tip, RUN2M),
                          "[replay: register, %s] both records kept, the register the rebuild's (%r)" % (tag, got))
                    want = {"before_remote": {SLUG: stub_register([RUN1, RUN2T])[2]},
                            "before_run": {SLUG: stub_register([RUN1, RUN2M])[2]}, "after": {SLUG: after}}
                    check(got.get("numbers") == want and len({json.dumps(m, sort_keys=True) for m in want.values()}) == 3,
                          "[replay: register, %s] the three numbers maps, from onto, c and the rebuilt tree (%r)"
                          % (tag, got.get("numbers")))
                    for what, res in (("no rebuild script", none), ("a rebuild that fails", failing)):
                        check(res.get("refused") == {"reason": "register-rebuild", "path": REG},
                              "[replay: register, %s] %s refuses, naming the register (%r)" % (tag, what, res))
                    # c carried its record alone: the rebuilt files are the only paths c never changed
                    # that the replay may write
                    a, (got,) = replay_run("register, c's record alone, " + tag, where("register-record"), attrs, team,
                                           [lambda r: r.write(RUN2M, run_record(2, "2026-10-28T10:00:00Z", "s2:v3:mm"))])
                    tip = got.get("tip")
                    check(got.get("refused") is None and at(a, tip, REG + "register.json") == js
                          and at(a, tip, REG + "register.md") == md,
                          "[replay: register, c's record alone, %s] the rebuilt register is written (%r)" % (tag, got))
                guarded("register, " + tag, register)

                # a modify/delete, and a runs/ add/add of different content: refused, the path named
                def modify_delete():
                    a, (got,) = replay_run("modify/delete, " + tag, where("modify-delete"), attrs,
                                           lambda r: os.remove(os.path.join(r.path, R_PEND)),
                                           [lambda r: r.add(R_PEND, cost("2026-10-28T09:00:00Z"))])
                    check(got.get("refused") == {"reason": "conflict", "path": R_PEND},
                          "[replay: modify/delete, %s] a pending cost file the teammate relocated refuses (%r)" % (tag, got))
                guarded("modify/delete, " + tag, modify_delete)

                def runs_add_add():
                    def side(origin):
                        def edit(r):
                            r.write(RUN2M, run_record(2, "2026-10-28T10:00:00Z", origin))
                            write_register(r, [RUN1, RUN2M])
                        return edit
                    a, (got,) = replay_run("runs/ add/add, " + tag, where("runs-add-add"), attrs, side("s2:v3:tt"),
                                           [side("s2:v3:mm")])
                    check(got.get("refused") == {"reason": "conflict", "path": RUN2M},
                          "[replay: runs/ add/add, %s] one record name with two contents refuses (%r)" % (tag, got))
                guarded("runs/ add/add, " + tag, runs_add_add)

                # two local commits onto a remote that appended to the same file: both replayed, nothing doubled
                def two_commits():
                    T, A1, A2 = today("team appended"), today("a1, first local commit"), today("a2, second local commit")
                    a, (got,) = replay_run("two commits, " + tag, where("two-commits"), attrs, lambda r: r.add(FB, T),
                                           [lambda r: r.add(FB, A1), lambda r: r.add(FB, A2)])
                    rep = got.get("replayed", [])
                    check(got.get("refused") is None and len(rep) == 2
                          and at(a, rep[0], FB) == SEED + "\n" + T + "\n" + A1
                          and at(a, rep[1], FB) == SEED + "\n" + T + "\n" + A1 + "\n" + A2,
                          "[replay: two commits, %s] both replayed, each entry once (%r)" % (tag, got))
                guarded("two commits, " + tag, two_commits)

                # a session file whose path holds é is settled, not refused
                def accented():
                    TEAM_A, MINE_A = today("team, café"), today("mine, café")
                    a, (got,) = replay_run("é, " + tag, where("accented"), attrs, lambda r: r.add(R_ACC, TEAM_A),
                                           [lambda r: r.add(R_ACC, MINE_A)])
                    check(got.get("refused") is None and at(a, got.get("tip"), R_ACC) == SEED + "\n" + TEAM_A + "\n" + MINE_A,
                          "[replay: é, %s] a path holding é is settled (%r)" % (tag, got))
                guarded("é, " + tag, accented)

        # Review Focus 5: a repository .gitattributes changes no outcome above
        if can_replay:
            for attrs in (None, "* merge=text\n", "* -merge\n", "security/** export-ignore\n"):
                replay_cases(attrs)

        # ---- own_change (ruling C1): a run's own change to its session files, applied per path onto another
        # commit. Each case a repository whose HEAD commits <head>, onto and c1 built on HEAD and c2 on c1 by
        # tree_with and commit_tree, as the landing builds them, each {path: text, or None to remove} over its
        # parent's tree. Every *_snapshot case has a path dirty at the start (in c1) that the run also appends
        # to: what c1 holds and onto lacks is never the run's to land. Needs no merge-tree, so it runs on any git.
        OC_PRD = "specifications/PRD-A-1-x/prd.md"
        OC_COST = "specifications/PRD-A-1-x/dev-workflows/cost/5e55a0d1.md"
        OC_SLUG = "web"
        OC_REG = "security/%s/" % OC_SLUG
        OC_RA, OC_RT, OC_RX = (OC_REG + "runs/%s.json" % n for n in ("a", "t", "x"))
        OC_REGJ, OC_REGM = OC_REG + "register.json", OC_REG + "register.md"
        OC_E0, OC_S, OC_R, OC_R2, OC_B = (cost(t) for t in ("2026-11-01T08:00:00Z", "2026-11-10T09:00:00Z",
                                                            "2026-11-10T10:00:00Z", "2026-11-10T11:00:00Z",
                                                            "2026-11-05T12:00:00Z"))
        OC_EMPTY = {"before_remote": {}, "before_run": {}, "after": {}}

        def oc_commit(r, base, files):
            """<base>'s tree with <files> written over it, committed on <base> by tree_with and commit_tree."""
            entries = []
            for p, body in sorted(files.items()):
                if body is None:
                    entries.append("0 %s\t%s" % (ZERO, p))
                else:
                    sha = text(git(r.path, "hash-object", "-w", "--stdin", data=body.encode("utf-8")))
                    entries.append("100644 %s\t%s" % (sha, p))
            return commit_tree(r.path, tree_with(r.path, r.git("rev-parse", base + "^{tree}"), entries), [base], "oc\n")

        def oc(tmp, label, head, onto, c1, c2, register_rebuild=None, path_first=None):
            """own_change(onto, c1, c2) in a repository whose HEAD commits <head> and OC_PRD, its checkout left
            as a stayed run leaves it: c2's session files in the working tree, a staged edit and an untracked
            file of the user's own; with <path_first>, that folder first on PATH for the call. Checks
            oc_checkout_untouched -- HEAD, the index, git status, every ref and the working copies as they
            were -- and returns (the repository, onto, the result)."""
            r = Repo(os.path.join(tmp, label))
            subprocess.run(["git", "init", "-q", "-b", "main", r.path], check=True)
            r.configure()
            files = {OC_PRD: "# PRD\n"}
            files.update(head)
            for p, body in files.items():
                r.write(p, body)
            r.commit_all("base")
            h = r.git("rev-parse", "HEAD")
            o, k1 = oc_commit(r, h, onto), oc_commit(r, h, c1)
            k2 = oc_commit(r, k1, c2)
            for p, body in c2.items():
                if body is not None:
                    r.write(p, body)
                elif os.path.exists(os.path.join(r.path, p)):
                    os.remove(os.path.join(r.path, p))
            r.write(OC_PRD, "# PRD, staged\n")
            r.git("add", OC_PRD)
            r.write("notes.txt", "the user's own, untracked\n")
            before = frozen(r) + tuple(r.read(p) for p in sorted(c2))
            path = os.environ.get("PATH", "")
            if path_first:
                os.environ["PATH"] = path_first + os.pathsep + path
            try:
                got = own_change(r.path, o, k1, k2, register_rebuild)
            finally:
                os.environ["PATH"] = path
            check(frozen(r) + tuple(r.read(p) for p in sorted(c2)) == before,
                  "[own_change: oc_checkout_untouched, %s] HEAD, the index, git status, every ref and the working "
                  "copies are as they were" % label)
            return r, o, got

        def oc_onto_tree(r, o):
            return r.git("rev-parse", o + "^{tree}")

        def oc_refused(reason, *paths, detail=None):
            return [{"reason": reason, "path": p, "detail": detail} for p in sorted(paths)]

        def oc_cases():
            with tempfile.TemporaryDirectory() as tmp:
                # follow-ups.md: onto's lines, then the lines c2 adds that neither c1 nor onto holds
                def lines_snapshot(label, path_first=None):
                    return oc(tmp, label, {R_FU: "- [ ] a\n"}, {}, {R_FU: "- [ ] a\n- [ ] OUTER\n"},
                              {R_FU: "- [ ] a\n- [ ] OUTER\n- [ ] INNER\n"}, path_first=path_first)

                def oc_lines_snapshot():
                    r, o, got = lines_snapshot("oc_lines_snapshot")
                    check(got.get("refused") == [] and got.get("paths") == [R_FU] and got.get("numbers") == OC_EMPTY
                          and at(r, got.get("tree"), R_FU) == "- [ ] a\n- [ ] INNER\n",
                          "[own_change: oc_lines_snapshot] onto's line, then the run's INNER; c1's OUTER never lands "
                          "(%r, %r)" % (got, at(r, got.get("tree"), R_FU)))
                guarded("oc_lines_snapshot", oc_lines_snapshot)

                def oc_lines_branch_only():
                    r, o, got = oc(tmp, "oc_lines_branch_only", {R_FU: "- [ ] a\n- [ ] b\n"}, {R_FU: "- [ ] a\n"}, {},
                                   {R_FU: "- [ ] a\n- [x] b\n- [ ] n\n"})
                    check(got.get("refused") == oc_refused("dropped", R_FU) and got.get("paths") == []
                          and got.get("tree") == oc_onto_tree(r, o),
                          "[own_change: oc_lines_branch_only] a branch-only line ticked is refused dropped, onto's tree "
                          "unchanged (%r)" % got)
                guarded("oc_lines_branch_only", oc_lines_branch_only)

                def oc_lines_remove_branch_only():
                    r, o, got = oc(tmp, "oc_lines_remove_branch_only", {R_FU: "- [ ] a\n- [ ] b\n"}, {R_FU: "- [ ] a\n"},
                                   {}, {R_FU: "- [ ] a\n"})
                    check(got.get("refused") == oc_refused("dropped", R_FU) and got.get("tree") == oc_onto_tree(r, o),
                          "[own_change: oc_lines_remove_branch_only] a branch-only line removed is refused dropped (%r)"
                          % got)
                guarded("oc_lines_remove_branch_only", oc_lines_remove_branch_only)

                def oc_lines_tick_onto():
                    r, o, got = oc(tmp, "oc_lines_tick_onto", {R_FU: "- [ ] a\n"}, {}, {}, {R_FU: "- [x] a\n"})
                    check(got.get("refused") == [] and got.get("paths") == [R_FU]
                          and at(r, got.get("tree"), R_FU) == "- [ ] a\n- [x] a\n",
                          "[own_change: oc_lines_tick_onto] a line onto holds, ticked, lands as a second copy beside it "
                          "(%r, %r)" % (got, at(r, got.get("tree"), R_FU)))
                guarded("oc_lines_tick_onto", oc_lines_tick_onto)

                def oc_lines_remove_onto():
                    r, o, got = oc(tmp, "oc_lines_remove_onto", {R_FU: "- [ ] a\n- [ ] k\n"}, {}, {}, {R_FU: "- [ ] k\n"})
                    check(got.get("refused") == [] and got.get("paths") == [R_FU] and got.get("tree") == oc_onto_tree(r, o),
                          "[own_change: oc_lines_remove_onto] a line onto holds that the run dropped stays: accepted, "
                          "onto's file unchanged (%r)" % got)
                guarded("oc_lines_remove_onto", oc_lines_remove_onto)

                def oc_lines_onto_has():
                    r, o, got = oc(tmp, "oc_lines_onto_has", {R_FU: "- [ ] a\n"}, {R_FU: "- [ ] a\n- [ ] n\n"}, {},
                                   {R_FU: "- [ ] a\n- [ ] n\n- [ ] m\n"})
                    check(got.get("refused") == [] and at(r, got.get("tree"), R_FU) == "- [ ] a\n- [ ] n\n- [ ] m\n",
                          "[own_change: oc_lines_onto_has] a line the run adds that onto already holds is not added "
                          "twice (%r, %r)" % (got, at(r, got.get("tree"), R_FU)))
                guarded("oc_lines_onto_has", oc_lines_onto_has)

                def oc_lines_new_file():
                    for label, c1, c2, want in (
                            ("oc_lines_new_file", {}, {R_FU: "- [ ] x\n- [ ] y\n"}, "- [ ] x\n- [ ] y\n"),
                            ("oc_lines_new_file-c1", {R_FU: "- [ ] b\n"}, {R_FU: "- [ ] b\n- [ ] n\n"}, "- [ ] n\n")):
                        r, o, got = oc(tmp, label, {}, {}, c1, c2)
                        check(got.get("refused") == [] and got.get("paths") == [R_FU]
                              and at(r, got.get("tree"), R_FU) == want,
                              "[own_change: %s] onto lacks follow-ups.md: the lines c2 adds that c1 lacks (%r, %r)"
                              % (label, got, at(r, got.get("tree"), R_FU)))
                guarded("oc_lines_new_file", oc_lines_new_file)

                # a block-shaped file: onto's version, then the entries c2 adds that neither c1 nor onto holds
                def oc_block_snapshot():
                    r, o, got = oc(tmp, "oc_block_snapshot", {OC_COST: COST_HEAD + OC_E0}, {},
                                   {OC_COST: COST_HEAD + OC_E0 + "\n" + OC_S},
                                   {OC_COST: COST_HEAD + OC_E0 + "\n" + OC_S + "\n" + OC_R})
                    check(got.get("refused") == [] and got.get("paths") == [OC_COST]
                          and at(r, got.get("tree"), OC_COST) == COST_HEAD + OC_E0 + "\n" + OC_R,
                          "[own_change: oc_block_snapshot] onto plus the run's R, never c1's S, nothing refused (%r, %r)"
                          % (got, at(r, got.get("tree"), OC_COST)))
                guarded("oc_block_snapshot", oc_block_snapshot)

                def oc_block_branch_only():
                    head = {OC_COST: COST_HEAD + OC_E0 + "\n" + OC_B}
                    onto = {OC_COST: COST_HEAD + OC_E0}
                    r, o, got = oc(tmp, "oc_block_branch_only", head, onto, {},
                                   {OC_COST: COST_HEAD + OC_E0 + "\n" + OC_B + "\n" + OC_R})
                    check(got.get("refused") == [] and at(r, got.get("tree"), OC_COST) == COST_HEAD + OC_E0 + "\n" + OC_R,
                          "[own_change: oc_block_branch_only] a branch-only entry B stays off onto, the run's R lands "
                          "(%r, %r)" % (got, at(r, got.get("tree"), OC_COST)))
                    edited = OC_B.replace("duration_s: 1284", "duration_s: 1300")
                    r, o, got = oc(tmp, "oc_block_branch_only-edited", head, onto, {},
                                   {OC_COST: COST_HEAD + OC_E0 + "\n" + edited + "\n" + OC_R})
                    check(got.get("refused") == oc_refused("edited", OC_COST) and got.get("tree") == oc_onto_tree(r, o),
                          "[own_change: oc_block_branch_only] B edited to B' is refused edited (%r)" % got)
                guarded("oc_block_branch_only", oc_block_branch_only)

                def oc_block_edit_onto():
                    edited = OC_E0.replace("duration_s: 1284", "duration_s: 1300")
                    r, o, got = oc(tmp, "oc_block_edit_onto", {OC_COST: COST_HEAD + OC_E0}, {}, {},
                                   {OC_COST: COST_HEAD + edited + "\n" + OC_R})
                    check(got.get("refused") == oc_refused("edited", OC_COST) and got.get("tree") == oc_onto_tree(r, o),
                          "[own_change: oc_block_edit_onto] an entry onto holds, edited, is refused edited (%r)" % got)
                guarded("oc_block_edit_onto", oc_block_edit_onto)

                def oc_block_new_file():
                    r, o, got = oc(tmp, "oc_block_new_file", {}, {}, {}, {OC_COST: COST_HEAD + OC_R + "\n" + OC_R2})
                    check(got.get("refused") == [] and at(r, got.get("tree"), OC_COST) == COST_HEAD + OC_R + "\n" + OC_R2,
                          "[own_change: oc_block_new_file] onto lacks the file: c2's header, then the entries c2 adds "
                          "(%r, %r)" % (got, at(r, got.get("tree"), OC_COST)))
                    # c2's header with no entry after it is written too: an accepted path the landing then lifts
                    # is never one whose content reached no commit
                    r, o, got = oc(tmp, "oc_block_new_file-header", {}, {}, {}, {OC_COST: COST_HEAD})
                    check(got.get("refused") == [] and got.get("paths") == [OC_COST] and at(r, got.get("tree"), OC_COST) == COST_HEAD,
                          "[own_change: oc_block_new_file] a new file of c2's header alone is written as it is (%r)" % got)
                guarded("oc_block_new_file", oc_block_new_file)

                def oc_block_forms():
                    r, o, got = oc(tmp, "oc_block_forms", {OC_COST: COST_HEAD + OC_E0}, {OC_COST: crlf(COST_HEAD + OC_E0)},
                                   {}, {OC_COST: COST_HEAD + OC_E0 + "\n" + OC_R})
                    check(got.get("refused") == oc_refused("forms", OC_COST) and got.get("tree") == oc_onto_tree(r, o),
                          "[own_change: oc_block_forms] CRLF on onto, LF in c2: refused forms (%r)" % got)
                guarded("oc_block_forms", oc_block_forms)

                # a header the run changed in a file c1 holds: onto's version would not carry it and the lift would
                # discard it, so refused; a header only onto changed is onto's, and the run's entry still lands
                def oc_block_header():
                    other = COST_HEAD.replace("prd: ACME-77", "prd: ACME-78")
                    r, o, got = oc(tmp, "oc_block_header", {OC_COST: COST_HEAD + OC_E0}, {}, {},
                                   {OC_COST: other + OC_E0 + "\n" + OC_R})
                    check(got.get("refused") == oc_refused("edited", OC_COST) and got.get("tree") == oc_onto_tree(r, o),
                          "[own_change: oc_block_header] a header the run changed is refused edited (%r)" % got)
                    r, o, got = oc(tmp, "oc_block_header-onto", {OC_COST: COST_HEAD + OC_E0}, {OC_COST: other + OC_E0}, {},
                                   {OC_COST: COST_HEAD + OC_E0 + "\n" + OC_R})
                    check(got.get("refused") == [] and at(r, got.get("tree"), OC_COST) == other + OC_E0 + "\n" + OC_R,
                          "[own_change: oc_block_header] a header only onto changed stays onto's, the run's entry after it "
                          "(%r, %r)" % (got, at(r, got.get("tree"), OC_COST)))
                guarded("oc_block_header", oc_block_header)

                def oc_lines_forms():
                    r, o, got = oc(tmp, "oc_lines_forms", {R_FU: "- [ ] a\n"}, {R_FU: "- [ ] a\r\n"}, {},
                                   {R_FU: "- [ ] a\n- [ ] n\n"})
                    check(got.get("refused") == oc_refused("forms", R_FU) and got.get("tree") == oc_onto_tree(r, o),
                          "[own_change: oc_lines_forms] follow-ups.md CRLF on onto, LF in c2: refused forms (%r)" % got)
                guarded("oc_lines_forms", oc_lines_forms)

                # onto's version lacking a final line ending is given one before the run's entry or line
                def oc_final_line_ending():
                    r, o, got = oc(tmp, "oc_final_line_ending", {OC_COST: COST_HEAD + OC_E0},
                                   {OC_COST: (COST_HEAD + OC_E0).rstrip("\n")}, {}, {OC_COST: COST_HEAD + OC_E0 + "\n" + OC_R})
                    check(got.get("refused") == [] and at(r, got.get("tree"), OC_COST) == COST_HEAD + OC_E0 + "\n" + OC_R,
                          "[own_change: oc_final_line_ending] a block file: onto's last line completed, an empty line, the "
                          "run's entry (%r, %r)" % (got, at(r, got.get("tree"), OC_COST)))
                    r, o, got = oc(tmp, "oc_final_line_ending-lines", {R_FU: "- [ ] a\n"}, {R_FU: "- [ ] a"}, {},
                                   {R_FU: "- [ ] a\n- [ ] n\n"})
                    check(got.get("refused") == [] and at(r, got.get("tree"), R_FU) == "- [ ] a\n- [ ] n\n",
                          "[own_change: oc_final_line_ending-lines] follow-ups.md: onto's last line completed, then the "
                          "run's line (%r, %r)" % (got, at(r, got.get("tree"), R_FU)))
                guarded("oc_final_line_ending", oc_final_line_ending)

                def oc_untracked_leftover():
                    left = entry("2026-10-28", "/document", "a leftover of an earlier run")
                    mine = entry("2026-10-28", "/document", "the run's own")
                    r, o, got = oc(tmp, "oc_untracked_leftover", {}, {}, {R_DOCS: DOCS_HEAD + left},
                                   {R_DOCS: DOCS_HEAD + left + "\n" + mine})
                    check(got.get("refused") == [] and at(r, got.get("tree"), R_DOCS) == DOCS_HEAD + mine,
                          "[own_change: oc_untracked_leftover] a leftover untracked at the start: only the entries the "
                          "run appended (%r, %r)" % (got, at(r, got.get("tree"), R_DOCS)))
                guarded("oc_untracked_leftover", oc_untracked_leftover)

                # an overwritten shape: c2's version; a deletion only where onto holds c1's blob
                def oc_whole():
                    r, o, got = oc(tmp, "oc_whole", {R_RS: "pos: R0\n"}, {}, {R_RS: "pos: R1\n"}, {R_RS: "pos: R2\n"})
                    check(got.get("refused") == [] and got.get("paths") == [R_RS] and at(r, got.get("tree"), R_RS) == "pos: R2\n",
                          "[own_change: oc_whole] resume.md is c2's version (%r)" % got)
                guarded("oc_whole", oc_whole)

                def oc_delete():
                    held = COST_HEAD + OC_E0
                    for label, onto, want in (("oc_delete", {}, "removed"),
                                              ("oc_delete-another", {R_PEND: held + "\n" + OC_R}, "refused"),
                                              ("oc_delete-absent", {R_PEND: None}, "untouched")):
                        r, o, got = oc(tmp, label, {R_PEND: held}, onto, {}, {R_PEND: None})
                        tree = got.get("tree")
                        if want == "removed":
                            ok = got.get("refused") == [] and got.get("paths") == [R_PEND] and tree and at(r, tree, R_PEND) is None
                        elif want == "refused":
                            ok = got.get("refused") == oc_refused("deleted", R_PEND) and tree == oc_onto_tree(r, o)
                        else:
                            ok = got.get("refused") == [] and got.get("paths") == [R_PEND] and tree == oc_onto_tree(r, o)
                        check(ok, "[own_change: %s] a deletion where onto holds %s: %s (%r)"
                              % (label, {"removed": "c1's blob", "refused": "another", "untouched": "nothing"}[want], want, got))
                guarded("oc_delete", oc_delete)

                # P29: a refusal is per path -- the paths accepted are applied, the rest listed
                def oc_partial():
                    r, o, got = oc(tmp, "oc_partial", {R_FU: "- [ ] a\n- [ ] b\n"}, {R_FU: "- [ ] a\n"}, {},
                                   {R_FU: "- [ ] a\n", FB: SEED})
                    tree = got.get("tree")
                    check(got.get("refused") == oc_refused("dropped", R_FU) and got.get("paths") == [FB]
                          and tree and at(r, tree, FB) == SEED and at(r, tree, R_FU) == "- [ ] a\n",
                          "[own_change: oc_partial] the feedback file lands, follow-ups.md stays onto's and is refused "
                          "(%r)" % got)
                guarded("oc_partial", oc_partial)

                # a register: rebuilt over the result by the handed-over script; without one, or where it fails,
                # every path of that security/<slug>/ refused and none applied, while the rest still is
                def oc_register():
                    stub, failing = os.path.join(tmp, "stub-register.py"), os.path.join(tmp, "failing-register.py")
                    with open(stub, "w", encoding="utf-8") as fh:
                        fh.write(STUB)
                    with open(failing, "w", encoding="utf-8") as fh:
                        fh.write(STUB + "sys.exit(3)  # it wrote both files and printed its numbers, then failed\n")

                    def reg(*paths):
                        js, md, numbers = stub_register(paths)
                        return js, md.replace("# Security register: %s\n" % SLUG, "# Security register: %s\n" % OC_SLUG), numbers
                    a, at_, ax, atx = reg(OC_RA), reg(OC_RA, OC_RT), reg(OC_RA, OC_RX), reg(OC_RA, OC_RT, OC_RX)
                    mine = SEED + "\n" + today("mine, beside the scan")
                    head = {OC_RA: run_record(1, "2026-11-01T08:00:00Z", "s1:v3:aa"), OC_REGJ: a[0], OC_REGM: a[1], FB: SEED}
                    onto = {OC_RT: run_record(2, "2026-11-10T11:00:00Z", "s2:v3:tt"), OC_REGJ: at_[0], OC_REGM: at_[1]}
                    c2 = {OC_RX: run_record(2, "2026-11-10T10:00:00Z", "s2:v3:xx"), OC_REGJ: ax[0], OC_REGM: ax[1], FB: mine}
                    r, o, got = oc(tmp, "oc_register", head, onto, {}, c2, register_rebuild=stub)
                    tree = got.get("tree")
                    check(got.get("refused") == [] and got.get("paths") == sorted([FB, OC_REGJ, OC_REGM, OC_RX])
                          and tree and at(r, tree, OC_RX) == c2[OC_RX] and at(r, tree, OC_RT) == onto[OC_RT]
                          and at(r, tree, OC_REGJ) == atx[0] and at(r, tree, OC_REGM) == atx[1] and at(r, tree, FB) == mine,
                          "[own_change: oc_register] the run's record added, both register files the stub's over the "
                          "result (%r)" % got)
                    check(got.get("numbers") == {"before_remote": {OC_SLUG: at_[2]}, "before_run": {OC_SLUG: ax[2]},
                                                 "after": {OC_SLUG: atx[2]}}
                          and len({json.dumps(n, sort_keys=True) for n in (at_[2], ax[2], atx[2])}) == 3,
                          "[own_change: oc_register] the numbers maps over onto, c2 and the result (%r)" % got.get("numbers"))
                    for label, script, detail in (("oc_register-none", None, "none"),
                                                  ("oc_register-failing", failing, "failed")):
                        r, o, got = oc(tmp, label, head, onto, {}, c2, register_rebuild=script)
                        tree = got.get("tree")
                        check(got.get("refused") == oc_refused("register-rebuild", OC_REGJ, OC_REGM, OC_RX, detail=detail)
                              and got.get("paths") == [FB] and got.get("numbers") == OC_EMPTY
                              and tree and at(r, tree, OC_RX) is None and at(r, tree, OC_REGJ) == at_[0]
                              and at(r, tree, OC_REGM) == at_[1] and at(r, tree, FB) == mine,
                              "[own_change: %s] every security/%s/ path refused register-rebuild (%s), none applied; "
                              "the feedback file still is (%r)" % (label, OC_SLUG, detail, got))
                guarded("oc_register", oc_register)

                # a folder c1 holds and onto lacks entirely: every path the run adds or changes under it is
                # refused, since writing one would bring the folder back on onto; a deletion there writes nothing
                def oc_dirs_gone():
                    x = "specifications/PRD-X-1-x/"
                    added, cost_, fu, rs, old = (x + "dev-workflows/X-1-feedback.md", x + "dev-workflows/cost/5e55a0d1.md",
                                                 x + "follow-ups.md", x + "dev-workflows/resume.md",
                                                 x + "dev-workflows/cost/0ddba11.md")
                    head = {x + "prd.md": "# PRD X\n", cost_: COST_HEAD + OC_E0, fu: "- [ ] a\n", rs: "pos: 0\n",
                            old: COST_HEAD + OC_B}
                    c2 = {added: SEED, cost_: COST_HEAD + OC_E0 + "\n" + OC_R, fu: "- [ ] a\n- [ ] n\n", rs: "pos: 1\n",
                          old: None}
                    r, o, got = oc(tmp, "oc_dirs_gone", head, {p: None for p in head}, {}, c2)
                    check(got.get("refused") == oc_refused("folder-gone", added, cost_, fu, rs) and got.get("paths") == [old]
                          and got.get("tree") == oc_onto_tree(r, o),
                          "[own_change: oc_dirs_gone] a file added, a block file, follow-ups.md and resume.md changed under "
                          "a specification folder onto lacks are each refused folder-gone; a deletion there is accepted "
                          "(%r)" % got)
                guarded("oc_dirs_gone", oc_dirs_gone)

                def oc_nothing():
                    landed = {FB: SEED + "\n" + today("already landed"), R_FU: "- [ ] a\n- [ ] n\n", R_RS: "pos: R2\n"}
                    r, o, got = oc(tmp, "oc_nothing", {FB: SEED, R_FU: "- [ ] a\n", R_RS: "pos: R0\n"}, landed, {}, landed)
                    check(got.get("refused") == [] and got.get("paths") == sorted(landed)
                          and got.get("tree") == oc_onto_tree(r, o),
                          "[own_change: oc_nothing] a change onto already holds leaves onto's tree as it is (%r)" % got)
                guarded("oc_nothing", oc_nothing)

                # a git without merge-tree --merge-base: own_change never calls merge-tree, so the same tree
                def oc_old_git():
                    fake = os.path.join(tmp, "old-git")
                    os.makedirs(fake)
                    with open(os.path.join(fake, "git"), "w") as fh:
                        fh.write('#!/bin/sh\nfor x in "$@"; do\n  if [ "$x" = merge-tree ]; then\n    cat <<\'EOF\'\n'
                                 "usage: git merge-tree [--write-tree] [<options>] <branch1> <branch2>\n\n"
                                 "    --write-tree          do a real merge instead of a trivial merge\n"
                                 "    -X, --strategy-option <option=value>\nEOF\n    exit 129\n  fi\ndone\n"
                                 "exec '%s' \"$@\"\n" % shutil.which("git").replace("'", "'\\''"))
                    os.chmod(os.path.join(fake, "git"), 0o755)
                    path = os.environ.get("PATH", "")
                    os.environ["PATH"] = fake + os.pathsep + path
                    try:
                        shim = replay_ok(tmp)
                    finally:
                        os.environ["PATH"] = path
                    _r, _o, plain = lines_snapshot("oc_old_git-plain")
                    _r, _o, old = lines_snapshot("oc_old_git", path_first=fake)
                    check(shim is False and plain.get("tree") and old == plain,
                          "[own_change: oc_old_git] under a git without merge-tree --merge-base, the same result (%r, %r, %r)"
                          % (shim, old, plain))
                guarded("oc_old_git", oc_old_git)

                # the landing's reflog message: move_branch and ref_transaction take one
                def mb_message():
                    r = Repo(os.path.join(tmp, "mb_message"))
                    subprocess.run(["git", "init", "-q", "-b", "main", r.path], check=True)
                    r.configure()
                    r.write(OC_PRD, "# PRD\n")
                    r.commit_all("base")
                    old = r.git("rev-parse", "HEAD")
                    r.git("branch", "-q", "side")
                    tip = oc_commit(r, old, {R_FU: "- [ ] landed\n"})
                    got = move_branch(r.path, "side", old, tip, False, message="specs-git: landed abc1234")
                    log = r.git("reflog", "-1", "--format=%gs", "refs/heads/side")
                    check(got is None and r.git("rev-parse", "side") == tip and log == "specs-git: landed abc1234",
                          "[own_change: mb_message] move_branch's message is the reflog's (%r, %r)" % (got, log))
                    tip2 = oc_commit(r, tip, {R_FU: "- [ ] landed\n- [ ] again\n"})
                    got = move_branch(r.path, "side", tip, tip2, False)
                    log = r.git("reflog", "-1", "--format=%gs", "refs/heads/side")
                    check(got is None and r.git("rev-parse", "side") == tip2 and log == "session-branch: replayed onto origin/side",
                          "[own_change: mb_message] without one, the replay's text as before (%r, %r)" % (got, log))
                guarded("mb_message", mb_message)
        oc_cases()

        # ---- the replay subcommand (spec §3.1, §3.4, §3.5, §3.8): fetch, replay, locked move, push ----
        REAL_GIT = shutil.which("git")
        TEAM_T, MINE_T = today("team, landed before the run's push"), today("mine, the run's own")
        RUN_MSG = "A-1 Add dev-workflows session artifacts (implement)"
        PRD = "specifications/PRD-A-1-x/prd.md"
        NOTE = "notes/team.md"
        PLUGIN = "prd/A-1-x"
        GERMAN = {"LANG": "de_DE.UTF-8", "LC_ALL": "de_DE.UTF-8", "LANGUAGE": "de"}

        def sh_quote(s):
            return "'" + s.replace("'", "'\\''") + "'"

        def pid_gone(pid, within=5.0):
            """<pid> has exited within <within> seconds: no such process, or only a zombie left."""
            deadline = time.monotonic() + within
            while True:
                try:
                    os.kill(pid, 0)
                except ProcessLookupError:
                    return True
                except PermissionError:
                    pass
                try:
                    with open("/proc/%d/stat" % pid) as fh:
                        if fh.read().rsplit(")", 1)[-1].split()[0] == "Z":
                            return True
                except (OSError, IndexError):
                    pass
                if time.monotonic() >= deadline:
                    return False
                time.sleep(0.05)

        def in_child(fn, seconds=15):
            """fn() in a forked child, which exits with what it returns: that exit code, or None where the
            child hung and was killed after <seconds>."""
            sys.stdout.flush()
            sys.stderr.flush()
            pid = os.fork()
            if pid == 0:
                code = 99
                try:
                    code = fn()
                except BaseException as e:
                    sys.stderr.write("in_child: %s: %s\n" % (type(e).__name__, e))
                finally:
                    os._exit(code & 0xFF if isinstance(code, int) else 98)
            deadline = time.monotonic() + seconds
            while time.monotonic() < deadline:
                done, status = os.waitpid(pid, os.WNOHANG)
                if done:
                    return os.waitstatus_to_exitcode(status)
                time.sleep(0.05)
            os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)
            return None

        def pworld(tmp):
            """rworld's origin (no hook) and two clones, plus a tracked note of the user's own: (a, b,
            the stub rebuild script, origin's path)."""
            a, b, scripts = rworld(tmp, None)
            b.write(NOTE, "team notes\n")
            b.commit_all("notes")
            b.git("push", "-q", "origin", "main")
            a.git("pull", "-q", "--ff-only")
            return a, b, scripts["stub"], os.path.join(tmp, "remote.git")

        def diverge(a, b, team=None, mine=None):
            """b lands <team>'s edit on origin from the branch it stands on; a commits <mine>'s on its
            own, one session-file commit as a run makes it, and does not fetch."""
            (team or (lambda r: r.add(FB, TEAM_T)))(b)
            b.commit_all("team")
            b.git("push", "-q", "origin", "HEAD")
            (mine or (lambda r: r.add(FB, MINE_T)))(a)
            a.git("add", "-A")
            a.git("commit", "-q", "-m", RUN_MSG)

        def on_origin(remote, ref, path):
            p = subprocess.run(["git", "--git-dir", remote, "cat-file", "blob", "%s:%s" % (ref, path)],
                               stdout=subprocess.PIPE, stderr=devnull)
            return p.stdout.decode("utf-8") if p.returncode == 0 else None

        def origin_rev(remote, ref):
            return subprocess.run(["git", "--git-dir", remote, "rev-parse", ref], stdout=subprocess.PIPE,
                                  stderr=devnull).stdout.decode("utf-8").strip()

        def letters(r):
            """path -> its two status letters, the leading space kept."""
            recs = raw(r, "status", "--porcelain", "-z", "--untracked-files=all").decode("utf-8").split("\0")
            return {rec[3:]: rec[:2] for rec in recs if rec}

        def user_state(r, paths):
            """<paths>' status letters, index entries and bytes."""
            held = letters(r)
            return ([held.get(p) for p in paths], r.git("ls-files", "-s", "--", *paths), [r.read(p) for p in paths])

        def replay_cli(r, *args, env=None):
            got = r.run("replay", *args, env=env)
            reason = (got.get("refused") or {}).get("reason")
            check(reason is None or reason in globals().get("REFUSALS", ()),
                  "[move] refused.reason %r is one of the closed set (%r)" % (reason, got))
            return got

        def racing(tmp, b, races):
            """The environment that puts first on PATH a git which, on its n-th push call, first lands
            races[n-1] -- {path: whole content} -- from <b> on origin with the real git: a teammate
            pushing while the run pushes."""
            fake, rdir = os.path.join(tmp, "racing-git"), os.path.join(tmp, "races")
            os.makedirs(fake)
            os.makedirs(rdir)
            for n, files in enumerate(races, 1):
                for rel, body in files.items():
                    full = os.path.join(rdir, str(n), rel)
                    os.makedirs(os.path.dirname(full), exist_ok=True)
                    with open(full, "w", encoding="utf-8", newline="") as fh:
                        fh.write(body)
            q = {"c": sh_quote(os.path.join(rdir, "count")), "d": sh_quote(rdir), "b": sh_quote(b.path),
                 "g": sh_quote(REAL_GIT)}
            with open(os.path.join(fake, "git"), "w") as fh:
                fh.write("#!/bin/sh\n"
                         "for x in \"$@\"; do\n"
                         "  if [ \"$x\" = push ]; then\n"
                         "    n=$(( $(cat %(c)s 2>/dev/null || echo 0) + 1 )); echo $n > %(c)s\n"
                         "    if [ -d %(d)s/$n ]; then\n"
                         "      { cp -R %(d)s/$n/. %(b)s/ && %(g)s -C %(b)s add -A && %(g)s -C %(b)s commit -q -m \"race $n\""
                         " && %(g)s -C %(b)s push -q origin HEAD; } >/dev/null 2>&1\n"
                         "    fi\n"
                         "    break\n"
                         "  fi\n"
                         "done\n"
                         "exec %(g)s \"$@\"\n" % q)
            os.chmod(os.path.join(fake, "git"), 0o755)
            return {"PATH": fake + os.pathsep + os.environ.get("PATH", "")}

        def cannot_replay():
            with tempfile.TemporaryDirectory() as tmp:
                a, b, stub, remote = pworld(tmp)
                diverge(a, b)
                old = a.git("rev-parse", "main")
                fake = os.path.join(tmp, "old-git")
                os.makedirs(fake)
                with open(os.path.join(fake, "git"), "w") as fh:
                    fh.write('#!/bin/sh\nfor x in "$@"; do\n  if [ "$x" = merge-tree ]; then\n    cat <<\'EOF\'\n'
                             "usage: git merge-tree [--write-tree] [<options>] <branch1> <branch2>\n\n"
                             "    --write-tree          do a real merge instead of a trivial merge\n"
                             "    -X, --strategy-option <option=value>\nEOF\n    exit 129\n  fi\ndone\n"
                             "exec %s \"$@\"\n" % sh_quote(REAL_GIT))
                os.chmod(os.path.join(fake, "git"), 0o755)
                runs = [("a git without merge-tree --merge-base", {"PATH": fake + os.pathsep + os.environ.get("PATH", "")})]
                if not can_replay:
                    runs.append(("this git, older than 2.40", None))
                for what, env in runs:
                    got = replay_cli(a, "--branch", "main", env=env)
                    check(got.get("refused") == {"reason": "cannot-replay", "path": None} and got.get("moved") is False
                          and a.git("rev-parse", "main") == old,
                          "[move] %s refuses cannot-replay, moving nothing (%r)" % (what, got))
        guarded("cannot-replay", cannot_replay)

        # spec §4: the push rejected row's remedy never stashes. Under rebase.autoStash=true, beside a dirty
        # tracked file and a clone diverged from origin, git pull --rebase --no-autostash refuses up front:
        # non-zero, HEAD, index and bytes as they were, no stash entry. Without --no-autostash the same
        # pull stashes and rebases -- the control, which shows the setting is in force on this git
        def no_autostash():
            with tempfile.TemporaryDirectory() as tmp:
                remote, a, b = world(tmp)
                b.add(FB, today("team, before the user's pull"))
                b.commit_all("team")
                b.git("push", "-q", "origin", "main", env={"ALLOW_MAIN": "1"})
                a.write("specifications/PRD-A-1-x/follow-ups.md", "- [ ] mine\n")  # rebases cleanly: the control
                a.commit_all("A-1 Add dev-workflows session artifacts (implement)")
                a.git("config", "rebase.autoStash", "true")
                prd = "specifications/PRD-A-1-x/prd.md"
                a.write(prd, "# PRD, the user's own edit\n")
                before = (a.state(), a.read(prd), a.read(FB))
                r = subprocess.run(["git", "-C", a.path, "pull", "--rebase", "--no-autostash", "origin", "main"],
                                   stdout=devnull, stderr=devnull)
                stashes = a.git("stash", "list")
                check(r.returncode != 0 and (a.state(), a.read(prd), a.read(FB)) == before and stashes == "",
                      "[remedy] pull --rebase --no-autostash under rebase.autoStash=true refuses, touching nothing, "
                      "leaving no stash (%r, %r)" % (r.returncode, stashes))
                head = a.git("rev-parse", "HEAD")
                r = subprocess.run(["git", "-C", a.path, "pull", "--rebase", "origin", "main"], stdout=devnull,
                                   stderr=devnull)
                check(r.returncode == 0 and a.git("rev-parse", "HEAD") != head
                      and a.read(prd) == "# PRD, the user's own edit\n",
                      "[remedy] the control: without --no-autostash the same pull autostashes and rebases (%r)"
                      % r.returncode)
        guarded("the remedy never stashes", no_autostash)

        def move_cases():
            with tempfile.TemporaryDirectory() as tmp:
                def where(name):
                    os.makedirs(os.path.join(tmp, name))
                    return os.path.join(tmp, name)

                # s1's dirty set in the run's clone: replayed, moved, pushed; every user file as it was
                def dirty_set():
                    a, b, stub, remote = pworld(where("dirty-set"))
                    diverge(a, b)
                    b.git("tag", "team-release")  # a tag on the fetched history: --no-tags keeps it out
                    b.git("push", "-q", "origin", "team-release")
                    design = "specifications/PRD-A-1-x/design-notes.md"
                    users = [NOTE, "notes/scratch.txt", PRD, "notes/staged-new.md", design]
                    a.write(NOTE, "user edit, unstaged\n", append=True)
                    a.write("notes/scratch.txt", "scratch\n")
                    a.write(PRD, "user edit, staged\n", append=True)
                    a.git("add", PRD)
                    a.write(PRD, "unstaged on top\n", append=True)
                    a.write("notes/staged-new.md", "new staged\n")
                    a.git("add", "notes/staged-new.md")
                    a.write(design, "new staged\n")
                    a.git("add", design)
                    a.write(design, "unstaged on top\n", append=True)
                    before = user_state(a, users)
                    got = replay_cli(a, "--branch", "main")
                    tip = got.get("tip")
                    check(got.get("moved") is True and got.get("pushed") is True and got.get("attempts") == 1
                          and got.get("refused") is None and len(got.get("replayed", [])) == 1 and got.get("dropped") == []
                          and got.get("moves") == [] and got.get("upstream_error") is None
                          and (got.get("porcelain") or "").startswith(" \t%s:refs/heads/main\t" % tip)
                          and tip == a.git("rev-parse", "main") == origin_rev(remote, "main"),
                          "[move: dirty set] replayed, moved and pushed in one attempt (%r)" % got)
                    check(user_state(a, users) == before
                          and letters(a) == {NOTE: " M", "notes/scratch.txt": "??", PRD: "MM", "notes/staged-new.md": "A ",
                                             design: "AM"},
                          "[move: dirty set] every user file keeps its status letters, index entry and bytes (%r)" % letters(a))
                    both = SEED + "\n" + TEAM_T + "\n" + MINE_T
                    check(on_origin(remote, "main", FB) == both and a.read(FB) == both,
                          "[move: dirty set] origin and the checkout hold both sides' entries, once each (%r)"
                          % on_origin(remote, "main", FB))
                    check(a.git("tag", "-l") == "", "[move: dirty set] the fetch takes no tag (--no-tags): %r"
                          % a.git("tag", "-l"))
                guarded("dirty set", dirty_set)

                # a dirty file, an untracked one and an ignored one where the tip writes: refused before
                # anything moves, the paths named from status and diff-tree, never from git's text, whatever
                # the locale. read-tree -m -u itself overwrites an ignored file (git 2.43, measured): this
                # check is the only guard there
                def would_overwrite():
                    a, b, stub, remote = pworld(where("would-overwrite"))
                    log = "notes/build.log"

                    def team(r):
                        r.add(FB, TEAM_T)
                        r.write(PRD, "# PRD, the teammate's\n")
                        r.write("notes/new.md", "the teammate's\n")
                        r.write(log, "the teammate's log\n")
                    diverge(a, b, team)
                    a.write(PRD, "# PRD, mine, unstaged\n")
                    a.write("notes/new.md", "mine, untracked\n")
                    def message(env):
                        return subprocess.run(["git", "-C", a.path, "rev-parse", "--verify", "no-such-ref"], stdout=devnull,
                                              stderr=subprocess.PIPE, env=dict(os.environ, **(env or {}))).stderr
                    german = ("de_DE, git's messages in German" if message(GERMAN) != message(None) else
                              "de_DE, no German messages on this host: it holds by construction")
                    before = (a.state(), a.git("rev-parse", "main"), a.read(PRD), a.read("notes/new.md"), a.read(FB))
                    for label, env in (("C", None), (german, GERMAN)):
                        got = replay_cli(a, "--branch", "main", env=env)
                        after = (a.state(), a.git("rev-parse", "main"), a.read(PRD), a.read("notes/new.md"), a.read(FB))
                        check(got.get("moved") is False and got.get("pushed") is False and got.get("tip") is None
                              and got.get("refused") == {"reason": "would-overwrite", "path": "notes/new.md",
                                                         "paths": ["notes/new.md", PRD]} and after == before,
                              "[move: would-overwrite, %s] refused naming both paths, HEAD, index and bytes as they were (%r)"
                              % (label, got))
                    # the ignored file alone: what read-tree would have replaced silently
                    a.git("checkout", "-q", "--", PRD)
                    os.remove(os.path.join(a.path, "notes/new.md"))
                    with open(os.path.join(a.path, a.git("rev-parse", "--git-path", "info/exclude")), "a") as fh:
                        fh.write(log + "\n")
                    a.write(log, "mine, ignored\n")
                    before = (a.state(), a.git("rev-parse", "main"), a.read(log))
                    got = replay_cli(a, "--branch", "main")
                    check(got.get("moved") is False and got.get("refused") == {"reason": "would-overwrite", "path": log,
                                                                               "paths": [log]}
                          and (a.state(), a.git("rev-parse", "main"), a.read(log)) == before,
                          "[move: would-overwrite, an ignored file] refused naming it, its bytes and HEAD as they were (%r)"
                          % got)
                guarded("would-overwrite", would_overwrite)

                # a file rewritten with the same bytes is stat-dirty: the refresh lets read-tree through.
                # GIT_OPTIONAL_LOCKS=0 (some editors set it) keeps git status from writing a refreshed
                # index of its own, so the refresh is what is tested
                def same_bytes():
                    a, b, stub, remote = pworld(where("same-bytes"))

                    def team(r):
                        r.add(FB, TEAM_T)
                        r.write(PRD, "# PRD, the teammate's\n")
                    diverge(a, b, team)
                    a.write(PRD, a.read(PRD))
                    st = os.stat(os.path.join(a.path, PRD))
                    os.utime(os.path.join(a.path, PRD), (st.st_atime + 100, st.st_mtime + 100))
                    got = replay_cli(a, "--branch", "main", env={"GIT_OPTIONAL_LOCKS": "0"})
                    check(got.get("moved") is True and got.get("pushed") is True and a.read(PRD) == "# PRD, the teammate's\n"
                          and letters(a) == {},
                          "[move: same bytes] a same-bytes rewrite of a file the tip changes moves after the refresh (%r)" % got)
                guarded("same bytes", same_bytes)

                # the locks a driver killed outright leaves (spec §3.4), and a marker, in the checkout the
                # branch stands on: each refused, its path given relative to the checkout's top level
                def stale_locks():
                    a, b, stub, remote = pworld(where("stale-locks"))
                    diverge(a, b)
                    old = a.git("rev-parse", "main")
                    for name, reason in (("HEAD.lock", "locked"), ("refs/heads/main.lock", "locked"),
                                         ("MERGE_HEAD", "in-progress")):
                        shown = a.git("rev-parse", "--git-path", name)
                        with open(os.path.join(a.path, shown), "w") as fh:
                            fh.write(old + "\n" if name == "MERGE_HEAD" else "")
                        before = a.state()
                        got = replay_cli(a, "--branch", "main")
                        os.remove(os.path.join(a.path, shown))
                        check(shown == ".git/" + name and got.get("refused") == {"reason": reason, "path": shown}
                              and got.get("moved") is False and a.state() == before and a.git("rev-parse", "main") == old,
                              "[move: a stale %s] refused %s, naming %s, nothing moved (%r)" % (name, reason, shown, got))
                    got = replay_cli(a, "--branch", "main")
                    check(got.get("moved") is True and got.get("pushed") is True,
                          "[move: stale locks] once they are gone, the replay goes through (%r)" % got)
                guarded("stale locks", stale_locks)

                # a commit landing between the replay and the move fails prepare: nothing touched
                def concurrent():
                    a, b, stub, remote = pworld(where("concurrent"))
                    diverge(a, b)
                    a.git("fetch", "-q", "origin")
                    old, onto = a.git("rev-parse", "main"), a.git("rev-parse", "origin/main")
                    commits, bad = push_scope(a.path, old, onto)
                    res = replay_commits(a.path, onto, commits, None)
                    a.write(R_FU, "- [ ] another session's task\n", append=True)
                    a.git("commit", "-q", "-m", RUN_MSG + " (another session)", "--", R_FU)
                    before = frozen(a)
                    got = move_branch(a.path, "main", old, res.get("tip"), True)
                    locks = [p for p in ("HEAD.lock", "refs/heads/main.lock", "index.lock")
                             if os.path.exists(os.path.join(a.path, ".git", p))]
                    check(bad is None and commits == [old] and res.get("tip") and got == {"reason": "branch-moved", "path": None}
                          and frozen(a) == before and locks == [],
                          "[move: concurrent commit] prepare fails, nothing touched, no lock left (%r, %r)" % (got, locks))
                guarded("concurrent commit", concurrent)

                # the checkout switched while the run replays (another session's preflight or handoff): the
                # move never carries main's change into the checkout another branch now stands on
                def switch_world(label, plugin_diverged=False):
                    """pworld, with main diverged and PLUGIN on origin and local (no upstream); with
                    <plugin_diverged>, PLUGIN diverged too and main left alone."""
                    a, b, stub, remote = pworld(where(label))
                    b.git("switch", "-q", "-c", PLUGIN)
                    b.git("push", "-q", "origin", PLUGIN)
                    a.git("fetch", "-q", "origin")
                    a.git("branch", "-q", "--no-track", PLUGIN, "origin/" + PLUGIN)
                    if plugin_diverged:
                        a.git("switch", "-q", PLUGIN)
                        a.add(FB, MINE_T)
                        a.git("commit", "-q", "-am", RUN_MSG)
                        a.git("switch", "-q", "main")
                        b.add(FB, TEAM_T)
                        b.commit_all("team")
                        b.git("push", "-q", "origin", PLUGIN)
                    else:
                        b.git("switch", "-q", "main")
                        diverge(a, b)
                    return a, b, remote

                def switching_git(label, trigger, command):
                    """A git first on PATH that, the first time its arguments hold <trigger>, runs the real
                    git with <command> (a list) first."""
                    fake, fired = where(label + "-git"), os.path.join(tmp, label + "-fired")
                    with open(os.path.join(fake, "git"), "w") as fh:
                        fh.write('#!/bin/sh\ncase "$*" in *%(t)s*)\n  if [ ! -e %(f)s ]; then : > %(f)s; %(g)s %(c)s '
                                 '>/dev/null 2>&1; fi;;\nesac\nexec %(g)s "$@"\n'
                                 % {"t": sh_quote(trigger), "f": sh_quote(fired), "g": sh_quote(REAL_GIT),
                                    "c": " ".join(sh_quote(x) for x in command)})
                    os.chmod(os.path.join(fake, "git"), 0o755)
                    return fake, fired

                # move_branch with a here the checkout has since left, switched or detached: refused before
                # anything moves -- and, with here true again, the here-path still moves
                def stale_here():
                    for label, switch in (("stale-here-switched", ("switch", "-q", PLUGIN)),
                                          ("stale-here-detached", ("switch", "-q", "--detach"))):
                        a, b, remote = switch_world(label)
                        a.git("fetch", "-q", "origin")
                        old, onto = a.git("rev-parse", "main"), a.git("rev-parse", "origin/main")
                        commits, bad = push_scope(a.path, old, onto)
                        res = replay_commits(a.path, onto, commits, None)
                        a.git(*switch)
                        before = (frozen(a), a.git("symbolic-ref", "-q", "HEAD", check=False), a.read(FB))
                        got = move_branch(a.path, "main", old, res.get("tip"), True)
                        check(got == {"reason": "checkout-moved", "path": None}
                              and (frozen(a), a.git("symbolic-ref", "-q", "HEAD", check=False), a.read(FB)) == before
                              and a.git("rev-parse", "main") == old,
                              "[move: %s] a here the checkout left refuses checkout-moved, HEAD, index and bytes as "
                              "they were (%r, %r)" % (label, got, letters(a)))
                        a.git("switch", "-q", "main")
                        got = move_branch(a.path, "main", old, res.get("tip"), True)
                        check(got is None and a.git("rev-parse", "HEAD") == a.git("rev-parse", "main") == res.get("tip")
                              and letters(a) == {} and a.read(FB) == at(a, res.get("tip"), FB),
                              "[move: %s] back on main, the here-path moves (%r, %r)" % (label, got, letters(a)))
                guarded("a here the checkout left", stale_here)

                # …and the first look comes before the overwrite check, so a checkout switched to another branch
                # and dirty where the move would write is refused for what happened, never as would-overwrite
                def stale_here_dirty():
                    a, b, remote = switch_world("stale-here-dirty")
                    a.git("fetch", "-q", "origin")
                    old, onto = a.git("rev-parse", "main"), a.git("rev-parse", "origin/main")
                    commits, bad = push_scope(a.path, old, onto)
                    res = replay_commits(a.path, onto, commits, None)
                    a.git("switch", "-q", PLUGIN)
                    a.add(FB, today("mine, on the plugin branch, uncommitted"))
                    before = (frozen(a), a.read(FB))
                    got = move_branch(a.path, "main", old, res.get("tip"), True)
                    check(got == {"reason": "checkout-moved", "path": None} and (frozen(a), a.read(FB)) == before,
                          "[move: a here the checkout left, dirty there] checkout-moved, not would-overwrite (%r)" % got)
                guarded("a here the checkout left, dirty there", stale_here_dirty)

                # the checkout switched after move_branch's first look but before prepare: the check under
                # the lock prepare holds catches it, abort, nothing moved
                def switched_before_prepare():
                    a, b, remote = switch_world("switched-before-prepare")
                    a.git("fetch", "-q", "origin")
                    old, onto = a.git("rev-parse", "main"), a.git("rev-parse", "origin/main")
                    commits, bad = push_scope(a.path, old, onto)
                    res = replay_commits(a.path, onto, commits, None)
                    fake, fired = switching_git("switched-before-prepare", "update-ref --stdin",
                                                ["-C", a.path, "switch", "-q", PLUGIN])
                    path = os.environ.get("PATH", "")
                    os.environ["PATH"] = fake + os.pathsep + path
                    try:
                        got = move_branch(a.path, "main", old, res.get("tip"), True)
                    finally:
                        os.environ["PATH"] = path
                    locks = [p for p in ("HEAD.lock", "refs/heads/main.lock", "index.lock")
                             if os.path.exists(os.path.join(a.path, ".git", p))]
                    check(os.path.exists(fired) and got == {"reason": "checkout-moved", "path": None}
                          and a.git("symbolic-ref", "-q", "HEAD") == "refs/heads/" + PLUGIN and letters(a) == {}
                          and a.read(FB) == SEED and a.git("rev-parse", "main") == old and locks == [],
                          "[move: switched before prepare] the check under the lock refuses checkout-moved, nothing "
                          "moved, no lock left (%r, %r, %r)" % (got, letters(a), locks))
                guarded("switched before prepare", switched_before_prepare)

                # the switch lands during the replay itself: replay looks again just before the move, so a
                # branch the checkout left is moved by update-ref alone and pushed, the checkout untouched
                def left_during_replay():
                    for label, command, head, fb in (
                            ("left-during-replay-switched", ["switch", "-q", PLUGIN], "refs/heads/" + PLUGIN, SEED),
                            ("left-during-replay-detached", ["switch", "-q", "--detach"], "",
                             SEED + "\n" + MINE_T)):
                        a, b, remote = switch_world(label)
                        old = a.git("rev-parse", "main")
                        fake, fired = switching_git(label, "merge-tree --write-tree", ["-C", a.path] + command)
                        got = replay_cli(a, "--branch", "main",
                                         env={"PATH": fake + os.pathsep + os.environ.get("PATH", "")})
                        check(os.path.exists(fired) and got.get("moved") is True and got.get("pushed") is True
                              and got.get("tip") == a.git("rev-parse", "main") == origin_rev(remote, "main")
                              and a.git("symbolic-ref", "-q", "HEAD", check=False) == head
                              and (head or a.git("rev-parse", "HEAD") == old)
                              and letters(a) == {} and a.read(FB) == fb,
                              "[move: %s] main moved by update-ref alone and pushed, the checkout as the switch left it "
                              "(%r, %r)" % (label, got, letters(a)))
                guarded("the checkout left during the replay", left_during_replay)

                # the not-here path: a switch onto the branch after move_branch's own look is caught under the
                # prepared transaction, abort, nothing moved
                def switched_onto():
                    a, b, remote = switch_world("switched-onto", plugin_diverged=True)
                    old = a.git("rev-parse", PLUGIN)
                    fake, fired = switching_git("switched-onto", "update-ref --stdin", ["-C", a.path, "switch", "-q", PLUGIN])
                    got = replay_cli(a, "--branch", PLUGIN, env={"PATH": fake + os.pathsep + os.environ.get("PATH", "")})
                    check(os.path.exists(fired) and got.get("refused") == {"reason": "checkout-moved", "path": None}
                          and got.get("moved") is False and a.git("rev-parse", PLUGIN) == old
                          and a.git("symbolic-ref", "-q", "HEAD") == "refs/heads/" + PLUGIN and letters(a) == {}
                          and a.read(FB) == SEED + "\n" + MINE_T,
                          "[move: switched onto the branch] refused checkout-moved under the prepared transaction, "
                          "nothing moved (%r, %r)" % (got, letters(a)))
                guarded("switched onto the branch", switched_onto)

                # a plugin branch the checkout does not stand on, checked out nowhere: update-ref alone; the
                # upstream a push from a commit id does not set, set after it
                def plugin_branch():
                    a, b, stub, remote = pworld(where("plugin-branch"))
                    b.git("switch", "-q", "-c", PLUGIN)
                    b.git("push", "-q", "origin", PLUGIN)
                    a.git("fetch", "-q", "origin")
                    a.git("branch", "-q", "--no-track", PLUGIN, "origin/" + PLUGIN)
                    a.git("switch", "-q", PLUGIN)
                    a.add(FB, MINE_T)
                    a.git("commit", "-q", "-am", RUN_MSG)
                    a.git("switch", "-q", "main")
                    b.add(FB, TEAM_T)
                    b.commit_all("team")
                    b.git("push", "-q", "origin", PLUGIN)
                    before = a.state()
                    # a stale lock on the branch (a driver killed outright leaves one): locked, not branch-moved
                    stale = a.git("rev-parse", "--git-path", "refs/heads/%s.lock" % PLUGIN)
                    old = a.git("rev-parse", PLUGIN)
                    open(os.path.join(a.path, stale), "w").close()
                    got = replay_cli(a, "--branch", PLUGIN)
                    os.remove(os.path.join(a.path, stale))
                    check(got.get("refused") == {"reason": "locked", "path": stale} and got.get("moved") is False
                          and a.git("rev-parse", PLUGIN) == old,
                          "[move: plugin branch] a stale %s refuses locked, naming it (%r)" % (stale, got))
                    got = replay_cli(a, "--branch", PLUGIN, "--set-upstream")
                    check(got.get("moved") is True and got.get("pushed") is True and got.get("attempts") == 1
                          and got.get("tip") == a.git("rev-parse", PLUGIN) == origin_rev(remote, PLUGIN)
                          and got.get("upstream_error") is None and a.state() == before
                          and on_origin(remote, PLUGIN, FB) == SEED + "\n" + TEAM_T + "\n" + MINE_T,
                          "[move: plugin branch] moved by update-ref and pushed, the checkout untouched (%r)" % got)
                    check(a.git("rev-parse", "--abbrev-ref", PLUGIN + "@{u}", check=False) == "origin/" + PLUGIN,
                          "[move: plugin branch] --set-upstream sets origin/%s after the push" % PLUGIN)
                guarded("plugin branch", plugin_branch)

                # condition 7, and Review Focus 9: a branch another worktree holds is refused, naming it;
                # from that linked worktree, its own in-progress and lock files are the ones that count
                def linked_worktree():
                    a, b, stub, remote = pworld(where("worktree"))
                    b.git("switch", "-q", "-c", PLUGIN)
                    b.git("push", "-q", "origin", PLUGIN)
                    a.git("fetch", "-q", "origin")
                    w = Repo(os.path.join(tmp, "worktree-w"))
                    a.git("worktree", "add", "-q", "-b", PLUGIN, w.path, "origin/" + PLUGIN)
                    w.add(FB, MINE_T)
                    w.git("commit", "-q", "-am", RUN_MSG)
                    b.add(FB, TEAM_T)
                    b.commit_all("team")
                    b.git("push", "-q", "origin", PLUGIN)
                    old = a.git("rev-parse", PLUGIN)
                    got = replay_cli(a, "--branch", PLUGIN)
                    path = (got.get("refused") or {}).get("path") or ""
                    check(got.get("moved") is False and (got.get("refused") or {}).get("reason") == "checked-out"
                          and os.path.realpath(path) == os.path.realpath(w.path) and a.git("rev-parse", PLUGIN) == old,
                          "[move: checked out elsewhere] refused, naming that worktree (%r)" % got)

                    def git_path(r, name):
                        return os.path.join(r.path, r.git("rev-parse", "--git-path", name))
                    marker = git_path(w, "MERGE_HEAD")
                    with open(marker, "w") as fh:
                        fh.write(old + "\n")
                    got = replay_cli(w, "--branch", PLUGIN)
                    os.remove(marker)
                    check(got.get("refused") == {"reason": "in-progress", "path": marker} and got.get("moved") is False,
                          "[move: linked worktree] its own MERGE_HEAD refuses in-progress (%r)" % got)
                    lock = git_path(w, "index.lock")
                    open(lock, "w").close()
                    got = replay_cli(w, "--branch", PLUGIN)
                    os.remove(lock)
                    check(got.get("refused") == {"reason": "locked", "path": lock} and got.get("moved") is False,
                          "[move: linked worktree] its own index.lock refuses locked (%r)" % got)
                    other = git_path(a, "index.lock")  # the main worktree's: not this checkout's index
                    open(other, "w").close()
                    got = replay_cli(w, "--branch", PLUGIN)
                    held = os.path.exists(other)
                    os.remove(other)
                    both = SEED + "\n" + TEAM_T + "\n" + MINE_T
                    check(got.get("moved") is True and got.get("pushed") is True and held
                          and w.git("rev-parse", "HEAD") == got.get("tip") == origin_rev(remote, PLUGIN)
                          and w.read(FB) == both and letters(w) == {},
                          "[move: linked worktree] moved in that worktree and pushed, another worktree's lock aside (%r)" % got)
                guarded("linked worktree", linked_worktree)

                # an empty list: a branch strictly behind is moved onto origin's, nothing pushed; and a
                # list whose every commit origin already holds, the same
                def behind():
                    a, b, stub, remote = pworld(where("behind"))
                    b.add(FB, TEAM_T)
                    b.commit_all("team")
                    b.git("push", "-q", "origin", "main")
                    a.write("notes/scratch.txt", "scratch\n")
                    got = replay_cli(a, "--branch", "main")
                    check(got.get("moved") is True and got.get("pushed") is False and got.get("replayed") == []
                          and got.get("dropped") == [] and got.get("refused") is None and got.get("porcelain") is None
                          and got.get("tip") == a.git("rev-parse", "main") == origin_rev(remote, "main")
                          and a.read(FB) == SEED + "\n" + TEAM_T and letters(a) == {"notes/scratch.txt": "??"},
                          "[move: empty list] a branch strictly behind is moved onto origin's, not pushed (%r)" % got)
                guarded("empty list", behind)

                def all_dropped():
                    SAME = today("the same entry, appended on both sides")
                    a, b, stub, remote = pworld(where("all-dropped"))
                    diverge(a, b, lambda r: r.add(FB, SAME), lambda r: r.add(FB, SAME))
                    got = replay_cli(a, "--branch", "main")
                    check(got.get("moved") is True and got.get("pushed") is False and got.get("replayed") == []
                          and len(got.get("dropped", [])) == 1 and got.get("porcelain") is None
                          and got.get("tip") == a.git("rev-parse", "main") == origin_rev(remote, "main"),
                          "[move: every commit dropped] moved onto origin's, not pushed (%r)" % got)
                guarded("every commit dropped", all_dropped)

                # condition 6: a commit of the user's own among the local ones, or a root commit, refuses
                # with its sha, before replay_commits (which raises on a root commit) is reached
                def scope():
                    a, b, stub, remote = pworld(where("push-scope"))
                    diverge(a, b)
                    a.write(PRD, "# PRD, the user's own commit\n")
                    a.git("commit", "-q", "-am", "the user's own")
                    own = a.git("rev-parse", "HEAD")
                    got = replay_cli(a, "--branch", "main")
                    check(got.get("refused") == {"reason": "push-scope", "path": own} and got.get("moved") is False
                          and a.git("rev-parse", "main") == own,
                          "[move: push-scope] a non-session commit refuses with its sha, nothing moved (%r)" % got)
                    b.git("push", "-q", "origin", "main:refs/heads/prd/orphan")
                    env = {"GIT_INDEX_FILE": os.path.join(tmp, "orphan-index")}
                    a.git("read-tree", "--empty", env=env)
                    a.git("update-index", "--add", "--cacheinfo", "100644,%s,%s" % (a.git("rev-parse", "HEAD:" + FB), FB), env=env)
                    root = a.git("commit-tree", a.git("write-tree", env=env), "-m", RUN_MSG)
                    a.git("branch", "prd/orphan", root)
                    got = replay_cli(a, "--branch", "prd/orphan")
                    check(got.get("refused") == {"reason": "push-scope", "path": root} and got.get("moved") is False
                          and a.git("rev-parse", "prd/orphan") == root,
                          "[move: push-scope] a root commit refuses with its sha (%r)" % got)
                    # a branch origin does not have: the fetch fails, nothing moves
                    a.git("branch", "prd/local-only", own)
                    got = replay_cli(a, "--branch", "prd/local-only")
                    check(got.get("refused") == {"reason": "fetch-failed", "path": None} and got.get("moved") is False
                          and got.get("attempts") == 1, "[move: fetch failed] refused, nothing moved (%r)" % got)
                    # an unmerged index with no marker (a stash pop stopped on a conflict) is in progress
                    base = a.git("rev-parse", "HEAD:" + NOTE)
                    subprocess.run(["git", "-C", a.path, "update-index", "--index-info"], check=True,
                                   input=("0 %s\t%s\n" % (ZERO, NOTE) + "".join("100644 %s %d\t%s\n" % (base, n, NOTE)
                                                                               for n in (1, 2, 3))).encode())
                    got = replay_cli(a, "--branch", "main")
                    a.git("reset", "-q", "--", NOTE)
                    check(got.get("refused") == {"reason": "in-progress", "path": NOTE} and got.get("moved") is False,
                          "[move: unmerged index] refused in-progress, naming the path (%r)" % got)
                guarded("push-scope", scope)

                # the push race (spec §3.4 step 4): a teammate pushing during the run's push
                def races(label, n):
                    a, b, stub, remote = pworld(where(label))
                    diverge(a, b)
                    fb, trees = SEED + "\n" + TEAM_T, []
                    for i in range(n):
                        fb += "\n" + today("race %d, a teammate's push" % (i + 1))
                        trees.append({FB: fb})
                    return a, remote, replay_cli(a, "--branch", "main", env=racing(where(label + "-git"), b, trees)), fb

                def race_twice():
                    a, remote, got, fb = races("race-twice", 2)
                    check(got.get("attempts") == 3 and got.get("moved") is True and got.get("pushed") is True
                          and got.get("tip") == a.git("rev-parse", "main") == origin_rev(remote, "main")
                          and on_origin(remote, "main", FB) == fb + "\n" + MINE_T and a.read(FB) == fb + "\n" + MINE_T,
                          "[move: two races] settled on the third attempt, each entry once (%r)" % got)
                guarded("two races", race_twice)

                def race_thrice():
                    a, remote, got, fb = races("race-thrice", 3)
                    tip = got.get("tip")
                    check(got.get("attempts") == 3 and got.get("moved") is True and got.get("pushed") is False
                          and "\t[rejected]" in (got.get("porcelain") or "") and got.get("refused") is None
                          and tip == a.git("rev-parse", "main") and on_origin(remote, "main", FB) == fb
                          and a.read(FB) == at(a, tip, FB),
                          "[move: three races] the branch stands moved on the last replay, not pushed (%r)" % got)
                guarded("three races", race_thrice)

                # a race in which the teammate pushed the very change the run's replay made: the first
                # attempt's push is rejected, the second finds nothing left to push, and porcelain is the
                # second attempt's -- None -- never the first's "[rejected]"
                def race_then_nothing():
                    a, b, stub, remote = pworld(where("race-then-nothing"))
                    diverge(a, b)
                    same = SEED + "\n" + TEAM_T + "\n" + MINE_T
                    got = replay_cli(a, "--branch", "main",
                                     env=racing(where("race-then-nothing-git"), b, [{FB: same}]))
                    check(got.get("attempts") == 2 and got.get("moved") is True and got.get("pushed") is False
                          and got.get("replayed") == [] and len(got.get("dropped", [])) == 1
                          and got.get("porcelain") is None and got.get("refused") is None
                          and got.get("tip") == a.git("rev-parse", "main") == origin_rev(remote, "main")
                          and a.read(FB) == same == on_origin(remote, "main", FB),
                          "[move: a race, then nothing left] stands on origin's, porcelain the last attempt's (%r)"
                          % got)
                guarded("a race, then nothing left", race_then_nothing)

                # Review Focus 7: a refusal by origin itself is no race: one attempt, the line returned
                def remote_rejected():
                    remote, a, b = world(where("remote-rejected"))
                    b.add(FB, TEAM_T)
                    b.commit_all("team")
                    b.git("push", "-q", "origin", "main", env={"ALLOW_MAIN": "1"})
                    a.add(FB, MINE_T)
                    a.git("commit", "-q", "-am", RUN_MSG)
                    got = replay_cli(a, "--branch", "main")
                    check(got.get("attempts") == 1 and got.get("moved") is True and got.get("pushed") is False
                          and "\t[remote rejected]" in (got.get("porcelain") or "") and got.get("refused") is None
                          and got.get("tip") == a.git("rev-parse", "main"),
                          "[move: remote rejected] one attempt, no loop, the porcelain line returned (%r)" % got)
                guarded("remote rejected", remote_rejected)

                # a later attempt's replay refused after the first moved: moved, not pushed
                def later_refused():
                    a, b, stub, remote = pworld(where("later-refused"))
                    diverge(a, b)
                    old = a.git("rev-parse", "main")
                    edited = SEED.replace("**Friction:** e0 first", "**Friction:** e0 first, edited by hand")
                    got = replay_cli(a, "--branch", "main",
                                     env=racing(where("later-refused-git"), b, [{FB: edited + "\n" + TEAM_T}]))
                    check(got.get("attempts") == 2 and got.get("moved") is True and got.get("pushed") is False
                          and got.get("refused") == {"reason": "conflict", "path": FB} and len(got.get("replayed", [])) == 1
                          and got.get("tip") == a.git("rev-parse", "main") != old,
                          "[move: a later attempt refused] moved on the first, not pushed (%r)" % got)
                guarded("a later attempt refused", later_refused)

                # exit 2 after a move: the partial result on stdout, then the one "not run" line
                def partial():
                    a, b, stub, remote = pworld(where("partial"))
                    diverge(a, b)
                    counter, signer = os.path.join(tmp, "signer-count"), os.path.join(tmp, "signer")
                    with open(signer, "w") as fh:
                        fh.write("#!/bin/sh\nn=$(( $(cat %(c)s 2>/dev/null || echo 0) + 1 )); echo $n > %(c)s\n"
                                 "cat >/dev/null\n[ $n -ge 2 ] && exit 1\n"
                                 "printf '\\n[GNUPG:] SIG_CREATED D 1 8 00 1 X\\n' >&2\n"
                                 "printf -- '-----BEGIN PGP SIGNATURE-----\\n\\nstub\\n-----END PGP SIGNATURE-----\\n'\n"
                                 % {"c": sh_quote(counter)})
                    os.chmod(signer, 0o755)
                    a.git("config", "commit.gpgSign", "true")
                    a.git("config", "gpg.program", signer)
                    race = racing(where("partial-git"), b, [{FB: SEED + "\n" + TEAM_T + "\n" + today("race 1")}])
                    r = subprocess.run([sys.executable, me, "--specs", a.path, "replay", "--branch", "main"],
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=dict(os.environ, **race))
                    try:
                        out = json.loads(r.stdout)
                    except ValueError:
                        out = {}
                    err = r.stderr.decode("utf-8", "replace").splitlines()
                    check(r.returncode == 2 and out.get("moved") is True and out.get("pushed") is False
                          and out.get("attempts") == 2 and out.get("tip") == a.git("rev-parse", "main")
                          and len(err) == 1 and err[0].startswith("session-branch: not run ("),
                          "[move: exit 2 after a move] stdout carries the partial result, stderr one line (%r, %r, %r)"
                          % (r.returncode, out, err))
                guarded("exit 2 after a move", partial)

                # a .git/config the upstream cannot be written to: reported, nothing else changed
                def readonly_config():
                    a, b, stub, remote = pworld(where("ro-config"))
                    diverge(a, b)
                    a.git("branch", "--unset-upstream", "main")
                    cfg, ro = os.path.join(a.path, ".git", "config"), os.path.join(a.path, ".git", "ro")
                    os.makedirs(ro)
                    os.replace(cfg, os.path.join(ro, "config"))
                    os.symlink(os.path.join(ro, "config"), cfg)
                    if os.geteuid() == 0:  # root writes through any mode: a held lock stands in for it
                        open(os.path.join(ro, "config.lock"), "w").close()
                    os.chmod(ro, 0o555)
                    try:
                        with open(cfg, "rb") as fh:
                            before = fh.read()
                        got = replay_cli(a, "--branch", "main", "--set-upstream")
                        with open(cfg, "rb") as fh:
                            after = fh.read()
                        upstream = a.git("rev-parse", "--abbrev-ref", "main@{u}", check=False)
                    finally:
                        os.chmod(ro, 0o755)
                    check(got.get("moved") is True and got.get("pushed") is True and got.get("refused") is None
                          and isinstance(got.get("upstream_error"), str) and got.get("upstream_error")
                          and after == before and upstream != "origin/main",
                          "[move: read-only config] upstream_error set, nothing else changed (%r)" % got)
                guarded("read-only config", readonly_config)

                # spec §3.7: each finding a rebuild renumbered, from its number before the first attempt
                # to its number on the last tip, across two attempts
                run2e = REG + "runs/0002-20261028T090000Z-e9e9e9e9.json"  # a race's record, sorting first

                def reg_team(r):
                    r.write(RUN2T, run_record(2, "2026-10-28T11:00:00Z", "s2:v3:tt"))
                    write_register(r, [RUN1, RUN2T])

                def reg_mine(r):
                    r.write(RUN2M, run_record(2, "2026-10-28T10:00:00Z", "s2:v3:mm"))
                    write_register(r, [RUN1, RUN2M])

                def reg_race():
                    js, md, _ = stub_register([RUN1, run2e, RUN2T])
                    return {run2e: run_record(2, "2026-10-28T09:00:00Z", "s2:v3:ee"), REG + "register.json": js,
                            REG + "register.md": md}

                def moves():
                    a, b, stub, remote = pworld(where("moves"))
                    diverge(a, b, reg_team, reg_mine)
                    got = replay_cli(a, "--branch", "main", "--register-rebuild", stub,
                                     env=racing(where("moves-git"), b, [reg_race()]))

                    def origin(path):
                        return "origin-" + os.path.basename(path)[:-5]
                    want = [{"slug": SLUG, "origin": origin(RUN2M), "side": "run", "from": 2, "to": 3},
                            {"slug": SLUG, "origin": origin(RUN2T), "side": "remote", "from": 2, "to": 4}]
                    check(got.get("attempts") == 2 and got.get("pushed") is True and got.get("moves") == want
                          and on_origin(remote, "main", REG + "register.json") == stub_register([RUN1, run2e, RUN2M, RUN2T])[0],
                          "[move: moves] each renumbered finding, from its first number to its last (%r)" % got.get("moves"))
                guarded("moves", moves)

                # the push is bounded: a push origin holds past the cap is ended, and nothing more tried
                # (a hook that ignores SIGTERM, as its sleep then does too: only the SIGKILL ends the group,
                # KILL_AFTER seconds after the cap)
                def push_bound():
                    a, b, stub, remote = pworld(where("push-bound"))
                    diverge(a, b)
                    hook = os.path.join(remote, "hooks", "pre-receive")
                    with open(hook, "w") as fh:
                        fh.write("#!/bin/sh\ntrap '' TERM\nsleep 30\n")
                    os.chmod(hook, 0o755)
                    started = time.monotonic()
                    got = replay_cli(a, "--branch", "main", "--push-seconds", "1")
                    took = time.monotonic() - started
                    check(got.get("attempts") == 1 and got.get("moved") is True and got.get("pushed") is False
                          and got.get("porcelain") is None and took < 8,
                          "[move: push bound] a push past its 1 s cap is ended, SIGKILL 2 s after SIGTERM, no second "
                          "attempt (%r, %.1f s)" % (got, took))
                guarded("push bound", push_bound)

                # read-tree stopping partway for a reason no file names -- a read-only folder -- after it
                # wrote other files: what it wrote is put back, and the reason is cannot-move, nothing moved
                # (read-tree removes before it writes: an executable the tip deletes is removed, and a file the
                # tip adds in new folders is written, before prd.md fails; each is put back in its own mode,
                # and the new folders go with the file)
                def read_only_folder():
                    a, b, stub, remote = pworld(where("read-only-folder"))
                    tool, added = "notes/run.sh", "notes/new-folder/deep/added.md"
                    old_link, new_link = "notes/old-link", "notes/a-new-link"  # symbolic links, the reviewer's r7
                    b.write(tool, "#!/bin/sh\necho run\n")
                    os.chmod(os.path.join(b.path, tool), 0o755)
                    os.symlink("team.md", os.path.join(b.path, old_link))
                    b.commit_all("a tool and a link")
                    b.git("push", "-q", "origin", "main")
                    a.git("pull", "-q", "--ff-only")

                    def team(r):
                        r.add(FB, TEAM_T)
                        r.write(NOTE, "team notes, edited\n")
                        r.write(PRD, "# PRD, the teammate's\n")
                        r.write(added, "the teammate's, in new folders\n")
                        os.remove(os.path.join(r.path, tool))
                        os.remove(os.path.join(r.path, old_link))
                        os.symlink("../specifications", os.path.join(r.path, old_link))  # re-pointed
                        os.symlink("team.md", os.path.join(r.path, new_link))  # added
                    diverge(a, b, team)
                    old, folder = a.git("rev-parse", "main"), os.path.join(a.path, os.path.dirname(PRD))
                    before = (a.state(), [a.read(p) for p in (NOTE, FB, PRD, tool)])
                    os.chmod(folder, 0o555)  # prd.md cannot be replaced; notes/ and dev-workflows/ can
                    try:
                        got = replay_cli(a, "--branch", "main")
                    finally:
                        os.chmod(folder, 0o755)
                    check(got.get("refused") == {"reason": "cannot-move", "path": None} and got.get("moved") is False
                          and (a.state(), [a.read(p) for p in (NOTE, FB, PRD, tool)]) == before
                          and a.git("rev-parse", "main") == old,
                          "[move: read-only folder] cannot-move, every file read-tree wrote put back (%r, %r)"
                          % (got, letters(a)))
                    check(os.access(os.path.join(a.path, tool), os.X_OK)
                          and not os.path.exists(os.path.join(a.path, "notes/new-folder")),
                          "[move: read-only folder] the executable comes back executable, the new folders go (%r, %r)"
                          % (letters(a), os.path.exists(os.path.join(a.path, "notes/new-folder"))))
                    full_old, full_new = os.path.join(a.path, old_link), os.path.join(a.path, new_link)
                    check(os.path.islink(full_old) and os.readlink(full_old) == "team.md" and not os.path.lexists(full_new),
                          "[move: read-only folder] a link the tip re-pointed comes back as the link it was, and one it "
                          "added goes (%r, %r, %r)" % (letters(a), os.path.islink(full_old) and os.readlink(full_old),
                                                       os.path.lexists(full_new)))
                if os.geteuid() != 0:  # root writes through any mode
                    guarded("read-only folder", read_only_folder)

                # read-tree killed just after it wrote the index (exit non-zero, the index and the files on
                # the tip): the evidence, not the exit code, decides -- the reverse merge puts both back, never
                # MM on paths the user did not touch. The fake git runs the real read-tree, then signals the
                # replay (held during the move) and itself
                def killed_after_index():
                    a, b, stub, remote = pworld(where("killed-after-index"))

                    def team(r):
                        r.add(FB, TEAM_T)
                        r.write(NOTE, "team notes, edited\n")
                    diverge(a, b, team)
                    old = a.git("rev-parse", "main")
                    before = (a.state(), [a.read(p) for p in (NOTE, FB)])
                    fake, fired = where("killed-after-index-git"), os.path.join(tmp, "killed-after-index-fired")
                    with open(os.path.join(fake, "git"), "w") as fh:
                        fh.write('#!/bin/sh\ncase "$*" in *"read-tree -m -u"*)\n'
                                 '  if [ ! -e %(f)s ]; then : > %(f)s; %(g)s "$@"; kill -TERM $PPID; kill -TERM $$; fi;;\n'
                                 'esac\nexec %(g)s "$@"\n' % {"f": sh_quote(fired), "g": sh_quote(REAL_GIT)})
                    os.chmod(os.path.join(fake, "git"), 0o755)
                    r = subprocess.run([sys.executable, me, "--specs", a.path, "replay", "--branch", "main"],
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       env=dict(os.environ, PATH=fake + os.pathsep + os.environ.get("PATH", "")))
                    err = r.stderr.decode("utf-8", "replace").splitlines()
                    check(os.path.exists(fired) and r.returncode == 2 and err == ["session-branch: not run (ended by signal %d)"
                                                                                  % int(signal.SIGTERM)]
                          and a.git("rev-parse", "main") == a.git("rev-parse", "HEAD") == old
                          and (a.state(), [a.read(p) for p in (NOTE, FB)]) == before,
                          "[move: read-tree killed after its index write] index and files back on the old commit, no "
                          "MM (%r, %r, %r)" % (r.returncode, err, letters(a)))
                guarded("read-tree killed after its index write", killed_after_index)

                # a signal after a move, outside git_bounded -- during attempt 2's register rebuild -- lets the
                # rebuild run to its end (D46), then prints the partial result and exits 2, SIGINT as well as
                # SIGTERM, with no traceback
                def signal_after_move():
                    for name, signum in (("SIGTERM", int(signal.SIGTERM)), ("SIGINT", int(signal.SIGINT))):
                        a, b, stub, remote = pworld(where("signal-" + name))
                        diverge(a, b, reg_team, reg_mine)
                        counter, script = os.path.join(tmp, "count-" + name), os.path.join(tmp, "signalling-%s.py" % name)
                        done = os.path.join(tmp, "signalled-rebuild-done-" + name)
                        with open(script, "w", encoding="utf-8") as fh:  # rebuild calls: 4 on attempt 1, the 5th on 2
                            fh.write("import os, time\nc = %r\nn = (int(open(c).read()) if os.path.exists(c) else 0) + 1\n"
                                     "open(c, 'w').write(str(n))\nif n == 5:\n    os.kill(os.getppid(), %d)\n"
                                     "    time.sleep(1)\n    open(%r, 'w').close()\n" % (counter, signum, done) + STUB)
                        race = racing(where("signal-%s-git" % name), b, [reg_race()])
                        r = subprocess.run([sys.executable, me, "--specs", a.path, "replay", "--branch", "main",
                                            "--register-rebuild", script], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                           env=dict(os.environ, **race))
                        try:
                            out = json.loads(r.stdout)
                        except ValueError:
                            out = {}
                        err = r.stderr.decode("utf-8", "replace").splitlines()
                        check(r.returncode == 2 and out.get("moved") is True and out.get("pushed") is False
                              and out.get("attempts") == 2 and out.get("tip") == a.git("rev-parse", "main")
                              and err == ["session-branch: not run (ended by signal %d)" % signum] and os.path.exists(done),
                              "[move: %s after a move] the rebuild runs to its end, then the partial result and one "
                              "'not run' line (%r, %r, %r, done %r)" % (name, r.returncode, out, err, os.path.exists(done)))
                guarded("a signal after a move", signal_after_move)

                # a signal inside the move is held until the move is done, so the branch, the index and the
                # files never part: here SIGTERM lands while read-tree -m -u runs
                def signal_in_move():
                    a, b, stub, remote = pworld(where("signal-in-move"))
                    diverge(a, b)
                    fake, fired = where("signal-in-move-git"), os.path.join(tmp, "signal-in-move-fired")
                    with open(os.path.join(fake, "git"), "w") as fh:
                        fh.write('#!/bin/sh\ncase "$*" in *"read-tree -m -u"*)\n'
                                 '  if [ ! -e %(f)s ]; then : > %(f)s; kill -TERM $PPID; fi;;\nesac\nexec %(g)s "$@"\n'
                                 % {"f": sh_quote(fired), "g": sh_quote(REAL_GIT)})
                    os.chmod(os.path.join(fake, "git"), 0o755)
                    r = subprocess.run([sys.executable, me, "--specs", a.path, "replay", "--branch", "main"],
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       env=dict(os.environ, PATH=fake + os.pathsep + os.environ.get("PATH", "")))
                    try:
                        out = json.loads(r.stdout)
                    except ValueError:
                        out = {}
                    tip = out.get("tip")
                    check(os.path.exists(fired) and r.returncode == 2 and out.get("moved") is True
                          and out.get("pushed") is False and tip == a.git("rev-parse", "main") == a.git("rev-parse", "HEAD")
                          and letters(a) == {} and a.read(FB) == at(a, tip, FB),
                          "[move: a signal inside the move] held until the move is done: moved, branch, index and files "
                          "agree (%r, %r, %r)" % (r.returncode, out, letters(a)))
                guarded("a signal inside the move", signal_in_move)

                # a signal while a local git of the replay runs is acted on once that call has returned, never
                # inside it (D46): the call runs to its end, and nothing moved -- here SIGTERM lands while
                # merge-tree -h runs, which the fake git then lets run a second longer
                def signal_in_call():
                    a, b, stub, remote = pworld(where("signal-in-call"))
                    diverge(a, b)
                    old = a.git("rev-parse", "main")
                    fake = where("signal-in-call-git")
                    fired, done = os.path.join(tmp, "signal-in-call-fired"), os.path.join(tmp, "signal-in-call-done")
                    with open(os.path.join(fake, "git"), "w") as fh:
                        fh.write('#!/bin/sh\ncase "$*" in *"merge-tree -h"*)\n'
                                 '  if [ ! -e %(f)s ]; then : > %(f)s; kill -TERM $PPID; sleep 1; : > %(d)s; fi;;\n'
                                 'esac\nexec %(g)s "$@"\n' % {"f": sh_quote(fired), "d": sh_quote(done), "g": sh_quote(REAL_GIT)})
                    os.chmod(os.path.join(fake, "git"), 0o755)
                    r = subprocess.run([sys.executable, me, "--specs", a.path, "replay", "--branch", "main"],
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       env=dict(os.environ, PATH=fake + os.pathsep + os.environ.get("PATH", "")))
                    err = r.stderr.decode("utf-8", "replace").splitlines()
                    check(os.path.exists(fired) and os.path.exists(done) and r.returncode == 2
                          and err == ["session-branch: not run (ended by signal %d)" % int(signal.SIGTERM)]
                          and a.git("rev-parse", "main") == old,
                          "[move: a signal during a local git call] the call runs to its end, then the replay ends by "
                          "the signal, nothing moved (%r, %r, done %r)" % (r.returncode, err, os.path.exists(done)))
                guarded("a signal during a local git call", signal_in_call)

                # a signal recorded after the replay's last call before the move returned is acted on before the
                # move starts, so nothing moves (D46): here it comes just as replay_commits returns, in a forked
                # child running the replay
                def signal_before_move():
                    a, b, stub, remote = pworld(where("signal-before-move"))
                    diverge(a, b)
                    old = a.git("rev-parse", "main")

                    def fn():
                        real = globals()["replay_commits"]

                        def then_signalled(*args):
                            got = real(*args)
                            os.kill(os.getpid(), signal.SIGTERM)
                            return got
                        globals()["replay_commits"] = then_signalled
                        try:
                            replay(a.path, "main")
                        except Partial:
                            return 5
                        except NotRun as e:
                            return 0 if str(e) == "ended by signal %d" % int(signal.SIGTERM) else 3
                        return 4
                    rc = in_child(fn, 60)
                    check(rc == 0 and a.git("rev-parse", "main") == a.git("rev-parse", "HEAD") == old,
                          "[move: a signal just before the move] acted on before the move starts: nothing moved "
                          "(%r)" % rc)
                guarded("a signal just before the move", signal_before_move)

                # a signal while the push runs is passed on to git's whole process group at once, as before
                # D46: here a pre-receive hook that would hold the push for 30 s
                def signal_in_push():
                    a, b, stub, remote = pworld(where("signal-in-push"))
                    diverge(a, b)
                    pidfile = os.path.join(tmp, "signal-in-push-hook")
                    hook = os.path.join(remote, "hooks", "pre-receive")
                    with open(hook, "w") as fh:
                        fh.write("#!/bin/sh\necho $$ > %s\nexec sleep 30\n" % sh_quote(pidfile))
                    os.chmod(hook, 0o755)
                    p = subprocess.Popen([sys.executable, me, "--specs", a.path, "replay", "--branch", "main"],
                                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                    hook_pid, deadline = None, time.monotonic() + 30
                    while hook_pid is None and time.monotonic() < deadline and p.poll() is None:
                        try:
                            with open(pidfile) as fh:
                                hook_pid = int(fh.read())
                        except (OSError, ValueError):
                            time.sleep(0.05)
                    started = time.monotonic()
                    p.send_signal(signal.SIGTERM)
                    try:
                        out, errb = p.communicate(timeout=15)
                    except subprocess.TimeoutExpired:
                        p.kill()
                        out, errb = p.communicate()
                    took = time.monotonic() - started
                    gone = hook_pid is not None and pid_gone(hook_pid)
                    if hook_pid is not None and not gone:
                        try:
                            os.kill(hook_pid, signal.SIGKILL)
                        except OSError:
                            pass
                    try:
                        got = json.loads(out)
                    except ValueError:
                        got = {}
                    err = errb.decode("utf-8", "replace").splitlines()
                    check(hook_pid is not None and p.returncode == 2 and got.get("moved") is True
                          and got.get("pushed") is False and took < 8 and gone
                          and err == ["session-branch: not run (git push ended by signal %d)" % int(signal.SIGTERM)],
                          "[move: a signal during the push] passed on to git's group at once: the hook is gone, the "
                          "partial result, one 'not run' line (%r, %r, %r, %.1f s, gone %r)"
                          % (p.returncode, got, err, took, gone))
                guarded("a signal during the push", signal_in_push)

        if can_replay:
            move_cases()

        # ---- no session file is written, removed or linked through a symbolic link ---------------
        with tempfile.TemporaryDirectory() as tmp:
            r = Repo(os.path.join(tmp, "r"))
            subprocess.run(["git", "init", "-q", "-b", "main", r.path], check=True, stdout=devnull)
            r.configure()
            r.write("dev-workflows-cost/2026-12.md", "cost\n")
            r.commit_all("base")
            head = r.git("rev-parse", "HEAD")
            outside = os.path.join(tmp, "outside")
            os.makedirs(outside)
            victim, aimed = os.path.join(outside, "victim.md"), os.path.join(outside, "2026-12.md")
            with open(victim, "w", encoding="utf-8") as fh:
                fh.write("victim\n")
            folder = os.path.join(r.path, "dev-workflows-cost")
            shutil.rmtree(folder)
            os.symlink(outside, folder)

            def refused(fn):
                try:
                    fn()
                except NotRun as e:
                    return str(e)
                return None
            msg = refused(lambda: write_from(r.path, head, "dev-workflows-cost/2026-12.md"))
            check(msg and "symbolic link" in msg and not os.path.lexists(aimed),
                  "[link] write_from writes nothing through a folder that is a link (%r)" % msg)
            msg = refused(lambda: write_from(r.path, head, "dev-workflows-cost/victim.md"))
            check(msg and "symbolic link" in msg and os.path.exists(victim),
                  "[link] write_from removes nothing through a folder that is a link (%r)" % msg)
            msg = refused(lambda: write_bytes(r.path, "dev-workflows-cost/2026-12.md", b"x\n"))
            check(msg and "symbolic link" in msg and not os.path.lexists(aimed),
                  "[link] write_bytes writes nothing through a folder that is a link (%r)" % msg)
            msg = refused(lambda: _remove_file(r.path, "dev-workflows-cost/victim.md"))
            check(msg and os.path.exists(victim), "[link] _remove_file removes nothing through a folder that is a link (%r)" % msg)
            msg = refused(lambda: _put_back(r.path, head, "dev-workflows-cost/2026-12.md", "120000"))
            check(msg and not os.path.lexists(aimed), "[link] _put_back makes no link through a folder that is a link (%r)" % msg)
            msg = refused(lambda: _put_back(r.path, head, "dev-workflows-cost/2026-12.md", "100644"))
            check(msg and not os.path.lexists(aimed), "[link] _put_back writes nothing through a folder that is a link (%r)" % msg)
            check(not _real_dir(r.path, "dev-workflows-cost"), "[link] _real_dir: a folder that is a link is no real folder")
            # a link at the file's own path is replaced by the file, and what it pointed at is left as it was
            os.remove(folder)
            os.makedirs(folder)
            full = os.path.join(folder, "2026-12.md")
            os.symlink(victim, full)
            write_from(r.path, head, "dev-workflows-cost/2026-12.md")
            with open(victim, encoding="utf-8") as fh:
                kept = fh.read()
            check(not os.path.islink(full) and r.read("dev-workflows-cost/2026-12.md") == "cost\n" and kept == "victim\n",
                  "[link] a link at the file's own path is replaced, never written through (%r)" % kept)
            os.symlink(victim, os.path.join(folder, "gone.md"))
            write_from(r.path, head, "dev-workflows-cost/gone.md")
            check(not os.path.lexists(os.path.join(folder, "gone.md")) and os.path.exists(victim),
                  "[link] removing a path that is a link removes the link, not what it points at")
            # a missing folder is made, and the execute bits follow <executable>
            shutil.rmtree(folder)
            write_from(r.path, head, "dev-workflows-cost/2026-12.md", executable=True)
            mode = os.stat(full).st_mode
            check(r.read("dev-workflows-cost/2026-12.md") == "cost\n" and mode & 0o100,
                  "[link] write_from makes a missing folder and sets the execute bits (%o)" % mode)
            write_from(r.path, head, "dev-workflows-cost/2026-12.md", executable=False)
            check(not os.stat(full).st_mode & 0o111, "[link] write_from clears the execute bits")
            check(_real_dir(r.path, "dev-workflows-cost"), "[link] _real_dir: a real folder is one")
            # the read side: a session commit never reads through a folder that is a link, so what the
            # link points at is never committed onto the session branch, which is pushed
            c = Repo(os.path.join(tmp, "c"))
            subprocess.run(["git", "init", "-q", "-b", "main", c.path], check=True, stdout=devnull)
            c.configure()
            c.write("security/s/runs/r1.json", "{}\n")
            c.commit_all("base")
            c.git("branch", "session/x")
            hdr = subprocess.run(["git", "-C", c.path, "hash-object", "-w", "--stdin"], input=b"decoy\n",
                                 stdout=subprocess.PIPE, check=True).stdout.decode().strip()
            tree = tree_with(c.path, "session/x", ["100644 %s\tsecurity/s/runs/secret.txt" % hdr])
            sess = c.git("commit-tree", tree, "-p", "session/x", "-m", "s")
            c.git("update-ref", "refs/heads/session/x", sess)
            secret_dir = os.path.join(tmp, "secret")
            os.makedirs(secret_dir)
            with open(os.path.join(secret_dir, "secret.txt"), "w", encoding="utf-8") as fh:
                fh.write("SECRET\n")
            shutil.rmtree(os.path.join(c.path, "security/s/runs"))
            os.symlink("../../../secret", os.path.join(c.path, "security/s/runs"))
            c.commit_all("link")
            msg = refused(lambda: commit(c.path, "session/x", "main", "session commit"))
            check(msg and "symbolic link" in msg and c.git("rev-parse", "session/x") == sess,
                  "[link] a session commit reads nothing through a folder that is a link (%r)" % msg)
            check(_link_aware_blob(c.path, "security/s/runs/secret.txt") is None,
                  "[link] _link_aware_blob reads a path under a folder that is a link as absent")

        # ---- a signal is never raised inside subprocess's wait (D46): git_bounded in a forked child whose
        # Popen is patched, so the signal lands where a handler that raised did harm, or where git_bounded
        # could throw a finished call's result away. NOT_FIRED: this Python never takes the wait lock
        # non-blocking while git runs, so the first case has nothing to stand in for
        if hasattr(os, "fork"):
            with tempfile.TemporaryDirectory() as tmp:
                NOT_FIRED = 97

                def fake_git(name, body):
                    d = os.path.join(tmp, name)
                    os.makedirs(d)
                    with open(os.path.join(d, "git"), "w") as fh:
                        fh.write("#!/bin/sh\n" + body)
                    os.chmod(os.path.join(d, "git"), 0o755)
                    return d

                def bounded(fake, patch, verb="fetch", seconds=10):
                    """git_bounded's <verb>, run with <fake> first on PATH and Popen replaced by patch(real): 0
                    where it raised NotRun naming SIGTERM, 3 where it raised another, 4 where it returned git's
                    exit 0, 5 where it returned another code."""
                    os.environ["PATH"] = fake + os.pathsep + os.environ.get("PATH", "")
                    subprocess.Popen = patch(subprocess.Popen)
                    try:
                        got = git_bounded(tmp, seconds, verb)
                    except NotRun as e:
                        return 0 if str(e) == "git %s ended by signal %d" % (verb, int(signal.SIGTERM)) else 3
                    return 4 if got.returncode == 0 else 5

                # SIGTERM the instant a non-blocking acquire takes the wait lock, while a handler of this
                # script's is installed -- the timing a CI run hit on Python 3.11 in bounded.py: a handler that
                # raised there left the lock held, and _end_group's last communicate() blocked for good. git has
                # exited by then, so the call has run to its end and its own result is returned
                def lock_window():
                    fired = []

                    def patch(real):
                        class Lock:
                            def __init__(self, inner):
                                self.inner = inner

                            def acquire(self, blocking=True, timeout=-1):
                                got = self.inner.acquire(blocking, timeout)
                                if got and not blocking and not fired and signal.getsignal(signal.SIGTERM) not in (
                                        signal.SIG_IGN, signal.SIG_DFL, None):
                                    fired.append(True)
                                    os.kill(os.getpid(), signal.SIGTERM)
                                return got

                            def release(self):
                                self.inner.release()

                            def __enter__(self):
                                self.acquire()
                                return self

                            def __exit__(self, *exc):
                                self.release()

                        class Popen(real):
                            def __init__(self, *args, **kwargs):
                                real.__init__(self, *args, **kwargs)
                                self._waitpid_lock = Lock(self._waitpid_lock)
                        return Popen
                    code = bounded(fake_git("lock-window", "exit 0\n"), patch)
                    return code if fired else NOT_FIRED

                def lock_case():
                    probe = subprocess.Popen(["true"])
                    probe.wait()
                    if not hasattr(probe, "_waitpid_lock"):
                        return
                    rc = in_child(lock_window)
                    if rc == NOT_FIRED:
                        print("NOTE a signal inside the wait lock: skipped, this Python never takes it non-blocking "
                              "while git runs")
                    else:
                        check(rc == 4, "[git_bounded] a signal the instant the wait lock is taken, as git exits: "
                                       "git's own result, never a hang (%r)" % rc)
                guarded("git_bounded: a signal inside the wait lock", lock_case)

                # SIGTERM once git has exited by itself and communicate() has read all of it, before git_bounded
                # looks again: the call has run to its end, so its own result is returned -- a push that landed
                # is never reported as not pushed -- and the signal is left for the replay's next check
                def exit_window():
                    def patch(real):
                        class Popen(real):
                            def communicate(self, *args, **kwargs):
                                got = real.communicate(self, *args, **kwargs)
                                os.kill(os.getpid(), signal.SIGTERM)
                                return got
                        return Popen
                    return bounded(fake_git("exit-window", "exit 0\n"), patch, "push")

                def exit_case():
                    rc = in_child(exit_window)
                    check(rc == 4, "[git_bounded] a signal as git exits by itself: git's own result (%r)" % rc)
                guarded("git_bounded: a signal as git exits", exit_case)

                # SIGTERM while the cap's group end waits out a group that ignores the cap's own SIGTERM: the
                # call ends by the signal, never by the cap alone, as it did before D46
                def cap_window():
                    body = "trap '' TERM\np=$PPID\n(sleep 1.5; kill -TERM $p) &\nsleep 30\n"
                    return bounded(fake_git("cap-window", body), lambda real: real, "fetch", 1)

                def cap_case():
                    rc = in_child(cap_window)
                    check(rc == 0, "[git_bounded] a signal while the cap ends git's group: 'git fetch ended by "
                                   "signal %d' (%r)" % (int(signal.SIGTERM), rc))
                guarded("git_bounded: a signal during the cap's group end", cap_case)

                # SIGTERM once git has started and before Popen has returned it to git_bounded: it is passed on
                # once git_bounded holds the process, so git's group is ended, never left running
                pidfile = os.path.join(tmp, "start-window-pid")

                def start_window():
                    def patch(real):
                        class Popen(real):
                            def __init__(self, *args, **kwargs):
                                real.__init__(self, *args, **kwargs)
                                deadline = time.monotonic() + 5
                                while not os.path.exists(pidfile) and time.monotonic() < deadline:
                                    time.sleep(0.01)
                                os.kill(os.getpid(), signal.SIGTERM)
                        return Popen
                    return bounded(fake_git("start-window", "echo $$ > %s\nexec sleep 30\n" % sh_quote(pidfile)), patch)

                def start_case():
                    rc = in_child(start_window)
                    try:
                        with open(pidfile) as fh:
                            started = int(fh.read())
                    except (OSError, ValueError):
                        started = None
                    gone = started is not None and pid_gone(started)
                    if started is not None and not gone:
                        try:
                            os.killpg(started, signal.SIGKILL)
                        except OSError:
                            pass
                    check(rc == 0 and gone, "[git_bounded] a signal while git starts is passed on once it has started: "
                                            "its group is ended (%r, gone %r)" % (rc, gone))
                guarded("git_bounded: a signal while git starts", start_case)

        # GIT-READ-CONFIG: the session commit and the sync run nothing the configuration names
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            marks, mark = os.path.join(tmp, "marks"), os.path.join(tmp, "mark.sh")
            os.mkdir(marks)
            with open(mark, "w") as fh:
                fh.write("#!/bin/sh\ntouch %s/$1\ncase $1 in filter) cat ;; esac\n" % marks)
            os.chmod(mark, 0o755)
            a.write(".gitattributes", "*.f filter=x\n")
            a.write("code.f", "code\n")
            a.commit_all("code")
            for key, name in (("core.fsmonitor", "fsmonitor"), ("filter.x.clean", "filter"),
                              ("diff.external", "diffext")):
                a.git("config", key, "%s %s" % (mark, name))
            a.git("config", "filter.x.smudge", "cat")
            hook = os.path.join(a.path, ".git", "hooks", "post-index-change")
            with open(hook, "w") as fh:
                fh.write("#!/bin/sh\n%s hook\n" % mark)
            os.chmod(hook, 0o755)

            def marked():
                got = sorted(os.listdir(marks))
                for name in got:
                    os.unlink(os.path.join(marks, name))
                return got
            a.add(FB, today("inert"))
            os.utime(os.path.join(a.path, "code.f"), ns=(10 ** 18, 10 ** 18))
            a.git("status")
            a.git("diff", "HEAD")
            seen = marked()
            check(set(seen) >= {"fsmonitor", "filter", "hook", "diffext"},
                  "[inert] the fixture: plain git runs only %r" % seen)
            os.utime(os.path.join(a.path, "code.f"), ns=(10 ** 18 + 1, 10 ** 18 + 1))
            got = a.run("commit", "--branch", "session/aa", "--default-ref", "origin/main", "--message", "m")
            check(got.get("committed") and not got.get("unsettled") and marked() == [],
                  "[inert] the session commit ran what the configuration names, or did not commit (%r)" % got)

        # One folder under two names that no realpath makes one, as a file system that ignores case takes a path typed in
        # another: --specs is a top level under either, and a worktree added by the other is the one the replay runs in.
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            real_path, argv, typed = os.path.realpath, sys.argv, os.path.join(os.path.realpath(tmp), "typed-")
            a.git("switch", "-q", "-c", PLUGIN)
            a.git("push", "-q", "origin", PLUGIN)
            b.git("fetch", "-q", "origin")
            b.git("switch", "-q", "-c", PLUGIN, "origin/" + PLUGIN)
            b.add(FB, today("theirs"))
            b.commit_all("team")
            b.git("push", "-q", "origin", PLUGIN)
            a.git("switch", "-q", "main")
            w = Repo(os.path.join(tmp, "w"))
            a.git("worktree", "add", "-q", w.path, PLUGIN)
            w.add(FB, today("mine"))
            w.git("commit", "-q", "-am", RUN_MSG)
            for r in (a, w):
                os.symlink(r.path, typed + os.path.basename(r.path))
            with open(os.path.join(a.path, ".git", "worktrees", "w", "gitdir"), "w") as fh:
                fh.write(typed + "w/.git\n")  # as git records the path worktree add was given

            def told(specs, *args):
                """(exit code, stdout and stderr) of main() on <args>, its realpath leaving a typed name as it is."""
                out = io.StringIO()
                sys.argv = [me, "--specs", specs, *args]
                os.path.realpath = lambda path, **kw: path if path.startswith(typed) else real_path(path, **kw)
                try:
                    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                        return main() or 0, out.getvalue()
                finally:
                    os.path.realpath, sys.argv = real_path, argv
            got = told(typed + "a", "mode", "--default", "main")
            check(got[0] == 0, "[typed case] a top level typed in another case is taken (%r)" % (got,))
            got = told(typed + "a/specifications", "mode", "--default", "main")
            check(got[0] == 2 and "is not its repository's top level" in got[1], "[typed case] a folder below it is not (%r)" % (got,))
            got = told(w.path, "replay", "--branch", PLUGIN)
            check(got[0] == 0 and json.loads(got[1])["moved"] and json.loads(got[1])["refused"] is None,
                  "[typed case] a replay takes the worktree it runs in for its own (%r)" % (got,))
            old = a.git("rev-parse", PLUGIN)
            got = told(a.path, "replay", "--branch", PLUGIN)
            check(got[0] == 0 and json.loads(got[1])["refused"]["reason"] == "checked-out" and a.git("rev-parse", PLUGIN) == old,
                  "[typed case] and another worktree for another (%r)" % (got,))

        # an unexpected exception is "not run" on one line, exit 2: §6 quotes the first stderr line
        with tempfile.TemporaryDirectory() as tmp:
            remote, a, b = world(tmp)
            real, argv = globals()["dispatch"], sys.argv

            def boom(_args):
                raise KeyError("sync")
            globals()["dispatch"] = boom
            sys.argv = [me, "--specs", a.path, "sync", "--branch", "session/aa", "--default-ref", "origin/main"]
            err = io.StringIO()
            try:
                with contextlib.redirect_stderr(err):
                    rc = main()
            except BaseException as e:
                rc = "raised %s" % type(e).__name__
            finally:
                globals()["dispatch"], sys.argv = real, argv
            lines = err.getvalue().splitlines()
            check(rc == 2 and lines == ["session-branch: not run (KeyError: 'sync')"],
                  "an unexpected exception exits 2 with one 'not run' line (%r, %r)" % (rc, lines))
            got = a.run("commit", "--branch", "session/aa")
            check(got.get("_rc") == 2 and got.get("_err", "").splitlines() ==
                  ["session-branch: not run (the following arguments are required: --default-ref, --message)"],
                  "a usage error exits 2 with one 'not run' line (%r)" % got)
            r = subprocess.run([sys.executable, me, "mode", "--default", "main"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            check(r.returncode == 2 and r.stderr.decode().splitlines() ==
                  ["session-branch: not run (--specs and a subcommand are required)"],
                  "a call without --specs exits 2 with one 'not run' line (%r)" % r.stderr)

    try:
        scenarios()
    except Exception as e:  # a scenario that crashes must not hide the failures before it
        failures.append("selftest crashed: %s: %s" % (type(e).__name__, str(e).strip()[:500]))

    if failures:
        print("session-branch selftest: FAIL")
        for f in failures:
            print("  " + f)
        return 1
    print("session-branch selftest: PASS")
    return 0


class Parser(argparse.ArgumentParser):
    """A usage error is one "not run" line, as every exit 2 is: §6 quotes the first stderr line."""

    def error(self, message):
        print("session-branch: not run (%s)" % message, file=sys.stderr)
        sys.exit(2)


def main():
    ap = Parser(description="Keep session files on a per-user session branch.")
    ap.add_argument("--specs", help="the specs repository's top level")
    ap.add_argument("--selftest", action="store_true", help="run the built-in fixtures and exit")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("mode")
    p.add_argument("--default", required=True)
    for name in ("sync", "commit", "put-back"):
        p = sub.add_parser(name)
        p.add_argument("--branch", required=True)
        p.add_argument("--default-ref", required=True)
        if name == "commit":
            p.add_argument("--message", required=True)
            p.add_argument("--include-ahead", action="store_true")
    p = sub.add_parser("lift")
    p.add_argument("--branch", required=True)
    p = sub.add_parser("replay")
    p.add_argument("--branch", required=True)
    p.add_argument("--register-rebuild")
    p.add_argument("--set-upstream", action="store_true")
    p.add_argument("--attempts", type=int, default=3)
    p.add_argument("--fetch-seconds", type=int, default=60)
    p.add_argument("--push-seconds", type=int, default=60)
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(errors="backslashreplace")
    except AttributeError:
        pass
    if a.selftest:
        return selftest()
    if not a.specs or not a.cmd:
        print("session-branch: not run (--specs and a subcommand are required)", file=sys.stderr)
        return 2
    try:
        top = text(git(a.specs, "rev-parse", "--show-toplevel"))
        if not same_folder(top, a.specs):
            raise NotRun("%s is not its repository's top level (%s)" % (a.specs, top))
        result = dispatch(a)
    except Partial as e:  # a replay that moved a branch says what stands before it says it stopped
        print(json.dumps(e.result, indent=2))
        sys.stdout.flush()
        print("session-branch: not run (%s)" % " ".join(str(e).split()), file=sys.stderr)
        return 2
    except (NotRun, OSError) as e:  # git's stderr can span lines; §6 quotes the first one
        print("session-branch: not run (%s)" % " ".join(str(e).split()), file=sys.stderr)
        return 2
    except Exception as e:  # anything unexpected is "not run" on one line, never a traceback
        print("session-branch: not run (%s: %s)" % (type(e).__name__, " ".join(str(e).split())), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


def dispatch(a):
    if a.cmd == "mode":
        return mode(a.specs, a.default)
    if a.cmd == "sync":
        return sync(a.specs, a.branch, a.default_ref)
    if a.cmd == "commit":
        return dict(commit(a.specs, a.branch, a.default_ref, a.message, a.include_ahead), looked=LOOKED)
    if a.cmd == "lift":
        return lift(a.specs, a.branch)
    if a.cmd == "put-back":
        return put_back(a.specs, a.branch, a.default_ref)
    if a.cmd == "replay":
        if min(a.attempts, a.fetch_seconds, a.push_seconds) < 1:
            raise NotRun("--attempts, --fetch-seconds and --push-seconds each take a whole number of at least 1")
        return replay(a.specs, a.branch, a.register_rebuild, a.set_upstream, a.attempts, a.fetch_seconds,
                      a.push_seconds)
    raise NotRun("unknown subcommand %s" % a.cmd)


if __name__ == "__main__":
    sys.exit(main())
