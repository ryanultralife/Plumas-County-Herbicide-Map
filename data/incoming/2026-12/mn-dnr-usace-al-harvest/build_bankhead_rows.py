#!/usr/bin/env python3
"""Build staging rows for USACE Mobile District '2025 Spray Paths', Bankhead Lake (Alabama).

Row unit: one row per month label and county (June/August 2025 x Walker/Jefferson).
The layer's features are GPS spray-track fragments (3,031 swath polygons of median ~40 m2 and
15 unique track lines), not separate treatments, so they are grouped by the only date given
(month) and by county. Swath polygons give the location; track lines follow the same passes and
are not added as rows.

Usage: build_bankhead_rows.py <layer0_lines.geojson> <layer1_polygons.geojson> <counties_cb_dir> <out.csv>
"""
import csv, json, sys
from collections import defaultdict
from shapely.geometry import shape, Polygon, MultiPolygon, Point
from shapely.ops import unary_union, transform as sht
import pyproj
from shp_poly import read_polys

l0_path, l1_path, counties_dir, out_path = sys.argv[1:5]
SOURCE_KEY = "al_usace_bankhead_2025_spray_paths"
MONTHS = {"June": 6, "August": 8}
to_utm = pyproj.Transformer.from_crs(4326, 26916, always_xy=True).transform
to_ll = pyproj.Transformer.from_crs(26916, 4326, always_xy=True).transform

counties = []
for rec, rings in read_polys(counties_dir + "/cb_2023_us_county_20m"):
    if rec["STATEFP"] == "01":
        counties.append((rec["NAME"], MultiPolygon([Polygon(r).buffer(0) for r in rings])))

def county_of(geom):
    p = geom.representative_point()
    for name, poly in counties:
        if poly.contains(p):
            return name
    return None

polys = defaultdict(list)
for f in json.load(open(l1_path))["features"]:
    g = shape(f["geometry"])
    polys[(f["properties"]["PopupInfo"], county_of(g))].append(g)

lines = defaultdict(int)
seen = set()
for f in json.load(open(l0_path))["features"]:
    g = shape(f["geometry"])
    if g.wkb in seen:
        continue
    seen.add(g.wkb)
    lines[(f["properties"]["PopupInfo"], county_of(g))] += 1

rows = []
for (month, county) in sorted(polys, key=lambda k: (MONTHS[k[0]], k[1])):
    u = unary_union([sht(to_utm, g) for g in polys[(month, county)]])
    rp = u.representative_point()
    lon, lat = to_ll(rp.x, rp.y)
    assert county_of(Point(lon, lat)) == county
    m = MONTHS[month]
    raw = {
        "waterbody": "Bankhead Lake (Black Warrior-Tombigbee)",
        "month": f"2025-{m:02d}",
        "date_precision": "month",
        "month_label_as_given": month,
        "product": "not recorded",
        "acres": "not recorded",
        "swath_polygon_fragments": len(polys[(month, county)]),
        "track_line_fragments": lines.get((month, county), 0),
        "location": "representative point of the union of swath polygons for this month and county",
        "layer": "2025 Spray Paths (USACE Mobile District ArcGIS Online)",
        "confidence_treatment": "high",
        "confidence_detail": "low",
    }
    rows.append({
        "state_abbr": "AL",
        "source_key": SOURCE_KEY,
        "record_id": f"{SOURCE_KEY}_2025_{m:02d}_{county.lower()}",
        "year": 2025,
        "county": county,
        "operator": "US Army Corps of Engineers, Mobile District",
        "activity": "Aquatic invasive plant herbicide spraying (spray paths)",
        "chemical": "Herbicide (product not recorded)",
        "helicopter": "",
        "acres": "",
        "lat": round(lat, 5),
        "lon": round(lon, 5),
        "raw_props": json.dumps(raw, sort_keys=True),
    })

with open(out_path, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(r["record_id"], r["county"], r["lat"], r["lon"], r["raw_props"])
