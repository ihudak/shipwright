#!/usr/bin/env python3
"""architecture-apply.py — the deterministic half of the apply-decisions command.

  architecture-apply.py --specs <root> --specs-ref <ref> --arch <root> --arch-ref <ref> --collect
  architecture-apply.py --arch <root> --record <plan.json> [--check]
  architecture-apply.py --arch <root> --arch-ref <ref> --reviews <ard file>
  architecture-apply.py --arch <root> --arch-ref <ref> --needs-adr
  architecture-apply.py --selftest

--collect: every decided thing the architecture repository's chapters may need to say — its accepted ADRs, the
team's live decision records, the statements of the ARDs' rule-bearing sections, and the ARDs' open architecture
reviews — that its ledger, applied.yaml, holds no outcome for; with the citations of dead decisions, the decisions
no harvest has recorded, and the branches of earlier runs that are not merged.
--record: writes the outcomes a plan file names into applied.yaml, every other byte of it kept; with --check it
validates the plan and writes nothing. applied.yaml is the only file this script ever writes.
--reviews: each open architecture review of one ARD file, read as it stands on disk, with the outcome the ledger
at <arch-ref> holds for it. --needs-adr: the reviews whose outcome is that an accepted ADR has to be superseded.

What an item is, and the ledger's outcomes, are workflows-core's architecture-chapters reference. Records, ARDs and
ADRs are read by architecture-harvest.py and promotion-signals.py, loaded from beside this file, so the three never
disagree about one. Python standard library only.

Exit 0: it ran — problems are listed in the JSON. Exit 2: it could not run.
"""

import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S = _load("promotion-signals")
H = S.H
Abort = H.Abort

LEDGER = "applied.yaml"
HEADER = "# Written by /apply-decisions: what each decision changed in the chapters, or why it needed none.\napplied:\n"
OUTCOMES = ("applied", "not-needed", "refused", "needs-adr")
FIELDS = ("source", "text", "digest", "outcome", "chapters", "note", "adr")
NEEDS = {"applied": "chapters", "not-needed": "note", "refused": "note", "needs-adr": "adr"}


PLAIN_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 §._/-]*$")  # a value written bare; any other is a JSON string, valid YAML
DIGEST_RE = re.compile(r"^[0-9a-f]{16}$")
SHOWN = 120  # characters of an item's text the ledger keeps, for a person reading it


# --- the ledger --------------------------------------------------------------------------

def digest(text):
    """What tells one item's text from another: whitespace collapsed, so a statement re-wrapped is the same one."""
    return hashlib.sha256(" ".join(text.split()).encode("utf-8")).hexdigest()[:16]


def _value(raw):
    raw = raw.strip()
    if raw.startswith("["):
        got = json.loads(raw) if '"' in raw else [x.strip() for x in raw[1:-1].split(",")] if raw.endswith("]") else None
        if not isinstance(got, list) or not got or not all(isinstance(x, str) and x for x in got):
            raise ValueError
        return got
    if raw.startswith('"'):
        got = json.loads(re.sub(r'(?<=")\s+#[^"]*$', "", raw))
        if not isinstance(got, str):
            raise ValueError
        return got
    return re.sub(r"\s+#.*$", "", raw)


def _fault(e):
    """What is wrong with an entry, or None."""
    for k in e:
        if k not in FIELDS:
            return "an unknown field %s" % k
    for k in ("source", "digest", "outcome"):
        if not e.get(k):
            return "no %s" % k
    for k, v in e.items():
        if k == "chapters":
            if not isinstance(v, list) or not v or not all(isinstance(x, str) and x and "\n" not in x for x in v):
                return "chapters is not a list of ids"
        elif not isinstance(v, str) or "\n" in v or "\r" in v:
            return "%s is not one line of text" % k
    if not DIGEST_RE.match(e["digest"]):
        return "its digest is not 16 hexadecimal digits"
    if e["outcome"] not in OUTCOMES:
        return "an unknown outcome %s" % e["outcome"]
    if not e.get(NEEDS[e["outcome"]]):
        return "%s with no %s" % (e["outcome"], NEEDS[e["outcome"]])
    return None


