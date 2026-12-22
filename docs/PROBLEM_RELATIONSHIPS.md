# Problem relationships and risk methodology

Problem-Solver maps the problem space; it does not prescribe answers.

## Relationship graph

`problem_solver/data/relationships.json` is the canonical graph. It contains two complementary structures:

- **Edges** connect pairs of problem records and carry a relationship type, direction, and rationale.
- **Clusters** group several records that share a broad investigation area. Cluster membership is not a claim that every member has a direct edge to every other member.

### Relationship types

- **Shared cause:** multiple problems arise partly from the same underlying condition.
- **Dependency:** progress on one problem may be necessary for progress on another. Use directed edges when the dependency has a clear direction.
- **Enabler:** a change in one problem's status may expand or constrain the options available for another.
- **Trade-off:** addressing one problem may worsen another if impacts are not managed.
- **Co-investigation:** problems share context, data, stakeholders, infrastructure, or research methods and may be studied together. This does not assert causation.

The current graph contains 185 **co-investigation** edges conservatively normalized from the catalog's pre-existing `related_ids` cross-references. Their specific mechanisms have not yet been individually classified. This avoids inventing causal claims. A future edge may use a more specific type only when its rationale and evidence justify that classification.

### Integrity rules

- Every edge endpoint must resolve to a catalog problem.
- Every catalog `related_ids` cross-reference must have exactly one matching undirected graph edge, and every graph edge must be represented by a catalog cross-reference.
- Self-links, duplicate edges, duplicate cluster members, and unknown cluster members are invalid.
- Every edge needs a non-empty plain-language rationale.
- The graph's declared relationship types must match supported types.
- Run `problem-solver validate` or `python -m unittest discover -s tests -v` after editing either file.

### Direction and evidence

- Use `undirected` when the connection is mutual or its direction is not established.
- Use `directed` only when the source-to-target relationship has a defensible direction.
- A relationship is a curated model of a possible connection, not proof of causation.
- Do not create edges solely because two problems share a broad topic.

## Research gaps and source quality

The current catalog's `source_refs` identify relevant source organizations, not article-level citations for every statement. They are discovery pointers, not proof that an organization endorses the record wording or its qualitative risk assessment. Do not assign evidence grades or claim a research gap is established until a specific source, publication date, geographic scope, and claim are recorded.

A research gap should describe a clearly bounded uncertainty in the available evidence—not simply restate a barrier or ask a generic question. Keep proposed answers, implementation plans, and recommendations out of public records. When direct evidence is added, record the source URL and publication date alongside the specific claim it supports, and preserve disagreement or uncertainty.

## Risk if unresolved

Each record includes `if_unresolved` to make the cost of inaction visible. Write consequences in conditional, evidence-aware language. Distinguish direct impacts from cascading or long-term effects. Include affected people, ecosystems, infrastructure, or knowledge where relevant.

The `risk_level` labels are qualitative editorial triage—not probabilities, official risk ratings, or a ranking of human suffering. Consider severity, scale, exposure, reversibility, and time sensitivity. The `horizon` field is a broad planning category, not a forecast date.

## Avoid false certainty

- A problem can be active even when some aspects are understood or partially mitigated.
- Do not call a problem impossible, unsolved by everyone, or universally urgent without evidence.
- A catalog entry is not a complete scientific review.
- Update records when better sources, regional context, or changed conditions become available.
