#!/usr/bin/env python3
"""Build a simplified CAL FIRE timber harvest plan layer.

Source: CAL FIRE Forest Practice GIS, Timber Harvesting Plans public view.
https://services1.arcgis.com/jUJYIo9tSA7EHvfZ/arcgis/rest/services/CAL_FIRE_Timber_Harvest_Plans_Service_view_Public/FeatureServer/0

Unit polygons are dissolved by plan number. Private timber-owner names are
grouped the same way as the timberland table. The raw download stays outside
the repository.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo_util import esri_rings_to_geom, geom_to_geojson, polygonal_only, query_arcgis, simplify_geom, write_json
from timber_names import public_label

LAYER = (
    "https://services1.arcgis.com/jUJYIo9tSA7EHvfZ/arcgis/rest/services/"
    "CAL_FIRE_Timber_Harvest_Plans_Service_view_Public/FeatureServer/0"
)
FIELDS = "HD_NUM,TIMBEROWNR,LANDOWNER,PLAN_STAT,APPROVED,GIS_ACRES,UNIT,COUNTY"


def day(value):
    if value in (None, ""):
        return ""
    try:
        stamp = int(value) / 1000
    except (TypeError, ValueError):
        return str(value)
    return datetime.fromtimestamp(stamp, timezone.utc).strftime("%Y-%m-%d")


def owner_label(timber, land):
    raw = (timber or "").strip() or (land or "").strip()
    label = public_label(raw)
    if label == "Unknown":
        return "Unknown"
    return label


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "timber_harvest", "plans.geojson"))
    args = ap.parse_args()

    plans = {}
    n = 0
    for feat in query_arcgis(LAYER, "1=1", FIELDS, page=200, geometry=True, offset_tol=0.0003):
        n += 1
        attrs = feat.get("attributes") or {}
        plan = str(attrs.get("HD_NUM") or "").strip()
        if not plan:
            continue
        geom = esri_rings_to_geom((feat.get("geometry") or {}).get("rings") or [])
        rec = plans.get(plan)
        if rec is None:
            rec = {
                "plan": plan,
                "county": attrs.get("COUNTY") or "",
                "timber_owner": owner_label(attrs.get("TIMBEROWNR"), attrs.get("LANDOWNER")),
                "status": attrs.get("PLAN_STAT") or "",
                "approved": day(attrs.get("APPROVED")),
                "acres": 0.0,
                "units": set(),
                "geoms": [],
            }
            plans[plan] = rec
        rec["acres"] += float(attrs.get("GIS_ACRES") or 0)
        unit = str(attrs.get("UNIT") or "").strip()
        if unit:
            rec["units"].add(unit)
        if geom is not None and not geom.is_empty:
            rec["geoms"].append(geom)
        if n % 2000 == 0:
            print("features", n, "plans", len(plans), flush=True)

    features = []
    for plan, rec in sorted(plans.items()):
        if not rec["geoms"]:
            continue
        geom = polygonal_only(unary_union(rec["geoms"]))
        if geom is None or geom.is_empty:
            continue
        geom = simplify_geom(geom, 0.0008)
        gj = geom_to_geojson(geom, 4)
        if not gj:
            continue
        features.append({
            "type": "Feature",
            "properties": {
                "plan": plan,
                "county": rec["county"],
                "units": ", ".join(sorted(rec["units"])) or "Not reported",
                "timber_owner": rec["timber_owner"],
                "status": rec["status"] or "Not reported",
                "approved": rec["approved"] or "Not reported",
                "acres": round(rec["acres"], 2),
            },
            "geometry": gj,
        })

    out = {
        "type": "FeatureCollection",
        "source": "CAL FIRE Forest Practice GIS, Timber Harvesting Plans public view",
        "note": "Approved timber harvest plan boundaries. These are plan areas, not confirmed spraying.",
        "features": features,
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    write_json(args.out, out)
    print("unit features", n, "plans", len(features), "bytes", os.path.getsize(args.out), flush=True)


if __name__ == "__main__":
    main()
