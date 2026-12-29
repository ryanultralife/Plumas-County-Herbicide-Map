#!/usr/bin/env python3
"""Normalize the Forest Preserve District of Will County invasive species control GIS release.

Usage:
  python3 normalize_will_county_forest_preserve_il.py INTAKE_DIR SOURCE26_JSON HERBICIDE_LIST_CSV

INTAKE_DIR holds the four InvasiveSpeciesControl_*.zip shapefiles.
SOURCE26_JSON is a list of the rows already staged as source 26
(il_fpdwc_invasive_plant_herbicide):
  [record_id, year, chemical, lat, lon, PreserveName, ControlMethod, Species_1, Herbicide1_Rate]
HERBICIDE_LIST_CSV is HerbicideList.xls saved as CSV.

Needs pyshp, shapely, pyproj, numpy and scipy.
The Notes field is read only to set flags and is never written.
"""
import collections
import csv
import hashlib
import io
import json
import os
import re
import sys
import zipfile

import numpy as np
import shapefile
from pyproj import Transformer
from scipy.spatial import cKDTree
from shapely.geometry import Point, shape
from shapely.strtree import STRtree

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_KEY = "il_fpdwc_invasive_species_control_foia_2020_2026"
OPERATOR = "Forest Preserve District of Will County"
LAYERS = ["InvasiveSpeciesControl_PLY", "InvasiveSpeciesControl_PLY_2026",
          "InvasiveSpeciesControl_PTS", "InvasiveSpeciesControl_PTS_2026"]
TO_WGS = Transformer.from_crs(3435, 4326, always_xy=True)
FROM_WGS = Transformer.from_crs(4326, 3435, always_xy=True)
STAGE_COLS = ["state_abbr", "source_key", "record_id", "year", "county", "operator", "activity",
              "chemical", "helicopter", "acres", "lat", "lon", "raw_props"]
MECHANICAL = {"Mow", "Weed Whip", "Hand Pull", "Base Clip", "Hay (Mow + Bale)"}
CHEMICAL_METHODS = {"Spot Spray - Foliar", "Basal Bark", "Wick Application", "Wick - Hand", "Wick - Bar",
                    "Broadcast Spray", "Aquatic Injection"}
LIST_ALIAS = {"AquaNeat": "Aquaneat", "Clethodim": "Clethodim 2EC", "Razor-Pro": "Razor Pro",
              "Flumigard": "Alligare Flumigard"}
GENERIC_AI = {"Glyphosate - Aquatic": "Glyphosate", "Glyphosate - Non-Aquatic": "Glyphosate",
              "Roundup": "Glyphosate"}
REFERS_TO_POLYGON = re.compile(r"(see|included in)\b.*polygon", re.I)
DRONE = re.compile(r"drone (spray|treatment|application)", re.I)
INCLUDES_POINTS = re.compile(r"surrounding pts included|includes nearby points|include scatter pts|points also taken", re.I)


def num(v):
    if v is None:
        return ""
    return ("%.4f" % v).rstrip("0").rstrip(".")


def read_layer(intake, name):
    path = os.path.join(intake, name + ".zip")
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    z = zipfile.ZipFile(path)
    r = shapefile.Reader(shp=io.BytesIO(z.read(name + ".shp")), dbf=io.BytesIO(z.read(name + ".dbf")),
                         shx=io.BytesIO(z.read(name + ".shx")), encodingErrors="replace")
    poly = "_PLY" in name
    out = []
    for i, sr in enumerate(r.iterShapeRecords()):
        d = sr.record.as_dict()
        out.append({
            "layer": name, "fid": i, "kind": "polygon" if poly else "point",
            "geom": shape(sr.shape.__geo_interface__),
            "year": d["Year"], "date": d["Date"],
            "preserve": d["PreserveNa"] if poly else d["Preserve_N"],
            "category": d.get("ControlCat", d.get("Control_Ca", "")),
            "method": d["ControlMet"] if poly else d["Control_Me"],
            "work_by": d["Work_Perfo"], "hours": d["Person_Hou"],
            "species": d["Species_1"] if poly else d["Scientific"],
            "species2": d.get("Species2", ""), "common": d["CommonName"], "group": d["SpeciesGro"],
            "herbicide": d["Herbicide1"], "rate": d["Herbicid_1"],
            "amount": d["Gal_Herbic"] if poly else d["Ounces_Her"],
            "unit": "gal" if poly else "oz",
            "acres": d["Acres"] if poly else None,
            "plants": None if poly else d["NumberPlan"],
            "notes": d["Notes"],
        })
    return out, sha


