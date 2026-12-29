#!/usr/bin/env python3
"""Build the public water-system location lookup used by the water-test map.

Placement follows the Plumas public water systems layer:
service-area centroid from the State Water Board SABL layer when the state
maps a boundary, otherwise the town centroid of the system's city.

The committed lookup stores system id, public name, city, county, coordinates,
and method. It does not store street addresses, phone numbers, or contact names.

Usage:
    python3 data/water-monitoring/build_pws_lookup.py --out data/water_tests/pws_locations.json
"""

from __future__ import annotations

import argparse
import json
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SABL = (
    "https://gispublic.waterboards.ca.gov/portalserver/rest/services/"
    "Drinking_Water/California_Drinking_Water_System_Area_Boundaries/FeatureServer/0/query"
)
NOMINATIM = "https://nominatim.openstreetmap.org/search"

# Public water system ids matched from the result files and the state's
# published system lists (SDWIS / county EDT summaries already in the repo).
SYSTEMS = {
    "CA3110024": {"name": "Placer County Water Agency, Alta", "match": "PCWA Alta"},
    "CA3110025": {"name": "Placer County Water Agency, Foothill/Sunset", "match": "PCWA Foothill, Sunset, and American River"},
    "CA3110005": {"name": "Placer County Water Agency, Auburn/Bowman", "match": "PCWA Auburn and Bowman"},
    "CA3110006": {"name": "Placer County Water Agency, Colfax", "match": "PCWA Colfax"},
    "CA3110035": {"name": "Placer County Water Agency, Weimar", "match": "PCWA Weimar"},
    "CA3110050": {"name": "Placer County Water Agency, Applegate", "match": "PCWA Applegate"},
    "CA3110124": {"name": "Placer County Water Agency, Monte Vista", "match": "PCWA Monte Vista"},
    "CA0910001": {"name": "El Dorado Irrigation District, Main", "match": "EID triennial treatment-plant results"},
    "CA0910002": {"name": "South Tahoe Public Utility District", "match": "STPUD well results"},
    "CA3110001": {"name": "North Tahoe Public Utility District, Tahoe Main", "match": "NTPUD Tahoe Main"},
    "CA3110023": {"name": "North Tahoe Public Utility District, Carnelian Woods", "match": "NTPUD Carnelian Woods"},
    "CA3110010": {"name": "Tahoe City Public Utility District, Main", "match": "TCPUD Tahoe City Main"},
    "CA3110044": {"name": "Tahoe City Public Utility District, Alpine Peaks", "match": "TCPUD Alpine Peaks"},
    "CA3100029": {"name": "Tahoe City Public Utility District, Timberland", "match": "TCPUD Timberland"},
    "CA3110042": {"name": "Tahoe City Public Utility District, Tahoe Swiss Village", "match": "TCPUD Tahoe Swiss Village"},
    "CA3110043": {"name": "Tahoe City Public Utility District, Madden Creek", "match": "TCPUD Madden Creek"},
    "CA3110011": {"name": "Tahoe City Public Utility District, McKinney/Quail", "match": "TCPUD McKinney/Quail"},
    "CA3110013": {"name": "Tahoe City Public Utility District, Tahoe Cedars", "match": "TCPUD Tahoe Cedars"},
    "CA0910012": {"name": "Tahoe City Public Utility District, Rubicon", "match": "TCPUD Rubicon"},
}


