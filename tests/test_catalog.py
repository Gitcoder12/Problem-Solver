import json
import tempfile
import unittest
from pathlib import Path

from problem_solver.catalog import (
    Problem,
    catalog_stats,
    load_catalog,
    search_catalog,
    validate_catalog,
)


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.problems = load_catalog()

    def test_starter_catalog_loads_and_validates(self):
        self.assertGreaterEqual(len(self.problems), 5)
        self.assertEqual(validate_catalog(self.problems), [])

    def test_search_matches_multiple_terms(self):
        matches = search_catalog(self.problems, "grid dfs")
        self.assertEqual([p.id for p in matches], ["number-of-islands"])

    def test_filters_combine(self):
        matches = search_catalog(self.problems, topic="arrays", difficulty="medium")
        self.assertEqual([p.id for p in matches], ["product-of-array-except-self"])

    def test_search_is_case_insensitive(self):
        self.assertEqual(len(search_catalog(self.problems, "TWO SUM")), 1)

    def test_stats_count_all_entries(self):
        stats = catalog_stats(self.problems)
        self.assertEqual(stats["total"], len(self.problems))
        self.assertIn("Graphs", stats["topics"])

    def test_duplicate_ids_are_rejected(self):
        duplicated = [self.problems[0], self.problems[0]]
        self.assertTrue(any("duplicate id" in error for error in validate_catalog(duplicated)))

    def test_non_https_url_is_rejected(self):
        problem = self.problems[0]
        invalid = Problem(**{**problem.__dict__, "url": "http://example.com"}) if hasattr(problem, "__dict__") else Problem(
            problem.id, problem.title, problem.topic, problem.difficulty, problem.source,
            "http://example.com", problem.tags, problem.summary
        )
        self.assertTrue(any("HTTPS" in error for error in validate_catalog([invalid])))

    def test_malformed_catalog_fails_clearly(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            path.write_text(json.dumps({"wrong": []}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "problems"):
                load_catalog(path)


if __name__ == "__main__":
    unittest.main()
