#!/usr/bin/env python3
"""Check the acli plugin's skill against an acli binary: does every command it teaches still exist?

The `acli` plugin's skill, and the plugin's README, teach commands of Atlassian's `acli` CLI. The
upstream the skill was vendored from stopped in June 2026, nobody here follows acli's releases, and
the environments that use the skill install the latest acli on every build, so the skill drifts with
nobody watching: acli 1.3.42 rejected an example's `--yes` as an unknown flag, and nothing noticed.
`.github/workflows/acli-drift.yml` runs this script weekly against the latest acli, and
`.github/workflows/validate-catalog.yml` runs its `--selftest` on every push.

What it reads: every `acli` invocation in a fenced code block or an inline code span of each file,
a backslash-continued line joined first, a `#` comment and anything after `|`, `&&`, `||`, `;` or
`&` cut off, a leading `$ ` prompt and `NAME=value` assignments skipped. Prose is never read as a
command: "requires acli to be installed" names no command. The command path is the run of bare
lowercase words after `acli`; it stops at the first other token (`<issue_id>`, `...`, a flag).

What fails (exit 1, one line per finding):
  NO-SUCH-COMMAND  a word of the path is not among its parent's commands. Each word is resolved
                   against acli's own command list: a command's help counts only where its
                   `Usage:` line names the whole path, because acli answers
                   `acli <group> <unknown word> --help` with the group's help and exit 0. Where a
                   command's own help does not print (`acli rovodev --help` exits 1 until Rovo Dev
                   is authenticated), its parent's command list decides whether it exists.
  NO-SUCH-FLAG     a flag on the invocation is not defined in the `Flags:` or `Global Flags:`
                   section of that command's help. A flag named only in an example or in another
                   flag's description is not defined, and `--edit` is not `--edit-last`.
  UNCHECKED        the help that would decide it does not print: a flag on a command whose help
                   exits non-zero, or a command under a parent whose help does not print either.
                   Not drift as such, but a check that cannot run is reported, never passed.
  UNPARSED         a line holding an `acli` invocation has an unbalanced quote.

What it reports without failing: the commands acli lists, three levels deep, that the files never
mention (an invocation's path or any prefix of it, or, two levels down or deeper, the path written
in code, as `jira field delete` is in the skill's Safety list), and a note per command whose own
help does not print. The tree is read from `--help` alone, but one of those calls reaches the
network: `acli guard` is a wrapper that fetches Atlassian's Guard tool on first use, and offline its
help exits 1, which is only a note. Online, its help is the Guard tool's, whose Usage line names
`guard` rather than `acli guard`, so its commands are not listed either way.

Exit 0: no drift. Exit 1: drift. Exit 2: it could not run -- no acli, `acli --help` does not print
acli's help, a file it cannot read, or files holding no `acli` invocation at all (a scan that finds
nothing has stopped matching, and must not pass).

Usage:
  python3 scripts/check-acli-drift.py [--acli PATH] [FILE ...]
  python3 scripts/check-acli-drift.py --selftest

FILE defaults to the plugin's SKILL.md and README.md. --acli defaults to `acli` on PATH. The
selftest needs no network and no real acli: it builds a fake `acli` on PATH, and its fixtures, at
run time.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FILES = ("plugins/acli/skills/acli/SKILL.md", "plugins/acli/README.md")
TREE_DEPTH = 3
BUILTINS = {"help", "completion"}  # cobra's own commands, never the skill's to teach
SEPARATORS = {"|", "||", "&&", ";", "&"}
KINDS = ("NO-SUCH-COMMAND", "NO-SUCH-FLAG", "UNCHECKED", "UNPARSED")
HELP_TIMEOUT = 60

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
WORD = re.compile(r"[a-z][a-z0-9-]*\Z")
LONG = re.compile(r"--([A-Za-z0-9][A-Za-z0-9-]*)(?:=.*)?\Z")
SHORT = re.compile(r"-([A-Za-z])\Z")
ASSIGN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
MENTIONS_ACLI = re.compile(r"(?<![\w./-])acli(?![\w.-])")
FENCE_OPEN = re.compile(r"\s*(`{3,}|~{3,})")
TICKS = re.compile(r"`+")
CMD_HEADER = re.compile(r"(?:Available|Additional) Commands:?\Z")  # acli 1.3.42 prints the top one colonless
FLAG_HEADER = re.compile(r"(?:Global )?Flags:\Z")
# cobra's two layouts, `  -b, --body string` and `      --editor`; a description's continuation
# line sits further in, so a flag it names is not defined
FLAG_DEF = re.compile(r" {2}(?:-([A-Za-z0-9]), | {4})--([A-Za-z0-9][A-Za-z0-9-]*)")


class Fatal(Exception):
    """The check cannot run: exit 2."""


# --------------------------------------------------------------------------------------------
# Reading the markdown


class Tok:
    __slots__ = ("text", "quoted")

    def __init__(self, text, quoted):
        self.text = text
        self.quoted = quoted


def tokenize(s):
    """Split a shell line into words, quotes removed but remembered; stop at a `#` comment."""
    toks, i, n = [], 0, len(s)
    while i < n:
        if s[i].isspace():
            i += 1
            continue
        if s[i] == "#":
            break
        buf, quoted = [], False
        while i < n and not s[i].isspace():
            ch = s[i]
            if ch in "\"'":
                end = s.find(ch, i + 1)
                if end < 0:
                    raise ValueError("unbalanced %s" % ch)
                buf.append(s[i + 1:end])
                quoted = True
                i = end + 1
            elif ch == "\\" and i + 1 < n:
                buf.append(s[i + 1])
                i += 2
            else:
                buf.append(ch)
                i += 1
        toks.append(Tok("".join(buf), quoted))
    return toks


def code_spans(line):
    """The inline code spans of one line: a backtick run closed by a run of the same length."""
    spans, i = [], 0
    while True:
        m = TICKS.search(line, i)
        if not m:
            return spans
        k = m.end()
        while True:
            c = TICKS.search(line, k)
            if not c or len(c.group()) == len(m.group()):
                break
            k = c.end()
        if not c:
            i = m.end()
            continue
        body = line[m.end():c.start()]
        if body.startswith(" ") and body.endswith(" ") and body.strip():
            body = body[1:-1]
        spans.append(body)
        i = c.end()


def snippets(text):
    """Yield (line number, code text) for each fenced code line and each inline code span."""
    lines = text.splitlines()
    i = 0
    if lines and lines[0].strip() == "---":  # YAML frontmatter is prose, never code
        for j in range(1, len(lines)):
            if lines[j].strip() == "---":
                i = j + 1
                break
    fence = None
    while i < len(lines):
        line = lines[i]
        if fence is None:
            m = FENCE_OPEN.match(line)
            if m:
                fence = m.group(1)
            else:
                for span in code_spans(line):
                    yield i + 1, span
            i += 1
            continue
        closer = re.fullmatch(r"\s*%s{%d,}\s*" % (re.escape(fence[0]), len(fence)), line)
        if closer:
            fence = None
            i += 1
            continue
        start, joined = i, line
        while joined.rstrip().endswith("\\") and i + 1 < len(lines):
            joined = joined.rstrip()[:-1] + " " + lines[i + 1]
            i += 1
        yield start + 1, joined
        i += 1


class Invocation:
    def __init__(self, where, path, flags, shown):
        self.where = where  # "file:line"
        self.path = path  # tuple of command words
        self.flags = flags  # flags as written, `=value` dropped
        self.shown = shown


def invocations(where, text):
    """The acli invocations of one code snippet. Raises ValueError on an unbalanced quote."""
    if not MENTIONS_ACLI.search(text):
        return []
    segments = [[]]
    for tok in tokenize(text):
        if not tok.quoted and tok.text in SEPARATORS:
            segments.append([])
        else:
            segments[-1].append(tok)
    found = []
    for seg in segments:
        k = 0
        while k < len(seg) and not seg[k].quoted and (seg[k].text == "$" or ASSIGN.match(seg[k].text)):
            k += 1
        if k >= len(seg) or seg[k].quoted or seg[k].text != "acli":
            continue
        rest = seg[k + 1:]
        path = []
        for tok in rest:
            if tok.quoted or not WORD.match(tok.text):
                break
            path.append(tok.text)
        flags = [t.text.split("=", 1)[0] for t in rest
                 if not t.quoted and (LONG.match(t.text) or SHORT.match(t.text))]
        shown = " ".join(["acli"] + path + flags)
        found.append(Invocation(where, tuple(path), flags, shown))
    return found


# --------------------------------------------------------------------------------------------
# Reading acli's help


class Help:
    def __init__(self, path, rc, text):
        self.path = path
        self.rc = rc
        self.text = text
        self.usage = None
        lines = text.splitlines()
        for n, line in enumerate(lines):
            if line.strip() == "Usage:":
                for nxt in lines[n + 1:]:
                    if nxt.strip():
                        words = []
                        for w in nxt.split():
                            if w[0] in "[<-":
                                break
                            words.append(w)
                        self.usage = tuple(words)
                        break
                break
        # Its own help: it printed, and its Usage line names this very path.
        self.own = rc == 0 and self.usage == ("acli",) + path
        self.subs, self.flags = [], set()
        section = None
        for line in lines:
            stripped = line.strip()
            if line and not line[0].isspace():
                section = ("cmds" if CMD_HEADER.match(stripped)
                           else "flags" if FLAG_HEADER.match(stripped) else None)
                continue
            if not stripped:
                continue
            if section == "cmds":
                self.subs.append(stripped.split()[0])
            elif section == "flags":
                m = FLAG_DEF.match(line)
                if m:
                    if m.group(1):
                        self.flags.add("-" + m.group(1))
                    self.flags.add("--" + m.group(2))

    def why(self):
        """Why this is not the command's own help, for a note or a finding."""
        if self.rc != 0:
            first = next((ln.strip() for ln in self.text.splitlines() if ln.strip()), "no output")
            return "its help exits %d: %s" % (self.rc, first[:120])
        if self.usage is None:
            return "its help prints no Usage line"
        return "its help's Usage line names `%s`" % " ".join(self.usage)


