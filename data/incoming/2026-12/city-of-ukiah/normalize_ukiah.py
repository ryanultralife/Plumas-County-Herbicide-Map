#!/usr/bin/env python3
"""Normalize City of Ukiah PRA #26-261 release (2020-2026).

Inputs (passed via --src):
  - 3 MSPUR Non-Ag, Non-Prod Ag Monthly Reports (City of Ukiah WWTP, Permit 2300528):
      * March 2025 (WEB254098195): 2 lines, 12 appl -> already in DPR PUR (pur:2025:699720-699721)
      * April 2025 (WEB254111579): 3 lines, 4 appl -> already in DPR PUR (pur:2025:1054623-1054625)
      * January 2026 (WEB264264808, Draft/Ok): 2 lines, 2 appl -> new 2026 rows
  - 2 City Council Resolutions (context only)
  - 3 Hunters Services Pest Control Agreements/Amendments (context only)
  - 27 Invoice / IV PDFs (1 exact duplicate; 6 unique multi-page packets contain scanned
    handwritten structural pest-control service slips -> transcription backlog, not guessed)

Privacy: strips all staff/technician names, emails, phones, license numbers,
street addresses, and free-text comments.
"""

import argparse
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

COUNTY = "Mendocino"
REGION = "north-coast"
SOURCE = "cpra-ukiah"
OWNER = "CITY OF UKIAH WWTP"
PERMIT = "2300528"

# Verified facility centroid for City of Ukiah Wastewater Treatment Plant
WWTP_LAT = 39.1138
WWTP_LON = -123.1931
WWTP_LOC_QUALITY = "approx-facility-centroid"

# Exact AI conversion factors verified against the 2025 DPR PUR rows for the same products
PRODUCT_AI_RATES = {
    "1381-192-ZB": ("GLYPHOSATE, ISOPROPYLAMINE SALT", {"GA": 4.0006816, "OZ": 4.0006816 / 128.0}),
    "59639-221-AA": ("FLUMIOXAZIN", {"OZ": 0.473409 / 15.25, "GA": (0.473409 / 15.25) * 128.0}),
}


