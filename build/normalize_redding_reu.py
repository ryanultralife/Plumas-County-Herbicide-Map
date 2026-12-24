#!/usr/bin/env python3
"""Normalize City of Redding / Redding Electric Utility (PRR-2026-732) records.

Reads the privacy-scrubbed transcription and extracted tables under
data/incoming/2026-12/redding-reu/ and writes redding-reu-applications-rows.csv
matching the public.applications schema.

Confidence:
- Parks 2026 MSPUR monthly reports: high (digital CalAgPermits monthly reports;
  09.2026 visually transcribed due to PDF font encoding).
- REU Substation vegetation control reports (2020-2025): medium (handwritten
  scanned forms visually transcribed; placed at exact public substation coords).
- REU Veg weekly pole control reports (2020-2022): medium (OCR of typed scanned
  tables, aggregated by treatment date and placed at City of Redding centroid).

No pounds of active ingredient are derived (amount is left blank) to avoid
converting product volume/mix rates or double-counting against Shasta County
CDPR PUR non-ag totals.
"""

import csv
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "incoming" / "2026-12" / "redding-reu"

REDDING_LAT = 40.586540
REDDING_LON = -122.391675
PULLED_DATE = "2026-12-24"
SOURCE = "cpra-redding-reu"
COUNTY = "Shasta"
REGION = "shasta-cascade"
OWNER = "City of Redding"

# Active ingredient lookup by product keyword / reg no
PARKS_AI = {
    "100-1139-ZC": "prodiamine",
    "101563-144-AA": "indaziflam",
    "2217-930-AA": "quinclorac; sulfentrazone; 2,4-D; dicamba",
    "241-416-AA": "pendimethalin",
    "42750-368-AA-55467": "bifenthrin",
    "53883-118-AA": "bifenthrin",
    "48813-50024-AA": "surfactant (adjuvant)",
    "524-343-ZH": "glyphosate",
    "524-517-ZC": "glyphosate",
    "52467-50025-AA": "surfactant (adjuvant)",
    "5905-50091-AA": "surfactant (adjuvant)",
    "5905-50104-AA": "adjuvant",
    "5905-50109-AA": "methylated seed oil (adjuvant)",
    "59639-215-AA": "clothianidin; bifenthrin",
    "62719-40-ZC": "triclopyr",
    "62719-519-AA": "aminopyralid",
    "62719-572-ZB": "aminopyralid; triclopyr",
    "62719-687-AA": "triclopyr",
    "62719-779-AA": "aminopyralid; florpyrauxifen-benzyl",
    "81927-57-AA": "rimsulfuron",
    "91234-204-AA": "flumioxazin",
}

SUB_AI_TOKENS = [
    ("landmark", ["sulfometuron-methyl", "chlorsulfuron"]),
    ("oust", ["sulfometuron-methyl"]),
    ("telar", ["chlorsulfuron"]),
    ("esplanade", ["indaziflam"]),
    ("payload", ["flumioxazin"]),
    ("rodeo", ["glyphosate"]),
    ("roundup", ["glyphosate"]),
    ("round-up", ["glyphosate"]),
    ("aquamaster", ["glyphosate"]),
    ("garlon", ["triclopyr"]),
    ("milestone", ["aminopyralid"]),
    ("clethodim", ["clethodim"]),
    ("vista", ["fluroxypyr"]),
]

APP_FIELDS = [
    "app_id", "source", "region", "date", "year", "lat", "lon", "county",
    "land_type", "owner", "product", "active_ingredient", "amount", "unit",
    "method", "activity", "project", "status", "url", "pulled", "acres",
    "loc_quality",
]


def infer_sub_ai(products_str: str) -> str:
    low = products_str.lower()
    seen = []
    for tok, ais in SUB_AI_TOKENS:
        if tok in low:
            for a in ais:
                if a not in seen:
                    seen.append(a)
    return "; ".join(seen)


def load_substation_coords():
    coords = {}
    with open(DATA_DIR / "redding-reu-substation-locations.csv", newline="") as f:
        for r in csv.DictReader(f):
            coords[r["report_alias"].strip()] = (
                r["substation_name"].strip(),
                float(r["lat"]),
                float(r["lon"]),
                r["loc_quality"].strip(),
            )
    return coords


