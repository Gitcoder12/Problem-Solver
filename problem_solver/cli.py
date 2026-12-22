"""Command-line interface for the problem catalog."""

from __future__ import annotations

import argparse
import sys

from .catalog import catalog_stats, load_catalog, search_catalog, validate_catalog


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="problem-solver", description="Search and inspect the problem catalog.")
    parser.add_argument("--catalog", help="Path to a catalog JSON file (defaults to the repository catalog).")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="List all indexed problems.")
    search = commands.add_parser("search", help="Search titles, topics, tags, sources and summaries.")
    search.add_argument("query", nargs="?", default="")
    search.add_argument("--topic")
    search.add_argument("--difficulty", choices=("easy", "medium", "hard"))
    search.add_argument("--tag")
    show = commands.add_parser("show", help="Show one problem by ID.")
    show.add_argument("problem_id")
    commands.add_parser("stats", help="Show catalog counts.")
    commands.add_parser("validate", help="Validate IDs, metadata and source URLs.")
    return parser


def _print_problem(problem) -> None:
    print(f"{problem.id} | {problem.title} | {problem.difficulty} | {problem.topic}")
    print(f"  Source: {problem.source} — {problem.url}")
    if problem.tags:
        print(f"  Tags: {', '.join(problem.tags)}")
    if problem.summary:
        print(f"  Note: {problem.summary}")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        problems = load_catalog(args.catalog) if args.catalog else load_catalog()
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.command == "list":
        for problem in search_catalog(problems):
            _print_problem(problem)
        print(f"\n{len(problems)} indexed problem(s)")
        return 0

    if args.command == "search":
        matches = search_catalog(
            problems, args.query, topic=args.topic, difficulty=args.difficulty, tag=args.tag
        )
        for problem in matches:
            _print_problem(problem)
        print(f"\n{len(matches)} match(es)")
        return 0

    if args.command == "show":
        match = next((p for p in problems if p.id == args.problem_id), None)
        if match is None:
            print(f"Problem not found: {args.problem_id}", file=sys.stderr)
            return 1
        _print_problem(match)
        return 0

    if args.command == "stats":
        stats = catalog_stats(problems)
        print(f"Total: {stats['total']}")
        for group in ("topics", "difficulties", "sources"):
            print(f"{group.title()}:")
            for name, count in stats[group].items():
                print(f"  {name}: {count}")
        return 0

    if args.command == "validate":
        errors = validate_catalog(problems)
        if errors:
            print("\n".join(f"- {error}" for error in errors), file=sys.stderr)
            return 1
        print(f"Catalog valid: {len(problems)} problem(s).")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
