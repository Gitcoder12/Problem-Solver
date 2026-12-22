"""Load and validate the typed problem relationship graph."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DEFAULT_RELATIONSHIPS = Path(__file__).resolve().parent / "data" / "relationships.json"
RELATIONSHIP_TYPES = {"shared-cause", "dependency", "enabler", "trade-off", "co-investigation"}


def load_relationships(path: Path | str = DEFAULT_RELATIONSHIPS) -> dict[str, Any]:
    try:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot load relationships at {path}: {exc}") from exc
    if not isinstance(payload, dict) or payload.get("schema_version") != 2:
        raise ValueError("Relationship graph must use schema_version 2.")
    if not isinstance(payload.get("edges"), list) or not isinstance(payload.get("clusters"), list):
        raise ValueError("Relationship graph must contain 'edges' and 'clusters' arrays.")
    return payload


def validate_relationships(payload: dict[str, Any], known_ids: set[str]) -> list[str]:
    errors: list[str] = []
    if payload.get("schema_version") != 2:
        errors.append("relationship graph: schema_version must be 2.")
    edges = payload.get("edges")
    clusters = payload.get("clusters")
    if not isinstance(edges, list):
        errors.append("relationship graph: edges must be an array.")
        edges = []
    if not isinstance(clusters, list):
        errors.append("relationship graph: clusters must be an array.")
        clusters = []

    seen_edges: set[tuple[str, str, str]] = set()
    for index, edge in enumerate(edges):
        label = f"edges[{index}]"
        if not isinstance(edge, dict):
            errors.append(f"{label}: must be an object.")
            continue
        source, target = edge.get("source"), edge.get("target")
        if not isinstance(source, str) or source not in known_ids:
            errors.append(f"{label}: unknown source problem {source!r}.")
        if not isinstance(target, str) or target not in known_ids:
            errors.append(f"{label}: unknown target problem {target!r}.")
        if source == target:
            errors.append(f"{label}: self-relationships are not allowed.")
        kind = edge.get("relationship_type")
        if not isinstance(kind, str) or kind not in RELATIONSHIP_TYPES:
            errors.append(f"{label}: invalid relationship_type {kind!r}.")
        if edge.get("direction") not in {"directed", "undirected"}:
            errors.append(f"{label}: direction must be directed or undirected.")
        if not isinstance(edge.get("rationale"), str) or not edge["rationale"].strip():
            errors.append(f"{label}: rationale is required.")
        if isinstance(source, str) and isinstance(target, str):
            pair = tuple(sorted((source, target))) + (str(kind),)
            if pair in seen_edges:
                errors.append(f"{label}: duplicate relationship edge.")
            seen_edges.add(pair)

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
        if not isinstance(cluster.get("title"), str) or not cluster["title"].strip():
            errors.append(f"{label}: title is required.")
        ids = cluster.get("problem_ids")
        if not isinstance(ids, list) or not ids:
            errors.append(f"{label}: problem_ids must be a non-empty array.")
            continue
        for problem_id in ids:
            if not isinstance(problem_id, str) or problem_id not in known_ids:
                errors.append(f"{label}: unknown problem id {problem_id!r}.")
    return errors
