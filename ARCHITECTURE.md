# Architecture

```text
problem_solver/data/problems.json  <- canonical structured inventory
          |                         fields + problem records
          v
problem_solver.catalog             <- load / validate / search / stats
          |
          v
problem_solver.cli                 <- terminal browsing

catalog/relationships.json         <- cross-field co-investigation clusters
catalog/COVERAGE.md                <- human-readable field inventory
sources/README.md                  <- source and evidence policy
```

The JSON inventory is the source of truth. Markdown files provide readable navigation and methodology. The CLI does not generate solutions or scrape external platforms. Relationship clusters are editorial discovery aids, not causal models.
