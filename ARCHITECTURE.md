# Architecture

```text
problem_solver/data/problems.json       <- canonical structured inventory
problem_solver/data/relationships.json  <- typed relationship edges & clusters
          |
          v
problem_solver.catalog                  <- load / validate / search / stats
problem_solver.relationships            <- load / validate graph & parity
          |
          v
problem_solver.cli                      <- terminal browsing & validation

catalog/COVERAGE.md                     <- human-readable field inventory
docs/CATALOG_SCHEMA.md                  <- schema v2 specification
docs/PROBLEM_RELATIONSHIPS.md           <- relationship & risk methodology
sources/README.md                       <- source and evidence policy
```

The JSON files under `problem_solver/data/` are the source of truth. Markdown files provide readable navigation and methodology. The CLI does not generate solutions or scrape external platforms. Relationship clusters and co-investigation edges are editorial discovery aids, not causal models.
