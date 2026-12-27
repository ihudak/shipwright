#!/usr/bin/env python3
"""check-inline-python.py [--root <repository>] | --selftest -- every inline Python program a plugin's text runs is isolated,
every script a plugin ships reads its arguments as UTF-8, no markdown of a plugin shows a path or a search word in a
command between double quotes, and the scripts that ask the disk about a name's other spelling do it by one text.

Python started on a program from its command line (-c) or from stdin (-, <<, <) looks for each module it imports in the
working folder first. A command typed in a cloned repository that holds a json.py then runs that file, with nothing to
show for it. -I leaves the folder, the PYTHON* variables and the user's own site-packages out. -X utf8 has the program
read its arguments and stdin as UTF-8 under any locale, as the texts it compares them with are read; PYTHONUTF8 would
too, but -I ignores it. So each such program opens with one lead, `python3 -I -X utf8`, in that order.

The scan for programs covers each text file of each plugin under plugins/, hooks included, but its scripts/ folder, whose
files are run by path, and CHANGELOG.md, which is history. docs-workflows' backlog-lines.py holds that plugin to the same lead by a
test of its own (case_inline_programs_utf8); a lead that passes there passes here.

A python here is python, python3 or python3.<n>, behind a path or not; a shell variable whose name opens with "py" or
holds "python", in either case, with a default or not; or what `command -v python3` or `which python3` finds. It is read with what
follows on its line, a line continuation as a blank, a quote round a flag as none, a list's `", "` as a blank, and each
redirection but the one that gives stdin left out. A program is what the flags lead to by -c (a cluster that ends in
one, as -Bc, too), - or a <, what a pipe feeds a python with nothing after it, and -m of a module of the standard
library, which is looked for in the working folder first as well. A prose name of the form, as in "a `python3 -c`
program", counts, since the next reader copies it. Not a program, and passed over:
  - python3 [flags] <path>, <(...) among them: the script's own folder is searched, not the working one
  - python3 -m <module> of no standard library, and -m unittest: looked for in the working folder on purpose, as a
    project's tests are
  - python3 --version, -V, --help, -h: nothing is imported
  - python3 <word>, a placeholder in the text's own notation and not a redirection, </tag> and < 3.12
What this cannot see: a program run by another tool's option (uv run -) or xargs; one whose python stands behind a
variable of another name; one another program builds and runs; and one a command's text describes in words alone. And
prose that writes a lower-case python and then a lone dash is taken for one: reword it.

A script is run by its path with neither flag, from over nine hundred places, and Python before 3.15 decodes its arguments
by the locale's codec: under one that is not UTF-8, a name that is not ASCII never equals the same name read from a file or
from git. So each script in a plugin's scripts/ or references/ folder that opens with a #! line or has an
`if __name__ == "__main__":` holds START, character for character, once, after its docstring and its imports and before
anything else: under such a codec it starts itself again
under -X utf8, with the bytes its arguments came in. Decoding sys.argv again would not do: open() encodes a path by the
same codec. Nor would sys.orig_argv, which some codecs (GBK, Big5, EUC-JP, EUC-KR) cannot turn back into the bytes;
/proc/self/cmdline holds them. orig_argv only says how many of its words are Python's, since a program that starts Python for
another, ld.so say, can stand before them. Python 3.9 has none, and there every word but the first is taken: started so, under
a codec that is not UTF-8, a script stops on 3.9 with Python's own error. Where there is no /proc, as on macOS, the codec is UTF-8 whatever the locale. An explicit -X utf8=0 is kept.

One program stands in many texts: the path test of workflows-core's read-only-repos section 10, which each command carries at
its own call. So each quoted program that prints `stopped at %r`, or resolves its first argument by that program's own
`o.realpath(sys.argv[1])`, is the one that section holds, character for character. A copy that does neither is not seen as one.
One function stands in several programs too, `def below(p, top)`, which asks the disk where a path lies: it has one text in each,
less the blanks its program is set in by. scripts/selftests/text_paths_selftest.py runs these programs and the path test.

One rule stands in several scripts, since a plugin carries its own: a path spelled with its accents the other way counts only where
the disk finds the very same file by it, asked at each folder on the way. Its functions, _one, _alike, _spellings and _forms, are
each held to one text in every script that holds an _alike; a script without one, as adoc-page.py, whose _one takes more, is not
looked at.

A path or a search word in a command is somebody's own, and a shell runs what a name holds where it stands between double quotes. An
agent that runs a line puts the value in for its <placeholder>, so a command shows such a one in single quotes: '<path>',
"$SPECS_PATH"/'<path>', '<ref>:./<path>' (workflows-core's run-flags, section 9). OPEN finds a double-quoted word that is
one by its placeholder's last word (path, file, folder, clone, terms, keyword and the others NAMED holds), alone or behind
a variable, a ref or a folder. Passed over: a word after `: `, `, `, `[`, `@` or a single quote, which is JSON's, a list's or
a file mention's, one after two blanks, which is git's own output, and what the run itself names, OURS. It reads such a
word between double quotes in markdown, and nothing else.

Prints `<file>:<line>: <the text>` for each program without the lead, `<file>: <what>` for each script without START,
`<file>:<line>: ...` for each path test unlike the section's and each path or search word between double quotes, `<files>: its
def <function> is not the one of <file>` for each function of that rule that has two texts, and for `below`, then a line that counts each kind. Exit 0 where each has its own, 1 where one has not or where the scan finds no program or no
script at all, 2 on a wrong call. Standard library only, Python 3.11 or newer.
"""
import ast
import os
import re
import subprocess
import sys
import tempfile

