"""Catalog loading, querying, and validation."""

from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

DEFAULT_CATALOG = Path(__file__).resolve().parent.parent / "data" / "problems.json"
DIFFICULTIES = {"easy", "medium", "hard"}
REQUIRED_FIELDS = {"id", "title", "topic", "difficulty", "source", "url", "tags"}
ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


@dataclass(frozen=True, slots=True)
class Problem:
    id: str
    title: str
    topic: str
    difficulty: str
    source: str
    url: str
    tags: tuple[str, ...]
    summary: str = ""

    @classmethod
    def from_dict(cls, item: dict[str, Any]) -> "Problem":
        return cls(
            id=item["id"],
            title=item["title"],
            topic=item["topic"],
            difficulty=item["difficulty"],
            source=item["source"],
            url=item["url"],
            tags=tuple(item["tags"]),
            summary=item.get("summary", ""),
        )


def load_catalog(path: Path | str = DEFAULT_CATALOG) -> list[Problem]:
    """Load catalog entries. Raises ValueError for malformed JSON or structure."""
    catalog_path = Path(path)
    try:
        payload = json.loads(catalog_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot load catalog at {catalog_path}: {exc}") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("problems"), list):
        raise ValueError("Catalog must be an object containing a 'problems' array.")
    problems: list[Problem] = []
    for index, item in enumerate(payload["problems"]):
        if not isinstance(item, dict):
            raise ValueError(f"Problem at index {index} must be an object.")
        missing = REQUIRED_FIELDS - item.keys()
        if missing:
            raise ValueError(f"Problem at index {index} is missing: {', '.join(sorted(missing))}")
        try:
            problems.append(Problem.from_dict(item))
        except (KeyError, TypeError) as exc:
            raise ValueError(f"Invalid problem at index {index}: {exc}") from exc
    return problems


def validate_catalog(problems: list[Problem]) -> list[str]:
    """Return all catalog validation errors; an empty list means valid."""
    errors: list[str] = []
    seen: set[str] = set()
    for index, problem in enumerate(problems):
        label = f"problems[{index}] ({problem.id!r})"
        if not ID_PATTERN.fullmatch(problem.id):
            errors.append(f"{label}: id must be lowercase kebab-case.")
        if problem.id in seen:
            errors.append(f"{label}: duplicate id.")
        seen.add(problem.id)
        for field_name in ("title", "topic", "source"):
            if not getattr(problem, field_name).strip():
                errors.append(f"{label}: {field_name} cannot be empty.")
        if problem.difficulty not in DIFFICULTIES:
            errors.append(f"{label}: difficulty must be easy, medium, or hard.")
        if not problem.tags or any(not isinstance(tag, str) or not tag.strip() for tag in problem.tags):
            errors.append(f"{label}: tags must contain non-empty strings.")
        parsed = urlparse(problem.url)
        if parsed.scheme != "https" or not parsed.netloc:
            errors.append(f"{label}: url must be an absolute HTTPS URL.")
    return errors


def search_catalog(
    problems: list[Problem],
    query: str = "",
    *,
    topic: str | None = None,
    difficulty: str | None = None,
    tag: str | None = None,
) -> list[Problem]:
    """Search metadata case-insensitively; all supplied filters must match."""
    terms = query.casefold().split()
    results = []
    for problem in problems:
        haystack = " ".join(
            (problem.id, problem.title, problem.topic, problem.source, problem.summary, *problem.tags)
        ).casefold()
        if terms and not all(term in haystack for term in terms):
            continue
        if topic and topic.casefold() not in problem.topic.casefold():
            continue
        if difficulty and difficulty.casefold() != problem.difficulty:
            continue
        if tag and tag.casefold() not in {value.casefold() for value in problem.tags}:
            continue
        results.append(problem)
    return sorted(results, key=lambda item: (item.topic.casefold(), item.difficulty, item.title.casefold()))


def catalog_stats(problems: list[Problem]) -> dict[str, Any]:
    return {
        "total": len(problems),
        "topics": dict(sorted(Counter(p.topic for p in problems).items())),
        "difficulties": dict(sorted(Counter(p.difficulty for p in problems).items())),
        "sources": dict(sorted(Counter(p.source for p in problems).items())),
    }
