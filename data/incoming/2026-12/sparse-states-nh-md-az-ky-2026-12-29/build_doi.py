"""Build Arizona and Maryland DOI fuels chemical rows.

Raw pull nifc_chem.json and Census county shapefile counties_cb/ are not committed.
Set the working directory to the folder that holds those inputs.
"""
import csv, json, hashlib
from collections import Counter
from pathlib import Path
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.prepared import prep
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shp_poly import read_polys

STATEFP = {"AZ": "04", "MD": "24"}
counties = {"AZ": [], "MD": []}
state_geom = {}
for rec, rings in read_polys("counties_cb/cb_2023_us_county_20m"):
    for st, fp in STATEFP.items():
        if rec["STATEFP"] == fp:
            g = unary_union([Polygon(r).buffer(0) for r in rings if len(r) >= 4])
            counties[st].append((rec["NAME"], g, prep(g)))
for st in STATEFP:
    state_geom[st] = unary_union([g for _, g, _ in counties[st]])

def county_of(st, lat, lon):
    p = Point(lon, lat)
    for name, g, pg in counties[st]:
        if pg.contains(p):
            return name
    best, bd = None, 1e9
    for name, g, pg in counties[st]:
        dd = g.distance(p)
        if dd < bd:
            bd, best = dd, name
    return best if bd < 0.05 else ""

AG = {
    "BLM": "Bureau of Land Management",
    "NPS": "National Park Service",
    "FWS": "U.S. Fish & Wildlife Service",
    "BIA": "Bureau of Indian Affairs",
}
COLS = ["state_abbr","source_key","record_id","year","county","operator","activity","chemical","helicopter","acres","lat","lon","raw_props"]
keys = {"AZ": "az_doi_fuels_chemical", "MD": "md_doi_fuels_chemical"}
out = {"AZ": [], "MD": []}
outside = []
d = json.load(open("nifc_chem.json"))
for f in d["features"]:
    a = f["attributes"]
    st = a.get("State")
    if st not in keys or a.get("Agency") == "USFS":
        continue
    if a.get("TreatmentStatus") != "Completed":
        continue
    if not (a.get("TreatmentCategory") == "Chemical" or a.get("TreatmentType") in ("Chemical", "Herbicide", "Chemical Treatment")):
        continue
    rings = f["geometry"]["rings"]
    u = unary_union([Polygon(r).buffer(0) for r in rings if len(r) >= 4])
    c = u.centroid
    if not u.contains(c):
        c = u.representative_point()
    if not state_geom[st].contains(c) and state_geom[st].distance(c) > 0.02:
        c2 = u.representative_point()
        outside.append((st, a["OBJECTID"], round(c.y, 5), round(c.x, 5), state_geom[st].contains(c2)))
        if state_geom[st].contains(c2) or state_geom[st].distance(c2) <= 0.02:
            c = c2
    lat, lon = round(c.y, 6), round(c.x, 6)
    unit = a.get("UnitName") or ""
    rp = {
        "agency": a["Agency"],
        "category": a["TreatmentCategory"],
        "objectid": a["OBJECTID"],
        "status": a["TreatmentStatus"],
        "treatment_name": a.get("TreatmentName"),
        "type": a["TreatmentType"],
        "unit": unit,
    }
    out[st].append({
        "state_abbr": st,
        "source_key": keys[st],
        "record_id": f"{st.lower()}_doi_ift_{a['OBJECTID']}",
        "year": a["ActualCompletionFY"],
        "county": county_of(st, lat, lon),
        "operator": f"{AG[a['Agency']]} ({unit})" if unit else AG[a["Agency"]],
        "activity": f"Federal fuels treatment ({a['TreatmentType']})",
        "chemical": a["TreatmentType"],
        "helicopter": "",
        "acres": a["TreatmentAcres"],
        "lat": lat,
        "lon": lon,
        "raw_props": json.dumps(rp, sort_keys=True),
    })

import os
for st, rows in out.items():
    rows.sort(key=lambda r: r["record_id"])
    fn = f"{keys[st]}.csv"
    with open(fn, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    acres = sum(float(r["acres"] or 0) for r in rows)
    print(st, len(rows), "mapped", sum(1 for r in rows if r["lat"] != ""), "acres", round(acres, 2))
    print(" years", dict(sorted(Counter(r["year"] for r in rows).items())))
    print(" agencies", dict(Counter(r["operator"].split(" (")[0] for r in rows)))
    print(" blank county", sum(1 for r in rows if not r["county"]))
    print(" sha", hashlib.sha256(open(fn, "rb").read()).hexdigest())
print("outside", outside)
