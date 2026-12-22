import json,tempfile,unittest
from dataclasses import replace
from pathlib import Path
from problem_solver.catalog import Problem,catalog_stats,load_catalog,search_catalog,validate_catalog

class GlobalAtlasTests(unittest.TestCase):
 def setUp(self): self.problems=load_catalog()
 def test_global_inventory_is_broad_and_valid(self):
  self.assertGreaterEqual(len(self.problems),90);self.assertGreaterEqual(len({p.field for p in self.problems}),15);self.assertEqual(validate_catalog(self.problems),[])
 def test_search_finds_cross_disciplinary_problem(self):
  self.assertIn("water-02",[p.id for p in search_catalog(self.problems,"groundwater depletion")])
 def test_field_and_risk_filters_combine(self):
  found=search_catalog(self.problems,field="Energy",risk="critical");self.assertTrue(found);self.assertTrue(all("Energy" in p.field and p.risk_level=="critical" for p in found))
 def test_related_ids_resolve(self):
  known={p.id for p in self.problems};self.assertTrue(all(set(p.related_ids)<=known for p in self.problems))
 def test_stats_cover_fields_and_risks(self):
  s=catalog_stats(self.problems);self.assertEqual(s["total"],len(self.problems));self.assertGreaterEqual(len(s["fields"]),15);self.assertIn("critical",s["risk_levels"])
 def test_duplicate_ids_rejected(self):
  self.assertTrue(any("duplicate id" in e for e in validate_catalog([self.problems[0],self.problems[0]])))
 def test_dangling_relationship_rejected(self):
  bad=replace(self.problems[0],related_ids=("not-a-real-problem",));self.assertTrue(any("unknown related" in e for e in validate_catalog([bad])))
 def test_malformed_catalog_fails_clearly(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"bad.json";p.write_text(json.dumps({"wrong":[]}));
   with self.assertRaisesRegex(ValueError,"schema_version 2"):load_catalog(p)
if __name__=="__main__":unittest.main()
