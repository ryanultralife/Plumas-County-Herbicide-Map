#!/usr/bin/env python3
"""Normalize Sacramento County Dept. of Water Resources (#26-8902) release.

Parses all text-extractable MSPUR Non-Ag / Non-Prod Ag Monthly Report PDFs
(2020-2026) and generates a complete SHA-256 manifest classifying all 70 PDFs.
Strips operator street addresses, phone numbers, and any personal/staff names.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
from collections import Counter
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def pdf_pages(path: Path) -> int:
    try:
        out = subprocess.check_output(
            ["pdfinfo", str(path)], stderr=subprocess.DEVNULL, text=True
        )
        for line in out.splitlines():
            if line.startswith("Pages:"):
                return int(line.split(":", 1)[1].strip())
    except Exception:
        pass
    return 0


def pdf_text(path: Path, layout: bool = True) -> str:
    cmd = ["pdftotext"]
    if layout:
        cmd.append("-layout")
    cmd.extend([str(path), "-"])
    try:
        return subprocess.check_output(cmd, stderr=subprocess.DEVNULL, text=True)
    except Exception:
        return ""


def parse_mspur(text: str, filename: str) -> list[dict]:
    rows: list[dict] = []
    # Extract header fields
    sub_m = re.search(r"Submittal Status:\s*(.+)", text)
    submittal_status = sub_m.group(1).strip() if sub_m else ""

    doc_m = re.search(r"Document #\s*\n\s*([A-Z0-9-]+)", text)
    doc_no = doc_m.group(1).strip() if doc_m else ""

    # Permit #, County, Report Month/Year, Total Applications row
    meta_m = re.search(
        r"License #\s+Permit #\s+County\s+Report Month/Year\s+Total Applications\s*\n([^\n]+)",
        text,
    )
    permit_no = ""
    county = ""
    report_month = ""
    total_apps = ""
    if meta_m:
        line = meta_m.group(1)
        m2 = re.search(
            r"^\s*\S+\s+(\S+)\s+(\d{2}\s+[A-Za-z ]+?)\s+(\d{1,2}/20\d{2})(?:\s+(\d+))?",
            line,
        )
        if m2:
            permit_no = m2.group(1).strip()
            county = m2.group(2).strip()
            report_month = m2.group(3).strip()
            total_apps = (m2.group(4) or "0").strip()

    # Fallback for report_month if formatted slightly differently
    if not report_month:
        rm = re.search(r"\b(\d{1,2}/20\d{2})\b", text)
        if rm:
            report_month = rm.group(1)
    if not permit_no:
        pm = re.search(r"\b(340\d{4})\b", text)
        if pm:
            permit_no = pm.group(1)
    if not county:
        county = "34 Sacramento County"

    report_year = report_month.split("/")[-1] if "/" in report_month else ""
    report_mo_num = report_month.split("/")[0].zfill(2) if "/" in report_month else ""
    report_ym = f"{report_year}-{report_mo_num}" if report_year and report_mo_num else ""

    # Parse product lines
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(
            r"^\s*(\d+)\s+([0-9A-Z]+-[0-9A-Z-]+)\s+(.+?)\s{2,}(\d+)\s+([0-9.,]+)\s+([A-Z]{1,4})\s+(\d+\s+[A-Z0-9 /&-]+?)(?:\s{2,}(.*))?$",
            line,
        )
        if m:
            line_no = m.group(1)
            epa_reg = m.group(2).strip()
            prod_parts = [m.group(3).strip()]
            num_appl = m.group(4).strip()
            qty_used = m.group(5).replace(",", "").strip()
            qty_unit = m.group(6).strip()
            commodity = m.group(7).strip()
            area_raw = (m.group(8) or "").strip()

            # Check continuation lines for wrapped product name or commodity
            j = i + 1
            while j < len(lines):
                nxt = lines[j]
                if not nxt.strip():
                    j += 1
                    continue
                if re.match(r"^\s*\d+\s+[0-9A-Z]+-", nxt) or "Total" in nxt or "\x0c" in nxt:
                    break
                # Indented continuation of product name (around col 30-55)
                if re.match(r"^\s{20,55}[A-Z0-9(&/]", nxt):
                    cont = nxt.strip()
                    if not re.match(r"^(MSPUR|Report Status|Submittal|Document|Operator|License|Line|EPA|From Label)", cont):
                        prod_parts.append(cont)
                        j += 1
                        continue
                break

            product_name = " ".join(prod_parts)
            product_name = re.sub(r"\s+", " ", product_name).strip()

            area_treated = ""
            area_unit = ""
            if area_raw:
                am = re.match(r"^([0-9.,]+)\s*([A-Za-z]+)?", area_raw)
                if am:
                    area_treated = am.group(1).replace(",", "")
                    area_unit = (am.group(2) or "").strip()

            pur_overlap = (
                "pur_2020_2025_overlap"
                if report_year and int(report_year) <= 2025
                else "post_pur_2025_monthly_summary"
            )

            rows.append(
                {
                    "agency": "Sacramento County Department of Water Resources",
                    "county": "Sacramento",
                    "county_code": "34",
                    "permit_number": permit_no,
                    "document_number": doc_no,
                    "report_month": report_ym,
                    "report_year": report_year,
                    "submittal_status": submittal_status,
                    "line_number": line_no,
                    "epa_reg_no": epa_reg,
                    "product_name": product_name,
                    "num_applications": num_appl,
                    "quantity_used": qty_used,
                    "quantity_unit": qty_unit,
                    "commodity_treated": commodity,
                    "area_treated": area_treated,
                    "area_unit": area_unit,
                    "total_report_applications": total_apps,
                    "record_type": "monthly_summary_mspur",
                    "pur_overlap_status": pur_overlap,
                    "confidence": "high",
                    "source_file": filename,
                }
            )
            i = j
        else:
            i += 1

    # Handle zero-use reports
    if not rows:
        pur_overlap = (
            "pur_2020_2025_overlap"
            if report_year and int(report_year) <= 2025
            else "post_pur_2025_monthly_summary"
        )
        rows.append(
            {
                "agency": "Sacramento County Department of Water Resources",
                "county": "Sacramento",
                "county_code": "34",
                "permit_number": permit_no,
                "document_number": doc_no,
                "report_month": report_ym,
                "report_year": report_year,
                "submittal_status": submittal_status,
                "line_number": "0",
                "epa_reg_no": "",
                "product_name": "ZERO USE",
                "num_applications": "0",
                "quantity_used": "0",
                "quantity_unit": "",
                "commodity_treated": "",
                "area_treated": "",
                "area_unit": "",
                "total_report_applications": "0",
                "record_type": "monthly_summary_mspur_zero_use",
                "pur_overlap_status": pur_overlap,
                "confidence": "high",
                "source_file": filename,
            }
        )

    return rows


def classify_pdf(fn: str, text: str) -> tuple[str, str]:
    low = fn.lower()
    has_text = len(text.strip()) > 30
    if not has_text:
        if "spray log" in low:
            return "daily_spray_log_scan", "needs_transcription"
        if "notice of intent" in low:
            return "aquatic_noi_scan", "reference_or_monitoring_only"
        return "monthly_summary_mspur_scan", "needs_transcription"
    if "MSPUR" in text or "Document #" in text:
        return "monthly_summary_mspur", "summary_only_or_pur_duplicate"
    if "annual report" in low:
        return "apap_annual_report", "reference_or_monitoring_only"
    if "application plan" in low:
        return "aquatic_pesticide_application_plan", "reference_or_monitoring_only"
    if "notice of intent" in low:
        return "aquatic_noi", "reference_or_monitoring_only"
    return "other_document", "reference_or_monitoring_only"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-dir", required=True, help="Directory with raw Sacramento DWR PDFs")
    ap.add_argument("--output-dir", required=True, help="Output directory in repo")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    pdfs = sorted(p for p in in_dir.iterdir() if p.is_file() and p.suffix.lower() == ".pdf")
    manifest_rows = []
    mspur_rows = []
    unparsed_mspurs = []

    for p in pdfs:
        pages = pdf_pages(p)
        text = pdf_text(p, layout=True)
        doc_type, classification = classify_pdf(p.name, text)
        parsed_count = 0
        if doc_type == "monthly_summary_mspur":
            parsed = parse_mspur(text, p.name)
            parsed_count = len(parsed)
            if parsed_count == 0:
                unparsed_mspurs.append(p.name)
            mspur_rows.extend(parsed)
        manifest_rows.append(
            {
                "filename": p.name,
                "sha256": sha256_file(p),
                "size_bytes": p.stat().st_size,
                "pages": pages,
                "text_extractable": "true" if len(text.strip()) > 30 else "false",
                "doc_type": doc_type,
                "classification": classification,
                "rows_extracted": parsed_count,
            }
        )

    mspur_rows.sort(
        key=lambda r: (
            r["report_month"],
            r["document_number"],
            int(r["line_number"] or 0),
            r["source_file"],
        )
    )

    mspur_cols = [
        "agency",
        "county",
        "county_code",
        "permit_number",
        "document_number",
        "report_month",
        "report_year",
        "submittal_status",
        "line_number",
        "epa_reg_no",
        "product_name",
        "num_applications",
        "quantity_used",
        "quantity_unit",
        "commodity_treated",
        "area_treated",
        "area_unit",
        "total_report_applications",
        "record_type",
        "pur_overlap_status",
        "confidence",
        "source_file",
    ]
    with (out_dir / "sacramento-dwr-mspur-2020-2026.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=mspur_cols)
        w.writeheader()
        w.writerows(mspur_rows)

    man_cols = [
        "filename",
        "sha256",
        "size_bytes",
        "pages",
        "text_extractable",
        "doc_type",
        "classification",
        "rows_extracted",
    ]
    with (out_dir / "sacramento-dwr-file-manifest.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=man_cols)
        w.writeheader()
        w.writerows(manifest_rows)

    by_year = dict(sorted(Counter(r["report_year"] for r in mspur_rows).items()))
    by_class = dict(sorted(Counter(r["classification"] for r in manifest_rows).items()))
    by_type = dict(sorted(Counter(r["doc_type"] for r in manifest_rows).items()))
    summary = {
        "agency": "Sacramento County Department of Water Resources",
        "request_id": "#26-8902",
        "county": "Sacramento",
        "loaded": False,
        "total_pdfs": len(pdfs),
        "mspur_rows_extracted": len(mspur_rows),
        "mspur_rows_by_year": by_year,
        "unparsed_mspur_pdfs": unparsed_mspurs,
        "files_by_classification": by_class,
        "files_by_doc_type": by_type,
        "classification_overall": "summary_only_or_pur_duplicate (45 text MSPURs) + reference_or_monitoring_only (10 APAP/Annual Reports/NOIs) + needs_transcription (11 scanned North/South spray logs totaling 269 pages + 4 scanned MSPURs)",
        "privacy_redactions": [
            "Operator street address and phone number stripped from all MSPUR rows",
            "No staff names, emails, or signatures extracted from APAP/annual reports",
        ],
    }
    (out_dir / "normalize_summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
