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
import gzip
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
NON_PESTICIDE_PATH = HERE / "non_pesticide_analytes.json"
AGENCY_LABEL_PATH = HERE / "agency_labels.json"
CEDEN_NAME_PATH = HERE / "ceden_station_names.json"
STATES_PATH = ROOT / "data" / "water_tests" / "states.json"
SUMMARY_PATH = HERE / "public_extract_summary.json"
FOLLOWUP_PATH = HERE / "followup_monitoring_results.csv.gz"
CA_COAST_PATH = HERE / "ca_coast_monitoring_results.csv.gz"
INDIANA_PATH = HERE / "indiana_monitoring_results.csv.gz"
INDIANA_DATASET = "in_idem_fixed_station_wqp"
SDWIS_DATASET = "ca_bay_socal_sdwis"
SDWIS_NOTE = (
    "Approximate system location: the center of this water system's service area, "
    "not the well, intake or treatment plant."
)
SDWIS_SUMMARY = (
    "One result per chemical is shown for samples since January 2025: the highest detection, "
    "or the latest non-detect if none was detected. Most of these samples are untreated source water "
    "taken before treatment, so they do not describe tap water."
)
# State agencies that sample across a state line, and the state each belongs to.
STATE_AGENCIES = {
    "Missouri Department of Natural Resources": "MO",
    "Nebraska Department of Environment and Energy": "NE",
    "Tennessee Department of Environment and Conservation": "TN",
    "Alabama Department of Environmental Management": "AL",
    "Kansas Department of Health and Environment": "KS",
    "Iowa DNR": "IA",
    "Minnesota Department of Agriculture": "MN",
    "Minnesota Pollution Control Agency": "MN",
    "Texas Commission on Environmental Quality": "TX",
    "Indiana Department of Environmental Management": "IN",
}
# Sites within 150 m of another state's boundary, measured against the
# U.S. Census Bureau TIGER/Line 2023 state boundaries.
NEAR_BORDER_SITES = {
    "MDNR-226/2.6": "MO",
    "TDECWR_WQX-TNW000005596": "VA",
    "INSTOR_WQX-15201": "IL",
    "INSTOR_WQX-15054": "IL",
    "INSTOR_WQX-9941": "OH",
}
BORDER_NAMES = {"MO": "Missouri", "VA": "Virginia", "IL": "Illinois", "OH": "Ohio"}
PACKED_STATES = {"CA"}
PACKED_COLUMNS = (0, 1, 2, 4, 5)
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

def load_state_bounds() -> dict[str, tuple[float, float, float, float]]:
    data = json.loads(STATES_PATH.read_text(encoding="utf-8"))
    bounds = {}
    for code, info in data.items():
        south, north, west, east = info["bounds"]
        bounds[code] = (float(south), float(north), float(west), float(east))
    return bounds


STATE_BOUNDS = load_state_bounds()
PREVIEW_NAME = "preview.json"
STATE_INFO = json.loads(STATES_PATH.read_text(encoding="utf-8"))