def parse_mspur_pdf(pdf_path: Path):
    txt = subprocess.run(
        ["pdftotext", "-layout", str(pdf_path), "-"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    doc_m = re.search(r"Document #\s*\n\s*(WEB\d+)", txt)
    doc = doc_m.group(1) if doc_m else pdf_path.stem
    sub_m = re.search(r"Submittal Status:\s*(.+)", txt)
    sub_status = sub_m.group(1).strip() if sub_m else ""
    my_m = re.search(r"Mendocino County\s+(\d{1,2})/(\d{4})", txt)
    month, year = (int(my_m.group(1)), int(my_m.group(2))) if my_m else (1, 2026)

    lines = []
    for m in re.finditer(
        r"^\s*(\d+)\s+([0-9]+-[0-9]+-[A-Z0-9]+)\s+(.+?)\s+(\d+)\s+([\d.]+)\s+(GA|OZ|LB|PT|QT)\s+(.+)$",
        txt,
        re.M,
    ):
        line_no = int(m.group(1))
        epa = m.group(2).strip()
        prod_raw = m.group(3).strip()
        if prod_raw == "CORNERSTONE PLUS BY":
            prod_raw = "CORNERSTONE PLUS BY WINFIELD"
        n_appl = int(m.group(4))
        qty = float(m.group(5))
        unit = m.group(6).strip()
        commodity = m.group(7).strip()
        ai_name, unit_map = PRODUCT_AI_RATES.get(epa, ("", {}))
        lbs = round(qty * unit_map[unit], 6) if unit in unit_map else None
        lines.append(
            {
                "doc": doc,
                "submittal_status": sub_status,
                "year": year,
                "month": month,
                "line_no": line_no,
                "epa": epa,
                "product": prod_raw,
                "active_ingredient": ai_name,
                "amount": lbs,
                "reported_applications": n_appl,
                "product_qty": qty,
                "product_unit": unit,
                "commodity": commodity,
            }
        )
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="Path to City of Ukiah release folder")
    ap.add_argument("--out", default=".", help="Output directory")
    args = ap.parse_args()

    src = Path(args.src)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    all_mspur = []
    rows_2026 = []
    cat_rows = []
    seen_hashes = {}
    counts_by_cat = {}
    backlog_packets = []

    for p in sorted(src.glob("*.pdf")):
        h = hashlib.sha256(p.read_bytes()).hexdigest()[:12]
        dup_of = seen_hashes.get(h, "")
        seen_hashes.setdefault(h, p.name)
        info = subprocess.run(["pdfinfo", str(p)], capture_output=True, text=True).stdout
        pages = int([l.split(":", 1)[1].strip() for l in info.splitlines() if l.startswith("Pages:")][0])
        txt_len = len(subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True).stdout.strip())

        if "non-ag non-prod Report" in p.name:
            cat = "mspur_monthly_report"
            role = "application_data_source"
            parsed = parse_mspur_pdf(p)
            all_mspur.extend(parsed)
            for ln in parsed:
                if ln["year"] == 2026:
                    rows_2026.append(
                        {
                            "app_id": f"{SOURCE}:{ln['year']}-{ln['month']:02d}:{ln['doc']}:{ln['line_no']}",
                            "source": SOURCE,
                            "region": REGION,
                            "date": f"{ln['month']:02d}/01/{ln['year']}",
                            "year": ln["year"],
                            "lat": WWTP_LAT,
                            "lon": WWTP_LON,
                            "county": COUNTY,
                            "land_type": "other",
                            "owner": OWNER,
                            "product": ln["product"],
                            "active_ingredient": ln["active_ingredient"],
                            "amount": "" if ln["amount"] is None else ln["amount"],
                            "unit": "lbs",
                            "method": "ground",
                            "activity": ln["commodity"],
                            "project": f"MSPUR {ln['doc']} ({ln['submittal_status']})",
                            "status": ln["submittal_status"].lower() or "completed",
                            "acres": "",
                            "loc_quality": WWTP_LOC_QUALITY,
                            "reported_applications": ln["reported_applications"],
                            "product_qty": ln["product_qty"],
                            "product_unit": ln["product_unit"],
                        }
                    )
        elif p.name.startswith("CC Reso "):
            cat = "city_council_resolution"
            role = "context_only"
        elif p.name.startswith("Hunters Services "):
            cat = "pest_control_agreement"
            role = "context_only"
        elif dup_of:
            cat = "invoice_exact_duplicate"
            role = "duplicate_skipped"
        elif pages >= 20:
            cat = "invoice_packet_with_handwritten_slips"
            role = "transcription_backlog"
            backlog_packets.append({"file": p.name, "pages": pages})
        else:
            cat = "invoice"
            role = "context_only"

        counts_by_cat[cat] = counts_by_cat.get(cat, 0) + 1
        cat_rows.append(
            {
                "filename": p.name,
                "pages": pages,
                "embedded_text_chars": txt_len,
                "needs_ocr": "yes" if txt_len < 100 else "no",
                "category": cat,
                "role": role,
                "duplicate_of": dup_of,
                "sha256_12": h,
            }
        )

    fieldnames = [
        "app_id", "source", "region", "date", "year", "lat", "lon", "county",
        "land_type", "owner", "product", "active_ingredient", "amount", "unit",
        "method", "activity", "project", "status", "acres", "loc_quality",
        "reported_applications", "product_qty", "product_unit",
    ]
    out_csv = out / "ukiah_wwtp_2026_applications.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows_2026)

    cat_csv = out / "context_catalogue.csv"
    with cat_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["filename", "pages", "embedded_text_chars", "needs_ocr", "category", "role", "duplicate_of", "sha256_12"],
        )
        w.writeheader()
        w.writerows(cat_rows)

    summary = {
        "files_total": len(cat_rows),
        "files_by_category": counts_by_cat,
        "mspur_2025_lines": sum(1 for x in all_mspur if x["year"] == 2025),
        "mspur_2025_applications": sum(x["reported_applications"] for x in all_mspur if x["year"] == 2025),
        "mspur_2025_lbs_ai": round(sum(x["amount"] or 0 for x in all_mspur if x["year"] == 2025), 4),
        "new_2026_rows": len(rows_2026),
        "new_2026_applications": sum(int(r["reported_applications"]) for r in rows_2026),
        "new_2026_lbs_ai": round(sum(float(r["amount"]) for r in rows_2026 if r["amount"] != ""), 6),
        "backlog_packets_count": len(backlog_packets),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
