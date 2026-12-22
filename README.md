# Problem-Solver

**A cross-disciplinary atlas of real-world problems humanity needs to understand and address.**

This repository catalogs problems—not solutions, coding exercises, or answer dumps. It spans science, engineering, infrastructure, health, society, economics, nature, governance, and human development.

> Every solved problem should help us discover the next unsolved problem.

## Start here

- [Global coverage map](catalog/COVERAGE.md) — browse the fields and the current problem inventory.
- [Structured problem catalog](problem_solver/data/problems.json) — machine-readable records for people, scripts, and AI models.
- [Problem relationships](problem_solver/data/relationships.json) — typed graph edges and cross-field clusters connecting related problems.
- [Catalog schema](docs/CATALOG_SCHEMA.md) — how to read and contribute records.
- [Relationship methodology](docs/PROBLEM_RELATIONSHIPS.md) — relationship integrity, evidence limitations, and risk methodology.
- [Sources and evidence policy](sources/README.md) — provenance and uncertainty rules.

## What every problem record contains

- A stable ID, field, and subfield.
- A plain-language problem statement.
- Why it matters and the main barriers.
- What may happen if it remains unresolved.
- A qualitative risk level and broad time horizon.
- Related problem IDs and source references.

**No solutions are stored.** The barriers field describes why a problem remains difficult; it is not a proposed answer. Related links identify shared causes, dependencies, or opportunities for joint investigation—not guaranteed solutions.

## Browse and query

Requires Python 3.11+.

```bash
python -m problem_solver list
python -m problem_solver search "groundwater"
python -m problem_solver search --field "Energy & Power"
python -m problem_solver show energy-01
python -m problem_solver connections energy-01
python -m problem_solver stats
python -m problem_solver validate
python -m unittest discover -s tests -v
```

Install the command with `python -m pip install -e .`, then use `problem-solver`.

## Important scope note

No finite catalog can honestly claim to contain *all* human problems. This release establishes a wide, curated baseline and a structure for continuously expanding it. Coverage gaps are documented rather than hidden. Problem status, risk, and time horizon are qualitative editorial assessments, not predictions or official rankings.

## Principles

1. Problems first; no solution content.
2. Broad coverage across disciplines and scales.
3. Plain language, stable identifiers, and structured metadata.
4. Traceable sources and explicit uncertainty.
5. Cross-field relationships without pretending correlation is causation.
6. Consequences of inaction are visible, including who or what bears the risk.
7. Community contributions should expand coverage without duplicating or exaggerating claims.
8. Relationship labels must be justified; unknown mechanisms remain unclassified rather than being presented as causal facts.
