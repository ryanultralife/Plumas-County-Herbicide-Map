#!/usr/bin/env python3
"""Build static watershed totals from CDPR Pesticide Use Reports.

California pounds are not taken from the live applications table. Each PUR
record is placed at the official CDPR PLSS centroid for its COMTRS section,
then assigned to the USGS watershed unit that contains that centroid.

2020-2024 come from the published CDPR archives. 2025 comes from a compact
extract of the statewide file CDPR released on a records request. That year
is not yet in the published annual archive.

A PLSS section is about one square mile and can cross a watershed line.
The whole section is assigned to the watershed that contains the official
section centroid. Sections whose sampled neighbourhood falls in more than
one HUC12 are flagged as straddling.

County-level-only records stay out of watershed totals.
Extreme timberland records are held out under the rule in pur_outliers.py.
"""
from __future__ import annotations

import argparse
import csv
import glob
import gzip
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
from herbicide_rank import canonical_chemical, is_herbicide  # noqa: E402
from pur_outliers import is_held_out, median_rates, rule_text  # noqa: E402
from timber_names import public_label  # noqa: E402

TIMBER_SITE = "30000"
ARCHIVE_YEARS = [2020, 2021, 2022, 2023, 2024]
COUNTY_NAMES = {}


def default_raw():
    return os.environ.get("SPRAYMAP_PUR_DIR") or os.path.join(ROOT, "data", "raw", "pur")


def default_wbd():
    return os.environ.get("SPRAYMAP_WBD_DIR") or os.path.join(ROOT, "data", "watersheds")


def default_pur2025():
    return os.environ.get("SPRAYMAP_PUR2025_DIR") or os.path.join(ROOT, "data", "raw", "pur2025")


def load_county_names():
    if COUNTY_NAMES:
        return COUNTY_NAMES
    for region in lib.load_regions().values():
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
    return None if n is None else int(n)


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
    products = {}
    adjuvant_prod = set()
    path = find_file(folder, "product.txt")
    if path:
        with open(path, encoding="latin-1", newline="") as f:
            for row in csv.DictReader(f):
                row = {(k or "").lower(): v for k, v in row.items()}
                prod = str(row.get("prodno") or "").strip()
                products[prod] = (row.get("product_name") or "").strip()
                if (row.get("confid_sw") or "").strip().upper() == "X":
                    adjuvant_prod.add(prod)
    path = find_file(folder, "prod_adjuvant.txt")
    if path:
        with open(path, encoding="latin-1", newline="") as f:
            for row in csv.DictReader(f):
                row = {(k or "").lower(): v for k, v in row.items()}
                flag = (row.get("adjuvant") or "").strip().upper()
                prod = str(row.get("prodno") or "").strip()
                if prod and flag in ("Y", "YES", "X", "1"):
                    adjuvant_prod.add(prod)
    return chem, products, adjuvant_prod


def udc_files(folder):
    return sorted(glob.glob(os.path.join(folder, "**", "udc*.txt"), recursive=True))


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


def straddles(huc12_index, lon, lat):
    dlat, dlon = almost_degree_metres(lat, 800)
    codes = set()
    for ddx, ddy in ((0, 0), (dlon, dlat), (dlon, -dlat), (-dlon, dlat), (-dlon, -dlat)):
        hit = huc12_index.lookup(lon + ddx, lat + ddy)
        if hit and hit.get("huc12"):
            codes.add(hit["huc12"])
    return len(codes) > 1


def usable_comtrs(comtrs, county_cd):
    text = (comtrs or "").strip().upper()
    if len(text) < 11 or text == str(county_cd or "").zfill(2):
        return ""
    return text


def fetch_operator_names():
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


def names_from_fc(fc, key):
    out = {}
    for feat in fc["features"]:
        props = feat.get("properties") or {}
        code = str(props.get(key) or "")
        if code:
            out[code] = props.get("name") or code
    return out


def read_apps(year, folder):
    """Return use_no -> application dict for one archive year."""
    chem, products, adjuvant_prod = load_lookups(folder)
    apps = {}
    n_lines = 0
    for path in udc_files(folder):
        with open(path, encoding="latin-1", newline="") as f:
            for row in csv.DictReader(f):
                n_lines += 1
                use_no = (row.get("use_no") or "").strip()
                if not use_no:
                    continue
                rec = apps.get(use_no)
                if rec is None:
                    rec = {
                        "lbs": 0.0,
                        "adj_lbs": 0.0,
                        "held_lbs": 0.0,
                        "seen": set(),
                        "adj_seen": set(),
                        "comtrs": usable_comtrs(row.get("comtrs"), row.get("county_cd")),
                        "county_cd": str(row.get("county_cd") or "").zfill(2),
                        "site_code": str(row.get("site_code") or "").strip(),
                        "grower_id": (row.get("grower_id") or "").strip(),
                        "date": (row.get("applic_dt") or "").strip(),
                        "product": "",
                        "amount": (row.get("amt_prd_used") or "").strip(),
                        "unit": (row.get("unit_of_meas") or "").strip(),
                        "acres": to_float(row.get("acre_treated")),
                        "chems": {},
                        "chem_codes": {},
                    }
                    apps[use_no] = rec
                prodno = str(row.get("prodno") or "").strip()
                if not rec["product"]:
                    rec["product"] = products.get(prodno, prodno)
                acres = to_float(row.get("acre_treated"))
                if acres and acres > 0:
                    rec["acres"] = acres
                code = chem_code(row.get("chem_code"))
                lbs = to_float(row.get("lbs_chm_used"))
                if prodno in adjuvant_prod or code is None or code <= 0:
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
                name = chem.get(str(code), str(code))
                rec["lbs"] += lbs
                rec["chems"][name] = rec["chems"].get(name, 0.0) + lbs
                rec["chem_codes"][name] = code
        print("  scanned", os.path.basename(path), "lines", n_lines, "apps", len(apps), flush=True)
    return apps, chem


