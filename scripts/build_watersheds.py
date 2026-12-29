#!/usr/bin/env python3
"""Build static watershed totals from official CDPR PUR archives.

California pounds are NOT taken from the live applications table. Each PUR
record is placed at the official CDPR PLSS centroid for its COMTRS section,
then assigned to the USGS WBD unit that contains that centroid.

A PLSS section is about one square mile and can cross a watershed line.
The whole section is assigned to the watershed that contains the official
section centroid. Sections whose sampled neighbourhood falls in more than
one HUC12 are flagged as straddling.

County-level-only records, including USGS county estimates, stay out of
watershed totals.
"""
from __future__ import annotations

import argparse
import csv
import glob
import gzip
import io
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
from geo_util import almost_degree_metres, feature_shape, load_geojson, write_json  # noqa: E402

YEARS_AVAILABLE = [2020, 2021, 2022, 2023, 2024]
TIMBER_SITE = "30000"
COUNTY_NAMES = {}


def load_county_names():
    if COUNTY_NAMES:
        return COUNTY_NAMES
    regions = lib.load_regions()
    for region in regions.values():
        for county in region.get("counties", []):
            COUNTY_NAMES[str(county["pur"]).zfill(2)] = county["name"]
    return COUNTY_NAMES


def to_float(value):
    try:
        if value in (None, ""):
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def chem_code(value):
    n = to_float(value)
    if n is None:
        return None
    return int(n)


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
    adjuvant_prod = set()
    path = find_file(folder, "product.txt")
    if path:
        with open(path, encoding="latin-1", newline="") as f:
            for row in csv.DictReader(f):
                row = {(k or "").lower(): v for k, v in row.items()}
                if (row.get("confid_sw") or "").strip().upper() == "X":
                    adjuvant_prod.add(str(row.get("prodno") or "").strip())
    path = find_file(folder, "prod_adjuvant.txt")
    if path:
        with open(path, encoding="latin-1", newline="") as f:
            for row in csv.DictReader(f):
                row = {(k or "").lower(): v for k, v in row.items()}
                flag = (row.get("adjuvant") or "").strip().upper()
                prod = str(row.get("prodno") or "").strip()
                if prod and flag in ("Y", "YES", "X", "1"):
                    adjuvant_prod.add(prod)
    sites = {}
    path = find_file(folder, "site.txt") or find_file(folder, "pur_site.txt")
    if path:
        with open(path, encoding="latin-1", newline="") as f:
            for row in csv.DictReader(f):
                row = {(k or "").lower(): v for k, v in row.items()}
                sites[str(row.get("site_code") or "").strip()] = (row.get("site_name") or "").strip()
    return chem, adjuvant_prod, sites


def udc_files(folder):
    files = []
    for path in glob.glob(os.path.join(folder, "**", "udc*.txt"), recursive=True):
        files.append(path)
    return sorted(files)


def ensure_year(year, raw_dir):
    zpath = os.path.join(raw_dir, "pur%d.zip" % year)
    folder = os.path.join(raw_dir, "pur%d" % year)
    if not os.path.isdir(folder) or not udc_files(folder):
        if not os.path.exists(zpath):
            raise FileNotFoundError(zpath)
        os.makedirs(folder, exist_ok=True)
        with zipfile.ZipFile(zpath) as zf:
            zf.extractall(folder)
    return folder


class Index:
    def __init__(self, features, key):
        self.key = key
        self.geoms = []
        self.props = []
        for feat in features:
            geom = feature_shape(feat)
            if geom is None or geom.is_empty:
                continue
            self.geoms.append(geom)
            self.props.append(feat.get("properties") or {})
        self.tree = STRtree(self.geoms) if self.geoms else None

    def lookup(self, lon, lat):
        if not self.tree:
            return None
        pt = Point(lon, lat)
        hits = self.tree.query(pt)
        for idx in hits:
            geom = self.geoms[int(idx)]
            if geom.contains(pt) or geom.touches(pt):
                return self.props[int(idx)]
        # nearest fallback within ~2 km for shoreline centroids
        nearest = self.tree.nearest(pt)
        if nearest is None:
            return None
        geom = self.geoms[int(nearest)]
        if geom.distance(pt) <= 0.02:
            return self.props[int(nearest)]
        return None