def write_preview(out_dir: Path, collections: dict) -> dict:
    """Write a homepage-sized extract: site points and counts, no sample rows."""
    states_meta = json.loads(STATES_PATH.read_text(encoding="utf-8"))
    states = {}
    for code, collection in collections.items():
        features = collection.get("features") or []
        points = []
        lats = []
        lons = []
        results = 0
        for feature in features:
            coords = ((feature.get("geometry") or {}).get("coordinates")) or []
            if len(coords) < 2:
                continue
            lon = round(float(coords[0]), 5)
            lat = round(float(coords[1]), 5)
            props = feature.get("properties") or {}
            detected = 1 if int(props.get("n_detected") or 0) > 0 else 0
            points.append([lon, lat, detected])
            lats.append(lat)
            lons.append(lon)
            results += int(props.get("n") or 0)
        if not points:
            continue
        info = states_meta.get(code) or {}
        states[code] = {
            "name": info.get("name") or code,
            "sites": len(points),
            "results": results,
            "bounds": [min(lats), max(lats), min(lons), max(lons)],
            "points": points,
        }
    preview = {
        "label": "Water test results, not spraying",
        "record_type": "water_pesticide_sample_preview_not_applications",
        "states": states,
    }
    path = out_dir / PREVIEW_NAME
    path.write_text(json.dumps(preview, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")
    return preview


def repo_path(value: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    return path


def load_followup_rows(path: Path = FOLLOWUP_PATH) -> list[dict]:
    """Privacy-scrubbed follow-up sets written by normalize_followup_monitoring.py."""
    rows = []
    with gzip.open(path, "rt", encoding="utf-8", newline="") as fh:
        for raw in csv.DictReader(fh):
            row = {k: (v if v != "" else None) for k, v in raw.items()}
            row["source_line"] = int(row["source_line"])
            row["followup"] = True
            rows.append(row)
    return rows


def load_all_rows() -> list[dict]:
    rows = []
    for load in loader.LOADERS:
        rows.extend(load())
    rows.extend(load_followup_rows())
    rows.extend(load_followup_rows(CA_COAST_PATH))
    rows.extend(load_followup_rows(INDIANA_PATH))
    return rows


def border_rule(row: dict) -> str | None:
    """Decide what to do with a site close to a land border with another state.

    Every site stays with the state that contains its coordinates. A site within
    150 m of another state's boundary is left off when the agency that sampled it belongs to
    the neighboring state. A site sampled by the state's own agency stays and says
    that it is near the state line.
    """
    if not row.get("followup"):
        return None
    neighbor = NEAR_BORDER_SITES.get(row.get("station_id") or "")
    if not neighbor:
        return None
    home = STATE_AGENCIES.get(agency_label(row.get("agency")))
    if home and home != row.get("state"):
        return "drop"
    if home == row.get("state"):
        return "note"
    return None


def pack_results(features: list[dict]) -> dict:
    """Replace repeated text in result rows with indexes into shared tables."""
    tables = {c: {} for c in PACKED_COLUMNS}
    for feature in features:
        packed = []
        for row in feature["properties"]["results"]:
            out = list(row)
            for c in PACKED_COLUMNS:
                table = tables[c]
                out[c] = table.setdefault(row[c], len(table))
            packed.append(out)
        feature["properties"]["results"] = packed
    return {str(c): list(tables[c]) for c in PACKED_COLUMNS}


def unpack_results(collection: dict) -> dict:
    tables = collection.get("metadata", {}).pop("result_tables", None)
    if not tables:
        return collection
    cols = [(int(c), t) for c, t in tables.items()]
    for feature in collection["features"]:
        for row in feature["properties"]["results"]:
            for c, table in cols:
                row[c] = table[row[c]]
    return collection


def hold_reason(row: dict) -> str | None:
    if not row.get("followup"):
        return None
    m = re.search(r"(?:^|; )hold=([a-z_]+)", row.get("qa_note") or "")
    return m.group(1) if m else None


def indiana_one_per_sample(samples: list[dict]) -> tuple[list[dict], list[dict]]:
    """Show one Indiana result per chemical per sample.

    IDEM measures some chemicals twice in one sample, in ng/L and in ug/L. The
    ng/L result is shown. Held rows are already gone from samples, so a ug/L
    result is shown when its ng/L partner was held. A ug/L detection is also
    shown when the ng/L result is unquantified. Other datasets pass through.
    """

    def rank(row: dict) -> int:
        if row.get("unit") == "ng/L":
            return 1 if row.get("detect_status") == "non_detect" else 3
        return 2 if row.get("detect_status") in ("detect", "estimated_detect") else 0

    best: dict[tuple, dict] = {}
    for row in samples:
        if row.get("dataset") != INDIANA_DATASET:
            continue
        key = (row.get("sample_id"), row.get("analyte"))
        kept = best.get(key)
        if kept is None or rank(row) > rank(kept):
            best[key] = row
    shown, dropped = [], []
    for row in samples:
        if row.get("dataset") == INDIANA_DATASET and best[(row.get("sample_id"), row.get("analyte"))] is not row:
            dropped.append(row)
        else:
            shown.append(row)
    return shown, dropped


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


def normalize_analyte(name: str | None) -> str:
    text = (name or "").lower()
    text = text.replace(".alpha.", "alpha").replace(".beta.", "beta").replace(".delta.", "delta")
    text = text.replace(".gamma.", "gamma")
    return re.sub(r"[^a-z0-9]+", "", text)


def load_non_pesticide_rules() -> dict:
    return json.loads(NON_PESTICIDE_PATH.read_text(encoding="utf-8"))


NON_PESTICIDE_RULES = load_non_pesticide_rules()


def is_non_pesticide_analyte(name: str | None) -> bool:
    key = normalize_analyte(name)
    if not key:
        return False
    if key in set(NON_PESTICIDE_RULES.get("keep_even_if_matched") or []):
        return False
    if key in set(NON_PESTICIDE_RULES.get("normalized_exact") or []):
        return True
    return any(token in key for token in NON_PESTICIDE_RULES.get("normalized_contains") or [])


def tidy_analyte(name: str | None) -> str:
    text = re.sub(r"\s+", " ", (name or "").strip())
    text = text.replace(".alpha.-", "alpha-").replace(".beta.-", "beta-").replace(".delta.-", "delta-")
    text = text.replace(".gamma.-", "gamma-")
    text = re.sub(r"\(\s+", "(", text)
    text = re.sub(r"\s+\)", ")", text)
    text = re.sub(r"\s+,", ",", text)
    aliases = {
        "2, 4-d": "2,4-D",
        "dichlorophenoxyacetic acid, 2,4-": "2,4-D",
        "dichlorophenoxybutyric acid, 2,4-": "2,4-DB",
        "trichlorophenoxyacetic acid, 2,4,5-": "2,4,5-T",
        "trichlorophenoxy)propionic acid, 2-(2,4,5-": "2,4,5-TP",
        "dichloropropionic acid, 2,2-": "Dalapon",
    }
    return aliases.get(text.lower(), text)


def negative_value(row: dict) -> bool:
    for key in ("numeric_value", "result_reported"):
        raw = row.get(key)
        if raw in (None, ""):
            continue
        try:
            if float(str(raw).replace(",", "")) < 0:
                return True
        except ValueError:
            continue
    return False


AGENCY_LABELS = json.loads(AGENCY_LABEL_PATH.read_text(encoding="utf-8"))


def agency_label(code: str | None) -> str:
    labels = AGENCY_LABELS
    text = (code or "").strip()
    if text in labels.get("labels", {}):
        return labels["labels"][text]
    if re.fullmatch(r"[A-Z0-9]{2,8}", text or ""):
        return labels.get("fallback") or text
    return text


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


def looks_like_code(name: str) -> bool:
    text = (name or "").strip()
    if not text or " " in text:
        return False
    if re.fullmatch(r"[A-Z0-9]{3,8}", text):
        return True
    return bool(re.fullmatch(r"(NCA_RI|NCCA10)-[A-Z0-9-]+", text))


def readable_site_name(name: str, station_id: str = "") -> str:
    text = re.sub(r"\s+", " ", (name or "").strip())
    code = text or station_id
    if looks_like_code(code):
        return "Monitoring site " + code
    return text or "Monitoring site"


def public_site_name(row: dict, chem_names: dict[str, str], ceden_names: dict[str, str]) -> str:
    dataset = row.get("dataset")
    station_id = (row.get("station_id") or "").strip()
    if row.get("followup"):
        name = re.sub(r"\s+", " ", (row.get("station_name") or "").strip())
        if not name or name == station_id or re.fullmatch(r"[A-Z0-9]+(-[A-Z0-9]+)?", name):
            return "Monitoring site " + (name or station_id)
        return name
    if dataset == "cvrwqcb_pra279_wy2526_chemistry":
        pretty = chem_names.get(station_id) or ""
        if pretty and not looks_like_code(pretty):
            return pretty
        if station_id in ceden_names:
            return ceden_names[station_id]
        return readable_site_name(pretty or row.get("station_name") or "", station_id)
    if dataset == "nid_aquatic_pesticide":
        return (row.get("station_name") or "Monitoring site").replace("'", "").replace("\u2019", "")
    name = (row.get("station_name") or "").strip()
    if name and name != station_id and not looks_like_code(name):
        return re.sub(r"\s+", " ", name)
    if station_id in ceden_names:
        return ceden_names[station_id]
    return readable_site_name(name, station_id)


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
    """True for a private household well, not a public-system or USGS monitoring well."""
    blob = " ".join(
        str(row.get(k) or "")
        for k in ("station_name", "sample_type", "media", "station_id")
    ).lower()
    if "ri-ltw" in blob:
        return False
    site_type = str(row.get("sample_type") or "").lower()
    private_words = ("private", "household", "residential", "domestic")
    if any(word in blob for word in private_words) and "well" in blob:
        return True
    if site_type == "well" and any(word in blob for word in private_words):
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
    if status == "estimated":
        return "detected, estimated value"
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
    if status == "detect" and row.get("followup") and "source_estimated" in (row.get("qa_note") or ""):
        status = "estimated"
    out = [
        row.get("sample_date") or "",
        tidy_analyte(row.get("analyte")),
        status,
        value,
        row.get("unit") or "",
        row.get("media") or "",
    ]
    if row.get("dataset") == SDWIS_DATASET:
        m = re.search(r"results_in_window=(\d+)", row.get("qa_note") or "")
        out.append(int(m.group(1)) if m else 1)
    return out


def site_key(row: dict, lat: float, lon: float, name: str, pwsid: str | None) -> tuple:
    state = row.get("state") or ""
    if pwsid:
        return (state, "pws", pwsid)
    if row.get("dataset") == "nid_aquatic_pesticide":
        return (state, "nid", row.get("station_id") or "")
    # Same public name and coordinates are one site, including yearly EMAP ids.
    return (state, name, round(lat, 5), round(lon, 5))


def build(out_dir: Path, replicate_path: Path, chem_stations: Path) -> dict:
    replicate_lines = usgs_replicate_lines(replicate_path)
    chem_names = chemistry_site_names(chem_stations)
    ceden_names = json.loads(CEDEN_NAME_PATH.read_text(encoding="utf-8")).get("names") or {}
    rows = load_all_rows()

    counts = Counter()
    left_off = Counter()
    left_off_by_source = Counter()
    excluded_by_source = Counter()
    samples = []
    for row in rows:
        kind = classify(row, replicate_lines)
        counts[kind] += 1
        if kind != "sample":
            left_off[kind] += 1
            continue
        if is_non_pesticide_analyte(row.get("analyte")):
            left_off["non_pesticide_analyte_on_map"] += 1
            excluded_by_source[row.get("dataset") or ""] += 1
            left_off_by_source[row.get("dataset") or ""] += 1
            continue
        held = hold_reason(row)
        if not held and border_rule(row) == "drop":
            held = "neighbor_state_agency_on_border"
        if held:
            left_off[held] += 1
            left_off_by_source[row.get("dataset") or ""] += 1
            continue
        if negative_value(row):
            left_off["negative_value"] += 1
            left_off_by_source[row.get("dataset") or ""] += 1
            continue
        samples.append(row)
    samples, second_results = indiana_one_per_sample(samples)
    for row in second_results:
        left_off["indiana_second_result_same_sample"] += 1
        left_off_by_source[row["dataset"]] += 1

    sites: dict[tuple, dict] = {}
    by_station: dict[tuple, tuple] = {}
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
        if dataset == SDWIS_DATASET:
            pwsid = row.get("station_id")
            location_method = "service_area_centroid"
            location_note = SDWIS_NOTE
        if border_rule(row) == "note":
            neighbor = BORDER_NAMES[NEAR_BORDER_SITES[row["station_id"]]]
            location_note = (
                f"Coordinates as reported by the source. This site is just inside the state line with {neighbor}."
            )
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

        followup = bool(row.get("followup"))
        coarsened = followup and "privacy=coarsened_well" in (row.get("qa_note") or "")
        if coarsened:
            lat, lon = coarsen(lat, lon)
            location_method = "coarsened_well"
            location_note = (
                "Approximate location: coordinates of private wells and wells of unknown use "
                "are rounded to 2 decimal degrees, about 1 km."
            )
            name_override = "Groundwater well"
        private_well = not followup and looks_like_private_domestic_well(row)
        if private_well:
            lat, lon = coarsen(lat, lon)
            location_method = "coarsened_private_domestic_well"
            location_note = (
                "Approximate location: private domestic well coordinates are rounded "
                "to 2 decimal degrees, about 1 km."
            )
            name_override = "Private domestic well"
            left_off["private_wells_coarsened"] += 1

        name = name_override or public_site_name(row, chem_names, ceden_names)
        key = site_key(row, lat, lon, name, pwsid)
        station = (state, row.get("station_id") or "")
        if followup and station in by_station:
            key = by_station[station]
        elif coarsened:
            key = (state, "well", row.get("station_id"))
        if station[1] and station not in by_station:
            by_station[station] = key
        site = sites.get(key)
        if site is None:
            site = {
                "state": state,
                "dataset": dataset,
                "datasets": set(),
                "agency": agency_label(row.get("agency")),
                "agencies": set(),
                "station_id": "" if private_well else (pwsid or row.get("station_id") or ""),
                "pwsid": pwsid or "",
                "name": name,
                "lat": lat,
                "lon": lon,
                "location_method": location_method,
                "location_notes": [],
                "media": set(),
                "results": [],
            }
            sites[key] = site
        site["datasets"].add(dataset)
        if row.get("agency"):
            site["agencies"].add(agency_label(row.get("agency")))
        if location_note and location_note not in site["location_notes"]:
            site["location_notes"].append(location_note)
        if location_method == "nid_2020_same_site":
            site["location_method"] = location_method
        if row.get("media"):
            site["media"].add(row["media"])
        site["results"].append(compact_result(row))
        shown_by_state[state] += 1
        sites_by_state[state].add(key)

    out_dir.mkdir(parents=True, exist_ok=True)
    files = {}
    collections = {}
    for state in STATE_BOUNDS:
        features = []
        state_sites = [s for s in sites.values() if s["state"] == state]
        state_sites.sort(key=lambda s: (s["name"], s["lat"], s["lon"]))
        for site in state_sites:
            results = sorted(site["results"], key=lambda r: (r[0], r[1], r[2]), reverse=True)
            detects = sum(1 for r in results if r[2] in {"detect", "estimated_detect", "estimated"})
            nondetects = sum(1 for r in results if r[2] == "non_detect")
            dates = [r[0] for r in results if r[0]]
            notes = site["location_notes"]
            if len(notes) > 1:
                location_note = " ".join(notes)
            else:
                location_note = notes[0] if notes else ""
            agencies = sorted(a for a in site["agencies"] if a)
            features.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [round(site["lon"], 6), round(site["lat"], 6)]},
                "properties": {
                    "name": site["name"],
                    "agency": "; ".join(agencies) if agencies else site["agency"],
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
                    "location_note": location_note,
                    "results": results,
                },
            })
            if site["dataset"] == SDWIS_DATASET:
                features[-1]["properties"]["summary_note"] = SDWIS_SUMMARY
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
                    "Coordinates of private wells and wells of unknown use are rounded to 2 decimal "
                    "degrees, with a generic name and an opaque station id. Site names omit private individuals, staff names, and street addresses."
                ),
            },
            "features": features,
        }
        info = STATE_INFO.get(state) or {}
        for field in ("coverage", "attribution"):
            if info.get(field):
                collection["metadata"][field] = info[field]
        if state in PACKED_STATES:
            collection["metadata"]["result_tables"] = pack_results(features)
        path = out_dir / f"{state.lower()}.geojson"
        path.write_text(json.dumps(collection, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")
        files[state] = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
        collections[state] = collection

    write_preview(out_dir, collections)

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
            for state in STATE_BOUNDS
        },
        "left_off": dict(left_off),
        "left_off_by_source": dict(left_off_by_source),
        "non_pesticide_excluded_by_source": dict(excluded_by_source),
        "non_pesticide_inside_45113": left_off.get("non_pesticide_analyte_on_map", 0),
        "negative_values_excluded": left_off.get("negative_value", 0),
        "nid_placed_from_2020_report": placed_nid_from_2020,
        "already_shown_ceden_plumas": left_off["already_shown_on_plumas_map"],
        "sierra_valley_gmd": "excluded entirely; not in the loader and not in this extract",
        "privacy_coarsening": (
            "Private wells and wells of unknown use are rounded to 2 decimal degrees, about 1 km, "
            "named Groundwater well, and given an opaque station id. Known monitoring wells in the "
            "Minnesota County Well Index keep their coordinates under a numbered label. "
            "USGS well RI-LTW 142 is a named monitoring well, not a private domestic well."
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
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    stale = out_dir / "summary.json"
    if stale.exists():
        stale.unlink()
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
