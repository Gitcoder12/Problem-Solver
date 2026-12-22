"""Command-line browser for the global problem atlas."""
from __future__ import annotations
import argparse,sys
from .catalog import catalog_stats,load_catalog,search_catalog,validate_catalog

def build_parser():
 p=argparse.ArgumentParser(prog="problem-solver",description="Browse the global problem atlas; no solutions are included.")
 p.add_argument("--catalog",help="Path to a schema-v2 problem catalog JSON file.")
 s=p.add_subparsers(dest="command",required=True)
 s.add_parser("list",help="List all indexed problems.")
 q=s.add_parser("search",help="Search problems by words and filters.");q.add_argument("query",nargs="?",default="");q.add_argument("--field");q.add_argument("--risk",choices=("critical","high","medium","low"));q.add_argument("--tag")
 d=s.add_parser("show",help="Show a problem and its context.");d.add_argument("problem_id")
 s.add_parser("stats",help="Show counts by field, risk, and horizon.");s.add_parser("validate",help="Validate records and relationships.")
 return p

def print_problem(p,full=False):
 print(f"{p.id} | {p.title} | {p.risk_level.upper()} | {p.field} / {p.subfield}")
 print(f"  Problem: {p.problem}")
 if full:
  print(f"  Why it matters: {p.why_it_matters}\n  Barriers: {p.barriers}\n  If unresolved: {p.if_unresolved}")
  print(f"  Horizon: {p.horizon}; status: {p.status}\n  Related: {', '.join(p.related_ids) or 'not mapped'}\n  Sources: {', '.join(p.source_refs)}")

def main(argv=None):
 a=build_parser().parse_args(argv)
 try: ps=load_catalog(a.catalog) if a.catalog else load_catalog()
 except ValueError as e: print(f"error: {e}",file=sys.stderr);return 2
 if a.command=="list":
  for p in search_catalog(ps): print_problem(p)
  print(f"\n{len(ps)} problems across {len({p.field for p in ps})} fields");return 0
 if a.command=="search":
  matches=search_catalog(ps,a.query,field=a.field,risk=a.risk,tag=a.tag)
  for p in matches: print_problem(p)
  print(f"\n{len(matches)} match(es)");return 0
 if a.command=="show":
  p=next((x for x in ps if x.id==a.problem_id),None)
  if p is None: print(f"Problem not found: {a.problem_id}",file=sys.stderr);return 1
  print_problem(p,full=True);return 0
 if a.command=="stats":
  st=catalog_stats(ps);print(f"Total: {st['total']}")
  for group in ("fields","risk_levels","horizons"):
   print(group.replace("_"," ").title()+":")
   for name,count in st[group].items():print(f"  {name}: {count}")
  return 0
 if a.command=="validate":
  errors=validate_catalog(ps)
  if errors: print("\n".join(f"- {e}" for e in errors),file=sys.stderr);return 1
  print(f"Catalog valid: {len(ps)} problems across {len({p.field for p in ps})} fields.");return 0
 return 2
if __name__=="__main__": raise SystemExit(main())