class Acli:
    def __init__(self, exe):
        self.exe = exe
        self.cache = {}

    def run(self, args):
        env = dict(os.environ, NO_COLOR="1")
        try:
            p = subprocess.run([self.exe] + list(args), stdin=subprocess.DEVNULL, capture_output=True,
                               text=True, errors="replace", timeout=HELP_TIMEOUT, env=env)
        except subprocess.TimeoutExpired:
            return 124, "timed out after %ds" % HELP_TIMEOUT
        except OSError as e:
            raise Fatal("cannot run %s: %s" % (self.exe, e))
        return p.returncode, ANSI.sub("", p.stdout + p.stderr)

    def help(self, path):
        if path not in self.cache:
            rc, text = self.run(list(path) + ["--help"])
            self.cache[path] = Help(path, rc, text)
        return self.cache[path]

    def version(self):
        rc, text = self.run(["--version"])
        line = text.strip().splitlines()[0] if text.strip() else "(no output)"
        return line if rc == 0 else "%s (exit %d)" % (line, rc)


def name(path):
    return " ".join(("acli",) + tuple(path))


def shown(f):
    rel = os.path.relpath(f)
    return str(f) if rel.startswith("..") else rel


def resolve(acli, path):
    """Walk the path word by word. Returns (None, notes) where it exists, else (finding, notes)."""
    notes = []
    for i in range(1, len(path) + 1):
        node = path[:i]
        own = acli.help(node)
        if own.own:
            continue
        parent = acli.help(node[:-1])
        if parent.own:
            if node[-1] in parent.subs:
                notes.append("`%s`: %s; `%s --help` lists `%s`, so it stands"
                             % (name(node), own.why(), name(node[:-1]), node[-1]))
                continue
            return ("NO-SUCH-COMMAND", name(node),
                    "`%s` lists no command `%s`" % (name(node[:-1]), node[-1])), notes
        return ("UNCHECKED", name(node),
                "neither it nor its parent decides it: %s, and `%s`: %s"
                % (own.why(), name(node[:-1]), parent.why())), notes
    return None, notes


