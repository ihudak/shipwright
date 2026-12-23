#!/usr/bin/env python3
"""architecture-apply.py — the deterministic half of the apply-decisions command.

  architecture-apply.py --specs <root> --specs-ref <ref> --arch <root> --arch-ref <ref> --collect
  architecture-apply.py --arch <root> --record <plan.json> [--check]     {"entries": [<entry>, …], "drop": [{source, digest}, …]}
  architecture-apply.py --arch <root> --arch-ref <ref> --reviews <ard file>
  architecture-apply.py --arch <root> --arch-ref <ref> --needs-adr
  architecture-apply.py --selftest

--collect: every decided thing the architecture repository's chapters may need to say — its accepted ADRs, the
team's live decision records, the statements of the ARDs' rule-bearing sections, and the ARDs' open architecture
reviews — that its ledger, applied.yaml, holds no outcome for; with the citations of dead decisions, the decisions
no harvest has recorded, and the branches of earlier runs that are not merged.
--record: writes the outcomes a plan file names into applied.yaml, and takes out the entries it drops, every other
line kept; with --check it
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
    """What tells one item's text from another. Whitespace is collapsed, so a statement re-wrapped is the same one, and the
    commit a forge link names is left out, since every refine of an ARD may stamp it anew."""
    return hashlib.sha256(" ".join(re.sub(r"/blob/[0-9a-f]{40}/", "/blob/", text).split()).encode("utf-8")).hexdigest()[:16]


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
    if raw.startswith("'"):
        m = re.match(r"^'((?:[^']|'')*)'(?:\s+#.*)?$", raw)
        if not m:
            raise ValueError
        return m.group(1).replace("''", "'")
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

    if "\r" in text:
        bad(1, "CRLF line endings — save it with LF")
        return [], problems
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
    entries, drop = (plan.get("entries"), plan.get("drop", [])) if isinstance(plan, dict) else (None, None)
    if not isinstance(entries, list) or not isinstance(drop, list) or not (entries or drop) \
            or not all(isinstance(e, dict) for e in entries + drop):
        raise Abort("the plan holds no entries list, or a drop that is none")
    path = os.path.join(root, LEDGER)
    text = HEADER
    if os.path.lexists(path):
        if os.path.islink(path) or not os.path.isfile(path):
            raise Abort("%s is not a regular file" % LEDGER)
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
    old, problems = _parse(text)
    if problems:
        raise Abort("%s line %d: %s" % (LEDGER, problems[0]["line"], problems[0]["detail"]))
    names, seen = _names(root), set()
    for n, e in enumerate(entries, 1):
        why = _fault(e)
        lost = [c for c in e.get("chapters", []) + ([e["adr"]] if "adr" in e else []) if c not in names] if not why else []
        if why or lost or (e["source"], e["digest"]) in seen:
            raise Abort("entry %d: %s" % (n, why or ("no file answers to %s" % lost[0] if lost else "given twice")))
        seen.add((e["source"], e["digest"]))
    new = [dict(e, text=_shown(e["text"])) if "text" in e else e for e in entries]
    at = {(e["source"], e["digest"]): (a, b) for e, a, b in old}
    out = []
    for d in drop:
        k = (d.get("source"), d.get("digest"))
        if not all(isinstance(x, str) and x for x in k) or k in seen:
            raise Abort("cannot drop %s: %s" % (k[0], "the plan writes it too" if k in seen else "it names no source and digest"))
        if k in at:  # one already gone is no fault: a plan corrected and recorded again drops it a second time
            out.append(k)
    lines = re.sub(r"(?m)^applied:\s*\[\s*\]", "applied:", text).split("\n")
    changed = [(at[(e["source"], e["digest"])], _render(e).rstrip("\n").split("\n")) for e in new if (e["source"], e["digest"]) in at]
    for (a, b), put in sorted(changed + [(at[k], []) for k in set(out)], reverse=True):
        lines[a - 1:b - 1] = put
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
    return {"written": None if check else LEDGER, "entries": len(new), "dropped": len(set(out)),
            "replaced": sum((e["source"], e["digest"]) in at for e in new)}


# --- collecting --------------------------------------------------------------------------

SECTIONS = ("Stack & invariants", "Contracts", "Cross-repo / component approach", "Edge cases & risks")
CHAPTER_DIRS = ("standards/", "principles/", "patterns/", "reference-architectures/")
MARKER_RE = re.compile(r"^(?:[-*+]|\d+[.)])\s+")
RULE_ROW_RE = re.compile(r"^\|?[\s:|-]*-[\s:|-]*\|?\s*$")
FENCE_RE = re.compile(r"^\s*((?:(?:[-*+]|\d+[.)])\s+)*)(`{3,}|~{3,})(.*)$")
SKIP = "\0"  # a line that held a comment and nothing else: no blank line, and no text
GOVERNANCE_RE = re.compile(r"^[*_`]*Architecture governance:", re.I)
UNLISTED_RE = re.compile(r"\bradar:\s*\S.*?\bnot listed\b", re.I)
LINK_RE = re.compile(r"\[(`?)([^\]\s`]+)[^\]]*\]\(<?([^)\s>]*)")
# What explains the repository and states no rule of it: an id there may be an example, so it never counts as carried.
GUIDE_RE = re.compile(r"(^|/)(README|CONTRIBUTING|CONTRIBUTION|AGENTS|CLAUDE|CHANGELOG)\.md$|^templates/", re.I)
OLD_STATUS = ("superseded", "deprecated", "withdrawn", "rejected")


def _comment_at(line):
    """Where a comment opens on a line, or -1: a `<!--` inside an inline code span opens none."""
    spans = [m.span() for m in re.finditer(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)", line)]
    return next((m.start() for m in re.finditer("<!--", line) if not any(a <= m.start() < b for a, b in spans)), -1)


def _mask(text):
    """(lines, code, open): the text's lines with every comment taken out — one that held nothing else is SKIP — the set of
    the indexes of the lines inside a fenced block, its fences included, and the number of the first fence never closed,
    or None. A fence may open on a list item's own line, which is then no code line itself. It is closed by its own
    character, at least as many, alone on a line; one never closed opens nothing."""
    raw = text.split("\n")
    out, code, unclosed, comment, i = list(raw), set(), None, False, 0
    while i < len(raw):
        ln, had = raw[i], comment
        if comment:
            if "-->" not in ln:
                out[i] = SKIP
                i += 1
                continue
            ln, comment = ln.split("-->", 1)[1], False
        f = FENCE_RE.match(ln) if not had else None
        if f and not (f.group(2)[0] == "`" and "`" in f.group(3)):
            close = re.compile(r"^\s*%s{%d,}\s*$" % (re.escape(f.group(2)[0]), len(f.group(2))))
            end = next((k for k in range(i + 1, len(raw)) if close.match(raw[k])), None)
            if end is not None:
                code |= set(range(i + (1 if f.group(1) else 0), end + 1))
                i = end + 1
                continue
            unclosed = unclosed or i + 1
        at = _comment_at(ln)
        while at >= 0:
            if "-->" in ln[at:]:
                ln = ln[:at] + ln[at:].split("-->", 1)[1]
            elif any("-->" in later for later in raw[i + 1:]):
                ln, comment = ln[:at], True
            else:
                break
            had, at = True, _comment_at(ln)
        if had:
            out[i] = (ln if raw[i][:1].isspace() else ln.lstrip()) if ln.strip() else SKIP
        i += 1
    return out, code, unclosed


def _unclosed(text):
    """The number of the line where a code block runs on past its author's intent: the first fence never closed, or a
    heading this script looks for taken in by a block, since a fence left open pairs with the next one below it."""
    lines, code, unclosed = _mask(text)
    looked = {h.lower() for h in SECTIONS + ("Open questions", "Architecture decisions", "Decision", "Decision Outcome")}
    taken = next((i + 1 for i in sorted(code) if re.sub(r"^##\s+(\d+\.\s*)?", "", lines[i]).strip().lower() in looked
                  and lines[i].startswith("## ")), None)
    return min((n for n in (unclosed, taken) if n), default=None)


def statements(section):
    """[(line, text)] of a section's statements, lines counted from 1 within it: each top-level list item with what is
    indented under it, each row of a table but its header, each paragraph. A fenced block belongs to the statement above
    it, and a comment to none. The text is the statement's without its list marker, whitespace collapsed. Governance
    lines, which every ARD revision stamps anew, are left out."""
    out, cur, blank, header = [], None, True, False
    lines, code, _ = _mask(section)

    def start(n, text):
        out.append([n, [text]])
        return out[-1]

    for n, ln in enumerate(lines, 1):
        if ln == SKIP:
            continue
        if n - 1 in code:
            cur = cur or start(n, "")
            cur[1].append(ln)
            continue
        if not ln.strip():
            blank, header = True, False
            continue
        if re.match(r"^#{1,6}\s", ln) or re.match(r"^\s{0,3}([-*_])(?:\s*\1){2,}\s*$", ln):
            cur = None
        elif ln.startswith("|"):
            cur = None
            if RULE_ROW_RE.match(ln):
                header = True
            elif header or not (n < len(lines) and RULE_ROW_RE.match(lines[n]) and lines[n].startswith("|")):
                start(n, ln)
        elif MARKER_RE.match(ln):
            cur = start(n, MARKER_RE.sub("", ln, count=1))
        elif cur is not None and (ln[0] in " \t" or not blank):
            cur[1].append(ln)
        else:
            cur = start(n, ln)
        blank = False
    flat = [(n, " ".join(" ".join(t).split())) for n, t in out]
    return [(n, t) for n, t in flat if t and not GOVERNANCE_RE.match(t)]


def _sections(text, wanted):
    """{heading: (lines before it, its text)} of a file's `## ` sections named in <wanted>, a leading number dropped. A
    line inside a fenced block or a comment is no heading."""
    out, name, body, at = {}, None, [], 0
    lines, code, _ = _mask(text)
    for n, ln in enumerate(lines + ["## "], 1):
        if H.TOP_HEADING_RE.match(ln) and n - 1 not in code:
            if name in wanted and name not in out:
                out[name] = (at, "\n".join(body))
            name, body, at = re.sub(r"^\d+\.\s*", "", ln.lstrip("#").strip()), [], n
        else:
            body.append(ln)
    return out


def _section_of(body, heading):
    """The text under a `## <heading>` of a file's body lines, to the next heading as high."""
    got = _sections("\n".join(body), (heading,)).get(heading)
    return got[1].replace(SKIP, "").strip() if got else ""


