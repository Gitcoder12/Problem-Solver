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

The current 185 edges are conservatively normalized from the catalog's pre-existing `related_ids` cross-references and are labelled **co-investigation**. Their specific mechanisms have not yet been classified. This avoids inventing causal claims. Future edits may use a more specific type only when the rationale explains the connection and the evidence supports it.

### Direction and evidence

- Use `undirected` when the connection is mutual or its direction is not established.
- Use `directed` only when the source-to-target relationship has a defensible direction.
- Every edge needs a plain-language rationale.
- A relationship is a curated model of a possible connection, not proof of causation.
- Do not create edges solely because two problems share a broad topic.

## Risk if unresolved

Each record includes `if_unresolved` to make the cost of inaction visible. Write consequences in conditional, evidence-aware language. Distinguish direct impacts from cascading or long-term effects. Include affected people, ecosystems, infrastructure, or knowledge where relevant.

The `risk_level` labels are qualitative editorial triage—not probabilities, official risk ratings, or a ranking of human suffering. Consider severity, scale, exposure, reversibility, and time sensitivity. The `horizon` field is a broad planning category, not a forecast date.

## Avoid false certainty

- A problem can be active even when some aspects are understood or partially mitigated.
- Do not call a problem impossible, unsolved by everyone, or universally urgent without evidence.
- A catalog entry is not a complete scientific review.
- Update records when better sources, regional context, or changed conditions become available.