def written(node, snippets_words):
    """Is the path written in code as a path from the top -- `jira field delete` -- and not as
    the tail of a longer one, as `auth login` is in `acli rovodev auth login`?"""
    k = len(node)
    for toks in snippets_words:
        for i in range(len(toks) - k + 1):
            if tuple(toks[i:i + k]) == node and (i == 0 or toks[i - 1] == "acli" or not WORD.match(toks[i - 1])):
                return True
    return False


def walk_tree(acli, depth):
    """acli's commands, `depth` words deep, in the order its help lists them; notes for gaps."""
    nodes, notes = [], []

    def walk(node):
        h = acli.help(node)
        if not h.own:
            notes.append("`%s`'s commands are not listed: %s" % (name(node), h.why()))
            return
        for sub in h.subs:
            if sub in BUILTINS:
                continue
            child = node + (sub,)
            nodes.append(child)
            if len(child) < depth:
                walk(child)

    walk(())
    return nodes, notes


# --------------------------------------------------------------------------------------------
# The check


def check(files, exe, out):
    """Run the check; write its report to `out`; return the exit code."""
    findings, notes, invs, code_text = [], [], [], []
    for f in files:
        try:
            text = Path(f).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            raise Fatal("cannot read %s: %s" % (f, e))
        shown_file = shown(f)
        for line_no, snippet in snippets(text):
            code_text.append(snippet)
            where = "%s:%d" % (shown_file, line_no)
            try:
                invs.extend(invocations(where, snippet))
            except ValueError as e:
                findings.append(("UNPARSED", where, snippet.strip()[:120], str(e)))
    if not findings and not any(inv.path or inv.flags for inv in invs):
        raise Fatal("found no acli invocation in a code block or code span of: %s" % ", ".join(map(shown, files)))

    if shutil.which(exe) is None:
        raise Fatal("no acli: `%s` is not an executable on PATH or a path" % exe)
    acli = Acli(exe)
    root = acli.help(())
    if not root.own:
        raise Fatal("`%s --help` did not print acli's help: %s" % (exe, root.why()))
    out.write("acli: %s\n" % acli.version())

    for inv in invs:
        bad, path_notes = resolve(acli, inv.path)
        notes.extend(path_notes)
        if bad:
            kind, what, why = bad
            findings.append((kind, inv.where, what, why))
            continue
        h = acli.help(inv.path)
        for flag in inv.flags:
            if flag in ("--help", "-h"):
                continue
            if not h.own:
                findings.append(("UNCHECKED", inv.where, "%s %s" % (name(inv.path), flag),
                                 "its flags cannot be read: %s" % h.why()))
            elif flag not in h.flags:
                findings.append(("NO-SUCH-FLAG", inv.where, "%s %s" % (name(inv.path), flag),
                                 "its help's Flags define no %s" % flag))

    seen = set()
    for kind, where, what, why in findings:
        if (kind, where, what) in seen:
            continue
        seen.add((kind, where, what))
        out.write("%s: %s: `%s` -- %s\n" % (kind, where, what, why))
    paths = {inv.path for inv in invs}
    nflags = sum(len(inv.flags) for inv in invs)
    out.write("checked %d acli invocations (%d command paths, %d flag uses) in %s\n"
              % (len(invs), len(paths), nflags, ", ".join(map(shown, files))))
    out.write("drift: %d finding(s)\n" % len(seen) if seen else "no drift\n")

    mentioned = set()
    for path in paths:
        for i in range(1, len(path) + 1):
            mentioned.add(path[:i])
    nodes, tree_notes = walk_tree(acli, TREE_DEPTH)
    words = [snippet.split() for snippet in code_text]
    unmentioned = [node for node in nodes
                   if node not in mentioned and not (len(node) >= 2 and written(node, words))]
    out.write("\nCommands acli lists, %d levels deep, that the files never mention "
              "(informational; never fails): %d\n" % (TREE_DEPTH, len(unmentioned)))
    for node in unmentioned:
        out.write("  %s\n" % name(node))
    all_notes = list(dict.fromkeys(notes + tree_notes))
    if all_notes:
        out.write("\nNotes:\n")
        for note in all_notes:
            out.write("  %s\n" % note)
    return 1 if seen else 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--acli", default="acli", help="the acli binary (default: acli on PATH)")
    ap.add_argument("--selftest", action="store_true", help="run the self-test and exit")
    ap.add_argument("files", nargs="*", help="markdown files (default: the plugin's SKILL.md and README.md)")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    files = [Path(f) for f in args.files] or [ROOT / f for f in DEFAULT_FILES]
    try:
        return check(files, args.acli, sys.stdout)
    except Fatal as e:
        sys.stdout.flush()
        print("check-acli-drift: cannot run: %s" % e, file=sys.stderr)
        return 2


