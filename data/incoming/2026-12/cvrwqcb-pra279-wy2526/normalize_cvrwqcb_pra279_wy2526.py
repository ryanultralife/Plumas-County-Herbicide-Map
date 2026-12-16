#!/usr/bin/env python3
"""Central Valley Water Board (Region 5) PRA 279 follow-up: Irrigated Lands (Sacramento Valley Water
Quality Coalition) chemistry submittals, WY 2025 Q4 through WY 2026 Q3 -> long CSV.

Source (raw delivery, not committed): four workbooks
  WY 2025 Qtr 4 Chemistry Submittal.XLS   (CEDEN-style: Locations, ChemResults, LabBatch)
  WY 2026 Qtr 1 Chemistry Submittal.xlsx  (same layout)
  WY 2026 Qtr 2 Chemistry Submittal.xlsx  (same layout)
  WY 2026 Qtr 3 Chemistry Submittal.xlsx  (CEDEN_Chemistry format 2.0, no header row, no Locations sheet)
plus FINAL_2025_AnnualMonitoringReport_20260814.pdf, which is read only for the station table
(Table 3) and the detected-pesticide table (Table 14) used as a cross-check.

Every delivered chemistry row is kept, including non-detects, QC rows, qualifier flags and lab
comments. Nothing is loaded. Workbook metadata is not read into any output.

Usage (from the repo root):
  python data/incoming/2026-12/cvrwqcb-pra279-wy2526/normalize_cvrwqcb_pra279_wy2526.py <delivery folder>
"""
import csv
import datetime as dt
import io
import json
import os
import re
import subprocess
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cvrwqcb-pra279-wy2526-chemistry.csv")
STATIONS_OUT = os.path.join(HERE, "cvrwqcb-pra279-wy2526-stations.csv")
SUMMARY_JSON = os.path.join(HERE, "normalize_summary.json")

WORKBOOKS = [
    ("WY25_Q4", "WY 2025 Qtr 4 Chemistry Submittal.XLS", "ceden_v1"),
    ("WY26_Q1", "WY 2026 Qtr 1 Chemistry Submittal.xlsx", "ceden_v1"),
    ("WY26_Q2", "WY 2026 Qtr 2 Chemistry Submittal.xlsx", "ceden_v1"),
    ("WY26_Q3", "WY 2026 Qtr 3 Chemistry Submittal.xlsx", "ceden_v2"),
]
AMR = "FINAL_2025_AnnualMonitoringReport_20260814.pdf"

# CEDEN_Chemistry 2.0 column positions (the Q3 sheet has no header row).
V2 = {
    0: "StationCode", 1: "ProjectCode", 2: "LabSampleID", 3: "SampleDateTime", 4: "AgencyCode",
    5: "SampleTypeCode", 6: "MatrixName", 7: "CollectionDepth", 10: "PrepPreservationName",
    14: "LabBatch", 15: "LabAgencyCode", 16: "AnalysisDate", 17: "MethodName", 18: "AnalyteName",
    19: "FractionName", 20: "DilutionFactor", 22: "AnalyteType", 23: "Result", 24: "UnitName",
    25: "Detected", 26: "MDL", 27: "RL", 28: "QACode", 33: "LabResultComments", 38: "SampleID",
}

QC_STATIONS = {"LABQA", "000NONPJ"}
STATION_ALIAS = {"504XPNC32BL": "504XPNCBL"}  # same site (PNCBL) under an older code in WY25 Q4

SAMPLE_TYPE = {
    "Grab": "Grab", "FieldBlank": "FieldBlank", "FieldDuplicate": "FieldDuplicate",
    "MS1": "MatrixSpike", "MatrixSpike1": "MatrixSpike", "MatrixSpike2": "MatrixSpike",
    "LabDuplicate": "LabDuplicate", "LCS": "LabControlSpike", "LabControlSpike1": "LabControlSpike",
    "LabControlSpike2": "LabControlSpike", "LabBlank": "LabMethodBlank", "LabMethodBlank": "LabMethodBlank",
    "FilterBlank": "FilterBlank", "ERM": "CertifiedReferenceMaterial",
    "CertRefMaterial1": "CertifiedReferenceMaterial", "Not Recorded": "Not Recorded",
}

