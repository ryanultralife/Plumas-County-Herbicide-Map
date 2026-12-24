#!/usr/bin/env python3
"""Summarise the USACE Mobile District '2025 Spray Paths' layer (Bankhead Lake, Black Warrior-Tombigbee).

Reads the raw GeoJSON pulls (layer 0 = spray track lines, layer 1 = spray swath polygons),
groups features by source track file and month label, and writes one catalogue row per group.
Nothing here is staged: the layer is catalogued for review (see README.md).

Usage: summarize_bankhead_spray_paths.py <layer0.geojson> <layer1.geojson> <counties_cb_dir> <out.csv>
"""
import csv, hashlib, json, sys
from collections import defaultdict
from shapely.geometry import shape, Polygon, MultiPolygon
from shapely.ops import unary_union, transform as sht
import pyproj
from shp_poly import read_polys

l0_path, l1_path, counties_dir, out_path = sys.argv[1:5]
ACRE = 4046.8564224
to_utm = pyproj.Transformer.from_crs(4326, 26916, always_xy=True).transform
to_ll = pyproj.Transformer.from_crs(26916, 4326, always_xy=True).transform

counties = []
for rec, rings in read_polys(counties_dir + "/cb_2023_us_county_20m"):
    if rec["STATEFP"] == "01":
        counties.append((rec["NAME"], MultiPolygon([Polygon(r).buffer(0) for r in rings])))

def county_of(pt_ll):
    for name, poly in counties:
        if poly.contains(pt_ll):
            return name
    return ""

groups = defaultdict(list)
counts = defaultdict(int)

# Layer 1: swath polygons
for f in json.load(open(l1_path))["features"]:
    p = f["properties"]
    key = (1, p.get("FolderPath") or "(no source file recorded)", p.get("PopupInfo") or "")
    groups[key].append(sht(to_utm, shape(f["geometry"])))
    counts[key] += 1

# Layer 0: track lines, dropping exact duplicate geometries (same geometry uploaded twice)
seen = set()
dupes = 0
for f in json.load(open(l0_path))["features"]:
    p = f["properties"]
    g = shape(f["geometry"])
    h = hashlib.md5(g.wkb).hexdigest()
    if h in seen:
        dupes += 1
        continue
    seen.add(h)
    key = (0, p.get("FolderPath") or "(no source file recorded)", p.get("PopupInfo") or "")
    groups[key].append(sht(to_utm, g))
    counts[key] += 1

rows = []
for key in sorted(groups, key=lambda k: (k[2], k[0], k[1])):
    layer, src, month = key
    u = unary_union(groups[key])
    rp = u.representative_point()
    lon, lat = to_ll(rp.x, rp.y)
    from shapely.geometry import Point
    rows.append({
        "layer": layer,
        "geometry": "spray swath polygons" if layer == 1 else "spray track lines",
        "source_file_label": src,
        "month_label": month,
        "features": counts[key],
        "swath_union_acres_derived": round(u.area / ACRE, 2) if layer == 1 else "",
        "track_length_km": round(u.length / 1000, 2) if layer == 0 else "",
        "rep_lat": round(lat, 5),
        "rep_lon": round(lon, 5),
        "county": county_of(Point(lon, lat)),
    })

with open(out_path, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

poly_rows = [r for r in rows if r["layer"] == 1]
line_rows = [r for r in rows if r["layer"] == 0]
print("groups", len(rows), "polygon features", sum(r["features"] for r in poly_rows),
      "line features kept", sum(r["features"] for r in line_rows), "exact duplicate lines dropped", dupes)
print("sum of per-group swath union acres", round(sum(r["swath_union_acres_derived"] for r in poly_rows), 2))
print("track km", round(sum(r["track_length_km"] for r in line_rows), 2))
