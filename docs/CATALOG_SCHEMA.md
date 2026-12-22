# Catalog schema

The source of truth is `problem_solver/data/problems.json`.

The root object contains:
- `schema_version`: integer identifying the catalog format.
- `problems`: array of problem metadata records.

Each record requires:

| Field | Type | Rule |
|---|---|---|
| id | string | Unique lowercase kebab-case stable ID |
| title | string | Non-empty display title |
| topic | string | Primary learning area |
| difficulty | string | `easy`, `medium`, or `hard` |
| source | string | Original platform or reference |
| url | string | Absolute HTTPS URL |
| tags | string[] | At least one non-empty concept tag |
| summary | string | Optional short learning note |

Do not store copied proprietary problem statements, solutions, user credentials, or personal progress in the shared catalog.

IDs are permanent references. If a title changes, keep the ID stable. Prefer one primary topic and multiple precise tags over duplicate catalog entries.