# --------------------------------------------------------------------------------------------
# Self-test: a fake acli on PATH, built at run time, answering --help the way acli 1.3.42 does.

FAKE_ACLI = r'''#!@PYTHON@
import json, os, sys
spec = json.load(open(os.environ["FAKE_ACLI_SPEC"]))
args = sys.argv[1:]
if args in (["--version"], ["-v"]):
    print(spec["version"])
    sys.exit(0)
words = [a for a in args if a not in ("--help", "-h")]
node, path = spec["tree"], []
for w in words:
    if w.startswith("-"):
        print("✗ Error: unknown flag: " + w)
        sys.exit(1)
    if w in node.get("sub", {}):
        node = node["sub"][w]
        path.append(w)
        continue
    if not path:
        print('✗ Error: unknown command "%s" for "acli"' % w)
        sys.exit(1)
    break  # like acli: an unknown word below the top prints the parent's help, exit 0
if node.get("help_fails"):
    print("✗ Error: " + node["help_fails"])
    sys.exit(1)
full = " ".join(["acli"] + path)
subs = node.get("sub", {})
print(node.get("short", "A fake command."))
print()
print("Usage:")
print("  %s [command]" % full if subs else "  %s %s[flags]" % (full, node["args"] + " " if node.get("args") else ""))
print()
if node.get("examples"):
    print("Examples:")
    print(node["examples"])
    print()
main = [k for k, v in subs.items() if not v.get("additional")]
extra = [k for k, v in subs.items() if v.get("additional")]
if main:
    print("Available Commands" if not path else "Available Commands:")  # acli 1.3.42: no colon at the top
    for k in main:
        print("  %-12s %s" % (k, subs[k].get("short", "A fake command.")))
    print()
if not path:
    print("Additional Commands:")
    for k in extra + ["help"]:
        print("  %-12s %s" % (k, "Help about any command" if k == "help" else "A fake command."))
    print()
def flags(rows):
    for short, long, desc in rows:
        lead = ("-%s, " % short) if short else "    "
        first, *more = desc.split("\n")
        print("  %s--%-18s %s" % (lead, long, first))
        for line in more:  # a description's continuation lines, as acli's view --fields has
            print(" " * 26 + line)
print("Flags:")
flags(node.get("flags", []) + [["h", "help", "Show help for command"]])
if node.get("global_flags"):
    print()
    print("Global Flags:")
    flags(node["global_flags"])
print()
if subs:
    print('Use "%s [command] --help" for more information about a command.' % full)
'''

