#!/usr/bin/env python3
"""Attach overlapping timberland pesticide use to CAL FIRE harvest plans.

A plan is joined to CDPR survey sections whose BLM section polygons intersect
the plan boundary. Use is timberland site 30000, from the plan approval year
or 2020, whichever is later, through 2025. The same timberland outlier hold-out
is applied. Use reports have no plan number, so the join is overlap only.

Plan geometry is written by county so a phone does not load the statewide file.
Use details are written one file per plan and loaded when a plan is opened.
Raw PUR and PLSS downloads stay outside the repository.
"""
from __future__ import annotations

import argparse
import csv
import glob
import gzip
import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime

from shapely.geometry import shape
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scraper"))
from build_watersheds import fetch_operator_names, load_lookups, usable_comtrs
from geo_util import esri_rings_to_geom, geom_to_geojson, query_arcgis, simplify_geom, write_json
from timber_names import public_label

SECTION_URL = (
    "https://gis.blm.gov/caarcgis/rest/services/lands/BLM_CA_CADNSDI/FeatureServer/2"
)
MERIDIAN = {"H": "15", "M": "21", "S": "27"}
COMTRS = re.compile(r"^(\d{2})([MSH])(\d{2})([NS])(\d{2})([EW])(\d{2})$")
DATA_START = 2020
DATA_END = 2025


def section_key_from_comtrs(comtrs):
    match = COMTRS.match(str(comtrs or "").strip().upper())
    if not match:
        return ""
    meridian = MERIDIAN.get(match.group(2))
    if not meridian:
        return ""
    return "%s%s%s%s%s%s" % (
        meridian,
        match.group(3),
        match.group(4),
        match.group(5),
        match.group(6),
        match.group(7),
    )