def _organisation(arch, sha, files):
    """(ADRs, known, problems): each ADR, in any ADR folder at any depth, as promotion-signals.py reads them; and what a
    link may name an artifact of the repository by: `ids`, those a frontmatter gives or a `<letters>-<digits>` stem
    opens with, each with its file's name, `paths`, and `repo`, the path of origin's URL, or None."""
    adrs, known, problems = [], {"ids": {}, "paths": set(), "repo": _repo_path(arch)}, []
    for p in files:
        base = p.rsplit("/", 1)[-1]
        in_adrs = p.startswith(S.ADR_DIRS)
        if not p.endswith(".md") or base.lower() in ("readme.md", "index.md") or not (in_adrs or p.startswith(CHAPTER_DIRS)):
            continue
        fm, body = H.split_frontmatter(H.read(arch, sha, p))
        _, b = H.fm_blocks(fm)
        if re.search(r"^(.*[-_])?template\.md$", base, re.I) and not re.match(r"[A-Za-z]+-\d+", base) and S.adr_status(b, body) not in S.STATUS_MAP:
            continue  # the form an ADR is written from, not one
        aid = S.artifact_id(b, base)
        known["paths"].add(p)
        if H.fm_scalar(b, "id") or re.match(r"[A-Za-z]+-\d+", base):
            known["ids"].update({aid: base, base[:-3]: base})
        if in_adrs:
            title = H.fm_scalar(b, "title", strip_comment=False)
            title = title or next((ln[2:].split(":", 1)[-1].strip() for ln in body if ln.startswith("# ")), aid)
            decision = _section_of(body, "Decision") or _section_of(body, "Decision Outcome")
            status = S.adr_status(b, body)
            if status not in S.STATUS_MAP:
                problems.append(H.problem("unknown-status", p, 0, "status %r is none of %s, so it is not read as accepted"
                                          % (status, ", ".join(sorted(S.STATUS_MAP)))))
            if _unclosed("\n".join(body)):
                problems.append(H.problem("open-fence", p, 0, "a code fence left open: what follows it may be read as code"))
            adrs.append({"id": aid, "stem": base[:-3], "path": p, "title": title, "status": status, "decision": decision,
                         "successor": H.fm_scalar(b, "superseded_by")})
    return adrs, known, problems


def _repo_path(arch):
    """`<owner>/<repository>` of origin, or None. The URL can hold a credential, so it is read here and never shown."""
    try:
        url = H.git(arch, "config", "--get", "remote.origin.url").strip()
    except Abort:
        return None
    path = re.sub(r"^[A-Za-z][A-Za-z0-9+.-]*://[^/]*/", "", url) if "://" in url else url.rsplit(":", 1)[-1]
    return re.sub(r"\.git$", "", path.strip("/")) or None


def _names_artifact(word, target, known):
    """Whether a link names an artifact of the architecture repository: by an id, by a path inside it, or by a forge link
    into it. A forge link into a repository spelled otherwise, as one renamed, moved or forked is, still names it where
    both the id and the file's name are the artifact's."""
    target = target.split("#", 1)[0]
    m = re.match(r"^[a-z]+://[^/]+/(.+?)/(?:-/)?blob/(.+)$", target)
    if m and known["repo"] and m.group(1).lower() != known["repo"].lower():
        return known["ids"].get(word) == target.rsplit("/", 1)[-1]
    if word in known["ids"]:
        return True
    if "://" in target and not m:
        return False
    path = "/" + (m.group(2) if m else re.sub(r"^(\.{0,2}/)+", "", target))
    return bool(re.search(r"/radar(/|\.(ya?ml|json|csv)$)", path)) or any("/" in p and path.endswith("/" + p) for p in known["paths"])


