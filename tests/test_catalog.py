import json
import tempfile
import tomllib
import unittest
from dataclasses import replace
from pathlib import Path
from typing import Any, cast

import problem_solver
from problem_solver.catalog import (
    Problem,
    catalog_stats,
    load_catalog,
    search_catalog,
    validate_catalog,
)


class GlobalAtlasTests(unittest.TestCase):
    def setUp(self) -> None:
        self.problems = load_catalog()

    def test_global_inventory_is_broad_and_valid(self) -> None:
        self.assertGreaterEqual(len(self.problems), 90)
        self.assertGreaterEqual(len({p.field for p in self.problems}), 15)
        self.assertEqual(validate_catalog(self.problems), [])

    def test_package_version_matches_pyproject(self) -> None:
        pyproject_path = Path(__file__).resolve().parent.parent / "pyproject.toml"
        pyproject = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
        self.assertEqual(problem_solver.__version__, pyproject["project"]["version"])

    def test_search_finds_cross_disciplinary_problem(self) -> None:
        self.assertIn("water-02", [p.id for p in search_catalog(self.problems, "groundwater depletion")])

    def test_field_and_risk_filters_combine(self) -> None:
        found = search_catalog(self.problems, field="Energy", risk="critical")
        self.assertTrue(found)
        self.assertTrue(all("Energy" in p.field and p.risk_level == "critical" for p in found))

    def test_search_sorts_by_risk_severity_not_alphabetically(self) -> None:
        sample = [
            replace(self.problems[0], id="p-low", field="Field A", risk_level="low", title="Alpha"),
            replace(self.problems[0], id="p-med", field="Field A", risk_level="medium", title="Beta"),
            replace(self.problems[0], id="p-crit", field="Field A", risk_level="critical", title="Gamma"),
            replace(self.problems[0], id="p-high", field="Field A", risk_level="high", title="Delta"),
        ]
        ordered = [p.risk_level for p in search_catalog(sample)]
        self.assertEqual(ordered, ["critical", "high", "medium", "low"])

    def test_related_ids_resolve(self) -> None:
        known = {p.id for p in self.problems}
        self.assertTrue(all(set(p.related_ids) <= known for p in self.problems))

    def test_stats_cover_fields_and_risks_in_canonical_order(self) -> None:
        stats = catalog_stats(self.problems)
        self.assertEqual(stats["total"], len(self.problems))
        self.assertGreaterEqual(len(stats["fields"]), 15)
        self.assertIn("critical", stats["risk_levels"])
        self.assertEqual(list(stats["risk_levels"].keys()), ["critical", "high", "medium", "low"])
        self.assertEqual(list(stats["horizons"].keys()), ["near", "medium", "long"])

    def test_duplicate_ids_rejected(self) -> None:
        self.assertTrue(any("duplicate id" in e for e in validate_catalog([self.problems[0], self.problems[0]])))

    def test_dangling_relationship_rejected(self) -> None:
        bad = replace(self.problems[0], related_ids=("not-a-real-problem",))
        self.assertTrue(any("unknown related" in e for e in validate_catalog([bad])))

    def test_duplicate_related_ids_and_blank_source_refs_rejected(self) -> None:
        first = replace(self.problems[0], id="alpha-01", related_ids=("beta-01", "beta-01"), source_refs=("  ",))
        second = replace(self.problems[1], id="beta-01", related_ids=("alpha-01",))
        errors = validate_catalog([first, second])
        self.assertTrue(any("duplicate related problem" in e for e in errors))
        self.assertTrue(any("non-empty source reference" in e for e in errors))

    def test_validate_handles_malformed_non_string_and_unhashable_fields_cleanly(self) -> None:
        bad = replace(
            self.problems[0],
            id=cast(Any, ["not-a-string"]),
            title=cast(Any, None),
            risk_level=cast(Any, []),
            horizon=cast(Any, {}),
            related_ids=cast(Any, (["bad"],)),
        )
        errors = validate_catalog([bad])
        self.assertTrue(any("kebab-case" in e for e in errors))
        self.assertTrue(any("title cannot be empty" in e for e in errors))
        self.assertTrue(any("invalid risk_level" in e for e in errors))
        self.assertTrue(any("invalid horizon" in e for e in errors))
        self.assertTrue(any("unknown related problem" in e for e in errors))

    def test_from_dict_rejects_string_for_list_fields(self) -> None:
        raw = {
            "id": "demo-01",
            "title": "Demo",
            "field": "Energy",
            "subfield": "Grid",
            "problem": "Problem text",
            "why_it_matters": "Matters",
            "barriers": "Barriers",
            "if_unresolved": "Impact",
            "risk_level": "high",
            "horizon": "near",
            "status": "ongoing-challenge",
            "tags": "climate",
            "related_ids": [],
            "source_refs": ["IEA"],
        }
        with self.assertRaisesRegex(TypeError, "'tags' must be a list"):
            Problem.from_dict(raw)

    def test_malformed_catalog_fails_clearly(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_path = Path(tmpdir) / "bad.json"
            bad_path.write_text(json.dumps({"wrong": []}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "schema_version 2"):
                load_catalog(bad_path)

            bad_record_path = Path(tmpdir) / "bad_record.json"
            bad_record_path.write_text(
                json.dumps({"schema_version": 2, "problems": ["not-an-object"]}),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "Invalid problem at index 0"):
                load_catalog(bad_record_path)


if __name__ == "__main__":
    unittest.main()
