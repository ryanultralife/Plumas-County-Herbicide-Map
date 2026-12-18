#!/usr/bin/env python3
"""Town of Paradise Public Works: CPRA #26-923 (14 PDFs, released 2026-12-18).

Inputs (raw folder, kept out of the repo):
  * 11 image-only scanned PDFs (0081_001.pdf through 0092_001.pdf; 471 pages total):
    - 2020-2022 handwritten Town of Paradise PW Activity Sheets (dates, road locations,
      products/amounts, crew names)
    - 2023-2026 monthly packets (MSPUR Non-Ag Monthly Reports for Paradise Public Works,
      Permit 0407053, Butte County, followed by handwritten daily activity sheets)
    - Flagged as needs_transcription (0092_001.pdf covers 2026, which is net-new vs PUR 2020-2025).
  * 1 two-page scanned 2026 contractor TELUS Agronomy MSPUR (Spray report for Fall 2026.pdf):
    - March 2026 (4 product lines + 1 comment note for 21.85 gal KALO MSO)
    - November 2026 (3 product lines)
    - Transcribed cleanly below; individual operator name, address, phone, and license # withheld.
  * 2 No-Spray zone files (No Spray Zones.pdf, Town of Paradise No Spray Map.pdf):
    - Contain private resident street addresses — STRICTLY PRIVACY-WITHHELD (manifest only).

Outputs (data/incoming/2026-12/paradise-pw/):
  paradise-pw-file-manifest.csv              sha256, pages, text layer, doc type, year, privacy status
  paradise-pw-fall-2026-contractor-mspur.csv 7 transcribed product lines (+ 1 comment note) from 2026 MSPUR
  normalize_summary.json

Privacy:
  * No Spray Zones.pdf (12 pages of private street addresses) and Town of Paradise No Spray Map.pdf
    are never extracted; manifest only.
  * Individual contractor operator name, street address, phone, and license # on Spray report for
    Fall 2026.pdf are withheld.
  * Staff names on handwritten activity sheets are never extracted.

Usage (from repo root):
    python data/incoming/2026-12/normalize_paradise_pw.py <raw folder>
"""
import os
import sys
import re
import csv
import json
import hashlib
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)
import pymupdf as fitz

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "paradise-pw")

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b")
STREET = re.compile(
    r"\b\d{1,6}\s+(?:[NSEW]\.?\s+)?(?:[A-Z][A-Za-z]*\s+){0,3}"
    r"(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Way|Court|Ct)\b\.?",
    re.I,
)

FILE_META = {
    "0081_001.pdf": ("handwritten_pw_activity_sheets", "2020", "needs_transcription_handwritten"),
    "0082_001.pdf": ("handwritten_pw_activity_sheets", "2021", "needs_transcription_handwritten"),
    "0083_001.pdf": ("handwritten_pw_activity_sheets", "2022", "needs_transcription_handwritten"),
    "0084_001.pdf": ("mspur_and_activity_sheets_packet", "2023", "needs_transcription_scanned"),
    "0085_001.pdf": ("mspur_and_activity_sheets_packet", "2024", "needs_transcription_scanned"),
    "0087_001.pdf": ("mspur_monthly_report_zero_apps", "2025-01", "needs_transcription_scanned"),
    "0088_001.pdf": ("mspur_and_activity_sheets_packet", "2025-03", "needs_transcription_scanned"),
    "0089_001.pdf": ("mspur_and_activity_sheets_packet", "2025-04", "needs_transcription_scanned"),
    "0090_001.pdf": ("mspur_and_activity_sheets_packet", "2025-05", "needs_transcription_scanned"),
    "0091_001.pdf": ("mspur_and_activity_sheets_packet", "2025-06", "needs_transcription_scanned"),
    "0092_001.pdf": ("mspur_and_activity_sheets_packet", "2026", "needs_transcription_scanned_priority_2026"),
    "Spray report for Fall 2026.pdf": ("contractor_mspur_monthly_summary", "2026-03,2026-11", "transcribed_operator_pii_withheld"),
    "No Spray Zones.pdf": ("private_no_spray_address_list", "unknown", "privacy_withheld_no_spray_list"),
    "Town of Paradise No Spray Map.pdf": ("private_no_spray_map", "unknown", "privacy_withheld_no_spray_list"),
}

