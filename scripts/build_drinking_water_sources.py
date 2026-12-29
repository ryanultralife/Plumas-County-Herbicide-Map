#!/usr/bin/env python3
"""Build simplified drinking-water source overlays.

Public service-area polygons only. Exact intake locations are not published
here, and contact names, phones and emails are dropped.
"""
from __future__ import annotations

import csv
import io
import json
import os
import sys
import urllib.parse
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo_util import (  # noqa: E402
    esri_rings_to_geom,
    fetch_json,
    geom_to_geojson,
    query_arcgis,
    simplify_geom,
    write_json,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SABL = "https://gispublic.waterboards.ca.gov/portalserver/rest/services/Drinking_Water/California_Drinking_Water_System_Area_Boundaries/FeatureServer/0"
EPA = "https://services.arcgis.com/cJ9YHowT8TU7DUyn/ArcGIS/rest/services/Water_System_Boundaries/FeatureServer/0"
F2F = "https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_ForeststoFaucets_02/MapServer/2"

SOURCE_LABEL = {
    "SW": "Surface water",
    "SWP": "Purchased surface water",
    "GW": "Groundwater",
    "GWP": "Purchased groundwater",
    "GU": "Groundwater under the influence of surface water",
    "GUP": "Purchased groundwater under the influence of surface water",
}


def source_class(code):
    code = (code or "").strip().upper()
    if code in ("SW", "SWP", "GU", "GUP"):
        return "surface"
    if code in ("GW", "GWP"):
        return "groundwater"
    return "unknown"


def load_ca_sources(path):
    out = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            pws = (row.get("Water System No") or "").strip()
            code = (row.get("Primary Water Source Type CODE") or "").strip().upper()
            if pws and pws not in out:
                out[pws] = code
    return out


def load_epa_sources(zip_path):
    out = {}
    with zipfile.ZipFile(zip_path) as zf:
        name = next(n for n in zf.namelist() if n.lower().endswith(".csv"))
        with zf.open(name) as raw:
            text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
            for row in csv.DictReader(text):
                pws = (row.get("PWSID") or row.get("pwsid") or "").strip()
                code = (row.get("PRIMARY_SOURCE_CODE") or row.get("Primary Source Code") or "").strip().upper()
                if pws:
                    out[pws] = code
    return out


def sabl_features(ca_sources):
    fields = "SABL_PWSID,WATER_SYSTEM_NUMBER,WATER_SYSTEM_NAME,COUNTY,POPULATION,BOUNDARY_TYPE,ACTIVITY_STATUS_CD,FEDERAL_CLASSIFICATION"
    feats = []
    for feat in query_arcgis(SABL, "1=1", fields, page=500, geometry=True, order_field="OBJECTID_1"):
        attrs = feat.get("attributes") or {}
        status = (attrs.get("ACTIVITY_STATUS_CD") or "").strip().upper()
        if status and status not in ("A", "ACTIVE"):
            continue
        btype = (attrs.get("BOUNDARY_TYPE") or "").strip()
        if btype and btype.lower() not in ("water service area", "jurisdictional", "jurisdictional area"):
            # Keep service areas; skip wholesaler-only outlines when labelled as such.
            if "whole" in btype.lower():
                continue
        pws = (attrs.get("WATER_SYSTEM_NUMBER") or attrs.get("SABL_PWSID") or "").strip()
        code = ca_sources.get(pws) or ca_sources.get(pws.replace("CA", "CA"))
        geom = simplify_geom(esri_rings_to_geom((feat.get("geometry") or {}).get("rings") or []), 0.0015)
        gj = geom_to_geojson(geom, 5)
        if not gj:
            continue
        feats.append({
            "type": "Feature",
            "properties": {
                "pwsid": pws,
                "name": attrs.get("WATER_SYSTEM_NAME") or pws,
                "county": attrs.get("COUNTY") or "",
                "population": attrs.get("POPULATION"),
                "source_code": code or "",
                "source": SOURCE_LABEL.get(code or "", "Source not reported"),
                "source_class": source_class(code),
                "boundary": btype or "Water Service Area",
            },
            "geometry": gj,
        })
    return feats


def epa_state_features(state, epa_sources, page=400):
    # EPA PWSID starts with the state abbreviation.
    where = "PWSID LIKE '%s%%'" % state
    # Field names vary; request a conservative set and read what comes back.
    fields = "*"
    feats = []
    try:
        iterator = query_arcgis(EPA, where, fields, page=page, geometry=True)
    except Exception:
        where = "STATE = '%s'" % state
        iterator = query_arcgis(EPA, where, fields, page=page, geometry=True)
    for feat in iterator:
        attrs = feat.get("attributes") or feat.get("properties") or {}
        pws = str(attrs.get("PWSID") or attrs.get("pwsid") or "").strip()
        code = epa_sources.get(pws, "")
        geom_obj = feat.get("geometry") or {}
        if "rings" in geom_obj:
            geom = esri_rings_to_geom(geom_obj.get("rings") or [])
        else:
            continue
        geom = simplify_geom(geom, 0.004)
        gj = geom_to_geojson(geom, 4)
        if not gj:
            continue
        feats.append({
            "type": "Feature",
            "properties": {
                "pwsid": pws,
                "name": attrs.get("PWS_NAME") or attrs.get("SYS_NAME") or attrs.get("NAME") or pws,
                "source_code": code,
                "source": SOURCE_LABEL.get(code, "Source not reported"),
                "source_class": source_class(code),
                "modeled": attrs.get("Method") or attrs.get("SOURCE") or "",
            },
            "geometry": gj,
        })
    return feats


def f2f_ca(huc12_fc):
    ranks = {}
    offset = 0
    while True:
        url = (F2F + "/query?where=" + urllib.parse.quote("HUC12 LIKE '18%' OR HUC12 LIKE '16%' OR HUC12 LIKE '15%' OR HUC12 LIKE '14%' OR HUC12 LIKE '17%'")
               + "&outFields=HUC12,IMP_R,NAME&returnGeometry=false&resultOffset=" + str(offset) + "&resultRecordCount=2000&f=json")
        data = fetch_json(url)
        batch = data.get("features") or []
        if not batch:
            break
        for feat in batch:
            attrs = feat.get("attributes") or {}
            huc = str(attrs.get("huc12") or attrs.get("HUC12") or "")
            if huc:
                ranks[huc] = attrs.get("imp_r") if attrs.get("imp_r") is not None else attrs.get("IMP_R")
        if len(batch) < 2000:
            break
        offset += len(batch)
    feats = []
    for feat in huc12_fc.get("features") or []:
        props = dict(feat.get("properties") or {})
        huc = str(props.get("huc12") or "")
        if huc not in ranks:
            continue
        props["imp_r"] = ranks[huc]
        props["name"] = props.get("name") or huc
        feats.append({"type": "Feature", "properties": {
            "huc12": huc,
            "name": props["name"],
            "imp_r": ranks[huc],
        }, "geometry": feat.get("geometry")})
    return feats


def main():
    raw = os.environ.get("SPRAYMAP_WATER_DIR") or os.path.join(ROOT, "data", "raw", "water")
    wbd = os.environ.get("SPRAYMAP_HUC12_CA") or os.path.join(ROOT, "data", "watersheds", "huc12_ca.geojson")
    out_dir = os.path.join(ROOT, "data", "drinking_water")
    os.makedirs(out_dir, exist_ok=True)

    ca_sources = load_ca_sources(os.path.join(raw, "ca_pws_facilities.csv"))
    print("CA systems with source type", len(ca_sources), flush=True)
    print("fetch SABL", flush=True)
    ca_feats = sabl_features(ca_sources)
    write_json(os.path.join(out_dir, "ca_service_areas.geojson"), {
        "type": "FeatureCollection",
        "properties": {
            "note": "Public water system service areas. Exact intake locations are not public.",
            "sources": [
                "California State Water Resources Control Board, Drinking Water System Area Boundaries",
                "California Drinking Water Watch public water system information, primary source type",
            ],
        },
        "features": ca_feats,
    })
    print("CA service areas", len(ca_feats), flush=True)

    epa_sources = load_epa_sources(os.path.join(raw, "SDWA_system_search_download.zip"))
    print("EPA systems with source type", len(epa_sources), flush=True)
    # Other states that already have a water-test map on the site.
    for state in ("IA", "RI", "MN", "TX", "AL", "KS", "TN", "OR"):
        print("EPA", state, flush=True)
        try:
            feats = epa_state_features(state, epa_sources)
        except Exception as exc:  # noqa: BLE001
            print("  failed", state, exc, flush=True)
            feats = []
        write_json(os.path.join(out_dir, "service_areas_%s.geojson" % state.lower()), {
            "type": "FeatureCollection",
            "features": feats,
        })
        print(" ", state, len(feats), flush=True)

    if os.path.exists(wbd):
        print("F2F join", flush=True)
        huc12 = json.load(open(wbd, encoding="utf-8"))
        feats = f2f_ca(huc12)
        write_json(os.path.join(out_dir, "f2f_ca.geojson"), {
            "type": "FeatureCollection",
            "properties": {
                "note": "Forests to Faucets 2.0 importance ranking for surface drinking water, joined to USGS HUC12. Intake locations are not shown.",
            },
            "features": feats,
        })
        print("F2F CA", len(feats), flush=True)

    write_json(os.path.join(out_dir, "sources.json"), {
        "intake_locations_public": False,
        "tnc_2012": "Not included. The ArcGIS item is public, but its license field is empty, so redistribution terms are not clear.",
        "layers": {
            "ca_service_areas": "SWRCB SABL joined to Drinking Water Watch primary source type",
            "other_states": "EPA public water system service areas joined to ECHO SDWA primary source",
            "f2f": "USDA Forest Service Forests to Faucets 2.0 IMP_R",
        },
        "omitted_fields": ["contact names", "phones", "emails", "intake coordinates", "private intakes"],
    }, compact=False)
    print("done", flush=True)


if __name__ == "__main__":
    main()
