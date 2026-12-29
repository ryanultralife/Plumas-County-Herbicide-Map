#!/usr/bin/env python3
"""Normalize CDPR's statewide 2024 PUR archive (pur2024.zip) to public.applications rows.

pur2024.zip ships pur_data/PUR2024.txt at PRODUCT-line grain (one row per use_no, with
lbs_prd_used and prodno) plus lookup tables. Earlier archives shipped udcYY_NN.txt at
active-ingredient grain. This rebuilds the same thing the statewide ingest
(build/ingest_pur_statewide.py) produces from a udc file:
  lbs_chm_used = lbs_prd_used * prodchem_pct / 100   for each AI in PROD_CHEM (chem_code > 0)
  keep the AI with the largest pounds (ties: first in PROD_CHEM order)
  products with no AI (adjuvants, chem_code <= 0) keep product_name, blank AI and amount.
All other fields follow build/ingest_pur_statewide.py field-for-field:
  app_id pur:2024:{use_no}, source 'pur', owner = grower_id, activity = site_code,
  method = AER_GND_IND label, lat/lon = lib.plss_centroid (NULL when no section),
  acres = acre_treated only when unit_treated = 'A', land = lib.classify(owner, site_name) or 'ag'.

Counties already holding 2024 PUR rows are skipped entirely (their 2024 came from the
Northern Sierra CPRA extract or the 2026-12-01 Tahoe load, and the id systems may differ),
so nothing is double-loaded. The insert is also ON CONFLICT (app_id) DO NOTHING.

Usage: python data/incoming/2026-12/pur2024-statewide/normalize_pur2024.py
  reads data/raw/pur/pur2024/{PUR2024.txt,PROD_CHEM.txt,CHEMICAL.txt,PRODUCT.txt,PUR_SITE.txt}
  (unzip pur2024.zip there; git-ignored) and writes data/raw/pur/applications_pur_2024_infill.csv
"""
import csv, os, sys, json, time, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
sys.path.insert(0, os.path.join(ROOT, "scraper"))
sys.path.insert(0, os.path.join(ROOT, "build"))
import lib
from ingest_pur_statewide import COLS, county_maps, fmt_date, to_f
csv.field_size_limit(10**9)
RAW = os.path.join(ROOT, "data", "raw", "pur", "pur2024")
OUT = os.path.join(ROOT, "data", "raw", "pur", "applications_pur_2024_infill.csv")
# counties with 2024 PUR already in public.applications (checked 2026-12-04)
SKIP = {"Alpine", "Butte", "El Dorado", "Lassen", "Nevada", "Placer", "Plumas", "Sierra", "Tehama"}

def main():
    cmap = county_maps()
    chem = {r["chem_code"]: r["chemname"] for r in csv.DictReader(open(os.path.join(RAW, "CHEMICAL.txt"), encoding="latin-1"))}
    pc = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(RAW, "PROD_CHEM.txt"), encoding="latin-1")):
        try:
            if int(r["chem_code"]) > 0 and r["prodchem_pct"]:
                pc[r["prodno"]].append((r["chem_code"], float(r["prodchem_pct"])))
        except ValueError:
            pass
    prod = {r["prodno"]: r["product_name"] for r in csv.DictReader(open(os.path.join(RAW, "PRODUCT.txt"), encoding="latin-1"))}
    site = {r["site_code"]: r["site_name"] for r in csv.DictReader(open(os.path.join(RAW, "PUR_SITE.txt"), encoding="latin-1"))}
    pulled = time.strftime("%Y-%m-%d")
    stats = collections.defaultdict(lambda: [0, 0, 0.0])
    seen = set(); dup = 0; skipped = collections.Counter()
    with open(os.path.join(RAW, "PUR2024.txt"), encoding="latin-1", newline="") as f, \
         open(OUT, "w", encoding="utf-8", newline="") as o:
        w = csv.writer(o); w.writerow(COLS)
        for row in csv.DictReader(f):
            cc = (row.get("county_cd") or "").strip().zfill(2)
            hit = cmap.get(cc)
            if not hit:
                skipped["unknown county"] += 1; continue
            county, region = hit
            if county in SKIP:
                skipped[county] += 1; continue
            use_no = (row.get("use_no") or "").strip()
            if not use_no:
                continue
            if use_no in seen:
                dup += 1; continue
            seen.add(use_no)
            lbs_prd = to_f(row.get("lbs_prd_used"))
            ai, lbs = "", None
            for code, pct in pc.get(row["prodno"].strip(), []):
                v = (lbs_prd or 0.0) * pct / 100.0 if lbs_prd is not None else None
                if lbs is None or (v or 0) > (lbs or 0):
                    ai, lbs = chem.get(code, ""), v
            if not ai:
                lbs = None
            lat, lon, _src = lib.plss_centroid(cc, row.get("base_ln_mer"), row.get("township"), row.get("tship_dir"),
                                           row.get("range"), row.get("range_dir"), row.get("section"))
            acres = to_f(row.get("acre_treated")) if (row.get("unit_treated") or "").strip().upper() == "A" else None
            owner = (row.get("grower_id") or "").strip() or None
            sc = (row.get("site_code") or "").strip() or None
            land = lib.classify(owner=owner, site=site.get(sc or "", "")) or "ag"
            w.writerow(["pur:2024:" + use_no, "pur", region, fmt_date(row.get("applic_dt")), 2024, lat, lon,
                        county, land, owner, (prod.get(row["prodno"].strip()) or "").strip(), ai,
                        round(lbs, 6) if lbs is not None else None, "lbs",
                        lib.applic_method(row.get("aer_gnd_ind")), sc, None, "completed",
                        "https://calpip.cdpr.ca.gov/", pulled, acres])
            s = stats[county]; s[0] += 1; s[1] += lat is not None; s[2] += lbs or 0.0
    summ = {c: {"rows": v[0], "with_section": v[1], "lbs": round(v[2], 1)} for c, v in sorted(stats.items())}
    print(json.dumps({"rows": sum(v[0] for v in stats.values()), "skipped": skipped, "dup_use_no": dup}, default=dict))
    json.dump(summ, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "normalize_summary.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