def fetch_json(url: str) -> dict | list:
    req = urllib.request.Request(url, headers={"User-Agent": "SprayMapWaterTests/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def sabl_centroids(ids: list[str]) -> dict[str, list[dict]]:
    quoted = ",".join("'" + i + "'" for i in ids)
    params = {
        "where": f"WATER_SYSTEM_NUMBER IN ({quoted})",
        "outFields": "WATER_SYSTEM_NUMBER,WATER_SYSTEM_NAME,ADDRESS_CITY_NAME,COUNTY",
        "returnGeometry": "false",
        "returnCentroid": "true",
        "outSR": "4326",
        "f": "json",
    }
    data = fetch_json(SABL + "?" + urllib.parse.urlencode(params))
    out: dict[str, list[dict]] = {}
    for feat in data.get("features") or []:
        attrs = feat.get("attributes") or {}
        centroid = feat.get("centroid") or {}
        pwsid = attrs.get("WATER_SYSTEM_NUMBER")
        if not pwsid or centroid.get("y") is None or centroid.get("x") is None:
            continue
        out.setdefault(pwsid, []).append({
            "lat": float(centroid["y"]),
            "lon": float(centroid["x"]),
            "state_name": attrs.get("WATER_SYSTEM_NAME") or "",
            "city": attrs.get("ADDRESS_CITY_NAME") or "",
            "county": attrs.get("COUNTY") or "",
        })
    return out


def town_centroid(city: str, county: str) -> tuple[float, float] | None:
    if not city:
        return None
    query = f"{city}, {county} County, California" if county else f"{city}, California"
    params = {"q": query, "format": "json", "limit": "1", "countrycodes": "us"}
    rows = fetch_json(NOMINATIM + "?" + urllib.parse.urlencode(params))
    if not rows:
        return None
    return float(rows[0]["lat"]), float(rows[0]["lon"])


def build() -> dict:
    ids = sorted(SYSTEMS)
    sabl = sabl_centroids(ids)
    systems = {}
    for pwsid, meta in SYSTEMS.items():
        hits = sabl.get(pwsid) or []
        row = {
            "pwsid": pwsid,
            "name": meta["name"],
            "match": meta["match"],
            "state_name": hits[0]["state_name"] if hits else "",
            "city": hits[0]["city"] if hits else "",
            "county": hits[0]["county"] if hits else "",
            "lat": None,
            "lon": None,
            "geom": None,
            "sabl_polygons": len(hits),
        }
        if len(hits) == 1:
            row["lat"] = round(hits[0]["lat"], 5)
            row["lon"] = round(hits[0]["lon"], 5)
            row["geom"] = "service_area_centroid"
        elif len(hits) > 1:
            # One public system id with more than one mapped boundary: use the
            # average of the published centroids and say the location is approximate.
            row["lat"] = round(sum(h["lat"] for h in hits) / len(hits), 5)
            row["lon"] = round(sum(h["lon"] for h in hits) / len(hits), 5)
            row["geom"] = "service_area_centroid"
            row["note"] = "State boundary layer returned more than one polygon for this system id; point is the average of those centroids."
        else:
            town = town_centroid(row["city"], row["county"])
            if town:
                row["lat"] = round(town[0], 5)
                row["lon"] = round(town[1], 5)
                row["geom"] = "town_centroid_approx"
        systems[pwsid] = row
    return {
        "source": {
            "name": "California Drinking Water System Area Boundaries (SABL), State Water Resources Control Board Division of Drinking Water",
            "url": "https://gispublic.waterboards.ca.gov/portalserver/rest/services/Drinking_Water/California_Drinking_Water_System_Area_Boundaries/FeatureServer/0",
            "method": "service_area_centroid from returnCentroid, WGS84",
        },
        "fallback_source": {
            "name": "Town centroid via OpenStreetMap Nominatim, from the city on the SABL record",
            "url": "https://nominatim.openstreetmap.org/",
            "method": "town_centroid_approx, used only when SABL has no boundary for that system id",
        },
        "match_sources": [
            "data/water/placer.json system_list (State Water Board EDT / SDWIS names and ids)",
            "data/water/el-dorado.json system_list",
            "https://sdwis.waterboards.ca.gov/PDWW/ system detail pages for PCWA Foothill CA3110025 and Auburn/Bowman CA3110005",
            "PCWA rules: seven drinking water systems Alta, Monte Vista, Colfax, Weimar, Applegate, Auburn/Bowman, and Foothill/Sunset",
        ],
        "privacy": "Street addresses, phone numbers, and contact names from the state system pages are not stored.",
        "systems": systems,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="data/water_tests/pws_locations.json")
    args = parser.parse_args()
    out = Path(args.out)
    if not out.is_absolute():
        out = ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = build()
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    located = sum(1 for s in payload["systems"].values() if s["lat"] is not None)
    print(json.dumps({"systems": len(payload["systems"]), "located": located}, indent=2))


if __name__ == "__main__":
    main()
