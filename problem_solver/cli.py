"""Command-line browser for the global problem atlas."""
from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from . import __version__
from .catalog import (
    Problem,
    catalog_stats,
    load_catalog,
    search_catalog,
    validate_catalog,
)
from .relationships import (
    DEFAULT_RELATIONSHIPS,
    canonical_pair,
    load_relationships,
    validate_relationships,
)

_HELP_EPILOG = """examples:
  problem-solver list
  problem-solver search "groundwater" --risk high
  problem-solver show energy-01
  problem-solver connections energy-01
  problem-solver stats
  problem-solver validate"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="problem-solver",
        description="Browse the global problem atlas; no solutions are included.",
        epilog=_HELP_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--catalog", help="Path to a schema-v2 problem catalog JSON file.")
    parser.add_argument("--relationships", help="Path to a schema-v2 relationship graph JSON file.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="List all indexed problems.")
    search = sub.add_parser("search", help="Search problems by words and filters.")
    search.add_argument("query", nargs="?", default="", help="Space-separated search terms.")
    search.add_argument("--field", help="Filter by field name (case-insensitive substring).")
    search.add_argument(
        "--risk",
        type=str.lower,
        choices=("critical", "high", "medium", "low"),
        help="Filter by qualitative risk level (critical, high, medium, low).",
    )
    search.add_argument("--tag", help="Filter by exact tag (case-insensitive).")
    show = sub.add_parser("show", help="Show a problem and its context.")
    show.add_argument("problem_id", help="Problem ID (e.g., energy-01).")
    connections = sub.add_parser("connections", help="Show mapped relationships for a problem.")
    connections.add_argument("problem_id", help="Problem ID (e.g., energy-01).")
    sub.add_parser("stats", help="Show counts by field, risk, and horizon.")
    sub.add_parser("validate", help="Validate records and the relationship graph.")
    return parser


def _resolve_relationships_path(
    catalog_arg: str | None,
    relationships_arg: str | None,
) -> Path | None:
    if relationships_arg:
        return Path(relationships_arg)
    if not catalog_arg:
        return DEFAULT_RELATIONSHIPS
    sibling = Path(catalog_arg).resolve().parent / "relationships.json"
    return sibling if sibling.is_file() else None


def print_problem(problem: Problem, full: bool = False) -> None:
    print(f"{problem.id} | {problem.title} | {problem.risk_level.upper()} | {problem.field} / {problem.subfield}")
    print(f"  Problem: {problem.problem}")
    if full:
        print(
            f"  Why it matters: {problem.why_it_matters}\n"
            f"  Barriers: {problem.barriers}\n"
            f"  If unresolved: {problem.if_unresolved}"
        )
        print(f"  Horizon: {problem.horizon}; status: {problem.status}")
        print(f"  Tags: {', '.join(problem.tags)}")
        print(f"  Related IDs: {', '.join(problem.related_ids) or 'not mapped'}")
        print(f"  Sources: {', '.join(problem.source_refs)}")


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        problems = load_catalog(args.catalog) if args.catalog else load_catalog()
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.command == "list":
        for problem in search_catalog(problems):
            print_problem(problem)
        print(f"\n{len(problems)} problems across {len({p.field for p in problems})} fields")
        return 0

    if args.command == "search":
        matches = search_catalog(problems, args.query, field=args.field, risk=args.risk, tag=args.tag)
        for problem in matches:
            print_problem(problem)
        print(f"\n{len(matches)} match(es)")
        return 0

    if args.command == "show":
        matched = next((item for item in problems if item.id == args.problem_id), None)
        if matched is None:
            print(
                f"Problem not found: {args.problem_id}\n"
                "Try 'problem-solver list' or 'problem-solver search <term>' to find valid IDs.",
                file=sys.stderr,
            )
            return 1
        print_problem(matched, full=True)
        return 0

    if args.command == "connections":
        matched = next((item for item in problems if item.id == args.problem_id), None)
        if matched is None:
            print(
                f"Problem not found: {args.problem_id}\n"
                "Try 'problem-solver list' or 'problem-solver search <term>' to find valid IDs.",
                file=sys.stderr,
            )
            return 1
        relationships_path = _resolve_relationships_path(args.catalog, args.relationships)
        if relationships_path is None:
            print(
                "error: No sibling relationships.json found for custom catalog; pass --relationships <path>.",
                file=sys.stderr,
            )
            return 2
        try:
            graph = load_relationships(relationships_path)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        by_id = {item.id: item for item in problems}
        edge_matches = [
            edge
            for edge in graph["edges"]
            if isinstance(edge, dict)
            and (edge.get("source") == args.problem_id or edge.get("target") == args.problem_id)
        ]
        print(f"{matched.id} | {matched.title}")
        if not edge_matches:
            print("No mapped connections yet.")
        for edge in edge_matches:
            source = edge.get("source")
            target = edge.get("target")
            other_id = target if source == args.problem_id else source
            other_label = other_id if isinstance(other_id, str) else str(other_id)
            other = by_id.get(other_label)
            title = other.title if other else other_label
            direction = edge.get("direction", "undirected")
            if direction == "directed":
                arrow = "->" if source == args.problem_id else "<-"
            else:
                arrow = "<->"
            rel_type = edge.get("relationship_type", "unknown")
            rationale = edge.get("rationale", "(no rationale provided)")
            print(f"- {rel_type} [{direction}]: {arrow} {other_label} — {title}")
            print(f"  {rationale}")
        clusters = [
            cluster
            for cluster in graph["clusters"]
            if isinstance(cluster, dict)
            and isinstance(cluster.get("problem_ids"), list)
            and args.problem_id in cluster["problem_ids"]
        ]
        if clusters:
            print("Clusters:")
            for cluster in clusters:
                cluster_title = cluster.get("title", "Untitled cluster")
                cluster_id = cluster.get("id", "unknown")
                print(f"- {cluster_title} ({cluster_id})")
        return 0

    if args.command == "stats":
        stats = catalog_stats(problems)
        print(f"Total: {stats['total']}")
        for group in ("fields", "risk_levels", "horizons"):
            print(group.replace("_", " ").title() + ":")
            for name, count in stats[group].items():
                print(f"  {name}: {count}")
        return 0

    if args.command == "validate":
        errors = validate_catalog(problems)
        relationships_path = _resolve_relationships_path(args.catalog, args.relationships)
        if relationships_path is None:
            if errors:
                print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
                return 1
            print(
                f"Catalog valid: {len(problems)} problems "
                "(relationship graph skipped; pass --relationships to validate a graph)."
            )
            return 0
        validated_graph = None
        try:
            validated_graph = load_relationships(relationships_path)
            expected_pairs = {
                canonical_pair(item.id, related_id)
                for item in problems
                for related_id in item.related_ids
                if isinstance(item.id, str) and isinstance(related_id, str)
            }
            errors.extend(
                validate_relationships(
                    validated_graph,
                    {item.id for item in problems if isinstance(item.id, str)},
                    expected_pairs=expected_pairs,
                )
            )
        except ValueError as exc:
            errors.append(str(exc))
        if errors:
            print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
            return 1
        assert validated_graph is not None
        print(
            f"Catalog valid: {len(problems)} problems, "
            f"{len(validated_graph['edges'])} relationship edges, "
            f"{len(validated_graph['clusters'])} clusters; catalog and graph references agree."
        )
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
