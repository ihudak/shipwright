"""Checks that the catalog (index.yaml), the artifact files, the ADR table, the radar, the ledger and the citations
agree with one another. README.md says how to run them.
"""

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = {"decisions": "decision", "standards": "standard", "principles": "principle", "patterns": "pattern",
           "reference-architectures": "reference-architecture"}
CHAPTER = {"draft", "active", "deprecated"}
STATUSES = {"decision": {"proposed", "accepted", "rejected", "deprecated", "superseded"}, "standard": CHAPTER,
            "principle": CHAPTER, "pattern": CHAPTER, "reference-architecture": CHAPTER, "radar": {"active"}}
IDS = {"decision": r"ADR-\d{4}", "standard": r"STD-[A-Z0-9]+-\d{3}", "principle": r"PRI-\d{3}", "pattern": r"PAT-\d{3}",
       "reference-architecture": r"REF-\d{3}"}
CITED = {kind: re.compile(r"(?<![\w-])%s(?![\w-])" % pattern) for kind, pattern in IDS.items()}
RADAR = "radar/radar.yaml"
RINGS = {"adopt", "trial", "assess", "hold", "retire"}
QUADRANTS = {"languages-frameworks", "platforms", "tools", "techniques"}
OUTCOMES = {"applied", "not-needed", "refused", "needs-adr"}


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def rel(path):
    return path.relative_to(ROOT).as_posix()


def frontmatter(path):
    match = re.match(r"^---\n(.*?)\n---\n", read(path), re.S)
    assert match, f"{path} has no frontmatter"
    return yaml.safe_load(match.group(1)) or {}, read(path)[match.end():]


def artifacts():
    return [rel(p) for folder in FOLDERS for p in sorted((ROOT / folder).rglob("*.md")) if p.name.lower() not in {"readme.md", "index.md"}]


@pytest.fixture(scope="module")
def catalog():
    data = yaml.safe_load(read("index.yaml"))
    assert isinstance(data, dict) and isinstance(data.get("artifacts"), list), "index.yaml needs an artifacts: list"
    return data["artifacts"]


def test_catalog_entries_are_complete_and_unique(catalog):
    for entry in catalog:
        for key in ("id", "type", "title", "status", "path"):
            assert entry.get(key), f"catalog entry {entry} lacks {key}"
        assert entry["type"] in STATUSES, f"{entry['id']}: unknown type {entry['type']}"
        assert entry["status"] in STATUSES[entry["type"]], f"{entry['id']}: status {entry['status']} not allowed"
        assert (ROOT / entry["path"]).is_file(), f"{entry['id']}: {entry['path']} does not exist"
    for key in ("id", "path"):
        values = [entry[key] for entry in catalog]
        assert len(values) == len(set(values)), f"given twice: {sorted({v for v in values if values.count(v) > 1})}"


def test_every_artifact_matches_its_catalog_entry(catalog):
    by_path = {entry["path"]: entry for entry in catalog}
    for path in artifacts():
        meta, body = frontmatter(path)
        kind = FOLDERS[path.split("/")[0]]
        assert path in by_path, f"{path} is missing from index.yaml"
        for key in ("id", "type", "title", "status"):
            assert meta.get(key) == by_path[path][key], f"{path}: {key} is {meta.get(key)!r}, and {by_path[path][key]!r} in index.yaml"
        assert meta["type"] == kind, f"{path}: type {meta['type']}, expected {kind}"
        assert re.fullmatch(IDS[kind], meta["id"]), f"{path}: id {meta['id']} does not fit its type"
        assert path.split("/")[-1].startswith(meta["id"] + "-"), f"{path}: file name does not start with {meta['id']}-"
        if kind not in {"decision", "reference-architecture"}:
            assert re.search(r"^\*\*Rule:\*\* \S", body, re.M), f"{path}: no **Rule:** line"


def test_adr_table_lists_every_adr():
    row = r"^\| \[(ADR-\d{4})\]\(([^)]+)\) \| (.+?) \| (\w+) \| \d{4}-\d{2}-\d{2} \|$"
    rows = {m[1]: (m[0], m[2], m[3]) for m in re.findall(row, read("decisions/README.md"), re.M)}
    files = {}
    for path in artifacts():
        if path.startswith("decisions/"):
            meta, _ = frontmatter(path)
            files[path[len("decisions/"):]] = (meta["id"], meta["title"], meta["status"])
    assert rows == files, "decisions/README.md and the ADR files differ"


def test_radar(catalog):
    listed = [e for e in catalog if e["type"] == "radar"]
    if not (ROOT / RADAR).exists():
        assert not listed, "index.yaml lists a radar that is not there"
        return
    assert [e["path"] for e in listed] == [RADAR], f"index.yaml does not list {RADAR}"
    names = []
    for entry in yaml.safe_load(read(RADAR))["entries"]:
        assert entry.get("name"), f"radar entry without a name: {entry}"
        assert entry.get("ring") in RINGS, f"{entry['name']}: ring {entry.get('ring')} not in {sorted(RINGS)}"
        assert entry.get("quadrant") in QUADRANTS, f"{entry['name']}: quadrant {entry.get('quadrant')} not in {sorted(QUADRANTS)}"
        assert entry.get("source"), f"{entry['name']}: no source"
        names.append(entry["name"].casefold())
    assert len(names) == len(set(names)), f"given twice: {sorted({n for n in names if names.count(n) > 1})}"


def test_cited_ids_exist(catalog):
    known = {entry["id"] for entry in catalog}
    # Another document can number its sections REF-012: a kind this repository holds nothing of yet is not looked for.
    kinds = {"decision", "standard"} | {entry["type"] for entry in catalog} & set(CITED)
    for path in artifacts() + ["README.md", "CONTRIBUTING.md", "GLOSSARY.md"] + ([RADAR] if (ROOT / RADAR).exists() else []):
        # a section of another document can be numbered like an artifact here, and so can another repository's file
        text = re.sub(r"((?:[A-Z]+-)+\d+)/(?=(?:[A-Z]+-)+\d+\b)", r"\1 ", read(path))
        text = re.sub(r"§\s*\S+|/[\w.-]+", "", text)
        lost = sorted({ref for kind in kinds for ref in CITED[kind].findall(text)} - known)
        assert not lost, f"{path} cites {lost}, which index.yaml does not hold"


def test_ledger_names_what_exists(catalog):
    entries = (yaml.safe_load(read("applied.yaml")) or {}).get("applied") or []
    known = {e["id"] for e in catalog} | {n for p in ROOT.rglob("*") if p.is_file() for n in (rel(p), p.stem)}
    for entry in entries:
        assert entry.get("outcome") in OUTCOMES, f"applied.yaml: {entry.get('source')}: outcome {entry.get('outcome')}"
        named = entry.get("chapters", []) + ([entry["adr"]] if "adr" in entry else [])
        lost = [n for n in named if n not in known]
        assert not lost, f"applied.yaml: {entry.get('source')} names {lost}, which is not there"
