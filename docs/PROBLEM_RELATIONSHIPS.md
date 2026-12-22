# Problem relationships and risk methodology

Problem-Solver maps the problem space; it does not prescribe answers.

## Relationship types

- **Shared cause:** multiple problems arise partly from the same underlying condition.
- **Dependency:** progress on one problem may be necessary for progress on another.
- **Enabler:** addressing one challenge may expand the options available for another.
- **Trade-off:** attempts to address one problem may worsen another if impacts are not managed.
- **Co-investigation:** problems share data, infrastructure, stakeholders, or research methods and may be studied together.

The current JSON groups are curated **co-investigation clusters**. They are discovery aids, not causal proof. Record-level `related_ids` identify useful connections; contributors should explain the connection when adding or changing a link.

## Risk if unresolved

Each record includes `if_unresolved` to make the cost of inaction visible. Write consequences in conditional, evidence-aware language. Distinguish direct impacts from cascading or long-term effects. Include affected people, ecosystems, infrastructure, or knowledge where relevant.

The `risk_level` labels are qualitative editorial triage—not probabilities, official risk ratings, or a ranking of human suffering. Consider severity, scale, exposure, reversibility, and time sensitivity. The `horizon` field is a broad planning category, not a forecast date.

## Avoid false certainty

- A problem can be active even when some aspects are understood or partially mitigated.
- Do not call a problem impossible, unsolved by everyone, or universally urgent without evidence.
- A catalog entry is not a complete scientific review.
- Update records when better sources, regional context, or changed conditions become available.
