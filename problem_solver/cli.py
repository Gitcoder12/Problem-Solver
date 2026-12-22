"""Command-line browser for the global problem atlas."""
from __future__ import annotations

import argparse
import sys

from .catalog import catalog_stats, load_catalog, search_catalog, validate_catalog
from .relationships import load_relationships, validate_relationships


def build_parser():
    parser = argparse.ArgumentParser(
        prog="problem-solver",
        description="Browse the global problem atlas; no solutions are included.",
    )
    parser.add_argument("--catalog", help="Path to a schema-v2 problem catalog JSON file.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="List all indexed problems.")
    search = sub.add_parser("search", help="Search problems by words and filters.")
    search.add_argument("query", nargs="?", default="")
    search.add_argument("--field")
    search.add_argument("--risk", choices=("critical", "high", "medium", "low"))
    search.add_argument("--tag")
    show = sub.add_parser("show", help="Show a problem and its context.")
    show.add_argument("problem_id")
    connections = sub.add_parser("connections", help="Show mapped relationships for a problem.")
    connections.add_argument("problem_id")
    sub.add_parser("stats", help="Show counts by field, risk, and horizon.")
    sub.add_parser("validate", help="Validate records and the relationship graph.")
    return parser


def print_problem(problem, full=False):
    print(f"{problem.id} | {problem.title} | {problem.risk_level.upper()} | {problem.field} / {problem.subfield}")
    print(f"  Problem: {problem.problem}")
    if full:
        print(
            f"  Why it matters: {problem.why_it_matters}\n"
            f"  Barriers: {problem.barriers}\n"
            f"  If unresolved: {problem.if_unresolved}"
        )
        print(f"  Horizon: {problem.horizon}; status: {problem.status}")
        print(f"  Related IDs: {', '.join(problem.related_ids) or 'not mapped'}")
        print(f"  Sources: {', '.join(problem.source_refs)}")


def main(argv=None):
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
        problem = next((item for item in problems if item.id == args.problem_id), None)
        if problem is None:
            print(f"Problem not found: {args.problem_id}", file=sys.stderr)
            return 1
        print_problem(problem, full=True)
        return 0

    if args.command == "connections":
        problem = next((item for item in problems if item.id == args.problem_id), None)
        if problem is None:
            print(f"Problem not found: {args.problem_id}", file=sys.stderr)
            return 1
        try:
            graph = load_relationships()
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        matches = [
            edge for edge in graph["edges"]
            if args.problem_id in {edge.get("source"), edge.get("target")}
        ]
        print(f"{problem.id} | {problem.title}")
        if not matches:
            print("No mapped connections yet.")
        for edge in matches:
            other_id = edge["target"] if edge["source"] == args.problem_id else edge["source"]
            other = next((item for item in problems if item.id == other_id), None)
            title = other.title if other else other_id
            print(f"- {edge['relationship_type']} [{edge['direction']}]: {other_id} — {title}")
            print(f"  {edge['rationale']}")
        clusters = [
            cluster for cluster in graph["clusters"]
            if args.problem_id in cluster.get("problem_ids", [])
        ]
        if clusters:
            print("Clusters:")
            for cluster in clusters:
                print(f"- {cluster['title']} ({cluster['id']})")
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
        try:
            graph = load_relationships()
            expected_pairs = {
                tuple(sorted((problem.id, related_id)))
                for problem in problems
                for related_id in problem.related_ids
            }
            errors.extend(
                validate_relationships(
                    graph,
                    {problem.id for problem in problems},
                    expected_pairs=expected_pairs,
                )
            )
        except ValueError as exc:
            errors.append(str(exc))
        if errors:
            print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
            return 1
        print(
            f"Catalog valid: {len(problems)} problems, "
            f"{len(graph['edges'])} relationship edges, "
            f"{len(graph['clusters'])} clusters; catalog and graph references agree."
        )
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
