import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from problem_solver import __version__
from problem_solver.cli import main


def _run_cli(argv: list[str]) -> tuple[int, str, str]:
    stdout = io.StringIO()
    stderr = io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        code = main(argv)
    return code, stdout.getvalue(), stderr.getvalue()


class CliTests(unittest.TestCase):
    def test_version_flag(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout), self.assertRaises(SystemExit) as ctx:
            main(["--version"])
        self.assertEqual(ctx.exception.code, 0)
        self.assertIn(__version__, stdout.getvalue())

    def test_show_displays_tags_and_context(self) -> None:
        code, out, err = _run_cli(["show", "energy-01"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("energy-01 |", out)
        self.assertIn("Tags:", out)
        self.assertIn("Sources:", out)

    def test_show_missing_problem_returns_error_with_hint(self) -> None:
        code, out, err = _run_cli(["show", "does-not-exist"])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("Problem not found: does-not-exist", err)
        self.assertIn("problem-solver list", err)

    def test_search_accepts_case_insensitive_risk(self) -> None:
        code, out, err = _run_cli(["search", "--field", "Energy", "--risk", "CRITICAL"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("CRITICAL", out)
        self.assertIn("match(es)", out)

    def test_stats_prints_severity_and_horizon_order(self) -> None:
        code, out, err = _run_cli(["stats"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertLess(out.index("medium:"), out.index("low:"))
        self.assertLess(out.index("near:"), out.index("long:"))

    def test_validate_default_catalog_and_relationships(self) -> None:
        code, out, err = _run_cli(["validate"])
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertIn("Catalog valid:", out)
        self.assertIn("catalog and graph references agree", out)

    def test_custom_catalog_validate_and_connections_with_and_without_relationships(self) -> None:
        sample_catalog = {
            "schema_version": 2,
            "problems": [
                {
                    "id": "demo-01",
                    "title": "Demo One",
                    "field": "Energy & Power",
                    "subfield": "Grid",
                    "problem": "First demo problem.",
                    "why_it_matters": "Matters one.",
                    "barriers": "Barrier one.",
                    "if_unresolved": "Impact one.",
                    "risk_level": "high",
                    "horizon": "near",
                    "status": "ongoing-challenge",
                    "tags": ["grid", "demo"],
                    "related_ids": ["demo-02"],
                    "source_refs": ["IEA"],
                },
                {
                    "id": "demo-02",
                    "title": "Demo Two",
                    "field": "Water & Sanitation",
                    "subfield": "Supply",
                    "problem": "Second demo problem.",
                    "why_it_matters": "Matters two.",
                    "barriers": "Barrier two.",
                    "if_unresolved": "Impact two.",
                    "risk_level": "medium",
                    "horizon": "medium",
                    "status": "ongoing-challenge",
                    "tags": ["water"],
                    "related_ids": ["demo-01"],
                    "source_refs": ["UN-Water"],
                },
            ],
        }
        sample_graph = {
            "schema_version": 2,
            "relationship_types": ["dependency", "co-investigation"],
            "clusters": [
                {
                    "id": "demo-cluster",
                    "title": "Demo nexus",
                    "problem_ids": ["demo-01", "demo-02"],
                }
            ],
            "edges": [
                {
                    "source": "demo-01",
                    "target": "demo-02",
                    "relationship_type": "dependency",
                    "direction": "directed",
                    "rationale": "Grid reliability affects pumping.",
                }
            ],
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            catalog_path = root / "custom_problems.json"
            catalog_path.write_text(json.dumps(sample_catalog), encoding="utf-8")

            # Standalone custom catalog without sibling relationships.json skips graph cleanly.
            code, out, err = _run_cli(["--catalog", str(catalog_path), "validate"])
            self.assertEqual(code, 0)
            self.assertEqual(err, "")
            self.assertIn("relationship graph skipped", out)

            # Connections without sibling or --relationships fails with clear guidance.
            code, _, err = _run_cli(["--catalog", str(catalog_path), "connections", "demo-01"])
            self.assertEqual(code, 2)
            self.assertIn("--relationships", err)

            # Explicit --relationships validates parity and renders directed arrows accurately.
            graph_path = root / "custom_graph.json"
            graph_path.write_text(json.dumps(sample_graph), encoding="utf-8")

            code, out, err = _run_cli(
                ["--catalog", str(catalog_path), "--relationships", str(graph_path), "validate"]
            )
            self.assertEqual(code, 0)
            self.assertEqual(err, "")
            self.assertIn("2 problems, 1 relationship edges, 1 clusters", out)

            code, out, err = _run_cli(
                ["--catalog", str(catalog_path), "--relationships", str(graph_path), "connections", "demo-01"]
            )
            self.assertEqual(code, 0)
            self.assertIn("dependency [directed]: -> demo-02 — Demo Two", out)
            self.assertIn("Demo nexus (demo-cluster)", out)

            code, out, err = _run_cli(
                ["--catalog", str(catalog_path), "--relationships", str(graph_path), "connections", "demo-02"]
            )
            self.assertEqual(code, 0)
            self.assertIn("dependency [directed]: <- demo-01 — Demo One", out)

    def test_connections_handles_malformed_edge_and_cluster_entries_without_crashing(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            graph_path = Path(tmpdir) / "malformed_graph.json"
            graph_path.write_text(
                json.dumps(
                    {
                        "schema_version": 2,
                        "edges": [
                            "not-an-object",
                            {"source": ["unhashable"], "target": "energy-01"},
                            {"source": "energy-01", "target": "space-02"},
                        ],
                        "clusters": [
                            "not-an-object",
                            {"id": "c1", "problem_ids": None},
                            {"problem_ids": ["energy-01"]},
                        ],
                    }
                ),
                encoding="utf-8",
            )
            code, out, err = _run_cli(["--relationships", str(graph_path), "connections", "energy-01"])
            self.assertEqual(code, 0)
            self.assertEqual(err, "")
            self.assertIn("space-02", out)
            self.assertIn("Untitled cluster", out)


if __name__ == "__main__":
    unittest.main()