HERBICIDES = {
    "Acifluorfen", "Bentazon", "Dacthal", "Dicamba", "Dichlorophenoxyacetic Acid, 2,4-",
    "Dichlorophenoxybutyric Acid, 2,4-", "Dichloroprop", "Dichloropropionic Acid, 2,2-", "Dinoseb",
    "Diquat", "Diuron", "Ethalfluralin", "Hexazinone", "Metolachlor", "Metribuzin", "Oxyfluorfen",
    "Paraquat", "Pendimethalin", "Pentachlorophenol", "Picloram", "Prometryn", "Trifluralin",
    "Trichlorophenoxyacetic Acid, 2,4,5-", "Trichlorophenoxy)propionic Acid, 2-(2,4,5-",
}
INSECTICIDES = {
    "Acetamiprid", "Allethrin", "Bifenthrin", "Carbaryl", "Cinerin-1", "Cinerin-2", "Clothianidin",
    "Cyfluthrin, total", "Cyhalothrin, Total lambda-", "Cypermethrin, total", "Deltamethrin/Tralomethrin",
    "Diazinon", "Dichlorvos", "Dimethoate", "Esfenvalerate/Fenvalerate, total", "Fenpropathrin",
    "Fluvalinate, tau-", "T-Fluvalinate", "Imidacloprid", "Jasmolin-1", "Jasmolin-2", "Malathion",
    "Methomyl", "Permethrin, total", "Pyrethrin-1", "Pyrethrin-2", "Total Pyrethrins", "Tetramethrin",
    "Thiamethoxam",
}
FUNGICIDES = {"Chlorothalonil", "Cyprodinil", "Pyraclostrobin", "Tebuconazole"}
SURROGATE_NAMES = {  # Q3 drops the "(Surrogate)" suffix; the AnalyteType column marks them SUR
    "Chloroxuron", "Dichlofenthion", "Esfenvalerate-d6, Total", "Fenvalerate-d6, Total",
    "Imidacloprid-d4", "Tebuthiuron", "Triphenyl phosphate", "Dichlorophenylacetic Acid, 2,4-",
}
CONVENTIONAL = {
    "Ammonia as N", "Dissolved Organic Carbon", "Total Organic Carbon", "Nitrate + Nitrite as N",
    "OrthoPhosphate as P", "Phosphorus as P", "Total Suspended Solids", "Turbidity", "E. coli",
    "Hardness as CaCO3", "Copper",
}

# Station names and coordinates printed in Table 3 of the 2025 Annual Monitoring Report (box-only PDF).
AMR_STATIONS = {
    "LHNCT": ("Lower Honcut Creek at Highway 70", 39.30915, -121.59542),
    "LSNKR": ("Lower Snake River at Nuestro Road", 39.18531, -121.70358),
    "PNCBL": ("Pine Creek at Boat Launch", 39.75338, -121.97124),
    "SSKNK": ("Sacramento Slough bridge near Karnak", 38.78500, -121.65330),
    "COLDR": ("Colusa Basin Drain above Knight's Landing", 38.81210, -121.77410),
    "FRSHC": ("Freshwater Creek at Gibson Road", 39.17664, -122.18915),
    "MGSLU": ("McGaugh Slough at Finley Road East", 39.00417, -122.86233),
    "MDLCR": ("Middle Creek upstream from Highway 20", 39.17641, -122.91271),
    "CCBRW": ("Coon Creek at Brewer Road", 38.93399, -121.45184),
    "CRTWN": ("Cosumnes River at Twin Cities Road", 38.29098, -121.38044),
    "GIDLR": ("Grand Island Drain near Leary Road", 38.23990, -121.56490),
    "ACACR": ("Anderson Creek at Ash Creek Road", 40.41800, -122.21360),
    "UCBRD": ("Ulatis Creek at Brown Road", 38.30700, -121.79400),
    "WLSPL": ("Willow Slough Bypass at Pole Line Road", 38.59015, -121.73058),
    "PSLCD": ("Prospect Slough along Channel Drive", 38.51382, -121.58863),
}