def straddles(huc12_index, lon, lat):
    dlat, dlon = almost_degree_metres(lat, 800)
    codes = set()
    for ddx, ddy in ((0, 0), (dlon, dlat), (dlon, -dlat), (-dlon, dlat), (-dlon, -dlat)):
        hit = huc12_index.lookup(lon + ddx, lat + ddy)
        if hit and hit.get("huc12"):
            codes.add(hit["huc12"])
    return len(codes) > 1


def add_amount(bucket, key, lbs, apps=1):
    rec = bucket[key]
    rec[0] += lbs
    rec[1] += apps


def process_year(year, folder, plss, indexes, coverage, timber_rows, chem_names):
    chem, adjuvant_prod, sites = load_lookups(folder)
    chem_names.update(chem)
    counties = load_county_names()
    # use_no -> application accumulator
    apps = {}
    n_lines = 0
    for path in udc_files(folder):
        with open(path, encoding="latin-1", newline="") as f:
            for row in csv.DictReader(f):
                n_lines += 1
                use_no = (row.get("use_no") or "").strip()
                if not use_no:
                    coverage["lines_missing_use_no"] += 1
                    continue
                rec = apps.get(use_no)
                if rec is None:
                    rec = {
                        "lbs": 0.0,
                        "adj_lbs": 0.0,
                        "seen": set(),
                        "adj_seen": set(),
                        "comtrs": (row.get("comtrs") or "").strip().upper(),
                        "county_cd": str(row.get("county_cd") or "").zfill(2),
                        "site_code": str(row.get("site_code") or "").strip(),
                        "grower_id": (row.get("grower_id") or "").strip(),
                        "chems": defaultdict(float),
                    }
                    apps[use_no] = rec
                prodno = str(row.get("prodno") or "").strip()
                code = chem_code(row.get("chem_code"))
                lbs = to_float(row.get("lbs_chm_used"))
                if prodno in adjuvant_prod or code is None or code <= 0:
                    # Adjuvant / confidential formulations: keep product pounds
                    # out of pesticide totals. Count product weight once.
                    prd = to_float(row.get("lbs_prd_used")) or 0.0
                    mark = (prodno, round(prd, 6))
                    if prodno in adjuvant_prod and mark not in rec["adj_seen"]:
                        rec["adj_seen"].add(mark)
                        rec["adj_lbs"] += prd
                    continue
                if lbs is None:
                    continue
                mark = (code, round(lbs, 9))
                if mark in rec["seen"]:
                    continue
                rec["seen"].add(mark)
                rec["lbs"] += lbs
                rec["chems"][code] += lbs
        print("  scanned", os.path.basename(path), "lines", n_lines, "apps", len(apps), flush=True)

    huc12 = indexes["huc12"]
    placed_cache = {}
    year_cov = coverage["years"].setdefault(str(year), defaultdict(float))

    for use_no, rec in apps.items():
        lbs = rec["lbs"]
        adj = rec["adj_lbs"]
        year_cov["applications"] += 1
        year_cov["pesticide_lbs"] += lbs
        year_cov["adjuvant_product_lbs"] += adj
        comtrs = rec["comtrs"]
        county = counties.get(rec["county_cd"], rec["county_cd"])
        if not comtrs:
            coverage["unplaced_no_comtrs_apps"] += 1
            coverage["unplaced_no_comtrs_lbs"] += lbs
            year_cov["unplaced_lbs"] += lbs
            continue
        cached = placed_cache.get(comtrs)
        if cached is None:
            lat, lon, src = lib.co_mtrs_centroid(comtrs)
            if lat is None or src != "cdpr":
                cached = (None, None, src, None, False)
            else:
                hit = huc12.lookup(lon, lat)
                flag = straddles(huc12, lon, lat) if hit else False
                cached = (lat, lon, src, hit, flag)
            placed_cache[comtrs] = cached
        lat, lon, src, hit, flag = cached
        if lat is None:
            coverage["unplaced_no_centroid_apps"] += 1
            coverage["unplaced_no_centroid_lbs"] += lbs
            year_cov["unplaced_lbs"] += lbs
            continue
        if not hit:
            coverage["unplaced_outside_wbd_apps"] += 1
            coverage["unplaced_outside_wbd_lbs"] += lbs
            year_cov["unplaced_lbs"] += lbs
            continue
        huc = hit["huc12"]
        coverage["placed_apps"] += 1
        coverage["placed_lbs"] += lbs
        year_cov["placed_lbs"] += lbs
        if flag:
            coverage["straddle_apps"] += 1
            coverage["straddle_lbs"] += lbs
        add_amount(coverage["huc12"], huc, lbs)
        add_amount(coverage["huc10"], huc[:10], lbs)
        add_amount(coverage["huc8"], huc[:8], lbs)
        add_amount(coverage["huc4"], huc[:4], lbs)
        add_amount(coverage["huc2"], huc[:2], lbs)
        add_amount(coverage["state_huc12"]["CA"], huc, lbs)
        coverage["huc12_year"][(huc, year)][0] += lbs
        coverage["huc12_year"][(huc, year)][1] += 1
        if rec["site_code"] == TIMBER_SITE:
            coverage["timber_apps"] += 1
            coverage["timber_lbs"] += lbs
            top_chem = ""
            if rec["chems"]:
                top_code = max(rec["chems"].items(), key=lambda kv: kv[1])[0]
                top_chem = chem.get(str(top_code), str(top_code))
            timber_rows.append({
                "year": year,
                "county": county,
                "grower_id": rec["grower_id"],
                "chemical": top_chem,
                "huc12": huc,
                "huc12_name": hit.get("name") or "",
                "huc8": huc[:8],
                "lbs": round(lbs, 4),
                "adjuvant_lbs": round(adj, 4),
                "straddle": 1 if flag else 0,
                "comtrs": comtrs,
            })
    coverage["sections_indexed"] += len(placed_cache)
    print(" year", year, "apps", len(apps), "placed_lbs", round(year_cov["placed_lbs"], 1), flush=True)