def _parse(text):
    """([(entry, first line, line past the last)], problems), lines counted from 1. An entry with a fault is a problem,
    never an entry, and so is a line that belongs to none."""
    found, problems, cur, top = [], [], None, False

    def bad(line, detail):
        problems.append(H.problem("ledger", LEDGER, line, detail))

    def close(end):
        if cur is not None and not cur["broken"]:
            found.append((cur["e"], cur["at"], end))

    lines = text.split("\n")
    end = 1
    for n, ln in enumerate(lines, 1):
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        if re.match(r"^applied:\s*(\[\s*\])?\s*(#.*)?$", ln) and not top:
            top = True
            continue
        m = re.match(r"^(  - |    )([a-z]+):(?: (.*))?$", ln) if top else None
        if m and m.group(1) == "  - ":
            close(end)
            cur = {"e": {}, "at": n, "broken": False}
        if not m or cur is None:
            bad(n, "a line that is no part of the ledger's shape")
            continue
        end = n + 1
        try:
            if m.group(2) in cur["e"]:
                raise ValueError
            cur["e"][m.group(2)] = _value(m.group(3) or "")
        except ValueError:
            cur["broken"] = True
            bad(n, "%s is given twice, or its value cannot be read" % m.group(2))
    close(end)
    if not top and text.strip():
        bad(1, "no applied: list")
    out, seen = [], set()
    for e, a, b in found:
        why = _fault(e) or ("a second entry for this source and digest" if (e["source"], e["digest"]) in seen else None)
        if why:
            bad(a, why)
            continue
        seen.add((e["source"], e["digest"]))
        out.append((e, a, b))
    return out, sorted(problems, key=lambda p: p["line"])


def parse_ledger(text):
    found, problems = _parse(text)
    return [e for e, _, _ in found], problems


def _render(e):
    def one(v):
        return v if PLAIN_RE.match(v) and v == v.strip() else json.dumps(v, ensure_ascii=False)
    out = []
    for k in FIELDS:
        if k in e:
            v = e[k]
            if k == "chapters":
                v = "[%s]" % ", ".join(v) if all(PLAIN_RE.match(x) for x in v) else json.dumps(v, ensure_ascii=False)
            else:
                v = one(v)
            out.append("%s%s: %s" % ("  - " if not out else "    ", k, v))
    return "\n".join(out) + "\n"


def render_ledger(entries):
    return HEADER + "".join(_render(e) for e in entries)


def _names(root):
    """Every name an edited chapter can go by in the work tree: an artifact's id, a file's stem and its path."""
    names = set()
    for p in git_files(root):
        base = p.rsplit("/", 1)[-1]
        names |= {p, base.rsplit(".", 1)[0]}
        if base.endswith(".md"):
            with open(os.path.join(root, p), encoding="utf-8", errors="replace") as fh:
                names.add(S.artifact_id(H.fm_blocks(H.split_frontmatter(fh.read())[0])[1], base))
    return names


def git_files(root):
    """The files of the work tree: tracked and untracked, ignored ones left out, those that stand on disk."""
    out = H.git(root, "ls-files", "-z", "-co", "--exclude-standard")
    return sorted({p for p in out.split("\0") if p and os.path.isfile(os.path.join(root, p))})


def _shown(text):
    text = " ".join(text.split())
    return text if len(text) <= SHOWN else text[:SHOWN].rsplit(" ", 1)[0] + " …"


def record(root, plan_path, check=False):
    H.resolve(root, "HEAD")
    with open(plan_path, encoding="utf-8") as fh:
        plan = json.load(fh)
    entries = plan.get("entries") if isinstance(plan, dict) else None
    if not isinstance(entries, list) or not entries or not all(isinstance(e, dict) for e in entries):
        raise Abort("the plan holds no entries list")
    path = os.path.join(root, LEDGER)
    text = HEADER
    if os.path.lexists(path):
        if os.path.islink(path) or not os.path.isfile(path):
            raise Abort("%s is not a regular file" % LEDGER)
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
    if "\r" in text:
        raise Abort("%s has CRLF line endings" % LEDGER)
    old, problems = _parse(text)
    if problems:
        raise Abort("%s line %d: %s" % (LEDGER, problems[0]["line"], problems[0]["detail"]))
    names, seen = _names(root), set()
    for n, e in enumerate(entries, 1):
        why = _fault(e)
        lost = [c for c in e.get("chapters", []) if c not in names] if not why else []
        if why or lost or (e["source"], e["digest"]) in seen:
            raise Abort("entry %d: %s" % (n, why or ("no file answers to %s" % lost[0] if lost else "given twice")))
        seen.add((e["source"], e["digest"]))
    new = [dict(e, text=_shown(e["text"])) if "text" in e else e for e in entries]
    at = {(e["source"], e["digest"]): (a, b) for e, a, b in old}
    lines = re.sub(r"(?m)^applied:\s*\[\s*\]", "applied:", text).split("\n")
    for e in sorted((e for e in new if (e["source"], e["digest"]) in at), key=lambda e: -at[(e["source"], e["digest"])][0]):
        a, b = at[(e["source"], e["digest"])]
        lines[a - 1:b - 1] = _render(e).rstrip("\n").split("\n")
    text = "\n".join(lines)
    text += "" if text.endswith("\n") else "\n"
    text += "".join(_render(e) for e in new if (e["source"], e["digest"]) not in at)
    if parse_ledger(text)[1]:
        raise Abort("the ledger would not read back")
    if not check:
        fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=root)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
                fh.write(text)
            os.chmod(tmp, 0o644)
            os.replace(tmp, path)
        except BaseException:
            os.unlink(tmp)
            raise
    return {"written": None if check else LEDGER, "entries": len(new),
            "replaced": sum((e["source"], e["digest"]) in at for e in new)}