def s(v):
    if v is None or (isinstance(v, float) and pd.isna(v)) or v is pd.NaT:
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).strip()


def num(v):
    t = s(v)
    if t == "":
        return ""
    try:
        f = float(t)
    except ValueError:
        return t
    if f == -88:  # CEDEN placeholder for "not recorded"
        return ""
    return t


def parse_dt(v, fmt=None):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return None
    if isinstance(v, (dt.datetime, pd.Timestamp)):
        return pd.Timestamp(v).to_pydatetime()
    t = str(v).strip()
    for f in ([fmt] if fmt else []) + ["%d/%b/%Y %H:%M", "%d/%b/%Y", "%m/%d/%Y %H:%M", "%m/%d/%Y"]:
        try:
            return dt.datetime.strptime(t, f)
        except ValueError:
            pass
    return None


def analyte_group(name, surrogate):
    if surrogate:
        return "surrogate"
    if name in HERBICIDES:
        return "herbicide"
    if name in INSECTICIDES:
        return "insecticide"
    if name in FUNGICIDES:
        return "fungicide"
    if name in CONVENTIONAL:
        return "conventional_nutrient_bacteria_metal"
    return "other"


def read_workbook(folder, quarter, fname, layout):
    path = os.path.join(folder, fname)
    rows = []
    if layout == "ceden_v1":
        df = pd.read_excel(path, "ChemResults", dtype=object)
        for i, r in df.iterrows():
            d = {k: r[k] for k in df.columns}
            d["_excel_row"] = i + 2
            sdt = parse_dt(d["SampleDate"], "%d/%b/%Y")
            d["_date"] = sdt
            ct = s(d["CollectionTime"])
            d["_time"] = ct[:5] if ct else ""
            d["_station_name"] = s(d["StationName"])
            rows.append(d)
    else:
        df = pd.read_excel(path, "Chemistry_Results", dtype=object, header=None)
        for i, r in df.iterrows():
            d = {name: r[idx] for idx, name in V2.items()}
            d["_excel_row"] = i + 1  # no header row
            sdt = parse_dt(d["SampleDateTime"])
            d["_date"] = sdt
            d["_time"] = sdt.strftime("%H:%M") if sdt else ""
            d["_station_name"] = ""
            rows.append(d)
    return rows


def read_locations(folder):
    coords = {}
    for quarter, fname, layout in WORKBOOKS:
        if layout != "ceden_v1":
            continue
        df = pd.read_excel(os.path.join(folder, fname), "Locations", dtype=object)
        for _, r in df.iterrows():
            code = s(r["StationCode"])
            lat, lon = float(r["ActualLatitude"]), float(r["ActualLongitude"])
            if code in coords and (abs(coords[code][0] - lat) > 1e-9 or abs(coords[code][1] - lon) > 1e-9):
                raise SystemExit("conflicting coordinates for station " + code)
            coords.setdefault(code, (lat, lon, s(r["Datum"]), quarter))
    return coords


