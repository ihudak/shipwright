#!/usr/bin/env python3
"""Hold plugins/product-workflows/scripts/findings.py against the texts it reads by.

  findings_selftest.py

The script loads nothing of workflows-core, so it carries what it needs of that plugin's grounding-format: the fields of a
finding, in their order, and the verdicts. A field or a verdict added there, or renamed, would be named by the script as one no
finding has, or left out of a filter, with nothing to show for it but a remark in some later run. So this compares them, and
holds a finding's first line, in each spelling the script writes or reads as the format spells it, against the pattern
lineage.py takes one by. It carries, too, what /prd-ground's prompts, its state files and grounding-verifier's answer hold: the
fields a blind input may carry above all, since one the command added and the script did not know would be reported on every
run, and one the script allowed and nobody meant would pass the blind step unseen. It reads the tree and changes nothing.
"""
import importlib.util
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def module(path):
    spec = importlib.util.spec_from_file_location("findings", path)
    made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    return made


def section(text, head):
    """The text of one section, down to the next heading of its level or above."""
    level = len(head) - len(head.lstrip("#"))
    body = text.split("\n" + head, 1)[1]
    return re.split(r"\n#{1,%d} " % level, body, maxsplit=1)[0]


def main():
    f = module(os.path.join(ROOT, "plugins", "product-workflows", "scripts", "findings.py"))
    with open(os.path.join(ROOT, "plugins", "workflows-core", "references", "grounding-format.md"), encoding="utf-8") as fh:
        text = fh.read()
    with open(os.path.join(ROOT, "plugins", "workflows-core", "scripts", "lineage-kinds.json"), encoding="utf-8") as fh:
        start = json.load(fh)["kinds"]["grounding"]["items"][0]["start"]
    with open(os.path.join(ROOT, "plugins", "product-workflows", "commands", "prd-ground.md"), encoding="utf-8") as fh:
        command = fh.read()
    with open(os.path.join(ROOT, "plugins", "product-workflows", "agents", "grounding-verifier.md"), encoding="utf-8") as fh:
        agent = fh.read()

    def prompt(mode):
        """The names at a batch's left edge and those of one entry, in the block that dispatches the verifier in this mode."""
        body = command.split('> "mode: %s\n' % mode, 1)[1].split("> Write no file but", 1)[0].split("> Return ", 1)[0]
        return ["mode"] + re.findall(r"(?m)^\s*> ([a-z_]+):", body), re.findall(r"(?m)^\s*>   (?:- |  )([a-z_]+):", body)
    answer = section(agent, "### `mode: derive`\n\n```yaml\nmode:    derive") + section(agent, "### `mode: compare`\n\n```yaml\nmode:    compare")
    returned = re.findall(r"(?m)^(?:  - |    )([a-z_]+):", answer)
    state = re.search(r"(?ms)^  - id: <its stable number>\n.*?```", command).group(0)
    told = re.findall(r"(?m)^\| `([a-z_]+)` \|", section(text, "## 2. The finding record").split("\n### ")[0])
    verdicts = re.findall(r"(?m)^\| `([A-Z-]+)` \|", section(text, "## 3. Verdicts").split("\n### ")[0])
    outcomes = re.findall(r"(?m)^\| `([a-z-]+)` \|", section(text, "## 8. Verification").split("| Outcome | Meaning |", 1)[1].split("\n\n", 1)[0])
    want = (
        ("the fields of section 2, then outcome and notes", list(f.FIELDS), told + ["outcome", "notes"]),
        ("the verdicts of section 3", list(f.VERDICTS), verdicts),
        ("the outcomes of section 8", list(f.OUTCOMES), outcomes),
        ("the example of section 2.1 is read", [b.id for b in f.blocks(re.search(r"(?m)^- id: \[CG#12\]\n(?:  .*\n)+", text).group(0).split("\n"))[0]], ["CG#12"]),
        ("a blind input's fields, of a batch", list(f.BLIND_TOP), prompt("derive")[0]),
        ("a blind input's fields, of a finding", list(f.BLIND), prompt("derive")[1]),
        ("a comparison's input", list(f.COMPARED), prompt("compare")[1]),
        ("the verifier's answer", sorted(f.ANSWER), sorted(set(returned))),
        ("the state file", list(f.STATE), re.findall(r"(?m)^  (?:- |  )([a-z_]+):", state)),
        ("the tests the command names", [t for t in ("missing", "twice", "not-asked", "blank", "echo", "position", "unread", "word", "unblind", "round", "no-outcome", "settling", "pair")
                                         if "`%s`" % t not in command], []),
        ("lineage.py takes the same first line", [bool(re.match(start, line)) and bool(f.OPENS.match(line)) for line in ("- id: [CG#1]", "- id:    [DG#20]", "  - id: [CG#3]")], [True] * 3),
    )
    bad = [name for name, got, ought in want if got != ought or not (got or ought) and "tests" not in name]
    for name, got, ought in want:
        print("%s %s%s" % ("FAIL" if name in bad else "ok  ", name, ": %r, not %r" % (got, ought) if name in bad else ""))
    print("findings against the format: %d/%d passed" % (len(want) - len(bad), len(want)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