def fetch_operator_names():
    """Read the same public operator_names the site already publishes."""
    html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    key = html.split("var SB_KEY='")[1].split("'")[0]
    url_base = html.split("var SB_URL='")[1].split("'")[0]
    names = {}
    start = 0
    page = 1000
    import urllib.request
    while True:
        url = url_base + "/rest/v1/operator_names?select=operator_id,name&order=operator_id.asc"
        req = urllib.request.Request(url, headers={
            "apikey": key,
            "Authorization": "Bearer " + key,
            "Range": "%d-%d" % (start, start + page - 1),
        })
        with urllib.request.urlopen(req, timeout=60) as resp:
            rows = json.loads(resp.read().decode("utf-8"))
        if not rows:
            break
        for row in rows:
            oid = (row.get("operator_id") or "").strip()
            name = (row.get("name") or "").strip()
            if oid and name:
                names[oid] = name
        if len(rows) < page:
            break
        start += page
    return names


def fetch_oregon_cells():
    html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    key = html.split("var SB_KEY='")[1].split("'")[0]
    url_base = html.split("var SB_URL='")[1].split("'")[0]
    rows = []
    start = 0
    page = 1000
    import urllib.request
    while True:
        url = (url_base + "/rest/v1/oregon_map_agg?select=lat,lon,src,n,acres,county"
               "&order=lat.asc,lon.asc")
        req = urllib.request.Request(url, headers={
            "apikey": key,
            "Authorization": "Bearer " + key,
            "Range": "%d-%d" % (start, start + page - 1),
        })
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                batch = json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            print("oregon fetch failed", exc, flush=True)
            return []
        if not batch:
            break
        rows.extend(batch)
        if len(batch) < page:
            break
        start += page
    return rows


def top_list(bucket, names, n=25):
    items = []
    for code, (lbs, apps) in bucket.items():
        items.append({
            "huc": code,
            "name": names.get(code) or code,
            "lbs": round(lbs, 2),
            "applications": int(apps),
        })
    items.sort(key=lambda r: (-r["lbs"], r["huc"]))
    return items[:n]


def attach_totals(fc, bucket, key):
    for feat in fc["features"]:
        code = str((feat.get("properties") or {}).get(key) or "")
        lbs, apps = bucket.get(code, (0.0, 0))
        feat["properties"]["lbs"] = round(lbs, 2)
        feat["properties"]["applications"] = int(apps)
        feat["properties"]["huc"] = code
    return fc


def names_from_fc(fc, key):
    out = {}
    for feat in fc["features"]:
        props = feat.get("properties") or {}
        code = str(props.get(key) or "")
        if code:
            out[code] = props.get("name") or code
    return out


