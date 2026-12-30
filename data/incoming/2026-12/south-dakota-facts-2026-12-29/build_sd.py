"""Build screened South Dakota pre-FY2020 FACTS rows.

Raw pull facts_SD.json is not committed.
"""
import json, csv, hashlib, collections, datetime as dt
from pathlib import Path

rows = json.load(open(Path(__file__).resolve().parent / "facts_SD.json"))
pre = []
for f in rows:
    a = f["attributes"]
    y = a.get("fiscal_year_completed")
    if y and y < 2020 and "Chemical" in (a.get("method") or ""):
        pre.append(a)

excluded = []
excluded_ids = set()

def exclude(a, reason):
    if a["objectid"] in excluded_ids:
        return
    excluded_ids.add(a["objectid"])
    excluded.append({
        "state_abbr": "SD",
        "objectid": a["objectid"],
        "fiscal_year_completed": a.get("fiscal_year_completed"),
        "name": a.get("name") or "",
        "activity": a.get("activity") or "",
        "method": a.get("method") or "",
        "acres_accomplished": a.get("nbr_units_accomplished"),
        "site_nbr_of_units": a.get("site_nbr_of_units"),
        "gis_acres": a.get("gis_acres"),
        "reason": reason,
    })

for a in pre:
    nm = ((a.get("name") or "") + " " + (a.get("treatment_name") or "")).upper()
    if "DUP" in nm:
        exclude(a, "treatment name says duplicate acres")
    ac = a.get("nbr_units_accomplished")
    if ac is None or ac <= 0:
        exclude(a, "completed year recorded but acres accomplished is zero")
    if a.get("activity") == "Invasives - Treatment Activity Monitoring":
        exclude(a, "activity is treatment monitoring, not a confirmed application")
    if a["objectid"] == 59046:
        exclude(a, "WALL FLEA DUST CONTROL: 10,350 acres accomplished but site units are 1,600, no GIS acres and no coordinates; not confirmed")

# implausible acreage: accomplished at least 5 times the site units, and site units are small relative to the reported acres
for a in pre:
    if a["objectid"] in excluded_ids:
        continue
    ac = a.get("nbr_units_accomplished") or 0
    site = a.get("site_nbr_of_units")
    gis = a.get("gis_acres")
    if site and site > 0 and ac >= 10 and ac / site >= 5:
        # if GIS acres agrees with accomplished, site units alone are not enough
        if gis and gis > 0 and ac / gis < 3:
            continue
        exclude(a, f"reported acres {ac} are {round(ac/site,1)} times site units {site}; acreage not reliable")

# exact duplicates: same suid, completion date, acres, activity
groups = collections.defaultdict(list)
for a in pre:
    if a["objectid"] in excluded_ids:
        continue
    groups[(a.get("suid"), a.get("date_completed"), a.get("nbr_units_accomplished"), a.get("activity"))].append(a)
for v in groups.values():
    if len(v) < 2:
        continue
    equips = {a.get("equipment") for a in v}
    if len(equips) > 1:
        # different equipment, not confirmed duplicate
        continue
    ranked = sorted(v, key=lambda a: a["objectid"])
    for a in ranked[1:]:
        exclude(a, f"duplicate of objectid {ranked[0]['objectid']}: same subunit, completion date, acres and activity")

# Range Control copy of an Invasives row with same subunit, year, acres and name
by = collections.defaultdict(list)
for a in pre:
    by[(a.get("suid"), a.get("fiscal_year_completed"), a.get("nbr_units_accomplished"), a.get("name"))].append(a)
for v in by.values():
    inv = [a for a in v if a["activity"] == "Invasives - Pesticide Application"]
    rng = [a for a in v if a["activity"] == "Range Control Vegetation"]
    if inv and rng:
        for a in rng:
            exclude(a, f"same subunit, year, acres and name as invasive treatment objectid {inv[0]['objectid']}, recorded again as range control")

kept = [a for a in pre if a["objectid"] not in excluded_ids]
print("pre", len(pre), "kept", len(kept), "excluded", len(excluded))
print(collections.Counter(e["reason"].split(":")[0].split(";")[0][:70] for e in excluded))

GROUND = {"Backpack sprayer", "Hand sprayer", "Injector", "Hack and squirt", "Mobile ground sprayer", "Cut and Daub", "Hand spreader", "Spreader", "Livestock Sprayer"}

def utcdate(ms):
    return dt.datetime.fromtimestamp(ms/1000, dt.timezone.utc).date().isoformat() if ms is not None else None

def helicopter(eq):
    if not eq or eq == "NA":
        return ""
    if "Aerial" in eq or "Helicopter" in eq:
        return "true"
    if eq in GROUND:
        return "false"
    return ""

def chemical_label(activity):
    if activity in ("Insect Prevention", "Insect Control"):
        return "Insecticide / Chemical (USFS FACTS)"
    if activity == "Disease Control":
        return "Fungicide / Chemical (USFS FACTS)"
    return "Herbicide / Chemical (USFS FACTS)"

key = "sd_usfs_facts_chem_completed_pre2020"
COLS = ["state_abbr","source_key","record_id","year","county","operator","activity","chemical","helicopter","acres","lat","lon","raw_props"]
out = []
b = (42.4, 46.0, -104.1, -96.4)
for a in kept:
    lat, lon = a.get("latitude"), a.get("longitude")
    note = None
    if lat is None or lon is None:
        lat = lon = None
        note = "no coordinates in source"
    elif not (b[0] <= lat <= b[1] and b[2] <= lon <= b[3]):
        note = "source coordinate outside South Dakota; not used"
        lat = lon = None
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
        "name": a.get("name"),
    }
    if note:
        rp["coordinate_note"] = note
    out.append({
        "state_abbr": "SD",
        "source_key": key,
        "record_id": f"{key}_{a['objectid']}",
        "year": a["fiscal_year_completed"],
        "county": a.get("county_name") or "",
        "operator": f"USFS — {a.get('admin_forest')}",
        "activity": a.get("activity") or "",
        "chemical": chemical_label(a.get("activity")),
        "helicopter": helicopter(a.get("equipment")),
        "acres": a.get("nbr_units_accomplished"),
        "lat": "" if lat is None else lat,
        "lon": "" if lon is None else lon,
        "raw_props": json.dumps(rp, sort_keys=True, ensure_ascii=False),
    })
out.sort(key=lambda r: r["record_id"])
outdir = Path(__file__).resolve().parent
outdir.mkdir(exist_ok=True)
fn = outdir / f"{key}.csv"
with fn.open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS, lineterminator="\n")
    w.writeheader(); w.writerows(out)
ex = outdir / "sd-facts-excluded.csv"
excluded.sort(key=lambda e: int(e["objectid"]))
with ex.open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(excluded[0]), lineterminator="\n")
    w.writeheader(); w.writerows(excluded)
mapped = sum(1 for r in out if r["lat"] != "")
print("mapped", mapped, "acres", round(sum(float(r["acres"]) for r in out),1), "years", min(r["year"] for r in out), max(r["year"] for r in out))
print("chemical", collections.Counter(r["chemical"] for r in out))
print("activity", collections.Counter(r["activity"] for r in out))
print("sha", hashlib.sha256(fn.read_bytes()).hexdigest())
print("excluded reasons:")
for reason, n in collections.Counter(e["reason"] for e in excluded).most_common():
    print(n, reason)
