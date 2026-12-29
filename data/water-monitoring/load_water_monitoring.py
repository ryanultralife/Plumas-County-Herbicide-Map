#!/usr/bin/env python3
"""Load water pesticide monitoring results into staging.water_monitoring_results.

Monitoring results, not applications. This loader does not write public.applications,
staging.sierra_valley_gmd_water_quality, map aggregates, or spray totals.

It reads result files already in the repository and writes SQL insert batches under
the output directory given by --out. It does not download data.
Loads are idempotent: result_key is dataset + source path + source line, and inserts
use ON CONFLICT DO NOTHING.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
csv.field_size_limit(10**9)

COLUMNS = [
    "result_key",
    "dataset",
    "source_path",
    "source_line",
    "agency",
    "state",
    "station_id",
    "station_name",
    "sample_id",
    "sample_date",
    "media",
    "sample_type",
    "record_class",
    "analyte",
    "analyte_group",
    "result_reported",
    "numeric_value",
    "qualifier",
    "detect_status",
    "detection_limit",
    "reporting_limit",
    "mdl",
    "unit",
    "method",
    "fraction",
    "latitude",
    "longitude",
    "qa_note",
]

SDWIS_PESTICIDES = {
    "2,4-D",
    "ATRAZINE",
    "DIQUAT",
    "GLYPHOSATE",
    "SIMAZINE",
    "1,2-DIBROMO-3-CHLOROPROPANE",
    "ETHYLENE DIBROMIDE",
    "1,3-DICHLOROPROPENE",
    "CIS-1,3-DICHLOROPROPENE",
    "TRANS-1,3-DICHLOROPROPENE",
}

CEDEN_PESTICIDES = {
    "Paraquat, Total",
    "Aminopyralid, Total",
    "Imazapyr, Total",
    "Hexazinone, Total",
    "Glyphosate, Total",
}


def read_csv(path: Path, delimiter: str = ",") -> list[tuple[int, dict]]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh, delimiter=delimiter)
        rows = []
        for i, row in enumerate(reader, start=2):
            rows.append((i, row))
        return rows


def text(value) -> str | None:
    if value is None:
        return None
    value = str(value).strip()
    return value or None


def is_number(value: str | None) -> bool:
    if value is None:
        return False
    try:
        float(value)
        return True
    except ValueError:
        return False


def is_zero(value: str | None) -> bool:
    return is_number(value) and float(value) == 0.0


def dms_to_decimal(raw: str | None) -> float | None:
    raw = text(raw)
    if not raw:
        return None
    m = re.match(r"(\d+)\D+(\d+)\D+([\d.]+)", raw)
    if not m:
        return None
    deg, minute, sec = (float(m.group(1)), float(m.group(2)), float(m.group(3)))
    return deg + minute / 60.0 + sec / 3600.0


def status_from_flag(flag: str | None, reported: str | None, unit: str | None = None) -> str:
    flag = (flag or "").strip().lower()
    if unit and unit.strip() == "%":
        return "percent_reported"
    if flag in {"non_detect", "non-detect", "nd", "not detected", "*non-detect"}:
        return "non_detect"
    if flag in {"detect_estimated_below_rl", "detect-estimated", "dnq"}:
        return "estimated_detect"
    if flag in {"surrogate_recovery"}:
        return "percent_reported"
    if flag in {"detect", "detect_above_quantification_range"}:
        if is_zero(reported):
            return "reported_zero"
        return "detect"
    if reported and reported.strip().upper() in {"ND", "ND1"}:
        return "non_detect"
    if is_zero(reported):
        return "reported_zero"
    if is_number(reported):
        return "detect"
    if not reported:
        return "not_reported"
    return "not_reported"


def numeric_for(status: str, reported: str | None) -> str | None:
    if status == "non_detect":
        return None
    if is_number(reported):
        return reported
    return None


def base(dataset, source_path, source_line, **kwargs):
    row = {c: None for c in COLUMNS}
    row["dataset"] = dataset
    row["source_path"] = source_path
    row["source_line"] = source_line
    row["result_key"] = f"{dataset}|{source_path}|{source_line}"
    row.update(kwargs)
    return row


def load_passive():
    rel = "data/incoming/2026-12/cvrwqcb-pra279/cvrwqcb-pra279-sampling-results.csv"
    out = []
    for line, r in read_csv(ROOT / rel):
        reported = text(r["result"])
        status = status_from_flag(r["detect_flag"], reported)
        out.append(base(
            "cvrwqcb_pra279_passive", rel, line,
            agency="Central Valley Regional Water Quality Control Board",
            state="CA",
            station_name=text(r["site_label"]),
            sample_id=text(r["sample_id"]),
            sample_date=text(r["lab_sampled_date"]) or text(r["date_retrieved"]),
            media=text(r["lab_matrix"]),
            sample_type=text(r["sample_type"]),
            record_class="trip_blank" if r["sample_type"] == "trip_blank" else "field",
            analyte=text(r["analyte"]),
            analyte_group="herbicide",
            result_reported=reported,
            numeric_value=numeric_for(status, reported),
            qualifier=text(r["qualifiers"]),
            detect_status=status,
            reporting_limit=text(r["reporting_limit"]),
            unit=text(r["units"]),
            method=text(r["method"]),
            latitude=text(r["lat"]),
            longitude=text(r["lon"]),
            qa_note=text(r["qc_flag"]),
        ))
    return out


# Second copies of two lab QC E. coli rows repeated in the Q2 workbook.
CHEM_REPEAT_LINES = {2759, 2760}


def load_chem():
    rel = "data/incoming/2026-12/cvrwqcb-pra279-wy2526/cvrwqcb-pra279-wy2526-chemistry.csv"
    out = []
    for line, r in read_csv(ROOT / rel):
        if line in CHEM_REPEAT_LINES:
            continue
        reported = text(r["result"])
        status = status_from_flag(r["detect_flag"], reported, r["units"])
        if r["detect_flag"] == "surrogate_recovery":
            status = "percent_reported"
        out.append(base(
            "cvrwqcb_pra279_wy2526_chemistry", rel, line,
            agency=text(r["sampling_agency"]) or "Central Valley Regional Water Quality Control Board",
            state="CA",
            station_id=text(r["station_code_canonical"]) or text(r["station_code"]),
            station_name=text(r["station_short_name"]),
            sample_id=text(r["sample_id"]),
            sample_date=text(r["sample_date"]),
            media=text(r["matrix"]),
            sample_type=text(r["sample_type"]),
            record_class=text(r["record_class"]),
            analyte=text(r["analyte"]),
            analyte_group=text(r["analyte_group"]),
            result_reported=reported,
            numeric_value=numeric_for(status, reported),
            qualifier=text(r["result_qualifier"]),
            detect_status=status,
            reporting_limit=text(r["rl"]),
            mdl=text(r["mdl"]),
            unit=text(r["units"]),
            method=text(r["method"]),
            fraction=text(r["fraction"]),
            latitude=text(r["lat"]),
            longitude=text(r["lon"]),
            qa_note=text(r["qa_codes"]),
        ))
    return out


def load_eid():
    rel = "data/incoming/2026-12/eid-water/eid-water-triennial-soc-results-2022-2025.csv"
    out = []
    for line, r in read_csv(ROOT / rel):
        reported = text(r["result"])
        status = "non_detect" if (r["is_detect"] or "").lower() == "false" or (reported or "").upper() == "ND" else status_from_flag(None, reported)
        out.append(base(
            "eid_triennial_soc", rel, line,
            agency="El Dorado Irrigation District",
            state="CA",
            station_name=text(r["wtp_site"]),
            sample_id=text(r["sample_id"]),
            sample_date=text(r["sample_date"]),
            media=text(r["matrix"]),
            sample_type=text(r["sample_description"]),
            record_class="environmental",
            analyte=text(r["analyte"]),
            result_reported=reported,
            numeric_value=numeric_for(status, reported),
            detect_status=status,
            reporting_limit=text(r["rl"]),
            unit=text(r["units"]),
            method=text(r["method"]),
        ))
    return out


def load_nid():
    rel = "data/incoming/2026-12/nid-monitoring/nid-aquatic-pesticide-monitoring-2020-2025.csv"
    out = []
    for line, r in read_csv(ROOT / rel):
        reported = text(r["concentration_ppb"])
        status = "non_detect" if (reported or "").upper() == "ND" else status_from_flag(None, reported)
        lat = dms_to_decimal(r["latitude_dms_raw"])
        lon = dms_to_decimal(r["longitude_dms_raw"])
        note = None
        if lat is not None and not (32.0 <= lat <= 42.5):
            note = "latitude_dms_raw outside California; decimal latitude left blank; raw value kept in source file"
            lat = None
        if lon is not None:
            lon = -abs(lon)
        out.append(base(
            "nid_aquatic_pesticide", rel, line,
            agency="Nevada Irrigation District",
            state="CA",
            station_id=text(r["facility_no"]),
            station_name=text(r["water_body"]) or text(r["facility_name"]),
            sample_id=text(r["sample_id"]),
            sample_date=text(r["sample_date"]),
            media="water",
            sample_type=text(r["location_code_or_desc"]),
            record_class=text(r["record_type"]),
            analyte=text(r["analyte"]),
            result_reported=reported,
            numeric_value=numeric_for(status, reported),
            detect_status=status,
            unit="ppb",
            method=text(r["analytical_method"]),
            latitude=None if lat is None else f"{lat:.6f}",
            longitude=None if lon is None else f"{lon:.6f}",
            qa_note=note,
        ))
    return out


def load_ntpud():
    rel = "data/incoming/2026-12/north-tahoe-pud/north-tahoe-pud-monitoring-results-2023-2026.csv"
    out = []
    for line, r in read_csv(ROOT / rel):
        reported = text(r["result"])
        status = "non_detect" if (r["is_detect"] or "").lower() == "false" or (reported or "").upper() == "ND" else status_from_flag(None, reported)
        out.append(base(
            "north_tahoe_pud_source_water", rel, line,
            agency="North Tahoe Public Utility District",
            state="CA",
            station_id=text(r["source_id"]),
            station_name=text(r["site"]),
            sample_id=text(r["lab_sample_id"]) or text(r["sample_label"]),
            sample_date=text(r["sample_date"]),
            media=text(r["matrix"]),
            record_class=text(r["record_type"]),
            analyte=text(r["analyte"]),
            analyte_group=text(r["analyte_class"]),
            result_reported=reported,
            numeric_value=numeric_for(status, reported),
            detect_status=status,
            reporting_limit=text(r["reporting_limit"]),
            unit=text(r["units"]),
            method=text(r["method"]),
        ))
    return out


def load_pcwa():
    rel = "data/incoming/2026-12/pcwa/pcwa-wq-pesticide-herbicide-results.csv"
    out = []
    for line, r in read_csv(ROOT / rel):
        reported = text(r["detected_level"])
        status = "non_detect" if r["result_status"] == "non_detect" or r["less_than"] == "<" else status_from_flag(None, reported)
        out.append(base(
            "pcwa_pesticide_herbicide", rel, line,
            agency="Placer County Water Agency",
            state="CA",
            station_name=text(r["system"]),
            sample_id=text(r["lab_sample_id"]),
            sample_date=text(r["sampling_date"]),
            media=text(r["water_type"]),
            record_class="environmental",
            analyte=text(r["analyte_name"]),
            analyte_group=text(r["pesticide_group"]),
            result_reported=reported if reported else (text(r["less_than"]) or None),
            numeric_value=numeric_for(status, reported),
            qualifier=text(r["less_than"]),
            detect_status=status,
            reporting_limit=text(r["rl"]),
            detection_limit=text(r["dlr"]),
            unit=text(r["unit"]),
            method=text(r["method"]),
        ))
    return out


STPUD_WELL_FIXES = {'366': 'SOUTH UPPER TRUCKEE WELL 03', '368': 'SOUTH UPPER TRUCKEE WELL 03', '370': 'SOUTH UPPER TRUCKEE WELL 03', '372': 'SOUTH UPPER TRUCKEE WELL 03', '374': 'SOUTH UPPER TRUCKEE WELL 03', '376': 'SOUTH UPPER TRUCKEE WELL 03', '378': 'SOUTH UPPER TRUCKEE WELL 03', '380': 'SOUTH UPPER TRUCKEE WELL 03', '382': 'SOUTH UPPER TRUCKEE WELL 03', '384': 'SOUTH UPPER TRUCKEE WELL 03', '386': 'SOUTH UPPER TRUCKEE WELL 03', '388': 'SOUTH UPPER TRUCKEE WELL 03', '390': 'SOUTH UPPER TRUCKEE WELL 03', '392': 'SOUTH UPPER TRUCKEE WELL 03', '394': 'SOUTH UPPER TRUCKEE WELL 03', '396': 'SOUTH UPPER TRUCKEE WELL 03', '398': 'SOUTH UPPER TRUCKEE WELL 03', '400': 'SOUTH UPPER TRUCKEE WELL 03', '402': 'SOUTH UPPER TRUCKEE WELL 03', '404': 'SOUTH UPPER TRUCKEE WELL 03', '405': 'SOUTH UPPER TRUCKEE WELL 03', '424': 'BLACKROCK WELL 02 RAW', '426': 'BLACKROCK WELL 02 RAW', '428': 'BLACKROCK WELL 02 RAW', '430': 'BLACKROCK WELL 02 RAW', '432': 'BLACKROCK WELL 02 RAW', '434': 'BLACKROCK WELL 02 RAW', '436': 'BLACKROCK WELL 02 RAW', '438': 'BLACKROCK WELL 02 RAW', '440': 'BLACKROCK WELL 02 RAW', '442': 'BLACKROCK WELL 02 RAW', '444': 'BLACKROCK WELL 02 RAW', '446': 'BLACKROCK WELL 02 RAW', '448': 'BLACKROCK WELL 02 RAW', '450': 'BLACKROCK WELL 02 RAW', '452': 'BLACKROCK WELL 02 RAW', '454': 'BLACKROCK WELL 02 RAW', '456': 'BLACKROCK WELL 02 RAW', '458': 'BLACKROCK WELL 02 RAW', '460': 'BLACKROCK WELL 02 RAW', '462': 'BLACKROCK WELL 02 RAW', '463': 'BLACKROCK WELL 02 RAW', '612': 'HELEN AVE WELL 02 RAW', '614': 'HELEN AVE WELL 02 RAW', '616': 'HELEN AVE WELL 02 RAW', '618': 'HELEN AVE WELL 02 RAW', '620': 'HELEN AVE WELL 02 RAW', '622': 'HELEN AVE WELL 02 RAW', '624': 'HELEN AVE WELL 02 RAW', '626': 'HELEN AVE WELL 02 RAW', '628': 'HELEN AVE WELL 02 RAW', '630': 'HELEN AVE WELL 02 RAW', '631': 'HELEN AVE WELL 02 RAW', '632': 'HELEN AVE WELL 02 RAW', '633': 'HELEN AVE WELL 02 RAW', '634': 'HELEN AVE WELL 02 RAW', '635': 'HELEN AVE WELL 02 RAW', '636': 'HELEN AVE WELL 02 RAW', '637': 'HELEN AVE WELL 02 RAW', '638': 'HELEN AVE WELL 02 RAW', '640': 'HELEN AVE WELL 02 RAW'}

def load_stpud():
    rel = "data/incoming/2026-12/stpud-water/stpud-water-soc-results-2019-2025.csv"
    out = []
    for line, r in read_csv(ROOT / rel):
        # Same Bakersfield report delivered twice; the "(2)" file is a copy.
        if r["source_file"].endswith("Bakersfield  2024-07-16 (2).pdf"):
            continue
        reported = text(r["result"])
        status = "non_detect" if (r["is_detect"] or "").lower() == "false" or (reported or "").upper() == "ND" else status_from_flag(None, reported)
        out.append(base(
            "stpud_well_soc", rel, line,
            agency="South Tahoe Public Utility District",
            state="CA",
            station_id=text(r["pwsid"]),
            station_name=STPUD_WELL_FIXES.get(str(line), text(r["well_or_sample_id"])),
            sample_id=text(r["lab_job_id"]),
            sample_date=text(r["sample_date"]),
            media="drinking water well",
            record_class="environmental",
            analyte=text(r["analyte"]),
            result_reported=reported,
            numeric_value=numeric_for(status, reported),
            detect_status=status,
            reporting_limit=text(r["rl_or_mrl"]),
            unit=text(r["units"]),
            method=text(r["method"]),
        ))
    return out


def load_wqp(dataset, rel, agency, state):
    out = []
    for line, r in read_csv(ROOT / rel):
        reported = text(r["measure_value"])
        cond = (r["detection_condition"] or "").strip()
        unit = text(r["measure_unit"])
        if cond.lower() in {"not detected", "*non-detect"}:
            status = "non_detect"
        elif unit == "%":
            status = "percent_reported"
        elif reported and reported.upper() == "NA":
            status = "not_reported"
        elif is_zero(reported):
            # USGS Iowa lab comment on these rows: "below the detection level".
            # RI EMAP comments say the concentration was undetectable and the value was set to 0.
            # USGS-MA (provider NWIS) zeros have no such comment, so they stay reported_zero.
            provider = (r.get("provider") or "").strip()
            if dataset == "iowa_usgs_river" or (dataset == "ri_newport_wqp" and provider != "NWIS"):
                status = "non_detect"
            else:
                status = "reported_zero"
        elif is_number(reported):
            status = "detect"
        elif not reported:
            status = "not_reported"
        else:
            status = "not_reported"
        lat = text(r["lat"])
        lon = text(r["lon"])
        # USGS well RI-LTW 142 is a named monitoring well, not a private domestic well.
        # Coordinates stay in the private table only.
        out.append(base(
            dataset, rel, line,
            agency=agency,
            state=state,
            station_id=text(r["location_id"]),
            station_name=text(r["location_name"]),
            sample_date=text(r["activity_date"]),
            media=text(r["media"]),
            sample_type=text(r["location_type"]),
            record_class="environmental",
            analyte=text(r["characteristic"]),
            result_reported=reported,
            numeric_value=numeric_for(status, reported),
            qualifier=cond or None,
            detect_status=status,
            detection_limit=text(r["detection_limit"]),
            unit=unit,
            fraction=text(r["sample_fraction"]),
            latitude=lat,
            longitude=lon,
            qa_note=text(r["provider"]),
        ))
    return out


def load_tcpud():
    rel = "data/incoming/2026-12/tcpud-water/tcpud-glyphosate-results-2024-2026.csv"
    out = []
    for line, r in read_csv(ROOT / rel):
        reported = text(r["result"])
        status = "non_detect" if (reported or "").upper() == "ND" else status_from_flag(None, reported)
        out.append(base(
            "tcpud_glyphosate", rel, line,
            agency="Tahoe City Public Utility District",
            state="CA",
            station_name=text(r["location"]),
            station_id=text(r["public_water_system_code"]),
            sample_date=text(r["collection_date"]),
            record_class="environmental",
            analyte=text(r["analyte"]),
            analyte_group="herbicide",
            result_reported=reported,
            numeric_value=numeric_for(status, reported),
            detect_status=status,
            reporting_limit=text(r["reporting_level"]),
            unit=text(r["units"]),
            method=text(r["analysis_method"]),
        ))
    return out


def load_ceden():
    rel = "data/incoming/2026-10/cvrwqcb-r5/ceden_plumas_results.csv"
    out = []
    for line, r in read_csv(ROOT / rel):
        if r["ANALYTE"] not in CEDEN_PESTICIDES:
            continue
        reported = text(r["RESULT"])
        status = status_from_flag(r["detect_status"], reported)
        if (r["RESULTQUALCODE"] or "").upper() == "ND":
            status = "non_detect"
        elif (r["RESULTQUALCODE"] or "").upper() == "DNQ":
            status = "estimated_detect"
        note = None
        if r["STATIONCODE"] == "518BENNER" and r["ANALYTE"].startswith("Hexazinone"):
            note = "QA-flagged DNQ; same Benner Creek hexazinone row as data/water/ceden_pra633_benner_qa.csv"
        out.append(base(
            "ceden_plumas_pesticides", rel, line,
            agency=text(r["PROGRAM"]),
            state="CA",
            station_id=text(r["STATIONCODE"]),
            station_name=text(r["STATIONNAME"]),
            sample_date=text(r["SAMPLEDATE"]),
            media=text(r["MATRIXNAME"]),
            sample_type=text(r["SAMPLETYPECODE"]),
            record_class="environmental",
            analyte=text(r["ANALYTE"]),
            analyte_group="herbicide" if r["herbicide_key"] or r["ANALYTE"].startswith("Paraquat") else None,
            result_reported=reported,
            numeric_value=numeric_for(status, reported),
            qualifier=text(r["RESULTQUALCODE"]),
            detect_status=status,
            detection_limit=None,
            reporting_limit=text(r["RL"]),
            mdl=text(r["MDL"]),
            unit=text(r["UNIT"]),
            method=text(r["METHODNAME"]),
            fraction=text(r["FRACTIONNAME"]),
            latitude=text(r["LATITUDE"]),
            longitude=text(r["LONGITUDE"]),
            qa_note=note or text(r["QACODE"]),
        ))
    return out


def load_chester():
    rel = "data/water/chester_pud_ch2690951_pesticides.csv"
    out = []
    for line, r in read_csv(ROOT / rel):
        reported = text(r["result"])
        status = "non_detect" if (reported or "").upper() == "ND" else status_from_flag(None, reported)
        out.append(base(
            "chester_pud_pesticides", rel, line,
            agency="Chester Public Utility District",
            state="CA",
            station_id=text(r["ps_code"]),
            station_name=text(r["well"]),
            sample_id=text(r["sample_id"]),
            sample_date=text(r["sample_date"]),
            media="drinking water well",
            record_class="environmental",
            analyte=text(r["analyte"]),
            result_reported=reported,
            numeric_value=numeric_for(status, reported),
            qualifier=text(r["qualifier"]),
            detect_status=status,
            reporting_limit=text(r["rl"]),
            unit=text(r["units"]),
            method=text(r["method"]),
        ))
    return out


def load_napa():
    rel = "data/incoming/2026-12/napa-ncfcwcd/napa-ncfcwcd-receiving-water-monitoring.csv"
    out = []
    for line, r in read_csv(ROOT / rel):
        reported = text(r["result"])
        if (r["is_detect"] or "").lower() == "false" or (reported or "").upper().startswith("ND"):
            status = "non_detect"
        else:
            status = status_from_flag(None, reported)
        out.append(base(
            "napa_ncfcwcd_receiving_water", rel, line,
            agency="Napa County Flood Control and Water Conservation District",
            state="CA",
            sample_date=text(r["report_year"]),
            sample_type=text(r["sample_phase"]),
            record_class="environmental",
            analyte=text(r["analyte"]),
            analyte_group="herbicide",
            result_reported=reported,
            numeric_value=numeric_for(status, reported),
            detect_status=status,
            unit=text(r["units"]),
        ))
    return out


def load_scwa():
    rel = "data/incoming/2026-12/scwa/scwa-monitoring-samples-2022-2025.csv"
    out = []
    for line, r in read_csv(ROOT / rel):
        reported = text(r["glyphosate_ug_l"])
        status = "non_detect" if reported and reported.upper().startswith("ND") else status_from_flag(None, reported)
        out.append(base(
            "scwa_glyphosate_monitoring", rel, line,
            agency="Solano County Water Agency",
            state="CA",
            station_name=text(r["site"]),
            sample_date=text(r["sample_date"]),
            sample_type=text(r["sample_type"]),
            record_class="field_duplicate" if r["sample_type"] == "Duplicate" else ("field_blank" if r["sample_type"] == "Blank" else "environmental"),
            analyte="Glyphosate",
            analyte_group="herbicide",
            result_reported=reported,
            numeric_value=numeric_for(status, reported),
            detect_status=status,
            unit="ug/L",
            latitude=text(r["lat"]),
            longitude=text(r["lon"]),
        ))
    return out


def load_sdwis():
    rel = "data/incoming/2026-09/edt-plumas/plumas_sdwis_2019_2026.tsv"
    out = []
    for line, r in read_csv(ROOT / rel, delimiter="\t"):
        if r["Analyte Name"] not in SDWIS_PESTICIDES:
            continue
        reported = text(r["Result"])
        if (r["Less Than Reporting Level"] or "").upper() == "Y":
            status = "non_detect"
        else:
            status = status_from_flag(None, reported)
        out.append(base(
            "plumas_sdwis_pesticides", rel, line,
            agency=text(r["Water System Name"]),
            state="CA",
            station_id=text(r["PS Code"]) or text(r["Water System Number"]),
            station_name=text(r["Sampling Point Name"]),
            sample_date=text(r["Sample Date"]),
            media=text(r["Facility Type"]),
            sample_type=text(r["Sample Type"]),
            record_class="environmental",
            analyte=text(r["Analyte Name"]),
            result_reported=reported if reported else ("< reporting level" if status == "non_detect" else None),
            numeric_value=numeric_for(status, reported),
            qualifier="Less Than Reporting Level" if status == "non_detect" else None,
            detect_status=status,
            reporting_limit=text(r["Reporting Level"]),
            unit=text(r["Units of Measure"]),
            method=text(r["Method"]),
        ))
    return out


LOADERS = [
    load_passive,
    load_chem,
    load_eid,
    load_nid,
    load_ntpud,
    load_pcwa,
    load_stpud,
    lambda: load_wqp(
        "iowa_dnr_surface_water",
        "data/incoming/2026-12/iowa-dnr-water-pesticides/iowa-dnr-surface-water-pesticides-2020-2026.csv",
        "Iowa DNR",
        "IA",
    ),
    lambda: load_wqp(
        "iowa_usgs_river",
        "data/incoming/2026-12/iowa-usgs-wqp-river-pesticides/iowa-usgs-river-pesticides-2020-2026.csv",
        "USGS Iowa",
        "IA",
    ),
    lambda: load_wqp(
        "ri_newport_wqp",
        "data/incoming/2026-12/ri-newport-water-pesticides/ri-newport-county-wqp-pesticides.csv",
        "Water Quality Portal, Newport County RI",
        "RI",
    ),
    load_tcpud,
    load_ceden,
    load_chester,
    load_napa,
    load_scwa,
    load_sdwis,
]


def sql_literal(value):
    if value is None or value == "":
        return "NULL"
    return "'" + str(value).replace("'", "''") + "'"


def sql_number(value):
    if value is None or value == "":
        return "NULL"
    return str(value)


def insert_sql(rows: list[dict]) -> str:
    values = []
    for row in rows:
        parts = []
        for col in COLUMNS:
            if col in {"source_line"}:
                parts.append(str(row[col]))
            elif col in {"numeric_value", "latitude", "longitude"}:
                parts.append(sql_number(row[col]))
            else:
                parts.append(sql_literal(row[col]))
        values.append("(" + ", ".join(parts) + ")")
    cols = ", ".join(COLUMNS)
    return (
        "insert into staging.water_monitoring_results (" + cols + ") values\n"
        + ",\n".join(values)
        + "\non conflict (result_key) do nothing;\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, help="directory for the generated SQL batches")
    parser.add_argument("--batch", type=int, default=400)
    args = parser.parse_args()
    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    for old in outdir.glob("batch_*.sql"):
        old.unlink()

    rows = []
    summary = {}
    for loader in LOADERS:
        part = loader()
        rows.extend(part)
        ds = part[0]["dataset"] if part else loader.__name__
        summary[ds] = {
            "rows": len(part),
            "detect_status": dict(Counter(r["detect_status"] for r in part)),
            "units": dict(Counter(r["unit"] or "" for r in part)),
        }

    keys = [r["result_key"] for r in rows]
    if len(keys) != len(set(keys)):
        raise SystemExit("duplicate result_key")

    batch_paths = []
    for i in range(0, len(rows), args.batch):
        path = outdir / f"batch_{i // args.batch:03d}.sql"
        path.write_text(insert_sql(rows[i:i + args.batch]), encoding="utf-8")
        batch_paths.append(str(path))

    report = {
        "label": "monitoring results, not applications",
        "table": "staging.water_monitoring_results",
        "total_rows": len(rows),
        "batches": len(batch_paths),
        "datasets": summary,
    }
    (outdir / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