def has_herb(f):
    return f["herbicide"] not in ("", "n/a")


def date_year(f):
    return f["date"].year if f["date"] else None


def match_source26(polys, existing):
    """Return {existing index: (polygon index, basis)}."""
    cent = np.array([(f["geom"].centroid.x, f["geom"].centroid.y) for f in polys])
    tree = cKDTree(cent)
    pts = [Point(FROM_WGS.transform(e[4], e[3])) for e in existing]

    def rate(e):
        try:
            return float(e[8] or 0)
        except ValueError:
            return None

    pairs = []
    for j, e in enumerate(existing):
        p = pts[j]
        for k in tree.query_ball_point((p.x, p.y), 15):
            f = polys[k]
            if date_year(f) != e[1]:
                continue
            same = [f["method"] == (e[6] or ""), f["species"] == (e[7] or ""), f["rate"] == rate(e),
                    f["preserve"] == (e[5] or "")]
            if f["herbicide"] == e[2] and sum(same) >= 2:
                score = 10 + sum(same)
            elif same[0] and same[1] and same[3]:
                score = sum(same)  # same footprint, herbicide edited since the public pull
            else:
                continue
            dist = float(np.hypot(cent[k, 0] - p.x, cent[k, 1] - p.y))
            pairs.append((-score, dist, j, k))
    pairs.sort()
    found, used = {}, set()
    for s, _, j, k in pairs:
        if j in found or k in used:
            continue
        found[j] = (k, "same centroid" if -s >= 10 else "same centroid, herbicide changed")
        used.add(k)

    strtree = STRtree([f["geom"] for f in polys])
    for j, e in enumerate(existing):
        if j in found:
            continue
        p = pts[j]
        hits = []
        for k in strtree.query(p.buffer(50)):
            k = int(k)
            f = polys[k]
            if (f["herbicide"] == e[2] and date_year(f) == e[1] and f["method"] == (e[6] or "")
                    and f["species"] == (e[7] or "") and f["geom"].distance(p) <= 50):
                hits.append((f["geom"].distance(p), k))
        if hits:
            k = min(hits)[1]
            found[j] = (k, "inside merged polygon" if k not in used else "duplicate of a matched source 26 row")
    return found