# Transcribed visually from the 2-page scanned TELUS Agronomy MSPUR (Spray report for Fall 2026.pdf).
# Individual operator name, street address, phone, and license # are intentionally withheld.
FALL_2026_MSPUR = [
    {
        "month_year": "2026-03-01",
        "county": "Butte",
        "county_code": "04",
        "commodity_code": "40",
        "commodity": "Right-of-Way Pest Control",
        "product": "MAX-IT",
        "epa_reg_no": "0071058-50007-AA-0000000",
        "quantity_used": "19.68",
        "quantity_units": "GA",
        "n_appl": 1,
        "report_total_apps": 4,
        "report_created_date": "2026-04-07",
        "telus_doc_id": "106227-60409",
        "notes": "Report comment also notes 21.85 gal of KALO MSO used (not found in TELUS product lookup).",
        "source_file": "Spray report for Fall 2026.pdf",
        "source_page": 1,
    },
    {
        "month_year": "2026-03-01",
        "county": "Butte",
        "county_code": "04",
        "commodity_code": "40",
        "commodity": "Right-of-Way Pest Control",
        "product": "AGRISOLUTIONS CORNERSTONE PLUS",
        "epa_reg_no": "0001381-00192-AA-0000000",
        "quantity_used": "65.62",
        "quantity_units": "GA",
        "n_appl": 1,
        "report_total_apps": 4,
        "report_created_date": "2026-04-07",
        "telus_doc_id": "106227-60409",
        "notes": "",
        "source_file": "Spray report for Fall 2026.pdf",
        "source_page": 1,
    },
    {
        "month_year": "2026-03-01",
        "county": "Butte",
        "county_code": "04",
        "commodity_code": "40",
        "commodity": "Right-of-Way Pest Control",
        "product": "RECKON 280SL HERBICIDE (Alternate Active - Registered 20120507)",
        "epa_reg_no": "0088685-00002-AA-0084237",
        "quantity_used": "43.75",
        "quantity_units": "GA",
        "n_appl": 1,
        "report_total_apps": 4,
        "report_created_date": "2026-04-07",
        "telus_doc_id": "106227-60409",
        "notes": "",
        "source_file": "Spray report for Fall 2026.pdf",
        "source_page": 1,
    },
    {
        "month_year": "2026-03-01",
        "county": "Butte",
        "county_code": "04",
        "commodity_code": "40",
        "commodity": "Right-of-Way Pest Control",
        "product": "Esplanade 200 SC",
        "epa_reg_no": "0101563-00144-AA-0000000",
        "quantity_used": "6.80",
        "quantity_units": "GA",
        "n_appl": 1,
        "report_total_apps": 4,
        "report_created_date": "2026-04-07",
        "telus_doc_id": "106227-60409",
        "notes": "",
        "source_file": "Spray report for Fall 2026.pdf",
        "source_page": 1,
    },
    {
        "month_year": "2026-11-01",
        "county": "Butte",
        "county_code": "04",
        "commodity_code": "40",
        "commodity": "Right-of-Way Pest Control",
        "product": "Esplanade 200 SC",
        "epa_reg_no": "0101563-00144-AA-0000000",
        "quantity_used": "9.93",
        "quantity_units": "GA",
        "n_appl": 1,
        "report_total_apps": 1,
        "report_created_date": "2026-12-10",
        "telus_doc_id": "106227-61748",
        "notes": "",
        "source_file": "Spray report for Fall 2026.pdf",
        "source_page": 2,
    },
    {
        "month_year": "2026-11-01",
        "county": "Butte",
        "county_code": "04",
        "commodity_code": "40",
        "commodity": "Right-of-Way Pest Control",
        "product": "Cornerstone Plus",
        "epa_reg_no": "0001381-00192-AA-0000000",
        "quantity_used": "155.10",
        "quantity_units": "GA",
        "n_appl": 1,
        "report_total_apps": 1,
        "report_created_date": "2026-12-10",
        "telus_doc_id": "106227-61748",
        "notes": "",
        "source_file": "Spray report for Fall 2026.pdf",
        "source_page": 2,
    },
    {
        "month_year": "2026-11-01",
        "county": "Butte",
        "county_code": "04",
        "commodity_code": "40",
        "commodity": "Right-of-Way Pest Control",
        "product": "KALO CROP OIL CONCENTRATE",
        "epa_reg_no": "0045989-50015-AA-0000000",
        "quantity_used": "14",
        "quantity_units": "GA",
        "n_appl": 1,
        "report_total_apps": 1,
        "report_created_date": "2026-12-10",
        "telus_doc_id": "106227-61748",
        "notes": "",
        "source_file": "Spray report for Fall 2026.pdf",
        "source_page": 2,
    },
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_csv(filename, rows, cols=None):
    if not rows:
        return
    cols = cols or list(rows[0].keys())
    for r in rows:
        for k, v in r.items():
            sv = str(v or "")
            assert not EMAIL.search(sv), f"Email leak in {filename}.{k}: {sv}"
            assert not PHONE.search(sv), f"Phone leak in {filename}.{k}: {sv}"
            assert not STREET.search(sv), f"Street leak in {filename}.{k}: {sv}"
    outp = os.path.join(OUT, filename)
    with open(outp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main(raw):
    os.makedirs(OUT, exist_ok=True)
    manifest = []
    scanned_pages_needing_transcription = 0

    for fn in sorted(os.listdir(raw)):
        if not fn.lower().endswith(".pdf"):
            continue
        fp = os.path.join(raw, fn)
        doc = fitz.open(fp)
        n_pages = len(doc)
        txt_pages = sum(1 for i in range(n_pages) if len(doc[i].get_text("text").strip()) > 20)
        doc.close()
        doc_type, yr, status = FILE_META.get(fn, ("other", "", "needs_review"))
        if status.startswith("needs_transcription"):
            scanned_pages_needing_transcription += n_pages
        manifest.append({
            "filename": fn,
            "sha256": sha256_file(fp),
            "size_bytes": os.path.getsize(fp),
            "pages": n_pages,
            "text_layer_pages": txt_pages,
            "doc_type": doc_type,
            "year_coverage": yr,
            "status_and_privacy": status,
        })

    write_csv("paradise-pw-file-manifest.csv", manifest)
    write_csv("paradise-pw-fall-2026-contractor-mspur.csv", FALL_2026_MSPUR)

    summary = {
        "agency": "Town of Paradise Public Works",
        "request_id": "CPRA #26-923",
        "permit_no_observed": "0407053",
        "county": "Butte",
        "classification": "needs_transcription",
        "loaded": False,
        "files_total": len(manifest),
        "scanned_packets_needing_transcription": 11,
        "scanned_pages_needing_transcription": scanned_pages_needing_transcription,
        "priority_2026_packet": "0092_001.pdf (34 pages, image-only)",
        "fall_2026_contractor_mspur_rows": len(FALL_2026_MSPUR),
        "no_spray_files_withheld": 2,
        "pur_overlap_note": "2020-2025 MSPUR monthly summaries overlap CDPR PUR 2020-2025 (Butte County, Permit 0407053), though the handwritten daily Activity Sheets add road-level locations. 0092_001.pdf (34p) and Spray report for Fall 2026.pdf (2p, transcribed) cover 2026, which is net-new vs PUR.",
        "location_precision": "county_level_for_mspur; road_level_in_untranscribed_handwritten_activity_sheets",
        "confidence": "high_for_fall_2026_mspur",
        "privacy_withheld": [
            "No Spray Zones.pdf (12 pages of private resident street addresses)",
            "Town of Paradise No Spray Map.pdf",
            "Individual contractor operator name, street address, phone, and license # on Spray report for Fall 2026.pdf",
            "Staff names on handwritten PW Activity Sheets",
        ],
    }
    with open(os.path.join(OUT, "normalize_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(f"usage: python {os.path.basename(sys.argv[0])} <raw folder>")
    main(sys.argv[1])