def _reviews(text, known):
    """[(line, text)] of an ARD's open architecture reviews: the unticked entries of its Open questions that link an
    artifact of the architecture repository, or its radar, or name a technology the radar does not list."""
    out = []
    for name, (before, body) in _sections(text, ("Open questions",)).items():
        for n, t in statements(body):
            if re.match(r"^\[[xX]\]", t):
                continue
            t = re.sub(r"^\[ ?\]\s*", "", t)
            if UNLISTED_RE.search(t) or any(_names_artifact(m.group(2), m.group(3), known) for m in LINK_RE.finditer(t)):
                out.append((before + n, t))
    return out


def _ledger_at(arch, sha):
    try:
        return H.read(arch, sha, LEDGER)
    except Abort:
        return None


def _pending(arch, sha):
    """The branches, local or on origin, whose ledger holds an outcome no commit of <sha>'s history ever held: an earlier
    run's, not merged. A branch <sha> contains is merged, whatever became of its ledger; any other is read by content and over the whole history, so a squash merge lands a branch, and an entry a later
    run replaced or dropped does not bring it back."""
    def held(text):
        return {(e["source"], e["digest"]) for e in parse_ledger(text)[0]} if text else set()
    landed = set()
    for c in H.git(arch, "log", "--format=%H", sha, "--", LEDGER).split():
        landed |= held(_ledger_at(arch, c))
    return [full[len("refs/heads/"):] if full.startswith("refs/heads/") else full[len("refs/remotes/"):]
            for full in H.git(arch, "for-each-ref", "--format=%(refname)", "--no-merged", sha, "refs/heads", "refs/remotes/origin").split()
            if full != "refs/remotes/origin/HEAD" and held(_ledger_at(arch, full)) - landed]


def _citations(texts, arch_ids, record_ids, keys):
    """{cited name: [(path, line), …]}, over the chapters: an ADR's or a record's id as a whole token, `<KEY> ARD [AD#N]`
    and each [AD#N] following it, and `<KEY> ARD § <section>`."""
    out = {}

    def add(name, path, n):
        if (path, n) not in out.setdefault(name, []):
            out[name].append((path, n))
    known = sorted(arch_ids | record_ids, key=len, reverse=True)
    token = re.compile(r"(?<![\w-])(%s)(?![\w-])" % "|".join(map(re.escape, known))) if known else None
    run = re.compile(r"(?<![\w-])(%s) ARD((?:,?\s*\[AD[#-]\d+\])+)" % "|".join(map(re.escape, sorted(keys, key=len, reverse=True)))) if keys else None
    for path, text in texts:
        for n, ln in enumerate(text.split("\n"), 1):
            for m in token.finditer(ln) if token else ():
                add(m.group(1), path, n)
            for m in run.finditer(ln) if run else ():
                for a in H.CITE_RE.findall(m.group(2)):
                    add("%s-AD%s" % (m.group(1), a), path, n)
            for k in keys:
                for sec in SECTIONS:
                    if re.search(r"(?<![\w-])" + re.escape("%s ARD § %s" % (k, sec)), ln):
                        add("%s ARD § %s" % (k, sec), path, n)
    return out


def _words(t):
    return set(re.findall(r"\w+", t.lower()))


def _prior(item, entries, live):
    """The ledger entry this item's text most likely replaced: same source, its text no longer decided, and — for a
    statement or a review, whose source many share — half its words in common."""
    best, score = None, 0.0
    for e in entries:
        if e["source"] != item["source"] or (e["source"], e["digest"]) in live:
            continue
        if item["kind"] in ("adr", "record"):
            best = e  # the last one written
            continue
        a, b = _words(e.get("text", "")), _words(_shown(item["text"]))
        got = len(a & b) / max(len(a | b), 1)
        if got >= 0.5 and got > score:
            best, score = e, got
    return best


def collect(specs, specs_ref, arch, arch_ref):
    sha, asha = H.resolve(specs, specs_ref), H.resolve(arch, arch_ref)
    files, afiles = H.list_files(specs, sha), H.list_files(arch, asha)
    ards, problems = H.discover_prd(specs, sha, files, set(files))
    recs = S.load_records(specs, sha, files)
    adrs, known, bad = _organisation(arch, asha, afiles)
    problems += bad
    items, waiting, unharvested = [], [], []

    def item(kind, source, text, path, line):
        items.append({"kind": kind, "source": source, "text": text, "digest": digest(text), "path": path, "line": line})

    for a in sorted(adrs, key=lambda a: H.natural(a["id"])):
        if a["status"] in ("accepted", "approved"):
            if not a["decision"]:
                problems.append(H.problem("no-decision", a["path"], 0, "an accepted ADR with no Decision section"))
                continue
            item("adr", a["id"], " ".join(("%s — %s" % (a["title"], a["decision"])).split()), a["path"], 0)
    for rid in sorted(recs, key=H.natural):
        r = recs[rid]
        if r["status"] != "accepted":
            continue
        if r["promotion"] == "proposed":
            waiting.append({"id": rid, "title": r["title"], "adr": r["promoted_to"]})
        elif r["promotion"] in (None, "declined"):
            _, body = H.split_frontmatter(H.read(specs, sha, r["path"]))
            rule = H.parse_fields("\n".join(body).split("\n## Applied in", 1)[0]).get("Rule")
            if not rule:
                problems.append(H.problem("no-decision", r["path"], 0, "a record with no **Rule:**"))
                continue
            item("record", rid, " ".join(("%s — %s" % (r["title"], rule)).split()), r["path"], 0)
    late = []
    for a in sorted(ards, key=lambda a: H.natural(a["key"])):
        text = H.read(specs, sha, a["path"])
        parsed, bad = H.parse_ard(text, a["path"])
        problems += bad
        if _unclosed(text):
            problems.append(H.problem("open-fence", a["path"], _unclosed(text), "a code fence left open: what follows it may be read as code"))
        missing = sorted(n for n in (d["n"] for d in parsed["decisions"]) if "%s-AD%d" % (a["key"], n) not in recs)
        if recs and missing:
            unharvested.append({"file": a["path"], "ids": ["%s-AD%d" % (a["key"], n) for n in missing]})
        for name, (before, body) in _sections(text, SECTIONS).items():
            for n, t in statements(body):
                item("statement", "%s ARD § %s" % (a["key"], name), t, a["path"], before + n)
        late += [("review", "%s ARD review" % a["key"], t, a["path"], n) for n, t in _reviews(text, known)]
    for args in late:
        item(*args)

    ledger = _ledger_at(arch, asha)
    entries, bad = parse_ledger(ledger or "")
    problems += bad
    settled = {(e["source"], e["digest"]) for e in entries}
    live = {(i["source"], i["digest"]) for i in items}
    skip = set(S.ADR_DIRS)
    texts = [(p, H.read(arch, asha, p)) for p in afiles if p.endswith((".md", ".yaml", ".yml"))
             and not any(p.startswith(d) for d in skip) and not p.startswith(("tests/", "."))
             and p not in (LEDGER, "index.yaml", "catalog.yaml") and p.rsplit("/", 1)[-1].lower() != "changelog.md"]
    cited = _citations(texts, {a["id"] for a in adrs}, set(recs), {a["key"] for a in ards})
    where = {name: sorted({p for p, _ in at if not GUIDE_RE.search(p)}) for name, at in cited.items()}
    fresh, seen = [], set()
    for i in items:
        key = (i["source"], i["digest"])
        if key in settled or key in seen:
            continue
        seen.add(key)
        i["cited_in"], i["prior"] = where.get(i["source"], []), _prior(i, entries, live)
        fresh.append(dict({"n": len(fresh) + 1}, **i))
    stale, lines = [], {p: t.split("\n") for p, t in texts}
    dead = {rid: (r["status"], r["superseded_by"]) for rid, r in recs.items() if r["status"] != "accepted"}
    dead.update({a["id"]: (a["status"], a["successor"]) for a in adrs if a["status"] in OLD_STATUS})
    for name in sorted(set(cited) & set(dead), key=H.natural):
        for p, n in cited[name]:
            c = {"id": name, "status": dead[name][0], "successor": dead[name][1], "path": p, "line": n,
                 "source": "citation of %s in %s" % (name, p), "text": " ".join(lines[p][n - 1].split())}
            c["digest"] = digest(c["text"])
            if (c["source"], c["digest"]) not in settled:
                stale.append(c)
    used = [i["prior"] for i in fresh if i["prior"]]
    orphans = [{"source": e["source"], "digest": e["digest"], "text": e.get("text", ""), "chapters": e["chapters"]} for e in entries
               if " ARD § " in e["source"] and e["outcome"] == "applied" and (e["source"], e["digest"]) not in live
               and e not in used and where.get(e["source"])]
    return {"specs": sha, "arch": asha, "team": bool(recs), "ledger": "none" if ledger is None else "read",
            "done": len(live & settled), "items": fresh, "stale_citations": stale, "waiting": waiting,
            "unharvested": unharvested, "pending": _pending(arch, asha), "orphans": orphans, "problems": problems}