def scan_timber_year(year, folder):
    """Read only timberland rows for the hold-out rule."""
    chem, products, adjuvant_prod = load_lookups(folder)
    apps = {}
    for path in udc_files(folder):
        with open(path, encoding="latin-1", newline="") as f:
            for row in csv.DictReader(f):
                if str(row.get("site_code") or "").strip() != TIMBER_SITE:
                    continue
                use_no = (row.get("use_no") or "").strip()
                if not use_no:
                    continue
                rec = apps.get(use_no)
                if rec is None:
                    prodno = str(row.get("prodno") or "").strip()
                    rec = {
                        "site_code": TIMBER_SITE,
                        "county_cd": str(row.get("county_cd") or "").zfill(2),
                        "date": (row.get("applic_dt") or "").strip(),
                        "product": products.get(prodno, prodno),
                        "amount": (row.get("amt_prd_used") or "").strip(),
                        "unit": (row.get("unit_of_meas") or "").strip(),
                        "acres": to_float(row.get("acre_treated")),
                        "comtrs": usable_comtrs(row.get("comtrs"), row.get("county_cd")),
                        "chems": {},
                        "chem_codes": {},
                        "seen": set(),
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
                name = chem.get(str(code), str(code))
                rec["chems"][name] = rec["chems"].get(name, 0.0) + lbs
                rec["chem_codes"][name] = code
                acres = to_float(row.get("acre_treated"))
                if acres and acres > 0:
                    rec["acres"] = acres
    return timber_observations_from_apps(year, apps)


def timber_observations_from_apps(year, apps):
    rows = []
    for use_no, rec in apps.items():
        if rec["site_code"] != TIMBER_SITE:
            continue
        for name, lbs in rec["chems"].items():
            rows.append({
                "year": year,
                "use_no": use_no,
                "chemical": name,
                "lbs": lbs,
                "acres": rec["acres"],
                "county_cd": rec["county_cd"],
                "date": rec["date"],
                "product": rec["product"],
                "amount": rec["amount"],
                "unit": rec["unit"],
                "comtrs": rec["comtrs"],
                "chem_code": rec["chem_codes"].get(name),
            })
    return rows


def load_2025_detail(folder):
    path = os.path.join(folder, "detail.csv.gz")
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def timber_observations_2025(detail):
    apps = {}
    for row in detail:
        if str(row.get("site_code") or "").strip() != TIMBER_SITE:
            continue
        if (row.get("adjuvant") or "").strip().upper() == "Y":
            continue
        name = (row.get("chemname") or "").strip()
        lbs = to_float(row.get("lbs_chm_used"))
        if not name or lbs is None:
            continue
        use_no = (row.get("use_no") or "").strip()
        rec = apps.get(use_no)
        if rec is None:
            rec = {
                "acres": to_float(row.get("acres_treated")),
                "county_cd": str(row.get("county_cd") or "").zfill(2),
                "date": (row.get("applic_dt") or "").strip(),
                "product": (row.get("product_name") or "").strip(),
                "amount": (row.get("amt_prd_used") or "").strip(),
                "unit": (row.get("unit_of_meas") or "").strip(),
                "comtrs": usable_comtrs(row.get("comtrs"), row.get("county_cd")),
                "chems": {},
                "codes": {},
            }
            apps[use_no] = rec
        rec["chems"][name] = rec["chems"].get(name, 0.0) + lbs
        rec["codes"][name] = chem_code(row.get("chem_code"))
        acres = to_float(row.get("acres_treated"))
        if acres and acres > 0:
            rec["acres"] = acres
    rows = []
    for use_no, rec in apps.items():
        for name, lbs in rec["chems"].items():
            rows.append({
                "year": 2025,
                "use_no": use_no,
                "chemical": name,
                "lbs": lbs,
                "acres": rec["acres"],
                "county_cd": rec["county_cd"],
                "date": rec["date"],
                "product": rec["product"],
                "amount": rec["amount"],
                "unit": rec["unit"],
                "comtrs": rec["comtrs"],
                "chem_code": rec["codes"].get(name),
            })
    return rows


def empty_unit():
    return {
        "lbs": 0.0,
        "herb_lbs": 0.0,
        "apps": 0,
        "held_lbs": 0.0,
        "held_records": 0,
        "years": set(),
    }


def add_unit(bucket, key, lbs, herb, apps, year, held_lbs=0.0, held_records=0):
    rec = bucket[key]
    rec["lbs"] += lbs
    rec["herb_lbs"] += herb
    rec["apps"] += apps
    rec["held_lbs"] += held_lbs
    rec["held_records"] += held_records
    if lbs or apps:
        rec["years"].add(year)


def place_section(comtrs, indexes, cache):
    cached = cache.get(comtrs)
    if cached is not None:
        return cached
    lat, lon, src = lib.co_mtrs_centroid(comtrs)
    if lat is None or src != "cdpr":
        cached = (None, None, None, False)
    else:
        hit = indexes["huc12"].lookup(lon, lat)
        flag = straddles(indexes["huc12"], lon, lat) if hit else False
        cached = (lat, lon, hit, flag)
    cache[comtrs] = cached
    return cached


def rank_bucket():
    return {
        "lbs": 0.0,
        "herb_lbs": 0.0,
        "apps": 0,
        "herb_apps": 0,
        "chems": defaultdict(float),
        "herb_chems": defaultdict(float),
        "county_lbs": defaultdict(float),
        "county_herb": defaultdict(float),
        "name": "",
    }


def add_rank(units, huc, name, lbs, herb, apps, herb_app, county, chems):
    unit = units.get(huc)
    if unit is None:
        unit = rank_bucket()
        unit["name"] = name or huc
        units[huc] = unit
    unit["lbs"] += lbs
    unit["apps"] += apps
    if herb > 0:
        unit["herb_lbs"] += herb
        unit["herb_apps"] += herb_app
        unit["county_herb"][county] += herb
    unit["county_lbs"][county] += lbs
    for chem_name, chem_lbs in chems.items():
        label = canonical_chemical(chem_name)
        unit["chems"][label] += chem_lbs
        if is_herbicide(chem_name):
            unit["herb_chems"][label] += chem_lbs


def top_chems(bucket, n=3):
    items = sorted(bucket.items(), key=lambda kv: (-kv[1], kv[0]))[:n]
    return [{"chemical": name, "lbs": round(lbs, 2)} for name, lbs in items]


def rank_rows(units, key, scale, n=10):
    rows = []
    ordered = sorted(units.items(), key=lambda kv: (-kv[1][key], kv[0]))
    for huc, rec in ordered:
        if rec[key] <= 0:
            continue
        county_src = rec["county_herb"] if key == "herb_lbs" and rec["county_herb"] else rec["county_lbs"]
        county = max(county_src.items(), key=lambda kv: (kv[1], kv[0]))[0] if county_src else ""
        chem_bucket = rec["herb_chems"] if key == "herb_lbs" else rec["chems"]
        rows.append({
            "rank": len(rows) + 1,
            "name": rec.get("name") or huc,
            "huc": huc,
            "main_county": county,
            "pounds": round(rec[key], 2),
            "applications": int(rec["herb_apps"] if key == "herb_lbs" else rec["apps"]),
            "top_chemicals": top_chems(chem_bucket, 3),
            "deep_link": "/?tab=map&layer=watersheds&scale=%s&huc=%s" % (scale, huc),
        })
        if len(rows) == n:
            break
    return rows


def years_label(years):
    years = sorted(years)
    if not years:
        return ""
    if years[0] == years[-1]:
        return str(years[0])
    return "%s-%s" % (years[0], years[-1])


def attach_totals(fc, bucket, key):
    for feat in fc["features"]:
        props = feat.setdefault("properties", {})
        code = str(props.get(key) or props.get("huc") or "")
        rec = bucket.get(code) or empty_unit()
        props["lbs"] = round(rec["lbs"], 2)
        props["herb_lbs"] = round(rec["herb_lbs"], 2)
        props["applications"] = int(rec["apps"])
        props["huc"] = code
        props["years"] = years_label(rec["years"])
        props["held_out_lbs"] = round(rec["held_lbs"], 2)
        props["held_out_records"] = int(rec["held_records"])
    return fc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=default_raw())
    ap.add_argument("--wbd", default=default_wbd())
    ap.add_argument("--pur2025", default=default_pur2025())
    ap.add_argument("--years", default="2020,2021,2022,2023,2024,2025")
    args = ap.parse_args()
    years = [int(y) for y in args.years.split(",") if y.strip()]
    counties = load_county_names()

    def geo(name):
        path = os.path.join(args.wbd, name)
        if not os.path.exists(path):
            alt = os.path.join(ROOT, "data", "watersheds", name)
            path = alt if os.path.exists(alt) else path
        return load_geojson(path)

    huc2 = geo("huc2.geojson")
    huc4 = geo("huc4.geojson")
    huc8 = geo("huc8.geojson")
    huc10_ca = geo("huc10_ca.geojson")
    huc12_ca = geo("huc12_ca.geojson")
    or_path = os.path.join(args.wbd, "huc12_or.geojson")
    if not os.path.exists(or_path):
        or_path = os.path.join(ROOT, "data", "raw", "wbd", "huc12_or.geojson")
    huc12_or = load_geojson(or_path) if os.path.exists(or_path) else {"features": []}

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

    # Pass 1: timberland rates, so the hold-out rule uses every year.
    observations = []
    for year in years:
        if year == 2025:
            continue
        folder = ensure_year(year, args.raw)
        print("timber scan", year, folder, flush=True)
        observations.extend(scan_timber_year(year, folder))
    detail_2025 = []
    if 2025 in years:
        detail_2025 = load_2025_detail(args.pur2025)
        observations.extend(timber_observations_2025(detail_2025))
    medians = median_rates((row["chemical"], row["lbs"], row["acres"]) for row in observations)
    flagged = []
    held_keys = set()
    for row in observations:
        if not is_held_out(row["chemical"], row["lbs"], row["acres"], medians):
            continue
        held_keys.add((row["year"], row["use_no"], row["chemical"]))
        median = medians[row["chemical"]]
        flagged.append({
            "year": row["year"],
            "use_no": row["use_no"],
            "county": counties.get(row["county_cd"], row["county_cd"]),
            "date": row["date"],
            "product": row["product"],
            "amount": row["amount"],
            "unit": row["unit"],
            "acres": row["acres"],
            "chemical": row["chemical"],
            "pounds": round(row["lbs"], 2),
            "lb_per_acre": round(row["lbs"] / row["acres"], 3),
            "chemical_median_lb_per_acre": round(median, 4),
        })
    flagged.sort(key=lambda r: (r["year"], r["use_no"], r["chemical"]))
    print("held-out chemical lines", len(flagged), "lb", round(sum(r["pounds"] for r in flagged), 1), flush=True)

    buckets = {scale: defaultdict(empty_unit) for scale in ("huc12", "huc10", "huc8", "huc4", "huc2")}
    coverage_years = {}
    placed_cache = {}
    timber_rows = []
    rank_years = {}
    sensitivity = {}
    coverage = {
        "placed_apps": 0,
        "placed_lbs": 0.0,
        "unplaced_apps": 0,
        "unplaced_lbs": 0.0,
        "straddle_apps": 0,
        "straddle_lbs": 0.0,
        "held_out_lbs": 0.0,
        "held_out_records": 0,
    }

    def note_place(year, comtrs, county, lbs, herb, apps, chems, held_lbs, held_n, site_code, grower_id, adj, chem_parts):
        if not comtrs:
            coverage["unplaced_apps"] += apps
            coverage["unplaced_lbs"] += lbs
            return None
        _lat, _lon, hit, flag = place_section(comtrs, indexes, placed_cache)
        if not hit:
            coverage["unplaced_apps"] += apps
            coverage["unplaced_lbs"] += lbs
            return None
        huc = hit["huc12"]
        coverage["placed_apps"] += apps
        coverage["placed_lbs"] += lbs
        coverage["held_out_lbs"] += held_lbs
        coverage["held_out_records"] += held_n
        if flag:
            coverage["straddle_apps"] += apps
            coverage["straddle_lbs"] += lbs
        for scale, code in (("huc12", huc), ("huc10", huc[:10]), ("huc8", huc[:8]), ("huc4", huc[:4]), ("huc2", huc[:2])):
            add_unit(buckets[scale], code, lbs, herb, apps, year, held_lbs, held_n)
        if year not in rank_years:
            rank_years[year] = {scale: {} for scale in ("huc4", "huc8", "huc10", "huc12")}
        for scale, code in (("huc4", huc[:4]), ("huc8", huc[:8]), ("huc10", huc[:10]), ("huc12", huc)):
            add_rank(rank_years[year][scale], code, names.get(code) or code, lbs, herb, apps, 1 if herb > 0 else 0, county, chems)
        if site_code == TIMBER_SITE and (lbs > 0 or chem_parts):
            timber_rows.append({
                "year": year,
                "county": county,
                "grower_id": grower_id,
                "huc12": huc,
                "huc12_name": hit.get("name") or names.get(huc) or "",
                "lbs_parts": chem_parts,
                "adjuvant_lbs": adj,
                "straddle": 1 if flag else 0,
                "held_records": held_n,
            })
        return huc

    for year in years:
        if year == 2025:
            continue
        folder = ensure_year(year, args.raw)
        print("read", year, folder, flush=True)
        apps, _chem = read_apps(year, folder)
        year_cov = {"applications": 0, "pesticide_lbs": 0.0, "held_out_lbs": 0.0, "placed_lbs": 0.0}
        max_app = {}
        before_placed = coverage["placed_lbs"]
        for use_no, rec in apps.items():
            held_lbs = 0.0
            held_n = 0
            kept = {}
            for name, lbs in rec["chems"].items():
                if (year, use_no, name) in held_keys:
                    held_lbs += lbs
                    held_n += 1
                else:
                    kept[name] = lbs
            lbs = sum(kept.values())
            herb = sum(v for name, v in kept.items() if is_herbicide(name))
            apps_n = 0 if (held_n and lbs <= 0) else 1
            year_cov["applications"] += 1
            year_cov["pesticide_lbs"] += lbs
            year_cov["held_out_lbs"] += held_lbs
            county = counties.get(rec["county_cd"], rec["county_cd"])
            parts = []
            if rec["site_code"] == TIMBER_SITE:
                for name, chem_lbs in kept.items():
                    parts.append((name, chem_lbs))
            huc = note_place(
                year, rec["comtrs"], county, lbs, herb, apps_n, kept, held_lbs, held_n,
                rec["site_code"], rec["grower_id"], rec["adj_lbs"], parts,
            )
            if huc and lbs > 0:
                huc8_code = huc[:8]
                prev = max_app.get(huc8_code)
                if prev is None or lbs > prev["lbs"]:
                    max_app[huc8_code] = {"lbs": round(lbs, 2), "use_no": use_no, "site_code": rec["site_code"]}
        year_cov["placed_lbs"] = coverage["placed_lbs"] - before_placed
        coverage_years[str(year)] = {k: round(v, 2) if isinstance(v, float) else v for k, v in year_cov.items()}
        sensitivity[str(year)] = max_app
        print("placed", year, "lbs", round(year_cov["placed_lbs"], 1), flush=True)
        del apps

    if 2025 in years:
        year_cov = place_2025(args.pur2025, detail_2025, held_keys, counties, indexes, placed_cache, buckets, rank_years, timber_rows, coverage, names)
        coverage_years["2025"] = year_cov
        print("placed 2025", year_cov, flush=True)

    oregon = place_oregon(indexes, names)

    out_dir = os.path.join(ROOT, "data", "watersheds")
    os.makedirs(out_dir, exist_ok=True)

    def keep_ca_or_used(fc, key, bucket):
        kept = []
        for feat in fc["features"]:
            props = feat.get("properties") or {}
            code = str(props.get(key) or "")
            states = str(props.get("states") or "")
            if "CA" in states or code in bucket or not states:
                kept.append(feat)
        fc["features"] = kept
        return fc

    huc2 = attach_totals(keep_ca_or_used(huc2, "huc2", buckets["huc2"]), buckets["huc2"], "huc2")
    huc4 = attach_totals(keep_ca_or_used(huc4, "huc4", buckets["huc4"]), buckets["huc4"], "huc4")
    huc8 = attach_totals(keep_ca_or_used(huc8, "huc8", buckets["huc8"]), buckets["huc8"], "huc8")
    huc10_ca = attach_totals(huc10_ca, buckets["huc10"], "huc10")
    huc12_ca = attach_totals(huc12_ca, buckets["huc12"], "huc12")
    write_json(os.path.join(out_dir, "huc2.geojson"), huc2)
    write_json(os.path.join(out_dir, "huc4.geojson"), huc4)
    write_json(os.path.join(out_dir, "huc8.geojson"), huc8)
    write_json(os.path.join(out_dir, "huc10_ca.geojson"), huc10_ca)
    write_json(os.path.join(out_dir, "huc12_ca.geojson"), huc12_ca)

    lookup = {}
    for scale in ("huc12", "huc10", "huc8", "huc4", "huc2"):
        lookup[scale] = {
            code: [round(rec["lbs"], 2), int(rec["apps"]), names.get(code) or code, round(rec["herb_lbs"], 2), years_label(rec["years"]), round(rec["held_lbs"], 2)]
            for code, rec in buckets[scale].items()
        }
    write_json(os.path.join(out_dir, "totals.json"), lookup)

    rankings = build_rankings(rank_years, names, oregon, years)
    write_json(os.path.join(out_dir, "rankings.json"), rankings, compact=False)

    summary = {
        "source_2020_2024": "CDPR Pesticide Use Report archives, https://files.cdpr.ca.gov/pub/outgoing/pur_archives/",
        "source_2025": "CDPR statewide 2025 Pesticide Use Report released on a public records request. Not yet in the published annual archive.",
        "wbd": "USGS Watershed Boundary Dataset",
        "placement": "CDPR PLSS centroids for COMTRS; section assigned to the watershed that contains the centroid",
        "straddle_rule": "A section is flagged when sample points about 800 m from the centroid fall in more than one HUC12. The whole section stays with the centroid watershed.",
        "outlier_rule": rule_text(),
        "years_built": years,
        "placed_applications": coverage["placed_apps"],
        "placed_lbs": round(coverage["placed_lbs"], 2),
        "unplaced_applications": coverage["unplaced_apps"],
        "unplaced_lbs": round(coverage["unplaced_lbs"], 2),
        "straddle_applications": coverage["straddle_apps"],
        "straddle_lbs": round(coverage["straddle_lbs"], 2),
        "held_out_timberland_lbs": round(coverage["held_out_lbs"], 2),
        "held_out_timberland_chemical_lines": coverage["held_out_records"],
        "years": coverage_years,
        "oregon_mapped_applications": oregon["applications"],
        "oregon_placed_applications": oregon["placed"],
        "county_level_only_excluded": True,
    }
    write_json(os.path.join(out_dir, "coverage.json"), summary, compact=False)

    timber_dir = os.path.join(ROOT, "data", "timberland")
    os.makedirs(timber_dir, exist_ok=True)
    write_json(os.path.join(timber_dir, "flagged_records.json"), {
        "rule": rule_text(),
        "records": flagged,
        "chemical_lines": len(flagged),
        "pounds": round(sum(r["pounds"] for r in flagged), 2),
    }, compact=False)
    write_timber(timber_rows, years, flagged)
    write_sensitivity(rank_years, sensitivity, flagged)
    print("wrote watershed and timber files", flush=True)