def write_csv(name, cols, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    intake, existing_path, list_path = sys.argv[1:4]
    existing = json.load(open(existing_path))
    layers, shas = {}, {}
    for name in LAYERS:
        layers[name], shas[name + ".zip"] = read_layer(intake, name)
    polys = layers[LAYERS[0]] + layers[LAYERS[1]]
    points = layers[LAYERS[2]] + layers[LAYERS[3]]

    herb_list = []
    seen = set()
    for row in csv.DictReader(open(list_path, encoding="utf-8")):
        key = (row["Herbicide Name"], row["Active Ingredient"], row["EPA Registration Number"])
        if key in seen:
            continue
        seen.add(key)
        herb_list.append({"herbicide_name": key[0], "active_ingredient": key[1], "epa_reg_no_as_listed": key[2],
                          "flag": "same number as Tribune (diquat); not used" if key[0] == "Tahoe 3A" else ""})
    by_name = {h["herbicide_name"]: h for h in herb_list}

    matches = match_source26(polys, existing)
    covered = collections.defaultdict(list)
    for j, (k, basis) in matches.items():
        covered[k].append((existing[j][0], basis))

    by_date = collections.defaultdict(list)
    includes = set()
    for f in polys:
        if has_herb(f) and f["date"]:
            by_date[(f["date"], f["herbicide"])].append(f)
            if INCLUDES_POINTS.search(f["notes"]):
                includes.add((f["date"], f["preserve"], f["herbicide"]))

    repeats = collections.Counter((f["kind"], f["date"], f["preserve"], f["herbicide"], f["amount"])
                                  for f in polys + points if has_herb(f) and f["amount"] > 0)

    staged, overlap, excluded = [], [], []
    reasons = collections.Counter()
    seen_feat = {}

    def exclude(f, why):
        reasons[why] += 1
        excluded.append({"layer": f["layer"], "fid": f["fid"], "year": f["year"],
                         "date": f["date"].isoformat() if f["date"] else "", "preserve": f["preserve"],
                         "control_method": f["method"], "herbicide": f["herbicide"],
                         "amount_as_recorded": num(f["amount"]), "amount_unit": f["unit"], "reason": why})

    for k, f in enumerate(polys + points):
        if f["kind"] == "polygon" and k in covered:
            ids = sorted(covered[k])
            overlap.append({
                "layer": f["layer"], "fid": f["fid"], "source26_record_ids": ";".join(i for i, _ in ids),
                "match_basis": ids[0][1], "date": f["date"].isoformat() if f["date"] else "",
                "preserve": f["preserve"], "control_method": f["method"], "work_performed_by": f["work_by"],
                "herbicide": f["herbicide"], "herbicide_rate": num(f["rate"]),
                "gal_herbic_as_recorded": num(f["amount"]), "polygon_acres": num(f["acres"]),
                "amount_in_totals": "no",
                "flag": "6,850 repeated on three 2025-07-23 polygons; clarification requested"
                        if f["amount"] == 6850 else
                        ("drone application noted" if DRONE.search(f["notes"]) and "will be used" not in f["notes"] else ""),
            })
            continue
        if not has_herb(f):
            if f["amount"] > 0 or f["method"] in CHEMICAL_METHODS:
                exclude(f, "no herbicide named")
            else:
                exclude(f, "mechanical or no herbicide")
            continue
        if re.search(r"no herbicide applie?s yet", f["notes"], re.I):
            exclude(f, "note says no herbicide applied yet")
            continue
        if f["notes"].strip().lower() == "in progress" and f["amount"] == 0:
            exclude(f, "in progress with no amount")
            continue
        key = (f["kind"], f["geom"].wkb, f["date"], f["herbicide"], f["method"], f["species"], f["rate"], f["amount"])
        if key in seen_feat:
            exclude(f, "duplicate feature")
            continue
        seen_feat[key] = f["fid"]
        if f["kind"] == "point":
            if any(p["geom"].distance(f["geom"]) < 1 for p in by_date.get((f["date"], f["herbicide"]), [])):
                exclude(f, "point inside same-day polygon with same herbicide")
                continue
            if REFERS_TO_POLYGON.search(f["notes"]):
                exclude(f, "point note refers to a polygon's totals")
                continue
            if f["amount"] == 0 and (f["date"], f["preserve"], f["herbicide"]) in includes:
                exclude(f, "same-day polygon note says it includes the points")
                continue

        c = f["geom"].centroid
        lon, lat = TO_WGS.transform(c.x, c.y)
        flags = []
        if f["method"] in MECHANICAL:
            flags.append("mechanical method with herbicide listed")
        if not f["date"]:
            flags.append("no date")
        elif f["date"].year != f["year"]:
            flags.append("date year differs from Year")
        if f["amount"] > 0 and repeats[(f["kind"], f["date"], f["preserve"], f["herbicide"], f["amount"])] > 1:
            flags.append("same amount on other features that day")
        if f["notes"].strip().lower() == "duplicate entry?":
            flags.append("source note questions whether this is a duplicate")
        mapped = 41.15 < lat < 41.9 and -88.4 < lon < -87.5
        if not mapped:
            flags.append("geometry falls far outside the named preserve, not mapped")
        listed = by_name.get(LIST_ALIAS.get(f["herbicide"], f["herbicide"]))
        props = {
            "layer": f["layer"], "fid": f["fid"], "feature": f["kind"],
            "date": f["date"].isoformat() if f["date"] else None,
            "PreserveName": f["preserve"], "ControlMethod": f["method"],
            "WorkPerformedBy": f["work_by"], "PersonHours": f["hours"] or None,
            "Species_1": f["species"], "Species2": f["species2"], "Herbicide1_Rate": f["rate"],
            "amount_as_recorded": round(f["amount"], 4) if f["amount"] else None,
            "amount_unit": f["unit"] if f["amount"] else None,
            "amounts_in_totals": False,
            "active_ingredient": listed["active_ingredient"] if listed else GENERIC_AI.get(f["herbicide"]),
            "epa_reg_no": listed["epa_reg_no_as_listed"] if listed else None,
        }
        if f["kind"] == "polygon":
            props["polygon_acres"] = round(f["acres"], 4)
        else:
            props["NumberPlants"] = f["plants"] or None
        if flags:
            props["flags"] = "; ".join(flags)
        props = {a: b for a, b in props.items() if b not in ("", None)}
        tag = ("ply" if f["kind"] == "polygon" else "pts") + ("26" if f["layer"].endswith("2026") else "")
        staged.append({
            "state_abbr": "IL", "source_key": SOURCE_KEY, "record_id": f"il_fpdwc_foia_{tag}_{f['fid']}",
            "year": f["year"], "county": "Will", "operator": OPERATOR,
            "activity": f"Invasive plant herbicide treatment ({f['method'] or 'method not recorded'})",
            "chemical": f["herbicide"], "helicopter": "false", "acres": "",
            "lat": f"{lat:.6f}" if mapped else "", "lon": f"{lon:.6f}" if mapped else "",
            "raw_props": json.dumps(props, separators=(",", ":"), ensure_ascii=False),
        })

    write_csv("will-il-staged-rows.csv", STAGE_COLS, staged)
    write_csv("will-il-source26-overlap.csv", list(overlap[0]), overlap)
    write_csv("will-il-excluded.csv", list(excluded[0]), excluded)
    write_csv("will-il-herbicide-list.csv", list(herb_list[0]), herb_list)
    unmatched = [{"source26_record_id": e[0], "year": e[1] or "", "herbicide": e[2], "preserve": e[5] or "",
                  "control_method": e[6] or "", "lat": e[3], "lon": e[4]}
                 for j, e in enumerate(existing) if j not in matches]
    write_csv("will-il-source26-unmatched.csv", list(unmatched[0]), unmatched)

    kinds = collections.Counter(json.loads(r["raw_props"])["feature"] for r in staged)
    summary = {
        "tracker_id": "il-will-county-forest-preserve-herbicide",
        "input_sha256": shas,
        "features": {n: len(v) for n, v in layers.items()},
        "source26_rows": len(existing),
        "source26_rows_matched": len(matches),
        "source26_match_basis": dict(collections.Counter(b for _, b in matches.values())),
        "polygons_already_in_source26": len(overlap),
        "excluded": dict(reasons),
        "staging_source_id": 178, "staging_source_key": SOURCE_KEY, "loaded_to_staging": True, "illinois_page_changed": True, "illinois_state_local_records": 19244,
        "staged_rows": len(staged),
        "staged_by_feature": dict(kinds),
        "staged_by_year": dict(sorted(collections.Counter(r["year"] for r in staged).items())),
        "mapped_rows": sum(1 for r in staged if r["lat"]),
    }
    json.dump(summary, open(os.path.join(HERE, "normalize_summary.json"), "w"), indent=2)
    open(os.path.join(HERE, "normalize_summary.json"), "a").write("\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