def reviews(arch, arch_ref, ard):
    asha = H.resolve(arch, arch_ref)
    with open(ard, encoding="utf-8", newline="") as fh:
        text = fh.read().replace("\r\n", "\n")
    base, folder = os.path.basename(ard), os.path.basename(os.path.dirname(os.path.abspath(ard)))
    _, blocks = H.fm_blocks(H.split_frontmatter(text)[0])
    m, km = H.PRD_ARD_RE.match(base), H.KIND_FOLDER_RE.match(folder)
    key = H.fm_scalar(blocks, "key") or (km.group(2) if km else "")
    if not m or not H.KEY_RE.match(key):
        raise Abort("%s is not an ARD with a key" % base)
    source = "%s%s ARD review" % (key, "-" + m.group(1) if m.group(1) else "")
    ledger = _ledger_at(arch, asha)
    entries, problems = parse_ledger(ledger or "")
    held = {(e["source"], e["digest"]): e for e in entries}
    adrs, known, _ = _organisation(arch, asha, H.list_files(arch, asha))
    by = {name: a for a in adrs for name in (a["stem"], a["id"])}
    out = []
    for n, t in _reviews(text, known):
        e = held.get((source, digest(t)), {})
        a = by.get(e.get("adr"))
        out.append(dict({"line": n, "text": t, "digest": digest(t)}, **{k: e.get(k) for k in ("outcome", "chapters", "note", "adr")},
                        adr_live=a["status"] in ("accepted", "approved") if a else None, successor=a["successor"] if a else None))
    return {"source": source, "ledger": "none" if ledger is None else "read", "reviews": out, "problems": problems}


