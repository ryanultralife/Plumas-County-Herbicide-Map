#!/usr/bin/env python3
"""Build the public water-test map extract from files already in the repository.

Reuses data/water-monitoring/load_water_monitoring.py parsing and classification.
Does not read or write staging.water_monitoring_results, public.applications,
map_agg, map_totals, or data/ingest_log.json.

Monitoring results, not applications. Lab QC, surrogates/recoveries, and
non-pesticide analytes stay off the public extract. Sierra Valley GMD is
excluded entirely.

Usage (paths are relative to the repository root, or absolute):

    python3 data/water-monitoring/build_public_extract.py
    python3 data/water-monitoring/build_public_extract.py --out data/water_tests
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import load_water_monitoring as loader  # noqa: E402

QC_CLASSES = {
    "lab_qc",
    "qc_unassigned_station",
    "matrix_spike",
    "field_duplicate",
    "field_blank",
    "lab_duplicate",
    "trip_blank",
}
NON_PESTICIDE_GROUPS = {
    "conventional_nutrient_bacteria_metal",
    "other",
    "surrogate",
}
# WQP Organics/Pesticide harvests can include related organics that are not pesticides.
NON_PESTICIDE_ANALYTES = {
    "biphenyl",
    "naphthalene",
    "indeno[1,2,3-cd]pyrene",
}
ALREADY_SHOWN_DATASETS = {
    # Same pesticide results already appear on the Plumas CEDEN layer.
    "ceden_plumas_pesticides",
}
# Public water-system layers already show Plumas drinking-water test records.
# Those source files also have no coordinates, so they stay off this layer.
PRIVACY_COARSEN_DECIMALS = 2  # about 1 km; 3 decimals is too precise for a private well
PLUMAS_PWS_PATH = "data/water_systems_plumas.json"
PWS_LOOKUP_PATH = "data/water_tests/pws_locations.json"
PCWA_SYSTEM_IDS = {
    "Alta": "CA3110024",
    "American River": "CA3110025",
    "Applegate": "CA3110050",
    "Auburn": "CA3110005",
    "Bowman": "CA3110005",
    "Colfax": "CA3110006",
    "Foothill": "CA3110025",
    "Monte Vista": "CA3110124",
    "Sunset": "CA3110025",
    "Weimar": "CA3110035",
}
DRINKING_WATER_DATASETS = {
    "pcwa_pesticide_herbicide",
    "eid_triennial_soc",
    "stpud_well_soc",
    "north_tahoe_pud_source_water",
    "tcpud_glyphosate",
    "plumas_sdwis_pesticides",
    "chester_pud_pesticides",
}
NID_BAD_LAT_NOTE = "latitude_dms_raw outside California"
SAILORS_RAVINE_2020 = {
    "lat": 38.0 + 56.0 / 60.0 + 13.0 / 3600.0,
    "lon": -(121.0 + 10.0 / 60.0 + 27.0 / 3600.0),
    "source": "NID 2020 Aquatic Pesticide Monitoring Results, Sailors Ravine, facility 10472",
}

STATE_BOUNDS = {
    "CA": (32.0, 42.5, -125.0, -114.0),
    "IA": (40.3, 43.6, -96.7, -90.1),
    "RI": (41.1, 42.1, -71.9, -71.1),
}


def repo_path(value: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    return path


def load_all_rows() -> list[dict]:
    rows = []
    for load in loader.LOADERS:
        rows.extend(load())
    return rows


def usgs_replicate_lines(path: Path) -> set[int]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {int(n) for n in data["source_lines"]}


def classify(row: dict, replicate_lines: set[int]) -> str:
    """Match the README counts: sample, qc, surrogate, or non_pesticide."""
    unit = (row.get("unit") or "").strip()
    group = row.get("analyte_group") or ""
    record_class = row.get("record_class") or ""
    if row.get("detect_status") == "percent_reported" or group == "surrogate" or unit == "%":
        return "surrogate"
    if record_class in QC_CLASSES:
        return "qc"
    if row.get("dataset") == "iowa_usgs_river" and row.get("source_line") in replicate_lines:
        return "qc"
    if group in NON_PESTICIDE_GROUPS:
        return "non_pesticide"
    return "sample"


def parse_float(value) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def in_state(state: str, lat: float, lon: float) -> bool:
    bounds = STATE_BOUNDS.get(state)
    if not bounds:
        return False
    south, north, west, east = bounds
    return south <= lat <= north and west <= lon <= east


def chemistry_site_names(path: Path) -> dict[str, str]:
    names = {}
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            code = (row.get("station_code_canonical") or "").strip()
            pretty = (row.get("site_name_from_amr_table3") or "").strip()
            short = (row.get("station_short_name") or "").strip()
            if code:
                names[code] = pretty or short or code
    return names


def nid_water_key(name: str | None) -> str:
    text = (name or "").lower().replace("'", "").replace("'", "")
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def public_site_name(row: dict, chem_names: dict[str, str]) -> str:
    dataset = row.get("dataset")
    if dataset == "cvrwqcb_pra279_wy2526_chemistry":
        code = row.get("station_id") or ""
        return chem_names.get(code) or row.get("station_name") or code or "Monitoring site"
    if dataset == "nid_aquatic_pesticide":
        return row.get("station_name") or "Monitoring site"
    name = (row.get("station_name") or "").strip()
    if name:
        return re.sub(r"\s+", " ", name)
    station_id = (row.get("station_id") or "").strip()
    if station_id:
        return station_id
    agency = (row.get("agency") or "").strip()
    return agency or "Monitoring site"


def pwsid_for(row: dict) -> str | None:
    dataset = row.get("dataset")
    if dataset == "pcwa_pesticide_herbicide":
        return PCWA_SYSTEM_IDS.get(row.get("station_name") or "")
    if dataset == "eid_triennial_soc":
        return "CA0910001"
    if dataset in {"stpud_well_soc", "chester_pud_pesticides", "plumas_sdwis_pesticides"}:
        raw = row.get("station_id") or ""
        return raw[:9] if raw.startswith("CA") else None
    if dataset in {"north_tahoe_pud_source_water", "tcpud_glyphosate"}:
        raw = row.get("station_id") or ""
        return raw[:9] if raw.startswith("CA") else None
    return None


def load_plumas_pwsids(path: Path) -> set[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {s["pwsid"] for s in data.get("systems") or [] if s.get("pwsid")}


def load_pws_lookup(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")).get("systems") or {}


def looks_like_private_domestic_well(row: dict) -> bool:
    """True only for a private household well, not a public-system or USGS monitoring well."""
    blob = " ".join(
        str(row.get(k) or "")
        for k in ("station_name", "sample_type", "media", "station_id")
    ).lower()
    if "ri-ltw" in blob:
        return False
    if "domestic" in blob and "well" in blob:
        return True
    return False


def coarsen(lat: float, lon: float) -> tuple[float, float]:
    return round(lat, PRIVACY_COARSEN_DECIMALS), round(lon, PRIVACY_COARSEN_DECIMALS)


def result_status_label(status: str) -> str:
    if status == "non_detect":
        return "not detected"
    if status == "estimated_detect":
        return "detected below the reporting limit"
    if status == "reported_zero":
        return "reported as 0"
    if status == "detect":
        return "detected"
    return "not reported"


def compact_result(row: dict) -> list:
    status = row.get("detect_status") or "not_reported"
    reported = row.get("result_reported")
    # Non-detects stay not detected, even when a source wrote 0.
    if status == "non_detect":
        value = None
    elif status == "reported_zero":
        value = reported if reported not in (None, "") else "0"
    else:
        value = reported
    return [
        row.get("sample_date") or "",
        row.get("analyte") or "",
        status,
        value,
        row.get("unit") or "",
        row.get("media") or "",
    ]


def site_key(row: dict, lat: float, lon: float, name: str) -> tuple:
    return (
        row.get("state") or "",
        row.get("dataset") or "",
        row.get("station_id") or "",
        name,
        round(lat, 6),
        round(lon, 6),
    )


def build(out_dir: Path, replicate_path: Path, chem_stations: Path) -> dict:
    replicate_lines = usgs_replicate_lines(replicate_path)
    chem_names = chemistry_site_names(chem_stations)
    rows = load_all_rows()

    counts = Counter()
    left_off = Counter()
    left_off_by_source = Counter()
    samples = []
    for row in rows:
        kind = classify(row, replicate_lines)
        counts[kind] += 1
        if kind != "sample":
            left_off[kind] += 1
            continue
        analyte = (row.get("analyte") or "").strip().lower()
        if analyte in NON_PESTICIDE_ANALYTES:
            left_off["non_pesticide_analyte_on_map"] += 1
            left_off_by_source[row.get("dataset") or ""] += 1
            continue
        samples.append(row)

    sites: dict[tuple, dict] = {}
    shown_by_state = Counter()
    sites_by_state = defaultdict(set)
    placed_nid_from_2020 = 0
    plumas_pwsids = load_plumas_pwsids(ROOT / PLUMAS_PWS_PATH)
    pws_lookup = load_pws_lookup(ROOT / PWS_LOOKUP_PATH)

    for row in samples:
        state = row.get("state") or ""
        dataset = row.get("dataset") or ""
        if dataset in ALREADY_SHOWN_DATASETS:
            left_off["already_shown_on_plumas_map"] += 1
            left_off[f"already_shown_{state}"] += 1
            left_off_by_source[dataset] += 1
            continue

        lat = parse_float(row.get("latitude"))
        lon = parse_float(row.get("longitude"))
        location_method = "source_coordinates"
        location_note = "Coordinates as reported by the source."
        name_override = None
        pwsid = pwsid_for(row) if dataset in DRINKING_WATER_DATASETS else None
        if pwsid and pwsid in plumas_pwsids:
            left_off["already_shown_on_plumas_water_systems"] += 1
            left_off_by_source[dataset] += 1
            continue
        if (lat is None or lon is None) and pwsid and pwsid in pws_lookup and pws_lookup[pwsid].get("lat") is not None:
            place = pws_lookup[pwsid]
            lat = float(place["lat"])
            lon = float(place["lon"])
            location_method = place.get("geom") or "service_area_centroid"
            if location_method == "town_centroid_approx":
                location_note = (
                    "Approximate system location: town centre, because the state has no mapped service-area boundary for this public water system."
                )
            else:
                location_note = (
                    "Approximate system location: centre of the state's mapped service area, not the well or treatment plant."
                )
            name_override = place.get("name") or pwsid

        nid_bad = (
            dataset == "nid_aquatic_pesticide"
            and (row.get("qa_note") or "").startswith(NID_BAD_LAT_NOTE)
        )
        if nid_bad:
            water = nid_water_key(row.get("station_name"))
            facility = row.get("station_id") or ""
            if facility == "10472" and water == "sailors ravine":
                lat = SAILORS_RAVINE_2020["lat"]
                lon = SAILORS_RAVINE_2020["lon"]
                location_method = "nid_2020_same_site"
                location_note = (
                    "The 2021-2025 NID reports print latitude 54°56'45\" for this site. "
                    "That value is not used. Placed at the Sailors Ravine coordinates in "
                    "NID's 2020 report for the same facility."
                )
                placed_nid_from_2020 += 1
            else:
                left_off["nid_impossible_latitude_held"] += 1
                left_off[f"no_reliable_location_{state}"] += 1
                left_off_by_source[dataset] += 1
                continue

        if lat is None or lon is None:
            left_off["no_coordinates"] += 1
            left_off[f"no_coordinates_{state}"] += 1
            left_off_by_source[dataset] += 1
            continue
        if nid_bad is False and dataset == "nid_aquatic_pesticide" and not in_state("CA", lat, lon):
            left_off["nid_impossible_latitude_held"] += 1
            continue
        if not in_state(state, lat, lon):
            left_off["coordinates_outside_state"] += 1
            left_off[f"coordinates_outside_state_{state}"] += 1
            continue

        private_well = looks_like_private_domestic_well(row)
        if private_well:
            lat, lon = coarsen(lat, lon)
            location_method = "coarsened_private_domestic_well"
            location_note = (
                "Approximate location: private domestic well coordinates are rounded "
                "to 2 decimal degrees, about 1 km."
            )
            name_override = "Private domestic well"
            left_off["private_wells_coarsened"] += 1

        name = name_override or public_site_name(row, chem_names)
        key = site_key(row, lat, lon, name)
        site = sites.get(key)
        if site is None:
            site = {
                "state": state,
                "dataset": dataset,
                "agency": row.get("agency") or "",
                "station_id": pwsid or row.get("station_id") or "",
                "pwsid": pwsid or "",
                "name": name,
                "lat": lat,
                "lon": lon,
                "location_method": location_method,
                "location_note": location_note,
                "media": set(),
                "results": [],
            }
            sites[key] = site
        if row.get("media"):
            site["media"].add(row["media"])
        site["results"].append(compact_result(row))
        shown_by_state[state] += 1
        sites_by_state[state].add(key)

    out_dir.mkdir(parents=True, exist_ok=True)
    files = {}
    for state in ("CA", "IA", "RI"):
        features = []
        state_sites = [s for s in sites.values() if s["state"] == state]
        state_sites.sort(key=lambda s: (s["name"], s["lat"], s["lon"]))
        for site in state_sites:
            results = sorted(site["results"], key=lambda r: (r[0], r[1], r[2]))
            detects = sum(1 for r in results if r[2] in {"detect", "estimated_detect"})
            nondetects = sum(1 for r in results if r[2] == "non_detect")
            dates = [r[0] for r in results if r[0]]
            features.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [round(site["lon"], 6), round(site["lat"], 6)]},
                "properties": {
                    "name": site["name"],
                    "agency": site["agency"],
                    "station_id": site["station_id"],
                "pwsid": site.get("pwsid") or "",
                    "dataset": site["dataset"],
                    "state": site["state"],
                    "media": sorted(site["media"]),
                    "n": len(results),
                    "n_detected": detects,
                    "n_not_detected": nondetects,
                    "first": min(dates) if dates else "",
                    "last": max(dates) if dates else "",
                    "location_method": site["location_method"],
                    "location_note": site["location_note"],
                    "results": results,
                },
            })
        collection = {
            "type": "FeatureCollection",
            "metadata": {
                "label": "Water test results, not spraying",
                "record_type": "water_pesticide_sample_results_not_applications",
                "state": state,
                "sites": len(features),
                "results": shown_by_state[state],
                "units": "as reported",
                "non_detect": "shown as not detected, never as zero",
                "privacy": (
                    "Private domestic well coordinates, if present, are rounded to 2 decimal "
                    "degrees and identifying well names are dropped. Site names omit private individuals, staff names, and street addresses."
                ),
            },
            "features": features,
        }
        path = out_dir / f"{state.lower()}.geojson"
        path.write_text(json.dumps(collection, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")
        files[state] = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)

    summary = {
        "label": "Water test results, not spraying",
        "loader_rows": len(rows),
        "classification": {
            "pesticide_sample_results": counts["sample"],
            "qc": counts["qc"],
            "surrogates_and_recoveries": counts["surrogate"],
            "non_pesticide_analytes": counts["non_pesticide"],
        },
        "shown": {
            state: {"sites": len(sites_by_state[state]), "results": shown_by_state[state]}
            for state in ("CA", "IA", "RI")
        },
        "left_off": dict(left_off),
        "left_off_by_source": dict(left_off_by_source),
        "non_pesticide_inside_45113": left_off.get("non_pesticide_analyte_on_map", 0),
        "nid_placed_from_2020_report": placed_nid_from_2020,
        "already_shown_ceden_plumas": left_off["already_shown_on_plumas_map"],
        "sierra_valley_gmd": "excluded entirely; not in the loader and not in this extract",
        "privacy_coarsening": (
            "Private domestic wells are rounded to 2 decimal degrees, about 1 km, and "
            "identifying well names are dropped. No private domestic well with coordinates "
            "was in the mapped set. USGS well RI-LTW 142 is a named monitoring well, not a private domestic well."
        ),
        "files": files,
        "not_written_to": [
            "staging.water_monitoring_results",
            "public.applications",
            "map_agg",
            "map_totals",
            "data/ingest_log.json",
        ],
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="data/water_tests", help="output directory for the public extract")
    parser.add_argument(
        "--replicates",
        default="data/water-monitoring/iowa_usgs_field_replicate_lines.json",
        help="USGS Iowa field-replicate source lines",
    )
    parser.add_argument(
        "--chemistry-stations",
        default="data/incoming/2026-12/cvrwqcb-pra279-wy2526/cvrwqcb-pra279-wy2526-stations.csv",
        help="same-source station names for the WY2526 chemistry results",
    )
    args = parser.parse_args()
    summary = build(repo_path(args.out), repo_path(args.replicates), repo_path(args.chemistry_stations))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