LEAD = "python3 -I -X utf8"
BLANK = r"(?:[ \t]|\\\n)"
NAME = r"python3?(?:\.\d+)?"
VARIABLE = r'\$(?:(?i:py|\w*python)\w*|\{(?i:py|\w*python)\w*(?:[:#%%/?=+-][^}\n]*)?\})"?'
FOUND = r'\$\((?:command -v|which|type -P) +%s *\)"?' % NAME
PYTHON = re.compile(r"""(?:%s|%s|\b%s)(?=(?:%s|["'],\s*["'])+["']?[-<>\d&]|["']?[<>]|%s*(?:$|[;)`&|"']))"""
                    % (FOUND, VARIABLE, NAME, BLANK, BLANK), re.MULTILINE)
LED = re.compile(r"python3 -I -X utf8(?=[ `\"')]|$)")
PATH_TEST = re.compile(r"'(import [^'\n]*(?:stopped at %r|\bo\.realpath\(sys\.argv\[1\]\))[^'\n]*)'")
SECTION = os.path.join("plugins", "workflows-core", "references", "read-only-repos.md")  # the text that owns the path test
BELOW = re.compile(r"(?:^|(?<='))([ \t]*)(def below\(.*\n(?:\1[ \t]+.*\n)+)", re.M)
ALIKE = "\ndef _alike(root, a, b):\n"
SHARED = re.compile(r"^(def (?:_one\(a, b\)|_alike\(root, a, b\)|_spellings\(root, path\)|_forms\(root, path\))):\n((?:[ \t].*\n|\n(?=[ \t]))+)", re.M)
WINDOW = 400  # characters read after a python for its flags; no lead is near that long
# What stands before a python that a pipe feeds: |, |&, and an env with its settings.
FED = re.compile(r'\|&?%s*(?:(?:[\w./-]*/)?env%s+)?(?:\w+=\S*%s+)*"?(?:[\w./-]*/)?$' % (BLANK, BLANK, BLANK))
QUOTED = re.compile(r"""'[^']*'|"(?:[^"\\]|\\.)*\"""")
TARGET = r"(?!\()[^\s<>|;&)`]+"
OWN = frozenset(("unittest",))  # the standard library's modules that are given the working folder's on purpose
# The last word of a placeholder that stands for a path or a search word, with what a text writes before and after it.
NAMED = (r"(?:[\w'$-]+ ){0,4}?(?:path|file\d?|terms?|pattern|(?:[\w-]+-)?keyword|exact-string-the-doc-uses|feature-name|folder|dir|directory|repo|repo_path|clone|root|top|level|document|(?:arch|docs|vale|repo)_root|docs_repo_path|"
         r"[\w-]+\.md|BRD-dir|PRD-dir|prd_dir|slice|slice-dir|feature-folder|unit_folder|basename|[FPQp])(?:, [^<>\"\n]+| relative to \$SPECS_PATH)?")
OURS = r"<(?:writable path|the check file|scratch file|script dir|the script's path|the directory|the working directory|new path)>|<(?:run )?folder>/scratch"
OPEN = re.compile(r"""(?<![:,\[@] )(?<![:,\[@'\\])(?<!  )"(?!%s)(?:\$\{?\w+\}?/|\./|(?:HEAD|<[^<>"\n]+>)\^?:(?:\./)?|(?:<[^<>"\n]+>|[\w.-]+)/)*"""
                  r"""<%s>(?:[/.][^"\s<>]*(?:<[^<>"\n]+>[^"\s<>]*)*)?\"""" % (OURS, NAMED))
START = '''\
# Python before 3.15 reads its arguments by the locale's codec. Under one that is not UTF-8, start again in UTF-8 mode with
# the bytes they came in (every script holds this block as it stands: scripts/check-inline-python.py).
if __name__ == "__main__" and sys.getfilesystemencoding() != "utf-8" and "utf8" not in sys._xoptions:
    try:
        with open("/proc/self/cmdline", "rb") as _words:
            _words = _words.read().split(b"\\0")  # Python 3.9 has no orig_argv: all but the first word are its own there
        os.execv(sys.executable, [sys.executable, "-X", "utf8"] + _words[-len(getattr(sys, "orig_argv", _words[1:])):-1])
    except (AttributeError, OSError, TypeError, ValueError):
        pass  # the script runs as it is
'''


