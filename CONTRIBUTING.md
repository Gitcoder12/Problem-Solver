# Contributing

## Add or improve a problem record

1. Confirm the problem is not already listed in `problem_solver/data/problems.json` or `catalog/COVERAGE.md`.
2. Add or update the record in `problem_solver/data/problems.json` following `docs/CATALOG_SCHEMA.md`.
3. Use a stable lowercase kebab-case `id`, one primary `field` and `subfield`, and meaningful `tags`.
4. Cite relevant institutional or primary sources in `source_refs` per `sources/README.md`.
5. Keep summaries original, neutral, and plain-language; do not include solutions or copy proprietary problem statements.
6. If you add or change `related_ids`, add the matching edge(s) in `problem_solver/data/relationships.json` following `docs/PROBLEM_RELATIONSHIPS.md`.
7. Validate and run tests before opening a pull request:

```bash
python -m problem_solver validate
python -m unittest discover -s tests -v
```

## Quality bar

- No duplicate IDs or self-links.
- No solutions, code recipes, or answer outlines.
- No invented citations, statistics, or causal claims.
- No copied proprietary statements.
- Qualitative `risk_level` (`critical`, `high`, `medium`, `low`) and `horizon` (`near`, `medium`, `long`) labels must follow `docs/PROBLEM_RELATIONSHIPS.md`.
- Keep changes focused and explain catalog or relationship additions in the pull request.
