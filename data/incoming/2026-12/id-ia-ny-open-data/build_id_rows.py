#!/usr/bin/env python3
"""Build Idaho staging rows for the ID/IA/NY open-data audit.

Inputs (raw pulls, not committed):
  cwma_int_chem_full.json  ISDA Idaho_CWMA_Costshare_points_Internal, action='Chemical', WGS84
  cwma_pub_chem.json       ISDA Idaho_CWMA_Costshare_points_Public, action='Chemical', WGS84
  lpo.geojson              ISDA LPO_Oden_Bay_FR_UAV_Treatment layer 1 (Treatment Areas), WGS84
Outputs:
  id_isda_cwma_chemical_noncostshare.csv   extra chemical points only in the Internal layer
  id_isda_lpo_oden_bay_uav_clearcast_2024.csv
"""
import csv, json, datetime, collections, hashlib

meta = {'OBJECTID','date_','date_freehand','cwma','cwma_freehand','costshare','costshare_freehand','priority','priority_freehand','county','county_freehand','speciestype','speciestype_freehand','species','species_freehand','sizeinfest','sizeinfest_freehand','coverclass','coverclass_freehand','action','action_freehand','vegetation','vegetation_freehand','ownership','ownership_freehand','notes','Data_Source_type','Data_Source_name','Source_FC_OID'}

def key(f):
    g = f.get("geometry") or {}
    return (round(g.get("x", 0), 5), round(g.get("y", 0), 5), f["attributes"]["date_"])

inn = json.load(open("cwma_int_chem_full.json"))
pub = json.load(open("cwma_pub_chem.json"))
pk = set(key(f) for f in pub)
spcols = [k for k in inn[0]["attributes"] if k not in meta]
extra = [f for f in inn if key(f) not in pk]
seen = set(); rows = []; dropped = 0
for f in sorted(extra, key=lambda f: f["attributes"]["OBJECTID"]):
    a = f["attributes"]
    sig_a = dict(a); sig_a.pop("OBJECTID"); sig_a.pop("Source_FC_OID", None)
    sig = (key(f), json.dumps(sig_a, sort_keys=True))
    if sig in seen:
        dropped += 1
        continue
    seen.add(sig)
    species = [k.replace("_", " ") for k in spcols if a.get(k) == "Y"]
    if not species and a.get("species"):
        species = [s.strip().replace("_", " ") for s in str(a["species"]).split(",") if s.strip()]
    cwma = a.get("cwma") or "NONE"
    st = a.get("speciestype") or "terrestrial"
    year = datetime.datetime.fromtimestamp(a["date_"] / 1000, datetime.UTC).year if a.get("date_") else None
    date = datetime.datetime.fromtimestamp(a["date_"] / 1000, datetime.UTC).date().isoformat() if a.get("date_") else None
    rp = {"cwma": cwma, "county": a.get("county"), "species": species, "priority": a.get("priority"),
          "ownership": a.get("ownership"), "speciestype": st, "costshare": a.get("costshare"),
          "treatment_date": date, "source_layer": "Idaho_CWMA_Costshare_points_Internal"}
    rows.append({
        "state_abbr": "ID", "source_key": "id_isda_cwma_chemical_noncostshare",
        "record_id": f"cwma_int_{a['OBJECTID']}", "year": year, "county": a.get("county"),
        "operator": f"ISDA CWMA \u2014 {cwma}",
        "activity": f"Chemical noxious weed treatment ({st})",
        "chemical": "Herbicide (CWMA chemical treatment)", "helicopter": "false",
        "acres": "" if a.get("sizeinfest") is None else repr(round(float(a["sizeinfest"]), 6)).rstrip("0").rstrip(".") if isinstance(a.get("sizeinfest"), float) else a.get("sizeinfest"),
        "lat": round(f["geometry"]["y"], 6), "lon": round(f["geometry"]["x"], 6),
        "raw_props": json.dumps(rp, ensure_ascii=False),
    })
cols = ["state_abbr","source_key","record_id","year","county","operator","activity","chemical","helicopter","acres","lat","lon","raw_props"]
with open("out/id_isda_cwma_chemical_noncostshare.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)
print("cwma extra", len(extra), "dropped exact dups", dropped, "staged", len(rows))
print("years", collections.Counter(r["year"] for r in rows))
print("acres sum", round(sum(float(r["acres"]) for r in rows if r["acres"] != ""), 2), "acres null", sum(1 for r in rows if r["acres"] == ""))
print("species empty", sum(1 for r in rows if not json.loads(r["raw_props"])["species"]))

# LPO Oden Bay UAV
lpo = json.load(open("lpo.geojson"))
def inside(pt, ring):
    x, y = pt; c = False
    for i in range(len(ring)):
        x1, y1 = ring[i]; x2, y2 = ring[i-1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
lrows = []
for ft in sorted(lpo["features"], key=lambda f: f["properties"]["OBJECTID"]):
    p = ft["properties"]; ring = ft["geometry"]["coordinates"][0]
    cx = sum(q[0] for q in ring[:-1]) / len(ring[:-1]); cy = sum(q[1] for q in ring[:-1]) / len(ring[:-1])
    if not inside((cx, cy), ring): cx, cy = ring[0]
    rp = {"waterbody": "Lake Pend Oreille", "bay": "Oden Bay", "product": p["Product"], "epa_reg_no": p["Product_EPA_Reg_Num"],
          "application_date": p["Application_date"], "application_method": "Drone (UAV)", "target_species": "Flowering rush",
          "area_ac_source": p["Area_AC"], "source_layer": "LPO_Oden_Bay_FR_UAV_Treatment / Treatment Areas"}
    lrows.append({"state_abbr": "ID", "source_key": "id_isda_lpo_oden_bay_uav_clearcast_2024", "record_id": f"lpo_uav_2024_{p['OBJECTID']}",
        "year": 2024, "county": "Bonner", "operator": "Idaho State Department of Agriculture (ISDA)",
        "activity": "Aquatic herbicide treatment \u2014 Lake Pend Oreille, Oden Bay (Flowering rush), drone application",
        "chemical": "Clearcast", "helicopter": "false", "acres": round(p["Area_AC"], 3),
        "lat": round(cy, 6), "lon": round(cx, 6), "raw_props": json.dumps(rp, ensure_ascii=False)})
with open("out/id_isda_lpo_oden_bay_uav_clearcast_2024.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(lrows)
print("lpo rows", len(lrows), lrows)
for fn in ["out/id_isda_cwma_chemical_noncostshare.csv", "out/id_isda_lpo_oden_bay_uav_clearcast_2024.csv"]:
    print(fn, hashlib.sha256(open(fn, "rb").read()).hexdigest())
