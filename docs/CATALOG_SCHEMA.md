# Problem catalog schema (version 2)

The canonical inventory is `problem_solver/data/problems.json`. It contains a `fields` directory and a `problems` array.

Each problem record has:

| Field | Meaning |
|---|---|
| `id` | Stable unique kebab-case identifier |
| `title` | Short problem name |
| `field`, `subfield` | Primary discipline and narrower area |
| `problem` | Neutral, plain-language statement of the challenge |
| `why_it_matters` | Stakes and affected systems or people |
| `barriers` | Known constraints that make progress difficult; not proposed solutions |
| `if_unresolved` | Plausible consequences of continued inaction |
| `risk_level` | Qualitative editorial label: critical, high, medium, or low |
| `horizon` | Broad planning horizon: near, medium, or long |
| `status` | Editorial catalog status, not a claim of solved/unsolved consensus |
| `tags` | Searchable concepts |
| `related_ids` | Other records with meaningful connections |
| `source_refs` | Source organizations listed in `sources/README.md` |

## Rules

- Do not put solutions, code, answer outlines, or implementation recipes in records.
- Do not copy proprietary problem statements; write original neutral summaries and link to authoritative sources.
- Separate observed facts from plausible consequences and editorial judgments.
- Risk and horizon labels are qualitative, not calibrated forecasts or official ratings.
- A relationship is not automatically a dependency. Explain the connection type in relationship documentation.
- Keep IDs stable. Avoid duplicate records; use related links for overlapping problems.
- Add regional context when a problem is not universal; do not erase differences between communities.