FAKE_SPEC = {
    "version": "acli version 9.9.9-selftest",
    "tree": {
        "flags": [["v", "version", "version for acli"]],
        "sub": {
            "admin": {"sub": {"user": {"sub": {"list": {}}}}},
            "auth": {"sub": {"login": {"flags": [["", "web", "Authenticate using a web browser"]]}}},
            "jira": {"sub": {
                "workitem": {"sub": {
                    "comment": {"sub": {
                        "create": {
                            "flags": [["b", "body", "Comment body"],
                                      ["F", "body-file", "Plain text file with the body"],
                                      ["e", "edit-last", "Edit the last comment from the same author"],
                                      ["", "filter", "Filter ID of work items to comment"],
                                      ["", "jql", "JQL query for work items to comment"],
                                      ["k", "key", "A list of work item keys to comment"]],
                            "examples": "# Comment on every match, confirming\n"
                                        "$ acli jira workitem comment create --jql \"project = TEAM\" --body x --yes",
                        },
                        "list": {"flags": [["k", "key", "Work item key"]]},
                    }},
                    "search": {
                        "flags": [["", "count", "Number of work items in the search"],
                                  ["", "from-json", "Read the query from a JSON file\n--legacy-query is gone; use this"],
                                  ["j", "jql", "JQL query to search for work items"],
                                  ["", "json", "Generate a JSON output"]],
                        "global_flags": [["", "profile", "Profile to use"]],
                    },
                    "view": {"args": "[key]", "flags": [["", "json", "Generate a JSON output"]]},
                    "edit": {"flags": [["k", "key", "Work item keys"], ["y", "yes", "Confirm edit without prompting"]]},
                    "attachment": {"sub": {"list": {}}},
                }},
                "field": {"sub": {"delete": {}, "create": {}}},
                "dashboard": {"sub": {"search": {}}},
            }},
            "rovodev": {
                "help_fails": "to get started, authenticate your Atlassian account",
                "sub": {
                    "auth": {"sub": {"login": {"flags": [["e", "email", "User email"],
                                                         ["", "token", "Read token from standard input"]]}}},
                    "run": {"help_fails": "to get started, authenticate your Atlassian account"},
                },
            },
            "feedback": {"additional": True},
        },
    },
}