def programs(text):
    """[(line, the text from the python on, whether it opens with the lead)] for each inline program."""
    out = []
    for m in PYTHON.finditer(text):
        run = text[m.start():m.end() + WINDOW]
        run = re.sub(r"""(["'],)\s*\n\s*(?=["'])""", r"\1 ", run)  # a list broken over lines
        run = re.sub(BLANK + "*\\\\\n" + BLANK + "*", " ", run).split("\n")[0]
        rest = re.sub(r"""["'],\s*["']""", " ", run[len(m[0]):])
        before = text[text.rfind("\n", 0, m.start()) + 1:m.start()]
        row = before.lstrip().startswith("|") and before.count("|") > 1  # a table's
        fed = not row and bool(FED.search(text, max(0, m.start() - 160), m.start()))
        if _program(re.sub(r"[ \t]+", " ", rest), fed):
            out.append((text.count("\n", 0, m.start()) + 1, run, bool(LED.match(run))))
    return out


def _program(rest, fed):
    """Whether what follows a python on its line, blanks single, hands it a program; <fed>: a pipe leads into it."""
    if re.match(r" ?(?:</\w+>|<=? ?\d)", rest):  # a tag's end, a version
        return False
    # A quoted word is one word, and what it holds no redirection, save a quoted flag.
    rest = QUOTED.sub(lambda m: m[0][1:-1] if re.fullmatch(r"-[\w-]+", m[0][1:-1]) else "Q", rest)
    rest = re.sub(r"<([A-Za-z][^<>./\n]*[^\s<>])>", r"\1", rest)  # <the script>, in the text's own notation
    # What a here-document, a here-string or a file gives on stdin; then every other redirection: 2>/dev/null, >out, 2>&1.
    rest, given = re.subn(r"(?<![\w<])0?(?:<<-? ?|<<< ?|< ?)%s" % TARGET, "", rest)
    rest = re.sub(r"(?<![\w<])(?:\d*|&)>{1,2}(?:&\d|&-| ?%s)" % TARGET, "", rest)
    fed = fed or bool(given)
    words = iter(re.findall(r"[^\s`]+|`", rest))
    for word in words:
        word = word.strip("'\"")
        module = re.fullmatch(r"-[A-Za-z]*?m(.*)", word) if not word.startswith(("-X", "-W")) else None
        if word in ("-X", "-W"):
            next(words, None)
        elif module and "c" not in word[:word.index("m")]:
            name = (module[1] or next(words, "")).split(".")[0].strip("'\")`")
            return name in sys.stdlib_module_names and name not in OWN
        elif word == "-" or re.fullmatch(r"-[A-Za-z]*c['\"$]?.*", word) and not word.startswith(("-X", "-W")):
            return True
        elif word in ("-V", "-VV", "-h", "--version", "--help"):
            return False
        elif not word.startswith("-"):
            return fed and word[:1] in ("", "`", ";", ")", "|", "&")
    return fed


def texts(root):
    """(path, text) for each text file the scan covers, in order."""
    plugins = os.path.join(root, "plugins")
    for folder, names, files in os.walk(plugins):
        names.sort()
        inside = os.path.relpath(folder, plugins).split(os.sep)
        if len(inside) == 1 and inside != ["."]:
            names[:] = [n for n in names if n != "scripts"]
        for name in sorted(files):
            path = os.path.join(folder, name)
            if name == "CHANGELOG.md" or os.path.islink(path):
                continue
            with open(path, "rb") as fh:
                raw = fh.read()
            if b"\0" not in raw:
                yield os.path.relpath(path, root), raw.decode("utf-8", "replace")


def scripts(root):
    """(path, what is wrong with its START or None) for each script a plugin's scripts/ or references/ folder holds that is
    run by its path."""
    plugins = os.path.join(root, "plugins")
    for plugin in sorted(os.listdir(plugins)) if os.path.isdir(plugins) else ():
        for at, names, files in (step for folder in ("scripts", "references") for step in os.walk(os.path.join(plugins, plugin, folder))):
            names.sort()
            for name in sorted(files):
                path = os.path.join(at, name)
                if name.endswith(".py"):
                    with open(path, encoding="utf-8") as fh:
                        text = fh.read()
                    if text.startswith("#!") or re.search(r"""(?m)^if __name__\s*==\s*["']__main__["']""", text):
                        own = os.path.relpath(path, root)
                        yield own, _start(text)


def _start(text):
    held = text.count("\n" + START)
    if held != 1:
        return "holds the start in UTF-8 mode %s" % ("%d times" % held if held else "nowhere")
    body = ast.parse(text).body
    first = next(n for i, n in enumerate(body) if not isinstance(n, (ast.Import, ast.ImportFrom)) and (i or not isinstance(n, ast.Expr)))
    if first.lineno != text[:text.index(START)].count("\n") + 1 + START[:START.index("if ")].count("\n"):
        return "does more than import before the start in UTF-8 mode"
    if not {"os", "sys"} <= {a.name for n in body[:body.index(first)] if isinstance(n, ast.Import) for a in n.names if not a.asname}:
        return "imports os or sys only after the start in UTF-8 mode"
    return None


