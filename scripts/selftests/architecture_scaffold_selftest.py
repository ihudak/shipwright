#!/usr/bin/env python3
"""Run the tests an architecture repository is set up with, on one just set up, then break it and see them fail.

  uv run --no-project --no-build --quiet --with pytest --with pyyaml python scripts/selftests/architecture_scaffold_selftest.py

plugins/product-workflows/scaffold/architecture/tests/ is written into a user's repository and is what tells them that
their catalog, files, ADR table, radar and citations disagree. A check there that never fails would say nothing, so each
change below is one a person could make by mistake, and must be caught. Needs pytest and PyYAML, as those tests do.
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT = os.path.join(ROOT, "plugins", "product-workflows", "scripts", "architecture-init.py")
ANSWERS = {"project": "Müller & Søn's: \"One\"", "approver": "The architect", "date": "2026-12-23"}
STD = "standards/api/STD-API-001-lists.md"
CHAPTER = '---\nid: STD-API-001\ntitle: "Lists: every one pages"\ntype: standard\nstatus: %s\ntags: [api]\nsources: ["Contract § REF-012", "Contract § 3"]\n---\n# STD-API-001: Lists: every one pages\n\n**Rule:** Every list pages (Contract § 3, PRI-104, § 3.2 REF-012).\n'
ENTRY = '  - id: STD-API-001\n    type: standard\n    title: "Lists: every one pages"\n    status: active\n    path: %s\n    tags: [api]\n' % STD

INVENTORY = {"repos": [{"name": "acme-api", "commit": "abc1234", "date": "2026-12-20"}],
             "technologies": [{"n": n, "package": p, "ecosystem": "composer", "group": "runtime", "declared": [{"repo": "acme-api", "version": v, "path": "composer.json", "line": n}]}
                              for n, p, v in ((1, "laravel/framework", "^13.0"), (2, "php", ""))]}
PLAN = {"entries": [{"pick": [1], "name": "Laravel", "quadrant": "languages-frameworks", "ring": "hold", "note": "say \"why\": here"},
                    {"pick": [2], "name": "PHP", "quadrant": "languages-frameworks"}]}


def main():
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        made = [0]

        def write(root, rel, body, mode="w"):
            os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
            with open(os.path.join(root, rel), mode, encoding="utf-8") as fh:
                fh.write(body)

        def swap(root, rel, old, new):
            with open(os.path.join(root, rel), encoding="utf-8") as fh:
                body = fh.read()
            if body.count(old) < 1:
                sys.exit("architecture_scaffold_selftest: %s does not hold %r" % (rel, old))
            write(root, rel, body.replace(old, new, 1))

        def fresh(standard=True, radar=True):
            made[0] += 1
            root = os.path.join(tmp, "r%d" % made[0])
            write(tmp, "answers.json", json.dumps(ANSWERS))
            subprocess.run([sys.executable, SCRIPT, "--foundation", os.path.join(tmp, "answers.json"), "--root", root],
                           check=True, stdout=subprocess.DEVNULL)
            if standard:
                write(root, STD, CHAPTER % "active")
                write(root, "index.yaml", ENTRY, "a")
            if radar:
                write(tmp, "inventory.json", json.dumps(INVENTORY))
                write(tmp, "plan.json", json.dumps(PLAN))
                subprocess.run([sys.executable, SCRIPT, "--radar", os.path.join(tmp, "plan.json"), "--from", os.path.join(tmp, "inventory.json"),
                                "--root", root], check=True, stdout=subprocess.DEVNULL)
            return root

        def passes(root):
            r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=root,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if r.returncode not in (0, 1):
                sys.exit("architecture_scaffold_selftest: pytest did not run:\n" + r.stdout.decode("utf-8", "replace"))
            return r.returncode == 0, r.stdout.decode("utf-8", "replace")

        for what, standard, radar in (("the foundation alone", False, False), ("a standard beside it", True, False),
                                      ("a radar beside it", False, True), ("both", True, True)):
            ok, out = passes(fresh(standard, radar))
            if not ok:
                failures.append("%s: its tests fail\n%s" % (what, out[-1500:]))

        broken = (
            ("an ADR missing from the table", lambda r: swap(r, "decisions/README.md", "| [ADR-0001]", "| [ADR-0002]")),
            ("a file missing from the catalog", lambda r: swap(r, "index.yaml", ENTRY, "")),
            ("a duplicate id", lambda r: write(r, "index.yaml", ENTRY, "a")),
            ("a title that differs", lambda r: swap(r, "index.yaml", "every one pages", "all page")),
            ("a status outside its list", lambda r: (swap(r, STD, "status: active", "status: approved"), swap(r, "index.yaml", "type: standard\n    title: \"Lists: every one pages\"\n    status: active", "type: standard\n    title: \"Lists: every one pages\"\n    status: approved"))),
            ("a standard with no rule", lambda r: swap(r, STD, "**Rule:** ", "")),
            ("a citation of an id nothing holds", lambda r: write(r, "GLOSSARY.md", "\nSee STD-X-999.\n", "a")),
            ("the second of two ids beside one slash", lambda r: write(r, "GLOSSARY.md", "\nSee ADR-0001/ADR-0099.\n", "a")),
            ("a ring that is none", lambda r: swap(r, "radar/radar.yaml", "ring: hold", "ring: keep")),
            ("two radar names that differ in case", lambda r: swap(r, "radar/radar.yaml", '"PHP"', '"LARAVEL"')),
            ("a radar the catalog does not list", lambda r: swap(r, "index.yaml", "  - id: RADAR\n    type: radar\n    title: \"Technology radar\"\n    status: active\n    path: radar/radar.yaml\n    tags: []\n", "")),
            ("a radar gone, its entry left", lambda r: os.remove(os.path.join(r, "radar/radar.yaml"))),
            ("a pattern cited beside another that is there", lambda r: (write(r, "patterns/PAT-001-x.md", CHAPTER.replace("STD-API-001", "PAT-001").replace("type: standard", "type: pattern") % "active"),
                                                                        write(r, "index.yaml", ENTRY.replace("STD-API-001", "PAT-001").replace("type: standard", "type: pattern").replace(STD, "patterns/PAT-001-x.md").replace("standards/api/PAT-001-lists.md", "patterns/PAT-001-x.md"), "a"),
                                                                        write(r, "GLOSSARY.md", "\nSee PAT-002.\n", "a"))),
            ("a ledger chapter that is not there", lambda r: swap(r, "applied.yaml", "README.md", "STD-X-999")),
        )
        for what, change in broken:
            root = fresh()
            change(root)
            if passes(root)[0]:
                failures.append("%s: not caught" % what)
    print("architecture scaffold selftest: %s, %d changes %s" % ("FAIL" if failures else "PASS", len(broken), "tried" if failures else "caught"))
    for f in failures:
        print("  " + f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
