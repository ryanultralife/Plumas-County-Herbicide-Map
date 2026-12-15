#!/usr/bin/env python3
"""Central Valley Water Board (Region 5) PRA 279: 2021-2022 passive-sampler herbicide results -> long CSV.

Source: the Board's Forest Activities Program delivery of 2026-12-14 (PRA 279), folder "Sampling/":
  - 21-22_PesticideSamplingResultsSummary.xlsx   (Board summary table, sheet SampleResults)
  - 2021-06-25/W060966_..._FinalReport.pdf       (lab report, June 2021 event)
  - 2022-03-30/C2E0039 SWRCB RPT.pdf             (lab report, March-April 2022 event)
  - 2022-10-31/C3A2046 SWRCB rpt.pdf             (lab report, October-November 2022 event)
  - 2022-03-30/20220330_DepRet.docx, 2022-10-31/20221031_DepRet.docx   (deployment/retrieval notes)
The raw files are not committed.

These are passive-sampler (Chemcatcher) results, not stream water concentrations. Values are
concentrations in the sampler extract as reported by the laboratory (ug/L).

The result table below was transcribed by hand from the laboratory reports and checked against the
lab PDF pages. The script re-reads the summary workbook and compares every value with it, reads the
deployment coordinates from the 2022 field notes, and, where pdftotext is available and the lab PDF
has a text layer, checks that each detected value appears in the lab text. Any mismatch stops the run.

Locations: only the three 2022 field sites have deployment coordinates in the field notes. The 2021
sites are shown only in photographs and are NOT placed: their rows have blank lat/lon and
location_status "no_location". Trip blanks are not sites.

Usage (from the repo root):
    python data/incoming/2026-12/cvrwqcb-pra279/normalize_cvrwqcb_pra279_sampling.py <delivery folder containing Sampling/>
"""
import csv, io, json, os, re, shutil, subprocess, sys
import openpyxl, docx

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cvrwqcb-pra279-sampling-results.csv")
SUMMARY_JSON = os.path.join(HERE, "normalize_summary.json")

METHOD = "passive sampler (Chemcatcher)"
ANALYTES = ["Clopyralid", "Hexazinone", "Imazapyr", "Oxyfluorfen", "Triclopyr"]

# Qualifier definitions as printed in the lab reports.
QUAL = {
    "E-01": "E-01: estimated value above the calibration range",
    "M-04": "M-04: extract diluted for matrix interference; detection and reporting limits raised",
    "O-09": "O-09: sample received with the EPA recommended holding time exceeded",
    "BS-04": "BS-04: recovery of this analyte in the LCS or LCSD was outside control limits; sample accepted on the remaining QC",
}

# event_id, deployed, retrieved (field notes / summary), lab sampled date, summary sample label,
# lab sample id, sample type, site label, analyte -> (result or None for ND, reporting limit, dilution, qualifier codes)
EVENTS = {
    "2021-06": dict(deployed="2021-06-18", retrieved="2021-06-25", lab_sampled="2021-06-25",
                   lab_report="lab report W060966 (June 2021 event)", lab_matrix="Water"),
    "2022-03": dict(deployed="2022-03-30", retrieved="2022-04-13", lab_sampled="2022-04-13",
                   lab_report="lab report C2E0039 (March-April 2022 event)", lab_matrix="Solid on receiving-lab cover sheet; Water on analyzing-lab report"),
    "2022-10": dict(deployed="2022-10-31", retrieved="2022-11-14", lab_sampled="2022-11-16",
                   lab_report="lab report C3A2046 (October-November 2022 event)", lab_matrix="Solid on receiving-lab cover sheet; Water on analyzing-lab report"),
}