def check(root):
    found, bare, tests, shown = 0, 0, [], 0
    apart = {}  # {a function: {its text: the files that hold it}}: one rule in each program that asks the disk about a spelling
    for path, text in texts(root):
        for m in OPEN.finditer(text) if path.endswith(".md") else ():
            shown += 1
            print("%s:%d: a path or a search word in a command between double quotes: %s" % (path, text.count("\n", 0, m.start()) + 1, m[0]))
        for m in BELOW.finditer(text):
            whole = re.sub("(?m)^" + m[1], "", m[2])
            apart.setdefault("def below(p, top)", {}).setdefault(whole, []).append("%s:%d" % (path, text.count("\n", 0, m.start(2)) + 1))
        tests += [(path, text.count("\n", 0, m.start()) + 1, m[1]) for m in PATH_TEST.finditer(text)]
        for line, run, led in programs(text):
            found += 1
            if not led:
                bare += 1
                print("%s:%d: %s" % (path, line, run if len(run) <= 120 else run[:117] + "..."))
    if not found:
        print("check-inline-python: no inline program found under %s, so nothing was checked" % os.path.join(root, "plugins"))
        return 1
    print("check-inline-python: %d inline programs, %d without `%s`" % (found, bare, LEAD))
    shipped = list(scripts(root))
    for path, wrong in shipped:
        if wrong:
            print("%s: %s" % (path, wrong))
    unready = sum(1 for _, wrong in shipped if wrong)
    if not shipped:
        print("check-inline-python: no script found in any plugin's scripts or references folder, so none was checked")
    else:
        print("check-inline-python: %d scripts, %d without the start in UTF-8 mode" % (len(shipped), unready))
    for path, _ in shipped:
        with open(os.path.join(root, path), encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        if ALIKE in text:
            for name, body in SHARED.findall(text):
                apart.setdefault(name, {}).setdefault(body, []).append(path)
    apart = {name: held for name, held in apart.items() if len(held) > 1}
    for name, held in sorted(apart.items()):
        print("%s: its %s is not the one of %s" % (", ".join(min(held.values(), key=len)), name, max(held.values(), key=len)[0]))
    owned = {program for path, _, program in tests if path == SECTION}
    unlike = [(path, line) for path, line, program in tests if len(owned) != 1 or program not in owned]
    for path, line in unlike:
        print("%s:%d: a path test that is not the one %s holds" % (path, line, SECTION))
    if tests:
        print("check-inline-python: %d path tests, %d unlike the one in %s" % (len(tests), len(unlike), SECTION))
    print("check-inline-python: %d paths or search words in a command between double quotes" % shown)
    return 1 if bare or unready or not shipped or unlike or shown or apart else 0


# --- self-test: each row of ROWS is a text and, for each program in it, whether it opens with the lead ----

ROWS = (
    ("python3 -I -X utf8 -c 'import json'", [True]),
    ('x=$(python3 -I -X utf8 -c "import json")', [True]),
    ("python3 -I -X utf8 - \"$SPECS_PATH\" <<'EOF'\nEOF", [True]),
    ("python3 \\\n  -I -X utf8 -c 'import json'", [True]),
    ("python3 -I \\\n  -X utf8 -c 'import json'", [True]),
    ("tests it by a `python3 -I -X utf8 -c` program", [True]),
    ("python3 -c 'import json'", [False]),
    ("a `python3 -c` program", [False]),
    ("python3 -I -c 'import json'", [False]),           # an argument is read by the locale's codec
    ("python3 -X utf8 -c 'import json'", [False]),      # the working folder is searched
    ("python3 -X utf8 -I -c 'import json'", [False]),   # one lead, one order
    ("python3 -I  -X utf8 -c 'import json'", [False]),
    ("python3 -B -c 'import json'", [False]),
    ("python3 -Bc 'import json'", [False]),
    ("python3 -c'import json'", [False]),
    ("python3 -W ignore -c 'import json'", [False]),
    ("python3 - <<'EOF'\nimport json\nEOF", [False]),
    ("python3 <<'EOF'\nimport json\nEOF", [False]),
    ("python3<<'EOF'\nimport json\nEOF", [False]),
    ("python3 < prog.py", [False]),
    ("python3 <prog.py", [False]),
    ("cat prog.py | python3 -", [False]),
    ("python3 \\\n  -c 'import json'", [False]),
    ("python3\t-c 'import json'", [False]),
    ("python -c 'import json'", [False]),
    ("python3.13 -I -X utf8 -c 'import json'", [False]),  # another python than the one the run tested for
    ("/usr/bin/python3 -c 'import json'", [False]),
    ('"$PYTHON" -c "import json"', [False]),
    ("${py3} -c 'import json'", [False]),
    ("python3 -I -X utf8 -c '1' && python3 -c 'import json'", [True, False]),
    ("cat prog.py | python3", [False]),
    ("cat prog.py | python3 -I -X utf8", [True]),
    ("x=$(cat prog.py | python3)", [False]),
    ("cat prog.py | python3 -u && echo done", [False]),
    ("cat prog.py | /usr/bin/python3; echo", [False]),
    ("python3 2>/dev/null <<'EOF'\nimport json\nEOF", [False]),
    ("python3 >out <<'EOF'\nimport json\nEOF", [False]),
    ("python3 -u 2>/dev/null <<'EOF'\nimport json\nEOF", [False]),
    ("python3 &>/dev/null -c 'import json'", [False]),
    ("python3 <prog.py >out.json", [False]),
    ("python3 <prog.py>out.json", [False]),
    ("python3 -m json.tool", [False]),
    ("python3 -I -X utf8 -m json.tool", [True]),
    ('"${PYTHON:-python3}" -c "import json"', [False]),
    ("$(command -v python3) -c 'import json'", [False]),
    ("python3 '-c' 'import json'", [False]),
    ('["python3", "-c", "import json"]', [False]),
    ('cat f | "$PYTHON"', [False]),
    ("cat f |& python3", [False]),
    ("cat f | env X=1 python3", [False]),
    ("cat f | python3 | sort", [False]),
    ("python3 -W 'ignore a' -c 'import json'", [False]),
    ("python3 -Bm json.tool", [False]),
    ("python3 0<prog.py", [False]),
    ("python3 >\"$dir/a b\" <<'EOF'\nimport json\nEOF", [False]),
    ("python3 <<< 'import json'", [False]),
    ('["python3",\n  "-c", "import json"]', [False]),
    # No program, or none from the working folder.
    ('python3 "${CLAUDE_PLUGIN_ROOT}/scripts/run-state.py" peek', []),
    ("python3 -I <path> rebuild --specs <root>", []),
    ("python3 <script> check", []),
    ("python3 -I '<path>/register.py' -c x", []),
    ("python -m pytest -q", []),
    ("python3 -I -m pytest -c setup.cfg", []),
    ("what `python3 --version` prints", []),
    ("python3 -V", []),
    ("under `python3 -I` the folder is left out", []),
    ("command -v python3 &>/dev/null || exit 0", []),
    ('python-version: "3.12"', []),
    ("Run it with python3, which the image ships.", []),
    ('cp -c "$copy" -', []),
    ("python3 -m unittest discover", []),
    ("python3 <(printf 'import json')", []),            # a path, /dev/fd/<n>, whose folder is searched
    ("python3 \"<the script's path>\" --specs x", []),
    ("python3 '<the plugin>/scripts/x.py' check 2>&1", []),
    ('python3 "$script" 2>/dev/null', []),
    ("the test needs Python < 3.15", []),
    ("on a python <3.11 it fails", []),
    ("Python - the language", []),
    ("<td>python</td>", []),
    ("| tool | python3 | needed |", []),
    ("| tool | python3", []),
    ("python3 <script>.py", []),
    ('python3 </dev/null "$script"', []),
    ("python3 <the plugin root>/scripts/x.py", []),
    ('"command": "python3"', []),
    ("type python3;", []),
    ("whether `python3` is there", []),
)


# Each row is a text and the paths and search words between double quotes that OPEN finds in it; WORDS has a row of its own each.
WORDS = ("path", "file", "file1", "term", "terms", "pattern", "keyword", "claim-keyword", "schema-id-or-keyword", "exact-string-the-doc-uses",
         "feature-name", "folder", "dir", "directory", "repo", "repo_path", "clone", "root", "top", "level", "document", "arch_root", "docs_root",
         "vale_root", "repo_root", "docs_repo_path", "prd.md", "BRD-dir", "PRD-dir", "prd_dir", "slice", "slice-dir", "feature-folder", "unit_folder",
         "basename", "F", "P", "Q", "p", "that top level")
PATHS = tuple(('grep -rn -- "<%s>"' % w, ['"<%s>"' % w]) for w in WORDS) + (
    ('qmd search "<terms>"', ['"<terms>"']),
    ('wc -l < "<repo_path>/<path>"', ['"<repo_path>/<path>"']),
    ('git -C "<repo>" show "<ref>:./<path>"', ['"<repo>"', '"<ref>:./<path>"']),
    ('test -h "$SPECS_PATH/<path>/prd.md"', ['"$SPECS_PATH/<path>/prd.md"']),
    ('test -h "${SPECS_PATH}/<that folder>"', ['"${SPECS_PATH}/<that folder>"']),
    ('git ls-tree HEAD -- "./<the PRD folder, relative to $SPECS_PATH>/"', ['"./<the PRD folder, relative to $SPECS_PATH>/"']),
    ('git show "HEAD:./<its path>"', ['"HEAD:./<its path>"']),
    ('python3 x.py --brd "<BRD-dir>" --out="<the file>"', ['"<BRD-dir>"', '"<the file>"']),
    ('x=$(cat "<file>"); (cd "<the child\'s folder>" && ls)', ['"<file>"', '"<the child\'s folder>"']),
    ("wc -l < '<repo_path>/<path>'", []),
    ("test -h \"$SPECS_PATH\"/'<path>'", []),
    ('git -C "$SPECS_PATH" show "<default-ref>"', []),
    ('{"path": "<path>", "of": ["<file>"]}', []),
    ('Skill(skill: "a:b", args: "<path>")', []),
    ('run it with @"<path>"', []),
    ("run-state.py set files.plan_file '\"<path>\"'", []),
    ('R  "<old path>" -> "<new path>"', []),
    ('git -C "<writable path>" status; cat "<folder>/scratch/a.txt"', []),
    ('"The edited files are in <the folder>, in no repository."', []),
)


def selftest():
    failed = 0

    def expect(name, got, want):
        nonlocal failed
        if got != want:
            failed += 1
            print("FAIL %s: %r, not %r" % (name, got, want))

    for text, want in ROWS:
        expect(repr(text), [led for _, _, led in programs(text)], want)
        if text.startswith("|"):  # a table's row, which only a line of its own is
            continue
        # Neither what stands before it nor what follows on the next line changes the answer, and the line is its own.
        moved = programs("one\n- **Two.** `" + text + "`, three\npython3 four\n")
        expect("in prose, " + repr(text), [led for _, _, led in moved], want)
        expect("the line of " + repr(text), [line for line, _, _ in moved][:1], [2] if want else [])
    for text, want in PATHS:
        expect("paths in " + repr(text), [m[0] for m in OPEN.finditer("one\n- `" + text + "`, two\n")], want)
    with tempfile.TemporaryDirectory(prefix="inline-python-") as tmp:
        def put(name, data):
            path = os.path.join(tmp, *name.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(data)

        def said(root=tmp):
            """(exit code, what it printed), the check run as CI runs it."""
            r = subprocess.run([sys.executable, os.path.abspath(__file__), "--root", root], capture_output=True, text=True)
            return r.returncode, r.stdout.splitlines()

        bad = b"python3 -c 'import json'\n"
        expect("a tree with no plugin", said()[0], 1)
        for name in ("plugins/a/scripts/x.py", "plugins/a/CHANGELOG.md", "elsewhere/x.md"):
            put(name, bad)
        put("plugins/a/pic.png", b"\0" + bad)
        expect("a tree with no program in scope", said()[0], 1)
        put("plugins/a/commands/ok.md", b"python3 -I -X utf8 -c 'import json'\n")
        led = "check-inline-python: 1 inline programs, 0 without `%s`" % LEAD
        none = "check-inline-python: 0 paths or search words in a command between double quotes"
        expect("a tree whose one program is led, with no script", said(),
               (1, [led, "check-inline-python: no script found in any plugin's scripts or references folder, so none was checked", none]))
        put("plugins/a/scripts/x.py", ('"""class A"""\nimport os\nimport sys\n\n%s\nif __name__ == "__main__":\n'
                                       '    print("python3 -c 1")\n' % START).encode())
        put("plugins/a/scripts/module.py", b"def f():\n    pass\n")
        for name, text in (("guard", b'if __name__=="__main__":\n    pass\n'), ("shebang", b"#!/usr/bin/env python3\nprint(1)\n")):
            put("plugins/a/scripts/%s.py" % name, text)
            expect("a script known by its %s" % name, said()[1][1:-2], ["plugins/a/scripts/%s.py: holds the start in UTF-8 mode nowhere" % name])
            os.remove(os.path.join(tmp, "plugins", "a", "scripts", name + ".py"))
        put("plugins/a/references/deep/x.py", b"#!/usr/bin/env python3\nprint(1)\n")
        expect("a script in a references folder", said()[1][1:-2], ["plugins/a/references/deep/x.py: holds the start in UTF-8 mode nowhere"])
        os.remove(os.path.join(tmp, "plugins", "a", "references", "deep", "x.py"))
        expect("one led program and one script that starts in UTF-8 mode", said(),
               (0, [led, "check-inline-python: 1 scripts, 0 without the start in UTF-8 mode", none]))
        copy = b"`python3 -I -X utf8 -c 'import os; print(\"stopped at %r\" % 1)' x`\n"
        put("plugins/a/commands/ok.md", copy)
        count = "check-inline-python: %d path tests, %d unlike the one in " + SECTION
        unlike = "plugins/a/commands/ok.md:1: a path test that is not the one %s holds" % SECTION
        expect("a path test no section owns", (said()[0], said()[1][2:]), (1, [unlike, count % (1, 1), none]))
        put(SECTION.replace(os.sep, "/"), b"one\n" + copy)
        expect("a path test like the section's", (said()[0], said()[1][2:]), (0, [count % (2, 0), none]))
        put("plugins/a/commands/ok.md", copy.replace(b"% 1", b"%  1"))
        expect("a path test unlike it", (said()[0], said()[1][2:]), (1, [unlike, count % (2, 1), none]))
        put("plugins/a/commands/ok.md", b"`python3 -I -X utf8 -c 'import os, sys; o = os.path; print(o.realpath(sys.argv[1]))' x`\n")
        expect("one that prints another word", (said()[0], said()[1][2:]), (1, [unlike, count % (2, 1), none]))
        put("plugins/a/commands/ok.md", b"`python3 -I -X utf8 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' x`\n")
        expect("a program that is no path test", (said()[0], said()[1][2:]), (0, [count % (1, 0), none]))
        os.remove(os.path.join(tmp, SECTION))
        put("plugins/a/commands/ok.md", b"python3 -I -X utf8 -c 'import json'\n")
        where = ["plugins/a/%s" % n for n in ("README.md", "agents/a.md", "commands/deep/c.md", "docs/d.md", "hooks/h.sh",
                                              "reference-parts/r/p.md", "references/r.md", "skills/s/SKILL.md", "skills/s/scripts/x.py")]
        for name in where:
            put(name, b"\xff one\n" + bad)
        expect("one in each kind of file", said(), (1, ["%s:2: %s" % (n, bad.decode().strip()) for n in where]
                                                    + ["check-inline-python: 10 inline programs, 9 without `%s`" % LEAD,
                                                       "check-inline-python: 1 scripts, 0 without the start in UTF-8 mode", none]))
        for name in where:
            os.remove(os.path.join(tmp, *name.split("/")))
        rule = ("\ndef _one(a, b):\n    return a\n\n\ndef _alike(root, a, b):\n    x = a\n\n    return x == b\n\n\ndef _spellings(root, path):\n    return [path]\n"
                "\n\ndef _forms(root, path):\n    return [path]\n\n\nLATER = 1\n")
        held = {n: "plugins/%s/scripts/%s.py" % (n[0], n) for n in ("a1", "a2", "b1")}
        for name in held.values():
            put(name, ("import os\nimport sys\n\n" + START + rule).encode())
        put("plugins/a/scripts/other.py", ("import os\nimport sys\n\n" + START + "\ndef _one(a, b):\n    return b\n").encode())
        expect("one rule in one text, and a script without it", (said()[0], said()[1][2:]), (0, [none]))
        for name, was, now in (("_one(a, b)", "return a\n", "return a  # b\n"), ("_alike(root, a, b)", "return x == b", "return x != b"),
                               ("_spellings(root, path)", "[path]\n\n\ndef _forms", "[path, path]\n\n\ndef _forms"), ("_forms(root, path)", "[path]\n\n\nLATER", "path\n\n\nLATER"),
                               (None, "LATER = 1", "LATER = 2")):
            put(held["b1"], ("import os\nimport sys\n\n" + START + rule.replace(was, now)).encode())
            line = ["%s: its def %s is not the one of %s" % (held["b1"], name, held["a1"])] if name else []
            expect("one rule, its %s in two texts" % name, (said()[0], said()[1][2:]), (1 if name else 0, line + [none]))
        for name in [*held.values(), "plugins/a/scripts/other.py"]:
            os.remove(os.path.join(tmp, *name.split("/")))
        lies = "def below(p, top):  # one\n%s    return p\n%s"
        texts_ = {"plugins/a/commands/ok.md": "", "plugins/a/agents/a.md": "       ", "plugins/b/references/r.md": "    "}
        for name, blanks in texts_.items():
            put(name, ("python3 -I -X utf8 -c 'import json\n" + blanks + lies % (blanks, blanks) + "print(1)'\n").encode())
        expect("one function in three programs, each set in as it stands", (said()[0], said()[1][2:]), (0, [none]))
        put("plugins/b/references/r.md", ("python3 -I -X utf8 -c 'import json\n" + (lies % ("", "")).replace("return p", "return top") + "print(1)'\n").encode())
        expect("one function, in two texts", (said()[0], said()[1][2:3]), (1, ["plugins/b/references/r.md:2: its def below(p, top) is not the one of plugins/a/agents/a.md:2"]))
        put("plugins/b/references/r.md", ("python3 -I -X utf8 -c '" + (lies % ("", "")).replace("return p", "return top") + "print(1)'\n").encode())
        expect("one that opens the program", (said()[0], said()[1][2:3]), (1, ["plugins/b/references/r.md:1: its def below(p, top) is not the one of plugins/a/agents/a.md:2"]))
        for name in list(texts_)[1:]:
            os.remove(os.path.join(tmp, *name.split("/")))
        put("plugins/a/commands/ok.md", b"python3 -I -X utf8 -c 'import json'\n")
        put("plugins/a/hooks/h.sh", b'cat "<path>"\n')
        put("plugins/a/commands/ok.md", b"python3 -I -X utf8 -c 'import json'\nRead\nit: `cat -- \"<path>\"`.\n")
        expect("a path between double quotes, in a script and in a text", (said()[0], said()[1][:1] + said()[1][-1:]),
               (1, ['plugins/a/commands/ok.md:3: a path or a search word in a command between double quotes: "<path>"', none.replace(" 0 ", " 1 ")]))
        main = 'if __name__ == "__main__":\n    pass\n'
        for name, text, want in (
                ("nowhere", "import os\nimport sys\n\n" + main, "holds the start in UTF-8 mode nowhere"),
                ("changed", "import os\nimport sys\n\n" + START.replace("utf8", "utf-8") + main, "holds the start in UTF-8 mode nowhere"),
                ("twice", "import os\nimport sys\n\n" + START + "\n" + START + main, "holds the start in UTF-8 mode 2 times"),
                ("late", "import os\nimport sys\nHERE = 1\n\n" + START + main, "does more than import before the start in UTF-8 mode"),
                ("no os", "import sys\n\n" + START + main, "imports os or sys only after the start in UTF-8 mode"),
                ("more imports after", "import os\nimport sys\n\n" + START + "\nimport json\n" + main, None)):
            expect("a script, " + name, _start(text), want)
        started(put, tmp, expect)
    print("check-inline-python selftest: %s" % ("FAIL (%d)" % failed if failed else "PASS (%d rows)" % (len(ROWS) + len(PATHS))))
    return 1 if failed else 0


def started(put, tmp, expect):
    """START at work: under a codec that is not UTF-8 a script reads each argument, a path to open among them, as the text its
    bytes are in UTF-8, keeps an empty one, its flags, its stdin and its exit code, and is started again once; under -X utf8=0
    it runs as it is. In each locale this machine has whose codec Python does not read as UTF-8, one of each codec, and
    under C with Python's own way out of it switched off, which every machine has. And the same without sys.orig_argv, as on
    Python 3.9."""
    body = START + r"""
raw = lambda text: text.encode("utf-8", "surrogateescape").decode("latin-1")
held = raw(open(sys.argv[1], encoding="utf-8").read()) if os.path.exists(sys.argv[1]) else "no file"
os.write(1, ascii([[raw(a) for a in sys.argv[1:]], held, raw(sys.stdin.read()), sys.flags.utf8_mode, sys.flags.isolated]).encode())
sys.exit(7)
"""
    put("s/x.py", ("import os\nimport sys\n\n" + body).encode())
    put("s/old.py", ("import os\nimport sys\n\nif hasattr(sys, 'orig_argv'):\n    del sys.orig_argv\n\n" + body).encode())
    name = "caf\u00e9 \u041f\u0440\u0438 \u4e2d.txt"
    put("s/" + name, name.encode())
    env = {k: v for k, v in os.environ.items() if not k.startswith(("LC_", "LANG", "PYTHON"))}
    env.update(PYTHONCOERCECLOCALE="0", PYTHONUTF8="0")
    try:
        listed = subprocess.run(["locale", "-a"], capture_output=True, timeout=30).stdout.decode("ascii", "replace").split()
    except (OSError, subprocess.SubprocessError):
        listed = []
    legs = {}
    for loc in ["C"] + [n for n in listed if n not in ("C", "POSIX") and not re.search(r"utf-?8", n, re.I)]:
        said = subprocess.run([sys.executable, "-c", "import sys; print(sys.getfilesystemencoding())"], env=dict(env, LC_ALL=loc),
                              capture_output=True, text=True).stdout.strip()
        if said and said != "utf-8":  # empty where Python knows no codec for it, and starts no program at all
            legs.setdefault(said, loc)
    path = os.path.join(tmp, "s", name)
    raw = lambda text: text.encode().decode("latin-1")
    want = lambda isolated: (7, ascii([[raw(path), "", raw(name)], raw(name), raw(name), 1, isolated]).encode())
    for codec, loc in sorted(legs.items()):
        for flags, script in (([], "x.py"), (["-I"], "x.py"), (["-X", "utf8=0"], "x.py"), ([], "old.py"), (["-I", "-B"], "old.py")):
            r = subprocess.run([sys.executable, *flags, os.path.join(tmp, "s", script), path, "", name], input=name.encode(),
                               env=dict(env, LC_ALL=loc), capture_output=True, timeout=60)
            got = (r.returncode, r.stdout)
            if flags[-1:] == ["utf8=0"]:
                expect("under %s (%s), -X utf8=0 kept" % (loc, codec), got != want(0), True)
            else:
                expect("%s under %s (%s), started with %s" % (script, loc, codec, flags), got, want(1 if flags else 0))
    print("check-inline-python selftest: START was run under %s" % (", ".join("%s (%s)" % (legs[c], c) for c in sorted(legs)) or
                                                                    "no codec but UTF-8, which is all this machine has"))


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    if len(sys.argv) not in (1, 3) or len(sys.argv) == 3 and sys.argv[1] != "--root":
        print("usage: check-inline-python.py [--root <repository>] | --selftest", file=sys.stderr)
        sys.exit(2)
    sys.exit(check(sys.argv[2] if len(sys.argv) == 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir)))
