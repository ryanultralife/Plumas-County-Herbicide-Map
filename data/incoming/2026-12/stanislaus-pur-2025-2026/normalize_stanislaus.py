#!/usr/bin/env python3
"""Normalize Stanislaus County's published PUR feature service (2025 and 2026 to date) to
public.applications rows.

Source: Stanislaus County Agricultural Commissioner GIS open-data hub,
https://services.arcgis.com/EeYBJFxLdUojipYa/arcgis/rest/services/Pesticide_Use_Reports/FeatureServer/2
(one feature per product line of a use report, with pounds per active ingredient AI_1..AI_15).
Fetched without the permittee, site-location, applicator and submitter fields, so no personal
contact details are stored.

2024 and earlier come from CDPR's statewide archive (source 'pur'), so only 2025 and 2026 are
taken here (CDPR has not published those years). Grain matches the CDPR rows: one row per
product line, keeping the active ingredient with the most pounds (chem code 0 = inert is never
picked); a line with no real AI keeps its product with a blank AI and amount.

  app_id   purcac:stan:{Document#}:{Site_ID}:{EPA reg no}:{n}  (n = repeat count inside that key)
  source   pur-cac-stanislaus
  owner    50{yy}{permit}  -> the same 11-character GROWER_ID layout CDPR uses for Stanislaus
           (permit numbers already start with 50), so existing roster names carry over
  activity commodity code before the '-' (same code as CDPR site_code)
  method   Appl. Method label; acres = Treated_Amount when Treated_Units = ACRES
  lat/lon  lib.plss_centroid of the PLSS section (NULL when no section)

Excluded: reports the county marks rejected (Rpt_Status REJ) and unsubmitted drafts
(Sub_Status DFT). Counts are written to normalize_summary.json.

Usage: python normalize_stanislaus.py
  reads data/raw/county-pur/stan/stanislaus_county_pur_{2025,2026}.csv (git-ignored)
  writes data/raw/county-pur/stan/applications_stanislaus_cac_2025_2026.csv
"""
import csv, os, sys, re, json, time, datetime, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
sys.path.insert(0, os.path.join(ROOT, "scraper"))
sys.path.insert(0, os.path.join(ROOT, "build"))
import lib
from ingest_pur_statewide import COLS, to_f
RAW = os.path.join(ROOT, "data", "raw", "county-pur", "stan")
OUT = os.path.join(RAW, "applications_stanislaus_cac_2025_2026.csv")
URL = "https://services.arcgis.com/EeYBJFxLdUojipYa/arcgis/rest/services/Pesticide_Use_Reports/FeatureServer/2"
PT = datetime.timezone(datetime.timedelta(hours=-8))

def fdate(start, end):
    s = (start or "").strip()
    if re.match(r"\d{4}-\d{2}-\d{2}", s):
        return f"{s[5:7]}/{s[8:10]}/{s[:4]}"
    e = (end or "").strip()
    if e.isdigit():
        d = datetime.datetime.fromtimestamp(int(e) / 1000, PT)
        return d.strftime("%m/%d/%Y")
    return None

def split_trs(v):
    m = re.match(r"0*(\d+)\s*([NSEW])", (v or "").strip().upper())
    return (m.group(1), m.group(2)) if m else (None, None)

def main():
    pulled = time.strftime("%Y-%m-%d")
    summ = {}
    seen = collections.Counter()
    with open(OUT, "w", encoding="utf-8", newline="") as o:
        w = csv.writer(o); w.writerow(COLS)
        for year in (2025, 2026):
            st = collections.Counter(); lbs_tot = 0.0
            with open(os.path.join(RAW, f"stanislaus_county_pur_{year}.csv"), encoding="utf-8", newline="") as f:
                for r in csv.DictReader(f):
                    st["source_rows"] += 1
                    if (r["Rpt_Status"] or "").strip() == "REJ":
                        st["excluded_rejected"] += 1; continue
                    if (r["Sub_Status"] or "").strip() == "DFT":
                        st["excluded_draft"] += 1; continue
                    ai, lbs = "", None
                    for i in range(1, 16):
                        code = (r.get(f"AI_{i}_Chem_Code") or "").strip()
                        if not code or code == "0":
                            continue
                        v = to_f(r.get(f"AI_{i}_Pounds"))
                        if lbs is None or (v or 0) > (lbs or 0):
                            ai, lbs = (r.get(f"AI_{i}_Chem_Name") or "").strip(), v
                    if not ai:
                        lbs = None
                    t, td = split_trs(r["Township"]); g, gd = split_trs(r["Range_"])
                    lat, lon, _src = lib.plss_centroid("50", r["Meridian"], t, td, g, gd, r["Section"]) if t and g else (None, None, None)
                    permit = re.sub(r"\D", "", r["Permit__"] or "")
                    owner = f"50{str(year)[2:]}{permit.zfill(7)}" if permit else None
                    act = (r["Commodity_Code"] or "").split("-")[0].strip() or None
                    acres = to_f(r["Treated_Amount"]) if (r["Treated_Units"] or "").strip().upper() == "ACRES" else None
                    key = f"{(r['Document_'] or '').strip()}:{(r['Site_ID'] or '').strip()}:{(r['EPA_Reg_No'] or '').strip()}"
                    seen[key] += 1
                    land = lib.classify(owner=owner, site=r["Commodity"]) or "ag"
                    w.writerow([f"purcac:stan:{key}:{seen[key]}", "pur-cac-stanislaus", "san-joaquin-valley",
                                fdate(r["Application_Start_Date"], r["Application_End_Date"]), year, lat, lon,
                                "Stanislaus", land, owner, (r["Product_Name"] or "").strip(), ai,
                                round(lbs, 6) if lbs is not None else None, "lbs",
                                lib.applic_method(r["Appl__Method"]), act, None, "completed", URL, pulled, acres])
                    st["rows"] += 1; st["with_section"] += lat is not None; lbs_tot += lbs or 0.0
                    st["no_date"] += 0 if fdate(r["Application_Start_Date"], r["Application_End_Date"]) else 1
            st = dict(st); st["lbs"] = round(lbs_tot, 1); summ[year] = st
    json.dump(summ, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "normalize_summary.json"), "w"), indent=1)
    print(json.dumps(summ))

if __name__ == "__main__":
    main()