ND = None
SAMPLES = [
    # event, summary label, lab id, type, site label, results in ANALYTES order
    ("2021-06", "S1", "S1", "field", "Site #1 (Pompeii Fire Salvage Stewardship Project)",
     [(ND, 8.0, 1, ""), (5.3, 0.20, 1, "E-01"), (ND, 0.50, 1, ""), (ND, 10, 1, ""), (ND, 0.25, 1, "")]),
    ("2021-06", "S2", "S2", "field", "Site #2 (Younger Fire Salvage Reoffer)",
     [(ND, 80, 10, "M-04"), (100, 2.0, 10, "E-01;M-04"), (ND, 5.0, 10, "M-04"), (ND, 100, 10, "M-04"), (ND, 2.5, 10, "M-04")]),
    ("2021-06", "TBS (S1, S2)", "TBS", "trip_blank", "",
     [(ND, 8.0, 1, ""), (ND, 0.20, 1, ""), (ND, 0.50, 1, ""), (ND, 10, 1, ""), (ND, 0.25, 1, "")]),
    ("2022-03", "S4", "S4 - Stanislaus NF Site #1 Grab", "field", "Stanislaus NF Site #1",
     [(ND, 8.0, 1, "O-09"), (ND, 0.20, 1, "O-09"), (ND, 0.50, 1, "O-09"), (ND, 10, 1, "O-09"), (ND, 0.25, 1, "O-09")]),
    ("2022-03", "TBS (S4)", "S3 - TBS Grab", "trip_blank", "",
     [(ND, 8.0, 1, "O-09"), (ND, 0.20, 1, "O-09"), (ND, 0.50, 1, "O-09"), (ND, 10, 1, "O-09"), (0.31, 0.25, 1, "O-09")]),
    ("2022-10", "S5", "S5", "field", "SPI Site #1 (THP 4-18-012-ELD upslope)",
     [(ND, 8.0, 5, "M-04"), (8.5, 0.10, 5, "M-04"), (ND, 0.50, 5, "M-04"), (ND, 50, 5, "BS-04;M-04"), (ND, 2.5, 5, "M-04")]),
    ("2022-10", "S8", "S8", "field", "SPI Site #2 (THP 4-18-014-ELD upslope)",
     [(ND, 16, 10, "M-04"), (16, 0.20, 10, "M-04"), (ND, 1.0, 10, "M-04"), (ND, 100, 10, "BS-04;M-04"), (ND, 5.0, 10, "M-04")]),
    ("2022-10", "TBS3 (S5, S8)", "TBS3", "trip_blank", "",
     [(ND, 1.6, 1, ""), (ND, 0.020, 1, ""), (ND, 0.10, 1, ""), (ND, 10, 1, "BS-04"), (ND, 0.50, 1, "")]),
]

# Which field-note sample id carries the coordinates of each 2022 field sample.
COORD_KEY = {("2022-03", "S4"): "S4", ("2022-10", "S5"): "S5", ("2022-10", "S8"): "S8"}


def read_summary(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb["SampleResults"]
    out = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[0] or str(r[0]).startswith("*"):
            continue
        out[str(r[0]).strip()] = list(r[8:13])
    return out


def read_coords(sampling_dir):
    coords = {}
    for rel in ("2022-03-30/20220330_DepRet.docx", "2022-10-31/20221031_DepRet.docx"):
        text = chr(10).join(p.text for p in docx.Document(os.path.join(sampling_dir, rel)).paragraphs)
        found = re.findall(r"(-?\d{1,2}\.\d{4,}),\s*(-1\d{2}\.\d{4,})\s*(?:\(\s*(S\d+))?", text)
        for lat, lon, sid in found:
            if not sid:  # March 2022 notes give one unlabeled coordinate for the single disk S4
                sid = "S4"
            coords[sid] = (lat, lon)
    return coords


def pdf_text(path):
    if not shutil.which("pdftotext"):
        return None
    t = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True).stdout
    return t if len(t.strip()) > 500 and "Hexazinone" in t else None


