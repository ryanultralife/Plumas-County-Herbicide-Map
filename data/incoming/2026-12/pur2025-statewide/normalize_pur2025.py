#!/usr/bin/env python3
"""Normalize CDPR's 2025 Pesticide Use Report extract (records request #26-1234, all 58
counties) to public.applications rows.

CDPR has not posted pur2025.zip to its public archive, so 2025 came as a records-request
extract in the same 40-column layout as the earlier Northern Sierra extract (#26-637,
build/ingest_dpr_pur.py): one row per ACTIVE INGREDIENT per application, with YEAR,
USE_NO, GROWER_ID, SITE_CODE, PRODUCT_NAME, CHEMNAME, LBS_CHM_USED, AER_GND_IND,
UNIT_TREATED/AREA_TREATED, APPLIC_START_DT/APPLIC_END_DT (M/D/YYYY), COUNTY_CD and COMTRS.

Row shape follows build/ingest_dpr_pur.py and build/ingest_pur_statewide.py field for field:
  app_id   pur:2025:{USE_NO}            source 'pur'      unit 'lbs'
  owner    GROWER_ID (11-char)          activity SITE_CODE
  product  PRODUCT_NAME                 active_ingredient CHEMNAME of the heaviest AI
  amount   sum of LBS_CHM_USED across that application's active ingredients
  method   lib.applic_method(AER_GND_IND)
  date     APPLIC_END_DT, else APPLIC_START_DT, as MM/DD/YYYY
  lat/lon  lib.co_mtrs_centroid of COMTRS (NULL when COMTRS has no section)
  acres    AREA_TREATED only when UNIT_TREATED = 'A'
  land     lib.classify(owner, site_name) or 'ag'
Rows with no AI (adjuvants, blank CHEM_CODE) keep the product with a blank AI and amount.
Identical repeated ingredient lines count once. Ties on the heaviest name keep the first AI.

Counties that already hold 2025 application rows from the county's own export are skipped
(different id systems, so loading both would double-count): Alameda (pur-cac-alameda),
Plumas (pur-cac-plumas) and Stanislaus (pur-cac-stanislaus). Their CDPR row counts and
pounds are still written to normalize_summary.json under "skipped_counties" as a cross-check.
The insert is ON CONFLICT (app_id) DO NOTHING.

The raw extract and the request's ReadMe stay off-repo. Usage:
  python data/incoming/2026-12/pur2025-statewide/normalize_pur2025.py
  reads data/raw/cpra/dpr_pur_2025_26-1234.csv (git-ignored)
  writes data/raw/pur/applications_pur_2025.csv (git-ignored) + normalize_summary.json
"""
import csv, os, sys, json, time, collections
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "scraper"))
sys.path.insert(0, os.path.join(ROOT, "build"))
import lib
import pur_pounds
from ingest_pur_statewide import COLS, county_maps, to_f
csv.field_size_limit(10**9)
SRC = os.path.join(ROOT, "data", "raw", "cpra", "dpr_pur_2025_26-1234.csv")
OUT = os.path.join(ROOT, "data", "raw", "pur", "applications_pur_2025.csv")
YEAR = "2025"
SKIP = {"Alameda", "Plumas", "Stanislaus"}   # 2025 already loaded from county exports

def fdate(end, start):
    for v in (end, start):
        v = (v or "").strip()
        p = v.split("/")
        if len(p) == 3 and all(x.isdigit() for x in p) and len(p[2]) == 4:
            return f"{int(p[0]):02d}/{int(p[1]):02d}/{p[2]}"
    return None

def parse_comtrs(cm):
    cm = (cm or "").strip()
    if len(cm) != 11:
        return (None, None)
    lat, lon, _src = lib.co_mtrs_centroid(cm)
    return (lat, lon)

