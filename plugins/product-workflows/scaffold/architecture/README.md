# {{PROJECT}} architecture

The organisation-level architecture of {{PROJECT}}: the technology radar, standards, principles, patterns and architecture decision records (ADRs) that every requirement, specification and design has to respect.

## What lives where

A folder appears with its first file.

| Kind | Where | What it holds |
|---|---|---|
| Catalog | [`index.yaml`](index.yaml) | One entry per artifact: id, type, title, status, path, tags |
| Decisions | [`decisions/`](decisions/) | ADRs, one file each, from [`templates/ADR-template.md`](templates/ADR-template.md) |
| Standards | `standards/<area>/` | Rules every change has to meet, from [`templates/STD-template.md`](templates/STD-template.md) |
| Patterns | `patterns/` | Solutions already built and reviewed here, to reuse, from [`templates/PAT-template.md`](templates/PAT-template.md) |
| Principles | `principles/` | How to decide where no standard answers, from [`templates/PRI-template.md`](templates/PRI-template.md) |
| Reference architectures | `reference-architectures/` | How the parts of the system fit together |
| Radar | `radar/radar.yaml` | The technologies in use, chosen or turned down, each in one ring, in the shape of [`templates/radar.yaml`](templates/radar.yaml) |
| Glossary | [`GLOSSARY.md`](GLOSSARY.md) | The terms the artifacts use |
| Ledger | [`applied.yaml`](applied.yaml) | What each decision changed in the chapters, or why it needed none. Written by `/product-workflows:apply-decisions` |
| Tests | [`tests/`](tests/) | Checks that all of these agree with one another |

## How it is used

Set `ARCHITECTURE_REPO_PATH` to a clone of this repository. `/product-workflows:create-ard`, `/product-workflows:specify`, `/product-workflows:update-spec` and `/dev-workflows:design` then quote what bears on the work, and raise a challenge where it:

- contradicts an `accepted` ADR or an `active` standard;
- uses a technology the radar holds in `hold` or `retire`;
- proposes a technology the radar does not list.

They fetch this clone, say how many commits it is behind, and offer to pull it first where it is clean.

## Statuses

| Type | Statuses | What it does to a design |
|---|---|---|
| decision | `proposed`, `accepted`, `rejected`, `deprecated`, `superseded` | An `accepted` one is a rule. A `proposed` one is quoted and binds nobody. |
| standard | `draft`, `active`, `deprecated` | An `active` one is a rule. A `draft` is quoted and binds nobody. |
| principle, pattern, reference architecture | `draft`, `active`, `deprecated` | Quoted where it bears on the work |

The radar's rings are `adopt` (in use, the default choice), `trial` (use it on one feature and report), `assess` (look into it, do not ship it), `hold` (start nothing new with it) and `retire` (remove it).

## Ids

- ADRs: `ADR-NNNN`, numbered in order and never reused.
- Standards: `STD-<AREA>-NNN`, the area in capitals. Patterns: `PAT-NNN`. Principles: `PRI-NNN`. Reference architectures: `REF-NNN`.
- Radar entries: their name.
- Team decisions, cited from here: `<KEY>-AD<N>`, the decision `N` of the ARD whose key is `<KEY>`.

## Who changes what

| What changes | How |
|---|---|
| A team decision | In its ARD, with `/product-workflows:create-ard`, then `/product-workflows:harvest-decisions` |
| An ADR | `/product-workflows:promote-decisions` proposes one from the team decisions, or write it by hand from the template |
| Standards, patterns, principles, radar, glossary | `/product-workflows:apply-decisions` carries accepted decisions into them and records each in `applied.yaml`. `/product-workflows:init-architecture`, run here again, drafts standards from documents. Any other change is made by hand |

Every change is a pull request (a merge request on GitLab). [`CONTRIBUTING.md`](CONTRIBUTING.md) says who approves it and what it has to hold.

## Run the checks

```bash
uv run --no-project --no-build --quiet --with pytest --with pyyaml python -m pytest -q tests
```

Without `uv`, install `pytest` and `pyyaml` and run `python -m pytest -q tests`.