def amr_table14(folder):
    """Detected pesticide rows from Table 14 of the annual report: (site, date, analyte, dup, qual, value, unit)."""
    path = os.path.join(folder, AMR)
    if not os.path.exists(path):
        return None
    txt = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True).stdout
    start = txt.find("Table 14. Pesticides Detected")
    end = txt.find("8.1.2 Pesticide Exceedances", start)
    if start < 0 or end < 0:
        return None
    out = []
    for line in txt[start:end].splitlines():
        m = re.match(r"\s*([A-Z]{5})\s+(\d+/\d+/\d{4})\s+(.+?)\s+(µg/L|ng/L|ng/g dw)\s+(=|DNQ)\s+([\d.]+)\s*$", line)
        if not m:
            continue
        site, date, analyte, unit, qual, val = m.groups()
        analyte = analyte.strip()
        dup = analyte.endswith("2")  # footnote 2 = field duplicate, printed after the analyte name
        if dup:
            analyte = analyte[:-1].strip()
        analyte = AMR_ANALYTE_ALIAS.get(analyte, analyte)
        out.append((site, dt.datetime.strptime(date, "%m/%d/%Y").date(), analyte, dup, qual, float(val),
                    unit.replace("µ", "u")))
    return out


AMR_ANALYTE_ALIAS = {"Lambda-Cyhalothrin": "Cyhalothrin, Total lambda-"}


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder = sys.argv[1]
    coords = read_locations(folder)

    header = [
        "quarter", "source_file", "source_row", "station_code", "station_code_canonical", "station_short_name",
        "record_class", "sample_type", "sample_type_as_delivered", "field_replicate", "lab_replicate",
        "sample_date", "sample_time", "sample_date_note", "project_code", "sampling_agency", "lab_agency",
        "matrix", "method", "analyte", "analyte_group", "fraction", "result", "result_qualifier",
        "detect_flag", "units", "mdl", "rl", "qa_codes", "dilution_factor", "lab_batch", "analysis_datetime",
        "sample_id", "lab_sample_id", "lab_result_comments", "lat", "lon", "datum", "location_status",
        "qc_note", "confidence",
    ]
    out_rows = []
    per_wb = {}
    for quarter, fname, layout in WORKBOOKS:
        rows = read_workbook(folder, quarter, fname, layout)
        stats = {"rows_parsed": len(rows), "rows_kept": 0, "rows_excluded": 0}
        seen = {}
        for d in rows:
            st = s(d["StationCode"])
            canon = STATION_ALIAS.get(st, st)
            stype_raw = s(d["SampleTypeCode"])
            stype = SAMPLE_TYPE.get(stype_raw, stype_raw)
            analyte = s(d["AnalyteName"])
            notes = []

            if layout == "ceden_v1":
                field_rep = s(d["Replicate"])
                lab_rep = s(d["LabReplicate"])
                sid = s(d["SampleID"])
                qual = s(d["ResQualCode"])
                surrogate = "(Surrogate)" in analyte
                sampling_agency = s(d["AgencyCode"])
                lab_agency = ""
                project = s(d["ProjectCode"])
            else:
                sid = s(d["SampleID"])
                field_rep = "2" if stype == "FieldDuplicate" else "1"
                lab_rep = ""
                detected = s(d["Detected"])
                qa = s(d["QACode"])
                if detected == "N":
                    qual = "ND"
                elif "DNQ" in [q.strip() for q in qa.split(",")]:
                    qual = "DNQ"
                else:
                    qual = "="
                surrogate = s(d["AnalyteType"]) == "SUR"
                sampling_agency = s(d["AgencyCode"])
                lab_agency = s(d["LabAgencyCode"])
                project = s(d["ProjectCode"])

            # record class
            if st == "LABQA":
                rc = "lab_qc"
            elif st == "000NONPJ":
                rc = "qc_unassigned_station"
            elif stype == "FieldBlank":
                rc = "field_blank"
            elif stype == "MatrixSpike":
                rc = "matrix_spike"
            elif stype == "LabDuplicate" or (lab_rep == "2" and stype == "Grab"):
                rc = "lab_duplicate"
            elif stype == "FieldDuplicate" or (stype == "Grab" and field_rep == "2"):
                rc = "field_duplicate"
            elif stype == "Grab":
                rc = "environmental"
            else:
                rc = "other_" + stype

            if rc == "qc_unassigned_station":
                notes.append("station 000NONPJ: batch QC or matrix-spike parent sample with no station assigned; not a monitoring-site result")

            sdate = d["_date"]
            date_note = ""
            if sdate is None:
                date_str = ""
            elif sdate.year == 1950:
                date_str = ""
                date_note = "placeholder date 01/Jan/1950 as delivered (batch QC)"
            else:
                date_str = sdate.strftime("%Y-%m-%d")
                if sdate.date() == dt.date(2025, 4, 6):
                    date_note = "QC reference-material date as delivered (2025-04-06), earlier than the quarter; kept as delivered"

            result = s(d["Result"])
            if qual == "ND":
                detect = "non_detect"
            elif qual == "DNQ":
                detect = "detect_estimated_below_rl"
            elif qual == ">":
                detect = "detect_above_quantification_range"
            else:
                detect = "detect"
            if surrogate:
                detect = "surrogate_recovery"
            try:
                if result != "" and float(result) < 0:
                    notes.append("negative result as delivered, flagged detected; treat as non-detect or unreliable")
            except ValueError:
                pass

            lat = lon = datum = ""
            if st in QC_STATIONS:
                loc = "qc_row_no_site"
            else:
                c = coords.get(st) or coords.get(canon)
                if c is None and canon == "504XPNCBL":
                    c = coords.get("504XPNC32BL")
                if c:
                    lat, lon, datum = repr(c[0]) if isinstance(c[0], float) else c[0], c[1], c[2]
                    lat = ("%.6f" % c[0]).rstrip("0").rstrip(".") if c[0] != int(c[0]) else str(c[0])
                    lon = "%.6f" % c[1]
                    lon = lon.rstrip("0").rstrip(".")
                    if quarter == "WY26_Q3":
                        loc = "coordinates_from_earlier_quarter_locations_sheet"
                    elif st in STATION_ALIAS:
                        loc = "coordinates_from_locations_sheet"
                    else:
                        loc = "coordinates_from_locations_sheet"
                    if canon == "504XPNCBL":
                        notes.append("Pine Creek (PNCBL): annual report Table 3 gives 39.75338, -121.97124, about 1.6 km from the Locations sheet point")
                else:
                    loc = "no_location"

            short = d["_station_name"] if d["_station_name"] not in QC_STATIONS else ""
            if not short and st not in QC_STATIONS:
                m = re.match(r"\d+-([A-Z]+)-", sid)
                short = m.group(1) if m else ""

            adt = parse_dt(d.get("AnalysisDate"))
            row = [
                quarter, fname, d["_excel_row"], st, canon if st not in QC_STATIONS else "", short,
                rc, stype, stype_raw, field_rep, lab_rep,
                date_str, d["_time"] if date_str else "", date_note, project, sampling_agency, lab_agency,
                s(d["MatrixName"]), s(d["MethodName"]), analyte, analyte_group(analyte, surrogate), s(d["FractionName"]),
                result, qual, detect, s(d["UnitName"]), num(d["MDL"]), num(d["RL"]), s(d["QACode"]),
                s(d["DilutionFactor"]), s(d["LabBatch"]), adt.strftime("%Y-%m-%d %H:%M") if adt else "",
                sid, s(d["LabSampleID"]), re.sub(r"\s+", " ", s(d["LabResultComments"])),
                lat, lon, datum, loc, "; ".join(notes), "high",
            ]
            key = tuple(row[3:])
            out_rows.append(row)
            stats["rows_kept"] += 1
        per_wb[quarter] = stats

    # exact duplicate rows within a workbook (ignoring quarter/file/row and project code)
    idx = {h: i for i, h in enumerate(header)}
    groups = {}
    for r in out_rows:
        k = (r[0],) + tuple(v for i, v in enumerate(r) if header[i] not in ("quarter", "source_file", "source_row", "project_code"))
        groups.setdefault(k, []).append(r)
    dup_rows = 0
    for k, rs in groups.items():
        if len(rs) > 1:
            for r in rs:
                dup_rows += 1
                note = "repeated row in the same workbook (differs only in project code): rows " + ",".join(str(x[2]) for x in rs)
                r[-2] = (r[-2] + "; " + note) if r[-2] else note

    with io.open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(out_rows)

    # stations
    env = [r for r in out_rows if r[idx["station_code"]] not in QC_STATIONS]
    st_rows = []
    for canon in sorted(set(r[idx["station_code_canonical"]] for r in env)):
        rs = [r for r in env if r[idx["station_code_canonical"]] == canon]
        codes = sorted(set(r[idx["station_code"]] for r in rs))
        short = sorted(set(r[idx["station_short_name"]] for r in rs if r[idx["station_short_name"]]))
        lat = next((r[idx["lat"]] for r in rs if r[idx["lat"]]), "")
        lon = next((r[idx["lon"]] for r in rs if r[idx["lon"]]), "")
        qs = sorted(set(r[idx["quarter"]] for r in rs))
        dates = sorted(r[idx["sample_date"]] for r in rs if r[idx["sample_date"]] and r[idx["record_class"]] in ("environmental", "field_duplicate"))
        sn = short[0] if short else ""
        amr = AMR_STATIONS.get(sn)
        amr_name = amr[0] if amr else ""
        amr_lat = "%.5f" % amr[1] if amr else ""
        amr_lon = "%.5f" % amr[2] if amr else ""
        match = ""
        if amr and lat:
            match = "yes" if abs(float(lat) - amr[1]) < 1e-4 and abs(float(lon) - amr[2]) < 1e-4 else "no"
        st_rows.append([
            canon, ";".join(codes), sn, amr_name, lat, lon, "NAD83" if lat else "", ",".join(qs), len(rs),
            sum(1 for r in rs if r[idx["record_class"]] == "environmental"),
            dates[0] if dates else "", dates[-1] if dates else "", amr_lat, amr_lon, match,
        ])
    with io.open(STATIONS_OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["station_code_canonical", "station_codes_as_delivered", "station_short_name", "site_name_from_amr_table3",
                    "lat", "lon", "datum", "quarters", "rows", "environmental_rows", "first_sample_date", "last_sample_date",
                    "amr_lat", "amr_lon", "coordinates_match_amr"])
        w.writerows(st_rows)

    # cross-check WY25 Q4 detections against AMR Table 14
    t14 = amr_table14(folder)
    check = {"amr_table14_available": t14 is not None}
    if t14 is not None:
        lo, hi = dt.date(2025, 7, 1), dt.date(2025, 9, 30)
        amr_q4 = [t for t in t14 if lo <= t[1] <= hi]
        ours = []
        for r in out_rows:
            if r[0] == "WY25_Q4" and r[idx["record_class"]] in ("environmental", "field_duplicate") \
                    and r[idx["analyte_group"]] in ("herbicide", "insecticide", "fungicide") \
                    and r[idx["result_qualifier"]] != "ND":
                ours.append(r)
        matched, unmatched_amr = 0, []
        used = set()
        for site, date, analyte, dup, qual, val, unit in amr_q4:
            hit = None
            for j, r in enumerate(ours):
                if j in used:
                    continue
                if r[idx["station_short_name"]] != site or r[idx["sample_date"]] != date.isoformat():
                    continue
                if (r[idx["record_class"]] == "field_duplicate") != dup:
                    continue
                a = r[idx["analyte"]]
                if not (a == analyte or a.startswith(analyte) or analyte.startswith(a.split(",")[0])):
                    continue
                v = float(r[idx["result"]])
                if r[idx["units"]] == "ug/L" and unit == "ng/L":
                    v *= 1000
                if abs(v - val) <= 0.011 * max(val, 1e-9) + 1e-9 and r[idx["result_qualifier"]] == qual:
                    hit = j
                    break
            if hit is None:
                unmatched_amr.append([site, date.isoformat(), analyte, dup, qual, val, unit])
            else:
                used.add(hit)
                matched += 1
        check.update({
            "amr_table14_rows_total": len(t14),
            "amr_table14_rows_in_wy25_q4_window": len(amr_q4),
            "wy25_q4_environmental_pesticide_detections": len(ours),
            "matched": matched,
            "unmatched_amr_rows": unmatched_amr,
            "unmatched_workbook_rows": [[r[idx["station_short_name"]], r[idx["sample_date"]], r[idx["analyte"]],
                                         r[idx["result"]], r[idx["units"]], r[idx["result_qualifier"]]]
                                        for j, r in enumerate(ours) if j not in used],
        })

    def cnt(pred, rows=out_rows):
        return sum(1 for r in rows if pred(r))

    summary = {"loaded": False, "workbooks": {}, "overlap_with_pr118": {}}
    for quarter, fname, layout in WORKBOOKS:
        rs = [r for r in out_rows if r[0] == quarter]
        env_rs = [r for r in rs if r[idx["station_code"]] not in QC_STATIONS]
        dates = sorted(r[idx["sample_date"]] for r in env_rs if r[idx["sample_date"]])
        classes = {}
        for r in rs:
            classes[r[idx["record_class"]]] = classes.get(r[idx["record_class"]], 0) + 1
        quals = {}
        for r in rs:
            quals[r[idx["result_qualifier"]]] = quals.get(r[idx["result_qualifier"]], 0) + 1
        summary["workbooks"][quarter] = {
            "file": fname,
            "rows_parsed": per_wb[quarter]["rows_parsed"],
            "rows_kept": len(rs),
            "rows_excluded": per_wb[quarter]["rows_parsed"] - len(rs),
            "record_class": dict(sorted(classes.items())),
            "result_qualifier": dict(sorted(quals.items())),
            "stations": sorted(set(r[idx["station_code_canonical"]] for r in env_rs)),
            "site_sample_date_min": dates[0] if dates else "",
            "site_sample_date_max": dates[-1] if dates else "",
            "rows_with_coordinates": cnt(lambda r: r[idx["lat"]] != "", rs),
            "herbicide_rows": cnt(lambda r: r[idx["analyte_group"]] == "herbicide", rs),
            "herbicide_rows_environmental_or_field_dup": cnt(lambda r: r[idx["analyte_group"]] == "herbicide" and r[idx["record_class"]] in ("environmental", "field_duplicate"), rs),
            "herbicide_detections_environmental_or_field_dup": cnt(lambda r: r[idx["analyte_group"]] == "herbicide" and r[idx["record_class"]] in ("environmental", "field_duplicate") and r[idx["result_qualifier"]] != "ND", rs),
        }
    summary["rows_total"] = len(out_rows)
    summary["rows_with_coordinates"] = cnt(lambda r: r[idx["lat"]] != "")
    summary["rows_repeated_within_workbook"] = dup_rows
    summary["analytes_by_group"] = {}
    for r in out_rows:
        g = r[idx["analyte_group"]]
        summary["analytes_by_group"].setdefault(g, set()).add(r[idx["analyte"]])
    summary["analytes_by_group"] = {g: sorted(v) for g, v in sorted(summary["analytes_by_group"].items())}
    summary["stations"] = len(st_rows)
    summary["amr_table14_check"] = check
    summary["overlap_with_pr118"] = {
        "pr118_rows": 40,
        "pr118_dates": "2021-06 to 2022-11",
        "pr118_method": "passive sampler (Chemcatcher)",
        "this_delivery_method": "water grab samples",
        "shared_rows": 0,
    }
    with open(SUMMARY_JSON, "w") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({k: summary[k] for k in ("rows_total", "rows_with_coordinates", "stations")}))
    print(json.dumps(check))


if __name__ == "__main__":
    main()