def place_2025(folder, detail, held_keys, counties, indexes, placed_cache, buckets, rank_years, timber_rows, coverage, names):
    chem_names = {}
    with gzip.open(os.path.join(folder, "chem.csv.gz"), "rt", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            chem_names[str(row.get("chem_code") or "").strip()] = (row.get("chemname") or "").strip()

    sections = {}
    with gzip.open(os.path.join(folder, "sec.csv.gz"), "rt", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            county = str(row.get("county_cd") or "").zfill(2)
            comtrs = usable_comtrs(row.get("comtrs"), county)
            key = (county, comtrs)
            sections[key] = {
                "apps": int(float(row.get("applications") or 0)),
                "lbs": float(row.get("ai_lbs") or 0),
                "adj": float(row.get("adjuvant_product_lbs") or 0),
                "held_lbs": 0.0,
                "held_n": 0,
                "chems": defaultdict(float),
                "herb_apps_adjust": 0,
            }
    with gzip.open(os.path.join(folder, "sec_chem.csv.gz"), "rt", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            county = str(row.get("county_cd") or "").zfill(2)
            comtrs = usable_comtrs(row.get("comtrs"), county)
            key = (county, comtrs)
            if key not in sections:
                sections[key] = {"apps": 0, "lbs": 0.0, "adj": 0.0, "held_lbs": 0.0, "held_n": 0, "chems": defaultdict(float), "herb_apps_adjust": 0}
            name = chem_names.get(str(row.get("chem_code") or "").strip(), str(row.get("chem_code") or ""))
            sections[key]["chems"][name] += float(row.get("ai_lbs") or 0)

    # Subtract held-out timberland pounds from the section aggregates.
    held_apps = defaultdict(lambda: {"lbs": 0.0, "kept": 0.0, "county": "", "comtrs": ""})
    for row in detail:
        if str(row.get("site_code") or "").strip() != TIMBER_SITE:
            continue
        if (row.get("adjuvant") or "").strip().upper() == "Y":
            continue
        name = (row.get("chemname") or "").strip()
        lbs = to_float(row.get("lbs_chm_used")) or 0.0
        use_no = (row.get("use_no") or "").strip()
        county = str(row.get("county_cd") or "").zfill(2)
        comtrs = usable_comtrs(row.get("comtrs"), county)
        info = held_apps[use_no]
        info["county"] = county
        info["comtrs"] = comtrs
        if (2025, use_no, name) in held_keys:
            info["lbs"] += lbs
            key = (county, comtrs)
            if key in sections:
                sections[key]["lbs"] = max(0.0, sections[key]["lbs"] - lbs)
                sections[key]["chems"][name] = max(0.0, sections[key]["chems"].get(name, 0.0) - lbs)
                sections[key]["held_lbs"] += lbs
                sections[key]["held_n"] += 1
        else:
            info["kept"] += lbs
    for info in held_apps.values():
        if info["lbs"] > 0 and info["kept"] <= 0:
            key = (info["county"], info["comtrs"])
            if key in sections and sections[key]["apps"] > 0:
                sections[key]["apps"] -= 1

    multi = defaultdict(list)
    multi_path = os.path.join(folder, "sec_multi.csv.gz")
    if os.path.exists(multi_path):
        with gzip.open(multi_path, "rt", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                county = str(row.get("county_cd") or "").zfill(2)
                comtrs = usable_comtrs(row.get("comtrs"), county)
                multi[(county, comtrs)].append(row)

    chem_apps = defaultdict(lambda: defaultdict(int))
    with gzip.open(os.path.join(folder, "sec_chem.csv.gz"), "rt", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            county = str(row.get("county_cd") or "").zfill(2)
            comtrs = usable_comtrs(row.get("comtrs"), county)
            name = chem_names.get(str(row.get("chem_code") or "").strip(), "")
            if is_herbicide(name):
                chem_apps[(county, comtrs)][name] += int(float(row.get("applications") or 0))

    rank_years[2025] = {scale: {} for scale in ("huc4", "huc8", "huc10", "huc12")}
    placed_before = coverage["placed_lbs"]
    apps_total = 0
    lbs_total = 0.0
    held_total = 0.0
    for (county_cd, comtrs), rec in sections.items():
        apps_total += rec["apps"]
        lbs_total += rec["lbs"]
        held_total += rec["held_lbs"]
        herb = sum(lbs for name, lbs in rec["chems"].items() if is_herbicide(name))
        herb_apps = herbicide_app_count(chem_apps.get((county_cd, comtrs), {}), multi.get((county_cd, comtrs), []), chem_names)
        county = counties.get(county_cd, county_cd)
        if not comtrs:
            coverage["unplaced_apps"] += rec["apps"]
            coverage["unplaced_lbs"] += rec["lbs"]
            continue
        _lat, _lon, hit, flag = place_section(comtrs, indexes, placed_cache)
        if not hit:
            coverage["unplaced_apps"] += rec["apps"]
            coverage["unplaced_lbs"] += rec["lbs"]
            continue
        huc = hit["huc12"]
        coverage["placed_apps"] += rec["apps"]
        coverage["placed_lbs"] += rec["lbs"]
        coverage["held_out_lbs"] += rec["held_lbs"]
        coverage["held_out_records"] += rec["held_n"]
        if flag:
            coverage["straddle_apps"] += rec["apps"]
            coverage["straddle_lbs"] += rec["lbs"]
        for scale, code in (("huc12", huc), ("huc10", huc[:10]), ("huc8", huc[:8]), ("huc4", huc[:4]), ("huc2", huc[:2])):
            add_unit(buckets[scale], code, rec["lbs"], herb, rec["apps"], 2025, rec["held_lbs"], rec["held_n"])
        kept_chems = {name: lbs for name, lbs in rec["chems"].items() if lbs > 0}
        for scale, code in (("huc4", huc[:4]), ("huc8", huc[:8]), ("huc10", huc[:10]), ("huc12", huc)):
            add_rank(rank_years[2025][scale], code, names.get(code) or code, rec["lbs"], herb, rec["apps"], herb_apps, county, kept_chems)

    # Timber rows from detail, one line per kept chemical.
    timber_apps = {}
    for row in detail:
        if str(row.get("site_code") or "").strip() != TIMBER_SITE:
            continue
        use_no = (row.get("use_no") or "").strip()
        rec = timber_apps.get(use_no)
        if rec is None:
            rec = {
                "county_cd": str(row.get("county_cd") or "").zfill(2),
                "comtrs": usable_comtrs(row.get("comtrs"), row.get("county_cd")),
                "grower_id": (row.get("grower_id") or "").strip(),
                "adj": 0.0,
                "adj_seen": set(),
                "parts": [],
                "held_n": 0,
            }
            timber_apps[use_no] = rec
        if (row.get("adjuvant") or "").strip().upper() == "Y":
            prd = to_float(row.get("lbs_prd_used")) or 0.0
            mark = (row.get("prodno"), round(prd, 6))
            if mark not in rec["adj_seen"]:
                rec["adj_seen"].add(mark)
                rec["adj"] += prd
            continue
        name = (row.get("chemname") or "").strip()
        lbs = to_float(row.get("lbs_chm_used"))
        if not name or lbs is None:
            continue
        if (2025, use_no, name) in held_keys:
            rec["held_n"] += 1
            continue
        rec["parts"].append((name, lbs))
    for rec in timber_apps.values():
        if not rec["parts"] and not rec["held_n"]:
            continue
        county = counties.get(rec["county_cd"], rec["county_cd"])
        if not rec["comtrs"]:
            continue
        _lat, _lon, hit, flag = place_section(rec["comtrs"], indexes, placed_cache)
        if not hit:
            continue
        if rec["parts"]:
            timber_rows.append({
                "year": 2025,
                "county": county,
                "grower_id": rec["grower_id"],
                "huc12": hit["huc12"],
                "huc12_name": hit.get("name") or "",
                "lbs_parts": rec["parts"],
                "adjuvant_lbs": rec["adj"],
                "straddle": 1 if flag else 0,
                "held_records": rec["held_n"],
            })

    return {
        "applications": apps_total,
        "pesticide_lbs": round(lbs_total, 2),
        "held_out_lbs": round(held_total, 2),
        "placed_lbs": round(coverage["placed_lbs"] - placed_before, 2),
        "source": "records-request release, not yet in the published archive",
    }


def herbicide_app_count(chem_apps, multi_rows, chem_names):
    total = sum(chem_apps.values())
    for row in multi_rows:
        codes = [c for c in str(row.get("chem_codes") or "").split("|") if c]
        k = 0
        for code in codes:
            name = chem_names.get(code, "")
            if is_herbicide(name):
                k += 1
        if k > 1:
            total -= (k - 1) * int(float(row.get("applications") or 0))
    return max(0, total)


def place_oregon(indexes, names):
    oregon = {"applications": 0, "acres": 0.0, "placed": 0, "unplaced": 0, "huc12": defaultdict(lambda: [0.0, 0]), "huc8": defaultdict(lambda: [0.0, 0])}
    for cell in fetch_oregon_cells():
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
    oregon["names"] = names
    return oregon


def build_rankings(rank_years, names, oregon, years):
    latest = 2025 if 2025 in rank_years else max(rank_years)
    prior = 2024 if 2024 in rank_years else None

    def huc8_pair(year):
        units = rank_years.get(year, {}).get("huc8", {})
        return {
            "year": year,
            "herbicides": rank_rows(units, "herb_lbs", "huc8", 10),
            "all_pesticides": rank_rows(units, "lbs", "huc8", 10),
        }

    regions = []
    latest_huc4 = rank_years.get(latest, {}).get("huc4", {})
    for row in rank_rows(latest_huc4, "herb_lbs", "huc4", 50):
        code = row["huc"]
        local_huc8 = {h: rec for h, rec in rank_years[latest]["huc8"].items() if h.startswith(code)}
        local_huc10 = {h: rec for h, rec in rank_years[latest]["huc10"].items() if h.startswith(code)}
        regions.append({
            "huc4": code,
            "name": row["name"],
            "herbicide_pounds": row["pounds"],
            "main_county": row["main_county"],
            "deep_link": "/?tab=data&view=watersheds&region=%s" % code,
            "top_huc8_herbicides": rank_rows(local_huc8, "herb_lbs", "huc8", 10),
            "top_huc10_herbicides": rank_rows(local_huc10, "herb_lbs", "huc10", 10),
        })
    regions.sort(key=lambda r: (-r["herbicide_pounds"], r["huc4"]))
    for i, row in enumerate(regions, 1):
        row["rank"] = i

    oregon_rows = []
    for code, vals in sorted(oregon["huc8"].items(), key=lambda kv: (-kv[1][1], kv[0]))[:10]:
        oregon_rows.append({
            "rank": len(oregon_rows) + 1,
            "name": names.get(code) or code,
            "huc": code,
            "applications": int(vals[1]),
            "acres": round(vals[0], 2),
            "unit": "applications_and_acres",
        })

    latest_block = huc8_pair(latest)
    out = {
        "title": "California most-sprayed watersheds",
        "year": latest,
        "year_note": "2025 is CDPR Pesticide Use Report data released on a records request and not yet in the published annual archive." if latest == 2025 else "",
        "ranking_deep_link": "/?tab=data&view=watersheds",
        "geography": "USGS Watershed Boundary Dataset",
        "placement": "Each California record is placed by survey section at the official CDPR section centroid. The section is assigned to the watershed that contains that centroid.",
        "pounds": "Sum of active-ingredient pounds. Adjuvant products are excluded. Extreme timberland records are held out and listed separately.",
        "herbicide_classification": {
            "source": "SprayMap ranking herbicide list, fuller than the map colour rule",
            "rule": "An active ingredient is a herbicide when its CDPR chemical name matches the ranking herbicide list. Sulfur is a fungicide. Petroleum and mineral oils are adjuvants. Salts and esters of the same active ingredient are combined in the top-chemicals column.",
        },
        "why_two_rankings": "Total pesticide pounds are dominated by sulfur, oils and fumigants. The herbicide ranking is the one to use when the question is which watersheds received the most herbicide.",
        "california_huc8_top10_herbicides": latest_block["herbicides"],
        "california_huc8_top10_all_pesticides": latest_block["all_pesticides"],
        "california_huc4_herbicides": [
            {
                "rank": row["rank"],
                "name": row["name"],
                "huc": row["huc4"],
                "main_county": row["main_county"],
                "pounds": row["herbicide_pounds"],
                "deep_link": row["deep_link"],
            }
            for row in regions[:10]
        ],
        "regions": regions,
        "oregon_huc8": oregon_rows,
        "oregon_note": "Oregon mapped records have application counts and acres, not pounds. They are listed separately.",
        "coverage_warning": "Only California has comparable statewide pound data on this site. These rankings are not a national census.",
        "years_california": years,
    }
    if prior:
        prior_block = huc8_pair(prior)
        out["california_huc8_2024_herbicides"] = prior_block["herbicides"]
        out["california_huc8_2024_all_pesticides"] = prior_block["all_pesticides"]
        out["prior_year"] = prior
    return out


def write_timber(timber_rows, years, flagged):
    print("fetch operator names", flush=True)
    try:
        op_names = fetch_operator_names()
    except Exception as exc:  # noqa: BLE001
        print("operator names unavailable", exc, flush=True)
        op_names = {}
    held_by_place = defaultdict(int)
    counties = load_county_names()
    for row in flagged:
        held_by_place[(row["year"], row["county"])] += 1

    grouped = {}
    private_lbs = 0.0
    unknown_lbs = 0.0
    named_lbs = 0.0
    year_apps = defaultdict(set)
    for row in timber_rows:
        published = op_names.get(row["grower_id"]) or ""
        company = public_label(published)
        for chemical, lbs in row["lbs_parts"]:
            if company == "Private landowners":
                private_lbs += lbs
            elif company == "Unknown":
                unknown_lbs += lbs
            else:
                named_lbs += lbs
            key = (row["year"], row["county"], company, chemical or "Not reported", row["huc12"], row["huc12_name"])
            rec = grouped.get(key)
            if rec is None:
                rec = {"lbs": 0.0, "applications": 0, "adjuvant_lbs": 0.0, "straddle_applications": 0, "held_out_records": 0}
                grouped[key] = rec
            rec["lbs"] += lbs
            rec["applications"] += 1
            rec["straddle_applications"] += row["straddle"]
            rec["held_out_records"] = held_by_place.get((row["year"], row["county"]), 0)
        # Adjuvant pounds stay with the application, attached once on the first chemical row.
        if row["lbs_parts"]:
            first = row["lbs_parts"][0][0] or "Not reported"
            key = (row["year"], row["county"], company, first, row["huc12"], row["huc12_name"])
            if key in grouped:
                grouped[key]["adjuvant_lbs"] += row["adjuvant_lbs"]

    timber_dir = os.path.join(ROOT, "data", "timberland")
    csv_path = os.path.join(timber_dir, "trends.csv")
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "county", "company", "chemical", "huc12", "watershed", "pounds", "applications", "adjuvant_product_pounds", "straddle_applications", "held_out_records"])
        for key, rec in sorted(grouped.items()):
            year, county, company, chemical, huc12, watershed = key
            w.writerow([year, county, company, chemical, huc12, watershed, round(rec["lbs"], 4), rec["applications"], round(rec["adjuvant_lbs"], 4), rec["straddle_applications"], rec["held_out_records"]])

    total = named_lbs + private_lbs + unknown_lbs
    summary = {
        "site_code": TIMBER_SITE,
        "site_name": "FOREST, TIMBERLAND",
        "years": years,
        "rows": len(grouped),
        "named_lbs": round(named_lbs, 2),
        "private_landowner_lbs": round(private_lbs, 2),
        "unknown_lbs": round(unknown_lbs, 2),
        "unknown_share_of_lbs": round(unknown_lbs / total, 4) if total else 0,
        "held_out_chemical_lines": len(flagged),
        "held_out_lbs": round(sum(r["pounds"] for r in flagged), 2),
        "note": "Company names come from operator names the site already publishes. Private individuals, couples, family trusts, and care-of personal names are grouped as Private landowners. Operators with no published name are Unknown. Each ingredient's pounds are listed under that ingredient. Extreme records are held out and listed in flagged_records.json.",
    }
    write_json(os.path.join(timber_dir, "summary.json"), summary, compact=False)


def write_sensitivity(rank_years, sensitivity, flagged):
    report = {"years": {}, "held_out_effect": []}
    for year, max_app in sensitivity.items():
        units = rank_years.get(int(year), {}).get("huc8", {})
        top = rank_rows(units, "lbs", "huc8", 10)
        top_h = rank_rows(units, "herb_lbs", "huc8", 10)
        rows = []
        for label, ranked, key in (("all_pesticides", top, "lbs"), ("herbicides", top_h, "herb_lbs")):
            for item in ranked:
                biggest = max_app.get(item["huc"])
                if not biggest:
                    continue
                remaining = item["pounds"] - biggest["lbs"] if key == "lbs" else None
                rows.append({
                    "ranking": label,
                    "huc": item["huc"],
                    "name": item["name"],
                    "rank": item["rank"],
                    "pounds": item["pounds"],
                    "largest_application_lbs": biggest["lbs"],
                    "largest_application_share": round(biggest["lbs"] / item["pounds"], 4) if item["pounds"] else 0,
                    "would_leave_top10_if_removed": bool(remaining is not None and len(ranked) == 10 and remaining < ranked[-1]["pounds"] and item["rank"] < 10),
                })
        report["years"][year] = rows
    # Held-out timber lines are small next to HUC8 totals; record the largest one per year.
    by_year = defaultdict(list)
    for row in flagged:
        by_year[row["year"]].append(row)
    for year, rows in sorted(by_year.items()):
        biggest = max(rows, key=lambda r: r["pounds"])
        report["held_out_effect"].append({
            "year": year,
            "largest_held_out_lbs": biggest["pounds"],
            "use_no": biggest["use_no"],
            "county": biggest["county"],
        })
    path = os.environ.get("SPRAYMAP_SENSITIVITY_OUT") or os.path.join("/tmp", "rank_sensitivity.json")
    write_json(path, report, compact=False)


if __name__ == "__main__":
    main()