def main():
    cmap = county_maps()
    # pass 1: sum AI pounds for each USE_NO and remember one source row for the other fields
    best = {}
    meta = collections.Counter()
    with open(SRC, encoding="utf-8", errors="replace", newline="") as f:
        r = csv.reader(f); hdr = next(r); I = {h: i for i, h in enumerate(hdr)}
        for n, row in enumerate(r):
            meta["ai_rows"] += 1
            if row[I["YEAR"]] != YEAR:
                meta["other_year"] += 1; continue
            u = row[I["USE_NO"]].strip()
            if not u:
                meta["no_use_no"] += 1; continue
            cur = best.get(u)
            if cur is None:
                best[u] = [pur_pounds.ApplicationPounds(), n]
                cur = best[u]
            code = row[I["CHEM_CODE"]].strip()
            name = row[I["CHEMNAME"]].strip() if "CHEMNAME" in I else ""
            lbs = to_f(row[I["LBS_CHM_USED"]]) if code else None
            prev = cur[0].best_lbs
            if cur[0].add(code, name, lbs) and lbs is not None and (prev is None or lbs > prev):
                cur[1] = n
            elif not code and name and not cur[0].known:
                cur[0].add(name, name, None)
    keep = {n for _, n in best.values()}
    pounds = {best_u[1]: best_u[0].result() for best_u in best.values()}
    meta["applications"] = len(best)
    del best
    pulled = time.strftime("%Y-%m-%d")
    stats = collections.defaultdict(lambda: collections.Counter())
    lbs_by = collections.defaultdict(float)
    skipped = collections.defaultdict(lambda: [0, 0.0])
    with open(SRC, encoding="utf-8", errors="replace", newline="") as f, \
         open(OUT, "w", encoding="utf-8", newline="") as o:
        r = csv.reader(f); hdr = next(r); I = {h: i for i, h in enumerate(hdr)}
        w = csv.writer(o); w.writerow(COLS)
        for n, row in enumerate(r):
            if n not in keep:
                continue
            g = lambda k: (row[I[k]] or "").strip()
            hit = cmap.get(g("COUNTY_CD").zfill(2))
            if not hit:
                meta["unknown_county"] += 1; continue
            county, region = hit
            ai, lbs = pounds.get(n, ("", None))
            has_ai = bool(ai)
            if county in SKIP:
                s = skipped[county]; s[0] += 1; s[1] += lbs or 0.0
                continue
            lat, lon = parse_comtrs(g("COMTRS"))
            acres = to_f(g("AREA_TREATED")) if g("UNIT_TREATED").upper() == "A" else None
            owner = g("GROWER_ID") or None
            sc = g("SITE_CODE") or None
            land = lib.classify(owner=owner, site=g("SITE_NAME")) or "ag"
            d = fdate(g("APPLIC_END_DT"), g("APPLIC_START_DT"))
            w.writerow(["pur:2025:" + g("USE_NO"), "pur", region, d, 2025, lat, lon, county, land, owner,
                        g("PRODUCT_NAME"), ai if has_ai else "",
                        round(lbs, 6) if lbs is not None else None, "lbs",
                        lib.applic_method(g("AER_GND_IND")), sc, None, "completed",
                        "https://calpip.cdpr.ca.gov/", pulled, acres])
            s = stats[county]
            s["rows"] += 1; s["with_section"] += lat is not None; s["ag"] += g("AG_OR_NON_AG") == "ag"
            s["no_date"] += d is None; s["with_acres"] += acres is not None
            lbs_by[county] += lbs or 0.0
    summ = {
        "source": "CDPR PUR 2025 extract, records request #26-1234",
        "ai_rows_read": meta["ai_rows"], "other_year_rows": meta["other_year"],
        "applications": meta["applications"], "unknown_county": meta["unknown_county"],
        "rows_written": sum(v["rows"] for v in stats.values()),
        "with_section": sum(v["with_section"] for v in stats.values()),
        "lbs": round(sum(lbs_by.values()), 1),
        "skipped_counties": {c: {"rows": v[0], "lbs": round(v[1], 1)} for c, v in sorted(skipped.items())},
        "counties": {c: {"rows": v["rows"], "with_section": v["with_section"], "ag_rows": v["ag"],
                         "with_acres": v["with_acres"], "no_date": v["no_date"], "lbs": round(lbs_by[c], 1)}
                     for c, v in sorted(stats.items())},
    }
    json.dump(summ, open(os.path.join(HERE, "normalize_summary.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in summ.items() if k != "counties"}))

if __name__ == "__main__":
    main()