GREEN_DOC = '''---
name: fixture
description: Use acli for Jira. Requires acli to be installed and authenticated.
---

# Fixture

`acli` must be installed and authenticated (`acli --version` to check).
acli to be installed and authenticated: prose, which never names a command.

For Rovo Dev use `acli rovodev ...` -- it has its own `acli rovodev auth login`.
Irreversible: `jira field delete`.

  ```bash
  acli jira workitem search --jql "project = X" --count          # count first, then --yes
  acli jira workitem search --jql "project = X" --json | jq --raw-output '.[].key'
  acli jira workitem view <issue_id> --json
  acli jira workitem comment create --key "<k>" --body "--yes"
  acli jira workitem search --profile=work --from-json q.json
  echo "$TOKEN" | acli rovodev auth login \\
      --email "<you>@example.com" --token
  $ acli jira workitem edit --key "A-1" -y
  ```
'''

# name: (document, exit code, [(kind, text the finding line must hold), ...] -- all of them, no more)
RED_CASES = {
    "an unknown word below the top, which acli answers with the parent's help and exit 0": (
        "```\nacli jira workitem bogus --key K\n```\n", 1,
        [("NO-SUCH-COMMAND", "`acli jira workitem bogus`")]),
    "an unknown top-level command, in an inline code span": (
        "Run `acli jiraa workitem search` first.\n", 1,
        [("NO-SUCH-COMMAND", "`acli jiraa`")]),
    "a flag named only in an example, and one only in another flag's description": (
        "```\nacli jira workitem comment create --jql \"p = X\" --body-file c.txt --yes   # after approval\n"
        "acli jira workitem search --legacy-query x\n```\n", 1,
        [("NO-SUCH-FLAG", "`acli jira workitem comment create --yes`"),
         ("NO-SUCH-FLAG", "`acli jira workitem search --legacy-query`")]),
    "a prefix of a defined flag, and an undefined short flag": (
        "```\nacli jira workitem comment create --key K --edit\nacli jira workitem edit --key K -q\n```\n", 1,
        [("NO-SUCH-FLAG", "`acli jira workitem comment create --edit`"),
         ("NO-SUCH-FLAG", "`acli jira workitem edit -q`")]),
    "a bad flag on a continuation line, reported at the line the command starts on": (
        "text\n\n```\necho x | acli jira workitem search \\\n    --jql q --bogus-flag\n```\n", 1,
        [("NO-SUCH-FLAG", "fixture.md:4: `acli jira workitem search --bogus-flag`")]),
    "a second invocation after &&": (
        "```\nacli jira workitem search --count && acli jira bogus\n```\n", 1,
        [("NO-SUCH-COMMAND", "`acli jira bogus`")]),
    "a flag on a command whose help does not print, and a command under one": (
        "```\nacli rovodev --model x\nacli rovodev run\n```\n", 1,
        [("UNCHECKED", "`acli rovodev --model`"), ("UNCHECKED", "`acli rovodev run`")]),
    "an unbalanced quote on an acli line": (
        "```\nacli jira workitem search --jql \"project = X\n```\n", 1,
        [("UNPARSED", "fixture.md:2:")]),
}


