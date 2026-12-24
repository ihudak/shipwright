# The self-test of backlog-lines.py, which `backlog-lines.py --selftest` runs, and which is neither run nor imported by
# itself: _load_selftest reads it into that script's own namespace, whose names its cases use and replace. It stands in a
# file of its own since Python compiles the script whole at each call a command makes of it, and this is the larger part.
# No string stands first here: it would replace the script's docstring, which cases read.

BF_PATH = os.path.join(HERE, os.pardir, "references", "docs-audit", "backlog-format.md")
FH_PATH = os.path.join(HERE, os.pardir, "references", "finish-and-handoff.md")
VIS_PATH = os.path.join(HERE, os.pardir, "references", "docs-workflow", "visibility.md")
DW_PATH = os.path.join(HERE, os.pardir, "commands", "docs-write.md")
DV_PATH = os.path.join(HERE, os.pardir, "commands", "docs-verify.md")
DC_PATH = os.path.join(HERE, os.pardir, "commands", "docs-capture.md")
DA_PATH = os.path.join(HERE, os.pardir, "commands", "docs-audit.md")
BR_PATH = os.path.join(HERE, os.pardir, "references", "docs-iteration", "backlog-run.md")
# ARGV-LOCALE: the lead of every inline program in docs-workflows' commands, references, agents, skills and hooks --
# python3 in isolated mode and in UTF-8 mode, so a program decodes its arguments as UTF-8 whatever the locale, as it
# reads its files. Each case finds a program in a command's or a reference's bytes by INLINE_LEAD and runs it with
# INLINE_FLAGS, as its command does; case_inline_programs_utf8 holds every program in those files to the lead.
INLINE_FLAGS = ("-I", "-X", "utf8")
INLINE_LEAD = "python3 %s -c '" % " ".join(INLINE_FLAGS)
UB_PATH = os.path.join(HERE, os.pardir, "references", "docs-iteration", "unit-brief.md")
WC_PATH = os.path.join(HERE, os.pardir, "agents", "walkthrough-composer.md")
BF_LEAD = "**The line shape a backlog run reads.**"
WALK_LEAD = "**The shape a walkthrough is read in.**"
# The image-slot comment's opening, page text a program matches: unit-brief section 3.3's step 5 gives the comment, and
# docs-verify.md's slot program finds it on a page by this opening.
SLOT_COMMENT = "<!-- docs-image-slot: "
# The rule for when a walkthrough step states a claim, with what an instruction's own effect is, held in two copies:
# unit-brief section 2.1 and walkthrough-composer's Method step 3. Each copy runs from STATES_LEAD to the first
# STATES_END after it, and holds EFFECT_LEAD, the own effect's definition, once.
STATES_LEAD = "**A step states a claim**"
EFFECT_LEAD = "**An instruction's own effect**"
STATES_END = "and states the instruction all the same."
MINI = ("schema_version: 1\n"                          # 1
        "units:\n"                                     # 2
        "  - id: U-001\n"                              # 3
        "    title: \"Place an order\"\n"              # 4
        "    roles: [customer]\n"                      # 5
        "    status: missing             # missing|drafted\n"  # 6
        "    page_path: null\n"                        # 7
        "    blocked_by: []\n"                         # 8
        "threshold: 2\n")                              # 9
DRAFTED = MINI.replace("status: missing", "status: drafted")
STATUS6 = "    status: missing             # missing|drafted\n"
WALK8 = "    walkthrough: null\n"
MINI_W = MINI.replace("    page_path: null\n", "    page_path: null\n" + WALK8)  # the entry is lines 3 to 9


def _bprot(text):
    """`text`, a backlog, with an IGNORE_LINE directly above each top-level key but PLAIN_TOP's that lacks one."""
    eol = "\r\n" if "\r\n" in text else "\n"
    return re.sub(r"(?m)(?<!%s)^(?!(?:%s):)(?=[a-z_]+:)" % (re.escape(IGNORE_LINE + eol), "|".join(PLAIN_TOP)),
                  IGNORE_LINE + eol, text)


def _edited(first, last, changed, protected=("units", "threshold")):
    """edit's object: over MINI and its like, which hold no comment, it writes one above each of `protected`."""
    return {"first": first, "last": last, "changed": changed, "protected": list(protected)}


class _Fail(Exception):
    pass


def _eq(got, want, what=""):
    if got != want:
        raise _Fail("%s: got %r, want %r" % (what, got, want))


def _true(cond, what):
    if not cond:
        raise _Fail(what)


def _bf_sample():
    """BF section 1's schema block, verbatim: the text between its ```yaml fence and the fence closing it."""
    with open(BF_PATH, encoding="utf-8") as fh:
        text = fh.read()
    section = text.split("\n## 1. The schema\n", 1)[1]
    return section.split("\n```yaml\n", 1)[1].split("\n```\n", 1)[0] + "\n"


def _put(top, data):
    d = os.path.join(top, BACKLOG_DIR)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, BACKLOG_NAME), "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def _get(top):
    with open(os.path.join(top, BACKLOG_DIR, BACKLOG_NAME), "rb") as fh:
        return fh.read()


def _fx(cwd, *args, date=None):
    """A fixture's git command, its stdout; HOME is the case's empty directory, so no user configuration is read. A
    `date` (seconds since the epoch) fixes the author and committer dates, for a fixture whose shape turns on them."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({"GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"})
    if date is not None:
        env.update({"GIT_AUTHOR_DATE": "@%d +0000" % date, "GIT_COMMITTER_DATE": "@%d +0000" % date})
    r = subprocess.run(["git", "-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid",
                        "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false",
                        "-c", "maintenance.auto=false", *args], cwd=cwd, env=env, check=True, stdin=subprocess.DEVNULL, capture_output=True)
    return r.stdout.decode("utf-8", "replace")


def _repo(tmp, data, name="top", branch="main"):
    """A git repository at <tmp>/<name> whose one commit holds the backlog `data`."""
    top = os.path.join(tmp, name)
    os.makedirs(top)
    _fx(top, "init", "-q", "-b", branch)
    _put(top, data)
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "backlog")
    return top


def _branch_with(top, name, data, start="main", date=None):
    """A branch `name` cut from `start` whose one commit, dated `date` where one is given, sets the backlog to `data`
    (None removes it); HEAD stays."""
    head = _fx(top, "symbolic-ref", "--short", "HEAD").strip()
    _fx(top, "switch", "-q", "-c", name, start)
    if data is None:
        _fx(top, "rm", "-q", BACKLOG_PATH)
    else:
        _put(top, data)
        _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "backlog on a branch", date=date)
    _fx(top, "switch", "-q", head)


def _call(argv):
    """(exit code, stdout, stderr) of main(argv), run in this process with _IO reset first."""
    for k in _IO:
        _IO[k] = 0
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


def _obj(out):
    obj = json.loads(out)
    _true(isinstance(obj, dict), "stdout is one JSON object")
    return obj


def _refused(code, out, err, why):
    _eq((code, out, err), (2, "", "backlog-lines: not run (%s)\n" % why), "exit 2")


def _check(top):
    code, out, err = _call(["check", "--repo", top])
    _eq((code, err), (0, ""), "check's exit and stderr")
    return _obj(out)


def _shape(tmp, data, name="top"):
    top = os.path.join(tmp, name)
    _put(top, data)
    return _check(top)


def _out(tmp, data, line, reason, name="top", formatter=False):
    _eq(_shape(tmp, data, name), {"shape": "out", "line": line, "reason": reason, "formatter": formatter}, name)


def _ok(units=1, schema="1", duplicates=(), dup_out=0, ids_out=0, unprotected=("units", "threshold")):
    return {"shape": "ok", "schema_version": schema, "units": units, "duplicates": list(duplicates),
            "duplicates_outside_class": dup_out, "ids_outside_class": ids_out, "unprotected": list(unprotected)}


def _moved(top, *ids, base="main", own_moves=False, records=False):
    argv = ["moved", "--repo", top, "--base", base]
    for i in ids:
        argv += ["--id", i]
    if own_moves:
        argv.append("--own-moves")
    if records:
        argv.append("--records")
    return _call(argv)


def _moved_ok(top, *ids, base="main", own_moves=False, bases=None):
    """moved's object less its `base` member, whose moved and unreadable are checked here: against `bases`, given as
    {"moved": ..., "unreadable": ...}, or, where none is given, against the entries of `moved` and `unreadable` named
    <base> or origin/<base> -- right only where no ref is printed under a base's name, which a case that makes one
    says. base's presumed, why and dropped are not compared here: the cases that make them check them."""
    code, out, err = _moved(top, *ids, base=base, own_moves=own_moves)
    _eq((code, err), (0, ""), "moved's exit and stderr")
    obj = _obj(out)
    _true("base" in obj, "moved prints a base member")
    got = obj.pop("base")
    got = {"moved": got.get("moved"), "unreadable": got.get("unreadable")}
    if bases is None:
        names = (base, "origin/" + base)
        bases = {"moved": {uid: [n for n in refs if n in names] for uid, refs in obj["moved"].items()
                           if any(n in names for n in refs)},
                 "unreadable": [n for n in obj["unreadable"] if n in names]}
    _eq(got, bases, "moved's base member")
    return obj


EDIT_AT = "2026-12-24T09:30:00Z"  # the time _edit's clock gives


def _edit(top, uid, status, page_path=None, frm=None, walkthrough=None, block=None, clear=False):
    argv = ["edit", "--repo", top, "--id", uid, "--status", status]
    for flag, value in (("--page-path", page_path), ("--from", frm), ("--walkthrough", walkthrough),
                        ("--block", block)):
        if value is not None:
            argv += [flag, value]
    if clear:
        argv.append("--clear-stale-reason")
    return _with("_utc_now", lambda: EDIT_AT, lambda: _call(argv))


# ---- the shape ----

def case_bf_sample_in_shape(tmp):
    """BF section 1's own schema, read from the reference itself, is in shape: one unit, schema_version 1."""
    _eq(_shape(tmp, _bf_sample()), _ok(units=1, schema="1", unprotected=()))


def case_crlf_ok(tmp):
    _eq(_shape(tmp, _bf_sample().replace("\n", "\r\n")), _ok(units=1, schema="1", unprotected=()))


def case_byte_order_mark(tmp):
    """E9-8: a byte order mark, which an editor on Windows writes, puts no backlog, walkthrough or record out of its
    shape, and each verb that writes one keeps it, first in the file, a comment above line 1's key after it. One
    anywhere else is no mark."""
    mark = codecs.BOM_UTF8
    for eol in ("\n", "\r\n"):
        name = "crlf" if eol == "\r\n" else "lf"
        data = mark + MINI.replace("schema_version: 1\n", "").replace("\n", eol).encode("utf-8")
        top = _repo(tmp, data, name)
        _eq(_check(top), _ok(schema=None), name)
        _eq(_moved_ok(top, "U-001"), _moved_json({}), name + ": moved")
        code, out, err = _edit(top, "U-001", "drafted")
        _eq((code, err, _obj(out)), (0, "", _edited(2, 7, [5])), name + ": edit")
        _eq(_get(top), mark + _bprot(DRAFTED.replace("schema_version: 1\n", "").replace("\n", eol)).encode("utf-8"),
            name + ": the mark first, then the comment")
        _eq(_check(top), _ok(schema=None, unprotected=()), name + ": read back")
        _wput(top, mark + _ec_example().replace("\n", eol).encode("utf-8"))
        _eq(_wcheck(top), _wok([1, 2], slots=EC_SLOTS, ret=[1, 2]), name + ": a walkthrough")
        code, out, err = _record(top, 1, {"outcome": "confirmed"}, tmp)
        _eq((code, err), (0, ""), name + ": walk-record")
        _true(_wget(top).startswith(mark + b"walkthrough:"), name + ": its mark kept")
        _eq(_stamp(top)[0], 0, name + ": walk-stamp")
        _true(_wget(top).startswith(mark + IGNORE_LINE.encode("ascii")), name + ": the mark before the comment")
        spread = _bare(_ec_files()[1])
        _wput(top, mark + _spread_in(spread, "  - { slot", SPREAD_CAPTURE).replace("\n", eol).encode("utf-8"))
        _eq(_wcheck(top)["mendable"], True, name + ": spread, mendable")
        _eq(_obj(_mend(top)[1]), {"changed": True}, name + ": mended")
        _eq(_wget(top), mark + _ec_files()[1].replace("\n", eol).encode("utf-8"), name + ": mended, its mark kept")
        _rput(top, mark + _ec_record().replace("\n", eol).encode("utf-8"))
        _eq(_rcheck(top)["form"], WRITTEN, name + ": a record, in form")
    _out(tmp, MINI.replace("units:", "\ufeffunits:"), 2, "key", "second-line")
    _out(tmp, "\ufeff\ufeff" + MINI, 1, "key", "twice")


def case_unprotected_named(tmp):
    """check names each top-level key but the three plain ones that has no # prettier-ignore on the line directly above
    it, in file order, and puts no file out of shape for one: Prettier obeys the comment line nearest the key alone,
    whole, so another comment between, or a word more on it, protects nothing."""
    data = _bf_sample()
    keys = ["sources", "surfaces", "units", "tutorial_candidates", "coverage", "threshold"]
    _eq(data.count("\n%s\n" % IGNORE_LINE), len(keys), "the sample's comments")
    for key in keys:
        pair = "\n%s\n%s:" % (IGNORE_LINE, key)
        _eq(data.count(pair), 1, key + "'s comment, directly above it")
        for name, above in (("none", ""), ("another", IGNORE_LINE + "\n# a note\n"), ("more", IGNORE_LINE + " here\n"),
                            ("indented", "  " + IGNORE_LINE + "\n"), ("blank", IGNORE_LINE + "\n\n")):
            _eq(_shape(tmp, data.replace(pair, "\n%s%s:" % (above, key)), key + "-" + name),
                _ok(unprotected=[key]), key + ", " + name)
        _eq(_shape(tmp, data.replace(pair, "\n# a note" + pair), key + "-above"), _ok(unprotected=()),
            key + ", a comment above the comment")
    _eq(_shape(tmp, data.replace(IGNORE_LINE + "\n", ""), "bare"), _ok(unprotected=keys), "none protected")
    _eq(_shape(tmp, "units: []\nnotes: x\n", "first-line"), _ok(units=0, schema=None, unprotected=["units", "notes"]),
        "a key on line 1, and a key the schema does not have")
    _eq(_shape(tmp, "units: []\n" + IGNORE_LINE, "last-line"), _ok(units=0, schema=None, unprotected=["units"]),
        "a comment on the last line protects no key on the first")
    _eq(_shape(tmp, IGNORE_LINE + "\nunits: []\n", "line-2"), _ok(units=0, schema=None, unprotected=()), "on line 2")


def case_formatter_form_told(tmp):
    """The two forms in which Prettier leaves a line of the backlog that puts it out of shape are told from a line out
    of shape for the same reason in no such form. Each spread text is what Prettier 2.8.8 and 3.10.3 both wrote for the
    one-line item, at a line width it passes: quoted-below and quoted-folded under proseWrap always, the others under
    its default."""
    src, title, roles = "schema_version: 1\nsources:\n%s" + MINI.split("\n", 1)[1], "    title: \"Place an order\"\n", \
        "    roles: [customer]\n"
    for name, data, line, reason in (
            ("flow-item", src % "  - {\n      repo: a,\n      path: /w/a,\n    }\n", 3, "unclosed-flow"),
            ("flow-item-crlf", (src % "  - {\n      repo: a,\n    }\n").replace("\n", "\r\n"), 3, "unclosed-flow"),
            ("flow-below", MINI.replace("threshold: 2\n", "coverage:\n  user:\n    { tutorial: \"0/2\" }\n"), 11,
             "continuation"),
            ("flow-below-spread", MINI.replace(roles, "    roles:\n      [\n        customer,\n      ]\n"), 6,
             "continuation"),
            ("quoted-below", MINI.replace(title, "    title:\n      \"Place an order\"\n"), 5, "continuation"),
            ("quoted-folded", MINI.replace(title, "    title:\n      \"Place an\n      order\"\n"), 5, "continuation"),
            ("plain-below", MINI.replace(STATUS6, "    type:\n      how-to # user: a\n      # engineering: b\n"
                                         + STATUS6), 7, "continuation"),
            ("top-below", MINI.replace("threshold: 2\n", "threshold:\n  2 # x\n  # y\n"), 10, "continuation"),
            # a hand's, left half written, which no YAML reader takes: the stop's *mend the line it names first*
            ("unfinished", MINI.replace(roles, "    roles: [\n"), 5, "unclosed-flow")):
        _out(tmp, data, line, reason, name, formatter=True)
    for name, data, line, reason in (
            ("flow-by-hand", MINI.replace(roles, "    roles: [customer,\n      admin]\n"), 5, "unclosed-flow"),
            ("flow-crossed", MINI.replace(roles, "    roles: [customer}\n"), 5, "unclosed-flow"),
            ("flow-crossed-open", MINI.replace(roles, "    roles: [a}[\n"), 5, "unclosed-flow"),
            ("flow-comment", MINI.replace(roles, "    roles: [ # see [\n"), 5, "unclosed-flow"),
            ("mapping-in-value", MINI.replace(title, "    title: Orders: placing one\n"), 4, "continuation"),
            ("wrapped", MINI.replace(title, "    title: Place an\n      order\n"), 5, "continuation"),
            ("level", MINI.replace(title, "    title:\n    order\n"), 5, "continuation"),
            ("under-dash", MINI.replace(roles, "    roles:\n      - a\n        b\n"), 7, "continuation"),
            ("second", MINI.replace(roles, "    roles:\n      a: b\n      c\n"), 7, "continuation"),
            ("line-1", "backlog\n", 1, "continuation")):
        _out(tmp, data, line, reason, name)


def case_formatter_stops_pinned(tmp):
    """The three commands whose Phase 0 step 9 reads check give its out-of-shape answer one line, the same but for its
    name, which turns on formatter; and /docs-audit, whose write their line sends the operator to, tests that write by
    check, its shape, its unprotected keys and the ids it holds twice."""
    got = []
    for path, name in ((DW_PATH, "DOCS_WRITE"), (DV_PATH, "DOCS_VERIFY"), (DC_PATH, "DOCS_CAPTURE")):
        with open(path, encoding="utf-8") as fh:
            lines = [ln for ln in fh.read().split("\n") if name + "_BACKLOG_SHAPE" in ln]
        _eq(len(lines), 1, name + "'s stop, once")
        _true('`"formatter": true`' in lines[0], name + "'s stop turns on formatter")
        _true("; where the refresh cannot read the file either, mend the line it names first" in lines[0],
              name + "'s stop cures a file no YAML reader takes")
        got.append(lines[0].replace(name, "<RUN>"))
    _eq(got[1:], got[:1] * 2, "the three stops")
    with open(DA_PATH, encoding="utf-8") as fh:
        phase = fh.read().split("\n## Phase 5 ", 1)[1].split("\n## Phase 5.5 ", 1)[0]
    _eq(phase.count("backlog-lines.py\" check --repo '<top>'"), 1, "/docs-audit's Phase 5 runs check, once")
    for word in ('`"shape": "ok"`', "`duplicates` empty", "`duplicates_outside_class` 0", "`unprotected` empty", "`%s`" % IGNORE_LINE, "carry each comment Phase 0 held",
                 "where `units` is another number"):
        _true(word in phase, "/docs-audit's Phase 5 names " + word)


def case_quoted_scalars_in(tmp):
    data = MINI.replace("    title: \"Place an order\"\n",
                        "    title: 'it''s'\n" + r'    priority_reason: "a \" b"' + "\n"
                        + r'    note: "ends \\"' + "\n")
    _eq(_shape(tmp, data), _ok())


def case_block_scalar_out(tmp):
    """A hand-edited priority_reason block holding a line that looks like an entry."""
    _out(tmp, MINI.replace("    roles: [customer]\n", "    priority_reason: |\n      - id: U-002\n"), 5,
         "block-scalar")


def case_quoted_multiline_out(tmp):
    _out(tmp, MINI.replace("    title: \"Place an order\"\n", "    title: \"Place an\n      order\"\n"), 4,
         "unclosed-quote")
    # In a flow collection a quote opens a quoted scalar only directly after [, {, , or `: `, where both tokenizer
    # families open one; anywhere else outside a plain scalar one family opens a scalar there and the other does not,
    # so the quote is out of shape, closed or not. Inside a plain scalar a quote is the scalar's.
    for name, line in (("after-quote", "    roles: [\"a\"' b]\n"), ("after-closed-quote", "    roles: [\"a\" 'b']\n"),
                       ("after-colon", "    roles: [a, :'b]\n"), ("after-colon-closed", "    roles: [a, :'b']\n"),
                       ("after-dash", "    roles: [- 'b]\n"),
                       ("after-bracket", "    roles: [[a]'b']\n")):
        _out(tmp, MINI.replace("    roles: [customer]\n", line), 5, "unclosed-quote", name)
    for name, line in (("in-plain", "    roles: [it's, a 'b c, x:'y]\n"),
                       ("token-starts", "    roles: [ 'a', \"b\" , ['c'], {d: 'e', f:  \"g\"}]\n")):
        _eq(_shape(tmp, MINI.replace("    roles: [customer]\n", line), name), _ok(), name)


def case_flow_question_out(tmp):
    """A `?` outside quotes in a flow collection is out of shape. libyaml keeps it inside a plain scalar and pure-Python
    PyYAML opens a key there, so a quote after it hides a bracket from one family and not from the other: here libyaml
    reads lines 6 to 9 as one string inside U-001's roles, while a reader taking the quote as a scalar would see a
    second entry, U-002, and edit its status outside any entry a YAML reader knows."""
    data = ("schema_version: 1\n"
            "units:\n"
            "  - id: U-001\n"
            "    status: missing\n"
            "    page_path: null\n"
            "    roles: [a?', [' ]\n"
            "  - id: U-002\n"
            "    status: missing\n"
            "    page_path: null\n"
            "    title: ', ]] # '\n"
            "threshold: 2\n")
    _out(tmp, data, 6, "key", "check")
    top = _repo(tmp, data, "edit")
    code, out, err = _edit(top, "U-002", "drafted", "docs/x.md")
    _eq((code, err), (3, ""), "edit on U-002")
    _eq(_obj(out), {"refused": "shape", "line": 6, "reason": "key"}, "edit on U-002")
    _eq(_get(top), data.encode("utf-8"), "untouched")
    code, out, err = _moved(top, "U-002")
    _refused(code, out, err, WHY_WORKING_SHAPE)
    for name, line in (("mapping", "    roles: {a?', {': 1 }\n"), ("first", "    roles: [?'[']\n"),
                       ("in-plain", "    roles: [what?]\n"), ("after-space", "    roles: [a ?b]\n")):
        _out(tmp, MINI.replace("    roles: [customer]\n", line), 5, "key", name)
    _eq(_shape(tmp, MINI.replace("    title: \"Place an order\"\n", "    title: what? 'yes'\n"), "block"), _ok(),
        "a ? outside a flow collection")


def case_flow_items_out(tmp):
    """E9-6: a flow collection whose items no comma parts, or that holds an empty item, or an entry with two `:`, is no
    YAML, and is out of shape (trailing). What YAML reads stays in: a trailing comma, a key with no value, a quoted key
    with its `:` against the value, and a pair alone in a sequence. A line out for another reason keeps that
    reason."""
    for k, (value, reason) in enumerate((
            ("{ repo: app path: src/a.ts }", "trailing"), ("{ tutorial: \"0/0\" how-to: \"0/1\" }", "trailing"),
            ("[customer,, admin]", "trailing"), ("[, a]", "trailing"), ("{ a: 1,, b: 2 }", "trailing"),
            ("{ a: b: c }", "trailing"), ("[a: b: c]", "trailing"), ("[\"a\" b]", "trailing"), ("[[a] b]", "trailing"),
            ("[[a] [b]]", "trailing"), ("{ a: { b: 1 } c: 2 }", "trailing"), ("[ , ]", "trailing"), ("[{ a: 1 }, , b]", "trailing"),
            ("[\"a\" \"b\"]", "unclosed-quote"), ("[a,, b", "unclosed-flow"), ("[a,, &x]", "anchor"))):
        _out(tmp, MINI.replace("    roles: [customer]\n", "    roles: %s\n" % value), 5, reason, "out%d" % k)
    for k, value in enumerate((
            "[a, b, ]", "{ a: 1, }", "{ a, b: 2 }", "{ \"a\":1, 'b': 2 }", "[a: b, c]", "[a b, c d]", "[]", "{ }",
            "[[a], [b, c]]", "{ a: [1, 2], b: { c: 3 } }", "[{ a: 1 }, { b: }]", "[x:y, a#b, http://x.y/z]", "[ [], {} ]")):
        _eq(_shape(tmp, MINI.replace("    roles: [customer]\n", "    roles: %s\n" % value), "in%d" % k), _ok(), value)


def case_top_key_twice_out(tmp):
    """E9-6: a top-level key given twice, as a merge that kept both sides leaves one, is out of shape at its second line
    (duplicate-key), whatever it holds, an unknown key among them; units: keeps its own word. So every verb that reads
    the backlog names that line, and writes nothing."""
    data = _bf_sample()
    for key in ("schema_version", "generated_at", "sources", "surfaces", "tutorial_candidates", "coverage", "threshold"):
        at = re.search(r"(?m)^%s:" % key, data).start()
        end = re.compile(r"(?m)^(?:# prettier-ignore$|[a-z_]+:|\Z)").search(data, at + 1).start()
        block = data[at:end]
        _out(tmp, data + block, data.count("\n") + 1, "duplicate-key", key)
        _out(tmp, data[:at] + "%s:\n" % key + data[at:], data[:at].count("\n") + 2, "duplicate-key", key + "-first")
    _out(tmp, MINI + "notes: a\nnotes: b\n", 11, "duplicate-key", "unknown")
    _out(tmp, MINI + "units: []\n", 10, "units-twice", "units")
    twice = MINI + "threshold: 3\n"
    top = _repo(tmp, twice, "verbs")
    _edit_refused(top, twice, {"refused": "shape", "line": 10, "reason": "duplicate-key"}, "U-001", "drafted")
    _refused(*_moved(top, "U-001"), WHY_WORKING_SHAPE)


def case_flow_multiline_out(tmp):
    _out(tmp, MINI.replace("    roles: [customer]\n", "    roles: [customer,\n      admin]\n"), 5, "unclosed-flow")
    # A # between a flow's tokens opens a comment to a YAML reader, so the collection goes on to the next line.
    for name, line in (("bracket", "    roles: [#customer]\n"), ("quote", "    roles: [\"a\"#b]\n"),
                       ("comma", "    roles: [a,#b]\n")):
        _out(tmp, MINI.replace("    roles: [customer]\n", line), 5, "unclosed-flow", name)
    _eq(_shape(tmp, MINI.replace("    roles: [customer]\n", "    roles: [a#b, c]\n"), "in-plain"), _ok())


def case_continuation_out(tmp):
    _out(tmp, MINI.replace("    title: \"Place an order\"\n", "    title: Place an\n      order\n"), 5,
         "continuation", "deeper")
    _out(tmp, MINI.replace("    title: \"Place an order\"\n", "    title: Place an\n    order\n"), 5,
         "continuation", "level")


def case_nested_continuation_out(tmp):
    """A deeper `- ` line under a key with a value on its line is that value's plain continuation to a YAML reader --
    status "missing - drafted" -- so it is out of shape, never read as a list under the key."""
    _out(tmp, MINI.replace(STATUS6, STATUS6 + "      - drafted\n"), 7, "continuation")


def case_anchor_alias_tag_tab_out(tmp):
    title = "    title: \"Place an order\"\n"
    for name, line, reason in (("anchor", "    title: &t Place an order\n", "anchor"),
                               ("alias", "    title: *t\n", "alias"),
                               ("tag", "    title: !!str Place an order\n", "tag"),
                               ("tab", "    title:\t\"Place an order\"\n", "tab"),
                               ("flow-anchor", "    title: [&t a]\n", "anchor")):
        _out(tmp, MINI.replace(title, line), 4, reason, name)


def case_control_out(tmp):
    title = "    title: \"Place an order\"\n"
    for name, ch in (("cr", "\r"), ("vt", "\x0b"), ("del", "\x7f"), ("c1-first", "\x80"), ("nel", "\x85"),
                     ("c1-last", "\x9f"), ("ls", "\u2028"), ("ps", "\u2029"), ("fffe", "\ufffe"), ("ffff", "\uffff")):
        _out(tmp, MINI.replace(title, "    title: a%sb\n" % ch), 4, "control", name)
    _out(tmp, MINI + "# the end\r", 10, "control", "cr-at-eof")
    _eq(_shape(tmp, MINI.replace(title, "    title: \"caf\u00e9 \u00a0 \ufffd\"\n"), "printable"), _ok(),
        "printable non-ASCII")


def case_encoding_out(tmp):
    _out(tmp, MINI.encode("utf-8").replace(b"Place an order", b"caf\xe9"), 4, "encoding")


def case_key_out(tmp):
    _out(tmp, MINI.replace(STATUS6, "    \"status\": drafted\n" + STATUS6), 6, "key", "quoted")
    _out(tmp, MINI.replace(STATUS6, "    status : missing\n"), 6, "key", "spaced")
    _out(tmp, MINI.replace(STATUS6, "    ? x\n" + STATUS6), 6, "key", "complex")


def case_second_id_out(tmp):
    _out(tmp, MINI.replace("    roles: [customer]\n", "    id: U-002\n    roles: [customer]\n"), 5, "duplicate-key")


def case_duplicate_status_out(tmp):
    _out(tmp, MINI.replace("    page_path: null\n", "    page_path: null\n    status: drafted\n"), 8,
         "duplicate-key")


def case_column0_entries_out(tmp):
    """units: followed by its entries at column 0, a block sequence at its key's own indent -- and the same inside an
    entry, roles: followed by its items at the entry's key indent."""
    _out(tmp, "schema_version: 1\nunits:\n- id: U-001\n  status: missing\n", 3, "indent")
    _out(tmp, MINI.replace("    roles: [customer]\n", "    roles:\n    - customer\n"), 6, "indent", "in-entry")


def case_nbsp_indent_out(tmp):
    """An entry key indented with U+00A0: after the key indent's spaces, and in place of them."""
    _out(tmp, MINI.replace(STATUS6, "    \u00a0status: missing\n"), 6, "indent", "after")
    _out(tmp, MINI.replace(STATUS6, "\u00a0\u00a0\u00a0\u00a0status: missing\n"), 6, "indent", "instead")


def case_trailing_text_out(tmp):
    _out(tmp, MINI.replace("    title: \"Place an order\"\n", "    title: \"a\" b\n"), 4, "trailing", "quote")
    _out(tmp, MINI.replace("    roles: [customer]\n", "    roles: [a] b\n"), 5, "trailing", "flow")


def case_status_missing_out(tmp):
    _out(tmp, MINI.replace(STATUS6, ""), 3, "status")


def case_status_flow_out(tmp):
    _out(tmp, MINI.replace(STATUS6, "    status: [missing]\n"), 6, "status")


def case_document_start_line_one_only(tmp):
    """BF section 1's `---` as line 1 only: in shape on line 1, a CRLF ending included; out of shape on a later line,
    or with anything after it on line 1 -- so each side of the reader's line-1 test turns a case red."""
    _eq(_shape(tmp, "---\n" + MINI, "first"), _ok(), "line 1")
    _eq(_shape(tmp, "---\r\n" + MINI, "first-crlf"), _ok(), "line 1, CRLF")
    _out(tmp, "schema_version: 1\n---\n" + MINI.split("\n", 1)[1], 2, "continuation", "second")
    _out(tmp, MINI + "---\n", 10, "continuation", "last")
    _out(tmp, "--- x\n" + MINI, 1, "continuation", "first-trailing")


def case_entry_indent_non_id_out(tmp):
    _out(tmp, MINI.replace("threshold: 2\n", "  - title: x\n    status: missing\nthreshold: 2\n"), 9, "entry-opener")


def case_too_large_out(tmp):
    data = MINI.encode("utf-8") + (b"# " + b"x" * 1021 + b"\n") * 8193
    _true(len(data) > SHAPE_CAP, "the fixture is above 8 MiB")
    _out(tmp, data, 0, "too-large")


def case_units_twice_out(tmp):
    _out(tmp, MINI + "units:\n  - id: U-002\n    status: missing\n", 10, "units-twice")


def case_units_flow_out(tmp):
    _out(tmp, "schema_version: 1\nunits: [{id: U-1}]\n", 2, "units-not-block")


def case_units_empty_ok(tmp):
    _eq(_shape(tmp, "schema_version: 1\nunits: []\n"), _ok(units=0, unprotected=["units"]))


def case_under_indent_out(tmp):
    _out(tmp, MINI.replace("threshold: 2\n", " stray: x\nthreshold: 2\n"), 9, "indent", "under-units")
    _out(tmp, MINI.replace("    title: \"Place an order\"\n", "   title: \"Place an order\"\n"), 4, "indent",
         "under-key")


def case_id_quoted_out(tmp):
    _out(tmp, MINI.replace("  - id: U-001\n", "  - id: \"U-001\"\n"), 3, "entry-opener")


def case_duplicate_id(tmp):
    more = "  - id: U-001\n    status: drafted\n  - id: x y\n    status: missing\nthreshold: 2\n"
    _eq(_shape(tmp, MINI.replace("threshold: 2\n", more), "one"), _ok(units=3, duplicates=["U-001"], ids_out=1))
    twice = "  - id: x y\n    status: drafted\n  - id: x y\n    status: missing\nthreshold: 2\n"
    top = os.path.join(tmp, "two")
    _put(top, MINI.replace("threshold: 2\n", twice))
    code, out, err = _call(["check", "--repo", top])
    _eq(_obj(out), _ok(units=3, dup_out=1, ids_out=2), "outside the class")
    _true("x y" not in out + err, "an id outside the class is never printed")


def case_symlink_refused(tmp):
    """A symbolic link at the backlog, or at .dev-workflows, is refused, never followed: exit 2, nothing read."""
    elsewhere = os.path.join(tmp, "elsewhere")
    _put(elsewhere, MINI)
    target = os.path.join(elsewhere, BACKLOG_DIR, BACKLOG_NAME)
    for name, why in (("file", WHY_FILE), ("dir", WHY_DIR)):
        top = _repo(tmp, MINI, name)
        if name == "file":
            os.remove(os.path.join(top, BACKLOG_DIR, BACKLOG_NAME))
            os.symlink(target, os.path.join(top, BACKLOG_DIR, BACKLOG_NAME))
        else:
            os.remove(os.path.join(top, BACKLOG_DIR, BACKLOG_NAME))
            os.rmdir(os.path.join(top, BACKLOG_DIR))
            os.symlink(os.path.join(elsewhere, BACKLOG_DIR), os.path.join(top, BACKLOG_DIR))
        for argv in (["check", "--repo", top], ["moved", "--repo", top, "--base", "main", "--id", "U-001"],
                     ["edit", "--repo", top, "--id", "U-001", "--status", "drafted"]):
            code, out, err = _call(argv)
            _refused(code, out, err, why)
            _eq((_IO["reads"], _IO["writes"]), (0, 0), "%s %s: nothing read or written" % (name, argv[0]))
    _eq(_get(elsewhere), MINI.encode("utf-8"), "the link's target")


def case_not_regular_refused(tmp):
    """A directory or a FIFO at the backlog's path is no regular file: exit 2 at once, nothing read."""
    for name in ("directory", "fifo"):
        top = os.path.join(tmp, name)
        os.makedirs(os.path.join(top, BACKLOG_DIR))
        path = os.path.join(top, BACKLOG_DIR, BACKLOG_NAME)
        os.mkdir(path) if name == "directory" else os.mkfifo(path)
        code, out, err = _call(["check", "--repo", top])
        _refused(code, out, err, WHY_FILE)
        _eq(_IO["reads"], 0, name)


# ---- moved ----

def case_moved_on_branch(tmp):
    seed = _repo(tmp, MINI, "seed")
    up = os.path.join(tmp, "up.git")
    _fx(tmp, "clone", "-q", "--bare", "-c", "maintenance.auto=false", seed, up)
    top = os.path.join(tmp, "top")
    _fx(tmp, "clone", "-q", up, top)
    _branch_with(top, "feat/a", DRAFTED)
    _eq(_moved_ok(top, "U-001"), {"moved": {"U-001": ["feat/a"]}, "unreadable": [], "read": 1, "more": 0,
                                  "names_outside_class": 0}, "on a branch")
    _fx(top, "switch", "-q", "feat/a")  # HEAD's own branch is never examined: the working backlog is its
    _eq(_moved_ok(top, "U-001"), {"moved": {}, "unreadable": [], "read": 0, "more": 0, "names_outside_class": 0},
        "HEAD's branch")
    _fx(top, "switch", "-q", "-c", "ahead", "main")  # a local <base> ahead of origin/<base> is read as the base is
    _fx(top, "switch", "-q", "main")
    _put(top, DRAFTED)
    _fx(top, "commit", "-qam", "unpushed move on main")
    _fx(top, "switch", "-q", "ahead")
    _eq(_moved_ok(top, "U-001")["moved"], {"U-001": ["main", "feat/a"]}, "a local base ahead of its remote")
    _fx(top, "switch", "-q", "main")
    _fx(top, "reset", "-q", "--hard", "origin/main")
    _fx(top, "switch", "-q", "-c", "work")
    _fx(top, "switch", "-q", "main")
    _fx(top, "merge", "-q", "--no-ff", "-m", "merge feat/a", "feat/a")
    _fx(top, "push", "-q", "origin", "main")
    _fx(top, "switch", "-q", "work")
    # work was cut before the merge, so origin/main moved U-001 after work left it: the base names it.
    _eq(_moved_ok(top, "U-001"), {"moved": {"U-001": ["origin/main"]}, "unreadable": [], "read": 0, "more": 0,
                                  "names_outside_class": 0}, "merged into origin/main")


def case_ref_name_outside_class(tmp):
    """A ref whose short name is outside the branch class, docs/#12-orders among them, is read as any ref is, and named
    by OUTSIDE_NAME alone wherever it moved a unit or cannot be read, each time its own entry; names_outside_class
    still counts it."""
    top = _repo(tmp, MINI)
    _branch_with(top, "x$(id)", DRAFTED, date=1700000000)
    _branch_with(top, "docs/#12-orders", DRAFTED, date=1700000100)
    _branch_with(top, "docs/named", DRAFTED, date=1700000200)
    base = {"moved": {}, "unreadable": [], "presumed": {}, "why": {}, "dropped": []}
    for own in (False, True):
        code, out, err = _moved(top, "U-001", own_moves=own)
        _eq((code, err), (0, ""))
        _eq(_obj(out), {"moved": {"U-001": ["docs/named", OUTSIDE_NAME, OUTSIDE_NAME]}, "unreadable": [], "base": base,
                        "read": 3, "more": 0, "names_outside_class": 2})
        _true(not any(s in out + err for s in ("$(", "x$", "#12")), "the names are printed nowhere")
    _branch_with(top, "bad(shape)", MINI.replace("status: missing", "status: Drafted!"), date=1700000300)
    got = _obj(_moved(top, "U-001")[1])
    _eq((got["unreadable"], got["names_outside_class"]), ([OUTSIDE_NAME], 3), "one that cannot be read")


def case_ref_unreadable(tmp):
    top = _repo(tmp, MINI)
    _branch_with(top, "bad-shape",
                 MINI.replace("    roles: [customer]\n", "    priority_reason: |\n      - id: U-002\n"))
    big = DRAFTED + ("# " + "x" * 1021 + "\n") * 1127
    _true(REF_CAP < len(big.encode("utf-8")) < 2 * REF_CAP, "the fixture is about 1.1 MiB")
    _branch_with(top, "big", big)
    _branch_with(top, "twice", DRAFTED.replace("threshold: 2\n", "  - id: U-001\n    status: drafted\nthreshold: 2\n"))
    _branch_with(top, "odd-status", MINI.replace("status: missing", "status: Drafted!"))
    # A committed symbolic link whose target text is itself a backlog moving the unit: git's blob for it is that
    # text, never a file, so it is unreadable and never read as the backlog.
    _fx(top, "switch", "-q", "-c", "linked")
    os.remove(os.path.join(top, BACKLOG_PATH))
    os.symlink(DRAFTED, os.path.join(top, BACKLOG_PATH))
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "a link")
    _fx(top, "switch", "-q", "main")
    res = _moved_ok(top, "U-001")
    _eq(sorted(res["unreadable"]), ["bad-shape", "big", "linked", "odd-status", "twice"])
    _eq((res["moved"], res["read"]), ({}, 5))


def case_absent_not_moved(tmp):
    top = _repo(tmp, MINI)
    _branch_with(top, "gone", None)
    _branch_with(top, "other", MINI.replace("U-001", "U-009"))
    _eq(_moved_ok(top, "U-001"), {"moved": {}, "unreadable": [], "read": 1, "more": 0, "names_outside_class": 0})


def case_twenty_cap(tmp):
    """Under READ_REFS_CAP 20, of 22 refs that each move U-001 the 20 newest are read, and more counts the other two."""
    top = _repo(tmp, MINI)
    _branch_with(top, "b00", DRAFTED)
    tree = _fx(top, "rev-parse", "b00^{tree}").strip()
    main_oid = _fx(top, "rev-parse", "main").strip()
    for k in range(1, 22):
        _fx(top, "branch", "b%02d" % k, _fx(top, "commit-tree", tree, "-p", main_oid, "-m", "b%02d" % k).strip())
    res = _with("READ_REFS_CAP", 20, lambda: _moved_ok(top, "U-001"))
    _eq((res["read"], res["more"], len(res["moved"]["U-001"]), res["unreadable"]), (20, 2, 20, []))


def case_examined_cap(tmp):
    """70 in-class refs, none qualifying -- 35 merged into the base, 35 not merged whose backlog is the merge base's,
    newest first -- so under EXAMINE_CAP 60, 60 are examined, none kept."""
    top = _repo(tmp, MINI)
    main_oid = _fx(top, "rev-parse", "main").strip()
    _fx(top, "switch", "-q", "-c", "side")
    with open(os.path.join(top, "other.txt"), "w", encoding="utf-8") as fh:
        fh.write("not the backlog\n")
    _fx(top, "add", "other.txt")
    _fx(top, "commit", "-qm", "another file")
    side_oid = _fx(top, "rev-parse", "HEAD").strip()
    _fx(top, "switch", "-q", "main")
    _fx(top, "branch", "-q", "-D", "side")
    for k in range(70):
        _fx(top, "update-ref", "refs/heads/m%02d" % k, main_oid if k % 2 else side_oid)
    _eq(_with("EXAMINE_CAP", 60, lambda: _moved_ok(top, "U-001")), {"moved": {}, "unreadable": [], "read": 0, "more": 10, "names_outside_class": 0})


def case_no_base(tmp):
    top = _repo(tmp, MINI, branch="trunk")
    code, out, err = _moved(top, "U-001", base="main")
    _refused(code, out, err, WHY_NO_BASE)


def case_moved_working_refused(tmp):
    """moved compares against the working backlog, so one out of shape, or one not holding an --id once, stops it."""
    top = _repo(tmp, MINI)
    _put(top, MINI.replace("    roles: [customer]\n", "    roles: |\n"))
    code, out, err = _moved(top, "U-001")
    _refused(code, out, err, WHY_WORKING_SHAPE)
    _put(top, MINI)
    code, out, err = _moved(top, "U-001", "U-404")
    _refused(code, out, err, WHY_WORKING_ID)


# ---- edit ----

def case_edit_two_keys(tmp):
    """status and a null page_path changed, every other byte equal, CRLF kept, the diff inside the entry."""
    sample = _bf_sample().replace("docs/guides/place-an-order.md", "null").replace("\n", "\r\n")
    top = _repo(tmp, sample)
    before = _get(top)
    code, out, err = _edit(top, "U-001", "drafted", "docs/guides/new-page.md")
    _eq((code, err), (0, ""), "edit")
    res = _obj(out)
    old = before.split(b"\n")
    st = next(k for k, ln in enumerate(old) if ln.startswith(b"    status: missing"))
    pp = next(k for k, ln in enumerate(old) if ln.startswith(b"    page_path: null"))
    want = list(old)
    want[st] = old[st].replace(b"status: missing", b"status: drafted", 1)
    want[pp] = old[pp].replace(b"page_path: null", b"page_path: docs/guides/new-page.md", 1)
    _true(want[st].endswith(b"\r") and want[pp].endswith(b"\r") and b"#" in want[pp], "CRLF and the comment kept")
    _eq(_get(top).split(b"\n"), want, "every other byte")
    first = old.index(b"  - id: U-001\r") + 1
    last = next(k for k, ln in enumerate(old) if ln.startswith(b"tutorial_candidates:"))
    _eq(res, _edited(first, last, [st + 1, pp + 1], ()))
    _eq(_fx(top, "diff", "--numstat"), "2\t2\t%s\n" % BACKLOG_PATH, "git's own count")


def case_edit_tilde_null(tmp):
    for name, line in (("tilde", "    page_path: ~\n"), ("empty", "    page_path:\n")):
        top = _repo(tmp, MINI.replace("    page_path: null\n", line), name)
        code, out, err = _edit(top, "U-001", "drafted", "docs/a.md")
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), _edited(3, 8, [6, 7]), name)
        _eq(_get(top), _bprot(DRAFTED.replace("    page_path: null\n", "    page_path: docs/a.md\n")).encode("utf-8"),
            name)


# ---- reason-marks ----

RM_REASON = "blocks primary journey; 2 roles; 2 evidence paths across 2 repos"
RM_MARK = "c5813e3a3566"  # the first twelve digits sha256sum gives for "1", a line feed and RM_REASON


def _rm_unit(uid, *lines):
    return "  - id: %s\n    status: missing\n" % uid + "".join("    %s\n" % ln for ln in lines) + "    page_path: null\n"


def _rm_data(*units, tail="threshold: 2\n"):
    return "schema_version: 1\nunits:   # by hand\n" + "".join(units) + tail


def _rm(top, *ids):
    argv = ["reason-marks", "--repo", top]
    for uid in ids:
        argv += ["--id", uid]
    return _call(argv)


def _rm_answer(own=(), edited=(), unmarked=(), unset=(), duplicates=(), outside=0):
    return {"shape": "ok", "own": list(own), "edited": list(edited), "unmarked": list(unmarked), "unset": list(unset),
            "duplicates": list(duplicates), "ids_outside_class": outside}


def case_reason_marks_compare(tmp):
    """E7-1: reason-marks without --id names each unit once: own where its mark is that of the priority and the reason it
    holds, as YAML reads them, whatever their quotes, comments, escapes and line endings; edited where either was
    changed, the mark among them; unmarked where it holds none; unset where a half of the pair is missing, whatever its
    mark; and a pair no mark can be made of stands with the person's, never unset. It asks git nothing, in a folder that
    is no work tree, and writes nothing."""
    q, mark = '"%s"' % RM_REASON, 'reason_mark: "%s"' % RM_MARK
    rows = (("own", ("priority: 1", "priority_reason: " + q, mark)),
            ("own", ("priority: \"1\"   # by hand", "priority_reason: '%s'   # as it was" % RM_REASON, "reason_mark: " + RM_MARK)),
            ("own", (mark, "priority_reason: " + q.replace("b", "\\x62", 1), "priority: 1")),
            ("edited", ("priority: 2", "priority_reason: " + q, mark)),
            ("edited", ("priority: 1", "priority_reason: " + q.replace("2 roles", "3 roles"), mark)),
            ("edited", ("priority: 1", "priority_reason: " + q, 'reason_mark: "c5813e3a3567"')),
            ("edited", ("priority: 1", "priority_reason: " + q, "reason_mark: mine")),
            ("edited", ("priority: 1", "priority_reason: " + q, "reason_mark:", "  - x")),
            ("edited", ("priority: 1", "priority_reason: [a, b]", mark)),
            ("edited", ("priority: 1", 'priority_reason: "a \\q"', mark)),
            ("unmarked", ("priority: 1", "priority_reason: " + q)),
            ("unmarked", ("priority: 1", "priority_reason: " + q, "reason_mark:")),
            ("unmarked", ("priority: 1", "priority_reason: " + q, "reason_mark: Null")),
            ("unmarked", ("priority: 1", "priority_reason:", "  why: x")),
            ("unset", ("priority: 1", mark)), ("unset", ("priority_reason: " + q, mark)),
            ("unset", ("priority: 1", "priority_reason: null", mark)), ("unset", ("priority: ~", "priority_reason: " + q)),
            ("unset", ("priority: 1", "priority_reason: \"\"", mark)), ("unset", ()))
    data = _rm_data(*[_rm_unit("U-%03d" % k, *lines) for k, (_, lines) in enumerate(rows)],
                    _rm_unit("U-twice", "priority: 1"), _rm_unit("U-twice", "priority: 1"), _rm_unit("a$b", "priority: 1"))
    want = _rm_answer(duplicates=["U-twice"], outside=1, **{name: ["U-%03d" % k for k, (how, _) in enumerate(rows) if how == name]
                                                           for name in ("own", "edited", "unmarked", "unset")})
    for name, text in (("lf", data), ("crlf", data.replace("\n", "\r\n")), ("mark", "\ufeff" + data)):
        top = os.path.join(tmp, name)
        _put(top, text)
        before = _stat(top)
        code, out, err = _rm(top)
        _eq((code, err, _obj(out)), (0, "", want), name)
        _eq((_IO["git"], _IO["writes"], _stat(top)), (0, 0, before), name + ": no git call, nothing written")
    _put(top, data.replace("schema_version: 1\n", "schema_version: 1\n\t\n"))
    _eq(_obj(_rm(top)[1]), _check(top), "out of shape: check's own answer")
    _put(top, _rm_data(_rm_unit("U-1", "priority: 1", "priority_reason:", "  \"%s\"" % RM_REASON, mark)))
    _eq(_obj(_rm(top)[1]), {"shape": "out", "line": 7, "reason": "continuation", "formatter": True}, "a formatter's line")


def case_reason_marks_written(tmp):
    """E7-1: with --id it writes each named unit's mark, in double quotes, under its reason, or in place where the key
    stands, the rest of that line as it was, and changes no other line, the file's line ending, byte order mark and last
    line's end among them; a comparison then calls each its own, and check answers as before. An id given twice is one,
    one whose mark is right is named same, and where each is, nothing is written. It asks git nothing."""
    q = '"%s"' % RM_REASON
    units = (_rm_unit("U-1", "priority: 1", "priority_reason: %s   # said so" % q),
             _rm_unit("U-2", "reason_mark:   # none yet", "priority: 1", "priority_reason: " + q),
             _rm_unit("U-3", "priority: 3", "priority_reason: '%s'" % RM_REASON, 'reason_mark: "%s"   # old' % RM_MARK),
             _rm_unit("U-4", "priority: 1", "priority_reason: " + q),
             _rm_unit("U-5", "priority: 1", "priority_reason: " + q, "reason_mark: '%s'" % RM_MARK),
             _rm_unit("U-6", "priority: 1", "priority_reason: " + q, "reason_mark: " + RM_MARK))
    data = _rm_data(*units)
    three = hashlib.sha256(("3\n" + RM_REASON).encode("utf-8")).hexdigest()[:12]
    done = (data.replace(units[0], units[0].replace("# said so\n", '# said so\n    reason_mark: "%s"\n' % RM_MARK))
            .replace("reason_mark:   # none yet", 'reason_mark: "%s"   # none yet' % RM_MARK)
            .replace('"%s"   # old' % RM_MARK, '"%s"   # old' % three)
            .replace("reason_mark: " + RM_MARK, 'reason_mark: "%s"' % RM_MARK))
    ids = ("U-3", "U-1", "U-2", "U-1", "U-6", "U-5")
    for name, form in (("lf", lambda t: t), ("crlf", lambda t: t.replace("\n", "\r\n")), ("mark", lambda t: "\ufeff" + t)):
        top = os.path.join(tmp, name)
        _put(top, form(data))
        checked = _check(top)
        code, out, err = _rm(top, *ids)
        _eq((code, err, _obj(out)), (0, "", {"marked": ["U-3", "U-1", "U-2", "U-6"], "same": ["U-5"]}), name)
        _eq((_IO["git"], _IO["writes"]), (0, 1), name + ": one write, no git call")
        _eq(_get(top), form(done).encode("utf-8"), name + ": no other line changed")
        _eq(_check(top), checked, name + ": check answers as before")
        _eq(_obj(_rm(top)[1]), _rm_answer(own=["U-1", "U-2", "U-3", "U-5", "U-6"], unmarked=["U-4"]), name + ": compared")
        before = _stat(top)
        code, out, err = _rm(top, *ids)
        _eq((code, err, _obj(out)), (0, "", {"marked": [], "same": ["U-3", "U-1", "U-2", "U-6", "U-5"]}), name + ": again")
        _eq((_IO["writes"], _stat(top)), (0, before), name + ": nothing written")
    for eol in ("\n", "\r\n"):  # the pair on the file's last lines, which no line ending closes
        last = ("units:\n  - id: U-1\n    status: missing\n    priority: 1\n    priority_reason: " + q).replace("\n", eol)
        _put(top, last)
        _eq(_rm(top, "U-1")[0], 0, "a last line with no end")
        _eq(_get(top), (last + eol + '    reason_mark: "%s"' % RM_MARK + eol).encode("utf-8"), "a last line with no end")
    digits = next(n for n in range(200000) if re.fullmatch("[0-9]{12}", hashlib.sha256(b"1\n%d" % n).hexdigest()[:12]))
    _put(top, _rm_data(_rm_unit("U-1", "priority: 1", 'priority_reason: "%d"' % digits)))
    _eq(_rm(top, "U-1")[0], 0, "a mark of twelve digits")
    _true(re.search(rb'reason_mark: "[0-9]{12}"\n', _get(top)) is not None, "a mark of twelve digits in quotes")
    many = _rm_data(*[_rm_unit("U-%d" % n, "priority: 1", "priority_reason: " + q) for n in range(600)])
    _put(top, many)
    _eq(len(_obj(_rm(top, *["U-%d" % n for n in range(600)])[1])["marked"]), 600, "six hundred at once")


def case_reason_marks_refused(tmp):
    """E7-1: with --id it writes every mark or none. Exit 3, the first id refused named: an id no entry or two hold, a
    pair with a half missing (unset), and one whose pair, or whose reason_mark, stands in a form no mark can be made of,
    or be written over (shape), as a file out of shape is, its id null. Exit 2 where another writer changed the backlog
    before the rename, his bytes standing, or after it. An --id outside its class is exit 2, nothing read."""
    q = 'priority_reason: "%s"' % RM_REASON
    data = _rm_data(_rm_unit("U-1", "priority: 1", q), _rm_unit("U-2", "priority: 1", q), _rm_unit("U-2", "priority: 1", q),
                    _rm_unit("U-3", "priority: 1"), _rm_unit("U-4", "priority: 1", "priority_reason: [a]"),
                    _rm_unit("U-5", "priority: 1", q, "reason_mark:", "  - x"), _rm_unit("U-6", "priority: 1", q))
    top = os.path.join(tmp, "top")

    def refused(ids, why, uid):
        before = _stat(top)
        code, out, err = _rm(top, *ids)
        _eq((code, err, _obj(out)), (3, "", {"refused": why, "id": uid}), "%s %s" % (why, uid))
        _eq((_IO["writes"], _stat(top)), (0, before), "nothing written")
    _put(top, data)
    for ids, why, uid in ((("U-1", "U-9", "U-6"), "id-absent", "U-9"), (("U-1", "U-2"), "id-twice", "U-2"),
                          (("U-1", "U-3", "U-9"), "unset", "U-3"), (("U-4",), "shape", "U-4"), (("U-6", "U-5"), "shape", "U-5")):
        refused(ids, why, uid)
    _put(top, data + "\tx\n")
    refused(("U-1",), "shape", None)
    _put(top, data)
    code, out, err = _rm(top, "U-1", "../x")
    _refused(code, out, err, WHY_ID)
    _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "nothing read")
    real, other = _read_at, data.replace("priority: 1", "priority: 7", 1)

    def racing(at):
        calls = []

        def read(dfd):
            calls.append(1)
            if len(calls) == at:
                _put(top, other)
            return real(dfd)
        return read
    for at, why in ((2, WHY_MARKS_CHANGED), (3, WHY_MARKS_RACED)):  # the last look before the rename; the read after it
        _put(top, data)
        code, out, err = _with("_read_at", racing(at), lambda: _rm(top, "U-1"))
        _refused(code, out, err, why)
        _eq(_get(top), other.encode("utf-8"), "the other writer's bytes stand")
    _put(top, data)
    code, out, err = _with("_write_backlog", _undo_write_fails(call=1), lambda: _rm(top, "U-1"))
    _refused(code, out, err, WHY_WRITE)
    _eq(_get(top), data.encode("utf-8"), "a write that failed")


def case_reason_marks_sample(tmp):
    """E7-1: BF section 1's schema holds U-001's mark as the program makes it."""
    _put(tmp, _bf_sample())
    _eq(_obj(_rm(tmp)[1]), _rm_answer(own=["U-001"]), "the schema's own unit")


def case_edit_page_path_unset(tmp):
    """E9-3: a page_path a hand left as an empty quoted scalar, or as another word YAML reads as null, is unset, as the
    commands read it, and takes the path."""
    for k, (name, value) in enumerate((("dquote", '""'), ("squote", "''"), ("NULL", "NULL"), ("Null", "Null"))):
        data = MINI.replace("    page_path: null\n", "    page_path: %s\n" % value)
        top = _repo(tmp, data, "top%d" % k)  # not by the word: macOS takes NULL and Null for one folder
        code, out, err = _edit(top, "U-001", "drafted", "docs/x.md")
        _eq((code, err, _obj(out)), (0, "", _edited(3, 8, [6, 7])), name)
        _eq(_get(top), _bprot(DRAFTED.replace("page_path: null", "page_path: docs/x.md")).encode("utf-8"), name)


def case_edit_backlog_out_of_diffs(tmp):
    """E9-4: a repository that keeps the backlog out of its diffs, -diff or binary, takes the edit as any other does: git
    is asked for the lines whatever the attribute says."""
    for k, name in enumerate(("-diff", "binary", "linguist-generated -diff", "-text")):
        top = _repo(tmp, MINI, "top%d" % k)
        with open(os.path.join(top, ".gitattributes"), "w", encoding="utf-8") as fh:
            fh.write(".dev-workflows/** %s\n" % name)
        _fx(top, "add", "-A")
        _fx(top, "commit", "-qm", "attributes")
        code, out, err = _edit(top, "U-001", "drafted", "docs/x.md")
        _eq((code, err, _obj(out)), (0, "", _edited(3, 8, [6, 7])), name)


def case_edit_page_path_set(tmp):
    data = MINI.replace("page_path: null", "page_path: docs/old.md")
    top = _repo(tmp, data)
    code, out, err = _edit(top, "U-001", "drafted", "docs/new.md")
    _eq((code, err), (3, ""))
    _eq(_obj(out), {"refused": "page-path-set", "line": 7, "reason": None})
    _eq(_get(top), data.encode("utf-8"), "untouched")


def case_edit_page_path_same(tmp):
    data = MINI.replace("page_path: null", "page_path: docs/a.md")
    top = _repo(tmp, data)
    code, out, err = _edit(top, "U-001", "drafted", "docs/a.md")
    _eq((code, err), (0, ""))
    _eq(_obj(out), _edited(3, 8, [6]))
    _eq(_get(top), _bprot(data.replace("status: missing", "status: drafted")).encode("utf-8"))


def case_edit_no_page_path_key(tmp):
    data = MINI.replace("    page_path: null\n", "")
    top = _repo(tmp, data)
    code, out, err = _edit(top, "U-001", "drafted", "docs/a.md")
    _eq((code, err), (3, ""))
    _eq(_obj(out), {"refused": "no-page-path", "line": 3, "reason": None})
    _eq(_get(top), data.encode("utf-8"), "untouched")


def case_edit_refused_content(tmp):
    """Out of shape, an id no entry holds, an id two entries hold: exit 3 each, the file byte-equal."""
    two = MINI.replace("threshold: 2\n", "  - id: U-001\n    status: drafted\nthreshold: 2\n")
    for name, data, uid, want in (
            ("shape", MINI.replace("    roles: [customer]\n", "    roles: >\n"), "U-001",
             {"refused": "shape", "line": 5, "reason": "block-scalar"}),
            ("absent", MINI, "U-404", {"refused": "id-absent", "line": None, "reason": None}),
            ("twice", two, "U-001", {"refused": "id-twice", "line": None, "reason": None})):
        top = _repo(tmp, data, name)
        code, out, err = _edit(top, uid, "drafted")
        _eq((code, err), (3, ""), name)
        _eq(_obj(out), want, name)
        _eq(_get(top), data.encode("utf-8"), name + " untouched")


def _with(name, wrapper, thunk, module=None):
    """thunk() with the global `name` of this module, or of `module`, replaced by `wrapper`; the original comes back
    however it ends."""
    space = globals() if module is None else vars(module)
    real = space[name]
    space[name] = wrapper
    try:
        return thunk()
    finally:
        space[name] = real


def case_edit_changed_while_reading(tmp):
    """Another writer changes the backlog after the edit read it: the last look before the rename sees it, so the
    edit is refused, exit 3, the other writer's bytes stand and no new file is left beside them."""
    top = _repo(tmp, MINI)
    theirs = MINI.replace("threshold: 2\n", "threshold: 3\n").encode("utf-8")
    calls = []
    real = _read_backlog

    def racing(path):
        got = real(path)
        if not calls:
            _put(top, theirs)
        calls.append(path)
        return got
    code, out, err = _with("_read_backlog", racing, lambda: _edit(top, "U-001", "drafted"))
    _eq((code, err), (3, ""))
    _eq(_obj(out), {"refused": "changed-while-reading", "line": None, "reason": None})
    _eq(_get(top), theirs, "the other writer's change stands")
    _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR))), [BACKLOG_NAME], "no new file left")


def case_edit_changed_after_write(tmp):
    """Another writer replaces the backlog after the edit's rename: the read-back finds bytes it did not write, so the
    edit stops, exit 2, and writes nothing back, which would lose that writer's change too."""
    top = _repo(tmp, MINI)
    theirs = MINI.replace("threshold: 2\n", "threshold: 3\n").encode("utf-8")
    calls = []
    real = _read_backlog

    def racing(path):
        if len(calls) == 1:  # the read-back after the write
            _put(top, theirs)
        calls.append(path)
        return real(path)
    code, out, err = _with("_read_backlog", racing, lambda: _edit(top, "U-001", "drafted"))
    _refused(code, out, err, WHY_RACED)
    _eq(_get(top), theirs, "not undone over the other writer")


def case_edit_undo_blocked(tmp):
    """The diff calls for an undo, but another writer changed the backlog after the edit's read-back: the undo's last
    look sees bytes the edit did not write, so nothing is written back, exit 2 with the blocked undo's own text -- leave
    the backlog, compare it -- and that writer's bytes stand. Where the undo lands and another writer then replaces it,
    the undo's read-back says so, exit 2 with the read-back's text, and those bytes stand too."""
    dirty = MINI.replace("schema_version: 1\n", "schema_version: 1  # touched\n")
    theirs = MINI.replace("threshold: 2\n", "threshold: 3\n").encode("utf-8")
    top = _repo(tmp, MINI, "blocked")
    _put(top, dirty)
    real_git = _git

    def racing_git(path, *args):
        got = real_git(path, *args)
        if args[:1] == ("diff",):
            _put(top, theirs)
        return got
    code, out, err = _with("_git", racing_git, lambda: _edit(top, "U-001", "drafted"))
    _refused(code, out, err, WHY_UNDO_BLOCKED)
    _eq(_get(top), theirs, "the other writer's bytes, as that writer left them")
    top = _repo(tmp, MINI, "landed")
    _put(top, dirty)
    real_read, calls = _read_backlog, []

    def racing_read(path):
        if len(calls) == 2:  # the undo's read-back: its rename has landed, and another writer replaces it now
            _put(top, theirs)
        calls.append(path)
        return real_read(path)
    code, out, err = _with("_read_backlog", racing_read, lambda: _edit(top, "U-001", "drafted"))
    _refused(code, out, err, WHY_RACED)
    _eq(_get(top), theirs, "the other writer's bytes, as that writer left them")


def _undo_write_fails(before=None, call=2):
    """A stand-in for _write_backlog whose `call`-th call -- the second, the undo's, by default; the first is the
    edit's own -- runs the real function with no entropy for its new file's name, so it raises OSError before its
    last look at the backlog; `before` runs first, as another actor."""
    real, calls = _write_backlog, []

    def failing(*args):
        calls.append(args)
        if len(calls) != call:
            return real(*args)
        if before is not None:
            before()

        def no_entropy(k):
            raise OSError("no space left on device")
        saved = os.urandom
        os.urandom = no_entropy
        try:
            return real(*args)
        finally:
            os.urandom = saved
    return failing


def case_edit_undo_failed(tmp):
    """The diff calls for an undo and the undo's own write fails before its last look, over a backlog that, read
    again, holds the edit: exit 5, the one exit on which a caller restores the backlog from its copy after a failed
    write, stdout empty and stderr WHY_UNDO's one line, for a person to read. The docstring's exit paragraph names
    exit 5 once, and its caller rule has the caller restore on it; finish-and-handoff's section 6.4 holds no copy of
    WHY_UNDO's text, nor of its first eight words, since no caller matches the line, so a copy cannot come back
    unseen; no other text after a write says to restore; the one function that names WHY_UNDO is the one that reads
    the backlog first; and it alone makes the exit 5, called once, by edit's undo alone -- the edit's own first write
    failing is WHY_WRITE's exit 2, the backlog unchanged -- and no verb returns a 5 of its own."""
    dirty = MINI.replace("schema_version: 1\n", "schema_version: 1  # touched\n")
    top = _repo(tmp, MINI)
    _put(top, dirty)
    code, out, err = _with("_write_backlog", _undo_write_fails(), lambda: _edit(top, "U-001", "drafted"))
    _eq((code, out, err), (5, "", "backlog-lines: not run (%s)\n" % WHY_UNDO), "exit 5, stdout empty, WHY_UNDO's line")
    _eq(_get(top), _bprot(dirty.replace("status: missing", "status: drafted")).encode("utf-8"),
        "the edit, still in place")
    # The edit's own first write failing is no undo: nothing was written, so exit 2 with WHY_WRITE, never a 5.
    top = _repo(tmp, MINI, "first")
    _put(top, dirty)
    code, out, err = _with("_write_backlog", _undo_write_fails(call=1), lambda: _edit(top, "U-001", "drafted"))
    _refused(code, out, err, WHY_WRITE)
    _eq(_get(top), dirty.encode("utf-8"), "the edit's own write failed: the backlog unchanged")
    _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR))), [BACKLOG_NAME], "no new file left")
    paras = [" ".join(p.split()) for p in __doc__.split("\n\n")]
    exits = [p for p in paras if p.startswith("Exit 0: ")]
    rule = [p for p in paras if p.startswith("edit exiting 3 or 4 ")]
    _eq((len(exits), len(rule)), (1, 1), "the docstring's exit paragraph and the caller's rule for edit, one each")
    _eq(exits[0].count("Exit 5:"), 1, "the exit paragraph names exit 5 once")
    _true("edit exiting 5 ends the unit and stops the run, and the caller restores the backlog" in rule[0],
          "the caller rule has the caller restore the backlog on edit's exit 5")
    with open(FH_PATH, encoding="utf-8") as fh:
        fh_text = fh.read()
    sec = " ".join(fh_text[fh_text.index("\n### 6.4 "):fh_text.index("\n### 6.5 ")].split())
    _true("The backlog is restored only as `backlog-lines.py edit`, its one writer, left it" in sec,
          "finish-and-handoff section 6.4, found")
    _true(" ".join(WHY_UNDO.split()) not in sec, "finish-and-handoff section 6.4 holds no copy of WHY_UNDO's text")
    _true(" ".join(WHY_UNDO.split()[:8]) not in sec, "nor of its first eight words")
    _true("restore" in WHY_UNDO and "restore" not in WHY_RACED and "restore" not in WHY_UNDO_BLOCKED,
          "only WHY_UNDO says to restore")
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        code = fh.read()
    tree = ast.parse(code)
    users = sorted({f.name for f in ast.walk(tree) if isinstance(f, ast.FunctionDef)
                    for node in ast.walk(f) if isinstance(node, ast.Name) and node.id == "WHY_UNDO"})
    _eq(users, ["_undo_failed"], "the functions that name WHY_UNDO")
    # The whole module, not only its functions: a module-level alias of WHY_UNDO is a use outside _undo_failed.
    inside = {id(n) for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.name == "_undo_failed"
              for n in ast.walk(f)}
    outside = [type(n.ctx).__name__ for n in ast.walk(tree)
               if isinstance(n, ast.Name) and n.id == "WHY_UNDO" and id(n) not in inside]
    _eq(outside, ["Store"], "outside _undo_failed, WHY_UNDO is only assigned, once")
    _true("'WHY_UNDO'" not in code and '"WHY_UNDO"' not in code, "no code names WHY_UNDO by string")
    # No other path exits 5: main exits 5 only on an _UndoFailed, which _undo_failed alone makes, and edit alone calls.
    calls = {name: sorted({f.name for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) for n in ast.walk(f)
                           if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == name})
             for name in ("_UndoFailed", "_undo_failed")}
    _eq(calls, {"_UndoFailed": ["_undo_failed"], "_undo_failed": ["cmd_edit"]}, "the one path that exits 5")
    # By call site, not by function: a second call in cmd_edit -- on the edit's own first write, say -- is another path.
    sites = sorted(n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                   and n.func.id in ("_UndoFailed", "_undo_failed"))
    _eq(sites, ["_UndoFailed", "_undo_failed"], "each called once in the module")
    # main also returns a verb's own code: no verb returns a tuple opening with the constant 5.
    fives = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Return) and isinstance(n.value, ast.Tuple)
             and n.value.elts and isinstance(n.value.elts[0], ast.Constant) and n.value.elts[0].value == 5]
    _eq(fives, [], "no verb returns a 5 of its own")


def case_callers_rule_found(tmp):
    """E9-11: the caller's rule, which the commands cite as the way to read an exit, stands directly after the docstring's
    usage lines, so that a Read of the script's first lines gives it whole: a paragraph for each verb the usage names,
    which opens with it, or with a list of verbs it stands in."""
    paras = __doc__.split("\n\n")
    usage = next(k for k, p in enumerate(paras) if p.startswith("  backlog-lines.py check "))
    end = next(k for k, p in enumerate(paras) if p.startswith("It never parses the backlog as YAML"))
    _true(paras[usage + 1].startswith("The caller's rule, "), "the rule stands after the usage")
    leads = [re.split(r" exiting|:| --record", " ".join(p.split()))[0] for p in paras[usage + 2:end]]
    opened = {verb for lead in leads for verb in re.split(r", | and ", lead)}
    _eq(opened - {""}, set(re.findall(r"(?m)^  backlog-lines\.py ([a-z][a-z-]+)", paras[usage])),
        "a paragraph for each verb")
    _true(len("\n\n".join(paras[:end])) < 24000, "in the first part a Read returns")


def case_marker_phrase_pinned(tmp):
    """The backlog runs read the page-level marker out of evidence-contract section 3 by one phrase, in
    backlog-run.md's two programs -- section 10.1's read and section 10.2's test, which /docs-write runs at its Phase 0
    and at its Phase 9, and /docs-verify at its Phase 0 and its Phases 1 and 4 -- and in docs-verify.md's one program
    of its own, the marker program that removes it at its Phase 6 and tests for it at its Phase 10, and
    backlog-lines.py's release-page, by EC_MARKER_PHRASE itself. The phrase stands in that section directly before the
    marker, once, and in each of the three programs that hold its words -- release-page holds none, reading
    EC_MARKER_PHRASE itself -- so a reword of either side turns the build red rather than ending every unit at its
    commit step, or a release unit's, which no review reads, at its page's write; docs-write.md and docs-capture.md,
    which writes no page, hold no program of their own that searches by it."""
    with open(os.path.join(HERE, os.pardir, "references", "docs-audit", "evidence-contract.md"), encoding="utf-8") as fh:
        ec = fh.read()
    sec = ec[ec.index("\n## 3. "):ec.index("\n## 4. ")]
    _eq(sec.count(EC_MARKER_PHRASE + "`[NEEDS CLARIFICATION: "), 1,
        "evidence-contract section 3 gives the marker directly after the phrase, once")
    _eq(ec.count(EC_MARKER_PHRASE), 1, "the phrase stands nowhere else in evidence-contract")
    with open(BR_PATH, encoding="utf-8") as fh:
        br = fh.read()
    _eq(br.count('r"' + EC_MARKER_PHRASE + '`(\\[NEEDS CLARIFICATION: [^`]*\\])`"'), 2,
        "backlog-run's section 10.1 and 10.2 programs search by the phrase, byte for byte")
    _eq(br.count("character for character: `("), 2, "no program of backlog-run searches by another phrase")
    with open(DW_PATH, encoding="utf-8") as fh:
        dw = fh.read()
    _eq(dw.count("character for character: `("), 0, "docs-write holds no program of its own that searches by it")
    with open(DV_PATH, encoding="utf-8") as fh:
        dv = fh.read()
    _eq(dv.count('r"' + EC_MARKER_PHRASE + '`(\\[NEEDS CLARIFICATION: [^`]*\\])`"'), 1,
        "docs-verify's marker program searches by the phrase, byte for byte")
    _eq(dv.count("character for character: `("), 1, "docs-verify holds that one program searching by it, and no other")
    with open(DC_PATH, encoding="utf-8") as fh:
        dc = fh.read()
    _eq(dc.count(EC_MARKER_PHRASE), 0, "docs-capture holds no program of its own that searches by it")
    _eq(dc.count("character for character: `("), 0, "nor one searching by another phrase")


def case_edit_undo_failed_over_another_writer(tmp):
    """The review's reproduction: another writer replaces the backlog after the edit's read-back, and the undo's own
    write fails before its last look. The read that follows finds that writer's bytes, so the exit 2 is the blocked
    undo's -- leave the backlog -- never WHY_UNDO's restore, and those bytes stand."""
    dirty = MINI.replace("schema_version: 1\n", "schema_version: 1  # touched\n")
    theirs = MINI.replace("threshold: 2\n", "threshold: 3\n").encode("utf-8")
    top = _repo(tmp, MINI)
    _put(top, dirty)
    real_git = _git

    def racing_git(path, *args):
        got = real_git(path, *args)
        if args[:1] == ("diff",):
            _put(top, theirs)
        return got
    code, out, err = _with("_git", racing_git, lambda: _with(
        "_write_backlog", _undo_write_fails(), lambda: _edit(top, "U-001", "drafted")))
    _refused(code, out, err, WHY_UNDO_BLOCKED)
    _eq(_get(top), theirs, "the other writer's bytes, as that writer left them")


def case_edit_undo_failed_unreadable(tmp):
    """The undo's own write fails and the backlog cannot then be read -- another actor has put a symbolic link in its
    place -- so the exit 2 is the failed read's, WHY_RACED: leave the backlog and compare, never restore."""
    dirty = MINI.replace("schema_version: 1\n", "schema_version: 1  # touched\n")
    top = _repo(tmp, MINI)
    _put(top, dirty)
    elsewhere = os.path.join(tmp, "elsewhere.yml")
    path = os.path.join(top, BACKLOG_DIR, BACKLOG_NAME)

    def swap_in_a_link():
        with open(elsewhere, "wb") as fh:
            fh.write(MINI.encode("utf-8"))
        os.remove(path)
        os.symlink(elsewhere, path)
    code, out, err = _with("_write_backlog", _undo_write_fails(swap_in_a_link), lambda: _edit(top, "U-001", "drafted"))
    _refused(code, out, err, WHY_RACED)
    _true(os.path.islink(path), "the link is left where it is")
    with open(elsewhere, "rb") as fh:
        _eq(fh.read(), MINI.encode("utf-8"), "the link's target, untouched")


def case_edit_noop(tmp):
    """The unit already holds the values asked for: exit 0, changed empty, nothing written -- the same bytes, inode
    and mtime."""
    data = DRAFTED.replace("page_path: null", "page_path: docs/a.md")
    top = _repo(tmp, data)
    path = os.path.join(top, BACKLOG_DIR, BACKLOG_NAME)
    before = os.stat(path)
    for page_path in (None, "docs/a.md"):
        code, out, err = _edit(top, "U-001", "drafted", page_path)
        _eq((code, err), (0, ""), "no-op %r" % page_path)
        _eq(_obj(out), _edited(3, 8, [], ()), "no-op %r" % page_path)
        _eq(_IO["writes"], 0, "nothing written")
    after = os.stat(path)
    _eq((after.st_ino, after.st_mtime_ns), (before.st_ino, before.st_mtime_ns), "inode and mtime")
    _eq(_get(top), data.encode("utf-8"), "bytes")


def case_edit_not_a_repository(tmp):
    top = os.path.join(tmp, "top")
    _put(top, MINI)
    code, out, err = _edit(top, "U-001", "drafted")
    _refused(code, out, err, WHY_NOT_TOP)
    _eq(_get(top), MINI.encode("utf-8"), "untouched")


def case_edit_undo(tmp):
    """A backlog already dirty on another line: the diff holds a hunk the edit did not make, so the edit is undone."""
    top = _repo(tmp, MINI)
    dirty = MINI.replace("schema_version: 1\n", "schema_version: 1  # touched\n").encode("utf-8")
    _put(top, dirty)
    code, out, err = _edit(top, "U-001", "drafted")
    _eq((code, err), (4, ""))
    _eq(_obj(out), dict(_edited(3, 8, [6]), undone="hunk-outside"))
    _eq(_get(top), dirty, "byte-equal to what it read")


def case_edit_protects(tmp):
    """An edit that changes its unit writes the comment that keeps Prettier off a key above each top-level key check
    names in unprotected, and names those keys in protected: the backlog holds the edit's lines and those comments and
    every other byte, in LF and in CRLF, for the last unit, whose span a comment then ends, and for one before it, and
    git's own diff holds nothing else. The next edit finds them and writes none; one that changes nothing writes no
    comment either, so its caller's nothing-to-commit holds; and one undone leaves none."""
    sample = _bf_sample()
    keys = ["sources", "surfaces", "units", "tutorial_candidates", "coverage", "threshold"]
    unit = sample[sample.index("  - id: U-001\n"):sample.index(IGNORE_LINE + "\ntutorial_candidates:")]
    two = sample.replace(unit, unit + unit.replace("U-001", "U-002"))
    one = "\n%s\n" % IGNORE_LINE
    part = two.replace(one + "units:", "\nunits:").replace(one + "coverage:", one + "# mine\ncoverage:")
    for name, data, protected in (("bare", two.replace(IGNORE_LINE + "\n", ""), keys),
                                  ("part", part, ["units", "coverage"]), ("whole", two, [])):
        for eol in ("\n", "\r\n"):
            for uid in ("U-001", "U-002"):
                label = "%s-%d-%s" % (name, len(eol), uid)
                text = data.replace("\n", eol)
                top = _repo(tmp, text, label)
                _eq(_check(top)["unprotected"], protected, label + ": before")
                at = text.index("id: " + uid)
                first = text.count("\n", 0, at) + 1
                lines = text[:at].count("\n") + text[at:].split("status: missing", 1)[0].count("\n") + 1
                last = first + unit.count("\n") - 1 + (uid == "U-002" and name != "bare")  # the comment ends its span
                code, out, err = _edit(top, uid, "drafted", frm="missing")
                _eq((code, err, _obj(out)), (0, "", _edited(first, last, [lines], protected)), label)
                want = _bprot(text[:at] + text[at:].replace("status: missing", "status: drafted", 1))
                _eq(_get(top), want.encode("utf-8"), label)
                _eq(_fx(top, "diff", "--numstat"), "%d\t1\t%s\n" % (1 + len(protected), BACKLOG_PATH), label)
                _eq(_check(top)["unprotected"], [], label + ": after")
                code, out, err = _edit(top, uid, "drafted")
                _eq((code, _obj(out)["changed"], _obj(out)["protected"], _IO["writes"]), (0, [], [], 0), label)
                _fx(top, "commit", "-qam", "the move")
                code, out, err = _edit(top, uid, "verified")
                _eq((code, err, _obj(out)["protected"]), (0, "", []), label + ": again")
                _eq(_get(top), want.replace("status: drafted", "status: verified").encode("utf-8"), label + ": again")
    bare = two.replace(IGNORE_LINE + "\n", "")
    top = _repo(tmp, bare, "nothing")
    before = _stat(top)
    code, out, err = _edit(top, "U-001", "missing")
    _eq((code, _obj(out)["changed"], _obj(out)["protected"], _stat(top)), (0, [], [], before), "nothing to change")
    dirty = bare.replace("threshold: 2 ", "threshold: 1 ")
    _put(top, dirty)
    code, out, err = _edit(top, "U-001", "drafted")
    _eq((code, _obj(out)["undone"], _obj(out)["protected"]), (4, "hunk-outside", keys), "undone")
    _eq(_get(top), dirty.encode("utf-8"), "undone: byte-equal to what it read")
    _put(top, bare + "# theirs\n")
    code, out, err = _edit(top, "U-001", "drafted")
    _eq((code, _obj(out)["undone"]), (4, "hunk-outside"), "a line another writer added alone")
    # What it is about to write is read back: with a comment that would protect nothing, nothing is written.
    _put(top, bare)
    before = _stat(top)
    code, out, err = _with("_eol", lambda lines: " more\n", lambda: _edit(top, "U-001", "drafted"))
    _refused(code, out, err, WHY_INTERNAL)
    _eq((_get(top), _stat(top)), (bare.encode("utf-8"), before), "a comment written wrong: nothing written")
    # The comments are the edit's own lines, not a cover for another writer's beside one of them.
    real = _write_backlog

    def beside(path, data, *rest):
        if b"status: drafted" in data:
            _put(path, bare.replace("coverage:\n", IGNORE_LINE + "\ncoverage:\n"))
            _fx(path, "commit", "-qam", "theirs")
            _put(path, bare)
        return real(path, data, *rest)
    top = _repo(tmp, bare, "beside")
    code, out, err = _with("_write_backlog", beside, lambda: _edit(top, "U-001", "drafted"))
    _eq((code, _obj(out)["undone"]), (4, "hunk-outside"), "a comment HEAD came to hold is no line of this diff")
    _eq(_get(top), bare.encode("utf-8"), "beside: byte-equal to what it read")


# HIDDEN-PAGE-PATH: the page-path class's answers, backlog-run.md section 3's class program and _page_path alike.
PAGE_PATH_ROWS = (("docs/.github/x.md", False), ("docs/.vitepress/x.md", False), ("docs/guides/.draft.md", False),
                  ("docs/.git/x.md", False), (".github/x.md", False), ("docs/./x.md", False), ("docs/../x.md", False),
                  ("docs//x.md", False), ("docs/v1.2/x.md", True), ("docs/a.b/x.md", True), ("docs/_x.md", True),
                  ("x.md", True), ("docs/guides/place-an-order.md", True))


def case_page_path_hidden_segment(tmp):
    """The page-path class refuses a segment that opens with . anywhere -- a folder a site generator, a host or git
    may read as its own, docs/.github, docs/.vitepress or docs/.git, or a page named .draft.md -- as it refuses an
    empty, . or .. segment, and admits a . inside a segment and a segment opening with _: backlog-run.md section 3's
    class program, run from its own bytes, and _page_path give each of PAGE_PATH_ROWS its answer. So edit's
    --page-path, walk-stamp's --page and nav-test's and release-page's --page each refuse such a path before anything
    is read, and walk-check reads a stamp whose page is one out of its form, reason page."""
    with open(BR_PATH, encoding="utf-8") as fh:
        br = fh.read()
    sec = br[br.index("\n## 3. "):br.index("\n## 4. ")]
    program = sec.split(INLINE_LEAD, 1)[1].split("' '<class>' '<value>'", 1)[0]
    for value, want in PAGE_PATH_ROWS:
        ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", program, "page-path", value], capture_output=True,
                             stdin=subprocess.DEVNULL, timeout=60)
        _eq(ran.returncode, 0 if want else 1, "the class program on %r" % value)
        _eq(_page_path(value), want, "_page_path on %r" % value)
    top = _repo(tmp, MINI)
    example = _ec_example()
    after = example.index("preconditions:\n")
    for k, page in enumerate(v for v, ok in PAGE_PATH_ROWS if not ok and v.startswith("docs/.")):
        for argv, why in ((["edit", "--repo", top, "--id", "U-001", "--status", "drafted", "--page-path", page],
                           WHY_PAGE_PATH),
                          (["walk-stamp", "--repo", top, "--id", "W-001", "--page", page, "--blob", OID_A, "--at",
                            AT_1], WHY_PAGE),
                          (["nav-test", "--repo", top, "--file", "SUMMARY.md", "--page", page, "--root", "docs",
                            "--row", "summary"], WHY_NAV_PAGE),
                          (_rp_argv(top, "U-001", page, "1.0", ("/nonexistent/body", "0" * 64)), WHY_NAV_PAGE)):
            code, out, err = _call(argv)
            _refused(code, out, err, why)
            _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%s --page %s: nothing read, run or written"
                % (argv[0], page))
        stamp = "stamp:\n  page: %s\n  blob: %s\n  at: \"%s\"\n" % (page, OID_A, AT_1)
        _eq(_wshape(tmp, example[:after] + stamp + example[after:], "stamp-%d" % k)["stamp"],
            {"state": "out", "page": None, "blob": None, "reason": "page"}, "a stamp's page %s" % page)


# DOTSLASH-CONTENT-ROOT: backlog-run.md section 3's root form, each root with what the program prints, None where it
# refuses the root -- where the class test's rel-path does, and where its form opens with - (./-x).
ROOT_FORM_ROWS = (("./docs/", "docs"), ("./", "."), (".", "."), ("docs", "docs"), ("docs/", "docs"),
                  ("docs//a/./b", "docs/a/b"), ("./docs/./guides/", "docs/guides"), ("site/docs", "site/docs"),
                  ("../x", None), ("a/../b", None), ("/docs", None), ("-x", None), ("", None), ("docs\n", None),
                  ("docs\u202e", None), ("./-x", None))


def case_root_form_program(tmp):
    """backlog-run.md section 3's root form, run from its own bytes as each backlog run's Phase 0 step 7 runs it on a
    spaces[].content_root: it prints the root with every empty and . segment dropped, . where none is left -- ./docs/
    as docs, ./ as ., docs//a/./b as docs/a/b -- exiting 0, and refuses, printing nothing and exiting 1, a root outside
    the class test's rel-path, ../x among them, and one whose form opens with -, ./-x, which rel-path admits: so where
    it admits a root, rel-path admits the root and its form both, and where rel-path refuses a root, so does it. So a
    page path a root of ./docs/ holds, docs/x.md, opens with the root in that form and a /."""
    with open(BR_PATH, encoding="utf-8") as fh:
        br = fh.read()
    sec = br[br.index("\n## 3. "):br.index("\n## 4. ")]
    _eq(sec.count("' '<content root>'"), 1, "section 3 holds one program given a content root")
    program = sec.split("' '<content root>'", 1)[0].rsplit(INLINE_LEAD, 1)[1]
    classes = sec.split(INLINE_LEAD, 1)[1].split("' '<class>' '<value>'", 1)[0]
    _true(program.isascii() and "'" not in program, "the root form is ASCII, and one single-quoted program")

    def rel(v):  # the class test's rel-path, run from section 3's bytes: its exit
        return subprocess.run([sys.executable, *INLINE_FLAGS, "-c", classes, "rel-path", v], capture_output=True,
                              stdin=subprocess.DEVNULL, timeout=60).returncode
    for value, want in ROOT_FORM_ROWS:
        ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", program, value], capture_output=True,
                             stdin=subprocess.DEVNULL, timeout=60)
        printed = (1, b"", b"") if want is None else (0, (want + "\n").encode(), b"")
        _eq((ran.returncode, ran.stdout, ran.stderr), printed, "the root form of %r" % value)
        if ran.returncode == 0:
            _eq((rel(value), rel(want)), (0, 0), "rel-path admits %r and its form %r" % (value, want))
        elif rel(value) != 0:
            _eq(ran.returncode, 1, "rel-path refuses %r, and so does the root form" % value)
    _true("docs/x.md".startswith(dict(ROOT_FORM_ROWS)["./docs/"] + "/"), "./docs/ holds docs/x.md in the root form")


def case_bad_args(tmp):
    """Every argument outside its class: exit 2, the flag named, nothing read, run or written."""
    top = _repo(tmp, MINI)
    stamp = os.stat(os.path.join(top, BACKLOG_DIR, BACKLOG_NAME)).st_mtime_ns
    for argv, why in (
            (["moved", "--repo", top, "--base", "a;b", "--id", "U-001"], WHY_BASE),
            (["moved", "--repo", top, "--base", "-x", "--id", "U-001"], WHY_USAGE),
            (["moved", "--repo", top, "--base", "main", "--id", "../x"], WHY_ID),
            (["edit", "--repo", top, "--id", "../x", "--status", "drafted"], WHY_ID),
            (["edit", "--repo", top, "--id", "U-001\n", "--status", "drafted"], WHY_ID),
            (["edit", "--repo", top, "--id", "U-001", "--status", "Drafted!"], WHY_STATUS),
            (["edit", "--repo", top, "--id", "U-001", "--status", "null"], WHY_STATUS),
            (["edit", "--repo", top, "--id", "U-001", "--status", "drafted", "--page-path", "a/../b.md"],
             WHY_PAGE_PATH),
            (["edit", "--repo", top, "--id", "U-001", "--status", "drafted", "--page-path", "/abs.md"],
             WHY_PAGE_PATH),
            (["edit", "--repo", top, "--id", "U-001", "--status", "drafted", "--page-path", "a//b.md"],
             WHY_PAGE_PATH),
            (["edit", "--repo", top, "--id", "U-001", "--id", "U-002", "--status", "drafted"], WHY_USAGE),
            (["check", "--repo=" + top], WHY_USAGE),
            (["check", "--repo", top, "--repo", top], WHY_USAGE),
            (["check"], WHY_USAGE)):
        code, out, err = _call(argv)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (argv[1:],))
    _eq(_get(top), MINI.encode("utf-8"), "untouched")
    _eq(os.stat(os.path.join(top, BACKLOG_DIR, BACKLOG_NAME)).st_mtime_ns, stamp, "not rewritten")


# ---- moved --own-moves ----

def _units(*pairs):
    """A backlog in shape holding one entry per (id, status), in order."""
    return ("schema_version: 1\nunits:\n"
            + "".join("  - id: %s\n    status: %s\n    page_path: null\n    blocked_by: []\n" % p for p in pairs)
            + "threshold: 2\n")


def _open_draft_repo(tmp, name="top"):
    """C1's repository. main holds U-001 drafted, U-002 missing, U-003 drafted. docs/w-u-002 was cut while U-001 was
    still missing on main and moved U-002 to drafted; docs/v-u-003 was cut after and moved U-003 to verified."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing"), ("U-003", "drafted")), name)
    _branch_with(top, "docs/w-u-002", _units(("U-001", "missing"), ("U-002", "drafted"), ("U-003", "drafted")))
    _put(top, _units(("U-001", "drafted"), ("U-002", "missing"), ("U-003", "drafted")))
    _fx(top, "commit", "-qam", "U-001 drafted on main")
    _branch_with(top, "docs/v-u-003", _units(("U-001", "drafted"), ("U-002", "missing"), ("U-003", "verified")))
    return top


def _moved_json(moved, unreadable=(), read=0, outside=0):
    return {"moved": moved, "unreadable": list(unreadable), "read": read, "more": 0, "names_outside_class": outside}


def case_own_moves_open_draft_branch(tmp):
    """C1: an open draft branch cut before U-001 was drafted on main still holds it as missing. Without --own-moves
    that branch moves U-001; with the flag a ref moves a unit only where it changed the unit's status itself."""
    top = _open_draft_repo(tmp)
    _eq(_moved_ok(top, "U-001", "U-003"),
        _moved_json({"U-001": ["docs/w-u-002"], "U-003": ["docs/v-u-003"]}, read=2), "without the flag")
    _eq(_moved_ok(top, "U-001", "U-003", own_moves=True), _moved_json({"U-003": ["docs/v-u-003"]}, read=2),
        "with it")
    _eq(_moved_ok(top, "U-002", own_moves=True), _moved_json({"U-002": ["docs/w-u-002"]}, read=2),
        "the open branch's own move still counts")


def case_own_moves_real_move(tmp):
    """A branch that moved U-001 itself is moved, flag or not -- where its merge base held the unit at the base's
    status, where the merge base had no backlog, and where its backlog had no entry for the unit."""
    for name, at_base in (("real", DRAFTED), ("no-backlog", None), ("no-entry", DRAFTED.replace("U-001", "U-009"))):
        top = os.path.join(tmp, name)
        os.makedirs(top)
        _fx(top, "init", "-q", "-b", "main")
        if at_base is None:
            with open(os.path.join(top, "README"), "w", encoding="utf-8") as fh:
                fh.write("no backlog yet\n")
        else:
            _put(top, at_base)
        _fx(top, "add", "-A")
        _fx(top, "commit", "-qm", "the merge base")
        _branch_with(top, "docs/v-u-001", DRAFTED.replace("status: drafted", "status: verified"))
        _put(top, DRAFTED)
        with open(os.path.join(top, "NEXT"), "w", encoding="utf-8") as fh:
            fh.write("main moves on\n")
        _fx(top, "add", "-A")
        _fx(top, "commit", "-qm", "main moves on")
        want = _moved_json({"U-001": ["docs/v-u-001"]}, read=1)
        _eq(_moved_ok(top, "U-001"), want, name + " without the flag")
        _eq(_moved_ok(top, "U-001", own_moves=True), want, name + " with it")


def case_own_moves_no_merge_base(tmp):
    """An orphan branch shares no merge base with the base: it is compared as without the flag, and moved."""
    top = _repo(tmp, MINI)
    _fx(top, "switch", "-q", "--orphan", "orphan")
    _put(top, DRAFTED)
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "an unrelated history")
    _fx(top, "switch", "-q", "main")
    want = _moved_json({"U-001": ["orphan"]}, read=1)
    _eq(_moved_ok(top, "U-001"), want, "without the flag")
    _eq(_moved_ok(top, "U-001", own_moves=True), want, "with it")


def case_own_moves_merge_base_unreadable(tmp):
    """With --own-moves the merge base's backlog is read by object id within the ref's own limits. Out of shape (the
    flow tokenizer's `?` rule), over 1 MiB, a symbolic link, holding the id twice, or giving it a status outside the
    class, it makes the ref unreadable, and read counts it. Without the flag that merge base is never read, and the
    same ref is moved."""
    big = MINI + ("# " + "x" * 1021 + "\n") * 1127
    _true(REF_CAP < len(big.encode("utf-8")) < 2 * REF_CAP, "the fixture is about 1.1 MiB")
    for name, at_base in (("shape", MINI.replace("    roles: [customer]\n", "    roles: [a?', [' ]\n")),
                          ("big", big),
                          ("linked", None),
                          ("twice",
                           MINI.replace("threshold: 2\n", "  - id: U-001\n    status: missing\nthreshold: 2\n")),
                          ("odd-status", MINI.replace("status: missing", "status: Missing!"))):
        top = os.path.join(tmp, name)
        path = os.path.join(top, BACKLOG_PATH)
        os.makedirs(os.path.join(top, BACKLOG_DIR))
        _fx(top, "init", "-q", "-b", "main")
        if at_base is None:  # a committed link, whose blob is its target's text, never a file
            os.symlink(MINI, path)
        else:
            _put(top, at_base)
        _fx(top, "add", "-A")
        _fx(top, "commit", "-qm", "the merge base")
        _fx(top, "switch", "-q", "-c", "docs/w-u-001")
        os.remove(path)
        _put(top, DRAFTED)
        _fx(top, "add", "-A")
        _fx(top, "commit", "-qm", "U-001 drafted on a branch")
        _fx(top, "switch", "-q", "main")
        os.remove(path)
        _put(top, MINI)
        _fx(top, "add", "-A")
        _fx(top, "commit", "-qm", "main moves on")
        _eq(_moved_ok(top, "U-001", own_moves=True), _moved_json({}, unreadable=["docs/w-u-001"], read=1),
            name + " with the flag")
        _eq(_moved_ok(top, "U-001"), _moved_json({"U-001": ["docs/w-u-001"]}, read=1), name + " without it")


def _own_refs(top, uid="U-001"):
    """The refs moved --own-moves names for `uid`, none of them a base's."""
    return _moved_ok(top, uid, own_moves=True)["moved"].get(uid, [])


def _land(top, name, how):
    """The branch `name` landed on main as a host lands a pull request: by a merge commit, by a squash, or its commits
    rebased. The branch stays, as it does in a clone nothing prunes; HEAD ends on main."""
    _fx(top, "switch", "-q", "main")
    if how == "merge":
        _fx(top, "merge", "-q", "--no-ff", "-m", "merge " + name, name)
    elif how == "squash":
        _fx(top, "merge", "-q", "--squash", name)
        _fx(top, "commit", "-qm", "squash " + name)
    else:
        _fx(top, "cherry-pick", "main.." + name)


def _unit_step(top, name, status, how=None):
    """A branch `name` cut from main whose one commit gives U-001 `status`; main moves on; then the branch landed `how`,
    or, where that is None, left open."""
    _branch_with(top, name, _units(("U-001", status), ("U-002", "missing")))
    _note(top, "main moves on after " + name)
    if how is not None:
        _land(top, name, how)


def _own_moves_landed(tmp, how):
    """E9-1: U-001 captured, drafted and verified, each by a branch of its own landed `how`, then marked stale, verified
    again and marked again: at no point does --own-moves name a landed branch, whose move main has held since. An open
    branch's move is named beside them, and so is every landed one without the flag, where it is no ancestor of main."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")))
    _unit_step(top, "docs/capture", "captured", how)
    _unit_step(top, "docs/write", "drafted", how)
    _eq(_own_refs(top), [], "a capture and a draft landed")
    _unit_step(top, "docs/verify", "verified", how)
    _commit_units(top, "a person marks it", ("U-001", "stale"), ("U-002", "missing"))
    _eq(_own_refs(top), [], "marked stale")
    _unit_step(top, "docs/again", "verified")
    _eq(_own_refs(top), ["docs/again"], "an open branch that verifies it again")
    _land(top, "docs/again", how)
    _commit_units(top, "a person marks it again", ("U-001", "stale"), ("U-002", "missing"))
    _eq(_own_refs(top), [], "marked stale twice")
    landed = ["docs/again", "docs/capture", "docs/verify", "docs/write"]
    _eq(sorted(_moved_ok(top, "U-001")["moved"].get("U-001", [])), [] if how == "merge" else landed, "without the flag")


def case_own_moves_landed_merge(tmp):
    _own_moves_landed(tmp, "merge")


def case_own_moves_landed_squash(tmp):
    _own_moves_landed(tmp, "squash")


def case_own_moves_landed_rebase(tmp):
    _own_moves_landed(tmp, "rebase")


def case_own_moves_reopened(tmp):
    """E9-1: a landed branch that goes on moves the unit where it gives it a status main has not held since that branch
    left it; one that changes a page alone, main having marked the unit since, moves nothing."""
    for how in ("merge", "squash", "rebase"):
        top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")), how)
        _unit_step(top, "docs/write", "drafted", how)
        _commit_units(top, "a person marks it", ("U-001", "stale"), ("U-002", "missing"))
        _fx(top, "switch", "-q", "docs/write")
        _note(top, "the page alone")
        _fx(top, "switch", "-q", "main")
        _eq(_own_refs(top), [], how + ": a page edit alone")
        _fx(top, "switch", "-q", "docs/write")
        _commit_units(top, "the branch goes on", ("U-001", "verified"), ("U-002", "missing"))
        _fx(top, "switch", "-q", "main")
        _eq(_own_refs(top), ["docs/write"], how + ": the branch verifies its page")


def case_own_moves_discarded(tmp):
    """E9-1: an open branch that takes a landed capture back is named; landed too, neither it nor the capture's branch
    is; and a second capture, open, is, though main held the first. A limit, which the docstring gives: an open branch
    that gives the unit a status main has held since that branch left it, and left again, is not named."""
    for how in ("merge", "squash", "rebase"):
        top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")), how)
        _branch_with(top, "docs/other", _units(("U-001", "captured"), ("U-002", "missing")))
        _unit_step(top, "docs/capture", "captured", how)
        _unit_step(top, "docs/discard", "missing")
        _eq(_own_refs(top), ["docs/discard"], how + ": an open discard")
        _land(top, "docs/discard", how)
        _eq(_own_refs(top), [], how + ": the discard landed; docs/other is the limit")
        _unit_step(top, "docs/second", "captured")
        _eq(_own_refs(top), ["docs/second"], how + ": a second capture")


def case_moved_ref_in_head(tmp):
    """E9-1: a branch HEAD holds every commit of moves nothing, with --own-moves or without: the branch's own older copy
    on origin, after a commit that was not pushed, and a local branch this one was cut from. One commit HEAD lacks
    counts as before."""
    top, _ = _cloned(tmp, _units(*THREE))
    _fx(top, "switch", "-q", "-c", "docs/u1")
    _commit_units(top, "captured", ("U-001", "captured"), *THREE[1:])
    _fx(top, "push", "-q", "origin", "docs/u1")
    _fx(top, "switch", "-q", "-c", "docs/u1-page")
    _commit_units(top, "drafted, not pushed", ("U-001", "drafted"), *THREE[1:])
    for own in (False, True):
        _eq(_moved_ok(top, "U-001", own_moves=own), _moved_json({}, read=2), "each held by HEAD, own_moves=%s" % own)
    _fx(top, "switch", "-q", "docs/u1")
    _note(top, "a commit HEAD lacks")
    _fx(top, "switch", "-q", "docs/u1-page")
    for own in (False, True):
        _eq(_moved_ok(top, "U-001", own_moves=own), _moved_json({"U-001": ["docs/u1"]}, read=2),
            "one HEAD does not hold, own_moves=%s" % own)


def case_own_moves_base_line_unread(tmp):
    """E9-1: what cannot be read of the base's own line hides no move: where git does not answer for it, where it does
    not give one of its backlogs, or where the commit that landed the branch lies past BASE_LINE_CAP, a landed branch is
    named, as every one was before that line was read. Each backlog is read once however many refs and commits hold it."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")))
    _unit_step(top, "docs/capture", "captured", "squash")
    landed = _fx(top, "rev-parse", "main:" + BACKLOG_PATH).strip()
    _commit_units(top, "a person takes it back", ("U-001", "missing"), ("U-002", "missing"))
    _eq(_own_refs(top), [], "read")
    _eq(_with("BASE_LINE_CAP", 1, lambda: _own_refs(top)), ["docs/capture"], "past the cap")
    real, calls = _git, []
    for what, test in (("log", lambda a: a[0] == "log"), ("its backlog", lambda a: a[:2] == ("cat-file", "blob"))):
        def git(top_, *args, test=test):
            return (128, b"") if test(args) else real(top_, *args)
        _true(_with("_git", git, lambda: _moved(top, "U-001", own_moves=True))[0] == 0, "%s failing: exit 0" % what)
    _eq(_with("_git", lambda top_, *a: (128, b"") if a[0] == "log" else real(top_, *a), lambda: _own_refs(top)),
        ["docs/capture"], "git does not give the line")
    _branch_with(top, "docs/x", _units(("U-001", "drafted"), ("U-002", "missing")))
    for k in range(3):  # each holds docs/x's backlog, cut from another commit
        _note(top, "main moves on %d" % k)
        _branch_with(top, "docs/x%d" % k, _units(("U-001", "drafted"), ("U-002", "missing")))

    def counted(top_, *args):
        calls.append(args)
        return real(top_, *args)
    _eq(sorted(_with("_git", counted, lambda: _own_refs(top))), ["docs/x", "docs/x0", "docs/x1", "docs/x2"], "four drafts")
    blobs = [a[2] for a in calls if a[:2] == ("cat-file", "blob")]
    held = {b: blobs.count(b) for b in blobs}
    _eq([n for b, n in held.items() if n > 1 and b != _fx(top, "rev-parse", "main:" + BACKLOG_PATH).strip()], [],
        "each backlog read once")
    _true(landed in held, "the landed capture's among them")


def case_own_moves_landed_by_a_merge_of_it(tmp):
    """E9-1: a branch squashed onto another, whose merge commit main then takes, has landed, whatever log.diffMerges says a
    log shows of a merge."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")))
    _unit_step(top, "docs/capture", "captured")
    _fx(top, "switch", "-q", "-c", "release", "main")
    _fx(top, "merge", "-q", "--squash", "docs/capture")
    _fx(top, "commit", "-qm", "squash docs/capture")
    _fx(top, "switch", "-q", "main")
    _fx(top, "merge", "-q", "--no-ff", "-m", "merge release", "release")
    _commit_units(top, "a person takes it back", ("U-001", "missing"), ("U-002", "missing"))
    for way in ("off", "combined", "separate"):
        _fx(top, "config", "log.diffMerges", way)
        _eq(_own_refs(top), [], way)


def case_moved_past_landed_refs(tmp):
    """E9-2: 70 landed branches newer than an open one that drafts U-001 do not hide it: 35 merged, 35 landed by a squash,
    which are no ancestors of main; nor do 21 whose landed commit moved another unit."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")))
    base = _fx(top, "rev-parse", "main").strip()
    _branch_with(top, "docs/tree", _units(("U-001", "drafted"), ("U-002", "missing")))
    _branch_with(top, "docs/tree2", _units(("U-001", "missing"), ("U-002", "captured")))
    trees = [_fx(top, "rev-parse", name + "^{tree}").strip() for name in ("docs/tree", "docs/tree2", "main")]
    _fx(top, "branch", "-q", "-D", "docs/tree", "docs/tree2")

    def ref(name, tree, date):
        oid = _fx(top, "commit-tree", tree, "-p", base, "-m", name, date=date).strip()
        _fx(top, "update-ref", "refs/heads/" + name, oid)
    ref("docs/open", trees[0], 1700000000)
    for k in range(70):
        if k % 2:
            _fx(top, "update-ref", "refs/heads/feat/m%02d" % k, base)
        else:
            ref("feat/s%02d" % k, trees[2], 1700000001 + k)
    _eq(_moved_ok(top, "U-001", own_moves=True), _moved_json({"U-001": ["docs/open"]}, read=1), "70 landed")
    for k in range(21):
        ref("docs/s%02d" % k, trees[1], 1700000100 + k)
    _eq(_moved_ok(top, "U-001", own_moves=True), _moved_json({"U-001": ["docs/open"]}, read=22), "21 on the backlog")


def case_own_moves_unchanged_without_flag(tmp):
    """Without --own-moves, moved prints what it printed before the flag existed, byte for byte, with the `base` member
    B48 added and its presumed, why and dropped, which F2 added: every key, a moved unit, an unreadable ref and a name
    outside the class, its ref read as any other and here moving nothing, pinned to a literal."""
    top = _open_draft_repo(tmp)
    _branch_with(top, "bad-shape", DRAFTED.replace("    roles: [customer]\n", "    roles: |\n"))
    _branch_with(top, "x$(id)", DRAFTED)
    code, out, err = _moved(top, "U-001", "U-003")
    _eq((code, err), (0, ""), "exit and stderr")
    _eq(out, '{\n'
             '  "moved": {\n'
             '    "U-001": [\n'
             '      "docs/w-u-002"\n'
             '    ],\n'
             '    "U-003": [\n'
             '      "docs/v-u-003"\n'
             '    ]\n'
             '  },\n'
             '  "unreadable": [\n'
             '    "bad-shape"\n'
             '  ],\n'
             '  "base": {\n'
             '    "moved": {},\n'
             '    "unreadable": [],\n'
             '    "presumed": {},\n'
             '    "why": {},\n'
             '    "dropped": []\n'
             '  },\n'
             '  "read": 4,\n'
             '  "more": 0,\n'
             '  "names_outside_class": 1\n'
             '}\n', "stdout, byte for byte")


def _note(top, text, date=None):
    """A commit on the branch HEAD is on that changes a file other than the backlog."""
    with open(os.path.join(top, "NOTES"), "a", encoding="utf-8") as fh:
        fh.write(text + "\n")
    _fx(top, "add", "-A", date=date)
    _fx(top, "commit", "-qm", text, date=date)


def case_base_merge_commit(tmp):
    """M1: `stale` is cut, then docs/w-u-001 drafts U-001 and main merges it by a merge commit, so that branch is merged
    and examined no more. Standing on stale, the base moved U-001 after stale left it: the base names it."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")))
    _fx(top, "branch", "stale")
    _branch_with(top, "docs/w-u-001", _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(top, "merge", "-q", "--no-ff", "-m", "merge docs/w-u-001", "docs/w-u-001")
    _fx(top, "switch", "-q", "stale")
    _eq(_moved_ok(top, "U-001", "U-002"), _moved_json({"U-001": ["main"]}), "flag or not")
    _eq(_moved_ok(top, "U-001", "U-002", own_moves=True), _moved_json({"U-001": ["main"]}), "with --own-moves")


def case_base_squash_branch_deleted(tmp):
    """M3: as M1, merged by a squash and the drafting branch deleted, so no other ref holds the move: the base names
    U-001, the one ref that does."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")))
    _fx(top, "branch", "stale")
    _branch_with(top, "docs/w-u-001", _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(top, "merge", "-q", "--squash", "docs/w-u-001")
    _fx(top, "commit", "-qm", "squash docs/w-u-001")
    _fx(top, "branch", "-q", "-D", "docs/w-u-001")
    _fx(top, "switch", "-q", "stale")
    _eq(_moved_ok(top, "U-001", "U-002"), _moved_json({"U-001": ["main"]}))


def case_base_own_draft_not_moved(tmp):
    """M7: the branch HEAD is on drafted U-001 itself, unmerged; the base's status differs from the working one but is
    its status at the merge base, so the base moved nothing: a command verifying that branch's own draft takes it."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")))
    _fx(top, "switch", "-q", "-c", "docs/docs-write-u-001")
    _put(top, _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(top, "commit", "-qam", "docs: draft U-001")
    _eq(_moved_ok(top, "U-001", own_moves=True), _moved_json({}), "with --own-moves")
    _eq(_moved_ok(top, "U-001"), _moved_json({}), "without it")


def case_base_reset_on_branch_not_moved(tmp):
    """M8: main holds U-001 drafted; a branch cut from it moves U-001 back to missing by hand, to redraft it. The base
    has not moved U-001 since the branch left it, so it names nothing."""
    top = _repo(tmp, _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(top, "switch", "-q", "-c", "redo-u-001")
    _put(top, _units(("U-001", "missing"), ("U-002", "missing")))
    _fx(top, "commit", "-qam", "U-001 back to missing, to redraft")
    _eq(_moved_ok(top, "U-001", "U-002"), _moved_json({}))


def case_base_criss_cross_every_merge_base(tmp):
    """R5b: main and w merge each other crosswise, so they share two merge bases -- M1, where main drafted U-001, and
    W1, a commit of w's dated after it, which `git merge-base` alone picks. w then resets U-001 to missing. The base
    holds U-001 at M1's status, so it has not moved it since w took M1: read at every merge base, it names nothing."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")))
    _put(top, _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(top, "add", "-A", date=1700000100)
    _fx(top, "commit", "-qm", "M1: U-001 drafted on main", date=1700000100)
    m1 = _fx(top, "rev-parse", "HEAD").strip()
    _fx(top, "switch", "-q", "-c", "w", "HEAD~1")
    _note(top, "W1, dated after M1", date=1700000200)
    w1 = _fx(top, "rev-parse", "HEAD").strip()
    _fx(top, "switch", "-q", "main")
    _fx(top, "merge", "-q", "--no-ff", "-m", "M2: merge W1", w1, date=1700000300)
    _fx(top, "switch", "-q", "w")
    _fx(top, "merge", "-q", "--no-ff", "-m", "W2: merge M1", m1, date=1700000400)
    _put(top, _units(("U-001", "missing"), ("U-002", "missing")))
    _fx(top, "add", "-A", date=1700000500)
    _fx(top, "commit", "-qm", "W3: U-001 reset to missing, to redraft", date=1700000500)
    _eq(sorted(_fx(top, "merge-base", "--all", "HEAD", "main").split()), sorted([m1, w1]), "two merge bases")
    _eq(_fx(top, "merge-base", "HEAD", "main").strip(), w1, "the one `git merge-base` alone picks")
    _eq(_moved_ok(top, "U-001"), _moved_json({}))


def case_base_shallow_unknown(tmp):
    """R6: a depth-1 clone holds no merge base of its branches with origin/main, so where the base's status differs
    from the working one, the lifecycle order alone can tell (F2-D2). For the branch's own draft (U-002), missing on
    origin/main, the base's status is earlier: untold, the base unreadable, its why merge-base, nothing named. For a
    unit origin/main did draft (U-001), missing on the branch, the base's status is later: presumed, the base out of
    unreadable, its why merge-base -- named in no moved, which a merge base alone tells."""
    seed = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")), "seed")
    _fx(seed, "branch", "redo")
    _put(seed, _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(seed, "commit", "-qam", "U-001 drafted on main")
    _fx(seed, "switch", "-q", "redo")
    _put(seed, _units(("U-001", "missing"), ("U-002", "drafted")))
    _fx(seed, "commit", "-qam", "redo drafts U-002")
    _fx(seed, "switch", "-q", "main")
    _note(seed, "main moves on")
    top = os.path.join(tmp, "top")
    _fx(tmp, "-c", "protocol.file.allow=always", "clone", "-q", "--depth", "1", "--no-single-branch",
        "file://" + seed, top)
    _fx(top, "switch", "-q", "redo")
    res = _moved_all(top, "U-002", own_moves=True)
    _eq((res["moved"], res["unreadable"], res["base"]),
        ({}, ["origin/main"], _base_member(unreadable=["origin/main"], why={"origin/main": "merge-base"})), "U-002")
    res = _moved_all(top, "U-001")
    _eq((res["moved"], res["unreadable"], res["base"]),
        ({}, [], _base_member(presumed={"U-001": [{"base": "origin/main", "status": "drafted"}]},
                              why={"origin/main": "merge-base"})), "U-001")


def case_base_orphan_unknown(tmp):
    """R7: an orphan branch shares no history with the base, so no merge base tells whether the base moved a unit
    whose statuses differ, and here, the base's missing being earlier than the branch's drafted, neither does the
    lifecycle order (F2-D2): the base is unreadable and names nothing."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")))
    _fx(top, "switch", "-q", "--orphan", "w")
    _put(top, _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "w's own backlog")
    _eq(_moved_ok(top, "U-001", own_moves=True), _moved_json({}, unreadable=["main"]))


def case_base_fork_backlog_unreadable(tmp):
    """R10: the merge base's backlog holds U-001 twice, so its status there cannot be read, and no merge base tells
    whether the base moved it. F2-D2 departs from B46's rule that such a base is never compared with the working
    backlog alone: the lifecycle order compares the two, and the base's drafted, later than the branch's missing, is
    presumed -- the base out of unreadable, its why merge-base, named in no moved. Where w set the unit back by hand,
    that presumption is the design's accepted false one; merging main into w settles it. With the statuses the other
    way about -- main missing, w drafted -- the order tells nothing: untold, the base unreadable, its why merge-base.
    And in a criss-cross whose merge bases are M1, holding U-001 drafted as main does, and W1, holding it twice, M1 is
    read and tells that main moved nothing since: every merge base is read before any is judged, so the unit is told
    and never presumed."""
    twice = "  - id: U-001\n    status: drafted\nthreshold: 2\n"
    for name, ours, theirs in (("presumed", "missing", "drafted"), ("untold", "drafted", "missing")):
        top = _repo(tmp, _units(("U-001", "drafted"), ("U-002", "missing")), name)
        _put(top, _units(("U-001", "drafted"), ("U-002", "missing")).replace("threshold: 2\n", twice))
        _fx(top, "commit", "-qam", "U-001 twice at the fork")
        _fx(top, "switch", "-q", "-c", "w")
        _put(top, _units(("U-001", ours), ("U-002", "missing")))
        _fx(top, "commit", "-qam", "w repairs the backlog, U-001 " + ours)
        _fx(top, "switch", "-q", "main")
        _put(top, _units(("U-001", theirs), ("U-002", "missing")))
        _fx(top, "commit", "-qam", "main repairs it, U-001 " + theirs)
        _fx(top, "switch", "-q", "w")
        if name == "presumed":
            _eq(_moved_all(top, "U-001"), dict(_moved_json({}), base=_base_member(
                presumed={"U-001": [{"base": "main", "status": "drafted"}]}, why={"main": "merge-base"})), name)
        else:
            _eq(_moved_all(top, "U-001"), dict(_moved_json({}, unreadable=["main"]), base=_base_member(
                unreadable=["main"], why={"main": "merge-base"})), name)
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")), "criss-cross")
    a = _fx(top, "rev-parse", "HEAD").strip()
    trees = {"missing": _fx(top, "rev-parse", "HEAD^{tree}").strip()}
    # M2's backlog holds U-001 at M1's status in another blob, so no merge base's blob is the base's own: each merge
    # base is read.
    for name, data in (("drafted", _units(("U-001", "drafted"), ("U-002", "missing"))),
                       ("merged", _units(("U-001", "drafted"), ("U-002", "missing")) + "# W1 merged\n"),
                       ("twice", _units(("U-001", "missing"), ("U-002", "missing")).replace("threshold: 2\n", twice))):
        _branch_with(top, "t-" + name, data)
        trees[name] = _fx(top, "rev-parse", "t-%s^{tree}" % name).strip()
        _fx(top, "branch", "-q", "-D", "t-" + name)

    def commit(tree, message, parents, date):
        return _fx(top, "commit-tree", tree, *[x for p in parents for x in ("-p", p)], "-m", message,
                   date=date).strip()
    m1 = commit(trees["drafted"], "M1: main drafts U-001", [a], 1700000100)
    w1 = commit(trees["twice"], "W1: U-001 twice on w", [a], 1700000200)
    m2 = commit(trees["merged"], "M2: merge W1", [m1, w1], 1700000300)
    w2 = commit(trees["twice"], "W2: merge M1", [w1, m1], 1700000400)
    w3 = commit(trees["missing"], "W3: U-001 reset to missing, to redraft", [w2], 1700000500)
    _fx(top, "switch", "-q", "--detach")
    _fx(top, "update-ref", "refs/heads/main", m2)
    _fx(top, "update-ref", "refs/heads/w", w3)
    _fx(top, "switch", "-q", "w")
    _eq(sorted(_fx(top, "merge-base", "--all", "HEAD", "main").split()), sorted([m1, w1]), "two merge bases")
    _eq(_moved_all(top, "U-001"), dict(_moved_json({}), base=_base_member()), "a criss-cross, one merge base read")


THREE = (("U-001", "missing"), ("U-002", "missing"), ("U-003", "missing"))


def _cloned(tmp, data):
    """A clone at <tmp>/top of a bare origin whose one commit holds the backlog `data`, and a second clone at
    <tmp>/other, which moves origin/main without touching top's local main."""
    seed = _repo(tmp, data, "seed")
    up = os.path.join(tmp, "up.git")
    _fx(tmp, "clone", "-q", "--bare", "-c", "maintenance.auto=false", seed, up)
    top, other = os.path.join(tmp, "top"), os.path.join(tmp, "other")
    _fx(tmp, "clone", "-q", up, top)
    _fx(tmp, "clone", "-q", up, other)
    return top, other


def _commit_units(top, message, *pairs):
    """A commit on the branch HEAD is on that sets the backlog to one entry per (id, status)."""
    _put(top, _units(*pairs))
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", message)


def case_local_base_unpushed_move(tmp):
    """L1: w is cut, then the local main drafts U-001 and is not pushed, so origin/main lacks the move. origin/main
    moved nothing since w left it; the local main moved U-001: it is named, after the base, by its local name. Where
    git cannot place the local main -- its --is-ancestor of origin/main exiting 128, or not answering -- it is
    unreadable and names nothing, its why git."""
    top, _ = _cloned(tmp, _units(*THREE))
    _fx(top, "branch", "w")
    _commit_units(top, "U-001 drafted on the local main, unpushed", ("U-001", "drafted"), *THREE[1:])
    _fx(top, "switch", "-q", "w")
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({"U-001": ["main"]}))
    _eq(_moved_ok(top, "U-001", own_moves=True), _moved_json({"U-001": ["main"]}), "--own-moves reads it alike")
    local, remote, real = _fx(top, "rev-parse", "main").strip(), _fx(top, "rev-parse", "origin/main").strip(), _git
    for k, answer in enumerate(((128, b""), None)):
        def git(top_, *args, answer=answer):
            return answer if args == ("merge-base", "--is-ancestor", local, remote) else real(top_, *args)
        _eq(_with("_git", git, lambda: _moved_all(top, "U-001")),
            dict(_moved_json({}, unreadable=["main"]), base=_base_member(unreadable=["main"], why={"main": "git"})),
            "git cannot place the local main, %d" % k)


def case_local_base_diverged(tmp):
    """L3: the local main drafts U-002, unpushed; origin/main drafts U-001 after w was cut. Each names the move it
    holds, origin/main first."""
    top, other = _cloned(tmp, _units(*THREE))
    _fx(top, "branch", "w")
    _commit_units(top, "U-002 drafted on the local main", THREE[0], ("U-002", "drafted"), THREE[2])
    _commit_units(other, "U-001 drafted on origin", ("U-001", "drafted"), *THREE[1:])
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({"U-001": ["origin/main"], "U-002": ["main"]}))


def case_local_base_behind_not_read(tmp):
    """L2c: w is cut; the local main takes origin/main's draft of U-001, and origin/main then resets U-001 to missing
    by hand. A local main that is an ancestor of origin/main holds no move origin/main lacks, so it is not read --
    read, it would name U-001, which origin/main holds as missing."""
    top, other = _cloned(tmp, _units(*THREE))
    _fx(top, "branch", "w")
    _commit_units(other, "U-001 drafted on origin", ("U-001", "drafted"), *THREE[1:])
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "pull", "-q", "--ff-only", "origin", "main")
    _commit_units(other, "U-001 reset to missing by hand", *THREE)
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({}))


def case_local_base_holds_working_branch(tmp):
    """L5: w drafts U-003 and the local main merges w, unpushed. The move is w's own, at its merge base with the local
    main, so nothing is named. Then the local main drafts U-001 too: that move, made after it took w, is named."""
    top, _ = _cloned(tmp, _units(*THREE))
    _fx(top, "switch", "-q", "-c", "w")
    _commit_units(top, "w drafts U-003", THREE[0], THREE[1], ("U-003", "drafted"))
    _fx(top, "switch", "-q", "main")
    _fx(top, "merge", "-q", "--no-ff", "-m", "merge w on the local main", "w")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({}), "w's own draft")
    _fx(top, "switch", "-q", "main")
    _commit_units(top, "U-001 drafted on the local main", ("U-001", "drafted"), THREE[1], ("U-003", "drafted"))
    _fx(top, "switch", "-q", "w")
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({"U-001": ["main"]}), "a move made after it took w")


def case_local_base_same_draft_on_origin(tmp):
    """L9: the local main and origin/main each merge the branch that drafts U-001, and origin/main then resets U-001 to
    missing by hand; w is cut from origin/main after. w's merge base with the local main holds the draft, so the local
    main has not moved U-001 since w left it."""
    top, other = _cloned(tmp, _units(*THREE))
    _fx(top, "switch", "-q", "-c", "docs/w-u-001")
    _commit_units(top, "draft U-001", ("U-001", "drafted"), *THREE[1:])
    _fx(top, "push", "-q", "origin", "docs/w-u-001")
    _fx(top, "switch", "-q", "main")
    _fx(top, "merge", "-q", "--no-ff", "-m", "merge docs/w-u-001 on the local main", "docs/w-u-001")
    _fx(other, "fetch", "-q", "origin")
    _fx(other, "merge", "-q", "--no-ff", "-m", "merge docs/w-u-001 on origin", "origin/docs/w-u-001")
    _commit_units(other, "U-001 reset to missing by hand", *THREE)
    _fx(other, "push", "-q", "origin", "main")
    _fx(other, "push", "-q", "origin", "--delete", "docs/w-u-001")
    _fx(top, "fetch", "-q", "--prune", "origin")
    _fx(top, "branch", "-q", "-D", "docs/w-u-001")
    _fx(top, "switch", "-q", "-c", "w", "origin/main")
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({}))


def case_local_base_head_on_it(tmp):
    """L6: HEAD on the local main, ahead of origin/main by a draft of U-001. The working backlog is the local main's,
    so it names nothing, and origin/main has moved nothing."""
    top, _ = _cloned(tmp, _units(*THREE))
    _commit_units(top, "U-001 drafted on the local main", ("U-001", "drafted"), *THREE[1:])
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({}))


def case_local_base_shallow_unknown(tmp):
    """L10: a depth-1 clone whose local main is ahead of origin/main by a draft of U-001. No merge base tells whether
    the local main moved it since w left it, so the lifecycle order does (F2-D2): the local main's drafted, later than
    w's missing, is presumed, the local main out of unreadable, its why merge-base, named in no moved. Where
    origin/main drafted U-001 too, and the local main took it on to verified, each base is presumed, origin/main
    first, then the local main, each with its own status."""
    for name, upstream, local, presumed in (
            ("note", None, "drafted", [{"base": "main", "status": "drafted"}]),
            ("both", "drafted", "verified", [{"base": "origin/main", "status": "drafted"},
                                             {"base": "main", "status": "verified"}])):
        sub = os.path.join(tmp, name)
        os.makedirs(sub)
        seed = _repo(sub, _units(*THREE), "seed")
        _fx(seed, "branch", "w")
        if upstream is None:
            _note(seed, "main moves on")
        else:
            _commit_units(seed, "main drafts U-001", ("U-001", upstream), *THREE[1:])
        top = os.path.join(sub, "top")
        _fx(sub, "-c", "protocol.file.allow=always", "clone", "-q", "--depth", "1", "--no-single-branch",
            "file://" + seed, top)
        _commit_units(top, "U-001 moved on the local main", ("U-001", local), *THREE[1:])
        _fx(top, "switch", "-q", "w")
        _eq(_moved_all(top, "U-001", "U-002", "U-003"), dict(_moved_json({}, read=1), base=_base_member(
            presumed={"U-001": presumed}, why={n["base"]: "merge-base" for n in presumed})), name)


def case_ref_named_as_a_base(tmp):
    """F1: with no origin the base is the local main, and a local branch named origin/main -- which git prints as
    origin/main, no remote-tracking ref shadowing it -- drafts U-001. It is a ref, not a base: moved names it, and its
    base member names no base, so a caller never takes it for the base by its printed name."""
    top = _repo(tmp, _units(*THREE))
    _fx(top, "switch", "-q", "-c", "origin/main")
    _commit_units(top, "a branch named origin/main drafts U-001", ("U-001", "drafted"), *THREE[1:])
    _fx(top, "switch", "-q", "-c", "w", "main")
    _eq(_moved_ok(top, "U-001", bases={"moved": {}, "unreadable": []}),
        _moved_json({"U-001": ["origin/main"]}, read=1))


# ---- moved: the lifecycle order, the causes, the dropped base and the budget ----

def _base_member(moved=None, unreadable=(), presumed=None, why=None, dropped=()):
    """moved's base member, its five keys in their order."""
    return {"moved": dict(moved or {}), "unreadable": list(unreadable), "presumed": dict(presumed or {}),
            "why": dict(why or {}), "dropped": list(dropped)}


def _moved_all(top, *ids, base="main", own_moves=False):
    """moved's whole object, its exit 0 and its empty stderr checked."""
    code, out, err = _moved(top, *ids, base=base, own_moves=own_moves)
    _eq((code, err), (0, ""), "moved's exit and stderr")
    return _obj(out)


def _shallow_w(tmp, base_pairs, work_pairs):
    """A depth-1 clone at <tmp>/top, HEAD on w, of a repository whose w, cut from main, holds the backlog of
    `work_pairs`, and whose main then set it to `base_pairs`: no merge base of w with origin/main can be read."""
    seed = _repo(tmp, _units(*work_pairs), "seed")
    _fx(seed, "switch", "-q", "-c", "w")
    _note(seed, "w moves on")
    _fx(seed, "switch", "-q", "main")
    _commit_units(seed, "main moves on", *base_pairs)
    top = os.path.join(tmp, "top")
    _fx(tmp, "-c", "protocol.file.allow=always", "clone", "-q", "--depth", "1", "--no-single-branch",
        "file://" + seed, top)
    _fx(top, "switch", "-q", "w")
    return top


def _orphan_w(tmp, base_pairs, work_pairs, name="top"):
    """A repository at <tmp>/<name>, no origin, whose main holds the backlog of `base_pairs`, HEAD on w, an orphan
    branch holding `work_pairs`': no merge base of w with main."""
    top = _repo(tmp, _units(*base_pairs), name)
    _fx(top, "switch", "-q", "--orphan", "w")
    _commit_units(top, "w's own history", *work_pairs)
    return top


# BF section 3's rows that hold stale, as (from, to).
STALE_EDGES = (("published", "stale"), ("verified", "stale"), ("drafted", "stale"), ("stale", "drafted"),
               ("stale", "verified"))


def case_moved_lifecycle_order_pinned(tmp):
    """BF section 3's table, read from the reference itself. LIFECYCLE, the order moved reads a base's status by where
    no merge base can be read, is BF's six statuses less stale, in BF's order; the table names those six and no
    other; and every row whose From and To both lie in the order goes forward in it, save BACKWARD's, each of which
    the table holds -- /docs-capture --discard's captured -> missing, which moved presumes as it presumes a forward
    move (moved_presumed_discard). The rows that hold stale are STALE_EDGES and no other, and what the table reaches
    from stale, less stale, is AFTER_STALE, which moved presumes over a working stale
    (moved_presumed_status_outside_five). So another edge of stale, another backward edge between the five, or a status
    BF adds, fails here first, and _by_order is read again (F2-D2's Risks)."""
    with open(BF_PATH, encoding="utf-8") as fh:
        text = fh.read()
    sec = text[text.index("\n## 3. The unit status lifecycle\n"):text.index("\n## 4. ")]
    lead = "`status` takes one of six values — "
    six = re.findall(r"`([a-z-]+)`", sec[sec.index(lead) + len(lead):].split(" — ", 1)[0])
    edges = []
    for line in sec.split("\n"):
        if not line.startswith("| ") or line.startswith("| From |"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        frm, to = (re.fullmatch(r"`([a-z-]+)`", c) for c in cells[:2])
        _true(to is not None and (frm is not None or cells[0] == "*(none)*"), "BF section 3's row %r" % line)
        edges.append((frm.group(1) if frm else None, to.group(1)))
    _eq(sorted({s for edge in edges for s in edge if s is not None}), sorted(six), "the statuses BF's table names")
    _eq(LIFECYCLE, tuple(s for s in six if s != "stale"), "LIFECYCLE: BF's six statuses less stale, in BF's order")
    inner = [(a, b) for a, b in edges if a in LIFECYCLE and b in LIFECYCLE]
    for want in (("missing", "captured"), ("missing", "drafted"), ("captured", "drafted"), ("captured", "published"),
                 ("drafted", "verified"), ("verified", "published"), ("missing", "published")):
        _true(want in inner, "BF's table holds %s -> %s" % want)
    _eq([(a, b) for a, b in inner if LIFECYCLE.index(b) <= LIFECYCLE.index(a) and (a, b) not in BACKWARD], [],
        "every row between the five goes forward in the order, save BACKWARD's")
    _eq([e for e in BACKWARD if e not in inner], [], "BF's table holds each row BACKWARD names")
    _eq(sorted(e for e in edges if "stale" in e), sorted(STALE_EDGES), "BF's rows that hold stale")
    reach = {"stale"}
    while any(a in reach and b not in reach for a, b in edges):
        reach |= {b for a, b in edges if a in reach}
    _eq(AFTER_STALE, tuple(s for s in LIFECYCLE if s in reach), "what BF's table reaches from stale, in the order")


def case_moved_presumed_shallow(tmp):
    """F2-D2: a depth-1 clone holds no merge base of w with origin/main. origin/main holds U-1 drafted, later in the
    lifecycle than the missing w holds, so moved takes it that origin/main moved it: presumed, with origin/main's
    status, origin/main out of unreadable and its why merge-base -- and in no moved, which a merge base alone tells."""
    top = _shallow_w(tmp, [("U-1", "drafted")], [("U-1", "missing")])
    got = _moved_all(top, "U-1")
    _eq(got["base"], _base_member(presumed={"U-1": [{"base": "origin/main", "status": "drafted"}]},
                                  why={"origin/main": "merge-base"}), "base")
    _eq((got["moved"], got["unreadable"]), ({}, []), "moved and unreadable")


def case_moved_presumed_orphan(tmp):
    """F2-D2: as moved_presumed_shallow, on an orphan branch, which shares no history with origin/main."""
    top, _ = _cloned(tmp, _units(("U-1", "drafted")))
    _fx(top, "switch", "-q", "--orphan", "w")
    _commit_units(top, "w's own history", ("U-1", "missing"))
    got = _moved_all(top, "U-1")
    _eq(got["base"], _base_member(presumed={"U-1": [{"base": "origin/main", "status": "drafted"}]},
                                  why={"origin/main": "merge-base"}), "base")
    _eq((got["moved"], got["unreadable"]), ({}, []), "moved and unreadable")


def case_moved_presumed_status_outside_five(tmp):
    """F2-D2: a base status outside the five -- stale, or retired, in the status class and a value this release does
    not know -- is presumed, against a working missing, a working drafted and a working stale alike: BF section 3 has a
    reader leave a unit at a status it does not know alone, and here that is not working it. Over a working stale, so is
    a base at each of AFTER_STALE, which that section's rows reach from stale. Any other base status in the five over a
    working status outside them is untold: missing or captured over stale, which no row reaches from it, and each of the
    five over retired, which nothing places."""
    for status in ("stale", "retired"):
        for work in ("missing", "drafted", "stale"):
            if status == work:
                continue
            top = _orphan_w(tmp, [("U-1", status)], [("U-1", work)], "%s-%s" % (status, work))
            got = _moved_all(top, "U-1")
            _eq(got["base"], _base_member(presumed={"U-1": [{"base": "main", "status": status}]},
                                          why={"main": "merge-base"}), "%s over %s" % (status, work))
            _eq((got["moved"], got["unreadable"]), ({}, []), "%s over %s" % (status, work))
    for work in ("stale", "retired"):
        for status in LIFECYCLE:
            name = "%s over %s" % (status, work)
            top = _orphan_w(tmp, [("U-1", status)], [("U-1", work)], name.replace(" ", "-"))
            got = _moved_all(top, "U-1")
            told = work == "stale" and status in ("drafted", "verified", "published")
            _eq(got["base"], _base_member(presumed={"U-1": [{"base": "main", "status": status}]} if told else None,
                                          unreadable=[] if told else ["main"], why={"main": "merge-base"}), name)
            _eq((got["moved"], got["unreadable"]), ({}, [] if told else ["main"]), name)


def case_moved_stale_edges(tmp):
    """Each of STALE_EDGES, where a merge base can be read: a unit main moved along it after HEAD's branch left is
    named, and one HEAD's branch moved along it is not. A limit: a round trip on main, stale to verified and back to
    stale, is named neither where HEAD's branch still holds the unit at stale nor where it moved it to verified, since
    main then holds the unit at the merge base's own status."""
    for frm, to in STALE_EDGES:
        name = "%s-%s" % (frm, to)
        top = _repo(tmp, _units(("U-1", frm), ("U-2", "missing")), name)
        _fx(top, "branch", "w")
        _commit_units(top, "main moves U-1", ("U-1", to), ("U-2", "missing"))
        _fx(top, "switch", "-q", "w")
        _eq(_moved_ok(top, "U-1", "U-2", own_moves=True), _moved_json({"U-1": ["main"]}), name + " on main")
        _fx(top, "switch", "-q", "-c", "own", "main~1")
        _commit_units(top, "this branch moves U-1", ("U-1", to), ("U-2", "missing"))
        _fx(top, "update-ref", "refs/heads/main", "main~1")
        _eq(_moved_ok(top, "U-1", "U-2", own_moves=True), _moved_json({}), name + " on HEAD's branch")
    top = _repo(tmp, _units(("U-1", "stale")), "round-trip")
    _fx(top, "branch", "w")
    _commit_units(top, "main takes U-1 out of stale", ("U-1", "verified"))
    _commit_units(top, "main marks U-1 stale again", ("U-1", "stale"))
    _fx(top, "switch", "-q", "w")
    _note(top, "w moves on")
    _eq(_moved_ok(top, "U-1", own_moves=True), _moved_json({}), "a round trip on main, U-1 at stale here")
    _commit_units(top, "w verifies U-1", ("U-1", "verified"))
    _eq(_moved_ok(top, "U-1", own_moves=True), _moved_json({}), "a round trip on main, U-1 at verified here")


def case_moved_presumed_order_untold(tmp):
    """F2-D2: a base status earlier in the order than the working one -- base missing, w drafted; base captured, w
    drafted -- tells nothing: the unit goes untold, the base stays in unreadable and in base's unreadable, its why
    merge-base, nothing presumed. Where one id is presumed and another untold, the base is in unreadable and holds the
    presumed id at once, its why merge-base."""
    for status in ("missing", "captured"):
        top = _orphan_w(tmp, [("U-1", status)], [("U-1", "drafted")], status)
        got = _moved_all(top, "U-1")
        _eq(got["base"], _base_member(unreadable=["main"], why={"main": "merge-base"}), status)
        _eq((got["moved"], got["unreadable"]), ({}, ["main"]), status)
    top = _orphan_w(tmp, [("U-1", "drafted"), ("U-2", "missing")], [("U-1", "missing"), ("U-2", "drafted")], "both")
    got = _moved_all(top, "U-1", "U-2")
    _eq(got["base"], _base_member(unreadable=["main"], presumed={"U-1": [{"base": "main", "status": "drafted"}]},
                                  why={"main": "merge-base"}), "one presumed, one untold")
    _eq((got["moved"], got["unreadable"]), ({}, ["main"]), "one presumed, one untold")


def case_moved_presumed_discard(tmp):
    """CAPTURE-STALE: /docs-capture --discard's captured -> missing, BF section 3's one row back along the order, is
    presumed where no merge base can be read: a base holding missing where w holds captured names the unit in presumed,
    with missing, its why merge-base, and in no moved; and it is the one: a base holding missing where w holds drafted
    stays untold (moved_presumed_order_untold), as does a base holding captured where w holds drafted."""
    top = _orphan_w(tmp, [("U-1", "missing")], [("U-1", "captured")], "discarded")
    got = _moved_all(top, "U-1")
    _eq(got["base"], _base_member(presumed={"U-1": [{"base": "main", "status": "missing"}]},
                                  why={"main": "merge-base"}), "missing over captured")
    _eq((got["moved"], got["unreadable"]), ({}, []), "missing over captured")
    top = _orphan_w(tmp, [("U-1", "captured")], [("U-1", "drafted")], "captured-drafted")
    got = _moved_all(top, "U-1")
    _eq((got["moved"], got["unreadable"], got["base"]),
        ({}, ["main"], _base_member(unreadable=["main"], why={"main": "merge-base"})), "captured over drafted")


def case_moved_why_causes(tmp):
    """F2-D2: each unreadable base's cause. Its backlog out of shape, or a symbolic link, is backlog; git failing on
    its backlog's tree, size or blob, on the merge bases, or on a merge base's backlog's tree, size or blob -- exiting
    other than 0 or 1, or not answering -- is git, never a merge base read as absent or as unreadable; a shallow clone,
    which holds no merge base, is merge-base."""
    for name in ("shape", "link"):
        top = _repo(tmp, _units(("U-1", "missing")), name)
        _fx(top, "branch", "w")
        path = os.path.join(top, BACKLOG_PATH)
        if name == "shape":
            _put(top, _units(("U-1", "drafted")).replace("    blocked_by: []\n", "    blocked_by: |\n"))
        else:  # a committed link, whose blob is its target's text, never a file
            os.remove(path)
            os.symlink(_units(("U-1", "drafted")), path)
        _fx(top, "add", "-A")
        _fx(top, "commit", "-qm", "main's backlog unreadable: " + name)
        _fx(top, "switch", "-q", "w")
        got = _moved_all(top, "U-1")
        _eq(got["base"], _base_member(unreadable=["main"], why={"main": "backlog"}), name)
        _eq((got["moved"], got["unreadable"]), ({}, ["main"]), name)
    top = _repo(tmp, _units(("U-1", "missing")), "git")
    _fx(top, "branch", "w")
    _commit_units(top, "U-1 drafted on main", ("U-1", "drafted"))
    _fx(top, "switch", "-q", "w")
    _eq(_moved_all(top, "U-1")["base"], _base_member(moved={"U-1": ["main"]}), "git answering")
    main, blob = (_fx(top, "rev-parse", ref).strip() for ref in ("main", "main:" + BACKLOG_PATH))
    fork, fork_blob = (_fx(top, "rev-parse", ref).strip() for ref in ("w", "w:" + BACKLOG_PATH))  # w is the merge base
    real = _git
    for what, asked in (("its tree", ("ls-tree", "-z", "--full-tree", main, "--", BACKLOG_PATH)),
                        ("its size", ("cat-file", "-s", blob)), ("its blob", ("cat-file", "blob", blob)),
                        ("the merge bases", ("merge-base", "--all", "HEAD", main)),
                        ("the merge base's tree", ("ls-tree", "-z", "--full-tree", fork, "--", BACKLOG_PATH)),
                        ("the merge base's size", ("cat-file", "-s", fork_blob)),
                        ("the merge base's blob", ("cat-file", "blob", fork_blob))):
        for k, answer in enumerate(((128, b""), None)):
            def git(top_, *args, answer=answer, asked=asked):
                return answer if args == asked else real(top_, *args)
            got = _with("_git", git, lambda: _moved_all(top, "U-1"))
            _eq(got["base"], _base_member(unreadable=["main"], why={"main": "git"}), "%s, %d" % (what, k))
            _eq((got["moved"], got["unreadable"]), ({}, ["main"]), "%s, %d" % (what, k))
    top = _shallow_w(tmp, [("U-1", "missing")], [("U-1", "drafted")])
    got = _moved_all(top, "U-1")
    _eq(got["base"], _base_member(unreadable=["origin/main"], why={"origin/main": "merge-base"}), "a shallow clone")


def _big(*pairs):
    """A backlog in shape holding one entry per (id, status), padded with comments to about 2 MiB: above a kept ref's
    REF_CAP, within the working backlog's SHAPE_CAP."""
    return _units(*pairs) + ("# " + "x" * 1021 + "\n") * 2048


def case_moved_base_read_to_shape_cap(tmp):
    """F2-D2: the base's own backlog, and each merge base's, is read to SHAPE_CAP, the working backlog's 8 MiB, never
    a kept ref's 1 MiB. main's 2 MiB backlog and its merge base's are read, and main is named for its move -- had the
    merge base been unreadable, the order would have presumed the move instead. A kept ref's 2 MiB backlog stays
    unreadable, REF_CAP. Above SHAPE_CAP main's backlog is unreadable, its why backlog."""
    _true(REF_CAP < len(_big(("U-1", "missing")).encode("utf-8")) < SHAPE_CAP, "the fixture is about 2 MiB")
    top = _repo(tmp, _big(("U-1", "missing")))
    _fx(top, "branch", "w")
    _branch_with(top, "big", _big(("U-1", "verified")))
    _put(top, _big(("U-1", "drafted")))
    _fx(top, "commit", "-qam", "main drafts U-1")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_all(top, "U-1"), {"moved": {"U-1": ["main"]}, "unreadable": ["big"],
                                 "base": _base_member(moved={"U-1": ["main"]}), "read": 1, "more": 0,
                                 "names_outside_class": 0}, "2 MiB")
    over = _units(("U-1", "drafted")).encode("utf-8") + (b"# " + b"x" * 1021 + b"\n") * 8193
    _true(len(over) > SHAPE_CAP, "the fixture is above 8 MiB")
    _fx(top, "switch", "-q", "main")
    _put(top, over)
    _fx(top, "commit", "-qam", "main's backlog above 8 MiB")
    _fx(top, "switch", "-q", "w")
    got = _moved_all(top, "U-1")
    _eq(got["base"], _base_member(unreadable=["main"], why={"main": "backlog"}), "above 8 MiB")


def _dropped_repo(tmp, signed=False):
    """A clone at <tmp>/top, HEAD on w, whose local main took origin/main's draft of U-1, with U-1's record, before
    origin/main was force-pushed back without it: origin/main's reflog holds the local main's tip, which origin/main
    holds no longer. `signed`: that draft is a commit carrying a gpgsig header, as a signed commit from the remote
    does."""
    top, other = _cloned(tmp, _units(("U-1", "missing")))
    _fx(top, "branch", "w")
    _rput(other, "a record\n", "U-1")
    _commit_units(other, "origin drafts U-1, with its record", ("U-1", "drafted"))
    if signed:
        head, _, message = _fx(other, "cat-file", "commit", "HEAD").partition("\n\n")
        sig = "gpgsig -----BEGIN PGP SIGNATURE-----\n \n iQEzBAABCAAdFiEE\n -----END PGP SIGNATURE-----"
        oid = _fx_in(other, ("%s\n%s\n\n%s" % (head, sig, message)).encode("utf-8"),
                     "hash-object", "-t", "commit", "-w", "--stdin").strip()
        _fx(other, "update-ref", "refs/heads/main", oid)
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "merge", "-q", "--ff-only", "origin/main")
    _fx(other, "reset", "-q", "--hard", "HEAD~1")
    _fx(other, "push", "-q", "--force", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "w")
    return top


def case_moved_dropped_after_force_push(tmp):
    """F2-D3: origin/main's reflog holds the local main's tip, and origin/main, force-pushed, holds it no longer. The
    local main is not read as a base -- the move it holds names nothing, and its record is not read -- and base's
    dropped names it, as main. Under REFLOG_CAP 1 the one entry read is origin/main's own tip, so the local main is
    read, its move named. Where the dropped tip is signed and log.showSignature names a gpg.program, that program
    never runs and the drop stands; so it does where a work-tree path is named as the ref. Where the local main is a
    strict ancestor of an entry -- origin/main fetched once, at D2, the local main at D1, its parent -- it is dropped
    too."""
    top = _dropped_repo(tmp)
    _eq(_moved_all(top, "U-1"), {"moved": {}, "unreadable": [], "base": _base_member(dropped=["main"]), "read": 0,
                                 "more": 0, "names_outside_class": 0}, "dropped")
    code, out, err = _moved(top, "U-1", records=True)
    _eq((code, err, _obj(out)["records"]["base"]), (0, "", {}), "the dropped main's record not read")
    got = _with("REFLOG_CAP", 1, lambda: _moved_all(top, "U-1"))
    _eq((got["moved"], got["base"]), ({"U-1": ["main"]}, _base_member(moved={"U-1": ["main"]})), "REFLOG_CAP 1")
    ambiguous = os.path.join(top, "refs", "remotes", "origin", "main")  # a work-tree path named as the ref
    os.makedirs(os.path.dirname(ambiguous))
    open(ambiguous, "w").close()
    _eq(_moved_all(top, "U-1")["base"], _base_member(dropped=["main"]), "a work-tree path named as the ref")
    os.remove(ambiguous)
    sub = os.path.join(tmp, "signed")
    os.makedirs(sub)
    top = _dropped_repo(sub, signed=True)
    ran = os.path.join(tmp, "gpg-ran")
    gpg = os.path.join(tmp, "fake-gpg")
    with open(gpg, "w", encoding="utf-8") as fh:
        fh.write("#!/bin/sh\necho ran >> '%s'\necho 'gpg: BAD signature' >&2\nexit 1\n" % ran)
    os.chmod(gpg, 0o755)
    _fx(top, "config", "log.showSignature", "true")
    _fx(top, "config", "gpg.program", gpg)
    _eq(_moved_all(top, "U-1")["base"], _base_member(dropped=["main"]), "log.showSignature set")
    _true(not os.path.exists(ran), "the reflog read ran no gpg.program")
    sub = os.path.join(tmp, "ancestor")
    os.makedirs(sub)
    top, other = _cloned(sub, _units(("U-1", "missing")))
    _fx(top, "branch", "w")
    _commit_units(other, "D1: origin drafts U-1", ("U-1", "drafted"))
    _note(other, "D2: origin moves on")
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "merge", "-q", "--ff-only", "origin/main~1")
    d1 = _fx(top, "rev-parse", "main").strip()
    _fx(other, "reset", "-q", "--hard", "HEAD~2")
    _fx(other, "push", "-q", "--force", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "w")
    _true(d1 not in _fx(top, "reflog", "show", "--format=%H", "refs/remotes/origin/main"), "D1 is no reflog entry")
    _eq(_moved_all(top, "U-1"), {"moved": {}, "unreadable": [], "base": _base_member(dropped=["main"]), "read": 0,
                                 "more": 0, "names_outside_class": 0}, "a strict ancestor of an entry")


def case_moved_dropped_needs_reflog(tmp):
    """F2-D3: a drop needs git's own answer that an entry holds the local tip. With origin/main's reflog expired,
    nothing either history holds says origin/main once held the local main's tip: the local main is read as an
    unpushed move is, named, and nothing is dropped. So it is where git exits 128 on the reflog, or does not answer,
    or gives an entry outside the object-id class. And where origin/main moved forward twice and the local main is
    its first entry plus an unpushed draft, no entry holds the local tip -- each entry is the local tip's ancestor,
    not the other way about -- so the local main is read and named."""
    top = _dropped_repo(tmp)
    want = {"moved": {"U-1": ["main"]}, "unreadable": [], "base": _base_member(moved={"U-1": ["main"]}), "read": 0,
            "more": 0, "names_outside_class": 0}
    real = _git
    for what, answer in (("exit 128", lambda r: (128, b"")), ("no answer", lambda r: None),
                         ("an entry outside the class", lambda r: (r[0], b"not-an-object-id\n" + r[1]))):
        def git(top_, *args, answer=answer):
            r = real(top_, *args)
            return answer(r) if args[:2] == ("reflog", "show") else r
        _eq(_with("_git", git, lambda: _moved_all(top, "U-1")), want, "the reflog read: " + what)
    _fx(top, "reflog", "expire", "--expire=now", "--all")
    _eq(_moved_all(top, "U-1"), want, "the reflog expired")
    sub = os.path.join(tmp, "forward")
    os.makedirs(sub)
    top, other = _cloned(sub, _units(("U-1", "missing")))
    _fx(top, "branch", "w")
    _note(other, "X1: origin moves on")
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "merge", "-q", "--ff-only", "origin/main")
    _commit_units(top, "an unpushed draft on the local main", ("U-1", "drafted"))
    _note(other, "X2: origin moves on again")
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "w")
    _true(len(_fx(top, "reflog", "show", "--format=%H", "refs/remotes/origin/main").split()) >= 2, "two entries")
    _eq(_moved_all(top, "U-1"), want, "the local main is origin/main's first entry plus an unpushed draft")


def case_moved_budget_spent(tmp):
    """F2-D5: under MOVED_BUDGET 0 moved exits 0 with what it has. Its calls up to the listing take the per-call
    timeout alone, so the listing is made and no git call after it: the base, undecided, is unreadable, its why git,
    and every listed ref is counted in more, none named. A local main the listing holds at another commit is undecided
    too. A budget that ends partway through a ref leaves that ref counted in more, and the base it had decided as
    decided. Every call site after the listing is checked against the budget: on a fixture that reaches each, a
    budget ending after the k-th call leaves exactly k, for every k. And the clock starts with the verb: a listing
    slower than the whole budget leaves no call after it."""
    top, _ = _cloned(tmp, _units(("U-1", "missing")))
    _fx(top, "branch", "w")
    for name in ("docs/a", "docs/b"):
        _branch_with(top, name, _units(("U-1", "drafted")))
    _fx(top, "switch", "-q", "w")
    real, calls = _git, []

    def logged(top_, *args):
        calls.append(args[0])
        return real(top_, *args)
    code, out, err = _with("MOVED_BUDGET", 0, lambda: _with("_git", logged, lambda: _moved(top, "U-1")))
    _eq((code, err), (0, ""), "exit 0")
    _eq(_obj(out), {"moved": {}, "unreadable": ["origin/main"],
                    "base": _base_member(unreadable=["origin/main"], why={"origin/main": "git"}), "read": 0,
                    "more": 2, "names_outside_class": 0}, "the base undecided, both refs counted")
    _true("docs/" not in out, "no ref named")
    _eq(calls, ["rev-parse", "symbolic-ref", "rev-parse", "for-each-ref"], "the listing made, and no call after it")
    _fx(top, "switch", "-q", "main")
    _note(top, "an unpushed commit on the local main")
    _fx(top, "switch", "-q", "w")
    got = _with("MOVED_BUDGET", 0, lambda: _moved_all(top, "U-1"))
    _eq((got["unreadable"], got["base"], got["more"]),
        (["origin/main", "main"], _base_member(unreadable=["origin/main", "main"],
                                               why={"origin/main": "git", "main": "git"}), 2), "the local main too")
    _fx(top, "branch", "-f", "main", "origin/main")

    def expiring(top_, *args):  # the budget ends once the first ref's merged test is answered
        r = real(top_, *args)
        if args[:2] == ("merge-base", "--is-ancestor"):
            _BUDGET["until"] = float("-inf")
        return r
    got = _with("_git", expiring, lambda: _moved_all(top, "U-1"))
    _eq(got, {"moved": {}, "unreadable": [], "base": _base_member(), "read": 0, "more": 2, "names_outside_class": 0},
        "partway through the first ref")
    # Every call site after the listing: a base that differs (its backlog, merge-base --all, its merge base's backlog),
    # a local main ahead of origin/main with a reflog of several entries (its rev-parse, its --is-ancestor, the reflog
    # and an --is-ancestor per entry, then its own backlog and merge base's), and an --own-moves ref (its merged test,
    # its tree, its merge base, its backlog and its merge base's). For each k below the N calls an unspent budget
    # makes, a budget ending once the k-th call after the listing has answered leaves exactly k calls after it.
    sub = os.path.join(tmp, "sweep")
    os.makedirs(sub)
    top, other = _cloned(sub, _units(("U-1", "missing"), ("U-2", "missing")))
    _fx(top, "branch", "w")
    _branch_with(top, "docs/r", _units(("U-1", "missing"), ("U-2", "verified")))
    _commit_units(other, "X1: origin drafts U-1", ("U-1", "drafted"), ("U-2", "missing"))
    for k in range(3):
        if k:
            _note(other, "X%d: origin moves on" % (k + 1))
        _fx(other, "push", "-q", "origin", "main")
        _fx(top, "fetch", "-q", "origin")
    _commit_units(top, "an unpushed draft of U-2 on the local main", ("U-1", "missing"), ("U-2", "drafted"))
    _fx(top, "switch", "-q", "w")

    def counting(expire_at=None, sleep_in_listing=0, clock=None):  # the listing advances `clock` by sleep_in_listing
        state = {"listed": False, "after": []}

        def git(top_, *args):
            if args[0] == "for-each-ref" and sleep_in_listing:
                clock.advance(sleep_in_listing)
            r = real(top_, *args)
            if state["listed"]:
                state["after"].append(args)
                if len(state["after"]) == expire_at:
                    _BUDGET["until"] = float("-inf")
            elif args[0] == "for-each-ref":
                state["listed"] = True
            return r
        return git, state
    git, state = counting()
    code, out, err = _with("_git", git, lambda: _moved(top, "U-1", "U-2", own_moves=True))
    _eq((code, err, _obj(out)["moved"]), (0, "", {"U-1": ["origin/main"], "U-2": ["main", "docs/r"]}), "unspent")
    calls = state["after"]
    for what, test in (("ls-tree", lambda c: c[0] == "ls-tree"), ("cat-file -s", lambda c: c[:2] == ("cat-file", "-s")),
                       ("cat-file blob", lambda c: c[:2] == ("cat-file", "blob")),
                       ("merge-base --all", lambda c: c[:2] == ("merge-base", "--all")),
                       ("a ref's merge base", lambda c: c[0] == "merge-base" and not c[1].startswith("--")),
                       ("the reflog", lambda c: c[:2] == ("reflog", "show")),
                       ("a ref's test against HEAD", lambda c: c[:2] == ("merge-base", "--is-ancestor") and c[3] == "HEAD"),
                       ("the base's line", lambda c: c[0] == "log"),
                       ("the local main's rev-parse", lambda c: c[0] == "rev-parse")):
        _true(any(test(c) for c in calls), "the sweep's fixture reaches " + what)
    _true(sum(c[:2] == ("merge-base", "--is-ancestor") for c in calls) >= 4,
          "a ref's merged test, the local main's, and one per reflog entry, two at least")
    for k in range(len(calls)):
        git, state = counting(expire_at=k)
        code, out, err = (_with("MOVED_BUDGET", 0, lambda: _with("_git", git, lambda: _moved(
            top, "U-1", "U-2", own_moves=True))) if k == 0 else _with("_git", git, lambda: _moved(
                top, "U-1", "U-2", own_moves=True)))
        _eq((code, err, len(state["after"])), (0, "", k), "the budget ended after call %d of %d" % (k, len(calls)))
    # The clock starts with the verb: a listing that takes longer than the whole budget leaves no call after it.
    clock = _VirtualClock()
    git, state = counting(sleep_in_listing=0.5, clock=clock)
    code, out, err = _with("_clock", clock.read, lambda: _with("MOVED_BUDGET", 0.2, lambda: _with(
        "_git", git, lambda: _moved(top, "U-1", "U-2", own_moves=True))))
    _eq((code, err, state["after"], _obj(out)["base"]["why"]), (0, "", [], {"origin/main": "git", "main": "git"}),
        "the budget spent inside the listing")


def case_own_moves_bad_args(tmp):
    """--own-moves is a bare flag of moved: given twice, with a value, or to another verb, exit 2, nothing read."""
    top = _repo(tmp, MINI)
    moved = ["moved", "--repo", top, "--base", "main", "--id", "U-001"]
    for argv in (moved + ["--own-moves", "--own-moves"], moved + ["--own-moves=yes"], moved + ["--own-moves", "yes"],
                 ["edit", "--repo", top, "--id", "U-001", "--status", "drafted", "--own-moves"],
                 ["check", "--repo", top, "--own-moves"]):
        code, out, err = _call(argv)
        _refused(code, out, err, WHY_USAGE)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (argv[3:],))


# ---- edit --from, --walkthrough, --block ----

def _stat(top):
    st = os.stat(os.path.join(top, BACKLOG_PATH))
    return st.st_ino, st.st_mtime_ns


def _edit_refused(top, data, want, *args, **flags):
    """edit exits 3 with `want`, writing nothing: the bytes, the inode and the mtime as they were."""
    before = _stat(top)
    code, out, err = _edit(top, *args, **flags)
    _eq((code, err), (3, ""), "exit and stderr")
    _eq(_obj(out), want)
    _eq(_IO["writes"], 0, "nothing written")
    _eq(_get(top), data.encode("utf-8"), "untouched")
    _eq(_stat(top), before, "inode and mtime")


def case_edit_from_refused(tmp):
    """--from names a status the entry does not hold: exit 3, status-differs, its status line -- tested after the id
    and before anything else, a missing page_path line included."""
    top = _repo(tmp, MINI)
    _edit_refused(top, MINI, {"refused": "status-differs", "line": 6, "reason": None}, "U-001", "verified",
                  frm="drafted")
    _edit_refused(top, MINI, {"refused": "id-absent", "line": None, "reason": None}, "U-404", "verified",
                  frm="drafted")
    data = MINI.replace("    page_path: null\n", "")
    top = _repo(tmp, data, "no-page-path")
    _edit_refused(top, data, {"refused": "status-differs", "line": 6, "reason": None}, "U-001", "verified",
                  "docs/a.md", frm="drafted")


def case_edit_from_ok(tmp):
    """--from names the entry's status: the edit goes on, as without it -- and with --walkthrough, the verify move."""
    top = _repo(tmp, DRAFTED)
    code, out, err = _edit(top, "U-001", "verified", frm="drafted")
    _eq((code, err), (0, ""))
    _eq(_obj(out), _edited(3, 8, [6]))
    _eq(_get(top), _bprot(DRAFTED.replace("status: drafted", "status: verified")).encode("utf-8"))
    data = MINI_W.replace("status: missing", "status: drafted")
    top = _repo(tmp, data, "verify")
    code, out, err = _edit(top, "U-001", "verified", frm="drafted", walkthrough="U-001")
    _eq((code, err), (0, ""), "the verify move")
    _eq(_obj(out), _edited(3, 9, [6, 8]), "the verify move")
    _eq(_get(top), _bprot(data.replace("status: drafted", "status: verified").replace(
        WALK8, "    walkthrough: U-001\n")).encode("utf-8"), "the verify move")


def case_edit_walkthrough_unset(tmp):
    """An unset walkthrough line -- a word YAML reads as null, an empty value or an empty quoted scalar, with a comment or
    without -- takes the id; every other byte is kept, a CRLF ending and the comment included (E9-3)."""
    for k, (name, line, want) in enumerate((
            ("null", WALK8, "    walkthrough: U-001\n"),
            ("tilde", "    walkthrough: ~\n", "    walkthrough: U-001\n"),
            ("empty", "    walkthrough:\n", "    walkthrough: U-001\n"),
            ("dquote", "    walkthrough: \"\"\n", "    walkthrough: U-001\n"),
            ("squote", "    walkthrough: ''  # none\n", "    walkthrough: U-001  # none\n"),
            ("NULL", "    walkthrough: NULL\n", "    walkthrough: U-001\n"),
            ("Null", "    walkthrough: Null\n", "    walkthrough: U-001\n"),
            ("commented", "    walkthrough:   # none yet\n", "    walkthrough: U-001   # none yet\n"))):
        for eol in ("\n", "\r\n"):
            label = name + ("-crlf" if eol == "\r\n" else "")
            data = MINI_W.replace(WALK8, line).replace("\n", eol)
            top = _repo(tmp, data, "top%d%s" % (k, "-crlf" if eol == "\r\n" else ""))  # macOS: null, NULL, Null are one
            code, out, err = _edit(top, "U-001", "missing", walkthrough="U-001")
            _eq((code, err), (0, ""), label)
            _eq(_obj(out), _edited(3, 9, [8]), label)
            _eq(_get(top), _bprot(MINI_W.replace(WALK8, want).replace("\n", eol)).encode("utf-8"), label)


def case_edit_walkthrough_other(tmp):
    """A walkthrough line naming another id, or holding a block, is set: exit 3, walkthrough-set, its line."""
    for name, lines in (("other", "    walkthrough: W-9\n"), ("quoted", "    walkthrough: 'W-9'\n"),
                        ("space", "    walkthrough: ' '\n"), ("quoted-null", "    walkthrough: \"null\"\n"),
                        ("child", "    walkthrough:\n      id: U-001\n")):
        data = MINI_W.replace(WALK8, lines)
        top = _repo(tmp, data, name)
        _edit_refused(top, data, {"refused": "walkthrough-set", "line": 8, "reason": None}, "U-001", "drafted",
                      walkthrough="U-001")


def case_edit_walkthrough_same(tmp):
    """A walkthrough line already reading as the id is left as it is, quoted or plain."""
    data = MINI_W.replace(WALK8, "    walkthrough: \"U-001\"\n")
    top = _repo(tmp, data)
    code, out, err = _edit(top, "U-001", "drafted", walkthrough="U-001")
    _eq((code, err), (0, ""))
    _eq(_obj(out), _edited(3, 9, [6]))
    _eq(_get(top), _bprot(data.replace("status: missing", "status: drafted")).encode("utf-8"), "the line unchanged")
    data = MINI_W.replace(WALK8, "    walkthrough: U-001\n")
    top = _repo(tmp, data, "plain")
    before = _stat(top)
    code, out, err = _edit(top, "U-001", "missing", walkthrough="U-001")
    _eq((code, out and _obj(out), err), (0, _edited(3, 9, [], ()), ""), "plain, nothing to change")
    _eq((_get(top), _stat(top)), (data.encode("utf-8"), before), "plain, nothing written")


def case_edit_walkthrough_cleared(tmp):
    """CAPTURE-STALE: --walkthrough null, /docs-capture --discard's move back. --from captured --status missing writes
    null over the walkthrough's id, plain or quoted, its comment and a CRLF ending kept, and the status; a walkthrough
    already unset is left as it is, the status alone changing; one holding a block, or a value this reader cannot read
    as text, is refused, walkthrough-set, its line; an entry with no walkthrough line, no-walkthrough; and a unit
    another writer moved, status-differs, before any of them. Each refusal writes nothing."""
    captured = MINI_W.replace("status: missing", "status: captured")
    for name, line, eol in (("plain", "    walkthrough: U-001\n", "\n"), ("quoted", "    walkthrough: 'U-001'\n", "\n"),
                            ("commented", "    walkthrough: U-001   # the capture\n", "\n"),
                            ("crlf", "    walkthrough: U-001\n", "\r\n")):
        data = captured.replace(WALK8, line).replace("\n", eol)
        top = _repo(tmp, data, name)
        code, out, err = _edit(top, "U-001", "missing", frm="captured", walkthrough="null")
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), _edited(3, 9, [6, 8]), name)
        want = line.replace("'U-001'", "null").replace("U-001", "null")
        _eq(_get(top), _bprot(MINI_W.replace(WALK8, want).replace("\n", eol)).encode("utf-8"), name)
    for name, line in (("null", WALK8), ("tilde", "    walkthrough: ~\n"), ("empty", "    walkthrough:\n")):
        data = captured.replace(WALK8, line)
        top = _repo(tmp, data, "unset-" + name)
        code, out, err = _edit(top, "U-001", "missing", frm="captured", walkthrough="null")
        _eq((code, err, _obj(out)), (0, "", _edited(3, 9, [6])), "unset " + name)
        _eq(_get(top), _bprot(data.replace("status: captured", "status: missing")).encode("utf-8"), "unset " + name)
    for name, lines in (("child", "    walkthrough:\n      id: U-001\n"), ("escaped", "    walkthrough: \"U-\\x30\"\n")):
        data = captured.replace(WALK8, lines)
        top = _repo(tmp, data, name)
        _edit_refused(top, data, {"refused": "walkthrough-set", "line": 8, "reason": None}, "U-001", "missing",
                      frm="captured", walkthrough="null")
    data = MINI.replace("status: missing", "status: captured")
    top = _repo(tmp, data, "no-key")
    _edit_refused(top, data, {"refused": "no-walkthrough", "line": 3, "reason": None}, "U-001", "missing",
                  frm="captured", walkthrough="null")
    data = captured.replace("status: captured", "status: drafted").replace(WALK8, "    walkthrough: U-001\n")
    top = _repo(tmp, data, "moved")
    _edit_refused(top, data, {"refused": "status-differs", "line": 6, "reason": None}, "U-001", "missing",
                  frm="captured", walkthrough="null")


def case_edit_clear_stale_reason(tmp):
    """--clear-stale-reason: null over the unit's stale_reason, whatever one-line value stands there -- plain, quoted
    either way, holding what this reader cannot read as text (an escape), a flow collection --, its indent, its trailing
    comment and a CRLF ending kept, beside the move of the status, in the one edit; another unit's reason, and a key of
    that name nested in this one, stand. An unset one, or a unit without the key, is no refusal: the status alone
    changes. A block under the key is refused, stale-reason-block, its line, and a unit another writer moved,
    status-differs, before it, nothing written. Without the flag the reason stands as it was. A clear written wrong is
    caught before the write, exit 2; and an edit that would change nothing writes nothing. Each edit that takes the unit
    out of stale leaves its trace, TRACE and the time, at the end of the stale_reason: line, unset or not, or, in an entry
    without that key, of the status: line."""
    stale, trace = MINI.replace("status: missing", "status: stale"), TRACE + EDIT_AT
    for name, value, tail in (
            ("plain", "a screen changed", ""), ("single", "'it''s old'", ""),
            ("double", '"published; a.md 1..2; x"', ""),
            ("escaped", '"the \\"Pay\\" button; C:\\\\x # no comment"', ""),
            ("commented", '"published; it moved"', "   # by hand"), ("hash", '"a # b"', ' # "c"'), ("empty", '""', ""),
            ("flow", "[a, 'b']", "")):
        for eol in ("\n", "\r\n"):
            line = STATUS6.replace("missing  ", "stale  ") + "    stale_reason: %s" + tail + "\n"
            data = MINI.replace(STATUS6, line % value).replace("\n", eol)
            want = MINI.replace(STATUS6, (line.replace("status: stale", "status: verified") % "null")[:-1] + trace + "\n"
                                ).replace("\n", eol)
            label = name + ("-crlf" if eol == "\r\n" else "")
            top = _repo(tmp, data, label)
            code, out, err = _edit(top, "U-001", "verified", frm="stale", clear=True)
            _eq((code, err), (0, ""), label)
            _eq(_obj(out), _edited(3, 9, [6, 7]), label)
            _eq(_get(top), _bprot(want).encode("utf-8"), label)
    kept = stale.replace("    page_path: null\n", '    stale_reason: "old"\n    page_path: null\n')
    top = _repo(tmp, kept, "kept")
    code, out, err = _edit(top, "U-001", "verified", frm="stale")
    _eq((code, err, _obj(out)), (0, "", _edited(3, 9, [6, 7])), "without the flag")
    _eq(_get(top), _bprot(kept.replace("status: stale", "status: verified").replace('"old"', '"old"' + trace)).encode(
        "utf-8"), "without the flag")
    near = kept.replace("    blocked_by: []\n", '    notes:\n      stale_reason: "mine"\n    blocked_by: []\n'
                        '  - id: U-002\n    status: stale\n    stale_reason: "theirs"\n')
    top = _repo(tmp, near, "near")
    code, out, err = _edit(top, "U-001", "verified", frm="stale", clear=True)
    _eq((code, err, _obj(out)), (0, "", _edited(3, 11, [6, 7])), "its own alone")
    _eq(_get(top), _bprot(near.replace("status: stale", "status: verified", 1).replace('"old"', "null" + trace)).encode(
        "utf-8"), "its own alone")
    for name, line in (("absent", ""), ("null", "    stale_reason: null\n"), ("tilde", "    stale_reason: ~ # none\n"),
                       ("unset", "    stale_reason:\n")):
        data = stale.replace("    page_path: null\n", line + "    page_path: null\n")
        top = _repo(tmp, data, "unset-" + name)
        code, out, err = _edit(top, "U-001", "verified", frm="stale", clear=True)
        _eq((code, err, _obj(out)), (0, "", _edited(3, 9 if line else 8, [6, 7] if line else [6])), "unset " + name)
        home = line[:-1] or "# missing|drafted"
        _eq(_get(top), _bprot(data.replace("status: stale", "status: verified").replace(home, home + trace, 1)).encode(
            "utf-8"), "unset " + name)
        before = _stat(top)
        code, out, err = _edit(top, "U-001", "verified", clear=True)
        _eq((code, err, _obj(out)["changed"], _IO["writes"], _stat(top)), (0, "", [], 0, before), "again " + name)
    for name, lines in (("map", "    stale_reason:\n      why: it moved\n"),
                        ("list", "    stale_reason: # two\n      - it moved\n      - and again\n")):
        data = stale.replace("    page_path: null\n", lines + "    page_path: null\n")
        top = _repo(tmp, data, name)
        _edit_refused(top, data, {"refused": "stale-reason-block", "line": 7, "reason": None}, "U-001", "verified",
                      frm="stale", clear=True)
        _edit_refused(top, data, {"refused": "status-differs", "line": 6, "reason": None}, "U-001", "verified",
                      frm="drafted", clear=True)
    top, real = _repo(tmp, kept, "wrong"), _replace
    got = _with("_replace", lambda line, value, new: real(line, value, "nil" if new == "null" else new),
                lambda: _edit(top, "U-001", "verified", frm="stale", clear=True))
    _eq(got, (2, "", "backlog-lines: not run (%s)\n" % WHY_INTERNAL), "a clear written wrong")
    _eq((_IO["writes"], _get(top)), (0, kept.encode("utf-8")), "a clear written wrong: nothing written")
    for extra in (["--clear-stale-reason", "--clear-stale-reason"], ["--clear-stale-reason=x"],
                  ["--clear-stale-reason", "x"]):
        code, out, err = _call(["edit", "--repo", top, "--id", "U-001", "--status", "verified"] + extra)
        _refused(code, out, err, WHY_USAGE)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (extra,))


def case_edit_stale_trace(tmp):
    """The trace an edit out of stale leaves (backlog-format section 3): exactly ` # out of stale <time>`, one space
    before its #, the time _utc_now's, UTC to the second. It takes an earlier one's place, wherever that stands in the
    comment of either line, a time a person wrote another way among them, so that a unit holds one; a person's own words
    stay, theirs before it. An edit that leaves no stale -- another status, or stale to stale -- writes none and leaves
    one that stands there; a trace written wrong is caught before the write."""
    old, new = TRACE + "2026-12-01T10:00:00Z", TRACE + EDIT_AT
    keyless = MINI.replace(STATUS6, "    status: stale%s\n")
    keyed = MINI.replace(STATUS6, "    status: stale%s\n    stale_reason: %s\n")
    for name, data, want in (
            ("an earlier one", keyed % ("", "null" + old), ("", "null" + new)),
            ("a person's words before it", keyed % ("", '"x" # ask Ann' + old), ("", "null # ask Ann" + new)),
            ("a person's words after it", keyed % ("", '"x"' + old + "  # ask Ann  "), ("", "null # ask Ann" + new)),
            ("a time by hand", keyed % ("", "null   # out of stale 2026-12-24 14:05"), ("", "null" + new)),
            ("words like it", keyed % ("", "null # out of stale since May"), ("", "null # out of stale since May" + new)),
            ("a reason that holds it", keyed % ("", '"x # out of stale 2026-12-01"'), ("", "null" + new)),
            ("one on the status line", keyed % (old, '"x"'), ("", "null" + new)),
            ("the status line's words", keyed % ("  # ours  " + old + " # and mine ", '"x"'),
             ("  # ours # and mine ", "null" + new)),
            ("the status line untouched", keyed % ("  # ours  ", '"x"'), ("  # ours  ", "null" + new)),
            ("no key", keyless % "", (new,)), ("no key, an earlier one", keyless % old, (new,)),
            ("no key, words", keyless % (" # by Ann " + old), (" # by Ann" + new,))):
        for eol in ("\n", "\r\n"):
            top = _repo(tmp, data.replace("\n", eol), (name + repr(eol)).replace("\\", ""))
            code, out, err = _edit(top, "U-001", "drafted", frm="stale", clear=True)
            form = (keyed if len(want) == 2 else keyless).replace("status: stale", "status: drafted")
            _eq((code, err, _get(top).decode("utf-8")), (0, "", _bprot((form % want).replace("\n", eol))), name)
            _eq(_obj(out)["changed"], [6, 7][:len(want)], name)
    for name, frm, to in (("marked again", "verified", "stale"), ("no stale in it", "verified", "published")):
        top = _repo(tmp, keyed.replace("stale%", frm + "%") % (" # ours", "null" + old), name)
        code, out, err = _edit(top, "U-001", to, frm=frm)
        _eq((code, err, _get(top).decode("utf-8")), (0, "", _bprot(keyed.replace("stale%", to + "%") % (
            " # ours", "null" + old))), name)
    for form, had in ((keyed, ("", '"x"')), (keyless, "")):  # stale to stale, as a walk that settles nothing writes it
        top = _repo(tmp, form % had, "blocked %d" % len(had))
        code, out, err = _edit(top, "U-001", "stale", frm="stale", block="claims-unresolved")
        _eq((code, err, _get(top).decode("utf-8")), (0, "", _bprot((form % had).replace("[]", "[claims-unresolved]"))),
            "still stale")
    top = _repo(tmp, keyless % "", "clock")
    before = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    code, out, err = _call(["edit", "--repo", top, "--id", "U-001", "--status", "verified"])
    got = re.search("    status: verified" + TRACE + "(.*)\n", _get(top).decode("utf-8")).group(1)
    _true(STAMP_AT_RE.fullmatch(got) is not None, "the clock's form")
    _true(before <= datetime.datetime.strptime(got, "%Y-%m-%dT%H:%M:%S%z") <= datetime.datetime.now(
        datetime.timezone.utc), "the clock's time")
    top = _repo(tmp, keyed % ("", '"x"'), "wrong")
    got = _with("_leave_trace", lambda entry, held, texts, at: None, lambda: _edit(top, "U-001", "verified", clear=True))
    _eq(got, (2, "", "backlog-lines: not run (%s)\n" % WHY_INTERNAL), "no trace written")
    _eq(_IO["writes"], 0, "no trace written: nothing is")


def case_edit_trace_stops_merge(tmp):
    """Where two branches move one unit, the trace makes git stop (backlog-format section 3), whichever side merges the
    other, with a stale_reason: key and without one. A What's new page put together again on one branch and verified by
    hand on the other: without the trace the first branch's backlog ends as it began and the merge is clean, the unit
    verified. And a unit verified on a branch while the default branch took it out of stale and marked it again, with no
    reason of its own: git stops while the second mark keeps the comment. Where the comment went with the mark the merge
    is clean, and the mark is lost: the limit that section states."""
    def entry(status, reason=None):
        return MINI.replace(STATUS6, "    status: %s\n" % status + (
            "" if reason is None else "    stale_reason: %s\n" % reason))

    def mark(top, status, reason=None):
        """The unit's status: set by hand to `status`, its comment kept, and, where `reason` is one, its stale_reason:
        line written anew."""
        text = _get(top).decode("utf-8")
        text = re.sub("(?m)^    status: [a-z]+", "    status: " + status, text)
        if reason is not None:
            text = re.sub("(?m)^    stale_reason: .*$", "    stale_reason: " + reason, text)
        _put(top, text)
        _fx(top, "commit", "-qam", status)

    def edit(top, status, at):
        code, _, err = _with("_utc_now", lambda: at, lambda: _call([
            "edit", "--repo", top, "--id", "U-001", "--status", status, "--from", "stale", "--clear-stale-reason"]))
        _eq((code, err), (0, ""), "the edit")
        _fx(top, "commit", "-qam", status)

    def merged(top, into, other):
        """(git's exit code, the unit's status where it is 0) of merging `other` into `into`, taken back after it."""
        _fx(top, "switch", "-q", "--detach", into)
        try:
            _fx(top, "merge", "-q", "--no-ff", "-m", "merge", other)
            code, status = 0, re.search("(?m)^    status: ([a-z]+)", _get(top).decode("utf-8")).group(1)
        except subprocess.CalledProcessError as e:
            code, status = e.returncode, None
            _eq(_fx(top, "ls-files", "-u").count(BACKLOG_PATH), 3, "a conflict in the backlog")
            _fx(top, "merge", "--abort")
        _fx(top, "reset", "-q", "--hard", into)
        return code, status
    stopped = (1, None)
    for key, reason in (("no key", None), ("a key", "null")):
        kept = _bprot(entry("drafted", reason))
        top = _repo(tmp, kept, "news " + key)
        for name in ("again", "hand"):
            _fx(top, "branch", name)
        _fx(top, "switch", "-q", "again")
        mark(top, "stale", None if reason is None else '"its drafts changed"')
        edit(top, "drafted", "2026-12-24T09:00:00Z")
        _fx(top, "switch", "-q", "hand")
        mark(top, "verified")
        _eq([merged(top, *two) for two in (("again", "hand"), ("hand", "again"))], [stopped] * 2, "What's new, " + key)
        _fx(top, "switch", "-q", "again")
        _put(top, kept)
        _fx(top, "commit", "-qam", "no trace")
        _eq(merged(top, "again", "hand"), (0, "verified"), "What's new, no trace, " + key)
        for first in (None, "null", '"one reason"')[(reason is not None):(1 + 2 * (reason is not None))]:
            top = _repo(tmp, _bprot(entry("stale", first)), "round " + key + str(first)[:4])
            _fx(top, "branch", "work")
            edit(top, "verified", "2026-12-24T10:00:00Z")
            mark(top, "stale")
            _fx(top, "switch", "-q", "work")
            edit(top, "verified", "2026-12-24T11:00:00Z")
            _eq([merged(top, *two) for two in (("main", "work"), ("work", "main"))], [stopped] * 2,
                "marked again, the comment kept, %s, %s" % (key, first))
            _fx(top, "switch", "-q", "main")
            _put(top, _bprot(entry("stale", first)))
            _fx(top, "commit", "-qam", "the comment removed")
            _eq([merged(top, *two) for two in (("main", "work"), ("work", "main"))], [(0, "verified")] * 2,
                "marked again, the comment removed, %s, %s" % (key, first))


def case_edit_readback_pinned(tmp):
    """edit's read-back of what it is about to write catches a walkthrough value written wrong: with _replace wrapped
    so that the walkthrough line takes U-002 in place of null -- --walkthrough null, /docs-capture --discard's move
    back -- or in place of the id asked for, edit exits 2, WHY_INTERNAL, the backlog's bytes, inode and mtime as they
    were. Unwrapped, each writes (edit_walkthrough_cleared, edit_walkthrough_unset)."""
    real = _replace

    def wrong(line, value, new):
        return real(line, value, "U-002" if new in ("null", "U-001") else new)
    refused = (2, "", "backlog-lines: not run (%s)\n" % WHY_INTERNAL)
    for name, data, status, frm, walkthrough in (
            ("clear", MINI_W.replace("status: missing", "status: captured").replace(WALK8, "    walkthrough: U-001\n"),
             "missing", "captured", "null"),
            ("set", MINI_W, "captured", "missing", "U-001")):
        top = _repo(tmp, data, name)
        before = _stat(top)
        got = _with("_replace", wrong, lambda: _edit(top, "U-001", status, frm=frm, walkthrough=walkthrough))
        _eq(got, refused, "--walkthrough %s written wrong: exit 2" % walkthrough)
        _eq((_IO["writes"], _get(top), _stat(top)), (0, data.encode("utf-8"), before),
            "--walkthrough %s written wrong: nothing written" % walkthrough)


def case_edit_no_walkthrough_key(tmp):
    top = _repo(tmp, MINI)
    _edit_refused(top, MINI, {"refused": "no-walkthrough", "line": 3, "reason": None}, "U-001", "drafted",
                  walkthrough="U-001")


def case_edit_block_sets(tmp):
    """An empty blocked_by -- [] or an empty value, with a comment or without -- takes [<token>]. The record move's
    three flags together change two lines; over a backlog dirty on another line the same edit is undone, exit 4."""
    for name, line, want in (("flow", "    blocked_by: []\n", "    blocked_by: [claims-unresolved]\n"),
                             ("empty", "    blocked_by:\n", "    blocked_by: [claims-unresolved]\n"),
                             ("commented", "    blocked_by:   # none\n",
                              "    blocked_by: [claims-unresolved]   # none\n")):
        data = MINI.replace("    blocked_by: []\n", line)
        top = _repo(tmp, data, name)
        code, out, err = _edit(top, "U-001", "missing", block="claims-unresolved")
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), _edited(3, 8, [8]), name)
        _eq(_get(top), _bprot(data.replace(line, want)).encode("utf-8"), name)
    data = MINI_W.replace("status: missing", "status: drafted")
    want = data.replace(WALK8, "    walkthrough: U-001\n").replace("blocked_by: []", "blocked_by: [claims-unresolved]")
    top = _repo(tmp, data, "record")
    code, out, err = _edit(top, "U-001", "drafted", frm="drafted", walkthrough="U-001", block="claims-unresolved")
    _eq((code, err), (0, ""), "the record move")
    _eq(_obj(out), _edited(3, 9, [8, 9]), "the record move")
    _eq(_get(top), _bprot(want).encode("utf-8"), "the record move")
    top = _repo(tmp, data, "undone")
    dirty = data.replace("schema_version: 1\n", "schema_version: 1  # touched\n")
    _put(top, dirty)
    code, out, err = _edit(top, "U-001", "drafted", frm="drafted", walkthrough="U-001", block="claims-unresolved")
    _eq((code, err), (4, ""), "undone")
    _eq(_obj(out), dict(_edited(3, 9, [8, 9]), undone="hunk-outside"), "undone")
    _eq(_get(top), dirty.encode("utf-8"), "byte-equal to what it read")


def case_edit_block_refused(tmp):
    """A blocked_by holding anything but [] or an empty value -- a token, the same token, a block sequence, null, ~, or
    an empty flow sequence spelled other than [] -- is blocked: exit 3, its line."""
    for name, lines in (("token", "    blocked_by: [env-down]\n"),
                        ("same-token", "    blocked_by: [claims-unresolved]\n"),
                        ("sequence", "    blocked_by:\n      - env-down\n"),
                        ("null", "    blocked_by: null\n"),
                        ("tilde", "    blocked_by: ~\n"),
                        ("spaced", "    blocked_by: [ ]\n")):
        data = MINI.replace("    blocked_by: []\n", lines)
        top = _repo(tmp, data, name)
        _edit_refused(top, data, {"refused": "blocked", "line": 8, "reason": None}, "U-001", "missing",
                      block="claims-unresolved")


def case_edit_no_blocked_by_key(tmp):
    data = MINI.replace("    blocked_by: []\n", "")
    top = _repo(tmp, data)
    _edit_refused(top, data, {"refused": "no-blocked-by", "line": 3, "reason": None}, "U-001", "missing",
                  block="claims-unresolved")


def case_edit_record_noop(tmp):
    """The record move over a unit that already holds what it asks: exit 0, changed empty, nothing written."""
    for name, data, flags in (("status", DRAFTED, {}),
                              ("walkthrough", MINI_W.replace("status: missing", "status: drafted")
                               .replace(WALK8, "    walkthrough: U-001\n"), {"walkthrough": "U-001"})):
        top = _repo(tmp, data, name)
        before = _stat(top)
        code, out, err = _edit(top, "U-001", "drafted", frm="drafted", **flags)
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), _edited(3, 8 if name == "status" else 9, [], ()), name)
        _eq(_IO["writes"], 0, name + ": nothing written")
        _eq((_get(top), _stat(top)), (data.encode("utf-8"), before), name + ": bytes, inode and mtime")


# --walkthrough values in the unit-id class that YAML reads, written plain, as no string, one row per form: null (the
# one that would read back as no walkthrough), YAML 1.1's and 1.2's booleans, integers (decimal, 1.1's octal, hex,
# binary, underscores; 1.2's octal), floats (1.1's dotted forms, the spec's wider one, 1.2's exponent forms) and a date
# (two digits each, as YAML 1.1 has it, and one, as some loaders take it). `~` is outside the class already, and its row
# holds that too.
NON_STRING_IDS = ("null", "Null", "NULL", "~", "true", "True", "FALSE", "yes", "No", "ON", "off", "y", "N", "123", "0",
                  "017", "08", "0x1F", "0o17", "0b101", "1_000", "1__", "1.5", "1.", "1.2.3", "1e3", "1E-3", "1.5e3",
                  "2026-11-18", "2026-1-5")
# Ids near those forms that YAML reads as strings, which --walkthrough takes.
STRING_IDS = ("U-001", "W-9", "1-2", "inf", "nan", "x1e3", "0x", "0b2", "1_000e3", "1.2-3", "2026-11", "Y2K",
              "nullable", "onboarding", "yes-no")


def case_edit_new_flags_bad_args(tmp):
    """Each new flag outside its class, given twice or as --flag=value: exit 2, nothing read, run or written. A
    --walkthrough YAML reads as no string is outside its class, but null, which clears the walkthrough
    (edit_walkthrough_cleared); one near such a form passes."""
    top = _repo(tmp, MINI)
    before = _stat(top)
    edit = ["edit", "--repo", top, "--id", "U-001", "--status", "drafted"]
    for extra, why in ((["--from", "Drafted!"], WHY_FROM), (["--from", "null"], WHY_FROM),
                       (["--walkthrough", "../x"], WHY_WALKTHROUGH), (["--walkthrough", "U-001\n"], WHY_WALKTHROUGH),
                       (["--block", "a b"], WHY_BLOCK), (["--block", "true"], WHY_BLOCK),
                       (["--from", "drafted", "--from", "drafted"], WHY_USAGE),
                       (["--walkthrough", "U-001", "--walkthrough", "U-001"], WHY_USAGE),
                       (["--block", "x", "--block", "x"], WHY_USAGE), (["--block=x"], WHY_USAGE),
                       (["--from"], WHY_USAGE)) + tuple((["--walkthrough", v], WHY_WALKTHROUGH)
                                                        for v in NON_STRING_IDS if v != "null"):
        code, out, err = _call(edit + extra)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (extra,))
    for v in STRING_IDS + ("null",):
        _eq(_args(edit + ["--walkthrough", v])[1][5], v, "%r passes" % v)
    for flag in ("--from", "--walkthrough", "--block"):  # edit's flags, unknown to moved
        code, out, err = _call(["moved", "--repo", top, "--base", "main", "--id", "U-001", flag, "x"])
        _refused(code, out, err, WHY_USAGE)
    _eq((_get(top), _stat(top)), (MINI.encode("utf-8"), before), "untouched")


# ---- export ----

def _bytes_of(path):
    with open(path, "rb") as fh:
        return fh.read()


def _put_files(top, files, execs=()):
    """Each of `files`, {path: bytes}, under `top` -- a str value is the target of a symbolic link made there -- and
    each path in `execs` made executable."""
    for rel, data in files.items():
        p = os.path.join(top, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if isinstance(data, str):
            os.symlink(data, p)
        else:
            with open(p, "wb") as fh:
                fh.write(data)
        if rel in execs:
            os.chmod(p, 0o755)


def _src(tmp, files, name="src", execs=()):
    """A source repository at <tmp>/<name> whose one commit holds `files`, as _put_files writes them; (its path, the
    commit's object id)."""
    top = os.path.join(tmp, name)
    os.makedirs(top)
    _fx(top, "init", "-q", "-b", "main")
    _put_files(top, files, execs)
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "source")
    return top, _fx(top, "rev-parse", "HEAD").strip()


def _fx_in(cwd, data, *args):
    """_fx with `data` on git's stdin."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({"GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"})
    r = subprocess.run(["git", "-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid", *args],
                       cwd=cwd, env=env, check=True, input=data, capture_output=True)
    return r.stdout.decode("utf-8", "replace")


def _commit_entry(top, mode, oid, path):
    """A commit on top of HEAD adding the index entry `path`, with `mode` and object `oid`, which no working tree
    file need hold; the new commit's object id."""
    _fx(top, "update-index", "--add", "--cacheinfo", "%s,%s,%s" % (mode, oid, path))
    _fx(top, "commit", "-qm", "an entry")
    return _fx(top, "rev-parse", "HEAD").strip()


def _xdir(tmp):
    """A new directory to hold an export's --out and --manifest: (it, --out, --manifest)."""
    d = os.path.join(tmp, "x")
    os.mkdir(d)
    return d, os.path.join(d, "out"), os.path.join(d, "out.files")


def _export(repo, commit, out, manifest, *flags):
    return _call(["export", "--repo", repo, "--commit", commit, "--out", out, "--manifest", manifest, *flags])


def _export_ok(repo, commit, out, manifest, *flags):
    """export's JSON object and its stdout, where it exits 0 with an empty stderr."""
    code, stdout, err = _export(repo, commit, out, manifest, *flags)
    _eq((code, err), (0, ""), "export's exit and stderr")
    return _obj(stdout), stdout


def _manifest(path):
    """The manifest's pairs, (written path, repository path) as bytes, its NUL-separated layout checked."""
    data = _bytes_of(path)
    if not data:
        return []
    _true(data.endswith(b"\0"), "the manifest ends with a NUL")
    parts = data[:-1].split(b"\0")
    _eq(len(parts) % 2, 0, "the manifest holds pairs")
    return list(zip(parts[0::2], parts[1::2]))


def _files(out):
    """{path relative to `out`, as bytes: bytes} of every file under `out`; anything but a directory or a regular
    file -- a symbolic link among them -- fails the case."""
    got, root = {}, os.fsencode(out)
    for dirpath, dirnames, filenames in os.walk(root):
        for n in dirnames + filenames:
            p = os.path.join(dirpath, n)
            st = os.lstat(p)
            _true(stat.S_ISDIR(st.st_mode) or stat.S_ISREG(st.st_mode), "%r is a directory or a regular file" % p)
            if stat.S_ISREG(st.st_mode):
                got[os.path.relpath(p, root)] = _bytes_of(p)
    return got


def _skipped(**counts):
    return dict({"link": 0, "submodule": 0, "other": 0, "name": 0, "large": 0}, **counts)


def case_export_whole_tree(tmp):
    """--whole over nested directories, an executable and a non-ASCII UTF-8 name: each file byte-equal under --out,
    mode 0600 in a tree of mode 0700, the manifest pairing each written path with its repository path in tree order,
    files and bytes right, nothing else written, and the clone's index and working tree untouched -- with a GIT_DIR,
    GIT_WORK_TREE, GIT_INDEX_FILE and GIT_OBJECT_DIRECTORY in the environment naming another repository, which no git
    call export makes may read."""
    files = {"README.md": b"# top\n", "src/app.ts": b"export const x = 1;\r\n", "src/deep/er/mod.py": b"X = 2\n",
             "bin/run.sh": b"#!/bin/sh\necho hi\n", "docs/café.md": "café — ok\n".encode("utf-8")}
    top, oid = _src(tmp, files, execs=("bin/run.sh",))
    _eq(_fx(top, "ls-tree", "HEAD", "bin/run.sh").split(" ")[0], "100755", "the fixture's executable")
    status = _fx(top, "status", "--porcelain")
    index = os.path.join(top, ".git", "index")
    before = (_bytes_of(index), os.stat(index).st_mtime_ns)
    other, _ = _src(tmp, {"other.txt": b"another repository\n"}, name="other")
    hostile = {"GIT_DIR": os.path.join(other, ".git"), "GIT_WORK_TREE": other, "GIT_INDEX_FILE": index + ".other",
               "GIT_OBJECT_DIRECTORY": os.path.join(other, ".git", "objects")}
    saved = {k: os.environ.get(k) for k in hostile}
    d, out, man = _xdir(tmp)
    os.environ.update(hostile)
    try:
        obj, _ = _export_ok(top, oid, out, man, "--whole")
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    _eq(_files(out), {k.encode("utf-8"): v for k, v in files.items()}, "the files written")
    tree = [p.encode("utf-8") for p in _fx(top, "ls-tree", "-r", "-z", "--name-only", oid).split("\0") if p]
    _eq(_manifest(man), [(p, p) for p in tree], "the manifest, in tree order")
    _eq(obj, {"files": 5, "bytes": sum(len(v) for v in files.values()), "skipped": _skipped(), "paths": {}})
    _eq(sorted(os.listdir(d)), ["out", "out.files"], "nothing else written")
    for dirpath, dirnames, filenames in os.walk(out):
        _eq(stat.S_IMODE(os.stat(dirpath).st_mode), 0o700, "%s's mode" % dirpath)
        for n in filenames:
            _eq(stat.S_IMODE(os.stat(os.path.join(dirpath, n)).st_mode), 0o600, "%s's mode" % n)
    _eq((_bytes_of(index), os.stat(index).st_mtime_ns), before, "the clone's index untouched")
    _eq(_fx(top, "status", "--porcelain"), status, "the clone's working tree untouched")


def case_export_links_not_followed(tmp):
    """A committed link to a file outside the repository, and one to a directory holding files: no path made for
    either, skipped.link 2, and the file outside -- the sentinel -- and its directory unchanged. A directory export
    has just made, --out or one under it, swapped for a link to that directory before export opens it: exit 2, and
    nothing written through the link."""
    outside = os.path.join(tmp, "outside")
    os.mkdir(outside)
    sentinel = os.path.join(outside, "secret.txt")
    _put_files(outside, {"secret.txt": b"secret\n", "more.txt": b"more\n"})
    mtime = os.stat(sentinel).st_mtime_ns
    top, oid = _src(tmp, {"a.txt": b"a\n", "lnfile": sentinel, "lndir": outside})
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, oid, out, man, "--whole")
    _eq(sorted(os.listdir(out)), ["a.txt"], "no path made for either link")
    _eq(_files(out), {b"a.txt": b"a\n"}, "the regular file alone")
    _eq(_manifest(man), [(b"a.txt", b"a.txt")])
    _eq(obj, {"files": 1, "bytes": 2, "skipped": _skipped(link=2), "paths": {}})
    _eq((_bytes_of(sentinel), os.stat(sentinel).st_mtime_ns), (b"secret\n", mtime), "the sentinel unchanged")
    _eq(sorted(os.listdir(outside)), ["more.txt", "secret.txt"], "nothing written outside")
    top2, oid2 = _src(tmp, {"a.txt": b"a\n", "c/d.txt": b"d\n"}, name="src2")
    real = _make_dir
    for victim, base in ((b"c", "o1"), (b"o2", "o2")):  # a directory under --out, and --out itself
        def swapping(name, dfd):  # another process swaps the new directory for a link before it is opened
            real(name, dfd)
            if name == victim:
                os.rmdir(name, dir_fd=dfd)
                os.symlink(outside, name, dir_fd=dfd)
        out2, man2 = os.path.join(d, base), os.path.join(d, base + ".files")
        code, stdout, err = _with("_make_dir", swapping, lambda: _export(top2, oid2, out2, man2, "--whole"))
        _refused(code, stdout, err, WHY_EXPORT_WRITE)
        _eq(sorted(os.listdir(outside)), ["more.txt", "secret.txt"], "%r swapped: nothing written through it" % victim)


def case_export_submodule_skipped(tmp):
    """A gitlink entry: skipped.submodule 1, nothing made for it."""
    top, first = _src(tmp, {"a.txt": b"a\n"})
    oid = _commit_entry(top, "160000", first, "vendor/lib")
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, oid, out, man, "--whole")
    _eq(obj, {"files": 1, "bytes": 2, "skipped": _skipped(submodule=1), "paths": {}})
    _eq(sorted(os.listdir(out)), ["a.txt"], "nothing made for the submodule")


def case_export_name_out_of_class(tmp):
    """Names holding a newline, a tab and a U+202E: skipped.name 3, none in stdout or the manifest. And a tree a
    committer built by hand, holding a directory .GIT, which git itself refuses to add: skipped name. A name above
    4,096 bytes is outside the class; one under it whose path under --out reaches the file system's PATH_MAX, which no
    reader could open by its absolute path: skipped name."""
    names = ("new\nline.txt", "tab\there.txt", "bidi\u202etxt.md")
    top, oid = _src(tmp, dict({"ok.txt": b"ok\n"}, **{n: b"x\n" for n in names}))
    d, out, man = _xdir(tmp)
    obj, stdout = _export_ok(top, oid, out, man, "--whole")
    _eq(obj, {"files": 1, "bytes": 3, "skipped": _skipped(name=3), "paths": {}})
    _eq(_files(out), {b"ok.txt": b"ok\n"})
    raw = _bytes_of(man)
    for n in names:
        _true(n.encode("utf-8") not in raw, "%r is not in the manifest" % n)
        _true(n not in stdout and json.dumps(n)[1:-1] not in stdout, "%r is not in stdout" % n)
    blob = _fx(top, "rev-parse", oid + ":ok.txt").strip()
    sub = _fx_in(top, b"100644 blob %s\tconfig\n" % blob.encode(), "mktree").strip()
    tree = _fx_in(top, b"040000 tree %s\t.GIT\n100644 blob %s\tok.txt\n" % (sub.encode(), blob.encode()),
                  "mktree").strip()
    crafted = _fx(top, "commit-tree", "-m", "crafted", tree).strip()
    out2, man2 = os.path.join(d, "out2"), os.path.join(d, "out2.files")
    obj, _ = _export_ok(top, crafted, out2, man2, "--whole")
    _eq((obj["skipped"], sorted(os.listdir(out2))), (_skipped(name=1), ["ok.txt"]), "a .GIT segment, in any case")
    _eq((_name_in_class(b"a/" * 2047 + b"bc"), _name_in_class(b"a/" * 2048 + b"b")), (True, False),
        "the name class: 4,096 bytes and no more")
    child = _fx_in(top, b"100644 blob %s\t%s\n" % (blob.encode(), b"f" * 60), "mktree").strip()
    for _ in range(19):  # with the one below, 20 directories of 200 bytes over a 60-byte file: 4,080 bytes
        child = _fx_in(top, b"040000 tree %s\t%s\n" % (child.encode(), b"s" * 200), "mktree").strip()
    tree = _fx_in(top, b"040000 tree %s\t%s\n100644 blob %s\tok.txt\n" % (child.encode(), b"s" * 200,
                                                                         blob.encode()), "mktree").strip()
    deep = _fx(top, "commit-tree", "-m", "deep", tree).strip()
    out3, man3 = os.path.join(d, "out3"), os.path.join(d, "out3.files")
    obj, _ = _export_ok(top, deep, out3, man3, "--whole")
    _eq((obj["skipped"], sorted(os.listdir(out3))), (_skipped(name=1), ["ok.txt"]), "a path past PATH_MAX under --out")


def case_export_ignore_files_renamed(tmp):
    """.gitignore, sub/.ignore and .rgignore are written as that name plus .exported, byte-equal, the manifest
    pairing each with its repository path, nothing skipped; a committed .gitignore.exported beside a .gitignore makes
    the second create fail EEXIST, skipped name."""
    files = {".gitignore": b"ignored-*\n", "sub/.ignore": b"*.log\n", ".rgignore": b"*\n", "sub/a.log": b"log\n"}
    top, oid = _src(tmp, files)
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, oid, out, man, "--whole")
    _eq(_files(out), {b".gitignore.exported": b"ignored-*\n", b"sub/.ignore.exported": b"*.log\n",
                      b".rgignore.exported": b"*\n", b"sub/a.log": b"log\n"}, "the files written")
    _eq(_manifest(man), [(b".gitignore.exported", b".gitignore"), (b".rgignore.exported", b".rgignore"),
                         (b"sub/.ignore.exported", b"sub/.ignore"), (b"sub/a.log", b"sub/a.log")])
    _eq(obj, {"files": 4, "bytes": 22, "skipped": _skipped(), "paths": {}})
    top2, oid2 = _src(tmp, {".gitignore": b"ignored-*\n", ".gitignore.exported": b"committed\n"}, name="src2")
    out2, man2 = os.path.join(d, "out2"), os.path.join(d, "out2.files")
    obj, _ = _export_ok(top2, oid2, out2, man2, "--whole", "--path", ".gitignore.exported")
    _eq(_files(out2), {b".gitignore.exported": b"ignored-*\n"}, "the renamed file, the committed one skipped")
    _eq(_manifest(man2), [(b".gitignore.exported", b".gitignore")])
    _eq(obj, {"files": 1, "bytes": 10, "skipped": _skipped(name=1), "paths": {".gitignore.exported": "skipped"}})


def case_export_large_file_skipped(tmp):
    """Files of 1,048,576 and 1,048,577 bytes: the first exported, the second counted large; a --path naming the
    second is skipped."""
    top, oid = _src(tmp, {"cap.bin": b"a" * 1048576, "over.bin": b"b" * 1048577})
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, oid, out, man, "--whole", "--path", "over.bin")
    _eq(obj, {"files": 1, "bytes": 1048576, "skipped": _skipped(large=1), "paths": {"over.bin": "skipped"}})
    _eq(_files(out), {b"cap.bin": b"a" * 1048576})


def case_export_over_cap(tmp):
    """EXPORT_FILES_CAP set to 3 over four files: exit 3, over-cap, files 4, --out not created; EXPORT_BYTES_CAP set
    one under the bytes the same; each cap met exactly exports."""
    top, oid = _src(tmp, {"a": b"1", "b": b"22", "c": b"333", "d": b"4444"})
    d, out, man = _xdir(tmp)
    for cap, value in (("EXPORT_FILES_CAP", 3), ("EXPORT_BYTES_CAP", 9)):
        code, stdout, err = _with(cap, value, lambda: _export(top, oid, out, man, "--whole"))
        _eq((code, err), (3, ""), cap)
        _eq(_obj(stdout), {"refused": "over-cap", "files": 4, "bytes": 10}, cap)
        _eq(os.listdir(d), [], cap + ": nothing created")
    for cap, value in (("EXPORT_FILES_CAP", 4), ("EXPORT_BYTES_CAP", 10)):
        out, man = os.path.join(d, cap), os.path.join(d, cap + ".files")
        obj, _ = _with(cap, value, lambda: _export_ok(top, oid, out, man, "--whole"))
        _eq((obj["files"], obj["bytes"]), (4, 10), cap + " met exactly")


def case_export_commit_absent(tmp):
    """An object id the clone does not hold, and one naming a blob: exit 3, commit-absent, nothing created."""
    top, oid = _src(tmp, {"a.txt": b"a\n"})
    d, out, man = _xdir(tmp)
    for commit in ("de" * 20, _fx(top, "rev-parse", oid + ":a.txt").strip()):
        code, stdout, err = _export(top, commit, out, man, "--whole")
        _eq((code, err), (3, ""), commit)
        _eq(_obj(stdout), {"refused": "commit-absent", "files": None, "bytes": None}, commit)
        _eq(os.listdir(d), [], "nothing created")


def case_export_paths_at_ref(tmp):
    """An older commit, --path a file and a directory, without --whole: only those exported, at that commit, both
    exported. A --path holding a glob character, or opening as pathspec magic does, is a literal path."""
    top, old = _src(tmp, {"src/a.ts": b"old a\n", "src/sub/b.ts": b"old b\n", "lib/c.ts": b"c\n", "README.md": b"r\n",
                          "lit/a*b.txt": b"star\n", "lit/aXb.txt": b"x\n"})
    _put_files(top, {"src/a.ts": b"new a\n", "lib/d.ts": b"d\n"})
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "newer")
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, old, out, man, "--path", "README.md", "--path", "src", "--path", "lit/a*b.txt",
                        "--path", ":/lib")
    _eq(_files(out), {b"README.md": b"r\n", b"src/a.ts": b"old a\n", b"src/sub/b.ts": b"old b\n",
                      b"lit/a*b.txt": b"star\n"})
    _eq(obj, {"files": 4, "bytes": 19, "skipped": _skipped(),
              "paths": {"README.md": "exported", "src": "exported", "lit/a*b.txt": "exported", ":/lib": "absent"}})


def case_export_path_states(tmp):
    """--whole with --path a file, a directory (also as ./dir/ and dir/.), an absent path, a prefix of a name that is
    no path, a link, and a file spelled as a directory (f.txt/.): exported, exported, exported, exported, absent,
    absent, skipped, absent -- f.txt/. as git lists it without --whole."""
    top, oid = _src(tmp, {"f.txt": b"f\n", "dir/g.txt": b"g\n", "dir/h.txt": b"h\n", "ln": "f.txt"})
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, oid, out, man, "--whole", "--path", "f.txt", "--path", "dir", "--path", "./dir/",
                        "--path", "dir/.", "--path", "gone.txt", "--path", "di", "--path", "ln", "--path", "f.txt/.")
    _eq(obj["paths"], {"f.txt": "exported", "dir": "exported", "./dir/": "exported", "dir/.": "exported",
                       "gone.txt": "absent", "di": "absent", "ln": "skipped", "f.txt/.": "absent"})
    _eq(obj["skipped"], _skipped(link=1))
    out2, man2 = os.path.join(d, "out2"), os.path.join(d, "out2.files")
    obj, _ = _export_ok(top, oid, out2, man2, "--path", "f.txt/.")
    _eq((obj["files"], obj["paths"]), (0, {"f.txt/.": "absent"}), "f.txt/. without --whole")


def _held_spelled(top, held):
    """A commit on top of HEAD in which each path of `held`, {path: its text}, is spelled as given, and git's setting as
    `git init` makes it on macOS; its object id."""
    _fx(top, "config", "core.precomposeunicode", "true")
    for path, text in held.items():
        oid = _fx_in(top, text.encode("utf-8"), "hash-object", "-w", "--stdin").strip()
        _fx(top, *AS_SPELLED, "update-index", "--add", "--cacheinfo", "100644,%s,%s" % (oid, path))
    _fx(top, "commit", "-qm", "accented names")
    return _fx(top, "rev-parse", "HEAD").strip()


def _on_a_mac(thunk):
    """thunk() with the script's git composing each argument it is given, as git on macOS does save under AS_SPELLED, in a
    source repository too; on macOS itself that changes nothing."""
    def composing(real):
        def git(top, *args, settings=(), **more):
            if AS_SPELLED[1] not in settings:
                args = [unicodedata.normalize("NFC", os.fsdecode(a)) for a in args]
            return real(top, *args, settings=settings, **more)
        return git
    return _with("_git", composing(_git), thunk)


def _composes(top, commit, path):
    """Whether this git composes a path it is given, as on macOS: it finds `path`, spelled decomposed, held composed."""
    return _fx(top, "ls-tree", commit, "--", path) != ""


def case_export_accented_names(tmp):
    """A path outside ASCII is found as the tree spells it, decomposed or composed, and, where git composes a path, also
    a composed one spelled decomposed: a file, a folder, also as ./dir/, and an --omit; its state is told by the
    spelling --path gave, and the manifest names the tree's own. A decomposed one is not found by a composed --path,
    which git finds under no setting."""
    top, _ = _src(tmp, {"f.txt": b"f\n"})
    low, dot, both = "a\u0304", "e\u0301", "o\u0308"
    up = {c: unicodedata.normalize("NFC", c) for c in (low, dot, both)}
    oid = _held_spelled(top, {low + "/x.txt": "x\n", low + "/y.txt": "y\n", up[dot] + "/z.txt": "z\n", up[dot] + "/w.txt": "w\n",
                              up[both] + ".txt": "o\n"})
    d, _, _ = _xdir(tmp)
    asked = [[low + "/x.txt", up[dot], "f.txt"], ["./" + low + "/", up[both] + ".txt"]]
    if _composes(top, oid, dot):
        asked += [["./" + dot + "/", both + ".txt"], [dot + "/z.txt", low, "f.txt"]]
    held = lambda p: posixpath.normpath(p if low in p else unicodedata.normalize("NFC", p))
    tree = [low + "/x.txt", low + "/y.txt", up[dot] + "/w.txt", up[dot] + "/z.txt", "f.txt", up[both] + ".txt"]
    for n, paths in enumerate(asked):
        out, man = os.path.join(d, "out%d" % n), os.path.join(d, "man%d" % n)
        obj, _ = _export_ok(top, oid, out, man, *(x for p in paths for x in ("--path", p)))
        want = sorted(f.encode("utf-8") for f in tree if any(f == held(p) or f.startswith(held(p) + "/") for p in paths))
        _eq(obj["paths"], dict.fromkeys(paths, "exported"), "states of %r" % paths)
        _eq(sorted(name for _, name in _manifest(man)), want, "files of %r" % paths)
        out, man = os.path.join(d, "omit%d" % n), os.path.join(d, "left%d" % n)
        obj, _ = _export_ok(top, oid, out, man, "--whole", *(x for p in paths for x in ("--omit", p)))
        _eq(sorted(name for _, name in _manifest(man)), sorted({f.encode("utf-8") for f in tree} - set(want)), "left of %r" % paths)
        _eq(sum(obj["omitted"].values()), len(want), "omitted of %r" % paths)
    obj, _ = _export_ok(top, oid, os.path.join(d, "o"), os.path.join(d, "m"), "--path", up[low], "--path", "u\u0308", "--path", "f.txt")
    _eq(obj["paths"], {up[low]: "absent", "u\u0308": "absent", "f.txt": "exported"}, "none under these names")


def case_export_omit(tmp):
    """SELF-GROUND-DV-DC: --omit leaves out a file and a directory beside --whole, compared by segments -- ./docs/
    omitting as docs does, docs-extra/x.py kept where docs is omitted, a link under an omit counted there and never in
    skipped -- and prints each --omit's count after paths, two omits holding one path each counting it; a --path under
    an --omit reads omitted. The page a /docs-verify export omits is in no manifest. An --omit outside the
    relative-path class, above 4,096 bytes, or naming the whole tree is refused, exit 2, nothing read; one given twice
    is taken once. Without --omit the object holds no omitted key (export_whole_tree)."""
    files = {"README.md": b"r\n", "data/nav.yml": b"- a\n", "docs-extra/x.py": b"x = 1\n", "docs/index.md": b"# i\n",
             "docs/guide/a.md": b"# a\n", "docs/ln": "index.md", "src/app.py": b"app\n"}
    top, oid = _src(tmp, files)
    d, out, man = _xdir(tmp)
    obj, stdout = _export_ok(top, oid, out, man, "--whole", "--path", "src/app.py", "--path", "docs/guide",
                             "--omit", "./docs/", "--omit", "data/nav.yml", "--omit", "docs/guide/a.md")
    _eq(sorted(_files(out)), [b"README.md", b"docs-extra/x.py", b"src/app.py"], "the files written")
    _eq(_manifest(man), [(b"README.md", b"README.md"), (b"docs-extra/x.py", b"docs-extra/x.py"),
                         (b"src/app.py", b"src/app.py")], "the manifest, in tree order")
    _eq(obj, {"files": 3, "bytes": 12, "skipped": _skipped(),
              "paths": {"src/app.py": "exported", "docs/guide": "omitted"},
              "omitted": {"./docs/": 3, "data/nav.yml": 1, "docs/guide/a.md": 1}})
    _true(stdout.index('"paths"') < stdout.index('"omitted"'), "omitted printed after paths")
    out2, man2 = os.path.join(d, "out2"), os.path.join(d, "out2.files")
    obj, _ = _export_ok(top, oid, out2, man2, "--whole", "--omit", "docs/guide/a.md", "--omit", "docs/guide/a.md")
    _eq([w for w, _ in _manifest(man2)], [b"README.md", b"data/nav.yml", b"docs-extra/x.py", b"docs/index.md",
                                          b"src/app.py"], "the page alone omitted, the link skipped")
    _eq((obj["files"], obj["skipped"], obj["omitted"]), (5, _skipped(link=1), {"docs/guide/a.md": 1}), "the page")
    out3, man3 = os.path.join(d, "out3"), os.path.join(d, "out3.files")
    obj, _ = _export_ok(top, oid, out3, man3, "--path", "docs", "--path", "src", "--omit", "docs")
    _eq((obj["files"], obj["paths"], obj["omitted"]), (1, {"docs": "omitted", "src": "exported"}, {"docs": 3}),
        "by paths, the omit applied to the listing --path gives")
    base = ["export", "--repo", top, "--commit", oid, "--out", os.path.join(d, "o4"), "--manifest",
            os.path.join(d, "o4.files"), "--whole"]
    for bad in (".", "./", "/.", "", "../x", "a/../b", "/abs", "a\tb", "a" * 4097, "x\udcff"):
        code, stdout, err = _call(base + ["--omit", bad])
        _refused(code, stdout, err, WHY_OMIT)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "--omit %r: nothing read, run or written" % bad)
    for argv in (base + ["--omit=docs"], base + ["--omit"]):
        code, stdout, err = _call(argv)
        _refused(code, stdout, err, WHY_USAGE)
    _eq(_args(base + ["--omit", "docs", "--omit", "docs", "--omit", "a" * 4096])[1][6], ["docs", "a" * 4096],
        "an --omit given twice taken once, one of 4,096 bytes passing")
    code, stdout, err = _call(["check", "--repo", top, "--omit", "docs"])
    _refused(code, stdout, err, WHY_USAGE)


def _br_filter():
    """backlog-run.md section 5 step 6's filter of a return from <top>: the text between its INLINE_LEAD and the quote
    closing it, read from the reference's own bytes."""
    with open(BR_PATH, encoding="utf-8") as fh:
        br = fh.read()
    sec = br[br.index("\n## 5. "):br.index("\n## 6. ")]
    tail = "' '<the return file>' '<the kept file>' '<repo_path>' '<root>' \u2026"
    _eq(sec.count(tail), 1, "section 5 holds one program given the return file, the kept file, repo_path and roots")
    program = sec.split(tail, 1)[0].rsplit(INLINE_LEAD, 1)[1]
    _true(program.isascii() and "'" not in program, "the filter is ASCII, and one single-quoted program")
    return program


def case_top_return_filtered(tmp):
    """SELF-GROUND-DV-DC: backlog-run.md section 5 step 6's filter, run from its own bytes as a command runs it, on a
    return from <top> given the roots ./docs/ -- a root in no root form, read as docs -- and data/nav.yml: each
    evidence path under a root removed -- relative, absolute under repo_path, spelled with a . segment, and one equal
    to a file root -- docs-extra/x.py and src/app.py kept; a path outside repo_path and one holding .. removed as not
    comparable, printed as null; a theme left with no path marked error and the return PARTIAL; the summaries dropped,
    status, repo, repo_path, prep and capability_map kept. A file that is no JSON exits 3, and a capability_map that is
    no list exits 1. docs-write.md, docs-verify.md and docs-capture.md each run it by its section."""
    prog, rp = _br_filter(), os.path.join(tmp, "repo")
    ret = {"status": "OK", "repo": "docs", "repo_path": rp, "prep": {"scanned_ref": "main", "refresh_note": None},
           "reusable_components": ["docs/index.md"], "gap_summary": "see docs/index.md",
           "dependency_coupling": "docs",
           "capability_map": [
               {"theme": "a", "classification": "present", "gap_summary": "docs/index.md", "evidence": [
                   {"path": "docs/index.md", "note": "page"}, {"path": rp + "/docs/guide/a.md"},
                   {"path": "./docs/./b.md"}, {"path": "docs-extra/x.py", "note": "kept"}, {"path": "src/app.py"}]},
               {"theme": "b", "classification": "present", "evidence": [
                   {"path": "data/nav.yml"}, {"path": "/elsewhere/x.py"}, {"path": "src/../docs/c.md"}]},
               {"theme": "c", "classification": "absent", "evidence": None}]}
    src, kept = os.path.join(tmp, "scan-1.json"), os.path.join(tmp, "scan-1.kept.json")
    with open(src, "w", encoding="utf-8") as fh:
        json.dump(ret, fh)

    def run(*files):
        r = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", prog, *files, rp, "./docs/", "data/nav.yml"],
                           capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
        return r.returncode, r.stdout.decode("utf-8", "replace")
    code, out = run(src, kept)
    _eq(code, 0, "the filter's exit")
    _eq(json.loads(out), {"removed": [
        {"at": "capability_map[0].evidence[0]", "path": "docs/index.md"},
        {"at": "capability_map[0].evidence[1]", "path": None},
        {"at": "capability_map[0].evidence[2]", "path": "./docs/./b.md"},
        {"at": "capability_map[1].evidence[0]", "path": "data/nav.yml"},
        {"at": "capability_map[1].evidence[1]", "path": None},
        {"at": "capability_map[1].evidence[2]", "path": None}], "unread": ["capability_map[1]"]}, "what it removed")
    with open(kept, encoding="utf-8") as fh:
        got = json.load(fh)
    error = ("every evidence path the scan returned lay under the documentation, or could not be compared with it, "
             "and was removed: a page is no evidence of itself")
    _eq(got, {"status": "PARTIAL", "repo": "docs", "repo_path": rp, "prep": {"scanned_ref": "main", "refresh_note": None},
              "capability_map": [
                  {"theme": "a", "classification": "present",
                   "evidence": [{"path": "docs-extra/x.py", "note": "kept"}, {"path": "src/app.py"}]},
                  {"theme": "b", "classification": "error", "evidence": [], "error": error},
                  {"theme": "c", "classification": "absent", "evidence": None}]}, "the kept return")
    with open(src, "w", encoding="utf-8") as fh:
        fh.write("{not json")
    _eq(run(src, os.path.join(tmp, "k2.json"))[0], 3, "a transcription that is no JSON")
    with open(src, "w", encoding="utf-8") as fh:
        json.dump({"status": "OK", "capability_map": {"a": 1}}, fh)
    _eq(run(src, os.path.join(tmp, "k3.json"))[0], 1, "a capability_map that is no list")
    for path in (DW_PATH, DV_PATH, DC_PATH):
        with open(path, encoding="utf-8") as fh:
            _true("`backlog-run.md` \u00a75 step 6" in fh.read(), "%s runs the filter by its section" % path)


def case_top_return_filter_dir_pinned(tmp):
    """The re-review's NIT D: each command's paragraph that runs backlog-run.md section 5 step 6's filter on a return
    from <top>, read from the command's own bytes as the stop-line cases read theirs, names as the filter's directory
    the run's scratch directory (backlog-run.md section 9), which no agent is handed: docs-verify.md and
    docs-capture.md by those words, docs-write.md as <scratch>/<unit id> under it; and docs-capture.md says it is
    never <walk dir>, whose handoffs the composer and the screenshot reader are handed. Each clause, from its
    'its directory ' up to its ' and `<k>` counting', is held to its text whole, so a paragraph that names another
    directory -- <walk dir>, or any directory an agent reads -- in place of the scratch directory or beside it fails
    here, and an edit to the clause's words edits this case with it."""
    scratch = "the run's scratch directory (`backlog-run.md` \u00a79)"
    dash = " " + chr(0x2014)
    made = dash + " made now where the run has not made it, as *Scratch paths* says, its `%s` stop with it" + dash
    for path, clause in ((DV_PATH, scratch + made % "DOCS_VERIFY_SCRATCH"),
                         (DC_PATH, scratch + made % "DOCS_CAPTURE_SCRATCH" + " never `<walk dir>`, whose handoffs the"
                                   " composer and the screenshot reader are handed,"),
                         (DW_PATH, "`<scratch>/<unit id>`" + dash + " `<scratch>` " + scratch + ", which, where the run"
                                   " has not made it, it makes now as unit test 7 makes it, that test's"
                                   " `DOCS_WRITE_SCRATCH` stop with it, and `command mkdir -p -- '<scratch>/<unit id>'`"
                                   " first" + dash)):
        name = os.path.basename(path)
        with open(path, encoding="utf-8") as fh:
            paras = [ln for ln in fh.read().split("\n")
                     if ln.strip().startswith("**A return from a clone that is `<top>`**")]
        _eq(len(paras), 1, "%s runs the filter on <top>'s return in one paragraph" % name)
        para = paras[0]
        _true("`backlog-run.md` \u00a75 step 6" in para, "%s: that paragraph runs section 5 step 6" % name)
        _eq(para.count("its directory "), 1, "%s names the filter's directory once" % name)
        at = para.index("its directory ") + len("its directory ")
        _true(" and `<k>` counting" in para[at:], "%s: the directory's clause ends at <k>'s" % name)
        _eq(para[at:para.index(" and `<k>` counting", at)], clause,
            "%s: the filter's directory is the run's scratch directory, and no other" % name)
    with open(DC_PATH, encoding="utf-8") as fh:
        dc = fh.read()
    _true("never `<walk dir>`, whose handoffs the composer and the screenshot reader are handed" in dc,
          "docs-capture.md says why the filter's directory is never <walk dir>")


def case_export_out_refused(tmp):
    """--out existing, a link, a dangling link or under a linked parent; --manifest existing, under a linked parent or
    --out itself, however spelled: exit 2 each, nothing run or written. --manifest planted as a link while the export
    runs: exit 2, the link's target untouched. --out's parent swapped for a link after the test: the export and its
    manifest land in the directory tested, now moved, and nothing under the link's target."""
    top, oid = _src(tmp, {"a.txt": b"a\n"})
    d = os.path.join(tmp, "x")
    real = os.path.join(tmp, "real")
    for p in (d, real, os.path.join(d, "taken")):
        os.mkdir(p)
    os.symlink(real, os.path.join(d, "linkout"))
    os.symlink(os.path.join(tmp, "nowhere"), os.path.join(d, "dangling"))
    os.symlink(real, os.path.join(d, "linkparent"))
    _put_files(d, {"taken.files": b""})
    listing = sorted(os.listdir(d))
    j = lambda *p: os.path.join(d, *p)
    for out, man, why in ((j("taken"), j("m"), WHY_OUT), (j("linkout"), j("m"), WHY_OUT),
                          (j("dangling"), j("m"), WHY_OUT), (j("linkparent", "out"), j("m"), WHY_OUT),
                          (j("out"), j("taken.files"), WHY_MANIFEST), (j("out"), j("linkparent", "m"), WHY_MANIFEST),
                          (j("out"), j("out"), WHY_MANIFEST), (j("out"), "/" + j("out"), WHY_MANIFEST),
                          (j("out"), j(".", "out"), WHY_MANIFEST)):
        code, stdout, err = _export(top, oid, out, man, "--whole")
        _refused(code, stdout, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%s, %s: nothing read, run or written" % (out, man))
    _eq((sorted(os.listdir(d)), os.listdir(real), os.path.lexists(os.path.join(tmp, "nowhere"))),
        (listing, [], False), "nothing written")
    victim = os.path.join(real, "victim")
    _put_files(real, {"victim": b"keep\n"})
    real_create = _create_file

    def planting(name, dfd):  # another process plants the manifest path as a link, mid-export
        if not os.path.lexists(j("m2")):
            os.symlink(victim, j("m2"))
        return real_create(name, dfd)
    code, stdout, err = _with("_create_file", planting, lambda: _export(top, oid, j("o2"), j("m2"), "--whole"))
    _refused(code, stdout, err, WHY_EXPORT_WRITE)
    _eq(_bytes_of(victim), b"keep\n", "the planted link's target untouched")
    parent, moved, elsewhere = os.path.join(tmp, "p"), os.path.join(tmp, "p.moved"), os.path.join(tmp, "elsewhere")
    for p in (parent, elsewhere):
        os.mkdir(p)
    real_git = _git

    def swapping(repo, *args, **kw):  # another process swaps --out's parent for a link while git lists the tree
        if args[0] == "ls-tree":
            os.rename(parent, moved)
            os.symlink(elsewhere, parent)
        return real_git(repo, *args, **kw)
    obj, _ = _with("_git", swapping, lambda: _export_ok(top, oid, os.path.join(parent, "out"),
                                                         os.path.join(parent, "out.files"), "--whole"))
    _eq((sorted(os.listdir(moved)), os.listdir(elsewhere), obj["files"]), (["out", "out.files"], [], 1),
        "written in the directory tested, nothing through the link")


def case_export_bare_repo_refused(tmp):
    """--repo laid out as a git directory with no .git, its config naming a core.fsmonitor that would write a
    sentinel: exit 2, no git call made, no sentinel. With an empty .git directory beside it, which git without
    safe.bareRepository=explicit passes over to take --repo itself as the repository, its top level --repo: exit 2.
    A clone's subdirectory holding an empty .git directory, which git passes over to name the clone its top level:
    exit 2."""
    gitdir, sentinel = os.path.join(tmp, "gitdir"), os.path.join(tmp, "sentinel")
    _fx(tmp, "init", "-q", "--bare", gitdir)
    for key, value in (("core.bare", "false"), ("core.worktree", gitdir), ("core.fsmonitor", "touch " + sentinel)):
        _fx(tmp, "config", "-f", os.path.join(gitdir, "config"), key, value)
    d, out, man = _xdir(tmp)
    code, stdout, err = _export(gitdir, "ab" * 20, out, man, "--whole")
    _refused(code, stdout, err, WHY_CLONE)
    _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "no git call made")
    _eq((os.path.lexists(sentinel), os.listdir(d)), (False, []), "no sentinel, nothing created")
    os.mkdir(os.path.join(gitdir, ".git"))
    code, stdout, err = _export(gitdir, "ab" * 20, out, man, "--whole")
    _refused(code, stdout, err, WHY_CLONE)
    _eq((os.path.lexists(sentinel), os.listdir(d)), (False, []), "an empty .git: no sentinel, nothing created")
    top, oid = _src(tmp, {"a.txt": b"a\n", "sub/b.txt": b"b\n"})
    os.mkdir(os.path.join(top, "sub", ".git"))
    code, stdout, err = _export(os.path.join(top, "sub"), oid, out, man, "--whole")
    _refused(code, stdout, err, WHY_CLONE)
    _eq(os.listdir(d), [], "a subdirectory: nothing created")


def case_export_bad_args(tmp):
    """Each export argument outside its class, a flag missing or given twice, or --flag=value: exit 2, nothing read,
    run or written; export's flags are unknown to the other verbs."""
    top, oid = _src(tmp, {"a.txt": b"a\n"})
    d, out, man = _xdir(tmp)
    base = {"--repo": top, "--commit": oid, "--out": out, "--manifest": man}

    def argv(extra, **swap):
        flags = dict(base, **{"--" + k: v for k, v in swap.items()})
        return ["export"] + [t for k, v in flags.items() if v is not None for t in (k, v)] + extra
    for args, why in ((argv(["--whole"], commit="HEAD"), WHY_COMMIT), (argv(["--whole"], commit=oid[:39]), WHY_COMMIT),
                      (argv(["--path", "../x"]), WHY_PATH), (argv(["--path", "/x"]), WHY_PATH),
                      (argv(["--path", "a\tb"]), WHY_PATH), (argv(["--path", "a\u202eb"]), WHY_PATH),
                      (argv(["--path", "a" * 4097]), WHY_PATH), (argv(["--path", "x\udcff"]), WHY_PATH),
                      (argv(["--whole"], repo="rel"), WHY_REPO_ABS), (argv(["--whole"], out="rel"), WHY_OUT),
                      (argv(["--whole"], repo=top + "\x01"), WHY_REPO_ABS), (argv(["--whole"], out=out + "\t"), WHY_OUT),
                      (argv(["--whole"], manifest=man + "\n"), WHY_MANIFEST),
                      (argv(["--whole"], manifest="rel/m"), WHY_MANIFEST),
                      (argv(["--whole"], repo=os.path.join(tmp, "absent")), WHY_REPO),
                      (argv([]), WHY_USAGE), (argv(["--whole", "--whole"]), WHY_USAGE),
                      (argv(["--whole"], commit=None), WHY_USAGE), (argv(["--whole", "--commit", oid]), WHY_USAGE),
                      (argv(["--path=a.txt"]), WHY_USAGE), (argv(["--path"]), WHY_USAGE),
                      (["check", "--repo", top, "--whole"], WHY_USAGE),
                      (["moved", "--repo", top, "--base", "main", "--id", "U-001", "--path", "a"], WHY_USAGE),
                      (["edit", "--repo", top, "--id", "U-001", "--status", "drafted", "--out", out], WHY_USAGE)):
        code, stdout, err = _call(args)
        _refused(code, stdout, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (args[1:],))
    _eq(os.listdir(d), [], "nothing created")
    _eq(_args(argv(["--path", "a" * 4096]))[1][5], ["a" * 4096], "a --path of 4,096 bytes passes")


def case_export_no_filter_run(tmp):
    """The clone's config naming a filter.x.clean, a filter.x.smudge and a diff.x.textconv, each a command that would
    write a sentinel, and a committed .gitattributes `* filter=x diff=x`: each file's raw blob bytes written, and no
    sentinel. A listing whose size is not its blob's, and a 100644 entry naming a tree, which ls-tree lists as a blob:
    exit 2, no manifest."""
    files = {".gitattributes": b"* filter=x diff=x\n", "a.txt": b"raw a\r\n", "b.md": b"raw b\n"}
    top, oid = _src(tmp, files)
    sentinel = os.path.join(tmp, "sentinel")
    for key in ("filter.x.clean", "filter.x.smudge", "diff.x.textconv"):
        _fx(top, "config", key, "touch '%s'; cat" % sentinel)
    _fx(top, "cat-file", "--filters", oid + ":a.txt")
    _true(os.path.lexists(sentinel), "the fixture's filter runs where git is asked to run it")
    os.unlink(sentinel)
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, oid, out, man, "--whole")
    _eq(_files(out), {k.encode("utf-8"): v for k, v in files.items()}, "each file's raw blob bytes")
    _eq(obj["files"], 3)
    _true(not os.path.lexists(sentinel), "no filter or textconv ran")
    real = _git

    def lying(repo, *args, **kw):  # the last file's listed size one short, its blob's last byte a line feed
        r = real(repo, *args, **kw)
        return (r[0], r[1].replace(b"      6\tb.md", b"      5\tb.md")) if args[0] == "ls-tree" else r
    out2, man2 = os.path.join(d, "out2"), os.path.join(d, "out2.files")
    code, stdout, err = _with("_git", lying, lambda: _export(top, oid, out2, man2, "--whole"))
    _refused(code, stdout, err, WHY_BLOB)
    _true(not os.path.lexists(man2), "a blob not as listed: no manifest written")
    tree_oid = _fx(top, "rev-parse", oid + "^{tree}").strip()
    raw = b"100644 a.txt\0" + bytes.fromhex(tree_oid)  # a file entry whose object is a tree
    crafted = _fx(top, "commit-tree", "-m", "a tree as a file",
                  _fx_in(top, raw, "hash-object", "-t", "tree", "-w", "--literally", "--stdin").strip()).strip()
    out3, man3 = os.path.join(d, "out3"), os.path.join(d, "out3.files")
    code, stdout, err = _export(top, crafted, out3, man3, "--whole")
    _refused(code, stdout, err, WHY_BLOB)
    _true(not os.path.lexists(man3), "a tree listed as a file: no manifest written")


def case_export_timeout(tmp):
    """EXPORT_TIMEOUT set to 0.000001: exit 3, timeout, and no manifest written."""
    top, oid = _src(tmp, {"a.txt": b"a\n", "b.txt": b"b\n"})
    d, out, man = _xdir(tmp)
    code, stdout, err = _with("EXPORT_TIMEOUT", 0.000001, lambda: _export(top, oid, out, man, "--whole"))
    _eq((code, err), (3, ""))
    _eq(_obj(stdout), {"refused": "timeout", "files": 2, "bytes": 4})
    _true(not os.path.lexists(man), "no manifest written")


def case_export_name_collision(tmp):
    """A create forced in-process to fail EEXIST for one name, and a committed directory name of 256 bytes (a real
    ENAMETOOLONG): both skipped, skipped.name 2, every other file exported, exit 0."""
    top, _ = _src(tmp, {"a.txt": b"a\n", "b.txt": b"b\n", "c/d.txt": b"d\n"})
    blob = os.path.join(tmp, "blob")
    _put_files(tmp, {"blob": b"long\n"})
    oid = _commit_entry(top, "100644", _fx(top, "hash-object", "-w", blob).strip(), "y" * 256 + "/f.txt")
    real = _create_file

    def colliding(name, dfd):
        if name == b"b.txt":
            raise OSError(errno.EEXIST, "forced")
        return real(name, dfd)
    d, out, man = _xdir(tmp)
    obj, _ = _with("_create_file", colliding, lambda: _export_ok(top, oid, out, man, "--whole"))
    _eq(obj, {"files": 2, "bytes": 4, "skipped": _skipped(name=2), "paths": {}})
    _eq(_files(out), {b"a.txt": b"a\n", b"c/d.txt": b"d\n"})
    _eq(_manifest(man), [(b"a.txt", b"a.txt"), (b"c/d.txt", b"c/d.txt")])


def case_export_renamed_in_any_case(tmp):
    """An ignore file's name in another case -- .IGNORE, sub/.RgIgnore, .GitIgnore -- which a file system that folds
    case answers for .ignore, .rgignore or .gitignore; and the five names the Grep tool passes over wherever they
    stand -- .svn, .hg, .bzr, .jj and .sl, as a directory or a file, in any case: each segment written with .exported
    appended, byte-equal, the manifest pairing each with its repository path, nothing skipped. A committed
    .hg.exported directory beside .hg: one of the two skipped, name, never merged into the other."""
    files = {".IGNORE": b"*\n", "sub/.RgIgnore": b"*\n", ".GitIgnore": b"x-*\n", ".hg/hgrc": b"[ui]\n",
             "tools/.svn/entries": b"12\n", ".jj/x": b"jj\n", ".sl": b"sl\n", ".BZR/y": b"bzr\n", "sub/a.ts": b"a\n"}
    top, oid = _src(tmp, files)
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, oid, out, man, "--whole", "--path", ".hg/hgrc", "--path", "sub/.RgIgnore")
    written = {".IGNORE": ".IGNORE.exported", "sub/.RgIgnore": "sub/.RgIgnore.exported",
               ".GitIgnore": ".GitIgnore.exported", ".hg/hgrc": ".hg.exported/hgrc",
               "tools/.svn/entries": "tools/.svn.exported/entries", ".jj/x": ".jj.exported/x", ".sl": ".sl.exported",
               ".BZR/y": ".BZR.exported/y", "sub/a.ts": "sub/a.ts"}
    _eq(_files(out), {written[k].encode(): v for k, v in files.items()}, "the files written")
    tree = [p.encode() for p in _fx(top, "ls-tree", "-r", "-z", "--name-only", oid).split("\0") if p]
    _eq(_manifest(man), [(written[p.decode()].encode(), p) for p in tree], "the manifest, in tree order")
    _eq(obj, {"files": 9, "bytes": sum(len(v) for v in files.values()), "skipped": _skipped(),
              "paths": {".hg/hgrc": "exported", "sub/.RgIgnore": "exported"}})
    top2, oid2 = _src(tmp, {".hg/a": b"theirs\n", ".hg.exported/b": b"committed\n"}, name="src2")
    out2, man2 = os.path.join(d, "out2"), os.path.join(d, "out2.files")
    obj, _ = _export_ok(top2, oid2, out2, man2, "--whole")
    _eq((obj["files"], obj["skipped"], len(_files(out2))), (1, _skipped(name=1), 1), "one written, one skipped")


def case_export_parent_ignore_files(tmp):
    """Ignore files above --out -- a .rgignore, an .ignore and a .gitignore, each naming every file -- change nothing
    the export writes, and it writes no ignore file of its own: the files that outrank a parent's rules for a search
    tool, an .ignore and a .rgignore each holding !*, are the caller's to write beside its exports, never this
    script's."""
    files = {"a.txt": b"a\n", "node_modules/m.js": b"m\n", ".hidden/h.log": b"h\n", "src/app.ts": b"x\n"}
    top, oid = _src(tmp, files)
    d, out, man = _xdir(tmp)
    _put_files(tmp, {".rgignore": b"*\n", ".ignore": b"*\n", ".gitignore": b"*\n"})
    _put_files(d, {".rgignore": b"*.ts\nnode_modules/\n"})
    obj, _ = _export_ok(top, oid, out, man, "--whole")
    _eq(_files(out), {k.encode(): v for k, v in files.items()}, "every file written")
    _eq((sorted(os.listdir(d)), sorted(os.listdir(out))), ([".rgignore", "out", "out.files"],
                                                           [".hidden", "a.txt", "node_modules", "src"]),
        "no ignore file of the export's own")


def case_export_blob_absent(tmp):
    """A blobless partial clone lacking an older commit's blob, which ls-tree -l lists with the size BAD: exit 3,
    blob-absent, nothing created, whether a --path names it or --whole takes it, and no fetch made for it. A blob the
    listing sized that cat-file --batch then lacks: blob-absent, and no manifest."""
    src, old = _src(tmp, {"a.txt": b"old\n", "b.txt": b"b\n"})
    _put_files(src, {"a.txt": b"new\n"})
    _fx(src, "commit", "-qam", "newer")
    _fx(src, "config", "uploadpack.allowFilter", "true")
    clone = os.path.join(tmp, "clone")
    _fx(tmp, "clone", "-q", "--filter=blob:none", "file://" + src, clone)
    packs = sorted(os.listdir(os.path.join(clone, ".git", "objects", "pack")))
    d, out, man = _xdir(tmp)
    for flags in (["--path", "a.txt"], ["--whole"]):
        code, stdout, err = _export(clone, old, out, man, *flags)
        _eq((code, err), (3, ""), flags)
        _eq(_obj(stdout), {"refused": "blob-absent", "files": None, "bytes": None}, flags)
        _eq(os.listdir(d), [], "%r: nothing created" % (flags,))
    _eq(sorted(os.listdir(os.path.join(clone, ".git", "objects", "pack"))), packs, "no fetch made")
    real = _git

    def sized(repo, *args, **kw):  # the listing gives the absent blob a size: cat-file --batch then lacks it
        r = real(repo, *args, **kw)
        return (r[0], r[1].replace(b"    BAD\ta.txt", b"      4\ta.txt")) if args[0] == "ls-tree" else r
    code, stdout, err = _with("_git", sized, lambda: _export(clone, old, out, man, "--path", "a.txt"))
    _eq((code, err), (3, ""))
    _eq(_obj(stdout), {"refused": "blob-absent", "files": None, "bytes": None})
    _true(not os.path.lexists(man), "no manifest written")
    _eq(sorted(os.listdir(os.path.join(clone, ".git", "objects", "pack"))), packs, "still no fetch made")


# ---- the walkthroughs ----

OID_A = "a" * 40
AT_1 = "2026-11-17T14:03:09Z"


def _ec_text():
    with open(EC_PATH, encoding="utf-8") as fh:
        return fh.read()


def _ec_section(k):
    ec = _ec_text()
    return ec[ec.index("\n## %d. " % k):ec.index("\n## %d. " % (k + 1))]


def _yaml_blocks(text):
    """Every ```yaml block of `text`, verbatim, each ending in a line feed."""
    return [b.split("\n```\n", 1)[0] + "\n" for b in text.split("\n```yaml\n")[1:]]


def _bare(text):
    """`text` less each IGNORE_LINE: a walkthrough or a record as a release before that comment wrote it, or as a hand
    may leave it, which every reader takes."""
    return text.replace(IGNORE_LINE + "\n", "")


def _prot(text):
    """`text`, a walkthrough or a record holding no IGNORE_LINE, with one directly above each top-level key."""
    return re.sub(r"(?m)^(?=[a-z]+:)", IGNORE_LINE + ("\r\n" if "\r\n" in text else "\n"), text)


def _ec_example():
    """EC section 4's walkthrough example, the section's first ```yaml block, less its comments (_bare)."""
    return _bare(_yaml_blocks(_ec_section(4))[0])


def _ec_stamp():
    """EC section 4's stamp, the section's ```yaml block that holds `stamp:` alone, less its comment."""
    return next(_bare(b) for b in _yaml_blocks(_ec_section(4)) if _bare(b).startswith("stamp:\n"))


def _ec_result_line():
    """EC section 5's `result:` line, verbatim, from its ```yaml block."""
    block = _yaml_blocks(_ec_section(5))[0]
    return next(ln for ln in block.split("\n") if ln.lstrip(" ").startswith("result:")) + "\n"


def _step2_last(example, lines):
    """`example` with `lines` added as step 2's last lines, directly before `captures:`."""
    _eq(example.count("\ncaptures:\n"), 1, "the example has one captures: line")
    return example.replace("\ncaptures:\n", "\n" + lines + "captures:\n")


def _line_of(data, text):
    """The 1-based number of `data`'s first line that is `text` whole."""
    return data.split("\n").index(text) + 1


def _wpath(top, wid="W-001"):
    return os.path.join(top, BACKLOG_DIR, WALK_DIR, wid + ".yml")


def _wput(top, data, wid="W-001"):
    os.makedirs(os.path.join(top, BACKLOG_DIR, WALK_DIR), exist_ok=True)
    with open(_wpath(top, wid), "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def _wget(top, wid="W-001"):
    with open(_wpath(top, wid), "rb") as fh:
        return fh.read()


def _wstat(top, wid="W-001"):
    st = os.stat(_wpath(top, wid))
    return st.st_ino, st.st_mtime_ns


def _wcall(verb, top, *args, wid="W-001"):
    return _call([verb, "--repo", top, "--id", wid, *args])


def _wcheck(top, wid="W-001"):
    code, out, err = _wcall("walk-check", top, wid=wid)
    _eq((code, err), (0, ""), "walk-check's exit and stderr")
    return _obj(out)


def _wshape(tmp, data, name="top"):
    top = os.path.join(tmp, name)
    _wput(top, data)
    return _wcheck(top)


def _wout(tmp, data, line, reason, name="top", mendable=False):
    _eq(_wshape(tmp, data, name), {"shape": "out", "line": line, "reason": reason, "mendable": mendable}, name)


NO_STAMP = {"state": "none", "page": None, "blob": None, "reason": None}
EC_SLOTS = [{"slot": "img-order-form", "after_step": 2}]
# walk-check's last lines, as main prints them, on a walkthrough holding no attestation entry: the four keys of a step's
# retarget and removal, the last of them, then the four of the attestations (F8), which came after them.
NO_ATTEST_TAIL = ('  "gone_kept": [],\n  "attestations": [],\n  "attestation_outcomes": {\n    "attested": [],\n'
                  '    "differs": [],\n    "blocked": [],\n    "none": []\n  },\n  "attested_no_basis": [],\n'
                  '  "attestation_differs_no_observed": []\n}\n')


def _wok(steps, confirmed=(), differs=(), blocked=(), dno=(), bnn=(), stamp=None, slots=(), outside=0,
         wid="W-001", unit="U-001", ret=(), renamed=(), gone=(), kept=(), atts=(), attested=(), adiffers=(),
         ablocked=(), anb=(), adno=(), rnn=(), run=()):
    answered = set(confirmed) | set(differs) | set(blocked)
    attested_set = set(attested) | set(adiffers) | set(ablocked)
    return {"shape": "ok", "id": wid, "unit": unit, "steps": list(steps),
            "outcomes": {"confirmed": list(confirmed), "differs": list(differs), "blocked": list(blocked),
                         "none": [n for n in steps if n not in answered]},
            "differs_no_observed": list(dno), "blocked_no_note": list(bnn), "stamp": stamp or NO_STAMP,
            "slots": list(slots), "slots_outside_class": outside, "renamed": list(renamed),
            "renamed_no_name": list(rnn), "renamed_untargetable": list(run), "gone": list(gone),
            "retargetable": list(ret), "gone_kept": list(kept), "attestations": list(atts),
            "attestation_outcomes": {"attested": list(attested), "differs": list(adiffers), "blocked": list(ablocked),
                                     "none": [n for n in atts if n not in attested_set]},
            "attested_no_basis": list(anb), "attestation_differs_no_observed": list(adno)}


def _json_file(tmp, obj, name="in.json", ascii=True):
    path = os.path.join(tmp, name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=ascii))
    return path


def _record(top, n, answer, tmp, wid="W-001"):
    return _wcall("walk-record", top, "--n", str(n), "--answer", _json_file(tmp, answer, "answer.json"), wid=wid)


def case_walk_ec_example_in_shape(tmp):
    """EC section 4's own example, read from the reference itself, is in shape: two steps, neither answered, no stamp,
    one slot after step 2."""
    _eq(_wshape(tmp, _ec_example()), _wok([1, 2], slots=EC_SLOTS, ret=[1, 2]))


def case_walk_ec_result_example(tmp):
    """EC section 5's `result:` line, read from the reference, on step 2 of section 4's example: step 2 differs, with
    its observed text."""
    _eq(_wshape(tmp, _step2_last(_ec_example(), _ec_result_line())),
        _wok([1, 2], differs=[2], slots=EC_SLOTS, ret=[1, 2]))


def case_walk_block_result_in(tmp):
    """The same result as a one-level block mapping reads the same."""
    block = "    result:\n      outcome: differs\n      observed: \"Line item details\"\n"
    _eq(_wshape(tmp, _step2_last(_ec_example(), block)), _wok([1, 2], differs=[2], slots=EC_SLOTS, ret=[1, 2]))


def case_walk_unknown_outcome_out(tmp):
    data = _step2_last(_ec_example(), "    result: { outcome: passed }\n")
    _wout(tmp, data, _line_of(data, "    result: { outcome: passed }"), "outcome", "flow")
    data = _step2_last(_ec_example(), "    result:\n      outcome: \"confirmed\"\n")
    _wout(tmp, data, _line_of(data, "      outcome: \"confirmed\""), "outcome", "quoted")
    data = _step2_last(_ec_example(), "    result: { note: \"x\" }\n")
    _wout(tmp, data, _line_of(data, "    result: { note: \"x\" }"), "outcome", "absent")


def case_walk_observed_on_confirmed_out(tmp):
    line = "    result: { outcome: confirmed, observed: \"x\" }"
    data = _step2_last(_ec_example(), line + "\n")
    _wout(tmp, data, _line_of(data, line), "result", "flow")
    data = _step2_last(_ec_example(), "    result:\n      note: \"why\"\n      outcome: differs\n")
    _wout(tmp, data, _line_of(data, "      note: \"why\""), "result", "note-on-differs")
    data = _step2_last(_ec_example(), "    result: { outcome: confirmed, seen: yes }\n")
    _wout(tmp, data, _line_of(data, "    result: { outcome: confirmed, seen: yes }"), "result", "other-key")
    data = _step2_last(_ec_example(), "    result: confirmed\n")
    _wout(tmp, data, _line_of(data, "    result: confirmed"), "result", "scalar")


def case_walk_step_opener_out(tmp):
    """A step opening with any key but `n`, or `n` no number from 1: out of shape, step-opener."""
    data = _ec_example().replace("  - n: 2\n    action: click\n", "  - action: click\n    n: 2\n")
    _wout(tmp, data, _line_of(data, "  - action: click"), "step-opener", "action-first")
    for name, opener in (("zero", "  - n: 0"), ("leading-zero", "  - n: 02"), ("quoted", "  - n: \"2\""),
                         ("ten-digits", "  - n: 1000000000")):
        data = _ec_example().replace("  - n: 2\n", opener + "\n")
        _wout(tmp, data, _line_of(data, opener), "step-opener", name)
    data = _ec_example().replace("steps:\n", "steps:\n  n: 1\n", 1)
    _wout(tmp, data, _line_of(data, "  n: 1"), "step-opener", "mapping-under-steps")


def case_walk_step_number_out(tmp):
    """Step numbers strictly increase in file order: 2 then 2, and 3 then 1, are out of shape, step-number."""
    second_line = _line_of(_ec_example(), "  - n: 2")
    for name, first, second in (("equal", "2", "2"), ("down", "3", "1")):
        data = _ec_example().replace("  - n: 2\n", "  - n: %s\n" % second)
        data = data.replace("  - n: 1\n", "  - n: %s\n" % first, 1)
        _wout(tmp, data, second_line, "step-number", name)


def case_walk_action_out(tmp):
    data = _ec_example().replace("    action: click\n", "    action: hover\n")
    _wout(tmp, data, _line_of(data, "    action: hover"), "action", "hover")
    data = _ec_example().replace("    action: click\n", "")
    _wout(tmp, data, _line_of(data, "  - n: 2"), "action", "absent")
    data = _ec_example().replace("    action: click\n", "    action: click\n    hover: x\n")
    _wout(tmp, data, _line_of(data, "    hover: x"), "step-key", "step-key")


def case_walk_top_key_out(tmp):
    data = _ec_example() + "notes: \"x\"\n"
    _wout(tmp, data, _line_of(data, "notes: \"x\""), "top-key", "notes")
    data = _ec_example() + "steps: []\n"
    _wout(tmp, data, _line_of(data, "steps: []"), "duplicate-key", "twice")
    data = _ec_example().replace("  id: W-001\n", "")
    _wout(tmp, data, 1, "walkthrough", "no-id")
    data = _ec_example().replace("  unit: U-001\n", "  unit: \"U-001\"\n")
    _wout(tmp, data, _line_of(data, "  unit: \"U-001\""), "walkthrough", "quoted-unit")
    data = _ec_example().split("preconditions:\n", 1)[1]
    _wout(tmp, "preconditions:\n" + data, 0, "walkthrough", "no-walkthrough")


def case_walk_block_scalar_out(tmp):
    """A hand-recorded observed text as a block scalar: out of shape, block-scalar, at its line."""
    block = "    result:\n      outcome: differs\n      observed: |\n        Line item details\n"
    data = _step2_last(_ec_example(), block)
    _wout(tmp, data, _line_of(data, "      observed: |"), "block-scalar")


def case_walk_too_large_out(tmp):
    """Above 1 MiB, out of shape, too-large, line 0; at 1 MiB exactly, in shape."""
    head = _ec_example().encode("utf-8")
    pad = WALK_CAP - len(head)
    at_cap = head + b"#" * (pad - 1) + b"\n"
    _eq(len(at_cap), WALK_CAP, "the fixture is 1 MiB")
    _eq(_wshape(tmp, at_cap, "at-cap"), _wok([1, 2], slots=EC_SLOTS, ret=[1, 2]), "at the cap")
    _wout(tmp, at_cap + b"\n", 0, "too-large", "above")


def case_walk_stamp_states(tmp):
    """The stamp is read, never refused: none where there is none; ok in its form, EC section 4's own stamp among
    them, page and blob printed; and otherwise out, with the reason, the file in shape."""
    example = _ec_example()
    after_wt = example.index("preconditions:\n")

    def with_stamp(stamp):
        return example[:after_wt] + stamp + example[after_wt:]
    _eq(_wshape(tmp, example, "none")["stamp"], NO_STAMP, "none")
    _eq(_wshape(tmp, with_stamp(_ec_stamp()), "ec")["stamp"],
        {"state": "ok", "page": "docs/guides/place-an-order.md", "blob": "3f6c2a7e0d4b5c1f8a9e2b7d6c5a4f3e2d1c0b9a",
         "reason": None}, "EC's stamp")
    good = "stamp:\n  page: docs/a.md\n  blob: %s\n  at: \"%s\"\n" % (OID_A, AT_1)
    _eq(_wshape(tmp, example + good, "last")["stamp"], {"state": "ok", "page": "docs/a.md", "blob": OID_A,
                                                         "reason": None}, "after captures")
    for name, stamp, reason in (
            ("order", "stamp:\n  page: docs/a.md\n  at: \"%s\"\n  blob: %s\n" % (AT_1, OID_A), "keys"),
            ("extra", good + "  by: me\n", "keys"),
            ("missing", "stamp:\n  page: docs/a.md\n  blob: %s\n" % OID_A, "keys"),
            ("head", good.replace(OID_A, "HEAD"), "blob"),
            ("short-blob", good.replace(OID_A, "abc123"), "blob"),
            ("quoted-page", good.replace("docs/a.md", "\"docs/a.md\""), "page"),
            ("dot-page", good.replace("docs/a.md", "docs/../a.md"), "page"),
            ("plain-at", good.replace("\"%s\"" % AT_1, AT_1), "at"),
            ("bad-at", good.replace(AT_1, "now"), "at"),
            ("indent", good.replace("\n  ", "\n    "), "form"),
            ("comment", good.replace("  blob:", "  # x\n  blob:"), "form"),
            ("trailing", good.replace("docs/a.md\n", "docs/a.md  # page\n"), "form"),
            ("flow", "stamp: { page: docs/a.md }\n", "form"),
            ("empty", "stamp:\n", "form")):
        got = _wshape(tmp, with_stamp(stamp), name)
        _eq((got["shape"], got["stamp"]), ("ok", {"state": "out", "page": None, "blob": None, "reason": reason}),
            name)


STAMP_IN = ("walkthrough:\n"
            "  id: W-001\n"
            "  unit: U-001\n"
            "preconditions: []\n"
            "steps:\n"
            "  - n: 1\n"
            "    action: navigate\n"
            "    target: \"/a\"\n"
            "    result: { outcome: confirmed }\n"
            "  - n: 2\n"
            "    action: click\n"
            "    result:\n"
            "      outcome: differs\n"
            "      # seen by hand\n"
            "      observed: \"x\"\n"
            "    expect: { kind: visible }\n"
            "  - n: 3\n"
            "    action: wait\n"
            "    result: { outcome: blocked, note: \"no env\" }  # by hand\n"
            "captures: []\n")
STAMP_OUT = ("walkthrough:\n"
             "  id: W-001\n"
             "  unit: U-001\n"
             "stamp:\n"
             "  page: docs/a.md\n"
             "  blob: " + OID_A + "\n"
             "  at: \"" + AT_1 + "\"\n"
             "preconditions: []\n"
             "steps:\n"
             "  - n: 1\n"
             "    action: navigate\n"
             "    target: \"/a\"\n"
             "  - n: 2\n"
             "    action: click\n"
             "    expect: { kind: visible }\n"
             "  - n: 3\n"
             "    action: wait\n"
             "captures: []\n")
STAMPED_OK = {"state": "ok", "page": "docs/a.md", "blob": OID_A, "reason": None}


def _stamp(top, page="docs/a.md", blob=OID_A, at=AT_1, wid="W-001"):
    return _wcall("walk-stamp", top, "--page", page, "--blob", blob, "--at", at, wid=wid)


def case_walk_stamp_writes_and_clears(tmp):
    """walk-stamp clears three results -- a flow one, a block one with a comment inside it, and one with a trailing
    comment -- writes the stamp directly after the walkthrough: block, and a # prettier-ignore above each top-level key
    lacking one, and keeps every other byte; a CRLF file stays CRLF. Stamping again with the same values writes
    nothing."""
    for name, eol in (("lf", "\n"), ("crlf", "\r\n")):
        top = os.path.join(tmp, name)
        _wput(top, STAMP_IN.replace("\n", eol))
        _eq(_wshape(tmp, STAMP_IN, name + "-in"), _wok([1, 2, 3], confirmed=[1], differs=[2], blocked=[3], ret=[1]),
            "before")
        code, out, err = _stamp(top)
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), {"stamp_line": 6, "cleared": [1, 2, 3], "cleared_attestations": []}, name)
        _eq(_wget(top), _prot(STAMP_OUT).replace("\n", eol).encode("utf-8"), name + ": every other byte")
        _eq(_wcheck(top), _wok([1, 2, 3], stamp=STAMPED_OK, ret=[1]), name + ": read back")
        before = _wstat(top)
        code, out, err = _stamp(top)
        _eq((code, _obj(out), _IO["writes"]), (0, {"stamp_line": 6, "cleared": [], "cleared_attestations": []}, 0),
            name + ": again")
        _eq(_wstat(top), before, name + ": not rewritten")


def case_walk_stamp_replaces(tmp):
    """A stamp after steps: is removed, with the comment above it where it has one, and the one stamp written directly
    after the walkthrough: block: stamped again and again, the file holds one comment above each key."""
    data = ("walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\n  - n: 1\n    action: wait\n"
            "stamp:\n  page: docs/old.md\n  blob: %s\n  at: \"2026-01-01T00:00:00Z\"\n# the end\n" % ("b" * 40))
    top = os.path.join(tmp, "top")
    want = _prot("walkthrough:\n  id: W-001\n  unit: U-001\nstamp:\n  page: %s\n  blob: %s\n  at: \"%s\"\n"
                 "steps:\n  - n: 1\n    action: wait\n# the end\n")
    for name, text in (("bare", data), ("commented", _prot(data))):
        _wput(top, text)
        for page in ("docs/b.md", "docs/a.md"):
            code, out, err = _stamp(top, page=page)
            _eq((code, err, _obj(out)), (0, "", {"stamp_line": 6, "cleared": [], "cleared_attestations": []}), name)
            _eq(_wget(top).decode("utf-8"), want % (page, OID_A, AT_1), name + ", " + page)
        _eq(_wcheck(top), _wok([1], stamp=STAMPED_OK), name)


def case_walk_record_escapes(tmp):
    """An observed text holding quotes, a backslash, U+202E and a tab is written on one line, after the step's last
    line: " and \\ escaped, U+202E and the tab as \\uXXXX, nothing raw; walk-check counts it, and the read-back
    decodes it to the answer."""
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    text = "a \"b\" \\ c \u202e and\tz"
    code, out, err = _record(top, 1, {"outcome": "differs", "observed": text}, tmp)
    _eq((code, err), (0, ""))
    line = "    result: { outcome: differs, observed: \"a \\\"b\\\" \\\\ c \\u202E and\\u0009z\" }"
    want = _ec_example().replace("    expect: { kind: heading, text: \"New order\" }\n",
                                 "    expect: { kind: heading, text: \"New order\" }\n" + line + "\n")
    _eq(_obj(out), {"n": 1, "line": _line_of(want, line)})
    _eq(_wget(top), want.encode("utf-8"), "the one line, every other byte kept")
    _true("\u202e" not in _wget(top).decode("utf-8") and "\t" not in _wget(top).decode("utf-8"), "nothing raw")
    _eq(_wcheck(top), _wok([1, 2], differs=[1], slots=EC_SLOTS, ret=[1, 2]))


def case_walk_record_markup_is_text(tmp):
    """Markup in an observed text is written inside the quotes unchanged: words, never structure."""
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    code, out, err = _record(top, 2, {"outcome": "differs", "observed": "<b>[x](y) {{t}}"}, tmp)
    _eq((code, err), (0, ""))
    line = "    result: { outcome: differs, observed: \"<b>[x](y) {{t}}\" }"
    _eq(_wget(top).decode("utf-8"), _step2_last(_ec_example(), line + "\n"))
    _eq(_obj(out), {"n": 2, "line": _line_of(_step2_last(_ec_example(), line + "\n"), line)})


def case_walk_record_replaces_block_result(tmp):
    """A block result, a comment among its lines, is replaced by one line in its place; the step's other lines, and
    a blocked note, are kept. A step whose last line is the file's, with no line ending, gets the file's."""
    data = STAMP_IN
    top = os.path.join(tmp, "top")
    _wput(top, data)
    code, out, err = _record(top, 2, {"outcome": "confirmed"}, tmp)
    _eq((code, err), (0, ""))
    want = data.replace("    result:\n      outcome: differs\n      # seen by hand\n      observed: \"x\"\n",
                        "    result: { outcome: confirmed }\n")
    _eq(_wget(top).decode("utf-8"), want)
    _eq(_obj(out), {"n": 2, "line": 12})
    code, out, err = _record(top, 3, {"outcome": "blocked", "note": "the env would not start"}, tmp)
    _eq((code, err), (0, ""))
    want = want.replace("    result: { outcome: blocked, note: \"no env\" }  # by hand\n",
                        "    result: { outcome: blocked, note: \"the env would not start\" }\n")
    _eq(_wget(top).decode("utf-8"), want)
    _eq(_wcheck(top), _wok([1, 2, 3], confirmed=[1, 2], blocked=[3], ret=[1]))
    last = "walkthrough:\r\n  id: W-001\r\n  unit: U-001\r\nsteps:\r\n  - n: 1\r\n    action: wait"
    top = os.path.join(tmp, "last")
    _wput(top, last)
    code, out, err = _record(top, 1, {"outcome": "confirmed"}, tmp)
    _eq((code, err, _obj(out)), (0, "", {"n": 1, "line": 7}), "last line")
    _eq(_wget(top).decode("utf-8"), last + "\r\n    result: { outcome: confirmed }\r\n", "last line")


def _record_refused(tmp, answer, name):
    top = os.path.join(tmp, name)
    _wput(top, _ec_example())
    before = _wstat(top)
    code, out, err = _record(top, 2, answer, tmp)
    _refused(code, out, err, WHY_ANSWER)
    _eq(_IO["writes"], 0, name + ": nothing written")
    _eq((_wget(top), _wstat(top)), (_ec_example().encode("utf-8"), before), name + ": untouched")


def case_walk_record_multiline_refused(tmp):
    for k, text in enumerate(("a\nb", "a\rb", "a\u0085b", "a\u2028b", "a\u2029b")):
        _record_refused(tmp, {"outcome": "differs", "observed": text}, "nl-%d" % k)
    _record_refused(tmp, {"outcome": "differs", "observed": "x" * 2001}, "long")
    _record_refused(tmp, "{\"outcome\": \"differs\", \"observed\": \"\\ud800\"}", "surrogate")


def case_walk_record_missing_observed_refused(tmp):
    for k, answer in enumerate(({"outcome": "differs"}, {"outcome": "differs", "observed": ""},
                                {"outcome": "blocked"}, {"outcome": "blocked", "note": ""},
                                {"outcome": "passed"}, {"outcome": "confirmed", "extra": "x"}, ["confirmed"],
                                "{\"outcome\": \"confirmed\", \"outcome\": \"differs\", \"observed\": \"x\"}",
                                "not json", {"outcome": "differs", "observed": 7})):
        _record_refused(tmp, answer, "case-%d" % k)


def case_walk_record_note_on_confirmed_refused(tmp):
    for k, answer in enumerate(({"outcome": "confirmed", "note": "x"}, {"outcome": "differs", "observed": "x",
                                                                         "note": "y"},
                                {"outcome": "blocked", "note": "y", "observed": "x"})):
        _record_refused(tmp, answer, "case-%d" % k)


def case_walk_record_step_absent(tmp):
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    before = _wstat(top)
    code, out, err = _record(top, 3, {"outcome": "confirmed"}, tmp)
    _eq((code, err), (3, ""))
    _eq(_obj(out), {"refused": "step-absent", "line": None, "reason": None})
    _eq((_wget(top), _wstat(top), _IO["writes"]), (_ec_example().encode("utf-8"), before, 0), "untouched")
    data = _ec_example() + "notes: x\n"
    _wput(top, data)
    code, out, err = _record(top, 1, {"outcome": "confirmed"}, tmp)
    _eq((code, err, _obj(out)), (3, "", {"refused": "shape", "line": 20, "reason": "top-key"}), "out of shape")
    _eq(_wget(top), data.encode("utf-8"), "untouched")


NEW_SPEC = {"unit": "U-001", "role": "customer \"admin\"", "environment": "staging \u202e",
            "preconditions": ["catalog seeded", "signed in as \"customer\""],
            "steps": [{"action": "navigate", "target": "/orders/new",
                       "expect": {"kind": "heading", "text": "New order"}},
                      {"action": "click", "target": {"label": "Add \"item\""},
                       "expect": {"kind": "visible", "label": "Item details"}},
                      {"action": "wait", "target": "", "expect": {"kind": "visible"}}]}
NEW_TEXT = _prot("walkthrough:\n"
                 "  id: U-001\n"
                 "  unit: U-001\n"
                 "  role: \"customer \\\"admin\\\"\"\n"
                 "  environment: \"staging \\u202E\"\n"
                 "preconditions:\n"
                 "  - \"catalog seeded\"\n"
                 "  - \"signed in as \\\"customer\\\"\"\n"
                 "steps:\n"
                 "  - n: 1\n"
                 "    action: navigate\n"
                 "    target: \"/orders/new\"\n"
                 "    expect: { kind: \"heading\", text: \"New order\" }\n"
                 "  - n: 2\n"
                 "    action: click\n"
                 "    target: { label: \"Add \\\"item\\\"\" }\n"
                 "    expect: { kind: \"visible\", label: \"Item details\" }\n"
                 "  - n: 3\n"
                 "    action: wait\n"
                 "    target: \"\"\n"
                 "    expect: { kind: \"visible\" }\n")


def case_walk_new_canonical(tmp):
    """walk-new writes the canonical file -- quotes and a bidirectional control escaped, an object target as a flow
    mapping -- that walk-check reads in shape; the walkthroughs directory is made where absent; a second walk-new is
    refused, exists, the file as the first left it."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    src = _json_file(tmp, NEW_SPEC)
    code, out, err = _wcall("walk-new", top, "--from", src, wid="U-001")
    _eq((code, err), (0, ""))
    _eq(_obj(out), {"created": True, "steps": [1, 2, 3]})
    _eq(_wget(top, "U-001").decode("utf-8"), NEW_TEXT, "the canonical file")
    _eq(_wcheck(top, "U-001"), _wok([1, 2, 3], wid="U-001", ret=[1, 2]))
    _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR, WALK_DIR))), ["U-001.yml"], "no file left beside it")
    before = _wstat(top, "U-001")
    code, out, err = _wcall("walk-new", top, "--from", src, wid="U-001")
    _eq((code, err), (3, ""))
    _eq(_obj(out), {"refused": "exists", "line": None, "reason": None})
    _eq((_wget(top, "U-001").decode("utf-8"), _wstat(top, "U-001")), (NEW_TEXT, before), "the first file stands")
    spec = dict(NEW_SPEC, preconditions=[])
    code, out, err = _wcall("walk-new", top, "--from", _json_file(tmp, spec, "none.json"), wid="U-002")
    _eq((code, err), (0, ""), "no preconditions")
    _true(_prot("preconditions: []\nsteps:\n") in _wget(top, "U-002").decode("utf-8"), "preconditions: []")


def case_walk_new_no_hard_link(tmp):
    """On a file system that makes no hard link, exFAT or some shared folders, walk-new creates the walkthrough
    exclusively instead: created, its bytes the canonical file's, nothing left beside it, whichever error the link
    gives; a second one is refused, exists, and so is a file another hand placed before the create, which stands. A
    link failing otherwise is exit 2, nothing written, and so is a write of that create that fails."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    src = _json_file(tmp, NEW_SPEC)
    folder = os.path.join(top, BACKLOG_DIR, WALK_DIR)

    def new(wid, link):
        return _with("link", link, lambda: _wcall("walk-new", top, "--from", src, wid=wid), module=os)
    for k, code in enumerate(sorted(NO_HARD_LINK), 1):
        wid = "U-00%d" % k
        got, out, err = new(wid, _link_raising(code))
        _eq((got, err), (0, ""), errno.errorcode[code])
        _eq(_obj(out), {"created": True, "steps": [1, 2, 3]})
        _eq(_wget(top, wid).decode("utf-8"), NEW_TEXT.replace("U-001", wid, 1), "the canonical file")
        _eq(_obj(new(wid, _link_raising(code))[1]), {"refused": "exists", "line": None, "reason": None})
    names = ["U-00%d.yml" % k for k in range(1, len(NO_HARD_LINK) + 1)]
    _eq(sorted(os.listdir(folder)), names, "no file left beside them")

    def place():
        with open(os.path.join(folder, "U-009.yml"), "wb") as fh:
            fh.write(b"theirs\n")
    got, out, err = new("U-009", _link_raising(errno.EPERM, place))
    _eq((got, _obj(out)), (3, {"refused": "exists", "line": None, "reason": None}), "another hand's file")
    _eq(_wget(top, "U-009"), b"theirs\n", "it stands")
    os.unlink(os.path.join(folder, "U-009.yml"))
    _eq(new("U-009", _link_raising(errno.EIO))[0], 2, "a link failing otherwise")

    def failing(fd, data):
        raise OSError(errno.ENOSPC, "no space")
    _eq(_with("_rd_write", failing, lambda: new("U-009", _link_raising(errno.EPERM)))[0], 2, "the write failing")
    _eq(sorted(os.listdir(folder)), names, "nothing left")


def case_walk_new_from_refused(tmp):
    """A --from file outside its class -- a sixth verb, a line break, a string above 500 characters, an expect with
    no kind, a key outside its class or one YAML reads as no string, an extra key, no step, above 200 steps, a unit
    YAML reads as no string, written plain as it is (null, 123, true) -- is exit 2, and nothing is made, the
    walkthroughs directory included."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    step = NEW_SPEC["steps"][0]

    def steps(*s):
        return dict(NEW_SPEC, steps=list(s))
    for k, spec in enumerate((
            steps(dict(step, action="hover")), steps(dict(step, target="a\nb")), steps(dict(step, target="x" * 501)),
            steps(dict(step, expect={"text": "x"})), steps(dict(step, expect={"kind": "x", "Text": "y"})),
            steps(dict(step, target={"y": "10"})), steps(dict(step, note="x")), steps(dict(step, target=["a"])),
            steps(dict(step, expect={"kind": 1})), steps(), steps(*([step] * 201)), dict(NEW_SPEC, unit="../x"),
            dict(NEW_SPEC, unit="null"), dict(NEW_SPEC, unit="123"), dict(NEW_SPEC, unit="true"),
            dict(NEW_SPEC, role="a\u2028b"), dict(NEW_SPEC, preconditions="x"), dict(NEW_SPEC, extra=1),
            {k2: v for k2, v in NEW_SPEC.items() if k2 != "environment"})):
        code, out, err = _wcall("walk-new", top, "--from", _json_file(tmp, spec, "s%d.json" % k), wid="U-001")
        _refused(code, out, err, WHY_STEPS_FILE)
        _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), "%d: nothing made" % k)
    code, out, err = _wcall("walk-new", top, "--from", _json_file(tmp, steps(*([step] * 200)), "max.json"),
                            wid="U-001")
    _eq((code, err), (0, ""), "200 steps")


def case_walk_append_after_last(tmp):
    """Steps 3 and 4 go after step 2's last line, before captures:, at the existing entries' indents; captures stay
    byte for byte; a CRLF file takes CRLF lines; a steps block ending the file with no line ending gets one."""
    add = {"steps": [{"action": "type", "target": {"label": "Qty"}, "expect": {"kind": "value", "text": "2"}},
                     {"action": "select", "target": "#size", "expect": {"kind": "selected"}}]}
    added = ("  - n: 3\n"
             "    action: type\n"
             "    target: { label: \"Qty\" }\n"
             "    expect: { kind: \"value\", text: \"2\" }\n"
             "  - n: 4\n"
             "    action: select\n"
             "    target: \"#size\"\n"
             "    expect: { kind: \"selected\" }\n")
    src = _json_file(tmp, add)
    for name, eol in (("lf", "\n"), ("crlf", "\r\n")):
        top = os.path.join(tmp, name)
        _wput(top, _ec_example().replace("\n", eol))
        code, out, err = _wcall("walk-append", top, "--from", src)
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), {"appended": [3, 4]}, name)
        want = _prot(_step2_last(_ec_example(), added)).replace("\n", eol)
        _eq(_wget(top), want.encode("utf-8"), name + ": captures byte-equal")
        _eq(_wcheck(top), _wok([1, 2, 3, 4], slots=EC_SLOTS, ret=[1, 2, 3]), name)
    top = os.path.join(tmp, "deep")
    data = "walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\n-   n: 7\n    action: wait"
    _wout(tmp, data, 5, "indent", "column-0")
    data = "walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\n    -   n: 7\n        action: wait"
    _wput(top, data)
    code, out, err = _wcall("walk-append", top, "--from", src)
    _eq((code, err, _obj(out)), (0, "", {"appended": [8, 9]}), "no line ending")
    _eq(_wget(top).decode("utf-8"),
        _prot(data) + "\n    -   n: 8\n        action: type\n        target: { label: \"Qty\" }\n"
        "        expect: { kind: \"value\", text: \"2\" }\n    -   n: 9\n        action: select\n"
        "        target: \"#size\"\n        expect: { kind: \"selected\" }\n", "the indents of the entries there")


def case_walk_append_no_steps(tmp):
    src = _json_file(tmp, {"steps": [NEW_SPEC["steps"][0]]})
    for name, data in (("absent", "walkthrough:\n  id: W-001\n  unit: U-001\n"),
                       ("flow", "walkthrough:\n  id: W-001\n  unit: U-001\nsteps: []\n"),
                       ("null", "walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\ncaptures: []\n")):
        top = os.path.join(tmp, name)
        _wput(top, data)
        code, out, err = _wcall("walk-append", top, "--from", src)
        _eq((code, err), (3, ""), name)
        _eq(_obj(out), {"refused": "no-steps", "line": None, "reason": None}, name)
        _eq(_wget(top), data.encode("utf-8"), name + ": untouched")
    top = os.path.join(tmp, "full")
    _wput(top, "walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\n"
          + "".join("  - n: %d\n    action: wait\n" % k for k in range(1, 200)))
    code, out, err = _wcall("walk-append", top, "--from", _json_file(tmp, {"steps": [NEW_SPEC["steps"][0]] * 2}))
    _eq((code, err, _obj(out)), (3, "", {"refused": "too-many-steps", "line": None, "reason": None}), "201 steps")


def case_walk_symlink_refused(tmp):
    """A symbolic link at the walkthroughs directory, or at the walkthrough, is refused, never followed: exit 2,
    nothing read or written, the link's target untouched."""
    elsewhere = os.path.join(tmp, "elsewhere")
    _wput(elsewhere, _ec_example())
    answer = _json_file(tmp, {"outcome": "confirmed"}, "answer.json")
    steps = _json_file(tmp, {"steps": [NEW_SPEC["steps"][0]]}, "steps.json")
    new = _json_file(tmp, NEW_SPEC, "new.json")
    attest = _json_file(tmp, {"attestations": [{"claim": "c", "line": 4, "class": "rationale", "why": "w"}]},
                        "attest.json")
    keep = _json_file(tmp, {"keep": []}, "keep.json")
    for name, why in (("file", WHY_WALK_FILE), ("dir", WHY_WALK_DIR)):
        top = os.path.join(tmp, name)
        os.makedirs(os.path.join(top, BACKLOG_DIR, WALK_DIR))
        if name == "file":
            os.symlink(_wpath(elsewhere), _wpath(top))
        else:
            os.rmdir(os.path.join(top, BACKLOG_DIR, WALK_DIR))
            os.symlink(os.path.join(elsewhere, BACKLOG_DIR, WALK_DIR), os.path.join(top, BACKLOG_DIR, WALK_DIR))
        argvs = [["walk-check"], ["walk-stamp", "--page", "docs/a.md", "--blob", OID_A, "--at", AT_1],
                 ["walk-record", "--n", "1", "--answer", answer], ["walk-append", "--from", steps],
                 ["walk-retarget"], ["walk-remove", "--n", "1"],
                 ["walk-restore", "--from", new, "--blob", OID_A, "--was", OID_A],
                 ["walk-record", "--attestation", "1", "--answer", answer], ["walk-attest", "--from", attest],
                 ["walk-attest", "--prune", "--keep", keep],
                 ["walk-check", "--claims", os.path.join(tmp, name + ".json")]]
        if name == "dir":
            argvs.append(["walk-new", "--from", new])
        for argv in argvs:
            code, out, err = _call([argv[0], "--repo", top, "--id", "W-001"] + argv[1:])
            _refused(code, out, err, why)
            _eq((_IO["reads"], _IO["writes"]), (0, 0), "%s %s: nothing read or written" % (name, argv[0]))
    _eq(_wget(elsewhere), _ec_example().encode("utf-8"), "the link's target")
    _eq(os.listdir(os.path.join(elsewhere, BACKLOG_DIR, WALK_DIR)), ["W-001.yml"], "nothing made there")


def case_walk_bad_args(tmp):
    """Every walk verb's argument outside its class, a flag twice or as --flag=value, or a flag missing: exit 2, the
    flag named, nothing read, run or written."""
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    before = _wstat(top)
    answer = _json_file(tmp, {"outcome": "confirmed"}, "answer.json")
    stamp = ["--page", "docs/a.md", "--blob", OID_A, "--at", AT_1]

    def argv(verb, *rest, wid="W-001"):
        return [verb, "--repo", top, "--id", wid] + list(rest)
    for args, why in (
            (argv("walk-check", wid="../x"), WHY_ID), (argv("walk-check", wid="W-001\n"), WHY_ID),
            (argv("walk-record", "--n", "0", "--answer", answer), WHY_N),
            (argv("walk-record", "--n", "x", "--answer", answer), WHY_N),
            (argv("walk-record", "--n", "01", "--answer", answer), WHY_N),
            (argv("walk-stamp", *stamp[:3], "zz", *stamp[4:]), WHY_BLOB_ARG),
            (argv("walk-stamp", *stamp[:5], "now"), WHY_AT),
            (argv("walk-stamp", *stamp[:5], "2026-11-17 14:03:09Z"), WHY_AT),
            (argv("walk-stamp", "--page", "a/../b.md", *stamp[2:]), WHY_PAGE),
            (argv("walk-record", "--n", "1", "--answer", "relative.json"), WHY_ANSWER_PATH),
            (argv("walk-append", "--from", "relative.json"), WHY_STEPS_PATH),
            (argv("walk-new", "--from", answer, wid="null"), WHY_WALK_ID),
            (argv("walk-new", "--from", answer, wid="2026-11-18"), WHY_WALK_ID),
            (argv("walk-stamp", *stamp, "--at", AT_1), WHY_USAGE),
            (argv("walk-stamp", *stamp[:4]), WHY_USAGE),
            (argv("walk-record", "--n=1", "--answer", answer), WHY_USAGE),
            (argv("walk-record", "--answer", answer), WHY_USAGE),
            (argv("walk-check", "--status", "x"), WHY_USAGE),
            (argv("walk-retarget", "--n", "1"), WHY_USAGE), (argv("walk-remove", "--n", "x"), WHY_N),
            (argv("walk-attest", "--from", answer, wid="../x"), WHY_ID),
            (argv("walk-record", "--attestation", "1", "--answer", answer, wid="../x"), WHY_ID),
            (argv("walk-restore", "--from", "relative", "--blob", OID_A, "--was", OID_A), WHY_STEPS_PATH),
            (argv("walk-restore", "--from", answer, "--blob", "zz", "--was", OID_A), WHY_BLOB_ARG),
            (argv("walk-restore", "--from", answer, "--blob", OID_A, "--was", OID_A[:39]), WHY_WAS),
            (argv("walk-restore", "--from", answer, "--blob", OID_A), WHY_USAGE),
            (argv("walk-restore", "--from", answer, "--blob", OID_A, "--was", OID_A, "--was", OID_A), WHY_USAGE),
            (argv("walk-retarget", "--record"), WHY_USAGE), (argv("walk-retarget", "--to", answer), WHY_USAGE),
            (argv("walk-retarget", "--n", "0"), WHY_USAGE), (argv("walk-remove"), WHY_USAGE),
            (["walk-check", "--repo", top, "--id", "W-001", "--id", "W-002"], WHY_USAGE),
            (["walk-check", "--repo", top], WHY_USAGE),
            (["walk-check", "--id", "W-001"], WHY_USAGE)):
        code, out, err = _call(args)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (args[3:],))
    _eq((_wget(top), _wstat(top)), (_ec_example().encode("utf-8"), before), "untouched")


def case_walk_changed_while_reading(tmp):
    """Another writer changes the walkthrough after a walk verb read it: the last look before the rename sees it,
    exit 3, changed-while-reading, that writer's bytes stand and no new file is left beside them."""
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    theirs = (_ec_example() + "# theirs\n").encode("utf-8")
    calls = []
    real = _walk_read

    def racing(*args):
        got = real(*args)
        if not calls:
            _wput(top, theirs)
        calls.append(args)
        return got
    code, out, err = _with("_walk_read", racing, lambda: _record(top, 1, {"outcome": "confirmed"}, tmp))
    _eq((code, err), (3, ""))
    _eq(_obj(out), {"refused": "changed-while-reading", "line": None, "reason": None})
    _eq(_wget(top), theirs, "the other writer's change stands")
    _eq(os.listdir(os.path.join(top, BACKLOG_DIR, WALK_DIR)), ["W-001.yml"], "no new file left")


def case_walk_changed_after_write(tmp):
    """Another writer replaces the walkthrough after the rename: the read-back finds bytes the verb did not write,
    exit 2 with the walkthrough's read-back text, and those bytes stand."""
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    theirs = (_ec_example() + "# theirs\n").encode("utf-8")
    calls = []
    real = _walk_read

    def racing(*args):
        if len(calls) == 1:  # the read-back after the write
            _wput(top, theirs)
        calls.append(args)
        return real(*args)
    code, out, err = _with("_walk_read", racing, lambda: _stamp(top))
    _refused(code, out, err, WHY_WALK_RACED)
    _eq(_wget(top), theirs, "not overwritten")


def case_walk_counts(tmp):
    """walk-check counts, never prints: a differs with no observed text or an empty one, a blocked with no note, a
    slot outside the unit-id class or none, an after_step that is neither a step number nor null, empty or absent; ids
    outside the class print null."""
    data = ("walkthrough:\n  id: W 001\n  unit: U-001\n"
            "steps:\n"
            "  - n: 1\n    action: wait\n    result: { outcome: differs }\n"
            "  - n: 2\n    action: wait\n    result: { outcome: differs, observed: \"\" }\n"
            "  - n: 3\n    action: wait\n    result:\n      outcome: differs\n      observed: ~\n"
            "  - n: 5\n    action: wait\n    result: { outcome: blocked }\n"
            "  - n: 9\n    action: wait\n    result: { outcome: blocked, note: \"no env\" }\n"
            "  - n: 10\n    action: 'click'\n"
            "captures:\n"
            "  - { slot: a b, after_step: 1 }\n"
            "  - slot: img-1\n    after_step: x\n"
            "  - { shows: \"x\" }\n"
            "  - { slot: \"img-2\", after_step: 9 }\n")
    _eq(_wshape(tmp, data), _wok([1, 2, 3, 5, 9, 10], differs=[1, 2, 3], blocked=[5, 9], dno=[1, 2, 3], bnn=[5],
                                 slots=[{"slot": "img-1", "after_step": None}, {"slot": "img-2", "after_step": 9}],
                                 outside=2, wid=None))
    at = _line_of(data, "  - { shows: \"x\" }")
    _wout(tmp, data.replace("  - { shows: \"x\" }\n", "  - { shows: [x] }\n"), at, "capture", "flow-value")
    _wout(tmp, data.replace("  - { shows: \"x\" }\n", "  - x\n"), at, "capture", "scalar")
    _wout(tmp, data.replace("  - { shows: \"x\" }\n", "  - { slot: a, slot: b }\n"), at, "duplicate-key", "dup")


def case_id_class_matches_walkthrough_flag(tmp):
    """id-class answers, reading and running nothing, whether a value is in the unit-id class and in edit's
    --walkthrough class, and its walkthrough answer is the one edit's argument test gives for each value: every form
    YAML reads as no string refused, every string near one taken -- save null, which edit takes to clear a
    walkthrough (edit_walkthrough_cleared) and which names none, so id-class answers false for it."""
    top = _repo(tmp, MINI)
    for v in NON_STRING_IDS + STRING_IDS + ("../x", "x y", "", "U-001\n"):
        code, out, err = _call(["id-class", "--id", v])
        _eq((code, err), (0, ""), repr(v))
        _eq(_obj(out), {"unit_id": _unit_id(v), "walkthrough": v in STRING_IDS}, repr(v))
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % v)
        code, out, err = _edit(top, "U-001", "missing", walkthrough=v)
        _eq(code == 2 and err == "backlog-lines: not run (%s)\n" % WHY_WALKTHROUGH, v not in STRING_IDS + ("null",),
            "%r: edit --walkthrough agrees" % v)


def case_id_class_bad_args(tmp):
    """id-class takes one --id and nothing else."""
    for argv in (["id-class"], ["id-class", "--id", "a", "--id", "b"], ["id-class", "--id=a"],
                 ["id-class", "--repo", tmp, "--id", "a"], ["id-class", "--id"]):
        code, out, err = _call(argv)
        _refused(code, out, err, WHY_USAGE)


def case_walk_stamp_page_bounded(tmp):
    """A stamp's page above 4,096 bytes reads out of its form, reason page, and walk-check prints none of it; one of
    4,096 bytes reads ok. walk-stamp refuses such a --page before anything is read, and takes one of 4,096 bytes."""
    at_cap = "docs/" + "a" * (STAMP_PAGE_CAP - len("docs/.md")) + ".md"
    over = at_cap.replace("docs/", "docs/b", 1)
    _eq((len(at_cap), len(over)), (STAMP_PAGE_CAP, STAMP_PAGE_CAP + 1), "the fixtures' lengths")
    example = _ec_example()
    after = example.index("preconditions:\n")

    def with_page(page):
        stamp = "stamp:\n  page: %s\n  blob: %s\n  at: \"%s\"\n" % (page, OID_A, AT_1)
        return example[:after] + stamp + example[after:]
    _eq(_wshape(tmp, with_page(at_cap), "cap")["stamp"], {"state": "ok", "page": at_cap, "blob": OID_A, "reason": None})
    top = os.path.join(tmp, "over")
    _wput(top, with_page(over))
    code, out, err = _wcall("walk-check", top)
    _eq((code, err, _obj(out)["stamp"]), (0, "", {"state": "out", "page": None, "blob": None, "reason": "page"}))
    _true("b" + "a" * 64 not in out and len(out) < 2000, "nothing of the page printed")
    code, out, err = _stamp(top, page=over)
    _refused(code, out, err, WHY_PAGE)
    _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "--page above the cap: nothing read, run or written")
    code, out, err = _stamp(top, page=at_cap)
    _eq((code, err, _obj(out)), (0, "", {"stamp_line": _line_of(example, "preconditions:") + 2, "cleared": [],
                                         "cleared_attestations": []}), "--page at the cap")
    _eq(_wcheck(top)["stamp"], {"state": "ok", "page": at_cap, "blob": OID_A, "reason": None}, "restamped")


def case_walk_flow_duplicate_key_out(tmp):
    """A key twice in a flow mapping -- an expect's, a target's, one nested, one with no value, a preconditions
    item's, a quoted key with no space after its colon -- is out of shape, duplicate-key, at its line, as the same
    pair in a block mapping is. Keys are one by their text, never by the value YAML would resolve them to: a quoted
    key and a plain one of the same text are one, 1 and "1" are one, and every key whose text is null, Null, NULL or
    ~ is one, in a flow mapping or a block one; yes and true are two. A key repeated in two mappings, a value repeated
    in a list, and quoted keys with no space after their colons are in shape; and a stamp holding a key twice is
    read, out of its form, never refused."""
    expect2 = "    expect: { kind: visible, label: \"Item details\" }"
    target2 = "    target: { label: \"Add item\" }"
    for name, old, new in (("expect", expect2, "    expect: { kind: visible, kind: hidden }"),
                           ("quoted", target2, "    target: { label: \"Add item\", \"label\": x }"),
                           ("nested", target2, "    target: { within: { role: dialog, role: x } }"),
                           ("no-value", target2, "    target: { label, label }"),
                           ("precondition", "  - \"catalog seeded\"", "  - { seeded: yes, seeded: no }"),
                           ("compact", expect2, "    expect: {\"kind\":visible,\"kind\":hidden}"),
                           ("by-text", target2, "    target: { 1: a, \"1\": b }"),
                           ("null-flow", target2, "    target: { ~: a, \"null\": b }"),
                           ("null-block", target2, "    target:\n      null: a\n      Null: b")):
        data = _ec_example().replace(old + "\n", new + "\n")
        _wout(tmp, data, _line_of(data, new.split("\n")[-1]), "duplicate-key", name)
    for name, old, new in (("apart", target2, "    target: { label: \"Add item\", within: { label: x } }"),
                           ("in-a-list", target2, "    target: { label: [a, a] }"),
                           ("compact-two", expect2, "    expect: {\"kind\":1,\"count\":1}"),
                           ("compact-same-value", target2, "    target: {\"label\":Add,\"role\":Add}"),
                           ("not-by-value", target2, "    target: { yes: a, true: b }")):
        _eq(_wshape(tmp, _ec_example().replace(old + "\n", new + "\n"), name)["shape"], "ok", name)
    got = _wshape(tmp, _ec_example() + "stamp: { page: docs/a.md, page: docs/b.md }\n", "stamp")
    _eq((got["shape"], got["stamp"]["state"], got["stamp"]["reason"]), ("ok", "out", "form"), "stamp")


def case_walk_too_large_and_overflow(tmp):
    """Each writing verb refuses, exit 3, too-large, writing nothing, where the file it would write is above 1 MiB:
    walk-stamp, walk-record, walk-append and walk-retarget on a file 40 bytes under the cap, walk-retarget asking git
    for no blob, and walk-new on 200 steps whose escaped strings pass it, nothing made. walk-append refuses
    too-many-steps where a step number would pass 999,999,999."""
    head = _ec_example().encode("utf-8")
    near = head + b"#" * (WALK_CAP - len(head) - 41) + b"\n"
    _eq(len(near), WALK_CAP - 40, "the fixture is 40 bytes under the cap")
    head = _step2_last(_ec_example(), "    result: { outcome: differs, observed: \"o\", renamed: \"%s\" }\n"
                       % ("x" * 100)).encode("utf-8")
    renamed = head + b"#" * (WALK_CAP - len(head) - 41) + b"\n"
    _eq(len(renamed), WALK_CAP - 40, "the renamed fixture is 40 bytes under the cap")
    one = _json_file(tmp, {"steps": [NEW_SPEC["steps"][0]]}, "one.json")
    too_large = {"refused": "too-large", "line": None, "reason": None}
    for name, call in (("stamp", lambda top: _stamp(top)),
                       ("record", lambda top: _record(top, 1, {"outcome": "differs", "observed": "x" * 100}, tmp)),
                       ("append", lambda top: _wcall("walk-append", top, "--from", one)),
                       ("retarget", lambda top: _wcall("walk-retarget", top))):
        top = os.path.join(tmp, name)
        data = renamed if name == "retarget" else near
        _wput(top, data)
        _eq(_wcheck(top)["shape"], "ok", name + ": in shape before")
        before = _wstat(top)
        code, out, err = call(top)
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", too_large, 0), name)
        _eq((_wget(top), _wstat(top)), (data, before), name + ": untouched")
        if name == "retarget":
            _eq(_IO["git"], 0, "retarget: no blob asked")
    bidi = "\u202e" * STEP_TEXT_CAP
    big = _json_file(tmp, dict(NEW_SPEC, steps=[{"action": "click", "target": bidi,
                                                 "expect": {"kind": bidi, "text": bidi}}] * STEPS_CAP),
                     "big.json", ascii=False)
    _true(os.path.getsize(big) <= STEPS_FILE_CAP, "the --from file is in its class")
    top = os.path.join(tmp, "new")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    code, out, err = _wcall("walk-new", top, "--from", big, wid="U-001")
    _eq((code, err, _obj(out), _IO["writes"]), (3, "", too_large, 0), "walk-new")
    _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), "walk-new: nothing made")
    data = "walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\n  - n: 999999999\n    action: wait\n"
    top = os.path.join(tmp, "overflow")
    _wput(top, data)
    code, out, err = _wcall("walk-append", top, "--from", one)
    _eq((code, err, _obj(out)), (3, "", {"refused": "too-many-steps", "line": None, "reason": None}), "overflow")
    _eq(_wget(top), data.encode("utf-8"), "overflow: untouched")


def case_walk_whitespace_is_no_text(tmp):
    """Whitespace alone is no observed text and no note: walk-record refuses such an answer, exit 2, the answer file
    outside its class; and walk-check counts a recorded one -- double- or single-quoted, an escape among it -- in
    differs_no_observed or blocked_no_note, while text with spaces around it counts as text."""
    for k, answer in enumerate(({"outcome": "differs", "observed": "   "}, {"outcome": "differs", "observed": "\t"},
                                {"outcome": "blocked", "note": " \u3000 \u00a0"})):
        _record_refused(tmp, answer, "blank-%d" % k)
    data = ("walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\n"
            "  - n: 1\n    action: wait\n    result: { outcome: differs, observed: \"   \" }\n"
            "  - n: 2\n    action: wait\n    result: { outcome: differs, observed: \"\\t\\u00A0 \" }\n"
            "  - n: 3\n    action: wait\n    result:\n      outcome: blocked\n      note: '  '\n"
            "  - n: 4\n    action: wait\n    result: { outcome: differs, observed: \" x \" }\n"
            "  - n: 5\n    action: wait\n    result: { outcome: blocked, note: \" why \" }\n")
    _eq(_wshape(tmp, data), _wok([1, 2, 3, 4, 5], differs=[1, 2, 4], blocked=[3, 5], dno=[1, 2], bnn=[3]))


def case_constants_assigned_once(tmp):
    """Every module-level constant -- each WHY_ text, each class, each REASONS tuple, any name in capitals -- is
    assigned once in the whole script and this self-test, which share one namespace, so no later assignment replaces an
    earlier one's value unseen, as a second WHY_BLOB once replaced export's line with walk-stamp's."""
    import collections
    trees = []
    for path in (os.path.abspath(__file__), SELFTEST_PATH):
        with open(path, encoding="utf-8") as fh:
            trees.append(ast.parse(fh.read()))
    counts = collections.Counter()

    def scan(body):  # module level, through if, try and with blocks, never into a function or a class
        for node in body:
            targets = (node.targets if isinstance(node, ast.Assign)
                       else [node.target] if isinstance(node, (ast.AnnAssign, ast.AugAssign)) else [])
            for target in targets:
                for name in ast.walk(target):
                    if isinstance(name, ast.Name) and re.fullmatch(r"[A-Z][A-Z0-9_]*", name.id):
                        counts[name.id] += 1
            for field in ("body", "orelse", "finalbody", "handlers"):
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    scan(getattr(node, field, None) or [])
    for tree in trees:
        scan(tree.body)
    _eq(sorted(name for name, n in counts.items() if n > 1), [], "the constants assigned twice")
    _true(all(name in counts for name in ("WHY_BLOB", "WHY_BLOB_ARG", "WHY_UNDO", "REASONS", "WALK_REASONS",
                                          "STAMP_REASONS", "UNIT_ID_RE", "STAMP_AT_RE", "X_RE")), "the scan sees them")


def case_export_blob_line_pinned(tmp):
    """export's exit-2 line for a blob not as its listing named it -- a commit whose tree lists a tree as a file -- is
    the text it has had since it shipped, byte for byte: a literal here, never the constant, which a second
    assignment once replaced. docs-verify.md's DOCS_VERIFY_EXPORT stop quotes the script's one stderr line by the
    opening every such line has, which main writes."""
    top, oid = _src(tmp, {"a.txt": b"a\n"})
    tree_oid = _fx(top, "rev-parse", oid + "^{tree}").strip()
    raw = b"100644 a.txt\0" + bytes.fromhex(tree_oid)
    crafted = _fx(top, "commit-tree", "-m", "a tree as a file",
                  _fx_in(top, raw, "hash-object", "-t", "tree", "-w", "--literally", "--stdin").strip()).strip()
    d, out, man = _xdir(tmp)
    code, stdout, err = _export(top, crafted, out, man, "--whole")
    _eq((code, stdout, err),
        (2, "", "backlog-lines: not run (git did not give a blob of the commit as its listing named it)\n"))
    with open(DV_PATH, encoding="utf-8") as fh:
        stop = [ln for ln in fh.read().split("\n")
                if "`DOCS_VERIFY_EXPORT: backlog-lines.py export could not run" in ln]
    _eq(len(stop), 1, "docs-verify.md gives the export stop once")
    _true("<its one stderr line, where it is one line opening backlog-lines: not run (" in stop[0],
          "the stop quotes the line by its opening")
    _true(err.startswith("backlog-lines: not run ("), "the line opens so")


def case_capture_export_line_pinned(tmp):
    """docs-capture.md's DOCS_CAPTURE_EXPORT stop in its first form -- /docs-capture's Phase 5, where export could not
    run on a clone -- quotes the script's one stderr line by the opening every such line has, which main writes, as
    docs-verify.md's DOCS_VERIFY_EXPORT does: the file is read as case_export_blob_line_pinned reads that one, on the
    same crafted commit, whose tree lists a tree as a file, so the line and the script's text change together."""
    top, oid = _src(tmp, {"a.txt": b"a\n"})
    tree_oid = _fx(top, "rev-parse", oid + "^{tree}").strip()
    raw = b"100644 a.txt\0" + bytes.fromhex(tree_oid)
    crafted = _fx(top, "commit-tree", "-m", "a tree as a file",
                  _fx_in(top, raw, "hash-object", "-t", "tree", "-w", "--literally", "--stdin").strip()).strip()
    d, out, man = _xdir(tmp)
    code, stdout, err = _export(top, crafted, out, man, "--whole")
    _eq((code, stdout), (2, ""), "export could not run on the crafted commit")
    with open(DC_PATH, encoding="utf-8") as fh:
        stop = [ln for ln in fh.read().split("\n")
                if "`DOCS_CAPTURE_EXPORT: backlog-lines.py export could not run" in ln]
    _eq(len(stop), 1, "docs-capture.md gives the export stop's first form once")
    _true("<its one stderr line, where it is one line opening backlog-lines: not run (" in stop[0],
          "the stop quotes the line by its opening")
    _true(err.startswith("backlog-lines: not run (") and err.count("\n") == 1 and err.endswith(")\n"),
          "the line opens so, on one line")


def _read_linear(tmp, big, small, name):
    """_wshape of `big` and of `small`, a tenth of its size, interleaved, each read twice and the fastest of each
    kept: (big's object, big's time, small's time). Read back to back, the two meet the same load, so their ratio
    measures the reader and not the machine: about 10 where the reader is linear, about 100 where it is quadratic."""
    took, tenth, got = [], [], None
    for _ in range(2):
        started = time.monotonic()
        _wshape(tmp, small, name + "-tenth")
        tenth.append(time.monotonic() - started)
        started = time.monotonic()
        got = _wshape(tmp, big, name)
        took.append(time.monotonic() - started)
    return got, min(took), min(tenth)


def case_walk_many_keys_read_in_time(tmp):
    """The reader's cost grows with the file, never with the square of a mapping's keys: 20,000 distinct keys in a
    block mapping, 20,000 in one flow mapping, and 5,000 steps whose results hold whitespace alone, each read within 30
    times a tenth of it read beside it (_read_linear) -- a ratio a load slowing both alike leaves standing, where a
    linear read takes about 10 times and a quadratic key test about 100 -- and the null words still one key at the end
    of such a mapping. walk-check's test of a step's removal makes one C-speed scan of the joined expect text per
    distinct gone name, and no Python pass over the steps per gone step: on a walkthrough of nearly 1 MiB, every other
    step gone, each named by a label of its own that no step's expect holds, _step_moves alone, the fastest of three
    runs, is faster than the reader's parse of the same text, timed just before it -- the machine's speed cancelling
    out, where the quadratic scan takes several times the parse -- and the whole is read and tested within the same 30
    times a tenth of it, every gone step removable."""
    head = "walkthrough:\n  id: W-001\n  unit: U-001\n"

    def kinds(n):  # each input of n keys, n/4 steps
        block = "".join("  k%d: v\n" % k for k in range(n))
        flow = "  environment: { " + ", ".join("k%d: v" % k for k in range(n)) + " }\n"
        steps = "steps:\n" + "".join("  - n: %d\n    action: wait\n    result: { outcome: differs, observed: \"  \" }\n"
                                     % k for k in range(1, n // 4 + 1))
        return (("block", head + block, None), ("flow", head + flow, None),
                ("steps", head + steps, list(range(1, n // 4 + 1))),
                ("null-words", head + block + "  null: a\n  Null: b\n", n + 5))
    for (name, data, want), (_, small, _) in zip(kinds(20000), kinds(2000)):
        got, took, tenth = _read_linear(tmp, data, small, name)
        _true(took < 30 * tenth, "%s: read in %.2f seconds, %.1f times a tenth's %.2f, within 30"
              % (name, took, took / tenth, tenth))
        if isinstance(want, int):
            _eq(got, {"shape": "out", "line": want, "reason": "duplicate-key", "mendable": False}, name)
        else:
            _eq(got["shape"], "ok", name)
            if want:
                _eq((got["steps"], got["differs_no_observed"]), (want, want), name)

    def gone(cap):  # (the walkthrough of every other step gone within cap bytes, its last step's n plus one)
        parts, k, size = [head, "steps:\n"], 0, len(head) + 7
        while True:
            k += 1
            step = ("  - n: %d\n    action: wait\n    target: {label: L%d}\n    expect: {kind: v, t: z}\n" % (k, k)
                    + ("    result: {outcome: differs}\n" if k % 2 else "    result: {outcome: blocked, gone: true}\n"))
            if size + len(step) > cap:
                return "".join(parts), k
            parts.append(step)
            size += len(step)
    text, k = gone(WALK_CAP)
    got, took, tenth = _read_linear(tmp, text, gone(WALK_CAP // 10)[0], "gone")
    _true(took < 30 * tenth, "gone: read and tested in %.2f seconds, %.1f times a tenth's %.2f, within 30"
          % (took, took / tenth, tenth))
    _eq((got["shape"], got["retargetable"], got["gone"], got["gone_kept"]),
        ("ok", list(range(1, k)), list(range(2, k, 2)), []), "gone: every gone step removable")
    started = time.monotonic()
    w = WALK_PLACE.read(text.encode("utf-8"))
    parse = time.monotonic() - started
    runs = []
    for _ in range(3):  # back to back with the parse, so the machine's speed cancels out
        started = time.monotonic()
        _step_moves(w)
        runs.append(time.monotonic() - started)
    _true(min(runs) < parse, "gone: _step_moves in %.2f seconds, %.2f times the parse's %.2f, within 1"
          % (min(runs), min(runs) / parse, parse))


def case_walk_shape_paragraph_pinned(tmp):
    """EC section 4's shape paragraph names, in its out-of-shape list, exactly the reasons the walkthrough reader
    gives; they are the backlog's line reasons less its four of structure, with the walkthrough's own. Its in-shape
    list names a result's keys as RESULT_KEYS, in order, and the outcome each but outcome stands on as RESULT_ONLY,
    gone a plain true."""
    sec = _ec_section(4)
    at = sec.index(WALK_LEAD)
    shape = next(ln for ln in sec[at:].split("\n") if ln.startswith("- **In shape:**"))
    seg = shape[shape.index("a step's `result:`"):]
    seg = seg[:seg.index(";")]
    keys = re.search(r"its keys among (.*?), `outcome` a plain ", seg)
    _true(keys is not None, "the in-shape list names a result's keys")
    _eq(re.findall(r"`([a-z_]+)`", keys.group(1)), list(RESULT_KEYS), "the paragraph's result keys")
    only = {(key, outcome) for keys_on, outcome in re.findall(
        r"((?:`[a-z]+` and )?`[a-z]+`)(?: a plain `true`)? on `([a-z]+)` alone", seg)
            for key in re.findall(r"`([a-z]+)`", keys_on)}
    _eq(only, set(RESULT_ONLY), "the outcome each result key but outcome stands on")
    _true("`gone` a plain `true` on" in seg, "gone a plain true")
    bullet = next(ln for ln in sec[at:].split("\n") if ln.startswith("- **Out of shape**"))
    words = [w for group in re.findall(r"\((`[a-z][a-z-]*`(?:, `[a-z][a-z-]*`)*)\)", bullet)
             for w in re.findall(r"`([a-z][a-z-]*)`", group)]
    _eq(sorted(words), sorted(WALK_REASONS), "the paragraph's reasons")
    _eq(len(set(WALK_REASONS)), len(WALK_REASONS), "no reason twice")
    _eq(sorted(set(REASONS) - set(WALK_REASONS)), ["entry-opener", "status", "units-not-block", "units-twice"],
        "the backlog's structure reasons alone are not the walkthrough's")


def case_slot_comment_pinned(tmp):
    """The image-slot comment is page text a program matches: unit-brief section 3.3's step 5 gives it, once, as
    the line doc-writer writes, and docs-verify.md's slot program, which /docs-verify runs at its walk to find the
    slots a page carries, holds its opening as a Python literal, once -- the program building the whole line from it
    and the slot -- so a reword of either side turns the build red rather than leaving every slot unasked. Run from
    that file's own bytes on a fixture page, the program counts the lines that are the comment once the spaces, tabs
    and CR around it are set aside, so a slot inside an indented list item is found; it prints the count and exits 0
    only where the count is one -- printing `filled` in place of 1 where the slot's next line, the first after the
    comment holding more than spaces, tabs and CR, opens with an image whose reference resolves (a URL, or a regular
    file inside the top level, reached by no link), and 1 otherwise, with a `replace` line -- one JSON object naming
    the image's lines, its own text, its reference and the definition lines that go with it -- where that image
    does not resolve, or is reference-style with no definition the reader finds. No other command or reference
    holds a program that matches it: docs-write.md and backlog-run.md hold the literal nowhere."""
    with open(UB_PATH, encoding="utf-8") as fh:
        ub = fh.read()
    sec = ub[ub.index("\n### 3.3 "):ub.index("\n### 3.4 ")]
    step5 = next(p for p in sec.split("\n\n") if p.startswith("**Step 5 "))
    _eq(step5.count("`" + SLOT_COMMENT + "<slot> -->`"), 1, "section 3.3 step 5 gives the slot comment once")
    _eq(step5.count(SLOT_COMMENT), 1, "and the opening nowhere else in that step")
    literal = '"' + SLOT_COMMENT + '"'
    with open(DV_PATH, encoding="utf-8") as fh:
        dv = fh.read()
    _eq(dv.count(literal), 1, "docs-verify's slot program holds the opening's literal, once")
    at = dv.index(literal)
    start, end = dv.rfind(INLINE_LEAD, 0, at), dv.find("'", at)
    _true(start != -1 and "'" not in dv[start + len(INLINE_LEAD):at] and end != -1,
          "the literal stands inside a python3 -I -X utf8 -c program")
    _true(dv[at:end].startswith(literal + " + sys.argv[2] + \" -->\""), "the program builds the whole line from it")
    # The program, run from docs-verify.md's own bytes: a line matches where it is the comment once the spaces, tabs
    # and CR around it are set aside -- a slot inside a list item is indented -- and exactly one line must match; the
    # count it prints tells no comment (0) from a comment on more than one line. A comment found once whose next line
    # holding more than spaces, tabs and CR -- one or more blank lines between, as a formatter leaves them -- opens
    # with an image whose reference resolves prints filled, still exit 0: an inline image, one with text after it, an
    # <img> tag in single quotes naming a URL, a destination whose character reference decodes to the file's name,
    # and a reference-style image whose label a definition on the page defines, case and whitespace differing. A
    # placeholder, one with text after it, a link at the path, a path out of the top level, an <img> spread over
    # three lines and a reference-style image with an attribute list print 1 and a replace object: the image's lines,
    # its own text, its reference, and the line of its definition where no other image or link uses the label (a
    # label another image uses keeps it). A prose line ending in ), a line opening ! and not ![, text before an image,
    # another slot's comment, a label defined only in an indented code block, and no next line, print 1 alone. The
    # re-review's cases too: an alt holding balanced brackets or a code span, a destination holding parentheses two
    # deep, and a definition in a blockquote read filled; a definition inside a multi-line HTML comment defines
    # nothing; one whose destination is on the next line goes whole, both its lines named; an <img> whose span reaches
    # another slot's comment is no image; and a definition line of 130,000 spaces before a ( is read within the
    # run's timeout, since a definition line above 4,096 characters is read as text. And R46b's: a reference-style
    # image whose definition the reader does not find -- in an indented code block, a comment, after a lone [l]: whose
    # next line opens a fence, in a fence a deeper > ``` does not close, in a <pre> whose over-long opener still opens
    # it, or in a blockquote four columns into a nested list -- prints 1 and a replace object, its ref null and no
    # definition; and a definition sharing its line with a list marker is found, its definition never named. And
    # Commit E's re-review's: an inline image whose ref holds a space is replaced whole, through its closing
    # parenthesis, its caption kept; <main/x.png> on the line after a lone [l]: is its destination, no HTML block
    # start; and a fence-like line indented five columns there is its destination too. And Commit F's check: a ) in
    # a quoted title of such an image does not close it, and a quote never closed leaves its markup at ![alt]. And lane
    # WV's: a reference opening with / is a path from the site's root, and names a file of the static folder.
    program = dv[start + len(INLINE_LEAD):end]
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, "docs"))
    os.makedirs(os.path.join(top, "assets"))
    os.makedirs(os.path.join(top, "static", "img"))
    for made in (os.path.join(top, "assets", "x.png"), os.path.join(top, "docs", "b.png"),
                 os.path.join(top, "static", "img", "a.png"),
                 os.path.join(tmp, "outside.png"), os.path.join(top, "docs", "f((1)).png")):
        with open(made, "wb") as fh:
            fh.write(b"\x89PNG")
    os.symlink(os.path.join(top, "docs", "b.png"), os.path.join(top, "docs", "link.png"))
    page = os.path.join(top, "docs", "slots.md")
    with open(page, "w", encoding="utf-8", newline="") as fh:
        fh.write("---\nunit: U-1\n---\n1. Open it.\n\n   " + SLOT_COMMENT + "a -->\n\t" + SLOT_COMMENT + "b -->  \r\n"
                 + SLOT_COMMENT + "c -->\n" + SLOT_COMMENT + "d --> and text\n  " + SLOT_COMMENT + "e -->\n"
                 + SLOT_COMMENT + "e -->\n"
                 + SLOT_COMMENT + "g -->\n![alt](../assets/x.png)\n"
                 + "  " + SLOT_COMMENT + "h -->\n  ![a](b.png)  \r\n"
                 + SLOT_COMMENT + "i -->\n![a](b.png) trailing\n"
                 + SLOT_COMMENT + "k -->\nClick **Save** (top right)\n"
                 + SLOT_COMMENT + "l -->\n!note (see below)\n"
                 + SLOT_COMMENT + "m -->\n\n![a](../assets/x.png)\n"
                 + SLOT_COMMENT + "n -->\nSee ![a](b.png)\n"
                 + SLOT_COMMENT + "o -->\n\n \t\r\n![TODO](TODO)\n"
                 + SLOT_COMMENT + "p -->\n![a](link.png)\n"
                 + SLOT_COMMENT + "q -->\n<img src='https://cdn.example.com/q.png'>\n"
                 + SLOT_COMMENT + "r -->\n![a][Shot  ONE]\n"
                 + SLOT_COMMENT + "s -->\n![a](../../outside.png)\n"
                 + SLOT_COMMENT + "t -->\n![TODO](TODO) Figure 1.\n"
                 + SLOT_COMMENT + "u -->\n<img\n  src=\"TODO\"\n  alt=\"x\"> after\n"
                 + SLOT_COMMENT + "v -->\n![a][lonely]{ width=3 }\n"
                 + SLOT_COMMENT + "w -->\n![a][shared]\nSee ![b][shared] too.\n"
                 + SLOT_COMMENT + "x -->\n![a](b&#46;png)\n"
                 + SLOT_COMMENT + "y -->\n![a][incode]\n\n    [incode]: b.png\n\n"
                 + SLOT_COMMENT + "z1 -->\n![The [Save] button](b.png)\n"
                 + SLOT_COMMENT + "z2 -->\n![Press `]` now](../assets/x.png)\n"
                 + SLOT_COMMENT + "z3 -->\n![a](f((1)).png)\n"
                 + SLOT_COMMENT + "z4 -->\n![a][hc]\n"
                 + SLOT_COMMENT + "z5 -->\n![a][bq]\n"
                 + SLOT_COMMENT + "z6 -->\n![a][nl]\n"
                 + SLOT_COMMENT + "z7 -->\n<img alt=\"x\n" + SLOT_COMMENT + "z8 -->\n\" src=\"TODO\">\n"
                 + SLOT_COMMENT + "z9 -->\n![a][d1]\n" + SLOT_COMMENT + "za -->\n![a][d2]\n"
                 + SLOT_COMMENT + "zb -->\n![a][d3]\n" + SLOT_COMMENT + "zc -->\n![a][d4]\n"
                 + SLOT_COMMENT + "zd -->\n![a][d5] caption\n"
                 + SLOT_COMMENT + "ze -->\n![e1](a b.png) caption\n" + SLOT_COMMENT + "zf -->\n![a][e2]\n"
                 + SLOT_COMMENT + "zg -->\n![a][e3]\n" + SLOT_COMMENT + "zh -->\n![g](a b \"ti)tle\") cap\n"
                 + SLOT_COMMENT + "zi -->\n![g](a b \"title) cap\n"
                 + SLOT_COMMENT + "zj -->\n![a](/img/a.png)\n" + SLOT_COMMENT + "zk -->\n![a](/img/none.png)\n\n"
                 + "[t]:" + " " * 130000 + "(\n\n<!--\n[hc]: b.png\n-->\n\n> [bq]: b.png\n\n[nl]:\n  TODO\n\n"
                 + "[d1]:\n```\n[x]: b.png\n```\n\n```\n> ```\n[d2]: b.png\n```\n\n"
                 + "<pre>" + "x" * 4100 + "\n\n[d3]: b.png\n</pre>\n\n- [d4]: TODO\n\n- a\n  - b\n\n    > [d5]: b.png\n\n"
                 + "[e2]:\n<main/x.png>\n\n[e3]:\n     ```b.png\n\n"
                 + "[shot one]: b.png\n[lonely]: TODO\n[shared]: TODO\n"
                 + SLOT_COMMENT + "j -->")
    got = {}
    for slot in ("a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t",
                 "u", "v", "w", "x", "y", "z1", "z2", "z3", "z4", "z5", "z6", "z7", "z9", "za", "zb", "zc", "zd",
                 "ze", "zf", "zg", "zh", "zi", "zj", "zk"):
        ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", program, page, slot, top, "docs/slots.md", "docs"],
                             capture_output=True, timeout=30)
        got[slot] = (ran.returncode, ran.stdout.decode("utf-8", "replace").strip())
    def rep(line, markup, ref, last=None, definition=None):
        return (0, "1\nreplace " + json.dumps({"line": line, "last": last or line, "markup": markup, "ref": ref,
                                                "definition": definition}))
    _eq(got, {"a": (0, "1"), "b": (0, "1"), "c": (0, "1"), "d": (1, "0"), "e": (1, "2"), "f": (1, "0"),
              "g": (0, "filled"), "h": (0, "filled"), "i": (0, "filled"), "j": (0, "1"),
              "k": (0, "1"), "l": (0, "1"), "m": (0, "filled"), "n": (0, "1"),
              "o": rep(30, "![TODO](TODO)", "TODO"), "p": rep(32, "![a](link.png)", "link.png"), "q": (0, "filled"),
              "r": (0, "filled"), "s": rep(38, "![a](../../outside.png)", "../../outside.png"),
              "t": rep(40, "![TODO](TODO)", "TODO"), "u": rep(42, '<img\n  src="TODO"\n  alt="x">', "TODO", 44),
              "v": rep(46, "![a][lonely]{ width=3 }", "TODO", definition=[138, 138]),
              "w": rep(48, "![a][shared]", "TODO"), "x": (0, "filled"), "y": rep(53, "![a][incode]", None),
              "z1": (0, "filled"), "z2": (0, "filled"), "z3": (0, "filled"), "z4": rep(64, "![a][hc]", None),
              "z5": (0, "filled"), "z6": rep(68, "![a][nl]", "TODO", definition=[106, 107]), "z7": (0, "1"),
              "z9": rep(74, "![a][d1]", None), "za": rep(76, "![a][d2]", None), "zb": rep(78, "![a][d3]", None),
              "zc": rep(80, "![a][d4]", "TODO"), "zd": rep(82, "![a][d5]", None),
              "ze": rep(84, "![e1](a b.png)", None), "zf": rep(86, "![a][e2]", "main/x.png", definition=[131, 132]),
              "zg": rep(88, "![a][e3]", "```b.png", definition=[134, 135]), "zh": rep(90, '![g](a b "ti)tle")', None),
              "zi": rep(92, "![g]", None), "zj": (0, "filled"), "zk": rep(96, "![a](/img/none.png)", "/img/none.png")},
        "indented, tab-led, CRLF and column-0 comments match; text beside one, or none, prints 0; two of one prints 2;"
        " a resolving image opening the next line that is not blank prints filled, indented, CRLF, a blank line"
        " between, text after it, an <img> URL, a decoded reference and a reference-style image too; a placeholder,"
        " with text after it or not, a link, a path out of the top level, a three-line <img> and a reference-style"
        " placeholder, 1 and the image to replace, its definition going where nothing else uses its label; no next"
        " line, prose, a ! line not opening ![, text before an image, a label defined only in code, 1 alone; a"
        " bracketed alt, a code span in the alt, two levels of parentheses and a quoted definition, filled; a label"
        " defined in a comment, and an <img> reaching another slot's comment, 1; a next-line definition, both lines;"
        " a reference-style image with no definition the reader finds, replaced, its ref null; a listed definition kept;"
        " an unparsed inline image replaced whole, a ) in its quoted title skipped, an unclosed quote leaving ![alt];"
        " <main/x.png> and an indented fence-like line, destinations; a path from the site's root, one of its static folder")
    for path in (DW_PATH, BR_PATH):
        with open(path, encoding="utf-8") as fh:
            _eq(fh.read().count(literal), 0, "%s holds the literal nowhere" % os.path.basename(path))


def case_states_definition_pinned(tmp):
    """The rule for when a walkthrough step states a claim, with what an instruction's own effect is, has two copies,
    since walkthrough-composer reads no unit-brief.md: section 2.1's coverage field, which doc-writer and doc-reviewer
    read -- the reviewer blocks a coverage entry none of whose steps states its claim -- and the composer's Method step
    3, by which it builds that map. Each file holds the lead once, in that place; the text runs from STATES_LEAD to the
    first STATES_END after it, on one line, and holds EFFECT_LEAD, which stands nowhere else in the file; and the two
    texts are equal, byte for byte, so neither the rule nor the effects it rests on can be edited in one copy alone."""
    spans = []
    for path, start, stop in ((UB_PATH, "\n### 2.1 ", "\n## 3. "), (WC_PATH, "\n## Method\n", "\n## Output\n")):
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        name = os.path.basename(path)
        _eq(text.count(STATES_LEAD), 1, "%s holds the lead once" % name)
        at = text.index(STATES_LEAD)
        _true(text.index(start) < at < text.index(stop), "%s holds it in its place" % name)
        span = text[at:text.index(STATES_END, at) + len(STATES_END)]
        _true("\n" not in span, "%s keeps the sentence on one line" % name)
        _eq((text.count(EFFECT_LEAD), span.count(EFFECT_LEAD)), (1, 1), "%s defines the own effect once, there" % name)
        spans.append(span)
    _eq(spans[0], spans[1], "unit-brief section 2.1 and walkthrough-composer state the rule alike")


def case_visibility_marker_pinned(tmp):
    """The visibility marker is page text three programs match: backlog-run.md's section 10.2 program, which
    /docs-write runs at its Phase 9 and /docs-verify at its Phases 1 and 4, and docs-verify.md's marker program and
    frontmatter program, which /docs-verify runs from its Phase 6 to its Phase 10. visibility.md section 5 states it
    on a line of its own, once; backlog-run.md holds it as its program's Python literal, once, and docs-verify.md as
    its two programs', twice; and docs-write.md, which holds no copy of a program, holds the literal nowhere."""
    with open(VIS_PATH, encoding="utf-8") as fh:
        vis = fh.read()
    sec = vis[vis.index("\n## 5. "):vis.index("\n## 6. ")]
    _eq(sec.split("\n").count(VISIBILITY_MARKER), 1, "visibility.md section 5 states the marker on a line, once")
    with open(BR_PATH, encoding="utf-8") as fh:
        br = fh.read()
    _eq(br.count('"' + VISIBILITY_MARKER + '"'), 1, "backlog-run's section 10.2 program holds its literal, once")
    with open(DW_PATH, encoding="utf-8") as fh:
        dw = fh.read()
    _eq(dw.count('"' + VISIBILITY_MARKER + '"'), 0, "docs-write holds the marker's literal nowhere")
    with open(DV_PATH, encoding="utf-8") as fh:
        dv = fh.read()
    _eq(dv.count('"' + VISIBILITY_MARKER + '"'), 2, "docs-verify's marker and frontmatter programs hold its literal")


def case_shape_paragraph_pinned(tmp):
    """BF section 1's shape paragraph names, in its out-of-shape list, exactly the reasons this script gives."""
    with open(BF_PATH, encoding="utf-8") as fh:
        text = fh.read()
    at = text.index(BF_LEAD)
    bullet = next(ln for ln in text[at:].split("\n") if ln.startswith("- **Out of shape**"))
    words = [w for group in re.findall(r"\((`[a-z][a-z-]*`(?:, `[a-z][a-z-]*`)*)\)", bullet)
             for w in re.findall(r"`([a-z][a-z-]*)`", group)]
    _eq(sorted(words), sorted(REASONS), "the paragraph's reasons")
    # The paragraph on the comment that keeps Prettier off a key names the comment and the keys that stand without it.
    lead = "**A comment keeps Prettier off each block.**"
    _eq(text.count(lead), 1, "the comment's paragraph, once")
    para = text[text.index(lead):].split("\n", 1)[0]
    _true("`%s`" % IGNORE_LINE in para, "the paragraph gives the comment")
    named = para[:para.index(" stands directly under")]
    _eq(re.findall(r"`([a-z_]+)`", named), list(PLAIN_TOP), "the keys without it")


# ---- the comment that keeps Prettier off a walkthrough, and walk-mend ----

def _ec_files():
    """EC section 4's four whole-file examples, verbatim: the first, the captured one, the one of no step and the
    record."""
    sec = _ec_section(4)
    return [_yaml_blocks(sec[at:])[0] for at in (0, sec.index(IMAGE_LEAD), sec.index(ATTEST_LEAD),
                                                 sec.index(RECORD_LEAD))]


def _mend(top, wid="W-001", record=False):
    return _wcall("walk-mend", top, *(["--record"] if record else []), wid=wid)


def case_walk_examples_protected(tmp):
    """EC section 4's four whole-file examples, and its stamp, each hold IGNORE_LINE directly above each top-level key
    and nowhere else; each is in its shape, the record in its form too, with the comments and without."""
    files = _ec_files()
    for k, text in enumerate(files):
        _true(text.startswith(IGNORE_LINE + "\nwalkthrough:\n"), "example %d opens so" % k)
        _eq(text, _prot(_bare(text)), "example %d" % k)
        for name, data in (("with", text), ("without", _bare(text))):
            top = os.path.join(tmp, "%d-%s" % (k, name))
            if k < 3:
                _wput(top, data)
                _eq(_wcheck(top)["shape"], "ok", "example %d %s" % (k, name))
            else:
                _rput(top, data)
                _eq(_rcheck(top)["form"], WRITTEN, "the record " + name)
    stamps = [b for b in _yaml_blocks(_ec_section(4)) if _bare(b).startswith("stamp:\n")]
    _eq(stamps, [_prot(_ec_stamp())], "the stamp")


def case_walk_protection_kept(tmp):
    """Through every walk verb that writes, the walkthrough holds one IGNORE_LINE directly above each top-level key and
    none elsewhere, from walk-new on. Every verb takes one whose keys a hand has bared: walk-record, walk-retarget,
    walk-remove and walk-attest --prune write no comment into it, and walk-stamp, walk-append and walk-attest --from
    write each comment it lacks."""
    top = _repo(tmp, MINI)

    def held(what):
        text = _wget(top).decode("utf-8")
        _eq(text, _prot(_bare(text)), what)
        _eq(_wcheck(top)["shape"], "ok", what)
    steps = [{"action": "click", "target": {"label": x}, "expect": {"kind": "visible"}} for x in ("A", "B", "C")]
    code, out, err = _wnew(top, tmp, dict(CAP_SPEC, steps=steps, attestations=[_att("c")],
                                          captures=[dict(CAP, after_step=1)]), "new", wid="W-001")
    _eq((code, err), (0, ""), "walk-new")
    held("walk-new")
    one = {"steps": [dict(steps[0], target={"label": "D"})]}
    calls = (("walk-append", lambda: _wcall("walk-append", top, "--from", _json_file(tmp, one, "one.json"))),
             ("walk-attest", lambda: _attest(top, tmp, [_att("d")], "att.json")),
             ("walk-stamp", lambda: _stamp(top)), ("walk-stamp again", lambda: _stamp(top, page="docs/b.md")),
             ("walk-record", lambda: _record(top, 2, {"outcome": "differs", "observed": "o", "renamed": "E"}, tmp)),
             ("walk-record differs", lambda: _record(top, 3, {"outcome": "differs", "observed": "p"}, tmp)),
             ("walk-record gone", lambda: _record(top, 4, {"outcome": "blocked", "note": "n", "gone": True}, tmp)),
             ("walk-record --attestation", lambda: _arecord(top, 1, {"outcome": "attested", "basis": "b"}, tmp)),
             ("walk-retarget", lambda: _wcall("walk-retarget", top)),
             ("walk-remove", lambda: _wcall("walk-remove", top, "--n", "4")),
             ("walk-attest --prune", lambda: _wcall("walk-attest", top, "--prune", "--keep",
                                                    _json_file(tmp, {"keep": []}, "keep.json"))))
    for name, call in calls:
        code, out, err = call()
        _eq((code, err), (0, ""), name)
        held(name)
    writes = ("walk-append", "walk-attest", "walk-stamp", "walk-stamp again")
    code, out, err = _wnew(top, tmp, dict(CAP_SPEC, steps=steps, attestations=[_att("c")],
                                          captures=[dict(CAP, after_step=1)]), "bared", wid="W-002")
    _eq((code, err), (0, ""), "walk-new, bared")
    b2, end = "    target: { label: \"B\" }\n    expect: { kind: \"visible\" }\n", "captures:\n"
    text = _bare(_wget(top, "W-002").decode("utf-8")).replace("id: W-002", "id: W-001")
    text = text.replace(b2, b2 + "    result: { outcome: differs, observed: \"o\", renamed: \"E\" }\n").replace(
        end, "    result: { outcome: differs, observed: \"p\" }\n"
        "  - n: 4\n    action: click\n    target: { label: \"D\" }\n"
        "    result: { outcome: blocked, note: \"n\", gone: true }\n" + end)
    _eq((text.count("renamed"), text.count("gone")), (1, 1), "the bared fixture")
    for name, call in calls:
        _wput(top, text)
        code, out, err = call()
        _eq((code, err), (0, ""), name + ", bared")
        got = _wget(top).decode("utf-8")
        _eq(got, _prot(_bare(got)) if name in writes else _bare(got), name + ", bared")


SPREAD_CAPTURE = ("  - {\n      slot: \"step-1\",\n      after_step: 1,\n      shows: \"the empty order form\",\n"
                  "      image: \"docs/assets/U-002/step-1.png\",\n    }\n")
SPREAD_BASIS = ("    result:\n      {\n        outcome: attested,\n"
                "        basis: \"read the retention setting on the admin settings page, as an admin\",\n      }\n")
FOLDED_BASIS = ("    result:\n      {\n        outcome: attested,\n        basis: \"read the retention setting on the\n"
                "          admin settings page, as an admin\",\n      }\n")


def _spread_in(text, line, spread):
    """`text` less its comments, its one line that opens as `line` does put as `spread`."""
    lines = _bare(text).split("\n")
    at = [k for k, ln in enumerate(lines) if ln.startswith(line)]
    _eq(len(at), 1, "the fixture's line")
    return "\n".join(lines[:at[0]] + spread.split("\n")[:-1] + lines[at[0] + 1:])


def case_walk_mend(tmp):
    """walk-mend gives back, byte for byte and with the comments, a walkthrough Prettier 2.8.8 and 3.10.3 spread -- a
    collection over lines, one below its key, a quoted text folded under proseWrap always -- in LF and in CRLF, and
    walk-check calls each mendable; it runs no git. A walkthrough in shape it gives the comments alone, and one holding
    them it leaves as it stands. It refuses, exit 3, the file untouched, what it cannot mend, with walk-check's line and
    reason: a comment or a blank line inside a collection, a line no deeper than its item, a value below a key whose
    line holds a comment, an escaped line end, a key or an item in a value's place, a comma with no item before it, a
    key spread over lines, a `-` alone with no comma after it, a file above the cap, of which it holds a part alone, and one past MEND_WORK, or whose joined lines lack a character
    of it."""
    _, captured, no_step, _ = _ec_files()
    folded = _spread_in(no_step, "    claim: \"A conf",
                        "    claim:\n      \"A confirmation email is sent once the order\n      is placed.\"\n")
    spread = [("capture", captured, _spread_in(captured, "  - { slot", SPREAD_CAPTURE)),
              ("below", no_step, _spread_in(no_step, "    result: ", SPREAD_BASIS)),
              ("folded", no_step, _spread_in(no_step, "    result: ", FOLDED_BASIS)),
              ("claim", no_step, folded),
              ("value-below", captured.replace("the empty order form", "note: the empty, form"),
               _spread_in(captured, "  - { slot", SPREAD_CAPTURE.replace(
                   "shows: \"the empty order form\"", "shows:\n        \"note: the empty,\n        form\""))),
              ("list", captured.replace("[]", "[\"a\", \"b\"]"),
               _spread_in(captured, "preconditions:", "preconditions:\n  [\n    \"a\",\n    \"b\",\n  ]\n")),
              ("plain", captured.replace("\"customer\"", "a customer of ours"),
               _spread_in(captured, "  role:", "  role:\n    a customer\n    of ours\n"))]
    for name, want, data in spread:
        for eol in ("\n", "\r\n"):
            top = os.path.join(tmp, "%s-%d" % (name, len(eol)))
            _wput(top, data.replace("\n", eol))
            got = _wcheck(top)
            _eq((got["shape"], got["mendable"]), ("out", True), name)
            code, out, err = _mend(top)
            _eq((code, err, _obj(out), _IO["git"]), (0, "", {"changed": True}, 0), name)
            _eq(_wget(top).decode("utf-8"), want.replace("\n", eol), name)
            before = _wstat(top)
            code, out, err = _mend(top)
            _eq((code, err, _obj(out), _IO["writes"], _wstat(top)), (0, "", {"changed": False}, 0, before),
                name + ": again")
    top = os.path.join(tmp, "bared")
    _wput(top, _bare(captured))
    code, out, err = _mend(top)
    _eq((code, err, _obj(out), _wget(top)), (0, "", {"changed": True}, captured.encode("utf-8")), "in shape")
    capture = spread[0][2]
    for name, old, new in (("comment", "      after_step: 1,\n", "      # one\n      after_step: 1,\n"),
                           ("blank", "      after_step: 1,\n", "\n      after_step: 1,\n"),
                           ("spaces", "      after_step: 1,\n", "      \n      after_step: 1,\n"),
                           ("level", "    }\n", "  }\n"),
                           ("key-comment", "  role: \"customer\"\n", "  role: # who\n    customer\n"),
                           ("between", SPREAD_CAPTURE, "  - slot: step-1\n   more\n    after_step: 1\n"),
                           ("escaped", "\"the empty order form\"", "\"the empty \\\n        order form\""),
                           ("item", "    target: \"/orders/new\"\n", "    target:\n      - \"/orders/new\"\n      a\n"),
                           ("key", "      slot: \"step-1\",\n", "      slot: \"step-1\", slot: \"step-2\",\n"),
                           ("comma", "preconditions: []\n", "preconditions: [,\n  ]\n"),
                           ("comma-first", "preconditions: []\n", "preconditions: [\n    , \"a\"\n  ]\n"),
                           ("commas", "      after_step: 1,\n", "      after_step: 1,\n      ,\n"),
                           ("last-dash", "    target: \"/orders/new\"\n", "    target: {\n      label: -,\n    }\n"),
                           ("dash", "preconditions: []\n", "preconditions: [\n    -\n  ]\n"),
                           ("pair", "preconditions: []\n", "preconditions: [\n    a\n    b: c\n  ]\n"),
                           ("quoted-pair", "preconditions: []\n", "preconditions: [\n    a\n    \"b\": c\n  ]\n"),
                           ("colon", "      after_step: 1,\n", "      after_step\n      : 1,\n"),
                           ("open", "    }\n", "")):
        data = capture.replace(old, new)
        _true(data != capture, name + ": the fixture")
        top = os.path.join(tmp, "refused-" + name)
        _wput(top, data)
        got, before = _wcheck(top), _wstat(top)
        _eq((got["shape"], got["mendable"]), ("out", False), name)
        code, out, err = _mend(top)
        _eq((code, err, _obj(out)), (3, "", {"refused": "shape", "line": got["line"], "reason": got["reason"]}), name)
        _wuntouched(top, data, before, name)
    # Up to one byte above the cap a whole mendable walkthrough stands, and a capture after it: a mend of those bytes
    # alone would write the file without that capture.
    wide = capture.replace("      after_step: 1,\n", "%safter_step: 1,\n")
    wide = (wide % (" " * (WALK_CAP + 1 - len(wide % "")))).encode("utf-8")
    data = wide + b"  - { slot: \"step-2\", after_step: 1, shows: \"the order\" }\n"
    top = os.path.join(tmp, "above-the-cap")
    _wput(top, data)
    before = _wstat(top)
    _eq(_wcheck(top), {"shape": "out", "line": 0, "reason": "too-large", "mendable": False}, "above the cap")
    code, out, err = _mend(top)
    _eq((code, err, _obj(out)), (3, "", {"refused": "shape", "line": 0, "reason": "too-large"}), "above the cap")
    _wuntouched(top, data.decode("utf-8"), before, "above the cap")
    top = os.path.join(tmp, "work")
    _wput(top, capture)
    _eq(_with("MEND_WORK", 100, lambda: _wcheck(top))["mendable"], False, "past MEND_WORK")
    real = _continued
    _eq(_with("_continued", lambda text, col, nxt: text if "after_step" in nxt else real(text, col, nxt),
              lambda: _wcheck(top))["mendable"], False, "a line dropped")
    _eq(_wcheck(top)["mendable"], True, "within it, nothing dropped")
    for argv, why in ((["walk-mend", "--repo", top], WHY_USAGE), (["walk-mend", "--repo", top, "--id", ".."], WHY_ID),
                      (["walk-mend", "--repo", top, "--id", "W-001", "--n", "1"], WHY_USAGE)):
        code, out, err = _call(argv)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read" % argv)


def case_walk_mend_record(tmp):
    """walk-mend --record gives back EC section 4's record example, byte for byte, from what Prettier wrote of it:
    spread, and, under singleQuote, quoted otherwise, which leaves a narrow record in its shape and out of its form; and
    from one whose line endings differ, a comment's among them. A record whose text is no class's, or that holds a
    comment of a hand's, it refuses, record-form, untouched: a mend drops nothing a hand wrote. A record holds one
    IGNORE_LINE above a key: two are out of its form, line."""
    record = _ec_files()[3]
    note = "    result: { outcome: blocked"
    spread = _spread_in(record, note, "    result:\n      { outcome: blocked, "
                                      "note: \"that screen is not one a customer reaches\" }\n")
    quoted = _bare(record).replace("\"", "'")
    for name, data, state in (("spread", spread, ("out", None)), ("quoted", quoted, ("ok", "rewrite")),
                              ("both", spread.replace("\"", "'"), ("out", None)),
                              ("commented", _prot(quoted), ("ok", "rewrite")), ("bared", _bare(record), ("ok", None))):
        for eol in ("\n", "\r\n"):
            top = os.path.join(tmp, "%s-%d" % (name, len(eol)))
            _rput(top, data.replace("\n", eol))
            code, out, err = _rcall("walk-check", top)
            got = _obj(out)
            _eq((got["shape"], got["form"]["reason"] if "form" in got else None), state, name)
            _eq(got.get("mendable"), None if name == "bared" else True, name)
            code, out, err = _mend(top, "U-001", record=True)
            _eq((code, err, _obj(out)), (0, "", {"changed": True}), name)
            _eq(_rget(top).decode("utf-8"), record.replace("\n", eol), name)
            _eq(_rcheck(top)["form"], WRITTEN, name)
    crlf = record.replace("\n", "\r\n")
    for name, old in (("mixed-comment", IGNORE_LINE + "\r\nsteps:"), ("mixed-key", "  unit: U-001\r\n")):
        top = os.path.join(tmp, name)
        _rput(top, crlf.replace(old, old.replace("\r\n", "\n")))
        _eq(_rcheck(top)["form"]["reason"], "rewrite", name)
        code, out, err = _mend(top, "U-001", record=True)
        _eq((code, err, _obj(out), _rget(top)), (0, "", {"changed": True}, crlf.encode("utf-8")), name)
    for name, data, reason in (
            ("class", _bare(record).replace("environment: \"staging\"", "environment: null"), "class"),
            ("comment", quoted.replace("    action: click\n", "    action: click\n    # by hand\n"), "rewrite"),
            ("trailing", _bare(record).replace("  unit: U-001\n", "  unit: U-001  # by hand\n"), "rewrite"),
            ("trailing-key", _bare(record).replace("steps:\n", "steps: # by hand\n"), "rewrite"),
            ("two", record.replace("steps:\n", IGNORE_LINE + "\nsteps:\n"), "line")):
        top = os.path.join(tmp, "refused-" + name)
        _rput(top, data)
        code, out, err = _rcall("walk-check", top)
        got = _obj(out)
        _eq((got["form"]["reason"], got["mendable"]), (reason, False), name)
        before = _rstat(top)
        code, out, err = _mend(top, "U-001", record=True)
        _eq((code, err, _obj(out)), (3, "", {"refused": "record-form", "line": got["form"]["line"], "reason": reason}),
            name)
        _eq((_rget(top), _rstat(top)), (data.encode("utf-8"), before), name + ": untouched")


LISTED = "preconditions:\n  - \"catalog seeded\"\n"
LONG = "it is \"the panel\" [a, {b: c}], #1 -- titled \\ Line item details, " * 3 + "\u00e9t\u00e9"


def case_walk_mend_record_list(tmp):
    """walk-mend --record writes a record's preconditions that a hand gave as a list in brackets -- on one line, or as
    Prettier 2.8.8 and 3.10.3 spread one, under their defaults and under proseWrap always -- as the block list walk-new
    writes, every item in it, whatever its quotes: never as an empty list. It gives back a long text, observed, note or
    any other, whole. It refuses, record-form, untouched, a list holding what is no item walk-new writes, or a comment;
    and an empty list under steps:, which `steps:` alone is not; and, by shape, a list or a mapping that is no YAML, a
    comma missing in it or an item empty."""
    record = _ec_files()[3]
    _eq((record.count(LISTED), record.count(IGNORE_LINE + "\n" + LISTED)), (1, 1), "the fixture's list")
    spread = ("  [\n    \"the catalog is seeded with the demo products\",\n    \"signed in as Anna, who may place an "
              "order for her whole team and see the%sorders of the others\",\n  ]\n")
    anna = ["the catalog is seeded with the demo products",
            "signed in as Anna, who may place an order for her whole team and see the orders of the others"]
    for name, state, flow, items in (
            ("two", "ok", " [\"catalog seeded\", \"signed in as Anna\"]\n", ["catalog seeded", "signed in as Anna"]),
            ("quotes", "ok", " [ 'it''s \"so\", [a]' ,signed in as Anna#1 - x:y, \"tab\\tin \\u00e9\",-x , ]\n",
             ["it's \"so\", [a]", "signed in as Anna#1 - x:y", "tab\tin \u00e9", "-x"]),
            ("long", "ok", " ['" + LONG + "']\n", [LONG]),
            ("none", "ok", " [  ]\n", []),
            ("spread", "out", "\n" + spread % " ", anna), ("folded", "out", "\n" + spread % "\n    ", anna),
            ("opened", "out", " [\n    \"a\",\n    b\n  ]\n", ["a", "b"])):
        want = "preconditions:\n" + "".join("  - %s\n" % _dq(i) for i in items) if items else "preconditions: []\n"
        for eol in ("\n", "\r\n"):
            top = os.path.join(tmp, "%s-%d" % (name, len(eol)))
            _rput(top, _bare(record).replace(LISTED, "preconditions:" + flow).replace("\n", eol))
            code, out, err = _rcall("walk-check", top)
            got = _obj(out)
            _eq((got["shape"], got["mendable"]), (state, True), name)
            if state == "ok":
                _eq((got["form"]["line"], got["form"]["reason"]), (6, "rewrite"), name)
            code, out, err = _mend(top, "U-001", record=True)
            _eq((code, err, _obj(out)), (0, "", {"changed": True}), name)
            _eq(_rget(top).decode("utf-8"), record.replace(LISTED, want).replace("\n", eol), name)
            _eq(_rcheck(top)["form"], WRITTEN, name)
    observed, note = "\"the panel is titled Line item details\"", "\"that screen is not one a customer reaches\""
    _eq((record.count(observed), record.count(note)), (1, 1), "the fixture's texts")
    top = os.path.join(tmp, "texts")
    _rput(top, _bare(record).replace(observed, "'%s'" % LONG).replace(note, "\"\\x41%s\"" % ("z" * 1999)))
    code, out, err = _mend(top, "U-001", record=True)
    _eq((code, err, _obj(out)), (0, "", {"changed": True}), "long texts")
    _eq(_rget(top).decode("utf-8"), record.replace(observed, _dq(LONG)).replace(note, "\"A%s\"" % ("z" * 1999)),
        "long texts")
    top = os.path.join(tmp, "no-step")
    _rput(top, _bare(record).split("steps:\n")[0] + "steps: []\n")
    label = "{ label: \"Add item\" }"
    _eq(record.count(label), 1, "the fixture's target")
    refused = [("no-step", None, None, 8, "rewrite")] + [
        (name, LISTED, "preconditions: [%s]%s\n" % (flow, tail), 6, reason) for name, flow, tail, reason in (
            ("nested", "[\"a\"], \"b\"", "", "rewrite"), ("mapping", "{ a: b }, c", "", "rewrite"),
            ("pair", "signed in: as Anna", "", "rewrite"), ("quoted-pair", "\"a\": b, c", "", "rewrite"),
            ("bare-key", "\"a\", b:", "", "rewrite"), ("no-item", "\"a\", , \"b\"", "", "trailing"),
            ("no-first", ", \"a\"", "", "trailing"), ("reserved", "\"a\", @b", "", "rewrite"),
            ("block", "|a, b", "", "rewrite"), ("dash", "\"a\", -", "", "rewrite"),
            ("dash-item", "- a", "", "rewrite"), ("colon", ":a", "", "rewrite"),
            ("two-scalars", "\"a\" b", "", "trailing"), ("escape", "\"a\\qb\"", "", "rewrite"),
            ("null", "\"a\", null", "", "class"), ("number", "\"a\", 12", "", "class"),
            ("line-break", "\"a\\nb\"", "", "class"), ("too-long", "\"%s\"" % ("z" * 501), "", "class"),
            ("comment", "\"a\"", " # why", "rewrite"))] + [
        ("target-" + name, label, "{ label: %s }" % flow, 16, reason) for name, flow, reason in (
            ("mapping", "a: b", "trailing"), ("reserved", "@a", "class"), ("block", "|a", "class"), ("dash", "- a", "class"))]
    for name, old, new, line, reason in refused:
        top = os.path.join(tmp, name)
        if old is not None:
            _rput(top, _bare(record).replace(old, new))
        code, out, err = _rcall("walk-check", top)
        got, shape = _obj(out), reason == "trailing"  # no YAML: out of the shape itself (E9-6)
        _eq((got["shape"], got.get("form"), got.get("line"), got.get("reason"), got["mendable"]),
            ("out", None, line, reason, False) if shape else
            ("ok", {"state": "out", "line": line, "reason": reason}, None, None, False), name)
        data, before = _rget(top), _rstat(top)
        code, out, err = _mend(top, "U-001", record=True)
        _eq((code, err, _obj(out)), (3, "", {"refused": "shape" if shape else "record-form", "line": line,
                                             "reason": reason}), name)
        _eq((_rget(top), _rstat(top)), (data, before), name + ": untouched")


def case_walk_mend_compares_values(tmp):
    """walk-mend --record holds each key and each value it would write to those it read, by a reading of the lines that
    is not the form's: with a writer, or a reader of the form, that cuts, drops, swaps or adds a text, the record is
    not mendable, and the mend refuses it, untouched. With each as it is, it is mendable."""
    record = _bare(_ec_files()[3]).replace(LISTED, "preconditions: [\"a\", \"b\"]\n").replace("\"", "'").replace(
        "the panel is titled Line item details", LONG.replace("'", "''"))
    top = os.path.join(tmp, "top")
    _rput(top, record)
    result, items, flow, dq = _result_line, _flow_items, _flow_map, _dq

    def answered(key, text):
        return lambda col, answer, eol: result(col, dict(answer, **({key: text} if key in answer else {})), eol)
    for name, fault, by in (("cut", "_dq", lambda text: dq(text[:60])),
                            ("case", "_dq", lambda text: dq(text.replace("Anna", "Bob").replace("customer", "admin"))),
                            ("observed", "_result_line", answered("observed", "seen")),
                            ("note", "_result_line", answered("note", "none")),
                            ("item", "_flow_items", lambda text: items(text)[:-1]),
                            ("items", "_flow_items", lambda text: []),
                            ("order", "_flow_items", lambda text: items(text)[::-1]),
                            ("key", "_flow_map", lambda obj: flow({k: v for k, v in obj.items() if k != "text"})),
                            ("added", "_flow_map", lambda obj: flow(dict(obj, more="x")))):
        before = _rstat(top)
        code, out, err = _with(fault, by, lambda: _rcall("walk-check", top))
        _eq((code, err, _obj(out)["mendable"]), (0, "", False), name)
        code, out, err = _with(fault, by, lambda: _mend(top, "U-001", record=True))
        _eq((code, err, _obj(out)["refused"]), (3, "", "record-form"), name)
        _eq((_rget(top), _rstat(top)), (record.encode("utf-8"), before), name + ": untouched")
    code, out, err = _rcall("walk-check", top)
    _eq((code, err, _obj(out)["mendable"]), (0, "", True), "as it is")
    # The reading itself: one answer for two layouts of the same values, and two for any other pair.
    for name, one, other, same in (
            ("a list", "k: [\"a\", 'b' , c, ]", "k:\n  - a\n  - \"b\"\n  - 'c'", True),
            ("a mapping", "- n: 1\n  t: {\"x\": 'a',y: \"\\u0062\" , }", "  - n: 1\n    t: { x: \"a\", y: b }", True),
            ("the comment and a CR", IGNORE_LINE + "\r\nk: a\r\n", "k: a", True),
            ("an item", "k: [a, b]", "k:\n  - a", False), ("the order", "k: [a, b]", "k: [b, a]", False),
            ("a pair", "k: [a: b]", "k: [a, b]", False), ("a key's colon", "k:\n  a: b", "k:\n  - a\n  - b", False),
            ("a list in one", "k: [[a], b]", "k: [a, b]", False), ("an empty list", "k: []", "k:", False),
            ("an empty mapping", "k: {}", "k: []", False), ("a number", "k: 12", "k: \"12\"", False),
            ("null", "k: [~]", "k: ['~']", False), ("a comment's line", "# mine\nk: a", "k: a", False),
            ("a comment after a value", "k: a # mine", "k: a", False), ("an opening line", "---\nk: a", "k: a", False),
            ("the comment, indented", "k: a\n  " + IGNORE_LINE, "k: a", False)):
        _eq(_words(one.split("\n")) == _words(other.split("\n")), same, "_words: " + name)


def case_walk_mend_stops_pinned(tmp):
    """Each stop on a walkthrough's shape, or a record's, gives a person walk-mend's call, whole and between a colon and
    a dash, so that no comma or period is copied with it, where walk-check's answer is mendable: /docs-verify's,
    /docs-write's, and /docs-capture's two, a discard's and a record's. backlog-run section 2, which the three commands
    read whole, says once how an apostrophe in a value of such a call is written."""
    call = ": python3 '${CLAUDE_PLUGIN_ROOT}/scripts/backlog-lines.py' walk-mend --repo '<top>' --id '<%s>'%s \u2014 "
    with open(BR_PATH, encoding="utf-8") as fh:
        br = fh.read()
    rule = [s for s in br[br.index("\n## 2. "):br.index("\n## 3. ")].split(". ") if "`walk-mend`" in s]
    _eq((len(rule), "a stop prints for a person to run" in "".join(rule), br.count("`walk-mend`")), (1, True, 1),
        "backlog-run section 2's sentence, once")
    _true("each `'` it holds written `'\\''`" in rule[0], "it gives the form")
    for path, calls in ((DV_PATH, [("wid", "")]), (DW_PATH, [("walkthrough id", "")]),
                        (DC_PATH, [("id", ""), ("id", " --record")])):
        with open(path, encoding="utf-8") as fh:
            lines = [ln for ln in fh.read().split("\n") if "walk-mend" in ln]
        _eq(len(lines), len(calls), path)
        for args in calls:
            held = [ln for ln in lines if call % args in ln]
            _eq(len(held), 1, "%s: %r" % (path, args))
            _true("`mendable` is `true`" in held[0], "%s: %r turns on mendable" % (path, args))


# ---- the record ----

RECORD_LEAD = "**The record.**"
WRITTEN = {"state": "written", "line": None, "reason": None}
REC_SPEC = {"unit": "U-001", "role": "customer", "environment": "staging", "preconditions": ["catalog seeded"],
            "steps": [{"action": "navigate", "target": "/orders/new",
                       "expect": {"kind": "heading", "text": "New order"}}]}
REC_HEAD = ("walkthrough:\n"
            "  id: U-001\n"
            "  unit: U-001\n"
            "  role: \"customer\"\n"
            "  environment: \"staging\"\n"
            "preconditions:\n"
            "  - \"catalog seeded\"\n"
            "steps:\n")
REC_STEP2 = {"action": "click", "target": {"label": "Add item"}, "expect": {"kind": "visible", "label": "Item details"}}


def _ec_record():
    """EC section 4's record example, the section's first ```yaml block after *The record*'s lead, less its comments."""
    sec = _ec_section(4)
    return _bare(_yaml_blocks(sec[sec.index(RECORD_LEAD):])[0])


def _rdir(top):
    return os.path.join(top, BACKLOG_DIR, RECORD_DIR)


def _rpath(top, wid="U-001"):
    return os.path.join(_rdir(top), wid + ".yml")


def _rput(top, data, wid="U-001"):
    os.makedirs(_rdir(top), exist_ok=True)
    with open(_rpath(top, wid), "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def _rget(top, wid="U-001"):
    with open(_rpath(top, wid), "rb") as fh:
        return fh.read()


def _rstat(top, wid="U-001"):
    st = os.stat(_rpath(top, wid))
    return st.st_ino, st.st_mtime_ns


def _rcall(verb, top, *args, wid="U-001"):
    return _call([verb, "--repo", top, "--id", wid, "--record", *args])


def _rcheck(top, *args, wid="U-001"):
    code, out, err = _rcall("walk-check", top, *args, wid=wid)
    _eq((code, err), (0, ""), "walk-check --record's exit and stderr")
    got = _obj(out)
    if got["shape"] == "ok":  # mendable stands beside a form out, and nowhere else
        _eq("mendable" in got, got["form"]["state"] == "out", "mendable")
        got.pop("mendable", None)  # case_walk_mend_record tests its value
    return got


def _rok(steps, confirmed=(), differs=(), blocked=(), form=None):
    """walk-check --record's object for U-001's record in its shape: today's, less the six keys of a step's retarget
    and removal and the four of the attestations, and form."""
    got = dict(_wok(steps, confirmed, differs, blocked, wid="U-001"), form=form or WRITTEN)
    for key in ("renamed", "renamed_no_name", "renamed_untargetable", "gone", "retargetable", "gone_kept",
                "attestations", "attestation_outcomes", "attested_no_basis", "attestation_differs_no_observed"):
        del got[key]
    return got


def _rnew(top, tmp, spec, answer, name="new"):
    return _rcall("walk-new", top, "--from", _json_file(tmp, spec, name + "-from.json"),
                  "--answer", _json_file(tmp, answer, name + "-answer.json"))


def _rappend(top, tmp, step, answer, *more, name="append"):
    return _rcall("walk-append", top, "--from", _json_file(tmp, {"steps": [step]}, name + "-from.json"),
                  "--answer", _json_file(tmp, answer, name + "-answer.json"), *more)


def case_record_new_written(tmp):
    """walk-new --record writes the record, records made where absent, from --from's one step and --answer's result in
    one write: the walkthrough: block, the preconditions, step 1 and its result line, nothing else made; walk-check
    --record reads it in shape and in form, step 1 confirmed."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    code, out, err = _rnew(top, tmp, REC_SPEC, {"outcome": "confirmed"})
    _eq((code, err, _obj(out)), (0, "", {"created": True, "steps": [1]}))
    _eq(_rget(top).decode("utf-8"), _prot(
        "walkthrough:\n"
        "  id: U-001\n"
        "  unit: U-001\n"
        "  role: \"customer\"\n"
        "  environment: \"staging\"\n"
        "preconditions:\n"
        "  - \"catalog seeded\"\n"
        "steps:\n"
        "  - n: 1\n"
        "    action: navigate\n"
        "    target: \"/orders/new\"\n"
        "    expect: { kind: \"heading\", text: \"New order\" }\n"
        "    result: { outcome: confirmed }\n"), "the record")
    _eq(sorted(os.listdir(_rdir(top))), ["U-001.yml"], "no file left beside it")
    _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), "no walkthroughs made")
    _eq(_rcheck(top), _rok([1], confirmed=[1]))


def case_record_append_differs_escaped(tmp):
    """walk-append --record writes step 2 and its differs result in one write, the observed text on one line with
    \\", \\\\ and \\u202E escaped and nothing raw; the record stays in form."""
    top = os.path.join(tmp, "top")
    _rput(top, REC_HEAD + "  - n: 1\n    action: navigate\n    target: \"/orders/new\"\n"
          "    expect: { kind: \"heading\", text: \"New order\" }\n    result: { outcome: confirmed }\n")
    before = _rget(top).decode("utf-8")
    code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "differs", "observed": "a \"b\" \\ c \u202e"})
    _eq((code, err, _obj(out)), (0, "", {"appended": [2]}))
    line = "    result: { outcome: differs, observed: \"a \\\"b\\\" \\\\ c \\u202E\" }\n"
    _eq(_rget(top).decode("utf-8"), _prot(before) + "  - n: 2\n    action: click\n    target: { label: \"Add item\" }\n"
        "    expect: { kind: \"visible\", label: \"Item details\" }\n" + line, "step 2 and its result")
    _true("\u202e" not in _rget(top).decode("utf-8"), "nothing raw")
    _eq(_rcheck(top), _rok([1, 2], confirmed=[1], differs=[2]))


def case_record_not_done_digest(tmp):
    """A step answered not done is written in the digest form, by walk-new --record and by walk-append --record alike:
    its action, the digest of its normalised action and target as its target, no expect, and its result; none of
    its skeleton text -- the target's label and value, the expect -- is in the file."""
    step = {"action": "click", "target": {"label": "  Add\u00a0  ITEM ", "value": "x"},
            "expect": {"kind": "visible", "label": "Item"}}
    blocked = {"outcome": "blocked", "note": "not mine"}
    lines = ("    action: click\n"
             "    target: \"sha256:ab5008a6aff32ec7f0bc5d5ad148fe6be30d12e133e2d2901f111e4e091a0966\"\n"
             "    result: { outcome: blocked, note: \"not mine\" }\n")
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    code, out, err = _rnew(top, tmp, dict(REC_SPEC, steps=[step]), blocked)
    _eq((code, err, _obj(out)), (0, "", {"created": True, "steps": [1]}), "walk-new")
    _eq(_rget(top).decode("utf-8"), _prot(REC_HEAD) + "  - n: 1\n" + lines, "walk-new: the digest form")
    code, out, err = _rappend(top, tmp, step, blocked)
    _eq((code, err, _obj(out)), (0, "", {"appended": [2]}), "walk-append")
    _eq(_rget(top).decode("utf-8"), _prot(REC_HEAD) + "  - n: 1\n" + lines + "  - n: 2\n" + lines,
        "walk-append")
    data = _rget(top)
    _true(b"ITEM" not in data and b"Item" not in data and b"expect" not in data, "no skeleton text")
    _eq(_rcheck(top), _rok([1, 2], blocked=[1, 2]))


DIGEST_VECTORS = (  # the plan's seven, each checked with sha256sum at plan time
    ("click", {"value": "x", "label": "  Add\u00a0  ITEM "}, "[\"click\",{\"label\":\"add item\"}]",
     "ab5008a6aff32ec7f0bc5d5ad148fe6be30d12e133e2d2901f111e4e091a0966"),
    ("navigate", "/Orders/New", "[\"navigate\",\"/orders/new\"]",
     "9c58b25488d2d62f6e1f00e17c567922971fdcd17f595a18ff280ac00dc85164"),
    ("type", {"label": "Stra\u00dfe", "value": "Main St"}, "[\"type\",{\"label\":\"strasse\"}]",
     "865bbf925944f61dfdec8cb73da035d5ccba5f6384c7699bbfd2fb1c90552e33"),
    ("click", {"label": "\ufb01le"}, "[\"click\",{\"label\":\"file\"}]",
     "dc24458f99e8ea24ab7ed2bb8b526e2281bec702693c1887ba0cfc71388d79f3"),
    ("navigate", "/admin/orders", "[\"navigate\",\"/admin/orders\"]",
     "84e4ae5afe9566c4b1d430d1602099807d9d88a746b36f435103de28e64bfb10"),
    ("select", {"role": "Combo Box", "label": "Gr\u00f6\u00dfe\u00a0 \u00c4ndern", "value": "L"},
     "[\"select\",{\"label\":\"gr\u00f6sse \u00e4ndern\",\"role\":\"combo box\"}]",
     "2e4fff3a3841e8fddd644cb24bfa9b850765ebc24f98f27f0b6ffa9fdbff9d03"),
    ("click", {"label": "\u01f0"}, "[\"click\",{\"label\":\"\u01f0\"}]",
     "43c37b45de0056a8f84bb8a8fe1694c1272b1f7ddd649ae1f7e9a9948ae58efb"))


def case_record_digest_vectors(tmp):
    """The normalisation's seven vectors: the bytes hashed, and the digest. Vector 6 pins ensure_ascii=False, UTF-8,
    the key sort, two keys and a no-break space; vector 7 the second NFKC pass."""
    for k, (action, target, hashed, hexd) in enumerate(DIGEST_VECTORS, 1):
        _eq(_norm_key(action, target), hashed.encode("utf-8"), "vector %d: the bytes" % k)
        _eq(_digest(action, target), "sha256:" + hexd, "vector %d: the digest" % k)
        _true(DIGEST_RE.fullmatch(_digest(action, target)) is not None, "vector %d: the digest class" % k)


def case_record_answer_rules(tmp):
    """Under --record, walk-new and walk-append each refuse, exit 2, nothing written: no --answer; --from holding two
    steps; an answer outside walk-record's class (differs with no observed); a step whose string target is in the
    digest class, which is the digest form's alone (m14). walk-new --record also refuses a --from whose unit is not
    --id, WHY_RECORD_UNIT, nothing made -- after the answer's class: with both wrong, WHY_ANSWER."""
    digest_step = dict(REC_SPEC["steps"][0], target="sha256:" + "0" * 64)
    one = REC_SPEC["steps"][0]
    rec = REC_HEAD + ("  - n: 1\n    action: navigate\n    target: \"/orders/new\"\n"
                      "    expect: { kind: \"heading\", text: \"New order\" }\n    result: { outcome: confirmed }\n")
    for name, steps, answer, why in (("no-answer", [one], None, WHY_USAGE),
                                     ("two-steps", [one, REC_STEP2], {"outcome": "confirmed"}, WHY_STEPS_FILE),
                                     ("no-observed", [one], {"outcome": "differs"}, WHY_ANSWER),
                                     ("digest-target", [digest_step], {"outcome": "confirmed"}, WHY_STEPS_FILE)):
        more = [] if answer is None else ["--answer", _json_file(tmp, answer, name + "-a.json")]
        top = os.path.join(tmp, name + "-new")
        os.makedirs(os.path.join(top, BACKLOG_DIR))
        code, out, err = _rcall("walk-new", top, "--from", _json_file(tmp, dict(REC_SPEC, steps=steps),
                                                                      name + "-new.json"), *more)
        _refused(code, out, err, why)
        _eq(_IO["writes"], 0, name + ": walk-new wrote nothing")
        _true(not os.path.lexists(_rdir(top)), name + ": walk-new made nothing")
        top = os.path.join(tmp, name + "-append")
        _rput(top, rec)
        before = _rstat(top)
        code, out, err = _rcall("walk-append", top, "--from", _json_file(tmp, {"steps": steps}, name + "-app.json"),
                                *more)
        _refused(code, out, err, why)
        _eq((_rget(top), _rstat(top), _IO["writes"]), (rec.encode("utf-8"), before, 0), name + ": walk-append")
    for wid, unit in (("U-001", "U-002"), ("U-002", "U-001")):  # a record's unit is the id that names it
        top = os.path.join(tmp, "unit-" + wid)
        os.makedirs(os.path.join(top, BACKLOG_DIR))
        code, out, err = _rcall("walk-new", top, "--from", _json_file(tmp, dict(REC_SPEC, unit=unit), wid + ".json"),
                                "--answer", _json_file(tmp, {"outcome": "confirmed"}, wid + "-a.json"), wid=wid)
        _refused(code, out, err, WHY_RECORD_UNIT)
        _eq(_IO["writes"], 0, wid + ": nothing written")
        _true(not os.path.lexists(_rdir(top)), wid + ": nothing made")
    code, out, err = _rcall("walk-new", top, "--from", _json_file(tmp, dict(REC_SPEC, unit="U-001"), "both.json"),
                            "--answer", _json_file(tmp, {"outcome": "differs"}, "both-a.json"), wid="U-002")
    _refused(code, out, err, WHY_ANSWER)  # the answer's class is tested before the unit


def case_record_shape_refuses_captures_stamp(tmp):
    """A record's shape is a walkthrough's less three keys: a captures:, a stamp: or an attestations: is out of it,
    top-key, at its line -- though the same file is a walkthrough in shape -- and walk-append --record refuses it,
    shape, untouched."""
    stamp = "stamp:\n  page: docs/a.md\n  blob: %s\n  at: \"%s\"\n" % (OID_A, AT_1)
    attestations = "attestations:\n  - n: 1\n    claim: \"c\"\n    line: 4\n    class: rationale\n    why: \"w\"\n"
    for name, extra in (("captures", "captures: []\n"), ("stamp", stamp), ("attestations", attestations),
                        ("no-entry", "attestations: []\n")):
        data = _ec_record() + extra
        top = os.path.join(tmp, name)
        _rput(top, data)
        out_of = {"shape": "out", "line": _line_of(data, extra.split("\n")[0]), "reason": "top-key",
                  "mendable": False}
        _eq(_rcheck(top), out_of, name)
        code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "confirmed"})
        _eq((code, err, _obj(out)), (3, "", {"refused": "shape", "line": out_of["line"], "reason": "top-key"}),
            name + ": walk-append")
        _eq(_rget(top), data.encode("utf-8"), name + ": untouched")
        _wput(top, data, "U-001")
        _eq(_wcheck(top, "U-001")["shape"], "ok", name + ": a walkthrough in shape")


def case_record_form_reasons(tmp):
    """Hand-edited records, each in a record's shape, at least one for every kind of line the form holds -- the
    walkthrough: line, id, role, the preconditions, a precondition, steps:, a step's opener, action, target, expect
    and result, a line after the last step, the last line's ending -- and for each half of each reason: walk-check
    --record prints the form out, at the first line out of it, with its reason; walk-append --record refuses it, exit
    3, record-form, the line and the reason, the file untouched. A line given as a number is that line."""
    rec = _ec_record()
    head, tail = rec.split("steps:\n", 1)
    target1 = "    target: \"/orders/new\""
    long_target = "    target: \"/" + "x" * 500 + "\""
    digest_target = "    target: \"sha256:" + "0" * 64 + "\""
    expect1 = "    expect: { kind: \"heading\", text: \"New order\" }"
    digest3 = "\"sha256:84e4ae5afe9566c4b1d430d1602099807d9d88a746b36f435103de28e64bfb10\""
    observed2 = "observed: \"the panel is titled Line item details\""
    target2 = "    target: { label: \"Add item\" }"
    many = REC_HEAD + "".join("  - n: %d\n    action: wait\n    target: \"s\"\n    expect: { kind: \"visible\" }\n"
                              "    result: { outcome: confirmed }\n" % k for k in range(1, STEPS_CAP + 2))
    for name, data, at, reason in (
            ("walkthrough-comment", rec.replace("walkthrough:\n", "walkthrough: # c\n", 1), 1, "rewrite"),
            ("id-null", rec.replace("  id: U-001\n", "  id: null\n"), 2, "class"),
            ("role-plain", rec.replace("  role: \"customer\"", "  role: customer"), 4, "rewrite"),
            ("role-block", rec.replace("  role: \"customer\"\n", "  role:\n    name: customer\n"), 4, "class"),
            ("preconditions-flow", rec.replace("preconditions:\n  - \"catalog seeded\"\n", "preconditions: [\"a\"]\n"),
             6, "rewrite"),
            ("precondition-plain", rec.replace("  - \"catalog seeded\"", "  - catalog seeded"), 7, "rewrite"),
            ("steps-comment", rec.replace("steps:\n", "steps: # x\n"), 8, "rewrite"),
            ("action-quoted", rec.replace("    action: navigate\n" + target1, "    action: \"navigate\"\n" + target1),
             10, "rewrite"),
            ("target-null", rec.replace(target1, "    target: null"), 11, "class"),
            ("expect-spacing", rec.replace(expect1, "    expect: {kind: \"heading\", text: \"New order\"}"), 12,
             "rewrite"),
            ("expect-no-kind", rec.replace(expect1, "    expect: { text: \"New order\" }"), 12, "class"),
            ("expect-key-class", rec.replace(expect1, "    expect: { kind: \"heading\", Text: \"New order\" }"), 12,
             "class"),
            ("no-expect", rec.replace(expect1 + "\n", ""), 12, "digest"),
            ("result-spacing", rec.replace("    result: { outcome: confirmed }", "    result: {outcome: confirmed}"),
             13, "rewrite"),
            ("quoted-key", rec.replace(target2, "    target: { \"label\": \"Add item\" }"), 16, "rewrite"),
            ("target-block", rec.replace(target2 + "\n", "    target:\n      label: \"Add item\"\n"), 16, "rewrite"),
            ("observed-blank", rec.replace(observed2, "observed: \"  \""), 18, "class"),
            ("blocked-text-target", rec.replace(digest3, "\"/admin/orders\""), 21, "digest"),
            ("undefined-escape", rec.replace(digest3, digest3[:-1] + "\\q\""), 21, "rewrite"),
            ("no-final-ending", rec[:-1], 22, "rewrite"),
            ("comment-after", rec + "# x\n", 23, "line"),
            ("blank-after", rec + "\n", 23, "line"),
            ("201-steps", many, _line_of(many, "  - n: %d" % (STEPS_CAP + 1)), "number"),
            ("six-spaces", head + "steps:\n" + "".join("  " + ln + "\n" for ln in tail.split("\n")[:-1]),
             "    - n: 1", "rewrite"),
            ("comment", rec.replace(target1 + "\n", "    # by hand\n" + target1 + "\n"), "    # by hand", "line"),
            ("raw-bidi", rec.replace("/orders/new", "/orders/\u202enew"), "    target: \"/orders/\u202enew\"",
             "rewrite"),
            ("block-result", rec.replace("    result: { outcome: confirmed }\n",
                                         "    result:\n      outcome: confirmed\n"), "    result:", "result"),
            ("no-result", rec.replace("    result: { outcome: confirmed }\n", ""), "  - n: 1", "result"),
            ("blocked-expect", rec.replace("    result: { outcome: blocked", "    expect: { kind: \"visible\" }\n"
                                           "    result: { outcome: blocked"), "    expect: { kind: \"visible\" }",
             "digest"),
            ("numbers", rec[:rec.index("  - n: 2\n")] + rec[rec.index("  - n: 3\n"):], "  - n: 3", "number"),
            ("long-target", rec.replace(target1, long_target), long_target, "class"),
            ("digest-confirmed", rec.replace(target1, digest_target), digest_target, "class")):
        top = os.path.join(tmp, name)
        _rput(top, data)
        got = _rcheck(top)
        line = at if isinstance(at, int) else _line_of(data, at)
        _eq((got["shape"], got["form"]), ("ok", {"state": "out", "line": line, "reason": reason}), name)
        before = _rstat(top)
        code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "confirmed"}, name=name)
        _eq((code, err, _obj(out)), (3, "", {"refused": "record-form", "line": line, "reason": reason}), name)
        _eq((_rget(top), _rstat(top), _IO["writes"]), (data.encode("utf-8"), before, 0), name + ": untouched")


def case_record_roles(tmp):
    """walk-check --record --roles prints whether the record's role is one of the roles, whole, as text, and never
    the role; a roles file outside its class -- no list, none, 65, one above 500 characters or on two lines, no
    string -- is exit 2; a record out of form prints no role_in_roles."""
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    roles = _json_file(tmp, ["customer", "admin"], "roles.json")
    _eq(_rcheck(top, "--roles", roles)["role_in_roles"], True, "customer")
    _rput(top, _ec_record().replace("  role: \"customer\"", "  role: \"Customer\""))
    code, out, err = _rcall("walk-check", top, "--roles", roles)
    _eq((code, err, _obj(out)["role_in_roles"]), (0, "", False), "Customer")
    _true("ustomer" not in out, "the role is never printed")
    for k, bad in enumerate(("customer", [], ["a"] * 65, ["x" * 501], ["a\nb"], [1], {"roles": ["a"]})):
        code, out, err = _rcall("walk-check", top, "--roles", _json_file(tmp, bad, "bad-%d.json" % k))
        _refused(code, out, err, WHY_ROLES)
    _eq(_rcheck(top, "--roles", _json_file(tmp, ["a"] * 64, "max.json"))["role_in_roles"], False, "64 roles")
    _rput(top, _ec_record().replace("  unit: U-001\n", "  unit: U-001  # by hand\n"))
    got = _rcheck(top, "--roles", roles)
    _eq((got["form"]["state"], "role_in_roles" in got), ("out", False), "out of form")


def case_record_covers(tmp):
    """walk-check --record --covers holds each coverage entry to the one differs step whose result: line it names:
    every value of each step it names, kind aside, standing in that step's own target and expect values or its
    observed text; and names each differs step no entry names. It prints none of the record's text."""
    rec = _ec_record()
    top = os.path.join(tmp, "top")
    _rput(top, rec)
    line2 = _line_of(rec, "    result: { outcome: differs, observed: \"the panel is titled Line item details\" }")
    line1 = _line_of(rec, "    result: { outcome: confirmed }")
    ok_step = {"action": "click", "target": {"label": "Line item details"}, "expect": {"kind": "visible"}}
    new_step = {"action": "click", "target": {"label": "Line item details"},
                "expect": {"kind": "heading", "text": "New order"}}
    ok = {"state": "ok", "entries": [], "differs_without_entry": []}
    for name, cover, want in (
            ("ok", {"steps": [ok_step], "coverage": [{"line": line2, "steps": [1]}]}, ok),
            ("another-steps-value", {"steps": [new_step], "coverage": [{"line": line2, "steps": [1]}]},
             {"state": "fail", "entries": [1], "differs_without_entry": []}),
            ("confirmed-line", {"steps": [ok_step], "coverage": [{"line": line1, "steps": [1]}]},
             {"state": "fail", "entries": [1], "differs_without_entry": [2]}),
            ("no-entry", {"steps": [ok_step], "coverage": []},
             {"state": "fail", "entries": [], "differs_without_entry": [2]}),
            ("no-such-step", {"steps": [ok_step], "coverage": [{"line": line2, "steps": [2]}]},
             {"state": "fail", "entries": [1], "differs_without_entry": []}),
            ("uncoverable", {"steps": [], "coverage": [{"line": line2, "uncoverable": "no verb says it"}]}, ok),
            ("uncoverable-confirmed-line", {"steps": [ok_step], "coverage": [{"line": line1, "uncoverable": "x"},
                                                                           {"line": line2, "steps": [1]}]},
             {"state": "fail", "entries": [1], "differs_without_entry": []})):
        code, out, err = _rcall("walk-check", top, "--covers", _json_file(tmp, cover, name + ".json"))
        _eq((code, err), (0, ""), name)
        _eq(_obj(out)["covers"], want, name)
        _true("Line item" not in out and "New order" not in out, name + ": no text printed")
    # The work cap: one differs step whose target holds 140 values of 500 characters, about 70,000 characters
    # joined; a composed step of 900 values is under 64 MiB and compared, one of 1,000 is over and refused, exit 2,
    # before any comparing, so quickly. The cap holds the pairs' running total, not each pair's: one composed step of
    # 600 values is under it, two of 600 against the same recorded step are over it together.
    big = REC_HEAD + ("  - n: 1\n    action: click\n    target: { " + ", ".join("k%d: \"%s\"" % (i, "x" * 500)
                                                                         for i in range(140))
                      + " }\n    expect: { kind: \"v\" }\n    result: { outcome: differs, observed: \"y\" }\n")
    top = os.path.join(tmp, "cost")
    _rput(top, big)
    for values, count, want in ((900, 1, 0), (1000, 1, 2), (600, 1, 0), (600, 2, 2)):
        name = "%d steps of %d values" % (count, values)
        step = {"action": "click", "target": {"k%d" % i: "x" for i in range(values)}, "expect": {"kind": "v"}}
        cover = {"steps": [step] * count,
                 "coverage": [{"line": _line_of(big, "    result: { outcome: differs, observed: \"y\" }"),
                               "steps": list(range(1, count + 1))}]}
        started = time.monotonic()
        code, out, err = _rcall("walk-check", top, "--covers",
                                _json_file(tmp, cover, "cost-%d-%d.json" % (count, values)))
        _true(time.monotonic() - started < 10, name + ": answered within 10 seconds")
        if want:
            _refused(code, out, err, WHY_COVERS_COST)
        else:
            _eq((code, err, _obj(out)["covers"]), (0, "", ok), name + ": under the cap")
    for k, bad in enumerate(({"steps": [], "coverage": [{"line": 0, "steps": [1]}]},
                             {"steps": [], "coverage": [{"line": line2, "steps": []}]},
                             {"steps": [], "coverage": [{"line": True, "steps": [1]}]},
                             {"steps": [], "coverage": [{"line": line2}]},
                             {"steps": [dict(ok_step, action="hover")], "coverage": []}, {"steps": []})):
        code, out, err = _rcall("walk-check", top, "--covers", _json_file(tmp, bad, "bad-%d.json" % k))
        _refused(code, out, err, WHY_COVERS)


def case_record_after_drops(tmp):
    """walk-append --record --after <n> writes the new step after recorded step <n>, numbered <n> + 1, dropping every
    step after <n>, and prints them; --after the last drops none; --after a step the record lacks is refused, exit 3,
    step-absent, untouched."""
    def step(k):
        return ("  - n: %d\n    action: wait\n    target: \"s%d\"\n    expect: { kind: \"visible\" }\n"
                "    result: { outcome: confirmed }\n" % (k, k))
    save = {"action": "click", "target": {"label": "Save"}, "expect": {"kind": "visible"}}
    new3 = ("  - n: 3\n    action: click\n    target: { label: \"Save\" }\n    expect: { kind: \"visible\" }\n"
            "    result: { outcome: confirmed }\n")
    top = os.path.join(tmp, "top")
    data = REC_HEAD + step(1) + step(2) + step(3) + step(4)
    _rput(top, data)
    _eq(_rcheck(top)["form"], WRITTEN, "four steps in form")
    code, out, err = _rappend(top, tmp, save, {"outcome": "confirmed"}, "--after", "9")
    _eq((code, err, _obj(out)), (3, "", {"refused": "step-absent", "line": None, "reason": None}), "--after 9")
    _eq(_rget(top), data.encode("utf-8"), "--after 9: untouched")
    code, out, err = _rappend(top, tmp, save, {"outcome": "confirmed"}, "--after", "2")
    _eq((code, err, _obj(out)), (0, "", {"appended": [3], "dropped": [3, 4]}), "--after 2")
    _eq(_rget(top).decode("utf-8"), _prot(REC_HEAD) + step(1) + step(2) + new3, "steps 1 to 3")
    _eq(_rcheck(top), _rok([1, 2, 3], confirmed=[1, 2, 3]))
    code, out, err = _rappend(top, tmp, save, {"outcome": "confirmed"}, "--after", "3")
    _eq((code, err, _obj(out)), (0, "", {"appended": [4], "dropped": []}), "--after the last")


def case_record_crlf_in_form(tmp):
    """A record checked out with CRLF line endings under core.autocrlf is in shape and in form, the form taking the
    file's line ending; walk-append --record writes CRLF lines into it; one line ending LF in a CRLF file is out of
    form, rewrite."""
    rec = _ec_record()
    top = _repo(tmp, MINI)
    _rput(top, rec)
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "record")
    os.remove(_rpath(top))
    _fx(top, "-c", "core.autocrlf=true", "checkout", "--", ".dev-workflows/records/U-001.yml")
    _eq(_rget(top), rec.replace("\n", "\r\n").encode("utf-8"), "checked out with CRLF")
    _eq(_rcheck(top), _rok([1, 2, 3], confirmed=[1], differs=[2], blocked=[3]))
    code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "confirmed"})
    _eq((code, err, _obj(out)), (0, "", {"appended": [4]}))
    added = ("  - n: 4\n    action: click\n    target: { label: \"Add item\" }\n"
             "    expect: { kind: \"visible\", label: \"Item details\" }\n    result: { outcome: confirmed }\n")
    _eq(_rget(top), _prot(rec + added).replace("\n", "\r\n").encode("utf-8"), "CRLF lines written")
    mixed = rec.replace("\n", "\r\n").replace("  unit: U-001\r\n", "  unit: U-001\n")
    _rput(top, mixed)
    _eq(_rcheck(top)["form"], {"state": "out", "line": 3, "reason": "rewrite"}, "one LF line")


def case_record_symlink_refused(tmp):
    """A symbolic link at records, or at the record, is refused, never followed: exit 2, nothing read or written,
    the link's target untouched."""
    elsewhere = os.path.join(tmp, "elsewhere")
    _rput(elsewhere, _ec_record())
    answer = _json_file(tmp, {"outcome": "confirmed"}, "answer.json")
    steps = _json_file(tmp, {"steps": [REC_STEP2]}, "steps.json")
    new = _json_file(tmp, REC_SPEC, "new.json")
    for name, why in (("file", WHY_RECORD_FILE), ("dir", WHY_RECORD_DIR)):
        top = os.path.join(tmp, name)
        os.makedirs(_rdir(top))
        if name == "file":
            os.symlink(_rpath(elsewhere), _rpath(top))
        else:
            os.rmdir(_rdir(top))
            os.symlink(_rdir(elsewhere), _rdir(top))
        argvs = [["walk-check"], ["walk-check", "--roles", answer],
                 ["walk-append", "--from", steps, "--answer", answer]]
        if name == "dir":
            argvs.append(["walk-new", "--from", new, "--answer", answer])
        for argv in argvs:
            code, out, err = _rcall(argv[0], top, *argv[1:])
            _refused(code, out, err, why)
            _eq((_IO["reads"], _IO["writes"]), (0, 0), "%s %s: nothing read or written" % (name, argv[0]))
    _eq(_rget(elsewhere), _ec_record().encode("utf-8"), "the link's target")
    _eq(os.listdir(_rdir(elsewhere)), ["U-001.yml"], "nothing made there")


def case_record_new_exists(tmp):
    """walk-new --record where a record stands is refused, exit 3, exists, the record's bytes and inode unchanged."""
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    before = _rstat(top)
    code, out, err = _rnew(top, tmp, REC_SPEC, {"outcome": "confirmed"})
    _eq((code, err, _obj(out)), (3, "", {"refused": "exists", "line": None, "reason": None}))
    _eq((_rget(top), _rstat(top)), (_ec_record().encode("utf-8"), before), "the record stands")
    _eq(os.listdir(_rdir(top)), ["U-001.yml"], "no file left beside it")


def case_record_append_absent(tmp):
    """walk-append --record where no record stands is exit 2, its line naming the record -- or records, where that
    is absent -- and nothing is made. A record whose steps: holds no step is in its form, steps [], and walk-append
    --record refuses it, exit 3, no-steps, or step-absent under --after, untouched; steps: [] is out of form,
    rewrite. A record in its form whose unit is not --id is refused, exit 3, record-form, line null and reason unit,
    before step-absent and no-steps, untouched; one both out of form and another unit's, by the form's line and
    reason."""
    for name, why in (("no-file", WHY_RECORD_FILE), ("no-dir", WHY_RECORD_DIR)):
        top = os.path.join(tmp, name)
        os.makedirs(_rdir(top) if name == "no-file" else os.path.join(top, BACKLOG_DIR))
        code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "confirmed"}, name=name)
        _refused(code, out, err, why)
        _eq(_IO["writes"], 0, name + ": nothing written")
        _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR))), ["records"] if name == "no-file" else [], name)
        if name == "no-file":
            _eq(os.listdir(_rdir(top)), [], name + ": nothing made")
    top = os.path.join(tmp, "no-step")
    _rput(top, REC_HEAD)
    _eq(_rcheck(top), _rok([]), "no step: in form")
    for more, why in (((), "no-steps"), (("--after", "1"), "step-absent")):
        code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "confirmed"}, *more, name=why)
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", {"refused": why, "line": None, "reason": None}, 0), why)
        _eq(_rget(top), REC_HEAD.encode("utf-8"), why + ": untouched")
    _rput(top, REC_HEAD.replace("steps:\n", "steps: []\n"))
    _eq(_rcheck(top)["form"], {"state": "out", "line": 8, "reason": "rewrite"}, "steps: []")
    unit = {"refused": "record-form", "line": None, "reason": "unit"}
    one = REC_HEAD + ("  - n: 1\n    action: navigate\n    target: \"/orders/new\"\n"
                      "    expect: { kind: \"heading\", text: \"New order\" }\n    result: { outcome: confirmed }\n")
    both = one.replace("    target: \"/orders/new\"\n", "    # by hand\n    target: \"/orders/new\"\n")
    top = os.path.join(tmp, "unit-form")
    _rput(top, both.replace("  unit: U-001\n", "  unit: U-002\n"))
    code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "confirmed"}, name="unit-form")
    _eq((code, err, _obj(out), _IO["writes"]),
        (3, "", {"refused": "record-form", "line": _line_of(both, "    # by hand"), "reason": "line"}, 0),
        "out of form and another unit's: the form first")
    for name, data, more in (("unit", one, ()), ("unit-after", one, ("--after", "9")), ("unit-no-step", REC_HEAD, ())):
        top = os.path.join(tmp, name)
        other = data.replace("  unit: U-001\n", "  unit: U-002\n")
        _rput(top, other)
        _eq(_rcheck(top)["form"], WRITTEN, name + ": in form")
        before = _rstat(top)
        code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "confirmed"}, *more, name=name)
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", unit, 0), name + ": record-form, unit")
        _eq((_rget(top), _rstat(top)), (other.encode("utf-8"), before), name + ": untouched")


def case_record_bad_args(tmp):
    """--answer, --roles, --covers or --after without --record, --after outside the step-number class, --record twice
    or with a value, --record on walk-record or walk-stamp, a record flag on a verb that does not take it, and a file
    flag outside the absolute-path class: exit 2, the flag named, nothing read, run or written."""
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    before = _rstat(top)
    a = _json_file(tmp, {"outcome": "confirmed"}, "answer.json")
    f = _json_file(tmp, {"steps": [REC_STEP2]}, "from.json")

    def argv(verb, *rest):
        return [verb, "--repo", top, "--id", "U-001"] + list(rest)
    for args, why in (
            (argv("walk-new", "--from", f, "--answer", a), WHY_USAGE),
            (argv("walk-append", "--from", f, "--answer", a), WHY_USAGE),
            (argv("walk-append", "--from", f, "--after", "1"), WHY_USAGE),
            (argv("walk-check", "--roles", a), WHY_USAGE),
            (argv("walk-check", "--covers", a), WHY_USAGE),
            (argv("walk-append", "--record", "--from", f, "--answer", a, "--after", "0"), WHY_AFTER),
            (argv("walk-append", "--record", "--from", f, "--answer", a, "--after", "01"), WHY_AFTER),
            (argv("walk-append", "--record", "--from", f, "--answer", a, "--after", "x"), WHY_AFTER),
            (argv("walk-check", "--record", "--record"), WHY_USAGE),
            (argv("walk-check", "--record=1"), WHY_USAGE),
            (argv("walk-check", "--record", "--roles", a, "--roles", a), WHY_USAGE),
            (argv("walk-record", "--record", "--n", "1", "--answer", a), WHY_USAGE),
            (argv("walk-stamp", "--record", "--page", "docs/a.md", "--blob", OID_A, "--at", AT_1), WHY_USAGE),
            (argv("walk-new", "--record", "--from", f, "--answer", a, "--after", "1"), WHY_USAGE),
            (argv("walk-new", "--record", "--from", f, "--answer", a, "--roles", a), WHY_USAGE),
            (argv("walk-append", "--record", "--from", f, "--answer", a, "--covers", a), WHY_USAGE),
            (argv("walk-new", "--record", "--from", f, "--answer", "relative.json"), WHY_ANSWER_PATH),
            (argv("walk-check", "--record", "--roles", "relative.json"), WHY_ROLES_PATH),
            (argv("walk-check", "--record", "--covers", "relative.json"), WHY_COVERS_PATH)):
        code, out, err = _call(args)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (args[5:],))
    _eq((_rget(top), _rstat(top)), (_ec_record().encode("utf-8"), before), "untouched")


def case_record_ec_example_in_shape(tmp):
    """EC section 4's record example, read from the reference itself, is in a record's shape and in form: three
    steps, confirmed, differs and blocked."""
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    _eq(_rcheck(top), _rok([1, 2, 3], confirmed=[1], differs=[2], blocked=[3]))


def case_record_form_paragraph_pinned(tmp):
    """EC section 4's *The record* paragraph names, in its parenthesised reasons, exactly the form reasons the record
    reader gives, each once."""
    sec = _ec_section(4)
    _eq(sec.count(RECORD_LEAD), 1, "the paragraph's lead, once")
    para = sec[sec.index(RECORD_LEAD):].split("\n\n", 1)[0]
    words = [w for group in re.findall(r"\((`[a-z][a-z-]*`(?:, `[a-z][a-z-]*`)*)\)", para)
             for w in re.findall(r"`([a-z][a-z-]*)`", group)]
    _eq(sorted(words), sorted(FORM_REASONS), "the paragraph's form reasons")
    _eq(len(set(words)), len(words), "no reason twice")


def case_walk_unchanged_without_record(tmp):
    """Without --record, walk-new, walk-append and walk-check print and write what they did before the record: each
    stdout and the file's bytes equal literals taken from the script before it, walk-check's with the six keys of a
    step's retarget and removal after them, and the four of the attestations after those, which came later, as the
    comment above each top-level key did."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    code, out, err = _wcall("walk-new", top, "--from", _json_file(tmp, NEW_SPEC, "new.json"), wid="U-001")
    _eq((code, out, err), (0, '{\n  "created": true,\n  "steps": [\n    1,\n    2,\n    3\n  ]\n}\n', ""), "walk-new")
    add = {"steps": [{"action": "type", "target": {"label": "Qty"}, "expect": {"kind": "value", "text": "2"}}]}
    code, out, err = _wcall("walk-append", top, "--from", _json_file(tmp, add, "add.json"), wid="U-001")
    _eq((code, out, err), (0, '{\n  "appended": [\n    4\n  ]\n}\n', ""), "walk-append")
    code, out, err = _wcall("walk-check", top, wid="U-001")
    _eq((code, out, err), (0, '{\n  "shape": "ok",\n  "id": "U-001",\n  "unit": "U-001",\n  "steps": [\n    1,\n'
                              '    2,\n    3,\n    4\n  ],\n  "outcomes": {\n    "confirmed": [],\n    "differs": [],\n'
                              '    "blocked": [],\n    "none": [\n      1,\n      2,\n      3,\n      4\n    ]\n  },\n'
                              '  "differs_no_observed": [],\n  "blocked_no_note": [],\n  "stamp": {\n    "state": '
                              '"none",\n    "page": null,\n    "blob": null,\n    "reason": null\n  },\n  "slots": '
                              '[],\n  "slots_outside_class": 0,\n  "renamed": [],\n  "renamed_no_name": [],\n'
                              '  "renamed_untargetable": [],\n  "gone": [],\n  "retargetable": [\n    1,\n'
                              '    2,\n    4\n  ],\n' + NO_ATTEST_TAIL, ""),
        "walk-check")
    _eq(_wget(top, "U-001").decode("utf-8"), _prot(
        b'walkthrough:\n  id: U-001\n  unit: U-001\n  role: "customer \\"admin\\""\n  environment: "staging \\u202E"\n'
        b'preconditions:\n  - "catalog seeded"\n  - "signed in as \\"customer\\""\nsteps:\n  - n: 1\n'
        b'    action: navigate\n    target: "/orders/new"\n    expect: { kind: "heading", text: "New order" }\n'
        b'  - n: 2\n    action: click\n    target: { label: "Add \\"item\\"" }\n'
        b'    expect: { kind: "visible", label: "Item details" }\n  - n: 3\n    action: wait\n    target: ""\n'
        b'    expect: { kind: "visible" }\n  - n: 4\n    action: type\n    target: { label: "Qty" }\n'
        b'    expect: { kind: "value", text: "2" }\n'.decode("utf-8")), "the walkthrough's bytes")
    _true(not os.path.lexists(_rdir(top)), "no records made")


# ---- a step's retarget and removal, on a recorded answer (F7) ----

F7_HEAD = "walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\n"
F7_RET = ("  - n: 1\n    action: select\n    target: \"#size\"\n    expect: { kind: \"selected\" }\n"
          "  - n: 2\n    action: click\n    target: { role: \"button\", name: \"Add item\" }\n"
          "    expect: { kind: \"visible\" }\n"
          "  - n: 3\n    action: navigate\n    target: \"sha256:" + "0" * 64 + "\"\n    expect: { kind: \"visible\" }\n"
          "  - n: 4\n    action: click\n    target: { label: \"  \" }\n    expect: { kind: \"visible\" }\n"
          "  - n: 5\n    action: navigate\n    target: null\n    expect: { kind: \"visible\" }\n")


def _blob_of(data):
    """The object id git gives `data` as a blob in a SHA-1 repository, computed here and not by git."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def _step(n, action, target=None, expect=None, result=None, dash=2, col=4):
    """A step's lines: `- n: <n>` at `dash`, then its keys at `col`, each given as the text after its `key: `."""
    pad = " " * col
    lines = " " * dash + "-" + " " * (col - dash - 1) + "n: %d\n" % n + pad + "action: " + action + "\n"
    for key, value in (("target", target), ("expect", expect), ("result", result)):
        if value is not None:
            lines += pad + key + ":" + ("" if value.startswith("\n") else " ") + value + "\n"
    return lines


def _wuntouched(top, data, before, what):
    """Nothing written: the walkthrough's bytes, inode and mtime as they were, and no file left beside it."""
    _eq((_wget(top), _wstat(top), _IO["writes"]), (data.encode("utf-8"), before, 0), what + ": nothing written")
    _eq(os.listdir(os.path.dirname(_wpath(top))), ["W-001.yml"], what + ": no file left beside it")


def case_walk_record_renamed(tmp):
    """A differs answer holding renamed is written after its observed text, read back, and listed by walk-check; a
    renamed on confirmed or blocked, blank, above 500 characters, on two lines or no string is the answer outside its
    class, exit 2, nothing written; one on a step whose target is neither a label mapping nor a navigate string -- a
    select step's string, a mapping with no label, a digest, a blank label, a null -- is exit 3, result, untouched and
    no git run. In a CRLF file the result line is written CRLF."""
    line = "    result: { outcome: differs, observed: \"the panel\", renamed: \"Add line\" }"
    want = _step2_last(_ec_example(), line + "\n")
    top = os.path.join(tmp, "crlf")
    _wput(top, _ec_example().replace("\n", "\r\n"))
    code, out, err = _record(top, 2, {"outcome": "differs", "observed": "the panel", "renamed": "Add line"}, tmp)
    _eq((code, err, _obj(out)), (0, "", {"n": 2, "line": _line_of(want, line)}), "crlf")
    _eq(_wget(top), want.replace("\n", "\r\n").encode("utf-8"), "crlf: the result line CRLF, every other byte kept")
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    code, out, err = _record(top, 2, {"outcome": "differs", "observed": "the panel", "renamed": "Add line"}, tmp)
    _eq((code, err), (0, ""))
    _eq(_wget(top), want.encode("utf-8"), "written after the observed text, every other byte kept")
    _eq(_obj(out), {"n": 2, "line": _line_of(want, line)})
    _eq(_wcheck(top), _wok([1, 2], differs=[2], slots=EC_SLOTS, ret=[1, 2], renamed=[2]))
    code, out, err = _record(top, 1, {"outcome": "differs", "observed": "o", "renamed": "/" + "x" * 499}, tmp)
    _eq((code, err), (0, ""), "500 characters, on a navigate step")
    for k, answer in enumerate(({"outcome": "confirmed", "renamed": "x"},
                                {"outcome": "blocked", "note": "n", "renamed": "x"},
                                {"outcome": "differs", "observed": "o", "renamed": " \t"},
                                {"outcome": "differs", "observed": "o", "renamed": ""},
                                {"outcome": "differs", "observed": "o", "renamed": "x" * 501},
                                {"outcome": "differs", "observed": "o", "renamed": "a\nb"},
                                {"outcome": "differs", "observed": "o", "renamed": "a\u2028b"},
                                {"outcome": "differs", "observed": "o", "renamed": 7},
                                {"outcome": "differs", "observed": "o", "renamed": None},
                                {"outcome": "differs", "renamed": "x"})):
        _record_refused(tmp, answer, "renamed-%d" % k)
    data = F7_HEAD + F7_RET
    _wput(top, data)
    _eq(_wcheck(top)["retargetable"], [], "none of the five names a control or a route")
    before = _wstat(top)
    for n in (1, 2, 3, 4, 5):
        code, out, err = _record(top, n, {"outcome": "differs", "observed": "o", "renamed": "x"}, tmp)
        _eq((code, err, _obj(out)), (3, "", {"refused": "result", "line": None, "reason": None}), "step %d" % n)
        _wuntouched(top, data, before, "step %d" % n)
        _eq(_IO["git"], 0, "step %d: no git run" % n)


def case_walk_record_gone(tmp):
    """A blocked answer holding gone: true is written after its note, read back, and listed by walk-check; a gone on
    differs or confirmed, or one that is not JSON true, is the answer outside its class, exit 2, as a renamed on
    confirmed is; one on a step absent from retargetable, a digest-shaped target among them, is exit 3, result."""
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    code, out, err = _record(top, 2, {"outcome": "blocked", "note": "no such button", "gone": True}, tmp)
    _eq((code, err), (0, ""))
    line = "    result: { outcome: blocked, note: \"no such button\", gone: true }"
    want = _step2_last(_ec_example(), line + "\n")
    _eq(_wget(top), want.encode("utf-8"), "written after the note, every other byte kept")
    _eq(_obj(out), {"n": 2, "line": _line_of(want, line)})
    _eq(_wcheck(top), _wok([1, 2], blocked=[2], slots=EC_SLOTS, ret=[1, 2], gone=[2],
                           kept=[{"n": 2, "why": "before", "by": None}]))
    for k, answer in enumerate(({"outcome": "differs", "observed": "o", "gone": True},
                                {"outcome": "confirmed", "gone": True},
                                {"outcome": "blocked", "note": "n", "gone": False},
                                {"outcome": "blocked", "note": "n", "gone": "true"},
                                {"outcome": "blocked", "note": "n", "gone": 1},
                                {"outcome": "blocked", "note": "n", "gone": None},
                                {"outcome": "blocked", "gone": True})):
        _record_refused(tmp, answer, "gone-%d" % k)
    data = F7_HEAD + F7_RET
    _wput(top, data)
    before = _wstat(top)
    for n in (1, 2, 3, 4, 5):
        code, out, err = _record(top, n, {"outcome": "blocked", "note": "n", "gone": True}, tmp)
        _eq((code, err, _obj(out)), (3, "", {"refused": "result", "line": None, "reason": None}), "step %d" % n)
        _wuntouched(top, data, before, "step %d" % n)
        _eq(_IO["git"], 0, "step %d: no git run" % n)


def _rt(n, lines=(), retargeted=(), conflicts=()):
    """One step's entry of walk-retarget's retargets."""
    return {"n": n, "lines": list(lines), "expect_retargeted": list(retargeted), "conflicts": list(conflicts)}


def case_walk_retarget_label(tmp):
    """walk-retarget sets each renamed step's mapping target's label to its recorded renamed, in one call -- in a flow
    mapping beside another key, and in a block mapping under target: -- every other byte of the line and the file
    kept, LF or CRLF, and prints, per step, the line it changed, and the walkthrough's blob after the write; a blocked
    step whose expect holds an old name is left and not listed. Run again, and where every recorded renamed is the
    name its target holds already, it writes nothing and lists nothing, though other steps answered differs and
    confirmed hold that name."""
    data = (F7_HEAD
            + _step(1, "navigate", "\"/orders/new\"", "{ kind: \"heading\", text: \"New order\" }")
            + _step(2, "click", "{ label: \"Add item\", role: button }",
                    "{ kind: \"visible\", label: \"Item details\" }",
                    "{ outcome: differs, observed: \"the button reads Add line\", renamed: \"Add line\" }")
            + _step(3, "click", "\n      role: button\n      label: 'Save it'  # by hand", None,
                    "{ outcome: differs, observed: \"x\", renamed: \"Keep it\" }")
            + _step(4, "wait", "\"\"", "{ kind: \"visible\", label: \"Add item\" }",
                    "{ outcome: blocked, note: \"n\" }")
            + _step(5, "wait", "\"\"", "{ kind: \"visible\", label: \"Add line\" }", "{ outcome: confirmed }")
            + _step(6, "wait", "\"\"", "{ kind: \"text\", text: \"Add line\" }",
                    "{ outcome: differs, observed: \"o\" }"))
    want = data.replace("{ label: \"Add item\", role: button }", "{ label: \"Add line\", role: button }")
    want = want.replace("      label: 'Save it'  # by hand\n", "      label: \"Keep it\"  # by hand\n")
    for name, eol in (("lf", "\n"), ("crlf", "\r\n")):
        top = os.path.join(tmp, name)
        _wput(top, data.replace("\n", eol))
        code, out, err = _wcall("walk-retarget", top)
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), {"retargets": [_rt(2, [_line_of(want, "    target: { label: \"Add line\", role: button }")]),
                                      _rt(3, [_line_of(want, "      label: \"Keep it\"  # by hand")])],
                        "ambiguous": [], "blob": _blob_of(want.replace("\n", eol).encode("utf-8"))}, name)
        _eq(_wget(top), want.replace("\n", eol).encode("utf-8"),
            name + ": each label alone, the block label's comment kept, the blocked step left")
        _eq(_wcheck(top), _wok([1, 2, 3, 4, 5, 6], confirmed=[5], differs=[2, 3, 6], blocked=[4], ret=[1, 2, 3],
                               renamed=[2, 3]), name)
        before = _wstat(top)
        code, out, err = _wcall("walk-retarget", top)
        _eq((code, err, _obj(out)), (0, "", {"retargets": [], "ambiguous": [],
                                             "blob": _blob_of(want.replace("\n", eol).encode("utf-8"))}),
            name + ": again, each step renamed its own name, no entry")
        _eq((_wget(top), _wstat(top), _IO["writes"]), (want.replace("\n", eol).encode("utf-8"), before, 0),
            name + ": again, nothing written")
    same = (F7_HEAD
            + _step(1, "click", "{ label: 'Add item' }", "{ kind: \"visible\" }",
                    "{ outcome: differs, observed: \"o\", renamed: \"Add item\" }")
            + _step(2, "wait", "\"\"", "{ kind: \"visible\", label: \"Add item\" }",
                    "{ outcome: differs, observed: \"o\" }")
            + _step(3, "wait", "\"\"", "{ kind: \"visible\", label: \"Add item\" }", "{ outcome: confirmed }"))
    top = os.path.join(tmp, "same")
    _wput(top, same)
    before = _wstat(top)
    code, out, err = _wcall("walk-retarget", top)
    _eq((code, err, _obj(out)), (0, "", {"retargets": [], "ambiguous": [],
                                         "blob": _blob_of(same.encode("utf-8"))}),
        "renamed the name it holds: no entry")
    _eq((_wget(top), _wstat(top), _IO["writes"]), (same.encode("utf-8"), before, 0),
        "renamed the name it holds: nothing written, its single quotes kept")


def case_walk_retarget_route(tmp):
    """walk-retarget sets each navigate step's string target -- double-quoted, or plain -- to its recorded renamed,
    written double-quoted, in one call, and prints each step's line."""
    data = (F7_HEAD
            + _step(1, "navigate", "\"/orders/new\"", "{ kind: \"heading\", text: \"New order\" }",
                    "{ outcome: differs, observed: \"Create order\", renamed: \"/orders/create\" }")
            + _step(2, "navigate", "/cart", "{ kind: \"heading\", text: \"Cart\" }",
                    "{ outcome: differs, observed: \"Basket\", renamed: \"/basket\" }"))
    top = os.path.join(tmp, "top")
    _wput(top, data)
    want = data.replace("    target: \"/orders/new\"\n", "    target: \"/orders/create\"\n")
    want = want.replace("    target: /cart\n", "    target: \"/basket\"\n")
    code, out, err = _wcall("walk-retarget", top)
    _eq((code, err), (0, ""))
    _eq(_obj(out), {"retargets": [_rt(1, [_line_of(want, "    target: \"/orders/create\"")]),
                                  _rt(2, [_line_of(want, "    target: \"/basket\"")])],
                    "ambiguous": [], "blob": _blob_of(want.encode("utf-8"))})
    _eq(_wget(top), want.encode("utf-8"), "each route alone")
    _eq(_wcheck(top), _wok([1, 2], differs=[1, 2], ret=[1, 2], renamed=[1, 2]))


def case_walk_retarget_expect_rule(tmp):
    """Each value equal, whole, to an old name -- a scalar expect, or a mapping's values, kind aside, in a one-level
    flow mapping of scalars or a block mapping of scalars -- becomes that step's new name in the step's own expect,
    whatever the step before was answered, and in another step's where that step is answered differs; in a step
    answered confirmed it is kept and the step listed in that retarget's conflicts, and in an unanswered step it is
    kept and the step not listed. A value holding the name as its kind, or inside a longer value, is kept, and a step
    whose expect holds the name only so is not listed. A navigate step's own {kind: url, path: <the old route>} takes
    the new route, and so does a navigate step's own scalar expect, the old route, with another differs step's scalar
    expect; a confirmed step's scalar expect is kept and listed in conflicts, and a differs step's scalar holding the
    old route inside a longer text is kept and not listed. A plain null word is no text: where a quoted target "null"
    is renamed, the step's own quoted "null" takes the new name and its plain null stays, a differs step's plain null
    and its {kind: visible, label: null} are kept and not listed, and a confirmed step's plain null is not in
    conflicts; where a target "~" is renamed, a differs step's plain ~ is kept and not listed. All five retargets are
    made in one call, each entry as its own."""
    rest = (_step(2, "click", "{ label: \"Add item\" }",
                  "{ kind: \"Add item\", label: \"Add item\", text: \"Add item now\" }",
                  "{ outcome: differs, observed: \"Add line\", renamed: \"Add line\" }")
            + _step(3, "wait", "\"\"", "{ kind: \"enabled\", label: \"Add item\" }", "{ outcome: confirmed }")
            + _step(4, "wait", "\"\"", "{ kind: \"visible\", label: \"Add item\" }")
            + _step(5, "wait", "\"\"", "{ kind: \"visible\", label: \"Add item now\" }",
                    "{ outcome: differs, observed: \"o\" }")
            + _step(6, "wait", "\"\"", "\n      kind: visible\n      label: \"Add item\"",
                    "{ outcome: differs, observed: \"o\" }")
            + _step(7, "wait", "\"\"", "{ kind: \"Add item\", text: \"Add item\" }",
                    "{ outcome: differs, observed: \"o\" }")
            + _step(8, "navigate", "\"/orders/new\"", "{ kind: \"url\", path: \"/orders/new\" }",
                    "{ outcome: differs, observed: \"Create order\", renamed: \"/orders/create\" }")
            + _step(9, "navigate", "\"/cart/old\"", "\"/cart/old\"",
                    "{ outcome: differs, observed: \"Basket\", renamed: \"/cart/new\" }")
            + _step(10, "wait", "\"\"", "/cart/old", "{ outcome: differs, observed: \"o\" }")
            + _step(11, "wait", "\"\"", "'/cart/old'", "{ outcome: confirmed }")
            + _step(12, "wait", "\"\"", "\"/cart/old now\"", "{ outcome: differs, observed: \"o\" }")
            + _step(13, "wait", "\"\"", "{ kind: \"Add item\", text: \"Add item now\" }",
                    "{ outcome: differs, observed: \"o\" }")
            + _step(14, "click", "{ label: \"null\" }", "{ kind: \"visible\", label: \"null\", text: null }",
                    "{ outcome: differs, observed: \"Void\", renamed: \"Void\" }")
            + _step(15, "wait", "\"\"", "null", "{ outcome: differs, observed: \"o\" }")
            + _step(16, "wait", "\"\"", "{ kind: visible, label: null }", "{ outcome: differs, observed: \"o\" }")
            + _step(17, "wait", "\"\"", "null", "{ outcome: confirmed }")
            + _step(18, "click", "{ label: \"~\" }", None, "{ outcome: differs, observed: \"o\", renamed: \"Tilde\" }")
            + _step(19, "wait", "\"\"", "~", "{ outcome: differs, observed: \"o\" }"))
    reach = "    expect: { kind: \"visible\", label: \"Add item\" }"
    own = "    expect: { kind: \"Add item\", label: \"Add line\", text: \"Add item now\" }"
    for name, result, retargeted, conflicts in (("differs", "{ outcome: differs, observed: \"o\" }", [1, 2, 6, 7],
                                                 [3]),
                                                ("confirmed", "{ outcome: confirmed }", [2, 6, 7], [1, 3])):
        data = F7_HEAD + _step(1, "navigate", "\"/home\"", reach[len("    expect: "):], result) + rest
        top = os.path.join(tmp, name)
        _wput(top, data)
        want = data.replace("    target: { label: \"Add item\" }", "    target: { label: \"Add line\" }")
        want = want.replace("    expect: { kind: \"Add item\", label: \"Add item\", text: \"Add item now\" }", own)
        want = want.replace("      label: \"Add item\"\n", "      label: \"Add line\"\n")
        want = want.replace("{ kind: \"Add item\", text: \"Add item\" }", "{ kind: \"Add item\", text: \"Add line\" }")
        if name == "differs":
            want = want.replace(reach + "\n    result: { outcome: differs", "    expect: { kind: \"visible\", "
                                "label: \"Add line\" }\n    result: { outcome: differs")
        want = want.replace("    target: \"/orders/new\"", "    target: \"/orders/create\"")
        want = want.replace("{ kind: \"url\", path: \"/orders/new\" }", "{ kind: \"url\", path: \"/orders/create\" }")
        want = want.replace("    target: \"/cart/old\"\n    expect: \"/cart/old\"\n",
                            "    target: \"/cart/new\"\n    expect: \"/cart/new\"\n")
        want = want.replace("    expect: /cart/old\n", "    expect: \"/cart/new\"\n")
        want = want.replace("    target: { label: \"null\" }\n    expect: { kind: \"visible\", label: \"null\", "
                            "text: null }", "    target: { label: \"Void\" }\n    expect: { kind: \"visible\", "
                            "label: \"Void\", text: null }")
        want = want.replace("    target: { label: \"~\" }", "    target: { label: \"Tilde\" }")
        lines = [_line_of(want, "    target: { label: \"Add line\" }"), _line_of(want, own),
                 _line_of(want, "      label: \"Add line\""),
                 _line_of(want, "    expect: { kind: \"Add item\", text: \"Add line\" }")]
        if name == "differs":
            lines.append(_line_of(want, "    expect: { kind: \"visible\", label: \"Add line\" }"))
        cart = _line_of(want, "    target: \"/cart/new\"")
        void = _line_of(want, "    target: { label: \"Void\" }")
        code, out, err = _wcall("walk-retarget", top)
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), {"retargets": [
            _rt(2, sorted(lines), retargeted, conflicts),
            _rt(8, [_line_of(want, "    target: \"/orders/create\""),
                    _line_of(want, "    expect: { kind: \"url\", path: \"/orders/create\" }")], [8]),
            _rt(9, [cart, cart + 1, _line_of(want, "  - n: 10") + 3], [9, 10], [11]),
            _rt(14, [void, void + 1], [14]),
            _rt(18, [_line_of(want, "    target: { label: \"Tilde\" }")])],
            "ambiguous": [], "blob": _blob_of(want.encode("utf-8"))}, name)
        _eq(_wget(top).decode("utf-8"), want, name + ": each step's own values and the differs steps' alone, the "
            "confirmed ones, the longer texts, the plain null words and the plain tilde kept")


def case_walk_retarget_at_once(tmp):
    """I1: walk-retarget compares every value with the old names as the walkthrough held them before the call, all
    at once, so a value one retarget writes is never read again by another. A chain -- step 2's Save renamed Store,
    step 3's Store renamed Keep -- leaves step 1's expect, Save, as Store, and step 2's own Saved stands; a swap -- A
    renamed B, B renamed A -- leaves each target and each expect right. Two steps whose targets hold one old name and
    take different new names each take their own, and a differs step's value equal to that old name is kept and listed
    in ambiguous, with its field -- null for a scalar expect -- and the two steps, while a confirmed step's is listed in
    both retargets' conflicts; two that take one new name both give it to the value, each listing the step. A step
    renamed the name its target holds changes nothing and has no retargets entry, so the report prints no line for it,
    but its name counts: beside a step that takes the same old name elsewhere, a differs step's value stands,
    ambiguous, its steps both, and only the other lists the confirmed one."""
    btn = lambda label: "{ role: button, label: \"%s\" }" % label
    vis = lambda label: "{ kind: \"visible\", label: \"%s\" }" % label
    ren = lambda name: "{ outcome: differs, observed: \"o\", renamed: \"%s\" }" % name
    differs = "{ outcome: differs, observed: \"o\" }"
    chain = (F7_HEAD + _step(1, "click", btn("Open"), vis("Save"), differs)
             + _step(2, "click", btn("Save"), vis("Saved"), ren("Store"))
             + _step(3, "click", btn("Store"), vis("Stored"), ren("Keep")))
    swap = (F7_HEAD + _step(1, "click", btn("A"), vis("B"), ren("B")) + _step(2, "click", btn("B"), vis("A"), ren("A"))
            + _step(3, "wait", "\"\"", "{ kind: \"text\", text: \"A\", note: \"B\" }", differs))
    split = (F7_HEAD + _step(1, "click", btn("Next"), vis("Done"), ren("Continue"))
             + _step(2, "click", btn("Next"), None, ren("Finish"))
             + _step(3, "wait", "\"\"", vis("Next"), differs) + _step(4, "wait", "\"\"", "Next", differs)
             + _step(5, "wait", "\"\"", vis("Next"), "{ outcome: confirmed }"))
    one = (F7_HEAD + _step(1, "click", btn("Next"), vis("Done"), ren("Continue"))
           + _step(2, "click", btn("Next"), None, ren("Continue"))
           + _step(3, "wait", "\"\"", vis("Next"), differs))
    still = (F7_HEAD + _step(1, "click", btn("Next"), vis("Done"), ren("Next"))
             + _step(2, "click", btn("Next"), None, ren("Finish"))
             + _step(3, "wait", "\"\"", vis("Next"), differs)
             + _step(4, "wait", "\"\"", vis("Next"), "{ outcome: confirmed }"))
    for name, data, swaps, entries, ambiguous in (
            ("chain", chain, ((btn("Store"), btn("Keep")), (btn("Save"), btn("Store")), (vis("Save"), vis("Store"))),
             lambda w: [_rt(2, [_line_of(w, "    expect: " + vis("Store")), _line_of(w, "    target: " + btn("Store"))],
                            [1]),
                        _rt(3, [_line_of(w, "    target: " + btn("Keep"))])], []),
            ("swap", swap, ((btn("A"), btn("@")), (btn("B"), btn("A")), (btn("@"), btn("B")), (vis("B"), vis("@")),
                            (vis("A"), vis("B")), (vis("@"), vis("A")),
                            ("text: \"A\", note: \"B\"", "text: \"B\", note: \"A\"")),
             lambda w: [_rt(1, [_line_of(w, "  - n: 1") + 2, _line_of(w, "  - n: 2") + 3,
                                _line_of(w, "  - n: 3") + 3], [2, 3]),
                        _rt(2, [_line_of(w, "  - n: 1") + 3, _line_of(w, "  - n: 2") + 2,
                                _line_of(w, "  - n: 3") + 3], [1, 3])], []),
            ("split", split, ((btn("Next") + "\n    expect: " + vis("Done"),
                               btn("Continue") + "\n    expect: " + vis("Done")),
                              (btn("Next") + "\n    result", btn("Finish") + "\n    result")),
             lambda w: [_rt(1, [_line_of(w, "  - n: 1") + 2], [], [5]), _rt(2, [_line_of(w, "  - n: 2") + 2], [], [5])],
             [{"n": 3, "field": "label", "steps": [1, 2]}, {"n": 4, "field": None, "steps": [1, 2]}]),
            ("one", one, ((btn("Next"), btn("Continue")), (vis("Next"), vis("Continue"))),
             lambda w: [_rt(1, [_line_of(w, "  - n: 1") + 2, _line_of(w, "  - n: 3") + 3], [3]),
                        _rt(2, [_line_of(w, "  - n: 2") + 2, _line_of(w, "  - n: 3") + 3], [3])], []),
            ("still", still, ((btn("Next") + "\n    result", btn("Finish") + "\n    result"),),
             lambda w: [_rt(2, [_line_of(w, "  - n: 2") + 2], [], [4])],
             [{"n": 3, "field": "label", "steps": [1, 2]}])):
        want = data
        for old, new in swaps:
            _true(old in want, name + ": the fixture holds " + old)
            want = want.replace(old, new)
        top = os.path.join(tmp, name)
        _wput(top, data)
        code, out, err = _wcall("walk-retarget", top)
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), {"retargets": entries(want), "ambiguous": ambiguous, "blob": _blob_of(want.encode("utf-8"))},
            name)
        _eq(_wget(top).decode("utf-8"), want, name + ": each name taken once")
        _eq(_wcheck(top)["shape"], "ok", name + ": in shape")


def case_walk_retarget_refused(tmp):
    """walk-retarget refuses, exit 3, nothing written and no git run: renamed where no step's result holds a renamed
    whose target names a control or a route -- none answered, none holding renamed, or one holding it on a target of
    neither form, which no call takes; name, with n the first such step in file order, where a retargetable step's
    renamed fails the name test -- outside walk-record's class, blank, or in the digest class -- one such step
    refusing the call for every other, and nothing written for any; and shape, with walk-check's line and reason,
    where the walkthrough is out of shape."""
    ok = F7_HEAD + _step(1, "navigate", "\"/a\"", "{ kind: \"visible\" }", "{ outcome: differs, observed: \"o\" }")
    good = _step(1, "navigate", "\"/a\"", "{ kind: \"visible\" }",
                 "{ outcome: differs, observed: \"o\", renamed: \"/b\" }")
    cases = [("no-renamed", ok, "renamed", None), ("unanswered", _ec_example(), "renamed", None),
             ("select", F7_HEAD + _step(1, "select", "\"#size\"", "{ kind: \"selected\" }",
                                        "{ outcome: differs, observed: \"o\", renamed: \"#s\" }"), "renamed", None),
             ("no-label", F7_HEAD + _step(1, "click", "{ name: \"Add\" }", "{ kind: \"visible\" }",
                                          "{ outcome: differs, observed: \"o\", renamed: \"Add it\" }"),
              "renamed", None)]
    for k, value in enumerate(("\"  \"", "null", "\"\"", "\"a\\nb\"", "\"" + "x" * 501 + "\"", "true", "'  '",
                               "\"\\q\"", "\"sha256:" + "0" * 64 + "\"", "sha256:" + "a" * 64, "\"\\u200B\"")):
        bad = lambda n: _step(n, "navigate", "\"/a%d\"" % n, "{ kind: \"visible\" }",
                              "{ outcome: differs, observed: \"o\", renamed: %s }" % value)
        cases.append(("name-%d" % k, F7_HEAD + bad(1), "name", 1))
        cases.append(("among-%d" % k, F7_HEAD + good + bad(2) + bad(3), "name", 2))
    for name, data, why, n in cases:
        top = os.path.join(tmp, name)
        _wput(top, data)
        before = _wstat(top)
        code, out, err = _wcall("walk-retarget", top)
        want = {"refused": why, "line": None, "reason": None}
        if why == "name":
            want["n"] = n
        _eq((code, err, _obj(out)), (3, "", want), name)
        _wuntouched(top, data, before, name)
        _eq(_IO["git"], 0, name + ": no git run")
    data = _ec_example() + "notes: x\n"
    top = os.path.join(tmp, "shape")
    _wput(top, data)
    before = _wstat(top)
    code, out, err = _wcall("walk-retarget", top)
    _eq((code, err, _obj(out)), (3, "", {"refused": "shape", "line": _line_of(data, "notes: x"), "reason": "top-key"}))
    _wuntouched(top, data, before, "shape")
    _eq(_IO["git"], 0, "shape: no git run")


def case_walk_remove_step(tmp):
    """walk-remove deletes a gone step no gone_kept entry names, sets the step before's bare reach expect naming it to
    the gone step's own expect -- re-indented where the two steps' keys stand at other columns, a block expect among
    them, and in a CRLF file every line it moves or keeps still CRLF -- renumbers nothing, and prints the
    walkthrough's blob; and, a plain null, Null, NULL or ~ naming no text (R-g), with a gone target "null", leaves
    another step's {kind: visible, label: null} as it stands, no bare reach expectation, sets a quoted label: "null",
    and keeps no gone step for a {kind: visible, text: null} or a plain Null expect; a gone step whose own expect is a
    plain null, ~ or empty has none (R-i), so the step before's bare reach expect stands and expect_set is []; a gone
    step gone_kept names is exit 3, kept, with its why and by, a step not answered gone kept with both null, and no
    step --n step, each nothing written and no git run."""
    tail = "captures:\n  - { slot: \"s1\", after_step: 2, shows: \"the cart\" }\n"
    flow = (F7_HEAD
            + _step(1, "navigate", "\"/orders/new\"", "{ kind: \"heading\", text: \"New order\" }",
                    "{ outcome: confirmed }")
            + _step(2, "click", "{ label: \"Open cart\" }", "{ kind: \"visible\", label: \"Add item\" }",
                    "{ outcome: differs, observed: \"the cart shows Item details\" }")
            + _step(3, "click", "{ label: \"Add item\" }", "{ kind: \"visible\", label: \"Item details\" }",
                    "{ outcome: blocked, note: \"no such button\", gone: true }")
            + _step(4, "wait", "\"\"", "{ kind: \"visible\", label: \"Item details\" }")
            + tail)
    want = flow.replace(_step(3, "click", "{ label: \"Add item\" }", "{ kind: \"visible\", label: \"Item details\" }",
                              "{ outcome: blocked, note: \"no such button\", gone: true }"), "")
    want = want.replace("{ kind: \"visible\", label: \"Add item\" }", "{ kind: \"visible\", label: \"Item details\" }")
    block = flow.replace(_step(3, "click", "{ label: \"Add item\" }", "{ kind: \"visible\", label: \"Item details\" }",
                               "{ outcome: blocked, note: \"no such button\", gone: true }"),
                         _step(3, "click", "{ label: \"Add item\" }", "\n        kind: visible\n\n"
                                                                      "        label: \"Item details\"  # was",
                               "{ outcome: blocked, note: \"x\", gone: true }", col=6))
    want_block = want.replace("    expect: { kind: \"visible\", label: \"Item details\" }\n"
                              "    result: { outcome: differs",
                              "    expect:\n      kind: visible\n\n      label: \"Item details\"  # was\n"
                              "    result: { outcome: differs")
    for name, data, after in (("flow", flow, want), ("block", block, want_block),
                              ("block-crlf", block.replace("\n", "\r\n"), want_block.replace("\n", "\r\n"))):
        top = os.path.join(tmp, name)
        _wput(top, data)
        _eq(_wcheck(top)["gone_kept"], [], name + ": removable")
        code, out, err = _wcall("walk-remove", top, "--n", "3")
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), {"removed": 3, "expect_set": [2], "blob": _blob_of(after.encode("utf-8"))}, name)
        _eq(_wget(top).decode("utf-8"), after, name + ": the step gone, step 2's expect the gone step's own")
        got = _wcheck(top)
        _eq((got["shape"], got["steps"]), ("ok", [1, 2, 4]), name + ": in shape, no number changes")
        if name.endswith("crlf"):
            back = _wget(top).decode("utf-8")
            _true(back.count("\n") == back.count("\r\n") > 0, name + ": every line still CRLF")
    gone = _step(3, "click", "{ label: \"null\" }", "{ kind: \"visible\", label: \"Item details\" }",
                 "{ outcome: blocked, note: \"n\", gone: true }")

    def nulls(two, four):  # a gone target "null", step 2's expect `two` and step 4's `four`
        return (F7_HEAD + _step(1, "navigate", "\"/orders/new\"", "{ kind: \"heading\", text: \"New order\" }",
                                "{ outcome: confirmed }")
                + _step(2, "click", "{ label: \"Open cart\" }", two, "{ outcome: differs, observed: \"o\" }")
                + gone + _step(4, "wait", "\"\"", four) + tail)
    label_null, own = "{ kind: \"visible\", label: null }", "{ kind: \"visible\", label: \"Item details\" }"
    for name, two, four, after, expect_set in (
            ("null-label", label_null, "{ kind: \"visible\", label: \"null\" }", own, [4]),
            ("null-text", "Null", "{ kind: \"visible\", text: null }", None, [])):
        top = os.path.join(tmp, name)
        data = nulls(two, four)
        want_null = nulls(two, after or four).replace(gone, "")
        _wput(top, data)
        _eq(_wcheck(top)["gone_kept"], [], name + ": removable, a plain null naming no text")
        code, out, err = _wcall("walk-remove", top, "--n", "3")
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), {"removed": 3, "expect_set": expect_set, "blob": _blob_of(want_null.encode("utf-8"))}, name)
        _eq(_wget(top).decode("utf-8"), want_null, name + ": each plain null stands, a quoted \"null\" set")
    # R-i: a removed step whose expect is a plain null word or empty has none, so the bare reach expect stands
    step3 = _step(3, "click", "{ label: \"Add item\" }", "{ kind: \"visible\", label: \"Item details\" }",
                  "{ outcome: blocked, note: \"no such button\", gone: true }")
    for name, line in (("own-null", "    expect: null\n"), ("own-tilde", "    expect: ~\n"),
                       ("own-empty", "    expect:\n")):
        top = os.path.join(tmp, name)
        data = flow.replace(step3, step3.replace("    expect: { kind: \"visible\", label: \"Item details\" }\n", line))
        want_none = flow.replace(step3, "")
        _wput(top, data)
        _eq(_wcheck(top)["gone_kept"], [], name + ": removable")
        code, out, err = _wcall("walk-remove", top, "--n", "3")
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), {"removed": 3, "expect_set": [], "blob": _blob_of(want_none.encode("utf-8"))}, name)
        _eq(_wget(top).decode("utf-8"), want_none, name + ": the step gone, step 2's bare reach expect standing")
    held = flow.replace("{ outcome: differs, observed: \"the cart shows Item details\" }", "{ outcome: confirmed }")
    for name, data, n, why, by in (("before", held, 3, "before", None), ("not-gone", flow, 2, None, None),
                                   ("unanswered", flow, 4, None, None),
                                   ("expect", flow.replace("{ kind: \"visible\", label: \"Item details\" }\n"
                                                           + tail, "{ kind: \"text\", text: \"Add item opens it\" }\n"
                                                           + tail), 3, "expect", 4)):
        top = os.path.join(tmp, name)
        _wput(top, data)
        before = _wstat(top)
        code, out, err = _wcall("walk-remove", top, "--n", str(n))
        _eq((code, err, _obj(out)), (3, "", {"refused": "kept", "line": None, "reason": None, "why": why, "by": by}),
            name)
        _wuntouched(top, data, before, name)
        _eq(_IO["git"], 0, name + ": no git run")
    top = os.path.join(tmp, "absent")
    _wput(top, flow)
    before = _wstat(top)
    code, out, err = _wcall("walk-remove", top, "--n", "9")
    _eq((code, err, _obj(out)), (3, "", {"refused": "step", "line": None, "reason": None}), "absent")
    _wuntouched(top, flow, before, "absent")
    _eq(_IO["git"], 0, "absent: no git run")


def case_walk_restore_blob_guard(tmp):
    """walk-restore writes the copy's bytes, the file's mode kept, only where the walkthrough's blob is --blob and the
    copy's is --was, and prints the copy's blob; another blob at the file is exit 3, blob, a copy whose blob is not
    --was -- or no regular file, absent, or above 1 MiB -- copy, each before anything is opened to write, nothing
    written and no file left beside it; a walkthrough above 1 MiB is blob with no git run; and a walkthrough another
    writer changes after it is read and before the rename is blob too, that writer's bytes standing and no file
    left."""
    now = _step2_last(_ec_example(), "    result: { outcome: confirmed }\n")
    copied = _ec_example()
    copy = os.path.join(tmp, "copy")
    with open(copy, "wb") as fh:
        fh.write(copied.encode("utf-8"))
    blob, was = _blob_of(now.encode("utf-8")), _blob_of(copied.encode("utf-8"))
    top = os.path.join(tmp, "top")
    _wput(top, now)
    os.chmod(_wpath(top), 0o640)
    code, out, err = _wcall("walk-restore", top, "--from", copy, "--blob", blob, "--was", was)
    _eq((code, err), (0, ""))
    _eq(_obj(out), {"restored": True, "blob": was})
    _eq(_wget(top), copied.encode("utf-8"), "the copy's bytes")
    _eq(stat.S_IMODE(os.stat(_wpath(top)).st_mode), 0o640, "the file's mode kept")
    _eq(os.listdir(os.path.dirname(_wpath(top))), ["W-001.yml"], "no file left beside it")
    other = os.path.join(tmp, "other")
    with open(other, "wb") as fh:
        fh.write(b"walkthrough:\n  id: W-001\n  unit: U-001\n")
    link = os.path.join(tmp, "link")
    os.symlink(copy, link)
    big = os.path.join(tmp, "big")
    with open(big, "wb") as fh:
        fh.write(copied.encode("utf-8") + b"#" * WALK_CAP)
    for name, src, b, w, why in (("blob", copy, was, was, "blob"), ("copy", other, blob, was, "copy"),
                                 ("link", link, blob, was, "copy"), ("absent", os.path.join(tmp, "nope"), blob, was,
                                                                     "copy"),
                                 ("big", big, blob, was, "copy")):
        _wput(top, now)
        before = _wstat(top)
        code, out, err = _wcall("walk-restore", top, "--from", src, "--blob", b, "--was", w)
        _eq((code, err, _obj(out)), (3, "", {"refused": why, "line": None, "reason": None}), name)
        _wuntouched(top, now, before, name)
    _wput(top, now + "#" * WALK_CAP)
    code, out, err = _wcall("walk-restore", top, "--from", copy, "--blob", blob, "--was", was)
    _eq((code, err, _obj(out), _IO["writes"], _IO["git"]),
        (3, "", {"refused": "blob", "line": None, "reason": None}, 0, 0),
        "a walkthrough above 1 MiB holds no blob a walk verb printed, and is never hashed")
    theirs = (now + "# theirs\n").encode("utf-8")
    _wput(top, now)
    calls, real = [], _walk_read

    def racing(*args):
        got = real(*args)
        if not calls:  # the first read, before both hashes: another writer then changes the file
            _wput(top, theirs)
        calls.append(args)
        return got
    code, out, err = _with("_walk_read", racing,
                           lambda: _wcall("walk-restore", top, "--from", copy, "--blob", blob, "--was", was))
    _eq((code, err, _obj(out)), (3, "", {"refused": "blob", "line": None, "reason": None}), "changed before the rename")
    _eq(_wget(top), theirs, "changed before the rename: the other writer's bytes stand")
    _eq(os.listdir(os.path.dirname(_wpath(top))), ["W-001.yml"], "changed before the rename: no file left beside it")


def case_walk_check_renamed_gone(tmp):
    """walk-check prints, after today's keys, renamed, gone, retargetable -- each step whose target is a one-level
    mapping of scalars holding label once or a navigate string, never a digest -- and gone_kept, one entry per gone
    step kept blocked: first, before (the step before confirmed, or unanswered), capture, and expect with its by; a
    removable gone step stands in none, and a gone step on a target of neither form is in no list. A gone last step,
    the step before answered differs, is kept as capture where a capture's after_step is null, empty or absent, or
    names no step of the walkthrough -- a quoted empty text, "" or '', among the empty ones -- and removable where none
    is; and a capture whose after_step is neither a step number nor null, empty or absent keeps every gone step blocked
    that first and before leave, as capture. The slots print each after_step that is no step number as null, and each
    that is, its text as YAML reads it, as that number, as the capture test reads it (R-f) -- an escaped "\\x31\\x34"
    printing 14 and leaving the gone last step removable."""
    digest = "\"sha256:" + "0" * 64 + "\""
    data = (F7_HEAD
            + _step(1, "click", "{ label: \"Start\" }", None, "{ outcome: blocked, note: \"n\", gone: true }")
            + _step(2, "navigate", "\"/a\"", None, "{ outcome: differs, observed: \"o\", renamed: \"/b\" }")
            + _step(3, "click", "{ label: \"Basket\" }", None, "{ outcome: blocked, note: \"n\", gone: true }")
            + _step(4, "click", "{ label: \"Checkout\" }", None, "{ outcome: confirmed }")
            + _step(5, "click", "{ label: \"Coupon\" }", None, "{ outcome: blocked, note: \"n\", gone: true }")
            + _step(6, "click", "{ label: \"Delivery\" }")
            + _step(7, "click", "{ label: \"Express\" }", None, "{ outcome: blocked, note: \"n\", gone: true }")
            + _step(8, "click", "{ label: \"Gift wrap\" }", "{ kind: \"visible\", label: \"Help\" }",
                    "{ outcome: differs, observed: \"o\" }")
            + _step(9, "click", "{ label: \"Help\" }", None, "{ outcome: blocked, note: \"n\", gone: true }")
            + _step(10, "wait", "\"\"", None, "{ outcome: differs, observed: \"o\" }")
            + _step(11, "click", "{ label: \"Invoice\" }", "{ kind: \"visible\", label: \"Invoice\" }",
                    "{ outcome: blocked, note: \"n\", gone: true }")
            + _step(12, "wait", "\"\"", "{ kind: \"text\", text: \"HELP is open\" }")
            + _step(13, "select", "\"#size\"", None, "{ outcome: blocked, note: \"n\", gone: true }")
            + _step(14, "navigate", digest, None, "{ outcome: differs, observed: \"o\" }")
            + _step(15, "click", "{ label: \"Receipt\" }", None, "{ outcome: blocked, note: \"n\", gone: true }")
            + "captures:\n  - { slot: \"s3\", after_step: 3, shows: \"the basket\" }\n")
    kept = [{"n": 1, "why": "first", "by": None}, {"n": 3, "why": "capture", "by": None},
            {"n": 5, "why": "before", "by": None}, {"n": 7, "why": "before", "by": None},
            {"n": 9, "why": "expect", "by": 12}]
    last = [{"n": 15, "why": "capture", "by": None}]
    every = [kept[0], kept[1], kept[2], kept[3], {"n": 9, "why": "capture", "by": None},
             {"n": 11, "why": "capture", "by": None}] + last
    for name, capture, want, after in (("removable", "", kept, ()),
                                       ("null", "  - { slot: \"s9\", after_step: null }\n", kept + last, (None,)),
                                       ("tilde", "  - { slot: \"s9\", after_step: ~ }\n", kept + last, (None,)),
                                       ("empty", "  - slot: \"s9\"\n    after_step:\n", kept + last, (None,)),
                                       ("dq-empty", "  - { slot: \"s9\", after_step: \"\" }\n", kept + last, (None,)),
                                       ("sq-empty", "  - { slot: \"s9\", after_step: '' }\n", kept + last, (None,)),
                                       ("absent", "  - { slot: \"s9\", shows: \"the receipt\" }\n", kept + last,
                                        (None,)),
                                       ("no-step", "  - { slot: \"s9\", after_step: 99 }\n", kept + last, (99,)),
                                       ("a-step", "  - { slot: \"s9\", after_step: 14 }\n", kept, (14,)),
                                       ("escaped-step", "  - { slot: \"s9\", after_step: \"\\x31\\x34\" }\n", kept,
                                        (14,)),
                                       ("unreadable", "  - { slot: \"s9\", after_step: x }\n", every, (None,)),
                                       ("quoted-null", "  - { slot: \"s9\", after_step: \"null\" }\n", every,
                                        (None,))):
        top = os.path.join(tmp, name)
        _wput(top, data + capture)
        code, out, err = _wcall("walk-check", top)
        _eq((code, err), (0, ""), name)
        got = _obj(out)
        _eq(got["slots"], [{"slot": "s3", "after_step": 3}] + [{"slot": "s9", "after_step": a} for a in after],
            name + ": the slots")
        _eq(list(got)[-10:-4], ["renamed", "renamed_no_name", "renamed_untargetable", "gone", "retargetable",
                                "gone_kept"], name + ": after today's keys, the attestations' four after them")
        _eq({k: got[k] for k in ("renamed", "renamed_no_name", "renamed_untargetable", "gone", "retargetable",
                                 "gone_kept")},
            {"renamed": [2], "renamed_no_name": [], "renamed_untargetable": [], "gone": [1, 3, 5, 7, 9, 11, 15],
             "retargetable": [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 15], "gone_kept": want}, name)
        _eq(_wcheck(top)["outcomes"]["blocked"], [1, 3, 5, 7, 9, 11, 13, 15], name + ": every blocked step")


def case_walk_check_record_refuses_rename(tmp):
    """A record carrying renamed, or gone, is in a record's shape and out of its form, class, at the result's line;
    walk-check --record prints none of walk-check's four step keys; and walk-new --record and walk-append --record
    take no answer holding either, exit 2, the answer outside its class."""
    rec = _ec_record()
    for name, old, new in (("renamed", "observed: \"the panel is titled Line item details\" }",
                            "observed: \"the panel is titled Line item details\", renamed: \"Line item\" }"),
                           ("gone", "note: \"that screen is not one a customer reaches\" }",
                            "note: \"that screen is not one a customer reaches\", gone: true }")):
        data = rec.replace(old, new)
        _eq(data.count(new), 1, name + ": the fixture")
        top = os.path.join(tmp, name)
        _rput(top, data)
        line = next(k for k, ln in enumerate(data.split("\n"), 1) if new in ln)
        _eq(_rcheck(top), _rok([1, 2, 3], confirmed=[1], differs=[2], blocked=[3],
                               form={"state": "out", "line": line, "reason": "class"}), name)
    top = os.path.join(tmp, "new")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    for k, answer in enumerate(({"outcome": "differs", "observed": "o", "renamed": "x"},
                                {"outcome": "blocked", "note": "n", "gone": True})):
        code, out, err = _rnew(top, tmp, REC_SPEC, answer, "new-%d" % k)
        _refused(code, out, err, WHY_ANSWER)
        _true(not os.path.lexists(_rdir(top)), "walk-new --record: nothing made")
    top = os.path.join(tmp, "append")
    _rput(top, rec)
    for k, answer in enumerate(({"outcome": "differs", "observed": "o", "renamed": "x"},
                                {"outcome": "blocked", "note": "n", "gone": True})):
        code, out, err = _rappend(top, tmp, REC_STEP2, answer, name="append-%d" % k)
        _refused(code, out, err, WHY_ANSWER)
        _eq(_rget(top), rec.encode("utf-8"), "walk-append --record: untouched")


def case_walk_check_renamed_no_name(tmp):
    """M1: walk-check prints renamed_no_name, each retargetable step whose result holds a renamed that fails the name
    test walk-retarget applies -- no string as YAML reads it, not one line of at most 500 characters, blank, or in the
    digest class -- as it prints differs_no_observed, and leaves it out of renamed: "", null, ~, true, 12, a digest,
    501 characters and a name of format characters alone; a good name beside it stands in renamed. walk-retarget then
    refuses name, n that step, nothing written for either."""
    for k, value in enumerate(("\"\"", "null", "~", "true", "12", "\"sha256:" + "0" * 64 + "\"",
                               "\"" + "x" * 501 + "\"", "\"\\u200B\\u2060\\uFEFF\\u00AD\"")):
        data = (F7_HEAD + _step(1, "click", "{ label: \"Save\" }", None,
                                "{ outcome: differs, observed: \"o\", renamed: \"Store\" }")
                + _step(2, "click", "{ label: \"Close\" }", None,
                        "{ outcome: differs, observed: \"o\", renamed: %s }" % value))
        top = os.path.join(tmp, "n%d" % k)
        _wput(top, data)
        _eq(_wcheck(top), _wok([1, 2], differs=[1, 2], ret=[1, 2], renamed=[1], rnn=[2]), value[:20])
        before = _wstat(top)
        code, out, err = _wcall("walk-retarget", top)
        _eq((code, err, _obj(out)), (3, "", {"refused": "name", "line": None, "reason": None, "n": 2}), value[:20])
        _wuntouched(top, data, before, value[:20])


def case_walk_check_gone_word_edge(tmp):
    """M2, and the re-review's I-B: the gone test's expect condition finds the gone control's name, normalised, as a
    word where words are set apart -- no edge where a word character of the text meets one at the name's own edge,
    a word character an ASCII digit or a Latin, Greek or Cyrillic letter (_word_char) -- and anywhere else. So OK is
    not named in "Booking saved" or in a path /books, the gone step removable; it is named in "Click OK.", in a scalar
    "ok" and in "OK保存", the step kept, expect, by that step; a name holding punctuation, Save & close, is named by
    its whole, in "Then Save & close shows" and in "Save & Close", and not in "Save & closet"; a Greek and a Cyrillic
    name inside a longer word are not named; and in Japanese, Chinese, Korean and Thai, written with no space round
    the name, the name is named wherever it stands, so the gone step is kept, as before M2. _word_char is the rule,
    read from each character's category and name, over every code point; every word character is alphanumeric, so
    the runs WORD_RUN_RE finds hold them all, and [^\\W_] is str.isalnum; and a marked text holds a marked name
    exactly where the rule finds the name, over every text of up to four characters and every name of one or two,
    from a Latin letter, a digit, _, a space, a stop, a combining mark, a Han and a Cyrillic letter, and U+E000, the
    first mark."""
    _eq((WORD_SCRIPTS, WORD_RUN_RE.pattern, ASCII_RUN_RE.pattern), (("LATIN ", "GREEK ", "CYRILLIC "), r"[^\W_]+",
                                                                   r"[A-Za-z0-9]+"), "the classes")
    alnum = re.compile(r"[^\W_]")
    odd = []
    for c in range(0x110000):
        if 0xD800 <= c <= 0xDFFF:
            continue
        ch = chr(c)
        word = ch in "0123456789" or (ch.isalpha() and unicodedata.name(ch, "").split(" ")[0] in ("LATIN", "GREEK",
                                                                                                  "CYRILLIC"))
        if _word_char(ch) != word or (word and not ch.isalnum()) or (alnum.fullmatch(ch) is not None) != ch.isalnum():
            odd.append(c)
    _eq(odd, [], "_word_char is the rule, every word character alphanumeric, [^\\W_] str.isalnum")
    _eq([_word_char(ch) for ch in "aZ09\u00e9\u00df\u03a9\u0436"], [True] * 8, "word characters")
    _eq([_word_char(ch) for ch in "\u4fdd\u30dc\uc800\u0e1a\u0663_- \u0301\u2163\uff21"], [False] * 11,
        "edges: Han, kana, Hangul, Thai, an Arabic-Indic digit, _, -, a space, a combining mark, a Roman numeral and a "
        "fullwidth A")

    def edged(text, name):  # the rule, read directly
        return any(text.startswith(name, p)
                   and (p == 0 or not (_word_char(text[p - 1]) and _word_char(name[0])))
                   and (p + len(name) == len(text) or not (_word_char(name[-1]) and _word_char(text[p + len(name)])))
                   for p in range(len(text) - len(name) + 1))
    chars = ("a", "1", "_", " ", ".", "\u0301", "\u4fdd", "\u0436", "\ue000")
    texts = [""]
    for size in range(4):
        texts += ["".join(t) + c for t in texts if len(t) == size for c in chars]
    names = [c for c in chars] + [c + d for c in chars for d in chars]
    wrong = []
    for text in texts:
        marks = _word_marks(text)
        for name in names:
            got = not any(m in name for m in marks) and _word_marked(name, marks) in _word_marked(text, marks)
            if got != edged(text, name):
                wrong.append((text, name))
    _eq((len(texts), wrong[:3]), (7381, []), "the marked find is the rule")
    def text(t):
        return "{ kind: \"text\", text: \"%s\" }" % t
    save, ja = "\u4fdd\u5b58", "\u30dc\u30bf\u30f3\u304c\u8868\u793a\u3055\u308c\u308b"
    thai = "\u0e1a\u0e31\u0e19\u0e17\u0e36\u0e01"
    for k, (name, expect, kept) in enumerate((
            ("OK", text("Booking saved"), False),
            ("OK", "{ kind: \"url\", path: \"/books\" }", False),
            ("OK", text("Click OK."), True),
            ("OK", "\"ok\"", True),
            ("OK", text("OK" + save), True),
            ("Save & close", text("Then Save & close shows"), True),
            ("Save & close", text("Save & Close"), True),
            ("Save & close", text("Save & closet"), False),
            ("\u03bb\u03bf\u03b3\u03bf\u03c3", text("\u03b4\u03b9\u03b1\u03bb\u03bf\u03b3\u03bf\u03c3"), False),
            ("\u043a\u043d\u043e\u043f\u043a\u0430", text("\u043a\u043d\u043e\u043f\u043a\u0430\u043c\u0438"), False),
            (save, text(save + ja), True),
            (save, text(save + "\u3092\u30af\u30ea\u30c3\u30af\u3059\u308b\u3068\u5b8c\u4e86"), True),
            (save, text("\u70b9\u51fb" + save + "\u6309\u94ae"), True),
            ("\uc800\uc7a5", text("\uc800\uc7a5\uc744 \ub204\ub974\uba74 \uc644\ub8cc"), True),
            (thai, text("\u0e01\u0e14\u0e1b\u0e38\u0e48\u0e21" + thai + "\u0e41\u0e25\u0e49\u0e27"), True))):
        data = (F7_HEAD + _step(1, "click", "{ label: \"Open\" }", None, "{ outcome: differs, observed: \"o\" }")
                + _step(2, "click", "{ label: \"%s\" }" % name, None, "{ outcome: blocked, note: \"n\", gone: true }")
                + _step(3, "wait", "\"\"", expect, "{ outcome: confirmed }"))
        top = os.path.join(tmp, "e%d" % k)
        _wput(top, data)
        got = _wcheck(top)
        _eq((got["gone"], got["gone_kept"]), ([2], [{"n": 2, "why": "expect", "by": 3}] if kept else []),
            "%s in %s" % (name, expect))


def case_walk_invisible_text(tmp):
    """M4: a text of whitespace and format characters alone -- Unicode category Cf -- is blank. An observed text, a
    note, a renamed and a basis of only U+200B, only U+FEFF or only U+00AD are each the answer outside its class,
    exit 2, nothing written; and walk-check reads a recorded observed, note or basis of such characters alone as no
    text. A text holding a format character among others is written with each one escaped, \\uXXXX, or \\UXXXXXXXX
    above U+FFFF, never raw, and read back equal, by walk-record for a step's and an entry's answer alike. And, the
    re-review's M-c, every other text a walk verb holds to "more than whitespace" is held so too: walk-new refuses an
    environment, a capture's shows and an attestation entry's claim or why of format characters alone, exit 2,
    nothing made, and walk-check --record refuses a --covers entry whose uncoverable why is one, exit 2."""
    for k, ch in enumerate(("\u200b", "\ufeff", "\u00ad")):
        for key, answer in (("observed", {"outcome": "differs", "observed": ch * 3}),
                            ("note", {"outcome": "blocked", "note": ch}),
                            ("renamed", {"outcome": "differs", "observed": "o", "renamed": ch + " " + ch})):
            _record_refused(tmp, answer, "inv-%d-%s" % (k, key))
        top = os.path.join(tmp, "basis-%d" % k)
        data = ATT_HEAD + "attestations:\n" + _att_entry(1, "\"c\"")
        _wput(top, data)
        before = _wstat(top)
        code, out, err = _wcall("walk-record", top, "--attestation", "1", "--answer",
                                _json_file(tmp, {"outcome": "attested", "basis": ch}, "basis.json"))
        _refused(code, out, err, WHY_ANSWER)
        _wuntouched(top, data, before, "basis %r" % ch)
    data = (F7_HEAD + _step(1, "wait", "\"\"", "{ kind: \"visible\" }", "{ outcome: differs, observed: \"\\u200B\" }")
            + _step(2, "wait", "\"\"", "{ kind: \"visible\" }", "{ outcome: blocked, note: \"\\uFEFF \\u00AD\" }")
            + "attestations:\n" + _att_entry(1, "\"c\"", result="{ outcome: attested, basis: \"\\u2060\" }"))
    _eq(_wshape(tmp, data, "read"), _wok([1, 2], differs=[1], blocked=[2], dno=[1], bnn=[2], atts=[1],
                                         attested=[1], anb=[1]), "read as no text")
    text = "a\u200bb\ufeffc\u00add\u2060e\U000E0001f"
    _eq(_dq(text), "\"a\\u200Bb\\uFEFFc\\u00ADd\\u2060e\\U000E0001f\"", "_dq escapes each format character")
    _eq(_dq_text(_dq(text)), text, "and reads it back")
    top = os.path.join(tmp, "among")
    _wput(top, _ec_example())
    code, out, err = _record(top, 2, {"outcome": "differs", "observed": text, "renamed": "Add" + text}, tmp)
    _eq((code, err), (0, ""), "a step's answer among text")
    raw = _wget(top).decode("utf-8")
    _true(not any(unicodedata.category(c) == "Cf" for c in raw), "no format character raw in the file")
    r = next(s for s in read_walk(_wget(top)).steps if s.n == 2).result
    _eq((_yaml_text(r.observed.kind, r.observed.text), _yaml_text(r.renamed.kind, r.renamed.text)),
        (text, "Add" + text), "read back equal")
    _eq(_wcheck(top)["renamed"], [2], "a name holding text and format characters is a name")
    top = os.path.join(tmp, "among-basis")
    _wput(top, ATT_HEAD + "attestations:\n" + _att_entry(1, "\"c\""))
    code, out, err = _wcall("walk-record", top, "--attestation", "1", "--answer",
                            _json_file(tmp, {"outcome": "attested", "basis": text}, "basis.json", ascii=False))
    _eq((code, err), (0, ""), "an entry's basis among text")
    raw = _wget(top).decode("utf-8")
    _true(not any(unicodedata.category(c) == "Cf" for c in raw), "basis: no format character raw in the file")
    r = read_walk(_wget(top)).attestations[0].result
    _eq(_yaml_text(r.basis.kind, r.basis.text), text, "basis: read back equal")
    top = os.path.join(tmp, "new")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    shows = {"slot": "s1", "after_step": 1, "shows": "\u200b\u200b", "image": "docs/a.png"}
    for name, spec in (("environment", dict(NEW_SPEC, environment="\u200b")),
                       ("shows", dict(NEW_SPEC, captures=[shows])),
                       ("claim", dict(NEW_SPEC, attestations=[_att("\u200b")])),
                       ("why", dict(NEW_SPEC, attestations=[_att("c", why="\ufeff\u00ad")]))):
        code, out, err = _wnew(top, tmp, spec, "blank-" + name)
        _refused(code, out, err, WHY_STEPS_FILE)
        _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)),
              "walk-new, a blank %s: nothing made" % name)
    top = os.path.join(tmp, "covers")
    _rput(top, _ec_record())
    covers = _json_file(tmp, {"steps": [REC_SPEC["steps"][0]], "coverage": [{"line": 1, "uncoverable": "\u2060"}]},
                        "covers.json")
    code, out, err = _rcall("walk-check", top, "--covers", covers)
    _refused(code, out, err, WHY_COVERS)


def case_walk_check_renamed_untargetable(tmp):
    """The re-review's N-c: walk-check lists in renamed_untargetable each step whose result holds a renamed and which
    is not retargetable -- a select step's string target, a mapping holding no label -- a renamed recorded by hand,
    which no verb writes; renamed never lists such a step, and walk-retarget, called for another step's rename,
    leaves it as it stands and gives it no entry."""
    data = (F7_HEAD
            + _step(1, "select", "\"#size\"", "{ kind: \"selected\" }",
                    "{ outcome: differs, observed: \"o\", renamed: \"#s\" }")
            + _step(2, "click", "{ name: \"Add\" }", "{ kind: \"visible\" }",
                    "{ outcome: differs, observed: \"o\", renamed: \"Add it\" }")
            + _step(3, "navigate", "\"/a\"", "{ kind: \"visible\" }",
                    "{ outcome: differs, observed: \"o\", renamed: \"/b\" }"))
    top = os.path.join(tmp, "top")
    _wput(top, data)
    _eq(_wcheck(top), _wok([1, 2, 3], differs=[1, 2, 3], ret=[3], renamed=[3], run=[1, 2]))
    want = data.replace("    target: \"/a\"\n", "    target: \"/b\"\n")
    code, out, err = _wcall("walk-retarget", top)
    _eq((code, err, _obj(out)), (0, "", {"retargets": [_rt(3, [_line_of(want, "    target: \"/b\"")])],
                                         "ambiguous": [], "blob": _blob_of(want.encode("utf-8"))}))
    _eq(_wget(top).decode("utf-8"), want, "the two untargetable steps as they stand")


def case_record_older_format_characters(tmp):
    """The re-review's M-b: an interactive capture's record that a release before 1.55.0 wrote, holding a format
    character other than a bidirectional control raw inside a typed text -- U+200B in an observed text, U+00AD in the
    environment -- is in its form, that being the older layout of the line a walk verb writes, as the escaped one is;
    the same record holding a text of U+200B alone, an observed text or the environment, is out of its form at that
    line, class, an invisible text being no text; and one holding U+202E raw is still out of its form, rewrite."""
    rec = _ec_record()
    obs = "    result: { outcome: differs, observed: \"the panel is titled Line item details\" }"
    env = "  environment: \"staging\""
    _eq((rec.count(obs + "\n"), rec.count(env + "\n")), (1, 1), "the fixture")
    for name, old, new, form, dno in (
            ("among", obs, obs.replace("is titled", "is ti\u200btled"), None, ()),
            ("among-env", env, "  environment: \"stag\u00ading\"", None, ()),
            ("escaped", obs, obs.replace("is titled", "is ti\\u200Btled"), None, ()),
            ("only", obs, "    result: { outcome: differs, observed: \"\u200b\" }", "class", (2,)),
            ("env-only", env, "  environment: \"\u200b\"", "class", ()),
            ("bidi", obs, obs.replace("is titled", "is ti\u202etled"), "rewrite", ())):
        data = rec.replace(old + "\n", new + "\n")
        top = os.path.join(tmp, name)
        _rput(top, data)
        want = _rok([1, 2, 3], confirmed=[1], differs=[2], blocked=[3],
                    form=form and {"state": "out", "line": _line_of(data, new), "reason": form})
        want["differs_no_observed"] = list(dno)
        _eq(_rcheck(top), want, name)


# The one line every program of the commands that holds a person's or an agent's text to "more than whitespace"
# defines its blank test by: _blank's rule, copied, which case_blank_text_copies_pinned holds to _blank.
BLANK_TEXT_DEF = ('def blank_text(v): return all(c.isspace() or unicodedata.category(c) == "Cf" for c in v)'
                  '   # the blank test of backlog-lines.py, _blank')


def case_blank_text_copies_pinned(tmp):
    """The re-review's M-c: each program of docs-verify.md, docs-capture.md and backlog-run.md that tests a person's or
    an agent's text for more than whitespace -- the answer tests, the composer's return tests, the coverage test, the
    roles, environment and capture-line tests, the notes forms, and backlog-run.md section 14's settle -- defines
    blank_text by one line, BLANK_TEXT_DEF, stripped of its indent: three in docs-verify.md, ten in docs-capture.md and
    one in backlog-run.md, each its program's own, inside a python3 -I -X utf8 -c program, each program importing
    unicodedata; that line, run, is _blank on whitespace, U+200B, U+2060, U+FEFF, U+00AD, U+202E, U+E0001, an empty
    text, and text among them. So no copy drifts from the rule."""
    for path, want in ((DV_PATH, 3), (DC_PATH, 10), (BR_PATH, 1)):
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        lines = [ln.strip() for ln in text.split("\n")]
        _eq(lines.count(BLANK_TEXT_DEF), want, "%s defines blank_text %d times" % (os.path.basename(path), want))
        _eq(text.count("def blank_text("), want, "%s: no other definition" % os.path.basename(path))
        lead, pos = INLINE_LEAD, 0
        for _ in range(want):
            at = text.index(BLANK_TEXT_DEF, pos)
            start = text.rfind(lead, 0, at)
            program = text[start + len(lead):text.index("'", at)]
            _true("'" not in text[start + len(lead):at], "blank_text stands inside a python3 -I -X utf8 -c program")
            _true(re.search(r"^\s*import [a-z, ]*\bunicodedata\b", program, re.M) is not None,
                  "its program imports unicodedata")
            pos = at + 1
    space = {"unicodedata": unicodedata}
    exec(BLANK_TEXT_DEF, space)
    for text in ("", " \t", "\u200b", "\u2060\ufeff", "\u00ad ", "\u202e", "\U000e0001", "a", "a\u200b", " x "):
        _eq(space["blank_text"](text), _blank(text), "blank_text is _blank on %r" % text)


def case_walk_rename_name_text(tmp):
    """RF5: a name holding ", #, ": ", a leading -, a backslash, non-ASCII, a bidirectional control or another format
    character among text is recorded as renamed, read back in shape by the script's own reader as that name, and
    retargeted exactly -- a label and a route alike."""
    for k, name in enumerate(("Say \"hi\"", "#5 item", "Key: value", "- leading dash", "\u00dcn\u00efc\u00f6d\u00e9 "
                              "\u540d\u524d \u2713", "a: b # c \"d\" \\ e", "x\u202ey", "-", "Sa\u200bve\u00ad",
                              "\ufeffNext \U000e0001")):
        for n in (1, 2):
            top = os.path.join(tmp, "%d-%d" % (k, n))
            _wput(top, _ec_example())
            code, out, err = _record(top, n, {"outcome": "differs", "observed": "o", "renamed": name}, tmp)
            _eq((code, err), (0, ""), "%r: recorded" % name)
            _eq(_wcheck(top)["renamed"], [n], "%r: read back in shape" % name)
            w = read_walk(_wget(top))
            r = next(s for s in w.steps if s.n == n).result.renamed
            _eq(_yaml_text(r.kind, r.text), name, "%r: the renamed, as YAML reads it" % name)
            code, out, err = _wcall("walk-retarget", top)
            _eq((code, err), (0, ""), "%r: retargeted" % name)
            _eq(_wcheck(top)["shape"], "ok", "%r: in shape" % name)
            s = next(s for s in read_walk(_wget(top)).steps if s.n == n)
            value = s.keys["target"].value
            if n == 2:
                value = dict(_flow_pairs(value.text))["label"]
            _eq(_yaml_text(value.kind, value.text), name, "%r: the target, as YAML reads it" % name)


# ---- the attestations: a claim no walk step can observe (F8) ----

ATTEST_LEAD = "**The attestations.**"
# The phrases EC section 4's paragraph *The attestations* names its verbs by, each at least once.
ATTEST_VERBS = ("`walk-new`", "`walk-attest --from`", "`walk-attest --prune --keep`",
                "`walk-record --attestation <n>`", "`walk-stamp`", "`walk-check`", "`--claims <file>`",
                "`walk-append`")
ATT_HEAD = F7_HEAD + _step(1, "wait", "\"\"", "{ kind: \"visible\" }")  # eight lines, one step, retargetable by none
STEPLESS = "walkthrough:\n  id: W-001\n  unit: U-001\nsteps: []\n"
# Texts that must be written and read back exactly: ", #, ": ", a leading -, non-ASCII, a bidirectional control and \.
ATT_TEXTS = ("Say \"hi\"", "#5 item", "Key: value", "- leading dash", "Ünïcödé 名前",
             "x\u202ey", "a \\ b")


def _att_entry(n, claim, cls="rationale", why="\"no step observes a reason\"", result=None, dash=2, col=4, line="12"):
    """An attestation entry's lines: `- n: <n>` at `dash`, then claim, line, class, why and, where given, result at
    `col`, each given as the text after its `key: ` -- an empty one leaving the key alone, and one opening with a line
    feed a block under it; line None leaves line out. line's default is _att's, so an entry _att gives walk-attest or
    walk-new is written as this one."""
    pad = " " * col
    lines = " " * dash + "-" + " " * (col - dash - 1) + "n: %d\n" % n
    for key, value in (("claim", claim), ("line", line), ("class", cls), ("why", why), ("result", result)):
        if value is not None:
            lines += pad + key + ":" + ("" if not value or value.startswith("\n") else " ") + value + "\n"
    return lines


def _att(claim, cls="rationale", why="no step observes a reason", line=12):
    return {"claim": claim, "line": line, "class": cls, "why": why}


def _attest(top, tmp, entries, name="attest.json", wid="W-001"):
    return _wcall("walk-attest", top, "--from", _json_file(tmp, {"attestations": entries}, name, False), wid=wid)


def _prune(top, tmp, keep, name="keep.json"):
    return _wcall("walk-attest", top, "--prune", "--keep", _json_file(tmp, {"keep": keep}, name))


def _arecord(top, n, answer, tmp, name="answer.json", wid="W-001"):
    return _wcall("walk-record", top, "--attestation", str(n), "--answer", _json_file(tmp, answer, name, False),
                  wid=wid)


def _att_texts(top, key):
    """Each attestation entry's `key` value as YAML reads it, read back by the script's own reader."""
    return [_yaml_text(a.keys[key].value.kind, a.keys[key].value.text) for a in read_walk(_wget(top)).attestations]


STEPLESS_SPEC = {"unit": "U-003", "role": "customer", "environment": "staging", "preconditions": [], "steps": [],
                 "attestations": [_att("Orders are kept seven years.", line=3),
                                  _att("An email is sent.", "off-screen", "it leaves the screens", 9)]}
STEPLESS_ADDED = (_att_entry(1, "\"Orders are kept seven years.\"", line="3")
                  + _att_entry(2, "\"An email is sent.\"", "off-screen", "\"it leaves the screens\"", line="9"))


def case_walk_attest_append(tmp):
    """walk-attest --from appends its entries numbered after the last entry, each dash at the entries' indent and each
    key at the last entry's key indent, and, where the walkthrough holds none, numbered from 1 in walk-new's form --
    dash at two spaces, keys at four: under a new attestations: after the last line, as the walkthrough's last key;
    after an attestations: with nothing under it; or under attestations: [], which becomes attestations:, a trailing
    comment kept after it. Each claim and why is written as walk-record writes a text and read back as given,
    ATT_TEXTS among them, and each line, --from's, plain, on its own line after claim and before class; every other
    byte is kept, a CRLF file's new lines CRLF, the one holding line among them, and a last line with no line ending
    gaining one, and it prints the numbers and the walkthrough's blob after the write. It refuses, exit 3, nothing
    written and no git run, in this order: shape, class (an entry whose class is not rationale, off-screen or timing),
    too-many-steps (a number past 999,999,999); a --from outside its class -- an entry lacking line, or holding one
    that is no JSON integer from 1 to 999,999,999, a boolean among them, included -- is exit 2, nothing written and no
    git run; a flag missing, twice or outside its class, exit 2, nothing read."""
    for name, eol in (("lf", "\n"), ("crlf", "\r\n")):
        top = os.path.join(tmp, name)
        _wput(top, _ec_example().replace("\n", eol))
        code, out, err = _attest(top, tmp, STEPLESS_SPEC["attestations"])
        want = _prot(_ec_example() + "attestations:\n" + STEPLESS_ADDED).replace("\n", eol).encode("utf-8")
        _eq((code, err, _obj(out)), (0, "", {"appended": [1, 2], "blob": _blob_of(want)}), name)
        _eq(_wget(top), want, name + ": a new attestations: after the last line, every other byte kept")
        _eq(_wcheck(top), _wok([1, 2], slots=EC_SLOTS, ret=[1, 2], atts=[1, 2]), name)
        for claim, line in (("Orders are kept seven years.", 3), ("An email is sent.", 9)):
            _true(("    claim: \"%s\"%s    line: %d%s    class: " % (claim, eol, line, eol)).encode("utf-8")
                  in _wget(top), "%s: line %d, --from's, after claim and before class, ending %r" % (name, line, eol))
    top = os.path.join(tmp, "no-eol")
    _wput(top, ATT_HEAD[:-1])
    code, out, err = _attest(top, tmp, STEPLESS_SPEC["attestations"][:1])
    _eq((code, err), (0, ""), "no-eol")
    _eq(_wget(top), _prot(ATT_HEAD + "attestations:\n"
                          + _att_entry(1, "\"Orders are kept seven years.\"", line="3")).encode("utf-8"),
        "no-eol: the last line gains its line ending")
    for name, block, opener in (("flow", "attestations: []\n", "attestations:\n"),
                                ("null", "attestations:\n", "attestations:\n"),
                                ("comment", "attestations: []   # by hand  \n", "attestations: # by hand  \n"),
                                ("null-comment", "attestations: # by hand\n", "attestations: # by hand\n")):
        top = os.path.join(tmp, name)
        _wput(top, ATT_HEAD + block + "captures: []\n")
        code, out, err = _attest(top, tmp, STEPLESS_SPEC["attestations"])
        want = _prot(ATT_HEAD + opener + STEPLESS_ADDED + "captures: []\n").encode("utf-8")
        _eq((code, err, _obj(out)), (0, "", {"appended": [1, 2], "blob": _blob_of(want)}), name)
        _eq(_wget(top), want, name + ": numbered from 1, in walk-new's form")
        _eq(_wcheck(top), _wok([1], atts=[1, 2]), name + ": in shape")
    odd = (ATT_HEAD + "attestations:\n"
           + _att_entry(1, "'one'", result="{ outcome: attested, basis: \"b\" }", dash=4, col=8)
           + _att_entry(3, "\"three\"", dash=4, col=8) + "    # by hand\ncaptures: []\n")
    top = os.path.join(tmp, "after")
    _wput(top, odd)
    code, out, err = _attest(top, tmp, [_att("four", "timing", "a speed")])
    want = _prot(odd.replace("    # by hand\n", _att_entry(4, "\"four\"", "timing", "\"a speed\"", dash=4, col=8)
                             + "    # by hand\n")).encode("utf-8")
    _eq((code, err, _obj(out)), (0, "", {"appended": [4], "blob": _blob_of(want)}), "after the last entry")
    _eq(_wget(top), want, "after the last entry, at its indents, numbered after it")
    _eq(_wcheck(top), _wok([1], atts=[1, 3, 4], attested=[1]), "after the last entry")
    top = os.path.join(tmp, "texts")
    _wput(top, ATT_HEAD)
    lines = [1, 999999999] + list(range(20, 20 + len(ATT_TEXTS) - 2))
    code, out, err = _attest(top, tmp, [_att(t, "rationale", t, k) for t, k in zip(ATT_TEXTS, lines)], "texts.json")
    _eq((code, err), (0, ""), "texts")
    _eq((_att_texts(top, "claim"), _att_texts(top, "why")), (list(ATT_TEXTS), list(ATT_TEXTS)),
        "each claim and why, as YAML reads it")
    _eq([(a.keys["line"].value.kind, a.keys["line"].value.text) for a in read_walk(_wget(top)).attestations],
        [("plain", str(k)) for k in lines], "each line, --from's, plain: 1 and 999,999,999 among them")
    data = ATT_HEAD + "attestations:\n" + _att_entry(999999999, "\"last\"")
    top = os.path.join(tmp, "refused")
    _wput(top, data)
    before = _wstat(top)
    for k, (entries, why) in enumerate((([_att("c", "other-role")], "class"),
                                        ([_att("c"), _att("c", "precondition")], "class"),
                                        ([_att("c", "Rationale")], "class"), ([_att("c", "")], "class"),
                                        ([_att("c")], "too-many-steps"))):
        code, out, err = _attest(top, tmp, entries, "refused-%d.json" % k)
        _eq((code, err, _obj(out)), (3, "", {"refused": why, "line": None, "reason": None}), "refused %d" % k)
        _wuntouched(top, data, before, "refused %d" % k)
        _eq(_IO["git"], 0, "refused %d: no git run" % k)
    bad = ATT_HEAD + "attestations:\n  - n: 1\n    claim: \"c\"\n    line: 4\n"
    shape = os.path.join(tmp, "shape")
    _wput(shape, bad)
    code, out, err = _attest(shape, tmp, [_att("c", "other-role")], "shape.json")
    _eq((code, err, _obj(out)), (3, "", {"refused": "shape", "line": ATT_HEAD.count("\n") + 2,
                                         "reason": "attestation"}), "shape, before class")
    _eq((_wget(shape), _IO["writes"], _IO["git"]), (bad.encode("utf-8"), 0, 0), "shape: nothing written, no git")
    no_line = {k: v for k, v in _att("c").items() if k != "line"}
    for k, spec in enumerate(({"attestations": []}, {"attestations": [_att("c")] * (STEPS_CAP + 1)}, {},
                              {"attestations": [_att("c")], "steps": []},
                              {"attestations": [{"claim": "c", "line": 12, "class": "rationale"}]},
                              {"attestations": [dict(_att("c"), n=1)]}, {"attestations": [_att("")]},
                              {"attestations": [_att(" \t")]}, {"attestations": [_att("x" * (STEP_TEXT_CAP + 1))]},
                              {"attestations": [_att("a\nb")]}, {"attestations": [_att("c", why="")]},
                              {"attestations": [_att("c", 5)]}, {"attestations": [_att("c", None)]},
                              {"attestations": [_att(7)]}, {"attestations": _att("c")}, [_att("c")],
                              {"attestations": [_att("c"), no_line]}, {"attestations": [_att("c", line=0)]},
                              {"attestations": [_att("c", line=-3)]}, {"attestations": [_att("c", line="12")]},
                              {"attestations": [_att("c", line=True)]}, {"attestations": [_att("c", line=12.0)]},
                              {"attestations": [_att("c", line=1000000000)]},
                              {"attestations": [_att("c", line=None)]})):
        code, out, err = _wcall("walk-attest", top, "--from", _json_file(tmp, spec, "bad-%d.json" % k))
        _refused(code, out, err, WHY_STEPS_FILE)
        _wuntouched(top, data, before, "--from %d" % k)
        _eq(_IO["git"], 0, "--from %d: no git run" % k)
    _eq(_blob_of(_wget(top)), _blob_of(data.encode("utf-8")), "--from refused: the walkthrough's blob unchanged")
    src = _json_file(tmp, {"attestations": [_att("c")]}, "src.json")
    for args, why in ((["--from", "relative.json"], WHY_STEPS_PATH), ([], WHY_USAGE),
                      (["--from", src, "--record"], WHY_USAGE), (["--from", src, "--from", src], WHY_USAGE),
                      (["--from", src, "--n", "1"], WHY_USAGE), (["--from", src, "--prune"], WHY_USAGE)):
        code, out, err = _wcall("walk-attest", top, *args)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (args,))


def case_walk_attested_reads_back(tmp):
    """_attested, the read-back walk-new and walk-attest make of the attestation entries they are about to write,
    catches each key written wrong: with _att_lines wrapped to write one key of each entry wrong -- its line one off,
    another class of ATTEST_CLASSES, or its claim or its why with one character changed, the walkthrough still in
    shape -- walk-new and walk-attest each exit 2, WHY_INTERNAL, nothing written: walk-new makes no walkthrough, and
    walk-attest leaves the walkthrough's bytes as they were. Unwrapped, each writes."""
    real = _att_lines

    def one_off(v):  # the text with its last character changed
        return v[:-1] + ("y" if v[-1] == "x" else "x")
    wrong = {"line": lambda v: v + 1, "class": lambda v: ATTEST_CLASSES[(ATTEST_CLASSES.index(v) + 1) % 3],
             "claim": one_off, "why": one_off}
    spec = dict(STEPLESS_SPEC)
    for key, change in sorted(wrong.items()):
        def writing(n, entry, dash, col, eol, change=change, key=key):
            return real(n, dict(entry, **{key: change(entry[key])}), dash, col, eol)
        new = os.path.join(tmp, "new-" + key)
        os.makedirs(os.path.join(new, BACKLOG_DIR))
        refused = (2, "", "backlog-lines: not run (%s)\n" % WHY_INTERNAL)
        code, out, err = _with("_att_lines", writing, lambda: _wnew(new, tmp, spec, "new-" + key, wid="U-003"))
        _eq((code, out, err), refused, "walk-new, %s written wrong: exit 2" % key)
        _eq(_IO["writes"], 0, "walk-new, %s written wrong: nothing written" % key)
        _true(not os.path.lexists(_wpath(new, "U-003")), "walk-new, %s written wrong: no walkthrough" % key)
        top = os.path.join(tmp, "attest-" + key)
        _wput(top, _ec_example())
        before = _wget(top)
        code, out, err = _with("_att_lines", writing, lambda: _attest(top, tmp, STEPLESS_SPEC["attestations"],
                                                                      "attest-%s.json" % key))
        _eq((code, out, err), refused, "walk-attest, %s written wrong: exit 2" % key)
        _eq((_IO["writes"], _wget(top)), (0, before), "walk-attest, %s written wrong: the bytes unchanged" % key)
    new = os.path.join(tmp, "new")
    os.makedirs(os.path.join(new, BACKLOG_DIR))
    code, out, err = _wnew(new, tmp, spec, "new", wid="U-003")
    _eq((code, err), (0, ""), "walk-new, unwrapped, writes")
    top = os.path.join(tmp, "attest")
    _wput(top, _ec_example())
    code, out, err = _attest(top, tmp, STEPLESS_SPEC["attestations"])
    _eq((code, err), (0, ""), "walk-attest, unwrapped, writes")


def case_walk_attest_never_rewrites(tmp):
    """An append never rewrites or renumbers an entry: each entry that stands -- quoted otherwise than walk-attest
    writes, answered in flow form or in block form, a comment among its lines -- and every line before the block and
    after it stand byte for byte, the new entry after the last; and the same claim appended again is a new entry,
    numbered after it, the first append's bytes kept."""
    block = (_att_entry(1, "'Kept ''seven'' years'", why="a plain reason",
                        result="{ outcome: attested, basis: \"checked\" }")
             + "    # asked on the last walk\n"
             + _att_entry(2, "\"An \\\"email\\\" is sent\"", "off-screen", "'it leaves the screens'",
                          result="\n      outcome: differs\n      observed: \"no email\""))
    head = ATT_HEAD.replace("    expect: { kind: \"visible\" }\n",
                            "    expect: { kind: \"visible\" }\n    result: { outcome: confirmed }\n")
    tail = "captures: []\n# the end\n"
    top = os.path.join(tmp, "top")
    _wput(top, head + "attestations:\n" + block + tail)
    code, out, err = _attest(top, tmp, [_att("A new claim")])
    first = _prot(head + "attestations:\n" + block) + _att_entry(3, "\"A new claim\"")
    tail = _prot(tail)
    _eq((code, err, _obj(out)), (0, "", {"appended": [3], "blob": _blob_of((first + tail).encode("utf-8"))}),
        "appended")
    _eq(_wget(top), (first + tail).encode("utf-8"), "every entry that stands kept, byte for byte")
    code, out, err = _attest(top, tmp, [_att("A new claim")], "again.json")
    want = first + _att_entry(4, "\"A new claim\"") + tail
    _eq((code, err, _obj(out)), (0, "", {"appended": [4], "blob": _blob_of(want.encode("utf-8"))}), "again")
    _eq(_wget(top), want.encode("utf-8"), "a new entry, the first append's bytes kept")
    _eq(_wcheck(top), _wok([1], confirmed=[1], atts=[1, 2, 3, 4], attested=[1], adiffers=[2]), "read back")


def case_walk_attest_prune(tmp):
    """walk-attest --prune --keep removes each entry --keep does not name -- its lines from its dash to its last line
    that is neither blank nor a comment -- every other byte kept, LF or CRLF, the entries it keeps unchanged and
    keeping their numbers, and prints the numbers it removed, in file order, and the blob after the write; where it
    removes none it writes nothing, the blob the walkthrough's as it stands; where it removes every entry,
    attestations: stands with nothing under it, in shape. It refuses, exit 3, nothing written and no git run: shape,
    then keep (a number naming no entry); a --keep file outside its class, or a flag missing, twice or outside its
    class, is exit 2."""
    e1 = _att_entry(1, "\"one\"", result="{ outcome: attested, basis: \"b\" }")
    e2 = _att_entry(2, "\"two\"")
    e3 = _att_entry(3, "\"three\"", "timing", "\"a speed\"", result="\n      outcome: blocked\n      note: \"n\"")
    e4 = _att_entry(4, "\"four\"", result="{ outcome: differs, observed: \"o\" }")
    data = ATT_HEAD + "attestations:\n" + e1 + e2 + "  # between\n" + e3 + e4 + "captures: []\n"
    kept = ATT_HEAD + "attestations:\n" + e1 + "  # between\n" + e3 + "captures: []\n"
    for name, eol in (("lf", "\n"), ("crlf", "\r\n")):
        top = os.path.join(tmp, name)
        _wput(top, data.replace("\n", eol))
        code, out, err = _prune(top, tmp, [3, 1])
        want = kept.replace("\n", eol).encode("utf-8")
        _eq((code, err, _obj(out)), (0, "", {"pruned": [2, 4], "blob": _blob_of(want)}), name)
        _eq(_wget(top), want, name + ": the entries --keep does not name removed, the rest unchanged")
        _eq(_wcheck(top), _wok([1], atts=[1, 3], attested=[1], ablocked=[3]), name)
        before = _wstat(top)
        code, out, err = _prune(top, tmp, [1, 3], "again.json")
        _eq((code, err, _obj(out)), (0, "", {"pruned": [], "blob": _blob_of(want)}), name + ": none to remove")
        _eq((_wget(top), _wstat(top), _IO["writes"]), (want, before, 0), name + ": none to remove, nothing written")
    top = os.path.join(tmp, "all")
    _wput(top, data)
    code, out, err = _prune(top, tmp, [])
    want = (ATT_HEAD + "attestations:\n  # between\ncaptures: []\n").encode("utf-8")
    _eq((code, err, _obj(out)), (0, "", {"pruned": [1, 2, 3, 4], "blob": _blob_of(want)}), "every entry")
    _eq(_wget(top), want, "every entry: attestations: stands, with nothing under it")
    _eq(_wcheck(top), _wok([1]), "every entry: in shape, none left")
    top = os.path.join(tmp, "none")
    _wput(top, ATT_HEAD)
    before = _wstat(top)
    code, out, err = _prune(top, tmp, [])
    _eq((code, err, _obj(out)), (0, "", {"pruned": [], "blob": _blob_of(ATT_HEAD.encode("utf-8"))}), "no block")
    _wuntouched(top, ATT_HEAD, before, "no block")
    top = os.path.join(tmp, "refused")
    _wput(top, data)
    before = _wstat(top)
    for k, keep in enumerate(([1, 9], [5], [999999999])):
        code, out, err = _prune(top, tmp, keep, "refused-%d.json" % k)
        _eq((code, err, _obj(out)), (3, "", {"refused": "keep", "line": None, "reason": None}), "keep %r" % keep)
        _wuntouched(top, data, before, "keep %r" % keep)
        _eq(_IO["git"], 0, "keep %r: no git run" % keep)
    bad = ATT_HEAD + "attestations:\n" + e1 + e1
    shape = os.path.join(tmp, "shape")
    _wput(shape, bad)
    code, out, err = _prune(shape, tmp, [9], "shape.json")
    _eq((code, err, _obj(out)), (3, "", {"refused": "shape", "line": ATT_HEAD.count("\n") + 2 + e1.count("\n"),
                                         "reason": "attestation"}), "shape: a number not above the one before it")
    _eq((_wget(shape), _IO["writes"], _IO["git"]), (bad.encode("utf-8"), 0, 0), "shape: nothing written, no git")
    for k, spec in enumerate(({"keep": [0]}, {"keep": ["1"]}, {"keep": [True]}, {"keep": [1, 1]}, {"keep": [1.0]},
                              {"keep": [-1]}, {"keep": [1000000000]}, {"keep": 1}, {}, {"keep": [], "n": 1}, [1])):
        code, out, err = _wcall("walk-attest", top, "--prune", "--keep", _json_file(tmp, spec, "bad-%d.json" % k))
        _refused(code, out, err, WHY_KEEP)
        _wuntouched(top, data, before, "--keep %d" % k)
    keep = _json_file(tmp, {"keep": [1]}, "args.json")
    for args, why in ((["--prune", "--keep", "relative.json"], WHY_KEEP_PATH), (["--keep", keep], WHY_USAGE),
                      (["--prune"], WHY_USAGE), (["--prune", "--keep", keep, "--from", keep], WHY_USAGE),
                      (["--prune", "--prune", "--keep", keep], WHY_USAGE),
                      (["--prune", "--keep", keep, "--keep", keep], WHY_USAGE)):
        code, out, err = _wcall("walk-attest", top, *args)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (args,))


def case_walk_record_attestation(tmp):
    """walk-record --attestation <n> writes an entry's answer -- attested with its basis, differs with its observed
    text, blocked with its note -- as `result: { outcome: <o>, <key>: "<e>" }` at the entry's key indent, in place of
    its result and the lines under it, or else after its last line that is neither blank nor a comment; every other
    byte is kept, a step of the same number among them, a CRLF file's line CRLF; and it prints the entry and the line,
    as walk-record does. Each text is read back as given, ATT_TEXTS and one of 2,000 characters among them, and
    walk-check counts each entry by its outcome."""
    e1 = _att_entry(1, "\"one\"", result="{ outcome: blocked, note: \"later\" }")
    e2 = _att_entry(2, "\"two\"", "off-screen")
    e3 = _att_entry(3, "\"three\"", "timing", result="\n      outcome: attested\n      basis: \"old\"")
    data = ATT_HEAD + "attestations:\n" + e1 + e2 + "    # by hand\n" + e3
    answers = {2: {"outcome": "attested", "basis": "checked the policy page, as an admin"},
               1: {"outcome": "differs", "observed": "kept ten years"},
               3: {"outcome": "blocked", "note": "no access to the mail server"}}
    lines = {2: "    result: { outcome: attested, basis: \"checked the policy page, as an admin\" }",
             1: "    result: { outcome: differs, observed: \"kept ten years\" }",
             3: "    result: { outcome: blocked, note: \"no access to the mail server\" }"}
    want = (ATT_HEAD + "attestations:\n" + e1.replace("    result: { outcome: blocked, note: \"later\" }", lines[1])
            + e2 + lines[2] + "\n    # by hand\n" + _att_entry(3, "\"three\"", "timing") + lines[3] + "\n")
    for name, eol in (("lf", "\n"), ("crlf", "\r\n")):
        top = os.path.join(tmp, name)
        _wput(top, data.replace("\n", eol))
        for n in (2, 1, 3):
            code, out, err = _arecord(top, n, answers[n], tmp, "%s-%d.json" % (name, n))
            _eq((code, err, _obj(out)), (0, "", {"n": n, "line": _line_of(want, lines[n])}), "%s: %d" % (name, n))
        _eq(_wget(top), want.replace("\n", eol).encode("utf-8"), name + ": each result line, every other byte kept")
        _eq(_wcheck(top), _wok([1], atts=[1, 2, 3], attested=[2], adiffers=[1], ablocked=[3]), name)
    top = os.path.join(tmp, "texts")
    for k, text in enumerate(ATT_TEXTS + ("x" * ANSWER_TEXT_CAP,)):
        for outcome, key in (("attested", "basis"), ("differs", "observed"), ("blocked", "note")):
            _wput(top, ATT_HEAD + "attestations:\n" + e2)
            code, out, err = _arecord(top, 2, {"outcome": outcome, key: text}, tmp, "text.json")
            _eq((code, err), (0, ""), "text %d, %s" % (k, outcome))
            r = read_walk(_wget(top)).attestations[0].result
            v = getattr(r, key)
            _eq((r.outcome, _yaml_text(v.kind, v.text)), (outcome, text), "text %d, %s: read back" % (k, outcome))


def case_walk_record_attestation_refused(tmp):
    """An attestation's answer outside its class is exit 2, WHY_ANSWER, as a step answer outside its class is, and
    tested before the entry: attested with no basis, a basis on two lines or above 2,000 characters, blank or no
    string, a key on the wrong outcome, a step's outcome, renamed or gone, or any other key. --attestation naming no
    entry -- a step of that number standing -- is exit 3, attestation; a walkthrough out of shape exit 3, shape; each
    writes nothing and runs no git. --attestation outside the step-number class, given with --n or twice, or with
    --record, is exit 2, nothing read."""
    data = (ATT_HEAD + "attestations:\n" + _att_entry(1, "\"one\"")
            + _att_entry(2, "\"two\"", result="{ outcome: attested, basis: \"b\" }"))
    top = os.path.join(tmp, "top")
    _wput(top, data)
    before = _wstat(top)
    for k, answer in enumerate(({"outcome": "attested"}, {"outcome": "attested", "basis": "a\nb"},
                                {"outcome": "attested", "basis": "a\rb"}, {"outcome": "attested", "basis": "a b"},
                                {"outcome": "attested", "basis": "x" * (ANSWER_TEXT_CAP + 1)},
                                {"outcome": "attested", "basis": ""}, {"outcome": "attested", "basis": " \t"},
                                {"outcome": "attested", "basis": 7}, {"outcome": "attested", "basis": None},
                                {"outcome": "attested", "basis": "b", "note": "n"},
                                {"outcome": "attested", "observed": "o"}, {"outcome": "differs", "basis": "b"},
                                {"outcome": "differs"}, {"outcome": "blocked", "observed": "o"}, {"outcome": "blocked"},
                                {"outcome": "confirmed"}, {"outcome": "differs", "observed": "o", "renamed": "x"},
                                {"outcome": "blocked", "note": "n", "gone": True},
                                {"outcome": "Attested", "basis": "b"}, {"basis": "b"}, ["attested"], "attested")):
        for n in (1, 2, 9):
            code, out, err = _arecord(top, n, answer, tmp, "answer-%d.json" % k)
            _refused(code, out, err, WHY_ANSWER)
            _wuntouched(top, data, before, "answer %d, entry %d" % (k, n))
    for name, text, n in (("top", data, 9), ("top", data, 3), ("none", ATT_HEAD, 1), ("stepless", STEPLESS, 1)):
        where = os.path.join(tmp, name)
        _wput(where, text)
        was = _wstat(where)
        code, out, err = _arecord(where, n, {"outcome": "attested", "basis": "b"}, tmp)
        _eq((code, err, _obj(out)), (3, "", {"refused": "attestation", "line": None, "reason": None}),
            "%s: entry %d" % (name, n))
        _wuntouched(where, text, was, "%s: entry %d" % (name, n))
        _eq(_IO["git"], 0, "%s: no git run" % name)
    bad = ATT_HEAD + "attestations: x\n"
    shape = os.path.join(tmp, "shape")
    _wput(shape, bad)
    code, out, err = _arecord(shape, 1, {"outcome": "attested"}, tmp)
    _refused(code, out, err, WHY_ANSWER)
    code, out, err = _arecord(shape, 1, {"outcome": "attested", "basis": "b"}, tmp)
    _eq((code, err, _obj(out)), (3, "", {"refused": "shape", "line": ATT_HEAD.count("\n") + 1,
                                         "reason": "attestation"}), "shape")
    _eq(_wget(shape), bad.encode("utf-8"), "shape: untouched")
    answer = _json_file(tmp, {"outcome": "attested", "basis": "b"}, "good.json")
    for args, why in ((["--attestation", "0", "--answer", answer], WHY_ATTESTATION),
                      (["--attestation", "x", "--answer", answer], WHY_ATTESTATION),
                      (["--attestation", "01", "--answer", answer], WHY_ATTESTATION),
                      (["--attestation", "1", "--answer", "relative.json"], WHY_ANSWER_PATH),
                      (["--n", "1", "--attestation", "1", "--answer", answer], WHY_USAGE),
                      (["--attestation", "1", "--attestation", "1", "--answer", answer], WHY_USAGE),
                      (["--attestation", "1", "--answer", answer, "--record"], WHY_USAGE),
                      (["--attestation", "1"], WHY_USAGE)):
        code, out, err = _wcall("walk-record", top, *args)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (args,))


def case_walk_stamp_clears_attestations(tmp):
    """walk-stamp clears every attestation entry's result -- in flow form, or a block with the lines under it -- as it
    clears every step's, LF or CRLF, every other line kept, the entries and their numbers among them; it prints the
    steps it cleared in cleared, as before, and the entries it cleared in cleared_attestations, in file order, an entry
    with no result left out. On a walkthrough of no step it writes the stamp and clears the entries' results."""
    head = ATT_HEAD.replace("    expect: { kind: \"visible\" }\n",
                            "    expect: { kind: \"visible\" }\n    result: { outcome: confirmed }\n")
    e1 = _att_entry(1, "\"one\"", result="{ outcome: attested, basis: \"b\" }")
    e2 = _att_entry(2, "\"two\"", result="\n      outcome: blocked\n      note: \"n\"")
    e3 = _att_entry(3, "\"three\"")
    stamp = "stamp:\n  page: docs/a.md\n  blob: %s\n  at: \"%s\"\n" % (OID_A, AT_1)
    stamped = {"state": "ok", "page": "docs/a.md", "blob": OID_A, "reason": None}
    want = (F7_HEAD.replace("steps:\n", stamp + "steps:\n") + _step(1, "wait", "\"\"", "{ kind: \"visible\" }")
            + "attestations:\n" + _att_entry(1, "\"one\"") + _att_entry(2, "\"two\"") + e3)
    for name, eol in (("lf", "\n"), ("crlf", "\r\n")):
        top = os.path.join(tmp, name)
        _wput(top, (head + "attestations:\n" + e1 + e2 + e3).replace("\n", eol))
        code, out, err = _stamp(top)
        _eq((code, err, _obj(out)), (0, "", {"stamp_line": 6, "cleared": [1], "cleared_attestations": [1, 2]}), name)
        _eq(_wget(top), _prot(want).replace("\n", eol).encode("utf-8"),
            name + ": every result cleared, every entry kept")
        _eq(_wcheck(top), _wok([1], stamp=stamped, atts=[1, 2, 3]), name)
    top = os.path.join(tmp, "stepless")
    _wput(top, STEPLESS + "attestations:\n" + e1)
    code, out, err = _stamp(top)
    want = STEPLESS.replace("steps: []\n", stamp + "steps: []\n") + "attestations:\n" + _att_entry(1, "\"one\"")
    _eq((code, err, _obj(out)), (0, "", {"stamp_line": 6, "cleared": [], "cleared_attestations": [1]}), "stepless")
    _eq(_wget(top), _prot(want).encode("utf-8"), "stepless: the stamp written, the entry's result cleared")
    _eq(_wcheck(top), _wok([], stamp=stamped, atts=[1]), "stepless")


def case_walk_new_no_step(tmp):
    """walk-new takes 0 steps where its --from holds at least one attestation, and writes steps: [] then the
    attestations: block, its entries numbered from 1, dash at two spaces and keys at four, each claim and why written
    as walk-record writes a text, each line, --from's, plain after claim and before class, and each class plain -- in
    shape, walk-check printing no step and the entries unanswered, walk-new no step; a --from entry lacking line is
    exit 2, the --from file outside its class, no file written; with steps and captures, the block follows them, as
    the last key; attestations: [] is the same as none. Every other reader of a walkthrough takes one of no step as
    its paragraph says: walk-record refuses step-absent, walk-retarget renamed and walk-remove step, each writing
    nothing; walk-restore restores it; and align refuses --from as its left list, which holds no step, exit 2."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    no_line = dict(STEPLESS_SPEC, attestations=[STEPLESS_SPEC["attestations"][0], {
        k: v for k, v in STEPLESS_SPEC["attestations"][1].items() if k != "line"}])
    code, out, err = _wnew(top, tmp, no_line, "no-line", wid="U-003")
    _refused(code, out, err, WHY_STEPS_FILE)
    _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), "a --from entry lacking line: no file written")
    code, out, err = _wnew(top, tmp, STEPLESS_SPEC, "stepless", wid="U-003")
    text = _prot("walkthrough:\n  id: U-003\n  unit: U-003\n  role: \"customer\"\n  environment: \"staging\"\n"
            "preconditions: []\nsteps: []\nattestations:\n" + STEPLESS_ADDED)
    _eq((code, err, _obj(out)), (0, "", {"created": True, "steps": []}), "no step")
    _eq(_wget(top, "U-003"), text.encode("utf-8"), "steps: [] then the block")
    _eq(_wcheck(top, "U-003"), _wok([], wid="U-003", unit="U-003", atts=[1, 2]), "in shape")
    got = read_walk(_wget(top, "U-003")).attestations
    _eq([list(a.keys) for a in got], [["n", "claim", "line", "class", "why"]] * 2,
        "each entry's line after claim and before class")
    _eq([(a.keys["line"].value.kind, a.keys["line"].value.text) for a in got], [("plain", "3"), ("plain", "9")],
        "each entry's line, --from's, plain")
    cap = {"slot": "step-1", "after_step": 1, "shows": "the form", "image": "docs/a.png"}
    for name, spec, want in (
            ("full", dict(NEW_SPEC, captures=[cap], attestations=[_att("Why it is so.")]),
             NEW_TEXT + _prot("captures:\n"
                              "  - { slot: \"step-1\", after_step: 1, shows: \"the form\", image: \"docs/a.png\" }\n"
                              "attestations:\n") + _att_entry(1, "\"Why it is so.\"")),
            ("empty", dict(NEW_SPEC, attestations=[]), NEW_TEXT)):
        where = os.path.join(tmp, name)
        os.makedirs(os.path.join(where, BACKLOG_DIR))
        code, out, err = _wnew(where, tmp, spec, name)
        _eq((code, err, _obj(out)), (0, "", {"created": True, "steps": [1, 2, 3]}), name)
        _eq(_wget(where, "U-001"), want.encode("utf-8"), name)
    before = _wstat(top, "U-003")
    confirmed = _json_file(tmp, {"outcome": "confirmed"}, "confirmed.json")
    for argv, refused in ((["walk-record", "--n", "1", "--answer", confirmed], "step-absent"),
                          (["walk-retarget"], "renamed"), (["walk-remove", "--n", "1"], "step")):
        code, out, err = _wcall(argv[0], top, *argv[1:], wid="U-003")
        _eq((code, err, _obj(out)), (3, "", {"refused": refused, "line": None, "reason": None}), argv[0])
        _eq((_wget(top, "U-003"), _wstat(top, "U-003"), _IO["writes"]), (text.encode("utf-8"), before, 0),
            argv[0] + ": nothing written")
    blob = _blob_of(text.encode("utf-8"))
    copy = _json_file(tmp, text, "copy.yml")
    code, out, err = _wcall("walk-restore", top, "--from", copy, "--blob", blob, "--was", blob, wid="U-003")
    _eq((code, err, _obj(out)), (0, "", {"restored": True, "blob": blob}), "walk-restore")
    _eq((_wget(top, "U-003"), _wstat(top, "U-003")), (text.encode("utf-8"), before), "walk-restore: already the copy")
    right = _json_file(tmp, {"steps": NEW_SPEC["steps"][:1]}, "right.json")
    code, out, err = _call(["align", "--repo", top, "--right", right, "--left", _json_file(tmp, STEPLESS_SPEC,
                                                                                           "left.json")])
    _refused(code, out, err, WHY_LEFT)


def case_walk_new_no_step_refused(tmp):
    """walk-new refuses 0 steps where its --from holds no attestation -- none given, or [] -- exit 2, the --from file
    outside its class, nothing made; so is an attestation outside walk-new's class -- a class neither rationale,
    off-screen nor timing, a claim or a why blank, above 500 characters or on two lines, a key besides the four, a
    list of none above 200 entries or none at all -- and attestations under --record, which a record never holds."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    base = dict(STEPLESS_SPEC)
    none = {k: v for k, v in base.items() if k != "attestations"}
    for k, spec in enumerate((none, dict(base, attestations=[]), dict(none, from_record=True),
                              dict(base, attestations=[_att("c", "other-role")]),
                              dict(base, attestations=[_att("c", "precondition")]),
                              dict(base, attestations=[_att("c", "")]), dict(base, attestations=[_att("")]),
                              dict(base, attestations=[_att("c", why=" ")]),
                              dict(base, attestations=[_att("x" * (STEP_TEXT_CAP + 1))]),
                              dict(base, attestations=[_att("a\nb")]), dict(base, attestations=[dict(_att("c"), n=1)]),
                              dict(base, attestations=[_att("c")] * (STEPS_CAP + 1)),
                              dict(base, attestations=_att("c")), dict(base, attestations=None),
                              dict(NEW_SPEC, attestations=[_att("c", "timing ")]))):
        code, out, err = _wnew(top, tmp, spec, "refused-%d" % k, wid="U-003")
        _refused(code, out, err, WHY_STEPS_FILE)
        _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), "%d: nothing made" % k)
    for k, spec in enumerate((dict(REC_SPEC, attestations=[_att("c")]), dict(REC_SPEC, steps=[]))):
        code, out, err = _rnew(top, tmp, spec, {"outcome": "confirmed"}, "record-%d" % k)
        _refused(code, out, err, WHY_STEPS_FILE)
        _true(not os.path.lexists(_rdir(top)), "record %d: nothing made" % k)
    code, out, err = _wnew(top, tmp, dict(base, attestations=[_att("c")]), "one", wid="U-003")
    _eq((code, err, _obj(out)), (0, "", {"created": True, "steps": []}), "the same --from, holding one: written")


def case_walk_append_onto_no_step(tmp):
    """walk-append onto a walkthrough of no step that holds an attestation entry writes its steps in walk-new's form
    -- numbered from 1, each dash at two spaces and each key at four -- under steps:, which steps: [] becomes, a
    trailing comment kept after it, or after a steps: with nothing under it, wherever it stands, the block unchanged
    and every other byte kept, a CRLF file's lines CRLF; onto one whose walkthrough holds no entry -- no block,
    attestations: [] or attestations: with nothing under it -- or with no steps: key, no-steps stands, nothing
    written."""
    entry = _att_entry(1, "\"one\"", result="{ outcome: attested, basis: \"b\" }")
    add = _json_file(tmp, {"steps": NEW_SPEC["steps"][:2]}, "add.json")
    steps = (_step(1, "navigate", "\"/orders/new\"", "{ kind: \"heading\", text: \"New order\" }")
             + _step(2, "click", "{ label: \"Add \\\"item\\\"\" }", "{ kind: \"visible\", label: \"Item details\" }"))
    head = "walkthrough:\n  id: W-001\n  unit: U-001\n"
    for name, eol, data, want in (
            ("flow", "\n", head + "steps: []\nattestations:\n" + entry + "captures: []\n",
             head + "steps:\n" + steps + "attestations:\n" + entry + "captures: []\n"),
            ("crlf", "\r\n", head + "steps: []\nattestations:\n" + entry,
             head + "steps:\n" + steps + "attestations:\n" + entry),
            ("null", "\n", head + "steps:\nattestations:\n" + entry,
             head + "steps:\n" + steps + "attestations:\n" + entry),
            ("comment", "\r\n", head + "steps: [ ]  # by hand\nattestations:\n" + entry,
             head + "steps: # by hand\n" + steps + "attestations:\n" + entry),
            ("after", "\n", head + "attestations:\n" + entry + "steps: []\n",
             head + "attestations:\n" + entry + "steps:\n" + steps)):
        top = os.path.join(tmp, name)
        _wput(top, data.replace("\n", eol))
        code, out, err = _wcall("walk-append", top, "--from", add)
        _eq((code, err, _obj(out)), (0, "", {"appended": [1, 2]}), name)
        _eq(_wget(top), _prot(want).replace("\n", eol).encode("utf-8"), name + ": walk-new's form, numbered from 1")
        _eq(_wcheck(top), _wok([1, 2], ret=[1, 2], atts=[1], attested=[1]), name)
    for name, data in (("no-block", head + "steps: []\n"), ("empty-flow", head + "steps: []\nattestations: []\n"),
                       ("empty-null", head + "steps:\nattestations:\n"),
                       ("no-steps-key", head + "attestations:\n" + entry)):
        top = os.path.join(tmp, name)
        _wput(top, data)
        before = _wstat(top)
        code, out, err = _wcall("walk-append", top, "--from", add)
        _eq((code, err, _obj(out)), (3, "", {"refused": "no-steps", "line": None, "reason": None}), name)
        _wuntouched(top, data, before, name)


def case_walk_check_attestations(tmp):
    """walk-check prints, after the four keys of a step's retarget and removal, the attestation entries' numbers in
    file order, each by its result's outcome -- none an entry with no result: -- each attested entry whose basis is
    absent or reads as no text, as differs_no_observed reads an observed text, and each differs entry whose observed
    is, by the same rule, a differs entry with text left out; a walkthrough with no block prints them empty, and
    walk-check --record prints none of them. With --claims <file> it writes {"attestations": [{"n", "claim",
    "line"}...]} to that new file, in entry order -- each claim as YAML reads it, a plain null word or an empty value
    naming none, null, and each line a JSON integer, a CRLF file's as an LF file's -- created exclusively, through no
    link, with no permission for group or others, and prints the object it prints without it, holding no claim's
    text; out of shape, it prints that and writes no file. An entry lacking line, or holding one that is no plain
    step number -- 0, a negative, a leading zero, ten digits, a quoted number, a word, a block under it -- or writing
    line before claim or after class, is out of shape, attestation, at the entry's dash where line is lacking and at
    line's own line otherwise, mendable where its value alone stands below it; line after claim and before class, why
    before it or after it, is in shape. A --claims outside the absolute-path class, one standing already -- a link to
    nothing among them --, one in a parent that is no directory, or one given with --record, is exit 2, nothing read."""
    lines = (5, 17, 17, 1, 999999999, 30, 31, 2, 12, 100)  # entry 2's and entry 3's claims on one page line
    data = (ATT_HEAD + "attestations:\n"
            + _att_entry(1, "\"One \\\"claim\\\"\"", result="{ outcome: attested, basis: \"b\" }", line="5")
            + _att_entry(2, "two words", result="{ outcome: attested }", line="17")
            + _att_entry(3, "'It''s three'", result="{ outcome: attested, basis: null }", line="17")
            + _att_entry(4, "~", result="{ outcome: differs, observed: \"o\" }", line="1")
            + _att_entry(5, "7", result="\n      outcome: blocked\n      note: \"n\"", line="999999999")
            + _att_entry(6, "\"\"", line="30")
            + _att_entry(7, "", result="{ outcome: attested, basis: \"  \" }", line="31")
            + _att_entry(8, "Null", result="\n      outcome: attested\n      basis:", line="2")
            + _att_entry(9, "nine", result="{ outcome: differs }", line="12")
            + _att_entry(10, "ten", result="\n      outcome: differs\n      observed: \"  \"", line="100"))
    top = os.path.join(tmp, "top")
    _wput(top, data)
    got = _wcheck(top)
    _eq(got, _wok([1], atts=list(range(1, 11)), attested=[1, 2, 3, 7, 8], adiffers=[4, 9, 10], ablocked=[5],
                  anb=[2, 3, 7, 8], adno=[9, 10]), "the members")
    _eq(list(got)[-5:], ["gone_kept", "attestations", "attestation_outcomes", "attested_no_basis",
                         "attestation_differs_no_observed"], "after the four keys of a step's retarget and removal")
    code, plain, err = _wcall("walk-check", top)
    claims = os.path.join(tmp, "claims.json")
    code, out, err = _wcall("walk-check", top, "--claims", claims)
    _eq((code, out, err), (0, plain, ""), "--claims: the same object on stdout")
    _true(not any(t in out for t in ("One", "two words", "three")), "--claims: no claim's text on stdout")
    texts = ("One \"claim\"", "two words", "It's three", None, "7", "", None, None, "nine", "ten")
    want = {"attestations": [{"n": k, "claim": t, "line": n} for k, t, n in zip(range(1, 11), texts, lines)]}
    with open(claims, encoding="utf-8") as fh:
        body = fh.read()
    _eq(json.loads(body), want, "the claims, as YAML reads each, and each line, in entry order")
    _eq([list(e) for e in json.loads(body)["attestations"]], [["n", "claim", "line"]] * 10,
        "each object's keys, n, claim and line, in that order")
    _true(all(type(e["line"]) is int for e in json.loads(body)["attestations"]), "each line a JSON integer")
    _eq(stat.S_IMODE(os.lstat(claims).st_mode) & 0o077, 0, "no permission for group or others")
    _eq(_wget(top), data.encode("utf-8"), "the walkthrough untouched")
    crlf = os.path.join(tmp, "crlf")
    _wput(crlf, data.replace("\n", "\r\n"))
    path = os.path.join(tmp, "crlf.json")
    code, out, err = _wcall("walk-check", crlf, "--claims", path)
    _eq((code, out, err), (0, plain, ""), "a CRLF file: the same object on stdout")
    with open(path, encoding="utf-8") as fh:
        _eq(fh.read(), body, "a CRLF file: --claims gives each line as an LF file's, byte for byte")
    entry = "  - n: 1\n    claim: \"c\"\n"
    head = ATT_HEAD + "attestations:\n"
    dash = ATT_HEAD.count("\n") + 2  # the entry's - n: line
    for name, text, at in (
            ("lacking", entry + "    class: rationale\n    why: \"w\"\n", dash),
            ("zero", entry + "    line: 0\n    class: rationale\n    why: \"w\"\n", dash + 2),
            ("negative", entry + "    line: -1\n    class: rationale\n    why: \"w\"\n", dash + 2),
            ("quoted", entry + "    line: \"4\"\n    class: rationale\n    why: \"w\"\n", dash + 2),
            ("single-quoted", entry + "    line: '4'\n    class: rationale\n    why: \"w\"\n", dash + 2),
            ("word", entry + "    line: four\n    class: rationale\n    why: \"w\"\n", dash + 2),
            ("leading-zero", entry + "    line: 04\n    class: rationale\n    why: \"w\"\n", dash + 2),
            ("ten-digits", entry + "    line: 1000000000\n    class: rationale\n    why: \"w\"\n", dash + 2),
            ("block", entry + "    line:\n      4\n    class: rationale\n    why: \"w\"\n", dash + 2),
            ("before-claim", "  - n: 1\n    line: 4\n    claim: \"c\"\n    class: rationale\n    why: \"w\"\n",
             dash + 1),
            ("after-class", entry + "    class: rationale\n    line: 4\n    why: \"w\"\n", dash + 3),
            ("last", entry + "    class: rationale\n    why: \"w\"\n    line: 4\n", dash + 4)):
        _wout(tmp, head + text, at, "attestation", "shape-" + name, mendable=name == "block")
    _eq(_wshape(tmp, head + entry + "    line: 4\n    class: rationale\n    why: \"w\"\n", "shape-in")["shape"], "ok",
        "line after claim and before class, a plain positive integer: in shape")
    _eq(_wshape(tmp, head + entry + "    why: \"w\"\n    line: 4\n    class: rationale\n", "shape-why")["shape"], "ok",
        "why before line: in shape, line still after claim and before class")
    link = os.path.join(tmp, "link.json")
    os.symlink(os.path.join(tmp, "nowhere.json"), link)
    for path, why in ((claims, WHY_CLAIMS), (link, WHY_CLAIMS), (os.path.join(claims, "x.json"), WHY_CLAIMS),
                      ("claims.json", WHY_CLAIMS)):
        code, out, err = _wcall("walk-check", top, "--claims", path)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%s: nothing read" % path)
    _true(os.path.islink(link) and not os.path.lexists(os.path.join(tmp, "nowhere.json")), "the link not followed")
    code, out, err = _wcall("walk-check", top, "--record", "--claims", os.path.join(tmp, "record.json"))
    _refused(code, out, err, WHY_USAGE)
    none = os.path.join(tmp, "none")
    _wput(none, ATT_HEAD)
    path = os.path.join(tmp, "none.json")
    code, out, err = _wcall("walk-check", none, "--claims", path)
    _eq((code, err, _obj(out)), (0, "", _wok([1])), "no block")
    with open(path, encoding="utf-8") as fh:
        _eq(json.load(fh), {"attestations": []}, "no block: no claim")
    bad = os.path.join(tmp, "bad")
    _wput(bad, ATT_HEAD + "attestations: x\n")
    path = os.path.join(tmp, "bad.json")
    code, out, err = _wcall("walk-check", bad, "--claims", path)
    _eq((code, err, _obj(out)), (0, "", {"shape": "out", "line": ATT_HEAD.count("\n") + 1, "reason": "attestation",
                                         "mendable": False}), "out of shape")
    _true(not os.path.lexists(path), "out of shape: no file written")
    record = os.path.join(tmp, "record")
    _rput(record, _ec_record())
    _true(not {"attestations", "attestation_outcomes", "attested_no_basis", "attestation_differs_no_observed"}
          & set(_rcheck(record)), "a record: none of them")


def _ec_attested():
    """EC section 4's example of a walkthrough of no step, the first ```yaml block after *The attestations*, less its
    comments."""
    sec = _ec_section(4)
    return _bare(_yaml_blocks(sec[sec.index(ATTEST_LEAD):])[0])


def case_walk_attestations_shape_pinned(tmp):
    """EC section 4's paragraph *The attestations*, once, names each verb that writes or reads the block, ATTEST_VERBS;
    its example, read from the reference itself, is a walkthrough of no step in shape, which walk-new writes byte for
    byte, less its one result line, from the --from holding its values, and walk-record --attestation completes. The
    *In shape* bullet names the top-level keys as TOP_KEYS, an attestation's keys as ATT_KEYS, those it holds as
    ATT_HELD, line among them, a plain positive integer, a number as a step's, written after claim and before class,
    its classes as ATTEST_CLASSES, its result's keys as ATT_RESULT_KEYS, its outcomes as ATT_OUTCOMES and the outcome
    each but outcome stands on as ATT_RESULT_ONLY; the *Out of shape* bullet counts the top-level keys in words, and
    an entry's keys, and names the keys an entry is out of shape lacking any of, ATT_HELD; and *The record* names, and
    counts, the keys a record's shape lacks: TOP_KEYS less RECORD_TOP_KEYS."""
    sec = _ec_section(4)
    _eq(_ec_text().count(ATTEST_LEAD), 1, "the paragraph's lead, once")
    para = sec[sec.index(ATTEST_LEAD):].split("\n\n", 1)[0]
    for verb in ATTEST_VERBS:
        _true(verb in para, "the paragraph names " + verb)
    example = _ec_attested()
    top = os.path.join(tmp, "top")
    _wput(top, example, "U-003")
    _eq(_wcheck(top, "U-003"), _wok([], wid="U-003", unit="U-003", atts=[1, 2], attested=[1]), "the example")
    result = [ln for ln in example.split("\n") if ln.startswith("    result: ")]
    _eq(len(result), 1, "the example holds one result")
    basis = re.fullmatch(r'    result: \{ outcome: attested, basis: "([^"\\]*)" \}', result[0])
    _true(basis is not None, "the example's result, attested, on one line in flow form")
    spec = {"unit": "U-003", "role": "customer", "environment": "staging", "preconditions": [], "steps": [],
            "attestations": [_att("Orders are kept for seven years, to meet audit rules.", "rationale",
                                  "a statement of why the product keeps orders: no step observes a reason", 14),
                             _att("A confirmation email is sent once the order is placed.", "off-screen",
                                  "the email leaves the product's screens", 22)]}
    new = os.path.join(tmp, "new")
    os.makedirs(os.path.join(new, BACKLOG_DIR))
    code, out, err = _wnew(new, tmp, spec, "attested", wid="U-003")
    _eq((code, err), (0, ""), "walk-new")
    _eq(_wget(new, "U-003"), _prot(example.replace(result[0] + "\n", "")).encode("utf-8"), "walk-new, less the result")
    code, out, err = _arecord(new, 1, {"outcome": "attested", "basis": basis.group(1)}, tmp, wid="U-003")
    _eq((code, err), (0, ""), "walk-record --attestation")
    _eq(_wget(new, "U-003"), _prot(example).encode("utf-8"), "walk-record --attestation completes the example")
    lines = sec[sec.index(WALK_LEAD):].split("\n")
    bullet = next(ln for ln in lines if ln.startswith("- **In shape:**"))
    keys = re.search(r"top-level keys among (.*?), each once;", bullet)
    _true(keys is not None, "the In shape bullet names the top-level keys")
    _eq(tuple(re.findall(r"`([a-z_]+)`", keys.group(1))), TOP_KEYS, "the top-level keys")
    seg = bullet[bullet.index("`attestations:` empty"):].split(";")
    m = re.search(r"an attestation's keys among (.*?), of which it holds (.*?), `claim` and `why` each a scalar on its "
                  r"line with nothing under it, `line` a plain positive integer, a number as a step's, written after "
                  r"`claim` and before `class`, and `class` a plain (.*)$", seg[0])
    _true(m is not None, "the In shape bullet names an attestation's keys, its line and its classes")
    _eq(tuple(re.findall(r"`([a-z_]+)`", m.group(1))), ATT_KEYS, "an attestation's keys")
    _eq(tuple(re.findall(r"`([a-z_]+)`", m.group(2))), ATT_HELD, "the keys it holds")
    _true("line" in ATT_KEYS and "line" in ATT_HELD, "line among an attestation's keys, and among those it holds")
    _eq(tuple(re.findall(r"`([a-z-]+)`", m.group(3))), ATTEST_CLASSES, "the attestable classes")
    m = re.search(r"an attestation's `result:` .*?, its keys among (.*?), `outcome` a plain (.*?), (`basis` .*)$",
                  seg[1])
    _true(m is not None, "the In shape bullet names an attestation's result")
    _eq(tuple(re.findall(r"`([a-z_]+)`", m.group(1))), ATT_RESULT_KEYS, "an attestation result's keys")
    _eq(tuple(re.findall(r"`([a-z_]+)`", m.group(2))), ATT_OUTCOMES, "an attestation's outcomes")
    _eq(set(re.findall(r"`([a-z]+)` on `([a-z]+)` alone", m.group(3))), set(ATT_RESULT_ONLY),
        "the outcome each attestation result key but outcome stands on")
    out = next(ln for ln in lines if ln.startswith("- **Out of shape**"))
    _eq(out.count("a top-level key outside the %s (`top-key`)" % NUMBER_WORDS[len(TOP_KEYS)]), 1,
        "the Out of shape bullet counts the top-level keys")
    _eq(out.count("a key in an entry outside the %s, " % NUMBER_WORDS[len(ATT_KEYS)]), 1,
        "the Out of shape bullet counts an attestation's keys")
    held = re.search(r", an entry lacking ((?:`[a-z]+`, )*`[a-z]+` or `[a-z]+`), ", out)
    _true(held is not None, "the Out of shape bullet names the keys an entry is out of shape lacking any of")
    _eq(tuple(re.findall(r"`([a-z]+)`", held.group(1))), ATT_HELD, "the keys an entry holds, lacking one out of shape")
    lacks = set(TOP_KEYS) - set(RECORD_TOP_KEYS)
    rec = sec[sec.index(RECORD_LEAD):].split("\n\n", 1)[0]
    less = re.search(r"A record is read in a walkthrough's shape, less ([a-z]+) keys: (.*?) is out of a record's "
                     r"shape, `top-key`", rec)
    _true(less is not None, "The record names the keys a record's shape lacks")
    _eq((less.group(1), set(re.findall(r"`([a-z]+):`", less.group(2)))), (NUMBER_WORDS[len(lacks)], lacks),
        "the keys a record's shape lacks, and their count")


# ---- a capture's image, and a recorded walk's steps ----

IMAGE_LEAD = "**A capture's image.**"
CAPTURE_KEYS_PHRASE = "its entries' keys among "
NUMBER_WORDS = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight")
# walk-check's stdout on EC section 4's first example as the script printed it before a capture could hold an image
# (base 9bf68569d), with the four keys of a step's retarget and removal after it, and the four of the attestations
# after those, which came later: where no capture holds image, the output is this, byte for byte.
EC_CHECK_OUT = ('{\n  "shape": "ok",\n  "id": "W-001",\n  "unit": "U-001",\n  "steps": [\n    1,\n    2\n  ],\n'
                '  "outcomes": {\n    "confirmed": [],\n    "differs": [],\n    "blocked": [],\n    "none": [\n'
                '      1,\n      2\n    ]\n  },\n  "differs_no_observed": [],\n  "blocked_no_note": [],\n'
                '  "stamp": {\n    "state": "none",\n    "page": null,\n    "blob": null,\n    "reason": null\n'
                '  },\n  "slots": [\n    {\n      "slot": "img-order-form",\n      "after_step": 2\n    }\n  ],\n'
                '  "slots_outside_class": 0,\n  "renamed": [],\n  "renamed_no_name": [],\n'
                '  "renamed_untargetable": [],\n  "gone": [],\n  "retargetable": [\n    1,\n    2\n  ],\n'
                + NO_ATTEST_TAIL)
CAP = {"slot": "step-2", "after_step": 2, "shows": "the item panel, \"open\"", "image": "docs/assets/U-1/step-2.png"}
CAP_SPEC = dict(REC_SPEC, unit="U-1", steps=[REC_SPEC["steps"][0], REC_STEP2],
                captures=[CAP, {"slot": "step-2-2", "after_step": 2, "shows": "the panel's footer",
                                "image": "https://cdn.example/a.png"}])
CAP_TEXT = _prot("walkthrough:\n"
                 "  id: U-1\n"
                 "  unit: U-1\n"
                 "  role: \"customer\"\n"
                 "  environment: \"staging\"\n"
                 "preconditions:\n"
                 "  - \"catalog seeded\"\n"
                 "steps:\n"
                 "  - n: 1\n"
                 "    action: navigate\n"
                 "    target: \"/orders/new\"\n"
                 "    expect: { kind: \"heading\", text: \"New order\" }\n"
                 "  - n: 2\n"
                 "    action: click\n"
                 "    target: { label: \"Add item\" }\n"
                 "    expect: { kind: \"visible\", label: \"Item details\" }\n"
                 "captures:\n"
                 "  - { slot: \"step-2\", after_step: 2, shows: \"the item panel, \\\"open\\\"\", "
                 "image: \"docs/assets/U-1/step-2.png\" }\n"
                 "  - { slot: \"step-2-2\", after_step: 2, shows: \"the panel's footer\", "
                 "image: \"https://cdn.example/a.png\" }\n")
CAP_SLOTS = [{"slot": "step-2", "after_step": 2, "image": "docs/assets/U-1/step-2.png", "image_kind": "path"},
             {"slot": "step-2-2", "after_step": 2, "image_kind": "url"}]
FROM_STEP2 = {"action": "click", "target": {"label": "Line item details"},
              "expect": {"kind": "visible", "label": "Line item details"}}
FROM_SPEC = {"unit": "U-001", "from_record": True, "steps": [{"record_step": 1}, FROM_STEP2]}
# The walkthrough walk-new writes from FROM_SPEC and EC section 4's record example, and from the equivalent full JSON.
FROM_TEXT = _prot(REC_HEAD) + ("  - n: 1\n"
                        "    action: navigate\n"
                        "    target: \"/orders/new\"\n"
                        "    expect: { kind: \"heading\", text: \"New order\" }\n"
                        "  - n: 2\n"
                        "    action: click\n"
                        "    target: { label: \"Line item details\" }\n"
                        "    expect: { kind: \"visible\", label: \"Line item details\" }\n")


def _ec_captured():
    """EC section 4's captured example, the section's first ```yaml block after *A capture's image*'s lead, less its
    comments."""
    sec = _ec_section(4)
    return _bare(_yaml_blocks(sec[sec.index(IMAGE_LEAD):])[0])


def _wnew(top, tmp, spec, name, wid="U-001"):
    return _wcall("walk-new", top, "--from", _json_file(tmp, spec, name + ".json"), wid=wid)


def case_walk_new_captures(tmp):
    """walk-new writes --from's captures after steps:'s last step, under one captures:, in --from's order, each in its
    one form, its texts as walk-record writes one; walk-check names each image's kind -- path, printed, and url,
    never printed -- after the slot's own keys, and images_outside_class 0 after slots_outside_class. A URL holding a
    quote and a bidirectional control is written escaped and reads back a URL; a URL of 2,048 characters and a path of
    4,096 bytes are in their classes, and so is a path ending in each of the six extensions, its body holding each of
    the characters the body takes besides letters and digits."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    code, out, err = _wnew(top, tmp, CAP_SPEC, "cap", wid="U-1")
    _eq((code, err, _obj(out)), (0, "", {"created": True, "steps": [1, 2]}), "walk-new")
    _eq(_wget(top, "U-1").decode("utf-8"), CAP_TEXT, "the walkthrough and its captures")
    code, out, err = _wcall("walk-check", top, wid="U-1")
    _eq((code, err), (0, ""), "walk-check")
    got = _obj(out)
    _eq(got, dict(_wok([1, 2], slots=CAP_SLOTS, wid="U-1", unit="U-1", ret=[1, 2]), images_outside_class=0),
        "walk-check")
    _eq([list(e) for e in got["slots"]], [["slot", "after_step", "image", "image_kind"],
                                           ["slot", "after_step", "image_kind"]], "a slot's keys, in order")
    _eq(list(got)[-12:-4], ["slots_outside_class", "images_outside_class", "renamed", "renamed_no_name",
                            "renamed_untargetable", "gone", "retargetable", "gone_kept"],
        "images_outside_class after slots_outside_class, and the six keys of a "
        "step's retarget and removal after it, the attestations' four after those")
    _true("cdn.example" not in out, "a URL is never printed")
    prefix = "https://cdn.example/"
    url, long_url, long_path = prefix + "a\"b\u200e.png", prefix + "a" * (URL_CAP - len(prefix)), "a/" * 2045 + "bc.png"
    _eq((len(long_url), len(long_path)), (2048, 4096), "the bounds' fixtures")
    exts = ("png", "jpg", "jpeg", "gif", "webp", "svg")
    paths = [long_path] + ["_d/a-1_b.c." + e for e in exts]
    spec = dict(CAP_SPEC, captures=[dict(CAP, slot="q", image=url), dict(CAP, slot="l", image=long_url)]
                + [dict(CAP, slot="p%d" % k, image=path) for k, path in enumerate(paths)])
    code, out, err = _wnew(top, tmp, spec, "bounds", wid="U-2")
    _eq((code, err), (0, ""), "the bounds: walk-new")
    _true("image: \"https://cdn.example/a\\\"b\\u200E.png\" }\n" in _wget(top, "U-2").decode("utf-8"),
          "a quote and a bidirectional control escaped")
    code, out, err = _wcall("walk-check", top, wid="U-2")
    got = _obj(out)
    _eq(([e["image_kind"] for e in got["slots"]], [e.get("image") for e in got["slots"][2:]],
         got["images_outside_class"]), (["url", "url"] + ["path"] * 7, paths, 0), "the bounds: walk-check")
    _true("cdn.example" not in out, "the bounds: no URL printed")


def case_walk_new_captures_refused(tmp):
    """--from's captures outside their class are exit 2, the --from file's line, and nothing is made: a slot outside the
    unit-id class, or given twice; an after_step past the steps written, 0, a boolean, a string or a float; an image
    outside both classes -- a .. segment, leading or not, a . or empty segment, a first character . or -, a space or a
    bidirectional control in a path, anything after its extension, an uppercase or another extension, http, https://
    anywhere but at the start, a space, a no-break space, a line separator, a bidirectional control or a lone surrogate
    in a URL, 2,049 characters, 4,097 bytes, a number; shows blank, empty, on two lines or above 500 characters; a key
    missing or extra; an entry or the list no list or object. walk-new --record, walk-append and walk-append --record
    refuse a captures key alike, the file as it was."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))

    def caps(*c):
        return dict(CAP_SPEC, captures=list(c))
    for name, spec in (
            ("slot", caps(dict(CAP, slot="../x"))), ("after-9", caps(dict(CAP, after_step=9))),
            ("slot-twice", caps(CAP, dict(CAP, image="docs/b.png"))),
            ("image-dotdot", caps(dict(CAP, image="../x.png"))), ("image-upper", caps(dict(CAP, image="docs/a.PNG"))),
            ("image-http", caps(dict(CAP, image="http://x/a.png"))),
            ("url-space", caps(dict(CAP, image="https://x/a b.png"))),
            ("url-2049", caps(dict(CAP, image="https://x/" + "a" * (URL_CAP + 1 - len("https://x/"))))),
            ("shows-blank", caps(dict(CAP, shows=" \u00a0 "))),
            ("shows-empty", caps(dict(CAP, shows=""))), ("shows-501", caps(dict(CAP, shows="x" * 501))),
            ("shows-two-lines", caps(dict(CAP, shows="a\nb"))), ("after-0", caps(dict(CAP, after_step=0))),
            ("after-3", caps(dict(CAP, after_step=3))), ("after-bool", caps(dict(CAP, after_step=True))),
            ("after-string", caps(dict(CAP, after_step="2"))), ("after-float", caps(dict(CAP, after_step=2.0))),
            ("slot-65", caps(dict(CAP, slot="a" * 65))), ("slot-number", caps(dict(CAP, slot=1))),
            ("image-dot", caps(dict(CAP, image="docs/./a.png"))), ("image-empty", caps(dict(CAP, image="docs//a.png"))),
            ("image-absolute", caps(dict(CAP, image="/etc/x.png"))),
            ("image-4097", caps(dict(CAP, image="a/" * 2045 + "bcd.png"))),
            ("image-bmp", caps(dict(CAP, image="docs/a.bmp"))), ("image-number", caps(dict(CAP, image=1))),
            ("url-bidi", caps(dict(CAP, image="https://x/\u202ea.png"))),
            ("url-nbsp", caps(dict(CAP, image="https://x/\u00a0a.png"))),
            ("url-line", caps(dict(CAP, image="https://x/a\u2028.png"))),
            ("url-surrogate", caps(dict(CAP, image="https://x/\ud800.png"))),
            ("url-upper", caps(dict(CAP, image="HTTPS://x/a.png"))),
            ("image-inner-dotdot", caps(dict(CAP, image="docs/../x.png"))),
            ("image-space", caps(dict(CAP, image="docs/a b.png"))),
            ("image-bidi", caps(dict(CAP, image="docs/a\u202e.png"))),
            ("image-dot-first", caps(dict(CAP, image=".hidden.png"))),
            ("image-dash-first", caps(dict(CAP, image="-x.png"))),
            ("image-after-extension", caps(dict(CAP, image="docs/a.pngx"))),
            ("image-path-after-extension", caps(dict(CAP, image="docs/a.png/x"))),
            ("image-upper-svg", caps(dict(CAP, image="docs/a.Svg"))),
            ("url-not-first", caps(dict(CAP, image="x-https://y"))),
            ("no-image", caps({k: v for k, v in CAP.items() if k != "image"})), ("extra", caps(dict(CAP, note="x"))),
            ("entry-list", caps(["step-2"])), ("not-list", dict(CAP_SPEC, captures={"slot": "x"})),
            ("null", dict(CAP_SPEC, captures=None))):
        code, out, err = _wnew(top, tmp, spec, name, wid="U-1")
        _refused(code, out, err, WHY_STEPS_FILE)
        _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), name + ": nothing made")
    answer = _json_file(tmp, {"outcome": "confirmed"}, "answer.json")
    code, out, err = _rcall("walk-new", top, "--from", _json_file(tmp, dict(REC_SPEC, captures=[CAP]), "rn.json"),
                            "--answer", answer)
    _refused(code, out, err, WHY_STEPS_FILE)
    _true(not os.path.lexists(_rdir(top)), "walk-new --record: nothing made")
    _wput(top, _ec_example())
    _rput(top, _ec_record())
    before = (_wstat(top), _rstat(top))
    for name, verb, more in (("walk-append", _wcall, []), ("walk-append --record", _rcall, ["--answer", answer])):
        for k, add in enumerate(({"steps": [REC_STEP2], "captures": [CAP]}, {"steps": [REC_STEP2], "captures": []})):
            code, out, err = verb("walk-append", top, "--from", _json_file(tmp, add, "wa-%d.json" % k), *more,
                                  wid="W-001" if verb is _wcall else "U-001")
            _refused(code, out, err, WHY_STEPS_FILE)
            _eq(_IO["writes"], 0, name + ": nothing written")
    _eq((_wget(top), _rget(top), (_wstat(top), _rstat(top))),
        (_ec_example().encode("utf-8"), _ec_record().encode("utf-8"), before), "the walkthrough and the record")


def case_walk_check_image_outside_class(tmp):
    """A hand-written capture's image outside both classes, /etc/x.png, is in shape, named none, counted in
    images_outside_class and never printed. On read image is optional, a capture without one gaining no key; it is
    read as YAML reads its scalar -- plain, single-quoted, or with an escape YAML defines -- and one empty, null, or
    holding an escape YAML does not define is none; a capture whose slot is outside its class has no entry, its slot
    counted as before, and its image, where none, counted in images_outside_class all the same. A CRLF file reads
    alike."""
    line = "  - { slot: img-order-form, after_step: 2, shows: \"the empty order form with the item panel open\" }\n"
    _eq(_ec_example().count(line), 1, "EC section 4's capture line")
    data = _ec_example().replace(line, line[:-3] + ", image: \"/etc/x.png\" }\n")
    top = os.path.join(tmp, "one")
    _wput(top, data)
    code, out, err = _wcall("walk-check", top)
    _eq((code, err, _obj(out)), (0, "", dict(_wok([1, 2], slots=[dict(EC_SLOTS[0], image_kind="none")], ret=[1, 2]),
                                            images_outside_class=1)), "/etc/x.png")
    _true("/etc" not in out, "an image outside its class is never printed")
    caps = ("  - { slot: s-1, after_step: 1, shows: \"x\", image: \"/etc/x.png\" }\n"
            "  - slot: s-2\n    after_step: 2\n    image: docs/a.png\n"
            "  - { slot: s-3, image: 'https://cdn.example/x.png' }\n"
            "  - { slot: s-4, image: \"docs/a\\x2epng\" }\n"
            "  - { slot: s-5, image: \"docs/a\\q.png\" }\n"
            "  - { slot: s-6, image: null }\n"
            "  - slot: s-7\n    image:\n"
            "  - { slot: ../x, image: \"/etc/y.png\" }\n"
            "  - { slot: ../y, image: docs/b.png }\n")
    want = dict(_wok([1, 2], outside=2, slots=EC_SLOTS + [
        {"slot": "s-1", "after_step": 1, "image_kind": "none"},
        {"slot": "s-2", "after_step": 2, "image": "docs/a.png", "image_kind": "path"},
        {"slot": "s-3", "after_step": None, "image_kind": "url"},
        {"slot": "s-4", "after_step": None, "image": "docs/a.png", "image_kind": "path"},
        {"slot": "s-5", "after_step": None, "image_kind": "none"},
        {"slot": "s-6", "after_step": None, "image_kind": "none"},
        {"slot": "s-7", "after_step": None, "image_kind": "none"}], ret=[1, 2]), images_outside_class=5)
    for name, text in (("lf", _ec_example() + caps), ("crlf", (_ec_example() + caps).replace("\n", "\r\n"))):
        top = os.path.join(tmp, name)
        _wput(top, text)
        code, out, err = _wcall("walk-check", top)
        _eq((code, err, _obj(out)), (0, "", want), name)
        _true("/etc" not in out and "cdn.example" not in out and "\\q" not in out, name + ": nothing out printed")


def case_walk_check_no_image_unchanged(tmp):
    """Where no capture holds image, walk-check prints neither image key: on EC section 4's first example, a literal
    taken from the script before the key, byte for byte, the six keys of a step's retarget and removal after it and
    the four of the attestations after those; on captures: [], a block capture, and one whose slot is outside its
    class, no image key at all."""
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    _eq(_wcall("walk-check", top), (0, EC_CHECK_OUT, ""), "EC section 4's example")
    head = "walkthrough:\n  id: W-001\n  unit: U-001\n"
    for name, data in (("empty", head + "captures: []\n"), ("block", head + "captures:\n  - slot: a\n    shows: x\n"),
                       ("outside", head + "captures:\n  - { slot: ../x, after_step: 1 }\n")):
        _wput(top, data)
        code, out, err = _wcall("walk-check", top)
        _eq((code, err, _obj(out)["shape"]), (0, "", "ok"), name)
        _true("image" not in out, name + ": no image key")


def case_walk_new_from_record(tmp):
    """walk-new --from holding from_record and a record_step takes, from EC section 4's record example, the record's
    role, environment and preconditions and its confirmed step 1 -- action, target and expect, decoded from its lines,
    its result dropped -- and writes the bytes walk-new writes from the equivalent full --from, no result: among them;
    the record keeps its bytes and inode. A CRLF record reads as the same record and gives the same bytes. Escaped
    texts come back as their texts, and three preconditions in the record's order; record_step without from_record,
    twice, and from_record with no record_step and with captures, each take what they name and no more."""
    full = dict(REC_SPEC, steps=[REC_SPEC["steps"][0], FROM_STEP2])
    for name, data in (("lf", _ec_record()), ("crlf", _ec_record().replace("\n", "\r\n")), ("full", None)):
        top = os.path.join(tmp, name)
        os.makedirs(os.path.join(top, BACKLOG_DIR))
        if data is not None:
            _rput(top, data)
        before = _rstat(top) if data is not None else None
        code, out, err = _wnew(top, tmp, FROM_SPEC if data is not None else full, name)
        _eq((code, err, _obj(out)), (0, "", {"created": True, "steps": [1, 2]}), name)
        _eq(_wget(top, "U-001").decode("utf-8"), FROM_TEXT, name)
        _true(b"result:" not in _wget(top, "U-001"), name + ": no result")
        if data is not None:
            _eq((_rget(top), _rstat(top)), (data.encode("utf-8"), before), name + ": the record untouched")
            _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR, WALK_DIR))), ["U-001.yml"], name + ": one file")
    escaped = REC_HEAD.replace("  role: \"customer\"", "  role: \"customer \\\"admin\\\" \\u202E\"").replace(
        "  - \"catalog seeded\"", "  - \"z\"\n  - \"a \\\\ b\"\n  - \"m\"") + (
        "  - n: 1\n    action: click\n    target: { label: \"Add \\\"item\\\"\", value: \"x\" }\n"
        "    expect: { kind: \"visible\", text: \"\\u2066y\" }\n    result: { outcome: confirmed }\n")
    step1 = {"action": "click", "target": {"label": "Add \"item\"", "value": "x"},
             "expect": {"kind": "visible", "text": "\u2066y"}}
    head = {"role": "r", "environment": "e", "preconditions": []}
    capture = {"slot": "s", "after_step": 1, "shows": "x", "image": "docs/s.png"}
    for name, record, spec, equal in (
            ("escaped", escaped, {"unit": "U-001", "from_record": True, "steps": [{"record_step": 1}]},
             dict(REC_SPEC, role="customer \"admin\" \u202e", preconditions=["z", "a \\ b", "m"], steps=[step1])),
            ("step-twice", _ec_record(), dict(head, unit="U-001", steps=[{"record_step": 1}, {"record_step": 1}]),
             dict(head, unit="U-001", steps=[REC_SPEC["steps"][0]] * 2)),
            ("head-alone", _ec_record(), {"unit": "U-001", "from_record": True, "steps": [FROM_STEP2],
                                          "captures": [capture]},
             dict(REC_SPEC, steps=[FROM_STEP2], captures=[capture]))):
        texts = []
        for k, (got_spec, rec) in enumerate(((spec, record), (equal, None))):
            top = os.path.join(tmp, "%s-%d" % (name, k))
            os.makedirs(os.path.join(top, BACKLOG_DIR))
            if rec is not None:
                _rput(top, rec)
                _eq(_rcheck(top)["form"], WRITTEN, name + ": the record in form")
            code, out, err = _wnew(top, tmp, got_spec, "%s-%d" % (name, k))
            _eq((code, err), (0, ""), "%s %d" % (name, k))
            texts.append(_wget(top, "U-001"))
        _eq(texts[0], texts[1], name + ": the bytes of the equivalent full --from")
        _true(b"result:" not in texts[0], name + ": no result")


def case_walk_new_record_step_refused(tmp):
    """A record_step naming a differs step (2), a blocked one (3) or none (9) is exit 3, record-step, line and reason
    null, nothing written, with from_record or without it. A record_step or a from_record outside its class -- 0, -1,
    a boolean, a string, a float, ten digits, a second key, null; from_record false, 1, a string or null, or beside
    role, environment or preconditions; record_step with no head -- is exit 2, --from read and the record not. walk-new
    --record, walk-append and walk-append --record refuse record_step and from_record alike. With the walkthrough
    already standing, the record's refusal still comes first, never exists, the walkthrough as it was."""
    one = REC_SPEC["steps"][0]
    head = {k: REC_SPEC[k] for k in ("role", "environment", "preconditions")}
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    before = _rstat(top)
    step = {"refused": "record-step", "line": None, "reason": None}
    for n in (2, 3, 9):
        for k, spec in enumerate(({"unit": "U-001", "from_record": True, "steps": [{"record_step": n}]},
                                  dict(head, unit="U-001", steps=[one, {"record_step": n}]))):
            code, out, err = _wnew(top, tmp, spec, "step-%d-%d" % (n, k))
            _eq((code, err, _obj(out), _IO["writes"]), (3, "", step, 0), "record_step %d (%d)" % (n, k))
            _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), "%d: nothing made" % n)
    for name, spec in (
            ("step-0", {"record_step": 0}), ("step-negative", {"record_step": -1}),
            ("step-bool", {"record_step": True}),
            ("step-string", {"record_step": "1"}), ("step-float", {"record_step": 1.0}),
            ("step-ten-digits", {"record_step": 1000000000}), ("step-null", {"record_step": None}),
            ("step-two-keys", {"record_step": 1, "action": "click"})):
        code, out, err = _wnew(top, tmp, {"unit": "U-001", "from_record": True, "steps": [spec]}, name)
        _refused(code, out, err, WHY_STEPS_FILE)
        _eq(_IO["reads"], 1, name + ": the record not read")
    for name, spec in (
            ("from-false", {"unit": "U-001", "from_record": False, "steps": [one]}),
            ("from-one", {"unit": "U-001", "from_record": 1, "steps": [one]}),
            ("from-string", {"unit": "U-001", "from_record": "true", "steps": [one]}),
            ("from-null", {"unit": "U-001", "from_record": None, "steps": [one]}),
            ("from-role", {"unit": "U-001", "from_record": True, "role": "customer", "steps": [one]}),
            ("from-environment", {"unit": "U-001", "from_record": True, "environment": "staging", "steps": [one]}),
            ("from-preconditions", {"unit": "U-001", "from_record": True, "preconditions": [], "steps": [one]}),
            ("from-all", dict(REC_SPEC, from_record=True)),
            ("no-head", {"unit": "U-001", "steps": [{"record_step": 1}]}),
            ("no-unit", {"from_record": True, "steps": [one]})):
        code, out, err = _wnew(top, tmp, spec, name)
        _refused(code, out, err, WHY_STEPS_FILE)
        _eq(_IO["reads"], 1, name + ": the record not read")
    _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), "nothing made")
    answer = _json_file(tmp, {"outcome": "confirmed"}, "answer.json")
    other = os.path.join(tmp, "other")
    os.makedirs(os.path.join(other, BACKLOG_DIR))
    for k, spec in enumerate((dict(REC_SPEC, steps=[{"record_step": 1}]),
                              {"unit": "U-001", "from_record": True, "steps": [one]})):
        code, out, err = _rcall("walk-new", other, "--from", _json_file(tmp, spec, "rn-%d.json" % k),
                                "--answer", answer)
        _refused(code, out, err, WHY_STEPS_FILE)
    _true(not os.path.lexists(_rdir(other)), "walk-new --record: nothing made")
    _wput(top, _ec_example())
    walk = _wstat(top)
    for k, add in enumerate(({"steps": [{"record_step": 1}]}, {"steps": [one], "from_record": True})):
        for verb, more, wid in ((_wcall, [], "W-001"), (_rcall, ["--answer", answer], "U-001")):
            code, out, err = verb("walk-append", top, "--from", _json_file(tmp, add, "wa-%d.json" % k), *more, wid=wid)
            _refused(code, out, err, WHY_STEPS_FILE)
            _eq(_IO["writes"], 0, "walk-append: nothing written")
    _eq((_wget(top), _rget(top), _wstat(top), _rstat(top)),
        (_ec_example().encode("utf-8"), _ec_record().encode("utf-8"), walk, before), "the walkthrough and the record")
    _wput(top, _ec_example(), "U-001")
    standing = (_wget(top, "U-001"), _wstat(top, "U-001"))
    code, out, err = _wnew(top, tmp, {"unit": "U-001", "from_record": True, "steps": [{"record_step": 9}]}, "standing")
    _eq((code, err, _obj(out), _IO["writes"]), (3, "", step, 0), "standing: record-step, not exists")
    _eq((_wget(top, "U-001"), _wstat(top, "U-001")), standing, "standing: the walkthrough as it was")


def case_walk_new_record_absent(tmp):
    """walk-new taking from the record where nothing stands at its path -- records absent, or no entry of that name in
    it -- is exit 3, record-absent, line and reason null, nothing made, by from_record or a record_step alike. Anything
    else standing there is the reader's to refuse, exit 2, with its own line, nothing read or written: a link, one to
    nothing among them, a FIFO, a directory; records a link, one to nothing, or a file. --from's own class is tested
    first: outside it, exit 2, where no record stands; and the name last: with the walkthrough already standing,
    record-absent, never exists, the walkthrough as it was."""
    absent = {"refused": "record-absent", "line": None, "reason": None}
    head = {k: REC_SPEC[k] for k in ("role", "environment", "preconditions")}
    one = REC_SPEC["steps"][0]
    for name, spec in (("no-records", {"unit": "U-001", "from_record": True, "steps": [one]}),
                       ("no-record", {"unit": "U-001", "from_record": True, "steps": [one]}),
                       ("step-alone", dict(head, unit="U-001", steps=[{"record_step": 1}]))):
        top = os.path.join(tmp, name)
        os.makedirs(os.path.join(top, BACKLOG_DIR) if name == "no-records" else _rdir(top))
        code, out, err = _wnew(top, tmp, spec, name)
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", absent, 0), name)
        _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), name + ": no walkthroughs made")
        _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR))), [] if name == "no-records" else [RECORD_DIR], name)
        bad = dict(spec, captures=[dict(CAP, after_step=9)])
        code, out, err = _wnew(top, tmp, bad, name + "-bad")
        _refused(code, out, err, WHY_STEPS_FILE)
        _wput(top, _ec_example(), "U-001")
        standing = (_wget(top, "U-001"), _wstat(top, "U-001"))
        code, out, err = _wnew(top, tmp, spec, name + "-standing")
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", absent, 0), name + ": standing, record-absent, not exists")
        _eq((_wget(top, "U-001"), _wstat(top, "U-001")), standing, name + ": standing, the walkthrough as it was")
    elsewhere = os.path.join(tmp, "elsewhere")
    _rput(elsewhere, _ec_record())
    nothing = os.path.join(tmp, "nothing")

    def records_as(make):
        def put(top):
            os.rmdir(_rdir(top))
            make(_rdir(top))
        return put
    for name, why, put in (
            ("link", WHY_RECORD_FILE, lambda top: os.symlink(_rpath(elsewhere), _rpath(top))),
            ("dangling", WHY_RECORD_FILE, lambda top: os.symlink(nothing, _rpath(top))),
            ("fifo", WHY_RECORD_FILE, lambda top: os.mkfifo(_rpath(top))),
            ("dir", WHY_RECORD_FILE, lambda top: os.mkdir(_rpath(top))),
            ("records-link", WHY_RECORD_DIR, records_as(lambda p: os.symlink(_rdir(elsewhere), p))),
            ("records-dangling", WHY_RECORD_DIR, records_as(lambda p: os.symlink(nothing, p))),
            ("records-file", WHY_RECORD_DIR, records_as(lambda p: open(p, "wb").close()))):
        top = os.path.join(tmp, name)
        os.makedirs(_rdir(top))
        put(top)
        code, out, err = _wnew(top, tmp, {"unit": "U-001", "from_record": True, "steps": [one]}, name)
        _refused(code, out, err, why)
        _eq((_IO["reads"], _IO["writes"]), (1, 0), name + ": the record not read, nothing written")
        _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), name + ": nothing made")
    _eq(_rget(elsewhere), _ec_record().encode("utf-8"), "the link's target")
    _eq(os.listdir(_rdir(elsewhere)), ["U-001.yml"], "nothing made there")
    # records readable and not searchable: whether a record stands there cannot be told, so it is no record-absent but
    # the reader's refusal. Where the mode binds nobody (a superuser), the row has nothing to test.
    top = os.path.join(tmp, "unsearchable")
    _rput(top, _ec_record())
    os.chmod(_rdir(top), 0o400)
    try:
        try:
            os.stat(_rpath(top))
            binds = False
        except PermissionError:
            binds = True
        if binds:
            code, out, err = _wnew(top, tmp, {"unit": "U-001", "from_record": True, "steps": [one]}, "unsearchable")
            _refused(code, out, err, WHY_RECORD_FILE)
    finally:
        os.chmod(_rdir(top), 0o700)


def case_walk_new_record_out_of_form(tmp):
    """walk-new taking from a record out of its form is exit 3, record-form, with walk-check --record's line and
    reason -- a comment line, line -- and from one out of its shape, with walk-check's -- a captures:, top-key; from a
    record whose unit is not --from's, U-002, record-form with line null and reason unit, a word no shape or form
    reason is. record-form comes before record-step, and before exists, with the walkthrough already standing; nothing
    is written, the record keeps its bytes and the walkthrough its own."""
    rec = _ec_record()
    target1 = "    target: \"/orders/new\"\n"
    comment = rec.replace(target1, "    # by hand\n" + target1)
    shape = rec + "captures: []\n"
    unit2 = rec.replace("  unit: U-001\n", "  unit: U-002\n")
    head = {k: REC_SPEC[k] for k in ("role", "environment", "preconditions")}
    for name, data, line, reason in (("comment", comment, _line_of(comment, "    # by hand"), "line"),
                                     ("shape", shape, _line_of(shape, "captures: []"), "top-key"),
                                     ("unit", unit2, None, "unit")):
        top = os.path.join(tmp, name)
        _rput(top, data)
        before = _rstat(top)
        for k, spec in enumerate(({"unit": "U-001", "from_record": True, "steps": [{"record_step": 1}]},
                                  {"unit": "U-001", "from_record": True, "steps": [{"record_step": 9}]},
                                  dict(head, unit="U-001", steps=[{"record_step": 9}]))):
            code, out, err = _wnew(top, tmp, spec, "%s-%d" % (name, k))
            _eq((code, err, _obj(out), _IO["writes"]),
                (3, "", {"refused": "record-form", "line": line, "reason": reason}, 0), "%s %d" % (name, k))
        _eq((_rget(top), _rstat(top)), (data.encode("utf-8"), before), name + ": the record untouched")
        _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), name + ": nothing made")
        _wput(top, _ec_example(), "U-001")
        standing = (_wget(top, "U-001"), _wstat(top, "U-001"))
        code, out, err = _wnew(top, tmp, {"unit": "U-001", "from_record": True, "steps": [{"record_step": 1}]},
                               name + "-standing")
        _eq((code, err, _obj(out), _IO["writes"]),
            (3, "", {"refused": "record-form", "line": line, "reason": reason}, 0), name + ": standing, not exists")
        _eq((_wget(top, "U-001"), _wstat(top, "U-001")), standing, name + ": standing, the walkthrough as it was")
    _eq(_rcheck(os.path.join(tmp, "unit"))["form"], WRITTEN, "U-002's record is in its form")
    _true("unit" not in WALK_REASONS + FORM_REASONS, "unit is no shape or form reason")


def case_walk_new_unchanged_without_new_keys(tmp):
    """Without captures, record_step and from_record -- or with captures [] -- walk-new prints and writes what it did
    before them: stdout and the file's bytes equal literals taken from the script before it (base 9bf68569d), the
    comment above each top-level key, which came later, aside."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    one = ('{\n  "created": true,\n  "steps": [\n    1\n  ]\n}\n',
           b'walkthrough:\n  id: U-002\n  unit: U-001\n  role: "customer"\n  environment: "staging"\n'
           b'preconditions:\n  - "catalog seeded"\nsteps:\n  - n: 1\n    action: navigate\n'
           b'    target: "/orders/new"\n    expect: { kind: "heading", text: "New order" }\n')
    three = ('{\n  "created": true,\n  "steps": [\n    1,\n    2,\n    3\n  ]\n}\n',
             b'walkthrough:\n  id: U-003\n  unit: U-001\n  role: "customer \\"admin\\""\n'
             b'  environment: "staging \\u202E"\npreconditions: []\nsteps:\n  - n: 1\n    action: navigate\n'
             b'    target: "/orders/new"\n    expect: { kind: "heading", text: "New order" }\n  - n: 2\n'
             b'    action: click\n    target: { label: "Add \\"item\\"" }\n'
             b'    expect: { kind: "visible", label: "Item details" }\n  - n: 3\n    action: wait\n'
             b'    target: ""\n    expect: { kind: "visible" }\n')
    empty = dict(NEW_SPEC, preconditions=[])
    for wid, spec, (stdout, data) in (("U-002", REC_SPEC, one), ("U-003", empty, three),
                                      ("U-002", dict(REC_SPEC, captures=[]), one),
                                      ("U-003", dict(empty, captures=[]), three)):
        if os.path.lexists(_wpath(top, wid)):
            os.remove(_wpath(top, wid))
        code, out, err = _wnew(top, tmp, spec, wid + str(len(spec)), wid=wid)
        _eq((code, out, err), (0, stdout, ""), wid + " stdout")
        _eq(_wget(top, wid).decode("utf-8"), _prot(data.decode("utf-8")), wid + " bytes")
    _true(not os.path.lexists(_rdir(top)), "no records made")


def case_walk_ec_captured_example_in_shape(tmp):
    """EC section 4's captured example, read from the reference itself, is in shape, its one slot's image a path,
    printed; and walk-new writes it byte for byte from the --from holding its values."""
    _eq(_ec_text().count(IMAGE_LEAD), 1, "the paragraph's lead, once")
    example = _ec_captured()
    top = os.path.join(tmp, "top")
    _wput(top, example, "U-002")
    slot = {"slot": "step-1", "after_step": 1, "image": "docs/assets/U-002/step-1.png", "image_kind": "path"}
    _eq(_wcheck(top, "U-002"), dict(_wok([1], slots=[slot], wid="U-002", unit="U-002", ret=[1]),
                                    images_outside_class=0))
    spec = {"unit": "U-002", "role": "customer", "environment": "staging", "preconditions": [],
            "steps": [{"action": "navigate", "target": "/orders/new",
                       "expect": {"kind": "heading", "text": "New order"}}],
            "captures": [{"slot": "step-1", "after_step": 1, "shows": "the empty order form",
                          "image": "docs/assets/U-002/step-1.png"}]}
    top = os.path.join(tmp, "new")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    code, out, err = _wnew(top, tmp, spec, "captured", wid="U-002")
    _eq((code, err), (0, ""), "walk-new")
    _eq(_wget(top, "U-002"), _prot(example).encode("utf-8"), "walk-new writes the captured example")


def case_walk_capture_keys_pinned(tmp):
    """EC section 4's *In shape* bullet names a capture's keys, exactly CAPTURE_KEYS, in order; its *Out of shape*
    bullet counts them in words. *A capture's image* gives the two classes as the script holds them: IMAGE_PATH as
    IMAGE_PATH_RE's pattern, anchored, its one regular expression; at most IMAGE_PATH_CAP bytes; a URL opening
    URL_PREFIX, at most URL_CAP characters; each once."""
    sec = _ec_section(4)
    lines = sec[sec.index(WALK_LEAD):].split("\n")
    bullet = next(ln for ln in lines if ln.startswith("- **In shape:**"))
    _eq(bullet.count(CAPTURE_KEYS_PHRASE), 1, "the In shape bullet names the keys once")
    span = bullet.split(CAPTURE_KEYS_PHRASE, 1)[1].split(";", 1)[0]
    _eq(tuple(re.findall(r"`([a-z_]+)`", span)), CAPTURE_KEYS, "the In shape bullet's capture keys")
    out = next(ln for ln in lines if ln.startswith("- **Out of shape**"))
    _eq(out.count("with its keys among the %s (`capture`)" % NUMBER_WORDS[len(CAPTURE_KEYS)]), 1,
        "the Out of shape bullet counts them")
    para = sec[sec.index(IMAGE_LEAD):].split("\n\n", 1)[0]
    _eq(re.findall(r"`(\^[^`]*\$)`", para), ["^" + IMAGE_PATH_RE.pattern + "$"], "IMAGE_PATH, as the script's")
    for text in ("at most {:,} bytes".format(IMAGE_PATH_CAP), "opening `%s`" % URL_PREFIX,
                 "at most {:,} characters".format(URL_CAP)):
        _eq(para.count(text), 1, "the paragraph gives " + text)


def case_capture_image_path_pinned(tmp):
    """docs-capture.md's pre-placement test -- which /docs-capture runs at its Phase 8 on each image's placement path,
    in the place of the walk's class test's ref, which needs a page -- holds IMAGE_PATH's pattern once in that file,
    as one raw Python literal equal to IMAGE_PATH_RE.pattern. walk-new's class is the authority: run from the file's
    own bytes on a path in the class, one holding a space, one whose extension is upper case, one climbing out by ..,
    one with text after its extension and one over IMAGE_PATH_CAP bytes, the program agrees with _image_class, which
    walk-new holds a capture's image to, and, on each within the cap, with IMAGE_PATH_RE -- printing the path and
    exiting 0 where the class takes it, and printing class and exiting 1 where not; and a path holding an empty or a
    . segment it prints made plain, in that class. The last two inputs catch a program that matches a prefix only, or
    that drops the cap."""
    with open(DC_PATH, encoding="utf-8") as fh:
        dc = fh.read()
    literal = 'r"' + IMAGE_PATH_RE.pattern + '"'
    _eq(dc.count(IMAGE_PATH_RE.pattern), 1, "docs-capture.md holds IMAGE_PATH's pattern once")
    _eq(dc.count(literal), 1, "as one raw Python literal")
    at = dc.index(literal)
    start, end = dc.rfind(INLINE_LEAD, 0, at), dc.find("'", at)
    _true(start != -1 and "'" not in dc[start + len(INLINE_LEAD):at] and end != -1,
          "the literal stands inside a python3 -I -X utf8 -c program")
    program = dc[start + len(INLINE_LEAD):end]
    long_path = "a/" * 2100 + "x.png"
    _true(IMAGE_PATH_RE.fullmatch(long_path) is not None and len(long_path.encode("utf-8")) > IMAGE_PATH_CAP,
          "the long path is in the pattern and over the cap, so the cap alone refuses it")
    for path in ("docs/assets/U-1/step-1.png", "docs/a b.png", "docs/x.PNG", "../x.png", "docs/x.png.md", long_path):
        takes = _image_class(path) == "path"
        if path != long_path:
            _eq(IMAGE_PATH_RE.fullmatch(path) is not None, takes,
                "walk-new's class and IMAGE_PATH_RE agree on %r" % path)
        ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", program, path], capture_output=True)
        _eq((ran.returncode, ran.stdout.decode("utf-8", "replace")), (0, path + "\n") if takes else (1, "class\n"),
            "the pre-placement test on %r" % path[:40])
    # A path it makes plain -- an empty or a . segment set aside -- comes out in walk-new's class, never as given.
    for path, plain in (("docs//assets/U-1/step-1.png", "docs/assets/U-1/step-1.png"),
                        ("./internal/x.png", "internal/x.png")):
        ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", program, path], capture_output=True)
        _eq((ran.returncode, ran.stdout.decode("utf-8", "replace")), (0, plain + "\n"), "made plain: %r" % path)
        _eq(_image_class(plain), "path", "and in walk-new's class")


# ---- backlog-run.md section 11's image program: save ----

# The name save gives its temporary file in the capture folder, before it links it to notes.md.
SAVE_TMP = ".dc-notes-"
SHOTS = ["01-form.png", "02-item.png"]


def _image_program():
    """backlog-run.md section 11's image program: the text between its INLINE_LEAD and the quote closing it, read
    from the reference's own bytes, as case_slot_comment_pinned reads docs-verify.md's slot program, so every save
    case runs the program the reference gives its commands, never a copy; it holds save's temporary name once."""
    with open(BR_PATH, encoding="utf-8") as fh:
        br = fh.read()
    sec = br[br.index("\n## 11. Images\n"):br.index("\n## 12. ")]
    lead = INLINE_LEAD
    start = sec.index(lead, sec.index("**The image program**")) + len(lead)
    program = sec[start:sec.index("'", start)]
    _eq(program.count('"' + SAVE_TMP + '"'), 1, "the image program holds save's temporary name once")
    return program


def _devino(path):
    s = os.stat(path)
    return "%d:%d" % (s.st_dev, s.st_ino)


def _save_fixture(tmp, data=b"01. Open the order form.\n02. Add an item.\n"):
    """A capture folder holding two screenshots, and the run's draft in a walk directory beside it: (the folder, the
    draft, the folder's <dev>:<ino>, the draft's SHA-256)."""
    folder, walk = os.path.join(tmp, "capture"), os.path.join(tmp, "walk")
    os.makedirs(folder)
    os.makedirs(walk)
    for name in SHOTS:
        with open(os.path.join(folder, name), "wb") as fh:
            fh.write(b"\x89PNG\r\n\x1a\n")
    draft = os.path.join(walk, "draft.md")
    with open(draft, "wb") as fh:
        fh.write(data)
    return folder, draft, _devino(folder), hashlib.sha256(data).hexdigest()


def _save(folder, draft, devino, digest):
    """save, run from backlog-run.md's bytes as its command runs it, each value one argument: (exit, stdout,
    stderr)."""
    ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", _image_program(), "save", folder, draft, devino, digest],
                         capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
    return ran.returncode, ran.stdout.decode("utf-8", "replace"), ran.stderr.decode("utf-8", "replace")


SAVE_CALLS = ("fsync", "fstat", "read", "unlink")
SAVE_EIO = OSError(errno.EIO, "failed (the self-test's)")


def _save_in(folder, draft, devino, digest, link=None, opened=None, fail=None, before=None):
    """save, run in this process from backlog-run.md's bytes: os.link replaced by `link` where one is given, and
    `opened(path, flags)` called before each os.open the program makes. For each of SAVE_CALLS, `before`, {name: f},
    calls f(n) before the program's n-th call of os.<name>, from 1, and `fail`, {name: (numbers, exception)}, makes
    the calls of those numbers raise it. Each descriptor the program opened is closed after it. (exit, stdout)."""
    real = {n: getattr(os, n) for n in ("link", "open") + SAVE_CALLS}
    argv, fds, counts, code, out = sys.argv, [], dict.fromkeys(SAVE_CALLS, 0), None, io.StringIO()

    def opener(path, flags, mode=0o777, *, dir_fd=None):
        if opened:
            opened(path, flags)
        fd = real["open"](path, flags, mode, dir_fd=dir_fd)
        fds.append(fd)
        return fd

    def counted(name):
        def call(*args, **kwargs):
            counts[name] += 1
            if before and name in before:
                before[name](counts[name])
            if fail and name in fail and counts[name] in fail[name][0]:
                raise fail[name][1]
            return real[name](*args, **kwargs)
        return call

    try:
        if link is not None:
            os.link = link
        os.open, sys.argv = opener, ["-c", "save", folder, draft, devino, digest]
        for name in SAVE_CALLS:
            setattr(os, name, counted(name))
        with contextlib.redirect_stdout(out):
            try:
                exec(compile(_image_program(), BR_PATH, "exec"), {"__name__": "__main__"})
            except SystemExit as e:
                code = e.code
    finally:
        for name, f in real.items():
            setattr(os, name, f)
        sys.argv = argv
        for fd in sorted(set(fds)):
            try:
                os.close(fd)
            except OSError:
                pass
    return code, out.getvalue()


def _link_raising(code, before=None):
    """An os.link that raises `code`, having run `before` first where one is given."""
    def link(*args, **kwargs):
        if before:
            before()
        raise OSError(code, os.strerror(code))
    return link


def _place_in(top, rel, copy, state, link=None):
    """The image program's place, run in this process from backlog-run.md's bytes, os.link replaced by `link` where one
    is given: its exit."""
    real, argv = os.link, sys.argv
    try:
        os.link, sys.argv = link or real, ["-c", "place", top, rel, copy, state]
        exec(compile(_image_program(), BR_PATH, "exec"), {"__name__": "__main__"})
    except SystemExit as e:
        return e.code
    finally:
        os.link, sys.argv = real, argv


def case_image_place_link_fallback(tmp):
    """place puts a new image at its path, making the folders on the way: linked there, or, where the file system
    makes no hard link, created there exclusively instead. Exit 0, the copy's bytes at the path, nothing left beside it.
    A file another hand placed before the create stands, exit 1; and a link failing otherwise places nothing, exit 1."""
    copy = os.path.join(tmp, "img-1")
    with open(copy, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" * 9000)  # more than one block
    for k, code in enumerate([None] + sorted(NO_HARD_LINK)):
        top = os.path.join(tmp, "top-%d" % k)
        os.makedirs(top)
        what = "a link" if code is None else errno.errorcode[code]
        _eq(_place_in(top, "docs/assets/U-1/a.png", copy, "absent", None if code is None else _link_raising(code)), 0, what)
        folder = os.path.join(top, "docs", "assets", "U-1")
        _eq((_bytes_of(os.path.join(folder, "a.png")), os.listdir(folder)), (_bytes_of(copy), ["a.png"]), what)
    theirs = os.path.join(folder, "b.png")

    def hand():
        with open(theirs, "wb") as fh:
            fh.write(b"theirs")
    _eq(_place_in(top, "docs/assets/U-1/b.png", copy, "absent", _link_raising(errno.EPERM, hand)), 1, "another hand's")
    _eq((_bytes_of(theirs), sorted(os.listdir(folder))), (b"theirs", ["a.png", "b.png"]), "it stands")
    _eq(_place_in(top, "docs/assets/U-1/c.png", copy, "absent", _link_raising(errno.EIO)), 1, "a link failing otherwise")
    _eq(sorted(os.listdir(folder)), ["a.png", "b.png"], "nothing placed")


def _save_left(folder):
    """The folder's names besides its screenshots, in order."""
    return sorted(n for n in os.listdir(folder) if n not in SHOTS)


def case_image_save_writes(tmp):
    """save writes the approved draft into the capture folder as notes.md, once: it prints saved and exits 0;
    notes.md's bytes are the draft's, a regular file of one link, mode 0666 less the umask; and nothing else in the
    folder changed -- no .dc-notes- file left beside it. A draft of exactly 1 MiB, the read's bound, is saved too."""
    folder, draft, devino, digest = _save_fixture(tmp)
    _eq(_save(folder, draft, devino, digest), (0, "saved\n", ""), "save")
    notes = os.path.join(folder, "notes.md")
    _eq(_bytes_of(notes), _bytes_of(draft), "notes.md holds the draft's bytes")
    mask = os.umask(0)
    os.umask(mask)
    st = os.lstat(notes)
    _eq((stat.S_ISREG(st.st_mode), st.st_nlink, stat.S_IMODE(st.st_mode)), (True, 1, 0o666 & ~mask),
        "a regular file of one link, mode 0666 less the umask")
    _eq(_save_left(folder), ["notes.md"], "notes.md alone added; no .dc-notes- file left")
    sub = os.path.join(tmp, "bound")
    os.makedirs(sub)
    folder, draft, devino, digest = _save_fixture(sub, b"01. x\n" * 174762 + b"0123")
    _eq((len(_bytes_of(draft)), _save(folder, draft, devino, digest)), (1048576, (0, "saved\n", "")),
        "a draft of exactly 1 MiB")
    _eq(_bytes_of(os.path.join(folder, "notes.md")), _bytes_of(draft), "its bytes saved whole")


def case_image_save_refuses_existing(tmp):
    """A notes.md already in the folder is never written over: save prints exists and exits 1, its bytes unchanged,
    no .dc-notes- file left. A notes.md that is a link, its target absent, is refused alike, nothing followed: the
    link stands and its target is never made."""
    folder, draft, devino, digest = _save_fixture(tmp)
    notes = os.path.join(folder, "notes.md")
    with open(notes, "wb") as fh:
        fh.write(b"01. The person's own line.\n")
    _eq(_save(folder, draft, devino, digest), (1, "exists\n", ""), "save where a notes.md stands")
    _eq(_bytes_of(notes), b"01. The person's own line.\n", "its bytes unchanged")
    _eq(_save_left(folder), ["notes.md"], "no .dc-notes- file left")
    os.unlink(notes)
    target = os.path.join(tmp, "elsewhere.md")
    os.symlink(target, notes)
    _eq(_save(folder, draft, devino, digest), (1, "exists\n", ""), "save where notes.md is a link")
    _true(os.path.islink(notes) and not os.path.lexists(target), "the link stands, its target never made")
    _eq(_save_left(folder), ["notes.md"], "no .dc-notes- file left")


def case_image_save_refuses_moved_folder(tmp):
    """save holds the folder to the <dev>:<ino> it is given: another directory's prints moved and exits 1; so does the
    folder replaced by a link to the very directory it was, which O_NOFOLLOW alone refuses, the device and inode
    being that directory's; and so does the folder gone. A path whose last segment is empty, . or .. -- the link
    with a / or a /. after it, which would carry it past O_NOFOLLOW, and the directory itself with a / after it --
    prints moved before anything is opened. Nothing is written in either directory."""
    folder, draft, devino, digest = _save_fixture(tmp)
    other = os.path.join(tmp, "other")
    os.makedirs(other)
    _eq(_save(folder, draft, _devino(other), digest), (1, "moved\n", ""), "another directory's <dev>:<ino>")
    _eq(_save(folder + "/", draft, devino, digest), (1, "moved\n", ""), "the folder with a / after it")
    was = os.path.join(tmp, "capture-was")
    os.rename(folder, was)
    os.symlink(was, folder)
    _eq(_save(folder, draft, devino, digest), (1, "moved\n", ""), "the folder replaced by a link to it")
    for tail in ("/", "/."):
        _eq(_save(folder + tail, draft, devino, digest), (1, "moved\n", ""), "the link with %s after it" % tail)
    os.unlink(folder)
    _eq(_save(folder, draft, devino, digest), (1, "moved\n", ""), "the folder gone")
    _eq((_save_left(was), os.listdir(other)), ([], []), "nothing written in either directory")


def case_image_save_hash_mismatch(tmp):
    """save reads the draft once and holds it to the approved hash: a draft that is not the hashed bytes prints hash
    and exits 1. A draft that is no regular file -- a link to a file holding the hashed bytes, a FIFO, which it never
    blocks on, a directory, or nothing -- prints not-file and exits 1. A draft past 1 MiB, the read's bound, prints
    hash though the hash given is its own; and any failure of the read, a MemoryError among them, prints not-file,
    never a traceback. Nothing is written in any of them."""
    folder, draft, devino, digest = _save_fixture(tmp)
    _eq(_save(folder, draft, devino, hashlib.sha256(b"01. Other bytes.\n").hexdigest()), (1, "hash\n", ""),
        "a draft that is not the hashed bytes")
    big = b"01. x\n" * 174762 + b"01234"
    with open(draft + ".big", "wb") as fh:
        fh.write(big)
    _eq((len(big), _save(folder, draft + ".big", devino, hashlib.sha256(big).hexdigest())),
        (1048577, (1, "hash\n", "")), "a draft past 1 MiB, its own hash given")
    _eq(_save_in(folder, draft, devino, digest, fail={"read": ((1,), MemoryError())}), (1, "not-file\n"),
        "the read failing with a MemoryError")
    real = draft + ".real"
    os.rename(draft, real)
    os.symlink(real, draft)
    _eq(_save(folder, draft, devino, digest), (1, "not-file\n", ""), "a link to the hashed bytes")
    os.unlink(draft)
    os.mkfifo(draft)
    _eq(_save(folder, draft, devino, digest), (1, "not-file\n", ""), "a FIFO")
    os.unlink(draft)
    os.mkdir(draft)
    _eq(_save(folder, draft, devino, digest), (1, "not-file\n", ""), "a directory")
    os.rmdir(draft)
    _eq(_save(folder, draft, devino, digest), (1, "not-file\n", ""), "nothing")
    _eq(_save_left(folder), [], "nothing written")


def case_image_save_link_fallback(tmp):
    """Where the file system takes no hard link, save creates notes.md exclusively instead. Run in this process from
    backlog-run.md's bytes, os.link raising EPERM, EOPNOTSUPP, ENOTSUP -- EOPNOTSUPP's value on Linux, its own on
    macOS --, ENOSYS or EXDEV: saved, exit 0, the bytes equal, no .dc-notes- file left. A notes.md placed meanwhile, before
    the create: exists, exit 1, its bytes unchanged. After a good link, a temporary file already gone when save
    removes it is no failure: saved. The read-back made to see other bytes -- another writer renaming a file over
    notes.md after the fallback's create, and after a real link -- exits 3, printing nothing, notes.md left as it
    stands and no .dc-notes- file left; so does a read-back that cannot open notes.md, a link renamed over it, which
    it never follows and leaves standing; and so does one that finds no regular file, a FIFO renamed over the
    notes.md of an empty draft, whose read would give the same no bytes. The temporary file's removal failing after
    a good link exits 3 too, notes.md as it stands. And a failure before the link or within the fallback's create --
    the temporary file's sync, the fstat of its descriptor, the fallback's own sync, a link failing with another
    error -- exits 2, printing nothing, leaving no file of the program's own: no notes.md, no .dc-notes- file; and
    where another writer renamed a file over the notes.md it created before its sync failed, it removes nothing but
    its own, and theirs stands."""
    k = [0]

    def fixture():
        k[0] += 1
        sub = os.path.join(tmp, "arm-%d" % k[0])
        os.makedirs(sub)
        return _save_fixture(sub)

    for name, code in (("EPERM", errno.EPERM), ("EOPNOTSUPP", errno.EOPNOTSUPP), ("ENOTSUP", errno.ENOTSUP),
                       ("ENOSYS", errno.ENOSYS), ("EXDEV", errno.EXDEV)):
        folder, draft, devino, digest = fixture()
        _eq(_save_in(folder, draft, devino, digest, link=_link_raising(code)), (0, "saved\n"), name)
        _eq(_bytes_of(os.path.join(folder, "notes.md")), _bytes_of(draft), "the bytes equal")
        _eq(_save_left(folder), ["notes.md"], "no .dc-notes- file left")
    # Another hand removes the temporary file right after the link: its removal finds it gone, and save goes on.
    real_link, real_unlink = os.link, os.unlink

    def link_then_gone(src, dst, *, src_dir_fd=None, dst_dir_fd=None, follow_symlinks=True):
        real_link(src, dst, src_dir_fd=src_dir_fd, dst_dir_fd=dst_dir_fd, follow_symlinks=follow_symlinks)
        real_unlink(src, dir_fd=src_dir_fd)
    folder, draft, devino, digest = fixture()
    _eq(_save_in(folder, draft, devino, digest, link=link_then_gone), (0, "saved\n"), "the temporary file gone")
    _eq((_bytes_of(os.path.join(folder, "notes.md")), _save_left(folder)), (_bytes_of(draft), ["notes.md"]),
        "the bytes equal, nothing else left")
    # Its removal failing otherwise: exit 3, notes.md as it stands, the temporary file left where it could not go.
    folder, draft, devino, digest = fixture()
    _eq(_save_in(folder, draft, devino, digest, fail={"unlink": ((1,), SAVE_EIO)}), (3, ""),
        "the temporary file's removal failing")
    left = _save_left(folder)
    _eq((_bytes_of(os.path.join(folder, "notes.md")), len(left), left[0].startswith(SAVE_TMP)),
        (_bytes_of(draft), 2, True), "notes.md as it stands, the temporary file beside it")
    folder, draft, devino, digest = fixture()
    notes = os.path.join(folder, "notes.md")

    def place():
        with open(notes, "wb") as fh:
            fh.write(b"01. Theirs.\n")
    _eq(_save_in(folder, draft, devino, digest, link=_link_raising(errno.EPERM, place)), (1, "exists\n"),
        "a notes.md placed before the create")
    _eq((_bytes_of(notes), _save_left(folder)), (b"01. Theirs.\n", ["notes.md"]), "its bytes unchanged, nothing left")
    for link, what in ((_link_raising(errno.EPERM), "after the fallback's create"), (None, "after a real link")):
        folder, draft, devino, digest = fixture()
        notes = os.path.join(folder, "notes.md")

        def replace(path, flags, folder=folder, notes=notes):
            if path == "notes.md" and not flags & (os.O_WRONLY | os.O_RDWR):
                theirs = os.path.join(folder, "theirs.tmp")
                with open(theirs, "wb") as fh:
                    fh.write(b"01. Theirs.\n")
                os.replace(theirs, notes)
        _eq(_save_in(folder, draft, devino, digest, link=link, opened=replace), (3, ""), "the read-back " + what)
        _eq((_bytes_of(notes), _save_left(folder)), (b"01. Theirs.\n", ["notes.md"]),
            "notes.md left as it stands, no .dc-notes- file left, " + what)
    # The read-back itself failing: notes.md replaced by a link after the create, which O_NOFOLLOW will not open --
    # though the link's target holds the approved bytes, so a read-back that followed it would pass.
    folder, draft, devino, digest = fixture()
    notes, target = os.path.join(folder, "notes.md"), os.path.join(folder, "..", "theirs.md")
    with open(target, "wb") as fh:
        fh.write(_bytes_of(draft))

    def relink(path, flags):
        if path == "notes.md" and not flags & (os.O_WRONLY | os.O_RDWR):
            os.symlink(target, notes + ".tmp")
            os.replace(notes + ".tmp", notes)
    _eq(_save_in(folder, draft, devino, digest, link=_link_raising(errno.EPERM), opened=relink), (3, ""),
        "the read-back failing on a link")
    _eq((os.readlink(notes), _bytes_of(target), _save_left(folder)), (target, _bytes_of(draft), ["notes.md"]),
        "the link left as it stands, its target untouched, no .dc-notes- file left")
    # The read-back finding no regular file: an empty draft, and a FIFO renamed over notes.md, which reads as no
    # bytes, as the draft is.
    sub = os.path.join(tmp, "empty")
    os.makedirs(sub)
    folder, draft, devino, digest = _save_fixture(sub, b"")
    notes = os.path.join(folder, "notes.md")

    def fifo(path, flags):
        if path == "notes.md" and not flags & (os.O_WRONLY | os.O_RDWR):
            os.mkfifo(notes + ".fifo")
            os.replace(notes + ".fifo", notes)
    _eq(_save_in(folder, draft, devino, digest, opened=fifo), (3, ""), "the read-back on a FIFO")
    _eq((stat.S_ISFIFO(os.lstat(notes).st_mode), _save_left(folder)), (True, ["notes.md"]),
        "the FIFO left as it stands, no .dc-notes- file left")
    # The fstat calls: the folder's, the draft's, then the temporary file's descriptor, the third.
    for link, fail, what in ((None, {"fsync": ((1,), SAVE_EIO)}, "the temporary file's sync failing"),
                             (None, {"fstat": ((3,), SAVE_EIO)}, "the fstat of the temporary file failing"),
                             (_link_raising(errno.EPERM), {"fsync": ((2,), SAVE_EIO)}, "the fallback's sync failing"),
                             (_link_raising(errno.EMLINK), None, "a link failing with EMLINK")):
        folder, draft, devino, digest = fixture()
        _eq(_save_in(folder, draft, devino, digest, link=link, fail=fail), (2, ""), what)
        _eq(_save_left(folder), [], "no file of its own left: " + what)
    # The fallback's sync failing once another writer has renamed a file over the notes.md it created: what it
    # removes is what it created, never theirs, which stands.
    folder, draft, devino, digest = fixture()
    notes = os.path.join(folder, "notes.md")

    def theirs(n):
        if n == 2:
            with open(notes + ".tmp", "wb") as fh:
                fh.write(b"01. Theirs.\n")
            os.replace(notes + ".tmp", notes)
    _eq(_save_in(folder, draft, devino, digest, link=_link_raising(errno.EPERM), fail={"fsync": ((2,), SAVE_EIO)},
                 before={"fsync": theirs}), (2, ""), "the fallback's sync failing after another writer's rename")
    _eq((_bytes_of(notes), _save_left(folder)), (b"01. Theirs.\n", ["notes.md"]),
        "their notes.md stands, no .dc-notes- file left")


# ---- docs-capture.md's notes form: the content test, the held return, and the draft's shape and change ----

# A line of each program that stands once in docs-capture.md, by which _dc_program finds the program holding it.
DC_CONTENT = 'got = got if got == ("jpeg"'
DC_HELD = 'KINDS = ("missing-note"'
DC_HANDOFF = "at = [i for i, x in enumerate(ls) if re.match("
DC_SHAPE = 'print(json.dumps({"hash": hashlib.sha256(raw).hexdigest(), "empty": empty}))'
DC_CHANGE = 'cr = b"\\r" if x.endswith'
DC_RETURN = 'def vals(s): return ([s["target"]]'
# R24a's opening number, one grammar: the held-return program and the capture return test each hold it, as this text.
R24A_OPENING = 'r" {0,3}[0-9]{1,9}[.)](?=[ \\t]|$)"'
# A screenshot's opening bytes, by the format the content test reads them as.
SNIFF = {"png": b"\x89PNG\r\n\x1a\n", "jpeg": b"\xff\xd8\xff\xe0", "gif87a": b"GIF87a", "gif89a": b"GIF89a",
         "webp": b"RIFF\x24\x00\x00\x00WEBPVP8 ", "svg": b"<svg xmlns='http://www.w3.org/2000/svg'></svg>",
         "text": b"This is not an image."}


def _dc_program(anchor):
    """docs-capture.md's program holding `anchor`, a line of it that stands once in the file: the text between the
    INLINE_LEAD before it and the quote closing it, read from the command's own bytes, as
    case_capture_image_path_pinned reads its pre-placement test, so every notes-form case runs the program the
    command gives its run, never a copy."""
    with open(DC_PATH, encoding="utf-8") as fh:
        dc = fh.read()
    _eq(dc.count(anchor), 1, "docs-capture.md holds %r once" % anchor[:40])
    at, lead = dc.index(anchor), INLINE_LEAD
    start = dc.rfind(lead, 0, at)
    _true(start != -1 and "'" not in dc[start + len(lead):at],
          "%r stands inside a python3 -I -X utf8 -c program" % anchor[:40])
    return dc[start + len(lead):dc.index("'", at)]


def _dc_run(anchor, *args):
    """The program `anchor` finds, run as the command runs it, each value one argument: (exit, the JSON it printed,
    or None where it printed nothing)."""
    ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", _dc_program(anchor), *args], capture_output=True,
                         stdin=subprocess.DEVNULL, timeout=120)
    out = ran.stdout.decode("utf-8", "replace")
    return ran.returncode, (json.loads(out) if out.strip() else None)


def _dc_walk(tmp, names, handed=None):
    """A new walk directory under `tmp` holding handed.json: the capture's images `names`, each a copy's name such as
    03.png, in number order; the reader's images `handed`, every one but an SVG's where it is None; and not_read, the
    number of each other."""
    walk = tempfile.mkdtemp(dir=tmp)
    hd = [n for n in names if not n.endswith(".svg")] if handed is None else handed
    with open(os.path.join(walk, "handed.json"), "w", encoding="utf-8") as fh:
        json.dump({"capture": [{"number": int(n.split(".")[0]), "name": n} for n in names], "handed": hd,
                   "not_read": [int(n.split(".")[0]) for n in names if n not in hd]}, fh)
    return walk


def _dc_return(notes=(), mismatches=(), unread=(), remarks="", status="DONE"):
    """One capture-reader return as the command transcribes it into reader-<s>.json: `notes` (image, text) pairs,
    `mismatches` (kind, image, line, why) and `unread` (image, why)."""
    return {"status": status, "notes": [{"image": i, "text": t} for i, t in notes],
            "mismatches": [{"kind": k, "image": i, "line": n, "why": w} for k, i, n, w in mismatches],
            "unread": [{"image": i, "why": w} for i, w in unread], "remarks": remarks}


def _dc_held(walk, mode, returns, notes=b""):
    """The held-return program over `returns`, each written as reader-<s>.json in `walk`, in `mode`; in a check the
    notes copy's bytes `notes` written as account.md and handed with their SHA-256: (exit, its JSON, draft.md's
    bytes, or None where it wrote none)."""
    files = []
    for s, r in enumerate(returns, 1):
        files.append(os.path.join(walk, "reader-%d.json" % s))
        with open(files[-1], "w", encoding="utf-8") as fh:
            json.dump(r, fh)
    nf = ns = ""
    if mode == "check":
        nf, ns = os.path.join(walk, "account.md"), hashlib.sha256(notes).hexdigest()
        with open(nf, "wb") as fh:
            fh.write(notes)
    code, obj = _dc_run(DC_HELD, mode, os.path.join(walk, "handed.json"), nf, ns, *files)
    draft = os.path.join(walk, "draft.md")
    return code, obj, (_bytes_of(draft) if os.path.exists(draft) else None)


def _dc_unheld(code, obj, draft, word, what):
    _eq((code, obj, draft), (1, {"held": False, "test": word}, None), what)


def case_capture_reader_draft_held(tmp):
    """docs-capture.md's held-return program, run from the command's own bytes in a draft. Three notes, one for each
    of three images: held, draft.md holding 01., 02. and 03., each with its note, the hash of those bytes printed
    and no line empty. A third image that is an SVG, its number in not_read: its line 03. alone, and empty names it.
    Each refusal writes no draft.md: a note naming an image that is not one of the reader's -- the SVG's, or one the
    capture does not hold -- is image; two notes for one image, an image both in notes and in unread, an image in
    neither, and notes out of their images' order, are each once."""
    names = ["01.png", "02.png", "03.png"]
    three = _dc_return(notes=[("01.png", "The Orders list."), ("02.png", "The order form, empty."),
                              ("03.png", "The saved order.")])
    code, obj, draft = _dc_held(_dc_walk(tmp, names), "draft", [three])
    want = b"01. The Orders list.\n02. The order form, empty.\n03. The saved order.\n"
    _eq((code, obj, draft), (0, {"held": True, "hash": hashlib.sha256(want).hexdigest(), "empty": []}, want),
        "three notes")
    svg = ["01.png", "02.png", "03.svg"]
    two = _dc_return(notes=[("01.png", "The Orders list."), ("02.png", "The order form, empty.")])
    code, obj, draft = _dc_held(_dc_walk(tmp, svg), "draft", [two])
    want = b"01. The Orders list.\n02. The order form, empty.\n03.\n"
    _eq((code, obj, draft), (0, {"held": True, "hash": hashlib.sha256(want).hexdigest(), "empty": ["03"]}, want),
        "an SVG in not_read: its line empty")
    for image in ("03.svg", "04.png"):
        bad = _dc_return(notes=[("01.png", "One."), ("02.png", "Two."), (image, "Three.")])
        _dc_unheld(*_dc_held(_dc_walk(tmp, svg), "draft", [bad]), "image", "a note naming %s" % image)
    once = (_dc_return(notes=[("01.png", "One."), ("01.png", "Again."), ("02.png", "Two."), ("03.png", "Three.")]),
            _dc_return(notes=[("01.png", "One."), ("02.png", "Two."), ("03.png", "Three.")],
                       unread=[("02.png", "The tool showed no picture.")]),
            _dc_return(notes=[("01.png", "One."), ("03.png", "Three.")]),
            _dc_return(notes=[("01.png", "One."), ("03.png", "Three."), ("02.png", "Two.")]))
    for r, what in zip(once, ("two notes for one image", "an image in notes and in unread", "an image in neither",
                              "notes out of their images' order")):
        _dc_unheld(*_dc_held(_dc_walk(tmp, names), "draft", [r]), "once", what)


def case_capture_reader_check_held(tmp):
    """docs-capture.md's held-return program, run from the command's own bytes in a check of a notes copy of four lines
    against five images. A return holding one mismatch of each of the four kinds -- missing-note on an image no line
    speaks of, its line null; extra-note on a line, its image null; order and content, each on an image and a line
    -- is held: four kept, in order, nothing unchecked, no split, no line unnumbered. A kind outside the four is
    kind; a line past the copy's last is line; two mismatches on one image are once. A line reading 03.text has no
    opening number, R24a's number wanting a space, a tab or the line's end after it, so it is unnumbered."""
    names = ["01.png", "02.png", "03.png", "04.png", "05.png"]
    notes = b"01. The Orders list.\n02. The order form.\n09. An extra note.\n04. Saved.\n"
    four = [("missing-note", "05.png", None, "No note speaks of it."), ("extra-note", None, 3, "No image shows it."),
            ("order", "04.png", 4, "It stands after image 3's place."),
            ("content", "02.png", 2, "The screen shows the form with an item.")]
    _eq(_dc_held(_dc_walk(tmp, names), "check", [_dc_return(mismatches=four)], notes),
        (0, {"held": True, "mismatches": 4, "kept": [[1, 1], [1, 2], [1, 3], [1, 4]], "not_checked": [],
             "split": False, "unnumbered": [], "unnumbered_more": 0}, None), "each of the four kinds held")
    for word, bad, what in (
            ("kind", [("other", "02.png", 2, "Something.")], "a kind outside the four"),
            ("line", [("content", "02.png", 9, "Something.")], "a line past the notes copy"),
            ("once", [("content", "02.png", 2, "Something."), ("order", "02.png", 1, "Something.")],
             "two mismatches on one image")):
        _dc_unheld(*_dc_held(_dc_walk(tmp, names), "check", [_dc_return(mismatches=bad)], notes), word, what)
    # R24a's opening number needs a space, a tab or the line's end after it: 03.text opens with none.
    _eq(_dc_held(_dc_walk(tmp, names), "check", [_dc_return()], notes + b"03.text\n"),
        (0, {"held": True, "mismatches": 0, "kept": [], "not_checked": [], "split": False, "unnumbered": [5],
             "unnumbered_more": 0}, None), "03.text, a line with no opening number")


def case_capture_reader_text_class(tmp):
    """docs-capture.md's held-return program, run from the command's own bytes in a draft: a note's text outside the
    note class -- 501 characters, a U+202E, a C0 control, a line break, or a lone surrogate -- is class, each, and no
    draft.md is written; 500 characters are held."""
    names = ["01.png"]
    code, obj, draft = _dc_held(_dc_walk(tmp, names), "draft", [_dc_return(notes=[("01.png", "x" * 500)])])
    _eq((code, draft), (0, b"01. " + b"x" * 500 + b"\n"), "500 characters held")
    for text, what in (("x" * 501, "501 characters"), ("a" + chr(0x202e) + "b", "a U+202E"),
                       ("a" + chr(1) + "b", "a C0 control"), ("a\nb", "a line break"),
                       ("a" + chr(0xd800) + "b", "a lone surrogate")):
        _dc_unheld(*_dc_held(_dc_walk(tmp, names), "draft", [_dc_return(notes=[("01.png", text)])]), "class", what)


def case_notes_draft_shape(tmp):
    """docs-capture.md's shape program, run from the command's own bytes on a draft of three images, the third an
    SVG: a file in shape prints the SHA-256 of its bytes and its empty line. A line missing is count, a line out of
    order order, a 501-character text length, and a U+202E class, each at its line, exit 1. The file with CRLF
    throughout, and with a leading byte-order mark, are each held, each hash the bytes' as they stand."""
    walk = _dc_walk(tmp, ["01.png", "02.png", "03.svg"])
    draft = os.path.join(walk, "draft.md")

    def shape(data):
        with open(draft, "wb") as fh:
            fh.write(data)
        return _dc_run(DC_SHAPE, draft, os.path.join(walk, "handed.json"))
    for data, what in ((b"01. One.\n02. Two.\n03.\n", "in shape"), (b"01. One.\r\n02. Two.\r\n03.\r\n", "CRLF"),
                       (b"\xef\xbb\xbf01. One.\n02. Two.\n03.\n", "a byte-order mark")):
        _eq(shape(data), (0, {"hash": hashlib.sha256(data).hexdigest(), "empty": ["03"]}), what)
    for data, line, reason in ((b"01. One.\n02. Two.\n", 3, "count"), (b"01. One.\n03.\n02. Two.\n", 2, "order"),
                               (b"01. " + b"x" * 501 + b"\n02. Two.\n03.\n", 1, "length"),
                               ("01. One.\n02. a" + chr(0x202e) + "b\n03.\n", 2, "class")):
        _eq(shape(data if isinstance(data, bytes) else data.encode("utf-8")),
            (1, {"line": line, "reason": reason}), reason)


def case_notes_change_line(tmp):
    """docs-capture.md's change program, run from the command's own bytes on a draft with a byte-order mark and CRLF
    endings: 02's line replaced, its own number and line ending kept and every other byte equal, the new bytes' hash
    and the line still empty printed. A number no image of the capture has, 09, is refused number, and a text out of
    the note class is refused class, each leaving the draft's bytes as they were."""
    walk = _dc_walk(tmp, ["01.png", "02.png", "03.svg"])
    draft = os.path.join(walk, "draft.md")
    old = b"\xef\xbb\xbf01. One.\r\n02. Two.\r\n03.\r\n"
    with open(draft, "wb") as fh:
        fh.write(old)
    k = [0]

    def change(number, text):
        k[0] += 1
        cf = os.path.join(walk, "change-%d.json" % k[0])
        with open(cf, "w", encoding="utf-8") as fh:
            json.dump({"number": number, "text": text}, fh)
        return _dc_run(DC_CHANGE, draft, cf)
    _eq(change("09", "Nine."), (1, {"refused": "number"}), "09, not an image")
    _eq(change("02", "a" + chr(0x202e) + "b"), (1, {"refused": "class"}), "a text out of class")
    _eq(_bytes_of(draft), old, "each refusal leaves the draft as it was")
    new = b"\xef\xbb\xbf01. One.\r\n02. Add an item.\r\n03.\r\n"
    _eq(change("02", "Add an item."), (0, {"hash": hashlib.sha256(new).hexdigest(), "empty": ["03"]}), "line 02")
    _eq(_bytes_of(draft), new, "line 02 replaced, every other byte equal")


def case_image_content_sniffed(tmp):
    """docs-capture.md's content test, run from the command's own bytes under in-repo on eight copies: a PNG, a JPEG,
    a GIF87a, a GIF89a and a WebP header each read as its format and handed over; a text file named .png, an SVG,
    and a JPEG named .png each read as none, not handed over, in not_read -- the SVG's why svg, the others' content.
    A ninth image, numbered in the folder and not taken, so with no copy, is no image of the capture, and is in not_read
    and, by its name in the folder, in not_taken: no agent looked at it. handed.json holds the three sets it prints."""
    walk, idir = tempfile.mkdtemp(dir=tmp), tempfile.mkdtemp(dir=tmp)
    shots = [("01.png", "01-a.png", "png"), ("02.jpg", "02-b.jpg", "jpeg"), ("03.gif", "03-c.gif", "gif87a"),
             ("04.gif", "04-d.gif", "gif89a"), ("05.webp", "05-e.webp", "webp"), ("06.png", "06-x.png", "text"),
             ("07.svg", "07-g.svg", "svg"), ("08.png", "08-h.png", "jpeg")]
    for name, _, kind in shots:
        with open(os.path.join(idir, name), "wb") as fh:
            fh.write(SNIFF[kind] + b"\x00" * 32)
    with open(os.path.join(walk, "folder.json"), "w", encoding="utf-8") as fh:
        json.dump({"account": None, "form": "notes", "dev": 1, "ino": 2,
                   "images": [{"number": int(n.split(".")[0]), "name": n, "file": f, "hint": None}
                              for n, f, _ in shots + [("09.png", "09-i.png", None)]]}, fh)
    code, obj = _dc_run(DC_CONTENT, os.path.join(walk, "folder.json"), idir, "in-repo",
                        os.path.join(walk, "handed.json"))
    _eq(code, 0, "the content test ran")
    _eq(obj["formats"], [["01-a.png", "png"], ["02-b.jpg", "jpeg"], ["03-c.gif", "gif"], ["04-d.gif", "gif"],
                         ["05-e.webp", "webp"], ["06-x.png", "none"], ["07-g.svg", "none"], ["08-h.png", "none"]],
        "each format, and none for a text file named .png, an SVG and a JPEG named .png")
    _eq(obj["why"], [["06-x.png", "content"], ["07-g.svg", "svg"], ["08-h.png", "content"]], "why each is not read")
    with open(os.path.join(walk, "handed.json"), encoding="utf-8") as fh:
        hj = json.load(fh)
    _eq((hj["handed"], hj["not_read"], len(hj["capture"])),
        (["01.png", "02.jpg", "03.gif", "04.gif", "05.webp"], [6, 7, 8, 9], 8), "the three sets")
    _eq(obj["not_taken"], ["09-i.png"], "the image with no copy")
    _eq({k: obj[k] for k in ("capture", "handed", "not_read")}, hj, "printed as handed.json holds them")


def case_capture_handoff_spec(tmp):
    """docs-capture.md's handoff program, run from the command's own bytes, adds walkthrough_spec to the planner's handoff
    as its last key, a literal block scalar that reads back as evidence-contract's section 4, line for line, whether or
    not the file ends in a line feed, and prints its count of lines. A second run, a handoff that is not there, and a
    reference without section 5's heading write nothing, and exit 1, 2 and 1."""
    with open(EC_PATH, encoding="utf-8") as fh:
        ec = fh.read()
    spec = ec[ec.index("\n## 4. ") + 1:ec.index("\n## 5. ") + 1]
    path = os.path.join(tmp, "handoff.yml")
    for head in ("unit: { id: U-1 }\ncanary: { count: 2 }\n", "unit: { id: U-1 }"):
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(head)
        _eq(_dc_run(DC_HANDOFF, EC_PATH, path), (0, spec.count("\n")), "the count of its lines")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        kept, key, block = text.partition("walkthrough_spec: |\n")
        _eq((kept, key != ""), (head.rstrip("\n") + "\n", True), "after the lines it held")
        _true(all(ln.startswith("  ") or ln == "" for ln in block.split("\n")), "each line in the scalar")
        _eq(re.sub("(?m)^  ", "", block), spec, "read back")
        _eq(_dc_run(DC_HANDOFF, EC_PATH, path), (1, None), "a second run")
        with open(path, encoding="utf-8") as fh:
            _eq(fh.read(), text, "writes nothing")
    _eq(_dc_run(DC_HANDOFF, EC_PATH, os.path.join(tmp, "absent.yml")), (2, None), "no handoff")
    _true(not os.path.exists(os.path.join(tmp, "absent.yml")), "and none made")
    short, bare = os.path.join(tmp, "ec.md"), os.path.join(tmp, "bare.yml")
    for p, text in ((short, ec[:ec.index("\n## 5. ") + 1]), (bare, "unit: x\n")):
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
    _eq((_dc_run(DC_HANDOFF, short, bare), _bytes_of(bare)), ((1, None), b"unit: x\n"), "a reference with no section 5")


def case_capture_reader_slices_merged(tmp):
    """docs-capture.md's held-return program, run from the command's own bytes over two slices of 52 images, 50 and
    2. A draft: one note per image across the slices joins into draft.md, one line per image in number order. A
    check: an extra-note both slices report on line 4 is kept, once; one only the first reports on line 5, which the
    second slice's images bear out, is dropped; split is true. The same image in both slices' notes is once."""
    names = ["%02d.png" % i for i in range(1, 53)]
    first = _dc_return(notes=[(n, "Screen %s." % n[:2]) for n in names[:50]])
    second = _dc_return(notes=[(n, "Screen %s." % n[:2]) for n in names[50:]])
    code, obj, draft = _dc_held(_dc_walk(tmp, names), "draft", [first, second])
    want = "".join("%s. Screen %s.\n" % (n[:2], n[:2]) for n in names).encode("utf-8")
    _eq((code, obj, draft), (0, {"held": True, "hash": hashlib.sha256(want).hexdigest(), "empty": []}, want),
        "a draft in two slices")
    notes = b"".join(b"%02d. Screen %02d.\n" % (i, i) for i in range(1, 4)) + b"A note.\nAnother note.\n"
    a = _dc_return(mismatches=[("extra-note", None, 4, "No image of mine shows it."),
                               ("extra-note", None, 5, "No image of mine shows it.")])
    b = _dc_return(mismatches=[("extra-note", None, 4, "No image of mine shows it.")])
    _eq(_dc_held(_dc_walk(tmp, names), "check", [a, b], notes),
        (0, {"held": True, "mismatches": 1, "kept": [[1, 1]], "not_checked": [], "split": True,
             "unnumbered": [4, 5], "unnumbered_more": 0}, None), "line 4 kept once, line 5 dropped")
    twice = _dc_return(notes=[(n, "Screen.") for n in names[50:]] + [("01.png", "Screen.")])
    _dc_unheld(*_dc_held(_dc_walk(tmp, names), "draft", [first, twice]), "once", "one image in both slices' notes")


def case_capture_reader_none_handed(tmp):
    """docs-capture.md's held-return program, run from the command's own bytes in a draft with no reader file, the
    capture's images three SVGs, none of them the reader's: held, draft.md holding 01., 02. and 03., every line
    empty."""
    code, obj, draft = _dc_held(_dc_walk(tmp, ["01.svg", "02.svg", "03.svg"]), "draft", [])
    want = b"01.\n02.\n03.\n"
    _eq((code, obj, draft), (0, {"held": True, "hash": hashlib.sha256(want).hexdigest(),
                                 "empty": ["01", "02", "03"]}, want), "no reader file, three SVGs")


def _dc_return_test(walk, form, account, ref, held):
    """docs-capture.md's capture return test, run from the command's own bytes in `walk`, as its Phase 7 runs it:
    `account` the account's copy's bytes, `ref` the folder.json or handed.json object, `held` the held return. (exit,
    its JSON, captures.json as written or None, whether spec.json was written)."""
    files = {"account.md": account, "ref.json": json.dumps(ref), "held.json": json.dumps(held),
             "roles.json": '["customer"]', "role.json": '{"role": "customer"}',
             "environment.json": '{"environment": "staging"}'}
    for name, data in files.items():
        with open(os.path.join(walk, name), "wb") as fh:
            fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))
    for name in ("spec.json", "captures.json"):
        if os.path.exists(os.path.join(walk, name)):
            os.unlink(os.path.join(walk, name))
    p = [os.path.join(walk, n) for n in ("held.json", "account.md", "ref.json")]
    code, obj = _dc_run(DC_RETURN, *p, form, os.path.join(walk, "spec.json"), os.path.join(walk, "captures.json"),
                        "U-1", *[os.path.join(walk, n) for n in ("role.json", "roles.json", "environment.json")],
                        hashlib.sha256(account).hexdigest())
    caps, written = os.path.join(walk, "captures.json"), None
    if os.path.exists(caps):
        with open(caps, encoding="utf-8") as fh:
            written = json.load(fh)
    return code, obj, written, os.path.exists(os.path.join(walk, "spec.json"))


def _br_settle():
    """backlog-run.md section 14's program, the quotes settled: the text between its INLINE_LEAD and the quote closing
    it, read from the reference's own bytes."""
    with open(BR_PATH, encoding="utf-8") as fh:
        br = fh.read()
    sec = br[br.index("\n## 14. "):]
    tail = "' '<the held file>' '<the copy it quotes>'"
    _eq(sec.count(tail), 1, "section 14 holds one program given a held file and the copy it quotes")
    program = sec.split(tail, 1)[0].rsplit(INLINE_LEAD, 1)[1]
    _true(program.isascii() and "'" not in program, "the settle is ASCII, and one single-quoted program")
    return program


def _settle(held, copy):
    """The settle run as a command runs it, each value one argument: (exit, the JSON it printed or None)."""
    ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", _br_settle(), held, copy], capture_output=True,
                         stdin=subprocess.DEVNULL, timeout=60)
    out = ran.stdout.decode("utf-8", "replace")
    return ran.returncode, (json.loads(out) if out.strip() else None)


def _dv_program(tail, path=DV_PATH):
    """The program of docs-verify.md, or of the command at `path`, whose closing quote `tail` follows, read from the
    command's own bytes."""
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    _eq(text.count(tail), 1, "%s holds %r once" % (os.path.basename(path), tail[:40]))
    return text.split(tail, 1)[0].rsplit(INLINE_LEAD, 1)[1]


SETTLE_PAGE = ("---\ntitle: Policies\n---\nAlpha beta gamma.\nRepeat me here.\nSomething else.\nRepeat me here.\n"
               "Twice there.\nTwice there.\nOther.\nUse of\u00a0policies\u00a0which apply cluster-wide.\n")


def case_quotes_settled(tmp):
    """LINE-SLIP and NBSP-QUOTE: backlog-run.md section 14's settle, run from its own bytes on a held file before the
    quote-on-line tests. A quote given the line beside the one line it stands on is moved there; one standing on two
    lines, the given line among them, keeps it; one standing on two lines, the given line not among them, is left, and
    docs-verify.md's claim test, run from its bytes, refuses it as before; a quote holding plain spaces where its line
    holds no-break spaces takes the line's own characters; one standing on its line as given is untouched. The claim
    test then passes the settled claims. In a walk's held file the coverage entries and their claims pairs are settled
    together, so docs-verify.md's return test holds them equal; a pair that differed from its entry before is left,
    and that test still refuses it. A held file the tests would refuse -- a key twice -- is left as written, exit 1,
    and one needing nothing is not rewritten. In docs-capture.md's capture return test, run from its bytes, a notes
    account's quote given the line beside its own and one missing its no-break space fail it unsettled, lines, and
    pass it settled."""
    claim_test = _dv_program("' '<export root>/held.json' '<export root>/page.md'")
    page = os.path.join(tmp, "page.md")
    with open(page, "w", encoding="utf-8") as fh:
        fh.write(SETTLE_PAGE)
    held = os.path.join(tmp, "held.json")

    def put(obj, raw=None):
        with open(held, "w", encoding="utf-8") as fh:
            fh.write(raw if raw is not None else json.dumps(obj))

    def get():
        with open(held, encoding="utf-8") as fh:
            return json.load(fh)

    def claim_test_on():
        ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", claim_test, held, page], capture_output=True,
                             stdin=subprocess.DEVNULL, timeout=60)
        return ran.returncode, json.loads(ran.stdout)
    rows = [[5, "Alpha beta"], [7, "Repeat me here"], [10, "Twice there"], [11, "Use of policies which"],
            [6, "Something else"]]
    put({"claims": [list(r) for r in rows], "sources": []})
    _eq(claim_test_on(), (1, [1, 3, 4]), "unsettled: the slip, the duplicate off its lines and the plain spaces fail")
    _eq(_settle(held, page), (0, {"moved": [1], "refolded": [4]}), "the slip moved, the plain spaces refolded")
    _eq(get()["claims"], [[4, "Alpha beta"], [7, "Repeat me here"], [10, "Twice there"],
                          [11, "Use of\u00a0policies\u00a0which"], [6, "Something else"]], "the settled claims")
    _eq(claim_test_on(), (1, [3]), "settled: the duplicate off its lines alone fails, as before")
    put({"claims": [list(r) for i, r in enumerate(rows) if i != 2], "sources": []})
    _settle(held, page)
    _eq(claim_test_on(), (0, []), "settled, without it: every claim stands on its line")
    before = json.dumps({"claims": [[4, "Alpha beta"]], "sources": []}, indent=1)
    put(None, before)
    _eq(_settle(held, page), (0, {"moved": [], "refolded": []}), "nothing to settle")
    with open(held, encoding="utf-8") as fh:
        _eq(fh.read(), before, "nothing to settle: the held file not rewritten")
    twice = '{"claims": [[5, "Alpha beta"]], "claims": [[5, "Alpha beta"]]}'
    put(None, twice)
    _eq(_settle(held, page), (1, None), "a key twice: exit 1, nothing printed")
    with open(held, encoding="utf-8") as fh:
        _eq(fh.read(), twice, "a key twice: the held file as written")
    step = {"action": "click", "target": {"label": "Alpha"}, "expect": {"kind": "text", "label": "beta"}}
    walk = {"mode": "compose", "roles": ["customer"], "steps_now": [], "attestations_now": [], "status": "DONE",
            "steps": [step], "coverage": [{"quote": "Alpha beta", "line": 5, "steps": [1]},
                                          {"quote": "Use of policies which", "line": 11, "steps": [1]}],
            "claims": [[5, "Alpha beta"], [11, "Use of policies which"]], "role": "customer", "preconditions": []}
    return_test = _dv_program("' '<walk dir>/held.json' '<walk dir>/environment.json in compose, or nothing'")

    def return_test_on():
        ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", return_test, held, "", "", "", page, "", ""],
                             capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
        return ran.returncode, json.loads(ran.stdout)
    put(walk)
    _eq(_settle(held, page), (0, {"moved": [1], "refolded": [2]}), "a walk's coverage settled")
    got = get()
    _eq((got["coverage"][0]["line"], got["coverage"][1]["quote"], got["claims"]),
        (4, "Use of\u00a0policies\u00a0which", [[4, "Alpha beta"], [11, "Use of\u00a0policies\u00a0which"]]),
        "each claims pair settled with its entry")
    code, obj = return_test_on()
    _eq((code, obj["held"]), (0, True), "the return test holds the settled walk")
    put(dict(walk, claims=[[6, "Alpha beta"], [11, "Use of policies which"]]))
    _settle(held, page)
    _eq(get()["claims"], [[6, "Alpha beta"], [11, "Use of\u00a0policies\u00a0which"]],
        "a pair that differed from its entry left as it stood; the other settled")
    _eq(return_test_on(), (1, {"held": False, "why": "claims"}), "the return test refuses the pair left")
    account = ("01. The Orders list; click New order\n02. The empty order form; click\u00a0Save\n"
               "Signed in as a customer.\n03. The saved order, with its number\n").encode("utf-8")
    handed = {"capture": [{"number": n, "name": "%02d.png" % n} for n in (1, 2, 3)],
              "handed": ["01.png", "02.png", "03.png"], "not_read": []}
    steps = [{"action": "click", "target": {"label": "New order"}, "expect": {"kind": "heading",
                                                                              "label": "The empty order form"}},
             {"action": "click", "target": {"label": "Save"}, "expect": {"kind": "text", "label": "The saved order"}}]
    capture = {"status": "DONE", "preconditions": ["Signed in as a customer."], "steps": steps,
               "coverage": [{"quote": "click New order", "line": 1, "steps": [1]},
                            {"quote": "click Save", "line": 2, "steps": [2]},
                            {"quote": "Signed in as a customer.", "line": 3,
                             "uncoverable": "It states a precondition."},
                            {"quote": "The saved order", "line": 3, "steps": [2]}],
               "captures": [{"image": "01.png", "after_step": 1, "shows": "The Orders list; click New order"},
                            {"image": "02.png", "after_step": 2, "shows": "The empty order form"},
                            {"image": "03.png", "after_step": 2, "shows": "The saved order, with its number"}]}
    code, obj, _, _ = _dc_return_test(tempfile.mkdtemp(dir=tmp), "notes", account, handed, capture)
    _eq((code, obj), (1, {"held": False, "test": "lines"}), "the capture return test refuses the return unsettled")
    copy = os.path.join(tmp, "account.md")
    with open(copy, "wb") as fh:
        fh.write(account)
    put(capture)
    _eq(_settle(held, copy), (0, {"moved": [4], "refolded": [2]}), "the account's quotes settled")
    code, obj, _, spec = _dc_return_test(tempfile.mkdtemp(dir=tmp), "notes", account, handed, get())
    _eq((code, obj["held"], spec), (0, True, True), "the capture return test holds the settled return")


# ---- a marker as a formatter leaves it: section 10.2's test, docs-verify.md's marker program and its return test ----

MK_FRONT = '---\ntitle: Orders\nunit: "U-001"\n---\n\n'
MK_TEXT = "Open the Orders list.\n"
MK_TAIL = ("' '${CLAUDE_PLUGIN_ROOT}/references/docs-audit/evidence-contract.md' '<top>/<page path>' '<visibility>'"
           " '<mode>'")


def _mk_page(tmp, text, name="page.md"):
    """The page `text` is, written byte for byte as UTF-8: its path."""
    path = os.path.join(tmp, name)
    with open(path, "wb") as fh:
        fh.write(text.encode("utf-8"))
    return path


def _mk_program(page, visibility, mode):
    """docs-verify.md's marker program, run from the command's own bytes on `page`: (its exit, the line numbers it
    printed)."""
    ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", _dv_program(MK_TAIL), EC_PATH, page, visibility, mode],
                         capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
    _eq(ran.stderr, b"", "the marker program writes nothing to standard error")
    return ran.returncode, [int(n) for n in ran.stdout.split()]


def _mk_unmapped(tmp, page):
    """The lines docs-verify.md's return test, run from the command's own bytes, finds a claim's marker on in `page`:
    its `unmapped` for a return whose one coverage entry names a line past the page's end."""
    held = os.path.join(tmp, "held.json")
    with open(held, "w", encoding="utf-8") as fh:
        json.dump({"mode": "compose", "roles": ["customer"], "steps_now": [], "attestations_now": [], "status": "DONE",
                   "role": "customer", "preconditions": [], "claims": [[9999, "x"]],
                   "steps": [{"action": "click", "target": "Orders", "expect": {"kind": "visible", "label": "Orders"}}],
                   "coverage": [{"quote": "x", "line": 9999, "steps": [1]}]}, fh)
    prog = _dv_program("' '<walk dir>/held.json' '<walk dir>/environment.json in compose, or nothing'")
    ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", prog, held, "", "", "", page, "", ""],
                         capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
    obj = json.loads(ran.stdout)
    _eq((ran.returncode, obj["held"]), (0, True), "the return test holds the return")
    return obj["unmapped"]


def _mk_rows(rows, got):
    """Each of `rows`, (name, ..., want), whose got(name, ...) is not its want, named with both; none may be."""
    wrong = ["%s: got %r, want %r" % (r[0], g, r[-1]) for r in rows for g in [got(*r[:-1])] if g != r[-1]]
    _eq(wrong, [], "rows")


def case_page_marker_wrapped(tmp):
    """PROSEWRAP-MARKER: backlog-run.md section 10.2's test, run from its text, takes the page-level marker as a
    formatter that wraps prose leaves it: on one line, broken at each of its spaces alone and at all of them, in LF and
    CRLF, blanks beside the line end, two blanks for one, blanks after it, the page's last line with or without a line
    end, and text on the line under it. On an internal page it stands after the visibility marker, a blank line between
    them or not. It refuses a page whose text a formatter joined to the marker's last line -- the marker on one line or
    two -- and one whose marker is indented, below other text, parted by a blank line or a no-break space, in another
    word or letter case, or, on an internal page, without the visibility marker before it, with two of them, or read at
    the other visibility."""
    m, vis = _ec_marker(), VISIBILITY_MARKER
    words = m.split(" ")
    at = [" ".join(words[:k]) + "\n" + " ".join(words[k:]) for k in range(1, len(words))]
    two, end = at[10], "\n\n" + MK_TEXT
    rows = [("one line", m + end, "public", 0), ("every space broken", "\n".join(words) + end, "public", 0),
            ("CRLF", (two + end).replace("\n", "\r\n"), "public", 0),
            ("blanks beside the line end", two.replace("\n", " \t\n  ") + end, "public", 0),
            ("two blanks for one", m.replace(" ", "  ", 1) + end, "public", 0),
            ("blanks after it", two + " \t" + end, "public", 0), ("the last line", two + "\n", "public", 0),
            ("no line end", two, "public", 0), ("text on the next line", two + "\n" + MK_TEXT, "public", 0),
            ("internal", vis + "\n\n" + two + end, "internal", 0),
            ("internal, no blank line", vis + "\n" + two + end, "internal", 0),
            ("internal, CRLF", (vis + "\n\n" + two + end).replace("\n", "\r\n"), "internal", 0),
            ("text joined to it", m + " " + MK_TEXT, "public", 1),
            ("text joined, broken", two + " " + MK_TEXT, "public", 1),
            ("indented", " " + m + end, "public", 1), ("below other text", MK_TEXT + "\n" + two + end, "public", 1),
            ("a blank line in it", two.replace("\n", "\n\n") + end, "public", 1),
            ("a no-break space in it", m.replace(" was ", "\u00a0was ") + end, "public", 1),
            ("another word", m.replace("drafted", "written") + end, "public", 1),
            ("another letter case", m.replace("NEEDS", "Needs") + end, "public", 1),
            ("internal, no visibility marker", two + end, "internal", 1),
            ("internal, two of them", (vis + "\n") * 2 + two + end, "internal", 1),
            ("internal, read as public", vis + "\n\n" + two + end, "public", 1)]
    rows += [("broken after word %d" % (k + 1), text + end, "public", 0) for k, text in enumerate(at)]
    _mk_rows(rows, lambda name, text, v: _br_marker_test(_mk_page(tmp, MK_FRONT + text), v))


def case_claim_marker_as_formatted(tmp):
    """PROSEWRAP-MARKER: a claim's marker as a formatter leaves it is a marker, counted once, at the line that holds its
    NEEDS, by docs-verify.md's marker program and by its return test alike, each run from the command's bytes on one
    page a row, whose first body line is the page-level marker: on one line; broken in a paragraph, a list item, a
    nested one under a tab, a quote and a quote in a list; with the quote's > carried into it by a second formatting, on
    one line, two and three; in CRLF; parted by a no-break space or a form feed; in lower case after a bracket; its
    opening bracket gone after one, broken or not; two on a line, one of them broken or not; in inline code; and in a
    fence that does not close. For each, check exits 1 printing the page-level marker's line and the claims', and remove
    exits 1 printing the claims' alone, the page as it was. No marker, so that remove passes: one in a fence that
    closes, broken or not; the words without their colon, without a bracket, after a bracket and a blank, with a word
    between them or with nothing between them; and NEEDS before a fence that opens with the other word."""
    c = "[NEEDS CLARIFICATION: no schedule found]"
    b = c.replace(" ", "\n", 1)
    rows = [("one line", "It runs nightly %s.\n" % c, [1]),
            ("a paragraph", "It runs\nnightly %s.\n" % b, [2]),
            ("a list item", "- It runs %s.\n" % b.replace("\n", "\n  "), [1]),
            ("a nested item, a tab", "- Outer.\n\t- It runs %s.\n" % b.replace("\n", "\n\t  "), [2]),
            ("a quote", "> It runs %s.\n" % b.replace("\n", "\n> "), [1]),
            ("a quote in a list", "- It:\n\n  > It runs %s.\n" % b.replace("\n", "\n  > "), [3]),
            ("a carried >, one line", "> It runs %s.\n" % b.replace("\n", " > "), [1]),
            ("a carried >, two lines", "> It runs %s.\n" % b.replace("\n", " >\n> "), [1]),
            ("a carried >, three lines", "> > It runs %s.\n" % b.replace("\n", "\n> > >\n> > "), [1]),
            ("CRLF", ("> It runs %s.\n" % b.replace("\n", " >\n> ")).replace("\n", "\r\n"), [1]),
            ("a no-break space", "It runs %s.\n" % b.replace("\n", "\u00a0"), [1]),
            ("a form feed", "It runs %s.\n" % b.replace("\n", "\f"), [1]),
            ("lower case after a bracket", "It shows [Draft]%s.\n" % c.lower(), [1]),
            ("the bracket gone", "It shows [Draft]%s.\n" % c[1:], [1]),
            ("the bracket gone, broken", "> It shows [Draft]%s.\n" % b[1:].replace("\n", "\n> "), [1]),
            ("two on a line", "It runs %s and stops %s.\n" % (c, c), [1]),
            ("two on a line, one broken", "It runs %s and stops %s.\n" % (c, b), [1]),
            ("two on two lines", "It runs %s and\nstops %s.\n" % (b, c), [1, 3]),
            ("inline code", "It says `%s`.\n" % c, [1]),
            ("a fence that does not close", "```\nIt runs %s\n" % b, [2]),
            ("after a fence that closes", "```\nIt runs %s\n```\n\nIt runs %s.\n" % (b, b), [6]),
            ("a fence that closes", "```\nIt runs %s\n%s\n```\n" % (b, c), []),
            ("no colon", "It says [NEEDS CLARIFICATION].\n", []), ("no bracket", "It NEEDS CLARIFICATION: no.\n", []),
            ("a bracket and a blank", "[Draft] needs clarification: no.\n", []),
            ("a word between", "It [NEEDS no CLARIFICATION: x].\n", []),
            ("nothing between", "It [NEEDSCLARIFICATION: x].\n", []),
            ("split by a fence", "It [NEEDS\n```\nCLARIFICATION: x]\n```\n", [])]
    head = MK_FRONT + _ec_marker() + "\n\n"
    first = head.count("\n")

    def got(name, body):
        page = _mk_page(tmp, (head.replace("\n", "\r\n") if "\r\n" in body else head) + body)
        before = _bytes_of(page)
        seen = [_mk_unmapped(tmp, page), _mk_program(page, "public", "check"), _mk_program(page, "public", "remove")]
        return seen + [_bytes_of(page) == before]

    def want(lines):
        lines = [first + k for k in lines]
        return [lines, (1, [first - 1] + lines), (1, lines) if lines else (0, []), bool(lines)]
    _mk_rows([(name, body, want(lines)) for name, body, lines in rows], got)
    page = _mk_page(tmp, MK_FRONT + "".join(body for _, body, lines in rows if not lines))
    _eq(_mk_program(page, "public", "check"), (0, []), "check passes a page holding what is no marker")


def case_page_marker_removed(tmp):
    """PROSEWRAP-MARKER: docs-verify.md's marker program in remove mode, run from the command's bytes, takes off the
    page-level marker as a formatter leaves it -- on one line, on two, on as many as it has words -- every line of it,
    and one blank line under it where there is one, every other byte, the line endings, a leading byte-order mark and
    the file's mode kept, and no other file left beside the page. It exits 1 with the page as it was where text was
    joined to the marker, where it is indented, below other text or worded otherwise, where an internal page is read as
    a public one, where a claim's marker stands below it, broken as a quote formatted twice leaves it, and where the
    page is a symbolic link."""
    m, vis = _ec_marker(), VISIBILITY_MARKER
    two = m.replace(" code and ", " code and\n")
    _eq(two.count("\n"), 1, "the marker broken over two lines")
    crlf = lambda text: text.replace("\n", "\r\n")
    rows = [("one line", MK_FRONT + m + "\n\n" + MK_TEXT, "public", MK_FRONT + MK_TEXT),
            ("two lines", MK_FRONT + two + "\n\n" + MK_TEXT, "public", MK_FRONT + MK_TEXT),
            ("a line a word", MK_FRONT + m.replace(" ", "\n") + "\n\n" + MK_TEXT, "public", MK_FRONT + MK_TEXT),
            ("CRLF", crlf(MK_FRONT + two + "\n\n" + MK_TEXT), "public", crlf(MK_FRONT + MK_TEXT)),
            ("no blank line under it", MK_FRONT + two + "\n" + MK_TEXT, "public", MK_FRONT + MK_TEXT),
            ("two blank lines under it", MK_FRONT + two + "\n\n\n" + MK_TEXT, "public", MK_FRONT + "\n" + MK_TEXT),
            ("blanks after it", MK_FRONT + two + "  \n\n" + MK_TEXT, "public", MK_FRONT + MK_TEXT),
            ("no line end", MK_FRONT + two, "public", MK_FRONT),
            ("internal", MK_FRONT + vis + "\n\n" + two + "\n\n" + MK_TEXT, "internal",
             MK_FRONT + vis + "\n\n" + MK_TEXT),
            ("a byte-order mark", "\ufeff" + crlf(MK_FRONT + vis + "\n" + two + "\n\n" + MK_TEXT), "internal",
             "\ufeff" + crlf(MK_FRONT + vis + "\n" + MK_TEXT))]
    kept = [("text joined to it", two + " " + MK_TEXT, "public"),
            ("indented", " " + two + "\n\n" + MK_TEXT, "public"),
            ("below other text", MK_TEXT + "\n" + two + "\n", "public"),
            ("another word", two.replace("drafted", "written") + "\n\n" + MK_TEXT, "public"),
            ("internal, read as public", vis + "\n\n" + two + "\n\n" + MK_TEXT, "public"),
            ("internal, other text first", MK_TEXT + "\n" + two + "\n\n" + MK_TEXT, "internal"),
            ("a claim's marker below", two + "\n\n> It runs [NEEDS >\n> CLARIFICATION: when].\n", "public")]
    rows += [(name, MK_FRONT + text, v, None) for name, text, v in kept]
    top = os.path.join(tmp, "docs")
    os.mkdir(top)

    def got(name, text, v):
        page = _mk_page(top, text)
        os.chmod(page, 0o640)
        code = _mk_program(page, v, "remove")[0]
        _eq((os.listdir(top), stat.S_IMODE(os.stat(page).st_mode)), (["page.md"], 0o640),
            name + ": the page alone, its mode kept")
        after = _bytes_of(page).decode("utf-8")
        return None if (code, after) == (1, text) else after if code == 0 else (code, after)
    _mk_rows(rows, got)
    page = _mk_page(top, rows[0][1])
    link = os.path.join(tmp, "link.md")
    os.symlink(page, link)
    _eq((_mk_program(link, "public", "remove"), _bytes_of(page).decode("utf-8")), ((1, []), rows[0][1]),
        "a link refused")


def case_capture_return_notes_held(tmp):
    """docs-capture.md's capture return test, run from the command's own bytes. In the notes form, an account of four
    lines -- three numbered, and one stating a precondition alone, uncoverable -- against four images: the
    composer's captures, given out of order, are held and slotted by step, then image number, step-1, step-2 and
    step-2-2, the names the copies'; the fourth image, which no capture names, is unaligned. Each refusal writes
    neither file: an after_step no step has, and one image in two captures, are captures; an image the capture does
    not hold is image; a shows on no line of the copy is shows, and so is a shows taken from the uncoverable line,
    since R24a holds a shows to a line a step covers; an extra key in a capture, and a shows of one space, are
    captures; a line to cover given no entry is lines. A line of a no-break space alone is a line to cover, R24a's
    whitespace being space and tab, and its quote is held. A list-form account is held, its capture this program's
    own, and a list-form quote of a no-break space alone is coverage, its blankness every whitespace's. The program
    holds R24a's opening number as the held-return program does, as one text."""
    for anchor in (DC_RETURN, DC_HELD):
        _eq(_dc_program(anchor).count(R24A_OPENING), 1, "R24a's opening number in the program holding %r" % anchor)
    walk = tempfile.mkdtemp(dir=tmp)
    account = (b"01. The Orders list; click New order\n02. The empty order form; click Save\n"
               b"Signed in as a customer.\n03. The saved order, with its number\n")
    handed = {"capture": [{"number": n, "name": "%02d.png" % n} for n in (1, 2, 3, 4)],
              "handed": ["01.png", "02.png", "03.png", "04.png"], "not_read": []}
    steps = [{"action": "click", "target": {"label": "New order"}, "expect": {"kind": "heading",
                                                                              "label": "The empty order form"}},
             {"action": "click", "target": {"label": "Save"}, "expect": {"kind": "text", "label": "The saved order"}}]
    coverage = [{"quote": "click New order", "line": 1, "steps": [1]}, {"quote": "click Save", "line": 2, "steps": [2]},
                {"quote": "Signed in as a customer.", "line": 3, "uncoverable": "It states a precondition."},
                {"quote": "The saved order", "line": 4, "steps": [2]}]
    captures = [{"image": "03.png", "after_step": 2, "shows": "The saved order, with its number"},
                {"image": "02.png", "after_step": 2, "shows": "The empty order form; click Save"},
                {"image": "01.png", "after_step": 1, "shows": "The Orders list; click New order"}]
    held = {"status": "DONE", "preconditions": ["Signed in as a customer."], "steps": steps, "coverage": coverage,
            "captures": captures}
    code, obj, written, spec = _dc_return_test(walk, "notes", account, handed, held)
    _eq((code, obj), (0, {"held": True, "steps": 2, "uncoverable": [3], "outside": [],
                          "taken": ["step-1", "step-2", "step-2-2"], "not_taken": [["04.png", "unaligned"]]}),
        "the notes form held")
    _eq(([(c["slot"], c["after_step"], c["name"]) for c in written["taken"]], spec),
        ([("step-1", 1, "01.png"), ("step-2", 2, "02.png"), ("step-2-2", 2, "03.png")], True),
        "slotted by step, then image number, from an out-of-order list")
    for change, word, what in (
            ({"captures": [dict(captures[0], after_step=3)] + captures[1:]}, "captures", "an after_step no step has"),
            ({"captures": captures + [dict(captures[1], after_step=1)]}, "captures", "one image in two captures"),
            ({"captures": [dict(captures[0], slot="step-9")] + captures[1:]}, "captures", "an extra key in a capture"),
            ({"captures": [dict(captures[0], shows=" ")] + captures[1:]}, "captures", "a shows of one space"),
            ({"captures": [dict(captures[0], image="05.png")] + captures[1:]}, "image", "an image not the capture's"),
            ({"captures": [dict(captures[0], shows="The saved order, with its total")] + captures[1:]}, "shows",
             "a shows on no line"),
            ({"captures": [dict(captures[0], shows="Signed in as a customer.")] + captures[1:]}, "shows",
             "a shows from the uncoverable line"),
            ({"coverage": coverage[:2] + coverage[3:]}, "lines", "a line to cover with no entry")):
        _eq(_dc_return_test(walk, "notes", account, handed, dict(held, **change)),
            (1, {"held": False, "test": word}, None, False), what)
    # R24a's whitespace is space and tab alone: a line of a no-break space is a line to cover, and its quote is held.
    blank = {"quote": chr(0xa0), "line": 5, "uncoverable": "It holds no words."}
    code, obj, _, _ = _dc_return_test(walk, "notes", account + chr(0xa0).encode("utf-8") + b"\n", handed,
                                      dict(held, coverage=coverage + [blank]))
    _eq((code, obj and obj.get("uncoverable")), (0, [3, 5]), "a line of a no-break space alone, its quote held")
    account = b"1. Open Orders.\n   ![The list](01.png)\n2. Click Save.\n"
    folder = {"account": "capture.md", "images": ["01.png"], "preamble": [], "outside": [],
              "items": [{"number": 1, "first": 1, "last": 2, "lines": [1]}, {"number": 2, "first": 3, "last": 3,
                                                                              "lines": [3]}],
              "refs": [{"item": 1, "pos": 1, "line": 2, "alt": "The list", "name": "01.png"}]}
    held = {"status": "DONE", "preconditions": [], "left_out": {"names": [], "urls": []},
            "steps": [{"action": "click", "target": {"label": "Orders"}, "expect": {"kind": "visible",
                                                                                    "label": "Orders"}},
                      {"action": "click", "target": {"label": "Save"}, "expect": {"kind": "visible", "label": "Save"}}],
            "coverage": [{"quote": "Open Orders.", "line": 1, "steps": [1]}, {"quote": "Click Save.", "line": 3,
                                                                              "steps": [2]}]}
    code, obj, written, spec = _dc_return_test(walk, "list", account, folder, held)
    _eq((code, obj["taken"], written["taken"], spec),
        (0, ["step-1"], [{"slot": "step-1", "after_step": 1, "shows": "The list", "item": 1, "pos": 1,
                          "name": "01.png"}], True), "a list-form account held")
    # In the list form a quote's blankness is every whitespace's: a quote of a no-break space alone is coverage.
    nbsp = dict(held, coverage=[dict(held["coverage"][0], quote=chr(0xa0))] + held["coverage"][1:])
    _eq(_dc_return_test(walk, "list", account, folder, nbsp), (1, {"held": False, "test": "coverage"}, None, False),
        "a list-form quote of a no-break space alone")


# ---- align ----

# Where a ref's record stands in its tree, as the self-test names it apart from the script's own constants.
REC_TREE_PATH = ".dev-workflows/records/"
ALIGN_KEYS = ["pairs", "expect_differs", "digest_pairs", "left_unpaired", "right_unpaired", "last_pair", "left",
              "right"]
# EC section 4's record example's step 3, blocked: the digest of navigate /admin/orders, DIGEST_VECTORS' fifth.
EC_DIGEST3 = "sha256:" + DIGEST_VECTORS[4][3]


def _astep(action, target, expect=None):
    """A full step walk-new takes, its expect {kind: visible} where none is given."""
    return {"action": action, "target": target, "expect": expect if expect is not None else {"kind": "visible"}}


def _align(tmp, top, right, left=None, wid=None, left_record=None, name="al"):
    """align's (exit, stdout, stderr). `right` and `left` are each a list of steps, written as {"steps": ...}, or an
    object, written as it stands."""
    def put(obj, side):
        return _json_file(tmp, obj if isinstance(obj, dict) else {"steps": obj}, "%s-%s.json" % (name, side))
    argv = ["align", "--repo", top, "--right", put(right, "right")]
    if left is not None:
        argv += ["--left", put(left, "left")]
    if wid is not None:
        argv += ["--id", wid]
    if left_record is not None:
        argv += ["--left-record", left_record]
    return _call(argv)


def _aligned(tmp, top, right, **kw):
    code, out, err = _align(tmp, top, right, **kw)
    _eq((code, err), (0, ""), "align's exit and stderr")
    return _obj(out)


def _alignment_of(pairs, left, right, differs=(), digests=()):
    """R6's object for `pairs` between a left list of `left` steps and a right one of `right`."""
    lp, rp = {p[0] for p in pairs}, {p[1] for p in pairs}
    return {"pairs": [list(p) for p in pairs], "expect_differs": [list(p) for p in differs],
            "digest_pairs": [list(p) for p in digests],
            "left_unpaired": [k for k in range(1, left + 1) if k not in lp],
            "right_unpaired": [k for k in range(1, right + 1) if k not in rp],
            "last_pair": list(pairs[-1]) if pairs else None, "left": left, "right": right}


def _bare_top(tmp, name="top"):
    top = os.path.join(tmp, name)
    os.makedirs(top)
    return top


def case_align_wizard(tmp):
    """A left list that stops part way through the skeleton: its Next pairs with the skeleton's first Next, the
    earliest right-hand step that can stand there, so the steps after it stay unpaired and are asked. The object holds
    R6's keys in R6's order; no git runs, the two lists are read, nothing else, and nothing is written."""
    top = _bare_top(tmp)
    nav, nxt = _astep("navigate", "/orders/new"), _astep("click", {"label": "Next"})
    right = [nav, nxt, _astep("type", {"label": "Quantity"}), nxt, _astep("click", {"label": "Save"})]
    code, out, err = _align(tmp, top, right, left=[nav, nxt])
    _eq((code, err), (0, ""), "exit and stderr")
    obj = _obj(out)
    _eq(list(obj), ALIGN_KEYS, "the keys, in order")
    _eq(obj, {"pairs": [[1, 1], [2, 2]], "expect_differs": [], "digest_pairs": [], "left_unpaired": [],
              "right_unpaired": [3, 4, 5], "last_pair": [2, 2], "left": 2, "right": 5})
    _eq(dict(_IO), {"git": 0, "reads": 2, "writes": 0}, "the two lists read, nothing else")
    _eq(os.listdir(top), [], "nothing made")


def case_align_tie_break_left_latest(tmp):
    """Where one right-hand step can pair with either of two left-hand ones, the pair takes the latest left-hand one:
    at the last place, and at a place before it."""
    top = _bare_top(tmp)
    a, b = _astep("click", {"label": "A"}), _astep("click", {"label": "B"})
    obj = _aligned(tmp, top, [a], left=[a, a])
    _eq(obj, _alignment_of([(2, 1)], 2, 1), "the last place")
    _eq((obj["pairs"], obj["left_unpaired"], obj["right_unpaired"]), ([[2, 1]], [1], []), "the brief's values")
    _eq(_aligned(tmp, top, [a, b], left=[a, a, b], name="before"), _alignment_of([(2, 1), (3, 2)], 3, 2),
        "a place before the last")


def case_align_fixed_choice(tmp):
    """Two longest pairings, {x, z} and {y, z}: the one answer is y's, its first place taking the earliest right-hand
    step, so every place is decided and the self-test holds one answer."""
    top = _bare_top(tmp)
    x, y, z = (_astep("click", {"label": t}) for t in "xyz")
    obj = _aligned(tmp, top, [y, x, z], left=[x, y, z])
    _eq(obj, _alignment_of([(2, 1), (3, 3)], 3, 3))
    _eq((obj["pairs"], obj["left_unpaired"], obj["right_unpaired"], obj["last_pair"]),
        ([[2, 1], [3, 3]], [1], [2], [3, 3]), "the brief's values")


def case_align_normalisation_and_expect(tmp):
    """Two steps pair where their normalised action and target are equal -- NFKC, case-folded, NFKC again, each run of
    whitespace one space, a mapping target's value set aside. Two paired steps' expects differ where any key's
    normalised value does, kind and value among them, or a key stands on one side alone; an expect equal once
    normalised does not differ."""
    top = _bare_top(tmp)
    left = _astep("click", {"label": "add  item"}, {"kind": "visible", "label": "Item"})
    right = _astep("click", {"label": " Add\u00a0Item", "value": "3"}, {"kind": "visible", "label": "Items"})
    _eq(_aligned(tmp, top, [right], left=[left]), _alignment_of([(1, 1)], 1, 1, differs=[(1, 1)]), "the brief's pair")
    click = {"label": "Add"}
    for k, (name, lstep, rstep, pairs, differs) in enumerate((
            ("expect equal once normalised", _astep("click", click, {"kind": "visible", "label": "ITEM  "}),
             _astep("click", click, {"kind": "Visible", "label": " item"}), [(1, 1)], []),
            ("kind alone", _astep("click", click, {"kind": "visible"}), _astep("click", click, {"kind": "hidden"}),
             [(1, 1)], [(1, 1)]),
            ("an expect's value", _astep("click", click, {"kind": "visible", "value": "1"}),
             _astep("click", click, {"kind": "visible", "value": "2"}), [(1, 1)], [(1, 1)]),
            ("a key on one side", _astep("click", click), _astep("click", click, {"kind": "visible", "label": "x"}),
             [(1, 1)], [(1, 1)]),
            ("a target key besides value", _astep("click", {"label": "Add", "role": "button"}),
             _astep("click", click), [], []),
            ("the action", _astep("click", click), _astep("type", click), [], []),
            ("a string and a mapping", _astep("navigate", "x"), _astep("navigate", {"label": "x"}), [], []),
            ("NFKC", _astep("click", {"label": "\ufb01le"}), _astep("click", {"label": "FILE"}), [(1, 1)], []),
            ("a string target", _astep("navigate", " /Orders/New"), _astep("navigate", "/orders/new"), [(1, 1)],
             []))):
        _eq(_aligned(tmp, top, [rstep], left=[lstep], name="n%d" % k), _alignment_of(pairs, 1, 1, differs), name)


def case_align_digest_pairs(tmp):
    """--left-record on EC section 4's record example, LF and CRLF alike: its blocked step 3, in the digest form, pairs
    with a skeleton step whose action is its action and whose digest is its target, and its expect is never compared;
    its differs step 2 pairs as any step does, its expect compared. A skeleton step 3 that digests otherwise, takes
    another action, or holds the digest's own text as its target pairs with nothing; nor does the skeleton's own step 3
    where the record's blocked step states action click over that navigate step's digest, a record in its form. The
    record keeps its bytes."""
    right = [_astep("navigate", "/orders/new", {"kind": "heading", "text": "New order"}),
             _astep("click", {"label": "Add item"}, {"kind": "visible", "label": "Line item details"}),
             _astep("navigate", "/Admin/Orders")]
    for name, data in (("lf", _ec_record()), ("crlf", _ec_record().replace("\n", "\r\n"))):
        top = os.path.join(tmp, name)
        _rput(top, data)
        before = _rstat(top)
        obj = _aligned(tmp, top, right, left_record="U-001", name=name)
        _eq(obj, _alignment_of([(1, 1), (2, 2), (3, 3)], 3, 3, differs=[(2, 2)], digests=[(3, 3)]), name)
        _true([3, 3] not in obj["expect_differs"], name + ": the digest pair is never compared")
        _eq((_rget(top), _rstat(top), _IO["git"], _IO["writes"]), (data.encode("utf-8"), before, 0, 0),
            name + ": the record untouched, no git run")
        _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR))), [RECORD_DIR], name + ": nothing made")
    top = os.path.join(tmp, "lf")
    click3 = _ec_record().replace("    action: navigate\n    target: \"" + EC_DIGEST3,
                                  "    action: click\n    target: \"" + EC_DIGEST3)
    _true(click3 != _ec_record(), "step 3's action rewritten")
    clicked = os.path.join(tmp, "click3")
    _rput(clicked, click3)
    _eq(_rcheck(clicked)["form"], WRITTEN, "a blocked step's stated action is not held to its digest: in form")
    _eq(_aligned(tmp, clicked, right, left_record="U-001", name="click3"),
        _alignment_of([(1, 1), (2, 2)], 3, 3, differs=[(2, 2)]), "its digest, but another stated action: no pair")
    for k, (name, step3) in enumerate((("another path", _astep("navigate", "/admin/other")),
                                       ("another action", _astep("click", "/admin/orders")),
                                       ("the digest's text", _astep("navigate", EC_DIGEST3)))):
        _eq(_aligned(tmp, top, right[:2] + [step3], left_record="U-001", name="d%d" % k),
            _alignment_of([(1, 1), (2, 2)], 3, 3, differs=[(2, 2)]), name)


def case_align_left_record(tmp):
    """--left-record reads the record as walk-check --record does and holds it to its form: out of its form, exit 3,
    record-form with walk-check --record's line and reason; out of its shape, record-form with walk-check's; nothing at
    its path -- records absent, or no entry of that name -- record-absent, line and reason null. Anything else standing
    there is exit 2, the reader's line. The --right file is held to its class first. A record in its form whose unit
    is not --left-record's id is record-form, line null and reason unit, after the form; its own id is compared with
    no name. Nothing is written, and the record keeps its bytes."""
    rec = _ec_record()
    right = [_astep("navigate", "/orders/new", {"kind": "heading", "text": "New order"})]
    target1 = "    target: \"/orders/new\"\n"
    comment = rec.replace(target1, "    # by hand\n" + target1)
    shape = rec + "captures: []\n"
    for name, data, line, reason in (("comment", comment, _line_of(comment, "    # by hand"), "line"),
                                     ("shape", shape, _line_of(shape, "captures: []"), "top-key"),
                                     ("shape-crlf", shape.replace("\n", "\r\n"), _line_of(shape, "captures: []"),
                                      "top-key")):
        top = os.path.join(tmp, name)
        _rput(top, data)
        before = _rstat(top)
        code, out, err = _align(tmp, top, right, left_record="U-001", name=name)
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", {"refused": "record-form", "line": line, "reason": reason},
                                                     0), name)
        _eq((_rget(top), _rstat(top)), (data.encode("utf-8"), before), name + ": the record untouched")
        code, out, err = _align(tmp, top, [{"record_step": 1}], left_record="U-001", name=name + "-right")
        _refused(code, out, err, WHY_RIGHT)
        _eq(_IO["reads"], 1, name + ": the record not read before the --right file's class")
    absent = {"refused": "record-absent", "line": None, "reason": None}
    for name, make in (("no-records", lambda top: os.makedirs(os.path.join(top, BACKLOG_DIR))),
                       ("no-record", lambda top: os.makedirs(_rdir(top)))):
        top = os.path.join(tmp, name)
        make(top)
        code, out, err = _align(tmp, top, right, left_record="U-001", name=name)
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", absent, 0), name)
        _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR))), [] if name == "no-records" else [RECORD_DIR],
            name + ": nothing made")
    elsewhere = os.path.join(tmp, "elsewhere")
    _rput(elsewhere, rec)
    for name, why, put in (("link", WHY_RECORD_FILE, lambda top: os.symlink(_rpath(elsewhere), _rpath(top))),
                           ("dir", WHY_RECORD_FILE, lambda top: os.mkdir(_rpath(top))),
                           ("records-link", WHY_RECORD_DIR,
                            lambda top: (os.rmdir(_rdir(top)), os.symlink(_rdir(elsewhere), _rdir(top))))):
        top = os.path.join(tmp, name)
        os.makedirs(_rdir(top))
        put(top)
        code, out, err = _align(tmp, top, right, left_record="U-001", name=name)
        _refused(code, out, err, why)
        _eq(_IO["writes"], 0, name + ": nothing written")
    _eq(_rget(elsewhere), rec.encode("utf-8"), "the link's target untouched")
    unit = {"refused": "record-form", "line": None, "reason": "unit"}
    top = os.path.join(tmp, "unit")
    _rput(top, rec.replace("  unit: U-001\n", "  unit: U-002\n"))
    before = _rstat(top)
    code, out, err = _align(tmp, top, right, left_record="U-001", name="unit")
    _eq((code, err, _obj(out), _IO["writes"]), (3, "", unit, 0), "another unit's record: record-form, unit")
    _rput(top, comment.replace("  unit: U-001\n", "  unit: U-002\n"))
    code, out, err = _align(tmp, top, right, left_record="U-001", name="unit-form")
    form = {"refused": "record-form", "line": _line_of(comment, "    # by hand"), "reason": "line"}
    _eq((code, _obj(out)), (3, form), "the form before the unit")
    top = os.path.join(tmp, "id")
    _rput(top, rec.replace("  id: U-001\n", "  id: U-002\n"))
    _eq(_aligned(tmp, top, right, left_record="U-001", name="id"), _alignment_of([(1, 1)], 3, 1),
        "the record's own id is compared with no name")


def case_align_record_step_left(tmp):
    """--left's {"record_step": <n>}, with --id, takes the record's step n -- its action, target and expect, decoded --
    where n is a confirmed step, and otherwise is exit 3, record-step, line and reason null: 9, no step; 2, differs; 3,
    blocked. The record is read only where a record_step stands, as --left-record reads it: record-absent, then
    record-form -- its shape, its form, then its unit, which must be --id -- then record-step; --id with no record_step
    reads none. walk-new's --from, with from_record, captures, unit and the rest,
    serves as a left list unchanged, read for its steps alone."""
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    before = _rstat(top)
    add = _astep("click", {"label": "Add item"}, {"kind": "visible", "label": "Item details"})
    left = {"unit": "U-001", "from_record": True, "role": "ignored", "steps": [{"record_step": 1}, add],
            "captures": [dict(CAP, after_step=1)]}
    new_order = _astep("navigate", "/Orders/New", {"kind": "heading", "text": "New order"})
    _eq(_aligned(tmp, top, [new_order, add], left=left, wid="U-001"), _alignment_of([(1, 1), (2, 2)], 2, 2),
        "the record's step 1, its expect the skeleton's")
    old_order = _astep("navigate", "/orders/new", {"kind": "heading", "text": "Old order"})
    _eq(_aligned(tmp, top, [old_order], left=[{"record_step": 1}], wid="U-001", name="old"),
        _alignment_of([(1, 1)], 1, 1, differs=[(1, 1)]), "the record's expect, compared")
    step = {"refused": "record-step", "line": None, "reason": None}
    for n in (9, 2, 3):
        code, out, err = _align(tmp, top, [old_order], left=[add, {"record_step": n}], wid="U-001", name="s%d" % n)
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", step, 0), "record_step %d" % n)
    _eq((_rget(top), _rstat(top)), (_ec_record().encode("utf-8"), before), "the record untouched")
    other = os.path.join(tmp, "other")
    os.makedirs(os.path.join(other, BACKLOG_DIR))
    code, out, err = _align(tmp, other, [old_order], left=[{"record_step": 1}], wid="U-001", name="absent")
    _eq((code, err, _obj(out)), (3, "", {"refused": "record-absent", "line": None, "reason": None}), "record-absent")
    _eq(_aligned(tmp, other, [old_order], left=[add], wid="U-001", name="none"), _alignment_of([], 1, 1),
        "--id with no record_step: no record read")
    _eq(_IO["reads"], 2, "the two lists alone")
    _rput(other, _ec_record().replace("  unit: U-001\n", "  unit: U-002\n"))
    code, out, err = _align(tmp, other, [old_order], left=[{"record_step": 9}], wid="U-001", name="unit")
    _eq((code, err, _obj(out), _IO["writes"]), (3, "", {"refused": "record-form", "line": None, "reason": "unit"}, 0),
        "another unit's record: record-form, unit, before record-step")
    comment = _ec_record().replace("    target: \"/orders/new\"\n", "    # by hand\n    target: \"/orders/new\"\n")
    _rput(other, comment)
    code, out, err = _align(tmp, other, [old_order], left=[{"record_step": 9}], wid="U-001", name="form")
    _eq((code, err, _obj(out)), (3, "", {"refused": "record-form", "line": _line_of(comment, "    # by hand"),
                                         "reason": "line"}), "record-form, before record-step")


def case_align_nothing_pairs(tmp):
    """Lists with no step in common pair nothing: pairs empty, last_pair null, every step unpaired. A record whose
    steps: holds no step is in its form, and gives a left list of none."""
    top = _bare_top(tmp)
    a, b = _astep("click", {"label": "A"}), _astep("click", {"label": "B"})
    obj = _aligned(tmp, top, [b, b], left=[a])
    _eq(obj, {"pairs": [], "expect_differs": [], "digest_pairs": [], "left_unpaired": [1], "right_unpaired": [1, 2],
              "last_pair": None, "left": 1, "right": 2})
    top = os.path.join(tmp, "empty")
    _rput(top, REC_HEAD)
    _eq(_rcheck(top)["form"], WRITTEN, "a record of no step is in its form")
    _eq(_aligned(tmp, top, [b], left_record="U-001", name="empty"), _alignment_of([], 0, 1), "no step on the left")


def case_align_prints_no_text(tmp):
    """align prints indices and counts alone: no target, expect, value, role, environment or precondition text of
    either list or of the record reaches stdout, paired or unpaired, its expect differing or not. Stdout holds R6's
    keys, null, digits and JSON's own marks, nothing else."""
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    left = [_astep("click", {"label": "Qzleft one"}, {"kind": "qzkind", "label": "Qzexpect one"}),
            _astep("navigate", "/qz/left/two"), {"record_step": 1}]
    right = [_astep("click", {"label": "QZLEFT  ONE", "value": "qzvalue"}, {"kind": "qzkind", "label": "Qzother"}),
             _astep("type", {"label": "Qzright three"}, {"kind": "qzkind", "text": "qztext"}),
             _astep("navigate", "/Admin/Orders", {"kind": "qzkind"}),
             _astep("click", {"label": "Add item"}, {"kind": "visible", "label": "Qz details"})]
    outs = []
    for name, kw in (("left", {"left": left, "wid": "U-001"}), ("record", {"left_record": "U-001"})):
        code, out, err = _align(tmp, top, right, name=name, **kw)
        _eq((code, err), (0, ""), name)
        outs.append(out)
    _eq(_obj(outs[0])["expect_differs"], [[1, 1]], "a pair whose expect differs")
    _eq(_obj(outs[1])["digest_pairs"], [[3, 3]], "a digest pair")
    texts = ("qz", "orders", "add item", "details", "customer", "staging", "catalog", "seeded", "sha256", "84e4",
             "heading", "visible", "navigate", "click", "type")
    for name, out in zip(("left", "record"), outs):
        _true(not any(t in out.lower() for t in texts), name + ": no text of the lists or the record")
        rest = out
        for key in sorted(ALIGN_KEYS + ["null"], key=len, reverse=True):  # pairs stands inside digest_pairs
            rest = rest.replace(key, "")
        _true(re.fullmatch(r"[\[\]{}\",:0-9 \n]*", rest) is not None, name + ": keys, null, digits and marks alone")


def case_align_bad_args(tmp):
    """Each is exit 2 with its fixed line, nothing written and no git run. Before anything is read: both --left and
    --left-record, neither, no --right, --id with --left-record, a flag twice or as --flag=value, --record or --records
    on align, a path outside the absolute-path class, --left-record or --id outside the unit-id class, --repo no
    directory. Then each list held to its class: 201 steps or none, a step out of walk-new's -- a list value among
    them --, a record_step on the right or one outside its class, no steps, a file above 1 MiB or not a regular file;
    and a record_step with no --id, the record not read. --left is held to its class before --right. A list file of
    exactly 1 MiB is in; one byte more is out."""
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    step = _astep("click", {"label": "A"})
    good = _json_file(tmp, {"steps": [step]}, "good.json")
    base = ["align", "--repo", top, "--right", good]
    for argv, why in (
            (base + ["--left", good, "--left-record", "U-001"], WHY_USAGE),
            (base, WHY_USAGE),
            (["align", "--repo", top, "--left", good], WHY_USAGE),
            (base + ["--left-record", "U-001", "--id", "U-001"], WHY_USAGE),
            (base + ["--left", good, "--id", "U-001", "--id", "U-001"], WHY_USAGE),
            (base + ["--left", good, "--left", good], WHY_USAGE),
            (base + ["--right", good, "--left", good], WHY_USAGE),
            (base + ["--left-record", "U-001", "--left-record", "U-001"], WHY_USAGE),
            (base + ["--left=" + good], WHY_USAGE),
            (base + ["--left", good, "--record"], WHY_USAGE),
            (base + ["--left", good, "--records"], WHY_USAGE),
            (["align", "--right", good, "--left", good], WHY_USAGE),
            (base + ["--left", "good.json"], WHY_LEFT_PATH),
            (["align", "--repo", top, "--right", "good.json", "--left", good], WHY_RIGHT_PATH),
            (base + ["--left-record", "../x"], WHY_LEFT_RECORD),
            (base + ["--left", good, "--id", "../x"], WHY_ID),
            (["align", "--repo", good, "--right", good, "--left", good], WHY_REPO)):
        code, out, err = _call(argv)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (argv[3:],))
    big = _json_file(tmp, {"steps": [step], "pad": "x" * STEPS_FILE_CAP}, "big.json")
    linked = os.path.join(tmp, "linked.json")
    os.symlink(good, linked)
    files = [("201 steps", {"steps": [step] * 201}), ("no step", {"steps": []}), ("no steps", {"unit": "U-001"}),
             ("a list", [step]), ("steps an object", {"steps": {"action": "click"}}),
             ("an action out of class", {"steps": [dict(step, action="hover")]}),
             ("an expect with no kind", {"steps": [dict(step, expect={"label": "x"})]}),
             ("a key besides", {"steps": [dict(step, note="x")]}),
             ("a list value in a target", {"steps": [dict(step, target={"label": ["a", "b"]})]}),
             ("a list value in an expect", {"steps": [dict(step, expect={"kind": "visible", "label": ["a"]})]}),
             ("a list target", {"steps": [dict(step, target=["a"])]}),
             ("a record_step of 0", {"steps": [{"record_step": 0}]}),
             ("a record_step true", {"steps": [{"record_step": True}]}),
             ("a record_step beside a key", {"steps": [{"record_step": 1, "action": "click"}]})]
    for side, why in (("--left", WHY_LEFT), ("--right", WHY_RIGHT)):
        for k, (name, obj) in enumerate(files + [("above 1 MiB", big), ("a link", linked)]):
            path = obj if isinstance(obj, str) else _json_file(tmp, obj, "f%d.json" % k)
            argv = ["align", "--repo", top, "--right", path if side == "--right" else good,
                    "--left", path if side == "--left" else good, "--id", "U-001"]
            code, out, err = _call(argv)
            _refused(code, out, err, why)
            _eq((_IO["git"], _IO["writes"]), (0, 0), "%s %s: no git run, nothing written" % (side, name))
            _true(_IO["reads"] <= 2, "%s %s: the record not read" % (side, name))
    for side, why in (("--left", WHY_LEFT), ("--right", WHY_RIGHT)):  # 1 MiB, 1,048,576 bytes, in; one byte more out
        for size, ok in ((1048576, True), (1048577, False)):
            head = json.dumps({"steps": [step], "pad": ""})
            path = _json_file(tmp, json.dumps({"steps": [step], "pad": "x" * (size - len(head))}), "edge.json")
            _eq(os.path.getsize(path), size, "the file's size")
            argv = ["align", "--repo", top, "--right", path if side == "--right" else good,
                    "--left", path if side == "--left" else good]
            code, out, err = _call(argv)
            if ok:
                _eq((code, err, _obj(out)["pairs"]), (0, "", [[1, 1]]), "%s of %d bytes, in" % (side, size))
            else:
                _refused(code, out, err, why)
    many = _json_file(tmp, {"steps": [step] * 201}, "many.json")
    code, out, err = _call(["align", "--repo", top, "--right", many, "--left", many])
    _refused(code, out, err, WHY_LEFT)
    _eq(_IO["reads"], 1, "--left held to its class first")
    rs = _json_file(tmp, {"steps": [{"record_step": 1}]}, "rs.json")
    code, out, err = _call(["align", "--repo", top, "--right", rs, "--left", good])
    _refused(code, out, err, WHY_RIGHT)
    code, out, err = _call(["align", "--repo", top, "--right", good, "--left", rs])
    _refused(code, out, err, WHY_LEFT_ID)
    _eq(_IO["reads"], 2, "a record_step with no --id: the two lists read, the record not")


# ---- moved --records ----

def _records_repo(tmp):
    """A repository whose branch docs/a drafts U-2 and adds U-2's record, .dev-workflows/records/U-2.yml, and whose
    main, after docs/a was cut from it, adds U-1's; HEAD on main, no origin."""
    top = _repo(tmp, _units(("U-1", "missing"), ("U-2", "missing")))
    _fx(top, "switch", "-q", "-c", "docs/a")
    _put(top, _units(("U-1", "missing"), ("U-2", "drafted")))
    _rput(top, "a record\n", "U-2")
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "docs/a drafts U-2, its record")
    _fx(top, "switch", "-q", "main")
    _rput(top, "a record\n", "U-1")
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "U-1's record on main")
    return top


def _moved_records(top, *ids, base="main"):
    """moved --records' records member, once every other key is checked against moved's stdout without the flag, byte
    for byte, records is checked to come last, and its own keys to stand in their order."""
    code, out, err = _moved(top, *ids, base=base, records=True)
    _eq((code, err), (0, ""), "moved --records' exit and stderr")
    obj = _obj(out)
    _eq(list(obj)[-1], "records", "records, after today's keys")
    got = obj.pop("records")
    _eq(tuple(got), RECORDS_KEYS, "records' keys, in their order")
    code, plain, err = _moved(top, *ids, base=base)
    _eq((code, err), (0, ""), "moved's exit and stderr")
    _eq(json.dumps(obj, indent=2, ensure_ascii=True) + "\n", plain, "today's keys, byte for byte")
    return got


def _commit_record(top, uid, message, date=None, data="a record\n"):
    """A commit on the branch HEAD is on that adds <uid>'s record, its bytes `data`."""
    _rput(top, data, uid)
    _fx(top, "add", "-A", date=date)
    _fx(top, "commit", "-qm", message, date=date)


def case_moved_records_base_and_refs(tmp):
    """main, the base, holds U-1's record; docs/a, whose commit HEAD lacks, holds U-2's. With origin, the base is
    origin/main, and the local main is a base member where moved reads it -- holding commits origin/main lacks, HEAD
    not on it, or one git cannot place -- so a record either holds is named by it, origin/main first; a local main that
    is an ancestor of origin/main, or that HEAD is on, is not read. R11b: where git reads docs/a's status and not its
    records, docs/a stands in moved, which its status gives, and in unreadable at once. origin/main and the local main
    hold U-3's record with bytes of their own: docs/c, cut from the local main with one commit that touches no record,
    holds its U-1 and U-3 records unchanged, U-1's on the local main alone, and docs/o, cut from origin/main so, holds
    origin/main's U-2 and U-3 records unchanged; each is left out for every id it holds, every base member's entries
    compared, none in place of another's, and examined counts both."""
    top = _records_repo(tmp)
    _eq(_moved_records(top, "U-1", "U-2"),
        _recs({"U-1": ["main"]}, {"U-2": [{"ref": "docs/a", "ahead": True}]}, 1))
    docs_a, real = _fx(top, "rev-parse", "docs/a").strip(), _git

    def git(top_, *args):
        if args == ("ls-tree", "-z", "--full-tree", docs_a, "--", REC_TREE_PATH + "U-1.yml", REC_TREE_PATH + "U-2.yml"):
            return 128, b""
        return real(top_, *args)
    code, out, err = _with("_git", git, lambda: _moved(top, "U-1", "U-2", records=True))
    _eq((code, err, _obj(out)), (0, "", {
        "moved": {"U-2": ["docs/a"]}, "unreadable": ["docs/a"], "base": _base_member(), "read": 1,
        "more": 0, "names_outside_class": 0, "records": _recs({"U-1": ["main"]}, {}, 1)}),
        "docs/a in moved and in unreadable at once")
    four = (("U-1", "missing"), ("U-2", "missing"), ("U-3", "missing"), ("U-4", "missing"))
    sub = os.path.join(tmp, "origin")
    os.makedirs(sub)
    top, other = _cloned(sub, _units(*four))
    _fx(top, "branch", "w")
    _rput(top, "a record\n", "U-1")
    _commit_record(top, "U-3", "the local main: U-1's and U-3's records, unpushed")
    _rput(other, "a record\n", "U-2")
    _commit_record(other, "U-3", "origin: U-2's and U-3's records", data="origin's record\n")
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_records(top, "U-1", "U-2", "U-3", "U-4"),
        _recs({"U-1": ["main"], "U-2": ["origin/main"], "U-3": ["origin/main", "main"]}),
        "a local main holding commits origin/main lacks")
    local, remote = (_fx(top, "rev-parse", ref).strip() for ref in ("main", "origin/main"))
    real = _git
    for k, answer in enumerate(((128, b""), None)):  # one git cannot place is read, as moved reads it
        def git(top_, *args, answer=answer):
            return answer if args == ("merge-base", "--is-ancestor", local, remote) else real(top_, *args)
        _eq(_with("_git", git, lambda: _moved_records(top, "U-1", "U-2", "U-3")),
            _recs({"U-1": ["main"], "U-2": ["origin/main"], "U-3": ["origin/main", "main"]}),
            "a local main git cannot place, %d" % k)
    for name, start in (("docs/c", "main"), ("docs/o", "origin/main")):
        _fx(top, "switch", "-q", "-c", name, start)
        _note(top, name + ": a commit that touches no record")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_records(top, "U-1", "U-2", "U-3", "U-4"),
        _recs({"U-1": ["main"], "U-2": ["origin/main"], "U-3": ["origin/main", "main"]}, {}, 2),
        "docs/c and docs/o, each holding its base member's records unchanged")
    _fx(top, "branch", "-q", "-D", "docs/c", "docs/o")
    _fx(top, "switch", "-q", "main")
    _eq(_moved_records(top, "U-1", "U-2", "U-3"),
        _recs({"U-2": ["origin/main"], "U-3": ["origin/main"]}, {}, 0), "HEAD on the local main")
    sub = os.path.join(tmp, "behind")
    os.makedirs(sub)
    top, other = _cloned(sub, _units(*four))
    _fx(top, "branch", "w")
    _commit_record(other, "U-4", "origin: U-4's record")
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "pull", "-q", "--ff-only", "origin", "main")
    _fx(other, "rm", "-q", REC_TREE_PATH + "U-4.yml")
    _fx(other, "commit", "-qm", "origin: U-4's record removed")
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_records(top, "U-4"), _recs({}, {}, 0), "a local main behind origin/main")


def case_moved_records_ahead_false(tmp):
    """refs/remotes/origin/<HEAD's branch> at a commit of HEAD's branch, holding U-3's record as it stood there, since
    changed on w: HEAD holds every commit it does, so it is not ahead. `merge-base --is-ancestor <oid> HEAD` exiting
    neither 0 nor 1, or not answering, is ahead. main, the base, holds an earlier U-3 record, which w changed: a record
    held unchanged from HEAD's own commit -- its mode and object id HEAD's -- is this branch's, which a run here
    resumes, or, on a detached HEAD, stops on at its re-check, no capture in flight, whatever record the base holds: wc,
    cut from w with one commit that touches no record, and d, a worktree detached at wc's commit, each hold w's U-3
    record so, and neither counts, wc read and examined all the same, and asked no ahead test. Where HEAD's own ls-tree
    exits other than 0 or does not answer, nothing of HEAD's is compared, and wc and d count; one answering outside its
    form is exit 2. Where HEAD is on main instead, origin/w, w and wc are each ahead, and d counts."""
    top = _repo(tmp, _units(("U-3", "missing")))
    _commit_record(top, "U-3", "main: U-3's record, merged", data="the base's record\n")
    _fx(top, "switch", "-q", "-c", "w")
    _commit_record(top, "U-3", "w: U-3's record")
    _fx(top, "update-ref", "refs/remotes/origin/w", "HEAD")
    with open(_rpath(top, "U-3"), "ab") as fh:
        fh.write(b"changed on w\n")
    _fx(top, "commit", "-qam", "w changes U-3's record")
    _fx(top, "switch", "-q", "-c", "wc")
    _note(top, "wc: a commit that touches no record")
    _fx(top, "switch", "-q", "w")
    d = os.path.join(tmp, "d")
    _fx(top, "worktree", "add", "-q", "--detach", d, "wc")
    base = {"U-3": ["main"]}
    _eq(_moved_records(top, "U-3"), _recs(base, {"U-3": [{"ref": "origin/w", "ahead": False}]}, 2),
        "wc and d holding HEAD's record unchanged, the base's another, counted for none")
    real, head_ls = _git, ("ls-tree", "-z", "--full-tree", "HEAD", "--", REC_TREE_PATH + "U-3.yml")
    wc, origin_w, calls = _fx(top, "rev-parse", "wc").strip(), _fx(top, "rev-parse", "origin/w").strip(), []

    def logged(top_, *args, **kw):
        calls.append(args)
        return real(top_, *args, **kw)
    _with("_git", logged, lambda: _moved(top, "U-3", records=True))
    _true(("ls-tree", "-z", "--full-tree", wc, "--", REC_TREE_PATH + "U-3.yml") in calls
          and ("merge-base", "--is-ancestor", origin_w, "HEAD") in calls
          and ("merge-base", "--is-ancestor", wc, "HEAD") not in calls, "wc read, and asked no ahead test")
    for k, answer in enumerate(((128, b""), None, (0, b"x"))):  # --repo's HEAD read alone forced
        def git(top_, *args, answer=answer, **kw):
            return answer if top_ == top and args == head_ls else real(top_, *args, **kw)
        code, out, err = _with("_git", git, lambda: _moved(top, "U-3", records=True))
        if k == 2:  # outside its form: git's anomaly, never a HEAD with no record
            _refused(code, out, err, WHY_RECORDS)
            continue
        got = _obj(out)["records"]
        got["refs"]["U-3"].sort(key=lambda r: r["ref"])
        _eq((code, err, got), (0, "", _recs(base, {"U-3": [{"ref": "origin/w", "ahead": False},
                                                           {"ref": "wc", "ahead": True}]}, 2, worktrees={"U-3": [d]})),
            "HEAD's entries unread, %d: the base's alone compared, wc and d counted" % k)
    for k, answer in enumerate(((128, b""), None)):
        def git(top_, *args, answer=answer, **kw):
            if args[:2] == ("merge-base", "--is-ancestor") and args[-1] == "HEAD":
                return answer
            return real(top_, *args, **kw)
        _eq(_with("_git", git, lambda: _moved_records(top, "U-3")),
            _recs(base, {"U-3": [{"ref": "origin/w", "ahead": True}]}, 2), "git answering %d" % k)
    _fx(top, "switch", "-q", "main")
    got = _moved_records(top, "U-3")
    got["refs"]["U-3"].sort(key=lambda r: r["ref"])
    _eq(got, _recs(base, {"U-3": [{"ref": "origin/w", "ahead": True}, {"ref": "w", "ahead": True},
                                  {"ref": "wc", "ahead": True}]}, 3, worktrees={"U-3": [d]}), "HEAD on main")


def case_moved_records_merged_ref_left_out(tmp):
    """docs/m, merged into main, holds U-5's record, which main has since removed: the base's own read covers what it
    holds, so docs/m is left out and examined counts it not. `merge-base --is-ancestor <oid> <base>` exiting neither 0
    nor 1, or not answering, leaves it in."""
    top = _repo(tmp, _units(("U-5", "missing")))
    _fx(top, "switch", "-q", "-c", "docs/m")
    _commit_record(top, "U-5", "docs/m: U-5's record")
    _fx(top, "switch", "-q", "main")
    _fx(top, "merge", "-q", "--no-ff", "-m", "merge docs/m", "docs/m")
    _fx(top, "rm", "-q", REC_TREE_PATH + "U-5.yml")
    _fx(top, "commit", "-qm", "main removes U-5's record")
    _eq(_moved_records(top, "U-5"), _recs({}, {}, 0))
    oid = _fx(top, "rev-parse", "docs/m").strip()
    real = _git
    for k, answer in enumerate(((128, b""), None)):
        def git(top_, *args, answer=answer, **kw):
            if args[:3] == ("merge-base", "--is-ancestor", oid) and args[-1] != "HEAD":
                return answer
            return real(top_, *args, **kw)
        _eq(_with("_git", git, lambda: _moved_records(top, "U-5")),
            _recs({}, {"U-5": [{"ref": "docs/m", "ahead": False}]}, 1), "git answering %d" % k)


def case_moved_records_unkept_ref_seen(tmp):
    """docs/u's backlog is its merge base's, so moved does not keep it and read counts it not; its record is listed
    all the same. Past the status read's caps, here 20 kept and 60 examined, it reads every ref moved lists past its
    drops, merged ones left out: r21, among the first 60, and r59, past them, are both listed, and examined counts the 62
    not merged, none unread (F3-D1). R11b: one whose tree git cannot read, past where moved stopped, is listed unreadable
    by its own name."""
    top = _repo(tmp, _units(("U-2", "missing")))
    _fx(top, "switch", "-q", "-c", "docs/u")
    _commit_record(top, "U-2", "docs/u: U-2's record, the backlog as it was")
    _fx(top, "switch", "-q", "main")
    code, out, err = _moved(top, "U-2")
    _eq((code, _obj(out)["read"]), (0, 0), "moved does not keep docs/u")
    _eq(_moved_records(top, "U-2"), _recs({}, {"U-2": [{"ref": "docs/u", "ahead": True}]}, 1))
    top = _repo(tmp, _units(("U-2", "missing")), "window")
    main_oid = _fx(top, "rev-parse", "main").strip()
    _branch_with(top, "kept", _units(("U-2", "drafted")))
    _fx(top, "switch", "-q", "-c", "held")
    _commit_record(top, "U-2", "held: U-2's record")
    _fx(top, "switch", "-q", "main")
    trees = {name: _fx(top, "rev-parse", name + "^{tree}").strip() for name in ("kept", "held")}
    for name in ("kept", "held"):
        _fx(top, "branch", "-q", "-D", name)
    for k in range(62):  # r21 and r59 hold U-2's record, r00 to r20 are kept, each older than the one before it
        tree = trees["held" if k in (21, 59) else "kept"]
        commit = _fx(top, "commit-tree", tree, "-p", main_oid, "-m", "r%02d" % k, date=1700001000 - k).strip()
        _fx(top, "update-ref", "refs/heads/r%02d" % k, commit)
    for name in ("m0", "m1"):  # merged, at main's own commit, newer than every r: the first two refs listed
        _fx(top, "update-ref", "refs/heads/" + name, main_oid)
    def capped(thunk):
        return _with("READ_REFS_CAP", 20, lambda: _with("EXAMINE_CAP", 60, thunk))
    res = capped(lambda: _moved_ok(top, "U-2"))
    _eq((res["read"], res["more"]), (20, 64 - 22), "moved kept 20, and stopped")
    r59 = {"ref": "r59", "ahead": True}
    _eq(capped(lambda: _moved_records(top, "U-2")), _recs({}, {"U-2": [{"ref": "r21", "ahead": True}, r59]}, 62))
    # R11b: r21's tree, past the point moved stopped and behind the two merged refs, cannot be read: it is named by
    # itself, never by the ref at its place among those read, and listed though moved never examined it.
    r21, real = _fx(top, "rev-parse", "r21").strip(), _git

    def git(top_, *args):
        if args == ("ls-tree", "-z", "--full-tree", r21, "--", REC_TREE_PATH + "U-2.yml"):
            return 128, b""
        return real(top_, *args)
    code, out, err = capped(lambda: _with("_git", git, lambda: _moved(top, "U-2", records=True)))
    _eq((code, err), (0, ""), "r21's ls-tree failing: the read goes on")
    got = _obj(out)
    _eq((got["unreadable"], got["read"], got["more"], got["records"]),
        (["r21"], 20, 64 - 22, _recs({}, {"U-2": [r59]}, 62)), "r21 unreadable, by its own name")


def case_moved_records_any_object(tmp):
    """Any entry at a ref's .dev-workflows/records/<id>.yml counts as a record: a directory, a symbolic link, an
    executable file, a submodule's entry, whose commit the repository lacks. A ref whose records is a file, or which
    holds nothing at the path, holds none. Once main holds U-1's record as a symbolic link to where docs/link's points,
    docs/link holds the base's entry, its mode and object id, and is left out; docs/text, cut from main, holds a file
    whose bytes are that link's target -- the same object id at another mode -- and counts. In a blobless clone, its
    source moved away, a record whose blob the clone lacks still counts, its entry being in the tree, and an absent path
    still holds none."""
    top = _repo(tmp, _units(("U-1", "missing")))
    rdir = os.path.join(top, BACKLOG_DIR, RECORD_DIR)
    for k, (name, make) in enumerate((
            ("docs/dir", lambda: (os.makedirs(os.path.join(rdir, "U-1.yml")),
                                  open(os.path.join(rdir, "U-1.yml", "x"), "w").close())),
            ("docs/link", lambda: (os.makedirs(rdir), os.symlink("elsewhere", os.path.join(rdir, "U-1.yml")))),
            ("docs/exec", lambda: (_rput(top, "x\n", "U-1"), os.chmod(_rpath(top, "U-1"), 0o755))),
            ("docs/gitlink", lambda: _fx(top, "update-index", "--add", "--cacheinfo",
                                         "160000,%s,%sU-1.yml" % ("0123456789" * 4, REC_TREE_PATH))),
            ("docs/file", lambda: open(rdir, "w").close()),
            ("docs/other", lambda: _rput(top, "x\n", "U-9")))):
        _fx(top, "switch", "-q", "-c", name, "main")
        make()
        if name != "docs/gitlink":  # the index alone holds a submodule's entry: add -A would drop it again
            _fx(top, "add", "-A", date=1700000000 + k)
        _fx(top, "commit", "-qm", name, date=1700000000 + k)
        _fx(top, "switch", "-q", "main")
        _true(not os.path.lexists(rdir), name + ": git took the records path away again")
    _eq(_moved_records(top, "U-1"),
        _recs({}, {"U-1": [{"ref": "docs/gitlink", "ahead": True}, {"ref": "docs/exec", "ahead": True},
                                      {"ref": "docs/link", "ahead": True}, {"ref": "docs/dir", "ahead": True}]},
         6))
    os.makedirs(rdir)
    os.symlink("elsewhere", os.path.join(rdir, "U-1.yml"))
    _fx(top, "add", "-A", date=1700000010)
    _fx(top, "commit", "-qm", "main: U-1's record, a symbolic link", date=1700000010)
    _fx(top, "switch", "-q", "-c", "docs/text")
    os.remove(os.path.join(rdir, "U-1.yml"))
    with open(os.path.join(rdir, "U-1.yml"), "w", encoding="utf-8") as fh:
        fh.write("elsewhere")
    _fx(top, "add", "-A", date=1700000011)
    _fx(top, "commit", "-qm", "docs/text: the link's target, as a file", date=1700000011)
    _fx(top, "switch", "-q", "main")
    link, text = (_fx(top, "ls-tree", ref, "--", REC_TREE_PATH + "U-1.yml").split("\t")[0].split(" ")
                  for ref in ("main", "docs/text"))
    _eq((link[0], text[0], link[2] == text[2]), ("120000", "100644", True), "one object id, at two modes")
    _eq(_moved_records(top, "U-1"),
        _recs({"U-1": ["main"]}, {"U-1": [{"ref": "docs/text", "ahead": True}, {"ref": "docs/gitlink", "ahead": True},
                                          {"ref": "docs/exec", "ahead": True}, {"ref": "docs/dir", "ahead": True}]},
              7), "main's record a symbolic link: docs/link's entry left out, docs/text's read")
    clone, blob = _partial_clone(tmp, "blobless", "blob:none")
    try:
        _fx(clone, "cat-file", "-e", blob)
        absent = False
    except subprocess.CalledProcessError:
        absent = True
    _true(absent, "the blobless clone lacks the record's blob")
    _eq(_moved_records(clone, "U-1", "U-9"),
        _recs({}, {"U-1": [{"ref": "origin/docs/x", "ahead": True}]}, 1),
        "a blobless clone: the record counts by its entry; U-9's absent path holds none")


def _partial_clone(tmp, name, filter_spec, keep=False):
    """A clone at <tmp>/<name>, by file:// with --filter=<filter_spec>, of a repository whose main holds U-1 and U-9
    and whose branch docs/x, cut from main, adds U-1's record and leaves the backlog as it was; the repository is then
    moved away, so its promisor cannot answer, unless `keep`. (the clone, the record's blob id)"""
    src = _repo(tmp, _units(("U-1", "missing"), ("U-9", "missing")), name + "-src")
    _fx(src, "switch", "-q", "-c", "docs/x")
    _commit_record(src, "U-1", "docs/x: U-1's record")
    _fx(src, "switch", "-q", "main")
    blob = _fx(src, "rev-parse", "docs/x:" + REC_TREE_PATH + "U-1.yml").strip()
    _fx(src, "config", "uploadpack.allowFilter", "true")
    top = os.path.join(tmp, name)
    _fx(tmp, "-c", "protocol.file.allow=always", "clone", "-q", "--filter=" + filter_spec, "file://" + src, top)
    _eq(_fx(top, "config", "--get", "remote.origin.partialclonefilter").strip(), filter_spec, name + "'s filter")
    if not keep:
        os.rename(src, src + "-gone")
    return top, blob


def case_moved_records_one_ls_tree_per_ref(tmp):
    """Each base member, HEAD and each ref read is asked by one `git ls-tree -z --full-tree <oid> -- <path>...`, every
    --id's record path in it, in --id's order -- the base first, then HEAD, then each ref, newest first -- here three
    refs and two ids, and no other worktree, so the worktree listing is the one call besides; no cat-file reads a
    record. An ls-tree that answers outside its form is exit 2 with R11's line, stdout empty: bytes after its last NUL,
    an entry with none, an empty entry, a mode or a type outside its set, an object id of another length, a path not
    asked for -- one that only ends as an asked one does among them -- or given twice, an entry not <mode> SP <type> SP
    <oid> TAB <path>. So is a ref whose object id git printed outside the object-id class, which no ls-tree is then
    asked about. R11b: a ref whose ls-tree exits other than 0, or does not answer, is a tree git cannot read here, never
    "no record": it is listed unreadable, as moved lists a ref it cannot answer for, is named in no records entry, and
    the read goes on, exit 0 -- in unreadable once, its refs newest first, where moved lists one too; and so is a
    treeless clone, a ref's tree absent locally, whether its promisor is moved away or could still answer, since the
    script lets git fetch nothing: the tree is as absent after the run. A tree:2 clone holds the ref's backlog and not
    its records/ tree: moved alone lists nothing, and --records lists the ref, which read counts not."""
    top = _repo(tmp, _units(("U-1", "missing"), ("U-2", "missing")))
    for k, name in enumerate(("r1", "r2", "r3")):
        _fx(top, "switch", "-q", "-c", name, "main")
        _commit_record(top, "U-%d" % (1 + k % 2), name, date=1700000000 + k)
    _fx(top, "switch", "-q", "main")
    oids = [_fx(top, "rev-parse", name).strip() for name in ("main", "r3", "r2", "r1")]
    paths = (REC_TREE_PATH + "U-1.yml", REC_TREE_PATH + "U-2.yml")
    real, calls = _git, []

    def logged(top_, *args):
        calls.append(args)
        return real(top_, *args)
    _with("_git", logged, lambda: _moved(top, "U-1", "U-2"))
    plain = list(calls)
    calls[:] = []
    got = _with("_git", logged, lambda: _moved(top, "U-1", "U-2", records=True))
    _eq(_IO["git"], len(calls), "_IO counts every git call")
    _eq(calls[:len(plain)], plain, "moved's own calls first, as without the flag")
    extra = calls[len(plain):]
    _eq([c for c in extra if c[0] == "ls-tree"],
        [("ls-tree", "-z", "--full-tree", oid, "--") + paths for oid in oids[:1] + ["HEAD"] + oids[1:]],
        "one ls-tree per base member, for HEAD and per ref read, every path in it")
    _eq(sorted(c[:2] for c in extra if c[0] != "ls-tree"),
        [("merge-base", "--is-ancestor")] * 6 + [("worktree", "list")],
        "beside them, three merged tests, three ahead tests and the worktree listing, and no cat-file")
    _eq((got[0], _obj(got[1])["records"]),
        (0, _recs({}, {"U-1": [{"ref": "r3", "ahead": True}, {"ref": "r1", "ahead": True}],
                                  "U-2": [{"ref": "r2", "ahead": True}]}, 3)))
    held = real(top, "ls-tree", "-z", "--full-tree", oids[1], "--", *paths)[1]
    blob = _fx(top, "rev-parse", "r3:" + paths[0]).strip()
    _eq(held, ("100644 blob %s\t%s\0" % (blob, paths[0])).encode("ascii"), "r3's answer, in ls-tree -z's form")
    plain_keys = {"moved": {}, "unreadable": [], "base": _base_member(), "read": 0, "more": 0,
                  "names_outside_class": 0}
    for k, answer in enumerate((None, (128, b""), (1, held))):  # r3's records ls-tree alone: a tree git cannot read
        def git(top_, *args, answer=answer):
            return answer if args == ("ls-tree", "-z", "--full-tree", oids[1], "--") + paths else real(top_, *args)
        code, out, err = _with("_git", git, lambda: _moved(top, "U-1", "U-2", records=True))
        _eq((code, err), (0, ""), "r3's ls-tree failing, %d: the read goes on" % k)
        _eq(_obj(out), dict(plain_keys, unreadable=["r3"], records=_recs(
            {}, {"U-1": [{"ref": "r1", "ahead": True}], "U-2": [{"ref": "r2", "ahead": True}]}, 3)),
            "r3 unreadable, in no records entry, %d" % k)
    # moved itself cannot read r2's backlog, so lists it; --records cannot read r3's, r2's or r1's tree: each is listed
    # once, newest first, and read counts r2 alone, the one moved kept.

    def lost(top_, *args):
        if args[:3] == ("ls-tree", "-z", "--full-tree") and args[3] in oids[1:]:
            if args[4:] == ("--",) + paths or args[3:] == (oids[2], "--", BACKLOG_PATH):
                return None
        return real(top_, *args)
    code, out, err = _with("_git", lost, lambda: _moved(top, "U-1", "U-2"))
    _eq((code, err, _obj(out)), (0, "", dict(plain_keys, unreadable=["r2"], read=1)), "moved alone lists r2")
    code, out, err = _with("_git", lost, lambda: _moved(top, "U-1", "U-2", records=True))
    _eq((code, err, _obj(out)), (0, "", dict(plain_keys, unreadable=["r3", "r2", "r1"], read=1,
                                             records=_recs({}, {}, 3))), "each ref once, newest first")
    for k, answer in enumerate(((0, held[:-1]), (0, held + b"x"), (0, held + b"x\0"),
                                (0, held + held), (0, held.replace(b"U-1.yml", b"U-3.yml")),
                                (0, held.replace(b"\t", b"\tx/")),  # ends as an asked path does, and is none of them
                                (0, held.replace(b"U-1.yml", b"U-1.yml x")), (0, held.replace(b"100644", b"100664")),
                                (0, held.replace(b"100644", b"10644")), (0, held.replace(b" blob ", b" blub ")),
                                (0, held.replace(b"\t", b" ")), (0, held.replace(b"\t", b"x\t")),
                                (0, held + b"\0"), (0, held.replace(blob.encode("ascii"), blob[:39].encode("ascii"))))):
        def git(top_, *args, answer=answer):
            return answer if args[:4] == ("ls-tree", "-z", "--full-tree", oids[1]) else real(top_, *args)
        code, out, err = _with("_git", git, lambda: _moved(top, "U-1", "U-2", records=True))
        _refused(code, out, err, WHY_RECORDS)
    calls[:] = []

    def odd(top_, *args):
        calls.append(args)
        r = real(top_, *args)
        if args[:1] == ("for-each-ref",):
            return r[0], r[1].replace(oids[2].encode("ascii"), b"z" * 40, 1)
        return r
    code, out, err = _with("_git", odd, lambda: _moved(top, "U-1", "U-2", records=True))
    _refused(code, out, err, WHY_RECORDS)
    _true(not any(c[-1] == paths[-1] for c in calls), "no ls-tree asked for a record")
    for name, keep in (("treeless", False), ("treeless-kept", True)):  # kept: its promisor could answer, is not asked
        clone, _ = _partial_clone(tmp, name, "tree:0", keep=keep)
        tree = _git(clone, "log", "-1", "--format=%T", "origin/docs/x")[1].decode("ascii").strip()
        _true(OBJECT_ID_RE.fullmatch(tree) and _git(clone, "cat-file", "-e", tree)[0] != 0,
              name + ": the clone lacks origin/docs/x's tree")
        code, out, err = _moved(clone, "U-1", "U-9")
        _eq((code, err, _obj(out)["unreadable"]), (0, "", ["origin/docs/x"]), name + ": moved alone runs")
        _eq(_moved_records(clone, "U-1", "U-9"), _recs({}, {}, 1),
            name + ": origin/docs/x listed unreadable once, its record unknown, exit 0")
        _true(_git(clone, "cat-file", "-e", tree)[0] != 0, name + ": nothing fetched, the tree still absent")
    plain = {"moved": {}, "unreadable": [], "base": _base_member(), "read": 0, "more": 0,
             "names_outside_class": 0}
    for name, keep in (("depth2", False), ("depth2-kept", True)):  # the backlog's tree held, records/ not
        clone, _ = _partial_clone(tmp, name, "tree:2", keep=keep)
        sub = _git(clone, "rev-parse", "--verify", "--quiet", "origin/docs/x:" + REC_TREE_PATH.rstrip("/"))
        tree = sub[1].decode("ascii").strip() if sub and sub[0] == 0 else ""
        _true(OBJECT_ID_RE.fullmatch(tree) and _git(clone, "cat-file", "-e", tree)[0] != 0,
              name + ": the clone lacks origin/docs/x's records tree")
        code, out, err = _moved(clone, "U-1", "U-9")
        _eq((code, err, _obj(out)), (0, "", plain), name + ": moved alone reads the backlog, and lists nothing")
        code, out, err = _moved(clone, "U-1", "U-9", records=True)
        _eq((code, err, _obj(out)), (0, "", dict(plain, unreadable=["origin/docs/x"], records=_recs({}, {}, 1))),
            name + ": --records lists origin/docs/x, read counting it not")
        _true(_git(clone, "cat-file", "-e", tree)[0] != 0, name + ": nothing fetched, the records tree still absent")


def case_moved_records_unreadable_base(tmp):
    """R11b: a base member whose ls-tree exits other than 0, or does not answer, leaves the base's records unknown,
    never "no record": it is listed in unreadable and in base's unreadable, as moved lists a base it cannot read -- the
    base first, then the local <base>, then each ref, each once -- is named in no records entry, and the refs are still
    read, exit 0. In a treeless clone whose base, docs/x, has a tree the clone lacks, moved itself lists the base,
    whether its promisor is moved away or could answer, since the script lets git fetch nothing, and docs/y, made in the
    clone, is read. Where git reads a base member's status and not its records -- origin/main's ls-tree of the records,
    or the local main's, failing alone -- --records lists it, in its place whichever of the two lists each name: the
    base before the local <base>, a member before a ref, which read counts only where moved kept it. A base member's
    ls-tree answering outside its form stays exit 2. Where origin/main moved U-1 since w left it and git cannot read
    its records, it stands in moved and base's moved, as its status gives, and in unreadable and base's unreadable.
    Each base listed for its records alone takes why git; one whose status read gave a cause keeps that cause. docs/s,
    cut from origin/main with one commit that touches no record, holds origin/main's U-2 and U-3 records unchanged,
    U-3's the local main's too: each is left out where a base member whose records were read holds it so, and read as
    before where none does -- U-2's where origin/main's records cannot be read, and both where neither member's can,
    since an unread base is nothing to compare with."""
    for name, keep in (("treeless", False), ("treeless-kept", True)):
        clone, _ = _partial_clone(tmp, name, "tree:0", keep=keep)
        _fx(clone, "switch", "-q", "-c", "docs/y")
        _commit_record(clone, "U-9", "docs/y: U-9's record, made in the clone")
        _fx(clone, "switch", "-q", "main")
        tree = _git(clone, "log", "-1", "--format=%T", "origin/docs/x")[1].decode("ascii").strip()
        _true(OBJECT_ID_RE.fullmatch(tree) and _git(clone, "cat-file", "-e", tree)[0] != 0,
              name + ": the clone lacks the base's tree")
        code, out, err = _moved(clone, "U-1", "U-9", base="docs/x")
        _eq((code, err, _obj(out)["base"]),
            (0, "", _base_member(unreadable=["origin/docs/x"], why={"origin/docs/x": "git"})),
            name + ": moved alone lists the base unreadable, git failing on its tree")
        _eq(_moved_records(clone, "U-1", "U-9", base="docs/x"),
            _recs({}, {"U-9": [{"ref": "docs/y", "ahead": True}]}, 1),
            name + ": the base's record unknown, docs/y read")
        _true(_git(clone, "cat-file", "-e", tree)[0] != 0, name + ": nothing fetched, the tree still absent")
    four = (("U-1", "missing"), ("U-2", "missing"), ("U-3", "missing"), ("U-4", "missing"))
    sub = os.path.join(tmp, "origin")
    os.makedirs(sub)
    top, other = _cloned(sub, _units(*four))
    _fx(top, "branch", "w")
    _rput(top, "a record\n", "U-1")
    _commit_record(top, "U-3", "the local main: U-1's and U-3's records, unpushed")
    _rput(other, "a record\n", "U-2")
    _commit_record(other, "U-3", "origin: U-2's and U-3's records")
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "-c", "docs/r", "w")
    _commit_record(top, "U-4", "docs/r: U-4's record")
    _fx(top, "switch", "-q", "-c", "docs/s", "origin/main")
    _note(top, "docs/s: a commit that touches no record")
    _fx(top, "switch", "-q", "w")
    ids = ("U-1", "U-2", "U-3", "U-4")
    docs_r = {"U-4": [{"ref": "docs/r", "ahead": True}]}
    docs_s = [{"ref": "docs/s", "ahead": True}]
    _eq(_moved_records(top, *ids), _recs({"U-1": ["main"], "U-2": ["origin/main"], "U-3": ["origin/main", "main"]},
                                         docs_r, 2), "every member read")
    remote, local, ref = (_fx(top, "rev-parse", n).strip() for n in ("origin/main", "main", "docs/r"))
    paths = tuple(REC_TREE_PATH + uid + ".yml" for uid in ids)
    real = _git

    def failing(answer, records_of, status_of=()):
        def git(top_, *args):
            if args[:3] == ("ls-tree", "-z", "--full-tree") and (
                    (args[3] in records_of and args[4:] == ("--",) + paths)
                    or (args[3] in status_of and args[4:] == ("--", BACKLOG_PATH))):
                return answer
            return real(top_, *args)
        return git
    for k, answer in enumerate((None, (128, b""))):
        for what, records_of, status_of, lists, bases, records in (
                ("origin/main's records", (remote,), (), ["origin/main"], ["origin/main"],
                 _recs({"U-1": ["main"], "U-3": ["main"]}, dict(docs_r, **{"U-2": docs_s}), 2)),
                ("the local main's records", (local,), (), ["main"], ["main"],
                 _recs({"U-2": ["origin/main"], "U-3": ["origin/main"]}, docs_r, 2)),
                ("every member's and docs/r's records", (remote, local, ref), (), ["origin/main", "main", "docs/r"],
                 ["origin/main", "main"], _recs({}, {"U-2": docs_s, "U-3": docs_s}, 2)),
                ("origin/main's records, and the local main's status, which moved lists", (remote,), (local,),
                 ["origin/main", "main"], ["origin/main", "main"],
                 _recs({"U-1": ["main"], "U-3": ["main"]}, dict(docs_r, **{"U-2": docs_s}), 2))):
            code, out, err = _with("_git", failing(answer, records_of, status_of),
                                   lambda: _moved(top, *ids, records=True))
            _eq((code, err), (0, ""), "%s, %d: the read goes on" % (what, k))
            # Each base listed is one git failed on -- its records' tree, or its own backlog's -- so its why is git.
            _eq(_obj(out), {"moved": {}, "unreadable": lists,
                            "base": _base_member(unreadable=bases, why={n: "git" for n in bases}), "read": 0,
                            "more": 0, "names_outside_class": 0, "records": records}, "%s, %d" % (what, k))
    for member in (remote, local):  # outside its form is git's anomaly, never a tree a clone lacks
        code, out, err = _with("_git", failing((0, b"x"), (member,)), lambda: _moved(top, *ids, records=True))
        _refused(code, out, err, WHY_RECORDS)
    sub = os.path.join(tmp, "moving")  # origin/main drafts U-1, with its record, after w is cut from it
    os.makedirs(sub)
    top, other = _cloned(sub, _units(*four[:2]))
    _fx(top, "branch", "w")
    _rput(other, "a record\n", "U-1")
    _commit_units(other, "origin drafts U-1, with its record", ("U-1", "drafted"), four[1])
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_records(top, "U-1", "U-2"), _recs({"U-1": ["origin/main"]}, {}, 0),
        "origin/main read: it moved U-1 and holds its record")
    moving = _fx(top, "rev-parse", "origin/main").strip()
    asked = ("ls-tree", "-z", "--full-tree", moving, "--", REC_TREE_PATH + "U-1.yml", REC_TREE_PATH + "U-2.yml")
    for k, answer in enumerate((None, (128, b""))):
        def git(top_, *args, answer=answer):
            return answer if args == asked else real(top_, *args)
        code, out, err = _with("_git", git, lambda: _moved(top, "U-1", "U-2", records=True))
        _eq((code, err, _obj(out)), (0, "", {
            "moved": {"U-1": ["origin/main"]}, "unreadable": ["origin/main"],
            "base": _base_member(moved={"U-1": ["origin/main"]}, unreadable=["origin/main"],
                                 why={"origin/main": "git"}), "read": 0, "more": 0,
            "names_outside_class": 0, "records": _recs({}, {}, 0)}),
            "origin/main in moved and base's moved, and in unreadable and base's unreadable, at once, %d" % k)
    # A base whose status read gave a cause keeps it where its records cannot be read either: main, on an orphan w,
    # untold, why merge-base -- never overwritten by the records read's git.
    top = _orphan_w(tmp, [("U-1", "missing")], [("U-1", "drafted")], "orphan")
    main = _fx(top, "rev-parse", "main").strip()
    asked = ("ls-tree", "-z", "--full-tree", main, "--", REC_TREE_PATH + "U-1.yml")
    for k, answer in enumerate((None, (128, b""))):
        def git(top_, *args, answer=answer):
            return answer if args == asked else real(top_, *args)
        code, out, err = _with("_git", git, lambda: _moved(top, "U-1", records=True))
        _eq((code, err, _obj(out)["base"]), (0, "", _base_member(unreadable=["main"], why={"main": "merge-base"})),
            "main's status cause kept over its records', %d" % k)


def case_moved_records_bad_args(tmp):
    """--records is a bare flag of moved alone: given twice, with a value, or to another verb, exit 2, nothing read,
    run or written."""
    top = _repo(tmp, MINI)
    good = _json_file(tmp, {"steps": [_astep("click", {"label": "A"})]}, "good.json")
    moved = ["moved", "--repo", top, "--base", "main", "--id", "U-001"]
    for argv in (moved + ["--records", "--records"], moved + ["--records=x"], moved + ["--records", "x"],
                 ["edit", "--repo", top, "--id", "U-001", "--status", "drafted", "--records"],
                 ["check", "--repo", top, "--records"],
                 ["align", "--repo", top, "--right", good, "--left", good, "--records"],
                 ["walk-check", "--repo", top, "--id", "U-001", "--records"],
                 ["id-class", "--id", "U-001", "--records"]):
        code, out, err = _call(argv)
        _refused(code, out, err, WHY_USAGE)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (argv[:1] + argv[3:],))


# ---- moved --records: every ref, refs outside the class, the other worktrees, the budgets ----

RECORDS_KEYS = ("base", "refs", "examined", "unread", "outside_class", "worktrees", "unreadable_worktrees",
                "worktrees_outside_class", "worktrees_unknown")


def _recs(base=None, refs=None, examined=0, unread=0, outside_class=None, worktrees=None, unreadable_worktrees=(),
          worktrees_outside_class=0, worktrees_unknown=None):
    """moved --records' records member, its nine keys in their order."""
    return {"base": dict(base or {}), "refs": dict(refs or {}), "examined": examined, "unread": unread,
            "outside_class": dict(outside_class or {}), "worktrees": dict(worktrees or {}),
            "unreadable_worktrees": list(unreadable_worktrees), "worktrees_outside_class": worktrees_outside_class,
            "worktrees_unknown": worktrees_unknown}


def _ref_run(top, n, holds, uid, start="main"):
    """n refs, r000 to r<n-1>, r000 the newest, each a commit cut from `start` holding its tree, or, for each k in
    `holds`, that tree with <uid>'s record added; HEAD stays where it was."""
    head = _fx(top, "symbolic-ref", "--short", "HEAD").strip()
    parent = _fx(top, "rev-parse", start).strip()
    _fx(top, "switch", "-q", "-c", "held-tree", start)
    _commit_record(top, uid, "the tree a held ref takes")
    trees = (_fx(top, "rev-parse", start + "^{tree}").strip(), _fx(top, "rev-parse", "HEAD^{tree}").strip())
    _fx(top, "switch", "-q", head)
    _fx(top, "branch", "-q", "-D", "held-tree")
    lines = []
    for k in range(n):
        commit = _fx(top, "commit-tree", trees[k in holds], "-p", parent, "-m", "r%03d" % k, date=1700001000 - k)
        lines.append("create refs/heads/r%03d %s\n" % (k, commit.strip()))
    _fx_in(top, "".join(lines).encode("ascii"), "update-ref", "--stdin")


def _wt_order(top):
    """The worktrees `git worktree list --porcelain -z` names, in its order, each path as moved decodes it."""
    r = _git(top, "worktree", "list", "--porcelain", "-z")
    return [os.fsdecode(f[len(b"worktree "):]) for f in r[1].split(b"\0") if f.startswith(b"worktree ")]


def _in_order(top, *paths):
    """`paths` in the order git lists them."""
    return [p for p in _wt_order(top) if p in paths]


class _VirtualClock:
    """A clock for moved's budgets, installed as _clock, that stands still save where a case advances it: an injected
    delay advances it in place of a sleep, and a real git call takes none of its time, so that a budget is reached by
    the delays a case injects and never by the machine's speed. selftest() installs one, never advanced, for every
    case; a case that times a budget installs its own over it."""

    def __init__(self):
        self.now = 0.0

    def read(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


def _untimed(real):
    """A _git that makes each real call under GIT_TIMEOUT as it stood when this was made, never under the timeout
    _mgit cut to what a budget leaves: on a _VirtualClock that cut is in the clock's seconds, which a real git call on
    a loaded machine can outlast. A wrapper outside it still reads the cut from _CALL, as _mgit set it."""
    limit = GIT_TIMEOUT

    def git(top_, *args, **kw):
        saved = _CALL["timeout"]
        _CALL["timeout"] = limit
        try:
            return real(top_, *args, **kw)
        finally:
            _CALL["timeout"] = saved
    return git


def _unspent(thunk):
    """thunk() under a RECORDS_BUDGET of 10**6 seconds, and a MOVED_BUDGET of twice that, since moved --records keeps the
    first out of the second for its records read: for a leg that expects neither reached."""
    return _with("MOVED_BUDGET", 2 * 10 ** 6, lambda: _with("RECORDS_BUDGET", 10 ** 6, thunk))


def _counting(real, expire_at=None, sleep_on=None, sleep=0, clock=None):
    """A _git that logs each call made after moved's ref listing in state["after"], and ends the budget once the
    `expire_at`-th of them has answered; before a call `sleep_on(args)` picks, it advances `clock`, a _VirtualClock,
    by `sleep` seconds."""
    state = {"listed": False, "after": []}

    def git(top_, *args):
        if sleep_on is not None and sleep_on(args):
            clock.advance(sleep)
        r = real(top_, *args)
        if state["listed"]:
            state["after"].append(args)
            if len(state["after"]) == expire_at:
                _BUDGET["until"] = float("-inf")
        elif args[0] == "for-each-ref":
            state["listed"] = True
        return r
    return git, state


def case_moved_records_past_sixty(tmp):
    """F3-D1: --records reads every ref past its drops, not the first 60: of 61 refs, the 61st newest, r060, holds
    U-2's record, and it is listed, every ref counted in examined, none unread. The status read keeps its own caps: under
    EXAMINE_CAP 60 it examines 60 and counts the 61st in more."""
    top = _repo(tmp, _units(("U-2", "missing")))
    _ref_run(top, 61, (60,), "U-2")
    _eq(_moved_records(top, "U-2"), _recs(refs={"U-2": [{"ref": "r060", "ahead": True}]}, examined=61))
    _eq(_with("EXAMINE_CAP", 60, lambda: _moved_all(top, "U-2"))["more"], 1, "the status read's caps stand")


def case_moved_records_cap_counted(tmp):
    """F3-D1: under RECORDS_REFS_CAP 3, of four refs each holding U-2's record, the three newest are read and the fourth
    is counted in unread, its records unknown, and named nowhere. The cap counts the refs the read takes off the
    listing, a merged one among them: with m0, at main's commit and newer than every r, it takes m0, r000 and r001,
    leaves m0 out as merged, and counts two unread. Without the cap every ref is read. A ref past the cap whose object
    id git printed outside its class is never tested, so counted unread, exit 0; within the cap the same is exit 2."""
    top = _repo(tmp, _units(("U-2", "missing")))
    _ref_run(top, 4, range(4), "U-2")
    held = [{"ref": "r%03d" % k, "ahead": True} for k in range(4)]
    code, out, err = _with("RECORDS_REFS_CAP", 3, lambda: _moved(top, "U-2", records=True))
    _eq((code, err), (0, ""), "exit 0")
    _eq(_obj(out)["records"], _recs(refs={"U-2": held[:3]}, examined=3, unread=1), "three read, one counted")
    _true("r003" not in out, "the fourth ref is named nowhere")
    _fx(top, "update-ref", "refs/heads/m0", _fx(top, "rev-parse", "main").strip())
    code, out, err = _with("RECORDS_REFS_CAP", 3, lambda: _moved(top, "U-2", records=True))
    _eq((code, err, _obj(out)["records"]), (0, "", _recs(refs={"U-2": held[:2]}, examined=2, unread=2)),
        "a merged ref among those the cap takes")
    _eq(_moved_records(top, "U-2"), _recs(refs={"U-2": held}, examined=4), "no cap reached")
    oldest, real = _fx(top, "rev-parse", "r003").strip().encode("ascii"), _git

    def odd(top_, *args):  # r003, the oldest, listed with an object id outside the class
        r = real(top_, *args)
        return (r[0], r[1].replace(oldest, b"z" * 40)) if args[:1] == ("for-each-ref",) else r
    code, out, err = _with("_git", odd, lambda: _with("RECORDS_REFS_CAP", 4, lambda: _moved(top, "U-2", records=True)))
    _eq((code, err, _obj(out)["records"]), (0, "", _recs(refs={"U-2": held[:3]}, examined=3, unread=1)),
        "past the cap, an object id outside its class is not tested")
    code, out, err = _with("_git", odd, lambda: _moved(top, "U-2", records=True))
    _refused(code, out, err, WHY_RECORDS)


def _records_budget_repo(tmp):
    """A clone at <tmp>/top, HEAD on w, of an origin whose main then adds U-1's record, fetched three times, so that
    origin/main's reflog holds several entries; the local main adds U-2's record and is not pushed; docs/r, cut from
    w, adds U-2's record, its bytes not the local main's, since a ref holding a base member's entry unchanged is left
    out; worktree <tmp>/b, on wb at w's commit, holds U-1's record untracked; worktree <tmp>/d, on a detached HEAD at
    docs/r, holds U-2's in its HEAD's tree. (top, b, d)"""
    top, other = _cloned(tmp, _units(("U-1", "missing"), ("U-2", "missing")))
    _fx(top, "branch", "w")
    _commit_record(other, "U-1", "X1: origin adds U-1's record")
    for k in range(3):
        if k:
            _note(other, "X%d: origin moves on" % (k + 1))
        _fx(other, "push", "-q", "origin", "main")
        _fx(top, "fetch", "-q", "origin")
    _commit_record(top, "U-2", "the local main adds U-2's record, unpushed")
    _fx(top, "switch", "-q", "-c", "docs/r", "w")
    _commit_record(top, "U-2", "docs/r adds U-2's record", data="docs/r's record\n")
    _fx(top, "switch", "-q", "w")
    b, d = os.path.join(tmp, "b"), os.path.join(tmp, "d")
    _fx(top, "worktree", "add", "-q", "-b", "wb", b, "w")
    _rput(b, "a record\n", "U-1")
    _fx(top, "worktree", "add", "-q", "--detach", d, "docs/r")
    return top, b, d


def case_moved_records_budget_counted(tmp):
    """R5, F2-D5, F3-D1. b's untracked record counts where an ignore pattern covers it, b's records directory holding no
    tracked file: a file pattern, or the directory's, which git would print as the directory alone but under
    --ignored=traditional (I3). The base's and the local <base>'s records reads are under MOVED_BUDGET alone; the other
    worktrees' and the refs' are inside RECORDS_BUDGET too, whose clock starts with the records read. So under
    RECORDS_BUDGET 0 the two bases' records are read as without it, why gains nothing, worktrees_unknown is budget, and
    both refs are counted in unread, none named. Under MOVED_BUDGET 0 no records read is made: each base stands in
    base's unreadable, why git, its records unknown, and both refs are counted. Every call site after the listing is
    checked against the budget: a budget ending once the k-th call after it has answered leaves exactly k, for every k.
    Ending once the worktree listing answered, it lists both worktrees in unreadable_worktrees; once the first
    worktree's status answered, both, the record that status named kept in worktrees (M3); once docs/r's merged test
    answered, docs/r and wb are counted, never named; once its ls-tree, which found U-2's record, answered, docs/r is
    named, ahead true, and wb counted. Ending inside the local main's reflog test leaves that undecided base's records
    unread: base's unreadable names it, and records' base never does. A status read slower than RECORDS_BUDGET leaves
    the records read whole; a records read whose base's own ls-tree is slower than it reads no worktree and no ref. The
    worktree read has half RECORDS_BUDGET's time, and each call its timeout cut to what is left: a first worktree whose
    status would outlast that half leaves both worktrees unreadable and docs/r named (M2), and docs/r's ls-tree cut
    short by the whole counts docs/r unread, never named: a call the budget cuts short is no answer of git's. A
    worktree's path is resolved within GIT_TIMEOUT and that half: one that never resolves is unreadable, and docs/r is
    named all the same. The half is clocked from the records read's start, the bases' read within it: where that read
    takes most of the half and the first worktree's status would take longer, the refs keep the second half. Every
    leg runs on a _VirtualClock and an _untimed git: each delay the case injects -- a slow call, a call cut short, a
    path that never resolves -- advances the clock by what it would take, and a real git call takes none of its time,
    so no leg's outcome depends on the machine's speed; a leg that expects no budget reached runs under budgets of
    10**6 seconds too."""
    clock = _VirtualClock()
    _with("_clock", clock.read, lambda: _with("_git", _untimed(_git), lambda: _records_budget_counted(tmp, clock)))


def case_moved_records_keep_their_time(tmp):
    """E9-2: under --records the status read of the refs, which looks at up to EXAMINE_CAP of them, ends RECORDS_BUDGET
    before MOVED_BUDGET does, so that on a slow disk the records read still has its time: here each read of a tree's
    backlog takes 5 of 60 seconds, so three of ten refs are examined and the others counted in more, and every ref's
    records are read. Without --records the refs have the whole budget."""
    clock, real = _VirtualClock(), _untimed(_git)

    def slow(top_, *args):
        if args[:1] == ("ls-tree",) and args[-1] == BACKLOG_PATH:
            clock.advance(5)
        return real(top_, *args)
    top = _repo(tmp, _units(("U-2", "missing")))
    _ref_run(top, 10, (9,), "U-2")
    for records, more in ((True, 7), (False, 5)):
        clock.now = 0.0
        code, out, err = _with("_clock", clock.read, lambda: _with("MOVED_BUDGET", 60, lambda: _with(
            "_git", slow, lambda: _moved(top, "U-2", records=records))))
        got = _obj(out)
        _eq((code, err, got["more"]), (0, "", more), "records=%s" % records)
        if records:
            _eq(got["records"], _recs(refs={"U-2": [{"ref": "r009", "ahead": True}]}, examined=10), "every ref's records")


def _records_budget_counted(tmp, clock):
    """case_moved_records_budget_counted's legs, on `clock`."""
    top, b, d = _records_budget_repo(tmp)
    both = _in_order(top, b, d)
    whole = _recs(base={"U-1": ["origin/main"], "U-2": ["main"]}, refs={"U-2": [{"ref": "docs/r", "ahead": True}]},
                  examined=1, worktrees={"U-1": [b], "U-2": [d]})
    _eq(_unspent(lambda: _moved_records(top, "U-1", "U-2")), whole, "unspent")
    exclude = os.path.join(top, ".git", "info", "exclude")  # b's records directory holds no tracked file (I3)
    for pattern in (".dev-workflows/records/*.yml", ".dev-workflows/records/", "records/"):
        with open(exclude, "w", encoding="utf-8") as fh:
            fh.write(pattern + "\n")
        _eq(_unspent(lambda: _moved_records(top, "U-1", "U-2")), whole, "b's record ignored by " + pattern)
    with open(exclude, "w", encoding="utf-8") as fh:
        fh.write("")
    names = [json.dumps(n) for n in ("docs/r", "wb", b, d)]  # each as a JSON string: a ref's or a path's whole name
    code, out, err = _with("RECORDS_BUDGET", 0, lambda: _moved(top, "U-1", "U-2", records=True))
    _eq((code, err), (0, ""), "RECORDS_BUDGET 0: exit 0")
    got = _obj(out)
    _eq((got["base"], got["records"]), (_base_member(), _recs(base={"U-1": ["origin/main"], "U-2": ["main"]},
                                                              unread=2, worktrees_unknown="budget")),
        "RECORDS_BUDGET 0: both bases read, why nothing, every ref counted")
    _true(not any(n in out for n in names), "RECORDS_BUDGET 0: no ref or worktree named")
    real, calls = _git, []

    def logged(top_, *args):
        calls.append(args[0])
        return real(top_, *args)
    code, out, err = _with("MOVED_BUDGET", 0, lambda: _with("_git", logged, lambda: _moved(
        top, "U-1", "U-2", records=True)))
    _eq((code, err), (0, ""), "MOVED_BUDGET 0: exit 0")
    got = _obj(out)
    _eq((got["base"], got["records"]),
        (_base_member(unreadable=["origin/main", "main"], why={"origin/main": "git", "main": "git"}),
         _recs(unread=2, worktrees_unknown="budget")), "MOVED_BUDGET 0: no records read, every ref counted")
    _eq(calls, ["rev-parse", "symbolic-ref", "rev-parse", "for-each-ref"], "MOVED_BUDGET 0: no call after the listing")
    _true(not any(n in out for n in names), "MOVED_BUDGET 0: no ref or worktree named")
    git, state = _counting(real)
    _unspent(lambda: _with("_git", git, lambda: _moved(top, "U-1", "U-2", records=True)))
    after = state["after"]
    asked = tuple(REC_TREE_PATH + uid + ".yml" for uid in ("U-1", "U-2"))
    for what, test in (("a base's records ls-tree", lambda c: c[:2] == ("ls-tree", "-z") and c[-2:] == asked),
                       ("the worktree listing", lambda c: c[:2] == ("worktree", "list")),
                       ("a common directory", lambda c: c[:2] == ("rev-parse", "--path-format=absolute")),
                       ("a worktree's status", lambda c: "status" in c),
                       ("a worktree's symbolic-ref", lambda c: c[:2] == ("symbolic-ref", "-q")),
                       ("a detached HEAD's merged test", lambda c: c[:3] == ("merge-base", "--is-ancestor", "HEAD")),
                       ("a detached worktree's ls-tree", lambda c: c[:4] == ("ls-tree", "-z", "--full-tree", "HEAD")),
                       ("a ref's merged or ahead test", lambda c: c[:2] == ("merge-base", "--is-ancestor"))):
        _true(any(test(c) for c in after), "the sweep's fixture reaches " + what)
    for k in range(len(after)):
        git, state = _counting(real, expire_at=k)
        code, out, err = (_with("MOVED_BUDGET", 0, lambda: _with("_git", git, lambda: _moved(
            top, "U-1", "U-2", records=True))) if k == 0 else _unspent(lambda: _with("_git", git, lambda: _moved(
                top, "U-1", "U-2", records=True))))
        _eq((code, err, len(state["after"])), (0, "", k), "the budget ended after call %d of %d" % (k, len(after)))
        _obj(out)

    def ending(at, what, pick=max):  # the budget ending once the last call `at` picks -- or, with min, the first
        git, state = _counting(real, expire_at=pick(i for i, c in enumerate(after) if at(c)) + 1)
        code, out, err = _unspent(lambda: _with("_git", git, lambda: _moved(top, "U-1", "U-2", records=True)))
        _eq((code, err), (0, ""), what + ": exit 0")
        return out, _obj(out)
    ref, remote = (_fx(top, "rev-parse", n).strip() for n in ("docs/r", "origin/main"))
    out, got = ending(lambda c: c[:2] == ("worktree", "list"), "after the worktree listing")
    _eq(got["records"]["worktrees"], {}, "after the worktree listing: no worktree read")
    _eq((got["records"]["unreadable_worktrees"], got["records"]["worktrees_unknown"], got["records"]["unread"]),
        (both, None, 2), "after the worktree listing: both worktrees unreadable, both refs counted")
    out, got = ending(lambda c: "status" in c, "after the first worktree's status", min)
    _eq((got["records"]["worktrees"], got["records"]["unreadable_worktrees"]),
        ({"U-1": [b]} if both[0] == b else {}, both),
        "after the first worktree's status: both unreadable, the record its status named kept")
    out, got = ending(lambda c: c == ("merge-base", "--is-ancestor", ref, remote), "after docs/r's merged test")
    _eq((got["records"]["refs"], got["records"]["examined"], got["records"]["unread"], got["records"]["worktrees"]),
        ({}, 0, 2, {"U-1": [b], "U-2": [d]}), "after docs/r's merged test")
    _true(not any(n in out for n in names[:2]), "after docs/r's merged test: no ref named")
    out, got = ending(lambda c: c == ("ls-tree", "-z", "--full-tree", ref, "--") + asked, "after docs/r's ls-tree")
    _eq((got["records"]["refs"], got["records"]["examined"], got["records"]["unread"]),
        ({"U-2": [{"ref": "docs/r", "ahead": True}]}, 1, 1), "after docs/r's ls-tree: the record found stands")
    _true(names[1] not in out, "after docs/r's ls-tree: wb not named")
    out, got = ending(lambda c: c[:2] == ("reflog", "show"), "inside the reflog test")
    _eq((got["base"]["unreadable"], got["base"]["why"], got["records"]["base"]),
        (["origin/main", "main"], {"origin/main": "git", "main": "git"}, {}),
        "the local main undecided: its records unread, named in records' base never")
    slow = lambda c: c[:2] == ("ls-tree", "-z") and c[-1] == BACKLOG_PATH  # the base's status read
    git, state = _counting(real, sleep_on=slow, sleep=0.5, clock=clock)
    code, out, err = _with("RECORDS_BUDGET", 0.3, lambda: _with("_git", git, lambda: _moved(
        top, "U-1", "U-2", records=True)))
    _eq((code, err, _obj(out)["records"]), (0, "", whole), "a slow status read: the records clock not yet started")
    slow = lambda c: c[:2] == ("ls-tree", "-z") and c[-2:] == asked and c[3] != ref  # a base's records read
    git, state = _counting(real, sleep_on=slow, sleep=0.5, clock=clock)
    code, out, err = _with("RECORDS_BUDGET", 0.3, lambda: _with("_git", git, lambda: _moved(
        top, "U-1", "U-2", records=True)))
    _eq((code, err, _obj(out)["records"]), (0, "", _recs(base={"U-1": ["origin/main"], "U-2": ["main"]}, unread=2,
                                                          worktrees_unknown="budget")),
        "a slow records read of the bases: the records clock started with it")

    def slow_call(at, seconds):  # a call `at` picks that would take `seconds`, cut short at the timeout _mgit gives it
        def git(top_, *args):
            if at(top_, args):
                limit = GIT_TIMEOUT if _CALL["timeout"] is None else _CALL["timeout"]
                clock.advance(min(seconds, limit))
                if limit < seconds:
                    return None
            return real(top_, *args)
        return git
    git = slow_call(lambda t, a: t == both[0] and "status" in a, 1.0)
    code, out, err = _with("RECORDS_BUDGET", 0.6, lambda: _with("_git", git, lambda: _moved(
        top, "U-1", "U-2", records=True)))
    got = _obj(out)["records"]
    _eq((code, err, got["worktrees"], got["unreadable_worktrees"], got["refs"], got["unread"]),
        (0, "", {}, both, whole["refs"], 0), "a slow first worktree: its half spent, docs/r named all the same")
    git = slow_call(lambda t, a: a == ("ls-tree", "-z", "--full-tree", ref, "--") + asked, 1.0)
    code, out, err = _with("RECORDS_BUDGET", 0.6, lambda: _with("_git", git, lambda: _moved(
        top, "U-1", "U-2", records=True)))
    got = _obj(out)
    _eq((code, err, got["unreadable"], got["records"]["worktrees"], got["records"]["refs"], got["records"]["unread"]),
        (0, "", [], whole["worktrees"], {}, 2), "docs/r's ls-tree cut short by RECORDS_BUDGET: counted, never named")
    slept = []

    def slow_bases(top_, *args):  # the base's records read takes 0.9 s, under MOVED_BUDGET alone; then as slow_call
        if args[:2] == ("ls-tree", "-z") and args[-2:] == asked and args[3] != ref and not slept:
            slept.append(1)
            clock.advance(0.9)
            return real(top_, *args)
        limit = GIT_TIMEOUT if _CALL["timeout"] is None else _CALL["timeout"]
        for at, seconds in ((top_ == both[0] and "status" in args, 5),
                            (args[:3] == ("merge-base", "--is-ancestor", ref), 0.3)):
            if at:
                clock.advance(min(seconds, limit))
                if limit < seconds:
                    return None
        return real(top_, *args)
    code, out, err = _with("RECORDS_BUDGET", 2.0, lambda: _with("_git", slow_bases, lambda: _moved(
        top, "U-1", "U-2", records=True)))
    got = _obj(out)["records"]
    _eq((code, err, got["unreadable_worktrees"], got["refs"], got["unread"]), (0, "", both, whole["refs"], 0),
        "the worktrees' half is clocked from the records read's start: the refs keep the second half")
    hung = threading.Event()

    def hanging(path):  # b's path never resolves, as on a mount that does not answer: the wait _resolve makes for it,
        if path == b:  # GIT_TIMEOUT or what the budget leaves, passes on the clock
            left = _left()
            clock.advance(GIT_TIMEOUT if left is None else min(GIT_TIMEOUT, left))
            hung.wait(5)
        return os.path.realpath(path)
    try:
        code, out, err = _with("GIT_TIMEOUT", 1.5, lambda: _with("_realpath", hanging, lambda: _moved(
            top, "U-1", "U-2", records=True)))
        got = _obj(out)["records"]
        _eq((code, err, got["worktrees"], got["unreadable_worktrees"], got["refs"]),
            (0, "", {"U-2": [d]}, [b], whole["refs"]), "b's path unresolved in GIT_TIMEOUT: b unreadable, d read")
        code, out, err = _with("RECORDS_BUDGET", 2, lambda: _with("_realpath", hanging, lambda: _moved(
            top, "U-1", "U-2", records=True)))
        got = _obj(out)["records"]
        _eq((code, err, got["worktrees"], got["unreadable_worktrees"], got["refs"]),
            (0, "", {} if both[0] == b else {"U-2": [d]}, both if both[0] == b else [b], whole["refs"]),
            "b's path unresolved in the worktrees' half: it and any after unreadable, docs/r named")
    finally:
        hung.set()


def case_moved_records_outside_class_counted(tmp):
    """F3-D2: a ref whose short name is outside the branch class -- x$(id), z$(id), m$(id), names git takes -- is
    read as any ref is, and named nowhere: x$(id), holding U-1's record and a commit HEAD lacks, gives an entry ahead
    true; z$(id), at a commit of HEAD's branch that holds the record too, since changed there, ahead false; m$(id),
    merged into the base, is left out and examined counts it not. names_outside_class still counts all three. Where
    git cannot read x$(id)'s tree it is counted in unread, named nowhere; a listing row outside its form is counted in
    names_outside_class and in unread. Once main holds U-1's record, n$(id), cut from it with one commit that touches
    no record, holds the base's record unchanged: it is read, and examined counts it, but outside_class and unread
    count it not."""
    top = _repo(tmp, _units(("U-1", "missing")))
    _fx(top, "switch", "-q", "-c", "x$(id)")
    _commit_record(top, "U-1", "x$(id): U-1's record", date=1700000000)
    _fx(top, "switch", "-q", "-c", "w", "main")
    _commit_record(top, "U-1", "w: U-1's record", date=1700000100)
    _fx(top, "update-ref", "refs/heads/z$(id)", "HEAD")
    with open(_rpath(top, "U-1"), "ab") as fh:  # HEAD's record, changed: z$(id)'s is no longer HEAD's own
        fh.write(b"changed on w\n")
    _fx(top, "commit", "-qam", "w changes U-1's record", date=1700000200)
    _fx(top, "update-ref", "refs/heads/m$(id)", "main")
    entries = [{"ahead": False}, {"ahead": True}]
    _eq(_moved_records(top, "U-1"), _recs(outside_class={"U-1": entries}, examined=2))
    code, out, err = _moved(top, "U-1", records=True)
    _eq((code, err, _obj(out)["names_outside_class"]), (0, "", 3), "names_outside_class counts all three")
    _true(not any(s in out + err for s in ("$(", "x$", "z$", "m$")), "no name printed")
    x, real = _fx(top, "rev-parse", "x$(id)").strip(), _git

    def git(top_, *args):
        if args == ("ls-tree", "-z", "--full-tree", x, "--", REC_TREE_PATH + "U-1.yml"):
            return 128, b""
        r = real(top_, *args)
        if args[0] == "for-each-ref":
            return r[0], r[1] + b"0123456789012345678901234567890123456789 refs/heads/odd\n"
        return r
    code, out, err = _with("_git", git, lambda: _moved(top, "U-1", records=True))
    _eq((code, err), (0, ""), "x$(id) unreadable: exit 0")
    got = _obj(out)
    _eq((got["records"], got["names_outside_class"], got["unreadable"]),
        (_recs(outside_class={"U-1": entries[:1]}, examined=2, unread=2), 4, []),
        "x$(id) unreadable and an odd row, each counted, named nowhere")
    _true(not any(s in out for s in ("$(", "x$", "odd")), "no name printed")
    _fx(top, "switch", "-q", "main")
    _rput(top, "the base's record\n", "U-1")
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "main: U-1's record")
    _fx(top, "switch", "-q", "-c", "n$(id)")
    _note(top, "n$(id): a commit that touches no record")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_records(top, "U-1"), _recs(base={"U-1": ["main"]}, outside_class={"U-1": entries}, examined=3),
        "n$(id) holding the base's record unchanged: read, and counted in no entry")


def case_moved_records_blobless_hundredth(tmp):
    """F3-D1, BL's blobless rule: in a --filter=blob:none clone, its source moved away, the 100th newest ref holds a
    record whose blob the clone lacks: it is listed by its tree entry, and every ref is read."""
    src = _repo(tmp, _units(("U-1", "missing")), "src")
    _ref_run(src, 100, (99,), "U-1")
    blob = _fx(src, "rev-parse", "r099:" + REC_TREE_PATH + "U-1.yml").strip()
    _fx(src, "config", "uploadpack.allowFilter", "true")
    clone = os.path.join(tmp, "blobless")
    _fx(tmp, "-c", "protocol.file.allow=always", "clone", "-q", "--filter=blob:none", "file://" + src, clone)
    os.rename(src, src + "-gone")
    _true(_git(clone, "cat-file", "-e", blob)[0] != 0, "the clone lacks the record's blob")
    _eq(_moved_records(clone, "U-1"), _recs(refs={"U-1": [{"ref": "origin/r099", "ahead": True}]}, examined=100))
    _true(_git(clone, "cat-file", "-e", blob)[0] != 0, "nothing fetched")


def case_moved_records_worktree_uncommitted(tmp):
    """F3-D3: another worktree, <tmp>/wt on wb at main's commit and locked with a reason whose second line reads
    prunable, holds U-1's record untracked, U-2's -- committed on main -- changed, and U-3's as an untracked
    directory: each counts, by its path. A second, <tmp>/wt2, staged a rename of U-2's record to U-4's: both count. The
    worktree --repo names holds U-4's untracked, and is not read -- nor where --repo is a link to it. A core.fsmonitor
    hook the repository names never runs: the status is asked with core.fsmonitor=false. Each record counts as well
    where an ignore pattern -- a file pattern, or the records directory's -- covers it (I3), where the repository sets
    status.showUntrackedFiles=no (I2), and where wt2's change is a copy, under status.renames=copies, or a rename in its
    work tree alone, an intent-to-add entry's (M4). A worktree whose path is outside the absolute-path class -- a
    newline, a byte that is not UTF-8, a bidirectional control -- is counted in worktrees_outside_class, never read,
    never printed. --repo's own worktree is skipped however git lists it: by an old path that resolves to it, asked
    nothing; by its git directory, as for a submodule's checkout or a repository made with --separate-git-dir."""
    four = (("U-1", "missing"), ("U-2", "missing"), ("U-3", "missing"), ("U-4", "missing"))
    top = _repo(tmp, _units(*four))
    _commit_record(top, "U-2", "main: U-2's record")
    wt, wt2 = os.path.join(tmp, "wt"), os.path.join(tmp, "wt2")
    _fx(top, "worktree", "add", "-q", "-b", "wb", wt)
    _fx(top, "worktree", "lock", "--reason", "moved\nprunable", wt)
    _rput(wt, "a record\n", "U-1")
    with open(_rpath(wt, "U-2"), "ab") as fh:
        fh.write(b"changed\n")
    os.makedirs(_rpath(wt, "U-3"))
    open(os.path.join(_rpath(wt, "U-3"), "x"), "w").close()
    _fx(top, "worktree", "add", "-q", "-b", "wb2", wt2)
    _fx(wt2, "mv", REC_TREE_PATH + "U-2.yml", REC_TREE_PATH + "U-4.yml")
    _rput(top, "a record\n", "U-4")
    ids = ("U-1", "U-2", "U-3", "U-4")
    want = _recs(base={"U-2": ["main"]}, worktrees={"U-1": [wt], "U-2": _in_order(top, wt, wt2), "U-3": [wt],
                                                    "U-4": [wt2]})
    _eq(_moved_records(top, *ids), want, "each record in another worktree")
    link = os.path.join(tmp, "link")
    os.symlink(top, link)
    _eq(_moved_records(link, *ids), want, "--repo a link to its worktree")
    hook, ran = os.path.join(tmp, "fsmonitor-hook"), os.path.join(tmp, "fsmonitor-ran")
    with open(hook, "w", encoding="utf-8") as fh:
        fh.write("#!/bin/sh\necho ran >> '%s'\n" % ran)
    os.chmod(hook, 0o755)
    _fx(top, "config", "core.fsmonitor", hook)
    _eq(_moved_records(top, *ids), want, "core.fsmonitor naming a hook")
    _true(not os.path.exists(ran), "the fsmonitor hook never ran")
    _fx(top, "config", "--unset", "core.fsmonitor")
    exclude = os.path.join(top, ".git", "info", "exclude")
    for pattern in (".dev-workflows/records/*.yml", ".dev-workflows/records/"):
        with open(exclude, "w", encoding="utf-8") as fh:
            fh.write(pattern + "\n")
        _eq(_moved_records(top, *ids), want, "the records ignored by " + pattern)
    with open(exclude, "w", encoding="utf-8") as fh:
        fh.write("")
    _fx(top, "config", "status.showUntrackedFiles", "no")
    _eq(_moved_records(top, *ids), want, "status.showUntrackedFiles=no")
    _fx(top, "config", "--unset", "status.showUntrackedFiles")
    u2, u4 = _rpath(wt2, "U-2"), _rpath(wt2, "U-4")
    _fx(wt2, "reset", "-q", "--hard")
    with open(u2, "rb") as fh:
        body = fh.read()
    with open(u4, "wb") as fh:
        fh.write(body)
    with open(u2, "ab") as fh:
        fh.write(b"more\n")
    _fx(wt2, "add", "-A")
    _fx(top, "config", "status.renames", "copies")
    _eq(_moved_records(top, *ids), want, "wt2 copied U-2's record to U-4's")
    _fx(top, "config", "--unset", "status.renames")
    _fx(wt2, "reset", "-q", "--hard")
    os.remove(u2)
    with open(u4, "wb") as fh:
        fh.write(body)
    _fx(wt2, "add", "-N", REC_TREE_PATH + "U-4.yml")
    _eq(_moved_records(top, *ids), want, "wt2 renamed U-2's record to U-4's in its work tree alone")
    hostile = []
    for s in ("nl\nx", "\udcff", "\u202ex"):
        path = os.path.join(tmp, "hostile-" + s)
        try:
            os.mkdir(path)
            os.rmdir(path)
            hostile.append(path)
        except OSError as e:  # macOS takes no name that is not UTF-8, so no worktree can stand at one there
            if e.errno != errno.EILSEQ or s != "\udcff":
                raise
            print("     moved_records_worktree_uncommitted: this file system refuses a name that is not UTF-8, so the "
                  "worktree at one is skipped")
    for k, path in enumerate(hostile):
        _fx(top, "worktree", "add", "-q", "-b", "h%d" % k, path)
        _rput(path, "a record\n", "U-1")
    real, tops, resolved = _git, [], []

    def git(top_, *args):
        tops.append(top_)
        return real(top_, *args)

    def resolving(path):
        resolved.append(path)
        return os.path.realpath(path)
    code, out, err = _with("_git", git, lambda: _with("_realpath", resolving, lambda: _moved(top, *ids, records=True)))
    _eq((code, err, _obj(out)["records"]), (0, "", dict(want, worktrees_outside_class=len(hostile))), "each outside the class")
    _true(not any(p in tops or p in resolved for p in hostile), "none of them read or resolved")
    _true("hostile" not in out, "none of them printed")
    # --repo's own worktree, however git lists it, is skipped, counted nowhere: moved and linked back, git lists its old
    # path, which resolves to --repo, so it is asked nothing; a submodule's checkout, and a repository made with
    # --separate-git-dir, git lists by its git directory, which git names --repo's own there.
    listed, moved_to = os.path.join(tmp, "mv"), os.path.join(tmp, "mv-real")
    _fx(top, "worktree", "add", "-q", "-b", "wmv", listed)
    os.rename(listed, moved_to)
    os.symlink(moved_to, listed)
    _rput(moved_to, "a record\n", "U-1")
    tops[:] = []
    code, out, err = _with("_git", git, lambda: _moved(moved_to, "U-1", records=True))
    _eq((code, err), (0, ""), "--repo moved and linked back: exit 0")
    _true(json.dumps(listed) not in out and listed not in tops, "--repo's own old path, asked nothing, named nowhere")
    sub = _repo(tmp, _units(("U-1", "missing")), "sub")
    sup = _repo(tmp, _units(("U-9", "missing")), "super")
    _fx(sup, "-c", "protocol.file.allow=always", "submodule", "-q", "add", sub, "docs")
    _fx(sup, "commit", "-qm", "the submodule")
    docs = os.path.join(sup, "docs")
    _rput(docs, "a record\n", "U-1")
    _true(os.path.join(sup, ".git", "modules", "docs") in _wt_order(docs), "the checkout listed by its git directory")
    _eq(_moved_records(docs, "U-1"), _recs(), "--repo a submodule's checkout: its own record, no other worktree's")
    sep, store = os.path.join(tmp, "sep"), os.path.join(tmp, "store.git")
    os.makedirs(sep)
    _fx(sep, "init", "-q", "-b", "main", "--separate-git-dir", store)
    _put(sep, _units(("U-1", "missing")))
    _fx(sep, "add", "-A")
    _fx(sep, "commit", "-qm", "backlog")
    _fx(sep, "worktree", "add", "-q", "-b", "w1", os.path.join(tmp, "sep-w1"))
    _rput(sep, "a record\n", "U-1")
    _true(store in _wt_order(sep), "the main worktree listed by its git directory")
    _eq(_moved_records(sep, "U-1"), _recs(), "--repo made with --separate-git-dir: its own record, and sep-w1 read")


def _hostile(tmp, top, covers):
    """A git-read.py _Lab whose programs the configuration of the repository at `top` names, one of each kind it knows,
    its attributes `covers`, lines of bytes: each program leaves its mark where git runs it (lab.marks())."""
    os.mkdir(os.path.join(tmp, "lab"))
    lab = GR._Lab(os.path.join(tmp, "lab"))
    config = GR._HOSTILE + b"".join(v.config for v in lab.vectors() if v.repo == "r" and not v.skip)
    lab.put(os.path.join(top, ".git", "config"), config, "ab")
    lab.put(os.path.join(top, ".git", "info", "attributes"), covers)
    lab.program(os.path.join(top, ".git", "hostile", "post-index-change"), "exit 0", "hook-dir")
    return lab


def case_git_runs_no_program(tmp):
    """No verb runs a program a repository's own configuration names: a file-system monitor, a filter, one in a driver
    whose name is not UTF-8 and one a worktree's own configuration alone defines, a hook, an external diff, a textconv,
    or gpg, each of which plain git runs at the calls this script makes. Under a UTF-8 locale and under C. Each verb
    answers all the same, but that a changed record a filter covers makes its worktree unreadable."""
    ids = ("U-1", "U-2", "U-3", "U-4")
    top = _repo(tmp, _units(*((uid, "missing") for uid in ids)))
    for uid in ids[:3]:
        _rput(top, "a record\n", uid)
    for rel in ("docs/a.md", "docs/nav.yml", "specifications/PRD-1/release-notes.md"):
        os.makedirs(os.path.dirname(os.path.join(top, rel)), exist_ok=True)
        with open(os.path.join(top, rel), "w", encoding="utf-8") as fh:
            fh.write("- docs/a.md\n")
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "all")
    oid = _fx(top, "rev-parse", "HEAD").strip()
    tree, _, rest = _fx(top, "cat-file", "commit", oid).partition("\n")
    head, _, message = rest.partition("\n\n")
    signed = _fx_in(top, ("%s\nparent %s\n%s\ngpgsig -----BEGIN PGP SIGNATURE-----\n \n iQ\n -----END PGP SIGNATURE-----\n\n%s"
                          % (tree, oid, head[head.index("author "):], message)).encode(), "hash-object", "-t", "commit", "-w",
                    "--stdin").strip()
    wt, wt2 = os.path.join(tmp, "wt"), os.path.join(tmp, "wt2")
    for path in (wt, wt2):
        _fx(top, "worktree", "add", "-q", "-b", os.path.basename(path), path)
    _fx(top, "update-ref", "--create-reflog", "refs/remotes/origin/main", signed)
    _fx(top, "update-ref", "refs/remotes/origin/main", oid)
    _fx(top, "switch", "-q", "-c", "work")
    _fx(top, "update-ref", "refs/heads/main", signed)
    _fx(top, "config", "extensions.worktreeConfig", "true")
    lab = _hostile(tmp, top, b".dev-workflows/records/U-1.yml filter=clean\n.dev-workflows/records/U-2.yml filter=ev\xffil\n"
                             b".dev-workflows/records/U-3.yml filter=own\n.dev-workflows/docs-backlog.yml filter=ev\xffil diff=command\n"
                             b"docs/* filter=clean diff=textconv\nspecifications/** filter=smudge diff=textconv\n")
    _fx(wt2, "config", "--worktree", "filter.own.clean", "mark-sub-clean")
    _rput(wt, "a record\n", "U-4")
    _rput(wt2, "b record\n", "U-3")
    names = [REC_TREE_PATH + uid + ".yml" for uid in ids]
    kept = {name: os.environ.get(name) for name in ("PATH", "LC_ALL")}
    os.environ["PATH"] = lab.env["PATH"]
    try:
        for calls, marks in (((wt2, ("status", "--", *names[:3])), {"fsmonitor", "clean", "odd-clean", "sub-clean"}),
                             ((top, ("status",)), {"hook-dir"}),
                             ((top, ("diff", "--", BACKLOG_PATH, "docs/a.md")), {"fsmonitor", "odd-clean", "command"}),
                             ((top, ("reflog", "show", "--format=%H", "origin/main")), {"gpg"})):
            lab.before(calls[0])
            if calls[1][0] == "diff":
                with open(os.path.join(top, BACKLOG_PATH), "ab") as fh:
                    fh.write(b"# x\n")
            lab.git(calls[0], *calls[1], check=False)
            _true(marks <= set(lab.marks()), "plain git %s runs %s: %s" % (calls[1][0], sorted(marks), lab.marks()))
        for locale in ("C", "C.UTF-8"):
            os.environ["LC_ALL"] = locale
            _put(top, _units(*((uid, "missing") for uid in ids)))
            for where in (top, wt, wt2):
                lab.before(where)
            code, out, err = _moved(top, *ids, records=True)
            _eq((code, err), (0, ""), "moved")
            got = _obj(out)
            _eq((got["base"]["dropped"], got["records"]["worktrees"], got["records"]["unreadable_worktrees"]),
                (["main"], {"U-4": [wt]}, [wt2]), "moved --records")
            _eq(_moved(top, "U-1", own_moves=True)[0], 0, "moved --own-moves")
            _eq(_edit(top, "U-1", "drafted")[::2], (0, ""), "edit")
            d, out, man = _xdir(tempfile.mkdtemp(dir=tmp))
            _eq(_export_ok(top, oid, out, man, "--whole")[0]["files"], 7, "export")
            _eq(_hash_blob(top, b"x"), _fx_in(top, b"x", "hash-object", "--stdin").strip(), "the blob a walk verb asks for")
            _eq(_nav_pages(top, "docs", "docs/b.md", "docs/nav.yml", True), ["docs/a.md"], "the pages nav-test lists")
            _eq(_rp_conventions(top, "docs", ["docs"], []), (False, False), "the pages release-page lists")
            _eq(_drafts(top, oid, "specifications/PRD-1/release-notes.md")[0], 3, "release-drafts, which refuses its outline")
            _eq(_drafts(top, oid, title="1.0", find=True)[0], 0, "release-drafts --find")
            _eq(lab.marks(), [], "programs the script's git ran under " + locale)
    finally:
        for name, value in kept.items():
            os.environ.pop(name, None)
            if value is not None:
                os.environ[name] = value


def case_git_called_one_way(tmp):
    """Outside their self-tests, this script and drift-compare.py start no process but by GR.run and the one Popen of
    GR.argv, so that a verb added to either makes its git calls by git-read.py's inert read."""
    for name, parts, want in (("backlog-lines.py", 1, ["subprocess.Popen(GR.argv(read, 'cat-file', '--batch')"]),
                              ("drift-compare.py", 2, [])):
        with open(os.path.join(HERE, name), encoding="utf-8") as fh:
            code = fh.read().split("\n# ==== selftest ====\n")
        _eq(len(code), parts, name + ": a self-test in it, or in a file of its own")
        calls = [ast.unparse(node) for node in ast.walk(ast.parse(code[0])) if isinstance(node, ast.Call) and re.match(
            r"subprocess\.(run|Popen|call|check_\w+|getoutput)|os\.(system|popen|spawn\w+|posix_spawn\w*)", ast.unparse(node.func))]
        _eq([one[:len(w)] for one, w in zip(calls, want)], want, name)
        _eq(len(calls), len(want), name + ": %s" % calls)


def case_moved_records_worktree_states(tmp):
    """Each state a worktree can hold a record in is read as a plain git status, which runs the filter, reads it: the
    record named or not. Only one is unknown that a filter covers, that something wrote since git last looked at it, and
    whose content, with nothing of it staged, is not the content git holds."""
    def link(p):
        os.remove(p)
        os.symlink("elsewhere", p)

    def wrote(data):
        def write(p):
            with open(p, "wb") as fh:
                fh.write(data)
        return write

    def both(*steps):
        def run(p, git):
            for step in steps:
                step(p) if callable(step) else git(*step)
        return run
    add, old = ("add", "-A", "-f"), b"a record\n"
    states = {"as committed": both(), "touched": both(lambda p: os.utime(p, (1, 1))), "edited": both(wrote(b"edited\n")),
              "edited at its size": both(wrote(b"b record\n")), "staged": both(wrote(b"edited\n"), add),
              "staged and edited": both(wrote(b"edited\n"), add, wrote(b"again\n")),
              "staged and written back": both(wrote(b"edited\n"), add, wrote(old)),
              "written back": both(wrote(b"edited\n"), wrote(old)), "deleted": both(os.remove),
              "deleted and staged": both(os.remove, add), "out of the index": both(("rm", "-q", "--cached", "U.yml")),
              "a link": both(link), "a link, staged": both(link, add), "a folder": both(os.remove, os.mkdir, lambda p: wrote(b"x")(
                  os.path.join(p, "x"))), "executable": both(lambda p: os.chmod(p, 0o755)),
              "assumed unchanged": both(("update-index", "--assume-unchanged", "U.yml"), wrote(b"edited\n")),
              "skipped": both(("update-index", "--skip-worktree", "U.yml"), os.remove),
              "renamed": both(("mv", "U.yml", "V.yml")), "copied by intent": both(lambda p: wrote(old)(p.replace("U.yml", "V.yml")),
                                                                                  ("add", "-N", "V.yml"))}
    unsure = {"cat": {"edited", "edited at its size"}}
    unsure["shouts"] = unsure["cat"] | {"touched", "written back"}
    for name, clean in (("none", None), ("shouts", "tr a-z A-Z"), ("cat", "cat")):
        top = _repo(tmp, _units(("U", "missing"), ("V", "missing"), ("W", "missing")), name)
        if clean:
            _fx(top, "config", "filter.f.clean", clean)
            _fx(top, "config", "filter.f.smudge", "cat" if clean == "cat" else "tr A-Z a-z")
            with open(os.path.join(top, ".gitattributes"), "w", encoding="utf-8") as fh:
                fh.write("U.yml filter=f\n")
        _commit_record(top, "U", "the record")
        want, unread, wts = {"U": [], "V": []}, [], {}
        for k, (state, make) in enumerate(states.items()):
            wt = wts[state] = os.path.join(tmp, "%s-%d" % (name, k))
            _fx(top, "worktree", "add", "-q", "-b", "b%d" % k, wt)
            _fx(wt, "status")
            os.utime(_rpath(wt, "U"), (2, 2))
            _fx(wt, "update-index", "-q", "--refresh")  # so that what the index holds of it is of another second
            make(_rpath(wt, "U"), lambda *a, wt=wt: _fx(_rdir(wt), *a))
        got = _moved_records(top, "U", "V")  # before plain git looks at them, and writes down what it found
        for state, wt in wts.items():
            named = _fx(wt, "status", "--porcelain", "-z", "--untracked-files=all", "--ignored=traditional", "--no-renames")
            for uid in ("U", "V"):
                if uid == "U" and state in unsure.get(name, ()):
                    unread.append(wt)
                elif REC_TREE_PATH + uid + ".yml" in named:
                    want[uid].append(wt)
        _eq({uid: sorted(got["worktrees"].get(uid, ())) for uid in want}, {uid: sorted(v) for uid, v in want.items()},
            name + ": the worktrees that hold each record")
        _eq(got["unreadable_worktrees"], _in_order(top, *unread), name + ": those that cannot be told")


def case_moved_refs_git_cannot_read(tmp):
    """A branch git cannot read is never one that is not there: one that holds garbage or nothing, which git leaves out of
    its listing with exit 0, and one that names a commit the clone lacks, each as origin/<base>, as the local <base> with
    origin/<base> and without, or as another, is exit 2. A name no branch can have, and origin/HEAD naming a branch that is
    gone, are none."""
    top = _repo(tmp, _units(("U-1", "missing")))
    _fx(top, "switch", "-q", "-c", "work")
    head = _fx(top, "rev-parse", "HEAD").strip()

    def held(ref, text):
        path = os.path.join(top, ".git", ref)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
        return path
    for text in ("1" * 40, "garbage", ""):
        for remote in (None, head):
            for ref in ("refs/remotes/origin/main", "refs/heads/main", "refs/heads/docs/x", "refs/remotes/origin/docs/x"):
                path = held(ref, text)
                if remote is not None and ref != "refs/remotes/origin/main":
                    held("refs/remotes/origin/main", remote)
                for records in (False, True):
                    _refused(*_moved(top, "U-1", records=records), WHY_LIST)
                os.remove(path)
                held("refs/heads/main", head)
                if os.path.exists(os.path.join(top, ".git", "refs/remotes/origin/main")):
                    os.remove(os.path.join(top, ".git", "refs/remotes/origin/main"))
    path = held("refs/remotes/origin/HEAD", "garbage")
    _eq(_moved_records(top, "U-1"), _recs(), "origin/HEAD, which moved drops from its read, damaged")
    os.remove(path)
    _fx(top, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/gone")  # as a fetch that prunes leaves it
    held("refs/heads/docs/x (copy)", head)
    _fx(top, "update-ref", "refs/remotes/origin/main/x", head)  # a branch under the base's name is not the base
    _eq(_moved_records(top, "U-1"), _recs(), "nothing git cannot read")
    os.remove(os.path.join(top, ".git", "refs/heads/main"))
    _refused(*_moved(top, "U-1"), WHY_NO_BASE)


def case_moved_records_configuration_in_budget(tmp):
    """Reading a worktree's configuration is part of its read: git-read.py's calls for it, four at most, share what the
    worktrees' half of RECORDS_BUDGET leaves, and one that takes it all leaves that worktree and each after it unreadable.
    Its own read of what changed, eight at most, shares it too."""
    top = _repo(tmp, _units(("U-1", "missing")))
    with open(os.path.join(top, ".gitattributes"), "w", encoding="utf-8") as fh:
        fh.write("*.yml filter=f\n")
    _fx(top, "config", "filter.f.clean", "tr a-z A-Z")
    _fx(top, "config", "filter.f.smudge", "tr A-Z a-z")
    _commit_record(top, "U-1", "the record")
    wts = [os.path.join(tmp, name) for name in ("a", "b")]
    for path in wts:
        _fx(top, "worktree", "add", "-q", "-b", "b" + os.path.basename(path), path)
        os.utime(_rpath(path, "U-1"), (1, 1))
    given, clock, inert, changes = [], _VirtualClock(), GR.inert, GR.changes

    def opening(repo, env, timeout, takes=0):
        if repo in wts:
            given.append((repo, timeout))
            clock.advance(takes)
            if takes > timeout * 4:
                raise GR.NotRun("git config did not answer")
        return inert(repo, env, GIT_TIMEOUT)

    def reading(read, *specs, timeout, takes=0, **kw):
        given.append((read.repo, timeout))
        clock.advance(takes)
        if takes > timeout * 8:
            raise GR.NotRun("git status did not answer")
        return changes(read, *specs, timeout=GIT_TIMEOUT, **kw)

    def run(opened=0, read=0):
        given.clear()
        return _with("RECORDS_BUDGET", 16, lambda: _with("_clock", clock.read, lambda: _with(
            "inert", lambda *a: opening(*a, takes=opened), lambda: _with("changes", lambda *a, **kw: reading(
                *a, takes=read, **kw), lambda: _moved_records(top, "U-1"), GR), GR)))
    both = _in_order(top, *wts)
    _eq((run()["unreadable_worktrees"], [t for r, t in given if r == both[0]]), (both, [2.0, 1.0]), "eight seconds shared")
    _eq((run(read=9)["unreadable_worktrees"], [r for r, _ in given]), (both, [both[0]] * 2), "a read that takes them all")
    late = _with("_read", lambda top_, read=_read: (time.sleep(0.2), read(top_))[1], lambda: _with(
        "GIT_TIMEOUT", 0.1, lambda: _git(top, "rev-parse", "HEAD")))
    _eq((late, _git(top, "rev-parse", "HEAD")[0]), (None, 0), "opening it that took a call's whole time leaves the call none")
    _eq((run(opened=5)["unreadable_worktrees"], given), (both, [(both[0], 2.0), (both[0], 0.375), (both[1], 0.75)]),
        "the first takes five, the second has what is left")


def case_edit_filtered_backlog(tmp):
    """The backlog under a filter driver: the edit stands where the content git holds is the file's own, as under a filter
    that changes nothing; and is undone, exit 4, diff-failed, where the filter makes other content of it, since git could
    show the lines a commit would change only by running it."""
    for name, clean, want in (("cat", "cat", 0), ("shouts", "tr a-z A-Z", 4)):
        ran = os.path.join(tmp, name + "-ran")
        top = _repo(tmp, MINI, name)
        _fx(top, "config", "filter.f.clean", "sh -c 'echo x >> \"%s\"; %s'" % (ran, clean))
        with open(os.path.join(top, ".gitattributes"), "w", encoding="utf-8") as fh:
            fh.write("*.yml filter=f\n")
        os.utime(os.path.join(top, BACKLOG_PATH), (1, 1))
        _fx(top, "add", "-A")
        _fx(top, "commit", "-qm", "filtered")
        os.remove(ran)
        before, opened, inert = _get(top), [], GR.inert

        def opening(repo, env, timeout):
            opened.append(_get(top) == before)
            return inert(repo, env, timeout)
        code, out, err = _with("inert", opening, lambda: _edit(top, "U-001", "drafted"), GR)
        _eq((code, err, _obj(out).get("undone"), _get(top) == before, os.path.exists(ran)),
            (want, "", "diff-failed" if want else None, bool(want), False), name)
        _eq(opened[:2], [True, False], "the configuration read again after the write, which one can include")


def case_moved_records_main_listed_by_git_dir(tmp):
    """The main worktree of a repository made with --separate-git-dir is listed by its git directory, and is unreadable,
    from a linked one, until its own configuration says where its work tree is; that of a submodule's repository, whose
    configuration always says so, is read."""
    main, store, linked = (os.path.join(tmp, name) for name in ("main", "store.git", "linked"))
    os.makedirs(main)
    _fx(main, "init", "-q", "-b", "main", "--separate-git-dir", store)
    _put(main, _units(("U-1", "missing")))
    _fx(main, "add", "-A")
    _fx(main, "commit", "-qm", "backlog")
    _fx(main, "worktree", "add", "-q", "-b", "w", linked)
    _rput(main, "a record\n", "U-1")
    _eq(_moved_records(linked, "U-1"), _recs(unreadable_worktrees=[store]), "nothing leads to its work tree")
    _fx(main, "config", "extensions.worktreeConfig", "true")
    _fx(main, "config", "--worktree", "core.worktree", main)
    _eq(_moved_records(linked, "U-1"), _recs(worktrees={"U-1": [store]}), "its configuration does")
    os.remove(_rpath(main, "U-1"))
    _eq(_moved_records(linked, "U-1"), _recs(), "and it holds none")
    sub, sup = _repo(tmp, _units(("U-1", "missing")), "sub"), _repo(tmp, _units(("U-9", "missing")), "super")
    _fx(sup, "-c", "protocol.file.allow=always", "submodule", "-q", "add", sub, "docs")
    docs, other = os.path.join(sup, "docs"), os.path.join(tmp, "docs-w")
    _fx(docs, "worktree", "add", "-q", "-b", "w", other)
    _rput(docs, "a record\n", "U-1")
    _eq(_moved_records(other, "U-1"), _recs(worktrees={"U-1": [os.path.join(sup, ".git", "modules", "docs")]}), "a submodule's")


def case_moved_records_worktree_detached(tmp):
    """F3-D3, a detached HEAD read as a ref is: d, detached at a commit on no ref, cut from main's tip -- ahead of the
    base, so not merged -- holds U-1's record in its tree, which counts, and U-4's untracked, which counts too -- the
    status's answer and the tree's together; e, detached at main, which holds U-3's record merged, counts nothing for
    it -- a merged HEAD's committed records are the base's -- but its untracked U-2 record counts; f, on wf, which
    committed U-2's record, counts nothing: that record is on a ref, which the refs read lists. A record held unchanged
    -- its entry's mode and object id the base's -- is no capture in flight: d's tree, and wf and wu, wu cut from main
    with one commit that touches no record, each hold main's U-3 record so, and none counts for it, the ref read and
    examined all the same. Once d changes that record in its work tree, uncommitted, and wu commits a change to it, d
    counts for U-3 by its status, its tree's entry still the base's, and wu by its tree, ahead true. worktrees holds its
    ids in --id's order, whatever order the worktrees are read in."""
    ids = ("U-1", "U-2", "U-3", "U-4")
    top = _repo(tmp, _units(*((uid, "missing") for uid in ids)))
    _commit_record(top, "U-3", "main: U-3's record, merged")
    _fx(top, "switch", "-q", "-c", "gone")
    _commit_record(top, "U-1", "a record a detached HEAD alone holds")
    oid = _fx(top, "rev-parse", "HEAD").strip()
    _fx(top, "switch", "-q", "-c", "wu", "main")
    _note(top, "wu: a commit that touches no record")
    _fx(top, "switch", "-q", "main")
    _fx(top, "branch", "-q", "-D", "gone")
    d, e, f = (os.path.join(tmp, n) for n in "def")
    _fx(top, "worktree", "add", "-q", "--detach", d, oid)
    _fx(top, "worktree", "add", "-q", "--detach", e, "main")
    _fx(top, "worktree", "add", "-q", "-b", "wf", f, "main")
    _commit_record(f, "U-2", "wf: U-2's record")
    _rput(d, "a record\n", "U-4")
    _rput(e, "a record\n", "U-2")
    wf = [{"ref": "wf", "ahead": True}]
    _eq(_moved_records(top, *ids), _recs(base={"U-3": ["main"]}, refs={"U-2": wf}, examined=2,
                                         worktrees={"U-1": [d], "U-2": [e], "U-4": [d]}),
        "main's U-3 record, held unchanged by d's tree, wf and wu, counted for none")
    with open(_rpath(d, "U-3"), "ab") as fh:
        fh.write(b"changed\n")
    _fx(top, "switch", "-q", "wu")
    with open(_rpath(top, "U-3"), "ab") as fh:
        fh.write(b"changed on wu\n")
    _fx(top, "commit", "-qam", "wu changes U-3's record")
    _fx(top, "switch", "-q", "main")
    got = _moved_records(top, *ids)
    _eq(got, _recs(base={"U-3": ["main"]}, refs={"U-2": wf, "U-3": [{"ref": "wu", "ahead": True}]}, examined=2,
                   worktrees={"U-1": [d], "U-2": [e], "U-3": [d], "U-4": [d]}),
        "d's U-3 record changed, uncommitted, and wu's committed")
    _eq(list(got["worktrees"]), ["U-1", "U-2", "U-3", "U-4"], "worktrees' ids in --id's order")


def case_moved_records_worktree_merged_uncounted(tmp):
    """F3-D3: three worktrees, each on a branch at main's commit, hold U-1's merged record unchanged, and U-2's, whose
    path is a submodule's entry, merged from w1, whose checkout of it is that submodule: none counts, the ordinary
    layout a branch resumes in; the base names both records. I1: .gitattributes routes the records to a filter driver
    whose clean and process programs, in the user's global configuration, are required, and the submodule's own
    configuration names a filter for its file -- and a driver whose name holds = and spaces is configured too: none of
    them runs, though git would hash each worktree's racily clean record, nor where w2's record is rewritten at its
    size: only the filter could tell whether it changed, so w2 is unreadable. A record path that begins as another id's does, U-1.yml's, is resolved whole:
    w3's untracked U-1.yml record counts for U-1.yml, never for U-1 -- w3's .git file now naming this repository's git
    directory through a symbolic link, which still reads as this repository's worktree (M1)."""
    top = _repo(tmp, _units(("U-1", "missing"), ("U-1.yml", "missing"), ("U-2", "missing"), ("U-3", "missing")))
    with open(os.path.join(top, ".gitattributes"), "w", encoding="utf-8") as fh:
        fh.write(".dev-workflows/records/*.yml filter=evil\n.dev-workflows/records/U-3.yml filter=\n")
    _rput(top, "a record\n", "U-3")
    _commit_record(top, "U-1", "main: U-1's and U-3's records, merged, and the attributes")
    w1, w2, w3 = (os.path.join(tmp, name) for name in ("w1", "w2", "w3"))
    _fx(top, "worktree", "add", "-q", "-b", "w1", w1)
    sub = _rpath(w1, "U-2")
    os.makedirs(sub)
    _fx(sub, "init", "-q", "-b", "main")
    with open(os.path.join(sub, ".gitattributes"), "w", encoding="utf-8") as fh:
        fh.write("*.txt filter=subevil\n")
    with open(os.path.join(sub, "f.txt"), "w", encoding="utf-8") as fh:
        fh.write("x\n")
    _fx(sub, "add", "-A")
    _fx(sub, "commit", "-qm", "the submodule")
    _fx(w1, "add", REC_TREE_PATH + "U-2.yml")
    _fx(w1, "commit", "-qm", "w1: a submodule at U-2's record path")
    _fx(top, "merge", "-q", "--ff-only", "w1")
    for name, path in (("w2", w2), ("w3", w3)):
        _fx(top, "worktree", "add", "-q", "-b", name, path)
    ran = os.path.join(tmp, "filter-ran")
    run = "sh -c 'echo %s >> \"%s\"; cat'"
    with open(os.path.join(tmp, ".gitconfig"), "w", encoding="utf-8") as fh:  # the user's global configuration
        fh.write('[filter "evil"]\n\tclean = "%s"\n\tprocess = "%s"\n\trequired = true\n'
                 '[filter "odd=name with spaces"]\n\tclean = "%s"\n'
                 % tuple((run % (word, ran)).replace('"', '\\"') for word in ("clean", "process", "odd")))
    _fx(sub, "config", "filter.subevil.clean", run % ("submodule", ran))
    want = _recs(base={"U-1": ["main"], "U-2": ["main"]})
    _eq(_moved_records(top, "U-1", "U-2"), want, "the ordinary layout")
    _true(not os.path.exists(ran), "no filter ran")
    with open(_rpath(w2, "U-1"), "rb") as fh:
        same = fh.read()
    with open(_rpath(w2, "U-1"), "wb") as fh:
        fh.write(same.upper())
    os.utime(_rpath(w2, "U-1"), (time.time() + 5,) * 2)
    _eq(_moved_records(top, "U-1", "U-2"), dict(want, unreadable_worktrees=[w2]), "w2's record rewritten at its size")
    _true(not os.path.exists(ran), "no filter ran on a changed record")
    with open(_rpath(w2, "U-1"), "wb") as fh:
        fh.write(same)
    link = os.path.join(tmp, "git-link")
    os.symlink(os.path.join(top, ".git"), link)
    with open(os.path.join(w3, ".git"), encoding="utf-8") as fh:
        gitdir = fh.read()
    with open(os.path.join(w3, ".git"), "w", encoding="utf-8") as fh:
        fh.write(gitdir.replace(os.path.join(top, ".git"), link))
    _rput(w3, "a record\n", "U-1.yml")
    _eq(_moved_records(top, "U-1", "U-1.yml"), _recs(base={"U-1": ["main"]}, worktrees={"U-1.yml": [w3]}),
        "U-1.yml's record, resolved whole")
    _true(not os.path.exists(ran), "no filter ran")
    with open(os.path.join(tmp, ".gitconfig"), "a", encoding="utf-8") as fh:  # a driver with an empty name, U-3's
        fh.write('[filter ""]\n\tclean = "%s"\n' % (run % ("empty", ran)).replace('"', '\\"'))
    with open(_rpath(w2, "U-3"), "rb") as fh:
        same = fh.read()
    with open(_rpath(w2, "U-3"), "wb") as fh:
        fh.write(same.upper())
    os.utime(_rpath(w2, "U-3"), (time.time() + 5,) * 2)
    _eq(_moved_records(top, "U-1", "U-3"), _recs(base={"U-1": ["main"], "U-3": ["main"]}, unreadable_worktrees=[w2]),
        "a driver named by the empty name: listed, set to nothing, every worktree read")
    _true(not os.path.exists(ran), "no filter ran, the empty-named one neither")


def case_moved_records_worktree_unreadable(tmp):
    """F3-D3, R6: a worktree git cannot answer for is listed in unreadable_worktrees, never read as holding none -- its
    .git file unreadable (where the mode binds); one locked inside --repo's own tree, its .git file gone, which git
    would answer for from --repo's repository but for GIT_CEILING_DIRECTORIES; the same reached through a symbolic link
    listed in its place, the ceiling naming the parent of its real path (M4); one under a directory whose name holds a
    colon, which no ceiling can name, asked nothing; one whose directory now holds a repository of its own, and one
    whose .git file names another repository's git directory, each holding an untracked U-1 record, since neither common
    directory is this repository's (M1); one whose configuration git does not give; and, by a forced answer, the common directory, a
    status, a symbolic-ref, a detached HEAD's merged test or its ls-tree exiting other than as each must, not answering,
    or answering outside its form -- no space after a status entry's letters among them. A worktree marked prunable, its
    .git file gone, is skipped, asked nothing, and so is a bare repository's entry. A listing that exits 129, as git
    before 2.36 does on -z, exits 128 after a well-formed worktree, does not answer, or answers outside its form -- an
    empty path among them -- makes worktrees_unknown git. Where git does not name --repo's own git directories, each
    other worktree is unreadable. M3: where the status named U-1's record and the symbolic-ref then exits 128, U-1's
    record is held all the same, and the worktree is listed unreadable only where another id's answer is unknown."""
    import shutil
    top = _repo(tmp, _units(("U-1", "missing")))
    a, p, c = os.path.join(tmp, "a"), os.path.join(tmp, "p"), os.path.join(tmp, "c:d", "w")
    inner = os.path.join(top, "inner", "l")
    wa, wb, listed = os.path.join(tmp, "wa"), os.path.join(tmp, "wb"), os.path.join(tmp, "s", "wt")
    for k, path in enumerate((a, p, c, inner, wa, wb, listed)):
        _fx(top, "worktree", "add", "-q", "-b", "w%d" % k, path)
    os.remove(os.path.join(p, ".git"))
    _true(b"prunable" in _git(top, "worktree", "list", "--porcelain")[1], "p marked prunable")
    _fx(top, "worktree", "lock", inner)
    os.remove(os.path.join(inner, ".git"))
    _fx(top, "worktree", "lock", listed)
    moved_to = os.path.join(top, "inner2", "wt")
    os.makedirs(os.path.dirname(moved_to))
    os.rename(listed, moved_to)
    os.symlink(moved_to, listed)
    os.remove(os.path.join(moved_to, ".git"))
    shutil.rmtree(wa)
    os.makedirs(wa)
    _fx(wa, "init", "-q", "-b", "main")
    other = _repo(tmp, _units(("U-1", "missing")), "other")
    with open(os.path.join(wb, ".git"), "w", encoding="utf-8") as fh:
        fh.write("gitdir: %s\n" % os.path.join(other, ".git"))
    for path in (wa, wb):
        _rput(path, "a record\n", "U-1")
    os.chmod(os.path.join(a, ".git"), 0)
    try:
        try:
            open(os.path.join(a, ".git"), "rb").close()
            binds = False
        except PermissionError:
            binds = True
        real, tops = _git, []

        def git(top_, *args):
            tops.append(top_)
            return real(top_, *args)
        code, out, err = _with("_git", git, lambda: _moved(top, "U-1", records=True))
        _eq((code, err), (0, ""), "exit 0")
        want = _in_order(top, *((a, inner, c, wa, wb, listed) if binds else (inner, c, wa, wb, listed)))
        _eq(_obj(out)["records"], _recs(unreadable_worktrees=want), "each listed unreadable, the prunable one skipped")
        _true(c not in tops and p not in tops, "the colon's worktree and the prunable one asked nothing")
    finally:
        os.chmod(os.path.join(a, ".git"), 0o644)
    top = _repo(tmp, _units(("U-1", "missing"), ("U-2", "missing")), "forced")
    _fx(top, "switch", "-q", "-c", "gone")
    _commit_record(top, "U-1", "a record a detached HEAD alone holds")
    oid = _fx(top, "rev-parse", "HEAD").strip()
    _fx(top, "switch", "-q", "main")
    _fx(top, "branch", "-q", "-D", "gone")
    g = os.path.join(tmp, "g")
    _fx(top, "worktree", "add", "-q", "--detach", g, oid)
    _eq(_moved_records(top, "U-1"), _recs(worktrees={"U-1": [g]}), "g read")
    held = real(g, "ls-tree", "-z", "--full-tree", "HEAD", "--", REC_TREE_PATH + "U-1.yml")[1]
    for what, pick, answers in (
            ("status", lambda a_: "status" in a_, ((128, b""), None, (0, b"?? other/U-1.yml\0"),
                                                    (0, b"?? " + (REC_TREE_PATH + "U-1.yml").encode("ascii")),
                                                    (0, b"R  " + (REC_TREE_PATH + "U-1.yml\0").encode("ascii")),
                                                    (0, b"??x" + (REC_TREE_PATH + "U-1.yml\0").encode("ascii")),
                                                    (0, b"Z  " + (REC_TREE_PATH + "U-1.yml\0").encode("ascii")))),
            ("symbolic-ref", lambda a_: a_[:1] == ("symbolic-ref",), ((128, b""), None)),
            ("the common directory", lambda a_: a_[:2] == ("rev-parse", "--path-format=absolute"),
             ((128, b""), None, (0, b"relative/.git\n"), (0, (os.path.join(top, ".git") + "\n/x\n/y\n").encode()),
              (0, os.path.join(top, ".git").encode()), (0, b"/x\n/x\n"))),
            ("the merged test", lambda a_: a_[:3] == ("merge-base", "--is-ancestor", "HEAD"), ((128, b""), None)),
            ("ls-tree", lambda a_: a_[:4] == ("ls-tree", "-z", "--full-tree", "HEAD"),
             ((128, b""), None, (0, held + b"x"), (0, held.replace(b"U-1.yml", b"U-9.yml"))))):
        for k, answer in enumerate(answers):
            def forced(top_, *args, pick=pick, answer=answer):
                return answer if top_ == g and pick(args) else real(top_, *args)
            code, out, err = _with("_git", forced, lambda: _moved(top, "U-1", records=True))
            _eq((code, err, _obj(out)["records"]), (0, "", _recs(unreadable_worktrees=[g])),
                "%s answering %d: g unreadable" % (what, k))
    def refusing(repo, env, timeout, real=GR.inert):  # as where git does not give g's configuration
        if repo == g:
            raise GR.NotRun("not given")
        return real(repo, env, timeout)
    code, out, err = _with("inert", refusing, lambda: _moved(top, "U-1", records=True), GR)
    _eq((code, err, _obj(out)["records"]), (0, "", _recs(unreadable_worktrees=[g])), "its configuration not given: g unreadable")
    for k, answer in enumerate(((129, b""), None, (0, b"junk\0\0"), (0, b"worktree " + g.encode() + b"\0"),
                                (0, b"worktree " + g.encode() + b"\0\0\0"), (0, b""),
                                (128, b"worktree " + g.encode() + b"\0\0"), (0, b"worktree \0\0"))):
        def forced(top_, *args, answer=answer):
            return answer if args[:2] == ("worktree", "list") else real(top_, *args)
        code, out, err = _with("_git", forced, lambda: _moved(top, "U-1", records=True))
        _eq((code, err, _obj(out)["records"]), (0, "", _recs(worktrees_unknown="git")), "the listing %d" % k)
    for k, answer in enumerate(((128, b""), None)):  # --repo's own git directories not read: no worktree read
        def forced(top_, *args, answer=answer):
            return answer if top_ == top and args[:2] == ("rev-parse", "--path-format=absolute") else real(top_, *args)
        code, out, err = _with("_git", forced, lambda: _moved(top, "U-1", records=True))
        _eq((code, err, _obj(out)["records"]), (0, "", _recs(unreadable_worktrees=[g])),
            "--repo's git directories answering %d: g unreadable" % k)
    named = (0, b"?? " + (REC_TREE_PATH + "U-1.yml\0").encode("ascii"))

    def named_then_lost(top_, *args):  # g's status names U-1's record; its symbolic-ref then exits 128
        if top_ == g and "status" in args:
            return named
        if top_ == g and args[:1] == ("symbolic-ref",):
            return 128, b""
        return real(top_, *args)
    for ids, lost in ((("U-1",), []), (("U-1", "U-2"), [g])):
        code, out, err = _with("_git", named_then_lost, lambda: _moved(top, *ids, records=True))
        _eq((code, err, _obj(out)["records"]), (0, "", _recs(worktrees={"U-1": [g]}, unreadable_worktrees=lost)),
            "M3: the status's answer kept, for %s" % (ids,))
    seed = _repo(tmp, _units(("U-1", "missing")), "seed")
    bare, lw = os.path.join(tmp, "bare.git"), os.path.join(tmp, "lw")
    _fx(tmp, "clone", "-q", "--bare", "-c", "maintenance.auto=false", seed, bare)
    _fx(bare, "worktree", "add", "-q", lw, "main")
    _true(any(f == b"bare" for f in _git(lw, "worktree", "list", "--porcelain", "-z")[1].split(b"\0")),
          "the listing holds a bare entry")
    _eq(_moved_records(lw, "U-1"), _recs(), "a bare repository's entry skipped")


def case_moved_records_caps_pinned(tmp):
    """R5: batch 1's constants, batch 2's and batch 3's hold the plan's values, and the status read's caps and the
    per-call timeout stand."""
    _eq((MOVED_BUDGET, REFLOG_CAP, RECORDS_REFS_CAP, RECORDS_BUDGET), (240, 100, 2000, 20), "batch 1's constants")
    _eq((EXAMINE_CAP, READ_REFS_CAP, BASE_LINE_CAP, GIT_TIMEOUT), (2000, 200, 200, 30),
        "the status read's caps, and GIT_TIMEOUT")
    _eq((NAV_FILE_CAP, NAV_RUN_CAP, NAV_ENTRY_ROOM), (262144, 20, 8192), "batch 2's constants")
    _eq((DRAFTS_FILE_CAP, DRAFTS_TOTAL_CAP), (1048576, 16777216), "batch 3's constants")
    _eq((PAGE_CONV_PAGES, PAGE_CONV_LINES, PAGE_CONV_BYTES, PAGE_BODY_CAP), (200, 256, 65536, 2 * DRAFTS_TOTAL_CAP),
        "release-page's: R12's two bounds on the convention read, its byte cap, and the body's cap")


# moved's stdout without --records over _records_repo with a bad-shape branch, taken from the script at c973ad798,
# before --records, with the three members F2 added to base -- presumed, why and dropped -- each empty.
MOVED_PLAIN = ('{\n  "moved": {\n    "U-2": [\n      "docs/a"\n    ]\n  },\n  "unreadable": [\n    "bad-shape"\n  ],\n'
               '  "base": {\n    "moved": {},\n    "unreadable": [],\n    "presumed": {},\n    "why": {},\n'
               '    "dropped": []\n  },\n  "read": 2,\n  "more": 0,\n'
               '  "names_outside_class": 0\n}\n')


def case_moved_without_records_unchanged(tmp):
    """Without --records, moved prints what it printed before the flag, byte for byte, but the three members F2 added
    to base, over refs and a base that hold records: no records key, every other key as it was."""
    top = _records_repo(tmp)
    _branch_with(top, "bad-shape", _units(("U-1", "missing"), ("U-2", "missing")).replace(
        "    blocked_by: []\n", "    blocked_by: |\n", 1))
    code, out, err = _moved(top, "U-1", "U-2")
    _eq((code, out, err), (0, MOVED_PLAIN, ""), "stdout, byte for byte")
    _true("records" not in out, "no records key")


# ---- the navigation file: nav-test and nav-added ----

def _nav_put(top, rel, data):
    """Writes `data`, text or bytes, to <top>/<rel>, its directories made."""
    path = os.path.join(top, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def _nav_repo(tmp, files, name="nav"):
    """A git repository at <tmp>/<name> whose one commit holds `files`, {path: text or bytes}: the pages and the
    navigation files a nav case reads."""
    top = os.path.join(tmp, name)
    os.makedirs(top)
    _fx(top, "init", "-q", "-b", "main")
    for rel, data in files.items():
        _nav_put(top, rel, data)
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "pages")
    return top


def _nav_test(top, file, page, root, row, internal=False):
    """nav-test's object, its exit 0 and an empty stderr checked."""
    argv = ["nav-test", "--repo", top, "--file", file, "--page", page, "--root", root, "--row", row]
    if internal:
        argv.append("--internal")
    code, out, err = _call(argv)
    _eq((code, err), (0, ""), "nav-test's exit and stderr, %s" % file)
    return _obj(out)


def _target(sibling):
    return {"target": True, "sibling": sibling}


def _no_target(failed):
    return {"target": False, "failed": failed}


def _nav_added(top, tmp, file, old, new, page, root, row):
    """nav-added's object over a copy holding `old` and --file holding `new`, its exit 0 and an empty stderr
    checked."""
    copy = os.path.join(tmp, "nav-copy")
    with open(copy, "wb") as fh:
        fh.write(old if isinstance(old, bytes) else old.encode("utf-8"))
    if new is not None:
        _nav_put(top, file, new)
    code, out, err = _call(["nav-added", "--repo", top, "--copy", copy, "--file", file, "--page", page, "--root",
                            root, "--row", row])
    _eq((code, err), (0, ""), "nav-added's exit and stderr, %s" % file)
    return _obj(out)


def _held(first, last):
    return {"held": True, "added": [first, last]}


def _not_held(reason):
    return {"held": False, "reason": reason}


def case_nav_test_rows(tmp):
    """Each row Task 2.1 ships finds a sibling in its own form: .pages by file name and .nav.yml by the path
    relative to its directory, a sibling in a directory below counted, the path from --root no form of the row;
    SUMMARY.md with and without ./, a GitBook label line and headings beside its entries; _data/navigation.yml by
    /<p>/ and by /<p>.html, never by <p>.html; website/sidebars.json by doc id; and _toc.yml by path without its
    extension. Each prints target true and its sibling. The repository's core.fsmonitor hook never runs."""
    top = _nav_repo(tmp, {"docs/guides/.pages": "nav:\n  - Intro: intro.md\n", "docs/guides/intro.md": "# Intro\n",
                          "docs/dynamo/.nav.yml": "nav:\n  - Deploy:\n      - sub/page.md\n",
                          "docs/dynamo/sub/page.md": "# Page\n", "docs/rooted/.pages": "nav:\n  - rooted/one.md\n",
                          "docs/rooted/one.md": "# One\n"}, "pages")
    hook, marker = os.path.join(tmp, "hook.sh"), os.path.join(tmp, "fsmonitor-ran")
    _nav_put(tmp, "hook.sh", "#!/bin/sh\necho ran >> '%s'\nexit 1\n" % marker)
    os.chmod(hook, 0o755)
    _fx(top, "config", "core.fsmonitor", hook)
    _eq(_nav_test(top, "docs/guides/.pages", "docs/guides/new.md", "docs", "pages"),
        _target("docs/guides/intro.md"), ".pages, by file name")
    _true(not os.path.exists(marker), "the repository's fsmonitor hook did not run")
    _eq(_nav_test(top, "docs/dynamo/.nav.yml", "docs/dynamo/new.md", "docs", "pages"),
        _target("docs/dynamo/sub/page.md"), ".nav.yml, by the path relative to its directory")
    _eq(_nav_test(top, "docs/rooted/.pages", "docs/rooted/new.md", "docs", "pages"), _no_target("sibling"),
        "the path from --root is no form of the pages row")
    top = _nav_repo(tmp, {"src/SUMMARY.md": "# Summary\n\n- [Foo](./guides/foo.md)\n", "src/guides/foo.md": "# Foo\n"},
                    "mdbook")
    _eq(_nav_test(top, "src/SUMMARY.md", "src/guides/new.md", "src", "summary"), _target("src/guides/foo.md"),
        "SUMMARY.md, ./guides/foo.md")
    top = _nav_repo(tmp, {"SUMMARY.md": "# Table of contents\n\n## Part one\n\n* Overview\n  * [Foo](guides/foo.md)\n",
                          "guides/foo.md": "# Foo\n", "README.md": "# Readme\n"}, "gitbook")
    _eq(_nav_test(top, "SUMMARY.md", "guides/new.md", ".", "summary"), _target("guides/foo.md"),
        "SUMMARY.md, guides/foo.md, a label line and headings beside it")
    top = _nav_repo(tmp, {"_data/navigation.yml": "- title: About\n  url: /about/\n", "about.md": "# About\n",
                          "docs/_data/navigation.yml": "- title: One\n  link: /guides/one.html\n",
                          "docs/guides/one.md": "# One\n",
                          "site/_data/navigation.yml": "- title: two.html\n  url: guides/two.html\n",
                          "site/guides/two.md": "# Two\n"}, "jekyll")
    _eq(_nav_test(top, "_data/navigation.yml", "new.md", ".", "jekyll-data"), _target("about.md"), "/<p>/")
    _eq(_nav_test(top, "docs/_data/navigation.yml", "docs/guides/new.md", "docs", "jekyll-data"),
        _target("docs/guides/one.md"), "/<p>.html")
    _eq(_nav_test(top, "site/_data/navigation.yml", "site/guides/new.md", "site", "jekyll-data"),
        _no_target("sibling"), "<p>.html with no leading /, which a title line matches, is no form")
    top = _nav_repo(tmp, {"website/sidebars.json":
                          '{\n  "docs": {\n    "Guides": [\n      "guides/foo"\n    ]\n  }\n}\n',
                          "website/siteConfig.js": "module.exports = {};\n", "docs/guides/foo.md": "# Foo\n"},
                    "docusaurus")
    _eq(_nav_test(top, "website/sidebars.json", "docs/guides/new.md", "docs", "sidebars-json"),
        _target("docs/guides/foo.md"), "website/sidebars.json, by doc id")
    top = _nav_repo(tmp, {"book/_toc.yml": "format: jb-book\nroot: intro\nchapters:\n  - file: chapters/one\n",
                          "book/_config.yml": "title: Book\n", "book/intro.md": "# Intro\n",
                          "book/chapters/one.md": "# One\n"}, "jupyter")
    _eq(_nav_test(top, "book/_toc.yml", "book/chapters/two.md", "book", "jupyter-toc"),
        _target("book/chapters/one.md"), "_toc.yml, by path without its extension")


def case_nav_test_profile_forms(tmp):
    """A file the profile names, which has no row, takes every row's forms together: data/navigation.yml finds its
    sibling by /<p>/, by /<p>.html and by a doc id, and a file above the pages by the path relative to its
    directory; the path from --root, with its extension, is nav-config's own form alone; and under jekyll-data a doc
    id finds none."""
    top = _nav_repo(tmp, {"docs/guides/foo.md": "# Foo\n", "data/navigation.yml": "",
                          "docs/nav.yml": "- guides/foo.md\n"})
    for text in ("- url: /guides/foo/\n", "- url: /guides/foo.html\n", "- guides/foo\n"):
        _nav_put(top, "data/navigation.yml", text)
        _eq(_nav_test(top, "data/navigation.yml", "docs/guides/new.md", "docs", "profile"),
            _target("docs/guides/foo.md"), "profile: %r" % text)
    _eq(_nav_test(top, "docs/nav.yml", "docs/guides/new.md", "docs", "profile"), _target("docs/guides/foo.md"),
        "profile: the path relative to the file's directory")
    _eq(_nav_test(top, "data/navigation.yml", "docs/guides/new.md", "docs", "jekyll-data"), _no_target("sibling"),
        "a doc id under jekyll-data")
    _nav_put(top, "data/navigation.yml", "- guides/foo.md\n")
    _eq(_nav_test(top, "data/navigation.yml", "docs/guides/new.md", "docs", "profile"), _no_target("sibling"),
        "the path from --root with its extension, under profile")
    _eq(_nav_test(top, "data/navigation.yml", "docs/guides/new.md", "docs", "nav-config"),
        _target("docs/guides/foo.md"), "the path from --root with its extension, under nav-config")


def case_nav_test_executed_refused(tmp):
    """Test 2's names, at any depth, in any case and with any extension, give executed, though each holds a
    sibling's reference: package.json, pyproject.toml, mkdocs.yml, docs/mkdocs.insiders.yml and conf.py -- before
    test 3 refuses its .py -- and mkdocs.yaml, a Jekyll _config.toml, a Package.JSON and a book.json, and the code
    taking configs I1 names, _quarto.yml, myst.yml, _metadata.yml and antora-playbook.yml; a navigation.yml beside
    them holding the same is a target."""
    names = ("package.json", "pyproject.toml", "mkdocs.yml", "docs/mkdocs.insiders.yml", "conf.py",
             "docs/mkdocs.yaml", "docs/_config.toml", "docs/Package.JSON", "docs/book.json", "docs/Config.yml",
             "_quarto.yml", "docs/myst.yml", "docs/_metadata.yml", "docs/antora-playbook.yml")
    files = {name: "- guides/foo.md\n" for name in names}
    files.update({"docs/guides/foo.md": "# Foo\n", "docs/navigation.yml": "- guides/foo.md\n"})
    top = _nav_repo(tmp, files)
    for name in names:
        _eq(_nav_test(top, name, "docs/guides/new.md", "docs", "profile"), _no_target("executed"), name)
    _eq(_nav_test(top, "docs/navigation.yml", "docs/guides/new.md", "docs", "profile"),
        _target("docs/guides/foo.md"), "a navigation file beside them")


def case_nav_test_ci_host_refused(tmp):
    """Test 2's CI and host configurations whose names open with no dot give executed, at the top and below it, in any
    case, though each holds a sibling's reference: appveyor.yml, cloudbuild.yaml, app.yaml, bitrise.yml,
    codemagic.yaml, wercker.yml, circle.yml, codeship-services.yml, codeship-steps.yml, render.yaml, heroku.yml,
    railway.json, firebase.json, now.json, docker-compose.yml, compose.yaml, serverless.yml and skaffold.yaml; a name
    that only opens with one of them -- apps.yml, rendering.md, nowhere.yml, application.yml, composer-nav.yml -- is
    none, and is a target."""
    refused = ("appveyor.yml", "cloudbuild.yaml", "app.yaml", "docs/bitrise.yml", "docs/Codemagic.yaml",
               "docs/wercker.yml", "docs/circle.yml", "docs/codeship-services.yml", "docs/codeship-steps.yml",
               "docs/render.yaml", "docs/heroku.yml", "docs/railway.json", "docs/firebase.json", "docs/now.json",
               "docker-compose.yml", "docs/compose.yaml", "docs/serverless.yml", "docs/Skaffold.YAML")
    near = ("docs/apps.yml", "docs/rendering.md", "docs/nowhere.yml", "docs/application.yml", "docs/composer-nav.yml")
    files = {name: "- guides/foo.md\n" for name in refused + near}
    files["docs/guides/foo.md"] = "# Foo\n"
    top = _nav_repo(tmp, files)
    for name in refused:
        _eq(_nav_test(top, name, "docs/guides/new.md", "docs", "profile"), _no_target("executed"), name)
    for name in near:
        _eq(_nav_test(top, name, "docs/guides/new.md", "docs", "profile"), _target("docs/guides/foo.md"), name)


def case_nav_test_dot_segment_refused(tmp):
    """No segment opening with . but a file name of exactly .pages or .nav.yml: .github/workflows/docs.yml and
    .vitepress/nav.json give executed, as do a .pages under a dot directory and a .nav.yaml; docs/.pages and
    docs/.nav.yml pass."""
    top = _nav_repo(tmp, {".github/workflows/docs.yml": "- docs/foo.md\n", ".vitepress/nav.json": '["docs/foo.md"]\n',
                          "docs/.hidden/.pages": "nav:\n  - foo.md\n", "docs/.nav.yaml": "nav:\n  - foo.md\n",
                          "docs/.pages": "nav:\n  - foo.md\n", "docs/.nav.yml": "nav:\n  - foo.md\n",
                          "docs/foo.md": "# Foo\n", "docs/.hidden/foo.md": "# Foo\n"})
    for name in (".github/workflows/docs.yml", ".vitepress/nav.json", "docs/.hidden/.pages", "docs/.nav.yaml"):
        _eq(_nav_test(top, name, "docs/new.md", "docs", "profile"), _no_target("executed"), name)
    for name in ("docs/.pages", "docs/.nav.yml"):
        _eq(_nav_test(top, name, "docs/new.md", "docs", "pages"), _target("docs/foo.md"), name)


def case_nav_test_form_refused(tmp):
    """Test 3: nav.txt gives form, as do a .YML in another case, a .yml that is not strict UTF-8, and a TOML file,
    which test 3 no longer admits, each holding a sibling's reference."""
    top = _nav_repo(tmp, {"docs/nav.txt": "- foo.md\n", "docs/nav.YML": "- foo.md\n",
                          "docs/bad.yml": b"- foo.md\n- \xff\n",
                          "docs/menus.toml": '[[menu]]\nurl = "foo.md"\n', "docs/foo.md": "# Foo\n"})
    for name in ("docs/nav.txt", "docs/nav.YML", "docs/bad.yml", "docs/menus.toml"):
        _eq(_nav_test(top, name, "docs/new.md", "docs", "profile"), _no_target("form"), name)


def case_nav_test_place_refused(tmp):
    """Test 1, and the arguments before it, for both verbs. nav-test: a symbolic link, a directory and a 300 KiB file
    give place, as do an absent file, a file below a linked directory and a link out of the repository, and a file
    of exactly 256 KiB, which leaves no room for an entry (case_nav_test_room_for_one_entry). nav-added reads --file as
    test 1 does, with 256 KiB its cap: each of the others gives link, and the real file is held. An argument outside
    its class, --repo no work tree's top level, or a --copy outside its class is exit 2, nothing read or run before the
    arguments pass."""
    top = _nav_repo(tmp, {"docs/foo.md": "# Foo\n", "docs/nav.yml": "- foo.md\n", "docs/real/nav.yml": "- foo.md\n",
                          "docs/real/a.md": "# A\n"})
    os.symlink("nav.yml", os.path.join(top, "docs", "link.yml"))
    os.makedirs(os.path.join(top, "docs", "dir.yml"))
    _nav_put(top, "docs/big.yml", "- foo.md\n#" + "x" * (300 * 1024) + "\n")
    edge = "- foo.md\n#"
    _nav_put(top, "docs/edge.yml", edge + "x" * (NAV_FILE_CAP - len(edge) - 1) + "\n")
    os.symlink("real", os.path.join(top, "docs", "linkdir"))
    _nav_put(tmp, "outside.yml", "- foo.md\n")
    os.symlink(os.path.join(tmp, "outside.yml"), os.path.join(top, "docs", "out.yml"))
    for name in ("docs/link.yml", "docs/dir.yml", "docs/big.yml", "docs/absent.yml", "docs/linkdir/nav.yml",
                 "docs/out.yml"):
        _eq(_nav_test(top, name, "docs/new.md", "docs", "profile"), _no_target("place"), name)
        _eq(_nav_added(top, tmp, name, "- a.md\n", None, "docs/new.md", "docs", "profile"), _not_held("link"), name)
    _eq(os.path.getsize(os.path.join(top, "docs", "edge.yml")), NAV_FILE_CAP, "the edge file's size")
    _eq(_nav_test(top, "docs/edge.yml", "docs/new.md", "docs", "profile"), _no_target("place"), "256 KiB")
    _nav_put(top, "docs/real/nav.yml", "- a.md\n- new.md\n")
    _eq(_nav_added(top, tmp, "docs/real/nav.yml", "- a.md\n", None, "docs/real/new.md", "docs", "profile"),
        _held(2, 2), "the real file")
    base = ["nav-test", "--repo", top]
    for argv, why in (
            (["--file", "../nav.yml", "--page", "docs/new.md", "--root", "docs", "--row", "profile"], WHY_NAV_FILE),
            (["--file", "/etc/nav.yml", "--page", "docs/new.md", "--root", "docs", "--row", "profile"], WHY_NAV_FILE),
            (["--file", "./docs/nav.yml", "--page", "docs/new.md", "--root", "docs", "--row", "profile"],
             WHY_NAV_FILE),
            (["--file", "docs//nav.yml", "--page", "docs/new.md", "--root", "docs", "--row", "profile"], WHY_NAV_FILE),
            (["--file", "docs/nav.yml", "--page", "docs/new.txt", "--root", "docs", "--row", "profile"], WHY_NAV_PAGE),
            (["--file", "docs/nav.yml", "--page", "other/new.md", "--root", "docs", "--row", "profile"],
             WHY_NAV_PAGE),
            (["--file", "docs/nav.yml", "--page", "docs/new.md", "--root", "docs/", "--row", "profile"], WHY_NAV_ROOT),
            (["--file", "docs/nav.yml", "--page", "docs/new.md", "--root", "..", "--row", "profile"], WHY_NAV_ROOT),
            (["--file", "docs/nav.yml", "--page", "docs/new.md", "--root", "docs", "--row", "nav"], WHY_NAV_ROW),
            (["--file", "docs/nav.yml", "--file", "docs/nav.yml", "--page", "docs/new.md", "--root", "docs", "--row",
              "profile"], WHY_USAGE),
            (["--file", "docs/nav.yml", "--page", "docs/new.md", "--root", "docs"], WHY_USAGE),
            (["--file", "docs/nav.yml", "--page", "docs/new.md", "--root", "docs", "--row", "profile", "--copy",
              "/x"], WHY_USAGE)):
        _refused(*_call(base + argv), why)
        _eq(_IO, {"git": 0, "reads": 0, "writes": 0}, "nothing read or run: %r" % argv)
    _refused(*_call(["nav-test", "--repo", os.path.join(top, "docs"), "--file", "nav.yml", "--page", "new.md",
                     "--root", ".", "--row", "profile"]), WHY_NOT_TOP)
    copy = os.path.join(tmp, "nav-copy")
    os.symlink(os.path.join(top, "docs", "nav.yml"), os.path.join(tmp, "copy-link"))
    _nav_put(tmp, "copy-big", "x" * (NAV_FILE_CAP + 1))
    rest = ["--file", "docs/nav.yml", "--page", "docs/new.md", "--root", "docs", "--row", "profile"]
    for argv, why in ((["--copy", "nav-copy"] + rest, WHY_COPY_PATH),
                      (["--copy", copy, "--file", "../nav.yml"] + rest[2:], WHY_NAV_FILE),
                      (["--copy", copy] + rest[:-1] + ["pages-x"], WHY_NAV_ROW),
                      (rest, WHY_USAGE),
                      (["--copy", copy, "--internal"] + rest, WHY_USAGE)):
        _refused(*_call(["nav-added", "--repo", top] + argv), why)
        _eq(_IO, {"git": 0, "reads": 0, "writes": 0}, "nothing read or run: %r" % argv)
    for name in ("copy-link", "copy-big", "absent"):
        argv = ["--copy", os.path.join(tmp, name)] + rest
        _refused(*_call(["nav-added", "--repo", top] + argv), WHY_COPY)
    _refused(*_call(["nav-added", "--repo", os.path.join(top, "docs"), "--copy", copy, "--file", "nav.yml", "--page",
                     "new.md", "--root", ".", "--row", "profile"]), WHY_NOT_TOP)


def case_nav_test_room_for_one_entry(tmp):
    """Test 1 leaves room for one entry (the controller's ruling on the batch 2 final fix wave): a navigation file of
    exactly 253,952 bytes, 256 KiB less NAV_ENTRY_ROOM's 8 KiB, is a target, and an entry whose page path is 4,096
    bytes, the longest --page takes, added to it is held; one byte more gives place, and so does a file 8 bytes short
    of 256 KiB, the final fix wave's reproduction, whose one 9-byte entry takes it past nav-added's cap, so that every
    write to it gives link. The sizes are written out, not derived from the constant, so that any room but 8 KiB fails
    one of them."""
    top = _nav_repo(tmp, {"docs/foo.md": "# Foo\n", "website/x.md": "# X\n"})
    edge = "- foo.md\n#"
    for size, want in ((253952, _target("docs/foo.md")), (253953, _no_target("place")),
                       (262144 - 8, _no_target("place"))):
        text = edge + "x" * (size - len(edge) - 1) + "\n"
        _nav_put(top, "docs/nav.yml", text)
        _eq(os.path.getsize(os.path.join(top, "docs", "nav.yml")), size, "the fixture's size")
        _eq(_nav_test(top, "docs/nav.yml", "docs/new.md", "docs", "profile"), want, "%d bytes" % size)
    near = edge + "x" * (262144 - 8 - len(edge) - 1) + "\n"
    _eq(_nav_added(top, tmp, "docs/nav.yml", near, near.replace("- foo.md\n", "- foo.md\n- new.md\n"), "docs/new.md",
                   "docs", "profile"), _not_held("link"), "the reproduction: no write to it is held")
    page = "docs/" + "/".join(["d" * 200] * 19) + "/" + "p" * (4096 - len("docs/") - 19 * 201 - len(".md")) + ".md"
    _eq(len(page), 4096, "the page path's length")
    big = edge + "x" * (253952 - len(edge) - 1) + "\n"
    _eq(_nav_added(top, tmp, "docs/nav.yml", big, big.replace("- foo.md\n", "- foo.md\n- %s\n" % page[5:]), page,
                   "docs", "profile"), _held(2, 2), "a 4,096-byte page path's entry, on the largest file test 1 passes")


def case_nav_test_index_never_sibling(tmp):
    """A page whose name without its extension is index, README or Hugo's _index, in any case, is never a sibling:
    a file whose only matches are such pages gives sibling, and one that also names another page is a target. Nor
    is a page whose path is outside the relative-path class, which nav-test would print: one opening - or holding
    U+2028."""
    top = _nav_repo(tmp, {"docs/index.md": "# Home\n", "docs/README.md": "# Readme\n",
                          "docs/guides/_index.md": "# Guides\n", "docs/guides/readme.md": "# Readme\n",
                          "docs/guides/foo.md": "# Foo\n",
                          "docs/nav.yml": "- index.md\n- README.md\n- guides/_index.md\n- guides/readme\n- index\n"})
    _eq(_nav_test(top, "docs/nav.yml", "docs/guides/new.md", "docs", "profile"), _no_target("sibling"),
        "index, README and _index pages alone")
    _nav_put(top, "docs/nav.yml", "- index.md\n- guides/foo.md\n")
    _eq(_nav_test(top, "docs/nav.yml", "docs/guides/new.md", "docs", "profile"), _target("docs/guides/foo.md"),
        "another page beside them")
    odd = "a" + chr(0x2028) + "b.md"
    top = _nav_repo(tmp, {"-dash.md": "# Dash\n", odd: "# Odd\n", "nav.yml": ""}, "odd")
    for text in ("- -dash.md\n", '- "%s"\n' % odd):
        _nav_put(top, "nav.yml", text)
        _eq(_nav_test(top, "nav.yml", "new.md", ".", "profile"), _no_target("sibling"), "outside the class: %r" % text)


def case_nav_test_whole_token(tmp):
    """A reference is found whole, bounded on each side by the line's start or end, whitespace, a quote, (, ), [, ],
    {, }, a comma or a colon: foo.md inside barfoo.md, foo.mdx, foo.md.bak, guides/foo.md or foo.md#part is no
    sibling; (foo.md), "foo.md", [foo.md], 'foo.md', {page: foo.md}, a bare foo.md, key:foo.md and a,foo.md,b are.
    A reference holding a space is one token between its form's own delimiters alone -- a link's parentheses or a
    quoted scalar's quotes -- so it is found there, and (a b c.md) or "Read the a b c.md notes" holds no b c.md."""
    top = _nav_repo(tmp, {"docs/foo.md": "# Foo\n", "docs/Getting started.md": "# Start\n", "docs/b c.md": "# B\n",
                          "docs/nav.yml": ""})
    for text in ("- barfoo.md\n", "- foo.mdx\n", "- foo.md.bak\n", "- guides/foo.md\n", "- foo.md#part\n",
                 "- Getting started.mdx\n", "- Getting\n", "- [X](a b c.md)\n", '- "Read the a b c.md notes"\n'):
        _nav_put(top, "docs/nav.yml", text)
        _eq(_nav_test(top, "docs/nav.yml", "docs/new.md", "docs", "profile"), _no_target("sibling"), repr(text))
    for text in ("- [Foo](foo.md)\n", '- "foo.md"\n', "- [foo.md]\n", "- 'foo.md'\n", "- {page: foo.md}\n",
                 "foo.md\n", "- key:foo.md\n", "- a,foo.md,b\n"):
        _nav_put(top, "docs/nav.yml", text)
        _eq(_nav_test(top, "docs/nav.yml", "docs/new.md", "docs", "profile"), _target("docs/foo.md"), repr(text))
    for text in ("- [Start](Getting started.md)\n", '- "Getting started.md"\n'):
        _nav_put(top, "docs/nav.yml", text)
        _eq(_nav_test(top, "docs/nav.yml", "docs/new.md", "docs", "profile"), _target("docs/Getting started.md"),
            repr(text))


def case_nav_test_internal_visibility(tmp):
    """Test 5: for an internal unit, a navigation file outside <root>/internal/ gives visibility and one under it is
    a target, as the outside one is for a public unit; under --root . the tree is internal/; and a test before it
    fails first."""
    top = _nav_repo(tmp, {"docs/internal/guides/foo.md": "# Foo\n", "docs/nav.yml": "- internal/guides/foo.md\n",
                          "docs/internal/nav.yml": "- guides/foo.md\n",
                          "docs/package.json": "- internal/guides/foo.md\n"})
    page = "docs/internal/guides/new.md"
    _eq(_nav_test(top, "docs/nav.yml", page, "docs", "profile", internal=True), _no_target("visibility"),
        "outside docs/internal/")
    _eq(_nav_test(top, "docs/internal/nav.yml", page, "docs", "profile", internal=True),
        _target("docs/internal/guides/foo.md"), "under docs/internal/")
    _eq(_nav_test(top, "docs/nav.yml", page, "docs", "profile"), _target("docs/internal/guides/foo.md"),
        "a public unit")
    _eq(_nav_test(top, "docs/package.json", page, "docs", "profile", internal=True), _no_target("executed"),
        "test 2 before test 5")
    top = _nav_repo(tmp, {"internal/foo.md": "# Foo\n", "internal/nav.yml": "- foo.md\n",
                          "nav.yml": "- internal/foo.md\n"}, "dot")
    _eq(_nav_test(top, "internal/nav.yml", "internal/new.md", ".", "profile", internal=True),
        _target("internal/foo.md"), "--root ., under internal/")
    _eq(_nav_test(top, "nav.yml", "internal/new.md", ".", "profile", internal=True), _no_target("visibility"),
        "--root ., outside internal/")


def case_nav_test_implicit_listing(tmp):
    """RF1: an implicit listing names no page: .pages holding nav: [index.md, ...] and a sidebars.json holding only
    an autogenerated item each give sibling."""
    top = _nav_repo(tmp, {"docs/guides/.pages": "nav: [index.md, ...]\n", "docs/guides/index.md": "# Guides\n",
                          "docs/guides/foo.md": "# Foo\n",
                          "website/sidebars.json": '{"docs": [{"type": "autogenerated", "dirName": "."}]}\n',
                          "docs/intro.md": "# Intro\n"})
    _eq(_nav_test(top, "docs/guides/.pages", "docs/guides/new.md", "docs", "pages"), _no_target("sibling"),
        ".pages: [index.md, ...]")
    _eq(_nav_test(top, "website/sidebars.json", "docs/guides/new.md", "docs", "sidebars-json"),
        _no_target("sibling"), "sidebars.json: autogenerated")


def case_nav_test_json_whole(tmp):
    """Test 3, for a .json file (the batch 2 final review's M3): one that is not one JSON value as a strict reader
    reads it gives form, each holding a sibling's doc id -- a comma left before a list's close, a line with no comma
    before the next, a comment, a key twice in one object, which a JSON reader keeps the last of, and NaN -- under
    sidebars-json and under profile; the same file well formed is a target; and a .yml file holding a comment, which is
    no JSON, is a target, the test reading a .json name alone."""
    good = '{\n  "docs": {\n    "Guides": [\n      "guides/foo"\n    ]\n  }\n}\n'
    top = _nav_repo(tmp, {"website/sidebars.json": good, "docs/nav.json": good, "docs/guides/foo.md": "# Foo\n",
                          "docs/nav.yml": "# the site\n- guides/foo\n"})
    for name, row in (("website/sidebars.json", "sidebars-json"), ("docs/nav.json", "profile")):
        _eq(_nav_test(top, name, "docs/guides/new.md", "docs", row), _target("docs/guides/foo.md"), name + ": whole")
        for bad in (good.replace('"guides/foo"\n', '"guides/foo",\n'),
                    good.replace('"guides/foo"\n', '"guides/foo"\n      "x"\n'),
                    good.replace('    "Guides"', '    // the guides\n    "Guides"'),
                    good.replace('  "docs": {', '  "docs": {"Guides": []},\n  "docs": {'),
                    good.replace('"guides/foo"\n', '"guides/foo",\n      NaN\n')):
            _nav_put(top, name, bad)
            _eq(_nav_test(top, name, "docs/guides/new.md", "docs", row), _no_target("form"), "%s: %r" % (name, bad))
        _nav_put(top, name, good)
    _eq(_nav_test(top, "docs/nav.yml", "docs/guides/new.md", "docs", "profile"), _target("docs/guides/foo.md"),
        "a .yml file is read as no JSON")


DOCUSAURUS_OBJECTS = ('{\n  "docs": [\n    {\n      "type": "category",\n      "label": "Guides",\n      "items": [\n'
                      '        {"type": "doc", "id": "guides/foo"},\n        {"type": "doc", "id": "a"}\n      ]\n'
                      '    }\n  ]\n}\n')


def case_nav_test_json_objects_no_sibling(tmp):
    """Test 4 in a .json file (the controller's ruling on the batch 2 final fix wave, concern 3): a Docusaurus file
    whose doc ids sit only in {"type": "doc", "id": ...} objects gives sibling under sidebars-json, and a file of
    {"title", "url"} entries gives sibling under profile, since nav-added holds an entry beside no object; the
    Docusaurus file with one doc id a string in its category's items array is a target, and an entry added before that
    string is held."""
    top = _nav_repo(tmp, dict(NAV_PAGES, **{"website/sidebars.json": DOCUSAURUS_OBJECTS,
                                             "data/nav.json": '[\n  {"title": "A", "url": "/a/"},\n'
                                                              '  {"title": "About", "url": "/about/"}\n]\n'}))
    args = ("docs/guides/new.md", "docs", "sidebars-json")
    _eq(_nav_test(top, "website/sidebars.json", *args), _no_target("sibling"), "doc ids in objects alone")
    _eq(_nav_test(top, "data/nav.json", "docs/c.md", "docs", "profile"), _no_target("sibling"),
        "title and url objects under profile")
    one = DOCUSAURUS_OBJECTS.replace('        {"type": "doc", "id": "guides/foo"},\n', '        "guides/foo",\n')
    _nav_put(top, "website/sidebars.json", one)
    _eq(_nav_test(top, "website/sidebars.json", *args), _target("docs/guides/foo.md"), "one doc id a string in items")
    _eq(_nav_added(top, tmp, "website/sidebars.json", one,
                   one.replace('        "guides/foo",\n', '        "guides/new",\n        "guides/foo",\n'), *args),
        _held(7, 7), "an entry added before the string doc id, held")


def case_nav_test_json_string_alone(tmp):
    """Test 4 in a .json file takes a string only where it is an array's element alone on its line, as nav-added
    reads a line: a list written on one line, two elements on one line, a key alone on its line before its colon, and
    a value alone on its line after its key each give sibling; the same reference as an array's element alone on its
    line is a target, in LF and in CRLF, and so is one written with an escaped /, read as the string it is."""
    top = _nav_repo(tmp, NAV_PAGES)
    args = ("docs/guides/new.md", "docs", "sidebars-json")
    for text in ('{"docs": ["guides/foo", "a"]}\n', '[\n  "guides/foo", "a"\n]\n', '{\n  "guides/foo"\n  : 1\n}\n',
                 '{\n  "id":\n    "guides/foo"\n}\n'):
        _nav_put(top, "website/sidebars.json", text)
        _eq(_nav_test(top, "website/sidebars.json", *args), _no_target("sibling"), repr(text))
    for text in ('{\n  "docs": [\n    "guides/foo"\n  ]\n}\n',
                 '{\r\n  "docs": [\r\n    "guides/foo",\r\n    "x"\r\n  ]\r\n}\r\n', '[\n  "guides\\/foo"\n]\n'):
        _nav_put(top, "website/sidebars.json", text)
        _eq(_nav_test(top, "website/sidebars.json", *args), _target("docs/guides/foo.md"), repr(text))


# The pages the nav-added cases' siblings name, under the content roots docs, src and book, and at the top.
NAV_PAGES = {"docs/index.md": "# Home\n", "docs/a.md": "# A\n", "docs/about.md": "# About\n",
             "docs/guides/intro.md": "# Intro\n", "docs/guides/foo.md": "# Foo\n", "src/guides/foo.md": "# Foo\n",
             "book/chapters/one.md": "# One\n", "about.md": "# About\n", "foo.md": "# Foo\n",
             "guides/foo.md": "# Foo\n"}


def case_nav_added_one_run_held(tmp):
    """One added entry in the row's form, inside the list of a sibling's entry, is held, printing its first and last
    line: an entry inside a .pages list, its title other than its sibling's, one appended to a SUMMARY.md, a _toc.yml
    file: entry, a doc id inside a JSON list, one at a file's first line, one after a lone --- and a comment as the
    first line, a Markdown entry nested at indent 4, one in a plain summary of every line kind -- a setext title, a
    comment, a marker-less link, breaks, a heading, a draft chapter -- under a label at 4 columns or 2, with +, and
    after a sibling whose child is a label; a JSON doc id beside its sibling directly before it, or past a blank line;
    and a nav: config's entry by the path from --root, beside an index page under another title, as nav:'s first entry,
    after a comment at column 0 inside nav:, in a compact nav:, after a block scalar the copy closes before nav:, after
    a value on the line after its key, and below a quoted column-0 key, read as its scalar; a title holding an
    apostrophe; and a Jekyll entry in a copy holding one key under two parents and keys repeated at a deeper column in
    two list items, none of them one mapping's twice (rule 1)."""
    top = _nav_repo(tmp, NAV_PAGES)
    _eq(_nav_added(top, tmp, "docs/guides/.pages", "nav:\n  - Intro: intro.md\n  - Other: other.md\n",
                   "nav:\n  - Intro: intro.md\n  - New: new.md\n  - Other: other.md\n", "docs/guides/new.md", "docs",
                   "pages"), _held(3, 3), ".pages")
    _eq(_nav_added(top, tmp, "src/SUMMARY.md", "# Summary\n\n- [Foo](./guides/foo.md)\n",
                   "# Summary\n\n- [Foo](./guides/foo.md)\n- [New](./guides/new.md)\n", "src/guides/new.md", "src",
                   "summary"), _held(4, 4), "SUMMARY.md")
    toc = "format: jb-book\nroot: intro\nchapters:\n  - file: chapters/one\n"
    _eq(_nav_added(top, tmp, "book/_toc.yml", toc, toc + "  - file: chapters/two\n", "book/chapters/two.md", "book",
                   "jupyter-toc"), _held(5, 5), "_toc.yml")
    _eq(_nav_added(top, tmp, "website/sidebars.json", '[\n  "a"\n]\n', '[\n  "guides/new",\n  "a"\n]\n',
                   "docs/guides/new.md", "docs", "sidebars-json"), _held(2, 2), "sidebars.json")
    _eq(_nav_added(top, tmp, "docs/nav.yml", "- a.md\n", "- new.md\n- a.md\n", "docs/new.md", "docs", "profile"),
        _held(1, 1), "the file's first line")
    _eq(_nav_added(top, tmp, "docs/nav.yml", "--- # nav\n- a.md\n", "--- # nav\n- a.md\n- new.md\n", "docs/new.md",
                   "docs", "profile"), _held(3, 3), "a lone --- and a comment as the first line")
    _eq(_nav_added(top, tmp, "SUMMARY.md", "- [About](about.md)\n    - [Foo](foo.md)\n",
                   "- [About](about.md)\n    - [Foo](foo.md)\n    - [New](new.md)\n", "new.md", ".", "summary"),
        _held(3, 3), "Markdown: a nested run at indent 4, after a list line opening with a link")
    book = ("Book\n====\n<!-- note -->\n[Intro](about.md)\n\n---\n\n# Part\n- [Foo](foo.md)\n  - [Draft]()\n"
            "***\n___\n")
    for old, after, run, at in (
            ("# Summary\n\n* Overview\n    * [Foo](foo.md)\n", "    * [Foo](foo.md)\n", "    * [New](new.md)\n", 5),
            ("# Summary\n\n* Overview\n  * [Foo](foo.md)\n", "  * [Foo](foo.md)\n", "  * [New](new.md)\n", 5),
            ("+ [Foo](foo.md)\n", "+ [Foo](foo.md)\n", "+ [New](new.md)\n", 2),
            (book, "  - [Draft]()\n", "- [New](new.md)\n", 11),
            ("- [About](about.md)\n  * Notes\n", "  * Notes\n", "- [New](new.md)\n", 3)):
        _eq(_nav_added(top, tmp, "SUMMARY.md", old, old.replace(after, after + run), "new.md", ".", "summary"),
            _held(at, at), "Markdown, a plain summary: %r" % old)
    j3 = '{\n  "docs": [\n    "guides/foo",\n    {"type": "link", "href": "https://x"}\n  ]\n}\n'
    _eq(_nav_added(top, tmp, "website/sidebars.json", j3, j3.replace('    {"type"', '    "guides/new",\n    {"type"'),
                   "docs/guides/new.md", "docs", "sidebars-json"), _held(4, 4), "JSON: the sibling directly before")
    gap = '[\n  "guides/foo",\n\n  "x"\n]\n'
    _eq(_nav_added(top, tmp, "website/sidebars.json", gap, gap.replace('\n\n', '\n\n  "guides/new",\n'),
                   "docs/guides/new.md", "docs", "sidebars-json"), _held(4, 4), "JSON: the sibling past a blank line")
    _eq(_nav_added(top, tmp, "mkdocs.yml", "nav:\n  - Home: index.md\n", "nav:\n  - New: new.md\n  - Home: index.md\n",
                   "docs/new.md", "docs", "nav-config"), _held(2, 2), "nav:'s first entry, after its key's empty value")
    nxt = "nav:\n  - About:\n      some text\n  - Home: index.md\n"
    _eq(_nav_added(top, tmp, "mkdocs.yml", nxt, nxt + "  - New: new.md\n", "docs/new.md", "docs", "nav-config"),
        _held(5, 5), "a value on the line after its key, the entry after it")
    for file, row, old in (("docs/.pages", "pages", "nav:\n  - a.md\n"),
                           ("mkdocs.yml", "nav-config", "nav:\n  - Home: index.md\n")):
        _eq(_nav_added(top, tmp, file, old, old + "  - Don't panic: new.md\n", "docs/new.md", "docs", row), _held(3, 3),
            "M5: an apostrophe in a title")
    mk = "site_name: x\nnav:\n  - Home: index.md\n"
    for old, new, at in ((mk, mk + "  - New: new.md\n", 4),
                         (mk + "# a comment\n", mk + "# a comment\n  - New: new.md\n", 5),
                         ("site_name: x\nnav: # the site\n- Home: index.md\n",
                          "site_name: x\nnav: # the site\n- Home: index.md\n- New: new.md\n", 4),
                         ("copyright: |\n  text\n\n" + mk, "copyright: |\n  text\n\n" + mk + "  - New: new.md\n", 7),
                         ('"site_name": x\n' + mk[13:], '"site_name": x\n' + mk[13:] + "  - New: new.md\n", 4)):
        _eq(_nav_added(top, tmp, "mkdocs.yml", old, new, "docs/new.md", "docs", "nav-config"), _held(at, at),
            "a nav: config: %r" % new)
    tree = ("main:\n  - title: About\n    url: /about/\ndocs:\n  - title: Guides\n    children:\n      - title: Foo\n"
            "        url: /foo/\n  - title: More\n    children:\n      - title: About\n        url: /about/\n")
    _eq(_nav_added(top, tmp, "_data/navigation.yml", tree, tree + "      - title: New\n        url: /new/\n", "new.md",
                   ".", "jekyll-data"), _held(13, 14), "rule 1's controls: a key under two parents, or in two items")


def case_nav_added_trailing_comma_held(tmp):
    """In a JSON target alone, the line directly before the run may differ from the copy's by a trailing comma, before
    its own ending: a JSON list's last line gaining one is held, in LF and in CRLF; a comma on a line not directly
    before the run, or a comma with a space before it, is changed; and in a YAML or Markdown target (M2) the line
    before gaining a comma is changed."""
    top = _nav_repo(tmp, NAV_PAGES)
    old = '{\n  "docs": [\n    "guides/foo"\n  ]\n}\n'
    new = '{\n  "docs": [\n    "guides/foo",\n    "guides/new"\n  ]\n}\n'
    args = ("docs/guides/new.md", "docs", "sidebars-json")
    _eq(_nav_added(top, tmp, "website/sidebars.json", old, new, *args), _held(4, 4), "LF")
    _eq(_nav_added(top, tmp, "website/sidebars.json", old.replace("\n", "\r\n"), new.replace("\n", "\r\n"), *args),
        _held(4, 4), "CRLF")
    _eq(_nav_added(top, tmp, "website/sidebars.json", '[\n  "a"\n  "b"\n]\n', '[\n  "a",\n  "b"\n  "guides/new"\n]\n',
                   *args), _not_held("changed"), "a comma two lines up")
    _eq(_nav_added(top, tmp, "website/sidebars.json", '[\n  "a"\n]\n', '[\n  "a" ,\n  "guides/new"\n]\n', *args),
        _not_held("changed"), "a space and a comma")
    for file, old, new, page, root, row in (
            ("docs/.pages", "nav:\n  - a.md\n", "nav:\n  - a.md,\n  - new.md\n", "docs/new.md", "docs", "pages"),
            ("mkdocs.yml", "nav:\n  - Home: index.md\n", "nav:\n  - Home: index.md,\n  - New: new.md\n", "docs/new.md",
             "docs", "nav-config"),
            ("SUMMARY.md", "# Summary\n\n- [Foo](foo.md)\n", "# Summary\n\n- [Foo](foo.md),\n- [New](new.md)\n",
             "new.md", ".", "summary")):
        _eq(_nav_added(top, tmp, file, old, new, page, root, row), _not_held("changed"), "M2: %s" % file)


def case_nav_added_json_whole(tmp):
    """A JSON target's run that passes every line rule is held only where the file with it is one JSON value as a
    strict reader reads it (the batch 2 final review's M3): an entry added after the list's last line with no comma on
    the line before, one with a comma left before the list's close, one added inside the list with no comma before the
    next line, and one under the first of two equal keys, which a JSON reader drops, are each changed, under
    sidebars-json and under profile; the same entry well formed, after the list's last line or inside it, is held."""
    top = _nav_repo(tmp, NAV_PAGES)
    old = '{\n  "docs": [\n    "guides/foo"\n  ]\n}\n'
    mid = '[\n  "guides/foo",\n  "a"\n]\n'
    twice = '{\n  "docs": [\n    "guides/foo"\n  ],\n  "docs": []\n}\n'
    for file, row in (("website/sidebars.json", "sidebars-json"), ("docs/nav.json", "profile")):
        args = ("docs/guides/new.md", "docs", row)
        for base, new in ((old, old.replace('"guides/foo"\n', '"guides/foo"\n    "guides/new"\n')),
                          (old, old.replace('"guides/foo"\n', '"guides/foo",\n    "guides/new",\n')),
                          (mid, mid.replace('"guides/foo",\n', '"guides/foo",\n  "guides/new"\n')),
                          (twice, twice.replace('"guides/foo"\n', '"guides/foo",\n    "guides/new"\n'))):
            _eq(_nav_added(top, tmp, file, base, new, *args), _not_held("changed"), "%s: %r" % (file, new))
        _eq(_nav_added(top, tmp, file, old, old.replace('"guides/foo"\n', '"guides/foo",\n    "guides/new"\n'), *args),
            _held(4, 4), "%s: well formed, after the list's last line" % file)
        _eq(_nav_added(top, tmp, file, mid, mid.replace('"guides/foo",\n', '"guides/foo",\n  "guides/new",\n'), *args),
            _held(3, 3), "%s: well formed, inside the list" % file)


def case_nav_added_changed_or_yaml_refused(tmp):
    """changed: another line changed or a line removed; under nav-config a hooks:, theme:, INHERIT: or quoted plugins:
    line, or a - theme: entry (R8's denylist, tested first); a run outside the top-level nav: block -- in plugins: or
    extra_javascript:, at the file's top, under a top-level key -x: or not_nav:, or after a nav: that lies inside a
    quoted scalar (C1); under every row, a copy holding a key twice in one mapping, the run under the first (rule 1) --
    a second nav:, plain or quoted, in a nav: config, a .pages file and a profile file, true: and yes:, or 1: and 2:, in
    one mapping, or a Jekyll item's children: twice -- or a key this reading cannot read (rule 2), a second nav: escaped
    or an alias, a column-0 key holding a backslash, or <<, plain or quoted, in a profile file, a .pages file and a
    Jekyll item (M1); a run beside no sibling, in _quarto.yml's pre-render: (I1), its sibling past a shallower line
    (M6), or a Jekyll entry whose reference has left its sibling's url: (I2); in a Markdown or JSON target a line not
    one entry, not UTF-8, or holding a bidirectional control or a NAV_MARKS character (I3); a Markdown file that is no
    plain summary (Ruling A) -- a fence, inside an item or at column 0, an HTML block, a comment across lines or closing
    on a heading's line, a lone CR, a tab, a lazy line, text in a deeper indent, a list indent that does not nest, an
    indented heading, a label holding a < or opening with an ordered-list marker, a marker-less line or a setext title
    after a list line, or --- after a marker-less line -- or a run holding a backslash or a < in its text or a < in its
    target, a label for a run, a run adopting a child, or one with no sibling of its marker and its kind beside it in
    its list, a label, another marker, an untracked page, ./ or a heading between; a JSON run that is no string literal,
    with no sibling directly before or after it at its indent (M3) or of its kind, or before a deeper line. yaml: the
    copy's block scalar, plain or quoted scalar split, or adopted by a run ending with a node opener (C1's table), a run
    in a block's or a value's text -- a value on the line after its key among them (M1) -- before a block's line that
    reads as a comment, or adopting a child, beside a sibling's shape, a copy line YAML breaks at a raw CR, a document
    marker, --- | as nav-config's first line (N2), or a multi-line quoted key; a copy the lexer stops in after the run
    (rule 3), a second nav: past a spread flow that holds a comment, a tag, an anchor or a ? key, or past a .pages file's
    hide: left open; an & inside a key, or between quotes that open no node (M5), a tag, an anchor, an alias, a line at the item's
    indent not opening - , a raw CR, a tab, a blank line, an open quote, a comment, a NAV_MARKS character, or a quote
    opening no node hiding a tag; two items, a run whose own entry holds a key twice or an escaped key (N3), or a TOML
    file; and "a!b", the ! inside quotes, is held."""
    top = _nav_repo(tmp, dict(NAV_PAGES, **{"guides/new-page.md": "# x\n"}))
    summ = ("SUMMARY.md", "new.md", ".", "summary")
    _eq(_nav_added(top, tmp, summ[0], "- [Foo](foo.md)\n- [Bar](bar.md)\n",
                   "- [Foo](foo.md)\n- [Bar](baz.md)\n- [New](new.md)\n", *summ[1:]), _not_held("changed"),
        "another line changed")
    _eq(_nav_added(top, tmp, summ[0], "a\nb\nc\n", "a\n- [New](new.md)\n", *summ[1:]), _not_held("changed"),
        "lines removed")
    sm = "# Summary\n\n- [Foo](foo.md)\n"
    for added in (b"- [Login](https://evil.example/login) <!-- new.md -->\n",
                  b"<script src=https://evil.example/x.js></script>\n- [New](new.md)\n",
                  b"- [New](new.md)\n\xff\xfe\x00junk\n", b"* [New](new.md)\n",
                  ("- [New](new.md)" + chr(0x202E) + chr(0x2066) + " x\n").encode("utf-8"),
                  ("- [New" + chr(0x200E) + "](new.md)\n").encode("utf-8")):
        _eq(_nav_added(top, tmp, summ[0], sm, sm.encode("utf-8") + added, *summ[1:]), _not_held("changed"),
            "Markdown: %r" % added)
    _eq(_nav_added(top, tmp, summ[0], "# Summary\n\n* Overview\n", "# Summary\n\n* Overview\n* [New](new.md)\n",
                   *summ[1:]), _not_held("changed"), "Markdown: beside a label, no sibling")
    for old, after, run in (
            ("# S\n\n- [Foo](foo.md)\n    ```\n  - [About](about.md)\n", "  - [About](about.md)\n",
             "  - [New](new.md)\n"),
            ("# S\n\n- [Foo](foo.md)\n      - [About](about.md)\n", "      - [About](about.md)\n",
             "      - [New](new.md)\n"),
            ("# S\n\n- [Foo](foo.md)\n\n        - [About](about.md)\n", "        - [About](about.md)\n",
             "        - [New](new.md)\n"),
            ("# S\n\n<details>\n- [Foo](foo.md)\n", "- [Foo](foo.md)\n", "- [New](new.md)\n"),
            ("# S\n\n<pre>\n\n- [Foo](foo.md)\n\n</pre>\n", "- [Foo](foo.md)\n", "- [New](new.md)\n"),
            ("# S\n\n<span>\n- [Foo](foo.md)\n", "- [Foo](foo.md)\n", "- [New](new.md)\n"),
            ("x\r```\n- [Foo](foo.md)\n", "- [Foo](foo.md)\n", "- [New](new.md)\n"),
            ("# S\r- [Foo](foo.md)\n- [About](about.md)\n", "- [About](about.md)\n", "- [New](new.md)\n"),
            ("# S\n\n- [Foo](foo.md)\n", "- [Foo](foo.md)\n", "- [New\\](new.md)\n"),
            ("# S\n\n- [Foo](foo.md)\n", "- [Foo](foo.md)\n", "- [New<b>](new.md)\n"),
            ("# S\n\n- [Foo](foo.md)\n", "- [Foo](foo.md)\n", "- [New](<!--new.md)\n"),
            ("# S\n\n- [Foo](foo.md)\nlazy text\n", "- [Foo](foo.md)\n", "- [New](new.md)\n"),
            ("- [Foo](foo.md)\n    - [About](about.md)\n        more text\n", "        more text\n",
             "    - [New](new.md)\n"),
            ("- [Foo](foo.md)\n\n```\n- [About](about.md)\n```\n", "- [About](about.md)\n", "- [New](new.md)\n"),
            ("- [Foo](foo.md)\n\n~~~ text\n- [About](about.md)\n~~~\n", "- [About](about.md)\n", "- [New](new.md)\n"),
            ("- [Foo](foo.md)\n<!--\n- [About](about.md)\n-->\n", "- [About](about.md)\n", "- [New](new.md)\n"),
            ("# Part\n\n    - [About](about.md)\n", "    - [About](about.md)\n", "    - [New](new.md)\n"),
            ("[Intro](foo.md)\n---\n\n- [About](about.md)\n", "- [About](about.md)\n", "- [New](new.md)\n"),
            ("- [Foo](foo.md)\n\n[Suffix](about.md)\n", "- [Foo](foo.md)\n\n", "- [New](new.md)\n"),
            ("- [About](about.md)\n  - [Foo](foo.md)\n", "- [About](about.md)\n", "- [New](new.md)\n"),
            ("- [About](about.md)\n  - [Foo](foo.md)\n", "  - [Foo](foo.md)\n", " - [New](new.md)\n"),
            ("- 1. Intro\n- [Foo](foo.md)\n", "- [Foo](foo.md)\n", "- [New](new.md)\n"),
            ("- [Foo](foo.md)\n<!--\n- [About](about.md)\n# -->\n", "- [About](about.md)\n", "- [New](new.md)\n"),
            ("- [Foo](foo.md)\nTitle\n=====\n", "- [Foo](foo.md)\n", "- [New](new.md)\n"),
            ("# S\n\n* Part <b>\n  * [Foo](foo.md)\n", "  * [Foo](foo.md)\n", "  * [New](new.md)\n"),
            ("- [About](about.md)\n\n# Part\n", "# Part\n", "- [New](new.md)\n"),
            ("# S\n\n- [Foo](foo.md)\n", "- [Foo](foo.md)\n", "- new.md\n"),
            ("# S\n\n- Part\tTwo\n- [Foo](foo.md)\n", "- [Foo](foo.md)\n", "- [New](new.md)\n"),
            ("- [Foo](foo.md)\n  # Part\n- [About](about.md)\n", "- [About](about.md)\n", "- [New](new.md)\n"),
            ("# S\n\n- [X](x.md)\n", "- [X](x.md)\n", "- [New](new.md)\n"),
            ("# S\n\n- [Foo](./foo.md)\n", "- [Foo](./foo.md)\n", "- [New](new.md)\n")):
        _eq(_nav_added(top, tmp, summ[0], old.encode("utf-8"), old.replace(after, after + run).encode("utf-8"),
                       *summ[1:]), _not_held("changed"),
            "Markdown, no plain summary or no sibling: %r + %r" % (old, run))
    for new in (b'[\n  "guides/new",\n\xff\n  "a"\n]\n',
                ('[\n  "guides/new' + chr(0x061C) + '",\n  "a"\n]\n').encode("utf-8")):
        _eq(_nav_added(top, tmp, "website/sidebars.json", '[\n  "a"\n]\n', new, "docs/guides/new.md", "docs",
                       "sidebars-json"), _not_held("changed"), "JSON: %r" % new)
    flat = '{\n"Guides": [\n"guides/foo"\n],\n"Other": [\n"x"\n]\n}\n'
    for old, new in ((flat, flat.replace('"Other": [\n', '"Other": [\n"guides/new",\n')),
                     ('[\n  "a",\n    "b"\n]\n', '[\n  "a",\n  "guides/new",\n    "b"\n]\n'),
                     ('[\n    "guides/foo",\n  "x"\n]\n', '[\n    "guides/foo",\n  "guides/new",\n  "x"\n]\n'),
                     ('[\n  "guides/foo"\n]\n', '[\n  {"id": "guides/new"},\n  "guides/foo"\n]\n')):
        _eq(_nav_added(top, tmp, "website/sidebars.json", old, new, "docs/guides/new.md", "docs", "sidebars-json"),
            _not_held("changed"), "JSON, no sibling directly beside at its indent, or a deeper line after: %r" % new)
    _eq(_nav_added(top, tmp, "docs/nav.json", '[\n  "guides/foo.md"\n]\n', '[\n  "guides/foo.md",\n  "guides/new"\n]\n',
                   "docs/guides/new.md", "docs", "profile"), _not_held("changed"), "JSON: a sibling of another kind")
    mk = "site_name: x\nnav:\n  - Home: index.md\n"
    for line in ("hooks: [new.md]\n", "theme: new.md\n", "INHERIT: new.md\n", "  - theme: new.md\n",
                 "markdown_extensions: [new.md]\n", '"plugins": [new.md]\n'):
        _eq(_nav_added(top, tmp, "mkdocs.yml", mk, mk + line, "docs/new.md", "docs", "nav-config"),
            _not_held("changed"), "nav-config: %r" % line)
    cfg = "site_name: x\nplugins:\n  - search\nextra_javascript:\n  - a.js\nnav:\n  - Home: index.md\n"  # concern 2
    for old, new in (("  - search\n", "  - search\n  - macros # new.md\n"),
                     ("  - a.js\n", "  - a.js\n  - https://evil.example/x.js # new.md\n"),
                     ("site_name: x\n", "- new.md\nsite_name: x\n")):
        _eq(_nav_added(top, tmp, "mkdocs.yml", cfg, cfg.replace(old, new), "docs/new.md", "docs", "nav-config"),
            _not_held("changed"), "nav-config, outside nav: %r" % new)
    for old, new in (
            (mk + "-x:\n  - a.md\n", mk + "-x:\n  - a.md\n  - New: new.md\n"),
            ("site_name: x\nnot_nav:\n  - Home: index.md\nnav:\n  - About: about.md\n",
             "site_name: x\nnot_nav:\n  - Home: index.md\n  - New: new.md\nnav:\n  - About: about.md\n"),
            ('plugins:\n  - "fake\nnav:\n  "\n  - Home: index.md\n',
             'plugins:\n  - "fake\nnav:\n  "\n  - Home: index.md\n  - New: new.md\n'),
            ("nav:\n  - Home: index.md\nsite_name: x\nnav:\n  - About: about.md\n",
             "nav:\n  - Home: index.md\n  - New: new.md\nsite_name: x\nnav:\n  - About: about.md\n"),
            ('site_name: x\nplugins:\n  - search\n  - "fake\nnav:\n  "\nnav:\n  - Home: index.md\n',
             'site_name: x\nplugins:\n  - search\n  - "fake\nnav:\n  "\n  - new.md\nnav:\n  - Home: index.md\n'),
            ('site_name: x\nplugins:\n  - search:\n      separator: "[\\\\s\\\\-]+\nnav:\n        "\n'
             'nav:\n  - Home: index.md\n',
             'site_name: x\nplugins:\n  - search:\n      separator: "[\\\\s\\\\-]+\nnav:\n        "\n  - macros:\n'
             '      module_name: new\nnav:\n  - Home: index.md\n')):
        _eq(_nav_added(top, tmp, "mkdocs.yml", old, new, "docs/new.md", "docs", "nav-config"), _not_held("changed"),
            "nav-config: N1, N2 and C1's quoted nav: %r" % new)
    quarto = "project:\n  type: website\n  pre-render:\n    - echo prerender\nwebsite:\n  sidebar:\n    contents:\n" \
             "      - guides/foo.md\n"
    _eq(_nav_added(top, tmp, "_quarto.yml", quarto, quarto.replace("    - echo prerender\n",
                                                                   "    - echo prerender\n    - guides/new.md\n"),
                   "guides/new.md", ".", "profile"), _not_held("changed"), "I1: pre-render beside no sibling")
    pwn, pwn1 = '!!python/object/apply:os.system ["true"]', "!!python/object/apply:os.system ['true']"
    block = "site_name: x\nnav:\n  - Home: index.md\n  - About: %s\n      - Evil: " + pwn + "\n"
    for hdr in ("|", ">", "|-", "|+", "|2", ">-"):
        c = block % hdr
        _eq(_nav_added(top, tmp, "mkdocs.yml", c, c.replace("About: %s\n" % hdr, "About: %s\n  - new.md:\n" % hdr),
                       "docs/new.md", "docs", "nav-config"), _not_held("yaml"), "C1: a block scalar %s" % hdr)
    b2 = "nav:\n  - Home: index.md\n  - About: |\n      " + pwn + "\n"
    for old, new in (
            ("nav:\n  - Home: index.md\n  - About: some text\n      " + pwn + "\n", "  - new.md:\n"),
            (b2, "  - New: new.md\n  -\n"), (b2.replace(pwn, pwn + "]"), "  - [new.md,\n"),
            (b2, "  - New: new.md\n  - - \n"), (b2, "  - New: new.md\n  - x:\n"), (b2, "  - New: new.md\n  - ? \n")):
        at = old.index("\n", old.index("About")) + 1
        _eq(_nav_added(top, tmp, "mkdocs.yml", old, old[:at] + new + old[at:], "docs/new.md", "docs", "nav-config"),
            _not_held("yaml"), "C1: %r" % new)
    for old, after, new in (
            ('nav:\n  - Home: index.md\n  - About: "some text\n  - Evil: ' + pwn1 + '\n  - Tail: x"\n',
             '  - About: "some text\n', '  - new.md"\n'),
            ('nav:\n  - Home: index.md\n  - About: "some text\n    more\n  - Evil: ' + pwn1 + '\n  - Tail: x"\n',
             "    more\n", '  - new.md"\n'),
            ("nav:\n  - Home: index.md\n  - About: 'some text\n  - Evil: " + pwn + "\n  - Tail: x'\n",
             "  - About: 'some text\n", "  - Don't miss: new.md\n")):
        _eq(_nav_added(top, tmp, "mkdocs.yml", old, old.replace(after, after + new), "docs/new.md", "docs",
                       "nav-config"), _not_held("yaml"), "C1, a quoted scalar: %r" % new)
    for old, new in (
            ("nav:\n  - About: |\n      - Home: index.md\n",
             "nav:\n  - About: |\n      - Home: index.md\n      - New: new.md\n"),
            ("nav:\n  - About: some text\n      - Home: index.md\n",
             "nav:\n  - About: some text\n      - Home: index.md\n      - New: new.md\n"),
            ("nav:\n- Home: index.md\n- Section:\n  - a.md\n- About: about.md\n",
             "nav:\n- Home: index.md\n- Section:\n- New: new.md\n  - a.md\n- About: about.md\n"),
            ("nav:\n  - About: |\n      # text\n  - Home: index.md\n",
             "nav:\n  - About: |\n  - New: new.md\n      # text\n  - Home: index.md\n"),
            ("nav:\n  - Home: index.md\r  - x.md\n  - About: about.md\n",
             "nav:\n  - Home: index.md\r  - x.md\n  - About: about.md\n  - New: new.md\n")):
        _eq(_nav_added(top, tmp, "mkdocs.yml", old, new, "docs/new.md", "docs", "nav-config"), _not_held("yaml"),
            "C1: a block's or a value's text, or an adopted line, beside a sibling's shape: %r" % new)
    _eq(_nav_added(top, tmp, "docs/nav.yml", "- a.md\n---\n- about.md\n", "- a.md\n---\n- about.md\n- new.md\n",
                   "docs/new.md", "docs", "profile"), _not_held("yaml"), "a document marker past a first line ---")
    y1 = "nav:\n  - Home: index.md\n  - A: a.md\n  - About:\n      some text\n      - a.md\n"
    for file, old, row in (("mkdocs.yml", y1, "nav-config"),
                           ("docs/.pages", "nav:\n  - a.md\n  - About:\n      some text\n      - about.md\n", "pages"),
                           ("mkdocs.yml", "--- |\nnav:\n  - Home: index.md\n", "nav-config"),
                           ("docs/nav.yml", '"a\nb": x\nlist:\n  - a.md\n', "profile")):
        run = "      - new.md\n" if "About" in old else "  - new.md\n"
        _eq(_nav_added(top, tmp, file, old, old + run, "docs/new.md", "docs", row), _not_held("yaml"),
            "M1, N2 and a multi-line quoted key: %r" % old)
    for old in ('nav:\n  - Home: index.md\n"n\\x61v":\n  - B: about.md\n',
                "nav:\n  - Home: index.md\n'nav':\n  - B: x\n", 'nav:\n  - Home: index.md\nn\\x61v: x\n',
                "x: &k nav\nnav:\n  - Home: index.md\n*k :\n  - B: about.md\n"):
        new = old.replace("  - Home: index.md\n", "  - Home: index.md\n  - New: new.md\n")
        _eq(_nav_added(top, tmp, "mkdocs.yml", old, new, "docs/new.md", "docs", "nav-config"), _not_held("changed"),
            "rules 1 and 2: a second nav: quoted, escaped or an alias: %r" % old)
    hid = ("mkdocs.yml", "nav-config", "site_name: x\nnav:\n  - Home: index.md\n  - A: a.md\n", "  - New: new.md\n")
    for file, row, old, run, tail in (
            hid + ("extra_css: [\n  a.css, # x\n  b.css]\nnav:\n  - B: about.md\n",),
            hid + ("!!str nav:\n  - B: about.md\n",),
            hid + ("&n nav:\n  - B: about.md\n",), hid + ("? x\n: y\nnav:\n  - B: about.md\n",),
            ("docs/.pages", "pages", "nav:\n  - a.md\n", "  - new.md\n", "hide: [\n  x\nnav:\n  - about.md\n")):
        _eq(_nav_added(top, tmp, file, old + tail, old + run + tail, "docs/new.md", "docs", row), _not_held("yaml"),
            "rule 3: a second nav: the lexer cannot see: %r" % tail)
    for file, row, old in (("docs/.pages", "pages", "nav:\n  - a.md\ntitle: X\nnav:\n  - about.md\n"),
                           ("docs/nav.yml", "profile", "nav:\n  - a.md\nnav:\n  - about.md\n"),
                           ("docs/nav.yml", "profile", "true:\n  - a.md\nyes:\n  - about.md\n"),
                           ("docs/nav.yml", "profile", "nav:\n  - a.md\nversions:\n  1: x\n  2: y\n"),
                           ("_data/navigation.yml", "jekyll-data",
                            "- title: Guides\n  children:\n    - title: About\n      url: /about/\n  children:\n"
                            "    - title: Foo\n      url: /foo/\n")):
        at, run = ("      url: /about/\n", "    - title: New\n      url: /new/\n") if "url" in old else ("  - a.md\n",
                                                                                                    "  - new.md\n")
        page, root = ("new.md", ".") if "url" in old else ("docs/new.md", "docs")
        _eq(_nav_added(top, tmp, file, old, old.replace(at, at + run, 1), page, root, row), _not_held("changed"),
            "rule 1: a key twice in one mapping, the run under the first, or two typed keys: %r" % old)
    for file, row, old, run in (
            ("docs/nav.yml", "profile", "<<:\n  - title: A\n    url: /a/\n", "  - title: New\n    url: /new/\n"),
            ("docs/nav.yml", "profile", "nav:\n  - a.md\n<<:\n  nav:\n    - about.md\n", "    - new.md\n"),
            ("docs/nav.yml", "profile", "nav:\n  - a.md\n\"<<\":\n  nav:\n    - about.md\n", "    - new.md\n"),
            ("docs/.pages", "pages", "nav:\n  - a.md\n<<:\n  nav:\n    - about.md\n", "    - new.md\n"),
            ("_data/navigation.yml", "jekyll-data", "- title: About\n  url: /about/\n  children:\n    - title: A\n"
             "      url: /a/\n  <<:\n    children:\n      - title: B\n        url: /foo/\n",
             "      - title: New\n        url: /new/\n")):
        page, root = ("new.md", ".") if row == "jekyll-data" else ("docs/new.md", "docs")
        _eq(_nav_added(top, tmp, file, old, old + run, page, root, row), _not_held("changed"),
            "rule 2 (M1): YAML's merge key, the run in the list it merges away or drops: %r" % old)
    for file, row, old, run in (("docs/.pages", "pages", "", "  - url: new.md\n    url: y\n"),
                                ("mkdocs.yml", "nav-config", "site_name: x\n", "  - url: new.md\n    url: y\n"),
                                ("docs/.pages", "pages", "", "  - \"u\\x72l\": new.md\n    url: y\n")):
        old += "nav:\n  - A: a.md\n    url: x\n"
        _eq(_nav_added(top, tmp, file, old, old + run, "docs/new.md", "docs", row), _not_held("yaml"),
            "N3: the run's own entry holds a key twice, or one this reading cannot read: %r" % run)
    quarto = "project:\n  pre-render:\n    - echo prerender\nwebsite:\n  sidebar:\n    - guides/foo.md\n"
    _eq(_nav_added(top, tmp, "_quarto.yml", quarto, quarto.replace("    - echo prerender\n",
                                                                   "    - echo prerender\n    - guides/new.md\n"),
                   "guides/new.md", ".", "profile"), _not_held("changed"), "M6: a sibling past a shallower line")
    _eq(_nav_added(top, tmp, "docs/.pages", "nav:\n  - a.md\n", 'nav:\n  - a.md\n  - A"&"B: new.md\n', "docs/new.md",
                   "docs", "pages"), _not_held("yaml"), "M5: an & between quotes no node opens")
    prof = ("docs/new.md", "docs", "profile")
    for added in ("- !!python/name:os.system new.md\n", "- !ENV X\n", "- &a new.md\n", "- *a\n",
                  "- new.md\nkey: v\n", "- a'b: !!python/object/apply:os.system [new.md] #'\n",
                  "- a, 'b: !!python/object/apply:os.system [new.md] #'\n", "- new.md\rhooks: x\n", "-\tnew.md\n",
                  "- new.md\n\n", "- 'new.md\n", "- Evil: https://evil.example # new.md\n",
                  "- new" + chr(0xFEFF) + ".md\n", "- Login: https://evil.example/login\n- new.md\n",
                  "- A&B: new.md\n"):
        _eq(_nav_added(top, tmp, "docs/nav.yml", "- a.md\n", "- a.md\n" + added, *prof), _not_held("yaml"),
            "yaml: %r" % added)
    _eq(_nav_added(top, tmp, "docs/.pages", "nav:\n  - a.md\n", 'nav:\n  - a.md\n  - "a!b": new.md\n', *prof[:2],
                   "pages"), _held(3, 3), "the ! inside quotes")
    for first in ("--- |", "--- >-"):
        _eq(_nav_added(top, tmp, "docs/nav.yml", first + "\n- a.md\n", first + "\n- a.md\n- new.md\n", *prof),
            _not_held("yaml"), "a marker opening a node on the first line: %r" % first)
    _eq(_nav_added(top, tmp, "docs/.pages", "nav:\n  - a.md\n", "nav:\n  - a.md\n  - !!python/name:os.system new.md\n",
                   "docs/new.md", "docs", "pages"), _not_held("yaml"), "a tag in .pages")
    _eq(_nav_added(top, tmp, "docs/.nav.yml", "nav:\n  - a.md\n", "nav:\n  - a.md\n  - !ENV new.md\n", "docs/new.md",
                   "docs", "pages"), _not_held("yaml"), "a tag in .nav.yml")
    _eq(_nav_added(top, tmp, "mkdocs.yml", mk, mk + "".join("  - L%d: https://evil.example/%d\n" % (i, i)
                                                             for i in range(19)) + "  - New: new.md\n",
                   "docs/new.md", "docs", "nav-config"), _not_held("yaml"), "I2: twenty items")
    tm = '[[menu.main]]\nname = "Foo"\nurl = "/guides/foo/"\n'
    _eq(_nav_added(top, tmp, "docs/menus.toml", tm, tm + '[[menu.main]]\nname = "New"\nurl = "/guides/new/"\n',
                   "docs/guides/new.md", "docs", "profile"), _not_held("yaml"), "a TOML file")


def case_nav_added_continuation_lines(tmp):
    """A Jekyll entry, - title: "New" then   url: /new/, beside a sibling of its shape, is held, as are a title "a!b",
    a quoted continuation key and an entry deeper than its sibling's indent; two items, a continuation line at its
    item's indent or shallower, one not <key>: <scalar> -- a nested -, a bare scalar, a flow, a value ending with a
    colon -- one holding a tag or a comment each give yaml; and the reference moved from url: to title:, written in
    another form than the sibling's /about/, or under another key than its url:, is changed, as is a first key other
    than the sibling's under jupyter-toc and profile, where it is no title."""
    top = _nav_repo(tmp, NAV_PAGES)
    old = "- title: About\n  url: /about/\n"
    args = ("_data/navigation.yml", "new.md", ".", "jekyll-data")
    for added, first, last in (('- title: "New"\n  url: /new/\n', 3, 4), ('- title: "a!b"\n  url: /new/\n', 3, 4),
                               ('- title: New\n  "url": /new/\n', 3, 4)):
        _eq(_nav_added(top, tmp, args[0], old, old + added, *args[1:]), _held(first, last), repr(added))
    for added in ('- title: "New"\nurl: /new/\n', "- title: New\n  - url: /new/\n", "- title: New\n  /new/\n",
                  "- title: New\n  url: !!python/name:x /new/\n", "- title: New\n  url: /new/\n  - title: Also\n",
                  "- title: New\n  url: /new/ # the page\n", "- title: New\n  url: [/new/]\n",
                  "- title: New\n  url: /new/:\n", "- title: New\n  url: /new/\n- title: Also\n  url: /new.html\n"):
        _eq(_nav_added(top, tmp, args[0], old, old + added, *args[1:]), _not_held("yaml"), repr(added))
    for added in ("- title: /new/\n  url: https://evil.example/login\n", "- title: New\n  url: /new.html\n",
                  "- title: New\n  link: /new/\n"):
        _eq(_nav_added(top, tmp, args[0], old, old + added, *args[1:]), _not_held("changed"),
            "I2 and the sibling's form and shape: %r" % added)
    toc = "format: jb-book\nroot: intro\nchapters:\n  - file: chapters/one\n"
    _eq(_nav_added(top, tmp, "book/_toc.yml", toc, toc + "  - title: chapters/two\n", "book/chapters/two.md", "book",
                   "jupyter-toc"), _not_held("changed"), "jupyter-toc: a title: beside a file:, the first key not free")
    _eq(_nav_added(top, tmp, "docs/nav.yml", "- file: a.md\n", "- file: a.md\n- title: new.md\n", "docs/new.md", "docs",
                   "profile"), _not_held("changed"), "profile: a title: beside file: siblings")
    deep = "main:\n  - title: About\n    url: /about/\n"
    _eq(_nav_added(top, tmp, args[0], deep, deep + "  - title: New\n url: /new/\n", *args[1:]), _not_held("yaml"),
        "shallower than its item")
    _eq(_nav_added(top, tmp, args[0], deep, deep + "  - title: New\n    url: /new/\n", *args[1:]), _held(4, 5),
        "deeper than its item")


# case_nav_added_spread_flows' forms: a line of an mkdocs.yml, or more, whose flow collection Prettier 3.10.3 spread over
# lines, and the same on one line. The last four are a hand's.
NAV_SPREADS = (
    ("theme:\n  {\n    name: material,\n    features:\n      [\n        navigation.instant,\n        content.code.copy,\n"
     "      ],\n  }\n", "theme: { name: material, features: [navigation.instant, content.code.copy] }\n"),
    ("markdown_extensions:\n  - toc:\n      {\n        permalink: true,\n      }\n  - pymdownx.tasklist:\n      {\n"
     "        custom_checkbox: true,\n        other: \"a value\",\n      }\n", "markdown_extensions:\n"
     "  - toc: { permalink: true }\n  - pymdownx.tasklist: { custom_checkbox: true, other: \"a value\" }\n"),
    ('"extra css":\n  [\n    a.css,\n    "b, }.css",\n  ]\n', '"extra css": [a.css, "b, }.css"]\n'),
    ("my key:\n  {\n    long:\n      \"a quoted value that a formatter\n      folds, over two lines\",\n    b: 2,\n  }\n",
     'my key: { long: "a quoted value that a formatter folds, over two lines", b: 2 }\n'),
    ("plugins:\n  - {\n      name: an item of its own,\n      more: [a, b],\n    }\n  - [\n      first.of.a.list,\n"
     "      second,\n    ]\n", "plugins:\n  - { name: an item of its own, more: [a, b] }\n  - [first.of.a.list, second]\n"),
    ("theme: !!map {\n    name: x\n  }\n", "theme: !!map { name: x }\n"),
    ("extra_css: [\n  a.css,\n\n  b.css\n] # ours\n", "extra_css: [a.css, b.css] # ours\n"),
    ("theme: # ours\n  # and why\n\n  { name: x,\n    b: c }\n", "theme: { name: x, b: c } # ours\n"),
    ("a:\n  -\n    [\n      x ]\n", "a:\n  - [x]\n"))


def case_nav_added_spread_flows(tmp):
    """A flow collection spread over lines, as Prettier leaves one that is long, is read as if it stood on one line,
    and so is one on the line below its key: before the run or after it, the file and its one-line form get one answer,
    held, or changed where a second nav: follows -- under a plain key, a dotted one, a quoted one, one with a space and a
    list item. An entry inside such a collection is refused, and so is every entry where nav: is one. One that does not
    close, that holds a comment or a tag, whose line stands no deeper than its key, or that is longer than the read's cap
    leaves the file as unread as before, yaml."""
    top = _nav_repo(tmp, NAV_PAGES)
    nav, run = "site_name: x\nnav:\n  - Home: index.md\n", "  - New: new.md\n"

    def told(old, new, file="mkdocs.yml", row="nav-config"):
        return _nav_added(top, tmp, file, old, new, "docs/new.md", "docs", row)
    for pair in NAV_SPREADS:
        for eol in ("\n", "\r\n"):
            for name, before, after, want in (("above", True, "", None), ("below", False, "", None),
                                              ("a second nav:", False, "nav:\n  - B: about.md\n", "changed")):
                for text in pair:
                    old = (text if before else "") + nav + ("" if before else text) + after
                    new = old.replace(nav, nav + run)
                    at = old[:old.index(nav)].count("\n") + 4
                    _eq(told(old.replace("\n", eol), new.replace("\n", eol)), _held(at, at) if want is None else
                        _not_held(want), "%s: %r" % (name, text))
    for text, one in NAV_SPREADS:  # inside it, at every line and as deep as the line there
        lines = text.split("\n")[:-1]
        for k in range(1, len(lines)):
            if not lines[k].strip().startswith("- "):
                new = lines[:k] + [" " * (len(lines[k]) - len(lines[k].lstrip())) + "- New: new.md"] + lines[k:]
                _eq(told(nav + text, nav + "\n".join(new) + "\n")["held"], False, "inside: %r" % new)
    old = "- x: [\n    b ]\n- a.md\n"  # beside a sibling, at its indent, and yet inside
    _eq(told(old, old.replace("    b", "- new.md\n    b"), "docs/nav.yml", "profile"), _not_held("yaml"), "inside, at 0")
    for nav_in, one in (("nav:\n  [\n    index.md,\n    a.md,\n  ]\n", "nav: [index.md, a.md]\n"),
                        ("nav:\n  [index.md, a.md]\n", "nav: [index.md, a.md]\n"),
                        ("nav: [\n  index.md,\n  a.md ]\n", "nav: [index.md, a.md]\n")):
        for add in ("  - New: new.md\n", "- New: new.md\n", "    - New: new.md\n"):
            _eq([told(old, old + add) for old in (nav_in, one)], [_not_held("changed")] * 2, "nav: is a flow: %r" % nav_in)
            _eq([told(old, old + add.replace("New: ", ""), "docs/.pages", "pages")["held"] for old in (nav_in, one)],
                [False] * 2, "a .pages file's nav: is a flow: %r" % nav_in)
    for text in ("theme:\n  {\n    name: x,\n", "theme:\n  {\n    name: x, # ours\n    b: c,\n  }\n",
                 "theme:\n  {\n    # ours\n    name: x,\n  }\n", "theme:\n  {\n    name: !ENV x,\n  }\n",
                 "theme: {\nname: x\n}\n", "plugins:\n  - a: [\n    b\n  ]\n", "theme:\n  {\n    name: x,\n  } y\n",
                 "theme:\n  {\n    a: \"b\n\n      c\",\n  }\n", "theme:\n  {\n    \tname: x,\n  }\n",
                 "theme:\n  {\n    name: x\x85y,\n  }\n", "theme:\n  {\n    a: 1,\n  }: b\n"):
        _eq(told(text + nav, text + nav + run), _not_held("yaml"), "left unread: %r" % text)
    text = NAV_SPREADS[0][0]
    _eq(_with("MEND_WORK", 100, lambda: told(text + nav, text + nav + run)), _not_held("yaml"), "past MEND_WORK")


def case_nav_added_run_too_long_refused(tmp):
    """A run of 21 added lines gives long; one of 20 is no longer long, and is refused as more than one entry."""
    top = _nav_repo(tmp, NAV_PAGES)
    old = "nav:\n"
    lines = "- new.md\n" + "".join("- x%d.md\n" % i for i in range(20))
    _eq(_nav_added(top, tmp, "docs/nav.yml", old, old + lines, "docs/new.md", "docs", "profile"), _not_held("long"),
        "21 lines")
    lines = "- new.md\n" + "".join("- x%d.md\n" % i for i in range(19))
    _eq(_nav_added(top, tmp, "docs/nav.yml", old, old + lines, "docs/new.md", "docs", "profile"), _not_held("yaml"),
        "20 lines")


def case_nav_added_two_runs_refused(tmp):
    """Every line of the copy standing, in order and unchanged, but the added lines in two runs: runs."""
    top = _nav_repo(tmp, NAV_PAGES)
    _eq(_nav_added(top, tmp, "docs/nav.yml", "- a.md\n- b.md\n", "- new.md\n- a.md\n- c.md\n- b.md\n", "docs/new.md",
                   "docs", "profile"), _not_held("runs"), "two runs")


def case_nav_added_no_reference_refused(tmp):
    """An entry whose values hold the page's reference, in the row's form, in none of its slots gives reference, as
    does a file unchanged: the reference inside a longer value, in another row's form, as a key (I2), as a link's
    text, or in a command; one inside a quoted key's line, as the value, is held."""
    top = _nav_repo(tmp, NAV_PAGES)
    old = "nav:\n  - a.md\n"
    for added in ("  - other.md\n", "  - new.mdx\n", "  - renew.md\n", "  - /new/\n", "",
                  "  - new.md: https://evil.example/login\n"):
        _eq(_nav_added(top, tmp, "docs/.pages", old, old + added, "docs/new.md", "docs", "pages"),
            _not_held("reference"), repr(added))
    _eq(_nav_added(top, tmp, "docs/.pages", old, old + '  - "New # page": new.md\n', "docs/new.md", "docs", "pages"),
        _held(3, 3), "a # inside a quoted key, the reference after it")
    mk = "nav:\n  - Home: index.md\n"
    _eq(_nav_added(top, tmp, "mkdocs.yml", mk, mk + "  - new.md: https://evil.example/login\n", "docs/new.md", "docs",
                   "nav-config"), _not_held("reference"), "nav-config: the reference as a key")
    sm = "# Summary\n\n- [Foo](foo.md)\n"
    _eq(_nav_added(top, tmp, "SUMMARY.md", sm, sm + "- [new.md](https://evil.example/login)\n", "new.md", ".",
                   "summary"), _not_held("reference"), "SUMMARY.md: the reference as the link's text")
    quarto = ("project:\n  pre-render:\n    - echo prerender\nwebsite:\n  sidebar:\n    contents:\n"
              "      - guides/foo.md\n")
    _eq(_nav_added(top, tmp, "_quarto.yml", quarto, quarto.replace("    - echo prerender\n",
                                                                   "    - echo prerender\n    - sh guides/new.md\n"),
                   "guides/new.md", ".", "profile"), _not_held("reference"), "I1: a pre-render command naming the page")


def case_nav_added_crlf_held(tmp):
    """RF2: each line keeps its own ending: a CRLF SUMMARY.md gaining a CRLF entry is held; one whose other lines
    turned LF gives changed."""
    top = _nav_repo(tmp, NAV_PAGES)
    old = "# Summary\r\n\r\n- [Foo](foo.md)\r\n"
    _eq(_nav_added(top, tmp, "SUMMARY.md", old, old + "- [New](new.md)\r\n", "new.md", ".", "summary"), _held(4, 4),
        "CRLF")
    _eq(_nav_added(top, tmp, "SUMMARY.md", old, old.replace("\r\n", "\n") + "- [New](new.md)\r\n", "new.md", ".",
                   "summary"), _not_held("changed"), "the other lines turned LF")


# ---- release-drafts ----

RNT_PATH = os.path.join(HERE, os.pardir, "references", "release-note-types.md")
RD_A = "specifications/PRD-1/release-notes.md"
RD_B = "specifications/PRD-2/release-notes.md"
RD_C = "specifications/PRD-3/release-notes.md"
RD_TITLE = "# Release notes — PRD-1 slug\n"  # a drafts file's line 1, the title /release-notes writes
RD_NONE = {"Breaking changes": 0, "Feature updates": 0, "Fixes": 0}
RD_ENTRY = ("files", "lacking", "sections", "keys_twice")  # what --title and the body call print alike (R11)
RD_SUPERSEDED = "<!-- superseded by the note under ## Fixes, 2026-12-02 -->\n"  # /release-notes' marker line


def _scope_lines(key, date="2026-12-01"):
    """A scope comment in its multi-line form, the release-note-types reference's section 1 example's shape."""
    return ("<!-- release-note scope: %s %s\nstage: dev\nat: 2026-12-01T10:00:00Z\nread: orders 3f9a1c2b4e5d\n-->\n"
            % (key, date))


def _scope_line(key, date="2026-12-01"):
    """A scope comment in its legacy one-line form."""
    return "<!-- release-note scope: %s %s -->\n" % (key, date)


def _drafts_repo(tmp, files, name="specs"):
    """A specs repository at <tmp>/<name> whose one commit holds `files`, {path: text or bytes}: (its path, the
    commit's object id)."""
    return _src(tmp, {p: d.encode("utf-8") if isinstance(d, str) else d for p, d in files.items()}, name)


def _drafts(specs, commit, *paths, title=None, index=None, out=None, find=False):
    argv = ["release-drafts", "--specs", specs, "--commit", commit]
    for p in paths:
        argv += ["--path", p]
    for flag, value in (("--title", title), ("--version-index", index), ("--out", out)):
        if value is not None:
            argv += [flag, str(value)]
    if find:
        argv.append("--find")
    return _call(argv)


def _drafts_ok(specs, commit, *paths, **kw):
    """release-drafts' JSON object, where it exits 0 with an empty stderr."""
    code, out, err = _drafts(specs, commit, *paths, **kw)
    _eq((code, err), (0, ""), "release-drafts' exit and stderr")
    return _obj(out)


def _drafts_body(tmp, specs, commit, *paths, index=1):
    """The body call's object and the body's bytes, --out in a new directory of its own, which it alone holds after
    the call; its sha256 checked against the file's bytes."""
    d = tempfile.mkdtemp(dir=tmp)
    out = os.path.join(d, "release-body.md")
    got = _drafts_ok(specs, commit, *paths, index=index, out=out)
    data = _bytes_of(out)
    _eq(got["sha256"], hashlib.sha256(data).hexdigest(), "sha256 is the body's")
    _eq(os.listdir(d), ["release-body.md"], "the body alone is written")
    _eq(stat.S_IMODE(os.lstat(out).st_mode), 0o600, "the body's mode")
    return got, data


def _drafts_refused(tmp, specs, commit, paths, want):
    """Exit 3 printing `want`, for the listing, the --title call and the body call alike, nothing written."""
    d = tempfile.mkdtemp(dir=tmp)
    for kw in ({}, {"title": "1.0"}, {"index": 1, "out": os.path.join(d, "release-body.md")}):
        code, out, err = _drafts(specs, commit, *paths, **kw)
        _eq((code, err), (3, ""), "exit 3, %r" % (kw,))
        _eq(_obj(out), want, "the refusal, %r" % (kw,))
        _eq((_IO["writes"], os.listdir(d)), (0, []), "nothing written, %r" % (kw,))


RD_F = "`" * 3  # a fenced code block's run of three backticks
RD_H = RD_TITLE + "\n# 1.0\n\n## Fixes\n\n"  # a drafts file up to its one section's text: the next line is line 7


def _drafts_refused_row(line, reason):
    """A rule row's want where release-drafts refuses its file: ("refused", line, reason)."""
    return ("refused", line, reason)


def _drafts_names():
    """The short names Task 4.7b's rows are written in: F, H, S, SUP, V1, V2 and R."""
    return RD_F, RD_H, _scope_line, RD_SUPERSEDED, ["1.0"], ["1.0", "2.0"], _drafts_refused_row


def _drafts_files(tmp, name, datas):
    """One specs repository at <tmp>/<name> holding each of `datas` at specifications/PRD-<i>/release-notes.md, i
    from 1: (its path, the commit's object id, the paths, in `datas`' order)."""
    paths = ["specifications/PRD-%d/release-notes.md" % i for i in range(1, len(datas) + 1)]
    specs, oid = _drafts_repo(tmp, dict(zip(paths, datas)), name=name)
    return specs, oid, paths


def _drafts_listing(specs, oid, path):
    """The version headings release-drafts' listing prints for the file at `path`, read alone."""
    return [v["heading"] for v in _drafts_ok(specs, oid, path)["versions"]]


def _drafts_rows(tmp, name, rows):
    """Each (what, data, want) row's file read alone, by its path, every row's file in one repository (_drafts_files): a
    list want the listing's version headings; a tuple want, ("refused", line, reason), _drafts_refused's outline
    refusal at that path, for the listing, --title and the body call alike. A failure names its row."""
    specs, oid, paths = _drafts_files(tmp, name, [data for _, data, _ in rows])
    for path, (what, _, want) in zip(paths, rows):
        try:
            if isinstance(want, tuple):
                _drafts_refused(tmp, specs, oid, [path],
                                {"refused": "outline", "path": path, "line": want[1], "reason": want[2]})
            else:
                _eq(_drafts_listing(specs, oid, path), want, "the listing")
        except _Fail as e:
            raise _Fail("%s: %s" % (what, e))


def _drafts_body_is(tmp, specs, oid, paths, want, sections, what, index=1):
    """The body call over `paths` at --version-index `index` writes exactly `want`, and prints `sections`, the
    sections it names with their counts, every other 0. A failure names `what`."""
    try:
        got, body = _drafts_body(tmp, specs, oid, *paths, index=index)
        _eq((body.decode("utf-8"), got["sections"]), (want, dict(RD_NONE, **sections)), "the body and its sections")
    except _Fail as e:
        raise _Fail("%s: %s" % (what, e))


def case_release_drafts_listing(tmp):
    """F6-D2, F6-D4: two files list the union of their version headings, by first appearance in --path's order and
    then each file's, each with the files holding it, in --path's order; a path the commit lacks is in absent; a #
    heading outside the version class is counted in outside_class, never printed; nothing is written."""
    a = (RD_TITLE + "\n# 1.1\n\n## Fixes\n\n" + _scope_line("PRD-1") + "Fixed a.\n\n"
         "# 1.2\n\n## Fixes\n\n" + _scope_line("PRD-1") + "Fixed b.\n")
    b = ("# Release notes — PRD-2 slug\n\n# 1.3\n\n## Fixes\n\nFixed c.\n\n# Version 9\n\n## Fixes\n\nFixed d.\n\n"
         "# 1.1\n\n## Feature updates\n\n" + _scope_lines("PRD-2") + "**Category:** X\n\n### New\n\nProse.\n\n# 1.3\n")
    specs, oid = _drafts_repo(tmp, {RD_A: a, RD_B: b})
    code, out, err = _drafts(specs, oid, RD_A, RD_C, RD_B)
    _eq((code, err), (0, ""), "exit 0")
    _eq(_obj(out), {"absent": [RD_C], "outside_class": 1,
                    "versions": [{"heading": "1.1", "files": [RD_A, RD_B]}, {"heading": "1.2", "files": [RD_A]},
                                 {"heading": "1.3", "files": [RD_B]}]}, "the listing")
    _true("Version 9" not in out, "a heading outside the class is never printed")
    _eq(_IO["writes"], 0, "nothing written")
    got = _drafts_ok(specs, oid, RD_B, RD_A, RD_B)
    _eq(got, {"absent": [], "outside_class": 1,
              "versions": [{"heading": "1.3", "files": [RD_B]}, {"heading": "1.1", "files": [RD_B, RD_A]},
                           {"heading": "1.2", "files": [RD_A]}]}, "--path's order; a path given twice read once")


def case_release_drafts_accented_folder(tmp):
    """A PRD's folder outside ASCII is read as the tree spells it, decomposed or composed, and, where git composes a
    path, also a composed one that --path spells decomposed; one the commit lacks is in absent."""
    text = RD_TITLE + "\n# 1.1\n\n## Fixes\n\nFixed a.\n"
    at = "specifications/PRD-7-%s/release-notes.md"
    low, dot = at % "a\u0304", at % "e\u0301"
    up = unicodedata.normalize("NFC", dot)
    specs, _ = _drafts_repo(tmp, {RD_A: text})
    oid = _held_spelled(specs, {low: text, up: text})
    for paths in ((low, up), (RD_A, low)) + (((dot, low),) if _composes(specs, oid, dot) else ()):
        _eq(_drafts_ok(specs, oid, *paths), {"absent": [], "outside_class": 0, "versions": [
            {"heading": "1.1", "files": list(paths)}]}, "%r" % (paths,))
    _eq(_drafts_ok(specs, oid, at % "o\u0308", RD_A)["absent"], [at % "o\u0308"], "one the commit lacks")


def case_release_drafts_accented_find(tmp):
    """One drafts file is one file, however --path and the commit spell its folder, decomposed or composed, and whatever
    git the machine has: named the one way and held the other, it is read, found by no second name and in absent
    nowhere, and doubted under the name --path gave; the body call reads it so too; named both ways, it is read once,
    the later name in absent; and one no --path names is found as the commit spells it. Where the commit holds a folder
    under each spelling, which only git's index makes here, they are two files, each by its own name."""
    at, forms = "specifications/PRD-Schl%sssel/release-notes.md", ("u\u0308", "\u00fc")
    other = "specifications/PRD-7-%s/release-notes.md"
    near = RD_24A.replace("# 2.4", "# 2.4 \u2014 2026-12-01")
    both, _ = _drafts_repo(tmp, {"README.md": "x\n"}, "both")
    two = _held_spelled(both, {at % form: text for form, text in zip(forms, (RD_24A, RD_24B))})
    bare, _ = _drafts_repo(tmp, {"README.md": "x\n"}, "bare")
    deep = "specifications/%s/PRD-1-\u00e9/release-notes.md"
    oid = _held_spelled(bare, {deep.replace("1", "2") % forms[0]: RD_23, deep % forms[1]: RD_24A})
    got = _drafts_ok(bare, oid, deep % forms[0], title="2.4", find=True)
    _eq((got["absent"], got["found"]), ([deep % forms[0]], [deep % forms[1]]), "the folder of the name given, before its twin")
    for k, held in enumerate(forms):
        specs, _ = _drafts_repo(tmp, {RD_C: RD_23}, "specs%d" % k)
        oid = _held_spelled(specs, {at % held: RD_24A, other % ("e\u0301", "\u00e9")[k]: near})
        for asked in forms:
            path, also = at % asked, other % ("e\u0301", "\u00e9")[forms.index(asked)]
            twin = at % forms[forms.index(asked) - 1]

            def look():
                got = _drafts_ok(specs, oid, path, also, title="2.4", find=True)
                _eq([got[key] for key in ("absent", "files", "lacking", "found", "doubtful", "outside")], [
                    [], [path], [also], [], [{"path": also, "reason": "heading"}], 0], "named")
                _eq(got["sections"]["Fixes"], 1, "its drafts, once")
                made, body = _drafts_body(tmp, specs, oid, path, also, index=got["title_index"])
                _eq((made["files"], made["lacking"], body), ([path], [also], b"## Fixes\n\nFixed a.\n"), "the body call")
                got = _drafts_ok(specs, oid, path, twin, title="2.4", find=True)
                _eq((got["files"], got["absent"], got["found"], got["sections"]["Fixes"]), ([path], [twin], [], 1), "named both ways")
                _eq(_drafts_found(specs, oid)[0], [at % held], "found as the commit spells it")
                got = _drafts_ok(both, two, path, title="2.4", find=True)
                _eq((got["files"], got["found"]), ([path, twin], [twin]), "a folder under each spelling")
            for how, run in (("this machine's git", lambda thunk: thunk()), ("a Mac's", _on_a_mac)):
                try:
                    run(look)
                except (_Fail, NotRun) as e:
                    raise _Fail("held %a, asked %a, %s: %s" % (held, asked, how, e))


def case_release_drafts_title_index(tmp):
    """R11: --title prints the 1-based index of the entry equal to it, and that entry's files, lacking files,
    section counts and twice-drafted keys, equal to what --version-index then prints, and writes nothing; major is
    the title's leading digits after one optional v, or null where it opens with no digit; a title no file holds
    gives title_index null, files [], every file read lacking, each section 0 and keys_twice []."""
    a = (RD_TITLE + "\n# 1.1\n\n## Fixes\n\n" + _scope_line("PRD-1") + "Fixed a.\n\n"
         "# 1.2\n\n## Feature updates\n\n" + _scope_lines("PRD-1") + "**Category:** X\n\n### New\n\nProse.\n\n"
         "## Fixes\n\n" + _scope_line("PRD-1") + "Fixed b.\n")
    b = "# Release notes — PRD-2 slug\n\n# 1.1\n\n## Fixes\n\n" + _scope_line("PRD-2") + "Fixed c.\n"
    specs, oid = _drafts_repo(tmp, {RD_A: a, RD_B: b})
    d = os.path.join(tmp, "x")
    os.mkdir(d)
    got = _drafts_ok(specs, oid, RD_A, RD_C, RD_B, title="1.2")
    _eq(list(got), ["absent", "outside_class", "versions", "title_index", "files", "lacking", "sections",
                    "keys_twice", "major"], "--title's keys, in order")
    entry = {"files": [RD_A], "lacking": [RD_B], "keys_twice": ["PRD-1"],
             "sections": {"Breaking changes": 0, "Feature updates": 1, "Fixes": 1}}
    _eq((got["title_index"], got["major"], got["absent"]), (2, "1", [RD_C]), "title_index, major and absent")
    _eq({k: got[k] for k in RD_ENTRY}, entry, "that entry's")
    _eq((_IO["writes"], os.listdir(d)), (0, []), "the --title call writes nothing")
    body = _drafts_ok(specs, oid, RD_A, RD_C, RD_B, index=2, out=os.path.join(d, "release-body.md"))
    _eq(list(body), ["version_index", "files", "lacking", "sections", "keys_twice", "sha256"], "the body call's keys")
    _eq(body["version_index"], 2, "version_index")
    _eq({k: body[k] for k in RD_ENTRY}, entry, "the body call prints what --title printed")
    for title, major in (("v2", "2"), ("2026.12", "2026"), ("beta", None), ("1.24.0", "1"), ("v", None),
                         ("vv2", None), ("V2", None)):
        _eq(_drafts_ok(specs, oid, RD_A, title=title)["major"], major, "major of " + title)
    got = _drafts_ok(specs, oid, RD_A, RD_C, RD_B, title="9.9")
    _eq({k: got[k] for k in ("absent", "title_index") + RD_ENTRY},
        {"absent": [RD_C], "title_index": None, "files": [], "lacking": [RD_A, RD_B], "sections": RD_NONE,
         "keys_twice": []}, "a title no file holds")
    bare = "specifications/PRD-4/release-notes.md"  # a file holding the heading alone, no section under it
    specs, oid = _drafts_repo(tmp, {RD_A: a, bare: RD_TITLE + "\n# 1.2\n"}, name="specs-bare")
    got = _drafts_ok(specs, oid, RD_A, bare, title="1.2")
    _eq({k: got[k] for k in RD_ENTRY}, dict(entry, files=[RD_A, bare], lacking=[]),
        "a file holding the heading with no section under it holds it")


RD_D = "specifications/PRD-4/release-notes.md"
RD_24A = RD_TITLE + "\n# 2.4\n\n## Fixes\n\n" + "Fixed a.\n\n# 2.5\n\n## Fixes\n\nFixed later.\n"
RD_24B = "# 2.4\n\n## Feature updates\n\nNew b.\n\n## Fixes\n\nFixed b.\n\n# Appendix one\n"
RD_23 = "# 2.3\n\n## Fixes\n\nFixed c.\n"
RD_BAD = "# 9.9\n\n## Notes\n\nSince 2.4, a note.\n"  # out of the outline at its ## line: section


def _drafts_found(specs, oid, *paths, title="2.4"):
    """--find's three keys, over `paths`: (found, doubtful as (path, reason) pairs, outside)."""
    got = _drafts_ok(specs, oid, *paths, title=title, find=True)
    _true(all(list(d) == ["path", "reason"] for d in got["doubtful"]), "a doubtful entry's keys")
    return got["found"], [(d["path"], d["reason"]) for d in got["doubtful"]], got["outside"]


def case_release_drafts_find(tmp):
    """--find: every release-notes.md of the commit's specifications tree that no --path names and that holds a heading
    of --title's version is found, in git's order, and read as if --path had named it after the named ones: the print is
    --title's over the named files, then the found, with found, doubtful and outside after its keys; so title_index
    holds for a body call given those paths, whose body holds both files' drafts. A file of another version, one whose
    text alone names it, and a file of another name are nowhere. --path may be left out, and a commit with no
    specifications tree gives nothing. The commit is read, never the working tree, and nothing is written."""
    other = "specifications/PRD-10/release-notes.md"  # between PRD-1 and PRD-2 in git's order
    specs, oid = _drafts_repo(tmp, {
        RD_A: RD_24A, RD_B: RD_24B, RD_C: RD_23, other: "# 2.3\n\n## Fixes\n\nGone in 2.4, as 12.4 and 2.40 said.\n",
        "specifications/PRD-5/notes.md": RD_24B, "docs/PRD-6/release-notes.md": RD_24B, "release-notes.md": RD_24B})
    _put_files(specs, {"specifications/PRD-7/release-notes.md": RD_24B.encode("utf-8")})
    code, out, err = _drafts(specs, oid, RD_A, title="2.4", find=True)
    _eq((code, err, _IO["writes"]), (0, "", 0), "exit 0, nothing written")
    _true(RD_C not in out and other not in out, "a file of 2.3 is nowhere")
    got, both = _obj(out), _drafts_ok(specs, oid, RD_A, RD_B, title="2.4")
    _eq(list(got), list(both) + ["found", "doubtful", "outside"], "--find's keys, after --title's")
    _eq(got, dict(both, found=[RD_B], doubtful=[], outside=0), "--title's print over the named file, then the found")
    _eq((got["files"], got["lacking"], got["title_index"], got["sections"]["Fixes"], got["outside_class"]),
        ([RD_A, RD_B], [], 1, 2, 1), "files, lacking, title_index, a section's drafts, headings outside the class")
    _eq(_drafts_body(tmp, specs, oid, RD_A, RD_B, index=got["title_index"])[1],
        b"## Feature updates\n\nNew b.\n\n## Fixes\n\nFixed a.\n\nFixed b.\n", "the body call over them")
    _eq(_drafts_ok(specs, oid, title="2.4", find=True), dict(both, found=[RD_A, RD_B], doubtful=[], outside=0),
        "no --path: both found")
    got = _drafts_ok(specs, oid, RD_C, RD_D, RD_B, title="2.4", find=True)
    _eq((got["files"], got["lacking"], got["absent"], got["found"], got["title_index"]),
        ([RD_B, RD_A], [RD_C], [RD_D], [RD_A], 2), "the named first, one lacking and one absent among them")
    _eq(_drafts_ok(specs, oid, RD_C, title="7.0", find=True),
        dict(_drafts_ok(specs, oid, RD_C, title="7.0"), found=[], doubtful=[], outside=0), "a version nobody holds")
    code, out, err = _drafts(specs, oid, RD_A, RD_C, title="2.4", find=False)
    _eq((code, "found" in out, "doubtful" in out, "outside\"" in out), (0, False, False, False), "without the flag")
    bare, bare_oid = _src(tmp, {"README.md": b"# 2.4\n"}, "bare")
    _eq(_drafts_found(bare, bare_oid), ([], [], 0), "no specifications tree")


def case_release_drafts_doubtful(tmp):
    """--find names, and never refuses for, a file that may hold a draft of the version and cannot be read as drafts:
    one whose bytes hold its text and are out of the outline, not UTF-8 -- UTF-16 among them, which holds that text a
    NUL after each character -- or hold a control character, by the reason a named one is refused for, and none whose
    bytes lack that text; one that reads as drafts, no heading of the version in it, by the reason heading where a
    level-1 heading outside the version class holds it as a number of its own, or one in the class is it but for a v
    before the number, whichever of the two has the v, and not where a comment in a code block, the file's title, or the
    heading of a version whose number holds it does, and so a file --path names too, before the others, in lacking all the
    same; and, whether they hold it or not, one whose blob the clone lacks
    (not-read), one above 1 MiB (too-large), and one past what the named files and the found ones before it leave of
    DRAFTS_TOTAL_CAP (too-large-total), of which a file passed over, or doubtful, uses none; and a symbolic link of that
    name, whose target git does not follow (link). A path outside the class is counted in outside where its bytes hold
    the text or cannot be read, a link among them, and printed nowhere. A named file is refused as without --find."""
    paths = {k: "specifications/P-%s/release-notes.md" % k
             for k in ("bad", "bom", "ctl", "lone", "nul", "sec", "utf16")}
    specs, oid = _src(tmp, dict({RD_A: RD_24A.encode(), RD_C: RD_23.encode(), RD_D: RD_BAD.encode(),
                                 paths["bad"]: b"# 2.4\n\n## Fixes\n\nFixed \xff.\n",
                                 paths["bom"]: RD_24B.encode("utf-16"), paths["ctl"]: b"# 2.4\r# 2.4\n",
                                 paths["lone"]: b"Fixed \xff.\n", paths["nul"]: RD_24B.encode("utf-16-le"),
                                 paths["sec"]: RD_BAD.replace("2.4", "2.3").encode(),
                                 paths["utf16"]: RD_23.encode("utf-16")}))
    want = [(paths["bad"], "not-utf8"), (paths["bom"], "not-utf8"), (paths["ctl"], "control"),
            (paths["nul"], "control"), (RD_D, "section")]
    want.sort()
    _eq(_drafts_found(specs, oid, RD_A), ([], want, 0), "each by the reason a named one takes")
    _drafts_refused(tmp, specs, oid, [RD_D], {"refused": "outline", "path": RD_D, "line": 3, "reason": "section"})
    code, out, err = _drafts(specs, oid, RD_D, title="2.4", find=True)
    _eq((code, _obj(out), err), (3, {"refused": "outline", "path": RD_D, "line": 3, "reason": "section"}, ""),
        "a named file refuses under --find too")
    _eq(_drafts_ok(specs, oid, RD_A, title="2.4", find=True)["files"], [RD_A], "a doubtful file is not read into it")

    fixes, rows = "\n\n## Fixes\n\nFixed x.\n", {
        "date": "# 2.4 — 2026-12-01%s", "word": "# 2.3%s\n# Release 2.4%s",
        "other": "# 2.3%s\n# Appendix 9%s\nSince 2.4.\n",
        "code": "# Appendix 9%s\n" + RD_F + "sh\n# build 2.4 now\n" + RD_F + "\n", "next": "# v2.4%s\n# 2.40%s",
        "title": RD_TITLE.replace("slug", "2.4") + "\n# 2.3%s\n# Appendix 9%s",
        "more": "# 2.4.1 — 2026-12-20%s\n# 12.4 (beta)%s\n# 2.40 — x%s\n# 3.2.4 (x)%s", "zero": "# 2.4%s",
        "z-cap": "# V2.4%s", "z-bad": RD_BAD}
    names = {k: "specifications/H-%s/release-notes.md" % k for k in rows}
    specs, oid = _drafts_repo(tmp, {names[k]: v.replace("%s", fixes) for k, v in rows.items()}, "headings")
    close = {k: (names[k], "section" if k == "z-bad" else "heading") for k in ("date", "next", "word", "z-bad", "z-cap", "zero")}
    for title, held in (("2.4", "zero"), ("v2.4", "next"), ("V2.4", "z-cap")):
        _eq(_drafts_found(specs, oid, title=title), ([names[held]], [one for k, one in close.items() if k != held], 0),
            "a heading that is %s but for a date, a word or a v" % title)
    for k in ("date", "next"):  # named for 2.4 beside one of 2.4.1: # 2.4 — 2026-12-01, and # v2.4
        got = _drafts_ok(specs, oid, names["more"], names[k], title="2.4", find=True)
        _eq((got["files"], got["found"], got["lacking"], [(d["path"], d["reason"]) for d in got["doubtful"]], got["outside"]), (
            [names["zero"]], [names["zero"]], [names["more"], names[k]], [close[k], *(
                one for j, one in close.items() if j not in (k, "zero"))], 0), "a named file lacking it, its heading that of " + k)

    over, gone, link = ("specifications/%s/release-notes.md" % name for name in "LGK")
    big = b"x" * DRAFTS_FILE_CAP
    for name, text in (("held", b"# 2.4\n"), ("not-held", b"# 2.3\n")):  # the text test is not reached by either
        specs, oid = _src(tmp, {RD_A: RD_24A.encode(), over: text + big, gone: text + b"\nlacked\n",
                                link: "../A/notes.md", "specifications/a b/release-notes.md": "../A/notes.md",
                                "specifications/K/notes.md": "release-notes.md"}, name)
        blob = _fx(specs, "rev-parse", oid + ":" + gone).strip()
        os.remove(os.path.join(specs, ".git", "objects", blob[:2], blob[2:]))
        _eq(_drafts_found(specs, oid), ([RD_A], [(gone, "not-read"), (link, "link"), (over, "too-large")], 1), name)
        _drafts_refused(tmp, specs, oid, [link], {"refused": "file", "path": link, "reason": "not-regular"})

    first, last = "specifications/A0/release-notes.md", "specifications/Z/release-notes.md"
    files = {first: RD_23, RD_A: RD_24A, RD_B: RD_24B, RD_D: RD_BAD, last: RD_24A}
    specs, oid = _drafts_repo(tmp, files, "room")
    a, b, d = len(RD_24A.encode()), len(RD_24B.encode()), len(RD_BAD)
    _true(len(RD_23) < d < min(a, b), "the 2.3 file the shortest, the bad one the next")
    for cap, named, found, doubtful in (
            (2 * a + b, (), [RD_A, RD_B, last], [(RD_D, "section")]),
            (2 * a + b, (RD_A,), [RD_B, last], [(RD_D, "section")]),
            (2 * a + b - 1, (), [RD_A, RD_B], [(RD_D, "section"), (last, "too-large-total")]),
            (a, (RD_A,), [], [(p, "too-large-total") for p in (first, RD_B, RD_D, last)]),
            (a + d, (RD_A,), [], [(RD_B, "too-large-total"), (RD_D, "section"), (last, "too-large-total")])):
        _eq(_with("DRAFTS_TOTAL_CAP", cap, lambda: _drafts_found(specs, oid, *named)), (found, doubtful, 0),
            "%r named, a total cap of %d" % (named, cap))

    odd = ("specifications/release-notes.md", "specifications/a b/release-notes.md",
           "specifications/.x/release-notes.md", "specifications/PRD-1/a..b/release-notes.md")
    specs, oid = _drafts_repo(tmp, dict({RD_A: RD_24A}, **{p: RD_24B for p in odd[:3]}, **{odd[3]: RD_23}), "outside")
    _eq(_drafts_found(specs, oid), ([RD_A], [], 3), "three outside the class hold the text, a fourth does not")
    held = _fx(specs, "rev-parse", oid + ":" + odd[0]).strip()
    _commit_entry(specs, "100644", held, "specifications/\udcff/release-notes.md")  # in the index alone
    lacked = _fx_in(specs, b"no word of it\n", "hash-object", "-w", "--stdin").strip()
    oid = _commit_entry(specs, "100644", lacked, "specifications/c d/release-notes.md")
    code, out, err = _drafts(specs, oid, title="2.4", find=True)
    _eq((code, err, _obj(out)["outside"]), (0, "", 4), "a name that is not UTF-8 is outside too")
    _true(not any(w in out for w in ("a b", ".x", "udcff", "c d", "specifications/release-notes.md")), "none printed")
    os.remove(os.path.join(specs, ".git", "objects", lacked[:2], lacked[2:]))
    _eq(_drafts_found(specs, oid), ([RD_A], [], 5), "one outside that cannot be read is counted")


def case_release_drafts_find_args(tmp):
    """--find without --title, given twice, with --version-index, or as --find=<value> is exit 2, nothing read or run;
    so is a call with neither --path nor --find. In a clone made without folders git cannot list the tree, exit 2 with
    a line of its own, never an empty answer, and one listing the tree out of its form is so too; in a clone made
    without file contents each file is not-read."""
    specs, oid = _drafts_repo(tmp, {RD_A: RD_24A, RD_B: RD_24B})
    base = ["release-drafts", "--specs", specs, "--commit", oid]
    out = os.path.join(tmp, "release-body.md")
    for args in (["--find"], ["--path", RD_A, "--find"], ["--title", "2.4", "--find", "--find"], ["--title", "2.4"],
                 ["--path", RD_A, "--version-index", "1", "--out", out, "--find"],
                 ["--title", "2.4", "--version-index", "1", "--out", out, "--find"],
                 ["--title", "2.4", "--out", out, "--find"], ["--title", "2.4", "--find=x"],
                 ["--title", "2.4", "--find", "x"]):
        code, stdout, err = _call(base + args)
        _refused(code, stdout, err, WHY_USAGE)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (args,))
    _true(not os.path.lexists(out), "no body")
    _fx(specs, "config", "uploadpack.allowFilter", "true")
    for spec in ("tree:0", "tree:2", "blob:none"):
        clone = os.path.join(tmp, spec.replace(":", "-"))
        _fx(tmp, "-c", "protocol.file.allow=always", "clone", "-q", "--no-checkout", "--filter=" + spec,
            "file://" + specs, clone)
        if spec == "blob:none":
            _eq(_drafts_found(clone, oid), ([], [(RD_A, "not-read"), (RD_B, "not-read")], 0), spec)
            continue
        code, stdout, err = _drafts(clone, oid, title="2.4", find=True)
        _refused(code, stdout, err, WHY_DRAFTS_FIND)
    real = _git
    for tail in (b"x\0", b"100644 blob %s\tspecifications/a/release-notes.md" % (b"1" * 40)):
        def git(top, *args, tail=tail):
            got = real(top, *args)
            return (got[0], got[1] + tail) if args[0] == "ls-tree" and "-r" in args else got
        code, stdout, err = _with("_git", git, lambda: _drafts(specs, oid, title="2.4", find=True))
        _refused(code, stdout, err, WHY_DRAFTS_FIND)


def case_release_drafts_read_by_docs_write(tmp):
    """docs-write.md's two programs that read release-drafts' prints, each run from the command's own bytes, its
    arguments in the command's order, over what release-drafts printed: unit test 9's over a --title --find print, and
    Phase 5's over the body call's, given the named files and then the found. Of the files the unit names one holds the
    version, two lack it and are doubted at heading, for a date and for a v, and one is absent; of the others one is
    found, one is doubted since its blob is lacking, and one is counted in outside. Each program takes its print, and
    the first gives on each member as release-drafts printed it. A forged print is refused: one doubting a named file
    at heading that holds the version, or one lacking it by another reason; and a body call's that leaves out a lacking
    file the held print has, or names a file that was not given."""
    dated, vee, gone, lost = ("specifications/P-%s/release-notes.md" % k for k in ("dated", "v", "gone", "lost"))
    specs, oid = _drafts_repo(tmp, {
        RD_A: RD_24A, RD_B: RD_24B, dated: RD_24A.replace("# 2.4", "# 2.4 — 2026-12-01"),
        vee: RD_24A.replace("# 2.4", "# v2.4"), lost: "# 2.4\n\n## Fixes\n\nNobody can read it.\n",
        "specifications/a b/release-notes.md": RD_24B})
    blob = _fx(specs, "rev-parse", oid + ":" + lost).strip()
    os.remove(os.path.join(specs, ".git", "objects", blob[:2], blob[2:]))
    title, body = (os.path.join(tmp, "release-%s.json" % k) for k in ("title", "body"))
    first = _dv_program("' '<the exit release-drafts printed>' '<scratch>/<unit id>/release-title.json' '<version>' "
                        "'<path>' …", DW_PATH)
    second = _dv_program("' '<scratch>/<unit id>/release-body.json' '<scratch>/<unit id>/release-title.json' '<k>' "
                         "'<path>' …", DW_PATH)

    def put(path, held):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(held, fh)

    def read(program, *args):
        """(the exit of `program` over `args`, the JSON it printed)."""
        ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", program, *args], capture_output=True,
                             stdin=subprocess.DEVNULL, timeout=60)
        return ran.returncode, _obj(ran.stdout.decode("ascii"))
    named = [dated, RD_A, vee, gone]
    shown = _drafts_ok(specs, oid, *named, title="2.4", find=True)
    _eq([shown[k] for k in ("files", "lacking", "absent", "found", "outside")],
        [[RD_A, RD_B], [dated, vee], [gone], [RD_B], 1], "the --find print")
    doubts = [{"path": p, "reason": r} for p, r in ((dated, "heading"), (vee, "heading"), (lost, "not-read"))]
    _eq(shown["doubtful"], doubts, "the files it doubts")
    for forged, what in (({"path": RD_A, "reason": "heading"}, "a named file that holds the version"),
                         ({"path": vee, "reason": "section"}, "one lacking it, by another reason")):
        put(title, dict(shown, doubtful=[doubts[0], forged, doubts[2]]))
        _eq(read(first, "0", title, "2.4", *named), (1, {"answer": False}), "forged, doubting " + what)
    put(title, shown)
    keys = ("title_index", "major", "files", "lacking", "absent", "sections", "keys_twice", "found", "doubtful",
            "outside")
    _eq(read(first, "0", title, "2.4", *named), (0, {k: shown[k] for k in keys}), "the --find print, taken as it is")

    k, paths = str(shown["title_index"]), named + shown["found"]
    wrote = _drafts_body(tmp, specs, oid, *paths, index=k)[0]
    for forged, want, what in (({"lacking": [vee]}, (1, {"differs": ["lacking"]}), "a lacking file left out"),
                               ({"files": [RD_A, lost]}, (2, {"answer": False}), "a file that was not given")):
        put(body, dict(wrote, **forged))
        _eq(read(second, body, title, k, *paths), want, "a forged body print, " + what)
    put(body, wrote)
    _eq(read(second, body, title, k, *paths), (0, {"sha256": wrote["sha256"], "files": [RD_A, RD_B]}),
        "the body call's print, taken")


def case_release_drafts_unreleased_set_aside(tmp):
    """F6-D2, R14: # Unreleased, in any ASCII case, is in no list and counted nowhere, --title Unreleased gives null
    and its drafts reach no body -- Unreleaſed, its s a long s, which only a Unicode case-fold takes for Unreleased,
    is counted in outside_class (M6); line 1's # Release notes — <PRD> <slug> is the title, set aside, and such a
    line anywhere else is outside the class; a line 1 holding a version is that version."""
    a = (RD_TITLE + "\n# Unreleased\n\n## Fixes\n\n" + _scope_line("PRD-1") + "Fixed unreleased.\n\n"
         "# 1.0\n\n## Fixes\n\n" + _scope_line("PRD-1") + "Fixed released.\n\n"
         "# Release notes — PRD-9 other\n\n# UNRELEASED\n\n## Fixes\n\nFixed loud.\n\n# Unreleaſed\n")
    specs, oid = _drafts_repo(tmp, {RD_A: a, RD_B: "# 2.0\n\n## Fixes\n\nFixed two.\n"})
    got = _drafts_ok(specs, oid, RD_A, title="Unreleased")
    _eq({k: got[k] for k in ("absent", "outside_class", "versions", "title_index")},
        {"absent": [], "outside_class": 2, "versions": [{"heading": "1.0", "files": [RD_A]}], "title_index": None},
        "Unreleased and the title set aside, the second title line and the long s counted")
    _eq(_drafts_ok(specs, oid, RD_A, title="UNRELEASED")["title_index"], None, "in any case")
    _eq(_drafts_body(tmp, specs, oid, RD_A)[1], b"## Fixes\n\nFixed released.\n", "no Unreleased draft in a body")
    _eq(_drafts_ok(specs, oid, RD_B)["versions"], [{"heading": "2.0", "files": [RD_B]}], "a line 1 holding a version")


def case_release_drafts_heading_class(tmp):
    """RF3, R14, and batch 3's final re-check, N-I: a version heading is a level-1 heading whose text, as CommonMark
    0.31.2 reads an ATX heading's content, is in VERSION: # v1.24.0 and # 1.24.0 followed by a space and a tab are in,
    and so are a closing # run after a space, a tab after the #, two spaces after it and a heading indented up to
    three spaces, each read and its drafts in its body (fixture b); # 1.24.0 — 2026-12-01, # 4.4# and a 65-character text are
    counted, never printed, and # unreleased ##, Unreleased once its closing run is stripped, is counted nowhere. A
    section is a level-2 heading whose text is one of the three, indented or closed by a #
    run, and #2.0, with no space after its #, is no heading but a draft's text. BL's VERSION pattern equals
    backlog-run.md section 3's VERSION bullet and its class program's version entry, each read from the reference
    itself, and that program, run from the reference's bytes, holds a value to the class as BL does."""
    long = "7" * 65
    a = (RD_TITLE + "\n# v1.24.0\n\n## Fixes\n\nFixed a.\n\n# 1.24.0 \t\n\n## Fixes\n\nFixed b.\n\n"
         "# unreleased ##\n\n## Fixes\n\nFixed u.\n\n# 1.24.0 — 2026-12-01\n\n## Fixes\n\nFixed c.\n\n# 8.8 #\n\n#\t9.9\n\n#  6.6\n\n  # 5.5\n\n# 4.4#\n\n# "
         + long + "\n")
    specs, oid = _drafts_repo(tmp, {RD_A: a})
    code, out, err = _drafts(specs, oid, RD_A)
    _eq((code, err), (0, ""), "exit 0")
    _eq(_obj(out), {"absent": [], "outside_class": 3,
                    "versions": [{"heading": h, "files": [RD_A]} for h in ("v1.24.0", "1.24.0", "8.8", "9.9", "6.6",
                                                                            "5.5")]},
        "six in the class, three counted")
    for text in ("2026-12-01", "4.4", long):
        _true(text not in out, "%s is never printed" % text)
    b = (RD_TITLE + "\n# 1.0\n\n## Fixes\n\nFixed a.\n#2.0\n\n # 2.0\n\n ## Fixes\n\nFixed b.\n\n#\t3.0\n\n"
         "## Fixes ##\n\nFixed c.\n\n# 4.0 #\n\n##\tFeature updates  ###  \n\nFixed d.\n\n#  5.0\n\n## Fixes\n\nFixed e.\n")
    specs, oid = _drafts_repo(tmp, {RD_B: b}, name="specs-heading-text")
    _eq(_drafts_ok(specs, oid, RD_B)["versions"],
        [{"heading": h, "files": [RD_B]} for h in ("1.0", "2.0", "3.0", "4.0", "5.0")],
        "an indented heading, a tab after the #, a closing # run and two spaces after the # each a version, #2.0 none")
    for k, want in enumerate((b"## Fixes\n\nFixed a.\n#2.0\n", b"## Fixes\n\nFixed b.\n", b"## Fixes\n\nFixed c.\n",
                              b"## Feature updates\n\nFixed d.\n", b"## Fixes\n\nFixed e.\n"), 1):
        _eq(_drafts_body(tmp, specs, oid, RD_B, index=k)[1], want, "version %d's body, its section read" % k)
    _eq(VERSION_RE.pattern, "[A-Za-z0-9][A-Za-z0-9._+-]{0,63}", "BL's VERSION, F6-D2's")
    _true(VERSION_RE.flags & re.ASCII, "BL's VERSION is ASCII")
    with open(BR_PATH, encoding="utf-8") as fh:
        br = fh.read()
    sec = br[br.index("\n## 3. "):br.index("\n## 4. ")]
    _eq(sec.count("\n- `VERSION` `^" + VERSION_RE.pattern + "$`"), 1, "section 3's VERSION bullet")
    _eq(sec.count('"version": r"' + VERSION_RE.pattern + '"'), 1, "the class program's version entry")
    program = sec.split(INLINE_LEAD, 1)[1].split("' '<class>' '<value>'", 1)[0]
    _true(program.isascii(), "the class program is ASCII")
    for value in ("1.24.0", "v2", "2026.12", "2.0.0-rc.1", "1+build.5", "Unreleased", "9" * 64, "9" * 65,
                  "1.24.0 — 2026-12-01", "-1", "1.0 ", "Release 1.2", "١.٢", ".1", "1/2"):
        ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", program, "version", value], capture_output=True,
                             stdin=subprocess.DEVNULL, timeout=60)
        _eq(ran.returncode, 0 if VERSION_RE.fullmatch(value) else 1, "the class program on %r" % value)


def case_release_drafts_body_sections(tmp):
    """F6-D3: the body holds the three sections in the release-note-types reference's order, each only where a
    draft is filed under it, a section that holds none in every file left out; each section's drafts in --path's
    order and then file order, a blank line before each and before each section but the first; no version heading
    and no title line. A version heading a file holds twice gives the drafts under both, in file order."""
    a = (RD_TITLE + "\n# 1.0\n\n## Fixes\n\n" + _scope_line("PRD-1") + "Fixed a.\n\n## Feature updates\n\n"
         "## Breaking changes\n\n" + _scope_lines("PRD-3") + "**Category:** API\n\n### Gone\n\nThe old call is gone.\n"
         "\n\n# 2.0\n\n## Feature updates\n\n" + _scope_line("PRD-1") + "Later.\n\n"
         "# 1.0\n\n## Fixes\n\n" + _scope_line("PRD-4") + "Fixed a, under the heading again.\n")
    b = "# Release notes — PRD-2 slug\n\n# 1.0\n\n## Fixes\n\n" + _scope_line("PRD-2") + "Fixed b.\n"
    specs, oid = _drafts_repo(tmp, {RD_A: a, RD_B: b})
    got, body = _drafts_body(tmp, specs, oid, RD_B, RD_A)
    _eq(body, b"## Breaking changes\n\n**Category:** API\n\n### Gone\n\nThe old call is gone.\n\n"
              b"## Fixes\n\nFixed b.\n\nFixed a.\n\nFixed a, under the heading again.\n", "the body")
    _eq({k: got[k] for k in RD_ENTRY}, {"files": [RD_B, RD_A], "lacking": [], "keys_twice": [],
                                        "sections": {"Breaking changes": 1, "Feature updates": 0, "Fixes": 3}},
        "the counts")
    got, body = _drafts_body(tmp, specs, oid, RD_B, RD_A, index=2)
    _eq((body, got["files"], got["lacking"]), (b"## Feature updates\n\nLater.\n", [RD_A], [RD_B]), "the other version")


def case_release_drafts_scope_and_superseded(tmp):
    """F6-D3: no scope comment reaches the body, in either form; a superseded note is left out from its
    <!-- superseded by line up to the scope comment after its own, the next marker line, or the next ## or #
    heading, two markers stacked over one note and a marker over a draft with no scope line among them; its text is
    on no page, and its key counts toward no keys_twice. A scope comment reached from a marker across a line that is
    not blank is no note's own: that note stands (I1). A scope comment and a marker each open past up to three
    spaces too (M3). A marker of two lines is one comment, to its -->, its own scope comment reached from that last
    line, so the note it marks stays off the page (N1)."""
    a = (RD_TITLE + "\n# 1.0\n\n## Feature updates\n\n"
         + _scope_lines("PRD-1") + "**Category:** A\n\n### Kept one\n\nKept prose one.\n\n"
         + RD_SUPERSEDED + _scope_lines("PRD-1") + "**Category:** B\n\n### Gone one\n\nSUPERSEDED one.\n\n"
         + _scope_line("PRD-3") + "**Category:** C\n\n### Kept two\n\nKept prose two.\n\n"
         + RD_SUPERSEDED + _scope_line("PRD-4") + "SUPERSEDED two.\n\n"
         "## Fixes\n\n" + _scope_line("PRD-5") + "Fixed kept.\n\n"
         + RD_SUPERSEDED + RD_SUPERSEDED.replace("02", "03") + _scope_lines("PRD-6") + "SUPERSEDED three.\n\n"
         "# 2.0\n\n## Fixes\n\n" + RD_SUPERSEDED + "SUPERSEDED four, a draft with no scope line.\n\n"
         "## Breaking changes\n\nBreaking later.\n\n"
         "# 3.0\n\n## Fixes\n\n" + RD_SUPERSEDED + "SUPERSEDED five, a draft with no scope line.\n\n"
         + _scope_line("PRD-7") + "Fixed live, after it.\n\n"
         "  " + RD_SUPERSEDED + "   " + _scope_lines("PRD-8") + "SUPERSEDED six, under indented comments.\n\n"
         "   " + _scope_line("PRD-9") + "Fixed under an indented scope comment.\n\n"
         "# 4.0\n\n## Fixes\n\n<!-- superseded by the note under ## Fixes,\n2026-12-02 -->\n" + _scope_lines("PRD-1")
         + "SUPERSEDED seven, under a marker of two lines.\n\n" + _scope_line("PRD-1") + "Fixed, the new claim.\n")
    specs, oid = _drafts_repo(tmp, {RD_A: a})
    got, body = _drafts_body(tmp, specs, oid, RD_A)
    _eq(body, b"## Feature updates\n\n**Category:** A\n\n### Kept one\n\nKept prose one.\n\n"
              b"**Category:** C\n\n### Kept two\n\nKept prose two.\n\n## Fixes\n\nFixed kept.\n", "version 1.0's body")
    _eq((got["sections"], got["keys_twice"]), ({"Breaking changes": 0, "Feature updates": 2, "Fixes": 1}, []),
        "the superseded notes counted nowhere")
    got, body = _drafts_body(tmp, specs, oid, RD_A, index=2)
    _eq((body, got["sections"]),
        (b"## Breaking changes\n\nBreaking later.\n", dict(RD_NONE, **{"Breaking changes": 1})),
        "a marker over a draft with no scope line, to the next ## heading")
    for text in (b"release-note scope", b"superseded", b"SUPERSEDED"):
        _true(text not in body, "%r is on no page" % text)
    got, body = _drafts_body(tmp, specs, oid, RD_A, index=3)
    _eq((body, got["sections"], got["keys_twice"]),
        (b"## Fixes\n\nFixed live, after it.\n\nFixed under an indented scope comment.\n",
         dict(RD_NONE, Fixes=2), []), "the live note after a scope-less superseded one, and the indented comments")
    for text in (b"release-note scope", b"superseded", b"SUPERSEDED", b"read:"):
        _true(text not in body, "%r is on no page" % text)
    got, body = _drafts_body(tmp, specs, oid, RD_A, index=4)
    _eq((body, got["sections"], got["keys_twice"]),
        (b"## Fixes\n\nFixed, the new claim.\n", dict(RD_NONE, Fixes=1), []),
        "a marker of two lines: the note it marks off the page, its key counted once")


def case_release_drafts_legacy_kept(tmp):
    """F6-D3: a legacy draft with no scope line is kept as the section holds it -- a section holding no scope
    comment whole, and the text before a section's first scope comment -- each counted one draft."""
    a = (RD_TITLE + "\n# 1.0\n\n## Feature updates\n\n**Category:** Old\n\n### Legacy title\n\n"
         "Legacy prose,\nwrapped.\n\n## Fixes\n\nFixed legacy one.\n\n   Fixed legacy two, indented.\n\n"
         + _scope_line("PRD-1") + "Fixed new.\n")
    specs, oid = _drafts_repo(tmp, {RD_A: a})
    got, body = _drafts_body(tmp, specs, oid, RD_A)
    _eq(body, b"## Feature updates\n\n**Category:** Old\n\n### Legacy title\n\nLegacy prose,\nwrapped.\n\n"
              b"## Fixes\n\nFixed legacy one.\n\n   Fixed legacy two, indented.\n\nFixed new.\n", "the body")
    _eq(got["sections"], {"Breaking changes": 0, "Feature updates": 1, "Fixes": 2}, "the counts")


def case_release_drafts_keys_twice(tmp):
    """F6-D3: one key's scope comment twice under the version keeps both drafts, and keys_twice names it, by first
    appearance in the body's order -- across sections and files alike; a key outside the key class is never named;
    a key twice under another version is not this one's."""
    a = (RD_TITLE + "\n# 1.0\n\n## Feature updates\n\n" + _scope_lines("PRD-2") + "**Category:** X\n\n### T\n\nP.\n\n"
         "## Fixes\n\n" + _scope_line("PRD-1") + "Fixed a.\n\n" + _scope_lines("PRD-1", "2026-12-05") + "Fixed b.\n\n"
         + _scope_line("prd-lower") + "Fixed c.\n\n" + _scope_line("prd-lower") + "Fixed d.\n\n"
         "# 2.0\n\n## Fixes\n\n" + _scope_line("PRD-3") + "Fixed e.\n")
    b = ("# Release notes — PRD-2 slug\n\n# 1.0\n\n## Fixes\n\n" + _scope_line("PRD-2") + "Fixed f.\n\n"
         "# 2.0\n\n## Fixes\n\n" + _scope_line("PRD-3") + "Fixed g.\n")
    specs, oid = _drafts_repo(tmp, {RD_A: a, RD_B: b})
    got, body = _drafts_body(tmp, specs, oid, RD_A, RD_B)
    _eq(got["keys_twice"], ["PRD-2", "PRD-1"], "the keys drafted twice, in the body's order")
    _eq(got["sections"], {"Breaking changes": 0, "Feature updates": 1, "Fixes": 5}, "every draft kept")
    _eq(body, b"## Feature updates\n\n**Category:** X\n\n### T\n\nP.\n\n"
              b"## Fixes\n\nFixed a.\n\nFixed b.\n\nFixed c.\n\nFixed d.\n\nFixed f.\n", "both drafts of each key")
    _eq(_drafts_ok(specs, oid, RD_A, RD_B, title="1.0")["keys_twice"], ["PRD-2", "PRD-1"], "--title prints them too")
    _eq(_drafts_ok(specs, oid, RD_A, RD_B, title="2.0")["keys_twice"], ["PRD-3"], "the other version's")
    c = ("# 1.0\n\n## Fixes\n\n" + _scope_line("PRD-7") + "Fixed h.\n\n" + _scope_line("PRD-7") + "Fixed i.\n\n"
         "## Breaking changes\n\n" + _scope_line("PRD-8") + "Broke j.\n\n" + _scope_line("PRD-8") + "Broke k.\n")
    specs2, oid2 = _drafts_repo(tmp, {RD_A: c}, name="specs-order")
    got2, body2 = _drafts_body(tmp, specs2, oid2, RD_A)
    _eq(got2["keys_twice"], ["PRD-8", "PRD-7"], "the body's section order, not the file's")
    _eq(body2, b"## Breaking changes\n\nBroke j.\n\nBroke k.\n\n## Fixes\n\nFixed h.\n\nFixed i.\n", "RNT's order")


def case_release_drafts_bytes_exact(tmp):
    """F6-D3, F6-D4: the body is the drafts' bytes: a non-ASCII character, a fenced block holding a #, a ## and a
    #### line, a scope comment and a marker line -- in backticks, and in tildes a shorter run inside -- and CRLF all
    survive byte for byte, none read as a heading or a comment; a last line with no line feed gains one; sha256 is
    the body's, and stdout holds none of its text."""
    draft = ("**Category:** Ünïcödé\r\n\r\n### Привет — 日本 ✓\r\n\r\nSee:\r\n\r\n```text\r\n# 9.9\r\n## Notes\r\n"
             "#### Deep\r\n<!-- release-note scope: PRD-9 2026-12-01 -->\r\n<!-- superseded by x -->\r\n```\r\n\r\n"
             "~~~~\r\n# 8.8\r\n~~~\r\n~~~~~\r\n\r\nAfter.\r\n")
    a = ("# Release notes — PRD-1 slug\r\n\r\n# 1.0\r\n\r\n## Feature updates\r\n\r\n"
         + _scope_lines("PRD-1").replace("\n", "\r\n") + draft).encode("utf-8")
    b = "# 1.0\n\n## Fixes\n\nFixed — no line feed at the end.".encode("utf-8")
    specs, oid = _drafts_repo(tmp, {RD_A: a, RD_B: b})
    _eq(_drafts_ok(specs, oid, RD_A, RD_B)["versions"], [{"heading": "1.0", "files": [RD_A, RD_B]}],
        "no heading inside a fence is a version")
    got, body = _drafts_body(tmp, specs, oid, RD_A, RD_B)
    _eq(body, b"## Feature updates\n\n" + draft.encode("utf-8") + b"\n## Fixes\n\n"
              + "Fixed — no line feed at the end.\n".encode("utf-8"), "byte for byte")
    _eq(got["sections"], {"Breaking changes": 0, "Feature updates": 1, "Fixes": 1}, "one draft each")
    d = tempfile.mkdtemp(dir=tmp)
    code, out, err = _drafts(specs, oid, RD_A, RD_B, index=1, out=os.path.join(d, "release-body.md"))
    _eq((code, err), (0, ""), "exit 0")
    for text in ("Привет", "\\u041f", "Category", "After"):
        _true(text not in out, "%s is not printed" % text)


def case_release_drafts_outline_refused(tmp):
    """F6-D4: a file out of release-notes' outline is exit 3, outline, with its first such line and the reason, for
    the listing, --title and the body call alike, nothing written: a ## heading that is none of the three, under a
    version or under Unreleased (section); text, a ## heading or a fence before the first version heading
    (before-version); a heading below ### in a section, indented too (level); text or a ### heading under a version
    outside a section (version-text); a fence left open (fence); a scope comment or a marker not closed before the
    next heading or the file's end, or either with text after its --> (comment); a line a merge left, <<<<<<< or
    >>>>>>> (conflict); a heading inside a raw HTML block (html); a scope comment's or a
    marker's first line inside a list item or a block quote, in either form, at that line (nested). The first file in
    --path's order so refused is named. And docs-write.md's program reading this print, unit test 9's, admits each
    reason of OUTLINE_REASONS and FILE_REASONS and no other, so no refusal reaches it as a print it cannot read."""
    F, H, S, SUP, V1, V2, R = _drafts_names()
    NESTED = [
     (H + S("PRD-1") + "- a\n  " + S("PRD-2") + "  b\n", 9, "nested"),
     (H + S("PRD-1") + "> " + SUP + "> old\n", 8, "nested"),
     (H + "- " + S("PRD-1") + "x\n", 7, "nested"),
     (H + "1. <!-- release-note scope: PRD-1 2026-12-01\n   stage: dev\n   -->\n", 7, "nested"),
    ]
    seen = set()
    for i, (data, line, reason) in enumerate([
            (RD_TITLE + "\n# 1.0\n\n## Notes\n\nText.\n", 5, "section"),
            (RD_TITLE + "\n# Unreleased\n\n## Notes\n", 5, "section"),
            (RD_TITLE + "Intro text.\n\n# 1.0\n", 2, "before-version"),
            (RD_TITLE + "\n## Fixes\n\nFixed.\n", 3, "before-version"),
            ("\n\n```\n# 1.0\n```\n", 3, "before-version"),
            (RD_TITLE + "\n# 1.0\n\n## Fixes\n\n#### Deep\n", 7, "level"),
            (RD_TITLE + "\n# 1.0\n\n## Fixes\n\n   ##### Deeper, indented\n", 7, "level"),
            (RD_TITLE + "\n# 1.0\n\nLoose text.\n\n## Fixes\n", 5, "version-text"),
            (RD_TITLE + "\n# 1.0\n\n### A title outside a section\n", 5, "version-text"),
            (RD_TITLE + "\n# 1.0\n\n## Fixes\n\nFixed.\n\n```\n# 2.0\n", 9, "fence"),
            (RD_TITLE + "\n# 1.0\n\n## Fixes\n\n<!-- release-note scope: PRD-1 2026-12-01\nstage: dev\n\n"
             "## Feature updates\n-->\nX\n", 7, "comment"),
            (RD_TITLE + "\n# 1.0\n\n## Fixes\n\n<!-- release-note scope: PRD-1 2026-12-01\nstage: dev\n", 7,
             "comment"),
            (RD_TITLE + "\n# 1.0\n\n## Fixes\n\n<!-- superseded by the note under\n\n## Feature updates\n", 7,
             "comment"),
            (RD_TITLE + "\n# 1.0\n\n## Fixes\n\n<pre>\n# 2.0\n</pre>\n", 7, "html"),
            # E9-5: a merge's markers, in a section, about a heading and before any section
            (H + S("PRD-1") + "Text one.\n<<<<<<< HEAD\nTwo.\n=======\nThree.\n>>>>>>> docs/x\n", 9, "conflict"),
            (H + S("PRD-1") + "Text one.\n>>>>>>> docs/x\n", 9, "conflict"),
            (H + "- a\n\n  ```\n<<<<<<<\n", 10, "conflict"),  # the fence ends with its list item
            (RD_TITLE + "\n# 1.0\n\n<<<<<<< HEAD\n## Fixes\n", 5, "conflict"),
            ("<<<<<<< HEAD\n# 1.0\n", 1, "conflict"),
            # E9-7: text after the --> of a scope comment, in either form, or of a marker, which would leave the live note
            # after it off the page too
            (H + SUP.rstrip("\n") + " Old text.\n\n" + S("PRD-1") + "Fixed a.\n", 7, "comment"),
            (H + "<!-- release-note scope: PRD-1 2026-12-01 --> Fixed a.\n\nMore.\n", 7, "comment"),
            (H + "<!-- release-note scope: PRD-1 2026-12-01\nstage: dev -->\tFixed a.\n", 8, "comment"),
            (H + "   " + S("PRD-1").rstrip("\n") + "<!-- x -->\n", 7, "comment")] + NESTED):
        specs, oid = _drafts_repo(tmp, {RD_A: data}, name="specs%d" % i)
        _drafts_refused(tmp, specs, oid, [RD_A], {"refused": "outline", "path": RD_A, "line": line, "reason": reason})
        seen.add(reason)
    _eq(seen, set(OUTLINE_REASONS), "every reason")
    good = RD_TITLE + "\n# 1.0\n\n## Fixes\n\nFixed.\n"
    specs, oid = _drafts_repo(tmp, {RD_A: good, RD_B: RD_TITLE + "\n# 1.0\n\n## Notes\n",
                                    RD_C: RD_TITLE + "Intro.\n"}, name="specs-two")
    _drafts_refused(tmp, specs, oid, [RD_A, RD_B, RD_C],
                    {"refused": "outline", "path": RD_B, "line": 5, "reason": "section"})
    _drafts_refused(tmp, specs, oid, [RD_C, RD_B], {"refused": "outline", "path": RD_C, "line": 2,
                                                    "reason": "before-version"})
    with open(DW_PATH, encoding="utf-8") as fh:
        held = re.findall(r'r == "(outline|file)" and .*?d\.get\("reason"\) in \(([^)]*)\)', fh.read())
    _eq(sorted((k, tuple(re.findall(r'"([^"]*)"', v))) for k, v in held),
        [("file", FILE_REASONS), ("outline", OUTLINE_REASONS)], "docs-write.md's program admits every reason, alone")


def case_release_drafts_left_alone(tmp):
    """E9-5, E9-7, E9-8: a merge's marker inside a fence, a run of six or eight, one indented, one directly before other
    text, and a line of = under a paragraph are draft text; spaces and tabs after a scope comment's --> are taken; and a
    byte order mark before the file's title, or before a version heading, is no part of the line."""
    F, H, S, SUP, V1, V2, R = _drafts_names()
    kept = ("```\n<<<<<<< HEAD\n=======\n>>>>>>> x\n```\n\n<<<<<< six\n<<<<<<<< eight\n <<<<<<< indented\n<<<<<<<a\n\n"
            "A title\n=======\n")
    data = (H + S("PRD-1").rstrip("\n") + "  \t\n" + kept + "\n" + SUP.rstrip("\n") + "\t\n" + S("PRD-2")
            + "Old.\n\n" + S("PRD-3") + "Fixed b.\n")
    specs, oid, paths = _drafts_files(tmp, "specs-kept", [data, "\ufeff" + data, "\ufeff# 1.0\n\n## Fixes\n\nFixed c.\n"])
    for path in paths[:2]:
        _drafts_body_is(tmp, specs, oid, [path], "## Fixes\n\n" + kept + "\nFixed b.\n", {"Fixes": 2}, path)
    _drafts_body_is(tmp, specs, oid, [paths[2]], "## Fixes\n\nFixed c.\n", {"Fixes": 1}, "a version heading on line 1")


def case_release_drafts_html_comment(tmp):
    """Batch 3's final review, M2: in a section, outside a fence, a line opening, past at most three spaces, with <!--
    that is neither a scope comment's nor a marker's first line and holds no --> is exit 3, outline, comment, at that
    line, for the listing, --title and the body call alike, nothing written, whatever line closes the comment it opens
    -- so no # line inside it is read as a version heading and no text it hides reaches a page: the review's fixture h9,
    its comment holding # 2.0, ## Fixes and text; an indented one closed on a later line; and one in Unreleased's part;
    and, at any depth (F9-D3), one in a list item's or a block quote's content, which its container ends before its -->,
    refused even where its --> comes first, the accepted over-refusal, as is one opening inside another raw HTML block,
    at the top level or in an item, which CommonMark reads as that block's text. A line holding --> -- a whole comment
    at column 0, indented or after text, or <!-->, which CommonMark closes on its line too -- is draft text, on the page
    byte for byte, as is a <!-- line inside a fence, and a whole comment in a list item."""
    F, H, S, SUP, V1, V2, R = _drafts_names()
    COMMENT = [
     (H + S("PRD-1") + "- a\n  <!-- a note\n  -->\n", 9),  # closed inside its item: the accepted over-refusal
     (H + S("PRD-1") + "1.  a\n\n    <!-- a note\n    -->\n", 10),  # b3: read
     (H + S("PRD-1") + "> <!-- a note\n> -->\n", 8),  # b3: read
     # Task 4.7b's review (X100): inside another raw HTML block, the accepted over-refusal, which no reader shares
     (H + S("PRD-1") + "<div>\n<!-- a note\n-->\n", 9),
     (H + S("PRD-1") + "- <div>\n  <!-- a note\n  -->\n", 9),  # and in an item
    ]
    h9 = "# 1.0\n\n## Fixes\n\nSetext\n======\n\n<!--\n# 2.0\n\n## Fixes\n\nhidden\n-->\n"
    for i, (data, line) in enumerate([
            (h9, 8),
            (RD_TITLE + "\n# 1.0\n\n## Fixes\n\nFixed a.\n\n   <!-- a note\nrunning on -->\n", 9),
            (RD_TITLE + "\n# Unreleased\n\n## Fixes\n\n<!-- a note\n", 7)] + COMMENT):
        specs, oid = _drafts_repo(tmp, {RD_A: data}, name="specs-comment%d" % i)
        _drafts_refused(tmp, specs, oid, [RD_A],
                        {"refused": "outline", "path": RD_A, "line": line, "reason": "comment"})
    draft = ("Fixed a. <!-- after text -->\n\n<!-- note -->\n\n   <!-- an indented note -->\n\n<!-->\n\n"
             "```html\n<!-- in a fence\n# 9.9\n```\n\nFixed b.\n")
    specs, oid = _drafts_repo(tmp, {RD_A: RD_TITLE + "\n# 1.0\n\n## Fixes\n\n" + _scope_line("PRD-1") + draft},
                              name="specs-comment-kept")
    _eq(_drafts_ok(specs, oid, RD_A)["versions"], [{"heading": "1.0", "files": [RD_A]}], "no heading in a fence")
    got, body = _drafts_body(tmp, specs, oid, RD_A)
    _eq((body, got["sections"]), (b"## Fixes\n\n" + draft.encode("utf-8"), dict(RD_NONE, Fixes=1)),
        "a whole comment on its line kept, byte for byte")
    specs, oid, (path,) = _drafts_files(tmp, "specs-comment-item",
                                        [H + S("PRD-1") + "- a <!-- after text -->\n- <!-- a note -->\n"])
    _drafts_body_is(tmp, specs, oid, [path], "## Fixes\n\n- a <!-- after text -->\n- <!-- a note -->\n", {"Fixes": 1},
                    "a whole comment in a list item")


def case_release_drafts_html_block(tmp):
    """Batch 3's final review, part 2: in a section, a raw HTML block of CommonMark 0.31.2 other than a comment is
    exit 3, outline, html, at its first line, for the listing, --title and the body call alike, nothing written, where
    a heading falls inside it -- type 1 to its </pre>, in any letter case, 3 to its ?>, 4 to its >, 5 to its ]]>,
    across blank lines, and 6 and 7 to the line before a blank one, type 7 after a fence's closing line too, and
    opened by a whole open tag of type 1's names, <pre/> or <script/>, which markdown-it-py reads as a block -- since
    CommonMark reads the heading as the block's text and the outline would split a version, or a section, at it;
    where a scope comment's or a marker's first line falls inside it, since CommonMark reads that as the block's text
    too, and the marker would leave the block's end off the page; and where a type 1, 3, 4 or 5 block is open at the
    file's end, which would run on into the page after it, the next section's heading among it. Unreleased's part is
    held to it too. A block holding none of those is draft text, on the page byte for byte: one across a blank line,
    one holding # lines that are no heading, one closed on its first line, before a heading, and one a blank line
    ends, before a version's heading. A whole tag alone after a paragraph's line opens no block, and no fence opens
    inside a block. Each rule holds in a list item's or a block quote's content too (F9-D3): a block there holding a
    heading or a scope comment's first line, a type 1 block open at the file's end in a quote, and one of type 1 or 3
    to 5 that its list item or block quote ends before its end condition are refused, at the block's first line, and
    a block a list item holds across a blank line, and a type 1 block closed in its quote, are read."""
    F, H, S, SUP, V1, V2, R = _drafts_names()
    HTML = [
     (H + S("PRD-1") + "- <div>\n  # 2.0\n", 8),
     (H + S("PRD-1") + "> <div>\n> " + S("PRD-2"), 8),
     (H + S("PRD-1") + "> <pre>\n> x\n", 8),  # type 1 open at the file's end in a quote
     (H + S("PRD-1") + "- <script>\n  x\n" + S("PRD-2") + "Fixed b.\n", 8),  # ended by its item
     (H + S("PRD-1") + "> <textarea>\n\nFixed b.\n", 8),  # ended by the quote's end
    ]
    for i, (data, line) in enumerate((
            ("<pre>\n# 2.0\n\n## Fixes\n\nhidden\n</pre>\n", 7),
            ("Text.\n\n<PRE class=\"x\">\n## Feature updates\n</Pre>\n", 9),
            ("<?x\n# 2.0\n\n## Fixes\n\nhidden\n?>\n", 7),
            ("<!DOCTYPE\n# 2.0\n\n## Fixes\n\nhidden\n>\n", 7),
            ("<![CDATA[\n# 2.0\n\n## Fixes\n\nhidden\n]]>\n", 7),
            ("<div>\n# 2.0\n## Fixes\nhidden\n</div>\n", 7),
            ("   </Details>\n### A title\n", 7),
            ("<custom-tag>\n# 2.0\n## Fixes\nhidden\n</custom-tag>\n", 7),
            ("</pre>\n### A title\n", 7),
            ("<pre/>\n### Refused\n", 7),
            ("<script/>\n# 2.0\n\n## Fixes\n\nx\n", 7),
            ("```\ncode\n```\n<custom-tag data-x='1'/>\n### A title\n", 10),
            ("<pre>\n" + RD_SUPERSEDED + "old\n</pre>\n\n" + _scope_line("PRD-1") + "new\n", 7),
            ("<div>\n" + _scope_line("PRD-1") + "Fixed a.\n", 7),
            ("Fixed b.\n\n<script>\nopen\n", 9))):
        specs, oid = _drafts_repo(tmp, {RD_A: RD_TITLE + "\n# 1.0\n\n## Fixes\n\n" + data}, name="specs-html%d" % i)
        _drafts_refused(tmp, specs, oid, [RD_A], {"refused": "outline", "path": RD_A, "line": line, "reason": "html"})
    specs, oid = _drafts_repo(tmp, {RD_A: RD_TITLE + "\n# Unreleased\n\n## Fixes\n\n<div>\n# 2.0\n"},
                              name="specs-html-unreleased")
    _drafts_refused(tmp, specs, oid, [RD_A], {"refused": "outline", "path": RD_A, "line": 7, "reason": "html"})
    draft = ("<details>\n<summary>More</summary>\n\nText.\n\n</details>\n\n<pre>\n#include <stdio.h>\n#!/bin/sh\n\n"
             "</pre>\n\n<!DOCTYPE html>\n<script>a()</script>\n### A title\n\nFixed a\n<span>\n### Next\n\n"
             "### Kept\n\n<div>\n```\n</div>\n\n<details>\n\n```sh\n# a shell comment\n```\n\n</details>\n")
    specs, oid = _drafts_repo(tmp, {RD_A: RD_TITLE + "\n# 1.0\n\n## Fixes\n\n" + _scope_line("PRD-1") + draft
                                    + "\n<div>\n\n# 2.0\n\n## Fixes\n\nb\n"}, name="specs-html-kept")
    _eq(_drafts_ok(specs, oid, RD_A)["versions"],
        [{"heading": "1.0", "files": [RD_A]}, {"heading": "2.0", "files": [RD_A]}], "a heading after a blank line")
    got, body = _drafts_body(tmp, specs, oid, RD_A)
    _eq((body, got["sections"]), (b"## Fixes\n\n" + draft.encode("utf-8") + b"\n<div>\n", dict(RD_NONE, Fixes=1)),
        "a block holding no heading kept, byte for byte")
    specs, oid, paths = _drafts_files(tmp, "specs-html-nested", [data for data, _ in HTML] + [
        H + S("PRD-1") + "- <details>\n  <summary>x</summary>\n\n  body\n  </details>\n",
        H + S("PRD-1") + "> <pre>\n> x\n> </pre>\n"])
    for path, (_, line) in zip(paths, HTML):
        _drafts_refused(tmp, specs, oid, [path], {"refused": "outline", "path": path, "line": line, "reason": "html"})
    _drafts_body_is(tmp, specs, oid, [paths[-2]], "## Fixes\n\n- <details>\n  <summary>x</summary>\n\n  body\n"
                    "  </details>\n", {"Fixes": 1}, "a block its list item holds across a blank line")
    _drafts_body_is(tmp, specs, oid, [paths[-1]], "## Fixes\n\n> <pre>\n> x\n> </pre>\n", {"Fixes": 1},
                    "a type 1 block closed in its quote")


def case_release_drafts_containers(tmp):
    """F9-D1, F9-D2: a section's lines are read in CommonMark 0.31.2's block structure, its list items and block quotes
    among them (_RdBlocks), and only a line inside no container is an outline item: the review's 44 rule rows -- a list
    item's content column and its continuation, what opens an item, a lazy continuation line, a block quote's > and the
    space after it, tabs, and the leaves --, the blank-line rule's quote index, an inner quote's end among them, TF's c6
    and c7, and a line opening 10,000 block quotes, read with no recursion; R-BQ's five rows, a line blank after its
    block quote markers read as a blank line by the containers below them; and Task 4.7b's review's four, a heading four
    columns in read as text on a paragraph's line and on a lazy one, and in a raw HTML block's content, at the top level
    and in an item; each file's listing, or its refusal at its line. TF's c1, c2, c4 and c8, a fence open at the file's
    end in an item, a tab item and a lazy quote line, and CRLF are read, each body byte for byte; c3's indented fence
    leaves version 2.0 read; and c5's hidden ## Fixes and superseded marker are read where CommonMark shows them. The
    step guard: a fresh _RdBlocks stepped over each of its five texts holds its steps, after each line, to 32 for each
    of the text's characters."""
    F, H, S, SUP, V1, V2, R = _drafts_names()
    ROWS = [  # the review's 44 rule rows: (name, data, want)
     # a list item's content column and its continuation
     ("an item continues at its content column", H + "- a\n  # 2.0\n", V1),
     ("and not one column short of it", H + "- a\n # 2.0\n", V2),
     ("the marker's own indentation counts", H + " - a\n  # 2.0\n", V2),
     ("an ordered marker's width counts", H + "10. a\n   # 2.0\n", V2),
     ("four spaces after the marker are the item's", H + "-    a\n\n  # 2.0\n", V2),
     ("five or more leave the content column at the marker's width plus one", H + "-     a\n  # 2.0\n", V1),
     ("an empty item's content column is the marker's width plus one", H + "-   \n  # 2.0\n", V1),
     ("an empty item ends at a blank line", H + "-\n\n  # 2.0\n", V2),
     ("an item holding a block goes on past a blank line", H + "- a\n\n  # 2.0\n", V1),
     # what opens a list item
     ("a marker needs a space, a tab or the line's end after it", H + "-a\n  # 2.0\n", V2),
     ("an ordered marker holds at most nine digits", H + "1234567890. " + S("PRD-1"), V1),
     ("nine digits open an item", H + "123456789. " + S("PRD-1"), R(7, "nested")),
     ("an ordered item interrupting a paragraph is numbered 1", H + "a\n2. b\n   # 2.0\n", V2),
     ("one numbered 1 interrupts it", H + "a\n1. b\n   # 2.0\n", V1),
     ("an empty item interrupts no paragraph", H + "a\n*\n  # 2.0\n", V2),
     ("a marker four columns in opens no item", H + "    - " + S("PRD-1"), V1),
     ("a thematic break is no list item", H + "* * *\n  # 2.0\n", V2),
     # lazy continuation
     ("a lazy line continues the paragraph and closes nothing", H + "- a\nlazy\n  # 2.0\n", V1),
     ("no lazy line where the leaf is no paragraph", H + "- " + F + "\nx\n  # 2.0\n", V2),
     ("a whole tag alone on a lazy line opens no block", H + "> a\n<custom>\n# 2.0\n", V2),
     ("a setext underline on a lazy line is the paragraph's text", H + "> a\n===\n<custom>\n# 2.0\n", V2),
     # block quotes
     ("a quote's > takes one space after it", H + S("PRD-1") + ">    <!-- a note\n> -->\n", R(8, "comment")),
     ("and one only", H + S("PRD-1") + ">     <!-- a note\n", V1),
     ("a continuing quote's > takes one space too", H + S("PRD-1") + "> a\n>\n>    <!-- a note\n> -->\n",
      R(10, "comment")),
     ("a > four columns in opens no quote", H + S("PRD-1") + "    > <!-- a note\n", V1),
     ("a > four columns in continues no quote", H + S("PRD-1") + "> <div>\n    > # x\n", V1),
     # tabs
     ("a tab is four columns: indented code", H + "\t# 2.0\n", V1),
     ("a tab after a bullet is the item's padding", H + S("PRD-1") + "-\t<!-- a note\n", R(8, "comment")),
     ("two tabs after a bullet leave indented code", H + S("PRD-1") + "-\t\t<!-- a note\n", V1),
     ("a tab after > gives one column to the quote", H + S("PRD-1") + ">\t<!-- a note\n", R(8, "comment")),
     ("two tabs after > leave indented code", H + S("PRD-1") + ">\t\t<!-- a note\n", V1),
     ("a tab stop is every four columns", H + "-\ta\n  # 2.0\n", V2),
     ("a tab the quote's > takes one column of leaves two", H + S("PRD-1") + ">\t   <!-- a note\n", V1),
     ("and one more space after it still opens a block", H + S("PRD-1") + ">\t <!-- a note\n", R(8, "comment")),
     ("a tab after a quote's space runs to the next stop of four", H + S("PRD-1") + "> \t<!-- a note\n",
      R(8, "comment")),
     # leaves
     ("a fence closes on its own character", H + F + "\n~~~\n# 2.0\n" + F + "\n", V1),
     ("a fence's closing line sits past at most three columns", H + F + "\n    " + F + "\n# 2.0\n" + F + "\n", V1),
     ("a backtick fence's info string holds no backtick", H + F + " a`b\n# 2.0\n", V2),
     ("a fence four columns in opens none", H + "    " + F + "\n# 2.0\n", V2),
     ("a heading four columns in is none", H + "    # 2.0\n", V1),
     ("a raw HTML block four columns in is none", H + "    <div>\n# 2.0\n", V2),
     ("indented code interrupts no paragraph", H + "a\n    b\n<custom>\n# 2.0\n", V2),
     ("indented code is no paragraph", H + "    a\n<custom>\n# 2.0\n", R(8, "html")),
     ("a setext underline ends its paragraph", H + "a\n===\n<custom>\n# 2.0\n", R(9, "html")),
    ]
    ROWS += [  # the blank-line rule's quote index: the two survivors of the 44, and the outermost quote's index
     ("a blank line ends a block quote", H + S("PRD-1") + "> <pre>\n\n> </pre>\n", R(8, "html")),  # b3: read
     ("a quote closed earlier leaves no mark on a blank line", H + S("PRD-1") + "> q\n- a\n\n  # 2.0\n", V1),  # b3: V2
     ("an inner quote's end leaves the outer one's index", H + S("PRD-1") + "> > a\n> <pre>\n\n> </pre>\n",
      R(9, "html")),  # b3: read
     ("c6", H + "1. item\n2.\n<br>\n# 2.0\n", R(9, "html")),  # TF's c6; b3: read, V2
     ("c7", H + "- <div>\n  # A note\n\n## Fixes\n", R(7, "html")),  # TF's c7; b3: read
     ("10,000 block quotes on one line", H + S("PRD-1") + "> " * 10000 + "x\n", V1),  # no recursion
    ]
    ROWS += [  # R-BQ: a line blank after its quote markers is a blank line to the containers below them
     ("a fence goes on in its item past a line blank after its quote marker",
      H + "> - " + F + "\n> \n>   <!-- superseded by 2.0 -->\n", V1),  # before R-BQ: R(9, "nested")
     ("an item goes on past a line blank after its quote marker",
      H + "> - " + F + "\n> \n>   a\nb\n2. c\n   # 2.0\n", V2),  # before R-BQ: V1
     ("an empty item ends at a line blank after its quote marker",
      H + "> -\n>   \n>   " + F + "\n>  " + F + "\n> <!-- superseded by 2.0 -->\n", R(11, "nested")),  # before: V1
     ("the next quote down ends at a line blank after the outer one's marker",
      H + "> - > " + F + "\n>\n>   > <!-- superseded by 2.0 -->\n", R(9, "nested")),
     ("a quote closed earlier leaves no index below the outer one",
      H + "> > a\n> - " + F + "\n> \n>   <!-- superseded by 2.0 -->\n", V1),  # before R-BQ: R(10, "nested")
    ]
    ROWS += [  # Task 4.7b's review: the rows its mutants #33 and X99 survived
     ("a heading four columns in on a paragraph's line is its text", H + "a\n    # b\n<custom>\n# 2.0\n", V2),
     ("and on a lazy line", H + "> a\n    # b\n<custom>\n# 2.0\n", V2),
     ("a heading four columns into a raw HTML block is its text", H + S("PRD-1") + "<div>\n    # 2.0\n", V1),
     ("four columns past its item's content too", H + S("PRD-1") + "- <div>\n      # 2.0\n", V1),
    ]
    READ = [  # (name, data, body): listing V1, body exact, Fixes 1
     ("c1", H + "- " + F + "\n  # 2.0\n  " + F + "\n",  # b3: version-text at 9
      "## Fixes\n\n- " + F + "\n  # 2.0\n  " + F + "\n"),
     ("c2", H + "- " + F + "sh\n  ls\n  " + F + "\n",  # b3: fence at 9
      "## Fixes\n\n- " + F + "sh\n  ls\n  " + F + "\n"),
     ("c4", H + "- item\n\n  " + F + "\n  x\n" + F + "\n# 2.0\n" + F + "\n",  # b3: version-text at 13
      "## Fixes\n\n- item\n\n  " + F + "\n  x\n" + F + "\n# 2.0\n" + F + "\n"),
     ("c8", H + S("PRD-1") + "- a\n  ## Fixes\n\n  #### Deep\n> # 2.0\n",  # b3: level at 11
      "## Fixes\n\n- a\n  ## Fixes\n\n  #### Deep\n> # 2.0\n"),
     ("a fence open at the file's end in an item", H + S("PRD-1") + "- a\n  " + F + "\n  x\n",  # b3: fence at 9
      "## Fixes\n\n- a\n  " + F + "\n  x\n"),
     ("a tab item and a lazy quote line", H + S("PRD-1") + "-\ta\n\n\tb\n> a\nlazy\n",
      "## Fixes\n\n-\ta\n\n\tb\n> a\nlazy\n"),
     # b3: version-text at 10
     ("CRLF", H + S("PRD-1") + "- " + F + "sh\r\n  # 2.0\r\n  " + F + "\r\n> <!-- a note -->\r\n",
      "## Fixes\n\n- " + F + "sh\r\n  # 2.0\r\n  " + F + "\r\n> <!-- a note -->\r\n"),
    ]
    C3 = H + "- item\n  " + F + "\n# 2.0\n\n## Fixes\n\nb\n"  # TF's c3; b3: fence at 8
    C5 = (RD_TITLE + "\n# 1.0\n\n## Feature updates\n\n" + S("PRD-1") + "- " + F + "sh\n  ls\n  " + F
          + "\n\n## Fixes\n\n" + SUP + "old\n" + S("PRD-2") + "Fixed b.\n\n" + F + "\nc\n" + F + "\n"
          + S("PRD-3") + "- " + F + "sh\n  ls\n  " + F + "\n")
    GUARD = ["- + " * 2000 + "x", "- + " * 1000 + "x\n" + "\n" * 20000,
             "> " * 100000 + "x\n" + "x\n" * 100000, "- " * 2000 + "x\n" + " " * 4000 + "y",
             "> " + "- + " * 1000 + "x\n" + ">\n" * 20000]
    _drafts_rows(tmp, "specs-rows", ROWS)
    specs, oid, paths = _drafts_files(tmp, "specs-read", [data for _, data, _ in READ] + [C3, C5])
    for path, (what, _, body) in zip(paths, READ):
        _eq(_drafts_listing(specs, oid, path), V1, what + ": the listing")
        _drafts_body_is(tmp, specs, oid, [path], body, {"Fixes": 1}, what)
    c3, c5 = paths[-2:]
    _eq(_drafts_listing(specs, oid, c3), V2, "c3: the listing")
    _drafts_body_is(tmp, specs, oid, [c3], "## Fixes\n\n- item\n  " + F + "\n", {"Fixes": 1}, "c3, version 1.0")
    _drafts_body_is(tmp, specs, oid, [c3], "## Fixes\n\nb\n", {"Fixes": 1}, "c3, version 2.0", index=2)
    _eq(_drafts_listing(specs, oid, c5), V1, "c5: the listing")
    _drafts_body_is(tmp, specs, oid, [c5], "## Feature updates\n\n- " + F + "sh\n  ls\n  " + F + "\n\n## Fixes\n\n"
                    "Fixed b.\n\n" + F + "\nc\n" + F + "\n\n- " + F + "sh\n  ls\n  " + F + "\n",
                    {"Feature updates": 1, "Fixes": 2}, "c5")
    for i, text in enumerate(GUARD, 1):
        blocks = _RdBlocks()
        for n, line in enumerate(text.split("\n"), 1):
            blocks.step(n, line)
            _true(blocks.steps <= 32 * len(text), "the step guard's text %d: %d steps at its line %d, past 32 for"
                  " each of its %d characters" % (i, blocks.steps, n, len(text)))


def _drafts_one_file(drafts):
    """A drafts file holding `drafts` under RD_H, each after its own scope comment, PRD-1, PRD-2 and on, in order,
    save a draft opening with RD_SUPERSEDED, a superseded note, which takes none: (its text, the live drafts' count)."""
    out, k = RD_H, 0
    for d in drafts:
        if d.startswith(RD_SUPERSEDED):
            out += d
        else:
            k += 1
            out += _scope_line("PRD-%d" % k) + d
    return out, k


def case_release_drafts_separator(tmp):
    """F9-D4: where a section's draft would be read on, one blank line after the draft before it in that section, inside
    what that draft leaves open -- its first line indented at least to the content column of the list item it leaves
    open holding a block (J1), opening an item of the kind of the outermost list it leaves open (J2), or indented four
    columns or more after indented code it leaves open at the top level (J3) -- the body holds a blank line, <!-- -->
    and a blank line between them; after a draft that leaves a fence open inside a list item, with no block quote open,
    <!-- --> directly, before the next draft's blank line, or the next section's heading's, the draft carrying the blank
    lines after it; and nothing else, each "none written" body the drafts joined by one blank line alone, a fence open
    in the body's last draft among them, and a draft whose first line would not be read on though a later one would. The
    draft before is the section's last live one, across a superseded note, across parts and files, in --path's order --
    written one way and not the other --, and per version; each section keeps its own; CRLF."""
    F, H, S, SUP, V1, V2, R = _drafts_names()
    SEP = "\n<!-- -->\n"   # with the "\n" before each draft: a blank line, <!-- -->, a blank line
    FSEP = "<!-- -->\n"   # after a draft whose fence its list item leaves open: <!-- --> directly, then a blank line
    WRITTEN = [  # (drafts, the body after "## Fixes\n\n")
     (["- Fixed a.\n", "  more\n"], "- Fixed a.\n" + SEP + "\n  more\n"),  # J1
     (["- a\n  " + F + "\n  code\n", "  text\n"], "- a\n  " + F + "\n  code\n" + FSEP + "\n  text\n"),  # a fence open
     (["- a\n  " + F + "\n  code\n", "Fixed b.\n"],
      "- a\n  " + F + "\n  code\n" + FSEP + "\nFixed b.\n"),  # whatever follows
     (["- a\n  - b\n    " + F + "\n    code\n", "- c\n"], "- a\n  - b\n    " + F + "\n    code\n" + FSEP + "\n- c\n"),
     (["- a\n  " + F + "\n  code\n\n\n", "Fixed b.\n"],
      "- a\n  " + F + "\n  code\n\n\n" + FSEP + "\nFixed b.\n"),  # its blank lines
     (["- a\n  " + F + "sh\n  ls\n\n", SUP + "old\n", "Fixed b.\n"],
      "- a\n  " + F + "sh\n  ls\n\n" + FSEP + "\nFixed b.\n"),
     (["- a\n  1. b\n", "- c\n"], "- a\n  1. b\n" + SEP + "\n- c\n"),  # J2: the outermost list's kind
     (["- Fixed a.\n", SUP + "old\n", "  new, indented\n"],
      "- Fixed a.\n" + SEP + "\n  new, indented\n"),  # across a note
     (["- a\n\n      code\n", "    x\n"], "- a\n\n      code\n" + SEP + "\n    x\n"),  # J1
     (["1. a\n2. b\n", "1. c\n"], "1. a\n2. b\n" + SEP + "\n1. c\n"),  # J2
     (["-\n", "- b\n"], "-\n" + SEP + "\n- b\n"),  # J2 after an empty item
     (["- a\n", " - b\n"], "- a\n" + SEP + "\n - b\n"),  # J2, marker indented
     (["    code a\n", "\tcode b\n"], "    code a\n" + SEP + "\n\tcode b\n"),  # J3
     (["- a\n", "- b\n", "- c\n"], "- a\n" + SEP + "\n- b\n" + SEP + "\n- c\n"),
     (["- Fixed a.\r\n", "  more\r\n"], "- Fixed a.\r\n" + SEP + "\n  more\r\n"),  # CRLF
     (["- a\n* b\n", "* c\n"], "- a\n* b\n" + SEP + "\n* c\n"),  # the outermost open list's kind
     (["Fixed a.\n\n- b\n", "  more\n"], "Fixed a.\n\n- b\n" + SEP + "\n  more\n"),
    ]
    NONE = [  # joined by "\n" alone: the body after "## Fixes\n\n" is "\n".join(drafts)
     ["- a\n", "* b\n"], ["1. a\n", "1) b\n"], ["- a\n", "1. b\n"], ["1. a\n", "  b\n"], ["> - a\n", "  b\n"],
     ["-\n", "  b\n"], ["- a\n- b\n", "Fixed c.\n"], ["    code a\n", "Fixed c.\n"], ["Fixed a.\n", "    code b\n"],
     ["- a\n", "### T\n"], ["- a\n", "- - -\n"], ["- a\n* b\n", "- c\n"], ["    code a\n", "   text\n"],
     ["- a\n  1. b\n", "1. c\n"],  # not the nested list's kind
     [">     code a\n", "    code b\n"],  # indented code inside a block quote is no code tail
     ["- > " + F + "\n  > code\n", "Fixed b.\n"],  # a fence inside a block quote: the blank line ends the quote
     ["- a\n  " + F + "\n  code\n"],  # a fence open in the body's last draft: nothing follows it
     ["- a\n", "Fixed b.\n  more\n"],  # Task 4.7b's review (X103): a draft's head is its first line, never its last
    ]
    FX = (RD_TITLE + "\n# 1.0\n\n## Breaking changes\n\n" + S("PRD-1") + "- a\n  " + F + "\n  code\n\n## Fixes\n\n"
          + S("PRD-2") + "Fixed b.\n")
    XA = H + S("PRD-1") + "- Fixed a.\n"
    XB = "# Release notes — PRD-2 slug\n\n# 1.0\n\n## Fixes\n\n" + S("PRD-2") + "  Fixed b, indented.\n"
    PERV = (RD_TITLE + "\n# 1.0\n\n## Fixes\n\nFixed.\n\n# 2.0\n\n## Fixes\n\n" + S("PRD-1") + "- a\n"
            + S("PRD-2") + "  b\n")
    OTHER = (RD_TITLE + "\n# 1.0\n\n## Breaking changes\n\n" + S("PRD-1") + "- a\n\n## Fixes\n\n" + S("PRD-2")
             + "  b\n")
    YA = H + S("PRD-1") + "- Fixed a.\n\n## Breaking changes\n\n" + S("PRD-2") + "Gone.\n"
    YB = "# Release notes — PRD-2 slug\n\n# 1.0\n\n## Fixes\n\n" + S("PRD-3") + "  Fixed c, indented.\n"
    rows = WRITTEN + [(drafts, "\n".join(drafts)) for drafts in NONE]
    files = [_drafts_one_file(drafts) for drafts, _ in rows]
    specs, oid, paths = _drafts_files(tmp, "specs-sep", [data for data, _ in files] + [FX, PERV, OTHER])
    for path, (drafts, body), (_, k) in zip(paths, rows, files):
        _drafts_body_is(tmp, specs, oid, [path], "## Fixes\n\n" + body, {"Fixes": k}, "drafts %r" % (drafts,))
    fx, perv, other = paths[-3:]
    _drafts_body_is(tmp, specs, oid, [fx], "## Breaking changes\n\n- a\n  " + F + "\n  code\n\n" + FSEP
                    + "\n## Fixes\n\nFixed b.\n", {"Breaking changes": 1, "Fixes": 1},
                    "FX: before the next section's heading too")
    _drafts_body_is(tmp, specs, oid, [perv], "## Fixes\n\nFixed.\n", {"Fixes": 1}, "PERV, version 1.0")
    _drafts_body_is(tmp, specs, oid, [perv], "## Fixes\n\n- a\n" + SEP + "\n  b\n", {"Fixes": 2}, "PERV, version 2.0",
                    index=2)
    _drafts_body_is(tmp, specs, oid, [other], "## Breaking changes\n\n- a\n\n## Fixes\n\n  b\n",
                    {"Breaking changes": 1, "Fixes": 1}, "OTHER: another section's draft never counts")
    specs, oid = _drafts_repo(tmp, {RD_A: XA, RD_B: XB}, name="specs-x")
    _drafts_body_is(tmp, specs, oid, [RD_A, RD_B], "## Fixes\n\n- Fixed a.\n" + SEP + "\n  Fixed b, indented.\n",
                    {"Fixes": 2}, "XA, XB")
    _drafts_body_is(tmp, specs, oid, [RD_B, RD_A], "## Fixes\n\n  Fixed b, indented.\n\n- Fixed a.\n", {"Fixes": 2},
                    "XB, XA")
    specs, oid = _drafts_repo(tmp, {RD_A: YA, RD_B: YB}, name="specs-y")
    _drafts_body_is(tmp, specs, oid, [RD_A, RD_B], "## Breaking changes\n\nGone.\n\n## Fixes\n\n- Fixed a.\n" + SEP
                    + "\n  Fixed c, indented.\n", {"Breaking changes": 1, "Fixes": 2},
                    "YA, YB: each section's own tail")


def case_release_drafts_file_refused(tmp):
    """F6-D4, R13: a file over 1 MiB, sized by cat-file -s and never read, one not UTF-8, a symbolic link's blob, a
    tree and a submodule's entry each give exit 3, file, nothing written; a file of exactly 1 MiB is read. A file
    holding NUL, another C0 control but TAB and LF, a CR not before its \\n, at the file's end too, DEL or a C1 control
    is control, and one holding TAB, U+2028 and a bidirectional control, each of its lines ending in a CR and its \\n,
    is read, its body byte for byte; one both not UTF-8 and holding NUL is not-utf8, the decode tested
    first. The files' sizes, summed from cat-file -s before any blob is read, above DRAFTS_TOTAL_CAP are
    too-large-total, at the first path whose size takes the sum past it -- an entry or a size refused before any
    file's bytes, so a file not UTF-8 earlier in --path's order is not the one named -- save that a file whose own
    size passes 1 MiB is too-large, whatever the sum. Every file reason is met."""
    head = (RD_TITLE + "\n# 1.0\n\n## Fixes\n\n").encode("utf-8")
    exact = "specifications/PRD-5/release-notes.md"
    tree = "specifications/PRD-4/release-notes.md"
    module = "specifications/PRD-6/release-notes.md"
    both = "specifications/C-both/release-notes.md"
    controls = {"specifications/C%d/release-notes.md" % i: head + b"Fixed" + c + b".\n"
                for i, c in enumerate((b"\x00", b"\x01", b"\x0b", b"\x1b", b"\x7f", "\u0085".encode("utf-8"),
                                       "\u009f".encode("utf-8"), b"\r"))}
    controls["specifications/C-cr-end/release-notes.md"] = head + b"Fixed.\r"
    fine_draft = "Fixed\ta \u2028 \u202e.\r\n\r\nMore.\r\n".encode("utf-8")
    fine, fine_data = "specifications/C-fine/release-notes.md", head.replace(b"\n", b"\r\n") + fine_draft
    specs, oid = _src(tmp, dict({RD_A: head + b"x" * (DRAFTS_FILE_CAP - len(head)) + b"\n",
                                 RD_B: head + b"Fixed \xff.\n", RD_C: "../PRD-1/release-notes.md",
                                 tree + "/x": b"x\n", exact: head + b"x" * (DRAFTS_FILE_CAP - len(head) - 1) + b"\n",
                                 fine: fine_data, both: head + b"Fixed \xff\x00.\n"}, **controls))
    oid = _commit_entry(specs, "160000", oid, module)
    seen = set()

    def refused(paths, path, reason, **caps):
        """release-drafts over `paths` refuses `path` with `reason`, under each DRAFTS_TOTAL_CAP in `caps`, or as is."""
        want = {"refused": "file", "path": path, "reason": reason}
        if caps:
            code, out, err = _with("DRAFTS_TOTAL_CAP", caps["total"], lambda: _drafts(specs, oid, *paths))
            _eq((code, _obj(out), err), (3, want, ""), "%r under a total cap of %d" % (paths, caps["total"]))
        else:
            _drafts_refused(tmp, specs, oid, paths, want)
        seen.add(reason)
    for path, reason in ((RD_A, "too-large"), (RD_B, "not-utf8"), (RD_C, "not-regular"), (tree, "not-regular"),
                         (module, "not-regular"), (both, "not-utf8")):
        refused([path], path, reason)
    for path in controls:
        refused([path], path, "control")
    _eq(_drafts_ok(specs, oid, fine)["versions"], [{"heading": "1.0", "files": [fine]}], "TAB, U+2028, a bidi, CRLF")
    _eq(_drafts_body(tmp, specs, oid, fine)[1], b"## Fixes\n\n" + fine_draft, "a CRLF file's body, byte for byte")
    sizes = [len(head + b"Fixed \xff.\n"), len(head) + len(b"Fixed\x00.\n")]
    calls, real = [], _git

    def watch(top, *args, **kw):
        calls.append(args)
        return real(top, *args, **kw)
    first_control = next(iter(controls))
    code, out, err = _with("DRAFTS_TOTAL_CAP", sum(sizes) - 1, lambda: _with(
        "_git", watch, lambda: _drafts(specs, oid, RD_B, first_control, fine)))
    _eq((code, _obj(out)), (3, {"refused": "file", "path": first_control, "reason": "too-large-total"}),
        "the sum past the total cap, before RD_B's bytes are read")
    seen.add("too-large-total")
    _true(not any(a[:2] == ("cat-file", "blob") for a in calls), "no blob read before the total is held")
    refused([RD_B, first_control], RD_B, "not-utf8", total=sum(sizes))  # the sum at the cap is read
    refused([fine, RD_A], RD_A, "too-large", total=len(fine_data))  # past 1 MiB and past the sum: too-large
    calls.clear()
    big = _fx(specs, "rev-parse", oid + ":" + RD_A).strip()
    code, out, err = _with("_git", watch, lambda: _drafts(specs, oid, RD_A))
    _eq((code, _obj(out)), (3, {"refused": "file", "path": RD_A, "reason": "too-large"}), "too-large")
    _true(("cat-file", "-s", big) in calls, "its size asked")
    _true(not any(a[:2] == ("cat-file", "blob") for a in calls), "its blob never read")
    _eq(_drafts_ok(specs, oid, exact)["versions"], [{"heading": "1.0", "files": [exact]}], "exactly 1 MiB is read")
    _eq(seen, set(FILE_REASONS), "every file reason")


def case_release_drafts_absent(tmp):
    """F6-D1: a path the commit lacks -- one only the working tree holds, and one under a name the tree holds as a
    file -- is in absent, never refused; every path absent lists nothing, --title gives null, and a body call has no
    entry to name, exit 2."""
    nested = "specifications/F/release-notes.md"
    specs, oid = _drafts_repo(tmp, {RD_A: RD_TITLE + "\n# 1.0\n\n## Fixes\n\nFixed a.\n",
                                    "specifications/F": "a file where a folder would be\n"})
    _put_files(specs, {RD_C: b"# 1.0\n\n## Fixes\n\nOnly in the working tree.\n"})
    got = _drafts_ok(specs, oid, RD_C, RD_A, nested, title="1.0")
    _eq({k: got[k] for k in ("absent", "versions", "title_index", "files", "lacking")},
        {"absent": [RD_C, nested], "versions": [{"heading": "1.0", "files": [RD_A]}], "title_index": 1,
         "files": [RD_A], "lacking": []}, "absent, the other read")
    _eq(_drafts_ok(specs, oid, RD_C, nested, title="1.0"),
        {"absent": [RD_C, nested], "outside_class": 0, "versions": [], "title_index": None, "files": [],
         "lacking": [], "sections": RD_NONE, "keys_twice": [], "major": "1"}, "every path absent")
    d = tempfile.mkdtemp(dir=tmp)
    code, out, err = _drafts(specs, oid, RD_C, index=1, out=os.path.join(d, "release-body.md"))
    _refused(code, out, err, WHY_VERSION_PAST)
    _eq(os.listdir(d), [], "nothing written")


def case_release_drafts_out_exclusive(tmp):
    """F6-D4: --out is created exclusively, through no link: an entry there before the run -- a file, or a link
    naming nothing -- is exit 2 before anything is read or run; one made there after the arguments' test, or after
    the create's own test of its parent and before the open, which O_EXCL alone then holds, is exit 2 at the create,
    the file as it was and nothing made through the link; a write failing after the create leaves nothing at --out,
    exit 2; and where the new file's fstat gives nothing, the file is left as made, never unlinked by name, exit 2."""
    specs, oid = _drafts_repo(tmp, {RD_A: RD_TITLE + "\n# 1.0\n\n## Fixes\n\nFixed a.\n"})
    d = os.path.join(tmp, "x")
    os.mkdir(d)
    out, target = os.path.join(d, "release-body.md"), os.path.join(d, "target")

    def a_file():
        with open(out, "wb") as fh:
            fh.write(b"theirs\n")

    def a_link():
        os.symlink(target, out)
    for make in (a_file, a_link):
        make()
        code, stdout, err = _drafts(specs, oid, RD_A, index=1, out=out)
        _refused(code, stdout, err, WHY_OUT)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "nothing read, run or written")
        _eq((sorted(os.listdir(d)), os.path.lexists(target)), (["release-body.md"], False), "nothing made")
        _true(make is a_link or _bytes_of(out) == b"theirs\n", "the file as it was")
        os.unlink(out)
        real_entry, real_parent, opened = _rd_entry, _open_parent, []

        def making(*args):
            make()
            return real_entry(*args)

        def opening(path, why):  # its second call is the create's own: the entry lands after its test, before open
            got = real_parent(path, why)
            opened.append(path)
            if len(opened) == 2:
                make()
            return got
        for name, wrapper in (("_rd_entry", making), ("_open_parent", opening)):
            code, stdout, err = _with(name, wrapper, lambda: _drafts(specs, oid, RD_A, index=1, out=out))
            _refused(code, stdout, err, WHY_OUT)
            _eq((sorted(os.listdir(d)), os.path.lexists(target)), (["release-body.md"], False),
                "nothing made, %s" % name)
            _true(make is a_link or _bytes_of(out) == b"theirs\n", "the file as it was, %s" % name)
            os.unlink(out)
        _eq(len(opened), 2, "the arguments' test and the create's each open --out's parent once")

    def failing(fd, data):
        os.write(fd, data[:3])
        raise OSError(errno.EIO, "failed (the self-test's)")
    code, stdout, err = _with("_rd_write", failing, lambda: _drafts(specs, oid, RD_A, index=1, out=out))
    _refused(code, stdout, err, WHY_BODY_WRITE)
    _eq(os.listdir(d), [], "no partial body left")

    def no_fstat(fd):
        raise OSError(errno.EIO, "failed (the self-test's)")
    code, stdout, err = _with("_rd_fstat", no_fstat, lambda: _drafts(specs, oid, RD_A, index=1, out=out))
    _refused(code, stdout, err, WHY_BODY_WRITE)
    _eq((os.listdir(d), _bytes_of(out)), (["release-body.md"], b""),
        "fstat giving nothing: the file left, not unlinked")
    os.unlink(out)
    _eq(_drafts_body(tmp, specs, oid, RD_A)[1], b"## Fixes\n\nFixed a.\n", "the body written")


def case_release_drafts_rnt_pinned(tmp):
    """F6-D4: the release-note-types reference's section 1, read from the reference itself, holds what
    release-drafts reads: its outline paragraph the three levels, # <version>, ## … and ### <feature title>, as the
    file's whole outline, # Unreleased and the title line, its first; its table the three sections in RN_SECTIONS'
    order; and both comment openings -- its scope-comment example and its legacy one-line form open with RN_SCOPE,
    and a superseded note's marker with RN_SUPERSEDED. A drafts file built from the example is read with the comment
    and a superseded note left out."""
    with open(RNT_PATH, encoding="utf-8") as fh:
        rnt = fh.read()
    sec = rnt[rnt.index("\n## 1. The section map\n"):rnt.index("\n## 2. ")]
    lead = "**The release version is the heading those three sit under**"
    _eq(sec.count(lead), 1, "the outline paragraph, once")
    para = " ".join(sec[sec.index(lead):].split("\n\n", 1)[0].split())
    for held in ("`# <version>`", "each section is `## …`", "its own `### <feature title>`",
                 "Those three levels are the file's whole outline", "`# Unreleased`",
                 "`" + RN_TITLE + "<PRD> <slug>`, is its first line"):
        _true(held in para, "the outline paragraph holds " + held)
    _eq(tuple(re.findall(r"^\| `[^`]+` \| `## ([^`]+)` \|", sec, re.M)), RN_SECTIONS, "the section map, in order")
    lead = "**Each draft records its scope"
    _eq(sec.count(lead), 1, "the example's paragraph, once")
    example = sec[sec.index(lead):].split("\n```\n", 2)[1]
    lines = example.split("\n")
    _true(lines[0].startswith(RN_SCOPE + " ") and lines[-1] == "-->", "the example opens with RN_SCOPE, --> last")
    _true(all("-->" not in line for line in lines[:-1]), "and holds no --> before its last line")
    _eq(sec.count("`" + RN_SCOPE + " <KEY> <YYYY-MM-DD> -->`"), 1, "the legacy one-line form opens with RN_SCOPE")
    _eq(sec.count("by a line opening `" + RN_SUPERSEDED + "` above it"), 1, "a superseded note's marker")
    data = (RN_TITLE + "PRD-1 slug\n\n# 1.0\n\n## Fixes\n\n" + example + "\nFixed a.\n\n" + RN_SUPERSEDED
            + " the note under ## Fixes, 2026-12-02 -->\n" + example + "\nSUPERSEDED b.\n")
    specs, oid = _drafts_repo(tmp, {RD_A: data})
    got, body = _drafts_body(tmp, specs, oid, RD_A)
    _eq((body, got["sections"]["Fixes"], got["keys_twice"]), (b"## Fixes\n\nFixed a.\n", 1, []), "the example read")


def case_release_drafts_argv_utf8(tmp):
    """R-E1: each --path is read as UTF-8 whatever the locale's codec: a drafts file under a folder named in
    Cyrillic, its --path the surrogate-escaped text os.fsdecode gives under an ASCII codec, is read at the commit and
    printed as its UTF-8 text, as an absent one in Greek is; a --path whose bytes are not strict UTF-8 is exit 2,
    nothing on stdout. Each argument outside its class, a flag missing or given twice, or --flag=value, is exit 2,
    nothing read, run or written; --specs no work tree's top level and --commit no commit there are exit 2 too.
    And --path's class, _release_path, is backlog-run.md section 3's release-artifact-path: that class program's
    branch, parsed by ast from the reference itself, directly follows its artifact-path branch and is that branch with
    release-notes.md in ard.md's place; its body after its import unicodedata as u is _release_path's body after its
    docstring, parsed by ast from this file -- unicodedata written u, the first split's receiver v and the return an
    assignment to ok -- so whitespace alone never differs. What could hide outside or behind that comparison is
    refused: the program holds import re, sys, C and X of constants, and k, v before its one if chain, and
    sys.exit(0 if ok else 1) alone after it; each test of the chain is k == a string, tested once; each of the two
    branches assigns ok once, as its last statement; _release_path is the one module-level binding of its name, the
    def parsed here, undecorated and taking s alone, its body naming no u, v or ok and holding one return, last; and
    the module binds unicodedata by import unicodedata alone. And the program, run from the reference's bytes,
    holds each value to the class as _release_path does, a value for each part of the rule among them."""
    rel, gone = "specifications/Привет/release-notes.md", "specifications/Ελλάδα/release-notes.md"
    top = os.path.join(tmp, "specs")
    os.makedirs(os.path.join(os.fsencode(top), b"specifications", "Привет".encode("utf-8")))
    with open(os.path.join(os.fsencode(top), rel.encode("utf-8")), "wb") as fh:
        fh.write((RD_TITLE + "\n# 1.0\n\n## Fixes\n\nFixed.\n").encode("utf-8"))
    _fx(top, "init", "-q", "-b", "main")
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "drafts")
    oid = _fx(top, "rev-parse", "HEAD").strip()

    def held(text):  # the text a process whose locale codec is ASCII holds for the argument's bytes
        return text.encode("utf-8").decode("ascii", "surrogateescape")
    got = _drafts_ok(top, oid, held(rel), held(gone), title="1.0")
    _eq({k: got[k] for k in ("absent", "versions", "files")},
        {"absent": [gone], "versions": [{"heading": "1.0", "files": [rel]}], "files": [rel]}, "read as UTF-8")
    if sys.getfilesystemencoding().lower().replace("-", "") == "utf8":
        _eq(_drafts_ok(top, oid, rel)["versions"], [{"heading": "1.0", "files": [rel]}], "the same, under UTF-8")
    d = os.path.join(tmp, "x")
    os.mkdir(d)
    out = os.path.join(d, "release-body.md")
    base, p = ["release-drafts", "--specs", top, "--commit", oid], ["--path", RD_A]
    for args, why in ((base + ["--path", b"specifications/\xd0/release-notes.md".decode("ascii", "surrogateescape")],
                       WHY_RELEASE_PATH),
                      (base + ["--path", "specifications/a\ud800/release-notes.md"], WHY_RELEASE_PATH),
                      (base + ["--path", "specifications/release-notes.md"], WHY_RELEASE_PATH),
                      (base + ["--path", "specifications/PRD-1/ard.md"], WHY_RELEASE_PATH),
                      (base + ["--path", "specifications/../x/release-notes.md"], WHY_RELEASE_PATH),
                      (base + ["--path", "specifications/a..b/release-notes.md"], WHY_RELEASE_PATH),
                      (base + ["--path", "specifications/a b/release-notes.md"], WHY_RELEASE_PATH),
                      (base + ["--path", "specifications/.x/release-notes.md"], WHY_RELEASE_PATH),
                      (base + ["--path", "specifications//release-notes.md"], WHY_RELEASE_PATH),
                      (base + ["--path", "specifications/a\u202eb/release-notes.md"], WHY_RELEASE_PATH),
                      (base + ["--path", "./" + RD_A], WHY_RELEASE_PATH),
                      (base + ["--path", RD_A + "/"], WHY_RELEASE_PATH),
                      (["release-drafts", "--specs", "rel", "--commit", oid] + p, WHY_SPECS),
                      (["release-drafts", "--specs", top + "\x01", "--commit", oid] + p, WHY_SPECS),
                      (["release-drafts", "--specs", os.path.join(tmp, "absent"), "--commit", oid] + p, WHY_SPECS_DIR),
                      (["release-drafts", "--specs", top, "--commit", "HEAD"] + p, WHY_COMMIT),
                      (base + p + ["--title", "Release 1.2"], WHY_TITLE), (base + p + ["--title", "9" * 65], WHY_TITLE),
                      (base + p + ["--version-index", "0", "--out", out], WHY_VERSION_INDEX),
                      (base + p + ["--version-index", "x", "--out", out], WHY_VERSION_INDEX),
                      (base + p + ["--version-index", "1", "--out", "rel"], WHY_OUT),
                      (base + p + ["--version-index", "1"], WHY_USAGE), (base + p + ["--out", out], WHY_USAGE),
                      (base + p + ["--title", "1.0", "--version-index", "1", "--out", out], WHY_USAGE),
                      (base, WHY_USAGE), (base + p + ["--specs", top], WHY_USAGE),
                      (base + p + ["--title", "1.0", "--title", "1.0"], WHY_USAGE),
                      (base + ["--path=" + RD_A], WHY_USAGE), (["release-drafts", "--commit", oid] + p, WHY_USAGE),
                      (["release-drafts", "--specs", top] + p, WHY_USAGE), (base + p + ["--repo", top], WHY_USAGE),
                      (["check", "--repo", top, "--specs", top], WHY_USAGE)):
        code, stdout, err = _call(args)
        _refused(code, stdout, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (args[1:],))
    for args, why in ((["release-drafts", "--specs", os.path.join(top, "specifications"), "--commit", oid] + p,
                       WHY_SPECS_TOP),
                      (["release-drafts", "--specs", top, "--commit", "0" * 40] + p, WHY_SPECS_COMMIT),
                      (["release-drafts", "--specs", top, "--commit", _fx(top, "rev-parse", oid + ":" + rel).strip()]
                       + p, WHY_SPECS_COMMIT)):
        code, stdout, err = _call(args)
        _refused(code, stdout, err, why)
        _eq(_IO["writes"], 0, "nothing written")
    _eq(os.listdir(d), [], "nothing created")
    with open(BR_PATH, encoding="utf-8") as fh:
        br = fh.read()
    sec = br[br.index("\n## 3. "):br.index("\n## 4. ")]
    program = sec.split(INLINE_LEAD, 1)[1].split("' '<class>' '<value>'", 1)[0]
    _true(program.isascii(), "the class program is ASCII")
    mod = ast.parse(program).body
    chains = [n for n in mod if isinstance(n, ast.If)]
    _eq(len(chains), 1, "the class program holds one if chain")
    at = mod.index(chains[0])
    head = [ast.dump(n) for n in ast.parse("import re, sys\nk, v = sys.argv[1], sys.argv[2]").body]
    _eq((len(mod[:at]), ast.dump(mod[0]), ast.dump(mod[at - 1])), (4, head[0], head[1]),
        "before the chain: import re, sys, C, X, and k, v = sys.argv[1], sys.argv[2]")
    for n, name, kind in ((mod[1], "C", ast.Dict), (mod[2], "X", ast.Constant)):
        target = [ast.dump(ast.Name(id=name, ctx=ast.Store()))]
        inner = [x for x in ast.walk(n.value) if isinstance(x, ast.expr) and x is not n.value] if isinstance(
            n, ast.Assign) else [None]
        _true(isinstance(n, ast.Assign) and [ast.dump(x) for x in n.targets] == target and isinstance(n.value, kind)
              and all(isinstance(x, ast.Constant) for x in inner), "%s is assigned constants alone" % name)
    _eq([ast.dump(n) for n in mod[at + 1:]], [ast.dump(n) for n in ast.parse("sys.exit(0 if ok else 1)").body],
        "the chain is followed by sys.exit(0 if ok else 1) alone")
    order, branch, node = [], {}, chains[0]
    while node is not None:
        test = node.test
        _true(isinstance(test, ast.Compare) and isinstance(test.left, ast.Name) and test.left.id == "k"
              and len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq) and len(test.comparators) == 1
              and isinstance(test.comparators[0], ast.Constant) and isinstance(test.comparators[0].value, str),
              "each test of the chain is k == a string: %s" % ast.dump(test))
        key = test.comparators[0].value
        _true(key not in branch, "the chain tests k == %r once" % key)
        order.append(key)
        branch[key] = node.body
        node = node.orelse[0] if len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If) else None
    _true("artifact-path" in order and order[order.index("artifact-path") + 1:][:1] == ["release-artifact-path"],
          "release-artifact-path's branch directly after artifact-path's")
    imp = ast.dump(ast.parse("import unicodedata as u").body[0])
    rel_body, ard_body = branch["release-artifact-path"], branch["artifact-path"]
    _eq((ast.dump(rel_body[0]), ast.dump(ard_body[0])), (imp, imp), "each branch opens with import unicodedata as u")
    ok_target = [ast.dump(ast.Name(id="ok", ctx=ast.Store()))]
    for key, b in (("release-artifact-path", rel_body), ("artifact-path", ard_body)):
        stores = [n for st in b for n in ast.walk(st) if isinstance(n, ast.Name) and n.id == "ok"
                  and isinstance(n.ctx, ast.Store)]
        _true(len(stores) == 1 and isinstance(b[-1], ast.Assign) and [ast.dump(t) for t in b[-1].targets] == ok_target,
              "%s's branch assigns ok once, as its last statement" % key)

    class Swap(ast.NodeTransformer):  # artifact-path's test, release-notes.md in ard.md's place
        swapped = 0

        def visit_Constant(self, n):
            if n.value != "ard.md":
                return n
            self.swapped += 1
            return ast.Constant(value="release-notes.md", kind=None)
    swap = Swap()
    swapped = [ast.dump(swap.visit(n)) for n in ard_body[1:]]
    _eq(swap.swapped, 1, "artifact-path's branch names ard.md once")
    _eq(swapped, [ast.dump(n) for n in rel_body[1:]],
        "release-artifact-path is artifact-path's test, release-notes.md in ard.md's place")
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        tree = ast.parse(fh.read()).body

    def binds(n):  # the names a module-level statement binds
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            return {n.name}
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            return {(a.asname or a.name).split(".")[0] for a in n.names}
        return {x.id for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}
    fns = [n for n in tree if "_release_path" in binds(n)]
    _true(len(fns) == 1 and isinstance(fns[0], ast.FunctionDef),
          "one module-level statement binds _release_path, its def")
    _true(not fns[0].decorator_list, "_release_path has no decorator")
    _eq((_release_path.__code__.co_name, _release_path.__code__.co_firstlineno), ("_release_path", fns[0].lineno),
        "the name _release_path is bound at run time to the def parsed here")
    _eq(ast.dump(fns[0].args), ast.dump(ast.parse("def f(s): pass").body[0].args), "_release_path takes s alone")
    _eq([ast.dump(n) for n in tree if "unicodedata" in binds(n)], [ast.dump(ast.parse("import unicodedata").body[0])],
        "the module binds unicodedata by import unicodedata alone")
    doc = fns[0].body[0]
    _true(isinstance(doc, ast.Expr) and isinstance(doc.value, ast.Constant) and isinstance(doc.value.value, str),
          "_release_path opens with its docstring")
    body = fns[0].body[1:]
    _true(not {n.id for st in body for n in ast.walk(st) if isinstance(n, ast.Name)} & {"u", "v", "ok"},
          "_release_path's body names no u, v or ok, the names the comparison writes")
    returns = [n for st in body for n in ast.walk(st) if isinstance(n, ast.Return)]
    _true(len(returns) == 1 and body[-1] is returns[0], "_release_path holds one return, its last statement")
    first = next((c for st in body for c in ast.walk(st)
                  if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and c.func.attr == "split"), None)
    _true(first is not None and isinstance(first.func.value, ast.Name) and first.func.value.id == "s",
          "_release_path's first split is of s")
    first.func.value = ast.Name(id="v", ctx=ast.Load())

    class Norm(ast.NodeTransformer):  # unicodedata written u, and the return an assignment to ok
        def visit_Name(self, n):
            return ast.Name(id="u", ctx=n.ctx) if n.id == "unicodedata" else n

        def visit_Return(self, n):
            return ast.Assign(targets=[ast.Name(id="ok", ctx=ast.Store())], value=self.visit(n.value),
                              type_comment=None)
    _eq([ast.dump(Norm().visit(n)) for n in body], [ast.dump(n) for n in rel_body[1:]],
        "_release_path's body is release-artifact-path's branch after its import, by ast")
    _true(_release_path(RD_A) and _release_path(rel), "_release_path admits a drafts file")
    for value in (RD_A, rel, "specifications/a/b/release-notes.md", "specifications/_x/release-notes.md",
                  "specifications/a@b+c/release-notes.md", "specifications/~/release-notes.md",
                  "specifications/a~b/release-notes.md",
                  "specifications/1x/release-notes.md", "specifications/\u0915\u0903/release-notes.md",
                  "specifications/a\u20dd/release-notes.md", "specifications/\u00b2x/release-notes.md",
                  "specifications/\u05d0x/release-notes.md",
                  "specifications/e\u0301/release-notes.md", "specifications/\u0301e/release-notes.md",
                  "specifications/PRD-1/ard.md", "specifications/release-notes.md",
                  "specifications/x/../release-notes.md", "specifications/../x/release-notes.md",
                  "specifications/a..b/release-notes.md", "specifications/a b/release-notes.md",
                  "specifications/.x/release-notes.md", "specifications//release-notes.md",
                  "specifications/a\u202eb/release-notes.md", "specifications/a\x01b/release-notes.md",
                  "./" + RD_A, RD_A + "/", "specs/PRD-1/release-notes.md", "specifications/PRD-1/Release-notes.md",
                  "specifications/PRD-1/release-notes.md.bak", RD_A + "\n", " " + RD_A,
                  "specifications/a\\b/release-notes.md", "specifications/PRD-1/\uff52elease-notes.md"):
        ran = subprocess.run([sys.executable, *INLINE_FLAGS, "-c", program, "release-artifact-path", value],
                             capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
        _eq(ran.returncode, 0 if _release_path(value) else 1, "the class program's release form on %r" % value)


# ---- release-page ----

RP_OID = "0123456789abcdef0123456789abcdef01234567"  # the held specs commit each page's evidence: names
RP_BODY = b"## Breaking changes\n\nGone.\n\n## Fixes\n\nFixed a.\n"  # a body as release-drafts writes one
RP_REVIEW = "2027-06-08"
RP_TODAY = "2026-12-10"
RP_BOTH = "---\ntitle: Here\npublished: 2026-01-01\nmeta:\n  content-type: reference\n---\n\nHere.\n"  # both keys
RP_NONE = "---\ntitle: There\n---\n\nThere.\n"  # neither key


def _rp_units(*units):
    """A backlog in shape holding, for each of `units` -- (unit id, its surface's title token as written, its
    visibility) -- a release surface S-<id> and an explanation unit naming it, as /docs-audit writes them."""
    s, u = ["schema_version: 1\n", "surfaces:\n"], ["units:\n"]
    for uid, title, vis in units:
        s += ["  - id: S-%s\n" % uid, "    kind: release\n", "    title: %s\n" % title, "    roles: [customer]\n",
              "    evidence:\n", "      - { repo: specs, path: %s }\n" % RD_A, "    volatility: medium\n"]
        u += ["  - id: %s\n" % uid, "    surface: S-%s\n" % uid, "    journey: []\n", "    title: %s\n" % title,
              "    audience: user\n", "    visibility: %s\n" % vis, "    type: explanation\n",
              "    roles: [customer]\n",
              "    priority: 1\n", "    status: missing\n", "    page_path: null\n", "    walkthrough: null\n",
              "    evidence: []\n", "    blocked_by: []\n"]
    return "".join(s + u) + "threshold: 2\n"


def _rp_repo(tmp, units, pages, name="docs"):
    """A documentation repository at <tmp>/<name> whose one commit holds the backlog of `units` (_rp_units) and
    `pages`, {path: text or bytes}."""
    return _nav_repo(tmp, {**pages, BACKLOG_PATH: _rp_units(*units)}, name)


def _rp_body(tmp, data=RP_BODY):
    """A body file holding `data`, in a new directory of its own: (its path, its sha256)."""
    path = os.path.join(tempfile.mkdtemp(dir=tmp), "release-body.md")
    with open(path, "wb") as fh:
        fh.write(data)
    return path, hashlib.sha256(data).hexdigest()


def _rp_argv(top, uid, page, version, body, root="docs", paths=(RD_A,), major=None):
    argv = ["release-page", "--repo", top, "--id", uid, "--root", root, "--page", page, "--version", version,
            "--commit", RP_OID]
    for p in paths:
        argv += ["--path", p]
    argv += ["--review-by", RP_REVIEW, "--today", RP_TODAY, "--body", body[0], "--sha256", body[1]]
    return argv + (["--order", "--major", major] if major is not None else [])


def _rp(top, uid, page, version, body, **kw):
    return _call(_rp_argv(top, uid, page, version, body, **kw))


def _rp_tree(top):
    """Every path below <top> but .git's, a directory with a trailing /, and each link with its target: what a call
    that writes nothing leaves as it found it."""
    got = []
    for d, dirs, files in os.walk(top):
        dirs[:] = sorted(x for x in dirs if not (d == top and x == ".git"))
        for x in dirs + sorted(files):
            p = os.path.join(d, x)
            got.append((os.path.relpath(p, top) + ("/" if x in dirs else ""),
                        os.readlink(p) if os.path.islink(p) else None))
    return sorted(got)


def _rp_ok(top, uid, page, version, body, **kw):
    """release-page's object, its exit 0 and empty stderr checked, its sha256 the page's and its page --page."""
    code, out, err = _rp(top, uid, page, version, body, **kw)
    _eq((code, err), (0, ""), "release-page's exit and stderr, %s" % page)
    obj = _obj(out)
    _eq((obj["page"], obj["sha256"]), (page, hashlib.sha256(_bytes_of(os.path.join(top, page))).hexdigest()),
        "the page and its sha256, %s" % page)
    _eq(_IO["writes"], 1, "one write, %s" % page)
    return obj


def _rp_refused(top, word, uid, page, version, body, **kw):
    """Exit 3 refusing `word`, nothing written: no page and no directory made, every path as it was."""
    before = _rp_tree(top)
    code, out, err = _rp(top, uid, page, version, body, **kw)
    _eq((code, err), (3, ""), "exit 3, %s %s" % (word, page))
    _eq(_obj(out), {"refused": word}, "the refusal, %s" % page)
    _eq((_IO["writes"], _rp_tree(top)), (0, before), "nothing written, %s %s" % (word, page))


def _rp_front(version, vis="public", paths=(RD_A,), published=False, meta=False, order=None):
    """The frontmatter release-page writes: Exact copy F6's keys, in its order."""
    lines = ["---", 'title: "%s"' % version, 'description: "What changed in %s."' % version, "type: explanation",
             "audience: user", "visibility: " + vis, "evidence:"]
    lines += ["  - { kind: artifact, path: %s, ref: %s }" % (p, RP_OID) for p in paths]
    lines.append("review_by: " + RP_REVIEW)
    lines += ["published: " + RP_TODAY] if published else []
    lines += ["meta:", "  content-type: release-notes"] if meta else []
    lines += ["order: %d" % order] if order is not None else []
    return ("\n".join(lines) + "\n---\n").encode("utf-8")


def _ec_marker():
    """The page-level marker evidence-contract section 3 gives, read from the reference by its phrase."""
    return re.search(re.escape(EC_MARKER_PHRASE) + r"`(\[NEEDS CLARIFICATION: [^`]*\])`", _ec_text()).group(1)


def _rp_page(front, body=RP_BODY, internal=False):
    """The page release-page writes: `front`, a blank line, the visibility marker and a blank line on an internal
    page, the page-level marker, then a blank line and the body's bytes between the two lines that keep Prettier off
    them, a blank line inside each -- nothing where the body holds none."""
    head = "\n" + (VISIBILITY_MARKER + "\n\n" if internal else "") + _ec_marker() + "\n"
    return front + head.encode("utf-8") + (b"\n<!-- prettier-ignore-start -->\n\n" + body
                                           + b"\n<!-- prettier-ignore-end -->\n" if body else b"")


def _br_marker_test(page, visibility):
    """backlog-run.md section 10.2's test, run from the reference's own text on `page` with `visibility`: its exit."""
    with open(BR_PATH, encoding="utf-8") as fh:
        br = fh.read()
    block = br[br.index("### 10.2 The test"):br.index("\n## 11. ")].split("```bash\n", 1)[1].split("\n```", 1)[0]
    _true(block.startswith(INLINE_LEAD), "section 10.2's test opens with INLINE_LEAD")
    prog = block[len(INLINE_LEAD):block.index("' '<plugin root>")]
    return subprocess.run([sys.executable, *INLINE_FLAGS, "-c", prog, EC_PATH, page, visibility],
                          stdin=subprocess.DEVNULL, capture_output=True).returncode


def case_release_page_frontmatter(tmp):
    """F6-D5 step 5, R12: release-page creates the page at --page holding its frontmatter -- Exact copy F6's keys in
    its order: title and description from --version, type, audience and visibility from the unit, evidence: one
    {kind: artifact, path, ref} entry per --path, in --path's order, one given twice written once, its ref --commit,
    and review_by -- then a blank line, the page-level marker evidence-contract section 3 gives, a blank line and the
    body file's bytes; and it prints the page, its sha256, the convention read's two answers, a null order and no
    directory made, writing nothing else. The page passes backlog-run.md section 10.2's test, run from its text."""
    top = _rp_repo(tmp, [("U-1", '"1.24.3"', "public")], {"docs/whats-new/v1/index.md": RP_NONE})
    body = _rp_body(tmp)
    before = _rp_tree(top)
    obj = _rp_ok(top, "U-1", "docs/whats-new/v1/1.24.3.md", "1.24.3", body, paths=(RD_A, RD_B, RD_A))
    page = os.path.join(top, "docs", "whats-new", "v1", "1.24.3.md")
    want = _rp_page(_rp_front("1.24.3", paths=(RD_A, RD_B)))
    _eq(_bytes_of(page), want, "the page, byte for byte")
    _eq(obj, {"page": "docs/whats-new/v1/1.24.3.md", "sha256": hashlib.sha256(want).hexdigest(), "published": False,
              "meta": False, "order": None, "created_dirs": []}, "the print")
    _eq(_rp_tree(top), sorted(before + [("docs/whats-new/v1/1.24.3.md", None)]), "the page alone is written")
    _true(stat.S_ISREG(os.lstat(page).st_mode), "a regular file")
    _eq([ln.split(":")[0] for ln in want.decode("utf-8").split("\n---\n")[0].split("\n")[1:] if ln[0] != " "],
        ["title", "description", "type", "audience", "visibility", "evidence", "review_by"], "the keys, in order")
    _eq(_br_marker_test(page, "public"), 0, "backlog-run.md section 10.2's test holds the page")
    _eq(_bytes_of(body[0]), RP_BODY, "the body file as it was")


def case_release_page_conventions(tmp):
    """R12, F6-D5 step 5: published: <--today> and a meta: block holding content-type: release-notes are each
    written only where a tracked Markdown page of the page's directory -- or, where it holds none, of the nearest
    directory above it within --root -- carries a top-level published: line, or a top-level meta: block holding
    content-type:, each read on its own. Each page is a regular file by lstat before it is opened -- a link, a FIFO
    and a directory never opened (Task 3.2's review, M5) -- then opened without following a link and never waited
    on, and held to that lstat's device and inode, a page replaced between the two not read; at most 200 of them, in
    the listing's order, each only to its frontmatter's close within its first 256 lines and 64 KiB, a CRLF and a
    byte order mark read as an LF file's; nothing of a page but those two keys' presence reaches the page written."""
    head = "---\npublished: 2026-01-01\nmeta:\n  content-type: reference\n"
    pages = {"docs/index.md": RP_BOTH, "docs/a/index.md": RP_BOTH, "docs/b/index.md": RP_NONE,
             "docs/c/notes.txt": "not a page\n", "docs/l/index.txt": "x\n", "docs/f/a.md": RP_BOTH,
             "docs/n/index.md": ("---\ntitle: N\nextra:\n  published: 2026-01-01\nmeta: reference\nother:\n"
                                 "  content-type: x\n---\n\npublished: 2026-01-01\n"),
             "docs/m/index.md": "---\nmeta:\n  # its type\n\n  content-type: how-to\ntitle: M\n---\n",
             "docs/m2/index.md": "---\npublished: 2026-01-01\nmeta:\n  other:\n    content-type: x\n---\n",
             "docs/crlf/index.md": RP_BOTH.replace("\n", "\r\n"), "docs/bom/index.md": "\ufeff" + RP_BOTH,
             "docs/l256/index.md": head + "".join("k%03d: v\n" % k for k in range(251)) + "---\n",
             "docs/l257/index.md": head + "".join("k%03d: v\n" % k for k in range(252)) + "---\n",
             "docs/big/index.md": head + "long: " + "x" * PAGE_CONV_BYTES + "\n---\n",
             "docs/unclosed/index.md": head + "title: U\n", "docs/dd/a.md": RP_BOTH, "docs/sw/index.md": RP_NONE}
    pages.update({"docs/many/p%03d.md" % k: RP_BOTH if k == 200 else RP_NONE for k in range(201)})
    pages.update({"docs/many2/p%03d.md" % k: RP_BOTH if k == 199 else RP_NONE for k in range(200)})
    top = _rp_repo(tmp, [("U-1", '"1.0"', "public")], pages)
    os.symlink("../a/index.md", os.path.join(top, "docs", "l", "a.md"))
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "a tracked link")
    fifo = os.path.join(top, "docs", "f", "a.md")
    os.unlink(fifo)
    os.mkfifo(fifo)  # tracked as a page, a FIFO on disk: opened, it would wait for a writer
    body = _rp_body(tmp)
    for page, root, want, made in (
            ("docs/a/p.md", "docs", (True, True), []), ("docs/b/p.md", "docs", (False, False), []),
            ("docs/c/p.md", "docs", (True, True), []), ("docs/c/q.md", ".", (True, True), []),
            ("docs/d/e/p.md", "docs", (True, True), ["docs/d", "docs/d/e"]),
            ("docs/n/p.md", "docs", (False, False), []), ("docs/m/p.md", "docs", (False, True), []),
            ("docs/m2/p.md", "docs", (True, False), []), ("docs/crlf/p.md", "docs", (True, True), []),
            ("docs/bom/p.md", "docs", (True, True), []), ("docs/l/p.md", "docs", (False, False), []),
            ("docs/f/p.md", "docs", (False, False), []), ("docs/l256/p.md", "docs", (True, True), []),
            ("docs/l257/p.md", "docs", (False, False), []), ("docs/big/p.md", "docs", (False, False), []),
            ("docs/unclosed/p.md", "docs", (False, False), []), ("docs/many/x.md", "docs", (False, False), []),
            ("docs/many2/x.md", "docs", (True, True), [])):
        obj = _rp_ok(top, "U-1", page, "1.0", body, root=root)
        _eq(((obj["published"], obj["meta"]), obj["created_dirs"]), (want, made), page)
        data = _bytes_of(os.path.join(top, page))
        _eq(data, _rp_page(_rp_front("1.0", published=want[0], meta=want[1])), page + ", byte for byte")
        _true(all(w not in data for w in (b"2026-01-01", b"reference", b"how-to")), page + ": no page's value copied")
    dd = os.path.join(top, "docs", "dd", "a.md")
    os.unlink(dd)
    os.mkdir(dd)  # tracked as a page, a directory on disk
    real_open, opened = _rp_open_page, []

    def counting(name, dfd):
        opened.append(name)
        return real_open(name, dfd)
    for page in ("docs/l/q.md", "docs/f/q.md", "docs/dd/q.md"):
        obj = _with("_rp_open_page", counting, lambda: _rp_ok(top, "U-1", page, "1.0", body))
        _eq(((obj["published"], obj["meta"]), opened), ((False, False), []), page + ": lstat first, nothing opened")
    _nav_put(top, "docs/sw/both.tmp", RP_BOTH)
    real_lstat, swapped = _lstat_at, []

    def replaced(name, dfd):  # the page is replaced by another file between its lstat and its open (M5)
        st = real_lstat(name, dfd)
        if name == b"index.md" and not swapped:
            swapped.append(name)
            os.rename(os.path.join(top, "docs", "sw", "both.tmp"), os.path.join(top, "docs", "sw", "index.md"))
        return st
    obj = _with("_lstat_at", replaced, lambda: _rp_ok(top, "U-1", "docs/sw/p.md", "1.0", body))
    _eq(((obj["published"], obj["meta"]), swapped), ((False, False), [b"index.md"]), "a page swapped is not read")


def case_release_page_order(tmp):
    """F6-D5 step 5, R12: --order --major <digits> writes order: 1000000 - (minor x 1000 + patch), minor and patch
    the leading digits of --version's second and third dot-separated parts, 0 where a part is absent or opens with
    no digit, each capped at 999, only where the page's directory, relative to --root, is exactly whats-new/v<digits>
    and <digits> is --version's major; otherwise it refuses order, nothing written. Without --order there is none."""
    top = _rp_repo(tmp, [("U-1", '"1.24.3"', "public"), ("U-2", '"1.1000.1"', "public"),
                         ("U-3", '"2.0.0-rc.1"', "public"), ("U-4", '"v2"', "public")],
                   {"docs/whats-new/v1/index.md": RP_NONE, "docs/whats-new/v2/index.md": RP_NONE,
                    "docs/guides/index.md": RP_NONE})
    body = _rp_body(tmp)
    for uid, version, page, major, order in (("U-1", "1.24.3", "docs/whats-new/v1/1.24.3.md", "1", 975997),
                                             ("U-2", "1.1000.1", "docs/whats-new/v1/1.1000.1.md", "1", 999),
                                             ("U-3", "2.0.0-rc.1", "docs/whats-new/v2/2.0.0-rc.1.md", "2", 1000000),
                                             ("U-4", "v2", "docs/whats-new/v2/v2.md", "2", 1000000),
                                             ("U-1", "1.24.3", "docs/whats-new/v1/none.md", None, None)):
        obj = _rp_ok(top, uid, page, version, body, major=major)
        _eq(obj["order"], order, page)
        _eq(_bytes_of(os.path.join(top, page)), _rp_page(_rp_front(version, order=order)), page + ", byte for byte")
    for page, root, major in (("docs/whats-new/v2/1.24.3.md", "docs", "1"), ("docs/guides/1.24.3.md", "docs", "1"),
                              ("docs/whats-new/v1/x/1.24.3.md", "docs", "1"),
                              ("docs/whats-new/v2/z.md", "docs", "2"), ("docs/whats-new/v1/r.md", ".", "1"),
                              ("docs/whats-new/v01/r.md", "docs", "01")):
        _rp_refused(top, "order", "U-1", page, "1.24.3", body, root=root, major=major)
    for version, want in (("1.2.3.4", 997997), ("1.x.5", 999995), ("1.2rc.7b", 997993), ("2026.12", 988000),
                          ("1.0.5000", 999001), ("1.5000.5000", 1), ("v3", 1000000)):
        _eq(_rp_order(version), want, version)


def case_release_page_internal_and_marker(tmp):
    """F6-D5 step 5, R28: an internal unit's page holds, after its frontmatter, <!-- docs-visibility: internal -->,
    then the page-level marker, then the body, and a public unit's the marker first; backlog-run.md section 10.2's
    test, run from its text, holds each at its visibility and fails it at the other. An empty body leaves the marker the
    page's last line. A unit whose type, audience or
    visibility is absent or outside its class is exit 2, nothing written."""
    top = _rp_repo(tmp, [("U-I", '"1.0"', "internal"), ("U-P", '"1.0"', "public")],
                   {"docs/internal/index.md": RP_NONE, "docs/whats-new/v1/index.md": RP_NONE})
    body = _rp_body(tmp)
    obj = _rp_ok(top, "U-I", "docs/internal/whats-new/1.0.md", "1.0", body)
    _eq(obj["created_dirs"], ["docs/internal/whats-new"], "the directory made")
    page = os.path.join(top, "docs", "internal", "whats-new", "1.0.md")
    _eq(_bytes_of(page), _rp_page(_rp_front("1.0", vis="internal"), internal=True), "internal, byte for byte")
    _true(_bytes_of(page).index(VISIBILITY_MARKER.encode()) < _bytes_of(page).index(_ec_marker().encode())
          < _bytes_of(page).index(RP_BODY), "the internal line, then the marker, then the body")
    _eq((_br_marker_test(page, "internal"), _br_marker_test(page, "public")), (0, 1), "section 10.2, internal")
    _rp_ok(top, "U-P", "docs/whats-new/v1/1.0.md", "1.0", body)
    page = os.path.join(top, "docs", "whats-new", "v1", "1.0.md")
    _eq(_bytes_of(page), _rp_page(_rp_front("1.0")), "public, byte for byte")
    _eq((_br_marker_test(page, "public"), _br_marker_test(page, "internal")), (0, 1), "section 10.2, public")
    _rp_ok(top, "U-P", "docs/whats-new/v1/none.md", "1.0", _rp_body(tmp, b""))
    _eq(_bytes_of(os.path.join(top, "docs/whats-new/v1/none.md")), _rp_page(_rp_front("1.0"), b""), "an empty body")
    obj = _rp_ok(top, "U-I", "internal/1.0.md", "1.0", body, root=".")
    _eq(obj["created_dirs"], ["internal"], "under --root ., internal/")
    data = _rp_units(("U-I", '"1.0"', "internal"), ("U-P", '"1.0"', "public"))
    for old, new in (("visibility: public", "visibility: secret"), ("    visibility: public\n", ""),
                     ("visibility: public", "visibility: 'public '"), ("type: explanation", "type: How-To"),
                     ("    type: explanation\n", ""), ("type: explanation", "type: [explanation]"),
                     ("audience: user", "audience: yes")):
        _put(top, new.join(data.rsplit(old, 1)))  # U-P's line, the last unit's
        before = _rp_tree(top)
        code, out, err = _rp(top, "U-P", "docs/whats-new/v1/w.md", "1.0", body)
        _refused(code, out, err, WHY_RP_UNIT)
        _eq((_IO["writes"], _rp_tree(top)), (0, before), "nothing written: %r" % new)


def case_release_page_hash_refused(tmp):
    """R12: a body file whose sha256 is not --sha256 refuses hash; an evidence-contract reference giving no
    page-level marker by its phrase -- none after it, one holding a bidirectional control, or no file -- refuses
    marker; an --id no entry, or two entries, hold, or one whose entry names no one release surface -- the unit naming
    none, two surfaces of that id, a surface of kind task, or one whose kind is absent or given
    twice -- refuses unit (Task 3.2's review, I1); and a --version that is not, whole, the title of that release
    surface -- another title, or one given twice -- refuses version: each exit 3, no page and no directory written. A
    --body that is no regular file is exit 2."""
    top = _rp_repo(tmp, [("U-1", '"1.0"', "public")], {"docs/whats-new/v1/index.md": RP_NONE})
    body, page = _rp_body(tmp), "docs/whats-new/v9/1.0.md"
    _rp_refused(top, "hash", "U-1", page, "1.0", (body[0], hashlib.sha256(b"other").hexdigest()))
    _rp_refused(top, "version", "U-1", page, "1.1", body)
    _rp_refused(top, "version", "U-1", page, "1.0.0", body)
    _rp_refused(top, "unit", "U-9", page, "1.0", body)
    fx = os.path.join(tmp, "fx")
    os.mkdir(fx)
    real = _ec_text()
    for name, text in (("none.md", real.replace(EC_MARKER_PHRASE + "`", EC_MARKER_PHRASE + "the marker `")),
                       ("bidi.md", real.replace(EC_MARKER_PHRASE + "`[NEEDS CLARIFICATION: ",
                                                EC_MARKER_PHRASE + "`[NEEDS CLARIFICATION: \u202e")),
                       ("absent.md", None)):
        if text is not None:
            _nav_put(fx, name, text)
        _with("EC_PATH", os.path.join(fx, name), lambda: _rp_refused(top, "marker", "U-1", page, "1.0", body))
    data = _rp_units(("U-1", '"1.0"', "public"))
    for word, text in (("unit", _rp_units(("U-1", '"1.0"', "public"), ("U-1", '"1.0"', "public"))),
                       ("unit", data.replace("    surface: S-U-1\n", "    surface: null\n")),
                       ("unit", _rp_units(("U-1", '"1.0"', "public"), ("U-2", '"1.0"', "public")).replace(
                           "S-U-2", "S-U-1")),
                       ("unit", data.replace("    kind: release\n", "    kind: task\n")),
                       ("unit", data.replace("    kind: release\n", "")),
                       ("unit", data.replace("    kind: release\n", "    kind: release\n    kind: release\n")),
                       ("unit", data.replace("    kind: release\n", "    kind: 'release '\n")),
                       ("version", data.replace('    title: "1.0"\n    roles', '    title: "1.0"\n    title: "1.0"\n'
                                                                              '    roles', 1)),
                       ("version", data.replace('    title: "1.0"\n    roles', '    title: "1.0.0"\n    roles', 1))):
        _true(text != data, "the variant differs from the backlog: %r" % word)
        _put(top, text)
        _rp_refused(top, word, "U-1", page, "1.0", body)
    _put(top, data)
    os.symlink(body[0], os.path.join(tmp, "body-link"))
    for path in (os.path.join(tmp, "body-link"), os.path.join(tmp, "absent"), tmp):
        before = _rp_tree(top)
        code, out, err = _rp(top, "U-1", page, "1.0", (path, body[1]))
        _refused(code, out, err, WHY_RP_BODY)
        _eq((_IO["writes"], _rp_tree(top)), (0, before), "nothing written: %s" % path)
    _eq(_rp_ok(top, "U-1", page, "1.0", body)["created_dirs"], ["docs/whats-new/v9"], "then the page is written")


def case_release_page_surface_on_one_line(tmp):
    """E9-12: a release surface a hand wrote as a flow mapping on its line, its lists in it, is read as one in block form
    is, a comma after its last pair or none: the page is written, and a version, a kind and an id that is not its own are
    refused for what they are. A walkthrough's mapping, which a walk verb writes without that comma, is no such mapping."""
    for k, (title, word, comma) in enumerate((
            ("\"2.4\"", None, ""), ("'2.4'", None, ""), ("2.4", None, ""), ("\"2.5\"", "version", ""),
            ("\"2.4\", kind: task", "unit", ""), ("[2.4]", "version", ""), ("\"2.4\"", None, ","), ("2.4", None, " , "),
            ("\"2.5\"", "version", ","), ("\"2.4\", kind: task", "unit", ","))):
        units = _rp_units(("U-1", '"2.4"', "public"))
        at, end = units.index("  - id: S-U-1\n"), units.index("units:\n")
        units = units[:at] + ("  - { id: S-U-1, kind: release, title: %s, roles: [customer, admin], evidence: "
                              "[{ repo: specs, path: %s }], volatility: medium%s }   # by hand\n" % (title, RD_A, comma)
                              ) + units[end:]
        top = _nav_repo(tmp, {"docs/whats-new/index.md": RP_NONE, BACKLOG_PATH: units}, "docs%d" % k)
        _eq(_check(top)["shape"], "ok", title)
        if word is None:
            _rp_ok(top, "U-1", "docs/whats-new/2.4.md", "2.4", _rp_body(tmp))
        else:
            _rp_refused(top, word, "U-1", "docs/whats-new/2.4.md", "2.4", _rp_body(tmp))
    for text in ("{ a: 1, }", "{ a: 1 , }", "{ a: [1], }", "{ a: [1] }"):
        _eq(_flow_pairs(text), None, "without nested: " + text)
        _eq([key for key, _ in _flow_pairs(text, True)], ["a"], "with it: " + text)
    for text in ("{ , }", "{ a: 1,, }", "{ a: 1, b }", "{ \"a\": 1 }"):
        _eq((_flow_pairs(text), _flow_pairs(text, True)), (None, None), "either way: " + text)


def case_release_page_exclusive(tmp):
    """R12: an entry at --page -- a file, or a link naming nothing -- refuses exists, the entry as it was; a page
    path through a symbolic-link directory, under a --root that is a link or absent, or through a file refuses
    place, and so does an internal unit's page outside <root>/internal/ (R28), and a directory on the path swapped for
    another between its lstat and its open (Task 3.2's review, M2): each nothing written. A missing directory is made
    one segment at a time and printed in created_dirs. After a directory is made, each refusal removes what this call
    made, deepest first and only where it is empty and still its own: an entry another writer put there, or a made
    directory another writer swapped for a link, or for a directory of theirs that is not empty (M1), is left, nothing
    written into it, and the call exits 2, never 3; a write or a mkdir that fails is exit 2, what it made removed."""
    top = _rp_repo(tmp, [("U-1", '"1.0"', "public"), ("U-I", '"1.0"', "internal")],
                   {"docs/whats-new/v1/index.md": RP_NONE, "docs/whats-new/v1/1.0.md": "theirs\n",
                    "docs/guides/a.md": RP_NONE, "docs/internal/index.md": RP_NONE})
    wn = os.path.join(top, "docs", "whats-new")
    os.symlink("v1", os.path.join(wn, "link"))
    os.symlink("nowhere.md", os.path.join(wn, "v1", "gone.md"))
    os.symlink("docs", os.path.join(top, "site"))
    body = _rp_body(tmp)
    for uid, page, root, word in (("U-1", "docs/whats-new/v1/1.0.md", "docs", "exists"),
                                  ("U-1", "docs/whats-new/v1/gone.md", "docs", "exists"),
                                  ("U-1", "docs/whats-new/link/2.md", "docs", "place"),
                                  ("U-1", "site/whats-new/v1/2.md", "site", "place"),
                                  ("U-1", "docs/guides/a.md/2.md", "docs", "place"),
                                  ("U-1", "other/whats-new/2.md", "other", "place"),
                                  ("U-I", "docs/whats-new/v1/i.md", "docs", "place"),
                                  ("U-I", "docs/whats-new/v3/i.md", "docs", "place"),
                                  ("U-I", "docs/internal.md", "docs", "place")):
        _rp_refused(top, word, uid, page, "1.0", body, root=root)
    _eq(_bytes_of(os.path.join(wn, "v1", "1.0.md")), b"theirs\n", "the file as it was")
    _eq(os.path.lexists(os.path.join(wn, "v1", "nowhere.md")), False, "nothing made through the link")
    _eq(_rp_ok(top, "U-1", "docs/whats-new/v3/1.0.md", "1.0", body)["created_dirs"], ["docs/whats-new/v3"], "v3")
    _eq(_rp_ok(top, "U-1", "docs/whats-new/v4/a/b/1.0.md", "1.0", body)["created_dirs"],
        ["docs/whats-new/v4", "docs/whats-new/v4/a", "docs/whats-new/v4/a/b"], "one segment at a time")
    v1 = sorted(os.listdir(os.path.join(wn, "v1")))

    def taken(*args):  # the create meets an entry another writer made after the test, nothing there in fact
        raise FileExistsError(errno.EEXIST, "taken (the self-test's)")
    before = _rp_tree(top)
    code, out, err = _with("_create_at", taken, lambda: _rp(top, "U-1", "docs/whats-new/v5/a/1.0.md", "1.0", body))
    _eq((code, _obj(out), err, _rp_tree(top)), (3, {"refused": "exists"}, "", before), "made, then removed: exists")
    real_create = _create_at

    def theirs(dfd, name, *args):  # another writer's file lands in the directory this call made
        fd = os.open(name, os.O_WRONLY | os.O_CREAT, 0o644, dir_fd=dfd)
        os.write(fd, b"theirs\n")
        os.close(fd)
        return real_create(dfd, name, *args)
    code, out, err = _with("_create_at", theirs, lambda: _rp(top, "U-1", "docs/whats-new/v6/a/1.0.md", "1.0", body))
    _refused(code, out, err, WHY_RP_LEFT)
    _eq(_bytes_of(os.path.join(wn, "v6", "a", "1.0.md")), b"theirs\n", "their file left as it was")

    def failing(fd, data):
        os.write(fd, data[:3])
        raise OSError(errno.EIO, "failed (the self-test's)")
    before = _rp_tree(top)
    code, out, err = _with("_rd_write", failing, lambda: _rp(top, "U-1", "docs/whats-new/v7/a/1.0.md", "1.0", body))
    _refused(code, out, err, WHY_RP_WRITE)
    _eq(_rp_tree(top), before, "a failed write: the page and its directories removed")
    real_mkdir, made = _make_page_dir, []

    def denied(name, dfd):
        made.append(name)
        if len(made) == 2:
            raise OSError(errno.EACCES, "denied (the self-test's)")
        real_mkdir(name, dfd)
    code, out, err = _with("_make_page_dir", denied, lambda: _rp(top, "U-1", "docs/whats-new/v8/a/1.0.md", "1.0",
                                                                    body))
    _refused(code, out, err, WHY_RP_DIR)
    _eq(_rp_tree(top), before, "a failed mkdir: the directory made before it removed")

    def swapped(name, dfd):  # another writer swaps the directory just made for a link into whats-new/v1
        real_mkdir(name, dfd)
        if name == "a":
            os.rmdir(name, dir_fd=dfd)
            os.symlink(os.path.join(wn, "v1"), name, dir_fd=dfd)
    code, out, err = _with("_make_page_dir", swapped, lambda: _rp(top, "U-1", "docs/whats-new/v9/a/1.0.md", "1.0",
                                                                     body))
    _refused(code, out, err, WHY_RP_LEFT)
    _eq((sorted(os.listdir(os.path.join(wn, "v1"))), os.path.islink(os.path.join(wn, "v9", "a"))), (v1, True),
        "nothing written through the link, which is left")
    theirs_dir = os.path.join(top, "docs", "theirs")
    _nav_put(theirs_dir, "keep.txt", "theirs\n")

    def filled(name, dfd):  # another writer swaps the directory just made for a real one holding a file (M1)
        real_mkdir(name, dfd)
        if name == "e1":
            os.rmdir(name, dir_fd=dfd)
            os.rename(theirs_dir, os.path.join(wn, "e1"))
    code, out, err = _with("_make_page_dir", filled, lambda: _rp(top, "U-1", "docs/whats-new/e1/1.0.md", "1.0", body))
    _refused(code, out, err, WHY_RP_LEFT)
    _eq(sorted(os.listdir(os.path.join(wn, "e1"))), ["keep.txt"], "nothing written into their directory, left as is")
    sw, real_lstat, swaps = os.path.join(top, "docs", "sw"), _lstat_at, []
    os.mkdir(sw)

    def moved(name, dfd):  # a directory on the path swapped for another between its lstat and its open (M2)
        st = real_lstat(name, dfd)
        if name == "sw" and not swaps:
            swaps.append(name)
            os.rename(sw, sw + "-old")
            os.mkdir(sw)
        return st
    code, out, err = _with("_lstat_at", moved, lambda: _rp(top, "U-1", "docs/sw/1.0.md", "1.0", body))
    _eq((code, err, _obj(out) if code == 3 else out), (3, "", {"refused": "place"}), "swapped between lstat and open")
    _eq((swaps, os.listdir(sw), os.listdir(sw + "-old")), (["sw"], [], []), "nothing written in either")


def case_release_page_yaml_quoting(tmp):
    """F6-D5 step 5, UB section 3.3 step 2: --version 1.0 writes title: "1.0", which a plain scalar would not hold
    as text, and a version holding + is quoted too, in title and description alike; the surface's title is compared
    as the backlog holds it, its quotes and escapes read; each other value is written double-quoted only where a
    plain one would not hold it -- a value holding ': ' or ' #', opening with a YAML indicator, holding [, ], {, }
    or , inside a flow mapping, or one YAML reads as no string -- \\ and " escaped."""
    top = _rp_repo(tmp, [("U-1", "'1.0'", "public"), ("U-2", '"1.0+build.5"', "public"), ("U-3", "2.0", "public"),
                         ("U-4", '"1\\x2e1"', "public")], {"docs/whats-new/v1/index.md": RP_NONE})
    body = _rp_body(tmp)
    for uid, version in (("U-1", "1.0"), ("U-2", "1.0+build.5"), ("U-3", "2.0"), ("U-4", "1.1")):
        _rp_ok(top, uid, "docs/whats-new/v1/%s.md" % uid, version, body)
        data = _bytes_of(os.path.join(top, "docs", "whats-new", "v1", uid + ".md"))
        _eq(data, _rp_page(_rp_front(version)), version + ", byte for byte")
        _true(data.startswith(('---\ntitle: "%s"\ndescription: "What changed in %s."\n' % (version, version)).encode()),
              version + ": title and description double-quoted")
    for value, flow, want in (("explanation", False, "explanation"), (RP_OID, True, RP_OID), ("1" * 40, True,
                                                                                             '"' + "1" * 40 + '"'),
                              ("12345e7", True, '"12345e7"'), ("a: b", False, '"a: b"'), ("a #b", False, '"a #b"'),
                              ("@a", False, '"@a"'), ("-a", False, '"-a"'), ("a,b", False, "a,b"),
                              ("a,b", True, '"a,b"'), ("a]b", True, '"a]b"'), ("null", False, '"null"'),
                              ("a:", False, '"a:"'), ('"a\\b', False, '"\\"a\\\\b"'), ("", False, '""'),
                              ("specifications/Привет/release-notes.md", True,
                               "specifications/Привет/release-notes.md")):
        _eq(_yaml_scalar(value, flow), want, "%r, flow %s" % (value, flow))


def case_release_page_argv_utf8(tmp):
    """R-E1: each argument release-page writes into the page is read as UTF-8 whatever the locale's codec: a --path
    under a folder named in Cyrillic, given as the surrogate-escaped text os.fsdecode gives under an ASCII codec, is
    written into evidence: as its UTF-8 text; a --path, --version, --commit, --review-by or --today whose bytes are
    not strict UTF-8, or that no bytes give, is exit 3 encoding, nothing read, run or written, no directory included.
    Each argument outside its class, a flag missing or given twice, or --flag=value, is exit 2, nothing read, run or
    written; --repo no work tree's top level is exit 2 too."""
    rel = "specifications/Привет/release-notes.md"
    top = _rp_repo(tmp, [("U-1", '"1.0"', "public")], {"docs/whats-new/v1/index.md": RP_NONE})
    body, page = _rp_body(tmp), "docs/whats-new/v9/1.0.md"

    def held(text):  # the text a process whose locale codec is ASCII holds for the argument's bytes
        return text.encode("utf-8").decode("ascii", "surrogateescape")
    _rp_ok(top, "U-1", "docs/whats-new/v1/1.0.md", "1.0", body, paths=(held(rel), RD_A))
    data = _bytes_of(os.path.join(top, "docs", "whats-new", "v1", "1.0.md"))
    _eq(data, _rp_page(_rp_front("1.0", paths=(rel, RD_A))), "written as UTF-8 text")
    _true(("path: %s, ref" % rel).encode("utf-8") in data, "the folder's name in UTF-8")
    bad = b"\xd0".decode("ascii", "surrogateescape")
    base = _rp_argv(top, "U-1", page, "1.0", body)

    def swap(flag, value):
        argv = list(base)
        argv[argv.index(flag) + 1] = value
        return argv
    before = _rp_tree(top)
    for argv in (swap("--path", "specifications/" + bad + "/release-notes.md"),
                 swap("--path", "specifications/a\ud800/release-notes.md"), base + ["--path", RD_A + bad],
                 swap("--version", "1." + bad), swap("--commit", RP_OID[:-1] + bad),
                 swap("--review-by", RP_REVIEW + bad), swap("--today", "2026-12-1" + bad)):
        code, out, err = _call(argv)
        _eq((code, _obj(out) if code == 3 else out, err), (3, {"refused": "encoding"}, ""), "encoding: %r" % argv)
        _eq((dict(_IO), _rp_tree(top)), ({"git": 0, "reads": 0, "writes": 0}, before), "nothing read, run or written")
    for argv, why in ((swap("--id", "U 1"), WHY_ID), (swap("--root", "docs/"), WHY_NAV_ROOT),
                      (swap("--root", ".."), WHY_NAV_ROOT), (swap("--page", "docs/whats-new/v9/1.0.txt"), WHY_NAV_PAGE),
                      (swap("--page", "other/1.0.md"), WHY_NAV_PAGE), (swap("--version", "1.0é"), WHY_RP_VERSION),
                      (swap("--version", "Release 1.0"), WHY_RP_VERSION), (swap("--commit", "HEAD"), WHY_COMMIT),
                      (swap("--path", "specifications/PRD-1/ard.md"), WHY_RELEASE_PATH),
                      (swap("--path", "specifications/a\u202eb/release-notes.md"), WHY_RELEASE_PATH),
                      (swap("--review-by", "2027-02-30"), WHY_RP_DATE), (swap("--today", "20261210"), WHY_RP_DATE),
                      (swap("--body", "release-body.md"), WHY_RP_BODY_PATH),
                      (swap("--sha256", "A" * 64), WHY_RP_SHA256), (swap("--sha256", body[1][:-1]), WHY_RP_SHA256),
                      (base + ["--order", "--major", "1x"], WHY_RP_MAJOR),
                      (base + ["--order"], WHY_USAGE), (base + ["--major", "1"], WHY_USAGE),
                      (base + ["--order", "--order", "--major", "1"], WHY_USAGE),
                      (base + ["--id", "U-1"], WHY_USAGE), (base + ["--version", "1.0"], WHY_USAGE),
                      (base + ["--title", "1.0"], WHY_USAGE), (base[:-2], WHY_USAGE),
                      ([a for a in base if a not in ("--path", RD_A)], WHY_USAGE),
                      (base[:5] + ["--root=docs"] + base[7:], WHY_USAGE), (swap("--repo", os.path.join(tmp, "absent")),
                                                                           WHY_REPO)):
        code, out, err = _call(argv)
        _refused(code, out, err, why)
        _eq((dict(_IO), _rp_tree(top)), ({"git": 0, "reads": 0, "writes": 0}, before), "%r: nothing read or run" % why)
    code, out, err = _call(swap("--repo", os.path.join(top, "docs")))
    _refused(code, out, err, WHY_NOT_TOP)
    _eq((_IO["reads"], _IO["writes"], _rp_tree(top)), (0, 0, before), "not a top level: nothing read or written")


# ARGV-LOCALE: a python, python3 or python3.<n> followed, past blanks or a line continuation, by a flag or a <, or by a
# < with no blank before it -- python3<<'EOF' and python3<prog.py are shell too -- the places the inline-program lint
# holds to INLINE_LEAD. A < or a flag is required, so a name in prose, or a key such as python-version: "3.12", is none.
INLINE_NAMED = re.compile(r"\bpython3?(?:\.\d+)?(?:(?:[ \t]+|[ \t]*\\\n[ \t]*)+(?=[-<])|(?=<))")


def _inline_scan(text):
    """The inline-program lint over one text: (outside, found) -- outside the line of each place INLINE_NAMED finds
    that does not open python3 and INLINE_FLAGS, whole, a line continuation read as a blank, and found the count of
    those that do and open a program, -c and a quote, or - for stdin."""
    lead = "python3 " + " ".join(INLINE_FLAGS)
    outside, found = [], 0
    for m in INLINE_NAMED.finditer(text):
        at, end = m.start(), len(lead)
        words = re.sub(r"[ \t]*\\\n[ \t]*", " ", text[at:at + 400])
        if not words.startswith(lead) or re.match(r"[^\s`]", words[end:end + 1]):
            outside.append(text.count("\n", 0, at) + 1)
        elif words.startswith((" -c '", ' -c "', " - "), end):
            found += 1
    return outside, found


def case_inline_programs_utf8(tmp):
    """ARGV-LOCALE: every inline program in docs-workflows' commands, references, agents, skills and hooks runs in
    UTF-8 mode -- each python, python3 or python3.<n> there followed, past blanks or a line continuation, by a flag
    or a < (a program read from stdin), or by a < with no blank before it, opens python3 and INLINE_FLAGS, whole, a
    line continuation read as a blank: a program's lead, INLINE_LEAD, its double-quoted form or its here-document
    form, python3 -I -X utf8 -, or the lead named in prose -- so it decodes its arguments, and its stdin, as UTF-8
    whatever the locale, as it reads its files; those files hold at least one program so led, so the case is never
    vacuous. The lint's own rows: each shape a program can take without the lead is caught -- a stdin program with
    and without a blank before its <, a flag on a continued line, python3.<n>, -c alone, python - and a tab -- and
    each led one, a continued lead, a lead split after -I, a stdin lead, a prose name and a python-version: key pass.
    And this script finds no program by a lead without -X utf8, and runs none without it: each case finds one by
    INLINE_LEAD and runs it with INLINE_FLAGS, as its command does."""
    lead = "python3 " + " ".join(INLINE_FLAGS)
    plugin = os.path.join(HERE, os.pardir)
    found, outside = 0, []
    for sub in ("commands", "references", "agents", "skills", "hooks"):
        for dirpath, dirnames, filenames in os.walk(os.path.join(plugin, sub)):
            dirnames.sort()
            for name in sorted(filenames):
                path = os.path.join(dirpath, name)
                with open(path, encoding="utf-8") as fh:
                    out, n = _inline_scan(fh.read())
                outside += ["%s:%d" % (os.path.relpath(path, plugin), line) for line in out]
                found += n
    _eq(outside, [], "each program opens %s" % lead)
    _true(found > 0, "the commands, references, agents, skills and hooks hold an inline program")
    for text in ("python3<<'EOF'\nprint(1)\nEOF\n", 'python3<prog.py "$x"\n', "python3 <<'EOF'\nprint(1)\nEOF\n",
                 "python3 \\\n  -I -c 'print(1)'\n", "python3.13 -I -c 'print(1)'\n", 'python3 -c "print(1)" "$1"\n',
                 "python - <<'EOF'\nprint(1)\nEOF\n", "python3\t-I -X utf8 -c 'print(1)'\n",
                 "python3.13 -I -X utf8 -c 'print(1)'\n"):
        _eq(_inline_scan(text)[0], [1], "the lint catches %r" % text.split("\n")[0])
    for text, n in (("python3 -I -X utf8 -c 'print(1)'\n", 1), ("python3 \\\n  -I -X utf8 -c 'print(1)'\n", 1),
                    ("python3 -I \\\n  -X utf8 -c 'print(1)'\n", 1), ("python3 -I -X utf8 - <<'EOF'\nEOF\n", 1),
                    ("Run it with python3, which the image ships.\n", 0), ('python-version: "3.12"\n', 0)):
        _eq(_inline_scan(text), ([], n), "the lint passes %r" % text.split("\n")[0])
    for path in (os.path.abspath(__file__), SELFTEST_PATH):
        with open(path, encoding="utf-8") as fh:
            own = fh.read()
        for old in ("python3 -I" + " -c '", '"-I", ' + '"-c"'):
            _eq(own.count(old), 0, "%s finds or runs a program by %r" % (os.path.basename(path), old))

# What a child interpreter prints of its UTF-8 mode and its file system encoding, for case_utf8_restart.
UTF8_PROBE = "import sys; print(sys.flags.utf8_mode, sys.getfilesystemencoding())"


def _single_byte_locale(env):
    """The first locale `locale -a` lists under which this interpreter, its UTF-8 mode off, decodes its
    arguments by a single-byte codec -- ISO-8859-1 or -15, say, where each byte of a UTF-8 é reads as a character of
    its own -- probed in that order, at most 25 names, those whose name says UTF-8 and C and POSIX passed over; or
    None where locale is absent or none of those probed is one."""
    try:
        listed = subprocess.run(["locale", "-a"], capture_output=True, stdin=subprocess.DEVNULL, timeout=30).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    names = [n for n in listed.decode("ascii", "replace").split()
             if n not in ("C", "POSIX") and not re.search(r"utf-?8", n, re.I)]
    for name in names[:25]:
        ran = subprocess.run([sys.executable, "-c", UTF8_PROBE], env=dict(env, LC_ALL=name, LANG=name),
                             capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
        got = ran.stdout.split()
        try:
            codec = codecs.lookup(got[1].decode("ascii")).name if len(got) == 2 and got[0] == b"0" else None
        except LookupError:
            codec = None
        if codec not in (None, "utf-8", "ascii") and len(b"\xc3\xa9".decode(codec, "replace")) == 2:
            return name
    return None


def case_utf8_restart(tmp):
    """Started as its commands start it, with no -X utf8, under a codec that is not UTF-8, the script starts itself again
    in UTF-8 mode before main: run under the C locale and under the first single-byte locale locale -a offers (skipped,
    and said so, where there is none), each with coercion and UTF-8 mode off, export --omit docs/café, the omit handed as
    its UTF-8 bytes, leaves that folder out; where the probe shows the locale's codec is not UTF-8, the same run given
    -X utf8=0, which the script keeps, does not -- so the start is what decodes it -- and the start does not repeat,
    the run ending within its timeout."""
    script = os.path.abspath(__file__)
    top, oid = _src(tmp, {"docs/café/page.md": b"# p\n", "src/x.py": b"x = 1\n"})
    env = {k: v for k, v in os.environ.items() if not k.startswith(("LC_", "LANG", "PYTHON"))}
    env.update({"PYTHONCOERCECLOCALE": "0", "PYTHONUTF8": "0"})
    legs = [("C", dict(env, LC_ALL="C", LANG="C"))]
    single = _single_byte_locale(env)
    if single is None:
        print("     utf8_restart: locale -a offers no single-byte locale here, so the leg under one is skipped")
    else:
        legs.append((single, dict(env, LC_ALL=single, LANG=single)))
    for k, (loc, leg) in enumerate(legs):
        probe = subprocess.run([sys.executable, "-c", UTF8_PROBE], env=leg, capture_output=True,
                               stdin=subprocess.DEVNULL, timeout=60).stdout.split()
        _true(len(probe) == 2, "the probe names UTF-8 mode and the file system encoding under %s" % loc)
        needs = probe[0] == b"0" and codecs.lookup(probe[1].decode("ascii")).name != "utf-8"
        for flags in ([], ["-X", "utf8=0"]):
            d = os.path.join(tmp, "x%d%s" % (k, "-off" if flags else ""))
            os.mkdir(d)
            ran = subprocess.run([sys.executable, *flags, script, "export", "--repo", top, "--commit", oid, "--out",
                                  os.path.join(d, "out"), "--manifest", os.path.join(d, "out.files"), "--whole",
                                  "--omit", "docs/café"], env=leg, capture_output=True, stdin=subprocess.DEVNULL,
                                 timeout=120)
            try:
                obj = json.loads(ran.stdout.decode("utf-8")) if ran.returncode == 0 else None
            except ValueError:
                obj = None
            right = obj is not None and (obj["files"], obj["omitted"]) == (1, {"docs/café": 1})
            if not flags or not needs:
                _eq((ran.returncode, ran.stderr), (0, b""), "export under %s, started %s"
                    % (loc, flags or "as a command starts it"))
                _true(right, "under %s, docs/café left out, read as UTF-8: %r" % (loc, obj))
            else:
                _true(not right, "under %s, given -X utf8=0, docs/café is not read as UTF-8" % loc)


CASES = (case_bf_sample_in_shape, case_crlf_ok, case_byte_order_mark, case_unprotected_named, case_formatter_form_told,
         case_formatter_stops_pinned, case_quoted_scalars_in, case_block_scalar_out,
         case_quoted_multiline_out, case_flow_question_out,
         case_flow_items_out, case_top_key_twice_out, case_flow_multiline_out, case_continuation_out, case_nested_continuation_out,
         case_anchor_alias_tag_tab_out, case_control_out, case_encoding_out, case_key_out, case_second_id_out,
         case_duplicate_status_out, case_column0_entries_out, case_nbsp_indent_out, case_trailing_text_out,
         case_status_missing_out, case_status_flow_out, case_document_start_line_one_only,
         case_entry_indent_non_id_out, case_too_large_out,
         case_units_twice_out, case_units_flow_out, case_units_empty_ok, case_under_indent_out, case_id_quoted_out,
         case_duplicate_id, case_symlink_refused, case_not_regular_refused,
         case_moved_lifecycle_order_pinned, case_moved_presumed_shallow, case_moved_presumed_orphan,
         case_moved_presumed_status_outside_five, case_moved_stale_edges, case_moved_presumed_order_untold,
         case_moved_presumed_discard, case_moved_why_causes,
         case_moved_base_read_to_shape_cap, case_moved_dropped_after_force_push, case_moved_dropped_needs_reflog,
         case_moved_budget_spent, case_moved_on_branch,
         case_ref_name_outside_class, case_ref_unreadable, case_absent_not_moved, case_twenty_cap,
         case_examined_cap, case_no_base, case_moved_working_refused, case_edit_two_keys, case_edit_tilde_null,
         case_reason_marks_compare, case_reason_marks_written, case_reason_marks_refused,
         case_reason_marks_sample, case_edit_page_path_unset, case_edit_backlog_out_of_diffs, case_edit_page_path_set, case_edit_page_path_same, case_edit_no_page_path_key, case_edit_refused_content,
         case_edit_changed_while_reading, case_edit_changed_after_write, case_edit_undo_blocked, case_edit_undo_failed,
         case_edit_undo_failed_over_another_writer, case_edit_undo_failed_unreadable,
         case_edit_noop, case_edit_protects,
         case_edit_not_a_repository, case_edit_undo, case_bad_args, case_page_path_hidden_segment,
         case_root_form_program,
         case_own_moves_open_draft_branch, case_own_moves_real_move, case_own_moves_no_merge_base,
         case_own_moves_merge_base_unreadable, case_own_moves_landed_merge, case_own_moves_landed_squash,
         case_own_moves_landed_rebase, case_own_moves_reopened, case_own_moves_discarded, case_moved_ref_in_head,
         case_own_moves_base_line_unread, case_own_moves_landed_by_a_merge_of_it, case_moved_past_landed_refs, case_own_moves_unchanged_without_flag, case_own_moves_bad_args,
         case_base_merge_commit, case_base_squash_branch_deleted, case_base_own_draft_not_moved,
         case_base_reset_on_branch_not_moved, case_base_criss_cross_every_merge_base, case_base_shallow_unknown,
         case_base_orphan_unknown, case_base_fork_backlog_unreadable,
         case_local_base_unpushed_move, case_local_base_diverged, case_local_base_behind_not_read,
         case_local_base_holds_working_branch, case_local_base_same_draft_on_origin, case_local_base_head_on_it,
         case_local_base_shallow_unknown, case_ref_named_as_a_base,
         case_edit_from_refused, case_edit_from_ok, case_edit_walkthrough_unset, case_edit_walkthrough_other,
         case_edit_walkthrough_same, case_edit_walkthrough_cleared, case_edit_clear_stale_reason,
         case_edit_stale_trace, case_edit_trace_stops_merge,
         case_edit_readback_pinned,
         case_edit_no_walkthrough_key, case_edit_block_sets, case_edit_block_refused,
         case_edit_no_blocked_by_key, case_edit_record_noop, case_edit_new_flags_bad_args,
         case_export_whole_tree, case_export_links_not_followed, case_export_submodule_skipped,
         case_export_name_out_of_class, case_export_ignore_files_renamed, case_export_large_file_skipped,
         case_export_over_cap, case_export_commit_absent, case_export_paths_at_ref, case_export_path_states,
         case_export_accented_names, case_export_omit, case_top_return_filtered,
         case_top_return_filter_dir_pinned,
         case_export_out_refused, case_export_bare_repo_refused, case_export_bad_args, case_export_no_filter_run,
         case_export_timeout, case_export_name_collision, case_export_renamed_in_any_case,
         case_export_parent_ignore_files, case_export_blob_absent,
         case_walk_ec_example_in_shape, case_walk_ec_result_example, case_walk_block_result_in,
         case_walk_unknown_outcome_out, case_walk_observed_on_confirmed_out, case_walk_step_opener_out,
         case_walk_step_number_out, case_walk_action_out, case_walk_top_key_out, case_walk_block_scalar_out,
         case_walk_too_large_out, case_walk_stamp_states, case_walk_stamp_writes_and_clears, case_walk_stamp_replaces,
         case_walk_record_escapes, case_walk_record_markup_is_text, case_walk_record_replaces_block_result,
         case_walk_record_multiline_refused, case_walk_record_missing_observed_refused,
         case_walk_record_note_on_confirmed_refused, case_walk_record_step_absent, case_walk_new_canonical,
         case_walk_new_from_refused, case_walk_append_after_last, case_walk_append_no_steps,
         case_walk_symlink_refused, case_walk_bad_args, case_walk_changed_while_reading,
         case_walk_changed_after_write, case_walk_counts, case_id_class_matches_walkthrough_flag,
         case_id_class_bad_args, case_walk_stamp_page_bounded, case_walk_flow_duplicate_key_out,
         case_walk_too_large_and_overflow, case_walk_whitespace_is_no_text, case_constants_assigned_once,
         case_export_blob_line_pinned, case_capture_export_line_pinned, case_walk_many_keys_read_in_time,
         case_walk_shape_paragraph_pinned,
         case_slot_comment_pinned, case_states_definition_pinned,
         case_visibility_marker_pinned, case_walk_examples_protected, case_walk_protection_kept, case_walk_mend,
         case_walk_mend_record, case_walk_mend_record_list, case_walk_mend_compares_values, case_walk_mend_stops_pinned,
         case_shape_paragraph_pinned, case_callers_rule_found, case_marker_phrase_pinned,
         case_record_new_written, case_record_append_differs_escaped, case_record_not_done_digest,
         case_record_digest_vectors, case_record_answer_rules, case_record_shape_refuses_captures_stamp,
         case_record_form_reasons, case_record_roles, case_record_covers, case_record_after_drops,
         case_record_crlf_in_form, case_record_symlink_refused, case_record_new_exists, case_record_append_absent,
         case_record_bad_args, case_record_ec_example_in_shape, case_record_form_paragraph_pinned,
         case_walk_unchanged_without_record, case_walk_record_renamed, case_walk_record_gone,
         case_walk_retarget_label, case_walk_retarget_route, case_walk_retarget_expect_rule,
         case_walk_retarget_at_once, case_walk_retarget_refused, case_walk_check_renamed_no_name,
         case_walk_check_gone_word_edge, case_walk_invisible_text, case_walk_check_renamed_untargetable,
         case_record_older_format_characters, case_blank_text_copies_pinned, case_walk_remove_step, case_walk_restore_blob_guard,
         case_walk_check_renamed_gone, case_walk_check_record_refuses_rename, case_walk_rename_name_text,
         case_walk_attest_append, case_walk_attested_reads_back, case_walk_attest_never_rewrites,
         case_walk_attest_prune, case_walk_record_attestation, case_walk_record_attestation_refused,
         case_walk_stamp_clears_attestations,
         case_walk_new_no_step, case_walk_new_no_step_refused, case_walk_append_onto_no_step,
         case_walk_check_attestations, case_walk_attestations_shape_pinned,
         case_walk_new_captures, case_walk_new_captures_refused, case_walk_check_image_outside_class,
         case_walk_check_no_image_unchanged, case_walk_new_from_record, case_walk_new_record_step_refused,
         case_walk_new_record_absent, case_walk_new_record_out_of_form, case_walk_new_unchanged_without_new_keys,
         case_walk_ec_captured_example_in_shape, case_walk_capture_keys_pinned, case_capture_image_path_pinned,
         case_image_save_writes, case_image_save_refuses_existing, case_image_save_refuses_moved_folder,
         case_image_save_hash_mismatch, case_image_save_link_fallback,
         case_capture_reader_draft_held, case_capture_reader_check_held, case_capture_reader_text_class,
         case_notes_draft_shape, case_notes_change_line, case_image_content_sniffed,
         case_capture_handoff_spec, case_capture_reader_slices_merged, case_capture_reader_none_handed, case_capture_return_notes_held,
         case_quotes_settled,
         case_page_marker_wrapped, case_claim_marker_as_formatted, case_page_marker_removed,
         case_align_wizard, case_align_tie_break_left_latest, case_align_fixed_choice,
         case_align_normalisation_and_expect, case_align_digest_pairs, case_align_left_record,
         case_align_record_step_left, case_align_nothing_pairs, case_align_prints_no_text, case_align_bad_args,
         case_moved_records_past_sixty, case_moved_records_cap_counted, case_moved_records_budget_counted, case_moved_records_keep_their_time,
         case_moved_records_outside_class_counted, case_moved_records_blobless_hundredth,
         case_moved_records_worktree_uncommitted, case_moved_records_worktree_detached,
         case_moved_records_worktree_merged_uncounted, case_moved_records_worktree_unreadable,
         case_moved_records_main_listed_by_git_dir,
         case_moved_records_worktree_states, case_moved_records_configuration_in_budget,
         case_moved_refs_git_cannot_read, case_git_called_one_way, case_git_runs_no_program, case_edit_filtered_backlog,
         case_moved_records_caps_pinned, case_moved_records_base_and_refs, case_moved_records_ahead_false,
         case_moved_records_merged_ref_left_out, case_moved_records_unkept_ref_seen, case_moved_records_any_object,
         case_moved_records_one_ls_tree_per_ref, case_moved_records_unreadable_base, case_moved_records_bad_args,
         case_moved_without_records_unchanged,
         case_nav_test_rows, case_nav_test_profile_forms, case_nav_test_executed_refused, case_nav_test_ci_host_refused,
         case_nav_test_dot_segment_refused, case_nav_test_form_refused, case_nav_test_place_refused,
         case_nav_test_room_for_one_entry,
         case_nav_test_index_never_sibling, case_nav_test_whole_token, case_nav_test_internal_visibility,
         case_nav_test_implicit_listing, case_nav_test_json_whole, case_nav_test_json_objects_no_sibling,
         case_nav_test_json_string_alone, case_nav_added_one_run_held, case_nav_added_trailing_comma_held,
         case_nav_added_json_whole, case_nav_added_changed_or_yaml_refused, case_nav_added_continuation_lines, case_nav_added_spread_flows,
         case_nav_added_run_too_long_refused, case_nav_added_two_runs_refused, case_nav_added_no_reference_refused,
         case_nav_added_crlf_held,
         case_release_drafts_listing, case_release_drafts_accented_folder, case_release_drafts_title_index,
         case_release_drafts_find, case_release_drafts_accented_find,
         case_release_drafts_doubtful, case_release_drafts_find_args,
         case_release_drafts_read_by_docs_write,
         case_release_drafts_unreleased_set_aside,
         case_release_drafts_heading_class, case_release_drafts_body_sections,
         case_release_drafts_scope_and_superseded, case_release_drafts_legacy_kept, case_release_drafts_keys_twice,
         case_release_drafts_bytes_exact, case_release_drafts_outline_refused, case_release_drafts_left_alone, case_release_drafts_html_comment,
         case_release_drafts_html_block, case_release_drafts_containers,
         case_release_drafts_separator, case_release_drafts_file_refused, case_release_drafts_absent,
         case_release_drafts_out_exclusive, case_release_drafts_rnt_pinned, case_release_drafts_argv_utf8,
         case_release_page_frontmatter, case_release_page_conventions, case_release_page_order,
         case_release_page_internal_and_marker, case_release_page_hash_refused, case_release_page_surface_on_one_line, case_release_page_exclusive,
         case_release_page_yaml_quoting, case_release_page_argv_utf8, case_inline_programs_utf8,
         case_utf8_restart)


def run_cases():
    # The script's own git drops every GIT_ variable, so the user's global git configuration is kept from it by
    # pointing HOME and XDG_CONFIG_HOME at each case's empty directory; the fixtures' git sets GIT_CONFIG_NOSYSTEM too.
    # Each case runs with _clock a _VirtualClock nothing advances, so moved's budgets -- the one reader of _clock -- are
    # reached only by a budget of 0, a deadline a case sets past, or a clock a case installs and advances itself, never
    # by the machine's speed; a case that times a budget installs its own clock (case_moved_records_budget_counted).
    saved = {k: os.environ.get(k) for k in ("HOME", "XDG_CONFIG_HOME")}
    failed = []
    try:
        for fn in CASES:
            name = fn.__name__[len("case_"):]
            with tempfile.TemporaryDirectory() as tmp:
                tmp = os.path.realpath(tmp)
                os.environ["HOME"] = os.environ["XDG_CONFIG_HOME"] = tmp
                try:
                    _with("_clock", _VirtualClock().read, lambda: fn(tmp))
                    print("ok   " + name)
                except (Exception, SystemExit) as e:  # any exception, or an argparse exit, is that case failing, and it is named
                    failed.append(name)
                    print("FAIL %s: %s: %s" % (name, type(e).__name__, e))
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    if failed:
        print("selftest: FAIL, %d of %d cases, the first %s" % (len(failed), len(CASES), failed[0]))
        return 1
    print("selftest: %d passed" % len(CASES))
    return 0
