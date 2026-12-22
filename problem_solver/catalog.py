"""Loading, searching, and validating the global problem inventory."""
from __future__ import annotations
import json, re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

DEFAULT_CATALOG = Path(__file__).resolve().parent / "data" / "problems.json"
RISKS = {"critical", "high", "medium", "low"}
HORIZONS = {"near", "medium", "long"}
ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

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
    def from_dict(cls, item: dict[str, Any]) -> "Problem":
        return cls(**{key: tuple(item[key]) if key in {"tags", "related_ids", "source_refs"} else item[key] for key in cls.__dataclass_fields__})

def load_catalog(path: Path | str = DEFAULT_CATALOG) -> list[Problem]:
    try:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot load catalog at {path}: {exc}") from exc
    if not isinstance(payload, dict) or payload.get("schema_version") != 2 or not isinstance(payload.get("problems"), list):
        raise ValueError("Catalog must use schema_version 2 and contain a 'problems' array.")
    result=[]
    for index,item in enumerate(payload["problems"]):
        if not isinstance(item,dict): raise ValueError(f"Problem at index {index} must be an object.")
        try: result.append(Problem.from_dict(item))
        except (KeyError,TypeError) as exc: raise ValueError(f"Invalid problem at index {index}: {exc}") from exc
    return result

def validate_catalog(problems: list[Problem]) -> list[str]:
    errors=[]; seen=set(); known={p.id for p in problems}
    for i,p in enumerate(problems):
        label=f"problems[{i}] ({p.id!r})"
        if not ID_PATTERN.fullmatch(p.id): errors.append(f"{label}: id must be lowercase kebab-case.")
        if p.id in seen: errors.append(f"{label}: duplicate id.")
        seen.add(p.id)
        for name in ("title","field","subfield","problem","why_it_matters","barriers","if_unresolved","status"):
            if not getattr(p,name).strip(): errors.append(f"{label}: {name} cannot be empty.")
        if p.risk_level not in RISKS: errors.append(f"{label}: invalid risk_level.")
        if p.horizon not in HORIZONS: errors.append(f"{label}: invalid horizon.")
        if not p.tags or any(not isinstance(x,str) or not x.strip() for x in p.tags): errors.append(f"{label}: tags must be non-empty strings.")
        if not p.source_refs: errors.append(f"{label}: at least one source reference is required.")
        for related in p.related_ids:
            if related == p.id: errors.append(f"{label}: cannot relate to itself.")
            elif related not in known: errors.append(f"{label}: unknown related problem {related!r}.")
    return errors

def search_catalog(problems: list[Problem], query: str = "", *, field: str | None = None, risk: str | None = None, tag: str | None = None) -> list[Problem]:
    terms=query.casefold().split(); found=[]
    for p in problems:
        hay=" ".join((p.id,p.title,p.field,p.subfield,p.problem,p.why_it_matters,p.barriers,p.if_unresolved,*p.tags,*p.source_refs)).casefold()
        if terms and not all(t in hay for t in terms): continue
        if field and field.casefold() not in p.field.casefold(): continue
        if risk and risk.casefold()!=p.risk_level: continue
        if tag and tag.casefold() not in {x.casefold() for x in p.tags}: continue
        found.append(p)
    return sorted(found,key=lambda p:(p.field.casefold(),p.risk_level,p.title.casefold()))

def catalog_stats(problems: list[Problem]) -> dict[str, Any]:
    return {"total":len(problems),"fields":dict(sorted(Counter(p.field for p in problems).items())),"risk_levels":dict(sorted(Counter(p.risk_level for p in problems).items())),"horizons":dict(sorted(Counter(p.horizon for p in problems).items()))}
