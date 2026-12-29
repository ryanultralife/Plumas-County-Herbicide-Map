#!/usr/bin/env python3
"""Download USGS WBD polygons used by the watershed layers.

Writes simplified GeoJSON under data/raw/wbd by default. National HUC2/HUC4/HUC8
and California plus Oregon HUC12 are enough for the published map.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo_util import esri_rings_to_geom, geom_to_geojson, query_arcgis, simplify_geom, write_json

WBD = "https://hydro.nationalmap.gov/arcgis/rest/services/wbd/MapServer"


def collect(layer, where, fields, tolerance, page=400):
    features = []
    n = 0
    for feat in query_arcgis("%s/%s" % (WBD, layer), where, fields, page=page, geometry=True, offset_tol=tolerance):
        attrs = feat.get("attributes") or {}
        geom = esri_rings_to_geom((feat.get("geometry") or {}).get("rings") or [])
        geom = simplify_geom(geom, tolerance)
        gj = geom_to_geojson(geom, 5)
        if not gj:
            continue
        props = {}
        for key in fields.split(","):
            key = key.strip()
            val = attrs.get(key)
            if val is None:
                val = attrs.get(key.upper()) or attrs.get(key.lower())
            props[key.lower()] = val
        features.append({"type": "Feature", "properties": props, "geometry": gj})
        n += 1
        if n % 500 == 0:
            print("  ", where, n, flush=True)
    return {"type": "FeatureCollection", "features": features}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.environ.get("SPRAYMAP_WBD_DIR") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "raw", "wbd"))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    jobs = [
        ("huc2.geojson", 1, "1=1", "huc2,name,states", 0.02, 50),
        ("huc4.geojson", 2, "1=1", "huc4,name,states", 0.012, 150),
        ("huc8.geojson", 4, "1=1", "huc8,name,states", 0.006, 250),
        ("huc12_ca.geojson", 6, "states LIKE '%CA%'", "huc12,name,states", 0.0012, 25),
        ("huc12_or.geojson", 6, "states LIKE '%OR%'", "huc12,name,states", 0.0015, 25),
        ("huc10_ca.geojson", 5, "states LIKE '%CA%'", "huc10,name,states", 0.002, 25),
    ]
    for name, layer, where, fields, tol, page in jobs:
        path = os.path.join(args.out, name)
        if os.path.exists(path) and os.path.getsize(path) > 1000:
            print("have", path, flush=True)
            continue
        print("fetch", name, flush=True)
        fc = collect(layer, where, fields, tol, page=page)
        write_json(path, fc)
        print("wrote", path, "features", len(fc["features"]), "bytes", os.path.getsize(path), flush=True)


if __name__ == "__main__":
    main()
