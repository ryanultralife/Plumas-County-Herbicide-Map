#!/usr/bin/env python3
"""California HUC8 rankings for the latest full PUR year.

Latest full year in the official CDPR archive at build time is 2024.
Rankings are produced twice: herbicides only, and all pesticides.
Herbicide class follows the site's chem_class rule.
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import sys
import zipfile
from collections import defaultdict

from shapely.geometry import Point
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scraper"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
from chem_class import chem_class  # noqa: E402
from geo_util import feature_shape, load_geojson, write_json  # noqa: E402

SITE = ""
YEAR = 2024
CDPR_2024_REPORTED_AI_LBS = 179096065  # CDPR 2024 PUR annual report, applied AI pounds


def to_float(value):
    try:
        if value in (None, ""):
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def chem_code(value):
    n = to_float(value)
    return None if n is None else int(n)


def ensure_year(year, raw_dir):
    zpath = os.path.join(raw_dir, "pur%d.zip" % year)
    folder = os.path.join(raw_dir, "pur%d" % year)
    files = glob.glob(os.path.join(folder, "**", "udc*.txt"), recursive=True)
    if not files:
        os.makedirs(folder, exist_ok=True)
        with zipfile.ZipFile(zpath) as zf:
            zf.extractall(folder)
    return folder


def find_file(folder, name):
    want = name.lower()
    for path in glob.glob(os.path.join(folder, "**", "*"), recursive=True):
        if os.path.isfile(path) and os.path.basename(path).lower() == want:
            return path
    return None


def load_lookups(folder):
    chem = {}
    path = find_file(folder, "chemical.txt")
    if path:
        with open(path, encoding="latin-1", newline="") as f:
            for row in csv.DictReader(f):
                row = {(k or "").lower(): v for k, v in row.items()}
                chem[str(row.get("chem_code") or "").strip()] = (row.get("chemname") or "").strip()
    adjuvant = set()
    path = find_file(folder, "product.txt")
    if path:
        with open(path, encoding="latin-1", newline="") as f:
            for row in csv.DictReader(f):
                row = {(k or "").lower(): v for k, v in row.items()}
                if (row.get("confid_sw") or "").strip().upper() == "X":
                    adjuvant.add(str(row.get("prodno") or "").strip())
    path = find_file(folder, "prod_adjuvant.txt")
    if path:
        with open(path, encoding="latin-1", newline="") as f:
            for row in csv.DictReader(f):
                row = {(k or "").lower(): v for k, v in row.items()}
                flag = (row.get("adjuvant") or "").strip().upper()
                prod = str(row.get("prodno") or row.get("product_no") or "").strip()
                if prod and flag in ("Y", "YES", "X", "1"):
                    adjuvant.add(prod)
    return chem, adjuvant


def county_names():
    out = {}
    for region in lib.load_regions().values():
        for county in region.get("counties", []):
            out[str(county["pur"]).zfill(2)] = county["name"]
    return out


class Huc8Index:
    def __init__(self, features):
        self.geoms = []
        self.props = []
        for feat in features:
            geom = feature_shape(feat)
            if geom is None or geom.is_empty:
                continue
            self.geoms.append(geom)
            self.props.append(feat.get("properties") or {})
        self.tree = STRtree(self.geoms)

    def lookup(self, lon, lat):
        pt = Point(lon, lat)
        for idx in self.tree.query(pt):
            geom = self.geoms[int(idx)]
            if geom.contains(pt) or geom.touches(pt):
                return self.props[int(idx)]
        nearest = self.tree.nearest(pt)
        if nearest is None:
            return None
        geom = self.geoms[int(nearest)]
        if geom.distance(pt) <= 0.02:
            return self.props[int(nearest)]
        return None


def top_chems(bucket, n=3):
    items = sorted(bucket.items(), key=lambda kv: (-kv[1], kv[0]))[:n]
    return [{"chemical": name, "lbs": round(lbs, 2)} for name, lbs in items]


def rank_rows(units, key, names):
    rows = []
    ordered = sorted(units.items(), key=lambda kv: (-kv[1][key], kv[0]))
    for huc, rec in ordered:
        if rec[key] <= 0:
            continue
        county = ""
        if rec["county_lbs"]:
            county = max(rec["county_lbs"].items(), key=lambda kv: (kv[1], kv[0]))[0]
        chem_bucket = rec["herb_chems"] if key == "herb_lbs" else rec["chems"]
        rows.append({
            "rank": len(rows) + 1,
            "name": names.get(huc) or rec.get("name") or huc,
            "huc": huc,
            "main_county": county,
            "pounds": round(rec[key], 2),
            "applications": int(rec["herb_apps"] if key == "herb_lbs" else rec["apps"]),
            "top_chemicals": top_chems(chem_bucket, 3),
            "deep_link": "%s/?tab=map&layer=watersheds&scale=huc8&huc=%s" % (SITE, huc),
        })
        if len(rows) == 10:
            break
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=os.environ.get("SPRAYMAP_PUR_DIR") or os.path.join(ROOT, "data", "raw", "pur"))
    ap.add_argument("--wbd", default=os.environ.get("SPRAYMAP_WBD_DIR") or os.path.join(ROOT, "data", "watersheds"))
    ap.add_argument("--year", type=int, default=YEAR)
    args = ap.parse_args()

    folder = ensure_year(args.year, args.raw)
    chem_names, adjuvant_prod = load_lookups(folder)
    counties = county_names()
    huc8 = load_geojson(os.path.join(args.wbd, "huc8.geojson"))
    index = Huc8Index(huc8["features"])
    huc_names = {}
    for feat in huc8["features"]:
        props = feat.get("properties") or {}
        code = str(props.get("huc8") or "")
        if code:
            huc_names[code] = props.get("name") or code

    apps = {}
    for path in sorted(glob.glob(os.path.join(folder, "**", "udc*.txt"), recursive=True)):
        with open(path, encoding="latin-1", newline="") as f:
            for row in csv.DictReader(f):
                use_no = (row.get("use_no") or "").strip()
                if not use_no:
                    continue
                rec = apps.get(use_no)
                if rec is None:
                    rec = {
                        "lbs": 0.0,
                        "herb": 0.0,
                        "seen": set(),
                        "chems": defaultdict(float),
                        "comtrs": (row.get("comtrs") or "").strip().upper(),
                        "county_cd": str(row.get("county_cd") or "").zfill(2),
                    }
                    apps[use_no] = rec
                prodno = str(row.get("prodno") or "").strip()
                code = chem_code(row.get("chem_code"))
                lbs = to_float(row.get("lbs_chm_used"))
                if prodno in adjuvant_prod or code is None or code <= 0 or lbs is None:
                    continue
                mark = (code, round(lbs, 9))
                if mark in rec["seen"]:
                    continue
                rec["seen"].add(mark)
                rec["lbs"] += lbs
                name = (row.get("chemname") or "").strip() or chem_names.get(str(code), str(code))
                rec["chems"][name] += lbs
                if chem_class(name) == "herbicide":
                    rec["herb"] += lbs
        print("scanned", os.path.basename(path), "apps", len(apps), flush=True)

    statewide_lbs = 0.0
    statewide_herb = 0.0
    placed_lbs = 0.0
    placed_herb = 0.0
    unplaced_lbs = 0.0
    units = {}
    cache = {}
    for rec in apps.values():
        statewide_lbs += rec["lbs"]
        statewide_herb += rec["herb"]
        comtrs = rec["comtrs"]
        if not comtrs:
            unplaced_lbs += rec["lbs"]
            continue
        hit = cache.get(comtrs)
        if hit is None:
            lat, lon, src = lib.co_mtrs_centroid(comtrs)
            found = None
            if lat is not None and src == "cdpr":
                found = index.lookup(lon, lat)
            hit = found
            cache[comtrs] = hit
        if not hit:
            unplaced_lbs += rec["lbs"]
            continue
        huc = str(hit.get("huc8") or "")
        if not huc:
            unplaced_lbs += rec["lbs"]
            continue
        placed_lbs += rec["lbs"]
        placed_herb += rec["herb"]
        unit = units.get(huc)
        if unit is None:
            unit = {
                "name": hit.get("name") or huc_names.get(huc) or huc,
                "lbs": 0.0,
                "herb_lbs": 0.0,
                "apps": 0,
                "herb_apps": 0,
                "chems": defaultdict(float),
                "herb_chems": defaultdict(float),
                "county_lbs": defaultdict(float),
            }
            units[huc] = unit
        unit["lbs"] += rec["lbs"]
        unit["apps"] += 1
        if rec["herb"] > 0:
            unit["herb_lbs"] += rec["herb"]
            unit["herb_apps"] += 1
        county = counties.get(rec["county_cd"], rec["county_cd"])
        unit["county_lbs"][county] += rec["lbs"]
        for name, lbs in rec["chems"].items():
            unit["chems"][name] += lbs
            if chem_class(name) == "herbicide":
                unit["herb_chems"][name] += lbs

    ranking_link = SITE + "/?tab=data&view=watersheds"
    out = {
        "title": "California most-sprayed watersheds, HUC8",
        "year": args.year,
        "latest_full_year": args.year,
        "ranking_deep_link": ranking_link,
        "geography": "USGS Watershed Boundary Dataset HUC8 subbasins",
        "placement": "Each PUR record is placed by COMTRS at the official CDPR PLSS centroid. The section is assigned to the HUC8 that contains that centroid.",
        "pounds": "Sum of lbs_chm_used for chem_code > 0. Adjuvant products (confid_sw = X) are excluded.",
        "herbicide_classification": {
            "source": "SprayMap ranking herbicide list, fuller than the map colour rule",
            "rule": "An active ingredient is a herbicide when its CDPR chemical name matches the site herbicide pattern. Sulfur is classed as a fungicide. Petroleum and mineral oils are classed as adjuvants. Those high-pound groups therefore do not drive the herbicide ranking.",
        },
        "why_two_rankings": "Total pesticide pounds are dominated by sulfur, oils and fumigants. The herbicide ranking is the one to use when the question is which watersheds received the most herbicide.",
        "california_huc8_top10_all_pesticides": rank_rows(units, "lbs", huc_names),
        "california_huc8_top10_herbicides": rank_rows(units, "herb_lbs", huc_names),
        "statewide_check": {
            "cdpr_published_2024_applied_ai_lbs": CDPR_2024_REPORTED_AI_LBS,
            "cdpr_source": "https://www.cdpr.ca.gov/wp-content/uploads/2026/10/2024_pur_annual_report.pdf",
            "this_build_statewide_ai_lbs": round(statewide_lbs, 2),
            "this_build_statewide_herbicide_lbs": round(statewide_herb, 2),
            "placed_ai_lbs": round(placed_lbs, 2),
            "placed_herbicide_lbs": round(placed_herb, 2),
            "unplaced_ai_lbs": round(unplaced_lbs, 2),
            "applications": len(apps),
            "note": "CDPR's published statewide total includes reported active-ingredient pounds. This build sums lbs_chm_used for chem_code > 0 and leaves adjuvant products out. Small differences can come from later PUR corrections, duplicate ingredient lines counted once, and records with no usable section.",
        },
        "coverage_warning": "Coverage differs a lot between states. These California rankings are not a national census.",
    }
    out_dir = os.path.join(ROOT, "data", "watersheds")
    os.makedirs(out_dir, exist_ok=True)
    write_json(os.path.join(out_dir, "rankings.json"), out, compact=False)
    print(json.dumps({
        "statewide_ai_lbs": out["statewide_check"]["this_build_statewide_ai_lbs"],
        "statewide_herbicide_lbs": out["statewide_check"]["this_build_statewide_herbicide_lbs"],
        "top_all": out["california_huc8_top10_all_pesticides"][:3],
        "top_herb": out["california_huc8_top10_herbicides"][:3],
    }, indent=2), flush=True)


if __name__ == "__main__":
    main()
