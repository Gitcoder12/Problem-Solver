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

## The relationship graph

The atlas is not just a list. Problems overlap across disciplines: a challenge in one field can share context with challenges in several others. The graph below gives a readable, high-level view of the **16 cross-field investigation clusters** and the problem records they share.

```mermaid
flowchart LR
  C01["01 · Sustaining human presence beyond Earth"]
  C02["02 · Energy transition and industrial capacity"]
  C03["03 · Accessible and resilient urban mobility"]
  C04["04 · Water, food, and climate resilience"]
  C05["05 · Food-system sustainability"]
  C06["06 · Global health security"]
  C07["07 · Trustworthy digital society"]
  C08["08 · Responsible materials and manufacturing"]
  C09["09 · Climate adaptation and ecosystem stability"]
  C10["10 · Inclusive economic opportunity"]
  C11["11 · Low-impact transport systems"]
  C12["12 · Fundamental questions about the universe and life"]
  C13["13 · Governance of shared risks"]
  C14["14 · Learning and human capability"]
  C15["15 · Disaster-resilient communities"]
  C16["16 · Ocean and freshwater health"]
  C02 ---|3 shared records| C08
  C02 ---|1 shared record| C09
  C02 ---|2 shared records| C11
  C03 ---|1 shared record| C04
  C03 ---|1 shared record| C09
  C04 ---|2 shared records| C05
  C04 ---|1 shared record| C09
  C05 ---|1 shared record| C09
  C05 ---|1 shared record| C16
  C06 ---|1 shared record| C13
  C06 ---|1 shared record| C15
  C07 ---|3 shared records| C13
  C08 ---|1 shared record| C09
  C08 ---|1 shared record| C11
  C09 ---|1 shared record| C11
  C09 ---|1 shared record| C15
  C09 ---|1 shared record| C16
  C10 ---|2 shared records| C14
```

*An edge means the two clusters share one or more catalog records. It is a navigation aid—not proof of causation, dependency, or a proposed solution. The underlying dataset currently contains **185 undirected co-investigation links**.*

For the complete machine-readable graph, see [relationships.json](problem_solver/data/relationships.json). To inspect the records connected to a specific problem, run `python -m problem_solver connections <problem-id>`.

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

## Science magazines & research journals

This is a cross-disciplinary problem atlas, so no single journal list can represent every field. Use the subject-specific sources attached to each problem record and preserve their provenance.

**Cross-disciplinary science magazines**
- [Quanta Magazine](https://www.quantamagazine.org/) — mathematics, physics, computer science and life sciences.
- [New Scientist](https://www.newscientist.com/) — science and technology reporting.
- [Scientific American](https://www.scientificamerican.com/) — science, engineering and society.

**Broad peer-reviewed research**
- [Nature](https://www.nature.com/) — multidisciplinary research.
- [Science](https://www.science.org/) — multidisciplinary research.
- [Proceedings of the National Academy of Sciences (PNAS)](https://www.pnas.org/) — multidisciplinary research.

**Evidence rule:** select field-specific journals for each problem. Store the exact source, publication type, DOI/URL, date, method and limitations; never treat a magazine article as a peer-reviewed paper.
