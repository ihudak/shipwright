#!/usr/bin/env python3
"""check-inline-python.py [--root <repository>] | --selftest -- every inline Python program a plugin's text runs is isolated.

Python started on a program from its command line (-c) or from stdin (-, <<, <) looks for each module it imports in the
working folder first. A command typed in a cloned repository that holds a json.py then runs that file, with nothing to
show for it. -I leaves the folder, the PYTHON* variables and the user's own site-packages out. -X utf8 has the program
read its arguments and stdin as UTF-8 under any locale, as the texts it compares them with are read; PYTHONUTF8 would
too, but -I ignores it. So each such program opens with one lead, `python3 -I -X utf8`, in that order.

The scan covers each text file of each plugin under plugins/, hooks included, but its scripts/ folder, whose files are
run by path, and CHANGELOG.md, which is history. docs-workflows' backlog-lines.py holds that plugin to the same lead by a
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

Prints `<file>:<line>: <the text>` for each program without the lead, then a line that counts them. Exit 0 where each has
it, 1 where one has not or where the scan finds no program at all, 2 on a wrong call. Standard library only, Python 3.11
or newer.
"""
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
WINDOW = 400  # characters read after a python for its flags; no lead is near that long
# What stands before a python that a pipe feeds: |, |&, and an env with its settings.
FED = re.compile(r'\|&?%s*(?:(?:[\w./-]*/)?env%s+)?(?:\w+=\S*%s+)*"?(?:[\w./-]*/)?$' % (BLANK, BLANK, BLANK))
QUOTED = re.compile(r"""'[^']*'|"(?:[^"\\]|\\.)*\"""")
TARGET = r"(?!\()[^\s<>|;&)`]+"
OWN = frozenset(("unittest",))  # the standard library's modules that are given the working folder's on purpose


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


def check(root):
    found, bare = 0, 0
    for path, text in texts(root):
        for line, run, led in programs(text):
            found += 1
            if not led:
                bare += 1
                print("%s:%d: %s" % (path, line, run if len(run) <= 120 else run[:117] + "..."))
    if not found:
        print("check-inline-python: no inline program found under %s, so nothing was checked" % os.path.join(root, "plugins"))
        return 1
    print("check-inline-python: %d inline programs, %d without `%s`" % (found, bare, LEAD))
    return 1 if bare else 0


# --- self-test: each row is a text and, for each program in it, whether it opens with the lead ----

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
        expect("a tree whose one program is led", said(), (0, ["check-inline-python: 1 inline programs, 0 without `%s`" % LEAD]))
        where = ["plugins/a/%s" % n for n in ("README.md", "agents/a.md", "commands/deep/c.md", "docs/d.md", "hooks/h.sh",
                                              "reference-parts/r/p.md", "references/r.md", "skills/s/SKILL.md", "skills/s/scripts/x.py")]
        for name in where:
            put(name, b"\xff one\n" + bad)
        expect("one in each kind of file", said(), (1, ["%s:2: %s" % (n, bad.decode().strip()) for n in where]
                                                    + ["check-inline-python: 10 inline programs, 9 without `%s`" % LEAD]))
    print("check-inline-python selftest: %s" % ("FAIL (%d)" % failed if failed else "PASS (%d rows)" % len(ROWS)))
    return 1 if failed else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    if len(sys.argv) not in (1, 3) or len(sys.argv) == 3 and sys.argv[1] != "--root":
        print("usage: check-inline-python.py [--root <repository>] | --selftest", file=sys.stderr)
        sys.exit(2)
    sys.exit(check(sys.argv[2] if len(sys.argv) == 3 else os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir)))
