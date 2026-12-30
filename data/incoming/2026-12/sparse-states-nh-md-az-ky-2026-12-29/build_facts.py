"""Build pre-2020 USFS FACTS completed chemical rows for New Hampshire, Arizona and Kentucky.

Raw pulls facts_NH.json, facts_AZ.json and facts_KY.json are not committed.
"""
import json, csv, hashlib, collections, datetime as dt
from pathlib import Path
from shapely.geometry import Polygon
from shapely.ops import unary_union

OUT = Path(__file__).resolve().parent
OUT.mkdir(exist_ok=True)
COLS = ["state_abbr","source_key","record_id","year","county","operator","activity","chemical","helicopter","acres","lat","lon","raw_props"]

BOUNDS = {
    "NH": (42.6, 45.4, -72.6, -70.5),
    "AZ": (31.2, 37.1, -115.0, -108.9),
    "KY": (36.4, 39.2, -89.6, -81.9),
}
GROUND = {"Backpack sprayer", "Hand sprayer", "Injector", "Hack and squirt", "Mobile ground sprayer", "Cut and Daub", "Hand spreader", "Spreader", "Livestock Sprayer"}

def utcdate(ms):
    return dt.datetime.fromtimestamp(ms/1000, dt.timezone.utc).date().isoformat() if ms is not None else None

def centroid(f):
    g = f.get("geometry")
    if not g or not g.get("rings"):
        return None
    polys = []
    for r in g["rings"]:
        if len(r) >= 4:
            try:
                polys.append(Polygon(r).buffer(0))
            except Exception:
                pass
    if not polys:
        return None
    u = unary_union(polys)
    if u.is_empty:
        return None
    c = u.centroid
    if not u.contains(c):
        c = u.representative_point()
    return round(c.y, 6), round(c.x, 6)

def inside(st, lat, lon):
    b = BOUNDS[st]
    return lat is not None and lon is not None and b[0] <= lat <= b[1] and b[2] <= lon <= b[3]

def helicopter(eq):
    if not eq or eq == "NA":
        return ""
    if "Aerial" in eq or "Helicopter" in eq:
        return "true"
    if eq in GROUND:
        return "false"
    return ""

excluded = []
summary = {}
for st in ["NH", "AZ", "KY"]:
    key = f"{st.lower()}_usfs_facts_chem_completed_pre2020"
    rows_in = json.load(open(f"facts_{st}.json"))
    out = []
    fixes = 0
    dropped_coord = 0
    for f in rows_in:
        a = f["attributes"]
        y = a.get("fiscal_year_completed")
        if not y or y >= 2020:
            continue
        if "Chemical" not in (a.get("method") or ""):
            continue
        ac = a.get("nbr_units_accomplished")
        if ac is None or ac <= 0:
            excluded.append({"state": st, "objectid": a["objectid"], "year": y, "reason": "completed year recorded but acres accomplished is zero", "name": a.get("name"), "planned": a.get("nbr_units_planned")})
            continue
        lat, lon = a.get("latitude"), a.get("longitude")
        note = None
        if lat is None or lon is None:
            lat = lon = None
            note = "no coordinates in source"
        elif not inside(st, lat, lon):
            c = centroid(f)
            if c and inside(st, c[0], c[1]):
                note = "source coordinate %s, %s is outside the state; polygon point inside the state used" % (a.get("latitude"), a.get("longitude"))
                lat, lon = c
                fixes += 1
            else:
                note = "source coordinate %s, %s is outside the state and no polygon point inside the state was available; not used" % (a.get("latitude"), a.get("longitude"))
                lat = lon = None
                dropped_coord += 1
        rp = {
            "objectid": a["objectid"],
            "facts_id": a.get("facts_id"),
            "suid": a.get("suid"),
            "method": a.get("method"),
            "equipment": a.get("equipment"),
            "activity_code": a.get("activity_code"),
            "admin_forest": a.get("admin_forest"),
            "admin_district": a.get("admin_district"),
            "ownership": a.get("ownership"),
            "date_completed": utcdate(a.get("date_completed")),
            "units": a.get("nbr_units_accomplished"),
            "uom": a.get("uom"),
            "reported_acres_accomplished": a.get("nbr_units_accomplished"),
            "site_nbr_of_units": a.get("site_nbr_of_units"),
            "gis_acres": a.get("gis_acres"),
            "acres_basis": "FACTS acres accomplished, reported value",
            "has_polygon": bool(f.get("geometry")),
            "name": a.get("name"),
        }
        if note:
            rp["coordinate_note"] = note
        out.append({
            "state_abbr": st,
            "source_key": key,
            "record_id": f"{key}_{a['objectid']}",
            "year": y,
            "county": a.get("county_name") or "",
            "operator": f"USFS — {a.get('admin_forest')}",
            "activity": a.get("activity") or "",
            "chemical": "Herbicide / Chemical (USFS FACTS)",
            "helicopter": helicopter(a.get("equipment")),
            "acres": ac,
            "lat": "" if lat is None else lat,
            "lon": "" if lon is None else lon,
            "raw_props": json.dumps(rp, sort_keys=True, ensure_ascii=False),
        })
    out.sort(key=lambda r: r["record_id"])
    ids = [r["record_id"] for r in out]
    assert len(ids) == len(set(ids))
    fn = OUT / f"{key}.csv"
    with open(fn, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)
    mapped = sum(1 for r in out if r["lat"] != "")
    summary[st] = {
        "rows": len(out),
        "mapped": mapped,
        "acres": round(sum(float(r["acres"]) for r in out), 1),
        "years": [min(r["year"] for r in out), max(r["year"] for r in out)],
        "fixes": fixes,
        "dropped_coord": dropped_coord,
        "sha256": hashlib.sha256(fn.read_bytes()).hexdigest(),
        "helicopter": dict(collections.Counter(r["helicopter"] or "null" for r in out)),
        "blank_county": sum(1 for r in out if not r["county"]),
    }
print(json.dumps(summary, indent=2))
print("excluded", json.dumps(excluded, indent=2))
