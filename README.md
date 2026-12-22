# Problem-Solver

A searchable, structured index for **DSA, algorithms, mathematical reasoning, problem-solving patterns, and competitive programming**.

Problem-Solver helps you answer three questions quickly:

1. What should I solve next?
2. Which concept or pattern does the problem train?
3. Where did the problem originate?

It is a catalog and learning-workflow tool, not another collection of copied problem statements. Source links point to original platforms; this repository stores metadata and short learning notes.

## Quick start

Requires Python 3.11+. The MVP uses only the Python standard library.

```bash
python -m problem_solver list
python -m problem_solver search "binary search"
python -m problem_solver show two-sum
python -m problem_solver stats
python -m problem_solver validate
python -m unittest discover -s tests -v
```

Windows PowerShell:

```powershell
py -3.11 -m problem_solver list
py -3.11 -m problem_solver search graph
py -3.11 -m problem_solver show two-sum
py -3.11 -m problem_solver validate
```

Install the CLI locally with `python -m pip install -e .`, then use `problem-solver list`.

## Catalog snapshot

The starter catalog contains six curated entries. It is intentionally not presented as a comprehensive problem bank.

| Track | Examples |
|---|---|
| Arrays & hashing | Two Sum, Product of Array Except Self |
| Binary search | Search in Rotated Sorted Array |
| Graphs | Number of Islands |
| Dynamic programming | Climbing Stairs |
| Mathematics | Sieve of Eratosthenes |

## Add a problem

Add an entry to `problem_solver/data/problems.json`. Required fields:

- `id`: stable lowercase kebab-case identifier
- `title`
- `topic`
- `difficulty`: `easy`, `medium`, or `hard`
- `source`
- `url`: canonical HTTPS source URL
- `tags`: one or more searchable concepts

See [catalog schema](docs/CATALOG_SCHEMA.md) and [contribution guide](CONTRIBUTING.md).

## Design principles

- **Source-first:** link to original problem platforms; do not copy proprietary statements.
- **Metadata over duplication:** keep the catalog compact and maintainable.
- **Honest coverage:** distinguish indexed problems from implemented solutions.
- **Stable identifiers:** problem IDs should not change when titles or tags improve.
- **Small dependencies:** standard library only for the catalog MVP.

## Project status

The catalog, CLI, validation, tests and CI form the initial working product. It does not yet submit solutions to judges, scrape external platforms, or track completion across users.

See [ROADMAP.md](ROADMAP.md) for staged development.