def selftest():
    failures = []
    me = os.path.abspath(__file__)

    def check(ok, what):
        if not ok:
            failures.append(what)

    def git(tmp, *args):
        subprocess.run(["git", "-C", tmp, *args], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def init(tmp):
        git(tmp, "init", "-q", "-b", "main")
        for k, v in (("user.email", "t@example.invalid"), ("user.name", "t"), ("commit.gpgsign", "false"),
                     ("maintenance.auto", "false")):
            git(tmp, "config", k, v)

    def commit(tmp, files, message="c"):
        for rel, body in files.items():
            path = os.path.join(tmp, rel)
            if body is None:
                os.remove(path)
                continue
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(body)
        git(tmp, "add", "-A")
        git(tmp, "commit", "-q", "--allow-empty", "-m", message)

    def text(path):
        with open(path, encoding="utf-8", newline="") as fh:
            return fh.read()

    def cli(*args):
        r = subprocess.run([sys.executable, me, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            out = json.loads(r.stdout) if r.returncode == 0 else None
        except ValueError:
            out = None
        return r.returncode, out, r.stderr.decode("utf-8", "replace")

    # --- the ledger
    E = [{"source": "ADR-0007", "digest": "a" * 16, "outcome": "applied", "chapters": ["STD-DATA-002", "GLOSSARY"]},
         {"source": "ACME-17 ARD § Contracts", "text": "say \"`x`\" | --- 'y' é # no: comment", "digest": "b" * 16,
          "outcome": "not-needed", "note": "one service"},
         {"source": "ACME-17 ARD review", "text": "t", "digest": "c" * 16, "outcome": "needs-adr", "adr": "ADR-0002"}]
    check(parse_ledger(render_ledger(E)) == (E, []), "ledger_round_trip: %r" % (parse_ledger(render_ledger(E)),))
    check(digest("a  b\n c") == digest("a b c") != digest("a b d") and re.fullmatch("[0-9a-f]{16}", digest("x") or ""),
          "digest_ignores_wrapping")
    check(parse_ledger("applied: []\n") == ([], []) and parse_ledger("# only a comment\napplied:\n") == ([], []),
          "ledger_empty")
    hand = ("applied:\n  # a person's comment\n  - digest: %s\n    outcome: not-needed\n    source: ADR-0001\n    note: ours\n"
            % ("d" * 16))
    check(parse_ledger(hand) == ([{"digest": "d" * 16, "outcome": "not-needed", "source": "ADR-0001", "note": "ours"}], []),
          "ledger_keys_in_any_order")
    broken = ("applied:\n  - source: ADR-0001\n    outcome: not-needed\n    note: no digest\n"                      # 2
              "  - source: ADR-0002\n    digest: %s\n    outcome: maybe\n    note: n\n"                             # 5
              "  - source: ADR-0003\n    digest: %s\n    outcome: not-needed\n    note: good\n"                     # 9
              "  - source: ADR-0003\n    digest: %s\n    outcome: refused\n    note: twice\n"                       # 13
              "    what is this\n" % ("1" * 16, "2" * 16, "2" * 16))                                                # 17
    got, bad = parse_ledger(broken)
    check([e["source"] for e in got] == ["ADR-0003"] and sorted(p["line"] for p in bad) == [2, 5, 13, 17],
          "ledger_problem_names_line: %r %r" % (got, bad))
    check(parse_ledger("something: else\n")[1] != [], "ledger_that_is_not_one")

    with tempfile.TemporaryDirectory() as tmp:
        init(tmp)
        commit(tmp, {"standards/data/STD-DATA-002-x.md": "---\nid: STD-DATA-002\ntype: standard\nstatus: active\n---\n# X\n",
                     "GLOSSARY.md": "# G\n", "radar/radar.yaml": "entries: []\n", "decisions/ADR-0002-y.md": "# ADR-0002: y\n"})
        path = os.path.join(tmp, LEDGER)

        def rec(entries, *extra):
            fd, plan = tempfile.mkstemp(suffix=".json")
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump({"entries": entries}, fh)
            try:
                return cli("--arch", tmp, "--record", plan, *extra)
            finally:
                os.unlink(plan)

        ok = dict(E[0])
        code, out, err = rec([ok], "--check")
        check(code == 0 and not os.path.exists(path), "record_check_writes_nothing: %s" % err)
        code, out, err = rec([ok, dict(E[1], text="word " * 60)])
        got = parse_ledger(text(path))[0] if os.path.exists(path) else []
        check(code == 0 and [e["source"] for e in got] == [E[0]["source"], E[1]["source"]] and len(got[1]["text"]) <= 125
              and got[1]["text"].endswith(" …"), "record_writes_and_shortens: %s %r" % (err, got))
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(render_ledger(E[:2]).replace("applied:\n", "applied:\n  # kept by hand\n", 1))
        before = text(path)
        code, out, err = rec([dict(E[0], chapters=["radar/radar.yaml"]), E[2]])
        after = text(path)
        check(code == 0 and "# kept by hand" in after and [e["source"] for e in parse_ledger(after)[0]] == [e["source"] for e in E]
              and parse_ledger(after)[0][0]["chapters"] == ["radar/radar.yaml"]
              and after[after.index("  - source: \"ACME") if "  - source: \"ACME" in after else after.index("  - source: ACME"):]
              .startswith(before[before.index("  - source: ACME"):]), "record_replaces_same_item: %s\n%s" % (err, after))
        for why, e in (("applied with no chapters", {k: v for k, v in E[0].items() if k != "chapters"}),
                       ("a chapter nothing answers to", dict(E[0], chapters=["STD-NOPE-9"])),
                       ("not-needed with no reason", {k: v for k, v in E[1].items() if k != "note"}),
                       ("needs-adr with no ADR", {k: v for k, v in E[2].items() if k != "adr"}),
                       ("an unknown outcome", dict(E[0], outcome="maybe")),
                       ("a digest that is none", dict(E[0], digest="xyz")),
                       ("a source on two lines", dict(E[0], source="A\nB")),
                       ("an unknown field", dict(E[0], colour="red"))):
            code, _, err = rec([e])
            check(code == 2 and err.count("\n") == 1 and text(path) == after, "record_refuses: %s (%s %r)" % (why, code, err))
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(broken)
        code, _, err = rec([ok])
        check(code == 2 and "line 2" in err and text(path) == broken, "record_refuses_broken_ledger: %s" % err)

    if failures:
        print("architecture-apply selftest: FAIL")
        for f in failures:
            print("  " + f)
        return 1
    print("architecture-apply selftest: PASS")
    return 0


def main():
    ap = argparse.ArgumentParser(description="What an architecture repository's chapters do not carry yet, and the ledger of what they do.")
    ap.add_argument("--specs", help="the specs repository's top level")
    ap.add_argument("--specs-ref", help="the specs ref to read: its default branch")
    ap.add_argument("--arch", help="the architecture repository's top level")
    ap.add_argument("--arch-ref", help="the architecture ref to read: its default branch")
    ap.add_argument("--collect", action="store_true", help="print every item the ledger holds no outcome for")
    ap.add_argument("--record", metavar="PLAN", help="write the outcomes a plan file names into applied.yaml")
    ap.add_argument("--check", action="store_true", help="with --record: validate the plan and write nothing")
    ap.add_argument("--reviews", metavar="ARD", help="print an ARD file's open architecture reviews with their outcomes")
    ap.add_argument("--needs-adr", action="store_true", help="print the ADRs a review asked to supersede")
    ap.add_argument("--selftest", action="store_true", help="run the built-in fixtures and exit")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(errors="backslashreplace")
    except AttributeError:
        pass
    if a.selftest:
        return selftest()
    modes = [m for m in ("collect", "record", "reviews", "needs_adr") if getattr(a, m)]
    if len(modes) != 1 or not a.arch or (a.check and not a.record):
        print("architecture-apply: give --arch and exactly one of --collect, --record, --reviews, --needs-adr "
              "(--check only with --record)", file=sys.stderr)
        return 2
    try:
        if a.record:
            out = record(a.arch, a.record, a.check)
        else:
            raise Abort("not built")
    except Exception as e:  # anything unexpected is "could not run", never a partial result
        print("architecture-apply: not run (%s: %s)" % (type(e).__name__, " ".join(str(e).split())), file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2))  # ASCII-escaped: valid JSON on any stdout encoding
    return 0


if __name__ == "__main__":
    sys.exit(main())
