"""Load and validate the typed problem relationship graph."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULT_RELATIONSHIPS = Path(__file__).resolve().parent / "data" / "relationships.json"
RELATIONSHIP_TYPES = {"shared-cause", "dependency", "enabler", "trade-off", "co-investigation"}
DIRECTIONS = {"directed", "undirected"}


def canonical_pair(first: str, second: str) -> tuple[str, str]:
    """Return an order-independent pair of problem IDs."""
    return (first, second) if first <= second else (second, first)


def load_relationships(path: Path | str = DEFAULT_RELATIONSHIPS) -> dict[str, Any]:
    try:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot load relationships at {path}: {exc}") from exc
    if (
        not isinstance(payload, dict)
        or isinstance(payload.get("schema_version"), bool)
        or payload.get("schema_version") != 2
    ):
        raise ValueError("Relationship graph must use schema_version 2.")
    edges = payload.get("edges")
    clusters = payload.get("clusters")
    if edges is None or clusters is None or not isinstance(edges, list) or not isinstance(clusters, list):
        raise ValueError("Relationship graph must contain 'edges' and 'clusters' arrays.")
    return payload


def validate_relationships(
    payload: dict[str, Any],
    known_ids: set[str],
    expected_pairs: set[tuple[str, str]] | None = None,
) -> list[str]:
    """Validate graph structure and, when supplied, parity with catalog cross-references."""
    if not isinstance(payload, dict):
        return ["relationship graph: payload must be an object."]
    errors: list[str] = []
    if isinstance(payload.get("schema_version"), bool) or payload.get("schema_version") != 2:
        errors.append("relationship graph: schema_version must be 2.")
    declared_types = payload.get("relationship_types")
    if not isinstance(declared_types, list) or not declared_types:
        errors.append("relationship graph: relationship_types must be a non-empty array.")
        declared_types = []
    elif any(not isinstance(item, str) or item not in RELATIONSHIP_TYPES for item in declared_types):
        errors.append("relationship graph: relationship_types contains an unsupported value.")
    elif len(declared_types) != len(set(declared_types)):
        errors.append("relationship graph: relationship_types contains duplicates.")

    edges = payload.get("edges")
    clusters = payload.get("clusters")
    if not isinstance(edges, list):
        errors.append("relationship graph: edges must be an array.")
        edges = []
    if not isinstance(clusters, list):
        errors.append("relationship graph: clusters must be an array.")
        clusters = []

    seen_edges: set[tuple[str, str, str]] = set()
    actual_pairs: set[tuple[str, str]] = set()
    for index, edge in enumerate(edges):
        label = f"edges[{index}]"
        if not isinstance(edge, dict):
            errors.append(f"{label}: must be an object.")
            continue
        source, target = edge.get("source"), edge.get("target")
        source_valid = isinstance(source, str) and source in known_ids
        target_valid = isinstance(target, str) and target in known_ids
        if not source_valid:
            errors.append(f"{label}: unknown source problem {source!r}.")
        if not target_valid:
            errors.append(f"{label}: unknown target problem {target!r}.")
        if isinstance(source, str) and isinstance(target, str):
            if source == target:
                errors.append(f"{label}: self-relationships are not allowed.")
            elif source_valid and target_valid:
                actual_pairs.add(canonical_pair(source, target))
        kind = edge.get("relationship_type")
        if not isinstance(kind, str) or kind not in RELATIONSHIP_TYPES:
            errors.append(f"{label}: invalid relationship_type {kind!r}.")
        elif kind not in declared_types:
            errors.append(f"{label}: relationship_type {kind!r} is not declared.")
        direction = edge.get("direction")
        if not isinstance(direction, str) or direction not in DIRECTIONS:
            errors.append(f"{label}: direction must be directed or undirected.")
        rationale = edge.get("rationale")
        if not isinstance(rationale, str) or not rationale.strip():
            errors.append(f"{label}: rationale is required.")
        if isinstance(source, str) and isinstance(target, str):
            first, second = canonical_pair(source, target)
            pair = (first, second, str(kind))
            if pair in seen_edges:
                errors.append(f"{label}: duplicate relationship edge.")
            seen_edges.add(pair)

    if expected_pairs is not None:
        missing = expected_pairs - actual_pairs
        extra = actual_pairs - expected_pairs
        if missing:
            errors.append(
                "relationship graph: missing catalog cross-reference edges: "
                + ", ".join(f"{a} <-> {b}" for a, b in sorted(missing)[:10])
                + (" ..." if len(missing) > 10 else "")
            )
        if extra:
            errors.append(
                "relationship graph: edges without catalog cross-references: "
                + ", ".join(f"{a} <-> {b}" for a, b in sorted(extra)[:10])
                + (" ..." if len(extra) > 10 else "")
            )

    seen_clusters: set[str] = set()
    for index, cluster in enumerate(clusters):
        label = f"clusters[{index}]"
        if not isinstance(cluster, dict):
            errors.append(f"{label}: must be an object.")
            continue
        cluster_id = cluster.get("id")
        if not isinstance(cluster_id, str) or not cluster_id.strip():
            errors.append(f"{label}: id is required.")
        elif cluster_id in seen_clusters:
            errors.append(f"{label}: duplicate cluster id {cluster_id!r}.")
        else:
            seen_clusters.add(cluster_id)
        title = cluster.get("title")
        if not isinstance(title, str) or not title.strip():
            errors.append(f"{label}: title is required.")
        ids = cluster.get("problem_ids")
        if not isinstance(ids, list) or len(ids) < 2:
            errors.append(f"{label}: problem_ids must contain at least two problem IDs.")
            continue
        str_ids = [item for item in ids if isinstance(item, str)]
        if len(str_ids) != len(set(str_ids)):
            errors.append(f"{label}: duplicate problem IDs are not allowed.")
        for problem_id in ids:
            if not isinstance(problem_id, str) or problem_id not in known_ids:
                errors.append(f"{label}: unknown problem id {problem_id!r}.")
    return errors
