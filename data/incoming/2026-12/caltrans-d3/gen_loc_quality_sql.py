#!/usr/bin/env python3
"""Write the loc_quality flag for the Caltrans D3 rows after they are inserted.

Reads caltrans-d3-placement.csv (the `confidence` column) and the staging CSV (to know which rows have a point),
and emits SQL batches that set public.applications.loc_quality by primary key (app_id), so no table scan:

    update public.applications a set loc_quality = t.q
    from (select f[1] id, f[2] q from (select string_to_array(l, E'\\t') f
          from regexp_split_to_table($q$...$q$, E'\\n') l) s) t
    where a.app_id = t.id;

Only placed rows are flagged (unplaced rows have no point). The statement is idempotent. Run it after the insert and
before rebuilding map_agg; a rebuild that runs first would count 0 approximate rows.

Usage: python gen_loc_quality_sql.py <outdir>
"""
import csv, os, sys
here = os.path.dirname(os.path.abspath(__file__))
outdir = sys.argv[1]
os.makedirs(outdir, exist_ok=True)
has_pt = {r["app_id"] for r in csv.DictReader(open(os.path.join(here, "caltrans-d3-2020-2026.csv"), encoding="utf-8", newline=""))
          if r["lat"] and r["lon"]}
lines = []
for r in csv.DictReader(open(os.path.join(here, "caltrans-d3-placement.csv"), encoding="utf-8", newline="")):
    if r["app_id"] in has_pt and r["confidence"] and r["confidence"] != "unplaced":
        assert "\t" not in r["app_id"] and "$q$" not in r["app_id"]
        lines.append(r["app_id"] + "\t" + r["confidence"])
LIMIT = 1_900_000
batches, cur, n = [], [], 0
for l in lines:
    cur.append(l); n += len(l) + 1
    if n > LIMIT:
        batches.append(cur); cur, n = [], 0
if cur:
    batches.append(cur)
for i, b in enumerate(batches):
    sql = ("update public.applications a set loc_quality = t.q from "
           "(select f[1] id, f[2] q from (select string_to_array(l, E'\\t') f from regexp_split_to_table($q$"
           + "\n".join(b) + "$q$, E'\\n') l) s) t where a.app_id = t.id;\n")
    open(os.path.join(outdir, f"d3_loc_quality_{i:02d}.sql"), "w", encoding="utf-8").write(sql)
low = sum(1 for l in lines if l.split("\t")[1].startswith("low-"))
print("rows flagged", len(lines), "of which low-", low, "batches", len(batches))