def gzip_write(path, text):
    with gzip.GzipFile(path, "wb", mtime=0) as gz:
        gz.write(text.encode("utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="/tmp/spraymap-src/pur")
    ap.add_argument("--wbd", default="/tmp/spraymap-src/wbd")
    ap.add_argument("--years", default="2020,2021,2022,2023,2024")
    args = ap.parse_args()
    years = [int(y) for y in args.years.split(",") if y.strip()]

    huc2 = load_geojson(os.path.join(args.wbd, "huc2.geojson"))
    huc4 = load_geojson(os.path.join(args.wbd, "huc4.geojson"))
    huc8 = load_geojson(os.path.join(args.wbd, "huc8.geojson"))
    huc12_ca = load_geojson(os.path.join(args.wbd, "huc12_ca.geojson"))
    huc10_ca = load_geojson(os.path.join(args.wbd, "huc10_ca.geojson"))
    huc12_or_path = os.path.join(args.wbd, "huc12_or.geojson")
    huc12_or = load_geojson(huc12_or_path) if os.path.exists(huc12_or_path) else {"features": []}

    indexes = {
        "huc12": Index(huc12_ca["features"], "huc12"),
        "huc12_or": Index(huc12_or["features"], "huc12"),
        "huc8": Index(huc8["features"], "huc8"),
    }
    names = {}
    names.update(names_from_fc(huc2, "huc2"))
    names.update(names_from_fc(huc4, "huc4"))
    names.update(names_from_fc(huc8, "huc8"))
    names.update(names_from_fc(huc10_ca, "huc10"))
    names.update(names_from_fc(huc12_ca, "huc12"))
    names.update(names_from_fc(huc12_or, "huc12"))

    coverage = {
        "placed_apps": 0,
        "placed_lbs": 0.0,
        "unplaced_no_comtrs_apps": 0,
        "unplaced_no_comtrs_lbs": 0.0,
        "unplaced_no_centroid_apps": 0,
        "unplaced_no_centroid_lbs": 0.0,
        "unplaced_outside_wbd_apps": 0,
        "unplaced_outside_wbd_lbs": 0.0,
        "straddle_apps": 0,
        "straddle_lbs": 0.0,
        "timber_apps": 0,
        "timber_lbs": 0.0,
        "sections_indexed": 0,
        "lines_missing_use_no": 0,
        "years": {},
        "huc12": defaultdict(lambda: [0.0, 0]),
        "huc10": defaultdict(lambda: [0.0, 0]),
        "huc8": defaultdict(lambda: [0.0, 0]),
        "huc4": defaultdict(lambda: [0.0, 0]),
        "huc2": defaultdict(lambda: [0.0, 0]),
        "huc12_year": defaultdict(lambda: [0.0, 0]),
        "state_huc12": {"CA": defaultdict(lambda: [0.0, 0])},
    }
    timber_apps = []
    chem_names = {}
    plss = lib.plss_table()
    print("PLSS keys", len(plss), "HUC12 CA", len(huc12_ca["features"]), flush=True)

    for year in years:
        folder = ensure_year(year, args.raw)
        print("process", year, folder, flush=True)
        process_year(year, folder, plss, indexes, coverage, timber_apps, chem_names)

    # Oregon: precise mapped records, counts and acres, no pounds in the public aggregate.
    oregon = {"applications": 0, "acres": 0.0, "placed": 0, "unplaced": 0, "huc12": defaultdict(lambda: [0.0, 0]), "huc8": defaultdict(lambda: [0.0, 0])}
    or_cells = fetch_oregon_cells()
    for cell in or_cells:
        n = int(cell.get("n") or 0)
        acres = float(cell.get("acres") or 0)
        oregon["applications"] += n
        oregon["acres"] += acres
        lat, lon = cell.get("lat"), cell.get("lon")
        hit = None
        if lat is not None and lon is not None:
            hit = indexes["huc12_or"].lookup(float(lon), float(lat)) or indexes["huc8"].lookup(float(lon), float(lat))
        if not hit:
            oregon["unplaced"] += n
            continue
        oregon["placed"] += n
        huc12_code = hit.get("huc12")
        huc8_code = hit.get("huc8") or (huc12_code[:8] if huc12_code else None)
        if huc12_code:
            oregon["huc12"][huc12_code][0] += acres
            oregon["huc12"][huc12_code][1] += n
        if huc8_code:
            oregon["huc8"][huc8_code][0] += acres
            oregon["huc8"][huc8_code][1] += n

    out_dir = os.path.join(ROOT, "data", "watersheds")
    os.makedirs(out_dir, exist_ok=True)

    # Keep only units that touch CA or have use, to keep files small.
    def keep_ca_or_used(fc, key, bucket):
        kept = []
        for feat in fc["features"]:
            props = feat.get("properties") or {}
            code = str(props.get(key) or "")
            states = str(props.get("states") or "")
            if "CA" in states or code in bucket:
                kept.append(feat)
        fc["features"] = kept
        return fc

    huc2 = attach_totals(keep_ca_or_used(huc2, "huc2", coverage["huc2"]), coverage["huc2"], "huc2")
    huc4 = attach_totals(keep_ca_or_used(huc4, "huc4", coverage["huc4"]), coverage["huc4"], "huc4")
    huc8 = attach_totals(keep_ca_or_used(huc8, "huc8", coverage["huc8"]), coverage["huc8"], "huc8")
    huc10_ca = attach_totals(huc10_ca, coverage["huc10"], "huc10")
    huc12_ca = attach_totals(huc12_ca, coverage["huc12"], "huc12")

    write_json(os.path.join(out_dir, "huc2.geojson"), huc2)
    write_json(os.path.join(out_dir, "huc4.geojson"), huc4)
    write_json(os.path.join(out_dir, "huc8.geojson"), huc8)
    write_json(os.path.join(out_dir, "huc10_ca.geojson"), huc10_ca)
    write_json(os.path.join(out_dir, "huc12_ca.geojson"), huc12_ca)

    # Rankings for social posts and the map panel.
    by_state = {"CA": top_list(coverage["state_huc12"]["CA"], names, 25)}
    if oregon["huc12"]:
        by_state["OR"] = [
            {"huc": code, "name": names.get(code) or code, "acres": round(vals[0], 2), "applications": int(vals[1]), "unit": "acres_and_applications_no_pounds"}
            for code, vals in sorted(oregon["huc12"].items(), key=lambda kv: (-kv[1][1], kv[0]))[:25]
        ]
    rankings = {
        "title": "Most-sprayed watersheds from SprayMap records placed precisely enough for a watershed total",
        "warning": "Coverage differs a lot between states. National rankings reflect what has been reported and collected, not a complete national census of pesticide use.",
        "california_method": "Official CDPR PUR archives placed by COMTRS at CDPR PLSS centroids. Pounds are the sum of lbs_chm_used for chem_code > 0. Adjuvant product pounds are excluded from pesticide totals.",
        "years_california": years,
        "years_requested_unavailable": [2025],
        "national_huc8": top_list(coverage["huc8"], names, 25),
        "national_huc12": top_list(coverage["huc12"], names, 25),
        "by_huc2": {},
        "by_huc4": {},
        "by_state": by_state,
        "oregon_note": "Oregon mapped records in the public aggregate have application counts and acres, not pounds. They are listed separately and are not mixed into pound rankings.",
        "excluded": [
            "USGS county pesticide-use estimates",
            "County-level-only records with no section or precise coordinates",
            "California live-database coordinates, which remain approximate outside a paused repair",
        ],
    }
    for code, vals in coverage["huc2"].items():
        rankings["by_huc2"][code] = {
            "name": names.get(code) or code,
            "lbs": round(vals[0], 2),
            "applications": int(vals[1]),
            "top_huc8": top_list({k: v for k, v in coverage["huc8"].items() if k.startswith(code)}, names, 10),
        }
    for code, vals in coverage["huc4"].items():
        rankings["by_huc4"][code] = {
            "name": names.get(code) or code,
            "lbs": round(vals[0], 2),
            "top_huc12": top_list({k: v for k, v in coverage["huc12"].items() if k.startswith(code)}, names, 10),
        }
    write_json(os.path.join(out_dir, "rankings_multiyear.json"), rankings, compact=False)

    summary = {
        "source": "CDPR PUR archives https://files.cdpr.ca.gov/pub/outgoing/pur_archives/",
        "wbd": "USGS Watershed Boundary Dataset",
        "placement": "CDPR PLSS centroids for COMTRS; section assigned to the HUC that contains the centroid",
        "straddle_rule": "A section is flagged when sample points about 800 m from the centroid fall in more than one HUC12. The whole section stays with the centroid watershed.",
        "years_built": years,
        "year_2025": "Not in the official CDPR PUR archive at build time",
        "placed_applications": coverage["placed_apps"],
        "placed_lbs": round(coverage["placed_lbs"], 2),
        "unplaced_no_comtrs_applications": coverage["unplaced_no_comtrs_apps"],
        "unplaced_no_comtrs_lbs": round(coverage["unplaced_no_comtrs_lbs"], 2),
        "unplaced_no_centroid_applications": coverage["unplaced_no_centroid_apps"],
        "unplaced_no_centroid_lbs": round(coverage["unplaced_no_centroid_lbs"], 2),
        "unplaced_outside_wbd_applications": coverage["unplaced_outside_wbd_apps"],
        "unplaced_outside_wbd_lbs": round(coverage["unplaced_outside_wbd_lbs"], 2),
        "straddle_applications": coverage["straddle_apps"],
        "straddle_lbs": round(coverage["straddle_lbs"], 2),
        "timberland_applications": coverage["timber_apps"],
        "timberland_lbs": round(coverage["timber_lbs"], 2),
        "years": {y: {k: (round(v, 2) if isinstance(v, float) else v) for k, v in rec.items()} for y, rec in coverage["years"].items()},
        "oregon_mapped_applications": oregon["applications"],
        "oregon_placed_applications": oregon["placed"],
        "oregon_unplaced_applications": oregon["unplaced"],
        "county_level_only_excluded": True,
    }
    write_json(os.path.join(out_dir, "coverage.json"), summary, compact=False)

    # Compact lookup for popups: huc -> [lbs, apps, name]
    lookup = {
        "huc12": {k: [round(v[0], 2), int(v[1]), names.get(k) or k] for k, v in coverage["huc12"].items()},
        "huc8": {k: [round(v[0], 2), int(v[1]), names.get(k) or k] for k, v in coverage["huc8"].items()},
        "huc4": {k: [round(v[0], 2), int(v[1]), names.get(k) or k] for k, v in coverage["huc4"].items()},
        "huc2": {k: [round(v[0], 2), int(v[1]), names.get(k) or k] for k, v in coverage["huc2"].items()},
    }
    write_json(os.path.join(out_dir, "totals.json"), lookup)

    # Timberland table, names attached from the public operator_names feed.
    print("fetch operator names", flush=True)
    try:
        op_names = fetch_operator_names()
    except Exception as exc:  # noqa: BLE001
        print("operator names unavailable", exc, flush=True)
        op_names = {}
    timber_dir = os.path.join(ROOT, "data", "timberland")
    os.makedirs(timber_dir, exist_ok=True)
    grouped = {}
    unnamed_lbs = 0.0
    unnamed_apps = 0
    named_lbs = 0.0
    for row in timber_apps:
        company = op_names.get(row["grower_id"]) or ""
        if not company:
            unnamed_lbs += row["lbs"]
            unnamed_apps += 1
            company = "Unknown"
        else:
            named_lbs += row["lbs"]
        key = (row["year"], row["county"], company, row["chemical"] or "Not reported", row["huc12"], row["huc12_name"])
        rec = grouped.get(key)
        if rec is None:
            rec = {"lbs": 0.0, "applications": 0, "adjuvant_lbs": 0.0, "straddle_applications": 0}
            grouped[key] = rec
        rec["lbs"] += row["lbs"]
        rec["applications"] += 1
        rec["adjuvant_lbs"] += row["adjuvant_lbs"]
        rec["straddle_applications"] += row["straddle"]

    csv_path = os.path.join(timber_dir, "trends.csv")
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "county", "company", "chemical", "huc12", "watershed", "pounds", "applications", "adjuvant_product_pounds", "straddle_applications"])
        for key, rec in sorted(grouped.items()):
            year, county, company, chemical, huc12, watershed = key
            w.writerow([year, county, company, chemical, huc12, watershed, round(rec["lbs"], 4), rec["applications"], round(rec["adjuvant_lbs"], 4), rec["straddle_applications"]])

    timber_summary = {
        "site_code": TIMBER_SITE,
        "site_name": "FOREST, TIMBERLAND",
        "years": years,
        "rows": len(grouped),
        "applications": len(timber_apps),
        "named_lbs": round(named_lbs, 2),
        "unknown_lbs": round(unnamed_lbs, 2),
        "unknown_applications": unnamed_apps,
        "unknown_share_of_lbs": round(unnamed_lbs / (named_lbs + unnamed_lbs), 4) if (named_lbs + unnamed_lbs) else 0,
        "note": "Company names come from the operator names the site already publishes. Unnamed operators, including private individuals whose names are not published, are grouped as Unknown.",
    }
    write_json(os.path.join(timber_dir, "summary.json"), timber_summary, compact=False)
    print("wrote watershed and timber files", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