def fmt(v):
    if v is None:
        return ""
    s = repr(float(v))
    return s[:-2] if s.endswith(".0") else s


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__.strip().splitlines()[-1])
    root = sys.argv[1]
    sdir = os.path.join(root, "Sampling") if os.path.isdir(os.path.join(root, "Sampling")) else root
    summary = read_summary(os.path.join(sdir, "21-22_PesticideSamplingResultsSummary.xlsx"))
    coords = read_coords(sdir)

    problems = []
    # compare transcription with the summary workbook
    for ev, label, lab_id, typ, site, res in SAMPLES:
        if label not in summary:
            problems.append(f"summary workbook has no row {label}")
            continue
        for a, (val, rl, dil, q), sv in zip(ANALYTES, res, summary[label]):
            ours = "ND" if val is None else float(val)
            theirs = "ND" if str(sv).strip().upper() == "ND" else float(sv)
            if ours != theirs:
                problems.append(f"{label} {a}: lab {ours} vs summary {theirs}")
    # coordinates present for the three 2022 field samples only
    for k in ("S4", "S5", "S8"):
        if k not in coords:
            problems.append(f"no deployment coordinate found for {k}")

    # lab text check for detected values, where a text layer exists
    lab_files = {
        "2021-06": "2021-06-25/W060966_CV-RWQCB_8321_06-25-2021_FinalReport.pdf",
        "2022-03": "2022-03-30/C2E0039 SWRCB RPT.pdf",
        "2022-10": "2022-10-31/C3A2046 SWRCB rpt.pdf",
    }
    text_checked, text_unavailable = [], []
    for ev, rel in lab_files.items():
        t = pdf_text(os.path.join(sdir, rel))
        if t is None:
            text_unavailable.append(ev)
            continue
        for e, label, lab_id, typ, site, res in SAMPLES:
            if e != ev:
                continue
            for a, (val, rl, dil, q) in zip(ANALYTES, res):
                if val is not None:
                    if re.search(r"\b" + re.escape(fmt(val)) + r"\b", t):
                        text_checked.append(f"{label} {a} {fmt(val)}")
                    else:
                        problems.append(f"{label} {a}: detected value {val} not found in lab text")
    if problems:
        sys.exit("MISMATCH:" + chr(10) + chr(10).join("  " + x for x in problems))

    rows = []
    for ev, label, lab_id, typ, site, res in SAMPLES:
        e = EVENTS[ev]
        key = COORD_KEY.get((ev, label))
        lat, lon = coords[key] if key else ("", "")
        loc = "coordinates_from_field_notes" if key else "no_location"
        for a, (val, rl, dil, q) in zip(ANALYTES, res):
            detect = "non_detect" if val is None else "detect"
            qc = ""
            if typ == "trip_blank" and val is not None:
                qc = "trip_blank_detection: possible contamination for this event"
            rows.append([
                ev, e["deployed"], e["retrieved"], e["lab_sampled"],
                label, lab_id, typ, site, a,
                "ND" if val is None else fmt(val), fmt(rl), "ug/L", dil, detect,
                "; ".join(QUAL[c] for c in q.split(";") if c),
                lat, lon, loc, METHOD, qc, e["lab_matrix"], e["lab_report"], "medium",
            ])

    header = ["event", "date_deployed", "date_retrieved", "lab_sampled_date", "sample_id", "lab_sample_id",
              "sample_type", "site_label", "analyte", "result", "reporting_limit", "units", "dilution",
              "detect_flag", "qualifiers", "lat", "lon", "location_status", "method", "qc_flag",
              "lab_matrix", "source_report", "confidence"]
    with io.open(OUT, "w", encoding="utf-8", newline=chr(10)) as f:
        w = csv.writer(f, lineterminator=chr(10))
        w.writerow(header)
        w.writerows(rows)

    located = sum(1 for r in rows if r[17] != "no_location")
    summ = {
        "rows": len(rows),
        "samples": len(SAMPLES),
        "field_samples": sum(1 for s in SAMPLES if s[3] == "field"),
        "trip_blanks": sum(1 for s in SAMPLES if s[3] == "trip_blank"),
        "analytes": ANALYTES,
        "rows_located": located,
        "rows_no_location": len(rows) - located,
        "detections": sum(1 for r in rows if r[13] == "detect"),
        "detections_field": sum(1 for r in rows if r[13] == "detect" and r[6] == "field"),
        "trip_blank_detections": sum(1 for r in rows if r[13] == "detect" and r[6] == "trip_blank"),
        "summary_workbook_matches_lab": True,
        "lab_text_layer_checked": text_checked,
        "lab_text_layer_unavailable_events": text_unavailable,
        "glyphosate_analyzed": False,
        "method": METHOD,
        "loaded": False,
    }
    json.dump(summ, open(SUMMARY_JSON, "w"), indent=1)
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