def main():
    coords = load_substation_coords()
    out_rows = []

    # 1. REU Substation vegetation control reports (2020-2025)
    with open(DATA_DIR / "redding-reu-substation-transcription.psv", newline="") as f:
        reader = csv.DictReader(f, delimiter="|")
        for idx, r in enumerate(reader, 1):
            alias = r["substation"].strip()
            if alias not in coords:
                raise KeyError(f"Unknown substation alias: {alias}")
            sub_name, lat, lon, loc_q = coords[alias]
            dt = r["date"].strip()
            yr = int(dt[:4])
            prods = r["products"].strip()
            ai = infer_sub_ai(prods)
            out_rows.append({
                "app_id": f"redding-reu:sub:{idx:03d}",
                "source": SOURCE,
                "region": REGION,
                "date": dt,
                "year": yr,
                "lat": f"{lat:.6f}",
                "lon": f"{lon:.6f}",
                "county": COUNTY,
                "land_type": "other",
                "owner": OWNER,
                "product": prods,
                "active_ingredient": ai,
                "amount": "",
                "unit": "",
                "method": "ground",
                "activity": "substation vegetation control",
                "project": f"REU {sub_name}",
                "status": "completed",
                "url": "",
                "pulled": PULLED_DATE,
                "acres": "",
                "loc_quality": loc_q,
            })

    # 2. Parks 2026 MSPUR monthly summary reports
    with open(DATA_DIR / "redding-reu-parks-mspur.csv", newline="") as f:
        for r in csv.DictReader(f):
            mm, yyyy = r["effective_month"].split("-")
            dt = f"{yyyy}-{mm}-01"
            yr = int(yyyy)
            reg = r["reg_no"].strip()
            ai = PARKS_AI.get(reg, "")
            out_rows.append({
                "app_id": f"redding-reu:parks:{r['doc_no'].strip()}:{int(r['line_no']):02d}",
                "source": SOURCE,
                "region": REGION,
                "date": dt,
                "year": yr,
                "lat": f"{REDDING_LAT:.6f}",
                "lon": f"{REDDING_LON:.6f}",
                "county": COUNTY,
                "land_type": "other",
                "owner": OWNER,
                "product": r["product"].strip(),
                "active_ingredient": ai,
                "amount": "",
                "unit": "",
                "method": "ground",
                "activity": r["commodity"].strip(),
                "project": f"Parks MSPUR ({r['n_appl']} apps, {r['used']})",
                "status": "completed",
                "url": "",
                "pulled": PULLED_DATE,
                "acres": "",
                "loc_quality": "low-city-centroid",
            })

    # 3. REU Veg weekly pole clearing reports (2020-2022, aggregated by date)
    with open(DATA_DIR / "redding-reu-veg-pole-dates.csv", newline="") as f:
        for r in csv.DictReader(f):
            dt = r["date"].strip()
            yr = int(dt[:4])
            out_rows.append({
                "app_id": f"redding-reu:veg:{dt}",
                "source": SOURCE,
                "region": REGION,
                "date": dt,
                "year": yr,
                "lat": f"{REDDING_LAT:.6f}",
                "lon": f"{REDDING_LON:.6f}",
                "county": COUNTY,
                "land_type": "other",
                "owner": OWNER,
                "product": r["products"].strip(),
                "active_ingredient": "sulfometuron-methyl; chlorsulfuron; indaziflam; glyphosate",
                "amount": "",
                "unit": "",
                "method": "ground",
                "activity": "utility pole vegetation control",
                "project": f"REU PRC 4292 pole clearing ({r['poles_sprayed']} poles)",
                "status": "completed",
                "url": "",
                "pulled": PULLED_DATE,
                "acres": "",
                "loc_quality": "low-city-centroid",
            })

    # Verify unique app_ids
    ids = [r["app_id"] for r in out_rows]
    assert len(ids) == len(set(ids)), "Duplicate app_id detected!"

    out_path = DATA_DIR / "redding-reu-applications-rows.csv"
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=APP_FIELDS)
        w.writeheader()
        w.writerows(out_rows)

    print(f"Wrote {len(out_rows)} rows to {out_path}")
    by_yr = {}
    by_lq = {}
    for r in out_rows:
        by_yr[r["year"]] = by_yr.get(r["year"], 0) + 1
        by_lq[r["loc_quality"]] = by_lq.get(r["loc_quality"], 0) + 1
    print("By year:", dict(sorted(by_yr.items())))
    print("By loc_quality:", by_lq)


if __name__ == "__main__":
    main()