def needs_adr(arch, arch_ref):
    asha = H.resolve(arch, arch_ref)
    entries, problems = parse_ledger(_ledger_at(arch, asha) or "")
    live = {name: a["id"] for a in _organisation(arch, asha, H.list_files(arch, asha))[0] if a["status"] in ("accepted", "approved")
            for name in (a["stem"], a["id"])}
    return {"entries": [{"adr": live[e["adr"]], "source": e["source"], "text": e.get("text", "")} for e in entries
                        if e["outcome"] == "needs-adr" and e["adr"] in live], "problems": problems}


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

    check(len({digest(x) for x in ("[Schema](orders.yaml)", "[Schema](carts.yaml)", "`h[t](event)`", "`h[t](payload)`")}) == 4,
          "digest_tells_targets_apart")
    url = "[STD-API-002 Lists](https://github.com/o/r/blob/%s/standards/l.md) binds"
    check(digest(url % ("a" * 40)) == digest(url % ("b" * 40)) != digest(url.replace("binds", "helps") % ("a" * 40)), "digest_ignores_a_link_s_commit")
    check(parse_ledger("applied:\n  - source: 'ADR-0001'\n    digest: %s\n    outcome: not-needed\n    note: 'it''s ours'\n" % ("a" * 16))
          == ([{"source": "ADR-0001", "digest": "a" * 16, "outcome": "not-needed", "note": "it's ours"}], []), "ledger_single_quotes")
    check([x["kind"] for x in parse_ledger(render_ledger(E).replace("\n", "\r\n"))[1]] == ["ledger"], "ledger_crlf_is_said")

    with tempfile.TemporaryDirectory() as tmp:
        init(tmp)
        commit(tmp, {"standards/data/STD-DATA-002-x.md": "---\nid: STD-DATA-002\ntype: standard\nstatus: active\n---\n# X\n",
                     "GLOSSARY.md": "# G\n", "radar/radar.yaml": "entries: []\n", "decisions/ADR-0002-y.md": "# ADR-0002: y\n"})
        path = os.path.join(tmp, LEDGER)

        def rec(entries, *extra, drop=None):
            fd, plan = tempfile.mkstemp(suffix=".json")
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(dict({"entries": entries}, **({"drop": drop} if drop is not None else {})), fh)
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
        gone = {"source": E[1]["source"], "digest": E[1]["digest"]}
        code, out, err = rec([], drop=[gone])
        left = parse_ledger(text(path))[0]
        check(code == 0 and [e["source"] for e in left] == [E[0]["source"], E[2]["source"]] and "# kept by hand" in text(path), "record_drops: %s %r" % (err, left))
        after = text(path)
        code, out, err = rec([], drop=[gone])
        check(code == 0 and out["dropped"] == 0 and text(path) == after, "record_drops_twice: %s" % err)
        for why, d in (("no digest", [{"source": "ADR-0007"}]), ("what it also writes", [{"source": E[0]["source"], "digest": E[0]["digest"]}])):
            code, _, err = rec([ok] if why.startswith("what") else [], drop=d)
            check(code == 2 and text(path) == after, "record_refuses_drop: %s" % why)
        check(rec([dict(E[2], adr="ADR-9999")])[0] == 2 and text(path) == after, "record_refuses: an ADR nothing answers to")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(broken)
        code, _, err = rec([ok])
        check(code == 2 and "line 2" in err and text(path) == broken, "record_refuses_broken_ledger: %s" % err)

    # --- the statements of a section
    sec = ("\nIntro paragraph,\nwrapped.\n\n- One bullet\n  that goes on.\n\n  And on.\n* Two\n1. Three\n\n| Interface | Kind |\n|---|:--|\n"
           "| list | new |\n| save | changed |\n\n### A heading\n\nBefore code:\n\n```\n- not a bullet\n```\n\nArchitecture governance: kb @ abc1234 (2026-01-01)\n")
    got = [t for _, t in statements(sec)]
    check(got == ["Intro paragraph, wrapped.", "One bullet that goes on. And on.", "Two", "Three", "| list | new |", "| save | changed |",
                  "Before code: ``` - not a bullet ```"], "statements_split: %r" % got)
    junk = "- One\n\n---\n\n<!-- a comment\n- not an item\nof three lines -->\n\n- Two <!-- inline --> here\n"
    check([t for _, t in statements(junk)] == ["One", "Two here"], "statements_skip_rules_and_comments: %r" % statements(junk))
    fenced = "## Contracts\n\n```yaml\n# a comment\n## and another\na: 1\n```\n\n- AFTER\n\n## Next\n\n- no\n"
    check([t for _, t in statements(_sections(fenced, ("Contracts",))["Contracts"][1])][-1:] == ["AFTER"], "a heading in a fence ends no section")
    def split(body):
        got = _sections("## Contracts\n\n%s\n\n## Edge cases & risks\n\n- LAST\n" % body, SECTIONS)
        return [t for _, t in statements(got["Contracts"][1])], [t for _, t in statements(got.get("Edge cases & risks", (0, ""))[1])]
    for why, body, want in (
            ("a fence on a list item's line", "- ```yaml\n  # a: 1\n  ```\n- after", ["```yaml # a: 1 ```", "after"]),
            ("a fence on a numbered item's line", "1. ```sh\n   # run\n   ```\n2. after", ["```sh # run ```", "after"]),
            ("an inline span that opens a line", "```GET /x``` answers 200.\n\n- after", ["```GET /x``` answers 200.", "after"]),
            ("four backticks round three", "Text\n\n````md\n```\n# x\n```\n````\n\n- after", ["Text ````md ``` # x ``` ````", "after"]),
            ("tildes inside backticks", "Text\n\n```\n~~~\n# x\n```\n\n- after", ["Text ``` ~~~ # x ```", "after"]),
            ("a fence never closed", "Text\n\n```\n# x", ["Text", "```"]),
            ("text after a comment", "<!-- why --> The api owns totals.\n\n- One\n  <!-- note -->\n  goes on", ["The api owns totals.", "One goes on"]),
            ("a comment's marks in inline code", "- write ``<!--`` first\n- between\n- and ``-->`` last", ["write ``<!--`` first", "between", "and ``-->`` last"]),
            ("a heading in a comment", "<!--\n## Contracts\n- no\n-->\n- yes", ["yes"])):
        got = split(body)
        check(got == (want, ["LAST"]), "fences and comments: %s: %r" % (why, got))
    lost = "## Contracts\n\n```yaml\na: 1\n\n## Edge cases & risks\n\n```yaml\nb: 2\n```\n"
    check(_unclosed(lost) == 6 and _unclosed("```\n## Usage\n```\n") is None, "a fence that takes in a section's heading is known: %r" % _unclosed(lost))
    check(_unclosed("a\n```\nb\n") == 2 and _unclosed("```\nb\n```\n") is None, "a fence never closed is known")
    check([n for n, _ in statements(sec)][:3] == [2, 5, 9], "statements_lines: %r" % [n for n, _ in statements(sec)])

    # --- collecting
    def rid(n, status="accepted", more="", rule=None):
        return ("---\nid: ACME-17-AD%d\ntitle: \"T%d\"\ntype: decision\nstatus: %s\nscope: prd\nprd: ACME-17\n%s---\n# ACME-17-AD%d: T%d\n\n"
                "**Binds:** all\n\n**Rule:** %s\n\n**Alternatives:** none\n\n## Applied in\n\nNone.\n" % (n, n, status, more, n, n, rule or "rule %d." % n))

    def adr(n, status, decision, more=""):
        return ("---\nid: ADR-%04d\ntitle: A%d\ntype: decision\nstatus: %s\n%s---\n# ADR-%04d: A%d\n\n## Context\n\nWhy.\n\n## Decision\n\n%s\n\n"
                "## Consequences\n\nSome.\n" % (n, n, status, more, n, n, decision))
    ARD_AT = "specifications/PRD-ACME-17-x/ard.md"
    ARD = ("---\nkind: ard\nkey: ACME-17\n---\n# ARD\n\n## Context\n\n- never read\n\n## Architecture decisions\n\n"
           + "".join("### [AD#%d]: T%d\n\n**Rule:** rule %d.\n\n" % (n, n, n) for n in range(1, 9)) +
           "## Contracts\n\n| AD | Interface |\n|---|---|\n| [AD#1] | lists use a cursor |\n\n## Stack & invariants\n\n"
           "Architecture governance: kb @ abc1234 (2026-01-01)\n\n- Times are UTC.\n\n## Edge cases & risks\n\n- A retry may arrive twice.\n\n"
           "## Cross-repo / component approach\n\n- The api owns totals.\n\n## Open questions\n\n"
           "- [ ] Architecture review — [STD-API-002 Lists](standards/api/STD-API-002-l.md): the export has no page size\n"
           "- No checkbox — [ADR-0001 A1](decisions/ADR-0001-a.md): departs, needs a review\n- [ ] radar: Redis not listed\n"
           "- [x] Settled — [STD-API-002 Lists](standards/api/STD-API-002-l.md): done\n"
           "- [ ] See [ACME-17-AD3 T3](../../architecture/decisions/ACME-17-AD3.md)\n- [ ] A plain question\n\n## Deferred\n\n- never read\n")
    RECS = {1: rid(1), 2: rid(2, more="promotion: declined\npromotion_note: ours\n"), 3: rid(3, more="promotion: rejected\npromoted_to: ADR-0009\n"),
            4: rid(4, more="promotion: proposed\npromoted_to: ADR-0002\n"), 5: rid(5, more="promotion: accepted\npromoted_to: ADR-0001\n"),
            6: rid(6, more="promotion: covered\npromoted_to: STD-API-002\n"), 7: rid(7, "superseded", "superseded_by: ACME-17-AD1\n")}
    SPECS = dict({ARD_AT: ARD, "architecture/index.yaml": "artifacts: []\n"},
                 **{"architecture/decisions/ACME-17-AD%d.md" % n: b for n, b in RECS.items()})
    ARCH = {"decisions/ADR-0001-a.md": adr(1, "accepted", "Everything is versioned."), "decisions/ADR-0002-b.md": adr(2, "proposed", "Not yet."),
            "decisions/README.md": "# ADRs\n\nADR-0001\n", "index.yaml": "artifacts: [] # ACME-17-AD1\n", "tests/test_x.py": "# ACME-17-AD1\n",
            "standards/api/STD-API-002-l.md": "---\nid: STD-API-002\ntype: standard\nstatus: active\n---\n# Lists\n\n- Page (ACME-17-AD2).\n",
            "GLOSSARY.md": "# G\n", "CONTRIBUTING.md": "Write `docs: propose ADR-0001 ...`, citing ACME-17-AD7.\n", "README.md": "ADR-0001\n",
            "templates/ADR-template.md": "Origin: ACME-17-AD1\n"}

    with tempfile.TemporaryDirectory() as tmp:
        sp, ar = os.path.join(tmp, "specs"), os.path.join(tmp, "arch")
        os.mkdir(sp), os.mkdir(ar), init(sp), init(ar)
        commit(sp, SPECS), commit(ar, ARCH)

        def run():
            code, out, err = cli("--specs", sp, "--specs-ref", "main", "--arch", ar, "--arch-ref", "main", "--collect")
            if out is None:
                failures.append("collect did not run: %s" % err)
            return out or dict.fromkeys(("items", "stale_citations", "waiting", "unharvested", "pending", "orphans", "problems"), [])

        def keys(out):
            return [(i["kind"], i["source"]) for i in out["items"]]

        out = run()
        want = [("adr", "ADR-0001"), ("record", "ACME-17-AD1"), ("record", "ACME-17-AD2"), ("statement", "ACME-17 ARD § Contracts"),
                ("statement", "ACME-17 ARD § Cross-repo / component approach"), ("statement", "ACME-17 ARD § Edge cases & risks"),
                ("statement", "ACME-17 ARD § Stack & invariants"), ("review", "ACME-17 ARD review"), ("review", "ACME-17 ARD review"),
                ("review", "ACME-17 ARD review")]
        check(sorted(keys(out)) == sorted(want) and [i["n"] for i in out["items"]] == list(range(1, 11)), "items_by_source: %r" % keys(out))
        by = {i["source"]: i for i in out["items"]}
        check(by.get("ADR-0001", {}).get("text") == "A1 — Everything is versioned." and by.get("ACME-17-AD1", {}).get("text") == "T1 — rule 1."
              and by.get("ACME-17 ARD § Stack & invariants", {}).get("text") == "Times are UTC.", "item_texts: %r" % by)
        check([w["id"] for w in out["waiting"]] == ["ACME-17-AD4"], "waiting: %r" % out["waiting"])
        check([i["text"][:12] for i in out["items"] if i["kind"] == "review"] == ["Architecture", "No checkbox ", "radar: Redis"],
              "reviews_open_only: %r" % [i["text"] for i in out["items"] if i["kind"] == "review"])
        check(out["unharvested"] == [{"file": ARD_AT, "ids": ["ACME-17-AD8"]}], "unharvested: %r" % out["unharvested"])
        check(out.get("ledger") == "none" and out.get("done") == 0 and out["problems"] == [], "no_ledger: %r" % out["problems"])
        line = SPECS[ARD_AT].split("\n").index("- Times are UTC.") + 1
        check(by.get("ACME-17 ARD § Stack & invariants", {}).get("line") == line, "item_line")
        check(by.get("ACME-17-AD2", {}).get("cited_in") == ["standards/api/STD-API-002-l.md"]
              and by.get("ACME-17-AD1", {}).get("cited_in") == [] and by.get("ADR-0001", {}).get("cited_in") == [],
              "cited_in leaves out the catalog, the tests, the ADR folder and what only explains the repository: %r" % by.get("ADR-0001"))
        check([(c["id"], c["path"]) for c in out["stale_citations"]] == [("ACME-17-AD7", "CONTRIBUTING.md")], "stale_citation in a guide: %r" % out["stale_citations"])

        # every spelling of a citation, and a dead one
        commit(ar, {"GLOSSARY.md": "# G\n\n| a | ACME-17 ARD [AD#5] [AD#1] | x |\n| b | ACME-17 ARD § Contracts | ADR-0001. |\n| c | ACME-17-AD7, ACME-17-AD12 | |\n"})
        out = run()
        by = {i["source"]: i for i in out["items"]}
        check(all(by.get(k, {}).get("cited_in") == ["GLOSSARY.md"] for k in ("ACME-17-AD1", "ACME-17 ARD § Contracts", "ADR-0001")),
              "cited_in_forms: %r" % {k: v.get("cited_in") for k, v in by.items()})
        check(out["stale_citations"] [1:] == [{"id": "ACME-17-AD7", "status": "superseded", "successor": "ACME-17-AD1", "path": "GLOSSARY.md", "line": 5,
                                                "source": "citation of ACME-17-AD7 in GLOSSARY.md", "text": "| c | ACME-17-AD7, ACME-17-AD12 | |",
                                                "digest": digest("| c | ACME-17-AD7, ACME-17-AD12 | |")}], "stale_citation: %r" % out["stale_citations"])
        commit(sp, {"architecture/decisions/ACME-17-AD7.md": rid(7, "withdrawn")})
        check([(c["status"], c["successor"]) for c in run()["stale_citations"]] == [("withdrawn", None)] * 2, "stale_citation withdrawn")

        # a ledger: what is done stays done, moved and wrapped text too; what was edited comes back with what it was
        out = run()
        done = [{"source": i["source"], "digest": i["digest"], "text": i["text"], "outcome": "not-needed", "note": "n"} for i in out["items"]]
        for e in done:
            if e["source"].endswith("§ Contracts"):
                e.update(outcome="applied", chapters=["GLOSSARY"])
                del e["note"]
        plan = os.path.join(tmp, "plan.json")
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"entries": done}, fh)
        code, _, err = cli("--arch", ar, "--record", plan)
        commit(ar, {})
        out = run()
        check(code == 0 and out["items"] == [] and out.get("done") == 10 and out.get("ledger") == "read", "all_done: %s %r" % (err, keys(out)))
        moved = ARD.replace("- Times are UTC.\n", "- New one.\n- Times\n  are UTC.\n").replace("- A retry may arrive twice.", "- A retry may arrive three times.")
        commit(sp, {ARD_AT: moved})
        out = run()
        check([i["text"] for i in out["items"]] == ["New one.", "A retry may arrive three times."], "statement_moved_or_wrapped_is_done: %r" % keys(out))
        prior = {i["text"]: i["prior"] for i in out["items"]}
        check((prior.get("A retry may arrive three times.") or {}).get("text") == "A retry may arrive twice." and prior.get("New one.") is None,
              "statement_edited_is_new: %r" % prior)
        commit(sp, {"architecture/decisions/ACME-17-AD1.md": rid(1, rule="rule 1, stricter.")})
        check(("record", "ACME-17-AD1") in keys(run()), "record_changed_is_new")
        commit(sp, {ARD_AT: moved.replace("| [AD#1] | lists use a cursor |\n", "")})
        out = run()
        check([(o["source"], o["chapters"]) for o in out["orphans"]] == [("ACME-17 ARD § Contracts", ["GLOSSARY"])], "orphans: %r" % out["orphans"])
        # what replaced an entry drops it: the old text is no orphan, and back again it is new
        keep = text(os.path.join(ar, LEDGER))
        lists = moved.replace("lists use a cursor", "lists use a cursor of 50")
        commit(sp, {ARD_AT: lists})
        got = [i for i in run()["items"] if i["source"].endswith("§ Contracts")]
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"entries": [{"source": i["source"], "digest": i["digest"], "text": i["text"], "outcome": "applied", "chapters": ["GLOSSARY"]} for i in got],
                       "drop": [{"source": i["prior"]["source"], "digest": i["prior"]["digest"]} for i in got if i["prior"]]}, fh)
        code, _, err = cli("--arch", ar, "--record", plan)
        commit(ar, {})
        out = run()
        check(code == 0 and len(got) == 1 and out["orphans"] == [] and not [i for i in out["items"] if i["source"].endswith("§ Contracts")],
              "replaced_is_no_orphan: %s %r" % (err, out["orphans"]))
        commit(sp, {ARD_AT: moved})
        check([i["text"] for i in run()["items"] if i["source"].endswith("§ Contracts")] == ["| [AD#1] | lists use a cursor |"], "reverted_text_is_new")
        commit(ar, {LEDGER: keep, "GLOSSARY.md": "# G\n\n| c | ACME-17-AD7, ACME-17-AD12 | |\n"})
        commit(sp, {ARD_AT: moved.replace("| [AD#1] | lists use a cursor |\n", "")})
        check(run()["orphans"] == [], "an orphan no chapter cites is none")
        c = run()["stale_citations"][-1]
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump({"entries": [{"source": c["source"], "digest": c["digest"], "text": c["text"], "outcome": "not-needed", "note": "history"}]}, fh)
        code, _, err = cli("--arch", ar, "--record", plan)
        commit(ar, {"CHANGELOG.md": "- ACME-17-AD7 replaced\n"})
        check(code == 0 and [x["path"] for x in run()["stale_citations"]] == ["CONTRIBUTING.md"], "a dead citation kept on purpose is settled; a changelog is history: %s" % err)

        # a ledger a person broke is said, never read as empty in silence
        good = text(os.path.join(ar, LEDGER)) if os.path.exists(os.path.join(ar, LEDGER)) else HEADER
        commit(ar, {LEDGER: good.replace("    outcome: not-needed\n", "    outcome: perhaps\n", 1)})
        out = run()
        check([p["kind"] for p in out["problems"]] == ["ledger"], "ledger_problem_is_reported: %r" % out["problems"])
        commit(ar, {LEDGER: good})

        # an earlier run's branch
        more = good + "  - source: ADR-0009\n    digest: %s\n    outcome: not-needed\n    note: n\n" % ("9" * 16)
        git(ar, "switch", "-q", "-c", "docs/apply-1")
        commit(ar, {LEDGER: more})
        git(ar, "switch", "-q", "main")
        check(run()["pending"] == ["docs/apply-1"], "pending_branch")
        git(ar, "switch", "-q", "-c", "other")
        commit(ar, {"GLOSSARY.md": "# other\n"})
        git(ar, "switch", "-q", "main")
        check(run()["pending"] == ["docs/apply-1"], "pending_branch: one that touches no ledger is not")
        commit(ar, {LEDGER: more + "  - source: ADR-0008\n    digest: %s\n    outcome: not-needed\n    note: n\n" % ("8" * 16)}, "squashed")
        check(run()["pending"] == [], "pending_branch: squash-merged")

        git(ar, "switch", "-q", "-c", "old", "main")
        commit(ar, {"GLOSSARY.md": "# old\n"})
        git(ar, "switch", "-q", "main")
        commit(ar, {LEDGER: "\n".join(more.split("\n")[:-5]) + "\n"}, "an entry taken out, to be asked again")
        check(run()["pending"] == [], "pending_branch: one cut before an entry was taken out holds nothing new: %r" % run()["pending"])

        commit(ar, {LEDGER: more}, "squash of docs/apply-1")
        commit(ar, {LEDGER: good}, "a later run drops its entry")
        check(run()["pending"] == [], "pending_branch: landed once, dropped since: %r" % run()["pending"])
        git(ar, "switch", "-q", "-c", "docs/apply-2")
        commit(ar, {LEDGER: more.replace("9" * 16, "7" * 16)})
        git(ar, "switch", "-q", "main")
        git(ar, "merge", "-q", "-s", "ours", "-m", "its ledger left out", "docs/apply-2")
        check(run()["pending"] == [], "pending_branch: merged with its ledger left out: %r" % run()["pending"])
        commit(ar, {"docs/adr/template.md": "# T\n\nStatus: <status>\n", "templates/x.md": "x\n"})
        commit(sp, {ARD_AT: moved + "\n```\nnever closed\n"})
        check([(x["kind"], x["file"]) for x in run()["problems"]] == [("open-fence", ARD_AT)], "an open fence is said, an ADR template is not: %r" % run()["problems"])

        # no team knowledge base
        commit(sp, dict({p: None for p in SPECS if p.startswith("architecture/")}))
        out = run()
        check(out.get("team") is False and out["unharvested"] == [] and [p for p in out["problems"] if p["kind"] not in ("ledger", "open-fence")] == [], "no_team_kb: %r" % out["problems"])
        code, _, err = cli("--specs", sp, "--specs-ref", "nope", "--arch", ar, "--arch-ref", "main", "--collect")
        check(code == 2 and err.count("\n") == 1, "bad_ref")

    # --- where an architecture repository keeps things
    with tempfile.TemporaryDirectory() as tmp:
        sp, ar = os.path.join(tmp, "specs"), os.path.join(tmp, "arch")
        os.mkdir(sp), os.mkdir(ar), init(sp), init(ar)
        git(ar, "remote", "add", "origin", "git@h:o/r.git")
        q = ("- [ ] see the [security questionnaire](https://h/form)\n- [ ] see [their rule](https://h/o/other/blob/main/docs/standards/lists.md)\n- [ ] departs from [ADR-0002-b B](x.md)\n- [ ] and from [PAT-001-outbox Outbox](https://h/o/r/blob/%s/patterns/PAT-001-outbox.md)\n"
             "- [ ] and [our list rule](https://h/o/r/-/blob/main/standards/lists.md#x)\n" % ("a" * 40))
        commit(sp, {ARD_AT: "---\nkey: ACME-17\n---\n# A\n\n## Architecture decisions\n\n### [AD#1]: T\n\nno rule\n\n## Open questions\n\n```\n# c\n```\n\n" + q,
                    "architecture/decisions/ACME-17-AD9.md": rid(9)})
        commit(ar, {"decisions/README.md": "# none here\n", "docs/adr/api/ADR-0002-b.md": "# ADR-0002: B\n\n## Status\n\nAccepted\n\n## Decision\n\nDo:\n\n```sh\n# run it\n```\n\nand NEVER y.\n",
                    "docs/adr/0003-c.md": "# C\n\nStatus: Implemented\n\n## Decision\n\nZ.\n", "patterns/PAT-001-outbox.md": "# Outbox\n", "standards/lists.md": "# Lists\n\nAB-17 ARD § Contracts\n", "principles/security.md": "# S\n", "docs/adr/ADR-0012-one-invoice-template.md": "# ADR-0012: I\n\nStatus: Accepted\n\n## Decision\n\nOne template.\n",
                    LEDGER: render_ledger([{"source": "ACME-17 ARD review", "digest": "e" * 16, "text": "t", "outcome": "needs-adr", "adr": "ADR-0002-b"}])})
        check((cli("--arch", ar, "--arch-ref", "main", "--needs-adr")[1] or {}).get("entries") == [{"adr": "ADR-0002", "source": "ACME-17 ARD review", "text": "t"}],
              "needs_adr_by_stem")
        code, out, err = cli("--specs", sp, "--specs-ref", "main", "--arch", ar, "--arch-ref", "main", "--collect")
        out = out or dict.fromkeys(("items", "problems", "unharvested"), [])
        check([(i["source"], i["text"][-12:]) for i in out["items"] if i["kind"] == "adr"] == [("ADR-0002", "and NEVER y."), ("ADR-0012", "ne template.")], "adrs_in_any_folder: %s %r" % (err, out["items"]))
        check([x["kind"] for x in out["problems"] if x["file"].startswith("docs/adr")] == ["unknown-status"], "adr_status_unknown_is_said: %r" % out["problems"])
        check(len([i for i in out["items"] if i["kind"] == "review"]) == 3, "reviews_by_stem_and_by_path: %r" % [i["text"] for i in out["items"] if i["kind"] == "review"])
        known = _organisation(ar, H.resolve(ar, "main"), H.list_files(ar, "main"))[1]
        for want, word, to in ((True, "ADR-0002", "https://h/O/R/blob/main/docs/adr/api/ADR-0002-b.md"), (True, "ADR-0002", "https://h/old/r/blob/main/docs/adr/api/ADR-0002-b.md"),
                               (False, "ADR-0002", "https://h/other/x/blob/main/ADR-0002-theirs.md"), (True, "our", "../arch/standards/lists.md#x"), (True, "our", "./standards/lists.md"),
                               (True, "our", "https://h/o/r/blob/feat/x/standards/lists.md"), (True, "the", "../radar/radar.yaml"), (False, "security", "https://h/form")):
            check(_names_artifact(word, to, known) is want, "names_artifact: %s %s" % (word, to))
        check(out["unharvested"] == [], "unharvested leaves out what a harvest cannot record")
    check(_citations([("a.md", "AB-17 ARD § Contracts")], set(), set(), {"B-17"}) == {}, "a key is matched whole")

    # --- the two reads other commands make
    with tempfile.TemporaryDirectory() as tmp:
        ar = os.path.join(tmp, "arch")
        os.mkdir(ar), init(ar), commit(ar, ARCH)
        ard = os.path.join(tmp, "ard.md")
        with open(ard, "w", encoding="utf-8") as fh:
            fh.write(ARD)
        code, out, err = cli("--arch", ar, "--arch-ref", "main", "--reviews", ard)
        found = (out or {}).get("reviews", [])
        check(code == 0 and [r["outcome"] for r in found] == [None] * 3 and out["ledger"] == "none", "reviews_with_no_ledger: %s %r" % (err, out))
        led = [{"source": "ACME-17 ARD review", "digest": digest(found[0]["text"]) if found else "0" * 16, "outcome": "applied", "chapters": ["STD-API-002"]},
               {"source": "ACME-17 ARD review", "digest": digest(found[1]["text"]) if found else "1" * 16, "outcome": "needs-adr", "adr": "ADR-0001", "text": "departs"},
               {"source": "ACME-18 ARD review", "digest": "2" * 16, "outcome": "needs-adr", "adr": "ADR-0002", "text": "not accepted"}]
        commit(ar, {LEDGER: render_ledger(led)})
        code, out, err = cli("--arch", ar, "--arch-ref", "main", "--reviews", ard)
        found = (out or {}).get("reviews", [])
        check([(r["outcome"], r["chapters"], r["adr"]) for r in found]
              == [("applied", ["STD-API-002"], None), ("needs-adr", None, "ADR-0001"), (None, None, None)]
              and [r["adr_live"] for r in found] == [None, True, None]
              and [ARD.split("\n")[r["line"] - 1][:6] for r in found] == ["- [ ] ", "- No c", "- [ ] "], "reviews_with_outcomes: %s %r" % (err, found))
        code, out, err = cli("--arch", ar, "--arch-ref", "main", "--needs-adr")
        check(out == {"entries": [{"adr": "ADR-0001", "source": "ACME-17 ARD review", "text": "departs"}], "problems": []},
              "needs_adr_live_only: %s %r" % (err, out))
        commit(ar, {"decisions/ADR-0001-a.md": adr(1, "superseded", "Everything is versioned.", "superseded_by: ADR-0003\n")})
        got = (cli("--arch", ar, "--arch-ref", "main", "--reviews", ard)[1] or {}).get("reviews", [{}, {}])
        check([(r.get("adr_live"), r.get("successor")) for r in got][1:2] == [(False, "ADR-0003")], "reviews_whose_adr_was_superseded: %r" % got)
        commit(ar, {"decisions/ADR-0001-a.md": ARCH["decisions/ADR-0001-a.md"]})
        area = os.path.join(tmp, "ard-billing.md")
        with open(area, "w", encoding="utf-8") as fh:
            fh.write(ARD)
        commit(ar, {LEDGER: render_ledger([dict(led[0], source="ACME-17-billing ARD review")])})
        check([r["outcome"] for r in (cli("--arch", ar, "--arch-ref", "main", "--reviews", area)[1] or {}).get("reviews", [])][:1] == ["applied"],
              "reviews_of_an_area_ard")
        nokey = os.path.join(tmp, "ard-nokey.md")
        with open(nokey, "w", encoding="utf-8") as fh:
            fh.write(ARD.replace("key: ACME-17\n", ""))
        check(cli("--arch", ar, "--arch-ref", "main", "--reviews", nokey)[0] == 2, "reviews_of_an_ard_with_no_key")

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
        elif not a.arch_ref:
            raise Abort("--%s needs --arch-ref" % modes[0].replace("_", "-"))
        elif a.reviews:
            out = reviews(a.arch, a.arch_ref, a.reviews)
        elif a.needs_adr:
            out = needs_adr(a.arch, a.arch_ref)
        else:
            if not (a.specs and a.specs_ref and a.arch_ref):
                raise Abort("--collect needs --specs, --specs-ref and --arch-ref")
            out = collect(a.specs, a.specs_ref, a.arch, a.arch_ref)
    except Exception as e:  # anything unexpected is "could not run", never a partial result
        print("architecture-apply: not run (%s: %s)" % (type(e).__name__, " ".join(str(e).split())), file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2))  # ASCII-escaped: valid JSON on any stdout encoding
    return 0


if __name__ == "__main__":
    sys.exit(main())
