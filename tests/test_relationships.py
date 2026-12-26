import unittest

from problem_solver.catalog import load_catalog
from problem_solver.relationships import load_relationships, validate_relationships


class RelationshipGraphTests(unittest.TestCase):
    def setUp(self):
        self.problems = load_catalog()
        self.graph = load_relationships()
        self.known_ids = {problem.id for problem in self.problems}
        self.expected_pairs = {
            tuple(sorted((problem.id, related_id)))
            for problem in self.problems
            for related_id in problem.related_ids
        }

    def test_graph_has_typed_edges_and_clusters(self):
        self.assertGreaterEqual(len(self.graph["edges"]), 150)
        self.assertGreaterEqual(len(self.graph["clusters"]), 10)
        self.assertEqual(
            {edge["relationship_type"] for edge in self.graph["edges"]},
            {"co-investigation"},
        )

    def test_every_edge_resolves_and_has_rationale(self):
        self.assertEqual(validate_relationships(self.graph, self.known_ids), [])

    def test_graph_matches_catalog_cross_references(self):
        self.assertEqual(
            validate_relationships(
                self.graph, self.known_ids, expected_pairs=self.expected_pairs
            ),
            [],
        )

    def test_missing_catalog_edge_is_rejected(self):
        graph = dict(self.graph)
        graph["edges"] = list(self.graph["edges"][:-1])
        errors = validate_relationships(
            graph, self.known_ids, expected_pairs=self.expected_pairs
        )
        self.assertTrue(any("missing catalog cross-reference edges" in error for error in errors))

    def test_unbacked_graph_edge_is_rejected(self):
        graph = dict(self.graph)
        graph["edges"] = list(self.graph["edges"]) + [{
            "source": "space-01",
            "target": "space-02",
            "relationship_type": "co-investigation",
            "direction": "undirected",
            "rationale": "test",
        }]
        errors = validate_relationships(
            graph, self.known_ids, expected_pairs=self.expected_pairs
        )
        self.assertTrue(any("edges without catalog cross-references" in error for error in errors))

    def test_edges_are_unique_and_non_reflexive(self):
        pairs = [(edge["source"], edge["target"]) for edge in self.graph["edges"]]
        self.assertEqual(len(pairs), len({tuple(sorted(pair)) for pair in pairs}))
        self.assertTrue(all(source != target for source, target in pairs))

    def test_unknown_problem_is_rejected(self):
        graph = dict(self.graph)
        graph["edges"] = list(self.graph["edges"]) + [{
            "source": "not-a-problem",
            "target": "space-01",
            "relationship_type": "co-investigation",
            "direction": "undirected",
            "rationale": "test",
        }]
        self.assertTrue(any("unknown source" in error for error in validate_relationships(graph, self.known_ids)))

    def test_malformed_unhashable_values_fail_validation_cleanly(self):
        graph = dict(self.graph)
        graph["edges"] = list(self.graph["edges"]) + [{
            "source": "space-01",
            "target": "space-02",
            "relationship_type": [],
            "direction": ["undirected"],
            "rationale": "malformed type test",
        }]
        graph["clusters"] = list(self.graph["clusters"]) + [{
            "id": "bad-cluster",
            "title": "Malformed cluster",
            "problem_ids": [[], "space-01"],
        }]
        errors = validate_relationships(graph, self.known_ids)
        self.assertTrue(any("invalid relationship_type" in error for error in errors))
        self.assertTrue(any("direction must be directed or undirected" in error for error in errors))
        self.assertTrue(any("unknown problem id" in error for error in errors))
        self.assertFalse(any("duplicate problem IDs" in error for error in errors))

    def test_non_dict_payload_and_self_edge_are_rejected_cleanly(self):
        self.assertEqual(
            validate_relationships(["not-an-object"], self.known_ids),  # type: ignore[arg-type]
            ["relationship graph: payload must be an object."],
        )
        graph = dict(self.graph)
        graph["edges"] = list(self.graph["edges"]) + [{
            "source": "space-01",
            "target": "space-01",
            "relationship_type": "co-investigation",
            "direction": "undirected",
            "rationale": "self link test",
        }]
        errors = validate_relationships(graph, self.known_ids, expected_pairs=self.expected_pairs)
        self.assertTrue(any("self-relationships are not allowed" in error for error in errors))
        self.assertFalse(any("edges without catalog cross-references" in error for error in errors))

    def test_connections_are_solution_free(self):
        self.assertTrue(all("rationale" in edge for edge in self.graph["edges"]))
        self.assertTrue(all("solution" not in edge for edge in self.graph["edges"]))


if __name__ == "__main__":
    unittest.main()
