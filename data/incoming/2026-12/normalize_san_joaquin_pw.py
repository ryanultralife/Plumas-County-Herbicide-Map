#!/usr/bin/env python3
"""Normalize San Joaquin County Public Works partial production (Dec 14, 2026).

Extracts:
1. Ag Records/SJC Channel Maintenance.xlsx (CalAgPermits monthly summary, stripping
   staff usernames in Entered By / Submitted By and any Search Criteria).
2. Public Works Records/Copy of Herbicide Name and EPA Number_.pdf (product/EPA lookup).
3. Optional sample roadside transcription CSV (if supplied) covering 27 sample lines
   from scanned 2021/2024/2026 Spray Sheets (public road/canal intersections only).
4. Full SHA-256 manifest of all 24 raw delivery files, flagging the 1,472-page
   handwritten Spray Sheets PDFs and 60-page scanned Ag Pesticide Reports as
   needs_transcription while noting the 2026-12-28 final production.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

import openpyxl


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


def parse_channel_maintenance(xlsx_path: Path) -> list[dict]:
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    rows: list[dict] = []
    for name in wb.sheetnames:
        if "search criteria" in name.lower():
            continue
        ws = wb[name]
        header = None
        for raw in ws.iter_rows(values_only=True):
            if header is None:
                header = [str(c).strip() if c is not None else "" for c in raw]
                continue
            if not any(v is not None and str(v).strip() != "" for v in raw):
                continue
            rec = {header[i]: raw[i] for i in range(min(len(header), len(raw))) if header[i]}
            my = rec.get("Month/Year")
            if isinstance(my, (dt.datetime, dt.date)):
                report_ym = my.strftime("%Y-%m")
                report_year = str(my.year)
            else:
                s = str(my or "").strip()
                report_ym = s
                m = re.search(r"(20\d{2})", s)
                report_year = m.group(1) if m else ""

            qty = rec.get("Quantity Used")
            qty_str = "" if qty is None else str(qty).strip()
            treated = rec.get("Treated Amount")
            treated_str = "" if treated is None else str(treated).strip()
            num_appl = rec.get("# Appl.")
            num_appl_str = "" if num_appl is None else str(num_appl).strip()

            pur_overlap = (
                "pur_2020_2025_overlap"
                if report_year and int(report_year) <= 2025
                else "post_pur_2025_monthly_summary"
            )
            rows.append(
                {
                    "agency": "San Joaquin County Public Works / Channel Maintenance",
                    "county": "San Joaquin",
                    "county_code": "39",
                    "permit_number": str(rec.get("Permit #") or "").strip(),
                    "permittee": str(rec.get("Permittee") or "").strip(),
                    "report_month": report_ym,
                    "report_year": report_year,
                    "zero_use": str(rec.get("Zero Use") or "").strip(),
                    "product_name": str(rec.get("Product") or "").strip(),
                    "epa_reg_no": str(rec.get("EPA Reg No") or "").strip(),
                    "quantity_used": qty_str,
                    "quantity_unit": str(rec.get("Quantity Units") or "").strip(),
                    "num_applications": num_appl_str,
                    "commodity_code": str(rec.get("Commodity Code") or "").strip(),
                    "commodity": str(rec.get("Commodity") or "").strip(),
                    "treated_amount": treated_str,
                    "treated_units": str(rec.get("Treated Units") or "").strip(),
                    "document_number": str(rec.get("Document #") or "").strip(),
                    "report_status": str(rec.get("Rpt Status") or "").strip(),
                    "submittal_status": str(rec.get("Sub Status") or "").strip(),
                    "record_type": "monthly_summary_mspur",
                    "pur_overlap_status": pur_overlap,
                    "confidence": "high",
                    "source_file": xlsx_path.name,
                }
            )
    rows.sort(key=lambda r: (r["report_month"], r["document_number"], r["product_name"], r["quantity_used"]))
    return rows


def parse_herbicide_epa(pdf_path: Path) -> list[dict]:
    txt = subprocess.check_output(
        ["pdftotext", "-layout", str(pdf_path), "-"], stderr=subprocess.DEVNULL, text=True
    )
    rows = []
    for line in txt.splitlines():
        s = line.strip()
        if not s or s.upper().startswith("PRODUCT"):
            continue
        m = re.match(r"^(.+?)\s{2,}([0-9A-Z-]+)$", s)
        if m:
            rows.append(
                {
                    "product_name": m.group(1).strip(),
                    "epa_reg_no": m.group(2).strip(),
                    "source_file": pdf_path.name,
                }
            )
    return rows


def classify_file(rel: str) -> tuple[str, str]:
    low = rel.lower()
    if "channel maintenance.xlsx" in low:
        return "monthly_summary_mspur_xlsx", "summary_only_or_pur_duplicate"
    if "spray sheets.pdf" in low:
        return "handwritten_daily_spray_sheets_scan", "needs_transcription"
    if "ag pest" in low and low.endswith(".pdf"):
        return "monthly_ag_pesticide_report_scan", "needs_transcription"
    if "nutrien pest control recommendation" in low:
        return "pca_recommendation_scan", "reference_or_monitoring_only"
    if "herbicide name and epa" in low:
        return "herbicide_epa_reference", "reference_or_monitoring_only"
    if "job numbers map" in low:
        return "road_district_job_map", "reference_or_monitoring_only"
    if "cpra response" in low:
        return "cpra_response_letter", "reference_or_monitoring_only"
    return "other_document", "reference_or_monitoring_only"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-dir", required=True, help="Raw San Joaquin PW intake directory")
    ap.add_argument("--sample-csv", default="", help="Optional sample roadside transcription CSV")
    ap.add_argument("--output-dir", required=True, help="Output directory in repo")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Raw delivery files live under _response-letter, Public Works Records, Ag Records
    raw_files = []
    for sub in ["_response-letter", "Public Works Records", "Ag Records"]:
        d = in_dir / sub
        if d.is_dir():
            for p in sorted(d.iterdir()):
                if p.is_file() and p.suffix.lower() in {".pdf", ".xlsx", ".xls", ".csv"}:
                    raw_files.append(p)

    channel_rows = parse_channel_maintenance(in_dir / "Ag Records" / "SJC Channel Maintenance.xlsx")
    epa_rows = parse_herbicide_epa(
        in_dir / "Public Works Records" / "Copy of Herbicide Name and EPA Number_.pdf"
    )

    sample_rows = []
    if args.sample_csv and Path(args.sample_csv).is_file():
        with Path(args.sample_csv).open("r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                sample_rows.append(
                    {
                        "agency": "San Joaquin County Public Works",
                        "county": "San Joaquin",
                        "year": r.get("year", "").strip(),
                        "date": r.get("date", "").strip(),
                        "road_name": r.get("road_name", "").strip(),
                        "location_limits_from_to": r.get("location_limits_from_to", "").strip(),
                        "acres_sprayed_raw": r.get("acres_sprayed", "").strip(),
                        "material_product": r.get("material_product", "").strip(),
                        "amount": r.get("amount", "").strip(),
                        "unit": r.get("unit", "").strip(),
                        "source_page_ref": r.get("source_page_ref", "").strip(),
                        "transcription_confidence": r.get("transcription_confidence", "").strip(),
                        "record_type": "partial_sample_handwritten_roadside_log",
                    }
                )

    manifest_rows = []
    total_spray_sheet_pages = 0
    total_ag_report_pages = 0
    for p in raw_files:
        rel = p.relative_to(in_dir).as_posix()
        pages = pdf_pages(p) if p.suffix.lower() == ".pdf" else 0
        doc_type, classification = classify_file(rel)
        if doc_type == "handwritten_daily_spray_sheets_scan":
            total_spray_sheet_pages += pages
        elif doc_type == "monthly_ag_pesticide_report_scan":
            total_ag_report_pages += pages
        manifest_rows.append(
            {
                "relative_path": rel,
                "sha256": sha256_file(p),
                "size_bytes": p.stat().st_size,
                "pages": pages,
                "doc_type": doc_type,
                "classification": classification,
            }
        )

    chan_cols = list(channel_rows[0].keys()) if channel_rows else []
    with (out_dir / "san-joaquin-pw-channel-maintenance-mspur-2021-2026.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        w = csv.DictWriter(f, fieldnames=chan_cols)
        w.writeheader()
        w.writerows(channel_rows)

    with (out_dir / "san-joaquin-pw-herbicide-epa-reference.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        w = csv.DictWriter(f, fieldnames=["product_name", "epa_reg_no", "source_file"])
        w.writeheader()
        w.writerows(epa_rows)

    if sample_rows:
        with (out_dir / "san-joaquin-pw-roadside-sample-transcription.csv").open(
            "w", newline="", encoding="utf-8"
        ) as f:
            w = csv.DictWriter(f, fieldnames=list(sample_rows[0].keys()))
            w.writeheader()
            w.writerows(sample_rows)

    with (out_dir / "san-joaquin-pw-file-manifest.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        w = csv.DictWriter(
            f, fieldnames=["relative_path", "sha256", "size_bytes", "pages", "doc_type", "classification"]
        )
        w.writeheader()
        w.writerows(manifest_rows)

    summary = {
        "agency": "San Joaquin County Public Works (Partial Production)",
        "county": "San Joaquin",
        "loaded": False,
        "final_production_expected": "2026-12-28",
        "raw_files_inventoried": len(manifest_rows),
        "channel_maintenance_mspur_rows": len(channel_rows),
        "channel_maintenance_rows_by_year": dict(sorted(Counter(r["report_year"] for r in channel_rows).items())),
        "herbicide_epa_reference_rows": len(epa_rows),
        "roadside_sample_transcription_rows": len(sample_rows),
        "spray_sheets_total_pages_needs_transcription": total_spray_sheet_pages,
        "ag_pesticide_reports_total_pages_needs_transcription": total_ag_report_pages,
        "files_by_classification": dict(sorted(Counter(r["classification"] for r in manifest_rows).items())),
        "classification_overall": "summary_only_or_pur_duplicate (Channel Maintenance MSPUR) + needs_transcription (1,472-page handwritten Spray Sheets & 60-page scanned Ag Pesticide Reports; awaiting 2026-12-28 final production)",
        "privacy_redactions": [
            "Entered By and Submitted By staff usernames stripped from SJC Channel Maintenance.xlsx",
            "No applicator names, signatures, or private street addresses included",
        ],
    }
    (out_dir / "normalize_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
