#!/usr/bin/env python3
"""Normalize San Bernardino County Public Works (#26-36639) aquatic & flood records.

Extracts:
1. Appendix A ("Applications Made by Parks and District") from the 2020-2024
   Aquatic Pesticide Annual Report .docx files inside Annual Reports.zip, plus
   the 2025 Aquatic Pesticide Annual Report_Final.pdf.
2. Complete SHA-256 manifest of all 13 top-level files in the San Bernardino
   intake directory, explicitly documenting:
   - The 3 Ag Dept xlsx files already normalized in data/incoming/2026-12/san-bernardino/
   - Herbicide Spraying 2020-2026_Zone 1.zip is a byte-for-byte duplicate of
     Herbicide Spraying 2020-2026_Flood Ops.zip (same 7 scanned PDFs, identical CRCs)
   - The 7 scanned Flood Ops PDFs + Herbacide Application Log.pdf (1p) +
     Herbacide Application Records.pdf (4p) are flagged needs_transcription.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_docx_appendix_a(docx_bytes: bytes, year: str, source_member: str) -> list[dict]:
    rows: list[dict] = []
    import io

    with zipfile.ZipFile(io.BytesIO(docx_bytes)) as zf:
        root = ET.fromstring(zf.read("word/document.xml"))

    for tbl in root.iter(f"{W_NS}tbl"):
        tbl_rows = []
        for tr in tbl.findall(f"{W_NS}tr"):
            cells = []
            for tc in tr.findall(f"{W_NS}tc"):
                txt = " ".join(
                    t.text for t in tc.iter(f"{W_NS}t") if t.text
                )
                cells.append(re.sub(r"\s+", " ", txt).strip())
            tbl_rows.append(cells)
        if not tbl_rows:
            continue
        header_join = " ".join(tbl_rows[0]).lower()
        if "water body" in header_join and ("date applied" in header_join or "product" in header_join):
            current_wb = ""
            current_date = ""
            for r in tbl_rows[1:]:
                if len(r) < 5:
                    continue
                wb = r[0].strip()
                dt = r[1].strip()
                notes = r[2].strip() if len(r) > 2 else ""
                prod = r[3].strip() if len(r) > 3 else ""
                amt = r[4].strip() if len(r) > 4 else ""
                unit = r[5].strip() if len(r) > 5 else ""
                site = r[10].strip() if len(r) > 10 else (r[-2].strip() if len(r) > 6 else "")
                target = r[11].strip() if len(r) > 11 else (r[-1].strip() if len(r) > 7 else "")

                if wb:
                    current_wb = wb
                if dt:
                    current_date = dt
                # Skip "No Application Made" summary rows or blank rows
                joined = " ".join(r).lower()
                if "no application" in joined or (not prod and not amt):
                    continue
                rows.append(
                    {
                        "agency": "San Bernardino County Flood Control District / Regional Parks",
                        "county": "San Bernardino",
                        "county_code": "36",
                        "report_year": year,
                        "water_body": current_wb,
                        "date_applied_raw": current_date,
                        "product_name": prod,
                        "amount": amt,
                        "unit": unit,
                        "site_treated": site,
                        "target_or_notes": re.sub(r"\s+", " ", f"{notes} {target}").strip(),
                        "record_type": "apap_annual_report_appendix_a",
                        "pur_overlap_status": "pur_2020_2025_overlap_aquatic_npdes",
                        "confidence": "high",
                        "source_member": source_member,
                    }
                )
    return rows


def extract_pdf_2025_appendix_a(pdf_bytes: bytes, source_member: str) -> list[dict]:
    rows: list[dict] = []
    with tempfile.NamedTemporaryFile(suffix=".pdf") as tf:
        tf.write(pdf_bytes)
        tf.flush()
        txt = subprocess.check_output(
            ["pdftotext", "-layout", "-f", "29", "-l", "36", tf.name, "-"],
            stderr=subprocess.DEVNULL,
            text=True,
        )
    # Match lines containing product + numeric amount + unit
    pat = re.compile(
        r"([A-Za-z][A-Za-z0-9 +./-]{2,35}?)\s{2,}([0-9]+(?:\.[0-9]+)?)\s+(gal|gallon|gallons|oz|ounce|ounces|pint|pints|pt|qt|quart|quarts|lb|lbs|pound|pounds|fl oz)\b",
        re.I,
    )
    current_wb = ""
    current_date = ""
    for line in txt.splitlines():
        if "No Application" in line or "Water Body Name" in line or "Quantity Copper" in line:
            continue
        dm = re.search(r"\b(\d{1,2}/\d{1,2}/20\d{2})\b", line)
        if dm:
            current_date = dm.group(1)
            prefix = line[: dm.start()].strip()
            if prefix and len(prefix) > 3:
                current_wb = re.sub(r"\s+", " ", prefix)
        pm = pat.search(line)
        if pm:
            prod = pm.group(1).strip()
            if prod.lower() in {"quantity", "amount", "units", "total"}:
                continue
            rows.append(
                {
                    "agency": "San Bernardino County Flood Control District / Regional Parks",
                    "county": "San Bernardino",
                    "county_code": "36",
                    "report_year": "2025",
                    "water_body": current_wb,
                    "date_applied_raw": current_date,
                    "product_name": prod,
                    "amount": pm.group(2).strip(),
                    "unit": pm.group(3).strip(),
                    "site_treated": "",
                    "target_or_notes": "",
                    "record_type": "apap_annual_report_appendix_a",
                    "pur_overlap_status": "pur_2020_2025_overlap_aquatic_npdes",
                    "confidence": "medium",
                    "source_member": source_member,
                }
            )
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-dir", required=True)
    ap.add_argument("--output-dir", required=True)
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    apap_rows: list[dict] = []
    annual_zip = in_dir / "Annual Reports.zip"
    if annual_zip.is_file():
        docx_targets = [
            ("2020", "Annual Reports/2020/2020 Aquatic Pesticide Annual Report 2.28.21.docx"),
            ("2021", "Annual Reports/2021/2021 Aquatic Pesticide Annual Report 2.28.22.docx"),
            ("2022", "Annual Reports/2022/2022 Aquatic Pesticide Annual Report 2.28.22.docx"),
            ("2023", "Annual Reports/2023 Annual Report/2023 Aquatic Pesticide Annual Report 2.28.23.docx"),
            ("2024", "Annual Reports/2024 Annual Report/2024 Aquatic Pesticide Annual Report 2.03.24_Final.docx"),
        ]
        with zipfile.ZipFile(annual_zip) as zf:
            names = set(zf.namelist())
            for yr, member in docx_targets:
                if member in names:
                    apap_rows.extend(extract_docx_appendix_a(zf.read(member), yr, member))
            pdf25 = "Annual Reports/2025 APAP Annual Report/2025 Aquatic Pesticide Annual Report_Final.pdf"
            if pdf25 in names:
                apap_rows.extend(extract_pdf_2025_appendix_a(zf.read(pdf25), pdf25))

    # Build top-level manifest + verify Flood Ops vs Zone 1 zip duplication
    manifest = []
    flood_sha = ""
    zone1_sha = ""
    for p in sorted(in_dir.iterdir()):
        if not p.is_file():
            continue
        sha = sha256_file(p)
        low = p.name.lower()
        if "flood ops" in low:
            flood_sha = sha
        if "zone 1" in low:
            zone1_sha = sha

        if low.endswith(".xlsx"):
            doc_type = "ag_dept_xlsx_already_normalized_in_san_bernardino_dir"
            cls = "summary_only_or_pur_duplicate" if "purs" in low else "reference_or_monitoring_only"
            notes = "Already normalized in data/incoming/2026-12/san-bernardino/"
        elif "annual reports.zip" in low:
            doc_type = "apap_annual_reports_zip_564_files"
            cls = "reference_or_monitoring_only"
            notes = "2020-2025 Aquatic Pesticide Annual Reports (Appendix A extracted here; also includes 72 lab EDD xls & monitoring reports)"
        elif "flood ops" in low:
            doc_type = "scanned_herbicide_spraying_2020_2026_zip"
            cls = "needs_transcription"
            notes = "7 image-only scanned PDFs (2020-2026)"
        elif "zone 1" in low:
            doc_type = "duplicate_of_flood_ops_zip"
            cls = "needs_transcription"
            notes = "Byte-for-byte duplicate of Herbicide Spraying 2020-2026_Flood Ops.zip (same 7 PDFs & CRCs)"
        elif "herbacide application" in low:
            doc_type = "scanned_herbicide_application_pdf"
            cls = "needs_transcription"
            notes = "Image-only scan"
        elif "aquatic pesticide permit" in low:
            doc_type = "apap_permit_and_plan_zip"
            cls = "reference_or_monitoring_only"
            notes = "General Permit Order 2013-0002-DWQ, APAP, and NOI"
        else:
            doc_type = "contract_mou_or_board_item"
            cls = "reference_or_monitoring_only"
            notes = "MOU / Contract / Board Agenda Item"

        manifest.append(
            {
                "filename": p.name,
                "sha256": sha,
                "size_bytes": p.stat().st_size,
                "doc_type": doc_type,
                "classification": cls,
                "notes": notes,
            }
        )

    apap_cols = [
        "agency",
        "county",
        "county_code",
        "report_year",
        "water_body",
        "date_applied_raw",
        "product_name",
        "amount",
        "unit",
        "site_treated",
        "target_or_notes",
        "record_type",
        "pur_overlap_status",
        "confidence",
        "source_member",
    ]
    with (out_dir / "san-bernardino-pw-apap-annual-reports-2020-2025.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        w = csv.DictWriter(f, fieldnames=apap_cols)
        w.writeheader()
        w.writerows(apap_rows)

    with (out_dir / "san-bernardino-pw-file-manifest.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        w = csv.DictWriter(f, fieldnames=list(manifest[0].keys()))
        w.writeheader()
        w.writerows(manifest)

    summary = {
        "agency": "San Bernardino County Public Works / Flood Control District",
        "request_id": "#26-36639",
        "county": "San Bernardino",
        "loaded": False,
        "top_level_files": len(manifest),
        "apap_appendix_a_rows_extracted": len(apap_rows),
        "apap_rows_by_year": dict(sorted(Counter(r["report_year"] for r in apap_rows).items())),
        "flood_ops_and_zone1_zips_identical": bool(flood_sha and flood_sha == zone1_sha),
        "classification_overall": "reference_or_monitoring_only (APAP Annual Reports 2020-2025 & MOUs/permits; aquatic applications overlap CDPR PUR 2020-2025 and lack PLSS coordinates) + needs_transcription (7 scanned 2020-2026 Flood Ops PDFs + 2 scanned Herbicide Application PDFs)",
        "privacy_redactions": [
            "Search Criteria sheets and staff emails already stripped in sibling san-bernardino/ normalization",
            "No staff names, signatures, or personal contact details extracted from APAP reports or MOUs",
        ],
    }
    (out_dir / "normalize_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
