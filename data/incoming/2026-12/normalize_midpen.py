#!/usr/bin/env python3
"""Normalize Midpeninsula Regional Open Space District (Midpen) first-batch MSPUR PDFs.

Parses all 16 MSPUR Non-Ag / Non-Prod Ag Monthly Report PDFs and builds a SHA-256
file manifest. Strips operator street address, phone numbers, and PRA request letter
correspondence details.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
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


def pdf_text(path: Path) -> str:
    return subprocess.check_output(
        ["pdftotext", "-layout", str(path), "-"], stderr=subprocess.DEVNULL, text=True
    )


def parse_mspur(text: str, filename: str) -> list[dict]:
    rows: list[dict] = []
    sub_m = re.search(r"Submittal Status:\s*(.+)", text)
    submittal_status = sub_m.group(1).strip() if sub_m else ""

    doc_m = re.search(r"Document #\s*\n\s*([A-Z0-9-]+)", text)
    doc_no = doc_m.group(1).strip() if doc_m else ""

    meta_m = re.search(
        r"License #\s+Permit #\s+County\s+Report Month/Year\s+Total Applications\s*\n([^\n]+)",
        text,
    )
    permit_no = ""
    county_raw = ""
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
            county_raw = m2.group(2).strip()
            report_month = m2.group(3).strip()
            total_apps = (m2.group(4) or "0").strip()

    county_code = county_raw.split()[0] if county_raw else ""
    county_name = " ".join(county_raw.split()[1:]) if county_raw else ""
    report_year = report_month.split("/")[-1] if "/" in report_month else ""
    report_mo_num = report_month.split("/")[0].zfill(2) if "/" in report_month else ""
    report_ym = f"{report_year}-{report_mo_num}" if report_year and report_mo_num else ""
    pur_overlap = (
        "pur_2020_2025_overlap"
        if report_year and int(report_year) <= 2025
        else "post_pur_2025_monthly_summary"
    )

    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        # Note: sometimes Product Name and No. of Appl. are separated by 1+ spaces
        m = re.match(
            r"^\s*(\d+)\s+([0-9A-Z]+-[0-9A-Z-]+)\s+(.+?)\s+(\d+)\s+([0-9.,]+)\s+([A-Z]{1,4})\s+(\d+\s+[A-Z0-9 /&-]+?)(?:\s{2,}(.*))?$",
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

            j = i + 1
            while j < len(lines):
                nxt = lines[j]
                if not nxt.strip():
                    j += 1
                    continue
                if re.match(r"^\s*\d+\s+[0-9A-Z]+-", nxt) or "\x0c" in nxt:
                    break
                if re.match(r"^\s{15,50}[A-Z0-9(&/]", nxt):
                    cont = nxt.strip()
                    if not re.match(r"^(MSPUR|Report Status|Submittal|Document|Operator|License|Line|EPA|From Label|No\.)", cont):
                        prod_parts.append(cont)
                        j += 1
                        continue
                break

            product_name = re.sub(r"\s+", " ", " ".join(prod_parts)).strip()
            area_treated = ""
            area_unit = ""
            if area_raw:
                am = re.match(r"^([0-9.,]+)\s*([A-Za-z]+)?", area_raw)
                if am:
                    area_treated = am.group(1).replace(",", "")
                    area_unit = (am.group(2) or "").strip()

            rows.append(
                {
                    "agency": "Midpeninsula Regional Open Space District",
                    "county": county_name,
                    "county_code": county_code,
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

    if not rows:
        rows.append(
            {
                "agency": "Midpeninsula Regional Open Space District",
                "county": county_name,
                "county_code": county_code,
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
                "total_report_applications": total_apps or "0",
                "record_type": "monthly_summary_mspur_zero_use",
                "pur_overlap_status": pur_overlap,
                "confidence": "high",
                "source_file": filename,
            }
        )

    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-dir", required=True, help="Directory with raw Midpen first-batch PDFs")
    ap.add_argument("--output-dir", required=True, help="Output directory in repo")
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    pdfs = sorted(in_dir.rglob("*.pdf"))
    manifest_rows = []
    mspur_rows = []

    for p in pdfs:
        rel = p.relative_to(in_dir).as_posix()
        pages = pdf_pages(p)
        text = pdf_text(p)
        if "MSPUR Non-Ag" in text:
            parsed = parse_mspur(text, p.name)
            mspur_rows.extend(parsed)
            doc_type = "monthly_summary_mspur"
            classification = "summary_only_or_pur_duplicate"
            rows_extracted = len(parsed)
        else:
            doc_type = "pra_request_correspondence"
            classification = "reference_or_monitoring_only"
            rows_extracted = 0

        manifest_rows.append(
            {
                "relative_path": rel,
                "sha256": sha256_file(p),
                "size_bytes": p.stat().st_size,
                "pages": pages,
                "doc_type": doc_type,
                "classification": classification,
                "rows_extracted": rows_extracted,
            }
        )

    mspur_rows.sort(
        key=lambda r: (
            r["report_month"],
            r["county"],
            r["document_number"],
            int(r["line_number"] or 0),
        )
    )

    cols = [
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
    with (out_dir / "midpen-mspur-first-batch.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(mspur_rows)

    man_cols = [
        "relative_path",
        "sha256",
        "size_bytes",
        "pages",
        "doc_type",
        "classification",
        "rows_extracted",
    ]
    with (out_dir / "midpen-file-manifest.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=man_cols)
        w.writeheader()
        w.writerows(manifest_rows)

    summary = {
        "agency": "Midpeninsula Regional Open Space District",
        "batch": "First Batch (2026-12-15)",
        "counties": sorted({r["county"] for r in mspur_rows if r["county"]}),
        "loaded": False,
        "total_mspur_pdfs": sum(1 for m in manifest_rows if m["doc_type"] == "monthly_summary_mspur"),
        "rows_extracted": len(mspur_rows),
        "nonzero_product_rows": sum(1 for r in mspur_rows if r["product_name"] != "ZERO USE"),
        "zero_use_report_rows": sum(1 for r in mspur_rows if r["product_name"] == "ZERO USE"),
        "rows_by_year": dict(sorted(Counter(r["report_year"] for r in mspur_rows).items())),
        "rows_by_county": dict(sorted(Counter(r["county"] for r in mspur_rows).items())),
        "classification_overall": "summary_only_or_pur_duplicate",
        "privacy_redactions": [
            "Operator street address and phone number stripped from all MSPUR rows",
            "PRA request correspondence PDF excluded from tabular output",
        ],
    }
    (out_dir / "normalize_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
