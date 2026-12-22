# Architecture

## Current MVP

```text
problem_solver/data/problems.json
       |
       v
problem_solver.catalog
  | load / validate
  | search / filter
  | aggregate stats
       |
       v
problem_solver.cli
       |
       v
Terminal output
```

- The JSON file is the canonical catalog.
- The catalog module owns parsing, validation and pure query operations.
- The CLI is a thin interface over those operations.
- Tests use Python's standard library and temporary files.
- CI validates the catalog and tests supported Python versions.

## Boundaries

The MVP does not scrape platforms, submit code, execute untrusted solutions, authenticate users, or synchronize completion status. Those features require separate threat models and product decisions.