def selftest():
    failures = []
    work = Path(tempfile.mkdtemp(prefix="acli-drift-selftest."))
    try:
        bindir = work / "bin"
        bindir.mkdir()
        fake = bindir / "acli"
        fake.write_text(FAKE_ACLI.replace("@PYTHON@", sys.executable), encoding="utf-8")
        fake.chmod(0o755)
        spec = work / "spec.json"
        spec.write_text(json.dumps(FAKE_SPEC), encoding="utf-8")
        emptybin = work / "empty"
        emptybin.mkdir()
        here = Path(__file__).resolve()

        def run(doc, path_dirs):
            case_dir = Path(tempfile.mkdtemp(dir=work))
            (case_dir / "fixture.md").write_text(doc, encoding="utf-8")
            env = dict(os.environ, FAKE_ACLI_SPEC=str(spec), PATH=os.pathsep.join(path_dirs))
            p = subprocess.run([sys.executable, str(here), "fixture.md"], cwd=case_dir, env=env,
                               capture_output=True, text=True, timeout=120)
            return p.returncode, p.stdout + p.stderr

        def finding_lines(output):
            return [ln for ln in output.splitlines() if ln.split(":", 1)[0] in KINDS]

        def expect(case, cond, why, output):
            if cond:
                return True
            failures.append("%s: %s\n%s" % (case, why, "    " + output.replace("\n", "\n    ")))
            return False

        system_path = os.environ.get("PATH", "")
        fake_path = [str(bindir), system_path]

        # Green: prose, a help that fails, comments, pipes, quoted values, continuation lines.
        case = "green: every command and flag exists; prose, comments and pipes are not read as acli's"
        rc, output = run(GREEN_DOC, fake_path)
        ok = expect(case, rc == 0, "exit %d, want 0" % rc, output)
        ok = ok and expect(case, not finding_lines(output), "findings on correct content", output)
        ok = ok and expect(case, "acli: acli version 9.9.9-selftest" in output, "no acli version line", output)
        ok = ok and expect(case, "no drift" in output, "no `no drift` line", output)
        listed = [ln.strip() for ln in output.splitlines() if ln.startswith("  acli ")]
        for want in ("acli admin", "acli admin user", "acli admin user list", "acli auth", "acli auth login",
                     "acli feedback", "acli jira dashboard", "acli jira dashboard search",
                     "acli jira workitem attachment", "acli jira field create"):
            ok = ok and expect(case, want in listed, "unmentioned list lacks `%s`" % want, output)
        for unwanted in ("acli help", "acli jira", "acli jira workitem", "acli jira workitem comment",
                         "acli jira workitem attachment list", "acli rovodev", "acli jira field",
                         "acli jira field delete"):
            ok = ok and expect(case, unwanted not in listed, "unmentioned list holds `%s`" % unwanted, output)
        ok = ok and expect(case, "`acli rovodev`'s commands are not listed" in output,
                           "no note that rovodev's commands could not be listed", output)
        if ok:
            print("ok %s" % case)

        for case, (doc, want_rc, wants) in RED_CASES.items():
            rc, output = run(doc, fake_path)
            got = finding_lines(output)
            ok = expect(case, rc == want_rc, "exit %d, want %d" % (rc, want_rc), output)
            ok = ok and expect(case, len(got) == len(wants), "%d findings, want %d" % (len(got), len(wants)), output)
            for kind, text in wants:
                ok = ok and expect(case, any(ln.startswith(kind + ":") and text in ln for ln in got),
                                   "no %s finding holding %s" % (kind, text), output)
            if ok:
                print("ok %s" % case)

        case = "vacuous: files holding no acli invocation exit 2, never 0"
        rc, output = run("Prose about acli, with `--jql` and `acli` alone.\n", fake_path)
        if expect(case, rc == 2, "exit %d, want 2" % rc, output):
            print("ok %s" % case)

        case = "no acli on PATH exits 2"
        rc, output = run(GREEN_DOC, [str(emptybin)])
        if expect(case, rc == 2 and "no acli" in output, "exit %d, want 2 naming no acli" % rc, output):
            print("ok %s" % case)
    finally:
        shutil.rmtree(work, ignore_errors=True)

    if failures:
        for f in failures:
            print("FAIL %s" % f)
        print("check-acli-drift selftest: %d failure(s)" % len(failures))
        return 1
    print("check-acli-drift selftest: all cases pass")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