def section_key_from_blm(plssid, section):
    text = str(plssid or "")
    # CA150020N0010E0
    match = re.match(r"^CA(\d{2})(\d{4})([NS])(\d{4})([EW])", text)
    if not match:
        return ""
    try:
        sec = "%02d" % int(str(section).strip())
    except ValueError:
        return ""
    township = "%02d" % (int(match.group(2)) // 10)
    range_ = "%02d" % (int(match.group(4)) // 10)
    return "%s%s%s%s%s%s" % (match.group(1), township, match.group(3), range_, match.group(5), sec)


def parse_day(value):
    text = str(value or "").strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d-%b-%Y", "%d-%b-%y"):
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return ""


def load_sections(cache_path):
    raw_path = os.path.join(os.path.dirname(cache_path), "sections_raw.json")
    if os.path.exists(cache_path):
        return json.load(open(cache_path))
    if os.path.exists(raw_path):
        raw = json.load(open(raw_path))
    else:
        raw = list(query_arcgis(SECTION_URL, "1=1", "PLSSID,FRSTDIVNO", page=500, geometry=True, offset_tol=0.0004))
    features = []
    for feat in raw:
        attrs = feat.get("attributes") or {}
        key = section_key_from_blm(attrs.get("PLSSID"), attrs.get("FRSTDIVNO"))
        geom = esri_rings_to_geom((feat.get("geometry") or {}).get("rings") or [])
        if not key or geom is None or geom.is_empty:
            continue
        geom = simplify_geom(geom, 0.0003)
        gj = geom_to_geojson(geom, 4)
        if not gj:
            continue
        features.append({"key": key, "geometry": gj})
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    json.dump(features, open(cache_path, "w"))
    print("sections cached", len(features), flush=True)
    return features


def held_keys():
    path = os.path.join(ROOT, "data", "timberland", "flagged_records.json")
    held = set()
    for row in json.load(open(path))["records"]:
        if row.get("site") and "cherry" in str(row.get("site")):
            continue
        held.add((int(row["year"]), str(row["use_no"]), str(row["chemical"]).upper()))
    return held


def add_record(apps, year, use, county, comtrs, grower, date, product, chemical, lbs, adjuvant):
    rec = apps.get((year, use))
    if rec is None:
        rec = {
            "year": year,
            "use": use,
            "county": county,
            "comtrs": comtrs,
            "grower": grower,
            "date": parse_day(date),
            "products": {},
            "lbs": 0.0,
        }
        apps[(year, use)] = rec
    if adjuvant or not chemical or lbs is None:
        return
    rec["lbs"] += lbs
    name = product or chemical
    rec["products"][name] = rec["products"].get(name, 0.0) + lbs


def load_timber_apps(pur_root, detail_path, held):
    apps = {}
    for year in range(2020, 2025):
        folder = os.path.join(pur_root, "pur%d" % year)
        chem, products, adjuvant = load_lookups(folder)
        for path in glob.glob(folder + "/**/udc*.txt", recursive=True):
            with open(path, encoding="latin-1", newline="") as handle:
                for row in csv.DictReader(handle):
                    if str(row.get("site_code") or "").strip() != "30000":
                        continue
                    use = str(row.get("use_no") or "").strip()
                    county = str(row.get("county_cd") or "").zfill(2)
                    comtrs = usable_comtrs(row.get("comtrs"), county)
                    prod = str(row.get("prodno") or "").strip()
                    product = products.get(prod, prod)
                    try:
                        code = str(int(float(row.get("chem_code"))))
                    except (TypeError, ValueError):
                        code = ""
                    chemical = chem.get(code, "")
                    try:
                        lbs = float(row.get("lbs_chm_used") or 0)
                    except ValueError:
                        lbs = 0.0
                    is_adj = prod in adjuvant or not code
                    if (year, use, chemical.upper()) in held:
                        continue
                    add_record(
                        apps, year, use, county, comtrs,
                        str(row.get("grower_id") or "").strip(),
                        row.get("applic_dt"), product, chemical, lbs, is_adj,
                    )
        print("loaded", year, "apps", len(apps), flush=True)
    with gzip.open(detail_path, "rt") as handle:
        for row in csv.DictReader(handle):
            if row.get("site_code") != "30000":
                continue
            use = str(row.get("use_no") or "").strip()
            chemical = (row.get("chemname") or "").strip()
            if (2025, use, chemical.upper()) in held:
                continue
            try:
                lbs = float(row.get("lbs_chm_used") or 0)
            except ValueError:
                lbs = 0.0
            add_record(
                apps, 2025, use, str(row.get("county_cd") or "").zfill(2),
                usable_comtrs(row.get("comtrs"), row.get("county_cd")),
                str(row.get("grower_id") or "").strip(),
                row.get("applic_dt"), row.get("product_name") or "",
                chemical, lbs, (row.get("adjuvant") or "").upper() == "Y",
            )
    print("loaded 2025 apps", len(apps), flush=True)
    return apps


def owner_keys(label):
    keys = set()
    for part in str(label or "").split(";"):
        text = part.strip()
        if text and text not in ("Private landowners", "Unknown"):
            keys.add(text)
    return keys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plans", default=os.path.join(ROOT, "data", "timber_harvest", "plans.geojson"))
    ap.add_argument("--pur", default="/tmp/spraymap-src/pur")
    ap.add_argument("--detail", default="/tmp/spraymap-src/pur2025/detail.csv.gz")
    ap.add_argument("--sections", default="/tmp/spraymap-src/plss/sections.json")
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "timber_harvest"))
    args = ap.parse_args()

    plans = json.load(open(args.plans))
    sections = load_sections(args.sections)
    geoms = []
    keys = []
    for item in sections:
        geom = shape(item["geometry"])
        if geom.is_empty:
            continue
        geoms.append(geom)
        keys.append(item["key"])
    tree = STRtree(geoms)

    plan_sections = {}
    for feat in plans["features"]:
        geom = shape(feat["geometry"])
        hits = set()
        for idx in tree.query(geom):
            if geoms[int(idx)].intersects(geom):
                hits.add(keys[int(idx)])
        plan_sections[feat["properties"]["plan"]] = hits
    print("plans with sections", sum(1 for v in plan_sections.values() if v), flush=True)

    apps = load_timber_apps(args.pur, args.detail, held_keys())
    names = fetch_operator_names()
    by_section = defaultdict(list)
    for rec in apps.values():
        key = section_key_from_comtrs(rec["comtrs"])
        if key and rec["lbs"] > 0:
            by_section[key].append(rec)

    use_dir = os.path.join(args.out, "use")
    county_dir = os.path.join(args.out, "plans")
    os.makedirs(use_dir, exist_ok=True)
    os.makedirs(county_dir, exist_ok=True)
    counties = defaultdict(list)
    county_use = defaultdict(dict)
    index = {}
    with_use = 0
    for feat in plans["features"]:
        props = feat["properties"]
        plan = props["plan"]
        approved = props.get("approved") or ""
        try:
            start = max(DATA_START, int(str(approved)[:4]))
        except ValueError:
            start = DATA_START
        owners = owner_keys(props.get("timber_owner"))
        rows = []
        seen = set()
        for key in plan_sections.get(plan) or []:
            for rec in by_section.get(key) or []:
                if rec["year"] < start or rec["year"] > DATA_END:
                    continue
                mark = (rec["year"], rec["use"])
                if mark in seen:
                    continue
                seen.add(mark)
                operator = public_label(names.get(rec["grower"]) or "")
                if owners and operator in owners:
                    group = "same"
                elif operator in ("", "Unknown"):
                    group = "unknown"
                else:
                    group = "other"
                product = ", ".join(sorted(rec["products"])) or "Not reported"
                rows.append({
                    "date": rec["date"] or str(rec["year"]),
                    "product": product,
                    "pounds": round(rec["lbs"], 2),
                    "operator": group,
                })
        rows.sort(key=lambda row: (row["date"], row["product"]))
        same = [row for row in rows if row["operator"] == "same"]
        other = [row for row in rows if row["operator"] != "same"]
        products = defaultdict(float)
        for row in rows:
            products[row["product"]] += row["pounds"]
        top = sorted(products.items(), key=lambda item: (-item[1], item[0]))[:3]
        summary = {
            "plan": plan,
            "data_starts": DATA_START,
            "from_year": start,
            "approved_before_data": bool(approved and approved < "2020-01-01"),
            "sections": len(plan_sections.get(plan) or []),
            "records": len(rows),
            "pounds": round(sum(row["pounds"] for row in rows), 2),
            "same_company_records": len(same),
            "same_company_pounds": round(sum(row["pounds"] for row in same), 2),
            "other_operator_records": len(other),
            "other_operator_pounds": round(sum(row["pounds"] for row in other), 2),
            "top_products": [{"product": name, "pounds": round(lbs, 2)} for name, lbs in top],
            "rows": rows,
        }
        if rows:
            with_use += 1
        county = props.get("county") or "UNK"
        county_use[county][plan] = summary
        counties[county].append(feat)
        bounds = shape(feat["geometry"]).bounds
        index[plan] = {
            "county": county,
            "bbox": [round(bounds[0], 4), round(bounds[1], 4), round(bounds[2], 4), round(bounds[3], 4)],
        }

    for county, feats in counties.items():
        write_json(os.path.join(county_dir, county + ".geojson"), {
            "type": "FeatureCollection",
            "features": feats,
        })
        write_json(os.path.join(use_dir, county + ".json"), county_use[county])
    write_json(os.path.join(args.out, "index.json"), {
        "source": "CAL FIRE Forest Practice GIS timber harvest plans, joined to CDPR timberland use by overlapping survey sections",
        "years": [DATA_START, DATA_END],
        "plans": len(index),
        "plans_with_use": with_use,
        "counties": sorted(counties),
        "index": index,
    }, compact=False)
    print("plans", len(index), "with use", with_use, "counties", len(counties), flush=True)


if __name__ == "__main__":
    main()
