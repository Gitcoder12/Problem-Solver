"""Loading, searching, and validating the global problem inventory."""
from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

DEFAULT_CATALOG = Path(__file__).resolve().parent / "data" / "problems.json"
RISKS = {"critical", "high", "medium", "low"}
RISK_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}
HORIZONS = {"near", "medium", "long"}
HORIZON_ORDER = {"near": 0, "medium": 1, "long": 2}
ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_REQUIRED_TEXT_FIELDS = (
    "title",
    "field",
    "subfield",
    "problem",
    "why_it_matters",
    "barriers",
    "if_unresolved",
    "status",
)


def _as_tuple(item: dict[str, Any], key: str) -> tuple[Any, ...]:
    value = item[key]
    if not isinstance(value, (list, tuple)):
        raise TypeError(f"{key!r} must be a list.")
    return tuple(value)


@dataclass(frozen=True, slots=True)
class Problem:
    id: str
    title: str
    field: str
    subfield: str
    problem: str
    why_it_matters: str
    barriers: str
    if_unresolved: str
    risk_level: str
    horizon: str
    status: str
    tags: tuple[str, ...]
    related_ids: tuple[str, ...]
    source_refs: tuple[str, ...]

    @classmethod
    def from_dict(cls, item: dict[str, Any]) -> Problem:
        if not isinstance(item, dict):
            raise TypeError("Problem record must be an object.")
        return cls(
            id=item["id"],
            title=item["title"],
            field=item["field"],
            subfield=item["subfield"],
            problem=item["problem"],
            why_it_matters=item["why_it_matters"],
            barriers=item["barriers"],
            if_unresolved=item["if_unresolved"],
            risk_level=item["risk_level"],
            horizon=item["horizon"],
            status=item["status"],
            tags=_as_tuple(item, "tags"),
            related_ids=_as_tuple(item, "related_ids"),
            source_refs=_as_tuple(item, "source_refs"),
        )


def load_catalog(path: Path | str = DEFAULT_CATALOG) -> list[Problem]:
    try:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot load catalog at {path}: {exc}") from exc
    if (
        not isinstance(payload, dict)
        or isinstance(payload.get("schema_version"), bool)
        or payload.get("schema_version") != 2
        or not isinstance(payload.get("problems"), list)
    ):
        raise ValueError("Catalog must use schema_version 2 and contain a 'problems' array.")
    result: list[Problem] = []
    for index, item in enumerate(payload["problems"]):
        try:
            result.append(Problem.from_dict(item))
        except (KeyError, TypeError) as exc:
            raise ValueError(f"Invalid problem at index {index}: {exc}") from exc
    return result


def validate_catalog(problems: list[Problem]) -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    known = {p.id for p in problems if isinstance(p.id, str)}
    for i, p in enumerate(problems):
        label = f"problems[{i}] ({p.id!r})"
        if not isinstance(p.id, str) or not ID_PATTERN.fullmatch(p.id):
            errors.append(f"{label}: id must be lowercase kebab-case.")
        else:
            if p.id in seen:
                errors.append(f"{label}: duplicate id.")
            seen.add(p.id)
        for name in _REQUIRED_TEXT_FIELDS:
            value = getattr(p, name)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{label}: {name} cannot be empty.")
        if not isinstance(p.risk_level, str) or p.risk_level not in RISKS:
            errors.append(f"{label}: invalid risk_level.")
        if not isinstance(p.horizon, str) or p.horizon not in HORIZONS:
            errors.append(f"{label}: invalid horizon.")
        if not isinstance(p.tags, (tuple, list)) or not p.tags or any(
            not isinstance(x, str) or not x.strip() for x in p.tags
        ):
            errors.append(f"{label}: tags must be non-empty strings.")
        if not isinstance(p.source_refs, (tuple, list)) or not p.source_refs or any(
            not isinstance(x, str) or not x.strip() for x in p.source_refs
        ):
            errors.append(f"{label}: at least one non-empty source reference is required.")
        if not isinstance(p.related_ids, (tuple, list)):
            errors.append(f"{label}: related_ids must be a sequence of problem IDs.")
            continue
        seen_related: set[str] = set()
        for related in p.related_ids:
            if not isinstance(related, str):
                errors.append(f"{label}: unknown related problem {related!r}.")
            elif related == p.id:
                errors.append(f"{label}: cannot relate to itself.")
            elif related not in known:
                errors.append(f"{label}: unknown related problem {related!r}.")
            elif related in seen_related:
                errors.append(f"{label}: duplicate related problem {related!r}.")
            else:
                seen_related.add(related)
    return errors


def search_catalog(
    problems: list[Problem],
    query: str = "",
    *,
    field: str | None = None,
    risk: str | None = None,
    tag: str | None = None,
) -> list[Problem]:
    terms = query.casefold().split()
    field_filter = field.strip().casefold() if field else None
    risk_filter = risk.strip().casefold() if risk else None
    tag_filter = tag.strip().casefold() if tag else None
    found: list[Problem] = []
    for p in problems:
        hay = " ".join(
            (
                p.id,
                p.title,
                p.field,
                p.subfield,
                p.problem,
                p.why_it_matters,
                p.barriers,
                p.if_unresolved,
                *p.tags,
                *p.source_refs,
            )
        ).casefold()
        if terms and not all(t in hay for t in terms):
            continue
        if field_filter and field_filter not in p.field.casefold():
            continue
        if risk_filter and risk_filter != p.risk_level.casefold():
            continue
        if tag_filter and tag_filter not in {x.casefold() for x in p.tags}:
            continue
        found.append(p)
    return sorted(
        found,
        key=lambda p: (
            p.field.casefold(),
            RISK_ORDER.get(p.risk_level, 99),
            p.risk_level,
            p.title.casefold(),
        ),
    )


def catalog_stats(problems: list[Problem]) -> dict[str, Any]:
    risk_counts = Counter(p.risk_level for p in problems)
    horizon_counts = Counter(p.horizon for p in problems)
    return {
        "total": len(problems),
        "fields": dict(sorted(Counter(p.field for p in problems).items())),
        "risk_levels": dict(
            sorted(risk_counts.items(), key=lambda item: (RISK_ORDER.get(item[0], 99), item[0]))
        ),
        "horizons": dict(
            sorted(horizon_counts.items(), key=lambda item: (HORIZON_ORDER.get(item[0], 99), item[0]))
        ),
    }
